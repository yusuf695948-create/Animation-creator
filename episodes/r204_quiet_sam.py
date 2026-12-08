# Room 204: "The quiet kid never talked — until the teacher asked one question"
# Facts: 17 x 23 = 391; the capital of Australia is Canberra.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_quiet_sam.mp4"
TITLE = ["THE QUIET KID NEVER TALKED", "...until the teacher asked THIS"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    CUT(*SAM), N("Sam *never* talked. Not *once.*"),
    CUT(*GRANT), S("grant", "Bonus question! What's *seventeen* times *twenty-three?*", "point"),
    CUT(*RYAN), S("ryan", "Uh... a *lot?*", "nervous"),
    CUT(*TYLER), S("tyler", "Is it... *seven?*", "nervous"),
    CUT(*SAM), S("sam", "Three hundred ninety-*one.*", "normal", tts="Three hundred ninety one."),
    CUT(*WIDE), SFX("boom"), EMO("zoe", "shock"), EMO("mia", "shock"), EMO("ryan", "shock"), EMO("tyler", "shock"),
    CUT(*GRANT), S("grant", "...Correct! Okay, what's the capital of *Australia?*", "point"),
    CUT(*ZOE), S("zoe", "Easy! *Sydney!*", "raise"),
    CUT(*SAM), S("sam", "*Canberra.*", "smug", tts="Canberra."),
    CUT(*GRANT), S("grant", "Sam... why don't you *ever* talk?", "happy"),
    CUT(*SAM), S("sam", "Nobody ever *asked.*", "shy"),
    CUT(*WIDE), SFX("applause"), EMO("zoe", "cheer"), EMO("mia", "cheer"), EMO("ryan", "cheer"), EMO("tyler", "cheer"), EMO("sam", "joy"),
] + END204
