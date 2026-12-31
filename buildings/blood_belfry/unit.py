"""Blood Belfry (Nocturne Coven, footprint 2 x 2 cells = 2 x 2 m): the belfry grown into a blood-red cathedral spire.
A square, stepped cluster of dark red brick with bone trim on black stone bases. A low outer storey with a square
turret on every corner (red lancets, skulls on a bone band, a steep red-tiled spirelet with black hips, spikes, bone
horn tips and small red gables), iron railings on its walls, and on every face a gabled chapel front between bone
pilasters with a small gabled door porch: a rib-cage relief on the -Y and -X faces, a triple lancet on the +X and +Y
faces, a red gem roundel in every gable. Behind and above, a narrower second storey with its own four corner turrets
and spirelets, a bone ledge with gargoyles, and chains sagging from the lower turrets to the chapel pinnacles. On top
the open belfry: four brick piers, pale arches, a bone balustrade, a bronze bell with red runes, horn brackets with
hanging chains, corner pinnacles and a steep red-tiled spire with red gable windows and a black finial.
Run: ../../kit/unit.sh buildings/blood_belfry stills clip=Idle clip=Construct

The artwork draws the building corner-on, the rib-cage chapel at the lower left and the triple lancet at the lower
right. The model is built in its own axes (half width 1.0, the triple lancet toward +X) and turned by YAW and scaled
by SC, so that the game camera sees the corner between the +X and the -Y face and the corner turrets touch the
footprint's edges; an unpainted square slab fills the footprint under it.
Idle: the bell swings slowly with a lagging clapper, the chains sway, the gargoyles breathe, the glow flickers (hot
cores sink into the panes).
Construct: the slab is the bare base; outer storey, corner turrets, chapels and porches, second storey and its
turrets, belfry, bell, spirelets, spire and pinnacles rise in turn; skulls and rib cages, gargoyles and chains follow;
windows and runes light last (the panes come out of the walls)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, asin

# ------------------------------------------------------------------ colours and materials
BRICK_D = L(0.20, 0.085, 0.075); BRICK = L(0.33, 0.125, 0.105); BRICK_L = L(0.44, 0.19, 0.15)
BLACK = L(0.085, 0.08, 0.09); BLACK_L = L(0.20, 0.19, 0.21)
TILE_D = L(0.16, 0.05, 0.055); TILE = L(0.31, 0.085, 0.08); TILE_L = L(0.41, 0.13, 0.11)
BONE = L(0.76, 0.68, 0.50); BONE_D = L(0.48, 0.41, 0.29); BONE_L = L(0.86, 0.80, 0.64)
IRON = L(0.05, 0.05, 0.06); IRON_L = L(0.17, 0.17, 0.19)
GARG = L(0.46, 0.45, 0.48); GARG_D = L(0.24, 0.24, 0.27)
WOOD = L(0.27, 0.16, 0.10); WOOD_D = L(0.13, 0.08, 0.06)
BRONZE = L(0.44, 0.33, 0.21); BRONZE_D = L(0.17, 0.13, 0.10)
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

# ------------------------------------------------------------------ dimensions (the building's own metres, before SC)
YAW, SC = -15 * D, 0.8165          # 1.0 * SC * (cos 15 + sin 15) = 1.0: the outer turrets' corners touch the footprint
Z0 = 0.07                          # top of the slab in own metres (0.05 m in the world, with a little sunk)
WO, Z_T = 0.90, 0.60               # outer storey: half width of its walls, top of its terrace
TC, TH = 0.78, 0.19                # lower turrets: centre and half size
Z_TB, Z_TT, Z_TS = 0.58, 1.10, 1.80    # their skull band, their cornice top, the tip of their spirelets
CF, CW = 0.95, 0.27                # chapel fronts: distance from the axis, half width
Z_CE, Z_CA = 1.15, 1.58            # their eaves and apex
PF, PW = 0.975, 0.16               # porches: front plane, half width
HS2, Z_L = 0.60, 1.96              # second storey: half width, top of its bone ledge
TC2, TH2 = 0.52, 0.14              # upper turrets: centre and half size
Z_TS2 = 2.62                       # the tip of their spirelets
BF = 0.42                          # half width of the belfry's base block
Z_BF = 2.13                        # belfry floor
BP, BPH = 0.31, 0.065              # belfry piers: centre and half size
Z_SPR, Z_APX = 2.84, 3.24          # springing and apex of the belfry arches
Z_EAV = 3.32                       # top of the belfry walls
Z_PIV = 3.28                       # the bell's pivot, inside the ceiling
BELL_H, BELL_R = 0.70, 0.22        # the bell: height below its crown, radius of its mouth
Z_S0, SR, Z_TIP = 3.39, 0.30, 4.32 # spire: eaves, half width there, tip of the tiles
CORNERS = [(1, -1), (-1, -1), (1, 1), (-1, 1)]    # toward the game camera, picture left, picture right, behind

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

def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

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

def archw(z, w, zt):
    """Half width at height z of the pointed arch `parch(w, zt, ...)`."""
    zs = zt - 1.45 * w
    if z <= zs:
        return w
    return max(0.0, 2 * w * cos(asin(min(1.0, (z - zs) * sin(60 * D) / (zt - zs)))) - w)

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

def brick(seed=0.0):
    """Dark red brick, a little lighter upward, mottled in courses."""
    return lambda co: mix(mix(BRICK_D, BRICK, 0.25 + 0.6 * ss(0.0, 4.0, co.z)), BRICK_L, 0.28 * hsh(round(co.x * 6), round(co.y * 6), round(co.z * 11), seed))

def black(co):
    return mix(BLACK, BLACK_L, 0.15 + 0.5 * hsh(round(co.x * 8), round(co.y * 8), round(co.z * 9)))

def tile(co):
    k = hsh(round(co.x * 13), round(co.y * 13), round(co.z * 13))
    return mix(mix(TILE_D, TILE, 0.25 + 0.75 * k), TILE_L, 0.5 * ss(0.65, 1.0, k))

def bonec(z0, z1):
    return lambda co: mix(BONE_D, BONE_L, ss(z0, z1, co.z))

def boxs(b, cx, cy, h, z0, z1, bone_, color, caps=(False, True), mat=ROCK):
    stack(b, cx, cy, [(h, h, z0), (h, h, z1)], bone_, color, mat, caps)

def outward(a, sx, sy):
    n = rad4(a)
    return n.x * sx + n.y * sy > 0

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
vbone('outer', (0, 0, 0.03), 'root', 0.2)
vbone('tur1', (0, 0, 0.03), 'outer')
vbone('sp1', (0, 0, Z_TT - 0.03), 'tur1')
vbone('chap', (0, 0, 0.03), 'outer')
vbone('porch', (0, 0, 0.03), 'outer')
vbone('st2', (0, 0, 0.03), 'outer')
vbone('tur2', (0, 0, Z_T - 0.03), 'st2')
vbone('sp2', (0, 0, Z_L - 0.03), 'tur2')
vbone('belfry', (0, 0, Z_L - 0.02), 'st2', 0.2)
vbone('bell', (0, 0, Z_PIV), 'belfry')
vbone('clapper', (0, 0, Z_PIV - 0.16), 'bell')
vbone('bellr', (0, 0, Z_PIV - 0.4), 'bell')
vbone('spire', (0, 0, Z_S0 - 0.03), 'belfry', 0.2)
vbone('pinn', (0, 0, Z_S0 - 0.03), 'belfry')
vbone('orn', (0, 0, 0.9), 'chap')
for n_, p_ in (('gA', 'chap'), ('gAi', 'chap'), ('fA', 'chap'), ('fAi', 'chap'), ('gB', 'tur2'), ('fB', 'tur2'), ('gC', 'spire'), ('fC', 'spire'), ('gS', 'sp1'), ('gSi', 'sp1')):
    vbone(n_, (0, 0, 1.0), p_)

GZ = Z_L - 0.03
def garg_at(i):
    """Feet, facing (radians) and size of gargoyle i: 0..3 on the ledge in the middle of a face, 4..7 on corbels at the upper turrets' corners."""
    if i < 4:
        return fp(i, 0, HS2 + 0.02, Z_L), i * pi / 2, 0.66
    sx, sy = CORNERS[i - 4]
    return V((sx * 0.70, sy * 0.70, 1.66)), atan2(sy, sx), 0.60

for i in range(8):
    p, a, _ = garg_at(i)
    d = V((cos(a), sin(a), 0))
    vbone('g%d' % i, p - d * 0.06 - Z * (0.03 if i < 4 else -0.03), 'st2' if i < 4 else 'tur2')

def chain_ends(i):
    """Perimeter chain i: from the inner face of a lower turret to the foot of the chapel pilaster's spike."""
    a, s = i // 2, 1 if i % 2 else -1
    return fp(a, s * (TC - TH + 0.02), 0.84, 1.00), fp(a, s * (CW + 0.02), CF, Z_CE + 0.06)

for i in range(8):
    A, B_ = chain_ends(i)
    bone('ch%d' % i, A, A + (B_ - A).normalized() * 0.1, 'chap')

def bchain_top(i):
    sx, sy = CORNERS[i]
    return V((sx * 0.485, sy * 0.485, Z_EAV - 0.07))

for i in range(4):
    vbone('bc%d' % i, bchain_top(i), 'belfry', -0.1)

# ------------------------------------------------------------------ shared parts
def lancet(b, a, off, out, w, z0, zt, gb, wb, fb, c=(0, 0), frame=None):
    """A red glowing lancet on face a of a body centred on c. A dark unpainted backing (and a frame, if a colour is
    given) on wb; the pane (quads, dark at the edge, hot in the middle, 15 mm proud of the wall) on gb, so it lights
    late; a hot core on fb."""
    n, t = rad4(a), rad4(a + 1)
    o = V((c[0], c[1], 0)) + n * out + t * off
    h, zs = zt - z0, zt - 1.45 * w
    poly(b, [o + n * 0.006 + t * y + Z * z for y, z in ((w + 0.012, z0 - 0.012), (w + 0.012, zs), (0, zt + 0.02), (-w - 0.012, zs), (-w - 0.012, z0 - 0.012))],
         IRON, wb, DARK, face=n)
    def col(co):
        y, v = abs((co - o).dot(t)) / w, (co.z - z0) / h
        k = ss(1.0, 0.2, y) * ss(1.0, 0.45, v) * ss(-0.15, 0.2, v)
        return mix(mix(G_DARK, G_RED, ss(0.0, 0.6, k)), G_HOT, 0.8 * ss(0.55, 1.0, k))
    rows = [(z0, w), (z0 + (zs - z0) * 0.5, w), (zs, w), (zt, 0.004)]
    loft(b, [[o + n * 0.015 + t * (hw * u) + Z * z for u in (-1, 0, 1)] for z, hw in rows], col, gb, GLOW, closed=False, face=lambda c_: n)
    zc, hc, wc = z0 + h * 0.36, h * 0.2, w * 0.45
    poly(b, [o + n * 0.022 + t * y + Z * z for y, z in ((0, zc - hc), (wc, zc), (0, zc + hc), (-wc, zc))], [G_HOT, G_CORE, G_HOT, G_CORE], fb, GLOW, face=n)
    if frame is not None:
        arch_tube(b, o + n * 0.010, t, parch(w + 0.02, zt + 0.035, z0 - 0.015, 1), (0.016, 0.026), wb,
                  lambda t_, th, co: mix(mix(frame, BLACK, 0.45), frame, ss(0.2, 1.0, sin(th))), n, n=4)

def roundel(b, a, out, z, r, gb, wb):
    """A red gem roundel on face a: a hexagon, dark at the rim and hot in the middle, on a dark backing."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, out, z)
    hexa = lambda rr, d: [o + n * d + t * (rr * cos(k * pi / 3)) + Z * (rr * sin(k * pi / 3)) for k in range(6)]
    poly(b, hexa(r + 0.015, 0.006), IRON, wb, DARK, face=n)
    loft(b, [hexa(r, 0.015), hexa(r * 0.4, 0.02)], lambda co: mix(G_DARK, G_HOT, ss(r, r * 0.4, (co - o - n * (co - o).dot(n)).length)), gb, GLOW, face=lambda c_: n)
    poly(b, hexa(r * 0.4, 0.02), G_HOT, gb, GLOW, face=n)
    lathe_ring = [o + n * 0.012 + t * ((r + 0.022) * cos(k * pi / 3)) + Z * ((r + 0.022) * sin(k * pi / 3)) for k in range(7)]
    b.tube(lathe_ring, [(0.014, 0.022)] * 7, wb, lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.2, 1.0, sin(th))), n=4, up=n, e=5, capk=0.05)
    flat(b)

def skull(b, c, r, bone_, a):
    """A skull of radius r at c, facing the direction a (radians about Z)."""
    with moved(b, Matrix.Translation(V(c)) @ Rz(a)):
        b.blob(V((-0.1 * r, 0, 0.12 * r)), V((r * 1.05, 0, 0)), r * 0.92, r * 0.95, bone_,
               lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.6, 0.8, sin(th)) * (0.6 + 0.4 * t)), up=Z, n=6, k=4)
        flat(b)
        stack(b, 0.42 * r, 0, [(0.36 * r, 0.50 * r, -1.0 * r), (0.42 * r, 0.56 * r, -0.30 * r)], bone_, BONE_D, caps=(True, False))
        for s in (1, -1):
            poly(b, [(0.88 * r, s * 0.38 * r + dy * r, 0.10 * r + dz * r) for dy, dz in ((-0.22, -0.2), (0.22, -0.2), (0.26, 0.18), (-0.22, 0.22))], IRON, bone_, face=X)

def spirelet(b, c, r, z0, zt, bone_, horns=False, gables=None):
    """A steep red-tiled spirelet on a square of half width r about c: flared eaves, black hips with a spike each, a
    black finial; optionally bone horn tips on the corners and a small black gable with a red light on every side
    (gables: the glow bones for the outward and the inward sides)."""
    cx, cy = c
    zm, rm = z0 + (zt - z0) * 0.26, r * 0.60
    stack(b, cx, cy, [(r, r, z0), (rm, rm, zm), (0.004, 0.004, zt)], bone_, tile, caps=(False, False))
    for sx, sy in CORNERS:
        p0, p1, p2 = V((cx + sx * r, cy + sy * r, z0)), V((cx + sx * rm, cy + sy * rm, zm)), V((cx, cy, zt))
        b.tube([p0, p1, p2], [0.017, 0.014, 0.006], bone_, BLACK_L, n=3, capk=0.2)
        flat(b)
        q = p1.lerp(p2, 0.35)
        rod(b, q, q + V((sx * 0.045, sy * 0.045, 0.075)), 0.014, bone_, BLACK_L, 0.002)
        if horns:
            k = r - 0.012
            b.tube([(cx + sx * (k - 0.02), cy + sy * (k - 0.02), z0 - 0.05), (cx + sx * k, cy + sy * k, z0 + 0.05), (cx + sx * (k - 0.035), cy + sy * (k - 0.035), z0 + 0.17)],
                   [0.03, 0.022, 0.003], bone_, lambda t_, th, co: mix(BONE_D, BONE_L, 0.3 + 0.7 * t_), n=4, k=4, capk=0.3)
            flat(b)
    spike(b, cx, cy, zt - 0.05, 0.022, 0.19, bone_, lambda co: mix(BLACK, BLACK_L, ss(zt, zt + 0.15, co.z)))
    if gables:
        hw, gh = r * 0.42, r * 0.85
        for a in range(4):
            n, t = rad4(a), rad4(a + 1)
            o = V((cx, cy, 0)) + n * (r + 0.004)
            A, B_, C = o - t * hw + Z * z0, o + t * hw + Z * z0, o + Z * (z0 + gh)
            poly(b, [A, B_, C], BLACK, bone_, DARK, face=n)
            back = n * (-(r - rm) * gh / (zm - z0) * 0.9)
            for p, s in ((A, -1), (B_, 1)):
                poly(b, [p, C, C + back], BLACK_L, bone_, face=t * s + Z * 0.5)
            gb = gables[0] if outward(a, cx, cy) else gables[1]
            poly(b, [o + n * 0.014 + t * y + Z * (z0 + z) for y, z in ((-hw * 0.5, gh * 0.12), (hw * 0.5, gh * 0.12), (0, gh * 0.72))], [G_RED, G_RED, G_HOT], gb, GLOW, face=n)

def railing(b, p0, p1, z, h, k, bone_):
    """An iron railing from p0 to p1 standing on z: a top bar and k spiked pickets."""
    p0, p1 = V(p0), V(p1)
    bar(b, p0 + Z * (z + h), p1 + Z * (z + h), 0.012, 0.012, bone_, IRON_L, Z)
    for j in range(k):
        q = p0.lerp(p1, (j + 0.5) / k)
        stack(b, q.x, q.y, [(0.011, 0.011, z), (0.001, 0.001, z + h + 0.09)], bone_, lambda co: mix(IRON, IRON_L, ss(z, z + h, co.z)), caps=(False, False))

def chain(b, pts, bone_, step=0.062):
    """Iron links along the polyline pts, alternately flat and upright."""
    pts = [V(p) for p in pts]
    arc = [0.0]
    for p0, p1 in zip(pts, pts[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    cnt = max(2, round(arc[-1] / step))
    for k in range(cnt):
        s = (k + 0.5) / cnt * arc[-1]
        i = max(j for j in range(len(pts) - 1) if arc[j] <= s)
        p = pts[i].lerp(pts[i + 1], (s - arc[i]) / (arc[i + 1] - arc[i]))
        d = (pts[i + 1] - pts[i]).normalized()
        u1 = d.orthogonal().normalized() if abs(d.z) > 0.9 else (Z - d * d.z).normalized()
        up = u1 if k % 2 else d.cross(u1)
        tone = 0.3 + 0.7 * (k % 2)
        b.tube([p - d * step * 0.66, p + d * step * 0.66], [(0.024, 0.010)] * 2, bone_,
               lambda t, th, co, tone=tone: mix(IRON, IRON_L, tone * (0.6 + 0.4 * abs(cos(th)))), n=4, up=up, e=2.6, capk=0.8)
        flat(b)

def ribcage(b, a, out, zc, f, bone_):
    """A rib cage in relief on face a: spine, collar bones and four pairs of ribs; f scales it."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, out + 0.015, zc)
    bar(b, o - Z * 0.30 * f, o + Z * 0.27 * f, 0.026 * f, 0.016, bone_, bonec(zc - 0.3 * f, zc + 0.3 * f), n)
    for s in (1, -1):
        bar(b, o + Z * 0.20 * f, o + t * s * 0.29 * f + Z * 0.29 * f, 0.022 * f, 0.018, bone_, BONE_L, n)
        for k in range(4):
            z, ln = (0.10 - 0.105 * k) * f, (0.27 - 0.03 * k) * f
            bar(b, o + Z * z, o + t * s * ln + Z * (z - 0.05 * f) + n * 0.012, 0.021 * f, 0.018, bone_, BONE if k % 2 else BONE_L, n)

def gargoyle(b, i):
    """A chunky crouching gargoyle statue: body, horned head, forelegs and two raised wings."""
    p, a, sz = garg_at(i)
    bn = 'g%d' % i
    col = lambda t, th, co: mix(GARG_D, GARG, ss(-0.5, 0.9, sin(th)) * (0.6 + 0.4 * t))
    with moved(b, Matrix.Translation(p) @ Rz(a) @ Matrix.Scale(sz, 4)):
        b.tube([(-0.10, 0, 0.06), (-0.05, 0, 0.19), (0.04, 0, 0.30)], [(0.13, 0.12), (0.12, 0.10), (0.075, 0.07)], bn, col, n=6, k=4, up=X, capk=0.4)
        flat(b)
        b.blob(V((0.12, 0, 0.385)), V((0.085, 0, -0.02)), 0.066, 0.062, bn, col, up=Z, n=6, k=4)
        flat(b)
        for s in (1, -1):
            rod(b, (0.09, s * 0.04, 0.42), (0.0, s * 0.10, 0.53), 0.024, bn, GARG, 0.003)                          # horn
            b.tube([(0.03, s * 0.09, 0.28), (0.11, s * 0.11, 0.15), (0.10, s * 0.095, 0.0)], [0.045, 0.034, 0.036], bn, col, n=4, capk=0.4); flat(b)
            o = V((-0.04, s * 0.07, 0.30))
            u = V((-0.70, s * 0.71, 0)).normalized()
            w3 = lambda q: o + u * q[0] + Z * q[1]
            out = [(0.0, 0.0), (0.06, 0.30), (0.36, 0.36), (0.26, 0.19), (0.31, 0.02), (0.17, 0.07), (0.13, -0.11), (0.0, -0.13)]
            cols = [GARG, GARG, GARG_D, mix(GARG_D, IRON, 0.4), GARG_D, mix(GARG_D, IRON, 0.4), GARG_D, GARG]
            nrm = u.cross(Z)
            for e in (1, -1):
                poly(b, [w3(q) + nrm * e * 0.008 for q in out], cols, bn, face=nrm * e)
            rod(b, w3((0.0, 0.0)), w3((0.06, 0.31)), 0.03, bn, GARG, 0.018)

# ------------------------------------------------------------------ model, one function per part
def build_slab(b):
    """The foundation slab over the whole footprint (unpainted; in world axes)."""
    flag = lambda co: mix(BLACK, BLACK_L, 0.2 + 0.5 * hsh(round(co.x * 2.6), round(co.y * 2.6), 1.0))
    stack(b, 0, 0, [(1.0, 1.0, 0.0), (1.0, 1.0, 0.05)], 'root', mix(BLACK, BLACK_L, 0.3), SLAB, caps=(True, False))
    grid(b, lambda u, v: V((-1.0 + 2 * u, -1.0 + 2 * v, 0.05)), 4, 4, flag, 'root', SLAB)

def build_outer(b):
    """The outer storey: black plinth, brick walls up to the terrace, a bone cornice, red lancets and iron railings."""
    stack(b, 0, 0, [(WO + 0.05, WO + 0.05, 0.04), (WO + 0.05, WO + 0.05, 0.16), (WO + 0.01, WO + 0.01, 0.20)], 'outer', black, caps=(False, False))
    boxs(b, 0, 0, WO, 0.20, Z_T, 'outer', brick(1.0), caps=(False, False))
    poly(b, [(-WO, -WO, Z_T), (WO, -WO, Z_T), (WO, WO, Z_T), (-WO, WO, Z_T)], black, 'outer', face=Z)
    stack(b, 0, 0, [(WO + 0.004, WO + 0.004, Z_T - 0.07), (WO + 0.03, WO + 0.03, Z_T - 0.03), (WO + 0.03, WO + 0.03, Z_T + 0.02), (WO - 0.02, WO - 0.02, Z_T + 0.02)],
          'outer', bonec(Z_T - 0.1, Z_T + 0.03), caps=(False, False))
    for a in range(4):
        for s in (1, -1):
            lancet(b, a, s * 0.445, WO, 0.042, 0.27, 0.49, 'gA', 'outer', 'fA')
            railing(b, fp(a, s * (CW + 0.07), WO - 0.03, 0), fp(a, s * (TC - TH - 0.01), WO - 0.03, 0), Z_T + 0.02, 0.11, 3, 'outer')

def build_turrets1(b):
    """The four lower corner turrets: black plinth, brick body, a bone band with skulls, red lancets in two tiers, a
    bone cornice and a spirelet with horn tips and red gables."""
    for sx, sy in CORNERS:
        c = (sx * TC, sy * TC)
        stack(b, *c, [(TH + 0.03, TH + 0.03, 0.04), (TH + 0.03, TH + 0.03, 0.16), (TH, TH, 0.20)], 'tur1', black, caps=(False, False))
        boxs(b, *c, TH, 0.20, Z_TT - 0.08, 'tur1', brick(2.0), caps=(False, False))
        stack(b, *c, [(TH, TH, Z_TB - 0.06), (TH + 0.022, TH + 0.022, Z_TB - 0.04), (TH + 0.022, TH + 0.022, Z_TB + 0.03), (TH, TH, Z_TB + 0.05)], 'tur1',
              bonec(Z_TB - 0.08, Z_TB + 0.06), caps=(False, False))
        stack(b, *c, [(TH, TH, Z_TT - 0.10), (TH + 0.03, TH + 0.03, Z_TT - 0.06), (TH + 0.03, TH + 0.03, Z_TT)], 'tur1', bonec(Z_TT - 0.12, Z_TT), caps=(False, False))
        boxs(b, *c, TH + 0.03, Z_TT - 0.01, Z_TT, 'tur1', BLACK, caps=(False, True))       # the top, seen only until the spirelet rises
        for ex, ey in CORNERS:                                  # bone corner posts on the lower tier
            stack(b, c[0] + ex * (TH - 0.015), c[1] + ey * (TH - 0.015), [(0.045, 0.045, 0.19), (0.03, 0.03, 0.26), (0.03, 0.03, Z_TB - 0.05)], 'tur1',
                  bonec(0.15, Z_TB), caps=(False, False))
        for a in range(4):
            if outward(a, sx, sy):
                lancet(b, a, 0, TH, 0.05, 0.27, 0.49, 'gA', 'tur1', 'fA', c)
                lancet(b, a, 0, TH, 0.055, 0.70, 0.97, 'gA', 'tur1', 'fA', c, BLACK_L)
                n = rad4(a)
                skull(b, V((c[0], c[1], Z_TB + 0.005)) + n * (TH + 0.035), 0.047, 'orn', a * pi / 2)
            else:
                lancet(b, a, 0, TH, 0.055, 0.70, 0.97, 'gAi', 'tur1', 'fAi', c, BLACK_L)
        spirelet(b, c, TH + 0.02, Z_TT, Z_TS, 'sp1', horns=True, gables=('gS', 'gSi'))

def build_chapel(b, a):
    """A chapel wing on face a: a gabled brick front between bone pilasters with black spikes, a red-tiled roof back
    to the second storey, a red gem roundel in the gable and a rib-cage relief (faces 2, 3) or a triple lancet (0, 1)."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, CF, 0)
    wall = brick(3.0 + a)
    fstack(b, a, 0, (CF + 0.03 + HS2) / 2, [((CF + 0.03 - HS2) / 2, CW + 0.03, 0.04), ((CF + 0.03 - HS2) / 2, CW + 0.03, 0.18)], 'chap', black, caps=(False, False))
    poly(b, [o + t * y + Z * z for y, z in ((-CW, 0.18), (CW, 0.18), (CW, Z_CE), (0, Z_CA), (-CW, Z_CE))], wall, 'chap', face=n)
    back = n * (HS2 - 0.02 - CF)
    poly(b, [o + back + t * y + Z * z for y, z in ((-CW, 0.18), (CW, 0.18), (CW, Z_CE), (0, Z_CA), (-CW, Z_CE))], BRICK_D, 'chap', face=-n)   # closed while the second storey is missing
    for s in (1, -1):
        A, B_ = o + t * s * CW + Z * 0.18, o + t * s * CW + Z * Z_CE
        poly(b, [A, B_, B_ + back, A + back], wall, 'chap', face=t * s)
        E, C = o + n * 0.02 + t * s * (CW + 0.035) + Z * (Z_CE - 0.04), o + n * 0.02 + Z * (Z_CA + 0.01)
        grid(b, lambda u, v: E.lerp(C, v) + back * u, 2, 3, tile, 'chap', face=t * s * 0.6 + Z)
        bar(b, E + n * 0.004, C + n * 0.004, 0.03, 0.028, 'chap', bonec(Z_CE - 0.1, Z_CA), n)
        fstack(b, a, s * (CW + 0.02), CF, [(0.045, 0.045, 0.18), (0.045, 0.045, Z_CE + 0.03), (0.055, 0.055, Z_CE + 0.05), (0.055, 0.055, Z_CE + 0.08)], 'chap',
               bonec(0.2, Z_CE + 0.1), caps=(False, True))
        q = fp(a, s * (CW + 0.02), CF, 0)
        spike(b, q.x, q.y, Z_CE + 0.08, 0.045, 0.34, 'chap', lambda co: mix(BLACK, BLACK_L, ss(Z_CE, Z_CE + 0.4, co.z)))
    spike(b, o.x - n.x * 0.02, o.y - n.y * 0.02, Z_CA - 0.03, 0.035, 0.26, 'chap', lambda co: mix(BLACK, BLACK_L, ss(Z_CA, Z_CA + 0.25, co.z)))
    roundel(b, a, CF, 1.385, 0.05, 'gA', 'chap')
    if a in (2, 3):
        ribcage(b, a, CF, 1.00, 0.62, 'orn')
    else:
        lancet(b, a, 0, CF, 0.05, 0.76, 1.24, 'gA', 'chap', 'fA', frame=BONE)
        for s in (1, -1):
            lancet(b, a, s * 0.135, CF, 0.04, 0.76, 1.10, 'gA', 'chap', 'fA', frame=BONE)

def build_porch(b, a):
    """A small gabled door porch on face a, in front of the chapel: brick gable, bone arch and coping, a plank door."""
    n, t = rad4(a), rad4(a + 1)
    o = fp(a, 0, PF, 0)
    zb, ze, za, aw, at_ = 0.04, 0.46, 0.70, 0.095, 0.44
    wall = brick(8.0 + a)
    shape = parch(aw, at_, 0.10, 3)
    top = lambda y: za - (za - ze) * abs(y) / PW
    spandrel(b, o, t, n, shape, top, wall, 'porch')
    back = n * (CF - PF)
    for s in (1, -1):
        poly(b, [o + t * s * aw + Z * zb, o + t * s * PW + Z * zb, o + t * s * PW + Z * ze, o + t * s * aw + Z * top(aw)], wall, 'porch', face=n)
        A, B_ = o + t * s * PW + Z * zb, o + t * s * PW + Z * ze
        poly(b, [A, B_, B_ + back, A + back], wall, 'porch', face=t * s)
        E, C = o + t * s * PW + Z * (ze - 0.01), o + Z * za
        poly(b, [E, C, C + back, E + back], tile, 'porch', face=t * s * 0.6 + Z)
        bar(b, E + n * 0.004, C + n * 0.004, 0.022, 0.018, 'porch', bonec(ze - 0.1, za), n)
    poly(b, [o + t * -aw + Z * zb, o + t * aw + Z * zb, o + t * aw + Z * 0.10, o + t * -aw + Z * 0.10], black, 'porch', face=n)        # the doorstep
    d = o + n * (CF + 0.004 - PF)
    poly(b, [d + t * y + Z * z for y, z in shape], [mix(WOOD_D, WOOD, ss(0.1, at_, z) * (0.5 + 0.5 * hsh(round(y * 40), 1.0))) for y, z in shape], 'porch', face=n)
    arch_tube(b, o + n * 0.002, t, parch(aw + 0.018, at_ + 0.03, 0.10, 3), (0.022, 0.02), 'porch',
              lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.2, 1.0, sin(th))), n, n=4)

def build_storey2(b):
    """The second storey: brick walls on a black band, a bone ledge, red lancets above the chapel roofs."""
    boxs(b, 0, 0, HS2, Z_T - 0.03, Z_L - 0.08, 'st2', brick(12.0), caps=(False, False))
    stack(b, 0, 0, [(HS2 + 0.015, HS2 + 0.015, Z_T - 0.02), (HS2 + 0.015, HS2 + 0.015, Z_T + 0.07), (HS2, HS2, Z_T + 0.09)], 'st2', black, caps=(False, False))
    stack(b, 0, 0, [(HS2, HS2, Z_L - 0.12), (HS2 + 0.07, HS2 + 0.07, Z_L - 0.06), (HS2 + 0.07, HS2 + 0.07, Z_L)], 'st2', bonec(Z_L - 0.14, Z_L), caps=(False, False))
    poly(b, [(-HS2 - 0.07, -HS2 - 0.07, Z_L), (HS2 + 0.07, -HS2 - 0.07, Z_L), (HS2 + 0.07, HS2 + 0.07, Z_L), (-HS2 - 0.07, HS2 + 0.07, Z_L)], black, 'st2', face=Z)
    for a in range(4):
        for s in (1, -1):
            lancet(b, a, s * 0.17, HS2, 0.04, 1.50, 1.78, 'gB', 'st2', 'fB')

def build_turrets2(b):
    """The four upper corner turrets: brick, two red lancets on each outward face, a bone cornice, a spirelet, and a
    corbel for the corner gargoyle."""
    for sx, sy in CORNERS:
        c = (sx * TC2, sy * TC2)
        boxs(b, *c, TH2, Z_T - 0.03, Z_L - 0.08, 'tur2', brick(14.0), caps=(False, False))
        stack(b, *c, [(TH2 + 0.015, TH2 + 0.015, Z_T - 0.02), (TH2 + 0.015, TH2 + 0.015, Z_T + 0.07), (TH2, TH2, Z_T + 0.09)], 'tur2', black, caps=(False, False))
        stack(b, *c, [(TH2, TH2, Z_L - 0.12), (TH2 + 0.03, TH2 + 0.03, Z_L - 0.07), (TH2 + 0.03, TH2 + 0.03, Z_L)], 'tur2', bonec(Z_L - 0.14, Z_L), caps=(False, False))
        boxs(b, *c, TH2 + 0.03, Z_L - 0.01, Z_L, 'tur2', BLACK, caps=(False, True))
        for a in range(4):
            if outward(a, sx, sy):
                for s in (1, -1):
                    lancet(b, a, s * 0.062, TH2, 0.034, 1.36, 1.70, 'gB', 'tur2', 'fB', c)
        stack(b, sx * 0.685, sy * 0.685, [(0.02, 0.02, 1.52), (0.075, 0.075, 1.63), (0.075, 0.075, 1.66)], 'tur2', black, caps=(False, True))
        spirelet(b, c, TH2 + 0.02, Z_L, Z_TS2, 'sp2')

def build_belfry(b):
    """The open belfry: a black base block, four brick piers with black feet and bone caps, a pale pointed arch on
    every side, a bone balustrade, the ceiling with the bell beam, a black cornice and bone horn brackets."""
    out, inn, aw = BP + BPH - 0.01, BP - BPH + 0.01, BP - BPH - 0.003
    wall = brick(16.0)
    stack(b, 0, 0, [(BF, BF, Z_L - 0.04), (BF, BF, Z_BF - 0.03), (BF - 0.03, BF - 0.03, Z_BF)], 'belfry', black, caps=(False, False))
    grid(b, lambda u, v: V((-BF + 0.03 + 2 * (BF - 0.03) * u, -BF + 0.03 + 2 * (BF - 0.03) * v, Z_BF)), 2, 2, black, 'belfry')
    for sx, sy in CORNERS:
        c = (sx * BP, sy * BP)
        boxs(b, *c, BPH, Z_BF, Z_EAV - 0.04, 'belfry', wall, caps=(False, False))
        boxs(b, *c, BPH + 0.014, Z_BF, Z_BF + 0.10, 'belfry', black)
        boxs(b, *c, BPH + 0.016, Z_SPR - 0.07, Z_SPR, 'belfry', bonec(Z_SPR - 0.1, Z_SPR + 0.03), caps=(True, True))
        d = V((sx, sy, 0))
        b.tube([d * 0.35 + Z * (Z_EAV - 0.14), d * 0.46 + Z * (Z_EAV - 0.10), d * 0.51 + Z * (Z_EAV - 0.02), d * 0.50 + Z * (Z_EAV + 0.10)],
               [0.04, 0.034, 0.022, 0.003], 'belfry', lambda t_, th, co: mix(BONE_D, BONE_L, 0.3 + 0.7 * t_), n=4, k=6, capk=0.3)
        flat(b)
    shape = parch(aw, Z_APX, Z_SPR - 0.04, 4)
    top = lambda y: Z_EAV - 0.04
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        of, ob = fp(a, 0, out, 0), fp(a, 0, inn, 0)
        spandrel(b, of, t, n, shape, top, wall, 'belfry')
        spandrel(b, ob, t, -n, shape, top, lambda co: BRICK_D, 'belfry')
        loft(b, [[of + t * y + Z * z for y, z in shape], [ob + t * y + Z * z for y, z in shape]], bonec(Z_SPR - 0.3, Z_APX + 0.2), 'belfry', closed=False,
             face=lambda c: (of + ob) / 2 + Z * Z_SPR - c)
        arch_tube(b, of + n * 0.008, t, parch(aw + 0.03, Z_APX + 0.05, Z_SPR - 0.04, 4), (0.04, 0.04), 'belfry',
                  lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.2, 1.0, sin(th))), n, n=4)
        bar(b, fp(a, -aw, out - 0.03, Z_BF + 0.25), fp(a, aw, out - 0.03, Z_BF + 0.25), 0.03, 0.022, 'belfry', BONE_L, Z)                 # the balustrade
        for k in range(4):
            fstack(b, a, (k - 1.5) * 0.115, out - 0.03, [(0.016, 0.016, Z_BF), (0.03, 0.03, Z_BF + 0.09), (0.014, 0.014, Z_BF + 0.23)], 'belfry',
                   bonec(Z_BF, Z_BF + 0.25), caps=(False, False))
    bar(b, (0, -BP, Z_PIV - 0.02), (0, BP, Z_PIV - 0.02), 0.045, 0.04, 'belfry', lambda co: mix(WOOD_D, WOOD, hsh(round(co.y * 12), 5.0)), Z)
    boxs(b, 0, 0, BP + BPH - 0.02, Z_EAV - 0.08, Z_EAV - 0.02, 'belfry', BRICK_D, caps=(True, False))
    stack(b, 0, 0, [(BP + BPH, BP + BPH, Z_EAV - 0.06), (BP + BPH + 0.05, BP + BPH + 0.05, Z_EAV), (BP + BPH + 0.05, BP + BPH + 0.05, Z_S0)], 'belfry', black, caps=(False, True))

def build_bell(b):
    """The bell (a lathe shape hanging from its pivot in the ceiling), its clapper and its red runes."""
    zt = Z_PIV - 0.10
    prof = [(0.03, 0.0), (0.13, -0.01), (0.19, -0.08), (0.215, -0.25), (0.23, -0.50), (0.27, -0.72), (0.34, -0.90), (0.44, -1.0), (0.44, -1.045),
            (0.39, -1.05), (0.30, -0.86), (0.20, -0.50), (0.16, -0.12), (0.03, -0.10)]
    k, kr = BELL_H / 1.05, BELL_R / 0.44
    lathe(b, [(r * kr, zt + z * k) for r, z in prof], 'bell',
          lambda t_, th, co: mix(mix(BRONZE_D, BRONZE, 0.35 + 0.65 * ss(-1.0, 1.0, cos(th - 1.0))), BRONZE_D, 0.6 * ss(0.56, 0.6, t_)), n=12)
    stack(b, 0, 0, [(0.035, 0.08, zt - 0.02), (0.035, 0.08, Z_PIV - 0.04)], 'bell', IRON_L)
    rod(b, (0, 0, zt - 0.08), (0, 0, zt - BELL_H * 0.93), 0.014, 'clapper', IRON_L, n=4)
    b.blob(V((0, 0, zt - BELL_H * 0.96)), Z * 0.045, 0.04, 0.04, 'clapper', IRON_L, up=X, n=5, k=3)
    for j in range(4):
        a = (j + 0.5) * pi / 2
        rd, tg = P(1, a, 0), P(1, a + pi / 2, 0)
        rune(b, rd * 0.120 + Z * (zt - 0.44 * k), tg, rd, 0.068, j + 1, 'bellr', 'bell')

def build_spire(b):
    """The spire: red tiles with flared eaves, black hips with spikes, a black gable with a red lancet on every side,
    a knopped black finial; and the four corner pinnacles."""
    z0, zm, rm = Z_S0, Z_S0 + 0.27, SR * 0.66
    half = lambda z: SR + (rm - SR) * (z - z0) / (zm - z0) if z < zm else rm * (Z_TIP - z) / (Z_TIP - zm)
    zs = [z0, zm, zm + (Z_TIP - zm) * 0.33, zm + (Z_TIP - zm) * 0.66, Z_TIP]
    stack(b, 0, 0, [(max(half(z), 0.004),) * 2 + (z,) for z in zs], 'spire', tile, caps=(False, False))
    blk = lambda co: mix(BLACK, BLACK_L, 0.3 + 0.5 * hsh(round(co.z * 20), 3.0))
    for sx, sy in CORNERS:
        p0, p1, p2 = V((sx * SR, sy * SR, z0)), V((sx * rm, sy * rm, zm)), V((0, 0, Z_TIP))
        b.tube([p0, p1, p2], [0.024, 0.02, 0.008], 'spire', BLACK_L, n=3, capk=0.2)
        flat(b)
        for f in (0.22, 0.5, 0.75):
            q = p1.lerp(p2, f)
            rod(b, q, q + V((sx * 0.055, sy * 0.055, 0.10)), 0.018, 'spire', BLACK_L, 0.002)
        c = (sx * (BP + BPH - 0.015), sy * (BP + BPH - 0.015))
        boxs(b, *c, 0.045, z0 - 0.01, z0 + 0.15, 'pinn', brick(18.0), caps=(False, False))
        stack(b, *c, [(0.045, 0.045, z0 + 0.13), (0.058, 0.058, z0 + 0.16), (0.058, 0.058, z0 + 0.20)], 'pinn', blk, caps=(False, True))
        spike(b, *c, z0 + 0.20, 0.045, 0.36, 'pinn', lambda co: mix(BLACK, BLACK_L, ss(z0 + 0.2, z0 + 0.6, co.z)))
    lo, hw, ge, ga = SR + 0.015, 0.10, 0.22, 0.40
    for a in range(4):
        n, t = rad4(a), rad4(a + 1)
        o = fp(a, 0, lo, 0)
        poly(b, [o + t * y + Z * (z0 + z) for y, z in ((-hw, 0), (hw, 0), (hw, ge), (0, ga), (-hw, ge))], blk, 'spire', face=n)
        back = n * -0.20
        for s in (1, -1):
            A, B_, C = o + t * s * hw + Z * z0, o + t * s * (hw + 0.012) + Z * (z0 + ge - 0.012), o + Z * (z0 + ga)
            poly(b, [A, B_ - t * s * 0.012 + Z * 0.012, B_ - t * s * 0.012 + Z * 0.012 + back, A + back], blk, 'spire', face=t * s)
            poly(b, [B_, C, C + back, B_ + back], tile, 'spire', face=t * s * 0.6 + Z)
        lancet(b, a, 0, lo, 0.045, z0 + 0.04, z0 + 0.30, 'gC', 'spire', 'fC', frame=BONE_D)
    stack(b, 0, 0, [(0.035, 0.035, Z_TIP - 0.10), (0.022, 0.022, Z_TIP - 0.01), (0.05, 0.05, Z_TIP + 0.03), (0.05, 0.05, Z_TIP + 0.07), (0.018, 0.018, Z_TIP + 0.11)],
          'spire', blk, caps=(False, False))
    spike(b, 0, 0, Z_TIP + 0.10, 0.022, 0.26, 'spire', lambda co: mix(BLACK, BLACK_L, ss(Z_TIP, Z_TIP + 0.4, co.z)), collar=False)

def sag(A, B_, s, k=7):
    return [A.lerp(B_, u / (k - 1)) - Z * (s * 4 * (u / (k - 1)) * (1 - u / (k - 1))) for u in range(k)]

def build_chains(b):
    """The chains: one sagging from every lower turret to the chapel pilaster next to it, one hanging from every horn
    bracket of the belfry."""
    for i in range(8):
        A, B_ = chain_ends(i)
        chain(b, sag(A, B_, 0.10), 'ch%d' % i)
    for i in range(4):
        p = bchain_top(i)
        chain(b, [p, p - Z * 0.46], 'bc%d' % i)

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
    cnt = lambda name, n0=[0]: (print('UNIT part %-9s %5d' % (name, len(b.bm.verts) - n0[0]), flush=True), n0.__setitem__(0, len(b.bm.verts)))
    cnt('slab')
    build_outer(b); cnt('outer')
    build_turrets1(b); cnt('turrets1')
    for a in range(4):
        build_chapel(b, a)
    cnt('chapels')
    for a in range(4):
        build_porch(b, a)
    cnt('porches')
    build_storey2(b); cnt('storey2')
    build_turrets2(b); cnt('turrets2')
    build_belfry(b); cnt('belfry')
    build_bell(b); cnt('bell')
    build_spire(b); cnt('spire')
    for i in range(8):
        gargoyle(b, i)
    cnt('gargoyles')
    build_chains(b); cnt('chains')
    print('UNIT overhang before clamping %.3f, building x %.3f..%.3f y %.3f..%.3f top %.3f' % (over[0], *ext), flush=True)

# ------------------------------------------------------------------ clips
GARGS = ['g%d' % i for i in range(8)]
CH = ['ch%d' % i for i in range(8)]
BC = ['bc%d' % i for i in range(4)]
LIGHTS = ['gA', 'gAi', 'gB', 'gC', 'gS', 'gSi', 'fA', 'fAi', 'fB', 'fC', 'bellr']
TURNED = CH + BC + ['bell', 'clapper']
SCALED = ['outer', 'tur1', 'sp1', 'chap', 'porch', 'st2', 'tur2', 'sp2', 'belfry', 'bell', 'spire', 'pinn', 'orn'] + LIGHTS + GARGS + CH + BC
RZ3 = Matrix.Rotation(YAW, 3, 'Z')

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def chain_axis(i):
    A, B_ = chain_ends(i)
    return RZ3 @ (B_ - A).normalized()

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['bell'] = (turned(Ry(6.0 * D * sin(w))),)                          # the bell swings through the +X and -X arches
    fk['clapper'] = (turned(Ry(5 * D * sin(w - 1.3))),)
    for i in range(8):                                                    # the sagging chains swing about the line through their ends
        fk['ch%d' % i] = (Matrix.Rotation(9 * D * sin(w + 1.9 * i), 4, chain_axis(i)),)
    for i, (sx, sy) in enumerate(CORNERS):
        fk['bc%d' % i] = (turned(Rx(5 * D * sin(w + 1.7 * i)) @ Ry(2.5 * D * sin(2 * w + i)), atan2(sy, sx)),)
    k = 1 - 0.008 * (1 - cos(w)) * (0.75 + 0.25 * cos(3 * w))             # the glow flickers: the hot cores sink into the panes
    for n in ('fA', 'fB', 'fC'):
        sc[n] = (k, 1.0, k)
    sc['fAi'] = (2 - k, 1.0, 2 - k)
    for i in range(8):                                                    # the gargoyles breathe
        g = 0.03 * sin(w + 1.6 * i)
        sc['g%d' % i] = (1 + g, 1 + 0.6 * g, 1 + g)
    return fk, planted, sc

CONSTRUCT = 72
FLAT = 0.008
SUNK = dict(gS=0.92, gSi=1.08, gA=0.92, gAi=1.08, gB=0.92, gC=0.80, fA=0.92, fAi=1.08, fB=0.92, fC=0.80, bellr=0.8, orn=0.9)

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    part = lambda n, t0, dur: sc.__setitem__(n, OFF if f < t0 else uni(grow(f, t0, dur)))
    rise = lambda n, t0, dur: sc.__setitem__(n, (1.0, FLAT if f < t0 else curve([(t0, FLAT, 's'), (t0 + dur - 2, 1.03, 'o'), (t0 + dur, 1.0, 's')], f), 1.0))
    def emerge(n, t0, dur):                                               # out of the wall it was sunk into
        k = SUNK[n] if f < t0 else curve([(t0, SUNK[n], 's'), (t0 + dur, 1.0, 's')], f)
        sc[n] = (k, 1.0, k)
    rise('outer', 0, 10)
    rise('tur1', 8, 10)
    rise('chap', 16, 10)
    rise('porch', 20, 8)
    rise('st2', 24, 11)
    rise('tur2', 30, 11)
    rise('belfry', 38, 10)
    part('bell', 46, 8)
    rise('sp1', 48, 8)
    rise('sp2', 50, 8)
    rise('spire', 52, 9)
    rise('pinn', 56, 6)
    emerge('orn', 54, 6)
    for i in range(8):
        part('g%d' % i, 55 + i, 7)
        part('ch%d' % i, 57 + i, 6)
    for i in range(4):
        part('bc%d' % i, 60 + i, 6)
    for n, t0 in (('gA', 61), ('gAi', 61), ('gS', 62), ('gSi', 62), ('gB', 63), ('gC', 65), ('bellr', 65), ('fA', 66), ('fAi', 66), ('fB', 67), ('fC', 67)):   # the lights last
        emerge(n, t0, 5)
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


NOTE = ('The walls are dark red-brown brick, the bases, hips, spikes and finials are near-black stone, the roofs are dark red scale tiles: all of '
        'it must stay dark, as dark as in the illustration. Only the bone-coloured trim, arches, skulls, ribs and balustrade are light. The glowing '
        'red windows, roundels and runes stay exactly as rendered: keep their shapes, paint nothing over them and no red light on the walls around '
        'them. Keep every turret, spirelet, gable, pier, arch, gargoyle, chain, spike and the bell where the render shows it; the belfry stays open, '
        'the grey background shows through its arches beside the bell. Add no parts, no ground, no banners on poles, no light halos. ')

TOP_NOTE = ('Seen from above the building stands turned on a square slab: paint the base, the terrace, every roof and every spirelet right up to '
            'their edges, dark. ')

UNIT = dict(
    slug='blood_belfry',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blood_belfry_idle.png',
    describe='a square, stepped, pyramid-like gothic bell-tower cathedral of a vampire coven in dark red brick with pale bone trim on near-black stone bases: a low outer storey with a square turret at each corner (red glowing lancet windows, skulls on a bone band, a steep dark red scale-tiled spirelet with black hips, black spikes, bone horn tips and small black gables), black iron railings on the walls between them, and on every face a tall gabled chapel front between bone pilasters with black spikes, with a red gem roundel in its gable, a bone rib-cage relief or a red triple lancet window, and a small gabled porch with a bone arch and a brown plank door; behind and above it a narrower second brick storey with its own four corner turrets and red-tiled spirelets, a bone ledge with crouching grey stone gargoyles, and black iron chains sagging from the turrets; on top an open belfry of four red-brick piers with pale bone arches and a bone balustrade, a large dark bronze bell with glowing red runes inside, bone horn brackets with hanging chains, corner pinnacles and a steep dark red scale-tiled spire with black hips, red glowing gable windows and a black finial',
    paint_style='hand-painted dark gothic fantasy look: dark red-brown brick courses with deep dark joints and slightly lighter worn edges, near-black stone plinths and bands, dark red fish-scale roof tiles with black hip ribs and black iron spikes, ivory bone trim, arches, skulls and ribs with brown shading, grey carved stone gargoyles, black wrought iron chains and railings, a dark bronze bell, brown plank doors, red glowing glass. Strong contrast between the dark brick and the pale bone. Matte, no moss, no snow, no bright colours besides the red glow.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
