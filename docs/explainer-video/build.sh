#!/bin/bash
# Rebuild: put new voice files in vo/ (s05,s07,s08,s12,s13,s14.mp3), then run ./build.sh
set -e
cd "$(dirname "$0")"
/usr/local/bin/python3.13 prep.py
echo "window.TL=$(cat timeline.json);" > timeline.js
node render.js 0 2500 seg0.mp4 > log0.txt 2>&1 &
node render.js 2500 5000 seg1.mp4 > log1.txt 2>&1 &
node render.js 5000 7450 seg2.mp4 > log2.txt 2>&1 &
wait
printf "file seg0.mp4\nfile seg1.mp4\nfile seg2.mp4\n" > segs.txt
ffmpeg -v error -y -f concat -safe 0 -i segs.txt -i mix.wav -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart RozBazaar_App_Explainer.mp4
ffprobe -v error -show_entries format=duration,size -of csv=p=0 RozBazaar_App_Explainer.mp4
