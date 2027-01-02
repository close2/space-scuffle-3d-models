"""Tesla Sentinel Dome (cosmic_enclave defence spire, footprint 2 x 2 cells = 2 x 2 m, about 4.1 m tall): a round
silver drum and cone clad in twelve heavy dark-violet ribs (six pairs, each pair flanking a channel with a dark pole
and glowing beads above a silver shield plate), an open cage round a dark core with glowing coils, two heavy silver
rings on coil struts (a wide low one and a narrower higher one, each with six clamps carrying round lamps), a ribbed
bell with gems and crystal studs, and on top a cup with a glowing pool, six claws, a collar, a thin tilted halo and
the floating emitter crystal. The model is six-fold, so the game camera (60 degrees off +X) and +X both face a channel.
Run: ../../kit/unit.sh buildings/tesla_sentinel_dome stills clip=Idle clip=Construct

One weapon: the marker bone `fx_muzzle` sits at the crystal's upper tip and points straight up; the game draws the
lightning from there. Glow materials are constant, so lights switch on by growing out of the part they sit in.
Idle: the crystal bobs, sways and pulses, beads climb the six channels, a pulse runs round the ring lamps, the core
coils and the pool breathe, the halo wobbles, the rings bob a little and small shards and orbs circle the top.
Construct: the cone rises out of the drum, the stud crystals light, the core climbs, the bell swells, the rings
open out of the core, the claws and cup unfold, the crystal grows out of the pool, then halo, lamps and shards."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.66, 0.66, 0.70); SILVER_L = L(0.86, 0.86, 0.90); SILVER_D = L(0.40, 0.39, 0.47); DARK = L(0.17, 0.13, 0.23)
PUR = L(0.40, 0.24, 0.55); PUR_L = L(0.56, 0.38, 0.74); PUR_D = L(0.27, 0.16, 0.38)
COPPER = L(0.55, 0.33, 0.20); COPPER_D = L(0.30, 0.18, 0.13)
CR_DEEP = L(0.34, 0.14, 0.74); CR_MID = L(0.62, 0.30, 0.92); CR_BRIGHT = L(0.95, 0.74, 1.0)
GEM_D = L(0.48, 0.16, 0.80); GEM_L = L(0.90, 0.60, 1.0)
PLATE, CRYSTAL, GEM = range(3)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.55),
    dict(name='Crystal', emit=0.45, rough=0.25, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.8, rough=0.25, paint=False),                         # gems, lamps, beads, pool, strips
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
BAYS = [i * 60 * D for i in range(6)]            # channels, struts, claws, teeth
FACES = [(30 + i * 60) * D for i in range(6)]    # gem panels, buttress blocks, ring clamps, lower studs
RIB = 13 * D                                     # a rib pair flanks each channel at this angle
RIBS = [a + s * RIB for a in BAYS for s in (-1, 1)]
CONE0, CONE1 = (0.76, 1.05), (0.55, 1.98)        # the cone's surface (radius, height) at its foot and top
RO, ZO = 0.915, 2.26                              # the wide low ring: centre radius and height
RI, ZI = 0.70, 2.52                              # the narrower high ring
POOL_Z = 3.19
TIP0, TIP1 = 3.40, 4.22                          # the crystal's lower and upper point
HALO_Z, HALO_R, HALO_TILT = 3.56, 0.47, 8 * D
USTUDS = [30 * D, 150 * D, 210 * D, 330 * D]     # stud crystals on the cone and on the bell
BEAD_Z = [1.42, 1.56, 1.70, 1.84]; BEAD_STEP = 0.14
CLAW_TOP = [3.80, 3.64, 3.80, 3.64, 3.80, 3.64]

def cone_r(z):
    return CONE0[0] + (CONE1[0] - CONE0[0]) * (z - CONE0[1]) / (CONE1[1] - CONE0[1])

SLOPE = V((CONE1[0] - CONE0[0], 0, CONE1[1] - CONE0[1])).normalized()   # up the cone, in the (radius, height) plane

def slope(a):
    """The direction up the cone's surface at angle a, and the outward normal there."""
    return rad(a) * SLOPE.x + Z * SLOPE.z, rad(a) * SLOPE.z - Z * SLOPE.x

def stud_frames():
    """(bone name, parent, socket point, direction) of every stud crystal."""
    out = []
    for i, a in enumerate(FACES):
        out.append(('lstud%d' % i, 'root', P(0.83, a, 0.87), (rad(a) * 0.38 + Z * 0.92).normalized()))
    for i, a in enumerate(USTUDS):
        out.append(('ustud%d' % i, 'cone', P(cone_r(1.74) - 0.01, a, 1.74), (rad(a) * 0.8 + Z * 0.6).normalized()))
        out.append(('bstud%d' % i, 'bulb', P(0.51, a, 2.80), (rad(a) * 0.82 + Z * 0.57).normalized()))
    return out

def lamp_frames():
    """(bone name, ring bone, point on the clamp's outer face, outward direction) of every ring lamp."""
    out = []
    for i, a in enumerate(FACES):
        out.append(('lamp_o%d' % i, 'ring_o', P(RO + 0.07, a, ZO), rad(a)))
        out.append(('lamp_i%d' % i, 'ring_i', P(RI + 0.07, a, ZI), rad(a)))
    return out

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('dgems', (0, 0, 0.50), (0, 0, 0.60), 'root')
bone('cone', (0, 0, 0.70), (0, 0, 0.90), 'root')
bone('cgems', (0, 0, 1.40), (0, 0, 1.50), 'cone')
for i, a in enumerate(BAYS):
    h = P(cone_r(1.42) - 0.07, a, 1.42)
    bone('beads%d' % i, h, h + slope(a)[0] * 0.1, 'cone')
bone('core', (0, 0, 1.75), (0, 0, 1.95), 'cone')
bone('coil', (0, 0, 2.20), (0, 0, 2.40), 'core')
bone('ring_o', (0, 0, ZO), (0, 0, ZO + 0.2), 'core')
bone('ring_i', (0, 0, ZI), (0, 0, ZI + 0.2), 'core')
for n, ring, p, d in lamp_frames():
    bone(n, p - d * 0.05, p + d * 0.05, ring)
bone('bulb', (0, 0, 2.50), (0, 0, 2.70), 'core')
bone('bgems', (0, 0, 2.80), (0, 0, 2.90), 'bulb')
bone('orbit', (0, 0, 3.05), (0, 0, 3.25), 'bulb')
for n, par, p, d in stud_frames():
    bone(n, p - d * 0.02, p + d * 0.08, par)
bone('top', (0, 0, 2.95), (0, 0, 3.15), 'bulb')
bone('pool', (0, 0, POOL_Z - 0.03), (0, 0, POOL_Z + 0.07), 'top')
bone('halo', (0, 0, HALO_Z), (0, 0, HALO_Z + 0.2), 'top')
bone('orbit2', (0, 0, 3.60), (0, 0, 3.80), 'top')
bone('crystal', (0, 0, TIP0), (0, 0, TIP0 + 0.3), 'top')
bone('fx_muzzle', (0, 0, TIP1), (0, 0, TIP1 + 0.1), 'crystal')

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
    the untransformed position)."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

def rib(b, a, prof, bone_, w=0.06, c=0.042, w1=None):
    """A heavy dark rib along the (radius, height) points of prof at angle a; w across, c outward (half sizes)."""
    m = len(prof)
    radii = [(w + ((w1 or w) - w) * i / (m - 1), c) for i in range(m)]
    def col(t, th, co):
        s, cc = sin(th), cos(th)
        return mix(mix(PUR_D, PUR, ss(-0.2, 0.9, s)), PUR_L, 0.7 * ss(0.80, 0.97, abs(cc)) * ss(-0.2, 0.5, s))
    b.tube([P(r, a, z) for r, z in prof], radii, bone_, col, n=8, up=rad(a), e=5, capk=0.1)

def silver(lo, hi, z0, z1):
    """Silver that is darker low down and has a slightly different tone on each of the twelve panels."""
    return lambda t, th, co: mix(mix(lo, hi, ss(z0, z1, co.z)), SILVER_D, 0.25 * hsh(round(th / (30 * D)), 7))

def stud(b, name, par, p, d, size=1.0):
    """A round silver socket with a pointed glowing crystal standing in it."""
    cyl(b, p - d * 0.04, p + d * 0.045, 0.062 * size, par, lambda t, th, co: mix(SILVER_D, SILVER_L, t), d.orthogonal(), n=10)
    s = size
    b.tube([p + d * 0.03, p + d * 0.10 * s, p + d * 0.17 * s, p + d * 0.29 * s], [0.012, 0.050 * s, 0.044 * s, 0.004], name,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.1, 1.0, t) * (0.7 + 0.3 * sin(th * 2 + 1))), n=5, up=d.orthogonal(), mat=GEM, caps=(False, False))
    flat(b)

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.012, 0.0), (0.95, 0.0), (0.95, 0.07), (0.93, 0.10), (0.012, 0.10)], 'root',
          lambda t, th, co: mix(PUR_D, PUR, ss(0.0, 0.1, co.z)), n=48)
    lathe(b, [(0.012, 0.10), (0.93, 0.10), (0.90, 0.30), (0.88, 0.72), (0.76, 1.03), (0.012, 1.03)], 'root',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.6 else silver(SILVER_D, SILVER_L, 0.1, 1.0)(t, th, co), n=48)
    lathe(b, [(0.86, 0.57), (0.903, 0.57), (0.903, 0.68), (0.86, 0.68)], 'root', lambda t, th, co: mix(PUR_D, PUR, hsh(round(th * 3), 2)), n=48)
    for a in RIBS:
        rib(b, a, [(0.955, 0.02), (0.95, 0.24), (0.915, 0.34), (0.90, 0.72), (0.795, 0.99), (0.775, 1.06)], 'root')
    for i, a in enumerate(FACES):   # buttress blocks leaning on the skirt, a small gem above each
        n = (rad(a) * 0.9 + Z * 0.45).normalized()
        b.tube([P(0.875, a, 0.36), P(0.915, a, 0.22), P(0.935, a, 0.10), P(0.94, a, 0.03)], [(0.13, 0.04), (0.19, 0.05), (0.20, 0.05), (0.17, 0.045)],
               'root', edge(SILVER, SILVER_L, 0.7), n=12, up=n, e=5, capk=0.3)
        gem(b, P(0.887, a, 0.50), rad(a), Z, 0.038, 0.062, 'root', 'dgems')
    for a in BAYS:                  # a tooth at the foot of each channel
        box(b, P(0.90, a, 0.085), P(0.985, a, 0.085), 0.065, 0.085, 'root', edge(SILVER, SILVER_L, 0.8), Z, e=6, n=8, bev=0.2)

def build_cone(b):
    (r0, z0), (r1, z1) = CONE0, CONE1
    lathe(b, [(0.012, 1.0), (r0 - 0.13, 1.0), (r1 - 0.13, z1), (0.012, z1)], 'cone', DARK, n=24)
    for i, a in enumerate(FACES):   # silver panels between the channels
        lathe(b, [(r0 - 0.13, z0 - 0.04), (r0, z0 - 0.04), (r1, z1), (r1 - 0.13, z1)], 'cone', silver(SILVER, SILVER_L, 1.0, 2.0), n=4, a0=a - 17 * D, a1=a + 17 * D)
        up, n = slope(a)
        gem(b, P(cone_r(1.38), a, 1.38), n, up, 0.05, 0.10, 'cone', 'cgems')
    lathe(b, [(0.36, 1.93), (0.60, 1.93), (0.60, 1.99), (0.56, 2.03), (0.36, 2.03)], 'cone',
          lambda t, th, co: mix(SILVER, SILVER_L, ss(1.93, 2.03, co.z)), n=48)
    for a in RIBS:
        rib(b, a, [(r0 + 0.015, z0 - 0.01), (cone_r(1.5) + 0.012, 1.5), (r1 + 0.012, z1 - 0.02)], 'cone')
    for i, a in enumerate(BAYS):    # the channel: a shield plate below, a dark pole with glowing beads above
        up, n = slope(a)
        at = lambda z, d=0.0: P(cone_r(z) + d, a, z)
        box(b, at(1.04, -0.035), at(1.50, -0.035), 0.115, 0.07, 'cone', edge(SILVER, SILVER_L, 0.7), n, e=6, n=12, bev=0.25)
        cyl(b, at(1.40, -0.07), at(1.97, -0.07), 0.027, 'cone', DARK, n, n=6)
        for z in BEAD_Z:
            c = at(z, -0.07)
            b.tube([c - up * 0.028, c - up * 0.014, c + up * 0.014, c + up * 0.028], [0.03, 0.05, 0.05, 0.03], 'beads%d' % i,
                   lambda t, th, co: mix(GEM_D, GEM_L, 0.35 + 0.65 * ss(-0.3, 0.9, sin(th))), n=8, up=n, mat=GEM, capk=0.1)

def build_core(b):
    lathe(b, [(0.012, 1.95), (0.22, 1.95), (0.16, 2.06), (0.16, 2.62), (0.012, 2.62)], 'core',
          lambda t, th, co: mix(DARK, PUR_D, 0.5 + 0.5 * sin(6 * th)), n=16)
    for k, z in enumerate((2.09, 2.17, 2.27, 2.34, 2.44, 2.52)):   # glowing coils, unevenly spaced
        lathe(b, [(0.13, z - 0.018), (0.19, z - 0.018), (0.20, z), (0.19, z + 0.018), (0.13, z + 0.018)], 'coil',
              lambda t, th, co, k=k: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(th + 1.7 * k)), n=16, mat=GEM)
    for a in RIBS:
        rib(b, a, [(CONE1[0] + 0.012, 1.96), (0.48, 2.09), (0.465, 2.30), (0.465, 2.58)], 'core', w1=0.045)

def ring(b, R, z, h, bone_, phase):
    """A heavy silver ring with a glowing strip round its outer face, six clamps with lamps and six coil struts."""
    with moved(b, Matrix.Translation((0, 0, z))):
        lathe(b, [(R - 0.05, -h), (R + 0.04, -h), (R + 0.05, -h + 0.02), (R + 0.05, h - 0.02), (R + 0.04, h), (R - 0.05, h)], bone_,
              lambda t, th, co: SILVER_D if hypot(co.x, co.y) < R else mix(SILVER, SILVER_L, ss(-h, h, co.z) * (0.6 + 0.4 * sin(3 * th + phase))), n=60)
        lathe(b, [(R + 0.04, -h + 0.03), (R + 0.057, -h + 0.035), (R + 0.057, -h + 0.075), (R + 0.04, -h + 0.08)], bone_,
              lambda t, th, co: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(5 * th + phase)), n=60, mat=GEM)
    for a in FACES:
        c = P(R, a, z)
        box(b, c - tng(a) * 0.12, c + tng(a) * 0.12, 0.07, h + 0.025, bone_, edge(SILVER, SILVER_L, 0.7), Z, e=6, n=12, bev=0.2)
    for a in BAYS:
        cyl(b, P(0.15, a, z), P(R - 0.03, a, z), 0.027, bone_, SILVER_D, Z, n=6)
        r0, r1, turns = R - 0.27, R - 0.08, 3
        pts, rr = [], []
        for k in range(2 * turns + 1):
            pts.append(P(r0 + (r1 - r0) * k / (2 * turns), a, z)); rr.append(0.058 if k % 2 else 0.04)
        b.tube(pts, rr, bone_, lambda t, th, co: mix(COPPER_D, COPPER, 0.5 + 0.5 * sin(th)), n=8, up=Z, capk=0.05)

def build_rings(b):
    ring(b, RO, ZO, 0.10, 'ring_o', 0.0)
    ring(b, RI, ZI, 0.09, 'ring_i', 2.0)
    for n, rb, p, d in lamp_frames():
        ax = Z.cross(d)
        cyl(b, p - d * 0.03, p + d * 0.006, 0.05, rb, SILVER_D, ax, n=10)
        b.blob(p + d * 0.006, ax * 0.036, 0.036, 0.016, n, lambda t, th, co: mix(GEM_D, GEM_L, sin(pi * t) * (0.6 + 0.4 * sin(th))), up=d, n=8, k=5, mat=GEM)

def build_bulb(b):
    def col(t, th, co):
        if hypot(co.x, co.y) < 0.2:
            return DARK
        return mix(silver(SILVER, SILVER_L, 2.6, 3.0)(t, th, co), PUR, ss(2.66, 2.62, co.z))
    lathe(b, [(0.012, 2.56), (0.47, 2.56), (0.53, 2.64), (0.53, 2.80), (0.44, 2.94), (0.27, 3.04), (0.012, 3.04)], 'bulb', col, n=48)
    for a in RIBS:
        rib(b, a, [(0.465, 2.555), (0.545, 2.64), (0.545, 2.80), (0.455, 2.945), (0.30, 3.04)], 'bulb', w=0.048, c=0.036, w1=0.028)
    for i, a in enumerate(BAYS):
        gem(b, P(0.532, a, 2.74), rad(a), Z, 0.036, 0.07, 'bulb', 'bgems')
    for a in (90 * D, 270 * D):
        gem(b, P(0.532, a, 2.72), rad(a), Z, 0.045, 0.085, 'bulb', 'bgems')
    for q in range(4):   # small shards circling the bell's shoulder
        c = P(0.62, (45 + 90 * q) * D, 3.10 + 0.04 * (q % 2))
        b.tube([c - Z * 0.11, c - Z * 0.02, c + Z * 0.03, c + Z * 0.11], [0.004, 0.042, 0.042, 0.004], 'orbit',
               lambda t, th, co: mix(GEM_D, GEM_L, 0.35 + 0.65 * t), n=5, up=X, mat=GEM, caps=(False, False))
        flat(b)

def build_top(b):
    lathe(b, [(0.012, 3.0), (0.22, 3.0), (0.13, 3.11), (0.012, 3.11)], 'top', mix(DARK, PUR_D, 0.5), n=16)
    lathe(b, [(0.012, 3.09), (0.15, 3.09), (0.27, 3.16), (0.27, 3.215), (0.225, 3.215), (0.15, 3.17), (0.012, 3.17)], 'top',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.14 else mix(SILVER, SILVER_L, ss(3.09, 3.21, co.z)), n=32)
    b.tube([(0, 0, POOL_Z - 0.03), (0, 0, POOL_Z + 0.02), (0, 0, POOL_Z + 0.07)], [0.20, 0.185, 0.10], 'pool',
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.21, 0.03, hypot(co.x, co.y)) * (0.8 + 0.2 * sin(3 * th))), n=16, up=X, mat=GEM,
           caps=(False, True), capk=0.25)
    for i, a in enumerate(BAYS):   # the claws: alternately tall and short
        zt = CLAW_TOP[i]
        def col(t, th, co):
            s, c = sin(th), cos(th)
            if s < -0.25:
                return mix(PUR, PUR_D, 0.5 * hsh(i, round(t * 5)))
            return mix(mix(SILVER_D, SILVER, ss(0.0, 0.4, t)), SILVER_L, ss(0.55, 0.95, abs(c)))
        b.tube([P(0.30, a, 2.99), P(0.40, a, 3.14), P(0.405, a, 3.34), P(0.385, a, 3.50), P(0.335, a, zt - 0.10), P(0.275, a, zt)],
               [(0.10, 0.05), (0.115, 0.048), (0.11, 0.044), (0.095, 0.04), (0.065, 0.032), (0.012, 0.012)], 'top', col, n=8, up=rad(a), e=4, k=11, capk=0.6)
    lathe(b, [(0.30, 3.30), (0.365, 3.30), (0.38, 3.345), (0.365, 3.39), (0.30, 3.39)], 'top',
          lambda t, th, co: PUR if hypot(co.x, co.y) < 0.315 else mix(SILVER, SILVER_L, ss(3.30, 3.39, co.z)), n=32)
    lathe(b, [(0.365, 3.312), (0.383, 3.318), (0.383, 3.340), (0.375, 3.345)], 'top', lambda t, th, co: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(4 * th)), n=32, mat=GEM)
    with moved(b, Matrix.Translation((0, 0, HALO_Z)) @ Ry(HALO_TILT)):   # the thin tilted halo round the claws
        lathe(b, [(HALO_R - 0.02, -0.024), (HALO_R + 0.012, -0.024), (HALO_R + 0.02, 0.0), (HALO_R + 0.012, 0.024), (HALO_R - 0.02, 0.024)], 'halo',
              lambda t, th, co: PUR_L if hypot(co.x, co.y) < HALO_R - 0.005 else mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(4 * th)), n=40)
    for q in range(3):   # small orbs circling the halo
        c = P(0.58, (60 + 120 * q) * D, 3.60 + 0.07 * (q - 1))
        b.blob(c, X * 0.03, 0.03, 0.03, 'orbit2', lambda t, th, co: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(th)), n=6, k=4, mat=GEM)

# the crystal: six unequal sides, rings of corners at uneven heights so that the facets are irregular
C_ANG = [8, 62, 128, 185, 243, 304]
C_RK = [1.0, 0.92, 1.05, 0.95, 1.06, 0.90]
C_DZ = ([0.03, -0.04, 0.03, -0.01, -0.03, 0.04], [0.02, -0.03, 0.03, -0.02, 0.03, -0.02])
C_TIPS = (V((0.005, 0.0, TIP0)), V((-0.008, 0.01, TIP1)))

def crystal_tone(z, k):
    """Deep violet at the two points, pale lilac in a bright core band below the shoulder; k shifts a facet's tone."""
    x = 1 - abs((z - 3.84) / 0.45) ** 1.3 + 0.8 * (k - 0.5)
    return mix(mix(CR_DEEP, CR_MID, x / 0.5), CR_BRIGHT, (x - 0.5) / 0.6)

def build_crystal(b):
    lo = [P(0.14 * C_RK[i], C_ANG[i] * D, 3.68 + C_DZ[0][i]) for i in range(6)]
    up = [P(0.205 * C_RK[i], (C_ANG[i] + 5) * D, 3.98 + C_DZ[1][i]) for i in range(6)]
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces.append((C_TIPS[0], lo[j], lo[i]))
        faces.append((up[i], up[j], C_TIPS[1]))
        faces += [(lo[i], lo[j], up[j]), (lo[i], up[j], up[i])] if i % 2 else [(lo[i], lo[j], up[i]), (lo[j], up[j], up[i])]
    for k, pts in enumerate(faces):
        h = hsh(k, 3)
        poly(b, pts, [crystal_tone(p.z, h + 0.3 * (hsh(k, c, 9) - 0.5)) for c, p in enumerate(pts)], 'crystal', CRYSTAL)

def build(b):
    build_base(b)
    build_cone(b)
    build_core(b)
    build_rings(b)
    build_bulb(b)
    build_top(b)
    build_crystal(b)
    for n, par, p, d in stud_frames():
        stud(b, n, par, p, d, 1.3 if n.startswith('l') else 1.05)

# ------------------------------------------------------------------ clips
BEADN = ['beads%d' % i for i in range(6)]
LAMPN = [n for n, _, _, _ in lamp_frames()]
STUDN = [n for n, _, _, _ in stud_frames()]
MOVED = ['crystal', 'halo', 'orbit', 'orbit2', 'ring_o', 'ring_i'] + BEADN
SCALED = MOVED + LAMPN + STUDN + ['dgems', 'cone', 'cgems', 'core', 'coil', 'bulb', 'bgems', 'top', 'pool']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def wobble(tilt, w):
    """A tilt whose axis goes once round with w, without the part itself turning (a spun coin settling)."""
    return Rz(w) @ Rx(tilt) @ Rz(-w)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(16 * D * sin(w)), (0, 0, 0.035 * sin(w)))
    sc['crystal'] = uni(1 + 0.03 * sin(2 * w + 0.5))
    fk['halo'] = (wobble(5 * D, w), (0, 0, 0.012 * sin(w + 1.0)))
    fk['ring_o'] = (I4, (0, 0, 0.012 * sin(w)))
    fk['ring_i'] = (I4, (0, 0, 0.012 * sin(w + 2.4)))
    fk['orbit'] = (Rz(pi * f / IDLE), (0, 0, 0.03 * sin(w)))              # shards alternately high and low: half a turn repeats
    fk['orbit2'] = (Rz(-2 * pi * f / IDLE), (0, 0, 0.02 * sin(w + 1.5)))      # three orbs at three heights: a whole turn
    for i, a in enumerate(BAYS):                                 # the beads climb one place per loop
        fk['beads%d' % i] = (I4, slope(a)[0] * (BEAD_STEP / SLOPE.z * (f % IDLE) / IDLE))   # the last key is the first again
    for k, n in enumerate(LAMPN):                                # a pulse runs round the ring lamps
        sc[n] = uni(1 + 0.3 * max(0.0, cos(w - k * 2 * pi / len(LAMPN))) ** 4)
    for k, n in enumerate(STUDN):
        sc[n] = uni(1 + 0.06 * sin(w + 2.1 * k))
    p = 1 + 0.10 * sin(2 * w)
    sc['coil'] = (p, 1.0, p)
    sc['pool'] = (1 + 0.05 * sin(2 * w + 1), 1 + 0.4 * sin(2 * w + 1), 1 + 0.05 * sin(2 * w + 1))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['dgems'] = uni(grow(f, 3, 6, 0.5))
    sc['cone'] = uni(curve([(1, 0.05, 's'), (13, 1.0, 's')], f))             # the cone rises out of the drum
    for k, n in enumerate(STUDN):
        t0 = {'l': 5 + 1.2 * (k % 6), 'u': 15 + k * 0.5, 'b': 29 + k * 0.5}[n[0]]
        sc[n] = uni(grow(f, t0, 5))
    sc['cgems'] = uni(grow(f, 13, 6, 0.3))
    sc['core'] = OFF if f < 11 else uni(grow(f, 11, 10))                    # the core climbs out of the cone
    sc['coil'] = (lambda s: (s, 1.0, s))(curve([(20, 0.5, 's'), (27, 1.12, 'o'), (30, 1.0, 's')], f))
    sc['bulb'] = OFF if f < 19 else uni(grow(f, 19, 10))                    # the bell swells on the core
    sc['bgems'] = uni(grow(f, 27, 6, 0.3))
    for n, t0, spin in (('ring_o', 25, 1.4), ('ring_i', 30, -1.4)):          # the rings open out of the core
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 11))
        fk[n] = (Rz(curve([(t0, spin, 's'), (t0 + 11, 0.0, 'o')], f)), (0, 0, 0))
    sc['top'] = OFF if f < 38 else uni(grow(f, 38, 9))                      # cup, claws and collar unfold
    sc['pool'] = uni(grow(f, 45, 5))
    sc['crystal'] = OFF if f < 48 else uni(curve([(48, 0.03, 's'), (60, 1.0, 's')], f))   # the crystal grows out of the pool
    fk['crystal'] = (Rz(curve([(48, -2.0, 's'), (64, 0.0, 'o')], f)),
                     (0, 0, curve([(48, POOL_Z - TIP0, 's'), (60, 0.04, 'o'), (64, 0.0, 's')], f)))
    sc['halo'] = OFF if f < 56 else uni(grow(f, 56, 8))
    fk['halo'] = (Rz(curve([(56, 1.5, 's'), (64, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(LAMPN):                                           # the lamps light one after another
        sc[n] = uni(curve([(57 + 0.8 * k, 0.05, 's'), (59 + 0.8 * k, 1.3, 'o'), (61 + 0.8 * k, 1.0, 's')], f))
    sc['orbit'] = OFF if f < 62 else uni(grow(f, 62, 7))
    sc['orbit2'] = OFF if f < 64 else uni(grow(f, 64, 7))
    return fk, planted, sc

NOTE = ('The crystal on top, the diamond gems, the small pointed crystals, the round lamps, the strips on the rings and the beads glow '
        'violet exactly as rendered: keep their shapes and paint nothing over them. Keep every rib, ring and claw exactly where the '
        'render shows it and add no parts and no lightning.')

UNIT = dict(
    slug='tesla_sentinel_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/tesla_sentinel_dome_idle.png',
    describe='an alien psionic lightning defence spire: a tall round tower of polished silver metal clad in heavy vertical dark violet ribs, with a wide drum base with angular silver buttress blocks, a tapering body with silver shield plates and recessed channels, two heavy horizontal silver rings with square clamps, round violet lamps and copper coil struts, a ribbed silver bell, and on top six silver claws, a collar and a thin halo round a floating glowing violet crystal',
    paint_style='smooth polished alien silver metal with bevelled edges, dark violet enamel ribs and bands, thin glowing violet inlay lines in Y and chevron shapes on the silver panels, copper coils, glowing violet diamond gems. Strong contrast between bright silver and dark violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
