# School comedy Short: "He said his dog ate his homework — then the door opened"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "school_homework.mp4"
TITLE = ["HE SAID HIS DOG ATE HIS HOMEWORK", "...then the door opened"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; ZOOM0 = (1.1, 560, 1230)
GAP_SAY = 0.22; GAP_NARR = 0.3
SKIN = (1.0, 0.84, 0.72)

L = leo_summer(300, 1); L["look"].update(desk=True)
E = emma(530, 1); E["look"].update(skin=SKIN, jacket=(1.0, 0.55, 0.72), mittens=SKIN, desk=True, lift=260, scale=0.85)
J = dict(kind="kid", x=150, voice="am_echo", speed=1.12, facing=1, color=(0.85, 0.2, 0.2),
         look=dict(skin=(1.0, 0.82, 0.66), hair=(0.95, 0.78, 0.3), hair_style="short", jacket=(0.88, 0.2, 0.22),
                   pants=(0.2, 0.2, 0.3), mittens=(1.0, 0.82, 0.66), desk=True, lift=260, scale=0.85))
T = dict(kind="kid", x=790, voice="am_eric", speed=1.02, facing=-1, color=(0.3, 0.45, 0.8),
         look=dict(skin=SKIN, hair=(0.35, 0.22, 0.12), hair_style="short", mustache=(0.35, 0.22, 0.12), glasses=True,
                   jacket=(0.45, 0.55, 0.8), tie=(0.85, 0.2, 0.25), collar=(1, 1, 1), pants=(0.35, 0.35, 0.42),
                   mittens=SKIN, shoes=(0.4, 0.25, 0.15), scale=1.12, lift=40))
D = dict(kind="dog", x=1400, voice="am_fenrir", speed=1.0, facing=-1, color=(0.93, 0.74, 0.45))
CAST = {"leo": L, "emma": E, "jake": J, "teacher": T, "pickles": D}

def S(who, text, emo, **kw): return ("say", who, text, dict(emo=emo, **kw))
def N(text, **kw): return ("narr", "narr", text, kw)
def CUT(s, x, y): return ("pause", None, None, {"dur": 0.0, "zoom": (s, x, y), "cut": True})
def EMO(who, emo, dur=0.0, **kw): return ("emo", who, None, dict(emo=emo, dur=dur, **kw))
def PROP(who, item): return ("prop", who, None, {"item": item})
def SFX(name, dur=0.0): return ("sfx", None, None, {"name": name, "dur": dur})
WIDE = (1.1, 560, 1230); LEO = (1.9, 300, 1100); TEACH = (1.8, 790, 1060); EMMA = (2.0, 530, 950); JAKE = (2.0, 160, 960)

SCRIPT = [
    S("teacher", "Homework. On my desk. *Now.*", "hands_hips"),
    CUT(*LEO), EMO("leo", "nervous"),
    S("leo", "My dog... *ate* it.", "nervous"),
    CUT(*JAKE), SFX("laugh"),
    S("jake", "Ooooh! *Busted!*", "point", tts="Oooh! Busted!"),
    CUT(*TEACH),
    S("teacher", "Leo. You don't even *have* a dog.", "hands_hips"),
    CUT(*LEO),
    S("leo", "I got him *yesterday!* His name is *Pickles!*", "nervous"),
    CUT(*EMMA),
    S("emma", "Leo... *really?*", "facepalm"),
    CUT(*WIDE), EMO("emma", "normal"),
    S("teacher", "Nice try. That's *detention.*", "point"),
    SFX("creak"), ("bgswap", None, None, {"bg": "classroom_open"}),
    PROP("pickles", "paper_soggy"),
    ("enter", "pickles", None, {"from": 1150, "to": 640, "dur": 1.4}),
    S("emma", "Is that a... *DOG?!*", "shock"),
    S("pickles", "*WOOF!*", "joy", tts="Woof!"),
    PROP("pickles", None), PROP("teacher", "paper_soggy"),
    CUT(*TEACH),
    S("teacher", "'Leo's homework.' It's... *chewed.*", "hold_shock"),
    CUT(*LEO),
    S("leo", "Told you! *Pickles!*", "joy"),
    CUT(*WIDE),
    S("pickles", "*WOOF WOOF!*", "joy", tts="Woof! Woof!"),
    S("teacher", "Fine. No detention. And Pickles gets... a *gold star.*", "hold"),
    N("Sometimes the truth sounds like the *craziest* excuse."),
    N("*Follow* for a new story every day!"),
    ("end", None, None, {"dur": 2.2}),
]
