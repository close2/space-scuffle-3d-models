# Brief: improve buildings that are already delivered (buildings improvement round)

Goal: each building named in the task has the faults listed there fixed in its `buildings/<slug>/unit.py`, with
stills, both clips, `.glb` and `overview.jpg` made again where they changed. What the task does not name stays.

Read first: `kit/BRIEF_BUILDING.md` (requirements 2 to 7 still hold), `kit/BRIEF_PAINT.md`, `kit/README.md`, the
docstring of `kit/glbcheck.py`, then the building's `unit.py`, its `cmp_keyframe.jpg`, `overview.jpg` and strips.
Artwork: `/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png` (Nocturne Coven buildings: the
picture named in the building's `unit.py`). Look at the artwork itself at full size, not only at the small
side-by-side picture, before you change anything, and say in one line per fault what you see.

## Steps, per building

1. `cp buildings/<slug>/<slug>.glb ~/scratch/tmp/<slug>_b1.glb` and `cp buildings/<slug>/cmp_keyframe.jpg
   ~/scratch/tmp/<slug>_b1_cmp.jpg` before any change.
2. Fix in `unit.py`. Preview with `kit/unit.sh buildings/<slug> stills quick` and `clip=<Name> fast`; compare
   `still_game.png` with the artwork after each change. Judge from the game camera (58 degrees): the roof and the
   side that faces the camera matter most.
3. Paint. A changed shape needs new paint where it changed: `refviews`, then `kit/flow.sh buildings/<slug> paint`
   **only if your task says you have Flow** (one job at a time, three attempts per view, never enter credentials;
   signed out or out of credits: stop painting and report it). Dark reference views are lifted by the kit
   (`lift_dark`); check `paint/refs.jpg` shows the shapes clearly. Without Flow: keep the old pictures where the
   silhouette overlap stays above 0.85, and give new faces vertex colours that match the paint.
4. After any new `bake`: re-render `stills`, `clip=Idle` and `clip=Construct` at full quality (one building per
   background command; about 20 minutes per clip, two-hour limit), then `glb` alone, then
   `python3 kit/overview.py buildings/<slug>`.
5. `python3 kit/glbcheck.py buildings/<slug>/<slug>.glb` must print no FAIL. A turning part that ends a partial
   turn: see "A turning part" in `kit/BRIEF_CLIPFIX.md` (entry in `kit/symmetry.json` only when mesh and paint
   repeat; otherwise whole turns).

## Rules

- Bounds: the ground-level outline fits the footprint exactly, through both clips; lowest point z = 0.
- A turn of the whole building about the vertical keeps the footprint square: turn the parts, not the plinth,
  or rescale so the turned outline fits. Say the angle in the report.
- Work only in the directories of your buildings. Change `kit/` only if the task says so (`kit/symmetry.json`
  entries for your own buildings excepted: add them with a small edit, other agents edit the file too).
- No `omni_api.py`. No git. No subagents. Leave no `.blend1`, backups or rejected pictures in the repository.
- No third pass: if a fault is not fixed after two honest attempts, stop and describe it.

## Report (final message, at most 30 lines)

Per building: what was wrong, what you changed, bounds, vertex count, checker result (FAIL lines in full),
silhouette overlap per paint view if repainted, Flow attempts used, and what is still off against the artwork.

## Kit helpers for this round

All in `kit/buildingkit.py`, switched on by keys of `UNIT`; details under "Building helpers" in `kit/README.md`.
Use them instead of a `bake_atlas` wrapper of your own; an atlas-only change keeps the mesh, so the checker stays clean.
- Chitin pale or grey-blue, stone mid-grey, paving too light: `after_bake=fn(at)` with `at.sel(mat=...)` and
  `at.gamma` / `at.saturate` / `at.mul` / `at.tint`. Start from the README's recipes and compare with the artwork.
- Red (or other) glow halo painted onto stone: `at.grey(at.sel(mat=..., fn=...))` in the same function.
- Flow drew halos, shadows or ground outside the building and the painting sits shifted (`paint/fit_*.jpg`, overlap
  below 0.9): `trim_paint=True`.
- Cave or burrow is a flat orange area but has depth: `hole_glow(at, axis, mat=CAVE, cell=0.13)`. It is a flat panel:
  build `tunnel(...)` into it first, then no `hole_glow` is needed.
- Amber reads as an orange blob: `amber_cells(at, mat=AMBER)`; keep `emit` at 0.15 to 0.25.
- Tall narrow tower with soft paint, only if you have Flow and repaint anyway: `paint_split=2` (untried with Flow).
- After changing `after_bake`: `bake stills`, both clips at full quality, `glb`, overview, checker (step 4).
