# Cover (9:16) for kc_50_subs — the party with the "THANK YOU 50!" banner and confetti.
#   python3 cartoon/cartoon.py episodes/thumb_50_subs.py --png 1.0
#   python3 make_thumb.py thumb_50_subs.1.0.png thumbnail_50_subs.jpg "50 SUBSCRIBERS!" "THANK YOU!"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_50_subs"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "living_room"; ROOM_SNOW = False; ROOM_XMAS = False; ZOOM0 = (1.2, 540, 1260); START_T = 0.0
def HAT(c, d): return dict(d, look=dict(d["look"], party_hat=c))
CAST = {
    "jake_p": HAT((0.4, 0.8, 0.45), dict(jake_kid(190, 1), emo="joy")),
    "leo_p": HAT((0.95, 0.35, 0.5), dict(leo_summer(430, 1), emo="joy")),
    "mia_p": HAT((1, 0.75, 0.15), dict(mia(670, -1), emo="joy")),
    "emma_p": HAT((0.3, 0.6, 0.95), dict(emma_summer(900, -1), emo="joy")),
    "bal1": dict(kind="object", x=40, voice="am_adam", look={}), "bal2": dict(kind="object", x=1040, voice="am_adam", look={}),
}
m_ = CAST["mia_p"]["look"]; m_.pop("beanie", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", mittens=m_["skin"])
SCRIPT = [("weather", None, None, {"mode": "confetti"}), ("prop", "leo_p", None, {"item": "cake"}), ("prop", "bal1", None, {"item": "balloons"}), ("prop", "bal2", None, {"item": "balloons"}),
          ("pause", None, None, {"dur": 2.0})]
