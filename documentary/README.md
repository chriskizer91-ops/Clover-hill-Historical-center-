# The Clover Hill documentary

*Clover Hill: a natural history of game worlds.* A two-minute nature documentary, filmed inside the game, that follows Pip through four ages of video games. Every picture comes out of the game itself; the game's own files are never changed for it.

## Where it stands

The script, the shots and the film tools are finished. **Only the voice is missing**: ElevenLabs voice "David", `WdZjiN0nNcik2LBjOHiv`, Christopher's choice (an AI voice in the style of a classic nature narrator: never present it as a real person). Never use another one.

If the environment has an ElevenLabs key saved for `api.elevenlabs.io` (header `xi-api-key`), record the lines directly and go to step 3 with the files. On 30 December 2026 the address was allowed but there was no key.

1. `clover-hill-recording-sheet.html` goes to ChatGPT (or whoever makes the recordings).
2. `clover-hill-voices.html` comes back, with 18 recordings, ch-01 to ch-18.
3. `python3 take_in.py clover-hill-voices.html` checks them and puts them in `voice/`. It says what is missing, silent, doubled or suspiciously short.
4. `python3 timing.py` shows the new times. Every shot stretches to fit what is said over it.
5. `cd film && node render.js ../out/film --size 1920x1080` draws it. The hilltop takes a few seconds a picture without a graphics card, so an hour or more in all. A stopped run carries on, and only changed shots are drawn again.
6. `python3 cut.py out/film film.mp4` adds the notes, the sound and the voice. `--words` also writes the narration at the bottom.

Then check the film for flashing with `python3 studio.py check film.mp4` in the Digital-studio repo.

## What is what

| File | What it holds |
|---|---|
| `script.json` | Every line: words, mood, pauses and which shots go with it |
| `FACTS.md` | Where each claim comes from, and what not to say. Read it before changing a word |
| `film/shots.js` | The 30 shots: camera, Pip, and the small notes on the picture |
| `film/stills.js` | Look before you film: `node film/stills.js film/shots.js folder gate1,ink .1,.5,.9` |
| `film/rig.js`, `film/stage.js` | Open the game with a film camera on it and move time one picture at a time |
| `make_sheet.py`, `make_plan.py` | Write the recording sheet and the plan page again after a change |

If you change a line, run `make_sheet.py` again and have that line recorded again.

`voice/`, `out/` and finished films stay out of the repo.

Needs `ffmpeg`, Python with numpy, Node with Playwright and Chromium.
