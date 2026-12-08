# Room 204: "The teacher gave a trick test — the laziest kid got the only A"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_trick_test.mp4"
TITLE = ["THE TEACHER GAVE A TRICK TEST", "...the laziest kid got the only A"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    PROP("grant", "test"), EMO("grant", "hold"),
    CUT(*GRANT), S("grant", "Read *ALL* the instructions before you start. You have *five* minutes.", "hold"),
    CUT(*WIDE), EMO("zoe", "write_nervous"), EMO("mia", "write"), EMO("sam", "write"), EMO("ryan", "write_nervous"), PROP("grant", None),
    N("Twenty questions. Everyone started *writing.*"),
    CUT(*TYLER), S("tyler", "Done! I just wrote my *name.*", "hold_smug"),
    CUT(*RYAN), S("ryan", "Dude... you didn't even *try!*", "annoyed"),
    CUT(*GRANT), S("grant", "Tyler. Read the *last* line, please.", "point"),
    CUT(*TYLER), PROP("tyler", "test"),
    S("tyler", "'Number twenty: skip one to nineteen. Just write your *name.*'", "read", tts="Number twenty: skip one to nineteen. Just write your name."),
    CUT(*WIDE), SFX("boom"), EMO("zoe", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("ryan", "shock"),
    N("*Nobody* read the last line."),
    CUT(*GRANT), PROP("grant", "test_aplus"), EMO("grant", "hold"),
    S("grant", "Tyler is the *only* one who passed.", "hold"),
    CUT(*TYLER), S("tyler", "I didn't read it either. I was just *lazy.*", "smug"),
    CUT(*RYAN), EMO("ryan", "facepalm"), PAUSE(0.6),
] + END204
