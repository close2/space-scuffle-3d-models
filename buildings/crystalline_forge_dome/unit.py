"""Crystalline Forge Dome (cosmic_enclave research building, footprint 3 x 3 cells = 3 x 3 m): a squat silver dome on a
round plinth and a low wall with arched vents and glowing canisters, a violet band, eight heavy silver ribs with violet
inlays and diamond gems that run from feet at the footprint's edge to an eight-sided collar round a crater in the roof,
out of which a large cluster of violet crystals grows; smaller clusters break through the shell in six places (not
evenly: as in the artwork), and a barrel-vaulted porch with a rune band and a keystone gem faces +X.
Run: ../../kit/unit.sh buildings/crystalline_forge_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
The crystals, gems, canisters and inlays are unpainted materials that take their tones from vertex colours.
Idle: the crystals breathe out of phase, the main crystal twists a little, pulses run round the gems and the clusters,
the crater glow swells. Construct: the wall rises from the plinth, the dome swells out of it, the ribs grow from their
feet one by one, the porch pushes out, canisters light, then the crystals grow out of the crater, the small clusters
burst through the shell and the gems light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import hypot, acos, floor

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.64, 0.66, 0.73); SILVER_L = L(0.86, 0.87, 0.91); SILVER_D = L(0.38, 0.41, 0.53); DARK = L(0.17, 0.14, 0.26)
WALL = L(0.72, 0.71, 0.73); WALL_D = L(0.46, 0.46, 0.53)
PUR = L(0.50, 0.28, 0.74); PUR_L = L(0.70, 0.48, 0.92); PUR_D = L(0.30, 0.16, 0.50)
CR_DEEP = L(0.36, 0.18, 0.78); CR_MID = L(0.68, 0.24, 0.92); CR_BRIGHT = L(0.86, 0.58, 1.0); CR_CORE = L(1.0, 0.55, 0.96)
GEM_D = L(0.50, 0.16, 0.82); GEM_L = L(0.90, 0.58, 1.0)
PLATE, CRYSTAL, GEM, HOT, INLAY = range(5)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.5),
    dict(name='Crystal', emit=0.30, rough=0.22, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.85, rough=0.25, paint=False),                        # gems, canisters, crater glow, cracks
    dict(name='Hot', color=L(0.93, 0.74, 1.0), emit=1.2, rough=0.3),             # the door's glowing lines
    dict(name='Inlay', emit=0.22, rough=0.3, coat=0.4, paint=False),             # violet enamel: band, rib inlays, runes
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
LIGHT = (V((cos(-150 * D), sin(-150 * D), 0)) * 0.8 + Z * 0.6).normalized()     # the artwork's light: from the viewer's upper left

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
R_PL = 1.42                        # plinth radius; the ribs' feet reach the footprint's edge
R_WALL, Z_WALL = 1.26, 0.42        # wall radius and top
RD, ZB, HD, EXP = 1.22, 0.47, 0.60, 0.72   # the dome: r = RD cos(u)^EXP (full shoulders), z = ZB + HD sin u
R_CR = 0.50                        # the shell ends here, at the crater's collar
TIP = 1.95                         # the main crystal's point
RIBS = [(22.5 + 45 * i) * D for i in range(8)]
NR = len(RIBS)
SECT = [45 * i * D for i in range(1, 8)]          # the wall sectors between ribs, except the door's at 0
RIB_OFF, RIB_K = 0.035, 26
# small clusters breaking through the shell: (angle in degrees, radius, size, crystals)
CLUSTERS = [(-88, 0.86, 1.05, 5), (-133, 0.80, 1.0, 4), (176, 0.72, 0.8, 4), (2, 0.72, 0.85, 4), (48, 0.74, 0.95, 5), (98, 0.84, 0.9, 4)]
NC = len(CLUSTERS)
# the crater's crown: (angle in degrees, distance of the foot from the axis, lean in degrees, height, radius)
CROWN = [(-150, 0.20, 27, 0.66, 0.105), (30, 0.20, 28, 0.64, 0.105), (-98, 0.22, 36, 0.48, 0.09), (-22, 0.22, 35, 0.46, 0.09),
         (148, 0.20, 30, 0.56, 0.09), (84, 0.20, 31, 0.58, 0.095), (-60, 0.24, 42, 0.36, 0.078)]
RIM = [(-5 + 36 * i + 14 * (hsh(i, 1) - 0.5), 0.30, 50 + 12 * hsh(i, 2), 0.22 + 0.12 * hsh(i, 3), 0.052 + 0.02 * hsh(i, 4)) for i in range(10)]

def dome_u(r):
    return acos(min(1.0, r / RD) ** (1 / EXP))

def dome_n(u):
    """The shell's outward normal in (r, z) at u."""
    nr, nz = HD * cos(u), RD * EXP * cos(u) ** (EXP - 1) * sin(u)
    k = hypot(nr, nz)
    return nr / k, nz / k

def dome_z(r):
    return ZB + HD * sin(dome_u(r))

def surf(a, r, off=0.0):
    """Point on the dome's shell at angle a and radius r, moved off along the outward normal, and that normal."""
    u = dome_u(r)
    nr, nz = dome_n(u)
    n = rad(a) * nr + Z * nz
    return P(r, a, ZB + HD * sin(u)) + n * off, n

ZC = dome_z(R_CR)                  # height of the crater's edge

def rib_path(a):
    """A rib's centre line from its foot over the band and the dome to the collar: points, (half width, half
    thickness) and outward normals."""
    keys = [(1.47, 0.10, 0.135, 0.07), (1.42, 0.24, 0.135, 0.07), (1.35, 0.40, 0.13, 0.065), (1.32, 0.50, 0.125, 0.06)]
    u0, u1 = 0.16, dome_u(0.60)
    for i in range(9):
        u = u0 + (u1 - u0) * i / 8
        nr, nz = dome_n(u)
        keys.append((RD * cos(u) ** EXP + nr * RIB_OFF, ZB + HD * sin(u) + nz * RIB_OFF, 0.118, 0.058))
    pts = cr([P(r, a, z) for r, z, _, _ in keys], RIB_K)
    rads = cr([V((w, t)) for _, _, w, t in keys], RIB_K)
    up = (rad(a) * 0.7 + Z * 0.7).normalized()
    nrm = []
    for j in range(RIB_K):
        tg = (pts[min(j + 1, RIB_K - 1)] - pts[max(j - 1, 0)]).normalized()
        nrm.append((up - tg * up.dot(tg)).normalized())
    return pts, rads, nrm

def rib_gem(a):
    """Where a rib's diamond gem sits (on the band): point on the rib's face, normal and direction along the rib."""
    pts, rads, nrm = rib_path(a)
    j = min(range(RIB_K // 2), key=lambda j: abs(pts[j].z - 0.50))
    return pts[j] + nrm[j] * rads[j][1], nrm[j], (pts[j + 1] - pts[j - 1]).normalized()

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('wall', (0, 0, 0.06), (0, 0, 0.26), 'root')
bone('cans', (0, 0, 0.22), (0, 0, 0.32), 'wall')
bone('dome', (0, 0, 0.30), (0, 0, 0.50), 'wall')      # children of the wall lie squashed inside the plinth until it rises
bone('pit', (0, 0, ZC - 0.09), (0, 0, ZC + 0.01), 'dome')
for i, a in enumerate(RIBS):
    bone('rib%d' % i, P(1.36, a, 0.08), P(1.46, a, 0.08), 'root')
    p, n, _ = rib_gem(a)
    bone('gem%d' % i, p - n * 0.03, p + n * 0.07, 'rib%d' % i)
bone('porch', (1.0, 0, 0.2), (1.1, 0, 0.2), 'wall')
bone('pgem', (1.40, 0, 0.745), (1.50, 0, 0.745), 'porch')
bone('doorglow', (1.31, 0, 0.3), (1.41, 0, 0.3), 'porch')
bone('core', (0, 0, ZC - 0.16), (0, 0, ZC + 0.04), 'dome')
for k in range(3):
    bone('crown%d' % k, (0, 0, ZC - 0.14), (0, 0, ZC + 0.06), 'dome')
bone('rim', (0, 0, ZC - 0.12), (0, 0, ZC + 0.08), 'dome')
for k, (a, r, _, _) in enumerate(CLUSTERS):
    p, n = surf(a * D, r)
    bone('cl%d' % k, p - n * 0.09, p + n * 0.05, 'dome')

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def poly(b, pts, cols, bone_, mat):
    """A flat-shaded polygon with its own vertices and a colour per corner (or one colour)."""
    pts = [V(p) for p in pts]
    if not isinstance(cols, list):
        cols = [cols] * len(pts)
    u = (pts[1] - pts[0]).normalized()
    n = u.cross(pts[2] - pts[0]).normalized()
    v = n.cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)

def loft(b, rings, color, bone_, mat=0, closed=True, smooth=True):
    """Quads between successive rings of points (all rings equally long; closed: each ring is a loop).
    color is a linear RGB tuple or fn(ring index, point index, position)."""
    rings = [[V(p) for p in r] for r in rings]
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
            b.charts[-1][2][-1].smooth = smooth

def gem(b, p, n, up, a, c, frame_bone, gem_bone, frame=SILVER):
    """A glowing diamond-shaped gem, a across and c along `up` (half sizes), in a raised silver setting on a surface
    through p with normal n."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.03, p + n * 0.026, p + n * 0.04], [(a * 1.75, c * 1.6), (a * 1.75, c * 1.6), (a * 1.25, c * 1.25)], frame_bone,
           lambda t, th, co: mix(frame, SILVER_L, t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.02, p + n * 0.046, p + n * 0.072], [(a, c), (a, c), (a * 0.42, c * 0.42)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.75 + 0.25 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

def crystal_tone(k, t):
    """Facet tone k (0 shadow side: blue-violet, 0.5 violet, 1 lit side: pale lilac) at height fraction t; the foot
    glows pink from the core."""
    k = max(0.0, min(1.0, k + 0.16 * (t - 0.5)))
    c = mix(mix(CR_DEEP, CR_MID, k / 0.5), CR_BRIGHT, (k - 0.5) / 0.5)
    return mix(c, CR_CORE, 0.45 * ss(0.38, 0.0, t))

def crystal(b, base, axis, h, r, bone_, seed, sh=0.72, mid=False):
    """A six-sided crystal with unequal sides and a point: base on the axis where it leaves the surface, h long,
    r thick. mid adds a ring of corners so that the sides break into irregular facets."""
    base, axis = V(base), V(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1)
    rot = hsh(seed, 1) * 60

    def ring(lvl, rr, hh, jit):
        out = []
        for i in range(6):
            ang = (rot + i * 60 + 18 * (hsh(seed, i, 2) - 0.5)) * D
            out.append(base + axis * (hh + jit * h * (hsh(seed, i, 4 + lvl) - 0.5)) + (e1 * cos(ang) + e2 * sin(ang)) * rr * (0.86 + 0.26 * hsh(seed, i, 3)))
        return out
    rings = [ring(0, r * 0.74, -0.07, 0.0)]
    if mid:
        rings.append(ring(1, r * 0.92, 0.36 * h, 0.22))
    rings.append(ring(2, r, sh * h, 0.10))
    tip = base + axis * h + (e1 * (hsh(seed, 8) - 0.5) + e2 * (hsh(seed, 9) - 0.5)) * r * 0.35
    faces = []
    for q, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for i in range(6):
            j = (i + 1) % 6
            if mid and (i + q) % 2:
                faces += [(r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])]
            elif mid:
                faces += [(r0[i], r0[j], r1[i]), (r0[j], r1[j], r1[i])]
            else:
                faces.append((r0[i], r0[j], r1[j], r1[i]))
    faces += [(rings[-1][i], rings[-1][(i + 1) % 6], tip) for i in range(6)]
    for f, pts in enumerate(faces):
        c = sum(pts, V((0, 0, 0))) / len(pts)
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if n.dot(c - (base + axis * (c - base).dot(axis))) < 0:
            n = -n
        k = 0.42 + 0.62 * n.dot(LIGHT) + 0.30 * (hsh(seed, f, 7) - 0.5)
        poly(b, pts, [crystal_tone(k, (p - base).dot(axis) / h) for p in pts], bone_, CRYSTAL)

def arch(w, zt, z0, k=10):
    """An arch in (y, z): up the side at +w from z0, a half circle to the top at zt, down the side at -w."""
    zs = zt - w
    return [(w, z0)] + [(w * cos(pi * i / k), zs + w * sin(pi * i / k)) for i in range(k + 1)] + [(-w, z0)]

def arch_tube(b, org, across, w, zt, z0, radii, bone_, color, up, mat=0, e=5, n=8, k=10):
    """A bar bent along an arch that stands at org in the plane of `across` and Z; `up` is the plane's normal."""
    b.tube([V(org) + V(across) * y + Z * z for y, z in arch(w, zt, z0, k)], [radii] * (k + 3), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)

def inlay(c0=PUR, c1=PUR_L):
    """Violet enamel: brighter along the middle of the strip."""
    return lambda t, th, co: mix(mix(c0, PUR_D, 0.5 * hsh(round(t * 9), 3)), c1, ss(0.3, 1.0, sin(th)) * 0.8)

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.012, 0.0), (R_PL, 0.0), (R_PL, 0.06), (R_PL - 0.045, 0.10), (0.012, 0.10)], 'root',
          lambda t, th, co: mix(SILVER_D, SILVER, 0.25 + 0.75 * ss(0.0, 0.10, co.z)) if hypot(co.x, co.y) > 1.2 else SILVER_D, n=64)
    def wall(t, th, co):
        if hypot(co.x, co.y) < 1.1:
            return DARK
        return mix(WALL_D, WALL, ss(0.10, 0.20, co.z) * (0.75 + 0.25 * hsh(floor(th / (pi / 12)), 2)))
    lathe(b, [(0.012, 0.10), (R_WALL + 0.05, 0.10), (R_WALL + 0.05, 0.13), (R_WALL + 0.01, 0.155), (R_WALL - 0.01, Z_WALL), (0.012, Z_WALL)],
          'wall', wall, n=64)
    def band(t, th, co):   # two violet beads with a dark groove between them
        g = ss(0.02, 0.0, abs(co.z - 0.478))
        return mix(mix(PUR, PUR_L, 0.5 + 0.5 * sin(9 * th + 14 * co.z)), PUR_D, max(g, 0.6 * ss(1.26, 1.22, hypot(co.x, co.y))))
    lathe(b, [(1.18, 0.405), (R_WALL + 0.035, 0.405), (R_WALL + 0.05, 0.425), (R_WALL + 0.05, 0.455), (R_WALL + 0.015, 0.47), (R_WALL + 0.015, 0.486),
              (R_WALL + 0.045, 0.50), (R_WALL + 0.045, 0.525), (R_WALL - 0.01, 0.55), (1.18, 0.55)], 'wall', band, n=64, mat=INLAY)

def vent(b, a):
    """An arched vent with louvres on the wall."""
    o, t, n = P(R_WALL + 0.012, a, 0), tng(a), rad(a)
    poly(b, [o + t * y + Z * z for y, z in arch(0.075, 0.355, 0.16, 6)], DARK, 'wall', PLATE)
    arch_tube(b, o + n * 0.008, t, 0.082, 0.365, 0.155, (0.02, 0.022), 'wall', edge(SILVER, SILVER_L, 0.6), n, n=6, k=6)
    for z in (0.19, 0.235, 0.28):
        box(b, o + n * 0.004 - t * 0.07 + Z * z, o + n * 0.004 + t * 0.07 + Z * z, 0.013, 0.012, 'wall', SILVER_D, n, n=6, k=2)

def canister(b, a, s):
    """A glowing canister with a dark bullet cap, standing on the plinth; a thin pipe leads into the wall (toward s)."""
    def at(z, dr=0.0, dy=0.0): return P(R_WALL + 0.085 + dr, a, z) + tng(a) * dy
    cyl(b, at(0.10), at(0.158), 0.052, 'wall', SILVER_D, rad(a), n=8)
    b.tube([at(0.15), at(0.23), at(0.315)], [0.038] * 3, 'cans',
           lambda t, th, co: mix(GEM_D, GEM_L, 0.25 + 0.75 * ss(0.5, 0.0, abs(t - 0.45)) * (0.6 + 0.4 * cos(th - 1.2))), n=8, up=rad(a), mat=GEM, caps=(False, False))
    b.tube([at(0.305), at(0.335), at(0.375), at(0.405)], [0.05, 0.05, 0.036, 0.012], 'wall', lambda t, th, co: mix(SILVER_D, DARK, 0.5 * t),
           n=8, up=rad(a), capk=0.4)
    b.tube([at(0.21, 0, s * 0.03), at(0.21, 0, s * 0.085), at(0.21, -0.03, s * 0.115), at(0.21, -0.09, s * 0.12)], [0.011] * 4, 'wall',
           inlay(), n=5, k=7, mat=INLAY)

def build_wall_detail(b):
    for q, a in enumerate(SECT):
        vent(b, a)
        for s in (1, -1):
            canister(b, a + s * (12.5 + 2 * (hsh(q, s) - 0.5)) * D, -s)

def build_dome(b):
    NA, NU = 64, 11
    u1 = dome_u(R_CR)
    def shell(i, j, co):   # plates of slightly different silver, bluer and darker low down, a dark seam at the crater
        th = atan2(co.y, co.x)
        s = floor((th - 22.5 * D) / (45 * D))
        h = hsh(s, i // 3, floor(j / 4 + 0.5 * (i // 3)), 5)
        c = mix(mix(SILVER, SILVER_L, 0.25 + 0.75 * h), SILVER_D, 0.45 * ss(0.5, 0.0, i / (NU - 1)) + 0.25 * hsh(s, 6))
        return mix(c, DARK, 0.7 * ss(R_CR + 0.06, R_CR, hypot(co.x, co.y)))
    rings = [[surf(2 * pi * j / NA, RD * cos(u1 * i / (NU - 1)) ** EXP)[0] for j in range(NA)] for i in range(NU)]
    loft(b, rings, shell, 'dome')
    # a thin violet band high on the dome
    prof = [surf(0, r, off)[0] for r, off in ((0.86, -0.02), (0.86, 0.012), (0.845, 0.024), (0.785, 0.024), (0.77, 0.012), (0.77, -0.02))]
    lathe(b, [(p.x, p.z) for p in prof], 'dome', lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(7 * th + 1)), n=48, mat=INLAY)
    # the eight-sided collar round the crater, its corners at the ribs
    def collar(t, th, co):
        return DARK if hypot(co.x, co.y) < 0.36 else mix(SILVER, SILVER_L, ss(ZC - 0.02, ZC + 0.05, co.z))
    lathe(b, [(0.012, ZC - 0.12), (0.535, ZC - 0.12), (0.535, ZC + 0.015), (0.48, ZC + 0.055), (0.41, ZC + 0.035), (0.39, ZC - 0.07), (0.012, ZC - 0.07)],
          'dome', collar, n=16, a0=22.5 * D, sides=8)
    b.tube([(0, 0, ZC - 0.085), (0, 0, ZC - 0.065), (0, 0, ZC - 0.04)], [0.40, 0.38, 0.22], 'pit',
           lambda t, th, co: mix(L(0.26, 0.08, 0.46), L(0.80, 0.42, 0.96), ss(0.42, 0.05, hypot(co.x, co.y)) * (0.8 + 0.2 * sin(3 * th))),
           n=16, up=X, mat=GEM, caps=(False, True), capk=0.15)

def build_ribs(b):
    for i, a in enumerate(RIBS):
        bn = 'rib%d' % i
        pts, rads, nrm = rib_path(a)
        dk = 0.2 + 0.3 * hsh(i, 5)
        def col(t, th, co, dk=dk):
            c = mix(SILVER, SILVER_D, dk * ss(0.45, 0.0, t) + 0.5 * ss(-0.2, -0.9, sin(th)))
            return mix(c, SILVER_L, ss(0.7, 0.98, abs(cos(th))) * ss(-0.1, 0.4, sin(th)))
        b.tube(pts, [tuple(r) for r in rads], bn, col, n=12, up=rad(a) * 0.7 + Z * 0.7, e=5, capk=0.12)
        # the violet inlay along the rib's face: wide and pointed at the foot, a strip above
        j0, j1 = 1, RIB_K - 2
        ws = [0.066 * ss(j0 - 0.5, j0 + 1.5, j) * (1 - 0.42 * ss(3, 7, j)) * ss(j1 + 0.4, j1 - 1.2, j) + 0.004 for j in range(j0, j1 + 1)]
        b.tube([pts[j] + nrm[j] * (rads[j][1] + 0.002) for j in range(j0, j1 + 1)], [(w, 0.013) for w in ws], bn, inlay(), n=8,
               up=rad(a) * 0.7 + Z * 0.7, e=4, mat=INLAY, capk=0.5)
        # the foot: the footprint's edge
        box(b, P(1.34, a, 0.075), P(1.565, a, 0.075), 0.13, 0.075, bn, edge(SILVER, SILVER_L, 0.8), Z, e=6, n=12, bev=0.2)
        # the head against the collar
        p, n = surf(a, 0.66, 0.075)
        box(b, p - tng(a) * 0.13, p + tng(a) * 0.13, 0.07, 0.03, bn, edge(SILVER_L, SILVER, 0.8), n, e=6, n=8, bev=0.25)
        p, n, tg = rib_gem(a)
        gem(b, p, n, tg, 0.082, 0.15, bn, 'gem%d' % i)

def build_porch(b):
    def ring(x, w, zt):
        return [(x, y, z) for y, z in arch(w, zt, 0.02, 12)]
    def vault(i, j, co):
        return mix(mix(SILVER, SILVER_L, 0.5 + 0.5 * cos(co.y * 7)), SILVER_D, 0.5 * ss(0.30, 0.10, co.z))
    loft(b, [ring(0.95, 0.40, 0.76), ring(1.34, 0.40, 0.76)], vault, 'porch')
    door = [V(p) for p in ring(1.34, 0.40, 0.76)]
    poly(b, door, [mix(PUR_D, DARK, ss(0.0, 0.35, abs(p.y)) * 0.7 + 0.3 * ss(0.5, 0.1, p.z)) for p in door], 'porch', PLATE)
    arch_tube(b, (1.22, 0, 0), Y, 0.406, 0.767, 0.08, (0.014, 0.03), 'porch', inlay(), X, mat=INLAY, e=4, n=6)
    arch_tube(b, (1.29, 0, 0), Y, 0.405, 0.77, 0.08, (0.03, 0.035), 'porch', edge(SILVER, SILVER_L, 0.6), X, n=8)
    arch_tube(b, (1.38, 0, 0), Y, 0.39, 0.755, 0.10, (0.05, 0.06), 'porch', edge(SILVER, SILVER_L, 0.6), X, n=8)       # the frame
    arch_tube(b, (1.37, 0, 0), Y, 0.31, 0.67, 0.10, (0.036, 0.045), 'porch',
              lambda t, th, co: mix(PUR_D, PUR_L, 0.2 + 0.8 * ss(0.55, 0.95, hsh(round(t * 22), 1))), X, mat=INLAY, e=5, n=8)   # the rune band
    arch_tube(b, (1.365, 0, 0), Y, 0.262, 0.62, 0.10, (0.015, 0.05), 'porch', SILVER_L, X, n=6)
    box(b, (1.28, 0, 0.05), (1.475, 0, 0.05), 0.34, 0.05, 'porch', edge(SILVER, SILVER_D, 0.85), Z, e=8, n=12, bev=0.15)   # the sill
    for s in (1, -1):   # the frame's feet, each with a violet panel
        box(b, (1.32, s * 0.39, 0.10), (1.492, s * 0.39, 0.10), 0.062, 0.10, 'porch', edge(SILVER, SILVER_L, 0.75), Z, e=7, n=12, bev=0.15)
        poly(b, [(1.494, s * 0.39 + y, z) for y, z in ((-0.035, 0.05), (0.035, 0.05), (0.035, 0.145), (0, 0.175), (-0.035, 0.145))],
             [PUR, PUR, PUR_L, PUR_L, PUR_L], 'porch', INLAY)
    gem(b, (1.428, 0, 0.745), X, Z, 0.062, 0.095, 'porch', 'pgem')
    # the door's glowing lines
    lines = ([(0, 0.11), (0, 0.27)], [(0, 0.39), (0, 0.50)],
             [(0, 0.27), (0.05, 0.30), (0.05, 0.36), (0, 0.39), (-0.05, 0.36), (-0.05, 0.30), (0, 0.27)],
             [(0.14, 0.11), (0.14, 0.30), (0.09, 0.37), (0.09, 0.47)], [(-0.14, 0.11), (-0.14, 0.30), (-0.09, 0.37), (-0.09, 0.47)],
             [(0.14, 0.30), (0.19, 0.36)], [(-0.14, 0.30), (-0.19, 0.36)])
    for ln in lines:
        b.tube([(1.344, y * 1.15, z * 1.12) for y, z in ln], [0.008] * len(ln), 'doorglow', (0, 0, 0), n=4, up=X, mat=HOT)

def build_crystals(b):
    foot = ZC - 0.07
    crystal(b, (0.0, 0.02, foot), (0.03, 0.02, 1), TIP - foot, 0.195, 'core', 1, sh=0.76, mid=True)
    for k, (az, r0, lean, h, r) in enumerate(CROWN):
        a = az * D
        crystal(b, P(r0, a, foot), rad(a) * sin(lean * D) + Z * cos(lean * D), h + 0.08, r, 'crown%d' % (k % 3), 10 + k, mid=k < 2)
    for k, (az, r0, lean, h, r) in enumerate(RIM):
        a = az * D
        crystal(b, P(r0, a, foot + 0.02), rad(a) * sin(lean * D) + Z * cos(lean * D), h + 0.04, r, 'rim', 30 + k)

def build_clusters(b):
    for k, (az, r, size, cnt) in enumerate(CLUSTERS):
        a, bn = az * D, 'cl%d' % k
        p, n = surf(a, r)
        ax = (n * 0.55 + Z * 0.65).normalized()
        e1 = ax.orthogonal().normalized()
        e2 = ax.cross(e1)
        crystal(b, p - n * 0.02, ax, 0.44 * size, 0.09 * size, bn, 50 + k, mid=True)
        for q in range(cnt - 1):
            ang = 2 * pi * (q + hsh(k, q, 1)) / (cnt - 1)
            d = e1 * cos(ang) + e2 * sin(ang)
            crystal(b, p - n * 0.02 + d * 0.075 * size, ax + d * (0.6 + 0.4 * hsh(k, q, 2)), (0.17 + 0.10 * hsh(k, q, 3)) * size,
                    (0.046 + 0.014 * hsh(k, q, 4)) * size, bn, 60 + 7 * k + q)
        t1 = (tng(a) - n * tng(a).dot(n)).normalized()
        t2 = n.cross(t1)
        for q in range(5):   # lifted plates of broken shell round the cluster
            ang = 2 * pi * (q + 0.6 * hsh(k, q, 5)) / 5
            d = t1 * cos(ang) + t2 * sin(ang)
            w = (0.055 + 0.03 * hsh(k, q, 6)) * size
            b.tube([p + d * 0.085 * size + n * 0.0, p + d * 0.16 * size + n * 0.035, p + d * (0.22 + 0.06 * hsh(k, q, 7)) * size + n * 0.085 * size],
                   [(w, 0.012), (w * 0.9, 0.014), (w * 0.45, 0.01)], bn, lambda t, th, co: mix(SILVER, SILVER_L, t), n=4, up=n, capk=1.5)
            flat(b)
        for q in range(4):   # glowing cracks running out over the shell
            ang = 2 * pi * (q + 0.5 + 0.5 * hsh(k, q, 8)) / 4
            pts = []
            for s in range(5):
                da = (0.07 * s * cos(ang) + 0.025 * (hsh(k, q, s, 9) - 0.5) * (s > 0)) / r
                rr = max(R_CR + 0.08, min(1.12, r + 0.07 * s * sin(ang) + 0.03 * (hsh(k, q, s, 10) - 0.5) * (s > 0)))
                pts.append(surf(a + da, rr, 0.004)[0])
            b.tube(pts, [0.011, 0.010, 0.008, 0.006, 0.003], bn, lambda t, th, co: mix(GEM_L, GEM_D, t), n=4, mat=GEM)

def build(b):
    build_base(b)
    build_wall_detail(b)
    build_dome(b)
    build_ribs(b)
    build_porch(b)
    build_crystals(b)
    build_clusters(b)

# ------------------------------------------------------------------ clips
RIBN = ['rib%d' % i for i in range(NR)]
GEMN = ['gem%d' % i for i in range(NR)]
CLN = ['cl%d' % k for k in range(NC)]
CROWNN = ['crown%d' % k for k in range(3)]
MOVED = ['core'] + CROWNN + CLN
SCALED = MOVED + RIBN + GEMN + ['wall', 'cans', 'dome', 'pit', 'porch', 'pgem', 'doorglow', 'rim']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['core'] = (Rz(5 * D * sin(w)), (0, 0, 0.012 * sin(w)))
    sc['core'] = (1 + 0.02 * sin(2 * w + 0.5), 1 + 0.035 * sin(w), 1 + 0.02 * sin(2 * w + 0.5))
    for k, n in enumerate(CROWNN):
        sc[n] = uni(1 + 0.05 * sin(w + 1.0 + 2.1 * k))
        fk[n] = (Rz(3 * D * sin(w + 2.1 * k)), (0, 0, 0))
    sc['rim'] = uni(1 + 0.06 * sin(2 * w + 2.0))
    for k, n in enumerate(CLN):                              # a pulse runs round the small clusters
        sc[n] = uni(1 + 0.13 * max(0.0, cos(w - k * 2 * pi / NC)) ** 4)
    for k, n in enumerate(GEMN):                             # and another, the other way, round the gems
        sc[n] = uni(1 + 0.25 * max(0.0, cos(w + k * 2 * pi / NR)) ** 4)
    sc['pgem'] = uni(1 + 0.2 * max(0.0, cos(w + 0.4)) ** 4)
    p = 1 + 0.05 * sin(2 * w)
    sc['pit'] = (p, 1 + 0.6 * sin(2 * w), p)
    sc['cans'] = (1.0, 1 + 0.06 * sin(2 * w + 1.0), 1.0)
    sc['doorglow'] = uni(1 + 0.04 * sin(2 * w))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['wall'] = (1.0, curve([(0, 0.02, 's'), (9, 1.05, 'o'), (11, 1.0, 's')], f), 1.0)     # the wall rises out of the plinth
    sc['dome'] = uni(curve([(6, 0.05, 's'), (19, 1.03, 'o'), (22, 1.0, 's')], f))           # the dome swells out of the wall
    for k, i in enumerate((6, 1, 4, 7, 2, 5, 0, 3)):         # the ribs grow from their feet one by one
        sc['rib%d' % i] = uni(grow(f, 14 + 2.2 * k, 10))
    sc['porch'] = (1.0, curve([(26, 0.02, 's'), (35, 1.06, 'o'), (38, 1.0, 's')], f), 1.0) if f >= 26 else OFF
    c = curve([(34, 0.9, 's'), (40, 1.0, 's')], f)
    sc['cans'] = (c, 1.0, c)                                 # the canisters' glass slides out of the wall
    sc['pit'] = uni(grow(f, 34, 6))
    sc['core'] = OFF if f < 36 else uni(curve([(36, 0.03, 's'), (52, 1.05, 'o'), (56, 1.0, 's')], f))
    fk['core'] = (Rz(curve([(36, -1.8, 's'), (56, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(CROWNN):
        t0 = 43 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 11))
    sc['rim'] = OFF if f < 50 else uni(grow(f, 50, 9))
    for k, i in enumerate((0, 3, 1, 4, 2, 5)):               # the small clusters burst through the shell
        t0 = 52 + 2.4 * k
        sc['cl%d' % i] = OFF if f < t0 else uni(curve([(t0, 0.02, 's'), (t0 + 4, 1.18, 'o'), (t0 + 7, 1.0, 's')], f))
    for k, n in enumerate(GEMN + ['pgem']):                  # the gems light
        sc[n] = uni(curve([(58 + 1.2 * k, 0.02, 's'), (60 + 1.2 * k, 1.25, 'o'), (62 + 1.2 * k, 1.0, 's')], f))
    sc['doorglow'] = uni(grow(f, 62, 6))
    return fk, planted, sc

# ------------------------------------------------------------------ paint
NOTE = ('The violet crystals, the diamond gems, the small canisters and the violet bands and strips glow exactly as rendered: keep their '
        'shapes and paint nothing over them. Keep every rib, crystal and arch exactly where the render shows it and add no parts.')

UNIT = dict(
    slug='crystalline_forge_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/crystalline_forge_dome_idle.png',
    describe='an alien psionic crystal forge: a squat round dome of pale polished silver plates with fine cracks, on a low round silver plinth and a low wall with small arched louvred vents and small glowing violet canisters with dark bullet caps; a violet band runs round the top of the wall; eight heavy silver ribs with a violet inlay strip and a glowing violet diamond gem each run from feet at the ground over the dome to an eight-sided silver collar round a crater in the roof; a large cluster of glowing violet crystals with one tall central crystal grows out of the crater, and smaller violet crystal clusters break through cracked shell plates on the dome; on the front a barrel-vaulted silver porch with a violet rune band, a diamond keystone gem and a dark violet door with glowing lines',
    paint_style='smooth polished alien silver metal plates with bevelled edges, dark panel seams, hairline cracks with a faint violet glow near the crystals, cool blue-grey shadows, violet enamel inlays, glowing violet diamond gems, glowing violet crystals. Strong contrast between pale silver and dark seams. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
