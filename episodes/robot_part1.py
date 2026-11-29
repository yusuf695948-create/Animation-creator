OUT = "robot_teacher_part1.mp4"
TITLE = ["I THINK MY TEACHER", "IS A ROBOT"]
PART = "PART 1"
NEXT = "FOLLOW FOR PART 2"
BG = "classroom"
CAST = {
    "jake": dict(kind="stick", x=260, voice="am_echo", speed=1.08, facing=1, look=dict(cap=(0.2, 0.7, 0.3))),
    "lily": dict(kind="stick", x=580, voice="af_bella", speed=1.08, facing=-1,
                 look=dict(dress=(0.98, 0.75, 0.2), hair=(0.15, 0.1, 0.08), hair_style="ponytail")),
    "bolt": dict(kind="stick", x=1350, voice="am_onyx", speed=0.95, facing=-1,
                 look=dict(shirt=(0.96, 0.96, 0.98), tie=(0.85, 0.15, 0.2), glasses=True,
                           hair=(0.55, 0.55, 0.6), hair_style="flat", antenna=True, tall=1.08)),
}
SCRIPT = [
    ("narr", "narr", "First day of school. The new teacher... Mr. Bolt.", {}),
    ("enter", "bolt", None, {"from": 1350, "to": 880, "dur": 1.2}),
    ("say", "bolt", "Good morning, class. I am a normal human teacher.", {"emo": "normal"}),
    ("say", "jake", "Did he just say... normal human?", {"emo": "whisper"}),
    ("say", "lily", "Jake, stop. He's just weird.", {"emo": "annoyed"}),
    ("say", "bolt", "Today we learn math. Two plus two is...", {"emo": "normal"}),
    ("say", "bolt", "FOUR. BEEP BOOP.", {"emo": "robot", "tts": "Four. Beep. Boop."}),
    ("say", "jake", "He said BEEP BOOP!!!", {"emo": "shock", "tts": "He said beep boop!"}),
    ("say", "lily", "Okay... that was weird.", {"emo": "scared"}),
    ("say", "bolt", "I heard that, Jake.", {"emo": "serious"}),
    ("pause", None, None, {"dur": 0.6, "zoom": (2.0, 860, 1160), "music": False}),
    ("say", "bolt", "Please see me... after class.", {"emo": "robot", "tts": "Please see me... after class.", "sting": True}),
    ("end", None, None, {"dur": 3.2}),
]
