#!/usr/bin/env python3
"""Reel 11 ("Avir World — maine apna game bana diya") — HyperFrames edit (1080x1920), built on the reel 10 edit.
  0       full-screen real gameplay montage (media/hook.mp4): bike ride, Cyber City, night station, crowded local, metro cab.
  s1–s5   split screen: gameplay card on top (media/flow.mp4) — home + stations → drive the metro to a perfect stop →
          RozBazaar order + auto delivery → visit any home / work in an office → a cow stops the traffic; Avir below.
  cta     comment ask + send ask (Avir full screen).
Writes index.html + edit.json (voice + SFX cues for reel3_audio.py).
  python3 world_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
H0 = st(1) - 0.15                                # end of the gameplay hook
S0, S1 = st(1) - 0.15, st(8) - 0.15              # split-screen section (gameplay card)
T_TALK = st(6) - 0.15 + 88 / 30; T_REPLY = st(6) - 0.15 + 189 / 30   # in-game voices (frames of the captured talk clip)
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
#soon { left:40px; top:110px; width:1000px; height:830px; border-radius:34px; overflow:hidden; background:linear-gradient(180deg,rgba(8,10,16,.55),rgba(8,10,16,.88)); padding:120px 46px 0; }
#soon .st { font-family:IDB; font-size:70px; text-align:center; color:#FFB347; text-shadow:0 6px 0 #000; } #soon .ss { font-family:ISB; font-size:26px; text-align:center; color:rgba(255,255,255,.75); margin:6px 0 26px; }
#soon .it { display:flex; align-items:center; gap:18px; margin-top:16px; padding:16px 24px; border-radius:24px; background:rgba(255,255,255,.08); border:2px solid rgba(255,179,71,.55); font-family:IDB; font-size:44px; }
#soon .it small { margin-left:auto; font-family:ISB; font-size:22px; padding:6px 14px; border-radius:999px; background:#FF8A1A; color:#1a1206; }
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
clip('shade', 0, H0 + 0.3, track=2); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('topbg', 0, TOT, track=2)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=8)
clip('recon', 0, S1, '🎮 Real gameplay · Avir World', track=8)
clip('flash', 0, TOT, track=12)

# ---- gameplay hook (line 0)
clip('hook', 0, H0, '<div class="k">🎮 AVIR WORLD</div><div class="h2">Maine apna<br>khud ka <b>GAME</b><br>bana diya! 🤯</div>', track=5)
js('tl.fromTo("#hook .k",{scale:1.25},{scale:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.2);')
flash(0.05, 0.5); punch(wt(0, 'शहर'), 1.05, '#street'); punch(wt(0, 'GAME'), 1.06, '#street'); flash(wt(0, 'GAME'), 0.3)
for k_, t_ in enumerate([1.0, 2.0, 3.0, 4.0]): flash(t_, 0.18)                      # a flash on every montage cut
clip('city', wt(0, 'शहर') + 0.15, H0, '<span class="chip" style="background:#FF8A1A;color:#1a1206;font-size:44px">🏙️ Pura shehar · metro · train · ghar</span>', track=6,
     style='left:0;width:1080px;top:1180px;text-align:center')
pop('#city .chip', wt(0, 'शहर') + 0.15, 0.3, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)')

# ---- gameplay card (lines 1-5)
clip('card', S0, S1 + 0.1, cls='card', track=4)
H.append(f'<video id="cityv" class="clip" src="media/flow.mp4" muted playsinline data-start="{S0:.3f}" data-duration="{S1 + 0.1 - S0:.3f}" data-track-index="5"></video>')
clip('cbar', S0, S1 + 0.1, '<div class="bar"><div class="num" id="bn" style="background:#FF8A1A">1</div><div class="who" id="bw">Mera ghar + stations 🏡🚉</div></div>'
     '<div class="src">Real gameplay · Avir World (browser 3D game, made with AI)</div>', track=6,
     style='left:40px;top:110px;width:1000px;height:830px;border-radius:34px;overflow:hidden')
pop('#cityv', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out'); pop('#cbar', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
pop('#card', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
def label(id_, t0, t1, text, x, y, bg, fg='#fff', track=7):
    clip(id_, t0, t1, f'<div class="lab" style="left:{x}px;top:{y}px;background:{bg};color:{fg}">{text}</div>', track=track, style='left:40px;top:110px;width:1000px;height:830px')
    pop(f'#{id_} .lab', t0, 0.35, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
def step(n, color, text, t):
    js(f'tl.set("#bn",{{textContent:"{n}",background:"{color}"}},{t:.3f});tl.set("#bw",{{textContent:"{text}"}},{t:.3f});')
    js(f'tl.fromTo(".bar",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.3,immediateRender:false}},{t:.3f});')
label('a1', wt(1, 'घर') - 0.05, wt(1, 'मेट्रो') - 0.1, '🏡 Avir’s Villa', 40, 640, '#FF8A1A', '#1a1206')
label('a2', wt(1, 'रेलवे') - 0.05, st(2) - 0.15, '🚉 Avir Nagar station', 40, 640, '#1A73E8')
punch(wt(1, 'Avir')); punch(wt(1, 'रेलवे'), 1.05)
step(2, '#B06BFF', 'Metro KHUD chalao 🚇', st(2) - 0.15)
label('b1', wt(2, 'चलाओ') - 0.05, st(3) - 0.15, '🕹️ Driver’s cab', 40, 140, '#B06BFF')
label('b2', wt(2, 'निशान') - 0.05, st(3) - 0.15, '🎯 Theek nishan = +₹50', 470, 640, '#34C759', '#111')
punch(wt(2, 'चलाओ'), 1.05); punch(wt(2, 'पैसे'), 1.06)
step(3, '#2FB35A', 'RozBazaar delivery 🥬', st(3) - 0.15)
label('c1', wt(3, 'order') - 0.05, st(4) - 0.15, '📱 Phone se order', 40, 140, '#2FB35A')
label('c2', wt(3, 'भैया') - 0.05, st(4) - 0.15, '🛺 Ghar tak delivery', 520, 640, '#F5C518', '#111')
punch(wt(3, 'order')); punch(wt(3, 'भैया'), 1.05)
step(4, '#FF6B3D', 'Har ghar, har office 🏠💼', st(4) - 0.15)
label('d1', wt(4, 'आंटी') - 0.05, wt(4, 'Office') - 0.1, '🍛 Aunty ka khana', 40, 640, '#FF6B3D')
label('d2', wt(4, 'salary') - 0.05, st(5) - 0.15, '💼 Shift = ₹60', 560, 640, '#1A73E8')
punch(wt(4, 'आंटी')); punch(wt(4, 'salary'), 1.05)
step(5, '#E5322B', 'Gaay ne traffic roka 🐄', st(5) - 0.15)
label('e1', wt(5, 'गाय') - 0.05, st(6) - 0.15, '🐄 Traffic JAM! 😂', 300, 640, '#E5322B')
punch(wt(5, 'गाय'), 1.07); flash(wt(5, 'गाय'), 0.25)

step(6, '#1A73E8', 'Log sach mein BOLTE hain 🗣️', st(6) - 0.15)
label('f1', wt(6, 'बोलते') - 0.05, T_TALK, '🔊 Asli awaaz!', 560, 140, '#1A73E8')
label('f2', T_TALK, T_REPLY, '🔊 Bhaiya bol rahe hain…', 40, 140, '#1A73E8')
label('f3', T_REPLY, st(7) - 0.15, '🎙️ Avir ka jawab', 600, 140, '#FF8A1A', '#1a1206')
punch(wt(6, 'बोलते'), 1.05)
step(7, '#FF8A1A', 'LAUNCH pe aayega 🚀', st(7) - 0.15)
clip('soon', st(7) - 0.15, S1 + 0.1, '<div class="st">🚀 LAUNCH PE AAYEGA</div><div class="ss">Coming soon — abhi game mein nahi hai</div>'
     '<div class="it" id="i1">👥 Dosto ke saath Multiplayer<small>SOON</small></div><div class="it" id="i2">🏠 Apna ghar khud design karo<small>SOON</small></div>'
     '<div class="it" id="i3">🌊 Samundar kinare drive<small>SOON</small></div><div class="it" id="i4">🤖 Avir se live baat<small>SOON</small></div>', track=7)
pop('#soon', st(7) - 0.1, 0.4, 'opacity:0', 'opacity:1', 'power2.out')
for n_, w_ in (('i1', 'multiplayer'), ('i2', 'design'), ('i3', 'बहुत'), ('i4', 'बहुत')):
    pop(f'#{n_}', wt(7, w_) - 0.05 + (0.35 if n_ == 'i4' else 0), 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(wt(7, 'launch'), 1.06); flash(wt(7, 'launch'), 0.25)

# ---- CTA (Avir full screen)
CM = wt(8, 'Comment')
clip('cmt', CM - 0.05, TOT, '<span class="chip" style="background:#FF8A1A;color:#1a1206;font-size:46px">💬 Khelna hai? Comment: <b>GAME</b> 🎮</span>', track=7,
     style='left:0;width:1080px;top:1520px;text-align:center')
pop('#cmt .chip', CM - 0.05, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('aiq', wt(8, 'AI') - 0.05, CM - 0.1, '<span class="chip" style="background:rgba(10,8,7,.85);border:2px solid #7CC4FF;font-size:40px">🤖 Poora game AI ke saath bana</span>', track=6,
     style='left:0;width:1080px;top:200px;text-align:center')
pop('#aiq .chip', wt(8, 'AI') - 0.05, 0.35, 'y:-40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', en(8) + 0.1, TOT, '<span class="chip" style="background:#1A73E8;font-size:40px;line-height:1.25;border-radius:26px">📤 Us dost ko bhejo jo<br>din bhar GAME khelta hai 😂</span>', track=5)
pop('#send .chip', en(8) + 0.1, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(CM, 1.05); punch(en(8) + 0.1); punch(en(8) + 1.5, 1.04); punch(en(8) + 2.8, 1.05)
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
ev = {'impact': [0.0, wt(0, 'GAME'), wt(5, 'गाय'), wt(7, 'launch')], 'whoosh': [1.0, 2.0, 3.0, 4.0, H0, st(2) - 0.15, st(3) - 0.15, st(4) - 0.15, st(5) - 0.15, st(6) - 0.15, st(7) - 0.15, S1],
      'click': [wt(3, 'order'), T_TALK - 0.05, T_REPLY - 0.05, wt(8, 'Comment'), en(8) + 0.1], 'typing': [], 'chime': [wt(4, 'salary'), wt(7, 'multiplayer'), wt(7, 'design')],
      'riser': [[st(7) - 1.2, wt(7, 'launch')]], 'coin': [wt(2, 'पैसे'), wt(4, 'salary') + 0.3]}
NPCV = [[str(HF / 'media' / 'npc_line.wav'), T_TALK, 0.95], [str(HF / 'media' / 'avir_reply.wav'), T_REPLY, 0.95]]
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]] + NPCV, 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'hook', round(H0, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
