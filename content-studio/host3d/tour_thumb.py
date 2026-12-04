#!/usr/bin/env python3
"""House-tour YouTube thumbnail (1280x720) from a 1080p render of the living-room click (Avir + TV playing his reel).
  python3 tour_thumb.py <plate.png> <fonts_dir> <out.jpg>"""
import sys
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

plate, fonts, out = sys.argv[1:4]
im = Image.open(plate).convert('RGB')
im = im.crop((560, 200, 1700, 841)).resize((1280, 720), Image.LANCZOS)          # TV left-centre, Avir right
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.12); im = ImageEnhance.Brightness(im).enhance(1.08)
# darken the top band for the headline
shade = Image.new('L', im.size, 0); sd = ImageDraw.Draw(shade)
for y in range(260): sd.line([(0, y), (1280, y)], fill=int(170 * (1 - y / 260) ** 1.4))
im = Image.composite(Image.new('RGB', im.size, (0, 0, 0)), im, shade)
d = ImageDraw.Draw(im)
F = lambda n, s: ImageFont.truetype(f'{fonts}/{n}', s)
def text(xy, s, font, fill, stroke=8, anchor='la'):
    d.text(xy, s, font=font, fill=fill, stroke_width=stroke, stroke_fill=(0, 0, 0), anchor=anchor)
text((640, 28), 'EK CLICK =', F('InterDisplay-Black.otf', 88), (255, 255, 255), anchor='ma')
text((640, 118), 'POORA GHAR ON!', F('InterDisplay-Black.otf', 112), (255, 214, 10), stroke=10, anchor='ma')
# glowing ring on the TV (his own reel is playing on it)
glow = Image.new('RGBA', im.size, (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
gd.rounded_rectangle((300, 258, 676, 574), radius=18, outline=(59, 130, 246, 255), width=14)
glow = glow.filter(ImageFilter.GaussianBlur(10)); im.paste(glow, (0, 0), glow)
d.rounded_rectangle((300, 258, 676, 574), radius=18, outline=(255, 255, 255), width=5)
# "TV pe main hi hoon" tag + arrow
d.rounded_rectangle((40, 590, 520, 660), radius=20, fill=(37, 99, 235))
text((280, 625), 'TV PE MAIN HI HOON!', F('InterDisplay-Black.otf', 44), (255, 255, 255), stroke=0, anchor='mm')
d.line([(250, 590), (330, 585)], fill=(255, 255, 255), width=0)
# AI badge (disclosure) + series tag
d.rounded_rectangle((1060, 640, 1250, 696), radius=16, fill=(0, 0, 0))
text((1155, 668), 'AI HOME', F('Inter-ExtraBold.otf', 32), (125, 211, 252), stroke=0, anchor='mm')
d.rounded_rectangle((30, 668, 260, 708), radius=12, fill=(220, 38, 38))
text((145, 688), 'HOUSE TOUR', F('Inter-ExtraBold.otf', 26), (255, 255, 255), stroke=0, anchor='mm')
im.save(out, quality=92); print('ok', out)
