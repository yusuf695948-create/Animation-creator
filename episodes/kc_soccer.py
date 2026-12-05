# KIDS-CLUB: "Everyone laughed at the worst kid on the team — then came the big game"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_soccer.mp4"
TITLE = ["THEY LAUGHED AT THE WORST PLAYER", "...then came the big game"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "field"; ZOOM0 = (1.15, 560, 1290); GAP_SAY = 0.22; GAP_NARR = 0.3
def OBJ(x, front=False): return dict(kind="object", x=x, voice="am_adam", look={}, front=front)
CAST = {"goal": OBJ(-999), "ball": OBJ(480, front=True), "max": max_kid(380, 1), "leo": leo_summer(-300, 1),
        "jake": jake_kid(1400, -1)}
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    YEAR("DAY 1"), PROP("ball", "soccer_ball"), PROP("goal", "soccer_goal"), EMO("max", "determined"),
    N("Max joined the soccer team... but he couldn't *kick.*"),
    EMO("max", "kick"), MOVE("ball", 480, 570, 0.9, wait=False, delay=0.2), SFX("thud", offset=0.2), PAUSE(1.2), EMO("max", "shock"),
    MOVE("jake", 1400, 820, 1.0),
    S("jake", "Ha! You kick like a *baby!*", "mean"), SFX("laugh"),
    MOVE("jake", 820, 1400, 1.0, wait=False),
    S("max", "Maybe I'm just *bad* at soccer...", "sad"),
    MOVE("leo", -300, 175, 1.0),
    S("leo", "Nobody's good at first. Let's *practice!*", "determined"),
    SCENE("field"), YEAR("DAY 5"), PLACE("ball", 480), PLACE("leo", 860, "happy"), EMO("max", "determined"),
    N("Every day after school... they *practiced.*"),
    EMO("max", "kick"), MOVE("ball", 480, 790, 0.7, wait=False, delay=0.2), SFX("thud", offset=0.2), PAUSE(1.0),
    EMO("leo", "joy"), EMO("max", "happy"),
    S("leo", "Better! *Again!*", "joy"),
    SCENE("field"), YEAR("DAY 30"), PLACE("ball", 480), PLACE("leo", 175, "determined"), PLACE("goal", 880), PLACE("jake", 770, "mean"),
    EMO("max", "determined"),
    N("The big game. Ten seconds left. The score was *tied.*"),
    S("jake", "Good luck, *baby kicker.*", "mean"),
    EMO("max", "kick"), MOVE("ball", 480, 930, 0.6, wait=False, delay=0.2), SFX("thud", offset=0.2), PAUSE(0.9),
    SFX("applause"), EMO("max", "joy"), EMO("leo", "joy"), EMO("jake", "shock"),
    N("*GOAL!!!*", tts="Goal!"),
    S("jake", "...Okay. That was *amazing.*", "shock"),
    S("max", "Thanks for not giving up on me, *Leo!*", "joy"),
    N("Everyone is bad at something... until they *practice.*", end_sting=True),
] + END
