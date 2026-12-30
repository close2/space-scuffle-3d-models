"""Vampire Keep (Nocturne Coven, upgrade of the Crypt Citadel, footprint 5 x 5 cells = 5 x 5 m): a tall gothic hall of
near-black stone with a steep slate roof, iron cresting, two transepts and four spires stands in the rear half of the
footprint between two low crenellated wings with square corner bastions and dark red banners. Its gabled portal (a
wooden double door under a big red window, a skull and crossbones in the gable, two turrets) faces +X and opens onto a
raised terrace. Two balustraded stairs lead down from the terrace: on the -Y side by a landing and a second flight,
on the +Y side in one flight. Between them, against the terrace wall, a two-tier blood fountain with gargoyles.
Run: ../../kit/unit.sh buildings/vampire_keep stills clip=Idle clip=Construct

Fit to the square: the artwork's plan is the block of hall and wings (rear half) plus the stairs and the fountain court
(front half); the stairs run along the footprint's -Y and +Y edges to its +X edge, the fountain's basin reaches that
edge between them, so the plan fills the square and only the fountain court is open ground.
Axes: portal +X; the game camera sees the +X and -Y faces. No weapon, so no fx_muzzle. Glow materials are constant:
windows light by sliding out of the wall. Idle: window cores flicker, blood streams pulse with drops running down,
ripples cross the pool, banners sway, gargoyles shift their wings. Construct: terrace, stairs and fountain bowl, wings
course by course, bastions, hall, roof, spires and ornaments, windows light, the blood fills last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, acos

# ------------------------------------------------------------------ colours and materials
STONE_D = L(0.085, 0.085, 0.095); STONE = L(0.18, 0.18, 0.20); STONE_L = L(0.33, 0.33, 0.36)
SHADE = L(0.035, 0.035, 0.04)
ROOF = L(0.11, 0.11, 0.13); ROOF_L = L(0.22, 0.22, 0.25); IRON = L(0.035, 0.035, 0.045); IRON_L = L(0.13, 0.13, 0.15)
BONE = L(0.74, 0.68, 0.54); BONE_D = L(0.46, 0.41, 0.31)
CLOTH = L(0.44, 0.05, 0.06); CLOTH_D = L(0.20, 0.02, 0.03)
PAVE = L(0.20, 0.19, 0.20); PAVE_R = L(0.30, 0.14, 0.13)
WOOD = L(0.26, 0.17, 0.11); WOOD_D = L(0.13, 0.085, 0.06)
GARG = L(0.19, 0.19, 0.21); GARG_D = L(0.09, 0.09, 0.10); WING = L(0.15, 0.08, 0.09)
G_DARK = L(0.36, 0.02, 0.03); G_MID = L(0.80, 0.07, 0.06); G_HOT = L(0.98, 0.24, 0.15); G_CORE = L(1.0, 0.52, 0.36)
BL_D = L(0.30, 0.01, 0.02); BL_M = L(0.60, 0.03, 0.04); BL_B = L(0.95, 0.13, 0.10)
STONEM, TRIM, CLOTHM, PAVEM, GLOW, BLOOD, BASEM, WOODM = range(8)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),                       # walls, roofs, iron, gargoyles: near-black
    dict(name='Trim', rough=0.75, coat=0.05),                       # bone: spikes, frames, balusters, skulls
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Paving', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.30, rough=0.4, paint=False),           # windows and runes: tones from vertex colours
    dict(name='Blood', emit=0.22, rough=0.12, coat=0.6, paint=False),
    dict(name='Base', rough=0.95, coat=0.0, paint=False),           # the foundation slab, bare at the start of Construct
    dict(name='Wood', rough=0.8, coat=0.0),
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
STONE_DARKEN = 1.0                 # factor on the stone's texels after the bake (see bake_atlas below)

# ------------------------------------------------------------------ layout (metres)
H = 2.5                            # half footprint
WO = 2.42                          # outer wall faces of the wings (base courses and bastions reach H)
XF = 0.10                          # front wall of the wings
XP = 0.34                          # the portal's facade (the hall's front gable)
HX0, HY0, HY1 = -2.42, -0.55, 1.00 # hall: rear wall, side walls
HYC = (HY0 + HY1) / 2
TX0, TX1, TY0, TY1 = -2.10, -0.95, -1.05, 1.50      # transepts: along x, gable faces
TXC = (TX0 + TX1) / 2
Z_T, Z_L = 1.15, 0.72              # terrace, landing of the -Y stair
Z_W = 2.30                         # wall walk of the wings
Z_E, Z_R, Z_TR = 3.40, 4.60, 4.35  # hall: eaves, main ridge, transept ridge
XT = 1.10                          # front edge of the terrace and the landing
SY0, SY1, SY2 = -1.65, -0.60, 1.70 # -Y stair: inner edge of the lower flight, top of the upper flight; +Y stair: inner edge
BR = 0.33                          # half side of a bastion
BC = H - BR - 0.03
# bastions: name, centre, height, yaws of the faces with a banner
BASTIONS = [
    ('bast0', (XF + 0.04 - BR, -BC), 2.75, (0, -90)),
    ('bast1', (XF + 0.04 - BR, BC), 2.75, (0, 90)),
    ('bast2', (-BC, -BC), 2.90, (-90, 180)),
    ('bast3', (-BC, BC), 2.90, (90, 180)),
]
# towers: body bone, centre, half side, first string course, top of the shaft, tip of the roof
TOWERS = [
    ('tur0', (XP - 0.03, HY0 + 0.03), 0.17, 2.40, 3.80, 4.95),
    ('tur1', (XP - 0.03, HY1 - 0.03), 0.17, 2.40, 3.80, 4.95),
    ('tow0', (-2.20, -0.62), 0.20, 3.30, 4.10, 5.20),
    ('tow1', (-0.78, 1.18), 0.20, 3.30, 4.40, 5.65),
]
# gargoyles: position, yaw (degrees), height of the seat, scale
GARGOYLES = [
    ((XP + 0.02, HY0 - 0.27), -35, 3.12, 1.2), ((XP + 0.02, HY1 + 0.27), 35, 3.12, 1.2),
    ((TX0 + 0.10, TY0 - 0.08), -90, 3.22, 1.15), ((TX1 - 0.10, TY0 - 0.08), -90, 3.22, 1.15),
    ((TX0 + 0.10, TY1 + 0.08), 90, 3.22, 1.15), ((TX1 - 0.10, TY1 + 0.08), 90, 3.22, 1.15),
    ((1.34, -0.52), 25, 0.50, 0.9), ((1.34, 0.72), -25, 0.50, 0.9),
]
FC = (1.74, 0.10)                  # the fountain's axis
NSTREAM = 4

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

def lm(pos, yaw=0.0, z=0.0):
    """Local frame: origin at pos (x, y), turned by yaw degrees about Z, lifted to z."""
    return Matrix.Translation((pos[0], pos[1], z)) @ Rz(yaw * D)

def spout(t):
    """The stream from the wall gargoyle into the upper bowl, t = 0..1."""
    return V((XT + 0.14 + 0.36 * t, FC[1], 0.95 + 0.03 * t - 0.33 * t * t))

def fall(a):
    """A stream from the upper bowl's lip at angle a into the pool."""
    return lambda t: V((FC[0], FC[1], 0)) + P(0.255 + 0.10 * t, a, 0.665 + 0.05 * t - 0.47 * t * t)

PATHS = [spout, fall(0.0), fall(115 * D), fall(-115 * D)]

# ------------------------------------------------------------------ bones (all vertical: scale y is height)
BANNERS, WINGS, GARGS = [], [], []      # (bone, sway axis), (bone, axis), bone: filled here, used by the clips
HZ = {}                                 # bones whose head is above the ground: head height

def vbone(name, p, parent='root'):
    p = V(p)
    bone(name, p, p + Z * 0.1, parent)
    if parent == 'root' and p.z > 0.05:
        HZ[name] = p.z

def make_bones():
    bone('root', (0, 0, 0), (0, 0, 0.1), None)
    for n, p in (('terr', (0.6, 1.0, 0)), ('stL', (0.6, -1.6, 0)), ('stR', (1.8, 2.1, 0)), ('fount', (FC[0], FC[1], 0)),
                 ('wingL', (-1.16, -1.5, 0)), ('wingR', (-1.16, 1.75, 0)), ('hall', (-1.0, HYC, 0)),
                 ('roof', (-1.0, HYC, Z_E - 0.05)), ('crest', (-1.0, HYC, Z_R - 0.06)), ('crestT', (TXC, HYC, Z_TR - 0.06)),
                 ('skull', (XP - 0.05, HYC, 4.05)), ('orn', (XP - 0.05, HYC, 2.4)),
                 ('glWL', (-1.16, -1.5, 1.2)), ('glWR', (-1.16, 1.75, 1.2)), ('glH', (-1.0, HYC, 2.8)), ('glT', (0.6, 0.3, 0.5))):
        vbone(n, p)
    for g in ('WL', 'WR', 'H'):
        for i in range(2):
            vbone('co%s%d' % (g, i), BONES['gl' + g][0], 'gl' + g)
    for i, (name, c, half, zn, zs, tip) in enumerate(TOWERS):
        vbone(name, (c[0], c[1], 0))
        vbone('sp%d' % i, (c[0], c[1], zs - 0.12))
        vbone('tg%d' % i, (c[0], c[1], zs - 0.25))
    for name, c, h, faces in BASTIONS:
        vbone(name, (c[0], c[1], 0))
        for k, f in enumerate(faces):
            m = lm(c, f)
            vbone('ban_%s_%d' % (name, k), m @ V((BR, 0, h - 0.34)), name)
            BANNERS.append(('ban_%s_%d' % (name, k), m.to_3x3() @ Y))
    for i, (p, yaw, z, s) in enumerate(GARGOYLES):
        g = 'g%d' % i
        m = lm(p, yaw, z) @ Matrix.Scale(s, 4)
        vbone(g, m @ V((0, 0, -0.1)))
        for sd, n in ((1, 'wl'), (-1, 'wr')):
            vbone(g + n, m @ V((-0.03, sd * 0.05, 0.24)), g)
            WINGS.append((g + n, m.to_3x3() @ X * sd))
        GARGS.append(g)
    vbone('pool', (FC[0], FC[1], 0.14)); vbone('pool2', (FC[0], FC[1], 0.60))
    for i in range(2):
        vbone('rip%d' % i, (FC[0], FC[1], 0.25))
    for i, path in enumerate(PATHS):
        vbone('st%d' % i, path(0.0)); vbone('dr%d' % i, path(0.0))

make_bones()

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

def pwindow(b, o, t, n, w, z0, zt, pane_bone, core_bone=None, frame_bone=None, k=3):
    """A pointed window on the wall through o (a point at z = 0) with tangent t and outward normal n: an unpainted
    glowing pane (dark rim, red middle) just proud of the wall, optionally a brighter core and a bone frame."""
    o, t, n = V(o), V(t), V(n)
    fan(b, [o + t * y + Z * z + n * 0.013 for y, z in parch(w, zt, z0, k)], o + Z * (z0 + 0.42 * (zt - z0)) + n * 0.013, G_DARK, G_MID, pane_bone, GLOW, n)
    if core_bone:
        zc, hh = z0 + 0.42 * (zt - z0), 0.30 * (zt - z0)
        poly(b, [o + t * y + Z * z + n * 0.013 for y, z in ((0, zc - hh), (0.5 * w, zc), (0, zc + hh), (-0.5 * w, zc))],
             [G_MID, G_CORE, G_CORE, G_MID], core_bone, GLOW, n)
    if frame_bone:
        arch_frame(b, o + n * 0.008, t, n, parch(w + 0.014, zt + 0.02, z0 - 0.01, k), 0.016, frame_bone)

def rose(b, o, t, n, r, pane_bone, core_bone, frame_bone, k=12):
    """A round rose window centred on o: glowing pane, brighter heart, bone ring."""
    o, t, n = V(o), V(t), V(n)
    at = lambda a, rr, off: o + n * off + (t * cos(a) + Z * sin(a)) * rr
    fan(b, [at(2 * pi * i / k, r, 0.006) for i in range(k)], o + n * 0.006, G_DARK, G_MID, pane_bone, GLOW, n)
    fan(b, [at(2 * pi * i / 8, r * 0.42, 0.013) for i in range(8)], o + n * 0.013, G_MID, G_CORE, core_bone, GLOW, n)
    b.tube([at(2 * pi * i / k, r + 0.012, 0.01) for i in range(k + 1)], [(0.024, 0.02)] * (k + 1), frame_bone, BONE, n=4, up=n, mat=TRIM, caps=(False, False))

def banner(b, o, w, h, bone_):
    """A dark red banner with a pointed end, hanging from o on a face whose normal is +x (the bone's head is at o)."""
    o = V(o)
    rows = [(0.0, 0.014), (-0.35 * h, 0.018), (-0.80 * h, 0.026)]
    loft(b, [[o + V((dx, s * w / 2, dz)) for s in (-1, 1)] for dz, dx in rows],
         lambda i, j, co: mix(CLOTH, CLOTH_D, 0.25 + 0.3 * i), bone_, CLOTHM, closed=False, out=X)
    poly(b, [o + V((0.026, -w / 2, -0.80 * h)), o + V((0.026, w / 2, -0.80 * h)), o + V((0.03, 0, -h))], [CLOTH_D, CLOTH_D, CLOTH], bone_, CLOTHM, X)
    b.tube([o + V((0.016, -w / 2 - 0.02, 0.0)), o + V((0.016, w / 2 + 0.02, 0.0))], [(0.014, 0.014)] * 2, bone_, BONE, n=4, mat=TRIM, capk=0.3)

def spire(b, c, half, z0, tip, bone_):
    """A thin pointed roof on a square tower of half side `half` whose shaft ends at z0: eave, four gablets, a steep
    pyramid to the tip and four bone pinnacles at the corners."""
    block(b, (c[0] - half - 0.03, c[1] - half - 0.03, z0 - 0.01), (c[0] + half + 0.03, c[1] + half + 0.03, z0 + 0.05), bone_, ROOF_L, cap=ROOF)
    cone(b, rect(c, half + 0.01, half + 0.01, z0 + 0.05), (c[0], c[1], tip), bone_, ROOF, ROOF_L)
    g = min(0.34, (tip - z0) * 0.3)
    for a in range(4):
        d, t = V((cos(a * pi / 2), sin(a * pi / 2), 0)), V((-sin(a * pi / 2), cos(a * pi / 2), 0))
        p = V((c[0], c[1], z0 + 0.05)) + d * (half + 0.032)
        cone(b, [p - t * half * 0.72, p + t * half * 0.72, p + t * half * 0.72 - d * 0.12, p - t * half * 0.72 - d * 0.12],
             p + Z * g - d * (0.02 + half * g / (tip - z0)), bone_, STONE, STONE_L)
        q = V((c[0], c[1], z0 + 0.05)) + (d + t) * (half - 0.01)
        spike(b, q, g * 0.95, 0.042, bone_)

def tower(b, c, half, z_nave, z_shaft, tip, body_bone, spire_bone, glow_bone):
    """A square tower at c: shaft with two bone string courses, a tall glowing belfry window in every face and a spire."""
    stack(b, c, [(0.0, half + 0.02, half + 0.02), (0.10, half + 0.02, half + 0.02), (0.14, half, half), (z_shaft, half, half)], body_bone, cap=STONE_D)
    for z in (z_nave, z_shaft - 0.52):
        block(b, (c[0] - half - 0.014, c[1] - half - 0.014, z - 0.035), (c[0] + half + 0.014, c[1] + half + 0.014, z), body_bone, BONE_D, TRIM, cap=BONE)
    for sx in (1, -1):                                        # bone pinnacles on the corners at the belfry's foot
        for sy in (1, -1):
            spike(b, (c[0] + sx * (half + 0.005), c[1] + sy * (half + 0.005), z_shaft - 0.52), 0.20, 0.028, body_bone)
    for a in range(4):
        d, t = V((cos(a * pi / 2), sin(a * pi / 2), 0)), V((-sin(a * pi / 2), cos(a * pi / 2), 0))
        o = V((c[0], c[1], 0)) + d * half
        pwindow(b, o, t, d, half * 0.36, z_shaft - 0.46, z_shaft - 0.05, glow_bone, None, body_bone, k=2)
    spire(b, c, half, z_shaft, tip, spire_bone)

def gargoyle(b, bone_, wl, wr):
    """A crouching winged gargoyle about 0.35 high (wings 0.5), facing +x, sitting on z = 0; a bone per wing."""
    body = lambda t, th, co: mix(GARG_D, GARG, ss(0.0, 0.3, co.z))
    b.tube([(-0.07, 0, 0.05), (-0.05, 0, 0.15), (0.02, 0, 0.25), (0.06, 0, 0.30)], [(0.10, 0.075), (0.095, 0.085), (0.075, 0.06), (0.04, 0.04)],
           bone_, body, n=6, up=X, e=2.5, capk=0.3)
    b.blob((0.105, 0, 0.315), X * 0.07, 0.05, 0.045, bone_, GARG, up=Z, n=6, k=4)
    for s in (1, -1):
        b.blob((-0.02, s * 0.09, 0.07), X * 0.085, 0.045, 0.065, bone_, body, up=Z, n=6, k=4)
        b.tube([(0.05, s * 0.065, 0.22), (0.10, s * 0.07, 0.0)], [(0.028, 0.028), (0.022, 0.022)], bone_, body, n=4, capk=0.2)
        spike(b, (0.075, s * 0.035, 0.34), 0.09, 0.016, bone_, (-0.03, s * 0.02), GARG_D, GARG, STONEM)
        wb = wl if s > 0 else wr
        S, E = V((-0.03, s * 0.05, 0.24)), V((-0.09, s * 0.17, 0.47))
        T = [V((-0.15, s * 0.36, 0.42)), V((-0.16, s * 0.31, 0.29)), V((-0.12, s * 0.19, 0.18))]
        for p, q in zip([E] + T[:-1], T):
            poly(b, [S, p, q], [GARG_D, WING, WING], wb, STONEM, -X)
        b.tube([S, E, T[0]], [(0.016, 0.016), (0.014, 0.014), (0.006, 0.006)], wb, GARG, n=4, capk=0.3)

def statue(b, bone_, turn):
    """A robed statue with folded wings, 0.55 high, facing +x turned by `turn` degrees, standing on z = 0."""
    with moved(b, Rz(turn * D)):
        robe = lambda t, th, co: mix(GARG_D, GARG, ss(0.0, 0.45, co.z))
        b.tube([(0, 0, 0), (0, 0, 0.20), (0, 0, 0.36), (0.01, 0, 0.40)], [(0.095, 0.08), (0.075, 0.065), (0.07, 0.05), (0.03, 0.03)], bone_, robe,
               n=6, up=X, e=2.5, capk=0.2)
        b.blob((0.012, 0, 0.445), Z * 0.05, 0.036, 0.04, bone_, GARG, up=X, n=6, k=4)
        for s in (1, -1):
            S, Tp = V((-0.035, s * 0.04, 0.36)), V((-0.07, s * 0.11, 0.57))
            O, Bt = V((-0.085, s * 0.15, 0.30)), V((-0.07, s * 0.08, 0.05))
            poly(b, [S, Tp, O], [GARG_D, GARG, GARG_D], bone_, STONEM, -X)
            poly(b, [S, O, Bt], [GARG_D, GARG_D, GARG], bone_, STONEM, -X)

# ------------------------------------------------------------------ more helpers
def bar(b, p0, p1, hw, hh, bone_, color, mat=STONEM):
    """A rectangular bar from p0 to p1 (not vertical): half width hw across, half height hh along Z, open ends."""
    p0, p1 = V(p0), V(p1)
    d = p1 - p0
    side = V((-d.y, d.x, 0)).normalized()
    ring = lambda p: [p + side * hw - Z * hh, p + side * hw + Z * hh, p - side * hw + Z * hh, p - side * hw - Z * hh]
    loft(b, [ring(p0), ring(p1)], color, bone_, mat)

def post(b, p, bone_, h=0.46, r=0.055):
    """A newel post standing on p: stone shaft, bone pyramid."""
    p = V(p)
    stack(b, (p.x, p.y), [(p.z, r, r), (p.z + h - 0.10, r, r), (p.z + h - 0.07, r + 0.015, r + 0.015), (p.z + h - 0.04, r + 0.015, r + 0.015)], bone_,
          lambda i, j, co: mix(STONE, STONE_L, 0.5 * i / 3), cap=BONE_D)
    spike(b, (p.x, p.y, p.z + h - 0.04), 0.18, r * 0.8, bone_)

def balustrade(b, p0, p1, bone_, ends=(True, True)):
    """A balustrade from p0 to p1 (points on the floor or on a stair's nose line): rails, bone balusters, a thin dark
    core (so that the paint views do not project the gaps onto what stands behind) and newel posts."""
    p0, p1 = V(p0), V(p1)
    n = max(1, round(hypot(p1.x - p0.x, p1.y - p0.y) / 0.105))
    bar(b, p0 + Z * 0.03, p1 + Z * 0.03, 0.032, 0.03, bone_, BONE_D, TRIM)
    bar(b, p0 + Z * 0.30, p1 + Z * 0.30, 0.04, 0.025, bone_, BONE, TRIM)
    bar(b, p0 + Z * 0.165, p1 + Z * 0.165, 0.005, 0.11, bone_, SHADE)
    for i in range(n):
        p = p0.lerp(p1, (i + 0.5) / n)
        z = p.z + 0.06
        stack(b, (p.x, p.y), [(z, 0.020, 0.020), (z + 0.07, 0.027, 0.027), (z + 0.16, 0.012, 0.012), (z + 0.215, 0.02, 0.02)], bone_,
              lambda i_, j, co: mix(BONE_D, BONE, i_ / 3), TRIM, cap=None)
    for on, p in zip(ends, (p0, p1)):
        if on:
            post(b, p, bone_)

def flight(b, axis, a0, a1, w0, w1, zlo, zhi, n, bone_):
    """Stair steps as horizontal slabs (so the cheeks show courses): from the top end a0 (height zhi) down to a1
    (height zlo) along axis 0 (x) or 1 (y), between w0 and w1 on the other axis."""
    rise = (zhi - zlo) / n
    for k in range(1, n):
        e = a0 + (a1 - a0) * (n - k) / n
        z0, z1 = zlo + (k - 1) * rise, zlo + k * rise
        lo, hi = ((min(a0, e), w0, z0), (max(a0, e), w1, z1)) if axis == 0 else ((w0, min(a0, e), z0), (w1, max(a0, e), z1))
        t = hsh(k, a0, w0)
        block(b, lo, hi, bone_, lambda i, j, co, t=t: mix(STONE_D, STONE, 0.25 + 0.45 * t + 0.25 * i), cap=mix(STONE, STONE_L, 0.35 + 0.4 * t))

def window(b, o, t, n, w, z0, zt, gl, cores, frame_bone, mullion=False, k=3):
    """A pointed window on the wall through o (a point at z = 0) with tangent t and outward normal n: an unpainted
    glowing pane (dark rim, red middle), two brighter layers on the bones `cores` (they flicker), a bone frame and
    optionally a black mullion."""
    o, t, n = V(o), V(t), V(n)
    sh = parch(w, zt, z0, k)
    zc = z0 + 0.45 * (zt - z0)
    fan(b, [o + t * y + Z * z + n * 0.013 for y, z in sh], o + Z * zc + n * 0.013, G_DARK, G_MID, gl, GLOW, n)
    for i, (f, c0, c1) in enumerate(((0.66, G_MID, G_HOT), (0.36, G_HOT, G_CORE))):
        if cores:
            off = n * (0.018 + 0.004 * i)
            fan(b, [o + t * (y * f) + Z * (zc + (z - zc) * f) + off for y, z in sh], o + Z * zc + off, c0, c1, cores[i], GLOW, n)
    if frame_bone:
        arch_frame(b, o + n * 0.01, t, n, parch(w + 0.016, zt + 0.022, z0 - 0.012, k), 0.02, frame_bone)
        if mullion:
            b.tube([o + n * 0.026 + Z * z0, o + n * 0.026 + Z * (zt - 0.02)], [(0.011, 0.011)] * 2, frame_bone, IRON, n=4, up=n, mat=STONEM, caps=(False, False))

def runes(b, o, t, n, z0, z1, k, bone_, seed=0.0):
    """A column of k small glowing glyphs on a wall."""
    o, t, n = V(o) + V(n) * 0.013, V(t), V(n)
    for i in range(k):
        z = z0 + (z1 - z0) * (i + 0.5) / k
        r, hh = 0.022 + 0.014 * hsh(i, seed, 1), 0.5 * (z1 - z0) / k * (0.55 + 0.3 * hsh(i, seed, 2))
        if hsh(i, seed, 3) < 0.5:
            pts = [(0, -hh), (r, 0), (0, hh), (-r, 0)]
        else:
            pts = [(-r, -hh), (r, -hh * 0.4), (r * 0.3, hh), (-r, hh * 0.5)]
        poly(b, [o + t * y + Z * (z + dz) for y, dz in pts], [G_MID, G_HOT, G_MID, G_HOT], bone_, GLOW, n)

def teeth(b, p0, p1, n, bone_, pitch=0.16):
    """A row of bone teeth hanging from the line p0..p1 under a band on a wall with outward normal n."""
    p0, p1, n = V(p0), V(p1), V(n)
    t = (p1 - p0).normalized()
    k = max(1, round((p1 - p0).length / pitch))
    for i in range(k):
        p = p0.lerp(p1, (i + 0.5) / k)
        cone(b, [p - t * 0.035, p + t * 0.035, p + t * 0.035 + n * 0.03, p - t * 0.035 + n * 0.03], p + n * 0.012 - Z * 0.09, bone_, BONE, BONE_D, TRIM)

def buttress(b, o, t, n, w, d, z1, z2, bone_):
    """A buttress against the wall at o (z = 0): tangent t, normal n, half width w, depth d up to z1, sloping into
    the wall at z2; a bone obelisk stands at its foot."""
    o, t, n = V(o), V(t), V(n)
    ring = lambda z, dd: [o - t * w + Z * z, o + t * w + Z * z, o + t * w + n * dd + Z * z, o - t * w + n * dd + Z * z]
    loft(b, [ring(0.0, d), ring(z1, d), ring(z2, 0.004)], stone(0.0, z2), bone_)
    q = o + n * 0.036
    spike(b, (q.x, q.y, 0.0), 1.05, 0.04, bone_)

def merlon_run(b, axis, a0, a1, wout, sgn, z, bone_, every=3):
    """A parapet with merlons along axis 0 (x) or 1 (y) from a0 to a1: outer face at wout on the other axis, body
    toward sgn; every `every`-th merlon carries a bone spike."""
    box3 = lambda u0, u1, v0, v1, z0, z1: ((u0, min(v0, v1), z0), (u1, max(v0, v1), z1)) if axis == 0 else ((min(v0, v1), u0, z0), (max(v0, v1), u1, z1))
    lo, hi = box3(a0, a1, wout, wout + sgn * 0.10, z, z + 0.07)
    block(b, lo, hi, bone_, stone(z, z + 0.3))
    k = max(1, round((a1 - a0) / 0.33))
    for i in range(k):
        c = a0 + (a1 - a0) * (i + 0.5) / k
        hl = 0.3 * (a1 - a0) / k
        lo, hi = box3(c - hl, c + hl, wout, wout + sgn * 0.10, z + 0.07, z + 0.22)
        block(b, lo, hi, bone_, stone(z, z + 0.3))
        if i % every == 1:
            p = (c, wout + sgn * 0.05, z + 0.22) if axis == 0 else (wout + sgn * 0.05, c, z + 0.22)
            spike(b, p, 0.20, 0.03, bone_)

def skull(b, c, n, r, bone_):
    """A small skull at c looking along n."""
    c, n = V(c), V(n)
    b.blob(c, n * r, r * 0.92, r * 0.95, bone_, lambda t, th, co: mix(BONE_D, BONE, ss(c.z - r, c.z + r * 0.6, co.z)), up=Z, n=6, k=5, mat=TRIM)
    t = Z.cross(n)
    for s in (1, -1):
        e = c + n * (r * 0.93) + t * (s * r * 0.36) + Z * (r * 0.1)
        poly(b, [e - Z * r * 0.25, e + t * r * 0.25, e + Z * r * 0.25, e - t * r * 0.25], IRON, bone_, TRIM, n)

def bullskull(b, o, n, bone_):
    """A horned beast skull hung on a wall at o, looking along n."""
    o, n = V(o), V(n)
    t = Z.cross(n)
    b.blob(o + n * 0.035, Z * 0.13, 0.06, 0.04, bone_, lambda t_, th, co: mix(BONE_D, BONE, ss(o.z - 0.12, o.z + 0.1, co.z)), up=n, n=6, k=5, mat=TRIM)
    for s in (1, -1):
        b.tube([o + n * 0.04 + t * (s * 0.04) + Z * 0.08, o + n * 0.05 + t * (s * 0.13) + Z * 0.10, o + n * 0.05 + t * (s * 0.17) + Z * 0.20],
               [(0.022, 0.022), (0.016, 0.016), (0.004, 0.004)], bone_, BONE, n=4, mat=TRIM, capk=0.3)

def crockets(b, c, half, z0, tip, bone_):
    """Small bone spikes up the four edges of a spire and an iron finial."""
    for sx in (1, -1):
        for sy in (1, -1):
            for f in (0.28, 0.5, 0.72):
                q = V((c[0] + sx * half, c[1] + sy * half, z0 + 0.05)).lerp(V((c[0], c[1], tip)), f)
                spike(b, q - Z * 0.02, 0.10, 0.016, bone_, (sx * 0.06, sy * 0.06))
    spike(b, (c[0], c[1], tip - 0.06), 0.30, 0.014, bone_, c0=IRON, c1=IRON_L, mat=STONEM)

def gable(b, o, t, n, half, zt, bone_, pin=0.5):
    """A gable above the eave: o is the point under the apex at eave height, t the tangent, n the outward normal.
    Wall, bone coping with crockets and a pinnacle on the apex."""
    o, t, n = V(o), V(t), V(n)
    A, B_, C = o - t * half, o + t * half, o + Z * (zt - o.z)
    poly(b, [A, B_, C], [STONE, STONE, STONE_L], bone_, STONEM, n)
    for p in (A, B_):
        b.tube([p, C], [(0.035, 0.03)] * 2, bone_, BONE, n=4, up=n, mat=TRIM, capk=0.3)
        for i in (1, 2, 3):
            q = p.lerp(C, i / 4)
            spike(b, q + Z * 0.015, 0.13, 0.022, bone_)
    stack(b, (C.x, C.y), [(C.z - 0.03, 0.045, 0.045), (C.z + 0.10, 0.045, 0.045), (C.z + 0.13, 0.06, 0.06), (C.z + 0.16, 0.06, 0.06)], bone_,
          lambda i, j, co: mix(BONE_D, BONE, i / 3), TRIM, cap=BONE_D)
    spike(b, (C.x, C.y, C.z + 0.16), pin, 0.045, bone_)

def slope(b, e0, e1, r1, r0, bone_, rows=5, cols=6):
    """A roof slope between the eave e0..e1 and the ridge r0..r1, in uneven slate tones."""
    e0, e1, r1, r0 = V(e0), V(e1), V(r1), V(r0)
    rings = [[e0.lerp(r0, i / rows).lerp(e1.lerp(r1, i / rows), j / cols) for j in range(cols + 1)] for i in range(rows + 1)]
    nrm = (e1 - e0).cross(r0 - e0)
    nrm = (nrm if nrm.z > 0 else -nrm).normalized()
    for i in range(rows):                                     # each course of slates overlaps the one below
        loft(b, [[p + nrm * 0.022 for p in rings[i]], rings[i + 1]],
             lambda i_, j, co, i=i: mix(ROOF, ROOF_L, 0.05 + 0.25 * i / rows + 0.3 * i_ + 0.4 * hsh(co.x * 9.1, co.y * 7.3, co.z * 5.1)), bone_, STONEM,
             closed=False, out=nrm)
        poly(b, [rings[i][0], rings[i][-1], rings[i][-1] + nrm * 0.022, rings[i][0] + nrm * 0.022], SHADE, bone_, STONEM, -(rings[i + 1][0] - rings[i][0]))

def cresting(b, p0, p1, bone_):
    """Iron cresting along a ridge: two rails and a row of spikes, alternately tall and short."""
    p0, p1 = V(p0), V(p1)
    k = max(1, round((p1 - p0).length / 0.11))
    for z, hh in ((0.05, 0.012), (0.13, 0.008)):
        bar(b, p0 + Z * z, p1 + Z * z, 0.008, hh, bone_, IRON)
    for i in range(k + 1):
        p = p0.lerp(p1, i / k)
        spike(b, p, 0.27 if i % 2 == 0 else 0.18, 0.015, bone_, c0=IRON, c1=IRON_L, mat=STONEM)

def archz(y, w, zt):
    """Height of the pointed arch `parch(w, zt, ...)` at y."""
    zs = zt - 1.45 * w
    return zs + (zt - zs) * sin(acos(min(1.0, (abs(y) + w) / (2 * w)))) / sin(60 * D)

# ------------------------------------------------------------------ parts
def build_ground(b):
    """The foundation slab (unpainted) and the paving of the fountain court."""
    block(b, (-H, -H, 0.0), (H, H, 0.03), 'root', STONE_D, BASEM, cap=mix(STONE_D, STONE, 0.4))
    nx, ny = 5, 10
    loft(b, [[V((XT + (H - XT) * i / nx, SY0 + (SY2 - SY0) * j / ny, 0.036)) for j in range(ny + 1)] for i in range(nx + 1)],
         lambda i, j, co: mix(mix(PAVE, PAVE_R, 0.7 * ss(1.3, 0.5, hypot(co.x - FC[0], co.y - FC[1]))), STONE_D, 0.5 * hsh(co.x * 3.3, co.y * 4.1)),
         'root', PAVEM, closed=False, out=Z)

def blind(b, y, z0, zt, bone_, seed):
    """A blind pointed arch with glowing runes in the terrace wall."""
    sh = parch(0.11, zt, z0, 3)
    poly(b, [(XT + 0.004, y + yy, z) for yy, z in sh], SHADE, bone_, STONEM, X)
    arch_frame(b, (XT + 0.01, y, 0), Y, X, parch(0.125, zt + 0.02, z0, 3), 0.02, bone_)
    runes(b, (XT + 0.004, y, 0), Y, X, z0 + 0.06, zt - 0.14, 3, 'glT', seed)

def build_terrace(b):
    """The terrace in front of the portal with its balustrades, and the fountain's niche in its wall."""
    block(b, (XF, SY1, 0.0), (XT, H, Z_T), 'terr', cap=PAVE)
    block(b, (XT - 0.02, SY1, Z_T - 0.09), (XT + 0.022, SY2, Z_T - 0.03), 'terr', BONE_D, TRIM, cap=BONE)
    block(b, (XT - 0.02, SY1, 0.0), (XT + 0.03, SY2, 0.12), 'terr', STONE_D, cap=STONE)
    balustrade(b, (XT - 0.05, SY1, Z_T), (XT - 0.05, SY2 + 0.04, Z_T), 'terr')
    balustrade(b, (0.24, 2.43, Z_T), (XT - 0.05, 2.43, Z_T), 'terr', (True, False))
    blind(b, 1.22, 0.22, 0.84, 'terr', 1.0)
    # the niche: two bone columns, a pointed arch under a gablet, pinnacles
    y0 = FC[1]
    for s in (1, -1):
        stack(b, (XT + 0.05, y0 + s * 0.24), [(0.0, 0.05, 0.05), (0.10, 0.05, 0.05), (0.13, 0.035, 0.035), (1.12, 0.035, 0.035), (1.15, 0.05, 0.05), (1.19, 0.05, 0.05)],
              'terr', lambda i, j, co: mix(BONE_D, BONE, ss(0.0, 1.2, co.z)), TRIM, cap=BONE_D)
        spike(b, (XT + 0.05, y0 + s * 0.24, 1.19), 0.34, 0.04, 'terr')
        b.tube([(XT + 0.05, y0 + s * 0.26, 1.17), (XT + 0.05, y0, 1.50)], [(0.028, 0.028)] * 2, 'terr', BONE, n=4, up=X, mat=TRIM, capk=0.3)
    spike(b, (XT + 0.05, y0, 1.49), 0.22, 0.032, 'terr')
    sh = parch(0.19, 1.10, 0.14, 3)
    poly(b, [(XT + 0.004, y0 + yy, z) for yy, z in sh], SHADE, 'terr', STONEM, X)
    arch_frame(b, (XT + 0.02, y0, 0), Y, X, parch(0.20, 1.13, 0.14, 3), 0.026, 'terr')
    # the spouting gargoyle head
    c = V((XT + 0.07, y0, 0.97))
    b.blob(c, X * 0.10, 0.07, 0.065, 'terr', lambda t, th, co: mix(GARG_D, GARG, ss(c.z - 0.06, c.z + 0.06, co.z)), up=Z, n=6, k=5)
    for s in (1, -1):
        spike(b, (c.x - 0.02, c.y + s * 0.045, c.z + 0.04), 0.10, 0.018, 'terr', (-0.04, s * 0.03), GARG_D, GARG, STONEM)

def build_stairs(b):
    """-Y stair: landing, upper flight down from the terrace, lower flight down to the footprint's edge.
    +Y stair: one flight."""
    block(b, (XF, -H, 0.0), (XT, SY1, Z_L), 'stL', cap=PAVE)
    block(b, (XT - 0.02, SY0, 0.0), (XT + 0.03, SY1, 0.12), 'stL', STONE_D, cap=STONE)
    flight(b, 1, SY1, -1.30, XF, XT, Z_L, Z_T, 5, 'stL')
    flight(b, 0, XT, H, -H, SY0, 0.0, Z_L, 9, 'stL')
    balustrade(b, (XT - 0.05, SY1 - 0.07, Z_T - 0.03), (XT - 0.05, -1.30, Z_L), 'stL', (False, True))
    balustrade(b, (XT - 0.05, -1.30, Z_L), (XT - 0.05, SY0 + 0.04, Z_L), 'stL', (False, True))
    balustrade(b, (0.24, -2.43, Z_L), (XT - 0.05, -2.43, Z_L), 'stL')
    for y in (-2.43, SY0 + 0.04):
        balustrade(b, (XT - 0.05, y, Z_L), (2.43, y, 0.03), 'stL', (False, True))
    blind(b, -1.12, 0.16, 0.62, 'stL', 2.0)
    flight(b, 0, XT, H, SY2, H, 0.0, Z_T, 14, 'stR')
    for y in (2.43, SY2 + 0.04):
        balustrade(b, (XT - 0.05, y, Z_T), (2.43, y, 0.03), 'stR')

def wing(b, name, s):
    """A low crenellated wing beside the hall (s = -1: the -Y wing, +1: the +Y wing): block with a wall walk, bone
    corbel band with teeth, parapets, buttresses with bone obelisks, slit windows and runes outward, two pointed
    windows and a horned skull in the front wall."""
    yi, yo = (HY0, -WO) if s < 0 else (HY1, WO)
    ya, yb = min(yi, yo), max(yi, yo)
    gl = 'glWL' if s < 0 else 'glWR'
    cores = ('coWL0', 'coWL1') if s < 0 else ('coWR0', 'coWR1')
    block(b, (-WO, ya, 0.0), (XF, yb, Z_W), name, cap=PAVE)
    block(b, (-H, min(yi, s * H), 0.0), (XF + 0.03, max(yi, s * H), 0.14), name, STONE_D, cap=STONE)
    zb = Z_W - 0.28
    block(b, (-WO - 0.028, ya - (0.028 if s < 0 else 0), zb), (XF + 0.028, yb + (0.028 if s > 0 else 0), zb + 0.07), name, BONE_D, TRIM, cap=BONE)
    teeth(b, (-1.80, yo, zb), (-0.56, yo, zb), Y * s, name)
    teeth(b, (XF, ya + (0.7 if s < 0 else 0.05), zb), (XF, yb - (0.05 if s < 0 else 0.7), zb), X, name)
    teeth(b, (-WO, ya + (0.7 if s < 0 else 0.05), zb), (-WO, yb - (0.05 if s < 0 else 0.7), zb), -X, name)
    merlon_run(b, 0, -1.84, -0.52, yo, -s, Z_W, name)
    merlon_run(b, 1, ya + (0.62 if s < 0 else 0.0), yb - (0.0 if s < 0 else 0.62), XF, -1, Z_W, name)
    merlon_run(b, 1, ya + (0.62 if s < 0 else 0.0), yb - (0.0 if s < 0 else 0.62), -WO, 1, Z_W, name)
    xs = (-1.70, -1.35, -1.00, -0.65)
    for x in xs:
        buttress(b, (x, yo, 0), X, Y * s, 0.06, 0.05, 1.45, 1.85, name)
    for i, x in enumerate((-1.525, -1.175, -0.825)):
        if i == 1:
            runes(b, (x, yo, 0), X, Y * s, 0.85, 1.75, 5, gl, 3.0 + s)
        else:
            for z in (0.80, 1.38):
                pwindow(b, (x, yo, 0), X, Y * s, 0.035, z, z + 0.34, gl, None, None, k=2)
    ym = (yi + s * (H - 2 * BR - 0.06)) / 2                    # the middle of the front wall beside the bastion
    for dy in (-0.27, 0.27):
        window(b, (XF, ym + dy, 0), Y, X, 0.095, 1.42, 1.98, gl, cores, name, True)
    bullskull(b, (XF, ym, 1.72), X, name)
    yr = (yi + s * (H - 2 * BR - 0.06)) / 2                    # the rear wall: buttresses and slits
    for dy in (-0.30, 0.30):
        buttress(b, (-WO, yr + dy, 0), Y, -X, 0.06, 0.05, 1.45, 1.85, name)
    for z in (0.80, 1.38):
        pwindow(b, (-WO, yr, 0), Y, -X, 0.035, z, z + 0.34, gl, None, None, k=2)

def bastion2(b, name, h, faces, slits, gl):
    """A square corner bastion centred on the origin: flared foot, corbelled top with a bone band and teeth, eight
    merlons, bone spikes on the corners, banners on the given faces."""
    r = BR
    stack(b, (0, 0), [(0.0, r + 0.03, r + 0.03), (0.14, r + 0.03, r + 0.03), (0.20, r - 0.04, r - 0.04), (h - 0.30, r - 0.04, r - 0.04), (h - 0.22, r, r), (h, r, r)],
          name, cap=PAVE)
    block(b, (-r + 0.025, -r + 0.025, h - 0.36), (r - 0.025, r - 0.025, h - 0.30), name, BONE_D, TRIM, cap=BONE)
    for a in range(4):
        with moved(b, Rz(a * pi / 2)):
            teeth(b, (r - 0.04, -r + 0.06, h - 0.36), (r - 0.04, r - 0.06, h - 0.36), X, name, 0.15)
            block(b, (r - 0.10, -0.075, h), (r, 0.075, h + 0.16), name, stone(h, h + 0.3))
            if a in slits:
                pwindow(b, (r - 0.04, 0, 0), Y, X, 0.04, 1.05, 1.50, gl, None, name, k=2)
    for sx in (1, -1):
        for sy in (1, -1):
            c = (sx * (r - 0.075), sy * (r - 0.075))
            block(b, (c[0] - 0.075, c[1] - 0.075, h), (c[0] + 0.075, c[1] + 0.075, h + 0.16), name, stone(h, h + 0.3))
            spike(b, (c[0], c[1], h + 0.16), 0.28, 0.045, name, (sx * 0.04, sy * 0.04))
    for k, f in enumerate(faces):
        with moved(b, Rz(f * D)):
            banner(b, (r, 0, h - 0.34), 0.27, 0.90, 'ban_%s_%d' % (name, k))

def build_wings(b):
    wing(b, 'wingL', -1)
    wing(b, 'wingR', 1)
    for name, c, h, faces in BASTIONS:
        with moved(b, lm(c)):
            bastion2(b, name, h, faces, [k for k in range(4) if (cos(k * pi / 2) * c[0] > 0.1 or k % 2 == 0 and c[0] > -1) or sin(k * pi / 2) * c[1] > 0.1],
                     'glWL' if c[1] < 0 else 'glWR')

def dormer(b, x, s):
    """A small gabled dormer with a glowing window on the main roof's slope toward s * Y."""
    f = 0.60
    yf = HYC + s * (HY1 - HYC + 0.04) * f
    zf = Z_R - f * (Z_R - Z_E + 0.03)
    pent = [(-0.13, zf - 0.06), (0.13, zf - 0.06), (0.13, zf + 0.26), (0.0, zf + 0.47), (-0.13, zf + 0.26)]
    loft(b, [[V((x + dx, y, z)) for dx, z in pent] for y in (yf, yf - s * 0.42)],
         lambda i, j, co: mix(STONE, ROOF_L, 0.7) if co.z > zf + 0.2 else STONE, 'roof')
    poly(b, [(x + dx, yf, z) for dx, z in pent], STONE, 'roof', STONEM, Y * s)
    for sx in (1, -1):
        b.tube([(x + sx * 0.15, yf, zf + 0.24), (x, yf, zf + 0.49)], [(0.02, 0.02)] * 2, 'roof', BONE, n=4, up=Y, mat=TRIM, capk=0.3)
    spike(b, (x, yf, zf + 0.47), 0.16, 0.022, 'roof')
    pwindow(b, (x, yf, 0), X, Y * s, 0.06, zf + 0.0, zf + 0.30, 'glH', None, 'roof', k=2)

def build_hall(b):
    """The hall's body with its two transepts, cornice, windows and the pillars the transept gargoyles sit on."""
    cores = ('coH0', 'coH1')
    block(b, (HX0, HY0, 0.0), (XP, HY1, Z_E), 'hall', cap=STONE_D)
    block(b, (-H, HY0, 0.0), (HX0, HY1, 0.14), 'hall', STONE_D, cap=STONE)
    block(b, (HX0 - 0.025, HY0 - 0.025, Z_E - 0.13), (XP - 0.1, HY1 + 0.025, Z_E - 0.06), 'hall', BONE_D, TRIM, cap=BONE)
    for s, yt, yh in ((-1, TY0, HY0), (1, TY1, HY1)):
        block(b, (TX0, min(yt, yh), 0.0), (TX1, max(yt, yh), Z_E), 'hall', cap=STONE_D)
        block(b, (TX0 - 0.025, min(yt + s * 0.025, yh), Z_E - 0.13), (TX1 + 0.025, max(yt + s * 0.025, yh), Z_E - 0.06), 'hall', BONE_D, TRIM, cap=BONE)
        teeth(b, (TX1 + 0.05, yh, Z_E - 0.13), (XP - 0.22, yh, Z_E - 0.13), Y * s, 'hall')
        teeth(b, (TX0 + 0.2, yt, Z_E - 0.13), (TX1 - 0.2, yt, Z_E - 0.13), Y * s, 'hall')
        for x in (-0.64, -0.22):
            window(b, (x, yh, 0), X, Y * s, 0.095, 2.58, 3.14, 'glH', cores, 'hall')
        o = V((-0.43, yh, 0))                                  # a pier with a pinnacle between the windows
        ring = lambda z, d: [o - X * 0.06 + Z * z, o + X * 0.06 + Z * z, o + X * 0.06 + Y * (s * d) + Z * z, o - X * 0.06 + Y * (s * d) + Z * z]
        loft(b, [ring(Z_W - 0.1, 0.12), ring(3.0, 0.12), ring(3.15, 0.07), ring(Z_E + 0.12, 0.07)], stone(Z_W, Z_E), 'hall')
        spike(b, (-0.43, yh + s * 0.035, Z_E + 0.12), 0.42, 0.05, 'hall')
        window(b, (TXC, yt, 0), X, Y * s, 0.19, 2.72, 3.58, 'glH', cores, 'hall', True)
        block(b, (TXC - 0.30, min(yt, yt + s * 0.03), 2.44), (TXC + 0.30, max(yt, yt + s * 0.03), 2.62), 'hall', BONE_D, TRIM, cap=BONE)
        for dx in (-0.2, 0.0, 0.2):
            skull(b, (TXC + dx, yt + s * 0.04, 2.53), Y * s, 0.055, 'orn')
        for x in (TX0 + 0.10, TX1 - 0.10):                     # the gargoyles' pillars
            stack(b, (x, yt + s * 0.08), [(Z_W - 0.1, 0.13, 0.13), (3.08, 0.13, 0.13), (3.12, 0.16, 0.16), (3.20, 0.16, 0.16)], 'hall', cap=STONE_L)
            block(b, (x - 0.14, yt + s * 0.08 - 0.14, 2.98), (x + 0.14, yt + s * 0.08 + 0.14, 3.03), 'hall', BONE_D, TRIM, cap=BONE)
    # the rear wall
    window(b, (HX0, HYC, 0), Y, -X, 0.20, 2.55, 3.45, 'glH', cores, 'hall', True)
    for dy in (-0.5, 0.5):
        buttress(b, (HX0, HYC + dy, 0), Y, -X, 0.07, 0.05, 2.6, 3.1, 'hall')
    stack(b, (HX0 + 0.10, HY1 - 0.10), [(Z_W, 0.14, 0.14), (Z_E + 0.10, 0.14, 0.14), (Z_E + 0.14, 0.17, 0.17), (Z_E + 0.22, 0.17, 0.17)], 'hall', cap=STONE_L)
    spike(b, (HX0 + 0.10, HY1 - 0.10, Z_E + 0.22), 0.60, 0.09, 'hall')

def build_roof(b):
    """The steep slate roofs, gables with bone coping, dormers and the iron cresting."""
    ye0, ye1, xa, xb, ze = HY0 - 0.04, HY1 + 0.04, HX0 + 0.02, XP - 0.02, Z_E - 0.03
    slope(b, (xa, ye0, ze), (xb, ye0, ze), (xb, HYC, Z_R), (xa, HYC, Z_R), 'roof', 7, 8)
    slope(b, (xa, ye1, ze), (xb, ye1, ze), (xb, HYC, Z_R), (xa, HYC, Z_R), 'roof', 7, 8)
    xe0, xe1, ya, yb = TX0 - 0.04, TX1 + 0.04, TY0 + 0.02, TY1 - 0.02
    slope(b, (xe0, ya, ze), (xe0, yb, ze), (TXC, yb, Z_TR), (TXC, ya, Z_TR), 'roof', 6, 8)
    slope(b, (xe1, ya, ze), (xe1, yb, ze), (TXC, yb, Z_TR), (TXC, ya, Z_TR), 'roof', 6, 8)
    gable(b, (XP, HYC, Z_E), Y, X, (HY1 - HY0) / 2, Z_R + 0.12, 'roof', 0.55)
    gable(b, (HX0, HYC, Z_E), Y, -X, (HY1 - HY0) / 2, Z_R + 0.10, 'roof', 0.60)
    gable(b, (TXC, TY0, Z_E), X, -Y, (TX1 - TX0) / 2, Z_TR + 0.10, 'roof', 0.42)
    gable(b, (TXC, TY1, Z_E), X, Y, (TX1 - TX0) / 2, Z_TR + 0.10, 'roof', 0.42)
    for s in (-1, 1):
        dormer(b, -0.43, s)
    cresting(b, (HX0 + 0.12, HYC, Z_R - 0.02), (XP - 0.10, HYC, Z_R - 0.02), 'crest')
    cresting(b, (TXC, TY0 + 0.12, Z_TR - 0.02), (TXC, HYC - 0.18, Z_TR - 0.02), 'crestT')
    cresting(b, (TXC, HYC + 0.18, Z_TR - 0.02), (TXC, TY1 - 0.12, Z_TR - 0.02), 'crestT')

def build_portal(b):
    """The portal between the turrets: wooden double door in a bone arch, the big red window, skulls, bones, runes,
    and the skull and crossbones in the gable."""
    xf = XP
    w, z0, zt = 0.30, Z_T, Z_T + 1.05
    k = 8
    for i in range(k):                                        # planks
        ya, yb = -w + 2 * w * i / k, -w + 2 * w * (i + 1) / k
        c = mix(WOOD_D, WOOD, 0.3 + 0.7 * hsh(i, 5))
        poly(b, [(xf + 0.006, HYC + ya, z0), (xf + 0.006, HYC + yb, z0), (xf + 0.006, HYC + yb, archz(yb, w, zt)), (xf + 0.006, HYC + ya, archz(ya, w, zt))],
             [c, c, mix(c, WOOD_D, 0.6), mix(c, WOOD_D, 0.6)], 'hall', WOODM, X)
    for z in (z0 + 0.28, z0 + 0.64):                          # iron bands, the seam, ring handles
        block(b, (xf, HYC - w + 0.02, z), (xf + 0.02, HYC + w - 0.02, z + 0.05), 'hall', IRON, cap=IRON_L)
    block(b, (xf, HYC - 0.012, z0), (xf + 0.016, HYC + 0.012, zt - 0.03), 'hall', IRON, cap=None)
    for s in (1, -1):
        b.blob((xf + 0.03, HYC + s * 0.07, z0 + 0.46), X * 0.015, 0.035, 0.035, 'hall', IRON_L, up=Z, n=6, k=3)
    arch_frame(b, (xf + 0.02, HYC, 0), Y, X, parch(w + 0.035, zt + 0.045, z0, 4), 0.038, 'hall')
    arch_frame(b, (xf + 0.012, HYC, 0), Y, X, parch(w + 0.11, zt + 0.14, z0, 4), 0.03, 'hall', BONE_D)
    for s in (1, -1):                                         # gablet over the door, skulls beside it
        b.tube([(xf + 0.02, HYC + s * 0.50, zt - 0.10), (xf + 0.02, HYC, zt + 0.36)], [(0.022, 0.022)] * 2, 'hall', BONE, n=4, up=X, mat=TRIM, capk=0.3)
        skull(b, (xf + 0.05, HYC + s * 0.41, zt + 0.16), X, 0.065, 'orn')
    # the big window
    window(b, (xf, HYC, 0), Y, X, 0.23, 2.72, 3.52, 'glH', ('coH0', 'coH1'), 'hall', True)
    block(b, (xf, HYC - 0.31, 2.63), (xf + 0.05, HYC + 0.31, 2.69), 'hall', BONE_D, TRIM, cap=BONE)
    for s in (1, -1):
        b.tube([(xf + 0.02, HYC + s * 0.34, 3.40), (xf + 0.02, HYC, 3.84)], [(0.024, 0.024)] * 2, 'hall', BONE, n=4, up=X, mat=TRIM, capk=0.3)
    spike(b, (xf + 0.02, HYC, 3.82), 0.16, 0.024, 'hall')
    # skull and crossbones
    c = V((xf + 0.06, HYC, 4.12))
    skull(b, c, X, 0.085, 'skull')
    block(b, (c.x, c.y - 0.045, c.z - 0.13), (c.x + 0.07, c.y + 0.045, c.z - 0.05), 'skull', BONE_D, TRIM, cap=None)
    for s in (1, -1):
        p, q = c + V((-0.03, -0.19, s * 0.13 - 0.03)), c + V((-0.03, 0.19, -s * 0.13 - 0.03))
        b.tube([p, p.lerp(q, 0.12), p.lerp(q, 0.88), q], [(0.034, 0.034), (0.018, 0.018), (0.018, 0.018), (0.034, 0.034)], 'skull', BONE, n=5, up=X, mat=TRIM, capk=0.5)
    # the turrets' fronts: a bone above, runes below
    for i, (name, tc, half, zn, zs, tip) in enumerate(TOWERS[:2]):
        x = tc[0] + half
        b.tube([(x + 0.025, tc[1], z) for z in (2.56, 2.63, 2.95, 3.02)], [(0.036, 0.036), (0.018, 0.018), (0.018, 0.018), (0.036, 0.036)], 'orn', BONE,
               n=5, up=X, mat=TRIM, capk=0.5)
        runes(b, (x, tc[1], 0), Y, X, Z_T + 0.25, 2.25, 5, 'tg%d' % i, 7.0 + i)
        # the corbel the gargoyle sits on
        s = -1 if i == 0 else 1
        yc = tc[1] + s * (half + 0.13)
        stack(b, (tc[0], yc), [(2.80, 0.05, 0.04), (3.04, 0.15, 0.15), (3.12, 0.15, 0.15)], name, cap=STONE_L)

def build_towers(b):
    for i, (name, c, half, zn, zs, tip) in enumerate(TOWERS):
        tower(b, c, half, zn, zs, tip, name, 'sp%d' % i, 'tg%d' % i)
        crockets(b, c, half, zs, tip, 'sp%d' % i)

def build_gargoyles(b):
    for i, (p, yaw, z, s) in enumerate(GARGOYLES):
        with moved(b, lm(p, yaw, z) @ Matrix.Scale(s, 4)):
            gargoyle(b, 'g%d' % i, 'g%dwl' % i, 'g%dwr' % i)

def build_fountain(b):
    """The blood fountain (round FC): octagonal basin with bone beast heads on the rim, pedestal and upper bowl, the
    pedestals of the two gargoyles; blood surfaces, ripples, streams and drops on their own bones."""
    cx, cy = FC
    a8 = pi / 8
    stonec = lambda t, th, co: mix(STONE_D, STONE_L, 0.15 + 0.6 * ss(0.0, 0.32, co.z) + 0.2 * hsh(th * 3.0, co.z * 9.0))
    with moved(b, lm(FC)):
        lathe(b, [(0.49, 0.14), (0.49, 0.30), (0.56, 0.30), (0.585, 0.26), (0.56, 0.22), (0.56, 0.03), (0.012, 0.03), (0.012, 0.14)], 'fount', stonec, n=8, sides=8, a0=a8)
        lathe(b, [(0.012, 0.14), (0.14, 0.14), (0.10, 0.34), (0.07, 0.52), (0.012, 0.52)], 'fount', stonec, n=8, sides=8, a0=a8)
        lathe(b, [(0.07, 0.50), (0.27, 0.63), (0.27, 0.69), (0.225, 0.69), (0.20, 0.62), (0.012, 0.60), (0.012, 0.50)], 'fount',
              lambda t, th, co: mix(STONE, STONE_L, ss(0.5, 0.7, co.z)), n=8, sides=8, a0=a8)
        oct_ = lambda r, z: [P(r / cos(a8), a8 + i * pi / 4, z) for i in range(8)]
        fan(b, oct_(0.495, 0.25), (0, 0, 0.25), BL_D, BL_M, 'pool', BLOOD, Z)
        fan(b, oct_(0.215, 0.665), (0, 0, 0.665), BL_M, BL_B, 'pool2', BLOOD, Z)
        for i in range(2):
            loft(b, [oct_(0.485, 0.254 + 0.002 * i), oct_(0.51, 0.254 + 0.002 * i)], BL_B, 'rip%d' % i, BLOOD, out=Z)
        for a in (-52, 0, 52):                                # bone beast heads on the rim
            with moved(b, Rz(a * D)):
                b.blob((0.60, 0, 0.27), X * 0.11, 0.06, 0.055, 'fount', lambda t, th, co: mix(BONE_D, BONE, ss(0.2, 0.32, co.z)), up=Z, n=6, k=5, mat=TRIM)
                for s in (1, -1):
                    spike(b, (0.55, s * 0.04, 0.30), 0.10, 0.018, 'fount', (-0.05, s * 0.03))
    for p, yaw, z, s in GARGOYLES[6:]:
        stack(b, p, [(0.03, 0.15, 0.15), (0.12, 0.15, 0.15), (0.15, 0.12, 0.12), (z - 0.05, 0.12, 0.12), (z - 0.02, 0.14, 0.14), (z, 0.14, 0.14)], 'fount', cap=STONE_L)
    for i, path in enumerate(PATHS):
        b.tube([path(t / 6) for t in range(7)], [(0.020 + 0.012 * t / 6,) * 2 for t in range(7)], 'st%d' % i,
               lambda t, th, co: mix(BL_B, BL_M, 0.5 * t + 0.3 * hsh(t * 7.0, th)), n=5, mat=BLOOD, capk=0.5)
        b.blob(path(0.0), Z * 0.05, 0.036, 0.036, 'dr%d' % i, BL_B, up=X, n=5, k=4, mat=BLOOD)

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                         # nothing leaves the footprint or the ground
        co = V(co)
        return vert(V((max(-H, min(H, co.x)), max(-H, min(H, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_ground(b)
    build_terrace(b)
    build_stairs(b)
    build_wings(b)
    build_hall(b)
    build_roof(b)
    build_portal(b)
    build_towers(b)
    build_gargoyles(b)
    build_fountain(b)
    b.vert = vert

# ------------------------------------------------------------------ clips
BASTN = [x[0] for x in BASTIONS]
TOWN = [x[0] for x in TOWERS]
SPIREN = ['sp%d' % i for i in range(len(TOWERS))]
TGN = ['tg%d' % i for i in range(len(TOWERS))]
BANN = [n for n, _ in BANNERS]
WINGN = [n for n, _ in WINGS]
CORES = ['co%s%d' % (g, i) for g in ('WL', 'WR', 'H') for i in range(2)]
STN = ['st%d' % i for i in range(NSTREAM)]
DRN = ['dr%d' % i for i in range(NSTREAM)]
SCALED = (['terr', 'stL', 'stR', 'fount', 'wingL', 'wingR', 'hall', 'roof', 'crest', 'crestT', 'skull', 'orn', 'glWL', 'glWR', 'glH', 'glT',
           'pool', 'pool2', 'rip0', 'rip1'] + BASTN + TOWN + SPIREN + TGN + BANN + WINGN + CORES + STN + DRN + GARGS)
MOVED = GARGS + BANN + WINGN + DRN + sorted(HZ)
OFF = (0.002, 0.002, 0.002)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def dim(k, x):
    """Horizontal scale that pulls a window layer behind its pane while x > 0."""
    c = 1 - k * ss(0.0, 0.5, x)
    return (c, 1.0, c)

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, (n, ax) in enumerate(BANNERS):
        fk[n] = (Matrix.Rotation((4.0 * sin(w + 1.7 * i) + 1.5 * sin(2 * w + i)) * D, 4, ax), (0, 0, 0))
    for i, (n, ax) in enumerate(WINGS):
        fk[n] = (Matrix.Rotation((6.0 if i < 4 or i >= 12 else 2.0) * D * sin(w + 0.9 * (i // 2)), 4, ax), (0, 0, 0))
    for i, n in enumerate(CORES):                             # the bright layers of the windows come and go
        sc[n] = dim(0.05, sin(w * (1 if i % 2 == 0 else 2) + 1.9 * i) - 0.25)
    sc['pool'] = (1.0, 1 + 0.06 * sin(w), 1.0)
    sc['pool2'] = (1.0, 1 + 0.05 * sin(w + 2.0), 1.0)
    for i in range(2):                                        # ripples run from the pedestal to the rim
        s = 0.24 + 0.80 * ((f / IDLE + 0.5 * i) % 1.0)
        sc['rip%d' % i] = (s, 1.0, s)
    for i in range(NSTREAM):                                  # streams pulse, a drop runs down each twice per loop
        a = 1 + 0.10 * sin(2 * w + 1.6 * i)
        sc['st%d' % i] = (a, 1.0, a)
        u = (2 * f / IDLE + 0.37 * i) % 1.0
        fk['dr%d' % i] = (I4, tuple(PATHS[i](u) - PATHS[i](0.0)))
        sc['dr%d' % i] = uni(max(0.02, sin(pi * u) ** 0.5))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def courses(f, t0, t1, n=5):
    """Height of a wall that rises course by course between frames t0 and t1."""
    if f < t0:
        return None
    k = max(0.0, min(1.0, (f - t0) / (t1 - t0))) * n
    return (1.0, max(0.02, (floor(k) + ss(0.0, 0.6, k - floor(k))) / n) if k < n else 1.0, 1.0)

def up(f, t0, dur):
    """A part that stands up out of the ground: hidden before t0, then growing in height."""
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
    sc['terr'], sc['stL'], sc['stR'], sc['fount'] = up(f, 0, 8), up(f, 2, 8), up(f, 4, 8), up(f, 6, 8)      # base and stairs
    sc['wingL'] = courses(f, 8, 22) or OFF                    # wings rise course by course, then the bastions
    sc['wingR'] = courses(f, 10, 24) or OFF
    for i, n in enumerate(BASTN):
        sc[n] = up(f, 14 + 2 * i, 10)
    sc['hall'] = courses(f, 20, 36, 6) or OFF                 # the hall, its turrets and towers
    for i, n in enumerate(TOWN):
        sc[n] = up(f, 24 + 2 * i, 12)
    sc['roof'] = up(f, 36, 8)                                 # roof, spires, cresting
    for i, n in enumerate(SPIREN):
        sc[n] = up(f, 40 + 2 * i, 8)
    sc['crest'], sc['crestT'] = up(f, 44, 6), up(f, 46, 6)
    sc['orn'], sc['skull'] = pop(f, 46), pop(f, 49)           # ornaments, gargoyles, banners
    for i, n in enumerate(GARGS):
        t0 = 46 + 1.5 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 5, 0.3))
        fk[n] = (I4, (0, 0, 0.3 * (1 - curve([(t0, 0.0, 's'), (t0 + 8, 1.0, 'o')], f))))
    for i, n in enumerate(BANN):
        sc[n] = up(f, 48 + 1.2 * i, 6)
    sc['glWL'], sc['glWR'], sc['glH'], sc['glT'] = light(f, 54), light(f, 55), light(f, 56, 0.93), light(f, 58)    # windows light
    for i, n in enumerate(TGN):
        sc[n] = light(f, 57 + i, 0.6)
    sc['st0'] = pop(f, 60, 5)                                 # the blood: spout, upper bowl, falls, pool, ripples
    sc['pool2'] = up(f, 62, 5)
    for n in STN[1:]:
        sc[n] = pop(f, 64, 4)
    sc['pool'] = OFF if f < 65 else (1.0, curve([(65, 0.05, 's'), (71, 1.0, 's')], f), 1.0)
    for i in range(2):
        s = curve([(68, 0.24, 's'), (72, 1.0, 's')], f)
        sc['rip%d' % i] = OFF if f < 68 else (s, 1.0, s)
    for n in DRN:
        sc[n] = pop(f, 68, 4)
    for n, z in HZ.items():                                   # what is still hidden waits in the foundation, not in mid-air
        if sc.get(n) == OFF:
            fk[n] = (I4, (0, 0, -z))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ, so 'left' is a view of its own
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

# The projected paint leaves the stone paler than the artwork's near-black: darken the stone's texels after the bake
# (bone trim, cloth, paving and the glowing parts keep their tones).
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    if STONE_DARKEN >= 1.0:
        return
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == STONEM:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255)
    Image.composite(im.point(lambda v: int(v * STONE_DARKEN)), im, mask).save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone is near-black charcoal and must stay as dark as rendered, never pale or mid grey; only the edges of the blocks are lighter grey. '
        'The red windows, the red runes and the blood of the fountain glow exactly as rendered: keep their shapes and paint nothing over them. '
        'Keep every wall, tower, spire, spike, baluster, stair step and gargoyle exactly where the render shows it and add no parts, no extra towers, no ground.')
TOP_NOTE = NOTE + ' Seen from above: black slate roofs with iron ridge cresting, flat wall walks and a terrace paved with large worn dark flagstones, stairs of dark stone steps.'

UNIT = dict(
    slug='vampire_keep',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/vampire_keep_idle.png',
    describe='a gothic vampire keep: a tall hall of near-black stone blocks with a steep black slate roof, iron ridge cresting, gables with bone-coloured coping and four thin pointed black spires; a gabled portal with a wooden double door in a bone arch under a big glowing red pointed window, a skull and crossbones in the gable, skulls, bones and red runes; low crenellated wings with a bone corbel band, buttresses with bone obelisks, square corner bastions with dark red banners, pointed windows glowing red and horned beast skulls; crouching winged stone gargoyles; a raised terrace with bone-coloured balustrades reached by two stone stairs, and between the stairs an octagonal two-tier fountain of glowing red blood with gargoyles',
    paint_style='hand-painted dark gothic fantasy architecture: near-black charcoal stone blocks with fine mortar joints and thin lighter grey worn edges, black slate roof tiles, black wrought iron, bone-coloured ivory trim, spikes, balusters, window frames and skulls with brown shading, dark brown wooden door planks with black iron bands, dark red cloth banners with a black bat emblem, dark grey stone gargoyles, glowing red stained-glass windows with black tracery. Very dark overall with strong contrast between black stone, ivory bone and glowing red. Matte stone, nothing metallic or shiny, no snow, no moss, no pale grey walls.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
