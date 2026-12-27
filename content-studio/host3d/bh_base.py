#!/usr/bin/env python3
"""Long video 1 — base picture track (1920x1080, 24 fps) from the edit's cut list (bh_edit.py -> edl.json):
3D scene clips (bh3d.py, slowed with frame blending to fit the voice) and Avir frames (Remotion BhAvir stills).
  python3 bh_base.py <edl.json> <clips_dir> <avir_frames_dir> <total_s> <out.mp4>"""
import json, math, os, subprocess, sys
from pathlib import Path

EDL = json.load(open(sys.argv[1])); CL = Path(sys.argv[2]); AV = Path(sys.argv[3]); TOT = float(sys.argv[4]); OUT = sys.argv[5]
FPS = 24; NF = math.ceil(TOT * FPS); tmp = Path(OUT).parent / 'segs'; tmp.mkdir(exist_ok=True)   # 3D segments are cached; ONLY_B=1 builds just those
ENC = ['-c:v', 'libx264', '-preset', 'medium', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', str(FPS)]
parts = []
for k, e in enumerate(EDL):
    f0 = round(e['t0'] * FPS); f1 = NF if k == len(EDL) - 1 else round(e['t1'] * FPS); n = f1 - f0
    p = tmp / f'seg{k:02d}.mp4'
    if e['kind'] == 'B' and p.exists() and p.stat().st_mtime > os.path.getmtime(sys.argv[1]): parts.append(p); continue
    if e['kind'] == 'A' and os.environ.get('ONLY_B'): continue
    if e['kind'] == 'B':
        vf = f"setpts=PTS*{e['stretch']},framerate=fps={FPS}:interp_start=0:interp_end=255:scene=100,tpad=stop_mode=clone:stop_duration=2,scale=1920:1080,setsar=1"
        cmd = ['ffmpeg', '-v', 'error', '-y', '-ss', str(e.get('offset', 0)), '-i', str(CL / f"{e['scene']}.mp4"), '-vf', vf, '-frames:v', str(n), *ENC, '-an', str(p)]
    else:
        missing = [f for f in range(f0, f1) if not (AV / f'f{f:05d}.jpg').exists()]
        assert not missing, f'missing Avir frames {missing[:5]}… ({len(missing)})'
        cmd = ['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-start_number', str(f0), '-i', str(AV / 'f%05d.jpg'),
               '-frames:v', str(n), '-vf', 'scale=1920:1080,setsar=1', *ENC, str(p)]
    subprocess.run(cmd, check=True); parts.append(p)
    print(k, e['kind'], e.get('scene', 'avir'), n, 'frames', flush=True)
if os.environ.get('ONLY_B'): sys.exit(print('3D segments ready'))
(tmp / 'list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(tmp / 'list.txt'), '-c', 'copy', OUT], check=True)
r = subprocess.run(['ffprobe', '-v', 'error', '-count_frames', '-select_streams', 'v:0', '-show_entries', 'stream=nb_read_frames', '-of', 'csv=p=0', OUT], capture_output=True, text=True)
print('base ok', OUT, 'frames', r.stdout.strip(), 'expected', NF)
