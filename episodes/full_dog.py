import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_dog import cast
OUT = "full_dog.mp4"
TITLE = ["MY DOG SAID: DON'T TRUST MOM...", "and he was RIGHT"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "kitchen"
CAST = cast()
SCRIPT = [
    ("say", "dog", "Psst. Hey, kid.", {"emo": "sly"}),
    ("say", "sam", "Huh? Who said that?", {"emo": "confused"}),
    ("say", "dog", "Down here. The good boy.", {"emo": "sly"}),
    ("say", "sam", "MOM!!! THE DOG IS TALKING!", {"emo": "shock", "tts": "Mom! The dog is talking!"}),
    ("enter", "mom", None, {"from": 1350, "to": 830, "dur": 1.0}),
    ("say", "dog", "Woof.", {"emo": "innocent", "tts": "Woof!"}),
    ("say", "mom", "Totally normal dog, Sam.", {"emo": "annoyed"}),
    ("exit", "mom", None, {"from": 830, "to": 1350, "dur": 1.0}),
    ("pause", None, None, {"dur": 0.3, "zoom": (1.6, 560, 1300)}),
    ("say", "dog", "Listen. Don't trust your mom. She's *hiding* something.", {"emo": "serious"}),
    ("scene", None, None, {"bg": "kitchen_night", "zoom": (1.3, 560, 1250)}),
    ("narr", "narr", "That night...", {}),
    ("enter", "mom", None, {"from": 1350, "to": 870, "dur": 1.0}),
    ("say", "mom", "Yes... tomorrow morning. He suspects *nothing.*", {"emo": "turn_away"}),
    ("exit", "mom", None, {"from": 870, "to": 1350, "dur": 1.0}),
    ("say", "sam", "Biscuit... what is she *planning?!*", {"emo": "scared"}),
    ("scene", None, None, {"bg": "kitchen_party"}),
    ("place", "mom", None, {"x": 830, "emo": "joy"}), ("place", "sam", None, {"x": 330, "emo": "shock"}),
    ("say", "mom", "SURPRISE! Happy birthday, Sam!", {"emo": "joy", "tts": "Surprise! Happy birthday, Sam!"}),
    ("say", "sam", "So THAT'S what you were hiding!", {"emo": "joy", "tts": "So that's what you were hiding!"}),
    ("say", "dog", "Told you. Never trust her... with *secrets.*", {"emo": "sly"}),
    ("say", "mom", "Wait... who said that?", {"emo": "confused"}),
    ("say", "dog", "Woof.", {"emo": "innocent", "tts": "Woof!"}),
    ("narr", "narr", "The best secrets are *surprises.* Follow for a new story every day!", {}),
    ("end", None, None, {"dur": 2.5}),
]
