# Where every claim in the film comes from

Line numbers are for `game/index.html` as it was on 30 December 2026. Checked twice: once by reading each region, once by somebody trying to prove the script wrong. If the game changes, check these again.

## What the voice says

| Line | Claim | Where |
|---|---|---|
| ch-02 | Pip's body changes three times | one Pip, four bodies: 3190, 3284; changes at z = -61, -161, -271 (533, 3216) |
| ch-03, 04 | Pines are flat pictures that turn to face you | 332-340, 3334-3335. **The film holds them still on purpose** so their edge can be seen. In the game they never stop turning |
| ch-04 | The windmill's tower is 5 paintings, swapped as you walk round | 123, 3300-3302, mirrored to make 8. The sails are a sixth picture that only spins (568) |
| ch-05 | His run is two drawings | 3281-3282 (runA, runB), one swap every 0.67 steps |
| ch-07 | Corners jump from pixel to pixel | 378 (snap), 2647 |
| ch-08 | Torches do not light the rock | 380-381, 732-743: colour stored on corners at load. True of rock and floor only: Pip is tinted as he walks (1200-1203), so never say "nothing in the cave is lit" |
| ch-09 | Seven thousand blocks, two running poses | 2912-2978: 7,282 standing, 7,105 and 7,021 running |
| ch-11 | Light in three shades; ink is a second, larger, black, inside-out Pip | 450-455; 2765, 2787 |
| ch-12 | The sea is flat, foam follows a hidden map of the shore | 1404-1444; distance map 1289-1300, 1392-1402 |
| ch-13 | Bones, and flowers in his footsteps | 24 bones 2775-2776, 2839-2862; flowers 1893-1900 |
| ch-14 | Nearly three million blades, one wind | 2,896,446 held (2171-2177, 2304-2312); wind 2066-2082. A picture never draws all of them |
| ch-15 | Windmill from almost eight million triangles, detail made into a picture | tower 4,190,208 + cap 2,093,056 + sails 1,558,032 = 7,841,296 (`assets/sw/z4_mesh.png`), 11,416 in the game (2378-2392). The game's own 9.1 million (2457) also counts the paving and the samples of wood and cloth |
| ch-16 | Fur; the sun casts his shadow | 7 layers 2895-2905; shadow 2087-2098, 2479-2487 |
| ch-17 | Far trees are flat pictures that turn to face you | 2204-2234, 8 pictures of each kind of tree |

## History

| Claim | Source |
|---|---|
| Doom, 1993: monsters kept in 8 views | [Doom's own code, r_things.c](https://raw.githubusercontent.com/id-Software/DOOM/master/linuxdoom-1.10/r_things.c) |
| Super Mario 64, 1996: trees were flat pictures facing the camera | [decompiled behaviour data](https://raw.githubusercontent.com/n64decomp/sm64/master/data/behavior_data.c) |
| PlayStation: whole-pixel corners, no perspective in textures, 32,768 colours for 3D scenes | [psx-spx hardware notes](https://raw.githubusercontent.com/psx-spx/psx-spx.github.io/HEAD/docs/graphicsprocessingunitgpu.md) |
| The Wind Waker, 2002 (Japan; 2003 elsewhere) | [Wikipedia](https://www.wikipedia.com/wiki/Wind_Waker) |
| Okami, 2006 | [Wikipedia](https://en.wikipedia.org/wiki/%C5%8Ckami); flowers and grass growing in a trail behind the hero: [a review from 2006](https://worthplaying.com/article/2006/10/3/reviews/36681) |

## Do not say

- That the PlayStation drew voxels. Blocks for Pip are Clover Hill's own idea, and the film says so.
- That The Wind Waker had black ink outlines. It did not.
- That Doom 3 invented normal maps, or Crysis invented soft shadows in corners. They made them well known.
- That you *see* three million blades or 23 million triangles. They stand in the valley; about 1.5 million triangles are drawn at a time.
- That grass parts for Pip on the hilltop (that is the seaside), or that Pip squashes and stretches (he doesn't).
