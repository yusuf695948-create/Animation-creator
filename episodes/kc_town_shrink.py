# KIDS-CLUB "In this town" #5 (no snow, park): "In this town, every mean word makes you shrink."
# Max, the tallest kid in school, mocks Leo's shoes and Emma's drawing and shrinks every time ("Still taller than YOU" —
# while shrinking below her). By lunch he's tiny and a puppy thinks he's a toy; Leo saves him. Twist: it works both ways —
# Max says sorry and something kind, and he grows back. Comeback: he compliments EVERYONE and grows too tall.
# Engine: track "size_<who>" scales a kid character; SFX "shrink" / "grow" / "bark".
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_town_shrink.mp4")
TITLE = ["EVERY MEAN WORD = YOU SHRINK", "...he was the TALLEST kid"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; BIGCAP = True; START_T = 0.0; MUSIC0 = "normal"
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.08)}
CAST = {
    "leo": leo_summer(-999, 1),
    "emma": dict(emma_summer(-999, -1), voice="af_bella", speed=1.1),
    "max": dict(max_kid(-999, -1, scale=1.3), voice="am_fenrir", speed=1.12),
    "pup": dict(kind="dog", x=-999, voice="am_fenrir", speed=1.0, facing=-1, color=(0.93, 0.74, 0.45)),
}
def SIZE(v, d=0.6): return ("track", None, None, {"name": "size_max", "to": v, "dur": d})
def SHRINK(v): return [SFX("shrink"), SIZE(v)]
def GROW(v): return [SFX("grow"), SIZE(v)]
def FACE(who, f): return ("face", who, None, {"f": f})
WIDE = (1.05, 560, 1280); MAX = (1.55, 700, 1100); LEO = (1.8, 330, 1130); EMMA = (1.8, 470, 1130); LOW = (1.5, 560, 1300); MAXLOW = (2.4, 720, 1410); LEO2 = (1.8, 760, 1130)
SCRIPT = [
    # ---- cold open: tiny Max on the path
    SIZE(0.25, 0.02), PLACE("leo", 330, "shock"), PLACE("emma", 800, "shock"), PLACE("max", 560, "scared"), CUT(*LOW), SFX("shrink"),
    N("In this town, every *mean word* makes you shrink... and Max was the *tallest* kid in school.",
      tts="In this town, every mean word makes you shrink... and Max was the tallest kid in school."),
    # ---- this morning
    SFX("rewind"), ("year", None, "THIS MORNING", {}), SIZE(1.0, 0.02), PLACE("max", 700, "smug"), PLACE("emma", 470, "happy"), PROP("emma", "paper"),
    PLACE("leo", 250, "happy"), CUT(*WIDE),
    CUT(*MAX), S("max", "Nice shoes, Leo. Did you find them in the *trash?*", "smug", tts="Nice shoes, Leo. Did you find them in the trash?"),
    *SHRINK(0.88), PAUSE(0.5),
    S("max", "And Emma, your drawing looks like a *potato.*", "smug", tts="And Emma, your drawing looks like a potato."),
    *SHRINK(0.72), PAUSE(0.5),
    CUT(*EMMA), S("emma", "Max... you're *shrinking.*", "shock", tts="Max... you're shrinking."),
    CUT(*WIDE), S("max", "Whatever. I'm still taller than *YOU.*", "smug", tts="Whatever. I'm still taller than you."),
    *SHRINK(0.5), SFX("laugh"), PAUSE(0.6),
    # ---- by lunch
    ("year", None, "LUNCH", {}), SIZE(0.25, 0.02), PROP("emma", None), CUT(*MAXLOW),
    N("By lunch, he was *this* big.", tts="By lunch, he was this big."),
    PLACE("pup", 1300, "joy"), MOVE("pup", 1300, 920, 0.8, wait=False), SFX("bark"), PAUSE(0.6),
    EMO("max", "scared"), S("max", "*HELP!* It thinks I'm a *toy!*", "scared", tts="Help! It thinks I'm a toy!"),
    CUT(*WIDE), MOVE("leo", 250, 780, 0.6), FACE("leo", 1), S("leo", "Hey! *Sit!*", "point", tts="Hey! Sit!"), EMO("pup", "sad"), PAUSE(0.4),
    FACE("leo", -1), CUT(*MAXLOW), S("max", "Why did you help me? I was *mean* to you.", "sad", tts="Why did you help me? I was mean to you."),
    CUT(*LEO2), PLACE("leo", 780), S("leo", "Because being mean doesn't make you *big.*", "happy", tts="Because being mean doesn't make you big."),
    # ---- the twist: it works both ways
    CUT(*MAXLOW), S("max", "I'm sorry, Leo. Your shoes are actually *cool.*", "shy", tts="I'm sorry, Leo. Your shoes are actually cool."),
    *GROW(0.6), SFX("magic"), PAUSE(0.5),
    N("Turns out... it works *both ways.*", tts="Turns out... it works both ways."),
    CUT(*WIDE), S("max", "And Emma? Your drawing is *amazing.*", "happy", tts="And Emma? Your drawing is amazing."), *GROW(1.0), PAUSE(0.5),
    N("Mean words make you *small.* Kind words make you *tall.*", tts="Mean words make you small. Kind words make you tall."),
    # ---- comeback
    S("max", "Leo, your hair is *AWESOME!* Emma, you're a *GENIUS!*", "joy", tts="Leo, your hair is awesome! Emma, you're a genius!"), *GROW(1.35),
    CUT(*LEO2), S("leo", "Okay... now you're just *showing off.*", "smug", tts="Okay... now you're just showing off."), SFX("laugh"),
    *END,
]
