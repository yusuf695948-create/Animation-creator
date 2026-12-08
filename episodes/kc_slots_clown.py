# KIDS-CLUB slot format, round 2: recognizable horror/action ARCHETYPES (our own designs, no film characters).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
from kc_slots_vampire import CARD, GRAN_LOOK, SK
OUT = "kc_slots_clown.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who's your BODYGUARD?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.18; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
WHITE = (0.97, 0.96, 0.94)
CLOWN_LOOK = dict(skin=WHITE, mittens=(1, 1, 1), hair=(0.95, 0.35, 0.15), hair_style="bald", clown=(0.35, 0.55, 0.95),
                  ruff=(0.97, 0.97, 0.97), jacket=(0.9, 0.85, 0.3), pants=(0.85, 0.25, 0.3), shoes=(0.9, 0.2, 0.2), no_blush=True)
KID_LOOK = dict(skin=SK, mittens=SK, hair=(0.95, 0.78, 0.35), hair_style="short", jacket=(0.85, 0.2, 0.22),
                collar=(0.95, 0.95, 0.9), pants=(0.25, 0.3, 0.5), shoes=(0.95, 0.95, 0.95))
CAST = {
    # hunters (archetypes)
    "c_clown": CARD("mean", **CLOWN_LOOK),
    "c_mask": CARD("normal", skin=(0.95, 0.94, 0.9), hair=(0.3, 0.2, 0.12), hair_style="short", hollow_eyes=True,
                   jacket=(0.2, 0.25, 0.4), collar=(0.25, 0.3, 0.45), no_blush=True),
    "c_ghost": CARD("normal", skin=(0.82, 0.86, 0.9), ghost_hair=(0.05, 0.05, 0.07), jacket=(0.95, 0.95, 0.97), no_blush=True, hair_style="none"),
    "c_doll": CARD("normal", skin=(0.98, 0.9, 0.86), hair=(0.85, 0.35, 0.2), hair_style="pigtails", bow=(0.2, 0.2, 0.25),
                   doll=True, jacket=(0.55, 0.3, 0.55), collar=(1, 1, 1), no_blush=True),
    "c_wolf": CARD("mean", skin=(0.62, 0.52, 0.45), mittens=(0.5, 0.42, 0.36), hair=(0.4, 0.33, 0.28), wolf=(0.45, 0.38, 0.32), jacket=(0.35, 0.45, 0.6), no_blush=True),
    # bodyguards
    "c_hero": CARD("determined", hair=(0.1, 0.08, 0.08), domino=(0.1, 0.1, 0.12), back_cape=(0.15, 0.15, 0.22), emblem=(0.95, 0.8, 0.2),
                   jacket=(0.3, 0.32, 0.38), collar=(0.95, 0.8, 0.2)),
    "c_cyborg": CARD("normal", hair=(0.15, 0.1, 0.08), cyborg=True, jacket=(0.12, 0.12, 0.14), collar=(0.2, 0.2, 0.22), no_blush=True),
    "c_kid": CARD("happy", **KID_LOOK),
    "c_ninja": CARD("determined", ninja=(0.12, 0.12, 0.16), band=(0.85, 0.15, 0.2), jacket=(0.12, 0.12, 0.16)),
    "c_gran": CARD("happy", **GRAN_LOOK),
    # battle
    "clown": dict(kind="kid", x=-999, voice="am_fenrir", speed=1.0, facing=-1, look=dict(CLOWN_LOOK, scale=1.12)),
    "kid": dict(kind="kid", x=-999, voice="am_puck", speed=1.1, facing=1, look=dict(KID_LOOK)),
    "peel": dict(kind="object", x=-999, voice="am_adam", look={}, front=True),
    "splash": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1560 - 430 * 1.12), front=True),
}
SLOT_ROWS = [
    dict(name="top", label="AFTER YOU", color=(0.35, 0.95, 0.45), y=700,
         cards=["c_mask", "c_ghost", "c_clown", "c_doll", "c_wolf"], names=["MASKED MAN", "GHOST GIRL", "CREEPY CLOWN", "EVIL DOLL", "WEREWOLF"]),
    dict(name="bot", label="BODYGUARD", color=(0.7, 0.5, 1.0), y=1265,
         cards=["c_hero", "c_cyborg", "c_kid", "c_ninja", "c_gran"], names=["NIGHT HERO", "CYBORG", "PRANK KID", "NINJA", "GRANDMA"]),
]
def SPIN(row, to, dur=3.2, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
SCRIPT = [
    SPIN("top", 2, 3.3, 0.0), SPIN("bot", 2, 0.01, 0.0),
    N("This one is *AFTER* you..."),
    SPINWAIT("top"),
    N("...the *CREEPY CLOWN!*", tts="...the creepy clown!"),
    SPIN("bot", 2, 3.3, 4.0),
    N("And THIS one is your *BODYGUARD...*", tts="And this one is your bodyguard..."),
    SPINWAIT("bot"),
    N("...the *PRANK KID!*", tts="...the prank kid!"),
    PAUSE(0.3),
    # ---- the battle
    MUSIC("comedy"), SCENE("park"), PLACE("kid", 280, "happy"), PLACE("clown", 1350, "mean"), PLACE("peel", 640), PROP("peel", "banana_peel"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.2, 560, 1300), "cut": True}),
    MOVE("clown", 1350, 860, 1.0),
    S("clown", "Hey kid... wanna see a *magic trick?*", "mean"),
    S("kid", "Sure! Come a little *closer!*", "happy"),
    MOVE("clown", 860, 660, 0.7), SFX("thud"), EMO("clown", "shock", 0.6),
    S("clown", "WHOA! A *banana peel?!*", "shock", tts="Whoa! A banana peel?!"),
    PROP("kid", "water_balloon"), EMO("kid", "throw"),
    S("kid", "Now *MY* magic trick!", "throw"),
    PROP("kid", None), SFX("splat"), PLACE("splash", 660), PROP("splash", "water_splash"), EMO("clown", "sad"), PAUSE(0.6),
    PROP("splash", None),
    S("clown", "My makeup! I'm *leaving!*", "sad"),
    MOVE("clown", 660, 1450, 0.9),
    S("kid", "Who's *next?*", "happy"), SFX("laugh"),
    N("Who should we spin *NEXT?* Comment below!", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
