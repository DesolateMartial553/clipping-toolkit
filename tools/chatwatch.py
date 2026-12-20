#!/usr/bin/env python3
"""chatwatch.py - watch live Twitch/Kick chat and log hype spikes (key moments).

Usage:
  python3 tools/chatwatch.py twitch:somestreamer youtube:@SomeStreamer [--ratio 5] [--out notes/moments]

Stdlib only, so it also runs on GitHub Actions. Twitch chat is read anonymously
over IRC; Kick chat over its public Pusher websocket (currently broken: key
rejected); YouTube chat via the official Data API v3 (free API key, see
run_youtube) plus yt-dlp to find the current live video.

How a "moment" is detected, per channel:
  - messages are counted per second
  - baseline = median msgs/sec over the last 5 minutes (so a busy chat and a
    quiet chat are each judged against themselves)
  - hype score per second = msgs + weighted hype tokens (KEKW, LUL, W, "clip"...)
  - a spike opens when the 10s rolling score is >= RATIO x baseline and above a
    floor; it closes when it falls back; the peak second is logged
  - chat reacts ~5-15s after the event, so each moment gets clip_from = peak - 25s

Output per channel and day:
  <out>/<platform>-<channel>-<YYYY-MM-DD>.md     human-readable moments list
  <out>/<platform>-<channel>-<YYYY-MM-DD>.jsonl  per-second counts (for re-analysis)
Times are UTC wall clock. Map to VOD time later with the VOD's start timestamp.
"""
import argparse, base64, collections, json, os, re, signal, socket, ssl, statistics
import struct, sys, threading, time, urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

HYPE = {  # token -> weight (case-insensitive whole-word match)
    "kekw": 2, "lul": 2, "lmao": 2, "lmfao": 2, "omegalul": 3, "icant": 2, "lol": 1,
    "w": 1.5, "l": 1.5, "ww": 2, "www": 2, "ll": 2, "lll": 2, "clip": 4, "clipit": 4,
    "clip it": 4, "pog": 2, "pogchamp": 2, "poggers": 2, "pogu": 2, "monkas": 2,
    "omg": 2, "wtf": 2, "nah": 1.5, "bro": 1, "😂": 2, "💀": 2, "😭": 2, "🔥": 1.5,
    "aware": 1.5, "kappa": 1, "residentsleeper": -1, "?": 1, "????": 2, "holy": 2,
}
WORD_RE = re.compile(r"[a-z0-9?]+|[\U0001F300-\U0001FAFF]", re.I)
RATIO, FLOOR, WINDOW, LEAD = 2.5, 3.0, 10, 25
_print_lock = threading.Lock()


def log(*a):
    with _print_lock:
        print(datetime.now(timezone.utc).strftime("%H:%M:%S"), *a, flush=True)


def hype_weight(text):
    t = text.lower()
    w = sum(HYPE.get(tok, 0) for tok in WORD_RE.findall(t))
    if "clip it" in t or "clip that" in t:
        w += 4
    letters = [c for c in text if c.isalpha()]
    if len(letters) >= 6 and sum(c.isupper() for c in letters) / len(letters) > 0.8:
        w += 1  # CAPS burst
    return max(w, 0)


class Detector:
    """Per-channel spike detector + writer."""

    def __init__(self, platform, channel, outdir):
        self.platform, self.channel, self.outdir = platform, channel, outdir
        self.lock = threading.Lock()
        self.cur_sec, self.cur_n, self.cur_w, self.cur_msgs = int(time.time()), 0, 0.0, []
        self.hist = collections.deque(maxlen=300)   # per-second msg counts (5 min)
        self.roll = collections.deque(maxlen=WINDOW)  # (sec, score, msgs)
        self.in_spike, self.peak, self.spike_msgs, self.spike_start = False, None, [], None
        self.n_moments = 0
        os.makedirs(outdir, exist_ok=True)

    def _paths(self, sec):
        day = datetime.fromtimestamp(sec, timezone.utc).strftime("%Y-%m-%d")
        base = os.path.join(self.outdir, f"{self.platform}-{self.channel}-{day}")
        return base + ".md", base + ".jsonl"

    def add(self, user, text, sec=None):
        """sec = message's own timestamp (YouTube, polled in batches); None = arrival time."""
        now = int(time.time()) if sec is None else int(sec)
        with self.lock:
            self._roll_to(now)  # a late message (sec < cur_sec) just counts in the current second
            self.cur_n += 1
            self.cur_w += hype_weight(text)
            if len(self.cur_msgs) < 40:
                self.cur_msgs.append(f"{user}: {text[:120]}")

    def tick(self, upto=None):
        with self.lock:
            self._roll_to(int(time.time() if upto is None else upto))

    def _roll_to(self, now):
        while self.cur_sec < now:
            self._close_second(self.cur_sec, self.cur_n, self.cur_w, self.cur_msgs)
            self.cur_sec += 1
            self.cur_n, self.cur_w, self.cur_msgs = 0, 0.0, []

    def _close_second(self, sec, n, w, msgs):
        md, jl = self._paths(sec)
        with open(jl, "a") as f:
            f.write(json.dumps({"t": sec, "n": n, "w": round(w, 1)}) + "\n")
        self.hist.append(n)
        self.roll.append((sec, n + w, msgs))
        if len(self.hist) < 60:  # need a minute of chat before judging
            return
        base = max(statistics.median(self.hist), 0.5)
        score = sum(s for _, s, _ in self.roll) / len(self.roll)
        hot = score >= RATIO * base and score >= FLOOR
        if hot:
            if not self.in_spike:
                self.in_spike, self.spike_start, self.peak, self.spike_msgs = True, sec, None, []
            if self.peak is None or score > self.peak[1]:
                self.peak = (sec, score, base)
            self.spike_msgs.extend(msgs[:8])
        elif self.in_spike and score < 1.5 * base:
            self.in_spike = False
            if sec - self.spike_start >= 3:
                self._write_moment(md, sec)

    def _write_moment(self, md, end):
        psec, pscore, base = self.peak
        self.n_moments += 1
        ts = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%H:%M:%S")
        toks = collections.Counter(
            tok for m in self.spike_msgs for tok in WORD_RE.findall(m.split(": ", 1)[-1].lower())
            if tok in HYPE)
        new = not os.path.exists(md)
        with open(md, "a") as f:
            if new:
                f.write(f"# {self.platform}:{self.channel} moments ({ts(psec)[:0]}UTC times)\n\n"
                        "Map to VOD time: vod_time = utc - vod_start_utc. clip_from = peak - "
                        f"{LEAD}s (chat lag).\n\n")
            f.write(f"## #{self.n_moments} peak {ts(psec)} UTC  (x{pscore / base:.1f} baseline, "
                    f"score {pscore:.1f}/s, spike {ts(self.spike_start)}-{ts(end)})\n")
            f.write(f"- clip_from: {ts(psec - LEAD)} UTC\n")
            if toks:
                f.write("- top tokens: " + ", ".join(f"{k} x{v}" for k, v in toks.most_common(6)) + "\n")
            for m in self.spike_msgs[:10]:
                f.write(f"  - {m}\n")
            f.write("\n")
        log(f"[{self.platform}:{self.channel}] MOMENT #{self.n_moments} peak {ts(psec)} "
            f"x{pscore / base:.1f} ({', '.join(k for k, _ in toks.most_common(3))})")


# ---------------- Twitch (anonymous IRC) ----------------
def run_twitch(channel, det, stop):
    while not stop.is_set():
        try:
            s = socket.create_connection(("irc.chat.twitch.tv", 6667), timeout=30)
            s.sendall(b"CAP REQ :twitch.tv/tags\r\nPASS SCHMOOPIIE\r\nNICK justinfan%d\r\nJOIN #%s\r\n"
                      % (int(time.time()) % 90000 + 10000, channel.lower().encode()))
            log(f"[twitch:{channel}] connected")
            buf, last = b"", time.time()
            s.settimeout(5)
            while not stop.is_set():
                try:
                    data = s.recv(65536)
                    if not data:
                        raise ConnectionError("closed")
                    last = time.time()
                except socket.timeout:
                    det.tick()
                    if time.time() - last > 360:
                        raise ConnectionError("silent 6 min")
                    continue
                buf += data
                *lines, buf = buf.split(b"\r\n")
                for raw in lines:
                    line = raw.decode("utf-8", "replace")
                    if line.startswith("PING"):
                        s.sendall(b"PONG :tmi.twitch.tv\r\n")
                        continue
                    m = re.search(r":([^!\s]+)![^ ]+ PRIVMSG #\S+ :(.*)$", line)
                    if m:
                        user = m.group(1)
                        dm = re.search(r"display-name=([^;]*)", line)
                        det.add(dm.group(1) if dm and dm.group(1) else user, m.group(2))
                det.tick()
        except Exception as e:
            log(f"[twitch:{channel}] reconnecting after error: {e}")
            time.sleep(5)


# ---------------- Kick (public Pusher websocket, stdlib client) ----------------
KICK_WS = ("ws-us2.pusher.com", "/app/32cbd69e4b950bf97679?protocol=7&client=js&version=8.4.0-rc2&flash=false")
UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"


def kick_chatroom_id(slug):
    req = urllib.request.Request(f"https://kick.com/api/v2/channels/{slug}",
                                 headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)["chatroom"]["id"]


def ws_connect(host, path):
    s = socket.create_connection((host, 443), timeout=30)
    s = ssl.create_default_context().wrap_socket(s, server_hostname=host)
    key = base64.b64encode(os.urandom(16)).decode()
    s.sendall((f"GET {path} HTTP/1.1\r\nHost: {host}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
               f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\nUser-Agent: {UA}\r\n\r\n").encode())
    resp = b""
    while b"\r\n\r\n" not in resp:
        chunk = s.recv(4096)
        if not chunk:
            raise ConnectionError("handshake closed")
        resp += chunk
    if b" 101 " not in resp.split(b"\r\n")[0]:
        raise ConnectionError(resp.split(b"\r\n")[0].decode())
    return s, resp.split(b"\r\n\r\n", 1)[1]


def ws_send(s, text, opcode=1):
    p = text.encode() if isinstance(text, str) else text
    mask = os.urandom(4)
    hdr = bytes([0x80 | opcode])
    n = len(p)
    hdr += bytes([0x80 | n]) if n < 126 else (bytes([0x80 | 126]) + struct.pack(">H", n) if n < 65536
                                              else bytes([0x80 | 127]) + struct.pack(">Q", n))
    s.sendall(hdr + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(p)))


def ws_frames(s, buf):
    """Generator of (opcode, payload); yields (None, None) on read timeout."""
    msg, msg_op = b"", None
    while True:
        while True:
            if len(buf) >= 2:
                b1, b2 = buf[0], buf[1]
                n, i = b2 & 0x7F, 2
                if n == 126 and len(buf) >= 4:
                    n, i = struct.unpack(">H", buf[2:4])[0], 4
                elif n == 127 and len(buf) >= 10:
                    n, i = struct.unpack(">Q", buf[2:10])[0], 10
                elif n >= 126:
                    n = None
                if n is not None:
                    if b2 & 0x80:
                        i += 4
                    if len(buf) >= i + n:
                        payload, buf = buf[i:i + n], buf[i + n:]
                        op = b1 & 0x0F
                        if op == 0:
                            msg += payload
                        else:
                            msg, msg_op = payload, op
                        if b1 & 0x80:
                            yield msg_op, msg
                            msg = b""
                        continue
            break
        try:
            data = s.recv(65536)
        except socket.timeout:
            yield None, None
            continue
        if not data:
            raise ConnectionError("closed")
        buf += data


def run_kick(slug, det, stop):
    room = None
    while not stop.is_set():
        try:
            if room is None:
                room = kick_chatroom_id(slug)
                log(f"[kick:{slug}] chatroom id {room}")
            s, rest = ws_connect(*KICK_WS)
            s.settimeout(5)
            ws_send(s, json.dumps({"event": "pusher:subscribe",
                                   "data": {"auth": "", "channel": f"chatrooms.{room}.v2"}}))
            log(f"[kick:{slug}] connected")
            last_ping = time.time()
            for op, payload in ws_frames(s, rest):
                if stop.is_set():
                    break
                det.tick()
                if time.time() - last_ping > 60:
                    ws_send(s, json.dumps({"event": "pusher:ping", "data": {}}))
                    last_ping = time.time()
                if op is None:
                    continue
                if op == 8:
                    raise ConnectionError("server close")
                if op == 9:
                    ws_send(s, payload, opcode=10)
                    continue
                if op != 1:
                    continue
                ev = json.loads(payload)
                if ev.get("event") == "App\\Events\\ChatMessageEvent":
                    d = json.loads(ev["data"])
                    det.add(d.get("sender", {}).get("username", "?"), d.get("content", ""))
        except Exception as e:
            log(f"[kick:{slug}] reconnecting after error: {e}")
            time.sleep(10)


# ---------------- YouTube (official Data API v3, needs a free API key) ----------------
# Key: env YT_API_KEY or the file ~/.config/chatwatch/yt_api_key (never printed or logged).
# Quota: 10,000 units/day free. videos.list = 1 unit; liveChatMessages.list is assumed to
# cost ~5 units, so the default 45s poll (~1,900 polls/day) stays inside the free allowance.
# Each poll returns every message since the last one with its own timestamp, so spikes are
# still timed to the second; they just show up ~1 minute late.
YT_API = "https://www.googleapis.com/youtube/v3/"


def yt_key():
    k = os.environ.get("YT_API_KEY")
    p = os.path.expanduser("~/.config/chatwatch/yt_api_key")
    if not k and os.path.exists(p):
        k = open(p).read().strip()
    if not k:
        sys.exit("No YouTube API key: put it in ~/.config/chatwatch/yt_api_key or env YT_API_KEY")
    return k


def yt_get(path, **params):
    q = urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(YT_API + path + "?" + q, headers={"User-Agent": UA}),
                                timeout=30) as r:
        return json.load(r)


def yt_live_video(handle):
    """@handle or video id -> current live video id (via yt-dlp, no API quota)."""
    if re.fullmatch(r"[\w-]{11}", handle):
        return handle
    import subprocess
    out = subprocess.run(["yt-dlp", "--print", "id", "--no-warnings", "--skip-download",
                          f"https://www.youtube.com/{handle}/live"], capture_output=True, text=True, timeout=90)
    vid = out.stdout.strip().splitlines()[-1] if out.stdout.strip() else ""
    if not re.fullmatch(r"[\w-]{11}", vid):
        raise RuntimeError(f"no live video found for {handle}")
    return vid


def run_youtube(handle, det, stop, interval=45):
    key = yt_key()
    while not stop.is_set():
        try:
            vid = yt_live_video(handle)
            v = yt_get("videos", part="liveStreamingDetails,snippet", id=vid, key=key)["items"][0]
            chat_id = v.get("liveStreamingDetails", {}).get("activeLiveChatId")
            if not chat_id:
                raise RuntimeError(f"{vid} has no active live chat (stream over?)")
            log(f"[youtube:{handle}] connected to {vid}: {v['snippet']['title'][:60]}")
            page = None
            while not stop.is_set():
                params = dict(liveChatId=chat_id, part="snippet,authorDetails", maxResults=2000, key=key)
                if page:
                    params["pageToken"] = page
                r = yt_get("liveChat/messages", **params)
                for it in r.get("items", []):
                    sn = it["snippet"]
                    if sn.get("type") != "textMessageEvent":
                        continue
                    ts = datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00")).timestamp()
                    det.add(it.get("authorDetails", {}).get("displayName", "?"),
                            sn.get("textMessageDetails", {}).get("messageText", ""), ts)
                det.tick(time.time() - 5)
                page = r.get("nextPageToken")
                wait = max(interval, r.get("pollingIntervalMillis", 0) / 1000)
                stop.wait(wait)
        except urllib.error.HTTPError as e:
            reason = ""
            try:
                reason = json.load(e)["error"]["errors"][0]["reason"]
            except Exception:
                pass
            log(f"[youtube:{handle}] API error {e.code} {reason}; retrying in 5 min")
            stop.wait(300)
        except Exception as e:
            log(f"[youtube:{handle}] {e}; retrying in 2 min")
            stop.wait(120)


def main():
    global RATIO
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channels", nargs="+", help="platform:channel, e.g. twitch:somestreamer kick:otherstreamer")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "notes", "moments"))
    ap.add_argument("--hours", type=float, default=0, help="stop after N hours (0 = run until Ctrl+C)")
    ap.add_argument("--ratio", type=float, default=RATIO, help=f"spike = N x baseline (default {RATIO})")
    ap.add_argument("--yt-interval", type=float, default=45, help="YouTube poll seconds (quota, default 45)")
    a = ap.parse_args()
    RATIO = a.ratio
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    threads = []
    for spec in a.channels:
        plat, _, ch = spec.partition(":")
        plat = plat.lower()
        ch = ch.strip() if plat == "youtube" else ch.strip().lower()  # YouTube video ids are case-sensitive
        if plat not in ("twitch", "kick", "youtube") or not ch:
            sys.exit(f"bad channel spec {spec!r}; use twitch:name, kick:name or youtube:@handle")
        det = Detector(plat, re.sub(r"[^\w-]", "", ch).lower(), os.path.abspath(a.out))
        fn = {"twitch": run_twitch, "kick": run_kick, "youtube": run_youtube}[plat]
        args = (ch, det, stop, a.yt_interval) if plat == "youtube" else (ch, det, stop)
        t = threading.Thread(target=fn, args=args, daemon=True)
        t.start()
        threads.append(t)
    end = time.time() + a.hours * 3600 if a.hours else None
    try:
        while not stop.is_set() and (end is None or time.time() < end):
            time.sleep(1)
    except KeyboardInterrupt:
        pass
    stop.set()
    log("stopping")


if __name__ == "__main__":
    main()
