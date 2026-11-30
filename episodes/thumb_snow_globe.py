# Thumbnail scene for "The Snow Globe Rules" (render with --png 1.0, then add text with make_thumb.py)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_snow_globe"; LANDSCAPE = True; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "night"; ZOOM0 = (2.0, 800, 1220)
CAST = {"leo": leo(560, 1)}
SCRIPT = [("prop", "leo", None, {"item": "globe_gold"}), ("emo", "leo", None, {"emo": "hold_shock"}),
          ("pause", None, None, {"dur": 2.0})]
