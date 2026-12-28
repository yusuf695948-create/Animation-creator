# Cover (9:16) for kc_llorona_cucuy — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_llorona_cucuy.py --png 1.0
#   python3 make_thumb.py thumb_llorona_cucuy.1.0.png thumbnail_llorona_cucuy.jpg "LA LLORONA vs EL CUCUY" "WHO WINS?"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "thumb_llorona_cucuy"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "river"; ZOOM0 = (1.05, 600, 1100); START_T = 0.0
GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "cucuy": dict(kind="cucuy", x=330, voice="am_fenrir", facing=1, front=True, z=3, emo="roar", look=dict(scale=1.45)),
    "llorona": dict(kind="llorona", x=820, voice="af_heart", facing=-1, front=True, z=2, emo="reach", look=dict(scale=1.15)),
}
SCRIPT = [PAUSE(2.0)]
