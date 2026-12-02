# Room 204: "He was late and blamed an alien spaceship — then the class backed him up"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_alien.mp4"
TITLE = ["HE WAS LATE AND BLAMED ALIENS", "...then the class backed him up"]
RW = T(1450, "am_liam", 1.08, -1, z=10, desk=False, skin=SK1, hair=(0.1, 0.07, 0.06), hair_style="messy", shirt=(0.85, 0.25, 0.25), hood=True,
       pants=(0.25, 0.3, 0.5), shoes=(1, 1, 1))
CAST = cast(teacher_x=1010, ryan_walk=RW, seat=T(230, "am_adam", desk_only=True))
CAST["ryan"]["x"] = -999
SCRIPT = [
    CUT(*WIDE), EMO("grant", "annoyed"),
    N("Ryan was *twenty minutes* late. Again."),
    MOVE("ryan_walk", 1450, 560, 1.6), EMO("ryan_walk", "nervous"),
    CUT(*GRANT), S("grant", "Ryan. You are *twenty minutes* late.", "annoyed", tts="Ryan. You are twenty minutes late."),
    CUT(1.9, 560, 820), S("ryan_walk", "I can explain! A *spaceship* landed on my street!", "shock"),
    CUT(*GRANT), S("grant", "A spaceship.", "annoyed"),
    PLACE("ryan_walk", -999),
    CUT(*TYLER), S("tyler", "It's true! I *saw* it too!", "raise_r"),
    CUT(*GRANT), S("grant", "Tyler, you were here the *whole* time.", "point"),
    CUT(*TYLER), S("tyler", "...Through the *window.*", "nervous_r"),
    CUT(*ZOE), S("zoe", "I saw it too. It was *purple.*", "raise"),
    CUT(*SAM), S("sam", "Actually... it had *three* lights.", "raise_l"),
    CUT(*WIDE), PLACE("seat", -999), PLACE("ryan", 230, "smug"),
    S("grant", "...Fine. Sit down. *All* of you have detention.", "facepalm"),
    CUT(*RYAN), S("ryan", "Best. Class. *Ever.*", "joy"),
] + END204
