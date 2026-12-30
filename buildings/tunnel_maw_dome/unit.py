"""Tunnel Maw Dome (sylvan_swarm building, footprint 3 x 3 cells = 3 x 3 m, about 2.5 m tall): a tall twisted stump
that has burst out of the soil, an exit of the swarm's tunnels. Its top is a wide maw tilted toward the game camera:
a heavy knuckled lip set with horn fangs of many sizes round a real shaft whose ribbed wall is dark maroon at the
lip and glows amber deep down. Forked antler branches stand round the back and sides of the lip. Twisting buttress
ridges run down the trunk into a skirt of forking roots that fills the footprint. Dark iridescent chitin slabs lie
in a column on the left flank and as shells between the roots; glowing green sacs sit in clusters, an amber crack
runs down the front, shelf fungi and small mushrooms grow on the right, slime hangs from the lower lip.
Run: ../../kit/unit.sh buildings/tunnel_maw_dome stills clip=Idle clip=Construct

The game camera stands 60 degrees off +X toward -Y; the maw looks at it (FR). Angles below are relative to FR,
positive toward the right of the screen. The flanks differ: the side view is not mirrored and a 'left' view is
added. All random numbers come from one seeded generator.
Idle: the trunk breathes, the maw tightens and opens, the fangs flex, sacs pulse, branches sway. Construct: a squat
closed bud bursts out of the ground and grows into the stump, roots push out, shells slide out, the maw opens and
shows its fangs, branches, sacs, amber, fungi and slime come last."""
import sys, os, random, json
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

RNG = random.Random(20270207)
U = RNG.uniform
D = pi / 180
HALF = 1.5
FR = -60 * D        # the front: toward the game camera

# ------------------------------------------------------------------ colours and materials (from the artwork, darkened)
BARK = L(0.36, 0.23, 0.14); BARK_L = L(0.48, 0.34, 0.20); BARK_D = L(0.20, 0.12, 0.075); BARK_DD = L(0.09, 0.06, 0.04)
SOIL = L(0.15, 0.11, 0.065); MOSS = L(0.27, 0.36, 0.10); MOSS_D = L(0.15, 0.22, 0.07)
NAVY = L(0.08, 0.08, 0.13); VIOLET = L(0.17, 0.11, 0.20); TEALC = L(0.08, 0.18, 0.18); PGREEN = L(0.13, 0.20, 0.10)
EDGE = L(0.22, 0.17, 0.23); EDGE_L = L(0.33, 0.28, 0.34); PL_DD = L(0.05, 0.045, 0.06)
HORNC = L(0.52, 0.41, 0.27); HORN_L = L(0.70, 0.61, 0.43); HORN_D = L(0.27, 0.17, 0.10)
SLIME = L(0.40, 0.60, 0.10); SLIME_D = L(0.18, 0.32, 0.05)
SAC_D = L(0.05, 0.27, 0.05); SAC = L(0.26, 0.76, 0.13); SAC_L = L(0.70, 1.0, 0.45); SOCK = L(0.09, 0.11, 0.04)
AMB_D = L(0.45, 0.20, 0.04); AMB = L(0.85, 0.48, 0.08); AMB_L = L(0.98, 0.74, 0.28)
TH_LIP = L(0.22, 0.11, 0.08); TH_DK = L(0.13, 0.06, 0.05); TH_MID = L(0.50, 0.21, 0.05); TH_GLO = L(0.92, 0.50, 0.07); TH_HOT = L(1.0, 0.80, 0.30)
FUNG = L(0.50, 0.40, 0.27); FUNG_L = L(0.66, 0.57, 0.42); FUNG_D = L(0.26, 0.18, 0.11)
SHR = L(0.42, 0.62, 0.30); SHR_L = L(0.66, 0.85, 0.50); SHR_D = L(0.20, 0.30, 0.14)
WOOD, CHITIN, WET, SACM, THROAT, HORNM, AMBM = range(7)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),
    dict(name='Chitin', rough=0.8, coat=0.0),
    dict(name='Wet', rough=0.18, coat=1.0),
    dict(name='Sac', emit=0.3, rough=0.15, coat=1.0, paint=False),      # tones from vertex colours
    dict(name='Throat', emit=0.3, rough=0.75, coat=0.0, paint=False),
    dict(name='Horn', rough=0.6, coat=0.08),
    dict(name='Amber', emit=0.2, rough=0.2, coat=1.0, paint=False),
]

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)
def edge_r(th): return 1.0 / max(abs(cos(th)), abs(sin(th)))
def rel(deg): return FR + deg * D
def wrap(d): return (d + pi) % (2 * pi) - pi
PH = [U(0, 2 * pi) for _ in range(32)]
def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

# ------------------------------------------------------------------ the maw's frame
TILT = 25 * D
AX = Z * cos(TILT) + rad(FR) * sin(TILT)        # the shaft's axis, leaning toward the camera
E1 = rad(FR) * cos(TILT) - Z * sin(TILT)        # in the lip's plane, toward the front (and down)
E2 = tng(FR)                                    # toward the right of the screen
CC = V((0, 0, 1.85)) + rad(FR) * 0.12

def cpt(a, r, h, bend=0.0):
    """Point of the maw: angle a about its axis from the front, radius r, height h along the axis. bend lets the
    shaft curve back to the vertical as it goes down, so that it stays inside the trunk."""
    return CC + (E1 * cos(a) + E2 * sin(a)) * r + AX * h + rad(FR) * (0.26 * bend * h * h)

# the fangs: (angle about the maw in degrees, length, sideways sweep), irregular
TEETH = []
_a = U(2, 16)
while _a < 352:
    TEETH.append((_a, U(0.11, 0.23), U(-0.25, 0.25)))
    _a += U(19, 37)

def bump(a):
    """The lip's knuckles: 1 under a big fang, 0 between fangs."""
    return max(exp(-(wrap(a - ta * D) / 0.15) ** 2) * (0.45 + 2.4 * ln) for ta, ln, _ in TEETH)

def lh(a):
    return 0.035 + 0.035 * sin(3 * a + PH[5]) + 0.02 * sin(5 * a + PH[6]) + 0.06 * bump(a)

# ------------------------------------------------------------------ the trunk's shape
ZT = 1.15           # where the trunk passes into the head
RIDGES = []         # buttress ridges that run down into the main roots: (angle at the ground, weight, twist per metre, width)
_a = -4.0
while _a < 342:
    RIDGES.append((rel(_a), U(0.55, 1.0), U(0.35, 0.7) * (1 if U(0, 1) < 0.8 else -0.5), U(0.10, 0.16)))
    _a += U(23, 40)

def ridge(th, z):
    return max(w * exp(-(wrap(th - a - tw * z) / sg) ** 2) for a, w, tw, sg in RIDGES)

def base_r(z): return 0.98 - 0.20 * ss(0.0, 0.55, z) - 0.17 * ss(0.4, 1.1, z)
def amp(z): return 0.24 - 0.13 * ss(0.0, 1.0, z)

def R0(th):
    e = edge_r(th)
    return min(e * 1.46, e ** 0.75 * (1.17 + 0.2 * ridge(th, 0) + 0.04 * sin(5 * th + PH[0])))

def lower(th, z):
    rt = base_r(z) * (1 + 0.025 * sin(3 * th + 4 * z + PH[1]) + 0.02 * sin(7 * th - 5 * z + PH[2])) + amp(z) * ridge(th, z)
    rt0 = base_r(0) + amp(0) * ridge(th, 0)
    return P(rt + (R0(th) - rt0) * (1 - ss(0.0, 0.40, z)) ** 2, th, z)

HB = -0.40          # the head's lowest ring, along the maw's axis

def hr(a, u):
    """Outer radius of the head from its lowest ring (u = 0) to the lip's plane (u = 1)."""
    return ((0.61 + 0.11 * ss(0.0, 0.7, u) - 0.02 * ss(0.7, 1.0, u)) * (1 + 0.03 * sin(3 * a + PH[3]) + 0.02 * sin(7 * a + PH[4]))
            + 0.09 * ridge(a + FR, ZT + 0.2))

def _body(th, s):
    a = th - FR
    if s <= 0.6:
        return lower(th, s / 0.6 * ZT)
    if s >= 0.75:
        u = (s - 0.75) / 0.25
        return cpt(a, hr(a, u), HB * (1 - u))
    return lower(th, ZT).lerp(cpt(a, hr(a, 0), HB), (s - 0.6) / 0.15)

def surf(th, s, d=0.0):
    """(point d metres off the outer skin, outward normal, downhill direction) at angle th and height parameter s
    (0 at the ground, 0.6 where the trunk ends, 1 at the lip)."""
    s = min(max(s, 0.0), 0.99)
    p = _body(th, s)
    ds = (_body(th, min(s + 0.01, 1.0)) - _body(th, max(s - 0.01, 0.0))).normalized()
    dt = (_body(th + 0.01, s) - _body(th - 0.01, s)).normalized()
    n = dt.cross(ds).normalized()
    if n.dot(rad(th) + Z * 0.3) < 0:
        n = -n
    return p + n * d, n, -ds

def sz(z): return 0.6 * z / ZT          # height parameter of a height on the trunk

# ------------------------------------------------------------------ layout (all fixed by the seed)
# chitin slabs: group -> [(angle, s, half width, half length, turn)], from the top of a group down
BANDS = {
    'plcol': [(-70, 0.60, 0.20, 0.17, 0.10), (-75, 0.50, 0.23, 0.18, -0.12), (-71, 0.40, 0.25, 0.19, 0.08), (-77, 0.31, 0.22, 0.17, -0.06)],
    'plL': [(-55, 0.165, 0.27, 0.20, 0.10), (-62, 0.085, 0.31, 0.21, -0.10), (-44, 0.10, 0.20, 0.17, 0.30)],
    'plF': [(-24, 0.15, 0.24, 0.19, -0.10), (-27, 0.07, 0.28, 0.19, 0.12)],
    'plR': [(29, 0.20, 0.24, 0.18, 0.15), (43, 0.17, 0.22, 0.18, -0.20), (33, 0.10, 0.29, 0.20, 0.05), (49, 0.075, 0.22, 0.17, -0.10)],
    'plB1': [(118, 0.40, 0.21, 0.17, 0.10), (124, 0.30, 0.24, 0.18, -0.10), (119, 0.19, 0.27, 0.20, 0.06), (127, 0.09, 0.25, 0.18, -0.15)],
    'plB2': [(184, 0.20, 0.26, 0.19, -0.10), (176, 0.10, 0.30, 0.20, 0.12), (196, 0.09, 0.22, 0.17, -0.20)],
    'plB3': [(243, 0.33, 0.22, 0.17, 0.12), (250, 0.21, 0.26, 0.19, -0.08), (244, 0.10, 0.29, 0.20, 0.10)],
}
# glowing sacs: (bone, angle, s, radius)
SACS = [('sac0', -36, 0.50, 0.085), ('sac0', -30, 0.555, 0.055), ('sac0', -43, 0.565, 0.06), ('sac0', -27, 0.47, 0.035),
        ('sac1', 56, 0.50, 0.055), ('sac1', 60, 0.43, 0.065), ('sac1', 55, 0.36, 0.05), ('sac1', 62, 0.31, 0.035),
        ('sac2', -3, 0.055, 0.135), ('sac3', 10, 0.05, 0.065), ('sac3', -13, 0.035, 0.055), ('sac3', 4, 0.115, 0.045), ('sac3', -9, 0.12, 0.035),
        ('sac4', 82, 0.19, 0.13), ('sac5', 96, 0.34, 0.085), ('sac5', 73, 0.07, 0.07),
        ('sac6', 152, 0.24, 0.11), ('sac6', 160, 0.33, 0.06), ('sac6', 145, 0.34, 0.045),
        ('sac7', 215, 0.30, 0.10), ('sac7', 222, 0.20, 0.065), ('sac7', 208, 0.40, 0.05),
        ('sac8', 282, 0.42, 0.075), ('sac8', 276, 0.33, 0.05), ('sac8', 300, 0.07, 0.09)]
AMBER = [('amb1', -84, 0.11, 0.06), ('amb1', -90, 0.08, 0.04), ('amb2', 70, 0.15, 0.06), ('amb2', 16, 0.18, 0.04),
         ('amb3', 140, 0.12, 0.055), ('amb3', 205, 0.13, 0.05), ('amb3', 268, 0.14, 0.055)]
CRACK = [[(-3, 0.90, 0.020), (-7, 0.83, 0.032), (-12, 0.75, 0.030), (-19, 0.65, 0.045), (-25, 0.55, 0.062), (-28, 0.46, 0.050), (-25, 0.38, 0.030), (-30, 0.31, 0.012)],
         [(-19, 0.65, 0.030), (-11, 0.60, 0.034), (-7, 0.53, 0.022), (-8, 0.47, 0.010)]]     # the amber crack: (angle, s, half width)
SLIMES = [('slh', 9, 0.965, 0.20, 0.10), ('sl0', -22, 0.26, 0.17, 0.12), ('sl0', -12, 0.19, 0.10, 0.10), ('sl1', 22, 0.30, 0.12, 0.12), ('sl2', 170, 0.42, 0.13, 0.12), ('sl2', 255, 0.45, 0.12, 0.11)]
DRIPS = [('slh', 6, 0.99, 0.40), ('slh', -8, 0.99, 0.22), ('slh', 17, 0.99, 0.28), ('slh', 27, 0.99, 0.16), ('slh', -34, 0.99, 0.30),
         ('sl0', -20, 0.24, 0.17), ('sl0', -27, 0.25, 0.10), ('sl1', 24, 0.29, 0.14)]          # bone, angle, s, length
FUNGI = [(33, 0.40, 0.15), (40, 0.345, 0.12), (30, 0.30, 0.10), (150, 0.47, 0.12), (157, 0.41, 0.09)]   # angle, s, radius
SHROOMS = [(92, 1.22, 0.17, 0.060), (99, 1.30, 0.11, 0.045), (86, 1.33, 0.09, 0.038), (67, 1.36, 0.10, 0.04), (230, 1.3, 0.13, 0.05), (237, 1.22, 0.09, 0.04)]   # angle, radius from the axis, height, cap
BRANCH = [(78, 0.30, -1), (104, 0.44, 1), (136, 0.56, -1), (163, 0.36, 1), (199, 0.52, -1), (228, 0.38, 1), (256, 0.50, 1), (286, 0.30, -1)]   # angle about the maw, length, fork side

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('body', (0, 0, 0), (0, 0, 0.3), 'root')
bone('head', CC + AX * (HB - 0.1), CC + AX * (HB + 0.1), 'body')
for i, (ta, ln, sw) in enumerate(TEETH):
    bone('tooth%d' % i, cpt(ta * D, 0.62, 0.03), cpt(ta * D, 0.55, 0.10), 'head')
for i, (ba, ln, fs) in enumerate(BRANCH):
    bone('br%d' % i, cpt(ba * D, 0.60, -0.12), cpt(ba * D, 0.68, -0.02), 'head')
bone('slh', cpt(0.1, 0.62, -0.02), cpt(0.1, 0.70, -0.02), 'head')
for g, pl in BANDS.items():
    a_, s_ = pl[len(pl) // 2][0], pl[len(pl) // 2][1]
    bone(g, surf(rel(a_), s_, -0.30)[0], surf(rel(a_), s_, -0.15)[0], 'body')
def _surf_bones(items):
    seen = set()
    for it in items:
        if it[0] not in seen and it[0] not in BONES:
            seen.add(it[0])
            bone(it[0], surf(rel(it[1]), it[2], -0.16)[0], surf(rel(it[1]), it[2], -0.04)[0], 'body')
_surf_bones(SACS); _surf_bones(AMBER); _surf_bones(SLIMES)
bone('crack', surf(rel(-22), 0.55, -0.2)[0], surf(rel(-22), 0.55, -0.08)[0], 'body')
bone('fungi', surf(rel(35), 0.35, -0.2)[0], surf(rel(35), 0.35, -0.08)[0], 'body')
bone('fungi2', surf(rel(153), 0.44, -0.2)[0], surf(rel(153), 0.44, -0.08)[0], 'body')
bone('shroom', P(1.05, rel(90), 0.05), P(1.2, rel(90), 0.05), 'body')
bone('shroom2', P(1.05, rel(233), 0.05), P(1.2, rel(233), 0.05), 'body')
NROOT = len(RIDGES)
for i, (a, w, tw, sg) in enumerate(RIDGES):
    bone('rt%d' % i, P(0.55, a + tw * 0.3, 0.2), P(0.75, a + tw * 0.2, 0.15), 'body')
bone('rtx', (0, 0, 0.05), (0, 0, 0.2), 'body')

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
S_OUT = [0.0, 0.016, 0.04, 0.075, 0.12, 0.17, 0.23, 0.30, 0.38, 0.46, 0.54, 0.60, 0.65, 0.70, 0.75, 0.82, 0.90, 0.96, 1.0]
NSH = 13            # rings of the shaft

def build_trunk(b):
    """The stump as one skin: the soil skirt, the trunk with its twisting buttress ridges, the head, over the heavy
    knuckled lip and down the ribbed shaft to its glowing bottom."""
    n = 72
    def prof(a):
        o, l_, bp = hr(a, 1), lh(a), bump(a)
        out = [(o - 0.015, 0.05 + 0.6 * l_, 0), (0.625 + 0.02 * bp, 0.09 + l_, 0), (0.55 - 0.025 * bp, 0.06 + 0.8 * l_, 0), (0.50, -0.03, 0)]
        for j in range(NSH):
            t = j / (NSH - 1)
            r = (0.485 - 0.19 * t ** 1.2) * (1 + 0.035 * sin(3 * a + 1.7 * j + PH[7])) - (0.055 if j % 2 else 0.0)
            out.append((r, -(0.12 + 0.08 * j) + 0.025 * sin(2 * a + 1.3 * j + PH[8]), 1))
        return out
    NO = len(S_OUT)
    rows = [[_body(2 * pi * j / n, s) for j in range(n)] for s in S_OUT]
    cols = [prof(2 * pi * j / n - FR) for j in range(n)]
    for i in range(len(cols[0])):
        rows.append([cpt(2 * pi * j / n - FR, *cols[j][i]) for j in range(n)])
    m = len(rows)
    NT = NO + 3         # the first row of the throat

    def col(i, j, p):
        th = 2 * pi * j / n
        a = th - FR
        if i < NO:
            s = S_OUT[i]
            rg = ridge(th, min(p.z, ZT + 0.2))
            c = mix(BARK_D, mix(BARK, BARK_L, ss(0.3, 0.9, noise(th, p.z))), ss(0.08, 0.7, rg) * 0.85 + 0.15)
            c = mix(c, MOSS_D, 0.55 * ss(0.62, 0.9, noise(th * 1.7 + 2, p.z * 2)) * ss(0.7, 0.1, p.z))
            c = mix(c, BARK_L, 0.3 * ss(0.85, 1.0, s))
            return mix(mix(SOIL, MOSS_D, 0.3 * noise(th * 2, 0)), c, ss(0.0, 0.10, p.z))
        if i < NT:
            k = i - NO
            c = mix(BARK, BARK_L, (0.5, 0.9, 0.35)[k] * (0.5 + 0.5 * bump(a)))
            return mix(c, TH_LIP, 0.6) if k == 2 else c
        if i == NT:
            return TH_LIP
        t = (i - NT - 1) / (NSH - 1)
        c = mix(TH_LIP, TH_DK, ss(0.0, 0.3, t))
        c = mix(c, TH_MID, ss(0.22, 0.52, t))
        c = mix(c, TH_GLO, ss(0.55, 0.82, t))
        c = mix(c, TH_HOT, ss(0.8, 1.0, t))
        crest = (i - NT - 1) % 2 == 1                 # the ribs stand lighter, the folds between them darker
        return mix(c, mix(TH_DK, TH_MID, t), 0.0 if crest else 0.55)
    def bonef(i):
        if i < NO and S_OUT[i] <= 0.6:
            return 'body'
        if i < NO and S_OUT[i] < 0.75:
            f = (S_OUT[i] - 0.6) / 0.15
            return lambda t, co, f=f: [('body', 1 - f), ('head', f)]
        return 'head'
    vs, W, Hc = loop_skin(b, rows, bonef, col, lambda i: WOOD if i < NT else THROAT)
    bot = b.vert(cpt(0, 0, -(0.12 + 0.08 * NSH), 1), TH_HOT, 'head', 1.0)
    b.charts.append([0.6, 0.25, []])
    for j in range(n):
        uv = ((j / n * 0.6, 0.0), ((j + 1) / n * 0.6, 0.0), ((j + 0.5) / n * 0.6, 0.25))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], bot), uv, THROAT, uv)

def build_teeth(b):
    """Horn fangs of many sizes on the lip's knuckles, curving in over the shaft."""
    for i, (ta, ln, sw) in enumerate(TEETH):
        a = ta * D
        h0 = 0.05 + 0.8 * lh(a)
        r0 = 0.05 + 0.17 * ln
        pts = [cpt(a, 0.60, h0 - 0.04), cpt(a, 0.565, h0 + 0.40 * ln), cpt(a + sw * 0.5, 0.56 - 0.50 * ln, h0 + 0.72 * ln), cpt(a + sw, 0.56 - 1.0 * ln, h0 + 0.62 * ln)]
        b.tube(pts, [r0, r0 * 0.92, r0 * 0.58, 0.004], 'tooth%d' % i,
               lambda t, th, co: mix(HORN_D, mix(HORNC, HORN_L, ss(0.35, 1.0, t)), ss(0.0, 0.32, t)), n=7, k=8, capk=1.2, mat=HORNM)

def build_branches(b):
    """Forked antler branches round the back and sides of the lip: thick at the root, kinked, each with one or
    two side tines."""
    for i, (ba, ln, fs) in enumerate(BRANCH):
        a = ba * D
        name = 'br%d' % i
        radial, tg = E1 * cos(a) + E2 * sin(a), -E1 * sin(a) + E2 * cos(a)
        base = cpt(a, hr(a, 0.85) - 0.07, -0.12)
        d0 = (radial * 0.95 + AX * 0.35 + tg * U(-0.3, 0.3)).normalized()
        d1 = (radial * 0.35 + Z * 0.9 - tg * fs * U(0.1, 0.5)).normalized()
        r0 = 0.06 + 0.07 * ln
        ph = U(0, 6)
        col = lambda t, th, co, ph=ph: mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th + ph)), BARK_L, 0.6 * ss(0.5, 1.0, t))
        p1 = base + d0 * ln * 0.38
        p2 = p1 + (d0 + d1).normalized() * ln * 0.30 + tg * fs * ln * 0.10
        p3 = p2 + d1 * ln * 0.30 - tg * fs * ln * 0.05
        tip = p3 + (d1 + radial * 0.5).normalized() * ln * 0.22
        b.tube([base, p1, p2, p3, tip], [r0, r0 * 0.86, r0 * 0.66, r0 * 0.42, 0.006], name, col, n=6, k=10, capk=1.2)
        fd = (d0 * 0.8 + tg * fs * 0.7 + Z * 0.25).normalized()
        fl = ln * U(0.38, 0.55)
        b.tube([p1 - d0 * 0.03, p1 + fd * fl * 0.5 + Z * fl * 0.04, p1 + fd * fl + Z * fl * 0.35], [r0 * 0.62, r0 * 0.44, 0.005], name, col, n=5, k=6, capk=1.2)
        if ln > 0.4:
            fd = (d1 * 0.6 - tg * fs * 0.8 + radial * 0.2).normalized()
            fl = ln * U(0.25, 0.36)
            b.tube([p2 - d1 * 0.02, p2 + fd * fl * 0.55, p2 + fd * fl + Z * fl * 0.3], [r0 * 0.45, r0 * 0.32, 0.005], name, col, n=5, k=5, capk=1.2)

def root_tube(b, name, pts, r0, tone, n=8, k=13):
    """A tapering root that holds its thickness until late, lying on the ground."""
    m = len(pts)
    rr = [V((1.0, 0.85)) * r0 * (1 - 0.86 * (i / (m - 1)) ** 2.4) * (1 + 0.10 * sin(4.3 * i + tone * 20)) for i in range(m)]
    def col(t, th, co):
        lit = ss(-0.4, 0.9, sin(th)) * (0.6 + 0.4 * sin(19 * t + tone * 40))
        c = mix(BARK_D, mix(BARK, BARK_L, tone), lit)
        c = mix(c, MOSS_D, 0.5 * ss(0.5, 0.9, sin(th)) * ss(0.55, 0.9, sin(7 * t + tone * 30)))
        return mix(BARK_DD, c, ss(0.0, 0.05, co.z))
    b.tube(pts, rr, name, col, n=n, k=k, capk=1.0)

def ground_path(a0, r_from, r_to, drift, r0, steps=4):
    """Points of a root creeping over the ground from radius r_from to r_to, its tip curling aside."""
    pts = []
    for i in range(steps + 1):
        t = i / steps
        r = r_from + (r_to - r_from) * t
        a = a0 + drift * t + 0.06 * sin(3.1 * t + drift * 9) + drift * 1.6 * ss(0.7, 1.0, t)
        lim = edge_r(a) * 1.44
        pts.append(P(min(r, lim), a, r0 * (0.75 - 0.5 * t)))
    return pts

def build_roots(b):
    """The main roots continue the buttress ridges down over the skirt and out to the footprint's edge, most of them
    forking; thinner roots fill the gaps."""
    for i, (a, w, tw, sg) in enumerate(RIDGES):
        name = 'rt%d' % i
        r0 = 0.11 + 0.09 * w
        tone = U(0, 1)
        top = [lower(a + tw * z, z) + rad(a + tw * z) * (r0 * off) for z, off in ((0.62, -0.8), (0.38, -0.2), (0.17, 0.25))]
        rs = hypot(top[-1].x, top[-1].y)
        rend = edge_r(a) ** 0.9 * U(1.30, 1.47)
        drift = U(-0.16, 0.16)
        g = ground_path(a, rs + 0.12, rend, drift, r0)
        root_tube(b, name, top + g, r0, tone)
        for q in range(2 if w > 0.72 else 1):                                         # forks
            j = 1 + q
            sgn = (1 if drift < 0 else -1) * (1 if q == 0 else -1)
            p = g[j]
            pa, pr = atan2(p.y, p.x), hypot(p.x, p.y)
            fl = U(0.32, 0.55)
            fr0 = r0 * U(0.5, 0.68) * (1 - 0.3 * q)
            turn = sgn * U(0.5, 0.9)
            out = (rad(pa) * cos(turn) + tng(pa) * sin(turn))
            f = [p - out * 0.03, p + out * fl * 0.45 + tng(pa) * sgn * 0.03, p + out * fl * 0.8 + tng(pa) * sgn * 0.10, p + out * fl + tng(pa) * sgn * 0.22]
            for x, v in enumerate(f):
                v.z = fr0 * (0.8 - 0.15 * x)
            root_tube(b, name, f, fr0, U(0, 1), n=6, k=8)
    for q in range(9):                                                               # thin roots in the gaps
        a = rel(q * 40 + U(-14, 14) + 20)
        if ridge(a, 0) > 0.55:
            a += 0.22
        r0 = U(0.045, 0.065)
        p0 = lower(a, 0.16) - rad(a) * 0.03
        rs = hypot(p0.x, p0.y)
        root_tube(b, 'rtx', [p0] + ground_path(a, rs + 0.08, edge_r(a) ** 0.9 * U(1.15, 1.42), U(-0.25, 0.25), r0, 3), r0, U(0, 1), n=6, k=9)

def plate(b, bone_, at, Wm, Hm, tone, thick, lift0, rise=0.0):
    """A thin, nearly flat chitin slab: a broad upper edge, a jagged pointed lower one, a low ridge running to the
    point, a slightly lighter mauve edge round dark navy, violet and teal. at(u, v, lift) places it; v = 1 is its
    point, which stands off what lies below it while the upper edge tucks in."""
    K = 14
    edge = lambda v: lift0 + (0.012 + 0.05 * ss(-0.9, 0.9, v)) * thick + rise * ss(0.4, -1.0, v)
    b.charts.append([2.8 * Wm, 2.9 * Hm + 0.1, []])
    uvt = lambda u, v: ((u + 1.4) * Wm, (v + 1.3) * Hm)
    O, I, S, uo, ui = [], [], [], [], []
    hue = U(0, 6)
    for k in range(K):
        a = 2 * pi * (k + 0.5) / K + U(-0.09, 0.09)
        c, s_ = cos(a), sin(a)
        rho = U(0.88, 1.0) / max(abs(c), abs(s_)) ** 0.45 * (1 + 0.34 * max(0.0, s_) ** 5)
        if s_ > 0.1 and k % 2:
            rho *= U(0.72, 0.84)                                                     # the jags of the lower edge
        u, v = rho * c * (1 - 0.22 * ss(0.2, 1.0, s_)), rho * s_
        lit = ss(0.3, -0.9, v) * 0.6 + 0.4 * ss(-0.2, 0.8, sin(a + hue))
        O.append(b.vert(at(u, v, edge(v)), mix(EDGE, EDGE_L, lit * U(0.4, 1.0)), bone_, 0.0)); uo.append(uvt(u, v))
        u2, v2 = u * 0.78, v * 0.78 + 0.03
        inc = mix(TEALC, VIOLET, ss(-0.5, 0.6, sin(a + hue + 2 * tone)))
        inc = mix(inc, NAVY, 0.6 * ss(0.0, 0.8, v2))
        inc = mix(inc, PGREEN, 0.4 * ss(0.6, 1.0, sin(2 * a + hue)))
        rdg = 0.03 * ss(0.75, 1.0, s_)
        I.append(b.vert(at(u2, v2, edge(v2) + (0.024 + 0.016 * (1 - min(1.0, abs(u2))) ** 2 + rdg) * thick), inc, bone_, 0.0)); ui.append(uvt(u2, v2))
        S.append(b.vert(at(u * 0.95, v * 0.95, edge(v) - 0.04), PL_DD, bone_, 0.0))
    C = b.vert(at(0, 0.08, edge(0.08) + 0.058 * thick), mix(mix(TEALC, NAVY, 0.5 * tone), VIOLET, 0.6 * ss(0.5, 1.0, sin(hue))), bone_, 0.0)
    y0 = 2.9 * Hm + 0.01
    for k in range(K):
        k1 = (k + 1) % K
        flat(b, (O[k], O[k1], I[k1], I[k]), (uo[k], uo[k1], ui[k1], ui[k]), CHITIN)
        flat(b, (I[k], I[k1], C), (ui[k], ui[k1], uvt(0, 0.08)), CHITIN)
        x0, x1 = k / K * 2.8 * Wm, (k + 1) / K * 2.8 * Wm
        flat(b, (O[k1], O[k], S[k], S[k1]), ((x1, y0), (x0, y0), (x0, y0 + 0.08), (x1, y0 + 0.08)), CHITIN)

def build_plates(b):
    """Each slab lies in the tangent plane of the skin under its middle, bent only a little, so that it stays a
    slab over the ridges and roots."""
    for g, pl in BANDS.items():
        for i, (a_, sm, W, Hl, turn) in enumerate(pl):
            c, nr, dn = surf(rel(a_), sm)
            t_ = dn.cross(nr).normalized()
            low = sm < 0.25                                                          # shells between the roots stand prouder
            def at(u, v, lift, c=c, nr=nr, dn=dn, t_=t_, W=W, Hl=Hl, turn=turn):
                u, v = u * cos(turn) - v * sin(turn), u * sin(turn) + v * cos(turn)
                return c + t_ * u * W * 0.85 + dn * v * Hl * 1.0 + nr * (lift - 0.05 * u * u - 0.025 * v * v)
            plate(b, g, at, W, Hl, U(0, 1), U(0.9, 1.25), (0.15 if low else 0.075) + 0.015 * (i % 2) + U(0, 0.01), rise=0.05)

def sac(b, name, c, nr, R):
    """A glowing green sac, flattened and half sunk: dark at the rim, bright in the middle, a pale highlight, a
    dark shape floating inside."""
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
    big = R > 0.09
    b.blob(c, up * R, R * U(0.92, 1.08), R * 0.66, name, col, up=nr, n=12 if big else 8, k=9 if big else 6, mat=SACM)

def build_sacs(b):
    for name, a_, s, R in SACS:
        c, nr, dn = surf(rel(a_), s)
        t_ = nr.cross(dn).normalized()
        b.blob(c + nr * 0.012, t_ * R * 1.22, R * 1.2, 0.035 + R * 0.25, name,                  # the dark socket it sits in
               lambda t, a, co: mix(SOCK, BARK_D, ss(0.3, 1.0, sin(pi * t)) * 0.5), up=nr, n=8, k=5)
        sac(b, name, c + nr * (0.02 + R * 0.25), nr, R)

def amber_cap(b, name, c, nr, t_, r, tone):
    def col(t, a, co):
        top = sin(pi * t) * max(0.0, sin(a))
        return mix(mix(AMB_D, AMB, 0.3 + 0.7 * tone), AMB_L, ss(0.80, 1.0, top) * 0.8) if top > 0.3 else mix(AMB_D, AMB, tone * ss(0.0, 0.3, top))
    b.blob(c, t_ * r * U(1.0, 1.4), r, r * 0.42, name, col, up=nr, n=8, k=6, mat=AMBM)

def build_amber(b):
    """Amber: flat overlapping caps in several honey tones on the roots, and the glowing crack down the front."""
    for name, a_, s, R in AMBER:
        for k in range(3):
            c, nr, dn = surf(rel(a_) + (U(-0.9, 0.9) * R * k) / 1.0, s + U(-0.3, 0.3) * R * k)
            amber_cap(b, name, c + nr * (0.05 + 0.008 * k), nr, nr.cross(dn).normalized(), R * (1.0 if k == 0 else U(0.5, 0.75)), U(0, 1))
    for path in CRACK:
        pts, nrm, rr = [], [], []
        for a_, s, w in path:
            p, n_, _ = surf(rel(a_), s, 0.0)
            pts.append(p); nrm.append(n_); rr.append(V((w, 0.012)))
        ptube(b, pts, nrm, rr, 'crack', lambda t, a, co: mix(AMB_D, mix(AMB, AMB_L, 0.5 * ss(0.85, 1.0, sin(a))), ss(-0.2, 0.9, sin(a))),
              n=6, mat=AMBM, k=2 * len(path) + 1, capk=0.8)

def build_slime(b):
    """Slime: irregular wet patches under what they drip from, and tapered drips, the longest from the lower lip."""
    for name, a_, s, Wm, Hm in SLIMES:
        K = 11
        th0 = rel(a_)
        c0 = surf(th0, s)[0]
        rx = max(0.3, hypot(c0.x, c0.y))
        b.charts.append([2.4 * Wm, 2.4 * Hm, []])
        ring, uvs = [], []
        for k in range(K):
            a = 2 * pi * k / K
            rho = U(0.55, 1.0) * (1.25 if sin(a) > 0.5 else 1.0)                    # runs downhill
            u, v = rho * cos(a), rho * sin(a)
            ring.append(b.vert(surf(th0 + u * Wm / rx, s - v * Hm / 2.4, 0.012)[0], mix(SLIME_D, BARK_D, 0.5), name, 0.0))
            uvs.append(((u + 1.2) * Wm, (v + 1.2) * Hm))
        cv = b.vert(surf(th0, s, 0.035)[0], mix(SLIME_D, SLIME, 0.45), name, 0.0)
        for k in range(K):
            k1 = (k + 1) % K
            b.face((ring[k1], ring[k], cv), (uvs[k1], uvs[k], (1.2 * Wm, 1.2 * Hm)), WET, (uvs[k1], uvs[k], (1.2 * Wm, 1.2 * Hm)))
    for name, a_, s0, ln in DRIPS:
        th0, wob = rel(a_), U(-0.05, 0.05)
        pts, nrm, rr = [], [], []
        for i in range(5):
            t = i / 4
            p, n_, _ = surf(th0 + wob * sin(pi * t), s0 - t * ln / 2.4, 0.02)
            pts.append(p); nrm.append(n_)
            rr.append(V(((0.036, 0.024, 0.015, 0.019, 0.026)[i], (0.022, 0.016, 0.012, 0.015, 0.020)[i])))
        ptube(b, pts, nrm, rr, name, lambda t, a, co: mix(SLIME_D, SLIME, ss(-0.3, 0.9, sin(a))), n=6, mat=WET, k=8, capk=0.9)

def build_fungi(b):
    """Shelf fungi on the trunk and a few small pale green mushrooms on the ground."""
    for i, (a_, s, R) in enumerate(FUNGI):
        name = 'fungi' if a_ < 90 else 'fungi2'
        th = rel(a_)
        c, nr, dn = surf(th, s)
        out = rad(th)
        b.blob(c + out * R * 0.35, tng(th) * R, R * 0.72, R * 0.17, name,
               lambda t, a, co, c=c: mix(FUNG_D, mix(FUNG, FUNG_L, ss(0.3, 1.0, sin(pi * t))), ss(-0.5, 0.5, sin(a))), up=Z + out * 0.15, n=8, k=7)
    for a_, r, h, cap in SHROOMS:
        name = 'shroom' if a_ < 180 else 'shroom2'
        th = rel(a_)
        p = P(min(r, edge_r(th) * 1.38), th, 0.0)
        lean = rad(th) * U(-0.02, 0.03) + tng(th) * U(-0.03, 0.03)
        b.tube([p, p + Z * h * 0.5 + lean * 0.4, p + Z * h + lean], [cap * 0.32, cap * 0.24, cap * 0.22], name, lambda t, a, co: mix(SHR_D, SHR, t), n=5, capk=0.3)
        b.blob(p + Z * (h + cap * 0.2) + lean, V((cap, 0, 0)), cap * 0.6, cap, name,
               lambda t, a, co: mix(SHR_D, mix(SHR, SHR_L, ss(0.5, 1.0, sin(pi * t) * max(0.0, sin(a)))), ss(-0.3, 0.4, sin(a))), up=tng(0) * 0 + V((0, 1, 0)), n=8, k=6)

def build(b):
    vert = b.vert
    def inside(co, color, bone_, t):   # nothing below the ground or outside the footprint
        co = V(co)
        co.x, co.y, co.z = max(-HALF, min(HALF, co.x)), max(-HALF, min(HALF, co.y)), max(0.004, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_trunk(b)
    build_teeth(b)
    build_branches(b)
    build_roots(b)
    build_plates(b)
    build_sacs(b)
    build_amber(b)
    build_fungi(b)
    build_slime(b)

# ------------------------------------------------------------------ clips
def _names(items):
    out = []
    for it in items:
        if it[0] not in out:
            out.append(it[0])
    return out
PLN = list(BANDS)
SACN, AMBN, SLN = _names(SACS), _names(AMBER) + ['crack'], [n for n in _names(SLIMES) if n != 'slh'] + ['slh']
TOOTHN = ['tooth%d' % i for i in range(len(TEETH))]
BRN = ['br%d' % i for i in range(len(BRANCH))]
ROOTN = ['rt%d' % i for i in range(NROOT)] + ['rtx']
MISC = ['fungi', 'fungi2', 'shroom', 'shroom2']
SCALED = ['body', 'head'] + PLN + SACN + AMBN + SLN + TOOTHN + BRN + ROOTN + MISC
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in TOOTHN + BRN + ROOTN}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def tooth_axis(i):
    a = TEETH[i][0] * D
    return (-E1 * sin(a) + E2 * cos(a)).normalized()

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.006 * br, 1 + 0.012 * br, 1 + 0.006 * br)                 # the trunk breathes
    lp = sin(w - 1.1)
    sc['head'] = (1 + 0.035 * lp, 1 - 0.02 * lp, 1 + 0.035 * lp)                  # the maw opens and tightens
    for i, n in enumerate(TOOTHN):
        fk[n] = (Matrix.Rotation(0.10 * sin(w - 1.1 + 0.45 * sin(2.3 * i)), 4, tooth_axis(i)), (0, 0, 0))   # the fangs flex
    for i, n in enumerate(BRN):
        fk[n] = (Rz(0.025 * sin(w + 1.3 * i)), (0, 0, 0))
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin((2 if k % 3 == 0 else 1) * w + 2.1 * k))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.007 * sin(w - 0.5 - 0.8 * k))
    for k, n in enumerate(ROOTN):
        fk[n] = (Rz(0.008 * sin(w + 1.6 * k)), (0, 0, 0))                         # the roots knead the ground
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.06):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd = curve([(0, 0.30, 's'), (26, 1.03, 'o'), (34, 1.0, 's')], f)
    sc['body'] = (wd, curve([(0, 0.16, 's'), (10, 0.45, 'o'), (36, 1.05, 'o'), (44, 1.0, 's')], f), wd)   # a squat bud bursts out and grows tall
    hw = curve([(0, 0.52, 's'), (30, 0.58, 's'), (52, 1.06, 'o'), (58, 1.0, 's')], f)
    sc['head'] = (hw, curve([(0, 0.6, 's'), (30, 0.72, 's'), (50, 1.0, 's')], f), hw)                   # the closed maw opens
    for k, n in enumerate(ROOTN):                                                 # the roots push out
        t0 = 8 + 1.6 * ((k * 5) % len(ROOTN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 16, 0.12, 1.05))
    for k, n in enumerate(PLN):                                                   # the shells slide out
        t0 = 26 + 2.4 * ((k * 3) % len(PLN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 14, 0.3, 1.04))
    for k, n in enumerate(TOOTHN):                                                # the fangs come out as the maw opens
        t0 = 42 + 1.1 * ((k * 5) % len(TOOTHN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.1, 1.12))
    for k, n in enumerate(BRN):
        t0 = 48 + 1.6 * ((k * 3) % len(BRN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 11, 0.05, 1.08))
    for k, n in enumerate(SACN):                                                  # the sacs swell and light up
        t0 = 46 + 1.7 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.05, 1.15))
    for k, n in enumerate(MISC + AMBN + SLN):
        t0 = 52 + 1.0 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8, 0.05, 1.1))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The jagged chitin slabs are dark: dark navy, dark violet and dark teal with thin mauve edges, as dark as the shells of the reference artwork; '
        'they must stay dark and matte, never pale, never grey, never brown. '
        'The inside of the maw glows amber deep down and is dark maroon near the lip, exactly as rendered; the round green sacs and the amber crack and beads glow exactly as rendered: '
        'keep their shapes and positions and paint nothing over them, and put nothing across the opening of the maw. '
        'Keep every fang, branch, root, slab, sac and fungus exactly where the render shows it and add no parts: no extra branches, no leaves sticking out, no extra roots, no extra sacs, no extra fangs.')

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

# The projected paint can leave the chitin paler than the artwork's shells: darken the chitin's texels after the bake.
_bake = buildingkit.unitkit.bake_atlas
CHITIN_DARKEN = 0.55

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    if CHITIN_DARKEN >= 1.0:
        return
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    Image.composite(im.point(lambda v: int(v * CHITIN_DARKEN)), im, mask).save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

UNIT = dict(
    slug='tunnel_maw_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/tunnel_maw_dome_idle.png',
    describe='an organic tunnel exit of an insect-and-forest swarm: a tall twisted brown tree stump that has burst out of the soil, its top a wide round maw with a heavy knuckled bark lip set with pale curved horn fangs round a deep ribbed shaft that is dark maroon near the lip and glows amber deep down; forked bare antler branches stand round the back of the lip; twisting bark ridges run down the trunk into a skirt of thick forking roots; dark iridescent chitin shells lie between the roots and in a column on one flank; clusters of round glowing green sacs; a glowing amber crack down the front; shelf fungi, small pale green mushrooms, moss and dripping green slime',
    paint_style='matte brown bark with deep dark furrows along the twisting ridges and lighter worn ridge tops, patches of green moss, thin green vines; dark matte chitin shells in navy, violet and dark teal with a faint green sheen and thin mauve edges; pale horn fangs with dark roots; tan shelf fungi; wet glossy green slime; glowing green sacs; glowing amber. Dark, saturated, strong contrast, dark outlines in the furrows. Nothing metallic, nothing mechanical, nothing pale grey.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
