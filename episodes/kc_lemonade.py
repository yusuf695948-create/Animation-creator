# KIDS-CLUB: "Nobody bought the little boy's lemonade — until one kid tried it"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_lemonade.mp4"
TITLE = ["NOBODY BOUGHT HIS LEMONADE", "...until one kid tried it"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
CAST = {"max": max_kid(545, -1, lift=135), "leo": leo_summer(-300, 1), "emma": emma_summer(1400, -1), "jake": jake_kid(1400, -1),
        "stand": dict(kind="object", x=545, voice="am_adam", look={}, front=True)}
SCRIPT = [
    PROP("stand", "lemon_stand"), EMO("max", "happy"),
    N("Max opened his very first *lemonade stand.*"),
    EMO("max", "sad"),
    N("One hour later... *nobody* had stopped."),
    MOVE("jake", 1400, 900, 1.0),
    S("jake", "Lemonade? That's for *babies.*", "mean"),
    MOVE("jake", 900, 1400, 1.0, wait=False),
    S("max", "Maybe I should just *give up...*", "sad"),
    MOVE("leo", -300, 215, 1.2),
    PROP("leo", "money"),
    S("leo", "One lemonade, *please!*", "hold"),
    PROP("leo", "lemonade"), EMO("max", "shock"),
    S("leo", "WOW! This is the *BEST* lemonade in the *whole* town!", "joy", tts="Wow! This is the best lemonade in the whole town!"),
    ZOOM(1.0, 560, 1270),
    MOVE("emma", 1400, 860, 1.0),
    S("emma", "The best in town? I want *one!*", "happy"),
    MOVE("jake", 1400, 1015, 1.0),
    S("jake", "...Can I have one *too?*", "nervous"),
    PROP("stand", "lemon_stand_sold"), SFX("magic"), EMO("max", "joy"), EMO("emma", "hold"),
    N("Ten minutes later... Max *sold out!*"),
    S("max", "Leo... why did you *do* that?", "happy"),
    S("leo", "Everyone just needed *one* person to go first.", "happy"),
    N("Sometimes all it takes is *one* person who believes in you.", end_sting=True),
] + END
