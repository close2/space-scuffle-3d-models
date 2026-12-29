"""Psi Pylon Dome (cosmic_enclave power pylon, footprint 2 x 2 cells = 2 x 2 m): a small silver and violet pedestal
with four buttress feet toward the corners of the footprint and a cup holding a glowing pool; above it floats a tall
facetted violet crystal inside a floating cage of two silver rings (one level with a violet band, one tilted) and five
curved silver blades of different heights with glowing diamond gems. The numbers below lay the model out with a cage
3.4 m wide; SCALE shrinks the finished model, its bones and the clips' offsets so that the cage fits the footprint.
Run: ../../kit/unit.sh buildings/psi_pylon_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
The crystal, the gems and the pool are unpainted emissive materials that take their tones from vertex colours.
Idle: the crystal bobs, sways and pulses, the rings wobble like spun coins, the blades breathe, a pulse runs over
the gems and two sets of three small shards orbit the crystal (each set turns a third of a turn per loop).
Construct: the feet push out of the pedestal, the cup rises and lights, the crystal grows out of the pool and
climbs, the rings open out of the crystal, the blades unfold from it one by one, then the gems and shards light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit, json
from math import hypot

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.62, 0.62, 0.66); SILVER_L = L(0.82, 0.82, 0.86); SILVER_D = L(0.38, 0.37, 0.44); DARK = L(0.20, 0.17, 0.27)
PUR = L(0.46, 0.27, 0.66); PUR_L = L(0.62, 0.42, 0.80); PUR_D = L(0.30, 0.17, 0.46)
CR_DEEP = L(0.30, 0.12, 0.72); CR_MID = L(0.60, 0.22, 0.90); CR_BRIGHT = L(0.90, 0.55, 1.0)
GEM_D = L(0.50, 0.14, 0.82); GEM_L = L(0.90, 0.56, 1.0)
PLATE, CRYSTAL, GEM, HOT = range(4)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.55),
    dict(name='Crystal', emit=0.5, rough=0.25, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.9, rough=0.25, paint=False),                         # gems, pool and shards
    dict(name='Hot', color=L(0.93, 0.78, 1.0), emit=1.2, rough=0.3),             # veins in the crystal
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres, before SCALE)
SCALE = 0.56                      # every length below is in layout metres; the model, bones and clip offsets are shrunk by this
VIEW = -60 * D                    # the artwork's viewer stands where the game camera stands; angles below are from there
ZB = 1.3                          # the pedestal was laid out lower and is stretched upward by this factor
LIFT = 0.25                       # and everything that floats was laid out this much lower
POOL_Z = 0.88 * ZB
TIP0, TIP1 = 1.45 + LIFT, 5.35 + LIFT           # the crystal's lower and upper point
RING_Z, RING_R = 2.80 + LIFT, 1.60       # the level ring
RB_Z, RB_R, RB_TILT, RB_AZ = 3.05 + LIFT, 1.40, 22 * D, VIEW   # the tilted ring: high on the viewer's right
FEET = [45 * D + i * pi / 2 for i in range(4)]
# blades: (angle from the viewer in degrees, [(z, radius, half width)], [(gem z, gem half width, gem half height)])
BLADES = [
    (-50, [(1.15, 0.80, 0.03), (1.70, 1.25, 0.22), (2.60, 1.60, 0.30), (3.40, 1.58, 0.22), (3.95, 1.42, 0.03)], [(2.55, 0.10, 0.23)]),
    (55, [(1.20, 0.82, 0.03), (1.80, 1.28, 0.20), (2.80, 1.62, 0.30), (3.90, 1.55, 0.25), (4.60, 1.32, 0.14), (5.00, 1.15, 0.02)],
     [(3.20, 0.10, 0.22), (1.78, 0.06, 0.12)]),
    (125, [(2.00, 1.35, 0.03), (2.80, 1.60, 0.22), (3.80, 1.50, 0.20), (4.70, 1.20, 0.02)], [(3.00, 0.08, 0.18)]),
    (-140, [(2.30, 1.45, 0.03), (3.00, 1.62, 0.24), (4.00, 1.55, 0.28), (4.80, 1.30, 0.24), (5.30, 0.95, 0.14), (5.55, 0.62, 0.02)],
     [(4.30, 0.10, 0.22)]),
    (-95, [(2.50, 1.50, 0.03), (3.00, 1.62, 0.16), (3.50, 1.58, 0.14), (3.90, 1.45, 0.02)], []),
]
BLADES = [(phi, [(z + LIFT, r, w * 1.4) for z, r, w in keys], [(z + LIFT, a * 1.45, c * 1.45) for z, a, c in gs]) for phi, keys, gs in BLADES]
NB = len(BLADES)
GEMS = [(i, j) for i, (_, _, gs) in enumerate(BLADES) for j in range(len(gs))]

def blade_path(i):
    """The blade's centre line and half widths, resampled, and its outward direction."""
    phi, keys, _ = BLADES[i]
    a = VIEW + phi * D
    k = 4 * len(keys) - 3
    pts = cr([P(r, a, z) for z, r, _ in keys], k)
    ws = [max(w[0], 0.02) for w in cr([V((w, 0)) for _, _, w in keys], k)]
    return a, pts, ws

def blade_at(i, z):
    """Point on the blade's outer face at height z, and the outward normal there."""
    a, pts, ws = blade_path(i)
    j = min(range(len(pts)), key=lambda j: abs(pts[j].z - z))
    tg = (pts[min(j + 1, len(pts) - 1)] - pts[max(j - 1, 0)]).normalized()
    n = (rad(a) - tg * rad(a).dot(tg)).normalized()
    return pts[j] + n * (0.03 + 0.14 * ws[j]), n, tg

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for i, a in enumerate(FEET):
    bone('foot%d' % i, P(0.40, a, 0.28 * ZB), P(0.55, a, 0.28 * ZB), 'root')
bone('cup', (0, 0, 0.52 * ZB), (0, 0, 0.70 * ZB), 'root')
bone('prongs', (0, 0, 0.84 * ZB), (0, 0, 0.94 * ZB), 'cup')
bone('bgems', (0, 0, 0.30), (0, 0, 0.40), 'root')
bone('pool', (0, 0, 0.84 * ZB), (0, 0, 0.94 * ZB), 'cup')
bone('crystal', (0, 0, TIP0), (0, 0, TIP0 + 0.4), 'root')
bone('ring_a', (0, 0, RING_Z), (0, 0, RING_Z + 0.2), 'root')
bone('ring_b', (0, 0, RB_Z), (0, 0, RB_Z + 0.2), 'root')
bone('ring_gem', P(RB_R - 0.02, VIEW, RB_Z), P(RB_R + 0.08, VIEW, RB_Z), 'ring_b')
for i, (_, keys, gs) in enumerate(BLADES):
    zc = gs[0][0] if gs else 3.2 + LIFT
    bone('blade%d' % i, (0, 0, zc), (0, 0, zc + 0.2), 'root')
    for j, (z, _, _) in enumerate(gs):
        p, n, _ = blade_at(i, z)
        bone('gem%d_%d' % (i, j), p - n * 0.03, p + n * 0.07, 'blade%d' % i)
bone('orbit', (0, 0, 3.75 + LIFT), (0, 0, 3.95 + LIFT), 'root')
bone('orbit2', (0, 0, 2.30 + LIFT), (0, 0, 2.50 + LIFT), 'root')
for _n, (_h, _t, _p) in list(BONES.items()):
    BONES[_n] = (_h * SCALE, _t * SCALE, _p)

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def poly(b, pts, cols, bone_, mat):
    """A flat-shaded polygon with its own vertices and a colour per corner."""
    pts = [V(p) for p in pts]
    u = (pts[1] - pts[0]).normalized()
    n = u.cross(pts[2] - pts[0]).normalized()
    v = n.cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)

def gem(b, p, n, up, a, c, frame_bone, gem_bone, frame=SILVER):
    """A glowing diamond-shaped gem, a across and c along `up` (half sizes), in a raised silver setting on a surface
    through p with normal n."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.03, p + n * 0.022, p + n * 0.034], [(a * 1.75, c * 1.6), (a * 1.75, c * 1.6), (a * 1.25, c * 1.25)], frame_bone,
           lambda t, th, co: mix(frame, SILVER_L, t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.02, p + n * 0.04, p + n * 0.062], [(a, c), (a, c), (a * 0.42, c * 0.42)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.75 + 0.25 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m (colour functions still see
    the untransformed position). Blocks nest: the inner matrix is applied first."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.012, 0.0), (0.92, 0.0), (0.92, 0.10), (0.88, 0.14), (0.012, 0.14)], 'root',
          lambda t, th, co: mix(SILVER_D, SILVER, 0.3 + 0.7 * ss(0.0, 0.13, co.z)), n=32)
    def dome(t, th, co):   # violet with darker arched panels between the feet, dark where only Construct sees it
        if hypot(co.x, co.y) < 0.45:
            return DARK
        return mix(PUR, PUR_D, 0.8 * ss(0.55, 0.9, abs(cos(2 * th))) * ss(0.42, 0.22, co.z))
    lathe(b, [(0.012, 0.14), (0.86, 0.14), (0.83, 0.28), (0.72, 0.42), (0.61, 0.50), (0.012, 0.50)], 'root', dome, n=32)
    lathe(b, [(0.012, 0.50), (0.64, 0.50), (0.64, 0.555), (0.59, 0.60), (0.012, 0.60)], 'root',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.3 else mix(SILVER, SILVER_L, ss(0.5, 0.6, co.z)), n=32)
    nrm = (rad(0) * 0.53 + Z * 0.85).normalized()
    for i, a in enumerate(FEET):
        bn = 'foot%d' % i
        n = (rad(a) * 0.53 + Z * 0.85).normalized()
        b.tube([P(0.46, a, 0.60), P(0.70, a, 0.46), P(0.94, a, 0.31), P(1.13, a, 0.19)], [(0.13, 0.09), (0.18, 0.11), (0.215, 0.13), (0.215, 0.13)],
               bn, edge(SILVER, SILVER_L, 0.7), n=12, up=n, e=6, capk=0.05)
        box(b, P(0.88, a, 0.075), P(1.19, a, 0.075), 0.222, 0.075, bn, edge(SILVER, SILVER_L, 0.8), Z, e=6, n=12, bev=0.2)   # the toe: the footprint's corner
        box(b, P(0.60, a, 0.50), P(0.82, a, 0.50), 0.085, 0.06, bn, edge(PUR, PUR_L, 0.8), n, e=6, n=8, bev=0.2)
        gem(b, P(0.90, a, 0.335) + n * 0.125, n, (rad(a) * 0.85 - Z * 0.53), 0.075, 0.14, bn, 'bgems')
    for i in range(4):   # a small diamond on the dome between the feet
        a = i * pi / 2
        n = (rad(a) * 0.9 + Z * 0.45).normalized()
        gem(b, P(0.80, a, 0.32), n, Z, 0.032, 0.06, 'root', 'bgems', frame=SILVER_L)

def build_cup(b):
    lathe(b, [(0.012, 0.58), (0.40, 0.58), (0.33, 0.67), (0.40, 0.76), (0.012, 0.76)], 'cup',
          lambda t, th, co: mix(PUR_D, DARK, 0.5 + 0.5 * cos(8 * th)), n=24)
    lathe(b, [(0.012, 0.74), (0.44, 0.74), (0.56, 0.82), (0.56, 0.905), (0.51, 0.935), (0.44, 0.87), (0.012, 0.87)], 'cup',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.4 else mix(SILVER, SILVER_L, ss(0.80, 0.93, co.z)), n=32)
    for i in range(4):   # four claws round the pool
        a = i * pi / 2
        b.tube([P(0.50, a, 0.76), P(0.60, a, 0.88), P(0.585, a, 1.00), P(0.47, a, 1.09)], [(0.10, 0.045), (0.09, 0.045), (0.07, 0.04), (0.03, 0.02)],
               'prongs', edge(SILVER, SILVER_L, 0.6), n=8, up=rad(a), e=5, k=7, capk=0.3)
    b.tube([(0, 0, 0.86), (0, 0, 0.89), (0, 0, 0.92)], [0.45, 0.43, 0.26], 'pool',
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.46, 0.05, hypot(co.x, co.y)) * (0.8 + 0.2 * sin(3 * th))), n=20, up=X, mat=GEM,
           caps=(False, True), capk=0.15)

# the crystal: six unequal sides, rings of corners at uneven heights so that the facets are irregular
C_ANG = [8, 62, 128, 185, 243, 304]
C_RK = [1.0, 0.93, 1.04, 0.96, 1.05, 0.90]
C_DZ = ([0.04, -0.05, 0.03, 0.0, -0.04, 0.05], [0.50, -0.40, 0.30, -0.50, 0.45, -0.25], [0.10, -0.15, 0.12, -0.08, 0.15, -0.12])
C_TIPS = (V((0.02, 0.0, TIP0)), V((-0.03, 0.04, TIP1)))

def crystal_rings():
    rings = []
    for lvl, (z, r, da) in enumerate(((1.86, 0.36, 0), (3.05, 0.0, 7), (4.52, 0.66, 0))):
        ring = []
        for i in range(6):
            zz = z + C_DZ[lvl][i] + LIFT
            rr = r if r else (0.36 + (0.66 - 0.36) * (zz - LIFT - 1.86) / (4.52 - 1.86)) * 1.04
            ring.append(P(rr * C_RK[i], (C_ANG[i] + da * (1 if i % 2 else -1)) * D, zz))
        rings.append(ring)
    return rings

def crystal_tone(z, k):
    """Deep blue-violet low down, violet in the middle, pale pink-lilac at the top; k shifts a facet's tone."""
    x = (z - TIP0) / (TIP1 - TIP0) * 0.62 + 0.9 * (k - 0.5) + 0.12
    return mix(mix(CR_DEEP, CR_MID, x / 0.45), CR_BRIGHT, (x - 0.45) / 0.5)

def build_crystal(b):
    lo, mid, up = crystal_rings()
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces.append((C_TIPS[0], lo[j], lo[i]))
        faces.append((up[i], up[j], C_TIPS[1]))
        for r0, r1, flip in ((lo, mid, i % 2), (mid, up, (i + 1) % 2)):
            if flip:
                faces += [(r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])]
            else:
                faces += [(r0[i], r0[j], r1[i]), (r0[j], r1[j], r1[i])]
    for k, pts in enumerate(faces):
        h = hsh(k, 3)
        poly(b, pts, [crystal_tone(p.z, h + 0.35 * (hsh(k, c, 9) - 0.5)) for c, p in enumerate(pts)], 'crystal', CRYSTAL)
    def on_side(i, u, v):   # a point just outside the lower facets of side i
        j = (i + 1) % 6
        p = lo[i].lerp(lo[j], u).lerp(mid[i].lerp(mid[j], u), v)
        return p + V((p.x, p.y, 0)).normalized() * 0.02
    veins = ((0, [(0.3, 0.15), (0.45, 0.32), (0.3, 0.5), (0.5, 0.66), (0.42, 0.85)]), (5, [(0.7, 0.3), (0.5, 0.45), (0.62, 0.62), (0.45, 0.8)]),
             (2, [(0.4, 0.2), (0.6, 0.4), (0.45, 0.55), (0.6, 0.75)]), (3, [(0.5, 0.35), (0.35, 0.55), (0.55, 0.7)]))
    for i, uv in veins:
        b.tube([on_side(i, u, v) for u, v in uv], [0.006] + [0.011] * (len(uv) - 2) + [0.005], 'crystal', (0, 0, 0), n=4, mat=HOT)
    for bn, z, r, h, n in (('orbit', 3.85 + LIFT, 1.08, 0.13, 3), ('orbit2', 2.40 + LIFT, 0.92, 0.10, 3)):   # small shards circling the crystal
        for q in range(n):
            c = P(r, VIEW + q * 2 * pi / n + (0.5 if bn == 'orbit2' else 0.0), z)
            b.tube([c - Z * h, c - Z * h * 0.15, c + Z * h * 0.25, c + Z * h], [0.004, h * 0.36, h * 0.36, 0.004], bn,
                   lambda t, th, co: mix(GEM_D, GEM_L, 0.35 + 0.65 * t), n=5, up=X, mat=GEM, caps=(False, False))
            flat(b)

def build_rings(b):
    with moved(b, Matrix.Translation((0, 0, RING_Z))):   # the level ring: two silver rims and a violet band
        for z0, z1 in ((-0.19, -0.08), (0.08, 0.19)):
            lathe(b, [(RING_R - 0.06, z0), (RING_R + 0.05, z0), (RING_R + 0.05, z1), (RING_R - 0.06, z1)], 'ring_a',
                  lambda t, th, co: mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(5 * th)) if hypot(co.x, co.y) > RING_R else SILVER_D, n=48)
        lathe(b, [(RING_R - 0.04, -0.08), (RING_R + 0.022, -0.08), (RING_R + 0.022, 0.08), (RING_R - 0.04, 0.08)], 'ring_a',
              lambda t, th, co: mix(PUR, PUR_D, 0.5 + 0.5 * sin(7 * th + 1)), n=48)
    m = Matrix.Translation((0, 0, RB_Z)) @ Rz(RB_AZ) @ Rx(RB_TILT)
    with moved(b, m):   # the tilted ring: silver outside, violet inside
        lathe(b, [(RB_R - 0.07, -0.15), (RB_R + 0.02, -0.15), (RB_R + 0.04, 0.0), (RB_R + 0.02, 0.15), (RB_R - 0.07, 0.15)], 'ring_b',
              lambda t, th, co: PUR if hypot(co.x, co.y) < RB_R - 0.04 else mix(SILVER, SILVER_L, ss(0.02, 0.15, abs(co.z))), n=48)
        gem(b, P(RB_R + 0.035, 0, 0), X, Y, 0.11, 0.06, 'ring_b', 'ring_gem')

def build_blades(b):
    for i, (_, _, gs) in enumerate(BLADES):
        a, pts, ws = blade_path(i)
        bn = 'blade%d' % i
        def col(t, th, co, i=i):
            s, c = sin(th), cos(th)
            if s < -0.25:                                   # the face toward the crystal
                return mix(PUR, PUR_D, 0.6 * hsh(i, round(t * 6)))
            if abs(c) > 0.93 and s < 0.5:                   # the edges
                return PUR_L
            return mix(mix(SILVER, SILVER_D, 0.5 * ss(0.5, 0.0, t) + 0.3 * hsh(i, 5)), SILVER_L, ss(0.55, 0.95, abs(c)))
        b.tube(pts, [(w, 0.03 + 0.14 * w) for w in ws], bn, col, n=12, up=rad(a), e=5, capk=1.2)
        for j, (z, ga, gc) in enumerate(gs):
            p, n, tg = blade_at(i, z)
            gem(b, p, n, tg, ga, gc, bn, 'gem%d_%d' % (i, j))

def build(b):
    with moved(b, Matrix.Scale(SCALE, 4)):
        with moved(b, Matrix.Diagonal((1, 1, ZB, 1))):
            build_base(b)
            build_cup(b)
        build_crystal(b)
        build_rings(b)
        build_blades(b)

# ------------------------------------------------------------------ clips
BLADEN = ['blade%d' % i for i in range(NB)]
GEMN = ['gem%d_%d' % g for g in GEMS] + ['ring_gem']
FOOTN = ['foot%d' % i for i in range(4)]
MOVED = ['crystal', 'ring_a', 'ring_b', 'orbit', 'orbit2'] + BLADEN
SCALED = MOVED + GEMN + FOOTN + ['cup', 'prongs', 'bgems', 'pool']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def sized(pose):
    """The pose function with its offsets (written in layout metres) shrunk by SCALE."""
    def at(f):
        fk, foot, sc = pose(f)
        return {n: (r, V(o) * SCALE) for n, (r, o) in fk.items()}, foot, sc
    return at

def wobble(tilt, w):
    """A tilt whose axis goes once round with w, without the part itself turning (a spun coin settling)."""
    return Rz(w) @ Rx(tilt) @ Rz(-w)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(14 * D * sin(w)), (0, 0, 0.07 * sin(w)))
    sc['crystal'] = uni(1 + 0.02 * sin(2 * w + 0.5))
    fk['ring_a'] = (wobble(3.5 * D, w), (0, 0, 0.04 * sin(w + 1.2)))
    fk['ring_b'] = (wobble(5 * D, -w + 1.0), (0, 0, 0.05 * sin(w + 2.6)))
    for i, (phi, _, _) in enumerate(BLADES):
        a, ph = VIEW + phi * D, 1.3 * i
        fk['blade%d' % i] = (Rz(a) @ Ry(1.6 * D * sin(w + ph)) @ Rz(-a), (0, 0, 0.06 * sin(w + ph + 0.8)))
    for k, n in enumerate(GEMN):                             # a pulse runs over the gems
        sc[n] = uni(1 + 0.22 * max(0.0, cos(w - k * 2 * pi / len(GEMN))) ** 4)
    sc['bgems'] = uni(1 + 0.04 * sin(2 * w))
    p = 1 + 0.07 * sin(2 * w)
    sc['pool'] = (p, 1 + 0.5 * sin(2 * w), p)
    fk['orbit'] = (Rz(2 * pi / 3 * f / IDLE), (0, 0, 0.06 * sin(w)))
    fk['orbit2'] = (Rz(-2 * pi / 3 * f / IDLE), (0, 0, -0.05 * sin(w)))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for i, n in enumerate(FOOTN):                            # the feet push out of the pedestal
        sc[n] = uni(grow(f, 1 + 2 * i, 7))
    sc['cup'] = uni(grow(f, 7, 8))                           # the cup rises out of the collar
    sc['prongs'] = uni(grow(f, 13, 5, 0.3))
    sc['bgems'] = uni(grow(f, 14, 5))
    sc['pool'] = uni(grow(f, 16, 5))
    # the crystal grows out of the pool and climbs to its place
    sc['crystal'] = OFF if f < 18 else uni(curve([(18, 0.03, 's'), (36, 1.0, 's')], f))
    fk['crystal'] = (Rz(curve([(18, -2.2, 's'), (42, 0.0, 'o')], f)),
                     (0, 0, curve([(18, POOL_Z - 0.05 - TIP0, 's'), (38, 0.06, 'o'), (42, 0.0, 's')], f)))
    sc['ring_a'] = OFF if f < 37 else uni(grow(f, 37, 10))   # the rings open out of the crystal
    sc['ring_b'] = OFF if f < 41 else uni(grow(f, 41, 10))
    fk['ring_b'] = (Rz(curve([(41, 1.6, 's'), (52, 0.0, 'o')], f)), (0, 0, 0))
    for k, i in enumerate((0, 1, 2, 4, 3)):                  # the blades unfold from the crystal one by one
        t0 = 45 + 3 * k
        sc['blade%d' % i] = OFF if f < t0 else uni(grow(f, t0, 9))
        fk['blade%d' % i] = (Rz(curve([(t0, -1.2, 's'), (t0 + 8, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(GEMN):                             # the gems light
        sc[n] = uni(curve([(60 + 1.2 * k, 0.02, 's'), (62 + 1.2 * k, 1.25, 'o'), (64 + 1.2 * k, 1.0, 's')], f))
    sc['orbit'] = OFF if f < 62 else uni(grow(f, 62, 7))
    sc['orbit2'] = OFF if f < 64 else uni(grow(f, 64, 7))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The crystal, the diamond gems and the pool glow violet exactly as rendered: keep their shapes and paint nothing over them. '
        'Keep every blade and ring exactly where the render shows it and add no parts.')

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

UNIT = dict(
    slug='psi_pylon_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/psi_pylon_dome_idle.png',
    describe='an alien psionic power pylon: a small round pedestal of polished silver metal with a violet dome, four silver buttress feet with glowing violet diamond gems and a cup with four claws holding a glowing violet pool; above it floats a tall facetted glowing violet crystal inside a floating cage of two thin rings (one silver with a violet band, one plain silver and tilted) and five curved pointed silver blades with violet inner faces and glowing violet diamond gems in silver settings',
    paint_style='smooth polished alien silver metal with bevelled edges, engraved fine lines and soft violet reflections, violet enamel inlays and inner faces, glowing violet diamond gems, a glowing violet crystal. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=sized(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=sized(construct))},
)
run(UNIT, __file__)
