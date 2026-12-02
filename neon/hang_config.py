# "LAST ONE HANGING WINS" — 5 traits hang from bars; they drop one by one; ??? = DISCIPLINE wins.
OUT = "last_one_hanging.mp4"
TITLE = "LAST ONE HANGING WINS"
HUD_LABEL = "STILL HANGING"
SIM_SPEED = 9            # timer runs 9x faster than real time
REVEAL_T = 23.5          # when ??? is revealed
END_T = 31.5             # end card starts
DUR = 34.0
WINNER = "DISCIPLINE"
WINNER_COLOR = (1.0, 0.82, 0.3)
END_QUESTION = "WHICH ONE ARE YOU?"
TRAITS = [
    dict(name="MOTIVATION", color=(0.35, 0.65, 1.0), drop=5.5, quote="I'm just not feeling it today...", voice="am_michael"),
    dict(name="ANGER", color=(1.0, 0.3, 0.3), drop=10.5, quote="I'm too tired to be mad!", voice="am_fenrir"),
    dict(name="EGO", color=(1.0, 0.9, 0.35), drop=15.0, quote="Wait... nobody's even watching?", voice="am_puck"),
    dict(name="TALENT", color=(0.85, 0.45, 1.0), drop=19.5, quote="This was supposed to be easy!", voice="af_nova"),
    dict(name="???", color=(0.3, 0.95, 0.85), drop=None, quote="", voice=""),
]
# bar positions: top row of three (??? in the middle), bottom row of two
SCALE = 1.3; FLOOR_Y = 1368   # virtual coordinates (screen = virtual * 1.3)
POSITIONS = [(140, 410), (690, 410), (277, 880), (553, 880), (415, 410)]
FINAL_LINES = [
    ("Motivation gets you *started.*", "am_onyx"),
    ("*Discipline* gets you *there.*", "am_onyx"),
]
