# Room 204: "He let an AI write his essay — Mr. Grant read it OUT LOUD"
# Ryan's "My summer" essay says he flew to Mars and fought a robot. Mia's essay says the SAME thing — she used the same
# AI. Twist: Mr. Grant asked that AI to grade them too, and it gave them both an A+. "So we pass?" — "No. I don't trust it either."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_ai_essay.mp4")
TITLE = ["HE LET AN AI WRITE HIS ESSAY", "...the teacher read it OUT LOUD"]
CAST = cast(teacher_x=1010)
def INS(item, dur=3.0, scale=2.4, dy=-60): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
ESSAY = "note:MY SUMMER  by Ryan|I flew to MARS.|I fought a giant robot.|Then I saved the planet.|The end."
SCRIPT = [
    # ---- cold open: the payoff first
    PROP("grant", "paper"), EMO("grant", "read"), EMO("ryan", "shock"), EMO("tyler", "laugh"), EMO("sam", "laugh"),
    CUT(*GRANT), SFX("laugh"),
    N("Ryan let an *AI* write his essay...", tts="Ryan let an AI write his essay..."),
    SFX("rewind"), YEAR("LAST NIGHT"), PROP("grant", None), EMO("grant", "normal"), EMO("ryan", "normal"), EMO("tyler", "normal"), EMO("sam", "normal"),
    CUT(*RYAN), PROP("ryan", "smartphone"), EMO("ryan", "hold_smug"),
    S("ryan", "Essay about my summer? *Easy.* Make it *exciting.*", "hold_smug", tts="Essay about my summer? Easy. Make it exciting."),
    SFX("magic"), PAUSE(0.3), S("ryan", "Done in *five seconds.*", "hold_happy", tts="Done in five seconds."),
    # ---- the next day
    SFX("bell"), YEAR("THE NEXT DAY"), PROP("ryan", None), EMO("ryan", "smug"),
    CUT(*GRANT), PROP("grant", "paper"), EMO("grant", "read"), S("grant", "Ryan. Let's read yours *out loud.*", "read"),
    CUT(*WIDE), INS(ESSAY, 3.6, 3.4, 330), PAUSE(3.7),
    CUT(*GRANT), S("grant", "You flew to *Mars?*", "read"),
    CUT(*RYAN), S("ryan", "It was a... *long* summer.", "nervous"),
    CUT(*TYLER), S("tyler", "Bro, you *never* left your *room!*", "laugh"), SFX("laugh"),
    # ---- the twist #1
    CUT(*GRANT), S("grant", "Strange. Mia *also* flew to Mars...", "read", tts="Strange. Mia also flew to Mars..."),
    S("grant", "...and fought the *same* robot.", "point", tts="...and fought the same robot."),
    CUT(*MIA), EMO("mia", "shock"), SFX("boom"), PAUSE(0.6),
    CUT(*RYAN), EMO("ryan", "shock"), S("ryan", "You used it *too?!*", "shock"),
    CUT(*MIA), S("mia", "It was *one* essay! I was *busy!*", "annoyed"),
    # ---- the twist #2
    CUT(*GRANT), S("grant", "Don't worry. I asked the same AI to *grade* them.", "smug", tts="Don't worry. I asked the same AI to grade them."),
    PROP("grant", "test_aplus"), SFX("magic"), S("grant", "You both got an *A plus.*", "smug", tts="You both got an A plus."),
    CUT(*RYAN), S("ryan", "So... we *pass?*", "happy"),
    CUT(*GRANT), PROP("grant", "test_f"), SFX("boom"), S("grant", "No. I don't trust it *either.*", "annoyed"), SFX("laugh"),
    CUT(*WIDE), EMO("tyler", "laugh"), EMO("sam", "laugh"), EMO("zoe", "laugh"),
    *END204,
]
