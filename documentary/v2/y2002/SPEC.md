# 2002: the first cartoon-shaded games (GameCube, PlayStation 2, 2000 to 2006)

A software GameCube: a small drawing chip in C++ (`engine/gx.cpp`) that can do what is listed below and nothing else, and Python that hands it lists of corners and triangles, as the game's processor did.

```
./draw --plan ../plan.json --shot ID --out ../out/film              every picture of a shot
./draw --plan ../plan.json --shot ID --still .1,.5,.9 --out DIR     DIR/ID-1.png ...
./test                                                              half a minute, proves the limits
./test --film ../out/film                                           looks through finished pictures as well: number, size, flashes
```

Shots: `who02 drawn ink sea trail`. Needs `g++`, `python3` with `numpy pillow scipy`. The first call builds the chip, the land and, if it is missing, Pip (`build_pip.py` writes `../shared/data/pip02.npz`; `drawn` also needs the neighbour's `pip95.npz`). Two processes, about 0.45 s of one processor a picture on a quiet machine. A stopped run carries on; if the length of a shot or the code has changed, its pictures are drawn again (`made.json` beside them remembers).

## What the machine could do

| | the GameCube's chip "Flipper" | source |
|---|---|---|
| Clock | 162 MHz | [Nintendo](https://nintendo.com/en-za/Hardware/Nintendo-History/Nintendo-GameCube/Technical-Details/Technical-Details-627134.html) |
| Dots at once | 4 a tick, one picture read each; more pictures take more ticks | [Giant Bomb](https://giantbomb.com/wiki/Platforms/GameCube) |
| Picture inside the chip | 640 x 528 dots, 24-bit colour, 24-bit depth, about 2 MB | [Dolphin source](https://raw.githubusercontent.com/dolphin-emu/dolphin/master/Source/Core/VideoCommon/VideoCommon.h), [libogc gx.h](https://raw.githubusercontent.com/devkitPro/libogc/master/gc/ogc/gx.h), Nintendo |
| Smoothing of edges | only with half the lines and 16-bit colour, so hardly used | libogc `GX_SetPixelFmt` |
| Light | 8 lamps, worked out **per corner**, result 8 bits | libogc `GX_MAXLIGHT`, `GX_SetChanCtrl` |
| Light as a picture coordinate | a mode of its own, `GX_TG_SRTG`: "one of the color channel results is converted into texture coordinates" | libogc gx.h |
| Per dot | up to 16 colour steps, 8 pictures, 8 picture coordinates; one picture may shift where another is read (4 such steps) | libogc `GX_MAX_TEVSTAGE`, `GX_MAX_TEXMAP`, `GX_MAXCOORD`, `GX_MAX_INDTEXSTAGE` |
| Squeezed pictures | 4 bits a dot, 4 colours in a block of 4 x 4, mixed 5:3 | libogc `GX_TF_CMPR`, [Dolphin](https://raw.githubusercontent.com/dolphin-emu/dolphin/master/Source/Core/VideoCommon/TextureDecoder_Common.cpp) |
| Full-picture effects | the finished picture, or its depth, is copied out at half size and drawn back as a picture | libogc `GX_CopyTex` |
| To the television | three lines blended, weights 8 8 10 12 10 8 8 of 64 | [libogc video.c](https://raw.githubusercontent.com/devkitPro/libogc/master/libogc/video.c) |

The PlayStation 2 is the poorer of the two here (4 MB inside the chip, one picture a pass: [psdevwiki](https://psdevwiki.com/ps2/Graphics_Synthesizer)); everything below would need more passes on it. The engine is a GameCube.

**How the great cartoon game did it.** *The Wind Waker*'s program has been rebuilt by its fans and can be read:
- The sea ([d_a_sea.cpp](https://raw.githubusercontent.com/zeldaret/tww/main/src/d/actor/d_a_sea.cpp)): a net of 65 x 65 points, lifted by the sum of 4 cosine waves, flattened over the last 6 points at its edge, 3 colour steps and one picture that bends another.
- The soft distance ([m_Do_graphic.cpp, `drawDepth`](https://raw.githubusercontent.com/zeldaret/tww/main/src/m_Do/m_Do_graphic.cpp)): colour and depth copied at half size, drawn back over the picture, see-through by depth.
- Its characters carry slots for two small light pictures, `ZAtoon` and `ZBtoonEX` ([noclip.website](https://raw.githubusercontent.com/magcius/noclip.website/main/src/ZeldaWindWaker/Main.ts)).

This engine uses the same net, the same number of waves and the same chain of steps for the distance. **The black line is not from The Wind Waker**, which had none: a second, larger, inside-out black copy is the way of *Jet Set Radio* (2000), as told by [Arc System Works](https://docswell.com/s/ASW_Academy/5LVY67-GG-Toonline-Eng).

## What the engine enforces, and what was measured

Largest numbers over all 1,037 pictures of the five shots; `./test` checks them again on 25.

| | allowed | who02 | drawn | ink | sea | trail |
|---|---|---|---|---|---|---|
| triangles sent, everything counted | 60,000 | 25,771 | 32,124 | 28,242 | 26,481 | 49,359 |
| largest picture (texture) | 256 x 256 | 256 | 256 | 256 | 256 | 256 |
| different pictures on the screen | | 38 | 40 | 39 | 32 | 38 |
| memory for them, KB | (24 MB machine) | 988 | 991 | 988 | 772 | 983 |
| colour steps in a chain | 16 | 9 | 9 | 9 | 9 | 9 |
| pictures read for one dot | 8 | 5 | 5 | 5 | 5 | 5 |
| picture coordinates | 8 | 7 | 7 | 7 | 7 | 7 |
| lamps a corner | 8 | 1 | 1 | 1 | 1 | 1 |
| drawing calls | | 45 | 47 | 51 | 39 | 45 |

23 of the 40 pictures in the fullest scene are 128 dots or smaller. No shot has a flash over a quarter of the picture.

- Light is one lamp a corner, rounded to 8 bits, then a strip of 256 x 8 dots turns it into two steps (Pip) or three (land). The drawing call has no place for a direction, so nothing can be lit per dot. That is why the edge of the shadow follows the triangles a little.
- 640 x 480, one sample a dot, corners rounded to 1/16 of a dot, whole-number colours of 8 bits, depth 24 bits. Copy to the television: three lines blended, colour kept once for two dots side by side (4:2:2).
- Pip: 2,854 triangles for his body, 100 for the sheets that carry eyes, brows and mouth, 2,854 for the ink copy: 5,808 a picture. His outline is drawn once more, from the lamp, for the shadow on the ground (2,854 more, counted).
- One skin over his bones: his 1,994 corners hang on the 24 shared bones, 23 of which move skin (the first, `root`, only carries the others). 564 corners listen to two bones at once, so body, scarf and tail bend softly. It is one list of triangles, not one closed surface: 42 pieces (head, body, boots, scarf ...) stand inside each other.
- His pictures: two of 256 x 256 in flat colours, squeezed. The face: 8 drawings of the eyes, 3 of the brows, 4 of the mouth, exchanged; no in-between.
- The sea: 4,225 points, 8,192 triangles, 4 waves; 5 pictures read for one dot in 5 steps. Foam: a picture of 256 x 256 says how far each bit of water is from land (a quarter step a dot); it tells the chip where to read a second picture, a strip in which each line is one moment of a 5-second breath. In `sea` the net itself is drawn over the water for a while: every line between two neighbouring points, a ribbon of 2 triangles about one dot wide, as far as 26 steps from the camera, at most 9,764 triangles.
- Order: sky, land, ink copies, sea, flat shadows and patches (then the net of lines in `sea`), grass and flowers, hero's shadow, gulls, soft distance, stars on the water, hero, glow. Solid things lean on the depth list, see-through ones come last.
- Grass blade: 3 triangles; flower: 8; gull: 11; far pines: 15 instead of 37. Things out of view, far ink and far trees are left out.
- Soft distance: half-size copy read at 4 shifted places. Glow: a copy of 80 x 60 dots, minus a threshold, read at 7 places and added.

## Bent for the film

- The lamp that lights the land stands more to the south than the drawn sun, and Pip has a lamp of his own near the camera (games did light their heroes apart). In `ink` that lamp is shown as a little drawn sun and goes round him once.
- `ink`: a game never takes the black copy out from behind the hero. Here it is moved to the side and is 1.25 times as thick there; the lines are really missing on him meanwhile.
- `drawn`: the change of Pip is Clover Hill's own idea. While the ring passes, his face is black ink for about a third of a second. The PlayStation Pip is drawn by this machine, with hard dots, corner colours and 15 poses a second, not by a PlayStation.
- `sea`: waves 2.5 times as high as in the other shots. The camera flies 1 to 1.5 steps over the water and looks down a little. A game would not show its net. Here thin white lines come up from .10 to .22 of the shot and go again from .60 to .74. They lie on the very points that carry the waves.
- `trail`: he runs 4.5 steps a second, not 6.4. The camera begins behind him, passes his side and ends on his face; there, from .62 to .93 of the shot, his eyes are exchanged for show (left, half, shut, right, wide, happy: with `open` seven of the eight). His line through the meadow and the space before the lens are kept free of tall grass; his scarf end is stretched to twice its length. Flowers do not wilt.
- Layout as in the game, with these changes: one palm moved out of the portrait, an arch instead of a flat gate and no sign (no words in the picture), fewer pines, two more rocks in the sea, no standing stones, coins or Thornbugs.
- Corner directions on Pip's head, body and ears are rounder than the shape itself, so that the light edge is one clean curve. Whether games did this so early is not proven here.
- The chip here fills pictures as slowly as it likes; time was not simulated. By count it is far inside: at most 1.7 million dots written a picture. The data sheet allows 21.6 million in 1/30 of a second when each dot reads one picture; the sea reads five.

## A narrator may say

- "The computer works out the light only at the corners, and then looks the brightness up on a tiny strip of paint. The strip has two colours, so the shadow gets a hard edge."
- "The black line is a second Pip: a little larger, inside out, and painted black. Only its rim peeks out."
- "He has 2,954 triangles. With the black copy, 5,808."
- "His eyes are drawings. There are eight, and the game exchanges them." `trail` shows seven of them.
- "One skin bends over his 24 bones." (23 of them move it.) Not: that it is one closed skin.
- "The sea is a net of 4,225 points, moved up and down by four waves." In `sea` one sees that net. And: "The Wind Waker used a net of exactly that size, 65 by 65 points, and four waves."
- "A hidden map tells the water how far it is from land. That is where the foam goes."
- "Far things look soft because the finished picture is copied at half size and laid back over the distance."
- "No picture here is larger than 256 by 256 dots." "About one megabyte of paintings is all that is on the screen."
- Not: that The Wind Waker had black outlines; that Jet Set Radio invented them; that this is a real GameCube.

## How to draw the cartoon Pip (`../shared/data/pip02.npz`)

`D=np.load('shared/data/pip02.npz')`, made by `build_pip.py` from his painting and the shared sculpt.

| list | what |
|---|---|
| `pos nrm uv` | corners in the rest pose, smooth directions for the light, places in the picture (0..1, v down from the top) |
| `tri` | triangles, counter-clockwise from outside. `mat` says for each: 0 = head picture, 1 = the other one |
| `bone weight` | 4 of the shared 24 bones for each corner; use the matrices of `actors.pose(...)` as they are |
| `tex` | 256 x 512 x 4: two pictures of 256 x 256 side by side (left half: head, right half: everything else). Bilinear, clamped |
| `inkn inkw` | direction and distance for the ink copy |
| `flow` | 0..1 along the hanging scarf end, for whoever wants to let it fly |
| `face_eyes` | 8 drawings of both eyes, 128 x 256 x 4, names in `face_eyes_names`: open half shut left right up happy wide |
| `face_brows` | 3 drawings, 32 x 128: calm up firm |
| `face_mouths` | 4 drawings, 64 x 128: smile open laugh small |
| `face_X_pos _uv _tri _nrm` | the little bent sheet that carries the drawings X = eyes, brows, mouths. It hangs on the head: use matrix 4 (`head`) alone |

1. **Colour**: `light = clamp(N.L*0.5+0.5)` per corner, let it run across the triangle, then per dot `edge = clamp((light-0.53)/0.022+0.5)`, `colour = tex * mix((188,158,202)/255, 1, edge)`.
2. **Ink**: draw `pos_bent + inkn_bent*inkw` with the same triangles, only the sides that look away from the camera, flat (26,16,16). Push it back in depth by a hair (0.0001 of the depth range) so that it only shows at real steps. Farther than 2.4 units from the camera, multiply `inkw` by distance*0.42.
3. **Face**: draw eyes, brows and mouth sheets over the head with soft see-through edges, a hair in front (0.00005 of the depth range), no depth writing. The eyes get the same light, but with a paler shade (216,204,228).

## Files

`engine/gx.cpp gx.py` the chip and its door to Python. `paints.py` his paintings made small and flat. `world.py` the land. `build_pip.py` Pip. `hero.py` how he moves, the scarf. `scene.py` one picture put together. `shots.py` cameras and events. `eyes.png` the eight drawings of his eyes on one sheet, for the notebook.
