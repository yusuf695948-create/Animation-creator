# KIDS-CLUB (indoors, no snow): "Grandma forgot everyone — until she heard this song"
# Retention recipe: cold open on the hug, "THAT MORNING" rewind, the music box plays "Twinkle, Twinkle, Little Star"
# (public domain), Grandma remembers, comeback line with Grandpa Joe.
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_music_box.mp4"
TITLE = ["GRANDMA FORGOT EVERYONE", "...until she heard THIS song"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "living_room"; ROOM_SNOW = False; BIGCAP = True; START_T = 0.0
GAP_SAY = 0.15; GAP_NARR = 0.2
VOICES = {"narr": ("am_michael", 1.1)}
GRAN = dict(kind="kid", x=-999, voice="af_nicole", speed=0.95, facing=-1, color=(0.62, 0.42, 0.62),
            look=dict(skin=SKIN_L, mittens=SKIN_L, hair=(0.88, 0.88, 0.9), hair_style="bun", glasses=True,
                      jacket=(0.62, 0.42, 0.62), pants=(0.4, 0.35, 0.45), shoes=(0.45, 0.3, 0.25), scale=1.08))
JOE = joe(-999, -1); JOE["look"].update(mittens=JOE["look"]["skin"], jacket=(0.4, 0.5, 0.7))
CAST = {
    "gran": GRAN, "joe": JOE, "emma": emma_summer(-999, 1),
    "mom": mom_summer(-999, -1, skin=SKIN_L, mittens=SKIN_L, hair=(0.6, 0.35, 0.15)),
}
def DAY(d): return ("year", None, d, {})
WIDE = (1.15, 520, 1260); GRANC = (1.7, 740, 1160); EMMAC = (1.7, 440, 1200)
SCRIPT = [
    # ---- cold open: she remembers
    PLACE("gran", 640, "joy"), PLACE("emma", 430, "joy"), CUT(1.35, 540, 1230), SFX("magic"),
    S("gran", "My little *Emma-bear!*", "joy"),
    N("Grandma forgot *everyone*... until she heard *this* song."),
    # ---- rewind
    SFX("rewind"), DAY("THAT MORNING"), PLACE("gran", -999), PLACE("emma", 330, "normal"), PLACE("mom", 650, "sad"), CUT(1.2, 500, 1230),
    S("mom", "Grandma's memory is *fading.* She might not *know* you.", "sad"),
    CUT(1.7, 340, 1200), S("emma", "She'll remember me. I *know* it.", "determined"),
    # ---- at Grandma's
    SFX("whoosh"), DAY("AT GRANDMA'S HOUSE"), PLACE("mom", 130, "sad"), PLACE("emma", 440, "joy"), PLACE("gran", 740, "nervous"), CUT(*WIDE),
    S("emma", "Hi, Grandma! It's *me!*", "joy"),
    CUT(*GRANC), S("gran", "I'm sorry, sweetheart... who *are* you?", "nervous"),
    CUT(*EMMAC), EMO("emma", "sad"), PAUSE(0.9),
    N("Then Emma remembered Grandma's *gift.*"),
    PROP("emma", "music_box"), EMO("emma", "hold"), MUSIC("silence"), CUT(1.9, 520, 1300), SFX("musicbox"), PAUSE(2.6),
    CUT(*GRANC), EMO("gran", "shock"), PAUSE(0.4),
    S("gran", "That song... I used to sing it to a little *girl...*", "shock"),
    CUT(*EMMAC), S("emma", "That was *me*, Grandma.", "hold_sad"),
    CUT(*WIDE), PROP("emma", None), EMO("emma", "joy"), MOVE("gran", 740, 620, 0.5), EMO("gran", "joy"), SFX("magic"), MUSIC("normal"),
    S("gran", "*Emma-bear!* It's *you!*", "joy", tts="Emma-bear! It's you!"),
    EMO("mom", "happy"),
    # ---- comeback with Grandpa Joe
    PLACE("joe", 1200), MOVE("joe", 1200, 900, 0.8), CUT(1.55, 760, 1170),
    S("gran", "And who is this *handsome* man?", "happy"),
    S("joe", "Your husband, Rose. Fifty-two *years.*", "happy"),
    S("gran", "Wow... lucky *me!*", "joy"), SFX("laugh"),
    CUT(*WIDE),
    N("Love remembers what the mind *forgets.*", end_sting=True),
] + END
