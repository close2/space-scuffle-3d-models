# Brief: burrow heap rollout (units round, 2027-01-01)

Work in `/home/cl/scratch/blender`. Read `kit/BRIEF.md` and the "Checks" part of `kit/BRIEF_CLIPFIX.md` first.
Do not commit or push. Do not change kit files (`kit/symmetry.json` excepted). Nothing under
`/home/cl/projects/space-scuffle` is changed; never read, print or commit the `.env` files or the `tmp`
directory in that repository's root. No Flow, no `omni_api.py`.

## Goal
Each of your units gets the kit's second heap version for its burrowed mode, so all burrowers share one look,
and its listed clip leftovers are fixed.

## The heap
- Examples already done: `razor_mantis`, `stag_behemoth` (scaled unit), `burrow_scorpion`, `volatile_tick`;
  read their `build_burrow` and `burrowed_leave`, and the docstrings of `mound`, `clods`, `sink_pose` in
  `kit/clipkit.py`.
- In `build_burrow`: `mound(b, 'mound', C, rx, ry, h, EARTH, seed=n, rough=1.0)` (plus `k=1/scale` on a scaled
  unit) and `clods(..., rough=1.0)`. Older units build their own heap in `unit.py` (some with a second bone
  `mound2`, flank humps or a travelling wave): replace the own heap mesh by the kit's, keep the bones and the
  motion the clips need, and keep the radii and height so the bounds stay as they were.
- Run `kit/unit.sh <slug>` with no arguments (build only, seconds) and read `UNIT heap`, the vertex count and
  `UNIT bounds`. If the bounds moved, trim the radii by a few percent. If one side looks plain in a fast
  preview, try another seed.
- `BurrowedLeave`: `earth(...)` for f < 6, then `sink_pose(fk, scales, 'mound', curve([(6, 0, 's'), (22, 1, 's')], f))`.
- The body parts the artwork shows above the earth must still show; nothing else should peek out.

## Clip leftovers
`grep -n '<slug>' TODO.md` and fix what sections 5 and 6 list for your units as clip leftovers, and every FAIL
`python3 kit/glbcheck.py <slug>/<slug>.glb` prints for the file alone.

## Steps per unit
1. Copy `<slug>/<slug>.glb` to `~/scratch/tmp/<slug>_r2.glb`.
2. Change, fast previews (`kit/unit.sh <slug> clip=<Name> fast`), look at the game-view strips.
3. Full render of every changed clip: one unit per background command (a command is stopped after two hours;
   four clips take about 60 minutes). Then `kit/unit.sh <slug> glb` last; delete `*.blend1`.
4. `python3 kit/glbcheck.py <slug>/<slug>.glb ~/scratch/tmp/<slug>_r2.glb`: no FAIL for the new file; against
   the old file only the earth primitive and the clips you meant to change.
5. Look at the final `strip_Burrowed*_game.jpg` yourself against the unit's artwork.

## Report (at most 25 lines)
Per unit: what changed, checker lines, what is still weak. Say if a unit could not take the kit heap and why.
