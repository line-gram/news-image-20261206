#!/usr/bin/env python3
"""Draw the entry image for make.fun news-image-20261206.

A newspaper front page that sums up Sunday 6 December 2026 in one image:
masthead + dateline, one lead story, four more stories in a grid, and an
"also today" strip. Everything is drawn with Pillow from the headlines
researched on the day; no photo or artwork is copied in, so the image is
the author's own work and every word of it is legible by construction.
Run: python3 draw_image.py  (writes entry.png, 1024x1024, under 1 MiB)
"""

import textwrap
from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (253, 252, 247)   # off-white newsprint
INK = (17, 17, 17)
RED = (178, 34, 34)
NAVY = (27, 43, 74)
GREY = (110, 110, 105)
RULE = (60, 60, 60)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
SERIF_B = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning a list of lines that fit max_w."""
    lines, cur = [], ""
    for word in text.split():
        trial = f"{cur} {word}".strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_wrapped(draw, x, y, text, fnt, max_w, fill=INK, leading=None):
    """Draw wrapped text; return the y just below the last line."""
    lh = leading or int(fnt.size * 1.22)
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += lh
    return y


def star(draw, cx, cy, r, fill):
    """Five-point star centred on (cx, cy)."""
    import math
    pts = []
    for i in range(10):
        ang = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.42
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    draw.polygon(pts, fill=fill)


def flame(draw, x, y, s):
    """A simple flat flame in a box at (x, y) of size s."""
    draw.polygon([
        (x + 0.50 * s, y + 0.02 * s), (x + 0.78 * s, y + 0.30 * s),
        (x + 0.86 * s, y + 0.55 * s), (x + 0.72 * s, y + 0.86 * s),
        (x + 0.50 * s, y + 0.98 * s), (x + 0.28 * s, y + 0.86 * s),
        (x + 0.14 * s, y + 0.55 * s), (x + 0.22 * s, y + 0.30 * s),
    ], fill=(214, 69, 32))
    draw.polygon([
        (x + 0.50 * s, y + 0.38 * s), (x + 0.66 * s, y + 0.56 * s),
        (x + 0.68 * s, y + 0.74 * s), (x + 0.50 * s, y + 0.86 * s),
        (x + 0.32 * s, y + 0.74 * s), (x + 0.34 * s, y + 0.56 * s),
    ], fill=(242, 176, 44))


def jet(draw, x, y, s):
    """A flat jet silhouette flying right, in a box at (x, y) of size s."""
    # Fuselage: long tapered body, nose right.
    draw.polygon([
        (x + 0.04 * s, y + 0.46 * s), (x + 0.30 * s, y + 0.40 * s),
        (x + 0.82 * s, y + 0.44 * s), (x + 0.98 * s, y + 0.52 * s),
        (x + 0.82 * s, y + 0.60 * s), (x + 0.30 * s, y + 0.62 * s),
    ], fill=(40, 58, 86))
    # Tail fin.
    draw.polygon([(x + 0.10 * s, y + 0.46 * s), (x + 0.16 * s, y + 0.24 * s),
                  (x + 0.26 * s, y + 0.42 * s)], fill=(40, 58, 86))
    # Swept wing.
    draw.polygon([(x + 0.38 * s, y + 0.58 * s), (x + 0.58 * s, y + 0.58 * s),
                  (x + 0.44 * s, y + 0.80 * s), (x + 0.32 * s, y + 0.80 * s)],
                 fill=(40, 58, 86))
    # Sea below.
    draw.line([(x + 0.05 * s, y + 0.90 * s), (x + 0.95 * s, y + 0.90 * s)],
              fill=(120, 150, 190), width=5)


def mountain(draw, x, y, s):
    """Two flat mountains and a sun, in a box at (x, y) of size s."""
    draw.ellipse([x + 0.66 * s, y + 0.06 * s, x + 0.90 * s, y + 0.30 * s],
                 fill=(242, 176, 44))
    draw.polygon([(x + 0.02 * s, y + 0.96 * s), (x + 0.38 * s, y + 0.28 * s),
                  (x + 0.74 * s, y + 0.96 * s)], fill=(96, 84, 70))
    draw.polygon([(x + 0.38 * s, y + 0.28 * s), (x + 0.50 * s, y + 0.48 * s),
                  (x + 0.30 * s, y + 0.48 * s)], fill=(253, 252, 247))
    draw.polygon([(x + 0.42 * s, y + 0.96 * s), (x + 0.68 * s, y + 0.48 * s),
                  (x + 0.98 * s, y + 0.96 * s)], fill=(70, 60, 50))


def chart(draw, x, y, s):
    """A falling market line and a gold coin, in a box at (x, y) of size s."""
    pts = [(x + 0.06 * s, y + 0.28 * s), (x + 0.28 * s, y + 0.36 * s),
           (x + 0.48 * s, y + 0.30 * s), (x + 0.68 * s, y + 0.58 * s),
           (x + 0.94 * s, y + 0.88 * s)]
    draw.line(pts, fill=(178, 34, 34), width=7, joint="curve")
    draw.polygon([(x + 0.94 * s, y + 0.88 * s), (x + 0.86 * s, y + 0.88 * s),
                  (x + 0.94 * s, y + 0.76 * s)], fill=(178, 34, 34))
    draw.ellipse([x + 0.58 * s, y + 0.06 * s, x + 0.94 * s, y + 0.42 * s],
                 fill=(212, 160, 44), outline=(140, 100, 20), width=3)
    b = font(SANS_B, int(s * 0.26))
    draw.text((x + 0.76 * s, y + 0.24 * s), "B", font=b, fill=(255, 255, 255),
              anchor="mm")


def panel(draw, x, y, w, h, kicker, headline, body, icon=None):
    """One story panel: red kicker, serif headline, sans body, icon at right."""
    draw.rectangle([x, y, x + w, y + h], outline=RULE, width=2)
    tx = x + 16
    ty = y + 12
    tw = w - 32 - (132 if icon else 0)
    draw.text((tx, ty), kicker, font=font(SANS_B, 15), fill=RED)
    ty += 26
    ty = draw_wrapped(draw, tx, ty, headline, font(SERIF_B, 26), tw,
                      leading=30)
    ty += 4
    draw_wrapped(draw, tx, ty, body, font(SANS, 15), tw, fill=(50, 50, 50),
                 leading=19)
    if icon:
        ix, iy, s = x + w - 132, y + 14, 116
        draw.rectangle([ix, iy, ix + s, iy + s], fill=(238, 236, 228),
                       outline=RULE, width=1)
        icon(draw, ix, iy, s)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)
    mx = 34  # page margin

    # Masthead.
    mast = font(SERIF_B, 84)
    d.text((W // 2, 20), "THE WORLD", font=mast, fill=INK, anchor="ma")
    d.text((W // 2, 110), "IN ONE DAY", font=font(SERIF_B, 26), fill=INK,
           anchor="ma")
    d.line([(mx, 148), (W - mx, 148)], fill=INK, width=3)
    d.line([(mx, 154), (W - mx, 154)], fill=INK, width=1)
    d.text((W // 2, 164), "SUNDAY  6  DECEMBER  2026",
           font=font(SANS_B, 30), fill=RED, anchor="ma")
    d.text((W // 2, 202), "THE DAY'S NEWS IN ONE IMAGE  •  SIX STORIES THAT MATTERED",
           font=font(SANS, 15), fill=GREY, anchor="ma")
    d.line([(mx, 228), (W - mx, 228)], fill=INK, width=3)

    # Lead story: Fort Hood execution.
    ly, lh = 240, 200
    d.rectangle([mx, ly, W - mx, ly + lh], outline=RULE, width=2)
    d.text((mx + 16, ly + 12), "UNITED STATES  •  LEAD STORY",
           font=font(SANS_B, 15), fill=RED)
    draw_wrapped(d, mx + 16, ly + 42,
                 "First U.S. military execution in 65 years",
                 font(SERIF_B, 40), mx + 560, leading=46)
    draw_wrapped(d, mx + 16, ly + 134,
                 "Fort Hood gunman Nidal Hasan is put to death by firing "
                 "squad for the 2009 rampage that killed 13 — the Army's "
                 "first execution since the Second World War.",
                 font(SANS, 17), mx + 560, fill=(50, 50, 50), leading=21)
    # Lead illustration: navy block, star, "65 YEARS".
    ix, iy, iw, ih = W - mx - 296, ly + 12, 280, lh - 24
    d.rectangle([ix, iy, ix + iw, iy + ih], fill=NAVY)
    star(d, ix + iw // 2, iy + 46, 28, (253, 252, 247))
    d.text((ix + iw // 2, iy + 86), "65", font=font(SERIF_B, 60),
           fill=(253, 252, 247), anchor="ma")
    d.text((ix + iw // 2, iy + 146), "YEARS", font=font(SANS_B, 22),
           fill=(242, 176, 44), anchor="ma")

    # Four stories in a 2x2 grid.
    gy = 452
    gw, gh, gap = 468, 192, 14
    panel(d, mx, gy, gw, gh,
          "THE GULF  •  MIDDLE EAST",
          "F-16 down over the Strait of Hormuz",
          "U.S. jet crashes in the Gulf; the pilot is rescued by a drone "
          "boat as five oil tankers catch fire. Washington checks whether "
          "friendly fire downed it.",
          icon=jet)
    panel(d, mx + gw + gap, gy, gw, gh,
          "CHINA  •  DISASTER",
          "26 killed in China tunnel fire",
          "A blaze in an expressway tunnel in the east is the world's "
          "deadliest road-tunnel fire. The truck fire trapped drivers "
          "underground.",
          icon=flame)
    panel(d, mx, gy + gh + gap, gw, gh,
          "PAKISTAN  •  SOUTH ASIA",
          "8 dead in attack on Pakistan mine",
          "Militants storm Barrick's Reko Diq copper-gold mine; an "
          "Australian and two South Africans are among the dead, and "
          "eight hostages die in the rescue.",
          icon=mountain)
    panel(d, mx + gw + gap, gy + gh + gap, gw, gh,
          "MARKETS  •  TECH",
          "Bitcoin slips below $42,000",
          "The first time in three years. Nvidia delays its quarterly "
          "filing over internal-control lapses and reviews its Taiwan "
          "shipments.",
          icon=chart)

    # "Also today" strip.
    ay = gy + 2 * gh + gap + 14
    d.text((mx, ay), "ALSO TODAY", font=font(SANS_B, 17), fill=RED)
    d.line([(mx + 128, ay + 10), (W - mx, ay + 10)], fill=RULE, width=1)
    also = [
        "Trump defends his foreign policy in a Reagan Library speech.",
        "UK spy chief: over 600,000 Russian troops killed in Ukraine.",
        "Saudi coalition downs a missile aimed at Riyadh.",
    ]
    yy = ay + 26
    for line in also:
        d.text((mx, yy), "▪", font=font(SANS_B, 17), fill=RED)
        d.text((mx + 24, yy), line, font=font(SANS, 17), fill=INK)
        yy += 24

    # Footer.
    d.line([(mx, H - 34), (W - mx, H - 34)], fill=RULE, width=1)
    d.text((W // 2, H - 28),
           "Sources: Reuters, AP, AFP, The Straits Times, The Manila Times  •  Sunday 6 December 2026",
           font=font(SANS, 13), fill=GREY, anchor="ma")

    img.save("entry.png", optimize=True)
    print("wrote entry.png")


if __name__ == "__main__":
    main()
