# 1995: the first PlayStation

A software copy of the console's two graphics chips, and a small game program on top. It is not a filter: every dot goes through the real command words of the drawing chip.

```
./draw --plan ../plan.json --shot swim --out ../out/film            320 x 240 PNG, ../out/film/shots/swim/00000.png ... (skips what is there)
./draw --plan ../plan.json --shot swim --still .1,.5,.9 --out DIR    DIR/swim-1.png ...
./draw --plan ../plan.json --out ../out/film                         all five shots
./test                                                               proves the limits, 8 seconds      (--full FILE: also the numbers of a whole run, written by ./draw --stats FILE)
python3 vrammap.py                                                   writes vram.png again
python3 pip.py                                                       writes ../shared/data/pip95.npz again
```
About 0.06 seconds a picture on one thread; all 1,231 pictures take 1 minute 20. Needs `g++`, numpy, Pillow (and node once, for `export.js`, which fetches the layout of the valley out of the game; it runs by itself).
The picture is 4:3 with square dots: enlarge by whole numbers with hard edges (4 times is 1280 x 960).

## Files

`src/psx.cpp` the two chips and the ordering table · `src/bake.cpp` the studio computer (light worked out beforehand) · `art.py`, `vram.py` paintings into video memory (the drawing of 1993 comes out of `../y1993/sheet.png`) · `world.py` the valley · `pip.py`, `bug.py` the figures · `game.py`, `scenery.py`, `shots.py` the game program, the scenery, the five shots.

## What the machine could do, and what is enforced

Source for the chips: psx-spx, [GPU](https://raw.githubusercontent.com/psx-spx/psx-spx.github.io/HEAD/docs/graphicsprocessingunitgpu.md) and [GTE](https://raw.githubusercontent.com/psx-spx/psx-spx.github.io/HEAD/docs/geometrytransformationenginegte.md). Each line is proved by `./test`.

| The machine | Here |
|---|---|
| Corners as 16-bit whole numbers, matrices 1.3.12, division by a small table with its small errors, result in whole dots | the published formulas with the 257-entry table; 4,000 random corners give the same dots. 256 units to a step of the game, figures 1,024 |
| No sub-dots | screen positions are whole numbers, so corners jump |
| Pictures stretched straight across the screen | straight-line steps in the drawing chip, 12 bits of fraction |
| No depth. The game sorts by average depth and paints far to near | a linked list with 4,096 slots, 1/16 unit each, and 64 more behind for the sky. A figure has a finer list of its own, hung into the big one as a whole |
| Picture buffer 15 bit, 4 x 4 speckle only on shaded or tinted polygons | the chip's own table; plain and raw polygons are not speckled |
| 128 is neutral when a picture is multiplied by a corner colour | so |
| Four ways to see through: half and half, add, subtract, add a quarter | used: half and half (spray), add (flames, glow, ripples, ring), subtract (shadows) |
| Polygons wider than 1,023 or higher than 511 dots are refused | none is refused in 1,231 pictures |
| 1 MB of video memory | 462 KB used: two picture buffers 300 KB, 61 pictures 156 KB, palettes 6 KB. `vram.png` is the real map |
| Pictures of 256 x 256 at most, 16 or 256 colours | largest 128 x 128 (mountains 256 x 64). 56 with 16 colours, 5 with 256 (Pip, two strips of eyes, the Thornbug, the drawing of 1993). Nearest dot, no smaller copies |

Triangles in a picture, everything included (a four-cornered polygon counts as two), and polygons as the chip counts them:

| Shot | triangles | polygons | list in memory | every dot painted |
|---|---|---|---|---|
| who95 | 2,423 to 2,439 | 1,580 | 69 KB | 4.1 times |
| puppet | 1,348 to 2,639 | 1,690 at most | 74 KB | 4.6 |
| painter | 3,655 to 3,749 | 2,290 | 102 KB | 2.9 |
| swim | 1,580 to 1,852 | 1,150 | 62 KB | 3.9 |
| torch | 555 to 1,086 | 630 | 35 KB | 3.1 |

Checks of plausibility, not proofs: 3,749 triangles at 30 pictures a second are 112,000 a second. Sony spoke of 360,000 a second; 180,000 with pictures is the figure usually given ([Wikipedia](https://en.wikipedia.org/wiki/PlayStation_technical_specifications); sources disagree on the exact conditions). So `painter` is the best a very good team could have hoped for, the others are ordinary. The time a real console would need is not simulated.

How it was done then, and here:
- **Pip**: 595 triangles in 19 stiff pieces (head, two ears, chest with scarf, hips, upper arms, forearms with gloves, thighs, boots, four pieces of tail, end of the scarf, satchel), one 128 x 128 picture with 255 colours and see-through. Every triangle hangs on one bone only. Shaped by hand over the shared fox, painted from his paintings. Eyes and mouth are in the picture; for a blink the console copies a strip of 64 x 20 dots over his face, and afterwards the open eyes back from a second strip. A third strip is for when he is small (`swim`, from .55): two plain dark eyes with one light each, because the fine ones fall apart when only every second or third dot is shown.
- **Thornbug**: 323 triangles, 12 pieces, 64 x 64 dots. It trots in `painter` (right of the path) and small in `swim`.
- Poses are held for 1/15 second (running: 12 poses to a stride) and rounded to whole units.
- **Light**: sun with soft edge, blue sky, light thrown back by the ground, torches, crystals: worked out in the studio and stored as one colour on each corner. Nothing is computed for scenery while the game runs. Pip gets three lamps and a soft rest from the geometry chip, chosen by where he stands. His shadow is a dark round picture that is subtracted. Every flame and every crystal has a soft round halo that is added to the picture. In `torch` the halo of the flames is small (2 units) and keeps its size: the orange farther out on the rock is the colour of the corners.
- **Far things have no picture**: between 24 and 46 units a picture melts into its average colour through four palettes, beyond 58 units the polygon is plain and shaded. Far trees are a second, small drawing (32 x 40), not a shrunk copy made by the machine.
- **Near the camera** ground and walls are cut into smaller triangles where the stretching would slide more than 5 dots. **The deck of the bridge is never cut**: three rectangles, six triangles.
- Trees and plants are cards, the nearest ones crossed. Water and waterfall are still shapes with a sliding picture.

## Shots, as shares of the shot

- **who95** Pip looks at us. Eyes closed .60 to .68. (Camera 20 degrees to his left, 2.6 away, 36 degrees high.)
- **puppet** 0 the drawing of 1993, one card, always turned to the camera · .18 to .355 the ring rises, below it the new Pip · .355 to .43 he stands · .43 to .50 the pieces drift apart · .50 to .76 apart, he turns a little · .76 to .84 they close · .84 to .91 he looks round · .90 to .93 he turns about · .92 to 1 he runs down into the valley. (The table `WAIT` in `shots.py` sets these shares, so that the picture waits for the words.)
- **painter** 0 empty sky · 0 to .02 mountains · to .26 far hills, .14 windmill · .27 to .62 forest rim and cliffs, .40 to .42 waterfall · .43 to .62 creek · .63 to .68 bridge · .68 to .76 meadow and big trees · .76 to .80 the ground in front, Pip, the signpost last · from .80 everything lives: water, sails, birds, leaves, the Thornbug, Pip's tail; the camera drifts right.
- **swim** 0 to .24 the empty bridge, planks swimming · .24 Pip passes the camera on the right · to .62 he runs across · .63 to .72 he turns to us at the far end · .82 to .835 he blinks · 1. The camera slides from left to right all the time.
- **torch** 0 to .14 outside in blue shade · .15 Pip steps in, .25 the camera follows · .2 to .5 orange of the torches, violet crystals on the left · .6 to .8 towards the blue crystals · .80 to .90 he stops and turns to them, blue in front, orange behind · .93 to .955 he blinks · 1.

## What was bent for the film

- `painter`: the painting is slowed down. The console would have had a thirtieth of a second for the whole list. The list is the engine's own and its order is untouched, but water, sails and camera stand still until it is finished, and the plain sky with its two clouds is already there.
- The gap in the middle of the bridge is closed, so that Pip can run across. The mouth of the grotto has broken corners.
- The windmill hill is a stand-in, nearer and larger than its real place.
- `puppet`: the card is the 1993 engine's own drawing of Pip from the front, 41 x 59 dots, dot for dot, its colours rounded to the 32 steps of this machine; its dots are 1.2 times as tall as wide, as they were on the PC. The console cannot cut a polygon along the ring; whole triangles appear when the ring has passed them.
- `swim`, `torch`: triangles that reach behind the camera are cut off in software. Simpler games just left them out.
- Light was worked out with a ray caster of today. The result is the same thing a studio stored then: one colour a corner.
- More than half of the video memory stays empty, because this valley is a stage and not a whole level. Main memory (2 MB, with sound and code) is not simulated.

## What a narrator may say

- "Every corner has to land on a whole dot. There is nothing in between."
- "Pip is now five hundred and ninety-five triangles, in nineteen stiff pieces, joined like a puppet."
- "His whole skin is one picture, a hundred and twenty-eight dots wide and high. His face is sixty-four dots wide."
- "When he blinks, the machine pastes a small strip of picture over his eyes."
- "The machine keeps no record of depth. The game hands it the far things first, and the near ones are painted over them."
- "About three thousand seven hundred triangles, in the order in which every one of these pictures is painted. At thirty pictures a second there is a thirtieth of a second for all of them."
- "The far cliffs have no picture at all, only a colour on every corner." (In `painter`. In `swim` they are near and have one.)
- "The deck of the bridge is six triangles. The chip was never told how far away they are, so the planks bend and swim."
- "No light is worked out on this rock. The orange and the blue are colours on the corners, painted in long before."
- "Thirty-two steps of red, of green and of blue, and a fine speckle to hide the steps."
- "All pictures in memory, Pip included, take 162 kilobytes with their palettes."

Not to say: that the machine sorted anything (the game did); that a real PlayStation was timed with this (none was); that all PlayStation games built figures from separate pieces (many did, some let them share corners); that Spyro's far world is known to be corner colours only (see `../notes/history.txt`); that nothing in the grotto is lit live (Pip is, and flames and crystals add their halo).

## The PlayStation Pip for other engines: `../shared/data/pip95.npz`

`pos` n x 3 (rest pose, same units and axes as `shared/actors.py`: feet at 0, he looks at +z), `uv` n x 2 (0 to 1, **v runs down**, row = v x 128),
`col` n x 3 (0 to 255), `tri` m x 3 (counter-clockwise seen from outside), `bone` n (one bone each, never two), `tex` 128 x 128 x 4. 595 triangles.

- Colour of a dot = `tex x col / 128` (128 is neutral, as on the machine). A soft light from the upper left front is already in `col`. Corners without picture point at a white spot. Take the nearest dot, no smoothing. Alpha 0 is a hole (fringe of the scarf).
- Pose: `M = pose('stand', seconds)` or `pose('run', phase)` from `shared/actors.py`; every corner moves with its one bone: `p = M[bone,:,:3] @ pos + M[bone,:,3]`.
- To look right: hold a pose for 1/15 second, round `p` to 1/1024 and the corners on the screen to whole dots.

## Known faults

- Small things in the distance (flowers, reeds, the sails of the windmill) flicker, because there are no smaller copies of the pictures. That is how it was.
- When a triangle near the camera is cut in two, its picture jumps a little. That is how it was, too.
- Birds in `painter` are only a few dots large.
- `puppet` does not set Pip's eyes itself: drawn in one run right after a picture with closed eyes (a still of `who95` at .65) or after the end of `swim`, it keeps those eyes. The film's own order never does that; for stills, draw `puppet` alone.
