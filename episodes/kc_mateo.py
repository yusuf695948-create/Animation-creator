# KIDS-CLUB: "The new kid didn't speak any English — so they learned his language"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from common_cast import *; from steps import *
OUT = "kc_mateo.mp4"
TITLE = ["THE NEW KID DIDN'T SPEAK ENGLISH", "...so they learned HIS language"]
PART = ""; END_TITLE = "THE END"; NEXT = "FOLLOW FOR A NEW STORY"
BG = "classroom"; ZOOM0 = (1.1, 560, 1230); GAP_SAY = 0.22; GAP_NARR = 0.3
L = leo_summer(300, 1); L["look"].update(desk=True)
MSK = (0.82, 0.6, 0.42)
MATEO = dict(kind="kid", x=1150, voice="em_alex", speed=1.0, facing=-1, color=(0.2, 0.55, 0.75),
             look=dict(skin=MSK, hair=(0.1, 0.07, 0.05), hair_style="short", jacket=(0.2, 0.6, 0.75), pants=(0.25, 0.25, 0.35),
                       mittens=MSK, shoes=(0.9, 0.9, 0.9), lift=20))
CAST = {"leo": L, "emma": emma_summer(470, 1, desk=True, lift=260, scale=0.85), "jake": jake_kid(150, 1, desk=True, lift=260, scale=0.85),
        "teacher": teacher(900, -1), "mateo": MATEO}
WIDE = (1.1, 560, 1230); LEO = (1.9, 300, 1100); TEACH = (1.8, 900, 1060); EMMA = (2.0, 470, 950); JAKE = (2.0, 160, 960)
MAT = (1.9, 680, 1080)
SCRIPT = [
    MOVE("mateo", 1150, 680, 1.4),
    S("teacher", "Class, this is *Mateo.* He just moved here from *Mexico!*", "happy"),
    CUT(*MAT), S("mateo", "Hola... no hablo *inglés.*", "nervous", tts="Hola... no hablo inglés."),
    N("(Hi... I don't speak *English.*)"),
    CUT(*JAKE), S("jake", "Uh... what did he *say?*", "nervous"),
    CUT(*WIDE), EMO("mateo", "sad"),
    N("All day, Mateo didn't say a *word.* At lunch, he sat *alone.*"),
    CUT(*LEO), PROP("leo", "translate_phone"), EMO("leo", "hold"),
    S("leo", "Okay... how do you say *friend* in Spanish?", "hold"),
    N("The next morning..."),
    CUT(*WIDE), PROP("leo", None),
    S("leo", "¡Hola, Mateo! ¿Quieres ser mi *amigo?*", "happy", lang="es", tts="¡Hola, Mateo! ¿Quieres ser mi amigo?"),
    N("(Hi, Mateo! Do you want to be my *friend?*)"),
    CUT(*MAT), S("mateo", "¡Sí! ¡*Amigos!*", "joy", tts="¡Sí! ¡Amigos!"),
    CUT(*EMMA), S("emma", "¡Hola, *Mateo!*", "joy", lang="es", tts="¡Hola, Mateo!"),
    CUT(*JAKE), S("jake", "Hola! ...That's the only word I *know.*", "nervous", tts="Hola! ...That's the only word I know."),
    CUT(*WIDE), SFX("laugh"), EMO("leo", "joy"),
    S("mateo", "Thank you... *friend!*", "happy", lang="en-us", tts="Thank you... friend!"),
    N("You don't need the same language to be *friends.*", end_sting=True),
] + END
