# Clover Hill, drawn by four real ages of machine

Christopher (artist name noiz) can't code. He made the paintings; Claude wrote his game Clover Hill (`../../game/index.html`), a walk through four regions, each in the style of an age of game graphics. A first documentary was filmed inside the game. He now asks for **a much better version from the same assets, with every age technically true to its time**. All the code may be rewritten for it. The game itself is not touched.

Why: the game only wears costumes. Its 1993 meadow uses smooth 512-dot paintings at full HD, its PlayStation creek has a depth buffer, 25,000-triangle beetles and a widescreen picture, its 2002 seaside runs per-pixel light at full HD, its modern hill is a 2012 web page. So each age gets **its own engine that obeys the limits of its own machine**, not a filter over a modern picture.

## The four engines

| Age | Folder | Machine | Picture |
|---|---|---|---|
| 1993 | `y1993/` | a 486 PC with VGA, a Doom-type engine | 320 x 200, shown 4:3 (dots 1.2 times as tall as wide) |
| 1995 | `y1995/` | the first PlayStation | 320 x 240, 4:3 |
| 2002 | `y2002/` | GameCube / PlayStation 2 | 640 x 480, 4:3 |
| now | `now/` | a path-tracing game of the 2020s | 1920 x 1080 |

The film is 1920 x 1080 at 30 pictures a second. The first three ages stand in it as a 4:3 picture with a field notebook beside it (somebody else makes that). The last gate opens the picture to the full width. So: **write no words into the pictures.**

## Rules for everybody

- Real limits, enforced in code and measured by a test, not suggested. If something could not have been done on that machine, it is not in the picture. Where you bend a rule for the film (a slowed-down drawing, a held-still tree), say so in your `SPEC.md`.
- Same assets: his paintings (`shared/data/tex/*.png`, cut out and cropped; big originals in `../../art/originals`), the shared fox and beetle with skeleton and movements (`shared/actors.py`, `shared/data/actors.json/.bin`, written by `shared/export.js`), the layout of the four regions as the game builds it. Making them **smaller, simpler or fewer-coloured for the period is the job**. Don't invent new characters or change how Pip looks: orange fox, cream face and belly, teal scarf, brown satchel, gloves and boots, big friendly dark eyes.
- It has to be beautiful as well as true. Think of the best-looking titles of that year, not the average. Compose the shots: foreground, middle, distance; a clear subject; nothing blocking the lens; no camera inside things.
- **Look at your pictures.** Draw stills, open them, judge them hard, repair, look again. Then look at movement: strips of 8 to 12 neighbouring pictures. A shot is done when you would put it on television.
- Pip's face is never covered. Nothing solid snaps for no reason. No more than three flashes a second over a quarter of the picture.
- Don't change anything outside your own folder, except the shared model named in your task. No git commands. Don't push. No secrets, no accounts.
- The machine has 4 processors and 15 GB, shared by four builders at once: use at most 2 threads (the `now` engine 3), run long jobs with `nice`, never leave anything running when you finish, keep any single check under a minute or two. If memory runs short, wait.
- Allowed downloads: npm, PyPI, github.com releases, Ubuntu packages. `node`, `python3` (numpy, PIL), `gcc/g++`, `ffmpeg`, Playwright with Chromium are here.

## What you hand over

1. `draw` : one command, the same for all engines (a small Python or node script with this name's behaviour, state the exact call in SPEC.md):
   `--plan ../plan.json --shot ID --out ../out/film` writes `../out/film/shots/ID/00000.png …`, one picture for every 1/30 s of the shot's `secs`, at the native size of the age (`now` may write .jpg, quality 95). Skips pictures that are there already, so a stopped run carries on. `--still .1,.5,.9 --out DIR` writes `DIR/ID-1.png …` only. Lengths can change: every camera move and every event is a share of the shot (0 to 1) unless it says seconds.
2. `SPEC.md`: what the machine could do, with sources; what your engine enforces, with the measured numbers (triangles, colours, texture sizes, sprites, draw order); what was bent for the film; anything a narrator may truthfully say, as short sentences with exact numbers.
3. `test`: a quick check that proves the limits on real pictures of your shots.
4. All your shots from the list, finished.

## Getting things out of the game

`../film/rig.js` opens the game in a browser with a free camera (`open({w,h})`, then `g.ev(fn)` runs code in the page); `../film/stage.js` and `../film/shots.js` are the first film's shots: good places for cameras are in there. In the page: `__clover.dbg` has `scene, Z` (four groups, one per region), `IMG` (all paintings), `COINS, EN` (beetles), `solids, groundAt(x,z,y,tol)`, `LIGHTS2` (creek lamps), `Z4, L4, hv(x,v)` (hilltop), `CEL, FX3` (seaside) and more. Export what you need once into your own `data/` and work from that.
Coordinates: x sideways, y up, the level runs towards smaller z. Region 1: z 11 to -61. Region 2: -61 to -161. Region 3: -161 to -271. Region 4: -271 to -421. Pip is 1.3 to 1.4 high and runs 6.4 units a second.
`notes/zone1.txt … zone4.txt, motion.txt` describe every region of the game exactly, with positions and line numbers. `notes/history.txt` has checked history. `../FACTS.md` has more.
Maps: `../../docs/screens/*/zone*_map.jpg`.

## The shots

Same portrait in all four ages (`who93 who95 who02 whoNow`): Pip stands and looks at us, whole body, camera at his chest height in front of him and a little to his left (orbit 16 to 24 degrees, 2.6 units away, 36 degrees high field of view), so that cutting between them only changes how he is drawn. Feet near the bottom, ears near the top, same size and place in the 4:3 pictures; in `now` the same height, wider picture.
The others are in the task of each engine.
