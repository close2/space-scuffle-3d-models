"""Grave Cairn (Nocturne Coven blight spreader, footprint 1 x 1 cell = 1 x 1 m, heap about 0.6 m tall, tallest spear
0.9 m): a conical heap of skull-stones on a thin dark foundation. Ten large skulls carved of cracked dark grey stone
(cranium, brow rings round deep dark sockets, nose hole, cheekbones, teeth with fangs, three with a jaw; five with
glowing red eyes, three with a glowing red rune on the forehead) lie among angular near-black boulders, three small
ivory bone skulls between them; long bones with knuckle ends lie across and stick out, ribs arch over a red-glowing
gap low in the front, red glows in the crevices, dark red rags and straps hang on it and four iron spears are stuck
in, the tallest with a bat-wing crosspiece. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/grave_cairn stills clip=Idle clip=Construct

The heap is turned so that the skulls drawn in the artwork look toward the kit's game camera (azimuth -60 degrees):
positions are given as (angle from the camera direction, positive to the right on screen; radius; height). The big
skulls are placed by hand; boulders and crevice glows come from one seeded generator, so the build is repeatable.
Idle: eyes, runes, crevices and the gap pulse slowly and out of step, the rags stir, the top skull's jaw moves.
Construct: foundation and dark core; boulders and skulls drop into place ring by ring up to the top skull; the
long bones fall on, the ribs grow, the spears stab in, the rags unroll; gap, crevices, eyes and runes light last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from clipkit import *
import buildingkit

RNG = random.Random(20261230)
U = RNG.uniform
D = pi / 180
X, Y = V((1, 0, 0)), V((0, 1, 0))
CAM = -60 * D                    # azimuth of the game camera
HALF = 0.5

# ------------------------------------------------------------------ colours and materials
SK = L(0.37, 0.37, 0.39); SK_D = L(0.19, 0.19, 0.21); SK_L = L(0.50, 0.50, 0.52)          # carved stone skulls
BD = L(0.16, 0.16, 0.18); BD_D = L(0.075, 0.075, 0.09); BD_L = L(0.26, 0.26, 0.29)        # near-black boulders
BONE = L(0.80, 0.75, 0.56); BONE_D = L(0.46, 0.40, 0.27); BONE_L = L(0.90, 0.86, 0.70)
IRON = L(0.24, 0.22, 0.22); IRON_D = L(0.11, 0.10, 0.10); IRON_L = L(0.40, 0.37, 0.36)
CLOTH = L(0.40, 0.08, 0.10); CLOTH_D = L(0.19, 0.03, 0.05)
BLACK = L(0.022, 0.018, 0.02); CORE_C = L(0.035, 0.028, 0.03); FOUND_C = L(0.085, 0.085, 0.095)
G_DARK = L(0.22, 0.008, 0.008); G_RED = L(0.78, 0.035, 0.03); G_HOT = L(1.0, 0.30, 0.16)
STONE, BONEM, IRONM, CLOTHM, DARK, GLOW = range(6)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.8, coat=0.0),
    dict(name='Iron', rough=0.55, coat=0.0, metallic=0.5),
    dict(name='Cloth', rough=0.95, coat=0.0),
    dict(name='Dark', rough=0.95, coat=0.0, paint=False),               # foundation, core, sockets, nose holes
    dict(name='Glow', emit=0.42, rough=0.5, coat=0.0, paint=False),     # eyes, runes, crevices, the gap
] + EARTH_MATS
EARTH = (6, 7, 8)

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tan_(a): return V((-sin(a), cos(a), 0))
def cs(az, r, z): return P(r, CAM + az * D, z)

def hsh(*k):
    x = sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(k)) + 4.1) * 43758.5453
    return x % 1.0

def heap_z(r):
    """Height of the boulders' centres at radius r; their tops lie about 0.07 higher."""
    return max(0.0, 0.47 - 1.05 * r)

def top_z(r): return heap_z(r) + 0.07

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m (colours see local positions)."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

def loft(b, rings, bone_, col, mat=0, caps=(True, True)):
    """Hard-edged solid through closed polygon rings (each a list of n points); col is a colour or fn(i, j, position)."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = col if callable(col) else (lambda i, j, co: col)
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + max(1e-4, sum((rings[i][j] - rings[i - 1][j]).length for j in range(n)) / n))
    wide = max(rings, key=lambda r: sum((r[(j + 1) % n] - r[j]).length for j in range(n)))
    us = [0.0]
    for j in range(n):
        us.append(us[-1] + (wide[(j + 1) % n] - wide[j]).length)
    vs = [[b.vert(p, cf(i, j, p), bone_, i / max(m - 1, 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    b.charts.append([us[-1], per[-1], []])
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((us[j], per[i]), (us[j + 1], per[i]), (us[j + 1], per[i + 1]), (us[j], per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
    flat(b)
    for end, on in ((0, caps[0]), (m - 1, caps[1])):
        if not on:
            continue
        r = rings[end]
        c = sum(r, V((0, 0, 0))) / n
        e1 = (r[0] - c).normalized()
        nr = V((0, 0, 0))
        for j in range(n):
            nr += (r[j] - c).cross(r[(j + 1) % n] - c)
        e2 = nr.normalized().cross(e1)
        R = max((p - c).length for p in r)
        uv = [((p - c).dot(e1) + R, (p - c).dot(e2) + R) for p in r]
        b.charts.append([2 * R, 2 * R, []])
        order = range(n) if end else range(n - 1, -1, -1)
        b.face([vs[end][j] for j in order], [uv[j] for j in order], mat, [uv[j] for j in order])
        flat(b)

def lbox(x0, x1, y0, y1, z0, z1):
    return [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)]

def stroke(b, p, q, w, nrm, bone_, h):
    """A glowing raised bar from p to q on a surface with normal nrm: dark red at the foot, bright on top."""
    p, q, nrm = V(p), V(q), V(nrm).normalized()
    d = (q - p).normalized()
    s = d.cross(nrm).normalized() * w / 2
    p, q = p - d * w * 0.3, q + d * w * 0.3
    ring = [p - s, q - s, q + s, p + s]
    mid = (p + q) / 2
    top = [x + nrm * h + (mid - x) * 0.25 for x in ring]
    loft(b, [ring, top], bone_, lambda i, j, co: mix(G_DARK, mix(G_RED, G_HOT, 0.45), i), GLOW, caps=(False, True))

def glow_col(c, R):
    """Bright in the middle, dark red at the rim (distance from c over R)."""
    def f(t, th, co):
        d = (co - c).length / R
        return mix(mix(G_HOT, G_RED, ss(0.10, 0.55, d)), G_DARK, ss(0.5, 1.0, d))
    return f

# ------------------------------------------------------------------ layout
# skulls: name, angle from the camera, radius, height (None: resting on the ground), size, yaw of the face from the
# camera direction, pitch up, roll, kind, glowing eyes, jaw, rune
SKULLS = [
    ('s_top', 0, 0.03, 0.492, 0.112, 8, 6, -4, 'stone', False, True, None),
    ('s_ul', -42, 0.19, 0.355, 0.105, -32, 18, 10, 'stone', True, False, None),
    ('s_mid', 12, 0.215, 0.30, 0.105, 4, 14, 3, 'stone', False, False, None),
    ('s_l', -78, 0.345, None, 0.120, -55, 14, -8, 'stone', False, False, 'diamond'),
    ('s_fl', -14, 0.335, None, 0.125, -14, 20, 6, 'stone', True, False, None),
    ('s_fr', 28, 0.375, None, 0.115, 12, 18, -5, 'stone', False, False, None),
    ('s_r', 78, 0.345, None, 0.120, 52, 14, 6, 'stone', True, False, 'spiral'),
    ('s_b0', 142, 0.355, None, 0.120, 140, 16, 5, 'stone', True, False, None),
    ('s_b1', -138, 0.355, None, 0.115, -135, 15, -6, 'stone', False, True, 'diamond'),
    ('s_b2', 178, 0.20, 0.33, 0.105, 180, 16, 4, 'stone', True, True, None),
    ('b_fl', -45, 0.425, None, 0.074, -30, 22, 8, 'bone', False, False, None),
    ('b_ur', 62, 0.19, 0.37, 0.072, 72, 10, 22, 'bone', False, False, None),
    ('b_bk', 105, 0.425, None, 0.072, 110, 20, -10, 'bone', False, False, None),
]
SKM = {}       # name -> (matrix, size)
for n, az, r, z, s, yaw, pit, roll, *_ in SKULLS:
    z = s * 1.06 + 0.016 if z is None else z
    SKM[n] = (Matrix.Translation(cs(az, r, z)) @ Rz(CAM + yaw * D) @ Ry(-pit * D) @ Rx(roll * D), s)

GAP = cs(46, 0.225, 0.20)        # the glowing gap under the ribs
GAP_A = CAM + 46 * D

# long bones: start, end, radius, strap position along the bone or None, lies on the foundation
LBONES = [
    (cs(-13, 0.45, 0.055), cs(12, 0.44, 0.085), 0.017, 0.45, True),
    (cs(-34, 0.30, 0.265), cs(24, 0.30, 0.235), 0.016, None, False),
    (cs(-84, 0.30, 0.22), cs(-88, 0.425, 0.31), 0.016, None, False),
    (cs(65, 0.07, 0.44), cs(75, 0.15, 0.655), 0.015, None, False),
    (cs(82, 0.28, 0.27), cs(80, 0.405, 0.375), 0.016, 0.62, False),
    (cs(61, 0.445, 0.05), cs(45, 0.45, 0.08), 0.015, 0.5, True),
    (cs(165, 0.445, 0.05), cs(192, 0.44, 0.08), 0.016, 0.55, True),
    (cs(-150, 0.26, 0.27), cs(-155, 0.39, 0.36), 0.016, None, False),
]
# spears: buried end, tip, bat-wing crosspiece
SPEARS = [
    (cs(-125, 0.10, 0.28), cs(-108, 0.20, 0.90), True),
    (cs(-86, 0.26, 0.18), cs(-90, 0.36, 0.52), False),
    (cs(96, 0.20, 0.26), cs(90, 0.26, 0.64), False),
    (cs(104, 0.26, 0.22), cs(100, 0.37, 0.53), False),
]
# rags: angle from the camera, radius of the upper edge, length, width
RAGS = [(-60, 0.27, 0.13, 0.075), (60, 0.29, 0.15, 0.09), (-112, 0.27, 0.13, 0.08), (160, 0.28, 0.12, 0.07)]

ROCKS = []     # (centre, (sx, sy, sz), yaw, (tilt x, tilt y), seed)

def seg_dist(p, a, c):
    d = c - a
    t = max(0.0, min(1.0, (p - a).dot(d) / d.length_squared))
    return (p - (a + d * t)).length

def try_rock(c, size, sep=0.62, force=False):
    big = max(size)
    if not force:
        for m, s in SKM.values():
            sc_ = m.translation
            if (c - sc_).length < s * 0.80 + big * 0.50:
                return False
            if (c - (sc_ + m.to_3x3() @ X * s * 1.15)).length < s * 0.55 + big * 0.85:   # keep the faces free
                return False
        if (c - GAP).length < 0.085 + big * 0.7:
            return False
        for p0, p1, r, strap, lying in LBONES:
            if lying and seg_dist(V((c.x, c.y, 0)), V((p0.x, p0.y, 0)), V((p1.x, p1.y, 0))) < size[0] * 0.8 + 0.02:
                return False
        for c2, s2, *_ in ROCKS:
            if (c - c2).length < (big + max(s2)) * sep:
                return False
    ROCKS.append((c, size, U(0, 2 * pi), (U(-0.3, 0.3), U(-0.3, 0.3)), U(0, 99)))
    return True

def edge_r(a):
    return HALF / max(abs(cos(a)), abs(sin(a)))

for p0, p1, r, strap, lying in LBONES:           # a flat slab under each bone that lies at the edge
    if lying:
        mid = p0.lerp(p1, 0.5)
        try_rock(V((mid.x * 0.97, mid.y * 0.97, 0.022)), (0.10, 0.075, 0.022), force=True)
for sx_, sy_ in ((1, 1), (1, -1), (-1, 1), (-1, -1)):   # the corners of the cell
    try_rock(V((sx_ * U(0.39, 0.41), sy_ * U(0.39, 0.41), 0.06)), (0.085, 0.085, 0.065))
for i in range(22):                              # the bottom ring, out to the edge of the cell
    a = i * 2 * pi / 22 + U(-0.08, 0.08)
    sx, sz = U(0.085, 0.115), U(0.065, 0.09)
    try_rock(P(min(edge_r(a) - sx - 0.004, U(0.40, 0.47)), a, sz * 0.92), (sx, U(0.085, 0.115), sz))
for k, (cnt, r0, r1, s0, s1) in enumerate(((13, 0.26, 0.32, 0.07, 0.10), (9, 0.13, 0.20, 0.06, 0.09), (5, 0.05, 0.10, 0.06, 0.08))):
    for i in range(cnt):
        a, r = i * 2 * pi / cnt + U(-0.15, 0.15) + k, U(r0, r1)
        try_rock(P(r, a, heap_z(r) + U(-0.02, 0.02)), (U(s0, s1), U(s0, s1), U(s0 * 0.75, s1 * 0.85)))
for i in range(3000):                            # smaller stones plug the holes
    if len(ROCKS) >= 60:
        break
    a, r = U(0, 2 * pi), U(0.04, 0.60)
    s = U(0.042, 0.068)
    r = min(r, edge_r(a) - s - 0.004)
    try_rock(P(r, a, max(s * 0.8, heap_z(r) + U(-0.01, 0.03))), (s, U(0.042, 0.068), s * U(0.7, 0.95)), sep=0.66)
NROCK = len(ROCKS)

def core_n(a):
    return (rad(a) * 0.72 + Z * 0.69).normalized()

CRACKS = []    # (centre, normal, radius): glows in the crevices, where no boulder and no skull covers the core
cand = []
for i in range(600):
    a, r = U(0, 2 * pi), U(0.06, 0.37)
    p = P(r, a, max(0.02, heap_z(r) - 0.045))
    open_ = min([(p - c).length / max(s) for c, s, *_ in ROCKS] + [(p - m.translation).length / (s * 1.05) for m, s in SKM.values()])
    front = 0.25 * cos(a - CAM)                  # a few more on the side the camera sees
    cand.append((open_ + front * 0.3, p, a))
for score, p, a in sorted(cand, key=lambda c: -c[0]):
    if len(CRACKS) >= 16 or score < 0.80:
        break
    if all((p - q).length > 0.085 for q, *_ in CRACKS) and (p - GAP).length > 0.12:
        CRACKS.append((p, core_n(a), U(0.045, 0.065)))
NCR = len(CRACKS)

# ------------------------------------------------------------------ bones
def vbone(name, p, parent='root', d=Z * 0.1):
    bone(name, V(p), V(p) + V(d), parent)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
vbone('found', (0, 0, 0.0))
vbone('core', (0, 0, 0.004))
for i, (c, *_ ) in enumerate(ROCKS):
    vbone('rk%d' % i, c)
for n, *rest_ in SKULLS:
    m, s = SKM[n]
    vbone(n, m.translation)
    if rest_[8]:
        vbone(n + '_eye', m @ V((0.52 * s, 0, -0.02 * s)), n)
    if rest_[10]:
        vbone(n + '_rune', m @ V((0.15 * s, 0, 0.45 * s)), n)
vbone('jaw', SKM['s_top'][0] @ V((-0.05 * 0.112, 0, -0.42 * 0.112)), 's_top')
for i in range(NCR):
    vbone('ck%d' % i, CRACKS[i][0])
vbone('gap', GAP - core_n(GAP_A) * 0.02)
vbone('ribs', GAP - core_n(GAP_A) * 0.05)
for i, (p0, p1, *_ ) in enumerate(LBONES):
    vbone('lb%d' % i, p0.lerp(p1, 0.5))
for i, (p0, p1, w) in enumerate(SPEARS):
    bone('sp%d' % i, p0.lerp(p1, 0.3), p0.lerp(p1, 0.5), 'root')
RAGF = []      # (upper edge, direction down the slope, normal, tangent)
for i, (az, r, ln, w) in enumerate(RAGS):
    a = CAM + az * D
    top = P(r, a, top_z(r) + 0.012)
    dn = (rad(a) - Z * 1.05).normalized()
    RAGF.append((top, dn, (rad(a) * 1.05 + Z).normalized(), tan_(a)))
    bone('rag%d' % i, top, top + dn * 0.1, 'root')

# ------------------------------------------------------------------ parts
def build_base(b):
    """A thin dark foundation that reaches the edge of the cell, and the dark core the stones are piled on."""
    out = [(0.5, -0.40), (0.5, 0.40), (0.47, 0.47), (0.40, 0.5), (-0.40, 0.5), (-0.47, 0.47), (-0.5, 0.40), (-0.5, -0.40),
           (-0.47, -0.47), (-0.40, -0.5), (0.40, -0.5), (0.47, -0.47)]
    loft(b, [[(x, y, 0.0) for x, y in out], [(x * 0.975, y * 0.975, 0.02) for x, y in out]], 'found', FOUND_C, DARK)
    prof = [(0.42, 0.004), (0.40, 0.035), (0.30, 0.10), (0.18, 0.22), (0.08, 0.33)]
    loft(b, [[P(r * (0.92 + 0.08 * hsh(i, j)), 2 * pi * j / 12, z) for j in range(12)] for i, (r, z) in enumerate(prof)],
         'core', CORE_C, DARK)

def lump_rings(c, size, yaw, tilt, seed, e=3.2):
    """Rings of an angular, chipped block: a jittered superellipsoid with flat top and bottom."""
    m = Matrix.Translation(c) @ Rz(yaw) @ Rx(tilt[0]) @ Ry(tilt[1])
    rings, n = [], (8 if max(size) > 0.07 else 6)
    for i, la in enumerate((-62, -22, 22, 62)):
        cl, sl = cos(la * D), sin(la * D)
        rr, zz = cl ** (2 / e), copysign(abs(sl) ** (2 / e), sl)
        ring = []
        for j in range(n):
            th = 2 * pi * (j + 0.5) / n
            cx, sy = cos(th), sin(th)
            k = 0.80 + 0.20 * hsh(seed, i, j)
            ring.append(m @ V((copysign(abs(cx) ** (2 / e), cx) * rr * size[0] * k, copysign(abs(sy) ** (2 / e), sy) * rr * size[1] * k,
                               zz * size[2] * (1.0 if i in (0, 3) else 0.85 + 0.15 * hsh(seed, i, j, 7.0)))))
        rings.append(ring)
    return rings

def fit(rings, lim=HALF - 0.006, zmin=0.004):
    """Moves the part inside the footprint and onto the ground, as a whole."""
    ps = [p for r in rings for p in r]
    sh = V((0, 0, 0))
    for ax in (0, 1):
        lo, hi = min(p[ax] for p in ps), max(p[ax] for p in ps)
        sh[ax] = (lim - hi) if hi > lim else (-lim - lo) if lo < -lim else 0.0
    sh.z = max(0.0, zmin - min(p.z for p in ps))
    return [[p + sh for p in r] for r in rings]

def build_rocks(b):
    for i, (c, size, yaw, tilt, seed) in enumerate(ROCKS):
        tone = 0.75 + 0.5 * hsh(seed, 3.0)
        def col(k, j, co, seed=seed, tone=tone):
            c_ = mix(BD_D, BD, (0.25, 0.6, 0.9, 1.0)[k] * tone)
            return mix(c_, BD_L, 0.35 * (k == 3) + 0.25 * hsh(seed, k, j % 6, 1.0) * (k >= 2))
        loft(b, fit(lump_rings(c, size, yaw, tilt, seed)), 'rk%d' % i, col, STONE)

CC = V((-0.22, 0, 0.20))         # the cranium's centre, in skull radii
RUNE = {'diamond': [(0, 0.74), (0.14, 0.59), (0, 0.44), (-0.14, 0.59), (0, 0.74)],
        'spiral': [(-0.13, 0.72), (0.13, 0.72), (0.13, 0.46), (-0.13, 0.46), (-0.13, 0.60), (0.02, 0.60)]}
CRACK = [(0.30, 0.78), (0.43, 0.62), (0.37, 0.47), (0.50, 0.30)]

def skull(b, name, m, r, kind, eyes, jaw, rune, seed):
    """A skull of radius r facing local +x: faceted cranium, a brow ring round each deep dark socket, nasal bridge
    and nose hole, cheekbones, upper jaw with a row of teeth (two fangs), optionally the lower jaw, glowing eyes
    deep in the sockets and a glowing rune with a crack on the forehead."""
    st = kind == 'stone'
    mat = STONE if st else BONEM
    c0, c1, c2 = (SK_D, SK, SK_L) if st else (BONE_D, BONE, BONE_L)
    jb = 'jaw' if name == 's_top' else name
    def q(x, y, z): return V((x * r, y * r, z * r))
    def col(t, th, co):
        c_ = mix(c0, c1, 0.25 + 0.75 * ss(-0.9 * r, 0.6 * r, co.z))
        return mix(c_, c2, 0.55 * ss(0.3 * r, 0.95 * r, co.z) * (0.5 + 0.5 * hsh(seed, round(co.x * 70), round(co.y * 70))))
    lcol = lambda i, j, co: col(0, 0, co)
    def chip(b):
        if st:
            flat(b)
    with moved(b, m):
        k = 7
        jit = (lambda t, th: 0.945 + 0.055 * hsh(seed, round(t * 40), round(th * 7))) if st else None
        b.tube([q(*CC) - q(1, 0, 0) * cos(pi * (i + 0.5) / k) for i in range(k)],
               [(0.93 * r * sin(pi * (i + 0.5) / k), 0.84 * r * sin(pi * (i + 0.5) / k)) for i in range(k)],
               name, col, n=11, up=Z, mat=mat, capk=0.35, mod=jit)
        chip(b)
        def mring(z, xf, hy):
            return [q(0.25, -hy, z), q(xf - 0.14, -hy, z), q(xf, -hy + 0.17, z), q(xf, hy - 0.17, z), q(xf - 0.14, hy, z), q(0.25, hy, z)]
        loft(b, [mring(-0.76, 0.90, 0.43), mring(-0.50, 0.94, 0.48), mring(-0.20, 0.90, 0.52)], name, lcol, mat)   # upper jaw
        loft(b, [[q(*p) for p in ring] for ring in lbox(0.35, 0.68, -0.60, 0.60, -0.30, 0.27)], name, BLACK, DARK)  # socket backing
        for s in (1, -1):
            pts, rr = [], []
            for i in range(7):                                             # the brow ring; its seam hides behind the nose
                ph = 2 * pi * i / 6
                pts.append(q(0.84 - 0.10 * (0.5 - 0.5 * cos(ph)), s * (0.37 - 0.27 * cos(ph)), -0.02 + 0.25 * sin(ph)))
                top = ss(-0.2, 0.9, sin(ph))
                rr.append(((0.085 + 0.04 * top) * r, (0.11 + 0.03 * top) * r))
            b.tube(pts, rr, name, col, n=4, up=X, mat=mat, caps=(False, False))
            chip(b)
            b.blob(q(0.60, s * 0.66, -0.33), q(0.24, 0, 0), 0.12 * r, 0.13 * r, name, col, up=Z, n=6, k=3, mat=mat)   # cheekbone
            chip(b)
            if eyes:
                c = q(0.705, s * 0.37, -0.02)
                b.blob(c, q(0.035, 0, 0), 0.17 * r, 0.17 * r, name + '_eye', glow_col(c + q(0.04, 0, 0), 0.19 * r), up=Z, n=7, k=3, mat=GLOW)
        b.tube([q(0.86, 0, 0.30), q(0.97, 0, -0.02), q(0.99, 0, -0.30)], [(0.12 * r, 0.08 * r), (0.09 * r, 0.07 * r), (0.13 * r, 0.06 * r)],
               name, col, n=4, up=X, mat=mat, capk=0.3)                    # nasal bridge
        chip(b)
        loft(b, [[q(x, -0.12, -0.56), q(x, 0.12, -0.56), q(x, 0, -0.31)] for x in (0.80, 0.955)], name, BLACK, DARK)   # nose hole
        for i in range(6):                                                 # teeth; the second from each side is a fang
            y, fang = (i - 2.5) * 0.145, st and i in (1, 4)
            dx = -0.05 * (i in (0, 5))
            z1, hx, hy = (-1.0, 0.012, 0.012) if fang else (-0.89, 0.045, 0.045)
            loft(b, [[q(0.855 + dx - hx, y - hy, z1), q(0.855 + dx + hx, y - hy, z1), q(0.855 + dx + hx, y + hy, z1), q(0.855 + dx - hx, y + hy, z1)],
                     [q(0.79 + dx, y - 0.06, -0.74), q(0.915 + dx, y - 0.06, -0.74), q(0.915 + dx, y + 0.06, -0.74), q(0.79 + dx, y + 0.06, -0.74)]],
                 name, lambda i_, j, co: mix(c0, c1, 0.5 + 0.5 * i_) if st else mix(c1, c2, 0.4 + 0.6 * i_), mat)
        if jaw:
            jp = [(-0.05, -0.62, -0.42), (0.42, -0.55, -0.98), (0.80, -0.28, -1.13), (0.80, 0.28, -1.13), (0.42, 0.55, -0.98), (-0.05, 0.62, -0.42)]
            b.tube([q(*p) for p in jp], [(0.10 * r, 0.13 * r), (0.11 * r, 0.13 * r), (0.12 * r, 0.12 * r), (0.12 * r, 0.12 * r), (0.11 * r, 0.13 * r),
                                         (0.10 * r, 0.13 * r)], jb, col, n=5, up=Z, mat=mat, capk=0.4)
            chip(b)
            for i in range(4):
                y = (i - 1.5) * 0.14
                loft(b, [[q(0.74, y - 0.055, -1.06), q(0.87, y - 0.055, -1.06), q(0.87, y + 0.055, -1.06), q(0.74, y + 0.055, -1.06)],
                         [q(0.77, y - 0.04, -0.94), q(0.85, y - 0.04, -0.94), q(0.85, y + 0.04, -0.94), q(0.77, y + 0.04, -0.94)]],
                     jb, lambda i_, j, co: mix(c0, c1, 0.5 + 0.5 * i_) if st else mix(c1, c2, 0.4 + 0.6 * i_), mat)
        if rune:
            def surf(y, z):
                x = sqrt(max(0.04, 1 - (y / 0.93) ** 2 - ((z - CC.z) / 0.84) ** 2))
                return V((CC.x + x, y, z)), V((x, y / 0.93 ** 2, (z - CC.z) / 0.84 ** 2)).normalized()
            for path, w in ((RUNE[rune], 0.042), (CRACK, 0.030), ([(-y, z) for y, z in CRACK[:3]], 0.028)):
                for a, c in zip(path, path[1:]):
                    (p0, n0), (p1, n1) = surf(*a), surf(*c)
                    n_ = (n0 + n1).normalized()
                    stroke(b, (p0 - n_ * 0.05) * r, (p1 - n_ * 0.05) * r, w * r, n_, name + '_rune', 0.085 * r)

def build_skulls(b):
    for i, (n, az, r_, z, s, yaw, pit, roll, kind, eyes, jaw, rune) in enumerate(SKULLS):
        skull(b, n, SKM[n][0], s, kind, eyes, jaw, rune, 7.0 + i)
    # a strap across the upper bone skull
    m, s = SKM['b_ur']
    with moved(b, m):
        pts = [V((s * 0.99 * (CC.x + 0.25 + 0.93 * sin(t) * 0.35), s * 0.93 * cos(t), s * (CC.z + 0.90 * sin(t)))) for t in [2 * pi * i / 10 for i in range(11)]]
        b.tube(pts, [(0.10 * s, 0.03 * s)] * 11, 'b_ur', lambda t, th, co: mix(CLOTH_D, CLOTH, ss(-0.5, 0.8, sin(th))), n=4, up=X, mat=CLOTHM, caps=(False, False))

def ember(b, c, n, e1, R1, R2, h, bone_, seed, cols=6):
    """A low glowing mound on the core with normal n: a long, jagged outline (R1 along e1, R2 across), dark red at
    its rim, red half way up and bright on its small top."""
    e2 = n.cross(e1).normalized()
    rings = []
    for k, (f, z) in enumerate(((1.0, 0.0), (0.55, 0.65), (0.16, 1.0))):
        rings.append([c + e1 * (R1 * f * cos(2 * pi * j / cols) * (0.75 + 0.5 * hsh(seed, j))) + e2 * (R2 * f * sin(2 * pi * j / cols) * (0.75 + 0.5 * hsh(seed, j, 3.0)))
                      + n * (h * z) for j in range(cols)])
    loft(b, fit(rings), bone_, lambda k, j, co: (BLACK, mix(G_DARK, G_RED, 0.45), mix(G_RED, G_HOT, 0.35))[k], GLOW, caps=(False, True))
    for f in b.charts[-2][2]:
        f.smooth = True

def build_glow(b):
    for i, (p, n, R) in enumerate(CRACKS):
        e1 = Matrix.Rotation(hsh(i, 9.0) * pi, 3, n) @ n.orthogonal().normalized()
        ember(b, p - n * 0.01, n, e1, R * 1.25, R * 0.55, 0.022, 'ck%d' % i, i + 0.5)
    n = core_n(GAP_A)
    ember(b, GAP - n * 0.05, n, tan_(GAP_A), 0.10, 0.085, 0.035, 'gap', 77.0, cols=9)

def bcol(t, th, co):
    return mix(mix(BONE_D, BONE, ss(-0.6, 0.7, sin(th))), BONE_L, 0.4 * ss(0.5, 1.0, sin(th)))

LB_T = [0.0, 0.05, 0.12, 0.22, 0.78, 0.88, 0.95, 1.0]
LB_R = [1.25, 1.6, 1.3, 1.0, 1.0, 1.3, 1.6, 1.25]

def longbone(b, p0, p1, r, name, strap):
    """A long bone with flared ends and two knuckles at each end."""
    d = (p1 - p0).normalized()
    up = Z if abs(d.z) < 0.85 else d.orthogonal()
    s = d.cross(up).normalized()
    b.tube([p0.lerp(p1, t) for t in LB_T], [r * f for f in LB_R], name, bcol, n=6, up=up, mat=BONEM, capk=0.5)
    for e, sg in ((p0, -1), (p1, 1)):
        for k in (-1, 1):
            b.blob(e + s * k * r * 0.85 + d * sg * r * 0.2, d * r * 1.15, r * 1.05, r * 1.05, name, bcol, up=up, n=5, k=3, mat=BONEM)
    if strap:
        c = p0.lerp(p1, strap)
        b.tube([c - d * 0.02, c - d * 0.007, c + d * 0.007, c + d * 0.02], [r * 1.18, r * 1.38, r * 1.38, r * 1.18], name,
               lambda t, th, co: mix(CLOTH_D, CLOTH, ss(-0.5, 0.8, sin(th))), n=6, up=up, mat=CLOTHM, capk=0.1)

def build_bones(b):
    for i, (p0, p1, r, strap, lying) in enumerate(LBONES):
        longbone(b, p0, p1, r, 'lb%d' % i, strap)
    o, t = rad(GAP_A), tan_(GAP_A)                # ribs arching over the gap
    for k in range(4):
        dz = (k - 1.5) * 0.047
        p0 = GAP - t * 0.10 - o * 0.03 + Z * (dz + 0.03)
        p1 = GAP + t * 0.085 - o * 0.01 + Z * (dz - 0.03)
        mid = GAP + o * (0.085 - 0.012 * abs(k - 1.5)) - t * 0.01 + Z * (dz + 0.012)
        b.tube([p0, mid, p1], [0.012, 0.0125, 0.004], 'ribs', bcol, n=5, k=7, up=(o + Z * 0.6).normalized(), mat=BONEM, capk=1.2)

WING = [(0.006, -0.022), (0.016, 0.030), (0.055, 0.068), (0.125, 0.060), (0.100, 0.026), (0.092, -0.022), (0.068, 0.008), (0.052, -0.038),
        (0.034, -0.004), (0.014, -0.036)]

def icol(t, th, co):
    return mix(IRON_D, mix(IRON, IRON_L, ss(0.5, 1.0, sin(th))), ss(-0.6, 0.5, sin(th)))

def spear(b, p0, p1, wing, name):
    d = (p1 - p0).normalized()
    f = rad(CAM)                                  # the blade and the wings face the game camera
    u = d.cross(f).normalized()
    n = u.cross(d)
    h0 = p1 - d * 0.095
    b.tube([p0, h0], [0.009, 0.009], name, icol, n=5, up=n, mat=IRONM, capk=0.2)
    b.tube([h0 - d * 0.012, h0, h0 + d * 0.012], [0.009, 0.014, 0.009], name, icol, n=5, up=n, mat=IRONM, capk=0.2)
    b.tube([h0, h0 + d * 0.028, p1], [(0.007, 0.006), (0.021, 0.007), (0.0015, 0.0015)], name,
           lambda t, th, co: mix(IRON, IRON_L, abs(cos(th)) ** 2), n=4, up=n, mat=IRONM, capk=0.3)
    flat(b)
    if wing:
        pw = p0.lerp(p1, 0.80)
        b.tube([pw - d * 0.03, pw, pw + d * 0.03], [0.008, 0.015, 0.008], name, icol, n=5, up=n, mat=IRONM, capk=0.3)
        for s in (1, -1):
            loft(b, [[pw + u * (s * x) + d * y + n * z for x, y in WING] for z in (-0.004, 0.004)], name,
                 lambda i, j, co: mix(IRON_D, IRON, 0.3 + 0.7 * hsh(j, 2.0)), IRONM)
    else:
        b.tube([h0 - d * 0.03 - u * 0.022, h0 - d * 0.03 + u * 0.022], [0.005, 0.005], name, icol, n=4, up=n, mat=IRONM, capk=0.5)

def build_spears(b):
    for i, (p0, p1, w) in enumerate(SPEARS):
        spear(b, p0, p1, w, 'sp%d' % i)

def build_rags(b):
    """Tattered dark red cloth lying on the slope: a waving strip that ends in three pointed tails."""
    for i, ((az, r, ln, w), (top, dn, n, t)) in enumerate(zip(RAGS, RAGF)):
        ph = U(0, 6)
        def at(s, x, z):
            return top + dn * (ln * s) + t * x + n * (z + 0.010 * sin(5 * s + ph) * s + 0.006 * sin(40 * x + ph))
        def col(k, j, co, i=i):
            return mix(CLOTH, CLOTH_D, 0.2 + 0.6 * hsh(k, i) + (0.2 if j < 2 else 0.0))
        rows = []
        for k in range(4):
            s = k / 3 * 0.68
            hw = w / 2 * (1 - 0.12 * s + 0.08 * sin(7 * s + ph))
            rows.append([at(s, -hw, -0.003), at(s, hw, -0.003), at(s, hw, 0.004), at(s, -hw, 0.004)])
        loft(b, rows, 'rag%d' % i, col, CLOTHM)
        for k in range(3):
            x0, x1 = -w / 2 * 0.9 + k * w * 0.3, -w / 2 * 0.9 + (k + 1) * w * 0.3
            xm, s1 = (x0 + x1) / 2 + U(-0.006, 0.006), U(0.82, 1.0)
            loft(b, [[at(0.66, x0, -0.003), at(0.66, x1, -0.003), at(0.66, x1, 0.004), at(0.66, x0, 0.004)],
                     [at(s1, xm - 0.003, -0.002), at(s1, xm + 0.003, -0.002), at(s1, xm + 0.003, 0.003), at(s1, xm - 0.003, 0.003)]],
                 'rag%d' % i, lambda k_, j, co: mix(CLOTH, CLOTH_D, 0.4 + 0.5 * k_), CLOTHM)

def build(b):
    vert = b.vert
    lo, hi = V((9, 9, 9)), V((-9, -9, -9))
    def track(co, color, bone_, t):               # bounds of everything but the foundation, for the log
        if bone_ != 'found':
            for k in range(3):
                lo[k], hi[k] = min(lo[k], co[k]), max(hi[k], co[k])
        return vert(co, color, bone_, t)
    b.vert = track
    build_base(b)
    build_rocks(b)
    build_skulls(b)
    build_glow(b)
    build_bones(b)
    build_spears(b)
    build_rags(b)
    b.vert = vert
    print('UNIT heap bounds (without the foundation)', [round(x, 3) for x in lo], [round(x, 3) for x in hi], 'rocks', NROCK, 'crevice glows', NCR, flush=True)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ clips
ALL = [n for n in BONES if n != 'root']
EYES = [n for n in BONES if n.endswith('_eye')]
RUNES = [n for n in BONES if n.endswith('_rune')]
OFF = (0.01, 0.01, 0.01)
JAW_AX = SKM['s_top'][0].to_3x3() @ Y

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in ALL}, {n: (1.0, 1.0, 1.0) for n in ALL}

def axis_rot(ang, ax):
    return Matrix.Rotation(ang, 4, V(ax))

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, n in enumerate(EYES):
        sc[n] = uni(1 + 0.14 * sin(w + 1.3 * i))
    for i, n in enumerate(RUNES):
        sc[n] = uni(1.0 + 0.022 * sin(w + 2.1 * i + 0.7))
    for i in range(NCR):
        sc['ck%d' % i] = uni(1 + 0.24 * sin(w + 0.9 * i))
    sc['gap'] = uni(1 + 0.11 * sin(w + 1.0))
    for i, (top, dn, n, t) in enumerate(RAGF):
        fk['rag%d' % i] = (axis_rot(5 * D * sin(w + 1.6 * i), t) @ axis_rot(3 * D * sin(w + 1.1 * i + 0.8), n), (0, 0, 0))
    fk['jaw'] = (axis_rot(0.11 * (0.5 - 0.5 * cos(w)), JAW_AX), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72
DROPS = sorted([('rk%d' % i, 3 + 76 * c.z + 2.0 * hsh(i, 5.0)) for i, (c, *_ ) in enumerate(ROCKS)]
               + [(n, 5 + 76 * (SKM[n][0].translation.z - 0.03) + 1.5 * hsh(i, 6.0)) for i, (n, *_ ) in enumerate(SKULLS)], key=lambda d: d[1])

def grow(f, t0, dur, lo=0.02, over=1.12):
    return curve([(t0, lo, 's'), (t0 + dur * 0.7, over, 'o'), (t0 + dur, 1.0, 's')], f)

def hide(fk, sc, n):
    """The part waits as a speck inside the foundation."""
    fk[n] = (I4, (0, 0, 0.01 - BONES[n][0].z))
    sc[n] = OFF

def drop(fk, sc, n, f, t0, h=0.24, fall=4.5, k=0.0):
    """The part appears above its place, falls, lands with a small bounce; it tumbles a little on the way."""
    if f < t0:
        return hide(fk, sc, n)
    z = curve([(t0, h, 's'), (t0 + fall, 0.0, 'i'), (t0 + fall + 1.5, 0.012, 'o'), (t0 + fall + 3, 0.0, 'i')], f)
    hd = BONES[n][0]
    ax = tan_(atan2(hd.y, hd.x)) if hypot(hd.x, hd.y) > 0.01 else X
    fk[n] = (axis_rot(z * k, ax), (0, 0, z))
    sc[n] = uni(curve([(t0, 0.25, 's'), (t0 + 1.5, 1.0, 'o')], f))

def construct(f):
    fk, sc = rest()
    sc['core'] = (1.0, curve([(1, 0.03, 's'), (12, 0.30, 's'), (30, 0.72, 's'), (44, 1.0, 's')], f), 1.0)
    for i, (n, t0) in enumerate(DROPS):
        drop(fk, sc, n, f, t0, k=(2.5 if i % 2 else -2.5))
    for i in range(len(LBONES)):
        drop(fk, sc, 'lb%d' % i, f, 46 + 0.9 * i, h=0.20, fall=4.0, k=(4.0 if i % 2 else -4.0))
    if f < 51:
        sc['ribs'] = OFF
    else:
        sc['ribs'] = uni(grow(f, 51, 7, over=1.06))
    for i, (p0, p1, w) in enumerate(SPEARS):                                # the spears stab in along their shafts
        n, t0 = 'sp%d' % i, 52 + 2.0 * i
        if f < t0:
            hide(fk, sc, n)
        else:
            d = (p1 - p0).normalized()
            fk[n] = (I4, d * curve([(t0, 0.28, 's'), (t0 + 3, -0.02, 'i'), (t0 + 5, 0.0, 'o')], f))
            sc[n] = uni(curve([(t0, 0.3, 's'), (t0 + 1.2, 1.0, 'o')], f))
    for i in range(len(RAGS)):                                              # the rags unroll down the slope
        n, t0 = 'rag%d' % i, 58 + 1.5 * i
        if f < t0:
            hide(fk, sc, n)
        else:
            sc[n] = (1.0, curve([(t0, 0.03, 's'), (t0 + 5, 1.06, 'o'), (t0 + 7, 1.0, 's')], f), 1.0)
    # the glow comes last: the gap, the crevices, the eyes, the runes
    if f < 60:
        fk['gap'] = (I4, (0, 0, 0.0)); sc['gap'] = OFF
    else:
        sc['gap'] = uni(grow(f, 60, 6))
    for i in range(NCR):
        n, t0 = 'ck%d' % i, 62 + 0.32 * i
        if f < t0:
            fk[n] = (I4, tuple(V((0, 0, 0.06)) - BONES[n][0])); sc[n] = OFF
        else:
            sc[n] = uni(grow(f, t0, 4.5, over=1.2))
    for i, n in enumerate(EYES):
        t0 = 64.5 + 0.6 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 4, over=1.25))
    for i, n in enumerate(RUNES):
        t0 = 66.5 + 0.6 * i
        sc[n] = OFF if f < t0 else uni(curve([(t0, 0.88, 's'), (t0 + 4, 1.0, 's')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ burrowed mode
# The game draws opaque ground at z = 0. Burrowed, the whole cairn sits SINK lower under a heap of loose earth:
# only the top skull, the stones round it, the bone beside it and the bat-wing spear stand out, as in the artwork.
SINK = 0.20
SOIL, CLODS = 'zsoil', ['zsoil_clod1', 'zsoil_clod2', 'zsoil_clod3', 'zsoil_clod4']   # named to sort after 'sp3' (glTF sibling order)
MOUND_R, MOUND_H = (0.67, 0.66), 0.20
CLOD_FROM = [V((0.30 * cos(a), 0.30 * sin(a), 0.10)) for a in (0.9, 2.4, 3.9, 5.5)]
TOPS = [n for n in ALL if BONES[n][2] == 'root']                  # everything that stands on the ground itself
SLIDE = {'sp1': 0.22, 'sp2': 0.32, 'sp3': 0.24}                    # the small spears slip down their shafts, out of sight
ENTER, BIDLE, LEAVE = 36, 48, 30

HEAP_PROF = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]

def heap_height(r, h):
    """Height of the heap's dome at relative radius r."""
    for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
        if r1 <= r <= r0:
            return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
    return h if r < 0.5 else 0.0

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (copied from mortar_stag; rougher and higher than the
    kit's `mound`): a bumpy dome of radii rx (along X), ry and height h around the ground point c with a ragged
    outline, covered with `clumps` half-sunk clods of three tones between the relative radii `ring`, small ones at
    the rim. Metres. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the
    height is the second value."""
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    earth, light, dark = mats
    prof = HEAP_PROF
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), heap_height(min(r, 1.0), h) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk[SOIL] = (I4, (0, 0, 0))
    if grow <= 0:
        scales[SOIL] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales[SOIL] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def build_burrow(b):
    """The heap of earth over the burrowed cairn and four clods thrown up when it sinks, on bones of their own.
    They reach beyond the 1 x 1 footprint, as the artwork's heap does."""
    with extras(b):
        heap(b, SOIL, (0, 0, 0), MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=8, clumps=12, ring=(0.40, 1.0))
        clods(b, CLODS, (0, 0, 0), 0.56, 0.035, EARTH[:2])

def burrowed(fi, u, shake=0.0, w=0.0):
    """The Idle pose of frame fi, sunk by u (0 = standing, 1 = burrowed); shake (0..1) rattles the stones, skulls
    and bones against each other with phase w."""
    fk, foot, sc = idle(fi)
    for i, n in enumerate(TOPS):
        R, off = fk[n]
        off = V(off) + V((0.007 * shake * sin(w + 2.4 * i), 0.007 * shake * cos(w + 1.7 * i), -SINK * u + 0.006 * shake * sin(2 * w + i)))
        if n in SLIDE:
            off -= (BONES[n][1] - BONES[n][0]).normalized() * SLIDE[n] * u
        fk[n] = (R, tuple(off))
    return fk, foot, sc

def burrowed_enter(f):
    """From the first pose of Idle: the cairn shudders, its stones rattling, and sinks into the ground while the
    heap of earth grows over it and four clods fly up; the top skull and the tall spear stay out. Ends in the
    burrowed pose and holds."""
    u = curve([(5, 0, 's'), (30, 1, 's')], f)
    shake = curve([(0, 0, 's'), (4, 1, 's'), (25, 1, 's'), (33, 0, 's')], f)
    fk, foot, sc = burrowed(0, u, shake, 2 * pi * f / 4)
    earth(fk, sc, curve([(4, 0, 's'), (28, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, sc, nm, f, 6 + 4.5 * i, 9, CLOD_FROM[i], apex=0.36 + 0.06 * (i % 2))
    return fk, foot, sc

def burrowed_idle(f):
    """Loop in the burrowed pose: the Idle's pulsing glow and working jaw, the earth heaving a little."""
    fk, foot, sc = burrowed(f * IDLE / BIDLE, 1.0)
    earth(fk, sc, 1.0, 1.0 + 0.03 * sin(2 * pi * f / BIDLE))
    no_clods(fk, sc, f)
    return fk, foot, sc

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the cairn pushes up through it, rattling, the soil
    spreads flat and vanishes, and the cairn settles exactly into the first pose of Idle."""
    u = curve([(3, 1, 's'), (19, 0, 's')], f)
    shake = curve([(0, 0, 's'), (4, 1, 's'), (18, 1, 's'), (26, 0, 's')], f)
    fk, foot, sc = burrowed(0, u, shake, 2 * pi * f / 4)
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (17, 1.15, 's')], f)
    earth(fk, sc, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, sc, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.42 - 0.06 * (i % 2))
    return fk, foot, sc

# ------------------------------------------------------------------ paint views: the flanks differ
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

# Flow paints red glow onto the stone round the eyes, runes and crevices; those surfaces are bare at the start of
# Construct, so every strongly red texel of the stone, bone and iron (not the cloth) is turned grey after the bake.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index in (STONE, BONEM, IRONM):
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    a = np.asarray(im).astype(np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    red = (np.asarray(mask) > 0) & (r > 1.35 * g + 10) & (r > 1.6 * b_)
    v = 0.5 * (g + b_) + 0.12 * (r - g) + 4
    for c, k in ((0, 1.0), (1, 1.0), (2, 1.06)):
        a[..., c] = np.where(red, np.clip(v * k, 0, 255), a[..., c])
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('PAINT greyed', int(red.sum()), 'red texels on stone, bone and iron', flush=True)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('Dark grey stone skulls and near-black boulders, must stay dark, never pale or mid-grey; pale ivory bones and small bone skulls; '
        'dark crimson rags; dark iron spears. The black eye sockets and nose holes, the glowing red eyes, runes and red patches between the '
        'stones are exactly as rendered: keep their shapes and paint no red glow or halo onto the stone round them. Keep every skull, '
        'boulder, bone, spear and rag exactly where the render shows it. Add no parts, no ground, no light halos. ')
UNIT = dict(
    slug='grave_cairn',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grave_cairn_idle.png',
    describe='a gothic vampire grave cairn: a small conical heap of large skulls carved of dark grey cracked stone, piled with angular near-black boulders; a few small pale ivory bone skulls among them, pale long bones with knuckle ends lying across and sticking out, curved ribs over a red-glowing gap, some skulls with glowing red eyes or a red rune on the forehead, red glow in the crevices, dark crimson cloth rags and straps, and iron spears stuck into the heap, the tallest with an iron bat-wing crosspiece',
    paint_style='hand-painted dark gothic fantasy look: dark grey chiselled stone skulls with fine cracks, chipped facets and thin lighter worn edges; near-black charcoal angular boulders with flat chipped faces and thin lighter edges; ivory bone with brown shading and hairline cracks; dark worn iron; dark crimson torn cloth with folds. Very dark values with strong contrast between the dark stone and the pale bone. Matte stone, nothing shiny, no moss, no bright colours besides the red.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    frame=((0, 0, 0.45), 1.0),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Idle': dict(frames=IDLE, pose=hidden(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=hidden(construct)),
           'BurrowedEnter': dict(frames=ENTER, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE, pose=burrowed_idle, loop=True),
           'BurrowedLeave': dict(frames=LEAVE, pose=burrowed_leave)},
)
run(UNIT, __file__)
