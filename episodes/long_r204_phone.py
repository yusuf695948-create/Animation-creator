# Room 204 long video (16:9): "Operation: Get The Phone" — Mr. Grant locks Tyler's phone in his drawer at 8:01 AM.
# Plan A (the distraction: British kings), Plan B (compliments: "the GOAT"), Plan C (Sam's ruler grabber steals the tea),
# lunch: the truth (Tyler's dog Waffles has surgery), Plan D: just ASK — Tyler chickens out twice, asks at 2:59 PM.
# Twist: Tyler's mum (Grant's sister, canon from r204_uncle) texted Grant at ten — Waffles is fine; Grant waited all day
# for Tyler to simply ask. Comeback: the bell rings at 3:00 — "you could have just waited."
# Render: ./render_long.sh episodes/long_r204_phone.py 4
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); from room204 import *
globals().update(COMMON)
OUT = "r204_phone_long.mp4"
LANDSCAPE = True; FPS = 30; TITLE_BAND = False
TITLE = ["", ""]; NEXT = "SUBSCRIBE FOR MORE ROOM 204"
START_T = 0.0; GAP_SAY = 0.3; GAP_NARR = 0.4
WIDE = (0.9, 560, 1080); RYAN = (1.35, 260, 950); TYLER = (1.35, 640, 950); MIA = (1.5, 420, 780)
ZOE = (1.5, 140, 780); SAM = (1.5, 760, 780); GRANT = (1.4, 1010, 830); FRONT = (1.2, 460, 1030)
DESK = (1.3, 1150, 860); GDESK = (1.4, 1300, 830)
CAST = cast(teacher_x=1010)
def UP(k, x=-999, facing=None):        # the same kid standing up (no desk, no back-row lift)
    b = CAST[k]; lk = dict(b["look"], desk=False); lk.pop("lift", None); lk.pop("scale", None)
    return dict(b, x=x, look=lk, facing=facing or b["facing"])
def EMPTY(k):                          # the kid's empty desk while they are standing
    b = CAST[k]; return dict(b, x=-999, look=dict(b["look"], desk_only=True))
CAST.update({
    "ryan_up": UP("ryan"), "ryan_desk": EMPTY("ryan"),
    "tyler_up": UP("tyler", facing=1), "tyler_desk": EMPTY("tyler"),
    "sam_r": dict(CAST["sam"], x=-999, facing=1),
    "tdesk": dict(kind="object", x=1330, voice="am_adam", front=True, look=dict(scale=1.25)),
    "mugd": dict(kind="object", x=-999, voice="am_adam", front=True, look=dict(y=1222, scale=0.9)),
    "grab": dict(kind="object", x=-999, voice="am_adam", front=True, look=dict(y=905, scale=0.8, rot=0.72)),
    "grab2": dict(kind="object", x=-999, voice="am_adam", front=True, look=dict(y=905, scale=0.8, rot=0.3)),   # lifted, with the mug
})
KIDS = ("zoe", "mia", "sam", "ryan", "tyler")
def ALL(emo, *skip): return [EMO(k, emo) for k in KIDS if k not in skip]
def CH(title): return ("chapter", None, title, {})
def TIME(text): return ("year", None, text, {})
def BANNER(text, color=(1, 0.85, 0.2), dur=1.3): return ("banner", None, text, {"dur": dur, "color": color})
RED = (1, 0.35, 0.35)
def INS(item, dur=3.5, scale=4.5, dy=330): return ("insert", None, item, {"dur": dur, "scale": scale, "dy": dy})
def STAND(k, emo="normal"): return [PLACE(k, -999), PLACE(k + "_desk", CAST[k]["x"]), PLACE(k + "_up", CAST[k]["x"], emo)]
def SIT(k, emo="normal"): return [PLACE(k + "_up", -999), PLACE(k + "_desk", -999), PLACE(k, CAST[k]["x"], emo)]
def M(who, a, b, dur=1.0, wait=True): return MOVE(who, a, b, dur, wait)
NOTE = "note:Dear Mr. Grant,|Tyler's phone has feelings.|It is scared and alone|in your drawer.|Please free it.|- A Friend"
SCRIPT = [
    # ================================================================ cold open: 2:59 PM
    CH("Intro"), PROP("tdesk", "teacher_desk"),
    *STAND("tyler", "nervous"), PLACE("tyler_up", 1010, "nervous"), PLACE("grant", 1340, "cross"), *ALL("stare", "tyler"),
    CUT(*DESK), TIME("2:59 PM"),
    N("Tyler tried *EVERYTHING* to get his phone back. Now he has one plan left. The *craziest* plan of all."),
    CUT(*FRONT), S("ryan", "He's actually going to *do* it.", "whisper"),
    S("mia", "Nobody has ever tried *Plan D.*", "whisper"),
    SFX("rewind"), TIME("8:01 AM"),
    # ================================================================ chapter 1: 8:01 AM
    CH("8:01 AM: The Phone"), *SIT("tyler", "normal"), PLACE("grant", 1010, "normal"), *ALL("normal"),
    CUT(*WIDE), S("grant", "Good morning, class. Today, we will learn about the *Tudors.*", "normal"),
    SFX("ring"), *ALL("shock", "tyler"), EMO("tyler", "hold_shock"), PROP("tyler", "phone"),
    CUT(*TYLER), S("tyler", "Oh no. *Oh no, no, no.*", "hold_shock"),
    CUT(*GRANT), S("grant", "Mr. Tyler. What is our rule about *phones?*", "stare", tts="Mister Tyler. What is our rule about phones?"),
    CUT(*TYLER), S("tyler", "Phones are... for *emergencies?*", "nervous"),
    CUT(*GRANT), S("grant", "Phones go in my drawer. Until the *end of the day.*", "hands_hips"),
    CUT(*TYLER), S("tyler", "But Mr. Grant, I *NEED* it today! Please!", "nervous", tts="But Mister Grant, I need it today! Please!"),
    CUT(*GRANT), S("grant", "Rules are rules. *Hand it over.*", "reach"),
    CUT(*FRONT), PROP("tyler", None), EMO("tyler", "sad"), PROP("grant", "phone"), EMO("grant", "hold"), PAUSE(0.4),
    CUT(*WIDE), M("grant", 1010, 1340, 1.0), PROP("grant", None), SFX("snap"), EMO("grant", "smug"),
    CUT(*GDESK), S("grant", "In the drawer. *Locked.* And the key goes... in my vest pocket.", "smug"),
    M("grant", 1340, 1010, 1.0, False),
    CUT(*FRONT), S("ryan", "Bro. He's your *uncle.* Just ask him nicely!", "whisper"),
    S("tyler", "Are you kidding? At home, he's Uncle Grant. At school, he's... *Mr. Grant.*", "whisper", tts="Are you kidding? At home, he's Uncle Grant. At school, he's... Mister Grant."),
    CUT(*ZOE), S("zoe", "What's so important anyway? Is your *crush* texting you?", "smug"),
    CUT(*TYLER), S("tyler", "*No!*", "blush"),
    CUT(*RYAN), S("ryan", "It's his crush.", "smug"),
    CUT(*TYLER), S("tyler", "It's NOT my *crush!*", "annoyed", tts="It's not my crush!"),
    CUT(*MIA), S("mia", "Then why do you need it so *badly?*", "whisper"),
    CUT(*TYLER), S("tyler", "I... just do. Guys, I need a *plan.*", "nervous"),
    CUT(*SAM), S("sam", "You mean... *plans.* Plural.", "smug"),
    CUT(*WIDE), BANNER("OPERATION: GET THE PHONE"),
    # ================================================================ plan A: the distraction
    CH("Plan A: The Distraction"), TIME("9:15 AM"), *ALL("normal"),
    CUT(*ZOE), S("zoe", "Leave it to me. I'll ask him about British kings. He *LOVES* British kings.", "smug"),
    CUT(*RYAN), S("ryan", "And while he talks... I sneak to the *drawer.*", "smug"),
    CUT(*ZOE), EMO("zoe", "raise"), S("zoe", "Mr. Grant? Who was the *best* British king ever?", "raise", tts="Mister Grant? Who was the best British king ever?"),
    CUT(*GRANT), S("grant", "Oh! Oh, what a *splendid* question, Zoe!", "joy"),
    EMO("grant", "happy_r"), S("grant", "Well. It all began in the year ten sixty-six...", "happy_r"),
    CUT(*WIDE), *STAND("ryan", "smug"), M("ryan_up", 230, 560, 2.4, False),
    S("grant", "...when William the Conqueror sailed across the *Channel...*", "happy_r"),
    S("grant", "...and then came Henry the First, Henry the Second, Henry the *Third...*", "happy_r"),
    CUT(*GRANT), S("grant", "Ryan. *Sit.*", "stare_r"),
    CUT(*WIDE), EMO("ryan_up", "oops"), PAUSE(0.6), M("ryan_up", 560, 230, 0.8), *SIT("ryan", "facepalm"),
    CUT(*RYAN), S("ryan", "He didn't even *LOOK* at me!", "shock"),
    CUT(*GRANT), S("grant", "Thirty years of teaching, Mr. Ryan. I can hear sneakers *think.*", "smug_r", tts="Thirty years of teaching, Mister Ryan. I can hear sneakers think."),
    CUT(*WIDE), TIME("40 MINUTES LATER"), EMO("zoe", "sleep"), EMO("sam", "sleep"), EMO("grant", "happy"),
    S("grant", "...and THAT, Zoe, is why Henry the Eighth had *six wives.* Zoe?", "happy"),
    CUT(*ZOE), PAUSE(0.4), S("zoe", "Zzz... mmm... six *pancakes...*", "sleep"),
    CUT(*MIA), S("mia", "She asked the question... and *she* fell asleep.", "facepalm"),
    CUT(*WIDE), BANNER("PLAN A: FAILED", RED),
    # ================================================================ plan B: the compliments
    CH("Plan B: The Compliments"), TIME("10:30 AM"), *ALL("normal"),
    CUT(*MIA), S("mia", "Plan B. *Everybody* loves compliments. We make him so happy, he gives the phone back.", "smug"),
    CUT(*RYAN), EMO("ryan", "point"), S("ryan", "Mr. Grant! Your tie is *FIRE* today.", "point", tts="Mister Grant! Your tie is fire today."),
    CUT(*GRANT), S("grant", "My tie is... on fire?", "shock"),
    CUT(*ZOE), S("zoe", "And your glasses make you look *super* smart!", "happy"),
    CUT(*GRANT), S("grant", "I *am* super smart.", "smug"),
    CUT(*MIA), S("mia", "And your mustache is... *majestic.*", "happy"),
    CUT(*SAM), S("sam", "Honestly, sir? You're the *GOAT.*", "smug", tts="Honestly, sir? You're the goat."),
    CUT(*GRANT), S("grant", "A *goat?*", "annoyed"),
    CUT(*TYLER), S("tyler", "Greatest. Of. All. *Time!*", "cheer"),
    CUT(*GRANT), S("grant", "Ah. Thank you. I am *aware.*", "smug"),
    S("grant", "And the answer is still *no.*", "smug"),
    S("grant", "Because this... is what my nephew calls... *sus.*", "smug"),
    CUT(*TYLER), S("tyler", "He learned that from *me.* I hate it here.", "facepalm"),
    CUT(*WIDE), SFX("laugh"), PAUSE(0.4),
    CUT(*ZOE), S("zoe", "Fine. Plan B and a half. A *letter.*", "write"),
    CUT(*WIDE), PROP("grant", NOTE), EMO("grant", "read"), PAUSE(0.5), INS(NOTE, 5.0, 3.4, 330),
    S("grant", "Dear Mr. Grant. Tyler's phone has feelings. It is scared and alone in your drawer. Please *free* it.", "read",
      tts="Dear Mister Grant. Tyler's phone has feelings. It is scared and alone in your drawer. Please free it."),
    CUT(*GRANT), S("grant", "Signed... *A Friend.* Zoe. Phones cannot write letters.", "stare", tts="Signed... A Friend. Zoe. Phones cannot write letters."),
    CUT(*ZOE), S("zoe", "That's what they *want* you to think.", "smug"),
    CUT(*WIDE), PROP("grant", None), BANNER("PLAN B: FAILED", RED),
    # ================================================================ plan C: the grabber
    CH("Plan C: The Grabber"), TIME("11:20 AM"), *ALL("normal"), PLACE("grant", 1340, "normal"), PLACE("mugd", 1250), PROP("mugd", "mug"),
    PLACE("sam", -999), PLACE("sam_r", 780, "hold_smug"), PROP("sam_r", None),
    CUT(*SAM), S("sam_r", "Plan C. I didn't want to use it. But I *built* something.", "hold_smug"),
    CUT(*RYAN), S("ryan", "Is that... twelve rulers taped *together?*", "shock"),
    CUT(*SAM), S("sam_r", "Six. The other six are for *version two.*", "hold_smug"),
    CUT(*MIA), S("mia", "Sam. Who *ARE* you?", "shock"),
    CUT(*SAM), S("sam_r", "Step one: grab his tea. Step two: when he looks for the tea... grab the *key.*", "hold_smug"),
    CUT(*RYAN), S("ryan", "That's... actually *genius.*", "shock"),
    CUT(*GDESK), S("grant", "Now. Please read pages forty to fifty. *Silently.*", "normal"),
    EMO("grant", "read"),
    CUT(*WIDE), N("Sam had *one* shot."),
    MUSIC("tense"), PAUSE(0.6), SFX("whoosh"), PLACE("grab", 885), PROP("grab", "grabber"), PAUSE(1.0),
    CUT(1.6, 1180, 1000), PAUSE(0.6), SFX("snap"), PLACE("mugd", -999), PROP("grab", "grabber_mug"), PAUSE(0.4), SFX("whoosh"), PLACE("grab", -999), PLACE("grab2", 885), PROP("grab2", "grabber_mug"), PAUSE(0.8),
    CUT(*SAM), S("sam_r", "Step one... *complete.*", "hold_smug"),
    CUT(*GDESK), EMO("grant", "reach"), PAUSE(0.6), EMO("grant", "shock"), PAUSE(0.4),
    CUT(*WIDE), MUSIC("comedy"), *ALL("shock", "sam"),
    CUT(1.15, 1150, 930), S("grant", "Samuel. Why is my tea... *floating?*", "stare"),
    CUT(*SAM), EMO("sam_r", "hold_shock"), S("sam_r", "...Science?", "hold_shock"),
    CUT(*GDESK), S("grant", "Ten points for engineering. Minus *twenty* for stealing my tea.", "hands_hips"),
    CUT(*SAM), S("sam_r", "...That's fair.", "hold_shock"),
    CUT(*WIDE), BANNER("PLAN C: FAILED", RED), PLACE("grab2", -999), PLACE("sam_r", -999), PLACE("sam", 780, "sad"),
    # ================================================================ lunch: the truth
    CH("Lunch: The Truth"), TIME("12:30 PM: LUNCH"), PLACE("grant", -999), MUSIC("warm"),
    *ALL("normal"), PROP("ryan", "lunchbox"), EMO("ryan", "hold"),
    CUT(*FRONT), S("ryan", "Three plans. Three and a half *fails.* We're out of ideas, bro.", "hold"),
    CUT(*MIA), S("mia", "Tyler. Be honest. Why do you *need* that phone today?", "normal"),
    CUT(*TYLER), S("tyler", "...It's Waffles. My dog.", "sad"),
    S("tyler", "He's having surgery today. Mom promised she'd text me the *second* it's over.", "sad"),
    CUT(*WIDE), *ALL("sad", "tyler"), PAUSE(0.6),
    CUT(*ZOE), S("zoe", "Oh, Tyler. Why didn't you *SAY* something?", "sad"),
    CUT(*SAM), S("sam", "I would have built a *bigger* grabber.", "sad"),
    CUT(*RYAN), S("ryan", "And I would have stopped saying it's your crush.", "sad"),
    CUT(*MIA), S("mia", "Okay. Plan D. We tell Mr. Grant the *truth.*", "point", tts="Okay. Plan D. We tell Mister Grant the truth."),
    CUT(*TYLER), S("tyler", "The truth? That's the *craziest* plan yet!", "shock"),
    S("tyler", "What if he says no? What if he gets *mad?*", "nervous"),
    CUT(*ZOE), S("zoe", "What if he says *yes?*", "happy"),
    CUT(*TYLER), S("tyler", "...That's even *scarier.*", "nervous"),
    CUT(*RYAN), S("ryan", "Bro. It's still less crazy than twelve rulers.", "smug"),
    CUT(*SAM), S("sam", "*Six.*", "annoyed"),
    CUT(*WIDE), PROP("ryan", None), BANNER("PLAN D: THE TRUTH"),
    # ================================================================ plan D: just ask
    CH("Plan D: Just Ask"), MUSIC("comedy"), PLACE("grant", 1010, "normal"), *ALL("normal"),
    TIME("1:00 PM"), CUT(*TYLER), EMO("tyler", "raise"), S("tyler", "Mr. Grant? Can I... ask you something?", "raise", tts="Mister Grant? Can I... ask you something?"),
    CUT(*GRANT), S("grant", "Yes, Tyler?", "normal"),
    CUT(*TYLER), S("tyler", "Can I... go to the *bathroom?*", "nervous"),
    CUT(*WIDE), *ALL("facepalm", "tyler"), PAUSE(0.6),
    TIME("2:00 PM"), CUT(*TYLER), EMO("tyler", "raise"), S("tyler", "Mr. Grant? What's your... favorite kind of *dog?*", "raise", tts="Mister Grant? What's your... favorite kind of dog?"),
    CUT(*GRANT), S("grant", "A golden retriever. Like *Waffles.* Why?", "normal"),
    CUT(*TYLER), S("tyler", "No... *reason.*", "nervous"),
    CUT(*RYAN), S("ryan", "*Bro.*", "facepalm"),
    TIME("2:30 PM"), CUT(*TYLER), EMO("tyler", "raise"), S("tyler", "Mr. Grant? I just wanted to say...", "raise", tts="Mister Grant? I just wanted to say..."),
    S("tyler", "...nice *tie.*", "nervous"),
    CUT(*GRANT), S("grant", "Still on fire, I hear.", "smug"),
    TIME("2:59 PM"), CUT(*MIA), S("mia", "Tyler. One minute left. It's *now* or never.", "whisper"),
    CUT(*WIDE), M("grant", 1010, 1340, 0.8), EMO("grant", "cross"), *STAND("tyler", "nervous"), M("tyler_up", 640, 1010, 1.6),
    *ALL("stare", "tyler"),
    CUT(*DESK), S("tyler_up", "Mr. Grant... My dog Waffles is having surgery today.", "nervous", tts="Mister Grant... My dog Waffles is having surgery today."),
    S("tyler_up", "Mom said she'd text me when it's over. Can I *please* check my phone? Just once?", "nervous"),
    PAUSE(1.2), CUT(*GDESK), S("grant", "...*Finally.*", "smug"),
    CUT(*DESK), S("tyler_up", "Finally?", "shock"),
    S("grant", "Your mum texted *ME* at ten o'clock, Tyler. She's my sister. Remember?", "smug", tts="Your mum texted me at ten o'clock, Tyler. She's my sister. Remember?"),
    PROP("grant", "phone_dog"), EMO("grant", "hold"), SFX("magic"), INS("phone_dog", 4.0, 5.0, 330),
    S("grant", "Waffles is *fine.* He's already eating his second breakfast.", "hold"),
    CUT(*WIDE), SFX("applause"), *ALL("cheer", "tyler"), EMO("tyler_up", "joy"), PAUSE(1.2),
    CUT(*DESK), S("tyler_up", "Wait. You *KNEW?* The whole day?!", "shock", tts="Wait. You knew? The whole day?!"),
    S("grant", "I was waiting all day... for you to simply *ask.*", "happy"),
    CUT(*RYAN), S("ryan", "So the whole time... we could have just *asked?*", "shock"),
    CUT(*GDESK), S("grant", "Mr. Ryan. That is the first *smart* thing you've said all day.", "smug", tts="Mister Ryan. That is the first smart thing you've said all day."),
    CUT(*DESK), PROP("grant", "phone"), EMO("grant", "pass"), PAUSE(0.5), PROP("grant", None), PROP("tyler_up", "phone"), EMO("tyler_up", "hold_happy"),
    S("grant", "Remember, Tyler. The truth is always *Plan A.*", "happy"),
    # ================================================================ the bell
    CH("The Bell"), CUT(*WIDE), M("tyler_up", 1010, 640, 1.0), *SIT("tyler", "hold_happy"), PROP("tyler", "phone"), M("grant", 1340, 1010, 0.8),
    CUT(*GRANT), S("grant", "Oh, and by the way. I *graded* your plans.", "smug"),
    S("grant", "Plan A. Zoe fell asleep. *Two* out of ten.", "smug"),
    CUT(*ZOE), S("zoe", "Worth it.", "smug"),
    CUT(*GRANT), S("grant", "Plan B. I *am,* in fact, the goat. Five out of ten.", "smug"),
    S("grant", "Plan C... Samuel. That grabber was *genuinely* impressive. Ten out of ten.", "happy"),
    CUT(*SAM), S("sam", "Thank you, *sir.*", "blush"),
    CUT(*GRANT), S("grant", "Minus ten for my *tea.*", "stare"),
    S("grant", "And Plan D... It took you seven hours. But you got there. *Ten* out of ten.", "happy"),
    CUT(*TYLER), PROP("tyler", None), S("tyler", "Thanks, Uncle— I mean... Mr. *Grant.*", "blush", tts="Thanks, Uncle... I mean... Mister Grant."),
    SFX("schoolbell"), TIME("3:00 PM"), CUT(*WIDE), *ALL("joy"), PAUSE(1.0),
    CUT(*GRANT), S("grant", "Oh, and Tyler? It's three o'clock. Phones go back at the end of the day.", "smug"),
    S("grant", "You could have just... *WAITED.*", "smug", tts="You could have just... waited."),
    CUT(*WIDE), SFX("boom"), *ALL("shock"), PAUSE(0.6),
    CUT(*TYLER), S("tyler", "Seven hours. Four plans. Twelve rulers...", "facepalm"),
    CUT(*SAM), S("sam", "*SIX!*", "annoyed", tts="Six!"),
    CUT(*WIDE), SFX("laugh"), *ALL("laugh"), EMO("grant", "laugh"), PAUSE(0.8),
    N("Sometimes the hardest plan... is just telling the *truth.*", end_sting=True),
    N("*Subscribe* for more Room 204!"), ("end", None, None, {"dur": 3.0}),
]
