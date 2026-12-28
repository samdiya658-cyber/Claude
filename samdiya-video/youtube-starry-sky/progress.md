# Progress
- Build a section: `edit.py edits/partN.json RAW PHOTO WORK OUT.mp4` (`--reuse` keeps finished shots when only captions change).
- Part 1 (51 s): IMG_0432, 0433, 0434, 0438, 0442. Unboxing and parts.
- Part 2 (32 s): IMG_0445, 0447, 0451, 0452, 0453, 0455, 0457, 0458. Guide step 1 done; guide step 2 done for the left side panel only.
- Part 3 (22 s): IMG_0459, 0464, 0465, 0466, 0476, 0479, 0480. Guide steps 2 to 4 done for the first drawer layer. IMG_0474 repeats 0466 and is a spare.
- Part 4 (28 s): photos layer1 and layer2, IMG_0482, 0484, 0485, 0487, 0488, 0492. Guide step 5 up to the middle panel being shown.
- Part 5 (28 s): photo layer3, IMG_0493, 0495, 0496, 0500, 0501, 0502, 0503. Guide step 5 finished; steps 6 to 8 done once.
- Part 6: IMG_0504, 0505, 0507, 0509, 0510, 0511, 0512, 0513. Guide step 9: fifth layer done, sixth layer has side and back panels.
- Part 7: IMG_0514, 0515, 0517, 0520 to 0524. From here captions use the video's own step order: 10 top cover, 11 door stop, 12 hanging rod, 13 handles (the paper guide has another order). Guide says doors go in before the cover; check the door clips and fix the order if the cover comes off again.
- Part 8: IMG_0525, 0526, 0528, 0533 to 0536, 0538. Step 13 second handle, step 14 first drawer front.
- `light-music.mp3` is 8 minutes long. `edit.py ... --reuse --sound` changes only the sound of a finished video.
- Part 9: IMG_0539, 0541, 0543 to 0545, 0547, 0551, 0552. Step 14 finished, step 15 drawers in, step 16 doors in. The door order is right: the cover stays on and is pressed over the top pin.
- Part 10: IMG_0555, 0556, 0559, 0560 at the end; IMG_0564 and 0565 open the film. The film is complete.
- `edits/joined.json` joins every part so far with one music track and one logo ending. Add new shots there; photos sit in RAW/photos.
- All used clips are viewed and logged in `clip-log.csv`. Guide text is in `guide-steps.md`. The box confirms 2 doors, 3 drawers.
- Next: the user's changes, then the 4K file. Second hanging rod was never filmed.
- Final: one film, 4K, logo ending only once, finished wardrobe shown first. Keep captions off the part being fitted.

- Final recut: `edits/final.json` (rendered to `out/wardrobe-final-hd.mp4`). 14 weak or repeated shots out, 3 finished-wardrobe shots moved, slide at every new instruction (`slides.py`, `slide_frames`), plain cuts inside one action. `edits/joined.json` keeps the long version.
- Version 3 (`out/wardrobe-v3-hd.mp4`, same `edits/final.json`): opening and last shot held still, door print clearer, guide zoom, bigger part labels, 18 numbered steps, rings on the door holes, tint removed from white panels (`whites.py`), slides only at a new step. Still missing footage: fitting the hanging rod, wardrobe in use.
