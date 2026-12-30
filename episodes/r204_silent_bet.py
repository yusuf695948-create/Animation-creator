# Room 204: "He bet he could stay quiet for ONE lesson — then the teacher offered him an A"
# Tyler bets Ryan can't stay silent for one lesson (loser buys lunch for a week). Mr. Grant finds out and tempts Ryan:
# a free A if he answers "2 + 2". Ryan holds... and breaks: "FOUR!" Tyler wins — twist: Mr. Grant says betting in his class
# costs Tyler too: he buys lunch for the WHOLE class. Comeback: "Can I stay quiet now?" — "Best idea all day."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_silent_bet.mp4")
TITLE = ["HE BET HE COULD STAY QUIET", "...for ONE lesson"]
CAST = cast(teacher_x=1010)
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    # ---- cold open: Ryan about to explode, the A+ in Mr. Grant's hand
    PROP("grant", "test_aplus"), EMO("grant", "smug"), EMO("ryan", "nervous"), EMO("tyler", "smug"),
    CUT(*RYAN), SFX("boom"),
    N("Ryan bet he could stay quiet for *one* lesson...", tts="Ryan bet he could stay quiet for one lesson..."),
    SFX("rewind"), YEAR("THIS MORNING"), PROP("grant", None), EMO("grant", "normal"), EMO("ryan", "normal"), EMO("tyler", "normal"),
    CUT(*TYLER), S("tyler", "Bet you can't stay quiet for *one* lesson. Loser buys lunch for a *week.*", "smug",
                   tts="Bet you can't stay quiet for one lesson. Loser buys lunch for a week."),
    CUT(*RYAN), S("ryan", "*Easy.* Starting... *now.*", "smug", tts="Easy. Starting... now."), EMO("ryan", "cross"), SFX("click"),
    # ---- the lesson
    SFX("bell"), CUT(*GRANT), S("grant", "Ryan. Read question one, please.", "point"),
    CUT(*RYAN), EMO("ryan", "shrug"), SFX("whoosh"), PAUSE(0.7),
    CUT(*TYLER), EMO("tyler", "whisper"), S("tyler", "He made a *bet,* sir. Lunch for a week.", "whisper", tts="He made a bet, sir. Lunch for a week."),
    CUT(*GRANT), EMO("grant", "smug"), S("grant", "Oh, *did* he?", "smug", tts="Oh, did he?"),
    PROP("grant", "test_aplus"), SFX("magic"), S("grant", "Then a *free A* on Friday's test... for whoever answers this.", "smug",
                                                 tts="Then a free A on Friday's test... for whoever answers this."),
    CUT(*FRONT), S("grant", "What is two plus *two?*", "point", tts="What is two plus two?"),
    CUT(*RYAN), EMO("ryan", "nervous"), SFX("click"), PAUSE(0.9),
    CUT(*MIA), EMO("mia", "raise"), S("mia", "Fo—", "raise", tts="Fo"),
    CUT(*GRANT), S("grant", "Only *Ryan* can answer.", "point", tts="Only Ryan can answer."),
    CUT(*RYAN), EMO("ryan", "scream"), SFX("click"), PAUSE(0.8),
    S("ryan", "*FOUR!!!* It's FOUR!", "scream", tts="Four!!! It's four!"), SFX("boom"),
    CUT(*TYLER), EMO("tyler", "cheer"), S("tyler", "*Lunch for a week!*", "cheer", tts="Lunch for a week!"), SFX("laugh"),
    # ---- the twist
    CUT(*GRANT), PROP("grant", None), EMO("grant", "hands_hips"),
    S("grant", "Not so fast, Tyler. Betting in *my* class?", "annoyed", tts="Not so fast, Tyler. Betting in my class?"),
    S("grant", "You're buying lunch for the *whole class.*", "smug", tts="You're buying lunch for the whole class."),
    CUT(*WIDE), EMO("zoe", "cheer"), EMO("mia", "cheer"), EMO("sam", "cheer"), EMO("ryan", "laugh"), EMO("tyler", "shock"), SFX("laugh"), PAUSE(0.8),
    # ---- comeback
    CUT(*TYLER), EMO("tyler", "sad"), S("tyler", "...Can I stay quiet *now?*", "sad", tts="Can I stay quiet now?"),
    CUT(*GRANT), S("grant", "Best idea *all day.*", "smug", tts="Best idea all day."), SFX("laugh"),
    *END204,
]
