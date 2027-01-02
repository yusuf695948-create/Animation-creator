# KIDS-CLUB (no snow, school stage): "Everyone laughed when his grandma signed up for the talent show"
# Cold open on Grandma doing a HEADSPIN on stage, "1 DAY EARLIER": Leo begs her not to go ("everyone will laugh"),
# Jake laughs ("is she gonna knit a sweater?"), "Hit it." -> breakdance. Twist: a 1984 newspaper — she was the city
# breakdance champion. Moral: never judge someone by their age. Comeback: "Can you teach me?" — "Right after my nap."
# Engine: scene `stage`, kid emo `headspin`, prop `news:HEADLINE|YEAR`, music mode `dance`.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_grandma_dance.mp4")
TITLE = ["EVERYONE LAUGHED AT GRANDMA", "...then the music started"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "stage"; BIGCAP = True; START_T = 0.0; MUSIC0 = "dance"; ROOM_XMAS = False; ROOM_SNOW = False
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.08)}
SKG = (1.0, 0.84, 0.72)
GRAN = dict(kind="kid", x=-999, voice="bf_isabella", speed=1.0, facing=1,
            look=dict(skin=SKG, mittens=SKG, hair=(0.85, 0.85, 0.88), hair_style="bun", glasses=True, jacket=(0.6, 0.4, 0.62),
                      pants=(0.35, 0.3, 0.4), shoes=(0.95, 0.95, 0.97), scale=1.05))
CAST = {"leo": leo_summer(-999, 1), "jake": dict(jake_kid(-999, -1), voice="am_puck", speed=1.12), "gran": GRAN}
def YEAR(y): return ("year", None, y, {})
def SWAP(bg): return ("bgswap", None, None, {"bg": bg})
def FACE(who, f): return ("face", who, None, {"f": f})
def INS(item, dur=3.2, scale=2.1, dy=330): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
WIDE = (1.0, 560, 1260); GR = (1.6, 560, 1180); LEO = (1.8, 220, 1130); JAKE = (1.8, 900, 1130)
HOME = (1.15, 540, 1250); HGR = (1.8, 700, 1130); HLEO = (1.8, 330, 1130)
SCRIPT = [
    # ---- cold open: Grandma spinning on her head, everyone in shock
    PLACE("gran", 560, "headspin"), PLACE("leo", 170, "shock"), FACE("leo", 1), PLACE("jake", 940, "shock"), FACE("jake", -1),
    CUT(*WIDE), SFX("boom"),
    N("Everyone laughed when Leo's grandma signed up for the *talent show...*", tts="Everyone laughed when Leo's grandma signed up for the talent show..."),
    # ---- one day earlier, at home
    SFX("rewind"), YEAR("1 DAY EARLIER"), SWAP("living_room"), MUSIC("normal"), PLACE("jake", -999),
    PLACE("gran", 700, "happy"), FACE("gran", -1), PROP("gran", "note:SCHOOL TALENT SHOW|Family welcome!"), PLACE("leo", 330, "normal"), FACE("leo", 1), CUT(*HOME),
    CUT(*HGR), S("gran", "A talent show! *Family welcome!*", "happy", tts="A talent show! Family welcome!"),
    CUT(*HLEO), S("leo", "Grandma, *please* don't. Everyone will *laugh.*", "nervous", tts="Grandma, please don't. Everyone will laugh."),
    CUT(*HGR), S("gran", "Let them *laugh,* sweetie.", "smug", tts="Let them laugh, sweetie."),
    # ---- the talent show
    YEAR("TALENT SHOW"), SWAP("stage"), MUSIC("comedy"), PROP("gran", None), PLACE("gran", 560, "normal"), FACE("gran", 1),
    PLACE("leo", 170, "nervous"), FACE("leo", 1), PLACE("jake", 940, "laugh"), FACE("jake", -1), CUT(*WIDE), PAUSE(0.4),
    CUT(*JAKE), S("jake", "What's she gonna do... *knit a sweater?*", "laugh", tts="What's she gonna do... knit a sweater?"), SFX("laugh"),
    CUT(*LEO), EMO("leo", "facepalm"), PAUSE(0.5),
    CUT(*GR), EMO("gran", "smug"), S("gran", "Hit it.", "smug", tts="Hit it."), SFX("boom"), MUSIC("dance"),
    EMO("gran", "dance"), PAUSE(1.3), CUT(*WIDE), EMO("gran", "headspin"), SFX("whoosh"), EMO("leo", "shock"), EMO("jake", "shock"), PAUSE(1.6), SFX("applause"),
    CUT(*JAKE), S("jake", "*HOW?!*", "shock", tts="How?!"),
    # ---- the twist
    CUT(*GR), INS("news:CITY BREAKDANCE CHAMPION|1984"), SFX("magic"),
    N("Nobody knew... Grandma was the *1984* city breakdance *champion.*", tts="Nobody knew... Grandma was the nineteen eighty four city breakdance champion."),
    CUT(*WIDE), EMO("gran", "dance"), EMO("leo", "joy"), SFX("applause"),
    N("Never judge someone by their *age.*", tts="Never judge someone by their age."),
    # ---- comeback
    EMO("gran", "happy"), CUT(*JAKE), S("jake", "Can you... *teach* me?", "shy", tts="Can you... teach me?"),
    CUT(*GR), S("gran", "Sure, sweetie. Right after my *nap.*", "happy", tts="Sure, sweetie. Right after my nap."), SFX("laugh"),
    *END,
]
