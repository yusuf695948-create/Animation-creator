# KIDS-CLUB: "He shared his lunch with a stranger — the next day a millionaire walked into his class"
# Retention-focused version: cold open (show the payoff first), "1 DAY EARLIER" rewind, fast cuts, short lines,
# big centered narration, reveal sounds, twist + comeback line at the end.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_millionaire.mp4"
TITLE = ["HE SHARED HIS LUNCH WITH A STRANGER", "the next day a MILLIONAIRE walked in"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; ZOOM0 = (1.5, 760, 1270); BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
SK = (1.0, 0.84, 0.72); BEARD = (0.82, 0.82, 0.85)
POOR = dict(kind="kid", x=-999, voice="am_santa", speed=1.0, facing=-1, color=(0.5, 0.42, 0.32),
            look=dict(skin=SK, hair=BEARD, hair_style="short", beard=BEARD, beanie=(0.45, 0.4, 0.35), jacket=(0.5, 0.42, 0.32),
                      patch=(0.75, 0.55, 0.35), pants=(0.35, 0.32, 0.3), mittens=SK, shoes=(0.3, 0.22, 0.15), scale=1.1))
RICH = dict(kind="kid", x=820, voice="am_santa", speed=1.0, facing=-1, color=(0.75, 0.6, 0.15),
            look=dict(skin=SK, hair=BEARD, hair_style="short", beard=BEARD, tophat=(0.12, 0.12, 0.15), jacket=(0.15, 0.15, 0.2),
                      collar=(1, 1, 1), tie=(0.8, 0.15, 0.2), chain=True, pants=(0.15, 0.15, 0.2), mittens=SK, shoes=(0.1, 0.1, 0.1),
                      scale=1.1, lift=40))
LC = leo_summer(300, 1); LC["look"].update(desk=True)
JC = jake_kid(530, 1, desk=True, lift=260, scale=0.85)
CAST = {"leo_c": LC, "jake_c": JC, "rich": RICH, "poor": POOR, "leo": leo_summer(-999, 1), "jake": jake_kid(-999, 1)}
WIDE = (1.1, 560, 1230); LEO = (1.9, 300, 1100); JAKE = (2.0, 530, 950); RICHC = (1.7, 800, 1080)
def YEAR(y): return ("year", None, y, {})
def SWAP(bg): return ("bgswap", None, None, {"bg": bg})
SCRIPT = [
    # ---- cold open: the payoff first
    PROP("rich", "big_check"), EMO("rich", "hold"), EMO("jake_c", "shock"), EMO("leo_c", "shock"),
    N("This kid gave his lunch to a *stranger...*"),
    CUT(*WIDE), SFX("boom"),
    N("...and the next day, a *MILLIONAIRE* walked into his class!", tts="...and the next day, a millionaire walked into his class!"),
    SFX("rewind"), SCENE("park"), YEAR("1 DAY EARLIER"),
    PLACE("leo_c", -999), PLACE("jake_c", -999), PLACE("rich", -999),
    PLACE("leo", 400, "hold"), PLACE("jake", 170, "mean"), PLACE("poor", 800, "down"), PROP("leo", "sandwich"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.2, 560, 1300), "cut": True}),
    S("jake", "Ew. Don't go near him. He *smells.*", "mean"),
    CUT(1.6, 420, 1320), S("leo", "He looks really *hungry...*", "hold_sad"),
    CUT(1.5, 620, 1320), S("leo", "Here, sir. You can have *half.*", "hold"),
    PROP("leo", "sandwich_half"), PROP("poor", "sandwich_half"), EMO("poor", "hold"),
    CUT(1.8, 800, 1180), S("poor", "Thank you, young man. What's your *name?*", "hold"),
    CUT(1.6, 420, 1320), S("leo", "I'm *Leo!*", "happy"),
    # ---- the next day
    SFX("whoosh"), SCENE("classroom"), YEAR("THE NEXT DAY"),
    PLACE("leo", -999), PLACE("jake", -999), PLACE("poor", -999), PROP("rich", None),
    PLACE("leo_c", 300, "normal"), PLACE("jake_c", 530, "normal"), PLACE("rich", 1150, "normal"),
    ("pause", None, None, {"dur": 0.0, "zoom": WIDE, "cut": True}),
    SWAP("classroom_open"), SFX("creak"), MOVE("rich", 1150, 820, 1.1), SWAP("classroom"),
    CUT(*JAKE), S("jake_c", "Whoa... who's *THAT?*", "shock"),
    CUT(*RICHC), S("rich", "Yesterday, only *ONE* kid was kind to me.", "point"),
    CUT(*LEO), SFX("boom"), S("leo_c", "Wait... it's *YOU?!*", "shock"),
    CUT(*RICHC), PROP("rich", "big_check"), EMO("rich", "hold"), SFX("magic"),
    S("rich", "For your school, Leo: a brand new *playground!*", "hold"),
    CUT(*WIDE), SFX("applause"), EMO("leo_c", "joy"),
    CUT(*JAKE), S("jake_c", "Hey! I was nice to you *too!*", "nervous"),
    CUT(*RICHC), S("rich", "You said I *smelled.*", "hold"),
    CUT(*WIDE), SFX("laugh"), EMO("jake_c", "facepalm"),
    N("Kindness is *never* wasted.", end_sting=True),
] + END
