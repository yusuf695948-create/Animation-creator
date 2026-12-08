# Room 204: "The substitute teacher was his mom — and she brought his teddy bear"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
START_T = 0.0; GAP_SAY = 0.15; GAP_NARR = 0.2
OUT = "r204_sub_mom.mp4"
TITLE = ["THE SUBSTITUTE WAS HIS MOM", "...and she brought his TEDDY BEAR"]
CAST = cast(teacher_x=-999)
CAST["momp"] = T(1450, "af_nicole", 1.05, -1, z=-150, desk=False, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="long",
                 shirt=(0.75, 0.45, 0.7), pants=(0.3, 0.3, 0.4), shoes=(0.5, 0.25, 0.3), scale=1.05)
MOM = (2.0, 990, 800)
SCRIPT = [
    EMO("ryan", "shock"),
    CUT(*WIDE), MOVE("momp", 1450, 1010, 1.2, wait=False),
    N("Mr. Grant was sick today. The substitute walked in...", tts="Mister Grant was sick today. The substitute walked in..."),
    CUT(*RYAN), S("ryan", "Oh no. Oh *NO.*", "shock"),
    CUT(*MOM), S("momp", "Good morning, class! I'm Mrs. Parker... *Ryan's mom!*", "happy", tts="Good morning, class! I'm Missus Parker... Ryan's mom!"),
    CUT(*TYLER), S("tyler", "Your *MOM* is the sub?!", "laugh"),
    CUT(*MOM), PROP("momp", "lunchbox"), EMO("momp", "hold"),
    S("momp", "Ryan, *sweetie!* You forgot your lunch!", "hold"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("mia", "laugh"), EMO("sam", "laugh"), EMO("ryan", "facepalm"),
    CUT(*MOM), PROP("momp", "teddy"), S("momp", "And *Mr. Snuggles!*", "hold", tts="And Mister Snuggles!"),
    CUT(*RYAN), S("ryan", "*MOM!*", "facepalm", tts="Mom!"),
    CUT(*TYLER), S("tyler", "Mr. *Snuggles!* Ha!", "laugh", tts="Mister Snuggles! Ha!"),
    CUT(*MOM), PROP("momp", None), S("momp", "Tyler, your mom says you still sleep with a *nightlight.*", "hold_smug"),
    CUT(*TYLER), SFX("boom"), S("tyler", "...Okay. We're *even.*", "nervous"),
] + END204
