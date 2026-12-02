# Room 204: "The class played telephone with Ryan's secret — it went VERY wrong"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_telephone.mp4"
TITLE = ["THEY PASSED ON RYAN'S SECRET", "...it went VERY wrong"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    CUT(*RYAN), S("ryan", "Tyler, don't tell *anyone...*", "whisper_r"),
    S("ryan", "I *like* Mia.", "whisper_r"),
    CUT(*TYLER), S("tyler", "Your secret is *safe* with me.", "hold_smug"),
    N("It was *not* safe."),
    CUT(*TYLER), S("tyler", "Psst, Sam... Ryan likes *Mia.*", "whisper_r"),
    CUT(*SAM), S("sam", "Psst, Zoe... Ryan likes... *pizza?*", "whisper_l"),
    CUT(*ZOE), S("zoe", "Psst, Mia... Ryan *IS* a pizza!", "whisper_r", tts="Psst, Mia... Ryan is a pizza!"),
    CUT(*MIA), S("mia", "...Ryan, are you a *pizza?*", "stare_l"),
    CUT(*RYAN), S("ryan", "WHAT?! *No!*", "shock", tts="What?! No!"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("sam", "laugh"), EMO("tyler", "laugh"),
    S("grant", "Mr. Pizza. *Focus,* please.", "annoyed", tts="Mister Pizza. Focus, please."),
    CUT(*RYAN), S("ryan", "I'm *never* telling a secret again.", "facepalm"),
] + END204
