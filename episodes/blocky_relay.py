# Blocky 3D story: "Nobody wanted the smallest kid on their team — then the relay started"
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from blocky_shoes import CAST3D as _C3, SKIN_L, SKIN_D
OUT = "blocky_relay.mp4"
BG3D = "frames3d/blocky_relay"; BIGCAP = True
TITLE = ["NOBODY PICKED THE SMALLEST KID", "wait for the relay..."]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
FINISH_X = 3250
BG = "day"; ZOOM0 = (1.15, 560, 1250)
VOICES = {"narr": ("am_michael", 1.12)}
GAP_SAY = 0.22; GAP_NARR = 0.25

def c(x, voice, speed=1.1, facing=1): return dict(kind="kid", x=x, voice=voice, speed=speed, facing=facing, look={})
CAST = {"leo": c(250, "am_puck", 1.1, 1), "max": c(470, "am_echo", 1.2, 1), "jake": c(720, "am_adam", 1.12, -1),
        "tyler": c(930, "am_liam", 1.08, -1), "coach": c(-999, "am_onyx", 1.0, -1)}
CAST3D = {
    "leo": dict(_C3["leo"], old_shoes=False, shoes=(1, 1, 1), shoe_stripe=(0.1, 0.65, 0.35), lane=0.0),
    "jake": dict(_C3["jake"], lane=1.5),
    "coach": dict(_C3["coach"], lane=0.8),
    "max": dict(skin=(1.0, 0.84, 0.7), shirt=(0.3, 0.7, 0.95), pants=(0.2, 0.25, 0.4), shoes=(1, 0.5, 0.15), shoe_stripe=(1, 1, 1),
                style="short", hair=(0.95, 0.75, 0.3), scale=0.74, lane=0.0),
    "tyler": dict(skin=(0.62, 0.42, 0.28), shirt=(0.95, 0.55, 0.15), pants=(0.15, 0.15, 0.2), shoes=(1, 1, 1),
                  style="short", hair=(0.08, 0.05, 0.04), scale=1.08, lane=1.5),
}
def N(text, **kw): return ("narr", "narr", text, kw)
def S(who, text, emo, **kw): return ("say", who, text, dict(emo=emo, **kw))
def MOVE(who, a, b, dur, wait=True, delay=0.0): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait, "delay": delay})
def PLACE(who, x, emo=None):
    d = {"x": x}
    if emo: d["emo"] = emo
    return ("place", who, None, d)
def FOCUS(*whos, delay=0.0): return ("focus", None, None, {"who": list(whos), "delay": delay})
def ZOOM(s, x, y, d=0.0): return ("pause", None, None, {"dur": d, "zoom": (s, x, y)})
def SFX(name, dur=0.0, offset=0.0): return ("sfx", None, None, {"name": name, "dur": dur, "offset": offset})
def EMO(who, emo, dur=0.0): return ("emo", who, None, {"emo": emo, "dur": dur})

SCRIPT = [
    FOCUS("leo", "max", "jake", "tyler"),
    N("Picking teams for the *relay race.*"),
    S("jake", "I pick *Tyler!* The fastest kid in school!", "point"),
    S("tyler", "Let's *go!*", "joy"),
    FOCUS("leo", "max"), ZOOM(1.6, 360, 1300),
    S("jake", "Leo gets... the *little* guy. Good luck!", "mean"),
    EMO("jake", "laugh", 0.6),
    S("max", "Sorry, Leo. I'm the *smallest* kid here...", "down"),
    S("leo", "Hey. *Size* doesn't matter. Let's do this.", "happy"),
    # ---- race
    ("scene", None, None, {"bg": "day"}),
    PLACE("leo", 300, "determined"), PLACE("tyler", 300, "determined"),
    PLACE("max", 1900, "determined"), PLACE("jake", 1900, "determined"), PLACE("coach", 80, "normal"),
    FOCUS("leo", "tyler"), ZOOM(1.0, 600, 1250),
    SFX("whistle"), S("coach", "*GO!*", "point", tts="Go!"),
    MOVE("tyler", 300, 1900, 2.0, wait=False), MOVE("leo", 300, 1900, 2.8, wait=False),
    MOVE("jake", 1900, 3650, 3.8, wait=False, delay=2.0), MOVE("max", 1900, 3800, 2.4, wait=False, delay=2.8),
    FOCUS("jake", "max", delay=2.4),
    N("Leo's team was *way* behind..."),
    N("Then Max grabbed the *baton.*"),
    ("pause", None, None, {"dur": 1.0}),
    SFX("applause"), EMO("max", "joy"),
    N("He *flew* past everyone!"),
    PLACE("leo", 3530, "joy"),
    FOCUS("max", "jake", "leo"), ZOOM(1.25, 3650, 1250),
    S("jake", "How is he so *FAST?!*", "shock"),
    S("max", "I'm small... but I'm *fast!*", "joy"),
    S("leo", "Best pick *ever.*", "happy"),
    N("Never judge someone by their *size.*", end_sting=True),
    N("Follow for a new story *every day!*"),
    ("end", None, None, {"dur": 2.2}),
]
