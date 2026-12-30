"""Gargoyle Perch (Nocturne Coven anti-air defence tower, footprint 2 x 2 cells = 2 x 2 m): a tall, narrow, square
gothic tower of near-black stone. A wide base storey with sloped buttresses, red slit windows and a bone-arched door
carries a terrace with a bone balustrade; a stone gargoyle crouches on a pedestal at each of its corners. The
tapering shaft has corner piers with red runes, red pointed windows, a wooden balcony, hanging iron cages and a
bone string course; a bone cornice with skulls and corner pinnacles carries a low slate roof with bone ribs, and on
it four iron claws hold a tall red crystal, the lantern.
Run: ../../kit/unit.sh buildings/gargoyle_perch stills clip=Idle clip=Construct

The artwork draws the tower corner-on with the base door at the lower right. The tower is modelled with that door
toward local +X and turned by YAW, so that the game camera (60 degrees to the right of +X) sees the corner between
the +X and the -Y face, as drawn; a square slab fills the footprint under it. The faces differ, hence the 'left'
paint view. The artwork has no bell and no open belfry; the hanging cages swing instead.
Weapon: the marker bone `fx_muzzle` sits at the mouth of the front gargoyle (the one toward the game camera) and
points up and outward; it follows that gargoyle's head bone.
Idle: the crystal pulses and bobs, the cages swing, the gargoyles breathe, turn their heads and flex their wings.
Construct: the plinth is the bare base; the base storey rises, the shaft rises out of it, cornice and roof grow,
spikes, claws and cages follow, the gargoyles land one by one, the windows and runes light and the crystal last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor

# ------------------------------------------------------------------ colours and materials
STONE = L(0.25, 0.26, 0.30); STONE_D = L(0.14, 0.14, 0.17); STONE_L = L(0.35, 0.36, 0.40)
SLATE = L(0.19, 0.20, 0.25); SLATE_L = L(0.29, 0.31, 0.37); SLATE_D = L(0.11, 0.11, 0.15)
BONE = L(0.80, 0.74, 0.60); BONE_D = L(0.56, 0.50, 0.40); BONE_L = L(0.90, 0.86, 0.74)
IRON = L(0.09, 0.09, 0.11); IRON_L = L(0.22, 0.22, 0.26)
GARG = L(0.47, 0.47, 0.52); GARG_D = L(0.24, 0.24, 0.28)
WOOD = L(0.34, 0.19, 0.11); WOOD_D = L(0.20, 0.11, 0.07)
BANNER = L(0.42, 0.07, 0.06)
G_DARK = L(0.38, 0.03, 0.03); G_RED = L(0.88, 0.10, 0.06); G_HOT = L(1.0, 0.30, 0.12); G_CORE = L(1.0, 0.55, 0.45)
ROCK, GLOW, DARK = range(3)
MATS = [
    dict(name='Stone', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.9, rough=0.5, coat=0.0, paint=False),     # tones from vertex colours
    dict(name='Dark', rough=0.9, coat=0.0, paint=False),               # unlit window openings: the paint must not tint them red
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
OFF = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def stone(lo=STONE_D, hi=STONE, seed=0.0, z0=0.0, z1=4.0):
    """Dark stone, lighter upward, mottled in blocks."""
    return lambda co: mix(mix(lo, hi, ss(z0, z1, co.z)), STONE_L, 0.22 * hsh(round(co.x * 5), round(co.y * 5), round(co.z * 6), seed))

def slate(co):
    k = hsh(round(co.x * 9), round(co.y * 9), round(co.z * 9))
    return mix(mix(SLATE_D, SLATE, 0.3 + 0.7 * k), SLATE_L, 0.5 * ss(0.6, 1.0, k))

def bonec(z0, z1):
    return lambda co: mix(BONE_D, BONE_L, ss(z0, z1, co.z))

# ------------------------------------------------------------------ dimensions (the tower's own metres, before SC)
HB = 0.86                          # half width of the base storey's walls
ZT = 1.10                          # the terrace floor
ZG = 1.38                          # the top of the corner pedestals: the gargoyles' feet
HS = 0.56                          # half width of the shaft at the terrace
ZC = 3.85                          # the top of the shaft, where the cornice sits
TAPER = 0.11                       # the shaft is this much narrower at ZC
HT = HS * (1 - TAPER)              # half width of the shaft's top
ZR0, ZR1 = 3.99, 4.48              # the roof
ZX = 4.70                          # the crystal's foot
GSZ = 1.2                          # size of the gargoyles
CORNERS = [(1, -1), (-1, -1), (1, 1), (-1, 1)]    # toward the game camera, picture left, picture right, behind
CAGES = [((-1, -1), 3.50, 0.20), ((1, 1), 3.50, 0.20), ((1, -1), 2.66, 0.08)]   # corner, bracket height, reach per axis

def warp(p):
    """The shaft's taper: everything built for a straight shaft is drawn in toward the axis with height."""
    p = V(p)
    f = 1 - TAPER * max(0.0, min(1.0, (p.z - ZT) / (ZC - ZT)))
    return V((p.x * f, p.y * f, p.z))

def rad4(a): return V((round(cos(a * pi / 2)), round(sin(a * pi / 2)), 0))

YAW, SC = -15 * D, 0.81            # 1.0 * SC * (cos 15 + sin 15) = 0.99: the plinth's corners touch the footprint
TM = Matrix.Rotation(YAW, 4, 'Z') @ Matrix.Diagonal((SC, SC, SC, 1.0))
_bone = bone
def bone(name, head, tail, parent):
    _bone(name, tuple(TM @ V(head)), tuple(TM @ V(tail)), parent)

def vbone(name, p, parent, dz=0.1):
    """A vertical bone with its head at p."""
    p = V(p)
    bone(name, p, p + Z * dz, parent)

def turned(r, a=0.0):
    """A rotation given in axes turned by a (radians about Z) from the tower's own, as the world-axis rotation the rig wants."""
    return Rz(YAW + a) @ r @ Rz(-YAW - a)

def garg_m(i):
    sx, sy = CORNERS[i]
    return Matrix.Translation((sx * 0.85, sy * 0.85, ZG)) @ Rz(atan2(sy, sx)) @ Matrix.Scale(GSZ, 4)

def cage_top(i):
    (sx, sy), z, r = CAGES[i]
    return warp((sx * (HS + r), sy * (HS + r), z - 0.03))

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
vbone('tier', (0, 0, 0.06), 'root', 0.2)           # its children lie squashed inside the plinth until it rises
vbone('bw', (0, 0, 0.60), 'tier')
vbone('shaft', (0, 0, ZT - 0.06), 'tier', 0.2)
vbone('lw', (0, 0, 1.80), 'shaft')
vbone('uw', (0, 0, 3.10), 'shaft')
vbone('runes', (0, 0, 1.70), 'shaft')
vbone('balcony', (0, -HS + 0.10, 2.66), 'shaft')
for i in range(len(CAGES)):
    vbone('cage%d' % i, cage_top(i), 'shaft')
vbone('top', (0, 0, ZC - 0.10), 'shaft')
vbone('spikes', (0, 0, ZR0 - 0.06), 'top')
vbone('roof', (0, 0, ZR0 - 0.08), 'top')
vbone('holder', (0, 0, ZR1 - 0.06), 'roof')
vbone('crystal', (0, 0, ZX - 0.06), 'holder')
for i in range(4):
    m = garg_m(i)
    vbone('g%d' % i, m @ V((0, 0, -0.04)), 'tier')
    vbone('gh%d' % i, m @ V((0.05, 0, 0.36)), 'g%d' % i)
    for s, n_ in ((1, 'L'), (-1, 'R')):
        vbone('gw%d%s' % (i, n_), m @ V((-0.02, s * 0.07, 0.34)), 'g%d' % i)
MOUTH = TM @ garg_m(0) @ V((0.245, 0, 0.385))
_d = (Rz(YAW) @ V((1, -1, 0)).normalized()) * cos(50 * D) + Z * sin(50 * D)
_bone('fx_muzzle', tuple(MOUTH), tuple(MOUTH + _d * 0.1), 'gh0')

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

class warped:
    """Within the block, every vertex the builder makes goes through fn first."""
    def __init__(self, b, fn):
        self.b, self.fn = b, fn
    def __enter__(self):
        vert, fn = self.b.vert, self.fn
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(fn(V(co)), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

def fp(a, off, out, z):
    """A point on face a (0: +X, 1: +Y, 2: -X, 3: -Y): `out` from the axis, `off` along the face, at height z."""
    return rad4(a) * out + rad4(a + 1) * off + Z * z

def fstack(b, a, off, out, tiers, bone_, color, mat=ROCK, caps=(True, True)):
    """`stack` on face a: tiers are (half depth, half width, z)."""
    c = fp(a, off, out, 0)
    stack(b, c.x, c.y, [(hn, ht, z) if a % 2 == 0 else (ht, hn, z) for hn, ht, z in tiers], bone_, color, mat, caps)

def rod(b, p0, p1, r0, bone_, color, r1=None, n=3):
    """A thin flat-shaded spar from p0 to p1."""
    b.tube([V(p0), V(p1)], [r0, r0 if r1 is None else r1], bone_, color, n=n, capk=0.3)
    flat(b)

def femur(b, p0, p1, r, bone_):
    """A long bone with knobbed ends."""
    p0, p1 = V(p0), V(p1)
    ts = (0.0, 0.07, 0.16, 0.84, 0.93, 1.0)
    rs = (r * 1.25, r * 1.5, r * 0.9, r * 0.9, r * 1.5, r * 1.25)
    b.tube([p0.lerp(p1, t) for t in ts], rs, bone_, lambda t, th, co: mix(BONE_D, BONE_L, 0.5 + 0.5 * cos(th + 2.4)), n=6, capk=0.5)

def window(b, a, off, out, w, z0, zt, bone_, frame=BONE_D, cross=False, k=4):
    """A red glowing pointed window on face a with a frame and a mullion; the glass is on bone_ (it lights late)."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, off, out + 0.004, 0)
    shape = parch(w, zt, z0, k)
    poly(b, [o + t * y + Z * z for y, z in shape], glow_pane(shape, z0, zt, w), bone_, GLOW, face=n)
    core = parch(w * 0.5, z0 + (zt - z0) * 0.72, z0 + (zt - z0) * 0.08, 3)
    poly(b, [o + n * 0.004 + t * y + Z * z for y, z in core], [mix(G_RED, G_HOT, ss(zt, z0, z)) for _, z in core], bone_, GLOW, face=n)
    par = 'tier' if bone_ == 'bw' else 'shaft'
    poly(b, [o - n * 0.002 + t * y + Z * z for y, z in shape], IRON, par, DARK, face=n)      # the dark opening before the glass lights
    arch_tube(b, o + n * 0.008, t, parch(w + 0.025, zt + 0.04, z0 - 0.02, k), (0.03, 0.04), par,
              lambda t_, th, co: mix(mix(frame, STONE_D, 0.4), frame, ss(0.2, 1.0, sin(th))), n, n=4)
    if w > 0.08:
        bar(b, o + n * 0.012 + Z * z0, o + n * 0.012 + Z * (zt - 0.03), 0.011, 0.012, par, IRON, n)
        bar(b, o + n * 0.02 - t * (w + 0.05) + Z * (z0 - 0.03), o + n * 0.02 + t * (w + 0.05) + Z * (z0 - 0.03), 0.028, 0.035, par, frame, n)
    if cross:
        zc = z0 + (zt - z0) * 0.55
        bar(b, o + n * 0.012 - t * w * 0.9 + Z * zc, o + n * 0.012 + t * w * 0.9 + Z * zc, 0.011, 0.012, par, IRON, n)

def door(b, a, out, w, z0, zt, bone_, frame):
    """A wooden door in a pointed frame on face a."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, out + 0.006, 0)
    shape = parch(w, zt, z0, 4)
    poly(b, [o + t * y + Z * z for y, z in shape], [mix(WOOD_D, WOOD, ss(z0, zt, z) * (0.5 + 0.5 * hsh(round(y * 30), 1.0))) for y, z in shape], bone_, face=n)
    arch_tube(b, o + n * 0.01, t, parch(w + 0.03, zt + 0.05, z0, 4), (0.036, 0.05), bone_,
              lambda t_, th, co: mix(mix(frame, STONE_D, 0.45), frame, ss(0.2, 1.0, sin(th))), n, n=4)
    bar(b, o + n * 0.012 + Z * z0, o + n * 0.012 + Z * (zt - 0.02), 0.008, 0.01, bone_, IRON, n)
    for s in (1, -1):                                      # iron hinges
        for k in (0.25, 0.6):
            z = z0 + (zt - z0) * k
            bar(b, o + n * 0.012 + t * s * w * 0.95 + Z * z, o + n * 0.012 + t * s * w * 0.35 + Z * z, 0.012, 0.008, bone_, IRON, n)

def bat_wings(b, o, t, n, sz, bone_, color):
    """Two scalloped bat wings in relief, spread along t from o on a wall facing n."""
    for s in (1, -1):
        pts = [(0.04, 0.02), (0.20, 0.16), (0.42, 0.12), (0.32, 0.02), (0.36, -0.14), (0.24, -0.06), (0.20, -0.20), (0.12, -0.08), (0.04, -0.14)]
        poly(b, [V(o) + n * 0.012 + t * s * y * sz + Z * z * sz for y, z in pts], [mix(color, BONE_D, 0.5 * ss(0.0, 0.4, y)) for y, z in pts], bone_, face=n)

# ------------------------------------------------------------------ the gargoyle
def gargoyle(b, i):
    """A crouching winged gargoyle on its pedestal, facing outward along the diagonal: body, horned head with an open
    jaw and red eyes, clawed feet, a tail and two raised bat wings with scalloped membranes."""
    bn, hn = 'g%d' % i, 'gh%d' % i
    col = lambda t, th, co: mix(GARG_D, GARG, ss(-0.5, 0.9, sin(th)) * (0.6 + 0.4 * t))
    dark = lambda t, th, co: mix(GARG_D, GARG, 0.25 + 0.3 * abs(cos(th)))
    with moved(b, garg_m(i)):
        b.tube([(-0.11, 0, 0.10), (-0.06, 0, 0.21), (0.03, 0, 0.31), (0.07, 0, 0.37)], [(0.115, 0.10), (0.11, 0.095), (0.085, 0.075), (0.05, 0.05)], bn, col, n=8, k=6, up=X, capk=0.4)
        flat(b)
        for k in range(3):                                 # spines down the back
            p = V((-0.10 + 0.045 * k, 0, 0.26 + 0.045 * k))
            rod(b, p, p + V((-0.06, 0, 0.04)), 0.02, bn, GARG, 0.002)
        b.tube([(-0.17, 0, 0.07), (-0.25, 0.05, 0.04), (-0.27, 0.11, 0.09), (-0.22, 0.14, 0.16)], [0.032, 0.024, 0.015, 0.004], bn, dark, n=4, k=6, capk=0.3)
        flat(b)
        # the head: skull, brow, snout with an open lower jaw, horns, ears, glowing eyes
        b.blob(V((0.13, 0, 0.43)), V((0.085, 0, -0.018)), 0.064, 0.06, hn, col, up=Z, n=8, k=5)
        flat(b)
        b.tube([(0.16, 0, 0.425), (0.245, 0, 0.405)], [(0.038, 0.026), (0.022, 0.014)], hn, col, n=4, up=Z, capk=0.4); flat(b)      # upper snout
        b.tube([(0.12, 0, 0.385), (0.235, 0, 0.36)], [(0.04, 0.014), (0.018, 0.008)], hn, dark, n=4, up=Z, capk=0.4); flat(b)      # lower jaw, open
        for s in (1, -1):
            rod(b, (0.225, s * 0.014, 0.40), (0.228, s * 0.014, 0.372), 0.006, hn, BONE_L, 0.001)                               # fang
            b.tube([(0.10, s * 0.04, 0.47), (0.04, s * 0.075, 0.545), (-0.03, s * 0.08, 0.565)], [0.021, 0.014, 0.003], hn, GARG, n=4, capk=0.4); flat(b)
            rod(b, (0.09, s * 0.055, 0.44), (0.03, s * 0.14, 0.49), 0.022, hn, dark, 0.003)                                     # ear
            b.blob(V((0.193, s * 0.036, 0.452)), V((0.012, 0, 0)), 0.013, 0.012, hn, G_HOT, up=Z, n=4, k=3, mat=GLOW)
            # foreleg with a clawed paw on the pedestal's edge
            b.tube([(0.04, s * 0.085, 0.31), (0.11, s * 0.105, 0.18), (0.095, s * 0.09, 0.035)], [0.042, 0.03, 0.03], bn, col, n=5, capk=0.4); flat(b)
            # haunch and hind foot
            b.blob(V((-0.06, s * 0.115, 0.125)), V((0.075, 0, 0.03)), 0.058, 0.085, bn, col, up=Z, n=6, k=4); flat(b)
            b.tube([(-0.03, s * 0.125, 0.03), (0.055, s * 0.13, 0.022)], [0.03, 0.022], bn, dark, n=4, capk=0.4); flat(b)
            for dy in (-0.022, 0.0, 0.022):
                rod(b, (0.10, s * 0.09 + dy, 0.03), (0.145, s * 0.09 + dy * 1.6, 0.0), 0.011, bn, IRON_L, 0.002)
                rod(b, (0.06, s * 0.13 + dy, 0.02), (0.10, s * 0.13 + dy * 1.6, 0.0), 0.010, bn, IRON_L, 0.002)
            # the wing: an arm up to the wrist, three fingers, and a scalloped membrane between them
            wn = 'gw%d%s' % (i, 'L' if s > 0 else 'R')
            o = V((-0.02, s * 0.07, 0.34))
            u = V((-0.75, s * 0.66, 0)).normalized()
            w3 = lambda p: o + u * p[0] + Z * p[1]
            S0, WR, T1, T2, T3, B0 = (0.0, 0.0), (0.10, 0.36), (0.44, 0.31), (0.41, 0.04), (0.23, -0.14), (0.0, -0.15)
            pull = lambda p, q, k: tuple(((p[j] + q[j]) / 2) * (1 - k) + WR[j] * k for j in (0, 1))
            out = [S0, WR, T1, pull(T1, T2, 0.30), T2, pull(T2, T3, 0.30), T3, pull(T3, B0, 0.25), B0]
            cols = [GARG, GARG, GARG_D, mix(GARG_D, IRON, 0.5), GARG_D, mix(GARG_D, IRON, 0.5), GARG_D, mix(GARG_D, IRON, 0.5), GARG]
            nrm = u.cross(Z)
            for e in (1, -1):
                poly(b, [w3(p) + nrm * e * 0.006 for p in out], cols, wn, face=nrm * e)
            b.tube([w3(S0), w3((0.03, 0.20)), w3(WR)], [0.034, 0.026, 0.02], wn, col, n=4, capk=0.4); flat(b)
            for T in (T1, T2, T3):
                rod(b, w3(WR), w3(T), 0.015, wn, GARG, 0.004)
            rod(b, w3(WR), w3((0.07, 0.45)), 0.014, wn, IRON_L, 0.002)                                                          # thumb claw

def cage(b, i):
    """An iron cage hanging on a chain from a bracket at a corner of the shaft."""
    (sx, sy), z, r = CAGES[i]
    bn = 'cage%d' % i
    c0 = V((sx * HS, sy * HS, z))
    p = V((sx * (HS + r), sy * (HS + r), z))
    up = V((sx, sy, 0)).normalized()
    bar(b, c0 - up * 0.05, p + up * 0.05, 0.022, 0.022, 'shaft', IRON_L, Z)
    if r > 0.1:
        bar(b, c0 - Z * 0.22, p - up * 0.04, 0.016, 0.016, 'shaft', IRON, Z)
    hexr = lambda rr, zz: [V((p.x + rr * cos(k * pi / 3), p.y + rr * sin(k * pi / 3), zz)) for k in range(6)]
    R, zt, zb = 0.10, z - 0.20, z - 0.58
    out = lambda c: V((c.x - p.x, c.y - p.y, 0))
    rod(b, p - Z * 0.02, p - Z * 0.12, 0.012, bn, IRON_L, n=4)                                        # chain
    loft(b, [hexr(R, zt), hexr(0.015, zt + 0.09)], IRON_L, bn, face=lambda c: out(c) + Z)             # cap
    loft(b, [hexr(R, zt - 0.025), hexr(R, zt)], IRON, bn, face=out)
    loft(b, [hexr(R, zb), hexr(R, zb + 0.03)], IRON, bn, face=out)
    loft(b, [hexr(R * 0.6, zb - 0.05), hexr(R, zb)], IRON, bn, face=lambda c: out(c) - Z)
    poly(b, hexr(R * 0.6, zb - 0.05), IRON, bn, face=-Z)
    poly(b, hexr(R, zb + 0.03), STONE_D, bn, face=Z)
    loft(b, [hexr(R, (zt + zb) / 2 - 0.012), hexr(R, (zt + zb) / 2 + 0.012)], IRON, bn, face=out)
    for q0, q1 in zip(hexr(R, zb + 0.03), hexr(R, zt - 0.025)):
        rod(b, q0, q1, 0.011, bn, IRON_L)

# ------------------------------------------------------------------ model
def build_base(b):
    """The bare base: the tower's plinth."""
    stack(b, 0, 0, [(1.0, 1.0, 0.0), (1.0, 1.0, 0.11), (0.95, 0.95, 0.20)], 'root', stone(z1=0.6), caps=(False, True))

def build_tier(b):
    """The base storey: battered walls, buttresses, slit windows, the door, and the terrace with its balustrade."""
    wall = stone(seed=1.0, z1=2.0)
    for a in range(4):
        n = rad4(a)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * (HB + 0.04 * (1 - min(1.0, v * 4))), HB + 0.04 * (1 - min(1.0, v * 4)), 0.16 + 0.86 * v), 8, 4, wall, 'tier', face=n)
        for off in (-0.30, 0.30):                           # buttresses with sloped feet and weatherings
            fstack(b, a, off, HB + 0.02, [(0.10, 0.07, 0.16), (0.10, 0.07, 0.30), (0.05, 0.06, 0.62), (0.05, 0.06, 0.86), (0.0, 0.06, 0.98)], 'tier', stone(seed=2.0, z1=1.2), caps=(False, False))
        for off in ((-0.56, 0.56) if a == 0 else (-0.56, 0.0, 0.56)):
            window(b, a, off, HB, 0.05, 0.42, 0.80, 'bw', frame=STONE_L, k=3)
        for off in (-0.45, 0.45):                           # terrace: posts with bone spikes
            fstack(b, a, off, 0.90, [(0.035, 0.035, ZT), (0.035, 0.035, 1.33), (0.045, 0.045, 1.34), (0.001, 0.001, 1.47)], 'tier', bonec(ZT, 1.45), caps=(False, False))
        for k in range(9):
            off = -0.64 + 0.16 * k
            if abs(abs(off) - 0.45) > 0.05:
                fstack(b, a, off, 0.90, [(0.018, 0.018, ZT), (0.026, 0.026, ZT + 0.09), (0.018, 0.018, 1.28)], 'tier', BONE_D, caps=(False, False))
        bar(b, fp(a, -0.74, 0.90, 1.30), fp(a, 0.74, 0.90, 1.30), 0.028, 0.022, 'tier', BONE, Z)
        for off in (-0.18, 0.18) if a else ():              # drip teeth under the terrace cornice
            pass
    for sx, sy in CORNERS:                                  # corner buttresses, pedestals and banners
        stack(b, sx * 0.87, sy * 0.87, [(0.13, 0.13, 0.10), (0.13, 0.13, 0.52), (0.10, 0.10, 0.66), (0.10, 0.10, 1.0)], 'tier', stone(seed=3.0, z1=1.4), caps=(False, False))
        stack(b, sx * 0.85, sy * 0.85, [(0.13, 0.13, ZT), (0.13, 0.13, 1.29), (0.15, 0.15, 1.32), (0.15, 0.15, ZG)], 'tier', bonec(ZT - 0.2, ZG), caps=(False, True))
        for ax, sg in ((X, sx), (Y, sy)):
            p = V((sx * 0.87, sy * 0.87, 0.94)) + ax * sg * 0.105
            b.tube([p, p - Z * 0.26, p - Z * 0.36], [(0.055, 0.007), (0.055, 0.007), (0.004, 0.004)], 'tier', lambda t, th, co: mix(BANNER, G_DARK, 0.5 * t), n=4, up=ax * sg, capk=0.2)
            flat(b)
    # the terrace cornice and floor
    stack(b, 0, 0, [(HB + 0.01, HB + 0.01, 0.96), (0.94, 0.94, 1.02), (0.94, 0.94, ZT)], 'tier', bonec(0.9, ZT + 0.05), caps=(False, False))
    grid(b, lambda u, v: V((-0.94 + 1.88 * u, -0.94 + 1.88 * v, ZT)), 6, 6, stone(STONE_D, STONE_D, seed=4.0), 'tier')
    # the door in a bone arch with a skull and crossed bones over it
    door(b, 0, HB, 0.17, 0.20, 0.80, 'tier', BONE)
    for s in (1, -1):
        femur(b, fp(0, s * 0.235, HB + 0.03, 0.20), fp(0, s * 0.235, HB + 0.03, 0.66), 0.03, 'tier')
        femur(b, fp(0, s * 0.20, HB + 0.035, 0.80), fp(0, -s * 0.20, HB + 0.035, 1.0), 0.022, 'tier')
    skull(b, fp(0, 0, HB + 0.05, 0.93), 0.085, 'tier')

def build_shaft(b):
    """The shaft between the terrace and the cornice (built straight; `warp` tapers it)."""
    wall = stone(seed=5.0, z0=1.0, z1=5.0)
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * HS, HS, ZT - 0.03 + (ZC - ZT + 0.03) * v), 5, 11, wall, 'shaft', face=n)
        if a == 0:                                          # a door onto the terrace, and a winged skeleton over it
            door(b, 0, HS, 0.12, ZT, 1.86, 'shaft', STONE_L)
            o = fp(0, 0, HS, 2.20)
            skull(b, o + n * 0.03 + Z * 0.17, 0.075, 'shaft')
            for k in range(4):
                bar(b, o + n * 0.012 - t * (0.085 - 0.012 * k) + Z * (0.04 - 0.055 * k), o + n * 0.012 + t * (0.085 - 0.012 * k) + Z * (0.04 - 0.055 * k), 0.016, 0.014, 'shaft', BONE, n)
            bar(b, o + n * 0.014 + Z * 0.08, o + n * 0.014 - Z * 0.18, 0.014, 0.012, 'shaft', BONE_L, n)
            bat_wings(b, o + Z * 0.02, t, n, 0.62, 'shaft', BONE)
            window(b, a, 0, HS, 0.11, 2.86, 3.50, 'uw', cross=True)
        elif a == 3:                                        # the balcony face
            window(b, a, 0.06, HS, 0.09, 1.50, 2.12, 'lw')
            door(b, 3, HS, 0.13, 2.72, 3.42, 'shaft', BONE_D)
        else:
            window(b, a, 0, HS, 0.09, 1.50, 2.12, 'lw')
            window(b, a, 0, HS, 0.11, 2.86, 3.50, 'uw', cross=True)
    for sx, sy in CORNERS:
        stack(b, sx * HS, sy * HS, [(0.10, 0.10, ZT), (0.10, 0.10, ZT + 0.12), (0.085, 0.085, ZT + 0.18), (0.085, 0.085, ZC)], 'shaft', stone(seed=6.0, z0=1.0, z1=4.5), caps=(False, False))
        for ax, sg in ((X, sx), (Y, sy)):                   # three red runes on each outer face of a pier
            other = Y if ax is X else X
            for k in range(3):
                c = V((sx * HS, sy * HS, 1.52 + 0.17 * k)) + ax * sg * 0.089
                h = hsh(k, sx, sy, sg)
                pts = [(-0.03, -0.05), (0.03 - 0.03 * h, -0.05), (0.03, -0.01), (0.03, 0.05), (-0.03 + 0.03 * h, 0.05), (-0.01, 0.0)]
                poly(b, [c + other * y + Z * z for y, z in pts], [mix(G_RED, G_HOT, 0.5 * h)] * 6, 'runes', GLOW, face=ax * sg)
    poly(b, [(-HS, -HS, ZC), (HS, -HS, ZC), (HS, HS, ZC), (-HS, HS, ZC)], STONE_D, 'shaft', face=Z)      # seen only while the top is missing
    stack(b, 0, 0, [(HS + 0.02, HS + 0.02, 2.44), (HS + 0.075, HS + 0.075, 2.48), (HS + 0.075, HS + 0.075, 2.56), (HS + 0.02, HS + 0.02, 2.61)], 'shaft', bonec(2.4, 2.65), caps=(False, False))
    # the balcony on the -Y face: wooden floor on brackets, iron railing with spikes
    wood = lambda co: mix(WOOD_D, WOOD, 0.3 + 0.7 * hsh(round(co.x * 14), 2.0))
    y0, y1, hw = -HS, -HS - 0.27, 0.25
    stack(b, 0, (y0 + y1) / 2, [(hw, 0.135, 2.64), (hw, 0.135, 2.71)], 'balcony', wood)
    for s in (1, -1):
        bar(b, (s * 0.17, y0, 2.40), (s * 0.17, y1 + 0.04, 2.64), 0.02, 0.025, 'balcony', WOOD_D, Z)
    rail = [(-hw + 0.02, y0), (-hw + 0.02, y1 + 0.02), (hw - 0.02, y1 + 0.02), (hw - 0.02, y0)]
    for (xa, ya), (xb, yb) in zip(rail, rail[1:]):
        bar(b, (xa, ya, 2.93), (xb, yb, 2.93), 0.012, 0.012, 'balcony', IRON_L, Z)
        k = 5 if ya == yb else 3
        for j in range(k):
            x, y = xa + (xb - xa) * (j + 0.5) / k, ya + (yb - ya) * (j + 0.5) / k
            stack(b, x, y, [(0.009, 0.009, 2.71), (0.009, 0.009, 2.93)], 'balcony', IRON, caps=(False, False))
    for x, y in rail[1:3]:
        stack(b, x, y, [(0.02, 0.02, 2.71), (0.02, 0.02, 2.95), (0.03, 0.03, 2.97), (0.001, 0.001, 3.10)], 'balcony', IRON_L, caps=(False, False))
    for i in range(len(CAGES)):
        cage(b, i)

def build_top(b):
    """The cornice with its skulls, the parapet and the corner pinnacles."""
    stack(b, 0, 0, [(HT + 0.02, HT + 0.02, 3.76), (HT + 0.10, HT + 0.10, 3.86), (HT + 0.10, HT + 0.10, ZR0)], 'top', bonec(3.7, 4.05), caps=(False, False))
    poly(b, [(-HT - 0.1, -HT - 0.1, ZR0), (HT + 0.1, -HT - 0.1, ZR0), (HT + 0.1, HT + 0.1, ZR0), (-HT - 0.1, HT + 0.1, ZR0)], STONE_D, 'top', face=Z)
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        for off in (-0.25, 0.25):
            o = fp(a, off, HT + 0.10, 0)
            # a pointed gablet over a skull with bat wings
            g = [o + n * e + t * y + Z * z for e in (0.012, -0.03) for y, z in ((-0.12, 3.90), (0.12, 3.90), (0.12, 4.08), (0.0, 4.27), (-0.12, 4.08))]
            poly(b, g[:5], bonec(3.9, 4.3), 'top', face=n); poly(b, g[5:], BONE_D, 'top', face=-n)
            loft(b, [g[:5], g[5:]], BONE_D, 'top', face=lambda c: c - (o + Z * 4.05))
            skull(b, o + n * 0.02 + Z * 4.05, 0.07, 'top', a * pi / 2)
            bat_wings(b, fp(a, off, HT + 0.02, 3.66), t, n, 0.46, 'top', BONE)
        for k in range(5):                                  # the parapet's balusters and rail
            off = -0.44 + 0.22 * k
            if abs(abs(off) - 0.25) > 0.1:
                fstack(b, a, off, HT + 0.07, [(0.022, 0.03, ZR0), (0.022, 0.03, 4.10)], 'top', BONE_D, caps=(False, False))
        bar(b, fp(a, -HT, HT + 0.07, 4.115), fp(a, HT, HT + 0.07, 4.115), 0.03, 0.018, 'top', BONE, Z)
    for sx, sy in CORNERS:
        c = HT + 0.05
        stack(b, sx * c, sy * c, [(0.075, 0.075, 3.80), (0.075, 0.075, 4.16), (0.095, 0.095, 4.18), (0.095, 0.095, 4.23)], 'top', bonec(3.8, 4.25), caps=(False, True))
        stack(b, sx * c, sy * c, [(0.05, 0.05, 4.21), (0.065, 0.065, 4.31), (0.001, 0.001, 4.62)], 'spikes', lambda co: mix(IRON, IRON_L, ss(4.2, 4.6, co.z)), caps=(False, False))

def build_roof(b):
    """The low slate roof with bone ribs and iron spikes, and the iron platform on it."""
    for a in range(4):
        n = rad4(a)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * (HT - (HT - 0.2) * v), HT - (HT - 0.2) * v, ZR0 + (ZR1 - ZR0) * v), 4, 3, slate, 'roof', face=n + Z)
        c = fp(a, 0, 0.36, 4.22)
        stack(b, c.x, c.y, [(0.035, 0.035, 4.18), (0.045, 0.045, 4.30), (0.001, 0.001, 4.50)], 'spikes', lambda co: mix(IRON, IRON_L, ss(4.2, 4.5, co.z)), caps=(False, False))
    for sx, sy in CORNERS:
        femur(b, (sx * (HT + 0.0), sy * (HT + 0.0), ZR0 + 0.04), (sx * 0.22, sy * 0.22, ZR1 + 0.03), 0.035, 'roof')
    stack(b, 0, 0, [(0.21, 0.21, ZR1 - 0.04), (0.25, 0.25, ZR1), (0.25, 0.25, ZR1 + 0.08)], 'roof', lambda co: mix(IRON, IRON_L, 0.3 + 0.5 * hsh(co.x, co.y)), caps=(False, True))
    for a in range(4):
        for off in (-0.15, 0.0, 0.15):
            rivet(b, fp(a, off, 0.252, ZR1 + 0.04), rad4(a), 'roof', 0.018, BONE_D)

def build_holder(b):
    """Four horned iron claws round a socket: they hold the crystal."""
    zp = ZR1 + 0.08
    b.tube([(0, 0, zp), (0, 0, zp + 0.08), (0, 0, ZX + 0.02)], [0.13, 0.11, 0.085], 'holder', lambda t, th, co: mix(IRON, IRON_L, 0.5 + 0.5 * cos(th * 4)), n=8, up=X, capk=0.1)
    flat(b)
    for sx, sy in CORNERS:
        d = V((sx, sy, 0)).normalized()
        claw = [d * 0.24 + Z * (zp - 0.02), d * 0.36 + Z * (zp + 0.20), d * 0.37 + Z * (zp + 0.42), d * 0.27 + Z * (zp + 0.62), d * 0.21 + Z * (zp + 0.76)]
        b.tube(claw, [(0.045, 0.06), (0.04, 0.055), (0.035, 0.045), (0.022, 0.03), (0.003, 0.003)], 'holder',
               lambda t, th, co: mix(IRON, IRON_L, ss(-0.2, 1.0, sin(th))), n=4, k=8, up=d, capk=0.3)
        flat(b)
        rod(b, d * 0.37 + Z * (zp + 0.26), d * 0.50 + Z * (zp + 0.40), 0.028, 'holder', IRON_L, 0.002, n=4)     # barbs
        rod(b, d * 0.35 + Z * (zp + 0.46), d * 0.45 + Z * (zp + 0.60), 0.022, 'holder', IRON_L, 0.002, n=4)
    for a in range(4):
        rod(b, fp(a, 0, 0.20, zp - 0.01), fp(a, 0, 0.27, zp + 0.17), 0.03, 'holder', IRON_L, 0.002, n=4)

def build_crystal(b):
    """The lantern: a tall faceted red crystal, brightest at its heart."""
    hexr = lambda r, z, a0=0.0: [V((r * cos(a0 + k * pi / 3), r * sin(a0 + k * pi / 3), z)) for k in range(6)]
    def col(co):
        k = ss(0.75, 0.0, abs(co.z - (ZX + 0.30)) / 0.5)
        f = hsh(round(atan2(co.y, co.x) * 3), 1.0)
        return mix(mix(mix(G_DARK, G_RED, 0.75), G_RED, ss(0.0, 0.5, k)), G_CORE, 0.75 * ss(0.4, 1.0, k) * (0.4 + 0.6 * f))
    rings = [hexr(0.045, ZX - 0.04), hexr(0.11, ZX + 0.08), hexr(0.17, ZX + 0.30), hexr(0.14, ZX + 0.50), hexr(0.004, ZX + 0.80)]
    loft(b, rings, col, 'crystal', GLOW, face=lambda c: V((c.x, c.y, 0)))
    poly(b, rings[0], G_RED, 'crystal', GLOW, face=-Z)
    # the socket's rim glows with it
    loft(b, [hexr(0.088, ZX + 0.021), hexr(0.05, ZX + 0.022)], mix(G_DARK, G_RED, 0.6), 'crystal', GLOW, face=lambda c: Z)

def build(b):
    vert = b.vert                                           # nothing overhangs the footprint or goes below the ground
    over = [0.0]
    ext = [9.0, -9.0, 9.0, -9.0, 0.0]
    def clamped(co, color, bone_, t):
        over[0] = max(over[0], abs(co.x) - 1.0, abs(co.y) - 1.0, -co.z)
        ext[:] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y), max(ext[4], co.z)]
        return vert(V((max(-1.0, min(1.0, co.x)), max(-1.0, min(1.0, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    flag = lambda co: mix(STONE_D, STONE, 0.25 + 0.5 * hsh(round(co.x * 2.6), round(co.y * 2.6), 1.0))
    stack(b, 0, 0, [(1.0, 1.0, 0.0), (1.0, 1.0, 0.04)], 'root', mix(STONE_D, STONE, 0.3), caps=(True, False))
    grid(b, lambda u, v: V((-1.0 + 2 * u, -1.0 + 2 * v, 0.04)), 5, 5, flag, 'root')
    ext[:] = [9.0, -9.0, 9.0, -9.0, 0.0]
    b.vert = lambda co, color, bone_, t: clamped(TM @ V(co), color, bone_, t)
    build_base(b)
    build_tier(b)
    with warped(b, warp):
        build_shaft(b)
    build_top(b)
    build_roof(b)
    build_holder(b)
    build_crystal(b)
    for i in range(4):
        gargoyle(b, i)
    print('UNIT overhang before clamping %.3f, tower x %.3f..%.3f y %.3f..%.3f top %.3f' % (over[0], *ext), flush=True)

# ------------------------------------------------------------------ clips
NC = len(CAGES)
WINGS = ['gw%d%s' % (i, n_) for i in range(4) for n_ in 'LR']
TURNED = ['cage%d' % i for i in range(NC)] + ['g%d' % i for i in range(4)] + ['gh%d' % i for i in range(4)] + WINGS + ['crystal']
SCALED = (['tier', 'bw', 'shaft', 'lw', 'uw', 'runes', 'balcony', 'top', 'spikes', 'roof', 'holder', 'crystal'] +
          ['cage%d' % i for i in range(NC)] + ['g%d' % i for i in range(4)])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def garg_a(i):
    sx, sy = CORNERS[i]
    return atan2(sy, sx)

def wings(fk, i, ang):
    """Both wings of gargoyle i swung outward by ang (radians) about its own forward axis."""
    fk['gw%dL' % i] = (turned(Rx(ang), garg_a(i)),)
    fk['gw%dR' % i] = (turned(Rx(-ang), garg_a(i)),)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    sc['crystal'] = uni(1 + 0.07 * sin(w))                                # the lantern pulses and bobs
    fk['crystal'] = (Rz(0.0), V((0, 0, 0.02 * sin(w))))
    for i, ((sx, sy), _, _) in enumerate(CAGES):                          # the cages swing on their chains
        a = atan2(sy, sx)
        fk['cage%d' % i] = (turned(Rx(6 * D * sin(w + 1.7 * i)) @ Ry(2.5 * D * sin(2 * w + i)), a),)
    for i in range(4):                                                    # the gargoyles breathe, look about and flex their wings
        ph = w + 1.6 * i
        k = 0.025 * sin(ph)
        sc['g%d' % i] = (1 + k, 1 + 0.6 * k, 1 + k)
        fk['gh%d' % i] = (turned(Rz(14 * D * sin(ph + 0.8)) @ Ry(-5 * D * (1 + sin(2 * ph))), garg_a(i)),)
        wings(fk, i, 7 * D * (1 + sin(ph + 2.0)))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['tier'] = (1.0, curve([(0, 0.02, 's'), (10, 1.04, 'o'), (12, 1.0, 's')], f), 1.0)       # the base storey rises out of the plinth
    sc['shaft'] = OFF if f < 10 else (1.0, curve([(10, 0.02, 's'), (26, 1.03, 'o'), (28, 1.0, 's')], f), 1.0)
    sc['balcony'] = OFF if f < 28 else uni(grow(f, 28, 7))
    sc['top'] = OFF if f < 26 else uni(grow(f, 26, 8))
    sc['roof'] = OFF if f < 32 else (1.0, grow(f, 32, 8), 1.0)
    sc['spikes'] = OFF if f < 36 else (1.0, grow(f, 36, 7), 1.0)
    sc['holder'] = OFF if f < 40 else uni(grow(f, 40, 8))
    for i in range(NC):
        sc['cage%d' % i] = OFF if f < 36 + 3 * i else uni(grow(f, 36 + 3 * i, 7))
    for i in range(4):                                                    # the gargoyles land, wings spread, and fold them
        t0 = 42 + 3 * i
        if f < t0:
            sc['g%d' % i] = OFF
            continue
        sc['g%d' % i] = uni(curve([(t0, 0.3, 's'), (t0 + 4, 1.0, 'o')], f))
        fk['g%d' % i] = (Rz(0.0), V((0, 0, curve([(t0, 0.9, 's'), (t0 + 8, 0.0, 'o')], f))))
        wings(fk, i, curve([(t0, 42 * D, 's'), (t0 + 7, 36 * D, 's'), (t0 + 13, 0.0, 's')], f))
    sc['bw'] = OFF if f < 50 else uni(grow(f, 50, 6))                     # the lights last
    sc['lw'] = OFF if f < 54 else uni(grow(f, 54, 6))
    sc['runes'] = OFF if f < 57 else uni(grow(f, 57, 6))
    sc['uw'] = OFF if f < 59 else uni(grow(f, 59, 6))
    sc['crystal'] = OFF if f < 63 else uni(grow(f, 63, 8))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the faces differ, so each flank gets its own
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

NOTE = ('The stone is near-black blue-grey and must stay dark, as dark as in the illustration, never pale or light grey. Only the bone-coloured '
        'trim, skulls and bones are light. The glowing red windows, runes and the red crystal stay exactly as rendered: keep their shapes and paint '
        'nothing over them. The tower is tall and narrow: keep it exactly as narrow as rendered, keep every wall, pier, gargoyle, cage, spike and '
        'claw where the render shows it. Add no parts, no ground. ')

TOP_NOTE = ('Seen from above the tower stands turned on a square slab of dark flagstones that fills the whole square of the render: paint that '
            'slab too, as dark stone flags right up to its four straight edges. ')

UNIT = dict(
    slug='gargoyle_perch',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/gargoyle_perch_idle.png',
    describe='a tall narrow square gothic watch tower of a vampire coven, of near-black blue-grey stone blocks: a wider base storey with sloped buttresses, small red glowing slit windows and a wooden door in an arch of bones under a skull; a terrace with a bone-coloured balustrade and a dark grey stone gargoyle with raised bat wings crouching on a pedestal at each corner; a tapering shaft with corner piers carrying glowing red runes, red glowing pointed windows, a small wooden balcony with an iron railing, black iron cages hanging from brackets and a bone-coloured string course; a bone-coloured cornice with skulls, bat wings and iron corner spikes; a low dark slate roof with bone ribs, and on top four black iron claws holding a tall glowing red crystal',
    paint_style='hand-painted dark gothic fantasy look: near-black blue-grey stone blocks with thin lighter worn edges and deep black joints, dark blue-grey roof slates, ivory bone trim, skulls and long bones with brown shading, dark grey stone gargoyles, black wrought iron, brown wooden doors with iron hinges, small dark red banners, red glowing glass and runes. Strong contrast between the dark stone and the pale bone. No moss, no snow, no bright colours besides the red.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
