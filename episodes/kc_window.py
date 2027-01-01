# KIDS-CLUB (no snow, front yard): "He broke his neighbor's window — and didn't run away"
# Leo's kick smashes the grumpy neighbor's front window. Jake yells "RUN!" — nobody saw it — but Leo knocks on the door
# with all his money. Twist: 40 years, 12 broken windows, Leo is the first kid who knocked — and the neighbor coached the
# state champions for 30 years: "Tryouts. Saturday. Bring the ball, not the money." Comeback: Jake — "So if I break a
# window, I get on the team too?" — "No. You get the BILL."
# Retention recipe: cold open on the payoff, "10 MINUTES EARLIER", fast cuts, twist, moral, comeback. Scene `yard`.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_window.mp4")
TITLE = ["HE BROKE HIS NEIGHBOR'S WINDOW", "...and didn't run away"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "yard"; BIGCAP = True; START_T = 0.0; MUSIC0 = "normal"
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.08)}
SKC = (1.0, 0.84, 0.74)
COACH = dict(kind="kid", x=-999, voice="am_fenrir", speed=1.0, facing=-1, color=(0.2, 0.3, 0.6),
             look=dict(skin=SKC, mittens=SKC, hair=(0.88, 0.88, 0.9), hair_style="bald", mustache=(0.9, 0.9, 0.92), glasses=True,
                       jacket=(0.18, 0.28, 0.58), patch=(0.95, 0.95, 0.95), pants=(0.35, 0.35, 0.4), shoes=(0.9, 0.9, 0.92), scale=1.18))
CAST = {"leo": leo_summer(-999, 1), "jake": dict(jake_kid(-999, -1), voice="am_puck", speed=1.12), "coach": COACH}
def WIN(v): return ("track", None, None, {"name": "winbroken", "to": v, "dur": 0.02})
def FACE(who, f): return ("face", who, None, {"f": f})
WIDE = (1.0, 560, 1270); LEO = (1.8, 300, 1130); JAKE = (1.8, 840, 1130); WINDOW = (2.3, 670, 980)
DOOR = (1.5, 800, 1170); LEOD = (1.8, 700, 1130); COACHD = (1.8, 930, 1120)
SCRIPT = [
    # ---- cold open: the window is broken, Leo is at the door
    WIN(1), PLACE("leo", 700, "sorry"), FACE("leo", 1), PLACE("coach", 930, "angry"), PROP("coach", "ball"), CUT(*DOOR), SFX("boom"),
    N("He broke his neighbor's window... and *didn't* run away.", tts="He broke his neighbor's window... and didn't run away."),
    # ---- ten minutes earlier
    SFX("rewind"), ("year", None, "10 MINUTES EARLIER", {}), WIN(0), PLACE("coach", -999), PROP("coach", None),
    PLACE("leo", 250, "happy"), FACE("leo", 1), PROP("leo", "ball"), PLACE("jake", 880, "point"), CUT(*WIDE),
    S("jake", "Bet you can't hit the *mailbox* from there!", "point", tts="Bet you can't hit the mailbox from there!"),
    CUT(*LEO), S("leo", "Watch *this!*", "determined", tts="Watch this!"),
    EMO("leo", "kick"), PROP("leo", None), SFX("whoosh"), PAUSE(0.35),
    CUT(*WINDOW), SFX("crash"), WIN(1), PAUSE(0.7),
    CUT(*JAKE), EMO("jake", "shock"), S("jake", "*RUN!!!*", "shock", tts="Run!!!"), FACE("jake", -1), MOVE("jake", 880, -300, 0.8, wait=False), PAUSE(0.4),
    CUT(*LEO), EMO("leo", "nervous"), N("Nobody saw it. He could run *too...*", tts="Nobody saw it. He could run too..."),
    EMO("leo", "determined"), S("leo", "No. *I* broke it.", "determined", tts="No. I broke it."),
    # ---- the knock
    CUT(*WIDE), MOVE("leo", 250, 700, 1.1), ("year", None, "", {}), SFX("doorbell"), PAUSE(0.5),
    PLACE("coach", 930, "angry"), PROP("coach", "ball"), CUT(*COACHD), S("coach", "Was it *YOU?*", "angry", tts="Was it you?"),
    CUT(*LEOD), PROP("leo", "money"), EMO("leo", "sorry"),
    S("leo", "Yes, sir. I'm *sorry.* This is all my money.", "sorry", tts="Yes, sir. I'm sorry. This is all my money."),
    # ---- the twist
    CUT(*COACHD), EMO("coach", "normal"), PAUSE(0.4), EMO("coach", "happy"),
    S("coach", "Forty years on this street. *Twelve* broken windows...", "happy", tts="Forty years on this street. Twelve broken windows..."),
    S("coach", "You're the *first* kid who knocked.", "happy", tts="You're the first kid who knocked."),
    SFX("magic"), S("coach", "And that kick? I coached the *state champions* for thirty years.", "smug", tts="And that kick? I coached the state champions for thirty years."),
    S("coach", "Tryouts, *Saturday.* Bring the ball — *keep* the money.", "happy", tts="Tryouts, Saturday. Bring the ball. Keep the money."),
    CUT(*LEOD), EMO("leo", "joy"), SFX("boom"), PAUSE(0.5),
    CUT(*DOOR), N("Running away takes one second. *Knocking* takes courage.", tts="Running away takes one second. Knocking takes courage."),
    # ---- comeback
    PLACE("jake", 470, "shy"), FACE("jake", 1), CUT(*DOOR),
    S("jake", "Wait... if *I* break a window, I get on the team too?", "shy", tts="Wait... if I break a window, I get on the team too?"),
    CUT(*COACHD), EMO("coach", "angry"), S("coach", "No. You get the *BILL.*", "angry", tts="No. You get the bill."), SFX("laugh"),
    *END,
]
