# Room 204: "Everyone was whispering about her all day — then she found out why"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_zoe_party.mp4"
TITLE = ["EVERYONE WAS WHISPERING ABOUT HER", "...she had no idea why"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    EMO("zoe", "nervous"), EMO("mia", "whisper_r"),
    CUT(*ZOE), N("All day, everyone was whispering behind Zoe's *back.*", tts="All day, everyone was whispering behind Zoe's back."),
    CUT(*MIA), S("mia", "Psst... did you bring the *thing?*", "whisper_r"),
    CUT(*SAM), S("sam", "Shh! She'll *hear* you!", "whisper_l"),
    CUT(*ZOE), S("zoe", "Are they talking about *me?*", "sad"),
    CUT(*RYAN), S("ryan", "Zoe? Uh... we're not hiding *anything!*", "nervous"),
    CUT(*ZOE), S("zoe", "Fine. *Nobody* likes me anyway.", "sad"),
    CUT(*GRANT), PROP("grant", "cake"), EMO("grant", "hold"),
    S("grant", "Zoe? There's something for you up *front.*", "hold"),
    CUT(*WIDE), ("weather", None, None, {"mode": "confetti"}), SFX("magic"),
    EMO("mia", "cheer"), EMO("sam", "cheer"), EMO("ryan", "cheer"), EMO("tyler", "cheer"),
    S("tyler", "*SURPRISE!* Happy birthday, Zoe!", "cheer", tts="Surprise! Happy birthday, Zoe!"),
    CUT(*ZOE), S("zoe", "You guys... *remembered?!*", "joy"),
    CUT(*TYLER), S("tyler", "We were whispering about your *cake.* Ryan almost *ate* it.", "smug"),
    CUT(*RYAN), S("ryan", "It was *one* bite!", "nervous"),
] + END204
