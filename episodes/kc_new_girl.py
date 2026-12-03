# KIDS-CLUB: "The new girl ate lunch alone every day — until two kids walked over"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_new_girl.mp4"
TITLE = ["THE NEW GIRL WAS ALWAYS ALONE", "...until two kids walked over"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
SKD = (0.55, 0.36, 0.24)
LILY = dict(kind="kid", x=280, voice="af_aoede", speed=1.05, facing=1, color=(0.95, 0.6, 0.15),
            look=dict(skin=SKD, hair=(0.08, 0.05, 0.04), hair_style="bun", jacket=(1.0, 0.8, 0.25), pants=(0.3, 0.3, 0.55),
                      mittens=SKD, shoes=(0.9, 0.3, 0.4)))
CAST = {"lily": LILY, "emma": emma_summer(1400, -1), "leo": leo_summer(1400, -1), "jake": jake_kid(-300, 1)}
SCRIPT = [
    EMO("lily", "sad"),
    N("Every day, the new girl ate lunch *alone.*"),
    MOVE("jake", -300, 1400, 2.2, wait=False),
    N("Kids walked past her... but *nobody* said hi."),
    PLACE("emma", 1400), PLACE("leo", 1400),
    MOVE("emma", 1400, 900, 1.2, wait=False), MOVE("leo", 1400, 680, 1.2),
    ZOOM(1.45, 790, 1330),
    S("emma", "Leo... she's *always* alone.", "sad"),
    S("leo", "Then let's go say *hi.*", "determined"),
    ZOOM(1.2, 560, 1300),
    MOVE("leo", 680, 530, 0.9, wait=False), MOVE("emma", 900, 780, 0.9),
    S("emma", "Hi! I'm Emma. Want to eat lunch *with us?*", "happy"),
    S("lily", "...Really? *Me?*", "shock"),
    PROP("leo", "cookie"),
    S("leo", "Of course! Do you like *cookies?*", "hold"),
    PROP("leo", None), PROP("lily", "cookie"), EMO("lily", "joy"),
    S("lily", "I've been waiting *all week* for someone to say that.", "happy"),
    EMO("emma", "joy"), EMO("leo", "joy"),
    N("One *hello* can change someone's whole day. Who will *you* say hi to?", end_sting=True),
] + END
