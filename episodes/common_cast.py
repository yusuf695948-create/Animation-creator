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

# ---- extra cast for summer / school stories
SKIN_L = (1.0, 0.84, 0.72)
def emma_summer(x, facing=-1, **look):
    e = emma(x, facing); e["look"].update(skin=SKIN_L, jacket=(1.0, 0.55, 0.72), mittens=SKIN_L); e["look"].update(look); return e
def jake_kid(x, facing=1, **look):
    j = dict(kind="kid", x=x, voice="am_echo", speed=1.12, facing=facing, color=(0.85, 0.2, 0.2),
             look=dict(skin=(1.0, 0.82, 0.66), hair=(0.95, 0.78, 0.3), hair_style="short", jacket=(0.88, 0.2, 0.22),
                       pants=(0.2, 0.2, 0.3), mittens=(1.0, 0.82, 0.66)))
    j["look"].update(look); return j
def max_kid(x, facing=1, **look):
    m = max_(x, facing); m["look"].update(mittens=m["look"]["skin"], jacket=(0.3, 0.7, 0.95)); m["look"].update(look); return m
def teacher(x, facing=-1, **look):
    t = dict(kind="kid", x=x, voice="am_eric", speed=1.02, facing=facing, color=(0.3, 0.45, 0.8),
             look=dict(skin=SKIN_L, hair=(0.35, 0.22, 0.12), hair_style="short", mustache=(0.35, 0.22, 0.12), glasses=True,
                       jacket=(0.45, 0.55, 0.8), tie=(0.85, 0.2, 0.25), collar=(1, 1, 1), pants=(0.35, 0.35, 0.42),
                       mittens=SKIN_L, shoes=(0.4, 0.25, 0.15), scale=1.12, lift=40))
    t["look"].update(look); return t
def mom_summer(x, facing=-1, **look):
    m = dict(kind="kid", x=x, voice="af_sarah", speed=1.05, facing=facing, color=(0.2, 0.6, 0.6),
             look=dict(skin=(0.85, 0.62, 0.48), hair=(0.15, 0.1, 0.08), hair_style="bun", jacket=(0.25, 0.65, 0.65),
                       pants=(0.3, 0.3, 0.45), mittens=(0.85, 0.62, 0.48), scale=1.12))
    m["look"].update(look); return m
def vendor(x, facing=-1, **look):
    v = dict(kind="kid", x=x, voice="am_michael", speed=1.05, facing=facing, color=(0.9, 0.4, 0.55),
             look=dict(skin=(0.95, 0.75, 0.6), hair=(0.3, 0.2, 0.12), hair_style="short", cap=(1, 1, 1), apron=(1, 0.85, 0.9),
                       jacket=(1, 0.5, 0.65), pants=(0.3, 0.3, 0.4), mittens=(0.95, 0.75, 0.6), mustache=(0.3, 0.2, 0.12), scale=1.12))
    v["look"].update(look); return v
def ranger(x, facing=-1, **look):
    r = dict(kind="kid", x=x, voice="am_onyx", speed=1.0, facing=facing, color=(0.4, 0.5, 0.25),
             look=dict(skin=(0.8, 0.58, 0.42), hair=(0.15, 0.1, 0.08), hair_style="short", ranger_hat=(0.75, 0.62, 0.38),
                       jacket=(0.45, 0.52, 0.3), badge=True, pants=(0.4, 0.35, 0.25), mittens=(0.8, 0.58, 0.42), scale=1.12))
    r["look"].update(look); return r
def thing(x, item):   # an object lying on the ground (e.g. a dropped ice cream)
    return dict(kind="object", x=x, voice="am_adam", look={})
