# Paint pass for a unit that was built unpainted

The unit in `~/scratch/blender/<slug>/` was built while Flow was at its usage limit (`BRIEF_NOFLOW.md`): its model,
rig and clips are finished, but it has vertex colours only and its clip videos are fast previews. Your job is the
paint pass, not a rebuild. Read `kit/README.md` first (commands, the paint and bake lessons), then the unit's
`unit.py`, `sheet.jpg`, `cmp_keyframe.jpg` and `paint/refs.jpg`.

Steps
1. Make sure `UNIT` has `describe` and `paint_style` (see `razor_mantis/unit.py`); they go into the paint prompts.
   Run `kit/unit.sh <slug> refviews` (without `nopaint`) and look at `paint/refs.jpg`.
2. `kit/flow.sh <slug> paint`. Only one Flow job runs on the machine at a time and other agents queue for it, so
   start it as a background command with a long timeout and wait for it; do not start a second one. Look at
   every `flow/paint_*.png`.
3. `kit/unit.sh <slug> bake stills`. Note the "silhouette overlap" printed per view. Under about 0.9 Flow redrew
   the view: look at `paint/fit_<view>.jpg`, delete that picture and rerun it once, or leave it out of the bake.
   Look at `sheet.jpg` and `cmp_keyframe.jpg`. The painted unit must look better than the unpainted one from the
   game camera; if a view smears or misplaces detail, drop that view. One more paint round at most, at most 3
   attempts per picture.
4. Small fixes only: vertex colours of parts no view sees, so they match the paint; emissive parts that must stay
   constant (`color` with `emit`). Do not remodel and do not change the animation.
5. Render every clip the unit has at full quality (no `fast`, no `nopaint`), one background command per clip, and
   look at all strips. Then `kit/unit.sh <slug> stills` if anything changed after the bake, and last `kit/unit.sh
   <slug> glb`.

If Flow fails
- A single `no new image after 400 s` or a picture of another unit (the known name shift) is an ordinary Flow
  hiccup: delete the wrong picture and rerun that one view (at most 3 attempts per picture).
- `Flow usage limit reached`, signed out, or two timeouts in a row: stop using Flow at once and do not retry.
- If fewer than two usable paint views exist, leave the unit exactly as it was: do not bake, and restore the
  unpainted outputs with `nopaint stills` and `nopaint glb` if you changed them. Say so in the report.

Rules: as in `BRIEF.md`. Work only inside the unit's directory, Flow only through `kit/flow.sh`, images only, never
`omni_api.py`, never enter credentials, one Blender at a time, no subagents, no git, do not change the kit (report
kit bugs instead).

Report (at most 20 lines): which paint views were used and their overlaps, what the painted sheet looks like
against the keyframe, which clips were rendered at full quality, known flaws, and whether the `.glb` was exported
last.
