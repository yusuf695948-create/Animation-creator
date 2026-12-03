# Weird facts: "If you lived on Neptune, you'd never have a birthday"
# Facts: Neptune's orbit takes ~165 Earth years (164.8); discovered in 1846; first full orbit since discovery completed in 2011.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from steps import *
OUT = "facts_neptune.mp4"
TITLE = ["YOU'D NEVER HAVE A BIRTHDAY", "...if you lived on Neptune"]
PART = ""; END_TITLE = "WEIRD, RIGHT?"; NEXT = "FOLLOW FOR MORE FACTS"
BG = "space"; ZOOM0 = (1.0, 540, 1150); BIGCAP = True
GAP_SAY = 0.25; GAP_NARR = 0.3
VOICES = {"narr": ("am_michael", 1.08)}
PLANET_COLOR = (0.35, 0.55, 0.95); PLANET_AT = (540, 720, 290)
BOB = dict(kind="toon", x=800, voice="am_puck", speed=1.08, facing=-1,
           look=dict(skin=(1.0, 0.85, 0.72), body=(0.25, 0.65, 0.68), pants=(0.25, 0.25, 0.35), hair="short", hair_color=(0.85, 0.42, 0.15), no_shadow=True))
CAST = {"bob": BOB}
def TRACK(name, to, dur, wait=False, delay=0.0): return ("track", None, None, {"name": name, "to": to, "dur": dur, "wait": wait, "delay": delay})
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    TRACK("spin", 1.0, 3.0),
    N("If you lived on *Neptune...* you'd *never* have a birthday."),
    S("bob", "Wait... *what?!*", "shock"),
    SCENE("orbit"), TRACK("earth", 6.0, 6.0), PLACE("bob", 880, "think"),
    N("Earth goes around the Sun in *one year.*"),
    TRACK("nep", 1.0, 9.0), TRACK("years", 165, 9.0),
    N("Neptune? It's *so* far away..."),
    N("One trip around the Sun takes *165 Earth years!*"),
    EMO("bob", "worried"),
    N("Scientists discovered Neptune in *1846.*"),
    N("It finished its first full lap since then... in *2011!*"),
    S("bob", "So on Neptune... I'm not even *one* year old?", "worried_think"),
    N("Nope. You'd have to live *165 years* to turn one!"),
    S("bob", "Okay... I'm staying on *Earth.*", "happy"),
    N("Follow for more *weird* facts!"),
    ("end", None, None, {"dur": 2.2}),
]
