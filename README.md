# Clover Hill: a walk through game-graphics history

Clover Hill is a small 3D platformer that talks about itself. You play Pip, a fox, and run through four zones. Each zone is drawn the way games were drawn in a different era, and little text bubbles explain the tricks as you pass them.

| Zone | Era | What it shows off | Pip in this zone |
|---|---|---|---|
| 1 · Billboard Meadow | Doom, Mario 64 (1993–1996) | Flat pictures that turn to face you, flipbook coins, a windmill made of 5 pictures | His flat picture (2 triangles) |
| 2 · PS1 Creek | PlayStation 1 (1995–2000) | A big valley in the style of Spyro and Final Fantasy IX: no fog wall, a painted backdrop, light painted into the corners of the models, wobbly snapped polygons and dithered colour | A voxel (block) Pip built from his 20 pictures (7,282 blocks) |
| 3 · Cel-Shaded Seaside | Wind Waker, Okami (2000–2006) | Cartoon sea with foam rings, ink outlines, wind trails, flowers that bloom in Pip's footsteps, grass that parts as he runs | A faceted triangle Pip with swappable drawn eyes (2,894 triangles) |
| 4 · Real 3D Hilltop | Today | A 150×150 hilltop with about 1.5 million triangles drawn per frame (22.8 million in the zone): 2.9 million grass blades, far trees that turn back into pictures, sun shafts, soft shadows, a mirror lake, and a windmill sculpted at 9.1 million triangles and baked | A sculpted, baked Pip with fur and a skeleton (92,993 triangles, sculpted at 1.7 million) |

There are 167 coins, Thornbug enemies, and 36 marked hiding spots (zones 2, 3 and 4) waiting for the things you'll go back to find.

All the pictures are Christopher's, made in his own image-generation sessions. All the code was written by Claude.

## Sound and music

Every action has its own sound for each era (chiptune, crunchy PS1, bouncy GameCube, realistic modern), with quiet footsteps that change with the ground, a background loop per zone and sounds from waterfalls, torches and the windmill. Nature sounds are adapted from What the Water Brings. The music is Unhurried Exploration from What the Water Brings, with a small music-note button (six levels and Off, starting at the softest). Sound files are in `game/assets/sfx/`; the code that made and placed them is in `tools/sound/`.

## What's in this repo

| Folder | What it holds |
|---|---|
| `game/` | The playable game: `index.html` plus `assets/` (his 85 pictures, shrunk to game size, and `assets/sw/`, textures cut from his art and Pip's model files) |
| `models/` | Pip, the Thornbug, the windmill and the rocks as ordinary 3D files (GLB) with colours, skeletons and movements inside, for Blender or other games |
| `art/originals/` | His full-size original pictures, in the groups he made them |
| `art/reference/` | Reference pictures, such as the triangle-Pip look for zone 3 |
| `docs/screens/` | Before-and-after pictures, maps and postcards from each pass |
| `tools/` | The test and build scripts Claude used (Chrome screenshot tests, playthrough tests, the Pip sculpt-and-bake scripts) |

## How to play from this folder

The game has to be opened through a small web server, not by double-clicking the file, because it reads its pictures to cut out their backgrounds. From the `game` folder:

```
python3 -m http.server 8000
```

Then open http://localhost:8000 in a browser.

## Notes for future Claude sessions

- **One file.** The game is a single `game/index.html` using three.js r128 from cdnjs. Images load from relative paths under `assets/`.
- **Build scripts.** `tools/zone2/build.py` and `tools/zone3/build.py` rebuilt the game from older bases during development. Don't run them on the current game; edit `index.html` directly.
- **Test scripts.** The scripts in `tools/` (except `tools/models`, see `models/README.md`) expect the working folder `/home/claude/clover/` with a `test/` copy served on port 8765, and use puppeteer-core with Chrome. `window.__clover` exposes test hooks.
- **Picture style lines** used for every picture:
  - Sprites: "Hand-painted storybook video game sprite, bright cheerful colors, soft clean dark outline, soft shading lit from the upper left, seen from the side at eye level, single object centered with empty space around it, whole object in frame, on a solid flat magenta #FF00FF background, no ground shadow, no text."
  - Textures: "Hand-painted storybook video game texture, bright cheerful colors, seamless tileable, seen straight from above, even soft lighting, no outlines, fills the whole square, no objects, no text."
- **3D models** for this project follow Christopher's rule: sculpt a highly detailed model (a million triangles or more), bake it onto a simpler game model, and paint it from images that already exist.
