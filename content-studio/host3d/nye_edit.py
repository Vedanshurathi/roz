#!/usr/bin/env python3
"""Reel 13 ("Happy New Year 2027 — Avir World") — HyperFrames edit (1080x1920).
  0-1   full-screen night skyline (media/city_hero.mp4) + countdown 3-2-1 + FIREWORKS barrage + "HAPPY NEW YEAR 2027".
  2-6   split: Avir below, top panel = "chhod do 2026 / le chalo 2027 / resolution / wish" cards.
  7     cta: skyline + fireworks + comment/send asks.
Fireworks are GSAP-timeline DOM bursts (seek-accurate for HyperFrames).
  python3 nye_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html, math, random
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
C1 = st(2) - 0.15                       # end of the city hook (lines 0-1)
S0, S1 = st(2) - 0.15, st(7) - 0.15     # split (Avir + top panel), lines 2-6
SPLIT_Y, SPLIT_CLIP = 590, 370
rng = random.Random(2027)

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#05060d; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#city, #city2 { left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#topbg { left:0; top:0; width:1080px; height:972px; opacity:0; background: radial-gradient(ellipse 900px 760px at 50% 40%, #16122a, #05060d 78%); }
#seam { left:0; top:960px; width:1080px; height:6px; background:linear-gradient(90deg,#ff5e8a,#ffcc55,#7cc4ff,#b06bff); opacity:0; transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#ffcc55,#ff5e8a,#7cc4ff); transform-origin:0 50%; }
#shade { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 34%, rgba(0,0,0,0) 60%, rgba(0,0,0,.72) 100%); }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(8,6,14,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#recon { right:40px; top:26px; padding:8px 18px; border-radius:999px; background:rgba(8,6,14,.6); border:1px solid rgba(255,255,255,.3); font-family:ISB; font-size:21px; }
#hook { left:0; width:1080px; top:150px; text-align:center; }
#hook .k { display:inline-block; font-family:IDB; font-size:40px; padding:10px 24px 12px; background:#ff5e8a; border-radius:16px; transform:rotate(-2deg); box-shadow:0 0 40px rgba(255,94,138,.6); }
#hook .h2 { font-family:IDB; font-size:82px; line-height:1.05; margin-top:20px; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85); }
#cd { left:0; width:1080px; top:720px; text-align:center; }
#cd .num { font-family:IDB; font-size:360px; line-height:1; color:#fff; text-shadow:0 0 60px rgba(255,204,85,.8), 0 12px 0 #000; }
#hny { left:0; width:1080px; top:560px; text-align:center; }
#hny .big { font-family:IDB; font-size:118px; line-height:1; text-shadow:0 10px 0 #000, 0 0 60px rgba(255,94,138,.7); }
#hny .big b { color:#FFCC55; } #hny .yr { font-family:IDB; font-size:240px; line-height:1; color:#7CC4FF; text-shadow:0 12px 0 #000, 0 0 70px rgba(124,196,255,.8); margin-top:4px; }
.fw { position:absolute; width:0; height:0; }
.fp { position:absolute; left:0; top:0; border-radius:50%; mix-blend-mode:screen; }
.flash2 { position:absolute; border-radius:50%; mix-blend-mode:screen; }
.panel { left:40px; top:120px; width:1000px; height:800px; border-radius:34px; background:linear-gradient(180deg,rgba(18,14,34,.92),rgba(8,7,16,.95)); border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); overflow:hidden; }
.ptitle { position:absolute; left:0; top:60px; width:1000px; text-align:center; font-family:IDB; font-size:76px; }
.ptitle.red { color:#ff6b6b; } .ptitle.grn { color:#5be08a; } .ptitle.yel { color:#FFCC55; }
.item { position:absolute; left:80px; width:840px; padding:18px 28px; border-radius:22px; font-family:IDB; font-size:50px; display:flex; align-items:center; gap:20px; }
.item.no { background:rgba(255,80,80,.12); border:2px solid rgba(255,107,107,.5); }
.item.ok { background:rgba(91,224,138,.12); border:2px solid rgba(91,224,138,.5); }
.center { position:absolute; left:40px; top:120px; width:1000px; height:800px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.center .ic { font-size:120px } .center .t { font-family:IDB; font-size:64px; line-height:1.1; margin-top:8px } .center .t b{color:#FFCC55}
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(8,6,14,.66); }
.cap span { display:inline-block; margin:0 7px; font-size:54px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
#send { left:40px; top:1180px; width:1000px; text-align:center; }
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:44px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
#flash { left:0; top:0; width:1080px; height:1920px; background:#fff; opacity:0; }
'''
H, J = [], []
def clip(id_, t0, t1, inner='', cls='', track=3, style=''):
    sa = f' style="{style}"' if style else ''
    H.append(f'<div id="{id_}" class="clip {cls}"{sa} data-start="{t0:.3f}" data-duration="{max(0.05, t1 - t0):.3f}" data-track-index="{track}">{inner}</div>')
def js(s): J.append(s)
def pop(sel, t, d=0.35, fr='y:40,opacity:0', to='y:0,opacity:1', ease='back.out(1.7)'):
    js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{t:.3f});')
def out(sel, t, d=0.25): js(f'tl.to("{sel}",{{opacity:0,duration:{d}}},{t:.3f});')
def punch(t, s=1.07, el='#avir'): js(f'tl.fromTo("{el}",{{scale:{s}}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.4): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.18,immediateRender:false}},{t:.3f});')

fw_i = [0]
PAL = {'gold': '#ffd36a', 'pink': '#ff5e8a', 'blue': '#7cc4ff', 'green': '#8affc0', 'purple': '#c08aff', 'white': '#ffffff'}
def burst(t, cx, cy, color='gold', n=26, r=250, size=12, shell=True, dur=1.25):
    fid = f'fw{fw_i[0]}'; fw_i[0] += 1; col = PAL.get(color, color)
    parts = ''.join(f'<div class="fp" id="{fid}p{j}" style="width:{size}px;height:{size}px;background:radial-gradient(circle,#fff 0%,{col} 55%,rgba(0,0,0,0) 72%);box-shadow:0 0 14px {col}"></div>' for j in range(n))
    flash_el = f'<div class="flash2" id="{fid}f" style="left:{-120}px;top:{-120}px;width:240px;height:240px;background:radial-gradient(circle,{col} 0%,rgba(0,0,0,0) 70%);opacity:0"></div>'
    clip(fid, t - (0.42 if shell else 0.02), t + dur + 0.3, parts + flash_el, cls='fw', track=8, style=f'left:{cx}px;top:{cy}px')
    if shell:
        # rising shell streak
        sid = f'{fid}s'
        H.append(f'<div class="clip" id="{sid}" style="left:{cx}px;top:1760px;width:10px;height:10px;border-radius:50%;background:radial-gradient(circle,#fff,{col});box-shadow:0 0 16px {col};mix-blend-mode:screen" data-start="{t-0.42:.3f}" data-duration="0.5" data-track-index="8"></div>')
        js(f'tl.fromTo("#{sid}",{{y:0,opacity:1}},{{y:{cy-1760:.0f},opacity:1,duration:0.4,ease:"power2.out",immediateRender:false}},{t-0.42:.3f});')
        js(f'tl.to("#{sid}",{{opacity:0,duration:0.08}},{t-0.03:.3f});')
    js(f'tl.fromTo("#{fid}f",{{opacity:0.9,scale:0.4}},{{opacity:0,scale:1.4,duration:0.35,ease:"power2.out",immediateRender:false}},{t:.3f});')
    for j in range(n):
        a = (j / n) * 6.283 + rng.uniform(-0.1, 0.1); rr = r * (0.72 + rng.random() * 0.4)
        dx = math.cos(a) * rr; dy = math.sin(a) * rr
        js(f'tl.fromTo("#{fid}p{j}",{{x:0,y:0,opacity:1,scale:1.1}},{{x:{dx:.0f},y:{dy:.0f},opacity:1,scale:0.9,duration:{dur*0.5:.2f},ease:"power2.out",immediateRender:false}},{t:.3f});')
        js(f'tl.to("#{fid}p{j}",{{x:{dx*1.12:.0f},y:{dy + r*0.55:.0f},opacity:0,scale:0.3,duration:{dur*0.6:.2f},ease:"power1.in"}},{t + dur*0.5:.3f});')
    flash(t, 0.22)

cf_i = [0]
CFCOL = ['#ff5e8a', '#ffd36a', '#7cc4ff', '#8affc0', '#c08aff', '#ffffff']
def confetti(t0, t1, n=40):
    for _ in range(n):
        cid = f'cf{cf_i[0]}'; cf_i[0] += 1
        x = rng.randint(10, 1060); col = rng.choice(CFCOL); w = rng.randint(16, 30); h = rng.randint(24, 46)
        delay = t0 + rng.uniform(0, max(0.1, (t1 - t0) - 1.8)); dur = rng.uniform(1.8, 2.8)
        sway = rng.randint(-80, 80); rot = rng.randint(360, 1100)
        H.append(f'<div class="clip" id="{cid}" style="left:{x}px;top:-40px;width:{w}px;height:{h}px;background:{col};border-radius:3px;opacity:0.92;mix-blend-mode:screen" data-start="{delay:.3f}" data-duration="{dur+0.3:.3f}" data-track-index="6"></div>')
        js(f'tl.fromTo("#{cid}",{{y:0,x:0,rotation:0,opacity:0.95}},{{y:2010,x:{sway},rotation:{rot},opacity:0.95,duration:{dur:.2f},ease:"none",immediateRender:false}},{delay:.3f});')

# ---- base layers
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
H.append(f'<video id="city" class="clip" src="media/city_hero.mp4" muted playsinline loop data-start="0" data-duration="{C1 + 0.3:.3f}" data-track-index="1"></video>')
js(f'tl.to("#city",{{opacity:0,duration:0.3}},{C1:.3f});')
clip('shade', 0, C1 + 0.3, track=2); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{C1:.3f});')
clip('topbg', 0, TOT, track=2)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=10)
clip('recon', 0, C1, '🎮 Avir World · game footage', track=10)
clip('flash', 0, TOT, track=12)

# ---- hook (line 0): title over skyline
clip('hook', 0, wt(1, 'तीन') - 0.2 if any('तीन' in w['w'] for w in L[1]['words']) else st(1) + 0.3,
     '<div class="k">🎆 NEW YEAR 2027</div><div class="h2">2026 ka aakhri din…<br>chalo countdown! 🎉</div>', track=6)
js('tl.fromTo("#hook .k",{scale:1.25},{scale:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.2);')
# ---- line 1: countdown 3-2-1 then HAPPY NEW YEAR + fireworks
cdt = wt(1, 'तीन'); two = wt(1, 'दो'); one = wt(1, 'एक'); hny = wt(1, 'हैप्पी')
for val, tt in (('3', cdt), ('2', two), ('1', one)):
    nid = f'cd{val}'
    clip(nid, tt - 0.05, hny - 0.05, f'<div class="num">{val}</div>', track=7, style='left:0;width:1080px;top:720px;text-align:center')
    js(f'tl.fromTo("#{nid} .num",{{scale:1.8,opacity:0}},{{scale:1,opacity:1,duration:0.22,ease:"back.out(2)",immediateRender:false}},{tt-0.05:.3f});')
    js(f'tl.to("#{nid} .num",{{scale:0.6,opacity:0,duration:0.22,ease:"power2.in"}},{tt+0.52:.3f});')
    burst(tt + 0.02, rng.randint(300, 780), rng.randint(430, 620), ['gold', 'pink', 'blue'][int(val) % 3], n=20, r=190)
# HAPPY NEW YEAR reveal + barrage
clip('hny', hny - 0.05, C1 + 0.1, '<div class="big">HAPPY <b>NEW YEAR</b></div><div class="yr">2027</div>', track=7)
js(f'tl.fromTo("#hny .big",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2.2)",immediateRender:false}},{hny-0.05:.3f});')
js(f'tl.fromTo("#hny .yr",{{y:80,opacity:0}},{{y:0,opacity:1,duration:0.45,ease:"back.out(2)",immediateRender:false}},{hny+0.2:.3f});')
flash(hny, 0.55)
bt = hny + 0.05
for k_ in range(10):
    burst(bt, rng.randint(150, 930), rng.randint(280, 620), rng.choice(list(PAL.keys())[:5]), n=rng.randint(30, 40), r=rng.randint(280, 400), size=16)
    bt += rng.uniform(0.26, 0.46)
    if bt > C1 - 0.4: break

# ---- split cards (lines 2-6)
def panel(t0, t1, cls, title, items=None, center=None):
    pid = f'pan_{int(round(t0*100))}'
    inner = f'<div class="ptitle {cls}">{title}</div>'
    if items:
        for j, (ic, tx, kind) in enumerate(items):
            inner += f'<div class="item {kind}" id="{pid}_i{j}" style="top:{230 + j*130}px"><span>{ic}</span><span>{tx}</span></div>'
    if center:
        inner = f'<div class="center"><div class="ic">{center[0]}</div><div class="t">{center[1]}</div></div>'
    clip(pid, t0, t1, inner, cls='panel', track=5)
    pop(f'#{pid}', t0, 0.4, 'y:-50,opacity:0', 'y:0,opacity:1', 'power3.out')
    if items:
        for j in range(len(items)):
            pop(f'#{pid}_i{j}', t0 + 0.35 + j * 0.28, 0.35, 'x:-70,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')

# line2+3: leave in 2026
panel(st(2) - 0.05, st(4) - 0.12, 'red', '2026 mein chhod do ❌',
      [('🧠', 'Overthinking', 'no'), ('🏋️', "'Kal se gym'", 'no'), ('📵', 'Reply ka wait karna', 'no'), ('📱', 'Doom-scrolling', 'no')])
punch(st(3) + 0.2, 1.04)
# line4: take to 2027
panel(st(4) - 0.05, st(5) - 0.12, 'grn', '2027 mein le chalo ✅',
      [('💪', 'Thodi himmat', 'ok'), ('🧘', 'Thoda sabar', 'ok'), ('❤️', 'Apne log', 'ok')])
punch(st(4) + 0.1, 1.05)
# line5: resolution
panel(st(5) - 0.05, st(6) - 0.12, 'yel', '', center=('🎬', 'Mera resolution?<br><b>Har hafte ek nayi cheez</b><br>— aapke liye'))
# line6: wish
panel(st(6) - 0.05, S1 + 0.1, 'yel', 'Aapka 2027 ho 🎉',
      [('😌', 'Kam tension', 'ok'), ('😄', 'Zyada khushi', 'ok'), ('🏆', 'Bahut saari jeet', 'ok')])
for dt in (0.3, 1.3, 2.3):
    if st(6) + dt < S1 - 0.3: burst(st(6) + dt, rng.randint(180, 900), rng.randint(180, 360), rng.choice(['gold', 'pink', 'blue', 'green']), n=18, r=150, size=9)
# keep the split section alive: confetti rain + periodic Avir punches
confetti(S0 + 0.3, S1 - 0.2, n=95)
t_ = S0 + 1.4
while t_ < S1 - 0.6:
    punch(t_, 1.05); t_ += 1.7

# ---- cta (line 7): skyline + fireworks + asks
H.append(f'<video id="city2" class="clip" src="media/city_hero.mp4" muted playsinline loop data-start="{S1:.3f}" data-duration="{TOT - S1:.3f}" data-track-index="1"></video>')
pop('#city2', S1, 0.4, 'opacity:0', 'opacity:1', 'power2.out')
clip('hny2', S1 + 0.1, TOT, '<div style="position:absolute;left:0;top:150px;width:1080px;text-align:center;font-family:IDB;font-size:96px;text-shadow:0 8px 0 #000,0 0 50px rgba(255,94,138,.6)">HAPPY NEW YEAR<br><span style="color:#FFCC55;font-size:140px">2027 🎆</span></div>', track=7)
pop('#hny2 div', S1 + 0.1, 0.4, 'scale:0.6,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
CM = max(wt(7, 'कमेंट') - 0.05, TOT - 9.0)
clip('cmt', CM, TOT, '<span class="chip" style="background:#ff5e8a;font-size:44px">💬 Apna 2027 resolution comment karo 👇</span>', track=7, style='left:0;width:1080px;top:1360px;text-align:center')
pop('#cmt .chip', CM, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', en(7) - 1.6, TOT, '<span class="chip" style="background:#1A73E8;font-size:38px;line-height:1.25;border-radius:26px">📤 Ye reel us dost ko bhejo<br>jise New Year wish karni hai 🎆</span>', track=5, style='left:40px;top:1180px;width:1000px;text-align:center')
pop('#send .chip', en(7) - 1.6, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
bt = S1 + 0.2
while bt < TOT - 0.5:
    burst(bt, rng.randint(160, 920), rng.randint(300, 640), rng.choice(list(PAL.keys())[:5]), n=rng.randint(28, 38), r=rng.randint(260, 380), size=15)
    bt += rng.uniform(0.45, 0.8)

# ---- word captions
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
    if i == 1: continue   # countdown line: no captions (big numbers instead)
    gs = groups(l['words'])
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.04; t1 = gs[gi + 1][0]['t0'] - 0.04 if gi + 1 < len(gs) else en(i) + 0.3
        top = 980 if S0 <= t0 < S1 else 1480
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"].strip("“”"))}</span>' for j, w in enumerate(g) if w['w'] != '—')
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=11, style=f'top:{top}px')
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
ev = {'impact': [hny, st(4) + 0.05], 'whoosh': [C1, st(2) - 0.12, st(4) - 0.12, st(5) - 0.12, st(6) - 0.12, S1],
      'click': [CM, en(7) - 1.6], 'typing': [],
      'chime': [cdt, two, one], 'coin': [],
      'riser': [[cdt - 0.3, hny]], 'firework': [hny, hny + 0.6, hny + 1.2, S1 + 0.3, S1 + 1.0]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'cityhook', round(C1, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k, 'fireworks', fw_i[0])
