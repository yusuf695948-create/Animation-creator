# Room 204: "Nobody studied for the test — so Ryan asked ONE genius question"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_rockband.mp4"
TITLE = ["NOBODY STUDIED FOR THE TEST", "...so he asked ONE question"]
CAST = cast(teacher_x=1010)
CLOCKV = (3.2, 330, 330)
SCRIPT = [
    PROP("grant", "test"),
    CUT(*GRANT), S("grant", "Good morning! Time for the *big test.*", "hold"),
    CUT(*WIDE), EMO("zoe", "shock"), EMO("sam", "nervous"), EMO("tyler", "nervous"), EMO("mia", "nervous"),
    N("*Nobody* studied."),
    CUT(*RYAN), EMO("ryan", "raise"),
    S("ryan", "Mr. Grant... is it true you were in a *rock band?*", "raise", tts="Mister Grant... is it true you were in a rock band?"),
    CUT(*GRANT), PROP("grant", None), EMO("grant", "joy"), PAUSE(0.5),
    S("grant", "Ah... the summer of *nineteen ninety-eight...*", "happy"),
    CUT(*CLOCKV), N("*Forty-five* minutes later..."),
    CUT(*GRANT), S("grant", "...and *that's* when we played for *twelve* people in a parking lot!", "cheer"),
    SFX("ring"), CUT(*WIDE),
    S("grant", "Oh! Out of time. The test is... *tomorrow.*", "nervous"),
    EMO("zoe", "cheer"), EMO("sam", "cheer"), EMO("tyler", "cheer"), EMO("mia", "joy"),
    CUT(*RYAN), EMO("ryan", "smug"), PAUSE(0.4),
    CUT(*MIA), S("mia", "Ryan... that was *genius.*", "blush"),
] + END204
