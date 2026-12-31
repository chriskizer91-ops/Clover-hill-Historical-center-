# The Clover Hill documentary

**The newer film (3:07) is in [`v2/`](v2/README.md)**: the same valley drawn by four machines of its own, each true to its age. What follows is the first one.

*Clover Hill: a natural history of game worlds.* A two-minute nature documentary, filmed inside the game, that follows Pip through four ages of video games. Every picture comes out of the game itself; the game's own files are never changed for it.

## Where it stands

Finished, with the voice. Christopher connected his ElevenLabs account to Claude, and the narration was recorded there on 30 December 2026 with the voice he chose: "David. Wise & Knowledgeable natural history", `WdZjiN0nNcik2LBjOHiv`, model `eleven_v4`. It is an AI voice in the style of a classic nature narrator: the end card says so, and it is never to be presented as a real person. Never use another voice unless he asks.

The whole narration was spoken in one go, so the tone stays the same, then cut into its 18 lines at the pauses. Two takes were made; take 1 is in the film. An independent transcript of both matches the script word for word. The recordings are in his ElevenLabs account, not in this repo.

## To make the film again

1. Get the recordings: as files named `ch-01` to `ch-18`, or as one HTML file made with `clover-hill-recording-sheet.html` (for ChatGPT or anybody else).
2. `python3 take_in.py <folder or file>` checks them and puts them in `voice/`. It says what is missing, silent, doubled or suspiciously short.
3. `python3 timing.py` shows the times. Every shot stretches to fit what is said over it. The shares in `script.json` put the cuts on the right words for take 1; look at them again for a new recording.
4. `cd film && node render.js ../out/film --size 1920x1080` draws it. The hilltop takes a few seconds a picture without a graphics card, so about an hour. A stopped run carries on, and only changed shots are drawn again.
5. `python3 film/scan.py out/film` looks for blank pictures.
6. `python3 cut.py out/film film.mp4` adds the notes, the sound and the voice, and prints how far the voice stands above the rest (11 dB or more is clear). `--words` also writes the narration at the bottom.
7. `python3 studio.py check film.mp4` in the Digital-studio repo measures flashing.

If one line changes, record only that line again, with the same voice and model.

## What is what

| File | What it holds |
|---|---|
| `script.json` | Every line: words, mood, pauses and which shots go with it |
| `FACTS.md` | Where each claim comes from, and what not to say. Read it before changing a word |
| `film/shots.js` | The 30 shots: camera, Pip, and the small notes on the picture |
| `film/stills.js` | Look before you film: `node film/stills.js film/shots.js folder gate1,ink .1,.5,.9` |
| `film/rig.js`, `film/stage.js` | Open the game with a film camera on it and move time one picture at a time |
| `make_sheet.py`, `make_plan.py` | Write the recording sheet and the plan page again after a change |

`voice/`, `out/` and finished films stay out of the repo.

Needs `ffmpeg`, Python with numpy, Node with Playwright and Chromium.
