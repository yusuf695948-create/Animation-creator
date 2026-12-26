# KIDS-CLUB fight Short (owner, Dec 2026: "strong SCPs fight"): SCP-682 vs SCP-096, real fight, no health bars.
# Cold open on the first hit, "5 MINUTES EARLIER": containment breach, 682 sees 096's face, ROUND 1 — 096 wins (K.O.),
# 682 regenerates and ADAPTS (armour), ROUND 2 — 682 wins. Comeback: "Disgusting." No gore.
# Both creatures are drawn in OUR style from the SCP Wiki text (CC BY-SA 3.0):
#   SCP-682 "Hard-to-Destroy Reptile" by Dr Gears — https://scp-wiki.wikidot.com/scp-682
#   SCP-096 "The Shy Guy" by Dr Dan — https://scp-wiki.wikidot.com/scp-096
# The YouTube description must credit them and say the video is CC BY-SA 3.0. Never use SCP-173 (its image is not CC).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_scp_682_096.mp4"
TITLE = ["SCP-682 vs SCP-096", "who is REALLY the strongest?"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "facility_breach"; ZOOM0 = (1.25, 570, 1250); START_T = 0.0; MUSIC0 = "battle"
GAP_SAY = 0.2; GAP_NARR = 0.25; YEAR_HOLD = 3.5
VOICES = {"narr": ("am_onyx", 1.05)}
PALE = (0.93, 0.92, 0.9)
S096 = dict(skin=PALE, mittens=PALE, jacket=PALE, pants=PALE, shoes=PALE, collar=PALE, hair=None, hair_style="none",
            arm_len=1.7, blank_eyes=True, scream=True, no_blush=True, scale=1.3)
CAST = {
    "s096": dict(kind="kid", x=-999, voice="am_adam", facing=1, look=S096),
    "s682": dict(kind="beast", x=-999, voice="am_fenrir", speed=0.85, facing=-1, look=dict(scale=1.05)),
    "s682a": dict(kind="beast", x=-999, voice="am_fenrir", speed=0.85, facing=-1, look=dict(scale=1.12, armor=True)),
}
def HIT(who, text="POW!", big=False, dur=0.0): return ("impact", None, None, {"who": who, "text": text, "big": big, "dur": dur})
def BANNER(text, dur=0.9, color=(1, 0.85, 0.2), wait=True): return ("banner", None, text, {"dur": dur, "color": color, "wait": wait})
def M(who, a, b, dur, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def Z(s, x, y=1250): return CUT(s, x, y)
FLASH = ("flash", None, None, {})
WIDE = (1.12, 560, 1290); C096 = (1.8, 250, 1130); C682 = (2.0, 520, 1150)
SCRIPT = [
    # ---- cold open: the first hit
    PLACE("s096", 330, "punch"), PLACE("s682", 860, "hit"), HIT("s682", "WHAM!", big=True), SFX("scream"),
    N("The two strongest SCPs... broke out at the *SAME* time.", tts="The two strongest S C Ps... broke out at the same time."),
    SFX("rewind"), ("year", None, "5 MINUTES EARLIER", {}),
    # ---- the cells
    SCENE("facility"), MUSIC("tense"), PLACE("s096", -999), PLACE("s682", -999), Z(1.05, 560, 1150),
    N("Cell 682. The Hard-to-Destroy Reptile. Nothing has *EVER* killed it.", tts="Cell six eighty two. The Hard to Destroy Reptile. Nothing has ever killed it."),
    N("Cell 096. The Shy Guy. *Never* look at his face.", tts="Cell zero nine six. The Shy Guy. Never look at his face."),
    # ---- breach
    FLASH, ("bgswap", None, None, {"bg": "facility_breach"}), BANNER("CONTAINMENT BREACH", 1.1, (1, 0.3, 0.25)),
    PLACE("s682", 900, "roar"), PLACE("s096", 230, "cover"), Z(*WIDE), SFX("growl"), PAUSE(1.0), EMO("s682", "mean"),
    Z(*C096), N("096 just wanted to be left *alone...*", tts="Zero nine six just wanted to be left alone..."),
    Z(*WIDE), M("s682", 900, 840, 1.0), S("s682", "Pathetic... *creature.*", "mean"),
    EMO("s096", "normal"), PAUSE(0.5),
    Z(*C682), N("And then... 682 saw his *FACE.*", tts="And then... six eighty two saw his face."),
    FLASH, Z(*C096), EMO("s096", "roar"), SFX("scream"), PAUSE(1.5),
    # ---- round 1: 096
    MUSIC("battle"), Z(*WIDE),
    BANNER("ROUND 1", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    M("s096", 230, 330, 0.2), EMO("s096", "punch"), HIT("s682", "WHAM!", big=True), EMO("s682", "hit"), PAUSE(0.35),
    EMO("s096", "swing"), HIT("s682", "POW!"), EMO("s682", "hit"), PAUSE(0.35),
    EMO("s682", "punch"), HIT("s096", "CHOMP!", big=True), EMO("s096", "hit"), PAUSE(0.4), EMO("s096", "roar"), SFX("scream"),
    N("096 felt *NO* pain.", tts="Zero nine six felt no pain."),
    EMO("s096", "punch"), HIT("s682", "SMASH!", big=True), EMO("s682", "hit"), PAUSE(0.3),
    EMO("s096", "swing"), HIT("s682", "KA-POW!", big=True), EMO("s682", "ko"), EMO("s096", "roar"), PAUSE(0.4),
    BANNER("K.O.!", 1.0, (1, 0.25, 0.2)),
    # ---- 682 adapts
    MUSIC("tense"), Z(1.5, 640, 1250), PAUSE(0.4),
    N("But nothing can kill 682...", tts="But nothing can kill six eighty two..."),
    FLASH, PLACE("s682", -999), PLACE("s682a", 860, "roar"), SFX("magic"), SFX("growl"), PAUSE(0.9),
    BANNER("IT ADAPTED", 1.0, (0.6, 1, 0.5)), EMO("s682a", "angry"),
    # ---- round 2: 682
    MUSIC("battle"), Z(*WIDE),
    BANNER("ROUND 2", 0.8, (1, 1, 1)), BANNER("FIGHT!", 0.7, (1, 0.3, 0.2)),
    EMO("s096", "punch"), HIT("s682a", "CLANG!", big=True), PAUSE(0.35),
    EMO("s096", "swing"), HIT("s682a", "CLANG!"), PAUSE(0.35),
    N("096's hits... didn't work *anymore.*", tts="Zero nine six's hits... didn't work anymore."),
    EMO("s682a", "swing"), HIT("s096", "WHACK!", big=True), EMO("s096", "hit"), M("s096", 330, 250, 0.25), PAUSE(0.35),
    EMO("s682a", "punch"), HIT("s096", "BOOM!", big=True), EMO("s096", "ko"), PAUSE(0.8),
    EMO("s096", "roar"), SFX("scream"), M("s096", 250, 330, 0.25), EMO("s096", "punch"), HIT("s682a", "CLANG!"), PAUSE(0.3),
    EMO("s682a", "roar"), SFX("growl"), PAUSE(0.5),
    EMO("s682a", "punch"), HIT("s096", "KA-BOOM!", big=True), M("s096", 330, 180, 0.3), EMO("s096", "ko"), EMO("s682a", "angry"),
    BANNER("K.O.!", 1.0, (1, 0.25, 0.2)), BANNER("682 WINS", 1.2, (0.6, 1, 0.5)),
    # ---- comeback
    MUSIC("spooky"), Z(*C682), EMO("s682a", "mean"),
    S("s682a", "*Disgusting.*", "mean", tts="Disgusting."),
    Z(*WIDE), N("Rage is strong... but 682 *ADAPTS.*", tts="Rage is strong... but six eighty two adapts.", end_sting=True),
    N("Who should 682 fight next? *Comment!*", tts="Who should six eighty two fight next? Comment!"),
    *END,
]
