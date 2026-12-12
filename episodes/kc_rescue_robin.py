# KIDS-CLUB rescue fight (owner's preferred format, ~55 s): both reels spin together -> WEREWOLF + ROBIN HOOD.
# A boy lost in the forest at night, the werewolf appears first, Robin Hood saves him, real fight, K.O.
# Public-domain folklore/legend only. Cartoon action, no gore (arrows just knock him back, nothing sticks).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
import kc_slots_thor as R3
OUT = "kc_rescue_robin.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who SAVES you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_onyx", 1.05)}
CAST = {k: v for k, v in R3.CAST.items() if k.startswith("c_")}
CAST["max"] = max_kid(-300, 1, jacket=(0.95, 0.55, 0.2)); CAST["max"]["look"]["scale"] = 0.82
ROBIN_LOOK = {k: v for k, v in R3.CAST["c_robin"]["look"].items()}
WOLF_LOOK = {k: v for k, v in R3.CAST["c_wolf"]["look"].items()}
CAST["robin"] = dict(kind="kid", x=-999, voice="bm_lewis", speed=1.0, facing=1, look=dict(ROBIN_LOOK, scale=1.15, pants=(0.35, 0.28, 0.2)))
CAST["wolf"] = dict(kind="kid", x=-999, voice="am_fenrir", speed=0.95, facing=-1, look=dict(WOLF_LOOK, scale=1.28))
CAST["arr"] = dict(kind="object", x=-999, voice="am_adam", look=dict(y=1560 - 330), front=True)
SLOT_ROWS = R3.SLOT_ROWS
FIGHT = dict(left="robin", right="wolf", names=("ROBIN HOOD", "WEREWOLF"), colors=((0.45, 0.85, 0.45), (1, 0.45, 0.35)))
def SPIN(row, to, dur=2.4, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, text="POW!", big=False, dur=0.0): return ("impact", None, None, {"who": who, "text": text, "big": big, "dur": dur})
def HP(who, to): return ("hp", None, None, {"who": who, "to": to})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def Z(s, x, y=1300, cut=False): return ("pause", None, None, {"dur": 0.0, "zoom": (s, x, y), "cut": cut})
def SHOOT(a, b, d=0.25): return [PLACE("arr", a), PROP("arr", "arrow"), SFX("whoosh"), M("arr", a, b, d)]
UNSHOOT = [PROP("arr", None), PLACE("arr", -999)]
SCRIPT = [
    # ---- both reels spin together
    SPIN("top", 4, 2.6, 2.0), SPIN("bot", 2, 4.6, 3.0),
    N("Hunting you tonight..."), SPINWAIT("top"),
    N("...the *WEREWOLF.*", tts="...the werewolf."), SPINWAIT("bot"),
    N("And your hero... *ROBIN HOOD.*", tts="And your hero... Robin Hood."),
    # ---- lost in the forest
    SCENE("forest_night"), ("vignette", None, None, {}), MUSIC("spooky"),
    Z(1.0, 560, 1300, cut=True), PLACE("max", -300, "nervous"), M("max", -300, 330, 2.4, wait=False),
    N("Max got lost in the *forest.* And tonight... the moon was *full.*"),
    SFX("growl"), EMO("max", "scared"), Z(1.5, 360, 1340),
    S("max", "W-what was *that?*", "scared"),
    # ---- the werewolf appears first
    Z(1.0, 560, 1300), M("wolf", 1400, 860, 2.6, wait=False),
    N("Something was *hunting* him."),
    PAUSE(0.5), Z(1.6, 860, 1220, cut=True), EMO("wolf", "roar"), SFX("growl"), PAUSE(1.0), EMO("wolf", "mean"),
    Z(1.5, 330, 1340, cut=True), S("max", "S-stay *away* from me!", "scared"),
    Z(1.0, 560, 1300, cut=True), M("max", 330, 140, 0.9, wait=False), M("wolf", 860, 600, 1.3),
    S("max", "Somebody... *HELP!*", "shock", tts="Somebody... help!"),
    # ---- the hero arrives
    *SHOOT(-150, 520), SFX("thud"), *UNSHOOT, EMO("wolf", "shock"), M("wolf", 600, 820, 0.4, wait=False),
    PLACE("robin", -250, "angry"), PROP("robin", "bow"), M("robin", -250, 380, 0.7),
    Z(1.55, 400, 1250, cut=True), S("robin", "Leave the boy *alone,* beast.", "angry"),
    Z(1.5, 160, 1340, cut=True), S("max", "Who... who *are* you?", "shock"),
    Z(1.55, 400, 1250, cut=True), S("robin", "Robin Hood. Stay behind me, lad.", "guard"),
    # ---- the fight
    MUSIC("battle"), Z(1.0, 560, 1300, cut=True), EMO("wolf", "angry"), ("fighthud", None, None, {"on": True}),
    BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    M("wolf", 820, 580, 0.3), EMO("wolf", "punch"), EMO("robin", "guard"), HIT("robin", "BLOCK!", dur=0.1), HP("robin", 0.92), PAUSE(0.35),
    EMO("robin", "kick"), PAUSE(0.15), HIT("wolf", "WHAM!", big=True), EMO("wolf", "hit"), HP("wolf", 0.65),
    M("wolf", 580, 880, 0.35), EMO("robin", "angry"), PAUSE(0.3),
    EMO("wolf", "roar"), SFX("growl"), PAUSE(0.6), EMO("wolf", "angry"),
    M("wolf", 880, 580, 0.3), EMO("wolf", "punch"), HIT("robin", "SWIPE!", dur=0.1), EMO("robin", "hit"), HP("robin", 0.68),
    M("robin", 380, 320, 0.2, wait=False), PAUSE(0.35),
    EMO("wolf", "punch"), HIT("robin", "BAM!", dur=0.1), EMO("robin", "hit"), HP("robin", 0.45), PAUSE(0.45),
    EMO("robin", "angry"), EMO("wolf", "angry"), M("wolf", 580, 920, 0.5), PAUSE(0.2),
    # the werewolf charges again — Robin draws his bow
    EMO("max", "scared"), M("wolf", 920, 720, 0.9, wait=False),
    Z(1.5, 180, 1340, cut=True), S("max", "ROBIN! *Look out!*", "shock", tts="Robin! Look out!"),
    Z(1.0, 560, 1300, cut=True), EMO("robin", "hold"), PAUSE(0.2),
    *SHOOT(400, 690, 0.22), HIT("wolf", "THWACK!", big=True), *UNSHOOT, EMO("wolf", "hit"), HP("wolf", 0.25),
    M("wolf", 720, 860, 0.35), EMO("robin", "angry"), EMO("wolf", "ko"), PAUSE(0.8),
    N("He... got back *UP.*", tts="He... got back up."),
    EMO("wolf", "roar"), SFX("growl"), PAUSE(0.5), EMO("wolf", "angry"), M("wolf", 860, 820, 0.3),
    Z(1.55, 380, 1250, cut=True), S("robin", "For *SHERWOOD!*", "roar", tts="For Sherwood!"),
    Z(1.0, 560, 1300, cut=True), EMO("robin", "hold"), *SHOOT(400, 790, 0.2), HIT("wolf", "THWACK!"), *UNSHOOT, EMO("wolf", "hit"), HP("wolf", 0.1),
    M("robin", 320, 640, 0.3), EMO("robin", "kick"), HIT("wolf", "KA-POW!", big=True), HP("wolf", 0.0),
    M("wolf", 820, 900, 0.25), EMO("wolf", "ko"), EMO("robin", "angry"),
    BANNER("K.O.!", 1.1, (1, 0.25, 0.2)), BANNER("ROBIN HOOD WINS", 1.1, (0.45, 0.85, 0.45)),
    ("fighthud", None, None, {"on": False}), MUSIC("silence"),
    # ---- safe
    EMO("max", "normal"), EMO("robin", "normal"), Z(1.3, 400, 1300),
    S("max", "You... you *saved* me!", "joy"),
    S("robin", "The forest protects the *brave.* Now, home you go, lad.", "happy"),
    M("robin", 640, 1400, 1.2, wait=False), PAUSE(0.4),
    N("Who should save you *NEXT?* Comment below!", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
