"""Catacomb Shaft (Nocturne Coven, footprint 3 x 3 cells = 3 x 3 m): a square gabled mausoleum of large near-black
mossy stone blocks over a shaft into the catacombs. Four corner piers with stone caps and black spiked pinnacles, a
slate roof of big slabs with iron ridge spikes and a bat on the rear end of the ridge, a blind arcade under each side
eave. The front (+X) has a bone-coloured carved pediment (scroll ribs, a big skull over crossed bones, a winged skull
on the apex) over a heavy round arch of voussoirs with red runes and a skull keystone, bone columns at the jambs, two
small skeletons clinging beside the arch, a half-open plank door with iron bands and a deep red-lit interior. Three
wide steps between low sloped cheek walls lead up to it; iron lanterns and dark red banners hang on the front piers, a
banner on each side wall.
Run: ../../kit/unit.sh buildings/catacomb_shaft stills clip=Idle clip=Construct

Axes: door +X; the game camera sees the +X front and the -Y flank, as the artwork does. The house fills the rear 1.98 m
of the footprint, the steps and cheek walls the front 1.02 m, the piers' bases and the cheeks touch the square's edges.
Both flanks are alike, so the side paint view is mirrored. No weapon, so no fx_muzzle.
Glow materials are constant: the doorway's light grows out of the depth of a dark tunnel, the runes slide out of the
voussoirs. Idle: the light in the doorway pulses, lanterns sway, banners stir, the door moves a little, the bat and
the winged skull shift their wings. Construct: steps, cheek walls, walls and piers in courses, roof, pier caps,
pediment, ornaments, lanterns and banners, the door, and last the light and the runes."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor

# ------------------------------------------------------------------ colours and materials
STONE = L(0.19, 0.20, 0.235); STONE_D = L(0.095, 0.10, 0.12); STONE_L = L(0.29, 0.30, 0.34); JOINT = L(0.03, 0.03, 0.04)
SLATE = L(0.16, 0.17, 0.21); SLATE_L = L(0.25, 0.26, 0.31); SLATE_D = L(0.085, 0.09, 0.115)
MOSS = L(0.24, 0.29, 0.10); MOSS_D = L(0.14, 0.18, 0.07)
BONE = L(0.80, 0.74, 0.60); BONE_D = L(0.52, 0.46, 0.36); BONE_L = L(0.90, 0.86, 0.74); BONE_S = L(0.30, 0.25, 0.20)
IRON = L(0.06, 0.06, 0.075); IRON_L = L(0.17, 0.17, 0.20)
WOOD = L(0.30, 0.13, 0.10); WOOD_D = L(0.16, 0.06, 0.05)
BANNER = L(0.36, 0.07, 0.10); BANNER_D = L(0.20, 0.035, 0.06)
GLASS = L(0.42, 0.43, 0.46)
BLACK = L(0.02, 0.02, 0.025)
G_DARK = L(0.34, 0.025, 0.025); G_RED = L(0.85, 0.09, 0.06); G_HOT = L(1.0, 0.36, 0.13); G_CORE = L(1.0, 0.62, 0.30)
ROCK, GLOW, DARK, WOODM = range(4)
MATS = [
    dict(name='Stone', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.9, rough=0.5, coat=0.0, paint=False),     # tones from vertex colours
    dict(name='Dark', rough=0.9, coat=0.0, paint=False),               # slab, unlit tunnel, backing of the runes
    dict(name='Wood', rough=0.85, coat=0.0, paint=False),              # the door leaf stands oblique to every paint view
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
OFF = (0.002, 0.002, 0.002)

def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def stone(seed=0.0, moss=1.0, lo=STONE_D, hi=STONE):
    """Near-black stone, block by block (called with a block's centre), mossy low down and here and there."""
    def f(co):
        k = hsh(co.x * 17.1, co.y * 13.7, co.z * 11.3, seed)
        c = mix(lo, hi, k)
        if k > 0.86:
            c = mix(c, STONE_L, 0.5)
        m = hsh(co.x * 5.3, co.y * 7.9, co.z * 3.1, seed + 4.0)
        if m > 1.0 - 0.30 * moss * (1.35 - 0.5 * min(co.z, 2.0)):
            c = mix(c, MOSS if m > 0.93 else MOSS_D, 0.42)
        return c
    return f

def slate(co):
    k = hsh(co.x * 9.1, co.y * 7.7, 3.0)
    c = mix(mix(SLATE_D, SLATE, 0.2 + 0.8 * k), SLATE_L, 0.5 * ss(0.75, 1.0, k))
    m = hsh(co.x * 4.3, co.y * 5.1, 8.0)
    return mix(c, MOSS_D, 0.4) if m > 0.80 else c

def bonec(z0, z1):
    return lambda co: mix(BONE_D, BONE, ss(z0, z1, co.z))

def tbone(t, th, co):
    return mix(BONE_D, BONE_L, 0.5 + 0.5 * cos(th + 2.4))

# ------------------------------------------------------------------ dimensions (metres)
H = 1.5
Z_SLAB = 0.04
XB, XF, WY = -1.33, 0.30, 1.32     # backing planes of the rear wall, the front wall and the side walls (blocks stand 0.03 proud)
BD = 0.03                          # how far the blocks stand out of their joints
PX = (-1.27, 0.25); PY = 1.27      # pier centres
PH = 0.16                          # half width of a pier's core (0.19 with its blocks); the base reaches 0.23
PIERS = [(PX[0], -PY), (PX[0], PY), (PX[1], -PY), (PX[1], PY)]      # 0, 1 rear; 2, 3 front
Z_PL = 0.30                        # top of the base course
Z_BAND0, Z_BAND1 = 0.84, 0.94      # the piers' pale band
Z_EAVE, Z_RIDGE, RY = 2.04, 2.70, 1.40
KR = (Z_RIDGE - Z_EAVE) / RY
Z_ARC = 1.72                       # foot of the blind arcade
Z_CAP = 2.44                       # top of the pier caps
Z_TIP = 3.06                       # tip of the pinnacles
RK0, RK1, RKY = 2.30, 2.92, 1.08   # the pediment's rake: height at the piers and at the apex, half width
Z_SILL = 0.48                      # the landing and the door's sill
DW, ZS = 0.47, 1.20                # doorway: half width, height of the arch's springing
RO = 0.70                          # outer radius of the voussoirs
XD = -0.95                         # depth of the tunnel
LEAF_A = 58 * D                    # how far the door stands open
HINGE = (XF - 0.12, -(DW - 0.01))      # on the -Y jamb: hinged on +Y the leaf would hide the whole lit inside from the game camera
STEPS = [(XF, 0.66, 0.48), (0.66, 0.94, 0.36), (0.94, 1.22, 0.24), (1.22, 1.50, 0.12)]   # x0, x1, top
SW = 1.12                          # half width of the steps; the cheek walls fill the rest
BAT_X = -1.085                     # far enough forward that the wing tips stay inside the footprint (x >= -1.50) in every frame
CAM_A = -60 * D                    # the game camera's direction about Z: the bat spreads its wings across it

def roof_z(y): return Z_EAVE + (RY - abs(y)) * KR
def rake_z(y): return RK0 + (RK1 - RK0) * (1 - abs(y) / RKY)
def arc_z(y): return 2.02 + 0.20 * cos(pi / 2 * min(1.0, abs(y) / RKY))

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('steps', (0.9, 0, 0.02), (0.9, 0, 0.22), 'root')
bone('cheeks', (0.9, 0, 0.02), (0.9, 0, 0.22), 'root')
bone('walls', (-0.5, 0, 0.02), (-0.5, 0, 0.22), 'root')
bone('arcade', (-0.5, 0, Z_ARC - 0.02), (-0.5, 0, Z_ARC + 0.18), 'root')
bone('front', (XF - 0.1, 0, 0.02), (XF - 0.1, 0, 0.22), 'root')
for i, (x, y) in enumerate(PIERS):
    bone('pier%d' % i, (x, y, 0.02), (x, y, 0.22), 'root')
    bone('cap%d' % i, (x, y, Z_EAVE - 0.05), (x, y, Z_EAVE + 0.15), 'root')
bone('roof', (-0.5, 0, Z_EAVE - 0.05), (-0.5, 0, Z_EAVE + 0.15), 'root')
bone('crest', (-0.5, 0, Z_RIDGE - 0.03), (-0.5, 0, Z_RIDGE + 0.17), 'root')
bone('bat', (BAT_X, 0, Z_RIDGE), (BAT_X, 0, Z_RIDGE + 0.1), 'root')
_bt = Rz(CAM_A) @ Y
for n_, s in (('batL', 1), ('batR', -1)):
    bone(n_, tuple(V((BAT_X, 0, Z_RIDGE + 0.27)) + _bt * 0.03 * s), tuple(V((BAT_X, 0, Z_RIDGE + 0.27)) + _bt * 0.13 * s), 'bat')
bone('ped', (XF, 0, Z_EAVE - 0.04), (XF, 0, Z_EAVE + 0.16), 'root')
bone('sk', (XF + 0.03, 0, 2.48), (XF + 0.03, 0, 2.58), 'root')
bone('ws', (XF + 0.03, 0, RK1), (XF + 0.03, 0, RK1 + 0.1), 'root')
for n_, s in (('wsL', 1), ('wsR', -1)):
    bone(n_, (XF + 0.06, s * 0.08, RK1 + 0.10), (XF + 0.06, s * 0.18, RK1 + 0.10), 'ws')
bone('key', (XF + 0.04, 0, ZS + 0.60), (XF + 0.04, 0, ZS + 0.70), 'root')
bone('cols', (XF + 0.10, 0, Z_SILL), (XF + 0.10, 0, Z_SILL + 0.2), 'root')
for i, s in enumerate((-1, 1)):
    bone('skel%d' % i, (XF + 0.0, s * 0.89, 1.70), (XF + 0.0, s * 0.89, 1.80), 'root')
    bone('lan%d' % i, (0.66, s * 1.10, 2.22), (0.66, s * 1.10, 2.32), 'root')
BANS = [(V((PX[1] + 0.215, -PY, 1.62)), X, 0.25, 0.62), (V((PX[1] + 0.215, PY, 1.62)), X, 0.25, 0.62),
        (V((-0.51, -WY - 0.055, 1.64)), -Y, 0.36, 0.86), (V((-0.51, WY + 0.055, 1.64)), Y, 0.36, 0.86)]   # rod centre, facing, width, length
for i, (o, n, w, h) in enumerate(BANS):
    bone('ban%d' % i, tuple(o), tuple(o + Z * 0.1), 'root')
bone('leaf', (HINGE[0], HINGE[1], Z_SILL), (HINGE[0], HINGE[1], Z_SILL + 0.2), 'root')
bone('door', (XD, 0, 0.60), (XD, 0, 0.70), 'root')
bone('core', (XD, 0, 0.80), (XD, 0, 0.90), 'door')
bone('runes', (XF + 0.02, 0, ZS), (XF + 0.12, 0, ZS), 'root')        # along +X: its length scale slides the runes into the voussoirs

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m (rotations and translations only)."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

# The kit recalculates every face's direction after the build, which is a coin toss for a lone polygon or an open
# sheet. Faces wound on purpose here (poly, loft and pillow with `face`) are kept out of that pass.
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
    n = newell(pts).normalized()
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
    """A hard-edged pile of rectangular tiers [(half x, half y, z), ...] about the vertical through (cx, cy)."""
    rings = [[V((cx + sx * hx, cy + sy * hy, z)) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for hx, hy, z in tiers]
    loft(b, rings, color, bone_, mat, face=lambda c: V((c.x - cx, c.y - cy, 0)))
    if caps[0]:
        poly(b, rings[0], color, bone_, mat, face=-Z)
    if caps[1] and min(tiers[-1][:2]) > 0.006:
        poly(b, rings[-1], color, bone_, mat, face=Z)

def block(b, p0, p1, bone_, color, mat=ROCK, caps=(True, True)):
    """An axis-aligned box between the corners p0 and p1."""
    stack(b, (p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, [(abs(p1[0] - p0[0]) / 2, abs(p1[1] - p0[1]) / 2, z) for z in (p0[2], p1[2])], bone_, color, mat, caps)

def grid(b, at, nu, nv, color, bone_, mat=ROCK, face=Z):
    """A flat-shaded sheet of nu x nv quads through at(u, v), u and v in 0..1, facing `face`."""
    loft(b, [[at(j / nu, i / nv) for j in range(nu + 1)] for i in range(nv + 1)], color, bone_, mat, closed=False, face=lambda c: face)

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

def rod(b, pts, r, bone_, color, n=4, mat=ROCK, r1=None):
    """A thin flat-shaded spar through pts."""
    k = len(pts)
    b.tube([V(p) for p in pts], [r + ((r1 if r1 is not None else r) - r) * i / (k - 1) for i in range(k)], bone_, color, n=n, mat=mat, capk=0.3)
    flat(b)

def spike(b, p, d, r, bone_, c0=IRON, c1=IRON_L):
    """A four-sided spike from p along d (its length)."""
    p, d = V(p), V(d)
    b.tube([p, p + d * 0.25, p + d], [r, r * 0.85, 0.002], bone_, lambda t, th, co: mix(c0, c1, 0.5 + 0.5 * cos(th + 2.4)), n=4, capk=0.2)
    flat(b)

def pillow(b, o, t, u, n, w, h, d, ch, color, bone_, mat=ROCK, dark=0.35):
    """A stone standing d proud of a wall: centre o on the wall, half width w along t, half height h along u, normal n,
    its face chamfered by ch. Five faces, eight vertices. dark: how dark its foot is against its face."""
    o, t, u, n = V(o), V(t), V(u), V(n)
    sg = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    if t.cross(u).dot(n) < 0:
        sg = sg[::-1]
    c = color if isinstance(color, tuple) else color(o)
    cb = mix(JOINT, c, dark)
    b.charts.append([2 * w, 2 * h, []])
    B = [b.vert(o + t * (sx * w) + u * (sy * h), cb, bone_, 0.0) for sx, sy in sg]
    T = [b.vert(o + t * (sx * (w - ch)) + u * (sy * (h - ch)) + n * d, c, bone_, 0.0) for sx, sy in sg]
    ub = [(w + sx * w, h + sy * h) for sx, sy in sg]
    ut = [(w + sx * (w - ch), h + sy * (h - ch)) for sx, sy in sg]
    b.face(T, ut, mat, ut)
    for i in range(4):
        j = (i + 1) % 4
        uv = (ub[i], ub[j], ut[j], ut[i])
        b.face((B[i], B[j], T[j], T[i]), uv, mat, uv)
    flat(b)
    WOUND.update(b.charts[-1][2])

def blocks(b, o, t, n, a0, a1, z0, z1, rows, bw, bone_, color, lim=None, d=BD, g=0.007):
    """Courses of stone blocks on the wall plane through o with the horizontal direction t and the normal n: from a0 to a1
    along t and z0 to z1, `rows` courses of blocks about bw long in running bond. lim(zb, zt) -> (a0, a1) or None narrows a course."""
    o, t, n = V(o), V(t), V(n)
    hh = (z1 - z0) / rows
    for i in range(rows):
        zb, zt = z0 + i * hh, z0 + (i + 1) * hh
        r = lim(zb, zt) if lim else (a0, a1)
        if r is None or r[1] - r[0] < 0.06:
            continue
        cuts = [r[0]]
        x = a0 + (bw * (0.5 + 0.13 * hsh(i, a0, z0)) if i % 2 else 0.0)
        while x < r[1] - 0.09:
            if x > r[0] + 0.09:
                cuts.append(x)
            x += bw * (0.88 + 0.24 * hsh(i, x, z0))
        cuts.append(r[1])
        for c0, c1 in zip(cuts, cuts[1:]):
            pillow(b, o + t * ((c0 + c1) / 2) + Z * ((zb + zt) / 2), t, Z, n, (c1 - c0) / 2 - g, hh / 2 - g, d, 0.02, color, bone_)

def parch(w, zt, z0, k=5):
    """A pointed arch in (y, z): up the side at +w from z0, two arcs that meet in a point at zt, down the side at -w."""
    zs = zt - 1.45 * w
    right = [(-w + 2 * w * cos(60 * D * i / k), zs + (zt - zs) * sin(60 * D * i / k) / sin(60 * D)) for i in range(k + 1)]
    return [(w, z0)] + right + [(-y, z) for y, z in reversed(right[:-1])] + [(-w, z0)]

def rarch(w, zs, z0, k=10):
    """A round arch in (y, z): up the jamb at +w from z0, a half circle about (0, zs), down the jamb at -w."""
    return [(w, z0)] + [(w * cos(pi * i / k), zs + w * sin(pi * i / k)) for i in range(k + 1)] + [(-w, z0)]

def arch_tube(b, org, across, shape, radii, bone_, color, up, mat=ROCK, e=5, n=4):
    """A bar bent along the (y, z) points of `shape`, standing at org in the plane of `across` and Z; `up` is the plane's normal."""
    b.tube([V(org) + V(across) * y + Z * z for y, z in shape], [radii] * len(shape), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)
    flat(b)

def fan(b, pts, c0, c1, bone_, n, mat=ROCK):
    """A membrane as a fan of triangles from pts[0] through the scalloped edge pts[1:], seen from both sides."""
    pts = [V(p) for p in pts]
    o = V(n).normalized() * 0.004
    for p, q in zip(pts[1:], pts[2:]):
        poly(b, [pts[0] + o, p + o, q + o], [c0, c1, c1], bone_, mat, face=n)
        poly(b, [pts[0] - o, p - o, q - o], [c0, c1, c1], bone_, mat, face=-V(n))

def femur(b, p0, p1, r, bone_, n=6):
    """A long bone with knobbed ends."""
    p0, p1 = V(p0), V(p1)
    ts = (0.0, 0.06, 0.15, 0.85, 0.94, 1.0)
    rs = (r * 1.3, r * 1.6, r * 0.9, r * 0.9, r * 1.6, r * 1.3)
    b.tube([p0.lerp(p1, t) for t in ts], rs, bone_, tbone, n=n, capk=0.5)

def skull(b, c, r, bone_, m=I4, jaw=True, fine=True):
    """A skull of radius r at c, facing +X turned by m: cranium, brow, cheekbones, dark eye sockets and nose, upper jaw
    with a row of teeth, lower jaw."""
    col = lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.6, 0.8, sin(th)) * (0.6 + 0.4 * t))
    with moved(b, Matrix.Translation(V(c)) @ m):
        b.blob(V((-0.12 * r, 0, 0.15 * r)), V((r * 1.05, 0, 0)), r * 0.92, r * 0.95, bone_, col, up=Z, n=10 if fine else 8, k=7 if fine else 5)
        block(b, (0.20 * r, -0.50 * r, -0.66 * r), (0.90 * r, 0.50 * r, -0.20 * r), bone_, lambda co: mix(BONE_D, BONE, ss(-0.7 * r, -0.2 * r, co.z)))   # upper jaw
        for s in (1, -1):
            sock = [(0.905 * r, s * 0.40 * r + dy * r, 0.10 * r + dz * r) for dy, dz in ((-0.21, -0.17), (0.20, -0.20), (0.27, 0.06), (0.10, 0.22), (-0.20, 0.18))]
            poly(b, sock, BLACK, bone_, face=X)
            if fine:                                                   # cheekbone under the socket and brow over it, standing proud
                rod(b, [(0.72 * r, s * 0.80 * r, -0.10 * r), (0.93 * r, s * 0.42 * r, -0.19 * r), (0.95 * r, s * 0.12 * r, -0.12 * r)], 0.10 * r, bone_, BONE)
                rod(b, [(0.70 * r, s * 0.82 * r, 0.30 * r), (0.96 * r, s * 0.42 * r, 0.42 * r), (1.0 * r, s * 0.04 * r, 0.30 * r)], 0.11 * r, bone_, BONE_L)
        poly(b, [(0.99 * r, -0.10 * r, -0.30 * r), (0.99 * r, 0.10 * r, -0.30 * r), (1.01 * r, 0, -0.06 * r)], BLACK, bone_, face=X)
        if fine:
            for j in range(6):                                         # teeth
                y = (-0.40 + 0.16 * j) * r
                block(b, (0.86 * r, y + 0.015 * r, -0.80 * r), (0.93 * r, y + 0.145 * r, -0.60 * r), bone_, BONE_L, caps=(True, False))
        if jaw:
            stack(b, 0.50 * r, 0, [(0.30 * r, 0.34 * r, -1.12 * r), (0.40 * r, 0.44 * r, -0.98 * r), (0.40 * r, 0.46 * r, -0.84 * r)], bone_, BONE_D)

def wing(b, root, t, n, sz, bone_, c0, c1, rc):
    """A scalloped bat wing in the plane of t (outward) and Z from `root`, sz long, with its arm and three fingers."""
    root, t = V(root), V(t)
    at = lambda y, z: root + t * (y * sz) + Z * (z * sz)
    tip, w0, w1, w2 = at(1.0, 0.42), at(0.80, -0.16), at(0.52, -0.30), at(0.24, -0.30)
    el = at(0.42, 0.52)
    edge = [el, tip, at(0.84, 0.06), w0, at(0.62, -0.10), w1, at(0.36, -0.14), w2, at(0.10, -0.16)]
    fan(b, [at(0.0, 0.0)] + edge, c0, c1, bone_, n)
    rod(b, [at(0.0, 0.0), el, tip], 0.035 * sz, bone_, rc, r1=0.012 * sz)
    for w in (w0, w1, w2):
        rod(b, [el, w], 0.02 * sz, bone_, rc, r1=0.006 * sz, n=3)

# ------------------------------------------------------------------ model
def build_steps(b):
    """The landing and three steps of big slabs."""
    col = stone(seed=1.0, moss=1.3, hi=mix(STONE, STONE_L, 0.25))
    prev = Z_SLAB
    for i, (x0, x1, zt) in enumerate(STEPS):
        block(b, (XF - 0.02, -SW, Z_SLAB), (x1 - 0.025, SW, zt - 0.03), 'steps', STONE_D, caps=(False, True))
        k = 5 if i % 2 else 6
        off = [-SW] + [-SW + 2 * SW * (j + (0.12 * hsh(i, j) - 0.06)) / k for j in range(1, k)] + [SW]
        for y0, y1 in zip(off, off[1:]):
            rows = 2 if i == 0 else 1
            for r in range(rows):
                xa, xb = x0 + (x1 - x0) * r / rows, x0 + (x1 - x0) * (r + 1) / rows
                yy0, yy1 = (y0, y1) if r == 0 else (max(-SW, y0 - 0.17), min(SW, y1 - 0.17) if y1 < SW else SW)
                pillow(b, ((xa + xb) / 2, (yy0 + yy1) / 2, zt - 0.03), X, Y, Z, (xb - xa) / 2 - 0.006, (yy1 - yy0) / 2 - 0.007, 0.03, 0.02, col, 'steps')
            zb = STEPS[i + 1][2] if i < 3 else Z_SLAB
            pillow(b, (x1 - 0.025, (y0 + y1) / 2, (zb + zt - 0.03) / 2), Y, Z, X, (y1 - y0) / 2 - 0.007, (zt - 0.03 - zb) / 2 + 0.004, 0.025, 0.015, col, 'steps')

def build_cheeks(b):
    """The low sloped cheek walls beside the steps, each ending in a block."""
    col = stone(seed=2.0, moss=1.4)
    x0, x1, x2, zh, zl = 0.44, 1.20, 1.47, 0.80, 0.34
    for s in (1, -1):
        ya, yb = s * SW, s * (H - 0.03)
        prof = [(x0, Z_SLAB), (x2, Z_SLAB), (x2, zl), (x1, zl), (x0, zh)]
        loft(b, [[(x, y, z) for x, z in prof] for y in (ya, yb)], STONE_D, 'cheeks', face=lambda c: V((0, 0, 1)) if c.z > 0.3 else V((c.x - 0.9, 0, -1)))
        poly(b, [(x, ya, z) for x, z in prof], STONE_D, 'cheeks', face=-Y * s)
        poly(b, [(x, yb, z) for x, z in prof], STONE_D, 'cheeks', face=Y * s)
        zat = lambda x: zh + (zl - zh) * min(1.0, (x - x0) / (x1 - x0))
        for side, y, n in ((0, yb, Y * s), (1, ya, -Y * s)):               # blocks on both faces, cut to the slope
            for r in range(4):
                zb, zt = Z_SLAB + 0.19 * r, Z_SLAB + 0.19 * (r + 1)
                xe = x2 if zt <= zl + 0.02 else x0 + (x1 - x0) * (zh - (zb + zt) / 2 - 0.02) / (zh - zl)
                if xe - x0 < 0.12:
                    continue
                k = max(1, round((xe - x0) / 0.36))
                for j in range(k):
                    xa, xb = x0 + (xe - x0) * j / k, x0 + (xe - x0) * (j + 1) / k
                    ztop = min(zt, zat(xb) - 0.02) if zt > zl + 0.02 else zt
                    if ztop - zb < 0.06:
                        continue
                    pillow(b, ((xa + xb) / 2, y, (zb + ztop) / 2), X, Z, n, (xb - xa) / 2 - 0.007, (ztop - zb) / 2 - 0.007, 0.03, 0.02, col, 'cheeks')
        pillow(b, (x2, (ya + yb) / 2, (Z_SLAB + zl) / 2), Y, Z, X, abs(yb - ya) / 2 - 0.007, (zl - Z_SLAB) / 2 - 0.007, 0.03, 0.02, col, 'cheeks')
        # the coping: three sloping slabs and the flat end stone
        up = V((zh - zl, 0, x1 - x0)).normalized()
        for j in range(3):
            pa = V((x0 + (x1 - x0) * j / 3 + 0.008, (ya + yb) / 2, zat(x0 + (x1 - x0) * j / 3)))
            pb = V((x0 + (x1 - x0) * (j + 1) / 3 - 0.008, (ya + yb) / 2, zat(x0 + (x1 - x0) * (j + 1) / 3)))
            bar(b, pa + up * 0.02, pb + up * 0.02, 0.195, 0.035, 'cheeks', col((pa + pb) / 2), up)
        block(b, (x1 + 0.005, s * (SW - 0.02), zl - 0.01), (H, s * H, zl + 0.07), 'cheeks', col(V((x2, ya, zl))))

def build_piers(b):
    """Four corner piers: a stepped base, blocks in courses on the two outer faces, a pale band."""
    for i, (x, y) in enumerate(PIERS):
        bn = 'pier%d' % i
        col = stone(seed=3.0 + i)
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        stack(b, x, y, [(0.23, 0.23, Z_SLAB), (0.23, 0.23, 0.20), (0.205, 0.205, 0.22), (0.205, 0.205, Z_PL - 0.02), (0.19, 0.19, Z_PL)], bn,
              lambda co: mix(STONE_D, STONE, 0.3 + 0.4 * ss(0.0, 0.3, co.z)), caps=(False, False))
        stack(b, x, y, [(PH, PH, Z_PL), (PH, PH, Z_EAVE)], bn, mix(JOINT, STONE_D, 0.6), caps=(False, True))
        stack(b, x, y, [(0.20, 0.20, Z_BAND0), (0.215, 0.215, Z_BAND0 + 0.02), (0.215, 0.215, Z_BAND1 - 0.02), (0.20, 0.20, Z_BAND1)], bn,
              mix(BONE_D, STONE_L, 0.45) if x > 0 else STONE_L, caps=(True, True))
        faces = [(X * sx, Y), (Y * sy, X), (-X * sx, Y), (-Y * sy, X)]
        for fi, (n, t) in enumerate(faces):
            o = V((x, y, 0)) + n * PH
            for z0, z1, rows in ((Z_PL, Z_BAND0, 3), (Z_BAND1, Z_EAVE, 6)):
                if fi < 2:
                    blocks(b, o - t * PH, t, n, 0.0, 2 * PH, z0, z1, rows, 0.24, bn, col)
                else:                                                  # the faces toward the walls: only what shows beside them
                    e = 1 if t.dot(V((x, y, 0))) > 0 else -1
                    blocks(b, o + t * (e * (PH - 0.11)), t, n, -0.055, 0.055, z0, z1, rows, 0.3, bn, col)

def build_caps(b):
    """The pier caps (pale with a gothic niche on the front piers, dark on the rear ones), the black pinnacles, the
    lantern brackets and the skulls on the rear piers."""
    for i, (x, y) in enumerate(PIERS):
        bn = 'cap%d' % i
        front = x > 0
        sx, sy = (1 if x > 0 else -1), (1 if y > 0 else -1)
        c0, c1 = (BONE_D, BONE) if front else (STONE_D, STONE_L)
        cc = lambda co, c0=c0, c1=c1: mix(c0, c1, ss(Z_EAVE, Z_CAP, co.z))
        stack(b, x, y, [(0.20, 0.20, Z_EAVE), (0.23, 0.23, Z_EAVE + 0.03), (0.23, 0.23, Z_EAVE + 0.08), (0.20, 0.20, Z_EAVE + 0.10), (0.20, 0.20, Z_CAP - 0.10),
                        (0.23, 0.23, Z_CAP - 0.07), (0.23, 0.23, Z_CAP - 0.02), (0.17, 0.17, Z_CAP)], bn, cc, caps=(True, True))
        for n, t in ((X * sx, Y), (Y * sy, X)):                        # a niche on the outer faces
            o = V((x, y, 0)) + n * 0.20
            shape = parch(0.075, Z_CAP - 0.115, Z_EAVE + 0.115, 3)
            poly(b, [o + n * 0.004 + t * a + Z * z for a, z in shape], BONE_S if front else JOINT, bn, face=n)
            arch_tube(b, o + n * 0.008, t, parch(0.095, Z_CAP - 0.10, Z_EAVE + 0.105, 3), (0.022, 0.018), bn, c1, n)
        # the pinnacle: a black block, a collar, a tall spike with four corner spikes and four crockets
        ic = lambda co: mix(IRON, IRON_L, 0.25 + 0.5 * hsh(co.x * 31, co.y * 17, co.z * 23))
        stack(b, x, y, [(0.13, 0.13, Z_CAP), (0.13, 0.13, Z_CAP + 0.09), (0.16, 0.16, Z_CAP + 0.11), (0.16, 0.16, Z_CAP + 0.15), (0.115, 0.115, Z_CAP + 0.17),
                        (0.085, 0.085, Z_CAP + 0.30), (0.004, 0.004, Z_TIP)], bn, ic, caps=(False, False))
        for ex in (1, -1):
            for ey in (1, -1):
                spike(b, (x + ex * 0.13, y + ey * 0.13, Z_CAP + 0.14), V((ex * 0.05, ey * 0.05, 0.17)), 0.028, bn)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            spike(b, (x + dx * 0.075, y + dy * 0.075, Z_CAP + 0.34), V((dx * 0.07, dy * 0.07, 0.07)), 0.02, bn)
        if front:                                                      # the lantern's bracket, toward the door
            yb = sy * 1.10
            bar(b, (x + 0.20, yb, 2.25), (0.69, yb, 2.25), 0.014, 0.014, bn, IRON, Z)
            bar(b, (x + 0.20, yb, 2.13), (0.60, yb, 2.24), 0.010, 0.010, bn, IRON, Z)
            spike(b, (0.69, yb, 2.25), V((0.05, 0, 0.03)), 0.014, bn)
        else:                                                          # a skull on the flank
            skull(b, (x, y + sy * 0.145, 1.80), 0.078, bn, Rz(sy * 90 * D), fine=False)   # half sunk into the pier: the face stays inside |y| <= 1.50

def build_walls(b):
    """The base course, the side and rear walls in courses of blocks, the blind arcades and the rear gable."""
    col = stone(seed=8.0)
    base = lambda co: mix(STONE_D, STONE, 0.25 + 0.5 * ss(0.0, Z_PL, co.z))
    stack(b, (PX[0] + PX[1]) / 2, 0, [(0.82, WY + 0.085, Z_SLAB), (0.82, WY + 0.085, Z_PL - 0.04), (0.82, WY + 0.04, Z_PL)], 'walls', base, caps=(False, True))
    stack(b, XB - 0.04, 0, [(0.075, 1.10, Z_SLAB), (0.075, 1.10, Z_PL - 0.04), (0.04, 1.10, Z_PL)], 'walls', base, caps=(False, True))
    bk = mix(JOINT, STONE_D, 0.6)
    for s in (1, -1):
        y = s * WY
        x0, x1 = PX[0] + PH, PX[1] - PH
        poly(b, [(x0, y, Z_PL - 0.02), (x1, y, Z_PL - 0.02), (x1, y, Z_EAVE), (x0, y, Z_EAVE)], bk, 'walls', face=Y * s)
        for j in range(4):                                             # the base course's stones
            xa, xb = x0 + (x1 - x0) * j / 4, x0 + (x1 - x0) * (j + 1) / 4
            pillow(b, ((xa + xb) / 2, s * (WY + 0.085), (Z_SLAB + Z_PL - 0.04) / 2), X, Z, Y * s, (xb - xa) / 2 - 0.007, (Z_PL - 0.04 - Z_SLAB) / 2 - 0.007, 0.03, 0.02, stone(seed=9.0, moss=1.5), 'walls')
        blocks(b, (0, y, 0), X, Y * s, x0, x1, Z_PL, Z_ARC, 6, 0.33, 'walls', col)
        # the blind arcade: a dark recess, sill and lintel, five pointed arches on colonnettes
        yo = s * (WY + 0.012)
        poly(b, [(x0, yo, Z_ARC), (x1, yo, Z_ARC), (x1, yo, Z_EAVE), (x0, yo, Z_EAVE)], BONE_S, 'arcade', face=Y * s)
        bc = bonec(Z_ARC, Z_EAVE)
        bar(b, (x0, s * (WY + 0.035), Z_ARC + 0.025), (x1, s * (WY + 0.035), Z_ARC + 0.025), 0.025, 0.045, 'arcade', BONE_D, Y * s)
        bar(b, (x0, s * (WY + 0.04), Z_EAVE - 0.03), (x1, s * (WY + 0.04), Z_EAVE - 0.03), 0.03, 0.05, 'arcade', BONE, Y * s)
        k = 5
        for j in range(k):
            xc = x0 + (x1 - x0) * (j + 0.5) / k
            arch_tube(b, (xc, s * (WY + 0.03), 0), X, parch((x1 - x0) / k / 2 - 0.012, Z_EAVE - 0.065, Z_ARC + 0.05, 4), (0.02, 0.022), 'arcade', lambda t, th, co: bc(co), Y * s)
    # the rear wall and its gable, in courses up to the roof
    poly(b, [(XB, -1.10, Z_PL - 0.02), (XB, 1.10, Z_PL - 0.02), (XB, 1.10, roof_z(1.10) - 0.02), (XB, 0, Z_RIDGE - 0.02), (XB, -1.10, roof_z(1.10) - 0.02)], bk, 'walls', face=-X)
    y0 = PY - PH
    blocks(b, (XB, 0, 0), Y, -X, -y0, y0, Z_PL, Z_EAVE, 8, 0.36, 'walls', col)
    def lim(zb, zt):
        w = min(y0, RY - (zt + 0.03 - Z_EAVE) / KR)
        return (-w, w) if w > 0.08 else None
    blocks(b, (XB, 0, 0), Y, -X, -y0, y0, Z_EAVE, Z_EAVE + 0.66, 3, 0.36, 'walls', col, lim=lim)

def build_front(b):
    """The front wall round the doorway, the dark tunnel behind it, the voussoirs, their imposts and the threshold."""
    col = stone(seed=12.0, moss=0.7)
    bk = mix(JOINT, STONE_D, 0.6)
    door = rarch(DW, ZS, Z_SILL - 0.01)
    k = len(door) // 2
    y1 = PY - PH
    for half, s in ((door[:k + 1], 1), (door[k:], -1)):                # the wall's face in two halves round the doorway
        pts = [(s * y1, Z_SILL - 0.01), (s * y1, 2.26), (0.0, 2.26)] + (half[::-1] if s > 0 else half)
        poly(b, [(XF, y, z) for y, z in pts], bk, 'front', face=X)
    poly(b, [(XF - 0.16, -y1, Z_EAVE), (XF, -y1, Z_EAVE), (XF, y1, Z_EAVE), (XF - 0.16, y1, Z_EAVE)], bk, 'front', face=Z)
    for s in (1, -1):
        blocks(b, (XF, 0, 0), Y, X, s * 0.90 - 0.19, s * 0.90 + 0.19, Z_SILL, 1.92, 6, 0.26, 'front', col)
    def lim(zb, zt):
        return (-y1, y1)
    blocks(b, (XF, 0, 0), Y, X, -y1, y1, 1.92, 2.24, 2, 0.34, 'front', col)
    # the reveal in stone, then the unlit tunnel (unpainted, so that no red is painted where the light is not yet on)
    rev = lambda co: mix(STONE_D, mix(STONE_D, G_DARK, 0.45), ss(XF + 0.10, XF - 0.04, co.x))     # unpainted: the front view sees it edge-on
    loft(b, [[(x, y, z) for y, z in door] for x in (XF + 0.10, XF - 0.04)], rev, 'front', DARK, closed=False, face=lambda c: V((0, -c.y, 0)))
    loft(b, [[(x, y, z) for y, z in door] for x in (XF - 0.04, XD - 0.012)], BLACK, 'front', DARK, closed=False, face=lambda c: V((0, -c.y, 0)))
    poly(b, [(XD - 0.012, y, z) for y, z in door], BLACK, 'front', DARK, face=X)
    poly(b, [(XD - 0.012, -DW, Z_SILL - 0.006), (XF - 0.04, -DW, Z_SILL - 0.006), (XF - 0.04, DW, Z_SILL - 0.006), (XD - 0.012, DW, Z_SILL - 0.006)], BLACK, 'front', DARK, face=Z)
    poly(b, [(XF - 0.04, -DW, Z_SILL - 0.004), (XF + 0.02, -DW, Z_SILL - 0.004), (XF + 0.02, DW, Z_SILL - 0.004), (XF - 0.04, DW, Z_SILL - 0.004)], STONE_D, 'front', DARK, face=Z)
    # the voussoirs: eight wedge stones and the keystone, 0.10 proud, on imposts
    n = 9
    for j in range(n):
        key = j == n // 2
        a0, a1 = pi * j / n + 0.012, pi * (j + 1) / n - 0.012
        ri, ro, d = DW, RO + (0.06 if key else 0.0), 0.14 if key else 0.10
        at = lambda r, a, x: V((x, r * cos(a), ZS + r * sin(a)))
        c = stone(seed=13.0, moss=0.0, lo=STONE, hi=STONE_L)(at(0.6, (a0 + a1) / 2, 0))
        cb = mix(JOINT, c, 0.4)
        ch = 0.018
        r0 = [at(ri, a0, XF), at(ro, a0, XF), at(ro, a1, XF), at(ri, a1, XF)]
        r1 = [p + X * (d - ch) for p in r0]
        da = ch / 0.6
        r2 = [at(ri + ch, a0 + da, XF + d), at(ro - ch, a0 + da, XF + d), at(ro - ch, a1 - da, XF + d), at(ri + ch, a1 - da, XF + d)]
        loft(b, [r0, r1, r2], lambda co: cb if co.x < XF + d - 0.001 else c, 'front', face=lambda q: V((0, q.y, q.z - ZS)) * (1 if (q - at(0.6, (a0 + a1) / 2, XF)).dot(at(1, (a0 + a1) / 2, 0)) > 0 else -1))
        poly(b, r2, c, 'front', face=X)
    arch_tube(b, (XF + 0.10, 0, 0), Y, rarch(DW - 0.012, ZS, Z_SILL + 0.14, 12), (0.03, 0.035), 'front', lambda t, th, co: mix(IRON, STONE_L, 0.5 * ss(0.2, 1.0, sin(th))), X)
    for s in (1, -1):                                                  # imposts and column bases
        for z0, z1 in ((ZS - 0.12, ZS), (Z_SILL, Z_SILL + 0.14)):
            stack(b, XF + 0.09, s * 0.60, [(0.11, 0.13, z0), (0.11, 0.13, z1 - 0.02), (0.09, 0.11, z1)], 'front',
                  lambda co: mix(STONE_D, STONE_L, 0.3 + 0.5 * hsh(co.z, co.y)), caps=(True, True))

def build_door_light(b):
    """The red-lit inside: a lining just inside the dark tunnel, brightest low in the middle of the back wall, a
    brighter core that pulses, and the light spilling over the threshold onto the landing."""
    inner = rarch(DW - 0.008, ZS, Z_SILL + 0.002, 10)
    x0 = XF - 0.045
    xs = [x0, x0 - 0.15, x0 - 0.35, x0 - 0.6, x0 - 0.9, XD]
    def lit(co):
        k = ss(x0, x0 - 0.55, co.x)                                    # the game camera sees only the first half metre of the +Y side
        return mix(mix(mix(G_DARK, G_RED, 0.2), G_RED, k), G_HOT, 0.6 * ss(0.2, 1.0, k) * ss(ZS + 0.3, Z_SILL, co.z))
    loft(b, [[(x, y, z) for y, z in inner] for x in xs], lit, 'door', GLOW, closed=False, face=lambda c: V((0, -c.y, 0)))
    w = DW - 0.008
    def back(u, v):
        y = w * (2 * u - 1)
        zt = ZS + sqrt(max(0.0, w * w - y * y))
        return V((XD, y, Z_SILL + 0.002 + (zt - Z_SILL - 0.002) * v))
    bcol = lambda co: mix(mix(G_RED, G_DARK, 0.25 * ss(0.2, w, abs(co.y))), G_HOT, 0.85 * ss(w, 0.0, abs(co.y)) * ss(ZS + 0.2, Z_SILL + 0.1, co.z))
    grid(b, back, 6, 5, bcol, 'door', GLOW, face=X)
    grid(b, lambda u, v: V((XD + (x0 - XD) * u, w * (2 * v - 1), Z_SILL + 0.002)), 4, 4,
         lambda co: mix(mix(mix(G_RED, G_HOT, 0.6 * ss(w, 0.0, abs(co.y))), mix(G_DARK, G_RED, 0.45), ss(x0 - 0.5, x0, co.x)), G_DARK, 0.3 * ss(0.2, w, abs(co.y))), 'door', GLOW)
    cw = 0.26
    def core(u, v):
        y = cw * (2 * u - 1)
        return V((XD + 0.008, y, Z_SILL + 0.03 + (0.50 + 0.22 * cos(pi / 2 * y / cw)) * v))
    grid(b, core, 4, 3, lambda co: mix(mix(G_RED, G_HOT, 0.7), mix(G_HOT, G_CORE, 0.35), ss(cw, 0.0, abs(co.y)) * ss(ZS + 0.1, Z_SILL, co.z)), 'core', GLOW, face=X)
    # the light on the threshold and the landing: bright at the door, gone at the first step
    def spill(u, v):
        x = x0 + (0.655 - x0) * u
        return V((x, (w + 0.30 * ss(XF, 0.66, x)) * (2 * v - 1), Z_SILL + 0.004))
    def scol(co):
        k = ss(0.66, x0, co.x) * ss(w + 0.30, 0.1, abs(co.y)) ** 0.7
        return mix(mix(STONE_D, G_DARK, 0.25), mix(G_DARK, G_RED, 0.55), k)
    grid(b, spill, 5, 6, scol, 'door', GLOW)

def build_leaf(b):
    """The door leaf: five planks under an arched top, two iron bands with studs, a ring handle; it stands half open
    on the -Y jamb, where it leaves the lit inside open to the game camera."""
    wd, th = 2 * DW - 0.03, 0.028
    with moved(b, Matrix.Translation((HINGE[0], HINGE[1], 0)) @ Rz(LEAF_A) @ Matrix.Rotation(pi, 4, 'Z')):          # built hanging toward local -Y with its outer face +X, then turned about the post
        k = 5
        for j in range(k):
            ya, yb = -wd * j / k - 0.004, -wd * (j + 1) / k + 0.004
            yc = (ya + yb) / 2 + DW - 0.01                             # where the plank stands in the closed doorway
            zt = ZS + sqrt(max(0.0, (DW - 0.02) ** 2 - yc * yc)) - 0.01
            c = mix(WOOD_D, WOOD, 0.3 + 0.7 * hsh(j, 2.0))
            stack(b, 0, (ya + yb) / 2, [(th, (ya - yb) / 2, Z_SILL + 0.012), (th, (ya - yb) / 2, zt - 0.03), (th, (ya - yb) / 2 - 0.02, zt)], 'leaf',
                  lambda co, c=c: mix(mix(c, WOOD_D, 0.5), c, ss(Z_SILL, ZS, co.z)), WOODM)
        for z in (Z_SILL + 0.20, ZS - 0.02):                           # iron bands on both faces, pointed toward the free edge
            for sx in (1, -1):
                block(b, (min(sx * th, sx * (th + 0.014)), -wd * 0.80, z - 0.045), (max(sx * th, sx * (th + 0.014)), -0.02, z + 0.045), 'leaf', IRON_L, WOODM)
                poly(b, [(sx * (th + 0.014), -wd * 0.80, z - 0.045), (sx * (th + 0.014), -wd * 0.80, z + 0.045), (sx * (th + 0.014), -wd * 0.93, z)], IRON_L, 'leaf', WOODM, face=X * sx)
            for j in range(4):
                for sx in (1, -1):
                    b.blob(V((sx * (th + 0.016), -0.08 - wd * 0.72 * j / 3, z)), X * 0.012, 0.016, 0.016, 'leaf', IRON_L, up=Z, n=5, k=3, mat=WOODM)
        block(b, (-th - 0.004, -0.004, Z_SILL + 0.012), (th + 0.004, 0.022, ZS + 0.05), 'leaf', IRON, WOODM)      # the hinge post
        ring = [(-th - 0.03, -wd * 0.74 + 0.055 * cos(a), ZS - 0.30 + 0.055 * sin(a) - 0.045) for a in [2 * pi * i / 8 for i in range(9)]]
        b.tube([V(p) for p in ring], [0.012] * 9, 'leaf', IRON_L, n=4, mat=WOODM, caps=(False, False))
        flat(b)
        b.blob(V((-th - 0.012, -wd * 0.74, ZS - 0.29)), X * 0.02, 0.028, 0.028, 'leaf', IRON_L, up=Z, n=6, k=3, mat=WOODM)

RUNES = [  # strokes of each glyph: ((u0, v0), (u1, v1)) in a cell of -1..1, u along the arch, v outward
    [((-0.7, -0.8), (0.0, 0.8)), ((0.0, 0.8), (0.7, -0.8)), ((-0.3, 0.0), (0.3, 0.0))],
    [((-0.6, 0.8), (-0.6, -0.8)), ((-0.6, 0.8), (0.6, 0.2)), ((0.6, 0.2), (-0.6, -0.2))],
    [((0.6, 0.8), (-0.5, 0.0)), ((-0.5, 0.0), (0.6, -0.8))],
    [((0.0, 0.9), (0.0, -0.9)), ((-0.7, 0.4), (0.0, 0.9)), ((0.7, 0.4), (0.0, 0.9))],
    [((-0.6, -0.8), (-0.6, 0.8)), ((-0.6, 0.8), (0.6, -0.8)), ((0.6, -0.8), (0.6, 0.8))],
    [((-0.7, 0.8), (0.7, 0.8)), ((0.0, 0.8), (0.0, -0.8)), ((-0.5, -0.2), (0.5, -0.2))],
    [((-0.6, 0.8), (0.6, 0.0)), ((0.6, 0.0), (-0.6, -0.8)), ((-0.6, 0.8), (-0.6, -0.8))],
    [((-0.6, 0.8), (0.0, -0.8)), ((0.0, -0.8), (0.6, 0.8)), ((-0.8, 0.1), (0.8, 0.1))],
]

def build_runes(b):
    """A glowing glyph on each voussoir, 14 mm proud of a dark unpainted backing."""
    n = 9
    gi = 0
    for j in range(n):
        if j == n // 2:
            continue
        a = pi * (j + 0.5) / n
        c = V((XF + 0.10, 0.585 * cos(a), ZS + 0.585 * sin(a)))
        ur, ut = V((0, cos(a), sin(a))), V((0, -sin(a), cos(a)))       # outward, along the arch
        hu, hv = 0.062, 0.075
        poly(b, [c + X * 0.004 + ut * (su * (hu + 0.018)) + ur * (sv * (hv + 0.012)) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))], BLACK, 'front', DARK, face=X)
        for (u0, v0), (u1, v1) in RUNES[gi % len(RUNES)]:
            p0, p1 = c + X * 0.018 + ut * (u0 * hu) + ur * (v0 * hv), c + X * 0.018 + ut * (u1 * hu) + ur * (v1 * hv)
            dd = (p1 - p0).normalized()
            sd = dd.cross(X) * 0.008
            poly(b, [p0 - sd - dd * 0.008, p1 - sd + dd * 0.008, p1 + sd + dd * 0.008, p0 + sd - dd * 0.008], [G_RED, mix(G_RED, G_HOT, 0.5), mix(G_RED, G_HOT, 0.5), G_RED], 'runes', GLOW, face=X)
        gi += 1

def build_roof(b):
    """Two slopes of big slate slabs in courses, each course lapping over the one below; iron ridge and spikes."""
    xa, xb = XB - 0.06, XF - 0.10
    rows = 5
    up_len = hypot(RY, Z_RIDGE - Z_EAVE)
    for s in (1, -1):
        nrm = V((0, s * (Z_RIDGE - Z_EAVE), RY)).normalized()
        upv = V((0, -s * RY, Z_RIDGE - Z_EAVE)).normalized()
        grid(b, lambda u, v: V((xa + (xb - xa) * u, s * RY * (1 - v), Z_EAVE + (Z_RIDGE - Z_EAVE) * v)), 1, 1, mix(JOINT, SLATE_D, 0.5), 'roof', face=nrm)
        for r in range(rows):
            v0, v1 = r / rows, (r + 1) / rows
            yc = RY * (1 - (v0 + v1) / 2)
            k = 6 if r % 2 else 5
            cuts = [xa] + [xa + (xb - xa) * (j + 0.16 * hsh(r, j, s) - 0.08) / k for j in range(1, k)] + [xb]
            for c0, c1 in zip(cuts, cuts[1:]):
                xc = (c0 + c1) / 2
                if abs(yc) > PY - 0.24 and (xc < PX[0] + 0.22 or xc > PX[1] - 0.22) and (c1 - c0) < 0.5:
                    pass
                o = V((xc, s * yc, roof_z(yc)))
                # the slab's lower edge stands up: tilt it about its upper edge
                tilt = (upv - nrm * 0.035).normalized()
                tn = V((1, 0, 0)).cross(tilt) * (1 if s < 0 else -1)
                tn = tn if tn.z > 0 else -tn
                pillow(b, o + nrm * 0.022, X, tilt, tn, (c1 - c0) / 2 - 0.006, up_len / rows / 2 - 0.004, 0.035, 0.014, slate, 'roof', dark=0.3)
    bar(b, (xa, 0, Z_RIDGE + 0.03), (xb, 0, Z_RIDGE + 0.03), 0.05, 0.035, 'roof', IRON, Z)
    for j in range(6):                                                 # ridge spikes, the tallest in the middle
        x = -0.98 + 0.21 * j
        h = 0.20 + 0.10 * (1 - abs(j - 2.5) / 2.5)
        stack(b, x, 0, [(0.035, 0.035, Z_RIDGE + 0.05), (0.035, 0.035, Z_RIDGE + 0.08), (0.05, 0.05, Z_RIDGE + 0.10), (0.03, 0.03, Z_RIDGE + 0.13), (0.003, 0.003, Z_RIDGE + 0.13 + h)],
              'crest', lambda co: mix(IRON, IRON_L, 0.3 * hsh(co.x * 7, co.y * 9, co.z)), caps=(False, False))
    # the rear verge: dark coping stones up the gable
    for s in (1, -1):
        n = V((0, s * (Z_RIDGE - Z_EAVE), RY)).normalized()
        p0, p1 = V((XB - 0.03, s * 1.10, roof_z(1.10))), V((XB - 0.03, 0, Z_RIDGE))
        for j in range(4):
            qa, qb = p0.lerp(p1, j / 4 + 0.006), p0.lerp(p1, (j + 1) / 4 - 0.006)
            bar(b, qa + n * 0.05, qb + n * 0.05, 0.07, 0.035, 'roof', stone(seed=15.0, moss=0.6)((qa + qb) / 2), n)

def build_bat(b):
    """The bat on the rear end of the ridge, its wings spread across the game camera's view."""
    m = Matrix.Translation((BAT_X, 0, Z_RIDGE)) @ Rz(CAM_A)
    col = lambda t, th, co: mix(IRON, STONE_L, 0.25 + 0.35 * abs(cos(th)))
    stack(b, BAT_X, 0, [(0.07, 0.07, Z_RIDGE + 0.02), (0.07, 0.07, Z_RIDGE + 0.07), (0.045, 0.045, Z_RIDGE + 0.10)], 'bat', IRON_L, caps=(False, True))
    with moved(b, m):
        b.tube([(0, 0, 0.08), (0, 0, 0.20), (0, 0, 0.33)], [(0.03, 0.03), (0.075, 0.06), (0.04, 0.04)], 'bat', col, n=6, k=6, up=X, capk=0.5)
        flat(b)
        b.blob(V((0.01, 0, 0.385)), X * 0.055, 0.05, 0.05, 'bat', col, up=Z, n=6, k=4)
        flat(b)
        for s, bn in ((1, 'batL'), (-1, 'batR')):
            spike(b, (0.0, s * 0.03, 0.41), V((0, s * 0.03, 0.10)), 0.022, 'bat', IRON, STONE_L)
            wing(b, (0.0, s * 0.03, 0.27), Y * s, X, 0.42, bn, mix(IRON, STONE, 0.5), mix(STONE, STONE_L, 0.5), IRON_L)

def scroll(c, r0, r1, a0, a1, k):
    """Points (y, z) of a spiral about c from radius r0 at angle a0 to r1 at a1."""
    return [(c[0] + (r0 + (r1 - r0) * i / k) * cos(a0 + (a1 - a0) * i / k), c[1] + (r0 + (r1 - r0) * i / k) * sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)]

def build_pediment(b):
    """The bone-coloured pediment: a recessed tympanum between raking cornices with spikes and an arched lower rib,
    carved with scroll ribs that stand proud."""
    xt = XF + 0.045
    ys = [RKY * (i / 6 - 1) for i in range(13)]
    front = [(y, arc_z(y)) for y in ys] + [(RKY, RK0), (0.0, RK1), (-RKY, RK0)]
    tc = lambda co: mix(BONE_S, BONE_D, 0.35 + 0.4 * ss(2.0, 2.9, co.z))
    for s in (1, -1):                                                  # the tympanum in two halves (each convex enough)
        half = [(s * abs(y), z) for y, z in front[6:13]] + [(s * RKY, RK0), (0.0, RK1)]
        poly(b, [(xt, y, z) for y, z in half], tc, 'ped', face=X)
    poly(b, [(XF - 0.10, -RKY, Z_EAVE), (XF - 0.10, RKY, Z_EAVE), (XF - 0.10, RKY, RK0), (XF - 0.10, 0, RK1), (XF - 0.10, -RKY, RK0)], mix(STONE_D, BONE_S, 0.4), 'ped', face=-X)
    rc = bonec(RK0 - 0.1, RK1)
    for s in (1, -1):
        n = V((0, s * (RK1 - RK0), RKY)).normalized()
        p0, p1 = V((XF + 0.02, s * (RKY + 0.02), RK0 - 0.012)), V((XF + 0.02, -s * 0.03, RK1 + 0.018))
        bar(b, p0, p1, 0.135, 0.06, 'ped', rc, n)                      # the raking cornice, a fillet under it and a roll on it
        bar(b, p0 - n * 0.075 + X * 0.03, p1 - n * 0.075 + X * 0.03, 0.10, 0.02, 'ped', BONE_D, n)
        bar(b, p0 + n * 0.07, p1 + n * 0.07, 0.155, 0.018, 'ped', BONE_L, n)
        for f in (0.30, 0.55, 0.80):                                   # spikes on the rake
            q = p0.lerp(p1, 1 - f) + n * 0.085
            spike(b, q, n * 0.15, 0.04, 'ped', BONE_D, BONE_L)
        # the scrollwork: three spirals and their stems
        P = lambda pts, dx=0.03: [V((xt + dx, s * y, z)) for y, z in pts]
        rr = (0.030, 0.034)
        sc = lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.2, 0.9, sin(th)))
        c1, c2, c3 = (0.50, 2.47), (0.82, 2.265), (0.36, 2.29)
        for pts in (scroll(c1, 0.03, 0.15, 5.0, -1.3, 12) + [(0.80, 2.40), (0.93, 2.33)],
                    scroll(c2, 0.025, 0.10, 0.6, 5.6, 10) + [(0.98, 2.16)],
                    scroll(c3, 0.02, 0.085, 2.6, -2.4, 9) + [(0.50, 2.20), (0.62, 2.18)],
                    [(0.30, 2.62), (0.42, 2.67), (0.54, 2.62), (0.60, 2.53)],
                    [(0.60, 2.55), (0.70, 2.50), (0.74, 2.42)]):
            b.tube(P(pts), [rr] * len(pts), 'ped', sc, n=5, up=X, capk=0.4)
            flat(b)
        b.blob(V((xt + 0.03, s * c1[0], c1[1])), X * 0.04, 0.04, 0.04, 'ped', BONE_L, up=Z, n=6, k=3)
        b.blob(V((xt + 0.03, s * c2[0], c2[1])), X * 0.035, 0.032, 0.032, 'ped', BONE_L, up=Z, n=6, k=3)
    # the arched lower rib
    b.tube([V((XF + 0.07, y, arc_z(y) - 0.005)) for y in ys], [(0.075, 0.045)] * len(ys), 'ped', lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.4, 0.9, sin(th))), n=6, up=X, e=4, capk=0.05)
    flat(b)

def build_skulls(b):
    """The big skull over crossed bones, the winged skull on the apex, the keystone's skull."""
    for s in (1, -1):
        femur(b, (XF + 0.10, -s * 0.44, 2.22), (XF + 0.10, s * 0.44, 2.74), 0.042, 'sk', n=7)
    skull(b, (XF + 0.19, 0, 2.50), 0.215, 'sk', Ry(12 * D))
    stack(b, XF + 0.02, 0, [(0.13, 0.10, RK1 - 0.06), (0.13, 0.10, RK1 + 0.03)], 'ws', BONE_D, caps=(False, True))
    skull(b, (XF + 0.07, 0, RK1 + 0.14), 0.13, 'ws', Ry(8 * D))
    for s, bn in ((1, 'wsL'), (-1, 'wsR')):
        wing(b, (XF + 0.04, s * 0.08, RK1 + 0.10), Y * s, X, 0.52, bn, BONE_D, BONE, BONE_L)
    # the keystone's pentagonal shield and its skull
    zk = ZS + 0.60
    sh = [(0.0, zk - 0.16), (0.11, zk - 0.07), (0.11, zk + 0.10), (0.0, zk + 0.16), (-0.11, zk + 0.10), (-0.11, zk - 0.07)]
    loft(b, [[(x, y, z) for y, z in sh] for x in (XF + 0.10, XF + 0.165)], IRON_L, 'key', face=lambda c: V((0, c.y, c.z - zk)))
    poly(b, [(XF + 0.165, y, z) for y, z in sh], mix(IRON, STONE_L, 0.5), 'key', face=X)
    skull(b, (XF + 0.17, 0, zk + 0.02), 0.075, 'key', fine=False)

def build_cols(b):
    """A bone column at each jamb."""
    for s in (1, -1):
        femur(b, (XF + 0.10, s * 0.60, Z_SILL + 0.13), (XF + 0.10, s * 0.60, ZS - 0.11), 0.05, 'cols', n=8)

def build_skeletons(b):
    """Two small skeletons clinging beside the arch: skull, spine, rib cage, pelvis, one arm up on the arch, one down."""
    bc = BONE
    for i, s in enumerate((-1, 1)):
        bn = 'skel%d' % i
        x = XF + 0.07
        skull(b, (x + 0.04, s * 0.87, 1.81), 0.075, bn, Rz(-s * 20 * D), fine=False)
        rod(b, [(x, s * 0.88, 1.74), (x + 0.01, s * 0.90, 1.58), (x, s * 0.92, 1.42)], 0.018, bn, BONE_D)
        for j in range(5):                                             # ribs
            z = 1.69 - 0.048 * j
            w = 0.085 - 0.006 * abs(j - 1.5)
            yc = s * (0.885 + 0.007 * j)
            for e in (1, -1):
                rod(b, [(x, yc, z), (x + 0.05, yc + e * w * 0.8, z - 0.01), (x + 0.085, yc + e * w * 0.45, z - 0.03), (x + 0.09, yc + e * 0.012, z - 0.035)], 0.010, bn, bc, n=3)
        rod(b, [(x + 0.03, s * 0.79, 1.71), (x + 0.03, s * 0.975, 1.71)], 0.014, bn, bc)                      # collar bones
        b.blob(V((x + 0.02, s * 0.925, 1.40)), Y * 0.075, 0.035, 0.04, bn, tbone, up=Z, n=6, k=4)             # pelvis
        flat(b)
        rod(b, [(x + 0.03, s * 0.79, 1.71), (x + 0.07, s * 0.72, 1.84), (x + 0.075, s * 0.60, 1.90)], 0.014, bn, bc)    # the arm on the arch
        rod(b, [(x + 0.03, s * 0.975, 1.71), (x + 0.05, s * 1.02, 1.55), (x + 0.07, s * 0.97, 1.40)], 0.014, bn, bc)    # the arm hanging
        for e in (1, -1):                                              # thigh bones dangling
            rod(b, [(x + 0.03, s * 0.925 + e * 0.045, 1.38), (x + 0.05, s * 0.93 + e * 0.06, 1.22)], 0.015, bn, bc)

def build_lanterns(b):
    """An iron lantern on a ring under each bracket."""
    for i, s in enumerate((-1, 1)):
        bn = 'lan%d' % i
        x, y, z = 0.66, s * 1.10, 2.235
        ring = [(x, y + 0.022 * cos(a), z - 0.03 + 0.022 * sin(a)) for a in [2 * pi * j / 6 for j in range(7)]]
        b.tube([V(p) for p in ring], [0.007] * 7, bn, IRON_L, n=3, caps=(False, False))
        flat(b)
        ic = lambda co: mix(IRON, IRON_L, 0.2 + 0.5 * hsh(co.x * 13, co.y * 11, co.z * 7))
        stack(b, x, y, [(0.012, 0.012, z - 0.05), (0.03, 0.03, z - 0.075), (0.092, 0.092, z - 0.14), (0.092, 0.092, z - 0.155), (0.075, 0.075, z - 0.16)], bn, ic, caps=(True, True))
        stack(b, x, y, [(0.058, 0.058, z - 0.16), (0.048, 0.048, z - 0.33)], bn, lambda co: mix(GLASS, STONE_D, ss(z - 0.2, z - 0.33, co.z)), caps=(False, False))
        for ex in (1, -1):
            for ey in (1, -1):
                bar(b, (x + ex * 0.068, y + ey * 0.068, z - 0.16), (x + ex * 0.056, y + ey * 0.056, z - 0.33), 0.009, 0.009, bn, IRON, X)
        stack(b, x, y, [(0.066, 0.066, z - 0.33), (0.066, 0.066, z - 0.35), (0.03, 0.03, z - 0.375), (0.004, 0.004, z - 0.41)], bn, ic, caps=(True, False))

def build_banners(b):
    """Dark red banners with a pale bat, each hanging from an iron rod with spear ends; swallow-tailed."""
    for i, (o, n, w, h) in enumerate(BANS):
        bn = 'ban%d' % i
        t = Z.cross(n)
        rod(b, [o - t * (w / 2 + 0.05), o + t * (w / 2 + 0.05)], 0.014, bn, IRON_L)
        for e in (1, -1):
            spike(b, o + t * (e * (w / 2 + 0.05)), t * (e * (0.05 if abs(n.x) > 0.5 else 0.07)), 0.022, bn)   # shorter on the front piers: inside |y| <= 1.50
        cl = lambda co: mix(BANNER, BANNER_D, 0.2 + 0.6 * ss(o.z, o.z - h, co.z))
        with moved(b, Matrix.Translation(o) @ Matrix((tuple(t) + (0,), tuple(n) + (0,), (0, 0, 1, 0), (0, 0, 0, 1))).transposed()):
            # local axes: x across, y outward, z up
            hw, th = w / 2, 0.006
            loft(b, [[(sx * hw, sy * th + 0.012 + 0.008 * (0 if z > -0.01 else 1) * (1 + sin(z * 14)), z) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
                     for z in (0.012, -0.30 * h, -0.60 * h, -0.80 * h)], lambda co: cl(co), bn, face=lambda c: V((c.x, c.y - 0.018, 0)))
            ze = -0.80 * h
            ye = 0.012 + 0.008 * (1 + sin(ze * 14))
            for sy in (1, -1):                                         # the two tails
                for sx in (1, -1):
                    poly(b, [(sx * hw, ye + sy * th, ze), (0, ye + sy * th, ze), (sx * hw * 0.62, ye + sy * th, -h)], [BANNER_D, BANNER_D, mix(BANNER_D, BONE_D, 0.3)], bn, face=Y * sy)
            # the bat emblem, standing a little off the cloth
            zc = -0.42 * h
            yb = 0.012 + 0.016 + th + 0.004
            for sx in (1, -1):
                pts = [(0.0, 0.10), (0.10, 0.24), (0.34, 0.20), (0.40, 0.02), (0.28, -0.04), (0.22, -0.20), (0.12, -0.10), (0.05, -0.30), (0.0, -0.12)]
                poly(b, [(sx * u * w, yb, zc + v * w) for u, v in pts], [mix(BONE_D, BONE, 0.5)] * len(pts), bn, face=Y)

MOSSES = [  # (x, y, z, size, bone): clumps of moss on ledges, steps, cheek walls and the roof
    (0.80, -0.70, 0.36, 0.09, 'steps'), (1.10, 0.55, 0.24, 0.10, 'steps'), (1.36, -0.30, 0.12, 0.10, 'steps'), (0.95, 0.95, 0.24, 0.08, 'steps'),
    (1.30, -0.95, 0.12, 0.09, 'steps'), (0.55, 0.85, 0.48, 0.07, 'steps'), (1.40, 0.80, 0.12, 0.08, 'steps'),
    (0.70, -1.30, 0.66, 0.10, 'cheeks'), (1.05, -1.25, 0.47, 0.08, 'cheeks'), (1.35, -1.32, 0.41, 0.09, 'cheeks'), (0.80, 1.30, 0.61, 0.09, 'cheeks'), (1.30, 1.28, 0.41, 0.10, 'cheeks'),
    (-0.80, -1.375, 0.29, 0.10, 'walls'), (-0.30, -1.375, 0.29, 0.08, 'walls'), (-0.60, 1.375, 0.29, 0.10, 'walls'), (-0.10, 1.375, 0.29, 0.07, 'walls'),
    (-1.40, 0.40, 0.29, 0.09, 'walls'), (-1.40, -0.60, 0.29, 0.08, 'walls'),
    (-0.90, -1.20, None, 0.12, 'roof'), (-0.55, -1.05, None, 0.09, 'roof'), (-0.20, -1.25, None, 0.10, 'roof'), (-0.70, -0.55, None, 0.08, 'roof'),
    (-0.85, 1.15, None, 0.11, 'roof'), (-0.25, 1.20, None, 0.09, 'roof'), (-0.50, 0.60, None, 0.08, 'roof'), (-1.15, 0.30, None, 0.07, 'roof'),
]

def build_moss(b):
    for i, (x, y, z, r, bn) in enumerate(MOSSES):
        if z is None:
            z = roof_z(y) + 0.045
        mc = lambda t, th, co, i=i: mix(MOSS_D, MOSS, 0.3 + 0.7 * hsh(co.x * 40, co.y * 40, i))
        a = 3.0 * hsh(i, 1.0)
        if bn == 'walls':                                              # along the narrow ledge of the base course
            a, r = (0.0 if abs(y) > 1.3 else pi / 2), min(r, 0.07)
        b.blob(V((x, y, z)), V((cos(a), sin(a), 0)) * r * (0.8 + 0.3 * hsh(i, 2.0)), r * 0.75, r * 0.3, bn, mc, up=Z, n=6, k=4)
        flat(b)

def build(b):
    vert = b.vert
    ext = [9.0, -9.0, 9.0, -9.0, 9.0]
    def watch(co, color, bone_, t):
        if co.z < 1.0:
            ext[:4] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y)]
        ext[4] = min(ext[4], co.z)
        return vert(co, color, bone_, t)
    b.vert = watch
    block(b, (-H, -H, 0.0), (H, H, Z_SLAB), 'root', mix(JOINT, STONE_D, 0.7), DARK)             # the foundation slab (unpainted)
    build_steps(b)
    build_cheeks(b)
    build_piers(b)
    build_caps(b)
    build_walls(b)
    build_front(b)
    build_door_light(b)
    build_leaf(b)
    build_runes(b)
    build_roof(b)
    build_bat(b)
    build_pediment(b)
    build_skulls(b)
    build_cols(b)
    build_skeletons(b)
    build_lanterns(b)
    build_banners(b)
    build_moss(b)
    b.vert = vert
    print('UNIT ground extent x %.3f..%.3f y %.3f..%.3f, lowest z %.3f' % tuple(ext), flush=True)

# ------------------------------------------------------------------ clips
NB = len(BANS)
TURNED = ['ban%d' % i for i in range(NB)] + ['lan0', 'lan1', 'leaf', 'batL', 'batR', 'wsL', 'wsR']
SCALED = (['steps', 'cheeks', 'walls', 'arcade', 'front', 'roof', 'crest', 'bat', 'ped', 'sk', 'ws', 'key', 'cols', 'skel0', 'skel1', 'lan0', 'lan1',
           'leaf', 'door', 'core', 'runes'] + ['pier%d' % i for i in range(4)] + ['cap%d' % i for i in range(4)] + ['ban%d' % i for i in range(NB)])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    sc['core'] = uni(1 + 0.22 * sin(w))                                   # the light in the shaft breathes
    sc['door'] = uni(1 + 0.012 * sin(w))
    for i, s in enumerate((-1, 1)):                                       # lanterns sway
        fk['lan%d' % i] = (Rx(4.5 * D * sin(w + 1.3 * i)) @ Ry(2.5 * D * sin(w + 0.6 + i)),)
    for i, (o, n, wd, h) in enumerate(BANS):                              # banners stir, away from their wall only
        a = (1.5 + 3.0 * (0.5 + 0.5 * sin(w + 1.7 * i))) * D
        fk['ban%d' % i] = ((Ry(-a) if abs(n.x) > 0.5 else Rx(a * n.y)) @ (Rz(1.2 * D * sin(w + i)) if abs(n.x) > 0.5 else I4),)
    fk['leaf'] = (Rz(2.2 * D * sin(w + 0.8)),)                            # the door moves in the draught
    cam = Rz(CAM_A)
    for n_, s in (('batL', 1), ('batR', -1)):
        fk[n_] = (cam @ Rx(s * 7 * D * sin(w)) @ cam.inverted(),)
    for n_, s in (('wsL', 1), ('wsR', -1)):
        fk[n_] = (Rx(s * 4 * D * sin(w + 1.0)),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def courses(f, t0, t1, n=5):
    """Height of a wall that rises course by course between frames t0 and t1 (hidden before t0)."""
    if f < t0:
        return OFF
    k = max(0.0, min(1.0, (f - t0) / (t1 - t0))) * n
    return (1.0, max(0.02, (floor(k) + ss(0.0, 0.6, k - floor(k))) / n) if k < n else 1.0, 1.0)

def up(f, t0, dur):
    """A part that stands up from its foot: hidden before t0, then growing in height."""
    return OFF if f < t0 else (1.0, grow(f, t0, dur), 1.0)

def pop(f, t0, dur=6):
    """A part that swells from a point at t0."""
    return OFF if f < t0 else uni(grow(f, t0, dur))

def construct(f):
    fk, sc = rest()
    sc['steps'] = OFF if f < 1 else (1.0, curve([(1, 0.02, 's'), (9, 1.03, 'o'), (11, 1.0, 's')], f), 1.0)
    sc['cheeks'] = up(f, 4, 9)
    sc['walls'] = courses(f, 6, 27, 8)
    for i in range(4):
        sc['pier%d' % i] = courses(f, 8 + i, 28 + i, 9)
    sc['front'] = courses(f, 11, 30, 8)
    sc['arcade'] = up(f, 26, 6)
    sc['roof'] = up(f, 30, 9)
    for i in range(4):
        sc['cap%d' % i] = pop(f, 33 + 1.5 * i, 7)
    sc['ped'] = up(f, 38, 9)
    sc['crest'] = up(f, 40, 7)
    sc['cols'] = up(f, 42, 7)
    sc['sk'] = pop(f, 45, 7)
    sc['key'] = pop(f, 46, 6)
    sc['bat'] = pop(f, 47, 7)
    sc['ws'] = pop(f, 48, 7)
    sc['skel0'], sc['skel1'] = pop(f, 49, 6), pop(f, 51, 6)
    sc['lan0'], sc['lan1'] = pop(f, 52, 6), pop(f, 53, 6)
    for i in range(NB):
        sc['ban%d' % i] = up(f, 54 + i, 7)
    sc['leaf'] = OFF if f < 56 else (grow(f, 56, 7), 1.0, grow(f, 56, 7))
    sc['door'] = pop(f, 60, 9)                                            # the light last, out of the depth of the tunnel
    sc['runes'] = OFF if f < 63 else (1.0, curve([(63, 0.01, 's'), (68, 1.0, 's')], f), 1.0)
    fk['leaf'] = (Rz(curve([(56, -LEAF_A * 0.6, 's'), (70, 0.0, 'o')], f)),) if f >= 56 else (I4,)
    return fk, planted, sc

NOTE = ('The stone is near-black blue-grey with dull green moss and must stay dark, as dark as in the illustration, never pale or light grey. Only the '
        'bone-coloured pediment, skulls, bones, skeletons and the caps of the front piers are light. The glowing red doorway and the red runes stay '
        'exactly as rendered: keep their shapes, paint nothing over them and paint no red light on the stone around them. Keep every wall, pier, '
        'pinnacle, step, skull, lantern and banner exactly where the render shows it. Add no parts, no ground, no banners on poles. ')
TOP_NOTE = ('Seen from above: a slate roof of big dark slabs with an iron ridge, four black pinnacles at the corners, and in front of the house the '
            'landing and three steps between two cheek walls. The building fills the whole square of the render: paint the base, the steps and the '
            'cheek walls as dark stone right up to the four straight edges. ')

UNIT = dict(
    slug='catacomb_shaft',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/catacomb_shaft_idle.png',
    describe='a small square gothic mausoleum of a vampire coven over a shaft into the catacombs: walls and four corner piers of large near-black blue-grey stone blocks with patches of dull green moss, a gabled roof of big dark slate slabs with black iron ridge spikes and a dark bat on the rear end of the ridge, pier caps under black spiked iron pinnacles, a bone-coloured blind arcade under the side eaves; the front gable is a bone-coloured carved pediment with scrollwork, a large skull over crossed bones and a winged skull on its apex, over a heavy round arch of dark voussoirs with glowing red runes and a small skull keystone, bone columns at the jambs, two small skeletons clinging beside the arch, a dark wooden plank door with iron bands standing half open and a red-lit interior; three wide stone steps between low sloped cheek walls lead up to the door; iron lanterns hang from the front piers, dark red banners with a pale bat emblem hang on the front piers and the side walls',
    paint_style='hand-painted dark gothic fantasy look: large near-black blue-grey stone blocks with thin lighter worn edges, deep black joints and patches of dull olive-green moss, dark blue-grey roof slabs of slightly varied tone, ivory bone carving, skulls and long bones with brown shading, black wrought iron, dark wine-red cloth banners with a pale bone bat emblem, glowing red runes. Strong contrast between the dark stone and the pale bone. Matte, nothing metallic or shiny, no snow, no bright colours besides the red.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
