# Shoe cabinet YouTube video (16:9)
Format: YouTube section of `.claude/skills/reel-footage-editor`, same style as `../youtube-starry-sky` version 3 (18-step style captions, slide only at a new step, clean whites off unless needed). No product name on screen. Owner chose horizontal on 30 December.
- Batch 1 logged: IMG_0892, 0893, 0894, 0900, 0902 and 4 photos.
- Batch 2 logged: IMG_0906 to 0911, 0916. 0907 to 0911 are a stop-motion set: keep order, quick cuts, match their colour and line up the panels.
- Vertical clips 0892, 0893, 0894, 0900: crop to 16:9 around the action; the first three are 4K so they stay sharp. 0900 is Full HD, prefer the parts photo for labels.
- Batch 3 logged: IMG_0917, 0922, 0924, 0925, 0930, 0932 and 2 photos.
- CONFLICT: the paper guide fits side panels and buckles before the back panels; the footage fits the back panels first. Owner asked on 30 December, no answer yet. The whole shoot uses the clip order, so captions follow the clips unless the owner says otherwise.
- Batch 4 logged: IMG_0933, 0934, 0939, 0941, 0943, 0944 and 1 photo.
- Batch 5 logged: IMG_0949, 0950, 0952, 0954, 0956 to 0959 and 4 photos. Owner wrote "This is the final clips".
- First cut made: 1:27, steps 1 to 7, `edits/first-cut.json`, run with `../youtube-starry-sky/edit.py` (new: `balance` keeps panel colour steady, vertical clips crop to 16:9). Output `../out/shoe-cabinet-first-cut.mp4`.
- NOT FILMED: top panels, upper two layers, magnets, handles, doors, baffles, finished cabinet, cabinet in use. The film stops with the first layer open. Asked the owner for these.
- Part counts on screen come from the paper guide, not counted in the footage.
## Guide: Shoe cabinet 2 x 9, 6 doors
1. Join 2 bottom panels (A) and 3 side panels (B) with connectors, pushed fully in, all facing the same way. No back or top panels yet.
2. Fit the buckles in the middle of the side panels, hooks facing in.
3. Hang the shelves on the buckles.
4. Fit the back panels (D) and connectors.
5. Fit the top panels. Leave the front top connectors off for now.
6. Put the doors (C) into the lower notch of the connectors.
7. Repeat for the next layers.
Parts: A 20, B 9, C 6, D 6, connectors 24, buckles 36, hammer 1, magnets 12, handles 6, baffles 2 + 2.

## Full video (after "Can't we make entire installation video", 30 December)
- `edits/full.json`, 2:14, 13 steps. Steps 1 to 7 filmed; steps 8 to 13 are a 3D drawing (`drawing/scene.js`, rendered by `drawing/render.mjs`, needs `three` and `esbuild` in a scratch folder), marked "3D drawing" on screen.
- Finished cabinet at the start and end: first photo of the store product "premium-heavy-duty-6-door-18-layer-plastic-shoe-storage-cabinet-dustproof-modular-shoe-organizer-grey".
- Sources: guide steps 4 to 7 for connectors, top panels, doors and layers; store photos for the handles and the wavy boards.
- Magnets have no step: neither the guide nor the clips show where they go. ASK THE OWNER.
- `../youtube-starry-sky/align.py` lines up the stop-motion set (run on s1 to s5 after the shots are rendered).
- Next render: change the label "4 baffles" to "4 wavy boards" so it matches step 13, and add the magnet step once the owner answers.
