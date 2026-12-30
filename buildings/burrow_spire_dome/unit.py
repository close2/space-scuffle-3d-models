"""Burrow Spire Dome (sylvan_swarm, footprint 3 x 3 cells = 3 x 3 m, about 1.9 m tall with its spikes): a lumpy dome
like a huge half-buried snail shell in which burrowing ambush creatures mature. A coiled brown shell spiral bulges
out of one flank, a burrow mouth with a glowing amber tunnel opens at the front under an arch of chitin plates with
bone claws at its feet, a leathery brown hood with bone spikes and glowing green sacs overhangs the mouth, dark
iridescent chitin slabs armour the top and back, thorny vines and clusters of green sacs lie round the foot.
Run: ../../kit/unit.sh buildings/burrow_spire_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Everything is modelled in the artwork's frame (mouth toward +x, angles in degrees from
there) and turned -33 degrees about the vertical by the builder, so that the game camera sees the mouth at the lower
right and the spiral facing it at the left, as the artwork does. The flanks differ, hence the added 'left' paint view.
Idle: the dome breathes, the hood heaves, the mouth arch flexes, sacs pulse, spikes twitch, vines sway.
Construct: a low earthy mound with the burrow glowing in it swells into the dome, vines creep out, the shell spiral
coils out of the flank, the arch plates and claws push out round the mouth, the hood grows over it, the chitin slabs
slide out, the sacs swell and light, the spikes grow last."""
import sys, os, random
from math import exp, hypot
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials (darker than a first guess)
SH = L(0.42, 0.27, 0.14); SH_L = L(0.56, 0.40, 0.23); SH_D = L(0.19, 0.11, 0.06)          # the shell and the dome
EARTH = L(0.13, 0.10, 0.07)
HD = L(0.40, 0.25, 0.17); HD_L = L(0.54, 0.38, 0.27); HD_D = L(0.20, 0.11, 0.09)          # the leathery hood
VINE = L(0.30, 0.27, 0.12); VINE_L = L(0.42, 0.40, 0.18); VINE_D = L(0.12, 0.10, 0.05)
CH = L(0.17, 0.11, 0.19); CH_D = L(0.07, 0.06, 0.10); CH_TEAL = L(0.07, 0.23, 0.23); CH_RIM = L(0.40, 0.21, 0.09)
CH_OR = L(0.44, 0.22, 0.07)
HORN = L(0.64, 0.54, 0.36); HORN_L = L(0.78, 0.70, 0.50); HORN_D = L(0.28, 0.18, 0.11)
ROCK = L(0.25, 0.22, 0.18); ROCK_D = L(0.11, 0.09, 0.07)
SAC_D = L(0.03, 0.20, 0.04); SAC_M = L(0.18, 0.62, 0.12); SAC_L = L(0.66, 0.96, 0.36)
AMB_D = L(0.20, 0.07, 0.03); AMB_M = L(0.80, 0.40, 0.05); AMB_L = L(1.0, 0.74, 0.20)
WOOD, CHITIN, HORNM, SAC, GLOW = range(5)
MATS = [
    dict(name='Wood', rough=0.92, coat=0.0),
    dict(name='Chitin', rough=0.75, coat=0.0),
    dict(name='Horn', rough=0.65, coat=0.05),
    dict(name='Sac', emit=0.32, rough=0.18, coat=1.0, paint=False),      # tones from vertex colours
    dict(name='Glow', emit=0.5, rough=0.6, coat=0.0, paint=False),      # the lit burrow
]
D = pi / 180
TA = -33 * D
TURN = Rz(TA)                          # artwork frame -> world
LIM = 1.5                              # half the footprint
H = 1.70                               # the dome's height without spikes
RNG = random.Random(73)
U = RNG.uniform
PH = [random.Random(5).uniform(0, 2 * pi) for _ in range(12)]

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def AP(r, A, z): return P(r, A * D, z)
def adiff(a, b): return (a - b + 180) % 360 - 180

def sq(a):
    """How far the footprint square reaches at artwork angle a, relative to its half width (1 .. 1.41)."""
    w = a + TA
    return 1 / max(abs(cos(w)), abs(sin(w)))

# ------------------------------------------------------------------ the dome's surface
def RB(a):
    da = (a + pi) % (2 * pi) - pi
    return 1.33 * sq(a) ** 0.5 + 0.03 * sin(3 * a + PH[5]) + 0.02 * sin(5 * a + PH[6]) + 0.07 * exp(-(da / 0.5) ** 2)

def surf(a, s):
    """The point of the dome's surface at artwork angle a (radians) and s = 0 (ground) .. 1 (crown)."""
    s = max(0.0, min(1.0, s))
    u = s * pi / 2
    r = RB(a) * cos(u) ** 0.55
    z = H * (1 + 0.035 * sin(2 * a + PH[0])) * sin(u) ** 0.85
    d = (0.035 * sin(3 * a + PH[1]) * sin(4 * s + PH[2]) + 0.02 * sin(7 * a + PH[3]) * sin(9 * s + PH[4])) * ss(0.0, 0.15, s) * ss(1.0, 0.85, s)
    return P(max(r + d, 0.03), a, z + 0.5 * d)

def nrm(a, s):
    e = 2e-3
    return (surf(a + e, s) - surf(a - e, s)).cross(surf(a, min(s + e, 0.99)) - surf(a, max(s - e, 0))).normalized()

# the hood: a thick leathery saddle over the mouth, an offset on top of the dome
HA, HW, HTOP = 8, 64, 0.95

def hood_edge(da):
    """s of the hood's lower edge: a brow over the mouth, flaps hanging down beside it."""
    x = abs(da)
    return 0.47 - 0.19 * ss(20, 40, x) + 0.30 * ss(44, HW, x) + 0.045 * cos(da * D * 8 + 0.6)

def hood_side(da):
    return ss(HW, HW - 16, abs(da))

def hood_off(A, s):
    da = adiff(A, HA)
    if abs(da) >= HW:
        return 0.0
    sb = hood_edge(da)
    if s <= sb or s >= HTOP:
        return 0.0
    v = (s - sb) / (HTOP - sb)
    return (0.05 + 0.11 * (1 - v) ** 0.7) * ss(1.0, 0.82, v) * hood_side(da) * (1 + 0.22 * sin(5 * A * D + 17 * s + PH[7]))

def on(A, s, off=0.0):
    """A point `off` above the dome's skin (the hood where it lies) at artwork angle A (degrees)."""
    return surf(A * D, s) + nrm(A * D, s) * (hood_off(A, s) + off)

def front(y, z):
    """x of the dome's surface at the given y and z near the mouth."""
    x = 1.2
    u = asin(min(1.0, max(z, 0.0) / H) ** (1 / 0.85))
    for _ in range(6):
        x = sqrt(max(RB(atan2(y, x)) ** 2 * cos(u) ** 1.1 - y * y, 0.04))
    return x

# the mouth: an arch on the dome's front
MW, MH = 0.52, 0.76                     # half width and height of the opening

def arch(ph, k=1.0, fwd=0.0, dw=0.0):
    """A point on the arch round the mouth, ph = 0 (right foot, +y) .. pi (left foot); dw widens it."""
    y, z = (MW + 0.08 + dw) * cos(ph) * k, (MH + 0.08 + dw) * sin(ph) * k
    return V((front(y, z) + fwd, y, z))

def in_mouth(co):
    return co.x > 0.5 and (co.y / (MW + 0.02)) ** 2 + (co.z / (MH + 0.02)) ** 2 < 1

# the shell spiral on the flank that faces the game camera
SC = AP(1.13, -66, 0.73)
SAX = V((cos(-56 * D), sin(-56 * D), 0.10)).normalized()
SE1 = Z.cross(SAX).normalized()
SE2 = SAX.cross(SE1)
RHO1, GROW, TURNS, CTUBE = 0.55, 1.85, 3.2, 0.32

def spiral(i, m):
    """Centre and radius of the coiled tube at step i of m: from the middle outward, clockwise for the viewer, then
    diving into the dome."""
    th = (TURNS + 0.22) * 2 * pi * i / (m - 1)
    over = max(0.0, th / (2 * pi) - TURNS)
    rho = RHO1 * GROW ** (min(th / (2 * pi), TURNS) - TURNS) * (1 - 0.6 * over)
    psi = 55 * D - (th - TURNS * 2 * pi)
    ax = 0.34 * (1 - rho / RHO1) - 1.1 * over
    return SC + (SE1 * cos(psi) + SE2 * sin(psi)) * rho + SAX * ax, CTUBE * rho * (1 + 0.07 * sin(9 * th))

# ------------------------------------------------------------------ where things sit (artwork angles in degrees)
# chitin slabs on the dome: (angle, s of the upper end, s of the lower end, half width, group)
PLATES = []
for i, A in enumerate(range(82, 310, 27)):
    PLATES.append((A + U(-4, 4), 0.67 + U(-0.02, 0.02), (0.56 if 250 < A else 0.40) + U(-0.02, 0.02), 0.31 + U(-0.02, 0.03), min(3, (A - 75) // 55)))
for A in range(92, 310, 33):
    PLATES.append((A + U(-5, 5), 0.885 + U(-0.01, 0.02), 0.63 + U(-0.02, 0.02), 0.255 + U(-0.02, 0.03), min(3, (A - 75) // 55)))
for A in (115, 175, 235, 290):
    PLATES.append((A + U(-5, 5), 0.975, 0.85, 0.19, min(3, (A - 75) // 55)))
NPG = 4
# big bone spikes: (angle, s, length, radius, lean toward +x)
SPIKES = [(-50, 0.50, 0.34, 0.095, 0.3), (-48, 0.67, 0.42, 0.11, 0.3), (-40, 0.82, 0.48, 0.12, 0.3), (-84, 0.84, 0.42, 0.105, 0.3),
          (-118, 0.76, 0.34, 0.09, 0.2), (-2, 0.70, 0.40, 0.105, 0.25), (60, 0.62, 0.32, 0.09, 0.1), (178, 0.90, 0.38, 0.10, 0.3),
          (128, 0.72, 0.34, 0.09, -0.1), (212, 0.74, 0.36, 0.095, 0.0), (95, 0.87, 0.32, 0.09, 0.2), (160, 0.55, 0.28, 0.08, -0.2)]
# small spikes: (angle, s, length, bone)
SMALL = [(-18, 0.47, 0.15, 'hood'), (-34, 0.36, 0.14, 'hood'), (-22, 0.60, 0.13, 'hood'), (6, 0.50, 0.14, 'hood'), (34, 0.48, 0.15, 'hood'),
         (50, 0.36, 0.13, 'hood'), (-30, 0.74, 0.13, 'hood'), (14, 0.86, 0.14, 'hood'), (42, 0.76, 0.13, 'hood'), (60, 0.82, 0.13, 'hood'),
         (20, 0.42, 0.12, 'hood')]
for A, s0, s1, w, g in PLATES[:15:2]:
    SMALL.append((A + U(-8, 8), (s0 + s1) / 2 + U(-0.03, 0.05), U(0.10, 0.14), 'pl%d' % g))
# sacs on the dome and hood: (angle, s, radius)
SACS = [(-26, 0.63, 0.10), (-16, 0.57, 0.055), (-33, 0.55, 0.05), (-20, 0.70, 0.04), (-10, 0.66, 0.035),
        (30, 0.64, 0.11), (42, 0.58, 0.07), (22, 0.57, 0.05), (44, 0.69, 0.04), (36, 0.50, 0.05),
        (58, 0.16, 0.12), (70, 0.10, 0.09), (64, 0.27, 0.065), (50, 0.08, 0.06),
        (118, 0.12, 0.09), (150, 0.17, 0.11), (163, 0.28, 0.06), (141, 0.30, 0.045), (205, 0.14, 0.10), (216, 0.25, 0.055),
        (232, 0.10, 0.11), (243, 0.20, 0.065), (224, 0.05, 0.06)]
# the mound of roots with sacs at the front, between the shell and the mouth
MC = AP(1.49, -35, 0.0)
MSACS = [((0.02, 0.0, 0.24), 0.12), ((0.14, 0.13, 0.13), 0.085), ((0.10, -0.17, 0.12), 0.09), ((-0.10, 0.16, 0.20), 0.05), ((0.20, -0.03, 0.10), 0.05),
         ((-0.06, -0.20, 0.20), 0.045), ((0.19, 0.22, 0.05), 0.04)]

def vines():
    """[(points, normals, thick radius, thorns)]: thorny vines, as paths on the dome ('s', angle, s, off) and near the
    ground ('g', radius, angle, height)."""
    out = [
        [('g', 1.30, -44, 0.10), ('g', 1.52, -56, 0.07), ('g', 1.56, -72, 0.05), ('g', 1.50, -90, 0.05), ('g', 1.46, -104, 0.09), ('g', 1.38, -101, 0.15)],
        [('s', -40, 0.04, 0.03), ('s', -45, 0.14, 0.07), ('s', -50, 0.24, 0.07), ('s', -44, 0.33, 0.05), ('s', -36, 0.36, 0.04)],
        [('s', -36, 0.03, 0.03), ('s', -30, 0.12, 0.10), ('s', -28, 0.22, 0.08), ('s', -31, 0.30, 0.03)],
        [('g', 1.52, 36, 0.05), ('s', 42, 0.12, 0.10), ('s', 50, 0.24, 0.09), ('s', 47, 0.35, 0.06), ('s', 40, 0.40, 0.04)],
        [('g', 1.60, 78, 0.05), ('g', 1.50, 62, 0.12), ('s', 66, 0.20, 0.13), ('s', 76, 0.30, 0.08), ('s', 84, 0.33, 0.03)],
        [('s', -122, 0.20, 0.0), ('s', -130, 0.08, 0.08), ('g', 1.46, -140, 0.07), ('g', 1.55, -150, 0.05), ('g', 1.58, -160, 0.11)],
    ]
    for A in (100, 132, 168, 196, 222):               # roots at the back: down the dome and out along the ground, curling
        way = RNG.choice((-1, 1))
        A += U(-6, 6)
        out.append([('s', A, U(0.32, 0.42), 0.0), ('s', A - way * U(5, 9), 0.24, 0.07), ('s', A + way * 2, 0.13, 0.10), ('s', A + way * 12, 0.05, 0.12),
                    ('g', 1.52 * sq((A + way * 20) * D) ** 0.7, A + way * 20, 0.06), ('g', 1.56 * sq((A + way * 31) * D) ** 0.8, A + way * 31, 0.05),
                    ('g', 1.50 * sq((A + way * 37) * D) ** 0.8, A + way * 38, 0.13)])
    res = []
    for k, path in enumerate(out):
        pts, ns = [], []
        for p in path:
            if p[0] == 's':
                pts.append(on(p[1], p[2], p[3])); ns.append(nrm(p[1] * D, p[2]))
            else:
                w = TURN @ AP(p[1], p[2], p[3])        # kept inside the footprint with room for its thickness
                pts.append(TURN.inverted() @ V((max(-1.42, min(1.42, w.x)), max(-1.42, min(1.42, w.y)), w.z)))
                ns.append((Z + rad(p[2] * D) * 0.4).normalized())
        res.append((pts, ns, U(0.05, 0.062) if k < 6 else U(0.065, 0.085), RNG.randint(2, 4)))
    return res

VINES = vines()
ROCKS = []
for c in range(4):                                     # stones and earth in the corners of the footprint
    for j in range(4):
        w = (45 + 90 * c + U(-24, 24)) * D
        if abs(adiff((w - TA) / D, 0)) > 38:           # none in front of the mouth
            ROCKS.append((w - TA, U(1.52, 1.86), U(0.10, 0.19)))

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
abone('shell', SC - SAX * 0.25, SC, 'body')
abone('arch', (0.95, 0, 0.15), (1.15, 0, 0.15), 'body')
abone('hood', on(HA, 0.6, -0.35), on(HA, 0.6, -0.15), 'body')
abone('mound', MC, MC + Z * 0.2, 'root')
for g in range(NPG):
    A = 100 + 55 * g
    abone('pl%d' % g, on(A, 0.6, -0.3), on(A, 0.6, -0.1), 'body')
for i, sp in enumerate(SPIKES):
    abone('spk%d' % i, on(sp[0], sp[1], -0.04), on(sp[0], sp[1], 0.16), 'body')
for i, (A, s, r) in enumerate(SACS):
    abone('sac%d' % i, on(A, s, -0.4 * r), on(A, s, 1.2 * r), 'body')
for i, (o, r) in enumerate(MSACS):
    abone('msac%d' % i, MC + V(o) * 0.6, MC + V(o) * 1.2, 'mound')
for i, (pts, ns, r, _) in enumerate(VINES):
    abone('vine%d' % i, pts[0] - ns[0] * 0.08, pts[0] + (pts[1] - pts[0]).normalized() * 0.2, 'body')

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def skin(b, rows, bone_, colf, mat=0, closed=True, skip=None):
    """A quad grid through rows[i][j]; colf(i, j, position). closed joins the last column to the first; skip(points of
    a quad) leaves a hole."""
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
            j1 = (j + 1) % n
            if skip and skip((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j])):
                continue
            uv = ((j / cols * W, per[i]), ((j + 1) / cols * W, per[i]), ((j + 1) / cols * W, per[i + 1]), (j / cols * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
    return vs

def lid(b, ring, bone_, color, mat=WOOD):
    """Closes the open end of a skin with a fan."""
    c = V((0, 0, 0))
    for v in ring:
        c += v.co
    c = TURN.inverted() @ (c / len(ring))             # b.vert turns it back
    b.charts.append([0.05, 0.05, []])
    pv = b.vert(c, color, bone_, 1.0)
    n = len(ring)
    for j in range(n):
        uv = ((0.02, 0.02), (0.03, 0.02), (0.025, 0.03))
        b.face((ring[j], ring[(j + 1) % n], pv), uv, mat, uv)

def ptube(b, pts, nrms, radii, bone_, color, n=10, mat=WOOD, capk=1.0, mod=None, k=None):
    """A tube with a surface normal per point instead of one `up`, so that it can coil and climb without twisting.
    radii: (across, along the normal); angle th of color/mod: sin(th) > 0 faces the normal."""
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
        co = pts[end] + tg * sgn * (c0 if end == 0 else c1)
        pv = b.vert(co, cf(t, pi / 2, co), bone_, t)
        for j in range(n):
            j1 = (j + 1) % n
            uv = (uvf(end, j), uvf(end, j + 1), ((j + 0.5) / n * circ, 0.0 if end == 0 else c0 + arc[-1] + c1))
            b.face((rings[end][j1], rings[end][j], pv) if end == 0 else (rings[end][j], rings[end][j1], pv), uv, mat, uv)

def thorn(b, base, d, ln, r, bone_, bendv=None, n=5):
    """A pale bone thorn from `base` along d, bent by bendv."""
    d = V(d).normalized()
    mid = base + d * ln * 0.5 + (bendv if bendv is not None else Z * ln * 0.08)
    b.tube([base - d * r * 0.6, mid, base + d * ln + (bendv if bendv is not None else V((0, 0, 0))) * 0.4], [r, r * 0.62, r * 0.08], bone_,
           lambda t, th, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.5, 1.0, t)), ss(0.0, 0.45, t)), n=n, k=5, capk=1.5, mat=HORNM)

def slab(b, pts, up, w, shape, thick, bone_, tone, teal, bend=-0.13, orange=0.0):
    """A thin, nearly flat, faceted chitin slab with a ridge down its middle. Dark on purpose."""
    base = mix(mix(mix(CH_D, CH, tone), CH_TEAL, teal), CH_OR, orange)
    def col(t, th, co):
        if sin(th) < -0.1:
            return CH_D
        ridge = ss(0.8, 1.0, sin(th))
        edge = max(ss(0.8, 1.0, abs(cos(th))), ss(0.36, 0.5, abs(t - 0.5)))
        c = mix(base, CH_TEAL, 0.5 * ridge * (1 - teal) * (1 - orange) * ss(0.1, 0.8, t))
        return mix(c, mix(CH_RIM, CH_D, 0.5 * orange), 0.45 * edge)
    b.tube(pts, [(w * f, thick) for f in shape], bone_, col, n=8, up=up, bend=bend, capk=0.5, mat=CHITIN,
           mod=lambda t, th: 1 + 0.9 * exp(-((th - pi / 2) / 0.3) ** 2))
    flat(b)

BLOCK = (0.70, 1.0, 1.0, 0.94, 0.66)

# ------------------------------------------------------------------ model
def build_dome(b):
    NU = 72
    sv = [0, .04, .09, .15, .21, .27, .33, .39, .45, .51, .57, .63, .69, .75, .80, .85, .89, .93, .96, .98, .995]
    rows = [[surf(2 * pi * j / NU, s) for j in range(NU)] for s in sv]
    def col(i, j, co):
        a, s = 2 * pi * j / NU, sv[i]
        g = 0.5 + 0.3 * sin(3 * a + PH[1]) * sin(4 * s + PH[2]) + 0.2 * sin(26 * a + 6 * s)
        return mix(mix(SH_D, SH, 0.25 + 0.6 * g), EARTH, ss(0.10, 0.0, s))
    vs = skin(b, rows, 'body', col, WOOD, skip=lambda q: any(in_mouth(p) for p in q))
    lid(b, vs[-1], 'body', SH_D)

def build_mouth(b):
    """The lit burrow behind the opening, the dark lip that closes the dome round it, the arch plates and the claws."""
    n = 20
    xs, ws, hs = ([None, 1.12, 1.02, 0.92, 0.82, 0.71, 0.60, 0.50, 0.40, 0.31, 0.22], [1.0, 0.99, 0.97, 0.94, 0.90, 0.84, 0.78, 0.70, 0.62, 0.52, 0.42],
                  [1.0, 0.98, 0.95, 0.90, 0.84, 0.77, 0.70, 0.62, 0.54, 0.45, 0.36])
    def pt(i, j):
        ph = 2 * pi * j / n
        y, z = MW * ws[i] * cos(ph) + 0.24 * i * i / 100, MH * hs[i] * sin(ph)
        if z < 0.02 + 0.0175 * i:                       # a floor just above the ground, rising a little into the burrow
            z = 0.02 + 0.0175 * i - 0.012 * abs(cos(ph))
        return V((front(y, z) - 0.03 if xs[i] is None else xs[i] + 0.03 * sin(3 * ph + 0.5 * i), y, z))
    rows = [[pt(i, j) for j in range(n)] for i in range(len(xs))]
    def col(i, j, co):
        d = i / (len(xs) - 1)
        swirl = 0.5 + 0.5 * sin(3 * 2 * pi * j / n + 2.1 * i + PH[8])
        c = mix(mix(AMB_D, AMB_M, ss(-0.05, 0.55, d) * (0.45 + 0.55 * swirl)), AMB_L, ss(0.45, 1.0, d) * (0.55 + 0.45 * swirl))
        return mix(c, AMB_D, 0.5 * ss(0.12, 0.0, co.z) * ss(0.5, 0.0, d))            # the floor near the door is darker
    vs = skin(b, rows, 'body', col, GLOW)
    lid(b, vs[-1], 'body', AMB_L, GLOW)
    m = 15                                             # the lip: stays with the dome, so the hole is closed from the start
    phs = [pi * i / (m - 1) for i in range(m)]
    pts = [arch(ph, fwd=-0.03) - Z * (0.08 if i in (0, m - 1) else 0) for i, ph in enumerate(phs)]
    nr = [nrm(atan2(p.y, p.x), 0.2) for p in pts]
    ptube(b, pts, nr, [(0.13, 0.065) for ph in phs], 'body',
          lambda t, th, co: mix(CH_D, SH_D, 0.5), n=8, mat=WOOD, capk=0.3)
    # inner row: orange-brown plates round the opening; the lowest on each side are the legs
    edges = [0.0, 0.17, 0.34, 0.50, 0.66, 0.83, 1.0]
    for i in range(6):
        p0, p1 = pi * (edges[i] - 0.012), pi * (edges[i + 1] + 0.012)
        pts = [arch(p0 + (p1 - p0) * j / 4, fwd=0.07) for j in range(5)]
        mid = pts[2]
        slab(b, pts, nrm(atan2(mid.y, mid.x), 0.25) + V((0.3, 0, 0)), 0.17 + U(-0.01, 0.02), BLOCK if i % 2 else BLOCK[::-1], 0.045, 'arch',
             U(0.3, 0.9), 0.0, bend=-0.10, orange=U(0.55, 0.95) if i not in (0, 5) else 0.25)
    # outer row: big dark teal plates over it, half under the hood
    edges = [0.10, 0.30, 0.50, 0.70, 0.90]
    for i in range(4):
        p0, p1 = pi * (edges[i] - 0.02), pi * (edges[i + 1] + 0.02)
        pts = [arch(p0 + (p1 - p0) * j / 4, fwd=0.05, dw=0.24) for j in range(5)]
        mid = pts[2]
        slab(b, pts, nrm(atan2(mid.y, mid.x), 0.35), 0.17 + U(-0.01, 0.02), BLOCK if i % 2 else BLOCK[::-1], 0.03, 'arch',
             U(0.2, 0.7), U(0.55, 0.9), bend=-0.10)
    for sgn in (1, -1):                                # two curved bone claws at each foot
        for k, (z0, ln, r) in enumerate(((0.30, 0.40, 0.075), (0.11, 0.30, 0.06))):
            base = arch(0.0 if sgn > 0 else pi, fwd=0.04, dw=0.06 * k) + Z * z0
            # the foot on the +y side stands at the edge of the footprint: its claws turn inward instead of forward
            tip = base + (V((ln * 0.85, 0.10, -z0 + 0.03)) if sgn < 0 else V((ln * 0.36, -0.20 - 0.08 * k, -z0 + 0.03)))
            mid = base.lerp(tip, 0.5) + (V((0.10, sgn * 0.03, 0.09)) if sgn < 0 else V((0.05, 0.02, 0.09)))
            b.tube([base - V((0.08, 0, -0.02)), base, mid, tip], [(r, r * 0.8), (r * 1.05, r * 0.85), (r * 0.72, r * 0.6), r * 0.08], 'arch',
                   lambda t, th, co: mix(HORN_D, mix(HORN, HORN_L, ss(0.4, 1.0, t)), ss(0.05, 0.5, t)), n=7, k=9, capk=1.5, mat=HORNM)

def build_shell(b):
    m = 84
    cs = [spiral(i, m) for i in range(m)]
    def col(t, th, co):
        rib = 0.5 + 0.5 * sin(t * (TURNS + 0.22) * 2 * pi * 15)
        c = mix(SH, SH_L, 0.75 * ss(0.3, 1.0, sin(th)) * (0.4 + 0.6 * rib))
        c = mix(c, SH_D, 0.75 * ss(0.72, 1.0, abs(cos(th))))                         # dark seams between the whorls
        return mix(c, SH_D, 0.3 * (1 - rib) + 0.5 * ss(0.0, -0.6, sin(th)))
    ptube(b, [c[0] for c in cs], [SAX] * m, [(c[1], c[1] * 1.05) for c in cs], 'shell', col, n=10, mat=WOOD, capk=0.8)

def build_hood(b):
    NA = 37
    As = [HA - HW + 2 * HW * j / (NA - 1) for j in range(NA)]
    vv = [0.10, 0.20, 0.31, 0.43, 0.55, 0.67, 0.79, 0.90, 1.0]
    rows = [[] for _ in range(3 + len(vv))]
    for A in As:
        da = adiff(A, HA)
        sb, sd = hood_edge(da), hood_side(da)
        rows[0].append(surf(A * D, sb + 0.07) + nrm(A * D, sb + 0.07) * -0.02)       # underside of the brow
        rows[1].append(surf(A * D, sb - 0.045) + nrm(A * D, sb - 0.045) * (0.09 * sd - 0.01))
        rows[2].append(surf(A * D, sb - 0.025) + nrm(A * D, sb - 0.025) * (0.17 * sd - 0.01))
        for i, v in enumerate(vv):
            s = sb + (HTOP - sb) * v
            rows[3 + i].append(surf(A * D, s) + nrm(A * D, s) * (hood_off(A, s) - 0.012 * (v == 1.0 or sd == 0)))
    def col(i, j, co):
        if i == 0:
            return HD_D
        v = 0.0 if i < 3 else vv[i - 3]
        g = 0.5 + 0.5 * sin(5 * As[j] * D + 17 * (0.4 + 0.5 * v) + PH[7])
        c = mix(HD_D, mix(HD, HD_L, 0.6 * g * (1 - v)), 0.3 + 0.7 * g)
        return mix(c, HD_L, 0.5 * (i in (1, 2)))                                      # a paler worn edge
    skin(b, rows, 'hood', col, WOOD, closed=False)

def build_plates(b):
    for A, s0, s1, w, g in PLATES:
        k, lift, thick = 5, 0.014, 0.024
        skew = U(-4, 4)
        pts = [on(A + skew * (0.5 - i / (k - 1)), s0 + (s1 - s0) * i / (k - 1), lift + thick * 0.7 + 0.04 * (i / (k - 1)) ** 1.5) for i in range(k)]
        slab(b, pts, nrm(A * D, (s0 + s1) / 2), w, BLOCK if RNG.random() < 0.6 else (0.62, 1.0, 0.98, 0.80, 0.42), thick, 'pl%d' % g,
             U(0.15, 0.9), U(0.0, 0.75))

def build_crown(b):
    """One broad slab straight over the crown, where the rows of slabs and the hood meet."""
    pts = [on(165, 0.86, 0.05), on(165, 0.95, 0.045), surf(0, 1.0) + Z * 0.05, on(345, 0.975, 0.04), on(345, 0.94, 0.03)]
    slab(b, pts, Z, 0.30, (0.62, 0.95, 1.0, 0.9, 0.6), 0.026, 'pl1', 0.6, 0.5, bend=-0.10)

def horn(b, A, s, ln, r, lean, bone_, n=8):
    """A big curved bone spike, a little flattened, leaning toward +x and curling up."""
    nn, out = nrm(A * D, s), rad(A * D)
    side = V((-out.y, out.x, 0))
    fwd = V((1, 0, 0))
    p0 = on(A, s, -0.05)
    p1 = p0 + nn * (0.05 + ln * 0.28)
    p2 = p1 + (nn * 0.5 + Z * 0.7 + fwd * lean * 0.5).normalized() * ln * 0.38
    p3 = p2 + (Z * 0.8 + fwd * lean * 1.6 + nn * 0.15).normalized() * ln * 0.38
    col = lambda t, th, co: mix(mix(HORN_D, mix(HORN, HORN_L, ss(0.5, 1.0, t)), ss(0.08, 0.6, t) * (0.8 + 0.2 * sin(24 * t))), HORN_D, 0.4 * ss(0.2, -0.7, sin(th)))
    b.tube([p0, p1, p2, p3], [(r * 1.2, r * 0.9), (r, r * 0.75), (r * 0.62, r * 0.5), r * 0.07], bone_, col, n=n, k=8, up=side, capk=1.5, mat=HORNM)

def build_spikes(b):
    for i, (A, s, ln, r, lean) in enumerate(SPIKES):
        horn(b, A, s, ln, r, lean, 'spk%d' % i)
    for A, s, ln, bone_ in SMALL:
        n = nrm(A * D, s)
        thorn(b, on(A, s, -0.01), n + Z * 0.5 + V((U(-0.3, 0.3), U(-0.3, 0.3), 0)), ln, 0.036, bone_, bendv=V((0.02, 0, 0.02)))

def sac(b, c, n, r, bone_, i):
    ax = n.orthogonal().normalized()
    def col(t, th, co):
        tone = ss(0.30, 0.92, t) * (0.85 + 0.15 * sin(3 * th + i))
        c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.8 * ss(0.62, 1.0, t))
        return mix(c_, SAC_D, 0.45 * ss(0.75, 1.0, cos(2 * th + 1.3 * i)) * ss(0.35, 0.6, t) * ss(0.95, 0.7, t))
    b.blob(c + n * r * 0.2, n * r * 0.95, r, r, bone_, col, up=ax, n=9, k=6, mat=SAC)

def build_sacs(b):
    for i, (A, s, r) in enumerate(SACS):
        sac(b, on(A, s), nrm(A * D, s), r, 'sac%d' % i, i)
    # the mound: a knot of roots, lumpy, with sacs sitting in it
    b.blob(MC + Z * 0.05, V((0.0, 0.0, 0.24)), 0.29, 0.27, 'mound', lambda t, th, co: mix(VINE_D, mix(VINE, SH, 0.4), ss(0.2, 0.9, t) * (0.6 + 0.4 * sin(5 * th))),
           up=V((1, 0, 0)), n=11, k=7, mat=WOOD)
    for i, (o, r) in enumerate(MSACS):
        o = V(o)
        sac(b, MC + o * 1.05 + Z * 0.02, (o + Z * 0.12).normalized(), r, 'msac%d' % i, i + 3)
    for k in range(5):                                 # rootlets creeping out of the mound
        a = (-150 + 62 * k + U(-12, 12)) * D
        w = U(-0.5, 0.5)
        pts = [MC + V((0, 0, 0.16)), MC + rad(a) * 0.26 + Z * 0.10, MC + rad(a + w * 0.5) * 0.42 + Z * 0.04, MC + rad(a + w) * U(0.52, 0.62) + Z * 0.03]
        ptube(b, pts, [Z] * 4, [0.06, 0.055, 0.04, 0.012], 'mound', lambda t, th, co: mix(VINE_D, VINE, ss(-0.3, 0.9, sin(th))), n=6, k=8, capk=1.5)

def build_vines(b):
    for i, (pts, ns, r0, nth) in enumerate(VINES):
        m, ph = len(pts), U(0, 6)
        rr = [(0.014 + (r0 - 0.014) * (1 - (j / (m - 1)) ** 2.4)) * (1 + 0.12 * sin(4.1 * j + ph)) for j in range(m)]
        def col(t, th, co, ph=ph):
            lit = ss(-0.3, 0.9, sin(th)) * (0.55 + 0.45 * sin(21 * t + ph))
            return mix(mix(VINE_D, VINE, 0.3 + 0.5 * lit), VINE_L, 0.6 * lit)
        ptube(b, pts, ns, rr, 'vine%d' % i, col, n=7, k=16, capk=1.5, mod=lambda t, th, ph=ph: 1 + 0.08 * sin(3 * th + 11 * t + ph))
        for j in range(nth):                           # thorns, leaning along the vine
            q = min(m - 2, int((j + U(0.3, 0.9)) / nth * (m - 1)))
            f = U(0.2, 0.8)
            p, n_ = pts[q].lerp(pts[q + 1], f), ns[q].lerp(ns[q + 1], f).normalized()
            tg = (pts[q + 1] - pts[q]).normalized()
            d = n_ + tg * U(0.2, 0.7) + tg.cross(n_) * U(-0.8, 0.8)
            thorn(b, p + n_ * r0 * 0.3, d, U(0.10, 0.16), r0 * 0.42, 'vine%d' % i, bendv=tg * 0.03, n=4)

def build_rocks(b):
    for a, r, sz in ROCKS:
        c = P(r, a, sz * 0.25)
        tone = U(0.2, 1.0)
        b.blob(c, rad(a + U(-1, 1)) * sz * U(0.9, 1.4), sz, sz * U(0.55, 0.9), 'root',
               lambda t, th, co, tone=tone: mix(ROCK_D, mix(EARTH, ROCK, tone), ss(-0.2, 0.8, sin(th))), up=Z, n=6, k=4, mat=WOOD)
        flat(b)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_dome(b)
    build_mouth(b)
    build_shell(b)
    build_hood(b)
    build_plates(b)
    build_crown(b)
    build_spikes(b)
    build_sacs(b)
    build_vines(b)
    build_rocks(b)

# ------------------------------------------------------------------ clips
PLN = ['pl%d' % g for g in range(NPG)]
SPKN, SACN, MSACN, VINEN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in
                            (('spk', SPIKES), ('sac', SACS), ('msac', MSACS), ('vine', VINES)))
MOVED = ['shell', 'hood'] + PLN + SPKN + VINEN
SCALED = ['body', 'shell', 'arch', 'hood', 'mound'] + PLN + SPKN + SACN + MSACN + VINEN
OFF = (0.01, 0.01, 0.01)
WAX = (TURN @ SAX).normalized()

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.007 * br, 1 + 0.016 * br, 1 + 0.007 * br)                  # slow breathing
    sc['hood'] = uni(1 + 0.014 * sin(w - 0.7))
    sc['arch'] = uni(1 + 0.012 * sin(w + 2.2))
    sc['shell'] = uni(1 + 0.008 * sin(w - 1.6))
    sc['mound'] = uni(1 + 0.02 * sin(w + 1.0))
    for k, n in enumerate(SACN + MSACN):
        sc[n] = uni(1 + 0.09 * sin((2 if k % 3 == 0 else 1) * w + 2.4 * k))
    for k, n in enumerate(SPKN):                                                   # short twitches, each spike at its own moment
        tw = max(0.0, sin(w - 0.55 * k)) ** 8
        fk[n] = (Rx(3.5 * D * tw * (1 if k % 2 else -1)) @ Ry(3 * D * tw), (0, 0, 0))
    for k, n in enumerate(VINEN):
        fk[n] = (Rz(1.6 * D * sin(w + 1.1 * k)) @ Rx(1.0 * D * sin(w + 0.7 * k + 1)), (0, 0, 0))
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.006 * sin(w + 0.9 * k + 0.5))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sy = curve([(3, 0.12, 's'), (28, 1.05, 's'), (34, 1.0, 's')], f)               # the mound swells into the dome
    sxz = curve([(0, 0.80, 's'), (26, 1.02, 's'), (34, 1.0, 's')], f)
    sc['body'] = (sxz, sy, sxz)
    sc['mound'] = OFF if f < 8 else (lambda s: (s, grow(f, 8, 16, 0.05, 1.1), s))(grow(f, 8, 12, 0.3, 1.03))
    for k, n in enumerate(MSACN):
        t0 = 22 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(VINEN):                                                  # vines creep out
        t0 = 12 + 2.2 * ((k * 4) % len(VINEN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 15, 0.03, 1.03))
    t0 = 14                                                                        # the shell coils out of the flank
    sc['shell'] = OFF if f < t0 else uni(grow(f, t0, 26, 0.05, 1.04))
    fk['shell'] = (Matrix.Rotation(curve([(t0, 230 * D, 's'), (t0 + 24, -6 * D, 'o'), (t0 + 28, 0.0, 's')], f), 4, WAX), (0, 0, 0))
    sc['arch'] = OFF if f < 23 else uni(grow(f, 23, 12, 0.55, 1.04))
    d = (TURN @ nrm(HA * D, 0.6))
    sc['hood'] = OFF if f < 26 else uni(grow(f, 26, 14, 0.5, 1.04))
    fk['hood'] = (I4, tuple(d * curve([(26, -0.22, 's'), (37, 0.012, 'o'), (40, 0.0, 's')], f)))
    for k, n in enumerate(PLN):                                                    # the chitin slabs slide out
        t0 = 30 + 3.5 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12, 0.6, 1.03))
        d = TURN @ nrm((100 + 55 * k) * D, 0.6)
        fk[n] = (I4, tuple(d * curve([(t0, -0.20, 's'), (t0 + 10, 0.012, 'o'), (t0 + 13, 0.0, 's')], f)))
    for k, n in enumerate(SACN):
        t0 = 46 + 0.5 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(SPKN):                                                   # spikes last
        t0 = 53 + 0.9 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8, 0.05, 1.12))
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

CHITIN_DARKEN = 0.62
buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The round green sacs and the amber-lit inside of the burrow mouth glow exactly as rendered: keep their shapes, positions and colours and '
        'paint nothing over them; keep the burrow mouth an open glowing hole. The chitin plates are dark (deep violet, dark teal, dark '
        'orange-brown round the mouth) and must stay dark: never pale, grey or light blue. Keep the spiral shell, every plate, spike, claw, '
        'vine, sac and stone exactly where the render shows it and add no parts: no extra spirals, mouths, plates, spikes or sacs.')
UNIT = dict(
    slug='burrow_spire_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/burrow_spire_dome_idle.png',
    describe='a living burrow nest grown by an insect-and-forest swarm, shaped like a huge half-buried snail shell: a lumpy brown dome with a coiled, ribbed, wood-brown shell spiral bulging out of one flank; at the front a burrow mouth with a glowing amber tunnel under an arch of dark orange-brown and dark teal chitin plates with curved bone claws at its feet; a thick leathery red-brown hood with pale bone spikes and round glowing green sacs overhangs the mouth; dark violet and teal iridescent chitin slabs armour the top and back; big curved pale bone spikes stand along the crest; thorny olive vines, a knot of roots with glowing green sacs, more sacs and a few stones lie round the foot',
    paint_style='hand-painted organic fantasy creature-hive look: wood-brown shell with fine growth ribs along the coil and dark seams between the whorls, a few thin wet yellow-green slime strands and short drips running down the shell and the hood; red-brown wrinkled leathery hood with a paler worn edge; dark violet and dark teal chitin plates with a soft iridescent sheen and worn copper edges; cream bone spikes and claws with fine cracks and darker roots; olive-brown thorny vines with moss; dark earth and grey-brown stones at the foot. Rich dark colours and strong contrast, deep shadow under the hood and between the plates. Matte shell, leather and wood, slightly glossy chitin, wet gloss only on slime. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
