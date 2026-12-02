# Survival A/B: "Lost in the forest — keep walking or stay put?" (true advice: stay put)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "forest_survival.mp4"
HUD = True
TITLE = ["", ""]; PART = ""; END_TITLE = "YOU SURVIVED!"; NEXT = "FOLLOW FOR MORE"
BG = "forest"; ZOOM0 = (1.25, 560, 1300)
VOICES = {"narr": ("am_michael", 1.08)}
GAP_SAY = 0.25; GAP_NARR = 0.25
CAST = {"leo": leo_summer(430, 1), "ranger": ranger(-300, 1)}
SCRIPT = [
    MUSIC("tense"),
    TIMER(24 * 3600 - 1, rate=1), CLOCK("THE FOREST · 4:00 PM", "Day 1"),
    N("Leo went hiking... and got *lost.*"),
    S("leo", "Which way was the trail? They *all* look the same!", "shock"),
    SCENE("forest_night"), TIMER(20 * 3600 + 2, rate=40, jump=True), CLOCK("THE FOREST · 8:00 PM", "Day 1"),
    N("Now it's getting *dark.*"),
    CHOICE("Keep *walking* in the dark", "*Stay put* and build a shelter", hold=2.2),
    STAMP("OPTION A", None),
    S("leo", "I'll find the way out *myself!*", "determined"),
    N("Bad idea. You get *more* lost, and you could get *hurt.*"),
    STAMP("OPTION A", False), EMO("leo", "sad", 1.2),
    STAMP("OPTION B", None), EMO("leo", "normal"),
    S("leo", "I'll *stay* right here and stay warm.", "determined"),
    N("Smart. Rescuers find people *faster* when they stay in one place."),
    STAMP("OPTION B", True), EMO("leo", "joy", 1.0),
    STAMP("", None),
    SCENE("forest"), TIMER(0, rate=0, done=True, jump=True), CLOCK("THE FOREST · 7:00 AM", "Day 2"),
    MUSIC("normal"),
    MOVE("ranger", -300, 180, 1.2),
    S("ranger", "Leo? We've been *looking* for you! You did the *right* thing.", "happy"),
    S("leo", "I *made* it!", "joy"),
    N("Would *YOU* pick A or B? *Comment below!*", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
