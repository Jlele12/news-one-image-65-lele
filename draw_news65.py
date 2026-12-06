#!/usr/bin/env python3
"""Deterministic one-image summary of the world's news of Sunday 6 December 2026.

Draws a light newspaper front page at 2048x2048 with Pillow, downscales to
1024x1024 with LANCZOS, writes /output/entry.png. No randomness, no network,
no clock: two runs are byte-identical.
"""
import os
import sys
from PIL import Image, ImageDraw, ImageFont

OUT = os.path.join(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"), "entry.png")
CANVAS = 2048
FINAL = 1024

BG = (246, 242, 232)       # newsprint cream
PANEL = (255, 253, 247)    # card paper
RULE = (60, 56, 50)        # dark rule ink
ACCENT = (178, 24, 24)     # masthead red
INK = (28, 26, 22)         # headline black
SUB = (92, 88, 80)         # muted grey
CHIP = (28, 26, 22)        # source chip bg
CHIPTXT = (246, 242, 232)

FONT_DIRS = [
    "/usr/share/fonts/truetype/dejavu/",
    "/usr/share/fonts/dejavu/",
]

def font(name, size):
    for d in FONT_DIRS:
        p = os.path.join(d, name)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()

def load_fonts():
    return {
        "mast": font("DejaVuSerif-Bold.ttf", 118),
        "date": font("DejaVuSans.ttf", 40),
        "lead": font("DejaVuSerif-Bold.ttf", 66),
        "head": font("DejaVuSerif-Bold.ttf", 44),
        "body": font("DejaVuSans.ttf", 33),
        "small": font("DejaVuSans.ttf", 28),
        "chip": font("DejaVuSans-Bold.ttf", 26),
        "kicker": font("DejaVuSans-Bold.ttf", 32),
    }

def wrap(d, text, f, width):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=f) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines

def chip(d, x, y, text, f, pad_x=18, pad_y=10):
    w = d.textlength(text, font=f)
    h = f.size
    d.rounded_rectangle([x, y, x + w + 2 * pad_x, y + h + 2 * pad_y],
                        radius=10, fill=CHIP)
    d.text((x + pad_x, y + pad_y), text, font=f, fill=CHIPTXT)
    return y + h + 2 * pad_y

def main():
    f = load_fonts()
    im = Image.new("RGB", (CANVAS, CANVAS), BG)
    d = ImageDraw.Draw(im)
    m = 100  # page margin

    # ---- masthead ----
    y = 64
    d.line([m, y, CANVAS - m, y], fill=RULE, width=6); y += 26
    name = "THE WORLD IN ONE PAGE"
    d.text(((CANVAS - d.textlength(name, font=f["mast"])) / 2, y),
           name, font=f["mast"], fill=INK)
    y += 150
    date_line = "SUNDAY, 6 DECEMBER 2026  \u00b7  WORLD EDITION  \u00b7  EVERY STORY SOURCED AND DATED"
    d.text(((CANVAS - d.textlength(date_line, font=f["date"])) / 2, y),
           date_line, font=f["date"], fill=ACCENT)
    y += 70
    d.line([m, y, CANVAS - m, y], fill=RULE, width=6)
    d.line([m, y + 14, CANVAS - m, y + 14], fill=RULE, width=2)
    y += 54

    # ---- lead story, full width ----
    lw = CANVAS - 2 * m
    lead_head = "RUSSIA WON'T WEIGH A UKRAINE PEACE DEAL UNTIL SPRING, CIA CHIEF SAYS"
    lead_body = ("Moscow is unlikely to consider a deal to end the war with Ukraine before "
                 "the spring, the CIA's director says, ruling out talks through the winter.")
    y = chip(d, m, y, "LEAD STORY  \u00b7  REUTERS", f["kicker"]) + 26
    hy = y
    for line in wrap(d, lead_head, f["lead"], lw):
        d.text((m, hy), line, font=f["lead"], fill=INK)
        hy += 88
    hy += 18
    for line in wrap(d, lead_body, f["body"], lw - 40):
        d.text((m, hy), line, font=f["body"], fill=SUB)
        hy += 48
    d.text((m, hy + 10), "Source: Reuters  \u00b7  6 December 2026", font=f["small"], fill=ACCENT)
    y = hy + 62
    d.line([m, y, CANVAS - m, y], fill=RULE, width=3)
    y += 46

    # ---- story cards, 3x2 grid ----
    stories = [
        ("EUROPE", "MI6 CHIEF WARNS OF AI-BOOSTED RUSSIAN LIES",
         "AI-amplified disinformation aims to sway key European elections, spy chief Blaise Metreweli says.",
         "Sky News"),
        ("UNITED STATES", "PENTAGON SEEKS $1.5 TRILLION WEAPONS BOOST",
         "Defence chief calls $1.5 trillion the bare minimum to rebuild America's weapons stockpile.",
         "SCMP / Reuters"),
        ("VENEZUELA", "STONES THROWN AT MACHADO'S CONVOY",
         "Opposition leader Mar\u00eda Corina Machado's convoy was targeted with stones and bottles.",
         "Reuters"),
        ("PORTUGAL", "FLASH FLOODS HIT THE AZORES",
         "Cars are swept away as torrential rain floods Portugal's island archipelago.",
         "Al Jazeera"),
        ("UNITED STATES", "MANGIONE SAYS: I AM NOT A HERO",
         "Apologising in court before sentencing for the UnitedHealthcare CEO's killing.",
         "Times of India"),
        ("AUSTRALIA", "BONDI ATTACK ANNIVERSARY MOURNED",
         "One year on, PM Albanese calls it a \u201cvery difficult\u201d day for Jewish Australians.",
         "Reuters"),
    ]
    gx, gy = m, y
    gw = CANVAS - 2 * m
    gap = 36
    cw = (gw - 2 * gap) // 3
    ch = 500
    for i, (tag, head, body, src) in enumerate(stories):
        row, col = divmod(i, 3)
        x0 = gx + col * (cw + gap)
        y0 = gy + row * (ch + gap)
        x1, y1 = x0 + cw, y0 + ch
        d.rectangle([x0, y0, x1, y1], fill=PANEL, outline=RULE, width=4)
        # double rule at card top, newspaper style
        d.line([x0 + 24, y0 + 26, x1 - 24, y0 + 26], fill=ACCENT, width=6)
        ty = y0 + 52
        d.text((x0 + 24, ty), tag, font=f["chip"], fill=ACCENT)
        ty += 52
        hy = ty
        for line in wrap(d, head, f["head"], cw - 48):
            d.text((x0 + 24, hy), line, font=f["head"], fill=INK)
            hy += 60
        hy += 14
        by = max(hy, y0 + 300)
        for line in wrap(d, body, f["body"], cw - 48):
            d.text((x0 + 24, by), line, font=f["body"], fill=SUB)
            by += 46
        d.text((x0 + 24, y1 - 66), "Source: " + src + "  \u00b7  6 Dec 2026",
               font=f["small"], fill=ACCENT)

    y = gy + 2 * ch + gap + 44
    d.line([m, y, CANVAS - m, y], fill=RULE, width=3)
    foot = ("ALL REPORTS FIRST PUBLISHED SUNDAY 6 DECEMBER 2026 (UTC)  \u00b7  DRAWN WITHOUT NETWORK OR RANDOMNESS")
    d.text(((CANVAS - d.textlength(foot, font=f["small"])) / 2, y + 26),
           foot, font=f["small"], fill=SUB)

    im = im.resize((FINAL, FINAL), Image.LANCZOS)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    im.save(OUT, "PNG", optimize=True)
    print("wrote", OUT)

if __name__ == "__main__":
    main()
