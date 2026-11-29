OUT = "snowman_part2.mp4"
TITLE = ["MY SNOWMAN CAME ALIVE", "...and he needs my help!"]
PART = "PART 2"
NEXT = "FOLLOW FOR PART 3"
BG = "day"
ZOOM0 = (1.2, 560, 1250)
CAST = {
    "emma": dict(kind="kid", x=290, voice="af_sky", speed=1.08, facing=1, color=(0.95, 0.35, 0.6),
                 look=dict(skin=(1.0, 0.85, 0.72), hair=(0.45, 0.25, 0.12), hair_style="pigtails",
                           jacket=(1.0, 0.55, 0.72), pants=(0.35, 0.4, 0.75), mittens=(0.6, 0.45, 0.95))),
    "leo": dict(kind="kid", x=1350, voice="am_puck", speed=1.08, facing=-1, color=(0.2, 0.6, 0.35),
                look=dict(skin=(0.62, 0.42, 0.3), beanie=(0.2, 0.65, 0.4), jacket=(1.0, 0.6, 0.15),
                          pants=(0.25, 0.3, 0.45), mittens=(0.2, 0.65, 0.4))),
    "buttons": dict(kind="snowman", x=590, voice="bm_fable", speed=1.0, facing=-1, emo="melting", color=(0.2, 0.5, 0.95)),
}
SCRIPT = [
    ("narr", "narr", "Previously: Buttons came alive... but tomorrow will be *warm.*", {}),
    ("narr", "narr", "The next morning, it was *50 degrees.*", {}),
    ("say", "buttons", "Emma... I feel a little... *drippy.*", {"emo": "melting"}),
    ("say", "emma", "Oh no! Leo, we need a *plan!*", {"emo": "shock"}),
    ("enter", "leo", None, {"from": 1350, "to": 880, "dur": 1.0}),
    ("say", "leo", "Easy! We put him in the *freezer!*", {"emo": "happy"}),
    ("say", "emma", "Leo... he's *six feet tall.*", {"emo": "normal"}),
    ("say", "leo", "...Then we need a *bigger* freezer.", {"emo": "normal"}),
    ("say", "buttons", "Friends... my *carrot* is slipping!", {"emo": "melting"}),
    ("pause", None, None, {"dur": 0.3, "zoom": (1.5, 330, 1260)}),
    ("say", "emma", "Wait! I know a place that's cold *all year...*", {"emo": "determined"}),
    ("say", "emma", "The *ice rink!*", {"emo": "joy"}),
    ("pause", None, None, {"dur": 0.2, "zoom": (1.2, 560, 1250)}),
    ("say", "buttons", "Road trip!", {"emo": "melting"}),
    ("pause", None, None, {"dur": 0.3, "zoom": (1.6, 820, 1260)}),
    ("say", "leo", "But it's *three miles* away... and he's melting *fast!*", {"emo": "sad", "end_sting": True}),
    ("end", None, None, {"dur": 3.2}),
]
