"""Canopy Grove Dome (Sylvan Swarm, tier-2 upgrade of the Ancient Tree Dome, footprint 5 x 5 cells = 5 x 5 m): the
stump has grown into a squat, very thick tree. A flaring root base with forking buttress roots that sprawl to the
footprint's edge carries the Ancient Tree's cave mouth (larger, same place, same claws); a belt of amber honey caps
girds the trunk; short branches hold a broad canopy of leaf rosettes. Shields of angular chitin scales, golden
grilles, hollow pipe stubs and green sacs sit on the base.
Run: ../../kit/unit.sh buildings/canopy_grove_dome stills clip=Idle clip=Construct

As in the Ancient Tree the model is laid out in a local frame whose +x points at the cave mouth and turned by A0
about the vertical, so the mouth shows from the game camera as in the artwork; the flanks differ, so there is a
'left' paint view. The local frame, noise, `loft`, `dome`, the mouth and the clamp pass come from
buildings/ancient_tree_dome/unit.py. Sacs, amber, slime and dark holes are vertex-coloured, unpainted materials."""
import sys, os, json, random
from math import exp, hypot, atan2, degrees
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(2203)
A0 = radians(-40)                 # the local frame's turn about the vertical (the mouth looks along local +x)
EDGE = 2.47                       # half the footprint, less a margin
# ------------------------------------------------------------------ colours and materials
BARK = L(0.40, 0.26, 0.15); BARK_D = L(0.17, 0.10, 0.06); BARK_L = L(0.50, 0.34, 0.20)
CUT_D = L(0.50, 0.37, 0.22); HOLLOW = L(0.07, 0.045, 0.03)
MOSS = L(0.26, 0.36, 0.10); MOSS_D = L(0.14, 0.20, 0.06)
ROOT = L(0.38, 0.25, 0.13); ROOT_D = L(0.20, 0.12, 0.07)
CH_G = L(0.10, 0.27, 0.19); CH_V = L(0.24, 0.14, 0.27); CH_L = L(0.34, 0.50, 0.36); CH_D = L(0.04, 0.07, 0.06)
GOLD = L(0.62, 0.44, 0.14); GOLD_D = L(0.30, 0.19, 0.07)
CLAW = L(0.20, 0.11, 0.12); CLAW_L = L(0.50, 0.36, 0.28); FANG = L(0.74, 0.62, 0.42)
LEAF = L(0.20, 0.40, 0.13); LEAF_L = L(0.36, 0.55, 0.19); LEAF_D = L(0.08, 0.21, 0.09); LEAF_K = L(0.03, 0.08, 0.04)
SAC_D = L(0.04, 0.12, 0.05); SAC_M = L(0.26, 0.50, 0.15); SAC_L = L(0.54, 0.76, 0.30); SAC_H = L(0.80, 0.92, 0.56)
AMB_K = L(0.26, 0.10, 0.02); AMB_D = L(0.52, 0.18, 0.02); AMB_M = L(0.88, 0.40, 0.03); AMB_Y = L(0.95, 0.56, 0.06)
AMB_L = L(1.0, 0.66, 0.12); AMB_W = L(1.0, 0.80, 0.30)
SLIME_C = L(0.42, 0.72, 0.10); SLIME_D = L(0.20, 0.42, 0.06)
WOOD, CHITIN, SAC, AMBERM, SLIME, CAVE, LEAF_M = range(7)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),                                   # bark and roots: soft and matte
    dict(name='Chitin', rough=0.62, coat=0.12),                               # scales, claws, grilles: rough, a faint sheen
    dict(name='Sac', rough=0.3, coat=0.6, emit=0.20, paint=False),            # glowing green sacs, toned by vertex colour
    dict(name='Amber', rough=0.30, coat=0.45, emit=0.20, paint=False),         # glowing amber, toned by vertex colour
    dict(name='Slime', rough=0.12, coat=1.0, emit=0.10, paint=False),         # wet slime
    dict(name='Cave', rough=1.0, coat=0.0, paint=False),                      # the insides of the mouth, pipes and grilles stay dark
    dict(name='Leaf', rough=0.85, coat=0.0),                                  # leaves: matte
]

# ------------------------------------------------------------------ local frame, noise, generic solids (from the Ancient Tree)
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
def U(a, b): return RNG.uniform(a, b)
def adiff(a, b): return (a - b + pi) % (2 * pi) - pi

# ------------------------------------------------------------------ layout tables
ZR = 2.20                                                              # height of the amber ring's middle
SHIELDS = {'A': (radians(-68), 0.95), 'B': (radians(72), 1.22), 'C': (radians(176), 0.95)}   # chitin shields: local angle, height
ROOTS = []
_a = 41.0
while _a < 321:
    a = radians(_a)
    near = min(abs(adiff(a, s[0])) for s in SHIELDS.values()) < 0.30   # roots under a shield stay low
    da = radians(U(-9, 9))
    R = dict(a=a, da=da, hb=U(0.34, 0.48) if near else U(0.95, 1.50), Rt=min(lim(a + da), 3.3) - 0.04, w=U(0.85, 1.2),
             rg=0.2 if near else 1.0, forks=[(U(0.42, 0.62), radians(sg * U(15, 30)), U(0.82, 1.0)) for sg in RNG.sample([1, -1], RNG.choice([1, 2, 2]))])
    ROOTS.append(R)
    _a += U(20, 28)

# ------------------------------------------------------------------ the trunk: a flared base and the upper trunk
def ridge(a):
    """Buttress ridges of the base where the roots leave it."""
    return sum(R['rg'] * exp(-(adiff(a, R['a']) / 0.15) ** 2) for R in ROOTS)

def r_base(a, z):
    """Outer radius of the root flare at local angle a and height z; dented where the cave mouth lies."""
    r = 1.46 + 0.20 * (1 - z / 1.8) + 0.30 * exp(-z / 0.45) + 0.05 * noise(Q(1.8, a, z * 0.6), 2.2, 1) + 0.04 * cos(2 * a + 0.6)
    r += 0.035 * sin(a * 17 + 2.5 * noise(Q(1.0, a, z * 0.5), 2.0, 3)) * ss(0.0, 0.5, z)          # bark furrows
    r *= 1 + 0.10 * ridge(a) * ss(1.7, 0.2, z)
    r -= 0.42 * exp(-(adiff(a, 0) / 0.50) ** 4) * ss(1.75, 1.25, z)
    return min(r, lim(a, 0.22))

def base_top(a):
    return 1.70 + 0.10 * noise(V((cos(a) * 3, sin(a) * 3, 0)), 3.0, 7) + 0.24 * abs(sin(a * 9.5 + 1.0)) ** 1.6

def r_up(a, z):
    """Radius of the upper trunk: a waist above the ring, flaring into the branches; vertical furrows."""
    r = 1.24 + 0.16 * ((z - 2.9) / 1.4) ** 2 + 0.16 * ss(3.25, 3.85, z)
    return r + 0.05 * noise(Q(1.3, a, z * 0.3), 5.0, 2) + 0.03 * cos(3 * a + 1.0) + 0.03 * sin(a * 13 + 2.5 * noise(Q(1.0, a, z * 0.4), 2.0, 4))

def trunk_top(a):
    return 3.80 + 0.10 * noise(V((cos(a) * 2, sin(a) * 2, 0)), 3.0, 6) + 0.07 * abs(sin(a * 7))

def surf(a, z, off=0.0):
    """Point on the base (off metres out), its outward normal and its upward tangent."""
    e = 0.04
    dr = (r_base(a, z + e) - r_base(a, z - e)) / (2 * e)
    n = (rad(a) - Z * dr).normalized()
    return Q(r_base(a, z), a, z) + n * off, n, (Z + rad(a) * dr).normalized()

def bark_col(co, dark=0.0):
    c = mix(BARK_D, BARK, 0.55 + 0.55 * noise(co, 3.0, 2))
    c = mix(c, BARK_L, 0.35 * ss(0.2, 0.9, noise(co, 5.0, 3)))
    if co.z < 1.1:
        c = mix(c, mix(MOSS_D, MOSS, 0.5 + 0.5 * noise(co, 6.0, 5)), 0.7 * ss(0.45, 0.8, noise(co, 1.9, 4)) * ss(1.2, 0.5, co.z))
    c = mix(c, BARK_D, 0.6 * ss(0.25, 0.0, co.z))
    return mix(c, BARK_D, dark)

NB, NT = 72, 48
FB = (0.0, 0.05, 0.13, 0.24, 0.37, 0.52, 0.67, 0.80, 0.90, 0.97, 1.0)
FT = (0.0, 0.12, 0.25, 0.38, 0.50, 0.62, 0.74, 0.85, 0.93, 1.0)

def trunk(b):
    AS = [2 * pi * j / NB for j in range(NB)]
    rings = [[Q(r_base(a, base_top(a) * f) + 0.09 * ss(0.85, 1.0, f), a, base_top(a) * f) for a in AS] for f in FB]   # ragged bark shards on top
    rings.append([Q(r_base(a, base_top(a)) - 0.08, a, base_top(a) - 0.04) for a in AS])
    loft(b, rings, 'base', lambda t, u, co: bark_col(co, 0.45 * ss(0.2, -0.5, noise(Q(1, u * 2 * pi, 0), 9.0, 8))), mat=WOOD, caps=(False, True))
    AS = [2 * pi * j / NT for j in range(NT)]
    rings = [[Q(r_up(a, 1.5 + (trunk_top(a) - 1.5) * f), a, 1.5 + (trunk_top(a) - 1.5) * f) for a in AS] for f in FT]
    rings.append([Q(r_up(a, 3.8) - 0.25, a, trunk_top(a) - 0.08) for a in AS])
    m = len(rings)
    loft(b, rings, 'trunk', lambda t, u, co: HOLLOW if t > (m - 1.5) / (m - 1) else bark_col(co, 0.5 * ss(0.1, -0.6, noise(Q(1, u * 2 * pi, 0), 8.0, 9))),
         mat=WOOD, caps=(False, True))

# ------------------------------------------------------------------ roots: buttress fins that fork and sprawl to the footprint's edge
def root_pts(R):
    a, da, hb, Rt = R['a'], R['da'], R['hb'], R['Rt']
    r0 = r_base(a, hb) - 0.14
    return [Q(r0, a, hb), Q(r0 + (Rt - r0) * 0.28, a + da * 0.3, hb * 0.55), Q(r0 + (Rt - r0) * 0.62, a + da * 0.7, 0.22),
            Q(r0 + (Rt - r0) * 0.86, a + da * 0.9, 0.10), Q(Rt, a + da, 0.05)]

def roots(b):
    for i, R in enumerate(ROOTS):
        w, hk = R['w'], min(1.0, R['hb'] / 1.1)
        pts = root_pts(R)
        col = lambda t, th, co: bark_col(co, 0.5 * ss(0.3, -0.6, sin(th)))
        b.tube(pts, [(0.16 * w, 0.36 * hk), (0.20 * w, 0.30 * hk), (0.18 * w, 0.20), (0.12 * w, 0.11), (0.05 * w, 0.045)], 'rt%d' % i, col,
               n=10, k=11, e=2.0, mod=lumps(0.12, i), mat=WOOD, capk=0.6)
        path = cr(pts, 41)
        for j, (t0, dang, kl) in enumerate(R['forks']):
            p0 = path[round(t0 * 40)]
            a2 = R['a'] + R['da'] + dang
            end = Q(min(lim(a2, 0.04), 3.3) * kl, a2, 0.035)
            mid = p0.lerp(end, 0.5) + tanv(a2) * (0.10 * (1 if dang > 0 else -1))
            mid.z = max(0.07, p0.z * 0.35)
            b.tube([p0, mid, end], [(0.12 * w, 0.14), (0.09 * w, 0.075), (0.03, 0.028)], 'rt%d' % i, col, n=7, k=8, e=2.0,
                   mod=lumps(0.10, 50 + i * 3 + j), mat=WOOD, capk=0.9)
    for i, (R0, R1) in enumerate(zip(ROOTS, ROOTS[1:])):       # a thin root in every gap
        a = (R0['a'] + R1['a']) / 2 + radians(U(-4, 4))
        da, k = radians(U(-10, 10)), U(0.5, 0.9)
        r0 = r_base(a, 0.3) - 0.10
        r1 = min(r0 + 0.25 + 0.75 * k, lim(a + da, 0.05))
        b.tube([Q(r0, a, 0.40 * k + 0.12), Q((r0 + r1) / 2, a + da * 0.5, 0.13), Q(r1, a + da, 0.035)],
               [(0.11, 0.13), (0.085, 0.08), (0.03, 0.028)], 'rt%d' % i, lambda t, th, co: bark_col(co, 0.2), n=7, k=7, e=2.2,
               mod=lumps(0.08, 90 + i), mat=WOOD, capk=0.8)

# ------------------------------------------------------------------ the amber ring: a honey band under flat overlapping caps
NSEC = 6

def band_r(a, z=ZR): return r_up(a, z) + 0.20
def band_z(a): return ZR + 0.05 * sin(2 * a + 1.0) + 0.03 * noise(V((cos(a), sin(a), 0)), 3.0, 4)

def amber_col(tone, seed):
    """Honey: a dark rim, a clear middle and a pale core; tone 0 (red) .. 1 (yellow)."""
    mid, hi = mix(AMB_M, AMB_Y, tone), mix(AMB_L, AMB_W, tone)
    def f(t, u, co):
        c = mix(AMB_K, AMB_D, ss(0.15, 0.42, t))
        c = mix(c, mid, ss(0.40, 0.72, t))
        c = mix(c, hi, 0.8 * ss(0.78, 1.0, t))
        return mix(c, AMB_D, 0.35 * ss(0.3, 0.85, noise(co, 8.0, seed)))
    return f

BEADS = []
for _i in range(13):
    _a = 2 * pi * _i / 13 + U(-0.04, 0.04)
    _up = 0.07 if _i % 2 else -0.07
    BEADS.append((_a, _up + U(-0.03, 0.03), U(0.34, 0.41), U(0, 1)))
    for _s in (1, -1):                                   # smaller caps in the gaps above and below
        BEADS.append((_a + 2 * pi / 26 + U(-0.03, 0.03), _s * U(0.25, 0.31), U(0.14, 0.20), U(0, 1)))
        BEADS.append((_a + _s * 2 * pi / 80 + U(-0.03, 0.03), -_s * 0.36 * (1 if _up * _s < 0 else 0.0) + _up * 0.2, U(0.09, 0.13), U(0, 1)))

def ring(b):
    AS = [2 * pi * j / NT for j in range(NT)]
    prof = ((-0.14, -0.46), (0.0, -0.36), (0.05, -0.13), (0.05, 0.13), (0.0, 0.36), (-0.14, 0.46))
    rings = [[Q(band_r(a) + dr * (1 + 0.25 * noise(Q(1, a, dz), 4.0, 3)), a, band_z(a) + dz) for a in AS] for dr, dz in prof]
    loft(b, rings, 'ringb', lambda t, u, co: mix(AMB_K, AMB_D, 0.5 + 0.5 * noise(co, 5.0, 2)), mat=AMBERM, caps=(False, False))
    for i, (a, dz, r, tone) in enumerate(BEADS):
        big = r > 0.3
        c = Q(band_r(a) + (0.04 if big else 0.0 if r > 0.135 else 0.10), a, band_z(a) + dz)
        dome(b, c, rad(a) + Z * dz * 1.2, r, r * (0.50 if big else 0.55), 'amb%d' % (int((a % (2 * pi)) / (2 * pi) * NSEC) % NSEC), amber_col(tone, i),
             mat=AMBERM, n=12 if big else 8, k=5 if big else 4, r2=r * U(0.85, 1.15), ax=tanv(a), seed=i, lump=0.12, sink=0.4)

# ------------------------------------------------------------------ branches and the canopy
BRS = []
for _i in range(9):
    _a, _da = 2 * pi * _i / 9 + U(-0.2, 0.2), U(-0.25, 0.25)
    _sg = RNG.choice([1, -1])
    BRS.append(dict(p=[Q(r_up(_a, 3.4) - 0.22, _a, 3.33 + U(-0.1, 0.1)), Q(1.72, _a + _da * 0.5, 3.74 + U(-0.05, 0.08)), fit(Q(2.15, _a + _da, 4.06), 0.12)],
                    q=fit(Q(2.0, _a + _da * 0.5 - _sg * U(0.3, 0.45), 4.14), 0.12)))

def branches(b):
    col = lambda t, th, co: bark_col(co, 0.55 * ss(0.3, -0.7, sin(th)))
    for i, B in enumerate(BRS):
        b.tube(B['p'], [0.21, 0.13, 0.055], 'br%d' % i, col, n=8, k=8, mod=lumps(0.10, 120 + i), mat=WOOD, capk=0.8)
        p1 = B['p'][1]
        b.tube([p1, p1.lerp(B['q'], 0.5) + Z * 0.06, B['q']], [0.10, 0.075, 0.04], 'br%d' % i, col, n=6, k=6, mod=lumps(0.10, 140 + i), mat=WOOD, capk=0.8)

ROS = []      # leaf rosettes: centre, normal, blade length, number of blades, droop, tone, turn
def _ros(r, a, z, tilt, Lb, nb, droop, tone):
    ROS.append(dict(c=Q(r, a, z), n=(Z * cos(tilt) + rad(a) * sin(tilt)).normalized(), a=a, Lb=Lb, nb=nb, droop=droop, tone=tone, ph=U(0, 6.28)))
for _i in range(9):
    _ros(1.62 + U(-0.10, 0.12), 2 * pi * _i / 9 + U(-0.12, 0.12), 4.32 + U(-0.08, 0.10), radians(22), U(0.86, 1.02), RNG.choice([6, 7]), 0.17, U(0.15, 0.6))
for _i in range(6):
    _ros(0.88 + U(-0.08, 0.08), 2 * pi * (_i + 0.5) / 6 + U(-0.15, 0.15), 4.70 + U(-0.06, 0.06), radians(13), U(0.84, 0.97), RNG.choice([6, 7]), 0.17, U(0.4, 0.85))
_ros(0.08, 1.0, 5.02, radians(4), 0.88, 7, 0.14, 0.9)
BS = (0.04, 0.20, 0.36, 0.52, 0.66, 0.80, 0.92, 1.0)
BW = (0.22, 0.72, 1.0, 0.74, 0.86, 0.50, 0.22, 0.03)        # a blade's width along it: a shoulder, a notch, a point

def canopy(b):
    dome(b, V((0, 0, 4.06)), Z, 1.62, 0.66, 'canopy', lambda t, u, co: mix(LEAF_K, LEAF_D, 0.5 * t + 0.3 * noise(co, 3.0, 5)), mat=LEAF_M,
         n=20, k=6, lump=0.14, seed=4, sink=0.55)
    for i, Ro in enumerate(ROS):
        c, n = Ro['c'], Ro['n']
        ax = n.orthogonal().normalized()
        ay = n.cross(ax)
        for j in range(Ro['nb']):
            th = Ro['ph'] + 2 * pi * j / Ro['nb'] + U(-0.12, 0.12)
            d = ax * cos(th) + ay * sin(th)
            Lb, W, tone = Ro['Lb'] * U(0.86, 1.08), Ro['Lb'] * U(0.27, 0.33), Ro['tone'] + U(-0.15, 0.15)
            lift = U(0.07, 0.14)
            pts = [fit(c + d * (s * Lb) + n * (lift * Lb * sin(pi * s) - Ro['droop'] * Lb * s * s + 0.03 * j), 0.03) for s in BS]

            def col(t, th2, co, tone=tone):
                k = mix(LEAF_D, mix(LEAF, LEAF_L, tone), ss(-0.3, 0.6, sin(th2)) * (0.55 + 0.45 * ss(0.0, 0.5, t)))
                return mix(k, LEAF_K, 0.5 * ss(0.1, -0.9, sin(th2)))
            b.tube(pts, [(W * w, 0.022 + 0.03 * (1 - s)) for s, w in zip(BS, BW)], 'lf%d' % i, col, n=6, up=n, e=1.5, mat=LEAF_M, capk=0.5)

# ------------------------------------------------------------------ chitin shields, grilles and pipes on the base
ROWS = ((0.42, (0.0,)), (0.10, (-0.5, 0.5)), (-0.24, (-1.0, 0.0, 1.0)))
PLATES = []
for _key, (_a0, _zc) in SHIELDS.items():
    _i = 0
    for _dz, _us in ROWS:
        for _u in _us:
            _a, _z = _a0 + _u * 0.215 + U(-0.02, 0.02), _zc + _dz + U(-0.03, 0.03)
            _p, _n, _t = surf(_a, _z, 0.05)
            _yaw = radians(U(-11, 11))
            _dn, _ac = -_t, tanv(_a)
            _dn, _ac = (_dn * cos(_yaw) + _ac * sin(_yaw)).normalized(), (_ac * cos(_yaw) - _dn * sin(_yaw)).normalized()
            PLATES.append(dict(n='p%s%d' % (_key, _i), i=len(PLATES), base=_p, dn=_dn, ac=_ac, nr=_n, W=U(0.22, 0.28), Ln=U(0.52, 0.64), lift=U(0.10, 0.17)))
            _i += 1
PV = (0.0, 0.18, 0.42, 0.68, 0.88, 1.0)
PW = (0.50, 0.92, 1.0, 0.86, 0.50, 0.06)

def plate(b, Pl):
    """A chunky, angular scale: flat facets, a keel down the middle, a thick edge, a point at the tip."""
    r = random.Random(Pl['i'])
    rings = []
    for v, wf in zip(PV, PW):
        w, keel, th = Pl['W'] * wf, 0.115 * (1 - 0.45 * v) + 0.02, 0.075
        o = Pl['base'] + Pl['dn'] * (Pl['Ln'] * (v - 0.25)) + Pl['nr'] * (Pl['lift'] * v)
        loop = [(-w, 0), (-0.5 * w, keel * 0.5), (0, keel), (0.5 * w, keel * 0.5), (w, 0), (0.55 * w, -th), (-0.55 * w, -th)]
        rings.append([o + Pl['ac'] * (x + r.uniform(-0.012, 0.012)) + Pl['nr'] * (y + r.uniform(-0.012, 0.012)) for x, y in loop])

    def col(t, u, co):
        j = round(u * 7) % 7
        if j >= 5:
            return CH_D
        c = mix(CH_G, CH_V, ss(-0.2, 0.6, noise(co, 4.0, 5)))
        c = mix(c, CH_L, 0.55 * (j == 2) + 0.5 * ss(0.8, 1.0, t))
        return mix(c, CH_D, 0.7 * ss(0.3, 0.0, t) + 0.35 * (j in (0, 4)))
    loft(b, rings, Pl['n'], col, mat=CHITIN, sharp=range(7))
    for f in b.charts[-1][2]:
        f.smooth = False

GRILLES = [(-44, 0.62, 0.19, 0.30), (-21, 0.40, 0.12, 0.20), (50, 1.00, 0.17, 0.28), (156, 0.66, 0.19, 0.30), (203, 0.50, 0.15, 0.24)]   # angle, height, half width, half height

def grilles(b):
    gc = lambda t, th, co: mix(GOLD_D, GOLD, 0.4 + 0.6 * ss(-0.2, 0.8, sin(th)))
    for i, (deg, z, w, h) in enumerate(GRILLES):
        a = radians(deg)
        c, n, t = surf(a, z, 0.0)
        ac, bn = tanv(a), 'grl%d' % i
        dome(b, c, n, h, 0.04, bn, L(0.03, 0.02, 0.012), mat=CAVE, n=12, k=3, r2=w, ax=t, lump=0.05, seed=i)
        loop = [c + n * 0.05 + ac * (cos(th) * w) + t * (sin(th) * h * (1 + 0.12 * sin(th))) for th in (2 * pi * j / 16 for j in range(17))]
        b.tube(loop, [0.04] * 17, bn, gc, n=5, up=n, mod=lumps(0.12, 300 + i), mat=CHITIN, capk=0.3)
        for k in range(4):
            y = h * (-0.62 + 1.24 * k / 3)
            hw = w * sqrt(1 - (y / h) ** 2) * 0.95
            b.tube([c + t * y - ac * hw + n * 0.045, c + t * (y - 0.035) + n * 0.085, c + t * y + ac * hw + n * 0.045], [0.026, 0.032, 0.026], bn, gc,
                   n=5, k=5, up=n, mat=CHITIN, capk=0.3)

PIPES = [(-101, 1.20, (0.75, -0.10, 0.65), 0.50, 0.15), (-113, 0.30, (1.0, -0.35, 0.14), 0.52, 0.18), (84, 1.74, (0.50, 0.10, 0.85), 0.42, 0.11),
         (96, 1.56, (0.60, -0.10, 0.80), 0.34, 0.09), (224, 1.10, (0.80, 0.20, 0.60), 0.46, 0.14)]      # angle, height, direction (out, around, up), length, radius
PIPE_AT = []
for _deg, _z, _d, _ln, _r in PIPES:
    _a = radians(_deg)
    _dir = (rad(_a) * _d[0] + tanv(_a) * _d[1] + Z * _d[2]).normalized()
    PIPE_AT.append((surf(_a, _z)[0] - _dir * 0.16, _dir, _ln + 0.16, _r))

def pipes(b):
    for i, (p, d, ln, r) in enumerate(PIPE_AT):
        ax = d.orthogonal().normalized()
        ay = d.cross(ax)
        loop = lambda s, k: [p + d * s + (ax * cos(th) + ay * sin(th)) * (r * k * (1 + 0.09 * noise(V((cos(th), sin(th), s * 3)), 2.0, i))) for th in (2 * pi * j / 10 for j in range(10))]
        loft(b, [loop(0, 1.12), loop(ln * 0.5, 1.0), loop(ln * 0.9, 1.0), loop(ln, 1.10), loop(ln + 0.015, 0.78)], 'pipe%d' % i,
             lambda t, u, co: mix(bark_col(co, 0.2), CUT_D, 0.6 * ss(0.8, 1.0, t)), mat=WOOD, caps=(True, False))
        loft(b, [loop(ln + 0.015, 0.78), loop(ln * 0.3, 0.6)], 'pipe%d' % i, lambda t, u, co: mix(L(0.08, 0.05, 0.03), L(0.01, 0.008, 0.006), t), mat=CAVE, caps=(False, True))

# ------------------------------------------------------------------ the cave mouth (the Ancient Tree's, larger)
SN_X, SN_Z = 2.30, 0.66           # the lip's plane and the opening's centre height (local)
LIP_A, LIP_B = 0.62, 0.66         # the opening's half width and half height

def mouth(b):
    def col(t, th, co):
        c = mix(ROOT_D, ROOT, 0.5 + 0.6 * noise(co, 3.0, 2))
        return mix(c, MOSS_D, 0.5 * ss(0.3, 0.8, noise(co, 2.0, 4)))
    b.tube([LW(1.05, 0, 0.66), LW(1.8, 0, 0.66), LW(SN_X, 0, SN_Z)], [(0.84, 0.82), (0.78, 0.78), (LIP_A + 0.02, LIP_B + 0.02)], 'snout',
           col, n=20, k=6, up=Z, mod=lumps(0.04, 70), mat=WOOD, caps=(True, False))
    rings = []
    for i in range(8):               # the tunnel: narrowing and sinking toward its end
        d = i / 7
        f = 1 - 0.72 * d ** 1.3
        rings.append([fit(LW(SN_X - 0.62 * d, cos(th) * (LIP_A - 0.02) * f, SN_Z - 0.10 * d + sin(th) * (LIP_B - 0.02) * f))
                      for th in (2 * pi * j / 20 for j in range(20))])
    loft(b, rings, 'snout', lambda t, u, co: mix(L(0.10, 0.055, 0.03), L(0.008, 0.006, 0.005), ss(0.0, 0.40, t)), mat=CAVE, caps=(False, True))
    lip = [LW(SN_X + 0.02 * sin(3 * th), cos(th) * (LIP_A + 0.03), SN_Z + sin(th) * (LIP_B + 0.03)) for th in (-pi / 2 + 2 * pi * j / 22 for j in range(23))]
    b.tube(lip, [0.13] * 23, 'snout', lambda t, th, co: mix(ROOT_D, ROOT, 0.45 + 0.6 * noise(co, 4.0, 3)), n=8, up=LW(1, 0, 0),
           mod=lambda t, th: 1 + 0.24 * sin(t * 2 * pi * 5 + 1.0) * sin(t * 2 * pi * 2 + 0.3), mat=WOOD, capk=0.3)
    for y, ln, r in ((0.40, 0.24, 0.050), (0.20, 0.32, 0.058), (-0.34, 0.20, 0.042)):    # fangs under the upper lip
        z = SN_Z + LIP_B * sqrt(1 - (y / LIP_A) ** 2) - 0.03
        b.tube([LW(SN_X + 0.06, y, z + 0.03), LW(SN_X + 0.12, y * 0.97, z - ln * 0.55), LW(SN_X + 0.08, y * 0.92, z - ln)], [r, r * 0.7, r * 0.12],
               'snout', lambda t, th, co: mix(CLAW_L, FANG, t), n=7, k=6, mat=CHITIN, capk=1.2)
    rc = lambda t, th, co: mix(ROOT_D, ROOT, 0.45 + 0.6 * noise(co, 4.0, 2))
    for s in (1, -1):              # roots running down beside the mouth and trailing on the ground
        for j in range(3):
            x0 = 1.42 + 0.22 * j
            end = fit(LW(2.72 + 0.12 * j + U(0, 0.25), s * (1.15 - 0.14 * j + U(-0.08, 0.08)), 0.03), 0.03)
            b.tube([LW(x0, s * 0.50, 1.50), LW(x0 + 0.25, s * (0.88 + 0.03 * j), 0.92), LW(x0 + 0.52, s * (0.98 - 0.03 * j), 0.16),
                    end.lerp(LW(x0 + 0.52, s * 0.98, 0.05), 0.4) + LW(0, s * 0.08, 0), end], [0.085, 0.08, 0.065, 0.04, 0.014], 'snout', rc,
                   n=6, k=12, mod=lumps(0.10, 230 + j), mat=WOOD, capk=1.0)
    for j in range(7):             # thin tendrils in front of the mouth
        y = -0.62 + 0.21 * j + U(-0.05, 0.05)
        ln, w = U(0.28, 0.62), U(-0.14, 0.14)
        b.tube([fit(LW(SN_X + 0.02, y, 0.05), 0.04), fit(LW(SN_X + ln * 0.5, y * 1.15 + w, 0.035), 0.04), fit(LW(SN_X + ln, y * 1.25 - w, 0.02), 0.03)],
               [0.045, 0.03, 0.01], 'snout', rc, n=5, k=7, mat=WOOD, capk=1.0)

ARM = {s: [LW(SN_X - 0.32, s * 0.66, 1.40), LW(SN_X - 0.04, s * 0.96, 1.12), fit(LW(SN_X + 0.16, s * 0.96, 0.68), 0.06)] for s in (1, -1)}
CLAWS = {s: [[LW(SN_X - 0.06, s * 0.76, 0.16), fit(LW(SN_X + 0.26, s * 0.80, 0.21), 0.06), fit(LW(SN_X + 0.54, s * 0.62, 0.03), 0.02)],
             [LW(SN_X, s * 0.46, 0.08), fit(LW(SN_X + 0.24, s * 0.44, 0.13), 0.06), fit(LW(SN_X + 0.42, s * 0.30, 0.02), 0.02)]] for s in (1, -1)}

def claw_col(t, th, co):
    return mix(mix(CLAW, CH_V, 0.5 * ss(0.2, 0.8, noise(co, 4.0, 6))), CLAW_L, 0.8 * ss(0.55, 1.0, t) + 0.25 * ss(0.5, 1.0, sin(th)))

def claws(b):
    for s in (1, -1):
        n = 'arm' + 'LR'[s < 0]
        k = 1.0 if s > 0 else 0.9
        sh, el, wr = ARM[s]
        b.tube([sh, sh.lerp(el, 0.5) + Z * 0.04, el], [(0.12 * k, 0.095), (0.13 * k, 0.10), (0.10 * k, 0.085)], n, claw_col, n=10, k=7, e=2.6, mat=CHITIN, capk=0.4)
        b.blob(el, Z * 0.11, 0.11, 0.11, n, CLAW, n=8, k=6, mat=CHITIN)
        b.tube([el, el.lerp(wr, 0.5) + LW(0.05, s * 0.04, 0), wr], [(0.095 * k, 0.08), (0.10 * k, 0.085), (0.08, 0.07)], n, claw_col, n=10, k=7, e=2.6, mat=CHITIN, capk=0.4)
        tip = fit(LW(SN_X + 0.32, s * 0.70, 0.16), 0.03)
        b.tube([wr, fit(wr.lerp(tip, 0.5) + LW(0.10, s * 0.06, 0), 0.03), tip], [0.08, 0.055, 0.008], n, claw_col, n=8, k=8, mat=CHITIN, capk=1.5)
        for j, pts in enumerate(CLAWS[s]):
            r = (0.095, 0.07)[j] * k
            b.tube(pts, [r, r * 0.8, r * 0.1], 'claw' + 'LR'[s < 0], claw_col, n=8, k=8, mat=CHITIN, capk=1.5)

# ------------------------------------------------------------------ sacs and slime
def sac_col(seed):
    """A dark rim, a dull green skin, a pale core."""
    def f(t, u, co):
        c = mix(SAC_D, SAC_M, ss(0.12, 0.45, t))
        c = mix(c, SAC_L, 0.85 * ss(0.5, 1.0, t))
        return mix(c, SAC_D, 0.4 * ss(0.25, 0.8, noise(co, 9.0, seed)))
    return f

def bubble_col(lo, hi):
    return lambda t, u, co: mix(lo, hi, ss(0.2, 0.9, t))

EYES = [(-52, 3.02), (128, 3.05), (236, 3.00)]                 # almond sacs in the bark above the ring: angle, height
BSACS = [(-27, 1.02, 0.10), (-17, 0.94, 0.075), (-34, 0.64, 0.07), (102, 0.80, 0.10), (26, 1.52, 0.08), (-140, 1.10, 0.09), (190, 1.45, 0.09)]
CLUSTERS = [(-33, 4), (37, 3), (108, 3), (138, 4), (214, 3), (246, 4)]
CL_AT = []
for _deg, _n in CLUSTERS:
    _a = radians(_deg)
    _l = []
    for _j in range(_n):
        _r = U(0.12, 0.22) if _j else 0.24
        _aj = _a + radians((_j - (_n - 1) / 2) * 8.5 + U(-2, 2))
        _z = U(0.04, 0.12) + (0.24 if _j == _n - 1 else 0.0)
        _l.append((min(r_base(_aj, _z) + 0.24, lim(_aj, _r + 0.03)), _aj, _z, _r))
    CL_AT.append(_l)

def sacs(b):
    for i, (deg, z) in enumerate(EYES):
        a = radians(deg)
        c, n = Q(r_up(a, z) - 0.03, a, z), rad(a)
        dome(b, c, n, 0.42, 0.10, 'trunk', lambda t, u, co: mix(BARK, BARK_D, ss(0.2, 0.8, t)), mat=WOOD, n=12, k=4, r2=0.19, ax=Z, seed=i, lump=0.10)
        dome(b, c + n * 0.05, n, 0.29, 0.10, 'eye%d' % i, sac_col(i), mat=SAC, n=12, k=5, r2=0.115, ax=Z, seed=i + 2, lump=0.06)
        dome(b, c + n * 0.11 + Z * 0.03, n, 0.12, 0.05, 'eye%dc' % i, bubble_col(SAC_L, SAC_H), mat=SAC, n=8, k=4, r2=0.055, ax=Z, seed=i, lump=0.05)
    for i, (deg, z, r) in enumerate(BSACS):
        c, n, t = surf(radians(deg), z, -0.01)
        dome(b, c, n, r * 1.5, r * 0.35, 'base', BARK_D, mat=WOOD, n=10, k=3, r2=r * 1.15, ax=t, seed=i)
        dome(b, c + n * 0.02, n, r * 1.15, r * 0.6, 'bs%d' % i, sac_col(i + 5), mat=SAC, n=10, k=5, r2=r * 0.85, ax=t, seed=i + 1, lump=0.08)
        dome(b, c + n * r * 0.42, n, r * 0.4, r * 0.25, 'bs%d' % i, bubble_col(SAC_L, SAC_H), mat=SAC, n=8, k=3, seed=i)
    for i, l in enumerate(CL_AT):
        for j, (r0, a, z, r) in enumerate(l):
            n = (rad(a) * 0.55 + Z * 0.84).normalized()
            c = Q(r0, a, z)
            dome(b, c, n, r, r * 0.80, 'cl%d' % i, sac_col(i + j), mat=SAC, n=10, k=6, seed=i * 3 + j, lump=0.10, sink=0.6)
            q = c + n * r * 0.55 + tanv(a) * r * U(-0.35, 0.35)
            dome(b, q, n + Z * 0.3, r * 0.36, r * 0.18, 'cl%d' % i, bubble_col(SAC_L, SAC_H), mat=SAC, n=8, k=4, seed=j, lump=0.08)

DRIPS = [(radians(d), U(0.35, 0.75)) for d in (-41, -28, -13, -2, 13, 25, 150, 255)]     # under the ring: angle, length
HANGS = [(i, U(0.45, 0.8)) for i in (1, 3, 6, 8)]                                           # from branch ends: branch, length

def drip_pts(a, ln):
    top, r0 = band_z(a) - 0.36, band_r(a) + 0.20
    return [Q(max(r0 - 0.05 * k, r_base(a, z) + 0.04), a, z) for k, z in enumerate((top, top - ln * 0.4, top - ln * 0.8, top - ln))]

def slime(b):
    sc = lambda t, th, co: mix(SLIME_D, SLIME_C, 0.3 + 0.7 * t)
    for i, (a, ln) in enumerate(DRIPS):
        b.tube(drip_pts(a, ln), [0.06, 0.028, 0.02, 0.042], 'drip%d' % i, sc, n=6, k=8, mat=SLIME, capk=0.9)
    for i, (bi, ln) in enumerate(HANGS):
        p = BRS[bi]['p'][2] - Z * 0.02
        b.tube([p, p - Z * ln * 0.5 + tanv(0.5 * i) * 0.03, p - Z * ln * 0.88, p - Z * ln], [0.032, 0.015, 0.013, 0.032], 'hang%d' % i, sc, n=6, k=8, mat=SLIME, capk=0.9)
    for y, ln in ((-0.19, 0.22), (0.05, 0.32), (0.29, 0.17)):                        # strands in the mouth
        z = SN_Z + LIP_B * sqrt(1 - (y / LIP_A) ** 2) - 0.06
        b.tube([LW(SN_X + 0.03, y, z), LW(SN_X + 0.03, y, z - ln * 0.6), LW(SN_X + 0.03, y, z - ln)], [0.03, 0.012, 0.022], 'snout', sc, n=6, k=6, mat=SLIME, capk=0.9)
    dome(b, fit(LW(SN_X + 0.22, -0.25, 0.0), 0.3), Z, 0.28, 0.035, 'snout', lambda t, u, co: mix(SLIME_D, SLIME_C, t), mat=SLIME, n=12, k=4, r2=0.18,
         ax=LW(0.3, 1, 0), lump=0.2, seed=3, sink=0.1)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.4), 'root')
for i, R in enumerate(ROOTS):
    h = Q(r_base(R['a'], 0.1) - 0.25, R['a'], 0.04)
    bone('rt%d' % i, h, h + (root_pts(R)[-1] - h).normalized() * 0.4, 'root')
bone('trunk', (0, 0, 1.5), (0, 0, 1.9), 'base')
bone('ringb', (0, 0, ZR - 0.4), (0, 0, ZR), 'trunk')
for i in range(NSEC):
    a = 2 * pi * (i + 0.5) / NSEC
    bone('amb%d' % i, Q(1.25, a, ZR), Q(1.55, a, ZR), 'ringb')
for i, B in enumerate(BRS):
    h = B['p'][0] - (B['p'][1] - B['p'][0]).normalized() * 0.1
    bone('br%d' % i, h, h + (B['p'][2] - h).normalized() * 0.4, 'trunk')
bone('canopy', (0, 0, 3.75), (0, 0, 4.15), 'trunk')
for i, Ro in enumerate(ROS):
    bone('lf%d' % i, Ro['c'] - Ro['n'] * 0.15, Ro['c'] + Ro['n'] * 0.15, 'canopy')
for Pl in PLATES:
    h = Pl['base'] - Pl['nr'] * 0.10 - Pl['dn'] * 0.1
    bone(Pl['n'], h, h + Pl['dn'] * 0.3, 'base')
for i, (deg, z, w, h) in enumerate(GRILLES):
    c, n, t = surf(radians(deg), z, -0.08)
    bone('grl%d' % i, c, c + n * 0.2, 'base')
for i, (p, d, ln, r) in enumerate(PIPE_AT):
    bone('pipe%d' % i, p - d * 0.05, p + d * 0.25, 'base')
for i, (deg, z) in enumerate(EYES):
    a = radians(deg)
    bone('eye%d' % i, Q(r_up(a, z) - 0.10, a, z), Q(r_up(a, z) + 0.1, a, z), 'trunk')
    bone('eye%dc' % i, Q(r_up(a, z), a, z + 0.03), Q(r_up(a, z) + 0.1, a, z + 0.03), 'eye%d' % i)
for i, (deg, z, r) in enumerate(BSACS):
    c, n, t = surf(radians(deg), z, -0.06)
    bone('bs%d' % i, c, c + n * 0.15, 'base')
for i, l in enumerate(CL_AT):
    r0, a, z, r = l[0]
    bone('cl%d' % i, Q(r0 - 0.15, a, 0.02), Q(r0 - 0.15, a, 0.02) + (rad(a) * 0.55 + Z * 0.84) * 0.2, 'root')
SNOUT_H = LW(1.25, 0, 0.3)
bone('snout', SNOUT_H, SNOUT_H + LW(0.3, 0, 0), 'base')
for s in (1, -1):
    bone('arm' + 'LR'[s < 0], ARM[s][0], ARM[s][0].lerp(ARM[s][1], 0.8), 'snout')
    bone('claw' + 'LR'[s < 0], CLAWS[s][0][0], CLAWS[s][0][1], 'snout')
for i, (a, ln) in enumerate(DRIPS):
    p = drip_pts(a, ln)[0]
    bone('drip%d' % i, p + Z * 0.04 - rad(a) * 0.05, p - Z * 0.1 - rad(a) * 0.05, 'ringb')
for i, (bi, ln) in enumerate(HANGS):
    p = BRS[bi]['p'][2]
    bone('hang%d' % i, p + Z * 0.02, p - Z * 0.15, 'br%d' % bi)

# ------------------------------------------------------------------ model
def build(b):
    trunk(b)
    roots(b)
    ring(b)
    branches(b)
    canopy(b)
    for Pl in PLATES:
        plate(b, Pl)
    grilles(b)
    pipes(b)
    mouth(b)
    claws(b)
    sacs(b)
    slime(b)
    out = 0
    for v in b.bm.verts:           # nothing below the ground, nothing outside the footprint
        if max(abs(v.co.x), abs(v.co.y)) > 2.5 or v.co.z < -0.0:
            out += max(abs(v.co.x), abs(v.co.y)) > 2.53 or v.co.z < -0.25
            v.co.x, v.co.y, v.co.z = max(-2.5, min(2.5, v.co.x)), max(-2.5, min(2.5, v.co.y)), max(0.0, v.co.z)
    print('UNIT clamped far', out, 'verts', len(b.bm.verts), flush=True)

# ------------------------------------------------------------------ clips
NRT, NBR, NRO, NPL, NGR, NPI, NEY, NBS, NCL, NDR, NHG = (len(ROOTS), len(BRS), len(ROS), len(PLATES), len(GRILLES), len(PIPE_AT), len(EYES), len(BSACS),
                                                        len(CL_AT), len(DRIPS), len(HANGS))
def names(p, n): return [p + str(i) for i in range(n)]
PLN = [Pl['n'] for Pl in PLATES]
LIMBS = ['armL', 'armR', 'clawL', 'clawR']
LFN = names('lf', NRO)
MOVED = PLN + LIMBS + LFN + names('hang', NHG)
SCALED = (names('rt', NRT) + names('amb', NSEC) + names('br', NBR) + LFN + PLN + names('grl', NGR) + names('pipe', NPI) + names('eye', NEY)
          + [n + 'c' for n in names('eye', NEY)] + names('bs', NBS) + names('cl', NCL) + names('drip', NDR) + names('hang', NHG) + LIMBS
          + ['base', 'trunk', 'ringb', 'canopy', 'snout'])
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
    sc['canopy'] = (1 + 0.012 * br, 1 + 0.02 * br, 1 + 0.012 * br)
    for i, Ro in enumerate(ROS):                            # the leaves stir: every rosette nods and turns a little
        fk['lf%d' % i] = (about(tanv(Ro['a']), 2.4 * sin(w + 1.9 * i)) @ about(Ro['n'], 1.6 * sin(w + 1.1 * i + 0.7)), (0, 0, 0))
    for i in range(NSEC):                                   # a glow wave runs round the amber ring twice per loop
        sc['amb%d' % i] = uni(1 + 0.035 * sin(2 * w - 2 * pi * i / NSEC * 2))
    for i in range(NEY):
        sc['eye%d' % i] = uni(1 + 0.06 * sin(w + 2.1 * i))
        sc['eye%dc' % i] = uni(1 + 0.30 * sin(2 * w + 1.7 * i))
    for i in range(NBS):
        sc['bs%d' % i] = uni(1 + 0.09 * sin(w + 1.3 * i))
    for i in range(NCL):
        s = 1 + 0.06 * sin(w + 1.3 * i + 0.5)
        sc['cl%d' % i] = (1 + 0.5 * (s - 1), s, 1 + 0.5 * (s - 1))
    for i in range(NDR):                                    # drips stretch and draw back
        sc['drip%d' % i] = (1.0, 1 + 0.35 * (0.5 - 0.5 * cos(w + i * 1.05)), 1.0)
    for i in range(NHG):
        sc['hang%d' % i] = (1.0, 1 + 0.12 * (0.5 - 0.5 * cos(w + i * 1.6)), 1.0)
        fk['hang%d' % i] = (about(V((1, 0, 0)), 3.0 * sin(w + i * 1.4)), (0, 0, 0))
    for Pl in PLATES:                                       # the shields' scales lift a little
        fk[Pl['n']] = (about(Pl['ac'], -2.2 * (0.5 + 0.5 * sin(w - 0.8 * Pl['i']))), (0, 0, 0))
    sc['snout'] = uni(1 + 0.018 * sin(w + pi))
    for s, n in ((1, 'L'), (-1, 'R')):                      # the claws open a little as the mouth breathes out
        fk['arm' + n] = (Rz(radians(s * 4.0 * sin(w + pi + 0.4))), (0, 0, 0))
        fk['claw' + n] = (Rz(radians(s * 5.5 * sin(w + pi))), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that swells from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)

def pop(f, t, dur):
    return uni(grow(f, t, dur)) if f > t else GONE

def construct(f):
    fk, sc = rest()
    m = curve([(0, 0.90, 's'), (16, 1.0, 'o')], f)          # the root flare swells out of a low stump
    sc['base'] = (m, curve([(0, 0.10, 's'), (13, 1.04, 'o'), (17, 1.0, 's')], f), m)
    for i in range(NRT):                                    # roots creep out of its foot
        t = 3 + (i * 5) % NRT * 1.4
        th = curve([(t, 0.05, 's'), (t + 6, 0.5, 's'), (t + 18, 1.0, 'o')], f)
        sc['rt%d' % i] = (th, curve([(t, 0.03, 's'), (t + 15, 1.0, 'o')], f), th)
    m = curve([(12, 0.70, 's'), (30, 1.0, 'o')], f)         # the trunk rises
    sc['trunk'] = (m, curve([(12, 0.04, 's'), (28, 1.03, 'o'), (32, 1.0, 's')], f), m) if f > 12 else GONE
    sc['snout'] = pop(f, 16, 14)
    for s, n in ((1, 'L'), (-1, 'R')):                      # the claws unfold from the mouth
        t = 30 + (0 if s > 0 else 2)
        sc['arm' + n] = GONE if f < t else uni(curve([(t, 0.2, 's'), (t + 8, 1.0, 'o')], f))
        fk['arm' + n] = (Rz(radians(s * -40 * curve([(t, 1, 's'), (t + 10, -0.08, 'o'), (t + 13, 0, 's')], f))), (0, 0, 0))
        sc['claw' + n] = GONE if f < t + 4 else uni(curve([(t + 4, 0.2, 's'), (t + 11, 1.0, 'o')], f))
        fk['claw' + n] = (Rz(radians(s * -35 * curve([(t + 4, 1, 's'), (t + 13, 0, 'o')], f))), (0, 0, 0))
    m = curve([(28, 0.80, 's'), (37, 1.0, 'o')], f)         # the amber band wells out of the bark, then its caps
    sc['ringb'] = (m, curve([(28, 0.15, 's'), (37, 1.0, 'o')], f), m) if f > 28 else GONE
    for i in range(NSEC):
        sc['amb%d' % i] = pop(f, 34 + 1.7 * ((i * 5) % NSEC), 8)
    for i in range(NBR):                                    # branches reach out
        t = 30 + (i * 4) % NBR * 0.9
        th = curve([(t, 0.1, 's'), (t + 12, 1.0, 'o')], f)
        sc['br%d' % i] = (th, curve([(t, 0.03, 's'), (t + 11, 1.0, 'o')], f), th) if f > t else GONE
    sc['canopy'] = pop(f, 38, 14)
    for i, Ro in enumerate(ROS):                            # leaves unfurl from the middle outward
        t = 43 + (NRO - 1 - i) * 1.1
        sc['lf%d' % i] = pop(f, t, 9)
        fk['lf%d' % i] = (about(tanv(Ro['a']), -30 * curve([(t, 1, 's'), (t + 9, 0, 'o')], f)), (0, 0, 0))
    for Pl in PLATES:                                       # scales slide down out of the one above
        t = 26 + 2.0 * (Pl['i'] % 6) + 3 * (Pl['i'] // 6)
        back = curve([(t, 1, 's'), (t + 8, -0.04, 'o'), (t + 10, 0, 's')], f)
        sc[Pl['n']] = GONE if f < t else uni(curve([(t, 0.3, 's'), (t + 7, 1.0, 'o')], f))
        fk[Pl['n']] = (about(Pl['ac'], 14 * back), tuple(Pl['dn'] * -0.36 * back))
    for i in range(NGR):
        sc['grl%d' % i] = pop(f, 40 + 2.5 * i, 8)
    for i in range(NPI):
        t = 38 + 3 * i
        th = curve([(t, 0.3, 's'), (t + 8, 1.0, 'o')], f)
        sc['pipe%d' % i] = (th, curve([(t, 0.05, 's'), (t + 9, 1.0, 'o')], f), th) if f > t else GONE
    for i in range(NEY):                                    # sacs swell one after another, their cores light last
        t = 46 + 3 * i
        sc['eye%d' % i] = pop(f, t, 9)
        sc['eye%dc' % i] = uni(curve([(t + 9, 0.02, 's'), (t + 13, 1.4, 'o'), (t + 17, 1.0, 's')], f))
    for i in range(NBS):
        sc['bs%d' % i] = pop(f, 48 + 1.8 * i, 8)
    for i in range(NCL):
        sc['cl%d' % i] = pop(f, 44 + i * 2.6, 9)
    for i in range(NDR):
        t = 60 + 0.8 * i
        sc['drip%d' % i] = (1.0, curve([(t, 0.05, 's'), (t + 5, 1.0, 'o')], f), 1.0) if f > t else GONE
    for i in range(NHG):
        t = 60 + 1.5 * i
        sc['hang%d' % i] = (1.0, curve([(t, 0.05, 's'), (t + 6, 1.0, 'o')], f), 1.0) if f > t else GONE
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

NOTE = ('The glowing orange amber ring, the glowing green sacs, the green slime drips, the black cave mouth and the black pipe openings stay exactly as rendered: keep their '
        'shapes and colours and paint nothing over them. Paint no new sacs, amber, plates, claws, pipes, branches or holes anywhere: only bark grain, cracks, moss, fine roots, '
        'leaf veins and wear on the shapes that are there.')
UNIT = dict(
    slug='canopy_grove_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/canopy_grove_dome_idle.png',
    describe='a squat, very thick mutated living tree, the upgraded main base of an insect-and-forest faction: a wide flaring root base of dark brown furrowed bark with heavy forking roots, a dark cave mouth framed by gnarled roots with dark claws and pale fangs, a thick belt of glowing translucent orange-amber honey blobs round the trunk, above it a short trunk and stubby branches carrying a broad flat canopy of large dark green lobed leaves; on the base sit shields of overlapping angular iridescent green-violet chitin scales, golden honeycomb grilles, hollow wooden pipe stubs and clusters of glowing green sacs',
    paint_style='deeply furrowed warm dark brown bark with vertical grain and black cracks, dark green moss in the root crotches, hanging green slime, large maple-like leaves in layered dark and mid greens with pale veins and dark outlines between them, dull green-violet chitin scales with pale worn edges and scratches, golden-brown ribbed grilles over black hollows; deep dark shadow under the canopy and between the roots. Earthy, dark and rich in contrast, nothing pale or washed out, no metal.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
