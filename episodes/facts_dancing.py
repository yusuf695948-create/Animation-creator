# Weird history: "In 1518, a whole town couldn't stop dancing" (the dancing plague of Strasbourg)
# Facts: began in July 1518 in Strasbourg when a woman (Frau Troffea) started dancing in the street; others joined over
# the following weeks (estimates range from dozens to ~400); authorities thought more dancing would cure it, opened halls,
# built a stage and hired musicians, which made it worse; the cause is still debated.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from steps import *
OUT = "facts_dancing.mp4"
TITLE = ["IN 1518, A WHOLE TOWN", "couldn't STOP dancing"]
PART = ""; END_TITLE = "WEIRD, RIGHT?"; NEXT = "FOLLOW FOR MORE FACTS"
BG = "town_old"; ZOOM0 = (1.1, 540, 1250); MUSIC0 = "comedy"
GAP_SAY = 0.25; GAP_NARR = 0.3
VOICES = {"narr": ("am_michael", 1.08)}
SK = (1.0, 0.85, 0.72)
def P(x, voice, facing, **look):
    lk = dict(skin=SK, mittens=SK, shoes=(0.35, 0.22, 0.15)); lk.update(look)
    return dict(kind="kid", x=x, voice=voice, speed=1.08, facing=facing, look=lk)
CAST = {
    "frau": P(330, "af_sarah", 1, hair=(0.45, 0.28, 0.15), hair_style="bun", jacket=(0.75, 0.3, 0.3), apron=(0.97, 0.95, 0.9), pants=(0.35, 0.25, 0.2)),
    "hans": P(800, "am_echo", -1, hair=(0.35, 0.22, 0.12), hair_style="short", jacket=(0.5, 0.38, 0.25), pants=(0.3, 0.28, 0.25), mustache=(0.35, 0.22, 0.12), scale=1.05),
    "greta": P(-300, "af_bella", 1, hair=(0.85, 0.6, 0.25), hair_style="pigtails", jacket=(0.35, 0.5, 0.75), apron=(0.97, 0.95, 0.9), pants=(0.3, 0.3, 0.45)),
    "mayor": P(-300, "bm_george", -1, hair=(0.7, 0.7, 0.72), hair_style="bald", beard=(0.85, 0.85, 0.87), glasses=True, jacket=(0.4, 0.25, 0.5), chain=True, pants=(0.2, 0.2, 0.25), scale=1.1),
}
def TRACK(name, to, dur=0.01): return ("track", None, None, {"name": name, "to": to, "dur": dur})
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    YEAR("JULY 1518"),
    N("Strasbourg, *1518.* A woman stepped into the street..."),
    EMO("frau", "dance"), SFX("whoosh"),
    N("...and started *dancing.*"),
    S("hans", "Uh... ma'am? Are you *okay?*", "shock"),
    S("frau", "I... can't... *STOP!*", "dance_shock", tts="I... can't... stop!"),
    YEAR("DAY 4"), ZOOM(1.25, 450, 1300),
    N("She danced for *days.* Then... others *joined.*"),
    EMO("hans", "dance_shock"),
    S("hans", "Why are my *feet* moving?!", "dance_shock"),
    MOVE("greta", -300, 110, 1.0, wait=False), EMO("greta", "dance"),
    YEAR("WEEK 2"), ZOOM(1.1, 540, 1250),
    N("Within weeks, *dozens* of people were dancing."),
    MOVE("mayor", 1400, 900, 1.2), PLACE("hans", 610),
    S("mayor", "I know the cure! They need *MORE* dancing!", "point"),
    TRACK("stage", 1), SFX("magic"),
    N("The town leaders actually built a *stage...* and hired *musicians!*"),
    N("It did *not* help."),
    EMO("mayor", "dance_worried"),
    S("mayor", "Okay... the music was a *bad* idea!", "dance_worried"),
    N("Some say *hundreds* joined in. And nobody knows *exactly* why."),
    N("Follow for more *weird* history!"),
    ("end", None, None, {"dur": 2.2}),
]
