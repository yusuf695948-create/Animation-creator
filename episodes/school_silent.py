# "Stay quiet for 1 minute = no homework" — the teacher talks first (school comedy, timer HUD)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "school_silent.mp4"
HUD = True; HUD_TOP = "S T A Y   S I L E N T"
TITLE = ["", ""]; PART = ""; END_TITLE = "NO HOMEWORK!"; NEXT = "FOLLOW FOR MORE"
BG = "classroom"; ZOOM0 = (1.1, 560, 1230); GAP_SAY = 0.22; GAP_NARR = 0.25
VOICES = {"narr": ("am_michael", 1.1)}
L = leo_summer(300, 1); L["look"].update(desk=True)
CAST = {"leo": L, "emma": emma_summer(530, 1, desk=True, lift=260, scale=0.85), "jake": jake_kid(150, 1, desk=True, lift=260, scale=0.85),
        "teacher": teacher(790, -1)}
WIDE = (1.1, 560, 1230); LEO = (1.9, 300, 1100); TEACH = (1.8, 790, 1060); EMMA = (2.0, 530, 950); JAKE = (2.0, 160, 960)
SCRIPT = [
    MUSIC("tense"),
    S("teacher", "If you stay *silent* for one minute... *no homework!*", "hands_hips"),
    TIMER(60, rate=1.6), CLOCK("SILENT CHALLENGE", "Room 7 · 2:00 PM"),
    N("The challenge *started.*"),
    CUT(*JAKE), N("Jake had to *sneeze.*"), EMO("jake", "nervous", 1.4),
    CUT(*EMMA), SFX("growl"), N("Emma's stomach *growled.*"), EMO("emma", "shock", 1.2), EMO("emma", "facepalm", 0.8),
    CUT(*LEO), N("Leo tried *so* hard not to laugh."), EMO("leo", "nervous", 1.2),
    TIMER(4, rate=1.0, jump=True), CUT(*WIDE), N("Only *four seconds* left..."),
    SFX("ring"), PROP("teacher", "phone"), EMO("teacher", "hold_shock", 1.0),
    TIMER(2, rate=0.0),
    CUT(*TEACH), S("teacher", "Hello? Oh, hi *Mom!*", "hold"),
    CUT(*WIDE), EMO("leo", "shock"), EMO("emma", "shock"), EMO("jake", "shock"),
    S("leo", "Mr. Brooks... you *talked first!*", "point", tts="Mister Brooks... you talked first!"),
    S("jake", "*NO HOMEWORK!*", "joy", tts="No homework!"), EMO("leo", "joy"), EMO("emma", "joy"),
    MUSIC("normal"),
    CUT(*TEACH), PROP("teacher", None), S("teacher", "...I'll call you back, Mom.", "facepalm"),
    N("Would *YOU* have stayed quiet?", end_sting=True),
] + END
