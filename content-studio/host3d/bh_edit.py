#!/usr/bin/env python3
"""Long video 1 ("Black hole mein gire toh?") — 16:9 edit plan + HyperFrames overlay page (1920x1080).
The picture is one base video (bh_base.py) that cuts between the 3D scene clips (bh3d.py, stretched to the voice) and
Avir (Remotion BhAvir, rendered only where he is on screen). This page adds the AI label, chapter cards, fact chips with
sources, word captions and the CTA on top.
Writes <hf_dir>/index.html, edit.json (voice + SFX cues for reel3_audio.py), edl.json (base cut list) and
avir_ranges.txt (Avir frame ranges to render).
  python3 bh_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, math, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
HF.mkdir(parents=True, exist_ok=True)
FPS = 24
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub):
    r = next((w['t0'] for w in L[i]['words'] if sub.lower() in w['w'].lower()), None)
    assert r is not None, (i, sub)
    return r

# ---------------- cut list: ('B', scene, t0, t1) = 3D clip stretched to fit, ('A', None, t0, t1) = Avir
CLIP_LEN = {'fall': 8, 'friend': 6, 'collapse': 7, 'telescopes': 7, 'ring': 6, 'drives': 7, 'galaxy': 6, 'merge': 8, 'ligo': 6,
            'lensing': 7, 'clocks': 6, 'spaghetti': 8, 'smallbig': 7, 'inside': 5, 'sun': 8}
s = lambda i: st(i) - 0.1
EDL = [
    ('B', 'fall', 0.0, 6.0), ('B', 'friend', 6.0, s(1)),
    ('A', None, s(1), s(2)),
    ('B', 'collapse', s(2), st(2) + 8.3), ('A', None, st(2) + 8.3, s(4)),
    ('B', 'telescopes', s(4), st(5) - 1.3), ('B', 'ring', st(5) - 1.3, st(5) + 5.9), ('A', None, st(5) + 5.9, st(6) + 2.5),
    ('B', 'drives', st(6) + 2.5, st(6) + 10.9), ('A', None, st(6) + 10.9, s(7)),
    ('B', 'galaxy', s(7), s(8)), ('B', 'merge', s(8), s(9)),
    ('B', 'ligo', s(9), st(9) + 7.7), ('A', None, st(9) + 7.7, st(10) + 2.0),
    ('B', 'lensing', st(10) + 2.0, s(11)), ('B', 'clocks', s(11), st(11) + 7.7), ('A', None, st(11) + 7.7, s(12)),
    ('B', 'friend', s(12), s(13)), ('A', None, s(13), st(13) + 2.0), ('B', 'spaghetti', st(13) + 2.0, s(14)),
    ('B', 'smallbig', s(14), s(15)), ('B', 'inside', s(15), s(16)), ('B', 'sun', s(16), s(17)),
    ('A', None, s(17), TOT),
]
for a, b in zip(EDL, EDL[1:]): assert abs(a[3] - b[2]) < 1e-6, (a, b)
edl = []
for kind, sc, t0, t1 in EDL:
    e = {'kind': kind, 't0': round(t0, 3), 't1': round(t1, 3)}
    if kind == 'B':
        d = t1 - t0; e['scene'] = sc; e['stretch'] = round(max(1.0, d / CLIP_LEN[sc]), 4); e['offset'] = 0.0
        assert e['stretch'] < 1.5, (sc, e['stretch'])
    edl.append(e)
json.dump(edl, open(HF / 'edl.json', 'w'), indent=1)
rng = [(max(0, int(e['t0'] * FPS) - 3), min(math.ceil(TOT * FPS) - 1, int(e["t1"] * FPS) + 3)) for e in edl if e['kind'] == 'A']
(HF / 'avir_ranges.txt').write_text('\n'.join(f'{a} {b}' for a, b in rng) + '\n')
CUTS = [e['t0'] for e in edl[1:]]
AV = [(e['t0'], e['t1']) for e in edl if e['kind'] == 'A']
on_avir = lambda t: any(a <= t < b for a, b in AV)

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1920px; height:1080px; overflow:hidden; background:#000; }
#root { position:relative; width:1920px; height:1080px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#000; }
.clip { position:absolute; }
#base { left:0; top:0; width:1920px; height:1080px; object-fit:cover; transform-origin:50% 45%; }
#vig { left:0; top:0; width:1920px; height:1080px; background: radial-gradient(ellipse 1300px 820px at 50% 46%, rgba(0,0,0,0) 60%, rgba(0,0,0,.45) 100%); }
#shade { left:0; top:0; width:1920px; height:1080px; background: linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 70%, rgba(0,0,0,.55) 100%); }
#prog { left:0; bottom:0; width:1920px; height:6px; background:linear-gradient(90deg,#FF8A1A,#FFD27A,#FFFFFF); transform-origin:0 50%; opacity:.9; }
#ai { left:36px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(8,6,5,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:22px; }
#recon { right:36px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(8,6,5,.6); border:1px solid rgba(255,255,255,.3); font-family:ISB; font-size:22px; }
#title { left:0; width:1920px; top:110px; text-align:center; }
#title .k { display:inline-block; font-family:IDB; font-size:40px; padding:10px 26px 12px; background:#FF6A1A; color:#140a04; border-radius:16px; transform:rotate(-2deg); box-shadow:0 0 50px rgba(255,106,26,.6); }
#title .h2 { font-family:IDB; font-size:104px; line-height:1.0; margin-top:18px; text-shadow:0 8px 0 #000, 0 0 50px rgba(0,0,0,.9); }
#title .h2 b { color:#FFB347; }
.chap { left:0; width:1920px; top:120px; text-align:center; }
.chap .n { display:inline-block; font-family:IDB; font-size:30px; letter-spacing:4px; color:#FFB347; padding:6px 18px; border:2px solid #FFB347; border-radius:12px; background:rgba(8,6,5,.6); }
.chap .t { font-family:IDB; font-size:86px; line-height:1.02; margin-top:14px; text-shadow:0 7px 0 #000, 0 0 40px rgba(0,0,0,.85); }
.chip { display:inline-block; padding:14px 28px; border-radius:22px; font-family:IDB; font-size:44px; line-height:1.15; box-shadow:0 20px 50px rgba(0,0,0,.55); white-space:nowrap; }
.dark { background:rgba(8,6,5,.84); border:2px solid rgba(255,179,71,.85); }
.src { left:36px; bottom:22px; font-family:ISB; font-size:21px; color:rgba(255,255,255,.78); text-shadow:0 2px 6px #000; }
.cap { left:160px; width:1600px; top:900px; display:flex; justify-content:center; }
.cap .pill { max-width:1600px; text-align:center; padding:6px 26px 12px; border-radius:20px; background:rgba(8,6,5,.62); }
.cap span { display:inline-block; margin:0 8px; font-size:52px; line-height:1.3; font-family: IXB, DEV, sans-serif; font-weight:800; }
#flash { left:0; top:0; width:1920px; height:1080px; background:#fff; opacity:0; }
#sub { right:60px; top:700px; }
#sub .b { display:inline-flex; align-items:center; gap:14px; padding:16px 30px; border-radius:16px; background:#FF0033; font-family:IDB; font-size:46px; box-shadow:0 20px 50px rgba(0,0,0,.6); }
'''
H, J = [], []
def clip(id_, t0, t1, inner='', cls='', track=3, style=''):
    sa = f' style="{style}"' if style else ''
    H.append(f'<div id="{id_}" class="clip {cls}"{sa} data-start="{t0:.3f}" data-duration="{max(0.05, t1 - t0):.3f}" data-track-index="{track}">{inner}</div>')
def js(x): J.append(x)
def pop(sel, t, d=0.35, fr='y:40,opacity:0', to='y:0,opacity:1', ease='back.out(1.7)'):
    js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{t:.3f});')
def out(sel, t, d=0.25): js(f'tl.to("{sel}",{{opacity:0,y:-20,duration:{d}}},{t:.3f});')
def punch(t, k=1.06): js(f'tl.fromTo("#base",{{scale:{k}}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.3): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.16,immediateRender:false}},{t:.3f});')

n_chip = [0]
def chip(t0, t1, text, x='center', y=150, cls='dark', color='', size=44, src=None, track=6):
    n_chip[0] += 1; i = f'k{n_chip[0]}'
    st_ = f'background:{color};' if color else ''
    st_ += f'font-size:{size}px;'
    pos = 'left:0;width:1920px;text-align:center;' if x == 'center' else (f'left:{x}px;' if isinstance(x, int) else 'right:60px;')
    clip(i, t0, t1, f'<span class="chip {cls}" style="{st_}">{text}</span>', track=track, style=f'{pos}top:{y}px')
    pop(f'#{i} .chip', t0, 0.35, 'scale:.5,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)'); out(f'#{i} .chip', t1 - 0.25)
    if src: clip(f'{i}s', t0, t1, f'Source: {src}', cls='src', track=7)
def chapter(t0, t1, num, text):
    n_chip[0] += 1; i = f'h{n_chip[0]}'
    clip(i, t0, t1, f'<div class="n">{num}</div><div class="t">{text}</div>', cls='chap', track=5)
    pop(f'#{i}', t0, 0.4, 'scale:1.25,opacity:0', 'scale:1,opacity:1', 'back.out(2)'); out(f'#{i}', t1 - 0.3, 0.3); flash(t0, 0.22)

# ---------------- base layers
H.append(f'<video id="base" class="clip" src="media/base.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
clip('vig', 0, TOT, track=1); clip('shade', 0, TOT, track=1)
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator · Voice: AI', track=8)
for e in edl:
    if e['kind'] == 'B': clip(f"r{int(e['t0'] * 100)}", e['t0'], e['t1'], '🎬 3D animation (illustration)', track=8, style='right:36px;top:28px;padding:8px 18px;border-radius:999px;background:rgba(8,6,5,.6);border:1px solid rgba(255,255,255,.3);font-family:ISB;font-size:22px')
clip('flash', 0, TOT, track=12)
for t in CUTS: flash(t, 0.12)

# ---------------- hook
clip('title', 0.0, s(1) - 0.2, '<div class="k">⚫ BLACK HOLE</div><div class="h2">Black hole mein gire toh…<br>dost ko tum <b>JAME</b> hue dikhoge 🥶</div>', track=5)
js('tl.fromTo("#title .k",{scale:1.3,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"back.out(2.4)"},0.15);')
js('tl.fromTo("#title .h2",{y:40,opacity:0},{y:0,opacity:1,duration:0.4,ease:"back.out(1.7)"},0.35);')
out('#title', s(1) - 0.5, 0.3); flash(0.05, 0.5); punch(wt(0, 'jame'), 1.05)
clip('hsrc', 0.4, s(1), 'Source: NASA (black holes, “frozen stars”) · 3D animation', cls='src', track=7)
chip(wt(1, 'NASA'), s(2), '🛰️ NASA ne simulation banayi', y=150, color='rgba(8,6,5,.84)', src='NASA visualization, “Beyond the brink” (2024)')
punch(wt(1, 'chalo'), 1.05)

# ---------------- chapter 1: what is a black hole
chapter(s(2), s(2) + 2.6, 'CHAPTER 1', 'Black hole hai kya? 🤔')
chip(wt(2, 'gravity'), st(2) + 8.2, '🌀 Itni gravity… roshni bhi bahar nahi! 💡❌', y=150)
chip(st(3), s(4), '❌ roshni &nbsp; ❌ signal &nbsp; ❌ tum', y=150, color='#3a1212', src='NASA, “What is a black hole?”')
punch(wt(3, 'tum'), 1.07)

# ---------------- chapter 2: the first photo + LIGO
chapter(s(4), s(4) + 2.6, 'CHAPTER 2', '2019: PEHLI photo 📸')
chip(wt(4, 'Earth'), st(5) - 1.4, '🌍 Earth jitna bada telescope', y=150, src='Event Horizon Telescope (EHT) collaboration, M87 paper I (2019)')
chip(wt(5, 'M87'), wt(5, 'saadhe') - 0.05, '📍 M87 galaxy', y=150)
chip(wt(5, 'saadhe'), st(5) + 5.9, '⚖️ 6.5 arab × Sun!', y=150, color='#FF6A1A', src='EHT, M87 paper I (2019): 6.5 billion solar masses')
chip(wt(5, '2022'), s(6), '📸 2022: hamari galaxy ka black hole (Sgr A*)', y=150, src='EHT, Sgr A* paper I (2022)')
punch(wt(5, 'saadhe'), 1.06)
chip(wt(6, 'crazy'), st(6) + 2.6, '🤯 Internet se bhej hi nahi sakte the!', y=150)
chip(wt(6, 'petabyte'), st(6) + 10.8, '💾 5+ petabyte → hard drives ✈️', y=150, color='#FF6A1A', src='EHT data paper (arXiv:1910.10193); EHT blog, Dec 2017')
chip(wt(6, 'South'), s(7), '❄️ South Pole: sardiyon mein plane nahi!', y=150)
punch(wt(6, 'petabyte'), 1.06)
chip(wt(7, 'pandrah'), s(8), '📍 Sabse paas: ~1,560 light years (Gaia BH1)', y=150, src='Center for Astrophysics | Harvard & Smithsonian (2022)')
chip(wt(8, 'takkar'), wt(8, 'untees') - 0.05, '💥 2015: takkar SUNI gayi!', y=150, color='#5E5CE6', src='LIGO Caltech, GW150914 detection')
chip(wt(8, 'untees'), s(9), '⚫ 29 + 36 Sun · 1.3 arab light years door', y=150)
punch(wt(8, 'takkar'), 1.06); flash(wt(8, 'takkar'), 0.25)
chip(wt(9, 'chaar'), wt(9, 'proton') - 0.05, '📏 LIGO: 4 km lambi machine', y=150, src='LIGO Caltech')
chip(wt(9, 'proton'), st(9) + 7.6, '🔬 Proton ka 1/1000 hissa!', y=150, color='#FF6A1A')
chip(wt(9, 'Einstein'), s(10), '🧠 Einstein ne 100 saal pehle bataya tha', y=150)

# ---------------- chapter 3: the fall
chapter(s(10), s(10) + 2.1, 'CHAPTER 3', 'Ab chalo ANDAR 🚀')
chip(wt(10, 'ring'), s(11), '💫 Taaron ki roshni mudti hai', y=150)
chip(wt(11, 'chhe'), st(11) + 7.6, '⏰ 6 ghante = 36 minute jawaan!', y=150, color='#FF6A1A', src='NASA black hole visualization (2024)')
punch(wt(11, 'chhattees'), 1.06)
chip(wt(12, 'frozen'), s(13), '🥶 “Frozen stars”', y=150, src='NASA, “What happens when something gets too close to a black hole?”')
chip(wt(13, 'noodle'), wt(13, 'spaghettification') - 0.05, '🍝 Noodle ki tarah!', y=150)
chip(wt(13, 'spaghettification'), s(14), '🍝 SPAGHETTIFICATION', y=150, color='#FF6A1A', src='NASA')
punch(wt(13, 'spaghettification'), 1.07); flash(wt(13, 'spaghettification'), 0.25)
chip(wt(14, 'Chhote'), wt(14, 'Bade') - 0.05, '⚫ Chhota: kinaare se PEHLE 💀', y=150)
chip(wt(14, 'Bade'), s(15), '⚫ Bada: andar… kuch hi second', y=150, src='NASA black hole visualization (2024)')
punch(st(14) + 3.4, 1.05); punch(st(14) + 6.8, 1.05)   # keep the slowed small-vs-big scene moving
chip(wt(15, 'koi'), s(16), '❓ KOI NAHI JAANTA', y=150, color='#5E5CE6')
punch(wt(15, 'koi'), 1.07)

# ---------------- chapter 4: the Sun
chapter(s(16), s(16) + 2.1, 'CHAPTER 4', 'Sun black hole ban jaaye toh? ☀️')
chip(wt(16, 'ghoomti'), s(17), '🌍 Earth ka orbit SAME · bas andhera + thand 🥶', y=150, src='NASA, “10 questions you might have about black holes”')
chip(wt(17, 'NASA'), st(18), '✅ NASA: Sun kabhi black hole NAHI banega', y=150, color='#12331f', src='NASA, “What is a black hole?”')

# ---------------- CTA
CM = wt(18, 'Comment')
chip(CM, TOT, '💬 Comment: HAAN ya NAA? 👇', y=150, color='rgba(8,6,5,.86)', size=50)
SB = wt(18, 'subscribe')
clip('sub', SB - 0.3, TOT, '<span class="b">🔔 SUBSCRIBE</span>', track=6)
pop('#sub .b', SB - 0.3, 0.35, 'x:80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
clip('send', st(18), TOT, '<span class="chip dark" style="font-size:34px">📤 Us dost ko bhejo jo space ka deewana hai</span>', track=6, style='left:60px;top:700px')
pop('#send .chip', st(18) + 0.2, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(CM, 1.05)
for t in (TOT - 2.4, TOT - 1.2):
    js(f'tl.fromTo(["#sub .b","#send .chip"],{{scale:1.08}},{{scale:1,duration:0.35,ease:"power3.out",immediateRender:false,stagger:0.05}},{t:.3f});')

# ---------------- word captions
def groups(words, maxw=6, maxc=40):
    gs, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or sum(len(x['w']) + 1 for x in cur) + len(w['w']) > maxc): gs.append(cur); cur = []
        cur.append(w)
        if w['w'][-1] in '?!।,…—:.' and len(cur) >= 2: gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
k = 0
for i, l in enumerate(L):
    gs = groups(l['words'])
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.04; t1 = gs[gi + 1][0]['t0'] - 0.04 if gi + 1 < len(gs) else en(i) + 0.25
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"].strip("“”"))}</span>' for j, w in enumerate(g) if w['w'] != '—')
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=10)
        js(f'tl.fromTo("#c{k} .pill",{{y:10,opacity:0}},{{y:0,opacity:1,duration:0.1}},{t0:.3f});')
        for j, w in enumerate(g):
            if w['w'] == '—': continue
            js(f'tl.set("#w{k}_{j}",{{color:"#FFB347"}},{w["t0"]:.3f});tl.set("#w{k}_{j}",{{color:"#ffffff"}},{max(w["t0"] + 0.01, w["t1"]):.3f});')
        k += 1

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
ev = {'impact': [0.0, wt(0, 'jame'), wt(8, 'takkar'), wt(13, 'spaghettification')],
      'whoosh': CUTS, 'click': [wt(5, 'saadhe'), wt(6, 'petabyte'), wt(9, 'proton'), wt(11, 'chhattees'), CM],
      'typing': [], 'chime': [wt(17, 'NASA'), SB], 'riser': [[s(10) - 1.2, s(10)], [s(13) + 0.8, wt(13, 'spaghettification')]], 'coin': []}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'tech']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'segments', len(edl), 'avir s', round(sum(b - a for a, b in AV), 1), 'captions', k, 'chips', n_chip[0])
