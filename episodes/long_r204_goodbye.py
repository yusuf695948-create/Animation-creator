# Room 204 long video (16:9): "Mr. Grant Is Leaving" — at 8 AM Ryan overhears Mr. Grant on the phone: "Thirty years...
# it's time. Friday is my last day... the kids don't know. Goodbye, old friend." Friday is TODAY. Operation Goodbye:
# the card (Zoe sits on it; Sam writes one word), the cake (the cafeteria's last cake says HAPPY BIRTHDAY DYLAN; Sam
# fixes it with frosting and a ruler), lunch: the memories (Mia's test, Sam eating alone, Ryan's games, Zoe's jokes,
# Tyler's bike — Grant is Tyler's uncle, canon from r204_uncle), 2:59 PM the surprise. Twist: Grant isn't leaving —
# he was saying goodbye to his 30-year MUSTACHE. Sam's one word was "LEGEND". Comeback (Monday): clean-shaven Grant —
# "Are you the substitute?" — "Ryan. Detention." — "...Yep. That's him."
# Render: ./render_long.sh episodes/long_r204_goodbye.py 4
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_goodbye_long.mp4"
LANDSCAPE = True; FPS = 30; TITLE_BAND = False
TITLE = ["", ""]; NEXT = "SUBSCRIBE FOR MORE ROOM 204"
START_T = 0.0; GAP_SAY = 0.3; GAP_NARR = 0.4; YEAR_HOLD = 3.0
WIDE = (0.9, 560, 1080); RYAN = (1.35, 260, 950); TYLER = (1.35, 640, 950); MIA = (1.5, 420, 780)
ZOE = (1.5, 140, 780); SAM = (1.5, 760, 780); GRANT = (1.4, 1010, 830); FRONT = (1.2, 460, 1030)
DESK = (1.3, 1150, 860); GDESK = (1.4, 1300, 830)
CAST = cast(teacher_x=1010)
def UP(k, x=-999, facing=None):        # the same kid standing up (no desk, no back-row lift)
    b = CAST[k]; lk = dict(b["look"], desk=False); lk.pop("lift", None); lk.pop("scale", None)
    return dict(b, x=x, look=lk, facing=facing or b["facing"])
def EMPTY(k):                          # the kid's empty desk while they are away / standing
    b = CAST[k]; return dict(b, x=-999, look=dict(b["look"], desk_only=True))
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
G = CAST["grant"]
CAST.update({k + "_desk": EMPTY(k) for k in KIDS})
CAST.update({
    "ryan_up": UP("ryan", facing=1), "tyler_up": UP("tyler", facing=1),
    "grant_s": dict(G, x=-999, look=dict(G["look"], mustache=None)),      # Monday: no mustache
    "tdesk": dict(kind="object", x=1330, voice="am_adam", front=True, look=dict(scale=1.25)),
    "cake": dict(kind="object", x=-999, voice="am_adam", front=True, look=dict(y=1222, scale=1.0)),
    "bal1": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1150)), "bal2": dict(kind="object", x=-999, voice="am_adam", look=dict(y=1150)),
    "banner": dict(kind="object", x=-999, voice="am_adam", look=dict(y=505)),
})
def ALL(emo, *skip): return [EMO(k, emo) for k in KIDS if k not in skip]
def CH(title): return ("chapter", None, title, {})
def TIME(text): return ("year", None, text, {})
def BANNER(text, color=(1, 0.85, 0.2), dur=1.3): return ("banner", None, text, {"dur": dur, "color": color})
def INS(item, dur=3.5, scale=2.2, dy=330): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def STAND(k, emo="normal", x=None): return [PLACE(k, -999), PLACE(k + "_desk", CAST[k]["x"]), PLACE(k + "_up", x or CAST[k]["x"], emo)]
def SIT(k, emo="normal"): return [PLACE(k + "_up", -999), PLACE(k + "_desk", -999), PLACE(k, CAST[k]["x"], emo)]
def AWAY(*ks): return [x for k in ks for x in (PLACE(k, -999), PLACE(k + "_desk", CAST[k]["x"]))]
def BACK_(*ks): return [x for k in ks for x in (PLACE(k + "_desk", -999), PLACE(k, CAST[k]["x"], "normal"))]
def M(who, a, b, dur=1.0, wait=True): return MOVE(who, a, b, dur, wait)
def FACE(who, f): return ("face", who, None, {"f": f})
CARD = "bigcard:Dear Mr. Grant,|Thank you for 30 years.|We'll miss you!|- Room 204|LEGEND. (Sam)"
DECOR = [PLACE("banner", 560), PROP("banner", "banner:WE'LL MISS YOU, MR. GRANT!"), PLACE("bal1", -180), PROP("bal1", "balloons"),
         PLACE("bal2", 1560), PROP("bal2", "balloons"), PLACE("cake", 1290), PROP("cake", "cake:GOODBYE, MR. GRANT!")]
UNDECOR = [PLACE("banner", -999), PLACE("bal1", -999), PLACE("bal2", -999), PLACE("cake", -999)]
SCRIPT = [
    # ================================================================ cold open: 2:59 PM
    CH("Intro"), PROP("tdesk", "teacher_desk"), *DECOR, *ALL("cheer"), PLACE("grant", 1010, "shock"),
    CUT(*WIDE), TIME("2:59 PM"),
    N("Room 204 heard that Mr. Grant was *leaving.* Forever. So they planned the biggest goodbye in school *history.*",
      tts="Room 204 heard that Mister Grant was leaving. Forever. So they planned the biggest goodbye in school history."),
    N("There was just one *tiny* problem."),
    CUT(*FRONT), *ALL("nervous"), S("ryan", "Guys... what if we got it *wrong?*", "whisper"),
    SFX("rewind"), TIME("8:00 AM"),
    # ================================================================ chapter 1: the phone call
    CH("8:00 AM: The Phone Call"), *UNDECOR, *AWAY(*KIDS), PLACE("grant", 1350, "hold"), PROP("grant", "phone"), FACE("grant", 1),
    MUSIC("tense"), CUT(*WIDE),
    N("It started at eight o'clock. Ryan came to school early... for the *first time in his life.*"),
    PLACE("ryan_up", -250, "normal"), M("ryan_up", -250, 700, 1.6), EMO("ryan_up", "stare"),
    CUT(*GDESK), S("grant", "Thirty years... I know, dear. I know. It's *time.*", "hold"),
    CUT(1.35, 700, 950), S("ryan_up", "*Thirty years?*", "shock"),
    CUT(*GDESK), S("grant", "Friday is my last day. No, no. The kids don't know yet.", "hold"),
    S("grant", "I'll tell them at *three o'clock.*", "hold"),
    CUT(1.35, 700, 950), S("ryan_up", "Friday? That's... *today.*", "shock"),
    CUT(*GDESK), EMO("grant", "sad"), S("grant", "Goodbye, old friend. We had a *good run.*", "sad"),
    CUT(*WIDE), SFX("whoosh"), M("ryan_up", 700, -300, 0.7), PLACE("grant", -999), PROP("grant", None), FACE("grant", -1),
    TIME("8:15 AM"), *BACK_(*KIDS), MUSIC("comedy"), PLACE("ryan", -999), PLACE("ryan_desk", -999),
    PLACE("ryan_up", -250, "shock"), M("ryan_up", -250, 230, 0.6), *SIT("ryan", "shock"),
    CUT(*RYAN), S("ryan", "Guys. *Emergency.* Mr. Grant is *LEAVING.*", "shock", tts="Guys. Emergency. Mister Grant is leaving."),
    CUT(*ZOE), S("zoe", "Leaving? Like... going to the *bathroom?*", "normal"),
    CUT(*RYAN), S("ryan", "Like *FOREVER!* Thirty years. Last day. Three o'clock. I heard *everything.*", "shock"),
    CUT(*WIDE), *ALL("shock", "ryan"), SFX("boom"),
    CUT(*TYLER), S("tyler", "No way. He's my *uncle.* He would've told me... *right?*", "nervous"),
    CUT(*SAM), S("sam", "Thirty years. He's probably *retiring.*", "normal"),
    CUT(*RYAN), S("ryan", "Wait... isn't this *good* news? No more pop quizzes? No more *detentions?*", "smug"),
    CUT(*MIA), S("mia", "*Ryan!*", "annoyed"),
    CUT(*RYAN), PAUSE(0.5), S("ryan", "...I'm gonna miss the detentions.", "sad"),
    CUT(*MIA), S("mia", "We have until three o'clock. Let's give him the best goodbye *EVER.*", "point"),
    CUT(*WIDE), *ALL("cheer"), BANNER("OPERATION: GOODBYE"),
    # ================================================================ chapter 2: the card
    CH("9:00 AM: The Card"), TIME("9:00 AM"), *ALL("normal"), PLACE("grant", 1010, "normal"),
    CUT(*WIDE), S("grant", "Good morning, class. Today... *fractions.*", "normal"), *ALL("sad"),
    CUT(*ZOE), PROP("zoe", "paper"), EMO("zoe", "write"), S("zoe", "Everybody sign the card. Pass it *back.*", "whisper"),
    CUT(*MIA), PROP("zoe", None), PROP("mia", "paper"), EMO("mia", "write"), S("mia", "Thank you... for believing in *me.*", "write"),
    CUT(*RYAN), PROP("mia", None), PROP("ryan", "paper"), EMO("ryan", "write"), S("ryan", "Dear Mr. Grant... sorry about... *everything.*", "write", tts="Dear Mister Grant... sorry about... everything."),
    CUT(*SAM), PROP("ryan", None), PROP("sam", "paper"), EMO("sam", "write"), PAUSE(0.8), EMO("sam", "smug"),
    CUT(*RYAN), S("ryan", "Sam. You wrote *one word?*", "whisper"),
    CUT(*SAM), S("sam", "It's a *good* word.", "smug"),
    CUT(*GRANT), S("grant", "Is someone passing *notes* in my class?", "stare"),
    CUT(*ZOE), PROP("sam", None), EMO("zoe", "nervous"), PAUSE(0.4),
    CUT(*GRANT), S("grant", "Zoe. Why are you sitting on a *poster?*", "stare"),
    CUT(*ZOE), S("zoe", "Posture... *practice?*", "nervous"),
    CUT(*GRANT), PAUSE(0.5), S("grant", "...Carry on.", "stare"),
    # ================================================================ chapter 3: the investigation
    CH("10:00 AM: The Investigation"), TIME("10:00 AM"), *ALL("normal"),
    CUT(*FRONT), S("mia", "Tyler. You're family. Find out *where* he's going.", "whisper"),
    CUT(*TYLER), EMO("tyler", "raise"), S("tyler", "Uncle— I mean, Mr. Grant? Any... big plans? For the *future?*", "raise", tts="Uncle... I mean, Mister Grant? Any... big plans? For the future?"),
    CUT(*GRANT), S("grant", "Big changes, Tyler. After tomorrow... you won't even *recognize* me.", "smug"),
    CUT(*WIDE), *ALL("shock"), SFX("boom"),
    CUT(*ZOE), EMO("zoe", "raise"), S("zoe", "Will you... *miss* anything, sir?", "raise"),
    CUT(*GRANT), S("grant", "Thirty years is a long time, Zoe. You get... *attached.*", "sad"),
    CUT(*RYAN), S("ryan", "What will you do... without *us?*", "sad"),
    CUT(*GRANT), S("grant", "Without you? Ryan, I'm not— ...never mind. You'll see at *three o'clock.*", "normal",
                  tts="Without you? Ryan, I'm not... never mind. You'll see at three o'clock."),
    CUT(*SAM), S("sam", "He can't even *talk* about it. This is serious.", "whisper"),
    # ================================================================ chapter 4: the cake
    CH("11:00 AM: The Cake"), TIME("11:00 AM"), PLACE("grant", -999), *ALL("normal"), MUSIC("comedy"),
    CUT(*WIDE), N("While Mr. Grant was in the teachers' lounge, Tyler went on a *mission.*", tts="While Mister Grant was in the teachers' lounge, Tyler went on a mission."),
    *AWAY("tyler"), PLACE("tyler_up", 1500, "hold_happy"), PROP("tyler_up", "cake:HAPPY BIRTHDAY DYLAN"), M("tyler_up", 1500, 900, 1.2),
    CUT(1.35, 900, 950), S("tyler_up", "Got the *cake!*", "hold_happy"),
    INS("cake:HAPPY BIRTHDAY DYLAN", 3.0, 2.6, 300), PAUSE(0.8),
    CUT(*MIA), S("mia", "Tyler. Who... is *Dylan?*", "stare"),
    CUT(1.35, 900, 950), S("tyler_up", "It was the *only* cake left in the cafeteria.", "hold_shock"),
    CUT(*ZOE), S("zoe", "Somewhere, a kid named Dylan is having a *terrible* birthday.", "smug"),
    CUT(*SAM), S("sam", "Give it to me. I need frosting... and a *ruler.*", "smug"),
    CUT(*WIDE), MUSIC("dance"), PAUSE(1.2), SFX("magic"), PROP("tyler_up", "cake:GOODBYE, MR. GRANT!"), MUSIC("comedy"),
    INS("cake:GOODBYE, MR. GRANT!", 3.0, 2.6, 300), PAUSE(0.6),
    CUT(*SAM), S("sam", "*Engineering.*", "smug"),
    CUT(1.35, 900, 950), S("tyler_up", "Sorry, Dylan.", "hold_happy"),
    CUT(*WIDE), PROP("tyler_up", None), PLACE("tyler_up", -999), *SIT("tyler", "happy"),
    # ================================================================ chapter 4b: the memories
    CH("12:30 PM: The Memories"), TIME("12:30 PM"), *ALL("normal"), MUSIC("warm"),
    CUT(*WIDE), N("At lunch, nobody went to the cafeteria. They just... *talked.*"),
    CUT(*MIA), S("mia", "When I failed my first test... he stayed after school with me. Every day. For a *month.*", "sad"),
    S("mia", "He never told *anyone.*", "sad"),
    CUT(*SAM), S("sam", "When nobody sat with me at lunch... he said he needed help grading papers.", "normal"),
    S("sam", "He didn't. He just didn't want me to eat *alone.*", "sad"),
    CUT(*RYAN), S("ryan", "He gave me detention forty-two times.", "normal"),
    S("ryan", "...But he came to *every single one* of my basketball games.", "sad"),
    CUT(*ZOE), S("zoe", "He's the only teacher who laughs at my jokes. Even the *bad* ones.", "sad"),
    CUT(*TYLER), S("tyler", "He taught me how to ride a bike. When my dad *couldn't.*", "sad"),
    S("tyler", "...And I never even said *thank you.*", "sad"),
    CUT(*MIA), S("mia", "Then today... we say it. *All* of us.", "normal"),
    # ================================================================ chapter 5: the song
    CH("1:30 PM: The Song"), TIME("1:30 PM"), *ALL("normal"), MUSIC("comedy"),
    CUT(*ZOE), S("zoe", "Okay. Last thing. A goodbye *song.* I wrote it myself.", "smug"),
    CUT(*WIDE), *ALL("happy"), PAUSE(0.3),
    S("zoe", "Goodbye, Mister Grant... we will miss your... pop *quizzes...*", "joy", tts="Goodbye, Mister Grant... we will miss your... pop quizzes!"),
    S("ryan", "And your *detentions!*", "cheer"),
    S("tyler", "And your... *mustache!*", "cheer"),
    S("sam", "La la la... *fractions!*", "cheer"),
    SFX("creak"), PLACE("grant", 1600, "stare"), M("grant", 1600, 1010, 1.0), *ALL("oops"),
    CUT(*GRANT), S("grant", "Was that... *singing?*", "stare"),
    CUT(*RYAN), S("ryan", "Choir homework.", "nervous"),
    CUT(*GRANT), S("grant", "We don't *have* a choir.", "stare"),
    CUT(*RYAN), S("ryan", "...Not with *that* attitude.", "smug"),
    CUT(*GRANT), PAUSE(0.4), S("grant", "I'll be back at three o'clock. Try not to *sing.*", "normal"),
    CUT(*WIDE), M("grant", 1010, 1600, 1.0), PLACE("grant", -999),
    # ================================================================ chapter 5b: the decorations
    CH("2:30 PM: The Decorations"), TIME("2:30 PM"), *ALL("normal"), MUSIC("comedy"),
    *STAND("ryan", "reach", 1000), PLACE("banner", 560), PROP("banner", "banner:WE'LL MISS YOU, MR. GANT!"),
    CUT(0.95, 600, 1060), S("ryan_up", "Banner's up! It looks *perfect.*", "cheer"),
    CUT(*MIA), S("mia", "Ryan... it says *Mister Gant.*", "facepalm"),
    CUT(1.35, 1000, 950), S("ryan_up", "...Who's *Gant?*", "shock"),
    CUT(*SAM), PROP("sam", "pencil"), S("sam", "Give me a marker.", "smug"), SFX("magic"), PROP("banner", "banner:WE'LL MISS YOU, MR. GRANT!"),
    S("sam", "*Engineering.*", "smug"), PROP("sam", None),
    CUT(*TYLER), S("tyler", "That's... just a *marker.*", "annoyed"),
    CUT(*SAM), S("sam", "*Engineering.*", "smug"),
    CUT(*WIDE), *SIT("ryan", "normal"), S("mia", "Places, everyone! He's *coming!*", "point"), *ALL("nervous"),
    # ================================================================ chapter 6: the surprise
    CH("2:59 PM: The Surprise"), TIME("2:59 PM"), *DECOR, *ALL("stare"), MUSIC("tense"),
    CUT(*WIDE), N("At 2:59... everything was *ready.*", tts="At two fifty-nine... everything was ready."),
    SFX("creak"), PLACE("grant", 1600, "normal"), M("grant", 1600, 1010, 1.4),
    *ALL("cheer"), SFX("applause"), S("tyler", "*SURPRISE!*", "cheer"),
    EMO("grant", "shock"), CUT(*GRANT), S("grant", "What... what is all *this?*", "shock"), MUSIC("warm"),
    CUT(*MIA), S("mia", "We know it's your last day, Mr. Grant. So we made you a *card.*", "happy", tts="We know it's your last day, Mister Grant. So we made you a card."),
    CUT(*GRANT), PROP("grant", "paper"), EMO("grant", "read"), INS(CARD, 5.0, 1.0, 330),
    S("grant", "Dear Mr. Grant. Thank you for thirty years. We'll miss you. Room 204.", "read",
      tts="Dear Mister Grant. Thank you for thirty years. We'll miss you. Room 204."),
    CUT(*TYLER), S("tyler", "Uncle Grant... thank you. For the bike. For *everything.*", "shy"),
    CUT(*GRANT), PROP("grant", None), S("grant", "I... I don't know what to *say.*", "sad"),
    CUT(*SAM), S("sam", "Where will you go, *sir?*", "sad"),
    CUT(*GRANT), S("grant", "Go? ...I'm not going *anywhere.*", "shock"),
    CUT(*WIDE), *ALL("shock"), SFX("boom"), PAUSE(0.5),
    # ================================================================ the truth
    CH("The Truth"), MUSIC("comedy"),
    CUT(*RYAN), S("ryan", "But I *heard* you! Thirty years! Last day! Goodbye, old *friend!*", "shock"),
    CUT(*GRANT), S("grant", "Ah. You heard *that.*", "normal"),
    S("grant", "Ryan... I was talking about my *mustache.*", "smug"),
    CUT(*WIDE), S("mia", "Your *MUSTACHE?!*", "shock"), *ALL("shock"),
    CUT(*GRANT), S("grant", "Thirty years together. My wife says it's time. Tomorrow... it's *gone.*", "sad"),
    CUT(*RYAN), S("ryan", "So we did all this... for a *MUSTACHE?*", "facepalm"),
    CUT(*GRANT), PAUSE(0.4), S("grant", "No, Ryan. You did all this... for *me.*", "happy"),
    S("grant", "In thirty years... nobody has *ever* done something like this.", "happy"),
    S("grant", "And Samuel. You wrote only *one* word.", "normal"),
    CUT(*SAM), S("sam", "*Legend.* ...I meant it.", "shy"),
    CUT(*GRANT), S("grant", "Thank you. *All* of you.", "happy"),
    S("grant", "Now... who wants *cake?*", "joy"),
    CUT(*TYLER), S("tyler", "It used to be a *Dylan* cake.", "nervous"),
    CUT(*GRANT), S("grant", "I *love* Dylan cake.", "joy"), SFX("laugh"),
    CUT(*WIDE), *ALL("laugh"), N("Don't wait for a goodbye... to say *thank you.*"),
    # ================================================================ comeback: Monday
    TIME("MONDAY"), *UNDECOR, *ALL("normal"), PLACE("grant", -999), MUSIC("comedy"),
    SFX("creak"), PLACE("grant_s", 1600, "normal"), M("grant_s", 1600, 1010, 1.4), *ALL("stare"),
    CUT(*GRANT), S("grant_s", "Good morning, class.", "normal"),
    CUT(*RYAN), PAUSE(0.6), S("ryan", "Um... are you the *substitute?*", "nervous"),
    CUT(*GRANT), S("grant_s", "Ryan. *Detention.*", "stare"),
    CUT(*RYAN), S("ryan", "...Yep. That's *him.*", "facepalm"), SFX("laugh"),
    CUT(*WIDE), *END204,
]
