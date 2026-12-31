#!/usr/bin/env python3
"""Reel 15 ("Tumhara 2027 word") — interactive HyperFrames edit (1080x1920).
A fast-spinning slot of Hinglish words in the top panel (never stops) + a center pick-band — viewers PAUSE to land on their 2027 word.
Avir hypes from the bottom (split). Festive gradient + confetti.
  python3 word_edit.py <data.json> <hf_dir> <voice_track.wav>"""
import json, sys, html, random
from pathlib import Path

D = json.load(open(sys.argv[1])); HF = Path(sys.argv[2]); VOICE = sys.argv[3]; L = D['lines']; TOT = D['total']
for l in L:
    if isinstance(l['words'], str): l['words'] = eval(l['words'])
st = lambda i: L[i]['start']; en = lambda i: L[i]['start'] + L[i]['dur']
def wt(i, sub): return next((w['t0'] for w in L[i]['words'] if sub in w['w']), st(i))
S0 = st(1) - 0.15                      # split begins right after the hook line
S1 = en(len(L) - 1) + 0.3              # stays split till the end
SPLIT_Y, SPLIT_CLIP = 640, 420
rng = random.Random(2027)

WORDS = ['❤️ Pyaar', '💰 Paisa', '📈 Promotion', '✨ Glow-up', '✈️ Travel', '💪 Sehat', '💍 Shaadi',
         '🏠 Naya Ghar', '⭐ Fame', '🧘 Sukoon', '🤝 Sachhe Dost', '🎓 Topper', '💼 Business', '🚗 Nayi Gaadi',
         '🏆 Success', '🌍 Adventure', '😄 Khushi', '👨\u200d👩\u200d👧 Family Time', '🔥 Comeback', '🙏 Barkat']
WH = 150  # word row height
NW = len(WORDS)
WINH = 760  # word window height inside the top panel

css = r'''
@font-face { font-family: IDB; src: url(fonts/InterDisplay-Black.otf); } @font-face { font-family: IXB; src: url(fonts/Inter-ExtraBold.otf); }
@font-face { font-family: ISB; src: url(fonts/Inter-SemiBold.otf); } @font-face { font-family: JBM; src: url(fonts/JetBrainsMono-Medium.ttf); }
@font-face { font-family: DEV; src: url(fonts/NotoSansDevanagari.ttf); font-weight: 100 900; }
* { margin:0; padding:0; box-sizing:border-box; } html, body { width:1080px; height:1920px; overflow:hidden; background:#000; }
#root { position:relative; width:1080px; height:1920px; overflow:hidden; color:#fff; font-family: IXB, DEV, sans-serif; background:#0a0612; }
.clip { position:absolute; }
#avir { left:0; top:0; width:1080px; height:1920px; object-fit:cover; transform-origin:50% 34%; }
#bg { left:0; top:0; width:1080px; height:1066px; background: radial-gradient(ellipse 1000px 760px at 50% 40%, #241046, #0a0612 74%); }
#shade { left:0; top:1066px; width:1080px; height:854px; background: linear-gradient(180deg, rgba(10,6,18,1) 0%, rgba(10,6,18,0) 18%, rgba(0,0,0,0) 70%, rgba(0,0,0,.5) 100%); }
#seam { left:0; top:1070px; width:1080px; height:6px; background:linear-gradient(90deg,#b06bff,#ff5e8a,#ffcc55,#7cc4ff); transform-origin:0 50%; }
#prog { left:0; top:0; width:1080px; height:8px; background:linear-gradient(90deg,#b06bff,#ff5e8a,#ffcc55); transform-origin:0 50%; }
#ai { left:40px; top:28px; padding:8px 18px; border-radius:999px; background:rgba(10,6,18,.6); border:1px solid rgba(255,255,255,.22); font-family:ISB; font-size:21px; }
#recon { right:40px; top:26px; padding:8px 18px; border-radius:999px; background:rgba(176,107,255,.3); border:1px solid rgba(176,107,255,.6); font-family:IDB; font-size:22px; }
#hook { left:0; width:1080px; top:40px; text-align:center; }
#hook .k { display:inline-block; font-family:IDB; font-size:44px; padding:10px 26px 12px; background:#b06bff; color:#190c2b; border-radius:16px; box-shadow:0 0 44px rgba(176,107,255,.7); }
#hook .h2 { font-family:IDB; font-size:66px; line-height:1.05; margin-top:14px; text-shadow:0 6px 0 #000, 0 0 30px rgba(0,0,0,.85); } #hook .h2 b { color:#ffcc55; }
.slotwrap { position:absolute; left:60px; top:150px; width:960px; height:''' + str(WINH) + r'''px; border-radius:34px; overflow:hidden; background:linear-gradient(180deg,rgba(20,10,38,.75),rgba(10,6,18,.9)); border:2px solid rgba(255,255,255,.12); box-shadow:0 30px 80px rgba(0,0,0,.6); }
.slotfade { position:absolute; left:0; width:960px; height:220px; z-index:3; pointer-events:none; }
.reel { position:absolute; left:0; top:0; width:960px; }
.wrow { height:''' + str(WH) + r'''px; display:flex; align-items:center; justify-content:center; font-family:IDB; font-size:82px; color:#fff; gap:20px; }
.pickband { position:absolute; left:40px; width:1000px; height:160px; z-index:4; border-radius:22px; border:4px solid #ffcc55; box-shadow:0 0 50px rgba(255,204,85,.6), inset 0 0 40px rgba(255,204,85,.15); background:rgba(255,204,85,.06); }
.picklab { position:absolute; left:0; width:1080px; z-index:5; text-align:center; font-family:IDB; font-size:40px; color:#ffcc55; text-shadow:0 3px 0 #000; }
.pausebig { position:absolute; left:0; width:1080px; z-index:6; text-align:center; }
.pausebig .t { font-family:IDB; font-size:130px; color:#fff; text-shadow:0 8px 0 #000, 0 0 50px rgba(255,94,138,.8); } .pausebig .t b{color:#ff5e8a}
.cap { left:40px; width:1000px; display:flex; justify-content:center; }
.cap .pill { max-width:980px; text-align:center; padding:8px 24px 14px; border-radius:22px; background:rgba(10,6,18,.68); }
.cap span { display:inline-block; margin:0 7px; font-size:52px; line-height:1.3; font-family: DEV, IXB, sans-serif; font-weight:800; }
.chip { display:inline-block; padding:14px 26px; border-radius:999px; font-family:IDB; font-size:42px; box-shadow:0 20px 50px rgba(0,0,0,.5); }
#cmt { left:0; width:1080px; top:1120px; text-align:center; }
#send { left:40px; top:1230px; width:1000px; text-align:center; }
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
def flash(t, o=0.4): js(f'tl.fromTo("#flash",{{opacity:{o}}},{{opacity:0,duration:0.18,immediateRender:false}},{t:.3f});')

cf_i = [0]; CFCOL = ['#b06bff', '#ff5e8a', '#ffcc55', '#7cc4ff', '#8affc0', '#ffffff']
def confetti(t0, t1, n=70):
    for _ in range(n):
        cid = f'cf{cf_i[0]}'; cf_i[0] += 1
        x = rng.randint(10, 1060); col = rng.choice(CFCOL); w = rng.randint(14, 26); h = rng.randint(20, 40)
        delay = t0 + rng.uniform(0, max(0.1, (t1 - t0) - 1.8)); dur = rng.uniform(1.9, 3.0); sway = rng.randint(-80, 80); rot = rng.randint(300, 1000)
        H.append(f'<div class="clip" id="{cid}" style="left:{x}px;top:-40px;width:{w}px;height:{h}px;background:{col};border-radius:3px;opacity:0.9;mix-blend-mode:screen" data-start="{delay:.3f}" data-duration="{dur+0.3:.3f}" data-track-index="2"></div>')
        js(f'tl.fromTo("#{cid}",{{y:0,x:0,rotation:0}},{{y:2010,x:{sway},rotation:{rot},duration:{dur:.2f},ease:"none",immediateRender:false}},{delay:.3f});')

# base
H.append(f'<video id="avir" class="clip" src="media/avir.mp4" muted playsinline data-start="0" data-duration="{TOT:.3f}" data-track-index="0"></video>')
clip('bg', 0, TOT, track=1)
clip('shade', 0, TOT, track=1)
js(f'tl.to("#avir",{{y:{SPLIT_Y},clipPath:"inset({SPLIT_CLIP}px 0px 0px 0px)",duration:0.5,ease:"power3.inOut"}},{S0:.3f});')
js('tl.set("#avir",{clipPath:"inset(0px 0px 0px 0px)"},0);')
clip('seam', S0, TOT, track=3); js(f'tl.fromTo("#seam",{{opacity:1,scaleX:0}},{{scaleX:1,duration:0.5,ease:"power3.out"}},{S0:.3f});')
clip('prog', 0, TOT, track=9); js(f'tl.fromTo("#prog",{{scaleX:0}},{{scaleX:1,duration:{TOT:.3f},ease:"none"}},0);')
clip('ai', 0.2, TOT, '🤖 Avir is an AI-generated virtual creator', track=10)
clip('recon', 0.2, TOT, '🔮 Pick your 2027', track=10)
clip('flash', 0, TOT, track=12)
confetti(S0, TOT, n=80)

# ---- the spinning word slot (top), spins the WHOLE reel
rows = ''.join(f'<div class="wrow">{html.escape(w)}</div>' for w in WORDS) * 2
H.append(f'<div class="clip slotwrap" data-start="0" data-duration="{TOT:.3f}" data-track-index="4"><div class="reel" id="reel">{rows}</div></div>')
H.append(f'<div class="clip slotfade" style="left:60px;top:150px;background:linear-gradient(180deg,#120a24,rgba(18,10,36,0))" data-start="0" data-duration="{TOT:.3f}" data-track-index="5"></div>')
H.append(f'<div class="clip slotfade" style="left:60px;top:{150+WINH-220}px;background:linear-gradient(0deg,#0a0612,rgba(10,6,18,0))" data-start="0" data-duration="{TOT:.3f}" data-track-index="5"></div>')
# center pick band (vertically centered in the window)
BAND_Y = 150 + WINH // 2 - 80
clip('band', 0, TOT, '', cls='pickband', track=6, style=f'top:{BAND_Y}px')
js(f'tl.fromTo("#band",{{opacity:0.5,boxShadow:"0 0 20px rgba(255,204,85,.3)"}},{{opacity:1,duration:0.6,yoyo:true,repeat:{int(TOT/0.6)+2},ease:"sine.inOut",immediateRender:false}},0);')
clip('picklab', 0.3, TOT, '👆 Yahan jo ruke = tumhara 2027', cls='picklab', track=6, style=f'top:{BAND_Y+168}px')
# spin: translate the reel up by NW*WH per cycle (seamless because rows are doubled), fast, repeating all reel
CYCLE = 2.6
js(f'tl.fromTo("#reel",{{y:0}},{{y:{-NW*WH},duration:{CYCLE},ease:"none",repeat:{int(TOT/CYCLE)+2},immediateRender:false}},0);')

# hook title (line 0)
clip('hook', 0, S0, '<div class="k">🔮 2027 LOADING…</div><div class="h2">Ye reel tumhara<br><b>2027</b> decide karegi!</div>', track=7)
js('tl.fromTo("#hook .k",{scale:1.25,opacity:0},{scale:1,opacity:1,duration:0.3,ease:"back.out(2.4)",immediateRender:false},0.15);')
flash(0.06, 0.4)

# PAUSE moment (line 2)
pz = wt(2, 'पॉज़') if any('पॉज़' in w['w'] for w in L[2]['words']) else st(2) + 1.0
clip('pausebig', st(2) - 0.05, st(3) - 0.1, '<div class="t"><b>ABHI</b><br>PAUSE! 👆</div>', cls='pausebig', track=8, style='top:300px')
js(f'tl.fromTo("#pausebig .t",{{scale:0.4,opacity:0}},{{scale:1,opacity:1,duration:0.35,ease:"back.out(2.2)",immediateRender:false}},{pz-0.1:.3f});')
js(f'tl.to("#pausebig .t",{{scale:1.12,duration:0.3,yoyo:true,repeat:4,ease:"sine.inOut"}},{pz+0.25:.3f});')
flash(pz, 0.5); punch(pz, 1.07)
# speed the slot into a frantic blur right at the pause call
js(f'tl.fromTo("#reel",{{filter:"blur(0px)"}},{{filter:"blur(3px)",duration:0.25,yoyo:true,repeat:1,immediateRender:false}},{pz-0.1:.3f});')

# CTA (lines 5-6)
CM = max(wt(5, 'कमेंट') - 0.05, TOT - 7.5)
clip('cmt', CM, TOT, '<span class="chip" style="background:#b06bff;color:#190c2b;font-size:44px">💬 Apna word comment karo 👇</span>', track=7)
pop('#cmt .chip', CM, 0.35, 'y:40,opacity:0', 'y:0,opacity:1', 'back.out(2)')
clip('send', en(6) - 1.6, TOT, '<span class="chip" style="background:#1A73E8;font-size:38px;line-height:1.25;border-radius:26px">📤 Dost ko bhejo — uska<br>2027 word guess karo 🔮</span>', track=7)
pop('#send .chip', en(6) - 1.6, 0.35, 'x:-70,opacity:0', 'x:0,opacity:1', 'back.out(1.8)')
punch(CM, 1.05)
# keep avir lively
t_ = S0 + 1.4
while t_ < TOT - 0.6: punch(t_, 1.04); t_ += 1.8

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
    if i == 2: continue   # pause line uses the big PAUSE graphic
    gs = groups(l['words'])
    for gi, g in enumerate(gs):
        t0 = g[0]['t0'] - 0.04; t1 = gs[gi + 1][0]['t0'] - 0.04 if gi + 1 < len(gs) else en(i) + 0.3
        sp = ''.join(f'<span id="w{k}_{j}">{html.escape(w["w"].strip("“”"))}</span>' for j, w in enumerate(g) if w['w'] != '—')
        clip(f'c{k}', t0, t1, f'<div class="pill">{sp}</div>', cls='cap', track=11, style='top:1480px')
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
ev = {'impact': [0.06, pz], 'whoosh': [S0, st(2) - 0.12, st(3) - 0.12], 'click': [CM, en(6) - 1.6], 'typing': [],
      'chime': [st(3) + 0.2], 'coin': [], 'riser': [[pz - 0.9, pz]]}
json.dump({'total': TOT, 'lines': [{'start': l['start'], 'dur': l['dur']} for l in L], 'voices': [[VOICE, 0.0, 1.0]], 'ev': ev,
           'plan': [[0.0, TOT, 0.4, 'bright']], 'clear': True}, open(HF / 'edit.json', 'w'), indent=1)
print('ok', round(TOT, 2), 'split', round(S0, 2), 'words', NW, 'captions', k)
