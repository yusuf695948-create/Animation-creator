# Room 204: "He got the teacher in Secret Santa — and the teacher got HIM" (confiscated phone comes back... dead)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_secret_santa.mp4"
TITLE = ["HE GOT THE TEACHER IN SECRET SANTA", "...and the teacher got HIM"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
def DAY(d): return ("year", None, d, {})
SCRIPT = [
    PROP("tyler", "slip"), EMO("tyler", "hold_shock"),
    CUT(*TYLER), S("tyler", "No no no... I got *Mr. Grant* for Secret Santa!", "hold_shock", tts="No no no... I got Mister Grant for Secret Santa!"),
    CUT(*RYAN), S("ryan", "Ha! What do you even *buy* a teacher?", "laugh"),
    CUT(*ZOE), S("zoe", "Teachers *love* mugs. It's science.", "smug"),
    SFX("whoosh"), DAY("FRIDAY: GIFT DAY"), PROP("tyler", None), EMO("tyler", "nervous"), PROP("grant", "mug"), EMO("grant", "hold_smug"),
    CUT(*GRANT), S("grant", "*'World's Okayest Teacher.'* ...Thank you, Tyler.", "hold_smug", tts="World's okayest teacher. ...Thank you, Tyler."),
    CUT(*TYLER), S("tyler", "It was on *sale.*", "nervous"),
    CUT(*GRANT), PROP("grant", "gift"), EMO("grant", "hold"), S("grant", "Well... *I* drew your name too. Here.", "hold"),
    CUT(*TYLER), PROP("grant", None), PROP("tyler", "phone"), SFX("magic"),
    S("tyler", "MY PHONE! You took it in *September!*", "hold_shock", tts="My phone! You took it in September!"),
    CUT(*WIDE), *ALL("cheer"), SFX("applause"),
    S("tyler", "Best. Teacher. *EVER!*", "cheer", tts="Best. Teacher. Ever!"),
    CUT(*GRANT), S("grant", "It's dead, by the way. Since *October.*", "smug"),
    CUT(*TYLER), EMO("tyler", "hold"), S("tyler", "...World's *okayest* teacher.", "annoyed"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), EMO("tyler", "facepalm"), PAUSE(0.6),
] + END204
