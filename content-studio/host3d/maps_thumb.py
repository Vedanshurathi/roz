#!/usr/bin/env python3
"""Reel 7 cover / thumbnail (Google Maps traffic), 1080x1920 (YouTube Shorts + Instagram Reel). Text, face and lock sit inside the centre
1080x1440 so the Instagram profile-grid crop (3:4) keeps them.
  python3 news_thumb.py <dir with fonts/ and bg.png>   → cover.png + grid_preview.png"""
import sys, subprocess, os
from pathlib import Path
D = Path(sys.argv[1])
F = '''@font-face{font-family:IDB;src:url(fonts/InterDisplay-Black.otf)}@font-face{font-family:IXB;src:url(fonts/Inter-ExtraBold.otf)}
@font-face{font-family:JBM;src:url(fonts/JetBrainsMono-Medium.ttf)}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;background:#000;color:#fff;font-family:IDB}.a{position:absolute}'''
LOCK = ('<svg viewBox="0 0 340 420" width="100%" height="100%">'
        '<path d="M80 190 V120 a90 90 0 0 1 180 0 V150" fill="none" stroke="#cfd5dc" stroke-width="34" stroke-linecap="round"/>'
        '<rect x="20" y="180" width="300" height="230" rx="40" fill="#FF7A2F"/><rect x="20" y="180" width="300" height="60" rx="30" fill="#ff9a5c" opacity=".55"/>'
        '<circle cx="170" cy="280" r="30" fill="#5a2a10"/><rect x="158" y="290" width="24" height="70" rx="10" fill="#5a2a10"/>'
        '<g stroke="#111" stroke-width="9" fill="none" stroke-linecap="round" stroke-linejoin="round">'
        '<path d="M110 182 L140 240 L118 280 L150 330 L132 408"/><path d="M250 182 L228 230 L262 270 L236 318"/></g></svg>')
V = f'''<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body>
<img class="a" src="bg.png" style="left:0;top:0;width:1080px;height:1920px;object-fit:cover;filter:saturate(1.15) contrast(1.05)">
<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.9) 0%,rgba(0,0,0,.55) 28%,rgba(0,0,0,0) 42%,rgba(0,0,0,0) 70%,rgba(0,0,0,.85) 100%)"></div>
<div class="a" style="left:40px;top:262px;padding:10px 20px;border-radius:12px;background:#E5322B;font-size:34px;box-shadow:0 0 30px rgba(229,50,43,.6)">🚨 SACHI GHATNA</div>
<div class="a" style="right:40px;top:268px;padding:8px 16px;border-radius:999px;background:rgba(0,0,0,.6);border:2px solid #fff;font-family:JBM;font-size:22px">AI CREATOR · 3D</div>
<div class="a" style="left:0;width:1080px;top:350px;text-align:center">
 <div style="font-size:96px;line-height:.98;letter-spacing:-2px;text-shadow:0 8px 0 #000,0 0 40px rgba(0,0,0,.8)">1 AADMI + <span style="color:#7CC4FF">99 PHONES</span></div>
 <div style="display:inline-block;margin-top:18px;font-size:120px;line-height:1;letter-spacing:-3px;white-space:nowrap;padding:6px 30px 16px;background:#FF3B30;border-radius:24px;transform:rotate(-3deg);
   box-shadow:0 0 70px rgba(255,59,48,.7),0 16px 0 #7a1510">FAKE JAM 🤯</div>
</div>
<div class="a" style="left:0;width:1080px;top:1500px;text-align:center">
 <div style="display:inline-block;padding:16px 34px;border-radius:999px;background:#fff;color:#111;font-size:48px;box-shadow:0 20px 40px rgba(0,0,0,.5);transform:rotate(-1.5deg)">Google Maps ko <span style="color:#E5322B">traffic</span> kaise pata? 👇</div>
</div>
</body></html>'''
(D / 'cover.html').write_text(V)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}/cover.html');await p.waitForTimeout(900);await p.screenshot({{path:'{D}/cover.png'}});await b.close();}})();'''
(D / 'shot.js').write_text(js)
subprocess.run(['node', str(D / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(D / 'cover.png'), '-vf', 'crop=1080:1440:0:240', str(D / 'grid_preview.png')], check=True)
print('ok')
