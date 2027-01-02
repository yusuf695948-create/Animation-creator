# Room 204: "A famous YouTuber offered $10,000 to the last one to leave the classroom — and the teacher played too"
# OUR OWN challenge YouTuber "Chase Cash" (owner asked for a real famous YouTuber — we never use real people's names/faces).
# Cold open at 9 PM: only Ryan and Mr. Grant are left. "8 AM": Chase bursts in with a giant check; Grant: "Absolutely
# not... Teachers can play too? ...I'm in." Time cuts: Tyler leaves for pizza, Zoe and Mia go home, Sam has a math contest.
# 9 PM: "Sir, don't you have a home?" — "I've been in this room for thirty years. This IS my home." Ryan runs to the
# bathroom -> the TEACHER wins. Comeback: "Finally... a raise." — Ryan: "Can I borrow twenty bucks?" — "Detention."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.0
OUT = os.environ.get("EP_OUT", "r204_last_one.mp4")
TITLE = ["LAST ONE IN CLASS WINS $10,000", "...the TEACHER played too"]
CAST = cast(teacher_x=1010)
def EMPTY(who): d = dict(CAST[who]); d["look"] = dict(d["look"], desk_only=True); d["x"] = -999; return d
for w_ in ("zoe", "mia", "sam", "tyler", "ryan"): CAST[w_ + "_e"] = EMPTY(w_)
CAST["chase"] = T(-999, "am_echo:0.5+am_puck:0.5", 1.15, -1, z=60, desk=False, skin=SK1, hair=(0.98, 0.85, 0.35), hair_style="messy",
                  shirt=(0.2, 0.82, 0.42), hood=True, pants=(0.2, 0.22, 0.3), shoes=(1, 1, 1), scale=1.02)
def INS(item, dur=3.0, scale=2.0, dy=200): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
def GONE(who): return [SFX("whoosh"), PLACE(who, -999), PLACE(who + "_e", CAST[who]["x"])]
def OUT_C(): return PLACE("chase", -999)          # Chase steps out of frame so he never blocks a close-up
def IN_C(emo="joy"): return PLACE("chase", 820, emo)
CHASE = (2.0, 820, 960); CHECK = "check:$10,000|PAY TO: THE LAST ONE IN ROOM 204"
SCRIPT = [
    # ---- cold open: 9 PM, only Ryan and Mr. Grant are left
    YEAR("9 PM"), *[x for w_ in ("zoe", "mia", "sam", "tyler") for x in (PLACE(w_, -999), PLACE(w_ + "_e", CAST[w_]["x"]))],
    EMO("ryan", "nervous"), EMO("grant", "read"), PROP("grant", "book"), PLACE("chase", 820, "hold"), PROP("chase", CHECK), CUT(*WIDE), SFX("boom"),
    N("A famous YouTuber offered *ten thousand dollars* to the last one to leave the classroom...",
      tts="A famous YouTuber offered ten thousand dollars to the last one to leave the classroom..."),
    # ---- 8 AM
    SFX("rewind"), YEAR("8 AM"), *[x for w_ in ("zoe", "mia", "sam", "tyler") for x in (PLACE(w_ + "_e", -999), PLACE(w_, CAST[w_]["x"]))],
    EMO("ryan", "normal"), EMO("grant", "normal"), PROP("grant", None), PLACE("chase", -999), PROP("chase", None), CUT(*WIDE), PAUSE(0.3),
    SFX("boom"), PLACE("chase", 820, "joy"), CUT(*CHASE),
    S("chase", "What's up, *Room 204!* I'm *Chase Cash!*", "joy", tts="What's up, Room two oh four! I'm Chase Cash!"),
    PROP("chase", CHECK), EMO("chase", "hold"), INS(CHECK), SFX("magic"),
    S("chase", "Last one to leave this room wins *TEN THOUSAND DOLLARS!*", "hold", tts="Last one to leave this room wins ten thousand dollars!"),
    CUT(*WIDE), *[EMO(w_, "joy") for w_ in ("zoe", "mia", "tyler", "ryan")], SFX("applause"), PAUSE(0.6),
    OUT_C(), CUT(*GRANT), EMO("grant", "annoyed"), S("grant", "Absolutely *not.* This is a *classroom.*", "annoyed", tts="Absolutely not. This is a classroom."),
    IN_C("smug"), CUT(*CHASE), S("chase", "Teachers can play *too.*", "smug", tts="Teachers can play too."),
    OUT_C(), CUT(*GRANT), PAUSE(0.4), EMO("grant", "smug"), S("grant", "...I'm *in.*", "smug", tts="...I'm in."), SFX("boom"),
    # ---- the hours go by
    YEAR("12 PM"), CUT(*TYLER), EMO("tyler", "happy"), S("tyler", "Free pizza in the cafeteria? ...I'm *out.*", "happy", tts="Free pizza in the cafeteria? ...I'm out."),
    CUT(*WIDE), *GONE("tyler"), PAUSE(0.4),
    YEAR("4 PM"), CUT(*ZOE), S("zoe", "My mom says *dinner.* Bye!", "normal", tts="My mom says dinner. Bye!"), *GONE("zoe"),
    CUT(*MIA), S("mia", "My cat *misses* me.", "sad", tts="My cat misses me."), *GONE("mia"),
    YEAR("7 PM"), CUT(*SAM), S("sam", "I have a math competition tomorrow.", "normal", tts="I have a math competition tomorrow."), *GONE("sam"),
    CUT(*WIDE), PAUSE(0.4),
    # ---- 9 PM: Ryan vs Mr. Grant
    YEAR("9 PM"), PROP("grant", "book"), EMO("grant", "read"), EMO("ryan", "nervous"), CUT(*RYAN),
    S("ryan", "Sir... don't you have a *home?*", "nervous", tts="Sir... don't you have a home?"),
    CUT(*GRANT), S("grant", "Ryan, I've been in this room for *thirty years.*", "read", tts="Ryan, I've been in this room for thirty years."),
    S("grant", "This *IS* my home.", "smug", tts="This is my home."), SFX("boom"),
    CUT(*RYAN), EMO("ryan", "scream"), S("ryan", "I need to *PEE!*", "scream", tts="I need to pee!"), *GONE("ryan"), PAUSE(0.3),
    IN_C("joy"), CUT(*CHASE), S("chase", "And the winner is... the *TEACHER!*", "joy", tts="And the winner is... the teacher!"), SFX("applause"),
    # ---- comeback
    OUT_C(), PROP("grant", CHECK), CUT(*GRANT), EMO("grant", "hold_happy"), S("grant", "Finally... a *raise.*", "hold_happy", tts="Finally... a raise."),
    PLACE("ryan_e", -999), PLACE("ryan", 230, "shy"), CUT(*RYAN), S("ryan", "Sir... can I borrow *twenty bucks?*", "shy", tts="Sir... can I borrow twenty bucks?"),
    CUT(*GRANT), EMO("grant", "hold_smug"), S("grant", "*Detention.*", "hold_smug", tts="Detention."), SFX("laugh"), PAUSE(0.5),
    *END204,
]
