# KIDS-CLUB "thank you, 50 subscribers!" Short (owner, Dec 2026: the channel hit 50 subscribers).
# Cold open on the party (confetti, "THANK YOU 50!" banner) -> "1 WEEK EARLIER": Leo almost quits (zero views, Jake laughs),
# Mia: "One person watched. Make one more." -> a story every day, the counter climbs to 50 -> back to the party.
# Comeback: Jake wants to be number 51. Ends with a call to comment story ideas. Our cartoon style, no snow.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_50_subs.mp4")
TITLE = ["WE HIT 50 SUBSCRIBERS!", "...but he almost QUIT"]
PART = ""; END_TITLE = "THANK YOU!"; NEXT = "NEXT GOAL: 100"
BG = "living_room"; ROOM_SNOW = False; ROOM_XMAS = False; BIGCAP = True; START_T = 0.0; MUSIC0 = "happy"
GAP_SAY = 0.12; GAP_NARR = 0.15
VOICES = {"narr": ("am_michael", 1.08)}
def HAT(c, d): return dict(d, look=dict(d["look"], party_hat=c))
CAST = {
    "jake": dict(jake_kid(-999, 1), voice="am_fenrir", speed=1.12),
    "mia": dict(mia(-999, 1), voice="af_heart", speed=1.1),
    "leo": leo_summer(-999, -1),
    "jake_p": HAT((0.4, 0.8, 0.45), dict(jake_kid(-999, 1), voice="am_fenrir", speed=1.12)),
    "mia_p": HAT((1, 0.75, 0.15), dict(mia(-999, 1), voice="af_heart", speed=1.1)),
    "emma_p": HAT((0.3, 0.6, 0.95), dict(emma_summer(-999, -1), voice="af_bella", speed=1.1)),
    "leo_p": HAT((0.95, 0.35, 0.5), leo_summer(-999, 1)),
    "bal1": dict(kind="object", x=-999, voice="am_adam", look={}), "bal2": dict(kind="object", x=-999, voice="am_adam", look={}),
    "banner": dict(kind="object", x=-999, voice="am_adam", look=dict(y=700)),
}
for k in ("mia", "mia_p"):
    m_ = CAST[k]["look"]; m_.pop("beanie", None); m_.pop("patch", None); m_.update(hair=(0.1, 0.07, 0.06), hair_style="bun", mittens=m_["skin"])
def WEATHER(m): return ("weather", None, None, {"mode": m})
def STAT(v, label, dur=2.4): return ("stat", None, None, {"value": v, "label": label, "dur": dur})
PARTY = [PLACE("jake_p", 160, "joy"), PLACE("leo_p", 420, "joy"), PROP("leo_p", "cake"), PLACE("mia_p", 680, "joy"), PLACE("emma_p", 930, "joy"),
         PLACE("bal1", 20), PROP("bal1", "balloons"), PLACE("bal2", 1060), PROP("bal2", "balloons"), PLACE("banner", 540), PROP("banner", "banner:THANK YOU 50!")]
NOPARTY = [PLACE(k, -999) for k in ("jake_p", "leo_p", "mia_p", "emma_p", "bal1", "bal2", "banner")]
WIDE = (1.05, 540, 1240); LEOP = (1.7, 420, 1150); JAKEP = (1.7, 160, 1150)
HOME = (1.0, 540, 1250); LEO = (1.8, 700, 1150); JAKE = (1.8, 330, 1150); MIA = (1.8, 330, 1150); TWO = (1.4, 520, 1180)
SCRIPT = [
    # ---- cold open: the party
    WEATHER("confetti"), *PARTY, CUT(*WIDE), SFX("boom"), SFX("magic"),
    ("say", "emma_p", "*FIFTY SUBSCRIBERS!!!*", {"emo": "joy", "tts": "Fifty subscribers!!!"}),
    N("Leo's channel just hit *50* subscribers... but one week ago, he almost *quit.*",
      tts="Leo's channel just hit fifty subscribers... but one week ago, he almost quit."),
    # ---- one week earlier
    SFX("rewind"), WEATHER("none"), SCENE("living_room"), ("year", None, "1 WEEK EARLIER", {}), *NOPARTY, MUSIC("sad"),
    PLACE("leo", 700, "sad"), PROP("leo", "smartphone"), CUT(*LEO),
    S("leo", "Zero views. *Again.* Nobody watches my stories.", "sad", tts="Zero views. Again. Nobody watches my stories."),
    PLACE("jake", 330, "point"), CUT(*JAKE), S("jake", "Just *quit,* bro. Nobody cares about cartoons.", "point", tts="Just quit, bro. Nobody cares about cartoons."), SFX("laugh"),
    PLACE("jake", -999), PLACE("mia", 330, "happy"), CUT(*MIA), S("mia", "Wait — *one* person watched it. Make one *more.*", "happy", tts="Wait. One person watched it. Make one more."),
    CUT(*LEO), EMO("leo", "determined"), S("leo", "One more. *Okay.*", "determined", tts="One more. Okay."),
    # ---- the climb
    MUSIC("happy"), CUT(*TWO), N("So every day, Leo made *one new story.*", tts="So every day, Leo made one new story."),
    STAT(10, "SUBSCRIBERS", 1.6), SFX("click"), PAUSE(1.7), STAT(50, "SUBSCRIBERS", 2.4), SFX("magic"), PAUSE(1.4), SFX("boom"), PAUSE(1.0),
    # ---- back to the party
    WEATHER("confetti"), SCENE("living_room"), ("year", None, "", {}), PLACE("leo", -999), PLACE("mia", -999), *PARTY, CUT(*LEOP),
    S("leo_p", "*Fifty* of you! That's more than my whole *class!*", "joy", tts="Fifty of you! That's more than my whole class!"),
    CUT(*WIDE), N("Thank you, *50 friends.* You're the reason we keep going.", tts="Thank you, fifty friends. You're the reason we keep going."),
    CUT(*JAKEP), S("jake_p", "So... can I be number *fifty-one?*", "shy", tts="So... can I be number fifty one?"),
    CUT(*LEOP), S("leo_p", "Press the *button,* Jake!", "joy", tts="Press the button, Jake!"), SFX("laugh"),
    CUT(*WIDE), N("Comment your story idea — the best one becomes our *next video!*",
                  tts="Comment your story idea. The best one becomes our next video!", end_sting=True),
    ("end", None, None, {"dur": 2.0}),
]
