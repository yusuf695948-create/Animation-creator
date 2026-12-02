# Room 204: "He secretly brought his hamster to class — then it escaped"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_hamster.mp4"
TITLE = ["HE BROUGHT HIS HAMSTER TO CLASS", "...then it escaped"]
CAST = cast(teacher_x=1010)
CAST["peanut"] = dict(kind="object", x=-999, voice="am_adam", look=dict(scale=1.3), front=True)
FLOOR = (2.6, 480, 1450)
SCRIPT = [
    PROP("sam", "hamster"), EMO("sam", "hold_l"),
    CUT(*SAM), N("Sam secretly brought his hamster, *Peanut,* to school."),
    S("sam", "Shh, Peanut. Stay *quiet.*", "whisper_l"),
    CUT(*TYLER), S("tyler", "Is that a *HAMSTER?!*", "shock_r", tts="Is that a hamster?!"),
    CUT(*SAM), PROP("sam", None), SFX("whoosh"), EMO("sam", "shock", 0.6),
    PLACE("peanut", 900), PROP("peanut", "hamster"),
    CUT(*FLOOR), MOVE("peanut", 900, 80, 2.0, wait=False), N("Peanut *escaped!*"),
    CUT(*WIDE), EMO("zoe", "shock"), EMO("mia", "shock"), EMO("ryan", "shock"), EMO("tyler", "joy"),
    S("zoe", "AAAH! It's on the *FLOOR!*", "shock", tts="Aaah! It's on the floor!"),
    MOVE("peanut", 80, 960, 1.6, wait=False),
    S("grant", "Everyone *calm down!* What is going on?!", "hands_hips"),
    PLACE("peanut", -999), PROP("grant", "hamster"), EMO("grant", "hold_shock"),
    CUT(*GRANT), PAUSE(0.4),
    S("grant", "...Oh. Hello, little guy.", "hold"),
    S("grant", "Sam. Is this *yours?*", "hold"),
    CUT(*SAM), S("sam", "...His name is *Peanut.*", "nervous_l"),
    CUT(*GRANT), S("grant", "Peanut can *stay.* As our new *class pet.*", "hold"),
    CUT(*WIDE), EMO("zoe", "cheer"), EMO("mia", "cheer"), EMO("ryan", "cheer"), EMO("tyler", "cheer"), EMO("sam", "joy"),
    S("tyler", "*PEANUT! PEANUT!*", "cheer", tts="Peanut! Peanut!"),
] + END204
