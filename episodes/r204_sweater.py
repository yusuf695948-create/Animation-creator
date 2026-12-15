# Room 204: "She wore an ugly sweater to school — on the WRONG day" (and so did Mr. Grant). No snow: trees/stars pattern.
import sys, os, copy; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_sweater.mp4"
TITLE = ["SHE WORE AN UGLY SWEATER TO SCHOOL", "...on the WRONG day"]
CAST = cast(teacher_x=1450)
CAST["mia"]["look"].update(shirt=(0.85, 0.2, 0.25), sleeve=(0.85, 0.2, 0.25), collar=None, sweater=((1, 1, 1), (0.2, 0.65, 0.35)))
G = copy.deepcopy(CAST["grant"]); G["x"] = 1450
G["look"].update(shirt=(0.2, 0.55, 0.3), sleeve=(0.2, 0.55, 0.3), vest=None, tie=None, sweater=((0.95, 0.85, 0.3), (0.9, 0.2, 0.25)))
CAST["grant"] = G
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    EMO("mia", "stare"),
    CUT(*MIA), S("mia", "Wait... why is *nobody* else wearing a sweater?", "shock"),
    CUT(*ZOE), S("zoe", "Mia... Ugly Sweater Day is *tomorrow.*", "nervous"),
    CUT(*MIA), S("mia", "...I'm going to *disappear* now.", "shy"),
    CUT(*RYAN), S("ryan", "Does it... *jingle* when you walk?", "laugh"),
    CUT(*MIA), S("mia", "...*Maybe.*", "shy"),
    CUT(*WIDE), SFX("creak"), MOVE("grant", 1450, 1010, 1.2, wait=False), PAUSE(0.6),
    S("grant", "Good morning, class! Happy Ugly Sweater *Day!*", "cheer"),
    CUT(*WIDE), *ALL("shock"), PAUSE(0.3),
    CUT(*TYLER), S("tyler", "Mr. Grant... it's *tomorrow.*", "stare", tts="Mister Grant... it's tomorrow."),
    CUT(*GRANT), S("grant", "...Ah.", "nervous"),
    CUT(*MIA), EMO("mia", "happy"), S("mia", "It's okay, Mr. Grant. We're a *team* now.", "happy", tts="It's okay, Mister Grant. We're a team now."),
    CUT(*GRANT), S("grant", "Mia, we're the only two people here who can't read a *calendar.*", "facepalm"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"),
    CUT(*GRANT), S("grant", "Tomorrow, *everyone* wears one. Or *detention.*", "point"),
    CUT(*WIDE), *ALL("shock"), EMO("mia", "cheer"), PAUSE(0.6),
] + END204
