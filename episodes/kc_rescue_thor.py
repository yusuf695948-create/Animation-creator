# KIDS-CLUB: 60-second rescue story — a boy alone at night, the Masked Man appears, Thor lands from the sky,
# a real fight (fight HUD, impacts, thrown hammer, lightning K.O.), then the boy is safe.
# Public-domain Thor (Norse myth) + our own archetype villain. Cartoon action, no gore.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
import kc_slots_thor as R3
OUT = "kc_rescue_thor.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who SAVES you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_onyx", 1.05)}
VIGNETTE = False
CAST = {k: v for k, v in R3.CAST.items() if k.startswith("c_")}
CAST["max"] = max_kid(-300, 1, jacket=(0.3, 0.6, 0.9))
CAST["max"]["look"]["scale"] = 0.82
CAST["thor"] = dict(kind="kid", x=-999, voice="bm_george", speed=0.98, facing=1, look=dict(R3.THOR_LOOK, scale=1.2, no_blush=True))
CAST["mask"] = dict(kind="kid", x=-999, voice="am_echo", speed=1.0, facing=-1, look=dict(R3.MASK_LOOK, scale=1.24))
CAST["flyham"] = dict(kind="object", x=-999, voice="am_adam", look=dict(y=1560 - 330, scale=1.2, spin=True), front=True)
SLOT_ROWS = R3.SLOT_ROWS
FIGHT = dict(left="thor", right="mask", names=("THOR", "MASKED MAN"), colors=((0.55, 0.75, 1.0), (1, 0.4, 0.35)))
def SPIN(row, to, dur=2.4, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, text="POW!", big=False, dur=0.0): return ("impact", None, None, {"who": who, "text": text, "big": big, "dur": dur})
def HP(who, to): return ("hp", None, None, {"who": who, "to": to})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def Z(s, x, y=1300, cut=False): return ("pause", None, None, {"dur": 0.0, "zoom": (s, x, y), "cut": cut})
SCRIPT = [
    # ---- spin (who's after you / who saves you)
    SPIN("top", 0, 2.6, 2.0), SPIN("bot", 0, 4.6, 3.0),
    N("Hunting you tonight..."), SPINWAIT("top"),
    N("...the *MASKED MAN.*", tts="...the masked man."), SPINWAIT("bot"),
    N("And your hero... *THOR.*", tts="And your hero... Thor."),
    # ---- the boy walks home
    ("weather", None, None, {"mode": "rain"}), SCENE("street_night"), ("vignette", None, None, {}),
    Z(1.0, 560, 1300, cut=True), PLACE("max", -300, "normal"),
    M("max", -300, 330, 2.4, wait=False),
    N("Max was walking home *alone.* It was late. It was *raining.*"),
    SFX("snap"), EMO("max", "shock"), Z(1.5, 360, 1340),
    S("max", "Hello? Is someone *there?*", "nervous"),
    # ---- the villain appears
    Z(1.0, 560, 1300), M("mask", 1400, 860, 3.2, wait=False),
    N("Someone stepped out of the *shadows.*"),
    PAUSE(0.8), Z(1.6, 860, 1250, cut=True), PAUSE(0.9),
    Z(1.5, 330, 1340, cut=True),
    S("max", "S-stay *away* from me!", "scared"),
    Z(1.0, 560, 1300, cut=True), M("max", 330, 140, 0.9, wait=False), M("mask", 860, 620, 1.4),
    S("max", "Somebody... *HELP!*", "shock", tts="Somebody... help!"),
    # ---- the hero lands
    ("flash", None, None, {}), PLACE("thor", 400, "land"), PROP("thor", "hammer"), ("dust", None, None, {"who": "thor"}),
    M("mask", 620, 820, 0.4, wait=False), PAUSE(0.9),
    EMO("thor", "angry"), Z(1.55, 420, 1250, cut=True),
    S("thor", "Step away from the *boy.*", "angry"),
    Z(1.5, 160, 1340, cut=True), S("max", "Who... who *are* you?", "shock"),
    Z(1.55, 420, 1250, cut=True), S("thor", "Stay behind me, little one.", "guard"),
    # ---- the fight
    MUSIC("battle"), Z(1.0, 560, 1300, cut=True), ("fighthud", None, None, {"on": True}),
    BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    M("mask", 820, 580, 0.3), EMO("mask", "punch"), EMO("thor", "guard"), HIT("thor", "BLOCK!", dur=0.1), HP("thor", 0.92), PAUSE(0.35),
    EMO("thor", "swing"), PAUSE(0.2), HIT("mask", "CRASH!", big=True), EMO("mask", "hit"), HP("mask", 0.62),
    M("mask", 580, 900, 0.35), EMO("thor", "angry"), PAUSE(0.4), EMO("mask", "normal"), PAUSE(0.3),
    M("mask", 900, 580, 0.3), EMO("mask", "punch"), HIT("thor", "POW!", dur=0.1), EMO("thor", "hit"), HP("thor", 0.7),
    M("thor", 400, 340, 0.2, wait=False), PAUSE(0.35),
    EMO("mask", "punch"), HIT("thor", "BAM!", dur=0.1), EMO("thor", "hit"), HP("thor", 0.48), PAUSE(0.45),
    EMO("thor", "angry"), EMO("mask", "normal"), M("mask", 580, 920, 0.5), PAUSE(0.2),
    # the villain charges at the boy — Thor throws his hammer
    EMO("max", "scared"), M("mask", 920, 700, 0.9, wait=False),
    Z(1.5, 180, 1340, cut=True), S("max", "THOR! *HELP!*", "shock", tts="Thor! Help!"),
    Z(1.0, 560, 1300, cut=True), EMO("thor", "swing"), PROP("thor", None),
    PLACE("flyham", 420), PROP("flyham", "hammer"), M("flyham", 420, 690, 0.3),
    HIT("mask", "WHAM!", big=True), EMO("mask", "hit"), HP("mask", 0.25), PROP("flyham", None), PLACE("flyham", -999),
    M("mask", 700, 860, 0.35), PROP("thor", "hammer"), EMO("thor", "angry"), EMO("mask", "ko"), PAUSE(0.8),
    N("He... got back *UP.*", tts="He... got back up."),
    EMO("mask", "normal"), M("mask", 860, 820, 0.4), PAUSE(0.2),
    Z(1.55, 450, 1250, cut=True), S("thor", "Then feel the *THUNDER.*", "roar", tts="Then feel the thunder."),
    Z(1.0, 560, 1300, cut=True), ("flash", None, None, {}), HIT("mask", "KRAKA-BOOM!", big=True), EMO("mask", "hit"), HP("mask", 0.0),
    M("mask", 820, 880, 0.25), EMO("mask", "ko"), EMO("thor", "angry"),
    BANNER("K.O.!", 1.1, (1, 0.25, 0.2)), BANNER("THOR WINS", 1.1, (0.55, 0.75, 1.0)),
    ("fighthud", None, None, {"on": False}), MUSIC("silence"),
    # ---- safe
    EMO("max", "normal"), Z(1.35, 280, 1300),
    S("max", "You... you *saved* me!", "joy"),
    S("thor", "Every child deserves a *hero.* Now go home, little one.", "normal"),
    ("flash", None, None, {}), PLACE("thor", -999), PAUSE(0.6),
    Z(1.2, 400, 1300), EMO("max", "normal"),
    N("Who should save you *NEXT?* Comment below!", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
