"""Behemoth Den Dome (sylvan_swarm, footprint 3 x 3 cells = 3 x 3 m, mound about 1.4 m tall): a cavernous den in
which the swarm's largest armoured beasts are incubated. A lumpy mound shingled with big jagged slabs of bark; at the
front right a deep tunnel, glowing amber far inside, under two arches of four huge crossed ivory tusks that stand in
crowns of bark splinters; segmented dark teal chitin limbs with claws beside the feet, clusters of glowing green sacs
(top, flank, feet, back), a column of olive bracket fungi down the left flank, slime drips and a puddle, and thick
roots sprawling to the footprint's edge. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/behemoth_den_dome stills clip=Idle clip=Construct

Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right) and turned 30 degrees about the vertical by the builder, so that the game camera sees the tunnel
at the front right as the artwork does; in the world the tunnel faces about -25 degrees from +X. The flanks differ:
a 'left' paint view.
Idle: the mound breathes, the tusks sway, sacs pulse, fungi and limbs stir, slime stretches.
Construct: a flat bud with the tunnel; roots creep out, the mound swells while the slabs push out ring by ring from
the ground up, the tusks grow out of their crowns and cross, then fungi, limbs, sacs and slime."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import exp, acos

RNG = random.Random(20261230)
U = RNG.uniform
D = pi / 180
TURN = Rz(30 * D)                      # artwork frame -> world
LIM = 1.5                              # half the footprint

# ------------------------------------------------------------------ colours and materials (from the artwork, darkened)
BARK = L(0.35, 0.225, 0.15); BARK_R = L(0.42, 0.235, 0.135); BARK_L = L(0.52, 0.36, 0.23); BARK_D = L(0.22, 0.125, 0.08); BARK_DD = L(0.09, 0.055, 0.04)
BARK_G = L(0.33, 0.30, 0.25)                                  # weathered grey patches
MOSS = L(0.24, 0.32, 0.10); MOSS_D = L(0.10, 0.15, 0.06)
FUN = L(0.30, 0.38, 0.17); FUN_L = L(0.50, 0.54, 0.30); FUN_D = L(0.13, 0.17, 0.08)
CH_G = L(0.07, 0.25, 0.20); CH_T = L(0.06, 0.19, 0.23); CH_L = L(0.20, 0.42, 0.30); CH_E = L(0.36, 0.28, 0.12); CH_DD = L(0.03, 0.055, 0.06)
HORN = L(0.64, 0.56, 0.40); HORN_L = L(0.79, 0.73, 0.55); HORN_D = L(0.36, 0.27, 0.17)
CAV_D = L(0.07, 0.035, 0.025); CAV_R = L(0.30, 0.11, 0.03); CAV_M = L(0.62, 0.27, 0.04); CAV_L = L(1.0, 0.72, 0.18); CAV_Y = L(1.0, 0.90, 0.42)
SAC_D = L(0.04, 0.22, 0.05); SAC_M = L(0.20, 0.64, 0.12); SAC_L = L(0.70, 0.98, 0.40)
SLIME_D = L(0.20, 0.38, 0.06); SLIME_L = L(0.52, 0.76, 0.14)
ROCK = L(0.34, 0.29, 0.25)
WOOD, CHITIN, HORNM, SACM, CAVE, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),
    dict(name='Chitin', rough=0.62, coat=0.0),
    dict(name='Horn', rough=0.62, coat=0.04),
    dict(name='Sac', emit=0.32, rough=0.18, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Cave', emit=0.26, rough=0.7, coat=0.0, paint=False),       # the den's glowing inside
    dict(name='Slime', emit=0.10, rough=0.08, coat=1.0, paint=False),
]

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def AP(r, A, z): return P(r, A * D, z)
def adiff(a, b): return (a - b + pi) % (2 * pi) - pi
def clamp(x, lo, hi): return max(lo, min(hi, x))

PH = [U(0, 2 * pi) for _ in range(24)]

def sq(a):
    """How far the footprint square reaches at artwork angle a, relative to its half width (1 .. 1.41)."""
    w = a + 30 * D
    return 1 / max(abs(cos(w)), abs(sin(w)))

def lim(A): return 1.46 * sq(A * D)

# ------------------------------------------------------------------ the mound's surface
H0 = 1.40
AM = -72 * D                           # where the tunnel looks (artwork angle)
O2, T2 = rad(AM), tng(AM)              # the mouth's frame: out of the tunnel, across it
MW, MH = 0.66, 0.80                    # the opening: half width, height

def MF(x, u, z=0.0): return O2 * x + T2 * u + Z * z

def notch(a): return ss(1.12, 0.76, abs(adiff(a, AM)))

def Ro(a):
    return 1.33 * sq(a) ** 0.35 * (1 + 0.035 * sin(3 * a + PH[0]) + 0.025 * sin(5 * a + PH[1])) * (1 - 0.36 * notch(a))

def surf0(a, s):
    """The mound at artwork angle a (radians) and s = 0 (rim on the ground) .. 1 (top)."""
    s = clamp(s, 0.0, 1.0)
    phi = s * pi / 2
    lump = 1 + 0.06 * sin(3 * a + 4 * s + PH[4]) * sin(pi * min(1.0, s * 1.3)) + 0.04 * sin(7 * a - 6 * s + PH[5]) * 4 * s * (1 - s)
    r = Ro(a) * max(cos(phi), 0.0) ** 0.6 * lump
    dip = -0.16 * exp(-(adiff(a, -5 * D) / 0.8) ** 2) + 0.04 * sin(3 * a + PH[3])     # lower to the right of the tunnel
    z = sin(phi) ** 0.9 * H0 * (1 + dip * 4 * s * (1 - s))
    return P(r, a, z)

def nrm(a, s):
    e = 2e-3
    s = clamp(s, 0.004, 0.985)
    return (surf0(a + e, s) - surf0(a - e, s)).cross(surf0(a, s + e) - surf0(a, s - e)).normalized()

def on(A, s, off=0.0):
    """A point `off` above the mound's surface at artwork angle A (degrees)."""
    return surf0(A * D, s) + nrm(A * D, s) * off

def down(A, s):
    s = clamp(s, 0.01, 0.98)
    return (surf0(A * D, s - 0.01) - surf0(A * D, s + 0.01)).normalized()

def s_at(a, z):
    lo, hi = 0.0, 1.0
    for _ in range(22):
        m = (lo + hi) / 2
        if surf0(a, m).z < z:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2

def s_r(a, r):
    lo, hi = 0.0, 1.0
    for _ in range(22):
        m = (lo + hi) / 2
        p = surf0(a, m)
        if hypot(p.x, p.y) > r:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2

def front(u, z):
    """Distance along the tunnel's axis at which the mound's surface lies, for an offset u across and a height z."""
    x = 0.85
    for _ in range(12):
        q = O2 * x + T2 * u
        a = atan2(q.y, q.x)
        p = surf0(a, s_at(a, z))
        x = 0.5 * x + 0.5 * sqrt(max(p.x * p.x + p.y * p.y - u * u, 0.02))
    return x

def mouth_e(u, z, k=1.0):
    """< 1 inside the opening's outline scaled by k."""
    return (u / (MW * k)) ** 2 + (max(z, 0.0) / (MH * k)) ** 2.5

def arch(ph, k=1.0, fwd=0.0):
    """A point on the mound round the opening, ph = 0 (the +u foot) .. pi."""
    u, z = MW * k * cos(ph), MH * k * max(sin(ph), 0.0) ** 0.8
    return MF(front(u, z) + fwd, u, z)

def in_mouth(p):
    return p.dot(O2) > 0.3 and mouth_e(p.dot(T2), p.z, 1.04) < 1

def sector(A): return int(((A % 360) + 22.5) // 45) % 8
def quad(A): return int((A % 360) // 90)

# ------------------------------------------------------------------ layout (all fixed by the seed)
RINGS = ((0.13, 13, 0.36), (0.40, 10, 0.33), (0.66, 6, 0.31), (0.885, 3, 0.30))
SLABS = []     # (bone, A, s, half width, half length, turn, tone, cap, seed)
def _slabs():
    for ring, (s0, cnt, hl) in enumerate(RINGS):
        ph = U(0, 360)
        for j in range(cnt):
            A = ph + (j + U(-0.22, 0.22)) * 360 / cnt
            s = s0 + U(-0.035, 0.035)
            p = surf0(A * D, s)
            if p.dot(O2) > 0.3 and mouth_e(p.dot(T2), p.z, 1.12) < 1:
                continue
            w = pi * hypot(p.x, p.y) / cnt * U(1.2, 1.5)
            SLABS.append(('pl%d_%d' % (ring, quad(A)), A, s, min(w, 0.60), hl * U(0.95, 1.3), U(-0.35, 0.35), U(0, 1), ring == 3, RNG.randrange(10 ** 6)))
    SLABS.append(('pl3_0', 20, 0.985, 0.36, 0.33, U(-0.3, 0.3), 0.5, True, RNG.randrange(10 ** 6)))
_slabs()

# the four tusks: (foot x, foot u), control points (x, u, z) in the mouth's frame, base radius
TUSKS = [
    dict(foot=(1.14, -0.84), pts=[(1.14, -0.84, -0.06), (1.14, -0.83, 0.38), (1.13, -0.70, 0.80), (1.10, -0.38, 1.08), (1.08, 0.02, 1.20), (1.06, 0.44, 1.27)], r=0.135),
    dict(foot=(1.06, 0.80), pts=[(1.06, 0.80, -0.06), (1.05, 0.80, 0.36), (1.03, 0.66, 0.74), (0.99, 0.32, 1.00), (0.95, -0.10, 1.12), (0.93, -0.54, 1.16)], r=0.125),
    dict(foot=(0.92, -0.78), pts=[(0.92, -0.78, -0.06), (0.92, -0.77, 0.38), (0.91, -0.63, 0.78), (0.90, -0.36, 1.05), (0.89, -0.08, 1.22), (0.88, 0.14, 1.36)], r=0.11),
    dict(foot=(0.86, 0.74), pts=[(0.86, 0.74, -0.06), (0.85, 0.73, 0.34), (0.83, 0.59, 0.70), (0.80, 0.33, 0.98), (0.77, 0.04, 1.17), (0.76, -0.16, 1.32)], r=0.10),
]
# sac clusters: bone index -> [(point, normal, radius)]
def _s(A, s, R): return (on(A, s, 0.05), nrm(A * D, s), R)
def _g(x, u, R, mouth=True, lean=None):
    p = MF(x, u, R * 0.35) if mouth else AP(x, u, R * 0.35)
    o = V((p.x, p.y, 0)).normalized()
    return (p, (Z + o * 0.35).normalized(), R)
CLUSTERS = [
    [_s(38, 0.80, 0.14), _s(53, 0.74, 0.085), _s(25, 0.73, 0.075), _s(46, 0.90, 0.06), _s(62, 0.84, 0.05), _s(160, 0.52, 0.05)],
    [_s(-116, 0.62, 0.10), _s(-106, 0.585, 0.06), _s(-124, 0.56, 0.055), _s(-111, 0.70, 0.045), _s(-141, 0.80, 0.036), _s(-93, 0.80, 0.032)],
    [_g(1.62, 189, 0.10, False), _g(1.75, 196, 0.07, False), _g(1.56, 200, 0.055, False), _g(1.72, 183, 0.05, False)],
    [_g(1.28, -0.60, 0.085), _g(1.32, -0.42, 0.05), _g(1.17, -0.48, 0.045), _g(1.0, -1.05, 0.04)],
    [_g(1.21, 0.60, 0.08), _g(1.25, 0.42, 0.045), _g(1.02, 1.02, 0.04)],
    [_s(120, 0.35, 0.11), _s(131, 0.30, 0.07), _s(111, 0.28, 0.06), _s(125, 0.45, 0.045)],
]
FUNGI = [(-172, 0.50, 0.13), (-165, 0.44, 0.16), (-158, 0.37, 0.12), (-151, 0.43, 0.10), (-146, 0.31, 0.15), (-138, 0.27, 0.11), (-133, 0.20, 0.14),
         (-126, 0.25, 0.09), (-124, 0.14, 0.13), (-117, 0.10, 0.10), (95, 0.30, 0.12), (88, 0.22, 0.15), (101, 0.18, 0.10), (80, 0.13, 0.11)]
def RG(d, A, z): return AP(min(Ro(A * D) + d, lim(A)), A, z)
LIMBS = [
    dict(pts=[RG(0.04, -121, 0.28), RG(0.22, -123, 0.40), RG(0.40, -125, 0.31), RG(0.53, -126, 0.07)], R=0.20, n=4),
    dict(pts=[RG(0.0, -10, 0.30), RG(0.15, -8, 0.37), RG(0.28, -5, 0.26), RG(0.36, -3, 0.06)], R=0.18, n=4),
    dict(pts=[RG(-0.02, 180, 0.22), RG(0.12, 186, 0.30), RG(0.24, 191, 0.20), RG(0.31, 194, 0.04)], R=0.13, n=3),
]
PUDDLE = MF(1.17, 0.44, 0.0)

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
for i in range(8):
    abone('gr%d' % i, AP(1.10, 45 * i, 0.06), AP(1.30, 45 * i, 0.06), 'body')      # roots
for ring, (s0, cnt, hl) in enumerate(RINGS):
    for q in range(4):
        h = on(90 * q + 45, s0, -0.3)
        abone('pl%d_%d' % (ring, q), h, h + rad((90 * q + 45) * D) * 0.2, 'body')  # slabs
for i, t in enumerate(TUSKS):
    f = MF(*t['foot'])
    abone('crown%d' % i, f, f + Z * 0.15, 'root')
    abone('tusk%d' % i, f - Z * 0.02, f + Z * 0.2, 'root')
for i, cl in enumerate(CLUSTERS):
    p, n, R = cl[0]
    abone('sac%d' % i, p - n * R * 0.6, p + n * R * 0.6, 'body' if i in (0, 1, 5) else 'root')
abone('drip0', CLUSTERS[0][0][0], CLUSTERS[0][0][0] - Z * 0.15, 'body')
abone('drip1', CLUSTERS[1][0][0], CLUSTERS[1][0][0] - Z * 0.15, 'body')
abone('puddle', PUDDLE, PUDDLE + Z * 0.1, 'root')
for i in range(2):
    A, s, r = FUNGI[4 if i == 0 else 11]
    abone('fun%d' % i, on(A, s, -0.1), on(A, s, 0.1), 'body')
for i, lb in enumerate(LIMBS):
    abone('limb%d' % i, lb['pts'][0], lb['pts'][0] + (lb['pts'][1] - lb['pts'][0]).normalized() * 0.2, 'body')

# ------------------------------------------------------------------ mesh helpers
def ptube(b, pts, nrms, radii, bone_, color, n=10, mat=WOOD, caps=(True, True), capk=1.0, mod=None, k=None):
    """A tube like Builder.tube, but with a surface normal per point instead of one `up`, so that it can follow a
    curved surface without twisting. radii: (across, along the normal); sin(th) > 0 faces the normal."""
    pts, nrms = [V(p) for p in pts], [V(x) for x in nrms]
    radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    if k:
        pts, nrms, radii = cr(pts, k), cr(nrms, k), cr(radii, k)
    m = len(pts)
    cf = color if callable(color) else (lambda t, th, co: color)
    arc = [0.0]
    for p0, p1 in zip(pts, pts[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    circ = max(pi * (max(r[0], 1e-4) + max(r[1], 1e-4)) for r in radii)
    c0 = min(radii[0]) * capk if caps[0] else 0.0
    c1 = min(radii[-1]) * capk if caps[1] else 0.0
    b.charts.append([circ, c0 + arc[-1] + c1, []])
    uvf = lambda i, j: (j / n * circ, c0 + arc[i])
    rings = []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        nr = nrms[i] - tg * nrms[i].dot(tg)
        nr = nr.normalized() if nr.length > 1e-5 else tg.orthogonal().normalized()
        side = tg.cross(nr)
        a, c = max(radii[i][0], 1e-4), max(radii[i][1], 1e-4)
        t = i / (m - 1)
        ring = []
        for j in range(n):
            th = 2 * pi * j / n
            f = mod(t, th) if mod else 1.0
            co = p + side * cos(th) * a * f + nr * sin(th) * c * f
            ring.append(b.vert(co, cf(t, th, co), bone_, t))
        rings.append(ring)
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = (uvf(i, j), uvf(i, j + 1), uvf(i + 1, j + 1), uvf(i + 1, j))
            b.face((rings[i][j], rings[i][j1], rings[i + 1][j1], rings[i + 1][j]), uv, mat, uv)
    for end, on_ in ((0, caps[0]), (m - 1, caps[1])):
        if not on_:
            continue
        sgn = -1 if end == 0 else 1
        tg = (pts[1] - pts[0]).normalized() if end == 0 else (pts[-1] - pts[-2]).normalized()
        t = 0.0 if end == 0 else 1.0
        co = pts[end] + tg * sgn * min(radii[end]) * capk
        pv = b.vert(co, cf(t, pi / 2, co), bone_, t)
        for j in range(n):
            uv = (uvf(end, j), uvf(end, j + 1), ((j + 0.5) / n * circ, 0.0 if end == 0 else c0 + arc[-1] + c1))
            b.face((rings[end][j], rings[end][(j + 1) % n], pv), uv, mat, uv)

def flat(b, vs, uv, mat):
    b.face(vs, uv, mat, uv)
    b.charts[-1][2][-1].smooth = False

def flat_last(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

def slab(b, bone_, A, s, hw, hl, turn, tone, cap, seed):
    """A big jagged slab of bark lying on the mound like a shingle: an irregular polygon of flat facets that follows
    the surface, its downhill edge standing off what lies below, its uphill edge tucked in."""
    rs = random.Random(seed)
    u_ = rs.uniform
    c, N = surf0(A * D, s), nrm(A * D, s)
    Dn = down(A, s) if not cap or s < 0.95 else rad(A * D)
    T = N.cross(Dn).normalized()
    Dn, T = Dn * cos(turn) - T * sin(turn), T * cos(turn) + Dn * sin(turn)
    def place(u, v, l):
        p = c + T * u * hw + Dn * v * hl
        x, um, z = p.dot(O2), p.dot(T2), max(p.z, 0.0)
        if x > 0.3 and mouth_e(um, z, 1.10) < 1:           # keep the opening free: push the corner out to its rim
            lo, hi = 1.0, 30.0
            for _ in range(16):
                g = (lo + hi) / 2
                if mouth_e(um * g, z * g, 1.10) < 1:
                    lo = g
                else:
                    hi = g
            p = MF(x, um * hi, z * hi)
            l += 0.05
        a = atan2(p.y, p.x)
        s2 = s_r(a, hypot(p.x, p.y)) if cap else s_at(a, max(p.z, 0.0))
        return surf0(a, s2) + nrm(a, s2) * l
    m = rs.choice((7, 8, 8, 9, 10))
    lift, tip, ridge = 0.022, u_(0.06, 0.10), u_(0.035, 0.06)
    base = mix(mix(BARK, BARK_R, tone), BARK_G, 0.5 * ss(0.78, 1.0, rs.random()))
    out = []
    for k in range(m):
        th = -2 * pi * (k + u_(-0.3, 0.3)) / m             # clockwise in (u, v): the faces look outward
        rk = u_(0.74, 1.0) * (1.18 if rs.random() < 0.3 else 1.0)
        out.append((cos(th) * rk, sin(th) * rk))
    cu, cv = u_(-0.15, 0.15), u_(-0.2, 0.1)
    b.charts.append([2.5 * hw, 2.5 * hl + 0.09, []])
    uvt = lambda u, v: ((u + 1.25) * hw, (v + 1.25) * hl)
    vo, vi, vk, uo, ui = [], [], [], [], []
    for u, v in out:
        l = lift + tip * (v + 1) / 2
        vo.append(b.vert(place(u, v, l), mix(base, BARK_D, 0.55 + 0.25 * ss(0.2, 1.0, v)), bone_, 0.0)); uo.append(uvt(u, v))
        iu, iv = cu + (u - cu) * 0.55, cv + (v - cv) * 0.55
        vi.append(b.vert(place(iu, iv, l + ridge * u_(0.6, 1.0)), mix(base, BARK_L, u_(0.0, 0.45)), bone_, 0.0)); ui.append(uvt(iu, iv))
        vk.append(b.vert(place(u * 0.86, v * 0.86, -0.05), BARK_DD, bone_, 0.0))
    vc = b.vert(place(cu, cv, lift + tip * (cv + 1) / 2 + ridge * 1.25), mix(base, BARK_L, 0.55), bone_, 0.0)
    for k in range(m):
        k1 = (k + 1) % m
        flat(b, (vo[k], vo[k1], vi[k1], vi[k]), (uo[k], uo[k1], ui[k1], ui[k]), WOOD)
        flat(b, (vi[k], vi[k1], vc), (ui[k], ui[k1], uvt(cu, cv)), WOOD)
        y0 = 2.5 * hl + 0.01
        x0, x1 = k / m * 2.4 * hw, (k + 1) / m * 2.4 * hw
        flat(b, (vo[k1], vo[k], vk[k], vk[k1]), ((x1, y0), (x0, y0), (x0, y0 + 0.07), (x1, y0 + 0.07)), WOOD)

def root(b, ctrl, r0, bone_, tone, n=7, lift=0.5):
    """A root through ctrl: ('s', angle, s) lies on the mound, ('g', angle, radius) on the ground. It keeps its
    thickness until late and then tapers."""
    m = len(ctrl)
    pts, rr = [], []
    for i, c in enumerate(ctrl):
        t = i / (m - 1)
        r = 0.82 * r0 * (1 - t ** 2.8) ** 0.8 + 0.012
        pts.append(on(c[1], c[2], 0.05 + r * (lift if i else -0.6)) if c[0] == 's' else AP(min(c[2], lim(c[1])), c[1], r * 0.8))
        rr.append(r * (1 + 0.14 * sin(5.1 * i + tone * 9)))
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.35 * ss(0.3, 1.0, sin(3 * th + 9 * t + tone * 6)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.6 * ss(0.5, 0.8, noise(th + tone * 6, 3 * t + tone * 6)) * ss(-0.1, 0.7, sin(th)))
        return mix(BARK_DD, c, ss(-0.02, 0.10, co.z))
    b.tube(pts, rr, bone_, col, n=n, k=2 * m + 3, capk=1.6, mat=WOOD,
           mod=lambda t, th: 1 + 0.08 * sin(3 * th + 11 * t + tone * 9) + 0.05 * sin(23 * t + tone * 5))

def sac(b, c, n, R, bone_, i=0):
    """A glowing green sac, a little flattened, in a woody socket: dark at the rim, veined, bright in the middle."""
    ax = n.orthogonal().normalized()
    big = R >= 0.07
    b.blob(c - n * R * 0.2, ax * R * 1.32, R * 1.32, R * 0.55, bone_,
           lambda t, th, co: mix(BARK_DD, mix(BARK_D, MOSS_D, 0.5 * (sin(5 * th + i) > 0.2)), 0.7 * sin(pi * t) * ss(-0.2, 0.8, sin(th))), up=n,
           n=10 if big else 7, k=6 if big else 5)
    def col(t, th, co):
        tone = ss(0.25, 0.9, t) * (0.85 + 0.15 * sin(3 * th + i))
        c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.85 * ss(0.62, 1.0, t))
        vein = ss(0.05, 0.3, abs(sin(2.5 * th + i)) * abs(sin(2.6 * pi * t + i)))
        return mix(SAC_D, c_, 0.45 + 0.55 * max(vein, ss(0.8, 0.95, t)))
    b.blob(c + n * R * 0.12, n * R * 0.78, R, R, bone_, col, up=ax, n=12 if big else 8, k=8 if big else 6, mat=SACM)

# ------------------------------------------------------------------ parts
SS = [0.0, 0.05, 0.11, 0.17, 0.24, 0.31, 0.38, 0.45, 0.52, 0.60, 0.68, 0.76, 0.84, 0.91, 0.96, 0.99]

def build_body(b):
    """The mound's skin with the opening left out; the slabs cover nearly all of it, so it is dark."""
    angs, a = [], -pi
    while a < pi - 2 * D:
        angs.append(a)
        a += (3.0 if abs(adiff(a + 1.5 * D, AM)) < 62 * D else 6.6) * D
    n, m = len(angs), len(SS)
    P0 = [[surf0(a, s) for a in angs] for s in SS]
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + (P0[i][0] - P0[i - 1][0]).length)
    W = 2 * pi * 1.45
    def col(a, s, p):
        c = mix(BARK_DD, mix(BARK_D, MOSS_D, 0.3 + 0.3 * sin(3 * a + PH[6]) * sin(7 * a + 9 * s)), 0.8)
        return mix(c, BARK_D, 0.6 * notch(a))
    b.charts.append([W, per[-1] + 0.12, []])
    vs = [[b.vert(P0[i][j], col(a, s, P0[i][j]), 'body', s) for j, a in enumerate(angs)] for i, s in enumerate(SS)]
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            if any(in_mouth(p) for p in (P0[i][j], P0[i][j1], P0[i + 1][j1], P0[i + 1][j])):
                continue
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, WOOD, uv)
    top = b.vert(surf0(0, 1.0) + Z * 0.004, BARK_DD, 'body', 1.0)
    for j in range(n):
        uv = ((j / n * W, per[-1]), ((j + 1) / n * W, per[-1]), ((j + 0.5) / n * W, per[-1] + 0.1))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], top), uv, WOOD, uv)

NT, NA, NF = 14, 13, 5

def build_tunnel(b):
    """The den's tunnel: a ribbed tube that narrows and bends a little toward the camera, dark brown at the rim and
    bright yellow at its far end; its floor joins the walls along both edges; then the bark lip round the opening."""
    def ramp(f):
        c = mix(CAV_D, CAV_R, ss(0.15, 0.42, f))        # the sun reaches the first third: it stays dark brown
        c = mix(c, CAV_M, ss(0.36, 0.64, f))
        return mix(mix(c, CAV_L, ss(0.58, 0.86, f)), CAV_Y, ss(0.82, 1.0, f))
    def ring(i, x):
        f = i / (NT - 1)
        rib = (0.085 if i % 2 else -0.04) if 0 < i < NT - 1 else 0.0
        w, h = MW * (1 - 0.42 * f ** 1.3) * (1 + rib), MH * (1 - 0.42 * f ** 1.2) * (1 + rib)
        uc, zf = 0.10 * f * f, 0.006 + 0.05 * f + 0.22 * f * f
        pts = []
        for j in range(NA):
            ph = pi * j / (NA - 1)
            pts.append((uc + w * cos(ph) * (1 + 0.04 * sin(2 * ph + 0.9 * i)), zf + h * sin(ph) ** 0.8))
        for j in range(NF):
            pts.append((uc - w + 2 * w * (j + 1) / (NF + 1), zf - 0.004 * sin(pi * (j + 1) / (NF + 1))))
        return [MF(front(u, z) - 0.015 if x is None else x + 0.02 * sin(3 * j + 1.3 * i), u, z) for j, (u, z) in enumerate(pts)]
    rows = [ring(0, None)]
    xmin = min(p.dot(O2) for p in rows[0])
    for i in range(1, NT):
        rows.append(ring(i, xmin - 0.035 - 0.78 * ((i - 1) / (NT - 2)) ** 0.9))
    n = NA + NF
    per = [0.0]
    for i in range(1, NT):
        per.append(per[-1] + (rows[i][NA // 2] - rows[i - 1][NA // 2]).length)
    W = 2.6
    b.charts.append([W, per[-1] + 0.2, []])
    def col(i, j):
        f = i / (NT - 1)
        floor = j >= NA
        c = ramp(clamp(f * 1.05 - (0.06 if floor else 0.0), 0, 1))
        cell = (0.6 if i % 2 == 0 else 0.0) + (0.25 if j % 2 == 0 and not floor else 0.0)
        return mix(c, mix(CAV_D, CAV_R, f), cell * (1 - 0.55 * f))
    vs = [[b.vert(p, col(i, j), 'body', i / (NT - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(NT - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j1], vs[i][j], vs[i + 1][j], vs[i + 1][j1]), (uv[1], uv[0], uv[3], uv[2]), CAVE, (uv[1], uv[0], uv[3], uv[2]))
    c = V((0, 0, 0))
    for p in rows[-1]:
        c += p
    pv = b.vert(c / n - O2 * 0.05, CAV_Y, 'body', 1.0)
    for j in range(n):
        uv = ((j / n * W, per[-1]), ((j + 1) / n * W, per[-1]), ((j + 0.5) / n * W, per[-1] + 0.18))
        b.face((vs[-1][(j + 1) % n], vs[-1][j], pv), (uv[1], uv[0], uv[2]), CAVE, (uv[1], uv[0], uv[2]))
    # the lip: a lumpy rim of dark bark that closes the mound round the opening
    m = 17
    pts, nr, rr = [], [], []
    for i in range(m):
        ph = pi * i / (m - 1)
        p = arch(ph, 1.10)
        a = atan2(p.y, p.x)
        nn = (nrm(a, s_at(a, p.z)) + O2 * 0.6).normalized()
        r = 0.105 * (1 + 0.22 * sin(3.3 * ph + PH[7]) + 0.12 * sin(7 * ph + PH[8]))
        pts.append(p + nn * 0.02 - Z * (0.07 if i in (0, m - 1) else 0)); nr.append(nn); rr.append((r * 1.15, r * 0.85))
    def lcol(t, th, co):
        c = mix(BARK_DD, mix(BARK_D, BARK, 0.6 * ss(0.2, 1.0, sin(th))), ss(-0.6, 0.5, sin(th)) * (0.7 + 0.3 * sin(31 * t + PH[9])))
        return mix(c, MOSS_D, 0.4 * ss(0.55, 0.85, noise(th, 9 * t)))
    ptube(b, pts, nr, rr, 'body', lcol, n=8, k=30, capk=0.5)

def build_slabs(b):
    for s in SLABS:
        slab(b, *s)

def build_tusks(b):
    """Four huge tusks that hold their thickness, curve over the opening and cross; a crown of bark splinters and a few
    stones round each foot."""
    rs = random.Random(11)
    for i, t in enumerate(TUSKS):
        pts = [MF(*p) for p in t['pts']]
        r = t['r']
        ph = rs.uniform(0, 6)
        def col(tt, th, co, ph=ph):
            c = mix(HORN_D, mix(HORN, HORN_L, ss(0.35, 1.0, tt)), ss(0.0, 0.22, tt))
            c = mix(c, HORN_D, 0.4 * ss(0.3, 1.0, sin(th + ph)) * ss(1.0, 0.2, tt))
            return mix(c, HORN_D, 0.3 * ss(0.8, 1.0, sin(37 * tt + ph)))
        b.tube(pts, [(r, r * 0.82), (r * 1.0, r * 0.82), (r * 0.94, r * 0.78), (r * 0.82, r * 0.68), (r * 0.60, r * 0.5), (r * 0.07, r * 0.07)], 'tusk%d' % i, col,
               n=8, k=17, capk=1.5, mat=HORNM, up=O2, mod=lambda tt, th, ph=ph: 1 + 0.06 * sin(2 * th + ph + 5 * tt) + 0.03 * sin(19 * tt + ph))
        f = MF(*t['foot'])
        cnt = 8 if i < 2 else 6
        for k in range(cnt):
            a = 2 * pi * (k + rs.uniform(-0.3, 0.3)) / cnt
            d = rad(a)
            h, w = rs.uniform(0.13, 0.34) * (1.0 if i < 2 else 0.8), rs.uniform(0.06, 0.10)
            base = f + d * (r + 0.05 + rs.uniform(0, 0.05))
            tipp = base + d * h * rs.uniform(0.15, 0.5) + Z * h + tng(a) * rs.uniform(-0.05, 0.05)
            tone = rs.random()
            b.tube([base - Z * 0.04, base.lerp(tipp, 0.55) + d * 0.02, tipp], [(w, w * 0.5), (w * 0.8, w * 0.42), (0.012, 0.01)], 'crown%d' % i,
                   lambda tt, th, co, tone=tone: mix(mix(BARK_D, mix(BARK, BARK_R, tone), ss(0.0, 0.5, tt)), BARK_L, 0.5 * ss(0.5, 1.0, tt) * ss(0.0, 1.0, sin(th))),
                   n=4, up=d, capk=1.0)
            flat_last(b)
        for k in range(3 if i < 2 else 1):                     # stones
            a = rs.uniform(0, 2 * pi)
            c = f + rad(a) * rs.uniform(0.24, 0.34)
            sz = rs.uniform(0.045, 0.075)
            b.blob(V((c.x, c.y, sz * 0.5)), rad(a + 1) * sz * 1.3, sz, sz * 0.75, 'crown%d' % i, mix(ROCK, BARK_D, rs.uniform(0, 0.5)), n=5, k=4)
            flat_last(b)

def build_sacs(b):
    for i, cl in enumerate(CLUSTERS):
        for j, (p, n, R) in enumerate(cl):
            sac(b, p, n, R, 'sac%d' % i, i * 7 + j)

def build_fungi(b):
    """Bracket fungi: flat lobed olive shelves standing out of the flank."""
    for i, (A, s, r) in enumerate(FUNGI):
        out, T = rad(A * D), tng(A * D)
        c = on(A, s, 0.03) + out * r * 0.42
        def col(t, th, co, i=i):
            if sin(th) < -0.15:
                return FUN_D
            edge = max(ss(0.55, 1.0, cos(th)), ss(0.36, 0.5, abs(t - 0.5)))
            return mix(mix(FUN, FUN_D, 0.4 * ss(0.3, 1.0, sin(9 * cos(th) + i))), FUN_L, 0.75 * edge)
        b.tube([c - T * r * cos(pi * (k + 0.5) / 7) for k in range(7)], [(r * 0.9 * sin(pi * (k + 0.5) / 7) ** 0.7, 0.026) for k in range(7)],
               'fun%d' % (0 if i < 10 else 1), col, n=8, up=(Z + out * 0.22).normalized(), capk=0.3,
               mod=lambda t, th, i=i: 1 + 0.13 * sin(5 * pi * t + i) * ss(0.0, 1.0, cos(th)))

def build_limbs(b):
    """Segmented chitin limbs: a dark core under thin faceted bands with a ridge, each band's rear edge standing over
    the next, ending in a claw."""
    rs = random.Random(23)
    NP = 9
    for li, lb in enumerate(LIMBS):
        name, R0, ns = 'limb%d' % li, lb['R'], lb['n']
        path = cr(lb['pts'], 4 * ns + 1)
        b.tube(path, [R0 * 0.86 * (1 - 0.6 * (i / (4 * ns)) ** 1.3) for i in range(4 * ns + 1)], name, CH_DD, n=6, mat=CHITIN, capk=0.6)
        for k in range(ns):
            t = (k + 0.5) / ns
            i0 = 4 * k + 2
            p, tg = path[i0], (path[i0 + 1] - path[i0 - 1]).normalized()
            up = (Z - tg * Z.dot(tg)).normalized()
            side = tg.cross(up)
            R = R0 * (1 - 0.55 * t ** 1.3)
            Ls = (path[4 * k + 4] - path[4 * k]).length
            tone = rs.random()
            base = mix(CH_G, CH_T, tone)
            rowdef = ((-0.62, 0.84, mix(base, CH_DD, 0.6)), (0.0, 1.06, base), (0.62, 1.06, mix(base, CH_E, 0.35)), (0.80, 0.86, CH_DD))
            W, Hh = 4.0 * R, 1.62 * Ls
            b.charts.append([W, Hh, []])
            rows = []
            for ri, (dx, rf, c) in enumerate(rowdef):
                row = []
                for j in range(NP):
                    phi = (-105 + 210 * j / (NP - 1)) * D
                    rr = R * rf * (1.10 if j == NP // 2 and ri < 3 else 1.0)
                    jag = 0.10 * Ls * cos(phi) if ri == 2 else 0.0
                    co = p + tg * (dx * Ls + jag) + (side * sin(phi) + up * cos(phi)) * rr
                    cc = mix(c, CH_L, 0.45) if j == NP // 2 and ri == 1 else c
                    row.append(b.vert(co, cc, name, t))
                rows.append(row)
            ys = (0.0, 0.67 * Ls, 1.40 * Ls, 1.6 * Ls)
            for ri in range(3):
                for j in range(NP - 1):
                    uv = ((j / 8 * W, ys[ri]), ((j + 1) / 8 * W, ys[ri]), ((j + 1) / 8 * W, ys[ri + 1]), (j / 8 * W, ys[ri + 1]))
                    if ri < 2:
                        b.face((rows[ri][j], rows[ri][j + 1], rows[ri + 1][j + 1], rows[ri + 1][j]), uv, CHITIN, uv)
                    else:
                        b.face((rows[2][j], rows[2][j + 1], rows[3][j + 1], rows[3][j]), uv, CHITIN, uv)
        e, tg = path[-1], (path[-1] - path[-3]).normalized()
        b.tube([e - tg * 0.08, e + tg * 0.05 - Z * 0.01, e + tg * 0.15 - Z * 0.06], [R0 * 0.36, R0 * 0.26, 0.01], name,
               lambda t, th, co: mix(CH_T, CH_DD, ss(0.0, 0.7, t)), n=5, k=5, capk=1.5, mat=CHITIN)

def drip(b, pts, w, bone_):
    cs = lambda t, th, co: mix(SLIME_D, SLIME_L, 0.3 + 0.7 * ss(-0.3, 0.9, sin(th)) * (0.6 + 0.4 * t))
    m = len(pts)
    b.tube(pts, [(w * (1.0 if i == 0 else 0.55 if i < m - 1 else 1.0), 0.016 if i < m - 1 else 0.022) for i in range(m)], bone_, cs, n=6, k=2 * m + 1,
           capk=0.7, mat=SLIMEM, up=V((pts[0].x, pts[0].y, 0.6)))

def build_slime(b):
    rs = random.Random(31)
    for ci, name in ((0, 'drip0'), (1, 'drip1')):
        for j, (p, n, R) in enumerate(CLUSTERS[ci][:2]):
            a = atan2(p.y, p.x) / D + rs.uniform(-5, 5)
            s = s_at(a * D, p.z) - R * 0.5
            ln = rs.uniform(0.06, 0.13)
            drip(b, [on(a, s - ln * q, 0.075 - 0.02 * q) for q in (0.0, 0.35, 0.7, 1.0)], 0.028, name)
    # the puddle before the right foot: an irregular outline, darker at the edge; a strand runs to it from the crown
    m = 20
    b.charts.append([0.5, 0.5, []])
    PD, PL = L(0.10, 0.20, 0.03), L(0.34, 0.52, 0.09)
    cv = b.vert(PUDDLE + Z * 0.018, PL, 'puddle', 0.0)
    rings = []
    for q, zz, c in ((0.55, 0.014, mix(PD, PL, 0.6)), (1.0, 0.003, PD)):
        ring = []
        for k in range(m):
            a = 2 * pi * k / m
            r = 0.16 * q * (1 + 0.20 * sin(2 * a + 1) + 0.13 * sin(3 * a + 2) + 0.07 * sin(5 * a))
            ring.append((b.vert(PUDDLE + rad(a) * r + Z * zz, c, 'puddle', q), (0.25 + r * cos(a), 0.25 + r * sin(a))))
        rings.append(ring)
    for k in range(m):
        k1 = (k + 1) % m
        (a0, ua0), (a1, ua1), (b0, ub0), (b1, ub1) = rings[0][k], rings[0][k1], rings[1][k], rings[1][k1]
        b.face((a0, a1, cv), (ua0, ua1, (0.25, 0.25)), SLIMEM, (ua0, ua1, (0.25, 0.25)))
        b.face((b0, b1, a1, a0), (ub0, ub1, ua1, ua0), SLIMEM, (ub0, ub1, ua1, ua0))

def build_roots(b):
    rs = random.Random(77)
    R_ = lambda A: Ro(A * D)
    def g(A, d): return ('g', A, R_(A) + d)
    spec = [   # (control points, radius)
        ([('s', -150, 0.34), ('s', -153, 0.20), ('s', -157, 0.07), g(-160, 0.12), g(-166, 0.30), g(-171, 0.44), g(-175, 0.47), g(-176, 0.40)], 0.10),
        ([g(-160, 0.12), g(-155, 0.26), g(-153, 0.40), g(-156, 0.47)], 0.06),
        ([('s', -135, 0.22), ('s', -137, 0.08), g(-139, 0.10), g(-143, 0.25), g(-148, 0.36), g(-146, 0.44)], 0.085),
        ([g(-139, 0.10), g(-133, 0.20), g(-128, 0.33), g(-124, 0.36)], 0.055),
        ([('s', -170, 0.27), ('s', -174, 0.10), g(-178, 0.10), g(-184, 0.24), g(-187, 0.40), g(-183, 0.46)], 0.09),
        ([('s', -122, 0.13), g(-121, 0.08), g(-117, 0.22), g(-113, 0.34), g(-115, 0.42)], 0.07),
        ([('s', 40, 0.62), ('s', 31, 0.47), ('s', 25, 0.30), ('s', 22, 0.12), g(21, 0.10), g(25, 0.30), g(31, 0.40), g(34, 0.34)], 0.095),
        ([('s', 25, 0.30), ('s', 33, 0.20), ('s', 39, 0.07), g(42, 0.18), g(47, 0.30)], 0.06),
        ([('s', 158, 0.30), ('s', 161, 0.12), g(163, 0.10), g(168, 0.26), g(170, 0.42), g(166, 0.47)], 0.085),
    ]
    for A in (58, 73, 104, 122, 141, 212, 228):                # plainer roots round the back
        way = rs.choice((-1, 1))
        a2, a3 = A + way * rs.uniform(2, 8), A + way * rs.uniform(5, 16)
        d = rs.uniform(0.25, 0.5)
        spec.append(([('s', A, 0.14), ('s', A + way * 1.5, 0.04), g(a2, 0.10), g((a2 + a3) / 2, 0.1 + d / 2), g(a3, 0.1 + d), g(a3 - way * 4, 0.06 + d)], rs.uniform(0.07, 0.11)))
        if rs.random() < 0.6:
            fk = -way * rs.uniform(10, 18)
            spec.append(([g(a2, 0.08), g(a2 + fk * 0.5, 0.2), g(a2 + fk, rs.uniform(0.25, 0.4))], 0.055))
    for ctrl, r0 in spec:
        root(b, ctrl, r0, 'gr%d' % sector(ctrl[0][1]), rs.random(), n=7 if r0 > 0.065 else 6)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((clamp(w.x, -LIM, LIM), clamp(w.y, -LIM, LIM), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_body(b)
    build_tunnel(b)
    build_slabs(b)
    build_tusks(b)
    build_sacs(b)
    build_fungi(b)
    build_limbs(b)
    build_slime(b)
    build_roots(b)

# ------------------------------------------------------------------ clips
GRN = ['gr%d' % i for i in range(8)]
PLN = ['pl%d_%d' % (r, q) for r in range(4) for q in range(4)]
TUN, CRN = ['tusk%d' % i for i in range(4)], ['crown%d' % i for i in range(4)]
SACN = ['sac%d' % i for i in range(len(CLUSTERS))]
DRN = ['drip0', 'drip1']
LMN = ['limb%d' % i for i in range(len(LIMBS))]
SCALED = ['body', 'puddle', 'fun0', 'fun1'] + GRN + PLN + TUN + CRN + SACN + DRN + LMN
MOVED = PLN + TUN + LMN + ['fun0', 'fun1']
OFF = (0.01, 0.01, 0.01)
TAX = [TURN @ O2, TURN @ O2, TURN @ O2, TURN @ O2]

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def arot(ax, a): return Matrix.Rotation(a, 4, ax)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.005 * br, 1 + 0.022 * br, 1 + 0.005 * br)                  # the mound breathes
    for i, n in enumerate(TUN):                                                    # the tusks sway a little
        sg = -1 if i % 2 == 0 else 1
        fk[n] = (arot(TAX[i], sg * 0.014 * sin(w - 0.6 * i)), (0, 0, 0))
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin(w + 2.1 * i))
    for i, n in enumerate(('fun0', 'fun1')):
        fk[n] = (Rz(0.012 * sin(w + 1.4 * i)), (0, 0, 0))
        sc[n] = uni(1 + 0.012 * sin(w + 0.7 + i))
    for i, n in enumerate(LMN):
        fk[n] = (Rz(0.016 * sin(w + 0.5 + 1.9 * i)), (0, 0, 0))
    for i, n in enumerate(DRN):
        sc[n] = 1 + 0.07 * sin(w + 0.4 + 1.3 * i)
    sc['puddle'] = uni(1 + 0.04 * sin(w + 2.0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def gs(f, t0, dur, lo=0.02, over=1.07):
    return OFF if f < t0 else uni(grow(f, t0, dur, lo, over))

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(GRN):                                                    # roots creep out first
        sc[n] = uni(grow(f, 0.8 * ((k * 3) % 8), 14, 0.02, 1.03))
    xy = curve([(0, 0.70, 's'), (24, 1.02, 's'), (32, 1.0, 's')], f)               # the bud swells into the mound
    sc['body'] = (xy, curve([(2, 0.10, 's'), (26, 1.07, 's'), (34, 1.0, 's')], f), xy)
    for r in range(4):                                                             # the slabs push out, ring by ring from the ground
        for q in range(4):
            n = 'pl%d_%d' % (r, q)
            t0 = 3 + 5.5 * r + 1.6 * ((q * 3 + r) % 4)
            sc[n] = gs(f, t0, 11, 0.35, 1.04)
            d = TURN @ rad((90 * q + 45) * D)
            fk[n] = (I4, tuple(d * curve([(t0, -0.26, 's'), (t0 + 9, 0.012, 'o'), (t0 + 11, 0.0, 's')], f)))
    for k, n in enumerate(CRN):                                                    # splinter crowns break the ground
        sc[n] = gs(f, 14 + 3 * k, 10, 0.05, 1.1)
    for k, n in enumerate(TUN):                                                    # the tusks grow and lean in to cross
        t0 = 22 + 5 * k
        sc[n] = gs(f, t0, 22, 0.04, 1.03)
        sg = -1 if k % 2 == 0 else 1
        fk[n] = (arot(TAX[k], sg * curve([(t0, 0.5, 's'), (t0 + 20, -0.02, 'o'), (t0 + 23, 0.0, 's')], f)), (0, 0, 0))
    for k, n in enumerate(('fun0', 'fun1')):
        sc[n] = gs(f, 36 + 5 * k, 12, 0.05, 1.08)
    for k, n in enumerate(LMN):
        t0 = 40 + 4 * k
        sc[n] = gs(f, t0, 14, 0.05, 1.04)
        fk[n] = (Rz(curve([(t0, -0.35, 's'), (t0 + 14, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(SACN):                                                   # the sacs swell and light
        sc[n] = gs(f, 44 + 2.6 * ((k * 2) % len(SACN)), 10, 0.05, 1.18)
    for k, n in enumerate(DRN):
        t0 = 60 + 2 * k
        sc[n] = OFF if f < t0 else (lambda s: (1.0, s, 1.0))(curve([(t0, 0.03, 's'), (t0 + 8, 1.0, 'i')], f))
    sc['puddle'] = gs(f, 64, 7, 0.05, 1.0)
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

# The projected paint leaves the chitin paler than the artwork's plates: darken the chitin's texels after the bake.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            pts = [(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices]
            dr.polygon(pts, fill=255, outline=255)
    dark = im.point(lambda v: int(v * CHITIN_DARKEN))
    Image.composite(dark, im, mask).save(path)

CHITIN_DARKEN = 0.8
buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The segmented chitin limbs are dark: deep teal-green with a little bronze, almost black in the gaps; they must stay as dark as rendered, never pale, grey '
        'or blue-white. The glowing tunnel (dark brown at its rim, orange and then bright yellow deep inside), the round green sacs and the green slime glow '
        'exactly as rendered: keep their shapes and colours and paint nothing over them; keep the tunnel an open hole. Keep every bark slab, tusk, root, '
        'fungus, sac and limb exactly where the render shows it and add no parts: no extra tusks, slabs, sacs, limbs, leaves or openings.')
UNIT = dict(
    slug='behemoth_den_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/behemoth_den_dome_idle.png',
    describe='a cavernous living den of an insect-and-forest swarm: a low lumpy mound shingled with big jagged overlapping slabs of warm brown bark; at one side a deep cave tunnel glowing orange inside under two arches of four huge crossed ivory bone tusks that stand in crowns of bark splinters; segmented dark teal-green chitin limbs with claws beside the tusk feet; clusters of round glowing green sacs in woody sockets on the top, the flank and at the feet; a column of olive-green bracket fungi down one flank; green slime drips and a slime puddle; thick mossy roots sprawling over the ground',
    paint_style='hand-painted organic fantasy creature-hive look: warm red-brown bark slabs with deep grain, cracks, chipped lighter edges, grey weathered patches and dark shadow in the gaps between slabs; ivory tusks with fine cracks, brown stains at their bases; dark teal-green iridescent chitin with a faint sheen; olive bracket fungi with pale rims and fine gills; dark brown twisting roots with moss, fine rootlets and grass tufts at the ground; stretched yellow-green slime. Rich dark saturated colours and strong contrast. Matte wood and moss, wet gloss only on slime. Nothing metallic, nothing mechanical, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
