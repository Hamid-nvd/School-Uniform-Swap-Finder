"""Generates simple sample uniform pictures into assets/samples/ (run once)."""
import os
from PIL import Image, ImageDraw

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "samples")
os.makedirs(OUT, exist_ok=True)
S = 400


def canvas(bg):
    img = Image.new("RGB", (S, S), bg)
    d = ImageDraw.Draw(img)
    d.ellipse((40, 40, 360, 360), fill=(255, 255, 255))
    return img, d

def shirt():
    img, d = canvas((199, 220, 255))
    body = [(120, 90), (170, 70), (200, 105), (230, 70), (280, 90), (335, 150),
            (300, 188), (272, 165), (272, 325), (128, 325), (128, 165), (100, 188), (65, 150)]
    d.polygon(body, fill=(245, 248, 255), outline=(60, 80, 140))
    d.polygon([(170, 70), (200, 105), (230, 70), (215, 66), (200, 85), (185, 66)], fill=(200, 210, 235), outline=(60, 80, 140))
    d.line([(200, 105), (200, 325)], fill=(60, 80, 140), width=2)
    for y in (140, 185, 230, 275):
        d.ellipse((195, y, 205, y + 10), fill=(60, 80, 140))
    img.save(os.path.join(OUT, "shirt.png"))


def trousers():
    img, d = canvas((255, 226, 199))
    p = [(130, 70), (270, 70), (288, 330), (214, 330), (200, 165), (186, 330), (112, 330)]
    d.polygon(p, fill=(52, 66, 110), outline=(25, 32, 60))
    d.rectangle((130, 70, 270, 90), fill=(40, 52, 90), outline=(25, 32, 60))
    d.line([(200, 90), (200, 165)], fill=(25, 32, 60), width=2)
    img.save(os.path.join(OUT, "trousers.png"))


def blazer():
    img, d = canvas((222, 255, 214))
    body = [(125, 85), (175, 68), (200, 100), (225, 68), (275, 85), (338, 160),
            (305, 205), (275, 180), (278, 330), (122, 330), (125, 180), (95, 205), (62, 160)]
    d.polygon(body, fill=(30, 70, 60), outline=(10, 35, 30))
    d.polygon([(175, 68), (225, 68), (200, 215)], fill=(245, 248, 255), outline=(10, 35, 30))
    d.polygon([(175, 68), (200, 100), (160, 150), (150, 100)], fill=(20, 55, 48), outline=(10, 35, 30))
    d.polygon([(225, 68), (200, 100), (240, 150), (250, 100)], fill=(20, 55, 48), outline=(10, 35, 30))
    for y in (235, 275):
        d.ellipse((194, y, 206, y + 12), fill=(212, 175, 55))
    d.rectangle((140, 100, 160, 112), fill=(212, 175, 55))
    img.save(os.path.join(OUT, "blazer.png"))


def skirt():
    img, d = canvas((255, 214, 232))
    d.polygon([(140, 100), (260, 100), (335, 320), (65, 320)], fill=(120, 40, 70), outline=(70, 20, 40))
    d.rectangle((140, 92, 260, 112), fill=(95, 30, 55), outline=(70, 20, 40))
    for x in range(95, 320, 28):
        d.line([(200 + (x - 200) * 0.35, 112), (x, 320)], fill=(150, 70, 100), width=2)
    img.save(os.path.join(OUT, "skirt.png"))


def sweater():
    img, d = canvas((255, 244, 199))
    body = [(125, 85), (170, 72), (200, 95), (230, 72), (275, 85), (350, 250),
            (312, 268), (272, 175), (272, 320), (128, 320), (128, 175), (88, 268), (50, 250)]
    d.polygon(body, fill=(140, 30, 40), outline=(80, 15, 20))
    d.ellipse((172, 62, 228, 108), fill=(255, 255, 255), outline=(80, 15, 20))
    d.rectangle((128, 300, 272, 320), fill=(110, 22, 30))
    d.rectangle((128, 140, 272, 150), fill=(235, 200, 80))
    img.save(os.path.join(OUT, "sweater.png"))


if __name__ == "__main__":
    for f in (shirt, trousers, blazer, skirt, sweater):
        f()
    print("Sample images created in", OUT)
