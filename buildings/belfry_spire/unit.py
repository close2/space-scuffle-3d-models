"""Belfry Spire (Nocturne Coven, footprint 2 x 2 cells = 2 x 2 m): a needle-thin gothic bell tower of near-black
stone. A wider base storey with corner piers, spike pinnacles, red lanterns on iron brackets, a slate lean-to roof and
a bone-trimmed gabled porch with a plank double door carries a tall square shaft with red lancet windows in two
tiers, red runes, a rib-cage relief, two iron balconies and four spiny bone buttresses leaning from the base piers.
A corbelled platform with bone teeth, horn tips, hanging cages and an iron railing carries the open belfry: four
piers bound with red cloth under pale pointed arches, a bronze bell with red runes inside, a gargoyle on every
corner. Above it four black pinnacles, small gables with red slits and a steep slate spire with a bat weathervane.
Run: ../../kit/unit.sh buildings/belfry_spire stills clip=Idle clip=Construct

The artwork draws the tower corner-on with the door at the lower right. The tower is modelled with the door toward
local +X and turned by YAW, so that the game camera sees the corner between the +X and the -Y face; a square slab
fills the footprint under it. One function per part (base, shaft, buttresses, platform, belfry, bell, spire); the
dimensions are the named constants below (the upgrade `blood_belfry` is to be made from this file).
Idle: the bell swings slowly with a lagging clapper, cages and lanterns sway, the window glow flickers (a hot core
sinks into the pane), the gargoyles breathe, the weathervane wavers.
Construct: slab and plinth are the bare base; base storey, shaft, bone buttresses, platform, belfry, bell and spire
follow, then pinnacles, vane, cages, lanterns and gargoyles; windows and runes light last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, asin

# ------------------------------------------------------------------ colours and materials
STONE = L(0.25, 0.26, 0.30); STONE_D = L(0.14, 0.14, 0.17); STONE_L = L(0.35, 0.36, 0.40)
SLATE = L(0.19, 0.20, 0.25); SLATE_L = L(0.29, 0.31, 0.37); SLATE_D = L(0.11, 0.11, 0.15)
BONE = L(0.80, 0.74, 0.60); BONE_D = L(0.56, 0.50, 0.40); BONE_L = L(0.90, 0.86, 0.74)
IRON = L(0.09, 0.09, 0.11); IRON_L = L(0.22, 0.22, 0.26)
GARG = L(0.56, 0.56, 0.61); GARG_D = L(0.30, 0.30, 0.34)
WOOD = L(0.34, 0.19, 0.11); WOOD_D = L(0.20, 0.11, 0.07)
BRONZE = L(0.36, 0.28, 0.19); BRONZE_D = L(0.17, 0.13, 0.10)
BANNER = L(0.50, 0.08, 0.07); BANNER_D = L(0.28, 0.04, 0.04)
G_DARK = L(0.38, 0.03, 0.03); G_RED = L(0.88, 0.10, 0.06); G_HOT = L(1.0, 0.30, 0.12); G_CORE = L(1.0, 0.55, 0.45)
ROCK, GLOW, DARK, SLAB = range(4)
MATS = [
    dict(name='Stone', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.9, rough=0.5, coat=0.0, paint=False),     # tones from vertex colours
    dict(name='Dark', rough=0.9, coat=0.0, paint=False),               # backing of the glowing panes: the paint must not tint it red
    dict(name='Slab', rough=0.9, coat=0.0, paint=False),               # the foundation slab, seen from the first frame of Construct
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
OFF = (0.02, 0.02, 0.02)

# ------------------------------------------------------------------ dimensions (the tower's own metres, before SC)
YAW, SC = -15 * D, 0.81            # 1.0 * SC * (cos 15 + sin 15) = 0.99: the plinth's corners touch the footprint
Z_PL = 0.22                        # top of the plinth
HB = 0.88                          # half width of the base storey's walls
PIER, PIER_H = 0.86, 0.13          # base corner piers: centre and half size
Z_STR = 1.42                       # the pale string course
Z_EV = 1.72                        # eaves of the lean-to roof
Z_PIER = 2.02                      # top of the base piers, foot of their spikes
PORCH = 1.06                       # how far the porch front stands from the axis
HS = 0.62                          # half width of the shaft
Z_S0 = 2.14                        # where the lean-to roof meets the shaft
Z_LW = (2.45, 3.05)                # lower tier of lancets
Z_RIB = 3.36                       # centre of the rib-cage relief and the big runes
Z_BAL = 3.72                       # balcony floors
Z_UW = (3.95, 4.66)                # upper tier of lancets
Z_P0 = 4.95                        # top of the shaft, where the platform corbels out
Z_PF = 5.28                        # platform floor
HP = 0.80                          # half width of the platform
BP, BP_H = 0.62, 0.14              # belfry piers: centre and half size
Z_SPR = 6.60                       # springing of the belfry arches
Z_APX = 7.30                       # their apex; the bell's pivot
BELL_H, BELL_R = 1.18, 0.44        # the bell: height below its crown, radius of its mouth
Z_EAV = 7.58                       # top of the belfry, eaves of the spire
Z_TIP = 9.75                       # tip of the slate spire
VANE_H = 1.20                      # the weathervane above the tip
GSZ, GP, ZG = 1.15, 0.80, 6.86     # gargoyles: size, distance of their feet from the axis per axis, height
CORNERS = [(1, -1), (-1, -1), (1, 1), (-1, 1)]    # toward the game camera, picture left, picture right, behind
CAGES = [((-1, -1), Z_P0 - 0.02, 0.26), ((1, 1), Z_P0 - 0.02, 0.26), ((1, -1), 4.52, 0.16)]   # corner, bracket height, reach per axis
LANTERNS = [(3, -0.60), (3, 0.60), (0, 0.60), (1, 0.60), (2, 0.60)]                         # face, offset along it
BALCONIES = (0, 3)                 # faces with a balcony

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

def rad4(a): return V((round(cos(a * pi / 2)), round(sin(a * pi / 2)), 0))

def garg_m(i):
    sx, sy = CORNERS[i]
    return Matrix.Translation((sx * GP, sy * GP, ZG)) @ Rz(atan2(sy, sx)) @ Matrix.Scale(GSZ, 4)

def cage_top(i):
    (sx, sy), z, r = CAGES[i]
    return V((sx * (HS + r), sy * (HS + r), z - 0.03))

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


# ------------------------------------------------------------------ bones
def lantern_top(i):
    a, off = LANTERNS[i]
    return fp(a, off, 1.0, 1.30)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
vbone('base', (0, 0, 0.10), 'root', 0.2)           # its children lie squashed inside the plinth until it rises
vbone('bw', (0, 0, 0.85), 'base')
for i in range(len(LANTERNS)):
    vbone('lant%d' % i, lantern_top(i), 'base')
for i, (sx, sy) in enumerate(CORNERS):
    vbone('butt%d' % i, (sx * 0.84, sy * 0.84, Z_PIER - 0.15), 'base')
vbone('shaft', (0, 0, Z_EV - 0.2), 'base', 0.2)
vbone('lw', (0, 0, 2.75), 'shaft')
vbone('uw', (0, 0, 4.30), 'shaft')
vbone('runes', (0, 0, Z_RIB), 'shaft')
vbone('balc', (0, 0, Z_BAL), 'shaft')
vbone('plat', (0, 0, Z_P0 - 0.15), 'shaft')
for i in range(len(CAGES)):
    vbone('cage%d' % i, cage_top(i), 'plat')
vbone('belfry', (0, 0, Z_PF - 0.06), 'plat', 0.2)
vbone('bell', (0, 0, Z_APX), 'belfry')
vbone('clapper', (0, 0, Z_APX - 0.22), 'bell')
vbone('bellr', (0, 0, Z_APX), 'bell')
vbone('spire', (0, 0, Z_EAV - 0.06), 'belfry', 0.2)
vbone('sw', (0, 0, Z_EAV + 0.30), 'spire')
vbone('pinn', (0, 0, Z_EAV + 0.02), 'spire')
vbone('vane', (0, 0, Z_TIP - 0.05), 'spire')
for i in range(4):
    m = garg_m(i)
    vbone('g%d' % i, m @ V((0, 0, -0.04)), 'belfry')
    vbone('gh%d' % i, m @ V((0.05, 0, 0.36)), 'g%d' % i)
    for s, n_ in ((1, 'L'), (-1, 'R')):
        vbone('gw%d%s' % (i, n_), m @ V((-0.02, s * 0.07, 0.34)), 'g%d' % i)
vbone('flick', (0, 0, 3.0), 'root')                # the hot cores of all windows: Idle sinks them into the panes

# ------------------------------------------------------------------ parts shared by the storeys
def archw(z, w, zt):
    """Half width at height z of the pointed arch `parch(w, zt, ...)`."""
    zs = zt - 1.45 * w
    if z <= zs:
        return w
    return max(0.0, 2 * w * cos(asin(min(1.0, (z - zs) * sin(60 * D) / (zt - zs)))) - w)

def lancet(b, a, off, out, w, z0, zt, gbone, wbone, frame=STONE_L):
    """A red glowing lancet on face a. A dark unpainted backing and a stone frame on wbone; the pane (quads, dark at
    the frame, hot in the middle, 15 mm proud of the wall) on gbone, so it lights late; a hot core on 'flick'."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, off, out, 0)
    h = zt - z0
    poly(b, [o + n * 0.008 + t * y + Z * z for y, z in parch(w + 0.012, zt + 0.02, z0 - 0.012, 3)], IRON, wbone, DARK, face=n)
    def col(co):
        y, v = abs((co - o).dot(t)) / w, (co.z - z0) / h
        k = ss(1.0, 0.2, y) * ss(1.0, 0.45, v) * ss(-0.15, 0.2, v)
        return mix(mix(G_DARK, G_RED, ss(0.0, 0.6, k)), G_HOT, 0.8 * ss(0.55, 1.0, k))
    rings = []
    for i in range(7):
        z = z0 + h * i / 6
        hw = max(archw(z, w, zt), 0.004)
        rings.append([o + n * 0.015 + t * (hw * (u / 2 - 1)) + Z * z for u in range(5)])
    loft(b, rings, col, gbone, GLOW, closed=False, face=lambda c: n)
    zc, hc, wc = z0 + h * 0.36, h * 0.24, w * 0.5
    core = [[o + n * (0.026 if i == 1 and j == 1 else 0.017) + t * (wc * (j - 1)) + Z * (zc + hc * (i - 1)) for j in range(3)] for i in range(3)]
    loft(b, core, lambda co: mix(G_CORE, G_HOT, ss(0.0, 1.0, max(abs((co - o).dot(t)) / wc, abs(co.z - zc) / hc))), 'flick', GLOW, closed=False, face=lambda c: n)
    arch_tube(b, o + n * 0.012, t, parch(w + 0.03, zt + 0.045, z0 - 0.02, 3), (0.03, 0.045), wbone,
              lambda t_, th, co: mix(mix(frame, STONE_D, 0.4), frame, ss(0.2, 1.0, sin(th))), n, n=4)
    if w > 0.09:
        bar(b, o + n * 0.03 - t * (w + 0.06) + Z * (z0 - 0.045), o + n * 0.03 + t * (w + 0.06) + Z * (z0 - 0.045), 0.03, 0.04, wbone, frame, n)

GLYPHS = [
    [(-.4, -.9, -.4, .9), (-.4, .9, .4, .3), (.4, .3, -.4, -.1)],
    [(0, -.9, 0, .9), (-.45, .3, 0, .9), (.45, .3, 0, .9)],
    [(-.4, .9, .4, .1), (.4, .1, -.4, -.9), (-.4, -.1, .15, -.1)],
    [(-.4, -.9, -.4, .9), (.4, -.9, .4, .9), (-.4, .5, .4, -.5)],
    [(0, .9, .5, 0), (.5, 0, 0, -.9), (0, -.9, -.5, 0), (-.5, 0, 0, .9)],
]

def rune(b, c, t, n, sz, g, bone_='runes', back='shaft', up=Z):
    """A red glowing rune of strokes (glyph g, half height 0.9 sz) at c on a surface with normal n, on a dark backing."""
    c, t, n, up = V(c), V(t), V(n), V(up)
    at = lambda y, z, d: c + n * d + t * (y * sz) + up * (z * sz)
    poly(b, [at(-0.75, -1.1, 0.006), at(0.75, -1.1, 0.006), at(0.75, 1.1, 0.006), at(-0.75, 1.1, 0.006)], IRON, back, DARK, face=n)
    for y0, z0, y1, z1 in GLYPHS[g % len(GLYPHS)]:
        k = 0.13 / hypot(y1 - y0, z1 - z0)
        py, pz = -(z1 - z0) * k, (y1 - y0) * k
        ey, ez = (y1 - y0) * k * 0.6, (z1 - z0) * k * 0.6
        poly(b, [at(y0 - ey + py, z0 - ez + pz, 0.015), at(y0 - ey - py, z0 - ez - pz, 0.015), at(y1 + ey - py, z1 + ez - pz, 0.015), at(y1 + ey + py, z1 + ez + pz, 0.015)],
             [G_RED, G_RED, G_HOT, G_HOT], bone_, GLOW, face=n)

def spandrel(b, o, t, n, shape, top, color, bone_, mat=ROCK):
    """The wall between an arch (its (y, z) points) and the line top(y) above it, on the plane through o."""
    for (y0, z0), (y1, z1) in zip(shape, shape[1:]):
        if abs(y0 - y1) > 1e-5:
            poly(b, [o + t * y0 + Z * z0, o + t * y1 + Z * z1, o + t * y1 + Z * top(y1), o + t * y0 + Z * top(y0)], color, bone_, mat, face=n)

def spike(b, cx, cy, z, r, h, bone_, color=None, collar=True):
    """A square spike on (cx, cy, z): a short collar and a point h high."""
    col = color or (lambda co: mix(IRON, IRON_L, ss(z, z + h, co.z)))
    tiers = [(r * 0.85, r * 0.85, z), (r, r, z + h * 0.14), (0.001, 0.001, z + h)] if collar else [(r, r, z), (0.001, 0.001, z + h)]
    stack(b, cx, cy, tiers, bone_, col, caps=(False, False))

def hexr(p, rr, zz):
    return [V((p.x + rr * cos(k * pi / 3), p.y + rr * sin(k * pi / 3), zz)) for k in range(6)]

def lantern(b, i):
    """A red lantern hanging from an iron bracket on the base storey."""
    a, off = LANTERNS[i]
    n, bn = rad4(a), 'lant%d' % i
    p = lantern_top(i)
    bar(b, fp(a, off, HB - 0.02, p.z), p + n * 0.04, 0.018, 0.018, 'base', IRON_L, Z)
    bar(b, fp(a, off, HB, p.z - 0.16), p - n * 0.03, 0.013, 0.013, 'base', IRON, Z)
    out = lambda c: V((c.x - p.x, c.y - p.y, 0))
    zt, zb, R = p.z - 0.10, p.z - 0.34, 0.07
    rod(b, p, p - Z * 0.10, 0.011, bn, IRON_L, n=4)
    loft(b, [hexr(p, R + 0.012, zt), hexr(p, 0.012, zt + 0.08)], IRON_L, bn, face=lambda c: out(c) + Z)
    poly(b, hexr(p, R + 0.012, zt), IRON, bn, face=-Z)
    loft(b, [hexr(p, R * 0.72, zb), hexr(p, R * 0.95, (zt + zb) / 2), hexr(p, R * 0.9, zt)],
         lambda co: mix(G_RED, G_HOT, ss(zt, zb, co.z) * 0.9), bn, GLOW, face=out)
    loft(b, [hexr(p, 0.01, zb - 0.06), hexr(p, R * 0.8, zb)], IRON, bn, face=lambda c: out(c) - Z)
    for q0, q1 in zip(hexr(p, R * 0.80, zb), hexr(p, R, zt)):
        rod(b, q0, q1, 0.010, bn, IRON_L)

def railing(b, p0, p1, z, h, k, bone_, n):
    """An iron railing from p0 to p1 standing on z: a top bar and k spiked pickets."""
    p0, p1 = V(p0), V(p1)
    bar(b, p0 + Z * (z + h), p1 + Z * (z + h), 0.013, 0.013, bone_, IRON_L, Z)
    for j in range(k):
        q = p0.lerp(p1, (j + 0.5) / k)
        stack(b, q.x, q.y, [(0.009, 0.009, z), (0.011, 0.011, z + h + 0.01), (0.001, 0.001, z + h + 0.10)], bone_, IRON, caps=(False, False))

# ------------------------------------------------------------------ model, one function per part
def build_slab(b):
    """The foundation slab over the whole footprint (unpainted; in world axes)."""
    flag = lambda co: mix(STONE_D, STONE, 0.25 + 0.5 * hsh(round(co.x * 2.6), round(co.y * 2.6), 1.0))
    stack(b, 0, 0, [(1.0, 1.0, 0.0), (1.0, 1.0, 0.04)], 'root', mix(STONE_D, STONE, 0.3), SLAB, caps=(True, False))
    grid(b, lambda u, v: V((-1.0 + 2 * u, -1.0 + 2 * v, 0.04)), 5, 5, flag, 'root', SLAB)

def build_plinth(b):
    """The bare base: the stepped plinth."""
    stack(b, 0, 0, [(0.99, 0.99, 0.03), (0.99, 0.99, 0.14), (0.93, 0.93, Z_PL)], 'root', stone(z1=0.6), caps=(False, True))

def build_porch(b):
    """The gabled porch on the +X face: plank double door, bone arch and columns, bone coping, flanking pinnacles."""
    n, t = rad4(0), rad4(1)
    zg0, zg1, hw, aw, at_ = 1.12, 1.80, 0.38, 0.24, 1.06
    door(b, 0, HB, 0.20, 0.14, 0.98, 'base', BONE_D)
    for s in (1, -1):                                       # ring handles
        rivet(b, fp(0, s * 0.05, HB + 0.02, 0.52), n, 'base', 0.022, IRON_L)
    o = fp(0, 0, PORCH, 0)
    shape = parch(aw, at_, 0.14, 4)
    top = lambda y: zg1 - (zg1 - zg0) * abs(y) / hw
    wall = stone(seed=7.0, z1=3.0)
    spandrel(b, o, t, n, shape, top, wall, 'base')
    for s in (1, -1):
        poly(b, [o + t * s * aw + Z * 0.14, o + t * s * hw + Z * 0.14, o + t * s * hw + Z * zg0, o + t * s * aw + Z * top(aw)], wall, 'base', face=n)
        poly(b, [o + t * s * hw + Z * 0.14, o + t * s * hw + Z * zg0, fp(0, s * hw, HB, zg0), fp(0, s * hw, HB, 0.14)], wall, 'base', face=t * s)
        A, C = o + t * s * (hw + 0.03) + Z * (zg0 - 0.05), o + Z * zg1
        back = n * (HB - PORCH)
        poly(b, [A, C, C + back, A + back], slate, 'base', face=t * s * 0.6 + Z)
        bar(b, A + n * 0.012, C + n * 0.012, 0.04, 0.035, 'base', bonec(zg0 - 0.1, zg1), n)
        femur(b, fp(0, s * 0.31, PORCH + 0.035, 0.14), fp(0, s * 0.31, PORCH + 0.035, 0.98), 0.036, 'base')
        fstack(b, 0, s * 0.50, 0.98, [(0.055, 0.055, 0.12), (0.055, 0.055, 0.92), (0.07, 0.07, 0.95), (0.07, 0.07, 1.0)], 'base', stone(seed=8.0, z1=2.0), caps=(False, True))
        c = fp(0, s * 0.50, 0.98, 0)
        spike(b, c.x, c.y, 1.0, 0.055, 0.42, 'base')
    loft(b, [[o + t * y + Z * z for y, z in shape], [fp(0, y, HB, z) for y, z in shape]], STONE_D, 'base', closed=False,
         face=lambda c: o + Z * 0.14 - c)
    arch_tube(b, o + n * 0.012, t, parch(aw + 0.03, at_ + 0.05, 0.14, 4), (0.04, 0.05), 'base',
              lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.2, 1.0, sin(th))), n, n=4)
    rivet(b, o + n * 0.01 + Z * 1.40, n, 'base', 0.07, BONE)       # the tracery rose
    rivet(b, o + n * 0.03 + Z * 1.40, n, 'base', 0.03, IRON)
    spike(b, o.x - 0.02, o.y, zg1 - 0.04, 0.045, 0.34, 'base', bonec(zg1, zg1 + 0.3))

def build_base(b):
    """The base storey: walls, corner piers with spike pinnacles, string course, red windows, the slate lean-to roof,
    the porch and the lanterns."""
    wall = stone(seed=1.0, z1=3.0)
    for a in range(4):
        n = rad4(a)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * HB, HB, 0.10 + (Z_EV - 0.10) * v), 6, 4, wall, 'base', face=n)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * (HB + 0.04 - (HB + 0.04 - HS) * v), HB + 0.04 - (HB + 0.04 - HS) * v, Z_EV + (Z_S0 - Z_EV) * v),
             4, 2, slate, 'base', face=n * 0.5 + Z)
        for off in ((-0.66, 0.66) if a == 0 else (-0.30, 0.30)):
            lancet(b, a, off, HB, 0.05 if a == 0 else 0.07, 0.58, 1.14, 'bw', 'base')
    for sx, sy in CORNERS:
        c = (sx * PIER, sy * PIER)
        stack(b, *c, [(PIER_H, PIER_H, 0.04), (PIER_H, PIER_H, Z_STR + 0.06)], 'base', stone(seed=3.0, z1=2.4), caps=(False, False))
        stack(b, *c, [(PIER_H + 0.015, PIER_H + 0.015, Z_STR + 0.06), (PIER_H + 0.015, PIER_H + 0.015, Z_STR + 0.14), (PIER_H - 0.02, PIER_H - 0.02, Z_STR + 0.20),
                      (PIER_H - 0.02, PIER_H - 0.02, Z_PIER)], 'base', bonec(Z_STR, Z_PIER), caps=(False, True))
        spike(b, *c, Z_PIER, 0.10, 0.78, 'base')
    stack(b, 0, 0, [(HB + 0.015, HB + 0.015, Z_STR - 0.04), (HB + 0.05, HB + 0.05, Z_STR), (HB + 0.05, HB + 0.05, Z_STR + 0.06), (HB + 0.015, HB + 0.015, Z_STR + 0.09)],
          'base', bonec(Z_STR - 0.1, Z_STR + 0.15), caps=(False, False))
    stack(b, 0, 0, [(HB + 0.01, HB + 0.01, Z_EV - 0.09), (HB + 0.05, HB + 0.05, Z_EV - 0.05), (HB + 0.05, HB + 0.05, Z_EV + 0.01)], 'base',
          lambda co: mix(BONE_D, STONE_L, 0.4), caps=(False, False))
    build_porch(b)
    for i in range(len(LANTERNS)):
        lantern(b, i)

def balcony(b, a):
    """A small iron balcony on face a: floor on brackets, railing with spikes."""
    n, t = rad4(a), rad4(a + 1)
    hw, dp = 0.25, 0.22
    fstack(b, a, 0, HS + dp / 2, [(dp / 2, hw, Z_BAL - 0.06), (dp / 2, hw, Z_BAL)], 'balc', lambda co: mix(IRON, IRON_L, 0.6))
    for s in (1, -1):
        bar(b, fp(a, s * 0.17, HS, Z_BAL - 0.30), fp(a, s * 0.17, HS + dp - 0.04, Z_BAL - 0.05), 0.02, 0.025, 'balc', IRON_L, Z)
        railing(b, fp(a, s * (hw - 0.02), HS, 0), fp(a, s * (hw - 0.02), HS + dp - 0.02, 0), Z_BAL, 0.22, 2, 'balc', n)
    railing(b, fp(a, -hw + 0.02, HS + dp - 0.02, 0), fp(a, hw - 0.02, HS + dp - 0.02, 0), Z_BAL, 0.22, 5, 'balc', n)

def ribcage(b, a):
    """A rib cage in relief on face a: spine, collar bones and five pairs of ribs."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, HS + 0.02, Z_RIB)
    bar(b, o - Z * 0.34, o + Z * 0.30, 0.03, 0.02, 'shaft', bonec(Z_RIB - 0.3, Z_RIB + 0.3), n)
    for s in (1, -1):
        bar(b, o + Z * 0.20, o + t * s * 0.30 + Z * 0.31, 0.026, 0.022, 'shaft', BONE_L, n)
        for k in range(5):
            z, ln = 0.11 - 0.095 * k, 0.24 - 0.028 * k
            bar(b, o + Z * z, o + t * s * ln * 0.6 + Z * (z + 0.02) + n * 0.02, 0.021, 0.02, 'shaft', BONE, n)
            bar(b, o + t * s * ln * 0.6 + Z * (z + 0.02) + n * 0.02, o + t * s * ln + Z * (z - 0.07), 0.019, 0.02, 'shaft', BONE_D, n)

def build_shaft(b):
    """The square shaft: quoins, two tiers of lancets, runes, the rib-cage relief, the balconies."""
    wall = stone(seed=5.0, z0=1.0, z1=7.0)
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * HS, HS, Z_EV + (Z_P0 - Z_EV) * v), 4, 8, wall, 'shaft', face=n)
        for off in (-0.24, 0.24):
            lancet(b, a, off, HS, 0.075, Z_LW[0], Z_LW[1], 'lw', 'shaft')
        lancet(b, a, 0, HS, 0.10, Z_UW[0], Z_UW[1], 'uw', 'shaft')
        for s in (1, -1):
            for k in range(2):
                rune(b, fp(a, s * 0.36, HS, Z_UW[0] + 0.16 + 0.30 * k), t, n, 0.075, a * 3 + k + (s > 0) * 2)
        if a == 0:
            ribcage(b, a)
        else:
            rune(b, fp(a, 0, HS, Z_RIB), t, n, 0.15, a + 1)
        if a in BALCONIES:
            balcony(b, a)
    for sx, sy in CORNERS:
        stack(b, sx * HS, sy * HS, [(0.075, 0.075, Z_EV), (0.075, 0.075, Z_P0)], 'shaft', stone(seed=6.0, z0=1.0, z1=6.0), caps=(False, False))
    poly(b, [(-HS, -HS, Z_P0), (HS, -HS, Z_P0), (HS, HS, Z_P0), (-HS, HS, Z_P0)], STONE_D, 'shaft', face=Z)      # seen only while the platform is missing

def build_buttress(b, i):
    """A spiny bone buttress leaning from a base pier to the shaft's corner: a column of vertebrae with spikes."""
    sx, sy = CORNERS[i]
    d = V((sx, sy, 0)).normalized()
    bn = 'butt%d' % i
    path = cr([d * r + Z * z for r, z in ((1.17, Z_PIER - 0.12), (1.20, 2.50), (1.12, 3.00), (0.97, 3.36), (0.93, 3.52))], 18)
    b.tube(path, [(0.062, 0.075)] * len(path), bn, lambda t_, th, co: mix(BONE_D, BONE_L, 0.5 + 0.5 * cos(th + 2.4)), n=6, up=d, capk=0.4,
           mod=lambda t_, th: 0.78 + 0.34 * sin(t_ * pi * 8) ** 2)
    for j in (3, 7, 11, 15):
        tg = (path[j + 1] - path[j - 1]).normalized()
        o = (d - tg * d.dot(tg)).normalized()
        rod(b, path[j] + o * 0.04, path[j] + o * 0.19 + Z * 0.10, 0.034, bn, BONE, 0.003, n=4)
    rod(b, path[-1] - Z * 0.03, path[-1] + d * 0.03 + Z * 0.32, 0.05, bn, BONE_L, 0.003, n=4)

def build_platform(b):
    """The corbelled platform: bone teeth beneath, horn tips at the corners, the iron railing and the hanging cages."""
    stack(b, 0, 0, [(HS + 0.01, HS + 0.01, Z_P0 - 0.14), (HP - 0.05, HP - 0.05, Z_P0 + 0.12), (HP, HP, Z_P0 + 0.16), (HP, HP, Z_PF)], 'plat',
          stone(seed=9.0, z0=3.0, z1=7.0), caps=(False, False))
    grid(b, lambda u, v: V((-HP + 2 * HP * u, -HP + 2 * HP * v, Z_PF)), 4, 4, stone(STONE_D, STONE, seed=4.0, z0=0, z1=12), 'plat')
    for a in range(4):
        n = rad4(a)
        for k in range(6):
            fstack(b, a, -0.45 + 0.18 * k, HS + 0.075, [(0.001, 0.001, Z_P0 - 0.34), (0.04, 0.045, Z_P0 - 0.06), (0.04, 0.045, Z_P0 + 0.02)], 'plat',
                   bonec(Z_P0 - 0.34, Z_P0), caps=(False, False))
        railing(b, fp(a, -BP + BP_H, HP - 0.05, 0), fp(a, BP - BP_H, HP - 0.05, 0), Z_PF, 0.27, 7, 'plat', n)
    r0 = HP * 2 ** 0.5
    for sx, sy in CORNERS:
        d = V((sx, sy, 0)).normalized()
        b.tube([d * (r0 - 0.08) + Z * (Z_PF - 0.12), d * (r0 + 0.10) + Z * (Z_PF - 0.08), d * (r0 + 0.21) + Z * (Z_PF + 0.06), d * (r0 + 0.23) + Z * (Z_PF + 0.26)],
               [0.065, 0.055, 0.035, 0.004], 'plat', lambda t_, th, co: mix(BONE_D, BONE_L, 0.3 + 0.7 * t_), n=5, k=8, capk=0.3)
    for i in range(len(CAGES)):
        cage(b, i)

def build_belfry(b):
    """The open belfry: four piers bound with red cloth, a pale pointed arch on every side, the bell beam, the ceiling
    and the corbels the gargoyles crouch on."""
    out, inn, aw = BP + BP_H - 0.02, BP - BP_H + 0.02, BP - BP_H - 0.005
    wall = stone(seed=11.0, z0=4.0, z1=9.0)
    for sx, sy in CORNERS:
        c = (sx * BP, sy * BP)
        stack(b, *c, [(BP_H + 0.03, BP_H + 0.03, Z_PF), (BP_H + 0.03, BP_H + 0.03, Z_PF + 0.13), (BP_H, BP_H, Z_PF + 0.18)], 'belfry', bonec(Z_PF, Z_PF + 0.2), caps=(False, False))
        stack(b, *c, [(BP_H, BP_H, Z_PF + 0.18), (BP_H, BP_H, Z_EAV - 0.08)], 'belfry', wall, caps=(False, False))
        stack(b, *c, [(BP_H + 0.025, BP_H + 0.025, Z_SPR - 0.10), (BP_H + 0.025, BP_H + 0.025, Z_SPR)], 'belfry', bonec(Z_SPR - 0.15, Z_SPR + 0.05), caps=(True, True))
        for k, (z, tilt) in enumerate(((Z_PF + 0.52, 0.05), (Z_PF + 0.68, -0.06), (Z_PF + 0.82, 0.03))):          # the red cloth bindings
            h = BP_H + 0.014
            ring = lambda zz: [V((c[0] + ex * h, c[1] + ey * h, zz + tilt * ex * sx)) for ex, ey in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
            loft(b, [ring(z), ring(z + 0.10)], lambda co: mix(BANNER_D, BANNER, hsh(round(co.x * 40), round(co.y * 40), k)), 'belfry',
                 face=lambda c_: V((c_.x - c[0], c_.y - c[1], 0)))
        stack(b, sx * GP, sy * GP, [(0.04, 0.04, ZG - 0.34), (0.15, 0.15, ZG - 0.08), (0.15, 0.15, ZG)], 'belfry', wall, caps=(False, True))
    shape = parch(aw, Z_APX, Z_SPR - 0.06, 5)
    top = lambda y: Z_EAV - 0.08
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        of, ob = fp(a, 0, out, 0), fp(a, 0, inn, 0)
        spandrel(b, of, t, n, shape, top, wall, 'belfry')
        spandrel(b, ob, t, -n, shape, top, stone(STONE_D, STONE_D, seed=12.0), 'belfry')
        loft(b, [[of + t * y + Z * z for y, z in shape], [ob + t * y + Z * z for y, z in shape]], bonec(Z_SPR - 0.3, Z_APX + 0.2), 'belfry', closed=False,
             face=lambda c: (of + ob) / 2 + Z * Z_SPR - c)
        arch_tube(b, of + n * 0.012, t, parch(aw + 0.035, Z_APX + 0.06, Z_SPR - 0.06, 5), (0.05, 0.055), 'belfry',
                  lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.2, 1.0, sin(th))), n, n=4)
    bar(b, (0, -BP, Z_APX + 0.03), (0, BP, Z_APX + 0.03), 0.06, 0.06, 'belfry', lambda co: mix(WOOD_D, WOOD, hsh(round(co.y * 12), 5.0)), Z)
    stack(b, 0, 0, [(HP - 0.07, HP - 0.07, Z_EAV - 0.10), (HP - 0.07, HP - 0.07, Z_EAV)], 'belfry', STONE_D, caps=(True, True))

def build_bell(b):
    """The bell (a lathe shape hanging from its pivot on the beam), its clapper and its red runes."""
    zt = Z_APX - 0.08
    prof = [(0.03, 0.0), (0.13, -0.01), (0.19, -0.08), (0.215, -0.25), (0.23, -0.50), (0.27, -0.72), (0.34, -0.90), (BELL_R - 0.02, -0.99), (BELL_R, -1.0), (BELL_R, -1.045),
            (BELL_R - 0.05, -1.05), (0.30, -0.86), (0.20, -0.50), (0.16, -0.12), (0.03, -0.10)]
    k = BELL_H / 1.05
    lathe(b, [(r, zt + z * k) for r, z in prof], 'bell',
          lambda t_, th, co: mix(mix(BRONZE_D, BRONZE, 0.35 + 0.65 * ss(-1.0, 1.0, cos(th - 1.0))), BRONZE_D, 0.6 * ss(0.56, 0.6, t_)), n=16)
    stack(b, 0, 0, [(0.07, 0.16, zt - 0.02), (0.07, 0.16, Z_APX + 0.10)], 'bell', IRON_L)
    for s in (1, -1):                                       # iron straps from the yoke to the crown
        bar(b, (0, s * 0.10, zt + 0.02), (0, s * 0.13, zt - 0.06), 0.085, 0.012, 'bell', IRON, Y)
    rod(b, (0, 0, zt - 0.12), (0, 0, zt - BELL_H * 0.93), 0.02, 'clapper', IRON_L, n=4)
    b.blob(V((0, 0, zt - BELL_H * 0.95)), Z * 0.07, 0.06, 0.06, 'clapper', IRON_L, up=X, n=6, k=4)
    for j in range(6):                                      # the runes round the waist follow the bell's flare
        a = (j + 0.5) * pi / 3
        rd, tg = P(1, a, 0), P(1, a + pi / 2, 0)
        rune(b, rd * 0.300 * 1.0 + Z * (zt - 0.80 * k), tg, rd * 0.932 + Z * 0.362, 0.065, j, 'bellr', 'bell', up=rd * -0.362 + Z * 0.932)
    for j in range(4):
        a = (j + 0.5) * pi / 2
        rd, tg = P(1, a, 0), P(1, a + pi / 2, 0)
        rune(b, rd * 0.224 + Z * (zt - 0.40 * k), tg, rd, 0.085, 4, 'bellr', 'bell')

def build_vane(b):
    """The weathervane: knop, rod, cardinal arms with an arrow, and a bat with spread wings under a needle."""
    iron = lambda co: mix(IRON, IRON_L, 0.3 + 0.5 * hsh(round(co.z * 30), 2.0))
    with moved(b, Matrix.Translation((0, 0, Z_TIP)) @ Rz(-45 * D)):
        stack(b, 0, 0, [(0.05, 0.05, -0.14), (0.03, 0.03, 0.0), (0.06, 0.06, 0.05), (0.06, 0.06, 0.10), (0.02, 0.02, 0.16)], 'vane', iron, caps=(False, False))
        rod(b, (0, 0, 0.14), (0, 0, 0.66), 0.017, 'vane', IRON_L, n=4)
        bar(b, (0, -0.25, 0.36), (0, 0.25, 0.36), 0.013, 0.013, 'vane', IRON_L, Z)
        bar(b, (-0.17, 0, 0.36), (0.17, 0, 0.36), 0.011, 0.011, 'vane', IRON_L, Z)
        for e in (1, -1):
            poly(b, [(e * 0.005, 0.22, 0.30), (e * 0.005, 0.36, 0.36), (e * 0.005, 0.22, 0.42)], IRON_L, 'vane', face=X * e)
            poly(b, [(e * 0.005, -0.33, 0.30), (e * 0.005, -0.24, 0.36), (e * 0.005, -0.33, 0.42), (e * 0.005, -0.28, 0.36)], IRON_L, 'vane', face=X * e)
        b.blob(V((0, 0, 0.74)), Z * 0.12, 0.05, 0.05, 'vane', IRON_L, up=X, n=6, k=4)
        b.blob(V((0, 0, 0.87)), Z * 0.05, 0.045, 0.045, 'vane', IRON_L, up=X, n=5, k=3)
        wing = [(0.03, 0.72), (0.10, 0.88), (0.24, 0.96), (0.40, 0.90), (0.31, 0.82), (0.34, 0.69), (0.25, 0.74), (0.21, 0.62), (0.13, 0.69), (0.04, 0.63)]
        for s in (1, -1):
            rod(b, (0, s * 0.03, 0.90), (0, s * 0.06, 0.98), 0.014, 'vane', IRON_L, 0.002)             # ears
            for e in (1, -1):
                poly(b, [(e * 0.006, s * y, z) for y, z in wing], [mix(IRON_L, IRON, ss(0.0, 0.4, y)) for y, z in wing], 'vane', face=X * e)
            rod(b, (0, s * 0.03, 0.74), (0, s * 0.24, 0.96), 0.014, 'vane', IRON_L, 0.006)
            rod(b, (0, s * 0.24, 0.96), (0, s * 0.40, 0.90), 0.011, 'vane', IRON_L, 0.003)
        rod(b, (0, 0, 0.88), (0, 0, VANE_H), 0.016, 'vane', IRON_L, 0.002, n=4)

def build_spire(b):
    """The spire: cornice, four black corner pinnacles, a small gable with a red slit on every side, the steep slate
    pyramid with spiked hips, and the weathervane."""
    z0, hr = Z_EAV + 0.06, HP - 0.08
    stack(b, 0, 0, [(HP - 0.07, HP - 0.07, Z_EAV - 0.10), (HP, HP, Z_EAV - 0.02), (HP, HP, z0)], 'spire', stone(seed=13.0, z0=4.0, z1=9.0), caps=(False, True))
    half = lambda v: hr * (1 - v) + 0.012 * v
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        grid(b, lambda u, v: fp(a, (2 * u - 1) * half(v), half(v), z0 + (Z_TIP - z0) * v), 3, 5, slate, 'spire', face=n + Z * 0.4)
        o, gh, zg = fp(a, 0, HP - 0.03, 0), 0.24, z0 + 0.66
        A, B_, C = o - t * gh + Z * z0, o + t * gh + Z * z0, o + Z * zg
        poly(b, [A, B_, C], stone(seed=14.0, z0=4.0, z1=9.0), 'spire', face=n)
        for p, s in ((A, -1), (B_, 1)):
            poly(b, [p, C, C - n * 0.42, p - n * 0.30], slate, 'spire', face=t * s * 0.6 + Z)
            bar(b, p + n * 0.01, C + n * 0.01, 0.03, 0.03, 'spire', lambda co: mix(STONE, STONE_L, 0.5), n)
        spike(b, C.x - n.x * 0.02, C.y - n.y * 0.02, zg - 0.03, 0.035, 0.30, 'pinn')
        lancet(b, a, 0, HP - 0.03, 0.045, z0 + 0.12, z0 + 0.46, 'sw', 'spire')
    for sx, sy in CORNERS:
        c = (sx * (HP - 0.10), sy * (HP - 0.10))
        stack(b, *c, [(0.085, 0.085, z0), (0.085, 0.085, z0 + 0.34), (0.105, 0.105, z0 + 0.37), (0.105, 0.105, z0 + 0.42)], 'pinn',
              lambda co: mix(IRON, IRON_L, 0.35 + 0.4 * ss(z0, z0 + 0.4, co.z)), caps=(False, True))
        spike(b, *c, z0 + 0.42, 0.085, 0.66, 'pinn')
        p0, p1 = V((sx * hr, sy * hr, z0)), V((sx * 0.012, sy * 0.012, Z_TIP))
        b.tube([p0, p1], [0.03, 0.012], 'spire', SLATE_L, n=4, capk=0.2)
        flat(b)
        for f in (0.42, 0.60, 0.78):
            q = p0.lerp(p1, f)
            rod(b, q, q + V((sx * 0.07, sy * 0.07, 0.15)), 0.026, 'pinn', IRON_L, 0.002)
    build_vane(b)

def build(b):
    vert = b.vert                                           # nothing overhangs the footprint or goes below the ground
    over = [0.0]
    ext = [9.0, -9.0, 9.0, -9.0, 0.0]
    def clamped(co, color, bone_, t):
        over[0] = max(over[0], abs(co.x) - 1.0, abs(co.y) - 1.0, -co.z)
        ext[:] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y), max(ext[4], co.z)]
        return vert(V((max(-1.0, min(1.0, co.x)), max(-1.0, min(1.0, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_slab(b)
    ext[:] = [9.0, -9.0, 9.0, -9.0, 0.0]
    b.vert = lambda co, color, bone_, t: clamped(TM @ V(co), color, bone_, t)
    build_plinth(b)
    build_base(b)
    build_shaft(b)
    for i in range(4):
        build_buttress(b, i)
    build_platform(b)
    build_belfry(b)
    build_bell(b)
    build_spire(b)
    for i in range(4):
        gargoyle(b, i)
    print('UNIT overhang before clamping %.3f, tower x %.3f..%.3f y %.3f..%.3f top %.3f' % (over[0], *ext), flush=True)

# ------------------------------------------------------------------ clips
NC, NL = len(CAGES), len(LANTERNS)
WINGS = ['gw%d%s' % (i, n_) for i in range(4) for n_ in 'LR']
TURNED = (['cage%d' % i for i in range(NC)] + ['lant%d' % i for i in range(NL)] + ['g%d' % i for i in range(4)] + ['gh%d' % i for i in range(4)] + WINGS +
          ['bell', 'clapper', 'vane'])
SCALED = (['base', 'bw', 'shaft', 'lw', 'uw', 'runes', 'balc', 'plat', 'belfry', 'bell', 'bellr', 'spire', 'sw', 'pinn', 'vane', 'flick'] +
          ['butt%d' % i for i in range(4)] + ['cage%d' % i for i in range(NC)] + ['lant%d' % i for i in range(NL)] + ['g%d' % i for i in range(4)])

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
    fk['bell'] = (turned(Ry(6.5 * D * sin(w))),)                          # the bell swings through the +X and -X arches
    fk['clapper'] = (turned(Ry(5 * D * sin(w - 1.3))),)
    fk['vane'] = (Rz(7 * D * sin(w + 0.6)),)
    for i, ((sx, sy), _, _) in enumerate(CAGES):                          # the cages swing on their chains
        fk['cage%d' % i] = (turned(Rx(6 * D * sin(w + 1.7 * i)) @ Ry(2.5 * D * sin(2 * w + i)), atan2(sy, sx)),)
    for i, (a, _) in enumerate(LANTERNS):
        fk['lant%d' % i] = (turned(Rx(7 * D * sin(w + 1.3 * i)) @ Ry(3 * D * sin(2 * w + 2.1 * i)), a * pi / 2),)
    k = 1 - 0.0075 * (1 - cos(w)) * (0.75 + 0.25 * cos(3 * w))            # the glow flickers: the hot cores sink into the panes
    sc['flick'] = (k, 1.0, k)
    for i in range(4):                                                    # the gargoyles breathe, look about and flex their wings
        ph = w + 1.6 * i
        g = 0.025 * sin(ph)
        sc['g%d' % i] = (1 + g, 1 + 0.6 * g, 1 + g)
        fk['gh%d' % i] = (turned(Rz(14 * D * sin(ph + 0.8)) @ Ry(-5 * D * (1 + sin(2 * ph))), garg_a(i)),)
        wings(fk, i, 7 * D * (1 + sin(ph + 2.0)))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    part = lambda n, t0, dur: sc.__setitem__(n, OFF if f < t0 else uni(grow(f, t0, dur)))
    rise = lambda n, t0, dur: sc.__setitem__(n, OFF if f < t0 else (1.0, curve([(t0, 0.02, 's'), (t0 + dur - 2, 1.03, 'o'), (t0 + dur, 1.0, 's')], f), 1.0))
    sc['base'] = (1.0, curve([(0, 0.02, 's'), (10, 1.04, 'o'), (12, 1.0, 's')], f), 1.0)       # the base storey rises out of the plinth
    rise('shaft', 10, 17)
    for i in range(4):
        part('butt%d' % i, 24 + 2 * i, 8)
    part('plat', 28, 8)
    part('balc', 31, 7)
    rise('belfry', 34, 10)
    part('bell', 42, 8)
    rise('spire', 46, 10)
    rise('pinn', 53, 7)
    part('vane', 55, 7)
    for i in range(NC):
        part('cage%d' % i, 54 + 2 * i, 7)
    for i in range(NL):
        part('lant%d' % i, 55 + i, 7)
    for i in range(4):                                                    # the gargoyles land, wings spread, and fold them
        t0 = 52 + 2 * i
        if f < t0:
            sc['g%d' % i] = OFF
            continue
        sc['g%d' % i] = uni(curve([(t0, 0.3, 's'), (t0 + 4, 1.0, 'o')], f))
        fk['g%d' % i] = (Rz(0.0), V((0, 0, curve([(t0, 0.9, 's'), (t0 + 8, 0.0, 'o')], f))))
        wings(fk, i, curve([(t0, 42 * D, 's'), (t0 + 7, 36 * D, 's'), (t0 + 13, 0.0, 's')], f))
    part('bw', 60, 6)                                                     # the lights last
    part('lw', 62, 6)
    part('runes', 63, 6)
    part('uw', 64, 6)
    part('bellr', 65, 6)
    part('sw', 65, 6)
    part('flick', 66, 6)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the faces differ, so each flank gets its
# own; the tower is tall and narrow, so the upright views are framed as tightly as the 16:9 picture allows
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    for name in ('side', 'front', 'back'):
        right, up, cr_, cu, W, _, _ = VIEWS[name]
        VIEWS[name] = (right, up, cr_, cu, W * 1.035 / 1.1, False, False)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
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

def trim_paintings():
    """Before a bake: Flow paints red halos round the lanterns and leaves the unpainted slab out of the top view; both
    change the picture's outline, and the kit fits a picture to the render's outline by its bounding box. So everything
    outside the render's (slightly widened) silhouette becomes backdrop grey, and in the top view the slab's area,
    where Flow left backdrop, becomes dark. Idempotent; rewrites flow/paint_<view>.png in place."""
    import numpy as np
    from PIL import Image, ImageFilter
    here = os.path.dirname(os.path.abspath(__file__))
    for v in ('side', 'left', 'front', 'back', 'top'):
        pp, mp = os.path.join(here, 'flow', 'paint_%s.png' % v), os.path.join(here, 'paint', 'mask_%s.png' % v)
        if not (os.path.exists(pp) and os.path.exists(mp)):
            continue
        im = Image.open(pp).convert('RGB')
        mask = Image.open(mp).convert('L').resize(im.size, Image.NEAREST)
        a = np.asarray(im).copy()
        a[np.asarray(mask.filter(ImageFilter.MaxFilter(9))) < 128] = 128
        if v == 'top':
            fg = Image.fromarray(((np.abs(a.astype(np.int16) - 128).max(axis=2) > 24) * 255).astype(np.uint8))
            fg = fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))
            a[(np.asarray(mask) > 127) & (np.asarray(fg) < 128)] = (38, 40, 48)
        Image.fromarray(a).save(pp)

if 'bake' in sys.argv:
    trim_paintings()

NOTE = ('The stone is near-black blue-grey and must stay dark, as dark as in the illustration, never pale or light grey. Only the bone-coloured '
        'trim, arches, teeth and bones are light. The glowing red windows, runes and lanterns stay exactly as rendered: keep their shapes and paint '
        'nothing over them. The tower is very tall and narrow: keep it exactly as narrow as rendered, keep every wall, pier, arch, gargoyle, cage, '
        'spike and the bell where the render shows it; the belfry stays open, the grey background shows through its arches beside the bell. '
        'Add no parts, no ground, no banners on poles. ')

TOP_NOTE = ('Seen from above the tower stands turned on a square slab: paint the base storey, its slate roof and its piers right up to their '
            'edges, dark. ')

UNIT = dict(
    slug='belfry_spire',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/belfry_spire_idle.png',
    describe='a needle-thin square gothic bell tower of a vampire coven, of near-black blue-grey stone blocks: a wider base storey with corner piers ending in black spikes, a bone-trimmed gabled porch with a brown plank double door between bone columns, a pale string course, small red glowing lancet windows, red lanterns on iron brackets and a dark slate lean-to roof; a tall square shaft with red glowing lancet windows in two tiers, glowing red runes, a bone rib-cage relief, two small black iron balconies and four spiny bone buttresses of vertebrae leaning from the base piers to the shaft; a corbelled platform with bone teeth beneath, bone horn tips at its corners, black iron cages hanging from brackets and a black iron railing; an open belfry of four stone piers bound with dark red cloth carrying pale bone-coloured pointed arches, with a large dark bronze bell with glowing red runes hanging inside and a grey stone gargoyle with bat wings crouching on each corner; above it four black corner pinnacles, small gables with red slits and a steep dark slate pyramid spire ending in a black iron bat weathervane',
    paint_style='hand-painted dark gothic fantasy look: near-black blue-grey stone blocks with thin lighter worn edges and deep black joints, dark blue-grey roof slates, ivory bone trim, arches, teeth and vertebrae with brown shading, dark grey stone gargoyles, black wrought iron, a dark bronze bell, a brown plank door with iron hinges, dark red cloth bindings, red glowing glass and runes. Strong contrast between the dark stone and the pale bone. No moss, no snow, no bright colours besides the red.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
