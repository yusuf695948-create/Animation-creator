# Cover (9:16) for r204_last_one — Mr. Grant with the giant $10,000 check, Ryan and the YouTuber in shock.
#   python3 cartoon/cartoon.py episodes/thumb_r204_last_one.py --png 1.0
#   python3 make_thumb.py thumb_r204_last_one.1.0.png thumbnail_r204_last_one.jpg "LAST ONE IN CLASS WINS \$10,000" "THE TEACHER PLAYED TOO"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_last_one"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0
CAST = cast(teacher_x=1010); ZOOM0 = (1.25, 720, 1030)
CAST["chase"] = T(420, "am_puck", 1.1, 1, z=60, desk=False, skin=SK1, hair=(0.98, 0.85, 0.35), hair_style="messy",
                  shirt=(0.2, 0.82, 0.42), hood=True, pants=(0.2, 0.22, 0.3), shoes=(1, 1, 1), scale=1.02)
SCRIPT = [("prop", "grant", None, {"item": "check:$10,000|PAY TO: THE LAST ONE IN ROOM 204"}), EMO("grant", "hold_smug"), EMO("chase", "shock"),
          EMO("ryan", "shock"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("zoe", "shock"), PAUSE(2.0)]
