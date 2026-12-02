# "A little boy was lost in the park — everyone walked past" (park story)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "park_lost.mp4"
TITLE = ["A LITTLE BOY WAS LOST", "...everyone walked past him"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
L = leo_summer(-300, 1)
CAST = {"max": max_kid(560, -1), "leo": L, "emma": emma_summer(-300, 1),
        "mom": mom_summer(1400, -1, skin=(1.0, 0.84, 0.72), mittens=(1.0, 0.84, 0.72), hair=(0.75, 0.55, 0.25), jacket=(0.3, 0.7, 0.35))}
SCRIPT = [
    EMO("max", "sad"),
    N("A little boy was *crying* in the park."),
    N("People walked by... but *nobody* stopped."),
    MOVE("leo", -300, 300, 1.4),
    S("leo", "Hey, buddy. Are you *okay?*", "happy"),
    S("max", "I can't find my *mom...*", "sad"),
    ZOOM(1.5, 430, 1330),
    S("leo", "Don't worry. We'll find her *together.*", "determined"),
    S("leo", "What does your mom look like?", "normal"),
    EMO("max", "down"),
    S("max", "She has a *green* shirt... and her hair is in a *bun.*", "down"),
    ZOOM(1.2, 560, 1300),
    MOVE("emma", -300, 130, 1.0),
    S("emma", "Leo! I saw a lady like that by the *slide!*", "point"),
    MOVE("mom", 1400, 860, 1.2),
    S("mom", "*MAX!* Oh, thank goodness!", "shock"),
    S("max", "*MOM!*", "joy"),
    MOVE("max", 560, 700, 0.6), EMO("max", "joy"), EMO("mom", "joy", 0.6),
    S("mom", "Thank you *so* much, kids. You're heroes.", "happy"),
    S("leo", "Anyone would do it!", "happy"),
    N("But *not* everyone did. Would *you* stop to help?", end_sting=True),
] + END
