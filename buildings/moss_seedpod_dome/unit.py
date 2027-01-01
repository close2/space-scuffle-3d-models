"""Moss Seedpod Dome (sylvan_swarm creep seed, footprint 1 x 1 cell = 1 x 1 m, about 0.85 m tall): a lumpy, lobed
green seed bulb standing on a spray of twisting roots that reach the edge of the footprint and curl at their tips.
Dark violet-teal chitin shields lie on its upper half, amber resin runs out under them, a crown of pointed bud
scales surrounds a glowing green top, one big glowing green sac sits in a woody socket on the front flank (turned
toward the game camera), smaller sacs between the shields, moss cushions on the shoulders, two leaf tufts on the
flanks and brown vines climbing the bulb. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/moss_seedpod_dome stills clip=Idle clip=Construct

Everything is irregular on purpose; the random numbers come from one seeded generator, so the build is repeatable.
Idle: the bulb breathes, the sacs pulse, the shields lift a little, the crown and the leaves stir.
Construct: a small seed lies on the ground, the roots creep out, the bulb swells, the vines climb, the shields
grow from under the crown, the crown opens, the sacs swell, moss and leaves come last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from clipkit import *
import buildingkit
from math import exp

RNG = random.Random(20261231)
U = RNG.uniform
D = pi / 180
HALF = 0.5                      # half the footprint

# ------------------------------------------------------------------ colours and materials
POD = L(0.16, 0.30, 0.11); POD_L = L(0.30, 0.42, 0.14); POD_D = L(0.07, 0.15, 0.08); POD_DD = L(0.04, 0.07, 0.06)
BARK = L(0.27, 0.19, 0.10); BARK_L = L(0.38, 0.28, 0.15); BARK_D = L(0.14, 0.09, 0.05); BARK_DD = L(0.07, 0.05, 0.03)
MOSS = L(0.22, 0.34, 0.08); MOSS_L = L(0.40, 0.52, 0.14); MOSS_D = L(0.10, 0.18, 0.05)
LEAF = L(0.10, 0.30, 0.14); LEAF_L = L(0.20, 0.44, 0.20)
CH_V = L(0.15, 0.11, 0.20); CH_T = L(0.10, 0.16, 0.19); CH_L = L(0.30, 0.34, 0.40); CH_DD = L(0.05, 0.04, 0.07)
SEP = L(0.20, 0.28, 0.13); SEP_T = L(0.36, 0.22, 0.13); SEP_D = L(0.08, 0.12, 0.07)
SAC_D = L(0.03, 0.20, 0.04); SAC = L(0.14, 0.62, 0.10); SAC_L = L(0.70, 1.0, 0.42)
AMB_D = L(0.30, 0.11, 0.02); AMB = L(0.62, 0.30, 0.04); AMB_L = L(0.90, 0.60, 0.18)
SLIME = L(0.36, 0.62, 0.10); SLIME_D = L(0.18, 0.36, 0.06)
WOOD, CHITIN, WET, SACM, AMBM = range(5)
MATS = [
    dict(name='Wood', rough=0.88, coat=0.0),
    dict(name='Chitin', rough=0.8, coat=0.0),
    dict(name='Wet', rough=0.2, coat=1.0),
    dict(name='Sac', emit=0.32, rough=0.15, coat=1.0, paint=False),     # tones from vertex colours
    dict(name='Amber', emit=0.12, rough=0.2, coat=1.0, paint=False),
] + EARTH_MATS
EARTH = (5, 6, 7)

def rad(a): return V((cos(a), sin(a), 0))
def uni(s): return (s, s, s)

def lin(keys, x):
    """Piecewise linear y(x) through [(x, y), ...]."""
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * max(0.0, x - x0) / (x1 - x0)
    return keys[-1][1]

# ------------------------------------------------------------------ the bulb's shape (metres)
C = V((0, 0, 0.375))            # the bulb's centre
R0 = 0.385                      # its mean radius
SQ = 0.99                       # taller than wide
NL = 9                          # lobes round the bulb
PH = [U(0, 2 * pi) for _ in range(12)]

def lobe(th, u):
    """0 in a groove, 1 on a lobe's back; the grooves wander a little with height."""
    return abs(sin(0.5 * NL * (th + 0.22 * sin(2.3 * u + PH[0])) + PH[1])) ** 0.55

def lump(th, u):
    return 0.5 * sin(3 * th + 2.2 * u + PH[2]) + 0.3 * sin(5 * th - 3.1 * u + PH[3]) + 0.2 * sin(2 * th + 4 * u + PH[4])

def bulb_r(u, th):
    lw = ss(1.35, 0.5, abs(u))                       # the lobes fade toward the poles
    return R0 * (1 + 0.11 * (lobe(th, u) - 0.6) * lw + 0.045 * lump(th, u) + 0.05 * ss(0.2, -0.9, u))

def nrm(u, th):
    return V((cos(u) * cos(th), cos(u) * sin(th), sin(u)))

def surf(u, th, d=0.0):
    """A point d metres off the bulb's surface at latitude u (radians, 0 = equator) and angle th."""
    n = nrm(u, th)
    r = bulb_r(u, th) + d
    return C + V((n.x * r, n.y * r, n.z * r * SQ))

def bw(t, co):
    """Weights of the bulb by height: the upper part breathes more."""
    w = ss(0.45, 0.80, co.z)
    return [('bulb', 1 - w), ('crown', w)]

# ------------------------------------------------------------------ layout (all fixed by the seed)
SAC_A = -48 * D                 # the big sac: on the front flank, turned toward the game camera (at -60 degrees)
def edge_r(th):
    return HALF / max(abs(cos(th)), abs(sin(th)))

def root_path(th0, r0, r1, thick, twist, wob, curl, m=12, z0=0.10):
    """Centre line and radii of a root from the bulb's foot (radius r0, height z0) out to radius r1: it holds its
    thickness until late, then tapers and curls sideways at the tip."""
    ph, fq = U(0, 2 * pi), U(1.3, 2.3)
    r1 = max(r1, r0 + 0.06)                                       # a fork near the edge still grows outward a little
    raw, fit = [], 1.0
    for i in range(m):
        t = i / (m - 1)
        th = th0 + twist * t + wob * sin(fq * pi * t + ph) * t + curl * ss(0.72, 1.0, t) ** 1.5
        a = thick * (0.7 + 0.3 * ss(0, 0.2, t)) * (1 - t ** 2.4) ** 0.8 * (1 + 0.14 * sin(9 * t + ph)) + 0.004
        g = (t ** 0.85) * (1 - 0.16 * ss(0.78, 1.0, t))            # the tip turns back a little as it curls
        raw.append((t, th, a, g))
        if g > 0:   # shorten the whole root, so that it ends in its curl inside the footprint and is never cut off
            fit = min(fit, (edge_r(th) - a * 1.3 - 0.006 - r0) / ((r1 - r0) * g))
    fit = max(fit, 0.0)
    pts, rr, pol = [], [], []
    for t, th, a, g in raw:
        r = r0 + (r1 - r0) * g * fit
        z = a * 0.9 + 0.004 + z0 * (1 - ss(0.0, 0.45, t)) + 0.018 * sin(pi * t) * sin(fq * 4 * t + ph) ** 2
        p = P(r, th, z)
        pts.append(p); rr.append((a * 1.1, a * 0.9)); pol.append((r, th, a))
    return pts, rr, pol

ROOTS = []     # (bone, points, radii, tone phase, ring size)
NR = 8
for i in range(NR):
    th0 = i * 2 * pi / NR + 0.2 + U(-0.14, 0.14)
    twist, curl = U(-0.22, 0.22), RNG.choice((-1, 1)) * U(0.28, 0.45)
    r1 = min(edge_r(th0 + twist), 0.68)
    pts, rr, pol = root_path(th0, U(0.20, 0.26), r1, U(0.030, 0.040), twist, U(0.08, 0.18), curl)
    ROOTS.append(('root%d' % i, pts, rr, U(0, 6), 7))
    for _ in range(1 if i % 3 == 2 else 2):   # forks
        k = RNG.randint(3, 6)
        r, th, a = pol[k]
        tw = RNG.choice((-1, 1)) * U(0.3, 0.55)
        p2, r2, _ = root_path(th, r, min(edge_r(th + tw), 0.66) * U(0.8, 0.97), a * 0.78, tw, U(0.05, 0.12),
                              tw / abs(tw) * U(0.25, 0.5), m=8, z0=0.0)
        ROOTS.append(('root%d' % i, p2, r2, U(0, 6), 5))

PLATE_A = [SAC_A + (k * 72 - 40) * D + U(-0.07, 0.07) for k in range(5)]   # two of them flank the big sac from above
PLATES = []    # (bone, angle, top latitude, bottom latitude, half width, tone)
for k, a in enumerate(PLATE_A):
    PLATES.append(('plate%d' % k, a, U(0.98, 1.06), U(0.10, 0.20), U(0.165, 0.185), U(0, 1)))
for k, a in enumerate((SAC_A + 52 * D, SAC_A + 170 * D, SAC_A - 95 * D)):   # small low shields
    PLATES.append(('plate%d' % (5 + k), a + U(-0.1, 0.1), U(-0.12, -0.05), U(-0.78, -0.66), U(0.075, 0.095), U(0, 1)))
NP = len(PLATES)

SACS = [('sac0', SAC_A, -0.04, 0.125)]   # (bone, angle, latitude, radius)
for k, j in enumerate((1, 3, 4)):         # small ones in the gaps between the shields
    a = (PLATE_A[j] + PLATE_A[(j + 1) % 5] + (2 * pi if j == 4 else 0)) / 2
    SACS.append(('sac%d' % (k + 1), a + U(-0.05, 0.05), U(0.42, 0.55), U(0.042, 0.052)))

NS = 6
SEPALS = [('sepal%d' % i, i * 2 * pi / NS + 0.3 + U(-0.12, 0.12), U(0.115, 0.135), U(0.13, 0.17), U(0.80, 0.85)) for i in range(NS)]
#          (bone, angle, half width, tip radius, tip height)

MOSSES = []    # (bone, angle, latitude, size)
for j in range(5):
    a = (PLATE_A[j] + PLATE_A[(j + 1) % 5] + (2 * pi if j == 4 else 0)) / 2
    MOSSES.append(('moss%d' % (j % 3), a + U(-0.12, 0.12), U(0.72, 0.9), U(0.085, 0.105)))
    MOSSES.append(('moss%d' % (j % 3), PLATE_A[j] + U(-0.25, 0.25), U(0.5, 0.8), U(0.060, 0.075)))
for a, u in ((SAC_A + 30 * D, -0.62), (SAC_A - 70 * D, -0.5), (SAC_A + 150 * D, -0.45)):
    MOSSES.append(('moss%d' % (len(MOSSES) % 3), a, u, U(0.040, 0.05)))

TUFTS = [('tuft0', SAC_A + 78 * D, 0.02), ('tuft1', SAC_A - 112 * D, 0.10), ('tuft2', SAC_A + 185 * D, 0.05)]   # leaf tufts on the flanks

VINES = []     # (bone, [(latitude, angle), ...], thickness)
for k, a in enumerate((SAC_A - 22 * D, SAC_A + 21 * D, SAC_A + 100 * D, SAC_A + 150 * D, SAC_A + 215 * D, SAC_A - 75 * D)):
    top = U(0.55, 0.8) if k > 1 else 0.42
    dr = U(-0.3, 0.3) if k > 1 else (0.10 if k == 0 else -0.10)
    ph = U(0, 6)
    path = [(-1.0 + (top + 1.0) * t, a + dr * t * t + (0.06 if k > 1 else 0.02) * sin(5 * t + ph) + (0.0 if k > 1 else (-1, 1)[k] * 0.07 * sin(pi * t)))
            for t in [i / 8 for i in range(9)]]
    VINES.append(('vine%d' % k, path, U(0.016, 0.022)))

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('bulb', (0, 0, 0.02), (0, 0, 0.22), 'root')
bone('crown', (0, 0, 0.45), (0, 0, 0.65), 'bulb')
bone('top', (0, 0, 0.66), (0, 0, 0.76), 'crown')
for n, pts, rr, ph, ring in ROOTS:
    if n not in BONES:
        bone(n, V((pts[0].x * 0.5, pts[0].y * 0.5, 0.03)), pts[1], 'root')
for n, a, u1, u0, w, tone in PLATES:
    um = (u0 + u1) / 2
    bone(n, surf(um, a, -0.14), surf(um, a, -0.04), 'crown' if u1 > 0.5 else 'bulb')
for n, a, u, R in SACS:
    bone(n, surf(u, a, -R * 1.2), surf(u, a, 0), 'crown' if u > 0.3 else 'bulb')
for n, a, w, tr, tz in SEPALS:
    bone(n, surf(1.0, a, -0.06), surf(1.0, a, 0.04), 'crown')
for q in range(3):
    bone('moss%d' % q, (0, 0, 0.42), (0, 0, 0.56), 'crown')
for n, a, u in TUFTS:
    bone(n, surf(u, a, -0.08), surf(u, a, 0.02), 'bulb')
for n, path, th in VINES:
    bone(n, (0, 0, 0.04), (0, 0, 0.2), 'bulb')
bone('tendril', surf(1.0, SAC_A + 60 * D, -0.05), surf(1.0, SAC_A + 60 * D, 0.05), 'crown')

# ------------------------------------------------------------------ parts
def build_bulb(b):
    """The lobed seed body: green lobes, dark grooves, a dark teal underside."""
    us = [-1.36, -1.22, -1.05, -0.86, -0.66, -0.46, -0.26, -0.06, 0.14, 0.34, 0.54, 0.74, 0.93, 1.10, 1.26, 1.40]
    n = 32
    per = [0.0]
    for u0, u1 in zip(us, us[1:]):
        per.append(per[-1] + (u1 - u0) * R0)
    W = 2 * pi * R0 * 0.8
    b.charts.append([W, per[-1], []])

    def col(u, th):
        f = lobe(th, u)
        c = mix(POD_D, POD, ss(0.25, 0.75, f))
        c = mix(c, POD_L, 0.6 * ss(0.8, 1.0, f) * ss(-0.6, 0.6, u))
        c = mix(c, BARK_D, 0.7 * ss(0.3, 0.05, f))                    # woody veins in the grooves
        c = mix(c, MOSS, 0.5 * ss(0.5, 0.9, 0.5 + 0.5 * lump(th + 1, u)) * ss(0.2, 0.9, u))
        return mix(POD_DD, c, ss(-1.25, -0.55, u))
    vs = [[b.vert(surf(u, 2 * pi * j / n), col(u, 2 * pi * j / n), bw, 0.0) for j in range(n)] for u in us]
    for i in range(len(us) - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, WOOD, uv)
    for i, u in ((len(us) - 1, pi / 2), (0, -pi / 2)):   # close the poles
        pv = b.vert(surf(u, 0.0), col(u, 0.0), bw, 0.0)
        for j in range(n):
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 0.5) / n * W, per[i]))
            b.face((vs[i][j], vs[i][(j + 1) % n], pv), uv, WOOD, uv)
    # the glowing top inside the crown, flattened and embedded, on its own bone
    def col_top(t, th, co):
        d = hypot(co.x, co.y) / 0.13
        return mix(mix(SAC_L, SAC, ss(0.0, 0.55, d)), SAC_D, ss(0.45, 1.0, d))
    b.blob(C + Z * (R0 * SQ - 0.012), V((0.135, 0, 0)), 0.125, 0.045, 'top', col_top, up=Z, n=12, k=7, mat=SACM)

def root(b, bone_, pts, rr, ph, n):
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.5 * ss(0.3, 1.0, sin(3 * th + 9 * t + ph)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.5 * ss(0.6, 0.9, 0.5 + 0.5 * sin(11 * t + ph)) * ss(0.2, 0.8, sin(th)))
        return mix(BARK_DD, c, ss(0.0, 0.03, co.z))
    b.tube(pts, rr, bone_, col, n=n, capk=2.5)

def build_roots(b):
    for n, pts, rr, ph, ring in ROOTS:
        root(b, n, pts, rr, ph, ring)

def build_vines(b):
    """Brown vines climbing the bulb from the roots; two of them frame the big sac."""
    for n, path, th in VINES:
        pts = [surf(u, a, th * 0.45) for u, a in path]
        rr = [(th * (1.25 - 0.7 * i / 8), th * 0.8 * (1.1 - 0.6 * i / 8)) for i in range(9)]
        ph = U(0, 6)
        def col(t, t2, co, ph=ph):
            return mix(mix(BARK_D, BARK, ss(-0.3, 0.8, sin(t2))), BARK_L, 0.4 * ss(0.4, 1.0, sin(14 * t + ph)))
        b.tube(pts, rr, n, col, n=5, up=nrm(*path[4]), capk=1.5)

OUTLINE = [(0.0, 0.30), (0.12, 0.80), (0.38, 1.0), (0.68, 0.78), (0.9, 0.36), (1.0, 0.06)]

def plate(b, name, a, u1, u0, w, tone):
    """A thin, jagged chitin shield lying on the bulb, broad above and pointed below, with a ridge down the middle
    and its lower tip standing off the surface."""
    m = 8
    jag = [U(0.88, 1.12) for _ in range(m)]
    tw = U(-0.12, 0.12)
    pts, rr = [], []
    for i in range(m):
        s = i / (m - 1)
        pts.append(surf(u1 + (u0 - u1) * s, a + tw * (s - 0.5), 0.016 + 0.022 * s))
        rr.append((w * lin(OUTLINE, s) * jag[i], 0.011))
    base = mix(CH_V, CH_T, tone)

    def col(t, th, co):
        if sin(th) < -0.2:
            return CH_DD
        e = max(ss(0.55, 0.97, abs(cos(th))), ss(0.75, 1.0, t))
        c_ = mix(base, CH_DD, 0.7 * e)
        return mix(c_, CH_L, 0.45 * exp(-((th - pi / 2) / 0.3) ** 2) * ss(0.05, 0.3, t) * ss(1.0, 0.6, t))
    b.tube(pts, rr, name, col, n=10, up=nrm((u0 + u1) / 2, a), mat=CHITIN, e=3.0, bend=-0.30, capk=2.0,
           mod=lambda t, th: 1 + 0.7 * exp(-((th - pi / 2) / 0.2) ** 2))
    # amber resin running out from under the tip
    def acol(t, th, co):
        return mix(mix(AMB_D, AMB, ss(-0.2, 0.7, sin(th))), AMB_L, 0.6 * ss(0.75, 1.0, sin(th)) * sin(pi * t))
    ln = U(0.16, 0.24) if w > 0.12 else 0.10
    da = U(-0.12, 0.12)
    k = 1.0 if w > 0.12 else 0.5
    b.tube([surf(u0 + 0.12, a + da * 0.3, 0.006), surf(u0 - ln * 0.5, a + da, 0.012), surf(u0 - ln, a + da * 1.4, 0.010)],
           [(0.070 * k, 0.016), (0.036 * k, 0.014), (0.046 * k, 0.018)], name, acol, n=6, k=6, up=nrm(u0, a), mat=AMBM, capk=0.8)

def build_plates(b):
    for n, a, u1, u0, w, tone in PLATES:
        plate(b, n, a, u1, u0, w, tone)

def sac(b, name, a, u, R):
    """A glowing green sac sunk into an eye-shaped woody socket: dark at the rim, bright in the middle."""
    c, n_ = surf(u, a, -R * 0.28), nrm(u, a)
    ax = Z.cross(n_).normalized()
    up = n_.cross(ax)
    b.blob(c - n_ * R * 0.10, up * R * 1.42, R * 1.22, R * 0.50, name,
           lambda t, th, co: mix(BARK_DD, mix(BARK_D, BARK, 0.5 + 0.5 * sin(5 * th)), ss(0.0, 0.9, sin(th))), up=n_, n=10, k=6)
    hi = (n_ + up * 0.55 - ax * 0.4).normalized()

    def col(t, th, co):
        d = (co - c).normalized()
        core = sin(pi * t) * max(0.0, sin(th))
        c_ = mix(SAC_D, SAC, ss(0.30, 0.85, core))
        c_ = mix(c_, SAC_L, 0.55 * ss(0.80, 1.0, core))
        return mix(c_, SAC_L, ss(0.92, 0.985, d.dot(hi)))
    b.blob(c + n_ * R * 0.12, up * R * 1.08, R * 0.92, R * 0.52, name, col, up=n_, n=12, k=8, mat=SACM)

def build_sacs(b):
    for n, a, u, R in SACS:
        sac(b, n, a, u, R)
    n, a, u, R = SACS[0]   # slime under the big sac
    for s in (-1, 1):
        ln = U(0.25, 0.4)
        b.tube([surf(u - 0.30, a + s * 0.16, 0.004), surf(u - 0.30 - ln * 0.5, a + s * 0.20, 0.012), surf(u - 0.30 - ln, a + s * 0.22, 0.010)],
               [(0.022, 0.012), (0.013, 0.010), (0.018, 0.013)], n, lambda t, th, co: mix(SLIME_D, SLIME, ss(-0.5, 0.8, sin(th))),
               n=5, k=6, up=nrm(u - 0.5, a), mat=WET, capk=0.8)

def build_crown(b):
    """Pointed bud scales round the glowing top: green at the foot, red-brown toward the tip."""
    for n, a, w, tr, tz in SEPALS:
        m = 7
        base = surf(0.80, a, 0.0)
        tip = P(tr, a + U(-0.15, 0.15), tz)
        mid = surf(1.12, a, 0.035)
        path = cr([base, mid, tip], m)
        rr = [(w * lin([(0, 0.55), (0.3, 1.0), (0.6, 0.8), (1.0, 0.10)], i / (m - 1)), 0.013) for i in range(m)]
        ph = U(0, 6)
        def col(t, th, co, ph=ph):
            if sin(th) < -0.25:
                return SEP_D
            c = mix(SEP, SEP_T, ss(0.35, 0.95, t))
            c = mix(c, SEP_D, 0.6 * ss(0.6, 0.98, abs(cos(th))))
            return mix(c, POD_L, 0.35 * exp(-((th - pi / 2) / 0.25) ** 2))
        b.tube(path, rr, n, col, n=8, up=nrm(1.0, a), e=2.4, bend=-0.35, capk=2.2,
               mod=lambda t, th: 1 + 0.6 * exp(-((th - pi / 2) / 0.22) ** 2))
    # a curly tendril beside the crown
    a = SAC_A + 60 * D
    p0 = surf(1.0, a, 0.0)
    pts = [p0, p0 + V((0.02, 0.01, 0.07)), p0 + V((0.035, 0.03, 0.13))]
    for i in range(7):
        w_ = i * 1.0
        pts.append(p0 + V((0.035, 0.03, 0.15)) + rad(a) * (0.028 * (1 - i / 9) * sin(w_)) + Z * (0.028 * (1 - i / 9) * (1 - cos(w_))))
    b.tube(pts, [0.012 * (1 - 0.75 * i / 9) for i in range(10)], 'tendril', mix(MOSS, LEAF, 0.5), n=5, capk=1.5)

def build_moss(b):
    """Lumpy moss cushions on the shoulders and leaf tufts on the flanks."""
    for n, a, u, s in MOSSES:
        for j in range(2):
            aa, uu, r = a + U(-0.16, 0.16), u + U(-0.13, 0.13), s * U(0.7, 1.0)
            c = surf(uu, aa, r * 0.25)
            n_ = nrm(uu, aa)
            ph = U(0, 6)
            def col(t, th, co, ph=ph, c=c, r=r, n_=n_):
                h = (co - c).dot(n_) / r
                return mix(MOSS_D, mix(MOSS, MOSS_L, ss(0.3, 1.0, 0.5 + 0.5 * sin(5 * th + 7 * t + ph))), ss(-0.3, 0.7, h))
            b.blob(c, n_.orthogonal().normalized() * r * U(1.0, 1.4), r, r * 0.6, n, col, up=n_, n=7, k=5,
                   )
    for n, a, u in TUFTS:
        base = surf(u, a, -0.01)
        n_ = nrm(u, a)
        ax = Z.cross(n_).normalized()
        for j in range(5):
            f = (j - 2) / 2
            d = (n_ * 0.75 + ax * f * 0.85 + Z * (0.45 - 0.35 * abs(f)) + V((0, 0, U(-0.1, 0.1)))).normalized()
            ln = U(0.17, 0.21) * (1 - 0.2 * abs(f))
            tip = base + d * ln
            path = [base, base.lerp(tip, 0.5) + Z * 0.02, tip - Z * 0.01]
            def col(t, th, co):
                return mix(mix(LEAF, LEAF_L, exp(-((th - pi / 2) / 0.35) ** 2)), MOSS_D, 0.5 * (1 - ss(0.0, 0.3, t)) + (0.5 if sin(th) < 0 else 0))
            b.tube(path, [(0.015, 0.006), (0.046, 0.007), (0.004, 0.004)], n, col, n=6, k=6, up=(n_ + Z).normalized(), bend=-0.3, capk=2.0)

def build(b):
    vert = b.vert
    def inside(co, color, bone_, t):   # nothing below the ground or outside the footprint
        co = V(co)
        co.x, co.y, co.z = max(-HALF, min(HALF, co.x)), max(-HALF, min(HALF, co.y)), max(0.003, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_bulb(b)
    build_roots(b)
    build_vines(b)
    build_plates(b)
    build_sacs(b)
    build_crown(b)
    build_moss(b)
    b.vert = vert
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ clips
ROOTN = ['root%d' % i for i in range(NR)]
PLATEN = [p[0] for p in PLATES]
SACN = [s[0] for s in SACS]
SEPN = [s[0] for s in SEPALS]
MOSSN = ['moss%d' % q for q in range(3)]
TUFTN = [t[0] for t in TUFTS]
VINEN = [v[0] for v in VINES]
MOVED = PLATEN
SCALED = ['bulb', 'crown', 'top', 'tendril'] + ROOTN + PLATEN + SACN + SEPN + MOSSN + TUFTN + VINEN
OFF = (0.02, 0.02, 0.02)
ORDER = list(range(NR)); RNG.shuffle(ORDER)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 60

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['bulb'] = (1 + 0.020 * br, 1 - 0.012 * br, 1 + 0.020 * br)                # a slow breath ...
    cb = sin(w - 0.8)
    sc['crown'] = (1 + 0.022 * cb, 1 + 0.022 * cb, 1 + 0.022 * cb)               # ... the upper half swells after it
    sc['top'] = uni(1 + 0.10 * sin(w - 1.2))                                     # the glowing top pulses
    for i, n in enumerate(ROOTN):
        fk[n] = (Rz(0.02 * sin(w + 1.7 * i)),)
    for i, (n, a, u1, u0, w_, tone) in enumerate(PLATES):
        fk[n] = (I4, nrm((u0 + u1) / 2, a) * (0.006 * sin(w - 0.6 - 0.9 * i)))
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + (0.06 if i == 0 else 0.10) * sin(w - 0.4 + 2.1 * i))
    for i, (n, a, w_, tr, tz) in enumerate(SEPALS):                              # the crown opens and closes a little
        ax = V((-sin(a), cos(a), 0))
        fk[n] = (Matrix.Rotation(0.07 * sin(w - 1.2 + 0.5 * i), 4, ax),)
    for i, n in enumerate(TUFTN):
        fk[n] = (Rz(0.06 * sin(w + 2.0 * i)),)
    fk['tendril'] = (Rz(0.10 * sin(w + 1.0)),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.08, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd = curve([(0, 0.20, 's'), (10, 0.30, 's'), (34, 1.05, 'o'), (40, 1.0, 's')], f)   # a small seed swells ...
    ht = curve([(0, 0.16, 's'), (10, 0.30, 's'), (36, 1.06, 'o'), (42, 1.0, 's')], f)
    sc['bulb'] = (wd, ht, wd)
    k = curve([(14, 0.80, 's'), (44, 1.04, 'o'), (50, 1.0, 's')], f)             # ... its upper half a little later
    sc['crown'] = uni(k)
    for i, n in enumerate(ROOTN):                                                # the roots creep out first
        t0 = 1.5 * ORDER[i]
        sc[n] = uni(curve([(t0, 0.03, 's'), (t0 + 18, 1.0, 'o')], f))
    for i, n in enumerate(VINEN):                                                # the vines climb the swelling bulb
        k = curve([(16 + 2 * i, 0.03, 's'), (36 + 2 * i, 1.0, 'o')], f)
        sc[n] = (0.4 + 0.6 * k, k, 0.4 + 0.6 * k) if f > 16 + 2 * i else OFF
    for i, (n, a, u1, u0, w_, tone) in enumerate(PLATES):                        # the shields grow out and settle
        t0 = 34 + 2.2 * ((i * 3) % NP)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10))
        fk[n] = (I4, nrm((u0 + u1) / 2, a) * -curve([(t0, 0.07, 's'), (t0 + 8, 0.0, 'o')], f))
    for i, (n, a, w_, tr, tz) in enumerate(SEPALS):                              # the crown unfolds
        t0 = 40 + 1.5 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12))
        ax = V((-sin(a), cos(a), 0))
        fk[n] = (Matrix.Rotation(-curve([(t0, 0.5, 's'), (t0 + 14, 0.0, 'o')], f), 4, ax),)
    sc['top'] = OFF if f < 50 else uni(curve([(50, 0.03, 's'), (60, 1.2, 'o'), (66, 1.0, 's')], f))   # the top lights
    for i, n in enumerate(SACN):                                                 # the sacs swell and light
        t0 = 50 + 3 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10))
    for i, n in enumerate(MOSSN):
        sc[n] = OFF if f < 52 + 3 * i else uni(curve([(52 + 3 * i, 0.5, 's'), (64 + 3 * i, 1.0, 'o')], f))
    for i, n in enumerate(TUFTN):
        sc[n] = OFF if f < 56 + 3 * i else uni(grow(f, 56 + 3 * i, 9))
    sc['tendril'] = OFF if f < 60 else uni(grow(f, 60, 10))
    return fk, planted, sc

NOTE = ('The glowing green sacs, the glowing green top and the orange amber resin are exactly as rendered: keep their shapes and '
        'positions and paint nothing over them. The chitin shields are dark violet and dark teal and must stay dark. Keep every '
        'root, shield, bud scale, leaf and sac exactly where the render shows it, keep the outline, and add no parts.')

# ------------------------------------------------------------------ burrowed mode
# The game draws opaque ground at z = 0. Burrowed, the bulb sits SINK lower in a heap of loose earth that reaches
# its widest part: the roots and the lower half are hidden, the shields, the crown and the big sac stay out.
SINK = 0.20
SOIL, CLODS = 'soil', ['soil_clod1', 'soil_clod2', 'soil_clod3', 'soil_clod4']   # named to sort after 'root7' (glTF sibling order)
MOUND_R, MOUND_H = (0.68, 0.66), 0.25
CLOD_FROM = [V((0.36 * cos(a), 0.36 * sin(a), 0.10)) for a in (0.9, 2.4, 3.9, 5.5)]
ENTER, BIDLE, LEAVE = 36, 48, 30

HEAP_PROF = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]

def heap_height(r, h):
    """Height of the heap's dome at relative radius r."""
    for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
        if r1 <= r <= r0:
            return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
    return h if r < 0.5 else 0.0

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (copied from mortar_stag; rougher and higher than the
    kit's `mound`): a bumpy dome of radii rx (along X), ry and height h around the ground point c with a ragged
    outline, covered with `clumps` half-sunk clods of three tones between the relative radii `ring`, small ones at
    the rim. Metres. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the
    height is the second value."""
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    earth, light, dark = mats
    prof = HEAP_PROF
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), heap_height(min(r, 1.0), h) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk[SOIL] = (I4, (0, 0, 0))
    if grow <= 0:
        scales[SOIL] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales[SOIL] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def build_burrow(b):
    """The heap of earth the burrowed bulb sits in and four clods thrown up when it digs, on bones of their own.
    They reach beyond the 1 x 1 footprint, as the artwork's heap does."""
    with extras(b):
        heap(b, SOIL, (0, 0, 0), MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=6, clumps=12, ring=(0.68, 1.0))
        clods(b, CLODS, (0, 0, 0), 0.56, 0.035, EARTH[:2])

def unburrowed(pose):
    """Wraps a clip of the default state: the earth is hidden and the bones the mode moves are keyed at rest."""
    def wrapped(f):
        fk, foot, sc = pose(f)
        fk = dict(fk)
        for n in ['bulb'] + ROOTN:
            v = fk.get(n, (I4,))
            fk[n] = (v[0], (0, 0, 0)) if len(v) < 2 else v
        return fk, foot, sc
    return hidden(wrapped)

def burrowed(fi, u, rock=(0.0, 0.0), squash=0.0, churn=0.0, w=0.0):
    """The Idle pose of frame fi, sunk by u (0 = standing, 1 = burrowed). rock (radians about X and Y) tilts the
    bulb about its base, squash flattens it, churn (0..1) makes the roots dig with phase w."""
    fk, foot, sc = idle(fi)
    fk['bulb'] = (Rx(rock[0]) @ Ry(rock[1]), (0, 0, -SINK * u))
    sx, sy, sz = sc['bulb']
    sc['bulb'] = (sx * (1 + squash), sy * (1 - squash), sz * (1 + squash))
    for i, n in enumerate(ROOTN):
        fk[n] = (Rz(0.30 * churn * sin(w + 2.4 * i)) @ fk[n][0], (0, 0, -(SINK + 0.07) * u))
    return fk, foot, sc

def burrowed_enter(f):
    """From the first pose of Idle: the bulb squats, its roots churn the ground, and it screws itself down,
    rocking, while the heap grows round it and four clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(6, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (24, 1, 's'), (32, 0, 's')], f)
    w = 2 * pi * f / 6
    fk, foot, sc = burrowed(0, u, (0.05 * churn * sin(w), 0.05 * churn * cos(w)),
                            curve([(0, 0, 's'), (5, 0.07, 's'), (11, -0.03, 's'), (20, 0.03, 's'), (33, 0, 's')], f), churn, w)
    earth(fk, sc, curve([(4, 0, 's'), (28, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, sc, nm, f, 6 + 4.5 * i, 9, CLOD_FROM[i], apex=0.36 + 0.06 * (i % 2))
    return fk, foot, sc

def burrowed_idle(f):
    """Loop in the burrowed pose: the Idle breathing at the same pace, the earth heaving a little with it."""
    fk, foot, sc = burrowed(f * IDLE / BIDLE, 1.0)
    earth(fk, sc, 1.0, 1.0 + 0.03 * sin(2 * pi * f / BIDLE))
    no_clods(fk, sc, f)
    return fk, foot, sc

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the bulb pushes itself up on churning roots, rocking,
    the soil spreads flat and vanishes, and the bulb settles exactly into the first pose of Idle."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    w = 2 * pi * f / 6
    fk, foot, sc = burrowed(0, u, (0.05 * churn * sin(w), 0.05 * churn * cos(w)),
                            curve([(0, 0, 's'), (4, 0.05, 's'), (12, -0.05, 's'), (20, 0.04, 's'), (LEAVE, 0, 's')], f), churn, w)
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (16, 1.15, 's')], f)
    earth(fk, sc, g if f < 17 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (16, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, sc, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.42 - 0.06 * (i % 2))
    return fk, foot, sc

# ------------------------------------------------------------------ paint views: the flanks differ (the big sac)
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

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

# ------------------------------------------------------------------ the bake: Flow paints the shields too light
import unitkit
_bake = unitkit.bake_atlas
SHIELD_TINT = (0.56, 0.52, 0.66)   # multiplies the shields' painted colour (sRGB): dark violet, as in the artwork

def bake_atlas(ob, R=2048):
    """The kit's bake, then the chitin shields' texels are darkened toward the artwork's dark violet."""
    _bake(ob, R)
    from PIL import Image, ImageDraw, ImageFilter, ImageChops
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            dr.polygon([(uv[i].uv.x * im.width, (1 - uv[i].uv.y) * im.height) for i in p.loop_indices], fill=255)
    mask = mask.filter(ImageFilter.MaxFilter(5))
    dark = ImageChops.multiply(im, Image.new('RGB', im.size, tuple(int(255 * k) for k in SHIELD_TINT)))
    Image.composite(dark, im, mask).save(path)

unitkit.bake_atlas = bake_atlas

UNIT = dict(
    slug='moss_seedpod_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/moss_seedpod_dome_idle.png',
    describe='a small living seed bulb grown by an insect-and-forest swarm: a round, lobed dark green seed pod standing on a spray of thin twisting brown roots, with dark violet and teal chitin shields lying on its upper half, orange amber resin running out under the shields, a crown of pointed green and red-brown bud scales round a glowing green top, one large glowing green sac in a woody socket on its flank, a few small glowing green sacs, cushions of bright moss on its shoulders, small leaf tufts and brown vines climbing over the pod',
    paint_style='matte dark green pod lobes with darker grooves and brown woody veins between them, matte brown bark roots and vines with wood grain, fluffy olive moss, dark violet and dark teal chitin shields with a soft sheen and worn edges, glossy orange amber resin, glowing green sacs. Dark, saturated, strong contrast, deep shadow under the shields. Nothing metallic, nothing mechanical.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    frame=((0, 0, 0.445), 0.99),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Idle': dict(frames=IDLE, pose=unburrowed(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=unburrowed(construct)),
           'BurrowedEnter': dict(frames=ENTER, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE, pose=burrowed_idle, loop=True),
           'BurrowedLeave': dict(frames=LEAVE, pose=burrowed_leave)},
)
run(UNIT, __file__)
