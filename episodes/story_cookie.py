import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_cookie.mp4"; globals().update(EXTRA)
TITLE = ["SHE HAD ONLY ONE COOKIE LEFT...", "the next day, THIS happened"]
BG = "day"; ZOOM0 = (1.2, 560, 1250)
CAST = {"mia": mia(300, 1), "emma": emma(820, -1)}
SCRIPT = [
    ("prop", "mia", None, {"item": "cookie"}),
    ("narr", "narr", "Mia had *one cookie* left for lunch.", {}),
    ("say", "emma", "I forgot my lunch... I'm *so* hungry.", {"emo": "down"}),
    ("say", "mia", "Here. Let's *share* it!", {"emo": "hold"}),
    ("prop", "mia", None, {"item": "half_cookie"}), ("prop", "emma", None, {"item": "half_cookie"}),
    ("say", "emma", "Really? Thank you, *Mia!*", {"emo": "joy"}),
    ("scene", None, None, {"bg": "day"}),
    ("prop", "mia", None, {"item": None}), ("prop", "emma", None, {"item": "cookie_box"}),
    ("place", "emma", None, {"x": 820, "emo": "hold"}), ("place", "mia", None, {"x": 300, "emo": "normal"}),
    ("narr", "narr", "The *next day...*", {}),
    ("say", "emma", "Surprise! My mom baked these *for you!*", {"emo": "hold"}),
    ("say", "mia", "A *whole box?!*", {"emo": "shock", "sfx": "magic"}),
    ("prop", "emma", None, {"item": None}), ("prop", "mia", None, {"item": "cookie_box"}),
    ("emo", "mia", None, {"emo": "hold"}), ("emo", "emma", None, {"emo": "happy"}),
    ("narr", "narr", "*Kindness* always comes back. Would *you* share your last cookie?", {"end_sting": True}),
] + END
