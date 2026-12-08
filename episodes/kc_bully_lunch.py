# KIDS-CLUB: "The bully stole his lunch every day — then he found out why"
# Retention recipe: cold open with the hook line at t=0, rewind, day labels, fast cuts, twist, warm comeback line.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_bully_lunch.mp4"
TITLE = ["THE BULLY STOLE HIS LUNCH EVERY DAY", "...then he found out WHY"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.45, 560, 1320); BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
CAST = {"leo": leo_summer(360, 1), "jake": jake_kid(740, -1, scale=1.12), "max": max_kid(-999, -1)}
WIDE = (1.2, 560, 1300); LEOC = (1.7, 380, 1320); JAKEC = (1.6, 740, 1290)
def DAY(d): return ("year", None, d, {})
SCRIPT = [
    # ---- cold open
    PROP("jake", "sandwich"), EMO("jake", "mean"), EMO("leo", "sad"),
    N("Every day, the bully took Leo's *lunch...*"),
    CUT(*LEOC), SFX("boom"),
    N("...until Leo found out *WHY.*", tts="...until Leo found out why."),
    SFX("rewind"), DAY("MONDAY"), PROP("jake", None), PROP("leo", "sandwich"), EMO("leo", "hold"), EMO("jake", "mean"),
    CUT(*JAKEC), S("jake", "Give me your lunch, *shrimp.*", "mean"),
    CUT(*WIDE), PROP("leo", None), PROP("jake", "sandwich"), EMO("leo", "sad"), SFX("whoosh"),
    DAY("TUESDAY"), CUT(*LEOC), N("Tuesday. *Again.*"),
    DAY("WEDNESDAY"), CUT(*WIDE), N("On Wednesday... Leo *followed* him."),
    # ---- the secret
    SCENE("park"), PLACE("leo", 130, "nervous"), PLACE("jake", 560, "hold"), PLACE("max", 860, "sad"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.2, 560, 1300), "cut": True}),
    CUT(1.6, 700, 1310), S("jake", "Here, buddy. Eat it *all.*", "hold"),
    PROP("jake", None), PROP("max", "sandwich"), EMO("max", "hold"),
    S("max", "But Jake... aren't *you* hungry?", "hold"),
    CUT(1.7, 560, 1290), S("jake", "...I already *ate.*", "sad"),
    CUT(1.7, 150, 1320), SFX("boom"), EMO("leo", "shock"),
    N("Jake's family couldn't *afford* lunch."),
    # ---- the next day
    DAY("THURSDAY"), SCENE("park"), PLACE("leo", 330, "hold"), PLACE("jake", 640, "normal"), PLACE("max", 900, "normal"),
    PROP("max", None), PROP("leo", "lunchbox"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.15, 600, 1300), "cut": True}),
    CUT(1.7, 360, 1320), S("leo", "I made *extra.* One for you... and one for your *brother.*", "hold"),
    CUT(1.7, 640, 1290), S("jake", "Why would you help *ME?*", "shock", tts="Why would you help me?"),
    CUT(1.7, 360, 1320), S("leo", "Because *everyone* deserves lunch.", "happy"),
    CUT(1.15, 600, 1300), PROP("leo", None), PROP("jake", "sandwich"), PROP("max", "sandwich_half"), SFX("magic"),
    EMO("max", "joy"), EMO("jake", "hold"),
    S("jake", "...Thanks, Leo. Sorry I was a *jerk.*", "hold"),
    S("max", "Can you make *cookies* tomorrow?", "joy"), SFX("laugh"),
    N("You never know what someone is going *through.*", end_sting=True),
] + END
