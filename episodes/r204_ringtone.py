# Room 204: "The teacher banned phones — then HIS phone started quacking"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_ringtone.mp4"
TITLE = ["THE TEACHER SAID: NO PHONES", "...then HIS phone rang"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    EMO("grant", "point"),
    CUT(*GRANT), S("grant", "Phones are *BANNED* in my class. If I hear *one* ring...", "point"),
    CUT(*TYLER), S("tyler", "What happens?", "nervous"),
    CUT(*GRANT), S("grant", "*Detention.* For a *month.*", "annoyed"),
    CUT(*WIDE), SFX("quack", dur=1.1), EMO("zoe", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("ryan", "shock"), EMO("tyler", "shock"),
    N("*QUACK! QUACK! QUACK!*", tts="Quack! Quack! Quack!"),
    CUT(*ZOE), S("zoe", "Mr. Grant... is that *YOUR* phone?", "stare", tts="Mister Grant... is that your phone?"),
    CUT(*GRANT), PROP("grant", "phone"), EMO("grant", "hold_shock"),
    S("grant", "...It's my *mom.*", "nervous"),
    S("grant", "Hi, Mom! I'm at *work,* Mom!", "whisper"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("mia", "laugh"), EMO("sam", "laugh"), EMO("tyler", "laugh"),
    CUT(*RYAN), S("ryan", "So... detention for a *month?*", "smug"),
    CUT(*GRANT), PROP("grant", None), S("grant", "...Class dismissed *early.*", "facepalm"),
    CUT(*WIDE), EMO("zoe", "cheer"), EMO("mia", "cheer"), EMO("sam", "cheer"), EMO("ryan", "cheer"), EMO("tyler", "cheer"), PAUSE(0.6),
] + END204
