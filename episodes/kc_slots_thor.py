# KIDS-CLUB slot format, round 3: legendary heroes & villains as bodyguards.
# Bodyguards are public-domain figures (Norse/Greek myth, English legend, a real pirate) drawn in our own style,
# plus our own superheroes. No Marvel/DC characters (no Batman, Superman, Spider-Man, Joker, etc.).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
from kc_slots_vampire import CARD, SK
import kc_slots_clown as R2
OUT = "kc_slots_thor.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and which LEGEND protects you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.18; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
THOR_LOOK = dict(skin=SK, mittens=SK, hair=(0.85, 0.35, 0.15), hair_style="long", beard=(0.85, 0.35, 0.15), helmet_wings=(0.68, 0.7, 0.75),
                 back_cape=(0.8, 0.15, 0.15), jacket=(0.35, 0.4, 0.5), collar=(0.68, 0.7, 0.75), pants=(0.3, 0.25, 0.2), shoes=(0.45, 0.3, 0.18))
MASK_LOOK = dict(R2.CAST["c_mask"]["look"], pants=(0.2, 0.25, 0.4))
CAST = {
    # hunters: same archetypes as round 2
    "c_mask": R2.CAST["c_mask"], "c_ghost": R2.CAST["c_ghost"], "c_clown": R2.CAST["c_clown"], "c_doll": R2.CAST["c_doll"], "c_wolf": R2.CAST["c_wolf"],
    # bodyguards: legends + our own superheroes
    "c_thor": CARD("determined", **THOR_LOOK),
    "c_herc": CARD("determined", skin=(0.85, 0.65, 0.48), mittens=(0.85, 0.65, 0.48), hair=(0.2, 0.12, 0.08), hair_style="short",
                   beard=(0.2, 0.12, 0.08), laurel=(0.35, 0.65, 0.3), jacket=(0.97, 0.95, 0.88), collar=(0.95, 0.8, 0.3), back_cape=(0.55, 0.2, 0.55)),
    "c_robin": CARD("happy", hair=(0.55, 0.35, 0.15), hair_style="short", feather_cap=(0.25, 0.55, 0.25), jacket=(0.3, 0.6, 0.3), collar=(0.6, 0.45, 0.25)),
    "c_beard": CARD("mean", skin=(0.9, 0.7, 0.55), mittens=(0.9, 0.7, 0.55), hair=(0.08, 0.06, 0.05), hair_style="long", beard=(0.08, 0.06, 0.05),
                    tricorn=(0.12, 0.1, 0.1), jacket=(0.55, 0.12, 0.15), collar=(0.95, 0.9, 0.8), no_blush=True),
    "c_mighty": CARD("determined", hair=(0.12, 0.08, 0.06), domino=(0.1, 0.35, 0.2), back_cape=(0.95, 0.5, 0.15), emblem=(0.95, 0.5, 0.15),
                     emblem_kind="letter", emblem_text="M", emblem_bg=(0.12, 0.45, 0.28), jacket=(0.15, 0.55, 0.32), collar=(0.95, 0.5, 0.15)),
    "c_light": CARD("happy", hair=(0.15, 0.1, 0.08), hair_style="pigtails", bow=(0.2, 0.5, 0.95), domino=(0.15, 0.25, 0.6),
                    emblem=(1, 0.85, 0.15), emblem_kind="bolt", emblem_bg=(0.15, 0.25, 0.6), jacket=(0.2, 0.4, 0.85), collar=(1, 0.85, 0.15)),
    # battle
    "thor": dict(kind="kid", x=-999, voice="bm_george", speed=0.98, facing=1, look=dict(THOR_LOOK, scale=1.15)),
    "mask": dict(kind="kid", x=-999, voice="am_echo", speed=1.1, facing=-1, look=dict(MASK_LOOK, scale=1.02)),
    "max": max_kid(-999, 1),
}
SLOT_ROWS = [
    dict(name="top", label="AFTER YOU", color=(0.35, 0.95, 0.45), y=700,
         cards=["c_mask", "c_ghost", "c_clown", "c_doll", "c_wolf"], names=["MASKED MAN", "GHOST GIRL", "CREEPY CLOWN", "EVIL DOLL", "WEREWOLF"]),
    dict(name="bot", label="BODYGUARD", color=(0.7, 0.5, 1.0), y=1265,
         cards=["c_thor", "c_herc", "c_robin", "c_beard", "c_mighty", "c_light"],
         names=["THOR", "HERCULES", "ROBIN HOOD", "BLACKBEARD", "CAPTAIN MIGHTY", "LIGHTNING GIRL"]),
]
def SPIN(row, to, dur=3.2, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
SCRIPT = [
    SPIN("top", 0, 3.3, 2.0), SPIN("bot", 0, 0.01, 0.0),
    N("This one is *AFTER* you..."),
    SPINWAIT("top"),
    N("...the *MASKED MAN!*", tts="...the masked man!"),
    SPIN("bot", 0, 3.3, 3.0),
    N("And THIS legend is your *BODYGUARD...*", tts="And this legend is your bodyguard..."),
    SPINWAIT("bot"),
    N("...*THOR,* the god of *THUNDER!*", tts="...Thor, the god of thunder!"),
    PAUSE(0.3),
    # ---- the battle
    MUSIC("spooky"), SCENE("forest_night"), PLACE("max", 150, "nervous"), PLACE("thor", 410, "determined"), PLACE("mask", 1400, "normal"),
    PROP("thor", "hammer"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.05, 560, 1300), "cut": True}),
    MOVE("mask", 1400, 880, 2.0),
    S("thor", "Stay behind me, little one!", "determined"),
    S("thor", "By the power of *THUNDER!*", "joy", tts="By the power of thunder!"),
    ("flash", None, None, {}), EMO("mask", "shock", 0.8),
    S("mask", "...Trick or *treat?*", "nervous", tts="...Trick or treat?"),
    MUSIC("comedy"), EMO("thor", "shock"),
    S("max", "That's just Tommy from *next door!*", "joy"),
    PROP("thor", "candy"), EMO("thor", "hold"),
    S("thor", "...Happy Halloween, tiny *warrior.*", "hold"), SFX("laugh"),
    N("Who should we spin *NEXT?* Comment below!", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
