# Cover (9:16) for kc_silbon_chupa — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_silbon_chupa.py --png 1.0
#   python3 make_thumb.py thumb_silbon_chupa.1.0.png thumbnail_silbon_chupa.jpg "EL SILBÓN vs CHUPACABRA" "WHO WINS?"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "thumb_silbon_chupa"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "llanos"; ZOOM0 = (0.95, 640, 1080); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "silbon": dict(kind="silbon", x=830, voice="am_fenrir", facing=-1, front=True, z=2, emo="roar", look=dict(scale=1.3)),
    "chupa": dict(kind="chupa", x=330, voice="am_fenrir", facing=1, front=True, z=3, emo="roar", look=dict(scale=1.15)),
}
SCRIPT = [("track", None, None, {"name": "grow", "to": 1.12, "dur": 0.01}), PAUSE(2.0)]
