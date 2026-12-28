"""Plasma Siphon Dome (automaton_directorate gas extractor, footprint 3 x 3 cells = 3 x 3 m): a riveted dome of
blue, grey and yellow plates under eight grey ribs, a yellow belt, a vent chimney on a flange on top, and seven
glowing magenta plasma tubes that rise from pumps around the plinth into ports on the dome. The door faces +X.
Run: ../../kit/unit.sh buildings/plasma_siphon_dome stills clip=Idle clip=Construct

The building is mirror-symmetric about the XZ plane (the side paint view is mirrored onto both flanks). Bays are
centred on k * 45 degrees: 0 door, lamp and the small tube from the chimney; +-45 a round pump with a straight
tube into a hood; +-90 a box pump with a long tube held by a clamp; +-135 a round pump with an elbow tube; 180 a
vent box and a lamp. The ribs stand between the bays.

Glow materials are constant, so the clips work with bones alone: a tube's glowing shell is cut into pieces that
shrink into the dark core tube to go out, a bright sleeve ('bead') runs up every tube from inside its pump into
its port, and the fan in the chimney turns over the glowing vent."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STONE = L(0.36, 0.36, 0.37); STONE_D = L(0.24, 0.24, 0.26)
STEEL = L(0.50, 0.51, 0.52); STEEL_L = L(0.64, 0.65, 0.65); STEEL_D = L(0.29, 0.30, 0.32)
NAVY = L(0.20, 0.33, 0.52); NAVY_L = L(0.30, 0.44, 0.64); NAVY_D = L(0.13, 0.21, 0.36)
YEL = L(0.86, 0.64, 0.15); YEL_D = L(0.60, 0.43, 0.10); BLACK = L(0.08, 0.08, 0.09)
BRASS = L(0.70, 0.48, 0.24); BRASS_L = L(0.86, 0.66, 0.38)
TUBE_OFF = L(0.20, 0.09, 0.26)
PLATE, STEELM, GLOWM, PLASMA, HOT, CORE = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.25, 0.80, 1.0), emit=1.1, rough=0.3),           # lamps and conduits
    dict(name='Plasma', color=L(0.87, 0.36, 0.96), emit=1.25, rough=0.25),       # the plasma tubes and the vent
    dict(name='PlasmaHot', color=L(1.0, 0.74, 1.0), emit=1.5, rough=0.25),      # the running beads
    dict(name='TubeCore', rough=0.35, coat=0.4, metallic=0.2, paint=False),     # the unlit tube under the glow
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

# ------------------------------------------------------------------ dimensions (metres)
PL_R, PL_Z = 1.24, 0.125          # plinth apothem and top
DOME_R, DOME_ZC = 1.22, 0.05      # sphere of the dome
BELT = (0.455, 0.58)
FL_Z0, FL_Z1, RING_Z = 1.14, 1.22, 1.28   # flange under the chimney, top of the yellow ring
CH_R, CH_LIP, CH_Z1, CH_TOP = 0.26, 0.315, 1.58, 1.76
RIBS = [D45 / 2 + k * D45 for k in range(8)]

def dome_r(z):
    return sqrt(DOME_R ** 2 - (z - DOME_ZC) ** 2)

def dome_n(a, z):
    """Outward normal of the dome at angle a and height z."""
    return V((dome_r(z) * cos(a), dome_r(z) * sin(a), z - DOME_ZC)).normalized()

def smooth(rz, a, per=3):
    """A smooth 3D path through the (r, z) points of the vertical plane at angle a."""
    return cr([P(r, a, z) for r, z in rz], (len(rz) - 1) * per + 1)

# the seven plasma tubes: name -> (angle, radius, pieces of the glowing shell, path as (r, z))
STRAIGHT = [(1.30, 0.36), (1.30, 0.48), (1.30, 0.60), (1.30, 0.72), (1.30, 0.86)]
LONG = [(1.29, 0.36), (1.29, 0.58), (1.23, 0.75), (1.11, 0.90), (0.96, 1.01), (0.83, 1.065), (0.72, 1.05)]
ELBOW = [(1.32, 0.40), (1.32, 0.80), (1.29, 0.92), (1.21, 1.00), (1.08, 1.03), (0.92, 1.03), (0.80, 1.03)]
TOPT = [(0.22, 1.31), (0.36, 1.33), (0.50, 1.33), (0.62, 1.27), (0.70, 1.16), (0.745, 1.04), (0.75, 0.98)]
TUBES = {}
for nm, a, r, pcs, rz in (('tf0', -D45, 0.088, 1, STRAIGHT), ('tf1', D45, 0.088, 1, STRAIGHT),
                          ('tl0', -2 * D45, 0.085, 4, LONG), ('tl1', 2 * D45, 0.085, 4, LONG),
                          ('te0', -3 * D45, 0.10, 3, ELBOW), ('te1', 3 * D45, 0.10, 3, ELBOW),
                          ('tt', 0.0, 0.05, 2, TOPT)):
    pts = smooth(rz, a)
    m = len(pts) - 1
    cuts = [round(m * i / pcs) for i in range(pcs + 1)]
    TUBES[nm] = dict(a=a, r=r, pts=pts, cuts=cuts)
PUMPS = [('pump%d' % i, a) for i, a in enumerate((-D45, D45, -2 * D45, 2 * D45, -3 * D45, 3 * D45, pi))]

def along(pts, u):
    """Point and direction at fraction u (0..1) of the length of a polyline."""
    ln = [(q - p).length for p, q in zip(pts, pts[1:])]
    d = max(0.0, min(1.0, u)) * sum(ln)
    for p, q, l in zip(pts, pts[1:], ln):
        if d <= l or q is pts[-1]:
            return p.lerp(q, min(1.0, d / l)), (q - p).normalized()
        d -= l

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for k, a in enumerate(RIBS):
    bone('rib%d' % k, P(1.25, a, 0.11), P(1.25, a, 0.31), 'root')
for k in range(8):
    bone('gore%d' % k, P(1.0, k * D45, 0.12), P(1.0, k * D45, 0.32), 'root')
    bone('fit%d' % k, P(0.95, k * D45, 0.80), P(1.1, k * D45, 0.80), 'root')
bone('door', (1.0, 0, 0.26), (1.2, 0, 0.26), 'root')
for k, a in ((0, 0.0), (1, pi)):
    bone('lens%d' % k, P(1.05, a, 0.78), P(1.15, a, 0.78), 'root')
bone('top', (0, 0, FL_Z0), (0, 0, FL_Z0 + 0.2), 'root')
bone('fan', (0, 0, 1.52), (0, 0, 1.62), 'top')
bone('vent', (0, 0, 1.42), (0, 0, 1.50), 'top')
for nm, a in PUMPS:
    bone(nm, P(1.31, a, 0.0), P(1.31, a, 0.2), 'root')
for i, a in enumerate((-D45, D45)):
    bone('cyan%d' % i, P(1.30, a, 0.20), P(1.30, a, 0.30), 'root')
for nm, t in TUBES.items():
    pts = t['pts']
    bone(nm, pts[0], pts[0] + (pts[1] - pts[0]).normalized() * 0.1, 'root')
    for j, (c0, c1) in enumerate(zip(t['cuts'], t['cuts'][1:])):
        bone('%s_g%d' % (nm, j), pts[c0], pts[c1], nm)
    bone(nm + '_b', pts[0], pts[0] + (pts[1] - pts[0]).normalized() * 0.1, 'root')

# ------------------------------------------------------------------ model
def stone(t, th, co):
    h = (sin(round(th / (pi / 8)) * 12.9898) * 43758.5453) % 1.0
    return mix(STONE_D, STONE, 0.3 + 0.7 * h) if hypot(co.x, co.y) > 1.1 else STONE_D

def dome_col(t, th, co):
    a = atan2(co.y, co.x)
    k = round(a / D45) % 8
    z = co.z
    if z < 0.582:
        return mix(NAVY_D, NAVY, ss(0.12, 0.40, z))
    if z < 0.88:
        return NAVY if k in (1, 7) else mix(STEEL_D, STEEL, ss(0.58, 0.80, z))
    return mix(YEL_D, YEL, ss(0.88, 1.0, z)) if k in (0, 4) else STEEL

def gore_of(t, co):
    return [('gore%d' % (round((atan2(co.y, co.x) - 1e-4) / D45) % 8), 1.0)]

def rib_col(a):
    def f(t, th, co):
        z = co.z
        if z < 0.605:
            return mix(NAVY, NAVY_L, ss(0.15, 0.5, z))
        outer = (co - V((0, 0, DOME_ZC))).length > DOME_R + 0.045
        tg = co.dot(tan(a))
        if outer and 0.64 < z < 0.85 and abs(tg) < 0.07:
            return YEL if round((z - 0.645) / 0.04) % 2 == 0 else BLACK
        return STEEL_L if outer else STEEL
    return f

def round_pump(b, bn, a, r, h):
    """A blue drum on a grey foot ring with a brass collar on top and a vent on its outer face."""
    c = P(1.30 if h < 0.43 else 1.32, a, 0)
    cyl(b, c + Z * 0.004, c + Z * 0.09, r + 0.012, bn, STEEL_D, X, n=16, mat=STEELM, bev=0.1)
    cyl(b, c + Z * 0.08, c + Z * h, r, bn, edge(NAVY, NAVY_L, 0.85), X, n=16, bev=0.12)
    cyl(b, c + Z * (h - 0.01), c + Z * (h + 0.07), r * 0.68, bn, edge(BRASS, BRASS_L, 0.8), X, n=14, bev=0.12)
    p = c + rad(a) * r + Z * 0.21
    box(b, p - rad(a) * 0.02, p + rad(a) * 0.012, 0.055, 0.075, bn, BLACK, Z, e=6, n=12, mat=STEELM)

def box_pump(b, bn, a, collar=True):
    """A blue box on the ground with a dark grille on its outer face; its outer face lies on the footprint edge."""
    c = P(1.30, a, 0.004)
    box(b, c, c + Z * 0.42, 0.21, 0.19, bn, edge(NAVY, NAVY_L, 0.8), rad(a), e=7, bev=0.12)
    box(b, c, c + Z * 0.07, 0.215, 0.193, bn, STEEL_D, rad(a), e=7, mat=STEELM, bev=0.1, n=12)
    p = c + rad(a) * 0.19 + Z * 0.23
    box(b, p - rad(a) * 0.02, p + rad(a) * 0.007, 0.10, 0.09, bn, BLACK, Z, e=7, n=12, mat=STEELM)
    for s in (-1, 1):
        for z in (0.12, 0.36):
            rivet(b, c + rad(a) * 0.186 + tan(a) * 0.165 * s + Z * z, rad(a), bn, 0.018, STEEL_L)
    if collar:
        q = P(1.29, a, 0.415)
        cyl(b, q, q + Z * 0.075, 0.115, bn, edge(BRASS, BRASS_L, 0.8), X, n=14, bev=0.12)

def hood(b, bn, a, r0, z0, r1, z1, w, d):
    """An arched blue housing leaning on the dome from (r0, z0) up to (r1, z1)."""
    box(b, P(r0, a, z0), P(r1, a, z1), w, d, bn, edge(NAVY, NAVY_L, 0.8), rad(a), e=5, bev=0.3)

def build_base(b):
    lathe(b, [(0.012, 0), (PL_R, 0), (PL_R, PL_Z - 0.025), (PL_R - 0.025, PL_Z), (0.012, PL_Z)], 'root', stone, n=32, sides=16)
    for k, a in enumerate(RIBS):   # a grey foot under every rib, a yellow block on it
        box(b, P(1.12, a, 0.085), P(1.497, a, 0.085), 0.14, 0.082, 'root', edge(STEEL, STEEL_L, 0.8), Z, e=6, n=12, mat=STEELM, bev=0.25)
        box(b, P(1.21, a, 0.20), P(1.36, a, 0.20), 0.07, 0.06, 'root', edge(YEL, YEL_D, 0.8), Z, e=6, n=12, bev=0.2)
        rivet(b, P(1.435, a, 0.167), Z, 'root', 0.022, STEEL_L, mat=STEELM)

def build_dome(b):
    zs = [0.12, 0.25, 0.38, 0.47, 0.578, 0.586, 0.70, 0.80, 0.876, 0.884, 0.98, 1.06, 1.13, 1.20]
    b.tube([(0, 0, z) for z in zs], [dome_r(z) for z in zs], gore_of, dome_col, n=64, up=X, caps=(False, True), capk=0.1)
    for k in range(8):   # the yellow belt, one piece per bay
        a = k * D45
        lathe(b, [(1.10, 0.455), (1.185, 0.455), (1.200, 0.475), (1.165, 0.565), (1.14, 0.58), (1.06, 0.58)], 'gore%d' % k,
              lambda t, th, co: mix(YEL_D, YEL, ss(0.45, 0.50, co.z)), n=6, a0=a - D45 / 2, a1=a + D45 / 2)
    for k, a in enumerate(RIBS):
        bn = 'rib%d' % k
        zs = [0.125, 0.26, 0.40, 0.50, 0.60, 0.61, 0.645, 0.685, 0.725, 0.765, 0.805, 0.845, 0.97, 1.08, 1.165]
        lo = [z < 0.605 for z in zs]
        b.tube([P(dome_r(z) + (0.075 if l else 0.03), a, z) for z, l in zip(zs, lo)],
               [(0.105, 0.05) if l else (0.078, 0.032) for l in lo], bn, rib_col(a), n=12, up=rad(a) + Z, e=6, capk=0.05)
        for z, off in ((0.22, 0.125), (0.42, 0.125), (0.625, 0.062), (0.865, 0.062), (1.06, 0.062)):
            rivet(b, P(dome_r(z) + off, a, z), dome_n(a, z), bn, 0.022, STEEL_L, mat=STEELM)

def build_top(b):
    cyl(b, (0, 0, FL_Z0), (0, 0, FL_Z1), 0.51, 'top', edge(STEEL, STEEL_L, 0.9), X, n=32, mat=STEELM, bev=0.04)
    cyl(b, (0, 0, FL_Z1 - 0.01), (0, 0, RING_Z), 0.37, 'top', YEL, X, n=32, bev=0.04)
    wall = lambda t, th, co: BLACK if hypot(co.x, co.y) < 0.24 and co.z < CH_TOP - 0.01 else mix(STEEL_D, STEEL, ss(1.25, 1.6, co.z))
    lathe(b, [(0.012, FL_Z1), (CH_R, FL_Z1), (CH_R, CH_Z1 - 0.02), (CH_LIP, CH_Z1), (CH_LIP, CH_TOP - 0.02), (CH_LIP - 0.02, CH_TOP),
              (0.235, CH_TOP), (0.225, 1.40), (0.012, 1.40)], 'top', wall, n=32, mat=STEELM)
    for j in range(8):
        a = RIBS[j]
        box(b, P(0.47, a, 1.235), P(0.27, a, 1.43), 0.032, 0.055, 'top', STEEL_L, rad(a) + Z, n=8, e=8, mat=STEELM)
        rivet(b, P(0.44, j * D45 + 0.2, FL_Z1), Z, 'top', 0.022, STEEL_L, mat=STEELM)
        rivet(b, P(CH_LIP, j * D45, 1.67), rad(j * D45), 'top', 0.022, STEEL_L, mat=STEELM)
    # the elbow housing where the small tube leaves the chimney
    cyl(b, P(0.24, 0, 1.315), P(0.37, 0, 1.33), 0.078, 'top', STEEL, Z, n=12, mat=STEELM)
    # fan and glowing vent inside the bore
    cyl(b, (0, 0, 1.49), (0, 0, 1.55), 0.045, 'fan', STEEL_D, X, n=8, mat=STEELM)
    for j in range(4):
        a = j * pi / 2
        box(b, P(0.03, a, 1.52), P(0.215, a, 1.52), 0.048, 0.012, 'fan', STEEL_D, Z + tan(a) * 0.45, e=4, n=8, mat=STEELM)
    cyl(b, (0, 0, 1.39), (0, 0, 1.42), 0.215, 'vent', BLACK, X, n=16, mat=PLASMA, bev=0.05)

def build_fittings(b):
    # --- bay 0: the door in a blue arch, a hooded lamp above it; bay 180: a vent box and the same lamp
    box(b, (1.0, 0, 0.26), (1.335, 0, 0.26), 0.235, 0.25, 'door', edge(NAVY, NAVY_L, 0.8), Z, e=6, bev=0.15)
    arch = [(1.36, -0.25, 0.02), (1.36, -0.25, 0.38), (1.36, -0.15, 0.53), (1.36, 0.15, 0.53), (1.36, 0.25, 0.38), (1.36, 0.25, 0.02)]
    b.tube(arch, [(0.05, 0.06)] * 6, 'door', edge(NAVY_L, NAVY, 0.8), n=10, up=X, e=6, capk=0.05)
    box(b, (1.33, 0, 0.245), (1.378, 0, 0.245), 0.19, 0.24, 'door', edge(STEEL, STEEL_L, 0.8), Z, e=7, n=12, mat=STEELM, bev=0.1)
    cyl(b, (1.37, 0, 0.30), (1.398, 0, 0.30), 0.075, 'door', STEEL_L, Z, n=12, mat=STEELM, bev=0.3)
    cyl(b, (1.39, 0, 0.30), (1.405, 0, 0.30), 0.042, 'door', STEEL_D, Z, n=10, mat=STEELM, bev=0.3)
    box(b, (1.20, 0, 0.04), (1.497, 0, 0.04), 0.27, 0.035, 'door', edge(STEEL, STEEL_L, 0.8), Z, e=7, n=12, mat=STEELM, bev=0.15)
    for y, z in ((-0.25, 0.12), (-0.25, 0.32), (0.25, 0.12), (0.25, 0.32), (-0.10, 0.535), (0.10, 0.535)):
        rivet(b, (1.42, y, z), X, 'door', 0.018, STEEL_L)
    for k, a in ((0, 0.0), (1, pi)):
        bn = 'fit%d' % (k * 4)
        hood(b, bn, a, 1.07, 0.63, 0.93, 0.88, 0.125, 0.11)
        n = (rad(a) * 0.864 + Z * 0.504)
        p = P(1.0, a, 0.755) + n * 0.105
        cyl(b, p - n * 0.06, p + n * 0.015, 0.082, bn, STEEL, Z, n=12, mat=STEELM)
        b.blob(p + n * 0.02, tan(a) * 0.06, 0.06, 0.03, 'lens%d' % k, BLACK, up=n, n=12, k=6, mat=GLOWM)
    # --- the small tube's port on the yellow panel
    n = dome_n(0, 1.02)
    cyl(b, P(dome_r(1.02), 0, 1.02) - n * 0.03, P(dome_r(1.02), 0, 1.02) + n * 0.045, 0.085, 'fit0', edge(BRASS, BRASS_L, 0.8), Y, n=12)
    # --- bays +-45: the hood the straight tube enters
    for k in (1, 7):
        a = k * D45
        box(b, P(1.10, a, 0.62), P(1.06, a, 0.90), 0.15, 0.13, 'fit%d' % k, edge(NAVY, NAVY_L, 0.8), rad(a), e=5, bev=0.25)
        box(b, P(0.92, a, 0.865), P(1.41, a, 0.865), 0.15, 0.085, 'fit%d' % k, edge(NAVY, NAVY_L, 0.8), Z, e=4, bev=0.3)
    # --- bays +-90: the clamp on the long tube and its brass port
    for k, nm in ((6, 'tl0'), (2, 'tl1')):
        a, bn, pts = k * D45, 'fit%d' % k, TUBES[nm]['pts']
        c, tg = pts[6], (pts[7] - pts[5]).normalized()
        cyl(b, c - tg * 0.075, c + tg * 0.075, 0.118, bn, edge(STEEL, STEEL_L, 0.7), tan(a), n=14, mat=STEELM)
        for s in (-1, 1):
            cyl(b, c + tg * 0.085 * s - tg * 0.02, c + tg * 0.085 * s + tg * 0.02, 0.105, bn, BRASS, tan(a), n=12)
        box(b, c - rad(a) * 0.05, P(dome_r(0.72) - 0.02, a, 0.72), 0.07, 0.055, bn, STEEL, Z, e=6, n=12, mat=STEELM)
        n = dome_n(a, 1.06)
        q = P(dome_r(1.06), a, 1.06)
        cyl(b, q - n * 0.03, q + n * 0.03, 0.14, bn, edge(BRASS, BRASS_L, 0.8), tan(a), n=14)
    # --- bays +-135: the big brass port of the elbow tube on a blue saddle
    for k in (3, 5):
        a, bn = k * D45, 'fit%d' % k
        cyl(b, P(0.78, a, 1.03), P(0.945, a, 1.03), 0.145, bn, edge(BRASS, BRASS_L, 0.8), Z, n=14)
        hood(b, bn, a, 0.97, 0.80, 0.74, 1.12, 0.17, 0.05)

def build_pumps(b):
    for i, (bn, a) in enumerate(PUMPS):
        if i < 2:
            round_pump(b, bn, a, 0.17, 0.40)
        elif i < 4:
            box_pump(b, bn, a)
        elif i < 6:
            round_pump(b, bn, a, 0.18, 0.45)
        else:
            box_pump(b, bn, a, collar=False)
    for i, a in enumerate((-D45, D45)):   # two cyan conduits beside each front pump
        c = P(1.30, a, 0)
        for s in (-1, 1):
            pts = [c + tan(a) * s * 0.15 + Z * 0.25, c + tan(a) * s * 0.25 + Z * 0.25,
                   c + tan(a) * s * 0.27 - rad(a) * 0.04 + Z * 0.17, c + tan(a) * s * 0.27 - rad(a) * 0.08 + Z * 0.10]
            b.tube(cr(pts, 7), [0.02] * 7, 'cyan%d' % i, BLACK, n=6, mat=GLOWM)

def build_tubes(b):
    for nm, t in TUBES.items():
        pts, r = t['pts'], t['r']
        b.tube(pts, [r * 0.8] * len(pts), nm, TUBE_OFF, n=8, mat=CORE, caps=(False, False))
        for j, (c0, c1) in enumerate(zip(t['cuts'], t['cuts'][1:])):
            b.tube(pts[c0:c1 + 2], [r] * len(pts[c0:c1 + 2]), '%s_g%d' % (nm, j), BLACK, n=10, mat=PLASMA, caps=(False, False))
        tg = (pts[1] - pts[0]).normalized()
        h = min(0.07, r * 1.1)
        b.tube([pts[0] + tg * h * u for u in (-1, -0.6, 0, 0.6, 1)], [r * 0.9, r * 1.15, r * 1.2, r * 1.15, r * 0.9], nm + '_b', BLACK,
               n=10, mat=HOT, capk=0.3)

def build(b):
    build_base(b)
    build_dome(b)
    build_top(b)
    build_fittings(b)
    build_pumps(b)
    build_tubes(b)

# ------------------------------------------------------------------ clips
GLOWS = ['%s_g%d' % (nm, j) for nm, t in TUBES.items() for j in range(len(t['cuts']) - 1)]
MOVED = ['top', 'lens0', 'lens1', 'fan'] + [nm + '_b' for nm in TUBES]
SCALED = (['rib%d' % k for k in range(8)] + ['gore%d' % k for k in range(8)] + ['fit%d' % k for k in range(8)] + ['door', 'top', 'vent', 'cyan0', 'cyan1']
          + [n for n, _ in PUMPS] + list(TUBES) + GLOWS + ['lens0', 'lens1'] + [nm + '_b' for nm in TUBES])
GONE = (0.02, 0.02, 0.02)
DARK = (0.6, 1.0, 0.6)   # a shell piece hidden inside the core tube

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
PHASE = dict(tf0=0.0, tf1=0.5, tl0=0.3, tl1=0.8, te0=0.6, te1=0.1, tt=0.45)

def idle(f):
    fk, sc = rest()
    fk['fan'] = (Rz(2 * pi * f / IDLE), (0, 0, 0))
    for nm, t in TUBES.items():
        pts = t['pts']
        u = (f / IDLE + PHASE[nm]) % 1.0
        p, tg = along(pts, u)
        tg0 = (pts[1] - pts[0]).normalized()
        fk[nm + '_b'] = (tg0.rotation_difference(tg).to_matrix().to_4x4(), tuple(p - pts[0]))
        pcs = len(t['cuts']) - 1
        for j in range(pcs):   # the shell swells a little where the bead is
            d = abs(u - (j + 0.5) / pcs)
            w = 1 + 0.07 * ss(0.5 / pcs + 0.12, 0.0, min(d, 1 - d))
            sc['%s_g%d' % (nm, j)] = (w, 1.0, w)
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur=5):
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

def construct(f):
    fk, sc = rest()
    for k in range(8):
        s = curve([(2 + 1.1 * k, 0.004, 's'), (11 + 1.1 * k, 1.0, 'o')], f)
        sc['rib%d' % k] = (1.0, s, 1.0)
        g = 13 + 2.1 * ((k * 3) % 8)
        s = curve([(g, 0.003, 's'), (g + 7, 1.03, 'o'), (g + 9, 1.0, 's')], f)
        sc['gore%d' % k] = (1.0, s, 1.0)
        sc['fit%d' % k] = pop(f, 44 + 0.7 * k)
    # the chimney waits as a speck inside the dome, then rises through its top
    sc['top'] = GONE if f < 36 else (1.0, 1.0, 1.0)
    fk['top'] = (I4, (0, 0, curve([(36, -0.66, 's'), (44, 0.015, 'o'), (46, 0.0, 's')], f)))
    sc['door'] = pop(f, 38, 6)
    for i, (n, a) in enumerate(PUMPS):
        sc[n] = pop(f, 36 + 1.4 * i, 6)
    for i, (nm, t) in enumerate(TUBES.items()):
        sc[nm] = pop(f, 48 + 1.0 * i, 5)
        sc[nm + '_b'] = GONE if f < 68 else (1.0, 1.0, 1.0)   # the bead waits inside its pump
        pcs = len(t['cuts']) - 1
        for j in range(pcs):   # the plasma fills the tube piece by piece
            t0 = 57 + 1.2 * i + 5.0 * j / pcs
            w = curve([(t0, DARK[0], 's'), (t0 + 2, 1.1, 'o'), (t0 + 4, 1.0, 's')], f)
            sc['%s_g%d' % (nm, j)] = (w, 1.0, w)
    for k, a in ((0, 0.0), (1, pi)):   # the lamps come on: the lens rises out of its housing
        on = curve([(61 + 2 * k, 1, 's'), (63 + 2 * k, 0, 'o')], f)
        fk['lens%d' % k] = (I4, tuple((rad(a) * 0.864 + Z * 0.504) * -0.07 * on))
        sc['lens%d' % k] = GONE if f < 56 else (1.0, 1.0, 1.0)
    sc['cyan0'] = pop(f, 60, 3)
    sc['cyan1'] = pop(f, 62, 3)
    sc['vent'] = pop(f, 64, 4)
    return fk, planted, sc

UNIT = dict(
    slug='plasma_siphon_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/plasma_siphon_dome_idle.png',
    describe='a round armoured gas extractor building: a riveted dome of navy blue, grey steel and yellow plates under eight grey steel ribs with black-and-yellow hazard plates, a yellow belt band around it, a wide grey vent chimney on a bolted flange on top, glowing magenta plasma tubes that rise from blue pumps with brass collars around its foot and bend into brass ports on the dome, a blue arched door and blue hooded round cyan lamps',
    paint_style='worn riveted steel in grey, plated armour in navy blue and yellow with black-and-yellow hazard stripes, brass collars, scratches, chipped paint and rust streaks, glowing magenta plasma tubes and round cyan lamps.',
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
