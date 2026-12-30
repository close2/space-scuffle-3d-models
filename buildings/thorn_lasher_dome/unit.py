"""Thorn Lasher Dome (sylvan_swarm ground defence, footprint 2 x 2 cells = 2 x 2 m, about 1.8 m tall): a lumpy mound
of dark chitin shield scales wrapped in thick mossy roots that sprawl to the edge of the footprint, with glowing
green sacs in woody sockets, a root face with two amber eyes and horn fangs at the front, egg clusters and slime.
Out of its top grows the weapon: a thick mossy tentacle that coils once on the mound, rises, and arches over the
front, armoured with overlapping chitin plates on its upper half, studded with horn thorns and ending in a long
curved bone spine. The marker bone `fx_muzzle` sits at the spine's tip (rest pose) and points along it.
Run: ../../kit/unit.sh buildings/thorn_lasher_dome stills clip=Idle clip=Construct

The layout is set in the game camera's frame (camera 60 degrees off +X toward -Y): RV is the screen's right, FV points
at the camera; the face looks toward +X / the camera, the spine hangs over the right front as in the artwork.
Everything is irregular on purpose; the random numbers come from one seeded generator, so the build is repeatable.
The two flanks differ, so the side paint view is not mirrored and a 'left' view is added.
Idle: the tentacle sways slowly (a wave running up its bone chain), the mound breathes, sacs, eyes and eggs pulse.
Construct: a flat bud swells into the mound, the roots creep out, the scales push through, the tentacle grows out
of the top and uncoils, the face, eggs and sacs swell and the eyes light last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import exp

RNG = random.Random(20261231)
U = RNG.uniform
D = pi / 180
HALF = 1.0

# ------------------------------------------------------------------ colours and materials
BARK = L(0.33, 0.21, 0.12); BARK_L = L(0.47, 0.32, 0.18); BARK_D = L(0.19, 0.12, 0.07); BARK_DD = L(0.09, 0.06, 0.04)
MOSS = L(0.27, 0.34, 0.10); MOSS_L = L(0.44, 0.52, 0.16); MOSS_D = L(0.14, 0.19, 0.06)
BELLY_C = L(0.40, 0.33, 0.15)
CH_G = L(0.11, 0.25, 0.18); CH_T = L(0.09, 0.22, 0.23); CH_V = L(0.22, 0.15, 0.28); CH_L = L(0.30, 0.44, 0.36); CH_DD = L(0.05, 0.05, 0.07)
CH_E = L(0.50, 0.30, 0.14)
HORN = L(0.80, 0.72, 0.50); HORN_L = L(0.92, 0.87, 0.68); HORN_D = L(0.36, 0.26, 0.15)
SLIME = L(0.42, 0.68, 0.13); SLIME_D = L(0.22, 0.40, 0.07)
SAC_D = L(0.04, 0.26, 0.06); SAC = L(0.16, 0.66, 0.12); SAC_L = L(0.72, 1.0, 0.45)
AMB_D = L(0.55, 0.16, 0.02); AMB = L(1.0, 0.50, 0.06); AMB_L = L(1.0, 0.88, 0.40)
EGG = L(0.42, 0.46, 0.20); EGG_L = L(0.62, 0.64, 0.33); EGG_D = L(0.18, 0.22, 0.09)
WOOD, CHITIN, WET, SACM, EYEM, HORNM = range(6)
MATS = [
    dict(name='Wood', rough=0.88, coat=0.0),
    dict(name='Chitin', rough=0.74, coat=0.04),
    dict(name='Wet', rough=0.18, coat=1.0),
    dict(name='Sac', emit=0.35, rough=0.15, coat=1.0, paint=False),     # tones from vertex colours
    dict(name='Eye', emit=0.7, rough=0.3, paint=False),
    dict(name='Horn', rough=0.55, coat=0.12),
]

RV = V((cos(30 * D), sin(30 * D), 0))     # the game screen's right
FV = V((cos(-60 * D), sin(-60 * D), 0))   # toward the game camera

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)
def edge_r(th): return HALF / max(abs(cos(th)), abs(sin(th)))

def lin(keys, x):
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * max(0.0, x - x0) / (x1 - x0)
    return keys[-1][1]

PH = [U(0, 2 * pi) for _ in range(20)]
def noise(th, z): return 0.5 + 0.25 * sin(3 * th + 5 * z + PH[10]) + 0.25 * sin(5 * th - 7 * z + PH[11])

# ------------------------------------------------------------------ the mound's shape
DOME_H = 0.82

def RB(th):
    """Radius of the mound's rim: pulled toward the footprint's corners, and wavy."""
    return 0.84 * edge_r(th) ** 0.40 * (1 + 0.035 * sin(3 * th + PH[0]) + 0.025 * sin(5 * th + PH[1]))

def _dome(th, s):
    phi = s * pi / 2
    lump = 1 + 0.055 * sin(3 * th + 4 * s + PH[2]) * sin(pi * min(1.0, s * 1.3) * 0.9 + 0.3) + 0.04 * sin(5 * th - 6 * s + PH[3]) * s * (1 - s) * 4
    r = RB(th) * cos(phi) ** 0.75 * lump
    z = DOME_H * sin(phi) ** 0.85 * (1 + 0.07 * sin(2 * th + PH[4]) + 0.04 * sin(4 * th + 3 * s + PH[5]))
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

# ------------------------------------------------------------------ the tentacle's path
def gp(r, f, z): return RV * r + FV * f + Z * (0.35 + (z - 0.35) * 0.82)

CTRL = [gp(-0.05, 0.20, 0.35), gp(0.20, 0.38, 0.68), gp(0.48, 0.10, 0.84), gp(0.36, -0.34, 0.92), gp(-0.10, -0.50, 0.98),
        gp(-0.50, -0.28, 1.10), gp(-0.64, 0.02, 1.48), gp(-0.44, 0.12, 1.80), gp(-0.05, 0.12, 1.93), gp(0.32, 0.12, 1.84),
        gp(0.62, 0.13, 1.56), gp(0.78, 0.15, 1.12)]
NS = 240
def _resample(pts, m):
    dense = cr(pts, 600)
    arc = [0.0]
    for p0, p1 in zip(dense, dense[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    out, j = [], 0
    for i in range(m):
        a = arc[-1] * i / (m - 1)
        while j < len(arc) - 2 and arc[j + 1] < a:
            j += 1
        out.append(dense[j].lerp(dense[j + 1], (a - arc[j]) / max(arc[j + 1] - arc[j], 1e-9)))
    return out, arc[-1]
TP, TLEN = _resample(CTRL, NS)
COIL_C = V((0, 0, 0.9))
TS = 0.765          # where the bone spine begins (fraction of the path)
NB = 7              # bones along the tentacle

def tent(t):
    """Frame of the tentacle at path fraction t: (point, tangent, outward normal, binormal)."""
    u = min(max(t, 0.0), 1.0) * (NS - 1)
    i = min(int(u), NS - 2)
    p = TP[i].lerp(TP[i + 1], u - i)
    tg = (TP[min(i + 2, NS - 1)] - TP[max(i - 1, 0)]).normalized()
    ref = p - COIL_C
    n = (ref - tg * ref.dot(tg)).normalized()
    return p, tg, n, tg.cross(n)

def tent_r(t):
    return lin([(0.0, 0.25), (0.12, 0.215), (0.40, 0.175), (0.62, 0.14), (TS, 0.118), (1.0, 0.1)], t)

def tent_at(t, ang, d=0.0):
    """A point d metres off the tentacle's skin at path fraction t and angle ang about it (0 = outward)."""
    p, tg, n, bn = tent(t)
    return p + (n * cos(ang) + bn * sin(ang)) * (tent_r(t) + d)

def tw(t):
    """Bone weights of the tentacle at path fraction t: blended across the joints."""
    u = min(max(t, 0.0), 0.9999) * NB
    i = int(u)
    fr = u - i
    if fr < 0.3 and i > 0:
        k = 0.5 + fr / 0.6
        return [('tent%d' % i, k), ('tent%d' % (i - 1), 1 - k)]
    if fr > 0.7 and i < NB - 1:
        k = 0.5 + (1 - fr) / 0.6
        return [('tent%d' % i, k), ('tent%d' % (i + 1), 1 - k)]
    return [('tent%d' % i, 1.0)]

def twf(t):
    w = tw(t)
    return lambda t_, co: w

# ------------------------------------------------------------------ layout (all fixed by the seed)
def root_ctrl(th0, q0, twist, r1, thick, wob, curl, m=12, taper=0.7):
    """Centre line, surface normals and radii of a root that starts on the mound at meridian position q0 (0 = top,
    1 = rim), winds round it by `twist` and runs out over the ground to radius r1."""
    ph, fq = U(0, 2 * pi), U(1.2, 2.2)
    th1 = th0 + twist + curl
    qe = 1 + max(0.06, r1 - RB(th1))
    pts, nrm, rr = [], [], []
    for i in range(m):
        t = i / (m - 1)
        q = q0 + (qe - q0) * t ** 0.9
        th = th0 + twist * ss(0, 0.85, t) + wob * sin(fq * pi * t + ph) * t + curl * ss(0.7, 1.0, t)
        a = thick * (0.6 + 0.4 * ss(0, 0.15, t)) * (1 - t ** 1.8) ** taper * (1 + 0.12 * sin(7 * t + ph)) + 0.012
        if q < 1:
            p, n, _ = dome(th, 1 - q)
        else:
            p, n = P(RB(th) + (q - 1), th, 0.0), Z
            _, n0, _ = dome(th, 0.0)
        w = ss(0.72, 1.06, q)
        n = ((dome(th, max(0.0, 1 - q))[1]) * (1 - w) + Z * w).normalized()
        c = p + n * a * 0.6
        c.z = max(c.z, a * 0.8 + 0.004)
        lim = HALF - a * 1.05
        c.x, c.y = max(-lim, min(lim, c.x)), max(-lim, min(lim, c.y))
        pts.append(c); nrm.append(n); rr.append(V((a * 1.08, a * 0.92)))
    return pts, nrm, rr

ROOTS = []     # (bone, points, normals, radii, tone phase, thorn count, drip count)
NR = 0
def add_root(th0, q0, twist, thick, wob, curl, thorns, drips, fork=False):
    global NR
    th1 = th0 + twist + curl
    r1 = min(edge_r(th1), 1.3) * U(0.9, 1.0)
    name = 'root%d' % NR
    NR += 1
    pts, nrm, rr = root_ctrl(th0, q0, twist, r1, thick, wob, curl)
    ROOTS.append((name, pts, nrm, rr, U(0, 6), thorns, drips))
    if fork:
        k = RNG.randint(5, 7)
        t = k / 11
        q = q0 + (1.0 - q0) * t
        tw_ = RNG.choice((-1, 1)) * U(0.3, 0.6)
        tha = atan2(pts[k].y, pts[k].x)
        p2, n2, r2 = root_ctrl(tha, max(q, 0.55), tw_, min(edge_r(tha + tw_), 1.3) * U(0.85, 0.98), rr[k].x * 0.8, U(0.03, 0.1), U(-0.4, 0.4), m=9, taper=0.9)
        ROOTS.append((name, p2, n2, r2, U(0, 6), 0, 0))

for i, (a0, tw_) in enumerate(((-150, 1.9), (-20, -2.0), (60, 1.7), (165, -1.8))):     # the thick bands that wrap the mound
    add_root(a0 * D + U(-0.1, 0.1), U(0.30, 0.40), tw_ * U(0.9, 1.1), U(0.115, 0.14), U(0.05, 0.1), U(-0.3, 0.3), 4, 2, fork=True)
for i in range(10):                                                                   # thinner roots running down it
    add_root(i * 2 * pi / 10 + U(-0.2, 0.2), U(0.38, 0.62), U(-0.7, 0.7), U(0.07, 0.10), U(0.05, 0.14), U(-0.5, 0.5), RNG.randint(1, 2), i % 3 == 0, fork=i % 2 == 0)
ROOTLETS = []
for i in range(14):
    th0 = i * 2 * pi / 14 + U(-0.15, 0.15)
    tw_ = U(-0.4, 0.4)
    pts, nrm, rr = root_ctrl(th0, U(0.86, 0.96), tw_, min(edge_r(th0 + tw_), 1.3) * U(0.85, 0.99), U(0.045, 0.065), U(0.05, 0.15), U(-0.6, 0.6), m=8, taper=0.9)
    ROOTLETS.append(('lets%d' % (i % 4), pts, nrm, rr, U(0, 6), 0, 0))

NSEC = 6
SCALES = []    # (bone, angle, s, half width, half length, turn, tone)
for row, (s, cnt) in enumerate(((0.07, 21), (0.20, 18), (0.33, 15), (0.47, 12), (0.61, 8))):
    for j in range(cnt):
        th = (j + 0.5 * (row % 2)) * 2 * pi / cnt + U(-0.07, 0.07)
        p = _dome(th, s)
        w = pi * hypot(p.x, p.y) / cnt * U(1.05, 1.25)
        SCALES.append(('sc%d' % (int((th % (2 * pi)) / (2 * pi) * NSEC) % NSEC), th, s + U(-0.02, 0.02), w, w * U(1.15, 1.4), U(-0.2, 0.2), U(0, 1)))

FACE_A = -18 * D
SACS = [('sac0', -103 * D, 0.36, 0.13), ('sac1', 24 * D, 0.52, 0.11), ('sac2', 118 * D, 0.38, 0.12), ('sac3', 204 * D, 0.42, 0.11)]
MINIS = [('sac0', -84 * D, 0.50, 0.036), ('sac0', -76 * D, 0.44, 0.028), ('sac2', 138 * D, 0.50, 0.034), ('sac1', 40 * D, 0.40, 0.03)]
EGGS = []      # (bone, centre, [(point, radius), ...])
for i, a in enumerate((-68, 12, 96, 178, -128)):
    a = a * D + U(-0.06, 0.06)
    R = U(0.075, 0.095)
    c = P(RB(a) + U(0.0, 0.05), a, 0.0)
    balls = [(c + Z * R * 0.8, R)]
    for j in range(RNG.randint(3, 4)):
        r = R * U(0.5, 0.8)
        b_ = RNG.uniform(0, 2 * pi)
        balls.append((c + rad(b_) * (R * 0.85 + r * 0.3) + Z * r * U(0.8, 1.7), r))
    EGGS.append(('eggs%d' % i, c, balls))

PLATE_T = [0.445 + 0.0335 * i for i in range(10)]     # armour plates along the tentacle's upper half

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('dome', (0, 0, 0), (0, 0, 0.3), 'root')
for i in range(NSEC):
    bone('sc%d' % i, (0, 0, 0.22), V((0, 0, 0.22)) + rad((i + 0.5) * 2 * pi / NSEC) * 0.15, 'dome')
for i in range(NB):
    h = tent(i / NB + (0.02 if i == 0 else 0.0))[0]
    bone('tent%d' % i, h, h + tent(i / NB + 0.02)[1] * 0.14, 'tent%d' % (i - 1) if i else 'root')
TIP, TIP_D = tent(1.0)[0], tent(1.0)[1]
bone('fx_muzzle', TIP, TIP + TIP_D * 0.1, 'tent%d' % (NB - 1))
for n, pts, nrm, rr, ph, th_, dr in ROOTS:
    if n not in BONES:
        bone(n, pts[0] - nrm[0] * 0.1, pts[0] - nrm[0] * 0.1 + (pts[1] - pts[0]).normalized() * 0.12, 'root')
for q in range(4):
    bone('lets%d' % q, (0, 0, 0.03), (0, 0, 0.2), 'root')
for n, a, s, R in SACS:
    c, nr, _ = dome(a, s, R * 0.45)
    bone(n, c - nr * R * 1.2, c, 'dome')
for n, c, balls in EGGS:
    bone(n, c - rad(atan2(c.y, c.x)) * 0.14 + Z * 0.03, c + Z * 0.03, 'root')
FACE_C, FACE_N, FACE_DN = dome(FACE_A, 0.20, 0.04)
bone('face', FACE_C - rad(FACE_A) * 0.25, FACE_C - rad(FACE_A) * 0.1, 'dome')
for i in range(2):
    bone('eye%d' % i, FACE_C - rad(FACE_A) * 0.05, FACE_C + rad(FACE_A) * 0.05, 'face')

# ------------------------------------------------------------------ mesh helpers
def ptube(b, pts, nrms, radii, bone_, color, n=10, mat=WOOD, caps=(True, True), capk=1.0, mod=None, k=None):
    """A tube like Builder.tube, but with a surface normal per point instead of one `up`, so that it can coil and
    climb without twisting. radii: (across, along the normal); angle th of color/mod: sin(th) > 0 faces the normal."""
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
    for end, on in ((0, caps[0]), (m - 1, caps[1])):
        if not on:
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

def thorn(b, base, d, ln, r, bone_, bendv=None):
    """A pale horn thorn from `base` along d."""
    d = V(d).normalized()
    mid = base + d * ln * 0.5 + (bendv if bendv is not None else Z * ln * 0.08)
    b.tube([base - d * r * 0.6, mid, base + d * ln], [r, r * 0.62, r * 0.08], bone_,
           lambda t, th, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.5, 1.0, t)), ss(0.0, 0.45, t)), n=5, k=5, capk=1.5, mat=HORNM)

def drip(b, p0, ln, bone_, r=0.026):
    b.tube([p0, p0 - Z * ln * 0.55, p0 - Z * ln], [(r * 1.2, r * 0.8), r * 0.5, r * 0.85], bone_,
           lambda t, th, co: mix(SLIME_D, SLIME, ss(-0.5, 0.8, sin(th))), n=6, k=6, mat=WET, capk=0.8)

# ------------------------------------------------------------------ parts
def build_dome(b):
    """The mound under the scales: dark, lumpy, closed at the top."""
    n, rows = 40, [0.0, 0.06, 0.14, 0.24, 0.35, 0.47, 0.59, 0.70, 0.80, 0.89, 0.96]
    b.charts.append([2 * pi * 0.8, 1.3, []])
    col = lambda th, s: mix(BARK_DD, mix(CH_DD, MOSS_D, 0.6 * ss(0.5, 0.9, noise(th, s)) + 0.5 * ss(0.6, 0.95, s)), ss(0.0, 0.2, s))
    vs = [[b.vert(_dome(2 * pi * j / n, s), col(2 * pi * j / n, s), 'dome', s) for j in range(n)] for s in rows]
    for i in range(len(rows) - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((j / n * 5.0, rows[i] * 1.2), ((j + 1) / n * 5.0, rows[i] * 1.2), ((j + 1) / n * 5.0, rows[i + 1] * 1.2), (j / n * 5.0, rows[i + 1] * 1.2))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, WOOD, uv)
    top = b.vert(V((0, 0, _dome(0, 0.99).z + 0.01)), col(0, 1), 'dome', 1.0)
    for j in range(n):
        uv = ((j / n * 5.0, 1.15), ((j + 1) / n * 5.0, 1.15), ((j + 0.5) / n * 5.0, 1.3))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], top), uv, WOOD, uv)

OUTL = [(0, -1), (-0.7, -0.75), (-1, -0.1), (-0.6, 0.55), (0, 1), (0.6, 0.55), (1, -0.1), (0.7, -0.75)]
RIDGE = [(0, -0.7), (0, 0.0), (0, 0.72)]
TOPF = [('o0', 'o1', 'r0'), ('r0', 'o1', 'o2', 'r1'), ('r1', 'o2', 'o3', 'r2'), ('r2', 'o3', 'o4'),
        ('o4', 'o5', 'r2'), ('r2', 'o5', 'o6', 'r1'), ('r1', 'o6', 'o7', 'r0'), ('r0', 'o7', 'o0')]

def scale_plate(b, bone_, th, s, w, h, turn, tone):
    """A hard-edged chitin shield lying on the mound: pointed downhill, a ridge down its middle, flat facets, its
    lower tip standing off the scale below."""
    c, N, Dn = dome(th, s, 0.0)
    T = N.cross(Dn).normalized()
    T, Dn = T * cos(turn) + Dn * sin(turn), Dn * cos(turn) - T * sin(turn)
    base = mix(CH_G, CH_T, tone)
    at = lambda u, v, lift: c + T * u * w + Dn * v * h + N * lift
    b.charts.append([2 * w + 0.02, 2 * h + 0.08, []])
    uvt = lambda u, v: (u * w + w + 0.01, v * h + h)
    vs, uvs = {}, {}
    for i, (u, v) in enumerate(OUTL):
        vs['o%d' % i] = b.vert(at(u, v, 0.012 + 0.035 * (v + 1) / 2), mix(mix(CH_V, CH_DD, 0.45), CH_E, 0.2 * ss(0.3, 1.0, v)), bone_, 0.0)
        uvs['o%d' % i] = uvt(u, v)
        vs['k%d' % i] = b.vert(at(u * 0.85, v * 0.85, -0.05), CH_DD, bone_, 0.0)
    for i, (u, v) in enumerate(RIDGE):
        vs['r%d' % i] = b.vert(at(u, v, 0.02 + 0.24 * w * (1.0 if i == 1 else 0.55) + 0.035 * (v + 1) / 2), mix(base, CH_L, 0.45 if i == 1 else 0.15), bone_, 0.0)
        uvs['r%d' % i] = uvt(u, v)
    for f in TOPF:
        flat(b, [vs[k] for k in f], [uvs[k] for k in f], CHITIN)
    y0 = 2 * h + 0.01
    for i in range(8):
        i1 = (i + 1) % 8
        x0, x1 = i / 8 * 1.6 * w, (i + 1) / 8 * 1.6 * w
        flat(b, (vs['o%d' % i], vs['o%d' % i1], vs['k%d' % i1], vs['k%d' % i]), ((x0, y0), (x1, y0), (x1, y0 + 0.06), (x0, y0 + 0.06)), CHITIN)
    flat(b, [vs['k%d' % i] for i in range(8)], [(1.8 * w + 0.1 * w * cos(i * pi / 4), y0 + 0.03 + 0.025 * sin(i * pi / 4)) for i in range(8)], CHITIN)

def build_scales(b):
    for n, th, s, w, h, turn, tone in SCALES:
        scale_plate(b, n, th, s, w, h, turn, tone)

def root(b, name, pts, nrm, rr, ph, n=9, k=16):
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.4 * ss(0.3, 1.0, sin(3 * th + 9 * t + ph)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.75 * ss(0.45, 0.8, noise(th + ph, 3 * t + ph)) * ss(-0.1, 0.7, sin(th)))
        return mix(BARK_DD, c, ss(-0.02, 0.10, co.z))
    ptube(b, pts, nrm, rr, name, col, n=n, k=k, capk=2.0,
          mod=lambda t, th: 1 + 0.07 * sin(3 * th + 11 * t + ph) + 0.05 * sin(23 * t + ph))

def build_roots(b):
    for name, pts, nrm, rr, ph, nth, ndr in ROOTS:
        root(b, name, pts, nrm, rr, ph, k=18 if rr[2].x > 0.1 else 14)
        m = len(pts)
        for j in range(nth):                                    # thorns standing on the root
            i = min(m - 3, 1 + int((j + U(0.2, 0.8)) / nth * (m - 4)))
            d = (nrm[i] + (pts[i + 1] - pts[i]).normalized() * U(-0.5, 0.5) + V((U(-0.3, 0.3), U(-0.3, 0.3), 0.25))).normalized()
            thorn(b, pts[i] + nrm[i] * rr[i].y * 0.7, d, U(0.10, 0.19) * (0.7 + rr[i].x * 4), rr[i].x * U(0.3, 0.4), name)
        for j in range(int(ndr)):                               # slime hanging from it
            i = RNG.randint(2, 5)
            if pts[i].z > 0.25:
                drip(b, pts[i] - Z * rr[i].y * 0.6, min(pts[i].z - 0.08, U(0.10, 0.22)), name)
    for name, pts, nrm, rr, ph, _, _ in ROOTLETS:
        root(b, name, pts, nrm, rr, ph, n=6, k=10)

def build_tentacle(b):
    """The whip: a mossy tube on a normal-following frame, chitin plates over its upper half, thorns, the bone spine."""
    m = 60
    tb = lambda i: (TS + 0.012) * i / (m - 1)
    fr = [tent(tb(i)) for i in range(m)]

    def col(t, th, co):
        tt = t * (TS + 0.012)
        out = sin(th)
        c = mix(mix(BELLY_C, MOSS, 0.4), mix(MOSS, MOSS_L, 0.45 + 0.35 * sin(5 * th + 40 * tt + PH[6])), ss(-0.75, 0.1, out))
        c = mix(c, MOSS_D, 0.4 * ss(0.6, 0.9, noise(th * 1.3, 9 * tt)))
        c = mix(c, mix(CH_DD, BARK_D, 0.5), ss(0.40, 0.48, tt) * ss(-0.2, 0.3, out))      # dark under the plates
        return mix(BARK_D, c, ss(0.0, 0.07, tt))
    ptube(b, [f[0] for f in fr], [f[2] for f in fr], [tent_r(tb(i)) for i in range(m)], lambda t, co: tw(t * (TS + 0.012)), col,
          n=14, mat=WOOD, caps=(False, True), capk=0.3,
          mod=lambda t, th: 1 + 0.05 * sin(3 * th + 31 * t + PH[7]) + 0.04 * sin(2 * th - 17 * t + PH[8]) + 0.035 * sin(47 * t))
    # the spine: a long curved blade of bone, flattened, with a keel on its outer side
    ms = 14
    us = [-0.06 + 1.045 * (i / (ms - 1)) ** 0.9 for i in range(ms)]
    fs = [tent(TS + (1 - TS) * u) for u in us]
    prof = lambda u: 0.132 * (1 - max(u, 0.0)) ** 0.8 * (1 + 0.16 * ss(0.22, 0.0, u)) + 0.004
    ptube(b, [f[0] for f in fs], [f[2] for f in fs], [(prof(u) * 0.78, prof(u)) for u in us], twf(0.95),
          lambda t, th, co: mix(mix(HORN_D, HORN, ss(0.02, 0.3, t) * (0.75 + 0.25 * sin(th))), HORN_L, ss(0.5, 1.0, t) * ss(0.2, 1.0, sin(th))),
          n=8, mat=HORNM, caps=(True, True), capk=0.5, mod=lambda t, th: 1 + 0.22 * exp(-((th - pi / 2) / 0.35) ** 2))
    for u, ang in ((0.22, -1.5), (0.36, 1.4)):                  # barbs on the spine
        t = TS + (1 - TS) * u
        p, tg, n, bn = tent(t)
        d = (n * cos(ang) + bn * sin(ang))
        thorn(b, p + d * prof(u) * 0.6, d + tg * 0.9, 0.11, 0.022, twf(t), bendv=tg * 0.02)
    # armour plates
    for i, t0 in enumerate(PLATE_T):
        tent_plate(b, t0, 0.058 if i < len(PLATE_T) - 1 else 0.05, U(0, 1), i)
    # thorns: big ones on the plates' ridge, smaller ones all round the mossy coil and under the arch
    for i, t0 in enumerate(PLATE_T):
        if i % 2 == 0:
            t = t0 + 0.03
            p, tg, n, bn = tent(t)
            thorn(b, tent_at(t, U(-0.25, 0.25), 0.03), n + tg * U(0.1, 0.5), U(0.14, 0.2), 0.034, twf(t), bendv=tg * 0.03)
    for i in range(15):
        t = 0.10 + 0.34 * (i + U(0.1, 0.9)) / 15
        ang = U(-1.9, 1.9)
        p, tg, n, bn = tent(t)
        d = n * cos(ang) + bn * sin(ang)
        if (p + d * (tent_r(t) + 0.12)).z < 0.70:
            d = (d + Z * 1.2).normalized(); ang = None
        base = tent_at(t, ang, -0.02) if ang is not None else p + d * (tent_r(t) - 0.02)
        thorn(b, base, d + tg * U(-0.3, 0.3), U(0.11, 0.19), U(0.028, 0.038), twf(t))
    for i in range(7):
        t = 0.47 + 0.27 * (i + U(0.2, 0.8)) / 7
        ang = pi + U(-0.7, 0.7)
        p, tg, n, bn = tent(t)
        thorn(b, tent_at(t, ang, -0.015), n * cos(ang) + bn * sin(ang) + tg * 0.3, U(0.08, 0.13), 0.024, twf(t))
    for t, ang in ((0.17, 2.6), (0.24, -2.4), (0.33, 2.9)):     # slime hanging from the coil
        p0 = tent_at(t, ang, -0.03)
        if p0.z > 0.6:
            drip(b, p0, U(0.12, 0.2), twf(t), r=0.03)

def tent_plate(b, t0, dt, tone, idx):
    """One armour plate: a hard-edged saddle over the outer side of the tentacle; its rear edge stands up over the
    next plate and ends in a point."""
    nc, span = 7, 1.85
    rows = [(0.0, 0.0), (0.4, 0.035), (1.0, 0.075), (0.82, 0.018)]     # (along the plate, height over the skin)
    base = mix(CH_G, CH_T, tone)
    W = 2 * span * (tent_r(t0) + 0.06)
    Lg = dt * TLEN
    b.charts.append([W + 0.1, Lg * 1.35 + 0.12, []])
    grid = []
    for k, (v, lift) in enumerate(rows):
        row = []
        for j in range(nc):
            e = abs(j - 3) / 3
            t = t0 + dt * (v + (0.30 * (1 - e) ** 1.5 if k >= 2 else 0.0) - 0.10 * e * (k == 0))
            ang = (j - 3) / 3 * span * (1.0 if k != 2 else 0.93)
            co = tent_at(t, ang, lift * (1 - 0.75 * e ** 2) + 0.004)
            c = mix(base, CH_L, 0.4 * (1 - e) * (k == 1))
            c = mix(c, CH_V, 0.8 * ss(0.45, 1.0, e))
            c = mix(c, CH_E, 0.3 * (k == 2)) if k != 3 else CH_DD
            row.append(b.vert(co, c, twf(t), 0.0))
        grid.append(row)
    ys = [0.0, 0.4 * Lg, 1.3 * Lg, 1.3 * Lg + 0.04, 1.3 * Lg + 0.08]
    for k in range(4):
        r0, r1 = grid[k], grid[(k + 1) % 4]
        for j in range(nc - 1):
            x0, x1 = j / (nc - 1) * W, (j + 1) / (nc - 1) * W
            flat(b, (r0[j], r0[j + 1], r1[j + 1], r1[j]), ((x0, ys[k]), (x1, ys[k]), (x1, ys[k + 1]), (x0, ys[k + 1])), CHITIN)
    for j, x in ((0, W + 0.02), (nc - 1, W + 0.06)):
        flat(b, [grid[k][j] for k in range(4)], ((x, 0.0), (x + 0.03, 0.0), (x + 0.03, 0.04), (x, 0.04)), CHITIN)

def sac(b, name, c, nr, R, socket_bone, socket=True):
    """A glowing green sac in an eye-shaped woody socket: dark at the rim, bright in the middle, with a pale
    highlight and a dark shape floating inside."""
    ax = Z.cross(nr).normalized()
    up = nr.cross(ax)
    if socket:
        b.blob(c - nr * R * 0.5, ax * R * 1.75, R * 1.3, R * 0.65, socket_bone,
               lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.4 * (sin(7 * th) > 0.3)), ss(0.0, 1.0, sin(th)) * (0.6 + 0.4 * sin(5 * th))), up=nr, n=10, k=7)
    hi, blot = (nr + up * 0.55 - ax * 0.4).normalized(), (nr * 0.9 - up * 0.3 + ax * 0.35).normalized()

    def col(t, th, co):
        d = (co - c).normalized()
        core = sin(pi * t) * max(0.0, sin(th))
        c_ = mix(SAC_D, SAC, ss(0.35, 0.95, core))
        c_ = mix(c_, SAC_D, 0.75 * ss(0.93, 0.98, d.dot(blot)))
        return mix(c_, SAC_L, ss(0.90, 0.98, d.dot(hi)))
    b.blob(c, up * R, R, R * 0.85, name, col, up=nr, n=12 if socket else 8, k=9 if socket else 6, mat=SACM)

def build_sacs(b):
    for n, a, s, R in SACS:
        c, nr, _ = dome(a, s, R * 0.45)
        sac(b, n, c, nr, R, n)
        drip(b, c - Z * R * 0.9 + nr * R * 0.3, U(0.12, 0.2), n)
    for n, a, s, R in MINIS:
        c, nr, _ = dome(a, s, 0.085)
        sac(b, n, c, nr, R, n, socket=False)
    for n, c, balls in EGGS:
        for p, r in balls:
            ph = U(0, 6)
            def col(t, th, co, ph=ph):
                cell = abs(sin(3 * th + ph)) * abs(sin(3 * pi * t + ph))
                return mix(EGG_D, mix(EGG, EGG_L, ss(0.3, 1.0, t)), ss(0.04, 0.3, cell) * (0.55 + 0.45 * ss(0.0, 0.5, t)))
            b.blob(p, Z * r, r, r, n, col, n=7, k=5, mat=WET)

def build_face(b):
    """The root face at the front: a dark woody snout, two slanted amber eyes under root brows, horn fangs."""
    A = FACE_A
    out, T = rad(A), tng(A)
    c = FACE_C
    b.blob(c - Z * 0.02, (out * 0.75 - Z * 0.45).normalized() * 0.2, 0.30, 0.15, 'face',
           lambda t, th, co: mix(BARK_DD, mix(BARK_D, BARK, 0.5 + 0.5 * sin(6 * th)), ss(-0.2, 0.8, sin(th)) * ss(0.02, 0.2, co.z)), up=FACE_N, n=12, k=8)
    for i, s in enumerate((-1, 1)):
        e = c + T * s * 0.15 + Z * 0.075 + out * 0.085
        nr = (out + T * s * 0.35 + Z * 0.35).normalized()
        slant = (T * s + Z * 0.55).normalized()
        b.blob(e - nr * 0.02, slant * 0.10, 0.065, 0.045, 'face', BARK_DD, up=nr, n=8, k=6)                     # the socket
        def col(t, th, co):
            core = sin(pi * t) * max(0.0, sin(th))
            return mix(mix(AMB_D, AMB, ss(0.1, 0.6, core)), AMB_L, ss(0.65, 1.0, core))
        b.blob(e + nr * 0.012, slant * 0.072, 0.036, 0.036, 'eye%d' % i, col, up=nr, n=8, k=6, mat=EYEM)
        p0, p1, p2 = c + Z * 0.13 + out * 0.10, e + Z * 0.085 + out * 0.03 + T * s * 0.03, e + T * s * 0.17 + Z * 0.02 - out * 0.05   # the brow
        ptube(b, [p0, p1, p2], [nr, nr, nr], [0.05, 0.045, 0.02], 'face',
              lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.5 * (sin(9 * t) > 0.2)), ss(-0.3, 0.7, sin(th))), n=7, k=7, capk=1.5)
    ptube(b, [c + Z * 0.15 + out * 0.07, c + Z * 0.04 + out * 0.19, c - Z * 0.06 + out * 0.2], [FACE_N] * 3, [0.05, 0.06, 0.035], 'face',
          lambda t, th, co: mix(BARK_D, BARK_L, ss(0.0, 1.0, sin(th)) * 0.7), n=7, k=7, capk=1.2)                 # the ridge of the snout
    for u, ln in ((-0.24, 0.13), (-0.12, 0.17), (0.0, 0.11), (0.12, 0.18), (0.24, 0.12)):
        base = c + T * u + out * (0.17 - abs(u) * 0.3) - Z * 0.07
        base.z = max(base.z, 0.06)
        d = (out * 0.8 + T * u * 1.5 - Z * 0.5).normalized()
        tip = base + d * ln
        if tip.z < 0.02:
            d = (tip - Z * (tip.z - 0.02) - base).normalized()
        thorn(b, base, d, ln, 0.03, 'face', bendv=Z * 0.025)

def build(b):
    vert = b.vert
    def inside(co, color, bone_, t):   # nothing below the ground or outside the footprint
        co = V(co)
        co.x, co.y, co.z = max(-HALF, min(HALF, co.x)), max(-HALF, min(HALF, co.y)), max(0.004, co.z)
        return vert(co, color, bone_, t)
    b.vert = inside
    build_dome(b)
    build_scales(b)
    build_roots(b)
    build_tentacle(b)
    build_sacs(b)
    build_face(b)

# ------------------------------------------------------------------ clips
ROOTN = ['root%d' % i for i in range(NR)]
LETN = ['lets%d' % q for q in range(4)]
SCN = ['sc%d' % i for i in range(NSEC)]
TENTN = ['tent%d' % i for i in range(NB)]
SACN = [s[0] for s in SACS]
EGGN = [e[0] for e in EGGS]
SCALED = ['dome', 'face', 'eye0', 'eye1', 'tent0'] + ROOTN + LETN + SCN + SACN + EGGN
OFF = (0.02, 0.02, 0.02)
ORDER = list(range(NR)); RNG.shuffle(ORDER)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def axis_rot(ax, a): return Matrix.Rotation(a, 4, ax)

IDLE = 60

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, n in enumerate(TENTN):                                                # a slow wave runs up the whip
        k = 0.010 + 0.006 * i
        fk[n] = (Rz(k * sin(w - 0.55 * i)) @ axis_rot(RV, 0.8 * k * sin(w - 0.55 * i + 1.3)) @ axis_rot(FV, 0.5 * k * sin(2 * w - 0.4 * i)),)
    br = sin(w)
    sc['dome'] = (1 + 0.012 * br, 1 + 0.022 * br, 1 + 0.012 * br)                 # the mound breathes
    for i, n in enumerate(ROOTN):
        fk[n] = (Rz(0.010 * sin(w + 1.7 * i)),)
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + 0.06 * sin(w + 2.1 * i))
    for i, n in enumerate(EGGN):
        sc[n] = uni(1 + 0.035 * sin(w + 1.3 * i + 0.7))
    ey = 1 + 0.16 * max(0.0, sin(w - 1.0)) ** 2                                  # the eyes flare
    sc['eye0'] = sc['eye1'] = uni(ey)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    wd, ht = curve([(0, 0.55, 's'), (18, 1.0, 's')], f), curve([(0, 0.07, 's'), (20, 1.05, 'o'), (25, 1.0, 's')], f)
    sc['dome'] = (wd, ht, wd)                                                    # a flat bud swells into the mound
    for i, n in enumerate(ROOTN):                                                # the roots creep out
        sc[n] = uni(curve([(4 + 1.5 * ORDER[i], 0.03, 's'), (20 + 1.5 * ORDER[i], 1.0, 'o')], f))
    for q, n in enumerate(LETN):
        sc[n] = uni(curve([(24 + 3 * q, 0.03, 's'), (38 + 3 * q, 1.0, 'o')], f))
    for i, n in enumerate(SCN):                                                  # the scales push through
        sc[n] = uni(curve([(12 + 2 * i, 0.03, 's'), (28 + 2 * i, 1.04, 'o'), (32 + 2 * i, 1.0, 's')], f))
    sc['tent0'] = OFF if f < 24 else uni(curve([(24, 0.02, 's'), (56, 1.0, 'o')], f))   # the whip grows out of the top ...
    g = curve([(28, 1.0, 's'), (66, 0.0, 'o')], f)
    for i, n in enumerate(TENTN[1:]):                                            # ... and uncoils
        fk[n] = (Rz(0.42 * g) @ axis_rot(FV, -0.16 * g),)
    sc['face'] = OFF if f < 30 else uni(grow(f, 30, 12))
    for i, n in enumerate(EGGN):
        sc[n] = uni(grow(f, 38 + 2.5 * i, 9))
    for i, n in enumerate(SACN):                                                 # the sacs swell
        sc[n] = OFF if f < 46 + 3 * i else uni(grow(f, 46 + 3 * i, 9))
    for i in range(2):                                                           # the eyes light last
        sc['eye%d' % i] = uni(curve([(58 + 3 * i, 0.03, 's'), (62 + 3 * i, 1.35, 'o'), (66 + 3 * i, 1.0, 's')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
NOTE = ('The round green sacs and the two amber eyes glow exactly as rendered: keep their shapes and positions and paint nothing over them. '
        'Keep every root, scale, thorn, the coiled tentacle and its bone spine exactly where the render shows them and add no parts.')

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
    slug='thorn_lasher_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/thorn_lasher_dome_idle.png',
    describe='an organic alien defence growth of an insect-and-forest swarm: a low mound of overlapping dark teal and violet chitin shield scales, wrapped in thick twisting brown roots with moss, pale horn thorns on the roots, round glowing green sacs in woody sockets, a root face with two glowing amber eyes and pale fangs, small olive egg clusters and green slime drips; out of its top grows a thick mossy green tentacle that coils once and arches overhead, armoured with dark teal and violet chitin plates on its upper side, studded with pale thorns, and ending in a long curved ivory bone spine',
    paint_style='matte dark brown bark with deep grooves and wood grain, olive green moss on the roots and on the tentacle, dark teal-green chitin scales and plates with violet shading and thin orange-tan edges and a soft sheen, ivory bone thorns and spine with fine cracks, wet glossy green slime strands and drips, glowing green sacs, glowing amber eyes. Dark, saturated, strong contrast: deep shadow between the roots and scales. Nothing metallic, nothing mechanical.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
