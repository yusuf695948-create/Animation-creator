import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_grandpa.mp4"; globals().update(EXTRA)
TITLE = ["HE SPENT EVERY CHRISTMAS ALONE...", "until two kids knocked"]
BG = "night"; ZOOM0 = (1.2, 560, 1250)
CAST = {"joe": joe(250, 1), "emma": emma(1400, -1), "leo": leo(1400, -1)}
SCRIPT = [
    ("narr", "narr", "Every Christmas, old Mr. Joe was *all alone.*", {"tts": "Every Christmas, old Mister Joe was all alone."}),
    ("emo", "joe", None, {"emo": "down"}),
    ("say", "joe", "Another quiet Christmas... just *me.*", {"emo": "down"}),
    ("prop", "emma", None, {"item": "gift"}),
    ("enter", "emma", None, {"from": 1400, "to": 580, "dur": 1.0}),
    ("enter", "leo", None, {"from": 1400, "to": 880, "dur": 0.8}),
    ("say", "emma", "Merry Christmas, Mr. Joe! This is *for you!*", {"emo": "hold"}),
    ("prop", "emma", None, {"item": None}), ("prop", "joe", None, {"item": "gift"}),
    ("emo", "emma", None, {"emo": "happy"}),
    ("say", "joe", "For... me? Nobody gave me a gift in *years.*", {"emo": "hold_shock"}),
    ("say", "leo", "And Mom says you're coming to *dinner* with us!", {"emo": "happy"}),
    ("say", "joe", "Oh... this is the *best* Christmas ever.", {"emo": "joy", "sfx": "magic"}),
    ("narr", "narr", "No one should be *alone* at Christmas. Who could *you* visit?", {"end_sting": True}),
] + END
