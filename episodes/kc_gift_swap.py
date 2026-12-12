# KIDS-CLUB Christmas (indoors, no snow): "He sold his game console for Mom's gift — and she did the same"
# (our own kid version of the classic "Gift of the Magi" idea, O. Henry 1905, public domain)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_gift_swap.mp4"
TITLE = ["HE SOLD HIS GAME CONSOLE FOR MOM'S GIFT", "...and she did the SAME"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
DAD = dict(kind="kid", x=-999, voice="am_adam", speed=1.05, facing=-1, color=(0.8, 0.3, 0.3),
           look=dict(skin=(0.6, 0.4, 0.28), mittens=(0.6, 0.4, 0.28), hair=(0.1, 0.07, 0.05), hair_style="short", glasses=True,
                     jacket=(0.8, 0.3, 0.3), pants=(0.25, 0.25, 0.35), scale=1.15))
CAST = {"leo": leo_summer(330, 1), "mom": mom_summer(720, -1), "dad": DAD}
def DAY(d): return ("year", None, d, {})
WIDE = (1.15, 520, 1250); MOM = (1.6, 710, 1190); LEO = (1.7, 340, 1300)
SCRIPT = [
    # ---- cold open: both gifts are useless
    EMO("leo", "hold_shock"), PROP("leo", "strings"), EMO("mom", "hold_shock"), PROP("mom", "game_box"), CUT(*WIDE),
    N("He sold his game console to buy Mom a *gift...*"),
    CUT(1.45, 520, 1190), SFX("boom"),
    N("...but Mom had a *secret* too."),
    # ---- one week earlier
    SFX("rewind"), SCENE("living_room"), DAY("1 WEEK EARLIER"), PROP("leo", None), EMO("leo", "sad"),
    PROP("mom", "guitar_broken"), EMO("mom", "hold_sad"),
    CUT(*MOM), S("mom", "My old guitar... the strings broke *years* ago.", "hold_sad"),
    CUT(*LEO), S("leo", "She used to play for me *every* night...", "sad"),
    PLACE("mom", -999), PROP("leo", "console"), EMO("leo", "hold"),
    S("leo", "New strings cost *forty* dollars. I'll sell my *GameBox.*", "hold_sad"),
    SFX("whoosh"), DAY("THAT NIGHT"), PLACE("leo", -999), PROP("leo", None), PLACE("mom", 560, "hold"), PROP("mom", "smartphone"),
    CUT(1.6, 560, 1190), S("mom", "Leo *really* wants Super Quest... I'll sell my old *guitar.*", "hold"),
    # ---- Christmas morning
    SCENE("living_room"), DAY("CHRISTMAS MORNING"), PLACE("leo", 330, "hold"), PROP("leo", "strings"),
    PLACE("mom", 720, "hold"), PROP("mom", "game_box"), CUT(*WIDE),
    CUT(*LEO), S("leo", "Merry Christmas, Mom! New *strings* for your guitar!", "hold"),
    CUT(*MOM), S("mom", "Oh, Leo... I *sold* my guitar. To buy you *this.*", "hold_shock"),
    CUT(*LEO), SFX("boom"), S("leo", "But Mom... I *sold* my GameBox!", "hold_shock"),
    CUT(*WIDE), PAUSE(0.4),
    CUT(*MOM), S("mom", "So I have strings... and *no* guitar.", "hold"),
    CUT(*LEO), S("leo", "And I have a game... and *nothing* to play it on!", "hold"),
    CUT(*WIDE), SFX("laugh"), EMO("leo", "joy"), EMO("mom", "joy"), PROP("leo", None), PROP("mom", None),
    MOVE("leo", 330, 440, 0.5, wait=False), MOVE("mom", 720, 610, 0.5), PAUSE(0.4),
    # ---- comeback
    PLACE("dad", 1350, "hold"), PROP("dad", "socks"), MOVE("dad", 1350, 860, 0.9),
    CUT(1.6, 860, 1180), S("dad", "Good thing *I* didn't sell anything. Socks for *everyone!*", "hold"),
    CUT(1.1, 600, 1250), SFX("laugh"), EMO("dad", "joy"),
    N("The best gifts don't come from a store. They come from the *heart.*", end_sting=True),
] + END
