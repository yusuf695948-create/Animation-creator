import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *
OUT = "story_jacket.mp4"; globals().update(EXTRA)
TITLE = ["HE LAUGHED AT HER OLD JACKET...", "then she told him why"]
BG = "day"; ZOOM0 = (1.2, 560, 1250)
CAST = {"mia": mia(300, 1, old_jacket=True), "leo": leo(820, -1)}
SCRIPT = [
    ("narr", "narr", "Mia wore the *same old jacket* every single day.", {}),
    ("say", "leo", "Ha! Is that jacket from the *1800s?*", {"emo": "mean", "tts": "Ha! Is that jacket from the eighteen hundreds?"}),
    ("say", "mia", "My grandma *made* it for me...", {"emo": "down"}),
    ("say", "mia", "It's the *last gift* she ever gave me.", {"emo": "sad"}),
    ("say", "leo", "Oh... Mia, I didn't know. I'm *so sorry.*", {"emo": "sorry"}),
    ("emo", "mia", None, {"emo": "normal"}),
    ("say", "leo", "Honestly? It's the *coolest* jacket here.", {"emo": "happy"}),
    ("say", "mia", "Thanks, Leo. That means a *lot.*", {"emo": "joy"}),
    ("narr", "narr", "You never know someone's *story.* Be *kind* first. Would *you* say sorry?", {"end_sting": True}),
] + END
