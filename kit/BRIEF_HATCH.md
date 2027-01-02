# Brief: Hatch interiors (units round, 2027-01-02)

Work in `/home/cl/scratch/blender`. Read `kit/BRIEF.md` and the "Checks" part of `kit/BRIEF_CLIPFIX.md` first.
Do not commit or push. Do not change kit files. Nothing under `/home/cl/projects/space-scuffle` is changed; never
read, print or commit the `.env` files or the `tmp` directory in that repository's root. No Flow, no `omni_api.py`.

## Goal
Each of your units is a cocoon, egg or shroud whose `Hatch` clip opens it. Look at `strip_Hatch_game.jpg`: where
the parts the opening reveals are plain, smooth, one-tone shapes, make the inside read as organic and finished at
game size (100 to 150 px tall), in the style of the painted outside and the artwork. If a unit's inside already
reads well, say so and leave it.

## Means
- Examples already done (read their `unit.py`, step `inside_texels`, and their Hatch strips): `burial_shroud`
  (bound figure, cloth lining), `blighted_bloater_shroud` (pale stitched body, veined lining, sinew threads),
  `brood_lord_cocoon` (curled larva, slime threads), `dread_nosferatu_shroud` (creature wrapped in its wings).
- More shape: folds, ribs, membranes, threads between the opening shell parts, a curled-up hint of the unit that
  hatches (look at that unit's artwork and model: the slug without `_shroud`, `_cocoon` or `_egg` where one exists).
- Colour written into the atlas per texel or by several materials: darker hollows, veins, lighter wet highlights.
  The game keeps only the atlas colour and one emission strength per material (no emissive texture, no alpha, no
  base-colour factor).
- Keep the light effect of the hatch from washing the new inside out: lower or narrow a bloom or ring that hides it.
- Vertex growth under 15 %, bounds unchanged. The closed look (`Idle`) and the outside paint must not change visibly.

## Steps per unit
1. Copy `<slug>/<slug>.glb` to `~/scratch/tmp/<slug>_r17.glb`.
2. Change; preview with one-frame probes (fast previews can take minutes).
3. Full render of `Hatch` and `Idle` (the atlas changed), one unit per background command (a command is stopped
   after two hours); `stills`; `kit/unit.sh <slug> glb` last; delete `*.blend1`.
4. `python3 kit/glbcheck.py <slug>/<slug>.glb ~/scratch/tmp/<slug>_r17.glb`: no FAIL for the new file; against
   the old file only mesh, images and, if you changed it, `Hatch`.
5. Look at the final `strip_Hatch_game.jpg` and `strip_Idle_game.jpg` yourself against the artwork.

## Report (at most 25 lines)
Per unit: what changed, checker lines, what is still weak.
