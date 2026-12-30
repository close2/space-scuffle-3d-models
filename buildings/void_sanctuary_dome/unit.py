"""Void Sanctuary Dome (cosmic_enclave shadow cloister, footprint 2 x 2 cells = 2 x 2 m, about 1.8 m tall): an open
gothic cloister of dark steel on a round stepped platform. Six square pinnacles with glowing gems stand on the rim;
flying buttresses lean from them onto the six piers of a hexagonal arcade of tall pointed arches, and six heavy
ribs rise from the piers to a pointed apex (three lighter ribs fill the rear). In the middle a stepped dais carries
a glowing pool, a cluster of violet crystals and a floating crystal inside two thin swirl rings.
The bays: 0 (+X, the front) is open above a raised plinth step; +-60 degrees are open above a flight of steps (the
game camera looks into the -60 bay, straight at the crystals); +-120 hold a low pointed arch; the rear bay holds a
parapet wall.
The model is mirror-symmetric about the XZ plane except for the unpainted crystals.
Run: ../../kit/unit.sh buildings/void_sanctuary_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
Idle: the floating crystal bobs, sways and pulses, the swirl rings turn, motes circle inside the arcade, the cluster
and the pool breathe and a pulse runs round the arch gems.
Construct: from the bare platform and dais the pinnacles grow out of the rim, the rear wall and the piers rise out
of the floor, the low arches and buttresses swing out of the pinnacles, the tall arches out of the piers, the ribs
climb to the apex, the pool lights, the crystals grow and the floating crystal rises out of the pool."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import acos, asin

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.50, 0.51, 0.57); STEEL_L = L(0.74, 0.75, 0.81); STEEL_D = L(0.30, 0.30, 0.38)
PANEL = L(0.16, 0.14, 0.22); PANEL_V = L(0.24, 0.17, 0.36)
STONE = L(0.31, 0.31, 0.38); STONE_L = L(0.42, 0.42, 0.50); JOINT = L(0.19, 0.18, 0.25); FLOOR_GLOW = L(0.56, 0.38, 0.80)
CR_DEEP = L(0.30, 0.12, 0.66); CR_MID = L(0.64, 0.28, 0.92); CR_BRIGHT = L(0.96, 0.78, 1.0)
GEM_D = L(0.46, 0.16, 0.78); GEM_L = L(0.90, 0.60, 1.0)
PLATE, CRYSTAL, GEM, FLOOR = range(4)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.5),
    dict(name='Crystal', emit=0.40, rough=0.25, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.75, rough=0.25, paint=False),                        # gems, strips, pool, rings, motes
    dict(name='Floor', rough=0.55, coat=0.1, paint=False),                       # paving and dais: bare during Construct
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
PA = [(30 + 60 * i) * D for i in range(6)]       # the pinnacles and piers; bay k lies between PA[k - 1] and PA[k]
RP, HP = 0.88, 0.075                             # outer pinnacles: centre radius and half width
RA, HA = 0.54, 0.045                             # arcade piers
FLOOR_Z = 0.14
SPRING, RIB0, APEX = 0.90, 1.02, 1.74            # where the tall arches and the ribs spring, and the apex
LOW_BAYS = (2, 4)                                # bays with a low outer arch
SEC_BAYS = (2, 3, 4)                             # bays with a lighter rib
FLOAT_Z = 0.66                                   # centre of the floating crystal
# cluster crystals: angle (degrees), base radius, lean outward (radians), length, radius
CLUSTER = [(112, 0.17, 0.30, 0.44, 0.056), (-108, 0.17, 0.27, 0.40, 0.053), (152, 0.15, 0.20, 0.34, 0.046),
           (-155, 0.16, 0.25, 0.29, 0.042), (182, 0.19, 0.38, 0.22, 0.036), (58, 0.19, 0.50, 0.24, 0.042),
           (-24, 0.20, 0.62, 0.20, 0.038), (22, 0.21, 0.72, 0.13, 0.030), (-70, 0.24, 0.80, 0.12, 0.028),
           (128, 0.25, 0.62, 0.16, 0.030), (-130, 0.25, 0.66, 0.15, 0.030), (82, 0.27, 0.80, 0.12, 0.026),
           (40, 0.33, 0.90, 0.09, 0.022), (-45, 0.34, 0.95, 0.08, 0.020), (165, 0.33, 0.80, 0.10, 0.024),
           (-160, 0.34, 0.85, 0.09, 0.022), (100, 0.335, 0.90, 0.08, 0.020), (-98, 0.33, 0.90, 0.09, 0.022)]

def bay_ends(k, r, inset):
    """The two leg points of an arch in bay k on the chord between its pinnacles or piers at radius r."""
    a, c = P(r, PA[k - 1], 0), P(r, PA[k], 0)
    u = (c - a).normalized()
    return a + u * inset, c - u * inset

def cluster_frames():
    """(bone name, base point, direction, length, radius) of every cluster crystal."""
    out = []
    for j, (a, r, lean, ln, rr) in enumerate(CLUSTER):
        z = (0.26 if r < 0.215 else 0.20 if r < 0.30 else FLOOR_Z) - 0.03
        out.append(('clus%d' % j, P(r, a * D, z), (rad(a * D) * sin(lean) + Z * cos(lean)).normalized(), ln + 0.03, rr))
    return out

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for i, a in enumerate(PA):
    bone('pin%d' % i, P(RP, a, 0.02), P(RP, a, 0.22), 'root')
    bone('butt%d' % i, P(RP, a, 0.50), P(RP - 0.1, a, 0.60), 'root')
    bone('pier%d' % i, P(RA, a, 0.10), P(RA, a, 0.30), 'root')
    bone('rib%d' % i, P(RA - 0.02, a, RIB0), P(RA - 0.02, a, RIB0 + 0.2), 'root')
for k in range(6):
    bone('arch%d' % k, P(RA, PA[k - 1], SPRING + 0.02), P(RA, PA[k - 1], SPRING + 0.22), 'root')
    m = P(RA * cos(30 * D), 60 * k * D, 1.13)
    bone('agem%d' % k, m, m + rad(60 * k * D) * 0.1, 'arch%d' % k)
for k in LOW_BAYS:
    bone('oarch%d' % k, P(RP, PA[k - 1], 0.30), P(RP, PA[k - 1], 0.50), 'root')
for k in SEC_BAYS:
    bone('srib%d' % k, P(RA * cos(30 * D), 60 * k * D, 1.28), P(RA * cos(30 * D), 60 * k * D, 1.48), 'root')
bone('apex', (0, 0, APEX - 0.05), (0, 0, APEX + 0.05), 'root')
bone('wall', P(0.86, pi, 0.03), P(0.86, pi, 0.23), 'root')
bone('pool', (0, 0, 0.22), (0, 0, 0.32), 'root')
for n, p, d, ln, rr in cluster_frames():
    bone(n, p, p + d * 0.1, 'root')
bone('crystal', (0, 0, FLOAT_Z), (0, 0, FLOAT_Z + 0.2), 'root')
bone('swirl', (0, 0, FLOAT_Z), (0, 0, FLOAT_Z + 0.1), 'root')
bone('swirl2', (0, 0, FLOAT_Z), (0, 0, FLOAT_Z + 0.1), 'root')
bone('motes', (0, 0, 0.60), (0, 0, 0.80), 'root')

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def poly(b, pts, cols, bone_, mat):
    """A flat-shaded polygon with its own vertices and a colour per corner."""
    pts = [V(p) for p in pts]
    u = (pts[1] - pts[0]).normalized()
    n = u.cross(pts[2] - pts[0]).normalized()
    v = n.cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)

def crisp(b, ang=0.5):
    """Keeps the last part smooth along its length but makes its corners sharp (square, bevel-free members)."""
    fs = b.charts[-1][2]
    for f in fs:
        f.normal_update()
    for e in {e for f in fs for e in f.edges}:
        if len(e.link_faces) == 2 and e.calc_face_angle(0.0) > ang:
            e.smooth = False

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

def gem(b, p, n, up, a, c, frame_bone, gem_bone, k=1.0):
    """A glowing diamond gem, a across and c along `up` (half sizes), in a raised steel setting on a surface through
    p with normal n; k scales how far it stands out."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.02, p + n * 0.018 * k, p + n * 0.028 * k], [(a * 1.7, c * 1.55), (a * 1.7, c * 1.55), (a * 1.25, c * 1.25)], frame_bone,
           lambda t, th, co: mix(STEEL, STEEL_L, t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.016 * k, p + n * 0.032 * k, p + n * 0.05 * k], [(a, c), (a, c), (a * 0.4, c * 0.4)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.75 + 0.25 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

def strip(b, p0, p1, n, hw, bone_, hw1=None):
    """A thin glowing inlay from p0 to p1 (half width hw, hw1 at p1) lying on a surface with normal n."""
    p0, p1, n = V(p0), V(p1), V(n).normalized()
    s = (p1 - p0).cross(n).normalized()
    hw1 = hw if hw1 is None else hw1
    m = p0.lerp(p1, 0.5)
    o = n * 0.004
    pts = [p0 - s * hw + o, p0 + s * hw + o, m + s * (hw + hw1) / 2 + o, p1 + s * hw1 + o, p1 - s * hw1 + o, m - s * (hw + hw1) / 2 + o]
    poly(b, pts, [GEM_D, GEM_D, GEM_L, GEM_D, GEM_D, GEM_L], bone_, GEM)

def pinnacle(b, r, a, h, zs, bone_, flare):
    """A square pinnacle at radius r, angle a: a flared foot, a panelled shaft (half width h) up to zs, a cornice
    and a pointed spire. zs is a list [(z, width factor), ...] from the foot to the tip."""
    def col(t, th, co):
        k = abs(sin(2 * th))
        if flare[0] < co.z < flare[1]:
            return mix(mix(PANEL, PANEL_V, hsh(a, round(th))), STEEL_L, 0.9 * ss(0.55, 1.0, k))
        return mix(mix(STEEL_D, STEEL, ss(0.0, 0.5, co.z)), STEEL_L, 0.8 * k)
    b.tube([P(r, a, z) for z, _ in zs], [h * f for _, f in zs], bone_, col, n=8, up=rad(a), e=30, capk=0.3)
    crisp(b)

def arch_pts(A, Bp, zs, ck, d=0.0, foot=None, N=7):
    """A pointed arch in the vertical plane through A and Bp springing at height zs: each side is a circular arc
    whose centre lies ck half-widths beyond the middle. d insets the curve (concentric); foot adds straight legs."""
    A, Bp = V(A), V(Bp)
    M = (A + Bp) / 2; u = (Bp - A).normalized(); w = (Bp - A).length / 2
    cx = ck * w; R = w + cx - d
    bm = acos(cx / R)
    left = [(cx - R * cos(bm * i / N), R * sin(bm * i / N)) for i in range(N + 1)]
    uv = left + [(-x, y) for x, y in reversed(left[:-1])]
    pts = [V((M.x, M.y, zs)) + u * x + Z * y for x, y in uv]
    if foot is not None:
        pts = [V((pts[0].x, pts[0].y, foot))] + pts + [V((pts[-1].x, pts[-1].y, foot))]
    return pts

def arch(b, A, Bp, zs, ck, foot, bone_, sec, band, inner, N=7):
    """A pointed arch: a heavy steel moulding with legs, and in its head a recessed dark band and a slim inner
    moulding. sec, band, inner = (half width in the arch's plane, half depth[, inset])."""
    M = (V(A) + V(Bp)) / 2
    n = V((M.x, M.y, 0)).normalized()
    def col(t, th, co):
        return mix(mix(STEEL_D, STEEL, ss(-0.9, 0.3, sin(th))), STEEL_L, 0.8 * abs(sin(2 * th)))
    b.tube(arch_pts(A, Bp, zs, ck, 0.0, foot, N), [sec[:2]] * (2 * N + 3), bone_, col, n=8, up=n, e=30, capk=0.05)
    crisp(b)
    b.tube(arch_pts(A, Bp, zs, ck, band[2], None, N), [band[:2]] * (2 * N + 1), bone_,
           lambda t, th, co: mix(PANEL, PANEL_V, 0.5 + 0.5 * sin(9 * t)), n=4, up=n, e=8, capk=0.05)
    b.tube(arch_pts(A, Bp, zs, ck, inner[2], None, N), [inner[:2]] * (2 * N + 1), bone_,
           lambda t, th, co: mix(STEEL, STEEL_L, 0.9 * abs(sin(2 * th))), n=8, up=n, e=30, capk=0.05)
    crisp(b)
    return M, n

def shard(b, base, d, ln, r, bone_, seed, mat=CRYSTAL, low=None, glow=0.0):
    """A faceted six-sided crystal from `base` along d: irregular sides, a pointed tip, and with low=(t, k) a second
    point at the base (a floating crystal). Each facet has its own tone: lit facets pale, shadow facets deep."""
    base, d = V(base), V(d).normalized()
    s = d.orthogonal().normalized(); q = d.cross(s)
    ang = [(60 * i + 40 * (hsh(seed, i) - 0.5)) * D for i in range(6)]
    def ring(t, k):
        return [base + d * ln * (t + 0.05 * (hsh(seed, i, 5) - 0.5)) + (s * cos(ang[i]) + q * sin(ang[i])) * r * k * (0.9 + 0.2 * hsh(seed, i, 2)) for i in range(6)]
    lo = ring(*(low or (0.0, 0.8)))
    up = ring(0.66 if low else 0.74, 1.0)
    tip = base + d * ln
    faces = []
    for i in range(6):
        j = (i + 1) % 6
        faces += [(lo[i], lo[j], up[j], up[i]), (up[i], up[j], tip)]
        if low:
            faces.append((base, lo[j], lo[i]))
    sun = V((0.35, -0.55, 0.76)).normalized()
    for k, pts in enumerate(faces):
        nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        c = sum(pts, V((0, 0, 0))) / len(pts)
        if nrm.dot(c - (base + d * ln * 0.5)) < 0:
            nrm = -nrm
        lit = 0.5 + 0.5 * nrm.dot(sun)
        cols = []
        for p in pts:
            t = (p - base).dot(d) / ln
            core = glow * (1 - min(1.0, abs(t - 0.5) / 0.4)) if low else 0.25 * (1 - t)
            x = 0.0 + 0.58 * lit + 0.22 * (hsh(seed, k, 3) - 0.5) + core
            cols.append(mix(mix(CR_DEEP, CR_MID, x / 0.5), CR_BRIGHT, (x - 0.5) / 0.55))
        poly(b, pts, cols, bone_, mat)

# ------------------------------------------------------------------ model
def build_base(b):
    def rim(t, th, co):
        if 0.04 < co.z < 0.11:
            return mix(PANEL, PANEL_V, 0.5 + 0.5 * sin(12 * th))
        return mix(STEEL, STEEL_L, ss(0.0, 0.14, co.z))
    lathe(b, [(0.84, 0.0), (0.93, 0.0), (0.93, 0.035), (0.915, 0.045), (0.915, 0.10), (0.93, 0.11), (0.93, FLOOR_Z), (0.84, FLOOR_Z)], 'root', rim, n=48)
    lathe(b, [(0.012, 0.09), (0.86, 0.09), (0.86, FLOOR_Z - 0.002), (0.012, FLOOR_Z - 0.002)], 'root', JOINT, n=24, mat=FLOOR)
    def slab(r0, r1, a0, a1, m, seed):
        tone = mix(STONE, STONE_L, hsh(seed, 1))
        pts = [P(r1, a0 + (a1 - a0) * i / m, FLOOR_Z) for i in range(m + 1)] + [P(r0, a1 - (a1 - a0) * i / m, FLOOR_Z) for i in range(m + 1)]
        poly(b, pts, [mix(tone, FLOOR_GLOW, 0.45 * ss(0.60, 0.25, hypot(p.x, p.y))) for p in pts], 'root', FLOOR)
    for i in range(6):
        slab(0.31, 0.535, (60 * i - 29) * D, (60 * i + 29) * D, 4, i)
    for i in range(12):
        slab(0.55, 0.84, (30 * i + 1.2) * D, (30 * i + 28.8) * D, 2, 10 + i)
    def dais(t, th, co):
        r = hypot(co.x, co.y)
        return mix(mix(STONE, STONE_L, ss(0.14, 0.26, co.z)), FLOOR_GLOW, 0.6 * ss(0.33, 0.10, r))
    lathe(b, [(0.012, 0.12), (0.31, 0.12), (0.31, 0.19), (0.30, 0.20), (0.235, 0.20), (0.235, 0.25), (0.225, 0.26), (0.012, 0.26)], 'root', dais, n=24, mat=FLOOR)
    lathe(b, [(0.10, 0.25), (0.165, 0.25), (0.165, 0.275), (0.15, 0.285), (0.10, 0.285)], 'root', lambda t, th, co: mix(STEEL, STEEL_L, ss(0.25, 0.285, co.z)), n=24)
    b.tube([(0, 0, 0.255), (0, 0, 0.285), (0, 0, 0.305)], [0.135, 0.125, 0.07], 'pool',
           lambda t, th, co: mix(GEM_D, CR_BRIGHT, ss(0.14, 0.02, hypot(co.x, co.y)) * (0.85 + 0.15 * sin(3 * th))), n=16, up=X, mat=GEM, caps=(False, True), capk=0.2)
    def plinth(t, th, co):
        if 0.05 < co.z < 0.13 and hypot(co.x, co.y) > 0.9:
            return mix(PANEL, PANEL_V, 0.5 + 0.5 * cos(th * 18))
        return mix(STEEL, STEEL_L, ss(0.0, 0.19, co.z))
    for a in (0.0, pi):   # the raised step of the front bay and its twin under the rear wall
        lathe(b, [(0.82, 0.0), (1.0, 0.0), (1.0, 0.04), (0.985, 0.05), (0.985, 0.13), (1.0, 0.14), (1.0, 0.19), (0.82, 0.19)], 'root', plinth,
              n=8, a0=a - 21 * D, a1=a + 21 * D)
        gem(b, P(0.985, a, 0.09), rad(a), Z, 0.022, 0.028, 'root', 'root', 0.3)
    for a in (60 * D, -60 * D):   # the flights of steps with their cheek blocks
        for r0, r1, z in ((0.92, 0.966, 0.095), (0.96, 1.0, 0.05)):
            lathe(b, [(r0, 0.0), (r1, 0.0), (r1, z), (r0, z)], 'root', lambda t, th, co: mix(STEEL_D, STEEL_L, ss(0.0, 0.1, co.z)), n=6, a0=a - 13 * D, a1=a + 13 * D)
        for s in (-1, 1):
            box(b, P(0.90, a + s * 15.5 * D, 0.072), P(0.992, a + s * 15.5 * D, 0.06), 0.032, 0.055, 'root', edge(STEEL, STEEL_L, 0.7), Z, e=30, n=8, bev=0.25)
            crisp(b)

def build_pinnacles(b):
    zs = [(0.03, 1.3), (0.08, 1.3), (0.14, 1.0), (0.56, 1.0), (0.58, 1.2), (0.62, 1.2), (0.64, 0.94), (0.76, 0.5), (0.90, 0.02)]
    for i, a in enumerate(PA):
        n_ = 'pin%d' % i
        pinnacle(b, RP, a, HP, zs, n_, (0.16, 0.555))
        gem(b, P(RP + HP * 1.3, a, 0.075), rad(a), Z, 0.03, 0.04, n_, n_, 0.4)
        gem(b, P(RP + HP, a, 0.40), rad(a), Z, 0.026, 0.045, n_, n_, 0.5)
        strip(b, P(RP + HP, a, 0.18), P(RP + HP, a, 0.32), rad(a), 0.007, n_)
        for s in (-1, 1):   # long strips on the flanks, a small light on the inner face, lights in the spire
            c = P(RP, a, 0) + tng(a) * s * HP
            strip(b, c + Z * 0.20, c + Z * 0.52, tng(a) * s, 0.008, n_)
            up = P(RP, a, 0.70) + tng(a) * s * HP * 0.70
            strip(b, up, up + Z * 0.11 - tng(a) * s * HP * 0.30, tng(a) * s + Z * 0.3, 0.02, n_, 0.003)
        strip(b, P(RP - HP, a, 0.26), P(RP - HP, a, 0.50), -rad(a), 0.008, n_)
        o = P(RP + HP * 0.70, a, 0.70)
        strip(b, o, o + Z * 0.11 - rad(a) * HP * 0.30, rad(a) + Z * 0.3, 0.02, n_, 0.003)

def build_piers(b):
    zs = [(0.10, 1.3), (0.21, 1.3), (0.25, 1.0), (0.85, 1.0), (0.87, 1.28), (0.93, 1.28), (0.95, 1.0), (1.12, 1.0),
          (1.14, 1.25), (1.18, 1.25), (1.20, 0.9), (1.30, 0.5), (1.43, 0.02)]
    for i, a in enumerate(PA):
        n_ = 'pier%d' % i
        pinnacle(b, RA, a, HA, zs, n_, (0.26, 0.845))
        gem(b, P(RA + HA, a, 1.035), rad(a), Z, 0.02, 0.04, n_, n_, 0.5)
        strip(b, P(RA + HA, a, 0.36), P(RA + HA, a, 0.74), rad(a), 0.006, n_)
        for s in (-1, 1):   # the arms of the Y inlay
            strip(b, P(RA + HA, a, 0.74), P(RA + HA, a, 0.80) + tng(a) * s * 0.028, rad(a), 0.005, n_)

def build_buttresses(b):
    def col(t, th, co):
        return mix(mix(STEEL_D, STEEL, ss(-0.6, 0.5, sin(th))), STEEL_L, 0.8 * abs(sin(2 * th)))
    for i, a in enumerate(PA):
        up = rad(a) * 0.87 + Z * 0.49
        hi = [(RP - 0.03, 0.50), (0.79, 0.73), (0.70, 0.89), (RA + HA - 0.01, 0.985)]
        lo = [(RP - 0.04, 0.26), (0.775, 0.50), (0.69, 0.66), (RA + HA - 0.01, 0.76)]
        b.tube([P(r, a, z) for r, z in hi], [(0.042, 0.05)] * 4, 'butt%d' % i, col, n=8, up=up, e=30, k=8, capk=0.05)
        crisp(b)
        b.tube([P(r, a, z) for r, z in lo], [(0.03, 0.036)] * 4, 'butt%d' % i, col, n=8, up=up, e=30, k=8, capk=0.05)
        crisp(b)
        for s in (-1, 1):   # a glowing line along each flank of the upper slab
            f = tng(a) * s
            strip(b, P(0.80, a, 0.705) + f * 0.042, P(0.675, a, 0.915) + f * 0.042, f, 0.008, 'butt%d' % i)

def build_arcade(b):
    for k in range(6):
        A, Bp = bay_ends(k, RA, HA + 0.028)
        M, n = arch(b, A, Bp, SPRING, 1.3, 0.87, 'arch%d' % k, (0.028, 0.04), (0.024, 0.022, 0.05), (0.013, 0.03, 0.086))
        u = (Bp - A).normalized()
        for p, s in ((A, 1), (Bp, -1)):   # imposts under the tracery of the head
            q = V((p.x, p.y, SPRING)) + u * s * 0.03
            box(b, q - Z * 0.03, q + Z * 0.025, 0.062, 0.05, 'arch%d' % k, edge(STEEL, STEEL_L, 0.7), n, e=30, n=8, bev=0.2)
            crisp(b)
        gem(b, V((M.x, M.y, 1.13)) + n * 0.022, n, Z, 0.026, 0.05, 'arch%d' % k, 'agem%d' % k, 0.6)
        gem(b, V((M.x, M.y, 1.13)) - n * 0.022, -n, Z, 0.02, 0.04, 'arch%d' % k, 'agem%d' % k, 0.5)
    for k in LOW_BAYS:
        A, Bp = bay_ends(k, RP, HP + 0.04)
        M, n = arch(b, A, Bp, 0.30, 0.5, 0.12, 'oarch%d' % k, (0.04, 0.048), (0.032, 0.026, 0.072), (0.016, 0.036, 0.118), N=8)
        gem(b, V((M.x, M.y, 0.64)) + n * 0.026, n, Z, 0.032, 0.058, 'oarch%d' % k, 'oarch%d' % k, 0.6)
        u = (Bp - A).normalized()
        for p, s in ((A, 1), (Bp, -1)):   # glowing strips inside the legs
            q = V((p.x, p.y, 0)) + u * s * 0.04
            strip(b, q + Z * 0.17, q + Z * 0.42, u * s, 0.014, 'oarch%d' % k)

def build_dome(b):
    def col(t, th, co):
        return mix(mix(STEEL_D, STEEL, ss(-0.7, 0.4, sin(th))), STEEL_L, 0.8 * abs(sin(2 * th)))
    def rib(a, r0, z0, sec0, sec1, bone_, m=9):
        h = APEX - z0
        c = (h * h - r0 * r0) / (2 * r0); R = r0 + c
        fm = asin(h / R)
        pts = [P(max(0.0, -c + R * cos(fm * i / (m - 1))), a, z0 + R * sin(fm * i / (m - 1))) for i in range(m)]
        rr = [(sec0[0] + (sec1[0] - sec0[0]) * i / (m - 1), sec0[1] + (sec1[1] - sec0[1]) * i / (m - 1)) for i in range(m)]
        b.tube(pts, rr, bone_, col, n=8, up=rad(a), e=30, capk=0.05)
        crisp(b)
    for i, a in enumerate(PA):
        rib(a, RA - 0.02, RIB0, (0.038, 0.052), (0.03, 0.04), 'rib%d' % i)
    for k in SEC_BAYS:
        rib(60 * k * D, RA * cos(30 * D), 1.28, (0.024, 0.034), (0.02, 0.03), 'srib%d' % k, 8)
    b.tube([(0, 0, APEX - 0.11), (0, 0, APEX - 0.04), (0, 0, APEX + 0.0), (0, 0, APEX + 0.09)], [0.035, 0.07, 0.055, 0.004], 'apex',
           lambda t, th, co: mix(STEEL, STEEL_L, 0.5 + 0.5 * sin(3 * th)), n=6, up=X, caps=(True, False))
    flat(b)

def build_wall(b):
    def col(t, th, co):
        if 0.20 < co.z < 0.40:
            return mix(PANEL, PANEL_V, 0.5 + 0.5 * cos(th * 14))
        return mix(STEEL, STEEL_L, ss(0.1, 0.48, co.z))
    lathe(b, [(0.835, 0.10), (0.895, 0.10), (0.895, 0.19), (0.885, 0.20), (0.885, 0.40), (0.905, 0.42), (0.905, 0.47), (0.825, 0.47), (0.825, 0.42), (0.845, 0.40), (0.845, 0.20), (0.835, 0.19)],
          'wall', col, n=10, a0=156 * D, a1=204 * D)
    gem(b, P(0.885, pi, 0.30), rad(pi), Z, 0.03, 0.05, 'wall', 'wall', 0.5)
    for s in (-1, 1):
        strip(b, P(0.887, pi + s * 6 * D, 0.30), P(0.887, pi + s * 19 * D, 0.30), rad(pi + s * 12 * D), 0.007, 'wall')

def build_crystals(b):
    for j, (n, p, d, ln, rr) in enumerate(cluster_frames()):
        shard(b, p, d, ln, rr, n, j + 1)
    shard(b, (0.004, -0.003, FLOAT_Z - 0.17), (0.02, 0.01, 1), 0.34, 0.078, 'crystal', 40, low=(0.30, 0.78), glow=0.45)
    for bone_, R, tilt, ph in (('swirl', 0.135, Ry(20 * D), 0.0), ('swirl2', 0.105, Rx(28 * D) @ Ry(-12 * D), 2.0)):
        with moved(b, Matrix.Translation((0, 0, FLOAT_Z)) @ tilt):   # thin swirl rings, bright on one side
            lathe(b, [(R - 0.009, 0.0), (R, -0.005), (R + 0.009, 0.0), (R, 0.005)], bone_,
                  lambda t, th, co, ph=ph: mix(GEM_D, GEM_L, ss(-0.2, 1.0, sin(th + ph))), n=24, mat=GEM)
    for q in range(6):   # motes circling inside the arcade, alternately high and low
        c = P(0.36, (30 + 60 * q) * D, 0.52 + 0.26 * (q % 2))
        b.tube([c - Z * 0.035, c - Z * 0.006, c + Z * 0.01, c + Z * 0.04], [0.002, 0.014, 0.014, 0.002], 'motes',
               lambda t, th, co: mix(GEM_D, GEM_L, 0.35 + 0.65 * t), n=4, up=X, mat=GEM, caps=(False, False))
        flat(b)

def build(b):
    build_base(b)
    build_pinnacles(b)
    build_piers(b)
    build_buttresses(b)
    build_arcade(b)
    build_dome(b)
    build_wall(b)
    build_crystals(b)

# ------------------------------------------------------------------ clips
PINS = ['pin%d' % i for i in range(6)]; PIERS = ['pier%d' % i for i in range(6)]; BUTTS = ['butt%d' % i for i in range(6)]
RIBN = ['rib%d' % i for i in range(6)]; SRIBN = ['srib%d' % k for k in SEC_BAYS]
ARCHN = ['arch%d' % k for k in range(6)]; AGEMS = ['agem%d' % k for k in range(6)]; OARCHN = ['oarch%d' % k for k in LOW_BAYS]
CLUS = [n for n, _, _, _, _ in cluster_frames()]
MOVED = ['crystal', 'swirl', 'swirl2', 'motes']
SCALED = MOVED + PINS + PIERS + BUTTS + RIBN + SRIBN + ARCHN + AGEMS + OARCHN + CLUS + ['apex', 'wall', 'pool']
OFF = (0.02, 0.02, 0.02)
ORDER = [5, 0, 4, 1, 3, 2]   # the order in which the six-fold parts appear: the front first, the rear last

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(18 * D * sin(w)), (0, 0, 0.03 * sin(w)))
    sc['crystal'] = uni(1 + 0.03 * sin(2 * w + 0.5))
    fk['swirl'] = (Rz(w), (0, 0, 0.03 * sin(w)))
    fk['swirl2'] = (Rz(-w), (0, 0, 0.03 * sin(w)))
    fk['motes'] = (Rz(2 * pi / 3 * f / IDLE), (0, 0, 0.025 * sin(2 * w)))
    for k, n in enumerate(AGEMS):                                # a pulse runs round the arch gems
        sc[n] = uni(1 + 0.22 * max(0.0, cos(w - k * pi / 3)) ** 4)
    for k, n in enumerate(CLUS):
        sc[n] = uni(1 + 0.035 * sin(w + 1.9 * k))
    p = 1 + 0.05 * sin(2 * w + 1)
    sc['pool'] = (p, 1 + 0.4 * sin(2 * w + 1), p)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for q, i in enumerate(ORDER):
        sc['pin%d' % i] = uni(grow(f, 2 + 1.5 * q, 9))                                    # pinnacles grow out of the rim
        sc['pier%d' % i] = (1.0, curve([(13 + q, 0.02, 's'), (25 + q, 1.03, 'o'), (27 + q, 1.0, 's')], f), 1.0)   # piers rise out of the floor
        t0 = 26 + q
        sc['butt%d' % i] = OFF if f < t0 else uni(grow(f, t0, 8))                         # buttresses lean over onto the piers
        t0 = 30 + q
        sc['arch%d' % i] = OFF if f < t0 else uni(grow(f, t0, 9))                         # tall arches swing out of the piers
        sc['agem%d' % i] = uni(grow(f, 39 + q, 5, 0.3))
        t0 = 40 + q
        sc['rib%d' % i] = OFF if f < t0 else uni(curve([(t0, 0.02, 's'), (t0 + 11, 1.0, 's')], f))   # ribs climb to the apex
    sc['wall'] = (1.0, curve([(8, 0.02, 's'), (17, 1.0, 'o')], f), 1.0)
    for q, k in enumerate(LOW_BAYS):
        t0 = 13 + 1.5 * q
        sc['oarch%d' % k] = OFF if f < t0 else uni(grow(f, t0, 9))                        # low arches swing out of the pinnacles
    for q, k in enumerate(SEC_BAYS):
        t0 = 47 + q
        sc['srib%d' % k] = OFF if f < t0 else uni(curve([(t0, 0.02, 's'), (t0 + 9, 1.0, 's')], f))
    sc['apex'] = OFF if f < 55 else uni(grow(f, 55, 6))
    sc['pool'] = uni(curve([(26, 0.05, 's'), (33, 1.15, 'o'), (36, 1.0, 's')], f))         # the pool lights
    for k, n in enumerate(CLUS):                                                         # the crystals grow, the tall ones first
        sc[n] = uni(grow(f, 34 + 1.6 * k, 9))
    sc['crystal'] = OFF if f < 54 else uni(curve([(54, 0.03, 's'), (65, 1.0, 's')], f))    # the floating crystal rises out of the pool
    fk['crystal'] = (Rz(curve([(54, -2.0, 's'), (68, 0.0, 'o')], f)),
                     (0, 0, curve([(54, 0.27 - FLOAT_Z, 's'), (65, 0.04, 'o'), (69, 0.0, 's')], f)))
    for n, t0, spin in (('swirl', 62, 2.5), ('swirl2', 64, -2.5)):
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 7))
        fk[n] = (Rz(curve([(t0, spin, 's'), (t0 + 8, 0.0, 'o')], f)), (0, 0, 0))
    sc['motes'] = OFF if f < 63 else uni(grow(f, 63, 7))
    return fk, planted, sc

NOTE = ('The crystals in the middle, the diamond gems and the thin strips glow violet exactly as rendered, and the paved floor and the '
        'steps of the dais stay as rendered: keep their shapes and paint nothing over them. Keep every pinnacle, arch, buttress and rib '
        'exactly where the render shows it and add no parts, no smoke and no energy effects.')

UNIT = dict(
    slug='void_sanctuary_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/void_sanctuary_dome_idle.png',
    describe='an alien psionic shadow cloister: an open gothic pavilion of dark grey steel on a round stepped platform, with six square pinnacles on the rim, flying buttresses, a ring of tall pointed arches with tracery and diamond gems, heavy curved ribs meeting in a pointed apex, low pointed arches and steps between the pinnacles, and in the middle a cluster of glowing violet crystals round a floating crystal',
    paint_style='smooth dark grey steel with bevelled edges and painted light edges, recessed charcoal-violet panels and bands, thin glowing violet inlay lines, small curled tracery in the heads of the arches, glowing violet diamond gems. Dark and moody: the steel stays medium to dark grey, the panels stay nearly black. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
