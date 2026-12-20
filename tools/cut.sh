#!/usr/bin/env bash
# Cut a clip into a 9:16 Short with burned-in captions and a slight zoom.
# Usage: tools/cut.sh <input> <start> <end> <output> [subs.srt]
#   times like 00:01:23 or 83. Captions: pass the .srt made by transcribe.py (timed to the full video).
set -euo pipefail
in=$1; ss=$2; to=$3; out=$4; srt=${5:-}
vf="crop='min(iw,ih*9/16*1.0)':ih,scale=1080:1920"
if [[ -n $srt ]]; then
  tmp=$(mktemp --suffix=.srt)
  ffmpeg -loglevel error -y -ss "$ss" -to "$to" -i "$srt" "$tmp"
  vf="$vf,subtitles=$tmp:force_style='FontName=DejaVu Sans,Bold=1,FontSize=14,Alignment=2,MarginV=50,Outline=3,PrimaryColour=&H00FFFFFF&'"
fi
ffmpeg -loglevel error -y -ss "$ss" -to "$to" -i "$in" -vf "$vf" -c:v libx264 -preset veryfast -crf 20 -c:a aac -b:a 160k "$out"
echo "wrote $out"
