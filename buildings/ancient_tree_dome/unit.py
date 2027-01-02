"""Ancient Tree Dome (Sylvan Swarm main base, footprint 5 x 5 cells = 5 x 5 m): a broad hollow tree stump of
individually sized staves with a ragged broken rim and root buttresses that reach the footprint's edge. Inside lies a
mound of roots and glowing green sacs; a dark green segmented body runs over it under a row of large overlapping
chitin plates and ends above a dark cave mouth with claws in the gap of the wall. Bracket fungi and amber sit on the
rim, sac clusters between the roots.
Run: ../../kit/unit.sh buildings/ancient_tree_dome stills clip=Idle clip=Construct

The model is laid out in a local frame whose +x points at the cave mouth, and turned by A0 about the vertical so the
mouth and the plate row show from the game camera as in the artwork; the flanks differ, so there is a 'left' paint
view. Every shape is irregular on purpose: the layout tables below come from one seeded random generator and a smooth
noise function, so the build is reproducible. Sacs, amber, slime and the cave are vertex-coloured, unpainted
materials (several tones per sac), so the clips work with bones alone."""
import sys, os, json, random
from math import exp, hypot, atan2, degrees
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(4711)
A0 = radians(-40)                 # the local frame's turn about the vertical (the mouth looks along local +x)
EDGE = 2.47                       # half the footprint, less a margin

# ------------------------------------------------------------------ colours and materials
BARK = L(0.36, 0.23, 0.13); BARK_D = L(0.17, 0.10, 0.06); BARK_L = L(0.47, 0.32, 0.19)
CUT = L(0.68, 0.53, 0.33); CUT_D = L(0.50, 0.37, 0.22); HOLLOW = L(0.09, 0.06, 0.04)
MOSS = L(0.26, 0.36, 0.10); MOSS_D = L(0.14, 0.20, 0.06)
MOUND = L(0.33, 0.27, 0.11); MOUND_D = L(0.15, 0.12, 0.05); ROOT = L(0.38, 0.25, 0.13); ROOT_D = L(0.20, 0.12, 0.07)
PLATE = L(0.52, 0.30, 0.17); PLATE_L = L(0.68, 0.45, 0.27); PLATE_D = L(0.26, 0.13, 0.09); PLATE_V = L(0.36, 0.22, 0.30)
BODY = L(0.07, 0.19, 0.13); BODY_L = L(0.20, 0.42, 0.30); BODY_V = L(0.19, 0.11, 0.19)
CLAW = L(0.20, 0.11, 0.12); CLAW_L = L(0.50, 0.36, 0.28); FANG = L(0.74, 0.62, 0.42)
FUNG = L(0.52, 0.30, 0.15); FUNG_L = L(0.70, 0.50, 0.30); FUNG_D = L(0.30, 0.16, 0.08)
SAC_D = L(0.03, 0.15, 0.04); SAC_M = L(0.15, 0.46, 0.08); SAC_L = L(0.46, 0.80, 0.16); SAC_H = L(0.78, 0.95, 0.42)
AMB_D = L(0.42, 0.13, 0.02); AMB_M = L(0.84, 0.38, 0.03); AMB_L = L(1.0, 0.68, 0.16)
SLIME_C = L(0.42, 0.72, 0.10); SLIME_D = L(0.20, 0.42, 0.06); VINE = L(0.30, 0.40, 0.12)
WOOD, CHITIN, SAC, AMBERM, SLIME, CAVE = range(6)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),                                   # bark, roots, mound, fungi: soft and matte
    dict(name='Chitin', rough=0.42, coat=0.35),                               # plates, body, claws: a slight gloss
    dict(name='Sac', rough=0.25, coat=0.7, emit=0.22, paint=False),           # glowing green sacs, toned by vertex colour
    dict(name='Amber', rough=0.2, coat=0.8, emit=0.18, paint=False),           # glowing amber, toned by vertex colour
    dict(name='Slime', rough=0.12, coat=1.0, emit=0.12, paint=False),         # wet slime
    dict(name='Cave', rough=1.0, coat=0.0, paint=False),                      # the mouth's inside stays dark
]

# ------------------------------------------------------------------ local frame, noise
def Q(r, a, z):
    """Point at radius r, local angle a (0 = toward the mouth) and height z."""
    return P(r, a + A0, z)

def LW(x, y, z):
    """Local (x toward the mouth, y to its left, z up) to world."""
    c, s = cos(A0), sin(A0)
    return V((x * c - y * s, x * s + y * c, z))

def WL(co):
    c, s = cos(A0), sin(A0)
    return V((co.x * c + co.y * s, -co.x * s + co.y * c, co.z))

def rad(a): return V((cos(a + A0), sin(a + A0), 0))
def tanv(a): return V((-sin(a + A0), cos(a + A0), 0))

def lim(a, m=0.0):
    """Largest radius at local angle a that stays inside the footprint, less m."""
    w = a + A0
    return EDGE / max(abs(cos(w)), abs(sin(w))) - m

def fit(p, m=0.0):
    """The world point p pulled inside the footprint and above the ground."""
    p = V(p)
    k = max(abs(p.x), abs(p.y)) / (EDGE - m)
    if k > 1:
        p.x, p.y = p.x / k, p.y / k
    p.z = max(p.z, 0.0)
    return p

def _dirs(seed):
    r = random.Random(seed)
    return [(V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))), r.uniform(0, 2 * pi)) for _ in range(6)]
_NS = [_dirs(100 + s) for s in range(10)]

def noise(p, f=1.0, s=0):
    """Smooth noise of a point, roughly -1..1; f is the spatial frequency, s picks one of ten fields."""
    return sum(sin(d.dot(p) * f + ph) for d, ph in _NS[s % 10]) / 2.6

def lumps(amp, seed):
    """A tube's mod function: irregular bulges along and around it."""
    r = random.Random(seed)
    ph = [r.uniform(0, 6.28) for _ in range(4)]
    return lambda t, th: 1 + amp * (sin(5.3 * t + ph[0]) * cos(th + ph[1]) + 0.6 * sin(11 * t + ph[2]) * cos(2 * th + ph[3]))

# ------------------------------------------------------------------ generic solids
def loft(b, rings, bone, color, mat=0, caps=(True, True), sharp=()):
    """A skin over closed loops of points (all of the same length). color is a linear RGB tuple or
    fn(t along the loops, u around the loop, position); sharp lists loop indices whose lengthwise edges stay hard."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = color if callable(color) else (lambda t, u, co: color)
    big = max(rings, key=lambda r: sum((r[j] - r[j - 1]).length for j in range(n)))
    per = [0.0]
    for j in range(n):
        per.append(per[-1] + (big[(j + 1) % n] - big[j]).length)
    cen = [sum(r, V((0, 0, 0))) / n for r in rings]
    arc = [0.0]
    for i in range(m - 1):
        arc.append(arc[-1] + max(max((rings[i + 1][j] - rings[i][j]).length for j in range(0, n, max(1, n // 6))), 1e-4))
    cd = per[-1] / 6
    c0, c1 = (cd if caps[0] else 0.0), (cd if caps[1] else 0.0)
    b.charts.append([per[-1], c0 + arc[-1] + c1, []])
    vs = [[b.vert(p, cf(i / (m - 1), j / n, p), bone, i / (m - 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((per[j], c0 + arc[i]), (per[j + 1], c0 + arc[i]), (per[j + 1], c0 + arc[i + 1]), (per[j], c0 + arc[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
            if j in sharp:
                b.bm.edges.get((vs[i][j], vs[i + 1][j])).smooth = False
    for end, on in ((0, caps[0]), (m - 1, caps[1])):
        if not on:
            continue
        t = end / (m - 1)
        pv = b.vert(cen[end], cf(t, 0.5, cen[end]), bone, t)
        y0, y1 = (c0, 0.0) if end == 0 else (c0 + arc[-1], c0 + arc[-1] + c1)
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((per[j], y0), (per[j + 1], y0), ((per[j] + per[j + 1]) / 2, y1))
            b.face((vs[end][j], vs[end][j1], pv), uv, mat, uv)
            b.bm.edges.get((vs[end][j], vs[end][j1])).smooth = False

def dome(b, c, nrm, r, h, bone, color, mat=0, n=12, k=6, r2=None, ax=None, lump=0.10, seed=0, sink=0.3):
    """A lumpy closed cap on a surface: centre c, outward normal nrm, radius r along ax and r2 across, height h.
    color is a tuple or fn(t from the rim 0 to the top 1, u around, position)."""
    c, nrm = V(c), V(nrm).normalized()
    ax = nrm.orthogonal() if ax is None else V(ax) - nrm * V(ax).dot(nrm)
    ax = ax.normalized()
    ay = nrm.cross(ax)
    r2 = r if r2 is None else r2
    rings = []
    for i in range(k):
        ph = -sink + (pi / 2 * 0.92 + sink) * i / (k - 1)
        ring = []
        for j in range(n):
            th = 2 * pi * j / n
            f = 1 + lump * noise(V((cos(th) * 2, sin(th) * 2, seed * 1.37 + i * 0.25)), 1.0, seed)
            ring.append(c + (ax * cos(th) * r + ay * sin(th) * r2) * (cos(ph) * f) + nrm * (h * sin(ph)))
        rings.append(ring)
    loft(b, rings, bone, color, mat=mat)

# ------------------------------------------------------------------ the stump wall
def r_mid(a):
    """Plan outline of the middle of the wall: a lumpy, slightly oval ring."""
    return 1.86 + 0.08 * noise(V((cos(a), sin(a), 0)), 2.0, 0) + 0.04 * cos(2 * a + 0.6)

def r_out(a, z):
    """Outer face of the wall: flaring toward the ground, lumpy, inside the footprint."""
    return min(r_mid(a) + 0.15 + 0.30 * exp(-z / 0.55) + 0.045 * noise(Q(1.9, a, z), 2.6, 1), lim(a))

def r_in(a, z, top):
    return r_mid(a) - 0.19 - 0.08 * (1 - z / top)

def key_h(deg):
    """Height of the wall by local angle: low in front beside the gap, tallest at the back, a notch in it."""
    K = [(45, 2.05), (72, 1.95), (100, 2.25), (124, 2.55), (150, 1.85), (172, 2.50), (200, 2.15), (235, 1.90), (262, 1.62), (290, 1.42), (330, 1.32)]
    for (d0, h0), (d1, h1) in zip(K, K[1:]):
        if deg <= d1:
            return h0 + (h1 - h0) * (deg - d0) / (d1 - d0)
    return K[-1][1]

GAP = (45.0, 330.0)               # the wall stands between these local angles; the mouth lies in the gap
STAVES = []
_a = GAP[0]
while _a < GAP[1] - 1:
    _w = RNG.uniform(17, 29)
    if GAP[1] - (_a + _w) < 13:
        _w = GAP[1] - _a
    STAVES.append(dict(a0=radians(_a), a1=radians(_a + _w), H=key_h(_a + _w / 2) + RNG.uniform(-0.10, 0.10), tilt=RNG.uniform(-0.07, 0.07),
                       split=RNG.choice([2, 2, -0.25, 0.3]), step=RNG.uniform(0.10, 0.30), lean=RNG.uniform(-0.03, 0.07),
                       crack=RNG.uniform(0.05, 0.14), cut=RNG.uniform(-0.10, 0.05)))
    _a += _w

def stave_at(a):
    """Index of the stave at local angle a (radians, 0..2 pi)."""
    return min(range(len(STAVES)), key=lambda i: abs((STAVES[i]['a0'] + STAVES[i]['a1']) / 2 - a))

def bark_col(co, dark=0.0):
    c = mix(BARK_D, BARK, 0.55 + 0.55 * noise(co, 3.0, 2))
    c = mix(c, BARK_L, 0.35 * ss(0.2, 0.9, noise(co, 5.0, 3)))
    if co.z < 1.0:
        c = mix(c, mix(MOSS_D, MOSS, 0.5 + 0.5 * noise(co, 6.0, 5)), 0.8 * ss(0.45, 0.8, noise(co, 1.9, 4)) * ss(1.2, 0.5, co.z))
    c = mix(c, BARK_D, 0.6 * ss(0.25, 0.0, co.z))
    return mix(c, BARK_D, dark)

FO = (0.0, 0.07, 0.17, 0.30, 0.44, 0.58, 0.72, 0.85, 0.94, 0.985, 1.0)     # heights of the outer face, as fractions of the top
FI = (1.0, 0.985, 0.88, 0.68, 0.42, 0.15)                                  # and of the inner face, going down

def stave(b, i, cols=13):
    S = STAVES[i]
    ac, half = (S['a0'] + S['a1']) / 2, (S['a1'] - S['a0']) / 2
    nO = len(FO)

    def col(t, u, co):
        j = round(u * (nO + len(FI) + 1))
        if j in (nO - 1, nO):                    # the broken top: pale split wood
            return mix(CUT_D, CUT, 0.5 + 0.6 * noise(co, 7.0, 6))
        if j > nO:
            return mix(HOLLOW, BARK_D, 0.5 * ss(0.6, 1.0, co.z / S['H']))
        return bark_col(co, 0.7 * ss(0.7, 1.0, abs(2 * t - 1)) * ss(0.3, 0.8, co.z / S['H']))
    rings = []
    for c in range(cols):
        u = 2 * c / (cols - 1) - 1
        top = S['H'] + S['tilt'] * u - (S['step'] if u > S['split'] else 0.0) + 0.03 * noise(V((ac * 5 + u, 0, 0)), 4.0, 7)
        ang = lambda f: ac + u * half * (1.012 - S['crack'] * ss(0.5, 1.0, f))
        ring = [Q(r_out(ang(f), top * f) + S['lean'] * f * f, ang(f), top * f) for f in FO]
        ring += [Q(r_in(ang(f), top * f, top) + S['lean'] * f * f, ang(f), top * f + (S['cut'] if f > 0.98 else 0.0) * (1.0 if f == 1.0 else 0.8)) for f in FI]
        ring.append(Q(r_in(ang(0), 0, top), ang(0), 0))
        rings.append(ring)
    loft(b, rings, 'st%d' % i, col, mat=WOOD, sharp=(nO - 1, nO))

# ------------------------------------------------------------------ root buttresses
ROOTS = []
_a = GAP[0] + 2.0
while _a < GAP[1] + 1:
    a = radians(_a)
    da = radians(RNG.uniform(-7, 7))
    ROOTS.append(dict(a=a, da=da, hb=RNG.uniform(0.95, 1.60), Rt=min(lim(a + da), 3.05) * RNG.choice([1.0, 1.0, 1.0, 0.93, 0.86]) - 0.05,
                      w=RNG.uniform(0.85, 1.2)))
    _a += RNG.uniform(17, 27)
ROOTS[0]['hb'], ROOTS[-1]['hb'] = 1.25, 1.0
TWIGS = [dict(a=(r0['a'] + r1['a']) / 2 + radians(RNG.uniform(-4, 4)), da=radians(RNG.uniform(-10, 10)), k=RNG.uniform(0.45, 0.8))
         for r0, r1 in zip(ROOTS, ROOTS[1:])]

def root_pts(R):
    a, da, hb, Rt = R['a'], R['da'], R['hb'], R['Rt']
    r0 = r_mid(a) + 0.06
    return [Q(r0, a, hb), Q(r0 + (Rt - r0) * 0.30, a + da * 0.3, hb * 0.50), Q(r0 + (Rt - r0) * 0.68, a + da * 0.7, 0.20), Q(Rt, a + da, 0.06)]

def roots(b):
    for i, R in enumerate(ROOTS):
        w = R['w']
        b.tube(root_pts(R), [(0.15 * w, 0.42), (0.17 * w, 0.38), (0.16 * w, 0.24), (0.09 * w, 0.065)], 'rt%d' % i,
               lambda t, th, co: bark_col(co, 0.5 * ss(0.3, -0.6, sin(th))), n=12, k=11, e=2.0, mod=lumps(0.07, i), mat=WOOD, capk=0.5)
    for i, T in enumerate(TWIGS):
        a, da = T['a'], T['da']
        r0 = r_out(a, 0.3) - 0.10
        r1 = min(r0 + 0.25 + 0.55 * T['k'], lim(a + da, 0.06))
        b.tube([Q(r0, a, 0.42 * T['k'] + 0.12), Q((r0 + r1) / 2, a + da * 0.5, 0.14), Q(r1, a + da, 0.04)],
               [(0.12, 0.14), (0.10, 0.09), (0.045, 0.035)], 'root', lambda t, th, co: bark_col(co, 0.2), n=8, k=7, e=2.3,
               mod=lumps(0.08, 40 + i), mat=WOOD, capk=0.5)

# ------------------------------------------------------------------ the mound, the body and its plates
MR = 1.86

def mound_z(x, y):
    """Height of the mound over the local point (x, y): a lumpy dome, dented where the snout lies."""
    r = hypot(x, y)
    s = min(r / MR, 1.0)
    h = 1.85 * (1 - s ** 2.3) ** 0.62 * (1 + 0.09 * noise(V((x, y, 0)), 1.5, 8) + 0.04 * noise(V((x, y, 0)), 3.6, 9))
    return h * (1 - 0.94 * exp(-(atan2(y, x) / 0.42) ** 4) * ss(0.95, 1.30, r))

def mound_n(x, y):
    e = 0.03
    return V((mound_z(x - e, y) - mound_z(x + e, y), mound_z(x, y - e) - mound_z(x, y + e), 2 * e)).normalized()

def MP(x, y, off=0.0):
    """World point on the mound over local (x, y), off metres out along the surface normal."""
    n = mound_n(x, y)
    return LW(x + n.x * off, y + n.y * off, mound_z(x, y) + n.z * off)

def MN(x, y):
    n = mound_n(x, y)
    return LW(n.x, n.y, n.z)

def mound_col(t, u, co):
    l = WL(co)
    c = mix(MOUND_D, MOUND, 0.5 + 0.6 * noise(co, 2.6, 3))
    c = mix(c, mix(MOSS_D, MOSS, 0.5), 0.6 * ss(0.2, 0.8, noise(co, 1.7, 4)))
    return mix(c, HOLLOW, ss(0.70, 0.97, hypot(l.x, l.y) / MR))

def mound(b):
    rings = []
    for s in (0.05, 0.13, 0.24, 0.35, 0.46, 0.56, 0.65, 0.73, 0.80, 0.86, 0.91, 0.95, 0.98, 1.0):
        rings.append([LW(MR * s * cos(th), MR * s * sin(th), mound_z(MR * s * cos(th), MR * s * sin(th)))
                      for th in (2 * pi * j / 72 for j in range(72))])
    loft(b, rings, 'mound', mound_col, mat=WOOD)

BODY_PTS = [(-1.50, 0.30, 0.80), (-0.95, 0.58, 1.46), (-0.20, 0.62, 1.74), (0.55, 0.44, 1.68), (1.10, 0.22, 1.56), (1.55, 0.06, 1.44), (1.98, 0.0, 1.30)]
BODY_RAD = [(0.32, 0.22), (0.52, 0.34), (0.64, 0.40), (0.64, 0.40), (0.57, 0.36), (0.50, 0.32), (0.40, 0.26)]
_BP = cr([LW(*p) for p in BODY_PTS], 201)
_BR = cr([V(r) for r in BODY_RAD], 201)

def body_at(t):
    """Centre, tangent, across axis, normal and radii of the body at t = 0 (tail, at the back) .. 1 (head)."""
    i = max(1, min(199, round(t * 200)))
    tg = (_BP[i + 1] - _BP[i - 1]).normalized()
    nr = (Z - tg * Z.dot(tg)).normalized()
    return _BP[i], tg, tg.cross(nr), nr, _BR[i]

NSEG = 15

def body(b):
    def mod(t, th):
        return 1 + 0.02 * sin(3 * th + 20 * t) - 0.13 * (1 - abs(sin(t * pi * NSEG))) ** 2.5

    def col(t, th, co):
        crest = abs(sin(t * pi * NSEG))
        c = mix(BODY, BODY_L, 0.7 * crest ** 3 * ss(-0.2, 0.8, sin(th)))
        c = mix(c, BODY_V, 0.5 * ss(0.1, 0.8, noise(co, 2.4, 6)))
        return mix(c, HOLLOW, 0.8 * (1 - crest) ** 3)
    b.tube(_BP[::4], _BR[::4], 'body', col, n=20, up=Z, e=2.2, mod=mod, mat=CHITIN, capk=0.5)

NPL = 7
PLATES = []
for _i in range(NPL):
    _t = 0.10 + 0.84 * _i / (NPL - 1) + RNG.uniform(-0.012, 0.012)
    _p, _tg, _ac, _nr, _r = body_at(_t)
    _yaw, _roll = radians(RNG.uniform(-9, 9)), radians(RNG.uniform(-7, 7))
    _tg2 = (_tg * cos(_yaw) + _ac * sin(_yaw)).normalized()
    _ac2 = (_ac * cos(_yaw) - _tg * sin(_yaw)).normalized()
    _nr2 = (_nr * cos(_roll) + _ac2 * sin(_roll)).normalized()
    _ac2 = _tg2.cross(_nr2)
    PLATES.append(dict(base=_p + _nr * (_r[1] + 0.035) + _ac * RNG.uniform(-0.05, 0.05), tg=_tg2, ac=_ac2, nr=_nr2,
                       W=(0.46, 0.60, 0.68, 0.67, 0.62, 0.56, 0.50)[_i] * RNG.uniform(0.93, 1.07), Ln=RNG.uniform(0.70, 0.86),
                       arch=RNG.uniform(0.36, 0.46), lift=RNG.uniform(0.10, 0.16), sc=RNG.uniform(0, 6.28), i=_i))

def plate_pos(Pl, u, v, d=0.0):
    """Point of a plate: u -1..1 across, v 0 (rear, under the plate behind) .. 1 (front edge), d 0 top .. 1 underside."""
    W, Ln = Pl['W'], Pl['Ln']
    fe = 1 - 0.24 * abs(u) ** 1.6 + 0.035 * cos(3 * pi * u + Pl['sc'])          # a pointed, scalloped front edge
    along = Ln * (v * fe - 0.32)
    across = u * W * (0.66 + 0.34 * sin(pi * min(v * 1.25 + 0.1, 1.0) / 2 + pi / 4))
    hgt = Pl['lift'] * v - Pl['arch'] * W * abs(u) ** 1.8 + 0.035 * (1 - abs(u)) ** 3 * (0.4 + v) - d * 0.11 * (1 - 0.6 * abs(u) ** 3)
    p = Pl['base'] + Pl['tg'] * along + Pl['ac'] * across + Pl['nr'] * hgt
    return p + Pl['nr'] * (0.018 * noise(p, 5.0, Pl['i']))

def plate(b, Pl):
    VT = (0.0, 0.2, 0.42, 0.64, 0.84, 0.96, 1.0)
    VB = (0.985, 0.86, 0.62, 0.36, 0.12, 0.015)
    US = [-1.0, -0.93, -0.78, -0.58, -0.36, -0.12, 0.12, 0.36, 0.58, 0.78, 0.93, 1.0]
    nT = len(VT)

    def col(t, u, co):
        j = round(u * (nT + len(VB)))
        if j >= nT:
            return PLATE_D
        v = VT[j]
        c = mix(PLATE_D, PLATE, ss(0.0, 0.45, v))
        c = mix(c, PLATE_L, 0.8 * ss(0.8, 1.0, v) + 0.25 * ss(0.3, 0.0, abs(2 * t - 1)))
        c = mix(c, PLATE_V, 0.45 * ss(0.2, 0.9, noise(co, 3.0, 5)))
        return mix(c, MOSS, 0.4 * ss(0.5, 0.95, noise(co, 2.2, 4)))
    rings = [[plate_pos(Pl, u, v, 0.0) for v in VT] + [plate_pos(Pl, u, v, 1.0 if abs(u) < 1 else 0.4) for v in VB] for u in US]
    loft(b, rings, 'pl%d' % Pl['i'], col, mat=CHITIN, sharp=(nT - 1,))

# ------------------------------------------------------------------ the cave mouth
SN_X, SN_Z = 2.12, 0.50           # the lip's plane and the opening's centre height (local)
LIP_A, LIP_B = 0.62, 0.62         # the opening's half width and half height

def mouth(b):
    def col(t, th, co):
        c = mix(ROOT_D, ROOT, 0.5 + 0.6 * noise(co, 3.0, 2))
        return mix(c, MOSS_D, 0.5 * ss(0.3, 0.8, noise(co, 2.0, 4)))
    b.tube([LW(1.15, 0, 0.55), LW(1.6, 0, 0.53), LW(SN_X, 0, SN_Z)], [(0.76, 0.74), (0.72, 0.70), (LIP_A + 0.02, LIP_B + 0.02)], 'snout',
           col, n=20, k=6, up=Z, mod=lumps(0.04, 70), mat=WOOD, caps=(True, False))
    rings = []
    for i in range(8):               # the tunnel: narrowing and sinking toward its end
        d = i / 7
        f = 1 - 0.72 * d ** 1.3
        rings.append([fit(LW(SN_X - 0.62 * d, cos(th) * (LIP_A - 0.02) * f, SN_Z - 0.10 * d + sin(th) * (LIP_B - 0.02) * f))
                      for th in (2 * pi * j / 20 for j in range(20))])
    loft(b, rings, 'snout', lambda t, u, co: mix(L(0.10, 0.055, 0.03), L(0.008, 0.006, 0.005), ss(0.0, 0.40, t)), mat=CAVE, caps=(False, True))
    lip = [LW(SN_X + 0.02 * sin(3 * th), cos(th) * (LIP_A + 0.03), SN_Z + sin(th) * (LIP_B + 0.03)) for th in (-pi / 2 + 2 * pi * j / 22 for j in range(23))]
    b.tube(lip, [0.115] * 23, 'snout', lambda t, th, co: mix(ROOT_D, ROOT, 0.45 + 0.6 * noise(co, 4.0, 3)), n=8, up=LW(1, 0, 0),
           mod=lambda t, th: 1 + 0.22 * sin(t * 2 * pi * 5 + 1.0) * sin(t * 2 * pi * 2 + 0.3), mat=WOOD, capk=0.3)
    for y, ln, r in ((-0.30, 0.26, 0.050), (-0.08, 0.20, 0.042), (0.16, 0.30, 0.055), (0.36, 0.19, 0.040)):    # fangs under the upper lip
        z = SN_Z + LIP_B * sqrt(1 - (y / LIP_A) ** 2) - 0.03
        b.tube([LW(SN_X + 0.06, y, z + 0.03), LW(SN_X + 0.12, y * 0.97, z - ln * 0.55), LW(SN_X + 0.08, y * 0.92, z - ln)], [r, r * 0.7, r * 0.12],
               'snout', lambda t, th, co: mix(CLAW_L, FANG, t), n=7, k=6, mat=CHITIN, capk=1.2)

ARM = {s: [LW(1.80, s * 0.62, 1.22), LW(2.08, s * 0.88, 1.00), fit(LW(2.28, s * 0.88, 0.62), 0.06)] for s in (1, -1)}
CLAWS = {s: [[LW(2.06, s * 0.70, 0.15), fit(LW(2.36, s * 0.72, 0.19), 0.06), fit(LW(2.60, s * 0.58, 0.03), 0.02)],
             [LW(2.12, s * 0.42, 0.07), fit(LW(2.36, s * 0.40, 0.12), 0.06), fit(LW(2.52, s * 0.28, 0.02), 0.02)]] for s in (1, -1)}

def claw_col(t, th, co):
    return mix(mix(CLAW, BODY_V, 0.5 * ss(0.2, 0.8, noise(co, 4.0, 6))), CLAW_L, 0.8 * ss(0.55, 1.0, t) + 0.25 * ss(0.5, 1.0, sin(th)))

def claws(b):
    for s in (1, -1):
        n = 'arm' + 'LR'[s < 0]
        k = 1.0 if s > 0 else 0.9
        sh, el, wr = ARM[s]
        b.tube([sh, sh.lerp(el, 0.5) + Z * 0.04, el], [(0.11 * k, 0.085), (0.12 * k, 0.09), (0.09 * k, 0.075)], n, claw_col, n=10, k=7, e=2.6, mat=CHITIN, capk=0.4)
        b.blob(el, Z * 0.10, 0.10, 0.10, n, CLAW, n=8, k=6, mat=CHITIN)
        b.tube([el, el.lerp(wr, 0.5) + LW(0.05, s * 0.04, 0), wr], [(0.085 * k, 0.07), (0.09 * k, 0.075), (0.07, 0.06)], n, claw_col, n=10, k=7, e=2.6, mat=CHITIN, capk=0.4)
        tip = fit(LW(2.44, s * 0.64, 0.14), 0.03)
        b.tube([wr, fit(wr.lerp(tip, 0.5) + LW(0.10, s * 0.06, 0), 0.03), tip], [0.07, 0.05, 0.008], n, claw_col, n=8, k=8, mat=CHITIN, capk=1.5)
        for j, pts in enumerate(CLAWS[s]):
            r = (0.085, 0.065)[j] * k
            b.tube(pts, [r, r * 0.8, r * 0.1], 'claw' + 'LR'[s < 0], claw_col, n=8, k=8, mat=CHITIN, capk=1.5)

# ------------------------------------------------------------------ roots on the mound and round the mouth
def crawl(b, pts2, r0, r1, bone, seed, off=0.03):
    """A root creeping over the mound through the local (x, y) points."""
    path = cr([V((x, y)) for x, y in pts2], 14)
    b.tube([MP(p.x, p.y, off) for p in path], [r0 + (r1 - r0) * i / 13 for i in range(14)], bone,
           lambda t, th, co: mix(ROOT_D, ROOT, 0.5 + 0.6 * noise(co, 4.0, 2)), n=6, mod=lumps(0.10, seed), mat=WOOD, capk=0.8)

MROOTS = []
for _i in range(10):               # the web on the open flank (local -y), fanning out from under the plates
    _p, _tg, _ac, _nr, _r = body_at(0.12 + 0.07 * _i + RNG.uniform(-0.02, 0.02))
    _l = WL(_p)
    _d = V((0.25 * RNG.uniform(-1, 1) + 0.25, -1.0)).normalized()
    _s = V((_l.x, _l.y - 0.42))
    _len = RNG.uniform(0.75, 1.45)
    _n = V((-_d.y, _d.x))
    _w, _ph = RNG.uniform(0.08, 0.2), RNG.uniform(0, 6.28)
    _pts = []
    for _k in range(5):
        _q = _s + _d * (_len * _k / 4) + _n * (_w * sin(_ph + _k * 1.4))
        if _q.length > MR * 0.97:
            _q *= MR * 0.97 / _q.length
        _pts.append((_q.x, _q.y))
    MROOTS.append((_pts, RNG.uniform(0.055, 0.085)))
for _i in range(5):                # shorter ones on the far flank
    _p, _tg, _ac, _nr, _r = body_at(0.2 + 0.13 * _i + RNG.uniform(-0.02, 0.02))
    _l = WL(_p)
    _d = V((0.3 * RNG.uniform(-1, 1), 1.0)).normalized()
    _s = V((_l.x, _l.y + 0.45))
    _pts = []
    for _k in range(4):
        _q = _s + _d * (0.75 * _k / 3) + V((_d.y, -_d.x)) * (0.1 * sin(_i + _k * 1.6))
        if _q.length > MR * 0.97:
            _q *= MR * 0.97 / _q.length
        _pts.append((_q.x, _q.y))
    MROOTS.append((_pts, RNG.uniform(0.05, 0.07)))
MROOTS.append(([(-0.62, -0.62), (-0.55, -1.02), (-0.15, -1.26), (0.30, -1.08), (0.36, -0.66)], 0.06))      # a loop round the big sac

def mound_roots(b):
    for i, (pts, r) in enumerate(MROOTS):
        crawl(b, pts, r, r * 0.4, 'mound', 200 + i)
    rc = lambda t, th, co: mix(ROOT_D, ROOT, 0.45 + 0.6 * noise(co, 4.0, 2))
    for s in (1, -1):              # roots running down beside the mouth and trailing on the ground
        for j in range(3):
            x0 = 1.35 + 0.22 * j
            end = fit(LW(2.50 + 0.12 * j + RNG.uniform(0, 0.25), s * (1.05 - 0.14 * j + RNG.uniform(-0.08, 0.08)), 0.03), 0.03)
            b.tube([LW(x0, s * 0.42, 1.30), LW(x0 + 0.22, s * (0.80 + 0.03 * j), 0.80), LW(x0 + 0.48, s * (0.90 - 0.03 * j), 0.14),
                    end.lerp(LW(x0 + 0.48, s * 0.90, 0.05), 0.4) + LW(0, s * 0.08, 0), end], [0.075, 0.07, 0.06, 0.04, 0.014], 'snout', rc,
                   n=6, k=12, mod=lumps(0.10, 230 + j), mat=WOOD, capk=1.0)
    for j in range(7):             # thin tendrils in front of the mouth
        y = -0.62 + 0.21 * j + RNG.uniform(-0.05, 0.05)
        ln = RNG.uniform(0.28, 0.62)
        w = RNG.uniform(-0.14, 0.14)
        b.tube([fit(LW(SN_X + 0.02, y, 0.05), 0.04), fit(LW(SN_X + ln * 0.5, y * 1.15 + w, 0.035), 0.04), fit(LW(SN_X + ln, y * 1.25 - w, 0.02), 0.03)],
               [0.045, 0.03, 0.01], 'snout', rc, n=5, k=7, mat=WOOD, capk=1.0)

# ------------------------------------------------------------------ sacs, amber, fungi, vine, slime
def sac_col(seed):
    def f(t, u, co):
        c = mix(SAC_D, SAC_M, ss(0.10, 0.55, t))
        c = mix(c, SAC_L, 0.85 * ss(0.62, 1.0, t))
        return mix(c, SAC_D, 0.45 * ss(0.25, 0.8, noise(co, 9.0, seed)))
    return f

def amber_col(seed):
    def f(t, u, co):
        c = mix(AMB_D, AMB_M, ss(0.10, 0.6, t))
        c = mix(c, AMB_L, 0.8 * ss(0.65, 1.0, t))
        return mix(c, AMB_D, 0.4 * ss(0.3, 0.85, noise(co, 8.0, seed)))
    return f

def bubble_col(lo, hi):
    return lambda t, u, co: mix(lo, hi, ss(0.2, 0.9, t))

# sacs on the mound: local (x, y), radius
MSACS = [(-0.12, -0.80, 0.36), (0.34, -1.12, 0.17), (0.30, -0.56, 0.13), (-0.66, -1.16, 0.19), (-0.78, -0.56, 0.16), (0.80, -0.78, 0.15),
         (-0.42, 1.24, 0.27), (0.10, 1.36, 0.18), (-0.92, 1.22, 0.17), (0.56, 1.14, 0.15), (1.02, 0.92, 0.13), (-1.22, -0.30, 0.15)]
NCORE = 4                          # the biggest sacs have a core bubble on its own bone

def mound_sacs(b):
    for i, (x, y, r) in enumerate(MSACS):
        c, n = MP(x, y), MN(x, y)
        bn = 'sac%d' % i
        dome(b, c - n * 0.02, n, r * 1.28, r * 0.30, 'mound', lambda t, u, co: mix(MOUND_D, mix(MOSS_D, MOUND, 0.5), t), mat=WOOD, n=12, k=4, seed=i, lump=0.12)
        dome(b, c, n, r, r * 0.66, bn, sac_col(i), mat=SAC, n=12, k=6, seed=i + 3, lump=0.10)
        ax = n.orthogonal().normalized()
        for j in range(3 if r > 0.25 else 2 if r > 0.16 else 1):       # bubbles showing through the skin
            th = RNG.uniform(0, 6.28)
            q = c + (ax * cos(th) + n.cross(ax) * sin(th)) * (r * RNG.uniform(0.25, 0.55)) + n * (r * 0.40)
            core = j == 0 and i < NCORE
            dome(b, q, (q - c + n * r * 0.6), r * RNG.uniform(0.26, 0.40), r * 0.20, bn + 'c' if core else bn, bubble_col(SAC_L, SAC_H), mat=SAC,
                 n=8, k=4, seed=i + j, lump=0.08)

# sac clusters outside, between the roots: local angle in degrees, number of sacs
CLUSTERS = [(226, 4), (57, 4), (84, 3), (-37, 3), (132, 3), (176, 4), (296, 3)]
CL_AT = []
for _deg, _n in CLUSTERS:
    _a = radians(_deg)
    _l = []
    for _j in range(_n):
        _r = RNG.uniform(0.13, 0.25) if _j else 0.26
        _aj = _a + radians((_j - (_n - 1) / 2) * 9.5 + RNG.uniform(-2, 2))
        _z = RNG.uniform(0.04, 0.12) + (0.26 if _j == _n - 1 else 0.0)
        _rr = (MR + 0.10 if GAP[1] - 360 < degrees(_aj) < GAP[0] else r_out(_aj, _z)) + 0.02
        _l.append((min(_rr, lim(_aj, _r + 0.03)), _aj, _z, _r))
    CL_AT.append(_l)

def clusters(b):
    for i, l in enumerate(CL_AT):
        for j, (r0, a, z, r) in enumerate(l):
            n = (rad(a) * 0.72 + Z * 0.70).normalized()
            c = Q(r0, a, z)
            dome(b, c, n, r, r * 0.80, 'cl%d' % i, sac_col(i + j), mat=SAC, n=12, k=6, seed=i * 3 + j, lump=0.10, sink=0.6)
            q = c + n * r * 0.52 + tanv(a) * r * RNG.uniform(-0.4, 0.4) + Z * r * 0.2
            dome(b, q, n + Z * 0.5, r * 0.36, r * 0.18, 'cl%d' % i, bubble_col(SAC_L, SAC_H), mat=SAC, n=8, k=4, seed=j, lump=0.08)

SITE = {'A': radians(256), 'B': radians(70)}      # the two rim sites with amber above bracket fungi
DRIPS = []                                        # (bone, top point, length) of the slime drips

def rim_sites(b):
    for key, a in SITE.items():
        S = STAVES[stave_at(a)]
        a = max(S['a0'] + 0.13, min(S['a1'] - 0.13, a))
        top = S['H'] + S['tilt'] * (2 * (a - S['a0']) / (S['a1'] - S['a0']) - 1) - 0.02
        bn = 'amb' + key
        big = 1.0 if key == 'A' else 0.85
        for j, (dr, da, r, h) in enumerate(((0.0, 0.0, 0.34, 0.17), (0.08, 0.15, 0.20, 0.12), (-0.04, -0.14, 0.18, 0.10), (0.14, -0.03, 0.17, 0.09), (-0.10, 0.10, 0.13, 0.08))):
            dome(b, Q(r_mid(a) + dr, a + da, top), Z + rad(a) * 0.15, r * big * 0.8, h * big, bn, amber_col(j + 2), mat=AMBERM, n=12, k=6,
                 r2=r * big, ax=rad(a), seed=j + 5, lump=0.14)
        for j, (da, ln) in enumerate(((-0.05, 0.30), (0.08, 0.20))):                 # amber running down the outside
            z = top - ln * 0.45
            dome(b, Q(r_out(a + da, z) + 0.035, a + da, z), rad(a), ln * 0.62, 0.08, bn, amber_col(j), mat=AMBERM, n=10, k=5, r2=0.12, ax=Z, seed=j + 1)
        for j in range(3):                                                           # bracket fungi, a stack below
            fa = a + (0.05, -0.12, 0.10)[j] * (1 if key == 'A' else -1)
            z = top - 0.36 - 0.25 * j + RNG.uniform(-0.03, 0.03)
            r = (0.46, 0.38, 0.30)[j] * RNG.uniform(0.9, 1.1)
            c = Q(min(r_out(fa, z), lim(fa, r * 0.8 + 0.02)) - 0.02, fa, z)
            dome(b, c, Z + rad(fa) * 0.18 + tanv(fa) * RNG.uniform(-0.1, 0.1), r * 0.8, 0.11, 'fung' + key,
                 lambda t, u, co: mix(mix(FUNG_L, FUNG, ss(0.0, 0.25, t)), FUNG_D, 0.5 * sin(t * 9) ** 2 + 0.3 * ss(0.6, 1.0, t)),
                 mat=WOOD, n=14, k=6, r2=r, ax=rad(fa), seed=j + 2, lump=0.10, sink=0.55)

# small amber on the outer wall: local angle (degrees), height, size
KNOTS = [(284, 0.62, 0.23), (306, 0.95, 0.13), (48.5, 1.15, 0.16), (203, 1.05, 0.14), (118, 1.25, 0.17), (160, 0.80, 0.13)]

def knots(b):
    for i, (deg, z, r) in enumerate(KNOTS):
        a = radians(deg)
        c, n = Q(r_out(a, z) - 0.02, a, z), (rad(a) + Z * 0.25).normalized()
        dome(b, c, n, r * 1.25, 0.045, 'st%d' % stave_at(a), BARK_D, mat=WOOD, n=10, k=3, r2=r * 0.72, ax=Z, seed=i)
        dome(b, c + n * 0.02, n, r, 0.085, 'knot%d' % i, amber_col(i), mat=AMBERM, n=10, k=5, r2=r * 0.55, ax=Z, seed=i + 4)
        dome(b, c + n * 0.03 + tanv(a) * r * 0.55 - Z * r * 0.75, n, r * 0.36, 0.05, 'knot%d' % i, amber_col(i + 1), mat=AMBERM, n=8, k=4, seed=i)

VINE_A = (radians(336), radians(322), radians(304), radians(287), radians(272))

def vine(b):
    zs = (1.12, 0.90, 0.76, 0.92, 1.28)
    b.tube([Q(r_out(a, z) + 0.035, a, z) for a, z in zip(VINE_A, zs)], [0.035, 0.04, 0.042, 0.04, 0.03], 'vine',
           lambda t, th, co: mix(VINE, MOSS_D, 0.5 + 0.5 * noise(co, 6.0, 3)), n=6, k=14, mod=lumps(0.12, 300), mat=WOOD, capk=1.0)

for _i, (_pl, _u) in enumerate(((1, -0.55), (2, 0.6), (3, -0.4), (4, 0.5), (5, -0.6), (6, 0.25))):
    DRIPS.append(('drip%d' % _i, plate_pos(PLATES[_pl], _u, 0.985, 1.0), RNG.uniform(0.14, 0.26)))

def slime(b):
    sc = lambda t, th, co: mix(SLIME_D, SLIME_C, 0.3 + 0.7 * t)
    for n, p, ln in DRIPS:
        b.tube([p + Z * 0.03, p - Z * ln * 0.45, p - Z * ln * 0.85, p - Z * ln], [0.04, 0.016, 0.014, 0.03], n, sc, n=6, k=8, mat=SLIME, capk=0.9)
    for y, ln in ((-0.19, 0.20), (0.05, 0.30), (0.27, 0.16)):                        # strands in the mouth
        z = SN_Z + LIP_B * sqrt(1 - (y / LIP_A) ** 2) - 0.06
        b.tube([LW(SN_X + 0.03, y, z), LW(SN_X + 0.03, y, z - ln * 0.6), LW(SN_X + 0.03, y, z - ln)], [0.03, 0.012, 0.022], 'snout', sc, n=6, k=6, mat=SLIME, capk=0.9)
    a = radians(40)                                                                   # a puddle by the sacs at the gap
    dome(b, Q(lim(a, 0.32), a, 0.0), Z, 0.26, 0.035, 'cl1', lambda t, u, co: mix(SLIME_D, SLIME_C, t), mat=SLIME, n=12, k=4, r2=0.17, ax=tanv(a), lump=0.2, seed=3, sink=0.1)

# ------------------------------------------------------------------ bones
UP = Z * 0.3
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for i, S in enumerate(STAVES):
    ac = (S['a0'] + S['a1']) / 2
    bone('st%d' % i, Q(r_mid(ac), ac, 0), Q(r_mid(ac), ac, 0.4), 'root')
for i, R in enumerate(ROOTS):
    h = Q(r_mid(R['a']) - 0.02, R['a'], 0.04)
    bone('rt%d' % i, h, h + (root_pts(R)[-1] - h).normalized() * 0.4, 'root')
bone('mound', (0, 0, 0), (0, 0, 0.4), 'root')
BODY_C = body_at(0.42)[0]
bone('body', BODY_C - Z * 0.3, BODY_C + Z * 0.1, 'mound')
for Pl in PLATES:
    h = plate_pos(Pl, 0, 0.0, 1.0)
    bone('pl%d' % Pl['i'], h, h + Pl['tg'] * 0.3, 'body')
for n, p, ln in DRIPS:
    bone(n, p + Z * 0.03, p - Z * 0.1, 'pl%s' % ((1, 2, 3, 4, 5, 6)[int(n[4:])]))
for i, (x, y, r) in enumerate(MSACS):
    c, n = MP(x, y, -0.05), MN(x, y)
    bone('sac%d' % i, c, c + n * 0.2, 'mound')
    if i < NCORE:
        bone('sac%dc' % i, MP(x, y, r * 0.3), MP(x, y, r * 0.3) + n * 0.1, 'sac%d' % i)
for i, l in enumerate(CL_AT):
    r0, a, z, r = l[0]
    bone('cl%d' % i, Q(r0 - 0.15, a, 0.02), Q(r0 - 0.15, a, 0.02) + (rad(a) * 0.72 + Z * 0.7) * 0.2, 'root')
SNOUT_H = LW(1.35, 0, 0.25)
bone('snout', SNOUT_H, SNOUT_H + LW(0.3, 0, 0), 'root')
for s in (1, -1):
    bone('arm' + 'LR'[s < 0], ARM[s][0], ARM[s][0].lerp(ARM[s][1], 0.8), 'snout')
    bone('claw' + 'LR'[s < 0], CLAWS[s][0][0], CLAWS[s][0][1], 'snout')
for key, a in SITE.items():
    S = STAVES[stave_at(a)]
    bone('amb' + key, Q(r_mid(a), a, S['H'] - 0.1), Q(r_mid(a), a, S['H'] + 0.1), 'st%d' % stave_at(a))
    bone('fung' + key, Q(r_mid(a), a, S['H'] - 0.5), Q(r_mid(a) + 0.2, a, S['H'] - 0.5), 'st%d' % stave_at(a))
for i, (deg, z, r) in enumerate(KNOTS):
    a = radians(deg)
    bone('knot%d' % i, Q(r_out(a, z) - 0.08, a, z), Q(r_out(a, z) + 0.05, a, z), 'st%d' % stave_at(a))
bone('vine', Q(r_mid(VINE_A[2]), VINE_A[2], 0.75), Q(r_mid(VINE_A[2]) + 0.3, VINE_A[2], 0.75), 'root')

# ------------------------------------------------------------------ model
def build(b):
    for i in range(len(STAVES)):
        stave(b, i)
    roots(b)
    mound(b)
    body(b)
    for Pl in PLATES:
        plate(b, Pl)
    mouth(b)
    claws(b)
    mound_roots(b)
    mound_sacs(b)
    clusters(b)
    rim_sites(b)
    knots(b)
    vine(b)
    slime(b)
    out = 0
    for v in b.bm.verts:           # nothing below the ground, nothing outside the footprint
        if max(abs(v.co.x), abs(v.co.y)) > 2.5 or v.co.z < -0.0:
            out += max(abs(v.co.x), abs(v.co.y)) > 2.53 or v.co.z < -0.25
            v.co.x, v.co.y, v.co.z = max(-2.5, min(2.5, v.co.x)), max(-2.5, min(2.5, v.co.y)), max(0.0, v.co.z)
    print('UNIT clamped far', out, flush=True)

# ------------------------------------------------------------------ clips
NST, NRT, NSAC, NCL = len(STAVES), len(ROOTS), len(MSACS), len(CL_AT)
STN = ['st%d' % i for i in range(NST)]
RTN = ['rt%d' % i for i in range(NRT)]
PLN = ['pl%d' % i for i in range(NPL)]
SACN = ['sac%d' % i for i in range(NSAC)]
COREN = ['sac%dc' % i for i in range(NCORE)]
CLN = ['cl%d' % i for i in range(NCL)]
DRN = [d[0] for d in DRIPS]
KNN = ['knot%d' % i for i in range(len(KNOTS))]
LIMBS = ['armL', 'armR', 'clawL', 'clawR']
MOVED = STN + PLN + LIMBS
SCALED = STN + RTN + PLN + SACN + COREN + CLN + DRN + KNN + LIMBS + ['mound', 'body', 'snout', 'ambA', 'ambB', 'fungA', 'fungB', 'vine']
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

def about(axis, deg):
    return Matrix.Rotation(radians(deg), 4, axis)

IDLE = 60

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)                                             # one slow breath per loop
    sc['mound'] = (1 + 0.010 * br, 1 + 0.028 * br, 1 + 0.010 * br)
    sc['body'] = uni(1 + 0.022 * sin(w - 0.9))
    for Pl in PLATES:                                       # the plates lift in a wave from the tail to the head
        fk['pl%d' % Pl['i']] = (about(Pl['ac'], 2.6 * sin(w - 0.9 - 0.75 * Pl['i'])),)
    for i in range(NSAC):
        ph = i * 2.1
        sc['sac%d' % i] = uni(1 + 0.07 * sin(w + ph))
    for i in range(NCORE):                                  # the glow pulses: bright cores swell twice per loop
        sc['sac%dc' % i] = uni(1 + 0.32 * sin(2 * w + i * 1.7))
    for i in range(NCL):
        s = 1 + 0.06 * sin(w + 1.3 * i + 0.5)
        sc['cl%d' % i] = (1 + 0.5 * (s - 1), s, 1 + 0.5 * (s - 1))
    for i, n in enumerate(DRN):                             # drips stretch and draw back
        sc[n] = (1.0, 1 + 0.45 * (0.5 - 0.5 * cos(w + i * 1.05)), 1.0)
    for i, n in enumerate(KNN):
        sc[n] = uni(1 + 0.05 * sin(2 * w + i))
    sc['ambA'] = uni(1 + 0.025 * sin(w + 1.0)); sc['ambB'] = uni(1 + 0.025 * sin(w + 2.6))
    sc['snout'] = uni(1 + 0.018 * sin(w + pi))
    for s, n in ((1, 'L'), (-1, 'R')):                      # the claws open a little as the mouth breathes out
        fk['arm' + n] = (Rz(radians(s * 4.0 * sin(w + pi + 0.4))),)
        fk['claw' + n] = (Rz(radians(s * 5.5 * sin(w + pi))),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that swells from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for i, S in enumerate(STAVES):                          # the stump rises from a low ring and unfurls outward
        t = 1 + (i * 5) % NST * 1.1
        ac = (S['a0'] + S['a1']) / 2
        sc['st%d' % i] = (1.0, curve([(0, 0.10, 's'), (t, 0.12, 's'), (t + 14, 1.03, 'o'), (t + 17, 1.0, 's')], f), 1.0)
        fk['st%d' % i] = (about(tanv(ac), -16 * curve([(t + 2, 1, 's'), (t + 17, 0, 'o')], f)),)
    for i in range(NRT):                                    # roots creep out of the foot of the wall
        t = 8 + (i * 3) % NRT * 1.3
        ln = curve([(t, 0.03, 's'), (t + 15, 1.0, 'o')], f)
        th = curve([(t, 0.05, 's'), (t + 6, 0.5, 's'), (t + 18, 1.0, 'o')], f)
        sc['rt%d' % i] = (th, ln, th)
    m = curve([(4, 0.22, 's'), (34, 1.0, 'o')], f)          # the mound swells
    sc['mound'] = (m, curve([(4, 0.05, 's'), (30, 1.04, 'o'), (36, 1.0, 's')], f), m)
    sc['body'] = uni(grow(f, 20, 16)) if f > 20 else GONE
    for Pl in PLATES:                                       # plates slide forward out of the one behind, tail to head
        i = Pl['i']
        t = 30 + 3.2 * i
        sc['pl%d' % i] = GONE if f < t else uni(curve([(t, 0.3, 's'), (t + 7, 1.0, 'o')], f))
        back = curve([(t, 1, 's'), (t + 8, -0.04, 'o'), (t + 10, 0, 's')], f)
        fk['pl%d' % i] = (about(Pl['ac'], -14 * back), tuple(Pl['tg'] * -0.42 * back))
    sc['snout'] = uni(grow(f, 30, 14)) if f > 30 else GONE
    for s, n in ((1, 'L'), (-1, 'R')):                      # the claws unfold from the mouth
        t = 46 + (0 if s > 0 else 2)
        sc['arm' + n] = GONE if f < t else uni(curve([(t, 0.2, 's'), (t + 8, 1.0, 'o')], f))
        fk['arm' + n] = (Rz(radians(s * -40 * curve([(t, 1, 's'), (t + 10, -0.08, 'o'), (t + 13, 0, 's')], f))),)
        sc['claw' + n] = GONE if f < t + 4 else uni(curve([(t + 4, 0.2, 's'), (t + 11, 1.0, 'o')], f))
        fk['claw' + n] = (Rz(radians(s * -35 * curve([(t + 4, 1, 's'), (t + 13, 0, 'o')], f))),)
    for i in range(NSAC):                                   # sacs swell one after another, their cores light last
        t = 40 + (i * 5) % NSAC * 1.5
        sc['sac%d' % i] = uni(grow(f, t, 9)) if f > t else GONE
    for i in range(NCORE):
        t = 40 + (i * 5) % NSAC * 1.5 + 9
        sc['sac%dc' % i] = uni(curve([(t, 0.02, 's'), (t + 4, 1.4, 'o'), (t + 8, 1.0, 's')], f))
    for i in range(NCL):
        t = 44 + i * 2.6
        sc['cl%d' % i] = uni(grow(f, t, 9)) if f > t else GONE
    for k in 'AB':
        t = 50 if k == 'A' else 54
        sc['fung' + k] = uni(grow(f, t, 8)) if f > t else GONE
        sc['amb' + k] = uni(grow(f, t + 7, 9)) if f > t + 7 else GONE
    for i, n in enumerate(KNN):
        t = 56 + 1.5 * i
        sc[n] = uni(grow(f, t, 6)) if f > t else GONE
    sc['vine'] = uni(grow(f, 55, 9)) if f > 55 else GONE
    for i, n in enumerate(DRN):
        t = 62 + i
        sc[n] = (1.0, curve([(t, 0.05, 's'), (t + 5, 1.0, 'o')], f), 1.0) if f > t else GONE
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

def after_bake(at):
    amber_cells(at, mat=AMBERM)          # honey cells with dark seams and bright cores instead of flat orange

NOTE = ('The glowing green sacs, the glowing orange amber lumps, the green slime drips and the black cave mouth stay exactly as rendered: keep their shapes '
        'and colours and paint nothing over them. Paint no new sacs, amber, plates, claws, fungi or holes anywhere: only bark grain, cracks, moss, fine roots and wear on the shapes that are there.')
UNIT = dict(
    slug='ancient_tree_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/ancient_tree_dome_idle.png',
    describe='a broad hollow ancient tree stump, the living main base of an insect-and-forest faction: a thick wall of dark brown bark staves with a ragged broken rim of pale split wood and heavy root buttresses, inside it a mound of olive-brown roots with glowing green sacs, a dark green segmented chitin body under a row of large overlapping red-brown chitin plates that runs over the mound down to a dark cave mouth with dark claws and pale fangs in a gap of the wall, orange-brown bracket fungi and glowing amber lumps on the rim, clusters of glowing green sacs between the roots',
    paint_style='deeply furrowed dark brown bark with vertical grain and black cracks, pale tan splintered wood on the broken rim, dark green moss patches and hanging green slime, a web of fine brown roots over the olive mound, red-brown chitin plates with pale worn edges, scratches and a faint purple sheen, dark green-black ribbed chitin segments, banded orange-brown bracket fungi; deep dark shadow inside the hollow stump and between the staves. Earthy, dark and rich in contrast, nothing pale or washed out, no metal.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    after_bake=after_bake,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
