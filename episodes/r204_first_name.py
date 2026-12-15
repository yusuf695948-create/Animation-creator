# Room 204: "Nobody knew the teacher's first name — the answer was SO weird" (Grant Grant)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_first_name.mp4"
TITLE = ["NOBODY KNEW THE TEACHER'S FIRST NAME", "...the answer was SO weird"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    EMO("grant", "write"),
    CUT(*ZOE), S("zoe", "Okay, bet. What's Mr. Grant's *first* name?", "whisper", tts="Okay, bet. What's Mister Grant's first name?"),
    CUT(*MIA), S("mia", "Definitely *Gerald.*", "smug"),
    CUT(*TYLER), S("tyler", "No way. He's a *Bartholomew.*", "smug"),
    CUT(*RYAN), S("ryan", "Watch this. Mr. Grant! What's your *first* name?", "raise", tts="Watch this. Mister Grant! What's your first name?"),
    CUT(*GRANT), EMO("grant", "smug"), S("grant", "*Guess.*", "smug"),
    CUT(*SAM), S("sam", "...*Mister?*", "nervous"),
    CUT(*GRANT), S("grant", "It's *Grant.*", "normal"),
    CUT(*RYAN), S("ryan", "No, your *FIRST* name.", "annoyed", tts="No, your first name."),
    CUT(*GRANT), S("grant", "Grant. I'm *Grant Grant.*", "smug"),
    CUT(*WIDE), SFX("boom"), *ALL("shock"), PAUSE(0.4),
    CUT(*ZOE), S("zoe", "Your parents named you... *twice?*", "shock"),
    CUT(*GRANT), S("grant", "They were very... *efficient.*", "smug"),
    CUT(*SAM), S("sam", "So is your *middle* name also Grant?", "raise"),
    CUT(*GRANT), EMO("grant", "nervous"), PAUSE(0.6), S("grant", "...Page 42, *everyone.*", "nervous", tts="...Page forty-two, everyone."),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), PAUSE(0.6),
] + END204
