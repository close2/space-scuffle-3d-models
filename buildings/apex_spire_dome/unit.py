"""Apex Spire Dome (sylvan_swarm, the mutated spire in which the swarm's heaviest flyers mature; the upgrade of the
Chitin Spire Dome; footprint 2 x 2 cells = 2 x 2 m, about 2.2 m tall): an upright twisted woody trunk in a fan of
curling roots. At its top it splits into two heavy arms that sweep out and curl up and inward as plated horns, with
a third, fully plated horn hooked over the middle. A band of large chitin plates winds once round the trunk and
runs down its front as a strip; tails of overlapping plates run down over the roots. Big amber sacs and small green
sacs sit in wooden lips, thorns stand on the band and the shoulders, pale grubs lie between the roots.
Run: ../../kit/unit.sh buildings/apex_spire_dome stills clip=Idle clip=Construct

Started from buildings/chitin_spire_dome/unit.py: the twisted trunk skin, the root, sac, thorn and drip parts, the
artwork frame with TURN, the 'left' paint view and the chitin tint hook are reused; the burrow, its hood, the eyes
and the single bone horn are gone (the Apex artwork has none), plates are new domed jagged shells.
No weapon, so no `fx_muzzle`. Everything is modelled in the artwork's frame (x = picture right, y = away from the
game camera, angles in degrees from picture right) and turned by TURN about the vertical.
Idle: the trunk breathes, the horns sway, sacs pulse, grubs squirm, thorns twitch.
Construct: a low stump, roots creep outward from it, the trunk rises, the horns push out of its top, the plates
slide out, thorns sprout, the sacs swell and light, the grubs crawl out last."""
import sys, os, random
from math import exp, hypot
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
TRK = L(0.22, 0.17, 0.09); TRK_L = L(0.34, 0.27, 0.14); TRK_D = L(0.10, 0.07, 0.04); MOSS = L(0.26, 0.30, 0.08)
ROOT = L(0.21, 0.18, 0.09); ROOT_L = L(0.33, 0.29, 0.14); ROOT_D = L(0.09, 0.07, 0.04)
CH = L(0.17, 0.17, 0.20); CH_D = L(0.045, 0.045, 0.055); CH_TEAL = L(0.08, 0.25, 0.21); CH_VIO = L(0.25, 0.16, 0.27)
CH_SHEEN = L(0.20, 0.38, 0.33); CH_RIM = L(0.40, 0.31, 0.20)
HORN = L(0.40, 0.29, 0.17); HORN_L = L(0.58, 0.47, 0.31); HORN_D = L(0.17, 0.11, 0.06)
SAC_D = L(0.02, 0.13, 0.02); SAC_M = L(0.20, 0.62, 0.08); SAC_L = L(0.72, 0.95, 0.30)
AMB_D = L(0.30, 0.10, 0.01); AMB_M = L(0.88, 0.45, 0.04); AMB_L = L(1.0, 0.80, 0.25)
SLIME_D = L(0.24, 0.40, 0.06); SLIME_L = L(0.55, 0.72, 0.16)
GRUB = L(0.40, 0.40, 0.20); GRUB_D = L(0.16, 0.15, 0.07); BRACT = L(0.20, 0.27, 0.19); BRACT_L = L(0.33, 0.40, 0.29)
WOOD, CHITIN, HORNM, SAC, AMBERM, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),
    dict(name='Chitin', rough=0.62, coat=0.15),
    dict(name='Horn', rough=0.65, coat=0.05),
    dict(name='Sac', emit=0.30, rough=0.18, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Amber', emit=0.30, rough=0.20, coat=1.0, paint=False),
    dict(name='Slime', emit=0.08, rough=0.08, coat=1.0, paint=False),
]
D = pi / 180
TURN_DEG = 30                          # artwork frame -> world, about the vertical
TURN = Rz(TURN_DEG * D)
LIM = 1.0                              # half the footprint
ZT = 1.56                              # where the trunk's skin ends
RS, HS = 1.0, 1.0                      # the tables' radii and heights -> metres
PW = 1.0                               # the tables' plate widths -> metres
YA = V((0, 1, 0))                      # away from the artwork's viewer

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

def lim(A): return 0.955 * sq(A * D)

# ------------------------------------------------------------------ the trunk's surface
TR = [(0.0, 0.60), (0.10, 0.53), (0.28, 0.45), (0.55, 0.405), (0.85, 0.385), (1.05, 0.35), (1.22, 0.31), (1.36, 0.30), (1.48, 0.29), (ZT, 0.20)]   # (height, radius)

def axis(z): return V((0.03 * sin(2.4 * z) * RS, 0.02 * sin(1.7 * z + 1), z * HS))

def rtr(a, z):
    """The trunk's radius: twisted strands, lumps."""
    strand = 0.11 * sin(5 * (a - 1.5 * z) + PH[0]) + 0.05 * sin(3 * (a + 1.1 * z) + PH[1]) + 0.025 * sin(11 * a - 9 * z + PH[2])
    return RS * (lin(TR, z) * (1 + strand * (0.6 + 0.4 * ss(0.0, 0.3, z))) + 0.03 * sin(2 * a + 4 * z + PH[3]) * ss(0.0, 0.4, z))

def on(A, z, off=0.0):
    """A point `off` outside the trunk's surface at artwork angle A (degrees) and height z."""
    return axis(z) + P(rtr(A * D, z) + off, A * D, 0)

def onS(A, z, off=0.0):
    """The same on the trunk's smooth envelope (over its strands), for plates."""
    return axis(z) + P(RS * lin(TR, z) * 1.07 + off, A * D, 0)

def nrm(A, z):
    e = 0.02
    return (on(A + 1.5, z) - on(A - 1.5, z)).cross(on(A, z + e) - on(A, max(z - e, 0))).normalized()

def nrmS(A, z):
    return (onS(A + 1.5, z) - onS(A - 1.5, z)).cross(onS(A, z + 0.02) - onS(A, max(z - 0.02, 0))).normalized()

# ------------------------------------------------------------------ where things sit (artwork angles in degrees)
# the band of plates: (A, z) along its middle, from the upper end at the front right, across the front down to the
# left, round the back and out again on the right
BAND = [(328, 1.43), (270, 1.31), (215, 1.12), (185, 1.01), (120, 0.99), (60, 0.99), (0, 0.97), (-38, 0.94), (-70, 0.89)]
BAND_STEP, BAND_LEN = 0.235, 0.33      # spacing and length of its plates along the band
STRIP = (283, [(0.93, 0.70), (0.76, 0.56), (0.62, 0.43)])               # the strip down the front: angle, (upper z, lower z)
# plate tails over the roots: (A, [(r, z)] path, [half widths])
TAILS = [(238, [(0.47, 0.60), (0.50, 0.43), (0.57, 0.29), (0.68, 0.17), (0.80, 0.09), (0.91, 0.03)], (0.17, 0.19, 0.16, 0.11)),
         (318, [(0.47, 0.52), (0.52, 0.36), (0.62, 0.22), (0.75, 0.11), (0.87, 0.04)], (0.15, 0.16, 0.11)),
         (142, [(0.47, 0.56), (0.51, 0.40), (0.60, 0.25), (0.73, 0.13), (0.86, 0.05)], (0.16, 0.17, 0.12)),
         (62, [(0.48, 0.46), (0.55, 0.30), (0.67, 0.17), (0.80, 0.07)], (0.15, 0.13)),
         (192, [(0.50, 0.36), (0.60, 0.22), (0.72, 0.11)], (0.12, 0.10))]
# sacs: (kind, angle, height, radius, how much longer than wide, tilt in degrees)
SACS = [('a', 263, 1.07, 0.100, 0.82, 70), ('a', 197, 0.57, 0.085, 1.45, 10), ('a', 293, 0.60, 0.075, 1.9, -8), ('a', 352, 0.60, 0.085, 1.35, -12),
        ('a', 92, 0.72, 0.090, 1.3, 15), ('a', 135, 1.22, 0.060, 1.2, -30), ('a', 40, 0.52, 0.070, 1.4, 20), ('a', 297, 1.14, 0.036, 1.3, 60),
        ('g', 236, 0.88, 0.040, 1.25, 20), ('g', 226, 0.62, 0.032, 1.3, -15), ('g', 266, 0.31, 0.036, 1.3, 0), ('g', 322, 0.80, 0.034, 1.3, -20),
        ('g', 306, 1.24, 0.022, 1.2, 0), ('g', 250, 0.74, 0.022, 1.2, 30), ('g', 160, 0.80, 0.040, 1.3, 20), ('g', 20, 0.78, 0.036, 1.25, -20),
        ('g', 100, 0.40, 0.034, 1.3, 10), ('g', 70, 1.22, 0.030, 1.2, 0)]
DRIPS = [(300, 1.33, 0.16), (268, 0.50, 0.13), (205, 1.30, 0.12), (120, 1.20, 0.14)]      # slime runs: (A, z, length)
# thorns on the trunk: (angle, height, length, radius, sideways lean)
THORNS = [(184, 1.02, 0.30, 0.050, -0.15), (356, 0.98, 0.30, 0.050, 0.15), (348, 0.80, 0.20, 0.040, 0.25), (100, 1.06, 0.26, 0.046, 0.1),
          (40, 0.90, 0.22, 0.042, -0.2), (150, 0.62, 0.20, 0.042, 0.2)]
# thorns on the shoulders, beside the middle horn: (base, direction, length, radius)
SPIKES = [((-0.19, -0.02, 1.47), (-0.25, -0.1, 1), 0.30, 0.050), ((0.26, 0.03, 1.46), (0.25, 0.1, 1), 0.24, 0.044), ((0.0, 0.2, 1.45), (0.0, 0.5, 1), 0.26, 0.046)]
# the three horns (artwork frame): path, radii, plate segments
ARM_R = ([(0.08, -0.02, 1.28), (0.30, -0.03, 1.41), (0.50, -0.03, 1.47), (0.645, -0.02, 1.60), (0.665, 0.0, 1.78), (0.58, 0.01, 1.91), (0.46, 0.01, 1.925), (0.40, 0.01, 1.88)],
         [0.175, 0.150, 0.128, 0.110, 0.090, 0.066, 0.036, 0.006], 6)
ARM_L = ([(-0.08, 0.02, 1.27), (-0.31, 0.03, 1.39), (-0.52, 0.03, 1.455), (-0.665, 0.02, 1.58), (-0.695, 0.0, 1.77), (-0.61, -0.01, 1.92), (-0.47, -0.02, 1.975), (-0.36, -0.02, 1.93)],
         [0.180, 0.152, 0.130, 0.112, 0.092, 0.068, 0.038, 0.006], 6)
MID = ([(0.02, 0.04, 1.40), (0.05, 0.04, 1.62), (0.13, 0.03, 1.82), (0.225, 0.02, 1.98), (0.235, 0.01, 2.11), (0.14, 0.0, 2.195), (0.02, 0.0, 2.165), (-0.05, 0.0, 2.07)],
       [0.200, 0.175, 0.150, 0.124, 0.098, 0.072, 0.042, 0.006], 7)
VINES = [(250, 190, 0.055), (310, -150, 0.05), (130, 170, 0.055), (60, -200, 0.045), (180, -120, 0.045)]   # (angle at the foot, turn in degrees on the way up, radius)
GRUBS = [(266, 0.84, 0.17), (203, 0.74, 0.15), (336, 0.80, 0.15), (95, 0.80, 0.16)]      # (angle, radius from the middle, length)
BRACTS = [(163, 0.36), (18, 0.34), (88, 0.30)]                                           # grey-green leaves low at the back: (angle, length)
NS = 10                                 # root sectors, one bone each

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

def band_at(s):
    """(A, z) at arc length s along the band."""
    for (s0, a0, z0), (s1, a1, z1) in zip(BAND_S, BAND_S[1:]):
        if s <= s1:
            t = (s - s0) / (s1 - s0)
            return a0 + (a1 - a0) * t, z0 + (z1 - z0) * t
    return BAND_S[-1][1:]

BAND_S = [(0.0,) + BAND[0]]
for (a0, z0), (a1, z1) in zip(BAND, BAND[1:]):
    BAND_S.append((BAND_S[-1][0] + (onS(a1, z1) - onS((a0 + a1) / 2, (z0 + z1) / 2)).length + (onS((a0 + a1) / 2, (z0 + z1) / 2) - onS(a0, z0)).length, a1, z1))
NBAND = int((BAND_S[-1][0] - BAND_LEN * 0.8) / BAND_STEP) + 1
NBG = 4                                 # band plates share this many bones

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('trunk', (0, 0, 0), (0, 0, 0.3), 'root')
abone('armR', (0.05, 0, 1.26), (0.25, 0, 1.38), 'trunk')
abone('armL', (-0.05, 0, 1.26), (-0.25, 0, 1.38), 'trunk')
abone('horn', (0.02, 0.03, 1.36), (0.02, 0.03, 1.56), 'trunk')
abone('drips', (0, 0, 0.9), (0, 0, 1.1), 'trunk')
for i in range(NS):
    abone('rt%d' % i, AP(0.28, 360 / NS * i, 0.0), AP(0.48, 360 / NS * i, 0.0), 'root')
for i in range(NBG):
    A, z = band_at(BAND_S[-1][0] * (i + 0.5) / NBG)
    abone('pl_b%d' % i, onS(A, z, -0.2), onS(A, z, 0.0), 'trunk')
abone('pl_strip', onS(STRIP[0], 0.8, -0.2), onS(STRIP[0], 0.8, 0.0), 'trunk')
for i, (A, path, ws) in enumerate(TAILS):
    abone('pl_t%d' % i, AP(0.22, A, path[0][1]), AP(0.42, A, path[0][1]), 'trunk')
PLN = ['pl_b%d' % i for i in range(NBG)] + ['pl_strip'] + ['pl_t%d' % i for i in range(len(TAILS))]
for pre, lst in (('sac', [s[1:] for s in SACS]), ('thorn', THORNS)):
    for i, e in enumerate(lst):
        abone('%s%d' % (pre, i), on(e[0], e[1], -0.12), on(e[0], e[1], 0.05), 'trunk')
for i, (p, d, ln, r) in enumerate(SPIKES):
    abone('spike%d' % i, V(p) - Z * 0.1, V(p) + Z * 0.05, 'trunk')
for i, (A, r, ln) in enumerate(GRUBS):
    abone('grub%d' % i, AP(r, A, 0.03), AP(r, A, 0.03) + tng(A * D) * 0.1, 'root')

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def skin(b, rows, bone_, colf, mat=0, wrap=True):
    """A quad grid through rows[i][j], closed round j when wrap; colf(i, j, position)."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + sum((rows[i][j] - rows[i - 1][j]).length for j in range(n)) / n)
    nj = n if wrap else n - 1
    W = max(sum((r[(j + 1) % n] - r[j]).length for j in range(nj)) for r in rows)
    b.charts.append([W, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(m - 1):
        for j in range(nj):
            uv = ((j / nj * W, per[i]), ((j + 1) / nj * W, per[i]), ((j + 1) / nj * W, per[i + 1]), (j / nj * W, per[i + 1]))
            b.face((vs[i][j], vs[i][(j + 1) % n], vs[i + 1][(j + 1) % n], vs[i + 1][j]), uv, mat, uv)
    return vs

def root(b, pts, r0, bone_, tone, n=7, moss=0.0):
    """A root through pts that thins steadily to a fine curling tip."""
    m = len(pts)
    rr = [(0.005 + (r0 - 0.005) * (1 - i / (m - 1)) ** 1.3) * (1 + 0.10 * sin(4.3 * i + tone * 9)) for i in range(m)]
    c0, c1 = mix(ROOT_D, ROOT, 0.3 + 0.7 * tone), mix(ROOT, ROOT_L, 0.3 + 0.7 * tone)
    def col(t, th, co):
        lit = ss(-0.3, 0.9, sin(th)) * (0.55 + 0.45 * sin(23 * t + tone * 40))
        c = mix(mix(c0, ROOT_D, 0.6 * ss(0.08, 0.0, co.z)), c1, lit)
        return mix(c, MOSS, moss * ss(0.3, 0.9, sin(th)) * ss(0.2, 0.6, sin(9 * t + tone * 20)))
    b.tube(pts, rr, bone_, col, n=n, k=2 * m + 1, capk=1.6, mat=WOOD)

W_BLUNT = [(0.0, 0.66), (0.3, 1.0), (0.7, 0.96), (1.0, 0.70)]
W_POINT = [(0.0, 0.62), (0.3, 1.0), (0.65, 0.84), (1.0, 0.07)]

def plate(b, pts, nrms, hw, bone_, rng, R=2.0, dome=0.032, lift=(0.012, 0.045), point=False, thick=0.032, nu=7, nv=5):
    """A chitin plate: a domed shell with a ridge, lying along pts (attached end first) with outward normals nrms,
    half width hw, wrapped round a body of radius R; its free end is jagged (or a point) and stands off. Dark on
    purpose, teal or violet, with a lighter worn rim."""
    pts = cr(pts, nv)
    nrms = cr(nrms, nv)
    ln = sum((p1 - p0).length for p0, p1 in zip(pts, pts[1:]))
    base = mix(mix(CH_D, CH, 0.35 + 0.65 * rng.random()), CH_TEAL if rng.random() < 0.55 else CH_VIO, rng.uniform(0.25, 0.7))
    jag = [rng.uniform(-1, 1) for _ in range(nu)]
    notch = rng.randrange(1, nu - 1)
    wk = W_POINT if point else W_BLUNT
    skew = rng.uniform(-0.12, 0.12)
    rows, nn, uu = [], [], []
    for i in range(nv):
        t = i / (nv - 1)
        tg = (pts[min(i + 1, nv - 1)] - pts[max(i - 1, 0)]).normalized()
        n = (nrms[i] - tg * nrms[i].dot(tg)).normalized()
        side = tg.cross(n)
        row = []
        for j in range(nu):
            u = -1 + 2 * j / (nu - 1)
            x = (u + skew * t) * hw * lin(wk, t) * (1 + 0.07 * jag[j] * ss(0.2, 0.6, t))
            ext = 0.0 if point else ln * (0.09 * jag[j] + 0.13 * (1 - abs(u)) - (0.16 if j == notch else 0.0)) * ss(0.45, 1.0, t)
            h = lift[0] + (lift[1] - lift[0]) * t ** 1.5 + dome * (1 - u * u) ** 0.7 * (0.35 + 0.65 * sin(pi * min(1.0, 0.12 + 0.9 * t)))
            h += 0.35 * dome * max(0.0, 1 - 3 * abs(u)) - (R - sqrt(max(R * R - x * x, 1e-6)))
            row.append(pts[i] + side * x + n * h + tg * ext)
        rows.append(row); nn.append(n)
    def col(i, j, co):
        t, u = i / (nv - 1), -1 + 2 * j / (nu - 1)
        e = max(ss(0.45, 1.0, abs(u)), ss(0.7, 1.0, t), 0.5 * ss(0.2, 0.0, t))
        c = mix(base, CH_SHEEN, 0.55 * (1 - abs(u)) ** 2 * sin(pi * t))
        return mix(c, CH_RIM, 0.6 * e * (0.65 + 0.35 * jag[j]))
    vs = skin(b, rows, bone_, col, CHITIN, wrap=False)
    flat(b)
    loop = [(0, j) for j in range(nu)] + [(i, nu - 1) for i in range(1, nv)] + [(nv - 1, j) for j in range(nu - 2, -1, -1)] + [(i, 0) for i in range(nv - 2, 0, -1)]
    b.charts.append([2 * (ln + 2 * hw), thick, []])
    low = [b.vert(rows[i][j] - nn[i] * thick + (pts[i] - rows[i][j]) * 0.14, CH_D, bone_, i / (nv - 1)) for i, j in loop]
    s = 0.0
    for k in range(len(loop)):
        k1 = (k + 1) % len(loop)
        (i0, j0), (i1, j1) = loop[k], loop[k1]
        d = (rows[i1][j1] - rows[i0][j0]).length
        uv = ((s, thick), (s, 0), (s + d, 0), (s + d, thick))
        b.face((vs[i0][j0], low[k], low[k1], vs[i1][j1]), uv, CHITIN, uv)
        s += d
    flat(b)

# ------------------------------------------------------------------ model
def build_trunk(b):
    NU = 48
    zs = [0.0, 0.04, 0.10, 0.18, 0.28, 0.40, 0.52, 0.64, 0.76, 0.88, 1.00, 1.11, 1.21, 1.30, 1.38, 1.45, 1.51, ZT]
    rows = [[on(360 * j / NU, z) for j in range(NU)] for z in zs]
    def col(i, j, co):
        a, z = 2 * pi * j / NU, zs[i]
        rib = 0.5 + 0.5 * sin(5 * (a - 1.5 * z) + PH[0]) + 0.25 * sin(11 * a - 9 * z + PH[2])
        c = mix(TRK_D, mix(TRK, TRK_L, 0.7 * rib), 0.25 + 0.75 * rib)
        c = mix(c, MOSS, 0.5 * ss(0.75, 0.95, sin(a + 3.2 * z + PH[4])) * ss(0.15, 0.4, z) * ss(1.5, 1.1, z))     # a band of moss winds up
        return mix(c, TRK_D, 0.65 * ss(0.14, 0.0, z))
    top = skin(b, rows, 'trunk', col, WOOD)[-1]
    b.charts.append([0.1, 0.1, []])                  # a lid, so that the trunk is closed before the horns grow out of it
    pv = b.vert(axis(ZT + 0.05), mix(TRK_D, TRK, 0.5), 'trunk', 1.0)
    for j in range(NU):
        uv = ((0.02, 0.02), (0.06, 0.02), (0.04, 0.06))
        b.face((top[j], top[(j + 1) % NU], pv), uv, WOOD, uv)

def build_roots(b):
    """A fan of roots that leave the trunk, thin steadily, fork, and end in fine tips that curl before the footprint's edge."""
    rng = random.Random(21)
    def c(r, A): return min(r, lim(A))
    def sect(A): return 'rt%d' % (int(((A % 360) + 180 / NS) // (360 / NS)) % NS)
    def ap(r, A, z): return AP(c(r, A), A, z)
    def one(A, r0, reach):
        way = rng.choice((-1, 1))
        wig = rng.uniform(4, 8) * rng.choice((-1, 1))
        z0 = rng.uniform(0.34, 0.52)
        tip = c(reach, A + way * 8)
        cl = rng.uniform(7, 13)
        pts = [AP(0.40, A, z0), AP(0.56, A + way * 1 + wig * 0.6, z0 * 0.55), AP(0.70, A + way * 2 - wig * 0.7, 0.11 + r0 * 0.4),
               ap(0.70 + (tip - 0.70) * 0.4, A + way * 4 + wig, r0 * 0.75), ap(0.70 + (tip - 0.70) * 0.75, A + way * 6 - wig * 0.6, r0 * 0.4),
               ap(tip, A + way * 8, 0.02), ap(tip * 0.985, A + way * (8 + cl * 0.7), 0.03), ap(tip * 0.93, A + way * (8 + cl * 1.3), 0.06)]
        root(b, pts, r0, sect(A), rng.random(), moss=rng.choice((0.0, 0.0, 0.7)))
        for q in range(rng.choice((1, 2, 2))):       # forks on the ground
            f = -way * rng.uniform(15, 30) * (1 if q == 0 else -0.8)
            t2 = c(rng.uniform(0.74, 1.08), A + f)
            hook = (1 if f > 0 else -1) * rng.uniform(7, 13) * rng.choice((1, 1, -1))
            p0 = pts[2 + q]
            r_, A_ = hypot(p0.x, p0.y), atan2(p0.y, p0.x) / D
            fp = [p0, ap(r_ + (t2 - r_) * 0.35, A_ + (A + f - A_) * 0.45, r0 * 0.4), ap(r_ + (t2 - r_) * 0.7, A_ + (A + f - A_) * 0.8, 0.03),
                  ap(t2, A + f, 0.016), ap(t2 * 0.95, A + f + hook, 0.045)]
            root(b, fp, r0 * rng.uniform(0.5, 0.66), sect(A), rng.random(), n=6)
    N = 10
    for i in range(N):
        one(i * 360 / N + rng.uniform(-9, 9), rng.uniform(0.09, 0.105) if i % 2 else rng.uniform(0.07, 0.085), rng.uniform(0.95, 1.2) if i % 2 else rng.uniform(0.80, 1.0))
    N = 8
    for i in range(N):                               # thin ones between them
        A = (i + 0.5) * 360 / N + rng.uniform(-10, 10)
        way = rng.choice((-1, 1))
        tip = c(rng.uniform(0.72, 0.95), A + way * 8)
        root(b, [AP(0.52, A, 0.20), ap(0.66, A + way * 4, 0.09), ap(0.66 + (tip - 0.66) * 0.6, A - way * 2, 0.035), ap(tip, A + way * 8, 0.016),
                 ap(tip * 0.95, A + way * 18, 0.04)], rng.uniform(0.04, 0.055), sect(A), rng.random(), n=6)

def build_vines(b):
    """Thick vines that wind up the trunk between the sacs, as the wound stems of the artwork."""
    rng = random.Random(5)
    for A0, turn, r0 in VINES:
        pts = []
        for q in range(13):
            t = q / 12
            z = 0.16 + 1.26 * t
            A = A0 + turn * t + 6 * sin(7 * t + A0)
            for kind, As, zs, r, lng, tilt in SACS:      # step aside from sacs
                d = (on(A, z) - on(As, zs)).length
                R = 1.5 * r * max(lng, 1.0) + r0
                if d < R:
                    A += (1 if adiff(A, As) > 0 else -1) * (R - d) / (lin(TR, z) * D) * 0.9
            pts.append(on(A, z, -r0 * 0.25))
        tone = rng.random()
        def col(t, th, co, tone=tone):
            lit = ss(-0.2, 0.9, sin(th)) * (0.6 + 0.4 * sin(31 * t + tone * 40))
            return mix(mix(TRK_D, TRK, 0.2 + 0.5 * tone), mix(TRK, TRK_L, 0.5 + 0.5 * tone), lit)
        b.tube(pts, [r0 * (1.15 - 0.45 * q / 12) * (1 + 0.1 * sin(3 * q + A0)) for q in range(13)], 'trunk', col, n=6, k=26, capk=0.5, mat=WOOD)

def build_horn(b, spec, bone_, th0, allround, seed):
    """A curling horn clad in overlapping chitin segments on the side th0(u) (radians round the horn, u along it),
    with a ringed brown belly on the other side and a bare brown tip."""
    path, radii, nseg = spec
    rng = random.Random(seed)
    us, fs = [], []
    for s in range(nseg):
        for q, f in ((0.04, 1.0), (0.55, 1.13), (0.96, 1.30)):
            us.append((s + q) / nseg * 0.9); fs.append(f)
    us += [0.95, 1.0]; fs += [1.0, 1.0]
    K = 81
    fine, finer = cr(path, K), cr([(r, r) for r in radii], K)
    def at(lst, u):
        x = u * (K - 1); i = min(int(x), K - 2)
        return lst[i].lerp(lst[i + 1], x - i)
    pts, rr = [at(fine, u) for u in us], [at(finer, u)[0] for u in us]
    m = len(us)
    tones = [(mix(mix(CH_D, CH, 0.3 + 0.5 * rng.random()), CH_TEAL if rng.random() < 0.6 else CH_VIO, rng.uniform(0.1, 0.4))) for _ in range(nseg + 1)]
    def pl(i, th):
        if us[i] > 0.91:
            return 0.0
        return ss(-0.85, -0.6, cos(th - th0(us[i]))) if allround else ss(-0.35, -0.05, cos(th - th0(us[i])))
    def idx(t): return min(m - 1, int(round(t * (m - 1))))
    def mod(t, th):
        i = idx(t); p = pl(i, th)
        return 1 + (fs[i] - 1) * p - 0.05 * (1 - p) + 0.02 * sin(5 * th + i)
    def col(t, th, co):
        i = idx(t); p = pl(i, th); u = us[i]
        belly = mix(HORN_D, mix(HORN, HORN_L, ss(0.6, 1.0, u)), 0.55 + 0.45 * sin(70 * u))
        belly = mix(mix(TRK_D, TRK, 0.6), belly, ss(0.0, 0.15, u))
        if i >= m - 2 or p <= 0:
            return belly
        ph = i % 3
        c = mix(tones[i // 3], CH_SHEEN, 0.3 * (ph == 1) * ss(0.3, 1.0, cos(th - th0(u))))
        c = mix(c, CH_D, 0.8 * (ph == 0))
        c = mix(c, CH_RIM, (0.5 if ph == 2 else 0.0) + 0.4 * (1 - ss(0.0, 0.5, p)))
        return mix(belly, c, ss(0.0, 0.4, p))
    def mat(t, th):
        return CHITIN if pl(idx(t), th) > 0.5 else HORNM
    b.tube(pts, rr, bone_, col, n=12, up=YA, capk=1.6, mat=mat, mod=mod)
    flat(b)

def build_plates(b):
    rng = random.Random(31)
    for k in range(NBAND - 1, -1, -1):               # the band: each plate overlaps the next one down
        s0 = k * BAND_STEP
        f = [s0 + BAND_LEN * q / 4 for q in range(5)]
        az = [band_at(min(s, BAND_S[-1][0])) for s in f]
        hw = PW * rng.uniform(0.115, 0.14) * (0.8 if k == 0 else 1.0)
        plate(b, [onS(A, z, 0.012 * (NBAND - k) % 0.03) for A, z in az], [nrmS(A, z) for A, z in az], hw, 'pl_b%d' % min(NBG - 1, k * NBG // NBAND), rng,
              R=1.2, dome=0.036, lift=(0.012, 0.05))
    A, lst = STRIP
    for k in range(len(lst) - 1, -1, -1):            # the strip down the front
        z1, z0 = lst[k]
        zz = [z1 + (z0 - z1) * q / 3 for q in range(4)]
        plate(b, [onS(A + 2 * q, z, 0.01) for q, z in enumerate(zz)], [nrmS(A, z) for z in zz], PW * (0.135 - 0.012 * k), 'pl_strip', rng,
              R=0.42, dome=0.03, lift=(0.012, 0.04), point=k == len(lst) - 1)
    for ti, (A, path, ws) in enumerate(TAILS):       # tails running out over the roots
        n = len(ws)
        K = 3 * n + 1
        ctl = cr([V((r, z)) for r, z in path], K)
        for k in range(n - 1, -1, -1):
            i0, i1 = 3 * k, min(3 * k + 4, K - 1)
            seg = [ctl[i0 + (i1 - i0) * q // 3] for q in range(4)]
            pts = [AP(p[0], A + 1.5 * (i0 + q), p[1] + 0.02) for q, p in enumerate(seg)]
            nr = []
            for q in range(4):
                tg = (pts[min(q + 1, 3)] - pts[max(q - 1, 0)]).normalized()
                nv_ = tng(A * D).cross(tg)
                nr.append(nv_ if nv_.dot(rad(A * D) + Z) > 0 else -nv_)
            plate(b, pts, nr, PW * ws[k], 'pl_t%d' % ti, rng, R=0.36, dome=0.04, lift=(0.015, 0.05), point=k == n - 1, thick=0.04)

def build_sacs(b):
    """Glowing sacs sunk into wooden lips: flattened, dark at the rim, bright in the core, a pale highlight."""
    for i, (kind, A, z, r, lng, tilt) in enumerate(SACS):
        dk, md, lt = (AMB_D, AMB_M, AMB_L) if kind == 'a' else (SAC_D, SAC_M, SAC_L)
        n, c = nrm(A, z), on(A, z, 0.0)
        up = (Z - n * n.z).normalized()
        ax = (up * cos(tilt * D) + n.cross(up) * sin(tilt * D)).normalized()
        big = r > 0.06
        b.blob(c - n * r * 0.12, ax * r * lng * 1.42, r * 1.38, r * 0.62, 'sac%d' % i,          # the wooden lips, pointed at both ends
               lambda t, th, co: mix(TRK_D, mix(TRK, TRK_L, 0.45), ss(0.2, 0.9, sin(th)) * ss(0.0, 0.3, sin(pi * t))), up=n, n=10 if big else 8, k=8 if big else 6, mat=WOOD, e=1.7)
        c2 = c + n * r * 0.20
        hi = (n + up * 0.6 - n.cross(up) * 0.45).normalized()
        def col(t, th, co, c2=c2, hi=hi, i=i, dk=dk, md=md, lt=lt):
            core = sin(pi * t) * max(0.0, sin(th))
            c_ = mix(mix(TRK_D, dk, 0.7), dk, ss(0.0, 0.35, core))
            c_ = mix(c_, md, ss(0.35, 0.85, core) * (0.85 + 0.15 * sin(3 * th + i)))
            c_ = mix(c_, lt, 0.6 * ss(0.8, 1.0, core))
            return mix(c_, lt, 0.9 * ss(0.93, 0.985, (co - c2).normalized().dot(hi)))
        b.blob(c2, ax * r * lng, r, r * 0.5, 'sac%d' % i, col, up=n, n=12 if big else 8, k=9 if big else 6, mat=AMBERM if kind == 'a' else SAC)
    for i, (A, z, ln) in enumerate(DRIPS):           # a few slime runs: tapered, bent with the trunk
        w = 0.016
        pts = [on(A + 5 * t * t, z - ln * t / HS, 0.012) for t in (0.0, 0.3, 0.65, 0.9, 1.0)]
        b.tube(pts, [w * 1.3, w * 0.7, w * 0.5, w * 0.95, w * 0.3], 'drips', lambda t, th, co: mix(SLIME_D, SLIME_L, 0.3 + 0.7 * t), n=5, k=8, capk=0.8, mat=SLIMEM)

def thorn(b, p0, nn, out, side, ln, r, lean, bone_):
    """A thorn that leaves the surface and turns upward, leaning sideways, never straight out."""
    p1 = p0 + nn * (0.05 + ln * 0.16) + Z * ln * 0.20
    p2 = p1 + (nn * 0.30 + Z * 0.9 + side * lean * 0.5).normalized() * ln * 0.42
    p3 = p2 + (Z + out * 0.12 + side * lean).normalized() * ln * 0.42
    col = lambda t, th, co: mix(mix(TRK_D, TRK, 0.6), mix(HORN_D, HORN_L, ss(0.2, 0.9, t) * (0.7 + 0.3 * sin(26 * t))), ss(0.05, 0.4, t))
    b.tube([p0, p1, p2, p3], [(r * 1.35, r * 1.1), (r * 1.1, r * 0.9), (r * 0.62, r * 0.55), r * 0.06], bone_, col, n=7, k=8, up=nn, capk=1.5, mat=HORNM)

def build_thorns(b):
    for i, (A, z, ln, r, lean) in enumerate(THORNS):
        thorn(b, on(A, z, -0.05), nrm(A, z), rad(A * D), tng(A * D), ln * 1.2, r, lean, 'thorn%d' % i)
    for i, (p, d, ln, r) in enumerate(SPIKES):
        d = V(d).normalized()
        out = V((d.x, d.y, 0)).normalized()
        thorn(b, V(p) - Z * 0.06, d, out, Z.cross(out), ln, r, 0.1 * (1 if i % 2 else -1), 'spike%d' % i)

def build_grubs(b):
    """Pale segmented grubs lying between the roots."""
    for i, (A, r, ln) in enumerate(GRUBS):
        c, t_ = AP(r, A, 0.0), tng(A * D) * (1 if i % 2 else -1)
        o = rad(A * D)
        w = ln * 0.27
        pts = [c + t_ * ln * (q - 0.5) + o * ln * 0.25 * (q - 0.5) ** 2 * 4 * (1 if i % 2 else -1) + Z * w * (0.9 + 0.25 * sin(pi * q)) for q in (0.0, 0.25, 0.5, 0.75, 1.0)]
        def col(t, th, co, i=i):
            ring = ss(0.5, 0.95, sin(t * pi * 7) ** 2)
            c_ = mix(GRUB_D, mix(GRUB, L(0.55, 0.52, 0.30), ss(0.0, 1.0, sin(th))), 0.35 + 0.65 * ring)
            return mix(c_, GRUB_D, 0.7 * ss(0.85, 1.0, t))
        b.tube(pts, [w * 0.55, w * 0.95, w, w * 0.85, w * 0.5], 'grub%d' % i, col, n=7, k=15, capk=0.7, mat=WOOD,
               mod=lambda t, th: 1 + 0.13 * ss(0.5, 0.95, sin(t * pi * 7) ** 2))

def build_bracts(b):
    """Grey-green leaf-like bracts low at the back of the trunk."""
    for i, (A, ln) in enumerate(BRACTS):
        way = 1 if i % 2 else -1
        pts = [AP(0.44, A, 0.36), AP(0.44 + ln * 0.45, A + way * 5, 0.42), AP(0.44 + ln * 0.85, A + way * 12, 0.37), AP(0.44 + ln, A + way * 22, 0.28)]
        b.tube(pts, [(0.05, 0.012), (0.085, 0.012), (0.06, 0.010), (0.008, 0.006)], 'rt%d' % (int(((A % 360) + 180 / NS) // (360 / NS)) % NS),
               lambda t, th, co: mix(BRACT, BRACT_L, abs(cos(th)) ** 3 * 0.8 + 0.2 * t), n=6, k=8, up=Z, bend=0.25, capk=1.5, mat=WOOD)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, inside the footprint, above ground
        w = TURN @ V(co)
        if w.z < 0.7:
            w = V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), w.z))
        return vert(V((w.x, w.y, max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_trunk(b)
    build_roots(b)
    build_vines(b)
    build_bracts(b)
    build_sacs(b)
    build_thorns(b)
    build_grubs(b)
    build_horn(b, ARM_R, 'armR', lambda u: -pi * ss(0.10, 0.42, u), False, 3)
    build_horn(b, ARM_L, 'armL', lambda u: pi + pi * ss(0.10, 0.42, u), False, 4)
    build_horn(b, MID, 'horn', lambda u: pi, True, 5)
    build_plates(b)

# ------------------------------------------------------------------ clips
RTN = ['rt%d' % i for i in range(NS)]
SACN, THORNN, SPIKEN, GRUBN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in (('sac', SACS), ('thorn', THORNS), ('spike', SPIKES), ('grub', GRUBS)))
HORNN = ['armR', 'armL', 'horn']
MOVED = HORNN + THORNN + SPIKEN + GRUBN
SCALED = ['trunk', 'drips'] + HORNN + RTN + PLN + SACN + THORNN + SPIKEN + GRUBN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def sway(a): return TURN @ Ry(a * D) @ TURN.inverted()   # a rotation in the artwork's picture plane

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['trunk'] = (1 + 0.010 * br, 1 + 0.008 * br, 1 + 0.010 * br)                 # breathing; everything on the trunk rides along
    fk['armR'] = (sway(1.5 * sin(w - 0.6)), (0, 0, 0))                             # the arms open and close a little, the middle horn nods
    fk['armL'] = (sway(-1.5 * sin(w - 0.9)), (0, 0, 0))
    fk['horn'] = (sway(1.4 * sin(w - 1.5)), (0, 0, 0))
    for k, n in enumerate(SACN):                                                   # a wave of light climbs the trunk
        sc[n] = uni(1 + (0.07 if SACS[k][0] == 'a' else 0.11) * sin(w - 3.5 * SACS[k][2] + 0.7 * k))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.008 * sin(w + 0.9 * k + 0.5))
    for k, n in enumerate(THORNN + SPIKEN):                                        # short twitches, each thorn at its own moment
        tw = max(0.0, sin(w - 0.8 * k)) ** 8
        fk[n] = (Rx(3 * D * tw * (1 if k % 2 else -1)) @ Ry(2 * D * tw), (0, 0, 0))
    for k, n in enumerate(GRUBN):                                                  # the grubs squirm
        fk[n] = (Rz(5 * D * sin(2 * w + 1.7 * k)), (0, 0, 0))
        s = 1 + 0.07 * sin(2 * w + 1.7 * k + 1.2)
        sc[n] = (1 / s, s, 1 / s)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(RTN):                                                    # roots creep outward from the stump
        t0 = 1.2 * ((k * 3) % NS)
        ln = curve([(t0, 0.04, 's'), (t0 + 20, 1.03, 'o'), (t0 + 24, 1.0, 's')], f)
        th = curve([(t0, 0.30, 's'), (t0 + 22, 1.0, 'o')], f)
        sc[n] = (th, ln, th)
    sy = curve([(0, 0.20, 's'), (4, 0.22, 's'), (32, 1.05, 's'), (38, 1.0, 's')], f)   # the trunk rises out of a low stump
    sxz = curve([(0, 0.86, 's'), (30, 1.03, 's'), (38, 1.0, 's')], f)
    sc['trunk'] = (sxz, sy, sxz)
    for k, n in enumerate(HORNN):                                                  # the horns push out of its top
        t0 = 26 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 17, 0.05, 1.05))
    for k, n in enumerate(PLN):                                                    # the plates slide out, group by group
        t0 = 36 + 2.2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 13, 0.35, 1.04))
    for k, n in enumerate(THORNN + SPIKEN):
        t0 = 46 + 1.3 * ((k * 4) % 9)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.12))
    for k, n in enumerate(SACN):                                                   # the sacs swell and light, from the foot upward
        t0 = 48 + 9 * SACS[k][2] + 0.3 * (k % 5)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    sc['drips'] = OFF if f < 56 else uni(grow(f, 56, 10, 0.3, 1.0))                # slime runs last
    for k, n in enumerate(GRUBN):                                                  # the grubs come last
        t0 = 58 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 7, 0.05, 1.1))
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

# ------------------------------------------------------------------ the bake: bring painted chitin back to the artwork's darkness, keeping its hue
CHITIN_TINT = 0.78                     # value factor for the painted chitin (1 = as painted); hue and saturation are kept
_bake_atlas = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    if CHITIN_TINT == 1.0:
        return
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    img = Image.open(path)
    w, h = img.size
    mask = Image.new('L', (w, h), 0)
    draw = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            draw.polygon([(uv[i].uv.x * w, (1 - uv[i].uv.y) * h) for i in p.loop_indices], fill=255, outline=255)
    rgb = img.convert('RGB')
    dark = rgb.point(lambda v: int(v * CHITIN_TINT))
    out = Image.composite(dark, rgb, mask)
    if img.mode == 'RGBA':
        out.putalpha(img.getchannel('A'))
    out.save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('Add no parts: no extra plates, no extra sacs, no extra horns, no extra roots, no leaves. The chitin plates are dark (deep slate with a '
        'dark teal or dark violet sheen and worn brown edges), as dark as the darkest plates of the reference artwork, and must stay dark: '
        'never pale, grey or light blue. The orange amber sacs, the small green sacs and the slime runs glow exactly as rendered: keep their '
        'shapes, positions and colours and paint nothing over them. Keep every root, plate, thorn, sac, grub and horn exactly where the '
        'render shows it, and keep the outline of the render exactly.')
UNIT = dict(
    slug='apex_spire_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/apex_spire_dome_idle.png',
    describe='a colossal living spire grown by an insect-and-forest swarm, in which its heaviest flying creatures mature: an upright twisted trunk of olive-brown wood, like thick stems and vines wound round each other, standing in a fan of twisting roots that thin to fine curling tips; at the top the trunk splits into two heavy arms that sweep outward and curl up and inward as horns clad in overlapping dark chitin segments with a ringed brown underside, and a third horn clad all round in dark chitin segments hooks over the middle; a band of large overlapping dark chitin plates winds round the trunk and runs down its front, and tails of overlapping chitin plates run down over the roots to points on the ground; big glowing orange amber sacs and small glowing green sacs sit sunk in eye-shaped wooden lips; brown thorns stand up on the trunk and shoulders; pale segmented grubs lie between the roots',
    paint_style='hand-painted organic fantasy creature-hive look: dark olive-brown bark with deep twisting grain, lighter worn ridges and dark grooves between the wound stems, patches of green moss; olive-brown fibrous roots with fine rootlets and moss; dark slate chitin plates with a dark teal and dark violet iridescent sheen, pits, and worn brown edges with dark outlines; ringed brown horn undersides and thorns; pale olive ringed grubs; a few wet yellow-green slime runs. Rich dark colours and strong contrast with deep shadow under the plates and between the roots. Matte wood and moss, slightly glossy chitin, wet gloss only on slime and sacs. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    frame=((0, 0, 1.05), 2.3),
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
