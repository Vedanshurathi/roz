#!/usr/bin/env python3
"""Reel 7 master thumbnail / cover, 1080x1920. Layers: the 3D aerial shot (empty road glowing red), a circular inset of the
handcart full of phones, a phone showing the map's "HEAVY TRAFFIC", and a shocked Avir cutout (MapsAvir rendered with
--props '{"cut":true,"shock":true}'). Everything important sits in the centre 1080x1440 (Instagram grid crop).
  python3 maps_master_thumb.py <dir with fonts/, road.png, cart.png, avir.png>  → thumb_master.png + grid_preview.png"""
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
<div class="a" style="left:40px;top:258px;padding:10px 20px;border-radius:12px;background:#E5322B;font-size:34px;box-shadow:0 0 30px rgba(229,50,43,.7)">🚨 SACHI GHATNA · 2020</div>
<div class="a" style="right:40px;top:264px;padding:8px 16px;border-radius:999px;background:rgba(0,0,0,.6);border:2px solid #fff;font-family:JBM;font-size:22px">AI CREATOR · 3D</div>
<div class="a" style="left:0;width:1080px;top:340px;text-align:center">
 <div style="font-size:150px;line-height:.9;letter-spacing:-5px;color:#7CC4FF;text-shadow:0 10px 0 #06213d,0 0 60px rgba(60,150,255,.75)">99 PHONES</div>
 <div style="display:inline-block;margin-top:22px;font-size:116px;line-height:1;letter-spacing:-3px;white-space:nowrap;padding:8px 32px 18px;background:#FF3B30;border-radius:26px;transform:rotate(-3deg);
   box-shadow:0 0 80px rgba(255,59,48,.8),0 16px 0 #7a1510">= FAKE JAM 🤯</div>
</div>
<!-- shocked Avir -->
<img class="a" src="avir.png" style="left:-200px;top:470px;width:1040px;height:1849px;object-fit:cover;filter:drop-shadow(0 30px 50px rgba(0,0,0,.7)) saturate(1.08)">
<!-- cart inset -->
<div class="a" style="left:46px;top:760px;width:300px;height:300px;border-radius:50%;overflow:hidden;border:8px solid #fff;box-shadow:0 0 0 6px #FF3B30,0 30px 60px rgba(0,0,0,.7)">
 <img src="cart.png" style="width:300px;height:300px;object-fit:cover;transform:scale(1.35)"></div>
<div class="a" style="left:70px;top:1040px;padding:8px 18px;border-radius:14px;background:#111;border:3px solid #7CC4FF;font-size:40px;transform:rotate(-5deg)">📱 ×99 🛒</div>
<!-- phone: the map lies -->
<div class="a ph">
 <svg width="370" height="700" viewBox="0 0 370 700" style="position:absolute;left:0;top:0">
  <rect width="370" height="700" fill="#1a2230"/>
  <g stroke="#2c3a50" stroke-width="16"><path d="M-20 160 L400 120"/><path d="M-20 420 L400 470"/><path d="M60 -20 L120 720"/><path d="M300 -20 L250 720"/></g>
  <path d="M185 720 L185 -20" stroke="#3a4a62" stroke-width="40"/><path d="M185 720 L185 -20" stroke="#FF3B30" stroke-width="22" stroke-linecap="round"/>
  <circle cx="185" cy="520" r="18" fill="#3c96ff" stroke="#fff" stroke-width="6"/>
 </svg>
 <div style="position:absolute;left:16px;right:16px;top:26px;padding:14px 16px;border-radius:22px;background:#FF3B30;font-size:30px;white-space:nowrap;text-align:center;box-shadow:0 10px 30px rgba(0,0,0,.5)">🔴 HEAVY TRAFFIC</div>
 <div style="position:absolute;left:16px;right:16px;bottom:30px;padding:14px 16px;border-radius:22px;background:rgba(255,255,255,.95);color:#111;font-size:30px;text-align:center">asli mein: 0 gaadi 😳</div>
</div>
<!-- bottom hook -->
<div class="a" style="left:0;width:1080px;top:1560px;text-align:center">
 <div style="display:inline-block;padding:18px 36px;border-radius:999px;background:#FFCC00;color:#111;font-size:54px;box-shadow:0 20px 40px rgba(0,0,0,.6);transform:rotate(-1.5deg)">Google Maps HACK? 👇</div>
</div>
</body></html>'''
(D / 'thumb.html').write_text(V)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}/thumb.html');await p.waitForTimeout(1000);await p.screenshot({{path:'{D}/thumb_master.png'}});await b.close();}})();'''
(D / 'shot.js').write_text(js)
subprocess.run(['node', str(D / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(D / 'thumb_master.png'), '-vf', 'crop=1080:1440:0:240', str(D / 'grid_preview.png')], check=True)
print('ok')
