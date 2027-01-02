# Animation-creator

Generators for YouTube Shorts (1080x1920, 60 fps) with English voices.

## Setup (once per session)
```
./setup.sh
```

## Make videos
Run from the repo root:

| Style | Command |
|---|---|
| Cute cartoon stories (snowman, Emma, Leo) | `python3 cartoon/cartoon.py episodes/snowman_part1.py` |
| Stick-figure stories (dog, robot teacher) | `python3 stickman/story.py episodes/dog_part2.py` |
| "Can the ball escape?" satisfying video | `python3 ball/make_short.py <seed> <rings>` (run inside `ball/`) |
| Ball that plays music on every hit | `python3 ball/make_short.py <seed> <rings> --song` (original song in `ball/song.py`) |

## Series
| Series | Style | Parts done |
|---|---|---|
| My dog can talk... but only to me | stickman | 1, 2 |
| I think my teacher is a robot | stickman | 1 |
| My snowman came alive... and he needs my help | cartoon | 1, 2 |

## Standalone stories (recommended format)
Complete story in one Short: problem -> temptation -> right choice -> moral -> "Follow for a new story" CTA.
Set `PART = ""`, `END_TITLE = "THE END"`, `NEXT = "FOLLOW FOR A NEW STORY"`.

| Story | File |
|---|---|
| He found $100 in the snow (honesty) | `episodes/wallet_story.py` |
| Nobody came to his birthday (friendship) | `episodes/story_birthday.py` |
| He spent every Christmas alone (kindness to elders) | `episodes/story_grandpa.py` |
| He laughed at her old jacket (empathy) | `episodes/story_jacket.py` |
| He broke his neighbor's window (truth) | `episodes/story_window.py` |
| She had only one cookie left (sharing) | `episodes/story_cookie.py` |
| He couldn't build a snowman alone (teamwork) | `episodes/story_teamwork.py` |

| My snowman came alive... (full version, ice rink ending) | `episodes/full_snowman.py` |
| My dog said: don't trust mom (full version, stickman) | `episodes/full_dog.py` (run with `stickman/story.py`) |
| I think my teacher is a robot (full version, stickman) | `episodes/full_robot.py` (run with `stickman/story.py`) |

Shared characters (Leo, Emma, Mia, grandpa Joe, little Max) live in `episodes/common_cast.py`.
Scenes: `day`, `night`, `living_room`, `day_broken`, `ice_rink` (cartoon); `kitchen`, `kitchen_night`, `kitchen_party`, `classroom` (stickman). Props: wallet, cake, gift, cookie, half_cookie, cookie_box, snowball.

To add a new part, copy an episode file in `episodes/`, change `OUT`, `PART`, `NEXT` and `SCRIPT`.

## Long videos (16:9, YouTube main feed)
| Video | Episode | Length |
|---|---|---|
| The Snow Globe Rules (Leo, 7 rules) | `episodes/long_snow_globe_rules.py` | ~18 min |
| KIDS-CLUB: Leo and Grandpa's Treasure Map (8 chapters, 5 clues) | `episodes/long_treasure_map.py` | ~6:50 |
| Room 204: Operation: Get The Phone (Plans A–D, 8 chapters) | `episodes/long_r204_phone.py` | ~5:40 |
| KIDS-CLUB: Seven Days, One Hundred Dollars (10 chapters) | `episodes/long_seven_days.py` | ~5:50 |
| Room 204: Mr. Grant Is Leaving (9 chapters) | `episodes/long_r204_goodbye.py` | ~4:50 |

```
./render_long.sh episodes/long_snow_globe_rules.py 4      # parallel render -> snow_globe_rules.mp4
python3 cartoon/cartoon.py episodes/thumb_snow_globe.py --png 1.0
python3 make_thumb.py thumb_snow_globe.1.0.png thumbnail.jpg "7 RULES" "DON'T BREAK THEM!" "MAGIC SNOW GLOBE"
```
Episode options: `LANDSCAPE = True`, `FPS = 30`, `GAP_SAY`, `GAP_NARR`, `VOICES = {...}`.
Script steps for long videos: `("chapter", None, "Title", {})` (writes `<OUT>.chapters.txt` with YouTube timestamps),
`("rule", "rules", "text", {"n": 1})` (rule card), `("weather", ..., {"mode": "normal|blizzard|up|none"})`,
`("music", ..., {"mode": "normal|spooky"})`, `("bgswap", ..., {"bg": ...})`.
Scenes added: `shop`, `bedroom`, `globe_view`, `globe_view_leo`, `living_room_broken`.
Flags: `--audio` (voices + audio only), `--seg k n` (render part k of n), `--png t1,t2` (still frames).

Added for the Dec 2026 long videos (all also work in Shorts):
- `("insert", None, item, {"dur", "scale", "dy"})` — insert shot: dims the scene and shows a prop big on top of the
  bubbles (subtitles stay on top). Use with `note:Line 1|Line 2|...` (any paper note), `treasure_map`, `old_photo`, `phone_dog`.
- `("year", None, "8:01 AM", {})` time badge — in LANDSCAPE it fades after `YEAR_HOLD` seconds (default 4).
- Music mode `warm` (plucked, no sleigh bells — use it instead of `normal` for summer/non-winter stories).
- `ROOM_XMAS = False` — living room without the Christmas tree/stockings/gifts (plant + lamp instead).
- Landscape fixes: subtitles (`SUBS`), banners and the time badge sit inside the 16:9 frame; rain puddles visible.
- Object props can be rotated: `look=dict(rot=0.7)` (Sam's ruler grabber). New SFX `schoolbell`.
- New props: KIDS-CLUB `treasure_map`, `tin`, `key`, `shovel`, `fountain`, `turtle_rock`, `owl_tree`, `treasure_box(_open)`,
  `old_photo`, `old_desk`, `dirt(_big)`; Room 204 `teacher_desk`, `phone_dog`/`phone_dark`, `grabber`/`grabber_mug`.
- Room 204 in 16:9: set `TITLE_BAND = False` and use the smaller camera presets from `episodes/long_r204_phone.py`
  (teens are tall — e.g. `GRANT = (1.4, 1010, 830)`); standing kids = `UP("tyler")` + empty desk `EMPTY("tyler")`.
```
./render_long.sh episodes/long_treasure_map.py 4          # -> treasure_map.mp4 (+ treasure_map.mp4.chapters.txt)
./render_long.sh episodes/long_r204_phone.py 4            # -> r204_phone_long.mp4
python3 cartoon/cartoon.py episodes/thumb_treasure.py --png 1.0
python3 make_thumb.py thumb_treasure.1.0.png thumbnail_treasure_map.jpg "60 YEARS" "WHAT'S INSIDE?" "REAL TREASURE MAP"
python3 cartoon/cartoon.py episodes/thumb_r204_phone.py --png 1.0
python3 make_thumb.py thumb_r204_phone.1.0.png thumbnail_r204_phone.jpg "4 PLANS" "TO GET HIS PHONE" "ROOM 204"
ffmpeg -i treasure_map.mp4 -vf scale=1280:720 -c:v libx264 -crf 30 -tune animation -c:a aac -b:a 128k treasure_map_720p.mp4
```

## Survival format (Shorts)
`episodes/survive_island.py` — timer HUD ("SURVIVE 23:59:59"), location/clock label, big centered captions,
A/B choice card, both outcomes shown with OPTION A ✗ / OPTION B ✓ stamps. Set `HUD = True` in the episode.
Steps: `("timer", None, None, {"left": secs, "rate": r, "jump": True, "done": False})`, `("clock", None, "THE ISLAND · 9:00 AM", {"sub": "Day 1"})`,
`("choice", None, None, {"a": "...", "b": "...", "hold": 2.2})`, `("stamp", None, "OPTION A", {"ok": False})`, music mode `tense`.
Scene: `island` (no snow). Summer hero: `leo_summer()` in `episodes/common_cast.py`. Prop: `coconut`.

## 3D mode (Blender)
Needs `pip install bpy` (Blender as a Python module, ~430 MB). CPU-only Cycles render: ~7 s per frame with 3 processes.
```
python3 cartoon/cartoon.py episodes/survive_island_3d.py --export frames3d/survive_island.json
python3 three_d/render_seq.py frames3d/survive_island.json frames3d/survive_island 15 540 10 [start end]
python3 cartoon/cartoon.py episodes/survive_island_3d.py      # composites HUD/captions over the 3D frames
```
3D frames are rendered at 15 fps (each shown twice) and 540x960, then upscaled. A 38 s Short takes ~1 hour.

## School comedy (2D)
`episodes/school_homework.py` — classroom (`classroom`, `classroom_open`), kids sitting at desks in two rows
(`look`: `desk=True`, `lift=260`, `scale=0.85` for the back row), teacher (`mustache`, `tie`, `glasses`),
cartoon dog (`kind="dog"`, carries props in its mouth), instant camera cuts (`"cut": True` on a zoom),
emotions `nervous` (sweat drop), `facepalm`, `hands_hips`; props `paper`, `paper_soggy`; sounds `creak`, `laugh`.

## Neon "last one ... wins"
`python3 neon/last_one.py neon/hang_config.py` — copy the config to make variants (other challenge, traits, winner).

## Blocky 3D stories
`episodes/blocky_shoes.py` + `three_d/blocky.py` (see the header of blocky.py for the 3 render steps; ~45 min per Short).

## Flat school style (thin outlines, huge round eyes) — kind="teen"
`episodes/flat_note.py`. Characters: `kind="teen"` with look keys `skin, shirt, sleeve, hair, hair_style`
(`messy|buzz|part|long|curly|bald`), `hood, collar, vest, tie, glasses, eye_r, mustache, pants, shoes`,
`desk=True` (seated behind a desk) or `desk=False` (standing), `lift/scale` for the back row, optional `z` for draw order.
Emotions: normal, happy, joy, laugh, smug, nervous (sweat + gritted teeth), shock, sad, annoyed, facepalm, whisper,
blush/shy, point, hold, hold_smug, read, oops, pass, write, write_nervous, raise, cross, hands_hips, cheer, stare.
Add `_r` / `_l` to an emotion to turn the character right/left. Scene `class_flat`. Prop `note`.
Episode options: `SUBS = True` (subtitles instead of speech bubbles), `MUSIC0 = "comedy"`, `TITLE_BAND = True`.

## "Famous people in 60 seconds" (KIDS-CLUB)
`episodes/bio_edison.py` — storybook timeline. Scenes `paper` (parchment with a big faded year) and `lab` / `lab_dark`.
Steps: `("year", None, "1847", {})` (year badge + background year), `("stat", None, None, {"value": 1093, "label": "PATENTS"})`
(count-up number). Props: `book`, `newspaper`, `phonograph`, `bulb_off`, `bulb_on`, `bulb_pop`. Objects accept `look={"y": ...}`.
Keep every fact well documented; list the facts at the top of the episode file.

## Weird facts — drawn with our old cartoon kids (kind="kid"); the kind="toon" renderer below is kept but NOT used
`episodes/facts_neptune.py`, `episodes/facts_dancing.py`. Characters `kind="toon"`: round head, big eyes, nose circle, blush,
bell-shaped body. Look keys: `skin, body, sleeve, pants, shoes, dress, apron, dots, tie, chain, hair (short|long|strands),
hair_color, hat (top|bowler|cap|bonnet), hat_color, band, scale, no_shadow`. Emotions: normal, happy, joy, shock, worried,
sad, confused, think, worried_think, point, shrug, dance, dance_shock, dance_worried.
Scenes: `space` (big planet, `PLANET_COLOR`, `PLANET_AT`), `orbit` (Sun/Earth/Neptune + years counter), `town_old` (1500s square).
Step `("track", None, None, {"name": "nep", "to": 1.0, "dur": 9})` animates values used by scenes (`spin`, `earth`, `nep`, `years`, `stage`).
Use our own characters — not the reference channel's (e.g. no bald guy in a yellow dotted shirt). List the facts at the top of each episode.

## Slot machine "Who's after you / who's your bodyguard" (KIDS-CLUB)
`episodes/kc_slots_vampire.py`. Scene `slots`; episode defines `SLOT_ROWS` (name, label, color, y, cards, names).
Card characters are normal kids with `card=True, x=0` (drawn only inside the reels). Steps:
`("spin", None, None, {"row": "top", "to": idx, "dur": 3.3, "start": 2.0})`, `("spinwait", None, None, {"row": "top"})`.
Ticks and a landing hit are added automatically. Monster looks for kids: `cape`, `fangs`, `wolf`, `mummy`, `snakes`,
`stitches`, `ninja` (+`band`), `no_blush`. Archetype looks (round 2, `episodes/kc_slots_clown.py`): `clown` (+`ruff`),
`hollow_eyes` (white-mask man), `ghost_hair`, `doll`, `domino` + `back_cape` + `emblem` (night hero), `cyborg`.
Props: `banana_peel`, `water_balloon`, `water_splash`, `garlic_bread`.
Round 3 (`episodes/kc_slots_thor.py`): legendary bodyguards — public-domain figures (Thor from Norse myth with a red beard,
Hercules, Robin Hood, Blackbeard) + our own superheroes (Captain Mighty, Lightning Girl). Looks: `hair_style="long"`,
`helmet_wings`, `laurel`, `feather_cap`, `tricorn`, `emblem_kind` (`star|bolt|letter`, `emblem_text`, `emblem_bg`).
Props: `hammer`, `club`, `bow`, `candy`. Step `("flash", None, None, {})` = lightning flash + thunder.
Use folklore monsters, generic archetypes and our own characters only — never film/TV characters.

## Fight mode (fighting-game style) — `episodes/kc_fight_thor.py`
Episode `FIGHT = dict(left=, right=, names=(..), colors=(..))`. Steps: `("fighthud", None, None, {"on": True})`
(health bars at the top, title hidden), `("hp", None, None, {"who": "thor", "to": 0.5})`,
`("impact", None, None, {"who": "mask", "text": "CRASH!", "big": True})` (POW burst, screen shake, punch sound),
`("banner", None, "FIGHT!", {"dur": 0.8, "color": (1, .3, .2)})`, `("flash", None, None, {})` (lightning).
Kid fight poses: `punch`, `swing` (weapon down), `hit` (recoil), `guard`, `roar` (arms up, angry), `ko` (lying, X eyes);
faces `angry`, `hurt`. Music mode `battle`. Keep it cartoon action — no blood or gore.

## 60-second rescue story — `episodes/kc_rescue_thor.py`
Both reels spin together (top stops first). Scene `street_night` (houses with lit windows, street lamps with light cones,
wet sidewalk, puddles) + `("weather", None, None, {"mode": "rain"})` + `("vignette", None, None, {})`.
Steps/poses: `land` (hero drops from the sky) + `("dust", None, None, {"who": "thor"})`, `scared` (boy), thrown hammer =
object with `look={"spin": True, "y": ...}` moved with `enter`. Sounds: `snap`. Music `silence` for the quiet ending.
Rain makes files big: re-encode with `-crf 26 -tune animation`.

## POV / first person — `episodes/kc_pov_soldier_dad.py`, `kc_pov_birthday.py`, `kc_pov_puppy.py`
`LOOKCAM = True` (characters look at the viewer); the hero is in `CAST` with `offscreen=True` (their lines become captions);
narrator voice = hero's voice. `("pov", None, mode, {})` draws the viewer's arms (`POV_LOOK = dict(sleeve=, skin=)`):
`hands`, `letter` (Dear Santa), `phone` (video call showing cast member `dadcall`), `reach`, `hug`, `poster` (lost-dog poster),
`puppy` (holding the dog named by `POV_PET`), or `None`. Step `("dark", None, None, {"on": True})` = lights off in the room.

## KIDS-CLUB week pack (Dec 2026)
`kc_pov_birthday`, `kc_janitor`, `kc_rescue_robin` (Werewolf vs Robin Hood, flying `arrow` object), `kc_pov_puppy`,
`facts_venus` (`ORBIT = dict(name=, r=, earth_r=, color=, unit=)` for the `orbit` scene, track `days` = counter box in `space`),
`kc_icecream_20years`, `kc_gift_swap`. Looks: `party_hat`. Props: `balloons`, `bday_banner` (object with `look={"y": 700}`),
`arrow`, `mop`, `bucket`, `giant_card`, `closed_sign`, `icecart_new`, `icecart_old`, `console`, `game_box`, `strings`,
`guitar`, `guitar_broken`, `guitar_stand`, `socks`, `big_gift`, `big_gift_open`, `santa_letter`. Kid look `camo`.

## KIDS-CLUB week 2 (Dec 21–27, 2026)
`kc_rescue_mummy` (Mummy vs Hercules — the VILLAIN WINS, no `fighthud`; the Hercules statue comes alive with a `flash`,
the boy escapes), `kc_grumpy_neighbor`, `kc_library_book`, `kc_music_box`, `kc_dad_bike`, `kc_pov_dog`, `kc_regift_sweater`.
- Scenes: `street_day` (daytime street, wreaths), `museum` / `museum_open` (moonlit hall, standing sarcophagus; swap with
  `("bgswap", None, None, {"bg": "museum_open"})` — note `BG` is a variable in episodes, so don't call the `BG()` helper there),
  `library` (shelves, QUIET PLEASE), `living_room_night` (same room, night window, no snow).
- Partial darkness: `("dark", None, None, {"on": True, "a": 0.4})` (default alpha 0.8).
- Dog POV: `POV_LOOK = dict(sleeve=fur, skin=fur, paw=True, spot=(...))` draws paws instead of hands.
- Sounds: `musicbox` / `musicbox_short` ("Twinkle, Twinkle, Little Star", public domain), `munch`.
- Props: `sack`, `gift_pile`, `bike_box`, `bike_parts`, `bike_wrong`, `bike_done` (`draw_bike(mode, tt)`), `wrench`, `manual`,
  `music_box`, `music_box_closed`, `sweater_up`, `sweater_fold`, `old_book`, `due_card`, `library_desk` (object, `front=True`).

## Room 204 week pack (Dec 2026)
`r204_uncle` (Grant is Tyler's uncle — callback to `r204_slang`), `r204_first_name` (Grant Grant), `r204_election`,
`r204_london` (new student Oliver, British words; Grant is British too), `r204_asleep` (honesty test), `r204_secret_santa`,
`r204_sweater`. Teen emotions `sleep` (closed eyes + floating Z's), `hold_happy`; teen look `sweater=(zigzag_color, tree_color)`.
Props: `mug` (World's Okayest Teacher), `test_f` (F signed "Mom"), `slip` (Secret Santa name), `results` (vote tally).

## SCP fight Short — `episodes/kc_scp_682_096.py` (KIDS-CLUB, Dec 2026)
SCP-682 vs SCP-096, real fight (ROUND 1 / FIGHT! / K.O. banners, no health bars), 682 adapts and wins.
Realistic 2D look (owner rejected the cartoon version) — `cartoon/creatures_real.py`, exec'd by `cartoon.py`:
- `kind="lanky"` — tall emaciated pale humanoid (SCP-096 style): two-bone IK skeleton, shaded tapered limbs, ribs,
  long fingers, unhinged jaw. Emotions: `normal`, `cover`, `roar`, `angry`, `punch` (claw swipe, contact at 0.19 s),
  `swing` (overhead slam, 0.23 s), `kick` (leap, lands at 0.5 s — pair with a MOVE), `hit`, `ko` (slumps on the floor), `rise`.
  Moving with `enter` plays a sprint cycle.
- `kind="reptile"` — heavy reptile (SCP-682 style): 4-leg IK walk, S-wave tail, scales, scars, glowing eyes, hinged jaw;
  `look=dict(scale=, armor=True)` adds metallic scutes. Emotions: `normal`, `mean`, `roar`, `punch` (bite, 0.26 s),
  `swing` (claw, 0.24 s), `hit`, `ko`, `rise`.
- Poses blend smoothly between emotions (0.16–0.2 s); attack trails; soft floor shadows.
- Scene `site` / `site_breach`: concrete bunker, blast doors (torn open in breach), rotating red beacons, flickering lights, smoke.
- Episode flags: `GRADE = True` (vignette, film grain, red alarm pulse), `IMPACT_STYLE = "real"` (shockwave + sparks;
  metal sparks + `clang` on armour), `SUBS = True` (word-by-word subtitles instead of bubbles), `YEAR_HOLD` (hide time badge).
- New SFX: `scream`, `roar`, `clang`.
- The older cartoon helpers (`kind="beast"`, kid `cover`/`blank_eyes`/`scream`/`arm_len`, scene `facility`) stay available.
- Licensing: SCP Wiki text is CC BY-SA 3.0. Draw our own versions from the text, credit the authors in the description
  (SCP-682 by Dr Gears, SCP-096 by Dr Dan, links to scp-wiki.wikidot.com) and state the video is CC BY-SA 3.0.
  Never use SCP-173 (its well-known image is not CC licensed).

## SCP slot rescue — `episodes/kc_scp_rescue_001.py` (KIDS-CLUB, Dec 2026)
Both reels spin together: HUNTING YOU (SCP-106 / 682 / 096) and SAVES YOU (SCP-001 Gate Guardian / 3812 / 2845 / 2317).
The night guard ("YOU") is dragged into SCP-106's puddle, the Gate Guardian lands from above and saves him; a fight
with no banners and no HUD (lunge, parry, slashes, 106 goes for the guard again, fire-pillar finisher); narrator am_michael.
- `kind="lanky"` + `look=dict(style="old")` — SCP-106 style: rotting dark skin, dripping black mucus, corrosive puddle;
  emotions `emerge` (rises out of the floor in 1.4 s) and `sink` (melts down in 1.3 s). `fx="goo"` = black splash on hits.
- `kind="guardian"` — winged humanoid of light (4 wings, hood, radiant face, flaming sword). Emotions: `normal`, `guard`,
  `roar` (sword up), `punch` (slash, 0.20 s), `swing` (overhead chop, 0.24 s), `hit`, `kneel`, `rise`, `descend`, `ascend`.
- `kind="icon"` + `look=dict(icon="3812" | "2845" | "2317")` — static SCP portraits for slot cards.
- Slot cards can show any realistic kind: `card=True, card_fit=(scale, focus_x, focus_y)` (world coords of the card centre).
- Steps: `("face", who, None, {"f": ±1})` turns a realistic creature; `("torch", None, None, {"x", "y", "r", "dur"})`
  moves a POV flashlight (darkness everywhere else), `{"off": True}` switches it off. `HIT(who, text="fire"|"goo")` picks the hit FX.
- Scene `snowsite` / `snowsite_breach`: realistic snowy night outside the facility — sky with moon and clouds, two fog
  layers of pines, concrete bunker with a sodium lamp, perimeter fence with barbed wire, floodlight tower (red beacon in breach),
  drifts and footprints, far snowfall behind the cast and near/blurred flakes over it (`snow_overlay`).
- `kind="human"` — realistic person (night-guard uniform, cap, gloves, boots, flashlight with a beam, breath fog).
  Emotions: `normal` (walks with the flashlight), `scared`, `fall`, `down`, `scoot`, `cower`, `sink` (dragged into a black
  puddle), `freed`, `rise`, `relieved`. `look=dict(scale, skin, drop_x)` (drop_x = where the dropped flashlight lies).
- More fight moves: lanky `puddle` (only the puddle spreads), `grab`, `lunge`, `melt` (burns and sinks);
  guardian `parry` (contact 0.1 s), `dash`, `slam` (contact 0.42 s). Hit FX `HIT(who, "spark")` (parry, clang) and
  `HIT(who, "pillar")` (column of fire, 1.1 s). `("enter", who, …, {"dash": True})` moves without a walk cycle
  (lunges / knockbacks). `("tag", who, "YOU", {"dur": 3})` puts a bouncing "YOU ▼" marker over a character.
- Voice blends: `("am_michael:0.6+am_fenrir:0.4", 1.0)` mixes Kokoro voice styles.
- Cover (9:16): `python3 cartoon/cartoon.py episodes/thumb_scp_rescue_001.py --png 1.0` then
  `python3 make_thumb.py thumb_scp_rescue_001.1.0.png thumbnail_scp_rescue_001.jpg "WHO SAVES YOU?" "SCP-001 vs SCP-106"`
  (make_thumb.py makes a 1080x1920 Shorts cover with the text at the top when the frame is portrait).
- Owner's trick: the cover is also appended as the LAST 0.1 s (6 frames) of the Short, so it can be picked in the
  YouTube frame picker (drag to the very end) without viewers noticing:
  `ffmpeg -i v.mp4 -loop 1 -framerate 60 -t 0.1 -i cover.jpg -filter_complex "[1:v]scale=1080:1920,setsar=1,format=yuv420p,fps=60[c];[0:v]setsar=1[m];[m][c]concat=n=2:v=1:a=0[v];[0:a]apad=whole_dur=<dur+0.1>[a]" -map "[v]" -map "[a]" -c:v libx264 -crf 25 -c:a aac out.mp4`
- Credits (CC BY-SA 3.0): SCP-106 & SCP-682 — Dr Gears; SCP-096 — Dr Dan; SCP-001 "The Gate Guardian" & SCP-2317 — Dr Clef;
  SCP-3812 — djkaktus; SCP-2845 — Djoric.

## "In this town..." — `episodes/kc_town_palm.py` (KIDS-CLUB, Dec 2026)
"In this town, on your tenth birthday, your palm shows your future job." Leo's palm is blank, Jake laughs; little Max
crashes his bike and the "labeled" kids say it's not their job; Leo fixes it; his palm flickers through every job and
lights up ANYTHING!; twist: the mayor's palm was blank too; comeback "Can I trade?" — "Nope!". ~40 s.
- Palm close-ups: `("insert", None, "palm:WORD", {"dur", "scale", "dy"})`. `palm` = light skin, `palmL` = Leo, `palmO` =
  old man; `"palmL:"` = blank (faint shimmer), `"palmL:A|B|C"` flickers through words, a word ending in `!` gets golden rays.
  Also works as an object prop (`kind="object"`, `PROP(who, "palmL:")`) — used on the cover.
- `INSERT_CAPS = True` redraws narration / lines as captions on top of an insert (otherwise the insert dims them).
- Cover: `python3 cartoon/cartoon.py episodes/thumb_town_palm.py --png 1.0` then
  `python3 make_thumb.py thumb_town_palm.1.0.png thumbnail_town_palm.jpg "IN THIS TOWN..." "HIS PALM WAS BLANK"`.

## SCP-096 vs SCP-106 — `episodes/kc_scp_096_106.py` (KIDS-CLUB, Dec 2026)
A guard finds a photo of 096's face, 096 breaks out, he runs TOWARD the 106 breach so they meet; 106 drags 096 into the floor.
- Scene `sectorc` / `sectorc_breach` (`draw_site(tt, breach, doors=..., sign=...)`): cells C-07 and 106; the breached 106 door is
  covered in dripping black rot (`_blast_door` state `"goo"`).
- `photo096` insert (Polaroid of our 096 drawing); human prop `PROP(guard, "photo")` holds the photo, `"none"` hides the flashlight.
- SCP-106 has its own body: `kind="oldman"` (`cartoon/creatures_real.py`, `o_rig` / `oldman`) — human height, hunched with a hump,
  rotting skin, rags, clawed hands, big bald head with a grin and pinpoint eyes. Same emos as `lanky` (emerge, sink, puddle,
  mean, roar, punch, swing, hit, lunge, grab…; attack poses are the lanky ones scaled by `O_K`). Use it instead of `lanky` + `style="old"`.
- Lanky emo `dragged` (pulled into a 106 puddle, thrashing). `YEAR_HOLD = 3.0` hides the "10 MINUTES EARLIER" badge after 3 s.
- Credits (CC BY-SA 3.0): SCP-096 — Dr Dan; SCP-106, SCP-682 — Dr Gears. Cover: `episodes/thumb_scp_096_106.py`.

## Room 204: spider — `episodes/r204_spider.py` (Dec 2026)
Tyler "fears nothing", screams at Sam's rubber spider, then calmly catches a REAL one with Mr. Grant's mug ("Fake ones have no respect").
- Props `spider` (rubber) and `spider_thread` (real, hangs on a thread; lower it with `("track", None, None, {"name": "spider", "to": 0.0, "dur": 1.4})`).
  Put them on `kind="object"` cast members with `front=True` so desks don't hide them.
- Teen emo `scream` (hands up, gritted teeth, bouncing). Cover: `episodes/thumb_r204_spider.py`.

## Room 204 series: "Texts from 2036" — `episodes/r204_future_1.py` (Part 1 of 5, Dec 2026)
Ryan gets texts from "RYAN (2036)": he catches Mr. Grant's mug at 10:15, then learns Room 204 will be gone in 5 days.
The 5-part plan is in the file header. End card: `END_TITLE = "PART 2 AT 1,000 VIEWS"`.
- Phone text insert: `("insert", None, "sms:line 1|line 2", {...})`, sender name from `SMS_FROM`; typing dots first,
  ALL-CAPS lines are red. `INS_T0[0]` = start time of the insert being drawn (for prop animations).
- Digital clock insert: `"clockd:10:15"`. Objects can spin while moving: `look=dict(spin=True)` (the flying mug).
- Cover: `episodes/thumb_r204_future_1.py` → `make_thumb.py ... "A TEXT FROM 2036?!" "PART 1"`.

## El Silbón vs Chupacabra — `episodes/kc_silbon_chupa.py` (KIDS-CLUB, Dec 2026)
Folklore fight in the realistic 2D look (no banners): the Chupacabra hears a whistle "far away" — so El Silbón is right
behind it; it can't hurt a ghost; Silbón grows and puts it in his sack (it peeks out, gets tapped back in).
- Scene `llanos`: night plains, big moon, moriche palms, ranch house with a lit window, fence, fog, grass, fireflies.
- `kind="silbon"` (lanky rig, `s_pose`): straw hat, glowing eyes, rags, bony hands, sack of bones. Tracks: `grow` (size),
  `ghost` (fade in/out), `sack` (wiggle), `sackhead` (captured head peeks out).
- `kind="chupa"` (oldman rig): spines, tail, scales, big red eyes, fangs, three claws.
- SFX: `silbon` (near), `silbon_far` (soft with echoes), `bones`, `hiss`. Cover: `episodes/thumb_silbon_chupa.py`.

## Monkey King vs Thor — `episodes/kc_wukong_thor.py` (KIDS-CLUB, Dec 2026)
A subscriber asked for Goku; we used the public-domain legend he came from (Sun Wukong) vs Thor of the Norse myths.
Cold open (giant staff, Thor down) → Thor lands in a lightning bolt → Wukong flies in on a golden cloud → fight → the
hammer comes back and hits Wukong → three hair clones, Thor's lightning hits a copy → "Grow!" giant staff → needle in the ear.
- Scene `peak`: storm sky (track `skyflash`), karst peaks above a sea of clouds, rocky summit, broken pillars, blowing dust.
- `kind="wukong"` / `kind="thor"` (`warrior()`): own rig `w_rig` with fight emotions (guard, punch, swing, kick, hit, fall,
  down, rise, roar, throw, dash, block, parry, blow, slam, slammed, ear, pop, poof).
  Tracks: `staff` (length x, 0.06 = needle), `lift_<who>`, `cloud_<who>`, `hammer_out` + `hfx`/`hfy` (thrown hammer),
  `bolt` + `bolt_x`/`bolt_y` (lightning). Cover: `episodes/thumb_wukong_thor.py`.

## Unused extras (Dec 2026)
- Scene `falls` (waterfall mountain, peach trees), `kind="erlang"` (warrior rig, third eye track `eye3`, glaive),
  `kind="hound"` (dog: normal/run/bark/bite), wukong emotions `temple`/`pop`. The video they were made for was cancelled.

## La Llorona vs El Cucuy — `episodes/kc_llorona_cucuy.py` (KIDS-CLUB, Dec 2026)
Folklore fight, realistic 2D, no banners: El Cucuy crawls out from under a bridge, hears crying, his claws pass through the
ghost, he melts into shadow and strikes from behind, she turns (hollow eyes), wails (shockwave) and drags him into the river.
- Scene `river`: moon, adobe houses with lit windows, bell tower, willows, stone bridge, river with moon reflection, reeds, mist.
- `kind="llorona"`: emotions normal (weeping), float, scream, reveal, reach, drag, hit, dash; tracks `ghost_<who>`, `lift_<who>`.
- `kind="cucuy"` (oldman rig): shaggy fur, red eyes, fanged grin; tracks `shade_<who>` (alpha), `sink_<who>` (into the water).
- SFX `wail`, `splash`. Cover: `episodes/thumb_llorona_cucuy.py`.

## Room 204: wrong group chat — `episodes/r204_group_chat.py` (channel 2, Dec 2026)
Tyler texts a joke about Mr. Grant's tie to the class chat (which Grant made); Grant replies "It IS a pizza tie"; pop quiz —
Ryan counted the slices during the lesson ("see me after class"). The `sms:` insert now takes another sender:
`"sms:@MR. GRANT;line|line"`. Cover: `episodes/thumb_r204_group_chat.py`.

## In this town #2 — `episodes/kc_town_friends.py` (KIDS-CLUB, Dec 2026)
A number over your head shows how many friends you have. Leo (0) gives Max his ice cream (1); Jake (312) drops his phone in
the fountain, nobody helps, Leo gets it — Jake's number drops to 1 ("it counts who shows up"). New step
`("badge", who, "312", {})` draws a heart counter over a head (latest value wins; `None` hides it). Cover: `thumb_town_friends.py`.

## Room 204: AI essay — `episodes/r204_ai_essay.py` (channel 2, Dec 2026)
Ryan's AI essay ("I flew to MARS") is read out loud; Mia's says the same; Grant had the same AI grade them (A+) — then F:
"I don't trust it either." Cover: `episodes/thumb_r204_ai_essay.py`.

## In this town #3 — `episodes/kc_town_skins.py` (KIDS-CLUB, block-game style, Dec 2026)
Our own blocky 2D avatars: `kind="block"` (`block()` in `cartoon/creatures_real.py`; look `outfits={name: dict(skin, shirt,
sleeves, pants, shoes, hair, hair_style short/spiky/bob, armor, wings, shades, chain, logo)}`, `outfit=` start). Emotions:
normal, happy, smug, point, laugh, shock, sad, annoyed, wave, joy, dance, type (holo keyboard). `("outfit", who, name, {})`
swaps the outfit with a glitch flicker. Scene `blocktown` (block clouds, floating obstacle course, block buildings, VIP club,
stud baseplate, spawn pad, velvet rope). Badges: "$..." shows a coin, "OWNER" a gold crown pill. SFX `glitch`, `click`.

