#!/usr/bin/env python3
"""Builds avi-ascii.svg from assets/source-photo.jpg (dark ink on cream).

pip install rembg onnxruntime pillow numpy
Usage: python scripts/make_ascii_svg.py [photo] [out.svg]
"""
import sys
from xml.sax.saxutils import escape

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from rembg import new_session, remove

COLS, W, H = 160, 500, 558
CROP = (100, 18, 596, 580)  # left, top, right, bottom in photo pixels
GAMMA = 1.2                # higher = lighter mid-tones
DETAIL = 2.2               # extra ink for eyes, lips and other fine features
RAMP = " .':-~=+*coahkbdMW#@"  # smooth areas, light to dark
BG, BORDER = "#F8F3E9", "#E8D8BF"
INKS = ["#7A6A55", "#453E32", "#17140F"]  # light, mid, dark tones
CHARS = " .'`,:;-_~\"^!|/\\()[]{}<>+=*?irlt1jvxczsnuoeaY7LJTIfkhdbpqwmXZUCO0QSGDKPAVHNRBMW8%&$#@"
FONTS = ["DejaVuSansMono-Bold.ttf", "consolab.ttf", "Menlo.ttc", "Courier New Bold.ttf"]
CW = (W - 20) / COLS
CH = CW / 0.6
ROWS = int((H - 14) / CH)
PW, PH = 6, 10             # pixels per cell for shape matching


def glyph_bank():
    for name in FONTS:
        try:
            font = ImageFont.truetype(name, 20)
            break
        except OSError:
            continue
    else:
        sys.exit("No monospace font found; add one to FONTS.")
    bank = []
    for ch in CHARS:
        im = Image.new("L", (12, 20))
        ImageDraw.Draw(im).text((0, 0), ch, font=font, fill=255)
        bank.append(np.asarray(im.resize((PW, PH), Image.BOX), float).ravel() / 255)
    return np.array(bank)


def darkness_map(photo):
    img = Image.open(photo).convert("RGB")
    mask = remove(img, session=new_session("u2net_human_seg"), only_mask=True)
    size = (COLS * PW, ROWS * PH)
    gray = img.crop(CROP).convert("L").resize(size, Image.LANCZOS)
    gray = gray.filter(ImageFilter.UnsharpMask(radius=14, percent=70))   # local contrast
    gray = gray.filter(ImageFilter.UnsharpMask(radius=3, percent=140))   # crisp features
    alpha = np.asarray(mask.crop(CROP).resize(size), float) / 255
    a = np.asarray(gray, float) / 255
    lo, hi = np.percentile(a[alpha > 0.5], (3, 96))
    light = np.clip((a - lo) / (hi - lo), 0, 1)
    soft = Image.fromarray((light * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(11))
    fine = np.clip(np.asarray(soft, float) / 255 - light, 0, 1)
    return np.clip((1 - light) ** GAMMA + DETAIL * fine, 0, 1) * alpha


def match(dark, bank):
    """Pick, per cell, the glyph whose tone AND shape best fit the photo."""
    cells = dark.reshape(ROWS, PH, COLS, PW).swapaxes(1, 2).reshape(ROWS * COLS, PH * PW)
    gm, cm = bank.mean(1), cells.mean(1)
    g = bank - gm[:, None]
    c = (cells - cm[:, None]) * gm.max()
    cost = ((c ** 2).sum(1)[:, None] + (g ** 2).sum(1)[None] - 2 * c @ g.T
            + 3 * PH * PW * (cm[:, None] * gm.max() - gm[None]) ** 2)
    best = cost.argmin(1)
    # smooth cells use the plain ramp; only real edges use shape matching
    flat = cells.std(1) < 0.17
    ramp_ids = np.array([CHARS.index(ch) for ch in RAMP])
    order = ramp_ids[np.argsort(gm[ramp_ids])]
    best[flat] = order[np.rint(cm[flat] * (len(order) - 1)).astype(int)]
    return best.reshape(ROWS, COLS), cm.reshape(ROWS, COLS)


def build_svg(idx, tone):
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">',
           f'<rect x="1" y="1" width="{W-2}" height="{H-2}" rx="14" fill="{BG}" stroke="{BORDER}" stroke-width="2"/>',
           f'<g font-family="\'DejaVu Sans Mono\',Menlo,Consolas,monospace" font-size="{CW/0.6:.2f}" font-weight="700">']
    for r in range(ROWS):
        line = "".join(CHARS[i] for i in idx[r]).rstrip()
        if not line:
            continue
        level = np.digitize(tone[r], [0.34, 0.66])
        spans, start = "", 0
        for c in range(1, len(line) + 1):
            if c == len(line) or level[c] != level[start]:
                bold = f' stroke="{INKS[2]}" stroke-width="0.45"' if level[start] == 2 else ""
                spans += f'<tspan fill="{INKS[level[start]]}"{bold}>{escape(line[start:c])}</tspan>'
                start = c
        y, width, t = 12 + (r + 1) * CH, len(line) * CW, r * 0.03
        out.append(
            f'<clipPath id="r{r}"><rect x="10" y="{y-CH:.2f}" width="0" height="{CH+1.5:.2f}">'
            f'<animate attributeName="width" to="{width:.1f}" begin="{t:.2f}s" dur="0.5s" fill="freeze"/></rect></clipPath>'
            f'<text clip-path="url(#r{r})" x="10" y="{y:.2f}" textLength="{width:.1f}" '
            f'lengthAdjust="spacingAndGlyphs" xml:space="preserve">{spans}</text>'
            f'<rect x="10" y="{y-CH:.2f}" width="{CW*2:.1f}" height="{CH:.2f}" fill="{INKS[1]}" opacity="0">'
            f'<set attributeName="opacity" to="0.8" begin="{t:.2f}s" dur="0.5s"/>'
            f'<animate attributeName="x" from="10" to="{10+width:.1f}" begin="{t:.2f}s" dur="0.5s" fill="freeze"/></rect>')
    out.append("</g></svg>\n")
    return "\n".join(out)


if __name__ == "__main__":
    photo = sys.argv[1] if len(sys.argv) > 1 else "assets/source-photo.jpg"
    target = sys.argv[2] if len(sys.argv) > 2 else "avi-ascii.svg"
    idx, tone = match(darkness_map(photo), glyph_bank())
    with open(target, "w", encoding="utf-8") as f:
        f.write(build_svg(idx, tone))
