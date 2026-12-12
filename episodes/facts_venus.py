# Weird facts (old cartoon style, Leo): "On Venus, a day is longer than a year"
# Facts (NASA): Venus rotates once every ~243 Earth days (sidereal); it orbits the Sun in ~225 Earth days;
# it rotates retrograde (backwards), so the Sun rises in the west; surface ~900°F (~475°C), the hottest planet.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from steps import *; from common_cast import leo_summer
OUT = "facts_venus.mp4"
TITLE = ["ON THIS PLANET, A DAY IS LONGER", "...than a whole YEAR"]
PART = ""; END_TITLE = "WEIRD, RIGHT?"; NEXT = "FOLLOW FOR MORE FACTS"
BG = "space"; ZOOM0 = (1.0, 540, 1150); BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
VENUS = (0.95, 0.78, 0.45); PLANET_COLOR = VENUS; PLANET_AT = (540, 720, 290)
ORBIT = dict(name="VENUS", r=210, earth_r=330, color=VENUS, unit="DAYS")
CAST = {"leo": leo_summer(860, -1)}
def TRACK(name, to, dur, wait=False, delay=0.0): return ("track", None, None, {"name": name, "to": to, "dur": dur, "wait": wait, "delay": delay})
SCRIPT = [
    EMO("leo", "shock"),
    N("On *Venus,* one day is *longer* than a whole *year.*"),
    S("leo", "Wait... that's *impossible!*", "shock"),
    EMO("leo", "normal"), TRACK("spin", 1.0, 5.0), TRACK("days", 243, 5.0),
    N("Venus spins *super* slowly. One full spin takes *243 Earth days!*"),
    SCENE("orbit"), TRACK("nep", 1.0, 5.5), TRACK("earth", 0.62, 5.5), TRACK("years", 225, 5.5),
    N("But one trip around the Sun takes only *225 days.*"),
    S("leo", "So I'd have a *birthday* before Venus spins even *ONCE?!*", "shock", tts="So I'd have a birthday before Venus spins even once?!"),
    N("*Exactly!*"),
    TRACK("spin", 0, 0.01), TRACK("days", 0, 0.01), SCENE("space"), SFX("boom"),
    N("And Venus spins *backwards.* The Sun rises in the *WEST!*"),
    S("leo", "*Backwards?!*", "shock", tts="Backwards?!"),
    N("It's also the *hottest* planet. About *900 degrees* Fahrenheit!"),
    S("leo", "Slow, super hot, and *backwards?*", "nervous"),
    S("leo", "That's my *dad* on a Monday morning.", "happy"), SFX("laugh"),
    N("Follow for more *weird* facts!"),
    ("end", None, None, {"dur": 2.2}),
]
