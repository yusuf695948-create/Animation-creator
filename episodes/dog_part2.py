import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_dog import cast
OUT = "dog_talks_part2.mp4"
TITLE = ["MY DOG CAN TALK...", "BUT ONLY TO ME"]
PART = "PART 2"
NEXT = "FOLLOW FOR PART 3"
BG = "kitchen_night"
CAST = cast()
SCRIPT = [
    ("narr", "narr", "Previously: Biscuit warned Sam... don't trust your mom.", {}),
    ("narr", "narr", "That night...", {}),
    ("say", "sam", "Biscuit! What do you know about Mom?", {"emo": "whisper"}),
    ("say", "dog", "Shh! She's coming.", {"emo": "serious"}),
    ("enter", "mom", None, {"from": 1350, "to": 870, "dur": 1.1}),
    ("say", "mom", "Yes... he doesn't suspect a thing.", {"emo": "turn_away"}),
    ("say", "sam", "Suspect WHAT?!", {"emo": "scared", "tts": "Suspect what?"}),
    ("say", "mom", "The dog? Oh, the dog knows everything.", {"emo": "turn_away"}),
    ("say", "mom", "Tomorrow it happens. Tonight... I check the garage.", {"emo": "turn_away"}),
    ("exit", "mom", None, {"from": 870, "to": 1350, "dur": 1.1}),
    ("say", "dog", "The garage. We go. Right now.", {"emo": "serious"}),
    ("say", "sam", "At MIDNIGHT?! Are you crazy?!", {"emo": "shock", "tts": "At midnight? Are you crazy?"}),
    ("pause", None, None, {"dur": 0.6, "zoom": (2.1, 600, 1340), "music": False}),
    ("say", "dog", "Whatever is in that garage... it's been waiting for YOU.", {"emo": "evil", "tts": "Whatever is in that garage... it has been waiting... for you.", "sting": True}),
    ("end", None, None, {"dur": 3.2}),
]
