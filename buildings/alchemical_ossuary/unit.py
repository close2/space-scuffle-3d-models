"""Alchemical Ossuary (Nocturne Coven upgrade building, footprint 3 x 3 cells = 3 x 3 m): a small gothic chapel of
dark stone on a flagstone base. A nave with three red-lit pointed windows per flank under a bone-coloured skull
frieze, a steep slate roof with iron cresting, two dormers per slope and an alchemist's table of flasks on the near
slope, a central bell-cote spirelet with a bone-ribbed spire and a bat finial. The front gable (+X) has a deep
red-lit pointed doorway inside a rune arch, bone columns with skulls on pedestals, corner pilasters with gargoyles
and a skull with a gargoyle on its apex; a larger gargoyle crouches on the rear gable. Four stone piers with bone
caps stand along each flank, joined to the wall by ribbed bone flying buttresses and to each other by low walls
with iron fences.
Run: ../../kit/unit.sh buildings/alchemical_ossuary stills clip=Idle clip=Construct

The door faces +X, so the game camera sees the door gable at the lower right and the -Y flank at the lower left, as
the artwork draws it. The table of flasks stands on the -Y slope only, so the flanks get a paint view each.
No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the wall behind them.
Idle: the door's and the windows' bright cores breathe, the flasks bubble, the banners stir, the bat moves its wings.
Construct: the flagstone base with the pier feet is the bare base; the walls and gables rise, the piers follow, the
roof rises out of the walls, dormers, cresting and spirelet grow, the buttresses swing in, the ornaments appear and
the windows and the door light last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor

# ------------------------------------------------------------------ colours and materials
STONE = L(0.25, 0.26, 0.30); STONE_D = L(0.14, 0.14, 0.17); STONE_L = L(0.35, 0.36, 0.40)
SLATE = L(0.19, 0.20, 0.25); SLATE_L = L(0.29, 0.31, 0.37); SLATE_D = L(0.11, 0.11, 0.15)
BONE = L(0.80, 0.74, 0.60); BONE_D = L(0.56, 0.50, 0.40); BONE_L = L(0.90, 0.86, 0.74)
IRON = L(0.09, 0.09, 0.11)
GARG = L(0.42, 0.40, 0.38); GARG_D = L(0.26, 0.25, 0.25)
WOOD = L(0.36, 0.20, 0.12)
BANNER = L(0.38, 0.06, 0.06)
G_DARK = L(0.38, 0.03, 0.03); G_RED = L(0.88, 0.10, 0.06); G_HOT = L(1.0, 0.42, 0.14); G_CORE = L(1.0, 0.70, 0.34)
GLASS = L(0.80, 0.70, 0.72)
ROCK, GLOW = range(2)
MATS = [
    dict(name='Stone', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.9, rough=0.5, coat=0.0, paint=False),     # tones from vertex colours
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
OFF = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def stone(lo=STONE_D, hi=STONE, seed=0.0, z1=1.4):
    """Dark stone, lighter upward, mottled in blocks."""
    return lambda co: mix(mix(lo, hi, ss(0.0, z1, co.z)), STONE_L, 0.22 * hsh(round(co.x * 4), round(co.y * 4), round(co.z * 5), seed))

def slate(co):
    k = hsh(round(co.x * 6), round(co.y * 7), 3.0)
    return mix(mix(SLATE_D, SLATE, 0.3 + 0.7 * k), SLATE_L, 0.5 * ss(0.6, 1.0, k))

# ------------------------------------------------------------------ dimensions (metres)
Z_SLAB, Z_PL = 0.05, 0.16          # top of the flagstone slab and of the nave's plinth
XB, XW = -1.20, 1.00               # the nave's walls run from the rear gable to the front gable
XF = 1.22                          # the front gable's face
WY = 0.70                          # half width of the nave
Z_EAVE, Z_RIDGE = 1.36, 2.36
RY = 0.74                          # the roof's eave
KR = (Z_RIDGE - Z_EAVE) / RY       # the roof's rise per metre
Z_APEX = 2.52                      # the gables' parapets stand above the ridge
FY = 0.82                          # half width of the front gable
DW, DT = 0.27, 1.04                # the doorway: half width and height of its point
XD = 0.78                          # how deep the doorway goes
SX = -0.10                         # the spirelet
BAT_A = 45 * D                     # the bat's wings spread along this direction: across the game camera's view
PIER_X = [-1.30, -0.55, 0.20, 0.92]
PIER_Y = 1.32
WIN_X = [-0.925, -0.175, 0.56]
DORM_X = [-0.74, 0.54]
PIERS = [(x, s) for s in (-1, 1) for x in PIER_X]
WINS = [(x, s) for s in (-1, 1) for x in WIN_X]
DORMS = [(x, s) for s in (-1, 1) for x in DORM_X]
FLASKS = [(-0.17, -0.62, 0.21), (-0.07, -0.55, 0.16), (0.02, -0.66, 0.14), (0.11, -0.57, 0.19), (0.17, -0.68, 0.12)]   # x from SX, y, height
# gargoyles: (position, facing in degrees, size, parent bone)
GARGS = [((1.11, -0.80, 1.48), -35, 1.0, 'front'), ((1.11, 0.80, 1.48), 35, 1.0, 'front'),
         ((-1.25, -0.74, 1.46), -140, 1.0, 'back'), ((-1.25, 0.74, 1.46), 140, 1.0, 'back'),
         ((XF - 0.10, 0.0, Z_APEX + 0.05), 0, 1.0, 'front'), ((-1.25, 0.0, Z_APEX + 0.03), 200, 1.35, 'back')]

def roof_z(y): return Z_EAVE + (RY - abs(y)) * KR

# The chapel is modelled with its door toward local +X and then turned and scaled into the footprint, so that the game
# camera (30 degrees up, 60 degrees to the right of +X) sees the door gable and the near flank at 45 degrees each,
# as the artwork draws them.
YAW, SC, SCZ = -15 * D, 0.84, 0.90     # SCZ: heights against the plan, matched to the artwork's mass
TM = Matrix.Translation((0.113, -0.042, 0)) @ Matrix.Rotation(YAW, 4, 'Z') @ Matrix.Diagonal((SC, SC, SC * SCZ, 1.0))
_bone = bone
def bone(name, head, tail, parent):
    _bone(name, tuple(TM @ V(head)), tuple(TM @ V(tail)), parent)

def turned(r):
    """A rotation given in the chapel's own axes, as the world-axis rotation the rig wants."""
    return Rz(YAW) @ r @ Rz(-YAW)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('walls', (0, 0, 0.06), (0, 0, 0.26), 'root')          # its children lie squashed inside the plinth until it rises
bone('front', (1.10, 0, 0.06), (1.10, 0, 0.26), 'walls')
bone('back', (-1.25, 0, 0.06), (-1.25, 0, 0.26), 'walls')
bone('roof', (0, 0, 1.00), (0, 0, 1.20), 'walls')
bone('crest', (0, 0, Z_RIDGE - 0.10), (0, 0, Z_RIDGE + 0.10), 'roof')
bone('spire', (SX, 0, 1.80), (SX, 0, 2.00), 'roof')
bone('bat', (SX, 0, Z_RIDGE + 1.60), (SX, 0, Z_RIDGE + 1.70), 'spire')
for n_, s in (('batL', 1), ('batR', -1)):
    bone(n_, (SX + s * 0.014, s * 0.014, Z_RIDGE + 1.74), (SX + s * 0.08, s * 0.08, Z_RIDGE + 1.74), 'bat')
for i, (x, s) in enumerate(DORMS):
    bone('dorm%d' % i, (x, s * 0.30, 1.55), (x, s * 0.30, 1.65), 'roof')
    bone('dw%d' % i, (x, s * 0.62, 1.60), (x, s * 0.62, 1.70), 'dorm%d' % i)
bone('table', (SX, -0.50, 1.52), (SX, -0.50, 1.62), 'roof')
for i, (x, y, h) in enumerate(FLASKS):
    bone('fl%d' % i, (SX + x, y, 1.62), (SX + x, y, 1.72), 'table')
for i, (p, a, sz, par) in enumerate(GARGS):
    bone('garg%d' % i, (p[0], p[1], p[2] - 0.03), (p[0], p[1], p[2] + 0.07), par)
for i, (x, s) in enumerate(PIERS):
    bone('pier%d' % i, (x, s * PIER_Y, 0.10), (x, s * PIER_Y, 0.30), 'root')
    bone('fly%d' % i, (x, s * 1.27, 0.74), (x, s * 1.27, 0.84), 'pier%d' % i)
bone('fence', (0, 0, 0.10), (0, 0, 0.30), 'root')
bone('cols', (1.33, 0, 0.20), (1.33, 0, 0.40), 'root')
for i, (x, s) in enumerate(WINS):
    bone('win%d' % i, (x, s * 0.66, 0.72), (x, s * 0.66, 0.82), 'walls')
    bone('wc%d' % i, (x, s * 0.70, 0.68), (x, s * 0.70, 0.78), 'win%d' % i)
bone('door', (0.90, 0, 0.40), (0.90, 0, 0.50), 'front')
bone('core', (XD, 0, 0.42), (XD, 0, 0.52), 'door')
for i, (x, s) in enumerate([(x, s) for s in (-1, 1) for x in PIER_X[1:3]]):
    bone('ban%d' % i, (x, s * 0.715, 1.13), (x, s * 0.715, 1.23), 'walls')

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

# The kit recalculates every face's direction after the build, which is a coin toss for a lone polygon or an open
# sheet. Faces wound on purpose here (poly and loft with `face`) are kept out of that pass.
WOUND = set()

class _Ops:
    def __getattr__(self, name):
        return getattr(_bmesh.ops, name)
    @staticmethod
    def recalc_face_normals(bm, faces):
        _bmesh.ops.recalc_face_normals(bm, faces=[f for f in faces if f not in WOUND])

class _Bmesh:
    ops = _Ops()
    def __getattr__(self, name):
        return getattr(_bmesh, name)

_bmesh = buildingkit.unitkit.bmesh
buildingkit.unitkit.bmesh = _Bmesh()

def newell(pts):
    """The normal of a polygon (also a concave one), by its winding."""
    n = V((0, 0, 0))
    for p, q in zip(pts, pts[1:] + pts[:1]):
        n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    return n

def cfn(c):
    return c if callable(c) else (lambda co: c)

def poly(b, pts, color, bone_, mat=ROCK, face=None):
    """A flat-shaded polygon with its own vertices; color is a linear RGB tuple, a list (one per corner) or fn(position).
    face: a direction the polygon must face (the kit cannot tell for a lone polygon)."""
    pts = [V(p) for p in pts]
    cols = color if isinstance(color, list) else [cfn(color)(p) for p in pts]
    if face is not None and newell(pts).dot(V(face)) < 0:
        pts, cols = pts[::-1], cols[::-1]
    u = (pts[1] - pts[0]).normalized()
    n = u.cross(pts[2] - pts[0]).normalized()
    v = n.cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)
    if face is not None:
        WOUND.update(b.charts[-1][2])

def loft(b, rings, color, bone_, mat=ROCK, closed=True, face=None):
    """Flat-shaded quads between successive rings of points (closed: each ring is a loop). color: RGB or fn(position).
    face: fn(centre of the first quad) -> a direction that quad must face; the whole sheet is wound to match."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    if face is not None:
        q = [rings[0][0], rings[0][1], rings[1][1], rings[1][0]]
        if newell(q).dot(V(face(sum(q, V((0, 0, 0))) / 4))) < 0:
            rings = [r[::-1] for r in rings]
    cf = cfn(color)
    cols = n if closed else n - 1
    us, vs = [0.0], [0.0]
    for j in range(cols):
        us.append(us[-1] + max((r[(j + 1) % n] - r[j]).length for r in rings))
    for i in range(m - 1):
        vs.append(vs[-1] + max((rings[i + 1][j] - rings[i][j]).length for j in range(n)))
    b.charts.append([us[-1] + 1e-4, vs[-1] + 1e-4, []])
    vt = [[b.vert(p, cf(p), bone_, i / (m - 1)) for p in r] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(cols):
            j1 = (j + 1) % n
            uv = ((us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1]))
            b.face((vt[i][j], vt[i][j1], vt[i + 1][j1], vt[i + 1][j]), uv, mat, uv)
    flat(b)
    if face is not None:
        WOUND.update(b.charts[-1][2])

def stack(b, cx, cy, tiers, bone_, color, mat=ROCK, caps=(True, True)):
    """A hard-edged pile of rectangular tiers [(half x, half y, z), ...] about the vertical through (cx, cy):
    boxes, stepped piers, pyramids."""
    rings = [[V((cx + sx * hx, cy + sy * hy, z)) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for hx, hy, z in tiers]
    loft(b, rings, color, bone_, mat, face=lambda c: V((c.x - cx, c.y - cy, 0)))
    if caps[0]:
        poly(b, rings[0], color, bone_, mat, face=-Z)
    if caps[1] and min(tiers[-1][:2]) > 0.006:
        poly(b, rings[-1], color, bone_, mat, face=Z)

def grid(b, at, nu, nv, color, bone_, mat=ROCK, face=Z):
    """A flat-shaded sheet of nu x nv quads through at(u, v), u and v in 0..1, facing `face`."""
    loft(b, [[at(j / nu, i / nv) for j in range(nu + 1)] for i in range(nv + 1)], color, bone_, mat, closed=False, face=lambda c: face)

def parch(w, zt, z0, k=5):
    """A pointed arch in (y, z): up the side at +w from z0, two arcs that meet in a point at zt, down the side at -w."""
    zs = zt - 1.45 * w
    right = [(-w + 2 * w * cos(60 * D * i / k), zs + (zt - zs) * sin(60 * D * i / k) / sin(60 * D)) for i in range(k + 1)]
    return [(w, z0)] + right + [(-y, z) for y, z in reversed(right[:-1])] + [(-w, z0)]

def arch_tube(b, org, across, shape, radii, bone_, color, up, mat=ROCK, e=5, n=6):
    """A bar bent along the (y, z) points of `shape`, standing at org in the plane of `across` and Z; `up` is the plane's normal."""
    b.tube([V(org) + V(across) * y + Z * z for y, z in shape], [radii] * len(shape), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)
    flat(b)

def bar(b, p0, p1, a, c, bone_, color, up, mat=ROCK):
    """A hard-edged rectangular bar from p0 to p1: a across, c along `up` (half sizes). color: RGB or fn(position)."""
    p0, p1 = V(p0), V(p1)
    tg = (p1 - p0).normalized()
    nrm = (V(up) - tg * V(up).dot(tg)).normalized()
    sd = tg.cross(nrm)
    rings = [[p + sd * a * sx + nrm * c * sy for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for p in (p0, p1)]
    mid = (p0 + p1) / 2
    loft(b, rings, color, bone_, mat, face=lambda c: c - mid - tg * (c - mid).dot(tg))
    poly(b, rings[0], color, bone_, mat, face=-tg)
    poly(b, rings[1], color, bone_, mat, face=tg)

def glow_pane(shape, z0, z1, w):
    """Colours of a glowing window: dark red at the frame, hot low in the middle."""
    return [mix(G_DARK, G_RED, 0.15 + 0.85 * ss(z1, z0, z) * ss(w * 1.15, 0.0, abs(y))) for y, z in shape]

def skull(b, c, r, bone_, a=0.0):
    """A skull of radius r at c, facing the direction a (radians about Z)."""
    with moved(b, Matrix.Translation(V(c)) @ Rz(a)):
        b.blob(V((-0.1 * r, 0, 0.12 * r)), V((r * 1.05, 0, 0)), r * 0.92, r * 0.95, bone_,
               lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.6, 0.8, sin(th)) * (0.6 + 0.4 * t)), up=Z, n=8, k=6)
        stack(b, 0.42 * r, 0, [(0.36 * r, 0.50 * r, -1.0 * r), (0.42 * r, 0.56 * r, -0.30 * r)], bone_, BONE_D)   # jaw and cheekbones
        for s in (1, -1):                                              # eye sockets
            poly(b, [(0.90 * r, s * 0.38 * r + dy * r, 0.08 * r + dz * r) for dy, dz in ((-0.2, -0.16), (0.2, -0.16), (0.24, 0.16), (-0.2, 0.2))], IRON, bone_, face=X)
        poly(b, [(0.99 * r, -0.08 * r, -0.28 * r), (0.99 * r, 0.08 * r, -0.28 * r), (1.0 * r, 0, -0.08 * r)], IRON, bone_, face=X)

def femur(b, p0, p1, r, bone_):
    """A long bone with knobbed ends."""
    p0, p1 = V(p0), V(p1)
    ts = (0.0, 0.07, 0.16, 0.84, 0.93, 1.0)
    rs = (r * 1.25, r * 1.5, r * 0.9, r * 0.9, r * 1.5, r * 1.25)
    b.tube([p0.lerp(p1, t) for t in ts], rs, bone_, lambda t, th, co: mix(BONE_D, BONE_L, 0.5 + 0.5 * cos(th + 2.4)), n=6, capk=0.5)

def gargoyle(b, p, a, sz, bone_):
    """A crouching winged gargoyle at p (its feet), facing a (degrees about Z), about 0.36 * sz tall without its wings."""
    col = lambda t, th, co: mix(GARG_D, GARG, ss(-0.5, 0.9, sin(th)) * (0.6 + 0.4 * t))
    with moved(b, Matrix.Translation(V(p)) @ Rz(a * D) @ Matrix.Scale(sz * 1.15, 4)):
        b.tube([(-0.08, 0, 0.06), (-0.04, 0, 0.15), (0.04, 0, 0.24)], [(0.10, 0.09), (0.095, 0.085), (0.06, 0.055)], bone_, col, n=6, k=5, up=X, capk=0.4)
        flat(b)
        b.blob(V((0.10, 0, 0.29)), V((0.085, 0, -0.025)), 0.065, 0.06, bone_, col, up=Z, n=6, k=4)       # head and muzzle
        flat(b)
        for s in (1, -1):
            b.tube([(0.07, s * 0.045, 0.33), (0.04, s * 0.085, 0.40)], [0.024, 0.003], bone_, GARG, n=4, capk=0.5)             # ear
            b.tube([(0.05, s * 0.065, 0.20), (0.11, s * 0.07, 0.09), (0.12, s * 0.07, 0.0)], [0.028, 0.024, 0.03], bone_, col, n=4, capk=0.3)   # foreleg
            flat(b)
            b.tube([(-0.02, s * 0.09, 0.0), (-0.06, s * 0.10, 0.10), (0.04, s * 0.095, 0.03)], [0.035, 0.055, 0.03], bone_, col, n=4, capk=0.3)   # haunch
            flat(b)
            # the wing: a broad pointed blade spread to the side behind the shoulder, facing forward
            b.tube([(-0.05, s * 0.05, 0.20), (-0.10, s * 0.17, 0.32), (-0.12, s * 0.28, 0.38), (-0.12, s * 0.38, 0.34)],
                   [(0.04, 0.012), (0.12, 0.012), (0.10, 0.01), (0.008, 0.006)], bone_,
                   lambda t, th, co: mix(GARG_D, GARG, 0.3 + 0.7 * abs(cos(th))), n=4, k=7, up=X, capk=0.5)
            flat(b)

def flask(b, c, h, bone_, seed):
    """A round-bellied flask of glowing red liquid, h tall, standing at c."""
    c = V(c)
    r = h * 0.27
    zs = (0.0, 0.03, 0.22, 0.42, 0.55, 0.92, 1.0)
    rs = (r * 0.6, r * 0.95, r * 1.0, r * 0.7, r * 0.3, r * 0.3, r * 0.36)
    def col(t, th, co):
        k = (co.z - c.z) / h
        if k > 0.9:
            return WOOD
        return mix(G_DARK, G_RED, 0.25 + 0.4 * cos(th - 2.2)) if k < 0.5 else mix(GLASS, G_DARK, 0.6)
    b.tube([c + Z * h * z for z in zs], rs, bone_, col, n=6, up=X, mat=GLOW, capk=0.2)

# ------------------------------------------------------------------ model
def build_base(b):
    """The bare base: flagstone slab, the nave's plinth, the door's sill and pedestals, the piers' feet and the low walls."""
    pl = lambda co: mix(STONE_D, STONE, 0.15 + 0.5 * ss(Z_SLAB, Z_PL, co.z))
    stack(b, -0.03, 0, [(1.33, 0.93, Z_SLAB), (1.33, 0.93, Z_PL - 0.03), (1.30, 0.90, Z_PL)], 'root', pl, caps=(False, True))
    stack(b, 1.36, 0, [(0.14, 0.36, Z_SLAB), (0.14, 0.36, 0.13)], 'root', mix(STONE_D, STONE, 0.6), caps=(False, True))     # the sill
    for s in (1, -1):
        stack(b, 1.33, s * 0.47, [(0.125, 0.145, Z_SLAB), (0.125, 0.145, 0.12), (0.105, 0.125, 0.14), (0.105, 0.125, 0.33), (0.115, 0.135, 0.36)],
              'root', stone(seed=5.0, z1=0.5), caps=(False, True))
    for x, s in PIERS:
        stack(b, x, s * PIER_Y, [(0.175, 0.175, Z_SLAB), (0.175, 0.175, 0.15), (0.14, 0.14, 0.19)], 'root', stone(seed=2.0, z1=0.4), caps=(False, True))
    for s in (1, -1):
        for x0, x1 in zip(PIER_X, PIER_X[1:]):
            stack(b, (x0 + x1) / 2, s * PIER_Y, [((x1 - x0) / 2 - 0.15, 0.055, Z_SLAB), ((x1 - x0) / 2 - 0.15, 0.055, 0.15)], 'root',
                  stone(seed=3.0, z1=0.4), caps=(False, True))

def build_walls(b):
    wall = stone(seed=1.0)
    for s in (1, -1):
        grid(b, lambda u, v: V((XB + (XW - XB) * u, s * WY, Z_PL - 0.02 + (Z_EAVE - 0.1 - Z_PL) * v)), 11, 4, wall, 'walls', face=Y * s)
    # the skull frieze under the eaves, with taller blocks where the buttresses land
    stack(b, (XB + XW) / 2 - 0.01, 0, [((XW - XB) / 2, WY + 0.03, 1.16), ((XW - XB) / 2, WY + 0.08, 1.19), ((XW - XB) / 2, WY + 0.08, Z_EAVE)],
          'walls', lambda co: mix(BONE_D, BONE, 0.6 * ss(1.16, Z_EAVE, co.z)), caps=(False, False))
    poly(b, [(XB, -WY - 0.08, Z_EAVE), (XW, -WY - 0.08, Z_EAVE), (XW, WY + 0.08, Z_EAVE), (XB, WY + 0.08, Z_EAVE)], STONE_D, 'walls', face=Z)   # seen only while the roof is missing
    for x, s in PIERS:
        stack(b, max(XB + 0.09, min(XW - 0.10, x)), s * (WY + 0.07), [(0.085, 0.055, 1.12), (0.085, 0.055, 1.40), (0.07, 0.04, 1.43)], 'walls',
              lambda co: mix(BONE_D, BONE, ss(1.12, 1.43, co.z)))
    for i, (x, s) in enumerate(WINS):
        n = Y * s
        o = V((x, s * (WY + 0.004), 0))
        shape = parch(0.12, 1.00, 0.46)
        poly(b, [o + X * y + Z * z for y, z in shape], glow_pane(shape, 0.46, 1.00, 0.12), 'win%d' % i, GLOW, face=n)
        core = parch(0.055, 0.84, 0.52, 3)
        poly(b, [o + n * 0.004 + X * y + Z * z for y, z in core], [mix(G_RED, G_HOT, ss(0.84, 0.52, z)) for _, z in core], 'wc%d' % i, GLOW, face=n)
        arch_tube(b, o + n * 0.01, X, parch(0.15, 1.05, 0.43), (0.034, 0.045), 'walls', lambda t, th, co: mix(STONE_D, STONE_L, ss(0.4, 1.0, sin(th))), n)
        bar(b, o + n * 0.012 + Z * 0.46, o + n * 0.012 + Z * 0.98, 0.012, 0.014, 'walls', IRON, n)                       # mullion
        bar(b, o + n * 0.02 - X * 0.19 + Z * 0.42, o + n * 0.02 + X * 0.19 + Z * 0.42, 0.03, 0.04, 'walls', STONE_L, n)  # sill
    for i, (x, s) in enumerate([(x, s) for s in (-1, 1) for x in PIER_X[1:3]]):
        p = V((x, s * (WY + 0.018), 1.13))
        b.tube([p, p - Z * 0.24, p - Z * 0.34], [(0.055, 0.007), (0.055, 0.007), (0.004, 0.004)], 'ban%d' % i,
               lambda t, th, co: mix(BANNER, G_DARK, 0.5 * t), n=4, up=Y * s, capk=0.2)
        flat(b)

def gable(b, x0, x1, hw, bone_, color, door=None):
    """A gable wall between the planes x0 (its outer face) and x1, half width hw; door: the doorway's arch."""
    out = [(-hw, Z_PL - 0.02), (hw, Z_PL - 0.02), (hw, Z_EAVE + 0.04), (0.0, Z_APEX), (-hw, Z_EAVE + 0.04)]
    fx = X if x0 > x1 else -X
    loft(b, [[(x, y, z) for y, z in out[1:] + out[:1]] for x in (x0, x1)], color, bone_, closed=False, face=lambda c: V((0, c.y, 0)))
    poly(b, [(x1, y, z) for y, z in out], color, bone_, face=-fx)
    if door is None:
        poly(b, [(x0, y, z) for y, z in out], color, bone_, face=fx)
        return
    k = len(door) // 2                                     # the face in two halves round the doorway
    for half, s in ((door[:k + 1], 1), (door[k:], -1)):
        pts = [(s * hw, Z_PL - 0.02), (s * hw, Z_EAVE + 0.04), (0.0, Z_APEX)] + (half[::-1] if s > 0 else half)
        poly(b, [(x0, y, z) for y, z in pts], color, bone_, face=fx)

def build_front(b):
    wall = stone(seed=4.0, z1=2.2)
    door = parch(DW, DT, Z_PL - 0.02, 6)
    gable(b, XF, XW, FY, 'front', wall, door)
    # the doorway: a stone reveal and a dark lining, and inside it the red-lit tunnel
    loft(b, [[(x, y, z) for y, z in door] for x in (XF, XD - 0.01)], lambda co: mix(STONE, STONE_D, ss(XF, XF - 0.14, co.x)), 'front', closed=False, face=lambda c: V((0, -c.y, 0)))
    poly(b, [(XD - 0.01, y, z) for y, z in door], STONE_D, 'front', face=X)
    inner = parch(DW - 0.006, DT - 0.008, Z_PL + 0.003, 6)
    xs = (XF - 0.12, XF - 0.22, XF - 0.33, XD)
    def lit(co):
        k = ss(XF - 0.12, XD, co.x)
        return mix(mix(mix(G_DARK, G_RED, 0.3), G_RED, k), G_HOT, 0.7 * ss(0.25, 1.0, k) * ss(DT, Z_PL, co.z))
    loft(b, [[(x, y, z) for y, z in inner] for x in xs], lit, 'door', GLOW, closed=False, face=lambda c: V((0, -c.y, 0)))
    poly(b, [(XD, y, z) for y, z in inner], [mix(G_RED, G_HOT, 0.35 + 0.65 * ss(DT, Z_PL, z)) for y, z in inner], 'door', GLOW, face=X)
    grid(b, lambda u, v: V((XD + (XF - 0.12 - XD) * u, (DW - 0.006) * (2 * v - 1), Z_PL + 0.003)), 3, 2,
         lambda co: mix(mix(G_RED, G_HOT, 0.4), mix(G_DARK, G_RED, 0.3), ss(XD, XF - 0.12, co.x)), 'door', GLOW)
    core = parch(0.14, 0.78, Z_PL + 0.01, 4)
    poly(b, [(XD + 0.006, y, z) for y, z in core], [mix(G_HOT, G_CORE, 0.3 + 0.7 * ss(0.78, Z_PL, z)) for y, z in core], 'core', GLOW, face=X)
    # red light spilling over the threshold and the sill
    grid(b, lambda u, v: V((XF - 0.12 + 0.37 * u, (DW - 0.01 - 0.04 * u) * (2 * v - 1), (Z_PL + 0.004) if u < 0.4 else 0.134)), 3, 2,
         lambda co: mix(mix(G_DARK, G_RED, 0.30), mix(STONE_D, G_DARK, 0.15), ss(XF - 0.12, XF + 0.20, co.x)), 'door', GLOW)
    # the frame, the rune arch round it and the corner pilasters
    arch_tube(b, (XF + 0.012, 0, 0), Y, parch(DW + 0.03, DT + 0.05, Z_PL, 6), (0.032, 0.045), 'front',
              lambda t, th, co: mix(STONE_D, STONE_L, ss(0.3, 1.0, sin(th))), X)
    arch_tube(b, (XF + 0.008, 0, 0), Y, parch(0.385, 1.27, 0.34, 6), (0.058, 0.03), 'front',
              lambda t, th, co: mix(IRON, STONE_D, ss(0.2, 1.0, sin(th))), X)
    for s in (1, -1):
        stack(b, 1.11, s * 0.80, [(0.15, 0.10, Z_PL - 0.02), (0.15, 0.10, 1.37)], 'front', wall, caps=(False, False))
        stack(b, 1.11, s * 0.80, [(0.15, 0.10, 1.37), (0.17, 0.12, 1.40), (0.17, 0.12, 1.48)], 'front', BONE_D, caps=(False, True))
        # the bone-coloured coping up the gable
        n = V((0, s * (Z_APEX - Z_EAVE), FY)).normalized()
        bar(b, V((XF - 0.11, s * (FY + 0.02), Z_EAVE + 0.07)) + n * 0.02, V((XF - 0.11, -s * 0.02, Z_APEX + 0.02)) + n * 0.02, 0.135, 0.04, 'front',
            lambda co: mix(BONE_D, BONE_L, ss(Z_EAVE, Z_APEX, co.z)), n)
    skull(b, (XF + 0.03, 0, Z_APEX - 0.10), 0.115, 'front')               # on the apex, under the gargoyle
    skull(b, (XF + 0.015, 0, 1.60), 0.085, 'front')                       # the medallion over the arch
    stack(b, XF - 0.10, 0, [(0.10, 0.10, Z_APEX - 0.08), (0.10, 0.10, Z_APEX + 0.05)], 'front', BONE_D, caps=(False, True))

def build_cols(b):
    """Two bone columns on each pedestal, carrying a skull."""
    for s in (1, -1):
        for dy in (-0.06, 0.06):
            femur(b, (1.34, s * 0.47 + dy, 0.35), (1.34, s * 0.47 + dy, 0.84), 0.036, 'cols')
        skull(b, (1.33, s * 0.47, 0.95), 0.10, 'cols')

def build_back(b):
    wall = stone(seed=6.0, z1=2.2)
    gable(b, XB - 0.10, XB, WY + 0.08, 'back', wall)
    for s in (1, -1):
        stack(b, -1.25, s * 0.74, [(0.11, 0.11, Z_PL - 0.02), (0.11, 0.11, 1.36)], 'back', wall, caps=(False, False))
        stack(b, -1.25, s * 0.74, [(0.11, 0.11, 1.36), (0.13, 0.13, 1.38), (0.13, 0.13, 1.46)], 'back', BONE_D, caps=(False, True))
        n = V((0, s * (Z_APEX - Z_EAVE), WY + 0.08)).normalized()
        bar(b, V((XB - 0.05, s * (WY + 0.10), Z_EAVE + 0.07)) + n * 0.02, V((XB - 0.05, -s * 0.02, Z_APEX + 0.02)) + n * 0.02, 0.075, 0.04, 'back',
            lambda co: mix(BONE_D, BONE_L, ss(Z_EAVE, Z_APEX, co.z)), n)

def build_roof(b):
    for s in (1, -1):
        grid(b, lambda u, v: V((XB - 0.02 + (XW - XB + 0.04) * u, s * RY * (1 - v), Z_EAVE + (Z_RIDGE - Z_EAVE) * v)), 10, 5, slate, 'roof')
    bar(b, (XB, 0, Z_RIDGE + 0.005), (XW, 0, Z_RIDGE + 0.005), 0.03, 0.03, 'crest', IRON, Z)
    x = XB + 0.12
    while x < XW - 0.05:                                    # iron cresting
        if abs(x - SX) > 0.27:
            stack(b, x, 0, [(0.014, 0.014, Z_RIDGE + 0.02), (0.022, 0.022, Z_RIDGE + 0.12), (0.001, 0.001, Z_RIDGE + 0.23)], 'crest', IRON, caps=(False, False))
        x += 0.135

def build_dormers(b):
    hw, zb, zw, za, yf = 0.19, roof_z(0.70), 1.76, 2.04, 0.70
    yw, yr = RY - (zw - Z_EAVE) / KR, RY - (za - Z_EAVE) / KR
    for i, (x, s) in enumerate(DORMS):
        bn = 'dorm%d' % i
        wall = stone(seed=7.0, z1=2.4)
        poly(b, [(x - hw, s * yf, zb), (x + hw, s * yf, zb), (x + hw, s * yf, zw), (x, s * yf, za), (x - hw, s * yf, zw)], wall, bn, face=Y * s)
        for e in (1, -1):
            poly(b, [(x + e * hw, s * yf, zb), (x + e * hw, s * yf, zw), (x + e * hw, s * yw, zw)], wall, bn, face=X * e)
            poly(b, [(x + e * (hw + 0.035), s * (yf + 0.035), zw - 0.05), (x, s * (yf + 0.035), za + 0.005), (x, s * (yr - 0.02), za + 0.005),
                     (x + e * (hw + 0.035), s * (yw - 0.03), zw - 0.05)], slate, bn, face=Z)
            poly(b, [(x + e * (hw + 0.035), s * (yf + 0.035), zw - 0.05), (x, s * (yf + 0.035), za + 0.005), (x, s * (yf + 0.035), za - 0.04),
                     (x + e * (hw + 0.035), s * (yf + 0.035), zw - 0.095)], IRON, bn, face=Y * s)                    # the roof's edge
        shape = parch(0.10, zw + 0.10, zb + 0.06, 3)
        poly(b, [(x + y, s * (yf + 0.004), z) for y, z in shape], glow_pane(shape, zb + 0.06, zw + 0.10, 0.10), 'dw%d' % i, GLOW, face=Y * s)

ZL = Z_RIDGE + 0.22                # the lantern's floor
ZP = ZL + 0.50                     # the foot of the spire
ZT = ZP + 0.78                     # its tip
ZBAT = ZT + 0.14                   # the bat's feet

def build_spire(b):
    wall = stone(seed=8.0, z1=3.0)
    stack(b, SX, 0, [(0.19, 0.19, 1.72), (0.19, 0.19, ZL - 0.08)], 'spire', wall, caps=(False, False))
    led = lambda co: mix(BONE_D, BONE_L, 0.5 + 0.5 * hsh(co.z, 1.0))
    stack(b, SX, 0, [(0.22, 0.22, ZL - 0.10), (0.25, 0.25, ZL - 0.07), (0.25, 0.25, ZL)], 'spire', led)
    stack(b, SX, 0, [(0.12, 0.12, ZL), (0.12, 0.12, ZP - 0.06)], 'spire', IRON, caps=(False, False))        # the dark of the lantern
    for sx in (1, -1):
        for sy in (1, -1):
            stack(b, SX + sx * 0.195, sy * 0.195, [(0.045, 0.045, ZL), (0.045, 0.045, ZP - 0.06)], 'spire', lambda co: mix(BONE_D, BONE_L, ss(ZL, ZP, co.z)), caps=(False, False))
    for a in range(4):                                      # a pointed arch between the posts on every side
        n, t = rad4(a), rad4(a + 1)
        arch_tube(b, V((SX, 0, 0)) + n * 0.20, t, parch(0.15, ZP - 0.07, ZL + 0.02, 3), (0.032, 0.035), 'spire', BONE, n, n=4, e=2)
    stack(b, SX, 0, [(0.24, 0.24, ZP - 0.08), (0.27, 0.27, ZP - 0.05), (0.27, 0.27, ZP)], 'spire', led)
    stack(b, SX, 0, [(0.23, 0.23, ZP), (0.012, 0.012, ZT)], 'spire', slate, caps=(False, False))
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        o = V((SX, 0, 0))
        A, B, C = o + n * 0.26 + t * 0.18 + Z * ZP, o + n * 0.26 - t * 0.18 + Z * ZP, o + n * 0.24 + Z * (ZP + 0.30)
        Dp = o + n * 0.07 + Z * (ZP + 0.28)
        poly(b, [A, B, C], [BONE_D, BONE_D, BONE_L], 'spire', face=n)                                           # the gablet over the arch
        poly(b, [A, C, Dp], slate, 'spire', face=Z); poly(b, [C, B, Dp], slate, 'spire', face=Z)
        c = o + (n + t) * 0.23 + Z * ZP                                                                  # a bone rib up every edge of the spire
        b.tube([c, c.lerp(o + Z * ZT, 0.5), o + Z * (ZT + 0.01)], [0.03, 0.024, 0.012], 'spire', lambda t_, th, co: mix(BONE_D, BONE_L, 0.5 + 0.5 * sin(th)), n=4, up=n + t, capk=0.3)
        flat(b)
    b.tube([(SX, 0, ZT - 0.02), (SX, 0, ZT + 0.03), (SX, 0, ZT + 0.07), (SX, 0, ZBAT + 0.02)], [0.022, 0.04, 0.02, 0.012], 'spire', IRON, n=6, up=X, capk=0.3)
    flat(b)
    # the bat finial: its wings spread across the game camera's view
    with moved(b, Matrix.Translation((SX, 0, ZBAT)) @ Rz(BAT_A)):
        b.tube([(0, 0, 0), (0, 0, 0.10), (0, 0, 0.19)], [(0.014, 0.014), (0.04, 0.035), (0.024, 0.024)], 'bat', IRON, n=4, up=Y, capk=0.5)
        flat(b)
        for s, bn in ((1, 'batL'), (-1, 'batR')):
            b.tube([(s * 0.024, 0, 0.21), (s * 0.04, 0, 0.29)], [0.014, 0.002], 'bat', IRON, n=4, capk=0.5)        # ear
            b.tube([(s * 0.02, 0, 0.10), (s * 0.13, 0, 0.23), (s * 0.25, 0, 0.26), (s * 0.37, 0, 0.17)],
                   [(0.045, 0.008), (0.10, 0.008), (0.085, 0.007), (0.008, 0.005)], bn, lambda t, th, co: mix(IRON, STONE, 0.5 * abs(cos(th))), n=4, k=7, up=Y, capk=0.5)
            flat(b)

def rad4(a): return V((round(cos(a * pi / 2)), round(sin(a * pi / 2)), 0))

def build_table(b):
    """The alchemist's table on the near slope, between the dormers."""
    wood = lambda co: mix(WOOD, STONE_D, 0.4 * hsh(round(co.x * 9), round(co.y * 9), 2.0))
    stack(b, SX, -0.61, [(0.25, 0.15, 1.575), (0.25, 0.15, 1.62)], 'table', wood)
    for e in (1, -1):
        stack(b, SX + e * 0.21, -0.72, [(0.022, 0.022, Z_EAVE), (0.022, 0.022, 1.58)], 'table', wood, caps=(False, False))
    bar(b, (SX - 0.21, -0.72, 1.46), (SX + 0.21, -0.72, 1.46), 0.015, 0.015, 'table', wood, Y)
    for i, (x, y, h) in enumerate(FLASKS):
        flask(b, (SX + x, y, 1.62), h, 'fl%d' % i, i)

def build_piers(b):
    for i, (x, s) in enumerate(PIERS):
        bn, y = 'pier%d' % i, s * PIER_Y
        wall = stone(seed=9.0 + i, z1=1.0)
        stack(b, x, y, [(0.125, 0.125, 0.17), (0.125, 0.125, 0.84)], bn, wall, caps=(False, False))
        stack(b, x, y, [(0.15, 0.15, 0.83), (0.155, 0.155, 0.85), (0.155, 0.155, 0.90), (0.115, 0.115, 0.93)], bn, BONE_D, caps=(True, True))
        stack(b, x, y, [(0.095, 0.095, 0.93), (0.07, 0.07, 1.05), (0.008, 0.008, 1.36)], bn, lambda co: mix(BONE_D, BONE_L, ss(0.9, 1.3, co.z)), caps=(False, False))
        stack(b, x + 0.0, y + s * 0.13, [(0.045, 0.012, 0.42), (0.045, 0.012, 0.70)], bn, BANNER)        # a small banner on its outer face
        # the flying buttress: a ribbed bone arc up to the frieze
        pts = cr([V((x, s * yy, z)) for yy, z in ((1.25, 0.82), (1.15, 1.07), (0.98, 1.20), (0.77, 1.23))], 13)
        b.tube(pts, [(0.10, 0.08) if j % 2 == 0 else (0.06, 0.05) for j in range(13)], 'fly%d' % i,
               lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.3, 0.9, sin(th))), n=6, up=Z, capk=0.3)
        flat(b)

def build_fences(b):
    for s in (1, -1):
        for x0, x1 in zip(PIER_X, PIER_X[1:]):
            y = s * PIER_Y
            bar(b, (x0 + 0.13, y, 0.29), (x1 - 0.13, y, 0.29), 0.012, 0.012, 'fence', IRON, Z)
            k = 4
            for j in range(k):
                x = x0 + 0.13 + (x1 - x0 - 0.26) * (j + 0.5) / k
                stack(b, x, y, [(0.011, 0.011, 0.15), (0.011, 0.011, 0.36), (0.02, 0.02, 0.38), (0.001, 0.001, 0.45)], 'fence', IRON, caps=(False, False))

def build(b):
    vert = b.vert                                           # nothing overhangs the footprint or goes below the ground
    over = [0.0]
    ext = [9.0, -9.0, 9.0, -9.0]
    def clamped(co, color, bone_, t):
        over[0] = max(over[0], abs(co.x) - 1.5, abs(co.y) - 1.5, -co.z)
        ext[:] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y)]
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    flag = lambda co: mix(STONE_D, STONE, 0.25 + 0.5 * hsh(round(co.x * 2.3), round(co.y * 2.3), 1.0))
    stack(b, 0, 0, [(1.5, 1.5, 0.0), (1.5, 1.5, Z_SLAB * SC)], 'root', mix(STONE_D, STONE, 0.3), caps=(True, False))
    grid(b, lambda u, v: V((-1.5 + 3 * u, -1.5 + 3 * v, Z_SLAB * SC)), 6, 6, flag, 'root')
    ext[:] = [9.0, -9.0, 9.0, -9.0]
    b.vert = lambda co, color, bone_, t: clamped(TM @ V(co), color, bone_, t)
    build_base(b)
    build_walls(b)
    build_front(b)
    build_cols(b)
    build_back(b)
    build_roof(b)
    build_dormers(b)
    build_spire(b)
    build_table(b)
    build_piers(b)
    build_fences(b)
    for i, (p, a, sz, _) in enumerate(GARGS):
        gargoyle(b, p, a, sz, 'garg%d' % i)
    print('UNIT overhang before clamping %.3f, chapel x %.3f..%.3f y %.3f..%.3f' % (over[0], *ext), flush=True)

# ------------------------------------------------------------------ clips
NP, NW, ND, NF, NG = len(PIERS), len(WINS), len(DORMS), len(FLASKS), len(GARGS)
PIERN = ['pier%d' % i for i in range(NP)]; FLYN = ['fly%d' % i for i in range(NP)]
WINN = ['win%d' % i for i in range(NW)]; WCN = ['wc%d' % i for i in range(NW)]
DORMN = ['dorm%d' % i for i in range(ND)]; DWN = ['dw%d' % i for i in range(ND)]
FLN = ['fl%d' % i for i in range(NF)]; GARGN = ['garg%d' % i for i in range(NG)]
BANN = ['ban%d' % i for i in range(4)]
TURNED = BANN + ['batL', 'batR']
SCALED = (PIERN + FLYN + WINN + WCN + DORMN + DWN + FLN + GARGN + BANN +
          ['walls', 'front', 'back', 'roof', 'crest', 'spire', 'bat', 'table', 'fence', 'cols', 'door', 'core'])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    sc['core'] = uni(1 + 0.16 * sin(w))                                   # the fire behind the door breathes
    for i in range(NW):
        sc['wc%d' % i] = uni(1 + 0.22 * sin(w + 1.0 + 2.1 * i))
    for i in range(ND):
        sc['dw%d' % i] = uni(1 + 0.05 * sin(w + 0.5 + 1.7 * i))
    for i in range(NF):                                                   # the flasks bubble
        k = 0.07 * sin(2 * w + 1.3 * i)
        sc['fl%d' % i] = (1 - 0.5 * k, 1 + k, 1 - 0.5 * k)
    for i, (x, s) in enumerate([(x, s) for s in (-1, 1) for x in PIER_X[1:3]]):
        fk['ban%d' % i] = (turned(Rx(s * 5 * D * (1 + sin(w + 1.9 * i))) @ Ry(3 * D * sin(w + 0.7 * i))),)
    fk['batL'] = (turned(Rz(BAT_A) @ Ry(-9 * D * sin(w)) @ Rz(-BAT_A)),)
    fk['batR'] = (turned(Rz(BAT_A) @ Ry(9 * D * sin(w)) @ Rz(-BAT_A)),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['walls'] = (1.0, curve([(0, 0.02, 's'), (12, 1.04, 'o'), (14, 1.0, 's')], f), 1.0)       # the walls rise out of the plinth
    g = curve([(0, 0.55, 's'), (17, 1.0, 'o')], f)                                              # the gables follow them
    sc['front'] = sc['back'] = (1.0, g, 1.0)
    for k in range(NP):                                                                         # the piers, from the back to the front
        i = (k // 2) + (k % 2) * 4
        t0 = 8 + 1.6 * k
        sc['pier%d' % i] = OFF if f < t0 else (1.0, grow(f, t0, 8), 1.0)
        t1 = 28 + 1.3 * k
        sc['fly%d' % i] = OFF if f < t1 else uni(grow(f, t1, 8))
    sc['fence'] = (1.0, curve([(20, 0.02, 's'), (28, 1.0, 'o')], f), 1.0)
    sc['roof'] = OFF if f < 14 else (1.0, curve([(14, 0.02, 's'), (26, 1.05, 'o'), (29, 1.0, 's')], f), 1.0)
    for i in range(ND):
        sc['dorm%d' % i] = OFF if f < 26 + 2 * i else uni(grow(f, 26 + 2 * i, 7))
        sc['dw%d' % i] = OFF if f < 58 + 1.5 * i else uni(grow(f, 58 + 1.5 * i, 6))
    sc['crest'] = OFF if f < 30 else (1.0, grow(f, 30, 8), 1.0)
    sc['spire'] = OFF if f < 30 else (1.0, grow(f, 30, 14), 1.0)
    sc['cols'] = OFF if f < 34 else (1.0, grow(f, 34, 8), 1.0)
    sc['table'] = OFF if f < 40 else uni(grow(f, 40, 7))
    for i in range(NF):
        sc['fl%d' % i] = OFF if f < 46 + i else uni(grow(f, 46 + i, 5))
    for i in range(NG):
        sc['garg%d' % i] = OFF if f < 42 + 2 * i else uni(grow(f, 42 + 2 * i, 7))
    for i in range(4):
        sc['ban%d' % i] = OFF if f < 44 + i else (1.0, grow(f, 44 + i, 6), 1.0)
    sc['bat'] = OFF if f < 48 else uni(grow(f, 48, 8))
    for i in range(NW):                                                                         # the lights last
        sc['win%d' % i] = OFF if f < 54 + 1.5 * i else uni(grow(f, 54 + 1.5 * i, 6))
    sc['door'] = OFF if f < 56 else uni(grow(f, 56, 9))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ, so each gets its own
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

NOTE = ('The stone is dark: near-black blue-grey blocks and dark slate, as dark as in the illustration; it must stay dark, never pale or light grey. '
        'Only the bone-coloured trim, skulls and bones are light. The glowing red windows, the red-lit doorway and the red flasks stay exactly as '
        'rendered: keep their shapes and paint nothing over them. Keep every wall, pier, buttress, dormer, spire and statue exactly where the render '
        'shows it and add no parts. ')

TOP_NOTE = ('The chapel stands turned on a large square slab of dark flagstones that fills the whole square of the render: paint that square '
            'slab too, as dark stone flags right up to its four straight edges, and keep the chapel as small on it as rendered. ')

UNIT = dict(
    slug='alchemical_ossuary',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/alchemical_ossuary_idle.png',
    describe='a small gothic bone-house chapel of a vampire coven: a nave of near-black blue-grey stone blocks with pointed windows glowing red, a bone-coloured frieze of skulls under the eaves, a steep dark slate roof with iron cresting, small dormers and a wooden table of red potion flasks, a central bell-cote with bone-coloured arches and a bone-ribbed slate spire topped by a bat; a front gable with a deep red-lit pointed doorway inside a dark arch of glowing red runes, crossed bones and skulls, bone columns carrying skulls, stone gargoyles on the corners and gables; stone piers with bone-coloured pointed caps along the flanks, joined to the walls by ribbed bone flying buttresses and by low walls with black iron fences, all on a dark flagstone base',
    paint_style='hand-painted dark gothic fantasy look: near-black blue-grey stone blocks with thin lighter worn edges and deep black joints, dark blue-grey roof slates of slightly varied tone, ivory bone trim, skulls and long bones with brown shading, grey stone gargoyles, black wrought iron spikes, small dark red banners, red glowing glass and runes. Strong contrast between the dark stone and the pale bone. No moss, no snow, no bright colours besides the red.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
