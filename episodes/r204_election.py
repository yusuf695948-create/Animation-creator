# Room 204: "Everyone voted for themselves — then one vote changed everything" (class president election)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_election.mp4"
TITLE = ["EVERYONE VOTED FOR THEMSELVES", "...then ONE vote changed everything"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    PROP("grant", "results"), EMO("grant", "read"),
    CUT(*GRANT), S("grant", "Class president results. Everyone got... *one* vote.", "read"),
    CUT(*RYAN), S("ryan", "Wait. Did *everyone* vote for themselves?", "shock"),
    CUT(*ZOE), S("zoe", "...Obviously.", "smug"),
    CUT(*GRANT), S("grant", "Except *one* person. He got *two* votes.", "read"),
    CUT(*TYLER), S("tyler", "Two?! Who's the *traitor?*", "shock"),
    CUT(*SAM), S("sam", "Me. I voted for Tyler. He promised *pizza.*", "happy"),
    CUT(*GRANT), PROP("grant", None), S("grant", "Congratulations, President *Tyler.*", "normal"),
    CUT(*WIDE), SFX("applause"), *ALL("shock"), EMO("tyler", "cheer"), EMO("sam", "cheer"),
    CUT(*TYLER), S("tyler", "My first law: *FREE PIZZA FRIDAYS!*", "cheer", tts="My first law: free pizza Fridays!"),
    CUT(*GRANT), S("grant", "Your budget is... *zero* dollars.", "smug"),
    CUT(*TYLER), S("tyler", "...Second law: *Sam* buys the pizza.", "smug"),
    CUT(*SAM), S("sam", "I want my vote *back.*", "facepalm"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), EMO("sam", "facepalm"), PAUSE(0.6),
] + END204
