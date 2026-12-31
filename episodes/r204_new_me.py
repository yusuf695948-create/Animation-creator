# Room 204 (New Year, no snow): "He came back after New Year's as a NEW PERSON — then his mom texted the teacher"
# Ryan shows up early in a tie and glasses: "New year, new me." He answers a trick question (capital of Australia: Canberra)
# and even says no to free pizza. Twist: Mr. Grant gets a text from Ryan's mom — if Ryan stays perfect until 3 PM, he gets
# a new phone. "Tell her I'm perfect!" — Grant types "He's perfect... at pretending." Comeback: the tie comes off —
# "Is the pizza still there?" — Tyler: "There was never any pizza."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_new_me.mp4")
TITLE = ["NEW YEAR, NEW ME", "...then his MOM texted the teacher"]
NEWRYAN = T(230, "am_liam", 1.08, 1, desk=True, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="part", shirt=(0.96, 0.96, 0.98),
            tie=(0.2, 0.3, 0.62), glasses=True, collar=(1, 1, 1))
CAST = cast(teacher_x=1010, ryan=NEWRYAN)
CAST["ryan_old"] = dict(cast()["ryan"], x=-999)
def INS(item, dur=3.4, scale=2.0, dy=-120): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def YEAR(y): return ("year", None, y, {})
SMS = "sms:@RYAN'S MOM;Is he still perfect?|If he lasts till 3 PM|he gets the NEW PHONE."
SCRIPT = [
    # ---- cold open: the new Ryan, the whole class in shock
    EMO("ryan", "raise"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("zoe", "shock"), EMO("grant", "shock"),
    CUT(*WIDE), SFX("boom"),
    N("Ryan came back after New Year's... as a *completely new person.*", tts="Ryan came back after New Year's... as a completely new person."),
    SFX("rewind"), YEAR("THIS MORNING"), EMO("ryan", "smug"), EMO("tyler", "normal"), EMO("mia", "normal"), EMO("sam", "normal"), EMO("zoe", "normal"),
    CUT(*GRANT), S("grant", "Ryan? You're... *early.* Are you *sick?*", "shock", tts="Ryan? You're... early. Are you sick?"),
    CUT(*RYAN), S("ryan", "New year, new *me,* sir.", "smug", tts="New year, new me, sir."),
    CUT(*TYLER), S("tyler", "Bro is wearing a *tie.*", "shock", tts="Bro is wearing a tie."),
    # ---- the tests
    CUT(*GRANT), EMO("grant", "point"), S("grant", "Fine. What's the capital of *Australia?*", "point", tts="Fine. What's the capital of Australia?"),
    CUT(*RYAN), EMO("ryan", "raise"), S("ryan", "*Canberra.* Not Sydney. Everyone gets that wrong.", "raise", tts="Canberra. Not Sydney. Everyone gets that wrong."),
    SFX("magic"), CUT(*MIA), EMO("mia", "shock"), S("mia", "Who *ARE* you?!", "shock", tts="Who are you?!"),
    CUT(*TYLER), EMO("tyler", "whisper"), S("tyler", "Bro... free *pizza* in the cafeteria. *Now.*", "whisper", tts="Bro... free pizza in the cafeteria. Now."),
    CUT(*RYAN), EMO("ryan", "smug"), S("ryan", "No thanks. Pizza was the *old* me.", "smug", tts="No thanks. Pizza was the old me."),
    CUT(*WIDE), SFX("boom"), EMO("tyler", "shock"), EMO("mia", "shock"), EMO("sam", "shock"), EMO("zoe", "shock"), PAUSE(0.7),
    # ---- the twist: a text from Mom
    CUT(*GRANT), SFX("buzz"), PROP("grant", "smartphone"), EMO("grant", "hold"), INS(SMS), PAUSE(3.4),
    S("grant", "It's your *mom.* A new phone... if you're perfect until *3 PM.*", "smug", tts="It's your mom. A new phone... if you're perfect until three P M."),
    SFX("laugh"), CUT(*RYAN), EMO("ryan", "nervous"), S("ryan", "Sir. *Please.* Tell her I'm *perfect.*", "nervous", tts="Sir. Please. Tell her I'm perfect."),
    CUT(*GRANT), SFX("click"), S("grant", "Sure. *He's perfect...*", "smug", tts="Sure. He's perfect..."),
    CUT(*RYAN), EMO("ryan", "happy"), PAUSE(0.3),
    CUT(*GRANT), S("grant", "...at *pretending.*", "smug", tts="...at pretending."), SFX("whoosh"),
    CUT(*RYAN), EMO("ryan", "scream"), S("ryan", "*NOOOO!*", "scream", tts="Noooo!"), SFX("laugh"),
    # ---- comeback: the old Ryan is back
    PLACE("ryan", -999), PLACE("ryan_old", 230, "smug"), CUT(*RYAN), SFX("whoosh"),
    S("ryan_old", "Okay, old me is *back.* Is the pizza still there?", "smug", tts="Okay, old me is back. Is the pizza still there?"),
    CUT(*TYLER), S("tyler", "There was *never* any pizza.", "laugh", tts="There was never any pizza."),
    CUT(*RYAN), EMO("ryan_old", "facepalm"), SFX("laugh"), PAUSE(0.6),
    *END204,
]
