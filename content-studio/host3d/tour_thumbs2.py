#!/usr/bin/env python3
"""House-tour thumbnail set v2: three 1280x720 options for YouTube A/B tests, built from 1080p Blender plates.
  python3 tour_thumbs2.py <plates_dir> <fonts_dir> <out_dir>
plates_dir needs: h_living.png (Avir + remote + his reel on the TV), h_shock_cut.png (RGBA cutout, surprised face),
h_villa.png (front of the villa at dusk), h_night.png (aerial villa at night), h_remote_cut.png (RGBA cutout, remote).
Every option carries an on-image AI disclosure badge."""
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageChops

P, FONTS, OUT = (Path(x) for x in sys.argv[1:4]); OUT.mkdir(parents=True, exist_ok=True)
W, H = 1280, 720
BLACK = f'{FONTS}/InterDisplay-Black.otf'; XB = f'{FONTS}/Inter-ExtraBold.otf'
EMOJI = '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
YEL, WHITE, BLUE, RED = (255, 214, 10), (255, 255, 255), (37, 99, 235), (220, 38, 38)


def F(path, size): return ImageFont.truetype(path, size)


def plate(name, crop=None):
    im = Image.open(P / name).convert('RGB')
    if crop: im = im.crop(crop)
    im = im.resize((W, H), Image.LANCZOS)
    im = ImageEnhance.Color(im).enhance(1.3); im = ImageEnhance.Contrast(im).enhance(1.15)
    return im


def cutout(name, height, mirror=False):
    """Avir cut out of a holdout render: clean the alpha, add a thick white sticker outline and a soft glow."""
    im = Image.open(P / name).convert('RGBA')
    a = im.getchannel('A').point(lambda v: 255 if v > 200 else 0)          # drop faint glass/holdout residue
    im.putalpha(a); im = im.crop(a.getbbox())
    if mirror: im = im.transpose(Image.FLIP_LEFT_RIGHT)
    im = im.resize((int(im.width * height / im.height), height), Image.LANCZOS)
    im = Image.merge('RGBA', (*ImageEnhance.Contrast(ImageEnhance.Color(im.convert('RGB')).enhance(1.2)).enhance(1.1).split(), im.getchannel('A')))
    pad = 40; big = Image.new('RGBA', (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0)); big.paste(im, (pad, pad), im)
    a = big.getchannel('A'); ring = a.filter(ImageFilter.MaxFilter(17))
    glow = Image.new('RGBA', big.size, (255, 255, 255, 0)); glow.putalpha(ring.filter(ImageFilter.GaussianBlur(14)).point(lambda v: int(v * 0.8)))
    stroke = Image.new('RGBA', big.size, WHITE + (0,)); stroke.putalpha(ring)
    out = Image.new('RGBA', big.size, (0, 0, 0, 0)); out.alpha_composite(glow); out.alpha_composite(stroke); out.alpha_composite(big)
    return out


def text(d, xy, s, size, fill, stroke=9, anchor='la', font=BLACK, sc=(0, 0, 0)):
    d.text(xy, s, font=F(font, size), fill=fill, stroke_width=stroke, stroke_fill=sc, anchor=anchor)


def emoji(im, ch, xy, size):
    e = Image.new('RGBA', (160, 160), (0, 0, 0, 0)); ImageDraw.Draw(e).text((0, 0), ch, font=F(EMOJI, 109), embedded_color=True)
    e = e.crop(e.getbbox()).resize((size, size), Image.LANCZOS); im.paste(e, xy, e)


def shade(im, box_fn, maxa):
    """Darken with a gradient mask: box_fn(x, y) -> 0..1."""
    m = Image.new('L', (W // 8, H // 8))
    m.putdata([int(maxa * box_fn(x * 8 / W, y * 8 / H)) for y in range(H // 8) for x in range(W // 8)])
    m = m.resize((W, H), Image.BILINEAR)
    return Image.composite(Image.new('RGB', (W, H), (0, 0, 0)), im, m)


def badge(d, label='AI CREATOR · VIRTUAL HOME'):
    f = F(XB, 22); w = d.textlength(label, font=f)
    d.rounded_rectangle((W - w - 52, H - 56, W - 20, H - 18), radius=12, fill=(0, 0, 0))
    d.text((W - 36 - w, H - 37), label, font=f, fill=(125, 211, 252), anchor='lm')


def pill(d, xy, label, fill, size=30, fg=WHITE):
    f = F(XB, size); w = d.textlength(label, font=f); x, y = xy
    d.rounded_rectangle((x, y, x + w + 36, y + size + 22), radius=(size + 22) // 2, fill=fill)
    d.text((x + 18, y + (size + 22) // 2), label, font=f, fill=fg, anchor='lm')


def arrow(im, pts, color=YEL, width=16):
    """Hand-drawn style curved arrow through pts (list of (x,y)), head at the last point."""
    import math
    d = ImageDraw.Draw(im)
    for w_, c in ((width + 10, (0, 0, 0)), (width, color)):
        d.line(pts, fill=c, width=w_, joint='curve')
        (x1, y1), (x2, y2) = pts[-2], pts[-1]; ang = math.atan2(y2 - y1, x2 - x1); L = 46 + (w_ - width)
        for s in (-1, 1):
            a2 = ang + math.pi - s * 0.55
            d.line([(x2, y2), (x2 + L * math.cos(a2), y2 + L * math.sin(a2))], fill=c, width=w_)


def curve(p0, p1, p2, n=24):
    return [((1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t * t * p2[0], (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t * t * p2[1]) for t in (i / n for i in range(n + 1))]


# ---------------------------------------------------------------- A: "EK CLICK = POORA GHAR ON!" (remote -> his reel on TV)
im = plate('h_living.png', (0, 60, 1920, 1140) if False else None)
im = shade(im, lambda x, y: max(0, (y - 0.55) / 0.45) ** 1.3 * max(0, 1 - x * 1.15), 235)
glow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); gd = ImageDraw.Draw(glow)
tv = (325, 55, 900, 425)
gd.rounded_rectangle(tv, radius=14, outline=(255, 214, 10, 255), width=22); glow = glow.filter(ImageFilter.GaussianBlur(14)); im.paste(glow, (0, 0), glow)
d = ImageDraw.Draw(im); d.rounded_rectangle(tv, radius=14, outline=YEL, width=7)
arrow(im, curve((1000, 470), (960, 330), (915, 300)))
d = ImageDraw.Draw(im)
text(d, (36, 450), 'EK CLICK =', 92, WHITE)
text(d, (36, 548), 'POORA GHAR ON!', 98, YEL, stroke=10)
pill(d, (40, 30), "AVIR'S HOUSE TOUR", RED, 26)
badge(d)
im.save(OUT / 'thumb_A_ek_click.jpg', quality=92)

# ---------------------------------------------------------------- B: "YE GHAR REAL NAHI HAI!" (villa + shocked Avir)
im = plate('h_villa.png')
im = shade(im, lambda x, y: max(0, 1 - x * 1.5) ** 1.2, 200)
im = shade(im, lambda x, y: max(0, (y - 0.7) / 0.3), 150)
av = cutout('h_shock_cut.png', 700)
im.paste(av, (W - av.width + 150, H - av.height + 60), av)
d = ImageDraw.Draw(im)
text(d, (40, 150), 'YE GHAR', 118, WHITE)
text(d, (40, 275), 'REAL NAHI', 118, YEL, stroke=11)
text(d, (40, 400), 'HAI!', 118, YEL, stroke=11)
emoji(im, '😱', (300, 400), 120)
d = ImageDraw.Draw(im)
pill(d, (40, 40), 'HOUSE TOUR', RED, 30)
badge(d)
im.save(OUT / 'thumb_B_real_nahi.jpg', quality=92)

# ---------------------------------------------------------------- C: "GOOD NIGHT MODE" (aerial villa at night + Avir with remote)
im = plate('h_night.png')
im = ImageEnhance.Brightness(im).enhance(1.15)
im = shade(im, lambda x, y: max(0, 1 - y * 2.6), 210)
av = cutout('h_remote_cut.png', 640)
im.paste(av, (W - av.width + 110, H - av.height + 50), av)
d = ImageDraw.Draw(im)
text(d, (40, 26), 'EK BUTTON =', 84, WHITE)
text(d, (40, 112), 'GOOD NIGHT MODE', 96, (147, 197, 253), stroke=10)
emoji(im, '🌙', (40 + int(d.textlength('EK BUTTON =', font=F(BLACK, 84))) + 22, 24), 92)
d = ImageDraw.Draw(im)
pill(d, (40, H - 74), 'SMART HOME TOUR', BLUE, 28)
badge(d)
im.save(OUT / 'thumb_C_good_night.jpg', quality=92)
print('ok', OUT)
