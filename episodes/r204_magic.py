# Room 204: "He tried a magic trick to impress his crush — it hit the teacher"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_magic.mp4"
TITLE = ["HE TRIED A MAGIC TRICK ON HIS CRUSH", "...it did NOT go as planned"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    EMO("grant", "write"),
    CUT(*RYAN), PROP("ryan", "pencil"), EMO("ryan", "hold_r"),
    S("ryan", "Hey, Mia. Want to see some *magic?*", "hold_smug"),
    CUT(*MIA), S("mia", "...Okay?", "stare"),
    CUT(*RYAN), S("ryan", "I will make this pencil... *DISAPPEAR!*", "hold_smug"),
    EMO("ryan", "raise"), SFX("whoosh"), PROP("ryan", None), PAUSE(0.4),
    CUT(*RYAN), S("ryan", "*Ta-daaa!*", "cheer", tts="Ta-daaa!"),
    SFX("thud"), CUT(*GRANT), EMO("grant", "shock", 0.5),
    PROP("grant", "pencil"), EMO("grant", "hold"),
    S("grant", "Impressive. It *reappeared.* On my *head.*", "annoyed"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("sam", "laugh"), EMO("tyler", "laugh"),
    CUT(*RYAN), S("ryan", "Is that... *part* of the trick?", "nervous"),
    CUT(*MIA), EMO("mia", "laugh"), S("mia", "Okay, that was *actually* funny.", "laugh"),
    CUT(*RYAN), S("ryan", "Totally *planned* that.", "smug"),
] + END204
