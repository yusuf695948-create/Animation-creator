# KIDS-CLUB POV ("first person") version of the soldier-dad homecoming story: we see everything through Emma's eyes.
# Our arms/hands are drawn at the bottom of the screen (pov overlay), everyone looks straight at the viewer (LOOKCAM).
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_pov_soldier_dad.mp4"
TITLE = ["POV: YOU ASKED SANTA FOR ONE THING", "...and it came in a BOX"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0; LOOKCAM = True
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("af_sky", 1.1)}          # the narrator is "me" (Emma)
SK = (1.0, 0.84, 0.72)
CAMO = ((0.36, 0.42, 0.25), (0.52, 0.46, 0.3), (0.25, 0.28, 0.18))
DAD_LOOK = dict(skin=SK, mittens=SK, hair=(0.35, 0.22, 0.12), hair_style="short", cap=(0.42, 0.47, 0.3), jacket=(0.45, 0.5, 0.32),
                camo=CAMO, pants=(0.4, 0.42, 0.3), shoes=(0.25, 0.2, 0.15), scale=1.15)
CAST = {
    "dad": dict(kind="kid", x=-999, voice="am_adam", speed=1.0, facing=1, look=DAD_LOOK, color=(0.35, 0.45, 0.25)),
    "dadcall": dict(kind="kid", x=5000, voice="am_adam", speed=1.0, facing=1, look=dict(DAD_LOOK, scale=1.0), offscreen=True),
    "box": dict(kind="object", x=-999, voice="am_adam", look={}, front=True),
    "mom": mom_summer(-999, 1, skin=SK, mittens=SK, hair=(0.6, 0.38, 0.18), jacket=(0.3, 0.55, 0.7)),
    "emma": dict(emma_summer(5000, 1), offscreen=True),     # "me" — never drawn, lines shown as captions
}
def POV(m): return ("pov", None, m, {})
def DAY(d): return ("year", None, d, {})
def CAM(z, x, y): return ("pause", None, None, {"dur": 0.0, "zoom": (z, x, y), "cut": True})
SCRIPT = [
    # ---- cold open: the payoff, through my eyes
    POV("reach"), PLACE("dad", 540, "joy"), PLACE("box", 540), PROP("box", "big_gift_open"), CAM(1.25, 540, 1250),
    N("I asked Santa for only *ONE* thing..."),
    CUT(1.75, 540, 1130), SFX("boom"),
    N("...and it came in a *BOX.*", tts="...and it came in a box."),
    # ---- rewind
    SFX("rewind"), SCENE("living_room"), DAY("1 WEEK EARLIER"),
    PLACE("dad", -999), PLACE("box", -999), PROP("box", None), POV("letter"), CAM(1.1, 560, 1250),
    S("emma", "Dear Santa... I don't want *toys* this year.", "normal"),
    S("emma", "I just want my *dad* to come home.", "normal"),
    POV("hands"), MOVE("mom", -200, 540, 1.0, wait=False), EMO("mom", "sad"), PAUSE(0.6),
    CUT(1.6, 540, 1180), S("mom", "Sweetie... Dad can't come home this Christmas.", "sad"),
    S("emma", "But... I *asked* Santa.", "normal"),
    SFX("ring", dur=1.0), POV("phone"), PLACE("mom", -999), CAM(1.1, 560, 1250),
    S("dadcall", "Merry early Christmas, *princess.* I miss you *so* much.", "happy"),
    S("emma", "I miss you *more,* Daddy...", "normal"),
    # ---- Christmas morning
    SCENE("living_room"), DAY("CHRISTMAS MORNING"), POV("hands"),
    PLACE("mom", 170, "happy"), PLACE("box", 600), PROP("box", "big_gift"), PLACE("dad", -999), CAM(1.15, 470, 1250),
    S("emma", "Whoa! Why is this box so *BIG?*", "normal", tts="Whoa! Why is this box so big?"),
    CUT(1.6, 210, 1180), S("mom", "Open it and *see.*", "happy"),
    CUT(1.25, 600, 1250), POV("reach"), PAUSE(0.7),
    PLACE("dad", 600, "joy"), PROP("box", "big_gift_open"), SFX("magic"), SFX("applause", offset=0.2),
    S("dad", "*Merry Christmas,* princess!", "joy"),
    S("emma", "*DADDY!!!*", "normal", tts="Daddy!!!"),
    # ---- the hug
    PROP("box", None), PLACE("box", -999), EMO("dad", "happy"), POV("hug"), CUT(1.9, 600, 1120), SFX("magic"),
    S("emma", "Santa is *REAL!*", "normal"),
    S("dad", "...Yeah. Santa and *Mom* worked really hard on this one.", "happy"),
    POV("hands"), CUT(1.6, 210, 1180), S("mom", "And next year, *no* more boxes. That took *hours.*", "facepalm"),
    SFX("laugh"), EMO("mom", "joy"), CAM(1.15, 420, 1250), PLACE("dad", 620, "joy"),
    N("The best gift isn't under the tree. It's the people *around* it.", end_sting=True),
] + END
