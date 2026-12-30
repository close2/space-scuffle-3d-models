"""Subterranean Network Dome (sylvan_swarm, footprint 3 x 3 cells = 3 x 3 m, mound about 1.3 m tall, horns to about
1.75 m): the hub of the swarm's underground fungal tunnel network. A lumpy bark mound pierced by seven tunnel mouths
that glow amber inside (two big arches at the front, one above the slime pool between them, a round one high up, one
on the right flank and two at the back), each a real ribbed tunnel behind a woody lip. Bands of big dark chitin scales
run over the crest, down the front right as a hood over the right arch and down the left flank; loose scales cover
the back. Four big striped crescent horns stand at the rim. At the upper front left a cluster of glowing green sacs
in woody sockets; at the front centre a root basin full of green slime fed by a spout, with a dark thorn on its rim;
curled vines, a twisting trunk and thick roots sprawling to the footprint's edge. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/subterranean_network_dome stills clip=Idle clip=Construct

Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right) and turned 30 degrees about the vertical by the builder, so that the game camera sees the two
front arches and the pool as the artwork does. The flanks differ: a 'left' paint view.
Idle: the mound breathes, the lips flex, sacs pulse, horns and vines sway, the slime wobbles.
Construct: a flat bud with glowing slits; roots creep out, the bud swells, horns rise, lips, trunk and sacs grow, the
plate bands slide out, the loose scales follow, the vines uncurl and the pool fills last."""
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
BARK = L(0.30, 0.19, 0.11); BARK_L = L(0.44, 0.31, 0.18); BARK_D = L(0.17, 0.105, 0.07); BARK_DD = L(0.08, 0.055, 0.04)
LIP = L(0.25, 0.15, 0.13); LIP_L = L(0.38, 0.25, 0.19)
MOSS = L(0.23, 0.31, 0.09); MOSS_L = L(0.36, 0.46, 0.13); MOSS_D = L(0.10, 0.15, 0.06)
CH_G = L(0.09, 0.20, 0.16); CH_T = L(0.07, 0.17, 0.19); CH_V = L(0.19, 0.12, 0.17); CH_L = L(0.20, 0.33, 0.27); CH_DD = L(0.04, 0.05, 0.06)
CH_E = L(0.42, 0.25, 0.13)
CAV_D = L(0.16, 0.07, 0.04); CAV_R = L(0.50, 0.19, 0.06); CAV_M = L(0.88, 0.45, 0.07); CAV_L = L(1.0, 0.74, 0.24)
SAC_D = L(0.03, 0.17, 0.04); SAC_M = L(0.15, 0.50, 0.09); SAC_L = L(0.52, 0.84, 0.26)
SLIME_D = L(0.20, 0.38, 0.05); SLIME_L = L(0.55, 0.80, 0.14)
WOOD, CHITIN, HORNM, SACM, CAVE, SLIMEM = range(6)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),
    dict(name='Chitin', rough=0.75, coat=0.0),
    dict(name='Horn', rough=0.7, coat=0.0),
    dict(name='Sac', emit=0.22, rough=0.32, coat=0.3, paint=False),       # tones from vertex colours
    dict(name='Cave', emit=0.30, rough=0.65, coat=0.0, paint=False),      # the tunnels' glowing insides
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

def Ro(a):
    return 1.18 * sq(a) ** 0.5 * (1 + 0.035 * sin(3 * a + PH[0]) + 0.025 * sin(5 * a + PH[1]))

def surf0(a, s):
    """The mound at artwork angle a (radians) and s = 0 (rim on the ground) .. 1 (top)."""
    s = clamp(s, 0.0, 1.0)
    phi = s * pi / 2
    lump = 1 + 0.06 * sin(3 * a + 4 * s + PH[4]) * sin(pi * min(1.0, s * 1.3)) + 0.04 * sin(7 * a - 6 * s + PH[5]) * 4 * s * (1 - s)
    r = Ro(a) * max(cos(phi), 0.0) ** 0.6 * lump
    z = sin(phi) ** 0.9 * H0 * (1 + (0.07 * sin(2 * a + PH[2]) + 0.04 * sin(3 * a + PH[3])) * 4 * s * (1 - s))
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
    for _ in range(24):
        m = (lo + hi) / 2
        if surf0(a, m).z < z:
            lo = m
        else:
            hi = m
    return (lo + hi) / 2

def sz(A, z): return s_at(A * D, z)
def sector(A): return int(((A % 360) + 22.5) // 45) % 8
def sec6(A): return int((A % 360) // 60)
def norm_deg(A): return (A + 90) % 360 - 90      # -90 .. 270

# ------------------------------------------------------------------ layout
# tunnels: (angle, height of the centre, half angle in radians, half height, depth, pitch down in degrees)
TUN = [(-126, 0.28, 0.31, 0.44, 0.62, 0), (-49, 0.28, 0.31, 0.44, 0.62, 0), (-91, 0.62, 0.21, 0.25, 0.50, 12),
       (-66, 1.10, 0.25, 0.17, 0.42, 22), (8, 0.46, 0.22, 0.29, 0.50, 8), (52, 0.27, 0.27, 0.40, 0.55, 0), (137, 0.27, 0.27, 0.40, 0.55, 0)]

def md(a, z, T):
    """Distance from a tunnel mouth's centre in units of its half axes: < 1 inside."""
    return hypot(adiff(a, T[0] * D) / T[2], (z - T[1]) / T[3])

def mdmin(a, z):
    return min((md(a, z, T), i) for i, T in enumerate(TUN))

def bnd(T, phi, k=1.0):
    """The point of a mouth's outline at phi (on the mound; the part below the ground lies on the mound's rim)."""
    a = T[0] * D + T[2] * k * cos(phi)
    s = s_at(a, max(T[1] + T[3] * k * sin(phi), 0.0))
    return a, s

def clear(A, z, m=1.3): return mdmin(A * D, z)[0] > m

# glowing sacs: (angle, s, radius); the first four are the big cluster at the upper front left
SACS = [(-157, 0.60, 0.185), (-128, 0.60, 0.17), (-117, 0.46, 0.11), (-140, 0.42, 0.085), (-105, 0.60, 0.05),
        (-152, 0.09, 0.095), (-101, 0.045, 0.07), (-73, 0.05, 0.075), (-25, 0.09, 0.08), (-8, 0.10, 0.065),
        (-30, 0.76, 0.09), (-14, 0.72, 0.075), (2, 0.70, 0.06), (96, 0.10, 0.09), (165, 0.11, 0.09), (-172, 0.30, 0.07)]
# plate bands: (bone, [(angle, height z)...], plates, half width from .. to, lift)
BANDS = [('band0', [(96, 0.52), (97, 0.90), (100, 1.22), (-95, 1.24), (-84, 1.19)], 8, 0.31, 0.25, 0.045),
         ('band1', [(-79, 0.90), (-60, 0.86), (-35, 0.84), (-20, 0.58), (-14, 0.22)], 7, 0.25, 0.17, 0.10),
         ('band2', [(-178, 0.74), (-167, 0.58), (-161, 0.38), (-160, 0.15)], 4, 0.21, 0.15, 0.09)]
# horns: (angle, radius of the base, height, thickness)
HORNS = [(178, 1.25, 1.38, 0.19), (128, 1.24, 1.74, 0.21), (30, 1.27, 1.52, 0.19), (78, 1.24, 1.42, 0.16)]
POOL_A, POOL_R, POOL_Z = -88, 1.42, 0.27
PC = AP(POOL_R, POOL_A, 0.0)
SPOUT_A, SPOUT_Z = -73, 0.50

PLATES = []    # loose scales: (bone, A, s, half width, half length, turn, tone)
def _plates():
    for row, (s, cnt, lo, hi) in enumerate(((0.80, 7, -48, 218), (0.62, 10, -24, 212), (0.44, 13, -26, 214), (0.27, 14, -22, 210), (0.11, 15, -18, 206))):
        for j in range(cnt):
            A = norm_deg((j + 0.5 * (row % 2)) * 360 / cnt + U(-6, 6) + 23 * row)
            s_ = s + U(-0.035, 0.035)
            p = surf0(A * D, s_)
            w = min(pi * hypot(p.x, p.y) / cnt * U(1.1, 1.35), 0.31)
            if not lo <= A <= hi or not clear(A, p.z, 1.38) or (abs(adiff(A * D, 96 * D)) < (0.34 if s_ > 0.7 else 0.24) and s_ > 0.36):
                continue
            if any((on(sA, ss_) - p).length < R + w * 0.75 for sA, ss_, R in SACS):
                continue
            PLATES.append(('pl%d' % sec6(A), A, s_, w, w * U(0.78, 1.0), U(-0.3, 0.3), U(0, 1)))
_plates()

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
for i in range(8):
    abone('gr%d' % i, AP(1.00, 45 * i, 0.06), AP(1.20, 45 * i, 0.06), 'body')      # ground roots
    abone('rt%d' % i, AP(0.85, 45 * i, 0.35), AP(1.05, 45 * i, 0.35), 'body')      # climbing roots
for i in range(6):
    h = on(60 * i + 30, 0.5, -0.3)
    abone('pl%d' % i, h, h + rad((60 * i + 30) * D) * 0.2, 'body')                 # loose scales
for i, T in enumerate(TUN):
    c = surf0(T[0] * D, sz(T[0], T[1]))
    abone('tun%d' % i, c - rad(T[0] * D) * 0.3, c - rad(T[0] * D) * 0.1, 'body')   # lips and claws
for i, (name, ctrl, cnt, w0, w1, lift) in enumerate(BANDS):
    A, z = ctrl[len(ctrl) // 2]
    h = on(A, sz(A, z), -0.3)
    abone(name, h, h + rad(A * D) * 0.2, 'body')
for i, (A, R, h, r) in enumerate(HORNS):
    abone('horn%d' % i, AP(R - 0.12, A, 0.0), AP(R - 0.12, A, 0.25), 'body')
for i, (A, s, R) in enumerate(SACS):
    abone('sac%d' % i, on(A, s, -0.5 * R), on(A, s, 0.7 * R), 'body')
abone('pool', PC - rad(POOL_A * D) * 0.25 + Z * 0.05, PC - rad(POOL_A * D) * 0.25 + Z * 0.25, 'body')
abone('slime', PC + Z * (POOL_Z - 0.03), PC + Z * (POOL_Z + 0.07), 'pool')
SPOUT_B = on(SPOUT_A, sz(SPOUT_A, SPOUT_Z), -0.05)
SPOUT_DIR = (rad((SPOUT_A - 8) * D) * 0.95 - Z * 0.1).normalized()
SPOUT_TIP = SPOUT_B + SPOUT_DIR * 0.30
abone('spout', SPOUT_B, SPOUT_B + SPOUT_DIR * 0.15, 'body')
abone('stream', SPOUT_TIP, SPOUT_TIP - Z * 0.15, 'spout')
abone('trunk', AP(1.05, -106, 0.05), AP(1.05, -106, 0.3), 'body')
VINES = [dict(base=on(-12, 0.84, -0.04), pts=[AP(0.92, -8, 1.20), AP(1.16, -3, 1.32)], c=AP(1.24, -1, 1.17), R=0.13, A=-1),
         dict(base=on(-172, 0.50, -0.04), pts=[AP(1.22, -176, 0.80), AP(1.32, -172, 0.98)], c=AP(1.36, -170, 0.84), R=0.11, A=-170),
         dict(base=AP(1.26, -20, 0.03), pts=[AP(1.40, -17, 0.30), AP(1.50, -15, 0.52)], c=AP(1.53, -14, 0.40), R=0.10, A=-14),
         dict(base=on(-112, 0.80, -0.04), pts=[AP(0.80, -118, 1.16), AP(0.94, -122, 1.30)], c=AP(1.02, -124, 1.20), R=0.09, A=-124)]
for i, v in enumerate(VINES):
    abone('vine%d' % i, v['base'], v['base'] + Z * 0.2, 'body')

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

def claw(b, base, d, ln, r, bone_, bendv, n=6, k=7):
    """A dark curved claw from `base` along d; it keeps its thickness over the lower half and hooks along bendv."""
    d = V(d).normalized()
    bendv = V(bendv)
    pt = lambda t: base + d * ln * t + bendv * ln * t * t
    ph = U(0, 6)
    def col(t, th, co):
        c = mix(BARK_D, mix(mix(CH_V, CH_T, 0.5), CH_L, 0.5 * ss(0.5, 1.0, t)), ss(0.0, 0.3, t))
        return mix(c, CH_E, 0.4 * ss(0.4, 1.0, sin(th + ph)) * ss(0.2, 0.9, t))
    b.tube([pt(-0.10), pt(0.30), pt(0.66), pt(1.0)], [r, r * 0.82, r * 0.5, r * 0.05], bone_, col, n=n, k=k, capk=1.4, mat=HORNM)

OUTL = [(0, -1), (-0.8, -0.85), (-1, -0.1), (-0.85, 0.66), (0, 1), (0.85, 0.66), (1, -0.1), (0.8, -0.85)]
RIDGE = [(0, -0.7), (0, 0.0), (0, 0.72)]
TOPF = [('o0', 'o1', 'r0'), ('r0', 'o1', 'o2', 'r1'), ('r1', 'o2', 'o3', 'r2'), ('r2', 'o3', 'o4'),
        ('o4', 'o5', 'r2'), ('r2', 'o5', 'o6', 'r1'), ('r1', 'o6', 'o7', 'r0'), ('r0', 'o7', 'o0')]
PJ = random.Random(11)

def plate_at(b, bone_, c, N, Dn, w, h, tone, ridge=0.2, lift=0.012, tip=0.045, keel=0.055):
    """A thin hard-edged chitin scale at c: N is the surface normal, Dn the direction of its free lower edge; flat
    facets, a ridge down its middle, a jagged outline of its own, the lower edge standing off whatever lies below."""
    N = V(N).normalized()
    Dn = (V(Dn) - N * V(Dn).dot(N)).normalized()
    T = N.cross(Dn).normalized()
    base = mix(mix(CH_G, CH_T, tone), CH_V, 0.7 * ss(0.66, 1.0, tone))
    at = lambda u, v, l: c + T * u * w + Dn * v * h + N * l
    b.charts.append([2.3 * w + 0.02, 2.3 * h + 0.08, []])
    uvt = lambda u, v: (u * w + 1.15 * w + 0.01, v * h + 1.15 * h)
    vs, uvs = {}, {}
    rj = PJ.uniform(-0.2, 0.2)
    for i, (u, v) in enumerate(OUTL):
        u, v = u + PJ.uniform(-0.13, 0.13), v + PJ.uniform(-0.13, 0.13)
        vs['o%d' % i] = b.vert(at(u, v, lift + tip * (v + 1) / 2), mix(mix(CH_V, CH_DD, 0.5), CH_E, 0.34 * ss(0.2, 1.0, v)), bone_, 0.0)
        uvs['o%d' % i] = uvt(u, v)
        vs['k%d' % i] = b.vert(at(u * 0.85, v * 0.85, -keel), CH_DD, bone_, 0.0)
    for i, (u, v) in enumerate(RIDGE):
        u = u + rj * (1 - abs(v))
        vs['r%d' % i] = b.vert(at(u, v, lift + 0.008 + ridge * w * (1.0 if i == 1 else 0.55) + tip * (v + 1) / 2), mix(base, CH_L, 0.4 if i == 1 else 0.1), bone_, 0.0)
        uvs['r%d' % i] = uvt(u, v)
    for f in TOPF:
        flat(b, [vs[k] for k in f], [uvs[k] for k in f], CHITIN)
    y0 = 2.3 * h + 0.01
    for i in range(8):
        i1 = (i + 1) % 8
        x0, x1 = i / 8 * 1.6 * w, (i + 1) / 8 * 1.6 * w
        flat(b, (vs['o%d' % i], vs['o%d' % i1], vs['k%d' % i1], vs['k%d' % i]), ((x0, y0), (x1, y0), (x1, y0 + 0.06), (x0, y0 + 0.06)), CHITIN)
    return at

def bark(tone):
    def col(t, th, co):
        c = mix(BARK_D, BARK, ss(-0.4, 0.7, sin(th)))
        c = mix(c, BARK_L, 0.4 * ss(0.3, 1.0, sin(3 * th + 9 * t + tone * 6)) * ss(-0.2, 0.6, sin(th)))
        c = mix(c, MOSS, 0.7 * ss(0.45, 0.8, noise(th + tone * 6, 3 * t + tone * 6)) * ss(-0.1, 0.7, sin(th)))
        return mix(BARK_DD, c, ss(-0.02, 0.10, co.z))
    return col

def root(b, ctrl, r0, bone_, tone, n=6, lift=0.45):
    """A root through ctrl: ('s', angle, s) and ('z', angle, height) lie on the mound, ('g', angle, radius) on the
    ground, ('p', point) is free. It keeps its thickness until late and then tapers."""
    m = len(ctrl)
    pts, rr = [], []
    for i, c in enumerate(ctrl):
        t = i / (m - 1)
        r = r0 * (1 - t ** 2.6) ** 0.8 + 0.013
        if c[0] == 'p':
            pts.append(V(c[1]))
        elif c[0] == 'g':
            pts.append(AP(c[2], c[1], r * 0.8))
        else:
            pts.append(on(c[1], c[2] if c[0] == 's' else sz(c[1], c[2]), r * (lift if i else -0.6)))
        rr.append(r * (1 + 0.14 * sin(5.1 * i + tone * 9)))
    b.tube(pts, rr, bone_, bark(tone), n=n, k=2 * m + 3, capk=1.6, mat=WOOD,
           mod=lambda t, th: 1 + 0.08 * sin(3 * th + 11 * t + tone * 9) + 0.05 * sin(23 * t + tone * 5))

def sac(b, c, n, R, bone_, i=0, k=7, nn=10):
    """A glowing green sac sunk in a woody socket: dark at the rim, veined, bright in the middle, a little flattened."""
    ax = n.orthogonal().normalized()
    b.blob(c - n * R * 0.30, ax * R * 1.28, R * 1.28, R * 0.55, bone_,
           lambda t, th, co: mix(BARK_D, mix(BARK, MOSS, 0.5 * (sin(5 * th + i) > 0.2)), 0.7 * sin(pi * t) * ss(-0.2, 0.8, sin(th))), up=n, n=9, k=6)
    def col(t, th, co):
        tone = ss(0.25, 0.9, t) * (0.85 + 0.15 * sin(3 * th + i))
        c_ = mix(mix(SAC_D, SAC_M, tone), SAC_L, 0.5 * ss(0.78, 1.0, t))
        vein = ss(0.04, 0.22, abs(sin(2.5 * th + i)) * abs(sin(2.6 * pi * t + i)))
        return mix(SAC_D, c_, 0.45 + 0.55 * max(vein, ss(0.72, 0.9, t)))
    b.blob(c + n * R * 0.06, n * R * 0.48, R, R * (0.86 + 0.1 * sin(i * 2.3)), bone_, col, up=ax, n=nn, k=k, mat=SACM)

# ------------------------------------------------------------------ parts
SS = [0.0, 0.04, 0.09, 0.14, 0.20, 0.26, 0.32, 0.38, 0.44, 0.50, 0.56, 0.62, 0.68, 0.74, 0.80, 0.86, 0.92, 0.96, 0.99]

def body_col(a, s, d):
    c = mix(BARK_D, mix(BARK, MOSS, 0.35 + 0.3 * sin(5 * a + 4 * s + PH[16])), 0.45 + 0.45 * sin(3 * a + PH[6]) * sin(7 * a + 9 * s))
    c = mix(c, MOSS_D, 0.5 * ss(0.3, 0.0, s))
    c = mix(c, mix(BARK_D, CH_DD, 0.5), 0.6 * ss(0.62, 0.8, s) * ss(-0.2, 0.3, sin(a + 0.3)))      # dark under the back's carapace
    return mix(mix(LIP, BARK_DD, 0.4), c, ss(1.0, 1.4, d))

def build_body(b):
    n, m = 96, len(SS)
    angs = [-pi + 2 * pi * j / n for j in range(n)]
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + (surf0(0, SS[i]) - surf0(0, SS[i - 1])).length)
    W = 2 * pi * 1.3
    b.charts.append([W, per[-1] + 0.12, []])
    Dd = [[mdmin(a, surf0(a, s).z) for a in angs] for s in SS]
    cache = {}
    def vert(i, j):
        if (i, j) not in cache:
            a, s = angs[j], SS[i]
            d, ti = Dd[i][j]
            p = surf0(a, s)
            if d < 1:                                           # snapped onto the mouth's outline
                T = TUN[ti]
                d = max(d, 0.05)
                a2 = T[0] * D + adiff(a, T[0] * D) / d
                p = surf0(a2, s_at(a2, max(T[1] + (p.z - T[1]) / d, 0.0)))
            cache[(i, j)] = b.vert(p, body_col(a, s, d), 'body', s)
        return cache[(i, j)]
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            if max(Dd[i][j][0], Dd[i][j1][0], Dd[i + 1][j1][0], Dd[i + 1][j][0]) < 1:
                continue
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vert(i, j), vert(i, j1), vert(i + 1, j1), vert(i + 1, j)), uv, WOOD, uv)
    top = b.vert(surf0(0, 1.0) + Z * 0.004, body_col(0, 1, 9), 'body', 1.0)
    for j in range(n):
        uv = ((j / n * W, per[-1]), ((j + 1) / n * W, per[-1]), ((j + 0.5) / n * W, per[-1] + 0.1))
        b.face((vert(m - 1, j), vert(m - 1, (j + 1) % n), top), uv, WOOD, uv)

TT = [0.0, 0.10, 0.22, 0.36, 0.50, 0.64, 0.78, 0.90, 1.0]

def build_tunnels(b):
    """Each tunnel: the mouth's outline carried inward and narrowed in ribbed rings, dark at the rim, glowing deep
    inside; a lumpy woody lip round the mouth, thin where it runs over the ground; claws at the feet of the arches."""
    nphi = 22
    for ti, T in enumerate(TUN):
        A, zc, wa, wz, depth, pitch = T
        low = zc - wz < 0.05
        out = rad(A * D)
        dirn = -out * cos(pitch * D) - Z * sin(pitch * D)
        B = [surf0(*bnd(T, 2 * pi * j / nphi)) for j in range(nphi)]
        c0 = sum(B, V((0, 0, 0))) / nphi
        if low:
            c0.z = zc * 0.9
        rings, cols = [], []
        for i, t in enumerate(TT):
            rib = i % 2 == 1
            shrink = (1 - 0.42 * t ** 1.2) * (1.0 if i == 0 else 1.05 if rib else 0.95)
            ring, cl = [], []
            for j, p in enumerate(B):
                zt = c0.z if p.z > c0.z or not low else p.z * 0.6
                q = p + dirn * depth * t + (V((c0.x, c0.y, zt)) - p) * (1 - shrink)
                floor = ss(0.5, 0.0, (p.z - 0.0) / max(c0.z, 0.1)) if low else ss(-0.3, -0.8, sin(2 * pi * j / nphi))
                c = mix(mix(mix(LIP, BARK_DD, 0.6), CAV_D, ss(0.0, 0.15, t)), CAV_R, ss(0.12, 0.42, t))
                c = mix(mix(c, CAV_M, ss(0.36, 0.72, t)), CAV_L, ss(0.66, 1.0, t))
                c = mix(c, mix(CAV_D, CAV_R, t * t), 0.0 if rib or i == 0 else 0.62)   # dark grooves between the ribs
                c = mix(c, CAV_M, 0.3 * floor * ss(0.25, 0.6, t))                      # the floor catches the glow
                c = mix(c, mix(CAV_D, CAV_R, 0.5), 0.35 * (1 - floor) * ss(0.2, 0.9, sin(5 * 2 * pi * j / nphi + 3 * i + ti)) * ss(0.9, 0.3, t))   # cells
                q.z = max(q.z, 0.012 + 0.03 * t)                                         # the floor lies just above the ground
                ring.append(q); cl.append(c)
            rings.append(ring); cols.append(cl)
        circ = 2 * pi * max(wa * 1.2, wz)
        b.charts.append([circ, depth * 1.15 + 0.3, []])
        vs = [[b.vert(q, cols[i][j], 'body', TT[i]) for j, q in enumerate(ring)] for i, ring in enumerate(rings)]
        nfl = (rings[0][1] - rings[0][0]).cross(rings[1][0] - rings[0][0])
        flip = nfl.dot(c0 - rings[0][0]) < 0
        for i in range(len(TT) - 1):
            for j in range(nphi):
                j1 = (j + 1) % nphi
                y0, y1 = TT[i] * depth * 1.15, TT[i + 1] * depth * 1.15
                uv = [(j / nphi * circ, y0), ((j + 1) / nphi * circ, y0), ((j + 1) / nphi * circ, y1), (j / nphi * circ, y1)]
                f = [vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]]
                if flip:
                    f, uv = f[::-1], uv[::-1]
                b.face(f, uv, CAVE, uv)
        ce = sum(rings[-1], V((0, 0, 0))) / nphi + dirn * 0.05
        pv = b.vert(ce, CAV_L, 'body', 1.0)
        for j in range(nphi):
            j1 = (j + 1) % nphi
            uv = [(j / nphi * circ, depth * 1.15), ((j + 1) / nphi * circ, depth * 1.15), ((j + 0.5) / nphi * circ, depth * 1.15 + 0.28)]
            f = [vs[-1][j], vs[-1][j1], pv]
            if flip:
                f, uv = f[::-1], uv[::-1]
            b.face(f, uv, CAVE, uv)
        # the lip
        m = 22
        pts, nr, rr = [], [], []
        for i in range(m):
            phi = -pi / 2 + 2 * pi * i / (m - 1)
            a, s = bnd(T, phi, 1.05)
            n_ = nrm(a, s)
            hood = ss(-0.3, 0.8, sin(phi))
            ground = low and T[1] + T[3] * sin(phi) < 0.03
            r = 0.03 if ground else (0.05 + 0.04 * hood) * (1 + 0.2 * sin(3 * phi + PH[7] + ti) + 0.1 * sin(7 * phi + PH[8] + 2 * ti)) * (0.8 if not low else 1.0)
            p = surf0(a, s) + n_ * r * 0.3
            if ground:
                p = surf0(a, 0) + rad(a) * 0.01 + Z * 0.02
            pts.append(p); nr.append(n_); rr.append((r * 1.15, r))
        def col(t, th, co, ti=ti):
            c = mix(mix(LIP, BARK_DD, 0.5), LIP_L, ss(-0.5, 0.7, sin(th)) * (0.7 + 0.3 * sin(40 * t + PH[9] + ti)))
            c = mix(c, MOSS, 0.6 * ss(0.5, 0.85, noise(th + ti, 9 * t)))
            return mix(BARK_DD, c, ss(0.0, 0.12, co.z))
        ptube(b, pts, nr, rr, 'tun%d' % ti, col, n=7, k=38, capk=0.5)
        if low:                                                 # claws at the feet of the arch
            for sg, ln in ((-1, U(0.22, 0.3)), (1, U(0.18, 0.26))):
                a = A * D + sg * wa * 0.98
                base = surf0(a, 0.0) + Z * 0.06 + rad(a) * 0.03
                claw(b, base, rad(a + sg * 0.45) + Z * 0.25, ln, 0.07, 'tun%d' % ti, bendv=-Z * 0.3 + tng(a) * sg * 0.15)

def band_frames(ctrl, cnt, lift):
    """Evenly spaced centres, normals and directions along a band of scales lying on the mound."""
    pts = [on(A, sz(A, z)) for A, z in ctrl]
    nrs = [nrm(A * D, sz(A, z)) for A, z in ctrl]
    k = 4 * cnt + 1
    P_, N_ = cr(pts, k), cr(nrs, k)
    out = []
    for q in range(cnt):
        i = 2 + 4 * q
        out.append((P_[i], N_[i].normalized(), (P_[i + 2] - P_[i - 2]).normalized()))
    return P_, N_, out

def build_bands(b):
    for bi, (name, ctrl, cnt, w0, w1, lift) in enumerate(BANDS):
        P_, N_, fr = band_frames(ctrl, cnt, lift)
        if lift > 0.06:                                         # a raised arm under the scales
            ptube(b, [p + n * lift * 0.2 for p, n in zip(P_, N_)], N_, [(w0 + (w1 - w0) * i / (len(P_) - 1)) * 0.62 for i in range(len(P_))] and
                  [((w0 + (w1 - w0) * i / (len(P_) - 1)) * 0.66, lift * 0.9) for i in range(len(P_))], name, bark(0.3 * bi), n=8, capk=0.5)
        for q, (p, n, d) in enumerate(fr):
            t = q / (cnt - 1)
            w = (w0 + (w1 - w0) * t) * U(0.9, 1.12)
            T_ = n.cross(d).normalized()
            turn = U(-0.2, 0.2)
            plate_at(b, name, p + n * (lift + 0.015 * (q % 2)) + T_ * U(-0.03, 0.03), n, d * cos(turn) + T_ * sin(turn), w, w * U(0.74, 0.92), U(0, 1),
                     ridge=0.26, lift=0.02, tip=0.07, keel=0.02)

def build_plates(b):
    for bone_, A, s, w, h, turn, tone in PLATES:
        N, Dn = nrm(A * D, s), down(A, s)
        T = N.cross(Dn).normalized()
        plate_at(b, bone_, on(A, s), N, Dn * cos(turn) - T * sin(turn), w, h, tone)

def build_horns(b):
    """Four crescent horns at the rim: stacked segments, dark chitin on the outside, striped wood inside."""
    for i, (A, R, h, r) in enumerate(HORNS):
        tw = (-1) ** i * 5
        pts = [AP(R, A, -0.05), AP(R + 0.13, A + tw * 0.3, 0.38 * h), AP(R + 0.10, A + tw * 0.7, 0.72 * h), AP(R - 0.17, A + tw, h)]
        seg = 5 + i % 2
        def col(t, th, co, i=i, seg=seg):
            f = (t * seg + 0.15) % 1.0
            c = mix(mix(CH_G, CH_T, 0.5 + 0.5 * sin(3 * t * seg + i)), CH_V, 0.5 * ss(0.5, 1.0, t))
            c = mix(c, CH_E, 0.45 * ss(0.75, 1.0, f))
            wood = mix(BARK_D, mix(BARK_L, CH_E, 0.4), ss(-0.2, 0.8, sin(40 * t + 2 * sin(3 * th))))
            c = mix(wood, c, ss(-0.35, 0.2, sin(th)))
            c = mix(c, CH_DD, 0.5 * ss(0.12, 0.0, f))
            return mix(mix(BARK_D, MOSS_D, 0.5), c, ss(0.02, 0.2, co.z))
        k = 22
        ptube(b, cr(pts, k), [rad(A * D)] * k, cr([V((r, r * 0.8)), V((r * 0.92, r * 0.72)), V((r * 0.62, r * 0.5)), V((r * 0.05, r * 0.05))], k),
              'horn%d' % i, col, n=8, mat=HORNM, capk=1.5, mod=lambda t, th, seg=seg: 1 + 0.22 * (1 - (t * seg + 0.15) % 1.0) * ss(1.0, 0.8, t))

def build_sacs(b):
    for i, (A, s, R) in enumerate(SACS):
        n = nrm(A * D, s)
        sac(b, on(A, s, R * 0.1), n, R, 'sac%d' % i, i, nn=12 if R > 0.12 else 8, k=8 if R > 0.12 else 6)
    # the woody lattice that holds the big cluster
    for A0, s0, A1, s1 in ((-166, 0.50, -146, 0.74), (-142.5, 0.74, -142.5, 0.52), (-116, 0.76, -117, 0.62), (-160, 0.47, -128, 0.40)):
        root(b, [('s', A0, s0), ('s', (A0 + A1) / 2 + 2, (s0 + s1) / 2), ('s', A1, s1)], 0.05, 'sac0', U(0, 1), n=5, lift=0.6)

def build_pool(b):
    """The slime basin at the front centre: a stump of roots with a lumpy rim, slime in it, a spout that feeds it, a
    thorn on the rim and two drips."""
    o, tg = rad(POOL_A * D), tng(POOL_A * D)
    b.blob(PC + Z * 0.10 - o * 0.06, Z * 0.17, 0.36, 0.24, 'pool',
           lambda t, th, co: mix(BARK_DD, mix(BARK_D, BARK, 0.5 + 0.5 * sin(6 * th + 5 * t)), ss(0.0, 0.6, t)), up=o, n=12, k=7)
    m = 15
    pts, rr = [], []
    for i in range(m):
        q = 2 * pi * i / (m - 1)
        k_ = 1 + 0.12 * sin(3 * q + PH[12]) + 0.07 * sin(5 * q + PH[13])
        pts.append(PC + tg * 0.38 * cos(q) * k_ + o * (0.19 * sin(q) * k_ - 0.03) + Z * (POOL_Z - 0.02 + 0.025 * sin(2 * q + PH[14])))
        rr.append((0.05 * (1 + 0.25 * sin(4 * q + PH[15])), 0.045))
    ptube(b, pts, [Z] * m, rr, 'pool', bark(0.7), n=7, k=30, capk=0.4)
    def cs(t, th, co):
        return mix(SLIME_D, SLIME_L, sin(pi * t) ** 0.7 * (0.55 + 0.45 * sin(th)) * (0.8 + 0.2 * sin(9 * t + 2 * th)))
    b.blob(PC + Z * POOL_Z - o * 0.03, tg * 0.37, 0.185, 0.022, 'slime', cs, up=Z, n=10, k=8, mat=SLIMEM)
    # the spout and its stream
    d = SPOUT_DIR
    b.tube([SPOUT_B, SPOUT_B + d * 0.12, SPOUT_B + d * 0.24, SPOUT_TIP], [0.10, 0.082, 0.078, 0.095], 'spout',
           lambda t, th, co: mix(mix(BARK_D, mix(BARK, BARK_L, 0.5 + 0.5 * sin(5 * th)), ss(-0.4, 0.7, sin(th))), BARK_L, 0.5 * ss(0.85, 1.0, t)),
           n=8, k=8, caps=(True, False), mod=lambda t, th: 1 + 0.07 * sin(4 * th + 6 * t))
    b.blob(SPOUT_TIP - d * 0.02, d.orthogonal().normalized() * 0.07, 0.07, 0.03, 'spout', SLIME_D, up=d, n=8, k=4, mat=SLIMEM)
    land = PC + Z * (POOL_Z + 0.01) + tg * 0.16 - o * 0.06
    lipp = SPOUT_TIP - Z * 0.05
    sl = lambda t, th, co: mix(SLIME_D, SLIME_L, 0.35 + 0.65 * ss(-0.5, 0.9, sin(th + 1.0)))
    b.tube([lipp + Z * 0.04 - d * 0.03, lipp + d * 0.02, lipp.lerp(land, 0.5) + d * 0.05, land + Z * 0.03, land - Z * 0.01],
           [0.05, 0.045, 0.024, 0.03, 0.06], 'stream', sl, n=6, k=10, capk=0.5, mat=SLIMEM)
    # two drips over the rim: tapered, curved, ending in a bead
    for u, ln in ((-0.12, 0.17), (0.2, 0.11)):
        top = PC + tg * u + o * 0.175 + Z * (POOL_Z + 0.005)
        b.tube([top - o * 0.05, top + o * 0.035 - Z * 0.02, top + o * 0.05 - Z * ln * 0.6 + tg * 0.012, top + o * 0.045 - Z * ln],
               [0.035, 0.028, 0.012, 0.02], 'slime', sl, n=5, k=8, capk=0.8, mat=SLIMEM)
    claw(b, PC + tg * (-0.10) + o * 0.17 + Z * (POOL_Z - 0.05), Z + o * 0.25 - tg * 0.2, 0.36, 0.075, 'pool', bendv=-o * 0.22 + tg * 0.1, n=7, k=8)

def build_vines(b):
    """Thin vines that end in a curl."""
    for i, v in enumerate(VINES):
        o = rad(v['A'] * D)
        pts = [v['base']] + v['pts']
        m = 9
        for q in range(m):
            a = pi * 0.75 - 2 * pi * 1.2 * q / (m - 1)
            R = v['R'] * (1 - 0.8 * q / (m - 1))
            pts.append(v['c'] + (o * cos(a) + Z * sin(a)) * R)
        b.tube(pts, [0.04 * (1 - 0.72 * (j / (len(pts) - 1)) ** 1.5) for j in range(len(pts))], 'vine%d' % i,
               lambda t, th, co, i=i: mix(BARK_D, mix(BARK, MOSS, 0.75 * ss(0.2, 0.9, sin(14 * t + i))), ss(-0.3, 0.7, sin(th))),
               n=5, k=30, capk=0.8, mod=lambda t, th, i=i: 1 + 0.1 * sin(25 * t + i))

def build_roots(b):
    rng = random.Random(77)
    lim = lambda A: 1.47 * sq(A * D)
    lows = [T for T in TUN if T[1] - T[3] < 0.05]
    mouth = lambda A: any(abs(adiff(A * D, T[0] * D)) < T[2] + 0.10 for T in lows) or any(abs(adiff(A * D, h[0] * D)) < 0.13 for h in HORNS)
    N = 24
    for i in range(N):                                        # ground roots radiating from the foot
        A = i * 360 / N + rng.uniform(-6, 6)
        if mouth(A):
            continue
        way = rng.choice((-1, 1))
        r0 = rng.uniform(0.07, 0.125)
        a2, a3 = A + way * rng.uniform(2, 8), A + way * rng.uniform(4, 16)
        if mouth(a3):
            a2, a3 = A - way * 3, A - way * 7
        tip = min(lim(a3), Ro(A * D) + rng.uniform(0.3, 0.7))
        root(b, [('s', A, 0.15), ('s', A + way * 1.5, 0.05), ('g', a2, Ro(A * D) + 0.10), ('g', (a2 + a3) / 2, (Ro(A * D) + 0.1 + tip) / 2), ('g', a3, tip)],
             r0, 'gr%d' % sector(A), rng.random())
        if rng.random() < 0.55:                               # a fork
            f = -way * rng.uniform(10, 20)
            if not mouth(A + f):
                tip2 = min(lim(A + f), Ro(A * D) + rng.uniform(0.25, 0.55))
                root(b, [('g', A, Ro(A * D) + 0.03), ('g', A + f * 0.5, (Ro(A * D) + tip2) / 2 + 0.03), ('g', A + f, tip2)], r0 * 0.68, 'gr%d' % sector(A), rng.random(), n=5)
    # the fan of roots under the pool
    for A, tipr, r0 in ((-100, 1.72, 0.085), (-93, 1.60, 0.07), (-86, 1.74, 0.09), (-78, 1.66, 0.075), (-71, 1.80, 0.07)):
        root(b, [('p', PC + Z * 0.12), ('g', (A + POOL_A) / 2, POOL_R + 0.16), ('g', A + rng.uniform(-3, 3), (POOL_R + tipr) / 2 + 0.05), ('g', A + rng.uniform(-4, 4), min(tipr, lim(A)))],
             r0, 'pool', rng.random())
    # the twisting trunk from the ground at the front left up to the sac cluster, with a fork
    root(b, [('g', -103, 1.50), ('g', -105, 1.28), ('z', -106.5, 0.22), ('z', -107, 0.50), ('z', -111, 0.78), ('s', -116, 0.50), ('s', -124, 0.455)], 0.085, 'trunk', 0.2, n=7, lift=0.7)
    root(b, [('z', -107, 0.50), ('z', -103, 0.76), ('z', -97, 0.96), ('z', -90, 1.0)], 0.055, 'trunk', 0.6, n=5, lift=0.7)
    root(b, [('z', -111, 0.78), ('s', -116, 0.70), ('s', -112, 0.82), ('s', -104, 0.86)], 0.045, 'trunk', 0.8, n=5, lift=0.7)
    # thick roots climbing down between the mouths and at the back
    for A, top, r0, way in ((-158, 0.36, 0.10, 1), (-84, 0.07, 0.09, -1), (-27, 0.30, 0.10, -1), (24, 0.30, 0.10, -1), (92, 0.30, 0.11, -1), (104, 0.26, 0.09, 1),
                            (160, 0.40, 0.11, 1), (196, 0.30, 0.10, -1), (80, 0.16, 0.085, 1)):
        ctrl, a = [], A
        for s in (top, top * 0.66, top * 0.33, 0.04):
            if clear(a, surf0(a * D, s).z, 1.25):
                ctrl.append(('s', a, s))
            a += way * rng.uniform(1, 4)
        tip = min(lim(a + way * 6), Ro(a * D) + rng.uniform(0.3, 0.6))
        ctrl += [('g', a, Ro(a * D) + 0.08), ('g', a + way * rng.uniform(0, 6), (Ro(a * D) + tip) / 2), ('g', a + way * rng.uniform(2, 10), tip)]
        root(b, ctrl, r0, 'rt%d' % sector(A), rng.random(), n=7)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((clamp(w.x, -LIM, LIM), clamp(w.y, -LIM, LIM), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    build_body(b)
    build_tunnels(b)
    build_bands(b)
    build_plates(b)
    build_horns(b)
    build_sacs(b)
    build_pool(b)
    build_vines(b)
    build_roots(b)

# ------------------------------------------------------------------ clips
GRN, RTN = ['gr%d' % i for i in range(8)], ['rt%d' % i for i in range(8)]
PLN = ['pl%d' % i for i in range(6)]
TUNN = ['tun%d' % i for i in range(len(TUN))]
BANDN = [x[0] for x in BANDS]
HORNN = ['horn%d' % i for i in range(len(HORNS))]
SACN = ['sac%d' % i for i in range(len(SACS))]
VINEN = ['vine%d' % i for i in range(len(VINES))]
SCALED = ['body', 'pool', 'slime', 'spout', 'stream', 'trunk'] + GRN + RTN + PLN + TUNN + BANDN + HORNN + SACN + VINEN
MOVED = PLN + BANDN + HORNN + VINEN
OFF = (0.01, 0.01, 0.01)
PL_ORDER = {4: 0, 5: 1, 0: 2, 3: 3, 1: 4, 2: 5}

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def wrot(A, a):
    """A rotation by a about the horizontal axis across artwork angle A: positive leans outward."""
    return Matrix.Rotation(a, 4, TURN @ tng(A * D))

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.004 * br, 1 + 0.018 * br, 1 + 0.004 * br)                  # the mound breathes
    for i, n in enumerate(TUNN):                                                   # the lips flex
        sc[n] = uni(1 + 0.02 * sin(w - 0.9 * i))
    for i, n in enumerate(SACN):
        sc[n] = uni(1 + 0.07 * sin(w + 2.1 * i))
    for i, n in enumerate(HORNN):
        fk[n] = (wrot(HORNS[i][0], 0.018 * sin(w - 1.1 * i)), (0, 0, 0))
    for i, n in enumerate(VINEN):
        fk[n] = (wrot(VINES[i]['A'], 0.05 * sin(w + 1.7 * i)) @ Rz(0.03 * sin(w + 0.8 + i)), (0, 0, 0))
    for i, n in enumerate(BANDN):
        fk[n] = (I4, tuple(Z * 0.008 * sin(w - 0.6 - 0.8 * i)))
    sc['slime'] = (1 + 0.02 * sin(w + 0.4), 1 + 0.25 * sin(w + 1.4), 1 + 0.02 * sin(w + 0.4))
    sc['stream'] = 1 + 0.05 * sin(2 * w + 0.4)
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
    xy = curve([(0, 0.70, 's'), (26, 1.02, 's'), (34, 1.0, 's')], f)               # the bud swells into the mound
    sc['body'] = (xy, curve([(3, 0.10, 's'), (28, 1.07, 's'), (36, 1.0, 's')], f), xy)
    for k, n in enumerate(HORNN):                                                  # the horns rise
        t0 = 6 + 4 * k
        sc[n] = gs(f, t0, 18, 0.05, 1.04)
        fk[n] = (wrot(HORNS[k][0], curve([(t0, -0.3, 's'), (t0 + 18, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(TUNN):
        sc[n] = gs(f, 12 + 2.2 * ((k * 3) % len(TUNN)), 13, 0.2)
    for k, n in enumerate(RTN):
        sc[n] = gs(f, 14 + 1.2 * ((k * 5) % 8), 14, 0.02, 1.03)
    sc['trunk'] = gs(f, 18, 16, 0.02, 1.03)
    sc['pool'] = gs(f, 20, 14, 0.05, 1.05)
    for k, n in enumerate(SACN):                                                   # the sacs swell
        sc[n] = gs(f, 24 + 1.3 * ((k * 5) % len(SACN)), 10, 0.05, 1.15)
    for k, n in enumerate(BANDN):                                                  # the plate bands slide out
        t0 = (36, 30, 33)[k]
        sc[n] = gs(f, t0, 13, 0.4, 1.03)
        A = BANDS[k][1][len(BANDS[k][1]) // 2][0]
        fk[n] = (I4, tuple((TURN @ rad(A * D)) * curve([(t0, -0.3, 's'), (t0 + 11, 0.012, 'o'), (t0 + 13, 0.0, 's')], f)))
    for k, n in enumerate(PLN):                                                    # the loose scales follow
        t0 = 42 + 2.6 * PL_ORDER[k]
        sc[n] = gs(f, t0, 12, 0.5, 1.03)
        d = TURN @ rad((60 * k + 30) * D)
        fk[n] = (I4, tuple(d * curve([(t0, -0.24, 's'), (t0 + 10, 0.012, 'o'), (t0 + 12, 0.0, 's')], f)))
    for k, n in enumerate(VINEN):                                                  # the vines uncurl
        t0 = 48 + 3 * k
        sc[n] = gs(f, t0, 13)
        fk[n] = (wrot(VINES[k]['A'], curve([(t0, -0.6, 's'), (t0 + 14, 0.0, 'o')], f)), (0, 0, 0))
    sc['spout'] = gs(f, 50, 9)
    sc['stream'] = OFF if f < 60 else (lambda s: (1.0, s, 1.0))(curve([(60, 0.03, 's'), (66, 1.0, 'i')], f))
    sc['slime'] = OFF if f < 62 else (lambda s: (s, s, s))(curve([(62, 0.05, 's'), (70, 1.0, 'o')], f))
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

CHITIN_DARKEN = 0.78
buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The chitin scales and the horns are dark: deep teal-green and dark violet with thin worn orange-tan edges, almost black in the gaps; they must stay as '
        'dark as rendered, never pale, grey or blue-white. The glowing amber insides of the tunnel mouths, the round green sacs and the green slime glow exactly '
        'as rendered: keep their shapes and colours and paint nothing over them, and keep each tunnel a deep dark-rimmed hole. Keep every scale, horn, root, sac, '
        'vine and tunnel mouth exactly where the render shows it and add no parts: no extra plates, sacs, eyes, horns, spines or openings.')
UNIT = dict(
    slug='subterranean_network_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/subterranean_network_dome_idle.png',
    describe='the living hub of an underground tunnel network of an insect-and-forest swarm: a lumpy bark mound pierced by several round and arched tunnel mouths that glow amber-orange deep inside, each framed by a thick dark woody lip; bands of big overlapping dark teal-green and violet chitin scales run over its crest and down its flanks; four big curved striped horns stand at its rim; a cluster of glowing green sacs in woody sockets; a root basin full of bright green slime fed by a spout, with a dark thorn on its rim; thin curled vines, a twisting trunk and thick mossy roots sprawling over the ground',
    paint_style='hand-painted organic fantasy creature-hive look: dark teal-green chitin scales with violet-brown shading, a faint sheen and thin worn orange-tan edges, deep black-green shadow between the scales; dark brown bark with deep grain, tufts of olive moss, fine rootlets, small thorns on the vines and stretched yellow-green slime webs and drips between the roots; dark violet-brown woody tunnel lips. Rich dark saturated colours and strong contrast. Matte wood and moss, wet gloss only on slime. Nothing metallic, nothing mechanical, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
