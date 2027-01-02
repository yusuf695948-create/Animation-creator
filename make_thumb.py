"""Add bold title text to a rendered thumbnail frame.  Usage: python3 make_thumb.py in.png out.jpg "LINE 1" "LINE 2" ["BADGE"]
Landscape: text on the right by default; THUMB_POS=left or THUMB_POS=top moves it.
A portrait frame (Shorts, 9:16) gets a 1080x1920 cover with the text at the top; a landscape one a 1280x720 thumbnail."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst, l1, l2 = sys.argv[1:5]; badge = sys.argv[5] if len(sys.argv) > 5 else None
im = Image.open(src).convert("RGB")
PORTRAIT = im.height > im.width
im = im.resize((1080, 1920) if PORTRAIT else (1280, 720), Image.LANCZOS)
font = os.path.expanduser("~/.fonts/Fredoka-700.ttf")
d = ImageDraw.Draw(im)
def fit(text, maxw, size):
    while size > 20:
        f = ImageFont.truetype(font, size)
        if d.textlength(text, font=f) <= maxw: return f
        size -= 4
    return ImageFont.truetype(font, size)
if PORTRAIT:   # Shorts cover: dark band at the top, huge first line, second line under it
    band = Image.new("L", (1080, 640)); bd = ImageDraw.Draw(band)
    for y in range(640): bd.line([(0, y), (1080, y)], fill=int(190 * min(1, (640 - y) / 300)))
    im.paste((8, 5, 10), (0, 0, 1080, 640), band); d = ImageDraw.Draw(im)
    f1 = fit(l1, 1000, 170); f2 = fit(l2, 960, 104)
    d.text((540, 250), l1, font=f1, fill=(255, 215, 60), anchor="mm", stroke_width=14, stroke_fill=(20, 10, 10))
    d.text((540, 420), l2, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=11, stroke_fill=(20, 10, 10))
    if badge:
        fb = ImageFont.truetype(font, 54); w = d.textlength(badge, font=fb) + 60
        d.rounded_rectangle((540 - w / 2, 510, 540 + w / 2, 590), 40, fill=(225, 40, 40)); d.text((540, 550), badge, font=fb, fill="white", anchor="mm")
    im.save(dst, quality=92); print("saved", dst); sys.exit()
if os.environ.get("THUMB_POS") == "top":   # landscape, text across the top (keeps faces on the right visible)
    band = Image.new("L", (1280, 300)); bd = ImageDraw.Draw(band)
    for y in range(300): bd.line([(0, y), (1280, y)], fill=int(170 * min(1, (300 - y) / 140)))
    im.paste((8, 5, 10), (0, 0, 1280, 300), band); d = ImageDraw.Draw(im)
    f1 = fit(l1, 1220, 120); f2 = fit(l2, 1180, 80)
    d.text((640, 88), l1, font=f1, fill=(255, 215, 60), anchor="mm", stroke_width=12, stroke_fill=(20, 18, 50))
    d.text((640, 198), l2, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(20, 18, 50))
    im.save(dst, quality=92); print("saved", dst); sys.exit()
x0, maxw = (40, 600) if os.environ.get("THUMB_POS") == "left" else (640, 600)
f1 = fit(l1, maxw, 150); f2 = fit(l2, maxw, 90)
d.text((x0 + maxw / 2, 250), l1, font=f1, fill=(255, 215, 60), anchor="mm", stroke_width=12, stroke_fill=(20, 18, 50))
d.text((x0 + maxw / 2, 400), l2, font=f2, fill=(255, 255, 255), anchor="mm", stroke_width=10, stroke_fill=(20, 18, 50))
if badge:
    fb = ImageFont.truetype(font, 44); w = d.textlength(badge, font=fb) + 50
    d.rounded_rectangle((x0 + maxw / 2 - w / 2, 500, x0 + maxw / 2 + w / 2, 570), 35, fill=(235, 50, 80))
    d.text((x0 + maxw / 2, 535), badge, font=fb, fill="white", anchor="mm")
im.save(dst, quality=92); print("saved", dst)
