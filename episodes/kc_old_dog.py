# KIDS-CLUB: "Nobody wanted the oldest dog at the shelter — until one kid asked for him for Christmas"
# Built from the channel's best performer ("Lost puppy story") + the retention recipe (cold open, rewind, twist,
# funny comeback) + the season (indoor Christmas, no snow).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_old_dog.mp4"
TITLE = ["NOBODY WANTED THE OLDEST DOG", "...until one kid asked for him"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; ZOOM0 = (1.15, 560, 1300); BIGCAP = True; START_T = 0.0
GAP_SAY = 0.18; GAP_NARR = 0.22
VOICES = {"narr": ("am_michael", 1.08)}
SKL = (0.62, 0.42, 0.3)
CAST = {
    "pepper": dict(kind="dog", x=760, voice="am_fenrir", speed=0.85, facing=-1, color=(0.6, 0.45, 0.32), ear=(0.38, 0.26, 0.18), old=True),
    "bars": dict(kind="object", x=-999, voice="am_adam", look={}, front=True),
    "plate": dict(kind="object", x=-999, voice="am_adam", look={}, front=True),
    "leo": leo_summer(330, 1),
    "mom": mom_summer(-999, 1, skin=SKL, mittens=SKL, jacket=(0.55, 0.3, 0.55)),
    "worker": mom_summer(-999, -1, skin=(1.0, 0.84, 0.72), mittens=(1.0, 0.84, 0.72), hair=(0.85, 0.6, 0.3), jacket=(0.3, 0.6, 0.5), apron=(0.95, 0.95, 0.9)),
    "jake": jake_kid(-999, -1),
}
CAST["worker"]["voice"] = "af_kore"
def DAY(d): return ("year", None, d, {})
WIDE = (1.15, 560, 1300)
SCRIPT = [
    # ---- cold open: Christmas morning, the payoff
    PROP("pepper", "xmas_bow"), EMO("pepper", "joy"), EMO("leo", "joy"),
    N("Nobody wanted the *oldest* dog at the shelter..."),
    CUT(1.5, 640, 1350), SFX("boom"),
    N("...until ONE kid asked for him for *Christmas.*", tts="...until one kid asked for him for Christmas."),
    # ---- rewind: the shelter
    SFX("rewind"), SCENE("shelter"), DAY("2 WEEKS EARLIER"),
    PROP("pepper", None), EMO("pepper", "sad"), EMO("leo", "normal"),
    PLACE("bars", 620), PROP("bars", "kennel_bars"), PLACE("pepper", 640), PLACE("leo", 210), PLACE("worker", 960, "normal"),
    ("pause", None, None, {"dur": 0.0, "zoom": WIDE, "cut": True}),
    CUT(1.6, 900, 1280), S("worker", "Puppies go home in a day. Pepper's been here *three years.*", "sad"),
    CUT(*WIDE), MOVE("worker", 960, 1450, 1.0, wait=False), MOVE("jake", 1450, 940, 1.0),
    S("jake", "Ew, he's *OLD.* I want a cute *PUPPY!*", "mean", tts="Ew, he's old. I want a cute puppy!"),
    MOVE("jake", 940, 1450, 0.9, wait=False),
    CUT(1.7, 600, 1420), EMO("pepper", "paw"),
    N("Pepper put his paw on the bars... like he was saying *please.*"),
    CUT(1.6, 300, 1350), S("leo", "Hi, Pepper. Nobody ever picks *you,* huh?", "sad"),
    CUT(1.7, 600, 1420), S("pepper", "...woof.", "sad", tts="woof."),
    # ---- the ask
    CUT(*WIDE), MOVE("leo", 210, 330, 0.6, wait=False), MOVE("mom", -300, 80, 1.0, wait=False), EMO("leo", "normal"),
    S("mom", "Sweetie, what do you want for *Christmas?*", "happy"),
    CUT(1.6, 340, 1350), S("leo", "Mom... no toys this year. I want *Pepper.*", "determined"),
    CUT(1.5, 110, 1300), S("mom", "Honey, he's *very* old. He can't run or play much.", "sad"),
    CUT(1.6, 340, 1350), S("leo", "Then I'll just *sit* with him. Nobody should spend Christmas in a *cage.*", "hold_sad"),
    # ---- Christmas morning
    SCENE("living_room"), DAY("CHRISTMAS MORNING"), PROP("bars", None), PLACE("bars", -999),
    PLACE("pepper", 760), PROP("pepper", "xmas_bow"), EMO("pepper", "joy"),
    PLACE("leo", 360, "joy"), PLACE("mom", 100, "happy"), PLACE("plate", 570), PROP("plate", "cookie_plate"),
    ("pause", None, None, {"dur": 0.0, "zoom": WIDE, "cut": True}),
    S("leo", "*MERRY CHRISTMAS,* PEPPER!", "joy", tts="Merry Christmas, Pepper!"), SFX("magic"),
    S("pepper", "*WOOF! WOOF!*", "joy", tts="Woof! Woof!"),
    PROP("plate", "cookie_plate_empty"),
    CUT(1.5, 130, 1300), S("mom", "Wait... who ate Santa's *cookies?*", "shock"),
    CUT(1.7, 650, 1420), EMO("pepper", "normal"), S("pepper", "...woof.", "normal", tts="woof."),
    CUT(*WIDE), SFX("laugh"), EMO("leo", "joy"), EMO("mom", "joy"),
    N("Old dogs have the *biggest* hearts. Would *YOU* adopt one?", end_sting=True),
] + END
