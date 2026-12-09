# KIDS-CLUB slot format with a REAL fight (fighting-game style): Masked Man vs Thor.
# Health bars, ROUND 1 / FIGHT! / K.O. banners, impacts with POW bursts and screen shake, battle music. No gore.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
import kc_slots_thor as R3
OUT = "kc_fight_thor.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who FIGHTS for you?"]
PART = ""; END_TITLE = "WHO WINS NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.15; GAP_NARR = 0.15
VOICES = {"narr": ("am_onyx", 1.08)}
CAST = {k: v for k, v in R3.CAST.items() if k.startswith("c_")}
CAST["thor"] = dict(kind="kid", x=-999, voice="bm_george", speed=1.0, facing=1, look=dict(R3.THOR_LOOK, scale=1.18, no_blush=True))
CAST["mask"] = dict(kind="kid", x=-999, voice="am_echo", speed=1.0, facing=-1, look=dict(R3.MASK_LOOK, scale=1.22))
SLOT_ROWS = R3.SLOT_ROWS
FIGHT = dict(left="thor", right="mask", names=("THOR", "MASKED MAN"), colors=((0.55, 0.75, 1.0), (1, 0.4, 0.35)))
def SPIN(row, to, dur=3.0, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, text="POW!", big=False, dur=0.0): return ("impact", None, None, {"who": who, "text": text, "big": big, "dur": dur})
def HP(who, to): return ("hp", None, None, {"who": who, "to": to})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
SCRIPT = [
    SPIN("top", 0, 3.0, 2.0), SPIN("bot", 0, 0.01, 0.0),
    N("Hunting you tonight..."),
    SPINWAIT("top"),
    N("...the *MASKED MAN.*", tts="...the masked man."),
    SPIN("bot", 0, 3.0, 3.0),
    N("Your bodyguard..."),
    SPINWAIT("bot"),
    N("...*THOR!*", tts="...Thor!"),
    # ---- the fight
    MUSIC("battle"), SCENE("forest_night"), PLACE("thor", 300, "angry"), PLACE("mask", 1400, "normal"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.0, 560, 1300), "cut": True}),
    PROP("thor", "hammer"), ("fighthud", None, None, {"on": True}),
    M("mask", 1400, 820, 1.6, wait=False), BANNER("ROUND 1", 0.9, (1, 1, 1)), BANNER("FIGHT!", 0.8, (1, 0.3, 0.2)),
    S("thor", "Turn back, *mortal.*", "guard"),
    # masked man strikes first
    M("mask", 820, 520, 0.25), EMO("mask", "punch"), HIT("thor", "POW!", dur=0.1), EMO("thor", "hit"), HP("thor", 0.72),
    M("thor", 300, 200, 0.25, wait=False), PAUSE(0.45),
    EMO("mask", "punch"), HIT("thor", "BAM!", dur=0.1), EMO("thor", "hit"), HP("thor", 0.5), PAUSE(0.5),
    EMO("thor", "angry"), EMO("mask", "normal"),
    # Thor answers
    EMO("thor", "swing"), PAUSE(0.2), HIT("mask", "CRASH!", big=True), EMO("mask", "hit"), HP("mask", 0.45),
    M("mask", 520, 900, 0.35), EMO("thor", "angry"), PAUSE(0.4),
    EMO("mask", "ko"), PAUSE(0.7),
    N("He's... getting back *UP.*", tts="He's... getting back up."),
    EMO("mask", "normal"), PAUSE(0.3),
    M("mask", 900, 560, 0.3), EMO("mask", "punch"), HIT("thor", "WHAM!", dur=0.1), EMO("thor", "hit"), HP("thor", 0.22), PAUSE(0.6),
    EMO("thor", "angry"), M("mask", 560, 760, 0.3), EMO("mask", "normal"),
    S("thor", "ENOUGH!", "roar", tts="Enough!"),
    ("flash", None, None, {}), HIT("mask", "KRAKA-BOOM!", big=True), EMO("mask", "hit"), HP("mask", 0.0),
    M("mask", 760, 900, 0.35), EMO("mask", "ko"), EMO("thor", "angry"),
    BANNER("K.O.!", 1.2, (1, 0.25, 0.2)),
    BANNER("THOR WINS", 1.2, (0.55, 0.75, 1.0)),
    ("fighthud", None, None, {"on": False}), MUSIC("tense"),
    N("Would the Masked Man win a *rematch?* Comment below!", end_sting=True, tts="Would the Masked Man win a rematch? Comment below!"),
    ("end", None, None, {"dur": 2.2}),
]
