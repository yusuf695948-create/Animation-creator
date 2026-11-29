import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_birthday.mp4"; globals().update(EXTRA)
TITLE = ["NOBODY CAME TO HIS BIRTHDAY...", "until THIS happened"]
BG = "living_room"; ZOOM0 = (1.2, 560, 1250)
CAST = {"leo": leo(540, 1), "emma": emma(1400, -1), "mia": mia(-300, 1)}
SCRIPT = [
    ("prop", "leo", None, {"item": "cake"}), ("prop", "emma", None, {"item": "gift"}),
    ("emo", "leo", None, {"emo": "hold"}),
    ("narr", "narr", "It was Leo's *birthday.* He invited *everyone.*", {}),
    ("emo", "leo", None, {"emo": "hold_sad"}),
    ("narr", "narr", "But nobody came...", {}),
    ("say", "leo", "I guess... *nobody* wants to be my friend.", {"emo": "hold_sad"}),
    ("emo", "leo", None, {"emo": "hold_shock", "sfx": "doorbell", "dur": 1.0}),
    ("enter", "emma", None, {"from": 1400, "to": 840, "dur": 1.0}),
    ("say", "emma", "*Happy birthday,* Leo!", {"emo": "hold"}),
    ("enter", "mia", None, {"from": -300, "to": 240, "dur": 1.0}),
    ("say", "mia", "Sorry we're late! The snow was *crazy!*", {"emo": "happy"}),
    ("say", "leo", "You... you *came!*", {"emo": "joy", "sfx": "magic"}),
    ("say", "emma", "Of course! That's what *friends* do.", {"emo": "hold"}),
    ("narr", "narr", "Sometimes one friend is *all you need.* Who would *you* invite?", {"end_sting": True}),
] + END
