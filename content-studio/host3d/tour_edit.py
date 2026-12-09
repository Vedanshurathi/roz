#!/usr/bin/env python3
"""Avir's House Tour — assemble the rendered scenes and write the HyperFrames edit (1920x1080).
  python3 tour_edit.py <work_dir> <voice_lines.json> <hf_dir> --voice voice_full.mp3 [--no-video]
Reads <work>/<scene>/meta.json + f_####.png for every scene in tour_scenes.ORDER, makes media/tour.mp4 (cold open = the
living-room click, then all scenes in order), and writes index.html (chapter chips, smart-home callouts, Roman-Hinglish
word-by-word captions, title card, AI disclosure, end card) + edit.json (voice/music/SFX plan for reel3_audio.py)
+ chapters.txt (YouTube chapters)."""
import json, subprocess, sys, html
from pathlib import Path

HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); import tour_scenes as TS
WORK = Path(sys.argv[1]); LINES = {l['scene']: l for l in json.load(open(sys.argv[2]))['lines']}; HF = Path(sys.argv[3])
FPS = 24; (HF / 'media').mkdir(parents=True, exist_ok=True)

ROMAN = {
    'cold_open': 'Ek click… aur dekho!',
    'welcome': 'Welcome to my home. Aaj main aapko apna poora ghar dikhaunga aur end tak dekhna kyunki last mein ek surprise hai.',
    'society': 'Ye hai meri society, bade villas aur peeche ye towers aur wo white wala, wahi hai mera ghar.',
    'lawn': 'Gate se andar aate hi ye lawn aur ye water feature. Subah yahan baith ke chai, perfect!',
    'cars': 'Aur garage mein do gaadiyan, ek executive sedan aur ek 4x4. Dono virtual hain par shine dekho!',
    'suv_inside': 'Andar se bhi dekh lo, leather seats, bada screen. Bas chalti nahi kyunki main bhi code hoon.',
    'smart_lock': 'Smart lock hai, sirf mere phone se khulta hai.',
    'foyer': 'Andar aate hi pooja ki jagah. Ghar ki shuruaat yahin se aur ye floating stairs, upar chalenge baad mein.',
    'living': 'Ye hai living room, double height aur ab dekho yahan ki lights, curtains aur TV, sab mere ek click pe chalte hain. Arre ye toh main hi hoon!',
    'lounge': 'Ye lounge hai aur ye meri library. AI hoon par books ka shauk hai.',
    'dining': 'Dining, aath logon ki table. Jab aap sab aaoge na, yahin baithenge.',
    'kitchen': 'Kitchen, marble island. Main khaana nahi khaata par chai ka mug toh banta hai!',
    'pool_jhoola': 'Aur ye mera favourite spot, pool aur ye jhoola. Ek second…',
    'cabana': 'Cabana mein fire table bhi hai sardiyon ki raaton ke liye.',
    'bridge': 'Ab upar chalte hain. Ye bridge, yahan se poora living room dikhta hai.',
    'studio': 'Aur ye hai mera creator studio. Yahin se main aapke liye har video banata hoon.',
    'bedroom': 'Ye mera bedroom aur ye walk-in closet. Saare outfits, sab blue!',
    'good_night': 'Aur ab wo surprise… good night mode.',
    'ending': 'Ghar kaisa laga? Kaun sa room sabse best laga? Comment karo. Aur haan, ye poora ghar AI se bana hai. Subscribe karo. Agle video mein main aapko apni gaadi mein ghumaunga.',
}
CHIP = {'welcome': ('🏡', 'Avir’s Home'), 'society': ('🏙️', 'Society'), 'lawn': ('🌿', 'Front lawn'), 'cars': ('🚗', 'Garage'),
        'suv_inside': ('🛞', 'Inside the 4x4'), 'smart_lock': ('🔐', 'Smart lock'), 'foyer': ('🪔', 'Foyer & pooja'), 'living': ('🛋️', 'Living room'),
        'lounge': ('📚', 'Lounge & library'), 'dining': ('🍽️', 'Dining'), 'kitchen': ('☕', 'Kitchen'), 'pool_jhoola': ('🏊', 'Pool & jhoola'),
        'cabana': ('🔥', 'Cabana'), 'bridge': ('🌉', 'Upstairs bridge'), 'studio': ('🎬', 'Creator studio'), 'bedroom': ('🛏️', 'Bedroom & closet'),
        'good_night': ('🌙', 'Balcony'), 'ending': ('🌙', 'Balcony')}
CHAPTERS = [('cold', 'Ek click… (intro)'), ('society', 'Society & front lawn'), ('cars', 'Garage & inside the 4x4'), ('smart_lock', 'Smart lock & pooja'),
            ('living', 'Living room: ek click magic'), ('lounge', 'Library, dining & kitchen'), ('pool_jhoola', 'Pool, jhoola & cabana'),
            ('bridge', 'Upstairs: bridge, studio & bedroom'), ('good_night', 'Surprise: Good Night mode')]

meta = {n: json.load(open(WORK / n / 'meta.json')) for n in TS.ORDER}
click = next(m[0] for m in meta['living']['marks'] if m[1] == 'click')
COLD = (click - 0.35, click + 2.1)
# ---- timeline
seq = [('cold', 'living', int(round(COLD[0] * FPS)), int(round(COLD[1] * FPS)))] + [(n, n, 0, meta[n]['frames']) for n in TS.ORDER]
off = {}; t = 0.0
for key, src, fa, fb in seq: off[key] = t; t += (fb - fa) / FPS
TOT = t

# ---- video: each scene's PNGs -> one 1920x1080 mp4
def scene_video():
    parts = []
    for key, src, fa, fb in seq:
        out = WORK / f'_seg_{key}.mp4'; parts.append(out)
        if out.exists() and out.stat().st_mtime > max(p.stat().st_mtime for p in (WORK / src).glob('f_*.png')): continue
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(FPS), '-start_number', str(fa), '-i', str(WORK / src / 'f_%04d.png'),
                        '-frames:v', str(fb - fa), '-vf', 'scale=1920:1080:flags=lanczos,unsharp=5:5:0.6,eq=saturation=1.06:contrast=1.03',
                        '-c:v', 'libx264', '-crf', '16', '-preset', 'medium', '-pix_fmt', 'yuv420p', str(out)], check=True)
    (WORK / '_concat.txt').write_text(''.join(f"file '{p}'\n" for p in parts))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(WORK / '_concat.txt'), '-c', 'copy', str(HF / 'media' / 'tour.mp4')], check=True)
if '--no-video' not in sys.argv: scene_video()

# ---- captions: Roman words mapped 1:1 onto the transcript word timings
def words_for(key):
    if key == 'cold':
        l = LINES['cold_open']; ws = [dict(w, start=w['start'] - l['start'] + 0.13, end=w['end'] - l['start'] + 0.13) for w in l['words']]; rom = ROMAN['cold_open']
    else:
        ws = meta[key]['words']; rom = ROMAN[key]
    rw = rom.split()
    if len(rw) != len(ws): print('WARN word count', key, len(rw), len(ws))
    out = []
    for i, w in enumerate(ws):
        txt = rw[i] if i < len(rw) else ''
        if i == len(ws) - 1 and len(rw) > len(ws): txt = ' '.join(rw[i:])
        out.append({'w': txt, 't0': off[key] + w['start'], 't1': off[key] + w['end']})
    return out

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: SER; src: url(fonts/InstrumentSerif-Italic.ttf); }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1920px; height:1080px; overflow:hidden; background:#000; }
#root { position:relative; width:1920px; height:1080px; overflow:hidden; color:#fff; font-family: IXB, sans-serif; background:#000; }
.clip { position:absolute; }
#vid { left:0; top:0; width:1920px; height:1080px; object-fit:cover; }
#vign { left:0; top:0; width:1920px; height:1080px; background: radial-gradient(ellipse 1300px 820px at 50% 48%, rgba(0,0,0,0) 62%, rgba(0,0,0,.42) 100%),
  linear-gradient(180deg, rgba(0,0,0,.35) 0%, rgba(0,0,0,0) 16%, rgba(0,0,0,0) 74%, rgba(0,0,0,.45) 100%); }
#ai { right:34px; top:30px; padding:9px 18px; border-radius:999px; background:rgba(8,10,16,.55); border:1px solid rgba(255,255,255,.25); font-family:ISB; font-size:21px; color:rgba(255,255,255,.92); }
.chip { left:34px; top:28px; display:flex; align-items:center; gap:14px; padding:10px 24px 10px 12px; border-radius:18px; background:rgba(8,10,16,.62);
  border:1px solid rgba(255,255,255,.18); box-shadow:0 10px 30px rgba(0,0,0,.35); }
.chip .e { width:52px; height:52px; border-radius:14px; background:linear-gradient(140deg,#3b82f6,#1d4ed8); display:flex; align-items:center; justify-content:center; font-size:30px; }
.chip .n { font-family:ISB; font-size:17px; letter-spacing:3px; color:#93c5fd; } .chip .p { font-family:IDB; font-size:32px; line-height:1.05; }
.call { right:60px; top:150px; padding:16px 30px; border-radius:20px; background:linear-gradient(135deg,rgba(59,130,246,.95),rgba(29,78,216,.95));
  font-family:IDB; font-size:44px; box-shadow:0 0 40px rgba(59,130,246,.55), 0 18px 40px rgba(0,0,0,.4); }
.call.c2 { top:250px; } .call.c3 { top:350px; }
.cap { left:0; width:1920px; bottom:70px; text-align:center; }
.cap .pill { display:inline-block; padding:10px 26px 14px; border-radius:18px; background:rgba(0,0,0,.55); font-family:IDB; font-size:58px; line-height:1.15;
  text-shadow:0 4px 0 rgba(0,0,0,.6); max-width:1500px; }
.cap span { margin:0 9px; }
#hook { left:0; width:1920px; top:84px; text-align:center; }
#hook .h1 { display:inline-block; font-family:IDB; font-size:96px; line-height:1; padding:16px 38px 22px; background:#2563eb; border-radius:26px; transform:rotate(-1.5deg);
  box-shadow:0 0 60px rgba(37,99,235,.6), 0 22px 50px rgba(0,0,0,.5); }
#hook .h2 { font-family:IDB; font-size:54px; margin-top:20px; text-shadow:0 5px 0 #000, 0 0 30px rgba(0,0,0,.8); }
#title { left:0; width:1920px; top:150px; text-align:center; }
#title .t1 { font-family:ISB; font-size:30px; letter-spacing:12px; color:#bfdbfe; text-shadow:0 3px 12px rgba(0,0,0,.7); }
#title .t2 { font-family:IDB; font-size:150px; line-height:1; margin-top:8px; text-shadow:0 10px 0 rgba(0,0,0,.55), 0 0 50px rgba(0,0,0,.6); }
#title .t2 b { color:#60a5fa; }
#title .t3 { display:inline-block; margin-top:18px; font-family:ISB; font-size:26px; padding:8px 18px; border-radius:999px; background:rgba(0,0,0,.5); }
#tease { right:60px; top:150px; padding:14px 26px; border-radius:18px; background:#f59e0b; color:#111; font-family:IDB; font-size:40px; transform:rotate(2deg);
  box-shadow:0 14px 40px rgba(0,0,0,.45); }
#gn { left:0; width:1920px; top:120px; text-align:center; }
#gn div { display:inline-block; font-family:IDB; font-size:120px; padding:18px 50px 26px; border-radius:30px; background:rgba(10,14,40,.7); border:2px solid rgba(147,197,253,.5);
  text-shadow:0 0 40px rgba(96,165,250,.9); }
#end { left:0; width:1920px; top:110px; text-align:center; }
#end .e1 { font-family:IDB; font-size:84px; text-shadow:0 6px 0 #000, 0 0 40px rgba(0,0,0,.8); }
#end .e2 { display:inline-flex; gap:22px; margin-top:26px; }
#end .e2 div { padding:14px 28px; border-radius:18px; font-family:IDB; font-size:40px; background:#dc2626; box-shadow:0 12px 30px rgba(0,0,0,.45); }
#end .e2 div.b { background:#2563eb; }
#end .e3 { margin-top:22px; font-family:ISB; font-size:30px; text-shadow:0 3px 10px #000; }
.sweep { left:-500px; top:0; width:360px; height:1080px; background:linear-gradient(90deg,rgba(255,255,255,0),rgba(255,255,255,.55),rgba(255,255,255,0)); transform:skewX(-14deg); }
'''
H, J = [], []
def clip(id_, a, b, inner='', cls='', track=2):
    H.append(f'<div id="{id_}" class="clip {cls}" data-start="{a:.3f}" data-duration="{max(0.04, b - a):.3f}" data-track-index="{track}">{inner}</div>')
def pop(sel, at, d, fr, to, ease='power3.out'):
    J.append(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{at:.3f});')

H.append(f'<video id="vid" class="clip" data-start="0" data-duration="{TOT:.3f}" data-track-index="0" src="media/tour.mp4" muted playsinline></video>')
clip('vign', 0, TOT, track=1)
clip('ai', 0, TOT, '🤖 AI-generated creator · virtual 3D home', track=9)
# cold-open hook (frame 1 text)
w0 = off['welcome']
clip('hook', 0, w0 - 0.05, '<div class="h1">EK CLICK = POORA GHAR ON 👆</div><div class="h2">AI creator ka smart ghar 🏡</div>', track=6)
pop('#hook .h1', 0.0, 0.35, 'scale:1.4,opacity:0', 'scale:1,opacity:1', 'back.out(1.8)'); pop('#hook .h2', 0.2, 0.35, 'y:30,opacity:0', 'y:0,opacity:1')
# title card on the welcome drone shot
wl = meta['welcome']['words']; tt0 = w0 + 0.1; tt1 = w0 + wl[4]['start'] + 1.4
clip('title', tt0, tt1, '<div class="t1">WELCOME TO</div><div class="t2">AVIR’S <b>HOME TOUR</b></div><div class="t3">🤖 AI-generated creator · virtual 3D home</div>', track=6)
pop('#title .t1', tt0, 0.35, 'y:-30,opacity:0', 'y:0,opacity:1'); pop('#title .t2', tt0 + 0.1, 0.5, 'scale:1.5,opacity:0', 'scale:1,opacity:1', 'back.out(1.7)')
pop('#title .t3', tt0 + 0.5, 0.35, 'opacity:0', 'opacity:1', 'none'); J.append(f'tl.to("#title",{{opacity:0,y:-30,duration:0.3}},{tt1 - 0.3:.3f});')
ts0 = w0 + wl[16]['start'] - 0.1
clip('tease', ts0, off['society'] + 0.6, '👀 Surprise last mein!', track=7); pop('#tease', ts0, 0.4, 'scale:0,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
# chapter chips + sweeps on scene changes
num = 0; last = None
for n in TS.ORDER:
    e, p = CHIP[n]
    if p == last: continue
    last = p; num += 1; a = off[n]; nxt = [off[m] for m in TS.ORDER if off[m] > a and CHIP[m][1] != p]; b = nxt[0] if nxt else TOT - 5.0
    if n == 'welcome': a = tt1 - 0.2
    clip(f'ch_{n}', a, b, f'<span class="e">{e}</span><div><div class="n">ROOM {num:02d}</div><div class="p">{html.escape(p)}</div></div>', cls='chip', track=5)
    pop(f'#ch_{n}', a + 0.05, 0.4, 'x:-90,opacity:0', 'x:0,opacity:1')
for key, src, fa, fb in seq[2:]:
    a = off[key]; clip(f'sw_{key}', a - 0.12, a + 0.32, cls='sweep', track=8)
    J.append(f'tl.fromTo("#sw_{key}",{{x:0}},{{x:2700,duration:0.42,ease:"power2.inOut"}},{a - 0.12:.3f});')
# smart-home callouts
SFX = {'whoosh': [off[k] for k, *_ in seq[2:]], 'click': [], 'chime': [], 'impact': [], 'riser': [], 'typing': [], 'coin': [], 'rimshot': []}
MARKSETS = [('cold', off['cold'] - COLD[0], [m for m in meta['living']['marks'] if COLD[0] <= m[0] <= COLD[1]])] + [(n, off[n], meta[n]['marks']) for n in TS.ORDER]
for n, base, marks in MARKSETS:
    k = 0
    for (tm, snd, label) in marks:
        at = base + tm
        if snd in ('tap', 'click', 'key'): SFX['click'].append(at)
        elif snd in ('chime', 'fire'): SFX['chime'].append(at)
        elif snd == 'impact': SFX['impact'].append(at)
        elif snd == 'whoosh': SFX['whoosh'].append(at)
        if label and n != 'good_night':
            cid = f'cl{len(H)}'; clip(cid, at, at + 2.4 - 0.2 * k, html.escape(label), cls=f'call c{k + 1}', track=7)
            pop(f'#{cid}', at, 0.35, 'x:80,opacity:0,scale:.8', 'x:0,opacity:1,scale:1', 'back.out(2)'); J.append(f'tl.to("#{cid}",{{opacity:0,x:40,duration:0.25}},{at + 2.15 - 0.2 * k:.3f});'); k += 1
        elif label:
            clip('gn', at, at + 2.8, f'<div>{html.escape(label)}</div>', track=7)
            pop('#gn div', at, 0.6, 'scale:.6,opacity:0', 'scale:1,opacity:1', 'back.out(1.6)'); J.append(f'tl.to("#gn",{{opacity:0,duration:0.4}},{at + 2.4:.3f});')
# captions
def groups(words, maxw=6, maxc=34):
    gs, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or sum(len(x['w']) + 1 for x in cur) + len(w['w']) > maxc): gs.append(cur); cur = []
        cur.append(w)
        if w['w'] and w['w'][-1] in '?!.,…' and len(cur) >= 2: gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
END0 = TOT - 4.6
k = 0; ncap = 0
for key, *_ in seq:
    ws = [w for w in words_for(key) if w['w']]; gs = groups(ws)
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.05; t1 = min(gs[gi + 1][0]['t0'] - 0.05 if gi + 1 < len(gs) else g[-1]['t1'] + 0.35, TOT)
        if key == 'cold': t0 = max(t0, 0.0)
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"])}</span>' for j, w in enumerate(g))
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=4); ncap += 1
        J.append(f'tl.fromTo("#c{k} .pill",{{y:12,opacity:0}},{{y:0,opacity:1,duration:0.12}},{t0:.3f});')
        for j, w in enumerate(g):
            J.append(f'tl.set("#w{k}_{j}",{{color:"#7dd3fc"}},{w["t0"]:.3f});tl.set("#w{k}_{j}",{{color:"#ffffff"}},{max(w["t0"] + 0.01, w["t1"]):.3f});')
        k += 1
# end card
clip('end', END0, TOT, '<div class="e1">Kaunsa room sabse best laga? 👇</div><div class="e2"><div>💬 Comment karo</div><div class="b">🔔 Subscribe @unfilteredavir</div></div>'
     '<div class="e3">Next: Avir ki gaadi mein ride 🚗 · 🤖 AI-generated creator, virtual home</div>', track=6)
pop('#end .e1', END0, 0.45, 'y:-40,opacity:0', 'y:0,opacity:1'); pop('#end .e2 div:nth-child(1)', END0 + 0.25, 0.35, 'scale:0', 'scale:1', 'back.out(2.4)')
pop('#end .e2 div:nth-child(2)', END0 + 0.4, 0.35, 'scale:0', 'scale:1', 'back.out(2.4)'); pop('#end .e3', END0 + 0.6, 0.35, 'opacity:0', 'opacity:1', 'none')

page = f'''<!doctype html><html lang="hi"><head><meta charset="UTF-8"><meta name="viewport" content="width=1920, height=1080">
<script src="gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOT:.3f}" data-width="1920" data-height="1080">
{chr(10).join(H)}
</div><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
tl.set({{}}, {{}}, {TOT:.3f}); window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
(HF / 'index.html').write_text(page)
# audio plan: voices = each scene's own slice; cold open = the cold_open line
lc = LINES['cold_open']
VOICE = sys.argv[sys.argv.index('--voice') + 1] if '--voice' in sys.argv else str(WORK / 'voice_full.mp3')
# Each clip holds ONLY its own line: the engine's voice.wav runs for the whole scene and so
# bleeds into the next line, which the next scene then plays again (heard twice).
STARTS = sorted(l['start'] for l in LINES.values())
def line_cut(st, line, out, tail=0.25):
    nxt = next((s for s in STARTS if s > line['start'] + 0.01), 1e9)
    end = min(line['end'] + tail, nxt - 0.04); d = end - max(0, st)
    af = f'afade=t=out:st={max(0, d - 0.08):.3f}:d=0.08' + (f',adelay={int(-st * 1000)}' if st < 0 else '')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', f'{max(0, st):.3f}', '-t', f'{d:.3f}', '-i', VOICE, '-ac', '1', '-ar', '48000', '-af', af, str(out)], check=True)
    return str(out)
voices = [[line_cut(lc['start'] - 0.13, lc, WORK / 'cold_voice.wav'), off['cold'], 1.0]]
for n in TS.ORDER:
    ln = LINES.get(TS.LINE_OF.get(n, n))
    if ln: voices.append([line_cut(ln['start'] - TS.LEAD.get(n, 0.3), ln, WORK / n / 'voice_line.wav'), off[n], 1.0])
gn = off['good_night'] + next(m[0] for m in meta['good_night']['marks'] if m[1] == 'tap')
plan = [[0.0, off['welcome'], 0.55, 'bright'], [off['welcome'], gn - 2.5, 0.48, 'full'], [gn - 2.5, gn + 0.2, 0.5, 'pad'], [gn + 0.2, TOT, 0.6, 'bright']]
json.dump({'total': TOT, 'voices': voices, 'plan': plan, 'clear': True, 'ev': SFX}, open(HF / 'edit.json', 'w'), indent=1)
def ts(x): return f'{int(x // 60)}:{int(x % 60):02d}'
(HF / 'chapters.txt').write_text('\n'.join(f'{ts(0 if k == "cold" else off[k])} {name}' for k, name in CHAPTERS) + '\n')
print('ok total', round(TOT, 2), 'captions', ncap, 'cold', [round(x, 2) for x in COLD])
