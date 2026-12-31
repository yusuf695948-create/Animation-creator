# Cover (9:16) for kc_scp_939_049 — SCP-939 roaring at SCP-049, red alarm light.
#   python3 cartoon/cartoon.py episodes/thumb_scp_939_049.py --png 1.0
#   python3 make_thumb.py thumb_scp_939_049.1.0.png thumbnail_scp_939_049.jpg "IT COPIED HIS VOICE" "SCP-939 vs SCP-049"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "thumb_scp_939_049"; FPS = 30
TITLE = ["", ""]; PART = ""; BG = "sectorc_breach"; ZOOM0 = (1.3, 560, 1070); START_T = 0.0; GRADE = True; IMPACT_STYLE = "real"
CAST = {
    "s939": dict(kind="mimic", x=170, voice="am_fenrir", facing=1, front=True, z=1, emo="roar", look=dict(scale=1.2)),
    "s049": dict(kind="doctor", x=800, voice="bm_george", facing=-1, front=True, z=2, emo="reach", look=dict(scale=1.1)),
}
SCRIPT = [("pause", None, None, {"dur": 2.0})]
