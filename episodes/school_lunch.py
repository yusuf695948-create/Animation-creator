# "They laughed at his purple sandwich — then they tried it" (school story)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "school_lunch.mp4"
TITLE = ["THEY LAUGHED AT HIS LUNCH", "...then they tried it"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; ZOOM0 = (1.1, 560, 1230); GAP_SAY = 0.22; GAP_NARR = 0.3
L = leo_summer(560, -1); L["look"].update(desk=True)
CAST = {"max": max_kid(280, 1, desk=True), "leo": L, "jake": jake_kid(150, 1, desk=True, lift=260, scale=0.85),
        "emma": emma_summer(430, 1, desk=True, lift=260, scale=0.85), "teacher": teacher(1300, -1)}
WIDE = (1.1, 560, 1230); MAX = (2.0, 280, 1180); LEO = (1.9, 560, 1100); JAKE = (2.0, 160, 960); EMMA = (2.0, 430, 950)
SCRIPT = [
    PROP("max", "sandwich_purple"), N("Lunch time. Max opened his *lunchbox.*"),
    CUT(*JAKE), S("jake", "Ewww! Why is your sandwich *PURPLE?!*", "mean"), SFX("laugh"),
    CUT(*EMMA), S("emma", "Is it... *alive?*", "shock"),
    CUT(*MAX), S("max", "It's *ube* bread. My grandma's recipe...", "down"),
    CUT(*LEO), S("leo", "Can I *try* it?", "happy"),
    CUT(*WIDE), PROP("max", None), PROP("leo", "sandwich_bite"), EMO("max", "normal"),
    N("Leo took *one bite...*"),
    CUT(*LEO), S("leo", "This is... *AMAZING!*", "joy"),
    CUT(*JAKE), S("jake", "Wait. Can I have some *too?*", "nervous"),
    CUT(*EMMA), S("emma", "Me too! *Please?*", "joy"),
    CUT(*WIDE), PROP("leo", None), PROP("max", "sandwich_purple"),
    S("max", "Okay! There's enough for *everyone!*", "joy"),
    ("enter", "teacher", None, {"from": 1300, "to": 840, "dur": 1.0}),
    S("teacher", "Is that *ube?* ...Can I have a bite?", "hold_shock"),
    N("Don't judge food by its *color.* Try it first!", end_sting=True),
] + END
