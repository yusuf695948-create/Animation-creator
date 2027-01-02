# Cover (9:16) for kc_grandma_dance — Grandma's headspin on the talent show stage, Leo and Jake in shock.
#   python3 cartoon/cartoon.py episodes/thumb_grandma_dance.py --png 1.0
#   python3 make_thumb.py thumb_grandma_dance.1.0.png thumbnail_grandma_dance.jpg "THEY LAUGHED AT GRANDMA" "...THEN SHE DID THIS"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_grandma_dance"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "stage"; ZOOM0 = (1.35, 560, 1270); START_T = 0.0
SKG = (1.0, 0.84, 0.72)
CAST = {
    "leo": dict(leo_summer(250, 1), emo="shock"),
    "jake": dict(jake_kid(870, -1), emo="shock"),
    "gran": dict(kind="kid", x=560, voice="bf_isabella", facing=1, emo="headspin",
                 look=dict(skin=SKG, mittens=SKG, hair=(0.85, 0.85, 0.88), hair_style="bun", glasses=True, jacket=(0.6, 0.4, 0.62),
                           pants=(0.35, 0.3, 0.4), shoes=(0.95, 0.95, 0.97), scale=1.05)),
}
SCRIPT = [("pause", None, None, {"dur": 2.0})]
