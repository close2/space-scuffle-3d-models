"""Abomination Vault (Nocturne Coven, footprint 3 x 3 cells = 3 x 3 m): a square castle of near-black stone blocks.
Four square corner towers (sloped feet with iron-edged buttress fins and bone spikes, an iron-banded corbelled cornice,
battlements) joined by lower crenellated curtain walls with a walkway and iron spikes. In the middle a taller square
keep with battlements, an iron grate in its roof and four corner turrets wrapped in bone rib bands, each carrying a
gargoyle. The front wall (+X) is set back: a round-arched gate closed by an iron portcullis in front of a red-lit tunnel,
a rune shield above, a chain across, and two huge ivory tusks on stone feet that curve in toward each other.
Run: ../../kit/unit.sh buildings/abomination_vault stills clip=Idle clip=Construct

Local axes: gate wall +x; the kit's game camera sees the gate front at the lower right and the -y wall at the lower left,
as drawn. Every face is built in a frame whose +x is its outward normal (`moved`). The walls are dark boxes (the joints)
carrying individually coloured block quads 5 mm proud, so faces that no paint view sees still read as masonry.
No weapon, so no fx_muzzle. Glow materials are constant: windows and runes light by sliding out of the wall, the gate
light grows out of the depth of the tunnel. Idle: the gate light pulses, banners stir, the chain sways, two gargoyles
shift their wings. Construct: feet, walls and towers in courses, battlements, keep, turrets, gate and portcullis, tusks
rising from their feet, gargoyles, banners, chain; windows, runes and the gate light last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, degrees

# ------------------------------------------------------------------ colours and materials
ST = L(0.145, 0.145, 0.16); ST_D = L(0.075, 0.075, 0.09); ST_L = L(0.25, 0.25, 0.275); JOINT = L(0.03, 0.03, 0.035)
PAVE = L(0.13, 0.125, 0.135); PAVE_D = L(0.07, 0.07, 0.08)
GARG = L(0.37, 0.37, 0.40); GARG_D = L(0.15, 0.15, 0.17); MEMB = L(0.25, 0.24, 0.26); MEMB_D = L(0.11, 0.10, 0.11)
BONE = L(0.86, 0.80, 0.62); BONE_D = L(0.56, 0.47, 0.33); BONE_L = L(0.94, 0.90, 0.77)
IRON = L(0.10, 0.095, 0.10); IRON_L = L(0.27, 0.25, 0.25); RUST = L(0.21, 0.13, 0.11)
CLOTH = L(0.50, 0.06, 0.07); CLOTH_D = L(0.22, 0.025, 0.035)
BLACK = L(0.02, 0.02, 0.025)
G_DARK = L(0.38, 0.02, 0.02); G_RED = L(0.92, 0.08, 0.05); G_HOT = L(1.0, 0.32, 0.18); G_CORE = L(1.0, 0.62, 0.42)
STONEM, BONEM, IRONM, CLOTHM, GLOWM, DARKM, IRONNP = range(7)
MATS = [
    dict(name='Stone', rough=0.9, coat=0.0),
    dict(name='Bone', rough=0.6, coat=0.05),
    dict(name='Iron', rough=0.6, coat=0.0, metallic=0.4),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glow', emit=0.5, rough=0.4, coat=0.0, paint=False),       # windows, runes, tunnel: tones from vertex colours
    dict(name='Dark', rough=0.95, coat=0.0, paint=False),                # slab, paving, tunnel lining, backings of glowing parts
    dict(name='IronBare', rough=0.55, coat=0.0, metallic=0.5, paint=False),   # portcullis, grate, chain: too thin to paint
]
TOPM = STONEM                      # walkways, tower floors and the keep's roof (DARKM leaves them unpainted)
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

# ------------------------------------------------------------------ layout (metres)
H = 1.5                            # half footprint
Z_SLAB = 0.04
Z_PAVE = 0.02                      # top of the square paving slab that is not turned (the castle's own floor lies above it)
TC, TS, TF, TT = 1.09, 0.34, 0.41, 0.40   # towers: centre offset, half side of the shaft, of the foot, of the top
T_FL, T_TOP = 1.14, 1.27           # tower floor, top of the merlons
WT, WALL_Z, W_TOP = 0.30, 0.80, 0.92      # curtain walls: thickness, walkway, top of the merlons
WALLS = [('wall0', 0, 1.20), ('wall1', -90, 1.38), ('wall2', 180, 1.38), ('wall3', 90, 1.38)]   # name, yaw, outer face
WL = TC - TS + 0.02                # a wall run reaches from -WL to WL
TOWERS = [(1, -1), (1, 1), (-1, -1), (-1, 1)]       # 0 near (as the game camera sees it), 1 right, 2 left, 3 rear
KC = (-0.12, 0.0); KH = 0.50; K_FL, K_TOP = 1.55, 1.66; KB = K_FL - 0.115    # keep: centre, half side, roof, top of the merlons
TUR, TUR_Z = 0.115, 1.70           # corner turrets: half side of the shaft, top
GW, GS = 0.32, 0.30                # gate: half width, height of the arch's springing
G_BACK = 0.905                     # back of the tunnel
PORT_X = 1.165
TUSK_X, TUSK_Y = 1.31, 0.585
TUR_YAW = [-50, 10, -120, -70]     # where the turret gargoyles look (degrees), turrets in the order of TOWERS
FLANK = [(0, -90), (1, 90), (2, 180)]      # gargoyles perched on the towers' flanks: (tower, yaw of the face)
LEDGE = 0.25                       # how far their ledge stands out of the tower face
GS_T, GS_F = 0.70, 0.74            # gargoyle sizes: turrets, flanks
# banners: (frame position, yaw, x of the face, y along it, top, width, length)
BANS = [((TC, -TC), 0, TS, -0.13, 0.955, 0.20, 0.44), ((TC, TC), 0, TS, 0.13, 0.955, 0.20, 0.44),
        ((-TC, TC), 180, TS, 0.0, 0.955, 0.20, 0.44)] + \
       [(KC, yaw, KH, 0.0, KB - 0.02, 0.20, 0.50) for yaw in (0, -90, 180, 90)]

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

def lm(pos, yaw=0.0, z=0.0):
    """Local frame: origin at pos (x, y), turned by yaw degrees about Z, lifted to z."""
    return Matrix.Translation((pos[0], pos[1], z)) @ Rz(yaw * D)

def tpos(i): return (TOWERS[i][0] * TC, TOWERS[i][1] * TC)
def outer(i): return (0 if TOWERS[i][0] > 0 else 180, 90 if TOWERS[i][1] > 0 else -90)      # yaws of a tower's outer faces
def turpos(i): return (KC[0] + TOWERS[i][0] * KH, KC[1] + TOWERS[i][1] * KH)

# ------------------------------------------------------------------ bones (all vertical: scale y is height)
BANNERS, WINGS = [], []            # (bone, sway axis), (bone, axis): filled here, used by the clips

def vbone(name, p, parent='root'):
    bone(name, V(p), V(p) + Z * 0.1, parent)

def make_bones():
    bone('root', (0, 0, 0), (0, 0, 0.1), None)
    vbone('slab', (0, 0, 0))                               # the footprint's paving: it stays square when the castle is turned
    for i in range(4):
        x, y = tpos(i)
        vbone('tf%d' % i, (x, y, 0)); vbone('tw%d' % i, (x, y, 0)); vbone('tt%d' % i, (x, y, 0.96)); vbone('ts%d' % i, (x, y, 0.10))
        name, yaw, xo = WALLS[i]
        p = lm((0, 0), yaw) @ V((xo - WT / 2, 0, 0))
        vbone(name, p); vbone('wm%d' % i, (p.x, p.y, WALL_Z - 0.06))
        tx, ty = turpos(i)
        vbone('tur%d' % i, (tx, ty, 0)); vbone('ribs%d' % i, (tx, ty, 1.0))
        g = 'g%d' % i
        m = lm((tx, ty), TUR_YAW[i], TUR_Z) @ Matrix.Scale(GS_T, 4)
        vbone(g, (tx, ty, TUR_Z - 0.04))
        for s, n in ((1, 'wl'), (-1, 'wr')):
            vbone(g + n, m @ V((-0.05, s * 0.06, 0.30)), g)
            WINGS.append((g + n, m.to_3x3() @ X * (s / GS_T)))
    for k, (ti, yaw) in enumerate(FLANK):
        vbone('fg%d' % k, lm(tpos(ti), yaw) @ V((TS - 0.05, 0, 0.70)))
    vbone('keep', (KC[0], KC[1], 0)); vbone('ktop', (KC[0], KC[1], 1.22))
    vbone('gate', (1.05, 0, 0)); vbone('port', (PORT_X, 0, GS + GW)); vbone('shield', (1.15, 0, 0.88))
    vbone('glow', (G_BACK + 0.02, 0, 0.25)); vbone('core', (G_BACK + 0.02, 0, 0.24))
    for i, s in enumerate((-1, 1)):
        vbone('foot%d' % i, (TUSK_X, s * TUSK_Y, 0)); vbone('tusk%d' % i, (TUSK_X, s * TUSK_Y, 0.10))
    for i, (pos, yaw, xf, yc, zt, w, h) in enumerate(BANS):
        m = lm(pos, yaw)
        vbone('ban%d' % i, m @ V((xf + 0.014, yc, zt + 0.012)))
        BANNERS.append(('ban%d' % i, m.to_3x3() @ Y))
    vbone('chain', (1.275, 0, 0.80))
    for n in ('win_t', 'win_w', 'rune'):                   # panes slide out of the walls round the building's axis
        vbone(n, (0, 0, 0.02))
    vbone('win_k', (KC[0], KC[1], 0.02)); vbone('rune_k', (KC[0], KC[1], 0.02))

make_bones()

# ------------------------------------------------------------------ mesh helpers
KEEP = []                              # (face, normal) of faces whose winding the kit's normal recalculation must not flip

def keep1(f):
    f.smooth = False
    f.normal_update()
    KEEP.append((f, f.normal.copy()))

def keep(b):
    """Registers the faces of the last part: their winding as built is right."""
    for f in b.charts[-1][2]:
        keep1(f)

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

def stone(z0, z1, lo=ST_D, hi=ST):
    """Stone that is darker low down, slightly uneven."""
    return lambda i, j, co: mix(mix(lo, hi, ss(z0, z1, co.z)), ST_L, 0.22 * hsh(co.x * 7.1, co.y * 5.3, co.z * 3.7))

def stack(b, c, secs, bone_, color=None, mat=STONEM, cap=ST_L):
    """A flat-shaded solid of rectangular sections [(z, half x, half y), ...] centred on c = (x, y), with a top face
    of colour `cap` (None: open)."""
    color = color or stone(secs[0][0], secs[-1][0])
    loft(b, [rect(c, hx, hy, z) for z, hx, hy in secs], color, bone_, mat)
    if cap is not None:
        z, hx, hy = secs[-1]
        poly(b, rect(c, hx, hy, z), cap, bone_, mat, Z)

def block(b, lo, hi, bone_, color=None, mat=STONEM, cap=ST_L):
    """An axis-aligned box between two corners."""
    c = ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2)
    hx, hy = abs(hi[0] - lo[0]) / 2, abs(hi[1] - lo[1]) / 2
    stack(b, c, [(lo[2], hx, hy), (hi[2], hx, hy)], bone_, color, mat, cap)

def courses(b, o, t, u, n, a0, a1, v0, v1, rows, bw, bone_, mat=STONEM, skip=None, lo=ST_D, hi=ST, d=0.005, g=0.005):
    """Courses of stone blocks as separately coloured quads d proud of the plane through o with the directions t (along a
    course) and u (across the courses) and the normal n: from a0 to a1 and v0 to v1, `rows` courses of blocks about bw long
    in running bond, each darker at its foot. skip(a, v) leaves a block out. One atlas chart."""
    o, t, u, n = V(o), V(t), V(u), V(n)
    flip = t.cross(u).dot(n) < 0
    b.charts.append([a1 - a0 + 1e-3, v1 - v0 + 1e-3, []])
    hh = (v1 - v0) / rows
    for i in range(rows):
        vb, vt = v0 + i * hh, v0 + (i + 1) * hh
        cuts = [a0]
        x = a0 + bw * ((0.42 + 0.16 * hsh(i, a0, v0)) if i % 2 else (0.92 + 0.16 * hsh(i, a0, v1)))
        while x < a1 - 0.07:
            cuts.append(x)
            x += bw * (0.86 + 0.28 * hsh(i, x, v0))
        cuts.append(a1)
        for c0, c1 in zip(cuts, cuts[1:]):
            if skip and skip((c0 + c1) / 2, (vb + vt) / 2):
                continue
            c = mix(mix(lo, hi, 0.25 + 0.75 * hsh(c0 * 3.1, vb * 7.7, a0 + v0)), ST_L, 0.25 * hsh(c0, vb, 5.0))
            q = [(c0 + g, vb + g, 0.62), (c1 - g, vb + g, 0.62), (c1 - g, vt - g, 1.15), (c0 + g, vt - g, 1.15)]
            q = q[::-1] if flip else q
            vs = [b.vert(o + t * a + u * v + n * d, tuple(min(1.0, x_ * s) for x_ in c), bone_, 0.0) for a, v, s in q]
            uv = [(a - a0, v - v0) for a, v, _ in q]
            b.face(vs, uv, mat, uv)
            keep1(b.charts[-1][2][-1])

def spike(b, p, tip, r, bone_, c0=BONE_D, c1=BONE, mat=BONEM, n=6):
    """A round pointed spike from p to tip, bulging a little."""
    p, tip = V(p), V(tip)
    b.tube([p, p.lerp(tip, 0.45), tip], [r, r * 0.72, r * 0.04], bone_, lambda t, th, co: mix(c0, c1, ss(0.0, 0.7, t)), n=n, mat=mat, caps=(False, True), capk=0.5)

def parch(w, zt, z0, k=2):
    """A pointed arch in (y, z): up the side at +w from z0, two arcs that meet in a point at zt, down the side at -w."""
    zs = zt - 1.45 * w
    right = [(-w + 2 * w * cos(60 * D * i / k), zs + (zt - zs) * sin(60 * D * i / k) / sin(60 * D)) for i in range(k + 1)]
    return [(w, z0)] + right + [(-y, z) for y, z in reversed(right[:-1])] + [(-w, z0)]

def rarch(w, zs, z0, k=10):
    """A round arch in (y, z): up the side at +w from z0 to the springing zs, a half circle, down the side at -w."""
    return [(w, z0)] + [(w * cos(pi * i / k), zs + w * sin(pi * i / k)) for i in range(k + 1)] + [(-w, z0)]

def lancet(b, xf, yc, w, z0, zt, pane_bone, wall_bone):
    """A pointed window on the face x = xf (local frame, outward +x): a dark unpainted backing, a glowing pane 16 mm proud
    of the wall (dark rim, bright middle) and a light stone frame."""
    back = parch(w + 0.014, zt + 0.02, z0 - 0.012)
    poly(b, [(xf + 0.009, yc + y, z) for y, z in back], BLACK, wall_bone, DARKM, X)
    fan(b, [(xf + 0.016, yc + y, z) for y, z in parch(w, zt, z0)], (xf + 0.016, yc, z0 + 0.42 * (zt - z0)), G_DARK, mix(G_RED, G_HOT, 0.35), pane_bone, GLOWM, X)
    b.tube([(xf + 0.012, yc + y, z) for y, z in parch(w + 0.016, zt + 0.024, z0 - 0.012)], [(0.013, 0.013)] * 7, wall_bone,
           lambda t, th, co: mix(ST, ST_L, 0.6), n=4, up=X, mat=STONEM, capk=0.05)

def stroke(b, x, p, q, w, bone_, c0=G_RED, c1=G_HOT):
    """A glowing bar in the plane x (local frame) from p to q, both (y, z)."""
    p, q = V((x, p[0], p[1])), V((x, q[0], q[1]))
    s = (q - p).normalized().cross(X) * (w / 2)
    poly(b, [p - s, q - s, q + s, p + s], [c0, c1, c1, c0], bone_, GLOWM, X)

def banner(b, xf, yc, zt, w, h, bn):
    """A dark red swallow-tailed banner with a black bat, hanging from an iron rod on the face x = xf (local frame)."""
    hw, th = w / 2, 0.005
    xo = lambda z: xf + 0.014 + (0.005 * (1 + sin((zt - z) * 16)) if z < zt else 0.0)
    cl = lambda i, j, co: mix(CLOTH, CLOTH_D, 0.15 + 0.6 * ss(zt, zt - h, co.z))
    zs = (zt + 0.012, zt - 0.30 * h, zt - 0.60 * h, zt - 0.80 * h)
    loft(b, [[(xo(z) + sx * th, yc + sy * hw, z) for sx, sy in ((1, -1), (1, 1), (-1, 1), (-1, -1))] for z in zs], cl, bn, CLOTHM)
    ze = zt - 0.80 * h
    for sx in (1, -1):                                         # the two tails, both sides
        for sy in (1, -1):
            x = xo(ze) + sx * th
            poly(b, [(x, yc + sy * hw, ze), (x, yc, ze), (x, yc + sy * hw * 0.62, zt - h)], [CLOTH_D, CLOTH_D, mix(CLOTH_D, CLOTH, 0.5)], bn, CLOTHM, X * sx)
    zc = zt - 0.40 * h                                         # the bat, standing a little off the cloth
    xb = xf + 0.014 + 0.010 + th + 0.004
    for sy in (1, -1):
        pts = [(0.0, 0.10), (0.10, 0.24), (0.34, 0.20), (0.42, 0.02), (0.28, -0.04), (0.22, -0.20), (0.12, -0.10), (0.05, -0.30), (0.0, -0.12)]
        poly(b, [(xb, yc + sy * u_ * w, zc + v_ * w) for u_, v_ in pts], BLACK, bn, CLOTHM, X)
    b.tube([(xf + 0.014, yc - hw - 0.03, zt + 0.012), (xf + 0.014, yc + hw + 0.03, zt + 0.012)], [(0.012, 0.012)] * 2, bn, IRON_L, n=4, mat=IRONM, capk=0.4)

def chain(b, pts, bone_, step=0.07):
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
        u1 = (Z - d * d.z).normalized()
        up = u1 if k % 2 else d.cross(u1)
        tone = 0.35 + 0.65 * (k % 2)
        b.tube([p - d * step * 0.66, p + d * step * 0.66], [(0.030, 0.012)] * 2, bone_,
               lambda t, th, co, tone=tone: mix(IRON, IRON_L, tone * (0.5 + 0.5 * abs(cos(th)))), n=5, up=up, e=2.6, capk=0.8, mat=IRONNP)

def wing(b, s, bn):
    """One bat wing of a gargoyle (local frame of the gargoyle): a thin closed membrane between four fingers."""
    side, up_ = V((0, s, 0)), V((-0.28, 0, 1)).normalized()
    nn = side.cross(up_).normalized()
    S = V((-0.05, s * 0.06, 0.30))
    W = S + side * 0.15 + up_ * 0.22
    dirv = lambda ph: side * cos(ph * D) + up_ * sin(ph * D)
    fingers = [(25, 0.24), (-30, 0.32), (-78, 0.32), (-122, 0.27)]
    cols, fr = 7, [0.08, 0.55, 1.0]
    def edge_pt(j, k):
        x = j / (cols - 1) * 3
        i = min(int(x), 2)
        a0, a1, w = fingers[i], fingers[i + 1], x - i
        return W + dirv(a0[0] + (a1[0] - a0[0]) * w) * (a0[1] + (a1[1] - a0[1]) * w) * (1 - 0.24 * sin(pi * w)) * k
    rings = [[edge_pt(j, k) + nn * 0.007 for j in range(cols)] + [edge_pt(j, k) - nn * 0.007 for j in range(cols - 1, -1, -1)] for k in fr]
    def mcol(k, j, co):
        jj = j if j < cols else 2 * cols - 1 - j
        return mix(MEMB_D, mix(MEMB, GARG, 0.6 * (jj % 2 == 0)), 0.35 + 0.65 * fr[k])
    loft(b, rings, mcol, bn, STONEM)
    gc = lambda t, th, co: mix(GARG_D, GARG, 0.4 + 0.6 * ss(-0.5, 0.8, sin(th)))
    b.tube([S - (side + up_) * 0.03, W], [0.032, 0.022], bn, gc, n=5, capk=0.5)
    for ph, ln in fingers[:3]:
        b.tube([W, W + dirv(ph) * ln * 1.03], [0.014, 0.006], bn, gc, n=4, capk=0.5)

def gargoyle(b, bn, wl, wr):
    """A chunky crouching winged gargoyle, about 0.45 high (wings 0.62), facing +x, sitting on z = 0."""
    gc = lambda t, th, co: mix(GARG_D, GARG, 0.25 + 0.75 * ss(0.0, 0.4, co.z) * (0.6 + 0.4 * ss(-0.6, 0.8, sin(th))))
    b.tube([(-0.09, 0, 0.07), (-0.05, 0, 0.20), (0.04, 0, 0.32)], [(0.105, 0.095), (0.11, 0.095), (0.115, 0.08)], bn, gc, n=8, up=X, k=5, capk=0.6)
    b.blob((0.13, 0, 0.385), V((0.08, 0, -0.012)), 0.075, 0.07, bn, gc, up=Z, n=8, k=5)
    b.tube([(0.17, 0, 0.37), (0.25, 0, 0.345)], [(0.05, 0.04), (0.03, 0.024)], bn, gc, n=5, up=Z, capk=0.5)
    for s in (1, -1):
        cone(b, [(0.13, s * 0.03, 0.43), (0.10, s * 0.075, 0.42), (0.07, s * 0.045, 0.43)], (0.05, s * 0.115, 0.57), bn, GARG_D, GARG)   # ear
        b.blob((0.187, s * 0.038, 0.405), X * 0.012, 0.014, 0.012, bn, G_HOT, up=Z, n=4, k=3, mat=GLOWM)                              # eye
        b.blob((-0.01, s * 0.105, 0.10), V((0.10, 0, 0.03)), 0.06, 0.085, bn, gc, up=Z, n=6, k=4)                                     # haunch
        b.blob((0.12, s * 0.11, 0.028), X * 0.06, 0.035, 0.026, bn, gc, up=Z, n=5, k=3)                                               # foot
        b.tube([(0.06, s * 0.09, 0.30), (0.13, s * 0.085, 0.16), (0.165, s * 0.06, 0.02)], [0.04, 0.033, 0.028], bn, gc, n=5, capk=0.6)   # arm
        wing(b, s, wl if s > 0 else wr)

# ------------------------------------------------------------------ parts
def build_ground(b):
    """The unpainted foundation slab, the courtyard's flagstones and the apron in front of the gate."""
    block(b, (-H, -H, 0.0), (H, H, Z_PAVE), 'slab', mix(JOINT, ST_D, 0.6), DARKM, cap=mix(JOINT, ST_D, 0.6))
    courses(b, (0, 0, Z_PAVE), Y, X, Z, -H + 0.01, H - 0.01, -H + 0.01, H - 0.01, 12, 0.25, 'slab', DARKM, lo=PAVE_D, hi=PAVE, d=0.004)
    kx, ky = KC
    under = lambda a, v: (abs(a - ky) < KH - 0.06 and abs(v - kx) < KH - 0.06) or (v > 0.72 and abs(a) < 0.40)
    courses(b, (0, 0, Z_SLAB), Y, X, Z, -1.09, 1.09, -1.09, 0.91, 9, 0.24, 'root', DARKM, skip=under, lo=PAVE_D, hi=PAVE, d=0.004)
    courses(b, (0, 0, Z_SLAB), Y, X, Z, -0.76, 0.76, 1.20, 1.50, 2, 0.24, 'root', DARKM, lo=PAVE_D, hi=PAVE, d=0.004)

def fin(b, y, bn):
    """A sloped iron-edged buttress fin at the foot of a tower face (local frame, outward +x)."""
    col = lambda i, j, co: mix(ST_D, IRON_L, 0.75 * ss(TS + 0.01, TS + 0.05, co.x))
    loft(b, [[(TS - 0.02, y - w, z), (xo, y - w, z), (xo, y + w, z), (TS - 0.02, y + w, z)] for z, xo, w in
             ((0.0, TF, 0.036), (0.11, TF, 0.034), (0.36, TS + 0.012, 0.026))], col, bn, STONEM)
    poly(b, [(TS - 0.02, y - 0.026, 0.36), (TS + 0.012, y - 0.026, 0.36), (TS + 0.012, y + 0.026, 0.36), (TS - 0.02, y + 0.026, 0.36)], IRON_L, bn, STONEM, Z)

def tower(b, i):
    """A corner tower round the origin: sloped foot, shaft of block courses, iron-banded corbelled cornice, battlements;
    fins, bone spikes and windows on its two outer faces."""
    tf, tw, tt, ts = 'tf%d' % i, 'tw%d' % i, 'tt%d' % i, 'ts%d' % i
    sx, sy = TOWERS[i]
    stack(b, (0, 0), [(0.0, TF, TF), (0.07, TF, TF), (0.24, TS + 0.004, TS + 0.004)], tf, lambda i_, j, co: mix(ST_D, ST, 0.5 * hsh(co.x, co.y, co.z)), cap=None)
    stack(b, (0, 0), [(0.0, TS, TS), (1.0, TS, TS)], tw, JOINT, cap=JOINT)
    flank = {yaw for ti, yaw in FLANK if ti == i}
    for yaw in (0, 90, 180, -90):
        with moved(b, Rz(yaw * D)):
            courses(b, (TS, 0, 0), Y, Z, X, -TS, TS, 0.22, 0.985, 6, 0.21, tw)
            if yaw not in outer(i):
                continue
            for y in (-0.25, 0.0, 0.25):
                fin(b, y, tf)
            for y in (-0.125, 0.125):
                spike(b, (TS + 0.035, y, 0.12), (TS + 0.05, y, 0.44), 0.032, ts)
            for y in (-0.21, 0.0, 0.21):                       # corbels under the cornice
                loft(b, [[(TS, y - 0.035, z), (xo, y - 0.035, z), (xo, y + 0.035, z), (TS, y + 0.035, z)] for z, xo in ((0.90, TS + 0.006), (0.985, TS + 0.045))],
                     lambda i_, j, co: mix(IRON, RUST, 0.6), tt, IRONM)
            ban = [bb for bb in BANS if bb[0] == tpos(i) and bb[1] == yaw]
            yw = -ban[0][3] if ban and ban[0][3] else 0.0
            if yaw in flank:
                lancet(b, TS, 0.0, 0.05, 0.36, 0.62, 'win_t', tw)
            elif not ban or ban[0][3]:
                lancet(b, TS, yw, 0.05, 0.40, 0.72, 'win_t', tw)
    band = lambda i_, j, co: mix(IRON, mix(IRON_L, RUST, 0.5), 0.3 + 0.7 * hsh(co.x * 9, co.y * 9, co.z * 31))
    stack(b, (0, 0), [(0.985, TS + 0.02, TS + 0.02), (1.035, TS + 0.02, TS + 0.02)], tt, band, IRONM, cap=None)
    stack(b, (0, 0), [(1.035, TS + 0.008, TS + 0.008), (1.085, TT, TT), (T_FL, TT, TT)], tt, stone(1.0, 1.2), cap=JOINT)
    courses(b, (0, 0, T_FL), Y, X, Z, -TT + 0.09, TT - 0.09, -TT + 0.09, TT - 0.09, 4, 0.17, tt, TOPM, lo=ST_D, hi=mix(ST, ST_L, 0.3))
    for mx, my in ((1, 1), (1, -1), (-1, 1), (-1, -1), (1, 0), (-1, 0), (0, 1), (0, -1)):      # corner and middle merlons
        hx, hy = (0.075, 0.075) if mx and my else ((0.05, 0.085) if mx else (0.085, 0.05))
        c = (mx * (TT - hx), my * (TT - hy))
        block(b, (c[0] - hx, c[1] - hy, T_FL), (c[0] + hx, c[1] + hy, T_TOP), tt, stone(T_FL, T_TOP + 0.1, ST, ST_L))
    for my in (-1, 1):                                         # a low parapet between the merlons
        block(b, (-TT + 0.15, my * (TT - 0.035) - 0.035, T_FL), (TT - 0.15, my * (TT - 0.035) + 0.035, T_FL + 0.05), tt, ST)
        block(b, (my * (TT - 0.035) - 0.035, -TT + 0.15, T_FL), (my * (TT - 0.035) + 0.035, TT - 0.15, T_FL + 0.05), tt, ST)

def gate_hole(a, v):
    """True where the gate's voussoirs cover the front wall."""
    return abs(a) < GW + 0.13 and v < GS and True or hypot(a, v - GS) < GW + 0.13

def wall(b, k):
    """One curtain wall in its own frame (outward +x, along y): body with block courses inside and out, plinth, walkway,
    merlons on both edges, iron spikes; the side and rear walls have a pier, bone horns and windows."""
    name, yaw, x1 = WALLS[k]
    wm, x0 = 'wm%d' % k, x1 - WT
    if k == 0:                                                # the gate wall: two halves and a lintel round the tunnel
        for s in (-1, 1):
            block(b, (x0, s * GW, 0.0), (x1, s * WL, WALL_Z), name, JOINT, cap=JOINT)
        block(b, (x0, -GW, GS + GW - 0.01), (x1, GW, WALL_Z), name, JOINT, cap=JOINT)
        block(b, (0.78, -GW - 0.12, 0.0), (x0, GW + 0.12, WALL_Z), name, stone(0.0, WALL_Z), cap=JOINT)     # the gatehouse behind it
        tun = rarch(GW, GS, Z_SLAB)
        loft(b, [[(x, y, z) for y, z in tun] for x in (x1 + 0.03, G_BACK)], lambda i, j, co: mix(ST_D, BLACK, ss(x1, x1 - 0.12, co.x)), name, DARKM, closed=False, out=-Y)
        poly(b, [(G_BACK, y, z) for y, z in tun], BLACK, name, DARKM, X)
        poly(b, [(G_BACK, -GW, Z_SLAB + 0.006), (x1 + 0.03, -GW, Z_SLAB + 0.006), (x1 + 0.03, GW, Z_SLAB + 0.006), (G_BACK, GW, Z_SLAB + 0.006)],
             [BLACK, PAVE_D, PAVE_D, BLACK], name, DARKM, Z)
    else:
        block(b, (x0, -WL, 0.0), (x1, WL, WALL_Z), name, JOINT, cap=JOINT)
        stack(b, ((x0 + x1) / 2 + 0.02, 0), [(0.0, WT / 2 + 0.02, WL), (0.07, WT / 2 + 0.02, WL), (0.11, WT / 2 - 0.015, WL)], name, lambda i, j, co: ST_D, cap=None)
    courses(b, (x1, 0, 0), Y, Z, X, -WL, WL, 0.10 if k else Z_SLAB, WALL_Z, 5, 0.22, name, skip=gate_hole if k == 0 else None)
    courses(b, (x0, 0, 0), Y, Z, -X, -WL, WL, Z_SLAB, WALL_Z, 5, 0.22, name, skip=(lambda a, v: abs(a) < GW + 0.12) if k == 0 else None)
    courses(b, (0, 0, WALL_Z), Y, X, Z, -WL, WL, x0, x1, 2, 0.20, name, TOPM, lo=ST_D, hi=mix(ST, ST_L, 0.3))
    for j in range(5):                                         # outer merlons
        y = -0.56 + 0.28 * j
        block(b, (x1 - 0.085, y - 0.075, WALL_Z), (x1, y + 0.075, W_TOP), wm, stone(WALL_Z, W_TOP + 0.1, ST, ST_L))
    for y in (-0.42, 0.0, 0.42):                               # inner merlons, lower
        block(b, (x0, y - 0.07, WALL_Z), (x0 + 0.07, y + 0.07, WALL_Z + 0.085), wm, stone(WALL_Z, W_TOP + 0.1, ST, ST_L))
    for y in (-0.42, -0.14, 0.14, 0.42):                       # iron spikes on the walkway
        spike(b, ((x0 + x1) / 2 + 0.02, y, WALL_Z), ((x0 + x1) / 2 + 0.02, y, WALL_Z + 0.17), 0.024, wm, IRON, IRON_L, IRONM, n=4)
    if k == 0:
        return
    stack(b, (x1 + 0.03, 0.0), [(0.0, 0.03, 0.085), (0.60, 0.03, 0.085), (0.72, 0.004, 0.07)], name, stone(0.0, 0.7, ST, ST_L), cap=None)    # the pier
    if k == 1:                                                # the rune strip
        xp = x1 + 0.06
        poly(b, [(xp + 0.006, -0.045, 0.20), (xp + 0.006, 0.045, 0.20), (xp + 0.006, 0.045, 0.58), (xp + 0.006, -0.045, 0.58)], BLACK, name, DARKM, X)
        glyphs = [((-0.02, 0.08), (0.02, 0.04), (0.02, 0.04), (-0.02, 0.0)), ((-0.02, 0.0), (0.02, 0.04), (0.0, 0.02), (0.0, 0.08)),
                  ((-0.02, 0.07), (0.02, 0.07), (0.02, 0.07), (-0.02, 0.01)), ((0.0, 0.0), (0.0, 0.08), (-0.022, 0.05), (0.022, 0.03))]
        for gi, (p0, p1, p2, p3) in enumerate(glyphs):
            zb = 0.225 + 0.088 * gi
            stroke(b, xp + 0.019, (p0[0], zb + p0[1]), (p1[0], zb + p1[1]), 0.013, 'rune')
            stroke(b, xp + 0.019, (p2[0], zb + p2[1]), (p3[0], zb + p3[1]), 0.013, 'rune')
    if k != 2:                                                # curved bone horns under the merlons of the side walls
        for y in (-0.56, -0.28, 0.28, 0.56):
            b.tube([(x1 - 0.01, y, 0.63), (x1 + 0.055, y, 0.645), (x1 + 0.095, y, 0.72)], [0.028, 0.022, 0.003], wm,
                   lambda t, th, co: mix(BONE_D, BONE, ss(0.0, 0.6, t)), n=6, k=5, mat=BONEM, caps=(False, True), capk=0.5)
    for y in (-0.38, 0.38):
        lancet(b, x1, y, 0.05, 0.28, 0.58, 'win_w', name)

def build_gate(b):
    """The gate in the front wall: voussoirs and jamb stones, an iron rim, the iron band along the wall's top, the
    portcullis, the lit tunnel behind it and the rune shield."""
    x1 = WALLS[0][2]
    n = 9
    for i in range(n):                                        # voussoirs
        a0, a1 = pi * i / n + 0.012, pi * (i + 1) / n - 0.012
        c = mix(ST, ST_L, 0.25 + 0.5 * hsh(i, 3.0))
        ring = lambda x, sh: [(x, r * cos(a), GS + r * sin(a)) for r, a in ((GW + sh, a0), (GW + 0.13 - sh, a0), (GW + 0.13 - sh, a1), (GW + sh, a1))]
        loft(b, [ring(x1, 0.0), ring(x1 + 0.045, 0.008)], lambda i_, j, co, c=c: mix(ST_D, c, ss(x1, x1 + 0.04, co.x)), 'gate')
        poly(b, ring(x1 + 0.045, 0.008), c, 'gate', STONEM, X)
    for s in (-1, 1):                                          # jamb stones
        for z0, z1 in ((Z_SLAB, 0.165), (0.175, GS - 0.006)):
            c = mix(ST, ST_L, 0.25 + 0.5 * hsh(s, z0))
            lo_, hi_ = sorted((s * GW, s * (GW + 0.13)))
            block(b, (x1, lo_, z0), (x1 + 0.045, hi_, z1), 'gate', lambda i_, j, co, c=c: mix(ST_D, c, ss(x1, x1 + 0.04, co.x)), cap=ST_D)
    b.tube([(x1 + 0.03, y, z) for y, z in rarch(GW - 0.004, GS, Z_SLAB, 10)], [(0.018, 0.018)] * 13, 'gate', mix(IRON, RUST, 0.4), n=4, up=X, mat=IRONM, capk=0.05)
    band = lambda i_, j, co: mix(IRON, mix(IRON_L, RUST, 0.5), 0.3 + 0.7 * hsh(co.y * 9, co.z * 31))
    for s in (-1, 1):                                          # the iron band at the foot of the merlons
        lo_, hi_ = sorted((s * 0.10, s * 0.47))
        block(b, (x1, lo_, 0.765), (x1 + 0.028, hi_, 0.815), 'gate', band, IRONM, cap=IRON_L)
    # the portcullis: bars with points, cross bars
    ic = lambda t, th, co: mix(IRON, IRON_L, 0.3 + 0.7 * ss(-0.2, 0.9, cos(th)))
    for j in range(6):
        y = -0.25 + 0.10 * j
        zt = GS + sqrt(GW * GW - y * y) - 0.005
        b.tube([(PORT_X, y, Z_SLAB + 0.005), (PORT_X, y, 0.11), (PORT_X, y, zt)], [0.002, 0.019, 0.016], 'port', ic, n=4, up=X, mat=IRONNP, caps=(False, False))
    for z in (0.16, 0.29, 0.42, 0.55):
        w = GW - 0.005 if z < GS else sqrt(GW * GW - (z - GS) ** 2) - 0.005
        b.tube([(PORT_X + 0.012, -w, z), (PORT_X + 0.012, w, z)], [(0.014, 0.014)] * 2, 'port', ic, n=4, up=X, mat=IRONNP, caps=(False, False))
    # the light: a lining that glows deeper in, a bright back wall and floor, a brighter core
    w = GW - 0.008
    xs = (1.13, 1.07, 0.99, G_BACK + 0.008)
    lit = lambda i, j, co: mix(G_DARK, mix(G_RED, G_HOT, 0.4 * ss(GS + w, Z_SLAB, co.z)), ss(1.14, 0.98, co.x))
    inner = rarch(w, GS, Z_SLAB + 0.008, 8)
    loft(b, [[(x, y, z) for y, z in inner] for x in xs], lit, 'glow', GLOWM, closed=False, out=-Y)
    fan(b, [(G_BACK + 0.008, y, z) for y, z in inner], (G_BACK + 0.008, 0, 0.22), G_RED, G_HOT, 'glow', GLOWM, X)
    loft(b, [[(x, y, Z_SLAB + 0.010) for y in (-w, -w / 2, 0, w / 2, w)] for x in xs],
         lambda i, j, co: mix(G_DARK, mix(G_RED, G_HOT, 0.7 * ss(w, 0.0, abs(co.y))), ss(1.14, 0.98, co.x)), 'glow', GLOWM, closed=False, out=Z)
    fan(b, [(G_BACK + 0.016, 0.20 * cos(2 * pi * i / 8), 0.24 + 0.19 * sin(2 * pi * i / 8)) for i in range(8)], (G_BACK + 0.016, 0, 0.22), G_HOT, G_CORE, 'core', GLOWM, X)
    # the rune shield on the band above the keystone
    out = [(-0.085, 0.985), (0.085, 0.985), (0.105, 0.87), (0.0, 0.745), (-0.105, 0.87)]
    loft(b, [[(x, y, z) for y, z in out] for x in (x1 - 0.01, x1 + 0.05)], lambda i, j, co: mix(IRON, IRON_L, 0.5 * i), 'shield', IRONM)
    poly(b, [(x1 + 0.05, y, z) for y, z in out], mix(IRON, IRON_L, 0.35), 'shield', DARKM, X)
    poly(b, [(x1 + 0.056, y * 0.62, 0.875 + (z - 0.875) * 0.62) for y, z in out], BLACK, 'shield', DARKM, X)
    xr = x1 + 0.069
    stroke(b, xr, (0.0, 0.80), (0.0, 0.94), 0.016, 'rune')
    stroke(b, xr, (-0.035, 0.895), (0.0, 0.86), 0.013, 'rune')
    stroke(b, xr, (0.035, 0.895), (0.0, 0.86), 0.013, 'rune')

def tusk_path(s):
    pts = [(TUSK_X, s * TUSK_Y, 0.10), (TUSK_X - 0.005, s * (TUSK_Y + 0.03), 0.52), (TUSK_X - 0.02, s * (TUSK_Y + 0.005), 0.95),
           (TUSK_X - 0.05, s * (TUSK_Y - 0.10), 1.30), (TUSK_X - 0.09, s * (TUSK_Y - 0.24), 1.51), (TUSK_X - 0.12, s * (TUSK_Y - 0.36), 1.62)]
    rad = [0.155, 0.145, 0.120, 0.085, 0.045, 0.005]
    return cr(pts, 17), [r.x for r in cr([V((r, r)) for r in rad], 17)]

def build_tusks(b):
    """Two huge ivory tusks on octagonal stone feet, each with an iron cuff."""
    for i, s in enumerate((-1, 1)):
        with moved(b, lm((TUSK_X, s * TUSK_Y))):
            lathe(b, [(0.012, 0.0), (0.19, 0.0), (0.19, 0.075), (0.155, 0.135), (0.012, 0.135)], 'foot%d' % i,
                  lambda t, th, co: mix(ST_D, ST_L, 0.2 + 0.6 * ss(0.0, 0.135, co.z) * hsh(floor(th * 1.27), 2.0)), n=8, sides=8, a0=pi / 8)
        pts, rad = tusk_path(s)
        def ivory(t, th, co):
            streak = 0.5 + 0.5 * sin(th * 5 + 9 * t) * sin(th * 3 + 2.0)
            return mix(mix(BONE_D, BONE, ss(0.0, 0.25, t)), BONE_L, 0.55 * ss(0.3, 1.0, t) + 0.25 * streak * ss(-0.3, 0.6, cos(th - (pi / 2 if s < 0 else -pi / 2))))
        b.tube(pts, rad, 'tusk%d' % i, ivory, n=12, up=X, mat=BONEM, caps=(False, True), capk=0.6)
        j = 7                                                  # the cuff
        b.tube(pts[j:j + 2], [rad[j] + 0.014, rad[j + 1] + 0.016], 'tusk%d' % i,
               lambda t, th, co: mix(IRON, IRON_L, 0.3 + 0.5 * ss(-0.5, 1.0, cos(th))), n=12, up=X, mat=IRONM, caps=(False, False))

def build_keep(b):
    """The keep round the origin of its frame: body of block courses, iron band, corbel course, roof with an iron grate,
    merlons; four corner turrets with bone rib bands, a horn and rune marks; windows."""
    stack(b, (0, 0), [(0.0, KH, KH), (KB, KH, KH)], 'keep', JOINT, cap=None)
    band = lambda i_, j, co: mix(IRON, mix(IRON_L, RUST, 0.5), 0.3 + 0.7 * hsh(co.x * 9, co.y * 9, co.z * 31))
    stack(b, (0, 0), [(KB, KH + 0.015, KH + 0.015), (KB + 0.045, KH + 0.015, KH + 0.015)], 'ktop', band, IRONM, cap=None)
    stack(b, (0, 0), [(KB + 0.045, KH + 0.005, KH + 0.005), (KB + 0.08, KH + 0.035, KH + 0.035), (K_FL, KH + 0.035, KH + 0.035)], 'ktop', stone(KB, K_FL), cap=JOINT)
    gr = 0.19
    courses(b, (0, 0, K_FL), Y, X, Z, -KH + 0.08, KH - 0.08, -KH + 0.08, KH - 0.08, 5, 0.18, 'ktop', TOPM, lo=ST_D, hi=mix(ST, ST_L, 0.3),
            skip=lambda a, v: abs(a) < gr - 0.02 and abs(v) < gr - 0.02)
    poly(b, rect((0, 0), gr, gr, K_FL + 0.008), BLACK, 'ktop', DARKM, Z)            # the grate
    ic = lambda t, th, co: mix(IRON, IRON_L, 0.3 + 0.7 * ss(-0.2, 0.9, sin(th)))
    for j in range(5):
        u = -gr + 2 * gr * j / 4
        w = 0.022 if j in (0, 4) else 0.013
        b.tube([(u, -gr, K_FL + 0.016), (u, gr, K_FL + 0.016)], [(w, 0.010)] * 2, 'ktop', ic, n=4, mat=IRONNP, caps=(False, False))
        b.tube([(-gr, u, K_FL + 0.02), (gr, u, K_FL + 0.02)], [(w, 0.010)] * 2, 'ktop', ic, n=4, mat=IRONNP, caps=(False, False))
    e = KH + 0.035
    for yaw in (0, 90, 180, -90):
        with moved(b, Rz(yaw * D)):
            courses(b, (KH, 0, 0), Y, Z, X, -KH + TUR, KH - TUR, Z_SLAB, KB, 10, 0.21, 'keep')
            for y in (-0.22, 0.0, 0.22):
                block(b, (e - 0.08, y - 0.065, K_FL), (e, y + 0.065, K_TOP), 'ktop', stone(K_FL, K_TOP + 0.1, ST, ST_L))
            for y in (-0.235, 0.235):
                lancet(b, KH, y, 0.048, 1.00, 1.30, 'win_k', 'keep')
    for i, (sx, sy) in enumerate(TOWERS):
        tn, rn = 'tur%d' % i, 'ribs%d' % i
        c = (sx * KH, sy * KH)
        stack(b, c, [(0.0, TUR, TUR), (KB - 0.055, TUR, TUR), (KB - 0.015, TUR + 0.025, TUR + 0.025), (TUR_Z, TUR + 0.025, TUR + 0.025)], tn, stone(0.3, 1.7, ST_D, mix(ST, ST_L, 0.35)), cap=ST_L)
        block(b, (c[0] - TUR - 0.04, c[1] - TUR - 0.04, TUR_Z - 0.035), (c[0] + TUR + 0.04, c[1] + TUR + 0.04, TUR_Z), tn, stone(TUR_Z - 0.1, TUR_Z + 0.1, ST, ST_L))
        r = TUR + 0.022
        ringp = [(c[0] + r * u, c[1] + r * v) for u, v in ((1, 0), (1, 1), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1), (1, -1), (1, 0))]
        for z in (0.86, 1.00, 1.14, 1.28):                     # bone rib bands
            b.tube([(x, y, z + 0.012 * ((j % 2) * 2 - 1)) for j, (x, y) in enumerate(ringp)], [(0.024, 0.03)] * 9, rn,
                   lambda t, th, co: mix(BONE_D, BONE, 0.3 + 0.7 * ss(-0.6, 0.6, sin(th))), n=4, up=Z, mat=BONEM, caps=(False, False))
        d = V((sx, sy, 0)).normalized()                        # a horn under the turret's head
        p = V((c[0], c[1], KB - 0.035)) + d * (TUR * 1.35)
        b.tube([p, p + d * 0.10 + Z * 0.01, p + d * 0.15 + Z * 0.10], [0.034, 0.026, 0.003], rn, lambda t, th, co: mix(BONE_D, BONE_L, ss(0.0, 0.7, t)),
               n=6, k=5, mat=BONEM, caps=(False, True), capk=0.5)
        for yaw in (0 if sx > 0 else 180, 90 if sy > 0 else -90):       # rune marks on the head's outer faces
            with moved(b, lm(c, yaw)):
                xf, zc = TUR + 0.025, KB + 0.125
                mark = lambda k_, x: [(x, 0.0, zc + 0.055 * k_), (x, 0.03 * k_, zc + 0.015 * k_), (x, 0.0, zc - 0.075 * k_), (x, -0.03 * k_, zc + 0.015 * k_)]
                poly(b, mark(1.3, xf + 0.007), BLACK, tn, DARKM, X)
                poly(b, mark(1.0, xf + 0.015), [G_RED, G_HOT, G_RED, G_HOT], 'rune_k', GLOWM, X)

def build_gargoyles(b):
    for i in range(4):
        with moved(b, lm(turpos(i), TUR_YAW[i], TUR_Z) @ Matrix.Scale(GS_T, 4)):
            gargoyle(b, 'g%d' % i, 'g%dwl' % i, 'g%dwr' % i)
    for k, (ti, yaw) in enumerate(FLANK):                     # free-standing, perched on a corbelled ledge of the tower face
        fg = 'fg%d' % k
        with moved(b, lm(tpos(ti), yaw)):
            stack(b, (TS + LEDGE / 2, 0), [(0.56, 0.02, 0.06), (0.655, LEDGE / 2, 0.12), (0.70, LEDGE / 2, 0.12)], fg, stone(0.55, 0.75, ST, ST_L))
            with moved(b, Matrix.Translation((TS + 0.105, 0, 0.70)) @ Matrix.Scale(GS_F, 4)):
                gargoyle(b, fg, fg, fg)

def build(b):
    vert = b.vert
    ext = [9.0, -9.0, 9.0, -9.0, 9.0]
    def watch(co, color, bone_, t):
        ext[:4] = [min(ext[0], co.x), max(ext[1], co.x), min(ext[2], co.y), max(ext[3], co.y)]
        ext[4] = min(ext[4], co.z)
        return vert(co, color, bone_, t)
    b.vert = watch
    build_ground(b)
    for i in range(4):
        with moved(b, lm(tpos(i))):
            tower(b, i)
        with moved(b, lm((0, 0), WALLS[i][1])):
            wall(b, i)
    with moved(b, lm(KC)):
        build_keep(b)
    build_gate(b)
    build_tusks(b)
    build_gargoyles(b)
    for i, (pos, yaw, xf, yc, zt, w, h) in enumerate(BANS):
        with moved(b, lm(pos, yaw)):
            banner(b, xf, yc, zt, w, h, 'ban%d' % i)
    k = 12
    chain(b, [(1.275, -0.47 + 0.94 * j / k, 0.80 - 0.17 * (1 - (2 * j / k - 1) ** 2)) for j in range(k + 1)], 'chain')
    b.vert = vert
    print('UNIT extent x %.3f..%.3f y %.3f..%.3f, lowest z %.3f, vertices %d' % (*ext, len(b.bm.verts)), flush=True)

# ------------------------------------------------------------------ clips
R4 = range(4)
TF_, TW_, TT_, TS_, WM_, TUR_, RIB_, G_ = (['%s%d' % (p, i) for i in R4] for p in ('tf', 'tw', 'tt', 'ts', 'wm', 'tur', 'ribs', 'g'))
WALLN = [w[0] for w in WALLS]
FGN = ['fg%d' % k for k in range(len(FLANK))]
BANN = [n for n, _ in BANNERS]
WINGN = [n for n, _ in WINGS]
PANES = ['win_t', 'win_w', 'win_k', 'rune', 'rune_k']
MOVED = G_ + FGN + BANN + WINGN + ['chain']
SCALED = (MOVED + TF_ + TW_ + TT_ + TS_ + WM_ + TUR_ + RIB_ + WALLN + PANES
          + ['keep', 'ktop', 'gate', 'port', 'shield', 'glow', 'core', 'foot0', 'foot1', 'tusk0', 'tusk1'])
OFF = (0.001, 0.001, 0.001)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    p = 0.5 - 0.5 * cos(w)                                    # every motion starts from the rest pose, where Construct ends
    sc['core'] = (1 + 0.45 * p, 1 + 0.30 * p, 1 + 0.45 * p)               # the gate light pulses
    sc['glow'] = (1.0, 1 + 0.012 * p, 1.0)
    for i, (n, ax) in enumerate(BANNERS):
        fk[n] = (Matrix.Rotation((2.2 * (sin(w + 1.7 * i) - sin(1.7 * i)) + 0.8 * (sin(2 * w + i) - sin(i))) * D, 4, ax), (0, 0, 0))
    fk['chain'] = (Matrix.Rotation(5.0 * D * sin(w), 4, Y), (0, 0, 0))
    for i, (n, ax) in enumerate(WINGS):                       # the two front gargoyles shift their wings
        amp = 8.0 if i < 4 else 0.0
        fk[n] = (Matrix.Rotation(amp * D * 0.5 * (cos(1.6 * (i // 2)) - cos(w + 1.6 * (i // 2))), 4, ax), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def rise(f, t0, t1, n=5):
    """Height of a wall that rises course by course between frames t0 and t1."""
    if f < t0:
        return OFF
    k = max(0.0, min(1.0, (f - t0) / (t1 - t0))) * n
    return (1.0, max(0.02, (floor(k) + ss(0.0, 0.6, k - floor(k))) / n) if k < n else 1.0, 1.0)

def up(f, t0, dur):
    """A part that stands up from its bone's head: hidden before t0, then growing in height."""
    return OFF if f < t0 else (1.0, grow(f, t0, dur), 1.0)

def pop(f, t0, dur=6):
    return OFF if f < t0 else uni(grow(f, t0, dur, 0.1))

def light(f, t0, k):
    """Panes that appear inside the wall at t0 and slide out of it."""
    c = curve([(t0, k, 's'), (t0 + 4, 1.0, 's')], f)
    return OFF if f < t0 else (c, 1.0, c)

def construct(f):
    fk, sc = rest()
    for i in R4:
        sc[TF_[i]] = up(f, 0 + i, 7)                          # tower feet
        sc[WALLN[i]] = rise(f, 4 + 2 * i, 20 + 2 * i)         # curtain walls in courses
        sc[TW_[i]] = rise(f, 10 + 2 * i, 26 + 2 * i, 6)       # tower shafts
        sc[WM_[i]] = up(f, 25 + 2 * i, 6)                     # wall battlements
        sc[TT_[i]] = up(f, 28 + 2 * i, 7)                     # tower tops
        sc[TUR_[i]] = up(f, 30 + i, 9)
        sc[RIB_[i]] = pop(f, 41 + i, 6)
        sc[TS_[i]] = up(f, 40 + i, 6)
        sc[G_[i]] = pop(f, 46 + 2 * i, 6)                     # gargoyles drop onto their seats, wings unfolding
        fk[G_[i]] = (I4, (0, 0, 0.30 * (1 - curve([(46 + 2 * i, 0.0, 's'), (53 + 2 * i, 1.0, 'o')], f))))
        for s, n in ((1, 'wl'), (-1, 'wr')):
            ax = dict(WINGS)[G_[i] + n]
            fk[G_[i] + n] = (Matrix.Rotation(-55 * D * (1 - curve([(50 + 2 * i, 0.0, 's'), (60 + 2 * i, 1.0, 'o')], f)), 4, ax), (0, 0, 0))
    sc['keep'] = rise(f, 16, 34, 10)
    sc['ktop'] = up(f, 36, 7)
    sc['gate'] = up(f, 22, 8)
    sc['port'] = up(f, 34, 9)                                 # the portcullis comes down from the arch
    sc['shield'] = pop(f, 44)
    for i in range(2):
        sc['foot%d' % i] = up(f, 30 + 2 * i, 6)
        sc['tusk%d' % i] = OFF if f < 36 + 2 * i else uni(curve([(36 + 2 * i, 0.03, 's'), (48 + 2 * i, 1.04, 'o'), (51 + 2 * i, 1.0, 's')], f))
    for k, n in enumerate(FGN):
        sc[n] = pop(f, 50 + 2 * k)
    for i, n in enumerate(BANN):                              # banners unroll
        sc[n] = up(f, 52 + i, 6)
    sc['chain'] = OFF if f < 56 else (1.0, grow(f, 56, 6), 1.0)
    sc['win_t'] = light(f, 60, 0.955)                         # windows and runes light
    sc['win_w'] = light(f, 61, 0.955)
    sc['win_k'] = light(f, 62, 0.90)
    sc['rune'] = light(f, 63, 0.93)
    sc['rune_k'] = light(f, 64, 0.85)
    sc['glow'] = OFF if f < 64 else uni(curve([(64, 0.05, 's'), (70, 1.0, 'o')], f))       # the gate light last, out of the tunnel's depth
    sc['core'] = OFF if f < 66 else uni(curve([(66, 0.05, 's'), (72, 1.0, 'o')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ, so 'left' is a view of its own
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

# The castle is modelled and painted in its own axes (gate toward +X). After the paint views are framed, everything but
# the square paving slab is turned by YAW about the vertical, toward the game camera, and scaled so that the turned castle's
# foot still fits the footprint; reference views and the bake work on the unturned mesh, so the painted pictures keep fitting.
YAW = -25 * D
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
    # the views are framed on the castle without the flank gargoyles, which stand out of the square: the frame the
    # painted pictures were made in
    fg = {g.index for g in ob.vertex_groups if g.name in FGN}
    cs = [v.co for v in ob.data.vertices if v.groups[0].group not in fg]
    lo, hi = (V([f(c[i] for c in cs) for i in range(3)]) for f in (min, max))
    c, d = (lo + hi) / 2, hi - lo
    fit = lambda w, h: max(w, h * 16 / 9) * 1.1
    VIEWS.clear()
    VIEWS['side'] = (X, Z, c.x, c.z, fit(d.x, d.z), False, False)
    VIEWS['top'] = (X, Y, c.x, 0.0, fit(d.x, d.y), False, False)
    VIEWS['front'] = (Y, Z, 0.0, c.z, fit(d.y, d.z), False, False)
    VIEWS['back'] = (-Y, Z, 0.0, c.z, fit(d.y, d.z), False, False)
    VIEWS['left'] = (-X, Z, -c.x, c.z, fit(d.x, d.z), False, False)
    rz = Matrix.Rotation(YAW, 4, 'Z')
    foot = [rz @ v.co for v in ob.data.vertices if v.co.z < 0.3]
    sc = H / max(max(abs(p.x), abs(p.y)) for p in foot)
    TURN['m'] = rz @ Matrix.Diagonal((sc, sc, sc, 1.0))
    print('UNIT turned %.1f degrees, scaled %.4f' % (degrees(YAW), sc), flush=True)
    _move(ob, TURN['m'])
    ob.parent.data.transform(TURN['m'])
    over = max(max(abs(v.co.x), abs(v.co.y)) for v in ob.data.vertices) - H
    print('UNIT overhang above the ground %.3f' % over, flush=True)

def _unturned(fn):
    def g(ob, *a):
        _move(ob, TURN['m'].inverted())
        try:
            return fn(ob, *a)
        finally:
            _move(ob, TURN['m'])
    return g

def turned(pose):
    """The clip `pose`, written in the castle's own axes, as the world-axis rotations and offsets the rig wants."""
    def f(fr):
        fk, foot, sc = pose(fr)
        m = TURN['m']
        r = m.to_quaternion().to_matrix().to_4x4()
        return {n: (r @ v[0] @ r.inverted(),) + tuple(tuple(m.to_3x3() @ V(t)) for t in v[1:]) for n, v in fk.items()}, foot, sc
    return f

_refviews = buildingkit.unitkit.render_refviews

def render_refviews(ob, cam):
    """The reference views and their masks show the flank gargoyles pressed flat against their tower faces, as they were
    when the pictures were painted: the kit fits each picture to its mask's outline, and gargoyles standing out of the
    square would stretch every picture. The bake projects the pictures onto the free-standing gargoyles."""
    saved = {}
    for k, (ti, yaw) in enumerate(FLANK):
        gi = ob.vertex_groups['fg%d' % k].index
        m = lm(tpos(ti), yaw)
        for v in ob.data.vertices:
            if v.groups[0].group == gi:
                saved[v.index] = v.co.copy()
                q = m.inverted() @ v.co
                v.co = m @ V((TS + (q.x - TS) * 0.25, q.y, q.z))
    try:
        _refviews(ob, cam)
    finally:
        for i, co in saved.items():
            ob.data.vertices[i].co = co
        ob.data.update()

buildingkit.unitkit.render_refviews = _unturned(render_refviews)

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

# Flow paints red glow onto the stone round the windows, the runes and the gate; those surfaces are bare at the start of
# Construct, so turn every strongly red texel of the stone and iron grey.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index in (STONEM, IRONM, BONEM):
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    a = np.asarray(im).astype(np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    red = (np.asarray(mask) > 0) & (r > 1.4 * g + 12) & (r > 1.4 * b_ + 12)
    v = 0.5 * (g + b_) + 0.12 * (r - g) + 4
    for c, k in ((0, 1.0), (1, 1.0), (2, 1.06)):
        a[..., c] = np.where(red, np.clip(v * k, 0, 255), a[..., c])
    # Flow paints the stone mid-grey, lightest on the faces that look up; the artwork's stone is near-black. Bring the
    # stone texels down, the upward faces most (the gargoyles stay: they are a lighter grey in the artwork too).
    garg = {g.index for g in ob.vertex_groups if g.name in G_ + FGN + WINGN}
    for top, k in ((False, DARK_SIDE), (True, DARK_TOP)):
        m2 = Image.new('L', im.size, 0)
        dr = ImageDraw.Draw(m2)
        for p in ob.data.polygons:
            if p.material_index == STONEM and (p.normal.z > 0.7) == top and ob.data.vertices[p.vertices[0]].groups[0].group not in garg:
                dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
        m2 = np.asarray(m2) > 0
        a[m2] *= k
        print('PAINT stone %s mean sRGB' % ('tops' if top else 'sides'), [round(float(x), 1) for x in a[m2].mean(axis=0)], flush=True)
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('PAINT greyed', int(red.sum()), 'red texels on stone, iron and bone', flush=True)

DARK_SIDE, DARK_TOP = 0.85, 0.66
buildingkit.unitkit.bake_atlas = _unturned(bake_atlas)

NOTE = ('The stone is near-black charcoal and must stay dark, as dark as rendered, never pale or mid-grey; only the edges of the blocks are a little lighter. '
        'The two huge tusks, the rib bands and the small spikes are ivory bone. The red windows, the red rune marks and the red light behind the portcullis '
        'glow exactly as rendered: keep their shapes, paint nothing over them and paint no red glow onto the stone around them. Keep every tower, wall, '
        'merlon, tusk, gargoyle, banner and spike exactly where the render shows it. Add no parts, no ground, no banners on poles, no light halos. ')
TOP_NOTE = ('Seen from above: the flat tower tops, the wall walks and the flat roof of the keep are paved with dark stone slabs; the building fills the '
            'whole square of the render, so paint the tower feet and wall bases as dark stone right up to the four straight edges. Paint no cast shadows. ')

UNIT = dict(
    slug='abomination_vault',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/abomination_vault_idle.png',
    describe='a fortified gothic vampire vault, a square castle of near-black stone blocks: four square corner towers with crenellated tops on iron-banded corbelled cornices, sloped feet with iron-edged buttress fins and ivory bone spikes, joined by lower crenellated curtain walls with a walkway and black iron spikes; in the middle a taller square keep with battlements, an iron grate in its flat roof and four corner turrets wrapped in ivory bone rib bands, each carrying a crouching winged grey stone gargoyle; the front wall has a round-arched gate of stone voussoirs closed by a black iron portcullis with red light behind it, an iron rune shield above, an iron chain across, and two huge curved ivory tusks with iron cuffs standing on stone feet left and right of the gate; small pointed windows glowing red, dark red banners with a black bat, a strip of glowing red runes on a wall pier, stone gargoyles carved on the tower flanks',
    paint_style='hand-painted dark gothic fantasy architecture: near-black charcoal stone blocks with clear mortar joints, thin lighter grey worn edges and small chips, dark rusty iron bands with rivets, smooth ivory tusks and bone with fine brown cracks and shading, mid-grey carved stone gargoyles with leathery wings, dark crimson cloth banners with a black bat emblem, glowing red windows. Very dark overall with strong contrast between black stone, ivory bone and glowing red. Matte stone, nothing shiny, no snow, no moss, no pale grey walls.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': NOTE + TOP_NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=turned(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=turned(construct))},
)
run(UNIT, __file__)
