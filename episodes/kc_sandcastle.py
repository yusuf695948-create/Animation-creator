# KIDS-CLUB: "A little kid destroyed his sandcastle — then he did something nobody expected"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_sandcastle.mp4"
TITLE = ["A KID DESTROYED HIS SANDCASTLE", "...then he did something unexpected"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "beach"; ZOOM0 = (1.2, 560, 1320); GAP_SAY = 0.22; GAP_NARR = 0.3
SKJ = (0.95, 0.75, 0.6)
JUDGE = dict(kind="kid", x=1400, voice="am_onyx", speed=1.0, facing=-1, color=(0.85, 0.2, 0.2),
             look=dict(skin=SKJ, hair=(0.3, 0.2, 0.12), hair_style="short", cap=(0.95, 0.25, 0.25), jacket=(0.95, 0.25, 0.25),
                       collar=(1, 1, 1), pants=(0.95, 0.85, 0.3), mittens=SKJ, shoes=(0.95, 0.95, 0.95), scale=1.12))
def OBJ(x, front=False): return dict(kind="object", x=x, voice="am_adam", look={}, front=front)
CAST = {"castle": OBJ(620), "ball": OBJ(-300, front=True), "leo": leo_summer(330, 1), "max": max_kid(-300, 1), "judge": JUDGE}
SCRIPT = [
    PROP("castle", "sandcastle"), PROP("ball", "beach_ball"), EMO("leo", "joy"),
    N("The sandcastle contest! Leo worked for *three hours.*"),
    S("leo", "Done! This castle is going to *win!*", "joy"),
    MOVE("ball", -300, 1400, 1.5, wait=False), MOVE("max", -300, 700, 1.1, delay=0.2),
    PROP("castle", "sandcastle_broken"), SFX("thud"), EMO("max", "shock"), EMO("leo", "shock"),
    N("*CRASH!*", tts="Crash!"),
    S("leo", "My... *castle!*", "shock"),
    S("max", "I'm so sorry! I was chasing my *ball...*", "sad"),
    EMO("leo", "annoyed"),
    N("Three hours of work... *gone.* Leo was *so* mad."),
    PAUSE(0.6), EMO("leo", "normal"),
    S("leo", "Hey... don't cry. Want to build a new one *together?*", "happy"),
    S("max", "Really? You're not *mad?*", "shock"),
    ZOOM(1.0, 560, 1290), SCENE("beach"), PROP("castle", "sandcastle_big"), PLACE("castle", 560), PLACE("leo", 210, "happy"), PLACE("max", 800, "joy"),
    N("They built it *together.* Max found the best *shells.*"),
    PROP("judge", "ribbon"), MOVE("judge", 1400, 975, 1.0),
    S("judge", "The winner of the contest is...", "hold"),
    PAUSE(0.4),
    S("judge", "...the *team* castle!", "joy"),
    PROP("judge", None), PROP("leo", "ribbon"), SFX("applause"), EMO("leo", "joy"), EMO("max", "joy"),
    S("max", "We *won!* Best day *ever!*", "joy"),
    N("Mistakes happen. What matters is what you do *next.*", end_sting=True),
] + END
