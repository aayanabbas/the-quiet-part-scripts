#!/usr/bin/env python3
"""Build profile picture (1024x1024) and channel banner (2560x1440)
for 'The Quiet Part' YouTube channel."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os

OUT = "/Users/aayanabbas/final/branding"
os.makedirs(OUT, exist_ok=True)
FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_BOLD  = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"
FONT_REG   = "/System/Library/Fonts/Supplemental/Arial.ttf"

# Brand palette (matches the video cards)
NAVY = (10, 18, 42)
GOLD = (236, 196, 90)
WHITE = (245, 240, 230)

def vignette(img, strength=0.55):
    W, H = img.size
    overlay = Image.new("RGB", (W, H), (0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-W//4, -H//4, W + W//4, H + H//4], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(min(W, H) // 8))
    mask = Image.eval(mask, lambda x: 255 - int(x * strength))
    return Image.composite(overlay, img, mask)

# ----------- PROFILE PIC: 1024x1024 monogram -----------
def profile_pic():
    W = H = 1024
    img = Image.new("RGB", (W, H), NAVY)
    img = vignette(img, 0.45)
    d = ImageDraw.Draw(img)

    # outer thin gold ring
    pad = 24
    d.ellipse([pad, pad, W-pad, H-pad], outline=GOLD, width=8)

    # inner navy circle (already navy, but draw a slightly lighter ring)
    d.ellipse([pad+30, pad+30, W-pad-30, H-pad-30], outline=(28, 38, 70), width=2)

    # Big "QP" monogram, slightly offset so the two letters interlock
    f_big = ImageFont.truetype(FONT_BLACK, 520)
    # Q
    q_text = "Q"
    bbox = d.textbbox((0, 0), q_text, font=f_big)
    qw = bbox[2] - bbox[0]
    qh = bbox[3] - bbox[1]
    # P
    p_text = "P"
    bbox2 = d.textbbox((0, 0), p_text, font=f_big)
    pw = bbox2[2] - bbox2[0]

    # center the pair
    overlap = 70
    total_w = qw + pw - overlap
    start_x = (W - total_w) // 2
    base_y = (H - qh) // 2 - 60

    # Q in white, P in gold, P drawn on top right of Q
    d.text((start_x, base_y), q_text, fill=WHITE, font=f_big)
    d.text((start_x + qw - overlap, base_y), p_text, fill=GOLD, font=f_big)

    # tiny eyebrow text
    ef = ImageFont.truetype(FONT_BOLD, 38)
    eb = "THE QUIET PART"
    bbox = d.textbbox((0, 0), eb, font=ef)
    ew = bbox[2] - bbox[0]
    d.text(((W - ew) // 2, H - 160), eb, fill=GOLD, font=ef)

    img.save(os.path.join(OUT, "profile_pic.png"))
    # Also save a circular-cropped version (some apps prefer it)
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([0, 0, W, H], fill=255)
    rgba = img.convert("RGBA")
    rgba.putalpha(mask)
    rgba.save(os.path.join(OUT, "profile_pic_circle.png"))

# ----------- CHANNEL BANNER: 2560x1440 with safe area centered -----------
def channel_banner():
    W, H = 2560, 1440
    img = Image.new("RGB", (W, H), NAVY)

    # Subtle radial highlight in middle
    glow = Image.new("RGB", (W, H), (24, 36, 70))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([W//2 - 900, H//2 - 600, W//2 + 900, H//2 + 600], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(220))
    img = Image.composite(glow, img, mask)

    img = vignette(img, 0.6)
    d = ImageDraw.Draw(img)

    # Mobile safe area: 1546 wide, 423 tall, centered
    safe_w, safe_h = 1546, 423
    safe_x = (W - safe_w) // 2
    safe_y = (H - safe_h) // 2

    # Eyebrow at top of safe area
    ef = ImageFont.truetype(FONT_BOLD, 36)
    eb = "INSIDER TRUTHS  /  WEEKLY"
    bbox = d.textbbox((0, 0), eb, font=ef)
    ew = bbox[2] - bbox[0]
    eh = bbox[3] - bbox[1]
    d.text(((W - ew) // 2, safe_y + 30), eb, fill=GOLD, font=ef)

    # Main wordmark — single line, sized to fit safe width with margin
    target_w = safe_w - 80
    pt = 220
    while pt > 80:
        f_big = ImageFont.truetype(FONT_BLACK, pt)
        bw = d.textbbox((0, 0), "THE QUIET PART", font=f_big)
        if (bw[2] - bw[0]) <= target_w:
            break
        pt -= 4
    f_big = ImageFont.truetype(FONT_BLACK, pt)
    bbox_the   = d.textbbox((0, 0), "THE ", font=f_big)
    bbox_quiet = d.textbbox((0, 0), "QUIET ", font=f_big)
    bbox_part  = d.textbbox((0, 0), "PART", font=f_big)
    full_w = (bbox_the[2]-bbox_the[0]) + (bbox_quiet[2]-bbox_quiet[0]) + (bbox_part[2]-bbox_part[0])
    word_h = bbox_the[3]-bbox_the[1]
    word_y = safe_y + 110
    cursor_x = (W - full_w) // 2
    # THE in white
    d.text((cursor_x, word_y), "THE ", fill=WHITE, font=f_big)
    cursor_x += bbox_the[2] - bbox_the[0]
    # QUIET in white
    d.text((cursor_x, word_y), "QUIET ", fill=WHITE, font=f_big)
    cursor_x += bbox_quiet[2] - bbox_quiet[0]
    # PART in gold
    d.text((cursor_x, word_y), "PART", fill=GOLD, font=f_big)

    # Horizontal gold accent line well below wordmark (pt-based, font metrics are tall)
    line_y = word_y + int(pt * 1.15) + 40
    line_w = 600
    d.rectangle([((W - line_w)//2, line_y - 2), ((W + line_w)//2, line_y + 2)], fill=GOLD)

    # Tagline below the line
    tf = ImageFont.truetype(FONT_REG, 44)
    tag = "things they won't say out loud."
    bbox = d.textbbox((0, 0), tag, font=tf)
    tw = bbox[2] - bbox[0]
    d.text(((W - tw) // 2, line_y + 36), tag, fill=(210, 205, 190), font=tf)

    img.save(os.path.join(OUT, "channel_banner.png"))

    # Also export a "safe area" preview
    preview = img.copy()
    pd = ImageDraw.Draw(preview)
    pd.rectangle([safe_x, safe_y, safe_x + safe_w, safe_y + safe_h], outline=(255, 80, 80), width=4)
    preview.save(os.path.join(OUT, "channel_banner_safe_preview.png"))

if __name__ == "__main__":
    profile_pic()
    channel_banner()
    print("Branding generated in", OUT)
