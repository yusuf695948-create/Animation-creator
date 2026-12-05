# KIDS-CLUB: "She gave her umbrella to a stranger — the next day she walked into class"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_umbrella.mp4"
TITLE = ["SHE GAVE HER UMBRELLA TO A STRANGER", "...the next day she walked into class"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park_rain"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
WEATHER = "rain"
SK = (1.0, 0.84, 0.72)
ROSE = dict(kind="kid", x=760, voice="bf_emma", speed=1.0, facing=-1, color=(0.6, 0.35, 0.6),
            look=dict(skin=SK, hair=(0.85, 0.85, 0.88), hair_style="bun", glasses=True, jacket=(0.6, 0.4, 0.62), pants=(0.35, 0.3, 0.4),
                      mittens=SK, shoes=(0.4, 0.25, 0.2), scale=1.08))
E = emma_summer(290, 1)
L = leo_summer(-999, 1); L["look"].update(desk=True, lift=260, scale=0.85)
J = jake_kid(-999, 1, desk=True, lift=260, scale=0.85)
EC = emma_summer(-999, 1, desk=True)
CAST = {"stop": dict(kind="object", x=940, voice="am_adam", look={}), "emma": E, "emma_c": EC, "rose": ROSE, "leo": L, "jake": J}
WIDE = (1.1, 560, 1230); EMMA_C = (1.9, 300, 1100); ROSE_C = (1.8, 820, 1060)
SCRIPT = [
    PROP("stop", "bus_stop"), PROP("emma", "umbrella"), EMO("emma", "hold"), EMO("rose", "down"),
    N("It was *pouring.* Emma had her umbrella..."),
    ZOOM(1.45, 700, 1330),
    N("But the old lady at the bus stop had *nothing.*"),
    ZOOM(1.2, 560, 1300),
    S("emma", "Excuse me! Please, take my *umbrella!*", "hold"),
    S("rose", "Oh, dear... but then *you'll* get wet!", "shock"),
    PROP("emma", None), PROP("rose", "umbrella"), EMO("rose", "hold"),
    S("emma", "It's okay! I live really *close!*", "joy"),
    MOVE("emma", 290, -300, 1.4, wait=False),
    N("Emma ran home in the rain... completely *soaked.*"),
    ("weather", None, None, {"mode": "none"}),
    SCENE("classroom"),
    PLACE("stop", -999), PLACE("rose", 1150, "happy"), PROP("rose", "umbrella_closed"),
    PLACE("emma", -999), PLACE("emma_c", 300, "normal"), PLACE("leo", 470, "normal"), PLACE("jake", 150, "normal"),
    N("The next morning, the class had a *new* teacher."),
    ("bgswap", None, None, {"bg": "classroom_open"}), SFX("creak"),
    MOVE("rose", 1150, 820, 1.2),
    ("bgswap", None, None, {"bg": "classroom"}),
    S("rose", "Good morning, class! I'm Mrs. *Rose.*", "hold", tts="Good morning, class! I'm Missus Rose."),
    CUT(*EMMA_C), S("emma_c", "It's... *YOU!*", "shock", tts="It's... you!"),
    CUT(*ROSE_C), S("rose", "And I believe *this* belongs to you.", "hold"),
    CUT(*WIDE), PROP("rose", None), PROP("emma_c", "umbrella_closed"), EMO("emma_c", "joy"),
    S("rose", "Emma will be my *special helper* this week!", "happy"),
    EMO("leo", "joy"), EMO("jake", "joy"),
    S("emma_c", "Thank you, Mrs. *Rose!*", "joy", tts="Thank you, Missus Rose!"),
    N("Be kind to everyone. You never know *who* they are.", end_sting=True),
] + END
