# Room 204: "He texted a joke about the teacher — to the CLASS group chat"
# Tyler sends Ryan a joke ("Mr. Grant's tie looks like a pizza"), but it goes to the class chat... which Mr. Grant made.
# Twist: Grant replies that it IS a pizza tie (his 6-year-old daughter picked it) and gives a pop quiz on the slices;
# Ryan knows the answer because he counted them during the lesson — "Ryan... see me after class."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_group_chat.mp4")
TITLE = ["HE TEXTED A JOKE ABOUT THE TEACHER", "...to the CLASS group chat"]
SMS_FROM = "TYLER"
CAST = cast(teacher_x=1010)
CAST["grant"]["look"]["tie"] = (0.95, 0.62, 0.2)                  # the "pizza" tie
def INS(item, dur=3.0, scale=2.0, dy=-120): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
SCRIPT = [
    # ---- cold open: the payoff first — the teacher is reading the message out loud
    PROP("grant", "smartphone"), EMO("grant", "read"), EMO("tyler", "shock"), EMO("ryan", "shock"), EMO("mia", "shock"),
    CUT(*GRANT), SFX("boom"),
    N("Tyler sent *one* text... to the *wrong* chat.", tts="Tyler sent one text... to the wrong chat."),
    SFX("rewind"), YEAR("2 MINUTES EARLIER"), PROP("grant", None), EMO("grant", "normal"), EMO("tyler", "normal"), EMO("ryan", "normal"), EMO("mia", "normal"),
    CUT(*TYLER), PROP("tyler", "smartphone"), EMO("tyler", "hold_smug"),
    S("tyler", "Ryan's gonna *lose* it.", "hold_smug"),
    CUT(*WIDE), INS("sms:Mr. Grant's tie looks|like a PIZZA lol", 3.0), PAUSE(0.4), SFX("whoosh"), PAUSE(2.6),
    SFX("buzz"), PAUSE(0.15), SFX("buzz"), PAUSE(0.15), SFX("buzz"),
    N("Then *every* phone in the room buzzed.", tts="Then every phone in the room buzzed."),
    CUT(*MIA), S("mia", "Tyler... that was the *class* chat.", "shock"),
    CUT(*TYLER), S("tyler", "Relax. Teachers aren't *in* the class chat.", "hold_smug"),
    CUT(*SAM), S("sam", "Mr. Grant *made* the class chat.", "smug"),
    CUT(*TYLER), EMO("tyler", "hold_shock"), SFX("boom"), PAUSE(0.7),
    # ---- the teacher reads it
    CUT(*GRANT), SFX("buzz"), PROP("grant", "smartphone"), EMO("grant", "read"), PAUSE(1.0),
    N("Mr. Grant read it. *Slowly.*", tts="Mr. Grant read it. Slowly."), PAUSE(0.4),
    CUT(*WIDE), EMO("ryan", "nervous"), EMO("zoe", "nervous"), PAUSE(0.4), SFX("buzz"),
    INS("sms:@MR. GRANT;It IS a pizza tie.|My daughter picked it.|She's six.", 3.5),
    PAUSE(3.6),
    CUT(*TYLER), S("tyler", "I'm *so* sorry, Mr. Grant.", "oops"),
    CUT(*GRANT), PROP("grant", None), EMO("grant", "point"),
    S("grant", "Don't be. Pop quiz. How many *slices* are on my tie?", "point"),
    CUT(*WIDE), EMO("tyler", "nervous"), PAUSE(0.6),
    CUT(*RYAN), S("ryan", "*Twelve.* I counted during the lesson.", "smug", tts="Twelve. I counted during the lesson."),
    CUT(*GRANT), S("grant", "Correct. Ryan... see me *after class.*", "annoyed"), SFX("laugh"),
    CUT(*WIDE), EMO("tyler", "laugh"), EMO("mia", "laugh"), EMO("sam", "laugh"),
    *END204,
]
