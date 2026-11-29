import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_window.mp4"; globals().update(EXTRA)
TITLE = ["HE BROKE HIS NEIGHBOR'S WINDOW...", "and did THIS"]
BG = "day"; ZOOM0 = (1.2, 560, 1250)
CAST = {"leo": leo(580, -1), "emma": emma(860, -1), "joe": joe(-300, 1)}
SCRIPT = [
    ("prop", "leo", None, {"item": "snowball"}),
    ("narr", "narr", "Leo and Emma were having a *snowball fight.*", {}),
    ("say", "leo", "Watch this! *Super throw!*", {"emo": "throw"}),
    ("prop", "leo", None, {"item": None}),
    ("bgswap", None, None, {"bg": "day_broken"}),
    ("emo", "leo", None, {"emo": "shock", "sfx": "crash", "dur": 0.9}),
    ("say", "emma", "That's Mr. Joe's window! *RUN!*", {"emo": "shock", "tts": "That's Mister Joe's window! Run!"}),
    ("say", "leo", "No... running away *isn't right.*", {"emo": "determined"}),
    ("enter", "joe", None, {"from": -300, "to": 250, "dur": 1.1}),
    ("say", "leo", "Mr. Joe... I *broke* your window. I'm really sorry.", {"emo": "sorry", "tts": "Mister Joe... I broke your window. I'm really sorry."}),
    ("say", "joe", "Thank you for telling the *truth,* son.", {"emo": "happy"}),
    ("say", "joe", "Help me fix it, and we're *even.* Deal?", {"emo": "happy"}),
    ("say", "leo", "*Deal!*", {"emo": "joy", "tts": "Deal!"}),
    ("narr", "narr", "Telling the truth takes *courage.* Would *you* have run?", {"end_sting": True}),
] + END
