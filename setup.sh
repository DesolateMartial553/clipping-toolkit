#!/usr/bin/env bash
# One-time setup: checks ffmpeg/yt-dlp, makes a Python venv, installs the transcriber.
set -e
cd "$(dirname "$0")"
for t in ffmpeg ffprobe yt-dlp python3; do
  command -v "$t" >/dev/null || { echo "Missing: $t (see README, 'Install')"; exit 1; }
done
python3 -m venv .venv
.venv/bin/pip install -q -r requirements.txt
mkdir -p raw clips
echo "Ready. Try: .venv/bin/python tools/transcribe.py raw/yourvideo.mp4"
