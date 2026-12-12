# KIDS-CLUB: "He gave a poor kid free ice cream — 20 years later the kid came back" (retention recipe, park, no snow)
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_icecream_20years.mp4"
TITLE = ["HE GAVE A POOR KID FREE ICE CREAM", "20 years later, the kid came BACK"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "park"; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
GREY = (0.86, 0.86, 0.88)
MAN = dict(kind="kid", x=-999, voice="am_eric", speed=1.05, facing=1, color=(0.2, 0.6, 0.35),
           look=dict(skin=(0.62, 0.42, 0.3), mittens=(0.62, 0.42, 0.3), hair=(0.12, 0.08, 0.06), hair_style="short", jacket=(0.15, 0.2, 0.35),
                     collar=(1, 1, 1), tie=(0.2, 0.7, 0.45), pants=(0.15, 0.2, 0.35), shoes=(0.1, 0.1, 0.1), scale=1.22))
CAST = {
    "cart": dict(kind="object", x=-999, voice="am_adam", look={}),
    "leo": leo_summer(-999, 1), "vy": vendor(-999, -1), "vo": vendor(-999, -1, hair=GREY, mustache=GREY), "man": MAN,
}
def DAY(d): return ("year", None, d, {})
WIDE = (1.12, 560, 1250); VO = (1.6, 560, 1190); MANC = (1.6, 300, 1170)
SCRIPT = [
    # ---- cold open: the payoff
    PLACE("cart", 830), PROP("cart", "icecart_new"), PLACE("vo", 570, "joy"), PLACE("man", 300, "happy"), CUT(*WIDE),
    N("He gave a poor kid *free* ice cream..."),
    CUT(1.5, 450, 1180), SFX("boom"),
    N("...and *20 years* later, that kid came *BACK.*", tts="...and twenty years later, that kid came back."),
    # ---- 20 years earlier
    SFX("rewind"), SCENE("park_icecream"), DAY("20 YEARS EARLIER"),
    PLACE("cart", -999), PROP("cart", None), PLACE("vo", -999), PLACE("man", -999),
    PLACE("leo", 330, "sad"), PLACE("vy", 720, "happy"),
    CUT(1.6, 340, 1310), S("leo", "One cone, please! ...Oh no. I only have *50 cents.*", "sad", tts="One cone, please! ...Oh no. I only have fifty cents."),
    CUT(1.6, 720, 1220), S("vy", "Hmm. *Chocolate* or *strawberry?*", "happy"),
    CUT(1.6, 340, 1310), S("leo", "But... I can't *pay.*", "sad"),
    CUT(1.6, 720, 1220), PROP("vy", "cone"), EMO("vy", "hold"), S("vy", "Pay me back *someday,* kid.", "hold"),
    CUT(1.15, 540, 1270), PROP("vy", None), EMO("vy", "happy"), PROP("leo", "cone"), S("leo", "I *promise!*", "hold"),
    # ---- 20 years later
    SFX("whoosh"), SCENE("park"), DAY("20 YEARS LATER"), PLACE("leo", -999), PROP("leo", None), PLACE("vy", -999),
    PLACE("cart", 830), PROP("cart", "icecart_old"), PLACE("vo", 570, "hold_sad"), PROP("vo", "closed_sign"), CUT(*WIDE),
    N("Twenty years later, his old cart *broke.*"),
    CUT(*VO), S("vo", "That's it. I have to close... *forever.*", "hold_sad"),
    CUT(*WIDE), MOVE("man", -250, 300, 1.1),
    CUT(*MANC), S("man", "One cone, please. *Chocolate.*", "happy"),
    CUT(*VO), S("vo", "Sorry, son. I'm *closed.* For good.", "hold_sad"),
    CUT(*MANC), S("man", "Then let me pay you *back.*", "happy"),
    CUT(*WIDE), PROP("cart", "icecart_new"), PROP("vo", None), EMO("vo", "shock"), SFX("magic"), SFX("applause", offset=0.2), PAUSE(0.7),
    CUT(*VO), S("vo", "A *new* cart?! Who... who *are* you?", "shock"),
    CUT(*MANC), S("man", "The kid with *50 cents.* Remember?", "happy", tts="The kid with fifty cents. Remember?"),
    CUT(*VO), SFX("boom"), S("vo", "...*LEO?!*", "shock", tts="...Leo?!"),
    CUT(1.15, 450, 1240), EMO("vo", "joy"), S("vo", "For you? Free ice cream... for *LIFE!*", "joy", tts="For you? Free ice cream... for life!"),
    CUT(*MANC), S("man", "Deal. Then I'll take *TWO.*", "joy", tts="Deal. Then I'll take two."), SFX("laugh"),
    CUT(*WIDE),
    N("Kindness always finds its way *back.*", end_sting=True),
] + END
