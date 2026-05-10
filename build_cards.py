#!/usr/bin/env python3
"""Generate 26 1920x1080 text-card PNGs for the missing shots.
Style: bold typographic cards with a section-themed background, top eyebrow label,
big headline pulled from the script line, optional subline. No emojis."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import os, textwrap

OUT = "/Users/aayanabbas/visuals"
W, H = 1920, 1080

FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Black.ttf"
FONT_REG  = "/System/Library/Fonts/Supplemental/Arial.ttf"
if not os.path.exists(FONT_BOLD):
    FONT_BOLD = "/System/Library/Fonts/Supplemental/Arial Bold.ttf"

# (shot_num, theme, eyebrow, headline, subline)
# theme: navy, dark, ember, teal, crimson, forest, royal, gold
SHOTS = [
    (1,  "navy",    "INTRO",      "10 things hotel staff\nWON'T tell you.",                None),
    (2,  "dark",    None,         "One could save\nyour life.",                              "One is happening in your room right now."),
    (3,  "navy",    "BEHIND THE DESK", "What they actually\nsay off the record.",            None),
    (6,  "ember",   "TRICK 1",    "Hotels overbook.\nSuites sit empty.",                     "9pm on a Tuesday — gold mine."),
    (7,  "ember",   "TRICK 1",    "Loyalty members first —\nbut the agent decides.",         None),
    (8,  "ember",   "THE PHRASE", "\"Anything you can do\nto make this stay special?\"",     "It's our anniversary. Smile. Don't push."),
    (11, "teal",    "TRICK 2",    "Housekeeping never cleans\nthe remote.",                  "Or the light switches. Or the bedspread."),
    (12, "teal",    "WASHED",     "Bedspread:\nonce every 3 months.",                        None),
    (14, "teal",    "FIX IT",     "Wipe the remote.\nDitch the bedspread.",                  "You're not being dramatic — you're informed."),
    (16, "crimson", "TRICK 3",    "Floors 3 to 6.\nEvery time.",                             "It's the survival range."),
    (18, "crimson", "DO THIS",    "Count the doors\nto the nearest exit.",                   "You'll be crawling. You won't see signs."),
    (19, "crimson", "WHEN IT MATTERS", "20 seconds of awareness\n= a different ending.",     None),
    (20, "forest",  "TRICK 4",    "The cancellation\nloophole.",                              None),
    (21, "forest",  "DON'T",      "Booked non-refundable?\nDon't cancel.",                    None),
    (22, "forest",  "DO",         "Call the hotel.\nMove the booking 6 months out.",         "Then cancel a week before. No fee."),
    (25, "royal",   "TRICK 5",    "Your room number\nsaid out loud is a risk.",              None),
    (26, "royal",   "AT CHECK-IN", "Stranger overhears \"412.\"\nYou become the target.",     None),
    (27, "royal",   "GOOD HOTELS", "Write it on the sleeve.\nSlide it silently.",            None),
    (28, "royal",   "SOCIAL ENGINEERING", "They wait until you leave.\nAnd walk in.",         "Like they belong there."),
    (29, "royal",   "WHAT TO DO", "Quietly request\na new room.",                             "Any decent hotel will move you."),
    (30, "gold",    "WATCH NEXT", "HIDDEN HOTEL FEES\nthey hope you miss.",                   "I'll see you there."),
    # Extras to fill the remaining 5 slots: shot 13, 15, 17, 23, 24 — these were originally Higgsfield IMAGE shots that didn't generate
    (13, "teal",    "STUDY",      "Hotel remote:\n320,000 CFU.",                              "Toilet seat: 180 CFU. Yes, really."),
    (15, "crimson", "TRICK 3",    "The floor that\ncan save your life.",                      None),
    (17, "crimson", "FACT",       "Fire ladders\nstop at floor 7.",                           "Below floor 3: break-in target."),
    (23, "forest",  "RESULT",     "$0 in cancellation\nfees.",                                "Move the date. Cancel later."),
    (24, "forest",  "PAYOUT",     "$400 saved.\n10 minute call.",                             None),
]

THEMES = {
    "navy":    {"bg": (10, 18, 42),     "accent": (212, 175, 55),  "fg": (255,255,255), "eyebrow": (212,175,55)},
    "dark":    {"bg": (15, 15, 18),     "accent": (210, 60, 60),   "fg": (255,255,255), "eyebrow": (210,60,60)},
    "ember":   {"bg": (28, 16, 10),     "accent": (236, 158, 70),  "fg": (255,236,210), "eyebrow": (236,158,70)},
    "teal":    {"bg": (8, 36, 42),      "accent": (90, 200, 200),  "fg": (220,255,250), "eyebrow": (90,200,200)},
    "crimson": {"bg": (40, 8, 12),      "accent": (220, 60, 60),   "fg": (255,225,220), "eyebrow": (220,60,60)},
    "forest":  {"bg": (10, 30, 20),     "accent": (90, 200, 130),  "fg": (235,255,240), "eyebrow": (90,200,130)},
    "royal":   {"bg": (22, 12, 38),     "accent": (180, 140, 230), "fg": (245,235,255), "eyebrow": (180,140,230)},
    "gold":    {"bg": (18, 14, 8),      "accent": (236, 196, 90),  "fg": (255,242,210), "eyebrow": (236,196,90)},
}

def make_gradient(theme):
    bg = theme["bg"]
    img = Image.new("RGB", (W, H), bg)
    # subtle radial-ish vignette via overlay
    overlay = Image.new("RGB", (W, H), (0, 0, 0))
    mask = Image.new("L", (W, H), 0)
    md = ImageDraw.Draw(mask)
    md.ellipse([-400, -300, W+400, H+300], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(180))
    # invert mask so corners get darker
    mask = Image.eval(mask, lambda x: 255 - int(x*0.55))
    img = Image.composite(overlay, img, mask)
    return img

def fit_font(text, max_w, max_h, font_path, max_pt, min_pt=40):
    pt = max_pt
    while pt >= min_pt:
        f = ImageFont.truetype(font_path, pt)
        # measure tallest line
        lines = text.split("\n")
        widths = []
        heights = []
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for line in lines:
            bbox = d.textbbox((0, 0), line, font=f)
            widths.append(bbox[2] - bbox[0])
            heights.append(bbox[3] - bbox[1])
        if max(widths) <= max_w and sum(heights) + (len(lines)-1)*int(pt*0.25) <= max_h:
            return f
        pt -= 4
    return ImageFont.truetype(font_path, min_pt)

def draw_card(shot_num, theme_name, eyebrow, headline, subline):
    t = THEMES[theme_name]
    img = make_gradient(t)
    d = ImageDraw.Draw(img)

    # Eyebrow
    if eyebrow:
        ef = ImageFont.truetype(FONT_BOLD, 36)
        eb_text = eyebrow.upper()
        bbox = d.textbbox((0, 0), eb_text, font=ef)
        ew = bbox[2] - bbox[0]
        ex = (W - ew) // 2
        ey = 130
        d.text((ex, ey), eb_text, fill=t["eyebrow"], font=ef)
        # underline
        d.rectangle([ex-30, ey + (bbox[3]-bbox[1]) + 18, ex + ew + 30, ey + (bbox[3]-bbox[1]) + 22], fill=t["accent"])

    # Headline
    head_box_w = W - 240
    head_box_h = 540 if subline else 660
    hf = fit_font(headline, head_box_w, head_box_h, FONT_BOLD, max_pt=180, min_pt=72)
    # render centered, multi-line
    hl = headline.split("\n")
    line_h = hf.size + int(hf.size * 0.10)
    total_h = line_h * len(hl)
    start_y = (H - total_h) // 2 - 20
    for i, line in enumerate(hl):
        bbox = d.textbbox((0, 0), line, font=hf)
        lw = bbox[2] - bbox[0]
        d.text(((W - lw) // 2, start_y + i*line_h), line, fill=t["fg"], font=hf)

    # Subline
    if subline:
        sf = fit_font(subline, W - 320, 120, FONT_REG, max_pt=44, min_pt=28)
        bbox = d.textbbox((0, 0), subline, font=sf)
        sw = bbox[2] - bbox[0]
        d.text(((W - sw) // 2, H - 220), subline, fill=t["accent"], font=sf)

    # bottom-right shot tag (subtle)
    tf = ImageFont.truetype(FONT_REG, 22)
    tag = f"hotel insider / {shot_num:02d}"
    d.text((W - 360, H - 60), tag, fill=tuple(min(255, c+60) for c in t["bg"]), font=tf)

    out_path = os.path.join(OUT, f"shot_{shot_num:02d}.png")
    img.save(out_path, "PNG")
    return out_path

if __name__ == "__main__":
    paths = []
    for shot_num, theme, eyebrow, headline, subline in SHOTS:
        p = draw_card(shot_num, theme, eyebrow, headline, subline)
        paths.append(p)
    print(f"Generated {len(paths)} cards")
