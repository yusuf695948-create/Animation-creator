# KIDS-CLUB POV: "Everyone forgot my birthday... or did they?" — first person (Leo), surprise party twist.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_pov_birthday.mp4"
TITLE = ["POV: EVERYONE FORGOT YOUR BIRTHDAY", "...or did they?"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0; LOOKCAM = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_puck", 1.1)}
POV_LOOK = dict(sleeve=(0.2, 0.7, 0.45), skin=(0.62, 0.42, 0.3))
DAD = dict(kind="kid", x=-999, voice="am_adam", speed=1.05, facing=-1, color=(0.3, 0.45, 0.75),
           look=dict(skin=(0.6, 0.4, 0.28), mittens=(0.6, 0.4, 0.28), hair=(0.1, 0.07, 0.05), hair_style="short", glasses=True,
                     jacket=(0.3, 0.45, 0.75), pants=(0.25, 0.25, 0.35), scale=1.15))
def HAT(c, d): d = dict(d, look=dict(d["look"], party_hat=c)); return d
CAST = {
    "mom": mom_summer(-999, 1), "jake": jake_kid(-999, -1),
    "mom_p": HAT((0.95, 0.35, 0.5), mom_summer(-999, 1)), "dad_p": HAT((0.3, 0.6, 0.95), DAD),
    "emma_p": HAT((1, 0.75, 0.15), emma_summer(-999, 1)), "jake_p": HAT((0.4, 0.8, 0.45), jake_kid(-999, -1)),
    "bal1": dict(kind="object", x=-999, voice="am_adam", look={}), "bal2": dict(kind="object", x=-999, voice="am_adam", look={}),
    "banner": dict(kind="object", x=-999, voice="am_adam", look=dict(y=700)),
    "leo": dict(leo_summer(5000, 1), offscreen=True),       # "me"
}
def POV(m): return ("pov", None, m, {})
def DAY(d): return ("year", None, d, {})
def DARK(on=True): return ("dark", None, None, {"on": on})
def WEATHER(m): return ("weather", None, None, {"mode": m})
WIDE = (1.1, 540, 1250)
PARTY = [PLACE("emma_p", 150, "joy"), PLACE("mom_p", 370, "hold"), PROP("mom_p", "cake"), PLACE("dad_p", 710, "joy"), PLACE("jake_p", 930, "joy"),
         PLACE("bal1", 30), PROP("bal1", "balloons"), PLACE("bal2", 1050), PROP("bal2", "balloons"), PLACE("banner", 540), PROP("banner", "bday_banner")]
NOPARTY = [PLACE(k, -999) for k in ("emma_p", "mom_p", "dad_p", "jake_p", "bal1", "bal2", "banner")]
SCRIPT = [
    # ---- cold open: the surprise
    WEATHER("confetti"), POV("hands"), *PARTY, CUT(*WIDE), SFX("boom"),
    S("jake_p", "*SURPRISE!!!*", "joy", tts="Surprise!!!"),
    N("Everyone *forgot* my birthday... or did they?"),
    # ---- rewind
    SFX("rewind"), WEATHER("none"), SCENE("living_room"), DAY("THIS MORNING"), *NOPARTY,
    PLACE("mom", 540, "hold"), PROP("mom", "smartphone"), CUT(1.55, 540, 1190),
    S("leo", "Mom! Guess what day it *is?*", "normal"),
    S("mom", "Um... *Tuesday?* Sorry, sweetie, I'm *busy.*", "hold"),
    S("leo", "...Tuesday. *Right.*", "normal"),
    SCENE("classroom"), DAY("AT SCHOOL"), PLACE("mom", -999), PLACE("jake", 540, "nervous"), CUT(1.3, 540, 1225),
    S("leo", "Jake! Do you know what *today* is?", "normal"),
    S("jake", "Uh... can't talk! Gotta *GO!*", "nervous", tts="Uh... can't talk! Gotta go!"),
    MOVE("jake", 540, 1350, 0.7, wait=False), SFX("whoosh"),
    S("leo", "Even my best friend *forgot...*", "normal"),
    SCENE("living_room"), DAY("THAT EVENING"), PLACE("jake", -999), DARK(True), CUT(*WIDE),
    N("I came home. The house was *dark.*"),
    S("leo", "Hello...? Is anybody *home?*", "normal"),
    SFX("snap"), DARK(False), WEATHER("confetti"), *PARTY, SFX("boom"), SFX("applause", offset=0.3),
    S("jake_p", "*SURPRISE!!!*", "joy", tts="Surprise!!!"),
    CUT(1.6, 440, 1180), S("mom_p", "Happy birthday, *sweetie!* Make a *wish!*", "hold"),
    S("leo", "You... you *didn't* forget!", "normal"),
    CUT(1.6, 900, 1190), S("jake_p", "I almost told you at school! That's why I *ran!*", "joy"),
    CUT(1.6, 440, 1180), S("mom_p", "And yes... it really *is* Tuesday.", "hold"), SFX("laugh"),
    CUT(*WIDE),
    N("The people who love you *never* forget.", end_sting=True),
] + END
