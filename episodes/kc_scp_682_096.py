# KIDS-CLUB fight Short (owner, Dec 2026: "strong SCPs fight", then "bad animation — make it realistic"):
# SCP-682 vs SCP-096 in the realistic 2D look — kinds "lanky" / "reptile" (cartoon/creatures_real.py), dark facility
# "site"/"site_breach", cinematic grade (GRADE), shockwave hit FX (IMPACT_STYLE = "real"), word-by-word subtitles.
# Real fight, no health bars, no gore. Cold open on the first hit -> "5 MINUTES EARLIER" -> breach -> 682 sees 096's face
# -> ROUND 1: 096 wins -> 682 regenerates and ADAPTS (armour) -> ROUND 2: 682 wins -> "Disgusting."
# Both creatures are drawn in OUR style from the SCP Wiki text (CC BY-SA 3.0):
#   SCP-682 "Hard-to-Destroy Reptile" by Dr Gears — https://scp-wiki.wikidot.com/scp-682
#   SCP-096 "The Shy Guy" by Dr Dan — https://scp-wiki.wikidot.com/scp-096
# The YouTube description must credit them and say the video is CC BY-SA 3.0. Never use SCP-173 (its image is not CC).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_682_096.mp4")
TITLE = ["SCP-682 vs SCP-096", "who is REALLY the strongest?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "site_breach"; START_T = 0.0; MUSIC0 = "battle"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True; YEAR_HOLD = 3.0
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_onyx", 1.05)}
CAST = {
    "s096": dict(kind="lanky", x=-999, voice="am_adam", facing=1, look=dict(scale=1.25)),
    "s682": dict(kind="reptile", x=-999, voice="am_fenrir", speed=0.8, facing=-1, look=dict(scale=0.9)),
    "s682a": dict(kind="reptile", x=-999, voice="am_fenrir", speed=0.8, facing=-1, look=dict(scale=0.95, armor=True)),
}
def HIT(who, big=True): return ("impact", None, None, {"who": who, "text": "", "big": big})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
PEAK = {"punch": 0.19, "swing": 0.23, "kick": 0.5}          # 096 attack timing (seconds to contact)
RPEAK = {"punch": 0.26, "swing": 0.24}                       # 682 attack timing
def ATK(att, emo, tgt, big=True, after=0.4, react="hit"):
    pk = (RPEAK if att.startswith("s682") else PEAK)[emo]
    return [EMO(att, emo), PAUSE(pk), HIT(tgt, big), EMO(tgt, react), PAUSE(after)]
FLASH = ("flash", None, None, {})
WIDE = (1.0, 560, 1250); TWO = (1.22, 580, 1300); C096 = (2.0, 250, 880); C096R = (1.45, 260, 1030); C682 = (1.8, 560, 1200)
CKO = (1.5, 560, 1330); LOW = (1.45, 520, 1340)
SCRIPT = [
    # ---- cold open: the first hit
    CUT(*TWO), PLACE("s096", 250, "punch"), PLACE("s682", 1000, "mean"), PAUSE(0.19), HIT("s682"), EMO("s682", "hit"), SFX("scream"),
    N("The two strongest SCPs... broke out at the *SAME* time.", tts="The two strongest S C Ps... broke out at the same time."),
    SFX("rewind"), ("year", None, "5 MINUTES EARLIER", {}),
    # ---- the cells
    SCENE("site"), MUSIC("tense"), PLACE("s096", -999), PLACE("s682", -999), CUT(*WIDE),
    N("Cell 682. The Hard-to-Destroy Reptile. Nothing has *EVER* killed it.", tts="Cell six eighty two. The Hard to Destroy Reptile. Nothing has ever killed it."),
    N("Cell 096. The Shy Guy. *Never* look at his face.", tts="Cell zero nine six. The Shy Guy. Never look at his face."),
    # ---- breach
    FLASH, ("bgswap", None, None, {"bg": "site_breach"}), PLACE("s096", 150, "cover"), BANNER("CONTAINMENT BREACH", 1.1, (1, 0.3, 0.25)),
    SFX("roar"), M("s682", 1400, 1000, 1.3), EMO("s682", "roar"), PAUSE(0.7), EMO("s682", "mean"),
    CUT(*C096), N("096 just wanted to be left *alone...*", tts="Zero nine six just wanted to be left alone..."),
    CUT(*TWO), S("s682", "Pathetic... *creature.*", "mean", tts="Pathetic... creature."),
    EMO("s096", "normal"), PAUSE(0.4),
    CUT(*C682), N("And then... 682 saw his *FACE.*", tts="And then... six eighty two saw his face."),
    FLASH, CUT(*C096R), EMO("s096", "roar"), SFX("scream"), PAUSE(1.2),
    # ---- round 1: 096
    MUSIC("battle"), CUT(*WIDE),
    BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    M("s096", 150, 250, 0.25), CUT(*TWO),
    *ATK("s096", "punch", "s682"), *ATK("s096", "swing", "s682", after=0.3),
    CUT(*LOW), *ATK("s682", "punch", "s096", after=0.3), CUT(*C096R), EMO("s096", "roar"), SFX("scream"), PAUSE(0.4),
    N("096 felt *NO* pain.", tts="Zero nine six felt no pain."),
    CUT(*TWO), *ATK("s096", "punch", "s682", after=0.25), EMO("s096", "angry"), PAUSE(0.2),
    CUT(*WIDE), EMO("s096", "kick"), M("s096", 250, 330, 0.5, wait=False), PAUSE(0.5), HIT("s682"), EMO("s682", "ko"), PAUSE(0.6), M("s096", 330, 250, 0.3, wait=False),
    BANNER("K.O.!", 1.0, (1, 0.25, 0.2)),
    # ---- 682 adapts
    MUSIC("tense"), CUT(*CKO), EMO("s096", "roar"), PAUSE(0.3),
    N("But nothing can kill 682...", tts="But nothing can kill six eighty two..."),
    EMO("s682", "rise"), SFX("growl"), PAUSE(0.8),
    FLASH, PLACE("s682", -999), PLACE("s682a", 1000, "roar"), SFX("roar"), SFX("magic"), PAUSE(1.0),
    CUT(*TWO), BANNER("IT ADAPTED", 1.0, (0.6, 1, 0.5)), EMO("s682a", "mean"),
    # ---- round 2: 682
    MUSIC("battle"), CUT(*WIDE),
    BANNER("ROUND 2", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    CUT(*TWO), *ATK("s096", "punch", "s682a", react="mean", after=0.3), *ATK("s096", "swing", "s682a", react="mean", after=0.3),
    N("096's hits... didn't work *anymore.*", tts="Zero nine six's hits... didn't work anymore."),
    *ATK("s682a", "swing", "s096", after=0.0), M("s096", 250, 170, 0.3, wait=False), PAUSE(0.45),
    CUT(*LOW), *ATK("s682a", "punch", "s096", react="ko", after=0.7),
    CUT(*TWO), EMO("s096", "rise"), PAUSE(0.7), EMO("s096", "roar"), SFX("scream"), PAUSE(0.4),
    EMO("s096", "kick"), M("s096", 170, 280, 0.5, wait=False), PAUSE(0.5), HIT("s682a"), EMO("s096", "hit"), PAUSE(0.35),
    EMO("s682a", "roar"), SFX("roar"), PAUSE(0.6),
    CUT(*WIDE), *ATK("s682a", "punch", "s096", react="ko", after=0.0), M("s096", 280, 130, 0.35, wait=False), PAUSE(0.4), EMO("s682a", "mean"), PAUSE(0.4),
    BANNER("K.O.!", 1.0, (1, 0.25, 0.2)), BANNER("682 WINS", 1.2, (0.6, 1, 0.5)),
    # ---- comeback
    MUSIC("spooky"), CUT(*C682),
    S("s682a", "*Disgusting.*", "mean", tts="Disgusting."),
    CUT(*WIDE), N("Rage is strong... but 682 *ADAPTS.*", tts="Rage is strong... but six eighty two adapts.", end_sting=True),
    N("Who should 682 fight next? *Comment!*", tts="Who should six eighty two fight next? Comment!"),
    *END,
]
