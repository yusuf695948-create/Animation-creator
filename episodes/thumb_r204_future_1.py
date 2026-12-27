# Cover (9:16) for r204_future_1 — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_r204_future_1.py --png 1.0
#   python3 make_thumb.py thumb_r204_future_1.1.0.png thumbnail_r204_future_1.jpg "A TEXT FROM 2036?!" "PART 1"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_future_1"; FPS = 30; TITLE = ["", ""]; PART = ""; TITLE_BAND = False; START_T = 0.0; ZOOM0 = (2.0, 330, 1000)
SMS_FROM = "RYAN (2036)"
CAST = cast()
CAST["ryan"]["emo"] = "hold_shock"
SCRIPT = [PROP("ryan", "smartphone"), EMO("ryan", "hold_shock"), EMO("zoe", "shock"),
          ("insert", None, "sms:In 5 days, Room 204|will be GONE.", {"dur": 9, "scale": 1.12, "dy": 470}), PAUSE(2.0)]
