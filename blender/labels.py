"""Draws the few printed surfaces that are not video frames (needs Pillow)."""
from pathlib import Path
import random
from PIL import Image, ImageDraw, ImageFont

out = Path(__file__).resolve().parent / "assets"
out.mkdir(exist_ok=True)
random.seed(2)


def font(size, bold=True):
    return ImageFont.truetype("arialbd.ttf" if bold else "arial.ttf", size)


def gradient(w, h, stops):
    im = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(im)
    for y in range(h):
        t = y / h
        (a, ca), (b, cb) = next(((p, q) for p, q in zip(stops, stops[1:]) if p[0] <= t <= q[0]))
        k = (t - a) / (b - a)
        d.line((0, y, w, y), fill=tuple(int(u + (v - u) * k) for u, v in zip(ca, cb)))
    return im


def lines(d, x0, x1, y0, y1, step, fill, width=3):
    for y in range(y0, y1, step):
        d.line((x0, y, x1 - random.randint(0, (x1 - x0) // 3), y), fill=fill, width=width)


# extinguisher label, 143 x 300 mm
im = Image.new("RGB", (572, 1200), "#f2f0ec")
d = ImageDraw.Draw(im)
d.rectangle((0, 90, 572, 190), fill="#a80f18")
d.text((286, 48), "CO2", fill="#a80f18", font=font(66), anchor="mm")
d.text((286, 140), "FEUERLÖSCHER", fill="white", font=font(62), anchor="mm")
for i in range(3):
    d.text((230, 250 + i * 74), f"{i + 1}.", fill="#222", font=font(40))
    lines(d, 280, 540, 264 + i * 74, 300 + i * 74, 16, "#333", 5)
d.rectangle((40, 240, 190, 450), outline="#222", width=6)
d.ellipse((90, 262, 134, 306), fill="#222"); d.rectangle((94, 312, 130, 420), fill="#222")
d.rectangle((210, 490, 360, 610), fill="#222"); d.text((285, 550), "B", fill="white", font=font(90), anchor="mm")
lines(d, 40, 540, 650, 860, 20, "#555", 6)
d.rectangle((0, 890, 572, 1010), fill="#a80f18"); lines(d, 40, 540, 912, 1000, 20, "#f0d8d6", 5)
d.rectangle((60, 1050, 200, 1150), fill="#2c5a9c")
d.ellipse((250, 1050, 350, 1150), fill="#f0bd1c"); d.ellipse((410, 1050, 510, 1150), outline="#444", width=6)
im.save(out / "extinguisher-label.png")

im = gradient(600, 420, [(0, (223, 233, 239)), (.45, (109, 149, 180)), (1.01, (31, 71, 102))])
d = ImageDraw.Draw(im); d.rectangle((28, 28, 208, 42), fill="white"); d.rectangle((28, 52, 148, 60), fill="white"); d.rectangle((0, 336, 600, 420), fill="#2a5e3a")
im.save(out / "brochure-sea.png")

im = Image.new("RGB", (420, 594), "#4f6b34"); d = ImageDraw.Draw(im)
for _ in range(5200):
    x, y = random.randrange(420), random.randrange(594); d.rectangle((x, y, x + 3, y + 3), fill=random.choice(("#7f9a4c", "#35491f", "#c3b56a")))
d.rectangle((0, 0, 420, 124), fill="#e8efe9"); d.rectangle((28, 36, 268, 54), fill="#33463a"); d.rectangle((28, 68, 188, 78), fill="#33463a")
im.save(out / "brochure-field.png")

im = Image.new("RGB", (420, 594), "#f3dc1e"); d = ImageDraw.Draw(im)
d.rectangle((0, 0, 420, 52), fill="#c22a22"); d.ellipse((100, 176, 348, 424), fill="#17305e"); d.rectangle((164, 380, 256, 484), fill="#17305e")
d.text((224, 304), "SKILLS", fill="white", font=font(56), anchor="mm")
im.save(out / "brochure-skills.png")

im = Image.new("RGB", (420, 594)); px = im.load()
for y in range(594):
    for x in range(420):
        t = min(1, ((x - 210) ** 2 + (y - 300) ** 2) ** .5 / 340)
        a, b, k = ((199, 236, 255), (47, 134, 197), t / .3) if t < .3 else ((47, 134, 197), (12, 33, 64), (t - .3) / .7)
        px[x, y] = tuple(int(u + (v - u) * k) for u, v in zip(a, b))
d = ImageDraw.Draw(im); d.rectangle((0, 0, 420, 80), fill="#a01c28"); d.text((210, 42), "Karriere-Guide", fill="white", font=font(42), anchor="mm")
im.save(out / "brochure-guide.png")
print("labels drawn")
