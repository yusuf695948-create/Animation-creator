# Cover (9:16) for kc_town_shrink — tiny Max, Leo and Emma in shock, a puppy coming.
#   python3 cartoon/cartoon.py episodes/thumb_town_shrink.py --png 1.0
#   python3 make_thumb.py thumb_town_shrink.1.0.png thumbnail_town_shrink.jpg "MEAN WORDS = YOU SHRINK" "...HE WAS THE TALLEST"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_town_shrink"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "park"; ZOOM0 = (1.4, 560, 1180); START_T = 0.0
CAST = {
    "leo": dict(leo_summer(330, 1), emo="shock"),
    "emma": dict(emma_summer(800, -1), emo="shock"),
    "max": dict(max_kid(570, 1, scale=1.3), emo="scared"),
    "pup": dict(kind="dog", x=930, voice="am_fenrir", facing=-1, color=(0.93, 0.74, 0.45), emo="joy"),
}
SCRIPT = [("track", None, None, {"name": "size_max", "to": 0.28, "dur": 0.02}), ("pause", None, None, {"dur": 2.0})]
