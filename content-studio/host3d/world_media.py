#!/usr/bin/env python3
"""Reel 11: cut the captured gameplay clips (30 fps) into the hook montage and the gameplay-card video, timed to the voice lines.
  python3 world_media.py <data.json> <cap_dir> <hf_dir> <dwell_frame_of_s2>"""
import json, subprocess, sys
from pathlib import Path
D = json.load(open(sys.argv[1])); CAP = Path(sys.argv[2]); HF = Path(sys.argv[3]); DW = int(sys.argv[4]); M = HF / 'media'; M.mkdir(parents=True, exist_ok=True)
L = D['lines']; st = lambda i: L[i]['start']
def ff(*a): subprocess.run(['ffmpeg', '-v', 'error', '-y', *a], check=True)
def seg(name, t0, dur, out, vf='scale=1000:830', speed=1.0):     # take [t0, t0+dur*speed] of a clip, retime to dur
    ff('-ss', f'{t0:.3f}', '-i', str(CAP / f'{name}.mp4'), '-t', f'{dur * speed + 0.05:.3f}', '-vf', f'setpts=PTS/{speed},{vf},fps=30,tpad=stop_mode=clone:stop_duration=2', '-an', '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-t', f'{dur:.3f}', str(out))
parts = []
def add(name, t0, dur, vf='scale=1000:830', speed=1.0):
    p = M / f'_p{len(parts):02d}.mp4'; seg(name, t0, dur, p, vf, speed); parts.append(p)
S = [st(i) - 0.15 for i in range(1, 9)]          # card segment boundaries (line 1 .. CTA start)
d = [S[k + 1] - S[k] for k in range(7)]
add('s1a', 0.2, d[0] / 2); add('s1b', 0.3, d[0] / 2)                                   # home + station
add('s2', max(0, (DW + 22) / 30 - d[1]), d[1])                                          # metro: ends ~0.7 s after the stop
add('s3a', 0.0, 1.1); add('s3b', 0.0, 1.3); add('s3c', 0.0, d[2] - 2.4)                 # order → auto → handover
add('s4a', 0.1, d[3] / 3); add('s4b', 0.1, d[3] / 3); add('s4c', 0.1, d[3] / 3)         # house door → inside → office desk
add('s5', 0.2, d[4])                                                                     # cow
add('stalk', 0.0, d[5])                                                                  # talk (voices mixed at frames 88 / 189)
crop = 'scale=1000:-1,crop=1000:830:0:500'                                               # portrait hook clips → card, behind the launch list
add('h2', 0.0, d[6] / 3, crop, 0.55); add('h3', 0.0, d[6] / 3, crop, 0.55); add('h4', 0.0, d[6] / 3, crop, 0.55)
(M / '_list.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
ff('-f', 'concat', '-safe', '0', '-i', str(M / '_list.txt'), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', str(M / 'flow.mp4'))
# hook montage: 5 portrait clips, one second each (bike, Cyber City, night station, crowded local, metro cab)
hp = []
for k, n in enumerate(['h1', 'h2', 'h3', 'h4', 'h5']):
    p = M / f'_h{k}.mp4'; seg(n, 0.0, 1.0, p, 'scale=1080:1920'); hp.append(p)
(M / '_hl.txt').write_text(''.join(f"file '{p}'\n" for p in hp))
ff('-f', 'concat', '-safe', '0', '-i', str(M / '_hl.txt'), '-c:v', 'libx264', '-crf', '15', '-pix_fmt', 'yuv420p', '-r', '30', str(M / 'hook.mp4'))
for p in [*parts, *hp, M / '_list.txt', M / '_hl.txt']: p.unlink()
dur = lambda f: float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)]))
print('flow', round(dur(M / 'flow.mp4'), 2), 'expected', round(S[7] - S[0], 2), '| hook', round(dur(M / 'hook.mp4'), 2))
