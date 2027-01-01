# Brief: build one Space Scuffle unit as a 3D model with the unitkit

Goal: `~/scratch/blender/<slug>/unit.py`, a fully procedural Blender 5.3 model of the unit (rigged, painted by
projection of Flow paint-overs, with a movement clip, an attack clip and a glowing strike effect), plus its
rendered outputs. The owner accepted eight units made this way (see the other directories) and wants the same for this unit.

Read first: `~/scratch/blender/kit/README.md` (commands, conventions, lessons), then
`~/scratch/blender/razor_mantis/unit.py` as the example, then the parts of `kit/unitkit.py` you use. Look at the
mantis results (`razor_mantis/sheet.jpg`, `strip_Attack_game.jpg`, `strip_Walk_side.jpg` if present) for the bar.
The unit's picture in the game is `/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png`.

Steps
1. Look at the keyframe. Write a stub `unit.py` (UNIT with slug, keyframe, describe, paint_style; build = one
   blob) and run `unit.sh <slug> jobs`, then `flow.sh <slug> sheets` in the background while you plan the model.
2. Model it: recognisable silhouette and proportions first, then the detail that makes it this unit. Expect
   8k to 25k vertices and 20 to 40 bones. Iterate with `nopaint stills quick` and compare with the keyframe
   (`cmp_keyframe.jpg`) until the unpainted model already reads as the unit from the game camera.
3. `refviews`, look at `paint/refs.jpg`, `flow.sh <slug> paint`, look at every result, `bake stills`, look at
   `sheet.jpg`. Fix what looks wrong (one more paint round at most).
4. Movement clip named `Walk` (looping, in place, with `travel`), attack clip named `Attack` (non-looping,
   about 1 second at 24 fps, ends in the rest pose), and `UNIT['fx']` for the strike. Morphing or stretching the
   attacking parts is fine. Preview with `clip=Walk fast` and `clip=Attack fast`, look at the strips, fix, repeat; then render both
   clips at full quality (one background command per clip) and look at all four strips.
5. `glb`. Then report.

Rules
- Work only inside `~/scratch/blender/<slug>/`. Do not change anything in `/home/cl/projects/space-scuffle`
  (read-only reference; never read its `.env` files or its `tmp/` directory) or in other units' directories.
- Flow only through `kit/flow.sh` (it serialises the one browser tab). Images only unless your task text asks for a Flow video (the owner allows it since 2027-01-01), never
  `omni_api.py` (costs money; the owner allows it only for what the Flow page cannot do, and only the task text can ask for it). Never enter credentials. If Flow is signed out or out of credits, stop using Flow,
  finish the unit unpainted (`nopaint`) and say so. At most 3 attempts per picture.
- The machine is shared: one Blender at a time per agent, no extra render threads, no GPU.
- No faked results: if a step failed or was skipped, the report says so. Judge by looking at the pictures you
  render, not by the absence of errors.
- Do the work yourself; start no subagents.

Report (final message, plain text, at most 25 lines): what the model consists of (vertices, bones), per step
what worked and what did not, silhouette overlaps of the bake, what you saw in the strips, known flaws, any kit
bug you fixed, and the list of output files.
