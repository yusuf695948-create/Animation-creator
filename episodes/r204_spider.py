# Room 204: "He said he's afraid of NOTHING — then Sam brought a spider"
# Tyler brags he fears nothing; Sam's rubber spider makes him scream; then a REAL spider drops in front of Sam —
# Sam panics and Tyler calmly catches it with a mug. Twist: Tyler only fears FAKE spiders ("Fake ones have no respect").
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2; YEAR_HOLD = 2.5
OUT = os.environ.get("EP_OUT", "r204_spider.mp4")
TITLE = ["HE SAID HE'S AFRAID OF NOTHING", "...then Sam brought a spider"]
CAST = cast(teacher_x=1010,
    rubber=dict(kind="object", x=520, voice="am_adam", front=True, look=dict(y=1222, scale=1.15)),      # on Tyler's desk
    real=dict(kind="object", x=690, voice="am_adam", front=True, look=dict(y=700, scale=0.9)),           # hangs in front of Sam's face
)
DESK = (2.0, 600, 1060)
SCRIPT = [
    # ---- cold open: the payoff first
    PROP("rubber", "spider"), EMO("tyler", "scream"), EMO("ryan", "laugh"), EMO("mia", "laugh"),
    CUT(*DESK), SFX("scream"),
    N("Tyler said he was afraid of *nothing.*", tts="Tyler said he was afraid of nothing."),
    SFX("rewind"), ("year", None, "5 MINUTES EARLIER", {}), PROP("rubber", None), EMO("ryan", "normal"), EMO("mia", "normal"),
    CUT(*TYLER), S("tyler", "Spiders? Snakes? Please. I'm afraid of *nothing.*", "smug"),
    CUT(*MIA), S("mia", "Nothing? *Really?*", "annoyed"),
    CUT(*SAM), S("sam", "Let's *test* that.", "smug"), PROP("rubber", "spider"), SFX("whoosh"),
    CUT(*DESK), EMO("tyler", "normal"), PAUSE(0.5), EMO("tyler", "stare"), PAUSE(0.4),
    EMO("tyler", "scream"), SFX("scream"), PAUSE(0.9),
    CUT(*WIDE), SFX("laugh"), EMO("ryan", "laugh"), EMO("zoe", "laugh"), EMO("mia", "laugh"),
    S("ryan", "Bro just hit a note only *dolphins* can hear!", "laugh"),
    CUT(*DESK), EMO("tyler", "nervous"), S("sam", "Relax. It's *rubber.*", "smug"),
    CUT(*TYLER), PROP("rubber", None), S("tyler", "I... *knew* that. I was *acting.*", "nervous"),
    CUT(*GRANT), S("grant", "Very convincing, Tyler. Now, the *test—*", "annoyed"),
    # ---- the twist: a real one
    PROP("real", "spider_thread"), CUT(*SAM), SFX("creak"),
    ("track", None, None, {"name": "spider", "to": 0.0, "dur": 1.4}),
    N("Then a *real* one came down.", tts="Then a real one came down."), PAUSE(0.2),
    EMO("sam", "stare"), PAUSE(0.4), SFX("scream"), S("sam", "IT'S *REAL!* IT'S *REAL!*", "scream", tts="It's real! It's real!"),
    CUT(*WIDE), EMO("zoe", "shock"), EMO("mia", "shock"), EMO("ryan", "shock"), EMO("tyler", "normal"), PAUSE(0.5),
    CUT(*SAM), PROP("real", None), EMO("sam", "stare"), SFX("clang"), PAUSE(0.4),
    CUT(*TYLER), PROP("tyler", "mug"), S("tyler", "Relax. I'll take him *outside.*", "hold_smug"),
    CUT(*SAM), S("sam", "You're scared of a *fake* spider... but not a *real* one?!", "shock"),
    CUT(*TYLER), S("tyler", "Fake ones have no *respect.*", "hold_smug"), SFX("laugh"),
    CUT(*GRANT), S("grant", "Tyler... that's *my* mug.", "point"),
    CUT(*TYLER), S("tyler", "Not anymore. It's *his* house now.", "hold_smug"), SFX("laugh"),
] + END204
