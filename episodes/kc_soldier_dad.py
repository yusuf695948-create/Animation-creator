# KIDS-CLUB: "She asked Santa for only one thing — her dad to come home" (military homecoming surprise, no snow)
# Retention recipe: cold open with the payoff, rewind, phone call, giant gift box reveal, funny comeback.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_soldier_dad.mp4"
TITLE = ["SHE ASKED SANTA FOR ONLY ONE THING", "...and it came in a BOX"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; ZOOM0 = (1.15, 560, 1300); BIGCAP = True; START_T = 0.0
GAP_SAY = 0.18; GAP_NARR = 0.22
VOICES = {"narr": ("am_michael", 1.08)}
SK = (1.0, 0.84, 0.72)
CAMO = ((0.36, 0.42, 0.25), (0.52, 0.46, 0.3), (0.25, 0.28, 0.18))
DAD_LOOK = dict(skin=SK, mittens=SK, hair=(0.35, 0.22, 0.12), hair_style="short", cap=(0.42, 0.47, 0.3), jacket=(0.45, 0.5, 0.32),
                camo=CAMO, pants=(0.4, 0.42, 0.3), shoes=(0.25, 0.2, 0.15), scale=1.15)
CAST = {
    "dad": dict(kind="kid", x=-999, voice="am_adam", speed=1.0, facing=-1, look=DAD_LOOK),
    "dadphone": dict(kind="kid", x=-999, voice="am_adam", speed=1.0, facing=1, look={}, offscreen=True),
    "box": dict(kind="object", x=-999, voice="am_adam", look={}, front=True),
    "emma": emma_summer(280, 1),
    "mom": mom_summer(-999, 1, skin=SK, mittens=SK, hair=(0.6, 0.38, 0.18), jacket=(0.3, 0.55, 0.7)),
    "max": max_kid(-999, 1),
}
def DAY(d): return ("year", None, d, {})
WIDE = (1.15, 560, 1300)
SCRIPT = [
    # ---- cold open: the payoff
    PLACE("dad", 780, "joy"), PLACE("box", 780), PROP("box", "big_gift_open"), EMO("emma", "joy"),
    N("She asked Santa for only *ONE* thing..."),
    CUT(1.6, 700, 1250), SFX("boom"),
    N("...and it came in a *BOX.*", tts="...and it came in a box."),
    # ---- rewind
    SFX("rewind"), SCENE("living_room"), DAY("1 WEEK EARLIER"),
    PLACE("dad", -999), PLACE("box", -999), PROP("box", None), PROP("emma", "santa_letter"), EMO("emma", "hold"),
    PLACE("emma", 330), ("pause", None, None, {"dur": 0.0, "zoom": WIDE, "cut": True}),
    CUT(1.6, 340, 1340), S("emma", "Dear Santa... I don't want *toys* this year.", "hold"),
    S("emma", "I just want my *dad* to come home.", "hold_sad"),
    CUT(*WIDE), MOVE("mom", -300, 90, 1.0, wait=False),
    N("Her dad was a *soldier,* far away from home."),
    CUT(1.5, 120, 1300), S("mom", "Sweetie... Dad can't come home this Christmas.", "sad"),
    CUT(1.6, 340, 1340), PROP("emma", "phone_call"), SFX("ring", dur=1.2), EMO("emma", "hold"),
    S("dadphone", "Merry early Christmas, *princess.* I miss you *so* much.", "normal"),
    S("emma", "I miss you *more,* Daddy...", "hold_sad"),
    # ---- Christmas morning
    SCENE("living_room"), DAY("CHRISTMAS MORNING"), PROP("emma", None),
    PLACE("emma", 360, "shock"), PLACE("mom", 150, "happy"), PLACE("max", -999),
    PLACE("box", 780), PROP("box", "big_gift"), PLACE("dad", -999),
    ("pause", None, None, {"dur": 0.0, "zoom": WIDE, "cut": True}),
    S("emma", "Whoa! Why is this box so *BIG?*", "shock", tts="Whoa! Why is this box so big?"),
    CUT(1.5, 250, 1300), S("mom", "Open it and *see.*", "normal"),
    CUT(*WIDE), EMO("emma", "reach"), PAUSE(0.5),
    PLACE("dad", 780, "joy"), PROP("box", "big_gift_open"), SFX("magic"), SFX("applause", offset=0.2),
    S("dad", "*Merry Christmas,* princess!", "joy"),
    CUT(1.6, 340, 1320), S("emma", "*DADDY!!!*", "joy", tts="Daddy!!!"),
    CUT(*WIDE), PROP("box", None), PLACE("box", -999), MOVE("dad", 780, 600, 0.7), EMO("dad", "happy"), EMO("emma", "joy"),
    S("emma", "Santa is *REAL!*", "joy"),
    CUT(1.5, 600, 1250), S("dad", "...Yeah. Santa and *Mom* worked really hard on this one.", "happy"),
    CUT(1.5, 250, 1300), S("mom", "And next year, *no* more boxes. That took *hours.*", "facepalm"),
    CUT(*WIDE), SFX("laugh"), EMO("mom", "joy"),
    N("The best gift isn't under the tree. It's the people *around* it.", end_sting=True),
] + END
