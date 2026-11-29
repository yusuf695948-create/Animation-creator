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
| "Can the ball escape?" satisfying video | `python3 ball/make_short.py <seed> <rings>` |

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
