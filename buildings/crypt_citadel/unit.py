"""Crypt Citadel (Nocturne Coven main building, footprint 5 x 5 cells = 5 x 5 m): a square walled citadel of near-black
stone. A crenellated curtain wall with bone spikes stands on the footprint's edge between four square corner bastions
(banners, three crouching winged gargoyles). The gate is in the +X wall between two pillars that carry robed winged
statues, under a giant skull and a ribcage arch. Three chapel blocks with paired pointed spires, glowing red pointed
windows and rose windows: the tall cathedral A at the -X wall (facade toward the courtyard) with a low side aisle,
chapel B at the +Y wall, chapel C in the -Y wall (facade outward). A cloister runs along the +Y wall. In the paved
courtyard a large red crystal floats in a claw of bone talons on a stepped plinth, with two fire bowls.
Run: ../../kit/unit.sh buildings/crypt_citadel stills clip=Idle clip=Construct

The layout is in the tables below, in local axes: gate wall +x, the artwork's near corner (+x, -y); TURN turns the whole
building about Z (0: that corner faces the game camera). Every part is built in its own frame (`moved`) by a function,
so the upgrades can change the tables and add parts. No weapon, so no fx_muzzle. Glow materials are constant: windows
light by sliding out of the wall. Idle: the crystal bobs and pulses, window cores and flames flicker, banners sway, a
gargoyle shifts its wings. Construct: walls rise course by course, bastions, gate and chapels follow, spires shoot up,
gargoyles and statues settle, windows light, the crystal rises last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor

# ------------------------------------------------------------------ colours and materials
STONE_D = L(0.085, 0.085, 0.095); STONE = L(0.18, 0.18, 0.20); STONE_L = L(0.33, 0.33, 0.36)
ROOF = L(0.11, 0.11, 0.13); ROOF_L = L(0.22, 0.22, 0.25); IRON = L(0.035, 0.035, 0.045)
BONE = L(0.74, 0.68, 0.54); BONE_D = L(0.46, 0.41, 0.31)
CLOTH = L(0.44, 0.05, 0.06); CLOTH_D = L(0.20, 0.02, 0.03)
PAVE = L(0.20, 0.18, 0.18); PAVE_R = L(0.42, 0.13, 0.11)
GARG = L(0.19, 0.19, 0.21); GARG_D = L(0.09, 0.09, 0.10); WING = L(0.15, 0.08, 0.09)
G_DARK = L(0.40, 0.02, 0.03); G_MID = L(0.92, 0.11, 0.08); G_CORE = L(1.0, 0.50, 0.34)
C_DEEP = L(0.42, 0.02, 0.04); C_MID = L(0.85, 0.07, 0.07); C_BRIGHT = L(1.0, 0.27, 0.22); C_CORE = L(1.0, 0.55, 0.45)
STONEM, TRIM, CLOTHM, PAVEM, GLOW, CRYSTAL, FLAME = range(7)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),                       # walls, roofs, gargoyles: near-black, darkened after the bake
    dict(name='Trim', rough=0.75, coat=0.05),                       # bone: spikes, frames, skull
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Paving', rough=0.9, coat=0.0),
    dict(name='Glow', emit=0.30, rough=0.4, paint=False),           # windows: tones from vertex colours
    dict(name='Crystal', emit=0.34, rough=0.22, paint=False),
    dict(name='Flame', emit=0.40, rough=0.5, paint=False),
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
LIGHT = (V((cos(-150 * D), sin(-150 * D), 0)) * 0.8 + Z * 0.6).normalized()
STONE_DARKEN = 1.0                 # factor on the stone's texels after the bake (see bake_atlas below)

# ------------------------------------------------------------------ layout (metres, local axes)
TURN = 0.0                         # the one turn angle of the whole building about Z, radians
H = 2.5                            # half footprint
EDGE = 0.04                        # how far base courses, buttresses and relief stand out of the wall face
WALL_T, WALL_H = 0.36, 0.92        # curtain wall: thickness, height of the wall walk
BAST = 0.80                        # side of a corner bastion
L_WALL = H - BAST                  # a wall run reaches from -L_WALL to L_WALL along its own y axis
# wall runs: yaw of the outward normal (degrees); windows, buttresses: positions along the run; skip: no merlons there;
# gaps: no wall there (a chapel stands in the wall)
WALLS = [
    dict(name='wall0', yaw=0, windows=(-1.42, -0.95, 1.40), butt=(-1.18, -0.70), skip=((-0.5, 1.1),), gaps=()),
    dict(name='wall1', yaw=-90, windows=(0.55, 0.95, 1.35), butt=(0.75, 1.15, 1.55), skip=((-1.4, 0.3),), gaps=((-1.34, 0.24),)),
    dict(name='wall2', yaw=180, windows=(), butt=(), skip=((-1.7, 1.7),), gaps=((-1.175, 1.8),)),
    dict(name='wall3', yaw=90, windows=(0.30, 0.75, 1.20), butt=(0.52, 0.98, 1.45), skip=((-1.45, -0.05),), gaps=((-1.25, -0.25),)),
]
# corner bastions: name, corner signs, height, yaw of its gargoyle (degrees) or None, yaws of the faces with a banner
BASTIONS = [
    ('bast0', (1, -1), 1.20, None, (0, -90)),
    ('bast1', (1, 1), 1.28, -75, (0,)),
    ('bast2', (-1, -1), 1.28, -15, (-90,)),
    ('bast3', (-1, 1), 1.62, -45, (180,)),
]
GARG_SCALE = 1.35
GATE_Y, PIL_DY, PIL_R, PIL_H = 0.30, 0.55, 0.22, 1.32      # gate in wall0: centre, pillar offset, half side, height
# chapels: facade at pos facing yaw, nave w wide and d deep behind it; wall and ridge heights; towers of half side th
# at the facade's corners (tfwd in front of it): heights of the shafts and the spire tips for the (-y, +y) tower
CHAPELS = [
    dict(name='A', pos=(-0.95, 0.55), yaw=0, w=1.25, d=1.51, wall=1.55, ridge=2.25, th=0.22, tfwd=0.06, shafts=(2.42, 2.58),
         tips=(3.45, 3.70), rose=0.29, sides=3, rear=3),
    dict(name='B', pos=(0.75, 1.45), yaw=-90, w=1.00, d=1.01, wall=1.20, ridge=1.75, th=0.19, tfwd=0.05, shafts=(1.75, 1.86),
         tips=(2.88, 3.05), rose=0.21, sides=1, rear=2),
    dict(name='C', pos=(-0.55, -(H - EDGE)), yaw=-90, w=0.95, d=1.00, wall=1.00, ridge=1.48, th=0.18, tfwd=0.0, shafts=(1.40, 1.50),
         tips=(2.48, 2.65), rose=0.20, sides=1, rear=2),
]
AISLE = ((-(H - EDGE), -1.70), (-1.42, -0.075), 1.00, 1.40)     # cathedral A's side aisle: corners, low and high eaves
CLOISTER = (-0.10, 1.70, 0.46)                               # in wall3's frame: from, to along the run, depth
CRY = (0.65, -0.05)                                          # the crystal's plinth
Z_CRY = 1.08                                                 # the crystal's girdle
BOWLS = [(0.00, 0.98), (1.52, 0.62)]
NTALON = 5

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

def lm(pos, yaw=0.0, z=0.0):
    """Local frame: origin at pos (x, y), turned by yaw degrees about Z, lifted to z."""
    return Matrix.Translation((pos[0], pos[1], z)) @ Rz(yaw * D)

TURNM = Rz(TURN)
WALLM = {w['name']: lm((0, 0), w['yaw']) for w in WALLS}

def bast_pos(sx, sy): return (sx * (H - BAST / 2), sy * (H - BAST / 2))
def chapel_m(c): return lm(c['pos'], c['yaw'])
def tower_c(c, s): return V((-c['th'] + c['tfwd'], s * (c['w'] / 2 + c['th'] - 0.05), 0))

# ------------------------------------------------------------------ bones (all vertical: scale y is height)
BANNERS, WINGS, GARGS = [], [], []      # (bone, sway axis), (bone, axis), bone: filled here, used by the clips

def vbone(name, m, p, parent):
    h = TURNM @ m @ V(p)
    bone(name, h, h + Z * 0.1, parent)

def banner_bone(name, m, p, parent):
    vbone(name, m, p, parent)
    BANNERS.append((name, (TURNM @ m).to_3x3() @ Y))

def make_bones():
    I = Matrix.Identity(4)
    bone('root', (0, 0, 0), (0, 0, 0.1), None)
    vbone('wwin', I, (0, 0, 0.4), 'root')
    vbone('wc0', I, (0, 0, 0.4), 'wwin'); vbone('wc1', I, (0, 0, 0.4), 'wwin')
    for w in WALLS:
        vbone(w['name'], WALLM[w['name']], (H - 0.2, 0, 0), 'root')
    for name, (sx, sy), h, gyaw, faces in BASTIONS:
        vbone(name, lm(bast_pos(sx, sy)), (0, 0, 0), 'root')
        for k, f in enumerate(faces):
            banner_bone('ban_%s_%d' % (name, k), lm(bast_pos(sx, sy), f), (BAST / 2, 0, h - 0.20), name)
        if gyaw is not None:
            g = 'g%d' % len(GARGS)
            m = lm(bast_pos(sx, sy), gyaw, h + 0.08) @ Matrix.Scale(GARG_SCALE, 4)
            vbone(g, m, (0, 0, -0.1), name)
            for s, n in ((1, 'wl'), (-1, 'wr')):
                vbone(g + n, m, (-0.03, s * 0.05, 0.24), g)
                WINGS.append((g + n, (TURNM @ m).to_3x3() @ X * s))
            GARGS.append(g)
    vbone('gate', I, (H - 0.2, GATE_Y, 0), 'root')
    vbone('skull', I, (H - 0.2, GATE_Y, WALL_H - 0.12), 'root')
    for i, s in enumerate((-1, 1)):
        vbone('stat%d' % i, I, (H - PIL_R, GATE_Y + s * PIL_DY, PIL_H - 0.08), 'gate')
        banner_bone('ban_pil%d' % i, I, (H, GATE_Y + s * PIL_DY, PIL_H - 0.30), 'gate')
    for c in CHAPELS:
        n, m = c['name'], chapel_m(c)
        vbone('ch' + n, m, (-c['d'] / 2, 0, 0), 'root')
        vbone('gl' + n, m, (-c['d'] / 2, 0, c['wall'] / 2), 'ch' + n)
        vbone('co' + n, m, (-c['d'] / 2, 0, c['wall'] / 2), 'gl' + n)
        for i, s in enumerate((-1, 1)):
            tc = tower_c(c, s)
            vbone('sp%s%d' % (n, i), m, tc + Z * (c['shafts'][i] - 0.12), 'ch' + n)
            vbone('tg%s%d' % (n, i), m, tc + Z * (c['shafts'][i] - 0.25), 'ch' + n)
    (ax0, ay0), (ax1, ay1), _, _ = AISLE
    vbone('aisle', I, ((ax0 + ax1) / 2, (ay0 + ay1) / 2, 0), 'root')
    vbone('clo', WALLM['wall3'], (H - 0.2, (CLOISTER[0] + CLOISTER[1]) / 2, 0), 'root')
    vbone('plinth', lm(CRY), (0, 0, 0), 'root')
    vbone('claw', lm(CRY), (0, 0, 0.12), 'plinth')
    vbone('crys', lm(CRY), (0, 0, Z_CRY), 'root')
    for i, p in enumerate(BOWLS):
        vbone('bowl%d' % i, lm(p), (0, 0, 0), 'root')
        vbone('fire%d' % i, lm(p), (0, 0, 0.36), 'bowl%d' % i)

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
    fan(b, [o + t * y + Z * z + n * 0.006 for y, z in parch(w, zt, z0, k)], o + Z * (z0 + 0.42 * (zt - z0)) + n * 0.006, G_DARK, G_MID, pane_bone, GLOW, n)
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

# ------------------------------------------------------------------ parts
def build_ground(b):
    """The foundation slab and the paved courtyard (reddish toward the crystal)."""
    block(b, (-H, -H, 0.0), (H, H, 0.02), 'root', STONE_D, cap=STONE_D)
    e, n = H - EDGE - 0.02, 8
    g = [-e + 2 * e * i / n for i in range(n + 1)]
    loft(b, [[V((x, y, 0.03)) for y in g] for x in g], lambda i, j, co: mix(PAVE, PAVE_R, 0.8 * ss(1.5, 0.3, hypot(co.x - CRY[0], co.y - CRY[1]))),
         'root', PAVEM, closed=False, out=Z)

def segments(lo, hi, gaps):
    """The stretches of lo..hi that no gap covers."""
    out, y = [], lo
    for a, c in sorted(gaps):
        if a > y:
            out.append((y, min(a, hi)))
        y = max(y, c)
    return out + ([(y, hi)] if y < hi else [])

def wall_run(b, w):
    """One curtain wall in its own frame (outward normal +x, along y): body, base course, bone band, merlons with
    spikes, buttresses and glowing windows."""
    bn, Lw = w['name'], L_WALL + 0.02
    x1 = H - EDGE
    x0 = x1 - WALL_T
    for ya, yb in segments(-Lw, Lw, w['gaps']):
        block(b, (x0, ya, 0.0), (x1, yb, WALL_H), bn)
        block(b, (x0 - 0.02, ya, 0.0), (H, yb, 0.10), bn, STONE_D)
        block(b, (x1 - 0.01, ya, 0.77), (x1 + 0.022, yb, 0.82), bn, BONE_D, TRIM, cap=BONE)
    k, y = 0, -L_WALL + 0.14
    while y < L_WALL - 0.05:
        if not any(a < y < c for a, c in w['skip']):
            block(b, (x1 - 0.11, y - 0.085, WALL_H), (x1, y + 0.085, WALL_H + 0.13), bn, stone(WALL_H, WALL_H + 0.3))
            if k % 2 == 0:
                spike(b, (x1 - 0.055, y, WALL_H + 0.13), 0.22, 0.036, bn)
            k += 1
        y += 0.31
    for y in w['butt']:
        stack(b, (x1 + 0.018, y), [(0.0, 0.02, 0.075), (0.50, 0.02, 0.075), (0.70, 0.004, 0.05)], bn, cap=None)
    for i, y in enumerate(w['windows']):
        pwindow(b, (x1, y, 0), Y, X, 0.07, 0.28, 0.64, 'wwin', 'wc%d' % (i % 2))

def build_walls(b):
    for w in WALLS:
        with moved(b, WALLM[w['name']]):
            wall_run(b, w)

def bastion(b, name, h, faces):
    """A square corner bastion centred on the origin: flared foot, corbelled top, corner merlons with bone spikes
    leaning outward, a pedestal, and banners on the given faces."""
    r = BAST / 2
    stack(b, (0, 0), [(0.0, r, r), (0.12, r, r), (0.17, r - EDGE, r - EDGE), (h - 0.16, r - EDGE, r - EDGE), (h - 0.11, r, r), (h, r, r)], name)
    for sx in (1, -1):
        for sy in (1, -1):
            c = (sx * (r - 0.09), sy * (r - 0.09))
            block(b, (c[0] - 0.09, c[1] - 0.09, h), (c[0] + 0.09, c[1] + 0.09, h + 0.11), name, stone(h, h + 0.3))
            spike(b, (c[0], c[1], h + 0.11), 0.30, 0.05, name, (sx * 0.05, sy * 0.05))
    block(b, (-0.2, -0.2, h), (0.2, 0.2, h + 0.08), name, STONE)
    for k, f in enumerate(faces):
        with moved(b, Rz(f * D)):
            banner(b, (r, 0, h - 0.20), 0.24, 0.62, 'ban_%s_%d' % (name, k))

def build_bastions(b):
    gi = 0
    for name, (sx, sy), h, gyaw, faces in BASTIONS:
        with moved(b, lm(bast_pos(sx, sy))):
            bastion(b, name, h, faces)
        if gyaw is not None:
            with moved(b, lm(bast_pos(sx, sy), gyaw, h + 0.08) @ Matrix.Scale(GARG_SCALE, 4)):
                gargoyle(b, 'g%d' % gi, 'g%dwl' % gi, 'g%dwr' % gi)
            gi += 1

def build_gate(b):
    """The gate in wall0: two pillars with banners and statues, a dark pointed gateway in a bone arch, and above it
    a giant skull under an arch of spine and ribs."""
    x1 = H - EDGE
    for i, s in enumerate((-1, 1)):
        c = (H - PIL_R, GATE_Y + s * PIL_DY)
        stack(b, c, [(0.0, PIL_R, PIL_R), (0.10, PIL_R, PIL_R), (0.14, PIL_R - 0.03, PIL_R - 0.03), (PIL_H - 0.12, PIL_R - 0.03, PIL_R - 0.03),
                     (PIL_H - 0.08, PIL_R, PIL_R), (PIL_H, PIL_R, PIL_R)], 'gate')
        banner(b, (H - 0.03, c[1], PIL_H - 0.30), 0.20, 0.55, 'ban_pil%d' % i)
        with moved(b, lm(c, 0.0, PIL_H)):
            statue(b, 'stat%d' % i, -s * 25)
    door = parch(0.27, 0.72, 0.03, 4)
    for x, n in ((x1 + 0.004, X), (x1 - WALL_T - 0.004, -X)):
        poly(b, [(x, GATE_Y + y, z) for y, z in door], [mix(IRON, G_DARK, 0.35 * ss(0.5, 0.05, z)) for _, z in door], 'gate', STONEM, n)
    arch_frame(b, (x1 + 0.012, GATE_Y, 0), Y, X, parch(0.30, 0.78, 0.03, 4), 0.028, 'gate')
    # the skull sits on the wall above the gateway
    c = V((x1 - 0.17, GATE_Y, WALL_H + 0.15))
    b.blob(c, X * 0.16, 0.135, 0.135, 'skull', lambda t, th, co: mix(BONE_D, BONE, ss(c.z - 0.1, c.z + 0.1, co.z)), up=Z, n=8, k=6, mat=TRIM)
    block(b, (c.x + 0.01, c.y - 0.075, c.z - 0.19), (c.x + 0.13, c.y + 0.075, c.z - 0.08), 'skull', BONE_D, TRIM, cap=None)
    for s in (1, -1):
        poly(b, [(c.x + 0.146, c.y + s * 0.055 + dy, c.z + 0.01 + dz) for dy, dz in ((0, -0.04), (0.04, 0), (0, 0.04), (-0.04, 0))], IRON, 'skull', TRIM, X)
    xs = x1 - 0.20
    arc = lambda u: V((xs, GATE_Y + 0.52 * cos(u), WALL_H + 0.02 + 0.50 * sin(u)))
    b.tube([arc(pi * i / 10) for i in range(11)], [(0.032, 0.032)] * 11, 'skull', BONE, n=5, up=X, mat=TRIM, capk=0.3)
    for i in range(1, 10):
        if i != 5:
            u = pi * i / 10
            p = arc(u)
            cone(b, [p + V((dx, 0, 0)) + V((0, -sin(u), cos(u))) * dt for dx, dt in ((0.03, -0.022), (0.03, 0.022), (-0.03, 0.022), (-0.03, -0.022))],
                 p + V((0.05, cos(u) * 0.17, sin(u) * 0.17)), 'skull', BONE_D, BONE, TRIM)

def chapel(b, c):
    """A chapel in its own frame (facade in the plane x = 0, facing +x; nave behind it): gabled nave, facade with a rose
    window, a door and two lancets, glowing windows in the sides and the rear, and a tower with a spire at each
    corner of the facade."""
    n, w, d, wh, rh, th = c['name'], c['w'], c['d'], c['wall'], c['ridge'], c['th']
    body, gl, co = 'ch' + n, 'gl' + n, 'co' + n
    stack(b, (-d / 2, 0), [(0.0, d / 2, w / 2), (0.10, d / 2, w / 2), (0.14, d / 2 - 0.02, w / 2 - 0.02), (wh, d / 2 - 0.02, w / 2 - 0.02)], body, cap=None)
    for s in (1, -1):                                         # the roof
        poly(b, [(-d, s * (w / 2 + 0.02), wh - 0.02), (0, s * (w / 2 + 0.02), wh - 0.02), (0, 0, rh), (-d, 0, rh)], [ROOF, ROOF, ROOF_L, ROOF_L], body, STONEM, (0, s, 1))
    poly(b, [(-d + 0.02, -w / 2, wh), (-d + 0.02, w / 2, wh), (-d + 0.02, 0, rh)], [STONE, STONE, STONE_L], body, STONEM, -X)
    poly(b, [(-0.02, -w / 2, wh), (-0.02, w / 2, wh), (-0.02, 0, rh + 0.10)], [STONE, STONE, STONE_L], body, STONEM, X)
    for s in (1, -1):                                         # bone coping on the facade's gable, a finial, ridge spikes
        b.tube([(-0.02, s * w / 2, wh), (-0.02, 0, rh + 0.10)], [(0.024, 0.024)] * 2, body, BONE, n=4, up=X, mat=TRIM, capk=0.3)
    spike(b, (-0.02, 0, rh + 0.08), 0.22, 0.035, body)
    for i in range(1, int(d / 0.3)):
        spike(b, (-0.3 * i - 0.05, 0, rh - 0.01), 0.12, 0.024, body)
    # the facade
    zr = wh * 0.60 + 0.05
    rose(b, (-0.02, 0, zr), Y, X, c['rose'], gl, co, body)
    door = parch(0.10, 0.40, 0.03, 3)
    poly(b, [(-0.014, y, z) for y, z in door], IRON, body, STONEM, X)
    arch_frame(b, (-0.008, 0, 0), Y, X, parch(0.115, 0.43, 0.03, 3), 0.02, body)
    for s in (1, -1):                                         # the porch's gable
        b.tube([(0.0, s * 0.17, 0.36), (0.0, 0, 0.58)], [(0.016, 0.016)] * 2, body, BONE, n=4, up=X, mat=TRIM, capk=0.3)
    yl = (c['rose'] + (w / 2 - th + 0.05 + c['tfwd'] * 0)) / 2 + 0.03
    if w / 2 - 0.05 - c['rose'] > 0.14:
        for s in (1, -1):
            pwindow(b, (-0.02, s * yl, 0), Y, X, 0.045, zr - 0.20, zr + 0.22, gl, co, body, k=2)
    # windows in the sides and the rear
    for i in range(c['sides']):
        x = -2 * th - 0.12 - (d - 2 * th - 0.24) * (i + 0.5) / c['sides'] if c['sides'] > 1 else -(d + 2 * th) / 2
        for s in (1, -1):
            pwindow(b, (x, s * (w / 2 - 0.02), 0), X, Y * s, 0.065, wh * 0.38, wh * 0.86, gl, co, body)
    for i in range(c['rear']):
        y = (w - 0.3) * ((i + 0.5) / c['rear'] - 0.5)
        pwindow(b, (-d + 0.02, y, 0), Y, -X, 0.065, wh * 0.36, wh * 0.84, gl, co, body)
    for i, s in enumerate((-1, 1)):
        tc = tower_c(c, s)
        tower(b, (tc.x, tc.y), th, wh, c['shafts'][i], c['tips'][i], body, 'sp%s%d' % (n, i), 'tg%s%d' % (n, i))

def build_chapels(b):
    for c in CHAPELS:
        with moved(b, chapel_m(c)):
            chapel(b, c)

def build_aisle(b):
    """The low side aisle of cathedral A: a lean-to roof against the nave, buttresses with pinnacles on the outer
    wall, windows outward and toward the courtyard (they light with the cathedral's)."""
    (x0, y0), (x1, y1), zl, zh = AISLE
    block(b, (x0, y0, 0.0), (x1, y1, zl), 'aisle', cap=None)
    block(b, (-H, y0, 0.0), (x1 + 0.02, y1, 0.10), 'aisle', STONE_D)
    poly(b, [(x0 - 0.02, y0 - 0.02, zl), (x1 + 0.02, y0 - 0.02, zl), (x1 + 0.02, y1, zh), (x0 - 0.02, y1, zh)], [ROOF, ROOF, ROOF_L, ROOF_L], 'aisle', STONEM, (0, -1, 1))
    for x, n in ((x0, -X), (x1, X)):
        poly(b, [(x, y0, zl), (x, y1, zl), (x, y1, zh)], [STONE, STONE, STONE_L], 'aisle', STONEM, n)
    k = 3
    for i in range(k + 1):
        y = y0 + 0.08 + (y1 - y0 - 0.16) * i / k
        stack(b, (x0 - 0.018, y), [(0.0, 0.02, 0.07), (zl + 0.12, 0.02, 0.07)], 'aisle', cap=STONE)
        spike(b, (x0 - 0.0, y, zl + 0.12), 0.24, 0.04, 'aisle')
        if i < k:
            ym = y + (y1 - y0 - 0.16) / k / 2
            pwindow(b, (x0, ym, 0), Y, -X, 0.065, 0.36, 0.84, 'glA', 'coA', 'aisle')
            pwindow(b, (x1, ym, 0), Y, X, 0.065, 0.36, 0.84, 'glA', 'coA', 'aisle')
    pwindow(b, ((x0 + x1) / 2 - 0.25, y0, 0), X, -Y, 0.065, 0.36, 0.84, 'glA', 'coA', 'aisle')
    pwindow(b, ((x0 + x1) / 2 + 0.25, y0, 0), X, -Y, 0.065, 0.36, 0.84, 'glA', 'coA', 'aisle')

def build_cloister(b):
    """The arcaded cloister along the inside of wall3 (in that wall's frame): a lean-to roof on a beam and columns."""
    y0, y1, dep = CLOISTER
    xw = H - EDGE - WALL_T
    xf = xw - dep
    poly(b, [(xw, y0, 0.86), (xw, y1, 0.86), (xf - 0.03, y1, 0.70), (xf - 0.03, y0, 0.70)], [ROOF_L, ROOF_L, ROOF, ROOF], 'clo', STONEM, (-1, 0, 2))
    block(b, (xf, y0, 0.52), (xf + 0.07, y1, 0.70), 'clo', STONE)
    block(b, (xf - 0.01, y0, 0.50), (xf + 0.08, y1, 0.535), 'clo', BONE_D, TRIM, cap=BONE)
    k = 5
    for i in range(k + 1):
        y = y0 + 0.05 + (y1 - y0 - 0.1) * i / k
        stack(b, (xf + 0.035, y), [(0.0, 0.05, 0.05), (0.06, 0.05, 0.05), (0.08, 0.035, 0.035), (0.52, 0.035, 0.035)], 'clo',
              lambda i_, j, co: mix(STONE, STONE_L, ss(0.0, 0.5, co.z)), cap=None)

def facet(b, pts, centre, bone_, seed):
    """One flat crystal facet, toned by how it faces the light, brighter toward the crystal's girdle."""
    pts = [V(p) for p in pts]
    c = sum(pts, V((0, 0, 0))) / len(pts)
    n = newell(pts).normalized()
    n = n if n.dot(c - centre) > 0 else -n
    k = max(0.0, min(1.0, 0.45 + 0.55 * n.dot(LIGHT) + 0.3 * (hsh(seed, 7) - 0.5)))
    tone = mix(mix(C_DEEP, C_MID, min(1.0, k / 0.5)), C_BRIGHT, max(0.0, (k - 0.5) / 0.5))
    poly(b, pts, [mix(tone, C_CORE, 0.3 * ss(0.30, 0.0, abs(p.z - centre.z))) for p in pts], bone_, CRYSTAL, c - centre)

def build_crystal(b):
    """The stepped octagonal plinth, the claw of bone talons, and the floating crystal (all round the origin)."""
    step = lambda t, th, co: mix(STONE_D, STONE_L, 0.3 + 0.5 * ss(0.0, 0.5, co.z))
    for r, z0, z1 in ((0.72, 0.03, 0.09), (0.57, 0.09, 0.15), (0.42, 0.15, 0.21)):
        lathe(b, [(0.012, z0), (r, z0), (r, z1), (0.012, z1)], 'plinth', step, n=8, sides=8, a0=pi / 8)
    lathe(b, [(0.012, 0.21), (0.22, 0.21), (0.17, 0.30), (0.17, 0.46), (0.24, 0.52), (0.012, 0.52)], 'plinth', step, n=8, sides=8, a0=pi / 8)
    lathe(b, [(0.012, 0.52), (0.15, 0.52), (0.12, 0.545), (0.012, 0.545)], 'plinth', lambda t, th, co: mix(G_DARK, G_CORE, ss(0.15, 0.0, hypot(co.x, co.y))),
          n=8, sides=8, a0=pi / 8, mat=GLOW)
    for i in range(NTALON):                                   # big talons round the crystal, small red-tipped ones between
        a = 2 * pi * (i + 0.5) / NTALON
        b.tube([P(0.36, a, 0.16), P(0.56, a, 0.42), P(0.52, a, 0.78), P(0.33, a, 1.06)], [(0.075, 0.06), (0.06, 0.05), (0.04, 0.035), (0.006, 0.006)],
               'claw', lambda t, th, co: mix(BONE_D, BONE, ss(0.1, 0.7, t)), n=5, k=7, up=P(1, a, 0), mat=TRIM, capk=0.5)
        a2 = 2 * pi * i / NTALON
        b.tube([P(0.50, a2, 0.10), P(0.66, a2, 0.24), P(0.62, a2, 0.44)], [(0.05, 0.04), (0.035, 0.03), (0.005, 0.005)],
               'claw', lambda t, th, co: mix(BONE, G_MID, ss(0.55, 0.95, t)), n=5, k=5, up=P(1, a2, 0), mat=TRIM, capk=0.5)
    N, c = 6, V((0, 0, Z_CRY))
    lo = [P(0.20, 2 * pi * i / N, Z_CRY - 0.14) for i in range(N)]
    hi = [P(0.235, 2 * pi * (i + 0.5) / N, Z_CRY + 0.12) for i in range(N)]
    top, bot = V((0, 0, Z_CRY + 0.46)), V((0, 0, Z_CRY - 0.44))
    for i in range(N):
        j = (i + 1) % N
        facet(b, [lo[i], lo[j], bot], c, 'crys', 10 + i)
        facet(b, [lo[i], lo[j], hi[i]], c, 'crys', 30 + i)
        facet(b, [hi[i], lo[j], hi[j]], c, 'crys', 50 + i)
        facet(b, [hi[i], hi[j], top], c, 'crys', 70 + i)

def fire_bowl(b, i):
    """A fire bowl on a stand with a flame (round the origin)."""
    bn = 'bowl%d' % i
    stack(b, (0, 0), [(0.03, 0.07, 0.07), (0.06, 0.03, 0.03), (0.27, 0.025, 0.025)], bn, lambda i_, j, co: STONE_D, cap=None)
    lathe(b, [(0.012, 0.27), (0.06, 0.27), (0.13, 0.34), (0.13, 0.36), (0.012, 0.36)], bn, lambda t, th, co: mix(STONE_D, STONE_L, ss(0.27, 0.36, co.z)), n=6, sides=6)
    cone(b, [P(0.10, 2 * pi * k / 5 + i, 0.362) for k in range(5)], (0.01, 0.0, 0.62), 'fire%d' % i, G_CORE, G_MID, FLAME)
    cone(b, [P(0.055, 2 * pi * k / 4 + 1 + i, 0.364) + V((-0.03, 0.02, 0)) for k in range(4)], (-0.045, 0.03, 0.52), 'fire%d' % i, C_CORE, G_MID, FLAME)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                          # the one turn; nothing leaves the footprint or the ground
        co = TURNM @ V(co)
        return vert(V((max(-H, min(H, co.x)), max(-H, min(H, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = turned
    build_ground(b)
    build_walls(b)
    build_bastions(b)
    build_gate(b)
    build_chapels(b)
    build_aisle(b)
    with moved(b, WALLM['wall3']):
        build_cloister(b)
    with moved(b, lm(CRY)):
        build_crystal(b)
    for i, p in enumerate(BOWLS):
        with moved(b, lm(p)):
            fire_bowl(b, i)
    b.vert = vert

# ------------------------------------------------------------------ clips
WALLN = [w['name'] for w in WALLS]
BASTN = [x[0] for x in BASTIONS]
CHN = [c['name'] for c in CHAPELS]
SPIREN = ['sp%s%d' % (n, i) for n in CHN for i in range(2)]
TGN = ['tg%s%d' % (n, i) for n in CHN for i in range(2)]
BANN = [n for n, _ in BANNERS]
WINGN = [n for n, _ in WINGS]
FIREN = ['fire%d' % i for i in range(len(BOWLS))]
BOWLN = ['bowl%d' % i for i in range(len(BOWLS))]
MOVED = ['crys', 'stat0', 'stat1'] + GARGS + BANN + WINGN
SCALED = (MOVED + WALLN + BASTN + SPIREN + TGN + FIREN + BOWLN + ['ch' + n for n in CHN] + ['gl' + n for n in CHN] + ['co' + n for n in CHN]
          + ['wwin', 'wc0', 'wc1', 'gate', 'skull', 'aisle', 'clo', 'plinth', 'claw'])
OFF = (0.004, 0.004, 0.004)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def dim(k, x):
    """Horizontal scale that pulls a window core behind its pane while x > 0."""
    c = 1 - k * ss(0.0, 0.5, x)
    return (c, 1.0, c)

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crys'] = (Rz(8 * D * sin(w)), (0, 0, 0.04 * sin(w)))
    sc['crys'] = (1 + 0.04 * sin(2 * w + 0.5), 1 - 0.03 * sin(2 * w + 0.5), 1 + 0.04 * sin(2 * w + 0.5))
    for i, n in enumerate(FIREN):
        a = 1 + 0.10 * sin(3 * w + 2.0 * i) + 0.05 * sin(5 * w + i)
        sc[n] = (a, 1 + 0.22 * sin(2 * w + 1.3 * i) + 0.12 * sin(5 * w + 2.0 + i), a)
        fk[n] = (Rz(0.5 * sin(w + i)),) if n in fk else None
    for n in FIREN:
        fk.pop(n, None)
    for i, (n, ax) in enumerate(BANNERS):
        fk[n] = (Matrix.Rotation((3.5 * sin(w + 1.7 * i) + 1.2 * sin(2 * w + i)) * D, 4, ax), (0, 0, 0))
    for i, (n, ax) in enumerate(WINGS):                       # the first gargoyle shifts its wings, the others barely
        amp = 7.0 if i < 2 else 1.5
        fk[n] = (Matrix.Rotation(amp * D * sin(w + 0.4 * (i // 2)), 4, ax), (0, 0, 0))
    sc['wc0'] = dim(0.005, sin(2 * w) - 0.55)
    sc['wc1'] = dim(0.005, sin(2 * w + 2.4) - 0.55)
    for i, n in enumerate(CHN):
        sc['co' + n] = dim(0.03, sin(2 * w + 1.0 + 2.1 * i) - 0.6)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def courses(f, t0, t1, n=5):
    """Height of a wall that rises course by course between frames t0 and t1."""
    k = max(0.0, min(1.0, (f - t0) / (t1 - t0))) * n
    return max(0.02, (floor(k) + ss(0.0, 0.6, k - floor(k))) / n) if k < n else 1.0

def up(f, t0, dur):
    """A part that stands up out of the ground: hidden before t0, then growing in height."""
    return OFF if f < t0 else (1.0, grow(f, t0, dur), 1.0)

def light(f, t0, k=0.9):
    """Window panes that slide out of the wall at t0."""
    c = curve([(t0, k, 's'), (t0 + 5, 1.0, 's')], f)
    return OFF if f < t0 else (c, 1.0, c)

def settle(f, t0, fk, sc, n, drop=0.35):
    """A statue or gargoyle that appears above its seat at t0 and settles onto it."""
    sc[n] = OFF if f < t0 else uni(grow(f, t0, 5, 0.3))
    fk[n] = (I4, (0, 0, drop * (1 - curve([(t0, 0.0, 's'), (t0 + 8, 1.0, 'o')], f))))

def construct(f):
    fk, sc = rest()
    for i, n in enumerate(WALLN):                             # walls rise course by course
        sc[n] = (1.0, courses(f, 2 * i, 14 + 2 * i), 1.0)
    for i, n in enumerate(BASTN):
        sc[n] = up(f, 8 + 2 * i, 10)
    sc['gate'] = up(f, 14, 10)
    for i, n in enumerate(CHN):                               # chapels, then aisle and cloister
        sc['ch' + n] = up(f, 14 + 4 * i, 12)
    sc['aisle'] = up(f, 20, 9)
    sc['clo'] = up(f, 24, 8)
    for i, n in enumerate(SPIREN):                            # spires shoot up
        sc[n] = up(f, 30 + 2.4 * i, 8)
    for i, n in enumerate(GARGS):                             # gargoyles and statues settle
        settle(f, 42 + 3 * i, fk, sc, n)
    for i in range(2):
        settle(f, 46 + 3 * i, fk, sc, 'stat%d' % i, 0.25)
    sc['skull'] = OFF if f < 44 else uni(grow(f, 44, 7))
    for i, n in enumerate(BANN):                              # banners unroll
        sc[n] = up(f, 44 + 1.5 * i, 6)
    sc['wwin'] = light(f, 50)                                 # windows light
    for i, n in enumerate(CHN):
        sc['gl' + n] = light(f, 52 + 2 * i, 0.85)
    for i, n in enumerate(TGN):
        sc[n] = light(f, 54 + i, 0.6)
    sc['plinth'] = up(f, 40, 8)
    sc['claw'] = OFF if f < 48 else uni(grow(f, 48, 9))
    for i, n in enumerate(BOWLN):
        sc[n] = up(f, 50 + 3 * i, 6)
        sc[FIREN[i]] = OFF if f < 62 + 2 * i else uni(grow(f, 62 + 2 * i, 5))
    sc['crys'] = OFF if f < 58 else uni(curve([(58, 0.05, 's'), (67, 1.08, 'o'), (70, 1.0, 's')], f))     # the crystal rises last
    fk['crys'] = (Rz(curve([(58, -2.0, 's'), (70, 0.0, 'o')], f)), (0, 0, -0.5 * (1 - curve([(58, 0.0, 's'), (68, 1.0, 'o')], f))))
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
        'The red windows, rose windows, the red crystal and the flames glow exactly as rendered: keep their shapes and paint nothing over them. '
        'Keep every wall, tower, spire, spike, statue and gargoyle exactly where the render shows it and add no parts, no extra towers, no ground.')
TOP_NOTE = NOTE + ' The open square in the middle is a courtyard paved with large worn dark flagstones, reddish near the crystal.'

UNIT = dict(
    slug='crypt_citadel',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/crypt_citadel_idle.png',
    describe='a gothic vampire citadel: a square crenellated curtain wall of near-black stone blocks with bone spikes and a band of small skulls along the top, square corner bastions with dark red banners and crouching winged stone gargoyles, a gate with an iron portcullis in a bone arch under a giant skull and ribcage between two pillars that carry robed winged statues; inside, three black gothic chapels with slate roofs, paired thin pointed black spires with bone pinnacles, pointed windows and round rose windows glowing red, and an arcaded cloister; in the middle an open paved courtyard with a large glowing red crystal held in a claw of bone talons on a stepped plinth, and two fire bowls',
    paint_style='hand-painted dark gothic fantasy architecture: near-black charcoal stone blocks with fine mortar joints and thin lighter grey worn edges, black slate roof tiles, bone-coloured ivory trim, spikes, window frames and skulls with brown shading, dark red cloth banners with a black emblem, dark grey stone statues, glowing red stained-glass windows with black tracery. Very dark overall with strong contrast between black stone, ivory bone and glowing red. Matte stone, nothing metallic or shiny, no snow, no moss, no pale grey walls.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
