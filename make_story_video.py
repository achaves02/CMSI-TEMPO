"""
TEMPO Story — "A Morning with TEMPO"
Illustrated drawn short film. 720x1280, 24 fps.
"""
import os, math, subprocess, shutil, tempfile, random
import numpy as np
from PIL import Image, ImageDraw, ImageFont

# ── CONFIG ─────────────────────────────────────────────────────────────────
W, H   = 720, 1280
FPS    = 24
OUTPUT = "/Users/amandachaves/Desktop/CMSI - Project/tempo-export/TEMPO-Story.mp4"
FRAMES_DIR = tempfile.mkdtemp(prefix="tempo_story_")

# ── FONTS ──────────────────────────────────────────────────────────────────
def font(size, bold=False, futura=False):
    paths = {
        "futura": "/System/Library/Fonts/Supplemental/Futura.ttc",
        "bold":   "/System/Library/Fonts/HelveticaNeue.ttc",
        "reg":    "/System/Library/Fonts/Helvetica.ttc",
    }
    key = "futura" if futura else ("bold" if bold else "reg")
    try:    return ImageFont.truetype(paths[key], size)
    except: return ImageFont.load_default()

# ── COLOURS ────────────────────────────────────────────────────────────────
CREAM        = (255, 250, 235)
WALL_DAY     = (252, 238, 210)
WALL_NIGHT   = (22, 18, 50)
WALL_KITCHEN = (236, 246, 230)
FLOOR_WOOD   = (175, 124, 72)
FLOOR_TILE   = (212, 204, 186)
BED_FRAME    = (85, 60, 35)
BLANKET      = (122, 172, 218)
BLANKET_DK   = (92, 138, 185)
PILLOW_C     = (240, 232, 216)
NIGHTSTAND   = (112, 85, 55)
SOFA_MAIN    = (175, 105, 80)
SOFA_DK      = (145, 82, 60)
SKIN         = (236, 175, 118)
SKIN_DK      = (195, 135, 84)
HAIR         = (34, 18, 5)
HAIR_H       = (55, 32, 12)
EYE_W        = (248, 246, 242)
EYE_D        = (34, 24, 12)
CHEEK        = (228, 145, 125)
LIPS         = (170, 70, 70)
PJ_BLUE      = (158, 202, 236)
PJ_DK        = (106, 150, 195)
SHIRT_NAVY   = (30, 50, 110)
JEANS_C      = (60, 90, 150)
PHONE_DARK   = (18, 20, 34)
SCREEN_BG    = (10, 13, 32)
TEMPO_BLUE   = (47, 112, 185)
TEMPO_LT     = (96, 156, 222)
UI_GREEN     = (68, 196, 126)
UI_RED       = (226, 76, 76)
UI_GOLD      = (254, 194, 76)
UI_GREY      = (136, 140, 160)
UI_WHITE     = (248, 246, 242)
OUTLINE      = (14, 10, 5)
CAP_BG       = (255, 253, 242)
STAR_C       = (250, 245, 205)
SPEECH_BG    = (255, 255, 248)

# ── FRAME HELPERS ──────────────────────────────────────────────────────────
_fi = [0]

def new_frame(bg=CREAM):
    img = Image.new("RGB", (W, H), bg)
    return img, ImageDraw.Draw(img)

def save_frame(img):
    img.save(os.path.join(FRAMES_DIR, f"frame_{_fi[0]:06d}.png"))
    _fi[0] += 1

def emit(img, dur_s):
    for _ in range(max(1, int(dur_s * FPS))): save_frame(img)

def fade(a, b, dur_s=0.5):
    n = max(1, int(dur_s * FPS))
    for i in range(n): save_frame(Image.blend(a, b, i / n))

# ── OUTLINED SHAPE HELPERS ─────────────────────────────────────────────────
OW = 3

def oe(draw, bbox, fill, ow=OW):
    x0,y0,x1,y1 = bbox
    draw.ellipse([x0-ow,y0-ow,x1+ow,y1+ow], fill=OUTLINE)
    draw.ellipse(bbox, fill=fill)

def orr(draw, bbox, r, fill, ow=OW):
    x0,y0,x1,y1 = bbox
    draw.rounded_rectangle([x0-ow,y0-ow,x1+ow,y1+ow], radius=r+ow, fill=OUTLINE)
    draw.rounded_rectangle(bbox, radius=r, fill=fill)

def opoly(draw, pts, fill, ow=4):
    draw.polygon(pts, fill=fill)
    draw.polygon(pts, outline=OUTLINE, width=ow)

def oline(draw, pts, color, w=5):
    draw.line(pts, fill=OUTLINE, width=w+3)
    draw.line(pts, fill=color, width=w)

def text_c(draw, y, text, fnt, color=(20,15,8), shadow=False):
    bb = draw.textbbox((0,0), text, font=fnt)
    x = (W - (bb[2]-bb[0])) // 2
    if shadow: draw.text((x+2, y+2), text, font=fnt, fill=(0,0,0,80))
    draw.text((x, y), text, font=fnt, fill=color)

def text_l(draw, x, y, text, fnt, color=(20,15,8)):
    draw.text((x, y), text, font=fnt, fill=color)

def wrap_draw(draw, x, y, text, fnt, max_w, color=(20,15,8), gap=6):
    for word in text.split():
        bb = draw.textbbox((0,0), word, font=fnt)
        ww = bb[2]-bb[0]
        if x + ww > max_w:
            x = draw.textbbox((0,0), " ", font=fnt)[0]
            y += (bb[3]-bb[1]) + gap
        draw.text((x, y), word+" ", font=fnt, fill=color)
        x += ww + draw.textbbox((0,0)," ",font=fnt)[2]
    return y

# ── CAPTION BOX ────────────────────────────────────────────────────────────

def caption(draw, text, y=H-160, sub=None, color=OUTLINE, bg=CAP_BG):
    bh = 100 if sub else 72
    draw.rounded_rectangle([30, y, W-30, y+bh], radius=14, fill=OUTLINE)
    draw.rounded_rectangle([34, y+4, W-34, y+bh-4], radius=12, fill=bg)
    f = font(28, bold=True)
    text_c(draw, y+12, text, f, color)
    if sub:
        text_c(draw, y+50, sub, font(22), (80,70,55))

def speech_bubble(draw, text, bx, by, tail_x, tail_y, w=260, fnt_size=22):
    fnt = font(fnt_size)
    lines, cur = [], ""
    for word in text.split():
        test = (cur+" "+word).strip()
        bb = draw.textbbox((0,0), test, font=fnt)
        if bb[2]-bb[0] < w-24: cur = test
        else: lines.append(cur); cur = word
    if cur: lines.append(cur)
    lh = fnt_size + 6
    bh = len(lines)*lh + 20
    # box
    ow = 4
    draw.rounded_rectangle([bx-ow, by-4, bx+w+ow, by+bh+ow], radius=14, fill=OUTLINE)
    draw.rounded_rectangle([bx, by, bx+w, by+bh], radius=12, fill=SPEECH_BG)
    # tail
    draw.polygon([(tail_x-8,tail_y),(tail_x+8,tail_y),(tail_x,tail_y+20)], fill=SPEECH_BG)
    draw.line([(tail_x-8,tail_y),(tail_x,tail_y+20),(tail_x+8,tail_y)], fill=OUTLINE, width=3)
    for i, line in enumerate(lines):
        bb = draw.textbbox((0,0), line, font=fnt)
        lx = bx + (w-(bb[2]-bb[0]))//2
        draw.text((lx, by+10+i*lh), line, font=fnt, fill=OUTLINE)

def effect_text(draw, text, cx, cy, color=UI_GOLD, size=52):
    """POW / BUZZ / DING style effect word."""
    f = font(size, bold=True, futura=True)
    bb = draw.textbbox((0,0), text, font=f)
    x = cx - (bb[2]-bb[0])//2
    # star burst behind
    for a in range(0, 360, 30):
        r1, r2 = 55, 72
        ax = cx + int(r1*math.cos(math.radians(a)))
        ay = cy + int(r1*math.sin(math.radians(a)))
        bx2 = cx + int(r2*math.cos(math.radians(a+15)))
        by2 = cy + int(r2*math.sin(math.radians(a+15)))
        draw.line([(cx,cy),(bx2,by2)], fill=UI_GOLD, width=6)
    oe(draw, [cx-52, cy-38, cx+52, cy+38], UI_GOLD, ow=3)
    draw.text((x+2, cy-(bb[3]-bb[1])//2+2), text, font=f, fill=OUTLINE)
    draw.text((x, cy-(bb[3]-bb[1])//2), text, font=f, fill=color)

# ── ENVIRONMENT BACKGROUNDS ────────────────────────────────────────────────

def draw_stars(draw, n=80, seed=7):
    rng = random.Random(seed)
    for _ in range(n):
        sx,sy = rng.randint(0,W), rng.randint(0,580)
        r = rng.choice([1,1,1,2])
        draw.ellipse([sx-r,sy-r,sx+r,sy+r], fill=STAR_C)

def bg_bedroom_night(draw):
    for y in range(900):
        t = y/900
        r = int(22+t*18); g = int(18+t*12); b = int(50+t*22)
        draw.line([(0,y),(W,y)], fill=(r,g,b))
    draw_stars(draw)
    # moon
    draw.ellipse([W-130,55,W-50,135], fill=(255,245,175))
    draw.ellipse([W-108,50,W-32,128], fill=WALL_NIGHT)
    # floor
    draw.rectangle([0,950,W,H], fill=FLOOR_WOOD)
    for fx in range(0,W,65): draw.line([(fx,950),(fx,H)], fill=(148,100,50), width=1)
    # bed headboard
    orr(draw, [25,600,510,678], 14, BED_FRAME)
    # mattress
    draw.rectangle([25,670,510,950], fill=(196,190,178), outline=OUTLINE, width=3)
    # pillow
    orr(draw, [45,682,230,742], 10, PILLOW_C)
    # blanket
    orr(draw, [25,730,510,950], 8, BLANKET)
    orr(draw, [25,728,510,760], 8, BLANKET_DK)
    # nightstand
    orr(draw, [520,748,695,950], 8, NIGHTSTAND)
    orr(draw, [530,808,685,880], 5, (95,72,44))
    draw.ellipse([598,838,616,856], fill=(195,165,58), outline=OUTLINE, width=2)
    # lamp
    draw.ellipse([558,734,628,755], fill=(150,132,105), outline=OUTLINE, width=2)
    draw.rectangle([587,675,601,738], fill=(130,112,85), outline=OUTLINE, width=1)
    # shade glow
    draw.ellipse([530,635,656,690], fill=(50,40,30))
    draw.polygon([(548,680),(640,680),(622,638),(566,638)], fill=(238,218,175))
    draw.polygon([(548,680),(640,680),(622,638),(566,638)], outline=OUTLINE, width=3)
    draw.ellipse([540,620,655,685], fill=(40,30,18))  # inner dark
    # window right wall
    draw.rectangle([550,280,710,590], fill=(28,36,78))
    draw.rectangle([550,280,710,590], outline=OUTLINE, width=4)
    draw.line([(630,280),(630,590)], fill=OUTLINE, width=3)
    draw.line([(550,435),(710,435)], fill=OUTLINE, width=3)
    # curtains
    opoly(draw, [(528,258),(590,258),(568,610),(522,610)], (175,95,115))
    opoly(draw, [(710,258),(732,258),(724,610),(692,610)], (175,95,115))

def bg_bedroom_day(draw):
    # Light morning version
    for y in range(900):
        t = y/900
        r = int(252+t*3); g = int(235+t*5); b = int(198+t*12)
        draw.line([(0,y),(W,y)], fill=(min(255,r),min(255,g),min(255,b)))
    # window with morning light
    draw.rectangle([550,280,710,590], fill=(180,215,255))
    draw.rectangle([550,280,710,590], outline=OUTLINE, width=4)
    draw.line([(630,280),(630,590)], fill=OUTLINE, width=3)
    draw.line([(550,435),(710,435)], fill=OUTLINE, width=3)
    opoly(draw, [(528,258),(590,258),(568,610),(522,610)], (175,95,115))
    opoly(draw, [(710,258),(732,258),(724,610),(692,610)], (175,95,115))
    # sun rays through window
    for a in [0,15,-15,30,-30]:
        ex = 630 + int(200*math.sin(math.radians(a+90)))
        ey = 435 + int(200*math.cos(math.radians(a+90)))
        draw.line([(630,435),(ex,ey)], fill=(255,240,160,80), width=2)
    draw.rectangle([0,950,W,H], fill=FLOOR_WOOD)
    for fx in range(0,W,65): draw.line([(fx,950),(fx,H)], fill=(148,100,50), width=1)
    orr(draw, [25,600,510,678], 14, BED_FRAME)
    draw.rectangle([25,670,510,950], fill=(196,190,178), outline=OUTLINE, width=3)
    orr(draw, [45,682,230,742], 10, PILLOW_C)
    orr(draw, [25,730,510,950], 8, BLANKET)
    orr(draw, [25,728,510,760], 8, BLANKET_DK)
    orr(draw, [520,748,695,950], 8, NIGHTSTAND)
    draw.rectangle([587,675,601,738], fill=(130,112,85), outline=OUTLINE, width=1)
    draw.polygon([(548,680),(640,680),(622,638),(566,638)], fill=(238,218,175))
    draw.polygon([(548,680),(640,680),(622,638),(566,638)], outline=OUTLINE, width=3)

def bg_living_room(draw):
    for y in range(950):
        t = y/950
        r = int(248+t*4); g = int(232+t*6); b = int(202+t*8)
        draw.line([(0,y),(W,y)], fill=(min(255,r),min(255,g),min(255,b)))
    draw.rectangle([0,950,W,H], fill=FLOOR_WOOD)
    for fx in range(0,W,65): draw.line([(fx,950),(fx,H)], fill=(148,100,50), width=1)
    # rug
    draw.rounded_rectangle([60,920,W-60,H-40], radius=18, fill=(155,75,75))
    draw.rounded_rectangle([72,930,W-72,H-52], radius=15, fill=(178,98,98))
    # sofa
    orr(draw, [30,720,690,920], 18, SOFA_DK)
    orr(draw, [30,680,690,740], 16, SOFA_MAIN)  # back
    orr(draw, [30,680,85,910],  12, SOFA_DK)    # left arm
    orr(draw, [635,680,690,910],12, SOFA_DK)    # right arm
    # cushions
    orr(draw, [90,720,350,900], 12, (198,125,100))
    orr(draw, [358,720,620,900],12, (198,125,100))
    # window
    draw.rectangle([190,120,520,500], fill=(185,218,255))
    draw.rectangle([190,120,520,500], outline=OUTLINE, width=4)
    draw.line([(355,120),(355,500)], fill=OUTLINE, width=3)
    draw.line([(190,310),(520,310)], fill=OUTLINE, width=3)
    # curtains
    opoly(draw, [(168,95),(215,95),(198,520),(158,520)], (130,155,195))
    opoly(draw, [(505,95),(552,95),(562,520),(492,520)], (130,155,195))
    # plant in corner
    orr(draw, [610,860,680,950], 8, (120,88,55))
    for i in range(5):
        a = -60 + i*30; r2 = 55+i*5
        lx = 645+int(r2*math.sin(math.radians(a)))
        ly = 860-int(r2*math.cos(math.radians(a)))
        draw.line([(645,862),(lx,ly)], fill=(60,130,60), width=5+i%2)
        oe(draw, [lx-18,ly-18,lx+18,ly+18], (78,155,72), ow=2)
    # side table
    orr(draw, [40,830,165,940], 8, (115,88,55))
    draw.rectangle([65,800,140,835], fill=(95,72,44), outline=OUTLINE, width=2)
    # lamp on table
    draw.ellipse([80,790,130,808], fill=(150,132,105), outline=OUTLINE, width=2)
    draw.rectangle([98,745,112,793], fill=(130,112,85), outline=OUTLINE, width=1)
    draw.polygon([(76,748),(134,748),(120,718),(90,718)], fill=(240,220,175))
    draw.polygon([(76,748),(134,748),(120,718),(90,718)], outline=OUTLINE, width=3)

def bg_kitchen(draw):
    for y in range(950):
        t = y/950
        r = int(236+t*8); g = int(245+t*5); b = int(228+t*4)
        draw.line([(0,y),(W,y)], fill=(min(255,r),min(255,g),min(255,b)))
    draw.rectangle([0,950,W,H], fill=FLOOR_TILE)
    # tile lines
    for tx in range(0,W,80): draw.line([(tx,950),(tx,H)], fill=(190,182,165), width=1)
    for ty in range(950,H,80): draw.line([(0,ty),(W,ty)], fill=(190,182,165), width=1)
    # counter
    draw.rectangle([0,750,W,830], fill=(220,210,190), outline=OUTLINE, width=3)
    draw.rectangle([0,828,W,855], fill=(180,165,140), outline=OUTLINE, width=2)
    # upper cabinets
    orr(draw, [10,140,350,480], 8, (215,200,175))
    draw.rectangle([10,140,350,480], outline=OUTLINE, width=3)
    orr(draw, [360,140,710,480], 8, (215,200,175))
    draw.rectangle([360,140,710,480], outline=OUTLINE, width=3)
    # cabinet doors
    for cx2 in [10,185]: orr(draw, [cx2+10,155,cx2+165,465], 5, (228,215,190), ow=2)
    for cx2 in [360,535]: orr(draw, [cx2+10,155,cx2+155,465], 5, (228,215,190), ow=2)
    # cabinet handles
    for hx in [95,270,445,615]:
        orr(draw, [hx-18,300,hx+18,318], 5, (180,165,130), ow=2)
    # window above cabinets (small)
    draw.rectangle([270,30,450,130], fill=(185,218,255))
    draw.rectangle([270,30,450,130], outline=OUTLINE, width=3)
    draw.line([(360,30),(360,130)], fill=OUTLINE, width=2)
    # window sill plant
    oe(draw, [390,20,435,55], (78,155,72), ow=2)
    draw.rectangle([402,45,423,65], fill=(120,88,55), outline=OUTLINE, width=1)
    # stove on counter
    orr(draw, [30,680,280,760], 6, (175,170,162))
    for bx2,by2 in [(80,700),(175,700),(80,740),(175,740)]:
        oe(draw, [bx2-22,by2-22,bx2+22,by2+22], (100,95,90), ow=3)
        oe(draw, [bx2-12,by2-12,bx2+12,by2+12], (50,48,45), ow=2)
    # sink
    orr(draw, [420,680,680,760], 6, (195,192,185))
    orr(draw, [432,692,668,752], 5, (168,165,158), ow=2)
    draw.ellipse([536,706,584,742], fill=(150,148,142), outline=OUTLINE, width=2)

def bg_campus(draw):
    # Sky gradient
    for y in range(680):
        t = y/680
        r = int(175+t*65); g = int(208+t*35); b = int(245+t*5)
        draw.line([(0,y),(W,y)], fill=(min(255,r),min(255,g),min(255,b)))
    # Ground
    draw.rectangle([0,680,W,H], fill=(148,142,130))
    draw.rectangle([0,678,W,700], fill=(118,112,100))
    # Path
    draw.polygon([(295,700),(425,700),(520,H),(200,H)], fill=(165,158,145))
    # Building
    draw.rectangle([80,180,640,680], fill=(198,188,172))
    draw.rectangle([80,180,640,680], outline=OUTLINE, width=4)
    draw.rectangle([80,175,640,210], fill=(165,155,138))
    draw.rectangle([80,175,640,210], outline=OUTLINE, width=3)
    # windows
    for row in range(3):
        for col in range(4):
            wx = 115 + col*132; wy = 230+row*130
            orr(draw, [wx,wy,wx+95,wy+95], 5, (182,215,248))
            draw.rectangle([wx,wy,wx+95,wy+95], outline=OUTLINE, width=2)
            draw.line([(wx+47,wy),(wx+47,wy+95)], fill=OUTLINE, width=1)
            draw.line([(wx,wy+47),(wx+95,wy+47)], fill=OUTLINE, width=1)
    # door
    orr(draw, [310,530,410,680], 8, (88,65,38))
    draw.ellipse([398,600,414,616], fill=(195,165,55), outline=OUTLINE, width=2)
    # trees
    for tx in [38,645]:
        draw.rectangle([tx-10,520,tx+10,682], fill=(78,55,28), outline=OUTLINE, width=2)
        oe(draw, [tx-52,428,tx+52,528], (58,125,58), ow=3)
        oe(draw, [tx-42,388,tx+42,468], (76,150,68), ow=3)
    # sun
    draw.ellipse([580,42,640,102], fill=(255,235,80), outline=OUTLINE, width=3)

# ── SOFIA CHARACTER ────────────────────────────────────────────────────────

def draw_sofia_head(draw, cx, cy, r=50, expr="happy", hair="bun"):
    # Hair (behind head)
    if hair == "bun":
        oe(draw, [cx-r-4, cy-r-12, cx+r+4, cy+r+4], HAIR, ow=3)
        # bun on top
        oe(draw, [cx-22, cy-r-28, cx+22, cy-r+2], HAIR, ow=2)
    elif hair == "loose":
        oe(draw, [cx-r-8, cy-r-5, cx+r+8, cy+r+16], HAIR, ow=3)
    elif hair == "messy":
        oe(draw, [cx-r-6, cy-r-8, cx+r+6, cy+r+12], HAIR, ow=3)
        for ix, iy in [(-r+10,-r-18),(-r+28,-r-22),(r-18,-r-20)]:
            oe(draw, [cx+ix-10, cy+iy-10, cx+ix+10, cy+iy+10], HAIR, ow=2)
    # Head
    oe(draw, [cx-r, cy-r, cx+r, cy+r], SKIN, ow=3)
    # Cheeks
    draw.ellipse([cx-r+8, cy+4, cx-r+28, cy+22], fill=CHEEK)
    draw.ellipse([cx+r-28, cy+4, cx+r-8, cy+22], fill=CHEEK)
    # Eyes
    if expr == "sleeping":
        # closed eyes (arcs)
        draw.arc([cx-28,cy-12,cx-8,cy+2], start=0, end=180, fill=OUTLINE, width=3)
        draw.arc([cx+8,cy-12,cx+28,cy+2], start=0, end=180, fill=OUTLINE, width=3)
    elif expr == "surprised":
        oe(draw, [cx-28,cy-18,cx-8,cy+2], EYE_W, ow=2)
        oe(draw, [cx+8,cy-18,cx+28,cy+2], EYE_W, ow=2)
        draw.ellipse([cx-22,cy-14,cx-14,cy-6], fill=EYE_D)
        draw.ellipse([cx+14,cy-14,cx+22,cy-6], fill=EYE_D)
        draw.ellipse([cx-20,cy-12,cx-18,cy-10], fill=(255,255,255))
        draw.ellipse([cx+18,cy-12,cx+20,cy-10], fill=(255,255,255))
    elif expr == "reading":
        oe(draw, [cx-28,cy-14,cx-6,cy+4], EYE_W, ow=2)
        oe(draw, [cx+6,cy-14,cx+28,cy+4], EYE_W, ow=2)
        draw.ellipse([cx-24,cy-10,cx-14,cy+0], fill=EYE_D)
        draw.ellipse([cx+14,cy-10,cx+24,cy+0], fill=EYE_D)
    else:  # happy / neutral
        oe(draw, [cx-28,cy-16,cx-8,cy+2], EYE_W, ow=2)
        oe(draw, [cx+8,cy-16,cx+28,cy+2], EYE_W, ow=2)
        draw.ellipse([cx-24,cy-12,cx-14,cy-2], fill=EYE_D)
        draw.ellipse([cx+14,cy-12,cx+24,cy-2], fill=EYE_D)
        draw.ellipse([cx-20,cy-10,cx-18,cy-8], fill=(255,255,255))
        draw.ellipse([cx+18,cy-10,cx+20,cy-8], fill=(255,255,255))
    # Mouth
    if expr == "happy":
        draw.arc([cx-20,cy+8,cx+20,cy+30], start=0, end=180, fill=LIPS, width=3)
    elif expr == "sleeping":
        draw.arc([cx-14,cy+12,cx+14,cy+28], start=0, end=180, fill=LIPS, width=2)
    elif expr == "surprised":
        draw.ellipse([cx-10,cy+14,cx+10,cy+30], fill=LIPS, outline=OUTLINE, width=2)
    elif expr == "neutral":
        draw.line([(cx-14,cy+20),(cx+14,cy+20)], fill=LIPS, width=3)
    else:
        draw.arc([cx-18,cy+10,cx+18,cy+28], start=0, end=180, fill=LIPS, width=3)
    # Nose (tiny)
    draw.arc([cx-6,cy+2,cx+6,cy+14], start=0, end=180, fill=SKIN_DK, width=2)

def draw_sofia_standing(draw, cx, by, scale=1.0, expr="happy", outfit="pajamas", hold_phone=False):
    s = scale
    si = int  # shorthand
    body_h = si(280*s); head_r = si(52*s)
    hy = by - body_h        # head center y
    by_torso = by - si(110*s)
    # Shoes/feet
    shoe_c = (55,50,48) if outfit=="work" else (240,236,228)
    orr(draw, [cx-si(48*s), by-si(28*s), cx-si(4*s), by], si(10*s), shoe_c)
    orr(draw, [cx+si(4*s), by-si(28*s), cx+si(48*s), by], si(10*s), shoe_c)
    # Legs
    pants_c = JEANS_C if outfit=="work" else PJ_BLUE
    oline(draw, [(cx-si(25*s),by_torso),(cx-si(22*s),by-si(26*s))], pants_c, si(28*s))
    oline(draw, [(cx+si(25*s),by_torso),(cx+si(22*s),by-si(26*s))], pants_c, si(28*s))
    # Body
    shirt_c = SHIRT_NAVY if outfit=="work" else PJ_BLUE
    orr(draw, [cx-si(55*s), hy+head_r+si(20*s), cx+si(55*s), by_torso+si(15*s)], si(14*s), shirt_c)
    # Arms
    if hold_phone:
        # Right arm bent forward holding phone
        oline(draw, [(cx+si(52*s),hy+head_r+si(35*s)),(cx+si(65*s),by_torso-si(10*s))], shirt_c, si(22*s))
        oe(draw, [cx+si(52*s),by_torso-si(30*s),cx+si(82*s),by_torso], SKIN, ow=2)
        # left arm normal
        oline(draw, [(cx-si(52*s),hy+head_r+si(35*s)),(cx-si(60*s),by_torso-si(10*s))], shirt_c, si(22*s))
        oe(draw, [cx-si(82*s),by_torso-si(28*s),cx-si(54*s),by_torso+si(2*s)], SKIN, ow=2)
    else:
        oline(draw, [(cx-si(52*s),hy+head_r+si(35*s)),(cx-si(62*s),by_torso)], shirt_c, si(22*s))
        oline(draw, [(cx+si(52*s),hy+head_r+si(35*s)),(cx+si(62*s),by_torso)], shirt_c, si(22*s))
        oe(draw, [cx-si(82*s),by_torso-si(22*s),cx-si(54*s),by_torso+si(8*s)], SKIN, ow=2)
        oe(draw, [cx+si(54*s),by_torso-si(22*s),cx+si(82*s),by_torso+si(8*s)], SKIN, ow=2)
    # Neck
    oe(draw, [cx-si(18*s),hy+head_r-si(8*s),cx+si(18*s),hy+head_r+si(22*s)], SKIN, ow=2)
    # Head
    draw_sofia_head(draw, cx, hy, head_r, expr=expr, hair="bun" if outfit=="work" else "loose")

def draw_sofia_sitting_couch(draw, cx, seat_y, expr="reading", hold_phone=True):
    # Upper body only (seated)
    head_r = 50
    hy = seat_y - 260  # head center
    by_torso = seat_y - 80
    # Legs (bent at seat)
    orr(draw, [cx-110, seat_y-40, cx-10, seat_y+10], 10, PJ_BLUE)
    orr(draw, [cx+10, seat_y-40, cx+110, seat_y+10], 10, PJ_BLUE)
    # Body
    orr(draw, [cx-58, hy+head_r+18, cx+58, by_torso+12], 14, PJ_BLUE)
    # Arms
    if hold_phone:
        oline(draw, [(cx-55,hy+head_r+40),(cx-35,by_torso)], PJ_BLUE, 22)
        oline(draw, [(cx+55,hy+head_r+40),(cx+35,by_torso)], PJ_BLUE, 22)
        oe(draw, [cx-48,by_torso-20,cx-18,by_torso+10], SKIN, ow=2)
        oe(draw, [cx+18,by_torso-20,cx+48,by_torso+10], SKIN, ow=2)
    else:
        oline(draw, [(cx-55,hy+head_r+40),(cx-68,by_torso)], PJ_BLUE, 22)
        oline(draw, [(cx+55,hy+head_r+40),(cx+68,by_torso)], PJ_BLUE, 22)
        oe(draw, [cx-88,by_torso-20,cx-58,by_torso+10], SKIN, ow=2)
        oe(draw, [cx+58,by_torso-20,cx+88,by_torso+10], SKIN, ow=2)
    oe(draw, [cx-18,hy+head_r-6,cx+18,hy+head_r+22], SKIN, ow=2)
    draw_sofia_head(draw, cx, hy, head_r, expr=expr, hair="loose")

def draw_sofia_lying(draw, bed_top_y=730):
    # Just head visible above blanket
    head_r = 50
    cx, cy = 155, bed_top_y - 10
    # Hair on pillow
    oe(draw, [cx-head_r-6, cy-head_r-6, cx+head_r+6, cy+head_r+16], HAIR, ow=3)
    oe(draw, [cx-head_r, cy-head_r, cx+head_r, cy+head_r], SKIN, ow=3)
    # cheeks
    draw.ellipse([cx-head_r+8,cy+2,cx-head_r+26,cy+20], fill=CHEEK)
    draw.ellipse([cx+head_r-26,cy+2,cx+head_r-8,cy+20], fill=CHEEK)
    # closed eyes
    draw.arc([cx-26,cy-10,cx-6,cy+4], start=0, end=180, fill=OUTLINE, width=3)
    draw.arc([cx+6,cy-10,cx+26,cy+4], start=0, end=180, fill=OUTLINE, width=3)
    # small smile
    draw.arc([cx-14,cy+10,cx+14,cy+26], start=0, end=180, fill=LIPS, width=2)

def draw_sofia_sitting_bed(draw, cx=270, expr="happy"):
    # Sitting up in bed, upper body visible
    head_r = 50
    hy = 530
    by_torso = 730
    orr(draw, [cx-58, hy+head_r+18, cx+58, by_torso+5], 14, PJ_BLUE)
    oline(draw, [(cx-55,hy+head_r+40),(cx+35,by_torso-20)], PJ_BLUE, 22)
    oe(draw, [cx+25,by_torso-35,cx+58,by_torso-5], SKIN, ow=2)
    oline(draw, [(cx-55,hy+head_r+40),(cx-65,by_torso)], PJ_BLUE, 22)
    oe(draw, [cx-85,by_torso-20,cx-54,by_torso+8], SKIN, ow=2)
    oe(draw, [cx-18,hy+head_r-6,cx+18,hy+head_r+22], SKIN, ow=2)
    draw_sofia_head(draw, cx, hy, head_r, expr=expr, hair="messy")

# ── PHONE DRAWING ──────────────────────────────────────────────────────────

def draw_phone(draw, px, py, pw=260, ph=500):
    """Returns (screen_x, screen_y, screen_w, screen_h)."""
    r = 32
    orr(draw, [px,py,px+pw,py+ph], r, PHONE_DARK, ow=4)
    m = 12
    sx,sy = px+m, py+m+28
    sw,sh = pw-m*2, ph-m*2-58
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=r-10, fill=SCREEN_BG)
    # notch
    draw.ellipse([px+pw//2-18,py+8,px+pw//2+18,py+28], fill=(12,14,24))
    # home bar
    draw.rounded_rectangle([px+pw//2-28,py+ph-18,px+pw//2+28,py+ph-10], radius=4, fill=(65,68,85))
    return sx, sy, sw, sh

def phone_screen_welcome(draw, sx, sy, sw, sh):
    """TEMPO welcome / onboarding step 1."""
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    # TEMPO logo
    cx2 = sx+sw//2; cy2 = sy+120
    draw.ellipse([cx2-50,cy2-50,cx2+50,cy2+50], fill=TEMPO_BLUE)
    f_t = font(56, bold=True, futura=True)
    bb = draw.textbbox((0,0),"T",font=f_t)
    draw.text((cx2-(bb[2]-bb[0])//2, cy2-(bb[3]-bb[1])//2-3),"T",font=f_t,fill=UI_WHITE)
    text_c(draw, sy+185, "TEMPO", font(26,bold=True,futura=True), UI_WHITE, shadow=False)
    text_c(draw, sy+218, "Day-to-Day Companion", font(16), TEMPO_LT, shadow=False)
    # Welcome message box
    orr(draw, [sx+10,sy+260,sx+sw-10,sy+sh-15], 12, (22,30,68))
    text_c(draw, sy+276, "Good evening! Let's set", font(17), UI_WHITE, shadow=False)
    text_c(draw, sy+300, "up your morning.", font(17), UI_WHITE, shadow=False)
    text_c(draw, sy+332, "First event tomorrow?", font(15), TEMPO_LT, shadow=False)
    # input field
    orr(draw, [sx+16,sy+365,sx+sw-16,sy+410], 8, (30,40,85))
    text_l(draw, sx+24, sy+378, "9:00 AM Meeting - Campus", font(15), UI_WHITE)
    # cursor blink placeholder
    draw.line([(sx+230,sy+376),(sx+230,sy+406)], fill=TEMPO_LT, width=2)
    # confirm button
    orr(draw, [sx+30,sy+430,sx+sw-30,sy+480], 22, TEMPO_BLUE)
    text_c(draw, sy+448, "Looks good!", font(17,bold=True), UI_WHITE, shadow=False)

def phone_screen_routine(draw, sx, sy, sw, sh, typed=""):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    text_c(draw, sy+18, "What's your morning", font(18,bold=True), UI_WHITE, shadow=False)
    text_c(draw, sy+44, "routine like?", font(18,bold=True), UI_WHITE, shadow=False)
    text_c(draw, sy+74, "Just describe it naturally.", font(14), UI_GREY, shadow=False)
    # big text area
    orr(draw, [sx+10,sy+102,sx+sw-10,sy+310], 12, (22,30,68))
    lines = typed.split("\n") if typed else []
    y2 = sy+114
    for line in lines[:7]:
        text_l(draw, sx+18, y2, line, font(15), UI_WHITE)
        y2 += 24
    if y2 < sy+290:
        draw.line([(sx+18,y2),(sx+18,y2+20)], fill=TEMPO_LT, width=2)
    # parsed tags appearing
    if typed:
        tags = [("shower","10m",UI_GREEN),("coffee","15m",UI_GOLD),
                ("breakfast","20m",UI_GREEN),("get ready","15m",UI_GOLD)]
        ty = sy+320
        text_c(draw, ty, "Parsed activities:", font(14), TEMPO_LT, shadow=False)
        ty += 26
        for label, dur, col in tags[:len(lines)]:
            tx2 = sx+16
            orr(draw, [tx2,ty,tx2+sw//2-8,ty+26], 10, (28,38,78))
            text_l(draw, tx2+8, ty+5, f"{label}  {dur}", font(14), col)
            ty += 32

def phone_screen_timeline(draw, sx, sy, sw, sh, n_items=7, traffic=None):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    # header
    draw.rounded_rectangle([sx,sy,sx+sw,sy+50], radius=22, fill=(20,30,72))
    text_c(draw, sy+14, "Morning Timeline", font(18,bold=True,futura=True), UI_WHITE, shadow=False)
    if traffic:
        orr(draw, [sx+8,sy+56,sx+sw-8,sy+88], 8, (50,18,18))
        text_c(draw, sy+65, f"Traffic +{traffic} min — adjusted!", font(14), UI_RED, shadow=False)
    items = [
        ("6:45","Wake up", UI_GREEN),
        ("6:55","Shower (10m)", UI_GREEN),
        ("7:05","Coffee + phone (15m)", UI_GREEN),
        ("7:20","Breakfast (20m)", UI_GOLD),
        ("7:40","Get dressed (15m)", UI_GREY),
        ("7:47","Leave for campus", UI_GREY if not traffic else UI_GOLD),
        ("8:57","Arrive — 2 min buffer", UI_GREY),
    ]
    base_y = sy + (98 if traffic else 62)
    ih = int((sh - (98 if traffic else 62) - 10) / 7)
    for i,(t_str,label,col) in enumerate(items[:n_items]):
        iy = base_y + i*ih
        # dot
        r2 = 7
        draw.ellipse([sx+18-r2,iy+ih//2-r2,sx+18+r2,iy+ih//2+r2],
                     fill=col if i < n_items else UI_GREY)
        if i < n_items-1:
            draw.line([(sx+18,iy+ih//2+r2),(sx+18,iy+ih-2)], fill=col, width=2)
        text_l(draw, sx+34, iy+ih//2-16, t_str, font(14,bold=True), col)
        text_l(draw, sx+34, iy+ih//2, label, font(13), UI_WHITE if i<n_items else UI_GREY)

def phone_screen_alarm(draw, sx, sy, sw, sh):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    cy2 = sy+sh//2-30
    draw.ellipse([sx+sw//2-62,cy2-62,sx+sw//2+62,cy2+62], fill=(22,32,78), outline=TEMPO_LT, width=2)
    draw.ellipse([sx+sw//2-52,cy2-52,sx+sw//2+52,cy2+52], fill=(16,24,60))
    text_c(draw, cy2-24, "6:45", font(38,bold=True), UI_WHITE, shadow=False)
    text_c(draw, cy2+18, "AM", font(18), TEMPO_LT, shadow=False)
    text_c(draw, cy2+65, "Wake-up alarm set!", font(15), UI_GREEN, shadow=False)
    text_c(draw, cy2+90, "I'll check traffic tonight", font(13), UI_GREY, shadow=False)
    text_c(draw, cy2+112, "and update if needed.", font(13), UI_GREY, shadow=False)
    # dismiss area
    orr(draw, [sx+40,sy+sh-65,sx+sw-40,sy+sh-20], 20, TEMPO_BLUE)
    text_c(draw, sy+sh-52, "Perfect!", font(16,bold=True), UI_WHITE, shadow=False)

def phone_screen_morning(draw, sx, sy, sw, sh):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    text_c(draw, sy+14, "Good morning, Sofia!", font(16,bold=True), UI_WHITE, shadow=False)
    orr(draw, [sx+10,sy+44,sx+sw-10,sy+90], 10, (20,50,20))
    text_c(draw, sy+54, "You're on track!", font(15,bold=True), UI_GREEN, shadow=False)
    text_c(draw, sy+74, "Traffic: 23 min delay — covered.", font(13), UI_GREEN, shadow=False)
    phone_screen_timeline(draw, sx, sy+96, sw, sh-96, n_items=3)

def phone_screen_traffic_alert(draw, sx, sy, sw, sh):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    orr(draw, [sx+10,sy+10,sx+sw-10,sy+90], 12, (55,15,15))
    text_c(draw, sy+22, "Traffic Update", font(17,bold=True), UI_RED, shadow=False)
    text_c(draw, sy+48, "Delay now 31 min.", font(15), UI_WHITE, shadow=False)
    text_c(draw, sy+68, "Your timeline has been adjusted.", font(13), UI_GREY, shadow=False)
    orr(draw, [sx+10,sy+102,sx+sw-10,sy+145], 10, (20,42,22))
    text_c(draw, sy+113, "New departure: 7:47 AM", font(15,bold=True), UI_GREEN, shadow=False)
    text_c(draw, sy+133, "Still arriving on time!", font(13), UI_GREEN, shadow=False)
    phone_screen_timeline(draw, sx, sy+152, sw, sh-152, n_items=6, traffic=31)

def phone_screen_done(draw, sx, sy, sw, sh):
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=22, fill=(14,18,42))
    cy2 = sy + sh//2 - 30
    draw.ellipse([sx+sw//2-65,cy2-65,sx+sw//2+65,cy2+65], fill=(18,48,18))
    draw.ellipse([sx+sw//2-55,cy2-55,sx+sw//2+55,cy2+55], fill=(14,38,14))
    draw.line([(sx+sw//2-28,cy2),(sx+sw//2-6,cy2+26),(sx+sw//2+32,cy2-28)], fill=UI_GREEN, width=8)
    text_c(draw, cy2+72, "Have a great day!", font(16,bold=True), UI_GREEN, shadow=False)
    text_c(draw, cy2+96, "See you tonight.", font(14), UI_GREY, shadow=False)

# ── SCENE BUILDERS ─────────────────────────────────────────────────────────

def scene_title():
    img, draw = new_frame((255,248,230))
    # Warm gradient
    for y in range(H):
        t = y/H
        draw.line([(0,y),(W,y)], fill=(int(255-t*20),int(248-t*18),int(230-t*15)))
    # Big TEMPO letters
    f_big = font(120, bold=True, futura=True)
    bb = draw.textbbox((0,0),"TEMPO",font=f_big)
    tx = (W-(bb[2]-bb[0]))//2
    draw.text((tx+4,374),  "TEMPO",font=f_big,fill=(160,120,60))
    draw.text((tx,370), "TEMPO",font=f_big,fill=(34,20,5))
    text_c(draw, 510, "A Morning with TEMPO", font(34,futura=True), (80,55,25))
    text_c(draw, 558, "A Short Film", font(24), (140,110,70))
    # small decorations
    # sun top-right
    draw.ellipse([560,60,640,140], fill=(255,210,60), outline=(180,140,20), width=3)
    for a in range(0,360,40):
        ex = 600+int(56*math.cos(math.radians(a)))
        ey = 100+int(56*math.sin(math.radians(a)))
        draw.line([(600,100),(ex,ey)], fill=(255,210,60), width=3)
    # coffee cup bottom-left
    orr(draw, [55,1080,145,1160], 10, (175,95,50))
    draw.arc([130,1100,165,1140], start=270, end=90, fill=(140,75,35), width=7)
    orr(draw, [62,1062,138,1088], 8, (148,72,30))
    for i,sx2 in enumerate([78,98,118]):
        draw.arc([sx2,1028,sx2+18,1064], start=200, end=360, fill=(145,120,90), width=3)
    # phone right
    orr(draw, [560,1030,652,1190], 14, PHONE_DARK, ow=3)
    orr(draw, [572,1058,640,1178], 8, SCREEN_BG, ow=1)
    draw.ellipse([596,1042,616,1058], fill=(25,28,42))
    draw.ellipse([578,1040,594,1058], fill=TEMPO_BLUE)
    # stars
    for sx3,sy3 in [(80,120),(150,80),(220,145),(300,90),(420,115),(490,75),(180,200)]:
        draw.polygon([(sx3,sy3-12),(sx3+4,sy3-4),(sx3+12,sy3),(sx3+4,sy3+4),
                      (sx3,sy3+12),(sx3-4,sy3+4),(sx3-12,sy3),(sx3-4,sy3-4)],
                     fill=(255,215,80))
    text_c(draw, H-65, "CMSI — Ubiquitous Computing", font(20), (140,110,70))
    return img

def scene_sofia_evening():
    img, draw = new_frame()
    bg_living_room(draw)
    draw_sofia_sitting_couch(draw, 260, 870, expr="reading", hold_phone=True)
    # Phone she's holding
    px, py = 245, 700
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=130, ph=240)
    # app store icon on phone screen
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=12, fill=(14,18,42))
    draw.ellipse([sx+sw//2-28,sy+30,sx+sw//2+28,sy+86], fill=TEMPO_BLUE)
    f_sm = font(28,bold=True,futura=True)
    bb = draw.textbbox((0,0),"T",font=f_sm)
    draw.text((sx+sw//2-(bb[2]-bb[0])//2, sy+42),"T",font=f_sm,fill=UI_WHITE)
    text_l(draw, sx+8, sy+94, "TEMPO", font(11,bold=True), UI_WHITE)
    text_l(draw, sx+6, sy+112, "Downloaded!", font(10), UI_GREEN)
    # GET button on phone
    orr(draw, [sx+10,sy+sh-44,sx+sw-10,sy+sh-14], 10, TEMPO_BLUE)
    text_c(draw, sy+sh-38, "OPEN", font(11,bold=True), UI_WHITE, shadow=False)
    caption(draw, "Meet Sofia.", H-160,
            sub="She just downloaded TEMPO.")
    return img

def scene_setup_event():
    img, draw = new_frame()
    bg_living_room(draw)
    draw_sofia_sitting_couch(draw, 260, 870, expr="happy", hold_phone=True)
    px, py = 198, 480
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=220, ph=420)
    phone_screen_welcome(draw, sx, sy, sw, sh)
    speech_bubble(draw, "9 AM meeting tomorrow — let me set this up!",
                  72, 350, 205, 488, w=240)
    caption(draw, "Setting up TEMPO...", H-130)
    return img

def scene_setup_routine(draw_step=3):
    img, draw = new_frame()
    bg_living_room(draw)
    draw_sofia_sitting_couch(draw, 260, 870, expr="happy", hold_phone=True)
    px, py = 198, 420
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=220, ph=480)
    typed_lines = [
        "10 min shower",
        "15 min coffee\n+ check phone",
        "20 min breakfast",
        "15 min to get\nready"
    ]
    typed = "\n".join(typed_lines[:draw_step])
    phone_screen_routine(draw, sx, sy, sw, sh, typed=typed)
    caption(draw, "Describing her routine...", H-130)
    return img

def scene_alarm_set():
    img, draw = new_frame()
    bg_living_room(draw)
    draw_sofia_sitting_couch(draw, 260, 870, expr="surprised", hold_phone=True)
    px, py = 198, 440
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=220, ph=440)
    phone_screen_alarm(draw, sx, sy, sw, sh)
    speech_bubble(draw, "It calculated everything for me!", 72, 320, 205, 448, w=240)
    caption(draw, "Alarm set: 6:45 AM", H-130)
    return img

def scene_sleeping(zzz=True):
    img, draw = new_frame(WALL_NIGHT)
    bg_bedroom_night(draw)
    draw_sofia_lying(draw, bed_top_y=730)
    if zzz:
        for i, (zx,zy,zs) in enumerate([(210,640,28),(240,600,36),(275,555,44)]):
            draw.text((zx,zy), "z", font=font(zs, bold=True), fill=(180,175,210))
    # phone on nightstand glowing blue
    draw.rounded_rectangle([540,762,670,820], radius=8, fill=PHONE_DARK, outline=OUTLINE, width=2)
    draw.rounded_rectangle([550,768,660,814], radius=6, fill=(10,20,60))
    # TEMPO running
    text_c(draw, 778, "TEMPO checking...", font(12), TEMPO_LT, shadow=False)
    caption(draw, "While Sofia sleeps...", H-160,
            sub="TEMPO checks traffic and prepares her morning.")
    return img

def scene_tempo_works():
    img, draw = new_frame(WALL_NIGHT)
    bg_bedroom_night(draw)
    draw_sofia_lying(draw, bed_top_y=730)
    # Larger phone showing TEMPO working
    px, py = 380, 415
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=290, ph=310)
    draw.rounded_rectangle([sx,sy,sx+sw,sy+sh], radius=18, fill=(12,16,40))
    items_found = [
        (UI_GREEN, "Calendar synced", "9:00 AM Meeting"),
        (UI_GOLD,  "Traffic checked", "+23 min delay found"),
        (UI_GREEN, "Routine loaded",  "60 min total"),
        (UI_GREEN, "Alarm calculated","Wake up: 6:45 AM"),
    ]
    for i,(col,label,val) in enumerate(items_found):
        iy = sy+18+i*68
        draw.ellipse([sx+14,iy+8,sx+34,iy+28], fill=col)
        draw.text((sx+22,iy+9), "✓", font=font(14,bold=True), fill=OUTLINE)
        text_l(draw, sx+44, iy+6, label, font(15,bold=True), UI_WHITE)
        text_l(draw, sx+44, iy+28, val, font(13), col)
    caption(draw, "TEMPO working overnight.", H-160,
            sub="Calendar. Traffic. Routine. All checked.")
    return img

def scene_alarm_rings():
    img, draw = new_frame()
    bg_bedroom_day(draw)
    draw_sofia_lying(draw, bed_top_y=730)
    # Phone glowing bright on nightstand
    draw.ellipse([565,715,685,795], fill=(30,60,140))
    orr(draw, [572,732,668,788], 8, PHONE_DARK, ow=3)
    draw.rounded_rectangle([582,740,658,780], radius=6, fill=(15,25,75))
    text_c(draw, 752, "6:45", font(24,bold=True), UI_WHITE, shadow=False)
    text_c(draw, 774, "WAKE UP", font(12), TEMPO_LT, shadow=False)
    # buzz effect
    effect_text(draw, "BUZZ!", 200, 560)
    # Sofia's eye opening
    cx, cy = 155, 720
    oe(draw, [cx-52,cy-52,cx+52,cy+52], SKIN, ow=3)
    oe(draw, [cx-58,cy-58,cx+58,cy+58], HAIR, ow=3)
    oe(draw, [cx-52,cy-52,cx+52,cy+52], SKIN, ow=3)
    draw.ellipse([cx-26,cy-12,cx-6,cy+6], fill=EYE_W, outline=OUTLINE, width=2)
    draw.ellipse([cx+6,cy-12,cx+26,cy+6], fill=EYE_W, outline=OUTLINE, width=2)
    draw.ellipse([cx-20,cy-8,cx-12,cy+2], fill=EYE_D)
    draw.ellipse([cx+12,cy-8,cx+20,cy+2], fill=EYE_D)
    draw.arc([cx-14,cy+10,cx+14,cy+26], start=0, end=180, fill=LIPS, width=2)
    caption(draw, "6:45 AM — gentle alarm.", H-130)
    return img

def scene_sofia_reads_plan():
    img, draw = new_frame()
    bg_bedroom_day(draw)
    draw_sofia_sitting_bed(draw, cx=240, expr="happy")
    px, py = 330, 480
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=240, ph=440)
    phone_screen_morning(draw, sx, sy, sw, sh)
    speech_bubble(draw, "Perfect! Everything's planned!", 62, 380, 268, 490, w=245)
    caption(draw, "Her morning, all planned.", H-130)
    return img

def scene_shower():
    img, draw = new_frame((220,235,245))
    # simple bathroom
    draw.rectangle([0,0,W,H], fill=(220,235,248))
    # steam
    for i in range(12):
        sx2 = 80 + i*48; sy2 = 200+int(math.sin(i)*40)
        for j in range(5):
            draw.ellipse([sx2+j*8,sy2+j*20,sx2+j*8+30,sy2+j*20+30],
                         fill=(255,255,255,60))
    # shower head
    draw.rectangle([290,120,330,200], fill=(175,172,165), outline=OUTLINE, width=3)
    draw.ellipse([270,195,350,225], fill=(155,152,145), outline=OUTLINE, width=3)
    for i in range(6):
        dx = -15+i*6
        draw.line([(310+dx,225),(300+dx*2,350)], fill=(180,210,240), width=2)
    # Sofia silhouette in shower (simple)
    draw.ellipse([280,330,370,420], fill=SKIN_DK, outline=OUTLINE, width=3)  # head
    oe(draw, [270,418,380,600], SKIN_DK, ow=3)
    # timer
    orr(draw, [50,880,290,980], 18, (22,22,32))
    text_c(draw, 892, "Shower", font(20,bold=True), UI_WHITE, shadow=False)
    text_c(draw, 924, "10:00 min", font(28,bold=True), UI_GOLD, shadow=False)
    # small TEMPO icon bottom right
    orr(draw, [W-105,H-105,W-25,H-25], 18, TEMPO_BLUE)
    draw.text((W-82,H-80), "T", font=font(38,bold=True,futura=True), fill=UI_WHITE)
    caption(draw, "Step 1 of 5: Shower (10 min)", H-130)
    return img

def scene_kitchen_coffee():
    img, draw = new_frame()
    bg_kitchen(draw)
    draw_sofia_standing(draw, 220, 950, expr="happy", outfit="work")
    # mug on counter
    orr(draw, [335,695,415,780], 10, (240,228,208))
    orr(draw, [342,700,408,755], 8, (255,242,225))
    draw.arc([400,715,440,760], start=270, end=90, fill=(200,188,168), width=8)
    draw.ellipse([348,700,402,724], fill=(90,55,20))
    # steam
    for i,sx2 in enumerate([360,380,400]):
        for j in range(4):
            off = int(math.sin((j+i)*0.9)*5)
            draw.line([(sx2+off, 692-j*16),(sx2+off//2, 692-j*16-14)],
                      fill=(195,188,178), width=2)
    # phone on counter showing timeline
    px, py = 450, 640
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=210, ph=310)
    phone_screen_timeline(draw, sx, sy, sw, sh, n_items=4)
    caption(draw, "7:10 AM — coffee time.", H-130)
    return img

def scene_traffic_in_kitchen():
    img, draw = new_frame()
    bg_kitchen(draw)
    draw_sofia_standing(draw, 220, 950, expr="surprised", outfit="work")
    # mug
    orr(draw, [335,695,415,780], 10, (240,228,208))
    draw.ellipse([342,700,408,724], fill=(90,55,20))
    draw.arc([400,715,440,760], start=270, end=90, fill=(200,188,168), width=8)
    # phone showing alert
    px, py = 430, 560
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=240, ph=420)
    phone_screen_traffic_alert(draw, sx, sy, sw, sh)
    effect_text(draw, "DING!", 195, 550)
    speech_bubble(draw, "8 minutes earlier — I can do that!", 48, 380, 218, 568, w=255)
    caption(draw, "Traffic alert! TEMPO adjusts.", H-130)
    return img

def scene_out_the_door():
    img, draw = new_frame()
    # hallway / door area
    for y in range(H):
        t = y/H
        draw.line([(0,y),(W,y)], fill=(int(245+t*5),int(235-t*5),int(200-t*10)))
    # door frame
    orr(draw, [190,250,530,1000], 8, (88,65,38), ow=5)
    orr(draw, [210,270,510,985], 6, (165,218,255))  # outside visible
    # door (ajar)
    draw.polygon([(210,265),(500,265),(500,985),(210,985)], fill=(115,85,50))
    draw.polygon([(210,265),(500,265),(500,985),(210,985)], outline=OUTLINE, width=4)
    draw.ellipse([456,608,476,628], fill=(195,165,55), outline=OUTLINE, width=2)
    # outside light
    draw.ellipse([290,350,430,490], fill=(255,248,180))
    for a in range(0,360,45):
        ex = 360+int(90*math.cos(math.radians(a)))
        ey = 420+int(90*math.sin(math.radians(a)))
        draw.line([(360,420),(ex,ey)], fill=(255,238,140), width=2)
    # Sofia walking out
    draw_sofia_standing(draw, 155, 980, scale=0.95, expr="happy", outfit="work")
    # bag
    oe(draw, [60,720,120,810], (48,38,28), ow=3)
    draw.line([(78,720),(68,680),(112,680),(108,720)], fill=OUTLINE, width=3)
    orr(draw, [64,720,116,808], 8, (65,50,35))
    # clock on wall
    draw.ellipse([580,120,685,225], fill=(235,228,210), outline=OUTLINE, width=4)
    draw.line([(632,172),(632,145)], fill=OUTLINE, width=4)  # 12
    draw.line([(632,172),(658,172)], fill=OUTLINE, width=3)  # 3 (pointing to about 7:47)
    draw.line([(632,172),(620,148)], fill=(UI_RED[0],UI_RED[1],UI_RED[2]), width=2)
    draw.ellipse([627,167,637,177], fill=OUTLINE)
    text_c(draw, 232, "7:47 AM", font(20,bold=True), OUTLINE)
    caption(draw, "Out the door at 7:47!", H-130,
            sub="Right on schedule.")
    return img

def scene_campus_arrival():
    img, draw = new_frame()
    bg_campus(draw)
    draw_sofia_standing(draw, 360, 980, scale=0.85, expr="happy", outfit="work")
    # phone in hand
    orr(draw, [390,810,435,880], 6, PHONE_DARK, ow=2)
    draw.rounded_rectangle([395,818,430,874], radius=4, fill=SCREEN_BG)
    px2, py2 = 393, 816
    sx2,sy2,sw2,sh2 = px2+2, py2+10, 35, 56
    phone_screen_done(draw, sx2, sy2, sw2, sh2)
    # clock on campus
    draw.ellipse([58,42,138,122], fill=(235,228,210), outline=OUTLINE, width=4)
    draw.line([(98,82),(98,56)], fill=OUTLINE, width=4)
    draw.line([(98,82),(118,82)], fill=OUTLINE, width=3)
    draw.ellipse([93,77,103,87], fill=OUTLINE)
    text_c(draw, 128, "8:57 AM", font(18,bold=True), OUTLINE)
    # banner
    orr(draw, [60,220,W-60,310], 18, UI_GREEN)
    text_c(draw, 245, "3 MINUTES EARLY!", font(32,bold=True,futura=True), (255,255,255))
    speech_bubble(draw, "Made it!", 290, 660, 358, 810, w=150)
    caption(draw, "Campus. 3 minutes early.", H-130)
    return img

def scene_closing():
    img, draw = new_frame((255,248,230))
    for y in range(H):
        t = y/H
        draw.line([(0,y),(W,y)], fill=(int(255-t*22),int(248-t*20),int(230-t*18)))
    draw_sofia_standing(draw, W//2, 1000, scale=1.0, expr="happy", outfit="work")
    # Large phone beside her
    px, py = 400, 420
    sx,sy,sw,sh = draw_phone(draw, px, py, pw=240, ph=440)
    phone_screen_done(draw, sx, sy, sw, sh)
    # Title
    text_c(draw, 115, "That's TEMPO.", font(58,bold=True,futura=True), (30,20,8))
    draw.line([(W//2-120,185),(W//2+120,185)], fill=TEMPO_BLUE, width=3)
    text_c(draw, 200, "Technology that disappears", font(26), (80,60,25))
    text_c(draw, 234, "into your morning.", font(26), (80,60,25))
    text_c(draw, H-75, "CMSI — Ubiquitous Computing", font(20), (140,110,70))
    return img

# ── NARRATIONS ─────────────────────────────────────────────────────────────
NARRATIONS = {
    "title":       "TEMPO. A morning companion app. This is the story of one morning it worked.",
    "meet_sofia":  "Meet Sofia. Every morning is a guessing game. She sets three alarms and still shows up frazzled. Then she found TEMPO.",
    "setup_event": "The evening before, she opens the app for the first time. She enters her nine AM meeting on campus.",
    "setup_routine":"TEMPO asks one simple question: what does your morning look like? Sofia types it out in plain English — shower, coffee, breakfast, get dressed. TEMPO parses every word.",
    "alarm_set":   "TEMPO does the math instantly. Wake up at six forty-five. I'll check traffic tonight and update if needed. Sofia smiles. Finally.",
    "sleeping":    "That night, while Sofia sleeps, TEMPO quietly does its job.",
    "tempo_works": "It syncs her calendar. It checks the traffic route. It loads her routine. It calculates her exact wake-up time and sets everything up for the morning.",
    "alarm_rings": "Six forty-five AM. A gentle buzz. No jarring alarm. Just a soft nudge from TEMPO.",
    "reads_plan":  "Sofia checks her phone. Good morning. You're on track. Traffic delay covered. Everything is planned. She smiles and gets up.",
    "shower":      "Shower. Ten minutes. TEMPO times it quietly in the background.",
    "coffee":      "Seven ten AM. Coffee in hand, TEMPO shows her exactly where she is in her morning.",
    "traffic":     "Then a notification slides in. Traffic delay now thirty-one minutes. TEMPO has already adjusted. New departure: seven forty-seven AM. Sofia nods and finishes her coffee.",
    "door":        "Seven forty-seven AM on the dot. She grabs her bag and heads out the door.",
    "arrival":     "Eight fifty-seven AM. Campus. Three minutes early. No stress. No math. No guessing.",
    "closing":     "That's TEMPO. A morning that finally worked. Technology that disappears into your day.",
}

# ── TTS + AUDIO ────────────────────────────────────────────────────────────
def make_tts(key, tts_dir, voice="Samantha", rate=162):
    text = NARRATIONS[key]
    aiff = os.path.join(tts_dir, f"{key}.aiff")
    wav  = os.path.join(tts_dir, f"{key}.wav")
    subprocess.run(["say","-v",voice,"-r",str(rate),"-o",aiff,text],
                   check=True, capture_output=True)
    subprocess.run(["ffmpeg","-y","-i",aiff,"-ar","44100","-ac","1",wav],
                   check=True, capture_output=True)
    os.remove(aiff)
    r = subprocess.run(["ffprobe","-v","quiet","-show_entries","format=duration",
                        "-of","default=noprint_wrappers=1:nokey=1",wav],
                       capture_output=True, text=True)
    return wav, float(r.stdout.strip())

def pre_generate_tts(tts_dir):
    os.makedirs(tts_dir, exist_ok=True)
    clips = {}
    print(f"  Generating {len(NARRATIONS)} TTS clips...")
    for key in NARRATIONS:
        p, d = make_tts(key, tts_dir)
        clips[key] = (p, d)
        print(f"    {key}: {d:.1f}s")
    return clips

def load_wav_mono(path, sr=44100):
    import wave as wm
    with wm.open(path) as wf:
        ch=wf.getnchannels(); sw=wf.getsampwidth()
        raw=wf.readframes(wf.getnframes())
    dtype = np.int16 if sw==2 else np.int32
    scale = 32768.0 if sw==2 else 2147483648.0
    d = np.frombuffer(raw,dtype=dtype).astype(np.float64)/scale
    if ch==2: d=(d[::2]+d[1::2])/2.0
    return d

def save_wav_mono(data, path, sr=44100):
    import wave as wm
    pcm=(np.clip(data,-1,1)*32767).astype(np.int16)
    with wm.open(path,'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2)
        wf.setframerate(sr); wf.writeframes(pcm.tobytes())

def generate_happy_music(duration_s, output_path):
    sr=44100; n=int(sr*duration_s)
    result=np.zeros(n,dtype=np.float64)
    t_full=np.linspace(0,duration_s,n,endpoint=False)
    BPM=108; beat=60.0/BPM; bar=beat*4

    def bell(freq,start_s,dur_s,amp=0.16):
        s=int(start_s*sr); e=min(int((start_s+dur_s)*sr),n)
        length=e-s
        if length<=0: return
        tt=t_full[s:e]
        w=np.sin(2*np.pi*freq*tt)+0.3*np.sin(2*np.pi*freq*2*tt)+0.08*np.sin(2*np.pi*freq*4*tt)
        env=np.exp(-3.2*np.linspace(0,dur_s,length))
        atk=min(int(0.01*sr),length)
        env[:atk]*=np.linspace(0,1,atk)
        result[s:e]+=w*env*amp

    def bass(freq,start_s,dur_s,amp=0.12):
        s=int(start_s*sr); e=min(int((start_s+dur_s)*sr),n); length=e-s
        if length<=0: return
        tt=t_full[s:e]
        w=np.sin(2*np.pi*freq*tt)+0.18*np.sin(2*np.pi*freq*2*tt)
        env=np.ones(length)
        rel=min(int(0.18*sr),length//2); env[-rel:]*=np.linspace(1,0,rel)
        result[s:e]+=w*env*amp

    chords=[
        (65.41, [261.63,329.63,392.00,523.25]),   # C
        (98.00, [196.00,246.94,293.66,392.00]),   # G
        (110.00,[220.00,261.63,329.63,440.00]),   # Am
        (87.31, [174.61,220.00,261.63,349.23]),   # F
    ]
    pos=0.0
    while pos<duration_s:
        for bf,arps in chords:
            if pos>=duration_s: break
            bass(bf,pos,beat*2,amp=0.11); bass(bf,pos+beat*2,beat*2,amp=0.09)
            for b2,f2 in enumerate(arps):
                bell(f2,pos+b2*beat,beat*0.8,amp=0.14)
                if b2==0: bell(f2*2,pos,beat*0.4,amp=0.05)
            pos+=bar

    penta=[261.63,293.66,329.63,392.00,440.00,523.25,587.33,659.26,784.00]
    pat=[4,6,4,3,2,4,6,8,6,4,3,4,6,4,2,3,4,6,8,6]
    mpos=beat*2
    for i,idx in enumerate(pat*7):
        if mpos>=duration_s: break
        f2=penta[idx%len(penta)]
        dur2=beat*(1.5 if i%4==3 else 0.85)
        bell(f2,mpos,dur2,amp=0.12)
        mpos+=beat*(2 if i%4==3 else 1)

    mx=np.max(np.abs(result)) or 1.0
    result/=mx; result*=0.75
    fi=min(int(2*sr),n); result[:fi]*=np.linspace(0,1,fi)
    fo=min(int(3*sr),n); result[-fo:]*=np.linspace(1,0,fo)
    save_wav_mono(result,output_path,sr)
    print(f"  Music done ({duration_s:.0f}s)")

def assemble_audio(audio_events, music_path, output_path, total_s, sr=44100):
    n=int(sr*total_s)
    track=np.zeros(n,dtype=np.float64)
    music_vol=np.ones(n,dtype=np.float64)*0.40
    for start_s,wav_path,tts_dur in audio_events:
        d=load_wav_mono(wav_path,sr)
        s=int(start_s*sr); e=min(s+len(d),n)
        track[s:e]+=d[:e-s]*0.92
        ds=max(0,int((start_s-0.3)*sr))
        de=min(n,int((start_s+tts_dur+0.4)*sr))
        music_vol[ds:de]=0.12
        ramp=int(0.3*sr)
        if ds>0:
            r=min(ramp,ds); music_vol[ds-r:ds]=np.linspace(0.40,0.12,r)
        if de<n:
            r=min(ramp,n-de); music_vol[de:de+r]=np.linspace(0.12,0.40,r)
    md=load_wav_mono(music_path,sr)
    ml=min(len(md),n); track[:ml]+=md[:ml]*music_vol[:ml]
    mx=np.max(np.abs(track)) or 1.0
    track=track/mx*0.90
    save_wav_mono(track,output_path,sr)
    print(f"  Final audio ready")

# ── BUILD VIDEO ────────────────────────────────────────────────────────────

def build_video(tts):
    print(f"  Frames → {FRAMES_DIR}")
    audio_events = []
    black = Image.new("RGB",(W,H),(0,0,0))

    def V(key, extra=1.2):
        return max(3.0, tts[key][1]+extra)

    def voice(key, lead=0.35):
        audio_events.append((_fi[0]/FPS+lead, tts[key][0], tts[key][1]))

    sn = [0]
    def P(label):
        sn[0]+=1; print(f"  [{sn[0]}] {label}  ({_fi[0]/FPS:.1f}s)")

    # 0 ── TITLE ──────────────────────────────────────────────────────────
    t0 = scene_title()
    fade(black, t0, 1.2); voice("title"); emit(t0, V("title")); P("title")

    # 1 ── MEET SOFIA ─────────────────────────────────────────────────────
    t1 = scene_sofia_evening()
    fade(t0, t1, 0.8); voice("meet_sofia"); emit(t1, V("meet_sofia",2.0)); P("meet sofia")

    # 2 ── SETUP EVENT ─────────────────────────────────────────────────────
    t2 = scene_setup_event()
    fade(t1, t2, 0.7); voice("setup_event"); emit(t2, V("setup_event")); P("setup event")

    # 3 ── SETUP ROUTINE (type out step by step) ───────────────────────────
    t3a = scene_setup_routine(1)
    fade(t2, t3a, 0.5); emit(t3a, 1.2)
    for step in [2, 3, 4]:
        ts = scene_setup_routine(step)
        fade(t3a, ts, 0.4); emit(ts, 1.1); t3a = ts
    voice("setup_routine"); emit(t3a, V("setup_routine",1.0)); P("setup routine")

    # 4 ── ALARM SET ───────────────────────────────────────────────────────
    t4 = scene_alarm_set()
    fade(t3a, t4, 0.7); voice("alarm_set"); emit(t4, V("alarm_set")); P("alarm set")

    # 5 ── SLEEPING ────────────────────────────────────────────────────────
    t5 = scene_sleeping(zzz=True)
    fade(t4, t5, 1.0); voice("sleeping"); emit(t5, V("sleeping",1.5)); P("sleeping")

    # 6 ── TEMPO WORKS ─────────────────────────────────────────────────────
    t6 = scene_tempo_works()
    fade(t5, t6, 0.7); voice("tempo_works"); emit(t6, V("tempo_works")); P("TEMPO works")

    # back to sleeping briefly
    t5b = scene_sleeping(zzz=False)
    fade(t6, t5b, 0.8); emit(t5b, 2.5); P("back to sleep")

    # 7 ── ALARM RINGS ─────────────────────────────────────────────────────
    t7 = scene_alarm_rings()
    fade(t5b, t7, 0.5); voice("alarm_rings"); emit(t7, V("alarm_rings")); P("alarm rings")

    # 8 ── READS PLAN ──────────────────────────────────────────────────────
    t8 = scene_sofia_reads_plan()
    fade(t7, t8, 0.7); voice("reads_plan"); emit(t8, V("reads_plan")); P("reads plan")

    # 9 ── SHOWER ──────────────────────────────────────────────────────────
    t9 = scene_shower()
    fade(t8, t9, 0.6); voice("shower"); emit(t9, V("shower")); P("shower")

    # 10 ── COFFEE ─────────────────────────────────────────────────────────
    t10 = scene_kitchen_coffee()
    fade(t9, t10, 0.7); voice("coffee"); emit(t10, V("coffee")); P("coffee")

    # 11 ── TRAFFIC ALERT ──────────────────────────────────────────────────
    t11 = scene_traffic_in_kitchen()
    fade(t10, t11, 0.5); voice("traffic"); emit(t11, V("traffic",1.5)); P("traffic")

    # 12 ── OUT THE DOOR ───────────────────────────────────────────────────
    t12 = scene_out_the_door()
    fade(t11, t12, 0.8); voice("door"); emit(t12, V("door")); P("out the door")

    # 13 ── CAMPUS ─────────────────────────────────────────────────────────
    t13 = scene_campus_arrival()
    fade(t12, t13, 0.8); voice("arrival"); emit(t13, V("arrival",2.0)); P("campus")

    # 14 ── CLOSING ────────────────────────────────────────────────────────
    t14 = scene_closing()
    fade(t13, t14, 1.0); voice("closing"); emit(t14, V("closing",3.0))
    fade(t14, black, 1.5); emit(black, 0.5); P("closing")

    total_s = _fi[0]/FPS
    print(f"\n  Total: {_fi[0]} frames  ({total_s:.1f}s / {total_s/60:.1f} min)")
    return audio_events

def render_video(audio_events):
    total_s = _fi[0]/FPS + 2.0
    tmp = tempfile.mkdtemp(prefix="tempo_aud_")
    music  = os.path.join(tmp,"music.wav")
    mixed  = os.path.join(tmp,"mixed.wav")
    print(f"\nGenerating {total_s:.0f}s happy music...")
    generate_happy_music(total_s, music)
    print("Mixing narration + music...")
    assemble_audio(audio_events, music, mixed, total_s)
    cmd=["ffmpeg","-y","-framerate",str(FPS),
         "-i",os.path.join(FRAMES_DIR,"frame_%06d.png"),
         "-i",mixed,"-c:v","libx264","-preset","medium",
         "-crf","20","-pix_fmt","yuv420p","-c:a","aac",
         "-b:a","192k","-shortest","-movflags","+faststart",OUTPUT]
    print(f"Encoding → {OUTPUT}")
    r=subprocess.run(cmd,capture_output=True,text=True)
    if r.returncode!=0: print("ffmpeg error:", r.stderr[-1500:])
    else:
        sz=os.path.getsize(OUTPUT)/1024/1024
        print(f"\nDone!  {sz:.1f} MB  →  {OUTPUT}")
    shutil.rmtree(tmp,ignore_errors=True)

# ── MAIN ───────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    tts_dir = tempfile.mkdtemp(prefix="tempo_tts_")
    try:
        print("Step 1/3 — Generating voice-over...")
        tts = pre_generate_tts(tts_dir)
        print("\nStep 2/3 — Drawing animation frames...")
        audio_events = build_video(tts)
        print("\nStep 3/3 — Mixing audio + encoding...")
        render_video(audio_events)
    finally:
        shutil.rmtree(FRAMES_DIR, ignore_errors=True)
        shutil.rmtree(tts_dir, ignore_errors=True)
