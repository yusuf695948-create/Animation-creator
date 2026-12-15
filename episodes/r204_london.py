# Room 204: "The new kid was from London — nobody understood him" (UK vs US words; twist: Mr. Grant is British too)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_london.mp4"
TITLE = ["THE NEW KID WAS FROM LONDON", "...nobody understood him"]
CAST = cast(teacher_x=1010)
CAST["oliver"] = T(870, "bm_lewis", 1.05, -1, z=-200, desk=False, skin=SK1, hair=(0.85, 0.65, 0.3), hair_style="part",
                   shirt=(0.15, 0.2, 0.42), collar=(1, 1, 1), tie=(0.75, 0.15, 0.2), sleeve=(0.15, 0.2, 0.42), pants=(0.25, 0.25, 0.3))
OLIVER = (2.0, 870, 830)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    EMO("oliver", "nervous"),
    CUT(*OLIVER), S("oliver", "Sorry I'm late. I spilled juice all over my *pants.*", "nervous"),
    CUT(*WIDE), SFX("boom"), *ALL("shock"), PAUSE(0.3),
    CUT(*RYAN), S("ryan", "Dude. Why would you *TELL* us that?!", "shock", tts="Dude. Why would you tell us that?!"),
    CUT(*OLIVER), S("oliver", "In London, *trousers* are pants. *Pants* are underwear, mate.", "happy"),
    CUT(*TYLER), S("tyler", "Okay... what *else* is different?", "stare"),
    CUT(*OLIVER), S("oliver", "Well, fries are *chips.* And a cookie is a *biscuit.*", "happy"),
    CUT(*ZOE), S("zoe", "Then what do you call *chips?*", "shock"),
    CUT(*OLIVER), S("oliver", "...*Crisps.*", "smug"),
    CUT(*MIA), S("mia", "This is *chaos.*", "facepalm"),
    CUT(*GRANT), S("grant", "Don't worry, Oliver. I'm from London *too.*", "happy"),
    CUT(*WIDE), *ALL("shock"), PAUSE(0.3),
    CUT(*RYAN), S("ryan", "That explains *SO* much.", "stare", tts="That explains so much."),
    CUT(*GRANT), PROP("grant", "cookie"), EMO("grant", "hold_happy"), S("grant", "Fancy a *biscuit,* Oliver?", "hold_happy"),
    CUT(*OLIVER), S("oliver", "*Cheers,* sir!", "happy"),
    CUT(*SAM), S("sam", "I don't understand *anyone* in this room anymore.", "facepalm"), SFX("laugh"),
] + END204
