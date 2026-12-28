"""Capacitor Dome (automaton_directorate building, footprint 2 x 2 cells = 2 x 2 m): a ribbed steel dome on a stepped
octagonal plinth, a ring of glowing coils around its shoulder held by copper and blue clamps, a plated yellow and
blue skirt, and three coil posts under a cap on top.
Run: ../../kit/unit.sh buildings/capacitor_dome stills clip=Idle clip=Construct

Everything that lights up is a constant emissive material and cannot change brightness in a clip, so the clips
work with bones alone: a coil's glowing shell shrinks into its dark core to go out, a lens sinks into its housing,
an arc shrinks into the cap, and two bright sleeves ('bead') run round the ring from clamp to clamp."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STONE = L(0.44, 0.44, 0.43); STONE_L = L(0.56, 0.56, 0.54); STONE_D = L(0.30, 0.30, 0.31)
STEEL = L(0.50, 0.51, 0.52); STEEL_L = L(0.66, 0.67, 0.67); STEEL_D = L(0.31, 0.32, 0.34)
NAVY = L(0.17, 0.27, 0.47); NAVY_L = L(0.30, 0.42, 0.62)
YEL = L(0.86, 0.64, 0.15); YEL_D = L(0.60, 0.43, 0.10); BLACK = L(0.08, 0.08, 0.09)
COPPER = L(0.72, 0.43, 0.22); COPPER_L = L(0.88, 0.62, 0.38)
COIL_OFF = L(0.10, 0.20, 0.28)
PLATE, STEELM, GLOWM, HOT, CORE = range(5)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.22, 0.74, 1.0), emit=1.1, rough=0.3),          # coils, lenses, status lights
    dict(name='GlowHot', color=L(0.70, 0.93, 1.0), emit=1.5, rough=0.3),       # arcs and the running bead
    dict(name='CoilCore', rough=0.5, coat=0.2, metallic=0.5, paint=False),     # the unlit coil under the glow
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
T1, T2 = 0.12, 0.19              # tops of the two plinth steps
SK0, SK1 = 0.17, 0.44            # skirt bottom and top
DOME_R, DOME_ZC = 0.891, -0.091  # sphere of the dome: radius 0.73 at z = 0.42, apex at z = 0.80
RING_R, RING_Z = 0.745, 0.515    # centre line of the coil ring
COIL = (0.064, 0.040)            # glowing coil: radius on a turn and between turns, where the dark core shows
CORE_R = (0.049, 0.049)
TURNS = 10
PED_Z = 0.845                    # top of the pedestal
POST_R, CAP_Z0, TOP = 0.10, 0.965, 1.06
POSTS = (0.0, 2 * pi / 3, 4 * pi / 3)

def dome_r(z):
    return sqrt(DOME_R ** 2 - (z - DOME_ZC) ** 2)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for k in range(4):
    a = k * 2 * D45
    bone('skirt%d' % k, P(0.80, a, 0.30), P(0.95, a, 0.30), 'root')
    bone('lamps%d' % k, P(0.86, a, 0.25), P(0.95, a, 0.25), 'skirt%d' % k)
    bone('butt%d' % k, P(0.88, a + D45, 0.30), P(1.0, a + D45, 0.30), 'root')
bone('strip', P(0.95, radians(-18), 0.148), P(1.0, radians(-18), 0.148), 'root')
bone('dome', (0, 0, 0.42), (0, 0, 0.60), 'root')
for i in range(8):
    a = i * D45
    bone('clamp%d' % i, P(RING_R, a, RING_Z), P(RING_R + 0.12, a, RING_Z), 'root')
    if i % 2:
        bone('lampc%d' % i, P(0.88, a, 0.50), P(0.95, a, 0.50), 'clamp%d' % i)
for i in range(8):
    a = (i + 0.5) * D45
    bone('coil%d' % i, P(RING_R, a, RING_Z), P(RING_R, a, RING_Z) + tan(a) * 0.12, 'dome')
    bone('glow%d' % i, P(RING_R, a, RING_Z), P(RING_R, a, RING_Z) + tan(a) * 0.10, 'coil%d' % i)
bone('beadA', (0, 0, RING_Z), (0, 0, RING_Z + 0.1), 'clamp1')
bone('beadB', (0, 0, RING_Z), (0, 0, RING_Z + 0.1), 'clamp5')
bone('ped', (0, 0, 0.75), (0, 0, 0.84), 'dome')
bone('posts', (0, 0, PED_Z), (0, 0, 0.96), 'ped')
for k, a in enumerate(POSTS):
    bone('pglow%d' % k, P(POST_R, a, 0.905), P(POST_R, a, 0.95), 'posts')
bone('cap', (0, 0, CAP_Z0), (0, 0, TOP), 'posts')
bone('arc0', (0, 0, 1.0), (0, 0, 1.05), 'cap')
bone('arc1', (0, 0, 1.0), (0, 0, 1.05), 'cap')

# ------------------------------------------------------------------ model
def stone(t, th, co):
    """Grey blocks: a tone per block of a course, darker toward the ground."""
    h = hsh(round(th / (pi / 12)), round(co.z * 20))
    if co.z > 0.18 and hypot(co.x, co.y) < 0.8:   # the foundation under the dome: no paint view sees it, Construct shows it
        return mix(STONE_D, STONE, 0.15 + 0.5 * h)
    return mix(mix(STONE_D, STONE, 0.4 + 0.6 * h), STONE_L, ss(0.07, 0.17, co.z) * 0.6)

def skirt_col(k):
    a0 = k * 2 * D45
    def f(t, th, co):
        d = abs((th - a0 + pi) % (2 * pi) - pi)
        if co.z > 0.355:   # hazard band
            if hypot(co.x, co.y) < 0.75:
                return STEEL_D
            return YEL if ((d * 0.85 + co.z) * 9.0) % 1.0 < 0.55 else BLACK
        c = NAVY if d < radians(13) else YEL
        return mix(c, YEL_D if c is YEL else STEEL_D, 0.5 * ss(0.22, 0.15, co.z))
    return f

def build(b):
    # --- plinth: an octagonal step with flats on the axes (apothem 1.0 = the 2 x 2 m footprint), a round step on it
    lathe(b, [(0.80, 0), (1.0, 0), (1.0, T1 - 0.022), (0.978, T1), (0.80, T1)], 'root', stone, n=24, a0=-pi / 8, sides=8)
    lathe(b, [(0.012, 0.11), (0.955, 0.11), (0.955, T2 - 0.02), (0.935, T2), (0.012, T2)], 'root', stone, n=48)
    for k in range(4):   # stone blocks on the diagonal faces
        a = k * 2 * D45 + D45
        c = P(0.995, a, 0.0)
        box(b, c - tan(a) * 0.20 + Z * 0.10, c + tan(a) * 0.20 + Z * 0.10, 0.048, 0.10, 'root',
            edge(STONE, STONE_L), Z, e=7, bev=0.12)
        for s in (-1, 1):
            rivet(b, c + tan(a) * 0.15 * s + rad(a) * 0.048 + Z * 0.15, rad(a), 'root', 0.016, STEEL_L)
    # front: the status strip in its housing, and three pegs
    a = radians(-18)
    c = P(0.957, a, 0.148)
    box(b, c - tan(a) * 0.115, c + tan(a) * 0.115, 0.016, 0.026, 'root', STEEL_D, Z, e=7, n=12, mat=STEELM)
    for j in range(5):
        p = c + tan(a) * (j - 2) * 0.04 + rad(a) * 0.012
        box(b, p - tan(a) * 0.012, p + tan(a) * 0.012, 0.008, 0.013, 'strip', BLACK, Z, e=5, n=8, mat=GLOWM)
    for j in range(3):
        p = P(0.962, radians(14 + 5 * j), 0.125)
        box(b, p, p + Z * 0.055 - rad(radians(14 + 5 * j)) * 0.012, 0.012, 0.015, 'root', STEEL, rad(radians(14 + 5 * j)), n=8, mat=STEELM)
    # --- skirt: four plated quarters, each with the hazard band on its top lip and a lamp on either yellow plate
    for k in range(4):
        a = k * 2 * D45
        lathe(b, [(0.70, SK0), (0.885, SK0), (0.850, 0.355), (0.868, 0.362), (0.848, SK1), (0.70, SK1)], 'skirt%d' % k,
              skirt_col(k), n=24, a0=a - D45, a1=a + D45)
        for s in (-1, 1):
            al = a + radians(27) * s
            lamp(b, P(0.872, al, 0.255), rad(al), 0.034, 'skirt%d' % k, 'lamps%d' % k, STEEL, GLOWM, mat=STEELM)
            for dz in (0.18, 0.33):   # plate bolts
                rivet(b, P(0.866 - (dz - 0.25) * 0.16, a + radians(15.5) * s, dz), rad(a + radians(15.5) * s), 'skirt%d' % k, 0.013, STEEL_L)
    # --- buttresses on the diagonals, each with a bolted grey block at its foot
    for k in range(4):
        a = k * 2 * D45 + D45
        p0, p1 = P(0.945, a, 0.155), P(0.850, a, 0.455)
        ts = (0.0, 0.07, 0.93, 1.0)
        b.tube([p0.lerp(p1, t) for t in ts], [(0.19, 0.06), (0.215, 0.078), (0.150, 0.070), (0.13, 0.055)], 'butt%d' % k,
               edge(YEL, YEL_D, 0.8), n=16, up=rad(a), e=6, capk=0.03)
        c = P(0.985, a, 0.255)
        box(b, c - Z * 0.08, c + Z * 0.08, 0.075, 0.030, 'butt%d' % k, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.15)
        for sx in (-1, 1):
            for sz in (-1, 1):
                rivet(b, c + tan(a) * 0.05 * sx + Z * 0.055 * sz + rad(a) * 0.03, rad(a), 'butt%d' % k, 0.013, STEEL_L, mat=STEELM)
            rivet(b, P(0.905, a, 0.37) + tan(a) * 0.12 * sx + rad(a) * 0.045, rad(a) + Z * 0.3, 'butt%d' % k, 0.014, STEEL_L)
    # --- dome: a spherical cap with 16 ribs
    f0, f1 = asin(0.73 / DOME_R), radians(4)
    fs = [f0 + (f1 - f0) * i / 11 for i in range(12)]
    rib = lambda t, th: 1 + 0.024 * ss(0.72, 0.95, cos(8 * th) ** 2) * ss(0.0, 0.05, t) * ss(0.86, 0.70, t)
    def dome_col(t, th, co):
        c = mix(STEEL_D, STEEL, ss(0.42, 0.62, co.z))
        return mix(c, STEEL_L, ss(0.72, 0.95, cos(8 * th) ** 2) * 0.7)
    b.tube([(0, 0, DOME_ZC + DOME_R * cos(f)) for f in fs], [DOME_R * sin(f) for f in fs], 'dome', dome_col,
           n=64, up=X, mat=STEELM, mod=rib, capk=0.1)
    for j in range(16):   # a rivet between the ribs, above the coil ring
        a = (j + 0.5) * pi / 8
        z = 0.635
        n = V((dome_r(z) * cos(a), dome_r(z) * sin(a), z - DOME_ZC)).normalized()
        rivet(b, P(dome_r(z), a, z), n, 'dome', 0.014, STEEL_L, mat=STEELM)
    # --- clamps: copper bands with a strap on the axes, blue saddles with a lamp on the diagonals
    for i in range(8):
        a = i * D45
        bn = 'clamp%d' % i
        c = P(RING_R, a, RING_Z)
        if i % 2 == 0:
            cyl(b, c - tan(a) * 0.062, c + tan(a) * 0.062, 0.090, bn, edge(COPPER, COPPER_L, 0.6), Z, n=16)
            p0, p1 = P(0.842, a, 0.535), P(0.884, a, 0.275)
            b.tube([p0.lerp(p1, t) for t in (0, 0.06, 0.94, 1)], [(0.045, 0.02), (0.060, 0.03), (0.066, 0.03), (0.05, 0.02)], bn,
                   edge(COPPER, COPPER_L, 0.8), n=12, up=rad(a), e=6, capk=0.03)
            cyl(b, P(0.868, a, 0.445) - tan(a) * 0.045, P(0.868, a, 0.445) + tan(a) * 0.045, 0.030, bn, STEEL, Z, n=10, mat=STEELM)
            for sx in (-1, 1):
                for z in (0.30, 0.37):
                    rivet(b, P(0.912 - (z - 0.275) * 0.16, a, z) + tan(a) * 0.04 * sx, rad(a), bn, 0.012, COPPER_L)
        else:
            c2 = P(0.765, a, 0.525)
            box(b, c2 - tan(a) * 0.135, c2 + tan(a) * 0.135, 0.125, 0.105, bn, edge(NAVY, NAVY_L, 0.8), Z, e=7, bev=0.18)
            c3 = P(0.765, a, 0.635)
            box(b, c3 - tan(a) * 0.10, c3 + tan(a) * 0.10, 0.085, 0.016, bn, edge(NAVY_L, STEEL_L, 0.8), Z, e=7, n=12)
            for sx in (-1, 1):
                for sr in (-1, 1):
                    rivet(b, c3 + tan(a) * 0.075 * sx + rad(a) * 0.06 * sr + Z * 0.016, Z, bn, 0.012, STEEL_L)
            lamp(b, P(0.905, a, 0.50), rad(a), 0.034, bn, 'lampc%d' % i, NAVY, GLOWM)
    # --- coil ring: eight ribbed segments, a dark core under a glowing shell, and the two running beads
    for i in range(8):
        a0 = i * D45 + radians(3)
        k = 2 * TURNS + 1
        pts = [P(RING_R, a0 + radians(39) * j / (k - 1), RING_Z) for j in range(k)]
        b.tube(pts, [COIL[j % 2] for j in range(k)], 'glow%d' % i, BLACK, n=10, up=Z, mat=GLOWM, caps=(False, False))
        b.tube(pts, [CORE_R[j % 2] for j in range(k)], 'coil%d' % i, COIL_OFF, n=8, up=Z, mat=CORE, caps=(False, False))
    for bn, a in (('beadA', D45), ('beadB', 5 * D45)):
        pts = [P(RING_R, a + radians(4.2) * (j - 3) / 3, RING_Z) for j in range(7)]
        b.tube(pts, [0.050, 0.066, 0.071, 0.072, 0.071, 0.066, 0.050], bn, BLACK, n=10, up=Z, mat=HOT)
    # --- pedestal on the apex: flange, yellow ring with grey teeth, top plate
    cyl(b, (0, 0, 0.740), (0, 0, 0.778), 0.275, 'ped', edge(STEEL, STEEL_L, 0.9), X, n=32, mat=STEELM, bev=0.05)
    cyl(b, (0, 0, 0.778), (0, 0, 0.832), 0.200, 'ped', YEL, X, n=32, bev=0.05)
    cyl(b, (0, 0, 0.832), (0, 0, PED_Z), 0.170, 'ped', STEEL, X, n=24, mat=STEELM, bev=0.05)
    for j in range(8):
        a = j * D45 + D45 / 2
        box(b, P(0.255, a, 0.782), P(0.180, a, 0.838), 0.022, 0.020, 'ped', STEEL_L, Z, n=8, mat=STEELM)
        rivet(b, P(0.243, j * D45, 0.778), Z, 'ped', 0.013, STEEL_L, mat=STEELM)
    # --- three coil posts and the cap
    cyl(b, (0, 0, PED_Z), (0, 0, CAP_Z0 + 0.01), 0.032, 'posts', STEEL_D, X, n=10, mat=STEELM)
    for k, a in enumerate(POSTS):
        p = P(POST_R, a, 0)
        cyl(b, p + Z * PED_Z, p + Z * (CAP_Z0 + 0.01), 0.024, 'posts', COIL_OFF, X, n=8, mat=CORE)
        zs = [0.862 + 0.086 * j / 12 for j in range(13)]
        b.tube([p + Z * z for z in zs], [0.038 if j % 4 == 2 else 0.031 if j % 4 else 0.016 for j in range(13)], 'pglow%d' % k,
               BLACK, n=10, up=X, mat=GLOWM, capk=0.1)
    zs = (CAP_Z0, 0.975, 0.990, 1.012, 1.035, 1.050, TOP - 0.004)
    b.tube([(0, 0, z) for z in zs], [0.095, 0.130, 0.137, 0.132, 0.105, 0.065, 0.02], 'cap',
           lambda t, th, co: mix(STEEL, STEEL_L, ss(0.99, 1.05, co.z)), n=24, up=X, mat=STEELM, capk=0.2)
    # --- two arcs between the posts and the cap (hidden by shrinking them into the cap)
    for bn, a, pts in (('arc0', 0.35, [(0.105, 0.0, 0.94), (0.165, 0.03, 0.985), (0.150, -0.025, 1.03), (0.20, 0.02, 1.062), (0.135, 0.0, 1.095)]),
                       ('arc1', 2.6, [(0.10, 0.0, 0.93), (0.175, -0.03, 0.96), (0.185, 0.03, 1.01), (0.145, 0.0, 1.045)])):
        b.tube([Rz(a) @ V(p) for p in pts], [0.004, 0.006, 0.006, 0.006, 0.003][:len(pts)], bn, BLACK, n=5, mat=HOT)

# ------------------------------------------------------------------ clips
MOVED = (['skirt%d' % k for k in range(4)] + ['lamps%d' % k for k in range(4)] + ['butt%d' % k for k in range(4)] + ['strip', 'dome']
         + ['clamp%d' % i for i in range(8)] + ['lampc%d' % i for i in (1, 3, 5, 7)] + ['coil%d' % i for i in range(8)] + ['ped', 'posts', 'cap'])
SCALED = (['clamp%d' % i for i in range(8)] + ['glow%d' % i for i in range(8)] + ['pglow%d' % k for k in range(3)] + ['arc0', 'arc1', 'cap'])
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
ARC_ON = {'arc0': ((0, 3, 0.0), (20, 23, 115.0), (45, 48, 0.0)), 'arc1': ((0, 1, 0.0), (9, 11, -70.0), (31, 34, 160.0), (47, 48, 0.0))}

def idle(f):
    fk, sc = rest()
    for i in range(8):   # a swell runs round the ring behind the beads
        u = (f - (5 + 5.4 * i)) / 5.0
        s = 1 + 0.09 * cos(u * pi / 2) ** 2 if abs(u) < 1 else 1.0
        sc['glow%d' % i] = (s, s, s)
    for n in ('beadA', 'beadB'):
        fk[n] = (Rz(pi * f / IDLE),)
    for k in range(3):   # the top coils pulse one after another, twice per loop
        s = 1 + 0.16 * sin(pi * ((f / 24 + k / 3) % 1.0)) ** 2 - 0.16 * sin(pi * (k / 3)) ** 2
        sc['pglow%d' % k] = (s, 1.0, s)
    for n, on in ARC_ON.items():
        sc[n] = GONE
        for f0, f1, deg in on:
            if f0 <= f <= f1:
                j = 1.0 if deg == 0.0 else 0.85 + 0.25 * hsh(f, deg)
                sc[n] = (j, j, j)
                fk[n] = (Rz(radians(deg)),)
    return fk, planted, sc

CONSTRUCT = 72

def rise(f, start, dur, depth):
    """Height offset of a part that comes up from `depth` below its place, overshoots a little and settles."""
    return curve([(start, -depth, 's'), (start + dur * 0.75, 0.012, 'o'), (start + dur, 0.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k in range(4):
        fk['skirt%d' % k] = (I4, (0, 0, rise(f, 2 + 2.5 * k, 10, 0.50)))
        fk['butt%d' % k] = (I4, (0, 0, rise(f, 9 + 2 * k, 10, 0.70)))
        on = curve([(57 + 0.5 * k, 1, 's'), (59 + 0.5 * k, 0, 'o')], f)
        fk['lamps%d' % k] = (I4, tuple(rad(k * 2 * D45) * -0.06 * on))
    fk['dome'] = (I4, (0, 0, rise(f, 16, 12, 0.90)))
    for i in range(8):
        a, t0 = i * D45, 26 + 1.2 * i
        s = curve([(t0, 0.02, 's'), (t0 + 2.5, 1.0, 'o')], f)
        fk['clamp%d' % i] = (I4, (0, 0, curve([(t0, 0.30, 's'), (t0 + 4.5, -0.008, 'i'), (t0 + 6, 0.0, 's')], f)))
        sc['clamp%d' % i] = (s, s, s)
        if i % 2:
            on = curve([(55.5 + 0.25 * i, 1, 's'), (57.5 + 0.25 * i, 0, 'o')], f)
            fk['lampc%d' % i] = (I4, tuple(rad(a) * -0.055 * on))
        am, t1 = (i + 0.5) * D45, 36 + 0.9 * i
        out = curve([(t1, 1, 's'), (t1 + 6, 0, 'o')], f)
        fk['coil%d' % i] = (I4, tuple(rad(am) * -0.25 * out - Z * 0.03 * out))
        g = curve([(56 + 0.6 * i, 0.4, 's'), (57.5 + 0.6 * i, 1.12, 'o'), (59.5 + 0.6 * i, 1.0, 's')], f)
        sc['glow%d' % i] = (g, g, g)
    fk['ped'] = (I4, (0, 0, rise(f, 44, 6, 0.24)))
    fk['posts'] = (I4, (0, 0, rise(f, 48, 5, 0.17)))
    fk['cap'] = (I4, (0, 0, rise(f, 51, 5, 0.24)))
    fk['strip'] = (I4, tuple(rad(radians(-18)) * -0.03 * curve([(58, 1, 's'), (60, 0, 'o')], f)))
    for k in range(3):
        g = curve([(59 + k, 0.4, 's'), (60.5 + k, 1.2, 'o'), (62.5 + k, 1.0, 's')], f)
        sc['pglow%d' % k] = (g, 1.0, g)
    for n, t0, deg in (('arc0', 61, 0.0), ('arc1', 63, 0.0)):   # the first arcs strike as the top coils come on
        fl = 0.02 if f < t0 or f in (t0 + 2, t0 + 3, t0 + 6) else 1.0
        sc[n] = (fl, fl, fl)
    return fk, planted, sc

UNIT = dict(
    slug='capacitor_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/capacitor_dome_idle.png',
    describe='a low round armoured capacitor building: a ribbed grey steel dome on a stepped grey octagonal stone and steel plinth, a ring of glowing cyan coil segments around its shoulder held by copper clamps and navy blue clamps, a yellow and blue plated skirt with a black-and-yellow hazard-stripe band, and on top a small pedestal with three short glowing coil posts under a grey cap',
    paint_style='worn riveted steel and stone in grey, plated armour in yellow and navy blue with black-and-yellow hazard stripes, copper clamps, scratches, chipped paint and rust streaks, glowing cyan coils and round cyan lamps.',
    paint_notes={v: 'The row of small status lights and the three pegs exist only on the front of the building: here the plinth step under the skirt is plain grey stone, with no lights and no pegs on it.' for v in ('side', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
