"""Spore Spire Dome (sylvan_swarm anti-air defence, footprint 2 x 2 cells = 2 x 2 m, about 2.1 m tall): a fat,
lobed, olive green fungus cap on a fluted woody stalk that stands in a skirt of thick roots. The cap is dotted with
glowing amber spore pores; its rim carries a band of dark chitin slabs with glowing green sacs between them, stacks
of overlapping chitin scales climb the cap and lie on the foot of the stalk, curved horns with chitin cuffs stand
on the shoulder, ribbed grubs lie between the roots and a puckered mouth at the very top spits the spores.
Run: ../../kit/unit.sh buildings/spore_spire_dome stills clip=Idle clip=Construct

One weapon: the marker bone `fx_muzzle` sits in the mouth at the top of the cap and points straight up.
Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right) and turned 30 degrees about the vertical by the builder, so that the game camera sees the big
scale stack at the front left as the artwork does. The flanks differ, hence the added 'left' paint view.
Idle: the cap breathes, the pores pulse in a wave that climbs to the mouth, the mouth puckers, sacs pulse, horns
twitch, grubs squirm, drips stretch.
Construct: a low stump; roots creep out, the stalk rises, the cap swells on top of it, scales slide out of the cap,
sacs swell and light, the horns and the mouth grow last. The pores open while the cap is still small."""
import sys, os, random
from math import exp, hypot
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
CAP = L(0.40, 0.43, 0.15); CAP_L = L(0.55, 0.56, 0.23); CAP_D = L(0.17, 0.21, 0.07); GILL = L(0.36, 0.27, 0.16)
STK = L(0.34, 0.34, 0.15); STK_L = L(0.50, 0.48, 0.23); STK_D = L(0.14, 0.13, 0.06)
ROOT = L(0.34, 0.31, 0.14); ROOT_L = L(0.48, 0.45, 0.22); ROOT_D = L(0.14, 0.12, 0.06)
CH = L(0.31, 0.13, 0.20); CH_D = L(0.10, 0.05, 0.09); CH_TEAL = L(0.07, 0.26, 0.23); CH_RIM = L(0.44, 0.26, 0.17)
HORN = L(0.62, 0.50, 0.30); HORN_D = L(0.26, 0.16, 0.09)
GRUB = L(0.50, 0.47, 0.25); GRUB_D = L(0.20, 0.17, 0.08)
SAC_D = L(0.03, 0.22, 0.04); SAC_M = L(0.18, 0.64, 0.12); SAC_L = L(0.62, 0.96, 0.40)
AMB_D = L(0.36, 0.13, 0.02); AMB_M = L(0.90, 0.46, 0.05); AMB_L = L(1.0, 0.78, 0.26)
SLIME_D = L(0.28, 0.40, 0.06); SLIME_L = L(0.60, 0.70, 0.14)
WOOD, CHITIN, HORNM, SAC, AMBERM, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.90, coat=0.0),
    dict(name='Chitin', rough=0.80, coat=0.0),
    dict(name='Horn', rough=0.6, coat=0.1),
    dict(name='Sac', emit=0.35, rough=0.18, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Amber', emit=0.32, rough=0.25, coat=0.6, paint=False),     # the spore pores
    dict(name='Slime', emit=0.08, rough=0.08, coat=1.0, paint=False),
]
D = pi / 180
TURN = Rz(30 * D)                      # artwork frame -> world
LIM = 1.0                              # half the footprint
RC = 0.86                              # the cap's radius
ZC = 0.90                              # where the cap sits on the stalk
ZTOP = 1.96

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def AP(r, A, z): return P(r, A * D, z)

def lin(keys, x):
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * ss(x0, x1, x) if x > x0 else y0
    return keys[-1][1]

def noise(seed, ks, amp):
    """A smooth periodic bump function of the angle, repeatable."""
    r = random.Random(seed)
    terms = [(k, r.uniform(0, 2 * pi), amp * r.uniform(0.6, 1.0)) for k in ks]
    return lambda a: sum(m * sin(k * a + p) for k, p, m in terms) / sqrt(len(terms))

N_R, N_Z = noise(11, (2, 3, 5), 0.030), noise(12, (2, 3, 4, 7), 0.035)
PH = [random.Random(14).uniform(0, 2 * pi) for _ in range(8)]

def sq(a):
    """How far the footprint square reaches at artwork angle a, relative to its half width (1 .. 1.41)."""
    w = a + 30 * D
    return 1 / max(abs(cos(w)), abs(sin(w)))

# ------------------------------------------------------------------ the cap's surface
NP = 11          # control points of the cross-section: 0 at the stalk, 3 rim, 10 crown

def prof(a):
    """The cap's cross-section [(radius, height)] at artwork angle a: from the stalk out along the underside, round
    the rim and up over the dome to the crown."""
    R, w = RC + N_R(a), N_Z(a)
    return [(0.38, 0.93), (0.64, 0.86 + 0.4 * w), (R - 0.06, 0.87 + w), (R, 1.00 + w), (R + 0.005, 1.20 + 0.5 * w), (0.95 * R, 1.40),
            (0.85 * R, 1.59), (0.70 * R, 1.75), (0.50 * R, 1.87), (0.27 * R, 1.94), (0.06, ZTOP)]

def lobe(a):
    """0 in the grooves between the cap's nine lobes, 1 on their crests."""
    return abs(sin(4.5 * a + 0.35 * sin(2 * a + PH[0]))) ** 0.6

def surf(a, s):
    """The point of the cap's surface at artwork angle a (radians) and s = 0 .. 1 along the cross-section."""
    pts = prof(a)
    u = max(0.0, min(1.0, s)) * (NP - 1)
    j = min(int(u), NP - 2)
    t = u - j
    p0, p1, p2, p3 = (V(pts[max(j - 1, 0)]), V(pts[j]), V(pts[j + 1]), V(pts[min(j + 2, NP - 1)]))
    q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    dome = ss(0.22, 0.42, s)
    d = (0.040 * lobe(a) - 0.024) * dome * (0.35 + 0.65 * ss(1.0, 0.75, s))
    d += (0.022 * sin(5 * a + PH[1]) * sin(7 * s + PH[2]) + 0.012 * sin(11 * a + PH[3]) * sin(13 * s + PH[4])) * ss(0.12, 0.3, s) * ss(1.0, 0.85, s)
    return P(max(q.x + d, 0.03), a, q.y + 0.5 * d * dome)

def nrm(a, s):
    """The outward normal of the cap's surface."""
    e = 2e-3
    return (surf(a + e, s) - surf(a - e, s)).cross(surf(a, min(s + e, 1)) - surf(a, max(s - e, 0))).normalized()

def mer(a, s):
    """The direction up the cap along its surface."""
    e = 2e-3
    return (surf(a, min(s + e, 1)) - surf(a, max(s - e, 0))).normalized()

def on(A, s, off=0.0):
    """A point `off` above the cap's surface at artwork angle A (degrees)."""
    return surf(A * D, s) + nrm(A * D, s) * off

# ------------------------------------------------------------------ the stalk's surface
SR = [(0.0, 0.60), (0.10, 0.52), (0.25, 0.42), (0.45, 0.345), (0.62, 0.33), (0.78, 0.37), (0.96, 0.47)]

def rst(a, z):
    return lin(SR, z) * (1 + 0.13 * sin(7 * a + PH[5]) * ss(0.55, 0.0, z) + 0.05 * sin(3 * a + 5 * z + PH[6])) + 0.018 * sin(9 * a + 11 * z)

def spt(A, z, off=0.0):
    """A point `off` outside the stalk's surface at artwork angle A (degrees) and height z."""
    return P(rst(A * D, z) + off, A * D, z)

# ------------------------------------------------------------------ where things sit (artwork angles in degrees)
# chitin on the cap: group -> [(angle, s of the upper end, s of the lower end, half width)]
STACKS = dict(
    big=[(232, 0.36, 0.13, 0.26), (231, 0.47, 0.30, 0.245), (234, 0.57, 0.42, 0.20), (232, 0.66, 0.53, 0.15)],
    right=[(318, 0.40, 0.15, 0.19), (320, 0.50, 0.36, 0.15)],
    top=[(30, 0.81, 0.66, 0.125), (50, 0.75, 0.62, 0.10), (11, 0.73, 0.60, 0.09)],
    back=[(100, 0.42, 0.16, 0.18), (102, 0.54, 0.38, 0.14)],
    left=[(166, 0.44, 0.17, 0.16), (164, 0.53, 0.40, 0.115)],
)
RIM = [181, 197, 268, 284, 358, 17, 37, 58, 80, 121, 146]      # the slabs of the rim band
SACS = [(211, 0.335, 0.058), (205, 0.385, 0.030), (253, 0.300, 0.068), (258, 0.365, 0.036), (247, 0.385, 0.026), (298, 0.290, 0.066),
        (291, 0.345, 0.034), (305, 0.340, 0.028), (338, 0.300, 0.052), (345, 0.350, 0.030), (69, 0.345, 0.050), (134, 0.300, 0.058),
        (127, 0.350, 0.030), (27, 0.370, 0.034), (189, 0.385, 0.030), (275, 0.375, 0.030)]
# (angle, s, length, radius, sideways lean)
HORNS = [(150, 0.60, 0.48, 0.080, 0.2), (317, 0.585, 0.46, 0.078, -0.15), (22, 0.60, 0.38, 0.066, 0.1), (62, 0.68, 0.33, 0.058, -0.2),
         (96, 0.63, 0.40, 0.068, 0.15), (201, 0.49, 0.30, 0.056, -0.1), (352, 0.47, 0.32, 0.058, 0.2), (124, 0.71, 0.28, 0.050, 0.1)]
THORNS = [(8, 0.385, 0.15), (47, 0.39, 0.13), (171, 0.39, 0.15), (190, 0.43, 0.12), (341, 0.40, 0.14), (90, 0.36, 0.12), (112, 0.39, 0.14),
          (140, 0.39, 0.12), (275, 0.39, 0.10)]
BASE = [(238, 0.15, 0.7), (302, 0.17, 0.5), (72, 0.15, 0.6), (152, 0.14, 0.8)]      # scale stacks on the foot: (angle, half width, tone)
GRUBS = [(207, 0.115), (266, 0.105), (336, 0.12), (30, 0.10), (112, 0.115)]         # (angle, radius)
SLITS = [(252, 0.66, 0.050), (312, 0.50, 0.060), (318, 0.34, 0.045), (115, 0.56, 0.055), (185, 0.50, 0.045), (40, 0.60, 0.05)]
DRIPS = [(246, 0.20, 0.022), (301, 0.24, 0.026), (341, 0.15, 0.018), (125, 0.18, 0.022), (65, 0.22, 0.02), (195, 0.13, 0.018)]

def adiff(a, b):
    return abs((a - b + 180) % 360 - 180)

def free(A, s, r):
    """Whether a pore of radius r at (A, s) keeps clear of the plates, sacs and horns."""
    m = D * surf(A * D, s).xy.length                 # metres per degree
    for g in STACKS.values():
        for a, s0, s1, w in g:
            if s1 - 0.03 < s < s0 + 0.03 and adiff(A, a) * m < w + r + 0.02:
                return False
    for a, s_, ln, hr, _ in HORNS:
        if adiff(A, a) * m < hr + r + 0.05 and -0.14 < s - s_ < 0.07:
            return False
    return all(hypot(adiff(A, a) * m, (s - s_) * 2.2) > r + r_ + 0.03 for a, s_, r_ in SACS)

def make_pores():
    rng, out = random.Random(51), []
    for s, cnt, a0 in ((0.455, 10, 14), (0.555, 9, 3), (0.655, 8, 24), (0.75, 6, 8), (0.84, 5, 40)):
        for i in range(cnt):
            A, s_, r = (a0 + 360 * i / cnt + rng.uniform(-9, 9)) % 360, s + rng.uniform(-0.025, 0.025), rng.choice((0.034, 0.045, 0.055, 0.07))
            if free(A, s_, r):
                out.append((A, s_, r))
    return out

PORES = make_pores()

def sector(A):
    return int(((A % 360) + 22.5) // 45) % 8

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('stalk', (0, 0, 0), (0, 0, 0.3), 'root')
abone('cap', (0, 0, ZC), (0, 0, ZC + 0.3), 'root')
abone('mouth', (0, 0, ZTOP - 0.04), (0, 0, ZTOP + 0.06), 'cap')
bone('fx_muzzle', (0, 0, ZTOP + 0.03), (0, 0, ZTOP + 0.13), 'cap')
abone('slits', (0, 0, 0.5), (0, 0, 0.7), 'root')
abone('pl_base', (0, 0, 0.12), (0, 0, 0.32), 'root')
for i in range(8):
    abone('rt%d' % i, AP(0.30, 45 * i, 0.10), AP(0.50, 45 * i, 0.10), 'root')
for i, (A, r) in enumerate(GRUBS):
    abone('grub%d' % i, AP(0.46, A, 0.08), AP(0.66, A, 0.08), 'root')
abone('pl_rim', (0, 0, 1.0), (0, 0, 1.2), 'cap')
for g, lst in STACKS.items():
    h = on(lst[0][0], (lst[0][1] + lst[0][2]) / 2, -0.2)
    abone('pl_' + g, h, h + rad(lst[0][0] * D) * 0.2, 'cap')
for i, (A, s, r) in enumerate(PORES):
    abone('pore%d' % i, on(A, s, -0.4 * r), on(A, s, 0.1), 'cap')
for i, (A, s, r) in enumerate(SACS):
    abone('sac%d' % i, on(A, s, -0.4 * r), on(A, s, 1.2 * r), 'cap')
for i, h in enumerate(HORNS):
    abone('horn%d' % i, on(h[0], h[1], -0.03), on(h[0], h[1], 0.17), 'cap')
for i, (A, ln, r) in enumerate(DRIPS):
    abone('drip%d' % i, on(A, 0.2, 0.0), on(A, 0.2, 0.0) - Z * 0.1, 'cap')

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def skin(b, rows, bone_, colf, mat=0, closed=True):
    """A quad grid through rows[i][j]; colf(i, j, position). closed joins the last column to the first."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + sum((rows[i][j] - rows[i - 1][j]).length for j in range(0, n, 4)) / len(range(0, n, 4)))
    W = max(sum((r[(j + 1) % n] - r[j]).length for j in range(n if closed else n - 1)) for r in rows)
    b.charts.append([W, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    cols = n if closed else n - 1
    for i in range(m - 1):
        for j in range(cols):
            uv = ((j / cols * W, per[i]), ((j + 1) / cols * W, per[i]), ((j + 1) / cols * W, per[i + 1]), (j / cols * W, per[i + 1]))
            b.face((vs[i][j], vs[i][(j + 1) % n], vs[i + 1][(j + 1) % n], vs[i + 1][j]), uv, mat, uv)
    return vs

def lid(b, ring, bone_, color):
    """Closes the open end of a skin with a fan."""
    c = V((0, 0, 0))
    for v in ring:
        c += v.co
    c = TURN.inverted() @ (c / len(ring))             # b.vert turns it back
    b.charts.append([0.05, 0.05, []])
    pv = b.vert(c, color, bone_, 1.0)
    n = len(ring)
    for j in range(n):
        uv = ((0.02, 0.02), (0.03, 0.02), (0.025, 0.03))
        b.face((ring[j], ring[(j + 1) % n], pv), uv, WOOD, uv)

def root(b, pts, r0, r1, bone_, tone, n=7):
    """A tapering root through pts that holds its thickness until late."""
    m = len(pts)
    rr = [(r1 + (r0 - r1) * (1 - (i / (m - 1)) ** 2.4)) * (1 + 0.13 * sin(5.1 * i + tone * 9)) for i in range(m)]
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

LEAF = (0.60, 1.0, 0.96, 0.70, 0.16)       # a scale: blunt above, pointed below
BLOCK = (0.74, 1.0, 1.0, 0.96, 0.70)

def plate(b, A, s0, s1, w, bone_, tone, teal, shape=LEAF, thick=0.022, lift=0.012, lift_lo=0.0, skew=0.0):
    """A chitin slab lying on the cap at angle A from s0 (its upper end) down to s1; lift_lo stands its lower end off."""
    k = len(shape)
    pts = [on(A + skew * (0.5 - i / (k - 1)), s0 + (s1 - s0) * i / (k - 1), lift + thick * 0.7 + lift_lo * (i / (k - 1)) ** 1.5) for i in range(k)]
    slab(b, pts, nrm(A * D, (s0 + s1) / 2), w, shape, thick, bone_, tone, teal)

# ------------------------------------------------------------------ model
def build_stalk(b):
    NU, zs = 40, [0.0, 0.05, 0.12, 0.20, 0.30, 0.40, 0.50, 0.60, 0.70, 0.80, 0.88, 0.96]
    rows = [[P(rst(2 * pi * j / NU, z), 2 * pi * j / NU, z) for j in range(NU)] for z in zs]
    def col(i, j, co):
        a, z = 2 * pi * j / NU, zs[i]
        rib = 0.5 + 0.5 * sin(7 * a + PH[5]) * ss(0.7, 0.0, z) + 0.3 * sin(13 * a + 3 * z)
        c = mix(STK_D, mix(STK, STK_L, 0.6 * rib), 0.35 + 0.65 * rib)
        return mix(mix(c, STK_D, 0.6 * ss(0.15, 0.0, z)), STK_D, 0.7 * ss(0.72, 0.92, z))    # dark at the ground and under the cap
    lid(b, skin(b, rows, 'stalk', col, WOOD)[-1], 'stalk', STK_D)

def build_cap(b):
    NU, NV = 64, 22
    svals = [i / (NV - 1) for i in range(NV)]
    rows = [[surf(2 * pi * j / NU, s) for j in range(NU)] for s in svals]
    def col(i, j, co):
        a, s = 2 * pi * j / NU, svals[i]
        if s < 0.24:                                 # the underside: dark gills
            return mix(STK_D, GILL, 0.25 + 0.5 * ss(0.05, 0.24, s) * (0.6 + 0.4 * sin(32 * a)))
        g = lobe(a)
        c = mix(CAP_D, mix(CAP, CAP_L, 0.7 * ss(0.5, 0.95, s) * g), 0.25 + 0.75 * g)
        c = mix(c, CAP_D, 0.35 * (0.5 + 0.5 * sin(5 * a + PH[1]) * sin(7 * s + PH[2])))
        return mix(c, mix(GILL, CAP_D, 0.5), ss(0.34, 0.25, s))
    lid(b, skin(b, rows, 'cap', col, WOOD)[-1], 'cap', CAP_D)

def build_mouth(b):
    """A puckered lip round a dark throat with a dim acid glow."""
    n, m = 20, 9
    def lip(j, i):
        a, ph = 2 * pi * j / n, 2 * pi * i / (m - 1)
        pk = 1 + 0.16 * sin(8 * a + PH[7]) + 0.06 * sin(3 * a)
        return P(0.083 * pk + 0.040 * cos(ph), a, ZTOP - 0.010 + 0.043 * sin(ph) * (1 + 0.15 * sin(5 * a)))
    rows = [[lip(j, i) for j in range(n)] for i in range(m)]
    skin(b, rows, 'mouth', lambda i, j, co: mix(CAP_D, mix(CAP, CAP_L, 0.5), ss(-0.6, 1.0, sin(2 * pi * i / (m - 1))) * (0.7 + 0.3 * sin(8 * 2 * pi * j / n + PH[7]))), WOOD)
    c = V((0, 0, ZTOP - 0.012))
    b.blob(c, V((0.075, 0, 0)), 0.075, 0.022, 'mouth', lambda t, th, co: mix(CH_D, SAC_M, 0.5 * ss(0.07, 0.0, (co - c).xy.length) * ss(-0.2, 0.8, sin(th))),
           up=Z, n=10, k=6, mat=SAC)

def build_roots(b):
    rng = random.Random(21)
    lim = lambda A: 0.97 * sq(A * D)
    def one(A, r0, reach, bone_=None):
        way = rng.choice((-1, 1))
        tip = min(lim(A + way * 20), reach)
        pts = [AP(0.20, A, rng.uniform(0.30, 0.46)), AP(0.40, A + way * 3, 0.27), AP(0.56, A + way * 7, 0.09 + r0 * 0.5),
               AP(0.72, A + way * 11, r0 * 0.75), AP(0.72 + (tip - 0.72) * 0.6, A + way * rng.uniform(10, 20), r0 * 0.5), AP(tip, A + way * 20, 0.02)]
        root(b, pts, r0, 0.014, bone_ or 'rt%d' % sector(A), rng.random())
        return way
    for i in range(4):                               # one heavy root into each corner of the footprint
        A = 15 + 90 * i + rng.uniform(-5, 5)
        one(A - 18 * rng.choice((-1, 1)), rng.uniform(0.105, 0.125), 1.5)
    N = 11
    for i in range(N):
        A = (i + 0.5) * 360 / N + rng.uniform(-8, 8)
        r0 = rng.uniform(0.08, 0.115)
        way = one(A, r0, rng.uniform(0.95, 1.25))
        if rng.random() < 0.7:                       # a fork on the ground
            f = -way * rng.uniform(14, 26)
            tip = min(lim(A + f), rng.uniform(0.9, 1.2))
            root(b, [AP(0.62, A + way * 8, 0.05), AP(0.78, A + f * 0.4, 0.05), AP((0.8 + tip) / 2, A + f * 0.8, 0.035), AP(tip, A + f, 0.02)],
                 r0 * 0.62, 0.012, 'rt%d' % sector(A), rng.random(), n=6)
    N = 9
    for i in range(N):                               # short ones between them
        A = i * 360 / N + rng.uniform(-9, 9)
        way = rng.choice((-1, 1))
        tip = min(lim(A + way * 12), rng.uniform(0.85, 1.1))
        root(b, [AP(0.36, A, 0.16), AP(0.55, A + way * 4, 0.07), AP(0.75, A + way * 9, 0.04), AP(tip, A + way * 12, 0.02)],
             rng.uniform(0.055, 0.075), 0.012, 'rt%d' % sector(A), rng.random(), n=6)

def build_plates(b):
    rng = random.Random(31)
    for A in RIM:                                    # the rim band: chunky blocks
        plate(b, A + rng.uniform(-1.5, 1.5), 0.36 + rng.uniform(-0.02, 0.02), 0.15 + rng.uniform(-0.02, 0.02), rng.uniform(0.125, 0.15), 'pl_rim',
              rng.random() * 0.8, 0.5 * rng.random(), shape=BLOCK, thick=0.028, skew=rng.uniform(-5, 5))
    for g, lst in STACKS.items():                    # the stacks: the lowest scale first, each one overlapping the one below
        for i, (A, s0, s1, w) in enumerate(lst):
            plate(b, A, s0, s1, w, 'pl_' + g, 0.3 + 0.7 * rng.random(), 0.15 + 0.5 * rng.random(), thick=0.019, lift=0.014 + 0.004 * i,
                  lift_lo=0.035 if i else 0.02, skew=rng.uniform(-5, 5))
    for A, w, tone in BASE:                          # scale stacks from the foot of the stalk out over the roots, pointed at the end
        path = cr([spt(A, 0.50, 0.05), spt(A, 0.30, 0.07), spt(A, 0.14, 0.09), AP(0.74, A + 3, 0.15), AP(0.93, A + 5, 0.07)], 13)
        for k, (i0, i1) in enumerate(((0, 5), (4, 9), (8, 12))):
            pts = [path[i0 + (i1 - i0) * j // 4] + Z * 0.012 * k for j in range(5)]
            tg = (pts[-1] - pts[0]).normalized()
            up = (rad(A * D) + Z * 0.8 - tg * tg.dot(rad(A * D) + Z * 0.8)).normalized()
            slab(b, pts, up, w * (1.0, 0.92, 0.78)[k], (0.6, 1.0, 1.0, 0.85, 0.30) if k == 2 else (0.6, 1.0, 1.0, 0.9, 0.6), 0.03, 'pl_base',
                 tone * rng.uniform(0.6, 1.0), 0.2 + 0.5 * rng.random(), bend=-0.25)

def build_pores(b):
    """The glowing spore pores: flat ovals with a dark rim and a bright core."""
    for i, (A, s, r) in enumerate(PORES):
        n, c, m = nrm(A * D, s), on(A, s, 0.0), mer(A * D, s)
        def col(t, th, co, c=c, r=r, i=i):
            d = (co - c).length / (r * 1.3)
            core = ss(0.95, 0.15, d) * (0.8 + 0.2 * sin(3 * th + i))
            return mix(mix(mix(STK_D, AMB_D, 0.5), AMB_M, ss(0.0, 0.6, core)), AMB_L, 0.8 * ss(0.55, 1.0, core))
        b.blob(c, m * r * 1.35, r * 0.85, r * 0.16, 'pore%d' % i, col, up=n, n=10, k=6, mat=AMBERM)
    for i, (A, z, r) in enumerate(SLITS):            # amber slits in the stalk, and one green sac
        c, n = spt(A, z, 0.0), rad(A * D)
        def col(t, th, co, c=c, r=r):
            return mix(mix(STK_D, AMB_D, 0.5), AMB_M, ss(1.0, 0.2, (co - c).length / (r * 1.5)))
        b.blob(c, Z * r * 1.6, r * 0.55, r * 0.35, 'slits', col, up=n, n=8, k=6, mat=AMBERM)
    c = spt(285, 0.42, 0.01)
    b.blob(c, rad(285 * D) * 0.045, 0.045, 0.045, 'slits', lambda t, th, co: mix(SAC_D, SAC_L, ss(0.3, 1.0, t)), n=10, k=7, mat=SAC)

def build_sacs(b):
    for i, (A, s, r) in enumerate(SACS):
        n, c = nrm(A * D, s), on(A, s)
        ax = n.orthogonal().normalized()
        def col(t, th, co, i=i):
            tone = ss(0.30, 0.92, t) * (0.85 + 0.15 * sin(3 * th + i))
            c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.8 * ss(0.62, 1.0, t))
            return mix(c_, SAC_D, 0.45 * ss(0.75, 1.0, cos(2 * th + 1.3 * i)) * ss(0.35, 0.6, t) * ss(0.95, 0.7, t))
        b.blob(c + n * r * 0.25, n * r, r, r, 'sac%d' % i, col, up=ax, n=10, k=7, mat=SAC)

def horn(b, A, s, ln, r, lean, bone_, n=7):
    nn, out = nrm(A * D, s), rad(A * D)
    side = V((-out.y, out.x, 0))
    p0 = on(A, s, -0.04)
    p1 = p0 + nn * (0.04 + ln * 0.30)
    p2 = p1 + (nn * 0.45 + Z * 0.75 + side * lean * 0.5).normalized() * ln * 0.38
    p3 = p2 + (Z - out * 0.30 + side * lean).normalized() * ln * 0.36
    col = lambda t, th, co: mix(mix(HORN_D, HORN, ss(0.15, 0.85, t) * (0.75 + 0.25 * sin(26 * t))), HORN_D, 0.45 * ss(0.2, -0.7, sin(th)))
    b.tube([p0, p1, p2, p3], [r * 1.15, r, r * 0.62, r * 0.08], bone_, col, n=n, k=8, capk=1.5, mat=HORNM)

def build_horns(b):
    rng = random.Random(61)
    for i, (A, s, ln, r, lean) in enumerate(HORNS):
        horn(b, A, s, ln, r, lean, 'horn%d' % i)
        plate(b, A + rng.uniform(-3, 3), s + 0.015, s - 0.11, r * 2.0, 'horn%d' % i, rng.random(), 0.2 + 0.5 * rng.random(), thick=0.02,
              lift=0.016, lift_lo=0.03)              # its chitin cuff
    for A, s, ln in THORNS:                          # small thorns over the rim band
        horn(b, A, s, ln * 1.25, 0.038, rng.uniform(-0.3, 0.3), 'pl_rim', n=6)

def build_grubs(b):
    rng = random.Random(41)
    for i, (A, r) in enumerate(GRUBS):
        ph, bendy = rng.uniform(0, 6), rng.uniform(-9, 9)
        pts = [AP(0.44, A, r * 1.1), AP(0.58, A + bendy * 0.3, r * 0.95), AP(0.72, A + bendy * 0.7, r * 0.85), AP(0.84, A + bendy, r * 0.7), AP(0.93, A + bendy * 1.2, r * 0.45)]
        def col(t, th, co, ph=ph):
            c = mix(GRUB_D, GRUB, (0.35 + 0.65 * ss(-0.5, 0.8, cos(2 * pi * 5.5 * t + ph))) * ss(-0.4, 0.7, sin(th)))
            return mix(c, HORN_D, 0.6 * ss(0.9, 1.0, t))
        b.tube(pts, [r * 0.8, r, r * 0.95, r * 0.74, r * 0.36], 'grub%d' % i, col, n=9, k=22, capk=0.9, mat=HORNM,
               mod=lambda t, th, ph=ph: 1 + 0.085 * cos(2 * pi * 5.5 * t + ph))

def build_drips(b):
    for i, (A, ln, r) in enumerate(DRIPS):
        top = on(A, 0.2, 0.0)
        ts, rr = [0.0, 0.15, 0.55, 0.84, 0.93, 1.0], [r, r * 0.5, r * 0.3, r * 0.42, r * 0.85, r * 0.25]
        b.tube([top - Z * ln * t for t in ts], rr, 'drip%d' % i, lambda t, th, co: mix(SLIME_D, SLIME_L, 0.3 + 0.7 * t), n=5, up=V((1, 0, 0)), capk=0.8, mat=SLIMEM)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_stalk(b)
    build_cap(b)
    build_mouth(b)
    build_roots(b)
    build_plates(b)
    build_pores(b)
    build_sacs(b)
    build_horns(b)
    build_grubs(b)
    build_drips(b)

# ------------------------------------------------------------------ clips
RTN = ['rt%d' % i for i in range(8)]
PLN = ['pl_' + g for g in STACKS]
PORN, SACN, HORNN, GRUBN, DRIPN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in
                                   (('pore', PORES), ('sac', SACS), ('horn', HORNS), ('grub', GRUBS), ('drip', DRIPS)))
MOVED = ['cap'] + PLN + HORNN
SCALED = ['stalk', 'cap', 'mouth', 'slits', 'pl_base', 'pl_rim'] + RTN + PLN + PORN + SACN + HORNN + GRUBN + DRIPN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['cap'] = (1 + 0.012 * br, 1 + 0.022 * br, 1 + 0.012 * br)                   # breathing
    sc['stalk'] = (1 - 0.008 * br, 1.0, 1 - 0.008 * br)
    for k, n in enumerate(PORN):                                                   # a wave of light climbs to the mouth
        sc[n] = uni(1 + 0.16 * sin(w - 9.0 * PORES[k][1] + 0.4 * sin(k)))
    pk = 1 + 0.13 * sin(w - 9.0 + 0.6)
    sc['mouth'] = (pk, 1 + 0.10 * sin(w - 9.0), pk)
    sc['slits'] = uni(1 + 0.025 * sin(2 * w))
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.09 * sin((2 if k % 3 == 0 else 1) * w + 2.4 * k))
    for k, n in enumerate(HORNN):                                                  # short twitches, each horn at its own moment
        tw = max(0.0, sin(w - 0.8 * k)) ** 8
        fk[n] = (Rx(4 * D * tw * (1 if k % 2 else -1)) @ Ry(3 * D * tw), (0, 0, 0))
    for k, n in enumerate(GRUBN):                                                  # the grubs squirm
        g = sin(2 * w + 1.3 * k)
        sc[n] = (1 - 0.03 * g, 1 + 0.06 * g, 1 - 0.03 * g)
    for k, n in enumerate(DRIPN):
        sc[n] = 1 + 0.14 * sin(w + 1.3 * k)
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.006 * sin(w + 0.9 * k + 0.5))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(RTN):                                                    # roots creep out first
        sc[n] = uni(grow(f, 1.0 * ((k * 3) % 8), 15, 0.03, 1.03))
    sy = curve([(5, 0.12, 's'), (27, 1.05, 's'), (33, 1.0, 's')], f)               # the stalk rises
    sxz = curve([(0, 0.72, 's'), (26, 1.03, 's'), (33, 1.0, 's')], f)
    sc['stalk'] = (sxz, sy, sxz)
    fk['cap'] = (I4, (0, 0, ZC * (sy - 1)))                                        # the cap rides on it and swells
    sc['cap'] = OFF if f < 13 else uni(grow(f, 13, 30, 0.10, 1.05))
    sc['pl_base'] = OFF if f < 26 else uni(grow(f, 26, 12, 0.45, 1.04))
    for k, n in enumerate(GRUBN):
        t0 = 30 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.05, 1.12))
    sc['pl_rim'] = OFF if f < 40 else uni(grow(f, 40, 12, 0.80, 1.02))             # the rim band pushes out of the cap
    for k, n in enumerate(PLN):                                                    # the scale stacks slide out
        t0 = 42 + 2.0 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12, 0.55, 1.03))
        d = TURN @ rad(STACKS[n[3:]][0][0] * D)
        fk[n] = (I4, tuple(d * curve([(t0, -0.22, 's'), (t0 + 10, 0.012, 'o'), (t0 + 13, 0.0, 's')], f)))
    sc['slits'] = OFF if f < 46 else uni(grow(f, 46, 10, 0.80, 1.02))
    for k, n in enumerate(PORN):                                                   # pores open with the young cap, from the rim upward:
        t0 = 15 + 20 * (PORES[k][1] - 0.43)                                        # the paint round them glows, so they must not come later
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8, 0.05, 1.2))
    for k, n in enumerate(SACN):
        t0 = 50 + 0.7 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(HORNN):                                                  # horns last
        t0 = 54 + 1.2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.12))
    sc['mouth'] = OFF if f < 58 else uni(grow(f, 58, 10, 0.2, 1.15))
    for k, n in enumerate(DRIPN):                                                  # slime runs
        t0 = 62 + k
        sc[n] = OFF if f < t0 else (lambda s: (1.0, s, 1.0))(curve([(t0, 0.03, 's'), (t0 + 5, 1.0, 'i')], f))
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

NOTE = ('The oval amber pores on the cap, the round green sacs, the amber slits in the stalk and the slime drips glow exactly as rendered: keep '
        'their shapes, positions and colours and paint nothing over them. The chitin plates are dark (deep maroon, violet and dark teal) and '
        'must stay dark: never pale, grey or light blue. Keep every root, plate, horn, grub, pore and sac exactly where the render shows it '
        'and add no parts.')
UNIT = dict(
    slug='spore_spire_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spore_spire_dome_idle.png',
    describe='a living anti-air spore launcher grown by an insect-and-forest swarm: a fat, lobed, olive green fungus cap like a huge puffball on a short fluted olive-brown woody stalk that stands in a skirt of thick twisting roots; the cap is dotted with glowing oval amber spore pores and has a small puckered mouth at its very top; round the rim of the cap runs a band of dark maroon and teal chitin slabs with round glowing green sacs between them, stacks of overlapping dark chitin scales climb the cap and lie on the foot of the stalk, curved bone-brown horns with chitin cuffs stand on the shoulder of the cap, and fat ribbed olive grubs lie between the roots',
    paint_style='hand-painted organic fantasy creature-hive look: olive green leathery fungus skin with darker grooves between the lobes, mottling and a few wet yellow-green slime runs under the pores; olive-brown fibrous stalk and roots with deep grain, moss and fine rootlets; dark maroon and violet chitin plates with a dark teal iridescent sheen and worn copper edges; bone-brown ringed horns; ribbed olive-tan grubs. Rich dark colours and strong contrast with deep shadow under the cap and between the roots. Matte skin and wood, slightly glossy chitin, wet gloss only on slime. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    frame=((0, 0, 1.02), 2.75),
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
