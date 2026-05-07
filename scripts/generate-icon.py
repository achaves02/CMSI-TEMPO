#!/usr/bin/env python3
"""Generates the Tempo app icon at 1024x1024 and all required iOS sizes."""

import os
import math
from PIL import Image, ImageDraw

def make_icon(size):
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Background: blue gradient simulation (solid with slight variation)
    bg_top    = (2, 132, 199)   # --tempo-accent #0284C7
    bg_bottom = (1, 100, 160)

    for y in range(size):
        t = y / size
        r = int(bg_top[0] + (bg_bottom[0] - bg_top[0]) * t)
        g = int(bg_top[1] + (bg_bottom[1] - bg_top[1]) * t)
        b = int(bg_top[2] + (bg_bottom[2] - bg_top[2]) * t)
        draw.line([(0, y), (size, y)], fill=(r, g, b, 255))

    # iOS rounds the corners automatically, but add subtle inner glow
    cx, cy = size // 2, size // 2

    # Outer white ring (clock face)
    ring_r = int(size * 0.36)
    ring_w = max(2, int(size * 0.025))
    draw.ellipse(
        [cx - ring_r, cy - ring_r, cx + ring_r, cy + ring_r],
        outline=(255, 255, 255, 200), width=ring_w
    )

    # White filled circle (inner)
    inner_r = int(size * 0.30)
    draw.ellipse(
        [cx - inner_r, cy - inner_r, cx + inner_r, cy + inner_r],
        fill=(255, 255, 255, 255)
    )

    # Tempo "T" / clock logo in blue inside the white circle
    logo_color = (2, 132, 199)
    stroke = max(2, int(size * 0.028))

    # Horizontal bar of T
    bar_w = int(inner_r * 1.1)
    bar_y = cy - int(inner_r * 0.22)
    draw.line(
        [(cx - bar_w // 2, bar_y), (cx + bar_w // 2, bar_y)],
        fill=logo_color, width=stroke
    )

    # Vertical bar of T (stem going down)
    stem_top    = bar_y
    stem_bottom = cy + int(inner_r * 0.55)
    draw.line(
        [(cx, stem_top), (cx, stem_bottom)],
        fill=logo_color, width=stroke
    )

    # Small clock tick marks at 12, 3, 6, 9
    tick_outer = int(inner_r * 0.88)
    tick_inner = int(inner_r * 0.72)
    for angle_deg in [0, 90, 180, 270]:
        angle = math.radians(angle_deg - 90)
        x1 = cx + int(tick_inner * math.cos(angle))
        y1 = cy + int(tick_inner * math.sin(angle))
        x2 = cx + int(tick_outer * math.cos(angle))
        y2 = cy + int(tick_outer * math.sin(angle))
        draw.line([(x1, y1), (x2, y2)], fill=logo_color, width=max(1, stroke // 2))

    return img


# iOS required sizes
SIZES = [1024, 180, 167, 152, 120, 87, 80, 76, 60, 58, 40, 29, 20]

out_dir = os.path.join(os.path.dirname(__file__), '..', 'resources')
os.makedirs(out_dir, exist_ok=True)

# Generate 1024 source
source = make_icon(1024)
source_path = os.path.join(out_dir, 'icon.png')
source.save(source_path, 'PNG')
print(f'✓ Saved {source_path}')

# Generate all iOS sizes into the asset catalog
appiconset = os.path.join(
    os.path.dirname(__file__), '..', 'ios', 'App', 'App',
    'Assets.xcassets', 'AppIcon.appiconset'
)
os.makedirs(appiconset, exist_ok=True)

generated = []
for sz in SIZES:
    img = make_icon(sz)
    filename = f'icon-{sz}.png'
    img.save(os.path.join(appiconset, filename), 'PNG')
    generated.append((sz, filename))
    print(f'✓ {filename}')

# Write Contents.json for Xcode
import json

images = []
spec = [
    (20, '1x', 'iphone'), (20, '2x', 'iphone'), (20, '3x', 'iphone'),
    (29, '1x', 'iphone'), (29, '2x', 'iphone'), (29, '3x', 'iphone'),
    (40, '2x', 'iphone'), (40, '3x', 'iphone'),
    (60, '2x', 'iphone'), (60, '3x', 'iphone'),
    (20, '1x', 'ipad'),   (20, '2x', 'ipad'),
    (29, '1x', 'ipad'),   (29, '2x', 'ipad'),
    (40, '1x', 'ipad'),   (40, '2x', 'ipad'),
    (76, '1x', 'ipad'),   (76, '2x', 'ipad'),
    (83.5, '2x', 'ipad'),
    (1024, '1x', 'ios-marketing'),
]

size_map = {sz: fname for sz, fname in generated}

for pt_size, scale, idiom in spec:
    px = int(pt_size * int(scale[0]))
    closest = min(SIZES, key=lambda s: abs(s - px))
    entry = {
        'idiom': idiom,
        'scale': scale,
        'size': f'{pt_size}x{pt_size}',
        'filename': f'icon-{closest}.png',
    }
    images.append(entry)

contents = {'images': images, 'info': {'author': 'xcode', 'version': 1}}
with open(os.path.join(appiconset, 'Contents.json'), 'w') as f:
    json.dump(contents, f, indent=2)

print('\n✅ App icon generated successfully!')
print('→ Clean Build Folder in Xcode (Shift+Cmd+K), then press Play.')
