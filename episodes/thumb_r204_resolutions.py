# Cover (9:16) for r204_resolutions — Mr. Grant laughing for the first time, Ryan cheering.
#   python3 cartoon/cartoon.py episodes/thumb_r204_resolutions.py --png 1.0
#   python3 make_thumb.py thumb_r204_resolutions.1.0.png thumbnail_r204_resolutions.jpg "THE TEACHER LAUGHED" "FIRST TIME EVER"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_resolutions"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0
CAST = cast(teacher_x=1010); CAST["ryan"]["x"], CAST["tyler"]["x"] = 640, 230; ZOOM0 = (1.45, 800, 1020)
SCRIPT = [PROP("grant", "paper"), EMO("grant", "laugh"), EMO("ryan", "cheer"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), PAUSE(2.0)]
