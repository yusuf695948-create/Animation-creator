# Blocky 3D story: "Everyone laughed at his old shoes — then the race started"
# Render: python3 cartoon/cartoon.py episodes/blocky_shoes.py --export frames3d/blocky_shoes.json
#         python3 three_d/blocky.py frames3d/blocky_shoes.json frames3d/blocky_shoes 15 540 10
#         python3 cartoon/cartoon.py episodes/blocky_shoes.py
OUT = "blocky_shoes.mp4"
BG3D = "frames3d/blocky_shoes"; BIGCAP = True
TITLE = ["THEY LAUGHED AT HIS OLD SHOES", "wait for the race..."]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "day"; ZOOM0 = (1.15, 450, 1250)
VOICES = {"narr": ("am_michael", 1.12)}
GAP_SAY = 0.22; GAP_NARR = 0.25

def c(x, voice, speed=1.08, facing=1): return dict(kind="kid", x=x, voice=voice, speed=speed, facing=facing, look={})
CAST = {"leo": c(250, "am_puck", 1.1, 1), "jake": c(650, "am_echo", 1.12, -1), "coach": c(-999, "am_onyx", 1.0, -1),
        "r1": c(-999, "am_adam"), "r2": c(-999, "am_adam")}
SKIN_D, SKIN_L = (0.45, 0.28, 0.16), (1.0, 0.82, 0.66)
CAST3D = {
    "leo": dict(skin=SKIN_D, shirt=(0.95, 0.95, 0.95), stripe=(0.1, 0.65, 0.35), pants=(0.2, 0.35, 0.7), shoes=(0.5, 0.33, 0.2),
                old_shoes=True, style="cap", cap=(0.1, 0.65, 0.35), hair=(0.05, 0.04, 0.03), lane=0.0),
    "jake": dict(skin=SKIN_L, shirt=(0.9, 0.18, 0.2), pocket=(0.75, 0.12, 0.15), pants=(0.12, 0.12, 0.15), shoes=(0.2, 1.0, 0.4),
                 shoe_stripe=(0.05, 0.05, 0.05), style="spiky", hair=(0.98, 0.82, 0.3), lane=1.5),
    "coach": dict(skin=(0.9, 0.68, 0.5), shirt=(0.45, 0.47, 0.55), stripe=(1, 1, 1), pants=(0.45, 0.47, 0.55), shoes=(0.95, 0.95, 0.95),
                  style="cap", cap=(0.12, 0.2, 0.45), hair=(0.3, 0.2, 0.12), mustache=True, whistle=True, scale=1.15, lane=0.8),
    "r1": dict(skin=(0.78, 0.55, 0.38), shirt=(0.3, 0.55, 0.95), pants=(0.15, 0.15, 0.2), shoes=(1, 1, 1), style="short", hair=(0.1, 0.06, 0.04), lane=3.0),
    "r2": dict(skin=(1.0, 0.85, 0.7), shirt=(1, 0.75, 0.15), pants=(0.3, 0.2, 0.5), shoes=(1, 0.4, 0.6), style="pigtails", hair=(0.55, 0.3, 0.12), lane=2.25),
}

def N(text, **kw): return ("narr", "narr", text, kw)
def S(who, text, emo, **kw): return ("say", who, text, dict(emo=emo, **kw))
def MOVE(who, a, b, dur, wait=True): return ("enter", who, None, {"from": a, "to": b, "dur": dur, "wait": wait})
def PLACE(who, x, emo=None):
    d = {"x": x}
    if emo: d["emo"] = emo
    return ("place", who, None, d)
def FOCUS(*whos): return ("focus", None, None, {"who": list(whos)})
def ZOOM(s, x, y, d=0.0): return ("pause", None, None, {"dur": d, "zoom": (s, x, y)})
def SFX(name, dur=0.0, offset=0.0): return ("sfx", None, None, {"name": name, "dur": dur, "offset": offset})
def EMO(who, emo, dur=0.0): return ("emo", who, None, {"emo": emo, "dur": dur})
def PROP(who, item): return ("prop", who, None, {"item": item})

SCRIPT = [
    ("music", None, None, {"mode": "normal"}),
    FOCUS("leo", "jake"),
    N("Everyone at school had *brand new* sneakers."),
    FOCUS("leo"), ZOOM(3.0, 250, 1540),
    N("Leo had his dad's *old ones.*"),
    FOCUS("leo", "jake"), ZOOM(1.15, 450, 1250),
    S("jake", "Nice shoes, Leo! Did you find them in the *trash?*", "mean"),
    EMO("jake", "laugh", 0.6),
    S("leo", "They were my *dad's.*", "down"),
    EMO("jake", "normal"),
    PLACE("coach", 1400), FOCUS("leo", "jake", "coach"),
    MOVE("coach", 1400, 1050, 1.0),
    SFX("whistle", 0.5),
    S("coach", "Race time! Winner gets the *trophy!*", "happy"),
    # ---- race
    ("scene", None, None, {"bg": "day"}),
    PLACE("leo", 300, "determined"), PLACE("jake", 300, "determined"), PLACE("r1", 300, "determined"), PLACE("r2", 300, "determined"),
    PLACE("coach", 900, "normal"), FOCUS("leo", "jake", "coach"), ZOOM(1.0, 450, 1250),
    S("coach", "Ready... set...", "normal"),
    SFX("whistle"), S("coach", "*GO!*", "point", tts="Go!"),
    FOCUS("leo", "jake"), ZOOM(1.0, 1200, 1250),
    MOVE("r1", 300, 4300, 3.6, wait=False), MOVE("r2", 300, 4100, 3.6, wait=False),
    MOVE("jake", 300, 2300, 2.6, wait=False), MOVE("leo", 300, 2000, 2.6),
    SFX("thud"), EMO("jake", "fallen"),
    S("jake", "OW! My *knee!*", "fallen", tts="Ow! My knee!"),
    MOVE("leo", 2000, 2650, 0.6),
    N("Leo could *win...*"),
    EMO("leo", "normal"),
    MOVE("leo", 2650, 2420, 0.8),
    S("leo", "Come on, Jake. I've *got* you.", "hold"),
    EMO("jake", "hurt"),
    S("jake", "You're *helping* me? After what I *said?*", "sorry"),
    SFX("applause", offset=0.3),
    MOVE("jake", 2300, 3600, 3.0, wait=False), MOVE("leo", 2420, 3850, 3.0),
    N("They finished *last...* but everyone *cheered.*"),
    # ---- trophy
    PLACE("coach", 4150, "hold"), PROP("coach", "trophy"), FOCUS("leo", "jake", "coach"), ZOOM(1.15, 3900, 1250),
    S("coach", "This trophy goes to the *real* winner!", "hold"),
    PROP("coach", None), PROP("leo", "trophy"), EMO("leo", "joy", 0.2), SFX("applause"),
    S("jake", "Leo... your shoes are pretty *awesome.*", "happy"),
    N("It's not the shoes. It's the *heart.*", end_sting=True),
    N("Follow for a new story *every day!*"),
    ("end", None, None, {"dur": 2.2}),
]
