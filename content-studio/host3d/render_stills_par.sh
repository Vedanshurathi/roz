#!/bin/bash
# Resumable parallel render of a Remotion composition as one `remotion still` process per frame.
# On this CPU-only box with swangle, a fresh process per frame is ~1.5x faster than `remotion render` (frames slow down
# inside a long-lived tab). Finished frames are skipped, so it can be re-run after a time-limit kill.
#   render_stills_par.sh <remotion_dir> <bundle_dir> <composition> <first> <last> <frames_dir> [parallel=8]
R=$1; BUNDLE=$2; COMP=$3; A=$4; B=$5; OUT=$6; P=${7:-8}
mkdir -p "$OUT"; cd "$R"
seq $A $B | while read f; do p=$(printf "%s/f%05d.jpg" "$OUT" $f); [ -s "$p" ] || echo $f; done |
  xargs -P $P -I{} sh -c 'p=$(printf "%s/f%05d.jpg" "$1" "$2"); for k in 1 2 3; do npx remotion still "$3" "$4" "$p.tmp.jpg" --frame=$2 --image-format=jpeg --jpeg-quality=95 --gl=swangle --timeout=180000 --log=error >/dev/null 2>&1 && mv "$p.tmp.jpg" "$p" && break; done' _ "$OUT" {} "$BUNDLE" "$COMP"
n=$(ls "$OUT"/f*.jpg 2>/dev/null | grep -v "\.tmp\." | wc -l); echo "frames present: $n / $(( B - A + 1 ))"
