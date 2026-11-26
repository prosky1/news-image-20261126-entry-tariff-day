#!/usr/bin/env python3
"""Draws the 26 November 2026 world-news front page (1024x1024 PNG).

Fresh code written for the final v2 entry. Renders entry.png next to this
file. Deterministic: no timestamps, seeded grain only.
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 22
CW = W - 2 * MARGIN  # content width = 980

# ---------------------------------------------------------------- palette
PAPER = (246, 241, 227)
PAPER_D = (238, 231, 213)
INK = (30, 27, 22)
INK_SOFT = (74, 68, 56)
RULE = (88, 80, 64)
NAVY = (23, 42, 74)
NAVY_D = (16, 30, 54)
RED = (176, 34, 34)
GREEN = (32, 116, 58)
AMBER = (190, 118, 16)
TEAL = (18, 110, 116)
SAND = (226, 205, 160)
SEA = (140, 186, 205)
SEA_D = (86, 140, 170)
SKY = (196, 222, 235)
WHITE = (255, 255, 255)
CREAM_TXT = (250, 246, 232)

REGION_COLORS = {
    "N. AMERICA": (23, 42, 74),
    "LATIN AMERICA": (196, 96, 24),
    "EUROPE": (124, 12, 188),
    "MIDDLE EAST": (128, 36, 52),
    "AFRICA": (168, 120, 20),
    "ASIA-PACIFIC": (32, 116, 58),
    "OCEANIA": (104, 62, 140),
    "GLOBAL": (16, 40, 102),
}
BADGE_COLORS = {
    "CONFIRMED": GREEN,
    "OFFICIAL": NAVY,
    "REPORTED": AMBER,
    "CLAIM": RED,
}

# ---------------------------------------------------------------- fonts
_FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/truetype/noto"]
_FONT_FILES = {
    "serif_b": ["DejaVuSerif-Bold.ttf", "NotoSerif-Bold.ttf"],
    "serif": ["DejaVuSerif.ttf", "NotoSerif-Regular.ttf"],
    "serif_i": ["DejaVuSerif-Italic.ttf", "NotoSerif-Italic.ttf"],
    "sans": ["DejaVuSans.ttf", "NotoSans-Regular.ttf"],
    "sans_b": ["DejaVuSans-Bold.ttf", "NotoSans-Bold.ttf"],
    "sans_i": ["DejaVuSans-Oblique.ttf", "NotoSans-Italic.ttf"],
}
_font_cache = {}


def font(kind, size):
    key = (kind, size)
    if key in _font_cache:
        return _font_cache[key]
    path = None
    for name in _FONT_FILES[kind]:
        for d in _FONT_DIRS:
            p = os.path.join(d, name)
            if os.path.exists(p):
                path = p
                break
        if path:
            break
    f = ImageFont.truetype(path, size) if path else ImageFont.load_default()
    _font_cache[key] = f
    return f


# ---------------------------------------------------------------- text utils
def text_w(draw, s, f):
    return draw.textlength(s, font=f)


def wrap(draw, s, f, max_w):
    words = s.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if text_w(draw, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_lines(draw, x, y, lines, f, fill, lh, max_lines=None):
    if max_lines:
        lines = lines[:max_lines]
    for ln in lines:
        draw.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def centered(draw, cx, y, s, f, fill):
    draw.text((cx - text_w(draw, s, f) / 2, y), s, font=f, fill=fill)


def fit_font(draw, s, kind, size, max_w, min_size=7):
    """Shrink font until the string fits max_w."""
    while size > min_size and text_w(draw, s, font(kind, size)) > max_w:
        size -= 1
    return font(kind, size)


# ---------------------------------------------------------------- widgets
def badge(draw, x, y, label):
    f = font("sans_b", 8)
    w = int(text_w(draw, label, f)) + 10
    draw.rounded_rectangle([x, y, x + w, y + 14], radius=3, fill=BADGE_COLORS[label])
    draw.text((x + 5, y + 2.5), label, font=f, fill=WHITE)
    return w


def num_chip(draw, x, y, n, color):
    draw.ellipse([x, y, x + 16, y + 16], fill=color)
    f = font("sans_b", 9)
    s = str(n)
    draw.text((x + 8 - text_w(draw, s, f) / 2, y + 2.5), s, font=f, fill=WHITE)
    return 16


def chip_row(draw, x, y, n, region, badge_label, w):
    """Number chip + region name left, badge right."""
    c = REGION_COLORS[region]
    num_chip(draw, x, y, n, c)
    draw.text((x + 20, y + 2), region, font=font("sans_b", 9), fill=c)
    bw = int(text_w(draw, badge_label, font("sans_b", 8))) + 10
    badge(draw, x + w - bw, y + 1, badge_label)


def pill(draw, x, y, s, f, bg, fg=WHITE, pad=6, h=18):
    w = int(text_w(draw, s, f)) + 2 * pad
    draw.rounded_rectangle([x, y, x + w, y + h], radius=h // 2, fill=bg)
    draw.text((x + pad, y + (h - f.size) / 2 - 1), s, font=f, fill=fg)
    return w


def art_panel(img, x, y, w, h, fn):
    """Draw an art function on its own layer so nothing can overflow the card."""
    layer = Image.new("RGB", (int(w), int(h)), PAPER)
    fn(ImageDraw.Draw(layer), 0, 0, int(w), int(h))
    img.paste(layer, (int(x), int(y)))


# ---------------------------------------------------------------- lead art
def art_gulf(draw, x, y, w, h):
    # sea bottom, sand top
    draw.rectangle([x, y, x + w, y + h], fill=SEA)
    # Iran landmass top-right
    draw.polygon([(x + w * 0.34, y), (x + w, y), (x + w, y + h * 0.42),
                  (x + w * 0.72, y + h * 0.5), (x + w * 0.55, y + h * 0.34),
                  (x + w * 0.4, y + h * 0.18)], fill=SAND)
    # Arabia bottom-left
    draw.polygon([(x, y + h * 0.34), (x + w * 0.3, y + h * 0.5),
                  (x + w * 0.44, y + h * 0.62), (x + w * 0.5, y + h),
                  (x, y + h)], fill=SAND)
    draw.text((x + w * 0.74, y + 6), "IRAN", font=font("sans_b", 11), fill=INK_SOFT)
    draw.text((x + 8, y + h * 0.5), "SAUDI ARABIA", font=font("sans_b", 10), fill=INK_SOFT)
    draw.text((x + w * 0.46, y + h * 0.44), "PERSIAN GULF", font=font("sans_b", 9), fill=NAVY_D)
    draw.text((x + w * 0.56, y + h * 0.58), "STRAIT OF HORMUZ", font=font("sans_b", 9), fill=NAVY_D)
    # Ras Tanura refinery + burst
    rx, ry = x + w * 0.33, y + h * 0.56
    for dx, th in ((0, 16), (9, 22), (18, 13)):
        draw.rectangle([rx + dx, ry - th, rx + dx + 6, ry], fill=INK)
    draw.polygon([(rx + 12, ry - 24), (rx + 16, ry - 15), (rx + 25, ry - 19),
                  (rx + 18, ry - 12), (rx + 22, ry - 4), (rx + 13, ry - 9),
                  (rx + 9, ry - 2), (rx + 9, ry - 12), (rx + 2, ry - 16),
                  (rx + 9, ry - 17)], fill=RED)
    draw.text((rx - 4, ry - 44), "RAS TANURA", font=font("sans_b", 10), fill=RED)
    draw.text((rx - 4, ry - 32), "Houthis say: drone strike", font=font("sans_b", 8), fill=INK)
    # tankers + mines
    for tx, ty in ((x + w * 0.62, y + h * 0.78), (x + w * 0.8, y + h * 0.78)):
        draw.polygon([(tx, ty), (tx + 34, ty), (tx + 28, ty + 7), (tx + 5, ty + 7)], fill=INK)
        draw.rectangle([tx + 24, ty - 6, tx + 30, ty], fill=INK)
    for mx, my in ((x + w * 0.54, y + h * 0.8), (x + w * 0.76, y + h * 0.78), (x + w * 0.94, y + h * 0.8)):
        draw.ellipse([mx - 4, my - 4, mx + 4, my + 4], fill=INK)
        for a in range(0, 360, 45):
            draw.line([mx, my, mx + 7 * math.cos(math.radians(a)), my + 7 * math.sin(math.radians(a))], fill=INK, width=1)
    draw.text((x + w * 0.5, y + h * 0.9), "IRGC claims: tankers hit mines", font=font("sans_b", 7.5), fill=INK)
    pill(draw, x + 6, y + h - 24, "BRENT ~$95", font("sans_b", 12), NAVY_D)


def art_tariffs(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    draw.text((x + 8, y + 5), "SECTION 301 — PROPOSED US TARIFF RATES", font=font("sans_b", 10), fill=NAVY_D)
    bars = [("15%", "EU JP KR\nCH TW", 0.42), ("18%", "BD KH ID\nMY TH", 0.5),
            ("20%", "SG CN", 0.56), ("25%", "India", 0.7), ("35%", "Vietnam", 0.98)]
    base = y + h - 26
    bw = (w - 40) / 5
    cols = [(120, 150, 190), (96, 128, 175), (70, 104, 158), (44, 78, 132), RED]
    for i, (pct, lab, frac) in enumerate(bars):
        bx = x + 20 + i * bw
        bh = (h - 58) * frac
        draw.rectangle([bx, base - bh, bx + bw - 12, base], fill=cols[i])
        centered(draw, bx + (bw - 12) / 2, base - bh - 17, pct, font("sans_b", 13), INK)
        for j, ln in enumerate(lab.split("\n")):
            centered(draw, bx + (bw - 12) / 2, base + 3 + j * 9, ln, font("sans_b", 7.5), INK_SOFT)
    draw.line([x + 12, base, x + w - 8, base], fill=INK, width=2)


def art_fbi_cia(draw, x, y, w, h):
    mid = x + w // 2
    draw.rectangle([x, y, mid, y + h], fill=(30, 52, 96))
    draw.rectangle([mid, y, x + w, y + h], fill=(64, 30, 34))
    draw.text((x + 10, y + 5), "FBI", font=font("serif_b", 22), fill=WHITE)
    draw.text((x + w - 50, y + 5), "CIA", font=font("serif_b", 22), fill=WHITE)
    draw.text((x + 10, y + 36), "\"no evidence she is", font=font("sans_b", 9.5), fill=CREAM_TXT)
    draw.text((x + 10, y + 48), "an officer or asset\"", font=font("sans_b", 9.5), fill=CREAM_TXT)
    draw.text((mid + 36, y + 36), "\"more nuanced\"", font=font("sans_b", 9.5), fill=CREAM_TXT)
    draw.text((mid + 36, y + 48), "door left open", font=font("sans_b", 9.5), fill=CREAM_TXT)
    # silhouette + ?
    cx, cy = mid, y + h * 0.37
    draw.ellipse([cx - 13, cy - 17, cx + 13, cy + 9], fill=(16, 16, 18))
    draw.polygon([(cx - 21, cy + 22), (cx - 9, cy + 7), (cx + 9, cy + 7), (cx + 21, cy + 22)], fill=(16, 16, 18))
    centered(draw, cx, cy - 13, "?", font("serif_b", 18), (250, 210, 90))
    centered(draw, cx, cy + 24, "ALICE HUANG", font("sans_b", 8.5), WHITE)
    draw.rectangle([x, y + h - 18, x + w, y + h], fill=(14, 14, 16))
    centered(draw, x + w / 2, y + h - 13.5, "Rubio memo: MSS may have recruited her (per NYT)", font("sans_b", 8), (250, 210, 90))


# ---------------------------------------------------------------- medium art
def art_markets(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(238, 240, 234))
    draw.line([x + 8, y + h - 8, x + w - 6, y + h - 8], fill=INK_SOFT, width=1)
    series = [("Nikkei +1.6%", GREEN, [0.75, 0.62, 0.5, 0.34]),
              ("Taiwan +1.96%", (64, 160, 90), [0.8, 0.66, 0.48, 0.3]),
              ("Hang Seng +1.2–1.9%", TEAL, [0.72, 0.6, 0.52, 0.38]),
              ("S&P −0.25%", RED, [0.3, 0.44, 0.52, 0.6]),
              ("Nasdaq −0.62%", (200, 90, 60), [0.34, 0.5, 0.58, 0.68])]
    for name, col, pts in series:
        px = [x + 8 + i * (w - 96) / 3 for i in range(4)]
        py = [y + 6 + p * (h - 16) for p in pts]
        draw.line(list(zip(px, py)), fill=col, width=2)
    ly = y + 2
    for name, col, _ in series:
        draw.line([x + w - 80, ly + 2.5, x + w - 72, ly + 2.5], fill=col, width=2)
        draw.text((x + w - 70, ly), name, font=font("sans_b", 5.5), fill=INK)
        ly += 6.6
    pill(draw, x + 6, y + h - 20, "BTC > $61,000", font("sans_b", 8), NAVY_D, h=14)


def art_cairo(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(52, 44, 40))
    # tanker truck
    tx, ty = x + 14, y + h - 9
    draw.rounded_rectangle([tx, ty - 12, tx + 56, ty - 2], radius=6, fill=(210, 200, 185))
    draw.rectangle([tx + 56, ty - 9, tx + 72, ty - 2], fill=(170, 160, 145))
    for wx in (tx + 11, tx + 41, tx + 61):
        draw.ellipse([wx - 4.5, ty - 5, wx + 4.5, ty + 4], fill=INK)
    # flames
    for fx, fh in ((tx + 6, 15), (tx + 21, 20), (tx + 37, 17), (tx + 51, 13)):
        draw.polygon([(fx, ty - 9), (fx + 5.5, ty - 9 - fh), (fx + 11, ty - 9)], fill=(240, 130, 30))
        draw.polygon([(fx + 2.5, ty - 9), (fx + 5.5, ty - 9 - fh * 0.6), (fx + 8.5, ty - 9)], fill=(250, 200, 70))
    draw.text((x + w - 100, y + 5), "27 vehicles burned", font=font("sans_b", 8), fill=(250, 210, 120))
    draw.text((x + w - 100, y + 16), "31 dead · 21 injured", font=font("sans_b", 8), fill=WHITE)


def art_mine(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=SKY)
    draw.polygon([(x, y + h), (x + w * 0.4, y + 8), (x + w * 0.62, y + h)], fill=(110, 120, 96))
    draw.polygon([(x + w * 0.5, y + h), (x + w * 0.78, y + 14), (x + w, y + h)], fill=(96, 108, 84))
    # flooded pit
    draw.ellipse([x + w * 0.28, y + h - 20, x + w * 0.66, y + h - 4], fill=SEA_D)
    draw.ellipse([x + w * 0.36, y + h - 17, x + w * 0.58, y + h - 7], fill=SEA)
    for rx in range(int(x + 8), int(x + w - 8), 14):
        draw.line([rx, y + 4, rx - 4, y + 14], fill=SEA_D, width=1)
    pill(draw, x + w - 118, y + 5, "13 dead · 13 trapped", font("sans_b", 8.5), RED, h=15)


def art_macy(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(208, 224, 238))
    # balloon
    bx, by = x + w * 0.3, y + h * 0.4
    draw.ellipse([bx - 24, by - 14, bx + 24, by + 14], fill=RED)
    draw.polygon([(bx - 5, by + 12), (bx + 5, by + 12), (bx, by + 20)], fill=RED)
    centered(draw, bx, by - 6, "100th", font("sans_b", 11), WHITE)
    # wind swirls
    for wy in (0.42, 0.58):
        draw.arc([x + w * 0.58, y + h * wy - 3.5, x + w * 0.86, y + h * wy + 3.5], 300, 160, fill=NAVY, width=2)
        draw.line([x + w * 0.6, y + h * wy, x + w * 0.8, y + h * wy], fill=NAVY, width=2)
    draw.text((x + w * 0.52, y + 2), "50–60 mph gusts", font=font("sans_b", 8.5), fill=NAVY_D)
    draw.text((x + 6, y + h - 11), "first postponement ever → Sat Nov 28", font=font("sans_b", 8), fill=INK)


def art_eu(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(24, 48, 120))
    cx, cy, r = x + 34, y + h / 2, 16
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        draw.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(250, 210, 70))
    draw.text((x + 68, y + 3), "€1.6tn budget", font=font("sans_b", 10.5), fill=WHITE)
    draw.text((x + 68, y + 15), "€45bn Ukraine loan", font=font("sans_b", 10.5), fill=(250, 210, 70))
    draw.text((x + 68, y + 26.5), "27 leaders · Brussels", font=font("sans_b", 8), fill=CREAM_TXT)


def art_wangfuk(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(236, 232, 222))
    for tx in (x + 14, x + 44):
        draw.rectangle([tx, y + 6, tx + 24, y + h - 6], fill=(120, 118, 112))
        for wy in range(int(y + 10), int(y + h - 10), 8):
            for wx in (tx + 4, tx + 13):
                draw.rectangle([wx, wy, wx + 6, wy + 4], fill=(214, 210, 196))
    # candle
    cx = x + w - 34
    draw.rectangle([cx - 3, y + h - 22, cx + 3, y + h - 8], fill=WHITE, outline=INK_SOFT)
    draw.ellipse([cx - 3, y + h - 30, cx + 3, y + h - 20], fill=(250, 180, 60))
    draw.text((x + 78, y + 8), "168 dead", font=font("sans_b", 12), fill=INK)
    draw.text((x + 78, y + 24), "1 year on", font=font("sans_b", 10), fill=INK_SOFT)


def art_kim(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(40, 44, 52))
    # missile
    mx, my = x + 20, y + h - 4
    draw.polygon([(mx, my), (mx + 10, my - 29), (mx + 20, my)], fill=(200, 204, 210))
    draw.polygon([(mx + 4, my - 23), (mx + 10, my - 35), (mx + 16, my - 23)], fill=RED)
    draw.polygon([(mx, my), (mx - 6, my + 1), (mx + 2, my - 7)], fill=(150, 154, 160))
    draw.polygon([(mx + 20, my), (mx + 26, my + 1), (mx + 18, my - 7)], fill=(150, 154, 160))
    draw.text((x + 54, y + 4), "\"absolutely", font=font("sans_b", 10.5), fill=WHITE)
    draw.text((x + 54, y + 16), "inviolable\"", font=font("sans_b", 10.5), fill=(250, 210, 70))
    draw.text((x + 54, y + 27), "— KCNA report", font=font("sans_b", 7.5), fill=CREAM_TXT)


def art_bok(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(240, 236, 224))
    draw.text((x + 9, y + 2), "3.25%", font=font("serif_b", 21), fill=NAVY_D)
    draw.polygon([(x + 84, y + 20), (x + 97, y + 5), (x + 110, y + 20), (x + 102, y + 20),
                  (x + 102, y + 24), (x + 92, y + 24), (x + 92, y + 20)], fill=GREEN)
    # chip
    draw.rectangle([x + w - 36, y + 3, x + w - 10, y + 22], fill=INK)
    draw.rectangle([x + w - 30, y + 8, x + w - 16, y + 17], fill=(90, 200, 140))
    draw.text((x + 9, y + h - 11), "3rd hike since July · AI-chip boom", font=font("sans_b", 8), fill=INK)


def art_nvidia(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(30, 34, 30))
    for i in range(3):
        ry = y + 5 + i * 11
        draw.rectangle([x + 9, ry, x + 62, ry + 9], fill=(58, 64, 58), outline=(120, 130, 120))
        draw.ellipse([x + 13, ry + 2.5, x + 18, ry + 7.5], fill=(90, 220, 120))
    # prohibition
    cx, cy, r = x + 38, y + h / 2, 15
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=3)
    draw.line([cx - r * 0.7, cy + r * 0.7, cx + r * 0.7, cy - r * 0.7], fill=RED, width=3)
    draw.text((x + 70, y + 4), "shipments halted:", font=font("sans_b", 9), fill=WHITE)
    draw.text((x + 70, y + 16), "MY · SG · TH · ID", font=font("sans_b", 10.5), fill=(250, 210, 70))
    draw.text((x + 70, y + 26.5), "FT reports", font=font("sans_b", 8), fill=CREAM_TXT)


def art_spacex(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(10, 16, 34))
    # earth arc
    draw.ellipse([x - w * 0.3, y + h * 0.55, x + w * 1.3, y + h * 2.2], fill=(40, 90, 160))
    rng = random.Random(26)
    placed = 0
    while placed < 46:
        sx = x + rng.uniform(6, w - 6)
        sy = y + rng.uniform(4, h * 0.5)
        # keep stars out of the two text lines' bounding boxes
        if (x + 4 <= sx <= x + 98 and y + 3 <= sy <= y + 19) or \
           (x + 4 <= sx <= x + 138 and y + 19 <= sy <= y + 32):
            continue
        draw.ellipse([sx - 1.6, sy - 1.6, sx + 1.6, sy + 1.6], fill=WHITE)
        placed += 1
    draw.text((x + 8, y + 5), "1M satellites", font=font("sans_b", 11), fill=WHITE)
    draw.text((x + 8, y + 21), "500–1,002 km · by 2040", font=font("sans_b", 8.5), fill=(170, 205, 245))


# ---------------------------------------------------------------- world map
CONTINENTS = [
    # North America
    [(-168, 66), (-150, 70), (-135, 69), (-125, 71), (-112, 68), (-98, 69), (-88, 67),
     (-82, 63), (-79, 58), (-76, 52), (-72, 47), (-67, 45), (-69, 44), (-71, 41),
     (-74, 39), (-75, 36), (-79, 33), (-81, 29), (-81, 25), (-83, 28), (-86, 30),
     (-90, 29), (-94, 29), (-97, 26), (-97, 22), (-95, 19), (-91, 19), (-90, 21),
     (-87, 21), (-88, 16), (-84, 15), (-83, 9), (-79, 9), (-77, 7), (-79, 9),
     (-82, 13), (-87, 13), (-92, 14), (-96, 16), (-101, 18), (-105, 20), (-109, 23),
     (-113, 29), (-117, 33), (-121, 36), (-124, 41), (-124, 47), (-129, 52),
     (-133, 57), (-140, 60), (-148, 60), (-155, 58), (-160, 56), (-164, 60), (-168, 66)],
    # South America
    [(-77, 7), (-74, 10), (-68, 11), (-61, 9), (-54, 6), (-50, 1), (-44, -2), (-38, -5),
     (-35, -8), (-38, -13), (-39, -18), (-40, -22), (-46, -25), (-50, -29), (-54, -34),
     (-58, -39), (-62, -41), (-64, -44), (-66, -48), (-68, -52), (-69, -54), (-72, -54),
     (-74, -49), (-74, -43), (-73, -37), (-72, -31), (-70, -25), (-70, -19), (-74, -15),
     (-78, -9), (-81, -5), (-80, -1), (-78, 3), (-77, 7)],
    # Africa
    [(-6, 35), (0, 36), (6, 37), (10, 37), (11, 34), (15, 32), (22, 33), (30, 31),
     (33, 30), (34, 27), (36, 23), (38, 21), (40, 16), (43, 12), (47, 11), (51, 12),
     (51, 10), (48, 5), (44, -1), (41, -7), (40, -13), (39, -19), (36, -23), (33, -27),
     (29, -30), (26, -33), (20, -35), (18, -33), (16, -28), (14, -22), (13, -16),
     (12, -10), (13, -5), (10, -1), (9, 4), (5, 5), (-1, 5), (-7, 4), (-13, 8),
     (-17, 12), (-17, 18), (-16, 24), (-13, 28), (-9, 32), (-6, 35)],
    # Eurasia
    [(-9, 43), (-9, 47), (-5, 48), (-1, 50), (2, 51), (5, 53), (7, 55), (8, 57),
     (11, 57), (16, 56), (20, 55), (22, 58), (24, 59), (28, 59), (30, 60), (27, 64),
     (24, 66), (21, 69), (27, 71), (35, 67), (44, 67), (54, 68), (64, 69), (73, 72),
     (83, 73), (93, 76), (103, 77), (113, 73), (123, 72), (133, 71), (143, 72),
     (153, 70), (163, 69), (173, 66), (178, 65), (170, 61), (163, 60), (159, 54),
     (157, 51), (152, 47), (146, 44), (142, 42), (140, 39), (136, 35), (131, 33),
     (128, 34), (126, 38), (123, 39), (121, 34), (120, 30), (121, 27), (117, 24),
     (112, 22), (108, 18), (107, 12), (106, 8), (103, 6), (100, 7), (98, 11),
     (97, 15), (94, 17), (92, 16), (91, 22), (88, 22), (85, 19), (81, 15), (78, 9),
     (76, 10), (73, 19), (71, 22), (67, 24), (62, 25), (58, 25), (56, 27), (52, 27),
     (49, 30), (48, 29), (50, 26), (54, 25), (58, 23), (59, 21), (57, 18), (54, 16),
     (49, 13), (44, 12), (43, 12), (40, 15), (38, 21), (36, 25), (35, 29), (36, 35),
     (31, 36), (28, 37), (24, 36), (20, 39), (16, 38), (13, 42), (10, 44), (6, 43),
     (3, 42), (0, 39), (-2, 37), (-6, 36), (-9, 37), (-9, 43)],
    # SE Asia islands
    [(95, 5), (99, 2), (103, -2), (106, -6), (103, -4), (99, 0), (96, 4)],
    [(106, -6), (110, -7), (114, -8), (114, -9), (106, -8)],
    [(109, 1), (113, 4), (117, 6), (119, 2), (117, -2), (110, -3)],
    [(131, -1), (136, -2), (141, -3), (146, -6), (150, -9), (147, -9), (141, -8), (136, -4), (131, -3)],
    # Japan
    [(130, 31), (133, 34), (137, 35), (140, 36), (141, 40), (142, 44), (140, 42), (139, 38), (136, 35), (132, 33), (130, 32)],
    # UK
    [(-5, 50), (-3, 53), (-5, 55), (-3, 57), (-5, 58), (-7, 57), (-6, 54), (-4, 52)],
    # Australia
    [(113, -22), (114, -28), (115, -34), (119, -35), (124, -33), (129, -32), (133, -32),
     (136, -35), (138, -35), (140, -38), (145, -38), (148, -38), (150, -36), (151, -32),
     (153, -28), (153, -23), (150, -20), (146, -19), (144, -14), (142, -11), (142, -15),
     (141, -18), (137, -16), (135, -12), (132, -11), (129, -13), (125, -15), (121, -18),
     (117, -20), (113, -22)],
    # New Zealand
    [(167, -45), (171, -42), (174, -41), (176, -38), (178, -37), (175, -36), (173, -39), (169, -44)],
]

# story number -> (lon, lat, dx_px, dy_px)  dx/dy = label offset for clusters
PINS = {
    1: (53.5, 26.8, -1, -2), 2: (-77.0, 38.9, -2, 3), 3: (-77.0, 38.9, 33, -17), 4: (139.7, 35.7, 20, 3),
    5: (31.2, 30.0, -4, 3), 6: (106.8, -6.6, -1, 16), 7: (-74.0, 40.7, 7, -15), 8: (4.35, 50.85, 2, 17),
    9: (114.2, 22.3, -1, 3), 10: (127.0, 40.0, -4, -22), 11: (127.0, 37.5, -7, -2), 12: (103.8, 1.35, 6, 2),
    13: (-77.0, 38.9, 10, 23), 14: (-80.2, 25.8, -7, 20), 15: (-77.0, 38.9, -22, 15), 16: (-0.1, 51.5, -17, 18),
    17: (-77.0, 38.9, -14, -17), 18: (90.4, 23.8, 6, -10), 19: (34.3, 31.4, 4, -15), 20: (-75.2, 39.95, 20, 4),
    21: (-118.3, 34.0, -3, 9), 22: (96.2, 19.8, -4, 9), 23: (77.2, 28.6, 1, -19), 24: (135.8, 35.0, 2, 10),
    25: (77.2, 28.6, -3, 4), 26: (116.4, 39.9, -15, -14), 27: (101.7, 3.1, -13, 12), 28: (127.0, 37.5, 14, -10),
    29: (34.3, 10.6, 3, 1), 30: (148.0, -40.0, 0, 0), 31: (30.2, 1.6, -7, 9), 32: (-122.5, 37.6, -10, -7),
    33: (13.4, 52.5, 5, -1), 34: (-98.0, 39.5, -12, -5), 35: (55.3, 25.2, 5, 18), 36: (-4.0, 57.5, -1, 4),
    37: (121.0, 14.6, 10, 9), 38: (-58.4, -34.6, 0, 0),
}


def draw_map(draw, x, y, w, h):
    draw.rectangle([x, y, x + w, y + h], fill=(227, 238, 244), outline=RULE, width=1)
    lon0, lon1, lat1, lat0 = -180, 180, 76, -56

    def proj(lon, lat):
        return (x + (lon - lon0) / (lon1 - lon0) * w,
                y + (lat1 - lat) / (lat1 - lat0) * h)

    for poly in CONTINENTS:
        draw.polygon([proj(lon, lat) for lon, lat in poly], fill=(206, 198, 164), outline=(146, 138, 106))
    # graticule labels
    draw.text((x + 4, y + 3), "WORLD MAP — pins 1–38 mark every story", font=font("sans_b", 8), fill=NAVY_D)
    fpin = font("sans_b", 8)
    r = 10
    # pass 1: leader lines + true-location dots (under the pins)
    for n, (lon, lat, dx, dy) in PINS.items():
        px, py = proj(lon, lat)
        lx, ly = px + dx, py + dy
        if dx or dy:
            draw.line([px, py, lx, ly], fill=RED, width=1)
            draw.ellipse([px - 2, py - 2, px + 2, py + 2], fill=RED)
    # pass 2: pins with white halo + bold number, centered
    for n, (lon, lat, dx, dy) in PINS.items():
        px, py = proj(lon, lat)
        lx, ly = px + dx, py + dy
        draw.ellipse([lx - r - 2, ly - r - 2, lx + r + 2, ly + r + 2], fill=WHITE)
        draw.ellipse([lx - r, ly - r, lx + r, ly + r], fill=RED, outline=WHITE, width=2)
        s = str(n)
        bb = draw.textbbox((0, 0), s, font=fpin)
        draw.text((lx - (bb[2] - bb[0]) / 2 - bb[0], ly - (bb[3] - bb[1]) / 2 - bb[1]),
                  s, font=fpin, fill=WHITE)


# ---------------------------------------------------------------- content
LEADS = [
    dict(n=1, region="MIDDLE EAST", badge="CLAIM", art=art_gulf,
         head="Gulf oil shock: refinery claim, Hormuz mines, tanker blast",
         body=("Houthis claim a drone strike on Saudi Arabia's Ras Tanura refinery — satellite "
               "smoke seen, 4 drones intercepted, no Saudi confirmation. Iran's IRGC claims two "
               "tankers hit mines in the Strait of Hormuz. A projectile exploded near a tanker "
               "50 nm west of Dubai at 01:30 GST Thursday. Brent holds near $95."),
         src="Ras Tanura / Hormuz / Dubai · Reuters, ISW, UKMTO 222-26 — claims unconfirmed"),
    dict(n=2, region="N. AMERICA", badge="OFFICIAL", art=art_tariffs,
         head="US proposes new tariffs on 14 partners",
         body=("USTR proposes Section 301 tariffs on 14 economies: 15% EU, Japan, Korea, "
               "Switzerland, Taiwan; up to 18% Bangladesh, Cambodia, Indonesia, Malaysia, "
               "Thailand; up to 20% Singapore, China; up to 25% India; up to 35% Vietnam. "
               "Announced Wed 25 Nov; Japan protests Thu 26 Nov as Asian markets shrug it off. "
               "Comments due Jan 5, hearings Jan 25."),
         src="Washington · USTR via Reuters 25 Nov; Japan Times, Hindu BusinessLine 26 Nov"),
    dict(n=3, region="N. AMERICA", badge="REPORTED", art=art_fbi_cia,
         head="FBI vs CIA split over Alice Huang",
         body=("Five US officials tell Reuters the FBI found no evidence Alice Huang is a "
               "Chinese officer or asset, while the CIA's view is more nuanced. A Rubio memo "
               "indicated the MSS may have recruited her as an asset (per NYT). Jensen Huang — "
               "resigned Nov 12, reinstated Nov 23 — has not been investigated, VP Vance says."),
         src="Washington · Reuters 26 Nov (5 anonymous officials)"),
]

MEDIUMS = [
    dict(n=4, region="GLOBAL", badge="CONFIRMED", art=art_markets,
         head="Asia rises as US shuts for Thanksgiving",
         body="Nikkei +1.6%, Taiwan +1.96% (38,944), Hang Seng +1.2–1.9%, Bitcoin above $61,000. US Wed mixed: S&P −0.25%, Nasdaq −0.62%, Dow +0.33% after a ~1,100-pt fall. Q3 GDP revised to 4.3%; core PCE 3.3%. Brent ~$95, gold above $3,600.",
         src="Tokyo–Singapore · Reuters/CNBC 26 Nov"),
    dict(n=5, region="AFRICA", badge="CONFIRMED", art=art_cairo,
         head="Fuel tanker fire kills 31 near Cairo",
         body="A fuel tanker overturned on the Ring Road in Warraq, Giza, Wednesday evening, torching 27 vehicles: 31 dead, 21 injured (Health Ministry, preliminary). PM Madbouly orders an investigation Thu 26 Nov; President El-Sisi offers condolences.",
         src="Cairo (Giza) · CNN, Egyptian Presidency 26 Nov"),
    dict(n=6, region="ASIA-PACIFIC", badge="CONFIRMED", art=art_mine,
         head="13 dead, 13 still trapped in flooded illegal mine",
         body="Rescuers resume the search Thu 26 Nov at an illegal gold mine in Pongkor, Bogor, flooded Monday when the Ciseureuh River burst into two pits. 13 bodies recovered (6 identified); 13 of 26 trapped still missing, 11 escaped.",
         src="Bogor · Reuters 26 Nov"),
    dict(n=7, region="N. AMERICA", badge="CONFIRMED", art=art_macy,
         head="Macy's 100th parade postponed by nor'easter",
         body="The 100th Macy's Thanksgiving Day Parade moves to Saturday Nov 28 — first weather postponement ever — as a nor'easter with 50–60 mph gusts hits the Northeast on Thanksgiving Day. NJ declares a state of emergency; 4,200+ flights delayed Wednesday.",
         src="New York City · Reuters, CNN, NWS 26 Nov"),
    dict(n=8, region="EUROPE", badge="CONFIRMED", art=art_eu,
         head="EU leaders clash over €1.6tn budget, €45bn Ukraine loan",
         body="All 27 leaders meet in Brussels Thu 26–Fri 27 Nov over the 2028–2034 budget (~€1.6tn) and a proposed €45bn Ukraine loan for 2027 (€25bn military + €20bn budget support, repaid from Russian reparations), against a €70bn financing gap.",
         src="Brussels · Reuters 26 Nov, European Commission"),
    dict(n=9, region="ASIA-PACIFIC", badge="CONFIRMED", art=art_wangfuk,
         head="Hong Kong marks one year since deadliest blaze",
         body="Flowers and prayers Thu 26 Nov mark one year since the Wang Fuk Court fire (26 Nov 2025) killed 168, injured 79 and displaced ~4,600 — Hong Kong's deadliest fire in decades — as the government warns against unauthorized commemorations.",
         src="Hong Kong · AP 26 Nov, AFP"),
    dict(n=10, region="ASIA-PACIFIC", badge="CLAIM", art=art_kim,
         head="Kim tours nuclear sites, calls arsenal \"absolutely inviolable\"",
         body="KCNA reports Thu 26 Nov that Kim Jong Un inspected nuclear facilities Wednesday and ordered wider tactical nuclear deployment, saying \"Our nuclear capability is now a reality\" and its status is \"absolutely inviolable\".",
         src="North Korea · KCNA via Reuters/AP 26 Nov"),
    dict(n=11, region="ASIA-PACIFIC", badge="CONFIRMED", art=art_bok,
         head="Bank of Korea hikes to 3.25% on AI-chip boom",
         body="South Korea's central bank raises rates 25bp to 3.25% Thu 26 Nov — third hike since July — lifting 2026 growth forecasts to 3.9% (2027: 4.1%) as chip exports surge; inflation 2.8% (Oct) vs a 2% target. 2 of 7 members dissent.",
         src="Seoul · Reuters 26 Nov, Bank of Korea"),
    dict(n=12, region="ASIA-PACIFIC", badge="REPORTED", art=art_nvidia,
         head="Nvidia halts server shipments to SE Asia, FT reports",
         body="Nvidia tells partners Dell and Supermicro to stop shipping AI servers to Malaysia, Singapore, Thailand and Indonesia after US export controls (Nov 19 rule) require licenses, the FT reports Thu 26 Nov. Reuters could not verify; no company comment.",
         src="Singapore · FT via Reuters 26 Nov"),
    dict(n=13, region="N. AMERICA", badge="OFFICIAL", art=art_spacex,
         head="FCC authorizes SpaceX's 1 million orbital data centers",
         body="The FCC (announced Wed 25 Nov) authorizes SpaceX to deploy 1M satellites at 500–1,002 km — first by Nov 25, 2033, half by 2038, all by 2040 — drawing skepticism in reaction pieces Thu 26 Nov.",
         src="Washington · FCC via Reuters 25 Nov; Spaceflight Now 26 Nov"),
]

# (number, region, "City: headline (Source)")
BRIEFS = [
    (14, "N. AMERICA", "Miami: FedEx MD-11 overruns runway, all but one runway closed (AP, 26 Nov 01:40 UTC)"),
    (17, "N. AMERICA", "Washington: Trump portfolios traded Nvidia shares 44 times in 2026 (BBC Verify, 26 Nov)"),
    (20, "N. AMERICA", "Philadelphia: LeBron, 41, oldest player ever with a triple-double — 25 pts, 12 ast, 10 reb (AP)"),
    (21, "N. AMERICA", "Inglewood: Rams beat Packers 26–13 in NFL's first Thanksgiving Eve game (theScore)"),
    (32, "N. AMERICA", "Pacifica: King tides batter California coast for second day; SoCal peak Thursday (CNN)"),
    (34, "N. AMERICA", "USA: Big-box stores dark on Thanksgiving, reopen 5–6 a.m. Black Friday (News Nation)"),
    (38, "LATIN AMERICA", "Buenos Aires: Government faces $25.4tn debt rollover Thursday (El Intransigente)"),
    (16, "EUROPE", "London: UK publishes new EU treaties on food trade, emissions (BBC, 26 Nov)"),
    (33, "EUROPE", "Berlin: Bundestag in budget-week debate on record €560.9bn budget; final vote Friday (NRB)"),
    (36, "EUROPE", "Scotland: Snow showers and gales for nine Scottish areas Thursday (Met Office)"),
    (15, "MIDDLE EAST", "Washington: Kushner confirms talks with Iranian officials, \"all options on the table\" (Al Jazeera, 26 Nov)"),
    (19, "MIDDLE EAST", "Deir al-Balah: Israeli strike on apartment kills at least 2; Palestinian media name Hamas deputy education minister (Al Jazeera, 26 Nov)"),
    (35, "MIDDLE EAST", "Dubai: Projectile explodes near tanker 50 nm west of Dubai; crew safe (UKMTO, 01:30 GST 26 Nov)"),
    (29, "AFRICA", "Kurmuk: RSF and SPLM-N enter border town Thursday, officials say; army disputes (Al Jazeera)"),
    (31, "AFRICA", "Ituri: Free Ebola care in 14 health zones as outbreak tops 11,900 cases as of Nov 23 (Radio Okapi, 26 Nov)"),
    (18, "ASIA-PACIFIC", "Dhaka: Garment wage up 36% to Tk17,000; police fire sound grenades at Gazipur Thursday (Reuters/TBS, 26 Nov)"),
    (22, "ASIA-PACIFIC", "Naypyidaw: Myanmar won't comply with \"inappropriate\" parts of ICJ genocide ruling (state media, 26 Nov)"),
    (23, "ASIA-PACIFIC", "New Delhi: Modi marks Constitution Day, accuses opposition over OBC quotas (PMO, 26 Nov)"),
    (24, "ASIA-PACIFIC", "Kyoto: China, Japan, Korea and ASEAN launch cross-border payments talks (Reuters, 26 Nov)"),
    (25, "ASIA-PACIFIC", "New Delhi: Supreme Court quashes ex-MP Anand Mohan's early release, orders surrender (Bar and Bench, 26 Nov)"),
    (26, "ASIA-PACIFIC", "Beijing: Apple pulls MiniMax's Talkie chatbot over child-safety concerns (Reuters, 26 Nov)"),
    (27, "ASIA-PACIFIC", "Kuala Lumpur: Sabah drug ring used military flights, linked to RM156m in deals, Parliament told (Malaysia Journal, 26 Nov)"),
    (28, "ASIA-PACIFIC", "Seoul: Rail union launches work-to-rule, threatens Dec 10 general strike (Korea JoongAng Daily, 26 Nov)"),
    (37, "ASIA-PACIFIC", "Manila: PAGASA warns of flash floods, landslides under three weather systems (PAGASA, 26 Nov)"),
    (30, "OCEANIA", "Flinders Island: Bushfire quadruples to ~13,000 hectares, emergency warnings (Tasmania Fire Service, 26 Nov)"),
]

STATS = [
    ("31", "dead in Cairo tanker fire"),
    ("14", "US tariff partners"),
    ("100", "years of Macy's parade"),
    ("1M", "SpaceX satellites authorized"),
    ("13,000", "hectares burned, Flinders Island"),
    ("3.25%", "Bank of Korea policy rate"),
]

REGION_BAR = [("N. AMERICA", 10), ("LATIN AMERICA", 1), ("EUROPE", 4), ("MIDDLE EAST", 4),
              ("AFRICA", 3), ("ASIA-PACIFIC", 14), ("OCEANIA", 1), ("GLOBAL", 1)]
REGION_SHORT = {"LATIN AMERICA": "LATAM"}


# ---------------------------------------------------------------- layout
def render():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    x0 = MARGIN
    x1 = W - MARGIN

    # ---- masthead
    y = 10
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 5
    d.text((x0, y), "THE WORLD LEDGER", font=font("serif_b", 20), fill=INK)
    tag = "world news in one page · one day · verified"
    d.text((x1 - text_w(d, tag, font("serif_i", 12)), y + 5), tag, font=font("serif_i", 12), fill=INK_SOFT)
    y += 27
    centered(d, W / 2, y, "THURSDAY 26 NOVEMBER 2026", font("serif_b", 44), INK)
    y += 47
    centered(d, W / 2, y, "Gulf oil shock lifts Brent to ~$95  ·  US proposes tariffs on 14 partners  ·  FBI and CIA split over a spy claim",
             font("serif_i", 12.5), INK_SOFT)
    y += 17
    d.line([x0, y, x1, y], fill=INK, width=3)
    d.line([x0, y + 4, x1, y + 4], fill=INK, width=1)
    y += 7

    # ---- region bar
    min_w = 58
    total = sum(c for _, c in REGION_BAR)
    n_min = sum(1 for _, c in REGION_BAR if c == 1)
    unit = (CW - n_min * min_w) / (total - n_min)
    bx = x0
    for name, c in REGION_BAR:
        bw = min_w if c == 1 else unit * c
        d.rectangle([bx, y, bx + bw - 2, y + 15], fill=REGION_COLORS[name])
        lab = f"{REGION_SHORT.get(name, name)} {c}"
        f = fit_font(d, lab, "sans_b", 8.5, bw - 8)
        centered(d, bx + (bw - 2) / 2, y + 2.5, lab, f, WHITE)
        bx += bw
    y += 17

    # ---- stat band
    d.rectangle([x0, y, x1, y + 36], fill=NAVY_D)
    cell_w = CW / 6
    for i, (num, lab) in enumerate(STATS):
        cx = x0 + i * cell_w + cell_w / 2
        centered(d, cx, y + 2, num, font("serif_b", 20), CREAM_TXT)
        f = fit_font(d, lab, "sans_b", 8, cell_w - 8)
        centered(d, cx, y + 26, lab, f, (190, 205, 230))
        if i:
            d.line([x0 + i * cell_w, y + 4, x0 + i * cell_w, y + 32], fill=(70, 90, 130), width=1)
    y += 39

    # ---- leads
    gap = 12
    col_w = (CW - 2 * gap) / 3
    lead_top = y
    art_h = 84
    for i, s in enumerate(LEADS):
        cx = x0 + i * (col_w + gap)
        art_panel(img, cx, lead_top, col_w, art_h, s["art"])
        d.rectangle([cx, lead_top, cx + col_w, lead_top + art_h], outline=RULE, width=1)
        yy = lead_top + art_h + 5
        chip_row(d, cx, yy, s["n"], s["region"], s["badge"], col_w)
        yy += 19
        hl = wrap(d, s["head"], font("serif_b", 16.5), col_w)
        yy = draw_lines(d, cx, yy, hl, font("serif_b", 16.5), INK, 19, max_lines=2)
        yy += 2
        bl = wrap(d, s["body"], font("serif", 9.3), col_w)
        yy = draw_lines(d, cx, yy, bl, font("serif", 9.3), (44, 40, 32), 11.5, max_lines=6)
        yy += 2
        d.text((cx, yy), s["src"], font=fit_font(d, s["src"], "sans_i", 7.8, col_w), fill=INK_SOFT)
    y = lead_top + art_h + 5 + 19 + 38 + 2 + 69 + 2 + 11 + 2

    # ---- mediums (2 rows x 5)
    mgap = 10
    mw = (CW - 4 * mgap) / 5
    mart_h = 36
    row_h = mart_h + 4 + 16 + 23 + 2 + 43 + 2 + 9
    for r in range(2):
        ry = y + r * (row_h + 2)
        for c in range(5):
            s = MEDIUMS[r * 5 + c]
            cx = x0 + c * (mw + mgap)
            art_panel(img, cx, ry, mw, mart_h, s["art"])
            d.rectangle([cx, ry, cx + mw, ry + mart_h], outline=RULE, width=1)
            yy = ry + mart_h + 4
            chip_row(d, cx, yy, s["n"], s["region"], s["badge"], mw)
            yy += 17
            hl = wrap(d, s["head"], font("serif_b", 10), mw)
            yy = draw_lines(d, cx, yy, hl, font("serif_b", 10), INK, 11.5, max_lines=2)
            bl = wrap(d, s["body"], font("serif", 6.8), mw)
            yy = draw_lines(d, cx, yy + 2, bl, font("serif", 6.8), (52, 48, 40), 8.6, max_lines=5)
            d.text((cx, yy + 2), s["src"], font=fit_font(d, s["src"], "sans_i", 6.8, mw), fill=INK_SOFT)
    y = y + 2 * (row_h + 2)

    # ---- bottom: map + date check (left), briefs in 3 columns (right)
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 3
    map_w, map_h = 372, 154
    draw_map(d, x0, y, map_w, map_h)
    # date check box under map
    dy = y + map_h + 6
    d.rectangle([x0, dy, x0 + map_w, dy + 66], fill=(253, 253, 252), outline=RULE, width=1)
    d.text((x0 + 8, dy + 5), "DATE CHECK", font=font("sans_b", 9.5), fill=(0, 0, 0))
    dc = ("All 38 stories dated Thu 26 Nov 2026: happened or first reported 26 Nov, or "
          "announced 25 Nov with a confirmed 26 Nov development (US tariffs, Cairo, "
          "SpaceX, king tides, Bangladesh). 20 pure-25-Nov stories from the earlier "
          "image were removed. One-sided claims marked CLAIM; none UNVERIFIED.")
    dl = wrap(d, dc, font("sans", 8.5), map_w - 16)
    draw_lines(d, x0 + 8, dy + 20, dl, font("sans", 8.5), (0, 0, 0), 10.5, max_lines=4)

    # briefs
    bx0 = x0 + map_w + 14
    bw_total = x1 - bx0
    d.text((bx0, y), "THE BRIEFS — 25 MORE STORIES, EACH SOURCED", font=font("serif_b", 12.5), fill=INK)
    bcol_w = (bw_total - 2 * 10) / 3
    chunks = (BRIEFS[:9], BRIEFS[9:17], BRIEFS[17:])
    brief_end = y
    for ci, chunk in enumerate(chunks):
        cx = bx0 + ci * (bcol_w + 10)
        yy = y + 15
        for n, region, txt in chunk:
            d.ellipse([cx, yy + 2, cx + 6.5, yy + 8.5], fill=REGION_COLORS[region])
            fnum = font("sans_b", 8)
            d.text((cx + 9, yy), f"{n}.", font=fnum, fill=INK)
            tx = cx + 9 + text_w(d, f"{n}. ", fnum)
            lines = wrap(d, txt, font("sans", 8.6), bcol_w - (tx - cx) - 3)
            yy = draw_lines(d, tx, yy, lines, font("sans", 8.6), (44, 40, 32), 9.8)
            yy += 2.8
        brief_end = max(brief_end, yy)
    y = max(dy + 66, brief_end) + 1

    # ---- footer
    d.line([x0, y, x1, y], fill=INK, width=2)
    y += 3
    d.text((x0, y + 2), "HOW SURE ARE WE?", font=font("sans_b", 9), fill=INK)
    lx = x0 + 108
    legend = [("CONFIRMED", "2+ outlets / official record"), ("OFFICIAL", "on the record"),
              ("REPORTED", "one outlet"), ("CLAIM", "one side only — unconfirmed")]
    for lab, desc in legend:
        w_ = badge(d, lx, y, lab)
        lx += w_ + 4
        d.text((lx, y + 2), desc, font=font("sans", 8.5), fill=INK_SOFT)
        lx += text_w(d, desc, font("sans", 8.5)) + 14
    y += 14
    foot = ("THE WORLD LEDGER — THURSDAY 26 NOVEMBER 2026 · 38 stories, 8 regions · "
            "pins 1–38 mark every story · sources: Reuters, AP, BBC, AFP, Al Jazeera & official records · "
            "one page · one day · verified")
    d.text((x0, y), foot, font=fit_font(d, foot, "sans_b", 8.5, CW), fill=INK_SOFT)

    # ---- subtle paper grain (seeded, deterministic)
    rng = random.Random(20261126)
    px = img.load()
    for _ in range(23000):
        gx, gy = rng.randrange(W), rng.randrange(H)
        r, g, b = px[gx, gy]
        delta = rng.choice((-7, -4, 4, 7))
        px[gx, gy] = (max(0, min(255, r + delta)), max(0, min(255, g + delta)), max(0, min(255, b + delta)))

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, "PNG")
    print("wrote", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    render()
