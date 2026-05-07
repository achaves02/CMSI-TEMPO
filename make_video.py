"""
TEMPO Animated Fable — "The Morning TEMPO Saved Her"
Generates a ~3-minute animated portrait video (720x1280) at 24fps.
"""

import os
import math
import subprocess
import shutil
import tempfile
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ─── CONFIG ──────────────────────────────────────────────────────────────────

W, H = 720, 1280
FPS = 24
OUTPUT = "/Users/amandachaves/Desktop/CMSI - Project/tempo-export/TEMPO-Sofia-Fable.mp4"
FRAMES_DIR = tempfile.mkdtemp(prefix="tempo_frames_")

FONT_BOLD   = "/System/Library/Fonts/HelveticaNeue.ttc"
FONT_LIGHT  = "/System/Library/Fonts/Helvetica.ttc"
FONT_FUTURA = "/System/Library/Fonts/Supplemental/Futura.ttc"

# Palette
C_NIGHT     = (10,  12,  30)
C_DAWN      = (30,  25,  55)
C_CREAM     = (250, 246, 235)
C_NAVY      = (22,  52,  90)
C_STEEL     = (47,  112, 185)
C_WHITE     = (255, 255, 255)
C_GOLD      = (255, 198, 80)
C_GREEN     = (72,  200, 130)
C_RED_SOFT  = (230, 80,  80)
C_GREY      = (140, 140, 160)
C_DARK_CARD = (20,  25,  55)
C_PHONE_BG  = (15,  17,  35)

frame_index = [0]  # mutable counter

# ─── FONT HELPERS ─────────────────────────────────────────────────────────────

def font(size, bold=False, futura=False):
    path = FONT_FUTURA if futura else (FONT_BOLD if bold else FONT_LIGHT)
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


# ─── DRAWING PRIMITIVES ───────────────────────────────────────────────────────

def new_frame(bg=C_NIGHT):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)


def text_center(draw, y, text, fnt, color=C_WHITE, shadow=True):
    bbox = draw.textbbox((0, 0), text, font=fnt)
    tw = bbox[2] - bbox[0]
    x = (W - tw) // 2
    if shadow:
        draw.text((x + 2, y + 2), text, font=fnt, fill=(0, 0, 0, 100))
    draw.text((x, y), text, font=fnt, fill=color)


def text_left(draw, x, y, text, fnt, color=C_WHITE):
    draw.text((x, y), text, font=fnt, fill=color)


def wrap_text(draw, x, y, text, fnt, max_width, color=C_WHITE, line_spacing=8):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        test = (current + " " + word).strip()
        bbox = draw.textbbox((0, 0), test, font=fnt)
        if bbox[2] - bbox[0] <= max_width:
            current = test
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    for line in lines:
        draw.text((x, y), line, font=fnt, fill=color)
        bbox = draw.textbbox((0, 0), line, font=fnt)
        y += (bbox[3] - bbox[1]) + line_spacing
    return y


def rounded_rect(draw, x0, y0, x1, y1, r, fill, outline=None, outline_width=0):
    draw.rounded_rectangle([x0, y0, x1, y1], radius=r, fill=fill,
                            outline=outline, width=outline_width)


def draw_stars(draw, n=60, seed=42):
    import random
    rng = random.Random(seed)
    for _ in range(n):
        sx = rng.randint(0, W)
        sy = rng.randint(0, H // 2)
        size = rng.choice([1, 1, 1, 2, 2, 3])
        alpha = rng.randint(150, 255)
        c = (alpha, alpha, alpha)
        draw.ellipse([sx, sy, sx + size, sy + size], fill=c)


def draw_moon(draw, cx=590, cy=120, r=45):
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(255, 240, 180))
    draw.ellipse([cx + r // 3, cy - r, cx + r // 3 + r, cy + r - 5],
                 fill=C_NIGHT)


def draw_phone_mockup(img, draw, px, py, pw, ph, screen_color=C_PHONE_BG):
    """Draw a simple phone shape."""
    r = 36
    # Phone body
    rounded_rect(draw, px, py, px + pw, py + ph, r, fill=(30, 32, 50),
                 outline=(70, 80, 110), outline_width=2)
    # Screen
    margin = 14
    rounded_rect(draw, px + margin, py + margin + 30,
                 px + pw - margin, py + ph - margin - 30,
                 r - 10, fill=screen_color)
    # Top notch
    draw.ellipse([px + pw // 2 - 20, py + 8, px + pw // 2 + 20, py + 28],
                 fill=(15, 17, 30))
    # Home indicator
    draw.rounded_rectangle(
        [px + pw // 2 - 30, py + ph - 22, px + pw // 2 + 30, py + ph - 14],
        radius=4, fill=(80, 85, 110))


def draw_timeline_item(draw, x, y, time_str, label, done=False, active=False):
    """2-line layout: time on line 1, label on line 2, both inside phone width."""
    dot_x = x + 24
    dot_y = y + 24   # centred between the two text lines
    r = 9
    text_color = C_WHITE if (done or active) else C_GREY

    if done:
        draw.ellipse([dot_x - r, dot_y - r, dot_x + r, dot_y + r], fill=C_GREEN)
        draw.line([(dot_x - 5, dot_y), (dot_x - 1, dot_y + 5),
                   (dot_x + 6, dot_y - 4)], fill=C_WHITE, width=2)
    elif active:
        draw.ellipse([dot_x - r, dot_y - r, dot_x + r, dot_y + r], fill=C_GOLD)
        draw.ellipse([dot_x - 4, dot_y - 4, dot_x + 4, dot_y + 4], fill=C_WHITE)
    else:
        draw.ellipse([dot_x - r, dot_y - r, dot_x + r, dot_y + r],
                     outline=C_GREY, width=2)

    tx = dot_x + 18
    text_left(draw, tx, y + 6,  time_str, font(17, bold=True), color=text_color)
    text_left(draw, tx, y + 28, label,    font(15),             color=text_color)


def draw_connector(draw, x, y1, y2, color=C_GREY):
    draw.line([(x + 24, y1), (x + 24, y2)], fill=color, width=2)


def save_frame(img):
    path = os.path.join(FRAMES_DIR, f"frame_{frame_index[0]:06d}.png")
    img.save(path)
    frame_index[0] += 1


def emit(img, duration_s):
    """Emit the same frame for duration_s seconds."""
    n = max(1, int(duration_s * FPS))
    for _ in range(n):
        save_frame(img)


def fade_between(img_a, img_b, duration_s=0.5):
    """Cross-fade two images."""
    n = max(1, int(duration_s * FPS))
    arr_a = list(img_a.getdata())
    for i in range(n):
        t = i / n
        img_blend = Image.blend(img_a, img_b, t)
        save_frame(img_blend)


def slide_in_text(base_img_fn, lines_data, duration_s=2.0):
    """Animate lines appearing one by one."""
    n_lines = len(lines_data)
    frames_per_line = max(1, int(duration_s * FPS / n_lines))
    rendered_lines = []
    for idx in range(n_lines):
        rendered_lines.append(lines_data[idx])
        img, draw = base_img_fn()
        for ld in rendered_lines:
            y, text, fnt, color = ld
            text_center(draw, y, text, fnt, color)
        emit(img, frames_per_line / FPS)
    return img


# ─── SCENE BUILDERS ──────────────────────────────────────────────────────────

def scene_title():
    """TEMPO logo / title card."""
    # Build base
    img, draw = new_frame(C_NIGHT)
    draw_stars(draw, n=80)

    # Large T logo circle
    cx, cy = W // 2, 480
    r = 110
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C_STEEL)
    # T letter
    tf_logo = font(100, bold=True, futura=True)
    bbox = draw.textbbox((0, 0), "T", font=tf_logo)
    tx = cx - (bbox[2] - bbox[0]) // 2 - 2
    ty = cy - (bbox[3] - bbox[1]) // 2 - 4
    draw.text((tx, ty), "T", font=tf_logo, fill=C_WHITE)

    # Title
    f_title = font(68, bold=True, futura=True)
    f_sub   = font(32, futura=True)
    f_tiny  = font(26)

    text_center(draw, 630, "TEMPO", f_title, C_WHITE)
    text_center(draw, 706, "Day-to-Day Companion", f_sub, C_STEEL)
    text_center(draw, 820, "A Fable", font(44, futura=True), C_GOLD)
    text_center(draw, 890, "\"The Morning TEMPO Saved Her\"", font(26), C_GREY)

    # Footer
    text_center(draw, H - 80, "CMSI — Ubiquitous Computing", f_tiny, C_GREY)

    return img


def scene_bedroom():
    """6:45 AM — dark bedroom."""
    img, draw = new_frame(C_NIGHT)
    draw_stars(draw, n=100)
    draw_moon(draw, cx=580, cy=130, r=50)

    # Floor / room shape
    draw.polygon([(0, 900), (W, 900), (W, H), (0, H)], fill=(15, 14, 25))

    # Bed (simple)
    draw.rectangle([60, 760, 660, 900], fill=(25, 22, 45))  # bed frame
    draw.rectangle([60, 720, 660, 780], fill=(40, 35, 70))  # pillow area
    draw.rectangle([80, 736, 300, 776], fill=(55, 50, 90))  # pillow
    draw.rectangle([330, 736, 560, 776], fill=(55, 50, 90))  # pillow
    # Blanket fold
    draw.rounded_rectangle([60, 780, 660, 880], radius=10, fill=(35, 30, 65))

    # Night stand
    draw.rectangle([580, 820, 680, 900], fill=(25, 22, 40))
    # Phone on nightstand (glowing)
    draw.rounded_rectangle([592, 792, 660, 824], radius=6, fill=(15, 20, 50))
    draw.rounded_rectangle([596, 795, 656, 821], radius=4, fill=(30, 50, 90))

    # Window with moon light
    draw.rectangle([270, 200, 450, 460], fill=(18, 20, 45))
    draw.rectangle([278, 208, 442, 452], fill=(12, 14, 32))
    # Moon glow through window
    for i in range(8):
        alpha = 6 - i
        if alpha > 0:
            r2 = 28 + i * 14
            draw.ellipse([360 - r2, 280 - r2, 360 + r2, 280 + r2],
                         fill=(20 + i, 18 + i, 40 + i))
    draw.ellipse([340, 255, 380, 298], fill=(240, 230, 160))  # moon in window
    # Window frame
    draw.rectangle([270, 200, 450, 460], outline=(40, 40, 70), width=4)
    draw.line([(360, 200), (360, 460)], fill=(40, 40, 70), width=3)
    draw.line([(270, 330), (450, 330)], fill=(40, 40, 70), width=3)

    # Time text
    f_time = font(90, bold=True, futura=True)
    f_label = font(30)
    text_center(draw, 60, "6:45 AM", f_time, C_WHITE)
    text_center(draw, 162, "Sofia's bedroom. It's still dark.", f_label, C_GREY)

    return img


def scene_phone_buzz(progress=1.0):
    """Phone vibrating with TEMPO notification."""
    img, draw = new_frame(C_NIGHT)
    draw_stars(draw, n=60)

    # Subtle glow behind phone
    for i in range(10, 0, -1):
        r = 10 + i * 18
        c = int(20 + i * 6)
        draw.ellipse([W // 2 - r, 620 - r, W // 2 + r, 620 + r],
                     fill=(c // 3, c // 2, c))

    # Phone
    pw, ph = 280, 520
    px, py = (W - pw) // 2, 360
    draw_phone_mockup(img, draw, px, py, pw, ph, screen_color=(10, 14, 35))

    if progress > 0.2:
        # Notification banner on screen
        sx = px + 14
        sy = py + 44
        sw = pw - 28
        # Banner
        nb_y = sy + 20
        rounded_rect(draw, sx + 4, nb_y, sx + sw - 4, nb_y + 130, 14,
                     fill=(30, 38, 80), outline=(60, 90, 160), outline_width=1)
        # Tempo dot
        draw.ellipse([sx + 14, nb_y + 12, sx + 38, nb_y + 36], fill=C_STEEL)
        f_nb = font(17, bold=True)
        draw.text((sx + 46, nb_y + 14), "TEMPO", font=f_nb, fill=C_WHITE)
        f_nb2 = font(16)
        draw.text((sx + 46, nb_y + 34), "now", font=f_nb2, fill=C_GREY)

        if progress > 0.5:
            f_msg = font(17)
            msg_lines = [
                "Good morning, Sofia.",
                "Your 9:00 AM meeting",
                "is in 2h 15min.",
            ]
            my = nb_y + 60
            for ln in msg_lines:
                draw.text((sx + 10, my), ln, font=f_msg, fill=C_WHITE)
                my += 22

    # Buzz effect — small vibration lines
    if 0.3 < progress < 0.7:
        for i in range(3):
            r2 = 12 + i * 10
            draw.arc([W // 2 - r2, 870, W // 2 + r2, 890 + r2],
                     start=180, end=360, fill=C_STEEL, width=2)

    # Caption
    f_cap = font(26)
    text_center(draw, H - 120,
                "Her phone buzzes — a soft nudge.", f_cap, C_GREY)

    return img


def scene_notification_full():
    """Full TEMPO message on screen."""
    img, draw = new_frame((8, 10, 28))

    # Phone centered
    pw, ph = 320, 580
    px, py = (W - pw) // 2, 200
    draw_phone_mockup(img, draw, px, py, pw, ph, screen_color=(10, 13, 35))

    sx = px + 14
    sy = py + 44

    # Status bar
    f_small = font(16)
    draw.text((sx + 10, sy + 6), "9:41", font=f_small, fill=C_WHITE)

    # Large notification card
    card_y = sy + 40
    card_x = sx + 6
    card_w = pw - 28
    card_h = 370
    rounded_rect(draw, card_x, card_y, card_x + card_w, card_y + card_h,
                 18, fill=(20, 28, 70), outline=(50, 80, 160), outline_width=1)

    # TEMPO header
    draw.ellipse([card_x + 12, card_y + 12,
                  card_x + 40, card_y + 40], fill=C_STEEL)
    f_app = font(18, bold=True)
    draw.text((card_x + 48, card_y + 16), "TEMPO", font=f_app, fill=C_WHITE)
    draw.text((card_x + 48, card_y + 36), "Morning Alert", font=font(14), fill=C_GREY)

    # Message
    f_msg = font(19)
    lines = [
        "Good morning, Sofia.",
        "",
        "Your 9:00 AM meeting at",
        "campus is in 2h 15min.",
        "",
        "Traffic delay: 23 min",
        "on your usual route.",
        "",
        "TEMPO has adjusted your",
        "wake-up time.",
        "",
        "Your morning starts now.",
    ]
    my = card_y + 68
    for line in lines:
        if line == "Traffic delay: 23 min":
            draw.text((card_x + 14, my), line, font=f_msg, fill=C_RED_SOFT)
        elif line.startswith("TEMPO has"):
            draw.text((card_x + 14, my), line, font=f_msg, fill=C_GREEN)
        elif line:
            draw.text((card_x + 14, my), line, font=f_msg, fill=C_WHITE)
        my += 24 if line else 10

    return img


def scene_timeline(items_visible=7, highlight=None, override_departure=None):
    """Morning Timeline screen inside phone."""
    img, draw = new_frame((8, 10, 28))

    # Phone
    pw, ph = 320, 620
    px, py = (W - pw) // 2, 160
    draw_phone_mockup(img, draw, px, py, pw, ph, screen_color=(10, 13, 35))

    sx = px + 14
    sy = py + 44
    screen_w = pw - 28

    # Header bar
    rounded_rect(draw, sx, sy, sx + screen_w, sy + 56, 0, fill=(18, 26, 65))
    f_header = font(20, bold=True, futura=True)
    text_center(draw, sy + 16, "Morning Timeline", f_header, C_WHITE, shadow=False)

    # Date chip
    chip_x = sx + screen_w // 2 - 60
    rounded_rect(draw, chip_x, sy + 40, chip_x + 120, sy + 56, 8,
                 fill=(30, 50, 110))
    draw.text((chip_x + 8, sy + 42), "Today · Mon", font=font(14), fill=C_STEEL)

    all_items = [
        ("6:45", "Wake up"),
        ("6:55", "Shower (10m)"),
        ("7:05", "Coffee + phone (15m)"),
        ("7:20", "Breakfast (20m)"),
        ("7:40", "Get dressed (15m)"),
        ("7:55", "Leave for campus"),
        ("8:58", "Arrive — 2 min buffer"),
    ]
    if override_departure:
        all_items[5] = override_departure

    start_y = sy + 72
    item_h = 64          # taller to fit 2-line items
    dot_x_offset = 8

    for i, (time_str, label) in enumerate(all_items):
        if i >= items_visible:
            break
        iy = start_y + i * item_h
        is_done = (i < (highlight if highlight is not None else 0))
        is_active = (i == highlight)
        draw_timeline_item(draw, sx + dot_x_offset, iy,
                           time_str, label, done=is_done, active=is_active)
        # connector line — from bottom of dot to top of next dot
        if i < min(items_visible, len(all_items)) - 1 and i < len(all_items) - 1:
            line_color = C_GREEN if is_done else C_GREY
            draw_connector(draw, sx + dot_x_offset,
                           iy + 24 + 10,          # below dot
                           iy + item_h + 24 - 10, # above next dot
                           line_color)

    return img


def scene_kitchen(traffic_minutes=31):
    """7:10 AM kitchen with traffic alert."""
    img, draw = new_frame(C_CREAM)

    # Kitchen background
    # Wall
    draw.rectangle([0, 0, W, 600], fill=(240, 234, 218))
    # Counter
    draw.rectangle([0, 580, W, 650], fill=(180, 165, 140))
    draw.rectangle([0, 645, W, 680], fill=(150, 130, 105))
    # Floor
    draw.rectangle([0, 650, W, H], fill=(210, 198, 175))

    # Window
    draw.rectangle([220, 80, 500, 380], fill=(180, 220, 255))
    # Morning light gradient effect
    for i in range(20):
        alpha = 255 - i * 8
        c = (255, 220 + i // 3, 140 + i)
        draw.rectangle([220 + i, 80 + i, 500 - i, 380 - i], outline=c, width=1)
    draw.rectangle([220, 80, 500, 380], outline=(150, 130, 100), width=4)
    draw.line([(360, 80), (360, 380)], fill=(150, 130, 100), width=3)
    draw.line([(220, 230), (500, 230)], fill=(150, 130, 100), width=3)

    # Coffee mug on counter
    mug_x, mug_y = 120, 510
    # Mug body
    draw.rounded_rectangle([mug_x, mug_y, mug_x + 80, mug_y + 90],
                            radius=8, fill=(240, 230, 210))
    draw.rounded_rectangle([mug_x + 4, mug_y + 4, mug_x + 76, mug_y + 86],
                            radius=6, fill=(255, 245, 225))
    # Handle
    draw.arc([mug_x + 66, mug_y + 20, mug_x + 100, mug_y + 70],
             start=270, end=90, fill=(200, 190, 170), width=8)
    # Coffee liquid
    draw.ellipse([mug_x + 8, mug_y + 8, mug_x + 72, mug_y + 30],
                 fill=(100, 60, 20))
    # Steam
    for i, sx2 in enumerate([mug_x + 25, mug_x + 45, mug_x + 60]):
        for j in range(5):
            offset = math.sin((j + i) * 0.8) * 6
            y1 = mug_y - j * 14 - 10
            y2 = y1 - 12
            draw.line([(sx2 + int(offset), y1), (sx2 + int(offset * 0.5), y2)],
                      fill=(180, 170, 160), width=2)

    # TIME
    f_time = font(76, bold=True, futura=True)
    text_center(draw, 420, "7:10 AM", f_time, C_NAVY)
    f_sub = font(28)
    text_center(draw, 508, "Sofia is mid-coffee.", f_sub, (80, 70, 55))

    # Traffic notification banner sliding in from top
    banner_h = 130
    rounded_rect(draw, 30, 680, W - 30, 680 + banner_h, 16,
                 fill=C_NIGHT, outline=C_RED_SOFT, outline_width=2)

    # Warning icon
    draw.polygon([(70, 690 + 50), (110, 790 - 20), (150, 690 + 50)],
                 fill=C_RED_SOFT)
    draw.text((104, 706), "!", font=font(36, bold=True), fill=C_WHITE)

    f_alert = font(22, bold=True)
    f_alert2 = font(20)
    draw.text((170, 694), "Traffic Update", font=f_alert, fill=C_RED_SOFT)
    draw.text((170, 722),
              f"Delay now {traffic_minutes} minutes.", font=f_alert2, fill=C_WHITE)
    draw.text((170, 748),
              "New departure: 7:47 AM", font=f_alert2, fill=C_GOLD)
    draw.text((170, 774),
              "Consider leaving 8 min earlier.", font=font(18), fill=C_GREY)

    return img


def scene_departure_shift():
    """Timeline shifting — new departure time."""
    img, draw = new_frame((8, 10, 28))

    f_title = font(34, bold=True, futura=True)
    f_body = font(26)
    f_highlight = font(28, bold=True)

    text_center(draw, 80, "The timeline quietly shifts.", f_body, C_GREY)

    # Before
    rounded_rect(draw, 40, 150, W - 40, 310, 16, fill=(18, 25, 60))
    text_left(draw, 70, 165, "BEFORE", font(20, bold=True), C_GREY)
    draw.line([(70, 190), (W - 60, 190)], fill=(40, 50, 90), width=1)
    text_left(draw, 70, 202, "7:55 AM", font(26, bold=True), C_GREY)
    text_left(draw, 210, 202, "Leave for campus", font(24), C_GREY)
    text_left(draw, 70, 244, "8:58 AM", font(26, bold=True), C_GREY)
    text_left(draw, 210, 244, "Arrive", font(24), C_GREY)

    # Arrow
    for i in range(4):
        y = 330 + i * 12
        draw.line([(W // 2 - 2, y), (W // 2 - 2, y + 8)], fill=C_STEEL, width=3)
    draw.polygon([(W // 2 - 12, 372), (W // 2 + 8, 372), (W // 2 - 2, 390)],
                 fill=C_STEEL)
    text_center(draw, 396, "+8 minutes", font(20), C_STEEL)

    # After
    rounded_rect(draw, 40, 420, W - 40, 580, 16, fill=(15, 35, 25))
    text_left(draw, 70, 435, "ADJUSTED", font(20, bold=True), C_GREEN)
    draw.line([(70, 460), (W - 60, 460)], fill=(30, 70, 45), width=1)
    text_left(draw, 70, 472, "7:47 AM", font(26, bold=True), C_GOLD)
    text_left(draw, 210, 472, "Leave for campus", font(24), C_WHITE)
    text_left(draw, 70, 514, "8:58 AM", font(26, bold=True), C_GREEN)
    text_left(draw, 210, 514, "Arrive  ✓ on time", font(24), C_WHITE)

    # Caption
    text_center(draw, 620, "No alarm. No stress.", font(30, bold=True), C_WHITE)
    text_center(draw, 664, "Just a calm update.", font(28), C_GREY)

    text_center(draw, 740,
                "Sofia nods, takes one more sip,", font(24), C_GREY)
    text_center(draw, 774,
                "and finishes her coffee a little faster.", font(24), C_GREY)

    return img


def scene_arrival():
    """8:57 AM — campus parking lot."""
    img, draw = new_frame(C_CREAM)

    # Sky (morning)
    for i in range(500):
        t = i / 500
        r2 = int(180 + t * 60)
        g2 = int(210 + t * 30)
        b2 = int(240 + t * 10)
        draw.line([(0, i), (W, i)], fill=(r2, g2, b2))

    # Ground
    draw.rectangle([0, 500, W, H], fill=(150, 145, 135))
    draw.rectangle([0, 490, W, 515], fill=(100, 95, 90))

    # Campus building (simple)
    draw.rectangle([100, 180, 620, 490], fill=(200, 190, 175))
    draw.rectangle([100, 175, 620, 200], fill=(160, 150, 135))  # cornice
    # Windows
    for row in range(3):
        for col in range(5):
            wx = 130 + col * 100
            wy = 220 + row * 80
            draw.rectangle([wx, wy, wx + 60, wy + 50], fill=(180, 210, 240))
            draw.rectangle([wx, wy, wx + 60, wy + 50], outline=(130, 120, 110), width=2)
            draw.line([(wx + 30, wy), (wx + 30, wy + 50)], fill=(130, 120, 110), width=1)
    # Door
    draw.rectangle([320, 390, 400, 490], fill=(120, 100, 80))
    draw.rectangle([320, 390, 400, 490], outline=(100, 85, 65), width=2)
    draw.ellipse([393, 437, 402, 446], fill=(200, 170, 80))

    # Trees
    for tx in [50, 650]:
        draw.rectangle([tx - 8, 380, tx + 8, 500], fill=(80, 60, 40))
        draw.ellipse([tx - 40, 300, tx + 40, 400], fill=(60, 130, 60))
        draw.ellipse([tx - 30, 280, tx + 30, 370], fill=(80, 160, 70))

    # Time + caption
    f_time = font(76, bold=True, futura=True)
    f_cap = font(28)
    text_center(draw, 540, "8:57 AM", f_time, C_NAVY)
    text_center(draw, 628, "Campus parking lot.", f_cap, (60, 55, 50))

    rounded_rect(draw, 40, 680, W - 40, 780, 16,
                 fill=(20, 40, 20, 200))
    text_center(draw, 700, "3 minutes to spare.", font(32, bold=True), C_GREEN)
    text_center(draw, 742, "She made it.", font(28), C_WHITE)

    return img


def scene_she_didnt(lines_to_show=4):
    """Reflective text — what Sofia didn't have to do."""
    img, draw = new_frame(C_NIGHT)
    draw_stars(draw, n=50)

    f_big = font(34, bold=True)
    f_med = font(28)
    f_small = font(24)

    text_center(draw, 90, "She didn't...", font(42, bold=True, futura=True), C_GOLD)

    items = [
        ("✗", "think about traffic.", C_RED_SOFT),
        ("✗", "calculate her wake-up time.", C_RED_SOFT),
        ("✗", "juggle commute + routine", C_RED_SOFT),
        ("✗", "do math at 6:45 AM.", C_RED_SOFT),
    ]

    for i, (icon, text, color) in enumerate(items):
        if i >= lines_to_show:
            break
        y = 210 + i * 100
        rounded_rect(draw, 50, y, W - 50, y + 70, 14,
                     fill=(18, 14, 35), outline=(50, 30, 70), outline_width=1)
        draw.text((80, y + 16), icon, font=font(38, bold=True), fill=color)
        draw.text((130, y + 20), text, font=f_med, fill=C_WHITE)

    if lines_to_show >= 4:
        text_center(draw, 640, "She just followed a gentle timeline", f_small, C_GREY)
        text_center(draw, 676, "built for her, by her,", f_small, C_GREY)
        text_center(draw, 712, "before she was fully awake.", f_small, C_GREY)

    return img


def scene_narrator(lines, bg=C_NIGHT, accent=C_STEEL):
    """Simple narrator card with centered quote text."""
    img, draw = new_frame(bg)
    if bg == C_NIGHT:
        draw_stars(draw, n=40)

    # Decorative accent bar
    draw.rectangle([W // 2 - 40, 160, W // 2 + 40, 164], fill=accent)

    y = 200
    for line in lines:
        if line.startswith("**") and line.endswith("**"):
            # Bold line
            text = line[2:-2]
            f = font(34, bold=True)
            c = C_WHITE
        elif line.startswith("*") and line.endswith("*"):
            # Italic / accent
            text = line[1:-1]
            f = font(30)
            c = accent
        elif line == "":
            y += 30
            continue
        else:
            text = line
            f = font(28)
            c = C_GREY if bg == C_NIGHT else C_NAVY
        text_center(draw, y, text, f, c, shadow=(bg == C_NIGHT))
        bbox = draw.textbbox((0, 0), text, font=f)
        y += (bbox[3] - bbox[1]) + 18

    # Bottom accent bar
    draw.rectangle([W // 2 - 40, H - 170, W // 2 + 40, H - 166], fill=accent)

    return img


def scene_future_vision():
    """Future vision — Apple Watch integration."""
    img, draw = new_frame(C_DAWN)
    draw_stars(draw, n=80)

    f_title = font(38, bold=True, futura=True)
    f_sub = font(26)
    f_small = font(22)

    text_center(draw, 60, "Future Vision", f_title, C_GOLD)
    draw.line([(W // 2 - 100, 114), (W // 2 + 100, 114)], fill=C_GOLD, width=1)
    text_center(draw, 128, "When TEMPO meets your Apple Watch", f_sub, C_GREY)

    features = [
        ("Accelerometer detects you woke up",
         "Low-variance signal → sudden spike = sitting up"),
        ("Timeline recalculates from real wake time",
         "Not from the scheduled alarm — from now"),
        ("Learns your Monday shower is 18 minutes",
         "Detects pattern. Adjusts. Says nothing."),
        ("Notices you always leave 5 min late",
         "Builds in a \"Sofia buffer\" automatically"),
    ]

    y = 200
    for title, desc in features:
        rounded_rect(draw, 36, y, W - 36, y + 105, 14,
                     fill=(18, 22, 52), outline=(40, 60, 120), outline_width=1)
        draw.ellipse([54, y + 32, 80, y + 58], fill=C_STEEL)
        draw.text((90, y + 16), title, font=font(22, bold=True), fill=C_WHITE)
        wrap_text(draw, 90, y + 46, desc, font(20), W - 130, color=C_GREY)
        y += 120

    text_center(draw, y + 20, "This is implicit interaction.", font(28, bold=True), C_GOLD)
    text_center(draw, y + 60, "The system learns. You just live.", font(24), C_GREY)

    return img


def scene_that_is_tempo():
    """Closing card."""
    img, draw = new_frame(C_NAVY)
    draw_stars(draw, n=60)

    # TEMPO circle logo
    cx, cy = W // 2, 400
    r = 120
    for i in range(20, 0, -1):
        alpha = 8 + i * 3
        draw.ellipse([cx - r - i * 4, cy - r - i * 4,
                      cx + r + i * 4, cy + r + i * 4],
                     fill=(10 + i, 30 + i * 2, 70 + i * 3))
    draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=C_STEEL)
    f_logo = font(110, bold=True, futura=True)
    bbox = draw.textbbox((0, 0), "T", font=f_logo)
    draw.text((cx - (bbox[2] - bbox[0]) // 2 - 2,
               cy - (bbox[3] - bbox[1]) // 2 - 4),
              "T", font=f_logo, fill=C_WHITE)

    text_center(draw, 556, "That's TEMPO.", font(52, bold=True, futura=True), C_WHITE)
    text_center(draw, 624, "That's ubiquitous computing.", font(30, futura=True), C_STEEL)
    text_center(draw, 688, "That's what we built —", font(26), C_GREY)
    text_center(draw, 720, "and what we're building toward.", font(26), C_GREY)

    draw.line([(W // 2 - 80, 790), (W // 2 + 80, 790)], fill=C_STEEL, width=1)

    text_center(draw, 820, "CMSI — Ubiquitous Computing", font(22), C_GREY)
    text_center(draw, 854, "Milestone 4 · May 2026", font(22), C_GREY)

    return img


# ─── NARRATION SCRIPTS ────────────────────────────────────────────────────────

NARRATIONS = {
    "title": (
        "TEMPO. A morning companion app that thinks ahead. "
        "This is the story of one morning it got right."
    ),
    "problem": (
        "Every morning, Sofia faces the same invisible math problem. "
        "She has a nine AM meeting. "
        "She needs to shower, make coffee, eat breakfast, and sit in traffic. "
        "The question is always the same — how early do I need to wake up? "
        "Most days, she guesses wrong."
    ),
    "bedroom": (
        "Six forty-five AM. Sofia's bedroom. It's still dark outside."
    ),
    "buzz": (
        "Her phone vibrates — not a harsh alarm — just a soft nudge from TEMPO."
    ),
    "notification": (
        "Good morning Sofia. Your nine AM meeting at campus is in two hours and fifteen minutes. "
        "There's a twenty-three minute traffic delay on your usual route. "
        "TEMPO has adjusted your wake-up time. Your morning starts now."
    ),
    "tempo_knew": (
        "TEMPO already knew about the traffic. "
        "It already knew her routine. "
        "It had already done every calculation she'd have fumbled through half-asleep. "
        "All she had to do was wake up."
    ),
    "timeline_reveal": (
        "Here's her morning. Seven steps. Every minute accounted for."
    ),
    "routine_how": (
        "She had told TEMPO her routine once, in plain English. "
        "Ten minutes to shower. Fifteen for coffee and her phone. "
        "Twenty for breakfast. Fifteen to get dressed. "
        "TEMPO parsed every word and built the timeline automatically."
    ),
    "kitchen": (
        "Seven ten AM. Sofia is mid-coffee."
    ),
    "traffic_update": (
        "Her phone lights up — no sound, just a gentle glow. "
        "Traffic update: delay now thirty-one minutes. "
        "Consider leaving eight minutes earlier. "
        "New departure, seven forty-seven AM."
    ),
    "shift": (
        "The timeline shifts quietly. Eight minutes earlier. "
        "No stress. No recalculation. "
        "Just a calm update at the edge of her awareness. "
        "Sofia nods and finishes her coffee a little faster."
    ),
    "calm_tech": (
        "This is what the course calls Calm Technology. "
        "Mark Weiser said technology should move between the center "
        "and the periphery of attention. "
        "A good system informs without demanding focus. "
        "TEMPO lives at the periphery — "
        "it tells you what you need to know, before you need to know it."
    ),
    "updated_tl": (
        "New plan: leave at seven forty-seven. Still on track."
    ),
    "arrival": (
        "Eight fifty-seven AM. Campus parking lot. Three minutes to spare."
    ),
    "she_didnt": (
        "She didn't think about traffic. "
        "She didn't calculate her wake-up time. "
        "She didn't juggle commute time and routine steps in her head "
        "at a quarter to seven in the morning. "
        "She just followed a gentle timeline that had been built for her, "
        "before she was fully awake."
    ),
    "cognitive": (
        "This is Cognitive Load Theory in a morning routine. "
        "Sweller showed in 1988 that human working memory is limited. "
        "We can't hold every variable at once. "
        "TEMPO carries the mental weight so Sofia doesn't have to."
    ),
    "future": (
        "And this is just the beginning. "
        "With Apple Watch integration, TEMPO could detect from your accelerometer data "
        "exactly when you wake up. "
        "It could learn that your Monday showers always take longer. "
        "It could adapt your morning in real time, without you ever touching the app. "
        "That is implicit interaction — the system learns from what you do, "
        "not from what you tell it."
    ),
    "path": (
        "The prototype is incomplete. The backend is not yet built. "
        "But the design rationale is sound. "
        "Sense. Infer. Present. "
        "And then disappear into the morning."
    ),
    "closing": (
        "That's TEMPO. That's ubiquitous computing. "
        "That's what we built — and what we're building toward."
    ),
}


# ─── TTS GENERATION ───────────────────────────────────────────────────────────

def make_tts(key, tts_dir, voice="Samantha", rate=165):
    """Generate TTS for a narration key. Returns (wav_path, duration_s)."""
    text = NARRATIONS[key]
    aiff_path = os.path.join(tts_dir, f"{key}.aiff")
    wav_path  = os.path.join(tts_dir, f"{key}.wav")
    subprocess.run(
        ["say", "-v", voice, "-r", str(rate), "-o", aiff_path, text],
        check=True, capture_output=True
    )
    subprocess.run(
        ["ffmpeg", "-y", "-i", aiff_path, "-ar", "44100", "-ac", "1", wav_path],
        check=True, capture_output=True
    )
    os.remove(aiff_path)
    result = subprocess.run(
        ["ffprobe", "-v", "quiet", "-show_entries", "format=duration",
         "-of", "default=noprint_wrappers=1:nokey=1", wav_path],
        capture_output=True, text=True
    )
    dur = float(result.stdout.strip())
    return wav_path, dur


def pre_generate_tts(tts_dir):
    """Generate all clips. Returns {key: (wav_path, duration_s)}."""
    os.makedirs(tts_dir, exist_ok=True)
    clips = {}
    keys = list(NARRATIONS.keys())
    print(f"  Generating {len(keys)} TTS clips...")
    for key in keys:
        path, dur = make_tts(key, tts_dir)
        clips[key] = (path, dur)
        print(f"    {key}: {dur:.1f}s")
    return clips


# ─── AUDIO UTILITIES ──────────────────────────────────────────────────────────

def load_wav_mono(path, target_sr=44100):
    import wave as wm
    with wm.open(path) as wf:
        ch = wf.getnchannels()
        sw = wf.getsampwidth()
        fr = wf.getframerate()
        raw = wf.readframes(wf.getnframes())
    dtype = np.int16 if sw == 2 else np.int32
    scale = 32768.0 if sw == 2 else 2147483648.0
    data = np.frombuffer(raw, dtype=dtype).astype(np.float64) / scale
    if ch == 2:
        data = (data[::2] + data[1::2]) / 2.0
    return data


def save_wav_mono(data, path, sr=44100):
    import wave as wm
    pcm = np.clip(data, -1.0, 1.0)
    pcm = (pcm * 32767).astype(np.int16)
    with wm.open(path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())


# ─── HAPPY MUSIC SYNTHESIS ────────────────────────────────────────────────────

def generate_happy_music(duration_s, output_path):
    """Upbeat arpeggiated C-major pop track — bright and cheerful."""
    sr = 44100
    n  = int(sr * duration_s)
    result = np.zeros(n, dtype=np.float64)
    t_full = np.linspace(0, duration_s, n, endpoint=False)

    BPM     = 104
    beat    = 60.0 / BPM        # 0.577s
    bar     = beat * 4           # 4/4 time

    def marimba(freq, start_s, dur_s, amp=0.18):
        """Bell-like marimba tone: fast attack, quick decay."""
        s = int(start_s * sr)
        e = min(int((start_s + dur_s) * sr), n)
        length = e - s
        if length <= 0:
            return
        tt = t_full[s:e]
        wave = np.sin(2 * np.pi * freq * tt)
        wave += 0.35 * np.sin(2 * np.pi * freq * 2 * tt)
        wave += 0.10 * np.sin(2 * np.pi * freq * 4 * tt)
        env = np.exp(-3.5 * np.linspace(0, dur_s, length))   # exponential decay
        atk = min(int(0.012 * sr), length)
        env[:atk] *= np.linspace(0, 1, atk)
        result[s:e] += wave * env * amp

    def bass_note(freq, start_s, dur_s, amp=0.14):
        s = int(start_s * sr)
        e = min(int((start_s + dur_s) * sr), n)
        length = e - s
        if length <= 0:
            return
        tt = t_full[s:e]
        wave = np.sin(2 * np.pi * freq * tt)
        wave += 0.20 * np.sin(2 * np.pi * freq * 2 * tt)
        env = np.ones(length)
        atk = min(int(0.02 * sr), length // 2)
        rel = min(int(0.15 * sr), length // 2)
        env[:atk] *= np.linspace(0, 1, atk)
        env[-rel:] *= np.linspace(1, 0, rel)
        result[s:e] += wave * env * amp

    # Chord progression: C → G → Am → F  (repeating)
    # Each chord = 1 bar (4 beats)
    # Arpeggios: play root, 3rd, 5th, octave on beats 1,2,3,4 of each bar
    chords = [
        # (bass_freq, [arp note 1, arp note 2, arp note 3, arp note 4])
        (65.41,  [261.63, 329.63, 392.00, 523.25]),  # C: C2 bass / C4 E4 G4 C5
        (98.00,  [196.00, 246.94, 293.66, 392.00]),  # G: G2 bass / G3 B3 D4 G4
        (110.00, [220.00, 261.63, 329.63, 440.00]),  # Am: A2 bass / A3 C4 E4 A4
        (87.31,  [174.61, 220.00, 261.63, 349.23]),  # F: F2 bass / F3 A3 C4 F4
    ]

    pos = 0.0
    while pos < duration_s:
        for bass_f, arps in chords:
            if pos >= duration_s:
                break
            bass_note(bass_f, pos,          beat * 2, amp=0.12)
            bass_note(bass_f, pos + beat*2, beat * 2, amp=0.10)
            for b, freq in enumerate(arps):
                marimba(freq, pos + b * beat, beat * 0.82, amp=0.15)
                # Add a softer upper octave shimmer on beat 1
                if b == 0:
                    marimba(freq * 2, pos, beat * 0.5, amp=0.06)
            pos += bar

    # Bright melody over chords (pentatonic: C D E G A)
    penta = [261.63, 293.66, 329.63, 392.00, 440.00,
             523.25, 587.33, 659.26, 784.00, 880.00]
    melody_pattern = [4, 6, 4, 3, 2, 4, 6, 8, 6, 4,
                      3, 4, 6, 4, 2, 3, 4, 6, 8, 6]
    pos = beat * 2   # melody starts after 2 beats of intro
    for i, idx in enumerate(melody_pattern * 6):
        if pos >= duration_s:
            break
        freq = penta[idx % len(penta)]
        dur  = beat * (1.5 if i % 4 == 3 else 0.85)
        marimba(freq, pos, dur, amp=0.13)
        pos += beat * (2 if i % 4 == 3 else 1)

    # Normalise + 2s fade-in / 3s fade-out
    mx = np.max(np.abs(result)) or 1.0
    result /= mx
    result *= 0.75
    fi = min(int(2 * sr), n)
    result[:fi] *= np.linspace(0, 1, fi)
    fo = min(int(3 * sr), n)
    result[-fo:] *= np.linspace(1, 0, fo)

    save_wav_mono(result, output_path, sr)
    print(f"  Happy music → {output_path}  ({duration_s:.0f}s)")


# ─── AUDIO ASSEMBLY (TTS + ducked music) ──────────────────────────────────────

def assemble_audio(audio_events, music_path, output_path, total_s, sr=44100):
    """
    audio_events: list of (start_s, wav_path, duration_s)
    Mixes TTS narration over music, ducking music to 12% under speech.
    """
    n = int(sr * total_s)
    track = np.zeros(n, dtype=np.float64)

    # Build duck-volume envelope for music (1.0 = full, 0.12 = ducked)
    music_vol = np.ones(n, dtype=np.float64) * 0.42

    for start_s, wav_path, tts_dur in audio_events:
        # Place TTS
        tts_data = load_wav_mono(wav_path, sr)
        s = int(start_s * sr)
        e = min(s + len(tts_data), n)
        track[s:e] += tts_data[:e - s] * 0.92

        # Duck music: ramp down 0.3s before speech, ramp up 0.4s after
        duck_s = max(0, int((start_s - 0.3) * sr))
        duck_e = min(n, int((start_s + tts_dur + 0.4) * sr))
        ramp_len = int(0.3 * sr)
        music_vol[duck_s:duck_e] = 0.12
        if duck_s > 0:
            r = min(ramp_len, duck_s)
            music_vol[duck_s - r:duck_s] = np.linspace(0.42, 0.12, r)
        if duck_e < n:
            r = min(ramp_len, n - duck_e)
            music_vol[duck_e:duck_e + r] = np.linspace(0.12, 0.42, r)

    # Add music
    music_data = load_wav_mono(music_path, sr)
    ml = min(len(music_data), n)
    track[:ml] += music_data[:ml] * music_vol[:ml]

    # Master normalise
    mx = np.max(np.abs(track)) or 1.0
    track = track / mx * 0.90

    save_wav_mono(track, output_path, sr)
    print(f"  Final audio → {output_path}")


# ─── ASSEMBLE ALL SCENES ─────────────────────────────────────────────────────

def generate_music(duration_s, output_path):
    """Synthesise a calm ambient track using numpy sine waves."""
    import wave as wav_module
    import numpy as np

    sr = 44100
    n = int(sr * duration_s)
    result = np.zeros(n, dtype=np.float64)
    t_full = np.linspace(0, duration_s, n, endpoint=False)

    def add_tone(freq, start_s, dur_s, amp=0.25, attack=2.0, release=2.0, harmonics=True):
        s = int(start_s * sr)
        e = min(int((start_s + dur_s) * sr), n)
        length = e - s
        if length <= 0:
            return
        tt = t_full[s:e]
        wave = np.sin(2 * np.pi * freq * tt)
        if harmonics:
            wave += 0.25 * np.sin(2 * np.pi * freq * 2 * tt)
            wave += 0.08 * np.sin(2 * np.pi * freq * 3 * tt)
        env = np.ones(length)
        atk = min(int(attack * sr), length // 2)
        rel = min(int(release * sr), length // 2)
        if atk > 0:
            env[:atk] = np.linspace(0, 1, atk)
        if rel > 0:
            env[-rel:] *= np.linspace(1, 0, rel)
        result[s:e] += wave * env * amp

    # Chord loop: 8 s per chord, Cmaj → Fmaj → Am → Gmaj
    chords = [
        (130.81, [261.63, 329.63, 392.00]),  # Cmaj
        (174.61, [349.23, 440.00, 523.25]),  # Fmaj
        (220.00, [261.63, 329.63, 440.00]),  # Am
        (196.00, [392.00, 493.88, 587.33]),  # Gmaj
    ]
    pos = 0.0
    while pos < duration_s:
        for bass_f, tones in chords:
            if pos >= duration_s:
                break
            add_tone(bass_f, pos, 8.0, amp=0.12, attack=2.5, release=2.5)
            for f in tones:
                add_tone(f, pos, 8.0, amp=0.06, attack=3.5, release=2.5)
            pos += 8.0

    # Gentle melody (pentatonic over C major)
    melody = [
        (392.00,  2, 3.5), (440.00,  6, 2.5), (392.00, 10, 4),
        (329.63, 15, 3),   (392.00, 19, 2.5), (440.00, 22, 3),
        (523.25, 26, 4.5), (493.88, 32, 3),   (440.00, 36, 4.5),
        (392.00, 42, 5),
        (392.00, 52, 3.5), (440.00, 56, 2.5), (392.00, 60, 4),
        (329.63, 65, 3),   (392.00, 69, 2.5), (440.00, 72, 3),
        (523.25, 76, 4.5), (493.88, 82, 3),   (440.00, 86, 4.5),
        (392.00, 92, 6),
        (329.63,104, 3.5), (392.00,108, 2.5), (440.00,112, 4),
        (392.00,117, 3),   (329.63,121, 2.5), (261.63,125, 6),
        (329.63,132, 3.5), (392.00,136, 4),   (440.00,141, 3.5),
    ]
    for freq, start, dur in melody:
        if start < duration_s:
            add_tone(freq, start, min(dur, duration_s - start),
                     amp=0.10, attack=0.4, release=0.6, harmonics=False)

    # Normalise + fade-out last 3 seconds
    mx = np.max(np.abs(result)) or 1.0
    result /= mx
    result *= 0.82
    fade_len = min(int(3 * sr), n)
    result[-fade_len:] *= np.linspace(1, 0, fade_len)

    pcm = (result * 32767).astype(np.int16)
    with wav_module.open(output_path, 'w') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    print(f"  Music saved → {output_path}")


# ─── ASSEMBLE ALL SCENES ─────────────────────────────────────────────────────

def build_video(tts):
    """
    tts: dict {key: (wav_path, duration_s)}
    Returns audio_events: list of (start_s, wav_path, duration_s)
    """
    print(f"Writing frames to: {FRAMES_DIR}")
    audio_events = []
    scene_num = [0]
    black = Image.new("RGB", (W, H), (0, 0, 0))

    def progress(label):
        scene_num[0] += 1
        t = frame_index[0] / FPS
        print(f"  [{scene_num[0]}] {label}  ({t:.1f}s)")

    def V(key):
        """Return hold duration for a voiced scene: tts_dur + padding."""
        _, dur = tts[key]
        return max(3.5, dur + 1.4)

    def voice_at(key, lead=0.35):
        """Record audio event starting 'lead' seconds from now."""
        wav, dur = tts[key]
        start_s = frame_index[0] / FPS + lead
        audio_events.append((start_s, wav, dur))

    def narrator_scene(prev_img, lines, key, bg=C_NIGHT, accent=C_STEEL):
        img = scene_narrator(lines, bg=bg, accent=accent)
        fade_between(prev_img, img, 0.6)
        voice_at(key)
        emit(img, V(key))
        return img

    # ── 0: Fade in + Title ──────────────────────────────────────────────
    title_img = scene_title()
    fade_between(black, title_img, 1.0)
    voice_at("title")
    emit(title_img, V("title"))
    progress("Title card")

    # ── 1: Narrator — the problem ────────────────────────────────────────
    n1 = narrator_scene(title_img, [
        "**Every morning, Sofia faces",
        "**the same invisible math problem.**",
        "",
        "Meeting at 9:00 AM.",
        "Shower. Coffee. Breakfast. Traffic.",
        "",
        "*How early do I need to wake up?*",
        "",
        "Most days, she guesses wrong.",
    ], key="problem")
    progress("Narrator: the problem")

    # ── 2: Bedroom ───────────────────────────────────────────────────────
    bed_img = scene_bedroom()
    fade_between(n1, bed_img, 0.8)
    voice_at("bedroom")
    emit(bed_img, V("bedroom") + 1.5)
    progress("Bedroom")

    # ── 3: Phone buzz animation ───────────────────────────────────────────
    for prog in [0.1, 0.35, 0.65, 1.0]:
        pimg = scene_phone_buzz(progress=prog)
        if prog == 0.35:
            voice_at("buzz")
        emit(pimg, 0.7)
    progress("Phone buzz")

    # ── 4: Full notification ──────────────────────────────────────────────
    notif_img = scene_notification_full()
    fade_between(scene_phone_buzz(1.0), notif_img, 0.5)
    voice_at("notification")
    emit(notif_img, V("notification"))
    progress("Full notification")

    # ── 5: Narrator — TEMPO already knew ─────────────────────────────────
    n5 = narrator_scene(notif_img, [
        "TEMPO already knew about the traffic.",
        "",
        "It already knew her routine.",
        "",
        "It already did the math.",
        "",
        "*Sofia just had to wake up.*",
    ], key="tempo_knew", accent=C_GOLD)
    progress("Narrator: TEMPO already knew")

    # ── 6: Timeline reveal ───────────────────────────────────────────────
    tl_base = scene_timeline(items_visible=0)
    fade_between(n5, tl_base, 0.5)
    voice_at("timeline_reveal")
    emit(tl_base, 0.6)
    for ni in range(1, 8):
        tl = scene_timeline(items_visible=ni)
        fade_between(scene_timeline(ni - 1), tl, 0.35)
        emit(tl, 1.1)
    tl_full = scene_timeline(items_visible=7)
    emit(tl_full, max(1.5, V("timeline_reveal") - 8 * 1.1))
    progress("Timeline reveal")

    # ── 7: Narrator — routine parsing ────────────────────────────────────
    n7 = narrator_scene(tl_full, [
        "Sofia told TEMPO her routine once.",
        "In plain English.",
        "",
        "*\"10 min shower. 15 min coffee.*",
        "*20 min breakfast. 15 to get ready.\"*",
        "",
        "TEMPO parsed it.",
        "TEMPO remembered it.",
        "**TEMPO did the math.**",
    ], key="routine_how", accent=C_STEEL)
    progress("Narrator: routine parsing")

    # ── 8: Kitchen (traffic 23 min) ──────────────────────────────────────
    kitchen_img = scene_kitchen(traffic_minutes=23)
    fade_between(n7, kitchen_img, 0.7)
    voice_at("kitchen")
    emit(kitchen_img, V("kitchen") + 1.5)
    progress("Kitchen")

    # ── 9: Traffic worsens ───────────────────────────────────────────────
    kitchen_img2 = scene_kitchen(traffic_minutes=31)
    fade_between(kitchen_img, kitchen_img2, 0.6)
    voice_at("traffic_update")
    emit(kitchen_img2, V("traffic_update"))
    progress("Traffic update")

    # ── 10: Departure shift ───────────────────────────────────────────────
    shift_img = scene_departure_shift()
    fade_between(kitchen_img2, shift_img, 0.7)
    voice_at("shift")
    emit(shift_img, V("shift"))
    progress("Departure shift")

    # ── 11: Narrator — Calm Tech ──────────────────────────────────────────
    n11 = narrator_scene(shift_img, [
        "No alarm. No alert sound.",
        "No notification demanding attention.",
        "",
        "Just a quiet update",
        "at the edge of her awareness.",
        "",
        "*Calm Technology.*",
        "",
        "Weiser called it the periphery.",
        "TEMPO lives there.",
    ], key="calm_tech", accent=C_STEEL)
    progress("Narrator: Calm Technology")

    # ── 12: Updated timeline ──────────────────────────────────────────────
    tl_updated = scene_timeline(items_visible=7,
                                override_departure=("7:47", "Leave (adjusted)"))
    fade_between(n11, tl_updated, 0.6)
    voice_at("updated_tl")
    emit(tl_updated, V("updated_tl") + 1.5)
    progress("Updated timeline")

    # ── 13: Arrival ───────────────────────────────────────────────────────
    arrival_img = scene_arrival()
    fade_between(tl_updated, arrival_img, 0.8)
    voice_at("arrival")
    emit(arrival_img, V("arrival") + 2.0)
    progress("Arrival")

    # ── 14: She didn't... ─────────────────────────────────────────────────
    voice_at("she_didnt")
    for ni in range(1, 5):
        sd = scene_she_didnt(ni)
        if ni == 1:
            fade_between(arrival_img, sd, 0.6)
        else:
            fade_between(scene_she_didnt(ni - 1), sd, 0.4)
        emit(sd, 1.6)
    emit(scene_she_didnt(4), max(2.0, V("she_didnt") - 4 * 1.6))
    progress("She didn't...")

    # ── 15: Narrator — Cognitive Load ────────────────────────────────────
    n15 = narrator_scene(scene_she_didnt(4), [
        "This is Cognitive Load Theory",
        "in a morning routine.",
        "",
        "The system carries the weight",
        "so the human doesn't have to.",
        "",
        "*Sweller, 1988.*",
        "*Weiser, 1991.*",
        "*Sofia, 2026.*",
    ], key="cognitive", accent=C_GOLD)
    progress("Narrator: Cognitive Load")

    # ── 16: Future vision ─────────────────────────────────────────────────
    future_img = scene_future_vision()
    fade_between(n15, future_img, 0.8)
    voice_at("future")
    emit(future_img, V("future"))
    progress("Future vision")

    # ── 17: Narrator — path forward ───────────────────────────────────────
    n17 = narrator_scene(future_img, [
        "The prototype is incomplete.",
        "The backend is not yet built.",
        "",
        "But the design is sound.",
        "",
        "And the path forward is clear:",
        "",
        "*Sense. Infer. Present.*",
        "*Disappear into the morning.*",
    ], key="path", accent=C_STEEL)
    progress("Narrator: path forward")

    # ── 18: Closing card ──────────────────────────────────────────────────
    final_img = scene_that_is_tempo()
    fade_between(n17, final_img, 1.0)
    voice_at("closing")
    emit(final_img, V("closing") + 2.0)
    fade_between(final_img, black, 1.5)
    emit(black, 0.5)
    progress("Closing card")

    total_frames = frame_index[0]
    duration = total_frames / FPS
    print(f"\nTotal frames: {total_frames}  ({duration:.1f}s / {duration/60:.1f} min)")
    return audio_events


# ─── RENDER WITH FFMPEG ───────────────────────────────────────────────────────

def render_video(audio_events):
    total_s = frame_index[0] / FPS + 2.0
    tmp = tempfile.mkdtemp(prefix="tempo_audio_")
    music_path = os.path.join(tmp, "music.wav")
    mixed_path = os.path.join(tmp, "mixed.wav")

    print(f"\nGenerating {total_s:.0f}s happy music...")
    generate_happy_music(total_s, music_path)

    print("Mixing narration + music...")
    assemble_audio(audio_events, music_path, mixed_path, total_s)

    os.makedirs(os.path.dirname(OUTPUT) or ".", exist_ok=True)
    cmd = [
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", os.path.join(FRAMES_DIR, "frame_%06d.png"),
        "-i", mixed_path,
        "-c:v", "libx264",
        "-preset", "medium",
        "-crf", "20",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-shortest",
        "-movflags", "+faststart",
        OUTPUT,
    ]
    print(f"Encoding video → {OUTPUT}")
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        print("ffmpeg error:", result.stderr[-2000:])
    else:
        size = os.path.getsize(OUTPUT) / 1024 / 1024
        print(f"\nDone!  {size:.1f} MB  →  {OUTPUT}")
    shutil.rmtree(tmp, ignore_errors=True)


# ─── MAIN ─────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    tts_dir = tempfile.mkdtemp(prefix="tempo_tts_")
    try:
        print("Step 1/3 — Generating voice-over clips...")
        tts = pre_generate_tts(tts_dir)

        print("\nStep 2/3 — Rendering animation frames...")
        audio_events = build_video(tts)

        print("\nStep 3/3 — Mixing audio + encoding video...")
        render_video(audio_events)
    finally:
        print(f"\nCleaning up temp files...")
        shutil.rmtree(FRAMES_DIR, ignore_errors=True)
        shutil.rmtree(tts_dir, ignore_errors=True)
