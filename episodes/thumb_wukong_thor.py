# Cover (9:16) for kc_wukong_thor — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_wukong_thor.py --png 1.0
#   python3 make_thumb.py thumb_wukong_thor.1.0.png thumbnail_wukong_thor.jpg "MONKEY KING vs THOR" "WHO WINS?"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "thumb_wukong_thor"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "peak"; ZOOM0 = (1.05, 560, 1120); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "wukong": dict(kind="wukong", x=330, voice="am_puck", facing=1, front=True, z=3, emo="roar", look=dict(scale=1.2)),
    "thor": dict(kind="thor", x=790, voice="am_fenrir", facing=-1, front=True, z=2, emo="roar", look=dict(scale=1.3)),
}
SCRIPT = [("track", None, None, {"name": "bolt_x", "to": 1000, "dur": 0.01}), ("track", None, None, {"name": "bolt_y", "to": 700, "dur": 0.01}),
          ("track", None, None, {"name": "bolt", "to": 1.0, "dur": 0.01}), ("track", None, None, {"name": "skyflash", "to": 0.35, "dur": 0.01}), PAUSE(2.0)]
