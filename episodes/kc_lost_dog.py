# KIDS-CLUB: "A lost dog followed him in the park — then an old man showed up"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_lost_dog.mp4"
TITLE = ["A LOST DOG FOLLOWED HIM", "...then an old man showed up"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; ZOOM0 = (1.2, 560, 1300); GAP_SAY = 0.22; GAP_NARR = 0.3
J = joe(1400, -1); J["look"].update(mittens=J["look"]["skin"], jacket=(0.55, 0.45, 0.7))
CAST = {"leo": leo_summer(330, 1), "buddy": dict(kind="dog", x=-300, voice="am_fenrir", speed=1.0, facing=1, color=(0.93, 0.74, 0.45)),
        "joe": J}
SCRIPT = [
    MOVE("buddy", -300, 620, 1.6, wait=False),
    N("A little dog started *following* Leo in the park."),
    S("leo", "Hey there, buddy! Where's your *owner?*", "happy"),
    S("buddy", "*Woof!*", "joy", tts="Woof!"),
    N("No collar. No name tag. Just a *hungry* little dog."),
    PROP("leo", "cookie"),
    S("leo", "Here. You can have my *cookie.*", "hold"),
    PROP("leo", None), PROP("buddy", "cookie"), EMO("buddy", "joy", 0.8), PROP("buddy", None), EMO("leo", "happy"),
    PROP("joe", "lost_poster"), MOVE("joe", 1400, 860, 1.6),
    ZOOM(1.3, 600, 1320),
    S("joe", "Excuse me... have you seen my dog? He's *all I have...*", "hold_sad"),
    EMO("buddy", "joy"), SFX("magic"),
    S("buddy", "*WOOF! WOOF!*", "joy", tts="Woof! Woof!"),
    S("joe", "*BUDDY!* You found him!", "joy", tts="Buddy! You found him!"),
    PROP("joe", "money"),
    S("joe", "Please, take the *reward.* One hundred dollars.", "hold"),
    S("leo", "No thanks, Mr. Joe. Seeing you two together is *enough.*", "happy", tts="No thanks, Mister Joe. Seeing you two together is enough."),
    PROP("joe", None),
    S("joe", "Then... will you help me walk Buddy every *Sunday?*", "happy"),
    S("leo", "*Deal!*", "joy", tts="Deal!"),
    ZOOM(1.2, 560, 1300),
    N("The best rewards aren't *money.* Would *you* take the hundred dollars?", end_sting=True),
] + END
