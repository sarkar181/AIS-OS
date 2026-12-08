"""Paint NoticeBoard_Color.png (1024 x 614) for the Pinewood Mart back wall.
Board in game: 6 x 3.6 studs, so 1 stud ~ 170 px. Everything is fictional: names, 555 numbers.
Usage: python paint_notice_board.py
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1024, 614
HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = r"C:\Windows\Fonts"
rng = random.Random(11)


def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


def cork():
    img = Image.new("RGB", (W, H), (168, 120, 72))
    px = img.load()
    for _ in range(26000):
        x, y = rng.randrange(W), rng.randrange(H)
        v = rng.randint(-38, 30)
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v // 2)))
    return img.filter(ImageFilter.GaussianBlur(0.6))


def paper(size, colour=(242, 238, 226)):
    """A sheet with slight yellowing at the edges."""
    w, h = size
    p = Image.new("RGBA", (w, h), colour + (255,))
    d = ImageDraw.Draw(p)
    for i in range(6):
        d.rectangle([i, i, w - 1 - i, h - 1 - i], outline=tuple(max(0, c - 18 + i * 3) for c in colour) + (255,))
    return p, d


def pin(base, x, y, colour):
    d = ImageDraw.Draw(base)
    d.ellipse([x - 9, y - 9 + 3, x + 9, y + 9 + 3], fill=(60, 40, 25))  # shadow
    d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=colour)
    d.ellipse([x - 4, y - 6, x + 1, y - 1], fill=(255, 255, 255))


def place(base, sheet, x, y, angle, pin_colour):
    rot = sheet.rotate(angle, resample=Image.BICUBIC, expand=True)
    shadow = Image.new("RGBA", rot.size, (0, 0, 0, 0))
    shadow.paste((40, 25, 15, 110), mask=rot.split()[3])
    base.paste(shadow, (x + 6, y + 7), shadow)
    base.paste(rot, (x, y), rot)
    pin(base, x + rot.size[0] // 2, y + 14, pin_colour)


def centred(d, text, y, f, w, fill):
    d.text(((w - d.textlength(text, font=f)) / 2, y), text, font=f, fill=fill)


def missing(name, line1, line2, w=210, h=300):
    p, d = paper((w, h))
    centred(d, "MISSING", 12, font("impact.ttf", 48), w, (178, 24, 24))
    d.rectangle([40, 72, w - 40, 196], fill=(150, 150, 146))  # faded photo
    d.ellipse([w / 2 - 24, 92, w / 2 + 24, 140], fill=(96, 96, 92))
    d.rounded_rectangle([w / 2 - 46, 140, w / 2 + 46, 200], radius=24, fill=(96, 96, 92))
    d.rectangle([40, 72, w - 40, 196], outline=(70, 70, 70), width=2)
    centred(d, name, 206, font("arialbd.ttf", 19), w, (25, 25, 25))
    centred(d, line1, 234, font("arial.ttf", 14), w, (40, 40, 40))
    centred(d, line2, 254, font("arial.ttf", 14), w, (40, 40, 40))
    centred(d, "CALL 555-0179", 276, font("arialbd.ttf", 14), w, (25, 25, 25))
    return p


def lost_dog(w=190, h=250):
    p, d = paper((w, h), (250, 236, 120))
    centred(d, "LOST DOG", 10, font("impact.ttf", 40), w, (30, 30, 30))
    # dog silhouette
    c = (60, 50, 40)
    d.ellipse([52, 92, 140, 134], fill=c)          # body
    d.ellipse([122, 70, 156, 102], fill=c)         # head
    d.polygon([(128, 72), (134, 56), (142, 74)], fill=c)  # ear
    for lx in (60, 76, 116, 130):
        d.rectangle([lx, 124, lx + 8, 152], fill=c)
    d.line([54, 104, 34, 88], fill=c, width=6)     # tail
    centred(d, '"BISCUIT"', 160, font("arialbd.ttf", 20), w, (30, 30, 30))
    centred(d, "Ran off near the pumps", 186, font("arial.ttf", 13), w, (40, 40, 40))
    # tear-off tabs, two already taken
    for i in range(7):
        x = 8 + i * 25
        if i in (2, 5):
            continue
        d.rectangle([x, 210, x + 20, h - 6], outline=(120, 110, 60))
        tab = Image.new("RGBA", (34, 18), (0, 0, 0, 0))
        ImageDraw.Draw(tab).text((0, 0), "555-0142", font=font("arial.ttf", 8), fill=(40, 40, 40))
        tab = tab.rotate(90, expand=True)
        p.paste(tab, (x + 3, 212), tab)
    return p


def rota(w=250, h=270):
    p, d = paper((w, h), (248, 248, 244))
    d.text((14, 10), "NIGHT SHIFT ROTA", font=font("arialbd.ttf", 20), fill=(20, 20, 20))
    d.text((14, 34), "10 PM - 6 AM", font=font("arial.ttf", 13), fill=(70, 70, 70))
    rows = [("MON", "Dale"), ("TUE", "Rosa"), ("WED", "Dale"), ("THU", "Kevin"),
            ("FRI", "Rosa"), ("SAT", "Kevin"), ("SUN", "NEW HIRE")]
    hand = font("Inkfree.ttf", 22)
    for i, (day, who) in enumerate(rows):
        y = 60 + i * 28
        d.line([12, y + 26, w - 12, y + 26], fill=(190, 190, 200))
        d.text((16, y + 4), day, font=font("arialbd.ttf", 15), fill=(30, 30, 30))
        d.text((80, y), who, font=hand, fill=(30, 40, 120))
        if who != "NEW HIRE":
            tw = d.textlength(who, font=hand)
            d.line([76, y + 14, 84 + tw, y + 10], fill=(190, 20, 20), width=3)
    d.ellipse([70, 60 + 6 * 28 - 4, 200, 60 + 6 * 28 + 30], outline=(190, 20, 20), width=3)
    return p


def warning(w=230, h=150):
    p, d = paper((w, h))
    d.text((14, 12), "STAFF NOTICE", font=font("courbd.ttf", 20), fill=(20, 20, 20))
    lines = ["Do NOT open the back", "door after 2 AM.", "No matter who knocks.", "", "- Management"]
    for i, l in enumerate(lines):
        d.text((14, 42 + i * 20), l, font=font("cour.ttf", 16), fill=(30, 30, 30))
    return p


def help_wanted(w=200, h=120):
    p, d = paper((w, h), (214, 232, 246))
    centred(d, "HELP WANTED", 10, font("impact.ttf", 30), w, (20, 60, 120))
    centred(d, "Night shift cashier", 52, font("arial.ttf", 15), w, (30, 30, 30))
    centred(d, "Start tonight.", 74, font("arialbd.ttf", 15), w, (30, 30, 30))
    return p


board = cork().convert("RGBA")
place(board, missing("DALE HUTCHINS, 54", "Last seen: this store,", "night shift, Oct 3"), 40, 40, 3, (210, 40, 40))
place(board, missing("MARA ELLIS, 19", "Last seen walking", "Route 9 after midnight"), 270, 70, -4, (40, 120, 210))
place(board, rota(), 520, 34, 2, (240, 200, 40))
place(board, lost_dog(), 800, 50, -3, (40, 170, 80))
place(board, warning(), 548, 350, -2, (210, 40, 40))
place(board, help_wanted(), 800, 352, 4, (240, 240, 240))
# a torn corner left from an old flyer
d = ImageDraw.Draw(board)
d.polygon([(40, 420), (120, 404), (96, 470), (52, 486)], fill=(236, 232, 220))
pin(board, 70, 430, (150, 150, 150))
out = os.path.join(HERE, "NoticeBoard_Color.png")
board.convert("RGB").save(out)
print("saved", out)
