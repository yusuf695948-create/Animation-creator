# KIDS-CLUB: "Everyone ignored the school janitor — until his last day" (retention recipe, school, no snow)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_janitor.mp4"
TITLE = ["EVERYONE IGNORED THE SCHOOL JANITOR", "...until his LAST day"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
WALT = dict(kind="kid", x=-999, voice="am_santa", speed=1.0, facing=-1, color=(0.3, 0.45, 0.65),
            look=dict(skin=(0.85, 0.65, 0.5), mittens=(0.85, 0.65, 0.5), hair=(0.78, 0.78, 0.8), hair_style="short", mustache=(0.82, 0.82, 0.85),
                      cap=(0.3, 0.42, 0.6), jacket=(0.38, 0.5, 0.66), badge=True, pants=(0.3, 0.35, 0.45), shoes=(0.2, 0.2, 0.22), scale=1.12))
CAST = {
    "bucket": dict(kind="object", x=-999, voice="am_adam", look={}),
    "walt": WALT, "leo": leo_summer(-999, 1), "emma": emma_summer(-999, 1), "jake": jake_kid(-999, 1),
    "card": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1560 + 330, scale=0.9), front=True),
}
def DAY(d): return ("year", None, d, {})
def WEATHER(m): return ("weather", None, None, {"mode": m})
WIDE = (1.1, 560, 1250); WALTC = (1.6, 900, 1180)
SURPRISE = [PLACE("leo", 290, "joy"), PLACE("emma", 470, "joy"), PLACE("jake", 650, "joy"), PLACE("card", 470), PROP("card", "giant_card")]
SCRIPT = [
    # ---- cold open
    WEATHER("confetti"), *SURPRISE, PLACE("walt", 900, "joy"), CUT(*WIDE),
    N("Everyone ignored the school *janitor...*"),
    CUT(*WALTC), SFX("boom"),
    N("...until his *LAST* day.", tts="...until his last day."),
    # ---- rewind
    SFX("rewind"), WEATHER("none"), SCENE("classroom"), DAY("1 WEEK EARLIER"),
    PLACE("leo", -999), PLACE("emma", -999), PLACE("card", -999), PROP("card", None),
    PLACE("jake", 300, "mean"), PLACE("walt", 760, "sad"), PROP("walt", "mop"), PLACE("bucket", 930), PROP("bucket", "bucket"),
    CUT(1.6, 300, 1290), S("jake", "Ew, I spilled my juice. Hey, *janitor!* Clean it up.", "mean"),
    CUT(1.6, 760, 1200), S("walt", "Yes... right away.", "sad"),
    CUT(*WIDE), MOVE("leo", -250, 500, 1.0, wait=False), EMO("jake", "normal"),
    S("leo", "His name is Mr. *Walt.* Can I *help* you, sir?", "happy"),
    CUT(1.6, 760, 1200), S("walt", "Thank you, son. In *30 years,* nobody ever asked me that.", "happy"),
    CUT(1.6, 500, 1290), S("leo", "*Thirty* years?!", "shock", tts="Thirty years?!"),
    CUT(1.6, 760, 1200), S("walt", "Friday is my *last* day. I'm retiring.", "sad"),
    CUT(1.6, 500, 1290), S("leo", "Then we have *five* days to do something *BIG.*", "determined", tts="Then we have five days to do something big."),
    # ---- Friday
    SCENE("classroom"), DAY("FRIDAY"), PLACE("bucket", -999), *SURPRISE, EMO("leo", "happy"), EMO("emma", "happy"), EMO("jake", "happy"),
    PLACE("walt", 1350, "normal"), CUT(*WIDE), MOVE("walt", 1350, 900, 1.2, wait=False),
    S("walt", "Hmm... why is it so *quiet* in here?", "normal"),
    WEATHER("confetti"), SFX("boom"), SFX("applause", offset=0.3), EMO("leo", "joy"), EMO("emma", "joy"), EMO("jake", "joy"),
    S("leo", "THANK YOU, MR. *WALT!!!*", "joy", tts="Thank you, Mister Walt!!!"),
    CUT(*WALTC), S("walt", "For... for *me?*", "shock"),
    CUT(1.6, 650, 1250), S("jake", "Sorry I was rude, Mr. Walt. We *ALL* signed it.", "sorry", tts="Sorry I was rude, Mister Walt. We all signed it."),
    CUT(*WALTC), EMO("walt", "joy"),
    S("walt", "...But who's going to clean up all this *confetti?*", "nervous"),
    CUT(*WIDE), S("leo", "*WE* are!", "joy", tts="We are!"), SFX("laugh"),
    N("Every job matters. Always say *thank you.*", end_sting=True),
] + END
