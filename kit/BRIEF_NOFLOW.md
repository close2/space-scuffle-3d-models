# Addendum to BRIEF.md while Flow is at its usage limit (2026-12-26)

Follow `BRIEF.md` and `README.md`, with these changes:

- **No Flow at all.** Do not call `flow.sh`. There are no model sheets and no paint-overs: model from the keyframe
  picture alone (`/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png`; `<slug>_walk.png` and other
  `<slug>*` pictures there show more angles or states) and pass `nopaint` to every `unit.sh` command.
- **Vertex colours carry the look for now.** Colour every part as in the keyframe (use `color=fn(t, th, co)` for
  gradients, stripes, plates and spots), because the unit is shown unpainted until Flow is back.
- Still run `nopaint refviews` once the model is final and look at `paint/refs.jpg`, so painting can follow later
  without you. Do not run `bake`.
- **Clips: fast previews only** (`nopaint clip=Walk fast`, `nopaint clip=Attack fast`, or `Idle`/`Hatch`). Do not
  render at full quality; that happens after painting. Iterate on the strips until the motion is right.
- Finish with `nopaint stills` (all five views) and `nopaint glb`.
- The unit's name, faction, weapon and description: search the slug in
  `/home/cl/projects/space-scuffle/assets/catalog/` (read-only). The keyframe wins where they disagree.
- Report as in BRIEF.md, and say plainly that the unit is unpainted and its clips are previews.
