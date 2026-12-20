# KIDS-CLUB rescue fight #3 (owner, Dec 2026: "this time the VILLAIN wins", no health bars at the top).
# Both reels spin together -> MUMMY + HERCULES. A boy locked in a museum at night, the mummy comes out first,
# the Hercules STATUE comes to life to protect him, real fight (impacts, ROUND 1 / FIGHT! / K.O. banners, no HUD),
# the mummy WINS — but Hercules holds him off long enough for the boy to escape. No gore; the boy is not harmed.
# Public-domain legends only (Egyptian mummy folklore, Greek myth).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
import kc_slots_vampire as R1
import kc_slots_thor as R3
OUT = "kc_rescue_mummy.mp4"
TITLE = ["WHO'S AFTER YOU?", "...and who SAVES you?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "slots"; ZOOM0 = (1.0, 540, 960); START_T = 0.0; MUSIC0 = "tense"
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_onyx", 1.05)}
CAST = {k: v for k, v in R1.CAST.items() if k.startswith("c_")}
CAST.update({k: v for k, v in R3.CAST.items() if k.startswith("c_")})
HERC_LOOK = dict(R3.CAST["c_herc"]["look"], scale=1.2, pants=(0.55, 0.2, 0.55), shoes=(0.55, 0.38, 0.2), no_blush=True)
STONE = (0.72, 0.72, 0.76)
STONE_LOOK = {k: (STONE if isinstance(v, tuple) and len(v) == 3 else v) for k, v in HERC_LOOK.items()}
MUMMY_LOOK = dict(R1.CAST["c_mummy"]["look"], scale=1.3, pants=(0.85, 0.8, 0.68), shoes=(0.7, 0.65, 0.55), mittens=(0.88, 0.84, 0.72))
CAST["jake"] = jake_kid(-999, 1, jacket=(0.95, 0.55, 0.2)); CAST["jake"]["look"]["scale"] = 0.82
CAST["stone"] = dict(kind="kid", x=-999, voice="am_adam", facing=1, look=STONE_LOOK)
CAST["herc"] = dict(kind="kid", x=-999, voice="am_michael", speed=0.95, facing=1, look=HERC_LOOK)
CAST["mummy"] = dict(kind="kid", x=-999, voice="am_fenrir", speed=0.9, facing=-1, look=MUMMY_LOOK)
SLOT_ROWS = [R1.SLOT_ROWS[0], R3.SLOT_ROWS[1]]          # villains from round 1, legends from round 3
def SPIN(row, to, dur=2.4, start=0.0): return ("spin", None, None, {"row": row, "to": to, "dur": dur, "start": start})
def SPINWAIT(row): return ("spinwait", None, None, {"row": row})
def HIT(who, text="POW!", big=False, dur=0.0): return ("impact", None, None, {"who": who, "text": text, "big": big, "dur": dur})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def Z(s, x, y=1300, cut=False): return ("pause", None, None, {"dur": 0.0, "zoom": (s, x, y), "cut": cut})
SCRIPT = [
    # ---- both reels spin together
    SPIN("top", 2, 2.6, 0.0), SPIN("bot", 1, 4.6, 3.0),
    N("Hunting you tonight..."), SPINWAIT("top"),
    N("...the *MUMMY.*", tts="...the mummy."), SPINWAIT("bot"),
    N("And your hero... *HERCULES.*", tts="And your hero... Hercules."),
    # ---- locked in the museum
    SCENE("museum"), ("vignette", None, None, {}), MUSIC("spooky"),
    PLACE("stone", 240, "hands_hips"), Z(1.0, 540, 1300, cut=True), PLACE("jake", -300, "nervous"), M("jake", -300, 480, 2.2, wait=False),
    N("Jake fell asleep on the school trip... and woke up *locked* in the museum."),
    Z(1.5, 500, 1340, cut=True), S("jake", "Hello? Is anybody *here?*", "scared"),
    # ---- the mummy comes out first
    SFX("creak"), Z(1.5, 850, 1150, cut=True), PAUSE(0.6), ("bgswap", None, None, {"bg": "museum_open"}), SFX("boom"),
    PLACE("mummy", 860, "roar"), SFX("growl"), PAUSE(0.9), EMO("mummy", "mean"),
    Z(1.5, 480, 1340, cut=True), S("jake", "M-mummies *aren't* real!", "scared"),
    Z(1.0, 540, 1300, cut=True), M("mummy", 860, 760, 1.4, wait=False), M("jake", 480, 380, 0.8),
    S("jake", "Somebody... *HELP!*", "shock", tts="Somebody... help!"),
    # ---- the statue comes to life
    Z(1.45, 260, 1240, cut=True), ("flash", None, None, {}), PLACE("stone", -999), PLACE("herc", 240, "angry"), SFX("magic"),
    N("The *statue*... came to *LIFE.*", tts="The statue... came to life."),
    M("herc", 240, 420, 0.6), M("jake", 380, 140, 0.6, wait=False), EMO("herc", "guard"),
    Z(1.5, 430, 1250, cut=True), S("herc", "Stand behind me, child. I am *HERCULES.*", "guard"),
    Z(1.6, 760, 1220, cut=True), EMO("mummy", "roar"), SFX("growl"), PAUSE(0.9), EMO("mummy", "angry"),
    # ---- the fight (no health bars)
    MUSIC("battle"), Z(1.0, 560, 1300, cut=True),
    BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    M("herc", 420, 480, 0.2), EMO("herc", "punch"), HIT("mummy", "WHAM!", big=True), EMO("mummy", "hit"), M("mummy", 760, 830, 0.3), PAUSE(0.25),
    EMO("herc", "kick"), PAUSE(0.15), HIT("mummy", "POW!"), EMO("mummy", "hit"), M("mummy", 830, 880, 0.25), EMO("herc", "angry"), PAUSE(0.35),
    N("But the mummy... didn't even *flinch.*", tts="But the mummy... didn't even flinch."),
    EMO("mummy", "roar"), SFX("growl"), PAUSE(0.5), EMO("mummy", "angry"),
    M("mummy", 880, 760, 0.3), EMO("mummy", "punch"), HIT("herc", "BAM!", big=True), EMO("herc", "hit"), M("herc", 480, 420, 0.25), PAUSE(0.3),
    EMO("mummy", "swing"), HIT("herc", "WHACK!"), EMO("herc", "hit"), M("herc", 420, 380, 0.2), PAUSE(0.35),
    EMO("herc", "angry"), M("herc", 380, 480, 0.25), EMO("herc", "punch"), EMO("mummy", "guard"), HIT("mummy", "BLOCK!", dur=0.1), PAUSE(0.35),
    EMO("herc", "kick"), PAUSE(0.12), HIT("mummy", "CRACK!", big=True), EMO("mummy", "hit"), M("mummy", 760, 840, 0.25), PAUSE(0.3),
    EMO("mummy", "roar"), SFX("growl"), PAUSE(0.5), EMO("mummy", "angry"), M("mummy", 840, 760, 0.3),
    EMO("mummy", "swing"), HIT("herc", "THUD!", big=True), EMO("herc", "ko"), PAUSE(0.9), EMO("herc", "angry"),
    N("Hercules got back *up...*", tts="Hercules got back up..."),
    Z(1.5, 470, 1250, cut=True), S("herc", "RUN, boy! I'll hold him *OFF!*", "guard", tts="Run, boy! I'll hold him off!"),
    Z(1.0, 540, 1300, cut=True), EMO("jake", "scared"), M("jake", 140, -350, 1.2, wait=False),
    EMO("mummy", "punch"), HIT("herc", "SMASH!", big=True), EMO("herc", "hit"), M("herc", 480, 420, 0.25), PAUSE(0.3),
    EMO("mummy", "swing"), HIT("herc", "WHAM!"), EMO("herc", "hit"), PAUSE(0.3),
    M("mummy", 760, 700, 0.2), EMO("mummy", "kick"), PAUSE(0.12), HIT("herc", "KA-POW!", big=True), M("herc", 420, 300, 0.3),
    EMO("herc", "ko"), EMO("mummy", "angry"),
    BANNER("K.O.!", 1.1, (1, 0.25, 0.2)), BANNER("MUMMY WINS", 1.2, (0.95, 0.85, 0.55)),
    MUSIC("spooky"),
    # ---- the boy got away
    Z(1.5, 680, 1220, cut=True), EMO("mummy", "roar"), SFX("growl"), PAUSE(0.9), EMO("mummy", "mean"),
    N("Hercules *lost*... but Jake got *away.*", tts="Hercules lost... but Jake got away."),
    Z(1.0, 540, 1300, cut=True), M("mummy", 700, 1400, 2.0, wait=False), PAUSE(0.3),
    N("Who can beat the *MUMMY?* Comment below!", end_sting=True, tts="Who can beat the mummy? Comment below!"),
    ("end", None, None, {"dur": 2.2}),
]
