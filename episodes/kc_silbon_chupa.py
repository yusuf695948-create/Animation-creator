# KIDS-CLUB monster fight (owner asked for "El Silbón fighting someone, he's popular now", Dec 2026).
# El Silbón vs the Chupacabra — both are folklore legends (no author, free to draw). OUR designs, realistic 2D look,
# no ROUND/FIGHT/K.O. banners, no gore. Silbón wins: the Chupacabra ends up in his sack.
# Legend facts used (El Silbón, Llanos of Venezuela and Colombia — https://en.wikipedia.org/wiki/El_Silb%C3%B3n):
#   a tall, thin specter in a wide-brimmed hat who carries a sack of his father's bones; he whistles the notes
#   do-re-mi-fa-sol-la-si; when the whistle sounds far away he is close, when it sounds close he is far; in some
#   tellings he grows as tall as the trees.
# Chupacabra (Puerto Rico, 1995 reports — https://en.wikipedia.org/wiki/Chupacabra): reptile-like biped with spines
#   down its back and big red eyes, blamed for attacks on livestock.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_silbon_chupa.mp4")
TITLE = ["EL SILBÓN vs CHUPACABRA", "...only one walked away"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "COMMENT + FOLLOW"
BG = "llanos"; START_T = 0.0; MUSIC0 = "spooky"
GRADE = True; IMPACT_STYLE = "real"; SUBS = True
GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
VOICES = {"narr": ("am_michael", 1.0)}
CAST = {
    "silbon": dict(kind="silbon", x=-999, voice="am_fenrir", facing=-1, front=True, z=2, emo="normal", look=dict(scale=1.3)),
    "chupa": dict(kind="chupa", x=-999, voice="am_fenrir", facing=-1, front=True, z=3, emo="normal", look=dict(scale=1.05)),
}
def HIT(who, fx="", big=True): return ("impact", None, None, {"who": who, "text": fx, "big": big})
def DASH(who, a, b, dur=0.2): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": False, "dash": True})
def FACE(who, f): return ("face", who, None, {"f": f})
def TR(name, to, dur): return ("track", None, None, {"name": name, "to": to, "dur": dur})
def YEAR(y): return ("year", None, y, {})
PEAK = {("silbon", "punch"): 0.19, ("silbon", "swing"): 0.23, ("chupa", "punch"): 0.19, ("chupa", "swing"): 0.23}
def ATK(att, emo, tgt, react="hit", after=0.3, push=None):
    out = [EMO(att, emo), PAUSE(PEAK[(att, emo)]), HIT(tgt), EMO(tgt, react)]
    if push: out.append(DASH(tgt, *push))
    return out + [PAUSE(after)]
WIDE = (0.85, 600, 1180); TWO = (1.1, 820, 1150); CHU = (1.7, 700, 1260); SIL = (1.5, 930, 900)
FIGHT = (1.0, 700, 1150); GIANT = (0.7, 640, 960); SACK = (1.9, 975, 860)
SCRIPT = [
    # ---- cold open: the payoff — a giant Silbón over the Chupacabra
    TR("grow", 1.5, 0.01), PLACE("silbon", 930, "roar"), PLACE("chupa", 470, "hit"), FACE("chupa", 1), CUT(*GIANT),
    SFX("silbon_far"),
    N("If you hear this whistle far away... *run.* He's right behind you.", tts="If you hear this whistle far away... run. He's right behind you."),
    SFX("rewind"), YEAR("10 MINUTES EARLIER"), TR("grow", 1.0, 0.01), PLACE("silbon", -999), MUSIC("tense"),
    PLACE("chupa", 1250, "normal"), FACE("chupa", -1), CUT(*WIDE), MOVE("chupa", 1250, 700, 2.6, wait=False), SFX("hiss"),
    N("The plains of Venezuela. The *Chupacabra* was hunting near a ranch.", tts="The plains of Venezuela. The Chupacabra was hunting near a ranch."),
    CUT(*CHU), EMO("chupa", "roar"), SFX("hiss"), PAUSE(0.9), EMO("chupa", "normal"),
    SFX("silbon_far"), CUT(*WIDE), N("Then it heard a whistle... far, far away."), PAUSE(0.4),
    CUT(*CHU), N("Big mistake. *El Silbón* sounds far away... when he's *right behind you.*",
                 tts="Big mistake. El Silbón sounds far away... when he's right behind you."),
    TR("ghost", 0.0, 0.01), PLACE("silbon", 930, "normal"), TR("ghost", 1.0, 0.7), SFX("boom"), CUT(*TWO), PAUSE(1.0),
    CUT(*SIL), SFX("bones"), N("A giant in a straw hat... with a sack of *bones* on his back.", tts="A giant in a straw hat... with a sack of bones on his back."),
    # ---- the fight (no banners)
    CUT(*FIGHT), FACE("chupa", 1), EMO("chupa", "roar"), SFX("hiss"), MUSIC("battle"), PAUSE(0.5),
    EMO("chupa", "kick"), DASH("chupa", 700, 790, 0.5), PAUSE(0.42), HIT("silbon"), PAUSE(0.45),
    *ATK("silbon", "swing", "chupa", push=(790, 600)),
    EMO("chupa", "lunge"), DASH("chupa", 600, 780, 0.2), PAUSE(0.15), HIT("silbon"), EMO("chupa", "punch"), PAUSE(0.19), HIT("silbon"), PAUSE(0.3),
    N("It bit. It slashed. But you can't hurt something that's already *dead.*", tts="It bit. It slashed. But you can't hurt something that's already dead."),
    *ATK("silbon", "punch", "chupa", push=(780, 440)),
    EMO("silbon", "roar"), SFX("silbon"), TR("grow", 1.5, 1.8), CUT(*GIANT), EMO("chupa", "hit"),
    N("Then El Silbón grew. Taller... and *taller.*", tts="Then El Silbón grew. Taller... and taller."),
    EMO("silbon", "grab"), PAUSE(0.45), SFX("whoosh"), PLACE("chupa", -999), TR("sack", 1.0, 0.1), SFX("bones"), SFX("thud"),
    N("Into the sack it went."), EMO("silbon", "normal"),
    # ---- the ending + comeback
    MUSIC("tense"), TR("grow", 1.0, 0.01), CUT(*SACK), PAUSE(0.3), TR("sackhead", 1.0, 0.3), SFX("hiss"), PAUSE(0.7),
    SFX("thud"), TR("sackhead", 0.0, 0.12), TR("sack", 0.25, 0.3), PAUSE(0.5),
    N("That night, his sack got a little *heavier.*", tts="That night, his sack got a little heavier."),
    SFX("silbon_far"), CUT(*WIDE), TR("ghost", 0.0, 2.0),
    N("Who should El Silbón fight next? *Comment!*", tts="Who should El Silbón fight next? Comment!", end_sting=True),
    *END,
]
