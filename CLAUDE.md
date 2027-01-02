# Channel notes for Claude

The owner runs a YouTube channel (currently named "KIDS-CLUB", audience: everyone, not only kids) with animated stories in English for a US audience. The owner writes in Russian — reply in Russian.

## Owner preferences (follow these)
- **No snow or winter** in new videos/Shorts unless the owner asks for it. Use other settings (park, school, beach, city, home, summer, autumn, etc.). The existing winter episodes stay as they are.
- Prefer **complete standalone stories** (problem → choice → resolution → moral → "Follow for a new story every day!"). Cliffhanger "Part 1 / to be continued" Shorts performed badly (4–7 views vs ~1,200 for complete stories).
- One main hero works well for long videos (Leo is the channel's recurring hero).
- Long videos: 16:9 (`LANDSCAPE = True`), with chapters and a "rules" structure if requested.
- Shorts: 9:16, 23–35 s, hook title at the top, captions with highlighted words.
- Upload advice to give: one video per day (never batches — 6 Shorts in an hour hurt each other), audience "Not made for kids".
- **Titles:** hero + situation + open question, joined with " — ", ending with `#animation`. No trailing "..." and no typos
  (give the exact title to copy). Good: "He broke his neighbor's window — and didn't run away #animation".
  Bad: "He broke his neighbors wingow….". Winners so far: "Lost puppy story #animation" (1,206), "Little Dreamers" (1,177),
  "Can the ball ESCAPE?" (885) — clear promise, 34–38 s.
- Deliver files under ~60 MB (the owner's phone could not download a 210 MB file): for long videos also make a 720p copy (`crf 30`, `-tune animation`).

- **2D only.** The owner decided: no 3D (no Blender / `three_d/`, no blocky 3D) for new videos. The 3D code stays in the repo but is not used.
- The owner liked the flat school-comedy style (reference: "Седьмой | The Seventh" on TikTok). Use `kind="teen"`
  + `class_flat` for that look, with our OWN characters and plots — never copy that show's characters, names or episodes.
- Room 204 voices were upgraded (Dec 2026, "normal AI voice"): Tyler `am_puck`, Sam `am_fenrir` in `episodes/room204.py`.
- **Room 204 series "TEXTS FROM 2036"** (owner asked, Dec 2026: an adventure story in 5 parts; Part 1 now, the next part only
  if the previous one reaches the view goal on its end card — "PART 2 AT 1,000 VIEWS"). The full 5-part plan is at the top of
  `episodes/r204_future_1.py` — keep later parts consistent with it (Sam is secretly the sender; clue: he rolled the pencil).
  Each part = a complete mini-adventure + a hook. Narrator `af_heart`, Ryan `am_michael`, future Ryan "am_michael:0.5+am_fenrir:0.5".
  This overrides the old "no Part 1 cliffhangers" rule for this series only; ask the owner for Part 1's views before Part 2.

- **No more planet/space videos** (owner, Dec 2026) — no Venus/Neptune/space facts. Weird facts on other topics are OK, drawn in OUR OLD cartoon style (`kind="kid"`, Leo & friends,
  speech bubbles, caption box). The owner rejected the simple "toon" explainer look — do not use `kind="toon"`.
  Only well-documented facts, listed at the top of the episode.

- **Retention recipe for KIDS-CLUB (owner says views are low):** cold open — the first frame already shows the payoff
  (`START_T = 0.0`, props/emotions set at t=0), narrator hook line in the first second, then `SFX("rewind")` +
  `("year", None, "1 DAY EARLIER", {})`; a twist (stranger is a millionaire, etc.); fast cuts on every line (`CUT`),
  `GAP_SAY = 0.15`, `BIGCAP = True`, reveal sounds (`boom`, `magic`), a funny comeback line at the end; 30–35 s.
  Example: `episodes/kc_millionaire.py`. Ask the owner for "Viewed vs swiped away" stats to judge what works.

- "Who's after you / bodyguard" slot format (`episodes/kc_slots_vampire.py`): only public-domain folklore monsters
  (vampire, werewolf, mummy, zombie, Medusa, ghost…) and our own characters — never Michael Myers, Pennywise, Kevin, Batman etc.
  When the owner asks for "famous superheroes/villains", use public-domain legends (Thor/Hercules from myth, Robin Hood,
  King Arthur, Blackbeard, Sherlock Holmes, Dracula) and our own superheroes — never Marvel/DC characters.
  The owner found the joke ending "too childish": after the spin, show a REAL fight (fight mode: health bars, ROUND 1 /
  FIGHT! / K.O., impacts, battle music, angry faces, no jokes in the fight) — `episodes/kc_fight_thor.py`. No gore.
  Owner's preferred version (~55–60 s, `episodes/kc_rescue_thor.py`): both reels spin at the same time; then a story —
  a boy alone at night, the villain appears first, the hero arrives and saves the boy, real fight, K.O., short ending.
  **Next fight video (owner, Dec 2026): the VILLAIN WINS** — the hero loses (hero K.O.), and **no health bars at the top**
  (do not turn on `fighthud`; keep impacts, ROUND 1 / FIGHT! / K.O. banners). Still no gore; the boy is not harmed
  (e.g. he escapes while the hero holds the villain off). Done in `episodes/kc_rescue_mummy.py` (Mummy beats Hercules);
  ask the owner how it performed before choosing who wins the next fight.
- **SCP fights** (owner asked, Dec 2026): allowed because the SCP Wiki is CC BY-SA 3.0 — draw OUR versions from the text,
  credit the author + link in the description and say the video is CC BY-SA 3.0; never SCP-173 (image not CC).
  Done: `episodes/kc_scp_682_096.py` (682 adapts and beats 096). Ask how it performed before the next one.
  The owner called the cartoon (`kind="kid"`/`"beast"`) version "bad animation" and asked for **realistic**: SCP/monster
  fights now use the realistic 2D look — `kind="lanky"` / `kind="reptile"` (`cartoon/creatures_real.py`), scene
  `site`/`site_breach`, `GRADE = True`, `IMPACT_STYLE = "real"`, `SUBS = True` (no speech bubbles, no comic "POW!").
  SCP slot rescue (owner: "spin — which SCP saves ME; the savers = the strongest, universe-destroying SCPs"):
  `episodes/kc_scp_rescue_001.py` — reels HUNTING YOU (106/682/096) + SAVES YOU (001 Gate Guardian/3812/2845/2317), a night
  guard ("YOU") with a flashlight, SCP-106 vs the Gate Guardian, the savior wins. Only use SCPs whose author
  you verified, and list every SCP shown (reel cards too) with its author in the description.
  The owner then asked for a "more realistic location with falling snow" for it — scene `snowsite`/`snowsite_breach`
  (night forest, perimeter fence, floodlight, bunker, layered snowfall). Snow is OK here because the owner asked.
  Owner feedback on it (v2): **no ROUND 1 / FIGHT! / K.O. banners** — just a cool fight (dashes, parries with sparks,
  knockbacks, a fire-pillar finisher); **show who is being saved** on screen (a realistic night guard `kind="human"` marked
  with a "YOU" tag, `("tag", who, "YOU", {"dur": ...})`); snow only when asked — **do not put snow in every video**.
  Next SCP (Dec 2026): `episodes/kc_scp_096_106.py` — no savior/slots: a guard sees a real photo of 096, runs TOWARD the
  106 breach (scene `sectorc`/`sectorc_breach`, no snow), 096 meets 106, 106 drags 096 into the floor; cold open + "10 MINUTES
  EARLIER". Credits: SCP-096 by Dr Dan, SCP-106 & SCP-682 (door label) by Dr Gears. Ask how it did before the next SCP.
  Owner asked "why do the two SCPs look alike?" — 106 had been the 096 `lanky` body recolored. **Every SCP needs its OWN
  body/silhouette**: 096 = `kind="lanky"` (tall, pale, very long arms), 106 = `kind="oldman"` (human height, hunched, hump,
  rotting dark skin, clawed hands, big bald head, grin), 682 = `kind="reptile"`, 001 = `kind="guardian"`.
  SCP wheel format (owner asked "SCP with a wheel", Dec 2026): `episodes/kc_scp_wheel_682.py` — scene `wheel` (prize wheel,
  `WHEEL = dict(label, segs, cards)`, tracks `wheel` (degrees; segment i is on top when angle ≡ 270 - i*360/n mod 360),
  `reveal`, `revealidx`). Spin 1 = SCP-096 ("already lost to 682"), spin 2 = SCP-001, Gate Guardian beats adapted 682 with light.
  Scarlet King vs SCP-CN-2510 (owner: "ABSS vs the Scarlet King"; ABSS = SCP-CN-2510 "Metanormalcy" by zhugan & Dr-wengwan,
  a phenomenon, not a creature): `episodes/kc_scp_cn2510_scarlet.py` — kinds `scarlet` (red armour, tall crown, ring of watching eyes; SCP-001
  Tufto's Proposal by Tufto) and `meta` = ABSS (half dark / half gold, yin-yang core, horns, rings — our own design, owner sent fan-art refs; never copy them; title uses the name "ABSS"), scene `redrealm`, tracks `grey` (world desaturates),
  `fade_<who>` (character greys out and crumbles), `appear_<who>`. 2510 wins: "a god is just another anomaly".
  SCP-939 vs SCP-049 (Jan 2027): `episodes/kc_scp_939_049.py` — 939 lures a guard with a woman's voice, then speaks in HIS voice;
  049 (Plague Doctor) dodges, ignores the fake "Doctor! Help me!" and kills it with one touch ("Another patient... cured"),
  then wants to "examine" the guard; sting: a second 939 outside the locked door (packs). New bodies: `kind="doctor"` (robe
  grown into the body, ceramic beak mask, brass-rimmed lenses, bag; emos point/reach/grab (touch glow)/dodge/bow/mean) and
  `kind="mimic"` (four-legged, translucent red, ribs showing, eyeless long head, glowing fangs; emos speak/roar/lunge/swipe/hit/ko/dead).
  Mimicked voices = offscreen cast members (`offscreen=True`, e.g. "v_guard" with the guard's voice). Credits: SCP-939 by Adam
  Smascher and EchoFourDelta; SCP-049 by Gabriel Jade, rewritten by djkaktus & Gabriel Jade (+ door labels 106/682/096). Ask how it did.
- **"Who protects YOU" legend fight** (owner, Jan 2027: "a fight where someone protects me"): `episodes/kc_rescue_arthur.py` —
  reels HUNTING YOU (Headless Horseman / Chupacabra / La Llorona / El Cucuy) + PROTECTS YOU (King Arthur / Thor / Beowulf);
  YOU = teen in a hoodie (`kind="human"`, `outfit="hoodie"`, `fog=False`, "YOU" tag) in Sleepy Hollow (scene `hollow`: autumn
  night, harvest moon, covered bridge, fog, pumpkins, falling leaves — no snow). New bodies: `kind="knight"` (plate armour,
  blue tabard with 3 gold crowns, red cape, crown, glowing Excalibur, two-handed grip; look `helmet/fur/crowns/tabard/cape`
  for Beowulf) and `kind="horseman"` (no head — smoke/embers from the collar, tattered coat, saber, flaming jack-o'-lantern;
  tracks `hold_<who>`, thrown pumpkin `pk_on/pk_x/pk_y`, `pk_burst`, `fade_<who>` = dissolves into embers + crows). Both use
  the guardian fight poses (+ `throw`, `present`, `fall`). Impact fx `lightpillar`; SFX `hooves`. No banners. Arthur wins.
  Ask how it did before the next fight (and who should win next).
- **Folklore monster fights** (owner: "El Silbón, he's popular now", Dec 2026): `episodes/kc_silbon_chupa.py` — El Silbón vs
  the Chupacabra (both folklore, free to use), realistic 2D look like the SCP Shorts, scene `llanos` (Venezuelan plains at
  night), own bodies `kind="silbon"` (hat, rags, sack of bones; tracks "grow", "ghost", "sack", "sackhead") and
  `kind="chupa"` (spines, tail, red eyes); SFX `silbon` / `silbon_far` (do-re-mi-fa-sol-la-si whistle), `bones`, `hiss`.
  Silbón wins (sack). Ask how it did; next opponents could be other legends (La Llorona, El Cucuy...), not copyrighted ones.
  Next: `episodes/kc_llorona_cucuy.py` — La Llorona vs El Cucuy (scene `river`: Mexican village river at night; kinds
  `llorona` (floating ghost, tracks "ghost_<who>", "lift_<who>") and `cucuy` (shaggy shadow monster, tracks "shade_<who>",
  "sink_<who>"); SFX `wail`, `splash`). La Llorona wins (drags him into the river). Ask how it did.
- **Anime requests** (a subscriber asked for Goku, Dec 2026): Goku / Dragon Ball are copyrighted — never draw them. Use the
  public-domain legend instead: Sun Wukong, the Monkey King ("Journey to the West") — `episodes/kc_wukong_thor.py`
  (Monkey King vs Thor from the Norse myths; Wukong wins with the hair clones + the growing staff). Kinds `wukong` / `thor`
  (`warrior()` in `cartoon/creatures_real.py`), scene `peak` (storm on a mountain top). Ask how it did before the next one.
  The owner then insisted on the real anime Goku (claimed Toei allowed it); we refused (we never draw copyrighted characters
  or look-alikes) and the owner then said: **no more Goku / Monkey-King videos at all**. Engine bits made for it stay
  (scene `falls`, kinds `erlang`, `hound`, wukong emos `temple`/`pop`) but are unused.
- **Voices:** the owner asked for a "normal AI voice". Kokoro quality grades: af_heart (A), af_bella (A-) are the best;
  best male voices are am_michael, am_fenrir, am_puck (C+). Avoid am_onyx (D) and slowed-down voices (speed < 0.95).
  Narrator for SCP/fight Shorts: `am_michael` at 1.0; monsters growl with SFX instead of talking. Blends work too:
  `VOICES = {"narr": ("am_michael:0.6+am_fenrir:0.4", 1.0)}`.
- **"In this town..." format** (owner: popular on YouTube): the first line is "In this town, [unusual rule]..." over a wide
  shot, then the hero breaks the rule's pattern, a twist, a moral and a comeback line; ~40 s, our cartoon style.
  Done: `episodes/kc_town_palm.py` (your palm shows your future job — Leo's is blank; the mayor's was blank too).
  Next ones need a NEW rule and twist (don't reuse palms/jobs). Done #2: `episodes/kc_town_friends.py` (a heart counter over
  your head shows how many friends you have — Jake's 312 drops to 1, it counts who SHOWS UP; `("badge", who, "312", {})`).
  Done #3 (owner asked for "Roblox characters"): `episodes/kc_town_skins.py` — OUR OWN blocky 2D avatars (`kind="block"`,
  scene `blocktown`), never real Roblox characters/logos/the word "Roblox" in titles. Rule: your skin shows how rich you are;
  default-skin Leo turns out to OWN the game. Outfits swap with a glitch: `("outfit", who, "gold", {})`; coin badges "$1,000,000",
  crown badge "OWNER"; SFX `glitch`, `click`.
  Done #4 (2D, after the owner rejected 3D): `episodes/kc_town_bell.py` — a golden bell rings over your head when you lie
  (`("badge", who, "LIE", {})` + `SFX("liebell")`, auto-hides after 1.9 s); Leo's "I'm fine" rings loudest; twist: the most
  common lie is "I'm fine". Don't reuse lies/bells next time.
  Done #5 (Jan 2027): `episodes/kc_town_shrink.py` — every mean word makes you shrink (track `("track", None, None,
  {"name": "size_<who>", "to": 0.5, "dur": 0.6})` scales any kid character; SFX `shrink` / `grow` slide whistles, `bark`);
  Max (tallest kid) shrinks to toy size, a puppy chases him, Leo saves him; kind words make you grow back. Don't reuse size.
  The owner then wanted the look of real Roblox "In this town" Shorts (recorded inside Roblox, 3D avatars in a town). We do NOT
  draw Roblox avatars/faces. Chosen workflow: **the owner records the footage in Roblox** (Brookhaven-type town game, friends
  as the cast) from our shot list (`shoot_plans/town_clothes.md`), and we edit: crop 9:16, Kokoro voices, BIGCAP captions,
  SFX, music, title, cover. A 3D fallback exists (`three_d/blocky.py` with `WORLD3D = "town"`, `episodes/kc_town_clothes3d.py`,
  own blocky avatars, mansion with a gold gate; ~20 s/frame; owner said they didn't look like game avatars, so the cast
  now uses `body="r6"` (flush blocks, small head, no separate hands) + `style="shaggy"` layered hair) — done (Dec 2026): 611 frames rendered, graded with an ffmpeg glow + contrast pass (raw frames in `frames3d/.../raw`), frames not committed. Owner said it "lags" (15 fps): fixed by ffmpeg minterpolate to 60 fps -> `frames3d/kc_town_clothes3d_60` (+ interpolated anchors.json, fps 60). Owner still said "не надо такой анимации, лагает" -> the 3D version is REJECTED; do not make 3D videos again (2D only, or the owner records in Roblox).
- **Broken window** (Jan 2027): `episodes/kc_window.py` — scene `yard` (suburban house with a big front window; track
  `winbroken` 0/1 smashes it), Leo confesses with all his money; twist: the grumpy neighbor coached state champions ->
  "Tryouts Saturday"; comeback: Jake "if I break a window I get on the team?" — "No. You get the BILL."
- **Grandma talent show** (Jan 2027): `episodes/kc_grandma_dance.py` — cold open on Grandma's headspin, "1 DAY EARLIER" Leo
  begs her not to go, Jake laughs, "Hit it." -> breakdance; twist: 1984 city breakdance champion (newspaper insert); comeback
  "Can you teach me?" — "Right after my nap." Engine: scene `stage` (talent show), kid emo `headspin`, prop `news:HEADLINE|YEAR`,
  music mode `dance`, `ROOM_SNOW = False` (living room window without snow).
- **Real people** (owner asked for MrBeast to visit Room 204, Jan 2027): never use real people's names or faces (YouTubers,
  celebrities) — same rule as copyrighted characters. We made OUR OWN challenge YouTuber "Chase Cash" (blond, green hoodie):
  `episodes/r204_last_one.py` — last one to leave the classroom wins $10,000; students leave one by one, the TEACHER wins
  ("I've been in this room for thirty years. This IS my home."). Prop `check:$AMOUNT|PAY TO: ...` (giant check); teen
  look `desk_only=True` = an empty desk after a student leaves; teen look `stain=True` (sauce stain on the tie, unused yet).
- **Long videos Jan 2027** (16:9, chapters, cover + 720p copy): KIDS-CLUB `episodes/long_seven_days.py` ("Seven Days, One
  Hundred Dollars": Emma's bike is stolen, Leo earns $100 in 7 days — one job per chapter, coin badge `("badge","leo","$32",{})`
  shows his money; the kind old man who bought his teddy owns the bike shop; comeback: dogs drag Jake). Engine: scene `bikeshop`,
  props `yardsale`, `bike_tag:$100`, `bike_bow`; dogs take `scale=` and `leash="who"` (leash to a walker's hand).
  Room 204 `episodes/long_r204_goodbye.py` ("Mr. Grant is leaving": Ryan overhears a phone call; Operation Goodbye — card, Dylan
  cake, memories, song, banner typo "MR. GANT"; twist: he was saying goodbye to his 30-year mustache; Monday he is clean-shaven).
  Props `cake:TEXT`, `bigcard:line|line`; `grant_s` = Grant without mustache. `THUMB_POS=top` (or `left`) in make_thumb.py
  moves the text on 16:9 covers so it doesn't cover faces.
- **Milestones:** 50 subscribers (Dec 2026) -> `episodes/kc_50_subs.py` (party cold open, "1 WEEK EARLIER" Leo almost quits,
  counter climbs to 50, "comment your story idea" CTA). Prop `banner:<TEXT>` draws any party banner; `ROOM_XMAS = False` removes
  the tree/stockings from `living_room`. Next milestone (100) needs a different story.
- **New Year (Dec 31, 2026, no snow):** KIDS-CLUB `episodes/kc_ny_timer.py` (midnight timer over heads = how many days your
  resolution lasts; Leo's "1 DAY" = he says sorry to Jake right away -> DONE). Engine: weather `"fireworks"` (bursts over
  `street_night`, no snow), SFX `fireworks`, `cricket`; badges `"T:3 DAYS"` (clock pill, red when "0 ..."), `"DONE"` (green tick);
  `BADGE_DY` lifts badges above party hats, `BADGE_DYS = {who: extra}` staggers neighbours. Room 204 `episodes/r204_resolutions.py`
  (resolution box opened after a year; the unsigned note is Mr. Grant's "Survive Room 204"; he laughs — "That was a cough").
  Room 204 #2 New Year: `episodes/r204_new_me.py` ("New year, new me": Ryan in a tie/glasses (`NEWRYAN` look) is perfect, refuses
  pizza; Mom texts Mr. Grant — perfect until 3 PM = new phone; "He's perfect... at pretending"; `sms:@RYAN'S MOM;...` insert).
- **Covers:** for every new video make a cover (`make_thumb.py`, 9:16 for Shorts, see README) and also append it as the
  last 0.1 s of the video (owner's trick, so it can be picked in the YouTube frame picker without anyone noticing).
- **Invent NEW ideas yourself** (owner, Dec 2026): the owner watches the past videos — don't repeat earlier plots,
  twists or formats; check `episodes/` before choosing a story.

- **POV / first-person mode** (`episodes/kc_pov_soldier_dad.py`): `LOOKCAM = True` (everyone looks at the viewer), the hero is
  `offscreen=True` (their lines become captions), narrator voice = the hero's voice in first person, and
  `("pov", None, mode, {})` steps draw the viewer's arms at the bottom: `hands`, `letter`, `phone` (video call with a
  cast member `dadcall`), `reach`, `hug`, or `None`. Arm colors: `POV_LOOK = dict(sleeve=..., skin=...)`.

## Project
See README.md for engines, episodes and render commands. Run `./setup.sh` first in a new session.
