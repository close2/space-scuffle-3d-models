"""Fungal tree: an alien mushroom tree. A broad, lobed violet cap with glowing lilac blisters, pale gills below it,
a small second tier under the cap, a pale ridged stalk with bracket fungi and a spread of roots.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 2.4, radius 1.2, about 1,500 triangles. A
decoration: the game turns it to any direction, so it is built all round. Sprite: fungal_tree.png.

The kit has no parts for it; they are written here: `rings` (a lobed solid of revolution: cap, tier, stalk),
`root`, `bracket` and `blister`.

Run: kit/mapobject.sh fungal_tree     (writes fungal_tree.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from mathutils import Matrix

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/fungal_tree.png'
PALE, CAP, GLOW = 0, 1, 2
GLOW_COLOR = L(0.86, 0.70, 1.0)
MATERIALS = [dict(name='stalk', rough=0.85),
             dict(name='cap', rough=0.6),
             dict(name='glow', rough=0.5, color=GLOW_COLOR, emit=0.6)]   # the tops of the blisters really glow

HEIGHT, RADIUS = 2.4, 1.2
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())

# colours read off the sprite
VIOLET = [(0.0, L(0.70, 0.50, 0.84)), (0.45, L(0.58, 0.39, 0.72)), (0.80, L(0.44, 0.29, 0.58)), (1.0, L(0.32, 0.24, 0.50))]
CLEFT = L(0.20, 0.14, 0.34)                 # the lines between the lobes of the cap
HALO = L(0.50, 0.44, 0.90)                  # the cap around a blister
BLISTER = [(0.0, L(0.36, 0.32, 0.72)), (1.0, L(0.72, 0.60, 0.98))]   # a blister's side, foot to top
SPECK = L(0.80, 0.66, 0.98)
RIM = [(0.0, L(0.27, 0.25, 0.52)), (1.0, L(0.38, 0.33, 0.62))]
GILL, GILL_LINE = L(0.80, 0.74, 0.64), L(0.42, 0.34, 0.38)
STALK = [(0.0, L(0.56, 0.50, 0.48)), (0.12, L(0.74, 0.70, 0.60)), (0.55, L(0.86, 0.83, 0.72)), (0.80, L(0.70, 0.64, 0.60)),
         (1.0, L(0.44, 0.36, 0.42))]        # foot to the shade under the cap
GROOVE = (L(0.40, 0.33, 0.36), 0.016, 0.55)
CAP_EDGE = (L(0.30, 0.22, 0.48), 0.012, 0.4)        # on the rim and the tier only
BLUE = L(0.36, 0.35, 0.64)                  # patches of the cap that turn to blue
RIM_LIGHT = L(0.70, 0.56, 0.90)             # the pale edge where the top meets the rim

# the cap: (radius as a part of CAP_R, z) from the apex over the rim to where the gills meet the stalk
CAP_R, CAP_LOBES = 1.10, 10
CAP_TOP = [(0.27, 2.375), (0.54, 2.31), (0.78, 2.17), (0.94, 1.98), (1.0, 1.80)]
CAP_LIP, CAP_UNDER = (0.95, 1.67), [(0.62, 1.74), (0.20, 1.82)]
CAP_CENTRE, APEX = (0, 0, 2.05), 2.40
TIER_R, TIER_LOBES = 0.80, 7
TIER = [(0.22, 1.51), (0.76, 1.47), (1.0, 1.38), (0.93, 1.31), (0.22, 1.37)]   # the last two are its underside
# the stalk: (z, radius), foot to its end inside the cap
STALK_RINGS = [(FOOT, 0.42), (0.17, 0.32), (0.48, 0.25), (0.80, 0.255), (0.92, 0.33), (1.02, 0.24), (1.28, 0.255),
               (1.56, 0.32), (1.90, 0.39)]
STALK_SIDES = 10

def band(m, a, b, paint, mat, line, centre):
    """The faces between two rings of the same number of points: a quad where it is flat, else two triangles."""
    m.part(centre)
    k = len(a)
    for i in range(k):
        j = (i + 1) % k
        q = (a[i], a[j], b[j], b[i])
        n = (q[1] - q[0]).cross(q[3] - q[0])
        if n.length > 1e-9 and abs((q[2] - q[0]).dot(n.normalized())) < 0.002:
            m.face(q, paint, mat, line)
        else:
            m.face((q[0], q[1], q[2]), paint, mat, line)
            m.face((q[0], q[2], q[3]), paint, mat, line)

def lobed(lobes, depth, rng):
    """Angles and radius factors of a lobed outline, three points a lobe: the cleft and the lobe's two shoulders.
    Returns (angles, factor per point, cleft amount 0..1 per point, the cleft angles)."""
    t0 = rng.uniform(0, 2 * pi)
    edges = [t0 + 2 * pi * (i + rng.uniform(-0.16, 0.16)) / lobes for i in range(lobes)]
    ang, fac, cl = [], [], []
    for i in range(lobes):
        a, b = edges[i], edges[(i + 1) % lobes] + (2 * pi if i == lobes - 1 else 0)
        size = rng.uniform(1 - depth, 1.0)
        ang += [a, a + (b - a) * 0.27, a + (b - a) * 0.73]
        fac += [size, size, size]
        cl += [1.0, 0.0, 0.0]
    return ang, fac, cl, edges

def ring(ang, fac, cl, r, z, cleft, tr):
    """One ring of a lobed solid: radius r, pulled in by `cleft` at the clefts, at height z, moved by `tr`."""
    return [tr @ V((r * f * (1 - cleft * c) * cos(a), r * f * (1 - cleft * c) * sin(a), z)) for a, f, c in zip(ang, fac, cl)]

def cap_paints(tr, edges, spots, specks):
    """Paint functions of the cap: its top, its rim and the gills. Positions are taken back out of the cap's tilt."""
    inv = np.array(tr.inverted())
    cut = np.array(edges)
    sp = np.array([s[0] for s in spots]); sr = np.array([s[1] for s in spots])
    dk = np.array([s[0] for s in specks]); dr = np.array([s[1] for s in specks])
    def local(P):
        Q = P @ inv[:3, :3].T + inv[:3, 3]
        return Q, np.hypot(Q[:, 0], Q[:, 1]), np.arctan2(Q[:, 1], Q[:, 0])
    def cleft_dist(r, th):
        d = np.abs((th[:, None] - cut[None, :] + pi) % (2 * pi) - pi).min(axis=1)
        return d * r
    def top(P, n):
        Q, r, th = local(P)
        s = float(np.dot(np.array(n), LIGHT))
        col = ramp(VIOLET, np.clip(r / CAP_R - 0.16 * s, 0, 1))
        b = (smooth(0.15, 0.9, 0.5 + 0.3 * np.sin(Q[:, 0] * 3.1 + 1.0) * np.cos(Q[:, 1] * 2.7 - 0.6) + 0.25 * np.sin(Q[:, 0] * 5.3 - Q[:, 1] * 4.1)) * 0.38)[:, None]
        col = (col * (1 - b) + np.array(BLUE)[None, :] * b) * (1 + 0.30 * s)
        e = (smooth(0.93, 1.0, r / CAP_R) * 0.5)[:, None]
        col = col * (1 - e) + np.array(RIM_LIGHT)[None, :] * e
        k = (1 - smooth(0.0, 0.035, cleft_dist(r, th))) * smooth(0.55, 0.9, r / CAP_R) * 0.6
        col = col * (1 - k[:, None]) + np.array(CLEFT)[None, :] * k[:, None]
        d = np.linalg.norm(P[:, None, :] - sp[None, :, :], axis=2) / sr[None, :]
        d = d.min(axis=1)
        g = (np.exp(-(d / 2.0) ** 2) * 0.55)[:, None]
        col = col * (1 - g) + np.array(HALO)[None, :] * g
        g = ((1 - smooth(1.0, 1.4, d)) * 0.7)[:, None]
        col = col * (1 - g) + np.array(BLISTER[0][1])[None, :] * g
        e = (1 - smooth(0.6, 1.0, np.linalg.norm(P[:, None, :] - dk[None, :, :], axis=2) / dr[None, :])).max(axis=1)[:, None] * 0.8
        return col * (1 - e) + np.array(SPECK)[None, :] * e
    def rim(P, n):
        Q, r, th = local(P)
        s = float(np.dot(np.array(n), LIGHT))
        col = ramp(RIM, smooth(CAP_LIP[1], CAP_TOP[-1][1], Q[:, 2])) * (1 + 0.30 * s)
        k = ((1 - smooth(0.0, 0.03, cleft_dist(r, th))) * 0.6)[:, None]
        return col * (1 - k) + np.array(CLEFT)[None, :] * k
    def gills(P, n):
        Q, r, th = local(P)
        s = float(np.dot(np.array(n), LIGHT))
        k = (0.5 + 0.5 * np.cos(th * 46)) ** 3 * 0.55
        col = np.array(GILL)[None, :] * (1 - k[:, None]) + np.array(GILL_LINE)[None, :] * k[:, None]
        return col * ((0.62 + 0.38 * smooth(0.25, 1.0, r / CAP_R)) * (1 + 0.25 * s))[:, None]   # darker towards the stalk
    return top, rim, gills

def stalk_paint(axis_at):
    """The pale stalk: the ramp STALK from the foot to the shade under the cap, fine dark grooves along it."""
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        c = axis_at(P[:, 2])
        th = np.arctan2(P[:, 1] - c[:, 1], P[:, 0] - c[:, 0])
        k = ((0.5 + 0.5 * np.cos(th * 17 + 3.0 * np.sin(P[:, 2] * 5.0))) ** 6 * 0.30)[:, None]
        col = ramp(STALK, np.clip(P[:, 2] / 1.74, 0, 1)) * (1 + 0.30 * s)
        return col * (1 - k) + np.array(GROOVE[0])[None, :] * k
    return paint

def pale_paint(top, low, z0, z1):
    """A pale part (root, bracket): `low` at height z0 to `top` at z1, facets turned to the light brighter."""
    keys = [(0.0, low), (1.0, top)]
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        return ramp(keys, smooth(z0, z1, P[:, 2])) * (1 + 0.32 * s)
    return paint

def root(m, az, reach, rng, paint, fork=0.0):
    """A root: a flat-topped ridge that leaves the stalk at azimuth `az` (radians), winds over the ground and ends
    in a point `reach` from the middle. Its flanks stand on the foot plane, so nothing is open. `fork` (radians to
    the side) adds a side root."""
    out, side, up = V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0)), V((0, 0, 1))
    wob = rng.choice((-1, 1)) * rng.uniform(0.6, 1.0)
    far = reach - 0.36
    stations = [(0.14, 0.0, 0.58, 0.15), (0.36, 0.06 * wob, 0.27, 0.10), (0.36 + far * 0.35, -0.02 * wob, 0.14, 0.068),
                (0.36 + far * 0.68, -0.10 * wob, 0.07, 0.045), (reach, 0.03 * wob, FOOT, 0.0)]
    secs = []
    for d, off, h, w in stations:
        c = out * d + side * off
        secs.append([c + side * w + up * FOOT, c + side * (w * 0.36) + up * h, c - side * (w * 0.36) + up * h, c - side * w + up * FOOT])
    for s0, s1 in zip(secs, secs[1:]):
        m.part((s0[0] + s0[3] + s1[0] + s1[3]) / 4 + up * 0.03)
        for i in range(3):
            m.face((s0[i], s1[i], s0[i + 1]), paint, PALE, GROOVE)
            if (s1[i + 1] - s1[i]).length > 1e-6:
                m.face((s1[i], s1[i + 1], s0[i + 1]), paint, PALE, GROOVE)
    if fork:
        l, tl, tr_, r = secs[2]                   # the fork starts inside the root, so its open end is hidden
        c = (l + r) / 2 - out * 0.035
        dirn = out * cos(fork) + side * sin(fork)
        tip = c + dirn * rng.uniform(0.26, 0.36)
        w = V((-dirn.y, dirn.x, 0)) * 0.035
        top = (tl + tr_) / 2 - out * 0.045 - up * 0.03
        m.part(c + dirn * 0.08 + up * 0.02)
        m.face((c + w, tip, top), paint, PALE, GROOVE)
        m.face((c - w, tip, top), paint, PALE, GROOVE)

def bracket(m, axis_at, radius_at, az, z, size, rng, paint):
    """A bracket fungus: a half disc that stands `size` out of the stalk at azimuth `az` and height z. Its two ends
    and its root lie inside the stalk (which is ribbed and bent, hence well inside), so nothing is open."""
    c0, r, up = V(axis_at(np.array([z]))[0]), radius_at(z), V((0, 0, 1))
    def at(deg, rho):
        return c0 + V((cos(az + radians(deg)), sin(az + radians(deg)), 0)) * rho
    arc = [at(d, r * 0.5 if abs(d) > 60 else r + size * k * rng.uniform(0.9, 1.1)) + up * rng.uniform(-0.012, 0.012)
           for d, k in ((-64, 0), (-36, 0.62), (-12, 1.0), (14, 0.95), (38, 0.6), (64, 0))]
    top, bot = at(0, r * 0.4) + up * size * 0.5, at(0, r * 0.4) - up * size * 0.7
    m.part(at(0, r * 0.9))
    for a, b in zip(arc, arc[1:]):
        m.face((top, a, b), paint, PALE, GROOVE)
        m.face((bot, a, b), paint, PALE, None)

def blister(m, p, n, radius, rng):
    """A glowing blister on the cap at p (normal n): a low, uneven six-sided frustum whose foot is sunk into the cap; the
    sides are painted, the top is of the glow material."""
    a, e1, e2 = frame(n)
    t0 = rng.uniform(0, 2 * pi)
    stretch = rng.uniform(1.0, 1.35)
    offs = []
    for i in range(6):
        t, r = t0 + (i + rng.uniform(-0.2, 0.2)) * pi / 3, radius * rng.uniform(0.85, 1.12)
        offs.append(e1 * (r * stretch * cos(t)) + e2 * (r / stretch * sin(t)))
    lo = [p - a * 0.05 + o for o in offs]
    hi = [p + a * (0.015 + radius * 0.16) + o * 0.6 for o in offs]
    m.part(p - a * 0.04)
    b, an, h = np.array(p - a * 0.02), np.array(a), 0.035 + radius * 0.16
    def paint(P, n):
        return ramp(BLISTER, np.clip((P - b) @ an / h, 0, 1))
    for i in range(6):
        m.face((lo[i], lo[(i + 1) % 6], hi[(i + 1) % 6], hi[i]), paint, CAP, None)
    m.face(hi, None, GLOW, None)

def cap_surface(rings_, col, row):
    """A point on the cap between its rings (row, a float) and columns (col, a float), and the outward normal there."""
    k = len(rings_[0])
    def at(c, r):
        c0, r0 = int(c) % k, min(int(r), len(rings_) - 2)
        fc, fr = c - int(c), r - r0
        a = rings_[r0][c0].lerp(rings_[r0][(c0 + 1) % k], fc)
        b = rings_[r0 + 1][c0].lerp(rings_[r0 + 1][(c0 + 1) % k], fc)
        return a.lerp(b, fr)
    p = at(col, row)
    n = (at(col + 0.05, row) - at(col - 0.05, row)).cross(at(col, min(row + 0.05, len(rings_) - 1)) - at(col, max(row - 0.05, 0)))
    if n.dot(p - V(CAP_CENTRE)) < 0:
        n = -n
    return p, n.normalized()

def build_stalk(m, rng):
    """The stalk; returns (axis_at(z array) -> N x 3, radius_at(z))."""
    ph, amp = rng.uniform(0, 2 * pi), 0.045
    def axis_at(z):
        z = np.asarray(z, dtype=float)
        w = amp * np.sin(z * 2.2 + 0.4) * smooth(0.0, 0.6, z)
        return np.stack([w * cos(ph), w * sin(ph), z], axis=1)
    def radius_at(z):
        return float(np.interp(z, [s[0] for s in STALK_RINGS], [s[1] for s in STALK_RINGS]))
    t0 = rng.uniform(0, 2 * pi)
    ang = [t0 + 2 * pi * (i + rng.uniform(-0.2, 0.2)) / STALK_SIDES for i in range(STALK_SIDES)]
    rib = [rng.uniform(0.84, 0.94) if i % 2 else rng.uniform(1.0, 1.1) for i in range(STALK_SIDES)]
    paint = stalk_paint(axis_at)
    prev = None
    for z, r in STALK_RINGS:
        c = V(axis_at([z])[0])
        cur = [c + V((r * f * cos(a), r * f * sin(a), 0)) for a, f in zip(ang, rib)]
        if prev:
            band(m, prev[1], cur, paint, PALE, GROOVE, (prev[0] + c) / 2)
        prev = (c, cur)
    return axis_at, radius_at

def build_cap(m, rng, top_at):
    """The cap with its gills and blisters, tilted a little about `top_at`, the stalk's end."""
    tr = Matrix.Translation(top_at) @ Matrix.Rotation(radians(5.0), 4, V((cos(2.3), sin(2.3), 0))) @ Matrix.Translation(-V((0, 0, 1.8)))
    ang, fac, cl, edges = lobed(CAP_LOBES, 0.07, rng)
    top = [ring(ang, fac, cl, f * CAP_R, z, 0.085 * smooth(0.3, 1.0, f), tr) for f, z in CAP_TOP]
    lip = ring(ang, fac, cl, CAP_LIP[0] * CAP_R, CAP_LIP[1], 0.085, tr)
    under = [ring(ang, fac, cl, f * CAP_R, z, 0.03, tr) for f, z in CAP_UNDER]
    centre, apex = tr @ V(CAP_CENTRE), tr @ V((0, 0, APEX))
    cols = len(ang)
    spots = []
    for i in range(16):                     # blisters: large and small, on the lobes, none on a cleft
        col = ((i * 7) % CAP_LOBES) * 3 + rng.uniform(1.25, 1.75)
        row = [2.9, 1.4, 3.45, 2.2, 0.6, 3.1, 1.9, 0.25][i % 8] + rng.uniform(-0.15, 0.15)
        p, n = cap_surface(top, col, row)
        spots.append((p, [0.15, 0.06, 0.11, 0.17, 0.075, 0.13, 0.05, 0.10][(i * 3) % 8] * rng.uniform(0.9, 1.1), n))
    specks = []
    for _ in range(46):
        p, _n = cap_surface(top, rng.uniform(0, cols), rng.uniform(0.0, 3.6))
        specks.append((p, rng.uniform(0.018, 0.034)))
    p_top, p_rim, p_gill = cap_paints(tr, edges, [(tuple(p), r * 1.0) for p, r, _ in spots], [(tuple(p), r) for p, r in specks])
    m.part(centre)
    for i in range(cols):
        m.face((apex, top[0][i], top[0][(i + 1) % cols]), p_top, CAP, None)
    for a, b in zip(top, top[1:]):
        band(m, a, b, p_top, CAP, None, centre)
    band(m, top[-1], lip, p_rim, CAP, CAP_EDGE, centre)
    band(m, lip, under[0], p_gill, PALE, None, centre)
    band(m, under[0], under[1], p_gill, PALE, None, centre)
    for p, r, n in spots:
        blister(m, p, n, r, rng)

def build_tier(m, rng, at):
    """The small second tier under the cap: violet above, gills below."""
    tr = Matrix.Translation(at) @ Matrix.Rotation(radians(-6.0), 4, V((cos(0.6), sin(0.6), 0))) @ Matrix.Translation(-V((0, 0, 1.41)))
    ang, fac, cl, edges = lobed(TIER_LOBES, 0.14, rng)
    rs = [ring(ang, fac, cl, f * TIER_R, z, 0.10 * smooth(0.4, 1.0, f), tr) for f, z in TIER]
    centre = tr @ V((0, 0, 1.41))
    inv = np.array(tr.inverted())
    def top(P, n):
        Q = P @ inv[:3, :3].T + inv[:3, 3]
        s = float(np.dot(np.array(n), LIGHT))
        return ramp(VIOLET, np.clip(0.35 + 0.65 * np.hypot(Q[:, 0], Q[:, 1]) / TIER_R - 0.16 * s, 0, 1)) * (0.92 + 0.28 * s)
    def under(P, n):
        Q = P @ inv[:3, :3].T + inv[:3, 3]
        k = ((0.5 + 0.5 * np.cos(np.arctan2(Q[:, 1], Q[:, 0]) * 30)) ** 3 * 0.5)[:, None]
        return (np.array(GILL)[None, :] * (1 - k) + np.array(GILL_LINE)[None, :] * k) * 0.72
    band(m, rs[0], rs[1], top, CAP, CAP_EDGE, centre)
    band(m, rs[1], rs[2], top, CAP, CAP_EDGE, centre)
    band(m, rs[2], rs[3], flat(RIM[0][1]), CAP, CAP_EDGE, centre)
    band(m, rs[3], rs[4], under, PALE, None, centre)

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    axis_at, radius_at = build_stalk(m, rng)
    root_paint = pale_paint(L(0.82, 0.78, 0.67), L(0.52, 0.45, 0.44), FOOT, 0.30)
    n = v['roots']
    for i in range(n):
        az = 2 * pi * (i + rng.uniform(-0.25, 0.25)) / n
        root(m, az, rng.uniform(0.62, 0.98), rng, root_paint, fork=rng.choice((-0.7, 0.7)) if i % 2 == 0 else 0.0)
    bracket_paint = pale_paint(L(0.90, 0.87, 0.76), L(0.60, 0.54, 0.52), 0.3, 1.3)
    for az, z, size in v['brackets']:
        bracket(m, axis_at, radius_at, radians(az), z, size, rng, bracket_paint)
    build_tier(m, rng, V(axis_at([1.41])[0]))
    build_cap(m, rng, V(axis_at([1.8])[0]))
    lo, hi = m.bounds()
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

# brackets: (azimuth in degrees, height, size)
VARIANTS = {'': dict(seed=7, roots=9, brackets=[(250, 0.60, 0.21), (305, 1.14, 0.16), (35, 0.66, 0.19), (130, 1.12, 0.20),
                                               (185, 0.50, 0.17)])}

run(__file__, 'fungal_tree', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=1500, half=(RADIUS, RADIUS), height=HEIGHT, frame=(3.1, 1.0))
