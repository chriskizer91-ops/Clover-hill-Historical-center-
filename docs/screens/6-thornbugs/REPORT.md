# Thornbug models - progress notes
- [start] backed up index.html -> index.v8.html (378932 bytes)
## Plan (written before building)
- Work folder: /home/claude/clover/bugwork (Python sculpt/bake, JS snippets, test scripts)
- Coordinates: feet y=0, faces +z, bug's left = +x (same as Pip). ~0.66 m tall, ~0.72 wide, ~0.78 long.
- Zone 2 (EN zone idx 1): voxBug() in index.html, copied from voxModel, carves normalized bug pictures; InstancedMesh per walk frame; per-bug ps1 material with own uAmb/uSun set like PIPL.
- Zone 3 (idx 2): bug3 faceted mesh from Python (decimated, face colours from pictures), skinned to 13-bone rig, toon + pipInk ink, drawn-eye decal with 4x2 face sheet.
- Zone 4 (idx 3): sculpt SDF (bsdf.py) -> MC hi (>=1M) -> low ~10k + xatlas -> bake colour/normal/ORM; MeshPhysical clearcoat with m4 hooks; castShadow; counted in Z4.pre fixed budget.
- Files: assets/sw/bug_mesh.png (data), bug4_c/n/o.jpg
- [build] bugwork/build_bug.py builds index.html from index.v8.html + bugwork/bug.js; assets written: bug_mesh.png, bug4_{color,normal,orm}.jpg
- [status 1] All three models load and show in game, console clean. Sculpt 1,945,023 tris; zone 4 game model 10,000 tris, 13 bones; zone 3 1,600 facets; zone 2 voxel 24 rows.
- Test tools: bugwork/bugview.js (posed shots), bugwork/stomp.js (stomp frames), bugwork/probe.js. Note EN[7] (zone 3) already walks at y=-3.4 in v8 too (pre-existing, not changed).
- Fixed: realBurst recursion (updateBugFX(0) inside burst) -> removed.
- [status 2] stomp effects verified per zone (/tmp/st); walk cycle verified z3/z4. Playthrough script: bugwork/play5.js (play4 + one real-controls stomp per zone)
- [status 3] playthrough 1: 167/167, end card, console clean, stomps z1/z3/z4 ok; z2 skipped by a filter bug in play5 (fixed). Tip texts reworded.
- [status 4] scale 1.2 applied; fallback test OK (test/fb without bug_mesh.png -> zones 3/4 billboards, zone 2 voxel). stats4.js running -> bugwork/stats4.log
- [status 5] final_bug/sculpt_vs_game.jpg written. Stomp strips recaptured for z2/z3 (/tmp/st). Zone 3 thump no longer blooms flowers (own puff ring).
- Counts: voxel bug 7,252 voxels, 2,052 surface cubes drawn = 24,624 tris; cel bug 1,600 facets (+1,600 ink, +132 eye patch = 3,332); real bug 10,000 tris, 13 bones, sculpt 1,945,023.
- TODO left: stats4 (running), recapture comparison + z4 stomp after scale 1.2, final playthrough play5.js.
- [status 6] comparison image final_bug/four_thornbugs_front_and_34.jpg; z4 dust now soft; shard colour darkened. stats4 restarted with protocolTimeout 0 (first run died at 15 spots from a CDP timeout).
- [status 7] FINAL playthrough (bugwork/play5b.log): stomps z1-z4 all ok, 167/167, end card, unstick 0, console clean.
## FINAL
- Zone 4 stats (184 views, 23 places x 8 directions, incl. 5 next to Thornbugs): min 446,396 / avg 1,421,381 / median 1,539,682 / max 1,628,027; 0 over 1.7M. Before (final4): min 423,076 / avg 1,415,155 / max 1,609,666.
- Files: assets/sw/bug_mesh.png 200,973; bug4_color.jpg 197,164; bug4_normal.jpg 514,010; bug4_orm.jpg 210,788 (1.12 MB total). index.html 406,808 (was 378,932). Backup index.v8.html.
- Proofs: four_thornbugs_front_and_34.jpg, stomp_effects_strip.jpg, sculpt_vs_game.jpg, playthrough_end_card.png, playthrough_log.txt, zone4_triangle_stats.txt
