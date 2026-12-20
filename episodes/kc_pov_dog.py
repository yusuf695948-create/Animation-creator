# KIDS-CLUB POV (indoors, no snow): "POV: you're the family dog on Christmas Eve"
# First person as Biscuit the dog: paws at the bottom (POV_LOOK paw=True), everyone looks at the viewer (LOOKCAM),
# the narrator is the dog. Twist: he ate Santa's cookies so his sad kid would believe again. Comeback about dog hair.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_pov_dog.mp4"
TITLE = ["POV: YOU'RE THE FAMILY DOG", "...on Christmas Eve"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0; LOOKCAM = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_liam", 1.08)}
POV_LOOK = dict(sleeve=(0.93, 0.74, 0.46), skin=(0.93, 0.74, 0.46), paw=True, spot=(0.98, 0.95, 0.88))
SKD = (0.6, 0.4, 0.28)
DAD = dict(kind="kid", x=-999, voice="am_adam", speed=1.05, facing=-1, color=(0.3, 0.45, 0.75),
           look=dict(skin=SKD, mittens=SKD, hair=(0.1, 0.07, 0.05), hair_style="short", glasses=True,
                     jacket=(0.3, 0.45, 0.75), pants=(0.25, 0.25, 0.35), scale=1.15))
CAST = {
    "dad": DAD, "leo": leo_summer(-999, 1),
    "plate": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1470, scale=1.7)),
}
def POV(m): return ("pov", None, m, {})
def DAY(d): return ("year", None, d, {})
def DARK(a): return ("dark", None, None, {"on": bool(a), "a": a or 0})
NEAR = (1.3, 560, 1180)
SCRIPT = [
    # ---- cold open: busted
    POV("hands"), PLACE("dad", 560, "hold"), PROP("dad", "cookie_plate_empty"), CUT(*NEAR),
    S("dad", "Biscuit... did *YOU* eat Santa's cookies?", "hold"),
    N("Okay. Yes. I ate Santa's cookies. But I had a *reason.*"),
    # ---- rewind
    SFX("rewind"), SCENE("living_room_night"), DARK(0.2), DAY("CHRISTMAS EVE"), PLACE("dad", -999), PROP("dad", None),
    PLACE("leo", 560, "point"), PLACE("plate", 560), PROP("plate", "cookie_plate"), CUT(*NEAR),
    S("leo", "These are for *Santa*, Biscuit. *NOT* for you!", "point"),
    MOVE("leo", 560, 1400, 1.0, wait=False),
    N("I'm a good boy. So I *waited.*"),
    SFX("whoosh"), DAY("11 PM"), DARK(0.4), PLACE("leo", -999),
    N("And *waited.*"),
    SFX("whoosh"), DAY("2 AM"), DARK(0.5), PLACE("leo", 1300, "sad"), MOVE("leo", 1300, 600, 1.0),
    S("leo", "Santa didn't come... Is he even *real*, Biscuit?", "sad"),
    MOVE("leo", 600, 1400, 1.0, wait=False),
    N("My kid was *sad.* So I had a *plan.*"),
    POV("reach"), CUT(1.5, 560, 1300), SFX("munch"), PAUSE(0.5), PROP("plate", "cookie_plate_empty"), PAUSE(0.4), POV("hands"),
    N("Sorry, Santa."),
    # ---- Christmas morning
    SFX("whoosh"), SCENE("living_room"), DARK(False), DAY("CHRISTMAS MORNING"), PLACE("leo", 1300, "joy"), MOVE("leo", 1300, 560, 0.6), CUT(*NEAR),
    S("leo", "The cookies are *GONE!* Santa *CAME!*", "joy", tts="The cookies are gone! Santa came!"),
    MOVE("leo", 560, 1400, 0.7, wait=False), PLACE("plate", -999),
    PLACE("dad", 560, "hold"), PROP("dad", "cookie_plate_empty"),
    S("dad", "...Good boy. Our *secret.*", "happy"),
    PROP("dad", None), PLACE("dad", -999), PLACE("leo", 560, "joy"), POV("hug"), CUT(1.45, 560, 1150),
    S("leo", "Merry Christmas, *Biscuit!*", "joy"),
    EMO("leo", "shock"), POV("hands"),
    S("leo", "Wait... why did Santa leave *dog hair?*", "shock"),
    N("...Santa has a *dog*, kid."), SFX("laugh"),
    N("A best friend keeps the *magic* alive.", end_sting=True),
] + END
