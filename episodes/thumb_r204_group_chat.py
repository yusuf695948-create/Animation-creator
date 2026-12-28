# Cover (9:16) for r204_group_chat — render a frame with --png, then add text with make_thumb.py (portrait layout).
#   python3 cartoon/cartoon.py episodes/thumb_r204_group_chat.py --png 1.0
#   python3 make_thumb.py thumb_r204_group_chat.1.0.png thumbnail_r204_group_chat.jpg "WRONG GROUP CHAT" "THE TEACHER SAW IT"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "thumb_r204_group_chat"; FPS = 30; TITLE = ["", ""]; TITLE_BAND = False; START_T = 0.0
CAST = cast(teacher_x=1010); CAST["grant"]["look"]["tie"] = (0.95, 0.62, 0.2)
ZOOM0 = (1.45, 800, 1020)
SCRIPT = [PROP("grant", "smartphone"), EMO("grant", "read"), PROP("tyler", "smartphone"), EMO("tyler", "hold_shock"), EMO("sam", "laugh"), PAUSE(2.0)]
