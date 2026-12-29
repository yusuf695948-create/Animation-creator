# Cover (9:16) for kc_scp_cn2510_scarlet — the Scarlet King half grey, the grey figure of SCP-CN-2510 in front.
#   python3 cartoon/cartoon.py episodes/thumb_scp_cn2510_scarlet.py --png 1.0
#   python3 make_thumb.py thumb_scp_cn2510_scarlet.1.0.png thumbnail_scp_cn2510_scarlet.jpg "SCARLET KING vs 2510" "A GOD TURNS NORMAL"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_scp_cn2510_scarlet"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "redrealm"; ZOOM0 = (1.0, 600, 1150); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "king": dict(kind="scarlet", x=400, voice="am_fenrir", facing=1, z=0, emo="roar", look=dict(scale=1.4)),
    "meta": dict(kind="meta", x=920, voice="am_adam", facing=-1, z=1, look=dict(scale=1.05)),
}
SCRIPT = [("track", None, None, {"name": "fade_king", "to": 0.3, "dur": 0.01}), ("pause", None, None, {"dur": 2.0})]
