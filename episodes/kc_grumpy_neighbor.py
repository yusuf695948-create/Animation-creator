# KIDS-CLUB Christmas (no snow): "The meanest man on our street was secretly leaving gifts at every door"
# Retention recipe: cold open on the reveal, "3 DAYS EARLIER" rewind, twist (he does it for his late wife),
# choice (Emma keeps the secret and helps), comeback line at the end.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_grumpy_neighbor.mp4"
TITLE = ["THE MEANEST MAN ON OUR STREET", "had a SECRET every night"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "street_night"; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
SKH = (1.0, 0.84, 0.74)
HAL = dict(kind="kid", x=-999, voice="am_onyx", speed=0.98, facing=-1, color=(0.5, 0.38, 0.3),
           look=dict(skin=SKH, mittens=SKH, hair=(0.82, 0.82, 0.85), hair_style="bald", mustache=(0.85, 0.85, 0.88),
                     jacket=(0.5, 0.38, 0.3), patch=(0.62, 0.5, 0.4), pants=(0.32, 0.32, 0.36), shoes=(0.25, 0.18, 0.12), scale=1.15))
CAST = {
    "hal": HAL,
    "emma": emma_summer(-999, 1), "elf": emma_summer(-999, 1, party_hat=(0.2, 0.7, 0.35)),
    "jake": jake_kid(-999, 1),
    "g1": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1300)), "g2": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1300)),
    "pile": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1310, scale=0.8)),
}
def DAY(d): return ("year", None, d, {})
SCRIPT = [
    # ---- cold open: caught in the act
    PLACE("hal", 700, "hold_shock"), PROP("hal", "sack"), PLACE("emma", 300, "shock"), CUT(1.25, 500, 1290), SFX("boom"),
    S("emma", "Mr. Hal?! It was *YOU?!*", "shock", tts="Mister Hal?! It was you?!"),
    N("The *meanest* man on our street... was secretly leaving gifts at *every door.*"),
    # ---- rewind
    SFX("rewind"), SCENE("street_day"), DAY("3 DAYS EARLIER"), PROP("hal", None),
    PLACE("hal", 820, "point"), PLACE("emma", 230, "nervous"), PLACE("jake", 450, "nervous"), CUT(1.2, 560, 1300),
    S("hal", "Hey! Get OFF my *lawn!*", "point", tts="Hey! Get off my lawn!"),
    MOVE("emma", 230, 130, 0.4, wait=False), MOVE("jake", 450, 330, 0.4, wait=False),
    CUT(1.7, 330, 1220), S("jake", "He's the grumpiest man in the *WORLD.*", "mean", tts="He's the grumpiest man in the world."),
    # ---- gifts appear
    SFX("whoosh"), DAY("THE NEXT MORNING"), PLACE("hal", -999), PLACE("g1", 105), PROP("g1", "gift"), PLACE("g2", 765), PROP("g2", "gift"),
    PLACE("jake", 330, "hold"), PROP("jake", "gift"), PLACE("emma", 620, "hold"), PROP("emma", "gift"), CUT(1.15, 520, 1300),
    S("jake", "A gift at my door! Who *left* this?", "hold"),
    N("Every night... *more* gifts. *Nobody* knew who."),
    CUT(1.7, 620, 1230), PROP("emma", None), S("emma", "Tonight... I'm going to find *out.*", "determined"),
    # ---- Christmas Eve: the secret
    SFX("whoosh"), SCENE("street_night"), DAY("CHRISTMAS EVE"), PLACE("jake", -999), PLACE("g1", -999), PLACE("g2", -999),
    PLACE("hal", 700, "nervous"), PROP("hal", "sack"), PLACE("emma", 300, "normal"), CUT(1.6, 700, 1200),
    S("hal", "Shh! Don't tell *anyone!*", "nervous"),
    CUT(1.6, 320, 1240), S("emma", "But... *why?*", "normal"),
    CUT(1.6, 700, 1200), S("hal", "My wife Mary did this every Christmas. This is my first one... *without* her.", "sad"),
    CUT(1.6, 320, 1240), S("emma", "Then let me *help.*", "happy"),
    ("flash", None, None, {}), PLACE("emma", -999), PLACE("elf", 300, "joy"), SFX("magic"), CUT(1.2, 500, 1290), EMO("hal", "happy"),
    N("That night, Mr. Hal got a little *elf.*"),
    MOVE("hal", 700, -300, 2.4, wait=False), MOVE("elf", 300, -500, 2.4, wait=False), PAUSE(0.6),
    # ---- Christmas morning
    SFX("whoosh"), SCENE("street_day"), DAY("CHRISTMAS MORNING"), PROP("hal", None),
    PLACE("pile", 435), PROP("pile", "gift_pile"), PLACE("jake", 250, "joy"), PLACE("elf", 600, "happy"), CUT(1.2, 450, 1300),
    S("jake", "So many gifts! It *must* be Santa!", "joy"),
    PLACE("hal", 900, "happy"), CUT(1.7, 880, 1150), PAUSE(0.7),
    CUT(1.7, 260, 1230), S("jake", "Wait... did Mr. Hal just *SMILE?*", "shock", tts="Wait... did Mister Hal just smile?"),
    S("jake", "That's *terrifying.*", "scared"), SFX("laugh"),
    CUT(1.15, 560, 1300),
    N("The kindest hearts don't always *look* kind.", end_sting=True),
] + END
