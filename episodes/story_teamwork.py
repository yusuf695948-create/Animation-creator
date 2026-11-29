import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_teamwork.mp4"; globals().update(EXTRA)
TITLE = ["HE COULDN'T BUILD A SNOWMAN ALONE...", "so they did THIS"]
BG = "day"; ZOOM0 = (1.2, 560, 1250)
CAST = {"max": max_(540, 1), "leo": leo(1400, -1), "emma": emma(-300, 1),
        "snowman": dict(kind="snowman", x=-999, voice="bm_fable", facing=1, emo="asleep")}
SCRIPT = [
    ("prop", "max", None, {"item": "snowball"}),
    ("narr", "narr", "Little Max wanted to build a *snowman.*", {}),
    ("say", "max", "It's too *heavy!* I can't do it...", {"emo": "down"}),
    ("enter", "leo", None, {"from": 1400, "to": 870, "dur": 1.0}),
    ("say", "leo", "Need some *help,* buddy?", {"emo": "happy"}),
    ("enter", "emma", None, {"from": -300, "to": 230, "dur": 1.0}),
    ("say", "emma", "Let's build it *together!*", {"emo": "happy"}),
    ("say", "max", "Really? *Yes!*", {"emo": "joy"}),
    ("scene", None, None, {"bg": "day", "zoom": (1.05, 560, 1220)}),
    ("prop", "max", None, {"item": None}),
    ("place", "snowman", None, {"x": 600}), ("place", "max", None, {"x": 360}),
    ("place", "leo", None, {"x": 880}), ("place", "emma", None, {"x": 110, "emo": "happy"}),
    ("narr", "narr", "*One hour later...*", {}),
    ("say", "max", "We did it! The *best* snowman ever!", {"emo": "joy", "sfx": "magic"}),
    ("say", "leo", "See? Everything is easier with *friends.*", {"emo": "happy"}),
    ("narr", "narr", "*Teamwork* makes everything easier. Who helps *you?*", {"end_sting": True}),
] + END
