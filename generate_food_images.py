"""
generate_food_images.py
Generates unique colored food placeholder images for all 28 menu items
using Pillow (offline - no network required).
"""

from PIL import Image, ImageDraw, ImageFont
import os, math

TARGET = r"c:\Online food ordering system\app\static\images"
os.makedirs(TARGET, exist_ok=True)

# Each food item: (id, name, emoji, bg_color_hsl -> RGB)
FOODS = [
    (1,  "Chicken Biryani",      "🍛", (180, 120,  30)),
    (2,  "Veg Biryani",          "🌿", ( 90, 160,  60)),
    (3,  "Chicken 65",           "🌶", (200,  60,  40)),
    (4,  "Paneer Tikka",         "🧀", (220, 140,  50)),
    (5,  "Butter Chicken",       "🍗", (210,  90,  40)),
    (6,  "Dal Makhani",          "🫘", (140,  80,  50)),
    (7,  "Gulab Jamun",          "🍮", (180,  80,  60)),
    (8,  "Hot & Sour Soup",      "🥣", ( 60, 120, 160)),
    (9,  "Sweet Corn Soup",      "🌽", (200, 175,  50)),
    (10, "Hakka Noodles",        "🍜", (190, 140,  60)),
    (11, "Chicken Fried Rice",   "🍚", (170, 130,  50)),
    (12, "Manchurian",           "🥢", (160,  60,  40)),
    (13, "Margherita Pizza",     "🍕", (210,  60,  50)),
    (14, "BBQ Chicken Pizza",    "🍕", (180,  50,  40)),
    (15, "Penne Arrabbiata",     "🍝", (200,  80,  50)),
    (16, "Spaghetti Carbonara",  "🍝", (220, 200, 140)),
    (17, "Garlic Bread",         "🥖", (200, 170,  80)),
    (18, "Classic Cheeseburger", "🍔", (190, 110,  40)),
    (19, "Chicken Burger",       "🍔", (180, 100,  50)),
    (20, "Veg Aloo Burger",      "🍔", ( 80, 150,  60)),
    (21, "Loaded Fries",         "🍟", (210, 175,  40)),
    (22, "Chocolate Milkshake",  "🥤", (100,  60,  40)),
    (23, "Butter Naan",          "🫓", (210, 180, 100)),
    (24, "Tandoori Roti",        "🫓", (190, 150,  80)),
    (25, "Seekh Kebab",          "🥩", (170,  70,  40)),
    (26, "Paneer Butter Masala", "🧆", (210, 100,  50)),
    (27, "Mutton Rogan Josh",    "🍲", (160,  50,  40)),
    (28, "Jeera Rice",           "🍚", (200, 190, 130)),
]

SIZE = (400, 400)

def darken(rgb, factor=0.55):
    return tuple(int(c * factor) for c in rgb)

def lighten(rgb, factor=1.35):
    return tuple(min(255, int(c * factor)) for c in rgb)

def make_food_image(food_id, name, emoji, base_color):
    img = Image.new("RGB", SIZE, darken(base_color, 0.45))
    draw = ImageDraw.Draw(img)

    # Gradient-like concentric circles for depth
    cx, cy = SIZE[0] // 2, SIZE[1] // 2
    for r in range(180, 0, -10):
        t = r / 180
        col = tuple(int(darken(base_color, 0.45)[i] * t + lighten(base_color, 1.1)[i] * (1-t)) for i in range(3))
        draw.ellipse([cx-r, cy-r, cx+r, cy+r], fill=col)

    # Plate circle
    plate_r = 130
    draw.ellipse([cx-plate_r, cy-plate_r, cx+plate_r, cy+plate_r],
                 fill=lighten(base_color, 1.4), outline=lighten(base_color, 1.6), width=4)

    # Inner plate highlight
    draw.ellipse([cx-100, cy-100, cx+100, cy+100],
                 fill=lighten(base_color, 1.55))

    # Emoji / food symbol in center (as text)
    # Try to use a font; fall back to default
    font_large = None
    font_small = None
    font_paths = [
        r"C:\Windows\Fonts\seguiemj.ttf",   # Segoe UI Emoji (Windows 10+)
        r"C:\Windows\Fonts\arial.ttf",
        r"C:\Windows\Fonts\calibri.ttf",
    ]
    name_font_paths = [
        r"C:\Windows\Fonts\calibrib.ttf",
        r"C:\Windows\Fonts\arialbd.ttf",
        r"C:\Windows\Fonts\arial.ttf",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                font_large = ImageFont.truetype(fp, 72)
                break
            except: pass
    for fp in name_font_paths:
        if os.path.exists(fp):
            try:
                font_small = ImageFont.truetype(fp, 22)
                break
            except: pass

    if font_large is None:
        font_large = ImageFont.load_default()
    if font_small is None:
        font_small = ImageFont.load_default()

    # Draw emoji in plate center
    bbox = draw.textbbox((0,0), emoji, font=font_large)
    tw, th = bbox[2]-bbox[0], bbox[3]-bbox[1]
    draw.text((cx - tw//2, cy - th//2 - 10), emoji, font=font_large, fill=(255,255,255))

    # Food name label at bottom
    # Word-wrap if too long
    words = name.split()
    lines = []
    line = ""
    for w in words:
        test = (line + " " + w).strip()
        bbox2 = draw.textbbox((0,0), test, font=font_small)
        if bbox2[2]-bbox2[0] < 320:
            line = test
        else:
            if line: lines.append(line)
            line = w
    if line: lines.append(line)

    # Dark pill background for name
    label_y = cy + plate_r + 14
    total_h = len(lines) * 28
    pill_pad = 16
    max_w = max(draw.textbbox((0,0), l, font=font_small)[2] for l in lines) + pill_pad*2
    draw.rounded_rectangle(
        [cx - max_w//2, label_y - 6, cx + max_w//2, label_y + total_h + 6],
        radius=10, fill=(0,0,0,180) if hasattr(Image,'RGBA') else darken(base_color, 0.3)
    )
    for i, l in enumerate(lines):
        bbox3 = draw.textbbox((0,0), l, font=font_small)
        lw = bbox3[2]-bbox3[0]
        draw.text((cx - lw//2, label_y + i*28), l, font=font_small, fill=(255,255,255))

    # Food ID badge (top-left corner)
    draw.ellipse([14, 14, 46, 46], fill=lighten(base_color, 1.5))
    id_font = font_small
    id_str = f"#{food_id}"
    bbox4 = draw.textbbox((0,0), id_str, font=id_font)
    iw = bbox4[2]-bbox4[0]
    draw.text((30 - iw//2, 22), id_str, font=id_font, fill=darken(base_color, 0.4))

    return img

generated = []
for food_id, name, emoji, color in FOODS:
    out_path = os.path.join(TARGET, f"food{food_id}.jpg")
    img = make_food_image(food_id, name, emoji, color)
    img.save(out_path, "JPEG", quality=92)
    generated.append(f"  food{food_id}.jpg — {name}")
    print(f"Generated food{food_id}.jpg: {name}")

print(f"\nDone! Generated {len(generated)} food images in:\n  {TARGET}")
