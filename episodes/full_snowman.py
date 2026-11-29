import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "full_snowman.mp4"; globals().update(EXTRA)
TITLE = ["MY SNOWMAN CAME ALIVE...", "but he was MELTING"]
BG = "day"; ZOOM0 = (1.2, 560, 1250)
CAST = {"emma": emma(290, 1), "leo": leo(880, -1),
        "buttons": dict(kind="snowman", x=590, voice="bm_fable", speed=1.05, facing=-1, emo="asleep", color=(0.2, 0.5, 0.95))}
SCRIPT = [
    ("narr", "narr", "Emma and Leo built the *best* snowman ever.", {}),
    ("say", "leo", "Let's call him... *Buttons!*", {"emo": "happy", "tts": "Let's call him... Buttons!"}),
    ("scene", None, None, {"bg": "night"}),
    ("place", "leo", None, {"x": -999}),
    ("say", "emma", "Goodnight, Buttons.", {"emo": "happy"}),
    ("emo", "buttons", None, {"emo": "happy", "sfx": "magic", "dur": 0.9}),
    ("say", "buttons", "Goodnight, Emma!", {"emo": "happy"}),
    ("say", "emma", "You can *TALK?!*", {"emo": "shock", "tts": "You can talk?!"}),
    ("emo", "emma", None, {"emo": "normal"}),
    ("say", "buttons", "I have one wish... to see *Christmas.*", {"emo": "happy"}),
    ("say", "buttons", "But tomorrow will be *warm.* I'll *melt.*", {"emo": "sad"}),
    ("scene", None, None, {"bg": "day"}),
    ("place", "leo", None, {"x": 880}), ("place", "buttons", None, {"x": 590, "emo": "melting"}),
    ("narr", "narr", "The next morning, it was *50 degrees.*", {}),
    ("say", "buttons", "Friends... my *carrot* is slipping!", {"emo": "melting"}),
    ("say", "leo", "Put him in the *freezer?*", {"emo": "happy"}),
    ("say", "emma", "He's *six feet tall,* Leo! I know... the *ice rink!*", {"emo": "determined"}),
    ("scene", None, None, {"bg": "ice_rink"}),
    ("place", "buttons", None, {"x": 590, "emo": "happy"}), ("place", "emma", None, {"x": 290, "emo": "happy"}),
    ("narr", "narr", "They pulled him *all the way* to the ice rink.", {}),
    ("say", "buttons", "I'm not melting! I feel *brand new!*", {"emo": "joy", "sfx": "magic"}),
    ("say", "emma", "Now you can see *Christmas!*", {"emo": "joy"}),
    ("say", "buttons", "Best friends... *ever.*", {"emo": "happy"}),
    ("narr", "narr", "Real friends *never* give up on you. Would *you* help a friend?", {"end_sting": True}),
] + END
