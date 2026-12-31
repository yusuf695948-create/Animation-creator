# KIDS-CLUB SCP Short (owner, Jan 2027: "for channel 1 — about SCP"). New pair, new plot:
# a night guard hears a woman crying for help in a dark corridor during an SCP-939 breach — it's 939 copying a voice.
# It even talks in HIS voice. SCP-049, the Plague Doctor, steps in ("That creature is sick"), dodges, ignores 939's
# fake "Doctor! Help me!" ("I do not listen to the disease") and kills it with one touch. Then: "Now... let me examine YOU."
# The guard locks himself in — and hears his own voice outside again: 939s hunt in packs.
# Retention recipe: cold open on the payoff, "10 MINUTES EARLIER", fast cuts, sting ending. Realistic 2D look, no snow.
# Facts used (SCP Wiki): 939 lures prey by imitating human speech in victims' voices (often distress), can imitate victims it
# never heard, translucent red skin, eyeless elongated head, luminescent fangs, four limbs with three-fingered claws, pack predators;
# 049 looks like a medieval plague doctor (robes and ceramic mask grown into its body), hostile to those it thinks carry
# "the Pestilence", kills with a touch, calls it a cure.
# Our own drawings from the texts (CC BY-SA 3.0). Credit in the YouTube description:
#   SCP-939 by Adam Smascher and EchoFourDelta — https://scp-wiki.wikidot.com/scp-939
#   SCP-049 by Gabriel Jade, rewritten by djkaktus & Gabriel Jade — https://scp-wiki.wikidot.com/scp-049
#   (background door labels: SCP-106 and SCP-682 by Dr Gears)
# and say the video is licensed CC BY-SA 3.0. Never SCP-173.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_939_049.mp4")
TITLE = ["IT COPIED HIS VOICE", "...then the PLAGUE DOCTOR came"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "sectorc_breach"; ZOOM0 = (1.0, 540, 1250); START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 3.0
VOICES = {"narr": ("am_michael", 1.02)}
def OFF(voice, speed=1.0): return dict(kind="human", x=-999, voice=voice, speed=speed, offscreen=True, look=dict(drop_x=-999))
CAST = {
    "guard": dict(kind="human", x=-999, voice="am_puck", speed=1.05, facing=-1, front=True, z=5, emo="scared", look=dict(scale=1.1, drop_x=-999)),
    "s939": dict(kind="mimic", x=-999, voice="am_fenrir", facing=1, front=True, z=1, emo="normal", look=dict(scale=1.15)),
    "s049": dict(kind="doctor", x=-999, voice="bm_george", speed=1.0, facing=-1, front=True, z=2, emo="normal", look=dict(scale=1.05)),
    "s939b": dict(kind="mimic", x=-999, voice="am_fenrir", facing=1, front=True, z=1, emo="normal", look=dict(scale=1.15)),
    "radio": OFF("am_fenrir", 1.08), "v_woman": OFF("af_bella", 1.0), "v_guard": OFF("am_puck", 1.05),
}
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def YEAR(y): return ("year", None, y, {})
WIDE = (1.0, 540, 1250); GUARD = (1.75, 640, 1120); GUARDR = (1.75, 900, 1120); C939 = (1.5, 330, 1150); DOC = (1.75, 760, 1100)
FIGHT = (1.1, 520, 1220); DOCF = (1.75, 730, 1100); DOCK = (1.75, 640, 1100)
SCRIPT = [
    # ---- cold open: the hunter is down, the doctor turns around
    PLACE("s939", 150, "dead"), PLACE("s049", 680, "normal"), FACE("s049", -1), PLACE("guard", 1000, "scared"), FACE("guard", -1),
    CUT(*WIDE), SFX("boom"),
    N("SCP-939 can fake *any* voice... but it just met the one doctor you *can't* fool.",
      tts="S C P, nine three nine can fake any voice... but it just met the one doctor you can't fool."),
    # ---- ten minutes earlier
    SFX("rewind"), SCENE("sectorc_breach"), YEAR("10 MINUTES EARLIER"), MUSIC("spooky"),
    PLACE("s939", -999), PLACE("s049", -999), PLACE("guard", 1250, "normal"), FACE("guard", -1), CUT(*WIDE),
    MOVE("guard", 1250, 700, 1.8, wait=False), SFX("beep"),
    S("radio", "*939* is loose. Do *not* answer any voice.", "normal", tts="Nine three nine is loose. Do not answer any voice."),
    N("939 hunts by copying the *voices* of its victims.", tts="Nine three nine hunts by copying the voices of its victims."),
    S("v_woman", "*Help...* please... I'm *hurt...*", "normal", tts="Help... please... I'm hurt..."),
    CUT(*GUARD), EMO("guard", "scared"), S("guard", "Hello? Hang on, I'm *coming!*", "scared", tts="Hello? Hang on, I'm coming!"),
    MOVE("guard", 700, 600, 0.7, wait=False),
    # ---- the mimic
    PLACE("s939", -320, "normal"), CUT(*WIDE), MOVE("s939", -320, 40, 1.2, wait=False), SFX("hiss"), PAUSE(1.2),
    CUT(*C939), EMO("s939", "speak"), S("v_guard", "Hello? Hang on, I'm *coming!*", "normal", tts="Hello? Hang on, I'm coming!"), EMO("s939", "normal"),
    CUT(*GUARD), S("guard", "That's... *my* voice.", "scared", tts="That's... my voice."),
    CUT(*C939), EMO("s939", "roar"), SFX("roar"), PAUSE(0.7),
    # ---- the doctor arrives
    PLACE("s049", 1300, "normal"), CUT(*WIDE), MOVE("s049", 1300, 840, 1.4, wait=False),
    S("s049", "Do not move. That creature is *sick.*", "normal", tts="Do not move. That creature is sick."),
    CUT(*GUARD), FACE("guard", 1), S("guard", "SCP-*049?!*", "scared", tts="S C P, zero four nine?!"),
    CUT(*WIDE), MOVE("guard", 600, 1040, 0.9, wait=False), MOVE("s049", 840, 720, 1.0, wait=False), PAUSE(0.4), FACE("guard", -1),
    N("SCP-049. The *Plague Doctor.* One touch... and you're *dead.*", tts="S C P, zero four nine. The Plague Doctor. One touch... and you're dead."),
    CUT(*FIGHT), EMO("s049", "mean"), MUSIC("battle"),
    S("s049", "I can smell the *Pestilence* on you.", "mean", tts="I can smell the Pestilence on you."),
    # ---- the fight
    EMO("s939", "lunge"), DASH("s939", 40, 150, 0.2), PAUSE(0.12), EMO("s049", "dodge"), DASH("s049", 720, 790, 0.2), SFX("whoosh"), PAUSE(0.5),
    EMO("s939", "swipe"), PAUSE(0.2), HIT("s049"), EMO("s049", "hit"), DASH("s049", 790, 820, 0.2), PAUSE(0.5),
    CUT(*C939), PLACE("s939", 150, "speak"), S("v_guard", "*Doctor!* Help me, *please!*", "normal", tts="Doctor! Help me, please!"),
    CUT(*DOCF), PLACE("s049", 820, "mean"), S("s049", "I do not listen to the *disease.*", "mean", tts="I do not listen to the disease."),
    CUT(*FIGHT), EMO("s939", "roar"), PAUSE(0.2), EMO("s049", "grab"), DASH("s049", 820, 680, 0.18), PAUSE(0.16), HIT("s939"), SFX("magic"),
    EMO("s939", "ko"), SFX("thud"), PAUSE(0.9),
    CUT(*DOCK), EMO("s049", "bow"), S("s049", "Another patient... *cured.*", "bow", tts="Another patient... cured."),
    # ---- now you
    MUSIC("tense"), FACE("s049", 1), EMO("s049", "reach"), S("s049", "Now... let me examine *you.*", "reach", tts="Now... let me examine you."),
    CUT(*GUARDR), EMO("guard", "scared"), FACE("guard", 1), MOVE("guard", 1040, 1450, 0.6, wait=False), PAUSE(0.5), SFX("clang"),
    # ---- the sting: they hunt in packs
    SCENE("site"), PLACE("s939", -999), PLACE("s049", -999), PLACE("guard", 760, "down"), FACE("guard", -1), CUT(*WIDE),
    N("He locked the door. *Safe...*", tts="He locked the door. Safe..."),
    S("v_guard", "Hello? Hang on, I'm *coming!*", "normal", tts="Hello? Hang on, I'm coming!"),
    CUT(*GUARDR), PLACE("guard", 760, "scared"), PAUSE(0.4),
    PLACE("s939b", -340, "normal"), CUT(*WIDE), MOVE("s939b", -340, 120, 1.2, wait=False), SFX("hiss"), PAUSE(0.9), EMO("s939b", "roar"), SFX("roar"),
    N("939s hunt in *packs.*", tts="Nine three nines hunt in packs."),
    N("Would *you* answer the voice? Comment!", tts="Would you answer the voice? Comment!", end_sting=True),
    *END,
]
