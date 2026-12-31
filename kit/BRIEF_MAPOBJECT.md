# Brief: one map object

You build one still object of the map (mineral field, geyser, tree, rock, wreck) as a small procedural Blender model
with `kit/mapkit.py`, as `map_objects/mineral_field/` was built. Read the object's row and sections 1 and 2 of
`/home/cl/scratch/blender-ref/map_objects/docs/media/map-objects-3d.md` (binding), then
`map_objects/mineral_field/mineral_field.py` and its `overview.jpg`, then the parts of `kit/mapkit.py` you use.

## Method

Triangle budgets are 80 to 3,000, so the model reads through its silhouette and clean facet colours.
- **Geometry:** flat polygons in a `Model`, flat shaded. `m.part(centre)` starts a solid that is star-shaped about
  `centre`; `m.face(points, paint, mat, line)` turns each face away from that point. Ready parts: `crystal`, `rock`.
  Write further parts (stalk, cap, pipe, plate, blade) in your object script the same way: a `part`, then flat faces.
- **Colour:** one atlas of 512 px per file, painted by the kit: every face is a chart of its own, and
  `paint(P, n)` returns the linear colour at the points `P` of a face with normal `n` (`crystal_paint`, `rock_paint`,
  `flat`, `ramp`). Gradients, a painted light from the upper front left and soft lines along edges cost no triangles.
  `L(r, g, b)` makes a linear colour from sRGB 0..1. Raise `atlas=` to 1024 only for the 2,000+ triangle objects.
- **Materials:** a list for `run`; a face's `mat` is the index. Without `color` a material shows the atlas, with
  `emit` it also glows in the atlas colours. Parts that really glow get a material of their own with `color` and
  `emit` (constant colour; such faces take `paint=None`). No normal maps, no metalness, no clear coat.
- **No Flow.** A paint-over is not needed at these sizes. If an object truly needs one, ask before using `kit/flow.sh`.
- No skeleton, no clips. A moving or optional part (`plume`, `crystal`) is a second `Model` exported as its own
  node: extend your script with `to_object` and `export_glb([body, part], path)`; set the part's origin first.

## Conventions

- Modelling axes: +X right (the width), +Y back, +Z up, 1 unit = 1 metre = 1 cell, origin in the middle of the
  foot. The game camera stands at -Y and looks down 58 degrees. The `.glb` has +Y up.
- Build at the size in the table. No ground plate, no shadow. The foot ends at `FOOT` (-0.05); there is no
  underside; open ends (crystal roots, stalk feet) end inside another part or at the foot.
- Every side is finished: put parts behind too. Tops and upper sides matter most.
- The sprite decides over the words of the list: take shape, proportions and colours from it. Colours: compare the
  10/50/90 % tones of the sprite and of your game view (`~/scratch/tmp/mapkit/<name>/view0.png`) and adjust the ramps.
- Variants are parameter sets: `VARIANTS = {'a': ..., 'b': ...}` gives `<slug>_a.glb`, `<slug>_b.glb`; an object
  without variants uses the key `''` and gives `<slug>.glb`. Random detail comes from `random.Random(seed)` only.
- `m.fit(half_x, half_y)` keeps an object that must stay in its cells inside them; lay it out so that the factors
  it returns stay above 0.95.

## Commands (from the repository root; a run takes about 15 seconds)

    kit/mapobject.sh <slug> [variant...] [nopic]

It writes into `map_objects/<slug>/`: `<slug>[_v].glb`, `<slug>[_v].blend`, `tex/atlas[_v].png`, `overview.jpg`
(`overview_<v>.jpg` for variants after `a`) and `log.txt`, and prints the `MAP` lines. The picture is rendered from
the exported `.glb`, loaded again: the game view large, the sprite beside it, below it the views from the right,
from behind, from the left and a low front view.

## Checks (all on the exported file; the run prints them)

- `MAP GLB`: triangles (at most the budget, 10 % over is tolerated), bounds, materials, one image.
- `MAP FAIL` lines: beyond the footprint, foot not at -0.05, height more than 15 % off, an underside (faces lying
  on the foot plane), triangles winding against their normals, a skin or an animation. `MAP CHECK ok` is required.
- `faces turned outward`: how many faces the kit had to turn. `back-face pixels` must be 0: the pictures show the
  back of any face in magenta, which exposes holes, open ends and parts turned inside out.
- Look at `overview.jpg` yourself, at full size, against the sprite: silhouette, proportions, colours, and whether the
  object would be recognised at 60 pixels. Improve at least once when it is clearly off.

## Rules

- Work only in `map_objects/<slug>/`. Do not change the kit (others use it); a real bug: fix it minimally and say so.
- Never touch `/home/cl/projects/space-scuffle`. Do not run git. No `.blend1`, no backup copies, no rejected
  pictures. Temporary files go under `~/scratch/tmp`.
- One Blender at a time; do the work yourself, start no subagents; read only what you need.
- No faked results: report a failed or skipped step as such.

## Report (at most 20 lines)

What you built and from which parts; for every file: triangles and bounds as printed by `MAP GLB`; `MAP CHECK` and
back-face pixels; the fit factors where used; materials and atlas size; what is still off against the sprite; any
kit change; the list of files.
