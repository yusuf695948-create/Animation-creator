# KIDS-CLUB Christmas comedy (indoors, no snow): "Dad said building the bike would take 5 minutes"
# Retention recipe: cold open on the wrong bike, "CHRISTMAS EVE, 10 PM" rewind, time jumps (1 AM, 3 AM) in a darker room,
# heart moment (he stayed up all night), they fix it together, comeback "...I let you win."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_dad_bike.mp4"
TITLE = ["DAD BUILT THE CHRISTMAS BIKE", "...without the instructions"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
SKD = (0.6, 0.4, 0.28)
DAD = dict(kind="kid", x=-999, voice="am_adam", speed=1.05, facing=-1, color=(0.3, 0.45, 0.75),
           look=dict(skin=SKD, mittens=SKD, hair=(0.1, 0.07, 0.05), hair_style="short", glasses=True,
                     jacket=(0.3, 0.45, 0.75), pants=(0.25, 0.25, 0.35), scale=1.15))
CAST = {
    "dad": DAD, "mom": mom_summer(-999, 1), "leo": leo_summer(-999, 1),
    "bike": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1555)),
}
def DAY(d): return ("year", None, d, {})
def DARK(a): return ("dark", None, None, {"on": bool(a), "a": a or 0})
WIDE = (1.12, 560, 1260); DADC = (1.7, 880, 1150); LEOC = (1.7, 240, 1180); MOMC = (1.7, 230, 1150)
SCRIPT = [
    # ---- cold open: the "bike"
    PLACE("bike", 560), PROP("bike", "bike_wrong"), PLACE("leo", 230, "shock"), PLACE("dad", 880, "nervous"), PROP("dad", "wrench"),
    CUT(*WIDE), SFX("boom"),
    S("leo", "Dad... what *IS* that?", "shock", tts="Dad... what is that?"),
    CUT(*DADC), S("dad", "It's a... *bike?*", "nervous"),
    CUT(*WIDE), N("Dad said building the bike would take *five minutes.*"),
    # ---- rewind
    SFX("rewind"), SCENE("living_room_night"), DARK(0.25), DAY("CHRISTMAS EVE, 10 PM"),
    PLACE("leo", -999), PROP("bike", "bike_box"), PLACE("mom", 220, "hold"), PROP("mom", "manual"), PLACE("dad", 880, "hands_hips"), PROP("dad", None),
    CUT(*WIDE), S("dad", "Five minutes, *tops.*", "hands_hips"),
    CUT(*MOMC), S("mom", "Want the *instructions?*", "hold"),
    CUT(*DADC), S("dad", "Real dads don't *need* instructions.", "hands_hips"),
    SFX("whoosh"), DAY("1 AM"), DARK(0.4), PLACE("mom", -999), PROP("bike", "bike_parts"), PROP("dad", "wrench"), EMO("dad", "shock"),
    CUT(1.25, 620, 1300), SFX("thud"),
    S("dad", "Why are there *THREE* extra screws?!", "shock", tts="Why are there three extra screws?!"),
    SFX("whoosh"), DAY("3 AM"), DARK(0.5), PROP("bike", "bike_wrong"), EMO("dad", "facepalm"), CUT(1.25, 620, 1300),
    S("dad", "I've made a *terrible* mistake.", "facepalm"),
    # ---- Christmas morning
    SFX("whoosh"), SCENE("living_room"), DARK(False), DAY("CHRISTMAS MORNING"), PLACE("leo", 230, "shock"), EMO("dad", "nervous"),
    CUT(*LEOC), S("leo", "Wait... you stayed up *ALL* night? For *me?*", "shock", tts="Wait... you stayed up all night? For me?"),
    CUT(*DADC), S("dad", "I just wanted it to be *perfect.*", "sad"),
    CUT(*LEOC), PROP("leo", "manual"), S("leo", "Then let's fix it... *together!*", "hold"),
    SFX("whoosh"), DAY("ONE MINUTE LATER"), CUT(*WIDE), PAUSE(0.2), SFX("magic"), PROP("bike", "bike_done"), PROP("leo", None),
    EMO("leo", "joy"), EMO("dad", "shock"), PAUSE(1.0),
    CUT(*DADC), S("dad", "...I let you *win.*", "hands_hips"),
    PLACE("mom", 40, "hands_hips"), CUT(1.6, 150, 1180), S("mom", "He's been saying that since *3 AM.*", "hands_hips"), SFX("laugh"),
    CUT(*WIDE), EMO("dad", "happy"), EMO("leo", "happy"),
    N("The best gifts are built *together.*", end_sting=True),
] + END
