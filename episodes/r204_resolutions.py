# Room 204 (New Year, no snow): "Nobody had EVER heard the teacher laugh — then he opened the resolution box"
# Last January the class wrote resolutions and Mr. Grant locked them away. One year later he reads them: Tyler's
# "get an A in math" (got a C), Mia's "stop saying literally", Ryan's "make Mr. Grant laugh" (fails, crickets).
# Twist: the last unsigned note is Mr. Grant's own — "Survive Room 204." "Did it work?" "...Barely." — and he LAUGHS.
# Ryan's resolution completes at the last second. Comeback: "That was a cough."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_resolutions.mp4")
TITLE = ["NOBODY HAD EVER HEARD HIM LAUGH", "...until he opened the box"]
CAST = cast(teacher_x=1010)
def INS(item, dur=2.6, scale=3.0, dy=300): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    # ---- cold open: Mr. Grant laughing, Ryan cheering
    PROP("grant", "paper"), EMO("grant", "laugh"), EMO("ryan", "cheer"), EMO("tyler", "shock"), EMO("mia", "shock"),
    CUT(*GRANT), SFX("boom"),
    N("Nobody in Room 204 had *ever* heard Mr. Grant laugh...", tts="Nobody in Room 204 had ever heard Mr. Grant laugh..."),
    SFX("rewind"), YEAR("LAST JANUARY"), PROP("grant", None), EMO("grant", "normal"), EMO("ryan", "normal"), EMO("tyler", "normal"), EMO("mia", "normal"),
    CUT(*GRANT), S("grant", "Write *one* New Year's resolution. I'll open them in *one year.*", "point",
                   tts="Write one New Year's resolution. I'll open them in one year."),
    CUT(*RYAN), EMO("ryan", "write"), S("ryan", "Mine: make Mr. Grant *laugh.* Easy.", "smug", tts="Mine: make Mister Grant laugh. Easy."),
    CUT(*TYLER), S("tyler", "Bro. He has *never* laughed. *Ever.*", "annoyed", tts="Bro. He has never laughed. Ever."),
    # ---- one year later
    SFX("bell"), YEAR("ONE YEAR LATER"), EMO("ryan", "normal"),
    CUT(*GRANT), PROP("grant", "paper"), EMO("grant", "read"), S("grant", "Tyler: *get an A in math.* You got a *C.*", "read",
                                                                 tts="Tyler: get an A in math. You got a C."),
    CUT(*TYLER), S("tyler", "A C is just an A that *gave up.*", "shrug", tts="A C is just an A that gave up."), SFX("laugh"),
    CUT(*GRANT), S("grant", "Mia: *stop saying literally.*", "read", tts="Mia: stop saying literally."),
    CUT(*MIA), S("mia", "I *literally* did!", "happy", tts="I literally did!"), SFX("laugh"),
    CUT(*GRANT), S("grant", "Ryan: make Mr. Grant *laugh.*", "read", tts="Ryan: make Mister Grant laugh."), EMO("grant", "annoyed"), S("grant", "Failed.", "annoyed"),
    CUT(*RYAN), EMO("ryan", "nervous"), S("ryan", "Wait! Why did the teacher wear *sunglasses?* His class was so *bright!*", "point",
                                           tts="Wait! Why did the teacher wear sunglasses? His class was so bright!"),
    CUT(*GRANT), SFX("cricket"), PAUSE(1.1), S("grant", "...Failed *again.*", "annoyed", tts="Failed again."),
    # ---- the twist
    EMO("grant", "read"), S("grant", "Last one. No name. *Survive Room 204.*", "read", tts="Last one. No name. Survive Room 204."),
    CUT(*TYLER), S("tyler", "Who wrote *that?*", "shock"),
    CUT(*GRANT), EMO("grant", "shy"), S("grant", "...I did.", "shy", tts="I did."),
    CUT(*RYAN), S("ryan", "Did it *work?*", "think"),
    CUT(*GRANT), EMO("grant", "normal"), PAUSE(0.5), S("grant", "...*Barely.*", "smug", tts="Barely."),
    EMO("grant", "laugh"), SFX("laugh"), SFX("boom"), PAUSE(0.4),
    CUT(*WIDE), EMO("ryan", "cheer"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("zoe", "shock"),
    S("ryan", "He *LAUGHED!* Resolution *complete!*", "cheer", tts="He laughed! Resolution complete!"),
    # ---- comeback
    CUT(*GRANT), EMO("grant", "annoyed"), S("grant", "That was a *cough.*", "annoyed", tts="That was a cough."), SFX("laugh"),
    *END204,
]
