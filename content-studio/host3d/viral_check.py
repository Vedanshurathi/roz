#!/usr/bin/env python3
"""Viral-readiness scorecard for a finished short (rules in content-studio/VIRAL_PLAYBOOK.md).
  python3 viral_check.py final.mp4 [edit/index.html] [--json]
Measures from the video itself: length, first spoken sound, frame-1 contrast, longest stretch without a visual change,
visual changes per 10 s, fade-to-black ending, loudness / true peak. From the HyperFrames page (optional): text on
screen at frame 1, captions, a CTA in the last seconds, a send/share ask, an AI-disclosure label.
Every check prints PASS / WARN / FAIL with the fix. Exit code 1 if anything FAILs."""
import json, re, subprocess, sys
from pathlib import Path
import numpy as np

args = [a for a in sys.argv[1:] if not a.startswith('--')]
VID = args[0]; HTML = args[1] if len(args) > 1 else None; AS_JSON = '--json' in sys.argv
run = lambda c: subprocess.run(c, capture_output=True, text=True)
res = []
def add(name, status, value, fix=''): res.append({'check': name, 'status': status, 'value': value, 'fix': fix})

# ---------- length
dur = float(run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', VID]).stdout.strip())
add('Length', 'PASS' if 20 <= dur <= 45 else ('WARN' if dur <= 60 else 'FAIL'), f'{dur:.1f} s',
    '' if dur <= 45 else 'Aim for 20–45 s: cut everything that is not on the path to the answer.')

# ---------- first spoken sound (silencedetect)
sd = run(['ffmpeg', '-hide_banner', '-i', VID, '-af', 'silencedetect=noise=-38dB:d=0.08', '-f', 'null', '-']).stderr
m = re.search(r'silence_start: (-?[\d.]+)[\s\S]*?silence_end: ([\d.]+)', sd)
onset = float(m.group(2)) if (m and float(m.group(1)) <= 0.05) else 0.0
add('First sound', 'PASS' if onset <= 0.4 else ('WARN' if onset <= 1.0 else 'FAIL'), f'{onset:.2f} s',
    '' if onset <= 0.4 else 'Start the first spoken word (or a hit SFX) by 0.4 s. Trim the lead-in.')

# ---------- visual analysis on small grey frames at 8 fps
W, H, FPS = 72, 128, 8
raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', VID, '-vf', f'fps={FPS},scale={W}:{H},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, H, W).astype(np.float32)
d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2))            # mean abs change between consecutive frames
ev = np.where(d > 2.2)[0] / FPS                              # "something changed on screen"
# collapse events closer than 0.4 s into one
evs = []
for t in ev:
    if not evs or t - evs[-1] > 0.4: evs.append(t)
gaps = np.diff([0.0] + evs + [len(fr) / FPS]); longest = float(gaps.max()) if len(gaps) else dur
where = float(([0.0] + evs)[int(np.argmax(gaps))]) if len(gaps) else 0.0
add('Longest static stretch', 'PASS' if longest <= 3.0 else ('WARN' if longest <= 4.5 else 'FAIL'), f'{longest:.1f} s (from {where:.1f} s)',
    '' if longest <= 3.0 else 'Add a cut / zoom / card / gesture / text pop inside that stretch (change every ≤ 3 s).')
rate = len(evs) / max(1e-3, dur) * 10
add('Visual changes per 10 s', 'PASS' if rate >= 3.3 else 'WARN', f'{rate:.1f}', '' if rate >= 3.3 else 'More pattern interrupts: aim for ≥ 1 every 3 s.')
f0 = fr[0]; contrast = float(f0.std())
add('Frame-1 contrast', 'PASS' if contrast >= 35 else 'WARN', f'{contrast:.0f}', '' if contrast >= 35 else 'Frame 1 looks flat: bigger text, brighter subject, stronger colour.')
tail = fr[-2:].mean()
add('Ending (loop vs fade)', 'PASS' if tail > 25 else 'WARN', f'last frame brightness {tail:.0f}',
    '' if tail > 25 else 'Fades to black: end on a frame that loops back into the hook (rewatch) instead.')

# ---------- loudness
lo = run(['ffmpeg', '-hide_banner', '-i', VID, '-af', 'ebur128=peak=true', '-f', 'null', '-']).stderr
I = re.findall(r'I:\s+(-?[\d.]+) LUFS', lo); TP = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', lo)
I = float(I[-1]) if I else None; TP = float(TP[-1]) if TP else None
if I is not None:
    add('Loudness', 'PASS' if abs(I + 14) <= 1.0 else 'WARN', f'{I:.1f} LUFS', '' if abs(I + 14) <= 1.0 else 'Normalise to −14 LUFS.')
if TP is not None:
    add('True peak', 'PASS' if TP <= -1.0 else 'WARN', f'{TP:.1f} dBTP', '' if TP <= -1.0 else 'Limit to −1 dBTP.')

# ---------- from the edit page
if HTML and Path(HTML).exists():
    from html.parser import HTMLParser
    class P(HTMLParser):     # every timed clip (data-start) with all the visible text inside it
        def __init__(s): super().__init__(); s.stack = []; s.clips = []; s.skip = 0
        def handle_starttag(s, tag, a):
            a = dict(a)
            if tag in ('style', 'script'): s.skip += 1; return
            if tag in ('br', 'img', 'source', 'meta', 'link', 'input'): return
            c = {'id': a.get('id', ''), 'start': float(a['data-start']), 'dur': float(a.get('data-duration', 0)), 'text': '', 'cls': a.get('class', '')} if 'data-start' in a else None
            if c: s.clips.append(c)
            s.stack.append(c)
        def handle_endtag(s, tag):
            if tag in ('style', 'script'): s.skip -= 1; return
            if tag in ('br', 'img', 'source', 'meta', 'link', 'input'): return
            if s.stack: s.stack.pop()
        def handle_data(s, data):
            if s.skip: return
            for c in s.stack:
                if c: c['text'] += ' ' + data
    p = P(); p.feed(Path(HTML).read_text())
    clips = [c for c in p.clips if c['id'] != 'root']
    at0 = [c for c in clips if c['start'] <= 0.15 and len(re.sub(r'\s+', '', c['text'])) >= 6]
    add('Hook text on frame 1', 'PASS' if at0 else 'FAIL', f'{len(at0)} text block(s) at 0 s', '' if at0 else 'Put the hook as big text on screen from frame 1.')
    caps = sum(1 for c in clips if 'cap' in c['cls'].split())
    add('Captions', 'PASS' if caps >= 8 else 'WARN', f'{caps} caption groups', '' if caps >= 8 else 'Burn word-by-word captions (most viewers watch muted).')
    lt = ' '.join(c['text'] for c in clips if c['start'] + c['dur'] >= dur - 0.5 and c['start'] >= dur - 10).lower()
    cta = re.search(r'comment|follow|save|subscribe|कमेंट', lt)
    add('CTA at the end', 'PASS' if cta else 'WARN', 'found' if cta else 'none', '' if cta else 'One clear CTA in the last seconds (comment keyword / follow / save).')
    full = ' '.join(c['text'] for c in clips).lower()
    send = re.search(r'bhejo|send to|share karo|forward karo|forward kar do|भेजो', full)
    add('Send/share ask (non-follower reach)', 'PASS' if send else 'WARN', 'found' if send else 'none',
        '' if send else 'Add “ye reel us dost ko bhejo jo…” on screen: sends drive reach to non-followers.')
    ai = re.search(r'ai-generated|ai character|ai generated|virtual creator', full)
    add('AI disclosure on screen', 'PASS' if ai else 'FAIL', 'found' if ai else 'none', '' if ai else 'Add an on-screen AI label (and use the platform AI toggle).')

score = sum({'PASS': 2, 'WARN': 1, 'FAIL': 0}[r['status']] for r in res); best = 2 * len(res)
if AS_JSON:
    print(json.dumps({'video': VID, 'score': score, 'max': best, 'checks': res}, ensure_ascii=False, indent=1))
else:
    print(f'Viral check: {Path(VID).name}   score {score}/{best}')
    for r in res:
        print(f"  {r['status']:4}  {r['check']:<36} {r['value']}" + (f"\n        → {r['fix']}" if r['fix'] else ''))
sys.exit(1 if any(r['status'] == 'FAIL' for r in res) else 0)
