"""Spore Vent Dome (sylvan_swarm gas extractor, footprint 3 x 3 cells = 3 x 3 m, about 1.65 m tall): a woody funnel
with a wavy, rolled lip and a slime-webbed mouth, a fluted neck dotted with glowing amber pores, a skirt of twisting
roots that reach the edge of the footprint, three clusters of overlapping dark chitin plates (at about 0, 120 and
-120 degrees, so that the game camera at -60 degrees sees two of them flanking a glowing sac, as the artwork does),
glowing green sacs in woody sockets, lumpy egg sacs and slime between the roots. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/spore_vent_dome stills clip=Idle clip=Construct

Everything is irregular on purpose; the random numbers come from one seeded generator, so the build is repeatable.
The two flanks differ, so the side paint view is not mirrored and a 'left' view is added.
Idle: the neck and lip breathe, pores and sacs pulse, the plates lift a little, the roots stir.
Construct: a low closed bud rises and opens, the roots creep out, the plates slide into place from below upward,
the sacs swell and the pores light one after another."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import exp

RNG = random.Random(20261230)
U = RNG.uniform
D = pi / 180

# ------------------------------------------------------------------ colours and materials
BARK = L(0.36, 0.23, 0.13); BARK_L = L(0.50, 0.34, 0.19); BARK_D = L(0.20, 0.12, 0.07); BARK_DD = L(0.10, 0.07, 0.04)
LIP = L(0.50, 0.33, 0.18); LIP_L = L(0.62, 0.44, 0.25)
MOSS = L(0.30, 0.38, 0.12); MOSS_L = L(0.45, 0.55, 0.18)
INNER = L(0.36, 0.42, 0.13); INNER_D = L(0.17, 0.19, 0.07); THROAT = L(0.045, 0.05, 0.025)
WEB = L(0.56, 0.64, 0.22); SLIME = L(0.45, 0.72, 0.14); SLIME_D = L(0.25, 0.45, 0.08)
CH_G = L(0.16, 0.34, 0.23); CH_T = L(0.13, 0.30, 0.29); CH_V = L(0.31, 0.23, 0.38); CH_L = L(0.42, 0.52, 0.46); CH_DD = L(0.07, 0.07, 0.09)
HORN = L(0.72, 0.62, 0.40); HORN_D = L(0.36, 0.26, 0.15)
SAC_D = L(0.04, 0.26, 0.06); SAC = L(0.16, 0.66, 0.12); SAC_L = L(0.72, 1.0, 0.45)
AMB_D = L(0.50, 0.20, 0.03); AMB = L(0.95, 0.55, 0.08); AMB_L = L(1.0, 0.86, 0.38)
EGG = L(0.36, 0.50, 0.14); EGG_L = L(0.55, 0.68, 0.24); EGG_D = L(0.16, 0.25, 0.07)
WOOD, CHITIN, WET, SACM, POREM, MOUTH = range(6)
MATS = [
    dict(name='Wood', rough=0.85, coat=0.0),
    dict(name='Chitin', rough=0.62, coat=0.12),
    dict(name='Wet', rough=0.18, coat=1.0),
    dict(name='Sac', emit=0.35, rough=0.15, coat=1.0, paint=False),     # tones from vertex colours
    dict(name='Pore', emit=0.65, rough=0.3, paint=False),
    dict(name='Mouth', rough=0.6, coat=0.15),                           # the mouth's lining: moist, but it must stay dark
]

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def table(keys, n=160):
    """A smooth function y(x) through the keys [(x, y), ...] (x ascending)."""
    pts = cr([V(k) for k in keys], n)
    def f(x):
        if x <= pts[0].x:
            return pts[0].y
        for p0, p1 in zip(pts, pts[1:]):
            if x <= p1.x:
                return p0.y + (p1.y - p0.y) * (x - p0.x) / max(p1.x - p0.x, 1e-9)
        return pts[-1].y
    return f

def lin(keys, x):
    """Piecewise linear y(x) through [(x, y), ...]."""
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * max(0.0, x - x0) / (x1 - x0)
    return keys[-1][1]

# ------------------------------------------------------------------ the funnel's shape (metres)
LIP_Z = 1.52
ROUT = table([(0.0, 1.22), (0.12, 1.12), (0.30, 0.96), (0.55, 0.77), (0.80, 0.62), (1.0, 0.56), (1.15, 0.545), (1.30, 0.58), (1.42, 0.66), (LIP_Z, 0.76)])
RIN = table([(0.40, 0.05), (0.50, 0.18), (0.70, 0.27), (0.90, 0.35), (1.10, 0.43), (1.28, 0.49), (1.42, 0.58), (LIP_Z, 0.67)])
ZWALL = table([(0.56, 1.0), (0.62, 0.80), (0.77, 0.55), (0.96, 0.30), (1.12, 0.12), (1.22, 0.0), (1.32, 0.0)])   # height of the outer wall at a radius
PH = [U(0, 2 * pi) for _ in range(16)]

def flute(th): return 0.5 * sin(11 * th + PH[0]) + 0.3 * sin(7 * th + PH[1]) + 0.2 * sin(17 * th + PH[2])
def wave_z(th): return 0.5 * sin(5 * th + PH[3]) + 0.3 * sin(3 * th + PH[4]) + 0.2 * sin(8 * th + PH[5])
def wave_r(th): return 0.5 * sin(4 * th + PH[6]) + 0.3 * sin(7 * th + PH[7]) + 0.2 * sin(2 * th + PH[8])
def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

def lumpy(r, z, th, kind):
    """The funnel's irregularity: flutes outside ('o'), ridges inside ('i'), and the wave of the lip ('l' too)."""
    wl = ss(1.05, LIP_Z, z) ** 1.5
    if kind == 'o':
        r *= 1 + (0.035 + 0.075 * ss(0.9, 0.2, z)) * flute(th + 0.3 * (1.2 - z))
    elif kind == 'i':
        r *= 1 + 0.05 * sin(9 * th + PH[9] + 2 * z) * ss(0.42, 0.7, z)
    return P(r + wl * 0.05 * wave_r(th), th, z + wl * 0.07 * wave_z(th))

def wall(z, th, d=0.0, inside=False):
    """A point d metres off the funnel's outer wall (or off its inner wall, toward the axis) at height z, angle th."""
    return lumpy(RIN(z) - d, z, th, 'i') if inside else lumpy(ROUT(z) + d, z, th, 'o')

def wall_normal(z, th):
    k = (ROUT(z + 0.03) - ROUT(z - 0.03)) / 0.06
    return (rad(th) - Z * k).normalized()

def fw(t, co):
    """Weights of the funnel by height: trunk, breathing neck, lip."""
    wr = ss(1.36, 1.56, co.z)
    wn = ss(0.90, 1.15, co.z) * (1 - wr)
    return [('trunk', 1 - wr - wn), ('neck', wn), ('rim', wr)]

# ------------------------------------------------------------------ layout (all fixed by the seed)
def edge_r(th):
    """Distance from the centre to the edge of the footprint square in direction th."""
    return 1.5 / max(abs(cos(th)), abs(sin(th)))

def root_path(th0, r0, r1, thick, twist, wob, curl, m=15, taper=0.75):
    """Centre line and radii of a root lying on the funnel's skirt from radius r0 out to r1."""
    ph, fq = U(0, 2 * pi), U(1.2, 2.2)
    pts, rr, pol = [], [], []
    for i in range(m):
        t = i / (m - 1)
        r = r0 + (r1 - r0) * t ** 0.9
        th = th0 + twist * t + wob * sin(fq * pi * t + ph) * t + curl * ss(0.7, 1.0, t)
        a = thick * (0.55 + 0.45 * ss(0, 0.15, t)) * (1 - t ** 1.6) ** taper * (1 + 0.12 * sin(7 * t + ph)) + 0.012
        p = P(r, th, max(ZWALL(r) + a * 0.7, a * 0.9 + 0.006))
        lim = 1.5 - a * 1.1
        p.x, p.y = max(-lim, min(lim, p.x)), max(-lim, min(lim, p.y))
        pts.append(p); rr.append((a * 1.1, a * 0.9)); pol.append((r, th, a))
    return pts, rr, pol

ROOTS = []     # (bone, points, radii, tone phase)
NR = 15
for i in range(NR):
    th0 = i * 2 * pi / NR + U(-0.12, 0.12)
    twist, curl = U(-0.45, 0.45), U(-0.5, 0.5)
    r1 = min(edge_r(th0 + twist + curl), 1.8) * U(0.9, 1.0)
    pts, rr, pol = root_path(th0, ROUT(U(0.80, 0.98)), r1, U(0.11, 0.16), twist, U(0.05, 0.14), curl)
    ROOTS.append(('root%d' % i, pts, rr, U(0, 6)))
    if i % 5 not in (2, 4):   # a fork
        k = RNG.randint(5, 8)
        r, th, a = pol[k]
        tw = RNG.choice((-1, 1)) * U(0.25, 0.5)
        p2, r2, _ = root_path(th, r, min(edge_r(th + tw), 1.8) * U(0.82, 0.98), a * 0.95, tw, U(0.03, 0.1), U(-0.4, 0.4), m=9, taper=0.9)
        ROOTS.append(('root%d' % i, p2, r2, U(0, 6)))
ROOTLETS = []
for i in range(16):
    th0 = i * 2 * pi / 16 + U(-0.15, 0.15)
    tw = U(-0.4, 0.4)
    pts, rr, _ = root_path(th0, U(0.9, 1.12), min(edge_r(th0 + tw), 1.8) * U(0.8, 0.97), U(0.05, 0.075), tw, U(0.05, 0.15), U(-0.6, 0.6), m=9, taper=0.9)
    ROOTLETS.append(('rootlets%d' % (i % 4), pts, rr, U(0, 6)))

CLUSTER_A = [3 * D, 122 * D, -119 * D]
PLATE_LAYOUT = [(0.0, 0.33, 0.37, 0.26, 3), (-0.22, 0.03, 0.31, 0.25, 2), (0.22, 0.0, 0.30, 0.24, 2), (-0.03, -0.27, 0.34, 0.24, 1),
                (0.03, -0.50, 0.25, 0.15, 0)]   # (across, up the slope, half width, half length, row)
PLATES = []    # (bone, cluster, k, centre, T, U, N, half width, half length, tone)
CLUSTERS = []  # (centre, T, U, N)
for ci, A in enumerate(CLUSTER_A):
    N_ = (rad(A) * 0.73 + Z * 0.68).normalized()
    T_ = tng(A)
    U_ = N_.cross(T_).normalized()
    if U_.z < 0:
        U_ = -U_
    C = P(1.04, A, 0.58)
    CLUSTERS.append((C, T_, U_, N_))
    for k, (u, v, w, h, row) in enumerate(PLATE_LAYOUT):
        u, v, w, h = u + U(-0.03, 0.03), v + U(-0.025, 0.025), w * U(0.9, 1.1), h * U(0.92, 1.08)
        tw = U(-0.22, 0.22)                                # each plate is turned a little in the surface
        t2, u2 = T_ * cos(tw) + U_ * sin(tw), U_ * cos(tw) - T_ * sin(tw)
        c = C + T_ * u + U_ * v + N_ * (0.02 * row + 0.12 * (1 - (u / 0.5) ** 2 - (v / 0.65) ** 2))
        PLATES.append(('plate%d_%d' % (ci, k), ci, k, c, t2, u2, N_, w, h, U(0, 1)))

BIG_SACS = [('sac%d' % i, a * D + U(-0.05, 0.05), U(0.50, 0.58), 0.12, U(0.14, 0.165)) for i, a in enumerate((-60, 62, 178))]
BIG_SACS += [('sac%d' % (3 + i), CLUSTER_A[i] + s * U(27, 32) * D, U(0.92, 0.98), 0.05, U(0.09, 0.105)) for i, s in enumerate((1, 1, -1))]
EGGS = []      # (bone, centre, [(point, radius), ...])
for i, a in enumerate((-85, -35, 37, 87, 154, 203)):
    a = a * D + U(-0.06, 0.06)
    R = U(0.12, 0.16)
    c = P(U(1.08, 1.24), a, 0.0)
    balls = [(c + Z * R * 0.8, R)]
    for j in range(RNG.randint(3, 4)):
        r = R * U(0.4, 0.7)
        b_ = RNG.uniform(0, 2 * pi)
        balls.append((c + rad(b_) * (R * 0.85 + r * 0.3) + Z * r * U(0.8, 1.6), r))
    EGGS.append(('eggs%d' % i, c, balls))
PORES = []     # (bone, height, angle, half height, half width)
NP = 21
for i in range(NP):
    row = i % 3
    PORES.append(('pore%d' % i, (1.08, 1.36, 1.22)[row] + U(-0.035, 0.035), i * 2 * pi / NP + U(-0.07, 0.07),
                  U(0.06, 0.09) * (0.9, 0.8, 1.1)[row], U(0.033, 0.045)))
STRANDS = [(i * 2 * pi / 12 + U(-0.12, 0.12), U(-0.5, 0.5), U(0.62, 0.9)) for i in range(12)]   # mouth webs: (angle, drift, lowest height)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('trunk', (0, 0, 0), (0, 0, 0.3), 'root')
bone('neck', (0, 0, 0.90), (0, 0, 1.10), 'trunk')
bone('rim', (0, 0, 1.32), (0, 0, 1.52), 'neck')
for n, pts, rr, ph in ROOTS:
    if n not in BONES:
        bone(n, pts[0], pts[1], 'trunk')
for q in range(4):
    bone('rootlets%d' % q, (0, 0, 0.05), (0, 0, 0.25), 'trunk')
for n, ci, k, c, T_, U_, N_, w, h, tone in PLATES:
    bone(n, c - N_ * 0.28, c - N_ * 0.13, 'trunk')
for ci, (C, T_, U_, N_) in enumerate(CLUSTERS):
    bone('body%d' % ci, C - N_ * 0.36, C - N_ * 0.2, 'trunk')
for n, a, z, d, R in BIG_SACS:
    c, nr = wall(z, a, d), wall_normal(z, a)
    bone(n, c - nr * R * 0.9, c, 'trunk')
for n, c, balls in EGGS:
    bone(n, c - rad(atan2(c.y, c.x)) * 0.15 + Z * 0.03, c + Z * 0.03, 'trunk')
for n, z, a, hh, w in PORES:
    c, nr = wall(z, a), wall_normal(z, a)
    bone(n, c - nr * 0.04, c + nr * 0.04, 'neck')

# ------------------------------------------------------------------ parts
def build_funnel(b):
    """The double-walled funnel: skirt and neck outside, the rolled lip, the mouth inside down to a dark throat."""
    rows = [(ROUT(z), z, 'o') for z in (0.0, 0.06, 0.14, 0.24, 0.36, 0.48, 0.60, 0.72, 0.84, 0.95, 1.05, 1.14, 1.22, 1.30, 1.37, 1.43, 1.48, LIP_Z)]
    rows += [(0.715 + 0.06 * cos(pi * k / 6), LIP_Z + 0.06 * sin(pi * k / 6), 'l') for k in range(1, 6)]
    rows += [(RIN(z), z, 'i') for z in (LIP_Z, 1.48, 1.43, 1.36, 1.27, 1.17, 1.06, 0.94, 0.82, 0.70, 0.58, 0.48, 0.42)] + [(0.012, 0.40, 'i')]
    n = 64
    per = [0.0]
    for (r0, z0, _), (r1, z1, _) in zip(rows, rows[1:]):
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    W = 2 * pi * 0.9
    b.charts.append([W, per[-1], []])

    def col(z, th, kind):
        if kind == 'o':
            f = flute(th + 0.3 * (1.2 - z))
            c = mix(mix(BARK_D, BARK, ss(-0.6, 0.6, f)), BARK_L, 0.5 * ss(0.5, 1.0, f))
            c = mix(c, MOSS, 0.5 * ss(0.55, 0.85, noise(th, z)))
            return mix(BARK_DD, c, ss(-0.1, 0.85, z))
        if kind == 'l':
            return mix(LIP, LIP_L, 0.5 + 0.5 * sin(13 * th + PH[12]))
        c = mix(THROAT, mix(INNER_D, INNER, ss(1.05, 1.5, z)), ss(0.66, 1.25, z))
        return mix(c, WEB, 0.35 * ss(0.4, 1.0, sin(9 * th + PH[9] + 2 * z)) * ss(0.8, 1.3, z))
    vs = []
    for r, z, kind in rows:
        vs.append([b.vert(lumpy(r, z, 2 * pi * j / n, kind), col(z, 2 * pi * j / n, kind), fw, 0.0) for j in range(n)])
    for i in range(len(rows) - 1):
        m = MOUTH if rows[i][2] == 'i' else WOOD
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, m, uv)

def build_mouth(b):
    """Slime webs lining the mouth: strands running down the inner wall and threads spanning between them."""
    col = lambda t, th, co: mix(mix(SLIME_D, WEB, ss(0.7, 1.35, co.z)), INNER_D, 0.5 * ss(0.3, -0.6, sin(th)))
    path = lambda a, dr, z1, t: wall(1.51 + (z1 - 1.51) * t, a + dr * t * t, 0.012, inside=True)
    for i, (a, dr, z1) in enumerate(STRANDS):
        b.tube([path(a, dr, z1, t / 7) for t in range(8)], [(0.034 - 0.018 * t / 7, 0.016) for t in range(8)], fw, col, n=5, up=rad(a), mat=WET, capk=1.0)
        a2, dr2, z2 = STRANDS[(i + 1) % len(STRANDS)]
        for t0, t1 in ((U(0.15, 0.3), U(0.25, 0.45)), (U(0.5, 0.65), U(0.4, 0.6))):   # threads to the next strand
            p0, p1 = path(a, dr, z1, t0), path(a2, dr2, z2, t1)
            b.tube([p0, p0.lerp(p1, 0.5) - Z * 0.02, p1], [0.016, 0.009, 0.015], fw, col, n=4, k=4, mat=WET, capk=0.5)
    for a in (0.6, 2.3, 3.5, 5.2):   # drips over the lip
        a += U(-0.2, 0.2)
        ln = U(0.09, 0.16)
        b.tube([wall(LIP_Z, a, 0.02), wall(LIP_Z - ln * 0.6, a, 0.016), wall(LIP_Z - ln, a, 0.014)], [0.034, 0.02, 0.024], fw,
               lambda t, th, co: mix(SLIME_D, SLIME, ss(-0.5, 0.8, sin(th))), n=6, k=6, mat=WET, capk=0.8)

def root(b, bone_, pts, rr, ph, n=9):
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.45 * ss(0.3, 1.0, sin(3 * th + 9 * t + ph)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.45 * ss(0.62, 0.9, noise(th + ph, 3 * t + ph)))
        return mix(BARK_DD, c, ss(-0.02, 0.12, co.z))
    b.tube(pts, rr, bone_, col, n=n, capk=2.2)

def build_roots(b):
    for n, pts, rr, ph in ROOTS:
        root(b, n, pts, rr, ph)
    for n, pts, rr, ph in ROOTLETS:
        root(b, n, pts, rr, ph, n=6)
    for i in range(7):   # moss knobs on the skirt
        z, a, r = U(0.25, 0.7), U(0, 2 * pi), U(0.03, 0.055)
        c = wall(z, a, 0.07)
        b.blob(c, Z * r, r, r, 'trunk', lambda t, th, co: mix(MOSS, MOSS_L, t), n=7, k=5)

OUTLINE = [(0.0, 0.5), (0.15, 0.95), (0.55, 1.0), (0.8, 0.8), (1.0, 0.35)]

def plate(b, name, c, T_, U_, N_, w, h, tone):
    """A shield-shaped chitin plate: pointed at both ends, bent round the cluster, with a ridge down the middle and
    its lower end standing off the plate below."""
    m = 8
    pts, rr = [], []
    for i in range(m):
        s = i / (m - 1)
        pts.append(c + U_ * (h * (1 - 2 * s)) + N_ * (0.05 * s - 0.06 * (1 - 2 * s) ** 2))
        rr.append((w * lin(OUTLINE, s), 0.03))
    base = mix(CH_G, CH_T, tone)

    def col(t, th, co):
        if sin(th) < -0.2:
            return CH_DD
        e = max(ss(0.5, 0.95, abs(cos(th))), ss(0.72, 1.0, t))
        c_ = mix(base, CH_V, 0.85 * e)
        return mix(c_, CH_L, 0.4 * exp(-((th - pi / 2) / 0.22) ** 2) * ss(0.05, 0.3, t))
    b.tube(pts, rr, name, col, n=12, up=N_, mat=CHITIN, e=4.0, bend=-0.20, capk=2.4,
           mod=lambda t, th: 1 + 0.5 * exp(-((th - pi / 2) / 0.16) ** 2))

def build_plates(b):
    for ci, (C, T_, U_, N_) in enumerate(CLUSTERS):   # the dark body the plates lie on
        b.blob(C - N_ * 0.10, U_ * 0.56, 0.42, 0.20, 'body%d' % ci, lambda t, th, co: mix(CH_DD, BARK_DD, 0.5), up=N_, n=10, k=7, mat=CHITIN)
    for n, ci, k, c, T_, U_, N_, w, h, tone in PLATES:
        plate(b, n, c, T_, U_, N_, w, h, tone)
        if k >= 3:   # horn claws under the lowest plates
            A = CLUSTER_A[ci]
            for s in (-1, 0, 1):
                base = c - U_ * (h * 0.8) + T_ * (s * w * 0.55) - N_ * 0.05
                d = (rad(A + s * 0.3) * 0.8 - Z * 0.45).normalized()
                tip = base + d * U(0.16, 0.22)
                tip.z = max(tip.z, 0.03)
                r = U(0.03, 0.04)
                b.tube([base, base.lerp(tip, 0.5) + Z * 0.035, tip], [r, r * 0.66, r * 0.1], n, lambda t, th, co: mix(HORN_D, HORN, t), n=5, k=5, capk=1.5)

def sac(b, name, c, nr, R, socket_bone='trunk'):
    """A glowing green sac in an eye-shaped woody socket: dark at the rim, bright in the middle, with a pale
    highlight and a dark shape floating inside."""
    ax = Z.cross(nr).normalized()
    up = nr.cross(ax)
    b.blob(c - nr * R * 0.45, up * R * 1.6, R * 1.28, R * 0.6, socket_bone,
           lambda t, th, co: mix(BARK_D, BARK, ss(0.0, 1.0, sin(th)) * (0.6 + 0.4 * sin(5 * th))), up=nr, n=10, k=6)
    hi, blot = (nr + up * 0.55 - ax * 0.4).normalized(), (nr * 0.9 - up * 0.3 + ax * 0.35).normalized()

    def col(t, th, co):
        d = (co - c).normalized()
        core = sin(pi * t) * max(0.0, sin(th))
        c_ = mix(SAC_D, SAC, ss(0.35, 0.95, core))
        c_ = mix(c_, SAC_D, 0.75 * ss(0.93, 0.98, d.dot(blot)))
        return mix(c_, SAC_L, ss(0.90, 0.98, d.dot(hi)))
    b.blob(c, up * R, R, R * 0.85, name, col, up=nr, n=12, k=9, mat=SACM)

def build_sacs(b):
    for n, a, z, d, R in BIG_SACS:
        c, nr = wall(z, a, d), wall_normal(z, a)
        sac(b, n, c, nr, R)
        if R > 0.12:   # slime running down from the big sacs
            for s in (-1, 1):
                p0 = c - Z * R * 0.8 + tng(a) * s * R * 0.5
                ln = U(0.12, 0.2)
                b.tube([p0, wall(z - R - ln * 0.5, a + s * 0.12, 0.12), wall(z - R - ln, a + s * 0.16, 0.11)], [(0.04, 0.02), (0.025, 0.015), (0.03, 0.02)], n,
                       lambda t, th, co: mix(SLIME_D, SLIME, ss(-0.5, 0.8, sin(th))), n=6, k=6, mat=WET, capk=0.8)
    for n, c, balls in EGGS:
        for p, r in balls:
            ph = U(0, 6)
            def col(t, th, co, ph=ph):
                cell = abs(sin(3 * th + ph)) * abs(sin(3 * pi * t + ph))
                return mix(EGG_D, mix(EGG, EGG_L, ss(0.3, 1.0, t)), ss(0.04, 0.3, cell) * (0.55 + 0.45 * ss(0.0, 0.5, t)))
            b.blob(p, Z * r, r, r, n, col, n=8, k=6, mat=WET)
        a = atan2(c.y, c.x)
        b.blob(c + Z * 0.016, rad(a + U(-0.5, 0.5)) * 0.26, 0.19, 0.014, n,     # a slime puddle under them
               lambda t, th, co: mix(SLIME_D, SLIME, 0.5 + 0.5 * sin(4 * th)), up=Z, n=10, k=6, mat=WET)

def build_pores(b):
    for n, z, a, hh, w in PORES:
        c, nr = wall(z, a), wall_normal(z, a)
        ax = Z.cross(nr).normalized()
        up = nr.cross(ax)
        b.blob(c - nr * 0.012, up * hh * 1.6, w * 1.75, 0.026, fw, lambda t, th, co: mix(BARK_DD, BARK_D, ss(0.2, 1.0, sin(th))), up=nr, n=8, k=5)
        def col(t, th, co):
            core = sin(pi * t) * max(0.0, sin(th))
            return mix(mix(AMB_D, AMB, ss(0.1, 0.6, core)), AMB_L, ss(0.65, 1.0, core))
        b.blob(c + nr * 0.006, up * hh, w, 0.026, n, col, up=nr, n=8, k=5, mat=POREM)

def build(b):
    vert = b.vert
    def inside(co, color, bone_, t):   # nothing below the ground or outside the footprint
        co = V(co)
        co.x, co.y, co.z = max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.004, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_funnel(b)
    build_mouth(b)
    build_roots(b)
    build_plates(b)
    build_sacs(b)
    build_pores(b)

# ------------------------------------------------------------------ clips
ROOTN = ['root%d' % i for i in range(NR)]
LETN = ['rootlets%d' % q for q in range(4)]
PLATEN = [p[0] for p in PLATES]
SACN = [s[0] for s in BIG_SACS]
EGGN = [e[0] for e in EGGS]
BODYN = ['body%d' % i for i in range(3)]
POREN = [p[0] for p in PORES]
MOVED = PLATEN
SCALED = ['trunk', 'neck', 'rim'] + ROOTN + LETN + PLATEN + SACN + EGGN + POREN + BODYN
OFF = (0.02, 0.02, 0.02)
ORDER = list(range(NR)); RNG.shuffle(ORDER)
PORDER = list(range(NP)); RNG.shuffle(PORDER)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 60

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['neck'] = (1 + 0.035 * br, 1 + 0.015 * br, 1 + 0.035 * br)                 # a slow breath: the neck swells ...
    lp = sin(w - 0.9)
    sc['rim'] = (1 + 0.05 * lp, 1 - 0.04 * lp, 1 + 0.05 * lp)                     # ... and the lip opens after it
    for i, n in enumerate(ROOTN):
        fk[n] = (Rz(0.012 * sin(w + 1.7 * i)),)
    for n, ci, k, c, T_, U_, N_, w_, h, tone in PLATES:
        fk[n] = (I4, N_ * (0.010 * sin(w - 0.5 - 0.35 * k + ci)))
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin(w + 2.1 * i))
    for i, n in enumerate(EGGN):
        sc[n] = uni(1 + 0.035 * sin(w + 1.3 * i + 0.7))
    for i, n in enumerate(POREN):                                                # a glow travels round the neck
        sc[n] = uni(1 + 0.28 * max(0.0, sin(w - 2 * pi * i / NP * 2)) ** 2)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd, ht = curve([(0, 0.62, 's'), (18, 1.0, 's')], f), curve([(0, 0.12, 's'), (20, 1.04, 'o'), (24, 1.0, 's')], f)
    sc['trunk'] = (wd, ht, wd)                                                   # a low bud rises ...
    op = curve([(12, 0.45, 's'), (30, 1.08, 'o'), (35, 1.0, 's')], f)
    sc['rim'] = (op, 0.7 + 0.3 * min(op, 1.0), op)                               # ... and its mouth opens
    sc['neck'] = (lambda k: (k, 1.0, k))(curve([(8, 0.85, 's'), (26, 1.0, 's')], f))
    for i, n in enumerate(ROOTN):                                                # the roots creep out
        sc[n] = uni(curve([(3 + 1.6 * ORDER[i], 0.03, 's'), (19 + 1.6 * ORDER[i], 1.0, 'o')], f))
    for q, n in enumerate(LETN):
        sc[n] = uni(curve([(22 + 3 * q, 0.03, 's'), (36 + 3 * q, 1.0, 'o')], f))
    for n, ci, k, c, T_, U_, N_, w_, h, tone in PLATES:                          # the plates slide into place, lowest first
        t0 = 32 + 1.5 * ci + 3.0 * (4 - k)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9))
        fk[n] = (I4, U_ * curve([(t0, 0.28, 's'), (t0 + 9, 0.0, 'o')], f) - N_ * curve([(t0, 0.10, 's'), (t0 + 7, 0.0, 'o')], f))
    for i, n in enumerate(BODYN):                                                # the plates' dark bodies swell first
        sc[n] = uni(curve([(22 + 1.5 * i, 0.02, 's'), (34 + 1.5 * i, 1.0, 'o')], f))
    for i, n in enumerate(EGGN):
        sc[n] = uni(grow(f, 36 + 2.5 * i, 9))
    for i, n in enumerate(SACN):                                                 # the sacs swell
        sc[n] = uni(grow(f, 44 + 2.5 * i, 9))
    for i, n in enumerate(POREN):                                                # the pores light one after another
        t0 = 50 + 0.6 * PORDER[i]
        sc[n] = uni(curve([(t0, 0.03, 's'), (t0 + 3, 1.3, 'o'), (t0 + 6, 1.0, 's')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The round green sacs and the small amber pores on the neck glow exactly as rendered: keep their shapes and positions and paint '
        'nothing over them. Keep every root, plate and sac exactly where the render shows it and add no parts.')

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
    slug='spore_vent_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spore_vent_dome_idle.png',
    describe='an organic alien gas extractor grown by an insect-and-forest swarm: a squat woody funnel of dark brown bark with a wide open mouth and a wavy rolled lip, the inside of the mouth lined with olive green slime webs over a dark throat, a fluted neck dotted with small glowing amber pores, a heavy skirt of twisting brown roots spreading over the ground, clusters of overlapping dark green and violet chitin plates on the flanks with pale horn claws under them, round glowing green sacs in woody sockets, lumpy olive green egg sacs and green slime between the roots',
    paint_style='matte dark brown bark with deep grooves and wood grain, moss patches, dark teal-green chitin plates with violet edges and a soft sheen, wet glossy olive green slime webs, strands and drips, glowing green sacs, glowing amber pores. Dark, saturated, strong contrast: deep shadow between the roots and inside the mouth. Nothing metallic, nothing mechanical.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
