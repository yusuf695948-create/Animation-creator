# KIDS-CLUB POV: "You found a lost puppy in the rain" — first person (Emma), the owner is a lonely old man.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_pov_puppy.mp4"
TITLE = ["POV: YOU FOUND A LOST PUPPY IN THE RAIN", "...and its owner was crying"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; BIGCAP = True; START_T = 0.0; LOOKCAM = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("af_sky", 1.1)}
POV_LOOK = dict(sleeve=(1.0, 0.55, 0.72), skin=(1.0, 0.85, 0.72)); POV_PET = "pup"
JOE = joe(-999, -1); JOE["look"].update(mittens=(1.0, 0.82, 0.7), jacket=(0.55, 0.45, 0.35))
CAST = {"joe": JOE, "pup": dict(kind="dog", x=-999, voice="am_adam", facing=-1), "emma": dict(emma_summer(5000, 1), offscreen=True)}
def POV(m): return ("pov", None, m, {})
def DAY(d): return ("year", None, d, {})
def WEATHER(m): return ("weather", None, None, {"mode": m})
SCRIPT = [
    # ---- cold open: Buddy is home
    POV("hands"), PLACE("joe", 470, "joy"), PLACE("pup", 720, "joy"), CUT(1.3, 580, 1280),
    N("I found a lost puppy in the *rain...*"),
    CUT(1.75, 480, 1130), SFX("boom"), S("joe", "*BUDDY!* You're *home!*", "joy", tts="Buddy! You're home!"),
    # ---- rewind
    SFX("rewind"), SCENE("park_rain"), WEATHER("rain"), DAY("1 HOUR EARLIER"),
    PLACE("joe", -999), PLACE("pup", 560, "sad"), CUT(1.3, 560, 1330),
    N("It was pouring. Then I heard a tiny *cry.*"),
    POV("reach"), CUT(1.6, 560, 1400), S("emma", "Hey, little guy... are you *lost?*", "normal"),
    POV("puppy"), PLACE("pup", -999), EMO("pup", "sad"), CUT(1.3, 560, 1330),
    S("emma", "You're *shivering.* It's okay. I've got you.", "normal"),
    N("His tag said one word: *BUDDY.*"),
    POV("poster"), S("emma", "A *reward?* I don't care about that. Let's find your *home,* Buddy.", "normal"),
    # ---- the owner
    SCENE("park"), WEATHER("none"), DAY("10 MINUTES LATER"), POV("puppy"), EMO("pup", "normal"),
    PLACE("joe", 560, "sad"), PROP("joe", "lost_poster"), CUT(1.3, 560, 1250),
    S("joe", "Buddy...? Has anyone seen my *Buddy?*", "sad"),
    S("emma", "Sir! Is this *your* dog?", "normal"),
    POV("hands"), PROP("joe", None), PLACE("pup", 440, "joy"), MOVE("pup", 440, 700, 0.6, wait=False), EMO("joe", "joy"), SFX("magic"),
    CUT(1.75, 560, 1130), S("joe", "*BUDDY!* You came *home!*", "joy", tts="Buddy! You came home!"),
    PROP("joe", "money"), EMO("joe", "hold"), S("joe", "Thank you, young lady. Here's your *reward.*", "hold"),
    CUT(1.3, 600, 1250), S("emma", "No, thank you. I just wanted Buddy to be *home.*", "normal"),
    CUT(1.75, 560, 1130), PROP("joe", None), S("joe", "Buddy was my late wife's puppy... He's all I *have.*", "hold_sad"),
    # ---- comeback
    POV("puppy"), PLACE("pup", -999), EMO("pup", "joy"), CUT(1.3, 560, 1250), SFX("laugh"),
    S("emma", "Okay, okay! Buddy, not the *FACE!*", "normal", tts="Okay, okay! Buddy, not the face!"),
    EMO("joe", "joy"),
    N("A small act of kindness can mean the *whole world* to someone.", end_sting=True),
] + END
