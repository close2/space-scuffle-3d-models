"""Primal World Tree Dome (Sylvan Swarm, the final upgrade of the Ancient Tree Dome, footprint 5 x 5 cells = 5 x 5 m):
the stump has grown into a whole tree. A massive twisted trunk stands on forking roots that sprawl to the footprint's
edge; between two of them the dark cave mouth of the Ancient Tree remains. Branches carry a canopy of leaf rosettes
with honeycomb amber hanging below them; two hollow knot spouts pour slime, two groups of angular chitin plates
armour the trunk, glowing sacs sit on its flanks and two grubs crawl on the bark.
Run: ../../kit/unit.sh buildings/primal_world_tree_dome stills clip=Idle clip=Construct

Taken over from buildings/ancient_tree_dome/unit.py: the local frame whose +x looks out of the cave mouth and its turn
A0, the noise and lumps functions, the loft and dome helpers, fit and lim, the clamp pass, the bark colouring and the
'left' paint view. Everything else follows the Primal World Tree artwork. All layout tables come from one seeded
random generator. Sacs, amber, slime and the dark holes are unpainted vertex-coloured materials."""
import sys, os, json, random
from math import exp, hypot, atan2, degrees
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(4713)
A0 = radians(-40)                 # the local frame's turn about the vertical (the cave mouth looks along local +x)
EDGE = 2.47                       # half the footprint, less a margin

# ------------------------------------------------------------------ colours and materials
BARK = L(0.38, 0.24, 0.13); BARK_D = L(0.17, 0.10, 0.06); BARK_L = L(0.50, 0.34, 0.19)
HOLLOW = L(0.09, 0.06, 0.04); KNOT = L(0.50, 0.37, 0.20); KNOT_D = L(0.28, 0.18, 0.10)
MOSS = L(0.24, 0.34, 0.10); MOSS_D = L(0.13, 0.19, 0.06)
LEAF_D = L(0.06, 0.17, 0.09); LEAF = L(0.14, 0.30, 0.09); LEAF_L = L(0.30, 0.46, 0.14); LEAF_B = L(0.05, 0.15, 0.13)
PL_G = L(0.07, 0.23, 0.18); PL_L = L(0.24, 0.40, 0.31); PL_V = L(0.23, 0.11, 0.28); PL_D = L(0.04, 0.06, 0.08)
GRUB = L(0.42, 0.44, 0.20); GRUB_D = L(0.20, 0.22, 0.09)
SAC_D = L(0.04, 0.11, 0.05); SAC_M = L(0.19, 0.40, 0.13); SAC_L = L(0.47, 0.68, 0.26); SAC_H = L(0.78, 0.90, 0.52)
AMB_D = L(0.34, 0.13, 0.03); AMB_M = L(0.70, 0.34, 0.05); AMB_L = L(0.90, 0.57, 0.14); AMB_H = L(0.98, 0.80, 0.40)
SLIME_C = L(0.40, 0.66, 0.12); SLIME_D = L(0.18, 0.38, 0.06)
WOOD, CHITIN, SAC, AMBERM, SLIME, CAVE = range(6)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),                                  # bark, roots, leaves: soft and matte
    dict(name='Chitin', rough=0.62, coat=0.12),                               # plates and grubs: rough, hardly any gloss
    dict(name='Sac', rough=0.3, coat=0.6, emit=0.30, paint=False),            # glowing green sacs, toned by vertex colour
    dict(name='Amber', rough=0.18, coat=0.9, emit=0.16, paint=False),         # honey amber, toned by vertex colour
    dict(name='Slime', rough=0.12, coat=1.0, emit=0.10, paint=False),         # wet slime
    dict(name='Cave', rough=1.0, coat=0.0, paint=False),                      # the insides of the mouth and the knots stay dark
]

# ------------------------------------------------------------------ local frame, noise (from the Ancient Tree)
def Q(r, a, z):
    """Point at radius r, local angle a (0 = toward the mouth) and height z."""
    return P(r, a + A0, z)

def LW(x, y, z):
    """Local (x toward the mouth, y to its left, z up) to world."""
    c, s = cos(A0), sin(A0)
    return V((x * c - y * s, x * s + y * c, z))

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

# ------------------------------------------------------------------ generic solids (from the Ancient Tree)
def loft(b, rings, bone, color, mat=0, caps=(True, True), sharp=(), flat=False):
    """A skin over closed loops of points (all of the same length). color is a linear RGB tuple or
    fn(t along the loops, u around the loop, position); sharp lists loop indices whose lengthwise edges stay hard;
    flat shades every face flat (faceted chitin)."""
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
    if flat:
        for f in b.charts[-1][2]:
            f.smooth = False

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

def bark_col(co, dark=0.0):
    c = mix(BARK_D, BARK, 0.55 + 0.55 * noise(co, 3.0, 2))
    c = mix(c, BARK_L, 0.35 * ss(0.2, 0.9, noise(co, 5.0, 3)))
    c = mix(c, mix(MOSS_D, MOSS, 0.5 + 0.5 * noise(co, 6.0, 5)), 0.7 * ss(0.5, 0.85, noise(co, 1.9, 4)) * ss(2.6, 0.6, co.z))
    c = mix(c, BARK_D, 0.5 * ss(0.2, 0.0, co.z))
    return mix(c, BARK_D, dark)

# ------------------------------------------------------------------ the trunk with the cave mouth
TOP = 4.25                        # height of the trunk's tip, inside the top rosette
ARCH_A, ARCH_H = 0.58, 1.08       # half angle and height of the cave mouth
_RK = [(0.0, 1.50), (0.3, 1.30), (0.7, 1.14), (1.3, 1.02), (2.0, 0.88), (2.7, 0.76), (3.3, 0.60), (3.8, 0.42), (TOP, 0.22)]

def wrap(a):
    return (a + pi) % (2 * pi) - pi

def r_tr(a, z):
    """Radius of the trunk at local angle a and height z: a flaring, lumpy column of twisted strands."""
    z = max(0.0, min(TOP, z))
    for (z0, r0), (z1, r1) in zip(_RK, _RK[1:]):
        if z <= z1:
            r = r0 + (r1 - r0) * ss(z0, z1, z) if z1 > z0 else r0
            break
    p = V((cos(a), sin(a), z * 0.6))
    tw = a + 0.26 * z + 0.5 * noise(p, 1.3, 6)
    k = ss(TOP, 2.9, z)
    r *= 1 + 0.07 * noise(p, 1.7, 0) + k * (0.085 * sin(7 * tw) + 0.035 * sin(13 * tw + 1.0))
    r += 0.12 * exp(-(wrap(a) / 0.8) ** 2) * ss(0.6, 1.1, z) * ss(1.9, 1.3, z)          # a brow over the mouth
    return r

def arch_h(a):
    """Height of the mouth's outline at local angle a (0 outside the mouth)."""
    a = wrap(a)
    return ARCH_H * sqrt(1 - (a / ARCH_A) ** 2) if abs(a) < ARCH_A else 0.0

NCOL = 96
FO = (0.0, 0.035, 0.08, 0.14, 0.21, 0.29, 0.37, 0.45, 0.53, 0.61, 0.69, 0.77, 0.85, 0.92, 0.97, 1.0)

def trunk(b):
    def col(t, u, co):
        if round(u * (len(FO) + 2)) >= len(FO):
            return HOLLOW
        return bark_col(co, 0.35 * ss(0.0, -0.9, sin(7 * (atan2(co.y, co.x) - A0 + 0.26 * co.z))))
    rings = []
    for c in range(NCOL + 1):
        a = 2 * pi * (c % NCOL + 0.5) / NCOL
        z0 = arch_h(a)
        ring = [Q(r_tr(a, z0 + (TOP - z0) * f) * (1 - 0.9 * ss(0.97, 1.0, f)), a, z0 + (TOP - z0) * f) for f in FO]
        ring += [Q(0.02, a, TOP - 0.2), Q(0.02, a, 1.45)]
        rings.append(ring)
    loft(b, rings, 'trunk', col, mat=WOOD, caps=(False, False))
    arch = [-ARCH_A + 2 * ARCH_A * j / 14 for j in range(15)]
    lip = [Q(r_tr(a, arch_h(a)) - 0.03, a, arch_h(a)) for a in arch] + [Q(r_tr(a, 0) - 0.06, a, 0.012) for a in reversed(arch[2:-2])]
    end = LW(0.30, 0.0, 0.10)
    rings = [[end + (p - end) * (1 - 0.86 * (i / 6) ** 1.2) for p in lip] for i in range(7)]
    loft(b, rings, 'trunk', lambda t, u, co: mix(L(0.05, 0.03, 0.02), L(0.006, 0.005, 0.004), ss(0.0, 0.22, t)), mat=CAVE, caps=(False, True))
    path = [Q(r_tr(a, arch_h(a)) + 0.03, a, arch_h(a) + 0.05) for a in [-ARCH_A - 0.05] + arch[1:-1] + [ARCH_A + 0.05]]
    b.tube(path, [0.10] + [0.125] * 13 + [0.10], 'trunk', lambda t, th, co: bark_col(co, 0.25), n=8, up=LW(1, 0, 0),
           mod=lambda t, th: 1 + 0.22 * sin(t * 2 * pi * 4 + 1.0) * sin(t * 2 * pi * 1.5 + 0.3), mat=WOOD, capk=0.5)

# ------------------------------------------------------------------ roots: buttresses that fork into toes at the footprint's edge
ROOTS = []
for _i, _deg in enumerate((50, 80, 112, 145, 180, 215, 248, 280, 310)):
    _flank = (_deg == 50) - (_deg == 310)                 # the two roots beside the mouth keep clear of it
    _a = radians(_deg + (0 if _flank else RNG.uniform(-5, 5)))
    _da = radians(RNG.uniform(-9, 9)) if not _flank else radians(5 * _flank)
    _toes = []
    for _s in ((0.15, 1) if _flank > 0 else (-1, -0.15) if _flank < 0 else (-1, 1) if RNG.random() < 0.6 else (-1, 0.2, 1)):
        _ta = _a + _da + _s * radians(RNG.uniform(13, 24))
        _toes.append((_ta, lim(_ta, RNG.uniform(0.04, 0.22)), RNG.uniform(0.45, 0.62)))
    ROOTS.append(dict(a=_a, da=_da, z0=RNG.uniform(1.25, 1.9), tw=radians(RNG.uniform(8, 20)) * (-1 if _flank > 0 else 1), Rt=lim(_a + _da, RNG.uniform(0.03, 0.10)),
                      w=RNG.uniform(0.9, 1.2), toes=_toes))

def root_pts(R):
    a, da, Rt = R['a'], R['da'], R['Rt']
    return [Q(r_tr(a - R['tw'], R['z0']) - 0.10, a - R['tw'], R['z0']), Q(r_tr(a - R['tw'] * 0.4, 0.75) + 0.02, a - R['tw'] * 0.4, 0.80),
            Q(1.50, a, 0.36), Q(1.50 + (Rt - 1.50) * 0.5, a + da * 0.5, 0.17), Q(Rt, a + da, 0.06)]

def roots(b):
    for i, R in enumerate(ROOTS):
        w = R['w']
        pts = root_pts(R)
        col = lambda t, th, co: bark_col(co, 0.45 * ss(0.3, -0.6, sin(th)))
        b.tube(pts, [(0.15 * w, 0.14), (0.21 * w, 0.24), (0.24 * w, 0.34), (0.17 * w, 0.17), (0.07 * w, 0.055)], 'rt%d' % i, col,
               n=10, k=13, e=2.0, mod=lumps(0.08, i), mat=WOOD, capk=0.6)
        fork = pts[2].lerp(pts[3], R['toes'][0][2])
        for j, (ta, tr, _) in enumerate(R['toes']):
            tip = Q(tr, ta, 0.045)
            mid = fork.lerp(tip, 0.5) + tanv(ta) * RNG.uniform(-0.10, 0.10)
            mid.z = 0.12
            b.tube([fork + Z * 0.02, mid, tip], [(0.14 * w, 0.14), (0.10 * w, 0.085), (0.045, 0.035)], 'rt%d' % i, col,
                   n=8, k=8, e=2.0, mod=lumps(0.09, 50 + 3 * i + j), mat=WOOD, capk=0.6)

# ------------------------------------------------------------------ branches and leaf rosettes
# local angle (degrees), radius of the centre, height, rosette radius
_RING = [(28, 1.9, 3.40, 0.92), (74, 1.9, 3.70, 0.90), (122, 1.9, 3.32, 0.96), (168, 1.9, 3.72, 0.92), (214, 1.9, 3.36, 0.94),
         (266, 1.9, 3.64, 0.90), (320, 1.55, 3.16, 0.82)]
CLUSTERS = [dict(c=V((0, 0, TOP - 0.05)), n=Z.copy(), r=1.36, a=0.0, top=True)]
for _deg, _rc, _z, _r in _RING:
    _a = radians(_deg + RNG.uniform(-3, 3))
    _rc = min(_rc, lim(_a, _r * 0.97 + 0.03))
    CLUSTERS.append(dict(c=Q(_rc, _a, _z), n=(Z + rad(_a) * 0.22).normalized(), r=_r, a=_a, top=False))
for _i, _C in enumerate(CLUSTERS):
    _C['i'] = _i
    _C['ax'] = (rad(_C['a']) - _C['n'] * rad(_C['a']).dot(_C['n'])).normalized()
    _C['ay'] = _C['n'].cross(_C['ax'])
    _C['leaves'] = []
    for _tier, (_n, _rb, _hb, _rt, _ht, _w) in enumerate(((11 if _C['top'] else 9, 0.30, 0.10, 1.0, -0.12, 0.30),
                                                           (8 if _C['top'] else 7, 0.08, 0.26, 0.70, 0.24, 0.28),
                                                           (5, 0.0, 0.40, 0.40, 0.50, 0.24))):
        _ph = RNG.uniform(0, 6.28)
        for _j in range(_n):
            _C['leaves'].append((_tier, _ph + 2 * pi * _j / _n + RNG.uniform(-0.12, 0.12), _rb, _hb, _rt * RNG.uniform(0.88, 1.0),
                                 _ht + RNG.uniform(-0.05, 0.05), _w * RNG.uniform(0.85, 1.1)))

def at(C, th, rr, hh):
    """Point of a rosette: angle th about its axis, rr and hh in units of its radius."""
    return C['c'] + (C['ax'] * cos(th) + C['ay'] * sin(th)) * (rr * C['r']) + C['n'] * (hh * C['r'])

_LT = (0.0, 0.14, 0.30, 0.46, 0.62, 0.78, 0.91, 1.0)
_LW = (0.30, 0.78, 1.0, 0.80, 0.92, 0.60, 0.42, 0.04)       # a broad leaf with two notches and a point

def leafblade(b, C, lf):
    tier, th, rb, hb, rt, ht, w = lf
    base, tip = at(C, th, rb, hb), at(C, th, rt, ht)
    ln = (tip - base).length
    d = (tip - base).normalized()
    up = (C['n'] - d * C['n'].dot(d)).normalized()
    tip = tip if C['top'] else fit(tip, 0.02)
    pts = [base.lerp(tip, t) + up * (0.13 * ln * sin(pi * t)) for t in _LT]
    tone = (LEAF, mix(LEAF, LEAF_L, 0.55), LEAF_L)[tier]
    lo = (LEAF_B, LEAF_D, LEAF)[tier]

    def col(t, a, co):
        c = mix(lo, tone, ss(0.05, 0.6, t) * (0.65 + 0.35 * abs(sin(a))))
        c = mix(c, LEAF_D, 0.55 * ss(0.2, -0.5, sin(a)))
        return mix(c, LEAF_D, 0.35 * ss(0.2, 0.9, noise(co, 4.0, 7)))
    b.tube(pts, [(w * C['r'] * k, 0.014) for k in _LW], 'lf%d' % C['i'], col, n=6, up=up, bend=0.20, capk=1.0, mat=WOOD, e=1.7)

def canopy(b):
    bc = lambda t, th, co: bark_col(co, 0.3 * ss(0.3, -0.6, sin(th)))
    for C in CLUSTERS:
        i = C['i']
        if not C['top']:
            a = C['a']
            tw = radians(18) * (1 if i % 2 else -1)
            b.tube([Q(0.22, a + tw, 2.75), Q(0.72, a + tw * 0.6, 3.02), C['c'].lerp(Q(0.7, a, C['c'].z), 0.45) - Z * 0.10, C['c'] + C['n'] * 0.05],
                   [(0.30, 0.32), (0.25, 0.27), (0.18, 0.19), (0.12, 0.12)], 'br%d' % i, bc, n=9, k=9, mod=lumps(0.09, 80 + i), mat=WOOD, capk=0.4)
        dome(b, C['c'] + C['n'] * (0.02 * C['r']), C['n'], C['r'] * 0.66, C['r'] * 0.40, 'lf%d' % i,
             lambda t, u, co: mix(LEAF_B, LEAF_D, t), mat=WOOD, n=12, k=5, seed=i, lump=0.12, sink=0.5)
        for lf in C['leaves']:
            leafblade(b, C, lf)

# ------------------------------------------------------------------ honeycomb amber under the canopy
AMBERS = []                         # hanging combs: (bone parent cluster, centre of the top, radius)
for _k, (_i, _r, _f) in enumerate(((1, 0.42, 0.5), (2, 0.27, 0.5), (3, 0.40, 0.45), (4, 0.26, 0.5), (5, 0.38, 0.5), (6, 0.36, 0.5), (7, 0.44, 0.5), (0, 0.30, 0.0))):
    _C, _D = CLUSTERS[_i], CLUSTERS[_i % 7 + 1]
    if _i:                          # in the gap between two rosettes, pushed outward so the game camera sees it
        _a = _C['a'] + wrap(_D['a'] - _C['a']) * _f
        _c = Q(min(1.95, lim(_a, _r * 1.25 + 0.06)), _a, min(_C['c'].z, _D['c'].z) + 0.10)
    else:                           # one under the top rosette, over the mouth
        _a = radians(-12)
        _c = Q(0.95, _a, TOP - 0.25)
    AMBERS.append(dict(i=_k, cl=_i, a=_a, c=_c, r=_r))
BEADS = [(0, 0.9, 0.62, 0.13), (0, 3.4, 0.50, 0.10), (2, 1.2, 0.55, 0.10), (5, 4.0, 0.58, 0.11), (7, 2.2, 0.52, 0.09)]   # cluster, angle, radius, size
ADRIPS = []

def amber_col(seed, lo=AMB_D, mid=AMB_M, hi=AMB_L):
    def f(t, u, co):
        c = mix(lo, mid, ss(0.05, 0.6, t))
        c = mix(c, hi, 0.8 * ss(0.6, 1.0, t))
        return mix(c, lo, 0.35 * ss(0.3, 0.85, noise(co, 7.0, seed)))
    return f

def lobe(b, c, r, rz, bone, color, mat, n=12, k=8, seed=0, lump=0.12):
    """A lumpy closed ellipsoid: centre c, radius r, half height rz; color fn(t from the top 0 to the bottom 1, u, position)."""
    rings = []
    for i in range(k):
        ph = pi * (i + 0.5) / k
        rings.append([c + V((cos(th) * r * sin(ph), sin(th) * r * sin(ph), rz * cos(ph))) * (1 + lump * noise(V((cos(th) * sin(ph), sin(th) * sin(ph), cos(ph))) * 2.2, 1.0, seed))
                      for th in (2 * pi * j / n for j in range(n))])
    loft(b, rings, bone, color, mat=mat)

def amber(b):
    for A in AMBERS:
        bn, c, r = 'amb%d' % A['i'], A['c'], A['r']
        th0 = RNG.uniform(0, 6.28)
        lobes = [(c - Z * (0.60 * r), r, 0.95 * r), (c + V((cos(th0), sin(th0), 0)) * (0.60 * r) - Z * (1.05 * r), 0.60 * r, 0.60 * r),
                 (c - V((cos(th0 + 0.9), sin(th0 + 0.9), 0)) * (0.66 * r) - Z * (0.30 * r), 0.50 * r, 0.44 * r)]
        for j, (lc, lr, lz) in enumerate(lobes):
            lobe(b, lc, lr, lz, bn, lambda t, u, co: mix(mix(AMB_D, AMB_M, 0.6), mix(AMB_M, AMB_L, 0.5), ss(0.15, 0.9, t)), AMBERM, n=10 if j == 0 else 8,
                 k=7 if j == 0 else 5, seed=A['i'] + j, lump=0.16)
            cells = ([(0.0, -1.0)] + [(2 * pi * q / 5 + A['i'], -0.55) for q in range(5)] + [(2 * pi * (q + 0.5) / 5 + A['i'], 0.0) for q in range(5)]) if j == 0 else \
                [(2 * pi * q / 3 + A['i'] + j, -0.45) for q in range(3)] + [(0.0, -1.0)] * (j == 1)
            for q, (th, dz) in enumerate(cells):   # flat overlapping caps in several tones: the cells of the comb
                s = sqrt(1 - dz * dz)
                d = V((cos(th) * s, sin(th) * s, dz))
                p = lc + V((d.x * lr, d.y * lr, d.z * lz)) * 0.95
                n = V((d.x / lr, d.y / lr, d.z / lz)).normalized()
                tone = RNG.choice(((AMB_M, AMB_L, AMB_H), (AMB_D, AMB_M, AMB_L), (AMB_M, AMB_L, AMB_L), (AMB_L, AMB_H, AMB_H), (AMB_D, AMB_M, AMB_M)))
                cr_ = lr * RNG.uniform(0.42, 0.58)
                dome(b, p, n, cr_, cr_ * 0.36, bn, amber_col(q, *tone), mat=AMBERM, n=7, k=3, seed=q + A['i'], lump=0.12, sink=0.25)
        for j in range(2 if r > 0.35 else 1):      # drips with a drop at the end
            lc, lr, lz = lobes[j]
            p = lc + V((RNG.uniform(-0.25, 0.25) * lr, RNG.uniform(-0.25, 0.25) * lr, -lz * 0.85))
            ln = RNG.uniform(0.30, 0.48) * (1.0 if j == 0 else 0.65)
            name = 'adrip%d' % len(ADRIPS)
            ADRIPS.append((name, p, bn))
            b.tube([p + Z * 0.08, p - Z * ln * 0.4, p - Z * ln * 0.82, p - Z * ln], [0.10, 0.04, 0.034, 0.058], name,
                   lambda t, th, co: mix(AMB_M, AMB_L, t), n=7, k=9, mat=AMBERM, capk=0.9)
    for j, (ci, th, rr, s) in enumerate(BEADS):    # small beads lying among the leaves
        C = CLUSTERS[ci]
        dome(b, at(C, th, rr, 0.30), C['n'] + (at(C, th, 1, 0) - C['c']).normalized() * 0.5, s, s * 0.7, 'lf%d' % ci,
             amber_col(j, AMB_M, AMB_L, AMB_H), mat=AMBERM, n=8, k=5, seed=j, lump=0.10, sink=0.4)

# ------------------------------------------------------------------ chitin plates: thin, angular, flat-shaded
def surf(a, z, off=0.0):
    return Q(r_tr(a, z) + off, a, z)

def surf_n(a, z):
    e = 0.06
    return (rad(a) - Z * ((r_tr(a, z + e) - r_tr(a, z - e)) / (2 * e))).normalized()

PLATES = []
for _i, (_z, _W) in enumerate(((1.62, 0.58), (1.30, 0.70), (0.98, 0.66), (0.68, 0.52))):        # the shield beside the mouth
    _a = radians(-56 + RNG.uniform(-2, 2))
    PLATES.append(dict(a=_a, z=_z, W=_W, Ln=0.52, tg=-Z + tanv(_a) * RNG.uniform(-0.08, 0.08), off=0.13 - 0.012 * _i, lift=0.13, grp='A'))
for _i in range(5):                                                                           # the band round the upper trunk
    _a = radians(-48 + 23 * _i + RNG.uniform(-3, 3))
    PLATES.append(dict(a=_a, z=2.62 - 0.085 * _i + RNG.uniform(-0.03, 0.03), W=RNG.uniform(0.44, 0.54), Ln=RNG.uniform(0.50, 0.60),
                       tg=-Z * 0.85 + tanv(_a) * 0.45, off=0.11 + 0.025 * (_i % 2), lift=0.10, grp='B'))
for _i, _P in enumerate(PLATES):
    _P['i'] = _i
    _P['nr'] = surf_n(_P['a'], _P['z'])
    _P['tg'] = (_P['tg'] - _P['nr'] * _P['tg'].dot(_P['nr'])).normalized()
    _P['ac'] = _P['tg'].cross(_P['nr'])
    _P['base'] = surf(_P['a'], _P['z'], _P['off'])
    _P['jit'] = [RNG.uniform(-1, 1) for _ in range(9)]

_PU = (-1.0, -0.72, -0.34, 0.0, 0.34, 0.72, 1.0)
_PV = (0.0, 0.30, 0.68, 1.0)

def plate_pos(Pl, iu, v, d=0.0):
    """Point of a plate: column iu of _PU across, v 0 (upper edge, under the plate above) .. 1 (lower edge), d 0 top .. 1 underside."""
    u = _PU[iu]
    W, Ln, j = Pl['W'], Pl['Ln'], Pl['jit']
    fe = 1 - 0.42 * abs(u) ** 1.2 + 0.07 * j[iu]                                   # a pointed, chipped lower edge
    along = Ln * (v * fe - 0.30)
    across = u * W * 0.5 * (0.70 + 0.30 * min(1.0, v * 2.2 + 0.25)) * (1 + 0.05 * j[iu + 1])
    ridge = 0.09 * (1 - abs(u)) + 0.035 * (abs(u) < 0.8)                           # a faceted roof: a ridge and two folds
    hgt = Pl['lift'] * v + ridge * (0.5 + 0.5 * v) - 0.10 * abs(u) ** 2 - d * 0.055
    return Pl['base'] + Pl['tg'] * along + Pl['ac'] * across + Pl['nr'] * hgt

def plate(b, Pl):
    nT = len(_PV)

    def col(t, u, co):
        j = round(u * 2 * nT)
        if j >= nT:
            return PL_D
        v = _PV[j]
        c = mix(PL_D, PL_G, ss(0.0, 0.5, v))
        c = mix(c, PL_V, 0.75 * ss(-0.1, 0.6, noise(co, 2.6, 5)) * ss(0.2, 0.8, abs(2 * t - 1) + 0.3))
        return mix(c, PL_L, 0.65 * ss(0.75, 1.0, v) + 0.3 * ss(0.25, 0.0, abs(2 * t - 1)))
    rings = [[plate_pos(Pl, iu, v, 0.0) for v in _PV] + [plate_pos(Pl, iu, v, 1.0) for v in reversed(_PV)] for iu in range(len(_PU))]
    loft(b, rings, 'pl%d' % Pl['i'], col, mat=CHITIN, flat=True)

# ------------------------------------------------------------------ knot spouts, grubs, sacs, slime
KNOTS = [dict(a=radians(10), z=1.72, r=0.27, ln=0.36), dict(a=radians(-96), z=1.38, r=0.30, ln=0.40)]
DRIPS = []                          # (bone, top point, length, parent bone)

def knots(b):
    for i, K in enumerate(KNOTS):
        a, z, r = K['a'], K['z'], K['r']
        d = (rad(a) * 0.93 + Z * 0.30).normalized()
        c0 = surf(a, z, -0.18)
        c1 = surf(a, z) + d * K['ln']
        K['d'], K['c1'] = d, c1
        ax = (Z - d * Z.dot(d)).normalized()
        ay = d.cross(ax)
        kc = lambda t, th, co: mix(mix(KNOT_D, BARK, 0.5 + 0.5 * noise(co, 4.0, 2)), KNOT, 0.7 * ss(0.6, 1.0, t))
        b.tube([c0, c0.lerp(c1, 0.6), c1], [r * 1.30, r * 1.12, r * 1.02], 'knot%d' % i, kc, n=14, k=6, up=ax, mod=lumps(0.06, 90 + i),
               mat=WOOD, caps=(True, False))
        ring = [c1 + (ax * cos(th) + ay * sin(th)) * (r * 0.93) + d * (0.015 * sin(3 * th + i)) for th in (2 * pi * j / 16 for j in range(17))]
        b.tube(ring, [r * 0.27] * 17, 'knot%d' % i, lambda t, th, co: mix(KNOT_D, KNOT, 0.45 + 0.6 * noise(co, 5.0, 3)), n=7, up=d,
               mod=lambda t, th: 1 + 0.16 * sin(t * 2 * pi * 5 + i), mat=WOOD, capk=0.3)
        rings = [[c1 - d * (0.34 * f) + (ax * cos(th) + ay * sin(th)) * (r * 0.80 * (1 - 0.75 * f)) for th in (2 * pi * j / 14 for j in range(14))]
                 for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
        loft(b, rings, 'knot%d' % i, lambda t, u, co: mix(L(0.10, 0.06, 0.03), L(0.008, 0.006, 0.005), ss(0.0, 0.4, t)), mat=CAVE, caps=(False, True))
        # slime pouring over the lower lip and running down the bark
        p = c1 - ax * (r * 0.72) + d * 0.02
        dome(b, p + ax * 0.10 - d * 0.06, ax * 0.6 + d, r * 0.42, 0.07, 'knot%d' % i, lambda t, u, co: mix(SLIME_D, SLIME_C, t), mat=SLIME, n=10, k=4, seed=i, sink=0.2)
        DRIPS.append(('drip%d' % len(DRIPS), p + d * 0.05, K['ln'] + 0.45 - 0.1 * i, 'knot%d' % i))

GRUBS = [dict(a=radians(-22), z=2.02, ln=0.34, tilt=0.5), dict(a=radians(-76), z=0.62, ln=0.30, tilt=-0.4)]

def grubs(b):
    for i, G in enumerate(GRUBS):
        a, z = G['a'], G['z']
        dz = G['ln'] * 0.5
        da = G['tilt'] * dz / r_tr(a, z)
        pts = [surf(a - da * t, z + dz * t, 0.055 + 0.03 * (1 - t * t)) for t in (-1, -0.5, 0, 0.5, 1)]
        b.tube(pts, [0.05, 0.085, 0.095, 0.085, 0.055], 'grub%d' % i,
               lambda t, th, co: mix(mix(GRUB_D, GRUB, 0.3 + 0.7 * abs(sin(t * pi * 6))), GRUB_D, 0.5 * ss(0.2, -0.6, sin(th))),
               n=8, k=13, up=surf_n(a, z), mod=lambda t, th: 1 - 0.16 * (1 - abs(sin(t * pi * 6))) ** 2, mat=CHITIN, capk=0.8)

# sacs on the trunk: local angle (degrees), height, radius
SACS = [(-108, 1.95, 0.33), (66, 1.50, 0.34), (-74, 1.02, 0.085), (-66, 0.84, 0.065), (-36, 0.50, 0.075), (-28, 1.36, 0.06), (30, 1.10, 0.07),
        (-12, 2.60, 0.07), (150, 1.25, 0.20), (205, 1.05, 0.16), (100, 0.95, 0.13), (-160, 2.0, 0.10)]
NCORE = 4                          # the biggest sacs have a core on its own bone
SHROOMS = [(1, 0.55), (1, 0.72), (6, 0.5), (6, 0.66), (3, 0.6), (4, 0.55), (4, 0.7)]       # glowing caps on the roots: root, position along it

def sac_col(seed):
    def f(t, u, co):
        c = mix(SAC_D, SAC_M, ss(0.12, 0.5, t))
        return mix(c, SAC_L, 0.85 * ss(0.55, 1.0, t))
    return f

def sacs(b):
    order = sorted(range(len(SACS)), key=lambda i: -SACS[i][2])
    for k, i in enumerate(order):
        deg, z, r = SACS[i]
        a = radians(deg)
        c, n = surf(a, z, -0.02), (surf_n(a, z) + Z * 0.15).normalized()
        bn = 'sac%d' % i
        dome(b, c, n, r * 1.30, r * 0.30, 'trunk', lambda t, u, co: mix(BARK_D, MOSS_D, 0.4 * t), mat=WOOD, n=10, k=3, r2=r * 1.05, ax=Z, seed=i, lump=0.12)
        dome(b, c + n * 0.01, n, r * 1.08, r * 0.62, bn, sac_col(i), mat=SAC, n=12 if r > 0.15 else 8, k=6 if r > 0.15 else 4, r2=r * 0.82, ax=Z, seed=i + 3, lump=0.08)
        dome(b, c + n * (r * 0.50) + Z * (r * 0.12), n, r * 0.62, r * 0.24, bn + 'c' if k < NCORE else bn, lambda t, u, co: mix(SAC_L, SAC_H, ss(0.1, 0.8, t)),
             mat=SAC, n=8, k=4, r2=r * 0.46, ax=Z, seed=i, lump=0.06)
    for j, (ri, t) in enumerate(SHROOMS):
        pts = cr(root_pts(ROOTS[ri]), 41)
        p = pts[round(t * 40)] + tanv(ROOTS[ri]['a']) * RNG.uniform(-0.08, 0.08)
        hgt = RNG.uniform(0.20, 0.34)
        p.z += 0.08
        b.tube([p, p + Z * hgt], [0.022, 0.016], 'shroom', mix(SAC_D, SAC_M, 0.5), n=5, mat=SAC, capk=0.5)
        dome(b, p + Z * hgt, Z, 0.07, 0.05, 'shroom', lambda t, u, co: mix(SAC_M, SAC_H, t), mat=SAC, n=8, k=4, seed=j, sink=0.3)

DRIPS_T = [(-8, 1.05, 0.30), (18, 0.82, 0.22), (-40, 1.20, 0.26)]     # slime on the bark: local angle, height, length

def slime(b):
    sc = lambda t, th, co: mix(SLIME_D, SLIME_C, 0.3 + 0.7 * t)
    for deg, z, ln in DRIPS_T:
        DRIPS.append(('drip%d' % len(DRIPS), surf(radians(deg), z, 0.02), ln, 'trunk'))
    for n, p, ln, par in DRIPS:
        a = atan2(p.y, p.x) - A0
        pts = []
        for f in (0.0, 0.3, 0.6, 0.85, 1.0):     # hugging the bark below its start, never inside it
            z = p.z - ln * f
            pts.append(Q(max(hypot(p.x, p.y) * (1 - 0.5 * f), r_tr(a, z) + 0.03) if f else hypot(p.x, p.y), a, z))
        b.tube(pts, [0.06, 0.03, 0.022, 0.022, 0.04], n, sc, n=6, k=9, mat=SLIME, capk=0.9)
    a = radians(14)                               # a puddle in front of the mouth
    dome(b, Q(1.78, a, 0.0), Z, 0.30, 0.035, 'puddle', lambda t, u, co: mix(SLIME_D, SLIME_C, t), mat=SLIME, n=12, k=4, r2=0.22, ax=tanv(a),
         lump=0.2, seed=3, sink=0.1)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('trunk', (0, 0, 0), (0, 0, 0.5), 'root')
for i, R in enumerate(ROOTS):
    h = Q(1.0, R['a'], 0.10)
    bone('rt%d' % i, h, h + (root_pts(R)[-1] - h).normalized() * 0.4, 'root')
for C in CLUSTERS:
    i = C['i']
    if C['top']:
        bone('lf0', C['c'] - Z * 0.25, C['c'] + Z * 0.15, 'trunk')
    else:
        h = Q(0.22, C['a'], 2.8)
        bone('br%d' % i, h, h + (C['c'] - h).normalized() * 0.5, 'trunk')
        bone('lf%d' % i, C['c'] - C['n'] * 0.12, C['c'] + C['n'] * 0.28, 'br%d' % i)
for A in AMBERS:
    bone('amb%d' % A['i'], A['c'], A['c'] - Z * 0.3, 'lf%d' % A['cl'])
for Pl in PLATES:
    h = plate_pos(Pl, 3, 0.0, 1.0) - Pl['nr'] * 0.10
    bone('pl%d' % Pl['i'], h, h + Pl['tg'] * 0.3, 'trunk')
for i, K in enumerate(KNOTS):
    h = surf(K['a'], K['z'], -0.25)
    bone('knot%d' % i, h, h + (rad(K['a']) * 0.93 + Z * 0.30).normalized() * 0.3, 'trunk')
for i, G in enumerate(GRUBS):
    h = surf(G['a'], G['z'], -0.03)
    bone('grub%d' % i, h, h + Z * 0.2, 'trunk')
_big = sorted(range(len(SACS)), key=lambda i: -SACS[i][2])[:NCORE]
for i, (deg, z, r) in enumerate(SACS):
    h, n = surf(radians(deg), z, -0.08), surf_n(radians(deg), z)
    bone('sac%d' % i, h, h + n * 0.2, 'trunk')
    if i in _big:
        bone('sac%dc' % i, h + n * (0.06 + r * 0.3), h + n * (0.16 + r * 0.3), 'sac%d' % i)
bone('shroom', (0, 0, 0.02), (0, 0, 0.3), 'root')
bone("puddle", Q(1.78, radians(14), 0.0), Q(1.78, radians(14), 0.2), "root")

# ------------------------------------------------------------------ model
def build(b):
    trunk(b)
    roots(b)
    canopy(b)
    amber(b)
    for Pl in PLATES:
        plate(b, Pl)
    knots(b)
    grubs(b)
    sacs(b)
    slime(b)
    for n, p, par in ADRIPS:
        bone(n, p + Z * 0.08, p - Z * 0.1, par)
    for n, p, ln, par in DRIPS:
        bone(n, p, p - Z * 0.15, par)
    out = 0
    for v in b.bm.verts:           # nothing below the ground, nothing outside the footprint
        if max(abs(v.co.x), abs(v.co.y)) > 2.5 or v.co.z < -0.0:
            out += max(abs(v.co.x), abs(v.co.y)) > 2.53 or v.co.z < -0.25
            v.co.x, v.co.y, v.co.z = max(-2.5, min(2.5, v.co.x)), max(-2.5, min(2.5, v.co.y)), max(0.0, v.co.z)
    print('UNIT clamped far', out, 'verts', len(b.bm.verts), flush=True)

# ------------------------------------------------------------------ clips
NRT, NCL, NAMB, NPL, NSAC = len(ROOTS), len(CLUSTERS), len(AMBERS), len(PLATES), len(SACS)
RTN = ['rt%d' % i for i in range(NRT)]
LFN = ['lf%d' % i for i in range(NCL)]
BRN = ['br%d' % i for i in range(1, NCL)]
AMN = ['amb%d' % i for i in range(NAMB)]
PLN = ['pl%d' % i for i in range(NPL)]
SACN = ['sac%d' % i for i in range(NSAC)]
COREN = ['sac%dc' % i for i in _big]
ADN = ['adrip%d' % i for i in range(sum(2 if A['r'] > 0.35 else 1 for A in AMBERS))]
DRN = ['drip%d' % i for i in range(len(KNOTS) + len(DRIPS_T))]
MOVED = LFN + BRN + PLN + ['grub0', 'grub1']
SCALED = RTN + LFN + BRN + AMN + PLN + SACN + COREN + ADN + DRN + ['trunk', 'knot0', 'knot1', 'grub0', 'grub1', 'shroom', 'puddle']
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
    sc['trunk'] = (1 + 0.008 * br, 1 + 0.004 * br, 1 + 0.008 * br)
    for C in CLUSTERS:                                      # the rosettes nod and swell as a wind passes round the crown
        i = C['i']
        ph = w - C['a']
        fk['lf%d' % i] = (about(C['ay'], 2.4 * sin(ph)) @ about(C['ax'], 1.4 * sin(ph + 1.1)),)
        sc['lf%d' % i] = (1 + 0.02 * sin(ph + 0.6), 1 - 0.03 * sin(ph + 0.6), 1 + 0.02 * sin(ph + 0.6))
        if not C['top']:
            fk['br%d' % i] = (about(tanv(C['a']), 0.7 * sin(ph - 0.5)),)
    for i, n in enumerate(AMN):                             # the combs swell, their drips stretch and draw back
        sc[n] = uni(1 + 0.03 * sin(w + i * 1.9))
    for i, n in enumerate(ADN):
        sc[n] = (1.0, 1 + 0.35 * (0.5 - 0.5 * cos(w + i * 1.3)), 1.0)
    for i, n in enumerate(DRN):
        sc[n] = (1.0, 1 + 0.30 * (0.5 - 0.5 * cos(w + i * 1.05 + 2.0)), 1.0)
    for i in range(NSAC):
        sc['sac%d' % i] = uni(1 + 0.07 * sin(w + i * 2.1))
    for i, n in enumerate(COREN):                           # the glow pulses: bright cores swell twice per loop
        sc[n] = uni(1 + 0.30 * sin(2 * w + i * 1.7))
    for Pl in PLATES:                                       # the plates lift in a wave
        fk['pl%d' % Pl['i']] = (about(Pl['ac'], 2.2 * sin(w - 0.8 * Pl['i'])),)
    for i, G in enumerate(GRUBS):                           # the grubs crawl a little up and back, stretching
        n = surf_n(G['a'], G['z'])
        fk['grub%d' % i] = (about(n, 7 * sin(2 * w + i)), (0, 0, 0.045 * sin(w + i * 2.0)))
        sc['grub%d' % i] = (1.0, 1 + 0.08 * sin(2 * w + i * 2.0), 1.0)
    sc['shroom'] = (1.0, 1 + 0.05 * sin(w + 1.0), 1.0)
    sc['puddle'] = (1 + 0.04 * sin(w), 1.0, 1 + 0.04 * sin(w))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that swells from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    # the bare base is a low thick stump with stubs of roots; the trunk shoots up out of it
    h = curve([(0, 0.20, 's'), (4, 0.22, 's'), (26, 1.03, 'o'), (31, 1.0, 's')], f)
    wd = curve([(0, 1.12, 's'), (26, 0.98, 's'), (32, 1.0, 's')], f)
    sc['trunk'] = (wd, h, wd)
    for i in range(NRT):                                    # roots creep out to the edge
        t = 2 + (i * 4) % NRT * 1.6
        ln = curve([(0, 0.42, 's'), (t, 0.42, 's'), (t + 18, 1.0, 'o')], f)
        th = curve([(0, 0.5, 's'), (t, 0.5, 's'), (t + 20, 1.0, 'o')], f)
        sc['rt%d' % i] = (th, ln, th)
    for i, n in enumerate(('knot0', 'knot1')):
        t = 24 + 5 * i
        sc[n] = uni(grow(f, t, 9)) if f > t else GONE
    for C in CLUSTERS:                                      # branches push out, then each rosette unfurls from a bud
        i = C['i']
        t = 16 + (i * 3) % NCL * 2.4
        if not C['top']:
            sc['br%d' % i] = uni(grow(f, t, 11)) if f > t else GONE
            fk['br%d' % i] = (about(tanv(C['a']), 22 * curve([(t, 1, 's'), (t + 13, 0, 'o')], f)),)
        t += 7
        s = curve([(t, 0.05, 's'), (t + 12, 1.06, 'o'), (t + 16, 1.0, 's')], f)
        up = curve([(t, 2.2, 's'), (t + 13, 1.0, 'o')], f)
        sc['lf%d' % i] = (s, s * up, s) if f > t else GONE
    for A in AMBERS:                                        # amber wells out under the leaves
        t = 50 + (A['i'] * 3) % NAMB * 1.5
        sc['amb%d' % A['i']] = (grow(f, t, 9),) * 3 if f > t else GONE
    for i, n in enumerate(ADN):
        t = 60 + (i * 5) % len(ADN) * 0.7
        sc[n] = (1.0, curve([(t, 0.05, 's'), (t + 6, 1.0, 'o')], f), 1.0) if f > t else GONE
    for Pl in PLATES:                                       # plates slide out from under the one above
        i = Pl['i']
        t = (30 if Pl['grp'] == 'A' else 36) + 2.6 * (i if Pl['grp'] == 'A' else i - 4)
        sc['pl%d' % i] = GONE if f < t else uni(curve([(t, 0.3, 's'), (t + 7, 1.0, 'o')], f))
        back = curve([(t, 1, 's'), (t + 8, -0.04, 'o'), (t + 10, 0, 's')], f)
        fk['pl%d' % i] = (about(Pl['ac'], -12 * back), tuple(Pl['tg'] * -0.30 * back))
    for i in range(NSAC):                                   # sacs swell one after another, their cores light last
        t = 40 + (i * 5) % NSAC * 1.6
        sc['sac%d' % i] = uni(grow(f, t, 8)) if f > t else GONE
        if i in _big:
            sc['sac%dc' % i] = uni(curve([(t + 8, 0.02, 's'), (t + 12, 1.4, 'o'), (t + 15, 1.0, 's')], f))
    for i in range(2):
        t = 46 + 6 * i
        sc['grub%d' % i] = uni(grow(f, t, 7)) if f > t else GONE
    for i, n in enumerate(DRN):
        t = 58 + 2 * i
        sc[n] = (1.0, curve([(t, 0.05, 's'), (t + 7, 1.0, 'o')], f), 1.0) if f > t else GONE
    sc['shroom'] = (1.0, grow(f, 52, 9), 1.0) if f > 52 else GONE
    sc['puddle'] = uni(grow(f, 62, 8, 0.1)) if f > 62 else GONE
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

NOTE = ('The glowing green sacs and mushrooms, the orange honey amber combs and their drips, the green slime and the black holes (the cave mouth and the insides of the two knot spouts) '
        'stay exactly as rendered: keep their shapes and colours and paint nothing over them. Paint no new sacs, amber, plates, grubs, holes, leaves or branches anywhere: '
        'only bark grain, cracks, moss, fine roots, leaf veins and wear on the shapes that are there.')
UNIT = dict(
    slug='primal_world_tree_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/primal_world_tree_dome_idle.png',
    describe='a huge primal tree, the living apex base of an insect-and-forest faction: a massive trunk of twisted brown bark strands on thick forking roots, a dark cave mouth between two roots, a crown of rosettes of large pointed green leaves on short thick branches, lumpy orange honeycomb amber combs dripping below the leaves, two hollow wooden knot spouts pouring green slime, groups of angular overlapping dark green and purple chitin plates on the trunk, glowing green sacs on the bark and two pale olive grubs',
    paint_style='warm brown bark of twisted rope-like strands with deep dark furrows and vertical grain, dark green moss patches on the roots and the lower trunk, large serrated leaves with a dark green outline, lighter midrib and veins, darker blue-green leaves in the shade below, dark teal-green chitin plates with a purple sheen, pale worn edges and scratches, pale ringed wood on the rims of the knot spouts, segmented pale olive grubs. Earthy, dark and rich in contrast, nothing pale or washed out, no metal.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
