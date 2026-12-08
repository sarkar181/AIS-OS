"""Paint the 512 px colour texture for a Pinewood Mart bottle.

All 5 bottle drinks share Bottle.blend's mesh and UV layout, so only this texture changes.
Usage: python paint_bottle.py Cola          -> Cola_Color.png
       python paint_bottle.py OrangeSoda    -> OrangeSoda_Color.png

UV layout (y from the top of the image):
  label 0-174 | lower body 174-307 | upper body 307-420 | cap 420-481 | cap top + base discs 481-512
  x = 256 is the front of the bottle (faces the aisle). The seam is at x = 0 / 512 (the back).
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

S = 512
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = r"C:\Windows\Fonts"
WHITE = (255, 255, 255)
PLASTIC = (120, 128, 134)
CX = 256  # front of the bottle


def y_of(v):
    return round((1 - v) * S)


LABEL_TOP, LABEL_BOT = 0, y_of(0.66)
LIQUID_Y = y_of(0.18 + 0.22 * (19.3 - 16) / 5)  # liquid line, 2 cm below the neck


def text(d, s, size, y, font, fill, x=CX, spacing=0):
    """Centred text with optional letter spacing. Returns its width."""
    f = ImageFont.truetype(os.path.join(FONTS, font), size)
    w = d.textlength(s, font=f) + spacing * (len(s) - 1)
    pos = x - w / 2
    for ch in s:
        d.text((pos, y), ch, font=f, fill=fill)
        pos += d.textlength(ch, font=f) + spacing
    return w


def back_panel(d, ink):
    """Nutrition panel at the back; drawn twice so it wraps across the seam."""
    for px in (-46, S - 46):
        d.rectangle([px, 30, px + 92, 150], fill=WHITE)
        d.text((px + 8, 36), "NUTRITION FACTS", font=ImageFont.truetype(os.path.join(FONTS, "impact.ttf"), 12), fill=ink)
        for i, ly in enumerate(range(56, 146, 11)):
            d.line([px + 8, ly, px + 84 - (i % 3) * 14, ly], fill=(60, 60, 60), width=2)


def scuffs(d, rng, colour, count=40):
    for _ in range(count):
        x, y = rng.randrange(S), rng.randrange(LABEL_TOP + 12, LABEL_BOT - 12)
        d.line([x, y, x + rng.randrange(3, 9), y + rng.randrange(-2, 3)], fill=colour, width=1)


# ---------- labels: one function per drink, matching the Pinewood Mart Products canvas

def label_cola(d, rng):
    red = (200, 32, 43)
    d.rectangle([0, LABEL_TOP, S, LABEL_BOT], fill=red)
    d.rectangle([0, LABEL_TOP + 6, S, LABEL_TOP + 9], fill=WHITE)
    d.rectangle([0, LABEL_BOT - 10, S, LABEL_BOT - 7], fill=WHITE)
    d.polygon([(CX, 20), (CX - 17, 44), (CX - 8, 44), (CX - 22, 64), (CX + 22, 64), (CX + 8, 44), (CX + 17, 44)], fill=WHITE)
    d.rectangle([CX - 3, 64, CX + 3, 71], fill=WHITE)
    text(d, "PINEWOOD", 34, 76, "impact.ttf", WHITE, spacing=2)
    text(d, "COLA", 52, 108, "impact.ttf", WHITE, spacing=4)
    for sx in (128, 384):
        text(d, "500 ml", 18, 120, "impact.ttf", WHITE, x=sx)
        text(d, "REFRESHING", 13, 96, "impact.ttf", WHITE, x=sx)
    back_panel(d, (20, 20, 20))
    scuffs(d, rng, (220, 90, 96))


def label_orange(d, rng):
    cream, orange, ink, soft = (255, 248, 238), (240, 122, 18), (226, 100, 10), (245, 165, 74)
    d.rectangle([0, LABEL_TOP, S, LABEL_BOT], fill=cream)
    d.rectangle([0, LABEL_TOP, S, LABEL_TOP + 16], fill=orange)
    d.rectangle([0, LABEL_BOT - 16, S, LABEL_BOT], fill=orange)
    # bubble pattern all around the label (kept off the front lettering)
    for _ in range(70):
        x = rng.randrange(S)
        if abs(x - CX) < 90:
            continue
        y, r = rng.randrange(24, LABEL_BOT - 24), rng.choice([3, 4, 6, 8])
        d.ellipse([x - r, y - r, x + r, y + r], outline=soft, width=2)
    # orange slice
    cy = 46
    d.ellipse([CX - 24, cy - 24, CX + 24, cy + 24], fill=(243, 154, 30))
    d.ellipse([CX - 19, cy - 19, CX + 19, cy + 19], fill=(255, 197, 107))
    for a in range(0, 360, 45):
        import math
        d.line([CX, cy, CX + 19 * math.cos(math.radians(a)), cy + 19 * math.sin(math.radians(a))], fill=(243, 154, 30), width=2)
    text(d, "ORANGE", 36, 74, "ARLRDBD.TTF", ink)
    text(d, "FIZZ", 40, 112, "ARLRDBD.TTF", ink, spacing=6)
    for sx in (128, 384):
        text(d, "500 ml", 18, 118, "ARLRDBD.TTF", ink, x=sx)
    back_panel(d, (20, 20, 20))
    scuffs(d, rng, (232, 214, 196))


SPECS = {
    "Cola": dict(liquid=(42, 20, 12), line=(70, 40, 28), drops_wet=(84, 64, 56), cap=(200, 32, 43), cap_dark=(126, 15, 22),
                 bubbles=None, label=label_cola),
    "OrangeSoda": dict(liquid=(240, 122, 18), line=(196, 92, 10), drops_wet=(250, 170, 90), cap=(240, 122, 18), cap_dark=(168, 78, 8),
                       bubbles=(255, 214, 160), label=label_orange),
}


def paint(key):
    spec = SPECS[key]
    rng = random.Random(7)
    img = Image.new("RGB", (S, S), spec["liquid"])
    d = ImageDraw.Draw(img)

    # upper body: clear plastic above the liquid line
    d.rectangle([0, y_of(0.40), S, LIQUID_Y], fill=PLASTIC)
    d.line([0, LIQUID_Y, S, LIQUID_Y], fill=spec["line"], width=2)

    # fizz bubbles in the liquid (body rows only)
    if spec["bubbles"]:
        for _ in range(90):
            x = rng.randrange(S)
            y = rng.choice([rng.randrange(LABEL_BOT + 4, y_of(0.40)), rng.randrange(LIQUID_Y + 4, y_of(0.18))])
            r = rng.choice([1, 1, 2])
            d.ellipse([x - r, y - r, x + r, y + r], fill=spec["bubbles"])

    # light condensation on the upper bottle
    for _ in range(45):
        x, y = rng.randrange(S), rng.randrange(y_of(0.40), y_of(0.18))
        r = rng.choice([1, 1, 2])
        d.ellipse([x - r, y - r, x + r, y + r], fill=spec["drops_wet"] if y > LIQUID_Y else (150, 158, 164))

    spec["label"](d, rng)

    # cap side with ridges, darker lip strip
    d.rectangle([0, y_of(0.18), S, y_of(0.06)], fill=spec["cap"])
    for x in range(0, S, 8):
        d.line([x, y_of(0.18), x, y_of(0.075)], fill=spec["cap_dark"], width=2)
    d.rectangle([0, y_of(0.075), S, y_of(0.06)], fill=spec["cap_dark"])

    # cap top and base discs
    d.rectangle([0, y_of(0.06), S, S], fill=(30, 30, 30))
    for u, v, col in ((0.06, 0.03, spec["cap"]), (0.20, 0.03, spec["liquid"])):
        x, y, r = u * S, y_of(v), 0.032 * S
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)

    out = os.path.join(HERE, f"{key}_Color.png")
    img.save(out)
    return out


if __name__ == "__main__":
    for k in sys.argv[1:] or SPECS:
        print("saved", paint(k))
