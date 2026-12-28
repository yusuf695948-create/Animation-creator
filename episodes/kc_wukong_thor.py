# KIDS-CLUB legend fight (a subscriber asked for Goku; Goku is copyrighted, so we use the public-domain legend he was
# based on: Sun Wukong, the Monkey King from "Journey to the West", 16th c.). Opponent "from another universe": Thor
# from the Norse myths. OUR designs from the old texts (no anime / comic-book look). Realistic 2D, no banners, no gore.
# Facts used:
#   Sun Wukong — "Journey to the West" (Wu Cheng'en, 16th c.): the Monkey King, fought the armies of heaven; his iron
#     staff (Ruyi Jingu Bang) weighs 13,500 jin (about 8 tons), grows or shrinks at his word, and he keeps it in his ear
#     as a needle; he plucks hairs and blows on them to make copies of himself. https://en.wikipedia.org/wiki/Sun_Wukong
#   Thor — Norse myths: god of thunder; his hammer Mjölnir always returns to his hand; red-bearded; iron gloves and a
#     belt of strength. https://en.wikipedia.org/wiki/Thor  https://en.wikipedia.org/wiki/Mj%C3%B6lnir
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_wukong_thor.mp4")
TITLE = ["MONKEY KING vs THOR", "...the legend Goku came from"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "peak"; START_T = 0.0; MUSIC0 = "battle"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
VOICES = {"narr": ("am_michael", 1.0)}
CAST = {
    "wukong": dict(kind="wukong", x=-999, voice="am_puck", speed=1.05, facing=1, front=True, z=3, emo="guard", look=dict(scale=1.15)),
    "wk2": dict(kind="wukong", x=-999, voice="am_puck", facing=-1, front=True, z=2, emo="guard", look=dict(scale=1.15)),
    "wk3": dict(kind="wukong", x=-999, voice="am_puck", facing=1, front=True, z=2, emo="guard", look=dict(scale=1.15)),
    "thor": dict(kind="thor", x=-999, voice="am_fenrir", facing=-1, front=True, z=2, emo="guard", look=dict(scale=1.3)),
}
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def TR(name, to, dur): return ("track", None, None, {"name": name, "to": to, "dur": dur})
def YEAR(y): return ("year", None, y, {})
def BOLT(x, y, hold=0.35): return [TR("bolt_x", x, 0.01), TR("bolt_y", y, 0.01), TR("bolt", 1.0, 0.03), TR("skyflash", 1.0, 0.03), ("flash", None, None, {}),
                                   PAUSE(hold), TR("bolt", 0.0, 0.25), TR("skyflash", 0.0, 0.5)]
WIDE = (0.85, 540, 1180); FIGHT = (0.95, 600, 1160); CLONES = (0.85, 600, 1150); THOR_CU = (1.55, 760, 1060); WK_CU = (1.6, 300, 1080); END_CU = (1.7, 360, 1030)
SCRIPT = [
    # ---- cold open: the payoff — the giant staff has just slammed down, Thor is down
    TR("staff", 1.6, 0.01), PLACE("wukong", 200, "slammed"), PLACE("thor", 820, "down"), FACE("thor", -1), CUT(0.9, 600, 1120),
    HIT("thor"), SFX("boom"),
    N("Thor had never lost a fight... *until today.*", tts="Thor had never lost a fight... until today."),
    SFX("rewind"), YEAR("5 MINUTES EARLIER"), TR("staff", 1.0, 0.01), PLACE("wukong", -999, "guard"), PLACE("thor", -999, "guard"),
    CUT(*WIDE), PAUSE(0.3), MUSIC("tense"),
    # ---- Thor arrives in a lightning bolt
    *BOLT(760, 1560 - 40, 0.15), PLACE("thor", 760, "roar"), SFX("boom"), PAUSE(0.4),
    CUT(*THOR_CU), N("From the Norse myths: *Thor.* His hammer never misses... and it always *comes back.*",
                     tts="From the Norse myths: Thor. His hammer never misses... and it always comes back."),
    EMO("thor", "guard"),
    # ---- the Monkey King flies in on his golden cloud
    CUT(*WIDE), TR("cloud_wukong", 1.0, 0.01), TR("lift_wukong", 320, 0.01), PLACE("wukong", -350, "guard"),
    MOVE("wukong", -350, 330, 1.1, wait=False), SFX("whoosh"), PAUSE(1.0), TR("lift_wukong", 0, 0.35), PAUSE(0.35), SFX("thud"), TR("cloud_wukong", 0.0, 0.5),
    CUT(*WK_CU), N("From China's oldest legend: *Sun Wukong,* the Monkey King. He once fought the armies of *heaven.*",
                   tts="From China's oldest legend: Sun Wukong, the Monkey King. He once fought the armies of heaven."),
    EMO("wukong", "normal"), N("His iron staff weighs *eight tons.*", tts="His iron staff weighs eight tons."), EMO("wukong", "guard"),
    # ---- the fight (no banners)
    MUSIC("battle"), CUT(*FIGHT),
    EMO("wukong", "dash"), DASH("wukong", 330, 470, 0.2), PAUSE(0.2), EMO("wukong", "swing"), PAUSE(0.23), EMO("thor", "parry"), HIT("thor"), PAUSE(0.35),
    EMO("thor", "swing"), PAUSE(0.2), EMO("wukong", "block"), PAUSE(0.03), HIT("wukong"), DASH("wukong", 470, 400, 0.25), PAUSE(0.35),
    EMO("wukong", "kick"), DASH("wukong", 400, 460, 0.15), PAUSE(0.18), HIT("thor"), EMO("thor", "hit"), DASH("thor", 760, 830, 0.25), PAUSE(0.4),
    EMO("wukong", "guard"), EMO("thor", "throw"), PAUSE(0.25), SFX("whoosh"),
    TR("hfx", 560, 0.01), TR("hfy", 1100, 0.01), TR("hammer_out", 1.0, 0.01), TR("hfx", -300, 0.55), TR("hfy", 1190, 0.55),
    TR("lift_wukong", 430, 0.22), PAUSE(0.25), TR("lift_wukong", 0, 0.3), PAUSE(0.3),
    N("The Monkey King dodged... but the hammer always *comes back.*", tts="The Monkey King dodged... but the hammer always comes back."),
    SFX("whoosh"), TR("hfx", 430, 0.3), TR("hfy", 1200, 0.3), PAUSE(0.3), HIT("wukong"), EMO("wukong", "fall"), DASH("wukong", 460, 380, 0.3),
    TR("hfx", 560, 0.3), TR("hfy", 1100, 0.3), PAUSE(0.3), TR("hammer_out", 0.0, 0.01), EMO("thor", "roar"), SFX("clang"), PAUSE(0.6),
    # ---- the hair trick
    CUT(1.5, 400, 1250), EMO("wukong", "rise"), PAUSE(0.8), EMO("wukong", "blow"), SFX("whoosh"),
    N("So he plucked three hairs... and *blew.*", tts="So he plucked three hairs... and blew."),
    CUT(*CLONES), SFX("magic"), PLACE("wk2", 1030, "pop"), PLACE("wk3", 110, "pop"), FACE("wk2", -1), EMO("wukong", "guard"), PAUSE(0.7),
    N("Now there were *three* Monkey Kings.", tts="Now there were three Monkey Kings."),
    FACE("thor", 1), EMO("thor", "roar"), *BOLT(1030, 1560 - 200, 0.3), EMO("wk2", "poof"), PAUSE(0.4),
    N("Thor's lightning hit... a *copy.*", tts="Thor's lightning hit... a copy."),
    FACE("thor", -1), EMO("wk3", "dash"), DASH("wk3", 110, 590, 0.25), PAUSE(0.2), EMO("wk3", "punch"), PAUSE(0.19), HIT("thor"), EMO("thor", "hit"), PAUSE(0.3),
    EMO("wk3", "poof"), EMO("wukong", "dash"), DASH("wukong", 380, 600, 0.22), PAUSE(0.22), EMO("wukong", "punch"), PAUSE(0.19), HIT("thor"), DASH("thor", 830, 860, 0.2), PAUSE(0.3), EMO("thor", "guard"),
    # ---- the giant staff
    CUT(*WK_CU), DASH("wukong", 600, 200, 0.3), PAUSE(0.25), S("wukong", "*Grow!*", "roar", tts="Grow!"), EMO("wukong", "roar"), SFX("magic"),
    CUT(0.9, 620, 1120), TR("staff", 1.6, 0.5), EMO("wukong", "slam"), PAUSE(0.5), HIT("thor"), SFX("boom"), EMO("thor", "fall"), DASH("thor", 860, 900, 0.3), PAUSE(1.2),
    # ---- ending + comeback
    MUSIC("tense"), EMO("wukong", "normal"), TR("staff", 1.0, 0.3), CUT(*END_CU), PAUSE(0.3),
    TR("staff", 0.06, 0.5), SFX("magic"), PAUSE(0.4), EMO("wukong", "ear"),
    S("wukong", "Nice hammer. *Mine* fits in my ear.", "normal", tts="Nice hammer. Mine fits in my ear."),
    N("Who should the Monkey King fight next? *Comment!*", tts="Who should the Monkey King fight next? Comment!", end_sting=True),
    *END,
]
