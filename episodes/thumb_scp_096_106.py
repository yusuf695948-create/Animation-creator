# Cover (9:16) for kc_scp_096_106 — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_scp_096_106.py --png 1.0
#   python3 make_thumb.py thumb_scp_096_106.1.0.png thumbnail_scp_096_106.jpg "096 vs 106" "HE PLANNED IT"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_scp_096_106"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "sectorc_breach"; ZOOM0 = (1.12, 540, 1140); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "guard": dict(kind="human", x=540, voice="am_puck", facing=-1, front=True, z=5, emo="scared", look=dict(scale=1.1, drop_x=-999)),
    "s096": dict(kind="lanky", x=200, voice="am_fenrir", facing=1, front=True, z=1, emo="roar", look=dict(scale=1.2)),
    "s106": dict(kind="lanky", x=880, voice="am_fenrir", facing=-1, front=True, z=0, emo="roar", look=dict(scale=1.25, style="old", fx="goo")),
}
SCRIPT = [("pause", None, None, {"dur": 2.0})]
