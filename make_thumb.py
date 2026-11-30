"""Add bold title text to a rendered thumbnail frame.  Usage: python3 make_thumb.py in.png out.jpg "LINE 1" "LINE 2" ["BADGE"]"""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst, l1, l2 = sys.argv[1:5]; badge = sys.argv[5] if len(sys.argv) > 5 else None
im = Image.open(src).convert("RGB").resize((1280, 720), Image.LANCZOS)
font = os.path.expanduser("~/.fonts/Fredoka-700.ttf")
d = ImageDraw.Draw(im)
def fit(text, maxw, size):
    while size > 20:
        f = ImageFont.truetype(font, size)
        if d.textlength(text, font=f) <= maxw: return f
        size -= 4
    return ImageFont.truetype(font, size)
x0, maxw = 640, 600
f1 = fit(l1, maxw, 150); f2 = fit(l2, maxw, 90)
d.text((x0 + maxw / 2, 250), l1, font=f1, fill=(255, 215, 60), anchor="mm", stroke_width=12, stroke_fill=(20, 18, 50))
d.text((x0 + maxw / 2, 400), l2, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(20, 18, 50))
if badge:
    fb = ImageFont.truetype(font, 44); w = d.textlength(badge, font=fb) + 50
    d.rounded_rectangle((x0 + maxw / 2 - w / 2, 500, x0 + maxw / 2 + w / 2, 570), 35, fill=(235, 50, 80))
    d.text((x0 + maxw / 2, 535), badge, font=fb, fill="white", anchor="mm")
im.save(dst, quality=92); print("saved", dst)
