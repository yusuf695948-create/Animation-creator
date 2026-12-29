# Cover (9:16) for r204_ai_essay — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_r204_ai_essay.py --png 1.0
#   python3 make_thumb.py thumb_r204_ai_essay.1.0.png thumbnail_r204_ai_essay.jpg "AI WROTE HIS ESSAY" "THE TEACHER KNEW"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_ai_essay"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0
CAST = cast(teacher_x=1010); CAST["ryan"]["x"], CAST["tyler"]["x"] = 640, 230; ZOOM0 = (1.45, 700, 1020)
SCRIPT = [PROP("grant", "test_f"), EMO("grant", "smug"), EMO("ryan", "shock"), EMO("tyler", "laugh"), PAUSE(2.0)]
