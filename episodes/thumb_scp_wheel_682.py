# Cover (9:16) for kc_scp_wheel_682 — the Gate Guardian vs SCP-682 with the wheel behind.
#   python3 cartoon/cartoon.py episodes/thumb_scp_wheel_682.py --png 1.0
#   python3 make_thumb.py thumb_scp_wheel_682.1.0.png thumbnail_scp_wheel_682.jpg "WHO STOPS 682?" "SPIN THE WHEEL"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_scp_wheel_682"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "site_breach"; ZOOM0 = (1.0, 600, 1250); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "gd": dict(kind="guardian", x=330, voice="am_michael", facing=1, z=-10, emo="roar", look=dict(scale=1.05)),
    "s682": dict(kind="reptile", x=1080, voice="am_fenrir", facing=-1, emo="roar", look=dict(scale=0.85)),
}
SCRIPT = [("pause", None, None, {"dur": 2.0})]
