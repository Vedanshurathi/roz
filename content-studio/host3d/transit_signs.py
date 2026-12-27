#!/usr/bin/env python3
"""Sign textures for Avir's metro + railway stations (transit3d.py), drawn as HTML in headless Chrome so Devanagari is
shaped correctly (Blender's own text objects break conjuncts and matras). Original designs: fictional station names
"अविर चौक / Avir Chowk" (metro) and "अविर नगर / AVIR NAGAR" (railway), no real operator logos.
  python3 transit_signs.py <tex_dir>      (needs content-studio/assets/fonts)"""
import os, subprocess, sys
from pathlib import Path

D = Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True)
FONTS = Path(__file__).resolve().parent.parent / 'assets' / 'fonts'
CSS = f'''@font-face{{font-family:DEV;src:url({FONTS}/NotoSansDevanagari.ttf);font-weight:100 900}}
@font-face{{font-family:IDB;src:url({FONTS}/InterDisplay-Black.otf)}}@font-face{{font-family:IXB;src:url({FONTS}/Inter-ExtraBold.otf)}}
@font-face{{font-family:JBM;src:url({FONTS}/JetBrainsMono-Medium.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{overflow:hidden}}.c{{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;height:100%}}'''
SIGNS = {   # name: (w, h, body html)
    'metro_name': (1024, 256, '<div class="c" style="background:#1d5bb5;color:#fff;border:10px solid #e8eef8">'
                   '<div style="font-family:DEV;font-weight:800;font-size:108px;line-height:1.05">अविर चौक</div>'
                   '<div style="font-family:IXB;font-size:56px;margin-top:-4px">Avir Chowk</div></div>'),
    'metro_wall': (1024, 512, '<div class="c" style="background:#ffffff"><div style="width:440px;height:440px;border-radius:50%;background:#1d5bb5;'
                   'display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff">'
                   '<div style="font-family:DEV;font-weight:800;font-size:88px;line-height:1.1">अविर</div><div style="font-family:DEV;font-weight:800;font-size:88px;line-height:1.1">चौक</div>'
                   '<div style="font-family:IXB;font-size:44px">Avir Chowk</div></div></div>'),
    'metro_next': (1024, 192, '<div class="c" style="background:#0a0a0a;color:#ff9a1a;font-family:JBM;border:8px solid #333">'
                   '<div style="font-family:DEV;font-weight:700;font-size:62px">अगली ट्रेन · 2 मिनट</div>'
                   '<div style="font-size:46px">NEXT TRAIN · 2 MIN</div></div>'),
    'metro_route': (512, 160, '<div class="c" style="background:#0a0a0a;color:#ff8a1a;font-family:JBM;font-size:96px;letter-spacing:6px">A1</div>'),
    'metro_door': (512, 512, '<div class="c" style="background:#ffffff;color:#1d5bb5;font-family:IDB;font-size:300px">A1</div>'),
    'rail_name': (1024, 320, '<div class="c" style="background:#ffd21a;color:#111;border:14px solid #111">'
                  '<div style="font-family:DEV;font-weight:800;font-size:130px;line-height:1.02">अविर नगर</div>'
                  '<div style="font-family:IDB;font-size:78px;letter-spacing:4px;margin-top:-6px">AVIR NAGAR</div></div>'),
    'rail_pf1': (512, 512, '<div class="c" style="background:#ffd21a;color:#111;border:14px solid #111;font-family:IDB">'
                 '<div style="font-family:DEV;font-weight:800;font-size:70px">प्लेटफार्म</div><div style="font-size:250px;line-height:.9">1</div></div>'),
    'rail_pf2': (512, 512, '<div class="c" style="background:#ffd21a;color:#111;border:14px solid #111;font-family:IDB">'
                 '<div style="font-family:DEV;font-weight:800;font-size:70px">प्लेटफार्म</div><div style="font-size:250px;line-height:.9">2</div></div>'),
    'rail_board': (1024, 256, '<div class="c" style="background:#050505;color:#ff3b30;font-family:JBM;border:8px solid #333;align-items:stretch;padding:0 30px">'
                   '<div style="display:flex;justify-content:space-between;font-size:62px"><span>10:42</span><span style="color:#ffd21a">AVIR FAST</span><span>PF 2</span></div>'
                   '<div style="display:flex;justify-content:space-between;font-size:58px;font-family:DEV;font-weight:700;color:#4be08a"><span>तेज़ लोकल</span><span>12 डिब्बे</span></div></div>'),
    'rail_dest': (512, 128, '<div class="c" style="background:#050505;color:#ff8a1a;font-family:JBM;font-size:64px">AVIR FAST</div>'),
    'rail_chai': (512, 192, '<div class="c" style="background:#c0392b;color:#fff;border:8px solid #fff">'
                  '<div style="font-family:DEV;font-weight:800;font-size:96px;line-height:1">चाय · समोसा</div></div>'),
    'rail_car_no': (512, 256, '<div class="c" style="background:#ffffff;color:#5b2a86;font-family:IDB;font-size:150px">5021 A</div>'),
}
HEAD = '<!doctype html><html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body>'
js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"]
for name, (w, h, body) in SIGNS.items():
    p = D / f'{name}.html'; p.write_text(HEAD + f'<div style="width:{w}px;height:{h}px">{body}</div></body></html>')
    js.append(f"{{const p=await b.newPage({{viewport:{{width:{w},height:{h}}}}});await p.goto('file://{p}');await p.waitForTimeout(400);"
              f"await p.screenshot({{path:'{D / (name + '.png')}'}});await p.close();}}")
js.append('await b.close();})();')
(D / 'signs.js').write_text('\n'.join(js))
subprocess.run(['node', str(D / 'signs.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
for name in SIGNS: (D / f'{name}.html').unlink()
print('signs ok', len(SIGNS))
