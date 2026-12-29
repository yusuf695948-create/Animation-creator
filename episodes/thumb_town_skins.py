# Cover (9:16) for kc_town_skins — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_town_skins.py --png 1.0
#   python3 make_thumb.py thumb_town_skins.1.0.png thumbnail_town_skins.jpg "DEFAULT SKIN?" "HE OWNS THE GAME"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from kc_town_skins import CAST as _C, DEF_LEO, GOLD_JAKE
from common_cast import *; from steps import *
OUT = "thumb_town_skins"; FPS = 30; TITLE = ["", ""]; PART = ""; BG = "blocktown"; START_T = 0.0
CAST = {"leo": dict(_C["leo"], x=360, facing=1), "jake": dict(_C["jake"], x=720, facing=-1)}
ZOOM0 = (1.55, 540, 1190)
SCRIPT = [("badge", "leo", "OWNER", {}), ("badge", "jake", "$1,000,000", {}), EMO("leo", "smug"), EMO("jake", "shock"), PAUSE(2.0)]
