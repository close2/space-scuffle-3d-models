"""clipkit: helpers for the extra clips of a unit (Idle, Cast, mode clips such as BurrowedEnter). See BRIEF_CLIPS.md.

Use it beside unitkit: `from clipkit import *` after `from unitkit import *`. Nothing here changes what a unit
without mode geometry produces.

Mode geometry (a mound of earth, thrown clods, a deployed strut) is built inside `with extras(b):` on bones of its
own. It is modelled at full size in the rest pose and scaled to nothing by `hidden(pose)` in every clip of the
default state, so one .glb holds everything. Its materials must be constant-colour ones (`EARTH_MATS`): they are
never painted, and its faces take no room in the painted atlas, so the atlas layout of the existing mesh stays."""
from math import sin, cos, pi, radians, atan2, hypot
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

def _rough_heap(b, name, c, rx, ry, h, mats, rng, rough, k, verts, cell):
    """The heap of mound(rough > 0), second version: a pile. A domed, bumpy base (rings of staggered vertices
    under a lobed, ragged outline; its faces take the three earth tones in soft patches: light on the bumps, dark
    in the hollows and at the foot), low clumps half sunk into it (11 vertices each, denser toward the foot, where
    they break the outline) and three times as many crumbs (5 each), a third of them loose stones round the foot. The
    counts follow the radii: so many base vertices, clumps and crumbs per `cell`-sized piece of heap; the cell grows until all fits in `verts` vertices."""
    earth, light, dark = mats
    col = (0.3, 0.2, 0.1)
    rm = (rx + ry) / 2
    while True:
        N = max(12, round(pi * (rx + ry) / (1.2 * cell)))       # base vertices round the outline
        R = max(3, round(rm / (0.85 * cell)))               # rings of the base, the outline included
        nl = max(6, round(pi * rx * ry / cell ** 2 * 0.30))
        ns = max(12, round(pi * rx * ry / cell ** 2 * 0.90))
        if N * R + 1 + 11 * nl + 5 * ns <= verts:
            break
        cell *= 1.04
    ph = [rng.uniform(0, 2 * pi) for _ in range(8)]

    def outline(th):   # 0.69 .. 1.03 at rough = 1: lobes
        return 0.86 + rough * (0.075 * sin(2 * th + ph[0]) + 0.06 * sin(3 * th + ph[1]) + 0.035 * sin(5 * th + ph[2]))

    def dome(r):       # relative height at relative radius r (1 = the outline)
        return max(0.0, 1 - min(r, 1.0) ** 2.2) ** 0.85

    def patch(x, y):   # -1 .. 1, soft patches about a radius wide
        u, v = 2.6 * x / rm, 2.6 * y / rm
        return (sin(u + 0.7 * v + ph[3]) + sin(1.3 * v - 0.6 * u + ph[4]) + 0.7 * sin(1.9 * u + 1.1 * v + ph[5])) / 2.7

    def at(r, th, z):  # r in units of the outline; relative to c, like every point below
        return V((rx * r * cos(th), ry * r * sin(th), z))
    pos = {}           # vertex -> its place relative to c in world units (a unit's Builder may scale what it is given)

    def put(q):
        v = b.vert((c + q) * k, col, name, 0.0)
        pos[v] = q
        return v

    def surface(x, y): # height of the smooth pile over the point (x, y) relative to c
        return h * dome(hypot(x / rx, y / ry) / outline(atan2(y / ry, x / rx)))
    b.charts.append([0.0, 0.0, []])
    z0 = ((0, 0),) * 5
    rows = []
    for i in range(R):
        r = 1 - i * 0.80 / (R - 1)
        row = []
        for j in range(N):
            d = rng.uniform(-1, 1)
            th = 2 * pi * (j + 0.5 * (i % 2) + rough * rng.uniform(-0.22, 0.22)) / N
            if i == 0:   # the foot: ragged, under the ground
                rr, z = outline(th) * (1 - rough * 0.20 * rng.random() * (j % 2 + 0.3)), -0.03
            else:
                rr = r * outline(th) * (1 + rough * 0.05 * d)
                z = h * dome(r) + rough * 0.18 * cell * d * min(1.0, 3 * h / rm)
            row.append((put(at(rr, th, z)), d))
        rows.append(row)
    top = (put(at(rng.uniform(0, 0.08), ph[6], h * 0.97)), 0.3)

    def tone(vs, foot=False):
        p = sum((pos[v] for v, _ in vs), V()) / len(vs)
        t = 0.75 * sum(d for _, d in vs) / len(vs) + 0.55 * patch(p.x, p.y) + 0.35 * (p.z / h - 0.5) - (0.30 if foot else 0.0)
        return light if t > 0.45 else dark if t < -0.12 else earth
    for i, (o, n_) in enumerate(zip(rows, rows[1:])):
        for j in range(N):
            j0 = (j + (i % 2)) % N   # the inner ring is staggered by half a step
            q = (o[j0], o[(j0 + 1) % N], n_[(j + 1) % N], n_[j]) if i % 2 else (o[j], o[(j + 1) % N], n_[j], n_[(j - 1) % N])
            b.face([v for v, _ in q], z0[:4], tone(q, i == 0), z0[:4])
    for j in range(N):
        q = (rows[-1][j], rows[-1][(j + 1) % N], top)
        b.face([v for v, _ in q], z0[:3], tone(q), z0[:3])
    for i in range(nl):      # clumps: a buried five-sided foot and a smaller shoulder that follow the slope, a low crown
        th = 2 * pi * (i + rng.uniform(-0.4, 0.4)) / nl + ph[7]
        r = (0.95, 0.50, 0.78, 0.28, 0.88, 0.64)[i % 6] + rng.uniform(-0.07, 0.07)
        s = cell * (0.42 + 0.45 * rng.random() ** 1.4) * (0.75 if r > 0.83 else 1.0)
        r = min(r, 1.05 - s / rm)
        ro = r * outline(th)
        p = V((rx * ro * cos(th), ry * ro * sin(th)))
        hh, a0 = s * rng.uniform(0.5, 0.9), rng.uniform(0, 2 * pi)
        rings = []
        for rad, dz in ((1.0, -1), (rng.uniform(0.6, 0.78), 1)):
            ring = []
            for j in range(5):
                a = a0 + 2 * pi * (j + rng.uniform(-0.2, 0.2)) / 5
                q = p + V((cos(a), sin(a))) * s * rad * rng.uniform(0.75, 1.15)
                z = surface(q.x, q.y) + (hh * rng.uniform(0.6, 1.0) + 0.10 * cell if dz > 0 else -0.2 * (cell + hh))
                ring.append(put(V((q.x, q.y, z if dz > 0 else max(z, -0.03)))))
            rings.append(ring)
        t = 0.6 * patch(p.x + 0.4 * rm, p.y) + rng.uniform(-0.7, 0.7)
        side, mat = (earth, light) if t > 0.05 else (dark, earth) if t < -0.50 else (earth, earth)   # lit top, shaded side
        for j in range(5):
            b.face((rings[0][j], rings[0][(j + 1) % 5], rings[1][(j + 1) % 5], rings[1][j]), z0[:4], side, z0[:4])
        apex = put(sum((pos[v] for v in rings[1]), V()) / 5 + V((0, 0, 0.32 * hh)))
        for j in range(5):
            b.face((rings[1][j], rings[1][(j + 1) % 5], apex), z0[:3], mat, z0[:3])
    for i in range(ns):      # crumbs: four-sided points, two in three on the pile, the others loose stones round the foot
        th = 2 * pi * (i + rng.uniform(-0.45, 0.45)) / ns
        s = cell * rng.uniform(0.25, 0.45)
        if i % 3 == 0:
            r = min(rng.uniform(0.95, 1.12), (1.07 - 1.2 * s / min(rx, ry)) / outline(th))
            mat = rng.choice((light, light, earth))
        else:
            r = (0.40, 0.86, 0.62, 0.18, 0.74)[i % 5] + rng.uniform(-0.09, 0.09)
            mat = rng.choice((light, light, earth, earth, dark))
        p, a0 = at(r * outline(th), th, 0.0), rng.uniform(0, 2 * pi)
        ring = []
        for j in range(4):
            a = a0 + (j + rng.uniform(-0.3, 0.3)) * pi / 2
            q = p + V((cos(a), sin(a), 0)) * s * rng.uniform(0.55, 1.25)
            ring.append(put(V((q.x, q.y, max(-0.03, surface(q.x, q.y) - 0.10 * cell)))))
        tip = put(V((p.x, p.y, surface(p.x, p.y) + 0.10 * cell + s * rng.uniform(0.25, 0.5))))
        for j in range(4):
            b.face((ring[j], ring[(j + 1) % 4], tip), z0[:3], mat, z0[:3])
    print('UNIT heap cell %.2f base %dx%d clumps %d crumbs %d, reach %.2f of the radii' % (
        cell, N, R, nl, ns, max(hypot(q.x / rx, q.y / ry) for q in pos.values())), flush=True)
    return max(q.z for q in pos.values())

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

def mound(b, name, c, rx, ry, h, mats, parent='root', lumps=5, pebbles=2, seed=1, k=1.0, rough=0.0, verts=330, cell=0.30):
    """A low heap of loose earth on its own bone `name`: a lumpy dome of radii rx (along X), ry and height h around
    the ground point c, with lighter clumps on it and a few pebbles around it. World units; k rescales for a unit
    whose Builder scales its vertices (pass 1 / that scale). mats = material indices (earth, light, dark).
    About 100 + 26 per clump or pebble vertices. The bone's head is 0.04 below the ground, so the hidden speck is
    out of sight; scale the bone (x, height, y) in clips: in bone space the height is the second value.
    rough > 0 (1.0 is the standard) builds the rough heap instead, a pile: a domed, bumpy base under a lobed,
    ragged outline (about 0.7 to 1.03 of the radii, nothing beyond 1.09), its faces in soft patches of the three
    tones, covered by two-toned clumps and small crumbs, a third of them loose stones round the foot. `lumps` and
    `pebbles` are not used: the counts follow the radii, one set per `cell` (world units) of heap, and the cell
    grows until the heap fits in `verts` vertices (330 leaves room for four rough clods under 400). The log line
    `UNIT heap` gives the counts and the reach. The highest point is recorded for `sink_pose`."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), parent)
    if rough > 0:
        MOUND_TOP[name] = _rough_heap(b, name, c, rx, ry, h, mats, rng, rough, k, verts, cell)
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
