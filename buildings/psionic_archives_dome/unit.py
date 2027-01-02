"""Psionic Archives Dome (cosmic_enclave research building, footprint 3 x 3 cells = 3 x 3 m, about 5.2 m tall): a
slender eight-sided silver tower of glowing violet lattice glass. A stepped round plinth, a round arcade drum of pointed
arches with a railed terrace, a lower glass shaft between eight piers, eight heavy flying buttresses that sweep from gem
pedestals at the footprint's edge up to a flaring gallery, a narrower upper glass shaft whose piers flare out at both
ends, a cornice, a pointed cap with lattice windows and horn finials, and a crown of claws round a floating crystal.
Rings of glowing lilac script tablets and violet crystals circle the tower at four heights, and tablets hang on the
buttresses and piers. The piers stand at multiples of 45 degrees, so +X, the side views and (15 degrees off) the game
camera all face a pier, as the artwork does.
Run: ../../kit/unit.sh buildings/psionic_archives_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so the glass lights by sliding out of the dark core behind it.
Idle: the four rings sway a quarter step to and fro (alternate directions; their tablets and crystals all differ), a
bright band of light climbs each glass shaft, the crystals bob, the pedestal gems pulse in a wave, the top crystal
twists and bobs.
Construct: the drum rises from the plinth, the pedestals and buttresses grow from the ground while the lower shaft
rises, the gallery swells, the upper shaft, the cap and the crown follow, the glass lights storey by storey, then the
crystals and gems appear and the tablet rings unfold from the tower's axis."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import hypot, floor, tan, acos

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.63, 0.65, 0.73); SILVER_L = L(0.86, 0.87, 0.92); SILVER_D = L(0.36, 0.38, 0.52); DARK = L(0.15, 0.11, 0.25)
PUR = L(0.44, 0.26, 0.70); PUR_L = L(0.62, 0.44, 0.88); PUR_D = L(0.24, 0.13, 0.44)
GL_D = L(0.20, 0.09, 0.50); GL_M = L(0.43, 0.19, 0.80); GL_L = L(0.76, 0.44, 0.97); GL_CORE = L(1.0, 0.74, 0.98)
CR_DEEP = L(0.30, 0.16, 0.74); CR_MID = L(0.60, 0.26, 0.92); CR_BRIGHT = L(0.86, 0.62, 1.0); CR_CORE = L(1.0, 0.70, 0.98)
GEM_D = L(0.42, 0.14, 0.78); GEM_L = L(0.80, 0.54, 1.0)
HO_D = L(0.44, 0.36, 0.86); HO_M = L(0.60, 0.50, 0.95); HO_L = L(0.80, 0.72, 1.0); HO_T = L(0.95, 0.92, 1.0)
PLATE, GLASS, CRYSTAL, GEM, HOLO, INLAY, PLINTH = range(7)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.5),
    dict(name='Glass', emit=0.38, rough=0.3, paint=False),                       # the lattice windows: tones from vertex colours
    dict(name='Crystal', emit=0.32, rough=0.22, paint=False),
    dict(name='Gem', emit=0.6, rough=0.25, paint=False),
    dict(name='Holo', emit=0.55, rough=0.4, paint=False),                        # the script tablets
    dict(name='Inlay', emit=0.18, rough=0.3, coat=0.4, paint=False),             # violet enamel: lattice bars, arcs
    dict(name='Plinth', rough=0.40, coat=0.2, metallic=0.5, paint=False),        # bare at the start of Construct: no paint, so no ghosts of later parts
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
T8 = tan(22.5 * D)
PIERS = [45 * k * D for k in range(8)]
FACES = [(22.5 + 45 * k) * D for k in range(8)]
R_FOOT = 1.335                                    # the pedestals' axis; their flare reaches the footprint's edge
S1 = dict(ap=0.40, z0=0.76, z1=2.42)              # lower glass shaft: apothem, bottom, top
S2 = dict(ap=0.33, z0=2.68, z1=3.96)              # upper glass shaft
BUTT = [(1.33, 0.46), (1.18, 0.62), (1.02, 0.86), (0.86, 1.18), (0.72, 1.55), (0.61, 1.92), (0.54, 2.20), (0.50, 2.40)]
BUTT_K = 14
CAP = [(4.06, 0.375), (4.16, 0.305), (4.30, 0.23), (4.44, 0.178), (4.56, 0.15)]   # the cap: (z, apothem)
TOP = 5.30
# the rings: bone, repeats, radius, height, turn direction, items per repeat (kind, fraction of the repeat, dz, width, height)
RINGS = [
    ('ringA', 5, 1.10, 1.36, 1, (('tab', 0.0, 0.0, 0.30, 0.135), ('cry', 0.52, -0.03, 0.10, 0.28))),
    ('ringB', 6, 1.33, 2.52, -1, (('tab', 0.0, 0.0, 0.33, 0.15), ('hex', 0.36, 0.06, 0.11, 0.30), ('cry', 0.68, -0.06, 0.10, 0.27))),
    ('ringC', 5, 0.86, 3.70, 1, (('tab', 0.0, 0.0, 0.27, 0.12), ('cry', 0.36, -0.07, 0.09, 0.24), ('hex', 0.68, 0.06, 0.09, 0.24))),
    ('ringD', 4, 0.43, 4.72, -1, (('tab', 0.0, 0.0, 0.17, 0.075), ('cry', 0.5, 0.01, 0.06, 0.16))),
]

def F(ap, fa, u, z):
    """Point on an eight-sided shaft's face: apothem ap, face angle fa, u metres along the face, height z."""
    return rad(fa) * ap + tng(fa) * u + Z * z

def cap_ap(z):
    for (z0, a0), (z1, a1) in zip(CAP, CAP[1:]):
        if z <= z1:
            return a0 + (a1 - a0) * max(0.0, (z - z0) / (z1 - z0))
    return CAP[-1][1]

def butt_path(a):
    """A buttress's centre line from its pedestal to the gallery: points and outward normals."""
    pts = cr([P(r, a, z) for r, z in BUTT], BUTT_K)
    up = (rad(a) * 0.7 + Z * 0.7).normalized()
    nrm = []
    for j in range(BUTT_K):
        tg = (pts[min(j + 1, BUTT_K - 1)] - pts[max(j - 1, 0)]).normalized()
        nrm.append((up - tg * up.dot(tg)).normalized())
    return pts, nrm

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('drum', (0, 0, 0.10), (0, 0, 0.30), 'root')
bone('aglow', (0, 0, 0.30), (0, 0, 0.50), 'drum')
bone('shaft1', (0, 0, 0.55), (0, 0, 0.75), 'drum')
bone('glass1', (0, 0, 1.40), (0, 0, 1.60), 'shaft1')
bone('pulse1', (0, 0, 0.50), (0, 0, 0.70), 'shaft1')
bone('gallery', (0, 0, 2.20), (0, 0, 2.40), 'shaft1')
bone('shaft2', (0, 0, 2.50), (0, 0, 2.70), 'gallery')
bone('glass2', (0, 0, 3.20), (0, 0, 3.40), 'shaft2')
bone('pulse2', (0, 0, 2.55), (0, 0, 2.75), 'shaft2')
bone('cap', (0, 0, 3.80), (0, 0, 4.00), 'shaft2')
bone('glass3', (0, 0, 4.15), (0, 0, 4.35), 'cap')
bone('crown', (0, 0, 4.48), (0, 0, 4.68), 'cap')
bone('top', (0, 0, 4.70), (0, 0, 4.90), 'crown')
for i, a in enumerate(PIERS):
    bone('but%d' % i, P(R_FOOT, a, 0.02), P(R_FOOT, a, 0.22), 'root')
    bone('fgem%d' % i, P(R_FOOT + 0.04, a, 0.27), P(R_FOOT + 0.14, a, 0.27), 'but%d' % i)
    bone('fcr%d' % i, P(R_FOOT, a, 0.40), P(R_FOOT, a, 0.60), 'but%d' % i)
for k in range(2):
    bone('gcr%d' % k, (0, 0, 2.58), (0, 0, 2.78), 'gallery')
bone('ccr', (0, 0, 3.98), (0, 0, 4.18), 'cap')
bone('band1', (0, 0, 1.15), (0, 0, 1.35), 'shaft1')
bone('band2', (0, 0, 2.05), (0, 0, 2.25), 'shaft1')
bone('band3', (0, 0, 3.45), (0, 0, 3.65), 'shaft2')
bone('band4', (0, 0, 4.50), (0, 0, 4.70), 'cap')
RING_PARENT = dict(ringA='shaft1', ringB='gallery', ringC='shaft2', ringD='crown')
for name, _, _, z, _, _ in RINGS:
    bone(name, (0, 0, z - 0.1), (0, 0, z + 0.1), RING_PARENT[name])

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

def silver(dk=0.0):
    """Silver bar: bright on its outer face, darker on its flanks and back."""
    def col(t, th, co):
        c = mix(SILVER, SILVER_D, min(1.0, dk + 0.55 * ss(-0.1, -0.9, sin(th))))
        return mix(c, SILVER_L, 0.8 * ss(0.5, 1.0, sin(th)))
    return col

def arch_hw(w, zs, zt, z):
    """Half width at height z of a pointed arch: w up to the springing zs, two arcs meeting at zt."""
    if z <= zs:
        return w
    H = zt - zs
    c = (H * H - w * w) / (2 * w)
    return max(0.0, sqrt(max(0.0, (w + c) ** 2 - (z - zs) ** 2)) - c)

def arch_pts(w, z0, zs, zt, k=5):
    """The outline of a pointed arch as (u, z): up the left side, over the point, down the right side."""
    zz = [zs + (zt - zs) * sin(pi / 2 * i / k) for i in range(k + 1)]
    left = [(-arch_hw(w, zs, zt, z), z) for z in zz]
    return [(-w, z0)] + left + [(-u, z) for u, z in reversed(left[:-1])] + [(w, z0)]

def arch_bar(b, m, w, z0, zs, zt, radii, bone_, color, up, mat=0, n=4, e=5.0, k=3):
    """A bar bent along a pointed arch; m(u, z) places it."""
    pts = [m(u, z) for u, z in arch_pts(w, z0, zs, zt, k)]
    b.tube(pts, [radii] * len(pts), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)

def arch_fill(b, m, w, z0, zs, zt, color, bone_, mat, k=3):
    """The pane inside a pointed arch; color(u in -1..1, t in 0..1)."""
    zz = [z0, zs] + [zs + (zt - zs) * sin(pi / 2 * i / k) for i in range(1, k + 1)]
    rows = []
    for z in zz:
        hw = max(0.004, arch_hw(w, zs, zt, z))
        rows.append([(-hw, z), (0.0, z), (hw, z)])
    loft(b, [[m(u, z) for u, z in r] for r in rows],
         lambda i, j, co: color(j - 1.0, (zz[i] - z0) / (zt - z0)), bone_, mat, closed=False, smooth=False)

def crystal_tone(k, t):
    """Facet tone k (0 shadow side: blue-violet, 0.5 violet, 1 lit side: pale lilac); t 1 at the girdle, where
    the inner glow shows, 0 at the points."""
    k = max(0.0, min(1.0, k))
    c = mix(mix(CR_DEEP, CR_MID, min(1.0, k / 0.5)), CR_BRIGHT, max(0.0, (k - 0.5) / 0.5))
    return mix(mix(c, CR_DEEP, 0.35 * (1 - t)), CR_CORE, 0.40 * t * ss(0.25, 0.8, k))

def bip(b, c, h, r, bone_, seed, n=4, g=0.56, flatten=1.0, face=None):
    """A floating double-pointed crystal: centre c, h tall, r thick, n sides, girdle at fraction g of the height.
    flatten < 1 squeezes it along `face` (a horizontal direction) into a flat cut gem."""
    c = V(c)
    e1 = V(face).normalized() if face is not None else rad(hsh(seed, 1) * 2 * pi)
    e2 = Z.cross(e1)
    bot, top = c - Z * h / 2, c + Z * h / 2
    zc = Z * h * (g - 0.5)
    ring = []
    for i in range(n):
        ang = (i + 0.5) * 2 * pi / n + (0.0 if face is not None else 0.3 * (hsh(seed, i, 2) - 0.5))
        ring.append(c + zc + (e1 * cos(ang) * flatten + e2 * sin(ang)) * r * (0.9 + 0.2 * hsh(seed, i, 3)))
    for i in range(n):
        p, q = ring[i], ring[(i + 1) % n]
        for f, pts in enumerate(((p, q, top), (q, p, bot))):
            nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
            k = 0.45 + 0.60 * nrm.dot(LIGHT) + 0.26 * (hsh(seed, i, f, 7) - 0.5)
            poly(b, pts, [crystal_tone(k + 0.08, 1.0), crystal_tone(k + 0.08, 1.0), crystal_tone(k - 0.12, 0.0)], bone_, CRYSTAL)

def tablet(b, c, n, w, h, bone_, seed, back=True, th=0.011):
    """A glowing script tablet: centre c, facing the horizontal direction n, w wide, h tall, with lines of script."""
    c, n = V(c), V(n).normalized()
    t = Z.cross(n)
    def q(su, sv, sn, k=1.0): return c + t * (su * w / 2 * k) + Z * (sv * h / 2 * k) + n * (sn * th)
    sides = (1, -1) if back else (1,)
    for s in sides:
        poly(b, [q(-s, -1, s), q(s, -1, s), q(s, 1, s), q(-s, 1, s)], [HO_D, HO_M, HO_M, HO_M], bone_, HOLO)
        for ln in range(2):   # two lines of script of different lengths
            v = 0.30 - 0.60 * ln
            u0, u1 = -0.76, -0.76 + 1.52 * (0.55 + 0.45 * hsh(seed, ln, s))
            pts = [c + t * (s * u * w / 2) + Z * (vv * h / 2) + n * (s * (th + 0.003)) for u, vv in ((u0, v - 0.11), (u1, v - 0.11), (u1, v + 0.11), (u0, v + 0.11))]
            poly(b, pts, HO_T, bone_, HOLO)
    if not back:
        poly(b, [q(1, -1, -1), q(-1, -1, -1), q(-1, 1, -1), q(1, 1, -1)], HO_D, bone_, HOLO)
    for (a0, b0), (a1, b1) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))) if back else ():   # the bright rim
        poly(b, [q(a0, b0, -1), q(a1, b1, -1), q(a1, b1, 1), q(a0, b0, 1)], HO_L, bone_, HOLO)

def glass_col(u, t, seed):
    """Lattice glass: deep violet at the piers, a pink-white glow in irregular patches up the middle."""
    c = mix(GL_D, GL_M, ss(1.0, 0.0, abs(u)) * (0.7 + 0.3 * hsh(seed, round(t * 9), 2)))
    core = ss(0.95, 0.0, abs(u)) * ss(0.35, 0.9, hsh(seed, round(t * 9))) * ss(0.0, 0.15, t) * ss(1.0, 0.75, t)
    return mix(mix(c, GL_L, 0.85 * core), GL_CORE, 0.55 * ss(0.55, 1.0, core))

# ------------------------------------------------------------------ model
def build_base(b):
    def plinth(t, th, co):
        r = hypot(co.x, co.y)
        if r < 0.7:   # under the drum: bare only at the start of Construct
            return mix(SILVER_D, SILVER, 0.5)
        ring = 0.5 + 0.5 * ss(0.03, 0.0, abs(r - 0.93))   # a darker engraved line round the top
        return mix(mix(mix(SILVER_D, SILVER, ss(0.0, 0.07, co.z)), SILVER_L, 0.7 * ss(0.10, 0.13, co.z) * (0.6 + 0.4 * hsh(floor(th / (pi / 8)), 1))), SILVER_D, 0.5 * (ring - 0.5) * 2 * (co.z > 0.12))
    lathe(b, [(0.012, 0.0), (1.17, 0.0), (1.17, 0.05), (1.13, 0.07), (1.08, 0.07), (1.08, 0.11), (1.04, 0.13), (0.012, 0.13)], 'root', plinth, n=48, mat=PLINTH)
    def drum(t, th, co):
        r = hypot(co.x, co.y)
        if r < 0.5:
            return DARK
        if 0.675 < co.z < 0.745:   # the cornice's band of teeth
            return SILVER_L if floor(th / (pi / 24)) % 2 else SILVER_D
        return mix(mix(SILVER_D, SILVER, ss(0.13, 0.5, co.z)), SILVER_L, ss(0.74, 0.80, co.z))
    lathe(b, [(0.012, 0.13), (0.79, 0.13), (0.79, 0.165), (0.72, 0.20), (0.72, 0.60), (0.80, 0.66), (0.82, 0.68), (0.82, 0.74), (0.785, 0.76),
              (0.785, 0.80), (0.745, 0.80), (0.745, 0.765), (0.012, 0.765)], 'drum', drum, n=48)
    R = 0.722
    for j in range(16):   # the arcade: pairs of glowing arches beside pairs of dark ones with a small gem
        fa = (45 * (j // 2) + (11.25 if j % 2 else 33.75)) * D
        glow = ((j + 1) // 2) % 2 == 1
        m = lambda u, z, o=0.004, fa=fa: P(R + o, fa + u / R, z)
        if glow:
            arch_fill(b, m, 0.082, 0.21, 0.37, 0.535,
                      lambda u, t, j=j: mix(mix(GL_M, GL_CORE, 0.6 * ss(0.8, 0.0, abs(u)) * ss(0.6, 0.1, t)), GL_D, 0.85 * max(ss(0.2, 1.0, abs(u)), ss(0.35, 1.0, t))),
                      'aglow', GLASS)
        else:
            arch_fill(b, m, 0.082, 0.21, 0.37, 0.535, lambda u, t: mix(PUR_D, DARK, ss(0.2, 0.9, t)), 'drum', PLATE)
            p = P(R + 0.008, fa, 0.36)
            b.tube([p, p + rad(fa) * 0.012, p + rad(fa) * 0.022], [(0.022, 0.04), (0.022, 0.04), (0.007, 0.012)], 'aglow',
                   lambda t, th, co: mix(GEM_D, GEM_L, t), n=4, up=Z, mat=GEM, caps=(False, True), capk=0.02)
            flat(b)
        arch_bar(b, lambda u, z, fa=fa: P(R + 0.012, fa + u / R, z), 0.092, 0.20, 0.37, 0.55, (0.018, 0.02), 'drum', silver(), rad(fa))

def build_shaft(b, S, bone_, glass, seed):
    ap, z0, z1 = S['ap'], S['z0'], S['z1']
    w = ap * T8
    lathe(b, [(0.012, z0 - 0.02), (ap - 0.02, z0 - 0.02), (ap - 0.02, z1 + 0.02), (0.012, z1 + 0.02)], bone_, DARK, n=8, sides=8)
    rows = max(6, round((z1 - z0) / 0.15))
    for k, fa in enumerate(FACES):
        sd = seed + 13 * k
        zs = [z0 + (z1 - z0) * i / rows for i in range(rows + 1)]
        loft(b, [[F(ap, fa, w * u, z) for u in (-1, 0, 1)] for z in zs],
             lambda i, j, co, sd=sd: glass_col(j - 1.0, i / rows, sd), glass, GLASS, closed=False, smooth=False)
        # the lattice: two zigzag bars that cross on the face's middle line
        wl, hh, bw = w - 0.03, 0.30 if seed == 1 else 0.25, 0.009
        for s in (1, -1):
            u, z = -s * wl, z0 + 0.02
            while z < z1 - 0.03:
                zn = min(z + hh, z1 - 0.02)
                un = u + (zn - z) / hh * 2 * wl * (1 if u < 0 else -1)
                p0, p1 = F(ap + 0.006, fa, u, z), F(ap + 0.006, fa, un, zn)
                side = (p1 - p0).normalized().cross(rad(fa)) * bw
                poly(b, [p0 - side, p0 + side, p1 + side, p1 - side], mix(PUR_L, HO_L, 0.3 + 0.5 * hsh(sd, s, round(z * 7))), bone_, INLAY)
                u, z = un, zn

def build_lower(b):
    S = S1
    ap, z0, z1 = S['ap'], S['z0'], S['z1']
    w = ap * T8
    build_shaft(b, S, 'shaft1', 'glass1', 1)
    for k, fa in enumerate(FACES):   # one tall pointed arch per face, dark spandrels above it
        m = lambda u, z, fa=fa: F(ap + 0.014, fa, u, z)
        aw, zs, zt = w - 0.045, 1.98, 2.29
        arch_bar(b, m, aw, z0, zs, zt, (0.02, 0.022), 'shaft1', silver(), rad(fa), k=4)
        top = [(u, z) for u, z in arch_pts(aw + 0.012, zs, zs, zt + 0.02, 4)[1:-1]]
        loft(b, [[F(ap + 0.010, fa, u, z) for u, z in top], [F(ap + 0.010, fa, u, z1) for u, z in top]],
             lambda i, j, co: mix(PUR_D, DARK, 0.5 * i), 'shaft1', PLATE, closed=False, smooth=False)
        for s in (1, -1):   # slim violet jambs between the arch and the piers
            poly(b, [F(ap + 0.008, fa, s * (aw + 0.012), z0), F(ap + 0.008, fa, s * w, z0), F(ap + 0.008, fa, s * w, zs), F(ap + 0.008, fa, s * (aw + 0.012), zs)],
                 PUR_D, 'shaft1', PLATE)
    for a in PIERS:
        box(b, P(0.452, a, 0.75), P(0.452, a, 2.42), 0.052, 0.05, 'shaft1', silver(0.1), rad(a), e=5, n=8, k=2)
        box(b, P(0.47, a, 0.76), P(0.47, a, 0.96), 0.066, 0.055, 'shaft1', silver(), rad(a), e=5, n=8, k=2)     # the pier's base block
    # a second, lower ring of floating crystals stays out of the buttresses' way: see RINGS

def build_buttress(b, i, a):
    bn = 'but%d' % i
    def at(z, dr=0.0): return P(R_FOOT + dr, a, z)
    # the pedestal: flared foot, waist, flared cup
    b.tube([at(0.0), at(0.035), at(0.09), at(0.22), at(0.36), at(0.44), at(0.50)],
           [(0.17, 0.162), (0.17, 0.162), (0.14, 0.135), (0.105, 0.10), (0.10, 0.095), (0.118, 0.112), (0.128, 0.122)], bn,
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.0, 0.3, co.z)), SILVER_L, 0.7 * ss(0.4, 0.5, co.z)), n=10, up=rad(a), e=3.5, caps=(False, True), capk=0.02)
    b.tube([at(0.495), at(0.505), at(0.512)], [0.09, 0.09, 0.03], bn, lambda t, th, co: mix(PUR_D, PUR, t), n=8, up=rad(a), mat=INLAY, caps=(False, True), capk=0.05)
    # the oval gem on the outer face, in a silver setting, and two slimmer ones on the flanks
    for da, sz in ((0, 1.0), (72, 0.8), (-72, 0.8)):
        n = rad(a + da * D)
        p = at(0.24) + n * (0.103 if da == 0 else 0.106)
        if da == 0:
            b.blob(p, Z * 0.135 * sz, 0.055 * sz, 0.022, bn, SILVER_L, up=n, n=8, k=5)
        b.blob(p + n * 0.012, Z * 0.11 * sz, 0.04 * sz, 0.022, 'fgem%d' % i,
               lambda t, th, co: mix(GEM_D, GEM_L, ss(0.0, 0.5, t) * ss(1.0, 0.5, t) * (0.6 + 0.4 * sin(th))), up=n, n=6 if da else 8, k=4 if da else 5, mat=GEM)
    bip(b, at(0.76), 0.27, 0.062, 'fcr%d' % i, 100 + i)
    # the buttress
    pts, nrm = butt_path(a)
    rr = [(0.072 - 0.02 * j / (BUTT_K - 1), 0.086 - 0.028 * j / (BUTT_K - 1)) for j in range(BUTT_K)]
    b.tube(pts, rr, bn, silver(0.1 + 0.15 * hsh(i, 5)), n=8, up=rad(a) * 0.7 + Z * 0.7, e=4, capk=0.1)
    # a violet inlay along its outer face
    b.tube([pts[j] + nrm[j] * (rr[j][1] + 0.001) for j in range(1, BUTT_K - 1)], [(0.026, 0.01)] * (BUTT_K - 2), bn,
           lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(11 * t)), n=4, up=rad(a) * 0.7 + Z * 0.7, e=3, mat=INLAY, capk=0.8)
    # the thin violet arc from the pedestal to the terrace
    b.tube([at(0.33, -0.09), P(1.08, a, 0.47), P(0.93, a, 0.62), P(0.80, a, 0.72)], [(0.022, 0.03)] * 4, bn,
           lambda t, th, co: mix(PUR_D, PUR, ss(-0.2, 0.8, sin(th))), n=4, k=6, up=rad(a) * 0.7 + Z * 0.7, e=3, mat=INLAY)

def build_gallery(b):
    def gal(t, th, co):
        r = hypot(co.x, co.y)
        if r < 0.45 and co.z > 2.6:
            return SILVER_D
        if 2.585 < co.z < 2.665 and r > 0.6:   # the band of teeth
            return SILVER_L if floor(th / (pi / 24)) % 2 else SILVER_D
        return mix(mix(SILVER_D, SILVER, ss(2.36, 2.56, co.z)), SILVER_L, ss(2.66, 2.74, co.z))
    lathe(b, [(0.012, 2.36), (0.50, 2.36), (0.52, 2.42), (0.59, 2.50), (0.66, 2.56), (0.685, 2.58), (0.685, 2.67), (0.655, 2.69), (0.655, 2.745),
              (0.615, 2.745), (0.615, 2.70), (0.012, 2.70)], 'gallery', gal, n=48)
    for i, a in enumerate(PIERS):   # a bracket and a crystal on a stud at every pier
        box(b, P(0.60, a, 2.50), P(0.60, a, 2.76), 0.05, 0.10, 'gallery', silver(), rad(a), e=5, n=8, k=2)
        bip(b, P(0.655, a, 2.90), 0.25, 0.052, 'gcr%d' % (i % 2), 200 + i)

def build_upper(b):
    S = S2
    ap, z0, z1 = S['ap'], S['z0'], S['z1']
    w = ap * T8
    build_shaft(b, S, 'shaft2', 'glass2', 2)
    for k, fa in enumerate(FACES):
        m = lambda u, z, fa=fa: F(ap + 0.014, fa, u, z)
        aw = w - 0.035
        # a small bright arch at the foot of each face
        arch_fill(b, lambda u, z, fa=fa: F(ap + 0.009, fa, u, z), aw, 2.72, 2.90, 3.14,
                  lambda u, t, k=k: mix(mix(GL_L, GL_CORE, 0.6 * ss(0.9, 0.0, abs(u)) * ss(0.75, 0.15, t)), GL_D, 0.8 * max(ss(0.3, 1.0, abs(u)), ss(0.45, 1.0, t))),
                  'glass2', GLASS)
        arch_bar(b, m, aw, 2.70, 2.90, 3.16, (0.017, 0.02), 'shaft2', silver(), rad(fa))
        # the pointed head of the face, dark spandrels above it
        zs, zt = 3.62, 3.88
        arch_bar(b, m, aw, 3.40, zs, zt, (0.017, 0.02), 'shaft2', silver(), rad(fa))
        top = [(u, z) for u, z in arch_pts(aw + 0.01, zs, zs, zt + 0.02, 3)[1:-1]]
        loft(b, [[F(ap + 0.010, fa, u, z) for u, z in top], [F(ap + 0.010, fa, u, z1) for u, z in top]],
             lambda i, j, co: mix(PUR_D, DARK, 0.5 * i), 'shaft2', PLATE, closed=False, smooth=False)
    keys = [(0.615, 2.72, 0.05, 0.05), (0.50, 2.85, 0.048, 0.05), (0.425, 3.04, 0.045, 0.045), (0.39, 3.30, 0.042, 0.04), (0.385, 3.60, 0.042, 0.04),
            (0.40, 3.80, 0.044, 0.042), (0.455, 3.97, 0.048, 0.045)]
    for a in PIERS:   # piers that flare out to the gallery below and to the cornice above
        b.tube([P(r, a, z) for r, z, _, _ in keys], [(x, y) for _, _, x, y in keys], 'shaft2', silver(0.1), n=6, k=10, up=rad(a), e=4, capk=0.05)

def build_cap(b):
    def cor(t, th, co):
        if hypot(co.x, co.y) < 0.36:
            return DARK
        return mix(mix(SILVER_D, SILVER, ss(3.93, 4.01, co.z)), SILVER_L, ss(4.02, 4.08, co.z))
    lathe(b, [(0.012, 3.93), (0.40, 3.93), (0.47, 3.985), (0.495, 4.005), (0.495, 4.06), (0.45, 4.08), (0.012, 4.08)], 'cap', cor, n=40)
    c8 = cos(22.5 * D)
    loft(b, [[P(apz / c8, a, z) for a in PIERS] for z, apz in CAP], lambda i, j, co: mix(PUR_D, DARK, 0.3 + 0.1 * i), 'cap', PLATE, smooth=False)
    for k, fa in enumerate(FACES):   # a lattice window in each face
        def m(u, z, o=0.006, fa=fa): return F(cap_ap(z) + o, fa, u, z)
        arch_fill(b, m, 0.105, 4.09, 4.20, 4.40, lambda u, t, k=k: mix(mix(GL_M, GL_L, 0.7 * ss(0.9, 0.0, abs(u)) * hsh(k, round(t * 5), 9)), GL_D, 0.8 * max(ss(0.35, 1.0, abs(u)), ss(0.5, 1.0, t))),
                  'glass3', GLASS, k=3)
        arch_bar(b, lambda u, z, fa=fa: F(cap_ap(z) + 0.012, fa, u, z), 0.112, 4.085, 4.20, 4.42, (0.014, 0.016), 'cap', silver(), rad(fa))
        for s in (1, -1):   # one cross of lattice bars
            p0, p1 = m(-s * 0.08, 4.11, 0.009), m(s * 0.035, 4.33, 0.009)
            side = (p1 - p0).normalized().cross(rad(fa)) * 0.006
            poly(b, [p0 - side, p0 + side, p1 + side, p1 - side], PUR_L, 'cap', INLAY)
    for i, a in enumerate(PIERS):   # ribs up the corners; every other one ends in a horn
        pts = [P(apz / c8 + 0.018, a, z) for z, apz in CAP]
        rr = [(0.04, 0.035), (0.037, 0.033), (0.033, 0.03), (0.029, 0.027), (0.026, 0.024)]
        if i % 2 == 0:
            pts += [P(0.215, a, 4.62), P(0.262, a, 4.72), P(0.268, a, 4.86)]
            rr += [(0.026, 0.024), (0.022, 0.02), (0.005, 0.005)]
        b.tube(pts, rr, 'cap', silver(), n=6, k=len(pts) * 2, up=rad(a), e=3, capk=0.3)
        bip(b, P(0.468, a, 4.19), 0.17, 0.038, 'ccr', 300 + i)
    lathe(b, [(0.012, 4.54), (0.175, 4.54), (0.19, 4.56), (0.19, 4.64), (0.165, 4.66), (0.012, 4.66)], 'cap',
          lambda t, th, co: mix(SILVER, SILVER_L, ss(4.56, 4.66, co.z)), n=16)

def build_crown(b):
    for a in (45 * D, 225 * D):   # two tall claws that close above the crystal into a split spire
        ks = [(0.10, 4.60), (0.175, 4.72), (0.16, 4.90), (0.075, 5.04), (0.036, 5.14), (0.03, TOP)]
        b.tube([P(r, a, z) for r, z in ks], [(0.045, 0.028), (0.045, 0.028), (0.04, 0.026), (0.034, 0.022), (0.026, 0.018), (0.004, 0.004)], 'crown',
               silver(), n=6, k=14, up=rad(a), e=3, capk=0.5)
    for a in (135 * D, -45 * D):   # two shorter ones
        ks = [(0.10, 4.60), (0.21, 4.70), (0.245, 4.84), (0.20, 4.98)]
        b.tube([P(r, a, z) for r, z in ks], [(0.04, 0.026), (0.04, 0.026), (0.03, 0.022), (0.004, 0.004)], 'crown', silver(), n=6, k=10, up=rad(a), e=3, capk=0.5)
    b.tube([(0, 0, 4.60), (0, 0, 4.67), (0, 0, 4.73)], [0.10, 0.07, 0.01], 'crown', lambda t, th, co: mix(SILVER_D, PUR, t), n=8, up=X, capk=0.3)
    bip(b, (0, 0, 4.89), 0.31, 0.078, 'top', 400, n=6)

def build_bands(b):
    """Tablets that hang on the buttresses (two heights), on the upper piers and on the collar."""
    for i, a in enumerate(PIERS):
        pts, nrm = butt_path(a)
        for bn, zt, w in (('band1', 1.14, 0.30), ('band2', 2.14, 0.27)):
            j = min(range(BUTT_K), key=lambda j: abs(pts[j].z - zt))
            r = hypot(pts[j].x, pts[j].y) + 0.105
            tablet(b, P(r, a, pts[j].z + 0.03 * (hsh(i, zt) - 0.5)), rad(a), w * (0.9 + 0.2 * hsh(i, zt, 2)), 0.125, bn, i + 10 * zt, back=False)
        tablet(b, P(0.455, a, 3.50 + 0.03 * (hsh(i, 3) - 0.5)), rad(a), 0.22, 0.10, 'band3', 50 + i, back=False)
    for k in range(4):
        a = (45 + 90 * k) * D
        tablet(b, P(0.215, a, 4.60), rad(a), 0.19, 0.07, 'band4', 70 + k, back=False)

def build_rings(b):
    for name, rep, r, z, _, items in RINGS:
        for q in range(rep):
            for it, (kind, fr, dz, w, h) in enumerate(items):
                a = 2 * pi * (q + fr) / rep + 0.3
                c = P(r, a, z + dz)
                sd = 500 + 37 * q + 7 * it + z
                if kind == 'tab':
                    tablet(b, c, rad(a), w, h, name, sd)
                elif kind == 'hex':
                    bip(b, c, h, w, name, sd, n=6, g=0.5, flatten=0.35, face=rad(a))
                else:
                    bip(b, c, h, w * 0.75, name, sd)

def build(b):
    build_base(b)
    build_lower(b)
    for i, a in enumerate(PIERS):
        build_buttress(b, i, a)
    build_gallery(b)
    build_upper(b)
    build_cap(b)
    build_crown(b)
    build_pulses(b)
    build_bands(b)
    build_rings(b)

def build_pulses(b):
    """A band of brighter light on each glass shaft; at rest it hides in the masonry below the shaft."""
    for bn, S, za, zb in (('pulse1', S1, 0.44, 0.70), ('pulse2', S2, 2.54, 2.66)):
        ap = S['ap'] + 0.003
        w = ap * T8 - 0.012
        zz = [za + (zb - za) * i / 4 for i in range(5)]
        for fa in FACES:
            loft(b, [[F(ap, fa, w * u, z) for u in (-1, 0, 1)] for z in zz],
                 lambda i, j, co: mix(GL_D if j != 1 else GL_M, GL_CORE, (0.0, 0.55, 0.95, 0.55, 0.0)[i] * (j == 1)),
                 bn, GLASS, closed=False, smooth=False)

# ------------------------------------------------------------------ clips
BUTN = ['but%d' % i for i in range(8)]
FGEM = ['fgem%d' % i for i in range(8)]
FCR = ['fcr%d' % i for i in range(8)]
RINGN = [r[0] for r in RINGS]
BANDS = ['band1', 'band2', 'band3', 'band4']
MOVED = ['pulse1', 'pulse2', 'top', 'gcr0', 'gcr1', 'ccr'] + FCR + RINGN + BANDS
SCALED = (['drum', 'aglow', 'shaft1', 'glass1', 'gallery', 'shaft2', 'glass2', 'cap', 'glass3', 'crown', 'top', 'gcr0', 'gcr1', 'ccr', 'pulse1', 'pulse2']
          + BUTN + FGEM + FCR + RINGN + BANDS)
OFF = (0.02, 0.02, 0.02)
DIM = (0.9, 1.0, 0.9)              # a glass shell drawn back into the dark core behind it
RISE1, RISE2 = 1.98, 1.42          # how far the bands of light climb

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for name, rep, r, z, d, _ in RINGS:                       # tablets and crystals all differ, so the rings sway and return:
        fk[name] = (Rz(d * pi / (2 * rep) * sin(w)), (0, 0, 0.02 * sin(w + z)))   # a quarter step each way (the old mean speed), with a slow bob
    # the band climbs in 45 frames, then returns unseen: shrunk to nothing inside the masonry above, grown again in the masonry below
    fk['pulse1'] = (I4, (0, 0, RISE1 * min(f, 45) / 45 if f < 47 else 0.0))
    sc['pulse1'] = OFF if f in (46, 47) else (1.0, 1.0, 1.0)
    fk['pulse2'] = (I4, (0, 0, RISE2 * ((f + IDLE // 2) % IDLE) / IDLE))
    fk['top'] = (Rz(pi / 12 * sin(w)), (0, 0, 0.02 * sin(w)))    # six unequal sides: it twists to and fro and returns
    sc['top'] = uni(1 + 0.05 * sin(2 * w))
    for k, n in enumerate(('gcr0', 'gcr1')):
        fk[n] = (I4, (0, 0, 0.018 * sin(w + pi * k)))
    fk['ccr'] = (I4, (0, 0, 0.012 * sin(w + 1.0)))
    for i in range(8):
        fk[FCR[i]] = (Rz(0.5 * sin(w + i * pi / 4)), (0, 0, 0.03 * sin(w + i * pi / 4)))
        sc[FGEM[i]] = uni(1 + 0.22 * max(0.0, cos(w - i * pi / 4)) ** 4)   # a pulse runs round the pedestal gems
    for k, n in enumerate(BANDS):
        fk[n] = (I4, (0, 0, 0.012 * sin(w + 1.6 * k)))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def rise(f, t0, dur):
    """A storey that rises at full width out of the one below; before t0 it is hidden inside it."""
    return OFF if f < t0 else (1.0, curve([(t0, 0.02, 's'), (t0 + dur * 0.8, 1.04, 'o'), (t0 + dur, 1.0, 's')], f), 1.0)

def light(f, t0):
    k = curve([(t0, 0.9, 's'), (t0 + 5, 1.0, 's')], f)
    return (k, 1.0, k)

def construct(f):
    fk, sc = rest()
    sc['drum'] = (1.0, curve([(0, 0.02, 's'), (8, 1.05, 'o'), (10, 1.0, 's')], f), 1.0)
    for k, i in enumerate((6, 2, 7, 3, 0, 4, 1, 5)):          # pedestals and buttresses grow from the ground one by one
        sc['but%d' % i] = uni(grow(f, 4 + 2.0 * k, 14))
    sc['shaft1'] = rise(f, 9, 14)
    sc['gallery'] = uni(grow(f, 22, 8))
    sc['shaft2'] = rise(f, 28, 12)
    sc['cap'] = rise(f, 39, 9)
    sc['crown'] = uni(grow(f, 46, 8))
    sc['aglow'] = light(f, 12)                                # the glass lights storey by storey
    sc['glass1'] = light(f, 26)
    sc['glass2'] = light(f, 42)
    sc['glass3'] = light(f, 50)
    for i in range(8):
        sc[FGEM[i]] = uni(curve([(40 + 1.5 * i, 0.02, 's'), (43 + 1.5 * i, 1.25, 'o'), (46 + 1.5 * i, 1.0, 's')], f))
        sc[FCR[i]] = uni(grow(f, 44 + 1.5 * i, 8))
    sc['gcr0'] = uni(grow(f, 50, 7)); sc['gcr1'] = uni(grow(f, 53, 7)); sc['ccr'] = uni(grow(f, 56, 7))
    sc['top'] = uni(grow(f, 54, 9))
    fk['top'] = (Rz(curve([(54, -2.0, 's'), (66, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(BANDS):                             # the tablets unfold from the axis, turning into place
        sc[n] = uni(grow(f, 50 + 3 * k, 8))
    for k, (n, rep, r, z, d, _) in enumerate(RINGS):
        t0 = 52 + 4 * k
        sc[n] = uni(grow(f, t0, 10))
        fk[n] = (Rz(-d * curve([(t0, 1.6, 's'), (72, 0.0, 'o')], f)), (0, 0, 0))
    return fk, planted, sc

# ------------------------------------------------------------------ paint
NOTE = ('The violet lattice windows, the floating violet crystals, the oval gems and the pale lilac rectangular tablets glow exactly as rendered: keep '
        'their shapes and paint nothing over them. Keep every buttress, pier, arch and tablet exactly where the render shows it and add no parts.')

UNIT = dict(
    slug='psionic_archives_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/psionic_archives_dome_idle.png',
    describe='a tall slender alien psionic archive tower of pale polished silver and glowing violet lattice glass, like a gothic spire: a low round stepped silver plinth, a round arcade drum of small pointed arches with a toothed cornice, an eight-sided shaft of glowing violet diamond-lattice windows between slim silver piers, eight heavy curved silver flying buttresses that sweep from flared pedestals with oval violet gems at the ground up to a flaring toothed gallery, a narrower upper shaft of lattice windows with pointed arches, a cornice, a pointed dark violet cap with small arched lattice windows and silver ribs ending in horns, and a crown of silver claws round a floating violet crystal; rings of small glowing lilac rectangular tablets with lines of script and violet diamond crystals float round the tower at four heights',
    paint_style='smooth polished alien silver metal with bevelled edges and fine engraved lines, cool blue-grey shadows, dark violet recessed panels, thin violet enamel inlays, glowing violet lattice glass, glowing violet crystals. Strong contrast between pale silver and dark violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
