"""Infestation Nursery Dome (sylvan_swarm building, footprint 3 x 3 cells = 3 x 3 m, about 1.5 m tall): a low lumpy
olive-brown mound of four lobes with a wide crater on top: a thick segmented lip round a dark shaft, inside a bowl
whose ribbed wall glows green and rises to a hood at the back. Bands of jagged dark teal and violet chitin plates
with rust edges run down the seams between the lobes, lie as a collar in front of the crater and stand along the
hood. Glowing green sacs, pale warty pods and amber beads sit in the lobes; a segmented root ring with horn claws
grips the ground, horn thorns stick out of the side lobes.
Run: ../../kit/unit.sh buildings/infestation_nursery_dome stills clip=Idle clip=Construct

The game camera stands 60 degrees off +X toward -Y; the artwork's front lobe (two pods, one big sac) looks straight
at it (FR), so angles below are given relative to FR, positive toward the right of the screen. The flanks differ:
the side view is not mirrored and a 'left' view is added. All random numbers come from one seeded generator.
Idle: the mound breathes, the lip of the crater tightens and opens, sacs and pods pulse. Construct: a flat bud with
a puckered crater swells, the root ring and claws push out, the plates slide out band by band, the crater opens and
its hood rises, pods, sacs, amber and slime swell last."""
import sys, os, random, json
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(20270131)
U = RNG.uniform
D = pi / 180
HALF = 1.5
FR = -60 * D        # the front: toward the game camera

# ------------------------------------------------------------------ colours and materials (taken from the artwork, darkened)
BODY = L(0.33, 0.29, 0.13); BODY_L = L(0.44, 0.41, 0.20); BODY_D = L(0.20, 0.15, 0.07); BODY_DD = L(0.09, 0.07, 0.04)
RIM = L(0.43, 0.41, 0.23); RIM_L = L(0.55, 0.53, 0.32); RIM_D = L(0.22, 0.20, 0.10)
RUST = L(0.40, 0.23, 0.12); RUST_L = L(0.56, 0.34, 0.16); PL_DD = L(0.06, 0.05, 0.06)
TEAL = L(0.14, 0.27, 0.25); TEAL_L = L(0.22, 0.38, 0.32); VIOLET = L(0.22, 0.17, 0.30); NAVY = L(0.11, 0.12, 0.19); PGREEN = L(0.20, 0.30, 0.14)
HORN = L(0.60, 0.52, 0.35); HORN_L = L(0.76, 0.70, 0.50); HORN_D = L(0.24, 0.17, 0.10)
JOINT = L(0.42, 0.24, 0.19)
POD = L(0.52, 0.52, 0.33); POD_L = L(0.66, 0.66, 0.46); POD_D = L(0.27, 0.25, 0.13); WART = L(0.40, 0.25, 0.12)
SLIME = L(0.38, 0.62, 0.12); SLIME_D = L(0.17, 0.33, 0.06)
SAC_D = L(0.05, 0.27, 0.05); SAC = L(0.26, 0.76, 0.13); SAC_L = L(0.70, 1.0, 0.45); SOCK = L(0.10, 0.13, 0.05)
RIBC = L(0.24, 0.27, 0.10); GLO_D = L(0.04, 0.20, 0.03); GLO = L(0.22, 0.75, 0.08); GLO_L = L(0.55, 0.95, 0.20)
PIT_T = L(0.17, 0.19, 0.08); PIT_B = L(0.015, 0.018, 0.012)
AMB_D = L(0.45, 0.20, 0.04); AMB = L(0.85, 0.48, 0.08); AMB_L = L(0.98, 0.74, 0.28)
WOOD, CHITIN, WET, SACM, GLOWM, HORNM, PITM, AMBM = range(8)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),
    dict(name='Chitin', rough=0.8, coat=0.0),
    dict(name='Wet', rough=0.18, coat=1.0),
    dict(name='Sac', emit=0.3, rough=0.15, coat=1.0, paint=False),      # tones from vertex colours
    dict(name='Glow', emit=0.3, rough=0.6, coat=0.0, paint=False),
    dict(name='Horn', rough=0.6, coat=0.08),
    dict(name='Pit', rough=0.95, coat=0.0, paint=False),
    dict(name='Amber', emit=0.12, rough=0.2, coat=1.0, paint=False),
]

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)
def edge_r(th): return 1.0 / max(abs(cos(th)), abs(sin(th)))
PH = [U(0, 2 * pi) for _ in range(24)]
def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

# ------------------------------------------------------------------ the crater's frame
TILT = 8 * D
AX = Z * cos(TILT) + rad(FR) * sin(TILT)        # the shaft's axis, leaning toward the camera
E1 = rad(FR) * cos(TILT) - Z * sin(TILT)        # in the lip's plane, toward the front
E2 = tng(FR)                                    # toward the right of the screen
CC = V((0, 0, 1.19)) - rad(FR) * 0.04
RJ, HJ = 0.92, -0.15                            # the circle where the mound meets the crater

def cpt(a, r, h):
    """Point of the crater: angle a about its axis from the front, radius r, height h along the axis."""
    return CC + (E1 * cos(a) + E2 * sin(a)) * r + AX * h

def hood(a):
    """Height of the bowl's wall above the lip's plane: low in front, a hood at the back."""
    return 0.075 + 0.16 * ss(0.35, -0.75, cos(a)) + 0.022 * sin(5 * a + PH[12]) + 0.015 * sin(9 * a + PH[13])

# ------------------------------------------------------------------ the mound's shape
BH = 1.15

def RB(th):
    return 1.33 * edge_r(th) ** 0.35 * (1 + 0.05 * cos(4 * (th - FR))) * (1 + 0.02 * sin(3 * th + PH[0]) + 0.015 * sin(5 * th + PH[1]))

def _full(th, u):
    phi = u * pi / 2
    lob = cos(4 * (th - FR))                    # +1 on a lobe's middle, -1 in a seam
    lump = (1 + 0.04 * lob * sin(pi * min(1.0, u * 1.4)) + 0.03 * sin(3 * th + 5 * u + PH[2]) * sin(pi * u)
            + 0.018 * sin(7 * th - 6 * u + PH[3]) * sin(pi * u))
    r = RB(th) * cos(phi) ** 0.27 * lump * (1 - 0.06 * ss(0.22, 0.0, u))
    z = BH * sin(phi) ** 0.72 * (1 + 0.03 * lob * ss(0.2, 0.7, u) + 0.02 * sin(2 * th + PH[4]))
    return P(r, th, z)

def _body(th, s):
    if s <= 0.8:
        return _full(th, s * 0.95)
    return _full(th, 0.76).lerp(cpt(th - FR, RJ, HJ), (s - 0.8) / 0.2)

def dome(th, s, d=0.0):
    """(point d metres off the mound's surface, outward normal, downhill direction) at angle th and height
    parameter s (0 at the rim, 1 where the crater begins)."""
    s = min(max(s, 0.0), 0.99)
    p = _body(th, s)
    ds = (_body(th, min(s + 0.01, 1.0)) - _body(th, max(s - 0.01, 0.0))).normalized()
    dt = (_body(th + 0.01, s) - _body(th - 0.01, s)).normalized()
    n = dt.cross(ds).normalized()
    if n.dot(rad(th) + Z * 0.5) < 0:
        n = -n
    return p + n * d, n, -ds

def rxy(th, s):
    p = _body(th, min(max(s, 0.0), 1.0))
    return max(0.3, hypot(p.x, p.y))

MER = sum((_body(FR + 0.7, (i + 1) / 24) - _body(FR + 0.7, i / 24)).length for i in range(24))
def rel(deg): return FR + deg * D

# ------------------------------------------------------------------ layout (all fixed by the seed)
# chitin plates on the mound: group -> [(angle, s, half width, half length, turn)], from the top of a band down
BANDS = {
    'plL': [(-46, 0.74, 0.27, 0.20, 0.10), (-51, 0.56, 0.29, 0.21, -0.12), (-56, 0.37, 0.32, 0.23, 0.08), (-59, 0.16, 0.35, 0.25, -0.06)],
    'plR': [(41, 0.70, 0.27, 0.19, -0.15), (49, 0.51, 0.31, 0.21, 0.10), (55, 0.31, 0.33, 0.23, -0.05)],
    'plC': [(-26, 0.73, 0.40, 0.31, 0.22), (3, 0.75, 0.27, 0.20, -0.05), (25, 0.74, 0.25, 0.19, 0.12)],
    'plTR': [(76, 0.75, 0.25, 0.19, 0.2), (99, 0.73, 0.27, 0.20, -0.1), (121, 0.68, 0.26, 0.20, 0.15)],
    'plTL': [(-74, 0.76, 0.26, 0.20, -0.2), (-99, 0.74, 0.26, 0.20, 0.12), (-123, 0.70, 0.27, 0.20, -0.1)],
    'plBR': [(133, 0.52, 0.30, 0.21, 0.1), (137, 0.32, 0.33, 0.23, -0.1), (141, 0.13, 0.34, 0.23, 0.05)],
    'plBL': [(-132, 0.54, 0.29, 0.21, -0.08), (-137, 0.34, 0.32, 0.22, 0.12), (-140, 0.14, 0.35, 0.24, -0.04)],
}
HOODPL = [(72, 0.22, 0.14), (103, 0.27, 0.17), (134, 0.28, 0.19), (163, 0.22, 0.17), (197, 0.24, 0.18), (226, 0.29, 0.19), (257, 0.27, 0.17), (288, 0.22, 0.14)]   # angle about the crater, half width, half height
# glowing sacs, pale pods: (bone, angle, s, radius)
SACS = [('sac0', -77, 0.53, 0.17), ('sac1', -89, 0.34, 0.12), ('sac2', -100, 0.20, 0.085), ('sac2', -70, 0.30, 0.055),
        ('sac3', -9, 0.31, 0.15), ('sac4', 4, 0.19, 0.06), ('sac4', -2, 0.45, 0.032), ('sac4', 9, 0.35, 0.028),
        ('sac5', 84, 0.50, 0.15), ('sac6', 74, 0.58, 0.06), ('sac6', 79, 0.37, 0.035),
        ('sac7', 172, 0.46, 0.16), ('sac8', 192, 0.28, 0.10), ('sac8', 203, 0.50, 0.07), ('sac8', 160, 0.62, 0.05)]
PODS = [('pod0', -13, 0.53, 0.125), ('pod1', 12, 0.50, 0.15), ('pod2', -110, 0.44, 0.10), ('pod3', 113, 0.83, 0.11), ('pod4', 158, 0.27, 0.12), ('pod4', 215, 0.34, 0.09)]
AMBER = [('amb0', -11, 0.67, 0.045), ('amb0', -3, 0.69, 0.06), ('amb0', 6, 0.67, 0.04), ('amb0', 23, 0.37, 0.05),
         ('amb1', -63, 0.63, 0.05), ('amb1', -66, 0.57, 0.035), ('amb1', -60, 0.69, 0.03),
         ('amb2', 62, 0.60, 0.05), ('amb2', 66, 0.52, 0.04), ('amb2', 60, 0.68, 0.035),
         ('amb3', 182, 0.68, 0.05), ('amb3', 176, 0.62, 0.035), ('amb3', 150, 0.45, 0.04)]
SLIMES = [('sl0', -23, 0.12, 0.20, 0.13), ('sl0', -8, 0.20, 0.13, 0.12), ('sl1', 88, 0.37, 0.12, 0.13), ('sl2', -86, 0.21, 0.14, 0.11), ('sl3', 180, 0.27, 0.16, 0.12)]
DRIPS = [('sl1', 90, 0.40, 0.20), ('sl0', 13, 0.41, 0.15), ('sl0', -6, 0.22, 0.12), ('sl2', -92, 0.26, 0.12)]   # bone, angle, s, length
ARCS = [(0, 36), (90, 37), (180, 37), (270, 37)]          # the root ring: middle angle of a lobe, half arc
CLAWS = []     # (bone, angle in degrees, size, sideways sweep)
for q, (mid, half) in enumerate(ARCS):
    cnt = 5
    for i in range(cnt):
        a = mid - half + 5 + (2 * half - 10) * i / (cnt - 1) + U(-4, 4)
        CLAWS.append(('ring%d' % q, a, U(0.6, 1.0) + (0.3 if i % 2 == 0 else 0.0), U(-0.55, 0.55)))
THORNS = []    # (bone, angle, s, length, which way round it leans)
for q, mid, cnt in ((1, 90, 4), (3, 270, 6), (2, 180, 3)):
    for i in range(cnt):
        THORNS.append(('thorn%d' % q, mid - 30 + 60 * (i + U(0.2, 0.8)) / cnt, U(0.10, 0.36), U(0.15, 0.26), 1 if q == 1 else -1 if q == 3 else RNG.choice((-1, 1))))

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('body', (0, 0, 0), (0, 0, 0.3), 'root')
bone('crater', CC - AX * 0.15, CC + AX * 0.05, 'body')
bone('hoodpl', CC - AX * 0.10, CC + AX * 0.10, 'crater')
for g, pl in BANDS.items():
    a_, s_ = pl[len(pl) // 2][0], pl[len(pl) // 2][1]
    bone(g, dome(rel(a_), s_, -0.32)[0], dome(rel(a_), s_, -0.17)[0], 'body')
def _surf_bones(items):
    seen = set()
    for it in items:
        if it[0] not in seen:
            seen.add(it[0])
            bone(it[0], dome(rel(it[1]), it[2], -0.16)[0], dome(rel(it[1]), it[2], -0.04)[0], 'body')
_surf_bones(SACS); _surf_bones(PODS); _surf_bones(AMBER); _surf_bones(SLIMES)
for q, (mid, half) in enumerate(ARCS):
    bone('ring%d' % q, P(0.75, rel(mid), 0.08), P(0.9, rel(mid), 0.08), 'body')
for q, mid in ((1, 90), (2, 180), (3, 270)):
    bone('thorn%d' % q, dome(rel(mid), 0.22, -0.3)[0], dome(rel(mid), 0.22, -0.15)[0], 'body')

# ------------------------------------------------------------------ mesh helpers
def flat(b, vs, uv, mat):
    b.face(vs, uv, mat, uv)
    b.charts[-1][2][-1].smooth = False

def loop_skin(b, rows, bonef, colf, matf):
    """A quad grid through rows[i][j], closed round j. bonef(i), colf(i, j, position), matf(i) for the strip
    between row i and i + 1. Returns the vertices."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + max((rows[i][j] - rows[i - 1][j]).length for j in range(0, n, 4)))
    W = max(sum((r[(j + 1) % n] - r[j]).length for j in range(n)) for r in rows)
    b.charts.append([W, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bonef(i), i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(m - 1):
        for j in range(n):
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][(j + 1) % n], vs[i + 1][(j + 1) % n], vs[i + 1][j]), uv, matf(i), uv)
    return vs, W, per[-1]

def ptube(b, pts, nrms, radii, bone_, color, n=10, mat=WOOD, capk=1.0, mod=None, k=None, flatten=False):
    """A tube with a surface normal per point instead of one `up`, so that it can follow a curved surface without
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
            if flatten:
                b.charts[-1][2][-1].smooth = False
    for end in (0, m - 1):
        sgn = -1 if end == 0 else 1
        tg = (pts[1] - pts[0]).normalized() if end == 0 else (pts[-1] - pts[-2]).normalized()
        t = 0.0 if end == 0 else 1.0
        co = pts[end] + tg * sgn * min(radii[end]) * capk
        pv = b.vert(co, cf(t, pi / 2, co), bone_, t)
        for j in range(n):
            uv = (uvf(end, j), uvf(end, j + 1), ((j + 0.5) / n * circ, 0.0 if end == 0 else c0 + arc[-1] + c1))
            b.face((rings[end][j], rings[end][(j + 1) % n], pv), uv, mat, uv)
            if flatten:
                b.charts[-1][2][-1].smooth = False

# ------------------------------------------------------------------ parts
def build_body(b):
    """The mound: one lofted displaced skin from the ground to the circle where the crater begins."""
    n = 72
    S = [0.0, 0.035, 0.08, 0.14, 0.21, 0.29, 0.37, 0.46, 0.55, 0.64, 0.72, 0.80, 0.90, 1.0]
    def col(i, j, p):
        th, s = 2 * pi * j / n, S[i]
        lob = cos(4 * (th - FR))
        c = mix(BODY_D, mix(BODY, BODY_L, ss(0.3, 0.9, noise(th, s))), ss(-0.95, -0.3, lob) * 0.8 + 0.2)
        c = mix(c, BODY_L, 0.3 * ss(0.5, 0.9, s))
        return mix(BODY_DD, c, ss(0.0, 0.10, s))
    rows = [[_body(2 * pi * j / n, s) for j in range(n)] for s in S]
    loop_skin(b, rows, lambda i: 'body', col, lambda i: WOOD)

def build_crater(b):
    """The crater as one skin: the outer wall and crest of the bowl, its ribbed glowing inner wall, the thick
    segmented lip, and the dark shaft. The first row is the mound's last, so the crater can open out of it."""
    n = 96
    def rib(a): return ss(0.0, 0.7, sin(20 * a + 1.3 * sin(3 * a + PH[14])))
    def groove(a): return ss(0.30, 0.0, abs(sin(7 * a + 0.6 * sin(2 * a + PH[15]))))
    def fat(a): return 1 + 0.14 * sin(3 * a + PH[16]) + 0.08 * sin(5 * a + PH[17])
    # (radius, height, kind); kinds: o outer wall, c crest, w ribbed wall, l lip, p shaft
    def prof(a):
        hd, g, f = hood(a), groove(a), fat(a)
        lump = 0.02 * sin(4 * a + PH[18]) + 0.012 * sin(11 * a + PH[19])
        rb = 0.022 * rib(a)
        lh = lambda h: h * f * (1 - 0.38 * g)
        return [(RJ, HJ), (0.85 + lump, hd * 0.45), (0.775 + lump, hd), (0.725 + lump * 0.5, hd + 0.006),
                (0.665 - rb, hd * 0.52 + 0.01), (0.625 - rb, 0.012), (0.60, -0.025),
                (0.588 + 0.012 * g, lh(0.06)), (0.525, lh(0.118)), (0.43, lh(0.108)), (0.36 + 0.01 * g, lh(0.06)), (0.335, -0.02),
                (0.325, -0.14), (0.315, -0.30), (0.285, -0.50), (0.20, -0.66)]
    NW, NL, NP = 3, 6, 11                    # first strip of the ribbed wall, of the lip, of the shaft
    cols = [prof(2 * pi * j / n) for j in range(n)]
    m = len(cols[0])
    rows = [[cpt(2 * pi * j / n, *cols[j][i]) for j in range(n)] for i in range(m)]

    def col(i, j, p):
        a = 2 * pi * j / n
        if i < NW:
            return mix(mix(BODY_D, BODY, 0.5), mix(RIM, RIM_L, 0.5 + 0.5 * sin(6 * a + PH[20])), (0.0, 0.35, 0.9)[i])
        if i < NL:
            if i == NW:
                return mix(RIM, RIBC, 0.5)
            core = (0.0, 1.0, 0.45)[i - NW - 1] if i - NW - 1 < 3 else 0.0
            g = mix(GLO_D, mix(GLO, GLO_L, ss(0.6, 1.0, core) * (1 - rib(a))), core)
            return mix(g, mix(RIBC, RIM, 0.3 * core), rib(a) * 0.85)
        if i <= NP:
            c = mix(RIM, RIM_L, (0.0, 0.3, 1.0, 0.8, 0.3, 0.0)[i - NL] * (0.6 + 0.4 * sin(5 * a + PH[21])))
            c = mix(c, RIM_D, 0.75 * groove(a))
            return mix(c, PIT_T, 0.8) if i == NP else mix(c, RIM_D, 0.6 * (i == NL))
        t = (i - NP) / (m - 1 - NP)
        c = mix(PIT_T, PIT_B, ss(0.0, 0.75, t))
        streak = ss(0.55, 0.9, sin(9 * a + PH[22])) * ss(0.5, -0.5, cos(a)) * ss(0.7, 0.1, t)   # slime on the far wall
        return mix(c, mix(SLIME_D, SLIME, 0.3), 0.55 * streak)
    vs, W, Hc = loop_skin(b, rows, lambda i: 'body' if i == 0 else 'crater', col,
                          lambda i: WOOD if i < NW else GLOWM if i < NL else WOOD if i < NP else PITM)
    bot = b.vert(cpt(0, 0, -0.70), PIT_B, 'crater', 1.0)
    b.charts.append([0.6, 0.25, []])
    for j in range(n):
        uv = ((j / n * 0.6, 0.0), ((j + 1) / n * 0.6, 0.0), ((j + 0.5) / n * 0.6, 0.25))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], bot), uv, PITM, uv)

def plate(b, bone_, at, Wm, Hm, tone, thick, lift0, rise=0.0):
    """A thin faceted chitin plate: a broad upper edge, a jagged pointed lower one, a raised middle with a ridge
    running to the point, a lighter rust edge round dark teal and violet. at(u, v, lift) places it; v = 1 is its
    point, which stands off what lies below it while the upper edge tucks in."""
    K = 14
    edge = lambda v: lift0 + (0.012 + 0.06 * ss(-0.9, 0.9, v)) * thick + rise * ss(0.4, -1.0, v)
    b.charts.append([2.8 * Wm, 2.9 * Hm + 0.1, []])
    uvt = lambda u, v: ((u + 1.4) * Wm, (v + 1.3) * Hm)
    O, I, S, uo, ui = [], [], [], [], []
    hue = U(0, 6)
    for k in range(K):
        a = 2 * pi * (k + 0.5) / K + U(-0.09, 0.09)
        c, s_ = cos(a), sin(a)
        rho = U(0.9, 1.0) / max(abs(c), abs(s_)) ** 0.45 * (1 + 0.32 * max(0.0, s_) ** 5)
        if s_ > 0.1 and k % 2:
            rho *= U(0.74, 0.84)                                                     # the jags of the lower edge
        u, v = rho * c * (1 - 0.22 * ss(0.2, 1.0, s_)), rho * s_
        lit = ss(0.3, -0.9, v) * 0.6 + 0.4 * ss(-0.2, 0.8, sin(a + hue))
        O.append(b.vert(at(u, v, edge(v)), mix(RUST, RUST_L, lit * U(0.5, 1.0)), bone_, 0.0)); uo.append(uvt(u, v))
        u2, v2 = u * 0.76, v * 0.76 + 0.03
        inc = mix(TEAL, VIOLET, ss(-0.5, 0.6, sin(a * 1.0 + hue + 2 * tone)))
        inc = mix(inc, NAVY, 0.55 * ss(0.0, 0.8, v2))
        inc = mix(inc, PGREEN, 0.4 * ss(0.6, 1.0, sin(2 * a + hue)))
        ridge = 0.03 * ss(0.75, 1.0, s_)
        I.append(b.vert(at(u2, v2, edge(v2) + (0.030 + 0.020 * (1 - min(1.0, abs(u2))) ** 2 + ridge) * thick), inc, bone_, 0.0)); ui.append(uvt(u2, v2))
        S.append(b.vert(at(u * 0.95, v * 0.95, edge(v) - 0.035), PL_DD, bone_, 0.0))
    C = b.vert(at(0, 0.08, edge(0.08) + 0.070 * thick), mix(mix(TEAL, TEAL_L, 0.6 * tone), VIOLET, 0.6 * ss(0.5, 1.0, sin(hue))), bone_, 0.0)
    y0 = 2.9 * Hm + 0.01
    for k in range(K):
        k1 = (k + 1) % K
        flat(b, (O[k], O[k1], I[k1], I[k]), (uo[k], uo[k1], ui[k1], ui[k]), CHITIN)
        flat(b, (I[k], I[k1], C), (ui[k], ui[k1], uvt(0, 0.08)), CHITIN)
        x0, x1 = k / K * 2.8 * Wm, (k + 1) / K * 2.8 * Wm
        flat(b, (O[k1], O[k], S[k], S[k1]), ((x1, y0), (x0, y0), (x0, y0 + 0.08), (x1, y0 + 0.08)), CHITIN)

def build_plates(b):
    for g, pl in BANDS.items():
        for i, (a_, sm, W, Hl, turn) in enumerate(pl):
            th0 = rel(a_)
            def at(u, v, lift, th0=th0, sm=sm, W=W, Hl=Hl, turn=turn):
                u, v = u * cos(turn) - v * sin(turn), u * sin(turn) + v * cos(turn)
                s = sm - v * Hl * 1.18 / MER
                return dome(th0 + u * W / rxy(th0, s), s, lift)[0]
            foot = g != 'plC' and i == len(pl) - 1 and sm < 0.2
            plate(b, g, at, W, Hl, U(0, 1), U(0.9, 1.25) * (1.2 if foot else 1.0), 0.012 + 0.012 * (i % 2) + U(0, 0.01),
                  rise=0.17 if g == 'plC' else 0.10 if g in ('plTR', 'plTL') else 0.03 if i == 0 else 0.0)
    for a_, W, Hl in HOODPL:                                                         # standing along the hood, points up
        a0 = a_ * D
        hm = hood(a0) * 0.45
        def at(u, v, lift, a0=a0, hm=hm, W=W, Hl=Hl):
            h = hm + v * Hl
            return cpt(a0 - u * W / 0.82, 0.875 - 0.36 * max(-0.1, min(h, hood(a0))) + 0.06 * max(0.0, h - hood(a0)) + lift, h)
        plate(b, 'hoodpl', at, W, Hl, U(0, 1), U(0.9, 1.2), 0.01)

def sac(b, name, c, nr, R):
    """A glowing green sac, a little flattened and half sunk: dark at the rim, bright in the middle, a pale
    highlight, a dark shape floating inside."""
    ax = Z.cross(nr)
    ax = ax.normalized() if ax.length > 1e-3 else V((1, 0, 0))
    up = nr.cross(ax)
    hi, blot = (nr + up * 0.55 - ax * 0.4).normalized(), (nr * 0.9 - up * 0.3 + ax * 0.35).normalized()

    def col(t, th, co):
        d = (co - c).normalized()
        core = sin(pi * t) * max(0.0, sin(th))
        c_ = mix(SAC_D, SAC, ss(0.15, 0.75, core))
        c_ = mix(c_, SAC_D, 0.7 * ss(0.93, 0.98, d.dot(blot)))
        return mix(c_, SAC_L, ss(0.90, 0.98, d.dot(hi)))
    big = R > 0.11
    b.blob(c, up * R, R * U(0.92, 1.08), R * 0.72, name, col, up=nr, n=12 if big else 8, k=9 if big else 6, mat=SACM)

def build_sacs(b):
    for name, a_, s, R in SACS:
        c, nr, dn = dome(rel(a_), s)
        t_ = nr.cross(dn).normalized()
        if R > 0.05:                                                                 # the dark socket it sits in
            b.blob(c + nr * 0.004, t_ * R * 1.15, R * 1.13, 0.03, name,
                   lambda t, a, co: mix(SOCK, BODY_D, ss(0.3, 1.0, sin(pi * t)) * 0.5), up=nr, n=10, k=6)
        sac(b, name, c + nr * R * 0.16, nr, R)

def build_pods(b):
    """Pale warty pods, half sunk in a darker collar."""
    for name, a_, s, R in PODS:
        c, nr, dn = dome(rel(a_), s)
        t_ = nr.cross(dn).normalized()
        ph = U(0, 6)
        b.blob(c + nr * 0.005, t_ * R * 1.3, R * 1.25, 0.045, name,
               lambda t, a, co: mix(BODY_D, BODY, 0.4 * ss(0.2, 1.0, sin(a))), up=nr, n=10, k=6)
        def col(t, a, co, ph=ph, c=c, nr=nr):
            top = ss(-0.2, 0.9, sin(a)) * sin(pi * t)
            c_ = mix(POD_D, mix(POD, POD_L, ss(0.5, 1.0, top)), ss(0.0, 0.6, top))
            return mix(c_, WART, 0.5 * ss(0.75, 1.0, sin(5 * a + ph) * sin(9 * t + ph)))
        ptube(b, [c + nr * R * 0.22 - t_ * R * cos(pi * (i + 0.5) / 8) for i in range(8)], [nr] * 8,
                  [(R * sin(pi * (i + 0.5) / 8), R * 0.80 * sin(pi * (i + 0.5) / 8)) for i in range(8)], name, col, n=11,
                  capk=0.35, mod=lambda t, a, ph=ph: 1 + 0.06 * sin(5 * a + ph) * sin(9 * t + ph))

def build_amber(b):
    """Amber beads: flat overlapping caps in several honey tones."""
    for name, a_, s, R in AMBER:
        for k in range(2 if R > 0.04 else 1):
            c, nr, dn = dome(rel(a_) + (U(-0.6, 0.6) * R * k) / rxy(rel(a_), s), s + U(-0.5, 0.5) * R * k / MER)
            t_ = nr.cross(dn).normalized()
            r = R * (1.0 if k == 0 else U(0.5, 0.7))
            tone = U(0, 1)
            def col(t, a, co, tone=tone):
                top = sin(pi * t) * max(0.0, sin(a))
                return mix(mix(AMB_D, AMB, 0.3 + 0.7 * tone), AMB_L, ss(0.80, 1.0, top) * 0.8) if top > 0.3 else mix(AMB_D, AMB, tone * ss(0.0, 0.3, top))
            b.blob(c + nr * (0.008 + 0.006 * k), t_ * r * U(1.0, 1.3), r, r * 0.42, name, col, up=nr, n=8, k=6, mat=AMBM)

def build_slime(b):
    """Slime: irregular wet patches lying on the mound under what they drip from, and a few tapered curved drips."""
    for name, a_, s, Wm, Hm in SLIMES:
        K = 11
        th0 = rel(a_)
        b.charts.append([2.4 * Wm, 2.4 * Hm, []])
        ring, uvs = [], []
        for k in range(K):
            a = 2 * pi * k / K
            rho = U(0.55, 1.0) * (1.25 if sin(a) > 0.5 else 1.0)                    # runs downhill
            u, v = rho * cos(a), rho * sin(a)
            s_ = s - v * Hm / MER
            ring.append(b.vert(dome(th0 + u * Wm / rxy(th0, s_), s_, 0.010)[0], mix(SLIME_D, BODY_D, 0.6), name, 0.0))
            uvs.append(((u + 1.2) * Wm, (v + 1.2) * Hm))
        cv = b.vert(dome(th0, s, 0.03)[0], mix(SLIME_D, SLIME, 0.45), name, 0.0)
        for k in range(K):
            k1 = (k + 1) % K
            b.face((ring[k1], ring[k], cv), (uvs[k1], uvs[k], (1.2 * Wm, 1.2 * Hm)), WET, (uvs[k1], uvs[k], (1.2 * Wm, 1.2 * Hm)))
    for name, a_, s0, ln in DRIPS:
        th0, wob = rel(a_), U(-0.06, 0.06)
        pts, nrm, rr = [], [], []
        for i in range(5):
            t = i / 4
            s = s0 - t * ln / MER
            p, n_, _ = dome(th0 + wob * sin(pi * t) / rxy(th0, s), s, 0.018)
            pts.append(p); nrm.append(n_)
            rr.append(V(((0.024, 0.017, 0.011, 0.013, 0.017)[i], (0.016, 0.012, 0.009, 0.011, 0.014)[i])))
        ptube(b, pts, nrm, rr, name, lambda t, a, co: mix(SLIME_D, SLIME, ss(-0.3, 0.9, sin(a))), n=6, mat=WET, k=8, capk=0.9)

def build_ring(b):
    """The root ring at the foot: one lumpy segmented arc per lobe, ending under the plate bands, with chitin
    sleeved horn claws gripping the ground."""
    SR = 0.05
    for q, (mid, half) in enumerate(ARCS):
        name = 'ring%d' % q
        m = 13
        pts, nrm, rr = [], [], []
        ph = U(0, 6)
        for i in range(m):
            t = i / (m - 1)
            th = rel(mid - half + 2 * half * t)
            w = (0.078 + 0.016 * sin(5 * t + ph)) * (0.55 + 0.45 * ss(0.0, 0.14, t) * ss(1.0, 0.86, t))
            p, n_, _ = dome(th, SR + 0.012 * sin(7 * t + ph), 0.035)
            pts.append(p); nrm.append((n_ + Z * 0.3).normalized()); rr.append(V((w * 1.15, w)))
        ng = 9 + q % 2
        def gro(t, ph=ph, ng=ng): return ss(0.22, 0.0, abs(sin(pi * ng * t + 0.5 * sin(6 * t + ph))))
        def col(t, a, co, ph=ph, gro=gro):
            c = mix(RIM_D, mix(RIM, RIM_L, 0.5 + 0.5 * sin(9 * t + ph)), ss(-0.5, 0.8, sin(a)))
            c = mix(c, JOINT, 0.7 * gro(t))
            return mix(BODY_DD, c, ss(0.0, 0.07, co.z))
        ptube(b, pts, nrm, rr, name, col, n=8, k=4 * ng + 1, capk=1.0, mod=lambda t, a, gro=gro: 1 - 0.24 * gro(t))
    for name, a_, sz, sweep in CLAWS:
        th = rel(a_)
        base, n_, _ = dome(th, SR, 0.05)
        out, tg = rad(th), tng(th)
        d0 = (out + tg * sweep * 0.5 - Z * 0.15).normalized()
        ph = U(0, 6)
        b.blob(base + d0 * 0.05 * sz, d0 * 0.105 * sz, 0.068 * sz, 0.062 * sz, name,                         # the chitin sleeve
               lambda t, a, co, ph=ph: mix(mix(NAVY, TEAL, 0.5 + 0.5 * sin(2 * a + ph)), RUST, 0.5 * ss(0.6, 1.0, t)),
               up=Z, n=6, k=4, mat=CHITIN, e=3.0)
        for f in b.charts[-1][2]:
            f.smooth = False
        p1 = base + d0 * 0.20 * sz + Z * 0.035 * sz
        tip = base + out * 0.27 * sz + tg * sweep * 0.30 * sz
        tip.z = 0.012
        b.tube([base + d0 * 0.09 * sz, p1, (p1 + tip) / 2 + Z * 0.02 * sz + out * 0.03 * sz, tip], [0.050 * sz, 0.046 * sz, 0.034 * sz, 0.005], name,
               lambda t, a, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.3, 1.0, t) * ss(-0.2, 0.9, sin(a))), ss(0.0, 0.3, t)),
               n=7, k=8, capk=1.2, mat=HORNM)

def build_thorns(b):
    """Horn thorns on the side lobes: leaning round the mound and curving up, never straight along the normal."""
    for name, a_, s, ln, sgn in THORNS:
        th = rel(a_)
        base, n_, _ = dome(th, s, -0.02)
        d = (rad(th) * 0.85 + tng(th) * sgn * U(0.25, 0.6) + Z * U(-0.1, 0.15)).normalized()
        r = ln * U(0.17, 0.21)
        b.blob(base + d * 0.02, d * r * 1.3, r * 1.5, r * 1.4, name, lambda t, a, co: mix(RIM_D, RIM, ss(0.2, 0.9, t)), up=Z, n=7, k=4)
        b.tube([base, base + d * ln * 0.5 - Z * 0.01, base + d * ln * 0.85 + Z * ln * 0.10, base + d * ln + Z * ln * 0.30 + tng(th) * sgn * ln * 0.12],
               [r, r * 0.85, r * 0.5, 0.004], name,
               lambda t, a, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.4, 1.0, t)), ss(0.0, 0.35, t)), n=7, k=8, capk=1.2, mat=HORNM)

def build(b):
    vert = b.vert
    def inside(co, color, bone_, t):   # nothing below the ground or outside the footprint
        co = V(co)
        co.x, co.y, co.z = max(-HALF, min(HALF, co.x)), max(-HALF, min(HALF, co.y)), max(0.004, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_body(b)
    build_crater(b)
    build_plates(b)
    build_ring(b)
    build_thorns(b)
    build_pods(b)
    build_sacs(b)
    build_amber(b)
    build_slime(b)

# ------------------------------------------------------------------ clips
def _names(items):
    out = []
    for it in items:
        if it[0] not in out:
            out.append(it[0])
    return out
PLN = list(BANDS)
SACN, PODN, AMBN, SLN = _names(SACS), _names(PODS), _names(AMBER), _names(SLIMES)
RINGN = ['ring%d' % q for q in range(4)]
THORNN = ['thorn1', 'thorn2', 'thorn3']
SCALED = ['body', 'crater', 'hoodpl'] + PLN + SACN + PODN + AMBN + SLN + RINGN + THORNN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in RINGN}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.004 * br, 1 + 0.022 * br, 1 + 0.004 * br)                 # the mound breathes
    lp = sin(w - 1.1)
    sc['crater'] = (1 - 0.030 * lp, 1 + 0.035 * lp, 1 - 0.030 * lp)               # the lip tightens and opens
    sc['hoodpl'] = uni(1 + 0.008 * sin(w - 1.6))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.007 * sin(w - 0.5 - 0.8 * k))                           # the plates lift a little, band after band
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin((2 if k % 3 == 0 else 1) * w + 2.1 * k))
    for k, n in enumerate(PODN):
        sc[n] = uni(1 + 0.03 * sin(w + 1.3 * k + 0.7))
    for k, n in enumerate(RINGN):
        fk[n] = (Rz(0.006 * sin(w + 1.6 * k)), (0, 0, 0))                         # the claws knead the ground
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.06):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd = curve([(0, 0.42, 's'), (22, 1.0, 's')], f)
    sc['body'] = (wd, curve([(0, 0.07, 's'), (24, 1.05, 'o'), (30, 1.0, 's')], f), wd)   # a flat bud swells into the mound
    for k, n in enumerate(RINGN):                                                 # the root ring and claws push out
        t0 = 4 + 3 * ((k * 3) % 4)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 14, 0.25, 1.05))
    for k, n in enumerate(PLN):                                                   # the plates slide out, band by band
        t0 = 8 + 2.6 * ((k * 3) % len(PLN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 15, 0.3, 1.04))
    cw = curve([(0, 0.55, 's'), (14, 0.58, 's'), (40, 1.04, 'o'), (47, 1.0, 's')], f)
    sc['crater'] = (cw, curve([(0, 0.2, 's'), (14, 0.3, 's'), (42, 1.06, 'o'), (49, 1.0, 's')], f), cw)   # the puckered crater opens, its hood rises
    sc['hoodpl'] = OFF if f < 40 else uni(grow(f, 40, 13, 0.3, 1.05))
    for k, n in enumerate(THORNN):
        t0 = 34 + 4 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 11, 0.05, 1.1))
    for k, n in enumerate(PODN):
        t0 = 40 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 11, 0.05, 1.12))
    for k, n in enumerate(SACN):                                                  # the sacs swell and light up
        t0 = 46 + 1.7 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.05, 1.15))
    for k, n in enumerate(AMBN + SLN):
        t0 = 54 + 1.3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8, 0.05, 1.1))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The jagged chitin plates are dark: dark teal, violet and navy with thin rust-orange edges, as dark as the plates of the reference artwork; '
        'they must stay dark and matte, never pale, never grey. '
        'The round green sacs, the green glow between the ribs inside the crater bowl and the small amber beads glow exactly as rendered: keep their shapes and positions and paint nothing over them. '
        'The shaft in the middle of the crater is an empty dark hole: keep it dark and empty. '
        'Keep every plate, sac, pod, claw and thorn exactly where the render shows it and add no parts: no extra plates, no extra sacs, no extra claws.')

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
    slug='infestation_nursery_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/infestation_nursery_dome_idle.png',
    describe='an organic alien spore nursery of an insect-and-forest swarm: a low lumpy olive-brown mound of four lobes whose skin is a net of darker cells, with a wide crater on top: a thick pale olive segmented lip round a dark shaft, in a bowl whose ribbed inner wall glows green and rises to a hood at the back; bands of jagged overlapping dark teal and violet chitin plates with rust-orange edges run down the seams between the lobes and stand round the crater; round glowing green sacs, pale warty pods and small amber beads sit in the lobes; a segmented root ring with pale horn claws grips the ground; horn thorns stick out of the sides; green slime drips',
    paint_style='matte olive-brown skin with a net of darker brown cells and pits and lighter olive ridges between them; dark matte chitin plates in dark teal, violet and navy with rust-orange edges, scratches and pits; pale olive ribbed lip with dark grooves; pale horn claws and thorns with darker roots; pale warty pods with brown spots; wet glossy green slime; glowing green sacs; amber beads. Dark, saturated, strong contrast, dark outlines in the seams. Nothing metallic, nothing mechanical, nothing pale grey.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
