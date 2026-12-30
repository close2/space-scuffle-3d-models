"""Carapace Mound Dome (sylvan_swarm tech building, footprint 3 x 3 cells = 3 x 3 m, about 1.4 m tall): a lumpy burrow
mound armoured with large dark brown chitin slabs in overlapping rows (blocky ones at the foot, a cap on top), a
burrow mouth at the front under an arch of chitin blocks with an amber glow deep inside, clusters of glowing green
sacs sitting in the gaps where a slab is missing, olive vines running down from them, horn tusks beside the mouth,
moss clumps and grass tufts on the seams.
Run: ../../kit/unit.sh buildings/carapace_mound_dome stills clip=Idle clip=Construct

The game camera stands 60 degrees off +X toward -Y; the mouth looks toward -20 degrees (front right of the screen, as
in the artwork), the big sac cluster faces the camera's left. The flanks differ: the side view is not mirrored and a
'left' view is added. All random numbers come from one seeded generator.
Idle: the mound breathes, the sacs and the glow in the burrow pulse. Construct: a flat bud swells into the mound,
the slabs push out row by row from the foot to the cap, the mouth grows out, vines creep down, the sacs swell and
the burrow lights last."""
import sys, os, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(20270102)
U = RNG.uniform
D = pi / 180
HALF = 1.5

# ------------------------------------------------------------------ colours and materials
EARTH = L(0.10, 0.07, 0.05); EARTH_L = L(0.19, 0.13, 0.08)
MOSS = L(0.25, 0.36, 0.10); MOSS_L = L(0.42, 0.55, 0.16); MOSS_D = L(0.11, 0.17, 0.06)
PL = L(0.37, 0.22, 0.13); PL_L = L(0.52, 0.33, 0.18); PL_D = L(0.20, 0.12, 0.08); PL_DD = L(0.08, 0.05, 0.04)   # the slabs: dark brown
PL_T = L(0.13, 0.27, 0.23); PL_V = L(0.18, 0.12, 0.21)                                                          # teal sheen, violet shade
VINE = L(0.27, 0.28, 0.11); VINE_L = L(0.40, 0.43, 0.16); VINE_D = L(0.12, 0.12, 0.06)
HORN = L(0.52, 0.40, 0.25); HORN_L = L(0.70, 0.60, 0.40); HORN_D = L(0.22, 0.14, 0.09)
SLIME = L(0.42, 0.68, 0.13); SLIME_D = L(0.22, 0.40, 0.07)
SAC_D = L(0.03, 0.22, 0.05); SAC = L(0.15, 0.62, 0.12); SAC_L = L(0.70, 1.0, 0.45)
SOCK = L(0.09, 0.14, 0.06); SOCK_L = L(0.22, 0.29, 0.10)
TUN_D = L(0.12, 0.07, 0.04); AMB_D = L(0.50, 0.20, 0.04); AMB = L(0.95, 0.50, 0.08); AMB_L = L(1.0, 0.80, 0.35)
WOOD, CHITIN, WET, SACM, GLOWM, HORNM = range(6)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),
    dict(name='Chitin', rough=0.82, coat=0.0),
    dict(name='Wet', rough=0.18, coat=1.0),
    dict(name='Sac', emit=0.3, rough=0.15, coat=1.0, paint=False),      # tones from vertex colours
    dict(name='Glow', emit=0.38, rough=0.6, coat=0.0, paint=False),
    dict(name='Horn', rough=0.6, coat=0.08),
]

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)
def edge_r(th): return 1.0 / max(abs(cos(th)), abs(sin(th)))
PH = [U(0, 2 * pi) for _ in range(20)]
def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

# ------------------------------------------------------------------ the mound's shape
DOME_H = 1.46
THM = -38 * D      # where the burrow mouth looks
def adiff(a, b): return (a - b + pi) % (2 * pi) - pi
MER = 2.0           # metres of slope per unit of s, roughly

def RB(th):
    """Radius of the mound's rim: pulled toward the footprint's corners, and wavy."""
    return 1.35 * edge_r(th) ** 0.4 * (1 - 0.10 * exp(-(adiff(th, THM) / 0.55) ** 2)) * (1 + 0.02 * sin(3 * th + PH[0]) + 0.015 * sin(5 * th + PH[1]))

def _dome(th, s):
    phi = s * pi / 2
    lump = 1 + 0.045 * sin(3 * th + 4 * s + PH[2]) * sin(pi * min(1.0, s * 1.3) * 0.9 + 0.3) + 0.035 * sin(5 * th - 6 * s + PH[3]) * s * (1 - s) * 4
    r = RB(th) * cos(phi) ** 0.56 * lump
    z = DOME_H * sin(phi) ** 0.9 * (1 + (0.05 * sin(2 * th + PH[4]) + 0.03 * sin(4 * th + 3 * s + PH[5])) * ss(1.0, 0.6, s))
    return P(r, th, z)

def dome(th, s, d=0.0):
    """(point d metres off the mound's surface, outward normal, downhill direction) at angle th and height
    parameter s (0 at the rim, 1 at the top)."""
    s = min(max(s, 0.0), 0.985)
    p = _dome(th, s)
    ds = (_dome(th, min(s + 0.01, 0.995)) - _dome(th, max(s - 0.01, 0.0))).normalized()
    dt = (_dome(th + 0.01, s) - _dome(th - 0.01, s)).normalized()
    n = dt.cross(ds).normalized()
    if n.dot(rad(th) + Z * 0.5) < 0:
        n = -n
    return p + n * d, n, -ds

def rxy(th, s):
    p = _dome(th, min(max(s, 0.0), 0.97))
    return max(0.25, hypot(p.x, p.y))

# ------------------------------------------------------------------ the burrow mouth
OUTV, TV = rad(THM), tng(THM)
M0 = P(1.47, THM, 0.0)          # the middle of the threshold
TL = 0.95                       # length of the burrow
def tun_w(t): return 0.40 - 0.16 * t
def tun_h(t): return 0.70 - 0.30 * t

def keepout(co):
    """Moves a point that lies inside the burrow out into its wall, so nothing crosses the hole."""
    rel = co - M0
    d = -rel.dot(OUTV)
    if d < -0.03 or d > TL + 0.04:
        return co, False
    t = min(max(d / TL, 0.0), 1.0)
    a, c = tun_w(t) + 0.07, tun_h(t) + 0.07
    u, z = rel.dot(TV), co.z
    q = (u / a) ** 2 + (z / c) ** 2
    if q >= 1:
        return co, False
    if q < 1e-5:
        return co + Z * (c - z), True
    k = 1 / sqrt(q)
    return co + TV * (u * k - u) + Z * (z * k - z), True

# ------------------------------------------------------------------ layout (all fixed by the seed)
ROWS = [(-0.03, 0.25, 9, 1.6), (0.17, 0.47, 7, 1.15), (0.39, 0.69, 7, 1.0), (0.61, 0.87, 5, 1.0)]   # s low, s high, count, thickness
GAP = (0.52, 0.30, 0.0, 0.0)   # half angle each row leaves free about the burrow mouth
NSEC = 3
SAC_AT = [(2, -105, 'big'), (1, -64, 'many'), (3, 40, 'three'), (2, 165, 'big2'), (1, 30, 'pair'), (1, 118, 'many')]   # row, angle, kind
SAC_SETS = {   # (across, uphill, radius) in metres about the cluster's middle
    'big': [(-0.02, 0.03, 0.20), (0.26, 0.10, 0.085), (0.24, -0.12, 0.10), (0.03, -0.26, 0.095), (-0.25, 0.02, 0.075), (-0.17, 0.24, 0.065), (0.10, 0.27, 0.06)],
    'big2': [(0.0, 0.0, 0.17), (0.23, 0.06, 0.08), (-0.20, -0.12, 0.09), (-0.05, 0.22, 0.07)],
    'many': [(0.0, 0.02, 0.105), (0.19, 0.08, 0.08), (-0.18, 0.07, 0.085), (0.11, -0.14, 0.075), (-0.10, -0.15, 0.07), (0.27, -0.06, 0.055), (0.03, 0.20, 0.06)],
    'three': [(-0.12, 0.02, 0.15), (0.14, 0.08, 0.125), (0.05, -0.17, 0.10)],
    'pair': [(-0.10, 0.04, 0.13), (0.14, -0.02, 0.115), (0.02, -0.20, 0.07), (0.0, 0.2, 0.06)],
}


PLATES = []    # (bone, row, angle, s low, s high, half width, tone, thickness, lift, turn)
SACS = []      # (bone, plate bone, angle, s, [(across, uphill, radius)], half width, half length)
for row, (slo, shi, cnt, thick) in enumerate(ROWS):
    step = (2 * pi - 2 * GAP[row]) / cnt
    angs = [THM + GAP[row] + (j + 0.5) * step + (U(-0.05, 0.05) if 0 < j < cnt - 1 or not GAP[row] else 0.0) + (0.4 * step if row == 3 else 0.0) for j in range(cnt)]
    taken = {}
    for i, (r_, a_, kind) in enumerate(SAC_AT):
        if r_ == row:
            j = min(range(cnt), key=lambda j: abs(adiff(angs[j], a_ * D)))
            taken[j] = (i, kind)
    for j, th in enumerate(angs):
        sec = int((th % (2 * pi)) / (2 * pi) * NSEC) % NSEC
        pb = 'p%d_%d' % (row, sec)
        W = step / 2 * rxy(th, (slo + shi) / 2)
        if j in taken:
            i, kind = taken[j]
            SACS.append(('sac%d' % i, pb, th, (slo + shi) / 2 + 0.02, SAC_SETS[kind], W, (shi - slo) / 2 * MER))
            continue
        PLATES.append((pb, row, th, slo + U(-0.02, 0.02), shi + U(-0.02, 0.03), W * U(1.08, 1.2), U(0, 1), thick * U(0.85, 1.2),
                       0.022 * (j % 2) + U(0, 0.012), U(-0.13, 0.13)))
SACS.sort(key=lambda s: s[0])

VINES = []     # (bone, start angle, start s, twist, thickness, phase)
for i, (n, pb, th, s, balls, W, Hm) in enumerate(SACS):
    for k in range(2):
        VINES.append(('vine%d' % i, th + U(-0.9, 0.9) * W / rxy(th, s), s - U(0.02, 0.08), U(-0.45, 0.45), U(0.040, 0.054), U(0, 6)))

TUSKS = [(THM + 0.60, 0.15, 0.30, 0.085, -1), (THM - 0.70, 0.15, 0.38, 0.105, 1)]   # angle, s, length, thickness, which way round the mound it points

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('dome', (0, 0, 0), (0, 0, 0.3), 'root')
for row in range(len(ROWS)):
    for k in range(NSEC):
        h = V((0, 0, 0.25 + 0.12 * row))
        bone('p%d_%d' % (row, k), h, h + rad((k + 0.5) * 2 * pi / NSEC) * 0.15, 'dome')
bone('cap', (0, 0, 0.75), (0, 0, 0.9), 'dome')
bone('mouth', M0 - OUTV * 0.62 + Z * 0.2, M0 - OUTV * 0.45 + Z * 0.2, 'dome')
bone('glow', M0 - OUTV * 0.95 + Z * 0.12, M0 - OUTV * 0.8 + Z * 0.12, 'mouth')
bone('tusk', M0 - OUTV * 0.55 + Z * 0.15, M0 - OUTV * 0.4 + Z * 0.15, 'dome')
for i, (n, pb, th, s, balls, W, Hm) in enumerate(SACS):
    c, nr, _ = dome(th, s)
    bone(n, c - nr * 0.30, c - nr * 0.12, 'dome')
    bone('vine%d' % i, c - nr * 0.25 - Z * 0.05, c - nr * 0.1 - Z * 0.05, 'dome')

# ------------------------------------------------------------------ mesh helpers
def flat(b, vs, uv, mat):
    b.face(vs, uv, mat, uv)
    b.charts[-1][2][-1].smooth = False

def skin(b, rows, bone_, colf, matf, flatf=lambda i: False, floor=()):
    """An open quad grid through rows[i][j]; colf(i, j, position), matf(i) and flatf(i) per strip between row i
    and i + 1. floor: the strips that also get a face joining their two open edges."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + max((rows[i][j] - rows[i - 1][j]).length for j in range(0, n, 3)))
    W = max(sum((r[j + 1] - r[j]).length for j in range(n - 1)) for r in rows)
    b.charts.append([W + 0.12, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(m - 1):
        for j in range(n - 1):
            uv = ((j / (n - 1) * W, per[i]), ((j + 1) / (n - 1) * W, per[i]), ((j + 1) / (n - 1) * W, per[i + 1]), (j / (n - 1) * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]), uv, matf(i), uv)
            b.charts[-1][2][-1].smooth = not flatf(i)
        if i in floor:
            uv = ((W + 0.01, per[i]), (W + 0.11, per[i]), (W + 0.11, per[i + 1]), (W + 0.01, per[i + 1]))
            b.face((vs[i][n - 1], vs[i][0], vs[i + 1][0], vs[i + 1][n - 1]), uv, matf(i), uv)
    return vs

def ptube(b, pts, nrms, radii, bone_, color, n=10, mat=WOOD, capk=1.0, mod=None, k=None):
    """A tube with a surface normal per point instead of one `up`, so that it can climb a curved surface without
    twisting. radii: (across, along the normal); angle th of color/mod: sin(th) > 0 faces the normal."""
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
    c0, c1 = min(radii[0]) * capk, min(radii[-1]) * capk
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
    for end in (0, m - 1):
        sgn = -1 if end == 0 else 1
        tg = (pts[1] - pts[0]).normalized() if end == 0 else (pts[-1] - pts[-2]).normalized()
        t = 0.0 if end == 0 else 1.0
        co = pts[end] + tg * sgn * min(radii[end]) * capk
        pv = b.vert(co, cf(t, pi / 2, co), bone_, t)
        for j in range(n):
            uv = (uvf(end, j), uvf(end, j + 1), ((j + 0.5) / n * circ, 0.0 if end == 0 else c0 + arc[-1] + c1))
            b.face((rings[end][j], rings[end][(j + 1) % n], pv), uv, mat, uv)

def drip(b, p0, ln, bone_, r=0.03):
    b.tube([p0, p0 - Z * ln * 0.55, p0 - Z * ln], [(r * 1.2, r * 0.8), r * 0.5, r * 0.85], bone_,
           lambda t, th, co: mix(SLIME_D, SLIME, ss(-0.5, 0.8, sin(th))), n=6, k=6, mat=WET, capk=0.8)

# ------------------------------------------------------------------ parts
def build_core(b):
    """The mound under the slabs: dark earth with moss, open where the burrow enters."""
    n, rows = 56, [0.0, 0.05, 0.11, 0.18, 0.26, 0.35, 0.45, 0.56, 0.67, 0.78, 0.88, 0.95]
    b.charts.append([5.0, 1.6, []])
    def col(th, s):
        c = mix(EARTH, mix(EARTH_L, MOSS_D, 0.7), ss(0.35, 0.8, noise(th, s)))
        return mix(PL_DD, c, ss(0.0, 0.12, s))
    vs, hit = [], set()
    for s in rows:
        row = []
        for j in range(n):
            th = 2 * pi * j / n
            co, pushed = keepout(_dome(th, s))
            v = b.vert(co, col(th, s), 'dome', s)
            if pushed:
                hit.add(v)
            row.append(v)
        vs.append(row)
    for i in range(len(rows) - 1):
        for j in range(n):
            j1 = (j + 1) % n
            q = (vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j])
            if all(v in hit for v in q):
                continue
            uv = ((j / n * 5.0, rows[i] * 1.4), ((j + 1) / n * 5.0, rows[i] * 1.4), ((j + 1) / n * 5.0, rows[i + 1] * 1.4), (j / n * 5.0, rows[i + 1] * 1.4))
            b.face(q, uv, WOOD, uv)
    top = b.vert(V((0, 0, _dome(0, 0.99).z + 0.01)), col(0, 1), 'dome', 1.0)
    for j in range(n):
        uv = ((j / n * 5.0, 1.4), ((j + 1) / n * 5.0, 1.4), ((j + 0.5) / n * 5.0, 1.55))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], top), uv, WOOD, uv)

def plate(b, bone_, th0, slo, shi, W, tone, thick, lift0, turn, cap=False):
    """A thin faceted chitin slab lying on the mound and following its curve: an irregular outline, a raised
    middle with a ridge running downhill, its upper edge tucked under the row above, its lower edge standing off
    the row below. Flat-shaded, dark."""
    K = 10
    sm, hs = (slo + shi) / 2, (shi - slo) / 2
    Wm, Hm = (0.2 * MER, 0.2 * MER) if cap else (W, hs * MER)

    def at(u, v, lift):
        if cap:
            return dome(atan2(v, u) + turn, 1 - 0.2 * hypot(u, v), lift)[0]
        u, v = u * cos(turn) - v * sin(turn), u * sin(turn) + v * cos(turn)
        s = sm - v * hs
        return dome(th0 + u * W / rxy(th0, s), s, lift)[0]
    edge = (lambda v: lift0 + 0.06) if cap else (lambda v: lift0 + (0.014 + 0.07 * ss(-0.9, 0.9, v)) * thick)
    side = 1 if tone > 0.5 else -1
    b.charts.append([2.3 * Wm, 2.3 * Hm + 0.1, []])
    uvt = lambda u, v: ((u + 1.15) * Wm, (v + 1.15) * Hm)
    O, I, S, uo, ui = [], [], [], [], []
    for k in range(K):
        a = 2 * pi * k / K + U(-0.13, 0.13)
        rho = U(0.86, 1.0) / max(abs(cos(a)), abs(sin(a))) ** 0.55
        u, v = rho * cos(a), rho * sin(a)
        rimc = mix(mix(PL_D, PL_V, U(0.1, 0.6)), PL_L, 0.35 * ss(0.2, -0.8, v))        # a lighter upper edge, a dark lower one
        O.append(b.vert(at(u, v, edge(v)), rimc, bone_, 0.0)); uo.append(uvt(u, v))
        u2, v2 = u * 0.78, v * 0.78
        inc = mix(PL, PL_T, 0.75 * ss(0.05, 0.5, u2 * side) * (0.4 + 0.6 * tone))
        inc = mix(inc, PL_D, 0.35 * ss(0.0, 0.6, v2))
        I.append(b.vert(at(u2, v2, edge(v2) + (0.034 + 0.022 * (1 - abs(u2)) ** 2) * thick), inc, bone_, 0.0)); ui.append(uvt(u2, v2))
        S.append(b.vert(at(u * 0.94, v * 0.94, -0.06), PL_DD, bone_, 0.0))
    C = b.vert(at(0, 0.05, edge(0.05) + 0.068 * thick), mix(PL, PL_L, 0.55), bone_, 0.0)
    y0 = 2.3 * Hm + 0.01
    for k in range(K):
        k1 = (k + 1) % K
        flat(b, (O[k], O[k1], I[k1], I[k]), (uo[k], uo[k1], ui[k1], ui[k]), CHITIN)
        flat(b, (I[k], I[k1], C), (ui[k], ui[k1], uvt(0, 0.05)), CHITIN)
        x0, x1 = k / K * 2.3 * Wm, (k + 1) / K * 2.3 * Wm
        flat(b, (O[k], O[k1], S[k1], S[k]), ((x0, y0), (x1, y0), (x1, y0 + 0.08), (x0, y0 + 0.08)), CHITIN)

def build_plates(b):
    for pb, row, th, slo, shi, W, tone, thick, lift, turn in PLATES:
        plate(b, pb, th, slo, shi, W, tone, thick, lift, turn)
    plate(b, 'cap', 0.0, 0.8, 1.0, 0.0, 0.3, 1.0, 0.02, U(0, 6), cap=True)

def build_moss(b):
    """Moss clumps on the seams above some slabs, a few with grass blades."""
    for i, (pb, row, th, slo, shi, W, tone, thick, lift, turn) in enumerate(PLATES):
        if i % 3 != 1 or row == 0:
            continue
        a = th + U(-0.6, 0.6) * W / rxy(th, shi)
        c, nr, dn = dome(a, shi - 0.04, 0.085)
        t_ = nr.cross(dn).normalized()
        R = U(0.10, 0.15)
        ph = U(0, 6)
        b.blob(c, t_ * R * 1.3, R * 0.9, R * 0.45, pb,
               lambda t, th_, co, ph=ph: mix(MOSS_D, mix(MOSS, MOSS_L, 0.5 + 0.5 * sin(5 * th_ + 9 * t + ph)), ss(-0.2, 0.8, sin(th_))), up=nr, n=7, k=5)
        if i % 2:
            for j in range(4):
                base = c + t_ * U(-0.08, 0.08) + nr * 0.03
                d = (nr + Z * 0.8 + t_ * U(-0.6, 0.6) + dn * U(-0.4, 0.4)).normalized()
                ln = U(0.13, 0.2)
                b.tube([base, base + d * ln * 0.55 + t_ * 0.01, base + d * ln + dn * 0.03], [0.017, 0.013, 0.004], pb,
                       lambda t, th_, co: mix(MOSS, MOSS_L, t), n=4, k=4, capk=1.0)

def build_mouth(b):
    """The burrow: one skin running over the porch's ribbed shell, round the arch of chitin blocks and down the
    inside of the tunnel, so that its faces are consistently oriented; the inside glows amber toward the back."""
    nc = 19
    rows_def = [(0.66, 0.10), (0.42, 0.13), (0.39, 0.09), (0.36, 0.16), (0.19, 0.17), (0.16, 0.10), (0.13, 0.19), (-0.07, 0.20),
                (-0.085, 0.0), (0.06, 0.0), (0.28, 0.0), (0.52, 0.0), (0.75, 0.0), (0.93, 0.0)]
    NSH = 8          # strips before this one are chitin
    jit = [U(0.9, 1.1) for _ in range(nc)]
    rows = []
    for i, (d, ex) in enumerate(rows_def):
        t = min(max(d / TL, 0.0), 1.0)
        row = []
        for j in range(nc):
            a = pi * j / (nc - 1)
            e = ex
            if ex > 0:
                stone = (j + (1 if 2 <= i <= 4 else 0)) % 2 == 0          # grooves between the blocks, shifted from rib to rib
                e = ex * (0.72 if stone and 0 < j < nc - 1 else 1.0) * jit[(j // 2 * 2 + i // 3) % nc]
            w, h = tun_w(t) + e, tun_h(t) + e
            p = M0 - OUTV * d + TV * w * cos(a) + Z * h * sin(a)
            if ex == 0 and i > 8:
                p += TV * 0.03 * sin(9 * t + PH[6]) + Z * 0.02 * sin(4 * a + 7 * t) * sin(a)
            row.append(p)
        rows.append(row)

    def col(i, j, p):
        if i <= NSH:
            tone = jit[(j // 2 * 2 + i // 3) % nc]
            c = mix(PL, PL_L, ss(0.95, 1.1, tone) * 0.7)
            c = mix(c, PL_T, 0.5 * ss(1.0, 0.9, tone) * (j % 4 < 2))
            c = mix(c, PL_DD, 0.85 * (rows_def[i][1] < 0.12) + 0.5 * ss(0.12, 0.0, p.z))
            return mix(c, TUN_D, 1.0 * (i == NSH))
        t = rows_def[i][0] / TL
        fl = ss(0.25, 0.0, sin(pi * j / (nc - 1)))                         # lighter toward the floor
        c = mix(TUN_D, AMB_D, ss(0.0, 0.5, t) * (0.45 + 0.55 * fl))
        return mix(c, AMB, ss(0.55, 1.0, t) * (0.2 + 0.3 * fl))
    vs = skin(b, rows, 'mouth', col, lambda i: CHITIN if i < NSH else GLOWM, lambda i: i < NSH, floor=range(NSH, len(rows) - 1))
    back = b.vert(M0 - OUTV * (TL + 0.02) + Z * 0.14, AMB, 'mouth', 1.0)   # the end of the tunnel
    b.charts.append([0.5, 0.3, []])
    last = vs[-1]
    for j in range(nc):
        j1 = (j + 1) % nc
        uv = ((j / nc * 0.5, 0.0), ((j + 1) / nc * 0.5, 0.0), ((j + 0.5) / nc * 0.5, 0.3))
        b.face((last[j], last[j1], back), uv, GLOWM, uv)
    c = M0 - OUTV * 0.82 + Z * 0.14                                        # the light in the depth, on its own bone
    b.blob(c, TV * 0.16, 0.16, 0.13, 'glow', lambda t, th, co: mix(AMB, AMB_L, sin(pi * t) * ss(-0.3, 0.8, cos(th))), up=OUTV, n=8, k=6, mat=GLOWM)

def build_tusks(b):
    for a, s_, ln, th_, sgn in TUSKS:
        base = dome(a, s_, 0.12)[0]
        d = (tng(a) * sgn * 0.8 + rad(a) * 0.4 - Z * 0.5).normalized()
        nr = (rad(a) + Z * 0.6).normalized()
        ph = U(0, 6)
        b.blob(base - d * th_ * 0.7, d * th_ * 1.9, th_ * 1.7, th_ * 1.5, 'tusk',                                 # the blocky chitin socket
               lambda t, a_, co, ph=ph: mix(mix(PL_D, PL, 0.5 + 0.5 * sin(3 * a_ + ph)), PL_T, 0.35 * ss(0.3, 0.9, sin(2 * a_ + ph))),
               up=nr, n=6, k=4, mat=CHITIN, e=3.5)
        for f in b.charts[-1][2]:
            f.smooth = False
        tip = base + d * (ln + th_)
        tip.z = max(tip.z, 0.03)
        b.tube([base, base + d * (ln * 0.5 + th_) + Z * 0.03, tip], [th_ * 1.05, th_ * 0.8, th_ * 0.12], 'tusk',
               lambda t, a_, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.4, 1.0, t) * ss(-0.2, 0.9, sin(a_))), ss(0.0, 0.35, t)), n=7, k=7, capk=1.2, mat=HORNM)

def sac(b, name, c, nr, R):
    """A glowing green sac: dark at the rim, bright in the middle, a pale highlight, a dark shape floating inside."""
    ax = Z.cross(nr).normalized()
    up = nr.cross(ax)
    hi, blot = (nr + up * 0.55 - ax * 0.4).normalized(), (nr * 0.9 - up * 0.3 + ax * 0.35).normalized()

    def col(t, th, co):
        d = (co - c).normalized()
        core = sin(pi * t) * max(0.0, sin(th))
        c_ = mix(SAC_D, SAC, ss(0.35, 0.95, core))
        c_ = mix(c_, SAC_D, 0.7 * ss(0.93, 0.98, d.dot(blot)))
        return mix(c_, SAC_L, ss(0.90, 0.98, d.dot(hi)))
    big = R > 0.12
    b.blob(c, up * R, R, R * 0.88, name, col, up=nr, n=12 if big else 9, k=9 if big else 6, mat=SACM)

def build_sacs(b):
    for name, pb, th, s, balls, W, Hm in SACS:
        c, nr, dn = dome(th, s, 0.0)
        t_ = nr.cross(dn).normalized()
        ph = U(0, 6)
        b.blob(c + nr * 0.01, t_ * W * 0.9, Hm * 0.82, 0.10, pb,                                                # the membrane the sacs sit in
               lambda t, a, co, ph=ph: mix(SOCK, mix(SOCK_L, VINE, 0.4), ss(0.2, 1.0, sin(a)) * (0.5 + 0.5 * sin(6 * a + 8 * t + ph))),
               up=nr, n=12, k=8, e=2.6)
        for k, (dx, dy, R) in enumerate(balls):
            sc_, nc_, _ = dome(th + dx / rxy(th, s), s + dy / MER, 0.0)
            sac(b, name, sc_ + nc_ * (0.07 + R * 0.30), nc_, R)
            if k == 0 or (k == 3 and len(balls) > 5):
                p0 = sc_ + nc_ * (0.07 + R * 0.9) - Z * R * 0.75
                drip(b, p0, min(p0.z - 0.05, U(0.14, 0.24)), name)

def build_vines(b):
    """Olive vines creeping from the sac clusters down over the slabs to the ground: thick until late."""
    for name, th0, s0, twist, thick, ph in VINES:
        m = 9
        pts, nrm, rr = [], [], []
        fq = U(1.3, 2.2)
        for i in range(m):
            t = i / (m - 1)
            s = s0 * (1 - t) ** 1.15
            th = th0 + (twist * t + 0.12 * sin(fq * pi * t + ph) * sin(pi * t)) / max(0.6, rxy(th0, s) / 1.2)
            a = thick * (0.75 + 0.25 * ss(0.0, 0.12, t)) * (1 - t ** 3) ** 0.7 * (1 + 0.12 * sin(7 * t + ph)) + 0.012
            p, n, _ = dome(th, s, (-0.03 if i == 0 else 0.095) + a * 0.5)
            p.z = max(p.z, a * 0.8)
            pts.append(p); nrm.append(n); rr.append(V((a * 1.1, a * 0.9)))
        def col(t, a_, co, ph=ph):
            c = mix(VINE_D, mix(VINE, VINE_L, 0.5 + 0.5 * sin(3 * a_ + 13 * t + ph)), ss(-0.4, 0.8, sin(a_)))
            return mix(VINE_D, c, ss(0.0, 0.10, co.z))
        ptube(b, pts, nrm, rr, name, col, n=7, k=16, capk=1.6, mod=lambda t, a_, ph=ph: 1 + 0.07 * sin(3 * a_ + 11 * t + ph))

def build(b):
    vert = b.vert
    b.clear = True
    def inside(co, color, bone_, t):   # nothing below the ground, outside the footprint or across the burrow
        co = V(co)
        if b.clear:
            co = keepout(co)[0]
        co.x, co.y, co.z = max(-HALF, min(HALF, co.x)), max(-HALF, min(HALF, co.y)), max(0.004, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_core(b)
    build_plates(b)
    build_moss(b)
    build_sacs(b)
    build_vines(b)
    b.clear = False
    build_mouth(b)
    build_tusks(b)

# ------------------------------------------------------------------ clips
PLN = ['p%d_%d' % (r, k) for r in range(len(ROWS)) for k in range(NSEC)]
SACN = [s[0] for s in SACS]
VINEN = ['vine%d' % i for i in range(len(SACS))]
SCALED = ['dome', 'cap', 'mouth', 'glow', 'tusk'] + PLN + SACN + VINEN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in VINEN}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['dome'] = (1 + 0.005 * br, 1 + 0.020 * br, 1 + 0.005 * br)                 # the mound breathes
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.006 * sin(w - 0.5 - 0.7 * (k // NSEC)))                 # the slabs lift a little, row after row
    sc['cap'] = uni(1 + 0.006 * sin(w - 3.0))
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin((2 if k % 3 == 0 else 1) * w + 2.1 * k))
    for k, n in enumerate(VINEN):
        fk[n] = (Rz(0.008 * sin(w + 1.7 * k)), (0, 0, 0))
    sc['glow'] = uni(1 + 0.16 * sin(w - 1.2))                                     # the light in the burrow swells and fades
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.06):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd = curve([(0, 0.45, 's'), (22, 1.0, 's')], f)
    sc['dome'] = (wd, curve([(0, 0.06, 's'), (24, 1.05, 'o'), (30, 1.0, 's')], f), wd)   # a flat bud swells into the mound
    for k, n in enumerate(PLN):                                                   # the slabs push out, row by row from the foot
        t0 = 3 + 4.5 * (k // NSEC) + 1.5 * (k % NSEC)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 15, 0.3, 1.04))
    sc['cap'] = OFF if f < 22 else uni(grow(f, 22, 12, 0.2))
    sc['mouth'] = OFF if f < 12 else uni(grow(f, 12, 18, 0.05, 1.04))
    sc['tusk'] = OFF if f < 30 else uni(grow(f, 30, 11, 0.05, 1.1))
    for k, n in enumerate(VINEN):
        t0 = 38 + 2.2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 14, 0.05, 1.03))
    for k, n in enumerate(SACN):                                                  # the sacs swell
        t0 = 44 + 2.6 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.05, 1.15))
    sc['glow'] = OFF if f < 60 else uni(curve([(60, 0.03, 's'), (66, 1.3, 'o'), (71, 1.0, 's')], f))   # the burrow lights last
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The chitin plates are dark: deep dark brown with dark teal and violet shading, as dark as the darkest plates of the reference artwork; '
        'they must stay dark and matte, never pale, never grey, never blue-grey. '
        'The round green sacs and the amber glow inside the burrow mouth glow exactly as rendered: keep their shapes and positions and paint nothing over them. '
        'Keep the inside of the burrow mouth an empty dark hole with an amber glow. '
        'Keep every plate, sac, vine and tusk exactly where the render shows it and add no parts: no extra plates, no extra sacs.')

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
    slug='carapace_mound_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/carapace_mound_dome_idle.png',
    describe='an organic alien burrow mound of an insect-and-forest swarm: a low dome armoured with large overlapping dark brown chitin plates in rows, like the shell of a giant beetle, blocky plates at its foot; a round burrow mouth under an arch of chitin blocks with a warm amber glow deep inside; clusters of round glowing green sacs sitting in dark olive membrane in the gaps between the plates; olive green vines running down from the sacs; brown horn tusks beside the mouth; clumps of moss and grass in the seams and green slime drips',
    paint_style='dark matte brown chitin plates with dark teal and violet iridescent shading, darker brown-black outlines and deep shadow in the seams between the plates, fine scratches and pits; olive green moss clumps and grass; olive brown vines; brown horn tusks with grain; wet glossy green slime drips; glowing green sacs; amber glow inside the burrow. Dark, saturated, strong contrast. Nothing metallic, nothing mechanical, nothing pale.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
