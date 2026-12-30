"""Flesh Forge (Nocturne Coven production building, footprint 3 x 3 cells = 3 x 3 m): a gothic smithy of near-black
stone on a stepped plinth with corner piers, under a steep, sagging black slate roof with two dormers per slope.
Three giant segmented bone ribs arch over the roof from eave to eave and end in up-curled horn tips with iron cuffs
and red wraps. The -Y flank has the furnace: a round stone arch with an iron grate, a 0.42 m deep glowing cavity
with a coal bed and flames, red runes round it and pointed red windows. The front gable (+X) has an arched double
door, a timber lintel with two tattered red banners and a big horned beast skull with bat wings. Red lanterns and
a hook hang on chains from the horn tips. An anvil, bone heaps, a coal heap and a trough stand on the slab.
Run: ../../kit/unit.sh buildings/flesh_forge stills clip=Idle clip=Construct

The artwork shows no chimney and no smoke, so there is none (the catalog words mention one; the artwork decides).
The door faces local +X and the whole building is turned by YAW, so the game camera sees the furnace flank at the
lower left and the door gable at the lower right, as the artwork draws them. The flanks differ: a paint view each.
No weapon, so no fx_muzzle. Glow materials are constant: the furnace lights by growing out of its back wall.
Idle: flames and the hot core flicker, the coals breathe, lanterns, hook and banners sway.
Construct: slab and plinth are the bare base; walls and gables rise, the ribs arch over from the eaves, the roof
rises, dormers and ridge spikes grow, skull, banners, chains and props appear, windows, runes and the furnace light last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, asin, sqrt

# ------------------------------------------------------------------ colours and materials
STONE = L(0.25, 0.26, 0.30); STONE_D = L(0.14, 0.14, 0.17); STONE_L = L(0.35, 0.36, 0.40)
SOOT = L(0.07, 0.06, 0.06)
SLATE = L(0.19, 0.20, 0.25); SLATE_L = L(0.29, 0.31, 0.37); SLATE_D = L(0.11, 0.11, 0.15)
BONE = L(0.80, 0.74, 0.60); BONE_D = L(0.56, 0.50, 0.40); BONE_L = L(0.90, 0.86, 0.74)
HORN = L(0.50, 0.40, 0.28)
IRON = L(0.09, 0.09, 0.11); IRON_L = L(0.22, 0.21, 0.22)
WOOD = L(0.33, 0.21, 0.14); WOOD_D = L(0.20, 0.13, 0.09)
BANNER = L(0.40, 0.08, 0.08); WRAP = L(0.42, 0.12, 0.10)
G_DARK = L(0.40, 0.06, 0.03); G_RED = L(0.92, 0.15, 0.05); G_HOT = L(1.0, 0.46, 0.12); G_CORE = L(1.0, 0.86, 0.52)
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

def stone(lo=STONE_D, hi=STONE, seed=0.0, z1=1.2):
    """Dark stone, lighter upward, mottled in blocks."""
    return lambda co: mix(mix(lo, hi, ss(0.0, z1, co.z)), STONE_L, 0.22 * hsh(round(co.x * 4), round(co.y * 4), round(co.z * 5), seed))

def slate(co):
    k = hsh(round(co.x * 6), round(co.y * 7), 3.0)
    return mix(mix(SLATE_D, SLATE, 0.3 + 0.7 * k), SLATE_L, 0.5 * ss(0.6, 1.0, k))

def bonec(t, th, co):
    return mix(BONE_D, BONE_L, 0.25 + 0.75 * hsh(round(co.x * 9), round(co.y * 9), round(co.z * 9)) * (0.5 + 0.5 * cos(th)))

# ------------------------------------------------------------------ dimensions (metres, in the building's own axes)
Z_SLAB = 0.05
PX, PY = 1.20, 1.10                # the plinth's half sizes
Z_PL = 0.34                        # its top
XB, XBI = -1.08, -0.96             # the rear gable: outer and inner face
XF, XFI = 1.04, 0.92               # the front gable
WY = 0.96                          # half width of the body
Z_EAVE = 1.20                      # top of the walls
RY = 1.06                          # the roof's eave
ZE0, Z_RIDGE = 1.18, 2.22
SAG = 0.09                         # how far the ridge sags in the middle
APEX = Z_RIDGE + 0.14              # the gables' parapets stand above the roof
FX, FW, FT, FD = 0.18, 0.30, 0.80, 0.42   # the furnace mouth: centre, half width, top, depth
YB = -WY + FD                      # its back wall
DW, DT = 0.25, 0.92                # the door: half width and top
RIBX = [-0.84, -0.02, 0.80]
DORM_X = [-0.43, 0.39]
DORMS = [(x, s) for s in (-1, 1) for x in DORM_X]
RIBS = [(x, s) for x in RIBX for s in (-1, 1)]
# windows: (x along the wall or y for the rear one, flank, half width, sill, point)
WINS = [(-0.55, -1, 0.11, 0.52, 1.02), (0.855, -1, 0.05, 0.52, 0.94), (-0.45, 1, 0.11, 0.52, 1.02), (0.41, 1, 0.11, 0.52, 1.02)]
PIERS = [(1.05, -0.95), (1.05, 0.95), (-1.05, -0.95), (-1.05, 0.95)]
RUNES = [(FX - 0.52, 0.80), (FX - 0.44, 0.93), (FX - 0.27, 0.99), (FX + 0.29, 0.98), (FX + 0.43, 0.86), (FX + 0.45, 0.66)]
HANG_Y, HANG_Z = 1.245, ZE0 + 0.065      # where the chains hang from the horn tips

def roof_z(x, y):
    """Height of the slate at (x, y): steeper toward the ridge (a flared eave), the ridge sagging in the middle."""
    v = max(0.0, 1 - abs(y) / RY)
    sag = SAG * sin(pi * min(1.0, max(0.0, (x - XB) / (XF - XB)))) * v
    return ZE0 + (Z_RIDGE - ZE0) * (0.66 * v + 0.34 * v * v) - sag

def roof_y(x, z):
    """The |y| at which the slate is at height z."""
    lo, hi = 0.0, RY
    for _ in range(30):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if roof_z(x, m) > z else (lo, m)
    return lo

# The forge is modelled with its door toward local +X and then turned, so that the game camera (30 degrees up, 60
# degrees to the right of +X) sees the furnace flank and the door gable about as the artwork draws them.
YAW = -14 * D
TM = Matrix.Rotation(YAW, 4, 'Z')
TMI = TM.inverted()
_bone = bone
def bone(name, head, tail, parent):
    _bone(name, tuple(TM @ V(head)), tuple(TM @ V(tail)), parent)

def vbone(name, p, parent, world=False):
    """A short upright bone at p."""
    (_bone if world else bone)(name, tuple(p), (p[0], p[1], p[2] + 0.1), parent)

def turned(r):
    """A rotation given in the building's own axes, as the world-axis rotation the rig wants."""
    return Rz(YAW) @ r @ Rz(-YAW)

# props on the slab: (name, world position)
PROPS = [('anvil', (-0.62, -1.24)), ('bones', (-1.22, -1.20)), ('heads', (1.30, -1.05)), ('coal', (0.62, 1.27)),
         ('trough', (1.20, 1.18)), ('barrel', (-1.30, 1.30))]

# ------------------------------------------------------------------ bones
vbone('root', (0, 0, 0), None)
vbone('walls', (0, 0, 0.06), 'root')          # its children lie squashed inside the plinth until it rises
vbone('front', (XF - 0.06, 0, 0.06), 'walls')
vbone('back', (XB + 0.06, 0, 0.06), 'walls')
vbone('roof', (0, 0, 1.06), 'walls')
vbone('crest', (0, 0, Z_RIDGE - 0.25), 'roof')
for i, (x, s) in enumerate(DORMS):
    vbone('dorm%d' % i, (x, s * 0.50, 1.46), 'roof')
    vbone('dw%d' % i, (x, s * 0.80, roof_z(x, 0.86) + 0.12), 'dorm%d' % i)
for i, (x, s) in enumerate(RIBS):
    vbone('rib%d' % i, (x, s * 0.93, 1.14), 'walls')
vbone('ch0', (RIBX[2], -HANG_Y, HANG_Z), 'rib4')     # lantern at the front corner of the furnace flank
vbone('ch1', (RIBX[2], HANG_Y, HANG_Z), 'rib5')      # lantern on the far flank
vbone('ch2', (RIBX[0], -HANG_Y, HANG_Z), 'rib0')     # the hook
vbone('swag', (RIBX[0] + 0.3, -WY + 0.03, 1.03), 'walls')
for i, w in enumerate(WINS):
    vbone('win%d' % i, (w[0], w[1] * (WY - 0.04), 0.70), 'walls')
vbone('win%d' % len(WINS), (XB + 0.05, 0, 1.0), 'back')
NWIN = len(WINS) + 1
vbone('fire', (FX, YB - 0.01, 0.50), 'walls')
vbone('coals', (FX, -WY + 0.24, Z_PL), 'fire')
vbone('core', (FX, YB - 0.02, 0.48), 'fire')
FLAMES = [(-0.13, 0.20, 0.24, 0.0), (0.02, 0.27, 0.30, 2.1), (0.15, 0.17, 0.22, 4.2), (-0.04, 0.12, 0.17, 1.0)]   # x, depth, height, phase
for i, fl in enumerate(FLAMES):
    vbone('flame%d' % i, (FX + fl[0], -WY + fl[1], Z_PL + 0.05), 'fire')
vbone('grate', (FX, -WY + 0.06, 0.40), 'walls')
vbone('runes', (FX, -WY + 0.05, 0.88), 'walls')
vbone('skull', (XF - 0.05, 0, 1.50), 'front')
for i, s in enumerate((-1, 1)):
    vbone('ban%d' % i, (XF + 0.07, s * 0.53, 1.10), 'front')
for i, (n_, p) in enumerate(PROPS):
    vbone('prop%d' % i, (p[0], p[1], 0.02), 'root', world=True)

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

def rarch(w, zt, z0, k=8):
    """A round arch in (y, z): up the side at +w from z0, a half circle whose top is at zt, down the side at -w."""
    zc = zt - w
    return [(w, z0)] + [(w * cos(pi * i / k), zc + w * sin(pi * i / k)) for i in range(k + 1)] + [(-w, z0)]

def hw_point(w, zt):
    """Half width of a pointed arch (as parch) at height z."""
    zs = zt - 1.45 * w
    return lambda z: w if z <= zs else max(0.0, -w + 2 * w * cos(asin(min(1.0, (z - zs) / (zt - zs) * sin(60 * D)))))

def hw_round(w, zt):
    return lambda z: w if z <= zt - w else sqrt(max(0.0, w * w - (z - zt + w) ** 2))

def pane(b, org, across, hw, z0, zt, color, bone_, face, mat=GLOW, nu=4, nv=6):
    """An arch-shaped sheet of quads (glow colours stay on quads): hw(z) is its half width; color is fn(y across, z)."""
    org, across = V(org), V(across)
    def at(u, v):
        z = z0 + (zt - z0) * v * 0.985
        return org + across * (hw(z) * (2 * u - 1)) + Z * z
    grid(b, at, nu, nv, lambda co: color((co - org).dot(across), co.z), bone_, mat, face=face)

def spike(b, p, d, r, h, bone_, color, n=4):
    """A pointed spike of length h from p along d."""
    p, d = V(p), V(d).normalized()
    b.tube([p - d * r * 0.3, p + d * h], [r, 0.002], bone_, color, n=n, capk=0.3)
    flat(b)

def stud(b, p, n, r, bone_, color=BONE):
    """A diamond-shaped pyramid stud lying on a surface with normal n."""
    p, n = V(p), V(n).normalized()
    u = n.cross(Z)
    u = (u if u.length > 0.1 else X).normalized()
    v = u.cross(n)
    cs = [p + u * r * 0.6, p + v * r, p - u * r * 0.6, p - v * r]
    apex = p + n * r * 0.45
    for j in range(4):
        q = [cs[j], cs[(j + 1) % 4], apex]
        poly(b, q, [mix(color, BONE_D, 0.5), mix(color, BONE_D, 0.5), color], bone_, face=n + (q[0] + q[1] - 2 * p).normalized() * 0.5)

def chain(b, pts, bone_, r=0.02):
    """A chain: a four-sided bar whose flat side turns by a quarter at every link."""
    rad = [(r, r * 0.4) if j % 2 == 0 else (r * 0.4, r) for j in range(len(pts))]
    b.tube(pts, rad, bone_, lambda t, th, co: mix(IRON, IRON_L, 0.3 + 0.7 * hsh(round(t * 40))), n=4, capk=0.3)
    flat(b)

def skull(b, c, r, bone_, a=0.0):
    """A human skull of radius r at c, facing the direction a (radians about Z)."""
    with moved(b, Matrix.Translation(V(c)) @ Rz(a)):
        b.blob(V((-0.1 * r, 0, 0.12 * r)), V((r * 1.05, 0, 0)), r * 0.92, r * 0.95, bone_,
               lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.6, 0.8, sin(th)) * (0.6 + 0.4 * t)), up=Z, n=8, k=6)
        stack(b, 0.42 * r, 0, [(0.36 * r, 0.50 * r, -1.0 * r), (0.42 * r, 0.56 * r, -0.30 * r)], bone_, BONE_D)   # jaw and cheekbones
        for s in (1, -1):                                              # eye sockets
            b.blob(V((0.80 * r, s * 0.38 * r, 0.10 * r)), V((0.16 * r, 0, 0)), 0.24 * r, 0.26 * r, bone_, IRON, up=Z, n=6, k=4)
        b.blob(V((0.90 * r, 0, -0.20 * r)), V((0.10 * r, 0, 0)), 0.10 * r, 0.15 * r, bone_, IRON, up=Z, n=4, k=3)

def femur(b, p0, p1, r, bone_):
    """A long bone with knobbed ends."""
    p0, p1 = V(p0), V(p1)
    ts = (0.0, 0.07, 0.16, 0.84, 0.93, 1.0)
    rs = (r * 1.25, r * 1.5, r * 0.9, r * 0.9, r * 1.5, r * 1.25)
    b.tube([p0.lerp(p1, t) for t in ts], rs, bone_, lambda t, th, co: mix(BONE_D, BONE_L, 0.5 + 0.5 * cos(th + 2.4)), n=6, capk=0.5)

# ------------------------------------------------------------------ model
def build_base(b):
    """The bare base: the stepped plinth and the piers' feet."""
    pl = lambda co: mix(mix(STONE_D, STONE, 0.1 + 0.6 * ss(Z_SLAB, Z_PL, co.z)), STONE_L, 0.2 * hsh(round(co.x * 3.3), round(co.y * 3.3), round(co.z * 7), 4.0))
    stack(b, 0, 0, [(PX, PY, Z_SLAB), (PX - 0.03, PY - 0.03, 0.20), (PX - 0.065, PY - 0.065, 0.20), (PX - 0.10, PY - 0.10, Z_PL)], 'root', pl, caps=(False, True))
    for px, py in PIERS:
        stack(b, px, py, [(0.15, 0.15, Z_SLAB), (0.14, 0.14, 0.37), (0.12, 0.12, 0.41)], 'root', stone(seed=2.0, z1=0.5), caps=(False, True))
        sx, sy = (1 if px > 0 else -1), (1 if py > 0 else -1)
        stud(b, (px, py + sy * 0.148, 0.20), Y * sy, 0.055, 'root')
        stud(b, (px + sx * 0.148, py, 0.20), X * sx, 0.055, 'root')
    for s in (1, -1):                                           # studs along the plinth
        for x in (-0.55, -0.05, 0.45) if s > 0 else (-0.62, 0.66):
            stud(b, (x, s * (PY - 0.012), 0.125), Y * s, 0.045, 'root')
    for y in (-0.5, 0.5):
        stud(b, (-PX + 0.012, y, 0.125), -X, 0.045, 'root')

def window(b, i, o, across, n, w, z0, zt, bone_):
    """A pointed window glowing red: the pane on bone win<i>, frame, mullion and sill on bone_."""
    def col(y, z):
        return mix(mix(G_DARK, G_RED, 0.25 + 0.75 * ss(zt, z0, z) * ss(w * 1.2, 0.0, abs(y))), G_HOT, 0.45 * ss(w, 0.0, abs(y)) * ss(z0 + 0.3, z0, z))
    o, across, n = V(o), V(across), V(n)
    pane(b, o + n * 0.016, across, hw_point(w, zt), z0, zt, col, 'win%d' % i, n, nu=4, nv=6)
    arch_tube(b, o + n * 0.01, across, parch(w + 0.03, zt + 0.05, z0 - 0.03), (0.034, 0.045), bone_, lambda t, th, co: mix(STONE_D, STONE_L, ss(0.4, 1.0, sin(th))), n)
    bar(b, o + n * 0.024 + Z * z0, o + n * 0.024 + Z * (zt - 0.02), 0.010, 0.012, bone_, IRON, n)
    if w > 0.08:
        bar(b, o + n * 0.024 + Z * (z0 + (zt - z0) * 0.55) - across * w, o + n * 0.024 + Z * (z0 + (zt - z0) * 0.55) + across * w, 0.010, 0.012, bone_, IRON, n)
    bar(b, o + n * 0.02 - across * (w + 0.07) + Z * (z0 - 0.04), o + n * 0.02 + across * (w + 0.07) + Z * (z0 - 0.04), 0.03, 0.04, bone_, STONE_L, n)

def build_walls(b):
    wall = stone(seed=1.0)
    z0 = Z_PL - 0.02
    # the furnace flank, in pieces round the furnace mouth
    for x0, x1, nu in ((XBI, FX - 0.45, 5), (FX + 0.45, XFI, 2)):
        grid(b, lambda u, v: V((x0 + (x1 - x0) * u, -WY, z0 + (Z_EAVE - z0) * v)), nu, 4, wall, 'walls', face=-Y)
    arch = rarch(FW, FT, z0, 8)
    k = len(arch) // 2
    for half, s in ((arch[:k + 1], 1), (arch[k:], -1)):
        pts = [(s * 0.45, z0), (s * 0.45, Z_EAVE), (0.0, Z_EAVE)] + (half[::-1] if s > 0 else half)
        poly(b, [(FX + dx, -WY, z) for dx, z in pts], wall, 'walls', face=-Y)
    grid(b, lambda u, v: V((XBI + (XFI - XBI) * u, WY, z0 + (Z_EAVE - z0) * v)), 10, 4, wall, 'walls', face=Y)
    # cornice with the blind arcade, and the wall head (seen only while the roof is missing)
    hx, cx = (XFI - XBI) / 2 + 0.02, (XFI + XBI) / 2
    stack(b, cx, 0, [(hx, WY + 0.015, 1.035), (hx, WY + 0.055, 1.06), (hx, WY + 0.055, Z_EAVE)], 'walls',
          lambda co: mix(STONE_D, STONE, 0.3 + 0.5 * hsh(round(co.x * 7), co.z)), caps=(False, False))
    poly(b, [(XBI, -WY - 0.055, Z_EAVE), (XFI, -WY - 0.055, Z_EAVE), (XFI, WY + 0.055, Z_EAVE), (XBI, WY + 0.055, Z_EAVE)], STONE_D, 'walls', face=Z)
    for px, py in PIERS:
        sx, sy = (1 if px > 0 else -1), (1 if py > 0 else -1)
        stack(b, px, py, [(0.12, 0.12, 0.39), (0.12, 0.12, 0.84), (0.135, 0.135, 0.87), (0.135, 0.135, 0.93), (0.105, 0.105, 0.97), (0.105, 0.105, 1.23),
                          (0.125, 0.125, 1.26), (0.125, 0.125, 1.32), (0.03, 0.03, 1.42)], 'walls', stone(seed=3.0 + px + py), caps=(False, True))
        stud(b, (px, py + sy * 0.122, 0.62), Y * sy, 0.06, 'walls')
        stud(b, (px + sx * 0.122, py, 0.62), X * sx, 0.06, 'walls')
    # a buttress under the middle rib on the far flank
    stack(b, RIBX[1], WY + 0.07, [(0.10, 0.09, z0), (0.10, 0.09, 0.78), (0.085, 0.03, 1.04)], 'walls', stone(seed=5.0), caps=(False, False))
    stud(b, (RIBX[1], WY + 0.162, 0.55), Y, 0.05, 'walls')
    for i, (x, s, w, wz0, wzt) in enumerate(WINS):
        window(b, i, (x, s * WY, 0), X, Y * s, w, wz0, wzt, 'walls')

def build_furnace(b):
    """The furnace mouth in the -Y flank: stone reveal and arch, sooty lining, grate; the glow is on the fire bones."""
    arch = rarch(FW, FT, Z_PL, 8)
    inward = lambda c: V((FX - c.x, 0, 0.55 - c.z))
    ring = lambda sh, y: [(FX + dx, y, z) for dx, z in sh]
    loft(b, [ring(arch, -WY - 0.001), ring(arch, -WY + 0.05)], lambda co: mix(STONE, STONE_D, ss(-WY, -WY + 0.05, co.y)), 'walls', closed=False, face=inward)
    loft(b, [ring(arch, -WY + 0.05), ring(arch, YB + 0.016)], SOOT, 'walls', closed=False, face=inward)
    poly(b, ring(arch, YB + 0.016), SOOT, 'walls', face=-Y)
    arch_tube(b, (FX, -WY - 0.012, 0), X, rarch(FW + 0.085, FT + 0.085, Z_PL, 12), (0.08, 0.05), 'walls',
              lambda t, th, co: mix(mix(STONE_D, STONE_L, 0.2 + 0.6 * hsh(floor(t * 13), 7.0)), STONE_D, 0.6 * ss(0.3, -0.6, sin(th))), -Y)
    zc = FT - FW
    for a in (90, 45, 135, 8, 172):
        p = V((FX + (FW + 0.085) * cos(a * D), -WY - 0.064, zc + (FW + 0.085) * sin(a * D)))
        stud(b, p, -Y, 0.05 if a == 90 else 0.04, 'walls')
    # the grate
    y = -WY + 0.022
    for dx in (-0.20, -0.07, 0.07, 0.20):
        bar(b, (FX + dx, y, Z_PL), (FX + dx, y, zc + sqrt(FW * FW - dx * dx)), 0.012, 0.012, 'grate', IRON, -Y)
    for z, hw in ((0.47, FW), (0.63, sqrt(FW * FW - (0.63 - zc) ** 2))):
        bar(b, (FX - hw, y - 0.004, z), (FX + hw, y - 0.004, z), 0.012, 0.012, 'grate', IRON, -Y)

def build_fire(b):
    """Everything that glows in the furnace: lining, back, coal bed, flames, the light on the sill, and the runes."""
    inner = rarch(FW - 0.014, FT - 0.014, Z_PL + 0.004, 8)
    y0 = -WY + 0.05
    def lit(co):
        k = ss(y0, YB, co.y)
        c = mix(mix(G_DARK, G_RED, 0.15), G_RED, ss(0.0, 0.55, k))
        return mix(c, G_HOT, 0.85 * ss(0.3, 1.0, k) * ss(FT, Z_PL, co.z))
    loft(b, [[(FX + dx, y, z) for dx, z in inner] for y in (y0, y0 + 0.08, y0 + 0.20, YB)], lit, 'fire', GLOW, closed=False, face=lambda c: V((FX - c.x, 0, 0.55 - c.z)))
    def back(y, z):
        d = hypot(y / 0.24, (z - 0.47) / 0.26)
        return mix(mix(G_HOT, G_CORE, 0.6 * ss(1.0, 0.2, d)), G_RED, 0.6 * ss(0.8, 1.5, d))
    pane(b, (FX, YB - 0.002, 0), X, hw_round(FW - 0.014, FT - 0.014), Z_PL + 0.004, FT - 0.014, back, 'fire', -Y, nu=6, nv=6)
    def core(y, z):
        return mix(G_CORE, G_HOT, ss(0.15, 1.0, hypot(y / 0.19, (z - 0.44) / 0.24)))
    pane(b, (FX, YB - 0.014, 0), X, hw_round(0.19, 0.66), Z_PL + 0.02, 0.66, core, 'core', -Y, nu=4, nv=5)
    # the coal bed: a glowing mound, yellow-white on top, with dark lumps
    def bed(u, v):
        m = sin(pi * u) ** 1.2 * (0.35 + 0.65 * sin(pi * min(1.0, v * 1.15)))
        j = hsh(round(u * 8), round(v * 5), 9.0)
        return V((FX + (FW - 0.016) * (2 * u - 1), -WY + 0.045 + (FD - 0.05) * v, Z_PL + 0.016 + 0.10 * m + 0.022 * j * sin(pi * u)))
    def bedc(co):
        h = ss(Z_PL + 0.01, Z_PL + 0.115, co.z)
        c = mix(mix(G_RED, G_HOT, ss(0.0, 0.55, h)), G_CORE, ss(0.5, 1.0, h))
        c = mix(c, G_DARK, 0.75 * ss(0.62, 0.8, hsh(round(co.x * 26), round(co.y * 26), 5.0)) * (1 - 0.6 * h))
        return mix(mix(G_DARK, G_RED, 0.4), c, ss(-WY + 0.045, -WY + 0.13, co.y))
    grid(b, bed, 8, 5, bedc, 'coals', GLOW)
    for i, (dx, d, h, ph) in enumerate(FLAMES):
        p = V((FX + dx, -WY + d, Z_PL + 0.06))
        b.tube([p, p + V((0.012, 0, h * 0.42)), p + V((-0.018, 0, h * 0.78)), p + V((0.008, 0, h))], [0.050, 0.060, 0.034, 0.004], 'flame%d' % i,
               lambda t, th, co: mix(mix(G_CORE, G_HOT, ss(0.15, 0.6, t)), G_RED, ss(0.65, 1.0, t)), n=6, k=6, up=Y, mat=GLOW, capk=0.3)
    # the light on the threshold and down the plinth
    prof = [(-WY + 0.05, Z_PL + 0.015), (-PY + 0.10 - 0.010, Z_PL + 0.015), (-PY + 0.065 - 0.014, 0.214)]
    def spill(co):
        k = ss(-WY + 0.05, -PY + 0.06, co.y) + 0.3 * ss(FW * 0.4, FW, abs(co.x - FX))
        return mix(mix(G_DARK, G_RED, 0.25), mix(STONE_D, G_DARK, 0.10), min(1.0, k))
    loft(b, [[(FX + FW * 0.98 * (2 * j / 6 - 1), y, z) for j in range(7)] for y, z in prof], spill, 'fire', GLOW, closed=False, face=lambda c: V((0, -1, 1)))
    for i, (x, z) in enumerate(RUNES):
        for j in range(3):
            a = pi * hsh(i, j, 2.0)
            c = V((x + 0.035 * (hsh(i, j, 3.0) - 0.5), -WY - 0.016, z + 0.045 * (hsh(i, j, 4.0) - 0.5)))
            u, v = V((cos(a), 0, sin(a))), V((-sin(a), 0, cos(a)))
            ln = 0.022 + 0.022 * hsh(i, j, 5.0)
            poly(b, [c - u * ln - v * 0.008, c + u * ln - v * 0.008, c + u * ln + v * 0.008, c - u * ln + v * 0.008], [G_RED, G_HOT, G_HOT, G_RED], 'runes', GLOW, face=-Y)

def gable_half():
    return ([(WY, Z_PL - 0.02), (WY, Z_EAVE - 0.10), (RY + 0.05, Z_EAVE - 0.07), (RY + 0.05, ZE0 + 0.07)] +
            [(y, roof_z(XF, y) + 0.09) for y in (0.85, 0.62, 0.40, 0.20)] + [(0.0, APEX)])

def gable(b, x0, x1, bone_, color, door=None):
    """A gable wall between the planes x0 (its outer face) and x1; door: the doorway's arch."""
    H = gable_half()
    out = [(-y, z) for y, z in H] + [(y, z) for y, z in reversed(H[:-1])]
    fx = X if x0 > x1 else -X
    loft(b, [[(x, y, z) for y, z in out] for x in (x0, x1)], color, bone_, closed=False, face=lambda c: V((0, c.y, c.z - 0.9)))
    poly(b, [(x1, y, z) for y, z in out], STONE_D, bone_, face=-fx)
    if door is None:
        poly(b, [(x0, y, z) for y, z in out], color, bone_, face=fx)
    else:
        k = len(door) // 2
        for half, s in ((door[:k + 1], 1), (door[k:], -1)):
            pts = [(s * y, z) for y, z in H] + (half[::-1] if s > 0 else half)
            poly(b, [(x0, y, z) for y, z in pts], color, bone_, face=fx)
    # bargeboards up the rake, the finial and the kicked-up feet
    xb = x0 + fx.x * 0.03
    for s in (1, -1):
        for (ya, za), (yb, zb) in zip(H[3:], H[4:]):
            bar(b, (xb, s * ya, za - 0.03), (xb, s * yb, zb - 0.03), 0.055, 0.04, bone_, lambda co: mix(IRON, SLATE, 0.3 + 0.5 * hsh(round(co.z * 9), co.y)), fx)
        spike(b, (x0 - fx.x * 0.06, s * (RY + 0.04), ZE0 + 0.06), (0, s * 0.45, 1), 0.04, 0.20, bone_, IRON_L)
    xm = (x0 + x1) / 2
    stack(b, xm, 0, [(0.07, 0.07, APEX - 0.06), (0.08, 0.08, APEX + 0.02), (0.045, 0.045, APEX + 0.06), (0.003, 0.003, APEX + 0.26)], bone_, mix(IRON, SLATE, 0.4), caps=(False, False))
    stud(b, (x0 + fx.x * 0.072, 0, APEX - 0.30), fx, 0.10, bone_, IRON_L)

def build_front(b):
    wall = stone(seed=4.0, z1=2.2)
    z0 = Z_PL - 0.02
    door = rarch(DW, DT, z0, 8)
    gable(b, XF, XFI, 'front', wall, door)
    xd = XF - 0.07
    loft(b, [[(x, y, z) for y, z in door] for x in (XF, xd)], lambda co: mix(STONE, STONE_D, ss(XF, xd, co.x)), 'front', closed=False, face=lambda c: V((0, -c.y, 0.6 - c.z)))
    pane(b, (xd, 0, 0), Y, hw_round(DW, DT), z0, DT, lambda y, z: mix(mix(WOOD_D, WOOD, hsh(round(y * 16), 1.0)), IRON, 0.8 * ss(0.012, 0.0, abs(y))),
         'front', X, mat=ROCK, nu=6, nv=5)
    for s in (1, -1):
        for z in (0.50, 0.74):
            bar(b, (xd + 0.008, s * 0.035, z), (xd + 0.008, s * 0.21, z), 0.022, 0.008, 'front', IRON, X)
        stud(b, (xd + 0.006, s * 0.06, 0.62), X, 0.03, 'front', IRON_L)
    arch_tube(b, (XF + 0.012, 0, 0), Y, rarch(DW + 0.07, DT + 0.07, Z_PL, 12), (0.07, 0.045), 'front',
              lambda t, th, co: mix(mix(STONE_D, STONE_L, 0.2 + 0.6 * hsh(floor(t * 13), 3.0)), STONE_D, 0.6 * ss(0.3, -0.6, sin(th))), X)
    stud(b, (XF + 0.058, 0, DT + 0.07), X, 0.045, 'front')
    bar(b, (XF + 0.05, -0.90, 1.19), (XF + 0.05, 0.90, 1.19), 0.05, 0.05, 'front', lambda co: mix(WOOD_D, WOOD, hsh(round(co.y * 9), 2.0)), X)   # the timber lintel
    for i, s in enumerate((-1, 1)):
        bar(b, (XF + 0.075, s * 0.38, 1.10), (XF + 0.075, s * 0.68, 1.10), 0.012, 0.012, 'front', IRON, X)
        for e in (0.36, 0.70):
            spike(b, (XF + 0.075, s * e, 1.10), (0, s * (1 if e > 0.5 else -1), 0), 0.02, 0.05, 'front', IRON_L)
        x = XF + 0.082
        b.tube([(x, s * 0.53, 1.10), (x, s * 0.53, 0.88), (x + 0.01, s * 0.53, 0.66), (x + 0.01, s * 0.50, 0.53)],
               [(0.105, 0.008), (0.105, 0.008), (0.09, 0.008), (0.02, 0.005)], 'ban%d' % i,
               lambda t, th, co: mix(BANNER, mix(BANNER, IRON, 0.6), 0.6 * t), n=4, up=X, capk=0.2)
        flat(b)

def build_skull(b):
    """The horned beast skull over the door, with red bat wings behind it."""
    bn = 'skull'
    col = lambda t, th, co: mix(BONE_D, BONE_L, 0.35 + 0.65 * ss(-0.25, 0.2, co.z) * (0.6 + 0.4 * hsh(round(co.y * 30), round(co.z * 30))))
    dark = L(0.05, 0.04, 0.04)
    with moved(b, Matrix.Translation((XF + 0.11, 0, 1.52)) @ Ry(8 * D) @ Matrix.Scale(1.22, 4)):
        b.blob(V((0, 0, 0.06)), V((0.16, 0, 0)), 0.19, 0.16, bn, col, up=Z, n=10, k=7)                                   # cranium
        b.tube([(0.08, -0.17, 0.09), (0.135, -0.08, 0.12), (0.145, 0, 0.115), (0.135, 0.08, 0.12), (0.08, 0.17, 0.09)], [0.03, 0.04, 0.035, 0.04, 0.03], bn, col, n=6, capk=0.4)   # brow
        b.tube([(0.05, 0, -0.02), (0.13, 0, -0.15), (0.17, 0, -0.30)], [(0.135, 0.10), (0.105, 0.085), (0.072, 0.06)], bn, col, n=8, k=5, up=X, e=2.6, capk=0.4)   # snout
        for s in (1, -1):
            b.blob(V((0.07, s * 0.15, -0.07)), V((0.05, 0, -0.03)), 0.045, 0.06, bn, col, up=Z, n=6, k=4)                # cheekbone
            b.blob(V((0.122, s * 0.085, 0.015)), V((0.032, 0, 0)), 0.052, 0.058, bn, dark, up=Z, n=6, k=4)               # eye socket
            b.blob(V((0.205, s * 0.022, -0.20)), V((0.02, 0, -0.008)), 0.016, 0.04, bn, dark, up=Z, n=4, k=3)            # nostril
            spike(b, (0.17, s * 0.058, -0.335), (0.05, 0, -1), 0.018, 0.105, bn, BONE_L)                                 # fang
            b.tube([(-0.02, s * 0.14, 0.15), (0.0, s * 0.33, 0.21), (0.02, s * 0.47, 0.36), (0.01, s * 0.50, 0.56), (-0.03, s * 0.43, 0.72)],
                   [0.072, 0.066, 0.052, 0.034, 0.006], bn, lambda t, th, co: mix(mix(HORN, BONE_D, 0.5 * hsh(round(t * 14))), BONE_L, 0.7 * ss(0.55, 1.0, t)),
                   n=8, k=14, capk=0.5, mod=lambda t, th: 1 + 0.07 * sin(t * 44))                                        # horn
            b.tube([(-0.05, s * 0.10, -0.02), (-0.05, s * 0.30, -0.03), (-0.05, s * 0.48, -0.11), (-0.04, s * 0.63, -0.24)],
                   [(0.10, 0.012), (0.18, 0.012), (0.14, 0.010), (0.010, 0.006)], bn, lambda t, th, co: mix(BANNER, mix(BANNER, IRON, 0.5), 0.5 * abs(sin(t * 9))),
                   n=4, k=8, up=X, capk=0.5)                                                                             # bat wing
            flat(b)
        for y in (-0.03, 0.0, 0.03):
            spike(b, (0.19, y, -0.345), (0.05, 0, -1), 0.013, 0.05, bn, BONE_L)

def build_back(b):
    wall = stone(seed=6.0, z1=2.2)
    gable(b, XB, XBI, 'back', wall)
    def col(y, z):
        return mix(mix(G_DARK, G_RED, 0.25 + 0.75 * ss(1.45, 0.7, z) * ss(0.2, 0.0, abs(y))), G_HOT, 0.4 * ss(0.15, 0.0, abs(y)) * ss(1.0, 0.7, z))
    i = len(WINS)
    o, n = V((XB, 0, 0)), -X
    pane(b, o + n * 0.016, Y, hw_point(0.16, 1.45), 0.70, 1.45, col, 'win%d' % i, n, nu=4, nv=7)
    arch_tube(b, o + n * 0.01, Y, parch(0.19, 1.50, 0.67), (0.036, 0.045), 'back', lambda t, th, co: mix(STONE_D, STONE_L, ss(0.4, 1.0, sin(th))), n)
    bar(b, o + n * 0.024 + Z * 0.70, o + n * 0.024 + Z * 1.43, 0.011, 0.012, 'back', IRON, n)
    bar(b, o + n * 0.024 + Z * 1.10 - Y * 0.16, o + n * 0.024 + Z * 1.10 + Y * 0.16, 0.011, 0.012, 'back', IRON, n)
    bar(b, o + n * 0.02 - Y * 0.24 + Z * 0.66, o + n * 0.02 + Y * 0.24 + Z * 0.66, 0.03, 0.04, 'back', STONE_L, n)

def near_rib(x, d):
    return any(abs(x - r) < d for r in RIBX)

def build_roof(b):
    x0, x1 = XBI - 0.02, XFI + 0.02
    for s in (1, -1):
        grid(b, lambda u, v: V((x0 + (x1 - x0) * u, s * RY * (1 - v), roof_z(x0 + (x1 - x0) * u, RY * (1 - v)))), 12, 6, slate, 'roof')
        poly(b, [(x0, s * RY, ZE0), (x1, s * RY, ZE0), (x1, s * RY, ZE0 - 0.035), (x0, s * RY, ZE0 - 0.035)], IRON, 'roof', face=Y * s)    # the eave's edge
        poly(b, [(x0, s * RY, ZE0 - 0.035), (x1, s * RY, ZE0 - 0.035), (x1, s * (WY - 0.02), ZE0 - 0.035), (x0, s * (WY - 0.02), ZE0 - 0.035)], SLATE_D, 'roof', face=-Z)
        for j in range(11):                                 # spikes along the eave and a few on the slates
            x = -0.86 + 0.17 * j
            if not near_rib(x, 0.13):
                spike(b, (x, s * 0.99, roof_z(x, 0.99)), (0, s * 0.25, 1), 0.022, 0.10, 'roof', IRON_L)
        for j in range(7):
            x, y = -0.78 + 0.26 * j + 0.08 * hsh(j, s), 0.22 + 0.3 * hsh(j, s, 2.0)
            if not near_rib(x, 0.13):
                spike(b, (x, s * y, roof_z(x, y)), (0, s * 0.6, 1), 0.02, 0.09, 'roof', IRON_L)
    xs = [x0 + (x1 - x0) * j / 12 for j in range(13)]
    b.tube([(x, 0, roof_z(x, 0) + 0.005) for x in xs], [(0.045, 0.035)] * 13, 'crest', mix(IRON, SLATE, 0.4), n=4, up=Z, capk=0.1)
    flat(b)
    for j in range(13):
        x = -0.80 + 0.133 * j
        if not near_rib(x, 0.11):
            h = 0.13 + 0.06 * hsh(j, 8.0)
            stack(b, x, 0, [(0.022, 0.022, roof_z(x, 0)), (0.03, 0.03, roof_z(x, 0) + 0.05), (0.002, 0.002, roof_z(x, 0) + 0.05 + h)], 'crest', IRON_L, caps=(False, False))

def build_dormers(b):
    hw, yf = 0.19, 0.86
    for i, (x, s) in enumerate(DORMS):
        bn = 'dorm%d' % i
        zb = roof_z(x, yf) - 0.02
        zw, za = zb + 0.32, zb + 0.56
        yw, yr = roof_y(x, zw), roof_y(x, za)
        wall = stone(seed=7.0, z1=2.4)
        poly(b, [(x - hw, s * yf, zb), (x + hw, s * yf, zb), (x + hw, s * yf, zw), (x, s * yf, za), (x - hw, s * yf, zw)], wall, bn, face=Y * s)
        for e in (1, -1):
            poly(b, [(x + e * hw, s * yf, zb), (x + e * hw, s * yf, zw), (x + e * hw, s * yw, zw)], wall, bn, face=X * e)
            poly(b, [(x + e * (hw + 0.045), s * (yf + 0.05), zw - 0.06), (x, s * (yf + 0.05), za + 0.005), (x, s * (yr - 0.03), za + 0.005),
                     (x + e * (hw + 0.045), s * (yw - 0.04), zw - 0.06)], slate, bn, face=Z)
            poly(b, [(x + e * (hw + 0.045), s * (yf + 0.05), zw - 0.06), (x, s * (yf + 0.05), za + 0.005), (x, s * (yf + 0.05), za - 0.05),
                     (x + e * (hw + 0.045), s * (yf + 0.05), zw - 0.115)], IRON, bn, face=Y * s)                    # the roof's edge
        def col(y, z):
            return mix(mix(G_DARK, G_RED, 0.3 + 0.7 * ss(zw + 0.12, zb, z) * ss(0.11, 0.0, abs(y))), G_HOT, 0.4 * ss(0.08, 0.0, abs(y)) * ss(zb + 0.2, zb, z))
        pane(b, (x, s * (yf + 0.016), 0), X, hw_point(0.09, zw + 0.12), zb + 0.05, zw + 0.12, col, 'dw%d' % i, Y * s, nu=4, nv=5)
        bar(b, (x, s * (yf + 0.024), zb + 0.05), (x, s * (yf + 0.024), zw + 0.10), 0.009, 0.01, bn, IRON, Y * s)
        bar(b, (x - hw, s * (yf + 0.015), zb + 0.02), (x + hw, s * (yf + 0.015), zb + 0.02), 0.022, 0.03, bn, STONE_L, Y * s)
        spike(b, (x, s * (yf + 0.03), za), (0, s * 0.2, 1), 0.028, 0.17, bn, IRON_L)

NR, NH = 31, 11

def rib_points(x, s):
    ys = [1.0 * j / (NR - 1) for j in range(NR)]
    pts = [V((x, s * y, roof_z(x, y) + 0.10 + 0.07 * ss(0.3, 0.0, y) + 0.15 * sin(pi * min(1.0, y / 0.95)) ** 1.3)) for y in ys]
    horn = cr([pts[-2], pts[-1]] + [V((x, s * y, z)) for y, z in ((1.09, ZE0 + 0.10), (1.17, ZE0 + 0.045), (1.24, ZE0 + 0.055), (1.29, ZE0 + 0.13), (1.305, ZE0 + 0.25), (1.28, ZE0 + 0.38))], NH + 2)[2:]
    return pts, horn

def build_rib(b, i, x, s):
    """Half of a giant rib: three long bones with knobbed joints from the ridge down to the eave, then an up-curled horn."""
    bn = 'rib%d' % i
    pts, horn = rib_points(x, s)
    rad = []
    for j in range(NR):
        q = (j / (NR - 1) * 3) % 1.0
        rad.append(0.088 * (0.66 + 0.78 * abs(2 * q - 1) ** 3.0))
    for j in range(NH):
        rad.append(0.097 if j <= 1 else 0.004 + 0.088 * (1 - j / (NH - 1)) ** 0.8)
    m = NR + NH
    def col(t, th, co):
        j = round(t * (m - 1))
        if j in (NR, NR + 1):
            return IRON_L
        if NR - 5 <= j <= NR - 3:
            return mix(WRAP, BANNER, hsh(j, round(th * 2)))
        if j > NR + 1:
            return mix(BONE_D, BONE_L, ss(NR, m - 1, j))
        q = (j / (NR - 1) * 3) % 1.0
        return mix(bonec(t, th, co), BONE_D, 0.5 * ss(0.75, 1.0, abs(2 * q - 1)))
    b.tube(pts + horn, rad, bn, col, n=8, up=X, capk=0.5)
    for j in (11, 21):                                   # thorns at the joints
        tg = (pts[j + 1] - pts[j - 1]).normalized()
        nrm = V((0, -tg.z, tg.y))
        nrm = nrm if nrm.z > 0 else -nrm
        spike(b, pts[j] + nrm * 0.07, nrm + tg * 0.35, 0.026, 0.11, bn, BONE_L)

def lantern(b, x, y, z, bn):
    """A red lantern hanging with its top at (x, y, z)."""
    stack(b, x, y, [(0.012, 0.012, z + 0.01), (0.075, 0.075, z - 0.05), (0.06, 0.06, z - 0.055)], bn, IRON, caps=(False, False))
    def gl(co):
        return mix(mix(G_RED, G_HOT, 0.7 * ss(z - 0.06, z - 0.16, co.z) * ss(z - 0.24, z - 0.16, co.z)), G_DARK, 0.25)
    stack(b, x, y, [(0.048, 0.048, z - 0.055), (0.058, 0.058, z - 0.14), (0.04, 0.04, z - 0.225)], bn, gl, GLOW, caps=(False, False))
    stack(b, x, y, [(0.045, 0.045, z - 0.22), (0.05, 0.05, z - 0.235), (0.002, 0.002, z - 0.33)], bn, IRON, caps=(False, False))
    for sx in (1, -1):
        for sy in (1, -1):
            bar(b, (x + sx * 0.052, y + sy * 0.052, z - 0.05), (x + sx * 0.044, y + sy * 0.044, z - 0.225), 0.009, 0.009, bn, IRON, V((sx, sy, 0)))

def build_chains(b):
    for bn, x, s in (('ch0', RIBX[2], -1), ('ch1', RIBX[2], 1)):
        chain(b, [(x, s * HANG_Y, HANG_Z + 0.02 - 0.38 * j / 9) for j in range(10)], bn)
        lantern(b, x, s * HANG_Y, HANG_Z - 0.37, bn)
    x, y = RIBX[0], -HANG_Y
    chain(b, [(x, y, HANG_Z + 0.02 - 0.50 * j / 12) for j in range(13)], 'ch2')
    z = HANG_Z - 0.48
    b.tube([(x, y, z), (x, y, z - 0.09), (x + 0.045, y, z - 0.155), (x + 0.10, y, z - 0.12), (x + 0.105, y, z - 0.05)], [0.02, 0.02, 0.019, 0.015, 0.004], 'ch2',
           mix(IRON, IRON_L, 0.6), n=5, k=10, up=Y, capk=0.4)
    p0, p1 = V((x + 0.02, -1.13, ZE0)), V((x + 0.50, -WY - 0.03, 1.02))
    chain(b, [p0.lerp(p1, j / 15) - Z * 0.20 * sin(pi * j / 15) for j in range(16)], 'swag')
    stud(b, p1 + Y * 0.02, -Y, 0.035, 'swag', IRON_L)

def build_props(b):
    """What stands on the slab round the forge; world coordinates."""
    P_ = dict(PROPS)
    idx = {n_: 'prop%d' % i for i, (n_, _) in enumerate(PROPS)}
    with moved(b, TMI):
        x, y = P_['anvil']; bn = idx['anvil']
        stack(b, x, y, [(0.10, 0.09, Z_SLAB), (0.10, 0.09, 0.18)], bn, lambda co: mix(WOOD_D, WOOD, hsh(round(co.x * 30), 1.0)))
        stack(b, x, y, [(0.075, 0.05, 0.18), (0.045, 0.03, 0.225), (0.045, 0.03, 0.26), (0.115, 0.052, 0.29), (0.115, 0.052, 0.345)], bn,
              lambda co: mix(IRON, IRON_L, ss(0.18, 0.35, co.z)))
        b.tube([(x + 0.11, y, 0.318), (x + 0.24, y, 0.33)], [(0.045, 0.026), 0.004], bn, IRON_L, n=5, up=Z, capk=0.3)
        flat(b)
        x, y = P_['bones']; bn = idx['bones']
        for j in range(6):
            a = pi * hsh(j, 1.0)
            c = V((x + 0.10 * (hsh(j, 2.0) - 0.5), y + 0.08 * (hsh(j, 3.0) - 0.5), Z_SLAB + 0.04 + 0.028 * j))
            d = V((cos(a), sin(a), 0.25 * (hsh(j, 4.0) - 0.5))) * 0.17
            femur(b, c - d, c + d, 0.027, bn)
        skull(b, (x + 0.02, y - 0.02, 0.31), 0.085, bn, -70 * D)
        x, y = P_['heads']; bn = idx['heads']
        skull(b, (x, y, Z_SLAB + 0.085), 0.08, bn, -50 * D)
        skull(b, (x + 0.03, y + 0.19, Z_SLAB + 0.075), 0.07, bn, 10 * D)
        femur(b, (x - 0.10, y + 0.02, Z_SLAB + 0.03), (x + 0.02, y - 0.23, Z_SLAB + 0.03), 0.024, bn)
        x, y = P_['coal']; bn = idx['coal']
        coalc = lambda co: mix(SOOT, STONE, 0.5 * hsh(round(co.x * 17), round(co.y * 17), round(co.z * 17)))
        stack(b, x, y, [(0.24, 0.17, Z_SLAB), (0.19, 0.13, 0.13), (0.10, 0.07, 0.21), (0.03, 0.02, 0.24)], bn, coalc)
        stack(b, x - 0.20, y + 0.03, [(0.10, 0.10, Z_SLAB), (0.06, 0.06, 0.12)], bn, coalc)
        x, y = P_['trough']; bn = idx['trough']
        stack(b, x, y, [(0.19, 0.10, Z_SLAB), (0.21, 0.115, 0.19)], bn, stone(seed=9.0, z1=0.3))
        poly(b, [(x - 0.17, y - 0.08, 0.193), (x + 0.17, y - 0.08, 0.193), (x + 0.17, y + 0.08, 0.193), (x - 0.17, y + 0.08, 0.193)], L(0.33, 0.04, 0.04), bn, face=Z)
        x, y = P_['barrel']; bn = idx['barrel']
        b.tube([(x, y, Z_SLAB), (x, y, 0.13), (x, y, 0.24), (x, y, 0.33)], [0.085, 0.105, 0.105, 0.085], bn,
               lambda t, th, co: IRON if min(abs(t - 0.2), abs(t - 0.8)) < 0.05 else mix(WOOD_D, WOOD, hsh(round(th * 3), 6.0)), n=8, up=X, capk=0.05)
        flat(b)

def build(b):
    vert = b.vert                                           # nothing overhangs the footprint or goes below the ground
    over = [0.0]
    ext = [9.0, -9.0, 9.0, -9.0, 0.0]
    def clamped(co, color, bone_, t):
        over[0] = max(over[0], abs(co.x) - 1.5, abs(co.y) - 1.5, -co.z)
        ext[:] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y), max(ext[4], co.z)]
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    flag = lambda co: mix(STONE_D, STONE, 0.25 + 0.5 * hsh(round(co.x * 2.3), round(co.y * 2.3), 1.0))
    stack(b, 0, 0, [(1.5, 1.5, 0.0), (1.5, 1.5, Z_SLAB)], 'root', mix(STONE_D, STONE, 0.3), caps=(True, False))
    grid(b, lambda u, v: V((-1.5 + 3 * u, -1.5 + 3 * v, Z_SLAB)), 6, 6, flag, 'root')
    ext[:] = [9.0, -9.0, 9.0, -9.0, 0.0]
    def crooked(co):
        """The forge leans and twists a little more the higher it goes."""
        co = V(co)
        k = max(0.0, co.z - Z_PL)
        return TM @ V((co.x + k * (0.018 + 0.012 * sin(1.3 * co.x)), co.y + 0.030 * k * sin(1.4 * co.x + 0.6), co.z))
    b.vert = lambda co, color, bone_, t: clamped(crooked(co), color, bone_, t)
    build_base(b)
    build_walls(b)
    build_furnace(b)
    build_fire(b)
    build_front(b)
    build_skull(b)
    build_back(b)
    build_roof(b)
    build_dormers(b)
    for i, (x, s) in enumerate(RIBS):
        build_rib(b, i, x, s)
    build_chains(b)
    build_props(b)
    print('UNIT overhang before clamping %.3f, extent x %.3f..%.3f y %.3f..%.3f top %.3f' % (over[0], *ext), flush=True)

# ------------------------------------------------------------------ clips
NRIB, ND, NP, NFL = len(RIBS), len(DORMS), len(PROPS), len(FLAMES)
TURNED = ['ban0', 'ban1', 'ch0', 'ch1', 'ch2']
SCALED = (['walls', 'front', 'back', 'roof', 'crest', 'swag', 'fire', 'coals', 'core', 'grate', 'runes', 'skull'] + TURNED +
          ['dorm%d' % i for i in range(ND)] + ['dw%d' % i for i in range(ND)] + ['rib%d' % i for i in range(NRIB)] +
          ['win%d' % i for i in range(NWIN)] + ['flame%d' % i for i in range(NFL)] + ['prop%d' % i for i in range(NP)])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def flicker(sc, w, amp=1.0):
    for i, fl in enumerate(FLAMES):
        ph = fl[3]
        h = 1 + amp * (0.36 * sin(2 * w + ph) + 0.16 * sin(5 * w + 2 * ph))
        g = 1 + amp * 0.14 * sin(3 * w + ph + 1.0)
        sc['flame%d' % i] = (g, h, g)
    sc['core'] = uni(1 + amp * (0.20 * sin(2 * w + 0.5) + 0.10 * sin(3 * w + 1.0)))
    sc['coals'] = (1.0, 1 + amp * 0.28 * sin(w + 0.3), 1.0)

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    flicker(sc, w)
    for i, n in enumerate(('ch0', 'ch1', 'ch2')):                         # lanterns and hook sway
        fk[n] = (turned(Ry(7 * D * sin(w + 2.0 * i)) @ Rx(3.5 * D * sin(w + 2.0 * i + 1.3))),)
    for i in range(2):                                                    # the banners lift from the wall
        fk['ban%d' % i] = (turned(Ry(-4 * D * (1 + sin(w + 1.9 * i))) @ Rx(2.5 * D * sin(w + 0.7 * i))),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    def late(n, t0, dur, up=False):
        g = grow(f, t0, dur)
        sc[n] = OFF if f < t0 else ((1.0, g, 1.0) if up else uni(g))
    sc['walls'] = (1.0, curve([(0, 0.02, 's'), (13, 1.04, 'o'), (15, 1.0, 's')], f), 1.0)       # the walls rise out of the plinth
    g = curve([(0, 0.5, 's'), (19, 1.0, 'o')], f)                                               # the gables follow them
    sc['front'] = sc['back'] = (1.0, g, 1.0)
    for i in range(NRIB):                                                                       # the ribs arch over from the eaves
        late('rib%d' % i, 15 + 2.5 * (i // 2) + (i % 2), 13)
    late('roof', 26, 13, up=True)
    for i in range(ND):
        late('dorm%d' % i, 38 + 1.5 * i, 7)
        late('dw%d' % i, 57 + 1.5 * i, 6)
    late('crest', 39, 8, up=True)
    late('skull', 42, 9)
    for i in range(2):
        late('ban%d' % i, 46 + 2 * i, 7, up=True)
    for i, n in enumerate(('ch2', 'swag', 'ch0', 'ch1')):
        late(n, 47 + 2 * i, 7)
    for i in range(NP):
        late('prop%d' % i, 40 + 2 * i, 7)
    late('grate', 44, 7, up=True)
    for i in range(NWIN):
        late('win%d' % i, 55 + 1.5 * i, 6)
    late('runes', 60, 6)
    late('fire', 60, 10)                                                                        # the furnace lights last
    if f >= 60:
        k = ss(60, 72, f)
        amp = sin(pi * k)                                                                       # it flares up and settles into the rest pose
        w = 2 * pi * (f - 60) / 12
        flicker(sc, w, amp)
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
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank, which has no furnace')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

NOTE = ('The stone is near-black and must stay dark: near-black blue-grey blocks and black slate, as dark as in the illustration, never pale or light grey. '
        'Only the giant bone ribs, the horned skull, the small diamond studs and the bones are light. The glowing furnace mouth, the red windows, the red '
        'runes and the red lanterns stay exactly as rendered: keep their shapes and paint nothing over them. Keep every wall, pier, rib, horn, dormer, '
        'spike, chain and prop exactly where the render shows it. Add no parts, no chimney, no smoke, no ground. '
        'Paint no red or orange light spilling onto the stone, the plinth or the flagstones: stone beside a light stays dark grey. ')

TOP_NOTE = ('The forge stands slightly turned on a square slab of dark flagstones that fills the whole square of the render: the base must be painted '
            'to its edges, as dark stone flags right up to its four straight edges. ')

UNIT = dict(
    slug='flesh_forge',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/flesh_forge_idle.png',
    describe='a gothic smithy of flesh and bone of a vampire coven: a squat house of near-black stone blocks on a stepped plinth with corner piers set with small bone-coloured diamond studs, a steep sagging roof of black slates with iron spikes along ridge and eaves and small dormers with red glowing pointed windows; three giant segmented bone ribs arch over the roof from eave to eave and end in up-curled ivory horn tips with iron cuffs and dark red leather wraps; one flank has a large round stone arch with an iron grate over a furnace mouth glowing orange-red, glowing red runes round it and pointed red windows; the front gable has an arched double door of dark wood with iron straps in a stone arch, a timber lintel with two tattered dark red banners and a big horned beast skull with dark red bat wings above the door; red lanterns and a hook hang on iron chains from the horn tips; an anvil on a stump, heaps of bones and skulls, a coal heap, a trough and a barrel stand on the dark flagstone base',
    paint_style='hand-painted dark gothic fantasy look: near-black blue-grey stone blocks with thin lighter worn edges and deep black joints, a blind arcade frieze under the eaves, black-blue roof slates of slightly varied tone in overlapping rows, ivory bone with brown shading and cracks, dark brown horn, black wrought iron, dark weathered wood, dark red cloth and leather, red-orange glow. Strong contrast between the dark stone and the pale bone. No moss, no snow, no bright colours besides the red and orange glow.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
