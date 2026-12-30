"""Chitin Spire Dome (sylvan_swarm, the spire in which the swarm's flyers mature; footprint 2 x 2 cells = 2 x 2 m,
about 2.1 m tall): a twisted woody spire that leans to the left and ends in a bone-coloured horn hooked to the right,
standing in a skirt of thick roots with two cut stumps. A sash of dark chitin slabs winds down the spire from the
horn's foot to the right shoulder, where a big glowing green sac sits; a tail of overlapping slabs runs down the
front left and ends in a point on the ground; a hood of slabs covers a dark burrow at the front right. Amber
knothole eyes and rows of amber dots, green sacs, upward thorns.
Run: ../../kit/unit.sh buildings/chitin_spire_dome stills clip=Idle clip=Construct

No weapon, so no `fx_muzzle`. Everything is modelled in the artwork's frame (x = picture right, y = away from the game
camera, angles in degrees from picture right) and turned by TURN about the vertical, so that the game camera sees
the building as the artwork does. The flanks differ, hence the added 'left' paint view.
Idle: the spire breathes, the horn sways, eyes pulse in a wave that climbs the spire, sacs pulse, slabs lift.
Construct: roots creep out of a low stump, the spire rises and twists up, the horn grows out of its top, the eyes
open, the slabs slide out stack by stack, thorns sprout, the sacs swell and light last."""
import sys, os, random
from math import exp, hypot
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
TRK = L(0.31, 0.21, 0.13); TRK_L = L(0.45, 0.32, 0.20); TRK_D = L(0.11, 0.075, 0.05); MOSS = L(0.27, 0.27, 0.10)
ROOT = L(0.29, 0.21, 0.14); ROOT_L = L(0.42, 0.31, 0.21); ROOT_D = L(0.10, 0.07, 0.05); CUT = L(0.50, 0.38, 0.24)
CH = L(0.20, 0.16, 0.19); CH_D = L(0.06, 0.05, 0.06); CH_TEAL = L(0.11, 0.25, 0.21); CH_RIM = L(0.31, 0.23, 0.16)
HORN = L(0.50, 0.43, 0.32); HORN_L = L(0.66, 0.60, 0.48); HORN_D = L(0.20, 0.13, 0.08)
HOLE = L(0.05, 0.035, 0.025); HOLE_L = L(0.17, 0.115, 0.07)
SAC_D = L(0.03, 0.22, 0.04); SAC_M = L(0.18, 0.64, 0.12); SAC_L = L(0.66, 0.96, 0.42)
AMB_D = L(0.36, 0.13, 0.02); AMB_M = L(0.90, 0.46, 0.05); AMB_L = L(1.0, 0.78, 0.26)
SLIME_D = L(0.24, 0.40, 0.06); SLIME_L = L(0.55, 0.72, 0.16)
WOOD, CHITIN, HORNM, SAC, AMBERM, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),
    dict(name='Chitin', rough=0.80, coat=0.0),
    dict(name='Horn', rough=0.65, coat=0.05),
    dict(name='Sac', emit=0.33, rough=0.18, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Amber', emit=0.30, rough=0.25, coat=0.6, paint=False),
    dict(name='Slime', emit=0.08, rough=0.08, coat=1.0, paint=False),
]
D = pi / 180
TURN_DEG = 30                          # artwork frame -> world, about the vertical
TURN = Rz(TURN_DEG * D)
LIM = 1.0                              # half the footprint
ZT = 1.38                              # where the trunk's skin ends and the horn takes over (in table heights)
RS, HS = 1.2, 1.15                     # the tables' radii and heights -> metres: the spire is fat and tall
PW = 1.25                              # the tables' slab widths -> metres

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def AP(r, A, z): return P(r, A * D, z)
def adiff(a, b): return (a - b + 180) % 360 - 180

def lin(keys, x):
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * ss(x0, x1, x) if x > x0 else y0
    return keys[-1][1]

PH = [random.Random(7).uniform(0, 2 * pi) for _ in range(10)]

def sq(a):
    """How far the footprint square reaches at artwork angle a, relative to its half width (1 .. 1.41)."""
    w = a + TURN_DEG * D
    return 1 / max(abs(cos(w)), abs(sin(w)))

# ------------------------------------------------------------------ the trunk's surface
TR = [(0.0, 0.585), (0.08, 0.53), (0.25, 0.455), (0.5, 0.385), (0.8, 0.315), (1.05, 0.25), (1.25, 0.185), (ZT, 0.13)]   # (height, radius)
CX = [(0.0, 0.0), (0.5, -0.03), (1.0, -0.12), (ZT, -0.20)]                                                               # the lean to the left
HORN_PTS = [(-0.19, 0, 1.27), (-0.215, 0.01, 1.45), (-0.17, 0.02, 1.61), (-0.03, 0.02, 1.74), (0.13, 0.01, 1.80), (0.27, 0.0, 1.795)]
HORN_R = [0.170, 0.140, 0.115, 0.086, 0.048, 0.006]

def axis(z): return V((lin(CX, z) * RS, 0, z * HS))
def hpt(p): return V((p[0] * RS, p[1], p[2] * HS))

def rtr(a, z):
    """The trunk's radius: twisted strands, lumps."""
    strand = 0.11 * sin(5 * (a - 1.5 * z) + PH[0]) + 0.05 * sin(3 * (a + 1.1 * z) + PH[1]) + 0.025 * sin(11 * a - 9 * z + PH[2])
    return RS * (lin(TR, z) * (1 + strand * (0.6 + 0.4 * ss(0.0, 0.3, z))) + 0.03 * sin(2 * a + 4 * z + PH[3]) * ss(0.0, 0.4, z))

def on(A, z, off=0.0):
    """A point `off` outside the trunk's surface at artwork angle A (degrees) and height z."""
    return axis(z) + P(rtr(A * D, z) + off, A * D, 0)

def nrm(A, z):
    e = 0.02
    return (on(A + 1.5, z) - on(A - 1.5, z)).cross(on(A, z + e) - on(A, max(z - e, 0))).normalized()

# ------------------------------------------------------------------ the burrow at the front right
AM = 304                                # where it looks
OUTV, TV = rad(AM * D), tng(AM * D)
M0 = AP(0.90, AM, 0.0)                  # the middle of its threshold
TL = 0.52                               # its length
def tun_w(t): return 0.175 - 0.055 * t
def tun_h(t): return 0.35 - 0.12 * t

def keepout(co):
    """Moves a point that lies inside the burrow out into its wall, so nothing crosses the hole."""
    rel = co - M0
    d = -rel.dot(OUTV)
    if d < -0.03 or d > TL + 0.03:
        return co, False
    t = min(max(d / TL, 0.0), 1.0)
    a, c = tun_w(t) + 0.05, tun_h(t) + 0.05
    u, z = rel.dot(TV), co.z
    q = (u / a) ** 2 + (z / c) ** 2
    if q >= 1:
        return co, False
    if q < 1e-5:
        return co + Z * (c - z), True
    k = 1 / sqrt(q)
    return co + TV * (u * k - u) + Z * (z * k - z), True

# ------------------------------------------------------------------ where things sit (artwork angles in degrees)
LEAF = (0.60, 1.0, 0.96, 0.70, 0.16)       # a scale: blunt above, pointed below
BLOCK = (0.70, 1.0, 1.0, 0.94, 0.66)
JAG = (0.55, 0.95, 1.0, 0.80, 0.42)
# single slabs: stack -> [((A, z, off) upper end, (A, z, off) lower end, half width, outline, wrap)]
PLATES = dict(
    sash=[((338, 0.76, 0.03), (2, 0.56, 0.06), 0.135, JAG, -0.15), ((316, 0.88, 0.02), (336, 0.64, 0.05), 0.150, BLOCK, -0.15),
          ((294, 0.98, 0.02), (318, 0.80, 0.05), 0.150, BLOCK, -0.15), ((270, 1.08, 0.02), (296, 0.90, 0.05), 0.140, JAG, -0.15),
          ((248, 1.19, 0.02), (272, 1.00, 0.05), 0.130, BLOCK, -0.15), ((228, 1.31, 0.02), (250, 1.12, 0.05), 0.120, BLOCK, -0.15),
          ((208, 1.43, 0.03), (226, 1.24, 0.05), 0.105, JAG, -0.2), ((184, 1.36, 0.03), (198, 1.20, 0.04), 0.085, LEAF, -0.2),
          ((322, 1.10, 0.02), (350, 1.02, 0.05), 0.090, JAG, -0.15)],
    hood=[((282, 0.47, 0.03), (279, 0.12, 0.25), 0.140, BLOCK, -0.2), ((329, 0.44, 0.03), (331, 0.10, 0.22), 0.125, JAG, -0.2),
          ((308, 0.56, 0.05), (305, 0.40, 0.31), 0.20, BLOCK, -0.55), ((298, 0.76, 0.02), (303, 0.50, 0.09), 0.165, JAG, -0.25)],
    back=[((112, 0.86, 0.02), (138, 0.62, 0.05), 0.150, BLOCK, -0.15), ((86, 1.00, 0.02), (112, 0.80, 0.05), 0.140, JAG, -0.15),
          ((60, 1.14, 0.02), (86, 0.95, 0.05), 0.125, BLOCK, -0.15), ((30, 0.60, 0.02), (40, 0.36, 0.05), 0.130, JAG, -0.15)],
)
# slab stacks running from the trunk out over the roots: stack -> ([(A, z, off) path], [half widths], pointed end)
TAILS = dict(
    tail=([(221, 0.66, 0.03), (224, 0.47, 0.05), (227, 0.31, 0.09), (231, 0.19, 0.17), (235, 0.11, 0.24), (239, 0.05, 0.31)], (0.19, 0.215, 0.20, 0.165, 0.12), True),
    foot=([(118, 0.50, 0.03), (121, 0.32, 0.06), (124, 0.18, 0.15), (127, 0.09, 0.24)], (0.16, 0.17, 0.13), True),
    heel=([(160, 0.42, 0.03), (163, 0.26, 0.07), (166, 0.13, 0.18)], (0.14, 0.13), False),
    toe=([(62, 0.40, 0.03), (65, 0.24, 0.08), (68, 0.12, 0.20)], (0.13, 0.12), False),
)
STACKN = list(PLATES) + list(TAILS)
# (angle, height, radius, how much longer than wide, off the surface)
SACS = [(343, 0.94, 0.130, 1.0, 0.0), (250, 0.64, 0.070, 1.55, 0.0), (201, 0.33, 0.080, 1.15, 0.05), (9, 0.36, 0.068, 1.1, 0.04), (283, 1.03, 0.032, 1.2, 0.0),
        (250, 0.09, 0.040, 1.3, 0.05), (352, 0.66, 0.040, 1.0, 0.0), (104, 0.60, 0.095, 1.25, 0.0), (150, 0.96, 0.058, 1.1, 0.0), (52, 0.66, 0.062, 1.2, 0.0),
        (178, 0.62, 0.045, 1.3, 0.0)]
DRIPS = [(0, 0.20), (1, 0.15), (2, 0.11), (7, 0.15)]                         # (sac, length)
EYES = [(238, 0.93, 0.055, 35), (265, 0.44, 0.048, -15), (327, 0.63, 0.040, 20), (76, 0.76, 0.048, -25), (140, 0.40, 0.046, 20), (20, 0.92, 0.036, -20)]   # (A, z, r, tilt)
DOTS = [(300, 0.76, 0.021), (304, 0.69, 0.017), (307, 0.63, 0.013), (262, 0.25, 0.022), (265, 0.18, 0.018), (262, 0.115, 0.014), (213, 0.52, 0.019),
        (208, 0.47, 0.014), (252, 1.31, 0.021), (258, 1.25, 0.015), (96, 1.02, 0.020), (101, 0.95, 0.015), (36, 0.80, 0.019), (181, 0.84, 0.018), (186, 0.78, 0.013)]
# (angle, height, length, radius, sideways lean)
THORNS = [(188, 1.00, 0.34, 0.062, 0.10), (193, 0.58, 0.23, 0.052, -0.2), (3, 0.60, 0.23, 0.052, 0.2), (330, 1.14, 0.17, 0.040, 0.0), (84, 1.14, 0.26, 0.052, 0.1),
          (128, 0.66, 0.21, 0.050, -0.15), (47, 0.84, 0.21, 0.046, 0.2), (152, 1.20, 0.19, 0.042, 0.0)]
STUMPS = [(180, 0.115), (357, 0.105)]                                        # cut roots: (angle, radius)

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('trunk', (0, 0, 0), (0, 0, 0.3), 'root')
abone('horn', axis(1.30), axis(1.30) + Z * 0.2, 'trunk')
for i in range(8):
    abone('rt%d' % i, AP(0.30, 45 * i, 0.10), AP(0.50, 45 * i, 0.10), 'root')
for g in STACKN:
    A, z = (PLATES[g][0][0] if g in PLATES else TAILS[g][0][0])[:2]
    abone('pl_' + g, on(A, z, -0.2), on(A, z, 0.0), 'trunk')
for pre, lst in (('sac', SACS), ('eye', EYES), ('thorn', THORNS)):
    for i, e in enumerate(lst):
        abone('%s%d' % (pre, i), on(e[0], e[1], -0.12), on(e[0], e[1], 0.05), 'trunk')

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def skin(b, rows, bone_, colf, mat=0, skip=lambda i, j: False):
    """A closed quad grid through rows[i][j]; colf(i, j, position); skip(i, j) leaves a face out."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + sum((rows[i][j] - rows[i - 1][j]).length for j in range(0, n, 4)) / len(range(0, n, 4)))
    W = max(sum((r[(j + 1) % n] - r[j]).length for j in range(n)) for r in rows)
    b.charts.append([W, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(m - 1):
        for j in range(n):
            if skip(i, j):
                continue
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][(j + 1) % n], vs[i + 1][(j + 1) % n], vs[i + 1][j]), uv, mat, uv)
    return vs

def root(b, pts, r0, r1, bone_, tone, n=8):
    """A tapering root through pts that holds its thickness until late."""
    m = len(pts)
    rr = [(r1 + (r0 - r1) * (1 - (i / (m - 1)) ** 2.6)) * (1 + 0.08 * sin(5.1 * i + tone * 9)) for i in range(m)]
    c0, c1 = mix(ROOT_D, ROOT, 0.3 + 0.7 * tone), mix(ROOT, ROOT_L, 0.3 + 0.7 * tone)
    def col(t, th, co):
        lit = ss(-0.3, 0.9, sin(th)) * (0.55 + 0.45 * sin(23 * t + tone * 40))
        return mix(mix(c0, ROOT_D, 0.6 * ss(0.10, 0.0, co.z)), c1, lit)
    b.tube(pts, rr, bone_, col, n=n, k=2 * m + 2, capk=1.3, mat=WOOD)

def slab(b, pts, up, w, shape, thick, bone_, tone, teal, bend=-0.13):
    """A thin, nearly flat, faceted chitin slab with a ridge down its middle. Dark on purpose."""
    base = mix(mix(CH_D, CH, tone), CH_TEAL, teal)
    def col(t, th, co):
        if sin(th) < -0.1:
            return CH_D
        ridge = ss(0.8, 1.0, sin(th))
        edge = max(ss(0.8, 1.0, abs(cos(th))), ss(0.36, 0.5, abs(t - 0.5)))
        c = mix(base, CH_TEAL, 0.5 * ridge * (1 - teal) * ss(0.1, 0.8, t))
        return mix(c, CH_RIM, 0.45 * edge)
    b.tube(pts, [(w * f, thick) for f in shape], bone_, col, n=8, up=up, bend=bend, capk=0.5, mat=CHITIN,
           mod=lambda t, th: 1 + 0.9 * exp(-((th - pi / 2) / 0.3) ** 2))
    flat(b)

def plate(b, hi, lo, w, shape, bend, bone_, rng):
    """A chitin slab from its upper end hi = (A, z, off) to its lower end lo, lying on the trunk and standing off below."""
    k = len(shape)
    thick = rng.uniform(0.019, 0.026)
    f = [(i / (k - 1)) for i in range(k)]
    pts = [on(hi[0] + adiff(lo[0], hi[0]) * t, hi[1] + (lo[1] - hi[1]) * t, hi[2] + (lo[2] - hi[2]) * t ** 1.5 + thick * 0.7) for t in f]
    A, z = hi[0] + adiff(lo[0], hi[0]) / 2, (hi[1] + lo[1]) / 2
    slab(b, pts, nrm(A, z) + Z * 0.25, w * PW * rng.uniform(0.94, 1.08), shape, thick, bone_, 0.25 + 0.75 * rng.random(), 0.05 + 0.4 * rng.random(), bend)

# ------------------------------------------------------------------ model
def build_trunk(b):
    NU = 60
    zs = [0.0, 0.04, 0.09, 0.16, 0.24, 0.33, 0.43, 0.53, 0.63, 0.73, 0.83, 0.93, 1.03, 1.12, 1.20, 1.27, 1.33, ZT]
    rows, hit = [], []
    for z in zs:
        r_ = [keepout(on(360 * j / NU, z)) for j in range(NU)]
        rows.append([p for p, _ in r_]); hit.append([h for _, h in r_])
    def col(i, j, co):
        a, z = 2 * pi * j / NU, zs[i]
        rib = 0.5 + 0.5 * sin(5 * (a - 1.5 * z) + PH[0]) + 0.25 * sin(11 * a - 9 * z + PH[2])
        c = mix(TRK_D, mix(TRK, TRK_L, 0.7 * rib), 0.25 + 0.75 * rib)
        c = mix(c, MOSS, 0.55 * ss(0.75, 0.95, sin(a + 3.2 * z + PH[4])) * ss(0.15, 0.4, z) * ss(1.3, 1.0, z))     # a band of moss winds up
        c = mix(c, HORN_D, 0.5 * ss(1.15, ZT, z))
        return mix(c, TRK_D, 0.65 * ss(0.14, 0.0, z))
    skip = lambda i, j: hit[i][j] and hit[i][(j + 1) % NU] and hit[i + 1][j] and hit[i + 1][(j + 1) % NU]
    top = skin(b, rows, 'trunk', col, WOOD, skip)[-1]
    b.charts.append([0.1, 0.1, []])                  # a lid, so that the trunk is closed before the horn grows out of it
    pv = b.vert(axis(ZT + 0.03), mix(TRK_D, HORN_D, 0.5), 'trunk', 1.0)
    for j in range(NU):
        uv = ((0.02, 0.02), (0.06, 0.02), (0.04, 0.06))
        b.face((top[j], top[(j + 1) % NU], pv), uv, WOOD, uv)

def build_horn(b):
    """The hooked horn at the top: bone brown, ridged, darker at its foot."""
    def col(t, th, co):
        c = mix(HORN_D, mix(HORN, HORN_L, ss(0.6, 1.0, t)), ss(0.35, 0.6, t) * (0.72 + 0.28 * sin(31 * t + 2 * sin(3 * th))))
        c = mix(mix(TRK_D, TRK, 0.5 + 0.5 * sin(3 * th + 5 * t + PH[5])), c, ss(0.25, 0.5, t))     # wood at its foot, bone above
        return mix(c, HORN_D, 0.5 * ss(0.3, -0.8, sin(th)))
    b.tube([hpt(p) for p in HORN_PTS], HORN_R, 'horn', col, n=9, k=15, up=V((0, 1, 0)), capk=2.0, mat=HORNM,
           mod=lambda t, th: 1 + 0.10 * sin(3 * th + 5 * t + PH[5]) * ss(1.0, 0.5, t) + 0.05 * sin(19 * t))

def build_burrow(b):
    """The burrow: one skin over the wooden porch, round its lip and down the inside of the hole, which gets darker
    toward the back and has ribs."""
    nc = 13
    rows_def = [(0.40, 0.11), (0.26, 0.105), (0.13, 0.095), (0.03, 0.08), (-0.03, 0.05), (-0.035, 0.0), (0.05, 0.0), (0.15, 0.0), (0.25, 0.0), (0.35, 0.0), (TL, 0.0)]
    NSH = 5          # strips before this one are the porch's outside
    m = len(rows_def)
    def pt(i, j):
        d, ex = rows_def[i]
        t = min(max(d / TL, 0.0), 1.0)
        a = pi * j / (nc - 1)
        lump = 1 + 0.12 * sin(3 * a + 9 * d + PH[6]) if ex else 1 + 0.07 * sin(5 * a + 23 * d)
        w, h = (tun_w(t) + ex) * lump, (tun_h(t) + ex) * lump
        return M0 - OUTV * d + TV * w * cos(a) + Z * h * sin(a)
    def col(i, j):
        a = pi * j / (nc - 1)
        if i < NSH:
            return mix(TRK_D, mix(TRK, TRK_L, 0.5 + 0.5 * sin(4 * a + PH[7])), 0.3 + 0.5 * sin(a))
        t = rows_def[i][0] / TL
        return mix(mix(HOLE_L, HOLE, ss(-0.05, 0.6, t)), HOLE, 0.5 + 0.5 * sin(5 * a + 23 * rows_def[i][0]))
    b.charts.append([1.2, 1.2, []])
    vs = [[b.vert(pt(i, j), col(i, j), 'trunk', i / (m - 1)) for j in range(nc)] for i in range(m)]
    for i in range(m - 1):
        for j in range(nc - 1):
            uv = ((j / nc, i * 0.1), ((j + 1) / nc, i * 0.1), ((j + 1) / nc, i * 0.1 + 0.1), (j / nc, i * 0.1 + 0.1))
            b.face((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]), uv, WOOD, uv)
        if i >= NSH:                                  # the floor
            uv = ((1.0, i * 0.1), (1.15, i * 0.1), (1.15, i * 0.1 + 0.1), (1.0, i * 0.1 + 0.1))
            b.face((vs[i][nc - 1], vs[i][0], vs[i + 1][0], vs[i + 1][nc - 1]), uv, WOOD, uv)
    back = b.vert(M0 - OUTV * (TL + 0.02) + Z * 0.08, HOLE, 'trunk', 1.0)
    for j in range(nc):
        uv = ((j / nc, 1.1), ((j + 1) / nc, 1.1), ((j + 0.5) / nc, 1.18))
        b.face((vs[-1][j], vs[-1][(j + 1) % nc], back), uv, WOOD, uv)

def build_roots(b):
    rng = random.Random(21)
    lim = lambda A: 0.97 * sq(A * D)
    def way_at(A):                                   # roots beside the burrow turn away from it
        d = adiff(A, AM)
        return (1 if d > 0 else -1) if abs(d) < 60 else rng.choice((-1, 1))
    def one(A, r0, reach):
        if abs(adiff(A, AM)) < 23:
            A = AM + (23 if adiff(A, AM) > 0 else -23)
        way = way_at(A)
        tip = min(lim(A + way * 24), reach)
        wig = rng.uniform(2, 4) * rng.choice((-1, 1))
        pts = [AP(0.42, A, rng.uniform(0.36, 0.46)), AP(0.62, A + way * 3 + wig, 0.25), AP(0.78, A + way * 8 - wig, 0.10 + r0 * 0.5),
               AP(0.90, A + way * 13 + wig, r0 * 0.85), AP(0.90 + (tip - 0.90) * 0.6, A + way * rng.uniform(15, 21) - wig, r0 * 0.6), AP(tip, A + way * 25, 0.035)]
        if rng.random() < 0.7:                       # a curled end
            pts.append(AP(min(lim(A + way * 36), tip) * 0.92, A + way * 36, 0.03))
        root(b, pts, r0, 0.016, 'rt%d' % (int(((A % 360) + 22.5) // 45) % 8), rng.random())
        return A, way
    for i in range(4):                               # one heavy root into each corner of the footprint
        one(15 + 90 * i + rng.uniform(-5, 5) - 18 * rng.choice((-1, 1)), rng.uniform(0.085, 0.10), 1.5)
    N = 11
    for i in range(N):
        r0 = rng.uniform(0.06, 0.085)
        A, way = one((i + 0.5) * 360 / N + rng.uniform(-8, 8), r0, rng.uniform(1.0, 1.3))
        if rng.random() < 0.7 and abs(adiff(A, AM)) > 45:   # a fork on the ground
            f = -way * rng.uniform(14, 26)
            tip = min(lim(A + f), rng.uniform(1.0, 1.3))
            root(b, [AP(0.74, A + way * 8, 0.10), AP(0.86, A + f * 0.4, 0.06), AP((0.88 + tip) / 2, A + f * 0.8, 0.045), AP(tip, A + f, 0.025), AP(tip * 0.95, A + f * 1.5, 0.03)],
                 r0 * 0.66, 0.014, 'rt%d' % (int(((A % 360) + 22.5) // 45) % 8), rng.random(), n=6)
    N = 9
    for i in range(N):                               # short ones between them
        A = i * 360 / N + rng.uniform(-9, 9)
        if abs(adiff(A, AM)) < 30:
            continue
        way = way_at(A)
        tip = min(lim(A + way * 12), rng.uniform(0.95, 1.2))
        root(b, [AP(0.55, A, 0.18), AP(0.74, A + way * 4, 0.10), AP(0.88, A + way * 9, 0.05), AP(tip, A + way * 14, 0.025)],
             rng.uniform(0.05, 0.065), 0.014, 'rt%d' % (int(((A % 360) + 22.5) // 45) % 8), rng.random(), n=6)
    for A, r in STUMPS:                              # cut roots: thick to the end, a pale cut face
        pts = [AP(0.42, A, 0.40), AP(0.66, A + 3, 0.31), AP(0.84, A + 7, 0.24), AP(1.0, A + 10, 0.22)]
        def col(t, th, co):
            c = mix(ROOT_D, mix(ROOT, ROOT_L, 0.5 + 0.5 * sin(3 * th + 17 * t)), ss(-0.4, 0.8, sin(th)))
            return mix(c, CUT, ss(0.985, 1.0, t))
        b.tube(pts, [r * 1.25, r * 1.05, r, r * 0.96], 'rt%d' % (int(((A % 360) + 22.5) // 45) % 8), col, n=9, k=9, capk=0.12, mat=WOOD,
               mod=lambda t, th: 1 + 0.08 * sin(3 * th + 6 * t))

def build_plates(b):
    rng = random.Random(31)
    for g, lst in PLATES.items():                    # listed from the lowest up, each one overlapping the one below
        for hi, lo, w, shape, bend in lst:
            plate(b, hi, lo, w, shape, bend, 'pl_' + g, rng)
    for g, (path, ws, pointed) in TAILS.items():     # stacks running out over the roots
        n = len(ws)
        K = 4 * n + 1
        path = cr([on(*p) for p in path], K)
        for k in range(n - 1, -1, -1):
            i0, i1 = max(4 * k - 1, 0), 4 * k + 4
            pts = [path[i0 + (i1 - i0) * j // 4] + Z * 0.012 * (n - 1 - k) for j in range(5)]
            A = atan2(pts[2].y, pts[2].x)
            tg = (pts[-1] - pts[0]).normalized()
            up = rad(A) + Z * 0.9
            up = (up - tg * tg.dot(up)).normalized()
            last = k == n - 1
            slab(b, pts, up, ws[k] * PW, (0.6, 1.0, 1.0, 0.8, 0.12) if last and pointed else rng.choice((BLOCK, JAG)), 0.03 if not last else 0.036, 'pl_' + g,
                 0.25 + 0.75 * rng.random(), 0.05 + 0.4 * rng.random(), bend=-0.28)

def build_sacs(b):
    """Glowing green sacs sunk into the wood: dark rim, bright core, a pale highlight."""
    for i, (A, z, r, lng, off) in enumerate(SACS):
        r *= PW
        n, c = nrm(A, z), on(A, z, off)
        ax = (Z - n * n.z).normalized()
        b.blob(c - n * r * 0.1, ax * r * lng * 1.32, r * 1.3, r * 0.5, 'sac%d' % i,          # the wooden lip it sits in
               lambda t, th, co: mix(TRK_D, mix(TRK, TRK_L, 0.3), ss(0.2, 0.9, sin(th)) * ss(0.0, 0.3, sin(pi * t))), up=n, n=9, k=7, mat=WOOD)
        c = c + n * r * 0.16
        hi = (n + ax * 0.55 - n.cross(ax) * 0.4).normalized()
        def col(t, th, co, c=c, hi=hi, i=i):
            core = sin(pi * t) * max(0.0, sin(th))
            c_ = mix(SAC_D, SAC_M, ss(0.42, 1.0, core) * (0.85 + 0.15 * sin(3 * th + i)))
            c_ = mix(c_, SAC_L, 0.75 * ss(0.72, 1.0, core))
            return mix(c_, SAC_L, ss(0.90, 0.98, (co - c).normalized().dot(hi)))
        big = r > 0.09
        b.blob(c, ax * r * lng, r, r * 0.68, 'sac%d' % i, col, up=n, n=12 if big else 9, k=9 if big else 7, mat=SAC)
    for i, ln in DRIPS:                              # a few slime runs below sacs: tapered, bent with the trunk
        A, z, r = SACS[i][0], SACS[i][1], SACS[i][2] * PW
        w = r * 0.20
        pts = [on(A + 3 * t * t, z - (r * 0.8 + ln * t) / HS, 0.012 + SACS[i][4]) for t in (0.0, 0.3, 0.65, 0.9, 1.0)]
        b.tube(pts, [w * 1.3, w * 0.7, w * 0.5, w * 0.95, w * 0.3], 'sac%d' % i, lambda t, th, co: mix(SLIME_D, SLIME_L, 0.3 + 0.7 * t), n=5, k=8, capk=0.8, mat=SLIMEM)

def build_eyes(b):
    """Amber knothole eyes (a lumpy wooden lid round a flat amber cap, dark at the rim) and rows of small amber dots."""
    for i, (A, z, r, tilt) in enumerate(EYES):
        r *= 1.2
        n, c = nrm(A, z), on(A, z)
        up = (Z - n * n.z).normalized()
        ax = (up * cos(tilt * D) + n.cross(up) * sin(tilt * D)).normalized()
        b.blob(c - n * r * 0.1, ax * r * 2.3, r * 1.35, r * 0.62, 'eye%d' % i,
               lambda t, th, co: mix(TRK_D, mix(TRK, TRK_L, 0.4), ss(0.2, 0.9, sin(th)) * ss(0.0, 0.3, sin(pi * t))), up=n, n=9, k=7, mat=WOOD)
        c2 = c + n * r * 0.36
        def col(t, th, co, c2=c2, r=r, i=i):
            core = ss(1.05, 0.15, (co - c2).length / r) * (0.8 + 0.2 * sin(3 * th + i))
            return mix(mix(mix(TRK_D, AMB_D, 0.5), AMB_M, ss(0.0, 0.6, core)), AMB_L, 0.8 * ss(0.6, 1.0, core))
        b.blob(c2, ax * r * 1.15, r * 0.56, r * 0.22, 'eye%d' % i, col, up=n, n=10, k=6, mat=AMBERM)
    for A, z, r in DOTS:
        r *= 1.15
        n, c = nrm(A, z), on(A, z, r * 0.1)
        ax = (Z - n * n.z).normalized()
        b.blob(c, ax * r * 1.25, r, r * 0.35, 'trunk', lambda t, th, co: mix(AMB_D, mix(AMB_M, AMB_L, 0.5), sin(pi * t) * ss(-0.2, 0.9, sin(th))), up=n, n=6, k=4, mat=AMBERM)

def build_thorns(b):
    """Thorns that leave the trunk and turn upward along it, never straight out."""
    for i, (A, z, ln, r, lean) in enumerate(THORNS):
        ln *= 1.45
        nn, out = nrm(A, z), rad(A * D)
        side = tng(A * D)
        p0 = on(A, z, -0.05)
        p1 = p0 + nn * (0.05 + ln * 0.16) + Z * ln * 0.20
        p2 = p1 + (nn * 0.30 + Z * 0.9 + side * lean * 0.5).normalized() * ln * 0.42
        p3 = p2 + (Z + out * 0.12 + side * lean).normalized() * ln * 0.42
        col = lambda t, th, co: mix(mix(TRK_D, TRK, 0.6), mix(HORN_D, HORN, ss(0.2, 0.9, t) * (0.75 + 0.25 * sin(26 * t))), ss(0.05, 0.4, t))
        b.tube([p0, p1, p2, p3], [(r * 1.35, r * 1.1), (r * 1.1, r * 0.9), (r * 0.62, r * 0.55), r * 0.06], 'thorn%d' % i, col, n=7, k=8, up=nn, capk=1.5, mat=HORNM)

def build(b):
    vert = b.vert
    b.clear = True
    def turned(co, color, bone_, t):                # out of the burrow, artwork frame -> world, inside the footprint, above ground
        co = V(co)
        if b.clear:
            co = keepout(co)[0]
        w = TURN @ co
        return vert(V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_trunk(b)
    build_roots(b)
    build_sacs(b)
    build_eyes(b)
    build_thorns(b)
    b.clear = False
    build_burrow(b)
    build_horn(b)
    build_plates(b)

# ------------------------------------------------------------------ clips
RTN = ['rt%d' % i for i in range(8)]
PLN = ['pl_' + g for g in STACKN]
SACN, EYEN, THORNN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in (('sac', SACS), ('eye', EYES), ('thorn', THORNS)))
MOVED = ['horn'] + THORNN
SCALED = ['trunk', 'horn'] + RTN + PLN + SACN + EYEN + THORNN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['trunk'] = (1 + 0.010 * br, 1 + 0.008 * br, 1 + 0.010 * br)                 # breathing; everything on the trunk rides along
    fk['horn'] = (TURN @ Ry(1.6 * D * sin(w - 0.9)) @ TURN.inverted(), (0, 0, 0))  # the horn sways in the artwork's plane
    for k, n in enumerate(EYEN):                                                   # a wave of light climbs the spire
        sc[n] = uni(1 + 0.12 * sin(w - 4.0 * EYES[k][1]))
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.08 * sin((2 if k % 3 == 1 else 1) * w + 2.4 * k))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.008 * sin(w + 0.9 * k + 0.5))
    for k, n in enumerate(THORNN):                                                 # short twitches, each thorn at its own moment
        tw = max(0.0, sin(w - 0.8 * k)) ** 8
        fk[n] = (Rx(3 * D * tw * (1 if k % 2 else -1)) @ Ry(2 * D * tw), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(RTN):                                                    # roots creep out first
        sc[n] = uni(grow(f, 1.0 * ((k * 3) % 8), 16, 0.03, 1.03))
    sy = curve([(3, 0.10, 's'), (30, 1.05, 's'), (36, 1.0, 's')], f)               # the spire rises out of a low stump
    sxz = curve([(0, 0.70, 's'), (28, 1.03, 's'), (36, 1.0, 's')], f)
    sc['trunk'] = (sxz, sy, sxz)
    sc['horn'] = OFF if f < 24 else uni(grow(f, 24, 16, 0.05, 1.05))               # the horn pushes out of its top
    for k, n in enumerate(EYEN):                                                   # eyes open from the foot upward
        t0 = 28 + 12 * EYES[k][1]
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(PLN):                                                    # the slabs slide out, stack by stack
        t0 = 36 + 2.5 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 13, 0.35, 1.04))
    for k, n in enumerate(THORNN):
        t0 = 48 + 1.3 * ((k * 3) % len(THORNN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.12))
    for k, n in enumerate(SACN):                                                   # the sacs swell and light last
        t0 = 54 + 0.8 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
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

# ------------------------------------------------------------------ the bake: Flow paints the slabs paler than the artwork's
CHITIN_TINT = (0.60, 0.64, 0.62)       # multiplied into the painted chitin, to bring it back to the artwork's dark slate
_bake_atlas = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    from PIL import Image, ImageDraw, ImageChops
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    img = Image.open(path)
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    draw = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            xy = [(uv[i].uv.x * w, (1 - uv[i].uv.y) * h) for i in p.loop_indices]
            draw.polygon(xy, fill=255, outline=255)
    rgb = img.convert('RGB')
    dark = Image.merge('RGB', [c.point(lambda v, k=k: int(v * k)) for c, k in zip(rgb.split(), CHITIN_TINT)])
    out = Image.composite(dark, rgb, mask)
    if img.mode == 'RGBA':
        out.putalpha(img.getchannel('A'))
    out.save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The chitin plates are dark (deep slate violet and dark teal with worn brown edges), as dark as the darkest plates of the reference '
        'artwork, and must stay dark and matte: never pale, grey or light blue. The round green sacs, the amber knothole eyes, the small amber '
        'dots and the slime runs glow exactly as rendered: keep their shapes, positions and colours and paint nothing over them. Keep the '
        'burrow under the plates at the foot an empty dark hole. Keep every root, plate, thorn, eye and sac and the horn exactly where the '
        'render shows it and add no parts: no extra plates, no extra sacs, no extra horns.')
UNIT = dict(
    slug='chitin_spire_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/chitin_spire_dome_idle.png',
    describe='a living spire grown by an insect-and-forest swarm, in which its flying creatures mature: a tall twisted trunk of dark brown wood, like several thick stems wound round each other, tapering upward and ending in a pale bone-brown horn hooked to one side, standing in a skirt of thick twisting roots with two sawn-off root stumps; a sash of large overlapping dark chitin plates winds down the spire, a tail of overlapping chitin plates runs down one side to a point on the ground and a hood of chitin plates covers a dark burrow hole at the foot; glowing green sacs sit sunk in the wood, amber knothole eyes and rows of small amber dots glow on the trunk, and brown thorns stand up along it',
    paint_style='hand-painted organic fantasy creature-hive look: dark warm brown bark with deep twisting grain, lighter worn ridges, dark grooves between the wound stems and a band of olive moss winding up the trunk; brown fibrous roots with fine rootlets and moss; dark slate-violet chitin plates with a dark teal iridescent sheen, pits, and worn brown edges with dark outlines; a pale bone-brown ringed horn and thorns; a few wet yellow-green slime runs and small slime puddles between the roots. Rich dark colours and strong contrast with deep shadow under the plates and between the roots. Matte wood and moss, slightly glossy chitin, wet gloss only on slime. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    frame=((0, 0, 0.95), 2.15),
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
