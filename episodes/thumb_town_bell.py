# Cover (9:16) for kc_town_bell — sad Leo with the golden LIE bell over his head, friends shocked.
#   python3 cartoon/cartoon.py episodes/thumb_town_bell.py --png 1.0
#   python3 make_thumb.py thumb_town_bell.1.0.png thumbnail_town_bell.jpg "HE SAID \"I'M FINE\"" "THE BELL RANG"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_town_bell"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "park"; ZOOM0 = (1.45, 760, 1170); START_T = 0.0
CAST = {
    "mia": dict(mia(620, 1), emo="shock"),
    "leo": dict(leo_summer(900, -1), emo="sad"),
}
m_ = CAST["mia"]["look"]; m_.pop("beanie", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", mittens=m_["skin"])
SCRIPT = [("badge", "leo", "LIE", {}), ("pause", None, None, {"dur": 2.0})]
