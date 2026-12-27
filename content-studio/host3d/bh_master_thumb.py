#!/usr/bin/env python3
"""Long video 1 (black hole) master thumbnail, 1280x720 (YouTube 16:9). Layers: a frame of the 3D black hole with the falling
astronaut (bh3d.py), a shocked Avir cutout (BhAvir rendered with --props '{"cut":true,"shock":true}') and a short headline.
  python3 bh_master_thumb.py <dir with fonts/, bh.png (3D frame), avir.png (1920x1080 cutout)>  → thumb_master.png + small_preview.png"""
import sys, subprocess, os
from pathlib import Path
D = Path(sys.argv[1])
F = '''@font-face{font-family:IDB;src:url(fonts/InterDisplay-Black.otf)}@font-face{font-family:ISB;src:url(fonts/Inter-SemiBold.otf)}
*{margin:0;padding:0;box-sizing:border-box}body{width:1280px;height:720px;position:relative;overflow:hidden;background:#000;color:#fff;font-family:IDB}.a{position:absolute}'''
V = f'''<!doctype html><html><head><meta charset="utf-8"><style>{F}</style></head><body>
<img class="a" src="bh.png" style="left:230px;top:-30px;width:1280px;height:720px;object-fit:cover;filter:saturate(1.3) contrast(1.15)">
<div class="a" style="inset:0;background:linear-gradient(90deg,rgba(0,0,0,.92) 0%,rgba(0,0,0,.65) 30%,rgba(0,0,0,0) 55%),radial-gradient(ellipse 600px 400px at 70% 50%,rgba(0,0,0,0) 50%,rgba(0,0,0,.5) 100%)"></div>
<img class="a" src="avir.png" style="left:-360px;top:70px;width:1200px;height:675px;object-fit:cover;object-position:50% 30%;filter:drop-shadow(0 20px 40px rgba(0,0,0,.8)) saturate(1.05)">
<div class="a" style="left:40px;top:40px;width:620px">
 <div style="display:inline-block;padding:8px 18px;border-radius:12px;background:#FF6A1A;color:#140a04;font-size:30px;transform:rotate(-2deg);box-shadow:0 0 40px rgba(255,106,26,.7)">⚫ BLACK HOLE</div>
</div>
<div class="a" style="right:36px;top:438px;width:900px;text-align:right">
 <div style="font-size:84px;line-height:.95;letter-spacing:-2px;text-shadow:0 8px 0 #000,0 0 40px rgba(0,0,0,.9)">ANDAR GIRE TOH? 😱</div>
</div>
<div class="a" style="right:36px;bottom:56px;text-align:right">
 <div style="display:inline-block;padding:10px 24px 14px;border-radius:20px;background:#FFFFFF;color:#111;font-size:58px;letter-spacing:-1px;transform:rotate(-2deg);box-shadow:0 0 60px rgba(255,179,71,.7),0 12px 0 #7a4a10">HAMESHA KE LIYE JAME 🥶</div>
</div>
<div class="a" style="left:40px;bottom:30px;padding:6px 14px;border-radius:999px;background:rgba(0,0,0,.6);border:2px solid #fff;font-family:ISB;font-size:18px">AI CREATOR · 3D</div>
</body></html>'''
(D / 'thumb.html').write_text(V)
js = f'''const {{chromium}}=require('playwright');(async()=>{{const b=await chromium.launch();const p=await b.newPage({{viewport:{{width:1280,height:720}}}});
await p.goto('file://{D}/thumb.html');await p.waitForTimeout(1000);await p.screenshot({{path:'{D}/thumb_master.png'}});await b.close();}})();'''
(D / 'shot.js').write_text(js)
subprocess.run(['node', str(D / 'shot.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
subprocess.run(['ffmpeg', '-loglevel', 'error', '-y', '-i', str(D / 'thumb_master.png'), '-vf', 'scale=320:180', str(D / 'small_preview.png')], check=True)
print('ok')
