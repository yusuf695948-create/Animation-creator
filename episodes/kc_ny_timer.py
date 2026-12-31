# KIDS-CLUB New Year's Eve (no snow): at midnight a timer pops over everyone's head — how many days their New Year's
# resolution will last. Jake (gym) 3 DAYS, Mia (no phone) 0 DAYS, Leo 1 DAY — everyone laughs. Twist: Leo's resolution
# was to say sorry to Jake (they fought over a video game) — he does it in one minute, so it only needed one day: DONE.
# Jake says sorry back (DONE). Comeback: "Gym starts... tomorrow." -> 0 DAYS.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_ny_timer.mp4")
TITLE = ["HIS RESOLUTION WOULD LAST 1 DAY", "...and that was the BEST part"]
PART = ""; END_TITLE = "HAPPY NEW YEAR!"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "street_night"; BIGCAP = True; START_T = 0.0; MUSIC0 = "happy"
GAP_SAY = 0.12; GAP_NARR = 0.15; BADGE_DY = 125; BADGE_DYS = {"mia": 85, "jake": 85}
VOICES = {"narr": ("am_michael", 1.08)}
def HAT(c, d): return dict(d, look=dict(d["look"], party_hat=c))
CAST = {
    "leo": HAT((0.95, 0.35, 0.5), leo_summer(-999, 1)),
    "mia": HAT((1, 0.75, 0.15), dict(mia(-999, 1), voice="af_heart", speed=1.1)),
    "emma": HAT((0.3, 0.6, 0.95), dict(emma_summer(-999, -1), voice="af_bella", speed=1.1)),
    "jake": HAT((0.4, 0.8, 0.45), dict(jake_kid(-999, -1), voice="am_fenrir", speed=1.12)),
}
m_ = CAST["mia"]["look"]; m_.pop("beanie", None); m_.pop("patch", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", mittens=m_["skin"])
def WEATHER(m): return ("weather", None, None, {"mode": m})
def B(who, text): return ("badge", who, text, {})
def T(who, text): return [B(who, "T:" + text), SFX("click")]
def FACE(who, f): return ("face", who, None, {"f": f})
WIDE = (1.05, 540, 1240); LEO = (1.75, 260, 1120); JAKE = (1.75, 840, 1120); MIA = (1.75, 440, 1120); TWO = (1.6, 790, 1130); COLD = (1.2, 545, 1180)
APART = [PLACE("leo", 230, "sad"), PLACE("mia", 440, "happy"), PLACE("emma", 650, "happy"), PLACE("jake", 860, "annoyed"), FACE("jake", 1)]
NOBADGE = [B(k, "") for k in ("leo", "mia", "emma", "jake")]
SCRIPT = [
    # ---- cold open: midnight, everyone laughs at Leo's "1 DAY"
    WEATHER("fireworks"), *APART, B("leo", "T:1 DAY"), B("jake", "T:3 DAYS"), B("mia", "T:0 DAYS"), PROP("mia", "smartphone"),
    EMO("jake", "laugh"), EMO("mia", "laugh"), EMO("emma", "laugh"), CUT(*COLD), SFX("fireworks"),
    N("His New Year's resolution would last only *one day*... and that was the *best* part.",
      tts="His New Year's resolution would last only one day... and that was the best part."),
    # ---- ten minutes earlier
    SFX("rewind"), WEATHER("none"), ("year", None, "11:50 PM", {}), *NOBADGE, PROP("mia", None), *APART, FACE("jake", 1),
    CUT(*WIDE), N("On New Year's Eve, at midnight, a timer shows how long your *resolution* will last.",
                  tts="On New Year's Eve, at midnight, a timer shows how long your resolution will last."),
    CUT(*LEO), N("Leo and Jake hadn't talked *all week.* Over one *video game.*", tts="Leo and Jake hadn't talked all week. Over one video game."),
    CUT(*JAKE), EMO("jake", "happy"), FACE("jake", -1), S("jake", "This year I'll go to the *gym.* Every. Single. *Day.*", "point", tts="This year I'll go to the gym. Every. Single. Day."),
    CUT(*MIA), S("mia", "No more *phone* for me. For *real!*", "happy", tts="No more phone for me. For real!"),
    CUT(*LEO), EMO("leo", "think"), S("leo", "Mine is... a *secret.*", "shy", tts="Mine is... a secret."),
    # ---- midnight
    CUT(*WIDE), N("*Three... two... one...*", tts="Three... two... one..."), ("year", None, "MIDNIGHT", {}), WEATHER("fireworks"), SFX("fireworks"), SFX("boom"),
    EMO("leo", "joy"), EMO("mia", "joy"), EMO("emma", "joy"), EMO("jake", "joy"),
    ("say", "emma", "*HAPPY NEW YEAR!!!*", {"emo": "joy", "tts": "Happy New Year!!!"}),
    CUT(*COLD), *T("jake", "3 DAYS"), PAUSE(0.45), PROP("mia", "smartphone"), *T("mia", "0 DAYS"), PAUSE(0.45), *T("emma", "2 DAYS"), PAUSE(0.35),
    CUT(*LEO), *T("leo", "1 DAY"), EMO("leo", "shock"), PAUSE(0.6),
    CUT(*JAKE), EMO("jake", "laugh"), S("jake", "*ONE* day?! That's the *worst* one!", "laugh", tts="One day?! That's the worst one!"), SFX("laugh"),
    # ---- the twist
    PLACE("emma", 150, "normal"), PLACE("mia", 360, "normal"), PLACE("leo", 690, "shy"), FACE("leo", 1), CUT(*TWO),
    S("leo", "My resolution was to say *sorry.* I'm sorry about the game, *Jake.*", "shy", tts="My resolution was to say sorry. I'm sorry about the game, Jake."),
    B("leo", "DONE"), SFX("magic"), EMO("jake", "shock"), PAUSE(0.4),
    CUT(*WIDE), N("It only needed *one day*... because he did it in *one minute.*", tts="It only needed one day... because he did it in one minute."),
    CUT(*TWO), EMO("jake", "happy"), S("jake", "...I was gonna say sorry *too.* Sorry, bro.", "happy", tts="I was gonna say sorry too. Sorry, bro."),
    B("jake", "DONE"), SFX("magic"), EMO("leo", "joy"), EMO("jake", "joy"), SFX("fireworks"),
    CUT(*WIDE), EMO("mia", "joy"), EMO("emma", "joy"),
    N("The best resolutions don't need a *whole year.* Just *one brave minute.*", tts="The best resolutions don't need a whole year. Just one brave minute."),
    # ---- comeback
    CUT(*JAKE), S("jake", "Okay. The gym starts... *tomorrow.*", "smug", tts="Okay. The gym starts... tomorrow."), B("jake", "T:0 DAYS"), SFX("buzz"), SFX("laugh"),
    CUT(*WIDE), N("Happy New Year! *Follow* for a new story every day!", tts="Happy New Year! Follow for a new story every day!"),
    ("end", None, None, {"dur": 2.0}),
]
