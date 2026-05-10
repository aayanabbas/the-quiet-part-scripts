#!/usr/bin/env python3
"""Build a 2.5s intro bumper for The Quiet Part.
Generates frames, then encodes via ffmpeg to mp4."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, shutil, subprocess

W, H = 1920, 1080
FPS = 30
DURATION = 2.5
N_FRAMES = int(FPS * DURATION)  # 75

NAVY = (10, 18, 42)
GOLD = (236, 196, 90)
WHITE = (245, 240, 230)
TAG = (210, 205, 190)

FONT_BLACK = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_REG   = "/System/Library/Fonts/Supplemental/Arial.ttf"

FRAMES = "/tmp/qp_intro_frames"
OUT = "/Users/aayanabbas/final/branding/intro_bumper.mp4"

shutil.rmtree(FRAMES, ignore_errors=True)
os.makedirs(FRAMES, exist_ok=True)

def lerp(a, b, t):
    t = max(0.0, min(1.0, t))
    return a + (b - a) * t

def ease_out(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3

def base_bg():
    img = Image.new("RGB", (W, H), NAVY)
    # subtle radial highlight
    glow = Image.new("RGB", (W, H), (24, 36, 70))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([W//2-700, H//2-450, W//2+700, H//2+450], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(180))
    img = Image.composite(glow, img, mask)
    # vignette
    overlay = Image.new("RGB", (W, H), (0, 0, 0))
    vmask = Image.new("L", (W, H), 0)
    vd = ImageDraw.Draw(vmask)
    vd.ellipse([-400, -300, W+400, H+300], fill=255)
    vmask = vmask.filter(ImageFilter.GaussianBlur(220))
    vmask = Image.eval(vmask, lambda x: 255 - int(x * 0.55))
    return Image.composite(overlay, img, vmask)

def paste_text_with_alpha(canvas, text, font, fill, pos, alpha):
    if alpha <= 0:
        return
    layer = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ld.text(pos, text, font=font, fill=fill + (int(255 * alpha),))
    canvas.alpha_composite(layer)

# Pre-measure final layout (auto-fit to frame width)
THE_TXT   = "THE "
QUIET_TXT = "QUIET "
PART_TXT  = "PART"
TAG_TXT   = "things they won't say out loud."

tmp_d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
target_w = W - 240  # 80px margin each side + buffer for PART pop-scale
font_big_size = 240
while font_big_size > 80:
    f_try = ImageFont.truetype(FONT_BLACK, font_big_size)
    bb = tmp_d.textbbox((0, 0), THE_TXT + QUIET_TXT + PART_TXT, font=f_try)
    if (bb[2] - bb[0]) <= target_w:
        break
    font_big_size -= 6
f_big = ImageFont.truetype(FONT_BLACK, font_big_size)

b_the   = tmp_d.textbbox((0,0), THE_TXT,   font=f_big)
b_quiet = tmp_d.textbbox((0,0), QUIET_TXT, font=f_big)
b_part  = tmp_d.textbbox((0,0), PART_TXT,  font=f_big)
w_the   = b_the[2]-b_the[0]
w_quiet = b_quiet[2]-b_quiet[0]
w_part  = b_part[2]-b_part[0]
full_w  = w_the + w_quiet + w_part
word_h  = b_the[3]-b_the[1]

start_x = (W - full_w) // 2
word_y  = (H - font_big_size) // 2 - 40

f_tag = ImageFont.truetype(FONT_REG, 50)
b_tag = tmp_d.textbbox((0,0), TAG_TXT, font=f_tag)
w_tag = b_tag[2]-b_tag[0]
tag_x = (W - w_tag) // 2
tag_y = word_y + int(font_big_size * 1.15) + 80

line_y = word_y + int(font_big_size * 1.15) + 30
line_max_w = 600

for i in range(N_FRAMES):
    t = i / FPS
    canvas = base_bg().convert("RGBA")

    # 0.0-0.3s: bg fade-in (overlay black)
    if t < 0.3:
        a = 1.0 - ease_out(t / 0.3)
        if a > 0:
            black = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * a)))
            canvas.alpha_composite(black)

    # 0.30-0.95s: "THE QUIET" fade in
    if t >= 0.30:
        a_white = ease_out(min(1.0, (t - 0.30) / 0.55))
        paste_text_with_alpha(canvas, THE_TXT,   f_big, WHITE, (start_x, word_y),                 a_white)
        paste_text_with_alpha(canvas, QUIET_TXT, f_big, WHITE, (start_x + w_the, word_y),         a_white)

    # 0.85-1.20s: "PART" pop in (fade + tiny scale-down from 1.15 -> 1.0)
    if t >= 0.85:
        a_part = ease_out(min(1.0, (t - 0.85) / 0.30))
        # build scaled PART layer for pop
        scale = lerp(1.18, 1.0, ease_out(min(1.0, (t - 0.85) / 0.30)))
        layer = Image.new("RGBA", (w_part * 2, font_big_size * 2), (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ld.text((w_part//2, font_big_size//2 - (b_part[1])), PART_TXT, font=f_big, fill=GOLD + (int(255 * a_part),))
        sw, sh = int(layer.width * scale), int(layer.height * scale)
        layer = layer.resize((sw, sh), Image.LANCZOS)
        # center the layer over the static target position of PART
        target_cx = start_x + w_the + w_quiet + w_part // 2
        target_cy = word_y + word_h // 2
        paste_x = target_cx - layer.width // 2
        paste_y = target_cy - layer.height // 2
        canvas.alpha_composite(layer, dest=(paste_x, paste_y))

    # 1.20-1.55s: gold accent line draws left -> right
    if t >= 1.20:
        prog = ease_out(min(1.0, (t - 1.20) / 0.35))
        cur_w = int(line_max_w * prog)
        x0 = (W - line_max_w) // 2
        d = ImageDraw.Draw(canvas)
        d.rectangle([x0, line_y - 2, x0 + cur_w, line_y + 2], fill=GOLD + (255,))

    # 1.55-2.10s: tagline fade in
    if t >= 1.55:
        a_tag = ease_out(min(1.0, (t - 1.55) / 0.55))
        paste_text_with_alpha(canvas, TAG_TXT, f_tag, TAG, (tag_x, tag_y), a_tag)

    # 2.30-2.50s: gentle fade to black at end (so it cuts cleanly into the video)
    if t >= 2.30:
        a = ease_out(min(1.0, (t - 2.30) / 0.20))
        if a > 0:
            black = Image.new("RGBA", (W, H), (0, 0, 0, int(255 * a)))
            canvas.alpha_composite(black)

    canvas.convert("RGB").save(os.path.join(FRAMES, f"frame_{i:04d}.png"))

# Encode
cmd = [
    "/opt/homebrew/bin/ffmpeg", "-y",
    "-framerate", str(FPS),
    "-i", os.path.join(FRAMES, "frame_%04d.png"),
    "-c:v", "libx264", "-pix_fmt", "yuv420p",
    "-preset", "slow", "-crf", "18",
    "-movflags", "+faststart",
    OUT,
]
subprocess.run(cmd, check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
shutil.rmtree(FRAMES, ignore_errors=True)
print("Bumper rendered to", OUT)
