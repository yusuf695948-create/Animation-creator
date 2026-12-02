# "He copied my whole test — even my name" (school comedy)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "school_cheat.mp4"
TITLE = ["HE COPIED MY WHOLE TEST", "...even my NAME"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; ZOOM0 = (1.1, 580, 1230); GAP_SAY = 0.22; GAP_NARR = 0.3
L = leo_summer(250, 1); L["look"].update(desk=True)
CAST = {"leo": L, "jake": jake_kid(610, -1, desk=True), "emma": emma_summer(430, 1, desk=True, lift=260, scale=0.85),
        "teacher": teacher(905, -1)}
WIDE = (1.1, 580, 1230); LEO = (1.9, 250, 1100); JAKE = (1.9, 610, 1100); TEACH = (1.8, 905, 1060); BOTH = (1.45, 430, 1150)
SCRIPT = [
    PROP("leo", "test"), PROP("jake", "test"),
    S("teacher", "Pop quiz! *No* talking. *No* peeking.", "hands_hips"),
    CUT(*JAKE), N("Jake didn't study. *At all.*"),
    S("jake", "Psst... Leo... move your arm a little.", "nervous"),
    CUT(*BOTH), N("So he copied *everything.* Every. Single. Answer."),
    EMO("jake", "mean", 0.8),
    CUT(*WIDE), PROP("leo", None), PROP("jake", None), PROP("teacher", "test_aplus"),
    S("teacher", "Leo... *A-plus!* Great job.", "hold"),
    CUT(*LEO), S("leo", "Yes!", "joy"),
    CUT(*TEACH), S("teacher", "And Jake... *also* A-plus?", "hold_shock"),
    CUT(*JAKE), S("jake", "What can I say? I'm just *smart.*", "mean"),
    CUT(*TEACH), S("teacher", "Then why does your test say... *'Leo'* at the top?", "hold"),
    CUT(*JAKE), SFX("laugh"), S("jake", "...Leo is my *middle* name?", "nervous"),
    CUT(*WIDE), EMO("emma", "facepalm"),
    S("teacher", "Detention, Jake. *Leo.*", "point"),
    N("If you copy... at least don't copy the *name.*"),
] + END
