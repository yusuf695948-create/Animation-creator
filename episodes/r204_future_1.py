# Room 204 SERIES (owner, Dec 2026): "TEXTS FROM 2036" — 5 parts, a new part only if the previous one reaches the
# view goal shown on the end card (PART 2 AT 1,000 VIEWS). Each part is a complete mini-adventure + a hook.
# Hero: Ryan. Texts come from "RYAN (2036)" — future Ryan's voice is a deeper blend.
#
# SERIES PLAN (keep the parts consistent with this):
#  1 "The first text"  — 10:15, Mr. Grant trips on a pencil, Ryan catches the mug as the text said. New texts: "In 5 days
#                         Room 204 will be GONE", "Tomorrow. Basement. Don't let anyone open the BLUE DOOR." (Sam smirks: clue)
#  2 "The blue door"   — DAY 4. The class sneaks into the basement; Tyler opens the blue door anyway -> old boiler room,
#                         a pipe bursts, they stop the flood together; on the wall: blueprints "ROOM 204 — DEMOLISH FRIDAY".
#  3 "The plan"        — DAY 3. They spy on Principal Hale and a developer: Room 204 becomes a parking garage ramp.
#                         They grab proof (photo) and escape; new text: "Don't trust Mr. Grant."
#  4 "Don't trust him" — DAY 2. The class follows Mr. Grant after school and finds he has secretly been collecting
#                         signatures to save the room, alone. The text was "wrong"? Ryan: "Then who IS sending these?"
#  5 "Ryan (2036)"     — DAY 1. The whole school + Mr. Grant + signatures save Room 204 at the board meeting.
#                         Reveal: quiet Sam sent the texts (nobody listens to the quiet kid; he rolled the pencil at 10:15).
#                         Final beat: one more text from "RYAN (2036)" arrives while Sam's hands are empty: "P.S. Study for
#                         the math test." Sam: "...That wasn't me."
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = os.environ.get("EP_OUT", "r204_future_1.mp4")
TITLE = ["RYAN GOT A TEXT FROM HIMSELF", "...from the year 2036"]; PART = "PART 1"
END_TITLE = "PART 2 AT 1,000 VIEWS"; NEXT = "FOLLOW FOR PART 2"
SMS_FROM = "RYAN (2036)"
VOICES = {"narr": ("af_heart", 1.0)}
CAST = cast(teacher_x=1250,
    future=dict(kind="object", x=-999, voice="am_michael:0.5+am_fenrir:0.5", speed=0.98, offscreen=True),
    pencil=dict(kind="object", x=868, voice="am_adam", look=dict(y=1546, scale=1.15, rot=2.17)),
    mugfly=dict(kind="object", x=-999, voice="am_adam", front=True, look=dict(y=930, scale=1.4, spin=True)),
)
CAST["ryan"]["voice"], CAST["ryan"]["speed"] = "am_michael", 1.08          # the series hero gets a better voice
def INS(item, dur=3.0, scale=2.0, dy=-120): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
FLOOR = (2.0, 930, 1400)
SCRIPT = [
    # ---- cold open: the text
    PROP("pencil", "pencil"), PROP("ryan", "smartphone"), EMO("ryan", "hold_shock"), CUT(*RYAN), SFX("buzz"),
    INS("sms:10:15. Mr. Grant drops|his mug. CATCH IT.", 4.6),
    N("Ryan got a text... from *himself.* From the year *2036.*", tts="Ryan got a text... from himself. From the year twenty thirty-six."),
    S("future", "Ten fifteen. Mr. Grant drops his mug. *Catch it.*", "normal", tts="Ten fifteen. Mister Grant drops his mug. Catch it."),
    CUT(*RYAN), S("ryan", "Ha. Very funny, *Tyler.*", "hold_smug"),
    CUT(*TYLER), S("tyler", "Bro, I don't even *have* your number.", "annoyed"),
    CUT(*ZOE), S("zoe", "Okay... that's *creepy.*", "nervous"),
    # ---- 10:15
    INS("clockd:10:14", 0.9, 1.6, -200), SFX("beep"), PAUSE(1.0),
    INS("clockd:10:15", 0.9, 1.6, -200), SFX("bell"), PAUSE(1.0),
    PROP("grant", "mug"), CUT(*WIDE), MOVE("grant", 1250, 960, 1.1, wait=False),
    S("grant", "Good morning, class! Today we're going to—", "hold"),
    CUT(*FLOOR), SFX("whoosh"), EMO("grant", "shock"), PROP("grant", None),
    S("grant", "WHOA—!", "shock", tts="Whoa!"),
    CUT(*WIDE), PLACE("mugfly", 940), PROP("mugfly", "mug"), MOVE("mugfly", 940, 300, 0.55), SFX("whoosh"),
    PLACE("mugfly", -999), PROP("ryan", "mug"), EMO("ryan", "hold_shock"), CUT(*RYAN), SFX("magic"), PAUSE(0.7),
    CUT(*WIDE), EMO("mia", "shock"), EMO("zoe", "shock"), EMO("tyler", "shock"), PAUSE(0.6),
    CUT(*GRANT), S("grant", "Ryan... how did you *know?*", "shock"),
    CUT(*RYAN), S("ryan", "Uh... *reflexes?*", "oops"),
    CUT(*MIA), S("mia", "He knew *before* it happened.", "point"),
    CUT(*SAM), EMO("sam", "smug"), PAUSE(0.8),                                    # clue for part 5: Sam rolled the pencil
    # ---- the real problem
    EMO("grant", "normal"), PROP("ryan", "smartphone"), EMO("ryan", "hold"), CUT(*RYAN), SFX("buzz"),
    INS("sms:Good catch.|In 5 days, Room 204|will be GONE.", 3.4),
    S("future", "Good catch. In five days, Room 204 will be *gone.*", "normal", tts="Good catch. In five days, Room two oh four will be gone."), SFX("boom"),
    CUT(*RYAN), S("ryan", "Gone?! What do you mean, *gone?!*", "hold_shock"),
    CUT(*TYLER), S("tyler", "Like... no more school? *Nice.*", "smug"),
    CUT(*ZOE), S("zoe", "*Tyler!*", "annoyed"),
    SFX("buzz"), INS("sms:Tomorrow. Basement.|Don't let anyone open|the BLUE DOOR.", 3.7),
    S("future", "Tomorrow. The basement. Don't let anyone open the *blue door.*", "normal"),
    CUT(*TYLER), S("tyler", "So... we're *definitely* opening the blue door.", "smug"),
    CUT(*RYAN), EMO("ryan", "hold_shock"),
    N("Who's *really* sending these texts? Part 2... at *1,000 views.*", tts="Who's really sending these texts? Part two... at one thousand views."),
    ("end", None, None, {"dur": 2.4}),
]
