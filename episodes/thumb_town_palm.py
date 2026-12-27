# Cover (9:16) for kc_town_palm — render with --png 1.0, then add text with make_thumb.py (portrait layout):
#   python3 cartoon/cartoon.py episodes/thumb_town_palm.py --png 1.0
#   python3 make_thumb.py thumb_town_palm.1.0.png thumbnail_town_palm.jpg "IN THIS TOWN..." "HIS PALM WAS BLANK"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_town_palm"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "street_day"; ZOOM0 = (1.45, 540, 1300); START_T = 0.0
CAST = {
    "jake": dict(jake_kid(250, 1), emo="point"),
    "leo": dict(leo_summer(490, 1), emo="shock"),
    "palm": dict(kind="object", x=775, voice="am_adam", look=dict(y=1150, scale=1.8)),   # his blank palm, big and bright
}
SCRIPT = [("prop", "palm", None, {"item": "palmL:"}), ("pause", None, None, {"dur": 2.0})]
