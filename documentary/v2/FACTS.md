# Where every sentence comes from (version 2)

Checked in two steps on 31 December 2026: the makers of the four engines wrote down their sources in each `SPEC.md`, then four independent readers tried to prove words, notes and pictures wrong. Their corrections are in the final script. "Engine" means: counted in our own code or by its `test`.

| Line | Sentence | Why it holds |
|---|---|---|
| 03 | Walls first, in upright strips, then the ground, line by line, last everything that lives here | `R_RenderPlayerView` in [DOOM's r_main.c](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/r_main.c): walls, then `R_DrawPlanes`, then `R_DrawMasked`; John Carmack's [README](https://github.com/id-Software/DOOM/blob/master/README.TXT) says the same. The sky is painted together with the ground. The engine logs this order |
| 04 | The trees are paper; let go, and they turn to face you | DOOM's sprites always face the viewer. DOOM could not hold one still: here the held trees are see-through walls (`y1993/SPEC.md`) |
| 05 | Five drawings, three of them mirrored, make eight sides | [r_things.c](https://github.com/id-Software/DOOM/blob/master/linuxdoom-1.10/r_things.c) takes two views from one drawing, the second one flipped |
| 06 | 256 colours; far away is simply a darker one | A table swaps each colour for a darker one of the same 256, 32 steps (`NUMCOLORMAPS`, r_main.h). A VGA card keeps 6 bits a colour ([i_video.c of Chocolate Doom](https://github.com/chocolate-doom/chocolate-doom/blob/master/src/i_video.c)); our palette does too |
| 07 | Two years later, the PlayStation; 595 triangles, 19 stiff pieces | North America 9 September 1995, Europe 29 September 1995; Japan had it on 3 December 1994, so never say "launched in 1995" without a place. Triangles and pieces: engine |
| 08 | The machine keeps no record of near and far | The picture memory holds only colours ([psx-spx](https://github.com/psx-spx/psx-spx.github.io)). The game sorts and sends the far things first. Never say that the machine sorts |
| 09 | Every corner on a whole dot; the drawing chip is never told how far away the planks are | psx-spx. Say "the drawing chip": the other chip does work out distances |
| 10 | Firelight painted onto the rock, long before | One stored colour on each corner of the rock. Pip himself is lit as he walks, so never say that nothing in the cave is lit |
| 11 | By 2002 machines could do far more, some worlds chose to look drawn by hand | Jet Set Radio 2000, Jet Set Radio Future and Sly Cooper 2002, The Wind Waker December 2002 in Japan |
| 12 | The light on him has two tones; the line around him is a second Pip | Engine. The Wind Waker looked its light up the same way but had **no** ink lines: never say it did |
| 13 | A net of four thousand points, four waves | 4,225 points, 4 waves: engine. The Wind Waker's sea has the same size and number of waves ([d_a_sea.cpp](https://github.com/zeldaret/tww/blob/main/src/d/actor/d_a_sea.cpp)) |
| 14 | One skin over his bones, eyes swapped | 24 bones, 23 of them move skin, 8 drawings of the eyes: engine |
| 15 | The machine follows light, ray after ray, searching for the sun | Paths start at the eye and ask for the sun at every surface, as in [Quake II RTX](https://github.com/NVIDIA/Q2RTX) |
| 16 | One ray for every dot, a storm of grain; a few more, and a trained network guesses the rest | Both halves are real pictures of the engine. The clean one is made of more light (3 looks a dot, 2 bounced paths for every small dot) and cleaned by [Open Image Denoise](https://github.com/RenderKit/oidn). Never say the network made it from the grainy one alone |
| 17 | Every blade is really there, nearly three million | 2,896,446 in the places the game gives them, all standing for every picture, plus more on the steep banks. Games of today thin them out with distance, and these pictures took about ten seconds each: the card says so |
| 18, 19 | Stones stand out; every hair is a hair | The edge of the tower goes in and out by 42 mm; 300,000 hairs of fur are real curves: engine |
| 20, 21 | The far trees are paper, the oldest trick never died out | 392 trees of 2 triangles, 8 photographs of each kind, as in the game. Today's games still use such flat trees far away |

The sounds: DOOM's effects were 8 bits at 11,025 samples a second; the PlayStation stored sound as 4-bit ADPCM ([psx-spx](https://github.com/psx-spx/psx-spx.github.io)); the GameCube played at 32 or 48 kHz.
