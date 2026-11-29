# Complete standalone story (no cliffhanger): problem -> temptation -> right choice -> moral -> CTA
OUT = "wallet_story.mp4"
TITLE = ["HE FOUND $100 IN THE SNOW...", "would YOU give it back?"]
PART = ""
END_TITLE = "THE END"
NEXT = "FOLLOW FOR A NEW STORY"
BG = "day"
ZOOM0 = (1.2, 560, 1250)
CAST = {
    "leo": dict(kind="kid", x=260, voice="am_puck", speed=1.1, facing=1, color=(0.2, 0.6, 0.35),
                look=dict(skin=(0.62, 0.42, 0.3), beanie=(0.2, 0.65, 0.4), jacket=(1.0, 0.6, 0.15),
                          pants=(0.25, 0.3, 0.45), mittens=(0.2, 0.65, 0.4))),
    "emma": dict(kind="kid", x=1400, voice="af_sky", speed=1.1, facing=-1, color=(0.95, 0.35, 0.6),
                 look=dict(skin=(1.0, 0.85, 0.72), hair=(0.45, 0.25, 0.12), hair_style="pigtails",
                           jacket=(1.0, 0.55, 0.72), pants=(0.35, 0.4, 0.75), mittens=(0.6, 0.45, 0.95))),
    "mia": dict(kind="kid", x=1400, voice="af_nova", speed=1.08, facing=-1, color=(0.55, 0.35, 0.9),
                look=dict(skin=(0.85, 0.65, 0.5), beanie=(0.85, 0.2, 0.3), jacket=(0.6, 0.45, 0.95),
                          pants=(0.3, 0.3, 0.4), mittens=(1.0, 0.85, 0.3))),
}
SCRIPT = [
    ("prop", "leo", None, {"item": "wallet"}),
    ("narr", "narr", "Leo found a *wallet* in the snow. Inside... *$100.*", {"tts": "Leo found a wallet in the snow. Inside... one hundred dollars."}),
    ("say", "leo", "Whoa! A *hundred dollars!*", {"emo": "hold_shock"}),
    ("enter", "emma", None, {"from": 1400, "to": 590, "dur": 1.0}),
    ("say", "emma", "Lucky you! Just *keep it!*", {"emo": "happy"}),
    ("say", "leo", "But... someone is *looking* for this.", {"emo": "hold"}),
    ("enter", "mia", None, {"from": 1400, "to": 880, "dur": 1.0}),
    ("say", "mia", "Has anyone seen a *green wallet?*", {"emo": "sad"}),
    ("say", "mia", "It's my money for Mom's *Christmas gift...*", {"emo": "sad"}),
    ("say", "leo", "Is this *yours?*", {"emo": "hold"}),
    ("prop", "leo", None, {"item": None}),
    ("prop", "mia", None, {"item": "wallet"}),
    ("emo", "leo", None, {"emo": "happy"}),
    ("say", "mia", "My wallet! *Thank you* so much!", {"emo": "joy", "sfx": "magic"}),
    ("emo", "mia", None, {"emo": "hold"}),
    ("say", "emma", "Okay... that was *way* better than keeping it.", {"emo": "happy"}),
    ("pause", None, None, {"dur": 0.2, "zoom": (1.25, 560, 1250)}),
    ("narr", "narr", "*Honesty* is the best gift. Would *you* give it back?", {"end_sting": True}),
    ("narr", "narr", "*Follow* for a new story every day!", {}),
    ("end", None, None, {"dur": 2.5}),
]
