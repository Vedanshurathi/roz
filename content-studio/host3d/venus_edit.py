#!/usr/bin/env python3
"""Reel 12 ("Venus — ek din, ek saal se bada") — HyperFrames edit (1080x1920).
  0      full-screen spinning Venus (media/venus_spin.mp4) + hook text.
  s1-s6  split: Venus visuals + animated fact cards on top (243 vs 225, orbit, retrograde/sun-west, 117-day), Avir below.
  s7     joke (Avir full). cta  comment + send asks.
Writes index.html + edit.json (voice + SFX cues for reel3_audio.py).
  python3 venus_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub):
    return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
H0 = st(1) - 0.15
S0, S1 = st(1) - 0.15, st(7) - 0.15
SPLIT_Y, SPLIT_CLIP = 590, 370

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#05060d; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#vhero { left:0; top:0; width:1080px; height:1920px; object-fit:cover; }
#topbg { left:0; top:0; width:1080px; height:972px; opacity:0; background: radial-gradient(ellipse 900px 760px at 50% 42%, #140d22, #05060d 76%); }
#seam { left:0; top:960px; width:1080px; height:6px; background:linear-gradient(90deg,#ff8a3d,#ffcc55,#b06bff,#7cc4ff); opacity:0; transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#ff8a3d,#ffcc55,#b06bff); transform-origin:0 50%; }
#shade { left:0; top:0; width:1080px; height:1920px; background: linear-gradient(180deg, rgba(0,0,0,.72) 0%, rgba(0,0,0,.18) 26%, rgba(0,0,0,0) 40%, rgba(0,0,0,0) 60%, rgba(0,0,0,.6) 100%); }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(8,6,14,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#recon { right:40px; top:26px; padding:8px 18px; border-radius:999px; background:rgba(8,6,14,.6); border:1px solid rgba(255,255,255,.3); font-family:ISB; font-size:21px; }
#hook { left:0; width:1080px; top:118px; text-align:center; }
#hook .k { display:inline-block; font-family:IDB; font-size:40px; padding:10px 24px 12px; background:#B06BFF; border-radius:16px; transform:rotate(-2deg); box-shadow:0 0 40px rgba(176,107,255,.6); }
#hook .h2 { font-family:IDB; font-size:86px; line-height:1.04; margin-top:22px; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.85); }
#hook .h2 b { color:#FFB347; } #hook .h2 i { font-style:normal; color:#7CC4FF; }
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:44px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
.card { left:40px; top:110px; width:1000px; height:830px; border-radius:34px; overflow:hidden; background:#0a0a14; border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); }
#vcard, #vretro { left:40px; top:110px; width:1000px; height:830px; object-fit:cover; border-radius:34px; }
.src { position:absolute; left:64px; top:900px; font-family:ISB; font-size:22px; color:rgba(255,255,255,.82); text-shadow:0 2px 6px #000; }
.vbig { position:absolute; left:40px; top:110px; width:1000px; height:830px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
.vbig .ic { font-size:120px; filter:drop-shadow(0 8px 24px rgba(0,0,0,.7)); }
.vbig .t { font-family:IDB; font-size:66px; line-height:1.08; margin-top:6px; text-shadow:0 6px 0 #000, 0 0 30px rgba(0,0,0,.8); }
.vbig .n { font-family:IDB; font-size:150px; line-height:1; color:#FFB347; text-shadow:0 8px 0 #000, 0 0 50px rgba(255,138,61,.6); }
.vbig .u { font-family:IDB; font-size:52px; letter-spacing:2px; }
#cmp { position:absolute; left:40px; top:110px; width:1000px; height:830px; display:flex; flex-direction:column; align-items:center; justify-content:center; text-align:center; }
#cmp .big { font-family:IDB; font-size:230px; line-height:1; text-shadow:0 10px 0 #000, 0 0 60px rgba(176,107,255,.6); }
#cmp .big b { color:#FFB347; } #cmp .big i { font-style:normal; color:#7CC4FF; }
#cmp .sub { font-family:IDB; font-size:70px; margin-top:4px; } #cmp .sub b { color:#FFB347; } #cmp .sub i { font-style:normal; color:#7CC4FF; }
.orbit { position:absolute; width:300px; height:300px; }
.orbit .ring { position:absolute; left:0; top:0; width:300px; height:300px; border-radius:50%; border:3px dashed rgba(255,204,85,.55); }
.orbit .sun { position:absolute; left:120px; top:120px; width:60px; height:60px; border-radius:50%; background:radial-gradient(circle,#ffd37a,#ff9a2e); box-shadow:0 0 40px rgba(255,160,50,.9); }
.orbit .spin { position:absolute; left:0; top:0; width:300px; height:300px; }
.orbit .pl { position:absolute; left:134px; top:-8px; width:34px; height:34px; border-radius:50%; background:radial-gradient(circle at 35% 35%,#e9cf93,#8a6a34); box-shadow:0 0 16px rgba(233,207,147,.7); }
.arrow { position:absolute; font-family:IDB; font-size:92px; color:#7CC4FF; text-shadow:0 6px 0 #000; }
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(8,6,14,.66); }
.cap span { display:inline-block; margin:0 7px; font-size:54px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
#joke { left:0; width:1080px; top:300px; text-align:center; }
#joke .t { font-family:IDB; font-size:84px; line-height:1.06; text-shadow:0 8px 0 #000, 0 0 40px rgba(0,0,0,.8); } #joke .t b { color:#FFB347; }
#send { left:40px; top:150px; width:1000px; text-align:center; }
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
def flash(t, o=0.35): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.15,immediateRender:false}},{t:.3f});')

# ---- base layers
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
H.append(f'<video id="vhero" class="clip" src="media/venus_spin.mp4" muted playsinline loop data-start="0" data-duration="{H0 + 0.3:.3f}" data-track-index="1"></video>')
js(f'tl.to("#vhero",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('shade', 0, H0 + 0.3, track=2); js(f'tl.to("#shade",{{opacity:0,duration:0.3}},{H0:.3f});')
clip('topbg', 0, TOT, track=2)
js(f'tl.to("#topbg",{{opacity:1,duration:0.35}},{S0:.3f});tl.to("#topbg",{{opacity:0,duration:0.35}},{S1:.3f});')
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S0:.3f});')
js(f'tl.to("#avir",{{y:0,clipPath:"inset(0px 0px 0px 0px)",duration:0.45,ease:"power3.inOut"}},{S1:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, S1 + 0.4, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.45,ease:"power3.out"}},{S0 + 0.05:.3f});tl.to("#seam",{{opacity:0,duration:0.3}},{S1:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=8)
clip('recon', S0, S1, '🪐 Science · Venus', track=8)
clip('flash', 0, TOT, track=12)

# ---- hook (line 0): full-screen spinning Venus
clip('hook', 0, H0, '<div class="k">🪐 SPACE FACT</div><div class="h2">Ek grah jahan<br>ek <b>DIN</b>… ek<br><i>SAAL</i> se bada! 🤯</div>', track=5)
js('tl.fromTo("#hook .k",{scale:1.25},{scale:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.2);')
flash(0.05, 0.5); punch(wt(0, 'दिन'), 1.05, '#vhero'); punch(wt(0, 'साल'), 1.06, '#vhero'); flash(wt(0, 'साल'), 0.3)

# ---- split card: Venus visuals (lines 1-6)
clip('card', S0, S1 + 0.1, cls='card', track=4)
H.append(f'<video id="vcard" class="clip" src="media/venus_spin.mp4" muted playsinline loop data-start="{S0:.3f}" data-duration="{S1 + 0.1 - S0:.3f}" data-track-index="5"></video>')
pop('#vcard', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out'); pop('#card', S0, 0.4, 'y:-60,opacity:0', 'y:0,opacity:1', 'power3.out')
clip('src', S0, S1, '<div style="position:absolute;left:26px;top:838px;padding:7px 16px;border-radius:999px;background:rgba(5,6,13,.72);font-family:ISB;font-size:22px;color:rgba(255,255,255,.9);white-space:nowrap">Source: NASA Venus Fact Sheet · AI-made explainer</div>', track=8, style='left:40px;top:110px;width:1000px;height:830px')

# b1 (line1): hottest
clip('v1', st(1) - 0.05, st(2) - 0.12, '<div class="chip" style="position:absolute;left:50%;top:150px;transform:translateX(-50%);background:#E5322B;font-size:46px;white-space:nowrap">🔥 Sabse garam · ~465°C</div>', track=7, style='left:40px;top:110px;width:1000px;height:830px')
pop('#v1 .chip', st(1) + 0.1, 0.35, 'scale:.5,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)'); punch(st(1) + 0.1, 1.05, '#vcard')

# b2 (line2): 243-day spin
clip('v2', st(2) - 0.05, st(3) - 0.12, '<div class="vbig"><div class="ic">⟳</div><div class="t">1 poora ghoomao</div><div class="n">243</div><div class="u">EARTH DIN</div></div>', track=7)
pop('#v2 .ic', st(2) + 0.05, 0.4, 'rotate:-60,opacity:0', 'rotate:0,opacity:1', 'back.out(1.8)')
pop('#v2 .n', wt(2, 'घूमता') if False else st(2) + 0.35, 0.4, 'scale:.3,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)')
pop('#v2 .t', st(2) + 0.2, 0.3); pop('#v2 .u', st(2) + 0.5, 0.3); punch(st(2) + 0.35, 1.06, '#vcard')
for dt in (1.7, 2.9, 4.1):
    if st(2) + dt < st(3) - 0.3:
        js(f'tl.fromTo("#v2 .n",{{scale:1.1}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},{st(2) + dt:.3f});')
        js(f'tl.fromTo("#v2 .ic",{{rotation:-40}},{{rotation:0,duration:0.5,ease:"power2.out",immediateRender:false,transformOrigin:"50% 50%"}},{st(2) + dt:.3f});')
        punch(st(2) + dt, 1.03, '#vcard')

# b3 (line3): 225-day orbit, with a mini orbit diagram
clip('v3', st(3) - 0.05, st(4) - 0.12,
     '<div class="vbig"><div class="orbit" style="position:relative;margin-bottom:8px"><div class="ring"></div><div class="sun"></div><div class="spin" id="v3spin"><div class="pl"></div></div></div>'
     '<div class="t">Sun ke around</div><div class="n" style="color:#7CC4FF">225</div><div class="u">EARTH DIN</div></div>', track=7)
pop('#v3 .orbit', st(3) + 0.05, 0.4, 'scale:.4,opacity:0', 'scale:1,opacity:1', 'back.out(1.8)')
js(f'tl.fromTo("#v3spin",{{rotation:0}},{{rotation:360,duration:{max(0.6, st(4) - st(3)):.3f},ease:"none",transformOrigin:"50% 50%"}},{st(3) + 0.1:.3f});')
pop('#v3 .n', st(3) + 0.5, 0.4, 'scale:.3,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)'); pop('#v3 .t', st(3) + 0.25, 0.3); pop('#v3 .u', st(3) + 0.65, 0.3)
punch(st(3) + 0.5, 1.06, '#vcard')

# b4 (line4): the payoff 243 > 225
clip('cmp', st(4) - 0.05, st(5) - 0.12, '<div class="big"><b>243</b> &gt; <i>225</i></div><div class="sub"><b>DIN</b> &gt; <i>SAAL</i> 🤯</div>', track=7, style='left:40px;top:110px;width:1000px;height:830px')
pop('#cmp .big', st(4) + 0.05, 0.45, 'scale:.3,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
pop('#cmp .sub', st(4) + 0.4, 0.4, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
punch(st(4) + 0.05, 1.09, '#vcard'); flash(st(4) + 0.05, 0.4); punch(wt(4, 'लंबा'), 1.06, '#vcard')

# b5 (line5): retrograde — sun rises in the west (reversed spin)
H.append(f'<video id="vretro" class="clip" src="media/venus_retro.mp4" muted playsinline loop data-start="{st(5) - 0.05:.3f}" data-duration="{st(6) - 0.12 - (st(5) - 0.05):.3f}" data-track-index="6"></video>')
pop('#vretro', st(5) - 0.05, 0.3, 'opacity:0', 'opacity:1', 'power2.out')
clip('v5', st(5) - 0.05, st(6) - 0.12,
     '<div class="chip" style="position:absolute;left:50%;top:150px;transform:translateX(-50%);background:#7CC4FF;color:#06121f;font-size:44px;white-space:nowrap">⟲ Ulta ghoomta hai</div>'
     '<div class="chip" style="position:absolute;left:50%;top:720px;transform:translateX(-50%);background:#FFB347;color:#1a1206;font-size:46px;white-space:nowrap">☀️ Sun PASCHIM mein ugta hai</div>', track=7, style='left:40px;top:110px;width:1000px;height:830px')
pop('#v5 .chip:nth-child(1)', st(5) + 0.1, 0.35, 'x:-60,opacity:0', 'x:0,opacity:1', 'back.out(2)')
pop('#v5 .chip:nth-child(2)', wt(5, 'पश्चिम') - 0.05, 0.35, 'scale:.5,opacity:0', 'scale:1,opacity:1', 'back.out(2.2)')
punch(wt(5, 'पश्चिम'), 1.06, '#vretro'); flash(wt(5, 'पश्चिम'), 0.28)

# b6 (line6): 117-day solar day
clip('v6', st(6) - 0.05, S1 + 0.1, '<div class="vbig"><div class="ic">🌅 → 🌅</div><div class="t">Ek sunrise se agle tak</div><div class="n">117</div><div class="u">EARTH DIN</div></div>', track=7)
pop('#v6 .ic', st(6) + 0.05, 0.4, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
pop('#v6 .n', st(6) + 0.45, 0.4, 'scale:.3,opacity:0', 'scale:1,opacity:1', 'back.out(2.4)'); pop('#v6 .t', st(6) + 0.2, 0.3); pop('#v6 .u', st(6) + 0.6, 0.3)
punch(st(6) + 0.45, 1.06, '#vcard')
for dt in (1.7, 2.9):  # keep motion alive on the held 117 card
    js(f'tl.fromTo("#v6 .n",{{scale:1.12}},{{scale:1,duration:0.45,ease:"power3.out",immediateRender:false}},{st(6) + dt:.3f});')
    js(f'tl.fromTo("#v6 .ic",{{y:-14}},{{y:0,duration:0.5,ease:"bounce.out",immediateRender:false}},{st(6) + dt:.3f});')
    punch(st(6) + dt, 1.04, '#vcard')

# ---- joke (line 7, Avir full)
clip('joke', st(7) + 0.1, en(7) + 0.4, '<div class="t">Yahan <b>"good morning"</b> bolo…<br>agli subah <b>mahino</b> baad! 😅</div>', track=7)
pop('#joke .t', st(7) + 0.15, 0.4, 'y:50,opacity:0', 'y:0,opacity:1', 'back.out(1.8)'); punch(st(7) + 0.15, 1.05)

# ---- CTA (line 8)
CM = wt(8, 'Comment') if any('Comment' in w['w'] for w in L[8]['words']) else wt(8, 'कमेंट')
clip('cmt', CM - 0.05, TOT, '<span class="chip" style="background:#B06BFF;font-size:46px">💬 Aise facts chahiye? Comment: <b>PLANET</b> 🪐</span>', track=7, style='left:0;width:1080px;top:1520px;text-align:center')
pop('#cmt .chip', CM - 0.05, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', en(8) + 0.15, TOT, '<span class="chip" style="background:#1A73E8;font-size:40px;line-height:1.25;border-radius:26px">📤 Us dost ko bhejo jo<br>space pasand karta hai 🚀</span>', track=5)
pop('#send .chip', en(8) + 0.15, 0.35, 'x:-80,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(CM, 1.05); punch(en(8) + 0.15); punch(en(8) + 1.6, 1.04)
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
ev = {'impact': [0.0, wt(0, 'साल'), st(4) + 0.05, wt(5, 'पश्चिम')],
      'whoosh': [H0, st(2) - 0.12, st(3) - 0.12, st(4) - 0.12, st(5) - 0.12, st(6) - 0.12, S1],
      'click': [CM, en(8) + 0.15], 'typing': [],
      'chime': [st(2) + 0.35, st(3) + 0.5, st(6) + 0.45], 'coin': [],
      'riser': [[st(4) - 1.0, st(4) + 0.05]]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'hook', round(H0, 2), 'split', round(S0, 2), round(S1, 2), 'captions', k)
