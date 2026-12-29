# KIDS-CLUB "In this town..." #4 (owner chose a new 2D one, Dec 2026): a golden bell rings over your head every time you lie.
# Jake brags (DING), Emma's fake compliment (DING) — everyone laughs. Quiet Leo is asked "Are you okay?" — "I'm fine." —
# the bell rings LOUDEST. Twist: the most common lie is "I'm fine". Leo tells the truth (his dog is sick), no bell; friends
# go with him. Comeback: Jake admits he scored zero goals — no bell. Our cartoon style, park, no snow. ("badge", who, "LIE").
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_town_bell.mp4")
TITLE = ["IN THIS TOWN, A BELL RINGS", "every time you LIE"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; BIGCAP = True; START_T = 0.0; MUSIC0 = "normal"
GAP_SAY = 0.12; GAP_NARR = 0.15
VOICES = {"narr": ("am_michael", 1.08)}
CAST = {
    "jake": dict(jake_kid(150, 1), voice="am_fenrir", speed=1.12),
    "emma": dict(emma_summer(400, 1), voice="af_bella", speed=1.1),
    "mia": dict(mia(650, -1), voice="af_heart", speed=1.1),   # summer look below
    "leo": leo_summer(930, -1),
}
m_ = CAST["mia"]["look"]; m_.pop("beanie", None); m_.pop("patch", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", jacket=(0.6, 0.45, 0.95), mittens=m_["skin"])
def LIE(who): return [("badge", who, "LIE", {}), SFX("liebell")]
WIDE = (1.0, 540, 1250); JAKE = (1.8, 150, 1150); EMMA = (1.8, 400, 1150); MIA = (1.8, 650, 1150); LEO = (1.8, 930, 1150)
TWO = (1.45, 790, 1170); GANG = (1.15, 560, 1220)
SCRIPT = [
    # ---- the rule (hook in the first second)
    EMO("leo", "sad"), CUT(*WIDE), *LIE("jake"),
    N("In this town, a golden bell rings over your head every time you *lie.*", tts="In this town, a golden bell rings over your head every time you lie."),
    CUT(*JAKE), S("jake", "I scored *ten goals* yesterday!", "joy", tts="I scored ten goals yesterday!"), PAUSE(0.25), *LIE("jake"), PAUSE(0.4),
    CUT(*EMMA), EMO("emma", "laugh"), SFX("laugh"), S("emma", "Jake... I *love* your new haircut.", "happy", tts="Jake... I love your new haircut."), PAUSE(0.25), *LIE("emma"), PAUSE(0.3),
    CUT(*JAKE), EMO("jake", "shock"), S("jake", "*Hey!*", "shock"), SFX("laugh"),
    # ---- the quiet one
    CUT(*LEO), N("But Leo wasn't laughing.", tts="But Leo wasn't laughing."),
    CUT(*TWO), ("face", "mia", None, {"f": 1}), S("mia", "Leo? Are you *okay?*", "sad", tts="Leo? Are you okay?"),
    CUT(*LEO), S("leo", "Yeah. I'm *fine.*", "sad", tts="Yeah. I'm fine."), PAUSE(0.3), ("badge", "leo", "LIE", {}), SFX("liebell"), SFX("boom"), PAUSE(1.0),
    CUT(*GANG), EMO("jake", "shock"), EMO("emma", "shock"), EMO("mia", "shock"), N("The bell rang *louder* than ever.", tts="The bell rang louder than ever."),
    # ---- the twist
    CUT(*TWO), N("Because the lie people tell the most... is *\"I'm fine.\"*", tts="Because the lie people tell the most... is: I'm fine."),
    CUT(*LEO), EMO("leo", "cry"), S("leo", "My dog is *sick.* I'm really *scared.*", "cry", tts="My dog is sick. I'm really scared."),
    PAUSE(0.4), CUT(*LEO), N("No bell.", tts="No bell."), PAUSE(0.3),
    CUT(*TWO), EMO("mia", "happy"), S("mia", "Then we're coming *with* you.", "happy", tts="Then we're coming with you."), SFX("magic"),
    MOVE("jake", 150, 520, 0.7, wait=False), MOVE("emma", 400, 700, 0.6, wait=False), ("face", "leo", None, {"f": -1}),
    CUT(*GANG), EMO("jake", "happy"), EMO("emma", "happy"), EMO("leo", "happy"), S("emma", "*All* of us.", "happy"),
    # ---- moral + comeback
    CUT(*WIDE), N("It's okay not to be fine. Just say it *out loud.*", tts="It's okay not to be fine. Just say it out loud."),
    CUT(1.8, 520, 1150), S("jake", "Okay... I scored *zero* goals.", "shy", tts="Okay... I scored zero goals."), PAUSE(0.4),
    CUT(*LEO), EMO("leo", "joy"), S("leo", "No bell! *Finally!*", "joy", tts="No bell! Finally!"), SFX("laugh"),
    CUT(1.1, 700, 1250), N("*Follow* for a new story every day!", tts="Follow for a new story every day!", end_sting=True),
    ("end", None, None, {"dur": 2.0}),
]
