# Flat-style school comedy: "He passed a note to his crush — the teacher read it out loud"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from steps import *
OUT = "flat_note.mp4"
TITLE = ["HE PASSED A NOTE TO HIS CRUSH", "...the teacher read it out loud"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "class_flat"; ZOOM0 = (1.05, 560, 1180)
SUBS = True; MUSIC0 = "comedy"; TITLE_BAND = True
GAP_SAY = 0.2; GAP_NARR = 0.25
VOICES = {"narr": ("am_michael", 1.08)}
SK1, SK2, SK3 = (0.99, 0.82, 0.68), (0.6, 0.4, 0.27), (0.85, 0.62, 0.45)

def T(x, voice, speed=1.08, facing=1, z=None, **look):
    d = dict(kind="teen", x=x, voice=voice, speed=speed, facing=facing, look=look)
    if z is not None: d["z"] = z
    return d
BACK = dict(desk=True, lift=300, scale=0.78)
CAST = {
    "zoe":   T(70, "af_bella", 1.1, 1, **BACK, skin=SK1, hair=(0.95, 0.75, 0.3), hair_style="long", shirt=(0.9, 0.45, 0.55)),
    "mia":   T(525, "af_kore", 1.05, -1, **BACK, skin=SK2, hair=(0.12, 0.08, 0.06), hair_style="curly", shirt=(0.35, 0.65, 0.45), collar=(1, 1, 1)),
    "sam":   T(985, "am_adam", 1.1, -1, **BACK, skin=SK3, hair=(0.45, 0.28, 0.14), hair_style="part", shirt=(0.55, 0.6, 0.65)),
    "teacher": T(1450, "bm_george", 1.0, -1, z=-150, desk=False, skin=SK1, hair=(0.62, 0.62, 0.65), hair_style="bald",
                 mustache=(0.62, 0.62, 0.65), glasses=True, eye_r=36, shirt=(0.95, 0.95, 0.92), vest=(0.55, 0.38, 0.25),
                 tie=(0.25, 0.35, 0.65), sleeve=(0.95, 0.95, 0.92), pants=(0.35, 0.33, 0.38), scale=1.08),
    "ryan":  T(290, "am_liam", 1.08, 1, desk=True, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="messy", shirt=(0.85, 0.25, 0.25), hood=True),
    "tyler": T(765, "am_echo", 1.12, -1, desk=True, skin=SK3, hair=(0.2, 0.14, 0.1), hair_style="buzz", shirt=(0.95, 0.6, 0.15), hood=True),
}
WIDE = (1.05, 540, 1180); RYAN = (2.0, 290, 1010); TYLER = (2.0, 765, 1010); MIA = (2.5, 525, 800)
TEACH = (2.0, 960, 800); TT = (1.5, 880, 980)
SCRIPT = [
    EMO("ryan", "write_nervous"), PROP("ryan", "note"),
    CUT(*RYAN), N("Ryan finally wrote a note to *Mia.*"),
    EMO("ryan", "whisper"),
    S("ryan", "Psst. Tyler. Pass this to *Mia.*", "whisper"),
    PROP("ryan", None), PROP("tyler", "note"),
    CUT(*TYLER), S("tyler", "Relax, buddy. I *got* this.", "hold_smug"),
    MOVE("teacher", 1450, 1000, 2.0, wait=False),
    CUT(*MIA), EMO("mia", "normal"), PAUSE(0.6),
    CUT(*TT), EMO("tyler", "pass_r"), PAUSE(0.9),
    PROP("tyler", None), PROP("teacher", "note"), EMO("teacher", "hold"), EMO("tyler", "stare_r"),
    S("teacher", "I'll take *that,* thank you.", "read"),
    S("tyler", "...Oops.", "nervous_r"),
    CUT(*RYAN), EMO("ryan", "shock"), PAUSE(0.5), EMO("ryan", "nervous"),
    CUT(*TEACH), S("teacher", "'Mia, will you go to the *dance* with me? Check *yes* or *no.*'", "read"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("sam", "laugh"), EMO("tyler", "laugh"),
    S("zoe", "OOOOOOH!", "laugh", tts="Ooooooh!"),
    CUT(*RYAN), S("ryan", "Can the floor *swallow* me now?", "facepalm"),
    CUT(*MIA), EMO("mia", "shy"), PAUSE(0.4),
    S("mia", "...*Yes.*", "shy", tts="Yes."),
    CUT(*RYAN), S("ryan", "Wait... *really?!*", "shock"), EMO("ryan", "joy"),
    CUT(*WIDE), EMO("zoe", "cheer"), EMO("sam", "cheer"), EMO("tyler", "cheer"),
    S("teacher", "Wonderful. Now back to *fractions.*", "annoyed"),
    CUT(*RYAN), S("ryan", "Best. Day. *Ever.*", "joy"),
] + END
