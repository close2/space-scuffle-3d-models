"""Pipe segment: a broken industrial pipe lying on its side. A bolted flange closes one end, a raised collar sits
before the other, which is torn open into a jagged mouth; two bent rods hang out of it, two shards lie beside it.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.3, radius 0.6, 300 triangles. A small
decoration that the game turns to any direction: the lathe goes all round, the flange end carries a painted bore.
Triangles go into the silhouette (flange, collar, jagged mouth); straps, seams, rivets, bolts, rust and the dark
inside are painted. The mouth is torn back furthest on top, so that the match camera looks into the dark pipe.
Sprite: pipe_segment.png.

Run: kit/mapobject.sh pipe_segment     (writes pipe_segment.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/pipe_segment.png'
MATERIALS = [dict(name='metal', rough=0.8)]
HEIGHT, RADIUS = 0.3, 0.6
N = 12                                   # sides of the lathe; a corner points straight down and one straight up
RF, RC, RB = 0.180, 0.163, 0.140         # radius of the flange, of the collar, of the pipe
ZC = FOOT + RF                           # height of the axis: the flange stands on the foot plane and ends at 0.31
S0, S1, S2, S3 = -0.520, -0.450, 0.170, 0.255   # along the axis: flange from S0 to S1, collar from S2 to S3
STRAP = (-0.21, -0.12)                   # painted strap round the middle
YAW = -40.0                              # the mouth points to the right and a little to the front, as in the sprite

A = V((cos(radians(YAW)), sin(radians(YAW)), 0.0))    # the axis, from the flange to the mouth
B = V((0, 0, 1)).cross(A)                             # level, across the pipe
Z = V((0, 0, 1))
O = V((0, 0, ZC))
nA, nB, nO = np.array(A), np.array(B), np.array(O)
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())  # the painted light: upper front left

# colours read off the sprite
TEAL, STEEL = L(0.40, 0.53, 0.50), L(0.52, 0.50, 0.45)       # the two tones of the pipe wall
BAND_A, BAND_B = L(0.54, 0.50, 0.44), L(0.38, 0.35, 0.32)    # flange, collar, strap
RUST, RUST_D = L(0.52, 0.30, 0.19), L(0.27, 0.16, 0.11)
WEAR = np.array(L(0.80, 0.76, 0.67))                                   # worn edges, rivets, bolt heads
DARK, INSIDE = L(0.06, 0.045, 0.04), L(0.30, 0.17, 0.11)     # deep in the pipe, and its rusty wall near the mouth
COPPER, COPPER_D = L(0.80, 0.47, 0.22), L(0.42, 0.22, 0.12)

# ------------------------------------------------------------------ paint helpers
def _hash(i, j, k, seed):
    h = ((i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 7919)) & 0xffffff
    h = ((h ^ (h >> 11)) * 1274126177) & 0xffffff
    return ((h ^ (h >> 9)) & 0xffff) / 65535.0

def noise(P, freq, seed=0):
    """Smooth value noise in 0..1 at the points P (N x 3), `freq` cells per metre."""
    Q = np.asarray(P, dtype=float) * freq + 100.0
    I = np.floor(Q).astype(np.int64)
    F = Q - I
    F = F * F * (3 - 2 * F)
    out = np.zeros(len(Q))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (F[:, 0] if dx else 1 - F[:, 0]) * (F[:, 1] if dy else 1 - F[:, 1]) * (F[:, 2] if dz else 1 - F[:, 2])
                out += w * _hash(I[:, 0] + dx, I[:, 1] + dy, I[:, 2] + dz, seed)
    return out

def mix(a, b, k):
    k = np.asarray(k, dtype=float)[:, None]
    return a * (1 - k) + b * k

def near(d, w):
    """1 on the line d = 0, falling to 0 at the distance w."""
    return 1 - smooth(0.0, w, np.abs(d))

def metal(P, nrm, a, b, rust=0.0):
    """Painted metal between the tones a and b with patches of rust (more with `rust`), lit by the painted light
    along the normals `nrm` (one, or one per point) and darker towards the ground."""
    c = mix(np.array(a), np.array(b), noise(P, 6.0, 11))
    patch = 0.45 * noise(P, 6.0, 3) + 0.35 * noise(P, 15.0, 4) + 0.20 * noise(P, 38.0, 6)
    c = mix(c, mix(np.array(RUST_D), np.array(RUST), noise(P, 24.0, 7)), smooth(0.51 - rust, 0.56 - rust, patch))
    c = c * (1 - 0.35 * near(patch - 0.50 + rust, 0.012))[:, None]        # flaking paint has a dark edge
    lit = np.broadcast_to(np.asarray(nrm, dtype=float) @ LIGHT, (len(P),))
    c = mix(c, WEAR, 0.22 * smooth(0.84, 0.98, lit))                      # a worn, pale streak where the light falls
    return c * ((0.40 + 0.62 * lit) * (0.58 + 0.42 * smooth(FOOT, 0.12, P[:, 2])))[:, None]

def cyl(P):
    """Pipe coordinates of the points P: along the axis, across, up from the axis, distance from the axis, the
    normals pointing away from the axis."""
    d = P - nO
    s, y, z = d @ nA, d @ nB, d[:, 2]
    r = np.maximum(np.hypot(y, z), 1e-6)
    return s, y, z, r, (np.outer(y, nB) + np.outer(z, np.array(Z))) / r[:, None]

def dots(c, u, v, pitch_u, r, colour=WEAR):
    """Rivet heads: pale dots of radius r every pitch_u along u on the line v = 0, each with a dark rim."""
    du = (u + pitch_u / 2) % pitch_u - pitch_u / 2
    d = np.hypot(du, v)
    c = c * (1 - 0.5 * (near(d - r * 1.5, r * 0.6)))[:, None]
    return mix(c, np.array(colour) * (0.75 + 0.25 * (-du - v > 0))[:, None], 1 - smooth(r * 0.7, r, d))

def wall_paint(P, n):
    """The pipe wall from the flange to the mouth: teal paint and rust, a strap with rivets, seams, a worn tear."""
    s, y, z, r, rad = cyl(P)
    arc = np.arctan2(y, -z) * RB                       # metres round the pipe, 0 underneath
    c = metal(P, rad, TEAL, STEEL, 0.02 + 0.16 * smooth(0.25, 0.55, s))
    strap = (s > STRAP[0]) & (s < STRAP[1])
    c = np.where(strap[:, None], metal(P, rad, BAND_A, BAND_B, -0.04) * 1.05, c)
    for e in STRAP:
        c = c * (1 - 0.6 * near(s - e, 0.008))[:, None]
        c = mix(c, np.array(WEAR) * 0.8, 0.45 * near(s - e - (0.008 if e == STRAP[0] else -0.008), 0.005))
    c = c * (1 - 0.5 * near(s + 0.34, 0.006) - 0.5 * near(s - 0.03, 0.006))[:, None]          # ring seams
    c = c * (1 - 0.5 * near(arc - 0.33, 0.006) * (s < STRAP[0]) - 0.5 * near(arc + 0.30, 0.006) * (s > STRAP[1]))[:, None]
    pitch = 2 * pi * RB / N
    c = np.where(strap[:, None], dots(c, arc + pitch / 2, s - sum(STRAP) / 2, pitch, 0.011), c)
    return c * (1 - 0.35 * near(s - S2, 0.02) - 0.35 * near(s - S1, 0.02))[:, None]   # shade under collar and flange

def band_paint(lo, hi, rust=0.0):
    """Rim of the flange or of the collar, between lo and hi along the axis: darker steel with worn edges."""
    def paint(P, n):
        s, y, z, r, rad = cyl(P)
        c = metal(P, rad, BAND_A, BAND_B, rust)
        return mix(c, np.array(WEAR) * (0.55 + 0.45 * np.clip(rad @ LIGHT, 0, 1))[:, None],
                   0.7 * np.maximum(near(s - lo, 0.011), near(s - hi, 0.011)))
    return paint

def step_paint(r_bolts=None, bore=None):
    """A face across the axis: the sides of the collar and of the flange. r_bolts: eight painted bolt heads at this
    distance from the axis. bore: radius of the painted dark opening (the closed end of the flange)."""
    def paint(P, n):
        s, y, z, r, rad = cyl(P)
        c = metal(P, n, BAND_A, BAND_B, 0.06) * (0.85 + 0.15 * smooth(RB, RF, r))[:, None]
        if r_bolts:
            ang = np.arctan2(z, y)
            c = dots(c, ang * r_bolts, r - r_bolts, 2 * pi * r_bolts / 8, 0.013)
        if bore:
            c = mix(c, np.array(WEAR) * 0.7, 0.6 * near(r - bore - 0.012, 0.009))
            deep = mix(np.array(INSIDE) * 0.5, np.array(DARK), smooth(bore, bore * 0.35, r + 0.5 * z))
            c = mix(c, deep, 1 - smooth(bore - 0.006, bore + 0.002, r))
        return c
    return paint

def seg_dist(P, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)

def tear_paint(a, b):
    """Outside of the torn end: the wall paint, rustier, with bare metal along the tear from a to b."""
    def paint(P, n):
        d = seg_dist(P, a, b)
        c = mix(wall_paint(P, n), np.array(RUST_D), 0.5 * (1 - smooth(0.0, 0.07, d)))
        return mix(c, np.array(WEAR), 0.75 * (1 - smooth(0.004, 0.016, d)))
    return paint

def inside_paint(a, b):
    """Inside of the pipe: rusty near the tear from a to b, black further in; the wall's thickness is a pale line."""
    def paint(P, n):
        s, y, z, r, rad = cyl(P)
        d = seg_dist(P, a, b)
        c = mix(np.array(INSIDE), np.array(RUST), 0.5 * noise(P, 20.0, 5))
        c = mix(c, np.array(DARK), smooth(0.02, 0.24, d)) * (0.75 - 0.35 * rad[:, 2])[:, None]   # the floor catches light
        return mix(c, np.array(WEAR) * 0.9, 1 - smooth(0.006, 0.013, d))
    return paint

def rod_paint(P, n):
    lit = max(0.0, float(np.dot(np.array(n), LIGHT)))
    return mix(np.array(COPPER_D), np.array(COPPER), 0.35 + 0.65 * lit * noise(P, 30.0, 2) ** 0.5)

def shard_paint(P, n):
    return metal(P, n, TEAL, STEEL, 0.10)

def shard_back(P, n):
    return mix(np.array(INSIDE), np.array(RUST_D), noise(P, 20.0, 5)) * (0.8 + 0.3 * max(0.0, float(np.dot(np.array(n), LIGHT))))

# ------------------------------------------------------------------ parts
def put(m, pts, want, paint):
    """Adds a flat face whose normal points along `want` (the kit turns faces away from the part's centre)."""
    pts = [V(p) for p in pts]
    m.part(sum(pts, V((0, 0, 0))) / len(pts) - V(want).normalized())
    m.face(pts, paint, 0)

def at(s, k, r):
    """Point of the lathe: s along the axis, corner k of N (corner 0 is underneath), r from the axis."""
    th = 2 * pi * k / N
    return O + A * s + (B * sin(th) - Z * cos(th)) * r

def radial(k):
    th = 2 * pi * k / N
    return B * sin(th) - Z * cos(th)

def lathe(m, s0, r0, s1, r1, paint):
    """N faces of the outside between the rings (s0, r0) and (s1, r1), s1 >= s0."""
    for k in range(N):
        want = A * (r0 - r1) + radial(k + 0.5) * (s1 - s0)
        put(m, (at(s0, k, r0), at(s0, k + 1, r0), at(s1, k + 1, r1), at(s1, k, r1)), want, paint)

def disc(m, s, r, want, paint):
    put(m, [at(s, k, r) for k in range(N)], want, paint)

def rod(m, path, r, paint):
    """A bar of triangular section along the points `path` (pipe coordinates s, across, up), closed at its far end.
    Its near end is open and must lie inside the pipe."""
    pts = [O + A * p[0] + B * p[1] + Z * p[2] for p in path]
    a, e1, e2 = frame(pts[-1] - pts[0])
    offs = [(e1 * cos(t) + e2 * sin(t)) * r for t in (0.5, 0.5 + 2 * pi / 3, 0.5 + 4 * pi / 3)]
    for p, q in zip(pts, pts[1:]):
        for j in range(3):
            o0, o1 = offs[j], offs[(j + 1) % 3]
            put(m, (p + o0, p + o1, q + o1, q + o0), o0 + o1, paint)
    put(m, [pts[-1] + o for o in offs], a, paint)

def shard(m, s, y, turn, size, rng, thick=0.014):
    """A torn piece of the pipe wall lying on the ground at (s, across): a strip bent once, a closed solid, since
    the game draws one side of a face only."""
    c = O + A * s + B * y
    c.z = 0.0
    u = V((cos(turn), sin(turn), 0.0))
    w = V((-u.y, u.x, 0.0))
    rows = []
    for t, lift in ((-1.0, -0.018), (0.1, 0.070), (1.0, 0.004)):
        rows.append([c + u * (t * size * rng.uniform(0.85, 1.1)) + w * (side * size * rng.uniform(0.45, 0.75))
                     + Z * (lift + rng.uniform(-0.006, 0.006)) for side in (-1, 1)])
    down = Z * -thick
    for (p0, p1), (q0, q1) in zip(rows, rows[1:]):
        for tri in ((p0, p1, q1), (p0, q1, q0)):
            nrm = (tri[1] - tri[0]).cross(tri[2] - tri[0])
            up = nrm if nrm.z > 0 else -nrm
            put(m, tri, up, shard_paint)
            put(m, [p + down for p in tri], -up, shard_back)
    rim = [r[0] for r in rows] + [r[1] for r in reversed(rows)]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        out = (p + q) / 2 - c
        put(m, (p, q, q + down, p + down), V((out.x, out.y, 0.0)), flat(WEAR * 0.45))

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    # the outside, from the closed flange end to the collar
    disc(m, S0, RF, -A, step_paint(r_bolts=0.160, bore=0.105))
    lathe(m, S0, RF, S1, RF, band_paint(S0, S1, 0.02))
    lathe(m, S1, RF, S1, RB, step_paint(r_bolts=0.160))
    lathe(m, S1, RB, S2, RB, wall_paint)
    lathe(m, S2, RB, S2, RC, step_paint())
    lathe(m, S2, RC, S3, RC, band_paint(S2, S3, 0.06))
    lathe(m, S3, RC, S3, RB, step_paint())
    # the torn end: every corner ends somewhere else, the top is torn back furthest
    lo, hi = v['mouth']
    ends = []
    for k in range(N):
        up = 0.5 - 0.5 * cos(2 * pi * (k - v['bite']) / N)          # 0 at the corner `bite`, 1 opposite: on top, in front
        ends.append(hi - (hi - lo) * up ** 1.2 + (0.04 if k % 2 else -0.025) * (1 - 0.5 * up) + rng.uniform(-0.012, 0.012))
    back, r_back = v['deep'], RB * 0.84
    for k in range(N):
        j = (k + 1) % N
        e0, e1 = at(ends[k], k, RB), at(ends[j], j, RB)
        put(m, (at(S3, k, RB), at(S3, j, RB), e1, e0), radial(k + 0.5), tear_paint(e0, e1))
        put(m, (at(back, k, r_back), at(back, j, r_back), e1, e0), -radial(k + 0.5), inside_paint(e0, e1))
    disc(m, back, r_back, A, flat(DARK))
    for path in v['rods']:
        rod(m, path, 0.013, rod_paint)
    for s, y, turn, size in v['shards']:
        shard(m, s, y, turn, size, rng)
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, m.bounds()[1].z), flush=True)
    return m

# mouth: where the tear ends along the axis, on top .. underneath. deep: where the painted black disc closes the inside.
# rods: paths in pipe coordinates (along, across, up from the axis). shards: (along, across, turn, half length).
VARIANTS = {'': dict(seed=3, mouth=(0.290, 0.500), bite=1.2, deep=-0.02,
    rods=[((0.20, -0.050, -0.095), (0.47, -0.065, -0.090), (0.570, -0.030, -0.040)),
          ((0.20, 0.075, -0.050), (0.45, 0.085, -0.055), (0.555, 0.110, -0.105))],
    shards=[(0.36, -0.300, 0.5, 0.080), (0.06, 0.310, 2.3, 0.065)])}

run(__file__, 'pipe_segment', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=300, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.5, 0.1))
