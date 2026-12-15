# Room 204: "The teacher fell asleep during the test — or did he?" (honesty test; nobody cheats except Ryan, a little)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_asleep.mp4"
TITLE = ["THE TEACHER FELL ASLEEP DURING THE TEST", "...or did he?"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
def DAY(d): return ("year", None, d, {})
SCRIPT = [
    EMO("grant", "sleep"), *ALL("write"),
    CUT(*GRANT), PAUSE(0.6),
    CUT(*RYAN), S("ryan", "Guys... Mr. Grant is *ASLEEP!*", "whisper", tts="Guys... Mister Grant is asleep!"),
    CUT(*TYLER), S("tyler", "This is our chance. *Phones out!*", "whisper"),
    CUT(*MIA), S("mia", "No way. That's *cheating.*", "annoyed"),
    CUT(*ZOE), S("zoe", "Yeah. Let him *sleep.* He looks tired.", "whisper"),
    CUT(*TYLER), S("tyler", "...Fine. I'll do it the *hard* way.", "write_nervous"),
    CUT(*WIDE), *ALL("write"), DAY("20 MINUTES LATER"), PAUSE(1.0),
    CUT(*GRANT), EMO("grant", "smug"), SFX("boom"),
    S("grant", "I wasn't asleep. That was an *honesty* test.", "smug"),
    CUT(*WIDE), *ALL("shock"), PAUSE(0.3),
    CUT(*GRANT), S("grant", "Everyone gets *ten* bonus points.", "happy"),
    CUT(*WIDE), *ALL("cheer"), SFX("applause"), PAUSE(0.4),
    CUT(*RYAN), S("ryan", "Even me? I *might* have peeked at Sam's test...", "nervous"),
    CUT(*GRANT), S("grant", "Minus *twenty,* Ryan.", "point"),
    CUT(*SAM), S("sam", "Don't worry. You copied my *wrong* answers.", "smug"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), EMO("ryan", "facepalm"), PAUSE(0.6),
] + END204
