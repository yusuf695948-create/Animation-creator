# Thumbnail scene for Room 204 "Operation: Get The Phone" (render with --png 1.0, then add text with make_thumb.py)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_phone"; LANDSCAPE = True; FPS = 30; TITLE_BAND = False; SUBS = False
TITLE = ["", ""]; ZOOM0 = (1.25, 1330, 900)
CAST = cast(teacher_x=1010)
CAST["grant"]["x"] = 1180
CAST["sam"].update(x=780, facing=1)
CAST["tdesk"] = dict(kind="object", x=1150, voice="am_adam", front=True, look=dict(scale=1.25))
SCRIPT = [("prop", "tdesk", None, {"item": "teacher_desk"}), ("prop", "grant", None, {"item": "phone"}),
          ("emo", "grant", None, {"emo": "hold_smug"}), ("emo", "tyler", None, {"emo": "shock"}),
          ("emo", "ryan", None, {"emo": "shock"}), ("emo", "sam", None, {"emo": "smug"}), ("emo", "mia", None, {"emo": "shock"}),
          ("pause", None, None, {"dur": 2.0})]
