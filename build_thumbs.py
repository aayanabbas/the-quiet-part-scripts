#!/usr/bin/env python3
"""Build 3 YouTube thumbnail variations at 1280x720."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

OUT = "/Users/aayanabbas/final"
W, H = 1280, 720
FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_BOLD  = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

def vignette(img):
    overlay = Image.new("RGB", (W, H), (0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-300, -200, W+300, H+200], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(150))
    mask = Image.eval(mask, lambda x: 255 - int(x * 0.5))
    return Image.composite(overlay, img, mask)

def fit(text, max_w, font_path, max_pt, min_pt=40):
    pt = max_pt
    while pt >= min_pt:
        f = ImageFont.truetype(font_path, pt)
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        bbox = d.textbbox((0,0), text, font=f)
        if (bbox[2]-bbox[0]) <= max_w:
            return f
        pt -= 4
    return ImageFont.truetype(font_path, min_pt)

def stroke_text(d, pos, text, font, fill, stroke_color, stroke_w):
    x, y = pos
    d.text((x, y), text, font=font, fill=fill, stroke_width=stroke_w, stroke_fill=stroke_color)

# Variation 1: navy + gold, 3-line "10 HOTEL SECRETS"
def thumb_1():
    img = Image.new("RGB", (W, H), (10, 18, 42))
    img = vignette(img)
    d = ImageDraw.Draw(img)
    # red corner band
    d.polygon([(W, 0), (W, 240), (W-360, 0)], fill=(210, 50, 50))
    d.text((W-300, 60), "EXPOSED", font=ImageFont.truetype(FONT_BLACK, 44), fill=(255,255,255))
    # main headline
    f1 = ImageFont.truetype(FONT_BLACK, 150)
    f2 = ImageFont.truetype(FONT_BLACK, 200)
    f3 = ImageFont.truetype(FONT_BLACK, 110)
    stroke_text(d, (80, 140), "10 HOTEL", f1, (255,255,255), (0,0,0), 6)
    stroke_text(d, (80, 290), "SECRETS", f2, (236,196,90), (0,0,0), 6)
    stroke_text(d, (80, 510), "they hide from you", f3, (255,255,255), (0,0,0), 5)
    img.save(os.path.join(OUT, "thumbnail_v1.png"))

# Variation 2: red dramatic, "ROOM 412 IS WATCHING"
def thumb_2():
    img = Image.new("RGB", (W, H), (40, 8, 12))
    img = vignette(img)
    d = ImageDraw.Draw(img)
    f1 = ImageFont.truetype(FONT_BLACK, 130)
    f2 = ImageFont.truetype(FONT_BLACK, 160)
    f3 = ImageFont.truetype(FONT_BOLD, 64)
    stroke_text(d, (80, 110), "DON'T SAY", f1, (255,255,255), (0,0,0), 6)
    stroke_text(d, (80, 250), "YOUR ROOM #", f2, (255, 240, 100), (0,0,0), 7)
    stroke_text(d, (80, 440), "(here's why)", f3, (255,180,180), (0,0,0), 4)
    # bottom band with eye / "watching"
    d.rectangle([(0, H-110), (W, H)], fill=(220, 60, 60))
    d.text((80, H-95), "HOTEL STAFF SECRETS", font=ImageFont.truetype(FONT_BLACK, 56), fill=(255,255,255))
    img.save(os.path.join(OUT, "thumbnail_v2.png"))

# Variation 3: teal + warning, "$400 IN 10 MIN"
def thumb_3():
    img = Image.new("RGB", (W, H), (8, 36, 42))
    img = vignette(img)
    d = ImageDraw.Draw(img)
    # left vertical band
    d.rectangle([(0, 0), (140, H)], fill=(236, 196, 90))
    d.text((30, 40), "5", font=ImageFont.truetype(FONT_BLACK, 200), fill=(8, 36, 42))
    f1 = ImageFont.truetype(FONT_BLACK, 130)
    f2 = ImageFont.truetype(FONT_BLACK, 200)
    f3 = ImageFont.truetype(FONT_BOLD, 60)
    stroke_text(d, (180, 90), "TRICKS TO", f1, (255,255,255), (0,0,0), 5)
    stroke_text(d, (180, 230), "SAVE $400", f2, (90, 230, 200), (0,0,0), 7)
    stroke_text(d, (180, 470), "the front desk won't tell you", f3, (255,255,255), (0,0,0), 4)
    img.save(os.path.join(OUT, "thumbnail_v3.png"))

if __name__ == "__main__":
    import shutil
    thumb_1(); thumb_2(); thumb_3()
    shutil.copyfile(os.path.join(OUT, "thumbnail_v1.png"), os.path.join(OUT, "thumbnail.png"))
    print("3 thumbnails generated")
