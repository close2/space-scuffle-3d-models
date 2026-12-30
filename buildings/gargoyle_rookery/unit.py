"""Gargoyle Rookery (Nocturne Coven, footprint 3 x 3 cells = 3 x 3 m): a square gothic tower of dark red brick and
near-black stone in three stepped storeys. Base storey with corner piers (black spike pinnacles, tattered red banners),
two buttress piers a face, lancets, an iron-railed terrace and a gabled door porch on +X. Middle storey in two stages
with rows of arched nest niches (straw nests, red glow), a bat over a stone sword on the door face, rune strips on the
others, a perch with a gargoyle on every face, a parapet terrace with corner gargoyles. Top storey with two lancets a
face, red drapes, a railed flat roof and a gargoyle on every corner. Two huge bones with skull knuckles a face stand
on the buttress piers and lean against the middle storey; stone struts rise from the corner piers.
Run: ../../kit/unit.sh buildings/gargoyle_rookery stills clip=Idle clip=Construct
Axes: door +X; the game camera sees the +X face and the -Y face. No weapon, so no fx_muzzle. Glow materials are constant:
windows light by sliding out of the wall."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, acos, asin

STONE_D = L(0.15, 0.055, 0.055); STONE = L(0.25, 0.075, 0.07); STONE_L = L(0.33, 0.11, 0.095)     # dark red brick
SHADE = L(0.04, 0.03, 0.035)
DARK = L(0.085, 0.08, 0.09); DARK_L = L(0.20, 0.19, 0.21)
ROOF = L(0.12, 0.115, 0.13); ROOF_L = L(0.24, 0.23, 0.26); IRON = L(0.05, 0.05, 0.06); IRON_L = L(0.19, 0.19, 0.21)
BONE = L(0.80, 0.73, 0.55); BONE_D = L(0.50, 0.43, 0.31)
CLOTH = L(0.50, 0.06, 0.06); CLOTH_D = L(0.24, 0.025, 0.03); GOLD = L(0.62, 0.40, 0.14)
WOOD = L(0.25, 0.16, 0.11); WOOD_D = L(0.12, 0.08, 0.055); STRAW = L(0.55, 0.43, 0.20); STRAW_D = L(0.30, 0.22, 0.10)
GARG = L(0.47, 0.45, 0.43); GARG_D = L(0.24, 0.23, 0.22); WING = L(0.34, 0.31, 0.30)
G_DARK = L(0.36, 0.02, 0.03); G_MID = L(0.80, 0.07, 0.06); G_HOT = L(0.98, 0.24, 0.15); G_CORE = L(1.0, 0.52, 0.36)
STONEM, TRIM, CLOTHM, DARKM, GLOW, BASEM, WOODM = range(7)
MATS = [
    dict(name='Brick', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.8, coat=0.0),                         # the big bones, straw
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Dark', rough=0.9, coat=0.0),                         # near-black stone, iron, gargoyles
    dict(name='Glow', emit=0.30, rough=0.4, paint=False),           # windows, niches, runes: tones from vertex colours
    dict(name='Base', rough=0.95, coat=0.0, paint=False),           # the foundation slab
    dict(name='Wood', rough=0.85, coat=0.0),
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

def lm(pos, yaw=0.0, z=0.0):
    """Local frame: origin at pos (x, y), turned by yaw degrees about Z, lifted to z."""
    return Matrix.Translation((pos[0], pos[1], z)) @ Rz(yaw * D)

# ------------------------------------------------------------------ mesh helpers
KEEP = []                              # (face, normal) of faces whose winding the kit's normal recalculation must not flip

def keep(b):
    """Registers the faces of the last part: their winding as built is right (single faces and open sheets have no
    inside for Blender to find, and the paint projection goes by the normals)."""
    for f in b.charts[-1][2]:
        f.smooth = False
        f.normal_update()
        KEEP.append((f, f.normal.copy()))

_pack = Builder.pack_atlas

def pack_atlas(self):
    for f, n in KEEP:
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    _pack(self)

Builder.pack_atlas = pack_atlas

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

def newell(pts):
    n = V((0, 0, 0))
    for p, q in zip(pts, pts[1:] + pts[:1]):
        n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    return n

def plane_uv(pts, n):
    u = (pts[1] - pts[0]).normalized()
    v = n.normalized().cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    return [(x - u0, y - v0) for x, y in uv]

def poly(b, pts, cols, bone_, mat=STONEM, out=None):
    """A flat polygon with its own vertices and a colour per corner (or one colour), facing the direction `out`."""
    pts = [V(p) for p in pts]
    cols = cols if isinstance(cols, list) else [cols] * len(pts)
    n = newell(pts)
    if out is not None and n.dot(V(out)) < 0:
        pts, cols, n = pts[::-1], cols[::-1], -n
    uv = plane_uv(pts, n)
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    keep(b)

def fan(b, pts, c, ce, cc, bone_, mat, out):
    """A flat polygon as a fan round the centre vertex c: colour ce at the rim, cc in the middle."""
    pts, c = [V(p) for p in pts], V(c)
    n = newell(pts)
    if n.dot(V(out)) < 0:
        pts, n = pts[::-1], -n
    uv = plane_uv(pts + [c], n)
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    vs = [b.vert(p, ce, bone_, 0.0) for p in pts]
    vc = b.vert(c, cc, bone_, 0.0)
    m = len(pts)
    for i in range(m):
        j = (i + 1) % m
        b.face((vs[i], vs[j], vc), (uv[i], uv[j], uv[m]), mat, (uv[i], uv[j], uv[m]))
    keep(b)

def loft(b, rings, color, bone_, mat=STONEM, closed=True, out=None):
    """Flat-shaded quads between successive rings of points (closed: each ring is a loop, faces point away from the
    rings' middle; open: toward `out`). color is a linear RGB tuple or fn(ring index, point index, position)."""
    rings = [[V(p) for p in r] for r in rings]
    mid = sum((p for r in rings for p in r), V((0, 0, 0))) / sum(len(r) for r in rings)
    q = [rings[0][0], rings[0][1], rings[1][1], rings[1][0]]
    want = V(out) if out is not None else sum(q, V((0, 0, 0))) / 4 - mid
    if newell(q).dot(want) < 0:
        rings = [r[::-1] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = color if callable(color) else (lambda i, j, co: color)
    cols = n if closed else n - 1
    us, vs = [0.0], [0.0]
    for j in range(cols):
        us.append(us[-1] + max((r[(j + 1) % n] - r[j]).length for r in rings))
    for i in range(m - 1):
        vs.append(vs[-1] + max((rings[i + 1][j] - rings[i][j]).length for j in range(n)))
    b.charts.append([us[-1] + 1e-4, vs[-1] + 1e-4, []])
    vt = [[b.vert(p, cf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(cols):
            j1 = (j + 1) % n
            uv = ((us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1]))
            b.face((vt[i][j], vt[i][j1], vt[i + 1][j1], vt[i + 1][j]), uv, mat, uv)
    keep(b)

def cone(b, ring, tip, bone_, c0, c1, mat=STONEM):
    """A pyramid from a ring of points to a tip (no base)."""
    ring, tip = [V(p) for p in ring], V(tip)
    mid = sum(ring, V((0, 0, 0))) / len(ring)
    if newell([ring[0], ring[1], tip]).dot((ring[0] + ring[1]) / 2 - mid) < 0:
        ring = ring[::-1]
    n = len(ring)
    us = [0.0]
    for j in range(n):
        us.append(us[-1] + (ring[(j + 1) % n] - ring[j]).length)
    h = max((tip - p).length for p in ring)
    b.charts.append([us[-1] + 1e-4, h + 1e-4, []])
    vs = [b.vert(p, c0, bone_, 0.0) for p in ring]
    vt = b.vert(tip, c1, bone_, 1.0)
    for j in range(n):
        uv = ((us[j], 0.0), (us[j + 1], 0.0), ((us[j] + us[j + 1]) / 2, h))
        b.face((vs[j], vs[(j + 1) % n], vt), uv, mat, uv)
    keep(b)

def rect(c, hx, hy, z):
    return [V((c[0] + sx * hx, c[1] + sy * hy, z)) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))]

def stone(z0, z1, lo=STONE_D, hi=STONE):
    """Stone that is darker low down, with slightly uneven blocks."""
    return lambda i, j, co: mix(mix(lo, hi, ss(z0, z1, co.z)), STONE_L, 0.22 * hsh(co.x * 7.1, co.y * 5.3, co.z * 3.7))

def stack(b, c, secs, bone_, color=None, mat=STONEM, cap=STONE_L):
    """A flat-shaded solid of rectangular sections [(z, half x, half y), ...] centred on c = (x, y), with a top face
    of colour `cap` (None: open)."""
    color = color or stone(secs[0][0], secs[-1][0])
    loft(b, [rect(c, hx, hy, z) for z, hx, hy in secs], color, bone_, mat)
    if cap is not None:
        z, hx, hy = secs[-1]
        poly(b, rect(c, hx, hy, z), cap, bone_, mat, Z)

def block(b, lo, hi, bone_, color=None, mat=STONEM, cap=STONE_L):
    """An axis-aligned box between two corners."""
    c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    hx, hy = abs(hi[0] - lo[0]) / 2, abs(hi[1] - lo[1]) / 2
    stack(b, c, [(lo[2], hx, hy), (hi[2], hx, hy)], bone_, color, mat, cap)

def spike(b, p, h, r, bone_, lean=(0.0, 0.0), c0=BONE_D, c1=BONE, mat=TRIM):
    """A four-sided bone spike standing on p."""
    p = V(p)
    cone(b, rect(p, r, r, p.z), p + V((lean[0], lean[1], h)), bone_, c0, c1, mat)

def parch(w, zt, z0, k=3):
    """A pointed arch in (y, z): up the side at +w from z0, two arcs that meet in a point at zt, down the side at -w."""
    zs = zt - 1.45 * w
    right = [(-w + 2 * w * cos(60 * D * i / k), zs + (zt - zs) * sin(60 * D * i / k) / sin(60 * D)) for i in range(k + 1)]
    return [(w, z0)] + right + [(-y, z) for y, z in reversed(right[:-1])] + [(-w, z0)]

def arch_frame(b, o, t, n, shape, r, bone_, color=BONE, mat=TRIM):
    """A thin bar bent along the (y, z) points of `shape` in the plane through o spanned by t and Z; n is its normal."""
    b.tube([V(o) + V(t) * y + Z * z for y, z in shape], [(r, r)] * len(shape), bone_, color, n=4, up=n, mat=mat, capk=0.05)
def bar(b, p0, p1, hw, hh, bone_, color, mat=STONEM):
    """A rectangular bar from p0 to p1 (not vertical): half width hw across, half height hh along Z, open ends."""
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    side = V((-d.y, d.x, 0)).normalized()
    ring = lambda p: [p + side * hw - Z * hh, p + side * hw + Z * hh, p - side * hw + Z * hh, p - side * hw - Z * hh]
    loft(b, [ring(p0), ring(p1)], color, bone_, mat)
def slope(b, e0, e1, r1, r0, bone_, rows=5, cols=6):
    """A roof slope between the eave e0..e1 and the ridge r0..r1, in uneven slate tones."""
    e0, e1, r1, r0 = V(e0), V(e1), V(r1), V(r0)
    rings = [[e0.lerp(r0, i / rows).lerp(e1.lerp(r1, i / rows), j / cols) for j in range(cols + 1)] for i in range(rows + 1)]
    nrm = (e1 - e0).cross(r0 - e0)
    nrm = (nrm if nrm.z > 0 else -nrm).normalized()
    for i in range(rows):                                     # each course of slates overlaps the one below
        loft(b, [[p + nrm * 0.022 for p in rings[i]], rings[i + 1]],
             lambda i_, j, co, i=i: mix(ROOF, ROOF_L, 0.05 + 0.25 * i / rows + 0.3 * i_ + 0.4 * hsh(co.x * 9.1, co.y * 7.3, co.z * 5.1)), bone_, DARKM,
             closed=False, out=nrm)
        poly(b, [rings[i][0], rings[i][-1], rings[i][-1] + nrm * 0.022, rings[i][0] + nrm * 0.022], SHADE, bone_, DARKM, -(rings[i + 1][0] - rings[i][0]))

def cresting(b, p0, p1, bone_):
    """Iron cresting along a ridge: two rails and a row of spikes, alternately tall and short."""
    p0, p1 = V(p0), V(p1)
    k = max(1, round((p1 - p0).length / 0.11))
    for z, hh in ((0.05, 0.012), (0.13, 0.008)):
        bar(b, p0 + Z * z, p1 + Z * z, 0.008, hh, bone_, IRON, DARKM)
    for i in range(k + 1):
        p = p0.lerp(p1, i / k)
        spike(b, p, 0.27 if i % 2 == 0 else 0.18, 0.015, bone_, c0=IRON, c1=IRON_L, mat=DARKM)

def archz(y, w, zt):
    """Height of the pointed arch `parch(w, zt, ...)` at y."""
    zs = zt - 1.45 * w
    return zs + (zt - zs) * sin(acos(min(1.0, (abs(y) + w) / (2 * w)))) / sin(60 * D)

# ------------------------------------------------------------------ more helpers
def dirs(a):
    """Outward normal and tangent of the a-th face of a square (a = 0: +x)."""
    return V((round(cos(a * pi / 2)), round(sin(a * pi / 2)), 0)), V((-round(sin(a * pi / 2)), round(cos(a * pi / 2)), 0))

def dark(z0, z1):
    return lambda i, j, co: mix(mix(DARK, DARK_L, ss(z0, z1, co.z)), DARK_L, 0.3 * hsh(co.x * 6.1, co.y * 4.7, co.z * 3.3))

def bonec(z0, z1):
    return lambda i, j, co: mix(BONE_D, BONE, ss(z0, z1, co.z))

def wbox(b, o, t, n, y0, y1, z0, z1, d, bone_, color, mat=TRIM, cap=None):
    """A box against the wall through o (tangent t, normal n): from y0 to y1 along t, z0 to z1, d deep."""
    o, t, n = V(o), V(t), V(n)
    ring = lambda z: [o + t * y0 + Z * z, o + t * y1 + Z * z, o + t * y1 + n * d + Z * z, o + t * y0 + n * d + Z * z]
    loft(b, [ring(z0), ring(z1)], color, bone_, mat)
    if cap is not None:
        poly(b, ring(z1), cap, bone_, mat, Z)

def pane(b, rings, cols, bone_, n):
    """A glowing pane as quads between concentric rings (colour per ring), closed in the middle."""
    loft(b, rings, lambda i, j, co: cols[i], bone_, GLOW, out=n)
    poly(b, rings[-1], cols[-1], bone_, GLOW, n)

def shrunk(pts, c, f):
    return [c + (p - c) * f for p in pts]

def window(b, o, t, n, w, z0, zt, gl, cores, frame_bone, mullion=True, k=2):
    """A pointed window on the wall through o (a point at z = 0) with tangent t and outward normal n: an unpainted
    glowing pane 13 mm proud (dark rim, red middle), brighter layers on the bones `cores` (they flicker), a bone
    frame with a sill and a black mullion."""
    o, t, n = V(o), V(t), V(n)
    sh = parch(w, zt, z0, k)
    c = o + Z * (z0 + 0.45 * (zt - z0))
    at = lambda f, off: [c + n * off + (o + t * y + Z * z - c) * f for y, z in sh]
    pane(b, [at(1.0, 0.013), at(0.5, 0.013), at(0.06, 0.013)], (G_DARK, mix(G_DARK, G_MID, 0.75), G_MID), gl, n)
    for i, (f, cs) in enumerate(((0.72, (G_MID, G_HOT, G_HOT)), (0.42, (G_HOT, G_CORE, G_CORE)))):
        if i < len(cores):
            off = 0.018 + 0.004 * i
            pane(b, [at(f, off), at(f * 0.5, off), at(f * 0.06, off)], cs, cores[i], n)
    arch_frame(b, o + n * 0.012, t, n, parch(w + 0.02, zt + 0.028, z0 - 0.012, k), 0.024, frame_bone)
    wbox(b, o, t, n, -w - 0.05, w + 0.05, z0 - 0.06, z0 - 0.012, 0.045, frame_bone, BONE_D, TRIM, BONE)
    if mullion:
        b.tube([o + n * 0.03 + Z * z0, o + n * 0.03 + Z * (zt - 0.02)], [(0.011, 0.011)] * 2, frame_bone, IRON, n=4, up=n, mat=DARKM, caps=(False, False))

def runes(b, o, t, n, z0, z1, k, bone_, seed=0.0):
    """A column of k angular glowing glyphs on a wall."""
    o, t, n = V(o) + V(n) * 0.013, V(t), V(n)
    for i in range(k):
        z = z0 + (z1 - z0) * (i + 0.5) / k
        r, hh = 0.035 + 0.02 * hsh(i, seed, 1), 0.5 * (z1 - z0) / k * (0.6 + 0.3 * hsh(i, seed, 2))
        if hsh(i, seed, 3) < 0.5:
            pts = [(0, -hh), (r, 0), (0, hh), (-r, 0)]
        else:
            pts = [(-r, -hh), (r, -hh * 0.4), (r * 0.3, hh), (-r, hh * 0.5)]
        poly(b, [o + t * y + Z * (z + dz) for y, dz in pts], [G_MID, G_HOT, G_MID, G_HOT], bone_, GLOW, n)

def banner(b, o, w, h, bone_):
    """A dark red banner with a pointed gold-edged end, hanging from an iron rod at o on a face whose normal is +x."""
    o = V(o)
    rows = [(0.0, 0.016), (-0.35 * h, 0.020), (-0.80 * h, 0.028)]
    loft(b, [[o + V((dx, s * w / 2, dz)) for s in (-1, 1)] for dz, dx in rows],
         lambda i, j, co: mix(CLOTH, CLOTH_D, 0.25 + 0.3 * i), bone_, CLOTHM, closed=False, out=X)
    poly(b, [o + V((0.028, -w / 2, -0.80 * h)), o + V((0.028, w / 2, -0.80 * h)), o + V((0.03, 0, -h))], [CLOTH_D, CLOTH_D, GOLD], bone_, CLOTHM, X)
    b.tube([o + V((0.018, -w / 2 - 0.03, 0.0)), o + V((0.018, w / 2 + 0.03, 0.0))], [(0.014, 0.014)] * 2, bone_, IRON_L, n=4, mat=DARKM, capk=0.3)

def wingfan(b, pts, c0, c1, bone_, mat, out, double=False):
    """A membrane as a fan of triangles from pts[0] through the scalloped edge pts[1:]."""
    pts = [V(p) for p in pts]
    for p, q in zip(pts[1:], pts[2:]):
        poly(b, [pts[0], p, q], [c0, c1, c1], bone_, mat, out)
        if double:
            o = V(out).normalized() * 0.003
            poly(b, [pts[0] - o, p - o, q - o], [c0, c1, c1], bone_, mat, -V(out))

# ------------------------------------------------------------------ layout (metres)
H = 1.5                            # half footprint
BW, PL, ZT = 1.28, 1.40, 1.75      # base storey: half side of the wall, of the plinth; terrace height
CP, CPH = 1.30, 0.17               # corner piers: centre offset, half side
MP = 0.52                          # buttress piers along a face (they carry the big bones)
M1, ZB = 0.95, 3.10                # middle storey, lower stage: half side, top (the band)
M2, ZM = 0.89, 5.15                # upper stage: half side, terrace height
T, ZR = 0.62, 6.75                 # top storey: half side, roof deck

def dirs(a):
    """Outward normal and tangent of the a-th face of a square (a = 0: +x)."""
    return V((round(cos(a * pi / 2)), round(sin(a * pi / 2)), 0)), V((-round(sin(a * pi / 2)), round(cos(a * pi / 2)), 0))

def dark(z0, z1):
    return lambda i, j, co: mix(mix(DARK, DARK_L, ss(z0, z1, co.z)), DARK_L, 0.3 * hsh(co.x * 6.1, co.y * 4.7, co.z * 3.3))

CORNERS = ((1, -1), (1, 1), (-1, 1), (-1, -1))
BANNERS, WINGS, GARGS, BIGB = [], [], [], []
HZ = {}
# gargoyles: position, yaw (degrees), seat height, scale, wing bones
GARGOYLES = ([(tuple(dirs(a)[0].xy * (M1 + 0.22)), a * 90, ZB + 0.08, 1.15, a == 0) for a in range(4)] +
             [((sx * (M2 + 0.02), sy * (M2 + 0.02)), atan2(sy, sx) / D, ZM + 0.24, 1.2, (sx, sy) == (1, -1)) for sx, sy in CORNERS] +
             [((sx * T, sy * T), atan2(sy, sx) / D, ZR + 0.24, 1.25, (sx, sy) == (1, -1)) for sx, sy in CORNERS])
BANNER_AT = [p for sx, sy in CORNERS for p in (((sx * (CP + CPH), sy * CP), 0 if sx > 0 else 180), ((sx * CP, sy * (CP + CPH)), 90 * sy))]
BANNER_Z = 1.95

def vbone(name, p, parent='root'):
    p = V(p)
    bone(name, p, p + Z * 0.1, parent)
    if parent == 'root' and p.z > 0.05:
        HZ[name] = p.z

def make_bones():
    bone('root', (0, 0, 0), (0, 0, 0.1), None)
    for n, z in (('base', 0), ('piers', 0), ('pin', 2.1), ('rail', ZT), ('mid1', ZT), ('fly', 2.0), ('mid2', ZB), ('top', ZM), ('rail3', ZR),
                 ('glB', 0), ('glM1', 0), ('glM', 0), ('coM0', 0), ('coM1', 0), ('glT', 0), ('coT', 0), ('glRu', 0)):
        vbone(n, (0, 0, z))
    for a in range(4):
        d, t = dirs(a)
        for k, s in enumerate((-1, 1)):
            n = 'bb%d' % (2 * a + k)
            vbone(n, d * (BW + 0.06) + t * (s * MP) + Z * (ZT + 0.04))
            BIGB.append(n)
    for i, (p, yaw) in enumerate(BANNER_AT):
        m = lm(p, yaw)
        vbone('bn%d' % i, m @ V((0, 0, BANNER_Z)))
        BANNERS.append(('bn%d' % i, m.to_3x3() @ Y))
    for i, (p, yaw, z, s, wings) in enumerate(GARGOYLES):
        g = 'g%d' % i
        m = lm(p, yaw, z) @ Matrix.Scale(s, 4)
        vbone(g, m @ V((0, 0, -0.05)))
        if wings:
            for sd, n in ((1, 'wl'), (-1, 'wr')):
                vbone(g + n, m @ V((-0.03, sd * 0.05, 0.24)), g)
                WINGS.append((g + n, m.to_3x3() @ X * sd, 7.0))
        GARGS.append(g)

make_bones()

# ------------------------------------------------------------------ parts
def gargoyle(b, bone_, wl, wr):
    """A crouching winged gargoyle about 0.4 high (wings 0.58), facing +x, sitting on z = 0."""
    body = lambda t, th, co: mix(GARG_D, GARG, ss(0.0, 0.3, co.z))
    b.tube([(-0.07, 0, 0.05), (-0.05, 0, 0.15), (0.02, 0, 0.25), (0.06, 0, 0.30)], [(0.11, 0.08), (0.105, 0.09), (0.08, 0.065), (0.045, 0.045)],
           bone_, body, n=6, up=X, e=2.5, mat=DARKM, capk=0.3)
    b.blob((0.10, 0, 0.325), X * 0.07, 0.06, 0.055, bone_, GARG, up=Z, n=6, k=4, mat=DARKM)
    b.blob((0.17, 0, 0.30), X * 0.045, 0.034, 0.03, bone_, GARG, up=Z, n=5, k=3, mat=DARKM)
    for s in (1, -1):
        b.blob((-0.02, s * 0.09, 0.07), X * 0.09, 0.05, 0.07, bone_, body, up=Z, n=6, k=4, mat=DARKM)
        b.tube([(0.05, s * 0.065, 0.22), (0.10, s * 0.07, 0.0)], [(0.03, 0.03), (0.025, 0.025)], bone_, body, n=4, mat=DARKM, capk=0.2)
        spike(b, (0.075, s * 0.035, 0.35), 0.11, 0.019, bone_, (-0.04, s * 0.03), GARG_D, GARG, DARKM)
        wb = wl if s > 0 else wr
        S, E = V((-0.03, s * 0.05, 0.24)), V((-0.10, s * 0.19, 0.56))
        edge = [E, V((-0.17, s * 0.44, 0.50)), V((-0.14, s * 0.34, 0.39)), V((-0.18, s * 0.37, 0.27)), V((-0.13, s * 0.26, 0.25)),
                V((-0.14, s * 0.22, 0.13)), V((-0.07, s * 0.12, 0.16))]
        wingfan(b, [S] + edge, GARG_D, WING, wb, DARKM, -X, True)
        b.tube([S, E, edge[1]], [(0.022, 0.022), (0.018, 0.018), (0.008, 0.008)], wb, GARG, n=4, mat=DARKM, capk=0.3)

def niche(b, o, t, n, w, z0, zt, gl, core, frame_bone, nest=False):
    """An arched niche or window on the wall through o (z = 0) with tangent t and normal n: an unpainted glowing pane
    13 mm proud with a gradient, optionally a brighter layer on the bone `core`, a thick dark frame standing 5 cm
    proud so that the pane lies in a recess, a sill ledge, optionally a straw nest on it."""
    o, t, n = V(o), V(t), V(n)
    sh = parch(w, zt, z0, 2)
    c = o + Z * (z0 + 0.42 * (zt - z0))
    at = lambda f, off: [c + n * off + (o + t * y + Z * z - c) * f for y, z in sh]
    cols = (mix(SHADE, G_DARK, 0.6), G_DARK, mix(G_DARK, G_MID, 0.8))
    pane(b, [at(1.0, 0.013), at(0.5, 0.013), at(0.06, 0.013)], cols, gl, n)
    if core:
        pane(b, [at(0.66, 0.018), at(0.33, 0.018), at(0.05, 0.018)], (mix(G_DARK, G_MID, 0.6), G_MID, G_HOT), core, n)
    arch_frame(b, o + n * 0.02, t, n, parch(w + 0.028, zt + 0.035, z0 - 0.01, 2), 0.034, frame_bone, DARK_L, DARKM)
    dp = 0.11 if nest else 0.06
    wbox(b, o, t, n, -w - 0.06, w + 0.06, z0 - 0.07, z0 - 0.01, dp, frame_bone, dark(z0 - 0.07, z0), DARKM, DARK_L)
    if nest:
        b.blob(o + n * 0.065 + Z * (z0 + 0.02), t * (w * 0.85), 0.05, 0.035, frame_bone,
               lambda t_, th, co: mix(STRAW_D, STRAW, 0.5 + 0.5 * sin(th * 3 + t_ * 9)), up=Z, n=6, k=3, mat=TRIM)

def banner(b, o, w, h, bone_):
    """A tattered dark red banner hanging from an iron rod at o on a face whose normal is +x."""
    o = V(o)
    rows = [(0.0, 0.016), (-0.40 * h, 0.020), (-0.75 * h, 0.026)]
    loft(b, [[o + V((dx, y * w / 2, dz)) for y in (-1, 0, 1)] for dz, dx in rows],
         lambda i, j, co: mix(CLOTH, CLOTH_D, 0.2 + 0.3 * i), bone_, CLOTHM, closed=False, out=X)
    for ya, yb, yc, f in ((-0.5, -0.05, -0.32, 1.0), (0.08, 0.5, 0.30, 0.9)):
        poly(b, [o + V((0.026, ya * w, -0.75 * h)), o + V((0.026, yb * w, -0.75 * h)), o + V((0.028, yc * w, -f * h))], [CLOTH_D, CLOTH_D, CLOTH_D], bone_, CLOTHM, X)
    b.tube([o + V((0.018, -w / 2 - 0.03, 0.0)), o + V((0.018, w / 2 + 0.03, 0.0))], [(0.014, 0.014)] * 2, bone_, IRON_L, n=4, mat=DARKM, capk=0.3)

def drape(b, o, t, n, half, z, sag, bone_, k=6):
    """A red cloth swag on a wall, with a short tail at each end."""
    o, t, n = V(o), V(t), V(n)
    top = [o + t * (half * (2 * i / k - 1)) + Z * (z - 0.05 * sin(pi * i / k)) + n * 0.02 for i in range(k + 1)]
    bot = [o + t * (half * (2 * i / k - 1)) + Z * (z - 0.06 - sag * sin(pi * i / k)) + n * 0.035 for i in range(k + 1)]
    loft(b, [top, bot], lambda i, j, co: mix(CLOTH, CLOTH_D, 0.15 + 0.5 * i + 0.25 * (j % 2)), bone_, CLOTHM, closed=False, out=n)
    for s in (-1, 1):
        e = o + t * (s * half) + n * 0.03
        poly(b, [e + Z * z - t * (s * 0.09), e + Z * z + t * (s * 0.02), e + Z * (z - 0.30)], [CLOTH, CLOTH, CLOTH_D], bone_, CLOTHM, n)
        b.blob(e + Z * z + n * 0.01, n * 0.02, 0.022, 0.022, bone_, IRON_L, up=Z, n=4, k=3, mat=DARKM)

def railing(b, p0, p1, bone_, h=0.30):
    """An iron railing of spear pickets between two points on a terrace."""
    p0, p1 = V(p0), V(p1)
    for z, hh in ((0.08, 0.012), (0.19, 0.009)):
        bar(b, p0 + Z * z, p1 + Z * z, 0.009, hh, bone_, IRON_L, DARKM)
    k = max(1, round((p1 - p0).length / 0.12))
    for i in range(k + 1):
        spike(b, p0.lerp(p1, i / k), h if i % 2 == 0 else h * 0.75, 0.016, bone_, c0=IRON, c1=IRON_L, mat=DARKM)

def pier(b, o, t, n, hw, steps, bone_):
    """A stepped buttress pier against the wall at o (z = 0): black base, brick stages, black sloped offsets and cap."""
    o, t, n = V(o), V(t), V(n)
    ring = lambda z, d, w=hw: [o - t * w + Z * z, o + t * w + Z * z, o + t * w + n * d + Z * z, o - t * w + n * d + Z * z]
    d0 = steps[0][1]
    loft(b, [ring(0.0, d0 + 0.08, hw + 0.05), ring(0.28, d0 + 0.08, hw + 0.05), ring(0.32, d0 + 0.03, hw + 0.02)], dark(0.0, 0.4), bone_, DARKM)
    z = 0.0
    for k, (zt, d) in enumerate(steps):
        last = k == len(steps) - 1
        loft(b, [ring(z, d), ring(zt if last else zt - 0.22, d)], stone(z, zt), bone_)
        if last:
            loft(b, [ring(zt, d + 0.03, hw + 0.03), ring(zt + 0.07, d + 0.03, hw + 0.03)], dark(zt, zt + 0.1), bone_, DARKM)
            poly(b, ring(zt + 0.07, d + 0.03, hw + 0.03), DARK_L, bone_, DARKM, Z)
        else:
            loft(b, [ring(zt - 0.22, d + 0.03, hw + 0.02), ring(zt - 0.16, d + 0.03, hw + 0.02), ring(zt, steps[k + 1][1], hw)], dark(zt - 0.3, zt), bone_, DARKM)
        z = zt

def bigbone(b, foot, joint, top, out, bone_):
    """A huge bone in two lengths with a skull-like knuckle between them, its snout pointing along `out`."""
    foot, joint, top, out = V(foot), V(joint), V(top), V(out)
    side = Z.cross(out)
    col = lambda t, th, co: mix(BONE_D, BONE, 0.55 + 0.45 * sin(th + 0.8))
    b.tube([foot, foot.lerp(joint, 0.2), foot.lerp(joint, 0.55), joint], [0.11, 0.078, 0.07, 0.085], bone_, col, n=7, mat=TRIM, capk=0.4)
    b.tube([joint, joint.lerp(top, 0.15), joint.lerp(top, 0.5), joint.lerp(top, 0.85), top], [0.085, 0.072, 0.068, 0.08, 0.105], bone_, col, n=7, mat=TRIM, capk=0.4)
    for p, r in ((foot + Z * 0.03, 0.09), (top, 0.085)):
        for s in (-1, 1):
            b.blob(p + side * (s * 0.075), Z * r, r, r, bone_, BONE, up=out, n=6, k=3, mat=TRIM)
    ax = (out - Z * 0.45).normalized()
    b.blob(joint + out * 0.03 + Z * 0.02, ax * 0.17, 0.145, 0.13, bone_, lambda t, th, co: mix(BONE, BONE_D, 0.5 * t), up=Z, n=8, k=5, mat=TRIM)
    b.blob(joint + ax * 0.20, ax * 0.08, 0.075, 0.058, bone_, BONE_D, up=Z, n=6, k=3, mat=TRIM)
    for s in (-1, 1):
        b.blob(joint + ax * 0.10 + side * (s * 0.07) + Z * 0.085, ax * 0.035, 0.035, 0.035, bone_, SHADE, up=Z, n=4, k=3, mat=TRIM)

def slit(b, o, t, n, w, z0, zt):
    """A small glowing arched slit, 13 mm proud of a pier's face."""
    o, t, n = V(o), V(t), V(n)
    c = o + n * 0.013 + Z * (z0 + zt) / 2
    pts = [o + n * 0.013 + t * y + Z * z for y, z in parch(w, zt, z0, 1)]
    fan(b, pts, c, G_DARK, G_MID, 'glB', GLOW, n)

def build_ground(b):
    block(b, (-H, -H, 0.0), (H, H, 0.03), 'root', DARK, BASEM, cap=mix(DARK, DARK_L, 0.4))

def build_base(b):
    """The base storey: plinth, wall, cornice and terrace, lancets, the gabled door porch on +X."""
    c0 = (0, 0)
    stack(b, c0, [(0.0, PL, PL), (0.20, PL, PL), (0.26, BW + 0.01, BW + 0.01)], 'base', dark(0.0, 0.3), DARKM, cap=None)
    stack(b, c0, [(0.0, BW, BW), (ZT - 0.12, BW, BW)], 'base', stone(0.0, ZT), cap=None)
    stack(b, c0, [(ZT - 0.12, BW + 0.05, BW + 0.05), (ZT, BW + 0.05, BW + 0.05)], 'base', dark(ZT - 0.12, ZT), DARKM, cap=DARK)
    for a in range(4):
        d, t = dirs(a)
        o = d * BW
        for y in ((-0.90, 0.90) if a == 0 else (-0.90, -0.19, 0.19, 0.90)):
            niche(b, o + t * y, t, d, 0.075, 0.62, 1.22, 'glB', None, 'base')
    # the porch: gabled block, door, rune
    xf, hw, ze, za = 1.465, 0.30, 1.30, 1.86
    prof = [(-hw, 0), (hw, 0), (hw, ze), (0, za), (-hw, ze)]
    poly(b, [(xf, y, z) for y, z in prof], [STONE_D, STONE_D, STONE, STONE_L, STONE], 'base', STONEM, X)
    for s in (1, -1):
        poly(b, [(BW, s * hw, 0), (xf, s * hw, 0), (xf, s * hw, ze), (BW, s * hw, ze)], [STONE_D, STONE_D, STONE, STONE], 'base', STONEM, Y * s)
        poly(b, [(BW, s * hw, ze), (xf, s * hw, ze), (xf, 0, za), (BW, 0, za)], [DARK, DARK, DARK_L, DARK_L], 'base', DARKM, Y * s * 0.8 + Z * 0.6)
        b.tube([(xf + 0.005, s * (hw + 0.03), ze - 0.03), (xf + 0.005, 0, za + 0.03)], [(0.035, 0.03)] * 2, 'base', DARK_L, n=4, up=X, mat=DARKM, capk=0.3)
        wbox(b, (xf, s * (hw - 0.05), 0), Y, X, -0.05, 0.05, 0.0, 0.26, 0.03, 'base', dark(0, 0.3), DARKM, DARK_L)
    spike(b, (xf, 0, za), 0.22, 0.035, 'base', c0=DARK, c1=DARK_L, mat=DARKM)
    dw, dz = 0.17, 1.02
    k = 4
    for i in range(k):
        ya, yb = -dw + 2 * dw * i / k, -dw + 2 * dw * (i + 1) / k
        c = mix(WOOD_D, WOOD, 0.3 + 0.7 * hsh(i, 5))
        poly(b, [(xf + 0.006, ya, 0.03), (xf + 0.006, yb, 0.03), (xf + 0.006, yb, archz(yb, dw, dz)), (xf + 0.006, ya, archz(ya, dw, dz))],
             [c, c, mix(c, WOOD_D, 0.6), mix(c, WOOD_D, 0.6)], 'base', WOODM, X)
    arch_frame(b, (xf + 0.008, 0, 0), Y, X, parch(dw + 0.02, dz + 0.03, 0.0, 3), 0.026, 'base', DARK_L, DARKM)
    o = V((xf + 0.013, 0, 1.38))
    poly(b, [o - Z * 0.07, o + Y * 0.11, o + Z * 0.07, o - Y * 0.11], [G_MID, G_DARK, G_MID, G_DARK], 'glRu', GLOW, X)
    poly(b, [o + X * 0.004 - Z * 0.035, o + X * 0.004 + Y * 0.04, o + X * 0.004 + Z * 0.035, o + X * 0.004 - Y * 0.04], G_HOT, 'glRu', GLOW, X)

def build_piers(b):
    """Corner piers with black spike pinnacles, the buttress piers, the terrace railings, the corner struts."""
    for sx, sy in CORNERS:
        q = (sx * CP, sy * CP)
        stack(b, q, [(0.0, 0.20, 0.20), (0.30, 0.20, 0.20), (0.34, CPH, CPH)], 'piers', dark(0.0, 0.4), DARKM, cap=None)
        stack(b, q, [(0.30, CPH, CPH), (2.0, CPH, CPH)], 'piers', stone(0.0, 2.0), cap=None)
        stack(b, q, [(2.0, 0.20, 0.20), (2.10, 0.20, 0.20), (2.16, 0.15, 0.15)], 'piers', dark(2.0, 2.2), DARKM, cap=DARK)
        top = V((q[0], q[1], 2.14))
        cone(b, rect(q, 0.15, 0.15, top.z), top + Z * 1.25, 'pin', DARK, DARK_L, DARKM)
        for f in (0.25, 0.5):
            for ax, ay in CORNERS:
                p = top + V((ax * 0.15 * (1 - f), ay * 0.15 * (1 - f), 1.25 * f - 0.02))
                spike(b, p, 0.13, 0.024, 'pin', (ax * 0.07, ay * 0.07), DARK, DARK_L, DARKM)
        bar(b, (sx * (CP - 0.02), sy * (CP - 0.02), 2.02), (sx * (M1 + 0.02), sy * (M1 + 0.02), ZB - 0.12), 0.065, 0.10, 'fly', stone(2.0, ZB))
    for a in range(4):
        d, t = dirs(a)
        for s in (-1, 1):
            pier(b, d * BW + t * (s * MP), t, d, 0.13, [(1.05, 0.14), (ZT, 0.09)], 'piers')
            slit(b, d * (BW + 0.14) + t * (s * MP), t, d, 0.04, 0.45, 0.72)
        for sx, sy in CORNERS:
            q = V((sx * CP, sy * CP, 0))
            if abs(d.dot(V((sx, sy, 0))) - 1) < 0.1:
                slit(b, q + d * CPH + t * t.dot(q), t, d, 0.055, 0.50, 0.92)
        for i in range(-9, 10):
            y = i * 0.125
            if abs(abs(y) - MP) > 0.17 and (a or abs(y) > 0.3):
                spike(b, d * (BW + 0.03) + t * y + Z * (ZT - 0.12), -0.11, 0.035, 'base', c0=DARK_L, c1=DARK, mat=DARKM)
        r = BW - 0.01
        for y0, y1 in ((-CP + CPH + 0.03, -MP - 0.19), (-MP + 0.19, MP - 0.19), (MP + 0.19, CP - CPH - 0.03)):
            railing(b, d * r + t * y0 + Z * ZT, d * r + t * y1 + Z * ZT, 'rail')

def build_mid(b):
    """The middle storey: lower stage with nest niches, drapes, the band and the perches; upper stage with two rows of
    nest niches, corner pilasters, the bat over the sword on +X, rune strips elsewhere, cornice and parapet terrace."""
    c0 = (0, 0)
    stack(b, c0, [(ZT, M1, M1), (ZB - 0.06, M1, M1)], 'mid1', stone(ZT, ZB), cap=None)
    stack(b, c0, [(ZB - 0.06, M1 + 0.06, M1 + 0.06), (ZB + 0.08, M1 + 0.06, M1 + 0.06), (ZB + 0.14, M2, M2)], 'mid1', dark(ZB - 0.06, ZB + 0.14), DARKM, cap=DARK)
    stack(b, c0, [(ZB, M2, M2), (ZM - 0.14, M2, M2)], 'mid2', stone(ZB, ZM), cap=None)
    stack(b, c0, [(4.00, M2 + 0.03, M2 + 0.03), (4.06, M2 + 0.03, M2 + 0.03)], 'mid2', dark(4.0, 4.06), DARKM, cap=DARK_L)
    stack(b, c0, [(ZM - 0.14, M2, M2), (ZM - 0.06, M2 + 0.09, M2 + 0.09), (ZM, M2 + 0.09, M2 + 0.09)], 'mid2', dark(ZM - 0.14, ZM), DARKM, cap=DARK)
    for sx, sy in CORNERS:
        stack(b, (sx * M1, sy * M1), [(ZT, 0.11, 0.11), (ZB - 0.06, 0.11, 0.11)], 'mid1', stone(ZT - 0.6, ZB + 0.6), cap=None)
        stack(b, (sx * M2, sy * M2), [(ZB + 0.1, 0.10, 0.10), (ZM - 0.14, 0.10, 0.10)], 'mid2', stone(ZB - 0.6, ZM + 0.6), cap=None)
        stack(b, (sx * (M2 + 0.02), sy * (M2 + 0.02)), [(ZM, 0.15, 0.15), (ZM + 0.24, 0.15, 0.15)], 'mid2', dark(ZM, ZM + 0.24), DARKM, cap=DARK_L)
    for a in range(4):
        d, t = dirs(a)
        for y in (-0.64, -0.22, 0.22, 0.64):
            niche(b, d * M1 + t * y, t, d, 0.125, 2.02, 2.72, 'glM1', None, 'mid1', True)
        drape(b, d * M1, t, d, 0.30, 3.00, 0.14, 'mid1')
        # the perch: a slab on a corbel
        o = d * M1
        wbox(b, o, t, d, -0.14, 0.14, ZB - 0.02, ZB + 0.08, 0.42, 'mid1', dark(ZB, ZB + 0.1), DARKM, DARK_L)
        rg = lambda z, dp, w: [o - t * w + Z * z, o + t * w + Z * z, o + t * w + d * dp + Z * z, o - t * w + d * dp + Z * z]
        loft(b, [rg(ZB - 0.40, 0.07, 0.07), rg(ZB - 0.02, 0.38, 0.09)], dark(ZB - 0.4, ZB), 'mid1', DARKM)
        o = d * M2
        for z0, zt in ((3.30, 3.90), (4.14, 4.74)):
            for y in (-0.52, 0.52):
                niche(b, o + t * y, t, d, 0.135, z0, zt, 'glM', 'coM%d' % ((a + (y > 0)) % 2), 'mid2', True)
        if a == 0:
            sword_and_bat(b, o, t, d)
        else:
            wbox(b, o, t, d, -0.11, 0.11, 3.32, 4.86, 0.03, 'mid2', dark(3.3, 4.9), DARKM)
            runes(b, o + d * 0.03, t, d, 3.42, 4.76, 5, 'glRu', 2.0 * a)
        # parapet
        r = M2 + 0.05
        bar(b, d * r - t * (M2 - 0.1) + Z * (ZM + 0.19), d * r + t * (M2 - 0.1) + Z * (ZM + 0.19), 0.035, 0.03, 'mid2', DARK_L, DARKM)
        for i in range(6):
            y = (M2 - 0.25) * (2 * i / 5 - 1)
            p = d * r + t * y
            stack(b, (p.x, p.y), [(ZM, 0.028, 0.028), (ZM + 0.17, 0.028, 0.028)], 'mid2', dark(ZM, ZM + 0.2), DARKM, cap=None)

def sword_and_bat(b, o, t, n):
    """The relief on the door face: a stone sword, point down, under a bat with spread wings."""
    o, t, n = V(o), V(t), V(n)
    at = lambda y, z, dp: o + t * y + Z * z + n * dp
    wbox(b, o, t, n, -0.055, 0.055, 3.50, 4.20, 0.04, 'mid2', dark(3.3, 4.3), DARKM)
    poly(b, [at(-0.055, 3.50, 0.04), at(0.055, 3.50, 0.04), at(0, 3.30, 0.04)], [DARK_L, DARK_L, DARK], 'mid2', DARKM, n)
    poly(b, [at(-0.055, 3.50, 0.0), at(0, 3.30, 0.04), at(-0.055, 3.50, 0.04)], DARK, 'mid2', DARKM, -t)
    poly(b, [at(0.055, 3.50, 0.0), at(0.055, 3.50, 0.04), at(0, 3.30, 0.04)], DARK, 'mid2', DARKM, t)
    wbox(b, o, t, n, -0.19, 0.19, 4.20, 4.27, 0.055, 'mid2', DARK_L, DARKM, DARK_L)
    wbox(b, o, t, n, -0.03, 0.03, 4.27, 4.46, 0.045, 'mid2', dark(4.2, 4.5), DARKM, DARK_L)
    c = at(0, 4.80, 0.05)
    b.blob(c, Z * 0.10, 0.05, 0.045, 'mid2', lambda t_, th, co: mix(GARG_D, GARG, t_), up=n, n=6, k=4, mat=DARKM)
    b.blob(c + Z * 0.12, Z * 0.045, 0.04, 0.04, 'mid2', GARG, up=n, n=6, k=3, mat=DARKM)
    for s in (1, -1):
        spike(b, c + t * (s * 0.025) + Z * 0.14, 0.08, 0.016, 'mid2', (0, 0), GARG_D, GARG, DARKM)
        w = lambda y, z: at(s * y * 0.75, 4.80 + (z - 2.70) * 0.75, 0.03)
        wingfan(b, [w(0.05, 2.76), w(0.10, 2.90), w(0.26, 3.02), w(0.56, 2.98), w(0.47, 2.84), w(0.44, 2.66), w(0.33, 2.76), w(0.27, 2.60),
                    w(0.17, 2.70), w(0.06, 2.62)], GARG_D, WING, 'mid2', DARKM, n)

def build_top(b):
    """The top storey: lancets, drapes, corner pilasters, horned cornice, the railed roof with its corner posts."""
    c0 = (0, 0)
    stack(b, c0, [(ZM, T + 0.05, T + 0.05), (ZM + 0.14, T + 0.05, T + 0.05), (ZM + 0.20, T, T)], 'top', dark(ZM, ZM + 0.2), DARKM, cap=None)
    stack(b, c0, [(ZM, T, T), (ZR - 0.18, T, T)], 'top', stone(ZM, ZR), cap=None)
    stack(b, c0, [(ZR - 0.18, T, T), (ZR - 0.07, T + 0.10, T + 0.10), (ZR, T + 0.10, T + 0.10)], 'top', dark(ZR - 0.18, ZR), DARKM, cap=None)
    poly(b, rect(c0, T + 0.10, T + 0.10, ZR), mix(DARK, DARK_L, 0.25), 'top', BASEM, Z)       # the roof deck takes no paint
    for sx, sy in CORNERS:
        stack(b, (sx * T, sy * T), [(ZM + 0.2, 0.075, 0.075), (ZR - 0.18, 0.075, 0.075)], 'top', stone(ZM - 0.6, ZR + 0.6), cap=None)
        spike(b, (sx * (T + 0.08), sy * (T + 0.08), ZR - 0.10), 0.07, 0.05, 'top', (sx * 0.20, sy * 0.20), DARK, DARK_L, DARKM)
        stack(b, (sx * T, sy * T), [(ZR, 0.14, 0.14), (ZR + 0.24, 0.14, 0.14)], 'top', dark(ZR, ZR + 0.24), DARKM, cap=DARK_L)
    for a in range(4):
        d, t = dirs(a)
        o = d * T
        for y in (-0.26, 0.26):
            niche(b, o + t * y, t, d, 0.125, 5.50, 6.22, 'glT', 'coT', 'top')
        drape(b, o, t, d, 0.36, 6.50, 0.12, 'top')
        r = T + 0.04
        railing(b, d * r - t * (T - 0.16) + Z * ZR, d * r + t * (T - 0.16) + Z * ZR, 'rail3', 0.27)

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                         # nothing leaves the footprint or the ground
        co = V(co)
        return vert(V((max(-H, min(H, co.x)), max(-H, min(H, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_ground(b)
    build_base(b)
    build_piers(b)
    build_mid(b)
    build_top(b)
    for a in range(4):
        d, t = dirs(a)
        for k, s in enumerate((-1, 1)):
            foot = d * (BW + 0.06) + t * (s * MP) + Z * (ZT + 0.07)
            bigbone(b, foot, foot + Z * 0.62, d * (M1 + 0.09) + t * (s * 0.40) + Z * (ZB - 0.10), d, 'bb%d' % (2 * a + k))
    for i, (p, yaw) in enumerate(BANNER_AT):
        with moved(b, lm(p, yaw)):
            banner(b, (0, 0, BANNER_Z), 0.22, 0.95, 'bn%d' % i)
    for i, (p, yaw, z, sc, wings) in enumerate(GARGOYLES):
        with moved(b, lm(p, yaw, z) @ Matrix.Scale(sc, 4)):
            gargoyle(b, 'g%d' % i, 'g%dwl' % i if wings else 'g%d' % i, 'g%dwr' % i if wings else 'g%d' % i)
    b.vert = vert

# ------------------------------------------------------------------ clips
BANN = [n for n, _ in BANNERS]
WINGN = [n for n, _, _ in WINGS]
GLOWN = ['glB', 'glM1', 'glM', 'coM0', 'coM1', 'glT', 'coT', 'glRu']
SCALED = ['base', 'piers', 'pin', 'rail', 'mid1', 'fly', 'mid2', 'top', 'rail3'] + GLOWN + BIGB + BANN + WINGN + GARGS
MOVED = sorted(set(GARGS + BANN + WINGN + BIGB + sorted(HZ)))
OFF = (0.002, 0.002, 0.002)
CORES = [('coM0', 0.06, 1, 0.0), ('coM1', 0.06, 1, 2.6), ('coT', 0.09, 2, 4.2)]

def rest():
    """Every animated bone at rest: each clip keys them all."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, (n, ax) in enumerate(BANNERS):
        fk[n] = (Matrix.Rotation((4.0 * sin(w + 1.7 * i) + 1.5 * sin(2 * w + i)) * D, 4, ax), (0, 0, 0))
    for i, (n, ax, amp) in enumerate(WINGS):
        fk[n] = (Matrix.Rotation(amp * D * sin(w + 1.3 * (i // 2)), 4, ax), (0, 0, 0))
    for n, k, sp, ph in CORES:                                # the bright layers sink behind the panes and come back
        c = 1 - k * ss(0.0, 0.7, sin(w * sp + ph) - 0.15)
        sc[n] = (c, 1.0, c)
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

def light(f, t0, k=0.9):
    """Window panes that slide out of the wall at t0."""
    c = curve([(t0, k, 's'), (t0 + 5, 1.0, 's')], f)
    return OFF if f < t0 else (c, 1.0, c)

def construct(f):
    fk, sc = rest()
    sc['base'] = courses(f, 1, 12, 5)
    sc['piers'] = courses(f, 5, 16, 5)
    sc['pin'] = up(f, 16, 7)
    sc['mid1'] = courses(f, 14, 25, 4)
    sc['fly'] = up(f, 24, 6)
    sc['rail'] = up(f, 22, 6)
    for i, n in enumerate(BIGB):                              # the bones swing up into place
        t0 = 26 + 0.8 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 7, 0.2))
    sc['mid2'] = courses(f, 27, 41, 6)
    sc['top'] = courses(f, 41, 51, 4)
    sc['rail3'] = up(f, 51, 6)
    for i, n in enumerate(GARGS):
        t0 = 50 + 0.7 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 5, 0.3))
        fk[n] = (I4, (0, 0, 0.3 * (1 - curve([(t0, 0.0, 's'), (t0 + 8, 1.0, 'o')], f))))
    for i, n in enumerate(BANN):
        sc[n] = up(f, 56 + 0.5 * i, 6)
    sc['glB'], sc['glM1'], sc['glM'], sc['glT'], sc['glRu'] = light(f, 60), light(f, 62), light(f, 64), light(f, 66), light(f, 63)
    sc['coM0'], sc['coM1'], sc['coT'] = light(f, 66), light(f, 67), light(f, 68)
    for n, z in HZ.items():                                   # what is still hidden waits in the foundation
        if sc.get(n) == OFF:
            fk[n] = (I4, (0, 0, -z))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: 'left' is the +Y flank
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up_, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up_, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up_, -cr_, cu, W, False, False)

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

NOTE = ('The walls are dark red brick and the trim, piers, cornices and pinnacles are near-black stone: all of it must stay as dark as rendered, '
        'never pale, pink or orange. Only the big bones are pale ivory and the gargoyles mid grey stone. The red arched niches, windows and runes glow '
        'exactly as rendered: keep their shapes and paint nothing over them. Keep every wall, pier, bone, railing and gargoyle exactly where the '
        'render shows it and add no parts, no ground, no banners on poles.')
TOP_NOTE = NOTE + (' Seen from above: three stepped square terraces of plain near-black stone slabs, painted right to the outer edge of the base, '
                   'with iron railings, grey gargoyles on the corners and four black pinnacle tips at the outer corners.')
FB_NOTE = (' The tower is exactly as narrow as rendered: nothing stands beside it, no flying arches, no side wings, no extra piers and '
           'no gargoyles outside its outline; the grey background begins right at the rendered outline.')

UNIT = dict(
    slug='gargoyle_rookery',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/gargoyle_rookery_idle.png',
    describe='a tall square gothic vampire tower of dark red brick with near-black stone trim in three stepped storeys: a wide low base storey with a small gabled door, corner piers with black spike pinnacles and tattered dark red banners, buttress piers and a terrace with black iron spear railings; a tall middle storey with rows of small arched niches glowing red with straw nests on their sills, a stone bat above a stone sword, glowing red runes, stone perches; a smaller top storey with glowing red lancet windows, red cloth drapes and a flat railed roof; huge pale ivory bones with skull-like knuckles leaning against the middle storey like flying buttresses; grey stone winged gargoyles crouching on the perches and on the corners of the terraces and the roof',
    paint_style='hand-painted dark gothic fantasy architecture: dark red brick walls with fine darker mortar joints and a few worn bricks, near-black charcoal stone piers, cornices, window frames and flagstone terraces with lighter worn edges, black wrought iron railings, pale ivory bones with brown shading and cracks, mid grey stone gargoyles with chiselled detail, straw-coloured nests, dark red tattered cloth, dark brown wooden door. Dark overall with strong contrast between dark red brick, near-black stone, ivory bone and glowing red. Matte, nothing metallic or shiny, no snow, no moss, no pale or pink walls.',
    paint_notes={'side': NOTE, 'front': NOTE + FB_NOTE, 'back': NOTE + FB_NOTE, 'top': TOP_NOTE},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
