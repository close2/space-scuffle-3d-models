"""Harmonic Recharge Dome (cosmic_enclave shield battery, footprint 2 x 2 cells = 2 x 2 m): a low round silver drum.
Its wall has a silver skirt, a dark violet band with a glowing zigzag line, pale panels with small diamonds and a
heavy silver rim. Inside the rim lies a dark violet trough with glowing circuit lines, and in its middle a raised
silver hub with a glowing violet pool and four clusters of violet crystals. Eight ribs cross the trough: four wide
buttresses on the diagonals that fold over the rim and run down the wall with glowing diamonds, and four glowing
capsules toward the front (+X, a pylon with a crystal in a niche), the back (a pylon with two diamonds) and the two
flanks (a spire tower with a crystal outside the wall).
Run: ../../kit/unit.sh buildings/harmonic_recharge_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
The crystals, gems, lines and the pool are unpainted emissive materials that take their tones from vertex colours.
Idle: the pool's two line patterns turn against each other, a ring of light runs from the hub out to the rim, the
crystal clusters bob, and a pulse goes round the capsules and the gems once per loop.
Construct: from the bare drum the pylons and towers push out of the wall, the buttresses grow in from the rim, the
hub rises, the capsules connect, the pool lights, the crystals grow, then the lines and the gems light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import hypot

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.68, 0.69, 0.74); SILVER_L = L(0.92, 0.93, 0.96); SILVER_D = L(0.36, 0.36, 0.44)
PANEL = L(0.88, 0.88, 0.91); DARK = L(0.15, 0.11, 0.22); FLOOR = L(0.25, 0.13, 0.40); BANDV = L(0.24, 0.11, 0.40)
PUR = L(0.46, 0.27, 0.66)
CR_DEEP = L(0.34, 0.14, 0.72); CR_MID = L(0.60, 0.26, 0.90); CR_BRIGHT = L(0.80, 0.48, 1.0)
GEM_D = L(0.40, 0.10, 0.74); GEM_L = L(0.72, 0.34, 0.98)
LINE_D = L(0.48, 0.13, 0.80); LINE_L = L(0.72, 0.30, 0.98)
POOL_HOT = L(0.98, 0.74, 1.0)
PLATE, CRYSTAL, GEM, LINE, POOL = range(5)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.35),
    dict(name='Crystal', emit=0.4, rough=0.25, paint=False),     # tones from vertex colours
    dict(name='Gem', emit=0.45, rough=0.25, paint=False),         # diamonds and capsules
    dict(name='Line', emit=0.6, rough=0.4, paint=False),         # thin glowing lines
    dict(name='Pool', emit=0.42, rough=0.3, paint=False),        # the pool in the hub
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
ZS = 0.87                                     # every height below is in layout metres; the model and its bones are squashed by this
Z_FLOOR, Z_RIM, Z_HUB = 0.52, 0.58, 0.66      # the trough's floor, the rim's top and the hub's top
R_WALL, R_RIM0, R_HUB, R_POOL = 0.835, 0.73, 0.45, 0.228   # panel wall, the rim's inner edge, hub wall, pool
R_CLUS = 0.31                                 # the crystal clusters stand on the hub at this radius
R_TOWER = 0.898                               # the flank towers' axes
R_WAVE = 0.432                                # the ring of light rests inside the hub wall
DIAG = [45 * D + i * pi / 2 for i in range(4)]   # buttresses
MAIN = [i * pi / 2 for i in range(4)]            # front, left flank, back, right flank
# one crystal cluster: (angle offset in degrees, radius, height, thickness)
CLUSTERS = (
    [(0, 0.31, 0.19, 0.042), (-16, 0.30, 0.135, 0.032), (15, 0.305, 0.125, 0.030), (-7, 0.365, 0.065, 0.019), (8, 0.37, 0.055, 0.017)],
    [(-9, 0.30, 0.165, 0.036), (7, 0.325, 0.185, 0.038), (-22, 0.335, 0.10, 0.026), (20, 0.30, 0.115, 0.027)],
    [(0, 0.31, 0.18, 0.042), (-15, 0.305, 0.12, 0.030), (16, 0.30, 0.14, 0.032), (-8, 0.37, 0.055, 0.017), (7, 0.365, 0.07, 0.019)],
    [(9, 0.30, 0.165, 0.036), (-7, 0.325, 0.185, 0.038), (22, 0.335, 0.10, 0.026), (-20, 0.30, 0.115, 0.027)],
)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('hub', (0, 0, 0.50), (0, 0, 0.60), 'root')
bone('core', (0, 0, 0.635), (0, 0, 0.735), 'hub')
bone('maze', (0, 0, 0.64), (0, 0, 0.74), 'core')
bone('maze2', (0, 0, 0.64), (0, 0, 0.74), 'core')
bone('wave', (0, 0, 0.50), (0, 0, 0.60), 'root')
bone('lines', (0, 0, 0.45), (0, 0, 0.55), 'root')
bone('band', (0, 0, 0.10), (0, 0, 0.20), 'root')
bone('pgems', (0, 0, 0.30), (0, 0, 0.40), 'root')
for i, a in enumerate(MAIN):
    bone('clus%d' % i, P(R_CLUS, a, 0.635), P(R_CLUS, a, 0.735), 'hub')
    bone('rib%d' % i, P(0.80, a, 0.555), P(0.90, a, 0.555), 'root')
    bone('cap%d' % i, P(0.57, a, 0.592), P(0.67, a, 0.592), 'rib%d' % i)
    bone('gr%d' % i, P(0.80, a, 0.62), P(0.80, a, 0.72), 'rib%d' % i)
    if i % 2:
        bone('pyl%d' % i, P(0.85, a, 0.03), P(0.85, a, 0.13), 'root')
        bone('tc%d' % i, P(R_TOWER, a, 0.20), P(R_TOWER, a, 0.30), 'pyl%d' % i)
    else:
        bone('pyl%d' % i, P(0.82, a, 0.30), P(0.92, a, 0.30), 'root')
        bone('gp%d' % i, P(0.90, a, 0.47), P(1.00, a, 0.47), 'pyl%d' % i)
bone('niche', P(0.92, 0, 0.09), P(0.92, 0, 0.19), 'pyl0')
bone('gq', P(0.90, pi, 0.20), P(1.00, pi, 0.20), 'pyl2')
for i, a in enumerate(DIAG):
    bone('but%d' % i, P(0.80, a, 0.40), P(0.90, a, 0.40), 'root')
    bone('gt%d' % i, P(0.80, a, 0.59), P(0.80, a, 0.69), 'but%d' % i)
    bone('gw%d' % i, P(0.87, a, 0.33), P(0.97, a, 0.33), 'but%d' % i)

for _n, (_h, _t, _p) in list(BONES.items()):
    BONES[_n] = (V((_h.x, _h.y, _h.z * ZS)), V((_t.x, _t.y, _t.z * ZS)), _p)

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def ribbon(b, pts, nrm, w, bone_, color, mat=LINE, closed=False):
    """A flat strip of half width w through pts, lying in the surface with normal nrm (one vector, or one per
    point). color is a tuple or fn(t along the strip)."""
    pts = [V(p) for p in pts]
    m = len(pts)
    ns = [V(n).normalized() for n in nrm] if isinstance(nrm, list) else [V(nrm).normalized()] * m
    cf = color if callable(color) else (lambda t: color)
    ln = [0.0]
    for p0, p1 in zip(pts, pts[1:]):
        ln.append(ln[-1] + (p1 - p0).length)
    b.charts.append([2 * w, ln[-1] + 1e-3, []])
    rows = []
    for i, p in enumerate(pts):
        if closed:
            tg = pts[(i + 1) % m] - pts[i - 1]
        else:
            tg = pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]
        s = tg.cross(ns[i]).normalized() * w
        c = cf(i / max(m - 1, 1))
        rows.append((b.vert(p - s, c, bone_, 0.0), b.vert(p + s, c, bone_, 0.0)))
    for i in range(m if closed else m - 1):
        j = (i + 1) % m
        l0, l1 = ln[i], ln[i] + (pts[j] - pts[i]).length
        uv = ((0, l0), (2 * w, l0), (2 * w, l1), (0, l1))
        b.face((rows[i][0], rows[i][1], rows[j][1], rows[j][0]), uv, mat, uv)

def arc(r, a0, a1, z, step=7 * D):
    """Points on a level circular arc."""
    n = max(2, int(abs(a1 - a0) / step) + 1)
    return [P(r, a0 + (a1 - a0) * i / n, z) for i in range(n + 1)]

def gem(b, p, n, up, a, c, frame_bone, gem_bone, frame=SILVER):
    """A glowing diamond-shaped gem, a across and c along `up` (half sizes), in a raised silver setting on a surface
    through p with normal n."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.03, p + n * 0.012, p + n * 0.02], [(a * 1.6, c * 1.5), (a * 1.6, c * 1.5), (a * 1.25, c * 1.25)], frame_bone,
           lambda t, th, co: mix(frame, SILVER_L, t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.008, p + n * 0.024, p + n * 0.042], [(a, c), (a, c), (a * 0.42, c * 0.42)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.75 + 0.25 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

def crystal(b, base, axis, h, r, bone_, seed, mat=CRYSTAL):
    """A six-sided pointed crystal: deep violet at the foot, paler toward the point, each side a different tone."""
    base, axis = V(base), V(axis).normalized()
    def col(t, th, co):
        x = 0.10 + 0.62 * t + 0.30 * sin(th * 2 + seed * 6.3) + 0.12 * sin(th + seed * 2.1)
        return mix(mix(CR_DEEP, CR_MID, x / 0.45), CR_BRIGHT, (x - 0.45) / 0.5)
    b.tube([base - axis * 0.012, base + axis * h * 0.30, base + axis * h * 0.66, base + axis * h],
           [(r, r * 0.9), (r * 1.25, r * 1.12), (r * 1.2, r * 1.08), (0.003, 0.003)], bone_, col, n=6,
           up=axis.orthogonal().lerp(axis.cross(X), hsh(seed, 4)), mat=mat, caps=(False, False))
    flat(b)

def tube_top(pts, radii, up, lift=0.004):
    """The line along the top of a tube as Builder.tube lays it out, lifted a little."""
    pts, out = [V(p) for p in pts], []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        n = (up - tg * up.dot(tg)).normalized()
        out.append(p + n * (radii[i][1] + lift))
    return out

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m (colour functions still see
    the untransformed position)."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

# ------------------------------------------------------------------ model
def build_drum(b):
    """The wall, the rim and the trough's floor: one solid, the bare base of the Construct clip."""
    def col(t, th, co):
        r, z = hypot(co.x, co.y), co.z
        if r < R_RIM0 + 0.005 and z > 0.5:                       # the trough: darker toward the hub, black under it
            if z > Z_FLOOR + 0.01:
                return SILVER
            return DARK if r < 0.40 else mix(FLOOR, DARK, 0.55 * ss(0.62, 0.46, r) + 0.25 * (0.5 + 0.5 * cos(8 * th)))
        if z < 0.072:
            return mix(SILVER_D, SILVER, ss(0.0, 0.06, z))
        if z < 0.158:
            return BANDV
        if z < 0.198:
            return SILVER_L
        if z < 0.465:
            return mix(PANEL, SILVER, 0.5 * ss(0.30, 0.21, z) + 0.25 * (0.5 + 0.5 * cos(16 * th)))
        return mix(SILVER, SILVER_L, ss(0.47, 0.57, z))
    prof = [(0.012, 0.0), (0.88, 0.0), (0.88, 0.05), (0.865, 0.07), (0.84, 0.075), (0.84, 0.155), (0.875, 0.16), (0.875, 0.195),
            (0.845, 0.205), (R_WALL, 0.46), (0.868, 0.47), (0.875, 0.545), (0.852, Z_RIM), (0.765, Z_RIM), (R_RIM0, 0.562),
            (R_RIM0, Z_FLOOR), (0.012, Z_FLOOR)]
    lathe(b, prof, 'root', col, n=96)
    # the glowing zigzag line in the violet band
    pts, n = [], 160
    for i in range(n):
        a = 2 * pi * i / n
        u = (i % 10) / 10
        z = 0.094 + 0.042 * (ss(0.3, 0.5, u) - ss(0.8, 1.0, u))
        pts.append(P(0.8435, a, z))
    ribbon(b, pts, [V((p.x, p.y, 0)) for p in pts], 0.0065, 'band', lambda t: mix(LINE_D, LINE_L, 0.5 + 0.5 * sin(t * 2 * pi * 8)), closed=True)
    for i in range(8):   # a small diamond on each wall panel, between two engraved arcs
        a = 22.5 * D + i * pi / 4
        for s in (-1, 1):
            c, k = a + s * 9.5 * D, 13
            pts = [P(0.0, 0, 0.215 + 0.235 * j / k) for j in range(k + 1)]
            pts = [P(0.849 - 0.01 * (p.z - 0.215) / 0.235, c - s * 7.5 * D * sin(pi * j / k), p.z) for j, p in enumerate(pts)]
            ribbon(b, pts, [V((p.x, p.y, 0)) for p in pts], 0.0055, 'root', SILVER_D, mat=PLATE)
        gem(b, P(R_WALL + 0.004, a, 0.325), rad(a), Z, 0.036, 0.046, 'root', 'pgems', frame=SILVER_L)

def build_floor_lines(b):
    """Glowing circuit lines on the trough's floor, three and a node in each of the eight sectors."""
    z = Z_FLOOR + 0.004
    for i in range(8):
        a, s = 22.5 * D + i * pi / 4, (1 if i % 2 == 0 else -1)
        tone = lambda t, i=i: mix(LINE_D, LINE_L, 0.35 + 0.65 * abs(sin(t * 5 + i)))
        for path in ([(-7.5, 0.455), (-7.5, 0.545), (-4.0, 0.585), (-4.0, 0.725)],
                     [(7.0, 0.455), (7.0, 0.50), (10.0, 0.54), (10.0, 0.62), (7.5, 0.66), (7.5, 0.725)],
                     [(0.5, 0.455), (0.5, 0.575)], [(1.5, 0.655), (1.5, 0.725)]):
            ribbon(b, [P(r, a + s * da * D, z) for da, r in path], Z, 0.0065, 'lines', tone)
        c = P(0.602, a + s * 0.8 * D, z)
        ribbon(b, [c + rad(k * pi / 5) * 0.022 for k in range(10)], Z, 0.0055, 'lines', LINE_L, closed=True)

def build_hub(b):
    def col(t, th, co):
        r, z = hypot(co.x, co.y), co.z
        if r < 0.235:
            return DARK
        if z < 0.60:
            return mix(SILVER_D, SILVER, ss(0.50, 0.60, z))
        return mix(SILVER, SILVER_L, ss(0.44, 0.30, r))
    lathe(b, [(0.012, 0.50), (R_HUB, 0.50), (R_HUB, 0.605), (0.435, 0.628), (0.395, Z_HUB), (0.238, Z_HUB), (R_POOL, 0.646), (0.012, 0.646)],
          'hub', col, n=48)
    lathe(b, [(0.397, 0.6635), (0.4385, 0.629), (0.432, 0.622), (0.39, 0.657)], 'hub',                   # the glowing chamfer
          lambda t, th, co: mix(GEM_D, CR_MID, 0.5 + 0.5 * cos(8 * th)), n=48, mat=GEM)
    for i in range(8):   # a glowing arch in the hub's wall between the ribs
        a = 22.5 * D + i * pi / 4
        w, r = 6.0 * D, R_HUB + 0.003
        pts = [P(r, a - w, 0.525), P(r, a - w, 0.56)] + [P(r, a - w * cos(k * pi / 6), 0.56 + 0.03 * sin(k * pi / 6)) for k in range(1, 6)] \
            + [P(r, a + w, 0.56), P(r, a + w, 0.525)]
        ribbon(b, pts, [V((p.x, p.y, 0)) for p in pts], 0.006, 'hub', LINE_D)
    for i, a in enumerate(DIAG):   # the buttresses' ridges across the hub's top, with a glowing line between them
        box(b, P(0.243, a, Z_HUB), P(0.405, a, Z_HUB), 0.042, 0.012, 'hub', edge(SILVER, SILVER_L, 0.6), Z, e=5, n=8)
        ribbon(b, [P(0.235, a, Z_HUB + 0.0165), P(0.40, a, Z_HUB + 0.0165)], Z, 0.009, 'hub', LINE_L)

def pool_z(r):
    """Height of the pool's slightly domed surface at radius r."""
    return 0.664 - 0.016 * (r / R_POOL) ** 2

def build_pool(b):
    def col(t, th, co):
        r = hypot(co.x, co.y) / R_POOL
        x = r + 0.08 * sin(3 * th + r * 5) + 0.04 * sin(7 * th)
        return mix(mix(POOL_HOT, CR_BRIGHT, x / 0.16), mix(CR_MID, CR_DEEP, (x - 0.62) / 0.38), ss(0.25, 0.75, x))
    rs = [0.012, 0.035, 0.07, 0.105, 0.14, 0.175, 0.205, R_POOL]
    lathe(b, [(r, pool_z(r)) for r in rs] + [(R_POOL, 0.632), (0.012, 0.632)], 'core', col, n=32, mat=POOL)
    lay = lambda pts: [V((p.x, p.y, pool_z(hypot(p.x, p.y)) + 0.003)) for p in pts]
    for k in range(4):   # two line patterns with four-fold symmetry, which turn against each other in Idle
        a = k * pi / 2
        ribbon(b, lay(arc(0.075, a - 32 * D, a + 32 * D, 0)), Z, 0.006, 'maze', LINE_L)
        ribbon(b, lay([P(0.075, a + 32 * D, 0), P(0.125, a + 32 * D, 0)]), Z, 0.005, 'maze', LINE_L)
        ribbon(b, lay(arc(0.185, a + 8 * D, a + 62 * D, 0)), Z, 0.006, 'maze', LINE_L)
        ribbon(b, lay([P(0.185, a + 62 * D, 0), P(0.222, a + 62 * D, 0)]), Z, 0.005, 'maze', LINE_L)
        ribbon(b, lay(arc(0.13, a + 40 * D, a + 100 * D, 0)), Z, 0.006, 'maze2', LINE_L)
        ribbon(b, lay([P(0.13, a + 40 * D, 0), P(0.185, a + 40 * D, 0)]), Z, 0.005, 'maze2', LINE_L)
        ribbon(b, lay([P(0.13, a + 100 * D, 0), P(0.03, a + 100 * D, 0)]), Z, 0.005, 'maze2', POOL_HOT)

def build_clusters(b):
    for i, a in enumerate(MAIN):
        for j, (da, r, h, th) in enumerate(CLUSTERS[i]):
            aa = a + da * D
            axis = Z + rad(aa) * (0.10 + 0.10 * hsh(i, j)) + tng(aa) * 0.012 * da
            crystal(b, P(r, aa, Z_HUB - 0.004), axis, h, th, 'clus%d' % i, hsh(i, j, 2))

def build_wave(b):
    ribbon(b, arc(R_WAVE, 0, 2 * pi, Z_FLOOR + 0.007, step=7.5 * D)[:-1], Z, 0.007, 'wave', LINE_L, closed=True)

def build_buttress(b, i, a):
    bn = 'but%d' % i
    # the rib across the trough, from the hub's top down to the rim
    pts = [P(0.40, a, 0.652), P(0.46, a, 0.612), P(0.53, a, 0.578), P(0.63, a, 0.570), P(0.745, a, 0.578)]
    rr = [(0.06, 0.026), (0.075, 0.04), (0.095, 0.052), (0.125, 0.056), (0.155, 0.05)]
    b.tube(pts, rr, bn, edge(SILVER, SILVER_L, 0.72), n=12, up=Z, e=5, capk=0.05)
    top = tube_top(pts, rr, Z)
    ribbon(b, top, Z, 0.013, bn, lambda t: mix(LINE_L, LINE_D, t))
    for s in (-1, 1):   # a ridge along each edge
        b.tube([p + tng(a) * s * (r[0] - 0.018) - Z * 0.004 for p, r in zip(top, rr)], [(0.016, 0.013)] * len(top), bn,
               mix(SILVER, SILVER_L, 0.7), n=6, up=Z, capk=0.3)
    # the plate over the rim and the panel down the wall
    box(b, P(0.70, a, 0.588), P(0.905, a, 0.588), 0.155, 0.032, bn, edge(SILVER, SILVER_L, 0.8), Z, e=6, n=12)
    wp = [P(0.872, a, 0.612), P(0.872, a, 0.46), P(0.866, a, 0.30), P(0.888, a, 0.13), P(0.925, a, 0.05), P(0.925, a, 0.0)]
    wr = [(0.155, 0.036), (0.158, 0.036), (0.165, 0.036), (0.18, 0.04), (0.19, 0.04), (0.19, 0.04)]
    def wall(t, th, co):
        return mix(mix(SILVER, SILVER_D, 0.45 * ss(0.30, 0.02, co.z)), SILVER_L, ss(0.80, 0.98, abs(cos(th))))
    b.tube(wp, wr, bn, wall, n=12, up=rad(a), e=6, caps=(True, False), capk=0.05)
    gem(b, P(0.805, a, 0.618), Z, rad(a), 0.05, 0.072, bn, 'gt%d' % i)
    for s in (-1, 1):   # an engraved half circle on the plate beside the gem
        c = P(0.80, a, 0.6225) + tng(a) * s * 0.15
        ribbon(b, [c + (rad(a) * cos(q) - tng(a) * s * sin(q)) * 0.062 for q in [pi * j / 8 for j in range(9)]], Z, 0.005, bn, SILVER_D, mat=PLATE)
    gem(b, P(0.904, a, 0.335), rad(a), Z, 0.05, 0.092, bn, 'gw%d' % i)
    face = lambda z: (0.905 if z > 0.30 else 0.905 + (0.30 - z) / 0.17 * 0.025 if z > 0.13 else 0.93 + (0.13 - z) / 0.08 * 0.037) + 0.004
    for s in (-1, 1):   # a glowing strip along each edge of the panel's lower half
        path = [(0.285, 0.085), (0.235, 0.118), (0.13, 0.135), (0.05, 0.148), (0.012, 0.148)]
        ribbon(b, [P(face(z), a, z) + tng(a) * s * off for z, off in path], rad(a) + Z * 0.2, 0.0085, bn, lambda t: mix(LINE_L, GEM_D, t))

def build_rib(b, i, a):
    """A glowing capsule across the trough and the block on the rim it ends in."""
    bn, z = 'rib%d' % i, 0.592
    cyl(b, P(0.43, a, z), P(0.505, a, z), 0.072, bn, edge(SILVER, SILVER_L, 0.6), Z, n=16)
    cyl(b, P(0.50, a, z), P(0.65, a, z), 0.022, bn, DARK, Z, n=8)
    b.tube([P(0.502, a, z), P(0.53, a, z), P(0.575, a, z), P(0.62, a, z), P(0.648, a, z)], [0.058] * 5, 'cap%d' % i,
           lambda t, th, co: mix(mix(GEM_D, CR_DEEP, 0.4), GEM_L, ss(0.1, 0.95, sin(th)) * (0.55 + 0.45 * sin(pi * t))),
           n=16, up=Z, mat=GEM, caps=(False, False))
    cyl(b, P(0.645, a, z), P(0.735, a, z), 0.072, bn, edge(SILVER, SILVER_L, 0.6), Z, n=16)
    box(b, P(0.69, a, 0.60), P(0.905, a, 0.60), 0.108, 0.042, bn, edge(SILVER, SILVER_L, 0.75), Z, e=6, n=12)
    gem(b, P(0.80, a, 0.64), Z, rad(a), 0.046, 0.062, bn, 'gr%d' % i)

def build_pylon(b, i, a):
    """Front and back: a slab down the wall on a foot. The front one holds a crystal in a dark niche."""
    bn = 'pyl%d' % i
    pts = [P(0.872, a, 0.64), P(0.872, a, 0.46), P(0.878, a, 0.26), P(0.893, a, 0.07), P(0.893, a, 0.0)]
    rr = [(0.10, 0.04), (0.105, 0.04), (0.112, 0.045), (0.122, 0.05), (0.122, 0.05)]
    b.tube(pts, rr, bn, lambda t, th, co: mix(mix(SILVER, SILVER_D, 0.4 * ss(0.3, 0.05, co.z)), SILVER_L, ss(0.80, 0.98, abs(cos(th)))),
           n=12, up=rad(a), e=6, caps=(True, False), capk=0.05)
    box(b, P(0.86, a, 0.036), P(0.998, a, 0.036), 0.128, 0.036, bn, edge(SILVER, SILVER_L, 0.75), Z, e=6, n=12)
    gem(b, P(0.9135, a, 0.47), rad(a), Z, 0.042, 0.07, bn, 'gp%d' % i)
    if i == 0:
        box(b, P(0.90, a, 0.185), P(0.9375, a, 0.185), 0.058, 0.108, bn,
            lambda t, th, co: DARK if t > 0.5 else SILVER_D, Z, e=3.2, n=14, bev=0.05)
        crystal(b, P(0.951, a, 0.085), Z, 0.185, 0.043, 'niche', 0.37)
    else:
        gem(b, P(0.9285, a, 0.20), rad(a) + Z * 0.06, Z, 0.045, 0.085, bn, 'gq')

def build_tower(b, i, a):
    """A flank: a round tower outside the wall that holds a crystal and ends in a needle with a glowing neck."""
    bn, c = 'pyl%d' % i, P(R_TOWER, a, 0)
    up = rad(a)
    at = lambda z: c + Z * z
    sil = lambda t, th, co: mix(SILVER, SILVER_L, 0.5 + 0.5 * cos(th - 0.6))
    cyl(b, at(0.0), at(0.062), 0.098, bn, lambda t, th, co: mix(SILVER_D, SILVER, t), up, n=14)
    b.tube([at(0.06), at(0.10), at(0.20), at(0.215)], [0.088, 0.072, 0.066, 0.06], bn, sil, n=12, up=up, caps=(False, True), capk=0.05)
    for s in (-1, 1):   # the two posts beside the crystal
        box(b, at(0.20) + tng(a) * s * 0.06, at(0.375) + tng(a) * s * 0.06, 0.015, 0.035, bn, edge(SILVER, SILVER_L, 0.6), up, e=5, n=8)
    crystal(b, at(0.205) + rad(a) * 0.004, Z, 0.165, 0.04, 'tc%d' % i, 0.61 + i)
    cyl(b, at(0.36), at(0.415), 0.074, bn, sil, up, n=14)
    b.tube([at(0.41), at(0.44), at(0.49)], [0.058, 0.044, 0.04], bn, sil, n=10, up=up, caps=(False, True), capk=0.05)
    b.tube([at(0.485), at(0.52), at(0.56)], [0.03] * 3, bn, lambda t, th, co: mix(GEM_D, GEM_L, 0.4 + 0.6 * sin(pi * t)),
           n=10, up=up, mat=GEM, caps=(False, False))
    cyl(b, at(0.555), at(0.59), 0.043, bn, sil, up, n=10)
    b.tube([at(0.588), at(0.62), at(0.74)], [0.024, 0.015, 0.005], bn, mix(SILVER, SILVER_L, 0.6), n=8, up=up, capk=1.0)

def build(b):
    with moved(b, Matrix.Diagonal((1, 1, ZS, 1))):
        build_drum(b)
        build_floor_lines(b)
        build_hub(b)
        build_pool(b)
        build_clusters(b)
        build_wave(b)
        for i, a in enumerate(DIAG):
            build_buttress(b, i, a)
        for i, a in enumerate(MAIN):
            build_rib(b, i, a)
            (build_tower if i % 2 else build_pylon)(b, i, a)

# ------------------------------------------------------------------ clips
N4 = range(4)
RING_GEMS = [('gr%d' % i, MAIN[i]) for i in N4] + [('gt%d' % i, DIAG[i]) for i in N4] + [('gw%d' % i, DIAG[i]) for i in N4] \
    + [('gp0', 0.0), ('gp2', pi), ('gq', pi)]
SCALED = ['hub', 'core', 'wave', 'band', 'pgems', 'niche', 'tc1', 'tc3'] + [n for n, _ in RING_GEMS] \
    + ['%s%d' % (p, i) for p in ('clus', 'rib', 'cap', 'pyl', 'but') for i in N4]
MOVED = ['maze', 'maze2', 'wave', 'lines'] + ['clus%d' % i for i in N4]
OFF = (0.02, 0.02, 0.02)
WAVE_OUT = 0.746 / R_WAVE         # the ring of light ends inside the rim

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['maze'] = (Rz(pi / 2 * f / IDLE), (0, 0, 0))
    fk['maze2'] = (Rz(-pi / 2 * f / IDLE), (0, 0, 0))
    sc['core'] = (1.0, 1 + 0.2 * (1 - cos(w)), 1.0)          # the pool swells a little and never sinks below its rim
    # the ring of light leaves the hub, runs out to the rim, sinks under the floor there and comes back unseen
    s = curve([(0, 1.0, 's'), (4, 1.0, 's'), (36, WAVE_OUT, 'i'), (40, WAVE_OUT, 's'), (45, 1.0, 's'), (48, 1.0, 's')], f)
    sc['wave'] = (s, 1.0, s)
    fk['wave'] = (I4, (0, 0, curve([(36, 0.0, 's'), (39, -0.04, 's'), (45, -0.04, 's'), (47, 0.0, 's')], f)))
    for i in N4:
        ph = w - MAIN[i]
        fk['clus%d' % i] = (I4, (0, 0, 0.012 * sin(ph)))
        sc['clus%d' % i] = uni(1 + 0.05 * sin(ph + 0.9))
        p = 1 + 0.16 * max(0.0, cos(ph)) ** 4
        sc['cap%d' % i] = (p, 1.0, p)
    for n, a in RING_GEMS:                                   # a pulse goes round the gems
        sc[n] = uni(1 + 0.25 * max(0.0, cos(w - a - 0.6)) ** 4)
    sc['niche'] = uni(1 + 0.05 * sin(2 * w))
    sc['tc1'] = uni(1 + 0.05 * sin(2 * w + 1.0))
    sc['tc3'] = uni(1 + 0.05 * sin(2 * w + 2.0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, i in enumerate((0, 1, 3, 2)):                     # pylons and towers push out of the wall
        sc['pyl%d' % i] = uni(grow(f, 1 + 3 * k, 9))
    for i in N4:                                             # the buttresses grow in from the rim
        sc['but%d' % i] = uni(grow(f, 9 + 3 * i, 10))
    sc['hub'] = (1.0, grow(f, 20, 10), 1.0)                  # the hub rises out of the floor
    fk['wave'] = (I4, (0, 0, curve([(30, -0.04, 's'), (34, 0.0, 's')], f)))   # the ring of light waits under the floor
    for i in N4:                                             # the capsules' housings connect hub and rim
        sc['rib%d' % i] = uni(grow(f, 28 + 2 * i, 8))
        s = grow(f, 44 + 2 * i, 6, 0.3)                      # and their glow swells out of the dark core
        sc['cap%d' % i] = (s, 1.0, s)
    s = grow(f, 36, 8)                                       # the pool spreads from the middle
    sc['core'] = (s, 1.0, s)
    for i in N4:                                             # the crystals grow out of the hub
        sc['clus%d' % i] = uni(grow(f, 40 + 3 * i, 9))
    fk['lines'] = (I4, (0, 0, curve([(50, -0.03, 's'), (57, 0.0, 's')], f)))   # the circuit lines surface
    s = curve([(52, 0.95, 's'), (59, 1.0, 's')], f)          # the zigzag line and the panel diamonds come out of the wall
    sc['band'] = (s, 1.0, s)
    s = curve([(55, 0.92, 's'), (62, 1.0, 's')], f)
    sc['pgems'] = (s, 1.0, s)
    for k, (n, a) in enumerate(sorted(RING_GEMS, key=lambda g: g[1])):   # the gems light one after the other
        t0 = 56 + 0.8 * k
        sc[n] = uni(curve([(t0, 0.02, 's'), (t0 + 2, 1.25, 'o'), (t0 + 4, 1.0, 's')], f))
    for k, n in enumerate(('niche', 'tc1', 'tc3')):
        sc[n] = uni(grow(f, 60 + 2 * k, 7))
    return fk, planted, sc

NOTE = ('The crystals, the diamond gems, the round pool in the middle, the capsules and all thin lines glow violet exactly as rendered: '
        'keep their shapes and paint nothing over them. Keep the dark violet trough and the dark violet band dark. Add no parts.')

UNIT = dict(
    slug='harmonic_recharge_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/harmonic_recharge_dome_idle.png',
    describe='an alien psionic shield battery: a low round drum of polished silver metal with a heavy silver rim, pale grey wall panels engraved with arcs, a dark violet band with a glowing zigzag line above a silver skirt, eight silver ribs over a dark violet trough with glowing violet circuit lines, and a raised silver hub with a glowing violet pool and clusters of glowing violet crystals; wide silver buttresses with glowing violet diamond gems, a front pylon with a violet crystal in a niche and two small spire towers on the flanks',
    paint_style='smooth polished alien silver metal with bevelled edges, engraved fine arcs and circles on the pale grey panels and plates, dark violet enamel in the trough and in the lower band, glowing violet diamond gems, crystals and lines. Strong contrast between bright silver, pale grey and dark violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
