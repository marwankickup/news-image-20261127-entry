#!/usr/bin/env python3
"""Draw 'The World on Friday' - a one-page newspaper front page summing
up the world news of Friday 27 November 2026 as a 1024x1024 PNG.

Everything is drawn with Pillow primitives: no photos, no network, no
randomness, so two runs produce byte-identical files.
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont

# --------------------------------------------------------------------------
# Page, colours, fonts
# --------------------------------------------------------------------------

PAGE = 1024
PAPER = (247, 243, 234)
CARD = (255, 253, 248)
INK = (24, 24, 24)
GREY = (98, 94, 86)
RULE = (24, 24, 24)
ACCENT = (146, 32, 24)

SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SANS = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
SANSB = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def text_w(d, s, f):
    return d.textlength(s, font=f)


def centred(d, cx, y, s, f, fill):
    d.text((cx - text_w(d, s, f) / 2, y), s, font=f, fill=fill)


def wrap(d, s, f, width):
    words = s.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if text_w(d, trial, f) <= width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(d, x, y, lines, f, fill, leading):
    for i, line in enumerate(lines):
        d.text((x, y + i * leading), line, font=f, fill=fill)


# --------------------------------------------------------------------------
# Pictograms (simple shapes, one per story)
# --------------------------------------------------------------------------

def pic_ship(d, x, y, w, h):
    # a cargo ship on waves, with a jet flying above it
    d.polygon([(x + 66, y + 12), (x + 108, y + 20), (x + 66, y + 28)],
              fill=(146, 32, 24))
    d.polygon([(x + 82, y + 6), (x + 92, y + 6), (x + 88, y + 20)],
              fill=(146, 32, 24))
    d.polygon([(x + 8, y + 58), (x + w - 8, y + 58), (x + w - 26, y + 86),
               (x + 26, y + 86)], fill=(52, 84, 122))
    d.rectangle([x + 42, y + 34, x + 76, y + 58], fill=(52, 84, 122))
    d.rectangle([x + 52, y + 22, x + 64, y + 34], fill=(52, 84, 122))
    for wy in (y + 96, y + 106):
        for k in range(4):
            d.arc([x + k * 30, wy - 6, x + k * 30 + 26, wy + 10],
                  start=180, end=360, fill=(52, 84, 122), width=3)


def pic_stars(d, x, y, w, h):
    # circle of stars around a euro sign
    import math
    cx, cy, r = x + w // 2, y + 52, 34
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=(31, 58, 130),
              width=3)
    for i in range(12):
        a = math.radians(i * 30 - 90)
        sx, sy = cx + r * math.cos(a), cy + r * math.sin(a)
        d.ellipse([sx - 4, sy - 4, sx + 4, sy + 4], fill=(232, 178, 44))
    d.text((cx - 13, cy - 22), "€", font=font(SANSB, 40), fill=(31, 58, 130))
    d.rectangle([x + 12, y + 108, x + w - 12, y + 112], fill=(31, 58, 130))


def pic_blast(d, x, y, w, h):
    # a building with a blast burst above it
    d.rectangle([x + 20, y + 52, x + w - 20, y + 108], fill=(110, 108, 100))
    for r in range(3):
        for c in range(4):
            d.rectangle([x + 30 + c * 22, y + 62 + r * 16,
                         x + 42 + c * 22, y + 74 + r * 16], fill=(247, 243, 234))
    cx, cy = x + w // 2, y + 30
    pts = []
    import math
    for i in range(16):
        a = math.radians(i * 22.5)
        rr = 26 if i % 2 == 0 else 12
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=(232, 178, 44), outline=(146, 32, 24))


def pic_village(d, x, y, w, h):
    # three houses and a warning triangle
    for i, hx in enumerate((x + 10, x + 44, x + 78)):
        d.rectangle([hx, y + 74, hx + 28, y + 104], fill=(122, 84, 52))
        d.polygon([(hx - 4, y + 74), (hx + 14, y + 56), (hx + 32, y + 74)],
                  fill=(146, 32, 24))
    cx, cy = x + w // 2, y + 26
    d.polygon([(cx, cy - 18), (cx + 20, cy + 14), (cx - 20, cy + 14)],
              fill=(232, 178, 44), outline=(24, 24, 24))
    d.text((cx - 2, cy - 10), "!", font=font(SANSB, 18), fill=(24, 24, 24))


def pic_storm(d, x, y, w, h):
    # a rain cloud with a lightning bolt
    d.ellipse([x + 14, y + 24, x + 54, y + 58], fill=(88, 96, 110))
    d.ellipse([x + 40, y + 12, x + 88, y + 58], fill=(88, 96, 110))
    d.ellipse([x + 70, y + 26, x + 106, y + 58], fill=(88, 96, 110))
    d.rectangle([x + 14, y + 48, x + 106, y + 60], fill=(88, 96, 110))
    for lx in (x + 22, x + 40):
        d.line([(lx, y + 70), (lx - 6, y + 88)], fill=(52, 84, 122), width=3)
    d.polygon([(x + 84, y + 66), (x + 100, y + 66), (x + 90, y + 88),
               (x + 104, y + 88), (x + 80, y + 112), (x + 92, y + 88),
               (x + 80, y + 88)], fill=(232, 178, 44))


def pic_globe(d, x, y, w, h):
    # a globe with three small flags
    cx, cy = x + w // 2, y + 56
    d.ellipse([cx - 42, cy - 42, cx + 42, cy + 42], outline=(52, 84, 122),
              width=3)
    d.ellipse([cx - 20, cy - 42, cx + 20, cy + 42], outline=(52, 84, 122),
              width=2)
    d.line([(cx - 42, cy), (cx + 42, cy)], fill=(52, 84, 122), width=2)
    d.arc([cx - 42, cy - 18, cx + 42, cy + 18], start=200, end=340,
          fill=(52, 84, 122), width=2)
    for i, col in enumerate(((200, 40, 40), (40, 120, 60), (40, 60, 160))):
        fx = x + 14 + i * 36
        d.line([(fx, y + 100), (fx, y + 118)], fill=(24, 24, 24), width=2)
        d.polygon([(fx, y + 100), (fx + 26, y + 104), (fx, y + 110)],
                  fill=col)


# --------------------------------------------------------------------------
# Stories
# --------------------------------------------------------------------------

STORIES = [
    {"kicker": "GULF OF OMAN",
     "head": "US warplane cripples blockade-runner",
     "body": ("US aircraft shot out the stern of the Palau-flagged Pacific "
              "Archer off Bandar Abbas. Propulsion disabled; crew safe. "
              "Iran vowed to break the blockade."),
     "pic": pic_ship},
    {"kicker": "EU SUMMIT",
     "head": "EU leaders fail to agree on Ukraine loan",
     "body": ("Leaders could not agree the bloc's budget or a €45bn loan for "
              "Ukraine in 2027. Twenty-four of 27 backed the loan. Talks "
              "resume in December."),
     "pic": pic_stars},
    {"kicker": "GAZA",
     "head": "Hamas chief's son survives dawn strike",
     "body": ("Izzeldeen al-Hayya, son of Hamas chief Khalil al-Hayya, "
              "survived an Israeli dawn airstrike on Friday. His "
              "sister-in-law was wounded; no one was killed."),
     "pic": pic_blast},
    {"kicker": "NIGERIA",
     "head": "Gunmen kill 17 villagers in Plateau",
     "body": ("At least 17 villagers were killed in Plateau State, central "
              "Nigeria, police confirmed on Friday."),
     "pic": pic_village},
    {"kicker": "US EAST COAST",
     "head": "Thanksgiving storm cuts power to 1m",
     "body": ("A storm knocked out power to nearly a million customers at "
              "its peak, with 70 mph winds and flight delays. Black Friday "
              "shoppers headed to malls."),
     "pic": pic_storm},
    {"kicker": "CPTPP",
     "head": "CPTPP opens talks with UAE, Indonesia, Philippines",
     "body": ("The Pacific Rim trade bloc agreed in Hanoi to start accession "
              "talks with the UAE, Indonesia and the Philippines."),
     "pic": pic_globe},
]


def draw_panel(d, px, py, pw, ph, story):
    d.rectangle([px, py, px + pw, py + ph], fill=CARD,
                outline=(24, 24, 24), width=2)
    d.rectangle([px, py, px + pw, py + 6], fill=ACCENT)
    d.text((px + 14, py + 12), story["kicker"], font=F_KICKER,
           fill=ACCENT)
    head_lines = wrap(d, story["head"], F_HEAD, pw - 28)
    draw_lines(d, px + 14, py + 36, head_lines[:2], F_HEAD, INK, 30)
    d.line([(px + 14, py + 100), (px + pw - 14, py + 100)], fill=(200, 194, 182),
           width=1)
    story["pic"](d, px + 14, py + 110, 118, ph - 120)
    body = wrap(d, story["body"], F_BODY, pw - 172)
    draw_lines(d, px + 146, py + 114, body[:5], F_BODY, INK, 22)


def build_image():
    global F_TITLE, F_DATE, F_KICKER, F_HEAD, F_BODY, F_FOOT
    F_TITLE = font(SERIF, 62)
    F_DATE = font(SANSB, 29)
    F_KICKER = font(SANSB, 19)
    F_HEAD = font(SANSB, 25)
    F_BODY = font(SANS, 18)
    F_FOOT = font(SANS, 13)

    img = Image.new("RGB", (PAGE, PAGE), PAPER)
    d = ImageDraw.Draw(img)
    cx = PAGE // 2

    # masthead
    d.rectangle([32, 22, PAGE - 32, 25], fill=RULE)
    d.rectangle([32, 29, PAGE - 32, 30], fill=RULE)
    centred(d, cx, 40, "The World on Friday", F_TITLE, INK)
    centred(d, cx, 116, "Six stories from around the globe, on one page",
            F_FOOT, GREY)
    # date band
    d.rectangle([32, 138, PAGE - 32, 184], fill=INK)
    centred(d, cx, 146, "FRIDAY, 27 NOVEMBER 2026", F_DATE, (255, 255, 255))

    # six panels, two columns by three rows
    margin, gap = 32, 16
    pw = (PAGE - 2 * margin - gap) // 2
    ph, vgap, top = 252, 14, 206
    for i, story in enumerate(STORIES):
        px = margin + (i % 2) * (pw + gap)
        py = top + (i // 2) * (ph + vgap)
        draw_panel(d, px, py, pw, ph, story)

    centred(d, cx, 998, "Drawn from reports by Reuters and AP", F_FOOT, GREY)
    return img


def main(argv):
    if len(argv) > 1:
        out_path = argv[1]
    else:
        out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
        out_path = os.path.join(out_dir, "entry.png")
    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)
    img = build_image()
    img.save(out_path, format="PNG")
    print("wrote %s (%d bytes)" % (out_path, os.path.getsize(out_path)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
