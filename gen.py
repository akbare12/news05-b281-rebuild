#!/usr/bin/env python3
"""Render the 5 Dec 2026 news page: inverted-contrast edition.

Layout is deliberately unlike the usual cream broadsheet: a bright
masthead, a dark maroon ALSO rail on the left, checkerboard dark/light
cards, a bright map low in the page and the KPI strip along the bottom.
31 numbered items, 13 of them pictured.
"""
from PIL import Image, ImageDraw, ImageFont

W = H = 1024
INK = (16, 22, 32)
PAPER = (247, 243, 232)
CREAM = (252, 248, 236)
RED = (190, 32, 38)
MAROON = (74, 18, 30)
AMBER = (250, 196, 64)
TEAL = (18, 110, 116)
SLATE = (38, 52, 70)
GREY = (92, 102, 116)
WHITE = (255, 255, 255)

SERIF_B = "/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf"
SERIF = "/usr/share/fonts/truetype/liberation/LiberationSerif-Regular.ttf"
SANS_B = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
SANS = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, width):
    lines, cur = [], ""
    for word in text.split():
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= width or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def text_block(draw, xy, text, fnt, fill, width, leading=None, max_lines=4):
    x, y = xy
    leading = leading or int(fnt.size * 1.16)
    for line in wrap(draw, text, fnt, width)[:max_lines]:
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def pill(draw, x, y, label):
    fnt = font(SANS_B, 10)
    w = int(draw.textlength(label, font=fnt)) + 14
    colour = {"CONFIRMED": (22, 128, 70), "REPORTED": (196, 116, 18),
              "CLAIM": (190, 32, 38), "WATCH": (70, 84, 160)}[label]
    draw.rounded_rectangle([x, y, x + w, y + 16], 8, fill=colour)
    draw.text((x + 7, y + 2), label, font=fnt, fill=WHITE)
    return w


def number_badge(draw, x, y, n, dark=True):
    draw.ellipse([x, y, x + 26, y + 26], fill=RED if dark else INK)
    fnt = font(SANS_B, 14 if n < 10 else 12)
    label = str(n)
    tw = draw.textlength(label, font=fnt)
    draw.text((x + (26 - tw) / 2, y + 4), label, font=fnt, fill=WHITE)


def skyline(draw, box, colour, seed=3):
    x0, y0, x1, y1 = box
    heights = [0.42, 0.62, 0.35, 0.78, 0.5, 0.68, 0.4, 0.58, 0.46, 0.72]
    bw = (x1 - x0) / len(heights)
    for i, frac in enumerate(heights):
        top = y1 - (y1 - y0) * frac * (0.8 + ((i * seed) % 5) / 14)
        draw.rectangle([x0 + i * bw, top, x0 + (i + 1) * bw - 2, y1],
                       fill=colour)
        for wy in range(int(top) + 6, int(y1) - 8, 13):
            if (i + wy) % 3:
                draw.rectangle([x0 + i * bw + 4, wy,
                                x0 + i * bw + 9, wy + 5], fill=AMBER)


def scene(draw, box, kind, bright):
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    top = (168, 208, 232) if bright else (24, 38, 66)
    bottom = (238, 226, 196) if bright else (86, 52, 62)
    for i in range(h):
        t = i / max(h - 1, 1)
        draw.line([x0, y0 + i, x1, y0 + i],
                  fill=tuple(int(top[c] + (bottom[c] - top[c]) * t)
                             for c in range(3)))
    cx, cy = (x0 + x1) // 2, (y0 + y1) // 2
    ground = y1 - max(10, h // 8)
    if kind == "ballot":
        skyline(draw, (x0, y0 + h // 3, x1, ground), (70, 92, 110))
        draw.rounded_rectangle([cx - 42, cy - 6, cx + 42, ground], 8,
                               fill=(240, 240, 236), outline=INK, width=3)
        draw.rectangle([cx - 30, cy - 2, cx + 30, cy + 6], fill=INK)
        for dx, col in ((-24, RED), (0, TEAL), (24, AMBER)):
            draw.ellipse([cx + dx - 10, cy - 34, cx + dx + 10, cy - 14],
                         fill=col, outline=WHITE, width=2)
        draw.text((cx - 20, cy + 16), "VOTE", font=font(SANS_B, 15),
                  fill=INK)
    elif kind == "barrage":
        skyline(draw, (x0, y0 + h // 4, x1, ground), (18, 24, 38))
        for i in range(7):
            sx = x0 + 18 + i * (w - 36) // 6
            draw.line([sx, y0 + 8, sx + 34, cy + 12], fill=AMBER, width=3)
            draw.ellipse([sx + 30, cy + 8, sx + 40, cy + 18], fill=RED)
        for i in range(5):
            dx = x0 + 30 + i * (w - 60) // 4
            draw.line([dx - 12, y0 + 22, dx + 12, y0 + 22], fill=WHITE,
                      width=3)
            draw.ellipse([dx - 4, y0 + 18, dx + 4, y0 + 26], fill=WHITE)
    elif kind == "courthouse":
        draw.rectangle([x0 + 24, cy + 2, x1 - 24, ground], fill=CREAM)
        draw.polygon([(x0 + 14, cy + 4), (cx, y0 + 14), (x1 - 14, cy + 4)],
                     fill=(120, 44, 40))
        for i in range(5):
            px = x0 + 40 + i * (w - 80) // 4
            draw.rectangle([px, cy + 12, px + 10, ground - 6], fill=GREY)
        draw.ellipse([cx - 24, y0 + 24, cx + 24, y0 + 72], fill=WHITE,
                     outline=INK, width=3)
        draw.line([cx, y0 + 48, cx, y0 + 32], fill=INK, width=3)
        draw.line([cx, y0 + 48, cx + 13, y0 + 48], fill=RED, width=3)
    elif kind == "shield":
        skyline(draw, (x0, y0 + h // 3, x1, ground), (44, 58, 76))
        draw.polygon([(cx, y0 + 12), (cx + 40, y0 + 28), (cx + 40, cy + 16),
                      (cx, ground - 4), (cx - 40, cy + 16),
                      (cx - 40, y0 + 28)], fill=TEAL, outline=WHITE)
        draw.line([x0 + 16, y0 + 14, cx - 8, cy], fill=AMBER, width=4)
        for r in (16, 10, 5):
            draw.ellipse([cx - 8 - r, cy - r, cx - 8 + r, cy + r],
                         outline=RED, width=3)
    elif kind == "jet":
        draw.ellipse([x0 + 16, ground - 16, x1 - 16, ground + 18],
                    fill=(30, 96, 140))
        draw.polygon([(cx - 58, cy + 8), (cx + 44, cy - 18),
                      (cx + 62, cy - 6), (cx + 6, cy + 8),
                      (cx + 20, cy + 30), (cx - 6, cy + 16),
                      (cx - 44, cy + 30)], fill=(210, 218, 226),
                     outline=INK)
        draw.line([cx - 58, cy + 8, x0 + 14, cy + 30], fill=WHITE, width=4)
        draw.ellipse([cx + 34, cy - 14, cx + 50, cy - 2], fill=TEAL)
    elif kind == "tunnel":
        draw.rectangle([x0 + 10, y0 + 14, x1 - 10, ground], fill=(96, 96, 104))
        draw.pieslice([cx - 58, cy - 34, cx + 58, ground + 40], 180, 360,
                      fill=(20, 18, 20))
        draw.rectangle([cx - 58, cy + 2, cx + 58, ground], fill=(20, 18, 20))
        for dx in (-34, -12, 12, 34):
            draw.polygon([(cx + dx, ground - 4), (cx + dx + 11, cy - 6),
                          (cx + dx + 22, ground - 4)], fill=(240, 110, 24))
            draw.polygon([(cx + dx + 6, ground - 4), (cx + dx + 11, cy + 8),
                          (cx + dx + 16, ground - 4)], fill=AMBER)
    elif kind == "mine":
        draw.polygon([(x0 + 8, ground), (cx - 30, y0 + 18),
                      (cx + 26, y0 + 34), (x1 - 8, ground)],
                     fill=(122, 88, 58))
        draw.polygon([(cx - 30, y0 + 18), (cx - 8, y0 + 40),
                      (cx + 26, y0 + 34)], fill=WHITE)
        draw.rectangle([cx - 26, ground - 34, cx + 26, ground], fill=INK)
        draw.line([x0 + 26, ground, cx, y0 + 30], fill=INK, width=3)
        draw.line([x1 - 26, ground, cx, y0 + 30], fill=INK, width=3)
        draw.ellipse([cx - 7, y0 + 24, cx + 7, y0 + 38], fill=AMBER)
    elif kind == "btc":
        pts = [(x0 + 16, y0 + 22), (x0 + w // 3, y0 + 34),
               (cx, cy - 6), (x0 + 2 * w // 3, cy + 16),
               (x1 - 18, ground - 8)]
        draw.line(pts, fill=RED, width=5)
        draw.polygon([(x1 - 18, ground - 8), (x1 - 38, ground - 12),
                      (x1 - 22, ground - 26)], fill=RED)
        r = min(30, h // 2 - 4)
        draw.ellipse([cx - r, cy - r - 4, cx + r, cy + r - 4], fill=AMBER,
                     outline=INK, width=3)
        draw.text((cx - 8, cy - r + 2), "B",
                  font=font(SANS_B, max(16, r)), fill=INK)
    elif kind == "power":
        skyline(draw, (x0, cy, x1, ground), (12, 16, 26))
        for px in (x0 + w // 4, cx, x1 - w // 4):
            draw.line([px, ground, px, y0 + 20], fill=(180, 190, 200),
                      width=4)
            draw.line([px - 22, y0 + 30, px + 22, y0 + 30],
                       fill=(180, 190, 200), width=3)
        draw.line([x0 + w // 4 - 22, y0 + 30, cx - 22, y0 + 44],
                  fill=AMBER, width=2)
        draw.line([cx + 22, y0 + 44, x1 - w // 4 + 22, y0 + 30],
                  fill=AMBER, width=2)
        draw.ellipse([x1 - 44, y0 + 10, x1 - 18, y0 + 36], fill=CREAM)
    elif kind == "forum":
        draw.rectangle([x0 + 22, cy + 6, x1 - 22, ground], fill=CREAM)
        draw.pieslice([cx - 52, y0 + 8, cx + 52, cy + 30], 180, 360,
                      fill=TEAL)
        draw.rectangle([cx - 3, y0 + 2, cx + 3, y0 + 22], fill=AMBER)
        for i in range(4):
            px = x0 + 38 + i * (w - 76) // 3
            draw.rectangle([px, cy + 8, px + 9, ground - 4], fill=GREY)
        draw.ellipse([cx - 34, ground - 20, cx + 34, ground - 4],
                      fill=(120, 44, 40))
    elif kind == "tanker":
        draw.rectangle([x0, ground - 6, x1, y1], fill=(24, 84, 128))
        draw.polygon([(x0 + 18, ground - 8), (x1 - 18, ground - 8),
                      (x1 - 36, ground + 8), (x0 + 36, ground + 8)],
                     fill=(40, 44, 52))
        draw.rectangle([x0 + 34, cy - 2, x1 - 52, ground - 8],
                       fill=(150, 60, 44))
        draw.rectangle([x1 - 52, cy - 22, x1 - 30, ground - 8], fill=WHITE)
        for dx in (-30, 0, 30):
            draw.polygon([(cx + dx, cy), (cx + dx + 10, y0 + 16),
                          (cx + dx + 20, cy)], fill=(240, 110, 24))
    elif kind == "plant":
        draw.rectangle([x0 + 26, cy + 10, cx + 6, ground], fill=(150, 158, 168))
        draw.polygon([(cx + 18, ground), (cx + 30, y0 + 30),
                      (cx + 58, y0 + 30), (cx + 66, ground)],
                     fill=(178, 186, 196))
        draw.ellipse([cx - 8, y0 + 4, cx + 36, y0 + 4 + h // 2],
                     fill=(240, 140, 40))
        draw.ellipse([cx + 2, y0 + 10, cx + 26, y0 + 6 + h // 3], fill=AMBER)
        draw.text((x0 + 34, cy + 18), "5", font=font(SANS_B, 22), fill=INK)
    else:  # protest flags
        skyline(draw, (x0, cy, x1, ground), (52, 64, 84))
        for i, col in enumerate((RED, AMBER, TEAL, WHITE, RED)):
            px = x0 + 26 + i * (w - 52) // 4
            draw.line([px, ground, px, y0 + 18], fill=WHITE, width=3)
            draw.polygon([(px, y0 + 18), (px + 30, y0 + 26),
                          (px, y0 + 36)], fill=col)
        for i in range(9):
            px = x0 + 20 + i * (w - 40) // 8
            draw.ellipse([px - 6, ground - 18, px + 6, ground - 6],
                         fill=(232, 196, 160))
    draw.rectangle([x0, y1 - 4, x1, y1], fill=INK)


HEROES = [
    (1, "AFRICA · VOTE", "Gambia votes with marbles",
     "Barrow seeks a 3rd term; 1.15M voters, 7 candidates.",
     "WHY: a rare marble ballot decides power.", "CONFIRMED", "ballot"),
    (2, "EUROPE · WAR", "Kyiv + Kaniv barrage",
     "123 drones, 25 cruise missiles overnight; 4 killed.",
     "WHY: the air war widens past the capital.", "CONFIRMED", "barrage"),
    (3, "AMERICAS · JUSTICE", "Fort Hood: 1pm CST",
     "Firing squad set; first US military execution since 1961.",
     "WHY: scheduled today — not yet carried out.", "CONFIRMED",
     "courthouse"),
]

CARDS = [
    (4, "MIDEAST", "Missile downed over Riyadh",
     "3rd night; Farasan pier hit.", "REPORTED", "shield"),
    (5, "HORMUZ", "US F-16 down off Oman",
     "Pilot rescued; cause disputed.", "CLAIM", "jet"),
    (6, "CHINA", "Fujian tunnel truck fire",
     "26 killed in the tunnel blaze.", "CONFIRMED", "tunnel"),
    (7, "PAKISTAN", "Reko Diq mine attacked",
     "5 killed; ~24–30 hostages.", "REPORTED", "mine"),
    (8, "MARKETS", "Bitcoin below $50k",
     "~$41–45k intraday range.", "REPORTED", "btc"),
    (9, "UKRAINE", "All-day power cuts",
     "Grid strikes darken homes.", "CONFIRMED", "power"),
    (10, "QATAR", "Doha Forum opens",
     "Iran/US stalemate; Araghchi.", "REPORTED", "forum"),
    (11, "HORMUZ", "Tankers hit off Fujairah",
     "Fires reported near the strait.", "REPORTED", "tanker"),
    (12, "RUSSIA", "Sarov explosion: 5 dead",
     "Radiation reported normal.", "REPORTED", "plant"),
    (13, "LEBANON", "Hezbollah protest push",
     "Qassem launches a campaign.", "REPORTED", "protest"),
]

ALSO = [
    (14, "Waltz named White House press secretary", "REPORTED"),
    (15, "Artex hackers claim; China denies it", "CLAIM"),
    (16, "Kaniv dam hit claim; traffic closed", "CLAIM"),
    (17, "Farasan pier hit, limited damage", "REPORTED"),
    (18, "Gambia: marbles, 7 names on ballot", "CONFIRMED"),
    (19, "Fort Hood: 2009 attack killed 13", "CONFIRMED"),
    (20, "Hormuz pilot rescued by drone boat", "REPORTED"),
    (21, "Reko Diq: 950+ people secured", "REPORTED"),
    (22, "Doha: Araghchi signals stalemate", "REPORTED"),
    (23, "BTC slide: quantum/AI fears cited", "REPORTED"),
    (24, "Kyiv barrage: 25 cruise missiles", "CONFIRMED"),
    (25, "WATCH Hormuz shipping after fires", "WATCH"),
    (26, "WATCH Ukraine grid repair crews", "WATCH"),
    (27, "WATCH Gambia marble count tonight", "WATCH"),
    (28, "WATCH Fort Hood 1pm CST hour", "WATCH"),
    (29, "WATCH Fujian tunnel cause inquiry", "WATCH"),
    (30, "WATCH Reko Diq hostage talks", "WATCH"),
    (31, "WATCH Bitcoin $41–45k range", "WATCH"),
]

KPI = [("1.15M", "Gambia voters"), ("123", "drones overnight"),
       ("4", "killed Kyiv/Kaniv"), ("26", "Fujian tunnel dead"),
       ("5+~30", "Reko Diq dead/hostages"), ("1961", "last US military\nexecution"),
       ("3rd", "night over Riyadh")]

# Simplified continent blobs in map-panel fractions, pins for stories 1-13.
LAND = [
    [(0.03, 0.28), (0.10, 0.15), (0.24, 0.10), (0.33, 0.18), (0.30, 0.32),
     (0.24, 0.42), (0.17, 0.47), (0.13, 0.40), (0.05, 0.38)],
    [(0.20, 0.54), (0.29, 0.50), (0.35, 0.62), (0.30, 0.84),
     (0.24, 0.88), (0.20, 0.70)],
    [(0.43, 0.24), (0.49, 0.13), (0.58, 0.15), (0.61, 0.27),
     (0.55, 0.37), (0.47, 0.36), (0.42, 0.31)],
    [(0.44, 0.44), (0.56, 0.40), (0.63, 0.50), (0.59, 0.70),
     (0.52, 0.82), (0.46, 0.64), (0.42, 0.52)],
    [(0.60, 0.18), (0.74, 0.09), (0.90, 0.12), (0.96, 0.28),
     (0.88, 0.44), (0.79, 0.52), (0.74, 0.42), (0.65, 0.44),
     (0.60, 0.32)],
    [(0.81, 0.64), (0.93, 0.61), (0.97, 0.73), (0.88, 0.82),
     (0.81, 0.76)],
]
PINS = {1: (0.43, 0.52), 2: (0.57, 0.23), 3: (0.17, 0.38), 4: (0.63, 0.51),
        5: (0.71, 0.36), 6: (0.88, 0.38), 7: (0.77, 0.33), 8: (0.36, 0.68),
        9: (0.53, 0.33), 10: (0.68, 0.46), 11: (0.74, 0.44),
        12: (0.68, 0.19), 13: (0.59, 0.42)}


def draw_map(draw, box):
    x0, y0, x1, y1 = box
    draw.rectangle(box, fill=(214, 232, 240))
    draw.rectangle([x0, y0, x1, y0 + 30], fill=INK)
    draw.text((x0 + 10, y0 + 6), "WHERE IT HAPPENED — pins = pictured 1–13",
              font=font(SANS_B, 13), fill=AMBER)
    mx0, my0, mx1, my1 = x0 + 8, y0 + 36, x1 - 8, y1 - 8
    for blob in LAND:
        pts = [(mx0 + fx * (mx1 - mx0), my0 + fy * (my1 - my0))
               for fx, fy in blob]
        draw.polygon(pts, fill=(96, 142, 96), outline=(52, 92, 60))
    for n, (fx, fy) in PINS.items():
        px, py = mx0 + fx * (mx1 - mx0), my0 + fy * (my1 - my0)
        draw.ellipse([px - 10, py - 10, px + 10, py + 10], fill=RED,
                     outline=WHITE, width=2)
        fnt = font(SANS_B, 11 if n < 10 else 9)
        label = str(n)
        draw.text((px - draw.textlength(label, font=fnt) / 2, py - 6),
                  label, font=fnt, fill=WHITE)


def render(path="entry.png"):
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)

    # Bright masthead (inverted from the usual dark one).
    d.rectangle([0, 0, W, 94], fill=PAPER)
    d.rectangle([0, 0, 14, 94], fill=RED)
    d.text((28, 8), "THE WORLD IN ONE PAGE · NEWS IMAGE",
           font=font(SANS_B, 14), fill=RED)
    d.text((26, 28), "Saturday 5 December 2026",
           font=font(SERIF_B, 46), fill=INK)
    d.rectangle([852, 10, 1012, 84], fill=INK)
    d.text((868, 18), "31 STORIES", font=font(SANS_B, 21), fill=AMBER)
    d.text((868, 46), "13 PICTURED", font=font(SANS_B, 17), fill=WHITE)
    d.rectangle([0, 94, W, 118], fill=RED)
    d.text((14, 99), "GAMBIA VOTES  •  KYIV BARRAGE  •  FORT HOOD 1PM CST"
           "  •  HORMUZ CLAIM  •  BTC BELOW $50K  •  REKO DIQ",
           font=font(SANS_B, 15), fill=WHITE)

    # ALSO rail first, on the left, dark maroon.
    d.rectangle([0, 118, 246, 896], fill=MAROON)
    d.rectangle([0, 118, 246, 152], fill=AMBER)
    d.text((12, 124), "ALSO TODAY + WATCH", font=font(SANS_B, 16), fill=INK)
    y = 158
    for n, title, status in ALSO:
        number_badge(d, 8, y + 2, n)
        lines = wrap(d, title, font(SANS_B, 12), 196)[:2]
        for i, line in enumerate(lines):
            d.text((42, y + i * 14), line, font=font(SANS_B, 12),
                   fill=WHITE)
        colour = {"CONFIRMED": (110, 230, 160), "REPORTED": AMBER,
                  "CLAIM": (255, 140, 140), "WATCH": (160, 190, 255)}[status]
        d.text((42, y + 28), status, font=font(SANS_B, 9), fill=colour)
        y += 41
        d.line([10, y - 3, 236, y - 3], fill=(120, 52, 66))

    # Heroes: bright panels on the dark body.
    hx, hy, hw, hh = 254, 126, 254, 248
    for i, (n, kicker, title, body, why, status, kind) in enumerate(HEROES):
        x = hx + i * (hw + 8)
        d.rectangle([x, hy, x + hw, hy + hh], fill=CREAM)
        scene(d, (x, hy, x + hw, hy + 106), kind, bright=(i != 1))
        number_badge(d, x + 8, hy + 8, n)
        d.text((x + 10, hy + 112), kicker, font=font(SANS_B, 11), fill=RED)
        text_block(d, (x + 10, hy + 128), title, font(SERIF_B, 21),
                   INK, hw - 20, leading=23, max_lines=2)
        text_block(d, (x + 10, hy + 178), body, font(SANS, 13),
                   (40, 48, 60), hw - 20, leading=16, max_lines=2)
        text_block(d, (x + 10, hy + hh - 34), why, font(SANS_B, 11),
                   TEAL, hw - 92, leading=13, max_lines=2)
        pill(d, x + hw - 86, hy + hh - 24, status)

    # Ten pictured cards, checkerboard light/dark.
    cx0, cy0, cw, ch = 254, 382, 149, 132
    for i, (n, kicker, title, body, status, kind) in enumerate(CARDS):
        col, row = i % 5, i // 5
        x = cx0 + col * (cw + 8)
        y = cy0 + row * (ch + 8)
        light = (i + row) % 2 == 0
        d.rectangle([x, y, x + cw, y + ch],
                    fill=CREAM if light else SLATE)
        scene(d, (x, y, x + cw, y + 50), kind, bright=not light)
        number_badge(d, x + 5, y + 5, n)
        fg = INK if light else WHITE
        sub = (52, 62, 76) if light else (204, 216, 230)
        d.text((x + 7, y + 55), kicker, font=font(SANS_B, 9),
               fill=RED if light else AMBER)
        pill(d, x + cw - 76, y + 53, status)
        yy = text_block(d, (x + 7, y + 73), title, font(SANS_B, 12), fg,
                        cw - 14, leading=14, max_lines=2)
        text_block(d, (x + 7, max(yy + 1, y + 102)), body,
                   font(SANS, 10), sub, cw - 14, leading=12, max_lines=2)

    # Bright map low-left of the main area; amber DATE CHECK beside it.
    draw_map(d, (254, 654, 650, 896))
    d.rectangle([658, 654, 1024, 896], fill=AMBER)
    d.rectangle([658, 654, 1024, 690], fill=INK)
    d.text((670, 662), "DATE CHECK", font=font(SANS_B, 20), fill=AMBER)
    d.text((670, 696), "4 Dec finals — left out of today's leads:",
           font=font(SANS_B, 14), fill=INK)
    lines = ["• Bolton: 6 months prison (4 Dec)",
             "• US jobs: −6,000 in Nov (4 Dec)",
             "• Tunisia migrants: 23 dead (4 Dec)"]
    yy = 722
    for line in lines:
        d.text((674, yy), line, font=font(SANS, 15), fill=INK)
        yy += 24
    yy = text_block(d, (670, yy + 6),
                    "CLAIM watch: the Hormuz F-16 cause and the Kaniv "
                    "dam hit are disputed / unconfirmed.",
                    font(SANS_B, 14), (120, 30, 20), 340, leading=18)
    text_block(d, (670, yy + 8),
               "Fort Hood is scheduled for 1pm CST — "
               "do not read it as already done.",
               font(SANS, 14), INK, 340, leading=18)

    # KPI strip along the bottom, bright.
    d.rectangle([0, 896, W, 966], fill=WHITE)
    d.rectangle([0, 896, 96, 966], fill=TEAL)
    d.text((10, 908), "DAY IN", font=font(SANS_B, 17), fill=WHITE)
    d.text((10, 930), "NUMBERS", font=font(SANS_B, 17), fill=AMBER)
    kw = (W - 96) / 7
    for i, (value, label) in enumerate(KPI):
        x = 96 + i * kw
        if i:
            d.line([x, 904, x, 958], fill=(200, 204, 210), width=2)
        fnt = font(SANS_B, 27 if len(value) <= 5 else 22)
        d.text((x + (kw - d.textlength(value, font=fnt)) / 2, 902),
               value, font=fnt, fill=INK)
        for j, line in enumerate(label.split("\n")):
            lf = font(SANS_B, 10)
            d.text((x + (kw - d.textlength(line, font=lf)) / 2,
                    934 + j * 12), line, font=lf, fill=RED)

    # Footer legend.
    d.rectangle([0, 966, W, H], fill=(8, 12, 20))
    d.text((14, 974), "Pills = CONFIRMED / REPORTED / CLAIM / WATCH"
           "   ·   Map pins match pictured stories 1–13"
           "   ·   WATCH = follow-up, not a new claim",
           font=font(SANS_B, 13), fill=WHITE)
    d.text((14, 996), "Two-source checked pool for Saturday 5 December "
           "2026 · Scheduled and disputed items are labelled as such.",
           font=font(SANS, 13), fill=(180, 194, 210))
    img.save(path)
    return path


if __name__ == "__main__":
    print(render())
