"""Spine Den Dome (sylvan_swarm, footprint 3 x 3 cells = 3 x 3 m, mound about 1.25 m tall, spines to about 1.9 m): a
deep thorn den in which spine-shooting serpents mature. A lumpy mound under a carapace of dark chitin shield
plates in overlapping rows, each upper plate carrying a curved ivory spine (the tallest at the top). At the front
right the den's mouth: a cave glowing amber inside, framed by a fleshy woody lip with amber gems and two fangs; two
serpent-head plates with glowing green eyes lie above it. The front left is open: glowing green sacs in woody
sockets, a big pod of green cells, a plated limb that ends in claws, a broken pipe that leaks slime onto a low
sac and into a puddle, two lantern sacs on curled stalks, and thick roots sprawling to the footprint's edge.
No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/spine_den_dome stills clip=Idle clip=Construct

Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right) and turned 30 degrees about the vertical by the builder, so that the game camera sees the mouth
at the front right as the artwork does; in the world the mouth faces +X. The flanks differ: a 'left' paint view.
Idle: the mound breathes, the spines bristle in a travelling wave, sacs and eyes pulse, the stalks sway, slime stretches.
Construct: a flat bud with the cave; roots creep out, the mound swells, the lip, sacs and limb grow, the plates slide
out row by row from the front, the eyes light, the spines sprout last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import exp

RNG = random.Random(20261230)
U = RNG.uniform
D = pi / 180
TURN = Rz(30 * D)                      # artwork frame -> world
LIM = 1.5                              # half the footprint

# ------------------------------------------------------------------ colours and materials
BARK = L(0.33, 0.21, 0.12); BARK_L = L(0.48, 0.34, 0.20); BARK_D = L(0.18, 0.11, 0.07); BARK_DD = L(0.08, 0.055, 0.04)
MOSS = L(0.25, 0.33, 0.10); MOSS_L = L(0.40, 0.50, 0.15); MOSS_D = L(0.10, 0.15, 0.06)
CH_G = L(0.10, 0.22, 0.17); CH_T = L(0.08, 0.18, 0.20); CH_V = L(0.20, 0.13, 0.19); CH_L = L(0.22, 0.36, 0.29); CH_DD = L(0.04, 0.05, 0.06)
CH_E = L(0.40, 0.25, 0.14)
HORN = L(0.76, 0.68, 0.50); HORN_L = L(0.87, 0.82, 0.65); HORN_D = L(0.36, 0.27, 0.17)
FLESH = L(0.55, 0.36, 0.27); FLESH_D = L(0.30, 0.17, 0.13)
CAV_D = L(0.20, 0.08, 0.04); CAV_R = L(0.55, 0.22, 0.07); CAV_M = L(0.90, 0.48, 0.08); CAV_L = L(1.0, 0.74, 0.25)
SAC_D = L(0.04, 0.24, 0.05); SAC_M = L(0.20, 0.66, 0.12); SAC_L = L(0.68, 0.98, 0.42)
AMB_D = L(0.45, 0.15, 0.02); AMB_M = L(0.84, 0.42, 0.05); AMB_L = L(1.0, 0.74, 0.26)
SLIME_D = L(0.22, 0.40, 0.06); SLIME_L = L(0.55, 0.78, 0.14)
WOOD, CHITIN, HORNM, SACM, CAVE, AMBERM, SLIMEM = range(7)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),
    dict(name='Chitin', rough=0.72, coat=0.05),
    dict(name='Horn', rough=0.6, coat=0.1),
    dict(name='Sac', emit=0.35, rough=0.18, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Cave', emit=0.32, rough=0.6, coat=0.0, paint=False),       # the den's glowing inside
    dict(name='Amber', emit=0.22, rough=0.15, coat=1.0, paint=False),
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

# ------------------------------------------------------------------ the mound's surface
H0 = 1.25
AM = -50 * D                           # where the den's mouth looks (artwork angle)
WA, ZM, WZ = 0.40, 0.38, 0.62          # the mouth: half angle, height of its centre, half height
DEPTH = 0.80

def Ro(a):
    return 1.27 * sq(a) ** 0.5 * (1 + 0.03 * sin(3 * a + PH[0]) + 0.02 * sin(5 * a + PH[1]))

def surf0(a, s):
    """The mound without the cave at artwork angle a (radians) and s = 0 (rim on the ground) .. 1 (top)."""
    s = clamp(s, 0.0, 1.0)
    phi = s * pi / 2
    lump = 1 + 0.05 * sin(3 * a + 4 * s + PH[4]) * sin(pi * min(1.0, s * 1.3)) + 0.035 * sin(7 * a - 6 * s + PH[5]) * 4 * s * (1 - s)
    porch = 0.10 * exp(-(adiff(a, AM) / 0.5) ** 2) * ss(0.12, 0.38, s) * ss(0.85, 0.5, s)
    r = Ro(a) * max(cos(phi), 0.0) ** 0.6 * lump + porch
    z = sin(phi) ** 0.9 * H0 * (1 + (0.06 * sin(2 * a + PH[2]) + 0.035 * sin(3 * a + PH[3])) * 4 * s * (1 - s))
    return P(r, a, z)

def md(a, z):
    """Distance from the mouth's centre in units of its half axes: < 1 inside."""
    return hypot(adiff(a, AM) / WA, (z - ZM) / WZ)

def cave_f(d):
    return (1 - d ** 3) ** 0.5 if d < 1 else 0.0

def surf(a, s):
    """The mound with the cave pushed into it."""
    p = surf0(a, s)
    return p - rad(AM) * DEPTH * cave_f(md(a, p.z))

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
    for _ in range(24):
        m = (lo + hi) / 2
        if surf0(a, m).z < z:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2

def sector(A): return int(((A % 360) + 22.5) // 45) % 8
def sec6(A): return int((A % 360) // 60)
def norm_deg(A): return (A + 90) % 360 - 90      # -90 .. 270

# ------------------------------------------------------------------ layout (all fixed by the seed)
LEAN = V((-1.0, 0.3, 0.0)).normalized()          # the spines lean to the picture's left and a little back
HEADS = [(-92, 0.60, 0.31, 0.37, -0.35), (-76, 0.50, 0.30, 0.36, -0.3)]     # (angle, s, half width, half length, turn)

PLATES = []    # (bone, A, s, half width, half length, turn, tone, spine length or 0)
def _plates():
    rows = ((0.89, 5), (0.75, 9), (0.61, 12), (0.47, 15), (0.335, 17), (0.20, 18), (0.07, 18))
    for row, (s, cnt) in enumerate(rows):
        for j in range(cnt):
            A = norm_deg((j + 0.5 * (row % 2)) * 360 / cnt + U(-3, 3) + 17 * row)
            p = surf0(A * D, s)
            if row >= 4 and not -18 <= A <= 207:
                continue                                    # the front left is open, the mouth is at the front right
            if md(A * D, p.z) < 1.32:
                continue
            if any(abs(adiff(A * D, hA * D)) < (0.26 if row < 3 else 0.2) and abs(s - hs) < 0.10 for hA, hs, _, _, _ in HEADS):
                continue
            w = pi * hypot(p.x, p.y) / cnt * U(1.08, 1.22)
            h = min(w * U(1.05, 1.25), 0.27)
            ln = (U(0.46, 0.66), U(0.26, 0.52), U(0.22, 0.34) if j % 2 else 0, U(0.13, 0.2) if j % 3 == 0 else 0, U(0.10, 0.15) if j % 4 == 0 else 0,
                  U(0.08, 0.12) if j % 4 == 1 else 0, 0)[row]
            PLATES.append(('pl%d' % sec6(A), A, s + U(-0.015, 0.015), w, h, U(-0.18, 0.18), U(0, 1), ln, row))
_plates()
SPIKES = []    # the big spines with a bone of their own: (bone, base, direction, length, radius)
SMALL = []     # (sector bone, base, direction, length, radius)

SACS = [(-112, 0.40, 0.19), (-131, 0.42, 0.15), (-95, 0.075, 0.11), (-163, 0.36, 0.11), (-14, 0.60, 0.085), (62, 0.08, 0.11), (150, 0.09, 0.10)]
POD = (-143, 0.17, 0.27)               # the big pod of green cells
STALKS = [dict(base=(18, 0.50), pts=[(1.20, 8, 1.42), (1.37, 2, 1.41), (1.43, 0, 1.28)], R=0.105),
          dict(base=(-150, 0.44), pts=[(1.27, -155, 1.00), (1.38, -158, 0.98), (1.42, -159, 0.88)], R=0.085)]
GEMS = [(-80, 0.76, 0.045), (-66, 0.70, 0.038), (-100, 0.30, 0.04), (-103, 0.24, 0.032)]
LIMB = [on(-119, 0.48, -0.10), AP(1.24, -118, 0.84), AP(1.40, -116, 0.50), AP(1.40, -114, 0.13)]
STUMP_A, STUMP_S = -96, 0.36

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
for i in range(8):
    abone('gr%d' % i, AP(1.10, 45 * i, 0.06), AP(1.30, 45 * i, 0.06), 'body')      # ground roots and ground horns
    abone('rt%d' % i, AP(0.95, 45 * i, 0.40), AP(1.15, 45 * i, 0.40), 'body')      # climbing roots
for i in range(6):
    h = on(60 * i + 30, 0.5, -0.3)
    abone('pl%d' % i, h, h + rad((60 * i + 30) * D) * 0.2, 'body')                 # plates
    abone('sp%d' % i, h + Z * 0.01, h + Z * 0.21, 'body')                          # small spines
abone('mouth', AP(0.85, AM / D, 0.3), AP(1.05, AM / D, 0.3), 'body')
for i, (A, s, w, h, turn) in enumerate(HEADS):
    abone('head%d' % i, on(A, s, -0.15), on(A, s, 0.05), 'body')
    abone('eye%d' % i, on(A, s, 0.0), on(A, s, 0.1), 'head%d' % i)
for i, (A, s, R) in enumerate(SACS):
    abone('sac%d' % i, on(A, s, -0.4 * R), on(A, s, 0.8 * R), 'body')
abone('pod', on(POD[0], POD[1], -0.1), on(POD[0], POD[1], 0.15), 'body')
for i, st in enumerate(STALKS):
    h = on(*st['base'], -0.05)
    abone('stalk%d' % i, h, h + Z * 0.2, 'body')
    e = AP(*st['pts'][-1])
    abone('lant%d' % i, e, e - Z * 0.1, 'stalk%d' % i)
for i, (A, s, r) in enumerate(GEMS):
    abone('gem%d' % i, on(A, s, -0.02), on(A, s, 0.08), 'body')
abone('limb', LIMB[0], LIMB[0] + (LIMB[1] - LIMB[0]).normalized() * 0.2, 'body')
abone('stub', on(-84, 0.16, -0.08), on(-84, 0.16, 0.12), 'body')
STUMP_B = on(STUMP_A, STUMP_S, -0.04)
STUMP_DIR = (rad((STUMP_A - 22) * D) * 0.9 + Z * 0.28).normalized()
STUMP_TIP = STUMP_B + STUMP_DIR * 0.34
abone('stump', STUMP_B, STUMP_B + STUMP_DIR * 0.15, 'body')
abone('slime', STUMP_TIP, STUMP_TIP - Z * 0.15, 'stump')
PUDDLE = AP(Ro(-95 * D) + 0.14, -96, 0.0)
abone('puddle', PUDDLE, PUDDLE + Z * 0.1, 'body')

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

def spine(b, base, d, ln, r, bone_, bendv=None, n=6, k=7):
    """A curved ivory spine from `base` along d; it keeps its thickness over the lower half and hooks along bendv."""
    d = V(d).normalized()
    bendv = LEAN * 0.34 if bendv is None else V(bendv)
    pt = lambda t: base + d * ln * t + bendv * ln * t * t
    ph = U(0, 6)
    def col(t, th, co):
        c = mix(HORN_D, mix(HORN, HORN_L, ss(0.45, 1.0, t)), ss(0.0, 0.32, t))
        return mix(c, HORN_D, 0.35 * ss(0.3, 1.0, sin(th + ph)) * ss(0.9, 0.3, t))
    b.tube([pt(-0.10), pt(0.30), pt(0.66), pt(1.0)], [r, r * 0.8, r * 0.46, r * 0.05], bone_, col, n=n, k=k, capk=1.4, mat=HORNM)

OUTL = [(0, -1), (-0.7, -0.75), (-1, -0.1), (-0.6, 0.55), (0, 1), (0.6, 0.55), (1, -0.1), (0.7, -0.75)]
RIDGE = [(0, -0.7), (0, 0.0), (0, 0.72)]
TOPF = [('o0', 'o1', 'r0'), ('r0', 'o1', 'o2', 'r1'), ('r1', 'o2', 'o3', 'r2'), ('r2', 'o3', 'o4'),
        ('o4', 'o5', 'r2'), ('r2', 'o5', 'o6', 'r1'), ('r1', 'o6', 'o7', 'r0'), ('r0', 'o7', 'o0')]

def plate_at(b, bone_, c, N, Dn, w, h, tone, ridge=0.22, lift=0.012, tip=0.04):
    """A thin hard-edged chitin shield at c: N is the surface normal, Dn the direction of its pointed lower end; flat
    facets, a ridge down its middle, the lower tip standing off whatever lies below. Returns its point function."""
    N = V(N).normalized()
    Dn = (V(Dn) - N * V(Dn).dot(N)).normalized()
    T = N.cross(Dn).normalized()
    base = mix(mix(CH_G, CH_T, tone), CH_V, 0.6 * ss(0.72, 1.0, tone))
    at = lambda u, v, l: c + T * u * w + Dn * v * h + N * l
    b.charts.append([2 * w + 0.02, 2 * h + 0.08, []])
    uvt = lambda u, v: (u * w + w + 0.01, v * h + h)
    vs, uvs = {}, {}
    for i, (u, v) in enumerate(OUTL):
        vs['o%d' % i] = b.vert(at(u, v, lift + tip * (v + 1) / 2), mix(mix(CH_V, CH_DD, 0.55), CH_E, 0.16 * ss(0.3, 1.0, v)), bone_, 0.0)
        uvs['o%d' % i] = uvt(u, v)
        vs['k%d' % i] = b.vert(at(u * 0.85, v * 0.85, -0.05), CH_DD, bone_, 0.0)
    for i, (u, v) in enumerate(RIDGE):
        vs['r%d' % i] = b.vert(at(u, v, lift + 0.008 + ridge * w * (1.0 if i == 1 else 0.55) + tip * (v + 1) / 2), mix(base, CH_L, 0.4 if i == 1 else 0.12), bone_, 0.0)
        uvs['r%d' % i] = uvt(u, v)
    for f in TOPF:
        flat(b, [vs[k] for k in f], [uvs[k] for k in f], CHITIN)
    y0 = 2 * h + 0.01
    for i in range(8):
        i1 = (i + 1) % 8
        x0, x1 = i / 8 * 1.6 * w, (i + 1) / 8 * 1.6 * w
        flat(b, (vs['o%d' % i], vs['o%d' % i1], vs['k%d' % i1], vs['k%d' % i]), ((x0, y0), (x1, y0), (x1, y0 + 0.06), (x0, y0 + 0.06)), CHITIN)
    flat(b, [vs['k%d' % i] for i in range(8)], [(1.8 * w + 0.1 * w * cos(i * pi / 4), y0 + 0.03 + 0.025 * sin(i * pi / 4)) for i in range(8)], CHITIN)
    return at

def root(b, ctrl, r0, bone_, tone, n=7, lift=0.45):
    """A root through ctrl: ('s', angle, s) lies on the mound, ('g', angle, radius) on the ground. It keeps its
    thickness until late and then tapers."""
    m = len(ctrl)
    pts, rr = [], []
    for i, c in enumerate(ctrl):
        t = i / (m - 1)
        r = r0 * (1 - t ** 2.6) ** 0.8 + 0.014
        pts.append(on(c[1], c[2], r * (lift if i else -0.6)) if c[0] == 's' else AP(c[2], c[1], r * 0.8))
        rr.append(r * (1 + 0.13 * sin(5.1 * i + tone * 9)))
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.4 * ss(0.3, 1.0, sin(3 * th + 9 * t + tone * 6)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.7 * ss(0.45, 0.8, noise(th + tone * 6, 3 * t + tone * 6)) * ss(-0.1, 0.7, sin(th)))
        return mix(BARK_DD, c, ss(-0.02, 0.10, co.z))
    b.tube(pts, rr, bone_, col, n=n, k=2 * m + 3, capk=1.6, mat=WOOD,
           mod=lambda t, th: 1 + 0.07 * sin(3 * th + 11 * t + tone * 9) + 0.05 * sin(23 * t + tone * 5))

def gem(b, c, n, r, bone_, i=0):
    """A flat faceted amber cap: honey tones, darker at the rim."""
    n = V(n).normalized()
    up = n.orthogonal().normalized()
    b.tube([c - n * 0.015, c + n * 0.016, c + n * 0.03], [(r * 0.72, r), (r * 0.66, r * 0.92), (r * 0.28, r * 0.4)], bone_,
           lambda t, th, co: mix(AMB_D, mix(AMB_M, AMB_L, 0.5 + 0.5 * sin(2 * th + i)), ss(0.3, 1.0, t)), n=6, up=up, mat=AMBERM, caps=(False, True), capk=0.25)
    flat_last(b)

def sac(b, c, n, R, bone_, i=0, socket=True, k=8, nn=12):
    """A glowing green sac in a woody socket: dark at the rim, veined, bright in the middle."""
    ax = n.orthogonal().normalized()
    if socket:
        b.blob(c - n * R * 0.35, ax * R * 1.22, R * 1.22, R * 0.5, bone_,
               lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.5 * (sin(5 * th + i) > 0.2)), 0.7 * sin(pi * t) * ss(-0.2, 0.8, sin(th))), up=n, n=10, k=6)
    def col(t, th, co):
        tone = ss(0.25, 0.9, t) * (0.85 + 0.15 * sin(3 * th + i))
        c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.8 * ss(0.66, 1.0, t))
        vein = ss(0.05, 0.3, abs(sin(2.5 * th + i)) * abs(sin(2.6 * pi * t + i)))
        return mix(SAC_D, c_, 0.5 + 0.5 * max(vein, ss(0.8, 0.95, t)))
    b.blob(c + n * R * 0.3, n * R, R, R, bone_, col, up=ax, n=nn, k=k, mat=SACM)

# ------------------------------------------------------------------ parts
SS = [0.0, 0.05, 0.11, 0.17, 0.24, 0.31, 0.38, 0.45, 0.52, 0.60, 0.68, 0.76, 0.84, 0.91, 0.96, 0.99]

def body_col(a, s, p, d, j):
    if d < 1:                                               # the den: flesh at the lip, glowing amber inside
        f = cave_f(d)
        rib = 0.5 + 0.5 * cos(pi * j) * ss(0.02, 0.3, p.z)
        c = mix(mix(FLESH_D, CAV_R, ss(0.0, 0.5, f)), CAV_M, ss(0.35, 0.95, f) * (0.5 + 0.5 * rib))
        c = mix(c, CAV_L, 0.8 * ss(0.75, 1.0, f) * ss(0.75, 0.15, p.z) * (0.6 + 0.4 * rib))
        return mix(c, CAV_R, 0.6 * ss(0.55, 1.0, p.z) * ss(1.0, 0.6, f))
    if d < 1.25:
        return mix(FLESH_D, BARK_D, ss(1.0, 1.25, d))
    c = mix(BARK_D, mix(BARK, MOSS, 0.55), 0.5 + 0.5 * sin(3 * a + PH[6]) * sin(7 * a + 9 * s))
    c = mix(MOSS_D, c, 0.3 + 0.5 * ss(0.0, 0.4, s))
    return mix(c, mix(CH_DD, MOSS_D, 0.4), 0.8 * ss(0.5, 0.62, s))      # dark under the carapace

def build_body(b):
    angs, a = [], -pi
    while a < pi - 2 * D:
        angs.append(a)
        a += (3.1 if abs(adiff(a + 1.5 * D, AM)) < 33 * D else 6.6) * D
    n, m = len(angs), len(SS)
    P0 = [[surf0(a, s) for a in angs] for s in SS]
    Dd = [[md(a, P0[i][j].z) for j, a in enumerate(angs)] for i in range(m)]
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + (P0[i][0] - P0[i - 1][0]).length)
    W = 2 * pi * 1.45
    b.charts.append([W, per[-1] + 0.12, []])
    vs = [[b.vert(surf(a, s), body_col(a, s, P0[i][j], Dd[i][j], j), 'body', s) for j, a in enumerate(angs)] for i, s in enumerate(SS)]
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            inside = max(Dd[i][j], Dd[i][j1], Dd[i + 1][j1], Dd[i + 1][j]) < 0.97
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, CAVE if inside else WOOD, uv)
    top = b.vert(surf0(0, 1.0) + Z * 0.004, mix(CH_DD, MOSS_D, 0.4), 'body', 1.0)
    for j in range(n):
        uv = ((j / n * W, per[-1]), ((j + 1) / n * W, per[-1]), ((j + 0.5) / n * W, per[-1] + 0.1))
        b.face((vs[-1][j], vs[-1][(j + 1) % n], top), uv, WOOD, uv)
    # the den's floor
    cols = [j for j, a in enumerate(angs) if abs(adiff(a, AM)) < WA * 0.86]
    ts = [0.0, 0.3, 0.65, 1.0]
    b.charts.append([0.9, 0.9, []])
    fl = []
    for t in ts:
        row = []
        for j in cols:
            a = angs[j]
            p = surf0(a, 0.0) + rad(a) * 0.04 * (1 - t) - rad(AM) * t * (DEPTH * cave_f(md(a, 0.0)) + 0.02)
            c = mix(mix(FLESH_D, CAV_R, ss(0.0, 0.3, t)), mix(CAV_M, CAV_L, 0.5 * ss(0.3, 1.0, t)), ss(0.15, 0.8, t))
            row.append(b.vert(V((p.x, p.y, 0.012 + 0.02 * t)), c, 'body', t))
        fl.append(row)
    for i in range(len(ts) - 1):
        for q in range(len(cols) - 1):
            uv = ((q / len(cols) * 0.9, ts[i] * 0.9), ((q + 1) / len(cols) * 0.9, ts[i] * 0.9), ((q + 1) / len(cols) * 0.9, ts[i + 1] * 0.9), (q / len(cols) * 0.9, ts[i + 1] * 0.9))
            b.face((fl[i][q], fl[i][q + 1], fl[i + 1][q + 1], fl[i + 1][q]), uv, CAVE, uv)

def lip_pt(phi, k=1.05):
    a = AM + WA * k * cos(phi)
    z = max(ZM + WZ * k * sin(phi), 0.05)
    s = s_at(a, z)
    return a, s

def build_mouth(b):
    """The lip round the den: a thick lumpy fleshy ring, thinner where it runs over the ground; gems and fangs."""
    m = 26
    pts, nr, rr = [], [], []
    for i in range(m):
        phi = -pi / 2 + 2 * pi * i / (m - 1)
        a, s = lip_pt(phi)
        n = nrm(a, s)
        r = (0.075 + 0.05 * ss(-0.3, 0.8, sin(phi))) * (1 + 0.16 * sin(3 * phi + PH[7]) + 0.08 * sin(7 * phi + PH[8]))
        pts.append(surf0(a, s) + n * r * 0.35); nr.append(n); rr.append((r * 1.1, r))
    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.5, 0.7, sin(th)) * (0.7 + 0.3 * sin(40 * t + PH[9])))
        c = mix(c, MOSS, 0.55 * ss(0.5, 0.85, noise(th, 9 * t)))
        return mix(BARK_D, c, ss(0.0, 0.12, co.z))
    ptube(b, pts, nr, rr, 'mouth', col, n=8, k=44, capk=0.5)
    for i, phi in enumerate((18, 52, 93, 131, 163, 205, -22)):
        a, s = lip_pt(phi * D, 1.07)
        n = nrm(a, s)
        gem(b, surf0(a, s) + n * 0.13, n, 0.075 if i % 2 == 0 else 0.055, 'mouth', i)
    for sg, ln in ((-1, 0.24), (1, 0.19)):                    # the fangs at the feet of the lip
        a = AM + sg * WA * 0.88
        base = surf0(a, 0.0) + Z * 0.07 + rad(a) * 0.02
        spine(b, base, rad(a + sg * 0.5) + Z * 0.12, ln, 0.062, 'mouth', bendv=-Z * 0.22)

def build_plates(b):
    """The carapace: rows of shields pointing downhill, each upper one with a spine near its upper end."""
    rp = random.Random(5).uniform                             # its own generator: the dry layout run must match
    for bone_, A, s, w, h, turn, tone, ln, row in PLATES:
        c, N, Dn = on(A, s), nrm(A * D, s), down(A, s)
        T = N.cross(Dn).normalized()
        Dn = Dn * cos(turn) - T * sin(turn)
        at = plate_at(b, bone_, c, N, Dn, w, h, tone)
        if ln:
            base = at(rp(-0.12, 0.12), -0.30, 0.02 + 0.12 * w)
            d = (N * 0.6 + Z * 0.75 + LEAN * 0.12 + V((rp(-0.12, 0.12), rp(-0.12, 0.12), 0))).normalized()
            r = ln * 0.105 + 0.022
            if row < 2:
                SPIKES.append(('spk%d' % len(SPIKES), base, d, ln, r))
            else:
                SMALL.append(('sp%d' % sec6(A), base, d, ln, r))
    top = surf0(0, 1.0)                                       # the cap plate with the tallest spine
    at = plate_at(b, 'pl4', top + Z * 0.02, Z, V((0.3, -1, 0)), 0.27, 0.27, 0.4, lift=0.03)
    SPIKES.append(('spk%d' % len(SPIKES), at(0, -0.2, 0.08), (Z + LEAN * 0.30).normalized(), 0.74, 0.098))

def build_spines(b):
    for name, base, d, ln, r in SPIKES:
        spine(b, base, d, ln, r, name, n=7, k=8)
    for name, base, d, ln, r in SMALL:
        spine(b, base, d, ln, r, name, n=5, k=6)

def build_heads(b):
    """The two serpent-head plates over the mouth: big thick shields with a glowing green eye and a spine."""
    for i, (A, s, w, h, turn) in enumerate(HEADS):
        c, N, Dn = on(A, s, 0.045), nrm(A * D, s), down(A, s)
        T = N.cross(Dn).normalized()
        Dn = Dn * cos(turn) - T * sin(turn)
        name = 'head%d' % i
        at = plate_at(b, name, c, N, Dn, w, h, 0.25 + 0.3 * i, ridge=0.42, lift=0.03, tip=0.07)
        T = N.cross(Dn).normalized()
        sg = 1 if T.dot(V((-1, -0.4, 0))) > 0 else -1          # the eye is on the facet toward the picture's left front
        rl = 0.038 + 0.42 * w
        e = at(sg * 0.42, 0.05, rl * 0.58 + 0.03)
        fn = (N + T * sg * rl / w * 0.9).normalized()
        slant = (Dn * 0.75 - T * sg * 0.66).normalized()
        b.blob(e - fn * 0.012, slant * 0.085, 0.05, 0.03, name, CH_DD, up=fn, n=8, k=6, mat=CHITIN)
        def col(t, th, co):
            core = sin(pi * t) * max(0.0, sin(th))
            return mix(mix(SAC_D, SAC_M, ss(0.1, 0.55, core)), SAC_L, ss(0.6, 1.0, core))
        b.blob(e + fn * 0.008, slant * 0.058, 0.032, 0.026, 'eye%d' % i, col, up=fn, n=8, k=6, mat=SACM)
        spine(b, at(0, -0.42, rl * 0.7), (N * 0.5 + Z * 0.8 + LEAN * 0.3).normalized(), 0.30 - 0.04 * i, 0.055, name)

def build_sacs(b):
    for i, (A, s, R) in enumerate(SACS):
        n = nrm(A * D, s)
        sac(b, on(A, s, R * 0.15), n, R, 'sac%d' % i, i)
    # the pod: a woody bulge with green cells
    A, s, R = POD
    n, c = nrm(A * D, s), on(A, s, R * 0.25)
    ax = Z.cross(n).normalized()
    up = n.cross(ax)
    b.blob(c, up * R * 1.15, R, R * 0.72, 'pod',
           lambda t, th, co: mix(BARK_D, mix(MOSS, BARK, 0.5 + 0.5 * sin(6 * th + 9 * t)), 0.4 + 0.5 * ss(-0.2, 0.8, sin(th))), up=n, n=12, k=8)
    for j, (u, v, r) in enumerate(((0.0, 0.12, 0.34), (-0.52, 0.30, 0.25), (0.50, 0.42, 0.24), (-0.38, -0.36, 0.26), (0.36, -0.30, 0.28),
                                   (0.0, 0.72, 0.20), (0.02, -0.74, 0.19))):
        k = sqrt(max(0.0, 1 - (u * u + (v / 1.15) ** 2)))
        cc = c + ax * u * R + up * v * R + n * R * 0.70 * k
        nn = (n * (0.4 + k) + ax * u * 0.7 + up * v * 0.6).normalized()
        sac(b, cc - nn * r * R * 0.2, nn, r * R, 'pod', j, socket=False, k=6, nn=8)

def build_stalks(b):
    """Lantern sacs hanging from curled stalks."""
    for i, st in enumerate(STALKS):
        A, s = st['base']
        base, n = on(A, s), nrm(A * D, s)
        pts = [base - n * 0.06, base + n * 0.16 + Z * 0.14] + [AP(*p) for p in st['pts']]
        rr = [0.062, 0.056, 0.05, 0.042, 0.03]
        b.tube(pts, rr, 'stalk%d' % i, lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.6 * ss(0.3, 0.9, sin(14 * t + i))), ss(-0.3, 0.7, sin(th))),
               n=6, k=14, capk=0.8, mod=lambda t, th: 1 + 0.08 * sin(19 * t + i))
        R = st['R']
        e = AP(*st['pts'][-1])
        def col(t, th, co, i=i):
            rib = ss(0.55, 0.9, abs(sin(2.5 * th + i)))
            c = mix(mix(SAC_D, SAC_M, ss(0.1, 0.6, sin(pi * t))), SAC_L, 0.75 * ss(0.5, 1.0, sin(pi * t)) * (1 - rib))
            return mix(c, mix(SAC_D, BARK_D, 0.5), 0.8 * rib * ss(1.0, 0.5, t))
        b.blob(e - Z * R * 0.95, -Z * R * 1.2, R, R, 'lant%d' % i, col, up=V((1, 0, 0)), n=10, k=8, mat=SACM)
        tip = e - Z * R * 2.1
        b.tube([tip + Z * 0.02, tip - Z * 0.07 + V((0.012, 0, 0)), tip - Z * 0.14], [0.022, 0.011, 0.017], 'lant%d' % i,
               lambda t, th, co: mix(SLIME_D, SLIME_L, t), n=5, k=5, capk=0.8, mat=SLIMEM)

def build_limb(b):
    """The plated limb at the front left: a thick bough from the mound to the ground, four overlapping shields, claws."""
    out = rad(-116 * D)
    def fr(t):
        p = cr(LIMB, 21)[int(round(t * 20))]
        q = cr(LIMB, 21)[min(20, int(round(t * 20)) + 1)] - cr(LIMB, 21)[max(0, int(round(t * 20)) - 1)]
        tg = q.normalized()
        n = (out + Z * 0.5 - tg * (out + Z * 0.5).dot(tg)).normalized()
        return p, tg, n
    pts = cr(LIMB, 9)
    nr = [fr(i / 8)[2] for i in range(9)]
    ptube(b, pts, nr, [(0.19 - 0.05 * i / 8, 0.14 - 0.03 * i / 8) for i in range(9)], 'limb',
          lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.5 * ss(0.4, 0.9, noise(th, 5 * t))), ss(-0.6, 0.6, sin(th))), n=9, capk=0.6,
          mod=lambda t, th: 1 + 0.06 * sin(3 * th + 13 * t))
    for i, t in enumerate((0.22, 0.44, 0.65, 0.85)):
        p, tg, n = fr(t)
        plate_at(b, 'limb', p + n * (0.125 - 0.02 * t), n, tg, 0.235 - 0.045 * t, 0.19 - 0.02 * t, (0.2, 0.9, 0.5, 0.75)[i], ridge=0.26, lift=0.02, tip=0.05)
    foot = LIMB[-1]
    side = Z.cross(out)
    for u, ln in ((-0.16, 0.22), (0.0, 0.18), (0.15, 0.24)):
        base = foot + side * u + out * 0.02 - Z * 0.02
        spine(b, base, out * 0.55 + side * u * 3.5 - Z * 0.12, ln, 0.066, 'limb', bendv=-Z * 0.12 + side * u * 0.5)
    # the short plated stub beside it
    p0, p1, p2 = on(-84, 0.16, -0.06), AP(1.36, -83, 0.24), AP(1.46, -82, 0.05)
    b.tube([p0, p1, p2], [0.11, 0.105, 0.07], 'stub', lambda t, th, co: mix(BARK_DD, mix(BARK_D, BARK, 0.5 + 0.5 * sin(5 * th)), ss(-0.4, 0.7, sin(th))),
           n=8, k=7, capk=0.8)
    o2 = rad(-83 * D)
    tg = (p2 - p0).normalized()
    n = (o2 * 0.5 + Z - tg * (o2 * 0.5 + Z).dot(tg)).normalized()
    plate_at(b, 'stub', p1 + n * 0.10 - tg * 0.02, n, tg, 0.14, 0.15, 0.35, ridge=0.3, lift=0.015)
    for k_, u in enumerate((-0.07, 0.03)):
        gem(b, p1 + tg * 0.17 + n * 0.085 + tg.cross(n) * u, n, 0.036, 'stub', k_)

def build_stump(b):
    """The broken pipe: a hollow woody stump that leaks slime onto the low sac and into the puddle on the ground."""
    d = STUMP_DIR
    def col(t, th, co):
        c = mix(BARK_D, mix(BARK, BARK_L, 0.5 + 0.5 * sin(5 * th)), ss(-0.4, 0.7, sin(th)))
        return mix(c, BARK_L, 0.5 * ss(0.85, 1.0, t))
    b.tube([STUMP_B, STUMP_B + d * 0.12, STUMP_B + d * 0.27, STUMP_TIP], [0.115, 0.095, 0.092, 0.112], 'stump', col, n=8, k=8, caps=(True, False),
           mod=lambda t, th: 1 + 0.07 * sin(4 * th + 6 * t))
    b.blob(STUMP_TIP - d * 0.03, d.orthogonal().normalized() * 0.09, 0.09, 0.03, 'stump', BARK_DD, up=d, n=8, k=4)        # the dark bore
    sacA, sacS, sacR = SACS[2]
    top = on(sacA, sacS, sacR * 1.15)
    lipp = STUMP_TIP - Z * 0.075 - d * 0.01
    cs = lambda t, th, co: mix(SLIME_D, SLIME_L, 0.35 + 0.65 * ss(-0.5, 0.9, sin(th + 1.0)))
    b.tube([lipp + Z * 0.05 - d * 0.03, lipp, lipp.lerp(top, 0.45) + d * 0.045, top.lerp(lipp, 0.12) + d * 0.01, top - Z * 0.02],
           [0.05, 0.042, 0.021, 0.019, 0.045], 'slime', cs, n=6, k=10, capk=0.6, mat=SLIMEM)
    o = rad(sacA * D)
    low = on(sacA, sacS, sacR * 0.5) + o * sacR * 0.75 - Z * sacR * 0.5
    b.tube([low + Z * 0.05, low.lerp(PUDDLE, 0.6) + Z * 0.035, PUDDLE + Z * 0.012], [0.04, 0.022, 0.035], 'puddle', cs, n=6, k=6, capk=0.6, mat=SLIMEM)
    b.blob(PUDDLE + Z * 0.008, o * 0.15 + tng(sacA * D) * 0.05, 0.115, 0.014, 'puddle',
           lambda t, th, co: mix(SLIME_D, SLIME_L, sin(pi * t) * (0.5 + 0.5 * sin(th))), up=Z, n=10, k=7, mat=SLIMEM)
    for i, (A, s, r) in enumerate(GEMS):
        gem(b, on(A, s, 0.03 if i < 2 else 0.012), nrm(A * D, s), r, 'gem%d' % i, i)

def build_roots(b):
    rng = random.Random(77)
    lim = lambda A: 1.47 * sq(A * D)
    mouth = lambda A: abs(adiff(A * D, AM)) < 29 * D
    N = 22
    for i in range(N):                                        # ground roots radiating from the foot
        A = i * 360 / N + rng.uniform(-5, 5)
        if mouth(A):
            continue
        way = rng.choice((-1, 1))
        r0 = rng.uniform(0.075, 0.125)
        a2, a3 = A + way * rng.uniform(2, 8), A + way * rng.uniform(4, 16)
        if mouth(a3):
            a2, a3 = A - way * 4, A - way * 10
        tip = min(lim(a3), Ro(A * D) + rng.uniform(0.25, 0.55))
        root(b, [('s', A, 0.13), ('s', A + way * 1.5, 0.04), ('g', a2, Ro(A * D) + 0.10), ('g', (a2 + a3) / 2, (Ro(A * D) + 0.1 + tip) / 2), ('g', a3, tip)],
             r0, 'gr%d' % sector(A), rng.random())
        if rng.random() < 0.5:                                # a fork
            f = -way * rng.uniform(10, 20)
            if not mouth(A + f):
                tip2 = min(lim(A + f), Ro(A * D) + rng.uniform(0.2, 0.45))
                root(b, [('g', A, Ro(A * D) + 0.03), ('g', A + f * 0.5, (Ro(A * D) + tip2) / 2 + 0.03), ('g', A + f, tip2)], r0 * 0.68, 'gr%d' % sector(A), rng.random(), n=6)
    # thick roots climbing down the open front left and beside the mouth, a few at the back
    for A, top, r0, way in ((-79, 0.34, 0.115, -1), (-174, 0.44, 0.13, 1), (-122, 0.58, 0.11, -1), (-104, 0.22, 0.10, 1), (-154, 0.30, 0.10, -1),
                            (-89, 0.24, 0.095, -1), (-20, 0.24, 0.11, 1), (215, 0.40, 0.12, -1), (95, 0.14, 0.10, 1), (30, 0.14, 0.10, -1)):
        ctrl, a = [], A
        for s in (top, top * 0.66, top * 0.33, 0.04):
            ctrl.append(('s', a, s))
            a += way * rng.uniform(2, 7)
        tip = min(lim(a + way * 6), Ro(a * D) + rng.uniform(0.25, 0.5))
        ctrl += [('g', a, Ro(a * D) + 0.08), ('g', a + way * rng.uniform(0, 6), (Ro(a * D) + tip) / 2), ('g', a + way * rng.uniform(2, 10), tip)]
        root(b, ctrl, r0, 'rt%d' % sector(A), rng.random(), n=8)
    # horn spikes lying at the foot of the plated flank, and hooks on it
    for A, ln, r in ((150, 0.30, 0.085), (165, 0.36, 0.10), (181, 0.32, 0.095), (197, 0.27, 0.08), (118, 0.24, 0.075), (78, 0.26, 0.08), (38, 0.22, 0.07), (8, 0.24, 0.075)):
        base = AP(Ro(A * D) - 0.10, A, 0.10)
        spine(b, base, rad((A + rng.uniform(-12, 12)) * D) + Z * 0.12, ln, r, 'gr%d' % sector(A), bendv=Z * 0.10)
    for A, s, ln in ((171, 0.33, 0.30), (128, 0.30, 0.24), (52, 0.30, 0.22)):
        n_ = nrm(A * D, s)
        spine(b, on(A, s, 0.0), n_ * 0.9 + Z * 0.45, ln, 0.06, 'pl%d' % sec6(A), bendv=Z * 0.3)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((clamp(w.x, -LIM, LIM), clamp(w.y, -LIM, LIM), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_body(b)
    build_mouth(b)
    build_plates(b)
    build_spines(b)
    build_heads(b)
    build_sacs(b)
    build_stalks(b)
    build_limb(b)
    build_stump(b)
    build_roots(b)

# The spines' bones depend on the plates' random layout: lay the plates out once without a mesh to declare them.
class _Dry:
    """Stands in for the Builder while the layout is computed: takes every call and builds nothing."""
    def __init__(self): self.charts = []
    def vert(self, *a): return None
    def face(self, *a):
        class F: smooth = False
        self.charts[-1][2].append(F())
    def tube(self, *a, **k): pass
    def blob(self, *a, **k): pass

build_plates(_Dry())
SPIKE_AX = []
for name, base, d, ln, r in SPIKES:
    abone(name, base - d * 0.08, base + d * 0.12, 'body')
    ax = d.cross(Z)
    SPIKE_AX.append((TURN @ (ax.normalized() if ax.length > 1e-3 else V((1, 0, 0)))).normalized())
NSPK = len(SPIKES)
del SPIKES[:], SMALL[:]

# ------------------------------------------------------------------ clips
GRN, RTN = ['gr%d' % i for i in range(8)], ['rt%d' % i for i in range(8)]
PLN, SPN = ['pl%d' % i for i in range(6)], ['sp%d' % i for i in range(6)]
SPKN = ['spk%d' % i for i in range(NSPK)]
SACN = ['sac%d' % i for i in range(len(SACS))]
GEMN = ['gem%d' % i for i in range(len(GEMS))]
STN, LAN = ['stalk0', 'stalk1'], ['lant0', 'lant1']
MISC = ['body', 'mouth', 'head0', 'head1', 'eye0', 'eye1', 'pod', 'limb', 'stub', 'stump', 'slime', 'puddle']
SCALED = MISC + GRN + RTN + PLN + SPN + SPKN + SACN + GEMN + STN + LAN
MOVED = PLN + SPKN + STN + ['head0', 'head1', 'limb']
OFF = (0.01, 0.01, 0.01)
PL_ORDER = {5: 0, 4: 1, 0: 2, 3: 3, 1: 4, 2: 5}      # the carapace grows from the heads at the front to the back

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def arot(ax, a): return Matrix.Rotation(a, 4, ax)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.004 * br, 1 + 0.02 * br, 1 + 0.004 * br)                   # the mound breathes
    for i, n in enumerate(SPKN):                                                   # the spines bristle in a travelling wave
        fk[n] = (arot(SPIKE_AX[i], 0.045 * sin(w - 0.55 * i) + 0.02 * sin(2 * w + 1.3 * i)), (0, 0, 0))
    for i, n in enumerate(SPN):
        sc[n] = uni(1 + 0.012 * sin(w + 1.1 * i))
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin(w + 2.1 * i))
    sc['pod'] = uni(1 + 0.035 * sin(w + 0.6))
    for i, n in enumerate(LAN):
        sc[n] = uni(1 + 0.08 * sin(w + 1.7 * i + 1.0))
    for i, n in enumerate(STN):
        fk[n] = (Rz(0.035 * sin(w + 2.0 * i)) @ Rx(0.02 * sin(w + 0.8 + i)), (0, 0, 0))
    ey = 1 + 0.2 * max(0.0, sin(w - 1.0)) ** 2                                      # the eyes flare
    sc['eye0'], sc['eye1'] = uni(ey), uni(1 + 0.2 * max(0.0, sin(w - 1.6)) ** 2)
    for i, n in enumerate(('head0', 'head1')):
        fk[n] = (Rz(0.012 * sin(w - 0.7 * i)), (0, 0, 0))
    sc['mouth'] = uni(1 + 0.014 * sin(w + 1.2))
    fk['limb'] = (Rz(0.012 * sin(w + 0.5)), (0, 0, 0))
    sc['slime'] = 1 + 0.06 * sin(w + 0.4)
    sc['puddle'] = uni(1 + 0.04 * sin(w + 2.0))
    for i, n in enumerate(GEMN):
        sc[n] = uni(1 + 0.05 * sin(w + 1.9 * i))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def gs(f, t0, dur, lo=0.02, over=1.07):
    return OFF if f < t0 else uni(grow(f, t0, dur, lo, over))

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(GRN):                                                    # ground roots creep out first
        sc[n] = uni(grow(f, 0.8 * ((k * 3) % 8), 14, 0.02, 1.03))
    xy = curve([(0, 0.72, 's'), (26, 1.02, 's'), (34, 1.0, 's')], f)               # the bud swells into the mound
    sc['body'] = (xy, curve([(3, 0.10, 's'), (28, 1.07, 's'), (36, 1.0, 's')], f), xy)
    sc['mouth'] = gs(f, 6, 14, 0.2)
    for k, n in enumerate(RTN):
        sc[n] = gs(f, 14 + 1.2 * ((k * 5) % 8), 14, 0.02, 1.03)
    for k, n in enumerate(SACN):                                                   # the sacs swell early
        sc[n] = gs(f, 18 + 1.6 * ((k * 3) % len(SACN)), 10, 0.05, 1.15)
    sc['pod'] = gs(f, 20, 12, 0.05, 1.1)
    sc['limb'] = gs(f, 25, 14, 0.05, 1.04)
    fk['limb'] = (Rz(curve([(25, -0.35, 's'), (40, 0.0, 'o')], f)), (0, 0, 0))
    sc['stub'], sc['stump'] = gs(f, 29, 11), gs(f, 33, 10)
    for k, n in enumerate(('head0', 'head1')):                                     # the heads push out over the mouth
        t0 = 29 + 4 * k
        sc[n] = gs(f, t0, 12, 0.3, 1.05)
        d = TURN @ rad(HEADS[k][0] * D)
        fk[n] = (I4, tuple(d * curve([(t0, -0.25, 's'), (t0 + 10, 0.015, 'o'), (t0 + 12, 0.0, 's')], f)))
    for k, n in enumerate(PLN):                                                    # the plates slide out, front to back
        t0 = 34 + 2.6 * PL_ORDER[k]
        sc[n] = gs(f, t0, 12, 0.5, 1.03)
        d = TURN @ rad((60 * k + 30) * D)
        fk[n] = (I4, tuple(d * curve([(t0, -0.24, 's'), (t0 + 10, 0.012, 'o'), (t0 + 12, 0.0, 's')], f)))
    for k, n in enumerate(STN):
        sc[n] = gs(f, 42 + 3 * k, 12)
        fk[n] = (Rz(curve([(42 + 3 * k, 0.5, 's'), (58 + 3 * k, 0.0, 'o')], f)), (0, 0, 0))
        sc[LAN[k]] = gs(f, 52 + 3 * k, 8, 0.05, 1.2)
    for k in range(2):                                                             # the eyes light
        sc['eye%d' % k] = OFF if f < 48 + 3 * k else uni(curve([(48 + 3 * k, 0.03, 's'), (52 + 3 * k, 1.4, 'o'), (56 + 3 * k, 1.0, 's')], f))
    for k, n in enumerate(SPN):                                                    # the spines sprout last
        sc[n] = gs(f, 50 + 1.5 * PL_ORDER[k], 10, 0.3, 1.05)
        d = TURN @ rad((60 * k + 30) * D)
        fk_off = curve([(50 + 1.5 * PL_ORDER[k], -0.2, 's'), (60 + 1.5 * PL_ORDER[k], 0.0, 'o')], f)
        sc[n] = OFF if f < 50 + 1.5 * PL_ORDER[k] else sc[n]
    for k, n in enumerate(SPKN):
        t0 = 52 + 13.0 * ((k * 5) % NSPK) / NSPK
        sc[n] = gs(f, t0, 7, 0.03, 1.12)
    for k, n in enumerate(GEMN):
        sc[n] = gs(f, 56 + 1.5 * k, 7, 0.05, 1.15)
    sc['slime'] = OFF if f < 60 else (lambda s: (1.0, s, 1.0))(curve([(60, 0.03, 's'), (67, 1.0, 'i')], f))
    sc['puddle'] = gs(f, 65, 6, 0.05, 1.0)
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

CHITIN_DARKEN = 0.68
buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The chitin plates are dark: deep teal-green and dark violet, almost black in the gaps; they must stay as dark as rendered, never pale, grey or blue-white. '
        'The glowing amber inside of the cave, the round green sacs, the green eyes, the amber gems and the slime glow exactly as rendered: keep their shapes '
        'and colours and paint nothing over them. Keep every plate, spine, root, sac and the cave mouth exactly where the render shows it and add no parts: '
        'no extra plates, sacs, eyes, spines or openings.')
UNIT = dict(
    slug='spine_den_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spine_den_dome_idle.png',
    describe='a living thorn den of an insect-and-forest swarm: a low lumpy mound under a carapace of overlapping dark teal-green and violet chitin shield plates in rows, with many curved ivory bone spines standing on the upper plates; at one side a big cave mouth glowing amber inside, framed by a fleshy woody lip with amber gems and two fangs, and two serpent-head plates with glowing green eyes above it; on the open side round glowing green sacs in woody sockets, a pod of green cells, a limb armoured with chitin plates ending in claws, a broken woody pipe leaking green slime, lantern sacs on curled stalks, and thick mossy roots sprawling over the ground',
    paint_style='hand-painted organic fantasy creature-hive look: dark teal-green chitin plates with violet-brown shading, a faint sheen and thin worn tan edges, deep black-green shadow between the plates; ivory bone spines with fine cracks and brown bases; dark brown bark with deep grain, olive moss, fine rootlets and stretched yellow-green slime webs between the roots; pink-brown flesh on the cave lip. Rich dark saturated colours and strong contrast. Matte wood and moss, wet gloss only on slime. Nothing metallic, nothing mechanical, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
