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
| He found $100 in the snow | `episodes/wallet_story.py` |

To add a new part, copy an episode file in `episodes/`, change `OUT`, `PART`, `NEXT` and `SCRIPT`.
