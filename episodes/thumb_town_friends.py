# Cover (9:16) for kc_town_friends — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_town_friends.py --png 1.0
#   python3 make_thumb.py thumb_town_friends.1.0.png thumbnail_town_friends.jpg "312 FRIENDS?" "NOBODY HELPED HIM"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "thumb_town_friends"; FPS = 30; TITLE = ["", ""]; PART = ""; BG = "park"; START_T = 0.0
CAST = {"leo": leo_summer(700, -1), "jake": dict(jake_kid(400, 1), voice="am_fenrir"),
        "fountain": dict(kind="object", x=1010, voice="am_adam", look=dict(scale=0.8))}
ZOOM0 = (1.6, 560, 1130)
SCRIPT = [PROP("fountain", "fountain"), ("badge", "jake", "312", {}), ("badge", "leo", "0", {}), EMO("jake", "joy"), EMO("leo", "sad"), PAUSE(2.0)]
