# Cover (9:16) for kc_scp_rescue_001 — render frames with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_scp_rescue_001.py --png 1.0
#   python3 make_thumb.py thumb_scp_rescue_001.1.0.png thumbnail_scp_rescue_001.jpg "WHO SAVES YOU?" "SCP-001 vs SCP-106"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_scp_rescue_001"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "snowsite_breach"; ZOOM0 = (1.1, 500, 1080); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "guard": dict(kind="human", x=150, voice="am_puck", facing=1, front=True, z=5, emo="cower", look=dict(scale=1.1, drop_x=310)),
    "s106": dict(kind="lanky", x=790, voice="am_fenrir", facing=-1, front=True, z=0, emo="roar", look=dict(scale=1.25, style="old", fx="goo")),
    "gd": dict(kind="guardian", x=450, voice="am_michael", facing=1, z=-10, emo="guard", look=dict(scale=1.1)),
}
SCRIPT = [("tag", "guard", "YOU", {"dur": 9}), ("pause", None, None, {"dur": 2.0})]
