# Room 204: "He faked his mom's signature on an F — but the teacher knew his mom" (twist: Mr. Grant is Tyler's uncle;
# callback to r204_slang where Grant's nephew taught him "rizz")
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_uncle.mp4"
TITLE = ["HE FAKED HIS MOM'S SIGNATURE", "...but the teacher KNEW his mom"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    PROP("grant", "test_f"), EMO("grant", "read"),
    CUT(*GRANT), S("grant", "Tyler. Your mom *signed* your F?", "read"),
    CUT(*TYLER), S("tyler", "Yep! She was *super* proud.", "nervous"),
    CUT(*GRANT), S("grant", "Interesting. She signed it... *'Mom.'*", "read", tts="Interesting. She signed it... Mom."),
    CUT(*RYAN), S("ryan", "Bro. You signed it *MOM?*", "shock", tts="Bro. You signed it mom?"),
    CUT(*TYLER), S("tyler", "That's... her *name.*", "nervous"),
    CUT(*GRANT), PROP("grant", None), S("grant", "Funny. Because your mom is my *sister.*", "smug"),
    CUT(*WIDE), SFX("boom"), *ALL("shock"), PAUSE(0.4),
    CUT(*MIA), S("mia", "Mr. Grant is your *UNCLE?!*", "shock", tts="Mister Grant is your uncle?!"),
    CUT(*RYAN), S("ryan", "Wait... so Tyler's the nephew who taught you *rizz?!*", "shock"),
    CUT(*TYLER), S("tyler", "Uncle Grant... please don't tell *Mom.*", "facepalm"),
    CUT(*GRANT), S("grant", "Don't worry. I'll tell her at *Christmas dinner.*", "smug"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), EMO("tyler", "facepalm"), PAUSE(0.6),
] + END204
