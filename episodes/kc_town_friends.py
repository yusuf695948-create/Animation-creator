# KIDS-CLUB "In this town..." #2 (new rule, Dec 2026): a number over your head shows how many friends you have.
# New kid Leo has 0; popular Jake has 312 and laughs. Leo helps little Max (1). Jake's phone falls into the fountain —
# nobody of his 312 helps, Emma only films it; Leo climbs in and gets it. Twist: Jake's number drops to 1 —
# it only counts friends who SHOW UP. Moral + comeback. Our cartoon style, no snow, heart counters via ("badge", who, n, {}).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_town_friends.mp4")
TITLE = ["IN THIS TOWN, A NUMBER SHOWS", "how many FRIENDS you have"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; BIGCAP = True; START_T = 0.0; MUSIC0 = "normal"
GAP_SAY = 0.12; GAP_NARR = 0.15
VOICES = {"narr": ("am_michael", 1.08)}
CAST = {
    "leo": leo_summer(560, -1),
    "emma": dict(emma_summer(110, 1), voice="af_bella", speed=1.1),
    "jake": dict(jake_kid(330, 1), voice="am_fenrir", speed=1.12),
    "max": dict(max_kid(-999, -1), voice="af_heart", speed=1.15),
    "fountain": dict(kind="object", x=1010, voice="am_adam", look=dict(scale=0.8)),
}
def B(who, n): return ("badge", who, n, {})
WIDE = (1.0, 560, 1250); LEO = (1.8, 560, 1150); JAKE = (1.8, 330, 1150); EMMA = (1.8, 110, 1150)
GIVE = (1.5, 750, 1170); FOUNT = (1.3, 900, 1220); JAKEF = (1.8, 790, 1150); LEOF = (1.8, 980, 1150); PAIR = (1.5, 880, 1170)
SCRIPT = [
    # ---- the rule over a wide shot (hook in the first second)
    PROP("fountain", "fountain"), B("jake", "312"), B("emma", "58"), B("leo", "0"), EMO("jake", "joy"), EMO("leo", "sad"), CUT(*WIDE), SFX("magic"),
    N("In this town, the number over your head shows how many *friends* you have.",
      tts="In this town, the number over your head shows how many friends you have."),
    CUT(*JAKE), S("jake", "*Three hundred twelve.* I'm kind of a big deal.", "joy", tts="Three hundred twelve. I'm kind of a big deal."),
    CUT(*LEO), N("Leo was new in town. His number was *zero.*", tts="Leo was new in town. His number was zero."),
    CUT(*JAKE), S("jake", "Zero? My *goldfish* has more friends!", "point"), SFX("laugh"),
    CUT(*EMMA), EMO("emma", "laugh"), PAUSE(0.6),
    # ---- Leo helps little Max
    PLACE("max", 1250, "sad"), MOVE("max", 1250, 840, 0.8, wait=False), CUT(*WIDE), SFX("crash"), EMO("max", "sad"),
    S("max", "My *ice cream...*", "sad", tts="My ice cream..."),
    CUT(*LEO), S("leo", "Here. Take *mine.*", "happy"), ("face", "leo", None, {"f": 1}), PROP("leo", "icecream"), MOVE("leo", 560, 690, 0.5),
    PROP("leo", None), PROP("max", "icecream"), EMO("max", "joy"), SFX("magic"), B("leo", "1"), B("max", "1"),
    CUT(*GIVE), S("max", "*Thanks!*", "joy"), MOVE("max", 840, 1350, 0.8, wait=False),
    CUT(*JAKE), S("jake", "*One?* Wow. Big *party.*", "point", tts="One? Wow. Big party."),
    # ---- the test: Jake's phone in the fountain
    MOVE("jake", 330, 790, 0.7), CUT(*FOUNT), EMO("jake", "shock"), SFX("whoosh"), PAUSE(0.2), SFX("splash"),
    S("jake", "My *phone!* It fell in the *fountain!*", "shock", tts="My phone! It fell in the fountain!"),
    CUT(*EMMA), PROP("emma", "smartphone"), EMO("emma", "hold"), S("emma", "Ew, gross water. But I'll *post* about it!", "hold"),
    CUT(*JAKEF), S("jake", "Anyone? I have *three hundred* friends!", "sad", tts="Anyone? I have three hundred friends!"),
    CUT(*LEO), S("leo", "I've *got* it.", "determined"), CUT(*FOUNT), MOVE("leo", 690, 1000, 0.6), SFX("splash"), PAUSE(0.4), PROP("leo", "smartphone"), EMO("leo", "hold"),
    MOVE("leo", 1000, 960, 0.3), ("face", "leo", None, {"f": -1}), CUT(*LEOF), S("leo", "Here. Still *works.*", "hold"),
    # ---- the twist
    CUT(*JAKEF), N("Then Jake's number *changed.*", tts="Then Jake's number changed."), SFX("buzz"), B("jake", "1"), SFX("boom"), EMO("jake", "shock"), PAUSE(0.7),
    CUT(*PAIR), N("It doesn't count your *followers.* It counts who *shows up.*", tts="It doesn't count your followers. It counts who shows up."),
    B("leo", "2"), SFX("magic"), EMO("leo", "happy"),
    CUT(*JAKEF), S("jake", "So... we're *friends* now?", "shy", tts="So... we're friends now?"),
    CUT(*LEOF), S("leo", "Only if you stop *counting.*", "joy", tts="Only if you stop counting."),
    CUT(1.1, 700, 1250), N("*Follow* for a new story every day!", tts="Follow for a new story every day!", end_sting=True),
    ("end", None, None, {"dur": 2.0}),
]
