# KIDS-CLUB slot rescue (owner, Dec 2026: "spin the wheel — who saves ME, from SCPs; the savers must be the strongest SCPs
# that can destroy universes"). Both reels spin together: HUNTING YOU -> SCP-106, SAVES YOU -> SCP-001 (the Gate Guardian).
# POV: YOU are the night guard outside the site in the snow (owner asked for a realistic snowy location), flashlight steps. 106 rises out of the floor, the Guardian lands from above,
# real fight (ROUND 1 / FIGHT! / K.O. banners, impacts, no health bars, no gore), the Guardian wins, 106 melts away.
# Realistic 2D look (creatures_real.py): kinds lanky (style="old"), guardian, icon; scene snowsite/snowsite_breach (snowfall); GRADE; SUBS.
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
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_onyx", 1.05)}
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
    # the fight
    "s106": dict(kind="lanky", x=-999, voice="bm_lewis", speed=0.78, facing=-1, front=True, look=dict(scale=1.25, style="old", fx="goo")),
    "gd": dict(kind="guardian", x=-999, voice="am_onyx", facing=1, look=dict(scale=1.1)),
}
SLOT_ROWS = [
    dict(name="top", label="HUNTING YOU", color=(1, 0.32, 0.26), y=700, cards=["k106", "k682", "k096"], names=["SCP-106", "SCP-682", "SCP-096"]),
    dict(name="bot", label="SAVES YOU", color=(1, 0.8, 0.3), y=1265, cards=["k001", "k3812", "k2845", "k2317"],
         names=["SCP-001", "SCP-3812", "SCP-2845", "SCP-2317"]),
]
def SPIN(row, to, dur, start): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
def TORCH(x, y, r=300, dur=0.0): return ("torch", None, None, {"x": x, "y": y, "r": r, "dur": dur})
TORCH_OFF = ("torch", None, None, {"off": True})
def FACE(who, f): return ("face", who, None, {"f": f})
PEAK = {("gd", "punch"): 0.20, ("gd", "swing"): 0.24, ("s106", "punch"): 0.19, ("s106", "swing"): 0.23}
def ATK(att, emo, tgt, react="hit", after=0.4):
    return [EMO(att, emo), PAUSE(PEAK[(att, emo)]), HIT(tgt, "fire" if att == "gd" else ""), EMO(tgt, react), PAUSE(after)]
FLASH = ("flash", None, None, {})
WIDE = (1.0, 560, 1250); TWO = (1.05, 600, 1290); C106 = (1.7, 700, 900); CG = (1.5, 420, 860); FLOOR = (1.5, 800, 1350)
WIDE2 = (1.0, 420, 1250); TWO2 = (1.05, 330, 1290)
SCRIPT = [
    # ---- both reels spin at the same time
    SPIN("top", 0, 3.4, 1.0), SPIN("bot", 0, 5.4, 2.0),
    N("Spin! Who's hunting you *tonight?*", tts="Spin! Who's hunting you tonight?"), SPINWAIT("top"), SFX("growl"),
    N("*SCP-106.* The Old Man.", tts="S C P, one oh six. The Old Man."),
    N("And who *saves* you? Only the strongest...", tts="And who saves you? Only the strongest..."), SPINWAIT("bot"), SFX("magic"),
    N("*SCP-001.* The Gate Guardian.", tts="S C P, zero zero one. The Gate Guardian."),
    # ---- POV: night shift
    SCENE("snowsite"), MUSIC("spooky"), CUT(*WIDE), TORCH(200, 1180, 300),
    N("Night shift outside Site-19. Your flashlight is the *only* light.", tts="Night shift outside Site nineteen. Your flashlight is the only light."),
    TORCH(760, 1120, 300, 1.0), PAUSE(0.3), SFX("splat"), N("Then the snow turned *black.*", tts="Then the snow turned black."),
    TORCH(860, 1500, 260, 0.5), PAUSE(0.4), CUT(*FLOOR), PLACE("s106", 860, "emerge"), SFX("creak"),
    TORCH(780, 1000, 340, 1.4), PAUSE(0.9), SFX("growl"), PAUSE(0.2),
    ("bgswap", None, None, {"bg": "snowsite_breach"}), CUT(*C106), EMO("s106", "mean"),
    N("*SCP-106.* He walks through walls... and drags people into his *own dimension.*",
      tts="S C P, one oh six. He walks through walls... and drags people into his own dimension."),
    CUT(*WIDE), TORCH(700, 1000, 340, 0.8), M("s106", 860, 800, 2.2, wait=False),
    S("s106", "Come... *with me...*", "mean", tts="Come... with me..."), PAUSE(0.3),
    # ---- the savior
    TORCH_OFF, FLASH, SFX("boom"), SFX("magic"), PLACE("gd", 360, "descend"), CUT(*WIDE), PAUSE(1.2),
    CUT(*CG), EMO("gd", "guard"), N("The *Gate Guardian.* Its sword burns hotter than the *Sun.*", tts="The Gate Guardian. Its sword burns hotter than the Sun."),
    CUT(*TWO), EMO("s106", "roar"), SFX("roar"), PAUSE(0.7), EMO("s106", "mean"),
    # ---- round 1
    MUSIC("battle"), CUT(*WIDE), BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    CUT(*TWO), *ATK("gd", "punch", "s106"), *ATK("s106", "punch", "gd", after=0.3), *ATK("gd", "swing", "s106", after=0.3),
    N("But 106 just... *melted* into the floor.", tts="But one oh six just... melted into the floor."),
    EMO("s106", "sink"), PAUSE(1.2), PLACE("s106", -999),
    PAUSE(0.2), CUT(*WIDE2), FACE("s106", 1), PLACE("s106", -10, "emerge"), SFX("creak"), PAUSE(1.3),
    *ATK("s106", "swing", "gd", react="kneel", after=0.3),
    N("He attacked from *behind!*", tts="He attacked from behind!"),
    # ---- the Guardian rises
    FACE("gd", -1), EMO("gd", "rise"), SFX("magic"), PAUSE(0.8), CUT(1.5, 300, 860), EMO("gd", "roar"), SFX("roar"), PAUSE(0.7),
    CUT(*TWO2), *ATK("gd", "punch", "s106", after=0.3),
    N("106 can pass through walls... but *not* through fire.", tts="One oh six can pass through walls... but not through fire."),
    *ATK("gd", "swing", "s106", react="sink", after=1.2), PLACE("s106", -999),
    BANNER("K.O.!", 1.0, (1, 0.25, 0.2)), BANNER("SCP-001 WINS", 1.2, (1, 0.85, 0.35)),
    # ---- ending
    MUSIC("warm"), FACE("gd", 1), EMO("gd", "guard"), CUT(*CG),
    N("Some SCPs destroy universes... this one saved *YOU.*", tts="Some S C Ps destroy universes... this one saved you."),
    CUT(*WIDE), EMO("gd", "roar"), SFX("magic"),
    N("Who should save you next? *Comment!*", tts="Who should save you next? Comment!", end_sting=True),
    EMO("gd", "ascend"), SFX("whoosh"),
    *END,
]
