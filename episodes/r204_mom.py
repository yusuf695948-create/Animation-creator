# Room 204: "She accidentally called the teacher Mom — then he played along"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_mom.mp4"
TITLE = ["SHE CALLED THE TEACHER 'MOM'", "...in front of the whole class"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    EMO("mia", "raise"),
    CUT(*MIA), S("mia", "*Mom,* can I go to the bathroom?", "raise"),
    CUT(*WIDE), EMO("zoe", "shock"), EMO("sam", "shock"), EMO("ryan", "shock"), EMO("tyler", "shock"), EMO("grant", "stare"),
    PAUSE(0.9),
    CUT(*TYLER), S("tyler", "Did she just call him *MOM?!*", "laugh"), SFX("laugh"),
    CUT(*MIA), S("mia", "I'm going to *disappear* now.", "facepalm"),
    CUT(*GRANT), S("grant", "Of course, *sweetie.* Don't forget your jacket.", "happy"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("sam", "laugh"), EMO("ryan", "laugh"), EMO("mia", "laugh"),
    CUT(*SAM), S("sam", "Mr. Grant, can *I* call you Mom too?", "raise_l", tts="Mister Grant, can I call you Mom too?"),
    CUT(*GRANT), S("grant", "Only if you eat your *vegetables.*", "hold_smug"),
    CUT(*TYLER), S("tyler", "Dad, can I have *twenty dollars?*", "raise_r"),
    CUT(*GRANT), S("grant", "*No.*", "annoyed", tts="No."),
    CUT(*WIDE), SFX("laugh"), EMO("tyler", "facepalm"),
    CUT(*MIA), S("mia", "Okay... bye, *Mom!*", "laugh"),
] + END204
