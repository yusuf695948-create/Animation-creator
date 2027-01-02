# Thumbnail (16:9) for Room 204 "Mr. Grant Is Leaving" (render with --png 1.0, then add text with make_thumb.py)
#   THUMB_POS=top python3 make_thumb.py thumb_r204_goodbye.1.0.png thumbnail_r204_goodbye.jpg "TEACHER'S LAST DAY?" "WE GOT IT SO WRONG"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_goodbye"; LANDSCAPE = True; FPS = 30; TITLE_BAND = False; SUBS = False
TITLE = ["", ""]; ZOOM0 = (1.15, 720, 840)
CAST = cast(teacher_x=1010)
CAST.update({
    "tdesk": dict(kind="object", x=1330, voice="am_adam", front=True, look=dict(scale=1.25)),
    "cake": dict(kind="object", x=1290, voice="am_adam", front=True, look=dict(y=1222, scale=1.0)),
    "bal": dict(kind="object", x=1500, voice="am_adam", look=dict(y=1150)),
    "banner": dict(kind="object", x=700, voice="am_adam", look=dict(y=560)),
})
SCRIPT = [("prop", "tdesk", None, {"item": "teacher_desk"}), ("prop", "cake", None, {"item": "cake:GOODBYE, MR. GRANT!"}),
          ("prop", "bal", None, {"item": "balloons"}), ("prop", "banner", None, {"item": "banner:WE'LL MISS YOU!"}),
          ("emo", "grant", None, {"emo": "shock"}), ("emo", "tyler", None, {"emo": "cheer"}), ("emo", "ryan", None, {"emo": "cheer"}),
          ("emo", "sam", None, {"emo": "cheer"}), ("emo", "mia", None, {"emo": "cheer"}), ("emo", "zoe", None, {"emo": "cheer"}),
          ("pause", None, None, {"dur": 2.0})]
