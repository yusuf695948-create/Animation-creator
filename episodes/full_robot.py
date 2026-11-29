OUT = "full_robot.mp4"
TITLE = ["I THINK MY TEACHER IS A ROBOT...", "wait for the ending"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"
CAST = {
    "jake": dict(kind="stick", x=260, voice="am_echo", speed=1.1, facing=1, look=dict(cap=(0.2, 0.7, 0.3))),
    "lily": dict(kind="stick", x=580, voice="af_bella", speed=1.1, facing=-1,
                 look=dict(dress=(0.98, 0.75, 0.2), hair=(0.15, 0.1, 0.08), hair_style="ponytail")),
    "bolt": dict(kind="stick", x=1350, voice="am_onyx", speed=0.98, facing=-1,
                 look=dict(shirt=(0.96, 0.96, 0.98), tie=(0.85, 0.15, 0.2), glasses=True,
                           hair=(0.55, 0.55, 0.6), hair_style="flat", antenna=True, tall=1.08)),
}
SCRIPT = [
    ("enter", "bolt", None, {"from": 1350, "to": 880, "dur": 1.1}),
    ("say", "bolt", "Good morning, class. I am a *normal human* teacher.", {"emo": "normal"}),
    ("say", "jake", "Did he just say... normal human?", {"emo": "whisper"}),
    ("say", "lily", "Jake, stop. He's just weird.", {"emo": "annoyed"}),
    ("say", "bolt", "Two plus two is...", {"emo": "normal"}),
    ("say", "bolt", "FOUR. BEEP BOOP.", {"emo": "robot", "tts": "Four. Beep. Boop."}),
    ("say", "jake", "He said BEEP BOOP!!!", {"emo": "shock", "tts": "He said beep boop!"}),
    ("say", "bolt", "Jake. See me... after class.", {"emo": "robot"}),
    ("scene", None, None, {"bg": "classroom"}),
    ("place", "lily", None, {"x": -999}), ("place", "bolt", None, {"x": 760, "emo": "normal"}),
    ("place", "jake", None, {"x": 380, "emo": "scared"}),
    ("narr", "narr", "After class...", {}),
    ("say", "jake", "Please don't turn me into a *robot!*", {"emo": "scared"}),
    ("say", "bolt", "Ha! Jake, it's a *costume.* Tomorrow is the *science fair!*", {"emo": "normal"}),
    ("say", "jake", "Oh! So you're... *not* a robot?", {"emo": "normal"}),
    ("pause", None, None, {"dur": 0.3, "zoom": (1.8, 760, 1150)}),
    ("say", "bolt", "Beep boop. *Probably* not.", {"emo": "robot", "tts": "Beep boop. Probably not."}),
    ("narr", "narr", "Never judge too fast... or *should* you? Follow for a new story every day!", {}),
    ("end", None, None, {"dur": 2.5}),
]
