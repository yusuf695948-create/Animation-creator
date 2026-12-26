# KIDS-CLUB slot rescue (owner, Dec 2026: "spin the wheel — who saves ME, from SCPs; the savers must be the strongest SCPs
# that can destroy universes"). Both reels spin together: HUNTING YOU -> SCP-106, SAVES YOU -> SCP-001 (the Gate Guardian).
# v2 (owner feedback): no ROUND / FIGHT! / K.O. banners — just a cool fight; SHOW who is being saved (a night guard marked
# "YOU", kind="human"); new, more natural voices (narrator am_michael, guard am_puck; 106 only growls).
# Snowy night outside the site (owner asked for snow for THIS video only — not by default in new videos).
# Realistic 2D look (creatures_real.py): kinds human, lanky (style="old"), guardian, icon; scene snowsite; GRADE; SUBS.
# All creatures are OUR drawings from the SCP Wiki texts (CC BY-SA 3.0). Credit in the YouTube description:
#   SCP-106 "The Old Man" by Dr Gears — https://scp-wiki.wikidot.com/scp-106
#   SCP-001 "The Gate Guardian" (Dr Clef's Proposal) by Dr Clef — https://scp-wiki.wikidot.com/dr-clef-s-proposal
#   SCP-682 by Dr Gears, SCP-096 by Dr Dan, SCP-3812 by djkaktus, SCP-2845 by Djoric, SCP-2317 by Dr Clef (reel cards)
# and say the video is licensed CC BY-SA 3.0. Never SCP-173.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_rescue_001.mp4")
TITLE = ["WHO'S HUNTING YOU?", "...and which SCP SAVES you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 1130); START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.0)}
G = 1560
def CARD(kind, emo, fit, **look): return dict(kind=kind, x=0, voice="am_adam", facing=-1 if kind == "reptile" else 1, emo=emo, card=True, card_fit=fit, look=look)
CAST = {
    # reel cards
    "k106": CARD("lanky", "mean", (0.72, 150, 1060), scale=1.05, style="old"),
    "k682": CARD("reptile", "roar", (0.6, -360, 1070), scale=0.9),
    "k096": CARD("lanky", "roar", (0.55, -60, 870), scale=1.25),
    "k001": CARD("guardian", "roar", (0.36, 40, 900), scale=1.3),
    "k3812": CARD("icon", "normal", (0.78, 0, G - 352), icon="3812"),
    "k2845": CARD("icon", "normal", (0.78, 0, G - 352), icon="2845"),
    "k2317": CARD("icon", "normal", (0.78, 0, G - 352), icon="2317"),
    # the story
    "guard": dict(kind="human", x=-999, voice="am_puck", speed=1.05, facing=1, front=True, z=5, look=dict(scale=1.1, drop_x=420)),
    "s106": dict(kind="lanky", x=-999, voice="am_fenrir", facing=-1, front=True, z=0, look=dict(scale=1.25, style="old", fx="goo")),
    "gd": dict(kind="guardian", x=-999, voice="am_michael", facing=1, z=-10, look=dict(scale=1.1)),
}
SLOT_ROWS = [
    dict(name="top", label="HUNTING YOU", color=(1, 0.32, 0.26), y=700, cards=["k106", "k682", "k096"], names=["SCP-106", "SCP-682", "SCP-096"]),
    dict(name="bot", label="SAVES YOU", color=(1, 0.8, 0.3), y=1265, cards=["k001", "k3812", "k2845", "k2317"],
         names=["SCP-001", "SCP-3812", "SCP-2845", "SCP-2317"]),
]
def SPIN(row, to, dur, start): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def TAG(who, text, dur): return ("tag", who, text, {"dur": dur})
def DUST(who): return ("dust", None, None, {"who": who})
PEAK = {("gd", "punch"): 0.20, ("gd", "swing"): 0.24, ("s106", "punch"): 0.19, ("s106", "swing"): 0.23}
def ATK(att, emo, tgt, react="hit", after=0.35, push=None):
    out = [EMO(att, emo), PAUSE(PEAK[(att, emo)]), HIT(tgt, "fire" if att == "gd" else ""), EMO(tgt, react)]
    if push: out.append(DASH(tgt, *push))
    return out + [PAUSE(after)]
FLASH = ("flash", None, None, {})
WIDE = (1.0, 540, 1250); WIDE2 = (1.0, 420, 1250); C106 = (1.6, 680, 930); CG = (1.45, 520, 880)
TWO = (1.05, 640, 1290); TIGHT = (1.3, 660, 1120); GUARD = (1.6, 260, 1240)
SCRIPT = [
    # ---- both reels spin at the same time
    SPIN("top", 0, 3.4, 1.0), SPIN("bot", 0, 5.4, 2.0),
    N("Spin! Who's hunting you *tonight?*", tts="Spin! Who's hunting you tonight?"), SPINWAIT("top"), SFX("growl"),
    N("*SCP-106.* The Old Man.", tts="S C P, one oh six. The Old Man."),
    N("And who *saves* you? Only the strongest...", tts="And who saves you? Only the strongest..."), SPINWAIT("bot"), SFX("magic"),
    N("*SCP-001.* The Gate Guardian.", tts="S C P, zero zero one. The Gate Guardian."),
    # ---- this is YOU
    SCENE("snowsite"), MUSIC("spooky"), CUT(*WIDE), M("guard", -150, 200, 2.6, wait=False), TAG("guard", "YOU", 3.2),
    N("This is *you.* Night shift at Site-19.", tts="This is you. Night shift at Site nineteen."), PAUSE(0.3),
    PLACE("s106", 760, "puddle"), SFX("splat"), PAUSE(0.5), EMO("guard", "scared"),
    S("guard", "Who's *there?*", "scared", tts="Who's there?"),
    EMO("s106", "emerge"), SFX("creak"), PAUSE(0.7), CUT(*C106), SFX("growl"), PAUSE(0.4),
    ("bgswap", None, None, {"bg": "snowsite_breach"}), EMO("s106", "mean"),
    N("*SCP-106.* He drags people into his *own dimension.*", tts="S C P, one oh six. He drags people into his own dimension."),
    # ---- he takes YOU
    CUT(*WIDE), EMO("s106", "sink"), SFX("splat"), PAUSE(1.0), PLACE("s106", -999),
    EMO("guard", "sink"), SFX("splat"), PAUSE(0.5), CUT(*GUARD),
    ("say", "guard", "*HELP!*", {"tts": "Help! Help me!"}),
    CUT(*WIDE), FACE("s106", -1), PLACE("s106", 700, "emerge"), SFX("creak"), PAUSE(1.4), EMO("s106", "grab"), SFX("growl"), PAUSE(0.5),
    # ---- the savior
    FLASH, SFX("boom"), SFX("magic"), PLACE("gd", 520, "descend"), PAUSE(0.9),
    DUST("gd"), HIT("s106", "fire"), EMO("s106", "hit"), DASH("s106", 700, 860, 0.25), EMO("guard", "freed"), PAUSE(0.7),
    CUT(*CG), EMO("gd", "guard"), N("And the *Gate Guardian* answered.", tts="And the Gate Guardian answered."),
    # ---- the fight (no banners)
    MUSIC("battle"), CUT(*TWO), EMO("s106", "roar"), SFX("roar"), PAUSE(0.6),
    EMO("s106", "lunge"), DASH("s106", 860, 790, 0.18), PAUSE(0.05), EMO("gd", "parry"), PAUSE(0.1), HIT("gd", "spark"), PAUSE(0.35),
    CUT(*TIGHT), *ATK("gd", "punch", "s106", push=(790, 840)),
    CUT(*TWO), *ATK("s106", "swing", "gd", push=(520, 470)),
    CUT(*TIGHT), *ATK("gd", "swing", "s106", push=(840, 900), after=0.3),
    N("He can't win this fight... so he goes for *YOU.*", tts="He can't win this fight... so he goes for you."),
    EMO("s106", "sink"), PAUSE(1.1), PLACE("s106", -999),
    CUT(*WIDE2), FACE("s106", 1), PLACE("s106", 10, "emerge"), SFX("creak"), FACE("guard", -1), EMO("guard", "cower"),
    S("guard", "No, no, *no!*", "cower", tts="No, no, no!"), PAUSE(0.3), EMO("s106", "grab"),
    FACE("gd", -1), EMO("gd", "dash"), DASH("gd", 470, 330, 0.22), SFX("whoosh"), PAUSE(0.25),
    *ATK("gd", "swing", "s106", push=(10, -90), after=0.4),
    EMO("s106", "sink"), PAUSE(1.0), PLACE("s106", -999),
    # ---- the finisher
    CUT(*WIDE), PLACE("s106", 830, "emerge"), FACE("s106", -1), SFX("creak"), FACE("gd", 1), PAUSE(1.2), EMO("s106", "roar"), SFX("roar"), PAUSE(0.4),
    EMO("gd", "roar"), SFX("magic"), PAUSE(0.6),
    EMO("gd", "dash"), DASH("gd", 330, 500, 0.22), PAUSE(0.24), EMO("gd", "slam"), PAUSE(0.42),
    DUST("gd"), HIT("s106", "pillar"), SFX("boom"), EMO("s106", "melt"), SFX("roar"),
    N("And the darkness *burned away.*", tts="And the darkness burned away."), PAUSE(0.6), PLACE("s106", -999),
    # ---- ending
    MUSIC("warm"), FACE("gd", -1), EMO("gd", "guard"), FACE("guard", 1), EMO("guard", "rise"), CUT(1.15, 360, 1180), PAUSE(0.6),
    N("Some SCPs destroy universes... this one saved *YOU.*", tts="Some S C Ps destroy universes... this one saved you."),
    N("Who should save you next? *Comment!*", tts="Who should save you next? Comment!", end_sting=True),
    EMO("gd", "ascend"), SFX("whoosh"),
    *END,
]
