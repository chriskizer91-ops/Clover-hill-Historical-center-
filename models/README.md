# The models of Clover Hill

Ordinary 3D files (GLB) of Pip, the Thornbug, the windmill and the rocks, taken straight out of the game. Colours, skeletons and movements are inside each file, so one file is all you need.

![All ten models](preview.jpg)

| File | What it is | Triangles | Movements inside |
|---|---|---|---|
| `pip-modern.glb` | Pip from the hilltop: sculpted, 24 bones | 30,000 | Stand, Walk, Run, Jump |
| `pip-facets.glb` | Pip from the cartoon coast: flat facets, drawn eyes, 24 bones | 3,262 | Stand, Walk, Run, Jump |
| `pip-blocks.glb` | Pip from the PS1 creek: built of blocks | 35,304 in four poses | Stand, Run, Jump |
| `thornbug-modern.glb` | The hilltop Thornbug with its varnished shell, 13 bones | 10,000 | Trot, Stand |
| `thornbug-facets.glb` | The faceted Thornbug, 13 bones | 1,720 | Trot, Stand |
| `thornbug-blocks.glb` | The block Thornbug | 14,356 in two poses | Walk |
| `windmill.glb` | The windmill. The part called *Sails* turns on its own | 11,416 | Turn |
| `rock-a.glb`, `rock-b.glb`, `rock-c.glb` | The three sculpted rocks | 2,048 each | none |

## Opening them

- **Blender:** File, Import, glTF 2.0. All ten were opened in Blender 5.3.1.
- **Godot, Unity, Unreal:** put the file into the project. Unity needs its free glTFast package. (Not tried here yet.)
- **Phone or web page:** any viewer for GLB files.

One unit is one metre. Pip is 1.38 m tall. Everybody looks along +Z and stands on the ground. Movements run on the spot: your game moves the character. At full speed Pip covers 6.4 m a second in *Run* and 1.9 m a second in *Walk*. Sink the rocks into the ground a little: they are open underneath.

The block models are flip books, as in the game: every pose is a model of its own, and only one at a time has a size.

## What only the game can do

- **Fur.** In the game the hilltop Pip wears seven see-through layers of hair, drawn by the game's own code. A GLB file cannot carry that, so here he looks more like a clay figure.
- **Cartoon shading and the ink line** of the coast are drawn by the game too. The facets, colours and eyes are here.

Two things were changed on purpose: the skin of `pip-modern` is sewn together where its picture is cut (in the game the fur hides small gaps there), and the loose end of both scarves lifts off the belly instead of sinking into it.

## Making them again

```
node tools/models/take_out.js /tmp/parts               opens the game and takes the models out
python3 tools/models/make_glb.py /tmp/parts models     writes the files
```

Needs node with Playwright, and Python with numpy, scipy and Pillow.
