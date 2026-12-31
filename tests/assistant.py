"""Does OpenCode find /clipper in this folder, and does it have to ask before doing anything else on the computer?

  uv run tests/assistant.py     (needs OpenCode 2)
"""
import base64
import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PORT = 47961


def ask(what):
    url = f"http://127.0.0.1:{PORT}/api/{what}?" + urllib.parse.urlencode({"location[directory]": str(ROOT)})
    login = "Basic " + base64.b64encode(b"opencode:test").decode()
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Authorization": login}), timeout=20) as answer:
        return json.load(answer)["data"]


server = subprocess.Popen([shutil.which("opencode"), "serve", "--port", str(PORT), "--hostname", "127.0.0.1"], cwd=ROOT,
                          env={**os.environ, "OPENCODE_SERVER_PASSWORD": "test"}, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    began, skill, command = time.time(), False, False
    while not (skill and command):
        assert time.time() - began < 90, f"after 90 s: skill {skill}, command {command}"
        time.sleep(1)
        try:
            skill = "clipper" in [x["id"] for x in ask("skill")]
            command = "clipper" in [x["name"] for x in ask("command")]
        except (OSError, urllib.error.URLError):
            pass    # still starting
    print(f"skill and command found after {time.time() - began:.0f} s")
    rules = next(x for x in ask("agent") if x["id"] == "build")["permissions"]
    for rule in rules:
        print("  ", rule)
finally:
    server.terminate()
