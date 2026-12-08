"""Paint PumpDecals_Color.png (1024 x 1024): the GASOLINE sign, the 87 octane plate and the PINEWOOD globe face.
All three share one texture so the decals are a single MeshPart in Roblox.
Atlas layout (pixels, origin top-left):
  sign  : x 0..1024,   y 0..180      (sign is 2.2 x 0.4 studs)
  plate : x 0..512,    y 240..900    (plate is 1.4 x 1.8 studs)
  globe : x 512..1024, y 300..812    (circle, r = 256 px)
Usage: python paint_pump_decals.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = r"C:\Windows\Fonts"
rng = random.Random(7)

CREAM = (226, 214, 182)
RED = (168, 38, 30)
RUST = [(120, 62, 30), (150, 82, 38), (96, 48, 26), (170, 100, 50)]

SIGN = (0, 0, 1024, 180)
PLATE = (0, 240, 512, 900)
GLOBE_C = (768, 556)
GLOBE_R = 256


def font(names, size):
    for n in names:
        p = os.path.join(FONTS, n)
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def grain(img, box, amount=14, count=40000):
    px = img.load()
    x0, y0, x1, y1 = box
    for _ in range(count):
        x, y = rng.randrange(x0, x1), rng.randrange(y0, y1)
        r, g, b = px[x, y][:3]
        v = rng.randint(-amount, amount)
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v)), 255)


def noise(w, h, octaves=(4, 8, 16, 32, 64, 128), seed=0):
    """Fractal value noise, 0..255 grayscale: several random grids blown up and summed."""
    r = random.Random(seed)
    acc = [0.0] * (w * h)
    total = 0.0
    amp = 1.0
    for o in octaves:
        small = Image.new("L", (o, max(1, int(o * h / w))))
        small.putdata([r.randrange(256) for _ in range(small.width * small.height)])
        big = list(small.resize((w, h), Image.BICUBIC).getdata())
        for i, v in enumerate(big):
            acc[i] += v * amp
        total += amp
        amp *= 0.55
    out = Image.new("L", (w, h))
    out.putdata([int(v / total) for v in acc])
    return out


def rust_spots(img, box, amount, seed):
    """Irregular rust patches: fractal noise, pushed toward the edges, cut with a soft threshold."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    n = noise(w, h, seed=seed).load()
    tone = noise(w, h, octaves=(8, 32, 96), seed=seed + 1).load()
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = layer.load()
    lo, hi = RUST[2], RUST[3]
    for y in range(h):
        for x in range(w):
            edge = min(x, y, w - 1 - x, h - 1 - y) / (0.5 * min(w, h))  # 0 at the edge, 1 in the middle
            v = n[x, y] / 255 + (1 - min(1.0, edge * 2.2)) * 0.35 + amount - 0.55
            a = max(0.0, min(1.0, (v - 0.5) * 9))
            if a > 0:
                t = tone[x, y] / 255
                c = tuple(int(lo[i] + (hi[i] - lo[i]) * t) for i in range(3))
                px[x, y] = c + (int(a * 235),)
    img.alpha_composite(layer, (x0, y0))


def grime(img, box, seed, strength=70):
    """Uneven dirt over everything: darker in blotches, so no surface looks freshly painted."""
    x0, y0, x1, y1 = box
    w, h = x1 - x0, y1 - y0
    n = noise(w, h, octaves=(3, 6, 12, 48), seed=seed)
    alpha = n.point(lambda v: max(0, min(255, (v - 110) * 2)) * strength // 255)
    layer = Image.new("RGBA", (w, h), (52, 38, 24, 255))
    layer.putalpha(alpha)
    img.alpha_composite(layer, (x0, y0))


def streaks(img, box, n):
    """Rust runs dripping down from the top edge and from holes."""
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x0, y0, x1, y1 = box
    for _ in range(n):
        x = rng.uniform(x0, x1)
        y = rng.uniform(y0, y0 + (y1 - y0) * 0.5)
        length = rng.uniform((y1 - y0) * 0.2, (y1 - y0) * 0.8)
        w = rng.uniform(2, 6)
        d.line([x, y, x + rng.uniform(-4, 4), y + length], fill=rng.choice(RUST) + (rng.randint(50, 110),), width=int(w))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(3)))


def clip_to(img, base, box):
    """Keep only what lies inside box (so rust from one decal never bleeds into another)."""
    out = base.copy()
    out.paste(img.crop(box), box[:2])
    return out


def paint_sign(img):
    x0, y0, x1, y1 = SIGN
    d = ImageDraw.Draw(img)
    d.rectangle(SIGN, fill=CREAM + (255,))
    d.rectangle([x0 + 10, y0 + 10, x1 - 10, y1 - 10], outline=RED + (255,), width=12)
    f = font(["impact.ttf", "arialbd.ttf"], 124)
    text = "GASOLINE"
    tw = d.textlength(text, font=f)
    d.text(((x0 + x1 - tw) / 2, y0 + 18), text, font=f, fill=RED + (255,))
    grain(img, SIGN)
    grime(img, SIGN, 11)
    rust_spots(img, SIGN, 0.42, 12)
    streaks(img, SIGN, 10)


def paint_plate(img):
    x0, y0, x1, y1 = PLATE
    d = ImageDraw.Draw(img)
    d.rectangle(PLATE, fill=CREAM + (255,))
    d.rectangle([x0 + 14, y0 + 14, x1 - 14, y1 - 14], outline=RED + (255,), width=10)
    small = font(["arialbd.ttf"], 46)
    big = font(["impact.ttf", "arialbd.ttf"], 330)
    for text, f, y in (("REGULAR", small, y0 + 50), ("87", big, y0 + 130), ("OCTANE", small, y1 - 120)):
        tw = d.textlength(text, font=f)
        d.text(((x0 + x1 - tw) / 2, y), text, font=f, fill=RED + (255,))
    # four rusty screw heads
    for sx, sy in ((x0 + 40, y0 + 40), (x1 - 40, y0 + 40), (x0 + 40, y1 - 40), (x1 - 40, y1 - 40)):
        d.ellipse([sx - 12, sy - 12, sx + 12, sy + 12], fill=(90, 70, 52, 255))
    grain(img, PLATE)
    grime(img, PLATE, 21)
    rust_spots(img, PLATE, 0.45, 22)
    streaks(img, PLATE, 16)


def paint_globe(img):
    cx, cy = GLOBE_C
    r = GLOBE_R
    box = (cx - r, cy - r, cx + r, cy + r)
    d = ImageDraw.Draw(img)
    d.ellipse(box, fill=(214, 204, 172, 255))
    d.ellipse([cx - r + 30, cy - r + 30, cx + r - 30, cy + r - 30], outline=RED + (200,), width=16)
    f = font(["impact.ttf", "arialbd.ttf"], 92)
    text = "PINEWOOD"
    tw = d.textlength(text, font=f)
    d.text((cx - tw / 2, cy - 56), text, font=f, fill=(150, 44, 36, 190))
    grain(img, box, 18)
    grime(img, box, 31, 55)
    rust_spots(img, box, 0.30, 32)
    # faded centre: years of sun on the glass
    fade = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(fade).ellipse([cx - 120, cy - 150, cx + 90, cy + 40], fill=(240, 232, 210, 70))
    img.alpha_composite(fade.filter(ImageFilter.GaussianBlur(40)))


def main():
    base = Image.new("RGBA", (1024, 1024), (60, 40, 30, 255))
    out = base.copy()
    for paint, box in ((paint_sign, SIGN), (paint_plate, PLATE), (paint_globe, (GLOBE_C[0] - GLOBE_R, GLOBE_C[1] - GLOBE_R, GLOBE_C[0] + GLOBE_R, GLOBE_C[1] + GLOBE_R))):
        layer = base.copy()
        paint(layer)
        out = clip_to(layer, out, box)
    path = os.path.join(HERE, "PumpDecals_Color.png")
    out.convert("RGB").save(path)
    print("saved", path)


if __name__ == "__main__":
    main()
