"""Templar Conclave Dome (cosmic_enclave research building, footprint 3 x 3 cells = 3 x 3 m): a tiered round council
tower of pale silver: a low drum with an arcade of glowing pointed windows and a violet band, a shoulder dome, a
narrower drum with windows between two violet bands, and an upper dome with a collar that holds a small floating
crystal between four prongs. Eight heavy silver ribs stand on flared feet at the footprint's edge, sweep inward and
end as a crown of tall blades round the upper dome; shorter blades and dark violet webs fill the flanks and the back.
A gabled porch with a pointed door between two tall spires and round steps faces +X. Above everything floats a large
cut violet gem inside a broken silver ring, with small shards round it.
Run: ../../kit/unit.sh buildings/templar_conclave_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by sliding or growing out of the part
they sit in. Idle: the ring sways 15 degrees to and fro, the great gem bobs, twists and breathes, the
shards bob out of phase, the small crystal turns to and fro, a pulse runs round the rib gems. Construct: the drum
rises from the plinth, the tiers swell out of it, porch and spires grow, the ribs grow from their feet one by one, the
webs spread, windows and gems light, then the crystal, the great gem, the ring and the shards rise out of the collar."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import hypot, acos, floor

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.66, 0.66, 0.72); SILVER_L = L(0.86, 0.86, 0.89); SILVER_D = L(0.40, 0.39, 0.52); DARK = L(0.16, 0.12, 0.25)
WALL = L(0.70, 0.69, 0.72); WALL_D = L(0.44, 0.42, 0.52)
PUR = L(0.46, 0.27, 0.66); PUR_L = L(0.70, 0.48, 0.92); PUR_D = L(0.27, 0.16, 0.42)
CR_DEEP = L(0.34, 0.18, 0.76); CR_MID = L(0.58, 0.24, 0.90); CR_BRIGHT = L(0.80, 0.58, 1.0); CR_CORE = L(1.0, 0.72, 0.98)
GEM_D = L(0.50, 0.16, 0.82); GEM_L = L(0.90, 0.58, 1.0)
PLATE, CRYSTAL, GEM, INLAY = range(4)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.5),
    dict(name='Crystal', emit=0.22, rough=0.22, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.80, rough=0.25, paint=False),                        # gems, windows' cores, collar glow
    dict(name='Inlay', emit=0.07, rough=0.3, coat=0.4, paint=False),             # violet enamel: bands, rib inlays, panes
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
R_DRUM, Z_DRUM = 1.12, 0.60        # the lower drum
Z_BAND = 0.72                      # top of its violet band
R_MID, Z_MID0, Z_MID1 = 0.60, 0.85, 1.20   # the narrower drum
R_TOP, H_TOP, EXP = 0.66, 0.34, 0.8        # the upper dome: r = R_TOP cos(u)^EXP, z = Z_MID1 + H_TOP sin u
Z_COL = 1.65                       # top of the collar
Z_GEM = 2.52                       # the floating gem's girdle
R_RING = 0.60
TALL = [(40, 1.98), (80, 1.92), (120, 2.00), (160, 2.05)]      # (angle in degrees, height of the tip); mirrored
SHORT = [100, 140, 180]                                        # the shorter blades between them (and one at the back)
TALLS = [(s * a * D, z) for a, z in TALL for s in (1, -1)]
SHORTS = [a * D for a in (100, -100, 140, -140, 180)]
BGEMS = [60 * D, -60 * D]                                      # band gems where no blade stands
SLOTS = [(50 + 20 * i) * D for i in range(14)]                 # the arcade's windows
MIDW = [(20 + 40 * i) * D for i in range(9)]                   # the narrow drum's windows
WEBS = [(80, 120), (120, 160), (160, 200), (200, 240), (240, 280)]
# floating shards: (angle in degrees, radius, height, half length, radius of the shard)
SHARDS = [(-75, 0.50, 2.30, 0.085, 0.034), (-20, 0.66, 2.74, 0.10, 0.042), (35, 0.52, 2.36, 0.07, 0.03), (100, 0.60, 2.80, 0.075, 0.03),
          (150, 0.74, 2.50, 0.06, 0.026), (-150, 0.70, 2.38, 0.055, 0.024), (-110, 0.48, 2.82, 0.085, 0.036), (-45, 0.30, 2.24, 0.045, 0.02)]
RIB_K = 22

def top_u(r):
    return acos(min(1.0, r / R_TOP) ** (1 / EXP))

def top_at(a, r, off=0.0):
    """Point on the upper dome at angle a and radius r, moved off along the outward normal, and that normal."""
    u = top_u(r)
    nr, nz = H_TOP * cos(u), R_TOP * EXP * cos(u) ** (EXP - 1) * sin(u)
    k = hypot(nr, nz)
    n = rad(a) * (nr / k) + Z * (nz / k)
    return P(r, a, Z_MID1 + H_TOP * sin(u)) + n * off, n

def tall_keys(tip):
    """(radius, height, half width, half depth) along a tall rib."""
    return [(1.44, 0.03, 0.135, 0.07), (1.37, 0.30, 0.10, 0.11), (1.25, 0.60, 0.085, 0.095), (1.10, 0.80, 0.082, 0.07), (0.93, 0.98, 0.082, 0.052),
            (0.81, 1.22, 0.084, 0.042), (0.74, 1.55, 0.084, 0.036), (0.71, tip - 0.16, 0.078, 0.032), (0.70, tip, 0.014, 0.022)]

SHORT_KEYS = [(1.44, 0.03, 0.115, 0.06), (1.38, 0.30, 0.085, 0.10), (1.27, 0.60, 0.072, 0.085), (1.17, 0.82, 0.066, 0.065), (1.07, 1.02, 0.058, 0.05),
              (1.00, 1.22, 0.05, 0.042), (0.965, 1.40, 0.036, 0.032), (0.955, 1.48, 0.016, 0.016)]

def rib_path(a, keys, k=RIB_K):
    """A rib's centre line: points, (half width, half depth) and outward normals."""
    pts = cr([P(r, a, z) for r, z, _, _ in keys], k)
    rads = cr([V((w, t)) for _, _, w, t in keys], k)
    up = (rad(a) * 0.7 + Z * 0.7).normalized()
    nrm = []
    for j in range(k):
        tg = (pts[min(j + 1, k - 1)] - pts[max(j - 1, 0)]).normalized()
        nrm.append((up - tg * up.dot(tg)).normalized())
    return pts, rads, nrm

def rib_gem(a, keys, z=0.78):
    """Where a rib's diamond gem sits: point on the rib's face, normal and direction along the rib."""
    pts, rads, nrm = rib_path(a, keys)
    j = min(range(1, RIB_K - 1), key=lambda j: abs(pts[j].z - z))
    return pts[j] + nrm[j] * rads[j][1], nrm[j], (pts[j + 1] - pts[j - 1]).normalized()

def hull_r(z):
    """Radius of the tall ribs' sweep at height z (for the webs between them)."""
    ks = tall_keys(2.0)
    for (r0, z0, _, _), (r1, z1, _, _) in zip(ks, ks[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return ks[-1][0]

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('drum', (0, 0, 0.04), (0, 0, 0.24), 'root')
bone('win', (0, 0, 0.30), (0, 0, 0.40), 'drum')
bone('mid', (0, 0, 0.50), (0, 0, 0.70), 'drum')       # children of the drum lie squashed inside the plinth until it rises
bone('mwin', (0, 0, 0.95), (0, 0, 1.05), 'mid')
bone('top', (0, 0, 1.00), (0, 0, 1.20), 'mid')
bone('dgem', (0, 0, 1.25), (0, 0, 1.35), 'top')
bone('pit', (0, 0, Z_COL - 0.05), (0, 0, Z_COL + 0.05), 'top')
bone('apex', (0, 0, Z_COL + 0.03), (0, 0, Z_COL + 0.23), 'top')
for i, (a, tip) in enumerate(TALLS):
    bone('rib%d' % i, P(1.30, a, 0.06), P(1.40, a, 0.06), 'root')
    p, n, _ = rib_gem(a, tall_keys(tip))
    bone('gem%d' % i, p - n * 0.03, p + n * 0.07, 'rib%d' % i)
for i, a in enumerate(SHORTS):
    bone('srib%d' % i, P(1.30, a, 0.06), P(1.40, a, 0.06), 'root')
    p, n, _ = rib_gem(a, SHORT_KEYS)
    bone('sgem%d' % i, p - n * 0.03, p + n * 0.07, 'srib%d' % i)
bone('web', (0, 0, 0.80), (0, 0, 0.90), 'root')
bone('porch', (0.95, 0, 0.2), (1.05, 0, 0.2), 'drum')
bone('pgem', (1.26, 0, 0.90), (1.36, 0, 0.90), 'porch')
bone('door', (1.20, 0, 0.3), (1.30, 0, 0.3), 'porch')
for i, s in enumerate((1, -1)):
    bone('spire%d' % i, (1.24, s * 0.47, 0.0), (1.24, s * 0.47, 0.2), 'root')
    bone('post%d' % i, (1.45, s * 0.30, 0.10), (1.45, s * 0.30, 0.20), 'root')
bone('big', (0, 0, Z_GEM), (0, 0, Z_GEM + 0.2), 'root')
bone('ring', (0, 0, Z_GEM), (0, 0, Z_GEM + 0.2), 'root')
for i, (a, r, z, _, _) in enumerate(SHARDS):
    bone('sh%d' % i, P(r, a * D, z), P(r, a * D, z + 0.1), 'root')

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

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

def crystal_tone(k, core=0.0):
    """Facet tone k (0 shadow side: blue-violet, 0.5 violet, 1 lit side: pale lilac); core mixes in the bright heart."""
    k = max(0.0, min(1.0, k))
    c = mix(mix(CR_DEEP, CR_MID, k / 0.5), CR_BRIGHT, (k - 0.5) / 0.5)
    return mix(c, CR_CORE, core)

def facet(b, pts, centre, bone_, seed, core=None, dk=0.0, var=0.30):
    """One flat crystal facet, toned by how it faces the light; core(p) gives each corner's share of the bright heart."""
    c = sum(pts, V((0, 0, 0))) / len(pts)
    n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
    if n.dot(c - centre) < 0:
        n = -n
    k = 0.42 + dk + 0.60 * n.dot(LIGHT) + var * (hsh(seed, 7) - 0.5)
    poly(b, pts, [crystal_tone(k, core(p) if core else 0.0) for p in pts], bone_, CRYSTAL)

def shard(b, c, h, r, bone_, seed, n=4, axis=Z, core=0.35):
    """A floating double-pointed crystal: centre c, half length h, radius r."""
    c, axis = V(c), V(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1)
    rot = hsh(seed, 1) * 2 * pi
    ring = [c + axis * h * 0.12 + (e1 * cos(rot + 2 * pi * i / n) + e2 * sin(rot + 2 * pi * i / n)) * r * (0.85 + 0.3 * hsh(seed, i, 2)) for i in range(n)]
    for i in range(n):
        j = (i + 1) % n
        facet(b, [ring[i], ring[j], c + axis * h], c, bone_, seed * 13 + i, lambda p: core * ss(h * 0.6, 0.0, (p - c).length))
        facet(b, [ring[j], ring[i], c - axis * h], c, bone_, seed * 17 + i + 50, lambda p: core * ss(h * 0.6, 0.0, (p - c).length))

def parch(w, zt, z0, k=5):
    """A pointed arch in (y, z): up the side at +w from z0, two arcs that meet in a point at zt, down the side at -w."""
    zs = zt - 1.45 * w
    right = [(-w + 2 * w * cos(60 * D * i / k), zs + (zt - zs) * sin(60 * D * i / k) / sin(60 * D)) for i in range(k + 1)]
    return [(w, z0)] + right + [(-y, z) for y, z in reversed(right[:-1])] + [(-w, z0)]

def arch_tube(b, org, across, shape, radii, bone_, color, up, mat=0, e=5, n=6):
    """A bar bent along the (y, z) points of `shape`, standing at org in the plane of `across` and Z; `up` is the plane's normal."""
    b.tube([V(org) + V(across) * y + Z * z for y, z in shape], [radii] * len(shape), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)

def inlay(c0=PUR, c1=PUR_L):
    """Violet enamel: brighter along the middle of the strip."""
    return lambda t, th, co: mix(mix(c0, PUR_D, 0.4 + 0.5 * hsh(round(t * 9), 3)), c1, ss(0.8, 1.0, sin(th)) * 0.75)

def pane(b, o, t, shape, bone_, mat=INLAY):
    """A glowing window: dark violet at the frame, bright in the middle and low down."""
    pts = [o + t * y + Z * z for y, z in shape]
    w = max(y for y, _ in shape)
    z0, z1 = min(z for _, z in shape), max(z for _, z in shape)
    poly(b, pts, [mix(DARK, PUR, 0.25 + 0.75 * ss(z1, z0, z) * ss(w * 1.2, 0.0, abs(y))) for y, z in shape], bone_, mat)
    c = (z0 + z1) / 2 - 0.1 * (z1 - z0)
    poly(b, [o + t * y + Z * z + t.cross(Z) * 0.003 for y, z in ((0, c - 0.36 * (z1 - z0)), (0.42 * w, c), (0, c + 0.36 * (z1 - z0)), (-0.42 * w, c))],
         [GEM_D, GEM_L, GEM_L, GEM_D], bone_, GEM)

def plates(lo, hi, step, seed):
    """Silver in plates of slightly different tone, `step` radians wide."""
    return lambda th, f: mix(mix(lo, hi, f), SILVER_D, 0.22 * hsh(floor(th / step), seed))

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.012, 0.0), (1.21, 0.0), (1.21, 0.05), (1.17, 0.08), (0.012, 0.08)], 'root',
          lambda t, th, co: mix(PUR_D, PUR, 0.7 * ss(0.0, 0.08, co.z)) if hypot(co.x, co.y) > 1.0 else DARK, n=48)
    pl = plates(WALL_D, WALL, 20 * D, 2)
    def wall(t, th, co):
        return DARK if hypot(co.x, co.y) < 1.0 else pl(th - 10 * D, ss(0.08, 0.30, co.z))
    lathe(b, [(0.012, 0.08), (R_DRUM + 0.03, 0.08), (R_DRUM + 0.03, 0.12), (R_DRUM, 0.14), (R_DRUM, Z_DRUM), (0.012, Z_DRUM)], 'drum', wall, n=72)
    # the violet band between two silver beads
    lathe(b, [(1.0, Z_DRUM - 0.02), (R_DRUM + 0.045, Z_DRUM - 0.02), (R_DRUM + 0.045, Z_DRUM + 0.012), (R_DRUM + 0.03, Z_DRUM + 0.02),
              (R_DRUM + 0.03, Z_BAND - 0.02), (R_DRUM + 0.045, Z_BAND - 0.012), (R_DRUM + 0.045, Z_BAND + 0.015), (1.0, Z_BAND + 0.015)], 'drum',
          lambda t, th, co: mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(5 * th)) if abs(co.z - (Z_DRUM + Z_BAND) / 2 - 0.002) > 0.045 else SILVER_D, n=72)
    lathe(b, [(1.0, Z_DRUM + 0.018), (R_DRUM + 0.036, Z_DRUM + 0.018), (R_DRUM + 0.036, Z_BAND - 0.018), (1.0, Z_BAND - 0.018)], 'drum',
          lambda t, th, co: mix(mix(DARK, PUR_D, 0.6), PUR, 0.05 + 0.45 * ss(0.4, 0.9, hsh(floor(th / (5 * D)), 4))), n=72, mat=INLAY)

def build_arcade(b):
    """A pointed window with a mullion in every slot between the ribs, a small pilaster and a band gem where no rib stands."""
    for q, a in enumerate(SLOTS):
        o, t, n = P(R_DRUM + 0.006, a, 0), tng(a), rad(a)
        pane(b, o, t, parch(0.105, 0.53, 0.17), 'win')
        arch_tube(b, o + n * 0.012, t, parch(0.125, 0.56, 0.15), (0.024, 0.026), 'drum', edge(SILVER, SILVER_L, 0.6), n)
        box(b, o + n * 0.008 + Z * 0.16, o + n * 0.008 + Z * 0.46, 0.014, 0.014, 'drum', SILVER, n, e=4, n=4, k=2)
        box(b, o + n * 0.01 - t * 0.14 + Z * 0.155, o + n * 0.01 + t * 0.14 + Z * 0.155, 0.022, 0.022, 'drum', SILVER_L, n, e=5, n=6, k=2)
    for a in BGEMS:
        n = rad(a)
        b.tube([P(R_DRUM + 0.03, a, z) for z in (0.09, 0.14, 0.50, 0.585)], [(0.06, 0.035), (0.045, 0.03), (0.04, 0.03), (0.06, 0.04)], 'drum',
               edge(SILVER, SILVER_L, 0.6), n=8, up=n, e=5, capk=0.1)
        gem(b, P(R_DRUM + 0.04, a, (Z_DRUM + Z_BAND) / 2), n, Z, 0.062, 0.10, 'drum', 'win')

def build_mid(b):
    pl = plates(SILVER, SILVER_L, 40 * D, 3)
    NA, NU = 48, 7
    def shell(i, j, co):
        th = atan2(co.y, co.x)
        seam = ss(0.75, 1.0, abs(sin(4.5 * (th - 20 * D)))) if i % 3 else 0.5        # darker seams between the plates
        return mix(pl(th - 20 * D, 0.3 + 0.7 * i / NU), SILVER_D, 0.5 * seam * ss(NU, 1, i))
    rings = [[P(0.64 + (R_DRUM - 0.64) * cos(pi / 2 * i / NU), 2 * pi * j / NA, Z_BAND + 0.015 + 0.115 * sin(pi / 2 * i / NU)) for j in range(NA)]
             for i in range(NU + 1)]
    loft(b, rings, shell, 'mid')
    lathe(b, [(0.012, Z_MID0 - 0.01), (R_MID, Z_MID0 - 0.01), (R_MID, Z_MID1 - 0.05), (0.012, Z_MID1 - 0.05)], 'mid',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.5 else pl(th, ss(Z_MID0, Z_MID1, co.z)), n=36)
    band = lambda t, th, co: mix(mix(DARK, PUR_D, 0.6), PUR, 0.05 + 0.45 * ss(0.4, 0.9, hsh(floor(th / (7 * D)), 5)))
    lathe(b, [(0.5, Z_MID0 - 0.012), (R_MID + 0.05, Z_MID0 - 0.012), (R_MID + 0.05, Z_MID0 + 0.045), (R_MID + 0.02, Z_MID0 + 0.06), (0.5, Z_MID0 + 0.06)],
          'mid', band, n=36, mat=INLAY)
    lathe(b, [(0.5, Z_MID1 - 0.085), (R_MID + 0.04, Z_MID1 - 0.085), (R_MID + 0.055, Z_MID1 - 0.07), (R_MID + 0.055, Z_MID1 - 0.025), (0.5, Z_MID1 - 0.025)],
          'mid', band, n=36, mat=INLAY)
    lathe(b, [(0.5, Z_MID1 - 0.03), (R_TOP + 0.03, Z_MID1 - 0.03), (R_TOP + 0.03, Z_MID1), (R_TOP, Z_MID1 + 0.012), (0.5, Z_MID1 + 0.012)], 'mid',
          lambda t, th, co: mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(3 * th)), n=36)
    for a in MIDW:
        o, t, n = P(R_MID + 0.004, a, 0), tng(a), rad(a)
        pane(b, o, t, parch(0.064, Z_MID0 + 0.235, Z_MID0 + 0.075, 4), 'mwin')
        arch_tube(b, o + n * 0.01, t, parch(0.08, Z_MID0 + 0.255, Z_MID0 + 0.07, 4), (0.018, 0.02), 'mid', edge(SILVER, SILVER_L, 0.6), n, n=5)

def build_top(b):
    NA, NU = 36, 9
    u1 = top_u(0.17)
    pl = plates(SILVER, SILVER_L, 40 * D, 6)
    def shell(i, j, co):
        th = atan2(co.y, co.x)
        return mix(pl(th - 20 * D, 0.35 + 0.65 * i / NU), SILVER_D, 0.35 * ss(3, 0, i))
    loft(b, [[top_at(2 * pi * j / NA, R_TOP * cos(u1 * i / NU) ** EXP)[0] for j in range(NA)] for i in range(NU + 1)], shell, 'top')
    for a in [0.0] + [s * q * 40 * D for q in (1, 2, 3, 4) for s in (1, -1)]:      # thin ribs over the dome, below the tall ribs
        rs = [0.655, 0.60, 0.50, 0.38, 0.27, 0.19]
        b.tube([top_at(a, r, 0.004)[0] for r in rs], [(0.024, 0.014)] * len(rs), 'top', edge(SILVER_L, SILVER, 0.6), n=6, up=rad(a) + Z, e=4, capk=0.2)
    for q, a in enumerate(MIDW):                              # a diamond gem under a small pointed hood in every panel
        p, n = top_at(a, 0.50)
        up = (Z - n * n.z).normalized()
        gem(b, p, n, up, 0.038, 0.066, 'top', 'dgem')
        t = tng(a)
        b.tube([p + n * 0.012 + t * 0.085 - up * 0.10, p + n * 0.016 + t * 0.075 + up * 0.02, p + n * 0.02 + up * 0.14, p + n * 0.016 - t * 0.075 + up * 0.02,
                p + n * 0.012 - t * 0.085 - up * 0.10], [(0.014, 0.012)] * 5, 'top', inlay(), n=5, up=n, e=4, mat=INLAY, capk=0.3)
    prof = [top_at(0, r, off)[0] for r, off in ((0.30, -0.02), (0.30, 0.014), (0.285, 0.024), (0.245, 0.024), (0.23, 0.014), (0.23, -0.02))]
    lathe(b, [(p.x, p.z) for p in prof], 'top', lambda t, th, co: mix(PUR_D, PUR, 0.5 + 0.5 * sin(5 * th + 1)), n=24, mat=INLAY)
    lathe(b, [(0.012, Z_COL - 0.17), (0.215, Z_COL - 0.17), (0.215, Z_COL - 0.11), (0.17, Z_COL - 0.07), (0.15, Z_COL), (0.115, Z_COL), (0.105, Z_COL - 0.03),
              (0.012, Z_COL - 0.03)], 'top', lambda t, th, co: DARK if hypot(co.x, co.y) < 0.11 else mix(SILVER, SILVER_L, ss(Z_COL - 0.15, Z_COL, co.z)), n=16)
    b.tube([(0, 0, Z_COL - 0.035), (0, 0, Z_COL - 0.015), (0, 0, Z_COL + 0.005)], [0.11, 0.105, 0.06], 'pit',
           lambda t, th, co: mix(GEM_D, CR_CORE, ss(0.11, 0.02, hypot(co.x, co.y))), n=12, up=X, mat=GEM, caps=(False, True), capk=0.2)
    for s1 in (1, -1):                                        # four prongs holding the small crystal
        for s2 in (1, -1):
            a = s1 * (90 - s2 * 45) * D
            b.tube([P(0.16, a, Z_COL - 0.06), P(0.225, a, Z_COL + 0.10), P(0.215, a, Z_COL + 0.25), P(0.13, a, Z_COL + 0.38)],
                   [(0.036, 0.03), (0.032, 0.026), (0.026, 0.02), (0.008, 0.008)], 'top', edge(SILVER, SILVER_L, 0.6), n=6, k=9, up=rad(a), e=3, capk=0.5)
    shard(b, (0, 0, Z_COL + 0.22), 0.20, 0.10, 'apex', 3, n=4, core=0.6)

def build_rib(b, a, keys, bn, gn, tall):
    pts, rads, nrm = rib_path(a, keys)
    up = rad(a) * 0.7 + Z * 0.7
    dk = 0.15 + 0.3 * hsh(a, 5)
    def col(t, th, co):
        c = mix(SILVER, SILVER_D, dk * ss(0.4, 0.0, t) + 0.55 * ss(-0.2, -0.9, sin(th)))
        return mix(c, SILVER_L, ss(0.7, 0.98, abs(cos(th))) * ss(-0.1, 0.4, sin(th)))
    b.tube(pts, [tuple(r) for r in rads], bn, col, n=10, up=up, e=7, capk=0.5)
    # the violet inlay up the rib's face: wide and pointed at the foot, ending under the gem
    js = [j for j in range(1, RIB_K) if 0.10 < pts[j].z < 0.70]
    ws = [(rads[j][0] * 0.44 * ss(0.05, 0.22, pts[j].z) * ss(0.74, 0.58, pts[j].z) + 0.004, 0.012) for j in js]
    b.tube([pts[j] + nrm[j] * (rads[j][1] + 0.002) for j in js], ws, bn, inlay(), n=6, up=up, e=4, mat=INLAY, capk=0.5)
    w = keys[0][2]
    box(b, P(1.27, a, 0.065), P(1.50, a, 0.065), w + 0.02, 0.065, bn, edge(SILVER, SILVER_L, 0.8), Z, e=6, n=12, bev=0.2)
    p, n, tg = rib_gem(a, keys)
    gem(b, p, n, tg, 0.07 if tall else 0.058, 0.125 if tall else 0.10, bn, gn)

def build_ribs(b):
    for i, (a, tip) in enumerate(TALLS):
        build_rib(b, a, tall_keys(tip), 'rib%d' % i, 'gem%d' % i, True)
    for i, a in enumerate(SHORTS):
        build_rib(b, a, SHORT_KEYS, 'srib%d' % i, 'sgem%d' % i, False)

def build_webs(b):
    """Dark violet webs slung between the ribs of the flanks and the back, open below in a pointed arch."""
    NS, NZ = 8, 5
    for a0, a1 in WEBS:
        def at(s, v):
            sag = sin(pi * s)
            z0 = 0.62 + 0.30 * sag ** 0.8
            z = z0 + (1.16 - z0) * v
            return P(hull_r(z) - 0.03 - 0.10 * sag * (1 - 0.5 * v), (a0 + (a1 - a0) * s) * D, z)
        loft(b, [[at(j / NS, i / NZ) for j in range(NS + 1)] for i in range(NZ + 1)],
             lambda i, j, co: mix(mix(PUR_D, PUR, 0.2 + 0.5 * i / NZ), DARK, 0.45 * ss(0.5, 0.0, abs(j / NS - 0.5) * 2) * ss(NZ, 0, i)), 'web', closed=False)
        b.tube([at(j / NS, 0.0) for j in range(NS + 1)], [(0.022, 0.02)] * (NS + 1), 'web', edge(SILVER, SILVER_L, 0.5), n=5, e=3, capk=0.3)
        b.tube([at(j / NS, 1.0) for j in range(NS + 1)], [(0.02, 0.018)] * (NS + 1), 'web', edge(SILVER, SILVER_L, 0.5), n=5, e=3, capk=0.3)

def build_porch(b):
    XF = 1.26                                                 # the porch's face
    outer = parch(0.33, 1.0, 0.02, 6)
    def vault(i, j, co):
        return mix(mix(SILVER, SILVER_L, ss(0.3, 1.0, co.z)), SILVER_D, 0.5 * ss(0.30, 0.08, co.z))
    loft(b, [[(x, y, z) for y, z in outer] for x in (0.85, XF)], vault, 'porch', closed=False)
    b.tube([(0.80, 0, 1.0), (XF + 0.03, 0, 1.0)], [(0.03, 0.035)] * 2, 'porch', edge(SILVER_L, SILVER, 0.6), n=6, up=Z, e=3, capk=0.4)   # the ridge
    poly(b, [(XF, y, z) for y, z in outer], [mix(WALL_D, WALL, ss(0.1, 0.9, z)) for _, z in outer], 'porch', PLATE)
    door = parch(0.19, 0.70, 0.09, 6)
    poly(b, [(XF + 0.004, y, z) for y, z in door], [mix(DARK, PUR_D, ss(0.75, 0.2, z) * ss(0.25, 0.0, abs(y))) for y, z in door], 'porch', PLATE)
    glow = parch(0.10, 0.50, 0.10, 4)
    poly(b, [(XF + 0.007, y, z) for y, z in glow], [mix(PUR_D, PUR_L, ss(0.5, 0.12, z) * ss(0.12, 0.0, abs(y))) for y, z in glow], 'door', INLAY)
    arch_tube(b, (XF + 0.02, 0, 0), Y, parch(0.325, 0.995, 0.06, 6), (0.04, 0.045), 'porch', edge(SILVER, SILVER_L, 0.6), X, n=8)       # the gable
    arch_tube(b, (XF + 0.016, 0, 0), Y, parch(0.265, 0.875, 0.09, 6), (0.028, 0.03), 'porch',
              lambda t, th, co: mix(PUR_D, PUR_L, 0.2 + 0.8 * ss(0.5, 0.95, hsh(round(t * 20), 1))), X, mat=INLAY)                       # the rune band
    arch_tube(b, (XF + 0.022, 0, 0), Y, parch(0.215, 0.755, 0.09, 6), (0.03, 0.04), 'porch', edge(SILVER_L, SILVER, 0.6), X, n=8)       # the door's frame
    box(b, (XF - 0.05, 0, 0.045), (XF + 0.07, 0, 0.045), 0.36, 0.045, 'porch', edge(SILVER, SILVER_D, 0.85), Z, e=8, n=12, bev=0.15)    # the sill
    gem(b, (XF + 0.045, 0, 0.875), X, Z, 0.05, 0.085, 'porch', 'pgem')
    b.tube([(XF - 0.01, 0, 0.99), (XF - 0.01, 0, 1.06), (XF - 0.01, 0, 1.20)], [0.035, 0.028, 0.004], 'porch', SILVER_L, n=6, up=X, capk=0.3)   # the finial
    # round steps in front of the door (part of the bare base)
    with moved(b, Matrix.Translation((XF - 0.02, 0, 0))):
        for q, (r, z) in enumerate(((0.26, 0.03), (0.21, 0.06), (0.16, 0.09))):
            lathe(b, [(0.012, z - 0.03), (r, z - 0.03), (r, z), (0.012, z)], 'root',
                  lambda t, th, co, q=q: mix(SILVER_D, SILVER_L, 0.35 + 0.25 * q), n=12, a0=-pi / 2, a1=pi / 2)

def build_spires(b):
    for i, s in enumerate((1, -1)):
        bn = 'spire%d' % i
        def at(z, dx=0.0): return V((1.24 + dx, s * 0.47, z))
        def col(t, th, co):
            c = mix(SILVER_D, SILVER, ss(0.0, 0.5, co.z))
            return mix(c, SILVER_L, 0.6 * ss(0.5, 1.0, sin(4 * th)) * ss(0.2, 0.6, co.z))
        zs = (0.0, 0.05, 0.12, 0.60, 1.13, 1.17, 1.21)
        rs = (0.15, 0.15, 0.13, 0.105, 0.078, 0.092, 0.092)
        b.tube([at(z) for z in zs], rs, bn, col, n=10, up=X, caps=(True, False), capk=0.02)
        b.tube([at(1.21), at(1.24), at(1.27)], [0.07, 0.072, 0.07], bn,
               lambda t, th, co: mix(GEM_D, GEM_L, 0.4 + 0.6 * sin(pi * t)), n=10, up=X, mat=GEM, caps=(False, False))
        b.tube([at(1.27), at(1.275), at(1.31), at(1.50), at(1.66)], [0.07, 0.088, 0.078, 0.04, 0.004], bn,
               lambda t, th, co: mix(SILVER, SILVER_L, 0.5 + 0.5 * cos(th - 2.6)), n=10, up=X, caps=(False, True), capk=0.5)
        for q in range(4):                                    # pointed leaves cladding the foot
            a = (45 + 90 * q) * D
            b.tube([at(0.03) + rad(a) * 0.125, at(0.22) + rad(a) * 0.118, at(0.40) + rad(a) * 0.106], [(0.075, 0.022), (0.06, 0.02), (0.008, 0.008)], bn,
                   edge(SILVER_L, SILVER, 0.5), n=6, up=rad(a), e=3, capk=0.5)
        for z, sz in ((0.56, 1.0), (0.92, 0.7)):              # gems facing the front and the flank
            r = 0.105 + (0.078 - 0.105) * (z - 0.60) / 0.53
            for d in (X, Y * s):
                gem(b, at(z) + d * (r - 0.012), d, Z, 0.034 * sz, 0.07 * sz, bn, bn)
        # a low curved rail down to a post that carries a small floating crystal
        pn = 'post%d' % i
        post = V((1.45, s * 0.30, 0))
        b.tube([at(0.30, 0.10), V((1.40, s * 0.40, 0.20)), post + Z * 0.10, post + Z * 0.085 + X * 0.03], [(0.03, 0.035), (0.028, 0.03), (0.024, 0.024), (0.01, 0.01)],
               bn, edge(SILVER, SILVER_L, 0.6), n=6, k=8, up=Z, e=3, capk=0.5)
        cyl(b, post, post + Z * 0.10, 0.042, 'root', lambda t, th, co: mix(SILVER_D, SILVER_L, t), X, n=8)
        shard(b, post + Z * 0.22, 0.075, 0.03, pn, 70 + i)

def build_float(b):
    """The great cut gem, the broken ring round it and the shards."""
    N, R = 10, 0.38
    c = V((0, 0, Z_GEM))
    G = [c + P(R * (1.0 if i % 2 else 0.97), 2 * pi * i / N, 0) for i in range(N)]
    T = [c + P(R * 0.58, 2 * pi * (i + 0.5) / N, 0.10) for i in range(N)]
    Lw = [c + P(R * 0.50, 2 * pi * (i + 0.5) / N, -0.10) for i in range(N)]
    top, cul = c + Z * 0.11, c - Z * 0.20
    core = lambda p: 0.75 * ss(R * 0.40, 0.0, hypot(p.x, p.y)) * ss(-0.12, 0.05, p.z - Z_GEM)
    for i in range(N):
        j = (i + 1) % N
        facet(b, [G[i], G[j], T[i]], c, 'big', 100 + i, core, -0.22, 0.75)             # crown
        facet(b, [T[i], G[j], T[j]], c, 'big', 120 + i, core, -0.30, 0.75)
        facet(b, [T[i], T[j], top], c, 'big', 140 + i, core, -0.42 + 0.26 * (i % 2), 0.4)              # table, brightest in the middle
        facet(b, [G[j], G[i], Lw[i]], c - Z * 0.3, 'big', 160 + i)        # pavilion: the shadowed underside
        facet(b, [Lw[i], G[j], Lw[j]], c - Z * 0.3, 'big', 180 + i)
        facet(b, [Lw[j], cul, Lw[i]], c - Z * 0.3, 'big', 200 + i)
    for q in range(6):                                        # six equal arcs, so the ring can turn a sixth per loop
        a0 = (q * 60 + 9) * D
        b.tube([c + P(R_RING, a0 + 42 * D * i / 6, 0) for i in range(7)], [(0.032, 0.045)] * 7, 'ring',
               lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(-0.3, 0.8, sin(th))), SILVER_D, 0.5 * ss(-0.3, -0.9, sin(th))), n=6, up=Z, e=6, capk=0.15)
    for i, (a, r, z, h, rr) in enumerate(SHARDS):
        shard(b, P(r, a * D, z), h, rr, 'sh%d' % i, 30 + i)

def build(b):
    build_base(b)
    build_arcade(b)
    build_mid(b)
    build_top(b)
    build_ribs(b)
    build_webs(b)
    build_porch(b)
    build_spires(b)
    build_float(b)

# ------------------------------------------------------------------ clips
NT, NS_, NSH = len(TALLS), len(SHORTS), len(SHARDS)
RIBN = ['rib%d' % i for i in range(NT)] + ['srib%d' % i for i in range(NS_)]
GEMN = ['gem%d' % i for i in range(NT)] + ['sgem%d' % i for i in range(NS_)]
SHN = ['sh%d' % i for i in range(NSH)]
MOVED = ['big', 'ring', 'apex'] + SHN
SCALED = MOVED + RIBN + GEMN + ['drum', 'win', 'mid', 'mwin', 'top', 'dgem', 'pit', 'web', 'porch', 'pgem', 'door', 'spire0', 'spire1', 'post0', 'post1']
OFF = (0.02, 0.02, 0.02)
ORDER = sorted(range(NT), key=lambda i: (atan2(sin(TALLS[i][0] + 2.0), cos(TALLS[i][0] + 2.0))))   # round the building

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['ring'] = (Rz(15 * D * sin(w)), (0, 0, 0.02 * sin(w + 1.0)))   # the arcs' paint differs: a quarter step each way, and back
    fk['big'] = (Rz(7 * D * sin(w)), (0, 0, 0.035 * sin(w)))
    sc['big'] = (1 + 0.03 * sin(2 * w + 0.5), 1 + 0.05 * sin(2 * w + 0.5 + pi), 1 + 0.03 * sin(2 * w + 0.5))
    fk['apex'] = (Rz(25 * D * sin(w)), (0, 0, 0.02 * sin(w + 2.0)))
    sc['apex'] = uni(1 + 0.05 * sin(2 * w))
    for i, n in enumerate(SHN):
        ph = 2 * pi * hsh(i, 3)
        fk[n] = (Rz(20 * D * sin(w + ph)), (0, 0, (0.03 + 0.02 * hsh(i, 4)) * sin(w + ph)))
        sc[n] = uni(1 + 0.10 * sin(2 * w + ph))
    for k, i in enumerate(ORDER):                            # a pulse runs round the tall ribs' gems
        sc['gem%d' % i] = uni(1 + 0.25 * max(0.0, cos(w - k * 2 * pi / NT)) ** 4)
    for i in range(NS_):
        sc['sgem%d' % i] = uni(1 + 0.2 * max(0.0, cos(w + pi + i * 2 * pi / NS_)) ** 4)
    sc['pgem'] = uni(1 + 0.2 * max(0.0, cos(w + 0.4)) ** 4)
    p = 1 + 0.06 * sin(2 * w)
    sc['pit'] = (p, 1 + 0.5 * sin(2 * w), p)
    for i in range(2):
        sc['post%d' % i] = uni(1 + 0.12 * sin(w + 3.0 * i))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def rise(f, t0, t1, home, src):
    """Offset of a floating part that rises from the point src to its home between frames t0 and t1."""
    k = 1 - curve([(t0, 0.0, 's'), (t1, 1.0, 'o')], f)
    return tuple((s - h) * k for s, h in zip(src, home))

def construct(f):
    fk, sc = rest()
    sc['drum'] = (1.0, curve([(0, 0.02, 's'), (8, 1.05, 'o'), (10, 1.0, 's')], f), 1.0)     # the drum rises out of the plinth
    sc['mid'] = uni(curve([(5, 0.05, 's'), (15, 1.03, 'o'), (18, 1.0, 's')], f))            # the tiers swell out of it
    sc['top'] = uni(curve([(11, 0.05, 's'), (22, 1.04, 'o'), (25, 1.0, 's')], f))
    sc['porch'] = (1.0, curve([(10, 0.02, 's'), (18, 1.06, 'o'), (21, 1.0, 's')], f), 1.0) if f >= 10 else OFF
    for i in range(2):
        sc['spire%d' % i] = OFF if f < 16 + 3 * i else (1.0, grow(f, 16 + 3 * i, 11), 1.0)
        sc['post%d' % i] = OFF if f < 30 + 3 * i else uni(grow(f, 30 + 3 * i, 6))
    for k, i in enumerate(ORDER):                            # the ribs grow from their feet one by one
        sc['rib%d' % i] = uni(grow(f, 14 + 2.6 * k, 10))
    for i in range(NS_):
        sc['srib%d' % i] = uni(grow(f, 30 + 2.5 * i, 9))
    sc['web'] = OFF if f < 38 else uni(curve([(38, 0.3, 's'), (47, 1.0, 'o')], f))
    c = curve([(40, 0.90, 's'), (46, 1.0, 's')], f)
    sc['win'] = (c, 1.0, c)                                  # the panes and band gems slide out of the wall
    c = curve([(44, 0.80, 's'), (50, 1.0, 's')], f)
    sc['mwin'] = (c, 1.0, c)
    c = curve([(47, 0.70, 's'), (53, 1.0, 's')], f)
    sc['dgem'] = (c, 1.0, c)
    sc['door'] = uni(grow(f, 44, 6))
    for k, n in enumerate(GEMN + ['pgem']):                  # the gems light
        sc[n] = uni(curve([(46 + 1.1 * k, 0.02, 's'), (48 + 1.1 * k, 1.25, 'o'), (50 + 1.1 * k, 1.0, 's')], f))
    sc['pit'] = uni(grow(f, 42, 6))
    src = (0, 0, Z_COL - 0.08)                               # everything that floats rises out of the collar
    sc['apex'] = OFF if f < 44 else uni(grow(f, 44, 9))
    sc['big'] = OFF if f < 50 else uni(curve([(50, 0.03, 's'), (64, 1.06, 'o'), (68, 1.0, 's')], f))
    fk['big'] = (Rz(curve([(50, -2.5, 's'), (68, 0.0, 'o')], f)), rise(f, 50, 62, (0, 0, Z_GEM), src))
    sc['ring'] = OFF if f < 58 else uni(curve([(58, 0.03, 's'), (68, 1.05, 'o'), (72, 1.0, 's')], f))
    fk['ring'] = (Rz(curve([(58, 1.6, 's'), (72, 0.0, 'o')], f)), rise(f, 56, 64, (0, 0, Z_GEM), (0, 0, Z_GEM - 0.25)))
    for i, (a, r, z, _, _) in enumerate(SHARDS):
        t0 = 58 + 1.2 * i
        sc['sh%d' % i] = OFF if f < t0 else uni(grow(f, t0, 5))
        fk['sh%d' % i] = (I4, rise(f, t0, t0 + 5.5, tuple(P(r, a * D, z)), (0, 0, Z_GEM)))
    return fk, planted, sc

# ------------------------------------------------------------------ paint
NOTE = ('The violet gems and crystals, the glowing violet windows and the violet bands and strips glow exactly as rendered: keep their '
        'shapes and paint nothing over them. Keep every rib, blade, spire and arch exactly where the render shows it and add no parts.')

UNIT = dict(
    slug='templar_conclave_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/templar_conclave_dome_idle.png',
    describe='an alien psionic council hall: a tiered round tower of pale polished silver with a low drum whose arcade of pointed gothic windows glows violet, a dark violet band, a shoulder dome of silver plates, a narrower drum with pointed windows between two violet bands, and an upper dome with thin ribs, small diamond gems and a collar holding a small floating violet crystal between four prongs; heavy curved silver ribs with a violet inlay strip and a glowing diamond gem each stand on flared feet, sweep inward and rise as a crown of tall pointed blades round the upper dome, with dark violet webs slung between the ribs at the sides and back; on the front a gabled porch with a pointed dark door, violet tracery and a diamond gem, between two tall slender silver spires with a glowing violet band, and round steps; above the tower floats a large cut violet gem inside a broken ring of six silver arcs, with small violet shards',
    paint_style='smooth polished alien silver metal with bevelled edges, fine engraved panel lines, cool violet-grey shadows, dark violet enamel bands with faint lighter rune lines, glowing violet diamond gems and crystals, dark violet recesses. Strong contrast between pale silver and the dark violet bands, webs and shadows. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
