#!/usr/bin/env python3
"""Sign textures for Avir World Phase 2 (district.py / game_world.py): company logos for the Cyber City offices,
market shop boards, the Cyber City metro + railway boards. Drawn in headless Chrome so Devanagari is shaped correctly.
Companies are fictional (RozBazaar and Unfiltered Studios are the owner's own brands); no real logos.
  python3 game_signs.py <tex_dir>"""
import os, subprocess, sys
from pathlib import Path

D = Path(sys.argv[1]); D.mkdir(parents=True, exist_ok=True)
FONTS = Path(__file__).resolve().parent.parent / 'assets' / 'fonts'
CSS = f'''@font-face{{font-family:DEV;src:url({FONTS}/NotoSansDevanagari.ttf);font-weight:100 900}}
@font-face{{font-family:IDB;src:url({FONTS}/InterDisplay-Black.otf)}}@font-face{{font-family:IXB;src:url({FONTS}/Inter-ExtraBold.otf)}}
@font-face{{font-family:ISB;src:url({FONTS}/Inter-SemiBold.otf)}}@font-face{{font-family:SER;src:url({FONTS}/InstrumentSerif-Italic.ttf)}}
*{{margin:0;padding:0;box-sizing:border-box}}body{{overflow:hidden}}.c{{display:flex;flex-direction:column;align-items:center;justify-content:center;width:100%;height:100%}}'''
def logo(bg, fg, mark, name, sub, font='IDB', size=150):
    return (1024, 384, f'<div class="c" style="background:{bg};color:{fg};flex-direction:row;gap:34px">'
            f'<div style="width:220px;height:220px;border-radius:44px;background:{fg};color:{bg};display:flex;align-items:center;justify-content:center;font-family:IDB;font-size:130px">{mark}</div>'
            f'<div><div style="font-family:{font};font-size:{size}px;line-height:.95">{name}</div><div style="font-family:ISB;font-size:46px;opacity:.8;margin-top:10px">{sub}</div></div></div>')
def shop(bg, fg, hi, en):
    return (1024, 256, f'<div class="c" style="background:{bg};color:{fg};border:12px solid {fg}">'
            f'<div style="font-family:DEV;font-weight:800;font-size:104px;line-height:1.02">{hi}</div><div style="font-family:IXB;font-size:48px">{en}</div></div>')
SIGNS = {
    'co_roz': logo('#ff7a00', '#ffffff', 'R', 'RozBazaar', 'HQ · Cyber City', size=118),
    'co_unf': logo('#111111', '#ff3b30', 'U', 'Unfiltered', 'Studios · Avir’s creator studio', size=140),
    'co_nova': logo('#0b2a5b', '#f2c14e', 'N', 'Nova Bank', 'Banking · Loans · UPI'),
    'co_bai': logo('#0f6e6e', '#ffffff', 'B', 'Bharat AI', 'Labs · Research', size=140),
    'co_sky': logo('#1d5bb5', '#ffffff', 'S', 'Skyline', 'Infotech · Software'),
    'co_ganga': logo('#14532d', '#ffffff', 'G', 'Ganga', 'Motors · EV Showroom'),
    'shop_kirana': shop('#ffcc00', '#7a1b00', 'किराना स्टोर', 'KIRANA STORE'),
    'shop_mithai': shop('#e11d48', '#ffffff', 'मिठाई घर', 'MITHAI GHAR · SWEETS'),
    'shop_mobile': shop('#0ea5e9', '#ffffff', 'मोबाइल रिपेयर', 'MOBILE REPAIR'),
    'shop_dawai': shop('#16a34a', '#ffffff', 'दवाई दुकान', 'MEDICAL STORE'),
    'shop_chai': shop('#7c2d12', '#fde68a', 'चाय टपरी', 'CHAI TAPRI'),
    'shop_paan': shop('#065f46', '#ffffff', 'पान कॉर्नर', 'PAAN CORNER'),
    'shop_saree': shop('#9d174d', '#fde68a', 'साड़ी हाउस', 'SAREE HOUSE'),
    'shop_books': shop('#1e3a8a', '#ffffff', 'बुक स्टॉल', 'BOOK STALL'),
    'metro_name_cc': (1024, 256, '<div class="c" style="background:#1d5bb5;color:#fff;border:10px solid #e8eef8">'
                      '<div style="font-family:DEV;font-weight:800;font-size:108px;line-height:1.05">साइबर सिटी</div>'
                      '<div style="font-family:IXB;font-size:56px;margin-top:-4px">Cyber City</div></div>'),
    'metro_wall_cc': (1024, 512, '<div class="c" style="background:#ffffff"><div style="width:440px;height:440px;border-radius:50%;background:#1d5bb5;'
                      'display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff">'
                      '<div style="font-family:DEV;font-weight:800;font-size:78px;line-height:1.1">साइबर</div><div style="font-family:DEV;font-weight:800;font-size:78px;line-height:1.1">सिटी</div>'
                      '<div style="font-family:IXB;font-size:44px">Cyber City</div></div></div>'),
    'rail_name_cc': (1024, 320, '<div class="c" style="background:#ffd21a;color:#111;border:14px solid #111">'
                     '<div style="font-family:DEV;font-weight:800;font-size:124px;line-height:1.02">साइबर सिटी</div>'
                     '<div style="font-family:IDB;font-size:74px;letter-spacing:4px;margin-top:-6px">CYBER CITY</div></div>'),
    'district_gate': (1024, 256, '<div class="c" style="background:#0f172a;color:#fff;border:10px solid #ffb347">'
                      '<div style="font-family:IDB;font-size:92px;letter-spacing:2px">CYBER CITY</div><div style="font-family:DEV;font-weight:700;font-size:52px;color:#ffb347">साइबर सिटी · बिज़नेस पार्क</div></div>'),
    'bus_dest': (512, 128, '<div class="c" style="background:#050505;color:#ff9a1a;font-family:IDB;font-size:56px">CYBER CITY</div>'),
}
HEAD = '<!doctype html><html><head><meta charset="utf-8"><style>' + CSS + '</style></head><body>'
js = ["const {chromium}=require('playwright');(async()=>{const b=await chromium.launch();"]
for name, (w, h, body) in SIGNS.items():
    p = D / f'{name}.html'; p.write_text(HEAD + f'<div style="width:{w}px;height:{h}px">{body}</div></body></html>')
    js.append(f"{{const p=await b.newPage({{viewport:{{width:{w},height:{h}}}}});await p.goto('file://{p}');await p.waitForTimeout(300);"
              f"await p.screenshot({{path:'{D / (name + '.png')}'}});await p.close();}}")
js.append('await b.close();})();')
(D / 'gsigns.js').write_text('\n'.join(js))
subprocess.run(['node', str(D / 'gsigns.js')], check=True, env={**os.environ, 'NODE_PATH': subprocess.check_output(['npm', 'root', '-g'], text=True).strip()})
for name in SIGNS: (D / f'{name}.html').unlink()
print('game signs ok', len(SIGNS))
