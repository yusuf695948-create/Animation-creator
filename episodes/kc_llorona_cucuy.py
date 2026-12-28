# KIDS-CLUB folklore fight #2 (owner picked "legends fight", Dec 2026): La Llorona vs El Cucuy — two Mexican / Latin
# American folk legends (no author, free to draw). OUR designs, realistic 2D look, no banners, no gore. La Llorona wins.
# Legend facts used:
#   La Llorona ("the Weeping Woman") — a ghost in a white dress with long black hair who wanders by rivers at night,
#     crying for her children. https://en.wikipedia.org/wiki/La_Llorona
#   El Cucuy / El Coco — a bogeyman who hides in the shadows and comes for children who don't go to sleep.
#     https://en.wikipedia.org/wiki/Bogeyman#Latin_America
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_llorona_cucuy.mp4")
TITLE = ["LA LLORONA vs EL CUCUY", "...two legends, one river"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "river"; START_T = 0.0; MUSIC0 = "tense"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
VOICES = {"narr": ("am_michael", 1.0)}
CAST = {
    "cucuy": dict(kind="cucuy", x=-999, voice="am_fenrir", facing=1, front=True, z=3, emo="normal", look=dict(scale=1.45)),
    "llorona": dict(kind="llorona", x=-999, voice="af_heart", facing=-1, front=True, z=2, emo="normal", look=dict(scale=1.1)),
}
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def TR(name, to, dur): return ("track", None, None, {"name": name, "to": to, "dur": dur})
def YEAR(y): return ("year", None, y, {})
WIDE = (0.85, 600, 1180); FIGHT = (0.9, 700, 1150); CU_CU = (1.6, 330, 1080); LL_CU = (1.7, 760, 980); BRIDGE = (1.3, 150, 1250)
SCRIPT = [
    # ---- cold open: the payoff — she is pulling the bogeyman down into the river
    PLACE("llorona", 860, "drag"), FACE("llorona", 1), PLACE("cucuy", 1120, "hit"), FACE("cucuy", -1), TR("sink_cucuy", 200, 0.01),
    CUT(0.9, 860, 1150), SFX("splash"), SFX("wail"),
    N("The *bogeyman* of Mexico... met the one ghost even *he* should fear.", tts="The bogeyman of Mexico... met the one ghost even he should fear."),
    SFX("rewind"), YEAR("10 MINUTES EARLIER"), TR("sink_cucuy", 0, 0.01), PLACE("cucuy", -999, "normal"), PLACE("llorona", -999, "normal"), FACE("cucuy", 1),
    MUSIC("spooky"), CUT(*BRIDGE), PAUSE(0.2),
    # ---- El Cucuy crawls out from under the bridge
    TR("shade_cucuy", 0.0, 0.01), PLACE("cucuy", 80, "normal"), TR("shade_cucuy", 1.0, 0.9), SFX("growl"), PAUSE(0.5),
    N("*El Cucuy.* The monster that comes for kids... who won't go to *sleep.*", tts="El Koo-koo-ee. The monster that comes for kids... who won't go to sleep."),
    CUT(*WIDE), MOVE("cucuy", 80, 330, 2.0, wait=False), PAUSE(0.4), SFX("wail"),
    N("Then he heard someone *crying*... by the river.", tts="Then he heard someone crying... by the river."),
    TR("ghost_llorona", 0.0, 0.01), PLACE("llorona", 760, "normal"), TR("ghost_llorona", 1.0, 1.0), SFX("magic"), PAUSE(0.6),
    CUT(*LL_CU), N("*La Llorona.* The Weeping Woman. Every night she searches the river... and cries.",
                   tts="La Yorona. The Weeping Woman. Every night she searches the river... and cries."),
    CUT(*CU_CU), EMO("cucuy", "roar"), SFX("roar"), PAUSE(0.9), EMO("cucuy", "mean"),
    # ---- the fight (no banners)
    MUSIC("battle"), CUT(*FIGHT),
    EMO("cucuy", "swing"), DASH("cucuy", 330, 520, 0.22), PAUSE(0.23), SFX("whoosh"), EMO("llorona", "hit"), PAUSE(0.4),
    EMO("cucuy", "punch"), PAUSE(0.19), SFX("whoosh"), PAUSE(0.4),
    N("His claws went *right through her.*", tts="His claws went right through her."), EMO("cucuy", "mean"),
    TR("shade_cucuy", 0.0, 0.4), SFX("hiss"), PAUSE(0.5), PLACE("cucuy", 1090, "mean"), FACE("cucuy", -1), TR("shade_cucuy", 1.0, 0.4),
    N("So he melted into the shadows... and struck from *behind.*", tts="So he melted into the shadows... and struck from behind."),
    EMO("cucuy", "swing"), PAUSE(0.23), HIT("llorona"), EMO("llorona", "hit"), DASH("llorona", 760, 700, 0.25), PAUSE(0.5),
    # ---- she turns around
    CUT(*LL_CU), FACE("llorona", 1), EMO("llorona", "reveal"), SFX("boom"), PAUSE(0.9),
    N("Big mistake. She turned around...", tts="Big mistake. She turned around..."),
    CUT(*FIGHT), EMO("llorona", "scream"), SFX("wail"), PAUSE(0.35), HIT("cucuy"), EMO("cucuy", "hit"), DASH("cucuy", 1090, 1150, 0.4), PAUSE(0.9),
    EMO("llorona", "dash"), DASH("llorona", 700, 900, 0.3), PAUSE(0.3), EMO("llorona", "drag"), HIT("cucuy"), EMO("cucuy", "hit"), DASH("cucuy", 1150, 1140, 0.1),
    TR("sink_cucuy", 420, 2.2), SFX("splash"), SFX("growl"),
    N("...and pulled the bogeyman *into the river.*", tts="...and pulled the bogeyman into the river."), PAUSE(0.6),
    # ---- ending + comeback
    MUSIC("spooky"), CUT(*WIDE), EMO("llorona", "normal"), FACE("llorona", -1), PLACE("cucuy", -999), SFX("splash"), PAUSE(0.4),
    N("Even the bogeyman... is afraid of *something.*", tts="Even the bogeyman... is afraid of something."),
    TR("ghost_llorona", 0.0, 2.0), SFX("wail"),
    N("Who should La Llorona fight next? *Comment!*", tts="Who should La Yorona fight next? Comment!", end_sting=True),
    *END,
]
