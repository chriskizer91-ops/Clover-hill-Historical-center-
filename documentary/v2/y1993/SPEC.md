# 1993: Billboard Meadow, drawn the way DOOM drew

An engine written new for this film (`engine.cpp`, about 230 lines of C++, no library) that works step by step like the drawing part of DOOM, released on 10 December 1993 for PCs with a 386 or better, 4 MB of memory and a VGA card. The level, the pictures and the palette lie in `data/meadow.wad`, in DOOM's own file format.

**The proof:** `proof_doom.py` puts the same file into Chocolate Doom, which is DOOM's released program code kept as it was for today's computers, and compares. Five views, 320,000 dots: 3 differ (0, 3, 0, 0, 0); done again after the palette was rounded for the VGA card, with the same result. `proof.png` shows two of the views, still in the palette before the rounding: left ours, middle DOOM's, right the difference (black).

## Use

```
./draw --plan ../plan.json --shot strips --out ../out/film            every picture, to ../out/film/shots/strips/00000.png ...
./draw --plan ../plan.json --shot strips --still .1,.5,.9 --out DIR   DIR/strips-1.png ...
```
`--shot all` or `a,b` draws several, `--fresh` draws again what is there. The first call compiles the engine and builds the game file (7 s). All 1,247 pictures of the five shots take 12 seconds on one thread: 0.01 s each. Pictures are 320 x 200 PNG with the palette in them, **to be shown 4:3** (each dot 1.2 times as tall as wide; enlarge without smoothing). `./test` measures the limits (2 s).

`art.py` palette and making small, `build.py` game file, `level.py` the map, `doom.py` talks to the engine, `shots.py` the five shots. `palette.png` 16 x 16 squares, `sheet.png` Pip's five drawings of the standing pose, dot for dot.

## What the machine and the program could do

From id Software's released source, https://github.com/id-Software/DOOM, unless said otherwise.

- 320 x 200 dots, one byte each, 256 colours (`doomdef.h`; VGA mode 13h). 35 steps a second (`TICRATE 35`).
- The VGA card keeps only 6 bits for each of red, green and blue, 64 steps (Chocolate Doom, `src/i_video.c`, drops the last two bits for this reason). So every value in our palette is a multiple of four, and all 256 colours are still different.
- 32 light copies of the palette (`NUMCOLORMAPS 32`; the file holds 34, two for other uses, https://doomwiki.org/wiki/Colormap). Light = the area's level, 16 kinds, and the distance (`r_main.c`, `R_InitLightTables`). Walls running east-west one level darker, north-south one lighter (`r_segs.c`).
- Walls in upright columns, floors in level lines of 64 x 64 pictures, wall pictures up to 128 high that repeat (`r_draw.c`: `& 127`, `63*64`). No looking up, down or sideways-tilted: a column must stay one distance.
- Order (`R_RenderPlayerView`): walls, nearest first, by a tree made beforehand; then floors and sky in the order they were found; then sprites and see-through walls, farthest first.
- The most in one picture: 128 sprites, 256 wall pieces, 128 floor pieces (`MAXVISSPRITES`, `MAXDRAWSEGS`, `MAXVISPLANES`).
- Sprites are flat, always face you, have 1 or 8 views; a file may serve two views, the second mirrored (`r_things.c`; names like `PIPFB2B8`). No shadows under anything.
- Sky: one picture that turns with you, a quarter turn for 256 dots, never moves nearer or higher; drawn at full brightness.
- Things in a "full bright" state ignore the dark (`FF_FULLBRIGHT`). Our coins do.
- The view is 90 degrees wide, always (`FIELDOFVIEW 2048`). Eye height 41, running man's four pictures 4 steps each (`info.c`). Animated floors change every 8 steps (`p_spec.c`).
- Numbers are 16.16 fixed point, angles 32-bit turns through a table of 8192 steps; on floors the DOS program kept only 10 bits of fraction (Chocolate Doom, `src/doom/r_draw.c`). All of it is in, so the wobble is DOOM's own.

## What this engine enforces, and what was measured

Going over a limit stops the engine. Measured over all 1,247 pictures:

| | limit | most used |
|---|---|---|
| colours | 256 | 204 in one picture |
| steps of red, green, blue | 64 | 64 (0 to 252 by fours) |
| sprites | 128 | 126 (first pictures of `strips`) |
| wall pieces | 256 | 256 (two pictures of `strips`, a moment after its beginning) |
| floor pieces | 128 | 107 |
| light copies | 32 | 0 to 8 by day, 0 to 24 in `dim` |
| height of any picture | 128 | sprites 126, walls 128 |

- Pip: 58 to 59 dots high, 38 to 63 wide. 15 of his paintings (5 directions, 3 poses) made into 30 pictures: the standing one serves again between the steps, breathing out, and blinking. Thornbug 51 high, 10 pictures. Mill 126 high, 90 wide, 5 pictures. Pine 126 high, oak 112. Coin 22.
- 67 sprite pictures, 10 floor pictures, 23 wall and sky pictures. The whole game file: 712 KB, less than half of a 1.44 MB floppy disk.
- Dots painted for one picture of 64,000: up to about 100,000, because things are painted over each other.
- Map: 38 areas, 305 lines, and 8 more for the trees of `cutouts`.
- The gate has a beam although DOOM cannot hang one over an opening: between the posts the "ceiling" is low (104), before and behind it the sky begins at 136, and the wall between the two heights is the beam.
- The mill's sails are a see-through wall with 8 pictures for a quarter turn. That is why they are a line from the side while the tower never is.

## The shots, as shares

- **who93** one drawing all the time (camera 16 to 21 degrees round him, the picture changes at 22.5). Blinks .56 to .62. Breathes: one dot up and down, about every half second.
- **strips** walk to **.17**; stop; the picture darkens .17 to .23. **Walls** .23 to .53 (976 columns: the mill's hill first, then the cliffs to left and right). **Floors and sky** .53 to .73: the path first (.53), then the sky from left to right (.60 to .66), then the grass. **Sprites** .73 to .86, far to near: trees on the cliffs, the mill (.79), the pines (.82 on), the sails (.83), the coins, the nearest pines (.85), at the very end the tip of a sail. Life goes on at **.88**. The stopped picture is 4,151 strokes, 76 sprites, 94,718 dots painted.
- **cutouts** along the avenue to .25, out between two trees .33 to .50, trees passing close .40 to .50; the first tree is a mere line at **.59**, the next from **.74** until it turns; they turn back from .755: near row left to right, done at .83, .86, .90, .93; the row behind just after.
- **eight** round Pip: the drawing changes at .07, .16, .26, .35, .44, .53, .63, so all eight sides are seen. Cut at **.70** to the mill: changes at .72, .78, .84, .90, .97; sails a line at .87.
- **dim** he runs close in front of us to about .35; then we fall behind, from about .7 we almost stand still, he reaches the stair at 1. Steps of light on him (1 at the beginning, 17 at the end) best seen .3 to .7.

## What was bent for the film

- `strips`: the drawing is slowed nearly three hundredfold (8 seconds instead of a 35th of one), and the old picture is left under it 27 steps darker instead of being painted over unseen. Order and strokes are the engine's own.
- `cutouts`: the trees are see-through walls, which in DOOM may stand but not turn; for the last quarter the map is cut anew for every picture.
- Time: the camera moves smoothly 30 times a second, drawings change on the clock of 35.
- We see Pip from outside. In DOOM you looked through your own eyes, and only the other players saw you as a drawing like this.
- Pictures: his paintings made small by averaging, then some dots set by hand (light in the eyes, smile, closed eyes); the standing pose breathing is the same drawing with the upper part one dot lower. An evening sky and 16 evening colours were mixed, no painting had them. DOOM's own skies were 256 wide, ours is four of them side by side.
- The sails change every 6 steps (DOOM: 8 for everything) with 8 pictures (DOOM's longest was 4).
- Scenery stands closer together than in the game, and some is cleared out of the camera's way.

## Safe to say

- "Three hundred and twenty dots wide, two hundred high, two hundred and fifty-six colours."
- "Pip's drawing is fifty-nine dots tall." (Near the camera each of them becomes several dots of the screen.)
- "Five drawings make eight sides: three of them are used twice, the second time mirrored."
- "The satchel changes sides when the drawing is mirrored."
- "Walls are painted in upright strips, the floor in level lines. That is why you could not look up or down."
- "This one picture took four thousand one hundred and fifty-one strokes."
- "Darkness comes in thirty-two steps, all made of the same two hundred and fifty-six colours. The same grass farther away is simply a darker one."
- "Never more than a hundred and twenty-eight cut-outs in a picture. At the start of this walk there are a hundred and twenty-six."
- "The meadow is stored in DOOM's own file format, and DOOM's own code draws it the same, dot for dot, in four of the five views we compared; in the fifth three dots differ."
- "The whole meadow fits on half a floppy disk."

**Do not say:** that near things are always the brightest (coins and sky ignore the dark, and every area has a light of its own); that all thirty-two steps are seen here (the darkest is 24); that DOOM drew the sky with the walls (it comes with the floors, after the walls); that it had polygons; that the trees in DOOM could be nailed down (that is our staging); that it ran like this on every PC of 1993; that every monster was drawn by hand.

## Known faults

- In 4 of the 1,247 pictures one to three dots are never painted (a rounding crack between walls) and keep what the picture before had there. Not visible in movement.
- At the start of `strips` the limits are used up (126 of 128 sprites, all 256 wall pieces): adding a thing to the map can stop the engine. That is meant.
- DOOM's floors shimmer in the distance. So do these.
