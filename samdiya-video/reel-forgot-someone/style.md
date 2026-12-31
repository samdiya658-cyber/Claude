# "Forgot my ..." couple reel: measured style

Reference: the owner's second uploaded reel (16.07 s, 720x1280, 30 fps, 482 frames). Never commit the reel or its music. Speeds are estimates from picture movement.

| Time | Picture | Speed |
|---|---|---|
| 0.0-1.4 | one person walks in from the left | normal |
| 1.4-3.7 | stops, checks pockets, remembers something | normal |
| 3.7-5.0 | turns and walks back out to the left | normal |
| 5.0-6.1 | empty frame, only the lights twinkle | normal |
| 6.1 | hard cut to black (frame 183), then fades up over 13 frames (0.43 s) | |
| 6.4-9.4 | same person comes back in, pulling someone by the hand | slow motion, about 45-50% |
| 9.4-11.6 | partner enters (red saree), the two face each other | slow motion |
| 11.6-13.0 | partner turns in front of the camera as the beat returns | slow motion |
| 13.0-16.07 | hug, held to the last frame, no fade out | slow motion |

- Two shots from the same fixed camera. No other cuts, zooms or effects.
- Text 1 (0-6.1 s): "Forgot my PATAKA" + firecracker emoji, about 19% down. Text 2 (from 6.1 s, fades up with the picture): "MY PATAKA" + red heart + heart-eyes emoji, about 21-22% down. Bold white serif (Chonburi / DM Serif type), black outline, soft shadow, centred, no movement.
- Colour: warm yellow light, rich reds and greens, deep blacks; second half a little darker and more saturated.
- Sound: taken from the reel, starts at 0.0. Level rises at 6.1 s, falls almost silent 10.6-11.5 s, returns at 11.6 s: the turn must land there.
- The reference holds each slow frame twice; make in-between frames instead (`../reel-walk-turn/slowmo.py`).

## First reel made with it (31 December)
Raw: IMG_8933 (forgets, leaves) then IMG_8932 (comes back with the partner), both vertical Full HD, 30 fps, about 7.6 s. Part 2 runs at exactly half speed, so every second frame is real and the others are created.
Order: raw to SDR `a.mkv` (8932) and `b.mkv` (8933), `track.py` on each, `times.py` (slow motion), `reel.py` (steady, colour, text, black flash), then the reference sound. Font: Chonburi; emoji: Noto Color Emoji.
