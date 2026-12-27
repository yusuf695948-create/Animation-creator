# Shared cast and camera presets for the "Room 204" channel (flat school-comedy style, kind="teen").
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from steps import *
SK1, SK2, SK3 = (0.99, 0.82, 0.68), (0.6, 0.4, 0.27), (0.85, 0.62, 0.45)
BACK = dict(desk=True, lift=300, scale=0.78)
def T(x, voice, speed=1.08, facing=1, z=None, front=False, **look):
    d = dict(kind="teen", x=x, voice=voice, speed=speed, facing=facing, look=look)
    if z is not None: d["z"] = z
    return d
def cast(teacher_x=1450, **over):   # teacher stands at x=1010 when present. Voices upgraded Dec 2026 (owner: "normal AI voice"): Sam am_fenrir, Tyler am_puck
    c = {
        "zoe":   T(60, "af_bella", 1.1, 1, **BACK, skin=SK1, hair=(0.95, 0.75, 0.3), hair_style="long", shirt=(0.9, 0.45, 0.55)),
        "mia":   T(420, "af_kore", 1.05, -1, **BACK, skin=SK2, hair=(0.12, 0.08, 0.06), hair_style="curly", shirt=(0.35, 0.65, 0.45), collar=(1, 1, 1)),
        "sam":   T(780, "am_fenrir", 1.05, -1, **BACK, skin=SK3, hair=(0.45, 0.28, 0.14), hair_style="part", shirt=(0.55, 0.6, 0.65)),
        "grant": T(teacher_x, "bm_george", 1.0, -1, z=-150, desk=False, skin=SK1, hair=(0.62, 0.62, 0.65), hair_style="bald",
                   mustache=(0.62, 0.62, 0.65), glasses=True, eye_r=36, shirt=(0.95, 0.95, 0.92), vest=(0.55, 0.38, 0.25),
                   tie=(0.25, 0.35, 0.65), sleeve=(0.95, 0.95, 0.92), pants=(0.35, 0.33, 0.38), scale=1.08),
        "ryan":  T(230, "am_liam", 1.08, 1, desk=True, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="messy", shirt=(0.85, 0.25, 0.25), hood=True),
        "tyler": T(640, "am_puck", 1.08, -1, desk=True, skin=SK3, hair=(0.2, 0.14, 0.1), hair_style="buzz", shirt=(0.95, 0.6, 0.15), hood=True),
    }
    for k, v in over.items(): c[k] = v
    return c
WIDE = (1.0, 560, 1170); RYAN = (2.0, 230, 1010); TYLER = (2.0, 640, 1010); MIA = (2.5, 420, 800)
ZOE = (2.5, 80, 800); SAM = (2.5, 780, 800); GRANT = (2.0, 990, 800); FRONT = (1.45, 440, 1060)
COMMON = dict(PART="", END_TITLE="THE END", NEXT="FOLLOW FOR MORE ROOM 204", SUBS=True, MUSIC0="comedy", TITLE_BAND=True,
              GAP_SAY=0.2, GAP_NARR=0.25, VOICES={"narr": ("am_michael", 1.08)}, BG="class_flat", ZOOM0=WIDE)
END204 = [N("*Follow* for more Room 204!"), ("end", None, None, {"dur": 2.2})]
