# Shared characters for standalone cartoon stories
def leo(x, facing=1):
    return dict(kind="kid", x=x, voice="am_puck", speed=1.1, facing=facing, color=(0.2, 0.6, 0.35),
                look=dict(skin=(0.62, 0.42, 0.3), beanie=(0.2, 0.65, 0.4), jacket=(1.0, 0.6, 0.15),
                          pants=(0.25, 0.3, 0.45), mittens=(0.2, 0.65, 0.4)))
def emma(x, facing=-1):
    return dict(kind="kid", x=x, voice="af_sky", speed=1.1, facing=facing, color=(0.95, 0.35, 0.6),
                look=dict(skin=(1.0, 0.85, 0.72), hair=(0.45, 0.25, 0.12), hair_style="pigtails",
                          jacket=(1.0, 0.55, 0.72), pants=(0.35, 0.4, 0.75), mittens=(0.6, 0.45, 0.95)))
def mia(x, facing=-1, old_jacket=False):
    jacket = (0.62, 0.5, 0.38) if old_jacket else (0.6, 0.45, 0.95)
    return dict(kind="kid", x=x, voice="af_nova", speed=1.08, facing=facing, color=(0.55, 0.35, 0.9),
                look=dict(skin=(0.85, 0.65, 0.5), beanie=(0.85, 0.2, 0.3), jacket=jacket,
                          pants=(0.3, 0.3, 0.4), mittens=(1.0, 0.85, 0.3),
                          patch=(0.9, 0.35, 0.4) if old_jacket else None))
def joe(x, facing=1):   # grandpa neighbour
    return dict(kind="kid", x=x, voice="am_santa", speed=1.0, facing=facing, color=(0.55, 0.35, 0.2),
                look=dict(skin=(1.0, 0.82, 0.7), hair=(0.85, 0.85, 0.88), hair_style="bald", beard=(0.95, 0.95, 0.97),
                          glasses=True, jacket=(0.35, 0.5, 0.42), pants=(0.45, 0.35, 0.28), mittens=(0.75, 0.3, 0.25),
                          scale=1.12))
def max_(x, facing=1):  # little kid
    return dict(kind="kid", x=x, voice="am_echo", speed=1.15, facing=facing, color=(0.95, 0.5, 0.1),
                look=dict(skin=(1.0, 0.8, 0.65), hair=(0.95, 0.75, 0.3), hair_style="short", jacket=(0.3, 0.7, 0.95),
                          pants=(0.3, 0.3, 0.5), mittens=(1, 0.4, 0.3), scale=0.78))
END = [
    ("narr", "narr", "*Follow* for a new story every day!", {}),
    ("end", None, None, {"dur": 2.5}),
]
EXTRA = dict(PART="", END_TITLE="THE END", NEXT="FOLLOW FOR A NEW STORY")

def leo_summer(x, facing=1):   # Leo without winter clothes (t-shirt, bare hands, short hair)
    skin = (0.62, 0.42, 0.3)
    return dict(kind="kid", x=x, voice="am_puck", speed=1.1, facing=facing, color=(0.2, 0.6, 0.35),
                look=dict(skin=skin, hair=(0.12, 0.08, 0.06), hair_style="short", jacket=(0.2, 0.7, 0.45),
                          collar=(1, 1, 1), pants=(0.25, 0.4, 0.75), mittens=skin, shoes=(0.95, 0.4, 0.3)))
