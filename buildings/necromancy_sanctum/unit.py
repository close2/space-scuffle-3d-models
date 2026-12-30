"""Necromancy Sanctum (nocturne_coven, footprint 3 x 3 cells = 3 x 3 m, about 1.75 m tall): an open, roofless
octagonal arcade on a round stepped platform. Eight square piers of near-black stone with pale caps, each with a large
skull with glowing red eyes on its outer face and a black pinnacle on top; pointed arches from pier to pier, a bone
course of femurs on the arches, wrought iron scroll railings with spikes above it and iron bats over every second
bay. Low buttress piers stand in front of the main piers (they reach the footprint's edge), joined to them by sloping
bone-capped struts; a stone gargoyle crouches on each. Tattered red banners hang in seven arches; the front bay (+X)
is open, with steps. On the paved floor a stepped square altar with glowing runes carries an iron brazier with a red
flame; four glowing channels run from the altar across the floor. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/necromancy_sanctum stills clip=Idle clip=Construct

The artwork decides over the catalog text: no dome, and the glow is red. The building is mirror-symmetric about the
XZ plane, so the mirrored side paint view holds. It is see-through: floor, altar, iron, banners and every inward face
of the piers and arches keep their vertex colours and take no paint (see `pack_atlas`).
Idle: the flame flickers and sways, coals, runes, channels and eyes pulse, banners stir.
Construct: slab and buttress feet; the platform rises, piers one after another round the ring with their buttresses,
arches, bone course, railings, pinnacles, skulls, gargoyles, banners, altar and brazier; then the flame, the runes,
the channels and the eyes light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.155, 0.155, 0.18); ST_D = L(0.07, 0.07, 0.085); ST_L = L(0.27, 0.27, 0.30)      # near-black stone
GARG = L(0.40, 0.40, 0.43); GARG_D = L(0.20, 0.20, 0.225)                                 # statues, a little lighter
BONE = L(0.80, 0.74, 0.58); BONE_D = L(0.46, 0.39, 0.27); BONE_L = L(0.90, 0.86, 0.72); TAN = L(0.56, 0.50, 0.38)
CLOTH = L(0.60, 0.08, 0.08); CLOTH_D = L(0.22, 0.03, 0.045)
IRON = L(0.085, 0.085, 0.10); IRON_L = L(0.21, 0.21, 0.24)
FLOOR_C = L(0.17, 0.135, 0.145); FLOOR_D = L(0.10, 0.085, 0.095)
BLACK = L(0.03, 0.025, 0.03)
G_DARK = L(0.38, 0.02, 0.02); G_RED = L(0.92, 0.07, 0.05); G_HOT = L(1.0, 0.30, 0.20); G_CORE = L(1.0, 0.62, 0.45)
STONE, BONEM, IRONM, CLOTHM, GLOW, DARK, BASE, STONE_IN, BONE_IN, FLOOR = range(10)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.75, coat=0.0),
    dict(name='Iron', rough=0.55, coat=0.0, metallic=0.5, paint=False),      # too thin to paint
    dict(name='Cloth', rough=0.85, coat=0.0, paint=False),
    dict(name='Glow', emit=0.6, rough=0.5, coat=0.0, paint=False),           # tones from vertex colours
    dict(name='Dark', rough=0.9, coat=0.0, paint=False),                     # sockets and grooves behind the glow
    dict(name='Base', rough=0.95, coat=0.0, paint=False),                    # the foundation, bare at the start of Construct
    dict(name='StoneIn', rough=0.92, coat=0.0, paint=False),                 # inward faces and the altar
    dict(name='BoneIn', rough=0.75, coat=0.0, paint=False),
    dict(name='Floor', rough=0.9, coat=0.0, paint=False),                    # the paving
]
D = pi / 180
X, Y = V((1, 0, 0)), V((0, 1, 0))
R8 = range(8)
R_P, HP = 1.02, 0.11                    # main piers: radius of their centres, half width
Z_FL = 0.16                             # the floor
Z_SPR, H_ARCH, HW = 0.66, 0.40, 0.27    # arches: spring, rise, half width of the opening
Z_WALL = 1.13                           # top of the arch walls
Z_CAP = 1.18                            # top of the pier caps
Z_SK = Z_CAP - 0.22                    # middle of the skulls
Z_BAN = 0.965                           # the banners' rods
SPAN = R_P * sin(22.5 * D)              # half the distance between two pier centres
R_BAY = R_P * cos(22.5 * D)
R_B0, R_B1, Z_BT = 1.29, 1.53, 0.52     # buttress piers: inner and outer face, top
R_SEAT = 1.42
PIER_A = [(22.5 + 45 * i) * D for i in R8]
BAY_A = [45 * k * D for k in R8]        # bay k lies between pier k-1 and pier k; bay 0 is the open front
BANNERS = [1, 2, 3, 4, 5, 6, 7]
LOW_RAILS = [1, 3, 4, 5, 7]
BATS = [0, 2, 4, 6]
CHANNELS = [(0, 1.22), (2, 1.20), (4, 0.84), (6, 1.20)]      # (bay, outer end)
FLAMES = [(0.0, 0.0, 0.42, 0.078, 0.0), (0.055, 0.03, 0.27, 0.052, 2.1), (-0.045, -0.04, 0.24, 0.048, 4.0)]

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tan_(a): return V((-sin(a), cos(a), 0))
def sym(k): return min(k % 8, 8 - k % 8)                      # the same value for a bay and its mirror image

def hsh(*k):
    x = sin(sum((i + 1) * 12.9898 * v for i, v in enumerate(k)) + 4.1) * 43758.5453
    return x % 1.0

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

def sc_(lift=0.0):
    return lambda i, j, co: stone(co, lift)

def bay(k):
    """Middle of bay k at ground level, its outward normal and its tangent."""
    return rad(BAY_A[k]) * R_BAY, rad(BAY_A[k]), tan_(BAY_A[k])

def arch_z(s):
    x = min(1.0, abs(s) / HW)
    return Z_SPR + H_ARCH * sqrt(max(0.0, 4 - (x + 1) ** 2)) / sqrt(3)

# ------------------------------------------------------------------ helpers
KEEP = []                               # (face, direction): lone polygons the kit's normal pass must not flip

def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

class moved:
    """Within the block, everything the builder makes is transformed by the matrix m (colours see local positions)."""
    def __init__(self, b, m):
        self.b, self.m = b, m
    def __enter__(self):
        vert, m = self.b.vert, self.m
        self.prev = vert
        self.b.vert = lambda co, color, bone_, t: vert(m @ V(co), color, bone_, t)
    def __exit__(self, *exc):
        self.b.vert = self.prev

def loft(b, rings, bone_, col, mat=0, caps=(True, True)):
    """Hard-edged solid through closed polygon rings (each a list of n points); col is a colour or fn(i, j, position)."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = col if callable(col) else (lambda i, j, co: col)
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + max(1e-4, sum((rings[i][j] - rings[i - 1][j]).length for j in range(n)) / n))
    wide = max(rings, key=lambda r: sum((r[(j + 1) % n] - r[j]).length for j in range(n)))
    us = [0.0]
    for j in range(n):
        us.append(us[-1] + (wide[(j + 1) % n] - wide[j]).length)
    vs = [[b.vert(p, cf(i, j, p), bone_, i / max(m - 1, 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    if m > 1:
        b.charts.append([us[-1], per[-1], []])
        for i in range(m - 1):
            for j in range(n):
                j1 = (j + 1) % n
                uv = ((us[j], per[i]), (us[j + 1], per[i]), (us[j + 1], per[i + 1]), (us[j], per[i + 1]))
                b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
                b.charts[-1][2][-1].smooth = False
    for end, on in ((0, caps[0]), (m - 1, caps[1])):
        if not on:
            continue
        r = rings[end]
        c = sum(r, V((0, 0, 0))) / n
        e1 = (r[0] - c).normalized()
        nr = V((0, 0, 0))
        for j in range(n):
            nr += (r[j] - c).cross(r[(j + 1) % n] - c)
        e2 = nr.normalized().cross(e1)
        R = max((p - c).length for p in r)
        uv = [((p - c).dot(e1) + R, (p - c).dot(e2) + R) for p in r]
        b.charts.append([2 * R, 2 * R, []])
        order = range(n) if end else range(n - 1, -1, -1)
        b.face([vs[end][j] for j in order], [uv[j] for j in order], mat, [uv[j] for j in order])
        b.charts[-1][2][-1].smooth = False

def poly(b, pts, col, bone_, mat, face):
    """A flat polygon with its own vertices that faces `face`."""
    pts = [V(p) for p in pts]
    nr = V((0, 0, 0))
    for p, q in zip(pts, pts[1:] + pts[:1]):
        nr += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
    if nr.dot(V(face)) < 0:
        pts = pts[::-1]
    u = (pts[1] - pts[0]).normalized()
    v = u.cross(pts[2] - pts[0]).normalized().cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, col, bone_, 0.0) for p in pts], uv, mat, uv)
    flat(b)
    KEEP.append((b.charts[-1][2][-1], V(face).normalized()))

def rect(a, r0, r1, w, z, w1=None):
    """Rectangle at angle a from radius r0 to r1, half width w (w1 at the outer end), at height z."""
    u, t, w1 = rad(a), tan_(a), w if w1 is None else w1
    return [u * r0 - t * w + Z * z, u * r1 - t * w1 + Z * z, u * r1 + t * w1 + Z * z, u * r0 + t * w + Z * z]

def sq(a, r, h, z):
    return rect(a, r - h, r + h, h, z)

def brect(k, s0, s1, n0, n1, z):
    """Rectangle in bay k: along the bay from s0 to s1, across it from n0 to n1, at height z."""
    c, n, t = bay(k)
    return [c + t * s0 + n * n0 + Z * z, c + t * s1 + n * n0 + Z * z, c + t * s1 + n * n1 + Z * z, c + t * s0 + n * n1 + Z * z]

def lbox(x0, x1, y0, y1, z0, z1):
    return [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)]

def bar(b, p0, p1, hw, hh, bone_, col, mat=IRONM, up=Z):
    """A square bar from p0 to p1: half thickness hh along `up`, hw across."""
    p0, p1, up = V(p0), V(p1), V(up)
    d = (p1 - p0).normalized()
    s = d.cross(up).normalized()
    u = s.cross(d)
    loft(b, [[p - s * hw - u * hh, p + s * hw - u * hh, p + s * hw + u * hh, p - s * hw + u * hh] for p in (p0, p1)], bone_, col, mat)

def spike(b, base, tip, r, bone_, c0, c1, mat=0, n=4):
    b.tube([V(base), V(tip)], [r, r * 0.06], bone_, lambda t, th, co: mix(c0, c1, t), n=n, mat=mat, capk=0.3)
    flat(b)

def stroke(b, p, q, w, nrm, bone_, h=0.014):
    """A glowing raised bar from p to q on a surface with normal nrm: dark red at the foot, bright on top."""
    p, q, nrm = V(p), V(q), V(nrm).normalized()
    d = (q - p).normalized()
    s = d.cross(nrm).normalized() * w / 2
    p, q = p - d * w * 0.3, q + d * w * 0.3
    ring = [p - s, q - s, q + s, p + s]
    top = [x + nrm * h + (c_ - x) * 0.25 for x, c_ in zip(ring, [(p + q) / 2] * 4)]
    loft(b, [ring, top], bone_, lambda i, j, co: mix(G_DARK, G_HOT, i), GLOW, caps=(False, True))

# The kit recalculates face directions after the build and then packs the atlas. Here, before packing: lone polygons
# get the direction they were built for, and the inward faces of the arcade (seen only through the bays, where a
# paint view would smear the far side's picture onto them) move to the unpainted twin materials.
_pack = Builder.pack_atlas

def pack_atlas(self):
    for f, n in KEEP:
        f.normal_update()
        if f.normal.dot(n) < 0:
            f.normal_flip()
    for f in self.bm.faces:
        if f.material_index not in (STONE, BONEM):
            continue
        c = f.calc_center_median()
        r = hypot(c.x, c.y)
        if 0.2 < r < 1.14 and c.z > Z_FL + 0.005:
            f.normal_update()
            if f.normal.z < 0.7 and (f.normal.x * c.x + f.normal.y * c.y) / r < -0.3:
                f.material_index = STONE_IN if f.material_index == STONE else BONE_IN
    _pack(self)

Builder.pack_atlas = pack_atlas

# ------------------------------------------------------------------ bones
def vbone(name, p, parent='root', d=Z * 0.15):
    bone(name, V(p), V(p) + V(d), parent)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
vbone('plat', (0, 0, 0.05))
vbone('steps', (1.2, 0, 0.0))
vbone('altar', (0, 0, Z_FL - 0.01))
vbone('braz', (0, 0, 0.50))
vbone('coals', (0, 0, 0.74))
vbone('runes', (0, 0, 0.0))
for i in range(len(FLAMES)):
    vbone('flame%d' % i, (FLAMES[i][0], FLAMES[i][1], 0.76))
for i, (k, r1) in enumerate(CHANNELS):
    vbone('chan%d' % i, P(0.33, BAY_A[k], 0.13), d=rad(BAY_A[k]) * 0.2)
for i, a in enumerate(PIER_A):
    vbone('pier%d' % i, P(R_P, a, 0.10))
    vbone('butt%d' % i, P(1.41, a, 0.06))
    vbone('pin%d' % i, P(R_P, a, Z_CAP - 0.06))
    vbone('skull%d' % i, P(1.08, a, Z_SK))
    vbone('eye%d' % i, P(1.18, a, Z_SK))
    vbone('garg%d' % i, P(R_SEAT, a, Z_BT))
for k in R8:
    c = bay(k)[0]
    vbone('arch%d' % k, c + Z * 1.09)
    vbone('course%d' % k, c + Z * (Z_WALL + 0.01))
    vbone('rail%d' % k, c + Z * (Z_WALL + 0.09))
for k in BANNERS:
    vbone('ban%d' % k, bay(k)[0] + Z * Z_BAN, d=-Z * 0.2)
for k in LOW_RAILS:
    vbone('lr%d' % k, bay(k)[0] + Z * 0.18)

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.01, 0.0), (1.36, 0.0), (1.36, 0.05), (0.01, 0.05)], 'root', lambda t, th, co: mix(ST_D, ST, 0.5), n=48, mat=BASE)
    for a in PIER_A:                                                        # the buttress feet
        loft(b, [rect(a, 1.25, 1.57, 0.165, 0.0), rect(a, 1.25, 1.57, 0.165, 0.10), rect(a, 1.27, 1.55, 0.145, 0.125)], 'root',
             lambda i, j, co: mix(ST_D, ST, 0.3 + 0.3 * i), BASE)
    def pcol(t, th, co):
        return stone(co, 0.3 if abs(co.z - 0.105) < 0.004 or co.z > 0.155 else 0.0)
    lathe(b, [(0.01, 0.05), (1.31, 0.05), (1.31, 0.105), (1.25, 0.105), (1.25, Z_FL), (0.01, Z_FL)], 'plat', pcol, n=48)
    # paving: rings of slabs, each its own polygon with its own tone
    for ri, (r0, r1, cnt) in enumerate(((0.28, 0.52, 8), (0.52, 0.78, 12), (0.78, 1.02, 16), (1.02, 1.245, 24))):
        for j in range(cnt):
            a0, a1 = 2 * pi * (j + 0.5 * (ri % 2)) / cnt, 2 * pi * (j + 1 + 0.5 * (ri % 2)) / cnt
            g = 0.012 / ((r0 + r1) / 2)
            am = (a0 + a1) / 2
            pts = [P(r0 + 0.006, a0 + g, Z_FL + 0.004), P(r1 - 0.006, a0 + g, Z_FL + 0.004), P(r1 - 0.006, am, Z_FL + 0.004),
                   P(r1 - 0.006, a1 - g, Z_FL + 0.004), P(r0 + 0.006, a1 - g, Z_FL + 0.004)]
            jj = min(j, cnt - 1 - j) if ri % 2 == 0 else j
            poly(b, pts, mix(FLOOR_D, FLOOR_C, 0.25 + 0.75 * hsh(ri, jj, 3.0)), 'plat', FLOOR, Z)
    # the front steps
    loft(b, lbox(1.18, 1.50, -0.30, 0.30, 0.0, 0.055), 'steps', sc_(0.1))
    loft(b, lbox(1.18, 1.41, -0.30, 0.30, 0.055, 0.108), 'steps', sc_(0.25))

def build_piers(b):
    for i, a in enumerate(PIER_A):
        nm = 'pier%d' % i
        loft(b, [sq(a, R_P, 0.145, 0.10), sq(a, R_P, 0.145, 0.26), sq(a, R_P, HP, 0.30), sq(a, R_P, HP, Z_CAP - 0.125)], nm,
             lambda k, j, co: stone(co, 0.1 * (k == 1)), caps=(False, False))
        loft(b, [sq(a, R_P, HP, Z_CAP - 0.13), sq(a, R_P, 0.142, Z_CAP - 0.10), sq(a, R_P, 0.142, Z_CAP - 0.03), sq(a, R_P, 0.12, Z_CAP)], nm,
             lambda k, j, co: mix(BONE_D, BONE, 0.25 + 0.25 * k), BONEM)
        loft(b, [sq(a, R_P, HP + 0.012, 0.50), sq(a, R_P, HP + 0.012, 0.55)], nm, lambda k, j, co: mix(BONE_D, TAN, 0.3 + 0.4 * k), BONEM)   # a pale band

def build_buttresses(b):
    for i, a in enumerate(PIER_A):
        nm = 'butt%d' % i
        loft(b, [rect(a, R_B0, R_B1, 0.125, 0.10), rect(a, R_B0 + 0.01, R_B1 - 0.02, 0.118, Z_BT - 0.055)], nm, sc_(), caps=(False, False))
        loft(b, [rect(a, R_B0 - 0.02, R_B1 + 0.005, 0.145, Z_BT - 0.06), rect(a, R_B0 - 0.02, R_B1 + 0.005, 0.145, Z_BT - 0.015), rect(a, R_B0, R_B1 - 0.015, 0.13, Z_BT)], nm,
             lambda k, j, co: mix(BONE_D, BONE, 0.3 + 0.25 * k), BONEM)
        u, t = rad(a), tan_(a)
        # the strut up to the main pier, and its bone-coloured coping
        ring = lambda r, z0, z1, w: [u * r - t * w + Z * z0, u * r + t * w + Z * z0, u * r + t * w + Z * z1, u * r - t * w + Z * z1]
        loft(b, [ring(1.12, 0.46, 0.74, 0.065), ring(1.31, 0.34, 0.50, 0.065)], nm, sc_())
        loft(b, [ring(1.12, 0.74, 0.78, 0.083), ring(1.31, 0.50, 0.54, 0.083)], nm, lambda k, j, co: mix(BONE_D, BONE, 0.35 + 0.2 * (j > 1)), BONEM)

def build_arches(b):
    cols = [-SPAN] + [HW * x for x in (-1, -0.8, -0.55, -0.28, 0, 0.28, 0.55, 0.8, 1)] + [SPAN]
    for k in R8:
        nm = 'arch%d' % k
        c, n, t = bay(k)
        rings = []
        for s in cols:
            z = arch_z(s)
            rings.append([c + t * s - n * 0.075 + Z * z, c + t * s + n * 0.075 + Z * z, c + t * s + n * 0.075 + Z * Z_WALL, c + t * s - n * 0.075 + Z * Z_WALL])
        loft(b, rings, nm, sc_())
        for sg in (1, -1):                                                  # the pale moulding round the opening, outside and inside
            b.tube([c + t * s + n * sg * 0.078 + Z * (arch_z(s) + 0.012) for s in cols[1:-1]], [(0.034, 0.02)] * (len(cols) - 2), nm,
                   lambda t_, th, co: mix(BONE_D, TAN, 0.35 + 0.5 * ss(-0.3, 0.9, sin(th))), n=4, up=n * sg, mat=BONEM, capk=0.2)
            flat(b)
        if k in BANNERS:                                                    # the banner's rod
            bar(b, c + t * -0.14 + Z * (Z_BAN + 0.005), c + t * 0.14 + Z * (Z_BAN + 0.005), 0.011, 0.011, nm, IRON_L)

def build_course(b):
    for k in R8:
        nm = 'course%d' % k
        loft(b, [brect(k, -0.30, 0.30, -0.095, 0.095, Z_WALL - 0.005), brect(k, -0.30, 0.30, -0.095, 0.095, Z_WALL + 0.04)], nm,
             lambda i, j, co: mix(BONE_D, TAN, 0.3 + 0.4 * i), BONEM)
        c, n, t = bay(k)
        for sg in (1, -1):                                                  # two femurs end to end
            p0, p1 = c + t * sg * 0.025 + Z * (Z_WALL + 0.07), c + t * sg * 0.275 + Z * (Z_WALL + 0.07)
            ts = (0.0, 0.10, 0.22, 0.5, 0.78, 0.90, 1.0)
            rs = (0.040, 0.044, 0.028, 0.026, 0.028, 0.044, 0.040)
            b.tube([p0.lerp(p1, x) for x in ts], rs, nm, lambda t_, th, co: mix(BONE_D, BONE_L, ss(-0.8, 0.9, sin(th))), n=6, mat=BONEM, capk=0.5)

def bat(b, o, n, t, bone_):
    """An iron bat with spread wings at o, in the plane of t and Z."""
    b.blob(o + Z * 0.03, Z * 0.045, 0.024, 0.022, bone_, lambda t_, th, co: mix(IRON, IRON_L, t_), up=n, n=5, k=3, mat=IRONM)
    b.blob(o + Z * 0.085, Z * 0.022, 0.02, 0.02, bone_, IRON_L, up=n, n=5, k=3, mat=IRONM)
    for s in (1, -1):
        spike(b, o + t * s * 0.012 + Z * 0.095, o + t * s * 0.028 + Z * 0.135, 0.009, bone_, IRON, IRON_L, IRONM, 3)
        out = [(0.012, 0.01), (0.06, 0.075), (0.165, 0.05), (0.125, 0.012), (0.135, -0.035), (0.085, -0.008), (0.065, -0.04), (0.02, -0.012)]
        ring = lambda e: [o + t * s * y + Z * (z + 0.035) + n * e for y, z in out]
        loft(b, [ring(-0.009), ring(0.009)], bone_, lambda i, j, co: mix(IRON, IRON_L, 0.25 + 0.6 * (j in (1, 2))), IRONM)
    spike(b, o + Z * 0.10, o + Z * 0.19, 0.012, bone_, IRON, IRON_L, IRONM, 4)

def build_rails(b):
    z0, z1 = Z_WALL + 0.115, Z_WALL + 0.225
    for k in R8:
        nm = 'rail%d' % k
        c, n, t = bay(k)
        for z in (z0, z1):
            bar(b, c + t * -0.275 + Z * z, c + t * 0.275 + Z * z, 0.010, 0.010, nm, IRON_L)
        for j, s in enumerate((-0.26, -0.13, 0.0, 0.13, 0.26)):
            bar(b, c + t * s + Z * (Z_WALL + 0.09), c + t * s + Z * z1, 0.010, 0.010, nm, IRON, up=n)
            if not (k in BATS and j == 2):
                spike(b, c + t * s + Z * z1, c + t * s + Z * (z1 + (0.14 if j % 2 == 0 else 0.10)), 0.022, nm, IRON, IRON_L, IRONM)
        for j, s in enumerate((-0.195, -0.065, 0.065, 0.195)):               # scrolls
            sg = 1 if j % 2 == 0 else -1
            m = c + t * s + Z * ((z0 + z1) / 2)
            pts = [m + (t * sg * cos(th) + Z * sin(th)) * (0.046 - 0.0052 * q) for q, th in enumerate([-pi / 2 + 0.72 * q for q in range(8)])]
            b.tube(pts, [0.008] * len(pts), nm, IRON_L, n=3, up=n, mat=IRONM, capk=0.3)
        if k in BATS:
            bat(b, c + Z * z1, n, t, nm)
    for k in LOW_RAILS:
        nm = 'lr%d' % k
        c, n, t = bay(k)
        for z in (0.215, 0.38):
            bar(b, c + t * -0.275 + Z * z, c + t * 0.275 + Z * z, 0.011, 0.011, nm, IRON_L)
        for j in range(6):
            s = -0.20 + 0.08 * j
            bar(b, c + t * s + Z * Z_FL, c + t * s + Z * 0.38, 0.010, 0.010, nm, IRON, up=n)
            spike(b, c + t * s + Z * 0.38, c + t * s + Z * 0.475, 0.020, nm, IRON, IRON_L, IRONM)

def build_pinnacles(b):
    for i, a in enumerate(PIER_A):
        nm = 'pin%d' % i
        loft(b, [sq(a, R_P, 0.10, Z_CAP - 0.01), sq(a, R_P, 0.10, Z_CAP + 0.055), sq(a, R_P, 0.085, Z_CAP + 0.075)], nm, sc_(0.1), caps=(False, True))
        loft(b, [sq(a, R_P, 0.078, Z_CAP + 0.07), sq(a, R_P, 0.056, Z_CAP + 0.20), sq(a, R_P, 0.010, Z_CAP + 0.50)], nm,
             lambda k, j, co: mix(BLACK, ST, 0.15 + 0.5 * (j == 1) + 0.15 * k), caps=(False, True))
        b.blob(P(R_P, a, Z_CAP + 0.495), Z * 0.02, 0.022, 0.022, nm, IRON_L, up=X, n=5, k=3, mat=IRONM)
        spike(b, P(R_P, a, Z_CAP + 0.50), P(R_P, a, Z_CAP + 0.62), 0.016, nm, IRON, IRON_L, IRONM)

def skull(b, m, r, bn, en):
    """A skull of radius r facing local +x: cranium, brow, cheekbones, dark sockets with glowing eyes, nose hole, a row
    of teeth in a dark gap, and the jaw."""
    bc = lambda t, th, co: mix(BONE_D, BONE, ss(-0.7, 0.8, sin(th)) * (0.55 + 0.45 * t))
    with moved(b, m):
        b.blob(V((0, 0, 0.15 * r)), V((r, 0, 0)), 0.95 * r, 0.95 * r, bn, bc, up=Z, n=10, k=7, mat=BONEM)
        prof = [(-0.25, 0.90, 0.56), (-0.58, 0.92, 0.50), (-0.62, 0.83, 0.46), (-0.84, 0.83, 0.44), (-0.88, 0.90, 0.42), (-1.08, 0.84, 0.34)]
        loft(b, [[(-0.3 * r, -hy * r, z * r), (x1 * r, -hy * r, z * r), (x1 * r, hy * r, z * r), (-0.3 * r, hy * r, z * r)] for z, x1, hy in prof], bn,
             lambda i, j, co: BLACK if i in (2, 3) and j in (1, 2) else mix(BONE_D, BONE, 0.35 + 0.35 * (j in (1, 2))), BONEM)
        for q in range(6):                                                  # teeth
            y = (q - 2.5) * 0.145 * r
            loft(b, lbox(0.83 * r, 0.905 * r, y - 0.058 * r, y + 0.058 * r, -0.83 * r, -0.63 * r), bn, lambda i, j, co: mix(BONE, BONE_L, i), BONEM)
        b.tube([(0.74 * r, -0.64 * r, 0.10 * r), (0.87 * r, -0.32 * r, 0.24 * r), (0.90 * r, 0, 0.17 * r), (0.87 * r, 0.32 * r, 0.24 * r), (0.74 * r, 0.64 * r, 0.10 * r)],
               [0.105 * r] * 5, bn, lambda t, th, co: mix(BONE_D, BONE_L, ss(-0.4, 0.9, sin(th))), n=5, up=Z, mat=BONEM, capk=0.4)   # brow
        b.tube([(0.90 * r, 0, 0.16 * r), (0.95 * r, 0, -0.20 * r)], [(0.09 * r, 0.07 * r), (0.11 * r, 0.06 * r)], bn, BONE, n=4, up=X, mat=BONEM, capk=0.3)
        flat(b)
        loft(b, [[(x, -0.11 * r, -0.50 * r), (x, 0.11 * r, -0.50 * r), (x, 0, -0.24 * r)] for x in (0.78 * r, 0.94 * r)], bn, BLACK, DARK)      # nose hole
        for s in (1, -1):
            b.blob(V((0.76 * r, s * 0.54 * r, -0.31 * r)), V((0.15 * r, 0, 0)), 0.17 * r, 0.12 * r, bn, bc, up=Z, n=6, k=3, mat=BONEM)       # cheekbone
            y0, y1 = sorted((s * 0.15 * r, s * 0.63 * r))
            loft(b, lbox(0.60 * r, 0.885 * r, y0, y1, -0.24 * r, 0.13 * r), bn, BLACK, DARK)                                             # socket
            b.blob(V((0.885 * r + 0.006, s * 0.39 * r, -0.05 * r)), V((0.016, 0, 0)), 0.155 * r, 0.155 * r, en,
                   lambda t, th, co: mix(G_RED, G_CORE, ss(0.3, 0.9, t)), up=Z, n=6, k=3, mat=GLOW)

def build_skulls(b):
    for i, a in enumerate(PIER_A):
        skull(b, Matrix.Translation(P(1.18, a, Z_SK)) @ Rz(a), 0.125, 'skull%d' % i, 'eye%d' % i)

def gargoyle(b, m, bn):
    """A crouching stone gargoyle facing local +x: body, horned head with an open jaw and red eyes, legs, tail and two
    half-spread wings with thickness."""
    col = lambda t, th, co: mix(GARG_D, GARG, ss(-0.5, 0.9, sin(th)) * (0.6 + 0.4 * t))
    dark = lambda t, th, co: mix(GARG_D, GARG, 0.3 + 0.3 * abs(cos(th)))
    with moved(b, m):
        b.tube([(-0.11, 0, 0.10), (-0.06, 0, 0.21), (0.03, 0, 0.31), (0.07, 0, 0.37)], [(0.115, 0.10), (0.11, 0.095), (0.085, 0.075), (0.05, 0.05)], bn, col, n=8, up=X, capk=0.4)
        flat(b)
        for q in range(3):                                                  # spines down the back
            p = V((-0.10 + 0.045 * q, 0, 0.26 + 0.045 * q))
            spike(b, p, p + V((-0.07, 0, 0.045)), 0.022, bn, GARG_D, GARG, n=3)
        b.tube([(-0.17, 0, 0.07), (-0.25, 0.05, 0.04), (-0.26, 0.11, 0.10)], [0.034, 0.024, 0.006], bn, dark, n=4, capk=0.3)
        flat(b)
        b.blob(V((0.13, 0, 0.43)), V((0.085, 0, -0.018)), 0.066, 0.062, bn, col, up=Z, n=8, k=4)
        flat(b)
        b.tube([(0.16, 0, 0.425), (0.245, 0, 0.405)], [(0.040, 0.027), (0.023, 0.015)], bn, col, n=4, up=Z, capk=0.4); flat(b)      # snout
        b.tube([(0.12, 0, 0.385), (0.235, 0, 0.355)], [(0.04, 0.015), (0.018, 0.008)], bn, dark, n=4, up=Z, capk=0.4); flat(b)      # open jaw
        for s in (1, -1):
            spike(b, (0.10, s * 0.04, 0.47), (-0.02, s * 0.085, 0.575), 0.022, bn, GARG_D, GARG)                                # horn
            spike(b, (0.09, s * 0.055, 0.44), (0.03, s * 0.145, 0.49), 0.022, bn, GARG_D, GARG, n=3)                            # ear
            b.blob(V((0.196, s * 0.036, 0.452)), V((0.012, 0, 0)), 0.014, 0.013, bn, G_HOT, up=Z, n=4, k=2, mat=GLOW)
            b.tube([(0.04, s * 0.085, 0.31), (0.11, s * 0.105, 0.18), (0.095, s * 0.09, 0.03)], [0.043, 0.031, 0.032], bn, col, n=5, capk=0.4); flat(b)
            b.blob(V((-0.06, s * 0.115, 0.125)), V((0.075, 0, 0.03)), 0.06, 0.088, bn, col, up=Z, n=6, k=3); flat(b)
            b.tube([(-0.03, s * 0.125, 0.03), (0.07, s * 0.13, 0.022)], [0.032, 0.024], bn, dark, n=4, capk=0.4); flat(b)
            o = V((-0.02, s * 0.07, 0.34))
            u = V((-0.35, s * 0.94, 0)).normalized()
            nrm = u.cross(Z)
            w3 = lambda p: o + u * p[0] + Z * p[1]
            S0, WR, T1, T2, T3, B0 = (0.0, 0.0), (0.09, 0.27), (0.38, 0.23), (0.35, 0.03), (0.20, -0.12), (0.0, -0.13)
            pull = lambda p, q, k: tuple(((p[j] + q[j]) / 2) * (1 - k) + WR[j] * k for j in (0, 1))
            out = [S0, WR, T1, pull(T1, T2, 0.30), T2, pull(T2, T3, 0.30), T3, pull(T3, B0, 0.25), B0]
            tone = [0.9, 1.0, 0.7, 0.4, 0.7, 0.4, 0.7, 0.4, 0.8]
            loft(b, [[w3(p) + nrm * e for p in out] for e in (-0.016, 0.016)], bn, lambda i, j, co: mix(GARG_D, GARG, tone[j]))
            b.tube([w3(S0), w3((0.03, 0.15)), w3(WR)], [0.036, 0.028, 0.022], bn, col, n=4, capk=0.4); flat(b)
            for T in (T1, T2):
                b.tube([w3(WR), w3(T)], [0.02, 0.008], bn, col, n=3, capk=0.3); flat(b)

def build_gargoyles(b):
    for i, a in enumerate(PIER_A):
        gargoyle(b, Matrix.Translation(P(R_SEAT, a, Z_BT)) @ Rz(a) @ Matrix.Scale(0.62, 4), 'garg%d' % i)

def build_banners(b):
    for k in BANNERS:
        nm = 'ban%d' % k
        c, n, t = bay(k)
        cols = [-0.105, -0.052, 0.0, 0.052, 0.105]
        rows = [Z_BAN, Z_BAN - 0.14, Z_BAN - 0.28]
        def pt(s, z, e, k=k):
            wave = 0.012 * sin(9 * (Z_BAN - z) + 2.0 * sym(k)) * ss(Z_BAN, Z_BAN - 0.18, z)
            return c + t * s + n * (wave + e + 0.006 * cos(30 * s)) + Z * z
        rings = [[pt(s, z, 0.008) for s in cols] + [pt(s, z, -0.008) for s in reversed(cols)] for z in rows]
        low = [Z_BAN - 0.50 + 0.11 * hsh(sym(k), abs(j - 2), 1.0) + 0.05 * (j % 2) for j in range(5)]
        rings.append([pt(s, z, 0.008) for s, z in zip(cols, low)] + [pt(s, z, -0.008) for s, z in zip(reversed(cols), reversed(low))])
        def ccol(i, j, co):
            jj = j if j < 5 else 9 - j
            return mix(mix(CLOTH, CLOTH_D, 0.2 + 0.55 * (jj % 2)), CLOTH_D, 0.22 * i)
        loft(b, rings, nm, ccol, CLOTHM)

def glyph(b, o, e1, e2, nrm, seed):
    """Three glowing strokes between the nodes of a 3 x 3 grid at o spanned by e1 and e2."""
    node = lambda ix, iy: o + e1 * ix + e2 * iy + nrm * 0.0005
    cur = (int(3 * hsh(seed, 1.0)) - 1, 1 if hsh(seed, 2.0) > 0.5 else -1)
    seen = [cur]
    for q in range(3):
        opts = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x, y) not in seen and abs(y - cur[1]) + abs(x - cur[0]) > 1]
        nxt = opts[int(hsh(seed, q, 3.0) * len(opts)) % len(opts)]
        stroke(b, node(*cur), node(*nxt), 0.017, nrm, 'runes')
        seen.append(nxt)
        cur = nxt

def build_altar(b):
    ac = lambda lift: (lambda i, j, co: mix(stone(co, lift), FLOOR_C, 0.25))
    for h, z0, z1, lift in ((0.34, Z_FL - 0.01, 0.22, 0.0), (0.28, 0.22, 0.28, 0.1), (0.22, 0.28, 0.46, 0.0)):
        loft(b, lbox(-h, h, -h, h, z0, z1), 'altar', ac(lift), STONE_IN, caps=(False, True))
    loft(b, [lbox(-0.235, 0.235, -0.235, 0.235, 0.455, 0.455)[0], lbox(-0.25, 0.25, -0.25, 0.25, 0.475, 0.505)[0],
             lbox(-0.25, 0.25, -0.25, 0.25, 0.475, 0.505)[1], lbox(-0.235, 0.235, -0.235, 0.235, 0.52, 0.52)[0]], 'altar', ac(0.3), STONE_IN, caps=(False, True))
    for q in range(4):                                                      # runes on the four sides and on top
        n, t = rad(q * pi / 2), tan_(q * pi / 2)
        for j, s in enumerate((-0.135, 0.0, 0.135)):
            glyph(b, n * 0.22 + t * s + Z * 0.37, t * 0.036, Z * 0.05, n, 10.0 * q + j)
        d = rad(q * pi / 2 + pi / 4)
        glyph(b, d * 0.245 + Z * 0.52, tan_(q * pi / 2 + pi / 4) * 0.034, d * 0.034, Z, 50.0 + q)
    # the brazier: three legs, a bowl with a band and rim spikes
    for q in range(3):
        a = (q * 120 + 60) * D
        b.tube([P(0.125, a, 0.515), P(0.10, a, 0.60), P(0.05, a, 0.655)], [0.017, 0.014, 0.014], 'braz', IRON_L, n=4, mat=IRONM, capk=0.3)
        flat(b)
    lathe(b, [(0.03, 0.635), (0.115, 0.665), (0.155, 0.735), (0.16, 0.795), (0.138, 0.795), (0.125, 0.745), (0.03, 0.70)], 'braz',
          lambda t, th, co: mix(IRON, IRON_L, 0.3 + 0.5 * ss(0.64, 0.80, co.z)), n=10, mat=IRONM)
    lathe(b, [(0.15, 0.725), (0.17, 0.725), (0.17, 0.75), (0.15, 0.75)], 'braz', IRON_L, n=10, mat=IRONM)
    for q in range(6):
        a = q * 60 * D
        spike(b, P(0.15, a, 0.785), P(0.185, a, 0.90), 0.02, 'braz', IRON, IRON_L, IRONM)

def build_glow(b):
    def coal(t, th, co):
        c = mix(G_DARK, mix(G_RED, G_CORE, ss(0.06, 0.0, hypot(co.x, co.y))), ss(0.2, 0.9, t))
        return mix(c, G_DARK, 0.6 * ss(0.6, 0.8, hsh(round(co.x * 30), round(co.y * 30), 5.0)))
    b.blob(V((0, 0, 0.765)), Z * 0.035, 0.128, 0.128, 'coals', coal, up=X, n=10, k=4, mat=GLOW)
    for i, (dx, dy, h, r, ph) in enumerate(FLAMES):
        p = V((dx, dy, 0.76))
        b.tube([p, p + V((0.014, 0.008, h * 0.40)), p + V((-0.02, -0.01, h * 0.76)), p + V((0.01, 0.012, h))], [r * 0.85, r, r * 0.55, 0.004], 'flame%d' % i,
               lambda t, th, co: mix(mix(G_CORE, G_HOT, ss(0.10, 0.5, t)), G_RED, ss(0.55, 1.0, t)), n=6, k=5, mat=GLOW, capk=0.3)
    for i, (k, r1) in enumerate(CHANNELS):                                  # floor channels: a dark groove and a glowing bead in it
        u, t = rad(BAY_A[k]), tan_(BAY_A[k])
        zf = Z_FL + 0.004
        poly(b, [u * 0.33 - t * 0.05 + Z * (zf + 0.002), u * (r1 + 0.03) - t * 0.05 + Z * (zf + 0.002),
                 u * (r1 + 0.03) + t * 0.05 + Z * (zf + 0.002), u * 0.33 + t * 0.05 + Z * (zf + 0.002)], BLACK, 'plat', DARK, Z)
        rs = [0.335, 0.335 + (r1 - 0.335) * 0.33, 0.335 + (r1 - 0.335) * 0.66, r1]
        sect = [(-0.032, 0.0), (-0.013, 0.017), (0.013, 0.017), (0.032, 0.0)]
        loft(b, [[u * r + t * y + Z * (zf + 0.002 + z) for y, z in sect] for r in rs], 'chan%d' % i,
             lambda q, j, co: mix(G_HOT, G_RED, 0.25 * q) if j in (1, 2) else G_DARK, GLOW)

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                # nothing below the ground or outside the footprint
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_base(b)
    build_piers(b)
    build_buttresses(b)
    build_arches(b)
    build_course(b)
    build_rails(b)
    build_pinnacles(b)
    build_skulls(b)
    build_gargoyles(b)
    build_banners(b)
    build_altar(b)
    build_glow(b)

# ------------------------------------------------------------------ clips
NF = len(FLAMES)
ALL = [n for n in BONES if n != 'root']
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in ALL}, {n: (1.0, 1.0, 1.0) for n in ALL}

def axis_rot(ang, ax):
    return Matrix.Rotation(ang, 4, V(ax))

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, fl in enumerate(FLAMES):
        ph = fl[4]
        h = 1 + 0.30 * sin(2 * w + ph) + 0.14 * sin(5 * w + 2 * ph)
        g = 1 + 0.12 * sin(3 * w + ph + 1.0)
        sc['flame%d' % i] = (g, h, g)
        fk['flame%d' % i] = (Rx(9 * D * sin(w + ph)) @ Ry(7 * D * sin(2 * w + 1.7 * ph + 0.6)), (0, 0, 0))
    sc['coals'] = uni(1 + 0.05 * sin(2 * w + 0.4))
    sc['runes'] = uni(1.004 + 0.014 * sin(w))
    for i in range(len(CHANNELS)):
        p = 1 + 0.16 * sin(w - 0.8 + 0.3 * i)
        sc['chan%d' % i] = (p, 1.0, p)
    for i in R8:
        sc['eye%d' % i] = uni(1 + 0.10 * sin(w + 0.8 * i))
    for k in BANNERS:
        t = bay(k)[2]
        fk['ban%d' % k] = (axis_rot(5 * D * sin(w + 1.3 * k), t) @ Rz(2.5 * D * sin(w + 0.9 * k + 1.0)), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def rise(f, t0, dur, over=1.03):
    return (1.0, curve([(t0, 0.01, 's'), (t0 + dur * 0.8, over, 'o'), (t0 + dur, 1.0, 's')], f), 1.0)

def pop(fk, sc, n, f, t0, dur, z=0.08, over=1.07):
    """Until t0 the part waits as a speck inside the base; then it grows in place."""
    if f < t0:
        fk[n] = (I4, (0, 0, z - BONES[n][0].z))
        sc[n] = OFF
    else:
        sc[n] = uni(grow(f, t0, dur, 0.02, over))

def construct(f):
    fk, sc = rest()
    def late(n, t0, dur, z):                                                # waits as a speck, then rises from its foot
        if f < t0:
            fk[n] = (I4, (0, 0, z - BONES[n][0].z))
            sc[n] = OFF
        else:
            sc[n] = rise(f, t0, dur)
    sc['plat'] = rise(f, 0, 7, 1.0)
    late('steps', 4, 7, 0.02)
    for i in R8:
        late('pier%d' % i, 8 + 2 * i, 10, 0.03)
        late('butt%d' % i, 12 + 2 * i, 9, 0.06)
        pop(fk, sc, 'arch%d' % i, f, 30 + 0.9 * i, 7)
        pop(fk, sc, 'course%d' % i, f, 37 + 0.7 * i, 6)
        pop(fk, sc, 'rail%d' % i, f, 41 + 0.7 * i, 6, over=1.12)
        pop(fk, sc, 'pin%d' % i, f, 45 + 0.7 * i, 6, over=1.12)
        pop(fk, sc, 'skull%d' % i, f, 49 + 0.6 * i, 6, over=1.15)
        pop(fk, sc, 'garg%d' % i, f, 52 + 0.6 * i, 7, z=0.06, over=1.1)
        pop(fk, sc, 'eye%d' % i, f, 66 + 0.3 * i, 3.5, over=1.25)
    for k in LOW_RAILS:
        pop(fk, sc, 'lr%d' % k, f, 43 + 0.6 * k, 6)
    for k in BANNERS:                                                       # banners unroll from their rods
        t0 = 55 + 0.5 * k
        if f < t0:
            pop(fk, sc, 'ban%d' % k, f, t0, 1)
        else:
            sc['ban%d' % k] = (1.0, curve([(t0, 0.02, 's'), (t0 + 6, 1.06, 'o'), (t0 + 8, 1.0, 's')], f), 1.0)
    late('altar', 26, 12, 0.03)
    pop(fk, sc, 'braz', f, 46, 7, z=0.30)
    pop(fk, sc, 'coals', f, 60, 4, z=0.30)
    for i in range(NF):
        t0 = 62 + 1.5 * i
        if f < t0:
            pop(fk, sc, 'flame%d' % i, f, t0, 1, z=0.30)
        else:
            g = curve([(t0, 0.3, 's'), (t0 + 4, 1.0, 's')], f)
            sc['flame%d' % i] = (g, curve([(t0, 0.02, 's'), (t0 + 5, 1.25, 'o'), (t0 + 8, 1.0, 's')], f), g)
    if f < 64:                                                              # the runes wait in the base, then rise out of the altar's faces
        fk['runes'] = (I4, (0, 0, 0.03))
        sc['runes'] = OFF
    else:
        sc['runes'] = uni(curve([(64, 0.93, 's'), (69, 1.0, 's')], f))
    for i in range(len(CHANNELS)):                                          # the channels run out from the altar
        t0 = 65 + 0.5 * i
        if f < t0:
            fk['chan%d' % i] = (I4, (0, 0, -0.10))
            sc['chan%d' % i] = OFF
        else:
            sc['chan%d' % i] = (1.0, curve([(t0, 0.01, 's'), (t0 + 5.5, 1.0, 's')], f), 1.0)
    return fk, planted, sc

NOTE = ('The stone is near-black charcoal and must stay as dark as rendered, never pale or mid-grey; only the skulls, bones, pier caps and '
        'mouldings are pale bone. This is an open, roofless arcade: the pointed arches are open and the grey background shows through them '
        'exactly as in the render, so leave every opening grey and paint nothing into it. The red banners, the iron railings, the paved floor, '
        'the altar, the flame and the red eyes stay exactly as rendered: keep their shapes and paint no red glow or halo onto the stone or the '
        'skulls round them. Add no parts, no ground, no roof, no dome, no banners on poles, no extra skulls or gargoyles. ')
UNIT = dict(
    slug='necromancy_sanctum',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/necromancy_sanctum_idle.png',
    describe='an open, roofless gothic vampire sanctum: an octagonal arcade on a round stepped platform of near-black charcoal stone blocks; eight square piers with pale bone-coloured caps, each with a large pale skull with glowing red eyes on its outer face and a black pointed pinnacle on top; open pointed arches with pale mouldings from pier to pier, a course of long pale bones on top of the arches and black wrought iron scroll railings with spikes and iron bats above it; tattered dark red banners hanging in the arches; low square buttress piers with pale caps in front of the main piers, joined to them by sloping bone-capped struts, with a dark grey stone gargoyle crouching on each; in the middle a stepped square altar with red runes and an iron brazier with a red flame',
    paint_style='hand-painted dark gothic fantasy look: near-black charcoal stone blocks with clear mortar joints, thin lighter worn edges and cracks; ivory bone-coloured skulls, long bones, caps and mouldings with brown shading; dark grey carved stone gargoyles with ribs and claws; black wrought iron; dark crimson cloth. Very dark values with strong contrast between the dark stone and the pale bone. Matte stone, nothing shiny, no moss, no bright colours besides the red.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
