#!/usr/bin/env bash
# Quick 9:16 cut from the middle of the picture, with plain subtitles if you give it an .srt.
# For a fast look at a moment. clip.py makes the clips you post.
# Usage: tools/cut.sh INPUT START END OUTPUT [SUBS.srt]
#   Times: 83 or 00:01:23. SUBS.srt is the one transcribe.py writes, timed to the full video.
set -euo pipefail
if [[ $# -lt 4 ]]; then sed -n '2,5s/^# //p' "$0"; exit 2; fi
# Homebrew keeps the ffmpeg that can draw text out of the way, in here.
PATH="/opt/homebrew/opt/ffmpeg-full/bin:/usr/local/opt/ffmpeg-full/bin:$PATH"
in=$1 start=$2 end=$3 out=$4 srt=${5:-}
[[ -f $in ]] || { echo "error: can't find $in" >&2; exit 1; }

vf="scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [[ -n $srt ]]; then
  ffmpeg -nostdin -loglevel error -y -ss "$start" -to "$end" -i "$srt" "$tmp/s.srt"
  vf="$vf,subtitles=$tmp/s.srt:force_style='Bold=1,FontSize=14,Alignment=2,MarginV=70,Outline=3'"
fi
ffmpeg -nostdin -loglevel error -y -ss "$start" -to "$end" -i "$in" -vf "$vf" \
  -c:v libx264 -preset veryfast -crf 20 -pix_fmt yuv420p -c:a aac -b:a 160k "$out"
echo "wrote $out"
