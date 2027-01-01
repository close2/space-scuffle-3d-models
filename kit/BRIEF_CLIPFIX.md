# Brief: improve the clips of units that are already delivered (units improvement round)

Goal: each unit named in the task has the faults listed there fixed in its `unit.py`, with the changed clips
rendered again and the `.glb` exported again. Mesh, rig, painted atlas and every clip the task does not name stay
exactly as they are, unless the task says otherwise.

Read first: `kit/BRIEF_CLIPS.md` (how clips, modes and burrowing are built, and its Rules section, which applies
here word for word), `kit/README.md` (conventions), `kit/clipkit.py`, the docstring of `kit/glbcheck.py`, then the
unit's `unit.py` and its present strips (`<slug>/strip_<Clip>_game.jpg`, `_side.jpg`). Artwork:
`/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png` and `<slug>-<mode>.png`.

## Steps, per unit

1. `cp <slug>/<slug>.glb ~/scratch/tmp/<slug>_r1.glb` before any change. Look at the strips of the clips you will
   change and say in one line each what is wrong; if the fault in the task is not there, skip it and report that.
2. Fix in `unit.py`. Preview with `kit/unit.sh <slug> clip=<Name> fast`, look at both strips, repeat.
3. Render every changed clip at full quality (all `clip=` arguments of a unit in one background command), look at
   every strip again, then `kit/unit.sh <slug> glb` alone and
   `python3 kit/glbcheck.py <slug>/<slug>.glb ~/scratch/tmp/<slug>_r1.glb`.

## Kinds of fault

- **An old `Attack` ends off the rest pose** (the checker names the bones and the distance). A lagging wave or an
  easing that has not come back at the last frame: multiply the motion by an envelope that is exactly 0 at f = 0
  and f = frames, or end the lag earlier. The clip must look the same apart from the last frames.
- **A turning part ends a partial turn round** (rotor, ring, gear, fan, flame layer, tread). If the part's mesh and
  paint repeat every 360/n degrees, so that the end pose cannot be told from the start pose, add
  `"<slug>": {"<bone>": n}` to `kit/symmetry.json` and leave the clip alone: check n on the mesh (count the blades,
  look at the still from above), do not guess it from the checker's number. If the part does not repeat (a radar,
  a one-sided pod, a painted ring), change the speed so the part makes a whole number of turns or symmetric steps
  in the clip. For an `Attack` the part must also start where `Idle` starts.
- **A clip reads wrong** (an idle that looks like an attack, a motion nobody can see at 20 to 45 pixels, a mode
  pose unlike its artwork): the task says what to change. Judge from the game-camera strip.
- **Burrow heaps.** `clipkit.mound` and `clods` may get optional arguments for a rougher, less tiled heap; their
  defaults must keep the present result, and a unit gets the new look only when its `unit.py` asks for it.

## Checks before the report

- `glbcheck.py` prints no FAIL for the new file alone. Against the old file it reports changed channels only for
  the clips you meant to change; mesh, joints and images are unchanged (mode geometry excepted when the task
  changes a heap). `log.txt` has no `WARN` and the `UNIT bounds` of before.
- Delete `*.blend1`. Do not commit.

## Report (final message, at most 25 lines)

Per unit: what was wrong in the strips, what you changed, the checker's result (FAIL lines in full, if any), what
the new strips show, what is still weak. Then any change to `kit/` (file, what, why it cannot change another unit).
