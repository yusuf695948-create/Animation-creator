# KIDS-CLUB: slot-machine format "Who's after you — and who's your bodyguard?"
# Uses folklore monsters (public domain) and our own characters only — no film/TV characters.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_slots_vampire.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who's your BODYGUARD?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.18; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
SK = (1.0, 0.84, 0.72); PALE = (0.9, 0.9, 0.95)
def CARD(emo="normal", **look):
    lk = dict(skin=SK, mittens=SK, pants=(0.25, 0.25, 0.3), hair=(0.15, 0.1, 0.08), hair_style="short", jacket=(0.3, 0.3, 0.4))
    lk.update(look)
    return dict(kind="kid", x=0, voice="am_adam", facing=1, emo=emo, card=True, look=lk)
VAMP_LOOK = dict(skin=PALE, mittens=(1, 1, 1), hair=(0.06, 0.05, 0.08), hair_style="short", jacket=(0.1, 0.1, 0.14),
                 collar=(0.95, 0.95, 0.95), cape=(0.08, 0.06, 0.1), fangs=True, no_blush=True, pants=(0.1, 0.1, 0.14))
GRAN_LOOK = dict(skin=SK, mittens=SK, hair=(0.85, 0.85, 0.88), hair_style="bun", glasses=True, jacket=(0.6, 0.4, 0.62),
                 pants=(0.35, 0.3, 0.4), shoes=(0.4, 0.25, 0.2))
CAST = {
    # top reel: hunters (folklore monsters)
    "c_vamp": CARD("mean", **VAMP_LOOK),
    "c_wolf": CARD("mean", skin=(0.62, 0.52, 0.45), mittens=(0.5, 0.42, 0.36), hair=(0.4, 0.33, 0.28), wolf=(0.45, 0.38, 0.32), jacket=(0.35, 0.45, 0.6), no_blush=True),
    "c_mummy": CARD("mean", skin=(0.93, 0.89, 0.78), hair=None, hair_style="none", mummy=True, jacket=(0.88, 0.84, 0.72), no_blush=True),
    "c_zombie": CARD("sad", skin=(0.55, 0.75, 0.5), mittens=(0.55, 0.75, 0.5), hair=(0.25, 0.2, 0.15), stitches=True, jacket=(0.4, 0.35, 0.5), no_blush=True),
    "c_medusa": CARD("mean", skin=(0.6, 0.8, 0.6), mittens=(0.6, 0.8, 0.6), hair=None, hair_style="none", snakes=(0.3, 0.65, 0.3), jacket=(0.85, 0.75, 0.3), no_blush=True),
    # bottom reel: bodyguards (our characters)
    "c_ninja": CARD("determined", ninja=(0.12, 0.12, 0.16), band=(0.85, 0.15, 0.2), jacket=(0.12, 0.12, 0.16)),
    "c_leo": dict(leo_summer(0, 1), card=True, emo="happy"),
    "c_gran": CARD("happy", **GRAN_LOOK),
    "c_max": dict(max_kid(0, 1), card=True, emo="happy"),
    "c_joe": dict(joe(0, 1), card=True, emo="happy"),
    # battle
    "vamp": dict(kind="kid", x=-999, voice="bm_daniel", speed=1.0, facing=-1, look=dict(VAMP_LOOK, scale=1.1)),
    "gran": dict(kind="kid", x=-999, voice="bf_isabella", speed=1.0, facing=1, look=dict(GRAN_LOOK, scale=1.05)),
}
CAST["c_joe"]["look"] = dict(CAST["c_joe"]["look"], mittens=CAST["c_joe"]["look"]["skin"], jacket=(0.45, 0.6, 0.5))
SLOT_ROWS = [
    dict(name="top", label="AFTER YOU", color=(0.35, 0.95, 0.45), y=700,
         cards=["c_vamp", "c_wolf", "c_mummy", "c_zombie", "c_medusa"], names=["VAMPIRE", "WEREWOLF", "MUMMY", "ZOMBIE", "MEDUSA"]),
    dict(name="bot", label="BODYGUARD", color=(0.7, 0.5, 1.0), y=1265,
         cards=["c_ninja", "c_leo", "c_gran", "c_max", "c_joe"], names=["NINJA", "LEO", "GRANDMA", "MAX", "GRANDPA JOE"]),
]
def SPIN(row, to, dur=3.2, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
SCRIPT = [
    SPIN("top", 0, 3.3, 2.0), SPIN("bot", 2, 0.01, 0.0),
    N("This one is *AFTER* you..."),
    SPINWAIT("top"),
    N("...the *VAMPIRE!*", tts="...the vampire!"),
    SPIN("bot", 2, 3.3, 4.0),
    N("And THIS one is your *BODYGUARD...*", tts="And this one is your bodyguard..."),
    SPINWAIT("bot"),
    N("...*GRANDMA?!*", tts="...Grandma?!"),
    PAUSE(0.3),
    # ---- the battle
    MUSIC("comedy"), SCENE("forest_night"), PLACE("gran", 320, "normal"), PLACE("vamp", 790, "mean"),
    ("pause", None, None, {"dur": 0.0, "zoom": (1.2, 560, 1300), "cut": True}),
    S("vamp", "Bleh! Give me all your *candy!*", "mean", tts="Bleh! Give me all your candy!"),
    S("gran", "Young man! Where are your *manners?*", "hands_hips"),
    S("vamp", "Silence! I am *VERY* scary!", "mean", tts="Silence! I am very scary!"),
    PROP("gran", "garlic_bread"),
    S("gran", "You look hungry, dear. I made *garlic bread!*", "hold"),
    SFX("boom"),
    S("vamp", "GARLIC?! *NOOOOO!*", "shock", tts="Garlic?! Noooooo!"),
    MOVE("vamp", 790, 1450, 0.9),
    S("gran", "...More for *me.*", "happy"), SFX("laugh"),
    N("Who should we spin *NEXT?* Comment below!", end_sting=True),
    ("end", None, None, {"dur": 2.2}),
]
