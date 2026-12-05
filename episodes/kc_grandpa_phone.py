# KIDS-CLUB: "Grandpa couldn't use his first smartphone — then a kid stopped to help"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_grandpa_phone.mp4"
TITLE = ["GRANDPA COULDN'T USE HIS NEW PHONE", "...then a kid stopped to help"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
J = joe(700, -1); J["look"].update(mittens=J["look"]["skin"], jacket=(0.45, 0.6, 0.5))
CAST = {"joe": J, "leo": leo_summer(-300, 1), "jake": jake_kid(1400, -1),
        "walter": dict(kind="kid", x=-999, voice="bm_lewis", speed=1.0, facing=1, look={}, offscreen=True, color=(0.4, 0.4, 0.6))}
SCRIPT = [
    PROP("joe", "smartphone"), EMO("joe", "hold"),
    N("Grandpa Joe got his very first *smartphone.*"),
    S("joe", "Why is it *beeping?* Where are all the *buttons?!*", "hold_shock"),
    MOVE("jake", 1400, 920, 1.0),
    S("jake", "Ha! He can't even turn it *on.*", "mean"), SFX("laugh"),
    MOVE("jake", 920, 1400, 1.0, wait=False), EMO("joe", "hold_sad"),
    MOVE("leo", -300, 330, 1.2),
    S("leo", "Need some help, Mr. Joe?", "happy", tts="Need some help, Mister Joe?"),
    S("joe", "I just want to call my best friend, *Walter.*", "hold"),
    S("joe", "We haven't talked in *forty years.*", "hold_sad"),
    ZOOM(1.5, 520, 1330),
    N("So Leo showed him how to make a *video call.*"),
    PROP("joe", "phone"), SFX("ring", dur=1.4),
    PROP("joe", "phone_call"), EMO("joe", "hold_shock"),
    S("walter", "Joe?! Is that really *you?!*", "normal"),
    S("joe", "Walter! You got *old!*", "joy"),
    S("walter", "Look who's *talking,* you old goose!", "normal"),
    SFX("laugh"), EMO("leo", "joy"), EMO("joe", "hold"),
    ZOOM(1.2, 560, 1300),
    S("joe", "Thank you, Leo. This is the best day I've had in *years.*", "happy"),
    N("Sometimes the best gift you can give is your *time.*", end_sting=True),
] + END
