"""Spire tree: a slender, twisted, near-black tree. Its trunk winds upward and throws arching branches to all sides;
each branch ends in a tuft of drooping dark-teal leaves with purple tips, and under each tuft hangs a cluster of
glowing teal seed pods.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 2.6, radius 0.9, at most 2,000 triangles. A
decoration: the game turns it to any direction, so it is built all round. Sprite: spire_tree.png.

The kit has no parts for it; they are written here: `tube` (trunk and branches: tapering tubes of few sides, the
trunk with a ribbed section that turns as it rises), `root`, `leaf` (a thin closed blade, so it has both sides),
`tuft` and `pod`.

Run: kit/mapobject.sh spire_tree     (writes spire_tree.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/spire_tree.png'
BARK, LEAF, GLOW = 0, 1, 2
GLOW_COLOR = L(0.26, 0.80, 0.73)
MATERIALS = [dict(name='bark', rough=0.8),
             dict(name='leaf', rough=0.65),
             dict(name='pods', rough=0.4, color=GLOW_COLOR, emit=0.7)]   # the seed pods glow

HEIGHT, RADIUS = 2.6, 0.9
UP = V((0, 0, 1))
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())

# colours read off the sprite (sRGB): bark 10/50/90 % = .09 .10 .13 / .15 .18 .23 / .27 .29 .35
BARK_RAMP = [(0.0, L(0.075, 0.075, 0.105)), (0.5, L(0.15, 0.17, 0.22)), (0.85, L(0.25, 0.27, 0.34)), (1.0, L(0.34, 0.37, 0.46))]
BARK_EDGE = (L(0.33, 0.36, 0.47), 0.011, 0.45)      # pale blue-grey lines along the ridges
# a leaf from its base to its tip: dark teal, teal, then the purple tip
LEAF_RAMP = [(0.0, L(0.09, 0.22, 0.26)), (0.40, L(0.17, 0.40, 0.42)), (0.66, L(0.21, 0.44, 0.47)), (0.86, L(0.22, 0.27, 0.42)),
             (1.0, L(0.25, 0.17, 0.36))]
LEAF_EDGE = (L(0.07, 0.13, 0.19), 0.007, 0.55)
POD_LIGHT = np.array(L(0.22, 0.78, 0.72))           # what the pods throw on the undersides of the leaves

# the trunk: (z, radius) from the foot to its tip in the top tuft
TRUNK = [(FOOT, 0.215), (0.10, 0.170), (0.28, 0.145), (0.52, 0.132), (0.78, 0.128), (1.04, 0.120), (1.30, 0.108),
         (1.56, 0.094), (1.83, 0.080), (2.08, 0.066), (2.30, 0.050), (2.46, 0.0)]
TRUNK_RIBS = [1.26, 0.80, 1.12, 0.74, 1.20, 0.86]   # the section: six sides, three ribs
TRUNK_TWIST = 2.3                                   # radians a metre

def trunk_axis(z):
    """The middle of the trunk at height z: it winds about the vertical."""
    k = float(smooth(0.0, 0.5, z))
    return V((0.14 * sin(2.7 * z + 0.2) * k, 0.11 * sin(2.2 * z + 2.1) * k, z))

def quad(m, q, paint, mat, line):
    """A four-cornered face: one quad where it is flat, else two triangles."""
    n = (q[1] - q[0]).cross(q[3] - q[0])
    if n.length > 1e-9 and abs((q[2] - q[0]).dot(n.normalized())) < 0.002:
        m.face(q, paint, mat, line)
    else:
        m.face((q[0], q[1], q[2]), paint, mat, line)
        m.face((q[0], q[2], q[3]), paint, mat, line)

def tube(m, pts, radii, sides, paint, line=None, ribs=None, twist=None, level=False):
    """A tapering tube along the points `pts` with the radii `radii`; radius 0 at the end closes it in a point. The
    first ring is open: it lies inside another part or on the foot plane. `ribs`: radius factor per side;
    `twist`: the section's angle (radians) at each point; `level`: rings lie horizontal (the trunk)."""
    pts = [V(p) for p in pts]
    n = len(pts)
    e1 = V((1, 0, 0))
    rings = []
    for i, (p, r) in enumerate(zip(pts, radii)):
        t = UP if level else (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        e1 = e1 - t * e1.dot(t)
        e1 = e1.normalized() if e1.length > 1e-6 else t.orthogonal().normalized()
        e2 = t.cross(e1)
        if r <= 0:
            rings.append(None)
            continue
        a0 = twist[i] if twist else 0.0
        rings.append([p + (e1 * cos(a0 + 2 * pi * j / sides) + e2 * sin(a0 + 2 * pi * j / sides)) * (r * (ribs[j] if ribs else 1.0))
                      for j in range(sides)])
    for i in range(n - 1):
        a, b = rings[i], rings[i + 1]
        m.part((pts[i] + pts[i + 1]) / 2)
        for j in range(sides):
            k = (j + 1) % sides
            if b is None:
                m.face((a[j], a[k], pts[i + 1]), paint, BARK, line)
            else:
                quad(m, (a[j], a[k], b[k], b[j]), paint, BARK, line)

def bark_paint(P, n):
    """Near-black bark: facets turned to the light are blue-grey, with streaks that wind upward."""
    s = float(np.dot(np.array(n), LIGHT))
    g = np.sin(21 * P[:, 0] + 13 * P[:, 2] + 2.0 * np.sin(9 * P[:, 1])) * np.sin(19 * P[:, 1] - 11 * P[:, 2] + 1.3)
    t = np.clip(0.40 + 0.42 * s + 0.16 * g, 0, 1)
    return ramp(BARK_RAMP, t) * (0.9 + 0.2 * smooth(-0.05, 0.5, P[:, 2]))[:, None]      # darker at the foot

def root(m, az, reach, rng):
    """A root: a ridge that leaves the trunk at azimuth `az` (radians), winds over the ground and ends in a point
    `reach` from the middle. Its two flanks stand on the foot plane, so nothing is open."""
    out, side = V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0))
    wob = rng.choice((-1, 1)) * rng.uniform(0.6, 1.0)
    far = reach - 0.22
    stations = [(0.02, 0.0, 0.30, 0.05), (0.22, 0.07 * wob, 0.13, 0.058), (0.22 + far * 0.40, -0.05 * wob, 0.075, 0.042),
                (0.22 + far * 0.75, -0.11 * wob, 0.045, 0.028), (reach, 0.05 * wob, FOOT, 0.0)]   # the first lies in the trunk
    secs = []
    for d, off, h, w in stations:
        c = out * d + side * off
        secs.append((c + side * w + UP * FOOT, c + UP * h, c - side * w + UP * FOOT))
    for s0, s1 in zip(secs, secs[1:]):
        m.part((s0[0] + s0[2] + s1[0] + s1[2]) / 4 + UP * 0.02)
        for i in range(2):
            if (s1[i + 1] - s1[i]).length > 1e-6:
                quad(m, (s0[i], s1[i], s1[i + 1], s0[i + 1]), bark_paint, BARK, BARK_EDGE)
            else:
                m.face((s0[i], s1[i], s0[i + 1]), bark_paint, BARK, BARK_EDGE)

def leaf(m, c, d, length, sag, width, curl, glow_at):
    """A drooping leaf from c in the direction d (a unit vector), `length` long, hanging down by `sag` at its tip and
    swung sideways there by `curl`. A thin closed blade (a ridge above, flat below), so both its sides are drawn.
    `glow_at`: the middle of the pod cluster, whose light falls on the leaf's underside."""
    c, d = V(c), V(d)
    side = d.cross(UP)
    side = side.normalized() if side.length > 0.05 else V((1, 0, 0))
    def at(t):
        return c + d * (length * t) - UP * (sag * t * t) + side * (curl * t * t * t)
    secs = []
    for t, w in ((0.36, 1.0), (0.74, 0.80)):
        p = at(t)
        tang = (at(t + 0.05) - at(t - 0.05)).normalized()
        nrm = side.cross(tang)
        if nrm.z < 0 and abs(d.z) < 0.9:
            nrm = -nrm
        secs.append((p + side * (width * w), p + nrm * (width * 0.5), p - side * (width * w)))
    tip = at(1.0)
    cn, ga = np.array(c), np.array(glow_at)
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        t = np.clip(np.linalg.norm(P - cn, axis=1) / (length * 0.93), 0, 1)
        col = ramp(LEAF_RAMP, t) * (0.88 + 0.36 * s)
        if n[2] < 0.1:                                   # the underside: darker, lit teal by the pods
            g = (np.exp(-(np.linalg.norm(P - ga, axis=1) / 0.22) ** 2) * 0.45)[:, None]
            col = col * 0.72 * (1 - g) + POD_LIGHT[None, :] * g
        return col
    (l1, k1, r1), (l2, k2, r2) = secs
    m.part((c + l1 + k1 + r1) / 4)
    m.face((c, l1, k1), paint, LEAF, LEAF_EDGE)
    m.face((c, k1, r1), paint, LEAF, LEAF_EDGE)
    m.face((c, r1, l1), paint, LEAF, None)
    m.part((l1 + k1 + r1 + l2 + k2 + r2) / 6)
    quad(m, (l1, l2, k2, k1), paint, LEAF, LEAF_EDGE)
    quad(m, (k1, k2, r2, r1), paint, LEAF, LEAF_EDGE)
    quad(m, (r1, r2, l2, l1), paint, LEAF, None)
    m.part((tip + l2 + k2 + r2) / 4)
    m.face((l2, tip, k2), paint, LEAF, LEAF_EDGE)
    m.face((k2, tip, r2), paint, LEAF, LEAF_EDGE)
    m.face((r2, tip, l2), paint, LEAF, None)

def pod(m, top, length, radius, rng, sides=4):
    """A glowing seed pod hanging from `top`: a drop of two rings, pointed above and blunt below, of the glow
    material."""
    top = V(top)
    axis = (V((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), -1))).normalized()
    a, e1, e2 = frame(axis)
    t0 = rng.uniform(0, 2 * pi)
    def ring(t, r):
        return [top + a * (length * t) + (e1 * cos(t0 + 2 * pi * j / sides) + e2 * sin(t0 + 2 * pi * j / sides)) * r for j in range(sides)]
    hi, lo, low = ring(0.42, radius * 0.86), ring(0.76, radius), top + a * length
    m.part(top + a * (length * 0.6))
    for j in range(sides):
        k = (j + 1) % sides
        m.face((top, hi[j], hi[k]), None, GLOW, None)
        m.face((hi[j], hi[k], lo[k], lo[j]), None, GLOW, None)
        m.face((low, lo[j], lo[k]), None, GLOW, None)

# a pod cluster, widest above: (offset out of the middle as a part of the spread, top below the tuft, length, radius)
CLUSTER = [(1.0, 0.02, 0.135, 0.045), (1.0, 0.06, 0.145, 0.048), (1.0, 0.04, 0.125, 0.042), (0.6, 0.17, 0.145, 0.046),
           (0.6, 0.21, 0.135, 0.043), (0.0, 0.33, 0.15, 0.045)]

def tuft(m, c, out, rng, leaves, pods, size):
    """The end of a branch at c: `leaves` drooping leaves around it, two of them standing up, and under it a
    cluster of `pods` pods. `out`: the horizontal direction away from the trunk, to which the cluster hangs."""
    c = V(c)
    hang = c + out * 0.05 - UP * 0.03
    glow_at = hang - UP * 0.16
    a0 = rng.uniform(0, 2 * pi)
    ring = leaves - 2
    for i in range(leaves):
        if i < ring:
            az = a0 + 2 * pi * (i + rng.uniform(-0.22, 0.22)) / ring
            el = radians(rng.uniform(22, 44))
            length, sag = size * rng.uniform(0.95, 1.15), size * rng.uniform(0.95, 1.25)
        else:                                            # the two leaves that stand up in the middle
            az = a0 + pi * (i - ring) + rng.uniform(0.5, 1.2)
            el = radians(rng.uniform(58, 72))
            length, sag = size * rng.uniform(0.70, 0.82), size * rng.uniform(0.22, 0.32)
        d = V((cos(az) * cos(el), sin(az) * cos(el), sin(el)))
        leaf(m, c - UP * 0.01, d, length, sag, size * rng.uniform(0.145, 0.185), size * rng.uniform(-0.38, 0.38), glow_at)
    t0 = rng.uniform(0, 2 * pi)
    used = CLUSTER[:pods] if pods >= 6 else CLUSTER[:2] + CLUSTER[3:pods] + CLUSTER[5:]
    for i, (spread, drop, length, radius) in enumerate(used):
        t = t0 + 2 * pi * i / 3 + (pi / 2 if spread < 1 else 0)
        s = rng.uniform(0.9, 1.1)
        pod(m, hang + V((cos(t), sin(t), 0)) * (0.09 * spread) - UP * drop, length * s, radius * s, rng)

def branch(m, z0, c, rng):
    """A branch from the trunk at height z0 to the tuft at c: it rises, arches over and tapers to a point."""
    a, c = trunk_axis(z0), V(c)
    out = V((c.x - a.x, c.y - a.y, 0))
    side = V((-out.y, out.x, 0)).normalized()
    ctl = a + out * 0.42 + UP * ((c.z - a.z) * 1.12 + 0.06)
    r0 = float(np.interp(z0, [t[0] for t in TRUNK], [t[1] for t in TRUNK])) * 0.62
    wob = rng.choice((-1, 1)) * rng.uniform(0.03, 0.055)
    pts, radii = [], []
    for t, w, r in ((0.0, 0.0, 1.0), (0.34, 1.0, 0.86), (0.66, -0.7, 0.70), (0.90, 0.0, 0.52), (1.0, 0.0, 0.0)):
        p = a.lerp(ctl, t).lerp(ctl.lerp(c, t), t)
        pts.append(p + side * (wob * w))
        radii.append(max(r0 * r, 0.036) if r else 0.0)
    tube(m, pts, radii, 4, bark_paint, BARK_EDGE)

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    zs = [t[0] for t in TRUNK]
    tube(m, [trunk_axis(z) for z in zs], [t[1] for t in TRUNK], len(TRUNK_RIBS), bark_paint, BARK_EDGE, ribs=TRUNK_RIBS,
         twist=[TRUNK_TWIST * z for z in zs], level=True)
    n = v['roots']
    for i in range(n):
        root(m, 2 * pi * (i + rng.uniform(-0.28, 0.28)) / n, rng.uniform(0.40, 0.62), rng)
    for z0, az, r, z, leaves, pods, size in v['branches']:
        c = V((r * cos(radians(az)), r * sin(radians(az)), z))
        branch(m, z0, c, rng)
        tuft(m, c, V((cos(radians(az)), sin(radians(az)), 0)), rng, leaves, pods, size)
    top = trunk_axis(TRUNK[-1][0])
    tuft(m, top, V((0, -1, 0)), rng, v['top'][0], v['top'][1], v['top'][2])
    lo, hi = m.bounds()
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

# branches: (height where it leaves the trunk, azimuth in degrees, distance of its tuft from the middle, height of the
# tuft, leaves, pods, leaf size); top: (leaves, pods, leaf size) of the tuft on the trunk's tip
VARIANTS = {'': dict(seed=11, roots=7, top=(7, 5, 0.33), branches=[
    (0.98, 335, 0.42, 1.24, 7, 4, 0.30), (1.14, 170, 0.50, 1.52, 7, 5, 0.32), (1.30, 40, 0.52, 1.74, 7, 5, 0.33),
    (1.44, 225, 0.55, 1.90, 7, 6, 0.34), (1.60, 105, 0.50, 2.04, 7, 5, 0.33), (1.74, 350, 0.54, 2.14, 7, 6, 0.34),
    (1.92, 195, 0.38, 2.32, 7, 5, 0.32), (2.04, 75, 0.36, 2.36, 7, 4, 0.31)])}

run(__file__, 'spire_tree', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=2000, half=(RADIUS, RADIUS), height=HEIGHT, atlas=1024, frame=(3.3, 1.15))
