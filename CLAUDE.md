# Channel notes for Claude

The owner runs a YouTube channel (currently named "KIDS-CLUB", audience: everyone, not only kids) with animated stories in English for a US audience. The owner writes in Russian — reply in Russian.

## Owner preferences (follow these)
- **No snow or winter** in new videos/Shorts unless the owner asks for it. Use other settings (park, school, beach, city, home, summer, autumn, etc.). The existing winter episodes stay as they are.
- Prefer **complete standalone stories** (problem → choice → resolution → moral → "Follow for a new story every day!"). Cliffhanger "Part 1 / to be continued" Shorts performed badly (4–7 views vs ~1,200 for complete stories).
- One main hero works well for long videos (Leo is the channel's recurring hero).
- Long videos: 16:9 (`LANDSCAPE = True`), with chapters and a "rules" structure if requested.
- Shorts: 9:16, 23–35 s, hook title at the top, captions with highlighted words.
- Upload advice to give: one video per day, audience "Not made for kids", English title with #shorts.
- Deliver files under ~60 MB (the owner's phone could not download a 210 MB file): for long videos also make a 720p copy (`crf 30`, `-tune animation`).

## Project
See README.md for engines, episodes and render commands. Run `./setup.sh` first in a new session.
