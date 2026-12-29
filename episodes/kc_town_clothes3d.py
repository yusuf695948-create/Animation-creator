# KIDS-CLUB "In this town..." #3b — 3D (owner, Dec 2026: "In this town" in a real TOWN, not inside a game; blocky
# avatar-style characters in 3D, realistic look). OUR OWN blocky characters (three_d/blocky.py, WORLD3D = "town").
# Rule: your clothes show how rich you are. Leo always wears a plain grey shirt; gold-jacket Jake mocks him.
# Jake's golden ball flies over the gold gate of the biggest house in town — "nobody goes in there". Leo walks in:
# the butler says "Welcome home, sir." Moral + comeback ("Dress code: grey shirt").
# Render: python3 cartoon/cartoon.py episodes/kc_town_clothes3d.py --export frames3d/kc_town_clothes3d.json
#         python3 three_d/blocky.py frames3d/kc_town_clothes3d.json frames3d/kc_town_clothes3d 15 540 12 [start end]
#         python3 cartoon/cartoon.py episodes/kc_town_clothes3d.py
import os
OUT = os.environ.get("EP_OUT", "kc_town_clothes3d.mp4")
BG3D = "frames3d/kc_town_clothes3d_60"; WORLD3D = "town"; GATE_X = 2400; BIGCAP = True
TITLE = ["IN THIS TOWN, YOUR CLOTHES", "show how RICH you are"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "day"; ZOOM0 = (1.0, 520, 1250)
VOICES = {"narr": ("am_michael", 1.08)}
GAP_SAY = 0.15; GAP_NARR = 0.2

def c(x, voice, speed=1.08, facing=1): return dict(kind="kid", x=x, voice=voice, speed=speed, facing=facing, look={})
CAST = {"leo": c(150, "am_puck", 1.05, 1), "jake": c(620, "am_fenrir", 1.1, -1), "emma": c(860, "af_bella", 1.1, -1),
        "butler": c(-999, "bm_george", 1.0, -1), "ball": c(-999, "am_adam"), "gate": c(-999, "am_adam")}
SKIN_D, SKIN_L = (0.42, 0.27, 0.17), (0.95, 0.68, 0.5)
GOLD = (1.0, 0.74, 0.2)
# game-avatar look (owner: "the characters don't look like a block game"): body="r6" = flush blocks, small head,
# no separate hands; layered "shaggy" hair. Our own avatars, no real game faces/logos.
CAST3D = {
    "leo": dict(skin=SKIN_D, shirt=(0.56, 0.57, 0.6), pants=(0.22, 0.26, 0.36), shoes=(0.85, 0.85, 0.85), style="shaggy", hair=(0.05, 0.04, 0.03), lane=0.0, body="r6"),
    "jake": dict(skin=SKIN_L, shirt=GOLD, shirt_metal=0.9, shirt_rough=0.3, jacket_open=(0.08, 0.08, 0.09), pants=(0.1, 0.1, 0.12),
                 shoes=GOLD, shoe_stripe=(0.1, 0.1, 0.1), style="shaggy", hair=(0.98, 0.84, 0.35), shades=True, chain=True, lane=0.3, body="r6", long_sleeves=True),
    "emma": dict(skin=SKIN_L, shirt=(1.0, 0.45, 0.72), pants=(0.98, 0.98, 0.98), shoes=(1.0, 0.35, 0.6), style="pigtails", hair=(0.45, 0.26, 0.12),
                 bow=(1, 1, 1), shades=True, lane=0.0, body="r6"),
    "butler": dict(skin=(0.9, 0.66, 0.5), shirt=(0.08, 0.08, 0.1), collar=(1, 1, 1), bowtie=(0.05, 0.05, 0.05), pants=(0.08, 0.08, 0.1),
                   shoes=(0.05, 0.05, 0.05), style="short", hair=(0.42, 0.42, 0.45), mustache=True, scale=1.15, lane=2.6, turn=0, body="r6", long_sleeves=True),
    "ball": dict(type="ball", rgb=GOLD, lane=0.3, lane_to=6.5),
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
def PAUSE(d): return ("pause", None, None, {"dur": d})
def PROP(who, item): return ("prop", who, None, {"item": item})
CLOSE = 2.3; MID = 1.6

SCRIPT = [
    ("music", None, None, {"mode": "normal"}),
    EMO("jake", "smug"), EMO("emma", "smug"),
    FOCUS("leo", "jake", "emma"), ZOOM(1.0, 520, 1250),
    N("In this town, your *clothes* show how *rich* you are.", tts="In this town, your clothes show how rich you are."),
    FOCUS("jake"), ZOOM(CLOSE, 620, 1090),
    S("jake", "Gold jacket. Gold shoes. Gold *everything.*", "smug"),
    FOCUS("leo"), ZOOM(CLOSE, 150, 1090),
    N("Leo always wore the same plain *grey* shirt.", tts="Leo always wore the same plain grey shirt."),
    MOVE("leo", 150, 330, 0.8), FOCUS("leo", "jake"), ZOOM(MID, 470, 1150),
    S("leo", "Hi! Can I play *ball* with you?", "wave"),
    FOCUS("jake"), ZOOM(CLOSE, 620, 1090),
    S("jake", "Ew, a grey shirt! Rich kids *only!*", "mean"), EMO("jake", "laugh", 0.4),
    FOCUS("emma"), ZOOM(CLOSE, 860, 1090),
    S("emma", "He can't even afford *colors!*", "laugh"),
    FOCUS("leo"), ZOOM(CLOSE, 330, 1090), EMO("leo", "sad", 0.7),
    # ---- the golden ball
    FOCUS("jake", "emma"), ZOOM(MID, 740, 1150), PROP("jake", "ball"),
    S("jake", "Watch my *golden* throw!", "throw"),
    PROP("jake", None), PLACE("ball", 650), SFX("whoosh"), FOCUS("ball"), ZOOM(1.0, 1500, 1250),
    MOVE("ball", 650, 2560, 1.5), SFX("thud"), EMO("jake", "shock"),
    FOCUS("jake", "emma"), ZOOM(MID, 740, 1150),
    S("jake", "NO! It went into the *big house!*", "shock"),
    S("emma", "Nobody goes in there. *Nobody.*", "scared"),
    FOCUS("leo"), ZOOM(CLOSE, 330, 1090),
    S("leo", "I'll *get* it.", "determined"),
    FOCUS("leo"), ZOOM(1.2, 1300, 1260), MOVE("jake", 620, 1930, 3.3, wait=False), MOVE("emma", 860, 1620, 3.5, wait=False), MOVE("leo", 330, 2260, 3.0), PAUSE(0.5), ("face", "jake", None, {"f": 1}), ("face", "emma", None, {"f": 1}),
    # ---- the twist
    PLACE("butler", 2470, "normal"), EMO("gate", "open"), SFX("magic"), FOCUS("leo", "butler"), ZOOM(MID, 2360, 1150), ("pause", None, None, {"dur": 1.0}),
    EMO("butler", "bow"), S("butler", "Welcome home, *sir.*", "bow"), SFX("boom"),
    FOCUS("jake", "emma"), ZOOM(MID, 1870, 1150), EMO("emma", "shock"),
    S("jake", "You *LIVE* there?!", "shock", tts="You live there?!"),
    ("face", "leo", None, {"f": -1}), FOCUS("leo"), ZOOM(CLOSE, 2260, 1090), EMO("butler", "normal"),
    S("leo", "Yep. This shirt is just *comfy.*", "happy"),
    FOCUS("leo", "jake", "emma", "butler"), ZOOM(1.0, 1400, 1250),
    EMO("jake", "normal"), EMO("emma", "normal"), EMO("butler", "normal"),
    N("Never judge someone by their *clothes.*", tts="Never judge someone by their clothes."),
    # ---- comeback
    FOCUS("jake"), ZOOM(CLOSE, 1930, 1090),
    S("jake", "So... can I come *in?*", "sorry"),
    FOCUS("leo"), ZOOM(CLOSE, 2260, 1090),
    S("leo", "Sure. Dress code: *grey shirt.*", "point"), SFX("laugh"),
    FOCUS("leo", "jake", "emma", "butler"), ZOOM(1.0, 1400, 1250),
    N("Follow for a new story *every day!*", end_sting=True),
    ("end", None, None, {"dur": 2.0}),
]
