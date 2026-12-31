# Brief: add the missing clips of one unit

Goal: the unit's `.glb` holds every clip its row in `kit/CLIPS.md` lists under "Gets", made in its `unit.py`,
with a video and a strip of each new clip. Mesh, rig, painted atlas and the existing clips stay exactly as they are.

Read first: `kit/CLIPS.md` (the rules table and the unit's row), `kit/README.md` (conventions: `pose(f)`, `fk`,
`foot`, `scales`, `curve`), `kit/clipkit.py` (short; its docstrings are the reference), then the clip part of
`burrow_scorpion/unit.py` (from `# Idle` to the end) with its strips `burrow_scorpion/strip_Burrowed*_game.jpg`.
Artwork: `/home/cl/scratch/media-pipeline/raw/keyframes_g3/<slug>_idle.png` and, for a mode, `<slug>-<mode>.png`;
the mode's 2D clips are `../videos_g3/<slug>-<mode>_<slice>.mp4` (as a strip: `ffmpeg -i X.mp4 -vf
fps=2,scale=320:-1,tile=8x1 -frames:v 1 x.jpg`). Weapon, abilities and mode: search the slug in
`/home/cl/projects/space-scuffle/assets/catalog/units.ron`; a Coven unit has its twin's values.

## Steps

1. Before any change: `cp <slug>/<slug>.glb ~/scratch/tmp/<slug>_old.glb`. Your first preview run, made before
   you add any geometry, prints `UNIT bounds` and `UNIT verts` into `<slug>/log.txt`: note both lines.
2. Add `from clipkit import *` after the unitkit import. Write one pose function per new clip and add it to
   `UNIT['clips']` after the existing entries: `'Idle': dict(frames=48, pose=idle, loop=True)`. Loops need
   `loop=True`; `<Mode>Walk` also `travel=`. Do not reorder or edit the existing clips' functions.
3. Preview each clip with `kit/unit.sh <slug> clip=<Name> fast` (2 minutes), look at both strips, fix, repeat.
4. Render every new clip at full quality (no `fast`; all `clip=` arguments in one background command) and look
   at every strip again.
5. Export last, alone: `kit/unit.sh <slug> glb`, then `python3 kit/glbcheck.py <slug>/<slug>.glb <old.glb>`.

## The clips

- **Exact poses.** Build each clip as "base pose + motion that is zero at f = 0 and f = frames": `sin(w)` with a
  whole number of cycles, `osc(w, phase)` for lagging waves, `curve` keys that start and end at 0. Then loops are
  seamless and clips chain without a jump.
- **`Idle`** (48 frames, loop, starts in the rest pose): breathing, a slow sway of tail, antennae, arms or weapon,
  one small gesture; feet `planted`. Flyers bob and tilt a little and keep rotors or rings turning a whole number
  of symmetric steps. Keep it small (the unit is 20 to 45 pixels high in the game) but not frozen.
- **`Cast`** (24 to 36 frames, rest pose to rest pose). Worker: a working motion that reads when repeated (bite and
  pull, weld, beam on the ground ahead). Ability: wind-up, release at about one third, settle; clearly different
  from `Attack` (other limb, upward or outward instead of forward). If the row names two abilities, show the
  first. Its glow goes in as a second effect: `fx=[FX, dict(clip='Cast', ...)]`.
- **Modes in general.** Write one function `mode(u, ...)` that returns the pose between the rest pose (u = 0) and
  the mode pose (u = 1), as `burrowed()` does; the mode artwork decides the mode pose. `Enter` drives u from 0 to 1
  with anticipation and a settle, `Leave` back; `<Mode>Idle` and `<Mode>Attack` are `mode(1)` plus motion,
  `<Mode>Walk` is `mode(1)` plus the unit's way of moving in that stance. Siege, defender and surveillance stances:
  parts swing out, lock and brace (existing bones, or small new parts as mode geometry); the attack is the weapon
  the catalog gives the mode, fired from the locked stance.

## Burrowing (22 follow the scorpion)

The game draws opaque ground at z = 0, and so does the kit's render: whatever is below 0 is hidden. Burrowed, the
body lies lower (`SINK`) and usually nose down, the feet are pulled in and down (`foot` offsets), arms and head fold
under, until only what the artwork shows stands out: back plates, spines, eyes, a tail. A **mound** of loose earth
covers the rest: `mound(b, 'mound', centre, rx, ry, h, EARTH)` and `clods(b, names, ...)` inside
`if mode_geometry(): with extras(b): ...` at the end of `build`, with `EARTH_MATS` appended to the unit's materials
(`EARTH` = their three indices). Size it from the artwork: about 1.3 times the body's footprint, inside the old
`UNIT bounds`, a quarter to a third as high as the body.

- Wrap every default-state clip: `pose=hidden(walk)`, `hidden(attack)`, `hidden(idle)`, `hidden(cast)`. Every mode
  clip keys the mound (`earth()` in the scorpion) and each clod (`clod_pose`) on every frame.
- `BurrowedEnter`: brace, dig with churning legs and a shake, sink while the mound spreads and rises and clods fly
  up; end exactly in the mode pose. `BurrowedLeave`: the mound heaves, the unit pushes up and shakes, the earth
  spreads flat and is hidden once it is thin; end exactly in the rest pose.
- `BurrowedIdle`: the visible part heaves slowly, a spine or eye stirs. `BurrowedAttack`, as the artwork and the
  weapon suggest: the mound heaves and a claw, spine or head strikes out of it and returns (melee), or the back
  opens and spits (ranged); projectile or ground spikes are the strike effect (`fx=[FX, BFX]`), not geometry.
- `BurrowedWalk`: a moving mound. Keep the mound at full size, let a low wave run through it (scale it a little,
  rock the visible back) and give the clip `travel`; no legs show. `BurrowedCast` (workers): the working motion
  of `Cast`, reduced to what shows above the mound.
- The glTF export orders sibling bones by name: if `mound`/`clod…` sort before the unit's root bone, the old joints
  shift and `glbcheck.py` fails. Then name the earth bones so they sort last (`soil`, `soil_clod1`, as the behemoths).
- `blender -b <slug>/<slug>.blend -P kit/above.py -- BurrowedIdle 0` lists the bones that reach above the ground:
  only the parts the artwork shows may stand higher than the mound.

## Checks before the report
- `glbcheck.py` (old clips, mesh, joints and images unchanged; loops seamless; start and end poses as in
  `CLIPS.md`) and its `CLIPS` line is the row's list. `log.txt`: mode geometry under 400 vertices, no `WARN`,
  `UNIT bounds` as before (else set `UNIT['frame'] = (centre, size)` from the old line to keep the framing).
- Strips: nothing visible that the mode should hide (legs through the mound, mode geometry in a default clip),
  nothing passing through the body, enter and leave readable at ten frames, the mode pose like the artwork.

## Rules
- Work only inside the unit's directory (`~/scratch/tmp` for copies). The game repository is read-only; never
  read its `.env` files or its root `tmp/`. Git only read-only (`status`, `diff`, `log`, `show`); do not commit.
- No Flow at all, no `bake`, no `refviews`: mode geometry is unpainted. Never combine `stills` with `clip=` or
  `glb`: a stills run leaves the mode geometry out. Delete `*.blend1` when done.
- One Blender at a time per agent. If `pgrep -c blender` shows two or more renders of other agents, or `uptime`
  a load above 20, wait and try again. The trial's five clips took 62 minutes at full quality.
- Kit changes only additive and minimal (a helper in `clipkit.py`, a real bug), never one that changes what
  another unit produces; say so in the report. Unit-specific helpers stay in `unit.py`.
- No faked results: judge by the strips you looked at. Do the work yourself; start no subagents.

## Report (final message, at most 20 lines)
Per unit: the `CLIPS` line of `glbcheck.py` (it is the row's new "Has now") and whether every check was OK; how
the mode works (what sinks or moves, mode geometry, its vertices and bones); what the strips show; what is weak;
any kit change.
