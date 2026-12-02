# "He gave his ice cream to a crying kid — the ice cream man saw everything" (park story)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "park_icecream.mp4"
TITLE = ["HE GAVE AWAY HIS ICE CREAM", "...and someone was watching"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park_icecream"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
L = leo_summer(300, 1)
CAST = {"splat": thing(-999, "splat"), "vendor": vendor(880, -1), "leo": L, "max": max_kid(-300, 1)}
SCRIPT = [
    PROP("leo", "money"),
    N("Leo saved his allowance *all week* for this."),
    S("leo", "One *strawberry* cone, please!", "hold"),
    PROP("leo", "cone"), SFX("magic"),
    S("vendor", "Here you go, kid. *Enjoy!*", "happy"),
    EMO("leo", "joy", 0.6),
    PROP("max", "cone"), MOVE("max", -300, 520, 1.3),
    SFX("splat"), PROP("max", "cone_empty"), PLACE("splat", 600), PROP("splat", "splat"),
    EMO("max", "sad"),
    S("max", "My ice cream... I *dropped* it...", "sad"),
    ZOOM(1.55, 420, 1330),
    N("Leo looked at his cone. He had waited *all week* for it."),
    S("leo", "Hey... here. *Take mine.*", "hold"),
    PROP("leo", None), PROP("max", "cone"), EMO("max", "joy"),
    S("max", "Really? *Thank you!*", "joy"),
    ZOOM(1.2, 560, 1300), EMO("leo", "happy"),
    S("vendor", "Hey, kid! I saw that.", "point"),
    PROP("leo", "cone_double"), SFX("magic"),
    S("vendor", "A *double scoop.* On the house!", "happy"),
    S("leo", "*WHOA!* Thank you!", "joy"),
    N("Kindness always comes *back.*", end_sting=True),
] + END
