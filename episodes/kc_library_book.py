# KIDS-CLUB (no snow): "Grandpa returned a library book 50 years late — the librarian was the real surprise"
# Retention recipe: cold open on the librarian's shock, "THAT MORNING" rewind, twist (she's the girl he was too shy
# to ask to the dance in 1975), the fine is "one dance", comeback line. Treasure Island is public domain.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_library_book.mp4"
TITLE = ["GRANDPA RETURNED A BOOK", "50 YEARS LATE"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "library"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.12)}
SKF = (0.82, 0.6, 0.46); SKL2 = (0.95, 0.78, 0.66)
FRANK = dict(kind="kid", x=-999, voice="am_eric", speed=0.98, facing=1, color=(0.45, 0.55, 0.4),
             look=dict(skin=SKF, mittens=SKF, hair=(0.92, 0.92, 0.94), hair_style="short", glasses=True,
                       jacket=(0.45, 0.55, 0.4), collar=(1, 1, 1), tie=(0.8, 0.2, 0.25), pants=(0.4, 0.33, 0.28), shoes=(0.3, 0.2, 0.12), scale=1.12))
LILY = dict(kind="kid", x=-999, voice="af_heart", speed=0.98, facing=-1, color=(0.35, 0.55, 0.75),
            look=dict(skin=SKL2, mittens=SKL2, hair=(0.9, 0.9, 0.93), hair_style="bun", bow=(0.95, 0.4, 0.55), glasses=True,
                      jacket=(0.35, 0.55, 0.75), collar=(1, 1, 1), pants=(0.35, 0.3, 0.4), shoes=(0.45, 0.25, 0.3), scale=1.08, lift=40))
LILY2 = dict(LILY, look=dict(LILY["look"], lift=0))
CAST = {
    "frank": FRANK, "lily": LILY, "lily2": LILY2, "leo": leo_summer(-999, 1),
    "desk": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1560, scale=0.72), front=True),
}
def DAY(d): return ("year", None, d, {})
WIDE = (1.15, 560, 1220); FRANKC = (1.7, 440, 1150); LILYC = (1.7, 900, 1110); LEOC = (1.7, 210, 1180)
DESK = [PLACE("desk", 900), PROP("desk", "library_desk")]
SCRIPT = [
    # ---- cold open
    *DESK, PLACE("lily", 930, "hold_shock"), PROP("lily", "old_book"), PLACE("frank", 440, "nervous"), PLACE("leo", 200, "shock"), CUT(*WIDE), SFX("boom"),
    S("lily", "This book is *FIFTY YEARS* late!", "hold_shock", tts="This book is fifty years late!"),
    N("My lonely grandpa returned a book *fifty years* late... and the *librarian* was the surprise."),
    # ---- rewind
    SFX("rewind"), SCENE("living_room"), DAY("THAT MORNING"), PLACE("desk", -999), PLACE("lily", -999), PROP("lily", None),
    PLACE("leo", 330, "hold"), PROP("leo", "old_book"), PLACE("frank", 760, "normal"), CUT(1.2, 540, 1220),
    S("leo", "Grandpa! This book was due in *1975!*", "hold"),
    CUT(1.7, 340, 1180), S("leo", "The late fee must be a *MILLION* dollars!", "hold_shock", tts="The late fee must be a million dollars!"),
    CUT(1.7, 760, 1150), S("frank", "Then we return it *today!*", "determined"),
    # ---- at the library
    SFX("whoosh"), SCENE("library"), DAY("AT THE LIBRARY"), PROP("leo", None), *DESK, PLACE("lily", 930, "normal"),
    PLACE("frank", 440, "nervous"), PROP("frank", "old_book"), PLACE("leo", 200, "normal"), CUT(*WIDE),
    S("frank", "I'd like to return this. It's a *little* late.", "nervous"),
    PROP("frank", None), PROP("lily", "due_card"), EMO("lily", "hold"), CUT(*LILYC),
    S("lily", "Frank Baker... *1975?*", "hold"), SFX("boom"), EMO("lily", "hold_shock"), PAUSE(0.3),
    CUT(*LILYC), PROP("lily", None),
    S("lily", "Frankie! You promised to bring it back... and ask me to the *dance!*", "point"),
    CUT(*FRANKC), S("frank", "I was too *shy.* So I never came back.", "sad"),
    CUT(*LEOC), S("leo", "Grandpa! You were scared of a *GIRL?*", "shock", tts="Grandpa! You were scared of a girl?"),
    CUT(*LILYC), S("lily", "Your late fee is... *eighteen hundred* dollars.", "hands_hips"),
    CUT(*FRANKC), S("frank", "...Or?", "nervous"),
    CUT(*LILYC), S("lily", "Or... *ONE* dance.", "happy", tts="Or... one dance."), SFX("magic"),
    CUT(*WIDE), PLACE("lily", -999), PLACE("lily2", 930, "happy"), MOVE("lily2", 930, 660, 0.6), MUSIC("comedy"), EMO("lily2", "dance"), EMO("frank", "dance"), PAUSE(0.8),
    CUT(*LEOC), S("leo", "Grandpa, you can't *dance!*", "shock"),
    CUT(1.5, 550, 1170), S("frank", "I've had fifty years to *practice.*", "dance"), SFX("laugh"),
    CUT(*WIDE),
    N("It's *never* too late to do the right thing.", end_sting=True),
] + END
