# KIDS-CLUB "Famous people in 60 seconds": Thomas Edison.
# Facts used (well documented): born 1847 in Milan, Ohio; a teacher called him "addled" and he left school after
# about three months; his mother taught him at home; at 12 he sold newspapers on trains and kept a small lab in a
# baggage car; 1877 phonograph, first recording "Mary had a little lamb"; 1879 carbon-filament bulb burned 13+ hours
# after testing thousands of materials; 1,093 U.S. patents.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "bio_edison.mp4"
TITLE = ["HIS TEACHER SAID HE COULDN'T LEARN", "...then he lit up the world"]
PART = ""; END_TITLE = "WHO'S NEXT?"; NEXT = "FOLLOW FOR MORE"
BG = "lab_dark"; ZOOM0 = (1.5, 560, 1330)
GAP_SAY = 0.25; GAP_NARR = 0.3
VOICES = {"narr": ("am_michael", 1.06)}
SK = (1.0, 0.84, 0.72); HAIR = (0.3, 0.2, 0.12)
TOM = dict(kind="kid", x=-999, voice="am_puck", speed=1.1, facing=1, color=(0.55, 0.35, 0.2),
           look=dict(skin=SK, hair=HAIR, hair_style="short", jacket=(0.55, 0.38, 0.22), collar=(1, 1, 1), pants=(0.25, 0.25, 0.3),
                     mittens=SK, shoes=(0.25, 0.18, 0.12)))
EDISON = dict(kind="kid", x=540, voice="am_eric", speed=1.0, facing=1, color=(0.25, 0.25, 0.35),
              look=dict(skin=SK, hair=HAIR, hair_style="short", jacket=(0.18, 0.18, 0.22), collar=(1, 1, 1), tie=(0.6, 0.12, 0.15),
                        pants=(0.18, 0.18, 0.22), mittens=SK, shoes=(0.12, 0.1, 0.1), scale=1.15))
TEACH = teacher(-999, -1, lift=0, jacket=(0.3, 0.3, 0.35), tie=(0.15, 0.15, 0.2), glasses=False)
MOM = mom_summer(-999, -1, skin=SK, mittens=SK, hair=(0.35, 0.22, 0.12), jacket=(0.45, 0.3, 0.55))
CAST = {"tom": TOM, "edison": EDISON, "teacher": TEACH, "mom": MOM,
        "phono": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1178, scale=1.0))}
def YEAR(y): return ("year", None, y, {})
def SWAP(bg): return ("bgswap", None, None, {"bg": bg})
SCRIPT = [
    PROP("edison", "bulb_off"), EMO("edison", "hold"),
    N("This man made the world *light up.*"),
    SWAP("lab"), PROP("edison", "bulb_on"), SFX("magic"), EMO("edison", "joy", 0.8),
    N("But as a boy, his teacher said he *couldn't learn.*"),
    SCENE("paper"), YEAR("1847"), ZOOM(1.3, 540, 1350),
    PLACE("edison", -999), PLACE("tom", 540, "wave"), PROP("tom", None),
    N("Meet Thomas *Edison.* Born in 1847, in Ohio."),
    YEAR("1854"), MOVE("teacher", 1400, 820, 1.2, wait=False), EMO("tom", "wave"),
    N("At school, Tom asked *so many* questions..."),
    MOVE("tom", 540, 330, 0.8),
    S("teacher", "This boy is *addled.* He can't learn!", "hands_hips", tts="This boy is addled. He can't learn!"),
    EMO("tom", "sad"),
    MOVE("teacher", 820, 1400, 1.0, wait=False), MOVE("mom", 1400, 760, 1.2),
    S("mom", "Then *I* will teach him myself.", "determined"),
    PROP("tom", "book"), EMO("tom", "hold"),
    N("So his mom taught him at home. He read *everything.*"),
    YEAR("1859"), MOVE("mom", 760, 1400, 1.0, wait=False), PROP("tom", "newspaper"), EMO("tom", "joy"),
    N("At twelve, he sold newspapers on trains... and did *experiments* in the baggage car!"),
    SCENE("lab"), YEAR("1877"), ZOOM(1.3, 600, 1330),
    PLACE("tom", -999), PLACE("edison", 330, "point"), PROP("edison", None), PLACE("phono", 820), PROP("phono", "phonograph"),
    N("In 1877, he built a machine that could *record sound.*"),
    S("edison", "*Mary had a little lamb...*", "happy", tts="Mary had a little lamb..."),
    N("The first recorded words: a *nursery rhyme!*"),
    SWAP("lab_dark"), YEAR("1879"), PLACE("phono", -999), PLACE("edison", 540, "hold"), PROP("edison", "bulb_off"), ZOOM(1.5, 560, 1330),
    N("Next: a light bulb that *lasts.* He tested *thousands* of materials."),
    PROP("edison", "bulb_pop"), SFX("thud"), EMO("edison", "sad"),
    S("edison", "Not yet. *Again.*", "determined"),
    PROP("edison", "bulb_off"), PAUSE(0.4),
    SWAP("lab"), PROP("edison", "bulb_on"), SFX("magic"), EMO("edison", "joy"),
    N("Then it glowed for over *thirteen hours!*"),
    ("stat", None, None, {"value": 1093, "label": "PATENTS", "dur": 3.4}),
    N("By the end of his life, Edison had *1,093* patents."),
    N("Not bad for a kid who *couldn't learn.*", end_sting=True),
    N("Who should we do *next?* Comment below!"),
    ("end", None, None, {"dur": 2.2}),
]
