# Channel avatar: Ryan, flat school style, plain background.  python3 cartoon/cartoon.py episodes/avatar_room204.py --png 1.0
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from flat_note import CAST as _C
OUT = "brand/avatar_ryan"
TITLE = [" ", " "]; PART = ""
BG = "solid"; SOLID = (1.0, 0.78, 0.18); RAYS_AT = (290, 905)
ZOOM0 = (2.15, 290, 890)
CAST = {"ryan": dict(_C["ryan"], look=dict(_C["ryan"]["look"], desk=False), facing=1)}
CAST["ryan"]["x"] = 290
SCRIPT = [("emo", "ryan", None, {"emo": "smug"}), ("pause", None, None, {"dur": 2.0})]
