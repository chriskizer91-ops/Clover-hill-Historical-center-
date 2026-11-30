# Clover Hill zone 4 rebuild: report (not published)

Game: /home/claude/clover/index.html (379 KB, was 312 KB). Test copy test/index.html matches it. Backup of the published version: index.v7.html. Build: work4/build.py (starts from work4/index.base.html = the published file, adds work4/src/*.js). Zones 1-3 code untouched apart from small shared hooks (listed at the end).

## 1. Layout (map: final4/zone4_map.png)
Zone 4 is now a valley about 150 x 150 (was 80 x 76, so 3.7x the area), ringed by cliffs.
- Main route: gate -> meadow path -> stone bridge over the stream -> switchback path up the windmill hill -> summit plaza. The star now floats on the plaza by the windmill and ends the level.
- Side areas: A meadow; B rock-stair outcrop (5 stacked-rock platforms); C lake with stepping stones to an island; D ruins (block -> pillar -> pillar -> lintel climb); E old forest with a ravine, fallen logs to walk, a bounce mushroom; F waterfall with a 10-step rock stair up the cliff and a spot behind the falls; G tarn above the falls; H windmill hill; I lookout crag at the end of the east ridge; J north-slope birches.
- Boundaries: cliffs all round (too steep to climb) plus a hard backstop; BOUNDS and the z-limit extended. Deep lake/tarn water puts Pip back on the last dry spot; streams and the pool can be waded.

## 2. Modern tricks and where
- LOD chain: every tree, rock, fern, bush, flower and grass clump swaps by distance (trees: every leaf -> 1/8 of the leaves -> picture). Tip at the first oak on the path.
- Impostors: far trees are flat pictures taken from 8 sides at load, lit by the same sun (zone 1's trick). Tip on the hill path. Picture: trick_impostor_sheet.jpg.
- Grass: 2.9 million real blades held, in wind; density set by the triangle budget. Tip past the first bend.
- Sun shafts: stepped through the shadow picture per pixel (true light beams through trees). Tip on the forest path. trick_rays_off_on.jpg.
- Ambient occlusion from pixel depth. Tip at the ruins. trick_ao_off_on.jpg.
- Depth of field on the far distance + height fog (mist pools low, warms toward the sun). Tip at the crag. trick_dof_off_on.jpg, trick_height_fog.jpg.
- Real reflection: the lake draws the valley a second time upside down; the stream/falls use the 6-sided snapshot (tip says so honestly). trick_reflection.jpg.
- Shadows: the 2048 shadow picture now follows Pip (about 3.5 cm per pixel), with cheap stand-in shapes casting; far ground uses baked tree shade. Pip casts his real shadow.
- Bloom / HDR / ACES kept; tip on the hill shoulder.
- Hero models (his standing rule): windmill sculpted in code at 9.1 million triangles (every stone, every shingle, door from his door picture), baked to colour + normal + AO maps, worn by an 11,416-triangle game model; three rocks sculpted at 2.1 million each -> about 2,000; ruin wall and column patches 1 million each. Painted from tex_stone_side, tex_stone_top, tex_planks, tex_cliff, tex_grass, sw_door, sw_roof, sw_rock, sw_cream. Sculpt code: work4/sculpt/. Proof: sculpt_vs_game_windmill.jpg, sculpt_vs_game_rocks.jpg.
- 12 new tip bubbles in the game's voice.

## 3. Triangles (software renderer here, so these are counts, not fps)
- Held in zone 4 at full detail: 22.8 million (2.9 million grass blades, 675 trees of 7-19 thousand each, plus ferns, rocks, ground).
- Drawn per frame, shadow and mirror passes included, 144 views (18 places x 8 directions): min 423,076 (facing the gate wall), average 1,415,155, median 1,532,524, max 1,609,666. None over 1.7 million; 108 of 144 between 1.4 and 1.7 million.
- Draw calls: min 83, average 186, max 364.
- A budget solver aims at 1.58 million every frame; pixel ratio cap 1.75, shadow map 2048, frame-time safety net unchanged.

## 5. Assets and load
New files in assets/sw/ (5.6 MB total): z4_mill_c/n/o.jpg (0.98 / 1.33 / 0.80 MB), z4_rock_c/n/o.jpg (0.70 / 1.28 / 0.65 MB), z4_mesh.png (77 KB). His original pictures untouched. Everything else is generated in code.
Load in this sandbox (software rendering): 5.9 s before -> 8.4 s after (zone 4 build about 1.2 s of that).

## 6. Totals and checks
- Coins: 167 in the game (zone 4 has 70; it had 6). Thornbugs: 5 in zone 4. HIDE_SPOTS: 12 new (numbers 25-36), nothing placed.
- Full playthrough with real controls on the final build: all three gates and Pip's transformations, 167 / 167 coins, star, end card shown, console clean, the unstick system was never needed.
- Also checked: view from zone 3 through the gate and from far (362k / 144k triangles), ?nohdr fallback draws correctly, console clean on every run.

## Unresolved / honest notes
- Not tested on a real Pixel 7a; only triangle and draw-call counts here.
- Not re-run after the rebuild: landscape, desktop, ?ldr/?nomsaa fallbacks (work3/robust.js).
- Zone 3 seen from zone 4: hidden once Pip is more than 78 steps up the valley (saves about 300 draw calls); a band of mist stands where the sea is. Zone 1 is hidden while in zone 4.
- Zone 2's far-away PS1 stand-in still shows the old small hill and windmill spot (kept so zone 2 is unchanged).
- Sun lowered a little (for longer shadows and shafts); Pip looks right in all shots.
- In thick forest the camera often sits inside leaves; near leaves dissolve with a visible speckle. Pines look rough from inside.
- The door's stone surround has a ragged dark edge (from the ink line of his door picture).
- The LOD three-in-a-row picture failed to crop and was not made.
- Speed-running past tips drops some (they come back if you return), as in earlier zones.
- Shared hooks changed: blocked() accepts a wall function; FOGA writes depth only in zone 4; lights() centre; render()/update() call Z4; snapEnv; BOUNDS; star height; zone 4 intro and end-card line.
