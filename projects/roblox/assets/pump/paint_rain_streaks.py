"""Paint RainStreaks_v4.png (256 x 512, transparent): white rain streaks for Night Shift's rain curtains (Beams).
Tiles vertically: streaks that run off the bottom continue at the top, so the scrolling never shows a seam.
The colour comes from the Beam (Color), so the streaks are plain white with soft alpha.
Usage: python paint_rain_streaks.py
"""
import os
import random

from PIL import Image, ImageDraw, ImageFilter

W, H = 256, 512
HERE = os.path.dirname(os.path.abspath(__file__))
rng = random.Random(21)


def streak(draw, x, y, length, width, alpha):
    # a drop streak: brightest in the middle, fading at both ends
    steps = max(2, int(length))
    for i in range(steps):
        t = i / steps
        a = int(alpha * (1 - abs(t - 0.5) * 2) ** 0.6)
        yy = (y + i) % H  # wrap: tiles vertically
        draw.line([(x, yy), (x + width - 1, yy)], fill=(255, 255, 255, a))


def main():
    img = Image.new("RGBA", (W, H), (255, 255, 255, 0))
    d = ImageDraw.Draw(img)
    # v4: DENSE. Earlier versions had ~90 streaks per tile and read as a few stray lines on the Beams.
    # Many thin, bright streaks on a short tile (Beam TextureLength ~12 studs) read as a downpour.
    # (A Beam keeps the image upright: x across the sheet, y along it, so streaks are painted vertical.)
    for _ in range(260):
        streak(d, rng.randrange(W - 2), rng.randrange(H), rng.uniform(25, 70), 2, rng.randint(110, 200))
    for _ in range(110):
        streak(d, rng.randrange(W - 3), rng.randrange(H), rng.uniform(50, 120), 3, rng.randint(170, 255))
    img = img.filter(ImageFilter.GaussianBlur(0.7))
    out = os.path.join(HERE, "RainStreaks_v4.png")
    img.save(out)
    print("saved", out)


if __name__ == "__main__":
    main()
