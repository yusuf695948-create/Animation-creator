# Room 204: "He did nothing in the group project — then he got the best grade"
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_project.mp4"
TITLE = ["HE DID NOTHING IN THE PROJECT", "...and got the best grade"]
CAST = cast(teacher_x=1010)
SCRIPT = [
    CUT(*FRONT), N("Ryan and Mia worked on the volcano project for *two weeks.*"),
    CUT(*TYLER), EMO("tyler", "happy"), N("Tyler? He did *nothing.*"),
    CUT(*GRANT), S("grant", "Tyler. Since you did *so* much work... *you* present.", "point"),
    CUT(*TYLER), PROP("tyler", "poster_volcano"), S("tyler", "Uh... okay.", "oops"),
    S("tyler", "This is a *volcano.* It is... *hot.*", "hold"),
    CUT(*RYAN), S("ryan", "We are *so* dead.", "facepalm"),
    CUT(*TYLER), S("tyler", "Imagine a mountain... that's *really* angry. *KABOOM!*", "hold", tts="Imagine a mountain... that's really angry. Kaboom!"),
    CUT(*WIDE), SFX("laugh"), EMO("zoe", "laugh"), EMO("sam", "laugh"), EMO("mia", "laugh"),
    N("The class *loved* it."),
    PROP("grant", "test_aplus"),
    CUT(*GRANT), S("grant", "Tyler... that was *fantastic.* A-plus!", "hold", tts="Tyler... that was fantastic. A plus!"),
    CUT(*TYLER), S("tyler", "Thank you. I worked *really* hard.", "hold_smug"),
    CUT(1.6, 330, 900), EMO("ryan", "annoyed"), EMO("mia", "annoyed"),
    S("mia", "He did. Not. *One.* Thing.", "annoyed"),
] + END204
