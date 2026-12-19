#!/usr/bin/env python3
"""Reel 8 ("UPI se paise seconds mein kaise?") — HyperFrames edit (1080x1920), built on the reel 7 edit.
  0 → q   full-screen 3D (media/hook.mp4): ₹10 chai paid by QR, the coin loops through 4 places (app, NPCI, 2 banks); then a
          night city full of payments with a counter to ~9,500 per second (NPCI Nov 2026 data).
  q       Avir full screen: "par ye hota kaise hai?"
  s1–s4   split screen: 3D flow (media/flow.mp4) phone → NPCI → your bank (PIN, −₹10) → shopkeeper's bank (+₹10, done).
  tip     Avir full screen + card: UPI PIN only to SEND money, never to receive (NPCI Safety Shield).
  cta     send ask + comment ask.
Writes index.html + edit.json (voice + SFX cues for reel3_audio.py).
  python3 maps_edit.py <data.json> <hf_dir> <voice_track.wav> [city_start_seconds]"""
import json, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
H0 = st(2) - 0.12                                # end of the 3D hook
S0, S1 = st(3) - 0.15, st(7) - 0.15              # split-screen section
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

# ---- 3D hook (lines 0-1): chai stall → ₹10 loops through 4 places → night city full of payments
clip('hook', 0, st(1) - 0.1, '<div class="k">☕ ₹10 KI CHAI</div><div class="h2">Paisa <i>4 jagah</i><br>ghoom ke aaya 🤯</div>', track=5)
js('tl.fromTo("#hook .k",{scale:1.25},{scale:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.25);')
flash(0.1, 0.5); punch(wt(0, 'चार'), 1.06, '#street')
out('#hook', st(1) - 0.35)
STOPS = ['📱 App', '🔀 NPCI', '🏦 Tumhara bank', '🏪 Dukaandaar ka bank']
for k, s_ in enumerate(STOPS):
    t = wt(0, 'seconds') + 0.25 * k
    clip(f'stop{k}', t, st(1) - 0.1, f'<span class="chip" style="background:rgba(10,8,7,.8);border:2px solid #FFB347;font-size:34px">{k + 1}. {s_}</span>', track=6,
         style=f'left:{60 if k % 2 == 0 else 540}px;top:{560 + 90 * (k // 2)}px')
    pop(f'#stop{k} .chip', t, 0.3, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)')
    out(f'#stop{k}', st(1) - 0.35)
SEC = wt(1, 'second')
clip('cnt', st(1), H0, '<div class="s">India mein <span style="color:#FFB347">har second</span></div><div class="n" id="cn">0</div><div class="s">UPI payments ⚡</div>', track=5)
pop('#cnt', st(1) + 0.05, 0.35, 'y:-30,opacity:0', 'y:0,opacity:1', 'power3.out')
NK = wt(1, 'साढ़े') - 0.2
for k in range(14):
    js(f'tl.set("#cn",{{textContent:"{round(9500 * (k + 1) / 14):,}"}},{NK + 0.06 * k:.3f});')
js(f'tl.set("#cn",{{textContent:"~9,500"}},{NK + 0.9:.3f});')
js(f'tl.fromTo("#cn",{{scale:1.3}},{{scale:1,duration:0.35,ease:"back.out(2)",immediateRender:false}},{NK + 0.9:.3f});')
punch(NK + 0.9, 1.06, '#street'); flash(NK + 0.9, 0.25)
clip('hsrc', st(1), H0, 'NPCI data, Nov 2026: ~824 million UPI payments a day (≈ 9,500 per second)', track=7)

# ---- question (Avir full screen)
clip('qq', H0 + 0.05, S0 + 0.1, '<div class="t">Ye hota <b>KAISE</b><br>hai? 🤔</div>', track=5)
pop('#qq', H0 + 0.1, 0.35, 'scale:1.3,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
flash(H0 + 0.05, 0.25); punch(wt(2, 'कैसे'))

# ---- 3D flow card (lines 3-6)
CITY0 = float(sys.argv[4]) if len(sys.argv) > 4 else S0        # time of the first rendered flow frame
clip('card', S0, S1 + 0.1, cls='card', track=4)
H.append(f'<video id="cityv" class="clip" src="media/flow.mp4" muted playsinline data-start="{CITY0:.3f}" data-duration="{S1 + 0.1 - CITY0:.3f}" data-track-index="5"></video>')
clip('cbar', S0, S1 + 0.1, '<div class="bar"><div class="num" id="bn" style="background:#1A73E8">1</div><div class="who" id="bw">App → NPCI 📱</div></div>'
     '<div class="src">Source: NPCI (UPI roles &amp; Safety Shield) · simplified</div>', track=6,
     style='left:40px;top:110px;width:1000px;height:830px;border-radius:34px;overflow:hidden')
pop('#cityv', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out'); pop('#cbar', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
pop('#card', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
def label(id_, t0, t1, text, x, y, bg, fg='#fff', track=7):
    clip(id_, t0, t1, f'<div class="lab" style="left:{x}px;top:{y}px;background:{bg};color:{fg}">{text}</div>', track=track, style='left:40px;top:110px;width:1000px;height:830px')
    pop(f'#{id_} .lab', t0, 0.35, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
def step(n, color, text, t):
    js(f'tl.set("#bn",{{textContent:"{n}",background:"{color}"}},{t:.3f});tl.set("#bw",{{textContent:"{text}"}},{t:.3f});')
    js(f'tl.fromTo(".bar",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.3,immediateRender:false}},{t:.3f});')
label('a1', wt(3, 'request') - 0.05, st(4) - 0.1, '📨 request', 40, 600, '#1A73E8')
label('a2', wt(3, 'central') - 0.1, st(4) - 0.1, '🔀 NPCI = UPI ka central switch', 300, 140, '#FF6A1A')
punch(wt(3, 'NPCI')); punch(wt(3, 'switch'), 1.05)
step(2, '#FF9500', 'NPCI: UPI ID → bank 🔍', st(4) - 0.1)
label('b1', wt(4, 'ID') - 0.05, st(5) - 0.1, '🆔 chaiwala@upi → kaunsa bank?', 40, 600, 'rgba(10,12,16,.88)')
label('b2', wt(4, 'कटेगा') - 0.05, st(5) - 0.1, '➖ kahan se', 60, 470, '#1A73E8')
label('b3', wt(4, 'जाएगा') - 0.05, st(5) - 0.1, '➕ kahan', 720, 470, '#34C759', '#111')
punch(wt(4, 'ID'))
step(3, '#1A73E8', 'Tumhara bank: PIN ✓ → ₹10 kata', st(5) - 0.1)
label('c1', wt(5, 'PIN') - 0.05, st(6) - 0.1, '🔐 UPI PIN check', 40, 600, '#FF6A1A')
label('c2', wt(5, 'काटता') - 0.05, st(6) - 0.1, '−₹10', 760, 600, '#FF3B30')
punch(wt(5, 'PIN'), 1.06); flash(wt(5, 'काटता'), 0.2)
step(4, '#34C759', 'Dukaandaar ka bank: +₹10 ✅', st(6) - 0.1)
label('d1', wt(6, 'credit') - 0.05, S1, '+₹10 credit', 40, 600, '#34C759', '#111')
label('d2', wt(6, 'done') - 0.05, S1, '✅ PAYMENT DONE', 560, 600, '#111', '#4BE08A')
punch(wt(6, 'credit')); punch(wt(6, 'done'), 1.08); flash(wt(6, 'done'), 0.3)

# ---- PIN safety tip (Avir full screen)
TP = st(7)
clip('tip', S1 + 0.2, st(8) - 0.1, '<div class="tc"><div class="tt">⚠️ UPI PIN</div>'
     '<div class="row ok" id="tok">✅ Paise <b>BHEJNE</b> ke liye</div><div class="row no" id="tno">❌ Paise <b>LENE</b> ke liye? KABHI NAHI</div>'
     '<div class="tsrc">Source: NPCI UPI Safety Shield</div></div>', track=5)
pop('#tip .tt', S1 + 0.25, 0.35, 'scale:1.4,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
hide('#tok', S1 + 0.2); hide('#tno', S1 + 0.2)
pop('#tok', wt(7, 'भेजने') - 0.1, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
pop('#tno', wt(7, 'लेने') - 0.1, 0.35, 'x:80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
js(f'tl.fromTo("#tno",{{x:-12}},{{x:12,duration:0.05,yoyo:true,repeat:7,ease:"none",immediateRender:false}},{wt(7, "कभी"):.3f});')
punch(wt(7, 'PIN')); punch(wt(7, 'कभी'), 1.08); flash(wt(7, 'कभी'), 0.3)
out('#tip', st(8) - 0.35)

# ---- CTA (Avir full screen)
clip('send', st(8) - 0.05, TOT, '<span class="chip" style="background:#FF6A1A;font-size:40px;line-height:1.25;border-radius:26px">📤 Us dost ko bhejo jo<br>₹10 ki chai bhi UPI se deta hai ☕😂</span>', track=5)
pop('#send .chip', wt(8, 'भेजो') - 0.3, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)'); hide('#send .chip', st(8) - 0.05)
CM = wt(8, 'चाय')
clip('cmt', CM, TOT, '<span class="chip" style="background:rgba(10,8,7,.82);border:2px solid #34C759;font-size:38px">💬 Last UPI kitne ka tha? Comment karo 👇</span>', track=7,
     style='left:0;width:1080px;top:1520px;text-align:center')
pop('#cmt .chip', CM, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
punch(wt(8, 'भेजो')); punch(CM, 1.05)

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
ev = {'impact': [0.0, NK + 0.9, wt(7, 'कभी')], 'whoosh': [st(1), H0, S0, st(4) - 0.1, st(5) - 0.1, st(6) - 0.1, S1],
      'click': [wt(0, 'seconds') + 0.25 * k for k in range(4)] + [wt(5, 'PIN'), wt(8, 'भेजो')],
      'typing': [[NK, 0.9]], 'chime': [wt(6, 'done')], 'riser': [[st(1) - 1.0, st(1)]], 'coin': [wt(0, 'चाय'), wt(5, 'काटता'), wt(6, 'credit')]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.42, 'tech']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'hook', round(H0, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
