#!/usr/bin/env python3
"""Reel 9 (WhatsApp E2EE) master thumbnail / cover, 1080x1920. Layers: the 3D locked message box in front of the servers, a circular
inset of the red 6-digit code, a phone showing what the server sees ("#@!%&" behind a lock), and a shocked Avir cutout with a
stop hand (WaAvir rendered with --props '{"cut":true,"shock":true}'). Everything important sits in the centre 1080x1440 (Instagram grid crop).
  python3 maps_master_thumb.py <dir with fonts/, road.png (servers + locked box), cart.png (red code), avir.png>  → thumb_master.png + grid_preview.png"""
import sys, subprocess, os
from pathlib import Path
D = Path(sys.argv[1])
F = '''@font-face{font-family:IDB;src:url(fonts/InterDisplay-Black.otf)}@font-face{font-family:IXB;src:url(fonts/Inter-ExtraBold.otf)}
@font-face{font-family:ISB;src:url(fonts/Inter-SemiBold.otf)}@font-face{font-family:JBM;src:url(fonts/JetBrainsMono-Medium.ttf)}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;background:#05070a;color:#fff;font-family:IDB}.a{position:absolute}'''
V = f'''<!doctype html><html><head><meta charset="utf-8"><style>{F}
.ph{{left:636px;top:760px;width:390px;height:720px;border-radius:56px;background:#0b0e13;border:10px solid #1c2129;box-shadow:0 0 0 3px #3a414c,0 40px 90px rgba(0,0,0,.75),0 0 90px rgba(255,59,48,.35);overflow:hidden;transform:rotate(7deg)}}
</style></head><body>
<img class="a" src="road.png" style="left:-60px;top:-40px;width:1200px;height:2133px;object-fit:cover;filter:saturate(1.25) contrast(1.1) brightness(.8)">
<div class="a" style="inset:0;background:radial-gradient(ellipse 700px 900px at 50% 55%,rgba(0,0,0,0) 35%,rgba(0,0,0,.6) 100%),linear-gradient(180deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.5) 22%,rgba(0,0,0,.1) 38%,rgba(0,0,0,0) 60%,rgba(0,0,0,.75) 100%)"></div>
<!-- headline -->
<div class="a" style="left:40px;top:258px;padding:10px 20px;border-radius:12px;background:#25D366;color:#111;font-size:34px;box-shadow:0 0 30px rgba(37,211,102,.7)">🔐 SACH YA JHOOTH?</div>
<div class="a" style="right:40px;top:264px;padding:8px 16px;border-radius:999px;background:rgba(0,0,0,.6);border:2px solid #fff;font-family:JBM;font-size:22px">AI CREATOR · 3D</div>
<div class="a" style="left:0;width:1080px;top:340px;text-align:center">
 <div style="font-size:118px;line-height:.9;letter-spacing:-4px;color:#25D366;text-shadow:0 10px 0 #06301a,0 0 60px rgba(37,211,102,.7)">WHATSAPP BHI</div>
 <div style="display:inline-block;margin-top:22px;font-size:92px;line-height:1;letter-spacing:-3px;white-space:nowrap;padding:8px 30px 18px;background:#FF3B30;border-radius:26px;transform:rotate(-3deg);
   box-shadow:0 0 80px rgba(255,59,48,.8),0 16px 0 #7a1510">NAHI padh sakta 🤯</div>
</div>
<!-- shocked Avir with a stop hand -->
<img class="a" src="avir.png" style="left:-230px;top:470px;width:1040px;height:1849px;object-fit:cover;filter:drop-shadow(0 30px 50px rgba(0,0,0,.7)) saturate(1.08)">
<!-- code inset -->
<div class="a" style="left:46px;top:760px;width:300px;height:300px;border-radius:50%;overflow:hidden;border:8px solid #fff;box-shadow:0 0 0 6px #FF3B30,0 30px 60px rgba(0,0,0,.7)">
 <img src="cart.png" style="width:300px;height:300px;object-fit:cover;transform:scale(1.15)"></div>
<div class="a" style="left:70px;top:1040px;padding:8px 18px;border-radius:14px;background:#111;border:3px solid #FF3B30;font-size:36px;transform:rotate(-5deg)">6-digit code ⚠️</div>
<!-- phone: what the server sees -->
<div class="a ph" style="box-shadow:0 0 0 3px #3a414c,0 40px 90px rgba(0,0,0,.75),0 0 90px rgba(37,211,102,.35)">
 <div style="position:absolute;left:0;top:0;width:370px;height:700px;background:linear-gradient(180deg,#0f2a1a,#0b0e13)"></div>
 <div style="position:absolute;left:0;width:370px;top:40px;text-align:center;font-family:IXB;font-size:30px;color:#9fb">SERVER ko dikhta:</div>
 <div style="position:absolute;left:0;width:370px;top:110px;text-align:center;font-size:130px">🔒</div>
 <div style="position:absolute;left:0;width:370px;top:290px;text-align:center;font-family:JBM;font-size:52px;color:#FF6B5E">#@!%&amp;*?</div>
 <div style="position:absolute;left:24px;right:24px;top:420px;padding:14px 16px;border-radius:20px;background:#005C4B;font-family:IXB;font-size:34px;text-align:center">Dost ko: "Hi! :)" ✅</div>
 <div style="position:absolute;left:16px;right:16px;bottom:30px;padding:12px 16px;border-radius:22px;background:#FFCC00;color:#111;font-size:30px;text-align:center">🔑 chaabi sirf Dost ke paas</div>
</div>
<!-- bottom hook -->
<div class="a" style="left:0;width:1080px;top:1560px;text-align:center">
 <div style="display:inline-block;padding:18px 36px;border-radius:999px;background:#FFCC00;color:#111;font-size:52px;box-shadow:0 20px 40px rgba(0,0,0,.6);transform:rotate(-1.5deg)">😱 Phir account chori kaise?</div>
</div>
</body></html>'''
(D / 'thumb.html').write_text(V)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}/thumb.html');await p.waitForTimeout(1000);await p.screenshot({{path:'{D}/thumb_master.png'}});await b.close();}})();'''
(D / 'shot.js').write_text(js)
subprocess.run(['node', str(D / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(D / 'thumb_master.png'), '-vf', 'crop=1080:1440:0:240', str(D / 'grid_preview.png')], check=True)
print('ok')
