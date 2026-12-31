#!/bin/bash
E=/home/user/roz/content-studio/episodes/2027-01-01-reel16-glowup; cd /home/user/roz/.claude/skills/video-editor/remotion
N=870
for s in $(seq 0 220 $((N-1))); do e=$((s+219)); [ $e -ge $N ] && e=$((N-1)); f=$E/media/chunks/c_$s.mp4
  [ -s $f ] && continue
  for try in 1 2 3; do npx remotion render src/index.ts WorldAvir $f.tmp.mp4 --frames=$s-$e --scale=0.75 --concurrency=3 --crf=16 --timeout=240000 >> $E/avir_render.log 2>&1 && mv $f.tmp.mp4 $f && break; done
  [ -s $f ] || { echo CHUNK_FAILED $s >> $E/avir_render.log; exit 1; }
done
ls $E/media/chunks/c_*.mp4 | sort -t_ -k2 -n | sed "s#^#file '#; s#$#'#" > $E/media/chunks/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $E/media/chunks/list.txt -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 16 -pix_fmt yuv420p -r 24 $E/media/avir.mp4 && echo AVIR_DONE >> $E/avir_render.log
