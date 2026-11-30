# Survival-format Short: timer HUD, A/B choice, both outcomes shown (standalone, no cliffhanger).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "survive_island.mp4"
HUD = True
TITLE = ["", ""]; PART = ""; END_TITLE = "YOU SURVIVED!"; NEXT = "FOLLOW FOR MORE"
BG = "island"; ZOOM0 = (1.25, 560, 1300)
VOICES = {"narr": ("am_michael", 1.08)}
GAP_SAY = 0.25; GAP_NARR = 0.25
CAST = {"leo": leo_summer(430, 1)}
def N(text, **kw): return ("narr", "narr", text, kw)
def S(text, emo, **kw): return ("say", "leo", text, dict(emo=emo, **kw))
def TIMER(left, **kw): return ("timer", None, None, dict(left=left, **kw))
def CLOCK(text, sub=""): return ("clock", None, text, {"sub": sub})
def STAMP(text, ok=None): return ("stamp", None, text, {"ok": ok})
SCRIPT = [
    ("music", None, None, {"mode": "tense"}),
    TIMER(24 * 3600 - 1, rate=1), CLOCK("THE ISLAND · 9:00 AM", "Day 1"),
    N("Leo's boat *crashed* on an island."),
    N("Rescue comes in *24 hours.*"),
    S("Okay. Don't panic. *Don't panic!*", "shock"),
    TIMER(19 * 3600 + 2, rate=40, jump=True), CLOCK("THE ISLAND · 2:00 PM", "Day 1"),
    S("So... *thirsty...*", "down"),
    N("No water. *95 degrees.* He has to drink. *Now.*", tts="No water. Ninety five degrees. He has to drink. Now."),
    ("choice", None, None, {"a": "Drink the *ocean* water", "b": "Open a *coconut*", "hold": 2.2}),
    STAMP("OPTION A", None),
    S("The ocean is *right here!*", "happy"),
    N("Bad idea. Salt water makes you *even thirstier.*"),
    STAMP("OPTION A", False), ("emo", "leo", None, {"emo": "sad", "dur": 1.2}),
    STAMP("OPTION B", None), ("emo", "leo", None, {"emo": "normal"}), ("prop", "leo", None, {"item": "coconut"}),
    S("A coconut! Let's *crack* it open!", "hold"),
    N("Coconut water is *safe* to drink. Smart move."),
    STAMP("OPTION B", True), ("emo", "leo", None, {"emo": "joy", "dur": 1.0}),
    STAMP("", None), ("prop", "leo", None, {"item": None}),
    TIMER(0, rate=0, done=True, jump=True), CLOCK("THE ISLAND · 9:00 AM", "Day 2"),
    ("music", None, None, {"mode": "normal"}),
    N("24 hours later... *RESCUE!*", sfx="magic", end_sting=True, tts="Twenty four hours later... rescue!"),
    S("I *made* it!", "joy"),
    N("Would *YOU* pick A or B? *Comment below!*"),
    ("end", None, None, {"dur": 2.2}),
]
