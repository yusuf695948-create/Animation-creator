# Room 204: "The teacher tried to talk like his students — and it went SO wrong"
# Generic teen slang only (no cap, bussin', mid, rizz, W, L) — no brand/meme names.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_slang.mp4"
TITLE = ["THE TEACHER TRIED TO TALK LIKE US", "...it was SO bad"]
CAST = cast(teacher_x=1010)
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo): return [EMO(k, emo) for k in KIDS]
SCRIPT = [
    EMO("grant", "point"), *ALL("shock"),
    CUT(*GRANT), S("grant", "Good morning, my *homies!* Today's test is gonna be *bussin',* no cap!", "point",
                   tts="Good morning, my homies! Today's test is gonna be bussin', no cap!"),
    CUT(*WIDE), SFX("boom"), PAUSE(0.5),
    CUT(*TYLER), S("tyler", "Mr. Grant... are you *okay?*", "nervous", tts="Mister Grant... are you okay?"),
    CUT(*GRANT), S("grant", "I'm *vibing,* Tyler. And Ryan... your homework was *mid.*", "smug"),
    CUT(*RYAN), S("ryan", "Bro just called my homework *mid.*", "shock"),
    CUT(*MIA), S("mia", "Who *taught* you these words?!", "annoyed"),
    CUT(*GRANT), S("grant", "My nephew. He says I have *rizz.*", "smug"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), PAUSE(0.4),
    CUT(*ZOE), S("zoe", "Please... *never* say rizz again.", "facepalm"),
    CUT(*GRANT), S("grant", "Okay, fine. Then the test is... *canceled.*", "normal"),
    CUT(*WIDE), *ALL("cheer"), SFX("applause"),
    S("ryan", "*W* TEACHER!", "cheer", tts="Dub teacher!"),
    CUT(*GRANT), S("grant", "Just kidding. The test is right *now.*", "smug"),
    CUT(*WIDE), *ALL("shock"), PAUSE(0.3),
    CUT(*GRANT), S("grant", "That's an *L* for you, homies.", "point", tts="That's an L for you, homies."),
    CUT(*SAM), S("sam", "...He's *never* stopping, is he?", "facepalm"), SFX("laugh"),
] + END204
