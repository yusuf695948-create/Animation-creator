# Cover (9:16) for r204_spider — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_r204_spider.py --png 1.0
#   python3 make_thumb.py thumb_r204_spider.1.0.png thumbnail_r204_spider.jpg "AFRAID OF NOTHING?" "...THEN THE SPIDER"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_spider"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0; ZOOM0 = (1.75, 600, 1000)
CAST = cast(teacher_x=1010, rubber=dict(kind="object", x=500, voice="am_adam", front=True, look=dict(y=1222, scale=1.7)))
for k, e in (("tyler", "scream"), ("mia", "laugh"), ("sam", "smug"), ("ryan", "laugh")): CAST[k]["emo"] = e
SCRIPT = [PROP("rubber", "spider"), EMO("tyler", "scream"), EMO("mia", "laugh"), EMO("sam", "smug"), PAUSE(2.0)]
