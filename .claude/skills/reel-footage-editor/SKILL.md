---
name: reel-footage-editor
description: Edit raw footage into a finished vertical Reel or a 16:9 YouTube assembly video with one fixed format. Use whenever the user gives a folder, zip or batch of raw clips to edit, asks to analyze, log, name, sort or order clips, or wants an unboxing, assembly or product Reel cut from real footage. Every clip is viewed and logged before any editing starts.
---

# Reel footage editor

Real footage only. Never invent shots, and never use a reference creator's clips in the film. Originals are never renamed, moved or changed.

## The format, in order

1. **Collect.** Put all batches of one product in one folder. Unzip into a new empty folder. Use a work folder outside the footage, and never commit footage to git.
2. **Scan.** `python3 scripts/scan_clips.py FOLDER --out WORK --shape 9:16` (or `16:9` for YouTube). Rerun it after each new batch; earlier notes are kept.
3. **Look at every clip.** Read every image in `WORK/sheets/`, none skipped. When nine frames are not enough to tell what happens, or for a clip over about 30 s, extract more frames. Fill in `WORK/clips.json`:
   - `contains`: one plain sentence saying what is seen, who does what, wide or close-up
   - `slug`: 2 to 5 words for the file name
   - `stage`: opening, box, unbox, build, together, reveal, fill, ending, extra
   - `order`: position within its stage, following how the product is really built
   - `best_in`, `best_out`: the strongest seconds
   - `use`: false for unusable or duplicate takes, with the reason in `note`
4. **Order.** `python3 scripts/order_clips.py FOLDER --work WORK --copy` makes `clip-log.csv` and `ordered/` with names such as `001_opening_...`. It stops if any clip has no notes.
5. **Report, then wait once.** Send the clip log. Say which clips are unusable and which stages or key shots are missing, so they can be filmed again. Ask for approval of the order before editing.
6. **Edit.** For YouTube use the section below. For a Reel: about 35 s at 1080x1920, 30 fps:
   opening 0-3, box 3-6, unbox 6-10, build 10-21, together 21-25, reveal 25-28, fill 28-33, ending 33-35.
   About one shot a second. Cuts on the beat. Speed up the build. Slow motion only where `slow_motion_ok` is true. Match exposure and white balance across clips. Keep tape, click and door sounds under the music. Short Hindi text. Finish on the SAMDIYA logo and samdiya.com.
7. **Check.** View a still from every shot, the first frame, each text card and the ending. Measure duration, loudness and resolution. Say that smoothness and sound still need a person to watch and listen.
8. **Deliver** the first cut, collect all changes together, then recut.

## YouTube assembly video (16:9)

- 1920x1080, or 3840x2160 when the footage is 4K. Keep the source shape and frame rate; never crop landscape footage to vertical.
- No product name or title text on screen (owner's choice); open straight on the finished product. Step captions stay.
- Order: finished product (0-8 s), what is in the box, numbered assembly steps, finished product in use, care and safety, logo and samdiya.com.
- Usually 2 to 4 minutes. Every step stays on screen long enough to follow it. Speed up only repeated actions and waiting.
- Captions are the instructions: one numbered step at a time, one action, at most about 10 words, lower third, never over the hands or the part being fitted. Hold each for at least 3 s.
- Write a step only from what the footage or the guide in the box shows. Ask when a step is unclear; a wrong instruction is worse than none.
- After the first full cut, make a second pass as an editor: view one frame per second, then remove repeated shots, still shots with no information, and stills whose colour does not match the video. Check the last frame of every shortened shot: the action must be finished.
- Slide only when a new numbered step starts (0.36 s, eased, motion blur, caption stays still). Use plain cuts everywhere else. Give each numbered step at most about 6 instructions.
- Hold beauty shots of the finished product completely still (tripod stabilising). Take colour tints out of white panels, and check that prints on white stay readable. Push in slowly on still photos, with labels readable on a phone.
- Music is light and quiet, lower again under speech. Keep clicks and other real sounds.
- Deliver the video, an .srt file, a thumbnail, and a title, description and chapters.

## Limits to say plainly

- Sharpness is compared only within one shoot, so treat "maybe blurry" as a prompt to look.
- Frames do not reveal speech. Ask for the voiceover text when no transcription tool works.
- A file that cannot be read is listed in the log, not silently dropped.

## Work on your own and save tokens (owner's choice)

- Name and order the clips yourself without asking. The new names go on the ordered copies; the originals keep theirs.
- Do not stop between steps. Work through to the first cut, and ask only when the footage cannot be opened, something must be installed, or a file would be lost.
- Save progress after every step in `WORK/progress.md` (done, next, open questions). A new or restarted session reads it first and continues from there; it never scans or views the same clip twice.
- Tile several contact sheets into one image before viewing them. Extract extra frames only where a clip is unclear.
- Test at low resolution on short sections. Render the full video once those are right.
- Keep messages short: no long updates between steps.
