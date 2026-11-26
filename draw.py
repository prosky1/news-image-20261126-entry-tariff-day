#!/usr/bin/env python3
"""news-image-20261126 resubmit builder — draws the 26 Nov 2026 front page.

Written from scratch for this build. Renders a deterministic 1024x1024 PNG
with Pillow. main.py calls render() when Pillow is present and otherwise
copies the bundled entry.png (byte-identical to this render).
"""
import os

W, H = 1024, 1024
BG = (247, 243, 232)
INK = (26, 26, 26)
MUTED = (90, 86, 76)
RULE = (40, 40, 40)
RED = (179, 32, 44)
NAVY = (27, 58, 92)
CARD = (255, 253, 247)
BADGE_BG = {"OFFICIAL": (27, 58, 92), "CONFIRMED": (30, 122, 60),
            "REPORTED": (120, 90, 20), "CLAIM": (150, 40, 40)}

REGIONS = [
    ("GLOBAL", (97, 97, 97)),
    ("N. AMERICA", (183, 28, 28)),
    ("LATIN AMERICA", (173, 20, 87)),
    ("EUROPE", (21, 101, 192)),
    ("MIDDLE EAST", (106, 27, 154)),
    ("AFRICA", (46, 125, 50)),
    ("EAST ASIA", (0, 131, 143)),
    ("S & SE ASIA", (230, 81, 0)),
    ("OCEANIA", (78, 52, 46)),
]
RCOLOR = dict(REGIONS)

# num, region, kicker, headline, deck, source, badge, illus, map_xy
DRAWN = [
    (1, "N. AMERICA", "NEW YORK, US · THANKSGIVING",
     "Macy's 100th Thanksgiving parade postponed by nor'easter",
     "First weather delay in 100 years: 600,000+ lose power as gusts hit 74 mph; parade moves to Sat 28 Nov.",
     "Reuters · weather.com", "CONFIRMED", "parade", (0.23, 0.30)),
    (2, "MIDDLE EAST", "GULF · ENERGY / WAR",
     "Gulf oil shock: refinery claim, Hormuz mines, tanker blast",
     "Dubai blast 01:30 GST Thu; Brent $94.71 at 01:37 GMT. Houthi Ras Tanura claim unconfirmed by Riyadh.",
     "Reuters · UKMTO 222-26", "CLAIM", "gulf", (0.60, 0.40)),
    (3, "S & SE ASIA", "MUMBAI / NEW DELHI, INDIA",
     "India marks 18 years since 26/11 Mumbai attacks",
     "Tributes for the 166 killed in 2008 as India also marks Constitution Day; Modi accuses opposition over quotas.",
     "PTI · PMO", "OFFICIAL", "india", (0.66, 0.48)),
    (4, "EUROPE", "GENEVA · CHESS",
     "Gukesh meets Sindarov in Game 3 of the title match",
     "World championship level after two draws; Game 3 played in Geneva today.",
     "FIDE", "CONFIRMED", "chess", (0.52, 0.33)),
    (5, "EUROPE", "KYIV, UKRAINE · WAR",
     "Russian ballistic missiles hit Kyiv; 7 wounded",
     "Strike hits mall east of Dnipro; 87 of 113 drones downed.",
     "Reuters", "CONFIRMED", "kyiv", (0.58, 0.27)),
    (6, "N. AMERICA", "WASHINGTON, US · TRADE",
     "US proposes new tariffs on 14 partners, up to 35%",
     "Announced Wed 25 Nov; Japan protests Thu, Asia shrugs.",
     "USTR · Reuters · Japan Times", "OFFICIAL", "tariff", (0.19, 0.38)),
    (7, "AFRICA", "CAIRO, EGYPT · DISASTER",
     "Fuel tanker fire kills 31 near Cairo",
     "Tanker torched 27 vehicles Wed; probe ordered Thu.",
     "CNN · Health Ministry", "CONFIRMED", "cairo", (0.53, 0.44)),
    (8, "EUROPE", "BRUSSELS · EU SUMMIT",
     "EU leaders clash over €1.6tn budget, €45bn Ukraine loan",
     "27 leaders meet Thu–Fri; €70bn Ukraine gap.",
     "Reuters · European Commission", "CONFIRMED", "eu", (0.47, 0.26)),
    (9, "S & SE ASIA", "PONGKOR, INDONESIA · DISASTER",
     "13 dead, 13 still trapped in flooded illegal mine",
     "Search resumes Thu after river burst into two pits.",
     "Reuters", "CONFIRMED", "mine", (0.78, 0.58)),
    (10, "GLOBAL", "MARKETS · THANKSGIVING",
     "Asia rises as US shuts for Thanksgiving",
     "Nikkei +1.6%, Taiwan +1.96%; US growth 4.3%.",
     "Reuters · CNBC", "CONFIRMED", "markets", (0.90, 0.42)),
    (11, "EAST ASIA", "HONG KONG · ANNIVERSARY",
     "Hong Kong marks one year since deadliest blaze",
     "Flowers for 168 killed a year ago at Wang Fuk Court.",
     "AP · AFP", "CONFIRMED", "wangfuk", (0.79, 0.47)),
    (12, "EAST ASIA", "SEOUL, SOUTH KOREA · ECONOMY",
     "Bank of Korea hikes to 3.25% on AI-chip boom",
     "Third hike since July; 2026 growth seen at 3.9%.",
     "Reuters · Bank of Korea", "CONFIRMED", "bok", (0.85, 0.36)),
    (13, "EAST ASIA", "PYONGYANG, N. KOREA · NUCLEAR",
     "Kim tours nuclear sites, calls arsenal “inviolable”",
     "KCNA: wider tactical nuclear deployment ordered.",
     "KCNA · Reuters", "CLAIM", "kim", (0.80, 0.27)),
]

# num, region, headline, source, badge-letter O/C/R
BRIEFS = [
    (14, "N. AMERICA", "FBI vs CIA split over Alice Huang", "Reuters", "R"),
    (15, "S & SE ASIA", "Nvidia halts SE Asia server shipments", "FT / Reuters", "R"),
    (16, "N. AMERICA", "FedEx MD-11 overruns Miami runway", "AP", "C"),
    (17, "N. AMERICA", "Trump demands probe of GDP data", "Reuters", "O"),
    (18, "N. AMERICA", "Trump Thanksgiving message lashes foes", "Reuters", "O"),
    (19, "N. AMERICA", "Trump portfolios traded Nvidia 44×", "BBC Verify", "R"),
    (20, "N. AMERICA", "LeBron, 41, oldest with triple-double", "AP", "C"),
    (21, "N. AMERICA", "Rams beat Packers 26–13, Thanksgiving Eve", "theScore", "C"),
    (22, "N. AMERICA", "King tides batter California coast", "CNN", "C"),
    (23, "LATIN AMERICA", "M5.7 quake off Mexico Pacific coast", "USGS", "C"),
    (24, "EUROPE", "UK publishes new EU trade treaties", "BBC", "C"),
    (25, "EUROPE", "Slavyansk refinery ablaze after drones", "Reuters", "C"),
    (26, "EUROPE", "Russia hits two grain ships near Odesa", "Reuters", "R"),
    (27, "EUROPE", "Norse Atlantic suspends all flights", "Reuters", "C"),
    (28, "MIDDLE EAST", "Kushner: US–Iran talks, options open", "Al Jazeera", "O"),
    (29, "MIDDLE EAST", "Israeli strike in Deir al-Balah kills 2", "Al Jazeera", "R"),
    (30, "MIDDLE EAST", "Two Italians killed by drone in Kuwait", "Reuters", "C"),
    (31, "MIDDLE EAST", "Iraq closes two KRG border crossings", "Reuters", "R"),
    (32, "AFRICA", "RSF enters Kurmuk; army disputes", "Al Jazeera", "R"),
    (33, "AFRICA", "Free Ebola care; 11,900+ cases, Ituri", "Radio Okapi", "R"),
    (34, "AFRICA", "Guinea-Bissau delays vote to 2028", "Reuters", "O"),
    (35, "AFRICA", "Kenya cult leader convicted, terrorism", "Reuters", "C"),
    (36, "EAST ASIA", "Apple pulls Talkie chatbot, child safety", "Reuters", "C"),
    (37, "EAST ASIA", "Chip curbs threaten Chinese AI models", "Reuters", "R"),
    (38, "EAST ASIA", "Asia launches cross-border payments talks", "Reuters", "C"),
    (39, "EAST ASIA", "Seoul rail union launches work-to-rule", "JoongAng Daily", "C"),
    (40, "S & SE ASIA", "Bangladesh garment wage up 36%", "Reuters / TBS", "C"),
    (41, "S & SE ASIA", "Myanmar rejects parts of ICJ ruling", "state media", "R"),
    (42, "S & SE ASIA", "Court quashes ex-MP's early release", "Bar and Bench", "C"),
    (43, "S & SE ASIA", "Sabah drug ring used military flights", "Malaysia Journal", "C"),
    (44, "S & SE ASIA", "Nickel firm named in laundering probe", "Reuters", "O"),
    (45, "S & SE ASIA", "Jakarta destroys 601.7t narcotics", "ANTARA", "C"),
    (46, "S & SE ASIA", "PAGASA flood warnings, Philippines", "PAGASA", "C"),
    (47, "OCEANIA", "Flinders Island fire ~13,000 hectares", "Tasmania Fire", "C"),
    (48, "OCEANIA", "Sogavare slams Solomons treaty", "AAP", "C"),
    (49, "GLOBAL", "Progress 97 docks at the ISS", "NASA", "O"),
]

STATS = [
    ("31", "dead in Cairo tanker fire"),
    ("14", "US tariff partners"),
    ("600,000+", "without power, nor'easter"),
    ("1,000,000", "SpaceX satellites*"),
    ("100,000+t", "grain on ships hit, Odesa"),
    ("13,000", "hectares burned, Flinders Is."),
    ("3.25%", "Bank of Korea rate"),
    ("601.7t", "narcotics destroyed, Jakarta"),
]

TIMELINE = [
    ("01:37", "Brent $94.71, early Asian trade"),
    ("01:40", "FedEx MD-11 overruns Miami runway"),
    ("12:11", "Progress 97 docks at ISS"),
    ("14:00", "Chess Game 3 begins, Geneva"),
    ("15:26", "M5.7 quake, Revillagigedo Is."),
    ("17:13", "Guinea-Bissau delays elections"),
]

DATE_CHECK = (
    "Every story happened, or was first reported, on Thursday 26 November 2026 in at least one "
    "time zone (times UTC). LEFT OUT as not 26 Nov: Berlin Bundestag budget debate €560.9bn "
    "(debated Wed 25 Nov, vote Fri 27 Nov) · Buenos Aires $25.4tn debt rollover (scheduled only, "
    "result unverified). BORDERLINE, KEPT WITH A 26 NOV PEG: Ras Tanura claim + Hormuz mines "
    "(first reported 25 Nov in at least one time zone; pegged to the 26 Nov Dubai blast 01:30 GST "
    "and Brent 01:37 GMT) · US tariffs on 14 partners (announced Wed 25 Nov; pegged to Thu 26 Nov "
    "Japan protest + Asian market reaction) · Cairo tanker fire (Wed 25 Nov evening; pegged to "
    "Thu 26 Nov investigation + condolences) · SpaceX 1M satellites (announced Wed 25 Nov; stat "
    "band only, pegged to Thu 26 Nov scientist reaction)."
)

FONT_DIRS = ["/usr/share/fonts/truetype/liberation/", "/usr/share/fonts/truetype/dejavu/"]


def _font(name, size):
    from PIL import ImageFont
    for d in FONT_DIRS:
        p = d + name
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def serif_b(size):
    return _font("LiberationSerif-Bold.ttf", size)


def serif(size):
    return _font("LiberationSerif-Regular.ttf", size)


def serif_i(size):
    return _font("LiberationSerif-Italic.ttf", size)


def sans_b(size):
    return _font("LiberationSans-Bold.ttf", size)


def sans(size):
    return _font("LiberationSans-Regular.ttf", size)


def text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def wrap(d, s, f, max_w):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if text_w(d, t, f) <= max_w or not cur:
            cur = t
        else:
            lines.append(cur)
            cur = w_
    if cur:
        lines.append(cur)
    return lines


def draw_wrap(d, x, y, s, f, max_w, fill, leading=None, max_lines=None):
    lines = wrap(d, s, f, max_w)
    if max_lines:
        lines = lines[:max_lines]
    lh = leading or (f.size + 3)
    for ln in lines:
        d.text((x, y), ln, font=f, fill=fill)
        y += lh
    return y


def badge(d, x, y, label):
    f = sans_b(9)
    w_ = text_w(d, label, f) + 10
    d.rectangle([x, y, x + w_, y + 14], fill=BADGE_BG.get(label, NAVY))
    d.text((x + 5, y + 2), label, font=f, fill=(255, 255, 255))
    return x + w_


def num_chip(d, x, y, num, region, r=11):
    d.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RCOLOR[region])
    f = sans_b(12 if num < 10 else 11)
    s = str(num)
    tw = text_w(d, s, f)
    d.text((x + r - tw / 2, y + r - 7), s, font=f, fill=(255, 255, 255))


def region_counts():
    counts = {name: 0 for name, _ in REGIONS}
    for s in DRAWN:
        counts[s[1]] += 1
    for b in BRIEFS:
        counts[b[1]] += 1
    return counts


# ---------- drawn scenes (flat vector-style illustrations) ----------

def _sky(d, box, top, bot):
    x0, y0, x1, y1 = box
    steps = 24
    for i in range(steps):
        t = i / (steps - 1)
        c = tuple(int(top[k] + (bot[k] - top[k]) * t) for k in range(3))
        yy0 = y0 + (y1 - y0) * i // steps
        yy1 = y0 + (y1 - y0) * (i + 1) // steps + 1
        d.rectangle([x0, yy0, x1, yy1], fill=c)


def _flame(d, cx, cy, s):
    d.polygon([(cx, cy - s), (cx - s * 0.55, cy), (cx + s * 0.55, cy)], fill=(255, 120, 20))
    d.polygon([(cx, cy - s * 0.6), (cx - s * 0.3, cy), (cx + s * 0.3, cy)], fill=(255, 200, 40))


def ill_parade(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (30, 45, 80), (90, 110, 150))
    for i, bx in enumerate(range(x0 + 8, x1 - 10, 34)):
        bh = 34 + (i * 17) % 30
        d.rectangle([bx, y1 - bh, bx + 24, y1], fill=(20, 26, 48))
        for wy in range(y1 - bh + 6, y1 - 6, 9):
            d.rectangle([bx + 5, wy, bx + 9, wy + 4], fill=(255, 210, 90))
            d.rectangle([bx + 14, wy, bx + 18, wy + 4], fill=(255, 210, 90))
    cx, cy = (x0 + x1) // 2, y0 + 34
    d.ellipse([cx - 52, cy - 26, cx + 52, cy + 26], fill=(250, 248, 240))
    d.ellipse([cx - 22, cy - 8, cx - 10, cy + 4], fill=INK)
    d.ellipse([cx + 10, cy - 8, cx + 22, cy + 4], fill=INK)
    d.ellipse([cx - 7, cy + 8, cx + 7, cy + 17], fill=RED)
    d.line([(cx - 30, cy + 24), (cx - 40, y1 - 8)], fill=(220, 220, 220), width=2)
    d.line([(cx + 30, cy + 24), (cx + 40, y1 - 8)], fill=(220, 220, 220), width=2)
    for rx in range(x0 + 10, x1 - 6, 16):
        d.line([(rx, y0 + 4), (rx - 7, y0 + 22)], fill=(170, 195, 230), width=2)
    d.rectangle([x0, y1 - 20, x0 + 150, y1], fill=RED)
    d.text((x0 + 7, y1 - 16), "POSTPONED TO SATURDAY", font=sans_b(10), fill=(255, 255, 255))
    d.ellipse([x1 - 42, y1 - 34, x1 - 8, y1 - 2], fill=(240, 190, 40))
    d.text((x1 - 36, y1 - 25), "100", font=sans_b(13), fill=INK)


def ill_gulf(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (250, 214, 150), (240, 180, 110))
    d.rectangle([x0, y1 - 26, x1, y1], fill=(30, 90, 140))
    for wx in range(x0 + 6, x1 - 12, 22):
        d.arc([wx, y1 - 22, wx + 16, y1 - 10], 0, 180, fill=(140, 190, 230), width=2)
    tx = x0 + 40
    d.polygon([(tx, y1 - 34), (tx + 150, y1 - 34), (tx + 138, y1 - 22), (tx + 12, y1 - 22)], fill=(40, 40, 46))
    d.rectangle([tx + 18, y1 - 46, tx + 46, y1 - 34], fill=(200, 60, 50))
    d.rectangle([tx + 52, y1 - 46, tx + 80, y1 - 34], fill=(230, 140, 40))
    d.rectangle([tx + 86, y1 - 46, tx + 114, y1 - 34], fill=(90, 130, 180))
    d.rectangle([tx + 122, y1 - 56, tx + 140, y1 - 34], fill=(240, 240, 240))
    ex, ey = tx + 165, y1 - 40
    d.polygon([(ex, ey - 20), (ex + 6, ey - 6), (ex + 20, ey - 4), (ex + 8, ey + 4),
               (ex + 12, ey + 16), (ex, ey + 8), (ex - 12, ey + 16), (ex - 8, ey + 4),
               (ex - 20, ey - 4), (ex - 6, ey - 6)], fill=(255, 140, 20))
    d.ellipse([ex - 6, ey - 6, ex + 6, ey + 6], fill=(255, 220, 80))
    mx = x1 - 52
    d.ellipse([mx - 10, y1 - 40, mx + 10, y1 - 20], fill=(30, 30, 34))
    for dx, dy in [(-12, -8), (12, -8), (-12, 8), (12, 8), (0, -14), (0, 14)]:
        d.line([(mx, y1 - 30), (mx + dx, y1 - 30 + dy)], fill=(30, 30, 34), width=3)
    for rx in (x0 + 16, x0 + 30):
        d.rectangle([rx, y1 - 58, rx + 7, y1 - 26], fill=(120, 120, 126))
        d.ellipse([rx - 4, y1 - 72, rx + 14, y1 - 54], fill=(90, 90, 96))
    d.rectangle([x1 - 146, y0 + 6, x1 - 6, y0 + 24], fill=(255, 255, 255))
    d.text((x1 - 140, y0 + 10), "BRENT $94.71 · 01:37 GMT", font=sans_b(8), fill=INK)


def ill_india(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (46, 36, 60), (110, 70, 60))
    fx, fy = x0 + 34, y0 + 16
    d.rectangle([fx, fy, fx + 74, fy + 16], fill=(255, 140, 40))
    d.rectangle([fx, fy + 16, fx + 74, fy + 32], fill=(250, 248, 240))
    d.rectangle([fx, fy + 32, fx + 74, fy + 48], fill=(30, 140, 60))
    d.ellipse([fx + 29, fy + 19, fx + 45, fy + 35], outline=(30, 60, 160), width=2)
    cx = x1 - 62
    d.rectangle([cx - 13, y0 + 44, cx + 13, y1 - 14], fill=(250, 248, 240))
    _flame(d, cx, y0 + 44, 22)
    d.ellipse([cx - 34, y0 + 12, cx + 34, y0 + 52], outline=(255, 205, 90), width=2)
    for i in range(6):
        sx = x0 + 30 + i * 34
        d.rectangle([sx, y1 - 22, sx + 8, y1 - 8], fill=(250, 248, 240))
        _flame(d, sx + 4, y1 - 22, 9)
    d.rectangle([x0 + 120, y0 + 8, x0 + 208, y0 + 28], fill=INK)
    d.text((x0 + 130, y0 + 12), "18 YEARS", font=sans_b(12), fill=(255, 255, 255))


def ill_chess(d, box):
    x0, y0, x1, y1 = box
    h = y1 - y0
    d.rectangle(box, fill=(24, 52, 40))
    bx, by = x0 + 10, y0 + 5
    sq = max(6, (h - 10) // 4)
    for r in range(4):
        for c in range(6):
            col = (238, 220, 180) if (r + c) % 2 == 0 else (110, 84, 54)
            d.rectangle([bx + c * sq, by + r * sq, bx + (c + 1) * sq, by + (r + 1) * sq], fill=col)
    for px, py, col in [(1, 1, INK), (4, 0, INK), (2, 3, (250, 248, 240)), (5, 2, (250, 248, 240))]:
        d.ellipse([bx + px * sq + 2, by + py * sq + 2, bx + (px + 1) * sq - 2, by + (py + 1) * sq - 2], fill=col)
    kx0 = bx + 6 * sq + 12
    d.rectangle([kx0, y0 + 6, kx0 + 42, y0 + 6 + max(15, h - 28)], fill=(250, 248, 240))
    d.rectangle([kx0, y0 + 6, kx0 + 42, y0 + 6 + max(15, h - 28)], outline=INK, width=2)
    d.text((kx0 + 7, y0 + 9), "1:32", font=sans_b(11), fill=INK)
    d.text((kx0, y1 - 14), "GUKESH 1–1 SINDAROV", font=sans_b(9), fill=(255, 255, 255))
    d.rectangle([x1 - 62, y0 + 4, x1 - 4, y0 + 20], fill=RED)
    d.text((x1 - 55, y0 + 6), "GAME 3", font=sans_b(10), fill=(255, 255, 255))


def ill_kyiv(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (24, 30, 58), (70, 80, 110))
    bh = (y1 - y0) - 8
    d.rectangle([x0 + 14, y1 - bh, x0 + 110, y1], fill=(60, 64, 78))
    for wy in range(y1 - bh + 5, y1 - 6, 9):
        for wx in range(x0 + 22, x0 + 102, 14):
            d.rectangle([wx, wy, wx + 8, wy + 4], fill=(255, 210, 90))
    d.rectangle([x0 + 118, y1 - 22, x1 - 8, y1], fill=(80, 84, 96))
    d.text((x0 + 126, y1 - 17), "MALL", font=sans_b(10), fill=(255, 255, 255))
    for sx, sy in [(x1 - 24, y0 + 6), (x1 - 58, y0 + 3)]:
        d.line([(sx, sy), (x0 + 86, y1 - bh + 6)], fill=(255, 170, 60), width=3)
        d.ellipse([sx - 3, sy - 3, sx + 3, sy + 3], fill=(255, 220, 120))
    _flame(d, x0 + 92, y1 - bh + 8, 14)


def ill_tariff(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(238, 242, 248))
    cols = [(200, 60, 50), (240, 170, 40), (60, 130, 200), (70, 170, 90), (150, 90, 190)]
    for r in range(2):
        for c in range(4):
            fx = x0 + 10 + c * 23
            fy = y0 + 6 + r * 13
            d.rectangle([fx, fy, fx + 19, fy + 10], fill=cols[(r * 4 + c) % 5])
            d.rectangle([fx, fy, fx + 19, fy + 4], fill=(250, 248, 240))
    d.rectangle([x1 - 88, y0 + 4, x1 - 8, y0 + 30], outline=RED, width=3)
    d.text((x1 - 80, y0 + 7), "15–35%", font=sans_b(14), fill=RED)
    d.text((x1 - 76, y0 + 22), "PROPOSED", font=sans_b(7), fill=RED)


def ill_cairo(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (40, 36, 44), (120, 80, 60))
    d.rectangle([x0, y1 - 8, x1, y1], fill=(50, 50, 54))
    tx, ty = x0 + 22, y1 - 28
    d.rounded_rectangle([tx, ty, tx + 92, ty + 16], 8, fill=(200, 200, 205))
    d.rectangle([tx + 92, ty + 3, tx + 116, ty + 16], fill=(220, 120, 40))
    d.ellipse([tx + 12, ty + 13, tx + 24, ty + 25], fill=INK)
    d.ellipse([tx + 74, ty + 13, tx + 86, ty + 25], fill=INK)
    d.ellipse([tx + 98, ty + 13, tx + 110, ty + 25], fill=INK)
    for fx in (tx + 18, tx + 44, tx + 70, tx + 98):
        _flame(d, fx, ty + 1, 16)
    d.rectangle([x1 - 38, y0 + 4, x1 - 5, y0 + 28], fill=INK)
    d.text((x1 - 31, y0 + 8), "31", font=sans_b(15), fill=(255, 255, 255))
    d.text((x0 + 32, y0 + 4), "CAIRO RING ROAD", font=sans_b(8), fill=(255, 220, 120))


def ill_eu(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(30, 58, 120))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2 + 2
    ry = max(10, (y1 - y0) // 2 - 4)
    d.ellipse([cx - 60, cy - ry, cx + 60, cy + ry], fill=(238, 224, 180))
    d.ellipse([cx - 22, cy - 9, cx + 22, cy + 9], fill=(30, 58, 120))
    d.text((cx - 14, cy - 6), "EU 27", font=sans_b(11), fill=(255, 255, 255))
    import math
    for i in range(12):
        a = 2 * math.pi * i / 12
        sx, sy = cx + 44 * math.cos(a), cy + (ry - 4) * math.sin(a)
        d.ellipse([sx - 2, sy - 2, sx + 2, sy + 2], fill=(255, 205, 40))
    d.text((cx - 46, y1 - 13), "€45bn UKRAINE LOAN", font=sans_b(8), fill=(255, 220, 120))


def ill_mine(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (150, 170, 190), (200, 210, 200))
    d.polygon([(x0, y1), (x0 + 56, y0 + 14), (x0 + 112, y1)], fill=(110, 92, 70))
    d.polygon([(x0 + 66, y1), (x0 + 122, y0 + 18), (x1, y1)], fill=(130, 110, 82))
    d.rectangle([x0 + 40, y1 - 16, x0 + 142, y1], fill=(50, 110, 160))
    for wx in range(x0 + 46, x0 + 134, 16):
        d.arc([wx, y1 - 15, wx + 12, y1 - 7], 0, 180, fill=(150, 200, 235), width=2)
    d.rectangle([x0 + 80, y1 - 30, x0 + 102, y1 - 16], fill=(70, 60, 50))
    d.polygon([(x0 + 77, y1 - 30), (x0 + 91, y1 - 38), (x0 + 105, y1 - 30)], fill=(60, 50, 42))
    d.text((x0 + 32, y0 + 4), "13 DEAD · 13 TRAPPED", font=sans_b(9), fill=INK)


def ill_markets(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(244, 248, 244))
    base = y1 - 8
    scale = max(0.3, (y1 - y0 - 22) / 50)
    heights = [int(v * scale) for v in (18, 26, 22, 34, 30, 42, 38, 50)]
    for i, hgt in enumerate(heights):
        bx = x0 + 12 + i * 19
        col = (46, 140, 70) if i % 3 else (200, 70, 60)
        d.rectangle([bx, base - hgt, bx + 11, base], fill=col)
    pts = [(x0 + 12 + i * 19 + 5, base - hgt - 3) for i, hgt in enumerate(heights)]
    d.line(pts, fill=NAVY, width=2)
    d.text((x0 + 32, y0 + 3), "NIKKEI +1.6%", font=sans_b(10), fill=(30, 110, 50))
    d.text((x1 - 86, y0 + 3), "BTC $61,000+", font=sans_b(9), fill=INK)


def ill_wangfuk(d, box):
    x0, y0, x1, y1 = box
    _sky(d, box, (90, 90, 110), (160, 150, 140))
    tx = x0 + 30
    d.rectangle([tx, y0 + 12, tx + 56, y1 - 12], fill=(70, 70, 80))
    for wy in range(y0 + 20, y1 - 20, 12):
        for wx in (tx + 8, tx + 24, tx + 40):
            d.rectangle([wx, wy, wx + 9, wy + 7], fill=(40, 40, 48))
    for i in range(5):
        fx = x0 + 100 + i * 16
        d.line([(fx, y1 - 8), (fx, y1 - 22)], fill=(50, 120, 60), width=2)
        d.ellipse([fx - 5, y1 - 30, fx + 5, y1 - 20], fill=(240, 160, 180))
    d.rectangle([x1 - 92, y0 + 6, x1 - 6, y0 + 26], fill=INK)
    d.text((x1 - 84, y0 + 10), "168 LIVES · 1 YEAR", font=sans_b(9), fill=(255, 255, 255))


def ill_bok(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(240, 244, 250))
    bx = x0 + 14
    by = y0 + max(12, (y1 - y0) // 3)
    d.polygon([(bx, by), (bx + 40, by - 11), (bx + 80, by)], fill=(90, 100, 120))
    for i in range(4):
        cxp = bx + 9 + i * 18
        d.rectangle([cxp, by, cxp + 7, y1 - 8], fill=(180, 188, 200))
    d.rectangle([bx, y1 - 8, bx + 80, y1 - 4], fill=(90, 100, 120))
    d.line([(x1 - 64, y1 - 10), (x1 - 32, y0 + 16)], fill=(200, 50, 50), width=3)
    d.polygon([(x1 - 32, y0 + 16), (x1 - 43, y0 + 18), (x1 - 34, y0 + 28)], fill=(200, 50, 50))
    d.text((x1 - 84, y0 + 3), "3.25%", font=sans_b(15), fill=(200, 50, 50))


def ill_kim(d, box):
    x0, y0, x1, y1 = box
    d.rectangle(box, fill=(52, 44, 58))
    mx = x0 + 30
    d.polygon([(mx, y1 - 8), (mx + 9, y0 + 12), (mx + 18, y1 - 8)], fill=(210, 210, 216))
    d.polygon([(mx + 4, y0 + 20), (mx + 9, y0 + 11), (mx + 14, y0 + 20)], fill=RED)
    _flame(d, mx + 9, y1 - 6, 10)
    d.ellipse([x1 - 44, y0 + 6, x1 - 12, y0 + 38], fill=RED)
    import math
    scx, scy = x1 - 28, y0 + 22
    star = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rad = 9 if i % 2 == 0 else 4
        star.append((scx + rad * math.cos(ang), scy + rad * math.sin(ang)))
    d.polygon(star, fill=(255, 255, 255))
    d.text((x0 + 60, y0 + 6), "“ABSOLUTELY", font=sans_b(10), fill=(255, 255, 255))
    d.text((x0 + 60, y0 + 19), "INVIOLABLE”", font=sans_b(10), fill=(255, 255, 255))


ILLUS = {"parade": ill_parade, "gulf": ill_gulf, "india": ill_india, "chess": ill_chess,
         "kyiv": ill_kyiv, "tariff": ill_tariff, "cairo": ill_cairo, "eu": ill_eu,
         "mine": ill_mine, "markets": ill_markets, "wangfuk": ill_wangfuk, "bok": ill_bok,
         "kim": ill_kim}

# ---------- world map (simplified continents) ----------

CONTINENTS = [
    [(0.02, 0.22), (0.10, 0.12), (0.24, 0.10), (0.32, 0.16), (0.30, 0.30), (0.24, 0.38),
     (0.20, 0.48), (0.14, 0.44), (0.08, 0.36), (0.03, 0.30)],  # N America
    [(0.20, 0.52), (0.28, 0.50), (0.33, 0.58), (0.30, 0.74), (0.25, 0.88), (0.21, 0.76),
     (0.19, 0.62)],  # S America
    [(0.44, 0.14), (0.52, 0.10), (0.58, 0.16), (0.56, 0.26), (0.50, 0.28), (0.45, 0.24)],  # Europe
    [(0.46, 0.34), (0.56, 0.32), (0.60, 0.42), (0.57, 0.60), (0.52, 0.70), (0.48, 0.58),
     (0.45, 0.44)],  # Africa
    [(0.58, 0.12), (0.78, 0.08), (0.92, 0.14), (0.90, 0.30), (0.82, 0.38), (0.78, 0.52),
     (0.72, 0.44), (0.66, 0.52), (0.64, 0.40), (0.58, 0.30)],  # Asia
    [(0.80, 0.62), (0.92, 0.60), (0.95, 0.70), (0.88, 0.78), (0.81, 0.72)],  # Australia
]


def draw_map(d, box):
    x0, y0, x1, y1 = box
    w_, h_ = x1 - x0, y1 - y0
    d.rectangle(box, fill=(222, 232, 238))
    for poly in CONTINENTS:
        pts = [(x0 + px * w_, y0 + py * h_) for px, py in poly]
        d.polygon(pts, fill=(196, 208, 182), outline=(140, 150, 130))
    for num, region, _k, _h, _deck, _src, _b, _il, (px, py) in DRAWN:
        cx, cy = x0 + px * w_, y0 + py * h_
        r = 10
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RCOLOR[region],
                  outline=(255, 255, 255), width=1)
        f = sans_b(11 if num < 10 else 9)
        s = str(num)
        tw = text_w(d, s, f)
        d.text((cx - tw / 2, cy - 6), s, font=f, fill=(255, 255, 255))


# ---------- page layout ----------

def _card(d, box):
    d.rectangle(box, fill=CARD, outline=(190, 182, 160), width=1)


def _story_card(img, d, box, story, lead):
    num, region, kicker, headline, deck, source, bdg, illus, _xy = story
    x0, y0, x1, y1 = box
    _card(d, box)
    ill_h = 98 if lead else 36
    # draw the scene on its own canvas so it can never paint outside the card
    from PIL import Image, ImageDraw
    tmp = Image.new("RGB", (x1 - x0 - 2, ill_h), CARD)
    ILLUS[illus](ImageDraw.Draw(tmp), (0, 0, tmp.width, tmp.height))
    img.paste(tmp, (x0 + 1, y0 + 1))
    num_chip(d, x0 + 6, y0 + 6, num, region, r=12 if lead else 10)
    y = y0 + ill_h + 4
    d.text((x0 + 7, y), kicker, font=sans_b(8 if not lead else 9), fill=RCOLOR[region])
    y += 12 if lead else 10
    hf = serif_b(17 if lead else 13)
    y = draw_wrap(d, x0 + 7, y, headline, hf, (x1 - x0) - 14, INK,
                  leading=19 if lead else 14, max_lines=2)
    y += 1
    df = sans(11 if lead else 10)
    y = draw_wrap(d, x0 + 7, y, deck, df, (x1 - x0) - 14, (55, 52, 46),
                  leading=13 if lead else 11, max_lines=3 if lead else 2)
    sy = y1 - 16
    d.text((x0 + 7, sy), source, font=sans(8.5), fill=MUTED)
    bw = text_w(d, bdg, sans_b(9)) + 10
    badge(d, x1 - 7 - bw, sy - 1, bdg)


def _fit_line(d, s, f, max_w):
    if text_w(d, s, f) <= max_w:
        return s
    while s and text_w(d, s + "…", f) > max_w:
        s = s[:-1]
    return s + "…"


def render(out_path):
    from PIL import Image, ImageDraw
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    m = 14
    counts = region_counts()
    total = sum(counts.values())
    assert total == 49, total

    # masthead
    d.text((m, 6), "THE WORLD IN ONE DAY · EARLY EDITION", font=sans_b(10), fill=NAVY)
    right = "49 STORIES · 9 REGIONS · ONE DAY"
    d.text((W - m - text_w(d, right, sans_b(10)), 6), right, font=sans_b(10), fill=RED)
    title = "Thursday 26 November 2026"
    tf = serif_b(54)
    d.text(((W - text_w(d, title, tf)) / 2, 20), title, font=tf, fill=INK)
    sub = ("A nor'easter grounds New York's 100th Thanksgiving parade, a Gulf oil shock lifts Brent, "
           "and India marks 18 years since the 26/11 Mumbai attacks.")
    sy = 74
    for ln in wrap(d, sub, serif_i(14), W - 2 * m - 60):
        d.text(((W - text_w(d, ln, serif_i(14))) / 2, sy), ln, font=serif_i(14), fill=(70, 66, 58))
        sy += 16
    d.line([(m, sy + 2), (W - m, sy + 2)], fill=RULE, width=2)

    # stories / regions / sources band
    by = sy + 8
    band = [("49", "STORIES"), ("9", "REGIONS"), ("24", "SOURCES · 15 FIELDS")]
    bw3 = (W - 2 * m - 16) // 3
    for i, (n, lab) in enumerate(band):
        bx = m + i * (bw3 + 8)
        d.rectangle([bx, by, bx + bw3, by + 24], fill=CARD, outline=(190, 182, 160))
        nf = serif_b(19)
        d.text((bx + 12, by + 3), n, font=nf, fill=RED)
        d.text((bx + 12 + text_w(d, n, nf) + 6, by + 8), lab, font=sans_b(11), fill=INK)
    by += 30

    # region pills
    px = m
    for name, col in REGIONS:
        lab = f"{name} {counts[name]}"
        f = sans_b(9)
        pw = text_w(d, lab, f) + 14
        d.rectangle([px, by, px + pw, by + 17], fill=col)
        d.text((px + 7, by + 4), lab, font=f, fill=(255, 255, 255))
        px += pw + 5
    by += 21

    # timeline strip
    d.rectangle([m, by, W - m, by + 34], fill=(24, 24, 28))
    d.text((m + 8, by + 4), "THE DAY", font=sans_b(10), fill=(255, 220, 120))
    d.text((m + 8, by + 18), "IN UTC", font=sans_b(10), fill=(255, 220, 120))
    tw6 = (W - 2 * m - 84) // 6
    for i, (t, lab) in enumerate(TIMELINE):
        tx = m + 76 + i * tw6
        d.text((tx, by + 3), t, font=sans_b(10), fill=(255, 255, 255))
        draw_wrap(d, tx, by + 16, lab, sans(8.5), tw6 - 6, (210, 210, 215), leading=10, max_lines=2)
    by += 39

    # leads
    leads = DRAWN[:3]
    lw = (W - 2 * m - 16) // 3
    for i, s in enumerate(leads):
        x = m + i * (lw + 8)
        _story_card(img, d, (x, by, x + lw, by + 212), s, lead=True)
    by += 218

    # mediums: two rows of five
    meds = DRAWN[3:]
    mw = (W - 2 * m - 32) // 5
    for r in range(2):
        for c in range(5):
            s = meds[r * 5 + c]
            x = m + c * (mw + 8)
            _story_card(img, d, (x, by, x + mw, by + 116), s, lead=False)
        by += 122

    # stat band
    d.rectangle([m, by, W - m, by + 40], fill=NAVY)
    sw = (W - 2 * m) // 8
    for i, (n, lab) in enumerate(STATS):
        sx = m + i * sw + 6
        d.text((sx, by + 3), n, font=serif_b(16), fill=(255, 255, 255))
        draw_wrap(d, sx, by + 23, lab, sans(8), sw - 10, (190, 205, 225), leading=9, max_lines=2)
        if i:
            d.line([(m + i * sw, by + 5), (m + i * sw, by + 35)], fill=(90, 120, 160), width=1)
    by += 46

    # map + briefs
    map_w = 330
    d.text((m, by), "WHERE IT HAPPENED — PINS 1–13", font=sans_b(11), fill=INK)
    map_box = (m, by + 16, m + map_w, by + 172)
    draw_map(d, map_box)
    ly = by + 176
    d.text((m, ly), "Pins = drawn stories 1–13 · colour = region", font=sans(8.5), fill=MUTED)
    short = ["GLOBAL", "N.AM", "LATIN", "EUROPE", "MID-EAST", "AFRICA", "E.ASIA", "S/SE ASIA", "OCEANIA"]
    lx = m
    for idx, ((name, col), lab) in enumerate(zip(REGIONS, short)):
        if idx == 5:
            lx = m
            ly += 11
        d.rectangle([lx, ly + 13, lx + 7, ly + 20], fill=col)
        lx += 9
        d.text((lx, ly + 12), lab, font=sans(7.5), fill=MUTED)
        lx += text_w(d, lab, sans(7.5)) + 8

    bx0 = m + map_w + 12
    d.text((bx0, by), "AND ALSO — STORIES 14–49 · COLOUR = REGION", font=sans_b(11), fill=INK)
    col_w = (W - m - bx0 - 10) // 2
    bf = sans(11)
    row_h = 11
    half = (len(BRIEFS) + 1) // 2
    for ci in range(2):
        cx = bx0 + ci * (col_w + 10)
        chunk = BRIEFS[ci * half:(ci + 1) * half]
        yy = by + 17
        for num, region, head, src, letter in chunk:
            d.rectangle([cx, yy + 1, cx + 17, yy + 12], fill=RCOLOR[region])
            nf = sans_b(8.5)
            ns = str(num)
            d.text((cx + 8.5 - text_w(d, ns, nf) / 2, yy + 2), ns, font=nf, fill=(255, 255, 255))
            line = _fit_line(d, f"{head} — {src}", bf, col_w - 22)
            d.text((cx + 21, yy), line, font=bf, fill=INK)
            yy += row_h
    by += 208

    # date check
    d.rectangle([m, by, W - m, by + 80], fill=(253, 250, 240), outline=RED, width=1)
    d.rectangle([m, by, m + 92, by + 80], fill=RED)
    d.text((m + 10, by + 8), "DATE", font=sans_b(13), fill=(255, 255, 255))
    d.text((m + 10, by + 26), "CHECK", font=sans_b(13), fill=(255, 255, 255))
    draw_wrap(d, m + 102, by + 6, DATE_CHECK, sans(10), W - 2 * m - 112, INK, leading=12)
    by += 86

    # footer
    d.text((m, by), "HOW SURE: OFFICIAL = government or institution · CONFIRMED = wire or two sources · "
                    "REPORTED = one named outlet · CLAIM = one side's account",
           font=sans(9.5), fill=MUTED)
    d.text((m, by + 13), "THE WORLD IN ONE DAY · 26 NOV 2026 · 49 STORIES, 9 REGIONS · "
                         "Scenes are drawn illustrations, not photographs · times UTC · *SpaceX announced 25 Nov",
           font=sans_b(9.5), fill=INK)

    # pin spacing guard (centres >= 16px apart on the rendered map)
    mx0, my0, mx1, my1 = map_box
    pts = [(mx0 + s[8][0] * (mx1 - mx0), my0 + s[8][1] * (my1 - my0)) for s in DRAWN]
    for i in range(len(pts)):
        for j in range(i + 1, len(pts)):
            dx, dy = pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]
            assert (dx * dx + dy * dy) ** 0.5 >= 16, (i + 1, j + 1)

    img.save(out_path, format="PNG", optimize=True)
    return out_path


if __name__ == "__main__":
    out = os.environ.get("MAKEFUN_OUTPUT_DIR", ".")
    os.makedirs(out, exist_ok=True)
    p = render(os.path.join(out, "entry.png"))
    print(p, os.path.getsize(p))
