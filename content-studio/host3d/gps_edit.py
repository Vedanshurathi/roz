#!/usr/bin/env python3
"""Reel 10 ("GPS: Einstein ka raaz") — HyperFrames edit (1080x1920), built on the reel 9 edit.
  0       full-screen 3D (media/hook.mp4): a red pin drifts 10 km from your blue dot on a map, then space: Earth + satellites.
  q       Avir full screen: "par phone ko pata kaise chalta hai?"
  s1–s5   split screen: 3D (media/flow.mp4) satellites broadcast → phone only listens → 4 distances → clock +38 µs/day → corrected.
  cta     send ask + comment ask (Avir full screen).
Writes index.html + edit.json (voice + SFX cues for reel3_audio.py).
  python3 maps_edit.py <data.json> <hf_dir> <voice_track.wav> [city_start_seconds]"""
import json, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
H0 = st(1) - 0.12                                # end of the 3D hook
S0, S1 = st(2) - 0.15, st(7) - 0.15              # split-screen section
SPLIT_Y, SPLIT_CLIP = 590, 370

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#0b0807; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#street { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 45%; }
#topbg { left:0; top:0; width:1080px; height:972px; opacity:0; background: radial-gradient(ellipse 900px 700px at 50% 40%, #12202e, #07090c 75%); }
#seam { left:0; top:960px; width:1080px; height:6px; background:linear-gradient(90deg,#1a73e8,#34c759,#ffcc00,#ff3b30); opacity:0; transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#34c759,#ffcc00,#ff3b30); transform-origin:0 50%; }
#shade { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(0,0,0,.78) 0%, rgba(0,0,0,.25) 24%, rgba(0,0,0,0) 36%, rgba(0,0,0,0) 62%, rgba(0,0,0,.55) 100%); }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(10,8,7,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#recon { right:40px; top:26px; padding:8px 18px; border-radius:999px; background:rgba(10,8,7,.6); border:1px solid rgba(255,255,255,.3); font-family:ISB; font-size:21px; }
#hook { left:0; width:1080px; top:96px; text-align:center; }
#hook .k { display:inline-block; font-family:IDB; font-size:42px; padding:10px 24px 12px; background:#E5322B; border-radius:16px; transform:rotate(-2deg); box-shadow:0 0 40px rgba(229,50,43,.6); }
#hook .h2 { font-family:IDB; font-size:92px; line-height:1.02; margin-top:20px; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85); }
#hook .h2 b { color:#FF4A3D; } #hook .h2 i { font-style:normal; color:#7CC4FF; }
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:44px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
#cnt { left:0; width:1080px; top:150px; text-align:center; }
#cnt .n { font-family:IDB; font-size:200px; line-height:1; text-shadow:0 10px 0 #000, 0 0 60px rgba(60,150,255,.6); }
#cnt .s { font-family:IDB; font-size:46px; margin-top:6px; text-shadow:0 6px 0 #000; }
#heavy { left:0; width:1080px; top:150px; text-align:center; }
#empty { left:0; width:1080px; top:300px; text-align:center; }
#hsrc { left:40px; bottom:40px; font-family:ISB; font-size:22px; color:rgba(255,255,255,.75); text-shadow:0 2px 6px #000; }
#qq { left:0; width:1080px; top:130px; text-align:center; }
#qq .t { font-family:IDB; font-size:96px; line-height:1.02; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8); } #qq .t b { color:#FFCC00; }
.card { left:40px; top:110px; width:1000px; height:830px; border-radius:34px; overflow:hidden; background:#0d1117; border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); }
#cityv { left:40px; top:110px; width:1000px; height:830px; object-fit:cover; border-radius:34px; }
.bar { position:absolute; left:0; top:0; width:1000px; height:96px; display:flex; align-items:center; gap:18px; padding:0 28px; background:linear-gradient(180deg,rgba(5,8,12,.85),rgba(5,8,12,0)); }
.num { width:66px; height:66px; border-radius:18px; display:flex; align-items:center; justify-content:center; font-family:IDB; font-size:40px; color:#0b0807; }
.who { font-family:IDB; font-size:40px; text-shadow:0 3px 8px #000; }
.src { position:absolute; left:24px; bottom:16px; font-family:ISB; font-size:20px; color:rgba(255,255,255,.8); text-shadow:0 2px 6px #000; }
.lab { position:absolute; padding:12px 22px; border-radius:20px; font-family:IDB; font-size:38px; box-shadow:0 14px 36px rgba(0,0,0,.55); white-space:nowrap; }
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(10,8,7,.66); }
.cap span { display:inline-block; margin:0 7px; font-size:54px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
#send { left:40px; top:150px; width:1000px; text-align:center; }
#thela { left:0; width:1080px; top:330px; text-align:center; }
#thela .t { font-family:IDB; font-size:88px; line-height:1.02; text-shadow:0 8px 0 #000; } #thela .t b { color:#FF4A3D; }

#tip { left:40px; width:1000px; top:110px; }
#tip .tc { padding:30px 34px; border-radius:34px; background:rgba(10,8,7,.82); border:3px solid #FF6A1A; box-shadow:0 30px 80px rgba(0,0,0,.6); }
#tip .tt { font-family:IDB; font-size:80px; text-align:center; color:#FFB347; }
#tip .row { margin-top:18px; padding:16px 24px; border-radius:22px; font-family:IDB; font-size:46px; }
#tip .ok { background:#12331f; border:2px solid #4BE08A; } #tip .no { background:#3a1212; border:2px solid #FF4A3D; }
#tip .tsrc { margin-top:14px; font-family:ISB; font-size:22px; color:rgba(255,255,255,.6); text-align:center; }
#steal { left:0; width:1080px; top:150px; text-align:center; }
#steal .t { font-family:IDB; font-size:92px; line-height:1.02; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8); } #steal .t b { color:#FF3B30; }
#flash { left:0; top:0; width:1080px; height:1920px; background:#fff; opacity:0; }
'''
H, J = [], []
def clip(id_, t0, t1, inner='', cls='', track=3, style=''):
    sa = f' style="{style}"' if style else ''
    H.append(f'<div id="{id_}" class="clip {cls}"{sa} data-start="{t0:.3f}" data-duration="{max(0.05, t1 - t0):.3f}" data-track-index="{track}">{inner}</div>')
def js(s): J.append(s)
def pop(sel, t, d=0.35, fr='y:40,opacity:0', to='y:0,opacity:1', ease='back.out(1.7)'):
    js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{t:.3f});')
def hide(sel, t): js(f'tl.set("{sel}",{{opacity:0}},{t:.3f});')
def out(sel, t, d=0.25): js(f'tl.to("{sel}",{{opacity:0,y:-20,duration:{d}}},{t:.3f});')
def punch(t, s=1.07, el='#avir'): js(f'tl.fromTo("{el}",{{scale:{s}}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.35): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.15,immediateRender:false}},{t:.3f});')

# ---- base layers
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
H.append(f'<video id="street" class="clip" src="media/hook.mp4" muted playsinline data-start="0" data-duration="{H0 + 0.3:.3f}" data-track-index="1"></video>')
js(f'tl.to("#street",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('shade', 0, S0 + 0.3, track=2); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{S0:.3f});')
clip('topbg', 0, TOT, track=2)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=8)
clip('recon', 0, H0, '🎬 3D animation', track=8)
clip('flash', 0, TOT, track=12)

# ---- 3D hook (line 0)
clip('hook', 0, H0, '<div class="k">🛰️ GPS KA RAAZ</div><div class="h2">Einstein na hote toh<br>Maps roz <b>10 km</b><br>GALAT 🤯</div>', track=5)
js('tl.fromTo("#hook .k",{scale:1.25},{scale:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.25);')
flash(0.1, 0.5); punch(wt(0, '10'), 1.06, '#street'); punch(wt(0, 'गलत'), 1.05, '#street')
punch(wt(0, 'Einstein'), 1.05, '#street'); punch(wt(0, 'Maps'), 1.05, '#street'); flash(wt(0, 'Maps'), 0.2)
clip('km', wt(0, '10') + 0.2, H0, '<span class="chip" style="background:#FF3B30;font-size:44px">📍 ❌ 10 km door!</span>', track=6,
     style='left:0;width:1080px;top:1180px;text-align:center')
pop('#km .chip', wt(0, '10') + 0.2, 0.3, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)')
clip('hsrc', 0.3, H0, 'Source: gps.gov · Physics Today (relativity & GPS) · 3D animation', track=7)

# ---- question (Avir full screen)
clip('qq', H0 + 0.05, S0 + 0.1, '<div class="t" style="font-size:82px">Phone ko 📍 <b>LOCATION</b><br>kaise pata? 🤔</div>', track=5)
pop('#qq', H0 + 0.1, 0.35, 'scale:1.3,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
flash(H0 + 0.05, 0.25); punch(wt(1, 'कैसे'))

# ---- 3D flow card (lines 2-6)
CITY0 = float(sys.argv[4]) if len(sys.argv) > 4 else S0
clip('card', S0, S1 + 0.1, cls='card', track=4)
H.append(f'<video id="cityv" class="clip" src="media/flow.mp4" muted playsinline data-start="{CITY0:.3f}" data-duration="{S1 + 0.1 - CITY0:.3f}" data-track-index="5"></video>')
clip('cbar', S0, S1 + 0.1, '<div class="bar"><div class="num" id="bn" style="background:#1A73E8">1</div><div class="who" id="bw">Satellites bolte hain 🛰️</div></div>'
     '<div class="src">Source: gps.gov (GPS space segment) · Physics Today, “Relativity and the Global Positioning System”</div>', track=6,
     style='left:40px;top:110px;width:1000px;height:830px;border-radius:34px;overflow:hidden')
pop('#cityv', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out'); pop('#cbar', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
pop('#card', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
def label(id_, t0, t1, text, x, y, bg, fg='#fff', track=7):
    clip(id_, t0, t1, f'<div class="lab" style="left:{x}px;top:{y}px;background:{bg};color:{fg}">{text}</div>', track=track, style='left:40px;top:110px;width:1000px;height:830px')
    pop(f'#{id_} .lab', t0, 0.35, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
def step(n, color, text, t):
    js(f'tl.set("#bn",{{textContent:"{n}",background:"{color}"}},{t:.3f});tl.set("#bw",{{textContent:"{text}"}},{t:.3f});')
    js(f'tl.fromTo(".bar",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.3,immediateRender:false}},{t:.3f});')
label('a1', wt(2, 'बीस') - 0.05, st(3) - 0.1, '🛰️ ~20,200 km upar', 40, 600, '#1A73E8')
label('a2', wt(2, 'मैं') - 0.05, st(3) - 0.1, '📢 "main yahan + ye time"', 470, 600, 'rgba(10,12,16,.88)')
punch(wt(2, 'GPS')); punch(wt(2, 'मैं'), 1.05)
step(2, '#34C759', 'Phone sirf SUNTA hai 👂', st(3) - 0.1)
label('b1', wt(3, 'सुनता') - 0.05, st(4) - 0.1, '👂 kuch bhejta nahi!', 40, 140, '#34C759', '#111')
label('b2', wt(3, 'दूरी') - 0.05, st(4) - 0.1, '⏱️ time × light speed = doori', 40, 600, 'rgba(10,12,16,.88)')
punch(wt(3, 'सुनता'), 1.06); punch(wt(3, 'दूरी'))
step(3, '#FF9500', '4 doori = location 📍', st(4) - 0.1)
label('c1', wt(4, 'location') - 0.05, st(5) - 0.1, '📍 YE RAHE TUM!', 560, 600, '#1A73E8')
punch(wt(4, 'location'), 1.08); flash(wt(4, 'location'), 0.25)
step(4, '#FF3B30', 'Einstein ka twist ⏰', st(5) - 0.1)
label('d1', wt(5, '38') - 0.05, st(6) - 0.1, '⏰ +38 µs / din', 40, 140, '#FF9500', '#111')
label('d2', wt(5, 'relativity') - 0.05, st(6) - 0.1, '🧠 Relativity!', 600, 600, '#5E5CE6')
punch(wt(5, '38'), 1.06); punch(wt(5, 'Einstein'))
step(5, '#34C759', 'Pehle se THEEK ✅', st(6) - 0.1)
label('e1', wt(6, 'ठीक') - 0.05, S1, '✅ clocks corrected', 40, 140, '#34C759', '#111')
label('e2', wt(6, 'वरना') - 0.05, S1, '❌ warna roz ~10 km galti', 380, 600, '#FF3B30')
punch(wt(6, 'वरना'), 1.06); flash(wt(6, 'गलती'), 0.3)

# ---- CTA (Avir full screen)
clip('send', st(7) - 0.05, TOT, '<span class="chip" style="background:#1A73E8;font-size:40px;line-height:1.25;border-radius:26px">📤 Us dost ko bhejo jo bolta hai<br>"Physics kis kaam ki?" 😂</span>', track=5)
pop('#send .chip', wt(7, 'भेजो') - 0.3, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)'); hide('#send .chip', st(7) - 0.05)
CM = wt(7, 'physics')
clip('cmt', CM, TOT, '<span class="chip" style="background:rgba(10,8,7,.82);border:2px solid #1A73E8;font-size:38px">💬 Comment: ye pata tha? HAAN / NAHI 👇</span>', track=7,
     style='left:0;width:1080px;top:1520px;text-align:center')
pop('#cmt .chip', CM, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
punch(wt(7, 'भेजो')); punch(CM, 1.05)
for t in (TOT - 2.0, TOT - 1.0):
    js(f'tl.fromTo(["#send .chip","#cmt .chip"],{{scale:1.08}},{{scale:1,duration:0.35,ease:"power3.out",immediateRender:false,stagger:0.05}},{t:.3f});')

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
    gs = groups(l['words'])
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.04; t1 = gs[gi + 1][0]['t0'] - 0.04 if gi + 1 < len(gs) else en(i) + 0.3
        top = 975 if S0 <= t0 < S1 else 1360
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"].strip("“”"))}</span>' for j, w in enumerate(g) if w['w'] != '—')
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=10, style=f'top:{top}px')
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
ev = {'impact': [0.0, wt(0, '10'), wt(4, 'location')], 'whoosh': [H0, S0, st(3) - 0.1, st(4) - 0.1, st(5) - 0.1, st(6) - 0.1, S1],
      'click': [wt(2, 'मैं'), wt(3, 'सुनता'), wt(5, '38'), wt(7, 'भेजो')], 'typing': [[wt(5, '38'), 0.8]], 'chime': [wt(6, 'ठीक')],
      'riser': [[st(5) - 1.0, st(5)]], 'coin': []}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.42, 'tech']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'hook', round(H0, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
