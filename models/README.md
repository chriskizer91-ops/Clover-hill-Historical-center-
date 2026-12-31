# The models of Clover Hill

Ordinary 3D files (GLB) of Pip, the Thornbug, the windmill and the rocks, taken straight out of the game. Everything a model has (colours, skeleton, movements) is inside its one file.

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

- **Blender:** File, Import, glTF 2.0. All ten were opened in Blender 5.3.1. Only one movement plays after the import: click the skeleton, open the Action Editor and pick Run, Walk or Jump from the list. (In `pip-blocks`, do this for each of the four poses.)
- **Godot, Unity, Unreal:** put the file into the project. Unity needs its free glTFast package. (Not tried here yet.)
- **Phone or web page:** any viewer for GLB files.

One unit is one metre. Pip is 1.38 m tall (the block Pip 1.24 m). Everybody looks along +Z and stands on the ground.

Movements run on the spot: your game moves the character. In the game Pip runs 6.4 m a second and the Thornbug trots 1.6. The *Walk* is the game's own slow run, made for about 1.9 m a second. At these speeds the feet slide a little, as in the game; slower looks more planted. Pip's jump is 1.8 m high and lasts 0.78 seconds; in the two Pips with a skeleton the rest of the clip is the landing.

Put the rocks at height 0: they already reach 38 to 50 cm into the ground, which hides their jagged lower rim. They are closed underneath. The windmill has no floor.

The block models are flip books, as in the game: every pose is a model of its own, and only one at a time has a size.

## What only the game can do

- **Fur.** In the game the hilltop Pip wears seven see-through layers of hair, drawn by the game's own code. A GLB file cannot carry that, so here he looks more like a clay figure.
- **Cartoon shading and the ink line** of the coast are drawn by the game too. The facets, colours and eyes are here.
- **Blinking** and changing eyes on the coast: the files carry one drawing of the eyes.

Changed on purpose, compared with the game:

- The skin of `pip-modern` is sewn together where its picture is cut. In the game the fur hides small gaps there.
- The loose end of the scarf lifts off the belly instead of sinking into it.
- Pip's knees bend while a leg swings forward. In the game they bend while it goes back.
- His boots stay on top of the floor.

## Making them again

```
node tools/models/take_out.js /tmp/parts               opens the game and takes the models out
python3 tools/models/make_glb.py /tmp/parts models     writes the files
```

Needs node with Playwright, and Python with numpy, scipy and Pillow. The first run fetches three.js from the internet.
