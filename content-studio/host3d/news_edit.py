#!/usr/bin/env python3
"""Reel 6 ("AI ki is hafte ki 3 crazy news") — HyperFrames edit (1080x1920) over the Remotion Avir layer (media/avir.mp4).
  full-screen hook (cracked lock + "AI ne INTERNET ka TAALA check kiya") → split screen: animated news card on top, Avir below
  (#1 GPT-6.3 Astra works for a day+ · #2 Telangana HC vs an AI-drafted land order · #3 AI finds weaknesses in encryption math,
  reported to the US govt, no urgent public threat) → "AI ab taale bhi check karta hai" → full-screen CTA (comment + send).
Every card names its source on screen. Writes index.html + edit.json (voice track + SFX cues for reel3_audio.py).
  python3 news_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub):
    return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
S0, S1 = st(1) - 0.15, st(8) - 0.15            # split-screen section (stories + takeaway)
SPLIT_Y, SPLIT_CLIP = 590, 370                 # Avir layer moved down, top clipped -> face in the lower half

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: SER; src: url(fonts/InstrumentSerif-Italic.ttf); } @font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#0b0807; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#topbg { left:0; top:0; width:1080px; height:972px; opacity:0;
  background: radial-gradient(ellipse 900px 700px at 50% 40%, #2a1a12, #0b0807 75%),
  repeating-linear-gradient(0deg, rgba(255,255,255,.03) 0 1px, transparent 1px 60px), repeating-linear-gradient(90deg, rgba(255,255,255,.03) 0 1px, transparent 1px 60px); }
#seam { left:0; top:960px; width:1080px; height:6px; background:linear-gradient(90deg,#ff5a1a,#ffb070); box-shadow:0 0 24px #ff6a1a; opacity:0; transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#ff5a1a,#ffb070); transform-origin:0 50%; }
#shade { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(0,0,0,.85) 0%, rgba(0,0,0,.35) 26%, rgba(0,0,0,0) 40%, rgba(0,0,0,0) 62%, rgba(0,0,0,.55) 100%); }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(10,8,7,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#live { right:40px; top:26px; padding:8px 18px 8px 40px; border-radius:999px; background:#E5322B; font-family:IDB; font-size:24px; letter-spacing:1px; }
#live:before { content:''; position:absolute; left:16px; top:15px; width:14px; height:14px; border-radius:50%; background:#fff; }
/* hook */
#hook { left:0; width:1080px; top:96px; text-align:center; }
#hook .k { display:inline-block; font-family:IDB; font-size:46px; padding:10px 26px 12px; background:#E5322B; border-radius:16px; transform:rotate(-2deg); box-shadow:0 0 40px rgba(229,50,43,.6); }
#hook .h2 { font-family:IDB; font-size:96px; line-height:1.02; margin-top:20px; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8); }
#hook .h2 b { color:#FF7A2F; }
#hlock { left:800px; top:300px; width:190px; height:230px; }
#plus2 { left:0; width:1080px; top:500px; text-align:center; }
#plus2 span { display:inline-block; padding:14px 28px; border-radius:999px; background:rgba(10,8,7,.8); border:2px solid #FF7A2F; font-family:IDB; font-size:44px; }
/* news cards */
.card { left:40px; top:110px; width:1000px; height:830px; border-radius:34px; background:#141110; border:2px solid rgba(255,255,255,.1); box-shadow:0 30px 80px rgba(0,0,0,.6); overflow:hidden; }
.card .bar { position:absolute; left:0; top:0; width:1000px; height:92px; display:flex; align-items:center; gap:18px; padding:0 30px; border-bottom:1px solid rgba(255,255,255,.08); }
.card .num { width:64px; height:64px; border-radius:18px; background:#FF6A1A; display:flex; align-items:center; justify-content:center; font-family:IDB; font-size:40px; color:#0b0807; }
.card .who { font-family:IDB; font-size:36px; } .card .tag { margin-left:auto; font-family:ISB; font-size:22px; color:rgba(255,255,255,.55); }
.card .src { position:absolute; left:30px; bottom:22px; font-family:ISB; font-size:21px; color:rgba(255,255,255,.5); }
.ttl { position:absolute; left:30px; top:120px; width:940px; font-family:IDB; font-size:58px; line-height:1.05; }
.ttl b { color:#FF7A2F; }
.timer { position:absolute; left:30px; top:300px; width:940px; text-align:center; font-family:JBM; font-size:170px; letter-spacing:-4px; color:#fff; text-shadow:0 0 40px rgba(255,122,47,.45); }
.tlab { position:absolute; left:0; width:1000px; top:520px; text-align:center; font-family:IXB; font-size:34px; color:rgba(255,255,255,.75); }
.tbar { position:absolute; left:80px; top:600px; width:840px; height:26px; border-radius:13px; background:#2a2421; overflow:hidden; }
.tbar i { position:absolute; left:0; top:0; height:26px; width:840px; border-radius:13px; background:linear-gradient(90deg,#ff5a1a,#ffd24a); transform-origin:0 50%; }
.chai { position:absolute; right:40px; top:650px; padding:14px 22px; border-radius:22px; background:#fff; color:#111; font-family:IDB; font-size:38px; transform:rotate(5deg); box-shadow:0 20px 50px rgba(0,0,0,.5); }
.doc { position:absolute; left:90px; top:270px; width:520px; height:460px; border-radius:18px; background:#f4efe6; color:#2a2421; padding:30px 34px; font-family:ISB; font-size:24px; line-height:1.5; box-shadow:0 20px 60px rgba(0,0,0,.6); transform:rotate(-3deg); }
.doc h4 { font-family:IDB; font-size:30px; margin-bottom:12px; } .doc i { display:block; height:12px; margin:14px 0; border-radius:6px; background:#d8d0c2; }
.stamp { position:absolute; font-family:IDB; font-size:58px; padding:8px 22px; border:6px solid; border-radius:16px; transform:rotate(-12deg); background:rgba(0,0,0,.25); white-space:nowrap; }
.gavel { position:absolute; right:70px; top:250px; font-size:190px; transform-origin:80% 80%; }
.quote { position:absolute; left:40px; top:250px; width:920px; padding:34px 40px; border-radius:28px; background:#1e1a18; border-left:12px solid #FF7A2F; font-family:IDB; font-size:62px; line-height:1.12; }
.quote small { display:block; margin-top:18px; font-family:ISB; font-size:28px; color:rgba(255,255,255,.6); }
.lock { position:absolute; left:330px; top:230px; width:340px; height:420px; }
.chips { position:absolute; left:30px; top:670px; width:940px; display:flex; gap:16px; justify-content:center; }
.chip { padding:14px 22px; border-radius:20px; font-family:IDB; font-size:34px; }
.ok { position:absolute; left:40px; top:250px; width:920px; padding:30px 36px; border-radius:28px; font-family:IDB; font-size:52px; line-height:1.15; }
.big { position:absolute; left:30px; top:180px; width:940px; text-align:center; font-family:IDB; font-size:92px; line-height:1.05; }
.big b { color:#FF7A2F; }
/* captions */
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(10,8,7,.66); }
.cap span { display:inline-block; margin:0 7px; font-size:54px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
/* CTA */
#cta { left:40px; width:1000px; top:96px; text-align:center; }
#cta .c1t { font-family:IDB; font-size:70px; line-height:1.02; text-shadow:0 8px 0 #000; } #cta .c1t b { color:#FF7A2F; }
#cta .row { display:flex; justify-content:center; gap:18px; margin-top:18px; }
#cta .row div { width:104px; height:104px; border-radius:24px; background:rgba(10,8,7,.8); border:3px solid #FF7A2F; display:flex; align-items:center; justify-content:center; font-family:IDB; font-size:62px; }
#cta .c3t { display:inline-block; margin-top:16px; padding:10px 24px; border-radius:999px; background:rgba(10,8,7,.7); border:2px solid rgba(255,140,60,.7); font-family:IXB; font-size:32px; }
#send { left:40px; top:1190px; max-width:640px; padding:16px 24px; border-radius:22px; background:#FF6A1A; font-family:IDB; font-size:32px; line-height:1.25; box-shadow:0 20px 50px rgba(0,0,0,.5); transform:rotate(-3deg); }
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
def punch(t, s=1.07): js(f'tl.fromTo("#avir",{{scale:{s}}},{{scale:1,duration:0.4,ease:"power3.out",immediateRender:false}},{t:.3f});')
def flash(t, o=0.35): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.15,immediateRender:false}},{t:.3f});')

def lock_svg(id_, cracked_id):
    """A padlock (orange body, steel shackle) with hidden crack lines that draw in later."""
    return (f'<svg id="{id_}" viewBox="0 0 340 420" width="100%" height="100%">'
            '<path d="M80 190 V120 a90 90 0 0 1 180 0 V190" fill="none" stroke="#cfd5dc" stroke-width="34" stroke-linecap="round"/>'
            '<rect x="20" y="180" width="300" height="230" rx="40" fill="#FF7A2F"/><rect x="20" y="180" width="300" height="60" rx="30" fill="#ff9a5c" opacity=".55"/>'
            '<circle cx="170" cy="280" r="30" fill="#5a2a10"/><rect x="158" y="290" width="24" height="70" rx="10" fill="#5a2a10"/>'
            f'<g id="{cracked_id}" stroke="#111" stroke-width="8" fill="none" stroke-linecap="round" stroke-linejoin="round">'
            '<path class="ck" pathLength="1" d="M110 182 L140 240 L118 280 L150 330 L132 408"/><path class="ck" pathLength="1" d="M250 182 L228 230 L262 270 L236 318"/></g></svg>')

# ---- base layers
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
clip('shade', 0, S0 + 0.3, track=1); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{S0:.3f});')
clip('topbg', 0, TOT, track=1)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=2); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=8)
clip('live', 0, S0, 'AI NEWS', track=8)
clip('flash', 0, TOT, track=12)

# ---- hook: frame 1 = headline + lock (cover frame), lock cracks on "कमज़ोरी"
clip('hook', 0, en(0) + 0.15, '<div class="k">🚨 IS HAFTE</div><div class="h2">AI ne <b>INTERNET</b><br>ka <b>TAALA</b><br>check kiya</div>', track=5)
js('tl.fromTo("#hook .k",{scale:1.6,rotate:-10},{scale:1,rotate:-2,duration:0.35,ease:"back.out(2.4)",immediateRender:false},0.05);')
clip('hlock', 0, en(0) + 0.15, lock_svg('hl', 'hlc'), track=6)
js('tl.set("#hlc .ck",{strokeDasharray:1,strokeDashoffset:1},0);')
CRACK0 = wt(0, 'कमज़ोरी')
js(f'tl.to("#hlc .ck",{{strokeDashoffset:0,duration:0.3,stagger:0.08,ease:"power2.out"}},{CRACK0:.3f});')
js(f'tl.fromTo("#hlock",{{x:-10}},{{x:10,duration:0.05,yoyo:true,repeat:7,ease:"none",immediateRender:false}},{CRACK0:.3f});')
flash(0.12, 0.5); flash(CRACK0, 0.45); punch(CRACK0, 1.08)
js(f'tl.to(["#hook","#hlock"],{{opacity:0,y:-30,duration:0.3}},{wt(0, "पहले") - 0.25:.3f});')
clip('plus2', wt(0, 'पहले') - 0.1, en(0) + 0.15, '<span>पर पहले… 2 aur CRAZY news 👇</span>', track=5)
pop('#plus2 span', wt(0, 'पहले') - 0.1, 0.35, 'scale:.5,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
punch(wt(0, 'दो'))

# ---- card 1: GPT-6.3 Astra works for a day+
def bar(n, who, tag): return f'<div class="bar"><div class="num">{n}</div><div class="who">{who}</div><div class="tag">{tag}</div></div>'
C1a, C1b = S0, st(3) - 0.15
clip('k1', C1a, C1b, bar(1, 'OpenAI', 'naya model') + '<div class="ttl"><b>GPT-6.3 Astra</b><br>ek kaam pe… lagataar</div>'
     '<div class="timer" id="k1t">00:00</div><div class="tlab" id="k1l">ghante (hours) ⏱️</div><div class="tbar"><i id="k1b"></i></div>'
     '<div class="chai" id="k1c">☕ chai break: 0</div><div class="src">Source: OpenAI (GPT-6.3 Astra launch, Dec 2026): “sometimes for more than a day”</div>', cls='card', track=4)
pop('#k1', C1a, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
T0, T1 = wt(1, 'घंटों') - 0.3, wt(1, 'ज़्यादा') + 0.2
n = 26
for k in range(n + 1):
    h = 24 * k / n
    js(f'tl.set("#k1t",{{textContent:"{int(h):02d}:{int((h % 1) * 60):02d}"}},{T0 + (T1 - T0) * k / n:.3f});')
js(f'tl.set("#k1t",{{textContent:"24:00+"}},{T1 + 0.05:.3f});tl.set("#k1t",{{color:"#FFD24A"}},{T1 + 0.05:.3f});')
js(f'tl.fromTo("#k1t",{{scale:1.25}},{{scale:1,duration:0.35,ease:"back.out(2)",immediateRender:false}},{T1 + 0.05:.3f});')
js(f'tl.set("#k1l",{{textContent:"1 din se bhi zyada 🤯"}},{T1 + 0.05:.3f});')
js(f'tl.fromTo("#k1b",{{scaleX:0}},{{scaleX:1,duration:{T1 - T0:.3f},ease:"none"}},{T0:.3f});')
hide('#k1c', C1a); pop('#k1c', st(2) - 0.05, 0.35, 'scale:0,opacity:0,rotate:-20', 'scale:1,opacity:1,rotate:5', 'back.out(2.5)')
punch(wt(1, 'GPT')); punch(T1 + 0.05); flash(T1 + 0.05, 0.25)
punch(st(2) + 0.1, 1.09)

# ---- card 2: Telangana High Court
C2a, C2b = st(3) - 0.15, st(5) - 0.15
clip('k2', C2a, C2b, bar(2, 'India 🇮🇳', 'Telangana High Court') + '<div class="ttl" id="k2h">Collector ko <b>court ne bulaya</b></div>'
     '<div class="doc" id="k2d"><h4>ORDER · Zameen (land) case</h4><i></i><i style="width:80%"></i><i></i><i style="width:60%"></i><i></i><i style="width:85%"></i></div>'
     '<div class="stamp" id="k2s" style="left:240px;top:430px;color:#E5322B;border-color:#E5322B">AI SE LIKHA? 🤖</div><div class="gavel" id="k2g">⚖️</div>'
     '<div class="quote" id="k2q">“Officer ko khud <b style="color:#FF7A2F">dimaag</b> lagana hoga”<small>court ka message: sirf AI ke bharose faisla nahi</small></div>'
     '<div class="src">Source: LiveLaw, Deccan Chronicle (Dec 2026): orders “allegedly” made using AI</div>', cls='card', track=4)
pop('#k2', C2a, 0.4, 'x:80,opacity:0', 'x:0,opacity:1', 'power3.out')
hide('#k2s', C2a); hide('#k2q', C2a)
GAV = wt(3, 'बुलाया')
js(f'tl.fromTo("#k2g",{{rotate:-40}},{{rotate:10,duration:0.18,yoyo:true,repeat:1,ease:"power2.in",immediateRender:false}},{GAV - 0.1:.3f});')
STP = wt(3, 'AI')
pop('#k2s', STP - 0.05, 0.3, 'scale:2.6,opacity:0,rotate:-35', 'scale:1,opacity:1,rotate:-12', 'back.out(2.2)')
js(f'tl.to(["#k2d","#k2s","#k2g","#k2h"],{{opacity:0,y:-30,duration:0.25}},{st(4) - 0.1:.3f});')
pop('#k2q', st(4) + 0.05, 0.4, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.6)')
punch(GAV); flash(STP, 0.3); punch(STP); punch(wt(4, 'दिमाग़')); punch(wt(4, 'सिर्फ़'), 1.05)

# ---- card 3: encryption weaknesses (the hook's payoff)
C3a, C3b = st(5) - 0.15, st(7) - 0.15
clip('k3', C3a, C3b, bar(3, 'Anthropic + OpenAI', 'internet security') + '<div class="ttl" id="k3h">AI ne <b>encryption ke maths</b> mein kamzoriyan dhoondhi</div>'
     f'<div class="lock" id="k3l">{lock_svg("l3", "l3c")}</div>'
     '<div class="chips" id="k3c"><div class="chip" style="background:#E5322B">🔓 kamzoriyan mili</div><div class="chip" style="background:#2a2421">🔑 internet ka taala</div></div>'
     '<div class="ok" id="k3o1" style="background:#12233a;border:2px solid #7CC4FF">🏛️ US government ko <b style="color:#7CC4FF">report</b> kiya</div>'
     '<div class="ok" id="k3o2" style="top:470px;background:#122a1c;border:2px solid #4BE08A">✅ Companies: aam logon ke liye <b style="color:#4BE08A">abhi koi urgent khatra nahi</b></div>'
     '<div class="src">Source: AP report, 5 Dec 2026 (companies’ own statements)</div>', cls='card', track=4)
pop('#k3', C3a, 0.4, 'y:60,opacity:0', 'y:0,opacity:1', 'power3.out')
js(f'tl.set("#l3c .ck",{{strokeDasharray:1,strokeDashoffset:1}},{C3a:.3f});')
hide('#k3c', C3a); hide('#k3o1', C3a); hide('#k3o2', C3a)
CR3 = wt(5, 'कमज़ोरियाँ')
js(f'tl.to("#l3c .ck",{{strokeDashoffset:0,duration:0.3,stagger:0.08}},{CR3:.3f});')
js(f'tl.fromTo("#k3l",{{x:-12}},{{x:12,duration:0.05,yoyo:true,repeat:7,ease:"none",immediateRender:false}},{CR3:.3f});')
pop('#k3c', CR3 + 0.25, 0.3, 'y:30,opacity:0', 'y:0,opacity:1')
js(f'tl.to(["#k3l","#k3c","#k3h"],{{opacity:0,y:-30,duration:0.25}},{st(6) - 0.1:.3f});')
pop('#k3o1', st(6) + 0.05, 0.4, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.6)')
pop('#k3o2', wt(6, 'आम') - 0.1, 0.4, 'x:80,opacity:0', 'x:0,opacity:1', 'back.out(1.6)')
punch(wt(5, 'Anthropic')); flash(CR3, 0.4); punch(CR3, 1.08); punch(wt(6, 'सरकार')); punch(wt(6, 'urgent'), 1.05)

# ---- takeaway
C4a = st(7) - 0.15
clip('k4', C4a, S1 + 0.1, '<div class="big" id="k4a">AI ab sirf<br><b>jawab</b> nahi deta…</div>'
     '<div class="big" id="k4b" style="top:470px;font-size:100px">🔐 taale bhi<br><b>check</b> karta hai</div>', cls='card', track=4, style='background:#120d0b')
pop('#k4', C4a, 0.35, 'scale:.9,opacity:0', 'scale:1,opacity:1', 'back.out(1.6)')
hide('#k4b', C4a); pop('#k4b', wt(7, 'ताले') - 0.05, 0.4, 'scale:1.6,opacity:0', 'scale:1,opacity:1', 'back.out(2)')
punch(wt(7, 'ताले')); flash(wt(7, 'ताले'), 0.25)

# ---- CTA (full screen again); no fade-to-black: the last frame loops back into the hook
clip('cta', S1 + 0.25, TOT, '<div class="c1t">Sabse <b>CRAZY</b><br>kaunsi lagi?</div><div class="row"><div id="o1">1</div><div id="o2">2</div><div id="o3">3</div></div>'
     '<div class="c3t">Comment karo 👇 1, 2 ya 3</div>', track=5)
pop('#cta .c1t', S1 + 0.25, 0.35, 'y:-30,opacity:0', 'y:0,opacity:1', 'power3.out')
for k_, d in enumerate((0.45, 0.6, 0.75)): pop(f'#o{k_ + 1}', S1 + d, 0.3, 'scale:0,opacity:0', 'scale:1,opacity:1', 'back.out(2.5)')
pop('#cta .c3t', wt(8, 'Comment') - 0.05, 0.3, 'y:20,opacity:0', 'y:0,opacity:1')
clip('send', wt(8, 'भेजो') - 0.3, TOT, '📤 Us dost ko bhejo jo bolta hai “AI bas chatbot hai” 😂', track=6)
pop('#send', wt(8, 'भेजो') - 0.3, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(wt(8, 'Comment')); punch(wt(8, 'भेजो'), 1.05)
for t in (TOT - 2.2, TOT - 1.0):
    js(f'tl.fromTo(["#o1","#o2","#o3","#send"],{{scale:1.1}},{{scale:1,duration:0.35,ease:"power3.out",immediateRender:false,stagger:0.05}},{t:.3f});')

# ---- word captions: lower third in full screen, on the seam in split screen (hook headline already says line 0's start)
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
            js(f'tl.set("#w{k}_{j}",{{color:"#FF9A4D"}},{w["t0"]:.3f});tl.set("#w{k}_{j}",{{color:"#ffffff"}},{max(w["t0"] + 0.01, w["t1"]):.3f});')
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
ev = {'impact': [0.0, CRACK0, CR3], 'whoosh': [S0, C2a, C3a, C4a, S1], 'click': [GAV, STP, st(2), T1 + 0.05, wt(8, 'Comment')],
      'typing': [[T0, T1 - T0]], 'chime': [st(6) + 0.05, wt(6, 'आम') - 0.1], 'riser': [[C3a - 1.0, C3a]], 'coin': []}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.42, 'tech']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
