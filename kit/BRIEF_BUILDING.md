# Brief: one building

You build one building of the game as a procedural Blender model with the kit in this repository, as
`buildings/capacitor_dome/` was built. Read `kit/BRIEF.md` and `kit/BRIEF_PAINT.md` (how `unit.sh` and `flow.sh`
work), then `buildings/capacitor_dome/unit.py` and its `overview.jpg` as the example, and skim `kit/buildingkit.py`.

## Artwork

`/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png` is the finished building: model this. Beside it,
`<slug>_construct.png` (under construction) and `<slug>_damaged.png` are for the `Construct` clip only. Look at the
artwork itself, at full size, before you model, and again when you compare.

## Requirements

1. Directory `buildings/<slug>/` with `unit.py` starting `from buildingkit import *`, output `<slug>.glb`, stills,
   clip strips and `overview.jpg`.
2. Size: one map cell is one metre. The widest part at ground level fits the footprint square given in your task
   exactly (for example 3 x 3 cells: x and y from -1.5 to 1.5), centred on the origin, standing on z = 0. Parts above
   the ground may overhang the footprint a little when the artwork does (antennas, branches, wings). Height in
   proportion to the artwork. The front of the building (door, status lights, what the artwork shows in front) faces +X.
3. The game camera is high (58 degrees) and a building is seen from every side: model all sides; the roof matters most.
4. Clips, bones only:
   - `Idle`: a seamless loop of about 2 seconds with subtle life that suits the building (lights travelling, a dish or
     fan turning, a crystal bobbing, leaves or tendrils swaying, a slow breathing).
   - `Construct`: about 3 seconds, not a loop, from the bare base to the finished building, ending exactly in the rest
     pose. Machines assemble part by part; crystal buildings rise and lock together; grown or organic buildings sprout
     and swell. Parts that wait should hide inside the base or other parts rather than far below the ground. Lights
     switch on by geometry (a glowing shell growing out of a dark core), because glow materials are constant.
   - No `Walk`, no `Attack`. A defence building with a weapon gets a mesh-less bone `fx_muzzle` (a left and right pair: `fx_muzzle.L`, `fx_muzzle.R`; head at the weapon's
     tip, pointing where the shot leaves, length 0.1, parented to the bone that carries the weapon; the kit leaves
     `fx_` bones unkeyed).
5. Paint through Flow: `refviews`, `kit/flow.sh buildings/<slug> paint`, `bake stills`; views side, top, front, back.
   The side view is mirrored onto both flanks; if the flanks differ, add a left view in your `unit.py` or keep the
   differing parts out of the mirroring. Flow only through `kit/flow.sh`, images only; never use `omni_api.py` (it
   costs money); never enter credentials. Flow hiccups: a picture of another object, a copy of an earlier picture, a
   picture filed under another view's job, invented parts, a single timeout. Compare each returned picture with its
   `paint/ref_<view>.png`; delete a wrong one and rerun only that view by its job key (in `flow/jobs_paint.json`), at
   most three attempts per view; a view that still fails is left out. If Flow reports a usage limit, stop painting,
   finish without paint and say so.
6. Paint lessons: constantly glowing parts take no paint; keep emission moderate, since bloom washes bright parts
   white; faces that no view sees keep their vertex colours, so make those match the paint; surfaces seen only during
   `Construct` need sensible dark vertex colours; detail Flow invents becomes a flat decal.
7. Budget: under 15,000 vertices for 1 x 1 to 3 x 3 buildings, under 25,000 for larger ones.
8. Steps, from the repository root with `B=buildings/<slug>`: `kit/unit.sh $B nopaint stills quick`;
   `clip=Idle fast`, `clip=Construct fast`; `refviews`; `kit/flow.sh $B paint`; `bake stills`; `clip=Idle`,
   `clip=Construct`; `glb` last; `python3 kit/overview.py $B`; then look at `overview.jpg` against the artwork.
9. Work only inside `buildings/<slug>/`. Do not change the kit (other agents use it at the same time); if you need a
   helper, put it in your `unit.py`. Do not run git. Leave no backup copies, `.blend1` files or rejected pictures.
   Work economically: do the work yourself, start no subagents, read only what you need.

## Report

What you built, bounds, vertex and bone counts, clip lengths, silhouette overlap per paint view, and what is still
off compared with the artwork.
