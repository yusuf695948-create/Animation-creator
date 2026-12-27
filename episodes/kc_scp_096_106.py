# KIDS-CLUB SCP Short (owner asked for a new SCP video, Dec 2026). New plot — no savior, no slots, no fight banners:
# a guard sees a real photo of SCP-096's face, 096 breaks out to hunt him, and he runs TOWARD the SCP-106 breach
# in Sector C so the two SCPs meet. 096 leaps over him into 106, they fight, 106 drags 096 into the floor. He survives.
# Retention recipe: cold open on the payoff, "10 MINUTES EARLIER", twist, comeback line. Realistic 2D look, no snow.
# Facts used (SCP Wiki): looking at 096's face — even in a photo — makes it come for the viewer anywhere
# (artistic depictions don't count); 106 walks through matter, leaves black corrosion, drags people into its own dimension.
# All creatures are OUR drawings from the SCP Wiki texts (CC BY-SA 3.0). Credit in the YouTube description:
#   SCP-096 by Dr Dan — https://scp-wiki.wikidot.com/scp-096
#   SCP-106 by Dr Gears — https://scp-wiki.wikidot.com/scp-106
# (the site background also shows a "CELL 682" door: SCP-682 by Dr Gears — https://scp-wiki.wikidot.com/scp-682)
# and say the video is licensed CC BY-SA 3.0. Never SCP-173.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_scp_096_106.mp4")
TITLE = ["HE SAW SCP-096'S PHOTO", "...and ran TOWARD SCP-106"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "sectorc_breach"; ZOOM0 = (1.0, 540, 1250); START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 3.0
VOICES = {"narr": ("am_michael", 1.02)}
CAST = {
    "guard": dict(kind="human", x=540, voice="am_puck", speed=1.05, facing=-1, front=True, z=5, emo="scared", look=dict(scale=1.1, drop_x=-999)),
    "s096": dict(kind="lanky", x=150, voice="am_fenrir", facing=1, front=True, z=1, emo="roar", look=dict(scale=1.2)),
    "s106": dict(kind="lanky", x=930, voice="am_fenrir", facing=-1, front=True, z=0, emo="mean", look=dict(scale=1.25, style="old", fx="goo")),
}
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def INS(item, dur=2.2, scale=2.2, dy=-200): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
PEAK = {("s096", "punch"): 0.19, ("s096", "swing"): 0.23, ("s106", "punch"): 0.19, ("s106", "swing"): 0.23}
def ATK(att, emo, tgt, react="hit", after=0.3, push=None):
    out = [EMO(att, emo), PAUSE(PEAK[(att, emo)]), HIT(tgt, "goo" if att == "s106" else ""), EMO(tgt, react)]
    if push: out.append(DASH(tgt, *push))
    return out + [PAUSE(after)]
WIDE = (1.0, 540, 1250); GUARD = (1.6, 540, 1180); C096 = (1.45, 260, 960); C106 = (1.5, 860, 960); FIGHT = (1.15, 640, 1200)
SCRIPT = [
    # ---- cold open: trapped between two SCPs
    CUT(*WIDE), SFX("scream"), SFX("growl"),
    N("Two SCPs are coming for this guard... and he *planned* it.", tts="Two S C Ps are coming for this guard... and he planned it."),
    # ---- rewind
    SFX("rewind"), SCENE("site"), YEAR("10 MINUTES EARLIER"), MUSIC("spooky"),
    PLACE("s096", -999), PLACE("s106", -999), PLACE("guard", -150, "normal"), FACE("guard", 1), CUT(*WIDE),
    MOVE("guard", -150, 520, 2.2, wait=False),
    N("First night at Site-19. He found a *photo* on the floor.", tts="First night at Site nineteen. He found a photo on the floor."),
    CUT(*GUARD), PROP("guard", "photo"), INS("photo096", 2.6), S("guard", "Huh. Who's *this?*", "normal", tts="Huh. Who's this?"),
    N("Don't worry, *you're* safe. Drawings don't count. But he saw a *real* photo.",
      tts="Don't worry, you're safe. Drawings don't count. But he saw a real photo."),
    # ---- 096 wakes up
    ("bgswap", None, None, {"bg": "site_breach"}), PLACE("s096", 170, "cover"), FACE("s096", 1), CUT(*C096), SFX("creak"), PAUSE(0.4),
    EMO("s096", "roar"), SFX("scream"), MUSIC("battle"),
    N("*SCP-096.* See its face, even in a photo... and it will find you. *Anywhere.*",
      tts="S C P, zero nine six. See its face, even in a photo... and it will find you. Anywhere."),
    CUT(*GUARD), PROP("guard", None), EMO("guard", "scared"), S("guard", "Oh no. Oh *no.*", "scared", tts="Oh no. Oh no."),
    SFX("beep"), CUT(*WIDE), EMO("guard", "normal"), MOVE("guard", 520, 1350, 1.2, wait=False),
    N("The radio said *SCP-106* was loose in Sector C... so he ran *toward* it.", tts="The radio said S C P, one oh six was loose in Sector C... so he ran toward it."),
    MOVE("s096", 170, 1400, 0.7, wait=False), SFX("whoosh"), PAUSE(0.4),
    # ---- Sector C: the trap
    SCENE("sectorc_breach"), PLACE("s096", -999), PLACE("s106", 880, "puddle"), PLACE("guard", -150, "normal"), FACE("s106", -1), CUT(*WIDE),
    MOVE("guard", -150, 470, 0.9, wait=False), SFX("splat"), PAUSE(0.5), EMO("s106", "emerge"), SFX("creak"), PAUSE(0.45), EMO("guard", "scared"), PAUSE(0.9),
    CUT(*C106), SFX("growl"), EMO("s106", "mean"), PAUSE(0.3),
    CUT(*WIDE), SFX("scream"), PLACE("s096", -250), FACE("s096", 1), MOVE("s096", -250, 220, 0.6), FACE("guard", -1),
    CUT(*GUARD), S("guard", "*NOW!*", "scared", tts="Now!"), EMO("guard", "fall"),
    CUT(*FIGHT), EMO("s096", "kick"), DASH("s096", 220, 640, 0.5), PAUSE(0.5), HIT("s106"), EMO("s106", "hit"), DASH("s106", 880, 940, 0.2), PAUSE(0.4),
    # ---- the fight (no banners)
    EMO("s106", "roar"), SFX("roar"), PAUSE(0.5),
    *ATK("s106", "swing", "s096", push=(640, 580)),
    EMO("s096", "roar"), SFX("scream"), PAUSE(0.5),
    *ATK("s096", "punch", "s106", push=(940, 980)),
    *ATK("s096", "swing", "s106", after=0.2),
    N("Nothing can stop 096... so 106 didn't *stop* it.", tts="Nothing can stop zero nine six... so one oh six didn't stop it."),
    EMO("s106", "lunge"), DASH("s106", 980, 760, 0.2), PAUSE(0.15), EMO("s106", "grab"), HIT("s096", "goo"), SFX("splat"),
    EMO("s096", "dragged"), EMO("s106", "sink"), SFX("scream"),
    N("He dragged it into his *own dimension.*", tts="He dragged it into his own dimension."), PAUSE(0.4),
    PLACE("s096", -999), PLACE("s106", -999), MUSIC("tense"), CUT(*GUARD), PAUSE(0.4),
    # ---- he survived
    N("He survived the two deadliest SCPs... by making them *meet.*", tts="He survived two of the deadliest S C Ps... by making them meet."),
    EMO("guard", "down"), S("guard", "First night... and I already want a *raise.*", "down", tts="First night... and I already want a raise."),
    CUT(*WIDE), N("Which SCP would *you* run to? Comment!", tts="Which S C P would you run to? Comment!", end_sting=True),
    *END,
]
