# KIDS-CLUB Christmas comedy (indoors, no snow): "He regifted a sweater — to the person who gave it to him"
# Retention recipe: cold open on the reveal, "LAST CHRISTMAS" rewind, chain-of-regifts twist (Aunt -> Grandpa -> Dad),
# final comeback: Mom bought it at a yard sale for two dollars.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_regift_sweater.mp4"
TITLE = ["HE REGIFTED AN UGLY SWEATER", "...to the person who GAVE it"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
SKD = (0.6, 0.4, 0.28); SKA = (0.66, 0.46, 0.33)
DAD = dict(kind="kid", x=-999, voice="am_adam", speed=1.05, facing=-1, color=(0.3, 0.45, 0.75),
           look=dict(skin=SKD, mittens=SKD, hair=(0.1, 0.07, 0.05), hair_style="short", glasses=True,
                     jacket=(0.3, 0.45, 0.75), pants=(0.25, 0.25, 0.35), scale=1.15))
AUNT = dict(kind="kid", x=-999, voice="af_bella", speed=1.05, facing=-1, color=(0.75, 0.3, 0.55),
            look=dict(skin=SKA, mittens=SKA, hair=(0.22, 0.13, 0.08), hair_style="long", glasses=True,
                      jacket=(0.75, 0.3, 0.55), pants=(0.3, 0.25, 0.35), shoes=(0.5, 0.2, 0.3), scale=1.1))
CAST = {"leo": leo_summer(-999, 1), "aunt": AUNT, "dad": DAD, "mom": mom_summer(-999, 1)}
def DAY(d): return ("year", None, d, {})
WIDE = (1.2, 560, 1230); LEOC = (1.7, 340, 1180); AUNTC = (1.6, 760, 1120)
SCRIPT = [
    # ---- cold open
    PLACE("aunt", 760, "hold_shock"), PROP("aunt", "sweater_up"), PLACE("leo", 330, "nervous"), CUT(*WIDE), SFX("boom"),
    S("aunt", "Leo... this is the sweater I gave *YOU!*", "hold_shock", tts="Leo... this is the sweater I gave you!"),
    N("Leo regifted a sweater... to the person who *gave* it to him."),
    # ---- rewind
    SFX("rewind"), DAY("LAST CHRISTMAS"), PROP("aunt", "gift"), EMO("aunt", "hold"), EMO("leo", "happy"), CUT(*WIDE),
    S("aunt", "Merry Christmas! I picked it *just* for you!", "hold"),
    PROP("aunt", None), EMO("aunt", "happy"), PROP("leo", "sweater_up"), EMO("leo", "hold"), CUT(1.6, 360, 1150),
    S("leo", "Wow... a *reindeer.* Thanks, Aunt Martha!", "hold"),
    CUT(2.0, 340, 1100), S("leo", "It's *so* itchy...", "hold_sad"),
    SFX("whoosh"), DAY("THIS CHRISTMAS"), PLACE("aunt", -999), PROP("leo", None), CUT(*LEOC), SFX("doorbell"),
    S("leo", "Aunt Martha's here... and I forgot her *GIFT!*", "shock", tts="Aunt Martha's here... and I forgot her gift!"),
    PROP("leo", "sweater_fold"), CUT(1.9, 370, 1160),
    S("leo", "She'll *never* know.", "hold"),
    SFX("whoosh"), PROP("leo", "gift"), PAUSE(0.4),
    # ---- back to the reveal
    SFX("whoosh"), PROP("leo", None), PLACE("aunt", 760, "hold_shock"), PROP("aunt", "sweater_up"), EMO("leo", "nervous"), CUT(*WIDE),
    S("leo", "I... I can *explain!*", "nervous"),
    CUT(*AUNTC), EMO("aunt", "hold"),
    S("aunt", "Oh, honey... Grandpa gave it to *ME!* I regifted it to *YOU!*", "hold"), SFX("boom"),
    PLACE("dad", 1200, "shock"), MOVE("dad", 1200, 1010, 0.5), CUT(1.6, 940, 1130),
    S("dad", "Wait... *I* gave that to Grandpa!", "shock"),
    CUT(*LEOC), S("leo", "So... who bought it *FIRST?*", "shock", tts="So... who bought it first?"),
    PLACE("mom", -200, "nervous"), MOVE("mom", -200, 110, 0.5), CUT(1.6, 200, 1150),
    S("mom", "...I got it at a yard sale. For *two dollars.*", "nervous"), SFX("laugh"),
    CUT(1.1, 560, 1240), EMO("leo", "facepalm"), EMO("dad", "facepalm"), EMO("aunt", "happy"),
    N("Some gifts just keep on *giving.*", end_sting=True),
] + END
