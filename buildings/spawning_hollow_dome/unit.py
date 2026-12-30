"""Spawning Hollow Dome (sylvan_swarm breeding womb, footprint 3 x 3 cells = 3 x 3 m, about 0.95 m tall): a lumpy
ring mound of bark and moss round a cavernous hollow that holds a glowing amber pool. The back wall is high and
overhangs the pool, the front lip is low. The rim is woven from thick roots, more roots climb the wall and sprawl
over the ground to the footprint's edge; dark chitin plates clad the front lip (two rows with glowing green seams),
the flanks and the back, and a cluster of big shield plates stands at the front left. Horn claws and woody spikes
hook over the opening, green sacs glow in sockets on the wall, amber gems sit between the roots, ribbed pods
crowd the foot and slime drips from the back lip. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/spawning_hollow_dome stills clip=Idle clip=Construct

Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right) and turned 30 degrees about the vertical by the builder, so that the game camera sees the low
front lip and the pool as the artwork does. The flanks differ, hence the added 'left' paint view.
Idle: the mound breathes, the pool heaves and swirls a little, sacs pulse, claws twitch, drips stretch.
Construct: a flat ring with a small amber puddle; ground roots creep out, the mound swells and rises with the
pool, climbing roots and the rim grow, plates slide out of the wall, claws, pods and sacs swell, slime drips last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
BARK = L(0.34, 0.22, 0.13); BARK_L = L(0.50, 0.36, 0.22); BARK_D = L(0.17, 0.10, 0.06)
MOSS = L(0.21, 0.28, 0.09); MOSS_D = L(0.08, 0.11, 0.05)
CH = L(0.32, 0.17, 0.17); CH_D = L(0.12, 0.07, 0.09); CH_TEAL = L(0.10, 0.27, 0.23); CH_RIM = L(0.55, 0.35, 0.23)
CAV_D = L(0.10, 0.05, 0.03); CAV = L(0.30, 0.16, 0.07); CAV_WARM = L(0.72, 0.38, 0.10)
HORN = L(0.60, 0.50, 0.33); HORN_D = L(0.27, 0.19, 0.11)
POD = L(0.56, 0.51, 0.30); POD_D = L(0.20, 0.17, 0.09)
SAC_D = L(0.04, 0.26, 0.05); SAC_M = L(0.20, 0.68, 0.13); SAC_L = L(0.66, 0.98, 0.42)
AMB_D = L(0.50, 0.17, 0.02); AMB_M = L(0.86, 0.42, 0.05); AMB_L = L(1.0, 0.72, 0.22)
SLIME_D = L(0.30, 0.42, 0.06); SLIME_L = L(0.62, 0.70, 0.14)
WOOD, CHITIN, HORNM, SAC, AMBERM, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.88, coat=0.0),
    dict(name='Chitin', rough=0.55, coat=0.15),
    dict(name='Horn', rough=0.5, coat=0.2),
    dict(name='Sac', emit=0.5, rough=0.18, coat=1.0, paint=False),        # tones from vertex colours
    dict(name='Amber', emit=0.28, rough=0.12, coat=1.0, paint=False),     # the pool and the gems
    dict(name='Slime', emit=0.10, rough=0.08, coat=1.0, paint=False),
]
D = pi / 180
TURN = Rz(30 * D)                      # artwork frame -> world
LIM = 1.5                              # half the footprint
ZP = 0.37                              # the pool's level

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def AP(r, A, z): return P(r, A * D, z)

def noise(seed, ks, amp):
    """A smooth periodic bump function of the angle, repeatable."""
    r = random.Random(seed)
    terms = [(k, r.uniform(0, 2 * pi), amp * r.uniform(0.6, 1.0)) for k in ks]
    return lambda a: sum(m * sin(k * a + p) for k, p, m in terms) / sqrt(len(terms))

N_RO, N_H, N_RIN = noise(11, (2, 3, 5, 7), 0.07), noise(12, (2, 3, 4, 6), 0.07), noise(13, (2, 3, 5), 0.045)
PH = [random.Random(14).uniform(0, 2 * pi) for _ in range(6)]

def sq(a):
    """How far the footprint square reaches at artwork angle a, relative to its half width (1 .. 1.41)."""
    w = a + 30 * D
    return 1 / max(abs(cos(w)), abs(sin(w)))

# ------------------------------------------------------------------ the mound's surface
NP = 10          # control points of the cross-section: 0 ground outside, 4 crest, 6 inner lip, 9 under the pool
S_CREST, S_LIP = 4 / 9, 6 / 9

def prof(a):
    """The mound's cross-section [(radius, height)] at artwork angle a, from the ground outside over the crest
    down into the hollow. The back (a = 90 degrees) is high, the front low."""
    H = 0.73 + 0.22 * sin(a) + N_H(a)
    Ro = 1.33 + 0.30 * (sq(a) - 1) + N_RO(a)
    Rc = 1.00 + 0.5 * N_RIN(a)
    Rin = 0.80 + N_RIN(a)
    zl = max(H - 0.10, ZP + 0.07)
    return [(Ro, 0.0), (Ro - 0.02, 0.24 * H), (Ro - 0.11, 0.62 * H), (Rc + 0.13, 0.90 * H), (Rc, H), (Rin + 0.08, H - 0.012),
            (Rin, zl), (Rin + 0.06, zl - 0.45 * (zl - ZP)), (Rin + 0.10, ZP + 0.03), (Rin + 0.11, ZP - 0.06)]

def surf(a, s):
    """The point of the mound's surface at artwork angle a (radians) and s = 0 .. 1 along the cross-section."""
    pts = prof(a)
    u = max(0.0, min(1.0, s)) * (NP - 1)
    j = min(int(u), NP - 2)
    t = u - j
    p0, p1, p2, p3 = (V(pts[max(j - 1, 0)]), V(pts[j]), V(pts[j + 1]), V(pts[min(j + 2, NP - 1)]))
    q = 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)
    d = (0.035 * sin(6 * a + PH[0]) * sin(3.1 * u + PH[1]) + 0.024 * sin(11 * a + PH[2]) * sin(5.3 * u + PH[3])
         + 0.012 * sin(17 * a + PH[4])) * sin(pi * min(u / 5.5, 1.0)) ** 0.5
    return P(q.x + d, a, max(q.y + 0.4 * d * ss(0.2, 0.45, s), 0.0))

def nrm(a, s):
    """The outward normal of the mound's surface."""
    e = 2e-3
    return (surf(a + e, s) - surf(a - e, s)).cross(surf(a, min(s + e, 1)) - surf(a, max(s - e, 0))).normalized()

def on(A, s, off=0.0):
    """A point `off` above the surface at artwork angle A (degrees)."""
    return surf(A * D, s) + nrm(A * D, s) * off

def Ro(A):
    return prof(A * D)[0][0]

# ------------------------------------------------------------------ where things sit (artwork angles in degrees)
FRONT_BAND = (262, 348)                 # the plated front lip
SHIELD = (198, 241)                     # the cluster of big shield plates
SACS = [(100, 0.26, 0.075), (62, 0.27, 0.085), (171, 0.36, 0.06), (186, 0.25, 0.085), (201, 0.13, 0.105), (243, 0.13, 0.115),
        (351, 0.30, 0.07), (336, 0.11, 0.10), (30, 0.31, 0.055), (76, 0.13, 0.07), (124, 0.14, 0.09), (150, 0.13, 0.065),
        (300, 0.045, 0.06)]
GEMS = [(165, 0.43, 0.050), (22, 0.44, 0.050), (13, 0.37, 0.040), (253, 0.30, 0.045), (93, 0.17, 0.045)]
# (angle, s of the foot, reach inward, thickness, rise, droop, horn?)
CLAWS = [(112, 0.58, 0.34, 0.105, 0.08, 0.26, True), (82, 0.60, 0.24, 0.075, 0.06, 0.20, True), (60, 0.57, 0.40, 0.080, 0.06, 0.06, False),
         (158, 0.56, 0.42, 0.085, 0.06, 0.07, False), (192, 0.56, 0.32, 0.070, 0.05, 0.04, False), (243, 0.52, 0.14, 0.075, 0.24, -0.08, False),
         (270, 0.50, 0.08, 0.060, 0.18, -0.06, False), (20, 0.57, 0.28, 0.070, 0.06, 0.10, False), (346, 0.46, 0.05, 0.045, 0.11, -0.04, True)]
DRIPS = [(101, 0.20, 0.026), (90, 0.12, 0.018), (70, 0.16, 0.020), (48, 0.0, 0.026), (133, 0.13, 0.018)]   # (angle, length, bulb); 0 = down to the pool
PODS = [(216, 0.10, 0.20), (226, 0.075, 0.15), (251, 0.085, 0.17), (259, 0.10, 0.20), (267, 0.07, 0.14), (8, 0.09, 0.18), (17, 0.07, 0.15),
        (328, 0.08, 0.16), (98, 0.09, 0.18), (107, 0.07, 0.14), (142, 0.08, 0.17), (57, 0.085, 0.17), (181, 0.07, 0.15), (296, 0.075, 0.15)]
PLATE_GROUPS = dict(front=301, front2=301, shield=222, right=28, left=152, back=95)   # group -> angle of its bone

def sector(A):
    return int(((A % 360) + 22.5) // 45) % 8

def quadrant(A):
    return int((A % 360) // 90)

def in_band(A, band, pad=0):
    return band[0] - pad <= A % 360 <= band[1] + pad

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
abone('pool', (0, 0, ZP - 0.1), (0, 0, ZP + 0.1), 'root')
for i in range(8):
    abone('gr%d' % i, AP(1.12, 45 * i, 0.06), AP(1.32, 45 * i, 0.06), 'body')      # ground roots
    abone('rt%d' % i, AP(1.08, 45 * i, 0.30), AP(1.28, 45 * i, 0.30), 'body')      # climbing roots
for i in range(4):
    abone('vine%d' % i, AP(0.98, 45 + 90 * i, 0.42), AP(0.98, 45 + 90 * i, 0.62), 'body')   # the woven rim
for g, A in PLATE_GROUPS.items():
    h = on(A, 0.25, -0.16)
    abone('pl_' + g, h, h + rad(A * D) * 0.2, 'body')
for i, (A, s, r) in enumerate(SACS):
    abone('sac%d' % i, on(A, s, -0.3 * r), on(A, s, 1.2 * r), 'body')
for i, (A, s, r) in enumerate(GEMS):
    abone('gem%d' % i, on(A, s, -0.02), on(A, s, 0.08), 'body')
for i, c in enumerate(CLAWS):
    abone('claw%d' % i, on(c[0], c[1]), on(c[0], c[1]) - rad(c[0] * D) * c[2] + Z * (c[4] - c[5]), 'body')
for i, (A, ln, r) in enumerate(DRIPS):
    h = on(A, S_LIP + 0.01, 0.01)
    abone('drip%d' % i, h, h - Z * 0.1, 'body')
for i in range(4):
    abone('pod%d' % i, AP(1.25, 45 + 90 * i, 0.03), AP(1.45, 45 + 90 * i, 0.03), 'body')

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

def root(b, ctrl, r0, r1, bone_, tone, n=7, lift=0.45):
    """A tapering root through ctrl: ('s', angle, s) lies on the mound, ('g', angle, radius) on the ground."""
    m = len(ctrl)
    pts, rr = [], []
    for i, c in enumerate(ctrl):
        r = r0 + (r1 - r0) * (i / (m - 1)) ** 1.5
        pts.append(on(c[1], c[2], r * (lift if i else -0.7)) if c[0] == 's' else AP(c[2], c[1], r * 0.8))   # the thick end is sunk in the wall
        rr.append(r * (1 + 0.14 * sin(5.1 * i + tone * 9)))
    c0, c1 = mix(BARK_D, BARK, 0.3 + 0.7 * tone), mix(BARK, BARK_L, 0.3 + 0.7 * tone)
    def col(t, th, co):
        lit = ss(-0.3, 0.9, sin(th)) * (0.55 + 0.45 * sin(23 * t + tone * 40))
        return mix(mix(c0, BARK_D, 0.6 * ss(0.22, 0.0, co.z)), c1, lit)
    b.tube(pts, rr, bone_, col, n=n, k=2 * m + 2, capk=1.3, mat=WOOD)

def plate(b, A, s0, s1, w, bone_, tone, teal, lift=0.012, flare=0.0, shape=(0.78, 1.0, 1.0, 0.95, 0.72), thick=0.028, skew=0.0):
    """A chitin plate lying on the wall at angle A from s0 (its upper end) to s1; w is its half width. flare lifts
    the upper end off the wall, skew leans it sideways (degrees)."""
    k = len(shape)
    pts = [on(A + skew * (0.5 - i / (k - 1)), s0 + (s1 - s0) * i / (k - 1), lift + thick + flare * (1 - i / (k - 1)) ** 1.5) for i in range(k)]
    base = mix(mix(CH_D, CH, tone), CH_TEAL, teal)
    def col(t, th, co):
        outer = ss(-0.1, 0.5, sin(th))
        edge = max(ss(0.72, 0.98, abs(cos(th))), ss(0.36, 0.5, abs(t - 0.5)))
        sheen = mix(base, CH_TEAL, 0.45 * ss(0.2, 0.9, t) * (1 - teal))
        return mix(CH_D, mix(sheen, CH_RIM, 0.6 * edge * outer), 0.3 + 0.7 * outer)
    b.tube(pts, [(w * f, thick) for f in shape], bone_, col, n=10, up=nrm(A * D, (s0 + s1) / 2), e=3.0, bend=-0.22, capk=0.35, mat=CHITIN)

# ------------------------------------------------------------------ model
def body_col(a, s, co):
    if s < 0.50:                                    # outside: dark moss and bark, darker toward the ground
        c = mix(BARK_D, mix(BARK, MOSS, 0.5), 0.5 + 0.5 * sin(3 * a + PH[5]) * sin(7 * a + 9 * s))
        return mix(MOSS_D, c, 0.25 + 0.6 * ss(0.0, 0.4, s))
    if s < 0.64:                                    # the lip
        return mix(BARK_D, BARK, 0.6 * ss(0.64, 0.5, s) + 0.2)
    rib = 0.5 + 0.5 * sin(17 * a + 2.5 * sin(3 * a))   # the hollow: ribbed, dark above, lit amber by the pool
    c = mix(CAV_D, CAV, 0.25 + 0.6 * rib)
    return mix(c, CAV_WARM, 0.5 * ss(ZP + 0.16, ZP, co.z) * (0.5 + 0.5 * rib))

def build_body(b):
    NU, NV = 96, 24
    ss_ = [((i / (NV - 1)) ** 1.0) for i in range(NV)]
    rows = [[surf(2 * pi * j / NU, s) for j in range(NU)] for s in ss_]
    skin(b, rows, 'body', lambda i, j, co: body_col(2 * pi * j / NU, ss_[i], co), WOOD)

def pool_col(r, th):
    c = ss(0.95, 0.0, r)
    swirl = ss(-0.7, 0.9, sin(2 * th - 13.0 * r + 1.0 + 0.5 * sin(3 * th + 5 * r)))
    col = mix(AMB_D, AMB_M, 0.35 * c + 0.75 * swirl * (0.3 + 0.7 * c))
    return mix(col, AMB_L, max(swirl ** 2 * ss(0.0, 0.75, c), ss(0.8, 1.0, c)) * 0.95)

def build_pool(b):
    n, radii = 64, [0.02] + [0.06 + 0.91 * i / 16 for i in range(17)]
    rows = [[P(r, 2 * pi * j / n, ZP + 0.02 * (1 - r * r) + 0.010 * sin(2 * (2 * pi * j / n) - 13 * r + 1.0)) for j in range(n)] for r in radii]
    vs = skin(b, rows, 'pool', lambda i, j, co: pool_col(radii[i], 2 * pi * j / n), AMBERM)
    b.charts.append([0.05, 0.05, []])
    b.face(vs[0], [(0.025 + 0.02 * cos(2 * pi * j / n), 0.025 + 0.02 * sin(2 * pi * j / n)) for j in range(n)], AMBERM,
           [(0.025 + 0.02 * cos(2 * pi * j / n), 0.025 + 0.02 * sin(2 * pi * j / n)) for j in range(n)])

def build_roots(b):
    rng = random.Random(21)
    lim = lambda A: 1.46 * sq(A * D)
    # the rim: thick runners woven round the crest and the lip; the plated front lip has none
    for A0, span in [(346, 72), (28, 76), (78, 72), (122, 76), (168, 62), (214, 40), (162, -70), (76, -72), (252, -44), (120, -60), (20, -40)]:
        ph, m = rng.uniform(0, 6.28), 6
        ctrl = [('s', A0 + span * i / (m - 1), 0.50 + 0.10 * sin(ph + 1.5 * i) + rng.uniform(-0.03, 0.03)) for i in range(m)]
        root(b, ctrl, rng.uniform(0.085, 0.125), rng.uniform(0.03, 0.045), 'vine%d' % quadrant(A0 + span / 2), rng.random(), n=8)
    # roots that climb down the wall and sprawl over the ground
    N = 24
    for i in range(N):
        A = i * 360 / N + rng.uniform(-6, 6)
        top = rng.choice((0.11, 0.30)) if in_band(A, FRONT_BAND, 2) else 0.09 if in_band(A, SHIELD, 2) else rng.uniform(0.36, 0.62)
        way, r0 = rng.choice((-1, 1)), rng.uniform(0.07, 0.125)
        svals = [top, top * 0.62, top * 0.3, 0.035] if top > 0.2 else [top, 0.03]
        ctrl, a = [], A
        for s in svals:
            ctrl.append(('s', a, s))
            a += way * rng.uniform(2, 9)
        tip = min(lim(a + way * 8), Ro(a) + rng.uniform(0.18, 0.42))
        ctrl += [('g', a, Ro(a) + 0.06), ('g', a + way * rng.uniform(-4, 8), (Ro(a) + tip) / 2), ('g', a + way * rng.uniform(-6, 12), tip)]
        root(b, ctrl, r0, 0.012, 'rt%d' % sector(A), rng.random())
        if rng.random() < 0.55:                    # a thinner fork on the ground
            f = -way * rng.uniform(10, 22)
            tip = min(lim(a + f), Ro(a) + rng.uniform(0.15, 0.40))
            root(b, [('g', a, Ro(a) + 0.04), ('g', a + f * 0.5, (Ro(a + f * 0.5) + tip) / 2 + 0.03), ('g', a + f, tip)], r0 * 0.6, 0.010,
                 'rt%d' % sector(A), rng.random(), n=6)
    # short roots at the foot
    N = 15
    for i in range(N):
        A = (i + 0.5) * 360 / N + rng.uniform(-7, 7)
        way = rng.choice((-1, 1))
        tip = min(lim(A + way * 10), Ro(A) + rng.uniform(0.12, 0.42))
        root(b, [('s', A, 0.07), ('g', A + way * 3, Ro(A) + 0.05), ('g', A + way * rng.uniform(2, 9), (Ro(A) + tip) / 2), ('g', A + way * rng.uniform(4, 14), tip)],
             rng.uniform(0.045, 0.08), 0.012, 'gr%d' % sector(A), rng.random(), n=6)

def build_plates(b):
    rng = random.Random(31)
    A0, A1 = FRONT_BAND
    # glowing green seams under the two rows of the front lip
    cols, svals = 20, [0.05, 0.16, 0.28, 0.40, 0.52, 0.60]
    rows = [[on(A0 - 2 + (A1 - A0 + 4) * j / cols, s, 0.012) for j in range(cols + 1)] for s in svals]
    skin(b, rows, 'pl_front', lambda i, j, co: mix(mix(SAC_D, CH_D, 0.5), SAC_M, 0.10 + 0.10 * sin(1.7 * j + 2.1 * i)), SAC, closed=False)
    n = 9
    step = (A1 - A0) / n
    for i in range(n):                             # upper row: the blocks of the lip itself
        A = A0 + (i + 0.5) * step + rng.uniform(-1, 1)
        plate(b, A, 0.62 + rng.uniform(-0.02, 0.02), 0.35 + rng.uniform(-0.02, 0.02), 1.19 * step * D / 2 * rng.uniform(0.90, 0.99), 'pl_front',
              rng.random(), 0.25 * rng.random(), thick=0.042, shape=(0.80, 1.0, 1.0, 1.0, 0.86))
    for i in range(n):                             # lower row: scales, half a step along
        A = A0 + (i + 1.0) * step + rng.uniform(-1.5, 1.5)
        if A > A1 - 3:
            continue
        plate(b, A, 0.36 + rng.uniform(-0.02, 0.02), 0.10, 1.34 * step * D / 2 * rng.uniform(0.90, 1.0), 'pl_front2',
              rng.random() * 0.8, 0.3 + 0.4 * rng.random(), shape=(0.84, 1.0, 1.0, 0.90, 0.60))
    leaf = (0.22, 0.80, 1.0, 0.92, 0.66)           # the shield cluster: big pointed plates, the front ones lowest
    for A, s0, s1, w, flare, lift, tone, teal in [(204, 0.38, 0.04, 0.17, 0.04, 0.02, 0.4, 0.5), (231, 0.56, 0.12, 0.24, 0.11, 0.04, 0.9, 0.1),
                                                   (213, 0.46, 0.05, 0.22, 0.08, 0.04, 0.7, 0.3), (223, 0.33, 0.02, 0.24, 0.11, 0.08, 0.6, 0.5),
                                                   (240, 0.26, 0.03, 0.15, 0.05, 0.07, 0.3, 0.5)]:
        plate(b, A, s0, s1, w, 'pl_shield', tone, teal, lift=lift, flare=flare, shape=leaf, thick=0.034, skew=rng.uniform(-6, 6))
    for g, lo, hi, cnt in (('right', 2, 52, 5), ('left', 128, 178, 5)):   # dark scales low on the flanks
        for i in range(cnt):
            A = lo + (i + 0.5) * (hi - lo) / cnt + rng.uniform(-2, 2)
            plate(b, A, rng.uniform(0.27, 0.34), 0.05, 1.3 * (hi - lo) / cnt * D / 2 * rng.uniform(0.8, 0.95), 'pl_' + g,
                  rng.random() * 0.5, 0.5 + 0.5 * rng.random(), shape=(0.70, 1.0, 1.0, 0.9, 0.6), skew=rng.uniform(-5, 5))
    for A, s0, s1, w in [(113, 0.50, 0.26, 0.15), (128, 0.48, 0.24, 0.13), (56, 0.50, 0.25, 0.14), (69, 0.47, 0.25, 0.12), (88, 0.36, 0.10, 0.13),
                         (101, 0.22, 0.03, 0.11), (73, 0.24, 0.03, 0.12)]:   # the back: plates on the crest and the wall
        plate(b, A, s0, s1, w, 'pl_back', rng.random(), 0.6 * rng.random(), flare=0.03, shape=(0.5, 0.95, 1.0, 0.9, 0.65), skew=rng.uniform(-8, 8))

def build_sacs(b):
    for i, (A, s, r) in enumerate(SACS):
        n, c = nrm(A * D, s), on(A, s)
        ax = n.orthogonal().normalized()
        b.blob(c - n * r * 0.1, ax * r * 1.38, r * 1.38, r * 0.55, 'body',
               lambda t, th, co: mix(BARK_D, BARK, 0.6 * sin(pi * t) * ss(-0.2, 0.8, sin(th))), up=n, n=10, k=6, mat=WOOD)
        def col(t, th, co, i=i):
            tone = ss(0.30, 0.92, t) * (0.85 + 0.15 * sin(3 * th + i))
            c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.8 * ss(0.62, 1.0, t))
            return mix(c_, SAC_D, 0.45 * ss(0.75, 1.0, cos(2 * th + 1.3 * i)) * ss(0.35, 0.6, t) * ss(0.95, 0.7, t))
        b.blob(c + n * r * 0.30, n * r, r, r, 'sac%d' % i, col, up=ax, n=12, k=8, mat=SAC)

def build_gems(b):
    for i, (A, s, r) in enumerate(GEMS):
        n, c = nrm(A * D, s), on(A, s)
        down = (surf(A * D, s - 0.02) - surf(A * D, s + 0.02)).normalized()
        b.tube([c - n * 0.02, c + n * 0.035, c + n * 0.06], [(r * 0.62, r), (r * 0.62, r), (r * 0.2, r * 0.3)], 'gem%d' % i,
               lambda t, th, co, i=i: mix(AMB_D, AMB_L, ss(0.2, 1.0, t) * (0.6 + 0.4 * sin(th + i))), n=4, up=down, mat=AMBERM, caps=(False, True), capk=0.3)
        flat(b)

def build_claws(b):
    for i, (A, s, ln, r, rise, droop, horn) in enumerate(CLAWS):
        base, inw = on(A, s), -rad((A + 6 * sin(i * 2.3)) * D)
        pts = [base - inw * 0.07 - Z * 0.03, base + inw * ln * 0.35 + Z * rise, base + inw * ln * 0.75 + Z * (rise - 0.4 * droop), base + inw * ln + Z * (rise - droop)]
        if horn:
            col = lambda t, th, co: mix(mix(HORN_D, HORN, ss(0.05, 0.5, t)), HORN_D, 0.5 * ss(0.2, -0.6, sin(th)))
        else:
            col = lambda t, th, co, i=i: mix(mix(BARK_D, BARK, ss(-0.4, 0.6, sin(th))), BARK_L, 0.6 * ss(0.4, 1.0, t) * (0.6 + 0.4 * sin(31 * t + i)))
        b.tube(pts, [r, r * 0.88, r * 0.52, r * 0.07], 'claw%d' % i, col, n=7, k=8, capk=1.5, mat=HORNM if horn else WOOD)

def build_drips(b):
    for i, (A, ln, r) in enumerate(DRIPS):
        top = on(A, S_LIP + 0.01, 0.01)
        ln = ln or top.z - ZP - 0.01
        ts, rr = [0.0, 0.15, 0.55, 0.84, 0.93, 1.0], [r, r * 0.5, r * 0.28, r * 0.4, r * 0.85, r * 0.25]
        b.tube([top - Z * ln * t for t in ts], rr, 'drip%d' % i, lambda t, th, co, i=i: mix(SLIME_D, SLIME_L if i != 3 else AMB_L, 0.3 + 0.7 * t), n=5,
               up=V((1, 0, 0)), capk=0.8, mat=SLIMEM)

def build_pods(b):
    rng = random.Random(41)
    for A, r, h in PODS:
        out = rad(A * D)
        d = (out * rng.uniform(0.35, 0.75) + Z + V((-out.y, out.x, 0)) * rng.uniform(-0.3, 0.3)).normalized()
        base = AP(Ro(A) + r * 0.45, A, r * 0.55)
        ph = rng.uniform(0, 6)
        def col(t, th, co, ph=ph):
            c = mix(POD_D, POD, (0.45 + 0.55 * ss(-0.2, 0.9, cos(7 * th + ph))) * ss(1.02, 0.72, t) * (0.6 + 0.4 * ss(0.0, 0.3, t)))
            return mix(c, MOSS, 0.3 * ss(0.3, 0.0, t))
        b.tube([base + d * h * t for t in (0.0, 0.25, 0.55, 0.82, 1.0)], [r * 0.72, r, r * 0.95, r * 0.6, r * 0.24], 'pod%d' % quadrant(A), col, n=9,
               up=out, capk=0.2, mod=lambda t, th, ph=ph: 1 + 0.07 * cos(7 * th + ph), mat=HORNM)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_body(b)
    build_pool(b)
    build_roots(b)
    build_plates(b)
    build_sacs(b)
    build_gems(b)
    build_claws(b)
    build_drips(b)
    build_pods(b)

# ------------------------------------------------------------------ clips
GRN, RTN, VINEN, PODN = (['%s%d' % (p, i) for i in range(k)] for p, k in (('gr', 8), ('rt', 8), ('vine', 4), ('pod', 4)))
PLN = ['pl_' + g for g in PLATE_GROUPS]
SACN, GEMN, CLAWN, DRIPN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in (('sac', SACS), ('gem', GEMS), ('claw', CLAWS), ('drip', DRIPS)))
MOVED = ['pool'] + CLAWN + PLN
SCALED = ['body', 'pool'] + GRN + RTN + VINEN + PODN + PLN + SACN + GEMN + CLAWN + DRIPN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.004 * br, 1 + 0.028 * br, 1 + 0.004 * br)                  # breathing: the mound rises and sinks
    fk['pool'] = (Rz(0.10 * sin(w - 0.8)), (0, 0, 0.016 * sin(w - 0.6)))
    sc['pool'] = (1.0, 1 + 0.5 * sin(2 * w), 1.0)                                  # the ripples deepen and flatten
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.09 * sin((2 if k % 3 == 0 else 1) * w + 2.4 * k))
    for k, n in enumerate(GEMN):
        sc[n] = uni(1 + 0.05 * sin(w + 1.9 * k))
    for k, n in enumerate(CLAWN):                                                  # short twitches, each claw at its own moment
        tw = max(0.0, sin(w - 0.7 * k)) ** 8
        fk[n] = (TURN @ Rx(4 * D * tw * (1 if k % 2 else -1)) @ Ry(3 * D * tw) @ TURN.inverted(), (0, 0, 0))
    for k, n in enumerate(DRIPN):
        sc[n] = 1 + 0.14 * sin(w + 1.3 * k)
    for k, n in enumerate(PODN):
        sc[n] = uni(1 + 0.025 * sin(2 * w + 1.5 * k))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.006 * sin(w + 0.9 * k + 0.5))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(GRN):                                                    # ground roots creep out first
        sc[n] = uni(grow(f, 0.8 * ((k * 3) % 8), 14, 0.02, 1.03))
    xy = curve([(0, 0.80, 's'), (30, 1.02, 's'), (38, 1.0, 's')], f)               # the mound swells and rises
    sc['body'] = (xy, curve([(4, 0.10, 's'), (30, 1.08, 's'), (38, 1.0, 's')], f), xy)
    ps = curve([(2, 0.66, 's'), (34, 1.0, 's')], f)
    sc['pool'] = (ps, 1.0, ps)
    fk['pool'] = (Rz(curve([(0, -1.2, 's'), (40, 0.0, 'o')], f)), (0, 0, curve([(4, 0.03 - ZP, 's'), (31, 0.03, 's'), (38, 0.0, 's')], f)))
    for k, n in enumerate(RTN):                                                    # roots climb the wall and reach out
        t0 = 20 + 1.3 * ((k * 5) % 8)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 16, 0.02, 1.03))
    for k, n in enumerate(VINEN):                                                  # the rim weaves itself
        t0 = 28 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 14, 0.3, 1.03))
    for k, n in enumerate(PLN):                                                    # plates slide out of the wall
        t0 = 36 + 2.5 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12, 0.55, 1.03))
        d = TURN @ rad(PLATE_GROUPS[n[3:]] * D)
        fk[n] = (I4, tuple(d * curve([(t0, -0.22, 's'), (t0 + 10, 0.012, 'o'), (t0 + 13, 0.0, 's')], f)))
    for k, n in enumerate(CLAWN):
        t0 = 44 + 1.5 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.12))
    for k, n in enumerate(PODN):
        t0 = 46 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.05, 1.12))
    for k, n in enumerate(SACN):                                                   # the sacs swell and light
        t0 = 50 + 0.9 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(GEMN):
        sc[n] = OFF if f < 58 + k else uni(grow(f, 58 + k, 7, 0.05, 1.15))
    for k, n in enumerate(DRIPN):                                                  # slime runs last
        t0 = 62 + k
        sc[n] = OFF if f < t0 else (lambda s: (1.0, s, 1.0))(curve([(t0, 0.03, 's'), (t0 + 6, 1.0, 'i')], f))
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

NOTE = ('The amber pool, the round green sacs, the amber gems, the green seams between the plates and the slime drips glow exactly as rendered: '
        'keep their shapes and colours and paint nothing over them. Keep every root, plate, claw, pod and sac exactly where the render shows it '
        'and add no parts. Keep the wood, the chitin and the hollow dark.')
UNIT = dict(
    slug='spawning_hollow_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spawning_hollow_dome_idle.png',
    describe='a living insect breeding hollow grown from a forest floor: a low, wide, lumpy ring mound of dark bark and moss woven from thick twisting roots, open on top onto a deep hollow that holds a glowing swirling amber pool; the back wall is higher and overhangs the pool, the front lip is low and clad in two rows of dark maroon and teal chitin plates with glowing green seams; a cluster of big overlapping iridescent chitin shield plates at one side, horn claws and woody spikes hooking over the opening, round glowing green sacs set in the wall, small amber gems, ribbed olive pods at the foot and many roots sprawling outward over the ground',
    paint_style='hand-painted organic fantasy creature-hive look: dark brown bark with deep grain and knots, dark green moss and lichen in the gaps, fine rootlets, wet yellow-green slime webs and drips stretched between roots, dark maroon chitin plates with teal iridescent sheen and worn copper edges, bone-coloured claws, ribbed olive-tan pods with dark openings. Rich dark colours and strong contrast with deep shadow in the gaps. Matte wood, slightly glossy chitin. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    frame=((0, 0, 0.35), 2.5),            # the pictures frame the mound; the tips of the corner roots may touch the edge
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
