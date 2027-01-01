# Cover (9:16) for kc_window — broken window, Leo at the door, the neighbor with the ball.
#   python3 cartoon/cartoon.py episodes/thumb_window.py --png 1.0
#   python3 make_thumb.py thumb_window.1.0.png thumbnail_window.jpg "HE BROKE THE WINDOW" "...AND KNOCKED"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_window"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "yard"; ZOOM0 = (1.35, 690, 1090); START_T = 0.0
SKC = (1.0, 0.84, 0.74)
CAST = {
    "leo": dict(leo_summer(560, 1), emo="sorry"),
    "coach": dict(kind="kid", x=850, voice="am_fenrir", facing=-1, color=(0.2, 0.3, 0.6), emo="angry",
                  look=dict(skin=SKC, mittens=SKC, hair=(0.88, 0.88, 0.9), hair_style="bald", mustache=(0.9, 0.9, 0.92), glasses=True,
                            jacket=(0.18, 0.28, 0.58), patch=(0.95, 0.95, 0.95), pants=(0.35, 0.35, 0.4), shoes=(0.9, 0.9, 0.92), scale=1.18)),
}
SCRIPT = [("track", None, None, {"name": "winbroken", "to": 1, "dur": 0.02}), ("prop", "coach", None, {"item": "ball"}),
          ("prop", "leo", None, {"item": "money"}), ("pause", None, None, {"dur": 2.0})]
