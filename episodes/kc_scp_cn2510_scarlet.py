# KIDS-CLUB SCP fight Short (owner, Dec 2026: "ABSS vs the Scarlet King"; ABSS = SCP-CN-2510).
# SCP-CN-2510 "Metanormalcy" is NOT a creature: it is the event in which every anomaly becomes normal (stars, gods, SCP-173
# flaking apart...). We embody it as a calm faceless grey figure of erasing static (kind="meta"); the Scarlet King
# (SCP-001, Tufto's Proposal: "a red creature of immense size, wearing a golden crown") is kind="scarlet", scene "redrealm".
# Story: cold open on a grey world and a crumbling crown -> "3 MINUTES EARLIER" -> the King breaks into our world ->
# 2510 begins -> every blow fades to grey -> "a god is just another anomaly" -> the King turns normal and crumbles. No gore.
# Looks (owner sent fan-art references, Dec 2026): OUR OWN designs in that spirit — ABSS half dark / half gold with a yin-yang
# core, horns and rings; the King in red armour with a tall crown and many watching eyes. Never copy the reference art.
# Credits for the YouTube description (both CC BY-SA 3.0):
#   SCP-CN-2510 "Metanormalcy" by zhugan and Dr-wengwan — https://scp-wiki.wikidot.com/scp-cn-2510
#   SCP-001 "Tufto's Proposal — The Scarlet King" by Tufto — https://scp-wiki.wikidot.com/tuftos-proposal
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_cn2510_scarlet.mp4")
TITLE = ["THE SCARLET KING vs ABSS", "SCP-CN-2510: can a god survive?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "redrealm"; ZOOM0 = (1.0, 560, 1200); START_T = 0.0; MUSIC0 = "spooky"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True; YEAR_HOLD = 2.5
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.0)}
CAST = {
    "king": dict(kind="scarlet", x=-999, voice="am_fenrir", facing=1, z=0, look=dict(scale=1.45)),
    "meta": dict(kind="meta", x=-999, voice="am_adam", facing=-1, z=1, look=dict(scale=1.05)),
}
def TR(name, to, dur, wait=False, delay=0.0): return ("track", None, None, {"name": name, "to": to, "dur": dur, "wait": wait, "delay": delay})
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
PEAK = {"punch": 0.19, "swing": 0.23}
def ATK(emo, after=0.35, grey=None):
    out = [EMO("king", emo), PAUSE(PEAK[emo]), HIT("meta", "spark"), SFX("glitch")]
    if grey is not None: out.append(TR("grey", grey, 0.5))
    return out + [PAUSE(after)]
FLASH = ("flash", None, None, {})
def FACE(who, f): return ("face", who, None, {"f": f})
WIDE = (1.0, 560, 1200); KING = (1.3, 380, 1000); META = (1.5, 800, 1050); TWO = (1.15, 560, 1250); CROWN = (1.45, 400, 820)
SCRIPT = [
    # ---- cold open: a grey world, the crown crumbling
    CUT(*KING), PLACE("king", 300, "ko"), PLACE("meta", 860), TR("grey", 1.0, 0.01), TR("fade_king", 0.5, 0.01), SFX("glitch"),
    N("The Scarlet King finally entered our world... and lost to *NOTHING.*", tts="The Scarlet King finally entered our world... and lost to nothing."),
    SFX("rewind"), ("year", None, "3 MINUTES EARLIER", {}),
    # ---- the red god
    TR("grey", 0.0, 0.01), TR("fade_king", 0.0, 0.01), PLACE("meta", -999), PLACE("king", 280), EMO("king", "emerge"), MUSIC("tense"), CUT(*WIDE), SFX("growl"), PAUSE(1.2),
    CUT(*CROWN), EMO("king", "roar"), SFX("roar"),
    N("SCP-001. The *Scarlet King.* A red god with a golden crown.", tts="S C P zero zero one. The Scarlet King. A red god with a golden crown."),
    CUT(*WIDE), EMO("king", "mean"),
    N("For thousands of years he tried to break into our world. Tonight... he *did.*", tts="For thousands of years he tried to break into our world. Tonight... he did."),
    FLASH, SFX("boom"), EMO("king", "roar"), SFX("roar"), PAUSE(0.6),
    # ---- 2510 begins
    MUSIC("spooky"), TR("appear_meta", 0.0, 0.01), PLACE("meta", 900), TR("appear_meta", 1.0, 1.2), SFX("glitch"), TR("grey", 0.25, 1.5),
    CUT(*META), N("But something was already here. *ABSS.* SCP-CN-2510.", tts="But something was already here. A B S S. S C P, C N, twenty five ten."),
    N("Metanormalcy. The moment every anomaly... becomes *normal.*", tts="Metanormalcy. The moment every anomaly... becomes normal."),
    # ---- the fight
    MUSIC("battle"), CUT(*TWO), FACE("king", 1), EMO("king", "roar"), SFX("roar"), PAUSE(0.5),
    DASH("king", 280, 380, 0.22), *ATK("punch", grey=0.35),
    *ATK("swing", grey=0.45, after=0.3),
    N("Every blow... just *faded.*", tts="Every blow... just faded."),
    CUT(*CROWN), TR("fade_king", 0.25, 1.0), EMO("king", "hit"), SFX("glitch"), PAUSE(0.8),
    N("His crown was turning *grey.*", tts="His crown was turning grey."),
    CUT(*TWO), EMO("king", "roar"), SFX("roar"), PAUSE(0.4), *ATK("punch", grey=0.6, after=0.2), *ATK("swing", grey=0.7, after=0.4),
    # ---- the end of a god
    MUSIC("spooky"), CUT(*META), N("Because a god... is just another *anomaly.*", tts="Because a god... is just another anomaly."),
    CUT(*WIDE), TR("grey", 1.0, 2.0), TR("fade_king", 1.0, 3.2), EMO("king", "ko"), SFX("glitch"), SFX("bones"), PAUSE(1.6),
    N("The Scarlet King can't be killed... but he can be made *NORMAL.*", tts="The Scarlet King can't be killed... but he can be made normal.", end_sting=True),
    PLACE("king", -999), CUT(1.3, 820, 1100),
    N("Who could survive ABSS? *Comment!*", tts="Who could survive A B S S? Comment!"),
    *END,
]
