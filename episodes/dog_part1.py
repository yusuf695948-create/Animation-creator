import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_dog import cast
OUT = "dog_talks_part1.mp4"
TITLE = ["MY DOG CAN TALK...", "BUT ONLY TO ME"]
PART = "PART 1"
BG = "kitchen"
CAST = cast()
SCRIPT = [
    ("narr", "narr", "Sam was eating breakfast. Just a normal Tuesday...", {}),
    ("say", "dog", "Psst. Hey, kid.", {"emo": "sly"}),
    ("say", "sam", "Huh? Who said that?", {"emo": "confused"}),
    ("say", "dog", "Down here. The good boy.", {"emo": "sly"}),
    ("say", "sam", "MOM!!! THE DOG IS TALKING!", {"emo": "shock", "tts": "Mom! The dog is talking!"}),
    ("enter", "mom", None, {"from": 1350, "to": 830, "dur": 1.1}),
    ("say", "mom", "Sam. Eat your cereal.", {"emo": "annoyed"}),
    ("say", "sam", "I'm serious! Say something, Biscuit!", {"emo": "point"}),
    ("say", "dog", "Woof.", {"emo": "innocent", "tts": "Woof!"}),
    ("say", "mom", "See? Totally normal dog.", {"emo": "annoyed"}),
    ("exit", "mom", None, {"from": 830, "to": 1350, "dur": 1.1}),
    ("pause", None, None, {"dur": 0.5, "zoom": (1.6, 560, 1300)}),
    ("say", "dog", "Listen carefully. You have 24 hours.", {"emo": "serious", "tts": "Listen carefully. You have twenty four hours."}),
    ("say", "sam", "24 hours until WHAT?!", {"emo": "shock", "tts": "Twenty four hours until what?"}),
    ("pause", None, None, {"dur": 0.6, "zoom": (2.1, 600, 1340), "music": False}),
    ("say", "dog", "Don't. Trust. Your mom.", {"emo": "evil", "tts": "Don't... trust... your mom.", "sting": True}),
    ("end", None, None, {"dur": 3.2}),
]
