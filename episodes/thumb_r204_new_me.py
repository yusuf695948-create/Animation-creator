# Cover (9:16) for r204_new_me — Ryan in a tie and glasses, hand up; the class in shock.
#   python3 cartoon/cartoon.py episodes/thumb_r204_new_me.py --png 1.0
#   python3 make_thumb.py thumb_r204_new_me.1.0.png thumbnail_r204_new_me.jpg "NEW YEAR, NEW ME?" "MOM TEXTED THE TEACHER"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_new_me"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0
NEWRYAN = T(640, "am_liam", 1.08, 1, desk=True, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="part", shirt=(0.96, 0.96, 0.98),
            tie=(0.2, 0.3, 0.62), glasses=True, collar=(1, 1, 1))
CAST = cast(teacher_x=1010, ryan=NEWRYAN); CAST["tyler"]["x"] = 230; ZOOM0 = (1.45, 760, 1020)
SCRIPT = [EMO("ryan", "raise"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("zoe", "shock"), EMO("grant", "shock"), PAUSE(2.0)]
