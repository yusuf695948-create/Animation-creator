# Thumbnail scene for "Leo and Grandpa's Treasure Map" (render with --png 1.0, then add text with make_thumb.py)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_treasure"; LANDSCAPE = True; FPS = 30; ROOM_XMAS = False
TITLE = ["", ""]; PART = ""; BG = "park"; ZOOM0 = (1.75, 820, 1230)
CAST = {"leo": leo_summer(560, 1), "jake": jake_kid(330, 1), "dirt": dict(kind="object", x=700, voice="am_adam", look={})}
SCRIPT = [("prop", "leo", None, {"item": "treasure_box_open"}), ("emo", "leo", None, {"emo": "hold_shock"}),
          ("prop", "jake", None, {"item": "shovel"}), ("emo", "jake", None, {"emo": "shock"}),
          ("prop", "dirt", None, {"item": "dirt_big"}), ("pause", None, None, {"dur": 2.0})]
