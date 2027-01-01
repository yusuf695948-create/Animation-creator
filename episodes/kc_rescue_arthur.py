# KIDS-CLUB "who protects YOU" fight (owner, Jan 2027: "a fight where someone protects me").
# Both reels spin together: HUNTING YOU -> THE HEADLESS HORSEMAN, PROTECTS YOU -> KING ARTHUR (Excalibur).
# YOU (a teen in a hoodie, tagged "YOU") walks home through Sleepy Hollow at night (autumn, NO snow); the Horseman throws
# a flaming pumpkin, Arthur blocks it, a real fight with no banners (parries + sparks, knockbacks), the Horseman goes for
# YOU again, Arthur cuts the pumpkin out of the air, and finishes him with a column of light -> he dissolves into crows.
# Public domain: Washington Irving's "The Legend of Sleepy Hollow" (1820) and the Arthurian legends. Our own designs.
# Realistic 2D look: kinds human (outfit="hoodie"), horseman, knight (creatures_real.py); scene hollow; GRADE; SUBS.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_rescue_arthur.mp4")
TITLE = ["WHO'S HUNTING YOU?", "...and who PROTECTS you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 1130); START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.0)}
G = 1560
def CARD(kind, emo, fit, facing=1, **look): return dict(kind=kind, x=0, voice="am_adam", facing=facing, emo=emo, card=True, card_fit=fit, look=look)
CAST = {
    # reel cards
    "c_hh": CARD("horseman", "present", (0.4, 30, 1130), -1, scale=1.2),
    "c_chupa": CARD("chupa", "normal", (0.62, 0, 1330), -1, scale=1.05),
    "c_llor": CARD("llorona", "normal", (0.5, 0, 1150), -1, scale=1.1),
    "c_cucuy": CARD("cucuy", "normal", (0.36, 0, 1040), 1, scale=1.45),
    "c_arthur": CARD("knight", "guard", (0.42, 60, 1140), 1, scale=1.2),
    "c_thor": CARD("thor", "guard", (0.42, 30, 1120), 1, scale=1.3),
    "c_beo": CARD("knight", "guard", (0.42, 60, 1140), 1, scale=1.2, helmet=True, crowns=False, fur=True, tabard=(0.2, 0.3, 0.2), cape=(0.35, 0.24, 0.15), beard=(0.78, 0.55, 0.25)),
    # the story
    "you": dict(kind="human", x=-999, voice="am_puck", speed=1.05, facing=1, front=True, z=1, look=dict(scale=1.1, outfit="hoodie", fog=False, drop_x=420)),
    "hh": dict(kind="horseman", x=-999, voice="am_fenrir", facing=-1, front=True, z=0, look=dict(scale=1.2)),
    "kn": dict(kind="knight", x=-999, voice="bm_george", speed=1.0, facing=1, front=True, z=3, look=dict(scale=1.12)),
}
SLOT_ROWS = [
    dict(name="top", label="HUNTING YOU", color=(1, 0.32, 0.26), y=700, cards=["c_hh", "c_chupa", "c_llor", "c_cucuy"],
         names=["HEADLESS HORSEMAN", "CHUPACABRA", "LA LLORONA", "EL CUCUY"]),
    dict(name="bot", label="PROTECTS YOU", color=(1, 0.8, 0.3), y=1265, cards=["c_arthur", "c_thor", "c_beo"], names=["KING ARTHUR", "THOR", "BEOWULF"]),
]
def SPIN(row, to, dur, start): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def TAG(who, text, dur): return ("tag", who, text, {"dur": dur})
def DUST(who): return ("dust", None, None, {"who": who})
def TR(name, to, dur=0.01, delay=0.0): return ("track", None, None, {"name": name, "to": to, "dur": dur, "delay": delay})
def PK(x0, y0, x1, y1, dur, delay=0.0):   # a flaming pumpkin flies from (x0, y0) to (x1, y1)
    return [TR("pk_x", x0, 0.01, delay), TR("pk_y", y0, 0.01, delay), TR("pk_on", 1, 0.01, delay),
            TR("pk_x", x1, dur, delay + 0.02), TR("pk_y", y1, dur, delay + 0.02)]
def BURST(): return [TR("pk_on", 0), TR("pk_burst", 0), TR("pk_burst", 1, 0.5, 0.02), SFX("boom")]
PEAK = {"punch": 0.20, "swing": 0.24}
def ATK(att, emo, tgt, react="hit", after=0.35, push=None):
    out = [EMO(att, emo), PAUSE(PEAK[emo]), HIT(tgt, "spark"), SFX("clang"), EMO(tgt, react)]
    if push: out.append(DASH(tgt, *push))
    return out + [PAUSE(after)]
FLASH = ("flash", None, None, {})
WIDE = (1.0, 560, 1250); CH = (1.55, 900, 1000); CK = (1.5, 420, 960); YOU = (1.6, 260, 1250)
TWO = (1.05, 600, 1280); TIGHT = (1.3, 600, 1110)
SCRIPT = [
    # ---- both reels spin at the same time
    SPIN("top", 0, 3.4, 1.0), SPIN("bot", 0, 5.4, 2.0),
    N("Spin! Who's hunting you *tonight?*", tts="Spin! Who's hunting you tonight?"), SPINWAIT("top"), SFX("hooves"),
    N("The *Headless Horseman.*", tts="The Headless Horseman."),
    N("And who *protects* you?", tts="And who protects you?"), SPINWAIT("bot"), SFX("magic"),
    N("*King Arthur.* With Excalibur.", tts="King Arthur. With Excalibur."),
    # ---- this is YOU
    SCENE("hollow"), MUSIC("spooky"), CUT(*WIDE), M("you", -150, 200, 2.4, wait=False), TAG("you", "YOU", 3.2),
    N("This is *you.* Walking home... through Sleepy Hollow.", tts="This is you. Walking home... through Sleepy Hollow."),
    SFX("hooves"), PAUSE(0.8), EMO("you", "scared"), S("you", "Who's *there?*", "scared", tts="Who's there?"),
    PLACE("hh", 1300, "present"), M("hh", 1300, 980, 1.8, wait=False), PAUSE(1.2), CUT(*CH), EMO("hh", "present"), SFX("wail"),
    N("The *Headless Horseman.* He lost his head...", tts="The Headless Horseman. He lost his head..."),
    N("and tonight, he wants *yours.*", tts="and tonight, he wants yours."),
    # ---- the first pumpkin -> Arthur arrives
    CUT(*WIDE), EMO("hh", "throw"), TR("hold_hh", 0, 0.05, 0.28), *PK(700, 1060, 585, 1030, 0.32, 0.28), SFX("whoosh"),
    PAUSE(0.3), EMO("you", "fall"), FLASH, SFX("magic"), EMO("kn", "dash"), DASH("kn", -300, 360, 0.18), PAUSE(0.18),
    EMO("kn", "parry"), PAUSE(0.12), *BURST(), PAUSE(0.7),
    CUT(*CK), EMO("kn", "guard"), S("kn", "Stand behind me.", "guard", tts="Stand behind me."),
    N("And the *once and future king* answered.", tts="And the once and future king answered."),
    # ---- the fight (no banners)
    MUSIC("battle"), CUT(*TWO), TR("hold_hh", 1, 0.5), EMO("hh", "guard"), M("hh", 980, 800, 0.7), SFX("wail"),
    EMO("hh", "dash"), DASH("hh", 800, 740, 0.16), PAUSE(0.05), EMO("kn", "parry"), PAUSE(0.1), HIT("kn", "spark"), SFX("clang"), EMO("hh", "guard"), PAUSE(0.35),
    CUT(*TIGHT), *ATK("kn", "punch", "hh", push=(740, 800)),
    CUT(*TWO), *ATK("hh", "swing", "kn", push=(360, 300)),
    CUT(*TIGHT), *ATK("kn", "swing", "hh", push=(800, 900), after=0.3),
    N("He can't beat the king... so he goes for *YOU.*", tts="He can't beat the king... so he goes for you."),
    # ---- the second pumpkin, cut out of the air
    CUT(*WIDE), EMO("hh", "present"), PAUSE(0.4), EMO("you", "cower"), EMO("hh", "throw"), TR("hold_hh", 0, 0.05, 0.28),
    *PK(610, 1050, 545, 745, 0.32, 0.28), SFX("whoosh"), PAUSE(0.42),
    FACE("kn", 1), EMO("kn", "swing"), PAUSE(0.18), *BURST(), PAUSE(0.6),
    S("kn", "Not tonight.", "guard", tts="Not tonight."),
    # ---- the finisher
    CUT(*CK), EMO("kn", "roar"), SFX("magic"), PAUSE(0.9),
    CUT(*WIDE), EMO("kn", "dash"), DASH("kn", 300, 560, 0.22), SFX("whoosh"), PAUSE(0.24), EMO("kn", "slam"), PAUSE(0.42),
    DUST("kn"), HIT("hh", "lightpillar"), SFX("boom"), EMO("hh", "fall"), SFX("wail"), TR("fade_hh", 1, 1.6, 0.3),
    N("And the Horseman... was *gone.*", tts="And the Horseman... was gone."), PAUSE(0.4), PLACE("hh", -999),
    # ---- ending
    MUSIC("warm"), FACE("kn", -1), EMO("kn", "guard"), EMO("you", "rise"), CUT(1.15, 360, 1180), PAUSE(0.6),
    S("kn", "You're safe now.", "guard", tts="You're safe now."), EMO("you", "relieved"),
    N("Some legends hunt you... others *protect* you.", tts="Some legends hunt you... others protect you."),
    N("Who should protect you next? *Comment!*", tts="Who should protect you next? Comment!", end_sting=True),
    *END,
]
