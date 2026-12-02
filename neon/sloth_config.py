# "LAST ONE HANGING WINS" — Gamer vs Gym Bro vs Dancer vs Climber vs ??? (a sloth!)
OUT = "last_one_hanging_sloth.mp4"
TITLE = "LAST ONE HANGING WINS"
HUD_LABEL = "STILL HANGING"
SIM_SPEED = 14
REVEAL_T = 23.5
END_T = 31.5
DUR = 34.0
WINNER = "SLOTH"
WINNER_COLOR = (0.55, 0.95, 0.45)
END_QUESTION = "WHO WOULD YOU BET ON?"
TRAITS = [
    dict(name="GAMER", color=(0.35, 0.65, 1.0), drop=5.5, quote="My hands only work on controllers!", voice="am_puck"),
    dict(name="GYM BRO", color=(1.0, 0.3, 0.3), drop=10.5, quote="Wait... this isn't leg day?!", voice="am_fenrir"),
    dict(name="DANCER", color=(1.0, 0.5, 0.85), drop=15.0, quote="I'm better on my toes!", voice="af_bella"),
    dict(name="CLIMBER", color=(1.0, 0.75, 0.25), drop=19.5, quote="Okay... I'm impressed.", voice="am_echo"),
    dict(name="???", color=(0.3, 0.95, 0.85), drop=None, quote="", voice=""),
]
SCALE = 1.3; FLOOR_Y = 1368
POSITIONS = [(140, 410), (690, 410), (277, 880), (553, 880), (415, 410)]
FINAL_LINES = [
    ("Sloths can hang for *hours.*", "am_onyx"),
    ("Even while *sleeping.*", "am_onyx"),
]
