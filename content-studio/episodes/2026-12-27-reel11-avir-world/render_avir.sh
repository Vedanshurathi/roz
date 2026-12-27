#!/bin/bash
# renders WorldAvir at 75% scale in chunks (resumable), skipping the gameplay-hook frames where Avir is fully covered,
# then joins and upscales to 1080x1920
E=/home/user/roz/content-studio/episodes/2026-12-27-reel11-avir-world; cd /home/user/roz/.claude/skills/video-editor/remotion
N=1214; H=112
[ -s $E/media/chunks/c_0.mp4 ] || ffmpeg -v error -y -f lavfi -i color=c=black:s=810x1440:r=24 -frames:v $H -c:v libx264 -crf 16 -pix_fmt yuv420p $E/media/chunks/c_0.mp4
for s in $H 330 550 770 990; do e=$((s+219)); [ $s -eq $H ] && e=329; [ $e -ge $N ] && e=$((N-1)); f=$E/media/chunks/c_$s.mp4
  [ -s $f ] && continue
  for try in 1 2 3; do npx remotion render src/index.ts WorldAvir $f.tmp.mp4 --frames=$s-$e --scale=0.75 --concurrency=3 --crf=16 --timeout=240000 >> $E/avir_render.log 2>&1 && mv $f.tmp.mp4 $f && break; done
  [ -s $f ] || { echo CHUNK_FAILED $s >> $E/avir_render.log; exit 1; }
done
ls $E/media/chunks/c_*.mp4 | sort -t_ -k2 -n | sed 's/^/file /' > $E/media/chunks/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $E/media/chunks/list.txt -vf "scale=1080:1920:flags=lanczos" -c:v libx264 -crf 16 -pix_fmt yuv420p -r 24 $E/media/avir.mp4 && echo AVIR_DONE >> $E/avir_render.log
