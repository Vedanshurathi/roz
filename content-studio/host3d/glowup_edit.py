#!/usr/bin/env python3
"""Reel 16 ("2026 -> 2027 glow-up") — HyperFrames edit (1080x1920).
Avir full-screen: 2026 = dull/cold/tired, then a BURN transition, then 2027 = vibrant/glowing "new me" with glow-up chips.
  python3 glowup_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html, random
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
BURN = wt(2, 'जला') if any('जला' in w['w'] for w in L[2]['words']) else st(2) + 0.6   # moment 2026 burns -> 2027
rng = random.Random(2027)

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#06060a; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#cold { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(20,40,80,.45), rgba(6,10,24,.5)); mix-blend-mode:multiply; }
#vig { left:0; top:0; width:1080px; height:1920px; background: radial-gradient(ellipse 820px 980px at 50% 42%, rgba(0,0,0,0) 46%, rgba(0,0,0,.5) 100%); }
#warm { left:0; top:0; width:1080px; height:1920px; opacity:0; background: radial-gradient(ellipse 900px 1000px at 50% 36%, rgba(255,180,80,.30), rgba(255,90,140,.14) 55%, rgba(0,0,0,0) 78%); mix-blend-mode:screen; }
#burn { left:0; top:0; width:1080px; height:1920px; opacity:0; background: linear-gradient(0deg, rgba(255,120,20,.9), rgba(255,60,10,.5) 40%, rgba(255,200,60,0) 75%); mix-blend-mode:screen; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#5a6b8a,#ff8a3d,#ffcc55); transform-origin:0 50%; }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(6,6,10,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#yr { left:0; width:1080px; top:300px; text-align:center; z-index:2; }
#yr .big { font-family:IDB; font-size:300px; line-height:1; letter-spacing:4px; }
.lab { position:absolute; left:0; width:1080px; text-align:center; }
.lab .p { display:inline-block; padding:12px 30px 14px; border-radius:18px; font-family:IDB; font-size:52px; box-shadow:0 12px 40px rgba(0,0,0,.5); }
#hook { left:0; width:1080px; top:110px; text-align:center; }
#hook .h2 { font-family:IDB; font-size:76px; line-height:1.05; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85); } #hook .h2 b{color:#ff8a3d} #hook .h2 i{font-style:normal;color:#7cc4ff}
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:44px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
.gchip { position:absolute; padding:14px 26px; border-radius:20px; font-family:IDB; font-size:46px; background:rgba(255,204,85,.16); border:2px solid #ffcc55; color:#fff; box-shadow:0 10px 30px rgba(0,0,0,.5); white-space:nowrap; }
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(6,6,10,.66); }
.cap span { display:inline-block; margin:0 7px; font-size:54px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
#cmt { left:0; width:1080px; top:1500px; text-align:center; }
#send { left:40px; top:1620px; width:1000px; text-align:center; }
#flash { left:0; top:0; width:1080px; height:1920px; background:#fff; opacity:0; }
'''
H, J = [], []
def clip(id_, t0, t1, inner='', cls='', track=3, style=''):
    sa = f' style="{style}"' if style else ''
    H.append(f'<div id="{id_}" class="clip {cls}"{sa} data-start="{t0:.3f}" data-duration="{max(0.05, t1 - t0):.3f}" data-track-index="{track}">{inner}</div>')
def js(s): J.append(s)
def pop(sel, t, d=0.35, fr='y:40,opacity:0', to='y:0,opacity:1', ease='back.out(1.7)'):
    js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{t:.3f});')
def punch(t, s=1.05, el='#avir'): js(f'tl.fromTo("{el}",{{scale:{s}}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.5, col='#fff'): js(f'tl.set("#flash",{{background:"{col}"}},{max(0,t-0.01):.3f});tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.22,immediateRender:false}},{t:.3f});')

cf_i = [0]; CFCOL = ['#ff8a3d', '#ffcc55', '#ff5e8a', '#7cc4ff', '#8affc0', '#ffffff']
ASH = ['#6b7280', '#565d6b', '#7a8290', '#4b515c']
def confetti(t0, t1, n=70, cols=None, op=0.92):
    cols = cols or CFCOL
    for _ in range(n):
        cid = f'cf{cf_i[0]}'; cf_i[0] += 1
        x = rng.randint(10, 1060); col = rng.choice(cols); w = rng.randint(14, 26); h = rng.randint(20, 40)
        delay = t0 + rng.uniform(0, max(0.1, (t1 - t0) - 1.8)); dur = rng.uniform(1.9, 3.0); sway = rng.randint(-80, 80); rot = rng.randint(300, 1000)
        H.append(f'<div class="clip" id="{cid}" style="left:{x}px;top:-40px;width:{w}px;height:{h}px;background:{col};border-radius:3px;opacity:{op};mix-blend-mode:screen" data-start="{delay:.3f}" data-duration="{dur+0.3:.3f}" data-track-index="7"></div>')
        js(f'tl.fromTo("#{cid}",{{y:0,x:0,rotation:0}},{{y:2010,x:{sway},rotation:{rot},duration:{dur:.2f},ease:"none",immediateRender:false}},{delay:.3f});')

# base: Avir + grading overlays
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
js('tl.set("#avir",{filter:"grayscale(0.42) brightness(0.84) saturate(0.6) contrast(1.05)"},0);')
js(f'tl.set("#avir",{{filter:"saturate(1.38) brightness(1.12) contrast(1.05)"}},{BURN:.3f});')          # glow-up grade snaps at the burn (flash masks it)
clip('cold', 0, BURN, track=1); js(f'tl.to("#cold",{{opacity:0,duration:0.2}},{BURN-0.1:.3f});')
clip('vig', 0, BURN, track=1); js(f'tl.to("#vig",{{opacity:0.3,duration:0.3}},{BURN:.3f});')
clip('warm', BURN - 0.1, TOT, track=1); js(f'tl.fromTo("#warm",{{opacity:0}},{{opacity:1,duration:0.4,immediateRender:false}},{BURN:.3f});')
js(f'tl.to("#warm",{{opacity:0.8,duration:1.0,yoyo:true,repeat:{int((TOT-BURN)/1.0)+2},ease:"sine.inOut"}},{BURN+0.4:.3f});')  # glow pulse
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=10)
clip('flash', 0, TOT, track=12)

# hook (line 0)
clip('hook', 0, st(1) + 0.2, '<div class="h2"><b>2026</b> wale tum<br>vs <i>2027</i> wale tum 🔥</div>', track=5)
pop('#hook .h2', 0.1, 0.4, 'y:-30,opacity:0', 'y:0,opacity:1', 'back.out(1.8)')

# 2026 phase label + watermark (lines 0-2 up to burn)
clip('y26', 0.3, BURN, '<div class="big" style="color:rgba(140,150,170,.22);text-shadow:0 6px 0 rgba(0,0,0,.4)">2026</div>', track=2, style='left:0;width:1080px;top:720px;text-align:center')
clip('l26', st(1) - 0.05, BURN, '<div class="p" style="background:rgba(40,50,70,.85);border:2px solid rgba(160,180,210,.5)">😮‍💨 2026 wala tum</div>', cls='lab', track=6, style='top:540px')
pop('#l26 .p', st(1), 0.35, 'scale:.6,opacity:0', 'scale:1,opacity:1', 'back.out(2)')

# BURN transition
clip('burn', BURN - 0.15, BURN + 0.9, track=4)
js(f'tl.fromTo("#burn",{{opacity:0,y:300}},{{opacity:1,y:0,duration:0.3,ease:"power2.out",immediateRender:false}},{BURN-0.12:.3f});')
js(f'tl.to("#burn",{{opacity:0,y:-200,duration:0.5,ease:"power2.in"}},{BURN+0.25:.3f});')
clip('fire', BURN - 0.1, BURN + 0.8, '<div style="font-size:150px;filter:drop-shadow(0 0 30px rgba(255,120,20,.9))">🔥🔥🔥</div>', track=6, style='left:0;width:1080px;top:820px;text-align:center')
js(f'tl.fromTo("#fire div",{{scale:0.3,opacity:0,y:120}},{{scale:1.1,opacity:1,y:0,duration:0.4,ease:"back.out(2)",immediateRender:false}},{BURN-0.1:.3f});')
js(f'tl.to("#fire div",{{scale:1.4,opacity:0,duration:0.4,immediateRender:false}},{BURN+0.35:.3f});')
flash(BURN, 0.7, '#ffb347'); punch(BURN, 1.12)

# 2027 phase label + glow-up chips (after burn)
clip('l27', BURN + 0.2, en(3) + 0.3, '<div class="p" style="background:linear-gradient(90deg,#ff8a3d,#ff5e8a);box-shadow:0 0 50px rgba(255,138,61,.7)">🔥 2027 wala tum ✨</div>', cls='lab', track=6, style='top:300px')
pop('#l27 .p', BURN + 0.2, 0.4, 'scale:.5,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
GCHIPS = [('💪 Confident', 120, 560), ('🏋️ Fit', 700, 700), ('🧠 Sharp mindset', 90, 1150), ('🔥 Unstoppable', 620, 1280)]
for j, (txt, x, y) in enumerate(GCHIPS):
    cid = f'g{j}'
    clip(cid, st(3) + 0.1 + j * 0.3, en(4) + 0.3, f'<div class="gchip" style="left:{x}px;top:{y}px">{txt}</div>', track=6)
    pop(f'#{cid} .gchip', st(3) + 0.1 + j * 0.3, 0.35, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
confetti(BURN + 0.1, TOT, n=85)
confetti(0.3, BURN, n=40, cols=ASH, op=0.5)   # dull falling ash in the 2026 phase (keeps it moving)
tp = 1.2
while tp < BURN - 0.4: punch(tp, 1.03); tp += 1.6

# CTA (line 6)
CM = max(wt(6, 'कमेंट') - 0.05, TOT - 6.5)
clip('cmt', st(6) + 0.1, TOT, '<span class="chip" style="background:#ff5e8a;font-size:44px">💬 Comment karo: <b>NEW ME</b> ✨</span>', track=7)
pop('#cmt .chip', st(6) + 0.1, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', st(6) + 0.1, TOT, '<span class="chip" style="background:#1A73E8;font-size:37px;line-height:1.25;border-radius:26px">📤 Tag karo / bhejo us dost ko<br>jiska 2027 glow-up pakka hai 🔥</span>', track=7)
pop('#send .chip', wt(6, 'टैग') if any('टैग' in w['w'] for w in L[6]['words']) else st(6) + 0.1, 0.35, 'x:-70,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(st(6) + 0.1, 1.05)
# keep avir lively in 2027 phase
t_ = BURN + 1.0
while t_ < TOT - 0.6: punch(t_, 1.04); t_ += 1.7

# captions
def groups(words, maxw=4, maxc=22):
    gs, cur = [], []
    for w in words:
        if cur and (len(cur) >= maxw or sum(len(x['w']) + 1 for x in cur) + len(w['w']) > maxc): gs.append(cur); cur = []
        cur.append(w)
        if w['w'][-1] in '?!।,…—:' and len(cur) >= 2: gs.append(cur); cur = []
    if cur: gs.append(cur)
    return gs
k = 0
for i, l in enumerate(L):
    gs = groups(l['words'])
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.04; t1 = gs[gi + 1][0]['t0'] - 0.04 if gi + 1 < len(gs) else en(i) + 0.3
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"].strip("“”"))}</span>' for j, w in enumerate(g) if w['w'] != '—')
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=11, style='top:1380px')
        js(f'tl.fromTo("#c{k} .pill",{{y:12,opacity:0}},{{y:0,opacity:1,duration:0.1}},{t0:.3f});')
        for j, w in enumerate(g):
            if w['w'] == '—': continue
            js(f'tl.set("#w{k}_{j}",{{color:"#FFCC00"}},{w["t0"]:.3f});tl.set("#w{k}_{j}",{{color:"#ffffff"}},{max(w["t0"] + 0.01, w["t1"]):.3f});')
        k += 1

page = f'''<!doctype html><html lang="hi"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080, height=1920">
<script src="gsap.min.js"></script><style>{css}</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{TOT:.3f}" data-width="1080" data-height="1920">
{chr(10).join(H)}
</div><script>
window.__timelines = window.__timelines || {{}}; const tl = gsap.timeline({{ paused: true }});
{chr(10).join(J)}
tl.set({{}}, {{}}, {TOT:.3f}); window.__timelines["main"] = tl; tl.seek(0);
</script></body></html>'''
(HF / 'index.html').write_text(page)
ev = {'impact': [0.06, BURN], 'whoosh': [st(1) - 0.12, st(3) - 0.12], 'click': [CM, st(6) + 0.1], 'typing': [],
      'chime': [st(3) + 0.1, st(3) + 0.4], 'coin': [], 'riser': [[BURN - 0.9, BURN]], 'firework': [BURN]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'burn', round(BURN, 2), 'captions', k)
