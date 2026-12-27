# KIDS-CLUB "In this town..." story (owner asked for the popular "In this town" format, Dec 2026).
# Our own idea: in this town your palm shows your future job on your 10th birthday — Leo's palm is blank.
# Everyone laughs; little Max crashes his bike and the "labeled" kids say "not my job"; Leo fixes it anyway;
# his palm lights up with every job, then ANYTHING! Twist: Mayor Joe's palm was blank too. Comeback line at the end.
# No snow. Our cartoon style (kind="kid"), BIGCAP narration, palm close-ups via ("insert", None, "palm:WORD", ...).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_town_palm.mp4")
TITLE = ["IN THIS TOWN, YOUR PALM", "shows your FUTURE JOB"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "street_day"; BIGCAP = True; START_T = 0.0; INSERT_CAPS = True; MUSIC0 = "normal"
GAP_SAY = 0.12; GAP_NARR = 0.15
VOICES = {"narr": ("am_michael", 1.08)}
SKO = (1.0, 0.82, 0.7)
MAYOR = dict(kind="kid", x=-999, voice="bm_george", speed=1.0, facing=-1, color=(0.25, 0.3, 0.5),
             look=dict(skin=SKO, hair=(0.85, 0.85, 0.88), hair_style="bald", beard=(0.95, 0.95, 0.97), glasses=True,
                       jacket=(0.25, 0.3, 0.5), collar=(1, 1, 1), tie=(0.85, 0.2, 0.25), pants=(0.25, 0.25, 0.32),
                       mittens=SKO, shoes=(0.2, 0.14, 0.1), scale=1.12, lift=30))
CAST = {
    "leo": leo_summer(430, 1),
    "emma": dict(emma_summer(190, 1), voice="af_bella", speed=1.1),
    "jake": dict(jake_kid(700, -1), voice="am_fenrir", speed=1.12),
    "max": dict(max_kid(-999, -1), voice="af_heart", speed=1.15),
    "bike": dict(kind="object", x=-999, voice="am_adam", look=dict(scale=0.75)),
    "mayor": MAYOR,
}
def INS(item, dur=1.6, scale=3.0, dy=-170): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
WIDE = (1.1, 470, 1270); LEO = (1.8, 430, 1150); EMMA = (1.8, 200, 1150); JAKE = (1.8, 690, 1150)
BIKE = (1.2, 760, 1270); END2 = (1.1, 640, 1270); JAKE2 = (1.8, 590, 1150); LEO2 = (1.8, 790, 1150); MAY = (1.55, 900, 1120)
SCRIPT = [
    # ---- the rule (hook in the first second)
    EMO("emma", "wave"), EMO("jake", "wave"), CUT(*WIDE), INS("palm:DOCTOR", 2.8), SFX("magic"),
    N("In this town, on your *tenth birthday*... your palm shows your *future job.*",
      tts="In this town, on your tenth birthday... your palm shows your future job."),
    CUT(*EMMA), INS("palm:PILOT", 1.5), SFX("magic"), S("emma", "*Pilot!* I knew it!", "joy"),
    CUT(*JAKE), INS("palm:CHEF", 1.5), SFX("magic"), S("jake", "*Chef!* Free pizza *forever!*", "joy"),
    # ---- Leo's palm is blank
    CUT(*LEO), EMO("leo", "wave"), S("leo", "My turn! My *turn!*", "joy"),
    INS("palmL:", 2.0), SFX("buzz"), PAUSE(0.4), EMO("leo", "shock"), S("leo", "It's... *blank?*", "shock"),
    CUT(*JAKE), S("jake", "Blank? You'll be *NOTHING!*", "point"), SFX("laugh"),
    CUT(*LEO), EMO("leo", "sad"), PAUSE(0.5),
    # ---- the test
    PLACE("max", 1010, "sad"), PLACE("bike", 880), PROP("bike", "bike_parts"), SFX("crash"), EMO("jake", "shock"), MOVE("jake", 700, 590, 0.4, wait=False), CUT(*BIKE), PAUSE(0.45),
    CUT(*BIKE), S("max", "My bike! *Help!*", "sad"),
    CUT(*EMMA), S("emma", "I'm a pilot, not a *mechanic!*", "shrug"),
    CUT(*JAKE2), S("jake", "Don't look at me. *Chef.*", "shrug"),
    CUT(*LEO), S("leo", "I'll *try.*", "determined"),
    CUT(*BIKE), MOVE("leo", 430, 790, 0.8), PROP("leo", "wrench"), EMO("leo", "determined"), SFX("clang"), PAUSE(0.35), SFX("clang"), PAUSE(0.35),
    PROP("bike", "bike_done"), SFX("magic"), EMO("max", "joy"), S("max", "You *fixed* it!", "joy"),
    # ---- the palm wakes up
    PROP("leo", None), CUT(*LEO2), EMO("leo", "wave"),
    N("Then Leo's palm started to *glow...*", tts="Then Leo's palm started to glow..."),
    INS("palmL:MECHANIC|DOCTOR|PILOT|CHEF|ARTIST|TEACHER", 1.8), SFX("whoosh"), PAUSE(1.8),
    INS("palmL:ANYTHING!", 2.4, 3.3), SFX("magic"), SFX("boom"), S("leo", "*ANYTHING?!*", "shock", tts="Anything?!"),
    # ---- the twist
    MOVE("max", 1010, 1350, 0.5, wait=False), MOVE("bike", 880, 1250, 0.5, wait=False),
    PLACE("mayor", 1250), MOVE("mayor", 1250, 990, 0.8), CUT(*MAY),
    S("mayor", "Blank means nobody chose for you, Leo. *You* choose.", "happy"),
    INS("palmO:", 1.3), S("mayor", "Mine was blank *too.*", "wave"),
    CUT(*JAKE2), SFX("boom"), S("jake", "But you're the *MAYOR!*", "shock"),
    CUT(*MAY), S("mayor", "*Exactly.*", "happy"),
    # ---- comeback
    CUT(*JAKE2), EMO("jake", "wave"), S("jake", "So... can I *trade?*", "nervous"),
    CUT(*LEO2), S("leo", "*Nope!*", "joy"), SFX("laugh"),
    CUT(*END2), N("Nobody writes your future. *You do.*", end_sting=True),
] + END
