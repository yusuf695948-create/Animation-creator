OUT = "snowman_part1.mp4"
TITLE = ["MY SNOWMAN CAME ALIVE", "...and he needs my help!"]
PART = "PART 1"
NEXT = "FOLLOW FOR PART 2"
BG = "day"
ZOOM0 = (1.2, 560, 1250)
CAST = {
    "emma": dict(kind="kid", x=290, voice="af_sky", speed=1.08, facing=1, color=(0.95, 0.35, 0.6),
                 look=dict(skin=(1.0, 0.85, 0.72), hair=(0.45, 0.25, 0.12), hair_style="pigtails",
                           jacket=(1.0, 0.55, 0.72), pants=(0.35, 0.4, 0.75), mittens=(0.6, 0.45, 0.95))),
    "leo": dict(kind="kid", x=880, voice="am_puck", speed=1.08, facing=-1, color=(0.2, 0.6, 0.35),
                look=dict(skin=(0.62, 0.42, 0.3), beanie=(0.2, 0.65, 0.4), jacket=(1.0, 0.6, 0.15),
                          pants=(0.25, 0.3, 0.45), mittens=(0.2, 0.65, 0.4))),
    "buttons": dict(kind="snowman", x=590, voice="bm_fable", speed=1.0, facing=-1, emo="asleep", color=(0.2, 0.5, 0.95)),
}
SCRIPT = [
    ("narr", "narr", "Emma and Leo built the *best* snowman ever.", {}),
    ("say", "emma", "He needs a name!", {"emo": "joy"}),
    ("say", "leo", "Let's call him... *Buttons!*", {"emo": "happy", "tts": "Let's call him... Buttons!"}),
    ("scene", None, None, {"bg": "night"}),
    ("place", "leo", None, {"x": -999}),
    ("narr", "narr", "That *night*, Emma came to say goodnight.", {}),
    ("say", "emma", "Goodnight, Buttons.", {"emo": "happy"}),
    ("emo", "buttons", None, {"emo": "happy", "sfx": "magic", "dur": 1.0}),
    ("say", "buttons", "Goodnight, Emma!", {"emo": "happy"}),
    ("say", "emma", "You... you can *TALK?!*", {"emo": "shock", "tts": "You... you can talk?!"}),
    ("emo", "emma", None, {"emo": "normal"}),
    ("say", "buttons", "Shh! It's our *secret.* I have one wish...", {"emo": "happy"}),
    ("say", "buttons", "I want to see *Christmas.* Just once.", {"emo": "happy"}),
    ("say", "emma", "That's easy! It's only *25 days* away!", {"emo": "joy", "tts": "That's easy! It's only twenty five days away!"}),
    ("say", "buttons", "But tomorrow will be *warm*... I will *melt.*", {"emo": "sad", "zoom": (1.45, 560, 1280)}),
    ("pause", None, None, {"dur": 0.4, "zoom": (1.7, 330, 1280)}),
    ("say", "emma", "Don't worry, Buttons. I will *save you!*", {"emo": "determined", "end_sting": True}),
    ("end", None, None, {"dur": 3.2}),
]
