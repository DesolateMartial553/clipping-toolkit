#!/usr/bin/env python3
"""Watch a live stream's chat and write down the moments when it goes wild, so you know where the
clips are without watching the whole stream.

  uv run tools/chatwatch.py twitch:somestreamer
  uv run tools/chatwatch.py twitch:somestreamer youtube:@SomeStreamer --ratio 4 --hours 4 --uptime 1:32:00

Leave it running while the stream is live; Ctrl+C stops it. --uptime is how long the stream has been
going when you start this (Twitch shows it under the player). With it, every moment also gets its time
in the recording.

  Twitch   works as it is, no login
  YouTube  needs a free API key (see YOUTUBE below)
  Kick     doesn't work at the moment: Kick refuses the connection

How a moment is found, for each channel:
  - every second gets a score: messages, plus extra for hype words (KEKW, LUL, W, "clip it"...)
  - the usual level is the median score of the last 5 minutes, so a busy chat and a quiet one are each
    compared with themselves
  - when the last 10 seconds average --ratio times the usual level, that's a spike. Its peak is logged
  - chat reacts 5 to 15 s late, so clip_from is 25 s before the peak
On two busy streams --ratio 2.5 (the default) found 10 to 14 moments an hour, 4 found 4 to 6, 5 found 3 to 4.

Writes to notes/moments/ (change it with --out), one pair of files per channel and day, in UTC:
  <platform>-<channel>-<date>.md      the list of moments
  <platform>-<channel>-<date>.jsonl   messages (n) and hype (w) of every second, for a closer look
"""
import argparse, base64, collections, json, os, re, signal, socket, ssl, statistics
import importlib.util, shutil, struct, subprocess, sys, threading, time
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timezone

from common import clock, die, time_arg

HYPE = {  # token -> weight (case-insensitive whole-word match)
    "kekw": 2, "lul": 2, "lmao": 2, "lmfao": 2, "omegalul": 3, "icant": 2, "lol": 1,
    "w": 1.5, "l": 1.5, "ww": 2, "www": 2, "ll": 2, "lll": 2, "clip": 4, "clipit": 4,
    "pog": 2, "pogchamp": 2, "poggers": 2, "pogu": 2, "monkas": 2,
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

    def __init__(self, platform, channel, outdir, ratio=RATIO, went_live=None):
        self.platform, self.channel, self.outdir = platform, channel, outdir
        self.ratio, self.went_live = ratio, went_live  # went_live: when the stream started, if known
        self.lock = threading.Lock()
        self.cur_sec, self.cur_n, self.cur_w, self.cur_msgs = int(time.time()), 0, 0.0, []
        self.hist = collections.deque(maxlen=300)   # per-second scores (5 min)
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

    def finish(self):
        """Call when stopping: a spike that is still going counts too."""
        with self.lock:
            if self.hist or self.cur_n:
                self._close_second(self.cur_sec, self.cur_n, self.cur_w, self.cur_msgs)
                self._end_spike(self.cur_sec)

    def _roll_to(self, now):
        while self.cur_sec < now:
            self._close_second(self.cur_sec, self.cur_n, self.cur_w, self.cur_msgs)
            self.cur_sec += 1
            self.cur_n, self.cur_w, self.cur_msgs = 0, 0.0, []

    def _close_second(self, sec, n, w, msgs):
        md, jl = self._paths(sec)
        with open(jl, "a", encoding="utf-8") as f:
            f.write(json.dumps({"t": sec, "n": n, "w": round(w, 1)}) + "\n")
        self.hist.append(n + w)
        self.roll.append((sec, n + w, msgs))
        if len(self.hist) < 60:  # need a minute of chat before judging
            return
        base = max(statistics.median(self.hist), 0.5)
        score = sum(s for _, s, _ in self.roll) / len(self.roll)
        hot = score >= self.ratio * base and score >= FLOOR
        if hot:
            if not self.in_spike:
                self.in_spike, self.spike_start, self.peak, self.spike_msgs = True, sec, None, []
            if self.peak is None or score > self.peak[1]:
                self.peak = (sec, score, base)
            self.spike_msgs.extend(msgs[:8])
        elif self.in_spike and score < min(1.5, self.ratio) * base:
            self._end_spike(sec)

    def _end_spike(self, sec):
        if self.in_spike and sec - self.spike_start >= 3:
            self._write_moment(self._paths(sec)[0], sec)
        self.in_spike = False

    def _write_moment(self, md, end):
        psec, pscore, base = self.peak
        self.n_moments += 1
        ts = lambda s: datetime.fromtimestamp(s, timezone.utc).strftime("%H:%M:%S")
        toks = collections.Counter(
            tok for m in self.spike_msgs for tok in WORD_RE.findall(m.split(": ", 1)[-1].lower())
            if tok in HYPE)
        new = not os.path.exists(md)
        in_vod = lambda s: f" = {clock(s - self.went_live)} into the stream" if self.went_live else ""
        with open(md, "a", encoding="utf-8") as f:
            if new:
                f.write(f"# {self.platform}:{self.channel} moments (UTC times)\n\n"
                        "Time in the recording = time below - time the stream started (UTC). "
                        f"clip_from is {LEAD} s before the peak, because chat reacts late.\n\n")
            f.write(f"## #{self.n_moments} peak {ts(psec)} UTC  (x{pscore / base:.1f} baseline, "
                    f"score {pscore:.1f}/s, spike {ts(self.spike_start)}-{ts(end)})\n")
            f.write(f"- clip_from: {ts(psec - LEAD)} UTC{in_vod(psec - LEAD)}\n")
            if toks:
                f.write("- top tokens: " + ", ".join(f"{k} x{v}" for k, v in toks.most_common(6)) + "\n")
            for m in self.spike_msgs[:10]:
                f.write(f"  - {m}\n")
            f.write("\n")
        log(f"[{self.platform}:{self.channel}] MOMENT #{self.n_moments} clip from {ts(psec - LEAD)} UTC"
            f"{in_vod(psec - LEAD)}, x{pscore / base:.1f} ({', '.join(k for k, _ in toks.most_common(3))})")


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
            stop.wait(5)


# ---------------- Kick (public Pusher websocket, stdlib client) ----------------
# Kick's chat runs on Pusher with a public key. The one below is no longer accepted. If you have a
# working one, set KICK_PUSHER_KEY (and KICK_PUSHER_CLUSTER, if it isn't us2).
KICK_WS = (f"ws-{os.environ.get('KICK_PUSHER_CLUSTER', 'us2')}.pusher.com",
           f"/app/{os.environ.get('KICK_PUSHER_KEY', '32cbd69e4b950bf97679')}?protocol=7&client=js&version=8.4.0-rc2&flash=false")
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
                if ev.get("event") == "pusher:error":
                    err = ev.get("data") or {}
                    err = json.loads(err) if isinstance(err, str) else err
                    if 4000 <= (err.get("code") or 0) < 4100:  # "do not reconnect"
                        log(f"[kick:{slug}] Kick refused the connection ({err.get('message')}). Not watching this one")
                        return
                if ev.get("event") == "App\\Events\\ChatMessageEvent":
                    d = json.loads(ev["data"])
                    det.add(d.get("sender", {}).get("username", "?"), d.get("content", ""))
        except Exception as e:
            log(f"[kick:{slug}] reconnecting after error: {e}")
            stop.wait(10)


# ---------------- YOUTUBE (official Data API v3, needs a free API key) ----------------
# Get one: console.cloud.google.com > new project > enable "YouTube Data API v3" > Credentials >
# Create credentials > API key. Put it in the file ~/.config/chatwatch/yt_api_key or in the variable
# YT_API_KEY. It is never printed or logged.
# Quota: 10,000 units/day free. videos.list = 1 unit; liveChatMessages.list is assumed to
# cost ~5 units, so the default 45s poll (~1,900 polls/day) stays inside the free allowance.
# Each poll returns every message since the last one with its own timestamp, so spikes are
# still timed to the second; they just show up ~1 minute late.
YT_API = "https://www.googleapis.com/youtube/v3/"


def yt_key():
    k = os.environ.get("YT_API_KEY")
    p = os.path.expanduser("~/.config/chatwatch/yt_api_key")
    if not k and os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            k = f.read().strip()
    return k or die(f"YouTube chat needs a free API key, in the file {p} or in the variable YT_API_KEY.\n"
                    "  How to get one: console.cloud.google.com, new project, enable \"YouTube Data API v3\",\n"
                    "  then Credentials > Create credentials > API key. Twitch needs no key")


def yt_get(path, **params):
    q = urllib.parse.urlencode(params)
    with urllib.request.urlopen(urllib.request.Request(YT_API + path + "?" + q, headers={"User-Agent": UA}),
                                timeout=30) as r:
        return json.load(r)


def yt_live_video(handle):
    """@handle or video id -> current live video id (via yt-dlp, no API quota)."""
    if re.fullmatch(r"[\w-]{11}", handle):
        return handle
    ytdlp = [sys.executable, "-m", "yt_dlp"] if importlib.util.find_spec("yt_dlp") else [shutil.which("yt-dlp") or "yt-dlp"]
    out = subprocess.run([*ytdlp, "--print", "id", "--no-warnings", "--skip-download",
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
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("channels", nargs="+", metavar="PLATFORM:CHANNEL", help="twitch:name or youtube:@handle, one or more")
    ap.add_argument("--uptime", metavar="TIME", type=time_arg, help="how long the stream has been live right now, e.g. 1:32:00")
    ap.add_argument("--ratio", type=float, default=RATIO, help=f"how many times the usual level counts as a moment (default {RATIO})")
    ap.add_argument("--hours", type=float, default=0, help="stop after this many hours (default: until Ctrl+C)")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(__file__), "..", "notes", "moments"), help="folder for the lists")
    ap.add_argument("--yt-interval", type=float, default=45, help="seconds between YouTube checks (default 45, to stay inside the free quota)")
    a = ap.parse_args()
    if a.ratio <= 1:
        ap.error("--ratio must be more than 1")
    run = {"twitch": run_twitch, "kick": run_kick, "youtube": run_youtube}
    jobs = []
    for spec in a.channels:
        plat, _, ch = spec.partition(":")
        plat = plat.lower()
        ch = ch.strip() if plat == "youtube" else ch.strip().lower()  # YouTube video ids are case-sensitive
        if plat not in run or not re.fullmatch(r"@?[\w.-]+", ch):
            die(f"can't read the channel {spec!r}. Write twitch:name or youtube:@handle")
        jobs.append((plat, ch))
    if any(plat == "youtube" for plat, _ in jobs):
        yt_key()  # stop here if it's missing, not later in a background thread

    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *_: stop.set())
    went_live = time.time() - a.uptime if a.uptime is not None else None
    detectors, threads = [], []
    for plat, ch in jobs:
        det = Detector(plat, re.sub(r"[^\w-]", "", ch).lower(), os.path.abspath(a.out), a.ratio, went_live)
        args = (ch, det, stop, a.yt_interval) if plat == "youtube" else (ch, det, stop)
        threads.append(threading.Thread(target=run[plat], args=args, daemon=True))
        detectors.append(det)
        threads[-1].start()
    end = time.time() + a.hours * 3600 if a.hours else float("inf")
    try:
        while not stop.is_set() and time.time() < end and any(t.is_alive() for t in threads):
            stop.wait(1)
    except KeyboardInterrupt:
        pass
    log("stopping")
    stop.set()
    for t in threads:
        t.join(timeout=6)  # their sockets give up after 5 s
    for det in detectors:
        det.finish()
    log(f"{sum(d.n_moments for d in detectors)} moments, in {os.path.abspath(a.out)}")


if __name__ == "__main__":
    main()
