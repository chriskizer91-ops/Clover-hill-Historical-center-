# Clover Hill, drawn by four ages of machine

The second version of the film. The first one filmed the game itself, which is a modern page dressed up as four ages. This one draws the same valley with four small machines of its own, and each keeps to the real limits of its age:

| Folder | Age | What it obeys |
|---|---|---|
| `y1993` | the PC in the year of DOOM | 320 x 200 dots, 256 colours of a VGA card, walls in upright strips, floors in level lines, 128 cut-outs at most, no looking up or down. The meadow is a real DOOM file: DOOM's own program draws it the same |
| `y1995` | the first PlayStation | 320 x 240, whole-dot corners, pictures stretched without depth, painted from far to near, 1 MB for all pictures, light stored on the corners. Pip is a puppet of 595 triangles in 19 pieces |
| `y2002` | the GameCube years | 640 x 480, light at the corners looked up on a strip of paint, ink lines from a black copy turned inside out, a sea of 65 x 65 points and four waves, eyes that are swapped |
| `now` | today | light followed ray by ray (built on the light painter of Digital Studio: Embree and Open Image Denoise), 2,896,446 blades of grass, every leaf, stone and hair real, and flat trees on the horizon |

Same paintings, same valley, same Pip. The game is not changed. What each age can and cannot do, with sources, and what was bent for the film stands in each folder's `SPEC.md`.

## Making it again

```
node shared/export.js                          Pip and his movements out of the game (once)
python3 cut/voice.py take.mp3 "[...]"          cuts a reading of script.json into its lines -> voice/
python3 cut/timeline.py                        lengths of all shots from the voice -> plan.json
cd y1993 && ./draw --plan ../plan.json --shot all --out ../out/film         seconds
cd y1995 && ./draw --plan ../plan.json --out ../out/film                    a minute or two
cd y2002 && ./draw --plan ../plan.json --shot drawn --out ../out/film       one shot at a time, a minute each
now/all.sh                                     the nine shots of today: about six hours, can be stopped and started
python3 cut/sound.py                           the sound
python3 cut/cut.py film.mp4                    the film
```

`cut/moments.py` shows the picture that stands on the screen at every phrase. Films, drawings and recordings stay out of git. The film was drawn before Pip's knees were put right in the game (31 December 2026): a new `node shared/export.js` brings the better run.

- The words: `script.json`. The notes in the notebook: `cut/notes.json`.
- The sound ages with the picture: 11,025 samples of 8 bits in 1993, 4-bit ADPCM in 1995, 32 kHz in 2002, untouched today. The narrator is never touched.
- The narrator is an AI voice from ElevenLabs ("David"). It is not a real person and is not presented as one.
- Everything was checked by four independent readers against released source code and documentation before the last drawing.
