# KIDS-CLUB "In this town..." #3 (owner asked for block-game characters, Dec 2026). Our OWN blocky avatars in a 2D
# block-game town (kind="block", scene "blocktown") — not any real game's characters, logos or names.
# Rule: your skin shows how rich you are. Leo wears the plain default skin; rich Jake (gold armor, wings) calls him a noob.
# The server lags: Jake's skin and coins vanish, Emma laughs at HIM. "Call the owner!" — Leo types a fix: he OWNS the game.
# Moral: never judge a player by their skin. Comeback: Leo gives Jake the "admin skin" = the default. "Now we match!"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = os.environ.get("EP_OUT", "kc_town_skins.mp4")
TITLE = ["IN THIS GAME TOWN, YOUR SKIN", "shows how RICH you are"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "blocktown"; BIGCAP = True; START_T = 0.0; MUSIC0 = "normal"
GAP_SAY = 0.12; GAP_NARR = 0.15
VOICES = {"narr": ("am_michael", 1.08)}
DEF_LEO = dict(skin=(0.45, 0.3, 0.2), shirt=(0.62, 0.64, 0.68), pants=(0.3, 0.32, 0.36), shoes=(0.2, 0.2, 0.22), hair_style="short", hair=(0.08, 0.06, 0.05))
DEF_JAKE = dict(skin=(1.0, 0.84, 0.72), shirt=(0.62, 0.64, 0.68), pants=(0.3, 0.32, 0.36), shoes=(0.2, 0.2, 0.22))
GOLD_JAKE = dict(skin=(1.0, 0.84, 0.72), shirt=(0.98, 0.76, 0.2), sleeves=(0.98, 0.76, 0.2), pants=(0.9, 0.68, 0.18), shoes=(0.55, 0.38, 0.08),
                 armor=True, wings=(1, 1, 1), shades=True, chain=True, hair_style="spiky", hair=(0.98, 0.85, 0.3))
RICH_EMMA = dict(skin=(1.0, 0.84, 0.74), shirt=(1.0, 0.5, 0.75), sleeves=(1.0, 0.5, 0.75), pants=(1, 1, 1), shoes=(1.0, 0.35, 0.6),
                 hair_style="bob", hair=(0.45, 0.25, 0.12), logo="♥", logo_col=(1, 1, 1), shades=True)
CAST = {
    "leo": dict(kind="block", x=200, facing=1, voice="am_puck", speed=1.05, color=(0.3, 0.75, 0.4),
                look=dict(outfits={"default": DEF_LEO}, outfit="default")),
    "jake": dict(kind="block", x=640, facing=-1, voice="am_fenrir", speed=1.1, color=(0.98, 0.76, 0.2),
                 look=dict(outfits={"gold": GOLD_JAKE, "default": DEF_JAKE}, outfit="gold")),
    "emma": dict(kind="block", x=950, facing=-1, voice="af_bella", speed=1.1, color=(1.0, 0.5, 0.75),
                 look=dict(outfits={"rich": RICH_EMMA}, outfit="rich")),
}
def B(who, n): return ("badge", who, n, {})
def OUTFIT(who, name): return ("outfit", who, name, {})
WIDE = (1.0, 560, 1240); LEO = (1.75, 320, 1180); JAKE = (1.75, 640, 1180); EMMA = (1.75, 950, 1180)
PAIR = (1.3, 480, 1220); JE = (1.4, 795, 1200)
SCRIPT = [
    # ---- the rule over a wide shot (hook in the first second)
    B("jake", "$1,000,000"), B("emma", "$50,000"), B("leo", "$0"), EMO("jake", "smug"), EMO("emma", "smug"), CUT(*WIDE), SFX("magic"),
    N("In this game town, your *skin* shows how *rich* you are.", tts="In this game town, your skin shows how rich you are."),
    CUT(*JAKE), S("jake", "Gold armor. *Real* wings. A *million* coins.", "smug"),
    CUT(1.75, 200, 1180), EMO("leo", "happy"), N("Leo always wore the *default* skin.", tts="Leo always wore the default skin."),
    MOVE("leo", 200, 320, 0.5), EMO("leo", "wave"), S("leo", "Hi! Can I *join* you?", "wave"),
    CUT(*JAKE), S("jake", "Ew, a *default!* VIP only, *noob!*", "point", tts="Ew, a default! VIP only, noob!"), SFX("laugh"),
    CUT(*EMMA), S("emma", "He can't even afford *hair!*", "laugh"),
    CUT(*LEO), EMO("leo", "sad"), PAUSE(0.5),
    # ---- the lag
    CUT(*JE), N("Then the server started to *lag...*", tts="Then the server started to lag..."),
    SFX("glitch"), OUTFIT("jake", "default"), B("jake", "$0"), EMO("jake", "shock"), PAUSE(0.9),
    CUT(*JAKE), S("jake", "My *skin!* My *coins!* It's all *GONE!*", "shock", tts="My skin! My coins! It's all gone!"),
    CUT(*EMMA), EMO("emma", "laugh"), S("emma", "Ew. A *default.*", "smug", tts="Ew. A default."), SFX("laugh"),
    CUT(*JAKE), S("jake", "Somebody call the *OWNER!*", "sad", tts="Somebody call the owner!"),
    CUT(*LEO), EMO("leo", "happy"), S("leo", "Okay. *One sec.*", "happy"),
    EMO("leo", "type"), SFX("click"), PAUSE(0.15), SFX("click"), PAUSE(0.15), SFX("click"), PAUSE(0.5),
    # ---- the twist
    CUT(*PAIR), SFX("magic"), OUTFIT("jake", "gold"), B("jake", "$1,000,000"), EMO("jake", "joy"), EMO("leo", "happy"), PAUSE(0.7),
    SFX("boom"), B("leo", "OWNER"), EMO("jake", "shock"), EMO("emma", "shock"), PAUSE(0.5),
    CUT(*JAKE), S("jake", "Wait... *YOU'RE* the owner?!", "shock", tts="Wait... you're the owner?!"),
    CUT(*LEO), S("leo", "Yep. I *made* this game. I just like the default. It's *comfy.*", "happy",
                 tts="Yep. I made this game. I just like the default. It's comfy."),
    CUT(*WIDE), N("Never judge a player by their *skin.*", tts="Never judge a player by their skin."),
    # ---- comeback
    CUT(*JAKE), EMO("jake", "happy"), S("jake", "So... can I get *admin?*", "happy", tts="So... can I get admin?"),
    CUT(*LEO), EMO("leo", "type"), SFX("click"), S("leo", "Sure. Here's your *admin skin.*", "smug"),
    CUT(*PAIR), SFX("glitch"), OUTFIT("jake", "default"), EMO("jake", "shock"), PAUSE(0.8),
    S("jake", "*Hey!*", "shock"), EMO("leo", "dance"), S("leo", "Now we *match!*", "dance"), SFX("laugh"),
    CUT(*WIDE), EMO("emma", "laugh"), N("*Follow* for a new story every day!", tts="Follow for a new story every day!", end_sting=True),
    ("end", None, None, {"dur": 2.0}),
]
