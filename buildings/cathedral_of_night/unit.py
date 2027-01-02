"""Cathedral of Night (Nocturne Coven, final upgrade of the main building, footprint 5 x 5 cells = 5 x 5 m): a tall
gothic cathedral of dark red-brown brick with bone-coloured stone trim on a black base. The west front faces +X: two
square towers with corner buttresses, red lancets, blind arcades, louvred belfries, four gables and corner pinnacles
each under a tall black ribbed spire in tiers; between them a gable with a big red rose window (real tracery) over a
deep arched portal with a wooden double door, a bat above it, two torches; red banners on the towers. Behind, the nave
with a dark slate roof and iron cresting, clerestory lancets and a parapet, lean-to aisles, four stepped buttress piers
a side with black pinnacles, glowing rune strips and gargoyles, and flying buttresses over the aisles.
Run: ../../kit/unit.sh buildings/cathedral_of_night stills clip=Idle clip=Construct

Fit to the square: at the artwork's scale (front 5 m wide) the plan is about 5.9 m long. The towers and the front keep
that scale and the heights; the nave's four bays are set closer (3.2 m instead of 4.2 m), and the buttress piers stand
out to the footprint's edge, so the piers' black bases, the towers' bases and the rear base touch the square.
Axes: front +X; the game camera sees the +X front and the -Y flank. No weapon, so no fx_muzzle. Glow materials are
constant: windows light by sliding out of the wall. Idle: window and rose layers flicker slowly, torches flicker,
banners stir, the bat and the tower gargoyles shift their wings. Construct: piers, aisles and nave walls rise in
courses, the front, the roof, the towers storey by storey, flying buttresses, pinnacles and spires, ornaments and
gargoyles, banners, then the windows light."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, acos, asin, degrees

# ------------------------------------------------------------------ colours and materials
STONE_D = L(0.20, 0.085, 0.075); STONE = L(0.33, 0.125, 0.105); STONE_L = L(0.44, 0.19, 0.15)     # the brick
SHADE = L(0.045, 0.035, 0.04)
DARK = L(0.085, 0.08, 0.09); DARK_L = L(0.20, 0.19, 0.21)
ROOF = L(0.12, 0.115, 0.13); ROOF_L = L(0.24, 0.23, 0.26); IRON = L(0.04, 0.04, 0.05); IRON_L = L(0.15, 0.15, 0.17)
SPIRE = L(0.115, 0.065, 0.07); SPIRE_L = L(0.22, 0.095, 0.09)
BONE = L(0.76, 0.68, 0.50); BONE_D = L(0.48, 0.41, 0.29)
CLOTH = L(0.50, 0.06, 0.06); CLOTH_D = L(0.24, 0.025, 0.03); GOLD = L(0.62, 0.40, 0.14)
WOOD = L(0.27, 0.18, 0.12); WOOD_D = L(0.13, 0.085, 0.06)
GARG = L(0.34, 0.31, 0.27); GARG_D = L(0.15, 0.135, 0.12); WING = L(0.22, 0.17, 0.15)
G_DARK = L(0.36, 0.02, 0.03); G_MID = L(0.80, 0.07, 0.06); G_HOT = L(0.98, 0.24, 0.15); G_CORE = L(1.0, 0.52, 0.36)
F_OUT = L(0.95, 0.20, 0.06); F_IN = L(1.0, 0.62, 0.25)
STONEM, TRIM, CLOTHM, DARKM, GLOW, BASEM, WOODM = range(7)
MATS = [
    dict(name='Brick', rough=0.92, coat=0.0),                       # walls: dark red-brown brick
    dict(name='Trim', rough=0.75, coat=0.05),                       # bone-coloured stone
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Dark', rough=0.9, coat=0.0),                         # black bases, slate, spires, iron, gargoyles
    dict(name='Glow', emit=0.30, rough=0.4, paint=False),           # windows, runes, flames: tones from vertex colours
    dict(name='Base', rough=0.95, coat=0.0, paint=False),           # the foundation slab, bare at the start of Construct
    dict(name='Wood', rough=0.8, coat=0.0),
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

# ------------------------------------------------------------------ layout (metres)
H = 2.5                            # half footprint
TX, TY, TH = 1.62, 1.62, 0.70      # towers: centre (TX, +-TY), half side
Z_A, Z_B, Z_C = 3.10, 6.00, 7.70   # tower storeys: top of the first, of the second, of the belfry
TIP = 11.55                        # tip of the spires
XC, XPF, XD = 2.20, 2.40, 2.23     # centre bay's wall, the porch's front, the door
PW, AW, AZ = 0.78, 0.50, 2.15      # porch: half width; portal arch: half width, apex
ROSE_Z, ROSE_R = 4.32, 0.74
NX0, NX1 = -2.30, 0.95             # nave: rear wall, west end (inside the towers)
NW, AY = 1.05, 1.75                # half width of the nave, outer face of the aisles
Z_AE, Z_AT = 2.30, 3.05            # aisle: eave, top of the lean-to roof
Z_E, Z_R, Z_G = 4.90, 6.10, 6.35   # nave: eaves, ridge, apex of the west gable
PIERS = (-2.20, -1.42, -0.64, 0.14)          # buttress piers (x)
BAYS = (-1.81, -1.03, -0.25, 0.53)           # window axes (x)
PH = 0.15                          # half width of a pier
Z_P = 3.30                         # top of the piers: foot of their pinnacles and of the flying buttresses

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

def lm(pos, yaw=0.0, z=0.0):
    """Local frame: origin at pos (x, y), turned by yaw degrees about Z, lifted to z."""
    return Matrix.Translation((pos[0], pos[1], z)) @ Rz(yaw * D)


# ------------------------------------------------------------------ bones (all vertical: scale y is height)
BANNERS, WINGS, GARGS = [], [], []      # (bone, sway axis), (bone, axis), bone: filled here, used by the clips
HZ = {}                                 # bones whose head is above the ground: head height
# gargoyles: position, yaw (degrees), height of the seat, scale, wing bones
GARGOYLES = ([((x, s * 2.30), s * 90, 1.40, 0.85, False) for s in (-1, 1) for x in PIERS] +
             [((TX + sx * (TH + 0.02), s * (TY + sy * (TH + 0.02))), yaw * s, Z_B + 0.02, 1.0, True) for s in (-1, 1)
              for sx, sy, yaw in ((1, 1, 45), (1, -1, -30), (-1, 1, 135))])
# banners: position on the wall, yaw of the wall's normal
BANNER_AT = [((TX + TH, s * (TY + dy)), 0) for s in (-1, 1) for dy in (-0.30, 0.30)] + \
            [((TX + dx, s * (TY + TH)), s * 90) for s in (-1, 1) for dx in (-0.30, 0.30)]
TORCHES = [(XPF, -0.64, 1.25), (XPF, 0.64, 1.25)]

def vbone(name, p, parent='root'):
    p = V(p)
    bone(name, p, p + Z * 0.1, parent)
    if parent == 'root' and p.z > 0.05:
        HZ[name] = p.z

def make_bones():
    bone('root', (0, 0, 0), (0, 0, 0.1), None)
    bone('slab', (0, 0, 0), (0, 0, 0.1), 'root')           # the footprint's paving: it stays square when the cathedral is turned
    for n, p in (('butL', (-1.0, -2.1, 0)), ('butR', (-1.0, 2.1, 0)), ('aisL', (-0.7, -1.4, 0)), ('aisR', (-0.7, 1.4, 0)),
                 ('nave', (-0.7, 0, 0)), ('front', (1.6, 0, 0)), ('roof', (-0.1, 0, Z_E - 0.05)), ('crest', (-0.1, 0, Z_R - 0.05)),
                 ('flyL', (-1.0, -1.5, Z_P - 0.6)), ('flyR', (-1.0, 1.5, Z_P - 0.6)), ('bpL', (-1.0, -1.9, Z_P)), ('bpR', (-1.0, 1.9, Z_P)),
                 ('fgab', (XC, 0, Z_E)), ('orn', (XC, 0, Z_G)), ('ornR', (NX0, 0, Z_G - 0.1)), ('bat', (XPF, 0, 2.55)),
                 ('glN', (-0.7, 0, 0)), ('coN0', (-0.7, 0, 0)), ('coN1', (-0.7, 0, 0)), ('glRu', (-1.0, 0, 0)),
                 ('glR', (0.6, 0, 0)), ('coR0', (0.6, 0, 0)), ('coR1', (0.6, 0, 0))):
        vbone(n, p)
    for s in (1, -1):
        vbone('batw%d' % (s > 0), (XPF + 0.03, s * 0.06, 2.80), 'bat')
        WINGS.append(('batw%d' % (s > 0), X * s, 5.0))
    for i, s in enumerate((-1, 1)):
        c = (TX, s * TY)
        for n, z in (('A', 0.0), ('B', Z_A), ('C', Z_B), ('G', Z_C - 0.02), ('S', Z_C - 0.02)):
            vbone('t%d%s' % (i, n), (c[0], c[1], z))
        for n in ('glT%d', 'coT%d0', 'coT%d1'):
            vbone(n % i, (c[0], c[1], 0))
    for i, (p, yaw) in enumerate(BANNER_AT):
        m = lm(p, yaw)
        vbone('bn%d' % i, m @ V((0, 0, 2.38)))
        BANNERS.append(('bn%d' % i, m.to_3x3() @ Y))
    for i, (p, yaw, z, s, wings) in enumerate(GARGOYLES):
        g = 'g%d' % i
        m = lm(p, yaw, z) @ Matrix.Scale(s, 4)
        vbone(g, m @ V((0, 0, -0.1)))
        if wings:
            for sd, n in ((1, 'wl'), (-1, 'wr')):
                vbone(g + n, m @ V((-0.03, sd * 0.05, 0.24)), g)
                WINGS.append((g + n, m.to_3x3() @ X * sd, 6.0))
        GARGS.append(g)
    for i, (x, y, z) in enumerate(TORCHES):
        vbone('fl%d' % i, (x + 0.055, y, z + 0.03))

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

def gargoyle(b, bone_, wl, wr):
    """A crouching winged gargoyle about 0.4 high (wings 0.55), facing +x, sitting on z = 0: body, haunches,
    forelegs, a snouted head with horns, scalloped wings (a bone per wing)."""
    body = lambda t, th, co: mix(GARG_D, GARG, ss(0.0, 0.3, co.z))
    b.tube([(-0.07, 0, 0.05), (-0.05, 0, 0.15), (0.02, 0, 0.25), (0.06, 0, 0.30)], [(0.10, 0.075), (0.095, 0.085), (0.075, 0.06), (0.04, 0.04)],
           bone_, body, n=6, up=X, e=2.5, mat=DARKM, capk=0.3)
    b.blob((0.10, 0, 0.325), X * 0.065, 0.055, 0.05, bone_, GARG, up=Z, n=6, k=4, mat=DARKM)
    b.blob((0.165, 0, 0.30), X * 0.04, 0.03, 0.028, bone_, GARG, up=Z, n=5, k=3, mat=DARKM)
    for s in (1, -1):
        b.blob((-0.02, s * 0.09, 0.07), X * 0.085, 0.045, 0.065, bone_, body, up=Z, n=6, k=4, mat=DARKM)
        b.tube([(0.05, s * 0.065, 0.22), (0.10, s * 0.07, 0.0)], [(0.028, 0.028), (0.022, 0.022)], bone_, body, n=4, mat=DARKM, capk=0.2)
        spike(b, (0.075, s * 0.035, 0.35), 0.10, 0.017, bone_, (-0.04, s * 0.03), GARG_D, GARG, DARKM)
        wb = wl if s > 0 else wr
        S, E = V((-0.03, s * 0.05, 0.24)), V((-0.09, s * 0.17, 0.50))
        edge = [E, V((-0.16, s * 0.40, 0.46)), V((-0.13, s * 0.31, 0.37)), V((-0.17, s * 0.34, 0.27)), V((-0.12, s * 0.24, 0.25)),
                V((-0.13, s * 0.21, 0.15)), V((-0.07, s * 0.12, 0.17))]
        wingfan(b, [S] + edge, GARG_D, WING, wb, DARKM, -X, True)
        b.tube([S, E, edge[1]], [(0.018, 0.018), (0.015, 0.015), (0.006, 0.006)], wb, GARG, n=4, mat=DARKM, capk=0.3)

def pinnacle(b, p, h, r, bone_, shaft=0.28):
    """A pinnacle on p: a square bone shaft with four gablets, then a black spike with crockets, h high in all."""
    p = V(p)
    stack(b, (p.x, p.y), [(p.z, r, r), (p.z + shaft, r, r)], bone_, bonec(p.z, p.z + shaft), TRIM, cap=None)
    top = p + Z * shaft
    for a in range(4):
        d, t = dirs(a)
        q = top + d * (r + 0.004)
        poly(b, [q - t * r, q + t * r, q + Z * r * 1.7], [BONE_D, BONE_D, BONE], bone_, TRIM, d)
    cone(b, rect(top, r * 0.92, r * 0.92, top.z), top + Z * (h - shaft), bone_, DARK, DARK_L, DARKM)
    for f in (0.28, 0.52):
        for sx in (1, -1):
            for sy in (1, -1):
                q = top + V((sx * r * 0.92 * (1 - f), sy * r * 0.92 * (1 - f), (h - shaft) * f - 0.02))
                spike(b, q, 0.09, 0.016, bone_, (sx * 0.05, sy * 0.05), DARK, DARK_L, DARKM)

def arcade(b, o, t, n, half, z0, z1, k, bone_):
    """A blind arcade as relief: a dark recess, a bone sill and lintel and k + 1 colonnettes."""
    o, t, n = V(o), V(t), V(n)
    poly(b, [o + t * y + Z * z + n * 0.006 for y, z in ((-half, z0), (half, z0), (half, z1), (-half, z1))], SHADE, bone_, STONEM, n)
    wbox(b, o, t, n, -half - 0.02, half + 0.02, z0 - 0.05, z0 + 0.02, 0.05, bone_, BONE_D, TRIM, BONE)
    wbox(b, o, t, n, -half - 0.02, half + 0.02, z1 - 0.09, z1, 0.045, bone_, BONE, TRIM)
    for i in range(k + 1):
        y = -half + 2 * half * i / k
        wbox(b, o, t, n, y - 0.022, y + 0.022, z0 + 0.02, z1 - 0.09, 0.04, bone_, bonec(z0, z1), TRIM)

def niche(b, o, t, n, w, z0, z1, bone_):
    """A small bone tabernacle as relief on a buttress face: dark recess, two shafts, a gablet with a spike."""
    o, t, n = V(o), V(t), V(n)
    at = lambda y, z, d: o + t * y + Z * z + n * d
    poly(b, [at(-w, z0, 0.006), at(w, z0, 0.006), at(w, z1, 0.006), at(0, z1 + w, 0.006), at(-w, z1, 0.006)], SHADE, bone_, STONEM, n)
    wbox(b, o, t, n, -w - 0.03, w + 0.03, z0 - 0.05, z0, 0.05, bone_, BONE_D, TRIM, BONE)
    for s in (1, -1):
        wbox(b, o, t, n, s * w - 0.02, s * w + 0.02, z0, z1, 0.035, bone_, bonec(z0, z1), TRIM)
        b.tube([at(s * (w + 0.04), z1 - 0.01, 0.03), at(0, z1 + 1.9 * w, 0.03)], [(0.03, 0.028)] * 2, bone_, BONE, n=4, up=n, mat=TRIM, capk=0.3)
    spike(b, at(0, z1 + 1.8 * w, 0.03), 0.16, 0.024, bone_)

def archw(z, w, zt):
    """Half width at height z of the pointed arch `parch(w, zt, ...)`."""
    zs = zt - 1.45 * w
    if z <= zs:
        return w
    return max(0.0, 2 * w * cos(asin(min(1.0, (z - zs) * sin(60 * D) / (zt - zs)))) - w)

def belfry(b, o, t, n, w, z0, zt, bone_):
    """A louvred belfry opening: dark recess, slanted slats, a bone frame, sill and mullion."""
    o, t, n = V(o), V(t), V(n)
    poly(b, [o + t * y + Z * z + n * 0.006 for y, z in parch(w, zt, z0, 3)], SHADE, bone_, DARKM, n)
    arch_frame(b, o + n * 0.014, t, n, parch(w + 0.025, zt + 0.035, z0 - 0.01, 3), 0.03, bone_)
    wbox(b, o, t, n, -w - 0.06, w + 0.06, z0 - 0.07, z0 - 0.01, 0.06, bone_, BONE_D, TRIM, BONE)
    k = 8
    for i in range(k):
        z = z0 + 0.10 + (zt - z0 - 0.26) * i / (k - 1)
        hw = archw(z, w, zt) - 0.01
        if hw > 0.05:
            poly(b, [o - t * hw + Z * z + n * 0.012, o + t * hw + Z * z + n * 0.012, o + t * hw + Z * (z - 0.085) + n * 0.06, o - t * hw + Z * (z - 0.085) + n * 0.06],
                 [mix(DARK, DARK_L, 0.6), mix(DARK, DARK_L, 0.6), DARK, DARK], bone_, DARKM, n + Z * 0.5)
    wbox(b, o, t, n, -0.02, 0.02, z0 - 0.01, zt - 0.06, 0.07, bone_, BONE_D, TRIM)

def gable(b, o, t, n, half, zt, bone_, depth=0.0, pin=0.3, crk=2):
    """A gable: o is the point under the apex at its foot, t the tangent, n the outward normal. Brick face, bone
    coping with crockets, a spike on the apex; with `depth` two roof slopes run back from the coping, without it the
    gable has a back face."""
    o, t, n = V(o), V(t), V(n)
    A, B_, C = o - t * half, o + t * half, V((o.x, o.y, zt))
    poly(b, [A, B_, C], [STONE, STONE, STONE_L], bone_, STONEM, n)
    if not depth:
        poly(b, [A - n * 0.04, B_ - n * 0.04, C - n * 0.04], [STONE_D, STONE_D, STONE], bone_, STONEM, -n)
    for p in (A, B_):
        if depth:
            poly(b, [p, C, C - n * depth, p - n * depth], [ROOF, ROOF_L, ROOF_L, ROOF], bone_, DARKM, (p - o).normalized() * 0.6 + Z)
        b.tube([p + n * 0.01, C + n * 0.01], [(0.045, 0.04)] * 2, bone_, BONE, n=4, up=n, mat=TRIM, capk=0.3)
        for i in range(1, crk + 1):
            q = p.lerp(C, i / (crk + 1))
            spike(b, q + n * 0.01 + Z * 0.02, 0.13, 0.024, bone_)
    spike(b, C + n * 0.01 - Z * 0.03, pin, 0.045, bone_)

def buttress(b, o, t, n, hw, steps, bone_):
    """A stepped buttress against the wall at o (z = 0): tangent t, normal n, half width hw; steps = [(top, depth),
    ...] from the ground up. Black base, brick stages, sloped bone offsets between them, a bone cap."""
    o, t, n = V(o), V(t), V(n)
    ring = lambda z, d, w=hw: [o - t * w + Z * z, o + t * w + Z * z, o + t * w + n * d + Z * z, o - t * w + n * d + Z * z]
    d0 = steps[0][1]
    loft(b, [ring(0.0, d0 + 0.08, hw + 0.05), ring(0.30, d0 + 0.08, hw + 0.05), ring(0.34, d0 + 0.03, hw + 0.02)], dark(0.0, 0.4), bone_, DARKM)
    z = 0.0
    for k, (zt, d) in enumerate(steps):
        last = k == len(steps) - 1
        loft(b, [ring(z, d), ring(zt if last else zt - 0.30, d)], stone(z, zt), bone_)
        if last:
            loft(b, [ring(zt, d + 0.03, hw + 0.02), ring(zt + 0.06, d + 0.03, hw + 0.02)], BONE_D, bone_, TRIM)
            poly(b, ring(zt + 0.06, d + 0.03, hw + 0.02), BONE, bone_, TRIM, Z)
        else:
            loft(b, [ring(zt - 0.30, d + 0.03, hw + 0.02), ring(zt - 0.23, d + 0.03, hw + 0.02), ring(zt, steps[k + 1][1], hw)], bonec(zt - 0.3, zt), bone_, TRIM)
        z = zt

def octa(c, r, z):
    """An octagon of inradius r round c at height z."""
    return [V((c[0] + r / cos(pi / 8) * cos(pi / 8 + i * pi / 4), c[1] + r / cos(pi / 8) * sin(pi / 8 + i * pi / 4), z)) for i in range(8)]

def spire(b, c, z0, tip, bone_):
    """A tall octagonal spire in six tiers: each tier a dark red-brown skirt over a black collar with a spike on every
    corner, eight black ribs up the edges, a knopped finial and a needle."""
    zn = tip - 0.80
    zs = [z0 + (zn - z0) * f for f in (0.0, 0.24, 0.45, 0.63, 0.78, 0.90, 1.0)]
    r0, r1 = TH - 0.03, 0.07
    rr = lambda z: r0 + (r1 - r0) * (z - z0) / (zn - z0)
    for i in range(len(zs) - 1):
        za, zb = zs[i], zs[i + 1]
        ra, rb = rr(za), rr(zb) * 0.86
        loft(b, [octa(c, ra * 1.10, za), octa(c, ra * 1.10, za + 0.05), octa(c, ra, za + 0.09)], dark(za, za + 0.1), bone_, DARKM)
        loft(b, [octa(c, ra, za + 0.09), octa(c, rb, zb + 0.01)],
             lambda i_, j, co, za=za: mix(SPIRE_L, SPIRE, 0.75 * i_ + 0.25 * hsh(j, za)), bone_, DARKM)
        for p in octa(c, ra * 1.06, za + 0.04):
            dx, dy = p.x - c[0], p.y - c[1]
            k = 1 / hypot(dx, dy)
            spike(b, p, 0.17 - 0.012 * i, 0.024, bone_, (dx * k * 0.07, dy * k * 0.07), DARK, DARK_L, DARKM)
    for p0, p1 in zip(octa(c, r0 * 1.01, z0 + 0.09), octa(c, r1, zn)):
        b.tube([p0, p1], [(0.024, 0.024), (0.012, 0.012)], bone_, DARK_L, n=4, mat=DARKM, capk=0.2)
    stack(b, c, [(zn - 0.05, 0.075, 0.075), (zn + 0.05, 0.05, 0.05), (zn + 0.10, 0.10, 0.10), (zn + 0.16, 0.10, 0.10), (zn + 0.22, 0.045, 0.045)],
          bone_, dark(zn, zn + 0.2), DARKM, cap=None)
    spike(b, (c[0], c[1], zn + 0.22), 0.58, 0.042, bone_, c0=DARK, c1=DARK_L, mat=DARKM)

def batfinial(b, p, n, bone_):
    """A bone bat with raised wings on a short pillar standing on p, its face along n."""
    p, n = V(p), V(n)
    t = Z.cross(n)
    stack(b, (p.x, p.y), [(p.z - 0.06, 0.06, 0.06), (p.z + 0.22, 0.05, 0.05), (p.z + 0.25, 0.075, 0.075), (p.z + 0.30, 0.075, 0.075)], bone_,
          bonec(p.z, p.z + 0.3), TRIM, cap=BONE)
    b.blob(p + Z * 0.47, Z * 0.17, 0.06, 0.06, bone_, lambda t_, th, co: mix(BONE_D, BONE, t_), up=n, n=6, k=4, mat=TRIM)
    for s in (1, -1):
        at = lambda y, z: p + t * (s * y) + Z * z
        wingfan(b, [at(0.03, 0.40), at(0.06, 0.60), at(0.20, 0.86), at(0.40, 0.95), at(0.34, 0.76), at(0.37, 0.58), at(0.25, 0.60), at(0.22, 0.44),
                    at(0.12, 0.47), at(0.05, 0.34)], BONE_D, BONE, bone_, TRIM, n, True)
        spike(b, p + t * (s * 0.035) + Z * 0.62, 0.10, 0.02, bone_)

# ------------------------------------------------------------------ parts
def build_ground(b):
    """The foundation slab (unpainted)."""
    block(b, (-H, -H, 0.0), (H, H, 0.03), 'slab', DARK, BASEM, cap=mix(DARK, DARK_L, 0.4))
    n, g = 10, 0.012                                          # flagstones, so the corners the turned cathedral leaves free read as paving
    for i in range(n):
        for j in range(n):
            x0, y0 = -H + 2 * H * i / n, -H + 2 * H * j / n
            c = mix(DARK, DARK_L, 0.25 + 0.55 * hsh(i, j, 4.0))
            poly(b, [(x0 + g, y0 + g, 0.034), (x0 + 2 * H / n - g, y0 + g, 0.034), (x0 + 2 * H / n - g, y0 + 2 * H / n - g, 0.034), (x0 + g, y0 + 2 * H / n - g, 0.034)],
                 c, 'slab', BASEM, Z)

def flyer(b, x, s, bone_):
    """A flying buttress from the pier at x over the aisle to the clerestory: straight bone coping, arched soffit."""
    y0, y1, za, zb, hw, n = AY + 0.09, NW, Z_P + 0.10, 4.50, 0.055, 7
    rings = []
    for k in range(n + 1):
        u = k / n
        y, zt = s * (y0 + (y1 - y0) * u), za + (zb - za) * u
        zu = zt - 0.13 - 0.55 * (1 - u) ** 2
        rings.append([V((x - hw, y, zu)), V((x + hw, y, zu)), V((x + hw, y, zt)), V((x - hw, y, zt))])
    loft(b, rings, stone(Z_P - 0.5, zb), bone_)
    bar(b, (x, s * y0, za + 0.02), (x, s * y1, zb + 0.02), hw + 0.02, 0.03, bone_, BONE, TRIM)

def build_flank(b, s):
    """One side (s = -1: the -Y flank the game camera sees): piers with pinnacles, runes and flying buttresses, the
    aisle with its lean-to roof and lancets."""
    sfx = 'L' if s < 0 else 'R'
    but, ais, fly, bp = 'but' + sfx, 'ais' + sfx, 'fly' + sfx, 'bp' + sfx
    for i, x in enumerate(PIERS):
        buttress(b, (x, s * AY, 0), X, Y * s, PH, [(1.55, 0.67), (2.98, 0.47), (Z_P, 0.29)], but)
        pinnacle(b, (x, s * (AY + 0.15), Z_P + 0.06), 1.25, 0.13, bp)
        runes(b, (x, s * (AY + 0.47), 0), X, Y * s, 1.90, 2.66, 4, 'glRu', 3.0 * i + s)
        niche(b, (x, s * (AY + 0.67), 0), X, Y * s, 0.075, 0.55, 0.98, but)
        if i:
            flyer(b, x, s, fly)
    ya, yb = sorted((s * NW, s * AY))
    block(b, (NX0, ya, 0.0), (NX1, yb, Z_AE), ais, stone(0.0, Z_AE), cap=None)
    block(b, (NX0 - 0.06, min(s * AY, s * (AY + 0.07)), 0.0), (NX1, max(s * AY, s * (AY + 0.07)), 0.32), ais, dark(0.0, 0.4), DARKM, cap=DARK_L)
    block(b, (NX0 - 0.03, min(s * AY, s * (AY + 0.045)), Z_AE - 0.09), (NX1, max(s * AY, s * (AY + 0.045)), Z_AE), ais, BONE_D, TRIM, cap=BONE)
    slope(b, (NX0, s * (AY + 0.04), Z_AE), (NX1, s * (AY + 0.04), Z_AE), (NX1, s * NW, Z_AT), (NX0, s * NW, Z_AT), ais, 4, 8)
    poly(b, [(NX0, s * AY, Z_AE), (NX0, s * NW, Z_AE), (NX0, s * NW, Z_AT)], STONE, ais, STONEM, -X)
    for x in BAYS:
        window(b, (x, s * AY, 0), X, Y * s, 0.13, 0.95, 1.95, 'glN', ('coN0',), ais)
    window(b, (NX0, s * (NW + AY) / 2, 0), Y, -X, 0.11, 1.0, 1.9, 'glN', ('coN0',), ais)

def parapet(b, s):
    """The pierced bone parapet on the nave's cornice."""
    y = s * (NW + 0.045)
    block(b, (NX0, min(s * NW, s * (NW + 0.09)), Z_E - 0.10), (NX1, max(s * NW, s * (NW + 0.09)), Z_E), 'nave', BONE_D, TRIM, cap=BONE)
    bar(b, (NX0, y, Z_E + 0.235), (NX1, y, Z_E + 0.235), 0.035, 0.025, 'nave', BONE, TRIM)
    bar(b, (NX0, y, Z_E + 0.11), (NX1, y, Z_E + 0.11), 0.006, 0.10, 'nave', SHADE, STONEM)
    k = 20
    for i in range(k):
        x = NX0 + (NX1 - NX0) * (i + 0.5) / k
        stack(b, (x, y), [(Z_E, 0.026, 0.026), (Z_E + 0.21, 0.026, 0.026)], 'nave', bonec(Z_E, Z_E + 0.2), TRIM, cap=None)
    for x in PIERS:
        stack(b, (x + 0.02, y), [(Z_E, 0.05, 0.05), (Z_E + 0.30, 0.05, 0.05)], 'nave', bonec(Z_E, Z_E + 0.3), TRIM, cap=None)
        spike(b, (x + 0.02, y, Z_E + 0.30), 0.22, 0.045, 'nave', c0=DARK, c1=DARK_L, mat=DARKM)

def build_nave(b):
    """The nave's body: clerestory with lancets and pilasters, cornice and parapet, the east wall with a tall window
    between two stepped buttresses, the rear base."""
    block(b, (NX0, -NW, 0.0), (NX1, NW, Z_E), 'nave', stone(0.0, Z_E), cap=None)
    block(b, (-H, -AY - 0.04, 0.0), (NX0, AY + 0.04, 0.32), 'nave', dark(0.0, 0.4), DARKM, cap=DARK_L)
    for s in (-1, 1):
        for x in BAYS:
            window(b, (x, s * NW, 0), X, Y * s, 0.15, 3.45, 4.45, 'glN', ('coN0', 'coN1'), 'nave')
        for x in PIERS[1:]:
            wbox(b, (x, s * NW, 0), X, Y * s, -0.07, 0.07, Z_AT, Z_E - 0.10, 0.05, 'nave', stone(Z_AT, Z_E), STONEM)
        parapet(b, s)
    window(b, (NX0, 0, 0), Y, -X, 0.30, 2.55, 4.45, 'glN', ('coN0', 'coN1'), 'nave', k=3)
    for dy in (-0.66, 0.66):
        buttress(b, (NX0, dy, 0), Y, -X, 0.09, [(2.4, 0.17), (3.9, 0.09)], 'nave')
    block(b, (NX0 - 0.03, -NW, Z_E - 0.10), (NX0, NW, Z_E), 'nave', BONE_D, TRIM, cap=BONE)

def build_roof(b):
    """The nave's slate roof, the iron cresting and the east gable with its bat."""
    for s in (-1, 1):
        slope(b, (NX0 + 0.02, s * NW, Z_E + 0.02), (XC - 0.02, s * NW, Z_E + 0.02), (XC - 0.02, 0, Z_R), (NX0 + 0.02, 0, Z_R), 'roof', 7, 10)
    cresting(b, (NX0 + 0.16, 0, Z_R - 0.02), (XC - 0.14, 0, Z_R - 0.02), 'crest')
    gable(b, (NX0, 0, Z_E), Y, -X, NW, Z_G - 0.10, 'roof', pin=0.05, crk=4)
    batfinial(b, (NX0 + 0.02, 0, Z_G - 0.10), -X, 'ornR')

def rose(b, o, n, r):
    """The rose window: glowing pane with a gradient and two brighter layers, and real tracery over it: a bone rim
    in an iron ring, a hub, a middle ring and eight spokes."""
    o, n = V(o), V(n)
    at = lambda a, rr, off: o + n * off + (Y * cos(a) + Z * sin(a)) * rr
    ring = lambda rr, off, k=16: [at(2 * pi * i / k, rr, off) for i in range(k)]
    pane(b, [ring(r, 0.013), ring(r * 0.55, 0.013), ring(r * 0.05, 0.013)], (G_DARK, G_MID, G_HOT), 'glR', n)
    pane(b, [ring(r * 0.84, 0.018), ring(r * 0.45, 0.018), ring(r * 0.04, 0.018)], (G_MID, G_HOT, G_HOT), 'coR0', n)
    pane(b, [ring(r * 0.44, 0.022), ring(r * 0.20, 0.022), ring(r * 0.03, 0.022)], (G_HOT, G_CORE, G_CORE), 'coR1', n)
    loop = lambda rr, off, k=16: [at(2 * pi * i / k, rr, off) for i in range(k + 1)]
    b.tube(loop(r + 0.03, 0.02), [(0.05, 0.045)] * 17, 'front', BONE, n=4, up=n, mat=TRIM, caps=(False, False))
    b.tube(loop(r + 0.105, 0.012), [(0.03, 0.03)] * 17, 'front', IRON_L, n=4, up=n, mat=DARKM, caps=(False, False))
    b.tube(loop(r * 0.62, 0.036), [(0.016, 0.016)] * 17, 'front', BONE, n=4, up=n, mat=TRIM, caps=(False, False))
    b.tube(loop(r * 0.24, 0.036, 8), [(0.024, 0.02)] * 9, 'front', BONE, n=4, up=n, mat=TRIM, caps=(False, False))
    for i in range(8):
        a = pi / 8 + i * pi / 4
        b.tube([at(a, r * 0.24, 0.036), at(a, r, 0.036)], [(0.019, 0.018)] * 2, 'front', BONE, n=4, up=n, mat=TRIM, caps=(False, False))
        c = at(a + pi / 8, r * 0.80, 0.036)                   # a cusp in every outer light
        poly(b, [c - Z * 0.04, c + Y * 0.04, c + Z * 0.04, c - Y * 0.04], BONE_D, 'front', TRIM, n)

def torch(b, i, x, y, z):
    """A wall torch on a face whose normal is +x: iron bracket and cup, a flame on its own bone."""
    b.tube([(x, y, z - 0.13), (x + 0.05, y, z - 0.10), (x + 0.055, y, z - 0.03)], [(0.012, 0.012)] * 3, 'front', IRON_L, n=4, mat=DARKM, capk=0.3)
    stack(b, (x + 0.055, y), [(z - 0.05, 0.018, 0.018), (z + 0.03, 0.038, 0.038)], 'front', dark(z - 0.05, z + 0.03), DARKM, cap=SHADE)
    b.blob((x + 0.055, y, z + 0.10), Z * 0.085, 0.036, 0.036, 'fl%d' % i, lambda t, th, co: mix(F_IN, F_OUT, ss(0.2, 1.0, t)), up=X, n=6, k=4, mat=GLOW)

def build_porch(b):
    """The deep arched portal: a gabled porch, the door set back in it, jamb shafts, mouldings, the bat, torches."""
    arch = parch(AW, AZ, 0.0, 4)
    outer = [(PW, 0), (PW, 1.2), (PW, 2.3), (0.52, 2.65), (0.26, 3.0), (0, 3.35), (-0.26, 3.0), (-0.52, 2.65), (-PW, 2.3), (-PW, 1.2), (-PW, 0)]
    loft(b, [[V((XPF, y, z)) for y, z in arch], [V((XPF, y, z)) for y, z in outer]], stone(0.0, 3.3), 'front', closed=False, out=X)
    loft(b, [[V((XPF, y, z)) for y, z in arch], [V((XD, y, z)) for y, z in arch]],
         lambda i, j, co: mix(STONE_D, SHADE, 0.3 + 0.5 * i), 'front', closed=False, out=-Y)
    poly(b, [(XD, y, z) for y, z in arch], SHADE, 'front', STONEM, X)
    for s in (1, -1):
        poly(b, [(XC, s * PW, 0), (XPF, s * PW, 0), (XPF, s * PW, 2.3), (XC, s * PW, 2.3)], [STONE_D, STONE_D, STONE, STONE], 'front', STONEM, Y * s)
        poly(b, [(XC, s * PW, 2.3), (XPF, s * PW, 2.3), (XPF, 0, 3.35), (XC, 0, 3.35)], [ROOF, ROOF, ROOF_L, ROOF_L], 'front', DARKM, Y * s * 0.8 + Z * 0.6)
        block(b, (XC, min(s * 0.48, s * 0.84), 0.0), (XPF + 0.06, max(s * 0.48, s * 0.84), 0.30), 'front', dark(0.0, 0.4), DARKM, cap=DARK_L)
        b.tube([(XPF + 0.02, s * (PW + 0.04), 2.26), (XPF + 0.02, 0, 3.40)], [(0.05, 0.045)] * 2, 'front', BONE, n=4, up=X, mat=TRIM, capk=0.3)
        for f in (0.25, 0.5, 0.75):
            q = V((XPF + 0.02, s * (PW + 0.04), 2.26)).lerp(V((XPF + 0.02, 0, 3.40)), f)
            spike(b, q + Z * 0.02, 0.17, 0.026, 'front', (0, s * 0.07))
        for dx in (0.045, 0.115):                             # jamb shafts
            stack(b, (XPF - dx, s * (AW - 0.035)), [(0.30, 0.04, 0.04), (0.36, 0.027, 0.027), (1.34, 0.027, 0.027), (1.37, 0.042, 0.042), (1.42, 0.042, 0.042)],
                  'front', bonec(0.3, 1.4), TRIM, cap=BONE_D)
        wbox(b, (XPF, s * 0.64, 0), Y, X, -0.10, 0.10, 2.02, 2.10, 0.035, 'front', BONE_D, TRIM, BONE)
    spike(b, (XPF + 0.02, 0, 3.38), 0.45, 0.045, 'front')
    arch_frame(b, (XPF + 0.012, 0, 0), Y, X, parch(AW + 0.035, AZ + 0.05, 1.40, 4), 0.04, 'front')
    arch_frame(b, (XPF + 0.008, 0, 0), Y, X, parch(AW + 0.12, AZ + 0.17, 1.40, 4), 0.032, 'front', BONE_D)
    # the double door
    w, z0, zt, xd = 0.44, 0.03, 1.98, XD + 0.008
    k = 8
    for i in range(k):
        ya, yb = -w + 2 * w * i / k, -w + 2 * w * (i + 1) / k
        c = mix(WOOD_D, WOOD, 0.3 + 0.7 * hsh(i, 5))
        poly(b, [(xd, ya, z0), (xd, yb, z0), (xd, yb, archz(yb, w, zt)), (xd, ya, archz(ya, w, zt))],
             [c, c, mix(c, WOOD_D, 0.6), mix(c, WOOD_D, 0.6)], 'front', WOODM, X)
    for z in (0.42, 1.12):                                    # iron bands, the seam, ring handles
        block(b, (xd, -w + 0.02, z), (xd + 0.02, w - 0.02, z + 0.06), 'front', IRON, DARKM, cap=IRON_L)
    block(b, (xd, -0.014, z0), (xd + 0.018, 0.014, zt - 0.03), 'front', IRON, DARKM, cap=None)
    for s in (1, -1):
        b.blob((xd + 0.03, s * 0.09, 0.82), X * 0.016, 0.045, 0.045, 'front', IRON_L, up=Z, n=6, k=3, mat=DARKM)
    # the bat over the door
    c = V((XPF + 0.05, 0, 2.70))
    b.blob(c, Z * 0.13, 0.055, 0.05, 'bat', lambda t, th, co: mix(GARG_D, GARG, t), up=X, n=6, k=4, mat=DARKM)
    b.blob(c + Z * 0.15, Z * 0.05, 0.045, 0.045, 'bat', GARG, up=X, n=6, k=3, mat=DARKM)
    for s in (1, -1):
        spike(b, c + V((0, s * 0.03, 0.17)), 0.09, 0.018, 'bat', (0, s * 0.02), GARG_D, GARG, DARKM)
        at = lambda y, z: V((XPF + 0.03, s * y, z))
        wingfan(b, [at(0.05, 2.76), at(0.10, 2.90), at(0.26, 3.02), at(0.56, 2.98), at(0.47, 2.84), at(0.44, 2.66), at(0.33, 2.76), at(0.27, 2.60),
                    at(0.17, 2.70), at(0.06, 2.62)], GARG_D, WING, 'batw%d' % (s > 0), DARKM, X)
    for i, (x, y, z) in enumerate(TORCHES):
        torch(b, i, x, y, z)

def build_front(b):
    """The centre bay between the towers: wall, string courses, the rose in a pointed bone arch, the west gable with
    a glowing roundel and the bat finial."""
    block(b, (0.90, -TY + TH - 0.01, 0.0), (XC, TY - TH + 0.01, Z_E), 'front', stone(0.0, Z_E), cap=None)
    hw = TY - TH
    for z in (3.42, Z_E - 0.08):
        wbox(b, (XC, 0, 0), Y, X, -hw, hw, z, z + 0.08, 0.04, 'front', BONE_D, TRIM, BONE)
    rose(b, (XC, 0, ROSE_Z), X, ROSE_R)
    arch_frame(b, (XC + 0.012, 0, 0), Y, X, parch(ROSE_R + 0.15, ROSE_Z + ROSE_R + 0.42, ROSE_Z - 0.35, 4), 0.04, 'front')
    gable(b, (XC, 0, Z_E), Y, X, hw, Z_G, 'fgab', pin=0.05, crk=4)
    o = V((XC, 0, 5.72))
    ring = lambda rr, off, k=8: [o + X * off + (Y * cos(2 * pi * i / k) + Z * sin(2 * pi * i / k)) * rr for i in range(k)]
    pane(b, [ring(0.10, 0.013), ring(0.05, 0.013), ring(0.008, 0.013)], (G_DARK, G_MID, G_HOT), 'glR', X)
    b.tube(ring(0.115, 0.02) + ring(0.115, 0.02)[:1], [(0.026, 0.024)] * 9, 'fgab', BONE, n=4, up=X, mat=TRIM, caps=(False, False))
    batfinial(b, (XC - 0.02, 0, Z_G), X, 'orn')

def tower(b, i, s):
    """A west tower (s = -1: the -Y one). Storeys on their own bones: A to the first string course (base, blind
    arcade, banners), B (lancets, arcade), C (the louvred belfry); G the four gables and corner pinnacles; S the spire."""
    A, B_, C, G, S_ = ('t%d%s' % (i, n) for n in 'ABCGS')
    gl, cores = 'glT%d' % i, ('coT%d0' % i, 'coT%d1' % i)
    c0 = (0, 0)
    with moved(b, lm((TX, s * TY))):
        stack(b, c0, [(0.0, TH + 0.16, TH + 0.16), (0.30, TH + 0.16, TH + 0.16), (0.34, TH + 0.10, TH + 0.10)], A, dark(0.0, 0.4), DARKM, cap=None)
        stack(b, c0, [(0.34, TH + 0.10, TH + 0.10), (0.40, TH + 0.10, TH + 0.10), (0.48, TH + 0.01, TH + 0.01)], A, bonec(0.3, 0.5), TRIM, cap=None)
        stack(b, c0, [(0.0, TH, TH), (Z_A, TH, TH)], A, stone(0.0, Z_A), cap=None)
        stack(b, c0, [(Z_A, TH, TH), (Z_B, TH, TH)], B_, stone(Z_A, Z_B), cap=None)
        stack(b, c0, [(Z_B, TH, TH), (Z_C, TH, TH)], C, stone(Z_B, Z_C), cap=None)
        poly(b, rect(c0, TH, TH, Z_C), DARK, C, DARKM, Z)
        poly(b, rect(c0, TH, TH, Z_A), DARK, A, DARKM, Z)                 # floors, seen while the next storey waits
        poly(b, rect(c0, TH, TH, Z_B), DARK, B_, DARKM, Z)
        for z0, z1, bn in ((Z_A - 0.10, Z_A, A), (4.95, 5.05, B_), (5.62, 5.72, B_), (Z_B, Z_B + 0.10, C), (Z_C - 0.10, Z_C, C)):
            block(b, (-TH - 0.035, -TH - 0.035, z0), (TH + 0.035, TH + 0.035, z1), bn, bonec(z0, z1), TRIM, cap=BONE)
        for sx in (1, -1):
            for sy in (1, -1):
                q = (sx * TH, sy * TH)
                seat = (sx, sy * s) in ((1, 1), (1, -1), (-1, 1))
                stack(b, q, [(0.0, 0.21, 0.21), (0.30, 0.21, 0.21), (0.34, 0.17, 0.17)], A, dark(0.0, 0.4), DARKM, cap=None)
                stack(b, q, [(0.0, 0.16, 0.16), (Z_A - 0.25, 0.16, 0.16)], A, stone(0.0, Z_A), cap=None)
                stack(b, q, [(Z_A - 0.25, 0.18, 0.18), (Z_A - 0.17, 0.18, 0.18), (Z_A + 0.10, 0.125, 0.125)], A, bonec(Z_A - 0.25, Z_A + 0.1), TRIM, cap=None)
                stack(b, q, [(Z_A, 0.125, 0.125), (Z_B - 0.12, 0.125, 0.125)], B_, stone(Z_A, Z_B), cap=None)
                for d_, t_ in ((V((sx, 0, 0)), Y), (V((0, sy, 0)), X)):
                    if (d_.x > -0.5 or sy * s > 0) and (d_.y * s > -0.5 or sx > 0):          # not the faces inside the nave or the centre bay
                        niche(b, V((q[0], q[1], 0)) + d_ * 0.16, t_, d_, 0.075, 2.05, 2.48, A)
                        niche(b, V((q[0], q[1], 0)) + d_ * 0.125, t_, d_, 0.06, 4.55, 4.95, B_)
                if seat:
                    stack(b, q, [(Z_B - 0.12, 0.15, 0.15), (Z_B - 0.04, 0.17, 0.17), (Z_B + 0.02, 0.17, 0.17)], B_, dark(Z_B - 0.1, Z_B), DARKM, cap=DARK_L)
                else:
                    stack(b, q, [(Z_B - 0.12, 0.16, 0.16), (Z_B - 0.04, 0.16, 0.16), (Z_B + 0.28, 0.01, 0.01)], B_, dark(Z_B - 0.1, Z_B + 0.3), DARKM, cap=None)
                stack(b, q, [(Z_B, 0.09, 0.09), (Z_C, 0.09, 0.09)], C, stone(Z_B, Z_C), cap=None)
                pinnacle(b, (q[0], q[1], Z_C), 1.55, 0.115, G, 0.34)
        for a in range(4):
            d, t = dirs(a)
            o = d * TH
            outer = d.y * s > 0.5
            inner = d.y * s < -0.5
            if not inner:
                window(b, o, t, d, 0.20, 3.55, 4.75, gl, cores, B_)
            if d.x > 0.5 or outer:
                arcade(b, o, t, d, 0.48, 2.50, Z_A - 0.10, 5, A)
            arcade(b, o, t, d, 0.50, 5.07, 5.62, 6, B_)
            belfry(b, o, t, d, 0.34, Z_B + 0.30, Z_C - 0.20, C)
            gable(b, o + Z * Z_C, t, d, 0.50, Z_C + 0.80, G, depth=0.45)
        spire(b, c0, Z_C, TIP, S_)

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                         # nothing leaves the footprint or the ground
        co = V(co)
        return vert(V((max(-H, min(H, co.x)), max(-H, min(H, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_ground(b)
    for s in (-1, 1):
        build_flank(b, s)
    build_nave(b)
    build_roof(b)
    build_front(b)
    build_porch(b)
    for i, s in enumerate((-1, 1)):
        tower(b, i, s)
    for i, (p, yaw) in enumerate(BANNER_AT):
        with moved(b, lm(p, yaw)):
            banner(b, (0, 0, 2.38), 0.22, 1.0, 'bn%d' % i)
    for i, (p, yaw, z, sc, wings) in enumerate(GARGOYLES):
        with moved(b, lm(p, yaw, z) @ Matrix.Scale(sc, 4)):
            gargoyle(b, 'g%d' % i, 'g%dwl' % i if wings else 'g%d' % i, 'g%dwr' % i if wings else 'g%d' % i)
    b.vert = vert

# ------------------------------------------------------------------ clips
BANN = [n for n, _ in BANNERS]
WINGN = [n for n, _, _ in WINGS]
TB = ['t%d%s' % (i, n) for i in range(2) for n in 'ABCGS']
GLOWN = ['glN', 'coN0', 'coN1', 'glRu', 'glR', 'coR0', 'coR1'] + [n % i for i in range(2) for n in ('glT%d', 'coT%d0', 'coT%d1')]
FLN = ['fl%d' % i for i in range(len(TORCHES))]
SCALED = (['butL', 'butR', 'aisL', 'aisR', 'nave', 'front', 'roof', 'crest', 'flyL', 'flyR', 'bpL', 'bpR', 'fgab', 'orn', 'ornR', 'bat']
          + TB + GLOWN + FLN + BANN + WINGN + GARGS)
MOVED = sorted(set(GARGS + BANN + WINGN + FLN + sorted(HZ)))
OFF = (0.002, 0.002, 0.002)
# flickering layers: bone, how far the layer is pulled in (as a part of its distance from the bone), speed, phase
CORES = [('coN0', 0.05, 1, 0.0), ('coN1', 0.05, 1, 3.6), ('coR0', 0.03, 1, 5.0), ('coR1', 0.03, 2, 3.9),       # phases at which a layer
         ('coT00', 0.07, 1, 4.4), ('coT01', 0.07, 1, 4.9), ('coT10', 0.07, 1, 3.0), ('coT11', 0.07, 1, 5.5)]     # is at rest at f = 0

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, (n, ax) in enumerate(BANNERS):
        fk[n] = (Matrix.Rotation((4.0 * (sin(w + 1.7 * i) - sin(1.7 * i)) + 1.5 * (sin(2 * w + i) - sin(i))) * D, 4, ax), (0, 0, 0))
    for i, (n, ax, amp) in enumerate(WINGS):
        fk[n] = (Matrix.Rotation(amp * D * (sin(w + 0.9 * (i // 2)) - sin(0.9 * (i // 2))), 4, ax), (0, 0, 0))
    for n, k, sp, ph in CORES:                                # the bright layers sink behind the panes and come back
        c = 1 - k * ss(0.0, 0.7, sin(w * sp + ph) - 0.15)
        sc[n] = (c, 1.0, c)
    for i, n in enumerate(FLN):
        a = 1 + 0.22 * (sin(3 * w + 2.0 * i) - sin(2.0 * i)) + 0.10 * (sin(5 * w + i) - sin(i))
        sc[n] = (1 + 0.15 * (sin(4 * w + 1.3 * i) - sin(1.3 * i)), a, 1 + 0.15 * (sin(2 * w + 2.1 * i) - sin(2.1 * i)))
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
    sc['butL'], sc['butR'] = courses(f, 1, 11, 4), courses(f, 2, 12, 4)           # piers, aisles, nave
    sc['aisL'], sc['aisR'] = courses(f, 5, 14, 4), courses(f, 6, 15, 4)
    sc['nave'] = courses(f, 9, 24, 6)
    sc['front'] = courses(f, 14, 28, 6)                                           # the west front
    sc['roof'], sc['fgab'] = up(f, 26, 8), up(f, 29, 7)                           # roof and gable
    sc['flyL'], sc['flyR'] = up(f, 30, 7), up(f, 31, 7)
    sc['crest'] = up(f, 35, 6)
    sc['bpL'], sc['bpR'] = up(f, 36, 7), up(f, 37, 7)
    for i in range(2):                                                            # towers storey by storey
        sc['t%dA' % i] = courses(f, 12 + i, 24 + i, 5)
        sc['t%dB' % i] = OFF if f < 25 + i else courses(f, 25 + i, 34 + i, 4)
        sc['t%dC' % i] = up(f, 34 + i, 8)
        sc['t%dG' % i] = up(f, 42 + i, 7)
        sc['t%dS' % i] = up(f, 45 + 2 * i, 11)
    sc['orn'], sc['ornR'], sc['bat'] = pop(f, 50), pop(f, 51), pop(f, 52)         # ornaments, gargoyles, banners
    for i, n in enumerate(GARGS):
        t0 = 50 + 0.6 * i
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 5, 0.3))
        fk[n] = (I4, (0, 0, 0.3 * (1 - curve([(t0, 0.0, 's'), (t0 + 8, 1.0, 'o')], f))))
    for i, n in enumerate(BANN):
        sc[n] = up(f, 54 + 0.6 * i, 6)
    sc['glN'], sc['glRu'], sc['glT0'], sc['glT1'], sc['glR'] = light(f, 60), light(f, 61), light(f, 62), light(f, 63), light(f, 64, 0.95)
    sc['coN0'], sc['coN1'] = light(f, 63), light(f, 65)                           # the windows light last
    for i in range(2):
        sc['coT%d0' % i], sc['coT%d1' % i] = light(f, 64 + i), light(f, 66)
    sc['coR0'], sc['coR1'] = light(f, 66, 0.95), light(f, 67, 0.95)
    for i, n in enumerate(FLN):
        sc[n] = pop(f, 64 + 2 * i, 5)
    for n, z in HZ.items():                                   # what is still hidden waits in the foundation, not in mid-air
        if sc.get(n) == OFF:
            fk[n] = (I4, (0, 0, -z))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: 'left' is the +Y flank
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

# The cathedral is modelled and painted in its own axes (west front toward +X). After the paint views are framed,
# everything but the square paving slab is turned by YAW about the vertical, toward the game camera, and scaled so that
# the turned plan still fits the footprint; the height is scaled by ZK times that, which makes the cathedral as broad
# against its height as the artwork draws it. Reference views and the bake work on the unturned mesh, so the painted
# pictures keep fitting.
YAW = -25 * D
ZK = 0.88
STATIC = ('slab',)
TURN = {}                                # 'm': the turn as a 4 x 4 matrix, set once the model is built

def _move(ob, m):
    keep_ = {g.index for g in ob.vertex_groups if g.name in STATIC}
    for v in ob.data.vertices:
        if not any(g.group in keep_ for g in v.groups):
            v.co = m @ v.co
    ob.data.update()

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up_, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up_, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up_, -cr_, cu, W, False, False)
    rz = Matrix.Rotation(YAW, 4, 'Z')
    sc = H / max(max(abs((rz @ v.co).x), abs((rz @ v.co).y)) for v in ob.data.vertices)
    TURN['m'] = rz @ Matrix.Diagonal((sc, sc, sc * ZK, 1.0))
    print('UNIT turned %.1f degrees, scaled %.4f, height %.4f' % (degrees(YAW), sc, sc * ZK), flush=True)
    _move(ob, TURN['m'])
    ob.parent.data.transform(TURN['m'])

def _unturned(fn):
    def g(ob, *a):
        _move(ob, TURN['m'].inverted())
        try:
            return fn(ob, *a)
        finally:
            _move(ob, TURN['m'])
    return g

def turned(pose):
    """The clip `pose`, written in the cathedral's own axes, as the world-axis rotations and offsets the rig wants."""
    def f(fr):
        fk, foot, sc = pose(fr)
        m, r = TURN['m'], Matrix.Rotation(YAW, 4, 'Z')
        return {n: (r @ v[0] @ r.inverted(),) + tuple(tuple(m.to_3x3() @ V(t)) for t in v[1:]) for n, v in fk.items()}, foot, sc
    return f

buildingkit.unitkit.render_refviews = _unturned(buildingkit.unitkit.render_refviews)

# Flow draws the towers a little narrower than they are, so the model's outline reaches into the picture's grey backdrop
# along the tower edges, and the bake would paint that grey onto the corner buttresses. Where a fitted picture shows
# backdrop, it paints nothing: those texels take another view or the vertex colours.
_load = buildingkit.unitkit.load_painted

def load_painted(name):
    import numpy as np
    from PIL import Image, ImageFilter
    lin, valid = _load(name)
    srgb = (np.clip(lin, 0, 1) ** (1 / 2.2) * 255)
    fg = Image.fromarray(((np.abs(srgb - 128).max(axis=2) > 24) * 255).astype(np.uint8))
    fg = fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(15))
    drawn = np.asarray(fg) > 127
    print('PAINT %s: %d outline pixels on the backdrop left unpainted' % (name, int((valid & ~drawn).sum())), flush=True)
    return lin, valid & drawn

buildingkit.unitkit.load_painted = load_painted
buildingkit.unitkit.bake_atlas = _unturned(buildingkit.unitkit.bake_atlas)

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

NOTE = ('The walls are dark red-brown brick, the trim is bone-coloured stone, the bases, spire ribs, pinnacles and roofs are near-black: all of it '
        'must stay as dark as rendered, never pale, pink or orange. The red windows, the rose window, the red runes and the torch flames glow exactly '
        'as rendered: keep their shapes and paint nothing over them. Keep every wall, tower, spire, pinnacle, buttress, arch and gargoyle exactly '
        'where the render shows it and add no parts, no extra towers, no banners on poles, no ground.')
WIDTH_NOTE = ('The towers are exactly as wide as rendered from their bases to their gables, with straight vertical outer edges: do not narrow or taper them, '
              'and fill the render\'s outline exactly, edge to edge. ')
TOP_NOTE = NOTE + ' Seen from above: a long near-black slate roof with an iron ridge cresting, two lean-to slate aisle roofs, and two octagonal spires seen from their tips.'

UNIT = dict(
    slug='cathedral_of_night',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/cathedral_of_night_idle.png',
    describe='a tall gothic vampire cathedral of dark red-brown brick with bone-coloured stone trim on a black base: a west front with two tall square towers, each with corner buttresses, glowing red lancet windows, blind arcades, louvred belfry openings, four gables, black corner pinnacles and a tall black ribbed spire in tiers with dark red-brown panels; between the towers a gable with a big round glowing red rose window with bone tracery over a deep arched portal with a wooden double door, a dark bat above it, two torches and dark red banners; behind, a long nave with a near-black slate roof and iron cresting, a bone parapet, red lancet windows, lean-to aisles, a row of stepped buttresses with black pinnacles and glowing red rune strips, flying buttresses and crouching winged stone gargoyles',
    paint_style='hand-painted dark gothic fantasy architecture: dark red-brown brick walls with fine darker mortar joints and a few lighter worn bricks, bone-coloured ivory stone trim, string courses, window frames, gable copings and colonnettes with brown shading, near-black stone bases, near-black slate roof tiles, black spire ribs and pinnacles, dark red-brown spire panels, black wrought iron, dark brown wooden door planks with black iron bands, dark red cloth banners with a gold edge, grey-brown stone gargoyles, glowing red stained glass. Dark overall with strong contrast between dark red brick, ivory bone and glowing red. Matte, nothing metallic or shiny, no snow, no moss, no pale or pink walls.',
    paint_notes={'side': NOTE, 'front': WIDTH_NOTE + NOTE, 'back': WIDTH_NOTE + NOTE, 'top': TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=turned(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=turned(construct))},
)
run(UNIT, __file__)
