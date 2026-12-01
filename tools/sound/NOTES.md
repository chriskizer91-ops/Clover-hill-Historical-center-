# Clover Hill sounds — working notes

Task: make the sound set + listening page. Do NOT touch /home/claude/clover/index.html (other agent editing). Don't publish. Port 8790 for testing (not 8765).

## Plan
- Generator script: /home/claude/clover/sounds/src/make_sounds.py (numpy/scipy synth -> wav in src/wav -> ffmpeg mp3 (+ogg for loops)).
- Naming: z1_coin.mp3, z2_step_wood_1.mp3, gate_1_pic_to_voxel.mp3, amb_z1_meadow.ogg/.mp3, spot_torch.ogg/.mp3 ...
- Era styles: z1 pulse/triangle chip tones 32k-ish; z2 rendered then down to 22050 + 12-bit-ish + PS1-style metallic reverb; z3 plucks/marimba/glock bouncy; z4 layered natural foley, stereo.
- Loops: events placed circularly (wrap), noise beds crossfaded -> seamless. ogg for loops (gapless), mp3 too.
- Loudness: K-weighted max 100ms RMS; effects ~-14, steps/tip ~-21, ambience ~-26 integrated.
- Page: index.html, cards, thumbs up/redo with localStorage, copy summary. Test w/ puppeteer-core at 412x915 on port 8790.

## Progress
- (update below)
- src/lib.py (synth), src/out.py (normalise+save -> src/wav + src/registry.json), src/check.py (sheets in src/check/). Run each zone: `cd src && python3 z1.py` etc.
- z1 done (9 files), z2 done (15 files, 22050 Hz stereo, ADPCM + SPU-ish reverb). Next: z3, z4, gates/ui, amb, spots, encode, page.
- coordinator: use What the Water Brings (/home/claude/chriskizer91-ops/what-the-water-brings, read-only) src/25_nature.js recipes for ambience/spots (z4 birds/stream/wind, z2 creek/crickets/frogs); credit line on page; optional 'Music you already have' section with its music/ tracks; ignore voice/; don't edit that repo.
- z3 done (13), z4 done (16). nature.py = Python port of WtWB recipes. Next: gates_ui.py, amb.py, spots.py
- amb.py done (4 amb + 7 spots). Fixed modal click-on-onset (random phase) globally -> rerender all. Next: encode.py, page
- encode.py done (5.0MB sounds mp3+ogg, music previews 2.8MB in sounds/music). build_page.py + page_template.html -> index.html. Next: puppeteer test (test_page.js) port 8790
- DONE: page tested headless 412x915: 84 audio files decode, no 404s, console clean, loops decode to exact length (gapless), Keep/Redo persists, copy summary works. page.png saved.
- Sizes: mp3 ~3.3MB, ogg (loops) ~1.7MB, music previews 2.8MB. src/ holds generator + wav masters (not needed by game).
