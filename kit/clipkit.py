"""clipkit: helpers for the extra clips of a unit (Idle, Cast, mode clips such as BurrowedEnter). See BRIEF_CLIPS.md.

Use it beside unitkit: `from clipkit import *` after `from unitkit import *`. Nothing here changes what a unit
without mode geometry produces.

Mode geometry (a mound of earth, thrown clods, a deployed strut) is built inside `with extras(b):` on bones of its
own. It is modelled at full size in the rest pose and scaled to nothing by `hidden(pose)` in every clip of the
default state, so one .glb holds everything. Its materials must be constant-colour ones (`EARTH_MATS`): they are
never painted, and its faces take no room in the painted atlas, so the atlas layout of the existing mesh stays."""
from math import sin, cos, pi, radians
from mathutils import Vector as V, Matrix
import unitkit
from unitkit import bone, ARGS

HIDE = (0.001, 0.001, 0.001)   # bone scale of hidden mode geometry: a speck at the bone's head (put the head below z = 0)
MODE_BONES = []                # bones made by extras(); hidden() hides them

# Unpainted earth, as constant colours (a painted .glb carries no vertex colours). Append to UNIT['materials'].
EARTH_MATS = [dict(name='Earth', color=(0.085, 0.050, 0.026), rough=0.95, coat=0.0),
              dict(name='EarthLight', color=(0.170, 0.105, 0.055), rough=0.95, coat=0.0),
              dict(name='EarthDark', color=(0.038, 0.024, 0.014), rough=0.95, coat=0.0)]

def mode_geometry():
    """False in runs that picture or paint the rest pose (stills, refviews, bake, jobs): there the mode geometry
    would stand around the unit. Build it only when this is True, and export the .glb in a run of its own."""
    off = [a for a in ('stills', 'refviews', 'bake', 'jobs') if a in ARGS]
    if off:
        print('UNIT mode geometry left out in this run (%s)' % ', '.join(off), flush=True)
        if 'glb' in ARGS or any(a.startswith('clip=') for a in ARGS):
            print('WARN mode geometry is missing from this run\'s clips and .glb: run stills/paint steps on their own', flush=True)
    return not off

class extras:
    """`with extras(b): ...` builds mode geometry: its charts are kept out of the atlas packing, so the painted
    atlas of the existing mesh still fits, and the vertices come after the existing ones."""
    def __init__(self, b):
        self.b = b
    def __enter__(self):
        self.n, self.v, self.side = len(self.b.charts), len(self.b.bm.verts), self.b.side
        self.bones = set(unitkit.BONES)
        self.b.side = 1
        return self.b
    def __exit__(self, *exc):
        b = self.b
        for c in b.charts[self.n:]:
            for f in c[2]:
                for lp in f.loops:
                    lp[b.auv].uv = (0.0, 0.0)
        del b.charts[self.n:]
        b.side = self.side
        MODE_BONES.extend(n for n in unitkit.BONES if n not in self.bones)
        print('UNIT mode geometry verts', len(b.bm.verts) - self.v, 'bones', MODE_BONES, flush=True)

def hidden(pose, show=()):
    """Wraps a clip of the default state: every mode bone (except those in `show`) is keyed to a speck at its
    rest place. Mode clips key the same bones themselves: scale (1, 1, 1) or `HIDE`, and an offset if they move."""
    def wrapped(f):
        fk, foot, scales = pose(f)
        fk, scales = dict(fk), dict(scales)
        for n in MODE_BONES:
            if n not in show:
                fk.setdefault(n, (Matrix.Identity(4), (0, 0, 0)))
                scales.setdefault(n, HIDE)
        return fk, foot, scales
    return wrapped

def osc(w, ph=0.0):
    """sin(w - ph), shifted to be 0 at w = 0: a phase-lagged sway for loops that must start exactly in a given pose."""
    return sin(w - ph) + sin(ph)

def toss(p0, p1, apex, u):
    """Point of a thrown clod at u = 0..1 on its way from p0 to p1, `apex` high in the middle."""
    return V(p0).lerp(V(p1), u) + V((0, 0, apex * 4 * u * (1 - u)))

def clod_pose(fk, scales, name, f, launch, flight, p0, apex=0.5, spin=5.0):
    """Keys the clod bone `name` (its head is where it lands) for frame f: in the air from `launch` for `flight`
    frames, starting at p0, shrinking to nothing as it lands; hidden before and after."""
    u = (f - launch) / flight
    head = unitkit.BONES[name][0]
    if 0.0 <= u < 1.0:
        k = min(1.0, u / 0.12, (1.0 - u) / 0.18)
        k = max(k, HIDE[0])
        fk[name] = (Matrix.Rotation(spin * u, 4, 'X') @ Matrix.Rotation(0.7 * spin * u, 4, 'Y'), toss(p0, head, apex, u) - head)
        scales[name] = (k, k, k)
    else:
        fk[name] = (Matrix.Identity(4), (0, 0, 0))
        scales[name] = HIDE

MOUND_TOP = {}                 # mound bone -> height of its highest point above the ground (world units), for sink_pose

def _rough_heap(b, name, c, rx, ry, h, mats, rng, lumps, pebbles, rough, k):
    """The heap of mound(rough > 0): a low uneven base with a ragged outline (37 vertices, plain earth) that is
    almost covered by `lumps` half-sunk angular clods of very different sizes and random tones, spread over the
    heap without a pattern (17 vertices for the bigger third, 14 for the rest), and `pebbles` crumbs on and round
    the edge (10 each)."""
    earth, light, dark = mats
    N, RINGS, HT = 12, (1.0, 0.76, 0.46), (0.0, 0.55, 0.92)
    ph = [rng.uniform(0, 2 * pi) for _ in range(4)]
    col = (0.3, 0.2, 0.1)

    def outline(th):   # 0.79 .. 1.05 at rough = 1
        return 0.92 + rough * (0.06 * sin(2 * th + ph[0]) + 0.04 * sin(3 * th + ph[1]) + 0.03 * sin(5 * th + ph[2]))

    def height(r):     # of the base at relative radius r (1 = the outline)
        for (r0, z0), (r1, z1) in zip(zip(RINGS, HT), zip(RINGS[1:], HT[1:])):
            if r1 <= r <= r0:
                return h * (z0 + (z1 - z0) * (r0 - r) / (r0 - r1))
        return h * 0.95 if r < 0.5 else 0.0
    b.charts.append([0.0, 0.0, []])
    rows = []
    for i, r in enumerate(RINGS):
        row = []
        for j in range(N):
            th = 2 * pi * (j + rough * rng.uniform(-0.25, 0.25)) / N
            rr = r * outline(th) * (1 + rough * rng.uniform(-0.07, 0.03))
            z = -0.03 if i == 0 else h * HT[i] * (1 + rough * rng.uniform(-0.18, 0.08))
            row.append(b.vert((c + V((rx * rr * cos(th), ry * rr * sin(th), z))) * k, col, name, 0.0))
        rows.append(row)
    top = b.vert((c + V((0, 0, h * 0.95))) * k, col, name, 0.0)
    z2, z3 = ((0, 0),) * 4, ((0, 0),) * 3
    for o, n_ in zip(rows, rows[1:]):
        for j in range(N):
            b.face((o[j], o[(j + 1) % N], n_[(j + 1) % N], n_[j]), z2, earth, z2)
    for j in range(N):
        b.face((rows[-1][j], rows[-1][(j + 1) % N], top), z3, earth, z3)
    base = 0.17 * (rx + ry) / 2
    for i in range(lumps + pebbles):
        big = i < lumps
        if big:      # one per sector, on three staggered rings, all well jittered: even cover without a pattern
            a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / lumps + ph[3]
            r = (0.58, 0.93, 0.75)[i % 3] + rng.uniform(-0.08, 0.08)
            s = base * rng.uniform(0.55, 1.0) * (1.25 if i % 3 == 2 else 1.0)
        else:        # crumbs on the rim, which break the outline, and just outside it
            a = 2 * pi * (i + rng.uniform(-0.4, 0.4)) / max(pebbles, 1)
            r, s = rng.uniform(0.90, 1.16), base * rng.uniform(0.24, 0.42)
        ro = min(r * outline(a), 1.0)
        z = height(min(r, 1.0)) + s * rng.uniform(0.15, 0.35)
        p = c + V((rx * ro * cos(a), ry * ro * sin(a), z))
        ax = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.3, 0.3))).normalized()
        b.blob(p * k, ax * s * (rng.uniform(1.05, 1.5) if big else 1.2) * k, s * k, s * rng.uniform(0.6, 0.85) * k, name, col,
               n=5 if big and i % 3 == 2 else 4, k=3 if big else 2,
               mat=rng.choice((light, light, light, earth, earth, dark, dark)), e=1.7)

def sink_pose(fk, scales, name, u, spread=0.85, squash=0.5):
    """Keys the mound bone `name` so that the heap goes away without a pop: from u = 0 (full size) it crumbles into
    the ground, narrowing to `spread` and flattening to `squash` while it sinks, until at u = 1 its highest point
    is under the ground (which is opaque); from then on it is hidden. Use it for the end of `<Mode>Leave`, with u
    rising smoothly over 8 to 12 frames; before that key the mound as usual."""
    if u >= 1.0:
        fk[name] = (Matrix.Identity(4), (0, 0, 0))
        scales[name] = HIDE
        return
    u = max(0.0, u)
    hs, r = 1 + (squash - 1) * u, 1 + (spread - 1) * u
    fk[name] = (Matrix.Identity(4), (0, 0, -u * (MOUND_TOP.get(name, 1.0) * squash + 0.03)))
    scales[name] = (r, hs, r)

def mound(b, name, c, rx, ry, h, mats, parent='root', lumps=5, pebbles=2, seed=1, k=1.0, rough=0.0):
    """A low heap of loose earth on its own bone `name`: a lumpy dome of radii rx (along X), ry and height h around
    the ground point c, with lighter clumps on it and a few pebbles around it. World units; k rescales for a unit
    whose Builder scales its vertices (pass 1 / that scale). mats = material indices (earth, light, dark).
    About 100 + 26 per clump or pebble vertices. The bone's head is 0.04 below the ground, so the hidden speck is
    out of sight; scale the bone (x, height, y) in clips: in bone space the height is the second value.
    rough > 0 (1.0 is the standard) builds the rough heap instead: a low base with a ragged outline between about
    0.79 and 1.05 of the radii (nothing beyond 1.09), covered by `lumps` angular clods of different sizes and
    tones, with `pebbles` crumbs on and round the edge. Ask for lumps=13, pebbles=10: 37 + about 15 per lump + 10
    per pebble vertices (with four rough clods: 390). The highest point is recorded for `sink_pose`."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), parent)
    v0 = len(b.bm.verts)
    if rough > 0:
        _rough_heap(b, name, c, rx, ry, h, mats, rng, lumps, pebbles, rough, k)
        b.bm.verts.ensure_lookup_table()
        MOUND_TOP[name] = max(b.bm.verts[i].co.z for i in range(v0, len(b.bm.verts))) / k
        return
    earth, light, dark = mats
    prof = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.68), (0.86, 0.42), (1.0, 0.16)]
    p1, p2 = rng.uniform(0, 6.28), rng.uniform(0, 6.28)

    def lump(t, th):
        return 1 + (0.09 * sin(3 * th + p1) + 0.07 * sin(7 * th + p2) + 0.04 * sin(11 * th + 9 * t)) * (1 - 0.3 * t)
    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=20, up=(1, 0, 0), mat=earth, mod=lump, capk=0.03)

    def height(r):   # of the dome at relative radius r
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h
    for i in range(lumps + pebbles):
        a = 2 * pi * (i + rng.uniform(-0.3, 0.3)) / max(lumps, 1) if i < lumps else rng.uniform(0, 2 * pi)
        r = rng.uniform(0.55, 0.90) if i < lumps else rng.uniform(1.00, 1.08)
        s = rng.uniform(0.10, 0.16) * (rx + ry) / 2.4 * (1.0 if i < lumps else 0.5)
        p = c + V((rx * r * cos(a), ry * r * sin(a), (height(r) if i < lumps else 0.0) + s * 0.35))
        ax = V((cos(a + 1.0), sin(a + 1.0), rng.uniform(-0.3, 0.3))).normalized()
        b.blob(p * k, ax * s * 1.3 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=6, k=4,
               mat=light if i % 3 else dark, e=2.6)

def clods(b, names, c, radius, size, mats, parent='root', seed=2, k=1.0, rough=0.0):
    """Loose clods for throwing, one bone each (`names`), resting where they land: on a ring of `radius` around c.
    rough > 0: angular clods (14 vertices instead of 26) of more different sizes, in a random one of `mats` each; the
    bones are where they are without it, so clips of a unit that changes over keep their clod channels."""
    import random
    rng, rr = random.Random(seed), random.Random(seed + 1000)
    c = V(c)
    for i, name in enumerate(names):
        a = 2 * pi * (i + rng.uniform(-0.25, 0.25)) / len(names) + 0.6
        p = c + V((radius * cos(a) * rng.uniform(0.85, 1.1), radius * sin(a) * rng.uniform(0.85, 1.1), -0.04))
        bone(name, p, p + V((0, 0, 0.2)), parent)
        s = size * rng.uniform(0.75, 1.25)
        ax = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.5, 0.5))).normalized()
        if rough > 0:   # a generator of its own: the bones stay exactly where the smooth clods have them
            s = size * (0.55 + 0.7 * rough * rr.random())
            b.blob(p * k, ax * s * rr.uniform(1.0, 1.25) * k, s * k, s * rr.uniform(0.6, 0.85) * k, name, (0.4, 0.3, 0.2),
                   n=4, k=3, mat=rr.choice(mats), e=1.7)
            continue
        b.blob(p * k, ax * s * 1.25 * k, s * k, s * 0.8 * k, name, (0.4, 0.3, 0.2), n=6, k=4, mat=mats[i % len(mats)], e=2.6)
