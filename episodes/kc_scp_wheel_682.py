# KIDS-CLUB SCP Short (owner, Dec 2026: "SCP video with a WHEEL"). A prize wheel picks who must stop SCP-682.
# Spin 1 lands on SCP-096 — "he already LOST to 682!" (callback to kc_scp_682_096) — spin again: SCP-001, the Gate Guardian.
# Then a real fight in the realistic 2D look (no banners, no gore): 682 adapts to the fire, but the Guardian answers with
# a pillar of LIGHT. 682 can't die... but tonight it lost. New format: wheel (scene "wheel", tracks wheel/reveal/revealidx).
# All creatures are OUR drawings from the SCP Wiki texts (CC BY-SA 3.0). Credit in the YouTube description:
#   SCP-682 "Hard-to-Destroy Reptile" by Dr Gears — https://scp-wiki.wikidot.com/scp-682
#   SCP-001 "The Gate Guardian" (Dr Clef's Proposal) by Dr Clef — https://scp-wiki.wikidot.com/dr-clef-s-proposal
#   SCP-096 by Dr Dan, SCP-106 by Dr Gears, SCP-3812 by djkaktus, SCP-2845 by Djoric, SCP-2317 by Dr Clef (wheel)
# and say the video is licensed CC BY-SA 3.0. Never SCP-173.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_wheel_682.mp4")
TITLE = ["SCP-682 BROKE OUT", "spin the wheel: who stops him?"]
PART = ""; END_TITLE = "SPIN AGAIN?"; NEXT = "COMMENT + FOLLOW"
BG = "wheel"; ZOOM0 = (1.0, 540, 1000); START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.0)}
G = 1560
def CARD(kind, emo, fit, **look): return dict(kind=kind, x=0, voice="am_adam", facing=1, emo=emo, card=True, card_fit=fit, look=look)
CAST = {
    "k096": CARD("lanky", "roar", (0.55, -60, 870), scale=1.25),
    "k001": CARD("guardian", "roar", (0.36, 40, 900), scale=1.3),
    "s682": dict(kind="reptile", x=-999, voice="am_fenrir", facing=-1, look=dict(scale=0.9)),
    "s682a": dict(kind="reptile", x=-999, voice="am_fenrir", facing=-1, look=dict(scale=0.95, armor=True)),
    "gd": dict(kind="guardian", x=-999, voice="am_michael", facing=1, z=-10, look=dict(scale=1.1)),
}
WHEEL = dict(label="WHO STOPS SCP-682?",
             segs=[("SCP-096", (0.62, 0.1, 0.1)), ("SCP-106", (0.22, 0.18, 0.14)), ("SCP-001", (0.75, 0.55, 0.1)),
                   ("SCP-3812", (0.38, 0.12, 0.5)), ("SCP-2845", (0.1, 0.25, 0.55)), ("SCP-2317", (0.12, 0.4, 0.2))],
             cards=["k096", "k096", "k001", "k096", "k096", "k096"])
def TR(name, to, dur, wait=False): return ("track", None, None, {"name": name, "to": to, "dur": dur, "wait": wait})
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
def DUST(who): return ("dust", None, None, {"who": who})
PEAK = {("gd", "punch"): 0.20, ("gd", "swing"): 0.24, ("s682", "punch"): 0.26, ("s682", "swing"): 0.24,
        ("s682a", "punch"): 0.26, ("s682a", "swing"): 0.24}
def ATK(att, emo, tgt, react="hit", after=0.35, push=None, fx=""):
    out = [EMO(att, emo), PAUSE(PEAK[(att, emo)]), HIT(tgt, fx), EMO(tgt, react)]
    if push: out.append(DASH(tgt, *push))
    return out + [PAUSE(after)]
FLASH = ("flash", None, None, {})
WHEELV = (1.0, 540, 1000); WIDE = (1.0, 600, 1250); TWO = (1.2, 640, 1290); C682 = (1.45, 640, 1250); CG = (1.45, 430, 880)
SCRIPT = [
    # ---- spin 1 (the hook: the wheel is already spinning at t=0)
    CUT(*WHEELV), TR("wheel", 1350, 3.8), SFX("whoosh"),
    N("SCP-682 just broke out. Spin the wheel... who will *stop* him?", tts="S C P six eighty two just broke out. Spin the wheel... who will stop him?"),
    PAUSE(0.6), SFX("boom"), TR("revealidx", 0, 0.05), TR("reveal", 1, 0.4, wait=True),
    N("SCP-096?! He already *LOST* to 682!", tts="S C P zero nine six?! He already lost to six eighty two!"),
    TR("reveal", 0, 0.3, wait=True),
    # ---- spin 2
    TR("wheel", 3030, 4.2), SFX("whoosh"), N("Spin *again!*", tts="Spin again!"), PAUSE(3.0),
    SFX("magic"), SFX("boom"), TR("revealidx", 2, 0.05), TR("reveal", 1, 0.4, wait=True),
    N("*SCP-001.* The Gate Guardian.", tts="S C P zero zero one. The Gate Guardian."), PAUSE(0.3),
    # ---- the breach
    SCENE("site_breach"), MUSIC("tense"), TR("reveal", 0, 0.01), CUT(*WIDE), PLACE("s682", 1250), M("s682", 1250, 860, 1.4, wait=False), SFX("roar"),
    N("682 tore through *every* wall in the Site.", tts="Six eighty two tore through every wall in the Site."), EMO("s682", "roar"), SFX("roar"), PAUSE(0.4),
    CUT(*C682), EMO("s682", "mean"), S("s682", "Nothing can *stop* me.", "mean", tts="Nothing can stop me."),
    # ---- the Guardian arrives
    CUT(*WIDE), FLASH, SFX("boom"), SFX("magic"), PLACE("gd", 400, "descend"), PAUSE(1.0), DUST("gd"), EMO("gd", "guard"),
    CUT(*CG), N("Then the *light* came down.", tts="Then the light came down."),
    # ---- the fight (no banners)
    MUSIC("battle"), CUT(*TWO), EMO("s682", "roar"), SFX("roar"), PAUSE(0.5),
    *ATK("s682", "punch", "gd", react="parry", fx="spark", after=0.3),
    *ATK("gd", "swing", "s682", fx="fire", push=(860, 940)),
    *ATK("gd", "punch", "s682", fx="fire", push=(940, 990), after=0.3),
    *ATK("s682", "swing", "gd", push=(400, 340), after=0.4),
    # ---- 682 adapts
    MUSIC("tense"), CUT(*C682), EMO("s682", "rise"), SFX("growl"), PAUSE(0.6),
    FLASH, PLACE("s682", -999), PLACE("s682a", 1150, "roar"), SFX("roar"), SFX("magic"), PAUSE(0.8),
    N("682 *adapted.* Fire couldn't hurt him anymore.", tts="Six eighty two adapted. Fire couldn't hurt him anymore."),
    MUSIC("battle"), CUT(*TWO), EMO("gd", "dash"), DASH("gd", 340, 600, 0.22), SFX("whoosh"), PAUSE(0.25),
    *ATK("gd", "swing", "s682a", react="mean", fx="fire", after=0.3),
    *ATK("s682a", "swing", "gd", push=(600, 430), after=0.4),
    CUT(*CG), N("But the Gate Guardian doesn't fight with fire...", tts="But the Gate Guardian doesn't fight with fire..."),
    # ---- the finisher
    CUT(*WIDE), EMO("gd", "roar"), SFX("magic"), PAUSE(0.7),
    N("He fights with *LIGHT.*", tts="He fights with light."),
    EMO("gd", "dash"), DASH("gd", 430, 640, 0.22), PAUSE(0.24), EMO("gd", "slam"), PAUSE(0.42),
    DUST("gd"), HIT("s682a", "pillar"), SFX("boom"), EMO("s682a", "ko"), SFX("roar"), PAUSE(1.4),
    # ---- ending
    MUSIC("spooky"), EMO("gd", "guard"), CUT(1.3, 800, 1300), PAUSE(0.4),
    N("682 can't die... but tonight, it *LOST.*", tts="Six eighty two can't die... but tonight, it lost."),
    CUT(*WIDE), N("Who should face 682 next? *Comment!*", tts="Who should face six eighty two next? Comment!", end_sting=True),
    EMO("gd", "ascend"), SFX("whoosh"),
    *END,
]
