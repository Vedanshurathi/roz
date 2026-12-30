#!/usr/bin/env python3
"""Reel 14 ("Phone pe ye line = SCAM") — HyperFrames edit (1080x1920).
  0     red SCAM-ALERT hook (ringing phone) over Avir.
  1-6   split: Avir below, top panel = 3 scam lines (phone mockups + red stamp + green truth), OTP rule, what-to-do, 1930 report.
  7     cta: send-to-parents + Comment SAFE.
  python3 scam_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html, random
from pathlib import Path
rng = random.Random(1930)

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
H0 = st(1) - 0.15
S0, S1 = st(1) - 0.15, st(7) - 0.15
SPLIT_Y, SPLIT_CLIP = 590, 370

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#0a0708; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#alert { left:0; top:0; width:1080px; height:1920px; opacity:0; background: radial-gradient(ellipse 900px 900px at 50% 42%, rgba(120,10,10,.5), rgba(10,4,4,.86) 72%); }
#topbg { left:0; top:0; width:1080px; height:972px; opacity:0; background: radial-gradient(ellipse 900px 760px at 50% 40%, #1e0f10, #0a0708 78%); }
#seam { left:0; top:960px; width:1080px; height:6px; background:linear-gradient(90deg,#ff3b30,#ff8a3d,#ffcc55,#34c759); opacity:0; transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#ff3b30,#ffcc55,#34c759); transform-origin:0 50%; }
#shade { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(0,0,0,.6) 0%, rgba(0,0,0,0) 36%, rgba(0,0,0,0) 60%, rgba(0,0,0,.72) 100%); }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(8,6,7,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#recon { right:40px; top:26px; padding:8px 18px; border-radius:999px; background:rgba(120,10,10,.7); border:1px solid rgba(255,90,80,.6); font-family:IDB; font-size:22px; }
#hook { left:0; width:1080px; top:150px; text-align:center; }
#hook .ph { font-size:150px; display:inline-block; filter:drop-shadow(0 0 30px rgba(255,59,48,.8)); }
#hook .k { display:inline-block; font-family:IDB; font-size:52px; padding:12px 30px 14px; background:#ff3b30; border-radius:16px; box-shadow:0 0 50px rgba(255,59,48,.8); margin-top:10px; }
#hook .h2 { font-family:IDB; font-size:80px; line-height:1.05; margin-top:24px; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85); } #hook .h2 b { color:#ff5e52; }
.panel { left:40px; top:120px; width:1000px; height:800px; border-radius:34px; background:linear-gradient(180deg,rgba(28,14,15,.95),rgba(10,7,8,.96)); border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); overflow:hidden; }
.badge { position:absolute; left:40px; top:34px; padding:10px 24px; border-radius:14px; font-family:IDB; font-size:40px; }
.phone { position:absolute; left:120px; top:118px; width:760px; border-radius:30px; background:#0e1116; border:2px solid rgba(255,255,255,.14); padding:26px 30px; }
.phrow { display:flex; align-items:center; gap:18px; font-family:IDB; font-size:38px; color:#cfd6e0; }
.phrow .dot { width:58px;height:58px;border-radius:50%;background:#2a2f3a;display:flex;align-items:center;justify-content:center;font-size:34px }
.bubble { margin-top:22px; background:#16202c; border-radius:20px; border-top-left-radius:6px; padding:22px 26px; font-family: DEV, IXB; font-weight:800; font-size:44px; line-height:1.2; color:#fff; }
.stamp { position:absolute; right:60px; top:188px; font-family:IDB; font-size:52px; color:#ff3b30; border:6px solid #ff3b30; border-radius:16px; padding:8px 18px; transform:rotate(-13deg); text-shadow:0 2px 0 #000; box-shadow:0 0 30px rgba(255,59,48,.5); background:rgba(20,6,6,.6); text-align:center; }
.truth { position:absolute; left:50px; right:50px; bottom:46px; background:rgba(52,199,89,.14); border:2px solid #34c759; border-radius:22px; padding:20px 26px; font-family:IDB; font-size:42px; color:#7bf0a3; display:flex; align-items:center; gap:16px; }
.truth b { color:#eafff1; }
.step { position:absolute; left:80px; width:840px; padding:20px 28px; border-radius:22px; font-family:IDB; font-size:50px; display:flex; align-items:center; gap:20px; background:rgba(52,199,89,.12); border:2px solid rgba(52,199,89,.5); }
.center { position:absolute; left:40px; top:120px; width:1000px; height:800px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.center .big { font-family:IDB; font-size:210px; line-height:1; color:#34c759; text-shadow:0 10px 0 #000, 0 0 50px rgba(52,199,89,.6); }
.center .t { font-family:IDB; font-size:58px; margin-top:6px; } .center .t b{color:#ffcc55}
.center .s { font-family:ISB; font-size:40px; margin-top:16px; color:#cfd6e0 }
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(8,6,7,.68); }
.cap span { display:inline-block; margin:0 7px; font-size:52px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
#send { left:40px; top:1180px; width:1000px; text-align:center; }
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:42px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
#flash { left:0; top:0; width:1080px; height:1920px; background:#ff3b30; opacity:0; }
'''
H, J = [], []
def clip(id_, t0, t1, inner='', cls='', track=3, style=''):
    sa = f' style="{style}"' if style else ''
    H.append(f'<div id="{id_}" class="clip {cls}"{sa} data-start="{t0:.3f}" data-duration="{max(0.05, t1 - t0):.3f}" data-track-index="{track}">{inner}</div>')
def js(s): J.append(s)
def pop(sel, t, d=0.35, fr='y:40,opacity:0', to='y:0,opacity:1', ease='back.out(1.7)'):
    js(f'tl.fromTo("{sel}",{{{fr}}},{{{to},duration:{d},ease:"{ease}"}},{t:.3f});')
def punch(t, s=1.06, el='#avir'): js(f'tl.fromTo("{el}",{{scale:{s}}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.4): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.2,immediateRender:false}},{t:.3f});')
_em = [0]
EMCOL = ['#ff5e52', '#ff8a3d', '#ffcc55', '#ff3b30']
def embers(t0, t1, n=85):
    for _ in range(n):
        eid = f'em{_em[0]}'; _em[0] += 1
        x = rng.randint(6, 1066); col = rng.choice(EMCOL); s = rng.randint(16, 30); h = rng.randint(22, 42)
        delay = t0 + rng.uniform(0, max(0.1, (t1 - t0) - 1.6)); dur = rng.uniform(1.6, 2.5)
        sway = rng.randint(-80, 80); rot = rng.randint(300, 900)
        H.append(f'<div class="clip" id="{eid}" style="left:{x}px;top:-50px;width:{s}px;height:{h}px;background:{col};border-radius:3px;opacity:0.95;mix-blend-mode:screen" data-start="{delay:.3f}" data-duration="{dur+0.3:.3f}" data-track-index="6"></div>')
        js(f'tl.fromTo("#{eid}",{{y:0,x:0,rotation:0}},{{y:2010,x:{sway},rotation:{rot},duration:{dur:.2f},ease:"none",immediateRender:false}},{delay:.3f});')

# base
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
clip('alert', 0, H0 + 0.3, track=1); js(f'tl.to("#alert",{{opacity:1,duration:0.25}},0.05);tl.to("#alert",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('shade', 0, H0 + 0.3, track=2); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('topbg', 0, TOT, track=2)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=10)
clip('recon', S0, S1, '🚨 Fraud alert', track=10)
clip('flash', 0, TOT, track=12)
# continuous red alert sweep over the panel area (keeps the top half alive, fits the theme)
clip('scan', S0 + 0.4, S1, '<div id="scanbar" style="position:absolute;left:0;top:-80px;width:1000px;height:150px;background:linear-gradient(180deg,rgba(255,59,48,0),rgba(255,70,60,.16),rgba(255,59,48,0))"></div>', track=6, style='left:40px;top:120px;width:1000px;height:800px;overflow:hidden;border-radius:34px')
js(f'tl.fromTo("#scanbar",{{y:0}},{{y:860,duration:1.9,yoyo:true,repeat:{int((S1-S0)/1.9)+2},ease:"sine.inOut",immediateRender:false}},{S0+0.4:.3f});')
embers(S0 + 0.3, S1 - 0.2, n=110)   # ambient alert particles keep the frame moving
# pulsing full-frame red alarm glow — large continuous change (survives heavy downscale), fits the alert theme
clip('alarm', 0.3, S1, '', track=8, style='left:0;top:0;width:1080px;height:1920px;background:radial-gradient(ellipse 1300px 1300px at 50% 32%, rgba(255,50,40,.55), rgba(255,0,0,0) 68%);mix-blend-mode:screen')
js(f'tl.fromTo("#alarm",{{opacity:0.05}},{{opacity:0.26,duration:0.62,yoyo:true,repeat:{int((S1-0.3)/0.62)+2},ease:"sine.inOut",immediateRender:false}},0.3);')

# hook
clip('hook', 0, H0, '<div class="ph">📞</div><br><div class="k">🚨 SCAM ALERT</div><div class="h2">Phone pe koi ye<br>line bole? <b>Kaat do!</b></div>', track=5)
js('tl.fromTo("#hook .ph",{scale:0.5,rotation:-15,opacity:0},{scale:1,rotation:0,opacity:1,duration:0.4,ease:"back.out(2.2)",immediateRender:false},0.1);')
js(f'tl.to("#hook .ph",{{rotation:12,duration:0.14,yoyo:true,repeat:{int((H0-0.5)/0.14)+2},ease:"sine.inOut"}},0.5);')  # ring shake for the whole hook
js(f'tl.to("#hook .k",{{scale:1.06,duration:0.5,yoyo:true,repeat:{int((H0-0.6)/0.5)+2},ease:"sine.inOut"}},0.6);')  # pulsing badge
js('tl.fromTo("#hook .k",{scale:1.3,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.3);')
flash(0.06, 0.4); flash(wt(0, 'स्कैम') if any('स्कैम' in w['w'] for w in L[0]['words']) else 0.9, 0.3)

# panels
def scamcard(i, badge, bcol, dot, caller, quote, stamp, truth):
    t0, t1 = st(i) - 0.05, st(i + 1) - 0.12
    pid = f'sc{i}'
    inner = (f'<div class="badge" style="background:{bcol};color:#1a0606">{badge}</div>'
             f'<div class="phone"><div class="phrow"><div class="dot">{dot}</div><div>{caller}</div></div>'
             f'<div class="bubble">{quote}</div></div>'
             f'<div class="stamp">{stamp}</div>'
             f'<div class="truth"><span>✅</span><span>{truth}</span></div>')
    clip(pid, t0, t1, inner, cls='panel', track=5)
    pop(f'#{pid}', t0, 0.4, 'y:-50,opacity:0', 'y:0,opacity:1', 'power3.out')
    js(f'tl.fromTo("#{pid} .bubble",{{x:-40,opacity:0}},{{x:0,opacity:1,duration:0.3,immediateRender:false}},{t0+0.35:.3f});')
    js(f'tl.fromTo("#{pid} .stamp",{{scale:1.8,opacity:0,rotation:-40}},{{scale:1,opacity:1,rotation:-14,duration:0.35,ease:"back.out(2)",immediateRender:false}},{t0+0.7:.3f});')
    js(f'tl.fromTo("#{pid} .truth",{{y:30,opacity:0}},{{y:0,opacity:1,duration:0.35,immediateRender:false}},{t0+1.0:.3f});')
    punch(t0 + 0.7, 1.05); flash(t0 + 0.7, 0.18)

scamcard(1, '❌ Scam #1', '#ff5e52', '🚓', 'Unknown · "CBI / Police"', '"Aapke parcel mein drugs mila… main police bol raha hoon."', 'DIGITAL<br>ARREST', 'Police kabhi <b>video call pe arrest</b> nahi karti. Aisa koi kanoon nahi.')
scamcard(2, '❌ Scam #2', '#ff5e52', '🏦', 'Unknown · "Bank"', '"KYC update karo warna account band 👉 [link]"', 'FAKE<br>LINK', 'Bank kabhi <b>link ya OTP</b> nahi maangta.')
scamcard(3, '❌ Scam #3', '#ff3b30', '💸', 'Unknown · "Paisa aaya"', '"Paise LENE ke liye apna UPI PIN daalo."', 'UPI<br>TRAP', 'PIN sirf <b>paise BHEJNE</b> ke liye — lene ke liye kabhi nahi!')
# s4: OTP rule (center)
clip('otp', st(4) - 0.05, st(5) - 0.12, '<div class="center"><div style="font-size:150px">🔒</div><div class="t"><b>OTP</b> kisi ko mat batao</div><div class="s">Na bank ko · na "customer care" ko · na kisi ko</div></div>', cls='panel', track=5)
pop('#otp', st(4) - 0.05, 0.4, 'y:-50,opacity:0', 'y:0,opacity:1', 'power3.out'); punch(st(4) + 0.2, 1.05)
# s5: what to do (3 steps)
clip('do', st(5) - 0.05, st(6) - 0.12, '<div class="badge" style="background:#34c759;color:#06210f">✅ Karo ye</div>'
     '<div class="step" id="do1" style="top:220px"><span>🛑</span><span>Daro mat</span></div>'
     '<div class="step" id="do2" style="top:390px"><span>📵</span><span>Phone kaat do</span></div>'
     '<div class="step" id="do3" style="top:560px"><span>☎️</span><span>Official number pe khud call karo</span></div>', cls='panel', track=5)
pop('#do', st(5) - 0.05, 0.4, 'y:-50,opacity:0', 'y:0,opacity:1', 'power3.out')
for j, w in ((1, 'डरो'), (2, 'काटो'), (3, 'ऑफिशियल')): pop(f'#do{j}', wt(5, w) - 0.05, 0.3, 'x:-70,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
# s6: report (center)
clip('rep', st(6) - 0.05, S1 + 0.1, '<div class="center"><div class="s" style="margin:0 0 6px">Scam ho jaye? Turant report karo</div><div class="big">1930</div><div class="t">📞 Cyber helpline · <b>cybercrime.gov.in</b></div><div class="s">Pehla ghanta sabse zaroori hai</div></div>', cls='panel', track=5)
pop('#rep', st(6) - 0.05, 0.4, 'y:-50,opacity:0', 'y:0,opacity:1', 'power3.out')
js(f'tl.fromTo("#rep .big",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.4,ease:"back.out(2.2)",immediateRender:false}},{st(6)+0.35:.3f});')
for dt in (1.6, 2.9):
    if st(6) + dt < S1 - 0.3: js(f'tl.fromTo("#rep .big",{{scale:1.08}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{st(6)+dt:.3f});')
# keep split alive
t_ = S0 + 1.5
while t_ < S1 - 0.6: punch(t_, 1.04); t_ += 2.0

# cta
clip('cta', st(7) + 0.1, TOT, '<div style="position:absolute;left:0;top:150px;width:1080px;text-align:center;font-family:IDB;font-size:72px;line-height:1.1;text-shadow:0 8px 0 #000">Ye reel <b style="color:#ffcc55">mummy-papa</b> aur<br><b style="color:#ffcc55">dadaji-naniji</b> ko bhejo 🙏</div>', track=7)
pop('#cta div', st(7) + 0.15, 0.4, 'y:50,opacity:0', 'y:0,opacity:1', 'back.out(1.8)')
CM = max(wt(7, 'कमेंट') - 0.05, TOT - 8.5)
clip('cmt', CM, TOT, '<span class="chip" style="background:#34c759;color:#06210f">💬 Samajh aaya? Comment karo: SAFE ✅</span>', track=7, style='left:0;width:1080px;top:1360px;text-align:center')
pop('#cmt .chip', CM, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', en(7) - 1.6, TOT, '<span class="chip" style="background:#1A73E8;font-size:38px;line-height:1.25;border-radius:26px">📤 Bhejo har us insaan ko<br>jo aise call uthata hai</span>', track=5, style='left:40px;top:1180px;width:1000px;text-align:center')
pop('#send .chip', en(7) - 1.6, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(st(7) + 0.15); punch(CM, 1.05)
# keep the CTA alive (avoid a static tail)
t_ = st(7) + 1.0
while t_ < TOT - 0.5:
    punch(t_, 1.045)
    js(f'tl.fromTo("#cta div",{{scale:1.03}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t_:.3f});')
    js(f'tl.fromTo("#cmt .chip",{{scale:1.06}},{{scale:1,duration:0.35,ease:"power3.out",immediateRender:false}},{t_+0.4:.3f});')
    t_ += 1.6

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
    for gi, g in enumerate(groups(l['words'])):
        gs = groups(l['words'])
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
ev = {'impact': [0.06, st(1) + 0.65, st(2) + 0.65, st(3) + 0.65], 'whoosh': [H0, st(2) - 0.12, st(3) - 0.12, st(4) - 0.12, st(5) - 0.12, st(6) - 0.12, S1],
      'click': [CM, en(7) - 1.6], 'typing': [], 'chime': [st(6) + 0.35], 'coin': [], 'riser': [[st(6) - 0.8, st(6) + 0.35]]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'hook', round(H0, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
