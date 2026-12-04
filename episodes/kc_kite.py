# KIDS-CLUB: "His kite got stuck in a tree — then the meanest kid showed up"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_kite.mp4"
TITLE = ["HIS KITE GOT STUCK IN A TREE", "...then the meanest kid showed up"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
CAST = {"tree": dict(kind="object", x=800, voice="am_adam", look={}),
        "max": max_kid(520, 1), "leo": leo_summer(-300, 1), "jake": jake_kid(1400, -1, scale=1.15)}
SCRIPT = [
    PROP("tree", "tree"), PROP("max", "kite"), EMO("max", "hold"),
    N("Max was flying his brand new *kite.*"),
    SFX("whoosh"), PROP("max", None), PROP("tree", "tree_kite"), EMO("max", "shock", 0.6),
    N("Then the wind blew it into a *tree.*"),
    S("max", "My kite! Mom *just* bought it...", "sad"),
    MOVE("leo", -300, 300, 1.2),
    S("leo", "Don't worry! I'll *get* it!", "determined"),
    MOVE("leo", 300, 680, 0.8),
    EMO("leo", "reach", 1.4),
    S("leo", "It's... too... *high!*", "reach"),
    EMO("leo", "sad"),
    MOVE("jake", 1400, 900, 1.0),
    S("jake", "Move over, *shorty.*", "mean"),
    MOVE("leo", 680, 300, 0.7, wait=False), EMO("max", "shock"),
    N("Oh no. Jake was the *meanest* kid in the park..."),
    MOVE("jake", 900, 820, 0.4),
    EMO("jake", "reach", 1.2),
    PROP("tree", "tree"), PROP("jake", "kite"), SFX("magic"), EMO("jake", "hold"),
    S("jake", "Here. *Catch.*", "joy"),
    PROP("jake", None), PROP("max", "kite"), EMO("max", "joy"),
    S("max", "Thank you, *Jake!*", "joy"),
    S("leo", "Jake... you're *helping?*", "shock"),
    S("jake", "My little brother has a kite too. Don't tell *anyone* I was nice.", "nervous"),
    N("Even the toughest kids can have a *kind* heart.", end_sting=True),
] + END
