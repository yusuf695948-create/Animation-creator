# Thumbnail (16:9) for "Seven Days, One Hundred Dollars" (render with --png 1.0, then add text with make_thumb.py)
#   THUMB_POS=top python3 make_thumb.py thumb_seven_days.1.0.png thumbnail_seven_days.jpg '$0 TO $100 IN 7 DAYS' "FOR HIS BEST FRIEND"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_seven_days"; LANDSCAPE = True; FPS = 30; ROOM_XMAS = False
TITLE = ["", ""]; PART = ""; BG = "park"; ZOOM0 = (1.4, 560, 1100)
EMMA = emma_summer(870, -1)
CAST = {"leo": leo_summer(250, 1), "emma": EMMA,
        "bike": dict(kind="object", x=560, voice="am_adam", look=dict(scale=0.95))}
SCRIPT = [("prop", "bike", None, {"item": "bike_bow"}), ("prop", "leo", None, {"item": "teddy"}), ("emo", "leo", None, {"emo": "joy"}),
          ("emo", "emma", None, {"emo": "shock"}), ("badge", "leo", "$100", {}), ("pause", None, None, {"dur": 2.0})]
