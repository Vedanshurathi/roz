#!/usr/bin/env python3
"""Reel 11 (Avir World game) master thumbnail / cover, 1080x1920. Layers: a real gameplay frame (Cyber City at golden hour), a tilted
"phone" showing the metro cab view, a shocked Avir cutout (WorldAvir rendered with --props '{"cut":true,"shock":true}'), headline at
the bottom (never over the face).
  python3 world_master_thumb.py <dir with fonts/, bg.jpg (portrait gameplay), cab.jpg (metro cab frame), avir.png>  → thumb_master.png + grid_preview.png"""
import sys, subprocess, os
from pathlib import Path
D = Path(sys.argv[1])
F = '''@font-face{font-family:IDB;src:url(fonts/InterDisplay-Black.otf)}@font-face{font-family:IXB;src:url(fonts/Inter-ExtraBold.otf)}
@font-face{font-family:ISB;src:url(fonts/Inter-SemiBold.otf)}@font-face{font-family:JBM;src:url(fonts/JetBrainsMono-Medium.ttf)}
*{margin:0;padding:0;box-sizing:border-box}body{width:1080px;height:1920px;position:relative;overflow:hidden;background:#05070a;color:#fff;font-family:IDB}.a{position:absolute}'''
V = f'''<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body>
<img class="a" src="bg.jpg" style="left:0;top:0;width:1080px;height:1920px;object-fit:cover;filter:saturate(1.3) contrast(1.08) brightness(.92)">
<div class="a" style="inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,.1) 20%,rgba(0,0,0,0) 45%,rgba(0,0,0,.35) 70%,rgba(0,0,0,.92) 100%)"></div>
<div class="a" style="left:40px;top:250px;padding:10px 22px;border-radius:14px;background:#FF8A1A;color:#1a1206;font-size:40px;box-shadow:0 0 34px rgba(255,138,26,.7)">🎮 AVIR WORLD</div>
<div class="a" style="right:40px;top:256px;padding:8px 16px;border-radius:999px;background:rgba(0,0,0,.6);border:2px solid #fff;font-family:JBM;font-size:22px">AI CREATOR · REAL GAMEPLAY</div>
<!-- the metro cab on a tilted phone -->
<div class="a" style="left:610px;top:420px;width:420px;height:560px;border-radius:44px;overflow:hidden;border:10px solid #1c2129;box-shadow:0 0 0 3px #3a414c,0 40px 90px rgba(0,0,0,.75),0 0 80px rgba(176,107,255,.5);transform:rotate(6deg)">
 <img src="cab.jpg" style="width:100%;height:100%;object-fit:cover;object-position:50% 50%">
 <div style="position:absolute;left:16px;right:16px;bottom:16px;padding:10px;border-radius:18px;background:#34C759;color:#111;font-size:30px;text-align:center">🎯 Metro khud chalao!</div></div>
<img class="a" src="avir.png" style="left:-200px;top:420px;width:1000px;height:1778px;object-fit:cover;filter:drop-shadow(0 30px 50px rgba(0,0,0,.7)) saturate(1.08)">
<div class="a" style="left:0;width:1080px;top:1440px;text-align:center">
 <div style="font-size:96px;line-height:.95;letter-spacing:-3px;text-shadow:0 10px 0 #000,0 0 50px rgba(0,0,0,.9)">MAINE APNA</div>
 <div style="display:inline-block;margin-top:18px;font-size:104px;line-height:1;letter-spacing:-3px;white-space:nowrap;padding:8px 30px 18px;background:#FF3B30;border-radius:26px;transform:rotate(-3deg);
   box-shadow:0 0 80px rgba(255,59,48,.8),0 16px 0 #7a1510">GAME BANA DIYA 🤯</div>
</div>
</body></html>'''
(D / 'thumb.html').write_text(V)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1080,height:1920}}}});
await p.goto('file://{D}/thumb.html');await p.waitForTimeout(1000);await p.screenshot({{path:'{D}/thumb_master.png'}});await b.close();}})();'''
(D / 'shot.js').write_text(js)
subprocess.run(['node', str(D / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(D / 'thumb_master.png'), '-vf', 'crop=1080:1440:0:240', str(D / 'grid_preview.png')], check=True)
print('ok')
