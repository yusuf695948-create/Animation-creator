# Cover (9:16) for kc_rescue_arthur — King Arthur with glowing Excalibur between YOU and the Headless Horseman.
#   python3 cartoon/cartoon.py episodes/thumb_rescue_arthur.py --png 1.0
#   python3 make_thumb.py thumb_rescue_arthur.1.0.png thumbnail_rescue_arthur.jpg "WHO PROTECTS YOU?" "HEADLESS HORSEMAN vs KING ARTHUR"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_rescue_arthur"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "hollow"; ZOOM0 = (1.12, 560, 1150); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
CAST = {
    "you": dict(kind="human", x=150, voice="am_puck", facing=1, front=True, z=1, emo="cower", look=dict(scale=1.1, outfit="hoodie", fog=False, drop_x=330)),
    "hh": dict(kind="horseman", x=870, voice="am_fenrir", facing=-1, front=True, z=0, emo="present", look=dict(scale=1.2)),
    "kn": dict(kind="knight", x=430, voice="bm_george", facing=1, front=True, z=3, emo="roar", look=dict(scale=1.12)),
}
SCRIPT = [("tag", "you", "YOU", {"dur": 5.0}), ("pause", None, None, {"dur": 2.0})]
