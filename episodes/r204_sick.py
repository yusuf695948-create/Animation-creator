# Room 204: "He faked being sick to skip the test — then the teacher mentioned pizza"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_sick.mp4"
TITLE = ["HE FAKED BEING SICK TO SKIP THE TEST", "...then the teacher mentioned PIZZA"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    PROP("grant", "test"), EMO("grant", "hold"), EMO("tyler", "nervous"),
    CUT(*GRANT), S("grant", "Okay, class! Time for the big *math test!*", "hold"),
    CUT(*TYLER), S("tyler", "*Cough! Cough!* Mr. Grant... I feel *really* sick.", "sad", tts="Cough! Cough! Mister Grant... I feel really sick."),
    CUT(*RYAN), S("ryan", "He was fine *five seconds* ago.", "whisper_r"),
    CUT(*GRANT), S("grant", "Oh no. Then you'll have to go *home...*", "hold"),
    S("grant", "...and miss the *pizza party* after the test.", "hold_smug"),
    CUT(*TYLER), SFX("boom"), S("tyler", "I feel *GREAT!* Best I've *ever* felt!", "cheer", tts="I feel great! Best I've ever felt!"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("mia", "laugh"), EMO("sam", "laugh"), EMO("ryan", "laugh"),
    CUT(*GRANT), S("grant", "Wonderful. Then you can go *first.*", "hold_smug"),
    CUT(*TYLER), S("tyler", "...*Cough.*", "nervous", tts="...Cough."),
] + END204
