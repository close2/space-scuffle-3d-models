# unitkit: Space Scuffle units as rigged, painted, animated Blender models

One unit = one directory `~/scratch/blender/<slug>/` with one script `unit.py`. The worked example is
`../razor_mantis/unit.py` (read it first; results: `../razor_mantis/sheet.jpg`, `strip_Attack_game.jpg`).
The library is `unitkit.py`; read the function you use, the docstrings are the reference.

## Commands (each rebuilds the model from the script; run them in the foreground with a 10 minute timeout)

    K=~/scratch/blender/kit
    $K/unit.sh <slug> jobs              # flow/jobs_sheets.json (needs only UNIT['keyframe'], build may be a stub)
    $K/flow.sh <slug> sheets            # Flow: sheet_side/top/front.png = orthographic views to model from
    $K/unit.sh <slug> nopaint stills quick   # still_game.png, still_side.png, sheet.jpg, cmp_keyframe.jpg
    $K/unit.sh <slug> refviews          # paint/ref_*.png + flow/jobs_paint.json
    $K/flow.sh <slug> paint             # Flow repaints the ref views: flow/paint_*.png
    $K/unit.sh <slug> bake stills       # projects them into tex/atlas.png; prints "silhouette overlap" per view
    $K/unit.sh <slug> clip=Walk clip=Attack   # <Clip>_{game,side}.mp4, strip_<Clip>_{game,side}.jpg
    $K/unit.sh <slug> glb               # <slug>.glb with all clips (the strike effect is not part of it)

`unit.sh` prints the important log lines; the full log is `<slug>/log.txt`. `flow.sh` queues behind other Flow
users (one browser tab for everybody), so it can take a long time; a third argument limits it to some jobs
(`paint_top,paint_front`). Existing outputs are skipped: delete a picture to remake it.

## Conventions

- +X forward, +Y left, +Z up, ground z = 0, metres-ish: a unit is about 2 to 3 long or tall. Build the left side
  and mirror: `for s in (1, -1): b.side = s; ...` mirrors everything a Builder call makes; `bone(..., s)` likewise.
- Everything is lofted tubes: `b.tube(pts, radii, bone, color, ...)`, `b.seg`, `b.blob`, `b.spine`, `b.spot`,
  `b.leaf`. `e` is the superellipse exponent (2 round, 4+ boxy: use 5 to 8 for machine parts), `k` resamples the
  path as a smooth curve, `mod(t, th)` scales the radius (ridges, plates), `caps`, `capk` shape the ends.
  `color` is a linear RGB tuple or `fn(t, th, co)`; make colours with `L(r, g, b)` from sRGB 0..1.
- Each call binds its vertices rigidly to one bone, so split a limb into one tube per bone and hide the joint with
  a blob. Declare bones with `bone(name, head, tail, parent, s)`; every bone name used by a tube must exist.
- Materials: `UNIT['materials']` replaces the default list (see `MATERIALS`); `mat=` is the index. A material
  with `color` is constant and never painted (use it for glowing parts, with `emit`); one with `tex` uses a tiled
  detail and normal map from `kit/tex/` (carapace, leaf, horn, belly, eye) or the unit's `tex/`; one with neither
  is plain vertex colour (fine for metal, skin, cloth: the painted atlas supplies the detail later).
- Clips: `pose(f) -> (fk, foot, scales)`. `fk = {bone: (rotation[, offset])}` in world axes about the bone's head,
  on top of what the bone inherits (`Rx/Ry/Rz`, `Ry` positive = nose down). `foot(leg) -> (offset, droop)` moves
  the ankle of an IK leg; use `step(lg, phi, STRIDE, DUTY)` for walking and `planted` otherwise. `scales`
  stretches bones (smears). `curve(keys, f)` is the keyframe helper. A looping clip must give the same pose at
  f = 0 and f = frames. Legs: `dict(bones=(upper, lower, foot), pole=..., ph=..., lift=..., s=...)`; a unit
  without IK legs (hover, wheels, tracks, slither) passes `legs=[]` and animates with `fk` alone.
- Strike effect: `UNIT['fx'] = dict(clip=, color=, trails=[...])`, see `build_fx`. A trail follows a bone or any
  `seg(frame) -> (inner, outer)` function, which also covers projectiles, beams and muzzle flashes.

## What a finished unit has

`sheet.jpg` (painted model from five sides), `cmp_keyframe.jpg` (beside the game's picture), `Walk` (or the
unit's way of moving: `travel` > 0 scrolls the ground so sliding feet show) and `Attack` clips as mp4 and strips,
the glowing strike effect in the attack, `<slug>.glb`, `<slug>.blend`.

## Lessons from the first eight units

- A full clip render takes 5 to 40 minutes depending on how busy the machine is. Check motion with
  `clip=Walk fast` (a few minutes), render each final clip in its own background command (`clip=Walk`, then
  `clip=Attack`), and never run two Blenders at once.
- The game's text description of a unit can disagree with its picture (pose, number of legs, colours). The
  keyframe picture wins; say in the report where you departed from the brief's text.
- The game camera looks from the front right. Upright units should not hide their face under hoods, collars or
  shoulder plates from that angle: check `still_game.png`.
- Inner faces of limbs, backs and undersides are seen by no paint view and keep their vertex colours: make
  those colours match the painted look, not a flat placeholder tone.
- The post bloom brightens every very bright pixel, also pale or emissive surfaces of the model. If it washes
  parts out, override `bloom` in `unit.py` (see `../nectar_worker/unit.py`).

- Flow names can shift: a download may be another job's picture or the wrong view. Look at every picture before
  using it. Wrong or `*.suspect.*`: delete and rerun, at most 3 attempts per picture, then go on without it.
- Flow invents and moves body parts. Model from the sheets and the keyframe, but trust the keyframe for what
  exists. For the paint-over, a silhouette overlap under about 0.9 means Flow redrew the view: look at
  `paint/fit_<view>.jpg`, rerun that picture, or delete it (the bake skips missing views).
- The projection cannot paint what no view sees; such texels fall back to the vertex colours, so give every part
  a sensible colour of its own, close to the painted look.
- Judge motion from the strips: feet must not slide against the scrolling ground, nothing may pass through the
  body, the attack needs a readable wind-up, a fast strike and a settle that returns exactly to the rest pose.
- Do not edit `unitkit.py` for one unit's needs: other units are being built on it at the same time. Put unit
  specific helpers in `unit.py`. A real bug in the kit: fix it minimally and say so in your report.

## Units that do not walk, or do not attack

The movement clip is always named `Walk` and loops; `travel` is the ground distance per loop.
- **Flyers and hoverers:** `legs=[]`, animate by FK. Model the unit at its hover height (z = 0 stays the ground;
  small hoverers about 0.5 up, aircraft 1.2 to 1.8 up) so its shadow falls on the scrolling ground. Winged
  creatures flap (wing bones with a lagging outer joint, body rising on the downstroke); craft tilt into the
  motion, bob, and turn rotors, rings or fans a whole number of symmetric steps per loop. Examples:
  `../welder_drone`, `../flying_saucer`, `../cerebral_elder`.
- **Wheels and tracks:** `legs=[]`; wheels and tread parts on their own bones, moving in step with `travel`
  (`../railgun_crawler`). **Slitherers and crawlers:** a bone chain with a travelling wave (`../thorn_viper`).
- **No weapon:** if the unit has an ability instead, the `Attack` clip shows that ability (cast, heal beam,
  launch, tractor beam) with its glow as the effect. If it has neither, make an `Idle` clip instead (looping,
  about 2 seconds: breathing, scanning, pulsing) and no `Attack`; say so in the report.
- **Immobile units (cocoons, eggs, shrouds):** no `Walk`. One looping `Idle` clip (slow pulsing, something
  stirring inside, by bone scales and small rotations) and, where the brief says so, a non-looping `Hatch` clip.
  Keep these models small: 4k to 10k vertices, 5 to 12 bones.
The kit renders any clip name: `clip=Idle`.

**Wide wings or long tails** make the kit frame the whole span, so the body ends up small and unreadable. Set
`UNIT['frame'] = ((x, y, z), size)`: the point the cameras look at and the width they show. Pick it so the body
fills about two thirds of the still; wing tips may leave the picture. 

**Every clip keys every animated bone.** A bone that a clip does not key keeps the value the previously played
clip left, in renders and in the `.glb`. If `Attack` launches a part (drone, larva, shard), make `Walk` return
that bone to rest explicitly, and the other way round.

**More clips (Idle, Cast, mode clips such as BurrowedEnter):** `CLIPS.md` is the list, `BRIEF_CLIPS.md` the brief,
`clipkit.py` the helpers (mode geometry, hidden bones), `glbcheck.py` and `above.py` the checks. `UNIT['fx']` may be
a list of effects, one per clip.

## Building helpers (`buildingkit.py`, all opt-in; a unit.py that does not ask for them builds exactly as before)

Three keys of `UNIT` switch them on; the docstrings are the reference.
- **`trim_paint=True`** (or a dict of `trim_paintings`' arguments): before every bake each `flow/paint_<view>.png`
  is cut to the render's outline `paint/mask_<view>.png`; what lies outside becomes backdrop grey. Use it when Flow
  drew glow halos, shadows or ground: they change the outline the kit fits the picture by (look at
  `paint/fit_<view>.jpg`). `fill={'top': (r, g, b)}` also fills areas inside the outline that Flow left grey.
  Rewrites the pictures in place, idempotent.
- **`after_bake=fn(at)`**: called with an `Atlas` after every bake, saved afterwards. Replaces the per-building
  `bake_atlas` wrappers. `m = at.sel(mat=, bone=, where=, hue=, sat=, val=, fn=, soft=)` selects texels by
  material index, bone-name prefix (= part), face position, and colour range; masks multiply. Then
  `at.mul(m, k)` (darken or cast), `at.gamma(m, g)` (darken middle tones, keep highlights), `at.saturate(m, k)`,
  `at.tint(m, rgb, amount)` (hue only), `at.toward(m, rgb, amount)`, `at.grey(m)` (red halos on stone). Colours
  are sRGB 0..1. Recipes that were checked against the artwork:
  chitin (`spine_den_dome`): `gamma 1.12, saturate 1.55, mul (0.90, 0.98, 1.0)`, then
  `tint(m * at.sel(val=(0, 0.30), soft=0.1), (0.42, 0.24, 0.30), 0.35)` for maroon shadows;
  Coven stone (`grave_cairn`): `gamma 1.2, mul (0.85, 0.85, 0.86)`; red halo: `at.grey(at.sel(mat=..., fn=lambda r,
  g, b: (r > 1.35 * g + 0.04) & (r > 1.6 * b)))`.
- `hole_glow(at, axis, mat=CAVE, cell=0.13)` inside `after_bake`: repaints a cave's unpainted emissive faces by
  real depth along `axis` (into the hole): dark brown rim, orange, yellow-hot far end, optional honeycomb cells.
  It needs a hole that exists as geometry. Where the "cave" is a flat panel, build `tunnel(b, mouth, axis, w, h,
  depth, bone, mat)` first (the tube of `behemoth_den_dome`, vertex-coloured with `hole_ramp`); that changes the
  mesh, so the glb check against the old file will show the new primitive.
- `amber_cells(at, mat=AMBER)` inside `after_bake`: amber as honey cells with dark seams, bright cores and small
  glints, on top of the tones the faces already have. `cell` 0.12 m for lumps of 0.2 to 0.4 m; smaller cells turn
  to speckle at the atlas's resolution. Keep the material's `emit` at 0.15 to 0.25.
- **`paint_split=2`**: every upright paint view becomes two stacked views (`front_1` lowest, `front_2`), each
  framed on its half, overlapping and faded into each other in the bake: a tower 6 m tall and 1.5 m wide gets
  1.8 times the paint resolution. Needs new `refviews` and new Flow pictures for every upright view (job names
  `paint_front_1` ...). Not yet tried with Flow: check `paint/fit_<view>.jpg` and the overlaps; if Flow redraws the
  whole tower into a slice, go back to whole views.
