# Walk, turn, slow motion reel: measured style

Reference: the owner's uploaded reel (12.1 s of picture, 720x1280, 30 fps). Never commit the reel or its music. Speeds are estimates from picture movement.

| Time | Picture | Speed |
|---|---|---|
| 0.0-1.0 | group seen from behind, starts walking away; typed text | normal, gentle start |
| 1.0-2.35 | everyone turns round to the camera | normal |
| 2.35-5.6 | first steps towards the camera | sudden slow motion, about 30% |
| 5.6-6.9 | walking | jumps back to normal |
| 6.9-9.0 | walking | slow motion again, about 35% |
| 9.0-10.7 | walking | a little faster, about 60% |
| 10.7-12.1 | closest to the camera | normal to the end |

- One continuous shot: no cuts, no transitions, no logo card.
- Camera: steady pull-back. The background shrinks by about 25% from start to end, faster in the first 2 s. The sky grows at the top.
- Text: heavy slanted distressed capitals, yellow (about #F0F03C), centre, about 42% down. "START" flashes at 0.10-0.17 s; "CHEYTHE" is typed letter by letter with a "_" cursor at 0.37-0.77 s, gone by about 1.0 s.
- Colour: strong greens, orange and yellow; bright, almost white sky; clear blacks.
- Music: taken from the reel, starts at 0.0, about 94 beats a minute. First drop near 0.8 s.
- The reference repeats frames in slow motion, so it steps slightly. Make new frames instead if the raw clip is under 100 fps.

## First reel made with it (31 December)
Raw: 6.8 s, 4K, 60 fps, horizontal. Used 0.00-6.16 s; after that the middle person breaks the pose.
Order: raw to SDR 1440x810 (`sdr.mkv`), `floor.py` (carpet tracking), `track.py` (wall tracking), `slowmo.py` (speeds and in-between frames, RIFE 4.6 model run with ncnn), `plate.py ... 7` (carpet without people, extended), `reel.py` (vertical picture, text, colour), then the reference sound.
The hand-marked spots in `plate.py` belong to this clip only.
