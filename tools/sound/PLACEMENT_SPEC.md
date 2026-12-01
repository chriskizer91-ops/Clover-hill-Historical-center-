# Sound placement spec: Christopher's decisions (Nov 30, 2026, 10:11)

- **All 70 sounds approved** as they are on the "Clover Hill Sounds" listening page (/home/claude/clover/sounds/).
- **Footsteps:** very quiet in every zone, on every surface. Subtle, real-sounding steps, and one of the quietest things in the mix.
- **Music:** he picked one track, "Unhurried Exploration". Use the full original from /home/claude/chriskizer91-ops/what-the-water-brings/music/unhurried-exploration.mp3 (1.9 MB), not the 60-second preview, looping seamlessly through the whole game.
  - Six volume settings. Level 6 sits on par with the zone ambience/environment sounds; level 1 is 1/6 of level 6's volume, quiet but audible.
  - Levels 2–5 step evenly in loudness between them (even dB steps, about 3.1 dB each, so every tap sounds like the same-sized change).
  - The game starts at level 1.
  - Plus an "off" position after 6, mentioned to Christopher as easy to remove.
  - Remember the setting with localStorage (wrapped in try/catch).
  - The control must be one small, uncluttered button. He dislikes a crowded screen.
- Audio may only start after the Play tap.
