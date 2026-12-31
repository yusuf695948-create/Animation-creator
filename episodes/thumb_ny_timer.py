# Cover (9:16) for kc_ny_timer — fireworks, Leo's "1 DAY" timer, friends laughing.
#   python3 cartoon/cartoon.py episodes/thumb_ny_timer.py --png 1.0
#   python3 make_thumb.py thumb_ny_timer.1.0.png thumbnail_ny_timer.jpg "HIS RESOLUTION: 1 DAY" "...THE BEST ONE"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_ny_timer"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "street_night"; ZOOM0 = (1.45, 470, 1170); START_T = 0.0; BADGE_DY = 125; BADGE_DYS = {"jake": 85}
def HAT(c, d): return dict(d, look=dict(d["look"], party_hat=c))
CAST = {
    "leo": HAT((0.95, 0.35, 0.5), dict(leo_summer(330, 1), emo="shock")),
    "jake": HAT((0.4, 0.8, 0.45), dict(jake_kid(610, -1), emo="laugh")),
    "mia": HAT((1, 0.75, 0.15), dict(mia(120, 1), emo="laugh")),
}
m_ = CAST["mia"]["look"]; m_.pop("beanie", None); m_.pop("patch", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", mittens=m_["skin"])
SCRIPT = [("weather", None, None, {"mode": "fireworks"}), ("badge", "leo", "T:1 DAY", {}), ("badge", "jake", "T:3 DAYS", {}), ("pause", None, None, {"dur": 2.0})]
