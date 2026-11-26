#!/usr/bin/env python3
"""Draw the news-image-20261126 entry: 'Tariff Day' front page, 1024x1024.

Layout follows the winning pattern from the 18-20 Nov editions:
3 big features side by side, 10 mediums with real illustrations,
23 one-line briefs with sources, stat band, region bar, DATE CHECK,
verification badges + legend, numbered map pins 1-13.
All stories come from work/news26-stories.md (verified list only).
"""
import math
import random
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
MARGIN = 18
CW = W - 2 * MARGIN  # content width = 988

# ---------- palette ----------
CREAM = (247, 242, 231)
PAPER = (251, 248, 240)
INK = (26, 24, 22)
NAVY = (20, 33, 61)
RED = (176, 42, 30)
GOLD = (180, 138, 30)
GREY = (105, 100, 92)
LIGHT_LINE = (205, 198, 182)
CARD_BG = (255, 253, 247)

REGION_COLORS = {
    "N. AMERICA": (46, 90, 136),
    "LATIN AMERICA": (62, 124, 79),
    "EUROPE": (107, 79, 161),
    "MIDDLE EAST": (176, 42, 30),
    "AFRICA": (200, 127, 40),
    "ASIA-PACIFIC": (46, 124, 134),
    "GLOBAL": (85, 85, 85),
}
BADGE_COLORS = {
    "CONFIRMED": (46, 124, 79),
    "OFFICIAL": (46, 90, 136),
    "REPORTED": (180, 138, 30),
    "CLAIM": (176, 42, 30),
}

# ---------- fonts ----------
F_SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
F_SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
F_SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-Italic.ttf"
F_SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
F_SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


img = Image.new("RGB", (W, H), CREAM)
d = ImageDraw.Draw(img)


# ---------- helpers ----------
def wrap(text, fnt, max_w):
    words = text.split()
    lines, cur = [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if d.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(x, y, text, fnt, max_w, fill=INK, leading=3, max_lines=None):
    lines = wrap(text, fnt, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = fnt.size + leading
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def badge(x, y, level, size=9):
    fnt = font(F_SANS_B, size)
    tw = d.textlength(level, font=fnt)
    pad = 5
    d.rounded_rectangle([x, y, x + tw + pad * 2, y + size + 7], 4,
                        fill=BADGE_COLORS[level])
    d.text((x + pad, y + 3), level, font=fnt, fill=(255, 255, 255))
    return x + tw + pad * 2


def num_chip(x, y, n, color, size=15):
    fnt = font(F_SANS_B, size - 4)
    d.ellipse([x, y, x + size, y + size], fill=color)
    s = str(n)
    tw = d.textlength(s, font=fnt)
    d.text((x + (size - tw) / 2, y + 1), s, font=fnt, fill=(255, 255, 255))


def region_tag(x, y, region, size=8):
    fnt = font(F_SANS_B, size)
    d.text((x, y), region, font=fnt, fill=REGION_COLORS[region])
    return x + d.textlength(region, font=fnt)


def sky(x0, y0, x1, y1, top, bottom):
    """Vertical gradient."""
    h = y1 - y0
    for i in range(h):
        t = i / max(h - 1, 1)
        c = tuple(int(top[k] + (bottom[k] - top[k]) * t) for k in range(3))
        d.line([x0, y0 + i, x1, y0 + i], fill=c)


def pin(x, y, n, color=RED):
    r = 8
    d.ellipse([x - r, y - r, x + r, y + r], fill=color, outline=(255, 255, 255), width=2)
    fnt = font(F_SANS_B, 10)
    s = str(n)
    tw = d.textlength(s, font=fnt)
    d.text((x - tw / 2, y - 6), s, font=fnt, fill=(255, 255, 255))


def hline(x0, x1, y, fill=INK, width=1):
    d.line([x0, y, x1, y], fill=fill, width=width)


# =====================================================================
# MASTHEAD
# =====================================================================
y = 8
hline(MARGIN, W - MARGIN, y, INK, 3)
y += 5
f_mast = font(F_SERIF_B, 30)
d.text((MARGIN, y), "THE WORLD ON THURSDAY", font=f_mast, fill=NAVY)
mast_w = d.textlength("THE WORLD ON THURSDAY", font=f_mast)
f_date = font(F_SERIF_I, 15)
date_txt = "Thursday, 26 November 2026"
d.text((W - MARGIN - d.textlength(date_txt, font=f_date), y + 14),
       date_txt, font=f_date, fill=INK)
y += 38
f_sub = font(F_SANS, 11)
d.text((MARGIN, y), "World news in one page  ·  36 verified stories  ·  every brief sourced  ·  pins 1–13 mark the drawn stories",
       font=f_sub, fill=GREY)
y += 16
hline(MARGIN, W - MARGIN, y, INK, 1)

# ---------- region bar ----------
y += 5
regions = [("N. AMERICA", 8), ("LATIN AMERICA", 3), ("EUROPE", 7),
           ("MIDDLE EAST", 6), ("AFRICA", 5), ("ASIA-PACIFIC", 6), ("GLOBAL", 1)]
SHORT_REGION = {"LATIN AMERICA": "LATAM"}
total_stories = sum(c for _, c in regions)
f_reg = font(F_SANS_B, 9)
x = MARGIN
for name, cnt in regions:
    seg_w = CW * cnt / total_stories
    d.rectangle([x, y, x + seg_w, y + 16], fill=REGION_COLORS[name])
    label = f"{SHORT_REGION.get(name, name)} {cnt}"
    tw = d.textlength(label, font=f_reg)
    if tw >= seg_w - 6:
        label = str(cnt)
        tw = d.textlength(label, font=f_reg)
    if tw < seg_w - 4:
        d.text((x + (seg_w - tw) / 2, y + 3), label, font=f_reg, fill=(255, 255, 255))
    x += seg_w
y += 20

# ---------- stat band ----------
stats = [
    ("31", "dead in Cairo tanker fire"),
    ("$94.81", "Brent crude, +3.5% Wed"),
    ("14", "partners hit by US tariffs"),
    ("100 yrs", "first Macy's parade delay"),
    ("1,000,000", "SpaceX satellites OK'd"),
    ("76", "hostages freed, Cartagena"),
]
band_h = 34
d.rectangle([MARGIN, y, W - MARGIN, y + band_h], fill=NAVY)
f_stat_n = font(F_SERIF_B, 17)
f_stat_l = font(F_SANS, 8.5)
cell = CW / 6
for i, (num, lab) in enumerate(stats):
    cx = MARGIN + i * cell
    nw = d.textlength(num, font=f_stat_n)
    d.text((cx + (cell - nw) / 2, y + 2), num, font=f_stat_n, fill=(255, 214, 120))
    lw = d.textlength(lab, font=f_stat_l)
    d.text((cx + (cell - lw) / 2, y + 22), lab, font=f_stat_l, fill=(230, 232, 238))
    if i:
        d.line([cx, y + 5, cx, y + band_h - 5], fill=(70, 88, 120), width=1)
y += band_h + 6

# ---------- main headline ----------
f_h1 = font(F_SERIF_B, 36)
hl = "TARIFF DAY: AMERICA TAXES THE WORLD"
hw = d.textlength(hl, font=f_h1)
d.text(((W - hw) / 2, y), hl, font=f_h1, fill=INK)
y += 41
f_h2 = font(F_SERIF_I, 13)
sub = "Washington proposes 15–35% duties on 14 partners  ·  Gulf oil shock lifts Brent to ~$95  ·  FBI and CIA split over a spy claim"
sw = d.textlength(sub, font=f_h2)
d.text(((W - sw) / 2, y), sub, font=f_h2, fill=(70, 66, 60))
y += 20
hline(MARGIN, W - MARGIN, y, INK, 2)
y += 6

# =====================================================================
# FEATURES (3 columns)
# =====================================================================
FEAT_TOP = y
COL_GAP = 10
COL_W = (CW - 2 * COL_GAP) / 3  # ~322.6
ILLUS_H = 138


def world_map(x0, y0, w, h, with_pins=True, with_arcs=True):
    """Schematic world map with tariff arcs to the US + numbered pins."""
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (196, 218, 232), (224, 236, 242))
    land = (222, 206, 168)
    land_line = (160, 140, 100)

    def poly(pts):
        d.polygon([(x0 + px * w, y0 + py * h) for px, py in pts], fill=land, outline=land_line)

    # North America
    poly([(0.02, 0.30), (0.08, 0.12), (0.22, 0.08), (0.30, 0.16), (0.31, 0.30),
          (0.27, 0.42), (0.20, 0.48), (0.14, 0.44), (0.08, 0.50), (0.04, 0.42)])
    # South America
    poly([(0.20, 0.52), (0.27, 0.54), (0.30, 0.66), (0.26, 0.84), (0.21, 0.92),
          (0.19, 0.72), (0.18, 0.60)])
    # Europe
    poly([(0.44, 0.16), (0.50, 0.10), (0.56, 0.14), (0.57, 0.24), (0.52, 0.30),
          (0.47, 0.30), (0.45, 0.24)])
    # Africa
    poly([(0.45, 0.36), (0.55, 0.34), (0.60, 0.42), (0.58, 0.62), (0.53, 0.76),
          (0.49, 0.74), (0.46, 0.54)])
    # Middle East / Asia
    poly([(0.57, 0.18), (0.72, 0.10), (0.88, 0.12), (0.92, 0.26), (0.84, 0.38),
          (0.76, 0.44), (0.72, 0.58), (0.68, 0.50), (0.64, 0.40), (0.60, 0.32),
          (0.58, 0.26)])
    # SE Asia islands
    for (px, py) in [(0.76, 0.62), (0.80, 0.66), (0.84, 0.64)]:
        d.ellipse([x0 + px * w - 5, y0 + py * h - 3, x0 + px * w + 5, y0 + py * h + 3],
                  fill=land, outline=land_line)
    # Australia
    poly([(0.82, 0.72), (0.90, 0.70), (0.92, 0.80), (0.86, 0.86), (0.82, 0.80)])
    # USA highlight
    d.ellipse([x0 + 0.10 * w, y0 + 0.20 * h, x0 + 0.28 * w, y0 + 0.44 * h],
              outline=RED, width=2)
    f_us = font(F_SANS_B, 11)
    d.text((x0 + 0.155 * w, y0 + 0.27 * h), "USA", font=f_us, fill=RED)

    us = (x0 + 0.19 * w, y0 + 0.32 * h)
    if with_arcs:
        partners = [(0.50, 0.20), (0.86, 0.30), (0.80, 0.38), (0.66, 0.40),
                    (0.74, 0.56), (0.79, 0.62)]
        for (px, py) in partners:
            p = (x0 + px * w, y0 + py * h)
            mx, my = (us[0] + p[0]) / 2, min(us[1], p[1]) - 0.16 * h
            pts = []
            for t in [i / 20 for i in range(21)]:
                bx = (1 - t) ** 2 * us[0] + 2 * (1 - t) * t * mx + t ** 2 * p[0]
                by = (1 - t) ** 2 * us[1] + 2 * (1 - t) * t * my + t ** 2 * p[1]
                pts.append((bx, by))
            d.line(pts, fill=RED, width=2)
            d.ellipse([p[0] - 3, p[1] - 3, p[0] + 3, p[1] + 3], fill=RED)

    if with_pins:
        # pin positions for stories 1-13 (features + mediums)
        pins = {
            1: (0.19, 0.30),   # tariffs / Washington
            2: (0.62, 0.36),   # Gulf / Hormuz
            3: (0.24, 0.40),   # Huang / Washington (offset)
            4: (0.47, 0.55),   # markets (global, placed mid-Atlantic)
            5: (0.52, 0.40),   # Cairo
            6: (0.79, 0.64),   # Indonesia
            7: (0.28, 0.34),   # Macy's NYC
            8: (0.15, 0.16),   # SpaceX / FCC
            9: (0.545, 0.22),  # Poland
            10: (0.63, 0.20),  # Samara refineries
            11: (0.225, 0.50),  # Cartagena
            12: (0.845, 0.40),  # Hong Kong
            13: (0.865, 0.28),  # North Korea
        }
        for n, (px, py) in pins.items():
            pin(x0 + px * w, y0 + py * h, n)


def tariff_bars(x0, y0, w, h):
    """Tariff-rate bar chart strip."""
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 253, 247))
    f_t = font(F_SANS_B, 8.5)
    d.text((x0 + 4, y0 + 2), "PROPOSED US TARIFF RATES", font=f_t, fill=NAVY)
    bars = [("EU·JP·KR·CH·TW", 15), ("BD·KH·ID·MY·TH", 18), ("SG · CN*", 20),
            ("India", 25), ("Vietnam", 35)]
    bw = (w - 8) / len(bars)
    maxv = 35
    chart_top = y0 + 13
    chart_bot = y0 + h - 12
    f_v = font(F_SANS_B, 9)
    f_l = font(F_SANS, 6.5)
    for i, (lab, v) in enumerate(bars):
        bx = x0 + 4 + i * bw
        bh = (chart_bot - chart_top) * v / maxv
        col = RED if v >= 25 else (200, 120, 40) if v >= 18 else GOLD
        d.rectangle([bx + 3, chart_bot - bh, bx + bw - 3, chart_bot], fill=col)
        vs = f"{v}%"
        d.text((bx + (bw - d.textlength(vs, font=f_v)) / 2, chart_bot - bh - 11),
               vs, font=f_v, fill=INK)
        d.text((bx + (bw - d.textlength(lab, font=f_l)) / 2, chart_bot + 1),
               lab, font=f_l, fill=GREY)


def gulf_map(x0, y0, w, h):
    """Persian Gulf / Hormuz schematic with Ras Tanura hit claim + mines."""
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (170, 205, 228), (205, 228, 240))
    land = (232, 214, 170)
    land_line = (170, 150, 105)
    # Arabia (left/bottom)
    d.polygon([(x0, y0 + 0.10 * h), (x0 + 0.30 * w, y0 + 0.05 * h),
               (x0 + 0.52 * w, y0 + 0.30 * h), (x0 + 0.60 * w, y0 + 0.55 * h),
               (x0 + 0.52 * w, y0 + 0.85 * h), (x0 + 0.20 * w, y0 + h),
               (x0, y0 + h)], fill=land, outline=land_line)
    # Iran (top right)
    d.polygon([(x0 + 0.45 * w, y0), (x0 + w, y0), (x0 + w, y0 + 0.45 * h),
               (x0 + 0.72 * w, y0 + 0.48 * h), (x0 + 0.58 * w, y0 + 0.34 * h),
               (x0 + 0.48 * w, y0 + 0.14 * h)], fill=(214, 196, 150), outline=land_line)
    # strait label
    f_lab = font(F_SANS_B, 9)
    d.text((x0 + 0.545 * w, y0 + 0.44 * h), "STRAIT OF", font=f_lab, fill=NAVY)
    d.text((x0 + 0.545 * w, y0 + 0.44 * h + 11), "HORMUZ", font=f_lab, fill=NAVY)
    d.text((x0 + 0.06 * w, y0 + 0.55 * h), "SAUDI", font=f_lab, fill=(120, 100, 60))
    d.text((x0 + 0.06 * w, y0 + 0.55 * h + 11), "ARABIA", font=f_lab, fill=(120, 100, 60))
    d.text((x0 + 0.74 * w, y0 + 0.14 * h), "IRAN", font=f_lab, fill=(120, 100, 60))
    d.text((x0 + 0.10 * w, y0 + 0.24 * h), "PERSIAN GULF", font=font(F_SANS_B, 8),
           fill=(70, 110, 150))
    # Ras Tanura explosion
    rx, ry = x0 + 0.40 * w, y0 + 0.22 * h
    for ang in range(0, 360, 30):
        a = math.radians(ang)
        d.line([rx, ry, rx + 14 * math.cos(a), ry + 14 * math.sin(a)], fill=RED, width=3)
    d.ellipse([rx - 7, ry - 7, rx + 7, ry + 7], fill=(255, 140, 30), outline=RED, width=2)
    f_rt = font(F_SANS_B, 8.5)
    d.text((rx - 30, ry - 26), "RAS TANURA", font=f_rt, fill=RED)
    d.text((rx - 30, ry - 16), "refinery (claim)", font=font(F_SANS, 7.5), fill=RED)
    # mines in strait
    for (mx, my) in [(0.68, 0.60), (0.74, 0.66), (0.80, 0.58)]:
        cx, cy = x0 + mx * w, y0 + my * h
        d.ellipse([cx - 6, cy - 6, cx + 6, cy + 6], fill=(40, 40, 40))
        for ang in range(0, 360, 45):
            a = math.radians(ang)
            d.line([cx, cy, cx + 9 * math.cos(a), cy + 9 * math.sin(a)], fill=(40, 40, 40), width=2)
    f_mine = font(F_SANS_B, 8)
    d.text((x0 + 0.62 * w, y0 + 0.76 * h), "naval mines", font=f_mine, fill=INK)
    # tanker
    tx, ty = x0 + 0.74 * w, y0 + 0.82 * h
    d.polygon([(tx, ty), (tx + 42, ty), (tx + 35, ty + 9), (tx + 6, ty + 9)], fill=(60, 60, 66))
    d.rectangle([tx + 27, ty - 8, tx + 37, ty], fill=(60, 60, 66))
    d.polygon([(tx + 5, ty - 2), (tx + 14, ty - 14), (tx + 23, ty - 2)], fill=(255, 120, 20))
    # Brent chip
    chip = "BRENT $94.81  +3.5%"
    f_chip = font(F_SANS_B, 10)
    cw_ = d.textlength(chip, font=f_chip) + 12
    d.rounded_rectangle([x0 + 6, y0 + h - 24, x0 + 6 + cw_, y0 + h - 6], 4, fill=NAVY)
    d.text((x0 + 12, y0 + h - 21), chip, font=f_chip, fill=(255, 214, 120))


def spy_split(x0, y0, w, h):
    """FBI vs CIA split panel + Nvidia price slide."""
    # left: FBI, right: CIA
    mid = x0 + w / 2
    d.rectangle([x0, y0, mid, y0 + h], fill=(38, 54, 88))
    d.rectangle([mid, y0, x0 + w, y0 + h], fill=(88, 38, 38))
    f_ag = font(F_SERIF_B, 22)
    d.text((x0 + 12, y0 + 6), "FBI", font=f_ag, fill=(255, 255, 255))
    d.text((x0 + w - 12 - d.textlength("CIA", font=f_ag), y0 + 6), "CIA", font=f_ag,
           fill=(255, 255, 255))
    f_q = font(F_SANS_B, 8)
    d.text((x0 + 12, y0 + 32), "“no evidence she is", font=f_q, fill=(200, 214, 235))
    d.text((x0 + 12, y0 + 42), "an officer or asset”", font=f_q, fill=(200, 214, 235))
    d.text((mid + 16, y0 + 32), "“more nuanced —", font=f_q, fill=(235, 205, 200))
    d.text((mid + 16, y0 + 42), "door left open”", font=f_q, fill=(235, 205, 200))
    # central silhouette with ?
    cx, cy = mid, y0 + 0.52 * h
    d.ellipse([cx - 15, cy - 30, cx + 15, cy], fill=(20, 20, 22))
    d.pieslice([cx - 25, cy - 4, cx + 25, cy + 38], 180, 360, fill=(20, 20, 22))
    f_qm = font(F_SERIF_B, 28)
    d.text((cx - 8, cy - 28), "?", font=f_qm, fill=(255, 214, 120))
    f_name = font(F_SANS_B, 9)
    nm = "ALICE HUANG?"
    d.text((cx - d.textlength(nm, font=f_name) / 2, cy + 16), nm, font=f_name,
           fill=(255, 255, 255))
    # chip drawing bottom-left
    chx, chy = x0 + 14, y0 + h - 40
    d.rectangle([chx, chy, chx + 34, chy + 26], fill=(30, 160, 90), outline=(255, 255, 255), width=1)
    for i in range(5):
        d.line([chx + 4 + i * 7, chy - 5, chx + 4 + i * 7, chy], fill=(200, 200, 200), width=2)
        d.line([chx + 4 + i * 7, chy + 26, chx + 4 + i * 7, chy + 31], fill=(200, 200, 200), width=2)
    d.text((chx + 8, chy + 8), "AI", font=font(F_SANS_B, 10), fill=(255, 255, 255))
    # Nvidia price line bottom-right (kept clear of the name label)
    gx0, gy0 = mid + 34, y0 + h - 34
    gx1, gy1 = x0 + w - 12, y0 + h - 10
    pts = [(gx0, gy0 + 2), (gx0 + 0.3 * (gx1 - gx0), gy0 + 8),
           (gx0 + 0.55 * (gx1 - gx0), gy0 + 16), (gx1, gy1 - 2)]
    d.line(pts, fill=(255, 190, 60), width=3)
    for (px, py) in pts:
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=(255, 190, 60))
    f_nv = font(F_SANS_B, 8)
    d.text((gx0 - 4, gy0 - 12), "NVDA $243 → $149", font=f_nv, fill=(255, 255, 255))
    d.text((gx0 - 4, gy1 + 1), "−$2.3T vs Oct peak", font=font(F_SANS, 7.5), fill=(255, 220, 180))


def feature_card(x0, y0, num, region, badge_level, headline, body, src, illus_fn,
                 illus_h=ILLUS_H):
    x1 = x0 + COL_W
    d.rectangle([x0, y0, x1, y0 + illus_h], outline=LIGHT_LINE, width=1)
    illus_fn(x0, y0, COL_W, illus_h)
    yy = y0 + illus_h + 5
    num_chip(x0, yy, num, REGION_COLORS[region], size=17)
    rx = region_tag(x0 + 21, yy + 1, region, size=9)
    badge(x1 - d.textlength(badge_level, font=font(F_SANS_B, 9)) - 12, yy + 1, badge_level)
    yy += 20
    f_hl = font(F_SERIF_B, 15.5)
    yy = draw_wrap(x0, yy, headline, f_hl, COL_W, leading=1.5, max_lines=3)
    yy += 2
    f_body = font(F_SANS, 10)
    yy = draw_wrap(x0, yy, body, f_body, COL_W, leading=2.2, max_lines=4)
    yy += 1
    d.text((x0, yy), src, font=font(F_SERIF_I, 9), fill=GREY)
    return yy + 13


f1_bottom = feature_card(
    MARGIN, FEAT_TOP, 1, "N. AMERICA", "OFFICIAL",
    "US proposes tariffs on 14 partners — up to 35% on Vietnam",
    "The USTR's Section 301 “excess capacity” duties hit China, the EU, Japan, "
    "Korea, India, Vietnam and 8 more after an 8-month probe. China faces 20% "
    "on top of ~25% existing tariffs. Comments due Jan 5; hearings Jan 25.",
    "Washington · Reuters, BBC · announced Wed 25 Nov, reaction 26 Nov",
    lambda a, b, w, h: (world_map(a, b, w, h - 42), tariff_bars(a, b + h - 42, w, 42)),
)

f2_bottom = feature_card(
    MARGIN + COL_W + COL_GAP, FEAT_TOP, 2, "MIDDLE EAST", "CLAIM",
    "Gulf oil shock: refinery hit claimed, tankers mined at Hormuz",
    "Houthis say they struck Ras Tanura, Saudi Arabia's largest refinery; Iran "
    "says two tankers hit mines and exploded in the Strait of Hormuz, a third "
    "burned. Brent jumped 3.5% Wednesday, holding $94.71–94.81 Thursday.",
    "Ras Tanura / Hormuz · Reuters · claims unconfirmed by Saudi Arabia",
    gulf_map,
)

f3_bottom = feature_card(
    MARGIN + 2 * (COL_W + COL_GAP), FEAT_TOP, 3, "N. AMERICA", "REPORTED",
    "FBI vs CIA: was the Nvidia CEO's partner a Chinese spy?",
    "The FBI sees no evidence Alice Huang is a Chinese asset; the CIA leaves "
    "the door open; a classified Rubio memo said Beijing recruited her. "
    "Jensen Huang testifies next week. Nvidia: $2.3T below its Oct peak.",
    "Washington · Reuters, WSJ · 26 Nov",
    spy_split,
)

FEAT_BOTTOM = max(f1_bottom, f2_bottom, f3_bottom)
y = FEAT_BOTTOM + 3
hline(MARGIN, W - MARGIN, y, INK, 2)
y += 6

# =====================================================================
# MEDIUMS (10 cards, 2 rows of 5)
# =====================================================================
MED_GAP = 8
MED_W = (CW - 4 * MED_GAP) / 5  # ~191
MED_ILLUS_H = 48


def illus_markets(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(255, 253, 247))
    series = [
        ([0.05, 0.30, 0.55, 0.38, 0.42], (46, 90, 136), "S&P −.25"),
        ([0.08, 0.42, 0.72, 0.60, 0.66], (176, 42, 30), "Nasd −.62"),
        ([0.04, 0.34, 0.58, 0.30, 0.22], (46, 124, 79), "Dow +.33"),
        ([0.40, 0.36, 0.28, 0.20, 0.12], (180, 138, 30), "Nikk +1.6"),
    ]
    gx0, gy0, gx1, gy1 = x0 + 6, y0 + 4, x0 + w - 6, y0 + h - 14
    d.line([gx0, gy1, gx1, gy1], fill=LIGHT_LINE, width=1)
    for vals, col, _ in series:
        pts = [(gx0 + i * (gx1 - gx0) / (len(vals) - 1), gy0 + v * (gy1 - gy0))
               for i, v in enumerate(vals)]
        d.line(pts, fill=col, width=2)
    f_l = font(F_SANS_B, 6.5)
    lx = x0 + 5
    for _, col, lab in series:
        d.rectangle([lx, y0 + h - 10, lx + 7, y0 + h - 4], fill=col)
        d.text((lx + 9, y0 + h - 11), lab, font=f_l, fill=INK)
        lx += 9 + d.textlength(lab, font=f_l) + 6


def illus_cairo(x0, y0, w, h):
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (250, 200, 150), (240, 150, 90))
    # highway
    d.rectangle([x0, y0 + h - 14, x0 + w, y0 + h], fill=(70, 66, 62))
    for i in range(6):
        d.rectangle([x0 + 6 + i * 32, y0 + h - 8, x0 + 20 + i * 32, y0 + h - 6],
                    fill=(240, 220, 120))
    # tanker truck
    tx, ty = x0 + 0.30 * w, y0 + h - 34
    d.rounded_rectangle([tx, ty, tx + 62, ty + 18], 8, fill=(90, 90, 96))
    d.rectangle([tx + 62, ty + 6, tx + 78, ty + 18], fill=(60, 60, 66))
    for wx in (tx + 10, tx + 48, tx + 68):
        d.ellipse([wx, ty + 15, wx + 9, ty + 24], fill=(30, 30, 30))
    # flames
    rnd = random.Random(7)
    for i in range(9):
        fx = tx + 4 + i * 7 + rnd.uniform(-2, 2)
        fh = rnd.uniform(14, 26)
        d.polygon([(fx, ty + 2), (fx + 4, ty - fh), (fx + 8, ty + 2)],
                  fill=(255, 110 + rnd.randint(0, 60), 20))
    for i in range(5):
        fx = tx + 8 + i * 11
        d.polygon([(fx, ty + 2), (fx + 3, ty - 10), (fx + 6, ty + 2)], fill=(255, 200, 60))
    # smoke
    for i in range(4):
        sx = tx + 10 + i * 14
        d.ellipse([sx, ty - 34 - i * 3, sx + 16, ty - 22 - i * 3], fill=(90, 84, 80))


def illus_mine(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(200, 222, 235))
    # mountain
    d.polygon([(x0, y0 + h), (x0 + 0.35 * w, y0 + 6), (x0 + 0.62 * w, y0 + h)],
              fill=(120, 100, 78), outline=(90, 74, 56))
    d.polygon([(x0 + 0.5 * w, y0 + h), (x0 + 0.78 * w, y0 + 14), (x0 + w, y0 + h)],
              fill=(138, 116, 90), outline=(90, 74, 56))
    # shaft + flooded pit
    sx = x0 + 0.33 * w
    d.rectangle([sx, y0 + 18, sx + 10, y0 + h - 4], fill=(60, 48, 36))
    d.rectangle([sx - 8, y0 + h - 16, sx + 18, y0 + h - 4], fill=(60, 130, 180))
    # water line waves
    for i in range(3):
        wx = sx - 6 + i * 9
        d.arc([wx, y0 + h - 20, wx + 9, y0 + h - 13], 180, 360, fill=(60, 130, 180), width=2)
    # depth marker
    d.line([sx + 22, y0 + 16, sx + 22, y0 + h - 8], fill=RED, width=2)
    d.text((sx + 25, y0 + 20), "100 m", font=font(F_SANS_B, 8.5), fill=RED)
    # rescue figures
    for i in range(2):
        px = x0 + 0.66 * w + i * 16
        d.ellipse([px, y0 + h - 26, px + 7, y0 + h - 19], fill=(240, 190, 140))
        d.rectangle([px + 1, y0 + h - 19, px + 6, y0 + h - 9], fill=(220, 120, 30))
        d.rectangle([px - 1, y0 + h - 27, px + 8, y0 + h - 24], fill=(255, 200, 40))


def illus_macys(x0, y0, w, h):
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (150, 170, 200), (190, 205, 225))
    # buildings
    for i, bh in enumerate([30, 40, 26, 36, 30]):
        bx = x0 + 4 + i * (w / 5)
        d.rectangle([bx, y0 + h - bh, bx + w / 5 - 6, y0 + h], fill=(110, 115, 130))
        for wy in range(3):
            d.rectangle([bx + 4, y0 + h - bh + 5 + wy * 9, bx + 9, y0 + h - bh + 9 + wy * 9],
                        fill=(240, 230, 180))
    # balloon (turkey-ish round balloon) tilted by wind
    cx, cy = x0 + 0.42 * w, y0 + 0.34 * h
    d.ellipse([cx - 16, cy - 13, cx + 16, cy + 13], fill=(200, 70, 40), outline=(140, 40, 20), width=2)
    d.ellipse([cx + 12, cy - 16, cx + 22, cy - 6], fill=(200, 70, 40), outline=(140, 40, 20), width=2)
    d.polygon([(cx + 21, cy - 12), (cx + 28, cy - 10), (cx + 21, cy - 8)], fill=(240, 180, 40))
    for dx in (-10, 0, 10):
        d.line([cx + dx, cy + 12, cx + dx - 6, cy + 24], fill=(90, 70, 50), width=1)
    # wind streaks
    for i in range(4):
        wy = y0 + 8 + i * 11
        d.line([x0 + 0.62 * w, wy, x0 + 0.62 * w + 26, wy - 3], fill=(255, 255, 255), width=2)
    f_w = font(F_SANS_B, 8)
    d.text((x0 + 0.58 * w, y0 + 2), "50–60 mph gusts", font=f_w, fill=NAVY)


def illus_spacex(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(12, 18, 38))
    rnd = random.Random(11)
    for _ in range(40):
        sx, sy = x0 + rnd.uniform(0, w), y0 + rnd.uniform(0, h)
        d.ellipse([sx, sy, sx + 1.6, sy + 1.6], fill=(220, 228, 245))
    # earth arc
    d.pieslice([x0 - 30, y0 + h - 34, x0 + w + 30, y0 + h + 60], 180, 360, fill=(50, 110, 180))
    d.arc([x0 - 30, y0 + h - 34, x0 + w + 30, y0 + h + 60], 180, 360, fill=(110, 180, 230), width=2)
    # satellites
    for i in range(7):
        sx = x0 + 12 + i * (w - 24) / 6
        sy = y0 + 10 + (i % 3) * 8
        d.rectangle([sx - 3, sy - 3, sx + 3, sy + 3], fill=(230, 230, 230))
        d.rectangle([sx - 9, sy - 2, sx - 4, sy + 2], fill=(70, 130, 200))
        d.rectangle([sx + 4, sy - 2, sx + 9, sy + 2], fill=(70, 130, 200))
    f_s = font(F_SANS_B, 8)
    d.text((x0 + 6, y0 + h - 13), "1,000,000 satellites · 500–1,002 km", font=f_s,
           fill=(255, 255, 255))


def illus_poland(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(225, 232, 220))
    # border line vertical, no-fly band
    bx = x0 + 0.58 * w
    d.rectangle([bx - 16, y0, bx, y0 + h], fill=(255, 214, 120))
    d.line([bx, y0, bx, y0 + h], fill=RED, width=3)
    f_b = font(F_SANS_B, 7.5)
    d.text((x0 + 8, y0 + 6), "POLAND", font=f_b, fill=NAVY)
    d.text((bx + 8, y0 + 6), "UKRAINE", font=f_b, fill=(90, 90, 90))
    d.text((bx - 15, y0 + h - 11), "NO-FLY", font=font(F_SANS_B, 6.5), fill=(140, 100, 20))
    # missile crossing
    mx, my = bx + 22, y0 + 0.42 * h
    d.line([mx + 16, my - 8, mx - 14, my + 4], fill=(60, 60, 60), width=3)
    d.polygon([(mx - 14, my + 4), (mx - 20, my + 1), (mx - 15, my + 9)], fill=RED)
    d.line([mx + 16, my - 8, mx + 30, my - 13], fill=(255, 150, 40), width=3)
    # jet
    jx, jy = x0 + 0.22 * w, y0 + 0.55 * h
    d.polygon([(jx, jy), (jx + 26, jy - 5), (jx + 34, jy), (jx + 26, jy + 5)],
              fill=(70, 90, 130))
    d.polygon([(jx + 8, jy - 2), (jx + 2, jy - 10), (jx + 14, jy - 3)], fill=(70, 90, 130))


def illus_refinery(x0, y0, w, h):
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (240, 210, 170), (250, 230, 200))
    # towers
    for i, th in enumerate([38, 48, 32]):
        tx = x0 + 16 + i * 34
        d.rectangle([tx, y0 + h - th, tx + 16, y0 + h], fill=(120, 124, 130), outline=(80, 84, 90))
        d.rectangle([tx - 2, y0 + h - th - 5, tx + 18, y0 + h - th], fill=(100, 104, 110))
    # tanks
    for i in range(2):
        tx = x0 + 0.62 * w + i * 30
        d.ellipse([tx, y0 + h - 20, tx + 26, y0 + h - 8], fill=(150, 150, 150), outline=(100, 100, 100))
        d.rectangle([tx, y0 + h - 14, tx + 26, y0 + h], fill=(150, 150, 150))
    # fire on middle tower
    fx = x0 + 16 + 34 + 8
    for i in range(5):
        d.polygon([(fx - 8 + i * 4, y0 + h - 52), (fx - 6 + i * 4, y0 + h - 64 - (i % 2) * 5),
                   (fx - 4 + i * 4, y0 + h - 52)], fill=(255, 110, 20))
    # drone
    dx, dy = x0 + 0.78 * w, y0 + 10
    d.rectangle([dx - 4, dy - 2, dx + 4, dy + 2], fill=(40, 40, 40))
    for (ox, oy) in [(-8, -5), (8, -5), (-8, 5), (8, 5)]:
        d.ellipse([dx + ox - 3, dy + oy - 1, dx + ox + 3, dy + oy + 1], fill=(40, 40, 40))
        d.line([dx, dy, dx + ox, dy + oy], fill=(40, 40, 40), width=1)
    f_r = font(F_SANS_B, 7.5)
    d.text((x0 + 8, y0 + 4), "Kuibyshev + Syzran · ~6% of RU refining", font=f_r, fill=NAVY)


def illus_cartagena(x0, y0, w, h):
    d.rectangle([x0, y0, x0 + w, y0 + h], fill=(235, 240, 230))
    # supermarket
    sx = x0 + 0.18 * w
    d.rectangle([sx, y0 + 16, sx + 0.55 * w, y0 + h - 6], fill=(240, 240, 235), outline=(120, 120, 120))
    d.rectangle([sx, y0 + 16, sx + 0.55 * w, y0 + 26], fill=(200, 40, 40))
    d.text((sx + 6, y0 + 18), "ÉXITO", font=font(F_SANS_B, 8), fill=(255, 255, 255))
    for i in range(3):
        d.rectangle([sx + 8 + i * 26, y0 + 32, sx + 26 + i * 26, y0 + h - 12],
                    fill=(170, 200, 220), outline=(120, 120, 120))
    # freed hostages walking out
    for i in range(4):
        px = sx + 0.58 * w + i * 11
        py = y0 + h - 20
        d.ellipse([px, py - 8, px + 6, py - 2], fill=(240, 190, 140))
        d.rectangle([px + 0.5, py - 2, px + 5.5, py + 7], fill=[(60, 90, 160), (160, 60, 60),
                                                                (60, 140, 80), (200, 160, 40)][i])
    # check shield
    cx, cy = x0 + 0.84 * w, y0 + 14
    d.ellipse([cx - 9, cy - 9, cx + 9, cy + 9], fill=(46, 124, 79))
    d.line([cx - 5, cy, cx - 1, cy + 4, cx + 6, cy - 4], fill=(255, 255, 255), width=2)
    d.text((x0 + 6, y0 + 4), "76 freed unharmed · 17-hour siege", font=font(F_SANS_B, 7.5),
           fill=NAVY)


def illus_wangfuk(x0, y0, w, h):
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (60, 64, 90), (110, 110, 140))
    # tower blocks
    for i in range(4):
        bx = x0 + 10 + i * (w / 4.4)
        d.rectangle([bx, y0 + 8, bx + w / 5.2, y0 + h - 10], fill=(38, 40, 52))
        for wy in range(4):
            for wx in range(2):
                if (i + wy + wx) % 3:
                    d.rectangle([bx + 4 + wx * 10, y0 + 13 + wy * 9, bx + 9 + wx * 10,
                                 y0 + 18 + wy * 9], fill=(240, 220, 150))
    # memorial candles row
    d.rectangle([x0, y0 + h - 10, x0 + w, y0 + h], fill=(30, 30, 36))
    for i in range(9):
        cx = x0 + 12 + i * (w - 24) / 8
        d.rectangle([cx - 2, y0 + h - 8, cx + 2, y0 + h - 2], fill=(230, 225, 210))
        d.ellipse([cx - 2, y0 + h - 12, cx + 2, y0 + h - 7], fill=(255, 180, 60))
    d.text((x0 + 6, y0 + 2), "168 killed · 1 year on", font=font(F_SANS_B, 7.5),
           fill=(255, 255, 255))


def illus_kim(x0, y0, w, h):
    sky(int(x0), int(y0), int(x0 + w), int(y0 + h), (200, 215, 230), (230, 238, 245))
    # facility
    fx = x0 + 0.10 * w
    d.rectangle([fx, y0 + h - 26, fx + 0.42 * w, y0 + h - 4], fill=(130, 134, 140), outline=(90, 94, 100))
    d.rectangle([fx + 6, y0 + h - 38, fx + 16, y0 + h - 26], fill=(110, 114, 120))
    # radiation trefoil
    cx, cy = fx + 0.21 * w, y0 + h - 15
    d.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=(240, 200, 40))
    for ang in (90, 210, 330):
        a = math.radians(ang)
        d.pieslice([cx - 8, cy - 8, cx + 8, cy + 8], ang - 30, ang + 30, fill=(240, 200, 40))
    # missile
    mx = x0 + 0.66 * w
    d.polygon([(mx, y0 + h - 6), (mx + 10, y0 + h - 6), (mx + 10, y0 + 16), (mx + 5, y0 + 6),
               (mx, y0 + 16)], fill=(90, 96, 110), outline=(60, 64, 76))
    d.polygon([(mx - 4, y0 + h - 6), (mx, y0 + h - 16), (mx, y0 + h - 6)], fill=(90, 96, 110))
    d.polygon([(mx + 10, y0 + h - 6), (mx + 14, y0 + h - 6), (mx + 10, y0 + h - 16)], fill=(90, 96, 110))
    d.text((x0 + 6, y0 + 3), "“irreversible” nuclear status — KCNA", font=font(F_SANS_B, 7.5),
           fill=NAVY)


MEDIUMS = [
    (4, "GLOBAL", "CONFIRMED", "Markets claw back; Asia bounces, gold surges",
     "S&P −0.25% after a >3% intraday fall; Nikkei +1.6%. Brent ~$95, gold "
     ">$3,600, Bitcoin ~$61,000. US shut for Thanksgiving.",
     "Global · Reuters · 26 Nov", illus_markets),
    (5, "MIDDLE EAST", "CONFIRMED", "Cairo tanker inferno kills at least 31",
     "Fuel tanker crashed and burned on the Ring Road, Warraq; 21 injured, "
     "27 vehicles burned. Cause disputed.",
     "Cairo, Egypt · AP, CNN, BBC · Wed evening", illus_cairo),
    (6, "ASIA-PACIFIC", "CONFIRMED", "Indonesia mine rescue: 13 dead, 13 trapped",
     "Search resumed Thursday for 13 miners ~100 m underground at Pongkor, "
     "Bogor. 13 bodies recovered of 26 trapped.",
     "Bogor, Indonesia · Reuters · 26 Nov", illus_mine),
    (7, "N. AMERICA", "OFFICIAL", "Macy's parade postponed — first time in 100 years",
     "100th parade moves to Saturday Nov 28 ahead of a nor'easter, 50–60 mph "
     "gusts. Balloons ground above 34 mph gusts.",
     "New York · Reuters, AP, CNN · storm hits 26 Nov", illus_macys),
    (8, "N. AMERICA", "OFFICIAL", "FCC clears SpaceX for 1 million satellites",
     "“Starmind” orbital data centres at 500–1,002 km — first US OK for a "
     "space data-centre constellation, by 2040.",
     "Washington · Reuters, WSJ, AP · 25 Nov", illus_spacex),
    (9, "EUROPE", "OFFICIAL", "Poland to set no-fly zone on Ukraine border",
     "Zone up to ~50 km deep after 3 Russian missiles landed in Poland "
     "(19–20 Nov) and a drone flew 20 km in.",
     "Warsaw · DW, France 24 · 25 Nov", illus_poland),
    (10, "EUROPE", "CONFIRMED", "Ukraine hits 2 Rosneft refineries in Samara",
     "Kuibyshev + Syzran — ~6% of Russia's refining — burned overnight; 1 "
     "killed. 15 refineries struck in November.",
     "Samara, Russia · Reuters, ISW · overnight 24–25 Nov", illus_refinery),
    (11, "LATIN AMERICA", "CONFIRMED", "Cartagena: all 76 hostages freed unharmed",
     "Special forces stormed an Éxito supermarket at 1:30 a.m. after a "
     "17-hour siege; 1 gunman killed, 2 arrested.",
     "Cartagena, Colombia · BBC, AFP, AP · 25 Nov", illus_cartagena),
    (12, "ASIA-PACIFIC", "CONFIRMED", "Hong Kong marks 1 year since Wang Fuk Court fire",
     "The 26 Nov 2025 blaze killed 168 — Hong Kong's deadliest since 1948. "
     "Survivors returned Thursday.",
     "Tai Po, Hong Kong · BBC, Reuters · 26 Nov", illus_wangfuk),
    (13, "ASIA-PACIFIC", "CLAIM", "Kim inspects nuclear sites, vows wider deployment",
     "KCNA: Kim reviewed nuclear-material plants, called for tactical "
     "nuclear weapons “across multiple domains.”",
     "North Korea · KCNA via BBC · reported 26 Nov", illus_kim),
]


def medium_card(x0, y0, num, region, badge_level, headline, body, src, illus_fn):
    x1 = x0 + MED_W
    d.rectangle([x0, y0, x1, y0 + MED_ILLUS_H], outline=LIGHT_LINE, width=1)
    illus_fn(x0, y0, MED_W, MED_ILLUS_H)
    yy = y0 + MED_ILLUS_H + 4
    num_chip(x0, yy, num, REGION_COLORS[region], size=14)
    region_tag(x0 + 17, yy + 1, region, size=7.5)
    badge(x1 - d.textlength(badge_level, font=font(F_SANS_B, 7.5)) - 10, yy, badge_level,
          size=7.5)
    yy += 16
    yy = draw_wrap(x0, yy, headline, font(F_SERIF_B, 11.5), MED_W, leading=1.2, max_lines=2)
    yy += 1
    yy = draw_wrap(x0, yy, body, font(F_SANS, 8.8), MED_W, leading=1.6, max_lines=3)
    yy += 1
    d.text((x0, yy), src, font=font(F_SERIF_I, 7.5), fill=GREY)
    return yy + 11


med_bottoms = []
row1_bottoms = []
for idx, med in enumerate(MEDIUMS[:5]):
    mx = MARGIN + idx * (MED_W + MED_GAP)
    row1_bottoms.append(medium_card(mx, y, *med))
row2_y = max(row1_bottoms) + 4
for idx, med in enumerate(MEDIUMS[5:]):
    mx = MARGIN + idx * (MED_W + MED_GAP)
    med_bottoms.append(medium_card(mx, row2_y, *med))

y = max(med_bottoms) + 2
hline(MARGIN, W - MARGIN, y, INK, 2)
y += 6

# =====================================================================
# BRIEFS (23, two columns)
# =====================================================================
f_bh = font(F_SERIF_B, 13)
d.text((MARGIN, y), "THE BRIEFS — 23 MORE STORIES, EACH SOURCED", font=f_bh, fill=NAVY)
# DATE CHECK box on the right of the briefs header
dc_w = 330
dc_x = W - MARGIN - dc_w
d.rectangle([dc_x, y - 3, dc_x + dc_w, y + 30], outline=NAVY, width=1, fill=(255, 253, 247))
d.text((dc_x + 6, y - 1), "DATE CHECK", font=font(F_SANS_B, 8.5), fill=NAVY)
d.text((dc_x + 6, y + 10), "All stories dated 26 Nov 2026 (local/UTC). Items announced",
       font=font(F_SANS, 7.5), fill=INK)
d.text((dc_x + 6, y + 19), "25 Nov are flagged; their reaction runs on 26 Nov.",
       font=font(F_SANS, 7.5), fill=INK)
y += 34

BRIEFS = [
    (14, "Miami: FedEx jet overruns runway 26R; avg delays 214 min (AP)"),
    (15, "California: king tides highest in 40 yrs; Pacifica Pier collapses (CNN)"),
    (16, "Washington: judge blocks FCC early review of ABC licenses (Reuters)"),
    (17, "Washington: Trump portfolios traded Nvidia 44 times in 2026 (BBC)"),
    (18, "Caracas: Venezuela signs $400M Shell oil & gas service deal (PDVSA)"),
    (19, "Brasília: Lula bars Milei from inauguration, recalls ambassador (UOL)"),
    (20, "Russia: Ukraine says 5 warplanes damaged at Savasleyka (BBC) — CLAIM"),
    (21, "London: RAF shelters jets at night over drone threat (The Times)"),
    (22, "London: Poundland in administration — 11,000 jobs at risk (BBC)"),
    (23, "Ibiza: Duran Duran guitarist Andy Taylor dies at 65 (Reuters)"),
    (24, "London: UK to publish new treaties agreed with the EU (BBC)"),
    (25, "Gaza City: strike kills Hamas security chief, wife, 2 daughters (Reuters)"),
    (26, "Jerusalem: judges urge dropping Netanyahu bribery case (Reuters)"),
    (27, "Washington: Kushner confirms direct talks with Iran officials (Al Jazeera)"),
    (28, "Kleiat: Lebanon to open second airport, 20 km from Syria (Reuters)"),
    (29, "Damazin: RSF drones kill 19 civilians in Sudan's Blue Nile (Reuters)"),
    (30, "Enugu: Nigeria seizes $227M of meth, arrests 5 Mexicans (Reuters)"),
    (31, "Cape Town: court sets aside Phala Phala report; Ramaphosa wins (Reuters)"),
    (32, "Tillaberi: Saudi national kidnapped by suspected IS in Niger (Reuters)"),
    (33, "Mogadishu: could al-Shabab take over as foreign troops leave? (BBC)"),
    (34, "Pyongyang: North Korea expels Swiss diplomat, shuts office (BBC)"),
    (35, "Dhaka: garment minimum wage +36% to 17,000 taka; clashes (Reuters)"),
    (36, "Beijing: China presses Netherlands on Nexperia chip dispute (Reuters)"),
]

f_brief = font(F_SANS, 10)
f_brief_n = font(F_SANS_B, 10)
brief_col_w = (CW - 16) / 2
rows = (len(BRIEFS) + 1) // 2
line_h = 13.5
for i, (num, text) in enumerate(BRIEFS):
    col = 0 if i < rows else 1
    row = i if i < rows else i - rows
    bx = MARGIN + col * (brief_col_w + 16)
    by = y + row * line_h
    ns = f"{num}."
    d.text((bx, by), ns, font=f_brief_n, fill=RED)
    d.text((bx + 22, by), text, font=f_brief, fill=INK)
y += rows * line_h + 5

# =====================================================================
# FOOTER
# =====================================================================
hline(MARGIN, W - MARGIN, y, INK, 2)
y += 5
f_leg = font(F_SANS_B, 9)
d.text((MARGIN, y), "HOW SURE ARE WE?", font=f_leg, fill=NAVY)
lx = MARGIN + d.textlength("HOW SURE ARE WE?", font=f_leg) + 10
legend = [("CONFIRMED", "2+ outlets"), ("OFFICIAL", "on the record"),
          ("REPORTED", "one outlet"), ("CLAIM", "one side only")]
for level, desc in legend:
    lx = badge(lx, y - 1, level, size=8) + 4
    d.text((lx, y + 1), desc, font=font(F_SANS, 8.5), fill=INK)
    lx += d.textlength(desc, font=font(F_SANS, 8.5)) + 12
y += 16
f_foot = font(F_SERIF_I, 9.5)
foot = ("Sources: Reuters · BBC · AP · CNN · WSJ · Al Jazeera · AFP — compiled Thursday 26 November 2026. "
        "Claim-only items are marked CLAIM and not presented as fact.")
d.text((MARGIN, y), foot, font=f_foot, fill=GREY)
y += 13
d.text((MARGIN, y), "Pins 1–13 on the top-left map mark the drawn stories (features + mediums). *China's 20% stacks on ~25% existing tariffs.",
       font=font(F_SERIF_I, 9.5), fill=GREY)
y += 13
hline(MARGIN, W - MARGIN, y, INK, 1)
y += 4
d.text((MARGIN, y), "THE WORLD ON THURSDAY · 26 NOV 2026 · 36 STORIES", font=font(F_SANS_B, 8),
       fill=GREY)
end_txt = "one page · one day · verified"
d.text((W - MARGIN - d.textlength(end_txt, font=font(F_SANS, 8)), y), end_txt,
       font=font(F_SANS, 8), fill=GREY)
y += 12

print(f"content bottom y = {y} (page height {H})")

# ---------- paper grain (adds print texture + file richness) ----------
rnd = random.Random(20261126)
grain = Image.new("L", (W, H), 0)
gd = ImageDraw.Draw(grain)
for _ in range(26000):
    gx, gy = rnd.randint(0, W - 1), rnd.randint(0, H - 1)
    gd.point((gx, gy), fill=rnd.randint(6, 22))
img = Image.composite(
    Image.new("RGB", (W, H), (238, 232, 218)), img,
    grain.point(lambda v: min(v, 255)))
# re-draw nothing; grain is subtle. Save.
img.save("entry.png", optimize=True)
print("saved entry.png")
