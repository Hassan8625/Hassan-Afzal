"""
One-off generator for static/images/placeholder-avatar.png and
placeholder-project.png — referenced by templates/index.html and main.js
as fallbacks when a Bio or Project has no image, but never actually
created. Re-run if the theme colors in static/css/styles.css change.
"""
import os
from PIL import Image, ImageDraw, ImageFont

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(BASE_DIR, 'static', 'images')

BG = (13, 17, 33)        # matches --bg-card
BORDER = (32, 38, 58)     # matches --border-glass, opaque approximation
ICON = (75, 85, 99)       # muted gray, distinct from the emerald/blue brand accents
TEXT = (107, 114, 128)


def save_avatar_placeholder(path, size=480):
    img = Image.new('RGB', (size, size), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 2, size - 3, size - 3], outline=BORDER, width=3)

    cx = size / 2
    head_r = size * 0.15
    head_cy = size * 0.38
    draw.ellipse([cx - head_r, head_cy - head_r, cx + head_r, head_cy + head_r], fill=ICON)

    body_r = size * 0.32
    body_cy = size * 0.78
    draw.pieslice([cx - body_r, body_cy - body_r, cx + body_r, body_cy + body_r], 180, 360, fill=ICON)

    img.save(path)


def save_project_placeholder(path, w=760, h=480):
    img = Image.new('RGB', (w, h), BG)
    draw = ImageDraw.Draw(img)
    draw.rectangle([2, 2, w - 3, h - 3], outline=BORDER, width=3)

    icon_w, icon_h = w * 0.34, h * 0.34
    icon_x0 = (w - icon_w) / 2
    icon_y0 = (h - icon_h) / 2 - h * 0.04
    icon_x1, icon_y1 = icon_x0 + icon_w, icon_y0 + icon_h

    draw.rounded_rectangle([icon_x0, icon_y0, icon_x1, icon_y1], radius=icon_w * 0.08,
                            outline=ICON, width=max(3, int(w * 0.006)))

    sun_r = icon_w * 0.09
    sun_cx, sun_cy = icon_x0 + icon_w * 0.28, icon_y0 + icon_h * 0.28
    draw.ellipse([sun_cx - sun_r, sun_cy - sun_r, sun_cx + sun_r, sun_cy + sun_r], fill=ICON)

    draw.polygon([
        (icon_x0 + icon_w * 0.08, icon_y1 - icon_h * 0.12),
        (icon_x0 + icon_w * 0.38, icon_y1 - icon_h * 0.55),
        (icon_x0 + icon_w * 0.58, icon_y1 - icon_h * 0.30),
        (icon_x0 + icon_w * 0.78, icon_y1 - icon_h * 0.62),
        (icon_x0 + icon_w * 0.92, icon_y1 - icon_h * 0.12),
    ], fill=ICON)

    try:
        font = ImageFont.load_default(size=int(h * 0.05))
    except TypeError:
        font = ImageFont.load_default()

    text = "No Image"
    tw = draw.textlength(text, font=font)
    draw.text(((w - tw) / 2, icon_y1 + h * 0.06), text, fill=TEXT, font=font)

    img.save(path)


if __name__ == '__main__':
    os.makedirs(OUT_DIR, exist_ok=True)
    save_avatar_placeholder(os.path.join(OUT_DIR, 'placeholder-avatar.png'))
    save_project_placeholder(os.path.join(OUT_DIR, 'placeholder-project.png'))
    print(f"Placeholders written to: {OUT_DIR}")
