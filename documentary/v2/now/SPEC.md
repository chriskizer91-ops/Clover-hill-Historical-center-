# Now: light itself is followed (path tracing, the 2020s)

A path tracer for the hilltop. It does what the newest games do, only with seconds instead of milliseconds for a picture. C++ (`engine/*`), fed by Python. Embree 4.3.3 finds what a ray meets, Open Image Denoise 2.3.3 takes the grain away; both free (Apache 2.0).

```
python3 draw --plan ../plan.json --shot ID --out ../out/film              every picture of a shot, 1920 x 1080 jpg, quality 95
python3 draw --plan ../plan.json --shot ID --still .1,.5,.9 --out DIR     DIR/ID-1.png ...
python3 test                                                              two minutes, proves the numbers below (--threads 1: with one processor)
python3 test --film ../out/film                                           looks through finished pictures: number, size, flashes
```

`--shot all` (or `dawn,close`) takes all nine shots: `dawn whoNow follow noise blades tower hairs paper close`. `--from N --to N` a part, `--every N`, `--size 960` for a quick look, `--threads 3`. A stopped run carries on. `scout.py` tries cameras and hours on one sheet, `strip.py` puts moments of a shot side by side.
The first call builds everything (`build.sh`: tools, sculptures, places out of the game; about 3 minutes, needs `g++`, `node` with Playwright, `python3`). After that it starts in about 6 seconds and needs about 3 GB of memory. `follow` needs the 2002 Pip (`../shared/data/pip02.npz`; if it is missing, `../y2002/build_pip.py` is called). `draw` does not notice a change in `engine/`: run `sh build.sh` after one.

## How the newest games draw, and how this does

| Step | In the games | Here |
|---|---|---|
| Light | A few paths of light a dot, bounced from surface to surface. *Quake II RTX* (source open) follows one bounce, two on its highest setting ([its settings](https://raw.githubusercontent.com/NVIDIA/Q2RTX/master/src/refresh/vkpt/shader/global_ubo.h)). *Cyberpunk 2077* got a mode with all its light path traced in April 2023 ([NVIDIA](https://www.nvidia.com/en-us/geforce/news/cyberpunk-2077-ray-tracing-overdrive-update-launches-april-11.md)) | 2 bounces followed, what lies beyond is estimated from the sky |
| Grain | A trained network cleans the picture (DLSS Ray Reconstruction, 2023: "replacing hand-tuned denoisers", [NVIDIA](https://nvidia.com/en-us/geforce/news/nvidia-dlss-3-5-ray-reconstruction)). It is given the noisy colour, the surface colour, the direction and the depth ([guide](https://raw.githubusercontent.com/NVIDIA-RTX/Streamline/main/docs/ProgrammingGuideDLSS_RR.md)) | A trained network (Open Image Denoise), given the noisy colour, the surface colour and the direction |
| Size | Light is worked out on a smaller picture and built up to full size | Bounced light at 960 x 540 with 2 paths a dot, cleaned; then every dot of 1920 x 1080 looks 3 times for itself (edge, colour, sun and shadow) and takes its bounced light from small dots that saw the same thing; then cleaned once more |
| Shadow edges | Neighbours on one surface share their answers | the same: three rounds over neighbours |
| Mist | A grid of boxes in front of the camera, each asked whether the sun sees it | 160 x 90 x 64 boxes, one question each |
| Between pictures | Games also reuse the pictures before | **not here**: every picture stands alone, so any of them can be drawn on its own. The same dice are rolled for every picture, so nothing boils. Only the raw grain in `noise` is rolled anew each time, as it would be in a game |

## What is real geometry

Counted by `test`:

| | |
|---|---|
| Grass | 206,889 clumps, 2,896,446 blades, 11 triangles each: all clumps of the game in their places, in every picture, at any distance (the blades themselves are newly shaped, 4 kinds of clump). Closer than 14 units every blade is bent on its own; further away 768 ready bends are used, and what they miss is added as a lean. On the steep banks of the mill's hill, where the game has none, 5,341 clumps (74,774 blades) were added |
| Trees | 675, all complete at any distance. One oak has 16,809 leaves, one elder 26,979, one birch 11,400, one pine 81,510 needles; 31,505,805 leaves and needles in the valley |
| Far trees | 392 outside the cliffs: 2 triangles, 8 photographs a kind (192 x 256 dots), taken by this engine. They turn to face the camera and change the photograph every 45 degrees, the way the game does it |
| Windmill | tower 4,190,208 triangles, roof 2,093,056: every stone and shingle. At one height its edge goes in and out by 42 mm |
| Rocks | 365, from three sculptures of 2,093,058 triangles; 1,160 pebbles on paths and banks (the same three sculptures, very small) |
| Land | the game's own heights, 8 times finer: 11,596,800 triangles |
| Pip | 30,000 triangles, 300,000 hairs, 16,000 wool fibres, 4,026 strands of yarn knitted into his scarf |
| Also | 4,455 flowers, 2,773 ferns, 374 bushes, 754 reeds, a few lily pads |
| Together | 38,026,834 triangles held once; 3,639,798,845 if every copy were written out |

- One wind for everything, the formula of the game (three waves).
- The lake and the stream mirror and bend light; the water swallows red first. The mirror world is complete: grass, hairs and all.
- Leaves and grass gleam only with sky they can really see: a ray asks, 60 units far. Leaves, grass, ears and fur let light through. Light loses a little at every hair it passes, that is the glow round Pip against the sun.
- The camera has a real lens (`whoNow follow blades hairs`; in `blades` the smallest one, so that the meadow stays sharp). Where it flies its shutter is open: 1/80 of a second in `paper` over the forest, less than half of that in `blades`. While it circles the oak nothing smears.
- Paint: his paintings only (grass, earth, cliff, bank, bark, leaves, sky, clouds, mountains, tower, roof, planks, Pip, Thornbug), and the colours of the game.

## The shots

Shares of the shot, for the words:

| Shot | What happens, as shares of the shot (looked up in pictures, to about .02) |
|---|---|
| `dawn` | 0 to .2 in the wet grass, Pip walking ahead on the path; the camera rises all the time; the path opens at .3, the bridge at .5, the stream at .75; the mill turns throughout. Upper third: calm sky |
| `whoNow` | the portrait. An ear twitches from .34 |
| `follow` | cartoon Pip alone until .15; the ring passes his boot tops at .19, scarf .24, eyes .29, ear tips .36, gone at .40; he looks at his paws .55 to .76, left and right; looks up into the light from .86 |
| `noise` | 0 to .47 the raw picture, camera still; .47 to .76 the edge sweeps from left to right (over Pip .58 to .63, over the mushroom .62 to .69); then clean. The two marks are `A_` and `B_` in `shots.py`. Pip is seen from behind |
| `blades` | low and slow through the grass, from the edge of a small path; a Thornbug, half hidden, trots off to the left until .45; from .75 the camera lifts and the hill opens. At twice this speed the blades at the lens flickered five times a second over more than a quarter of the picture; now three at most, measured with the studio's own check |
| `tower` | sails before the wall 0 to .4; their shadow crosses it 0 to .4 and again .5 to .7; from .6 the camera is close at the edge, stones against the sky |
| `hairs` | an ear flicks at .34; his eyes come to us .58 to .66 and his head follows by .70; the scarf comes in from .64. The windmill is mirrored in his eyes and nose, best from .7 |
| `paper` | 0 to .2 over the real forest; .2 to .4 over the edge and down, with a bend to the left between two pines (straight on, a branch whips across the lens); .4 to 1 round the oak. Its photograph changes at .487, .694 and .853 (pictures 113, 161, 198), a hard change as in the game; from .88 on the camera slows, so that the next change is never reached |
| `close` | behind Pip, looking out; an ear at .16; backwards and up; a sail comes in at .4, the mill at .5; the whole valley from .75. Upper third at the end: a narrow strip of sky, the sun, pale mountains and hills in haze |

## Speed and quiet

Seconds of three processors for one picture of 1920 x 1080, measured once in the middle of each shot (the work of all threads divided by three, on a busy machine):

| dawn | whoNow | follow cartoon / real | noise raw / sweep / clean | blades | tower | hairs | paper | close |
|---|---|---|---|---|---|---|---|---|
| 11.3 | 11.5 | 15.4 / 17.7 | 13 / 26 / 14 | 13.3 | 5.9 | 17.8 | 7.5 | 9.0 |

The aim was 6 to 12. `follow`, `noise`, `blades` and `hairs` are slower. All nine shots are 2,082 pictures: reckon with about 7 hours on three free processors.

Drawn at 1920 x 1080 before the last repairs (grass on the banks, rims, no blinks, gleam, smaller lens and shorter shutter): 30 neighbouring pictures of `blades` and `hairs`, 8 of each other shot, 4 stills of each. In these runs, after following the movement, half of all dots differ by 0 to 2 of 255 from the picture before. Dots that differ by more than 25: dawn 0.4 in a hundred, whoNow 0.4, follow 0.7, close 0.6, hairs 1.1, tower 1.5, paper 2.0, blades 4.4 (grass flying past the lens). The brightness of the whole picture wanders by at most 2.4 of 255 (blades), elsewhere below 0.7. No sudden change over a quarter of the picture. The raw part of `noise` was measured again with the final code, on two neighbouring pictures: because the dice are new each time, 50 dots in a hundred differ by more than 25, but the brightness of the whole picture stays the same to 0.1 of 255.
**Not proven:** the rest of the film. With nearly the final code about twenty small pictures of each shot were looked at; the sweep in `noise` and the jumps of the oak's photograph were seen as single pictures only. Run `python3 test --film ../out/film` over the finished shots. Building everything from an empty folder was not tried again at the end either.

## What was bent

- **Added, not in the game:** leaves are three for each of the game's, smaller, with an outline; the tip of the pines; grass outside the cliffs round the oak (`paper`, 46,674 clumps, not counted above); pebbles; floating seeds (those nearer to the lens than 140 times their own size are left out, they would be pale discs); grass on the steep banks of the mill's hill; a round place of flagstones instead of the game's square tiles; bevels and grain on wood; real blades and bulrushes where the game has cut-out cards for reeds.
- **Left out:** coins, star, speech bubbles, gate, sounds, butterflies.
- **Pip:** the painted eyes, nose and mouth of the light model were replaced by real ones in the same places: a clear dome over a ball, a dark rim round it that runs back into his head, lids, a nose, a mouth line, brows as in the paintings. He never blinks: the lids stay open. The two white glints in each eye are painted, as in his pictures; the windmill, trees and stones in the eye are real mirror images. Hair length and combing are new.
- The grass where he stands (and just before the lens in `blades`) is pressed down.
- Far leaves and needles are lit a little more evenly than near ones, or they would sparkle.
- The water of far lakes mirrors up to twice as much as real water. The sun has a size of 1 to 2 degrees in the sky, more than the real one, for softer edges.
- Different hours of the day; the sun does not move within a shot. Sky and mountains are paintings, tinted for the hour.
- Bounces after the second are guessed. Water throws no moving light except a simple pattern on its bed.
- `follow`: the cartoon Pip is drawn without any of this light, in two flat tones, as in 2002. He sends out just the light that the photograph turns into the colours he had there (`unfilm` in `engine/surf.h`): his cream comes out the same, his orange as 249,146,78 instead of 250,134,34, a little paler. The ring throws light on the ground and on the part of him that has changed.
- `noise`: the first part is one path a dot at 1920 x 1080, exactly as it comes out, only made as bright as the clean picture. **Behind the edge stands the clean picture of the same moment, but it is not that very grain cleaned:** it is what this engine draws for every other shot, from more light (3 looks a dot and 2 bounced paths for each dot of the small picture), with the mist worked out in its grid of boxes. Both are real outputs of the engine. Do not say that the network made the right side out of the left side alone.

## What a narrator may say

- The meadow holds 2,896,446 blades of grass, and here all of them stand there, in every picture. (The game's own. The 74,774 added on the banks are not in this number.)
- 675 trees stand in the valley, each with every leaf: more than 31 million leaves and needles.
- Pip wears 300,000 hairs. Each one follows the skin it grows from.
- His scarf is knitted from about 4,000 strands of yarn.
- The tower alone is 4,190,208 triangles. Its stones really stick out: 42 millimetres between the deepest joint and the highest stone, at one height. (1 unit of the game taken as 1 metre)
- Written out, the valley would be 3.6 billion triangles. 38 million are held in memory; the rest are copies.
- One path of light for each dot gives this: grain. Two million dots, two million paths.
- Follow a few more, let a trained network clean what is left, and the wood stands there.
- Light is followed from thing to thing: from the sun to the grass, from the grass to his chin, from there to us.
- You can see the windmill in his eyes. Nobody painted it there.
- Bounced light is worked out on a picture of 960 by 540 dots and built up to 1920 by 1080.
- A game that runs at 60 pictures a second has a sixtieth of a second for each. These took between 6 and 27 seconds.
- Beyond the cliffs stand 392 trees that are flat: 2 triangles each, and 8 photographs of each kind of tree. The trick of 1993, still in use today.
- Walk round one, and it turns with you; every 45 degrees it changes its photograph.

Do not say: that this runs in real time (a picture takes 6 to 27 seconds), that games have three million hairs or a billion triangles on screen at once, or that every leaf is the game's own.
