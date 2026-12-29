"""Cybernetics Conduit Dome (cosmic_enclave research building, footprint 3 x 3 cells = 3 x 3 m): a tall silver conduit
tower. Eight heavy arched buttresses with violet toe caps and violet inlays stand on a round plinth with a glowing
band and lean against a dark bell-shaped skirt; above a glowing waist ring a round column with silver and dark violet
panels, glowing circuit lines and two armoured strips carries an eight-sided head with four large diamond gems on
hexagonal plaques; out of a glowing cup on the head a large violet crystal floats, three segmented pipes that end in
blades wind round it, and two arms at the sides carry a blade in a floating ring each. Segmented pipes with brass
flanges loop out of the column, one of them down into a canister on the plinth.
Run: ../../kit/unit.sh buildings/cybernetics_conduit_dome stills clip=Idle clip=Construct

The artwork's viewer stands at azimuth PHI0 (where the game camera stands), so the game still shows the artwork's
side; angles named phi below are measured from there. The flanks differ, so the paint has an unmirrored 'side' and an
added 'left' view. No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the
part they sit in. Idle: the crystal bobs and twists, its shards counter-bob, the rings wobble round their blades,
pulses run round the gems, the pool and the glowing hoses breathe. Construct: buttresses grow from the plinth, the
skirt and the column rise, pipes push out, the head swells, arms, rings and winding pipes grow, the crystal rises out
of the cup, the lines and gems light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, degrees, sqrt

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.76, 0.77, 0.83); SILVER_L = L(0.92, 0.93, 0.96); SILVER_D = L(0.40, 0.42, 0.52); DARK = L(0.15, 0.13, 0.22)
PIPE = L(0.50, 0.52, 0.57); PIPE_L = L(0.70, 0.72, 0.77); PIPE_D = L(0.24, 0.25, 0.31)
BRASS = L(0.64, 0.52, 0.38); BRASS_D = L(0.36, 0.27, 0.20)
PAN = L(0.31, 0.21, 0.44); PAN_D = L(0.17, 0.12, 0.27)
PUR = L(0.50, 0.28, 0.74); PUR_L = L(0.72, 0.48, 0.94); PUR_D = L(0.30, 0.16, 0.50)
CR_DEEP = L(0.36, 0.18, 0.82); CR_MID = L(0.72, 0.28, 0.96); CR_BRIGHT = L(0.86, 0.60, 1.0); CR_CORE = L(1.0, 0.58, 0.96)
GEM_D = L(0.48, 0.16, 0.82); GEM_L = L(0.90, 0.58, 1.0)
PLATE, CRYSTAL, GEM, INLAY = range(4)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.5),
    dict(name='Crystal', emit=0.45, rough=0.22, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.60, rough=0.25, paint=False),                        # gems, pool, bands, lines, glowing hoses
    dict(name='Inlay', emit=0.10, rough=0.3, coat=0.4, paint=False),             # violet enamel: toe caps, strips
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
PHI0 = -60                         # azimuth of the artwork's viewer: where the game camera stands

def az(phi): return (PHI0 + phi) * D
def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

LIGHT = (rad(az(-90)) * 0.8 + Z * 0.6).normalized()     # the artwork's light: from the viewer's upper left

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
R_PL = 1.12                        # plinth radius; the buttresses' toes reach the footprint's edge
SKIRT = [(0.94, 0.23), (0.94, 0.50), (0.94, 0.75), (0.93, 0.92), (0.90, 1.06), (0.82, 1.20), (0.71, 1.31), (0.64, 1.36)]   # the bell under the column (r, z)
R_COL, Z_COL0, Z_COL1 = 0.56, 1.36, 2.52
R_HEAD, Z_HEAD0, Z_HEAD1 = 0.68, 2.74, 3.15       # the eight-sided head (apothem)
Z_CUP = 3.25
NF = 8                             # buttresses, at phi = 45 i
BUT = [(1.43, 0.09, 0.20, 0.07), (1.39, 0.19, 0.20, 0.08), (1.27, 0.31, 0.195, 0.085), (1.14, 0.47, 0.19, 0.085), (1.06, 0.66, 0.185, 0.08),
       (1.02, 0.88, 0.18, 0.08), (0.97, 1.06, 0.175, 0.075), (0.87, 1.21, 0.165, 0.07), (0.76, 1.31, 0.15, 0.06)]   # r, z, half width, half thickness
BUT_K = 20
PLAQUES = (45, -45, 135, -135)     # the head's gem plaques
KITES = (-45, 135)                 # buttresses that carry a kite plaque and an armoured strip up the column
PANELS = (45, -90, 180)            # column sectors that are dark violet with glowing lines
ANT = (90, -90)                    # the arms with a blade and a ring
R_ANT, Z_RING = 0.86, 3.62
HELIX = [(-70, 160, 4.12, 0.52), (50, 170, 3.95, 0.46), (170, 150, 3.78, 0.42)]   # socket phi, turn, top z, blade length
CANS = (26, -154)

def skirt_r(z):
    for (r0, z0), (r1, z1) in zip(SKIRT, SKIRT[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0))
    return SKIRT[-1][0]

def but_path(a):
    """A buttress's centre line from its toe up to the waist: points, (half width, half thickness), outward normals."""
    pts = cr([P(r, a, z) for r, z, _, _ in BUT], BUT_K)
    rads = cr([V((w, t)) for _, _, w, t in BUT], BUT_K)
    up = (rad(a) * 0.7 + Z * 0.7).normalized()
    nrm = []
    for j in range(BUT_K):
        tg = (pts[min(j + 1, BUT_K - 1)] - pts[max(j - 1, 0)]).normalized()
        nrm.append((up - tg * up.dot(tg)).normalized())
    return pts, rads, nrm

def helix(k, s):
    """Point at fraction s of winding pipe k: straight up out of its socket, then round the crystal."""
    phi, turn, ztop, _ = HELIX[k]
    r = 0.50 + 0.03 * sin(pi * min(1.0, s / 0.6)) - 0.15 * ss(0.55, 1.0, s)
    return P(r, az(phi + turn * s ** 1.5), Z_HEAD1 + 0.02 + (ztop - Z_HEAD1) * s ** 0.85)

def ghelix(k, s):
    """Point at fraction s of glowing hose k, wound the other way inside the pipes."""
    return P(0.34 + 0.04 * sin(pi * s), az(110 + 180 * k - 150 * s), Z_CUP - 0.06 + 0.80 * s ** 0.9)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for i in range(NF):
    bone('ft%d' % i, P(0.95, az(45 * i), 0.10), P(1.05, az(45 * i), 0.10), 'root')
bone('skirt', (0, 0, 0.14), (0, 0, 0.34), 'root')
bone('can', (0, 0, 0.12), (0, 0, 0.22), 'root')
bone('col', (0, 0, 1.30), (0, 0, 1.50), 'skirt')
bone('lines', (0, 0, 1.9), (0, 0, 2.1), 'col')
bone('hoses', (0, 0, 1.9), (0, 0, 2.1), 'col')
bone('head', (0, 0, 2.50), (0, 0, 2.70), 'col')
bone('pool', (0, 0, Z_CUP - 0.10), (0, 0, Z_CUP), 'head')
bone('glow', (0, 0, Z_CUP - 0.10), (0, 0, Z_CUP + 0.1), 'head')
bone('crystal', (0, 0, 3.30), (0, 0, 3.50), 'head')
for k in range(2):
    bone('shard%d' % k, (0, 0, 3.45), (0, 0, 3.6), 'crystal')
for k, (phi, _, _, _) in enumerate(HELIX):
    bone('hx%d' % k, P(0.50, az(phi), Z_HEAD1 - 0.05), P(0.50, az(phi), Z_HEAD1 + 0.1), 'head')
for k, phi in enumerate(ANT):
    bone('ant%d' % k, P(0.58, az(phi), 2.95), P(0.72, az(phi), 3.0), 'head')
    bone('ring%d' % k, P(R_ANT, az(phi), Z_RING), P(R_ANT, az(phi), Z_RING + 0.1), 'ant%d' % k)
GEMS = [('g%d' % k, 'head', P(R_HEAD + 0.07, az(phi), 2.88), rad(az(phi))) for k, phi in enumerate(PLAQUES)]
GEMS += [('g%d' % (4 + k), 'skirt', P(0.92, az(phi), 1.22), rad(az(phi))) for k, phi in enumerate(KITES)]
GEMS += [('g%d' % (6 + k), 'can', P(1.145, az(phi), 0.50), rad(az(phi))) for k, phi in enumerate(CANS)]
for n, par, p, d in GEMS:
    bone(n, p - d * 0.04, p + d * 0.06, par)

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

def best_up(pts):
    """A fixed `up` for a tube along pts that is nowhere close to the tube's direction."""
    tgs = [(q - p).normalized() for p, q in zip(pts, pts[1:])]
    cands = [V(c).normalized() for c in ((0, 0, 1), (1, 0, 0), (0, 1, 0), (1, 1, 0), (1, -1, 0), (1, 0, 1), (0, 1, 1), (1, 0, -1), (0, 1, -1),
                                        (1, 1, 1), (1, -1, 1), (-1, 1, 1), (1, 1, -1))]
    return max(cands, key=lambda c: min(1 - abs(c.dot(t)) for t in tgs))

def pipe_col(seg):
    """Segmented grey pipe: a dark joint every 1 / seg of its length, lighter along one side."""
    def col(t, th, co):
        f = (t * seg) % 1.0
        c = mix(PIPE, PIPE_L, 0.5 + 0.5 * sin(th + 0.8))
        return mix(c, PIPE_D, ss(0.40, 0.49, abs(f - 0.5)))
    return col

def flange(b, p, d, r, bone_):
    """A brass collar round a pipe of radius r at p, its axis along d."""
    d = V(d).normalized()
    cyl(b, V(p) - d * 0.025, V(p) + d * 0.05, r * 1.5, bone_, lambda t, th, co: mix(BRASS, BRASS_D, ss(0.3, 0.9, abs(t - 0.5) * 2)),
        d.orthogonal(), n=10, bev=0.2)

def hose(b, pts, r, bone_, k=14, n=8, ends=(True, True)):
    """A segmented pipe along pts (resampled as a smooth curve) with brass flanges at its ends."""
    pts = [V(p) for p in pts]
    sm = cr(pts, k)
    ln = sum((q - p).length for p, q in zip(sm, sm[1:]))
    seg = max(2, round(ln / 0.19))
    b.tube(sm, [r] * k, bone_, pipe_col(seg), n=n, up=best_up(sm), capk=0.3,
           mod=lambda t, th: 1 - 0.07 * ss(0.42, 0.5, abs((t * seg) % 1.0 - 0.5)))
    if ends[0]:
        flange(b, sm[0], sm[1] - sm[0], r, bone_)
    if ends[1]:
        flange(b, sm[-1], sm[-2] - sm[-1], r, bone_)

def gem(b, p, n, up, a, c, frame_bone, gem_bone, frame=SILVER):
    """A glowing diamond-shaped gem, a across and c along `up` (half sizes), in a raised silver setting on a surface
    through p with normal n."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.03, p + n * 0.026, p + n * 0.04], [(a * 1.6, c * 1.5), (a * 1.6, c * 1.5), (a * 1.2, c * 1.2)], frame_bone,
           lambda t, th, co: mix(frame, SILVER_L, t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.02, p + n * 0.046, p + n * 0.075], [(a, c), (a, c), (a * 0.42, c * 0.42)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.72 + 0.28 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

def plaque(b, c, n, up, outline, thick, bone_, c0=SILVER, c1=SILVER_L):
    """A bevelled plate with the given outline [(across, along up), ...] lying on a surface through c with normal n."""
    c, n = V(c), V(n).normalized()
    up = (V(up) - n * V(up).dot(n)).normalized()
    side = up.cross(n)
    def ring(s, off):
        return [c + side * x * s + up * y * s + n * off for x, y in outline]
    loft(b, [ring(1.0, -0.06), ring(1.0, thick), ring(0.80, thick + 0.028)], lambda i, j, co: (SILVER_D, c0, c1)[i], bone_, smooth=False)
    poly(b, ring(0.80, thick + 0.028), c1, bone_, PLATE)

def crystal_tone(k, t):
    """Facet tone k (0 shadow side: blue-violet, 0.5 violet, 1 lit side: pale lilac) at height fraction t; the lower
    point glows pink from the pool."""
    k = max(0.0, min(1.0, k + 0.16 * (t - 0.5)))
    c = mix(mix(CR_DEEP, CR_MID, k / 0.5), CR_BRIGHT, (k - 0.5) / 0.5)
    return mix(c, CR_CORE, 0.5 * ss(0.34, 0.0, t))

def crystal(b, base, axis, h, r, bone_, seed, girdle=0.70, mid=True):
    """A six-sided crystal with a point at both ends and unequal sides: base is the lower point, h the length, r the
    thickness at the girdle. mid adds a ring of corners so that the long lower sides break into facets."""
    base, axis = V(base), V(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1)
    rot = hsh(seed, 1) * 60

    def ring(lvl, rr, hh, jit):
        out = []
        for i in range(6):
            ang = (rot + i * 60 + 16 * (hsh(seed, i, 2) - 0.5)) * D
            out.append(base + axis * (hh + jit * h * (hsh(seed, i, 4 + lvl) - 0.5)) * 1.0 + (e1 * cos(ang) + e2 * sin(ang)) * rr * (0.86 + 0.26 * hsh(seed, i, 3)))
        return out
    rings = [ring(1, r * 0.62, 0.34 * h, 0.10)] if mid else []
    rings.append(ring(2, r, girdle * h, 0.07))
    tip = base + axis * h + (e1 * (hsh(seed, 8) - 0.5) + e2 * (hsh(seed, 9) - 0.5)) * r * 0.3
    faces = [(base, rings[0][(i + 1) % 6], rings[0][i]) for i in range(6)]
    for q, (r0, r1) in enumerate(zip(rings, rings[1:])):
        for i in range(6):
            j = (i + 1) % 6
            if (i + q) % 2:
                faces += [(r0[i], r0[j], r1[j]), (r0[i], r1[j], r1[i])]
            else:
                faces += [(r0[i], r0[j], r1[i]), (r0[j], r1[j], r1[i])]
    faces += [(rings[-1][i], rings[-1][(i + 1) % 6], tip) for i in range(6)]
    for f, pts in enumerate(faces):
        c = sum(pts, V((0, 0, 0))) / len(pts)
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if n.dot(c - (base + axis * (c - base).dot(axis))) < 0:
            n = -n
        k = 0.42 + 0.62 * n.dot(LIGHT) + 0.30 * (hsh(seed, f, 7) - 0.5)
        poly(b, pts, [crystal_tone(k, (p - base).dot(axis) / h) for p in pts], bone_, CRYSTAL)

def inlay(c0=PUR, c1=PUR_L):
    """Violet enamel: brighter along the middle of the strip."""
    return lambda t, th, co: mix(mix(c0, PUR_D, 0.5 * hsh(round(t * 9), 3)), c1, ss(0.3, 1.0, sin(th)) * 0.8)

def glowline(b, pts, bone_, r=0.012):
    """A thin glowing line through points on a surface."""
    b.tube(pts, [r] * len(pts), bone_, lambda t, th, co: mix(GEM_L, GEM_D, 0.6 * abs(2 * t - 1)), n=4, mat=GEM, up=best_up([V(p) for p in pts]))

def blade(b, p, up, ln, w, bone_, a):
    """A flat silver blade standing at p: ln long, w half wide across the radius at angle a, with a violet inlay on
    its outer face."""
    p, up = V(p), V(up).normalized()
    ts = (0.0, 0.10, 0.22, 0.55, 0.85, 1.0)
    ws = (0.55, 1.0, 0.80, 0.62, 0.42, 0.10)
    b.tube([p + up * ln * t for t in ts], [(w * k, 0.042 * (0.5 + 0.5 * k)) for k in ws], bone_,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.6, 1.0, abs(cos(th)))), SILVER_D, 0.4 * ss(0.3, 0.0, t)),
           n=8, up=rad(a), e=3.5, capk=0.5)
    b.tube([p + up * ln * t + rad(a) * 0.034 for t in (0.10, 0.25, 0.50, 0.70)], [(w * 0.34, 0.008), (w * 0.26, 0.008), (w * 0.2, 0.007), (w * 0.08, 0.005)],
           bone_, inlay(), n=4, up=rad(a), mat=INLAY, capk=0.5)

def torus(b, c, R, r, bone_, color, m=28, n=8):
    """A horizontal ring round c."""
    rings = []
    for i in range(m + 1):
        a = 2 * pi * i / m
        rings.append([V(c) + rad(a) * (R + r * cos(2 * pi * j / n)) + Z * r * 1.15 * sin(2 * pi * j / n) for j in range(n)])
    loft(b, rings, lambda i, j, co: color(2 * pi * i / m, 2 * pi * j / n), bone_)

def phi_of(th):
    return (degrees(th) - PHI0 + 180) % 360 - 180

# ------------------------------------------------------------------ model
def build_base(b):
    lathe(b, [(0.012, 0.0), (R_PL, 0.0), (R_PL, 0.07), (R_PL - 0.04, 0.10), (0.012, 0.10)], 'root',
          lambda t, th, co: mix(SILVER_D, SILVER, 0.3 + 0.7 * ss(0.0, 0.08, co.z)) if hypot(co.x, co.y) > 0.9 else SILVER_D, n=48)
    lathe(b, [(0.8, 0.10), (R_PL - 0.07, 0.10), (R_PL - 0.07, 0.155), (0.8, 0.155)], 'root',
          lambda t, th, co: mix(mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(5 * th + 1)), PUR_D, 0.5 * ss(0.03, 0.0, abs(co.z - 0.1275) - 0.0)), n=48, mat=GEM)
    lathe(b, [(0.012, 0.155), (R_PL - 0.03, 0.155), (R_PL - 0.03, 0.20), (R_PL - 0.07, 0.23), (0.012, 0.23)], 'root',
          lambda t, th, co: mix(SILVER, SILVER_L, ss(0.16, 0.23, co.z)) if hypot(co.x, co.y) > 0.9 else SILVER_D, n=48)

ARCH_W, ARCH_Z = 11.5, 0.97          # half width (degrees) and top of the dark arched recess in each gap of the skirt

def arch_z(dp):
    """Height of a recess's edge dp degrees from the middle of its gap."""
    return 0.25 + (ARCH_Z - 0.25) * sqrt(max(0.0, 1 - (dp / ARCH_W) ** 2))

def build_skirt(b):
    def col(t, th, co):
        if hypot(co.x, co.y) < 0.3:
            return DARK
        phi = phi_of(th)
        s = floor(phi / 45)
        dp = phi - (s * 45 + 22.5)
        if abs(dp) < ARCH_W and co.z < arch_z(dp) - 0.02:
            return mix(mix(PAN_D, PAN, 0.3 + 0.7 * hsh(s, 3)), DARK, 0.5 * ss(0.9, 0.3, co.z))
        return mix(mix(SILVER, SILVER_L, 0.3 + 0.7 * hsh(s, 6)), SILVER_D, 0.5 * ss(1.0, 0.4, co.z))
    lathe(b, [(0.012, 0.23)] + SKIRT + [(0.012, 1.36)], 'skirt', col, n=96)
    # the glowing waist band and the silver ring above it
    lathe(b, [(0.5, 1.33), (0.665, 1.33), (0.675, 1.36), (0.675, 1.415), (0.5, 1.415)], 'skirt',
          lambda t, th, co: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(4 * th + 2)), n=48, mat=GEM)
    lathe(b, [(0.5, 1.415), (0.65, 1.415), (0.65, 1.47), (0.61, 1.50), (0.5, 1.50)], 'skirt',
          lambda t, th, co: mix(SILVER, SILVER_L, ss(1.42, 1.50, co.z)), n=48)
    for i in range(NF):   # a glowing line round each recess
        phi = 22.5 + 45 * i
        dps = [ARCH_W * sin(pi / 2 * (j / 6 - 1)) for j in range(13)]
        glowline(b, [P(skirt_r(arch_z(dp)) + 0.004, az(phi + dp), max(0.26, arch_z(dp))) for dp in dps], 'skirt', 0.016)

def build_buttresses(b):
    for i in range(NF):
        phi = 45 * i
        a, bn = az(phi), 'ft%d' % i
        pts, rads, nrm = but_path(a)
        upv = rad(a) * 0.7 + Z * 0.7
        dk = 0.15 + 0.3 * hsh(i, 5)
        def col(t, th, co, dk=dk):
            c = mix(SILVER, SILVER_D, dk * ss(0.6, 0.0, t) + 0.55 * ss(-0.2, -0.9, sin(th)))
            return mix(c, SILVER_L, ss(0.7, 0.98, abs(cos(th))) * ss(-0.1, 0.4, sin(th)))
        b.tube(pts, [tuple(r) for r in rads], bn, col, n=12, up=upv, e=5, capk=0.12)
        # the web under the arch
        b.tube([p - n * (r[1] + 0.10) for p, n, r in zip(pts, nrm, rads)][3:], [(r[0] * 0.55, 0.14) for r in rads][3:], bn,
               lambda t, th, co: mix(SILVER_D, DARK, 0.3 + 0.4 * ss(0.2, 0.8, t)), n=8, up=upv, e=4, capk=0.1)
        # the violet inlay along the back: wide and pointed above the toe, a strip above; a kite's buttress stops short
        j0, j1 = 2, BUT_K - 2
        wide = 0.09 if i % 2 else 0.07
        ws = [wide * ss(j0 - 0.5, j0 + 1.5, j) * (1 - 0.45 * ss(5, 9, j)) * ss(j1 + 0.4, j1 - 1.2, j) + 0.004 for j in range(j0, j1 + 1)]
        b.tube([pts[j] + nrm[j] * (rads[j][1] + 0.002) for j in range(j0, j1 + 1)], [(w, 0.013) for w in ws], bn, inlay(), n=8,
               up=upv, e=4, mat=INLAY, capk=0.5)
        # the toe: the footprint's edge, with a violet cap
        box(b, P(1.06, a, 0.105), P(1.47, a, 0.105), 0.22, 0.105, bn, edge(SILVER, SILVER_L, 0.8), Z, e=6, n=12, bev=0.2)
        box(b, P(1.38, a, 0.10), P(1.50, a, 0.10), 0.13, 0.085, bn, lambda t, th, co: mix(PUR, PUR_L, ss(0.0, 1.0, sin(th))), Z, e=6, n=8,
            mat=INLAY, bev=0.25)
    for k, phi in enumerate(KITES):   # the kite plaque with its gem at the top of two buttresses
        a = az(phi)
        bn = 'skirt'
        n = (rad(a) * 0.9 + Z * 0.42).normalized()
        c = P(0.875, a, 1.25)
        plaque(b, c, n, Z, [(0, 0.30), (0.21, 0.06), (0.10, -0.36), (-0.10, -0.36), (-0.21, 0.06)], 0.05, bn)
        upv = (Z - n * n.z).normalized()
        gem(b, c + n * 0.078 - upv * 0.03, n, upv, 0.085, 0.15, bn, 'g%d' % (4 + k))

def build_column(b):
    def col(t, th, co):
        if co.z > Z_COL1 - 0.001:   # the top, seen only while the column rises
            return DARK
        phi = phi_of(th)
        s = round(phi / 45) * 45
        if any(abs((s - p + 180) % 360 - 180) < 1 for p in PANELS):
            c = mix(PAN, PAN_D, 0.25 + 0.5 * ss(2.3, 1.5, co.z))
        elif any(abs((s - p + 180) % 360 - 180) < 1 for p in KITES):
            c = mix(PAN_D, DARK, 0.4)
        else:
            c = mix(mix(SILVER, SILVER_L, 0.5 + 0.5 * cos((phi - s) * 8 * D)), SILVER_D, 0.25 * ss(2.4, 1.5, co.z))
        return mix(c, DARK, 0.6 * ss(20.5, 22.5, abs(phi - s)))
    lathe(b, [(0.012, Z_COL0), (R_COL, Z_COL0), (R_COL, Z_COL1), (0.012, Z_COL1)], 'col', col, n=64)
    for phi in KITES:   # two silver rails with a violet lightning strip between them
        a = az(phi)
        for s in (1, -1):
            o = tng(a) * s * 0.105
            box(b, P(R_COL + 0.012, a, 1.46) + o, P(R_COL + 0.012, a, 2.56) + o, 0.036, 0.045, 'col', edge(SILVER, SILVER_L, 0.6), rad(a), e=6, n=8, k=3, bev=0.3)
        zs = [1.46 + 1.08 * i / 9 for i in range(10)]
        b.tube([P(R_COL + 0.006, a, z) + tng(a) * 0.02 * sin(i * 2.4) for i, z in enumerate(zs)], [(0.062, 0.012)] * 10, 'col',
               lambda t, th, co: mix(PUR_D, mix(PUR, GEM_L, hsh(round(t * 14), 2)), ss(0.5, 1.0, abs(cos(th * 1.0 + 9 * t)))), n=6, up=rad(a), e=4,
               mat=INLAY, capk=0.2)
    for q, phi in enumerate(PANELS):   # glowing circuit lines on the dark panels: a tall six-sided frame and a branch
        def at(dp, z): return P(R_COL + 0.005, az(phi + dp), z)
        glowline(b, [at(-17, 1.52), at(-17, 1.86), at(-9, 2.02), at(-9, 2.20), at(-17, 2.34), at(-17, 2.50)], 'lines')
        glowline(b, [at(17, 1.52), at(17, 1.70), at(8, 1.88), at(8, 2.30), at(17, 2.44), at(17, 2.50)], 'lines')
        glowline(b, [at(-9, 2.10), at(-2, 2.10), at(2, 2.16 + 0.05 * q), at(8, 2.16 + 0.05 * q)], 'lines', 0.010)
    for phi in (0, 90, -135):          # dark seams down the silver sectors
        for dp in (-9, 5 + 4 * hsh(phi, 1)):
            box(b, P(R_COL, az(phi + dp), 1.52), P(R_COL, az(phi + dp), 2.50), 0.008, 0.006, 'col', SILVER_D, rad(az(phi + dp)), e=4, n=4, k=2)

def build_head(b):
    lathe(b, [(0.4, 2.47), (0.58, 2.47), (0.74, 2.60), (0.74, 2.65), (0.4, 2.65)], 'head',
          lambda t, th, co: mix(SILVER_D, SILVER_L, ss(0.58, 0.74, hypot(co.x, co.y))), n=48)
    lathe(b, [(0.4, 2.65), (0.655, 2.65), (0.665, 2.67), (0.665, 2.73), (0.4, 2.74)], 'head',
          lambda t, th, co: mix(GEM_D, GEM_L, 0.5 + 0.5 * sin(4 * th)), n=48, mat=GEM)
    def collar(t, th, co):
        if hypot(co.x, co.y) < 0.5:
            return SILVER_D
        return mix(mix(SILVER, SILVER_D, 0.3 * hsh(round(phi_of(th) / 45), 4)), SILVER_L, ss(3.06, 3.15, co.z))
    lathe(b, [(0.012, Z_HEAD0), (R_HEAD, Z_HEAD0), (R_HEAD, 3.07), (R_HEAD - 0.07, Z_HEAD1), (0.012, Z_HEAD1)], 'head', collar,
          n=16, a0=az(22.5), sides=8)
    for phi in (0, 180):   # plain bevelled blocks
        a = az(phi)
        box(b, P(0.55, a, 2.965), P(0.80, a, 2.965), 0.27, 0.165, 'head', edge(SILVER, SILVER_L, 0.85), Z, e=8, n=16, bev=0.18)
    for k, phi in enumerate(PLAQUES):   # hexagonal plaques with a large gem each
        a = az(phi)
        n = (rad(a) + Z * 0.16).normalized()
        c = P(R_HEAD - 0.01, a, 2.88)
        plaque(b, c, n, Z, [(-0.14, 0.32), (0.14, 0.32), (0.235, 0.06), (0.12, -0.40), (-0.12, -0.40), (-0.235, 0.06)], 0.07, 'head')
        upv = (Z - n * n.z).normalized()
        gem(b, c + n * 0.098 - upv * 0.02, n, upv, 0.10, 0.18, 'head', 'g%d' % k)
    # the cup with the glowing pool
    lathe(b, [(0.012, Z_HEAD1), (0.40, Z_HEAD1), (0.40, Z_CUP - 0.04), (0.36, Z_CUP), (0.31, Z_CUP), (0.29, Z_CUP - 0.09), (0.012, Z_CUP - 0.09)], 'head',
          lambda t, th, co: DARK if hypot(co.x, co.y) < 0.3 else mix(SILVER, SILVER_L, ss(Z_HEAD1, Z_CUP, co.z)), n=32)
    b.tube([(0, 0, Z_CUP - 0.075), (0, 0, Z_CUP - 0.05), (0, 0, Z_CUP - 0.02)], [0.295, 0.28, 0.14], 'pool',
           lambda t, th, co: mix(L(0.34, 0.10, 0.60), L(1.0, 0.72, 1.0), ss(0.30, 0.03, hypot(co.x, co.y)) * (0.85 + 0.15 * sin(3 * th))),
           n=16, up=X, mat=GEM, caps=(False, True), capk=0.15)

def build_antennas(b):
    for k, phi in enumerate(ANT):
        a, bn = az(phi), 'ant%d' % k
        t = tng(a)
        pts = [P(0.62, a, 2.92), P(0.78, a, 3.02), P(R_ANT + 0.01, a, 3.16), P(R_ANT, a, 3.34)]
        b.tube(pts, [(0.08, 0.12), (0.07, 0.105), (0.055, 0.09), (0.045, 0.07)], bn,
               lambda tt, th, co: mix(SILVER, SILVER_L, ss(0.5, 1.0, abs(sin(th)))), n=8, up=t, e=4, k=8, capk=0.2)
        b.tube([p + (rad(a) * 0.6 + Z * 0.5).normalized() * 0.055 for p in pts[:3]] + [pts[3] + rad(a) * 0.045], [(0.008, 0.04), (0.008, 0.035), (0.008, 0.03), (0.006, 0.02)],
               bn, inlay(), n=4, up=t, k=8, mat=INLAY, capk=0.3)
        blade(b, P(R_ANT, a, 3.28), Z, 0.86, 0.075, bn, a)
        torus(b, P(R_ANT, a, Z_RING), 0.235, 0.042, 'ring%d' % k,
              lambda u, v: mix(mix(PIPE, SILVER_L, 0.5 + 0.5 * sin(v + 0.6)), SILVER_D, 0.35 * (0.5 + 0.5 * cos(u - az(90)))))

def build_top(b):
    for k, (phi, turn, ztop, bl) in enumerate(HELIX):   # the pipes that wind round the crystal and end in blades
        bn = 'hx%d' % k
        K = 34
        pts = [helix(k, i / (K - 1)) for i in range(K)]
        seg = 13 - k
        b.tube(pts, [0.075] * (K - 3) + [0.07, 0.062, 0.05], bn, pipe_col(seg), n=10, up=rad(az(phi)), capk=0.3,
               mod=lambda t, th, seg=seg: 1 - 0.07 * ss(0.42, 0.5, abs((t * seg) % 1.0 - 0.5)))
        flange(b, P(0.50, az(phi), Z_HEAD1 + 0.02), Z, 0.08, 'head')
        e = pts[-1]
        ea = atan2(e.y, e.x)
        b.blob(e, Z * 0.07, 0.075, 0.06, bn, SILVER, up=rad(ea), n=8, k=5)
        blade(b, e - Z * 0.03, Z, bl, 0.10, bn, ea)
    for k in range(2):   # glowing hoses between the pipes, darker and bluer low down, bright toward the crystal
        K = 22
        b.tube([ghelix(k, i / (K - 1)) for i in range(K)], [0.042] * (K - 2) + [0.034, 0.02], 'glow',
               lambda t, th, co: mix(mix(L(0.36, 0.14, 0.72), L(0.78, 0.40, 0.98), ss(0.0, 0.8, t) * (0.7 + 0.3 * sin(9 * t))), L(1.0, 0.74, 1.0),
                                     0.5 * ss(0.4, 1.0, sin(th))), n=8, up=X, mat=GEM, capk=0.5)
    crystal(b, (0, 0, 3.30), (0.02, 0.01, 1), 1.30, 0.27, 'crystal', 1)
    for k, (phi, lean) in enumerate(((-80, 15), (95, 17))):
        a = az(phi)
        crystal(b, P(0.13, a, 3.52 + 0.06 * k), rad(a) * sin(lean * D) + Z * cos(lean * D), 0.58 - 0.08 * k, 0.085, 'shard%d' % k, 5 + k, mid=False, girdle=0.6)

def build_hoses(b):
    R = R_COL - 0.01
    for q, o in enumerate((0, 180)):   # front and rear sets; the rear one a little different
        v = 0.06 * q
        def C(r, phi, z, o=o): return P(r, az(phi + o), z)
        # the big pipe down into the canister
        hose(b, [C(R, 32, 1.82), C(0.80, 31, 1.90), C(1.0, 29, 1.72), C(1.07, 27, 1.30), C(1.06, 26, 0.82)], 0.07, 'hoses', k=18, ends=(True, False))
        # the loop hugging the waist
        hose(b, [C(R, -24, 1.58 + v), C(0.72, -21, 1.58 + v), C(0.76, -4, 1.57 + v), C(0.76, 12, 1.63), C(0.72, 26, 1.70), C(R, 29, 1.71)], 0.062, 'hoses', k=16)
        # the pipe up the front into the head
        hose(b, [C(R, -13, 1.96 + v), C(0.70, -12, 1.98 + v), C(0.74, -2, 2.12), C(0.71, 9, 2.34), C(0.66, 12, 2.50)], 0.06, 'hoses', k=14, ends=(True, False))
        # loops hanging out from under the head, and one down to the skirt
        hose(b, [C(0.62, -80, 2.50), C(0.80, -80, 2.44), C(0.90, -79, 2.22 - v), C(0.82, -78, 1.96 - v), C(R, -78, 1.90 - v)], 0.062, 'hoses', k=14, ends=(False, True))
        hose(b, [C(R, -67, 1.74), C(0.84, -67, 1.72), C(0.98, -67, 1.54), C(0.98, -67, 1.30), C(skirt_r(1.14) - 0.02, -67, 1.14)], 0.06, 'hoses', k=14)
    for k, phi in enumerate(CANS):   # the canisters on the plinth with a small gem, and a small pipe beside each
        a = az(phi)
        box(b, P(1.04, a, 0.20), P(1.04, a, 0.80), 0.115, 0.10, 'can', edge(SILVER, SILVER_L, 0.8), rad(a), e=6, n=12, k=3, bev=0.25)
        flange(b, P(1.06, a, 0.82), Z, 0.07, 'can')
        gem(b, P(1.145, a, 0.50), rad(a), Z, 0.045, 0.085, 'can', 'g%d' % (6 + k))
        a2 = az(phi - 11.5)
        hose(b, [P(skirt_r(0.66) - 0.02, a2, 0.66), P(1.05, a2, 0.64), P(1.09, a2, 0.44), P(1.03, a2, 0.22)], 0.042, 'can', k=10, n=6)

def build(b):
    build_base(b)
    build_skirt(b)
    build_buttresses(b)
    build_column(b)
    build_head(b)
    build_antennas(b)
    build_top(b)
    build_hoses(b)

# ------------------------------------------------------------------ clips
FTN = ['ft%d' % i for i in range(NF)]
GEMN = [g[0] for g in GEMS]
HXN = ['hx%d' % k for k in range(len(HELIX))]
MOVED = ['crystal', 'shard0', 'shard1', 'ring0', 'ring1']
SCALED = MOVED + FTN + GEMN + HXN + ['skirt', 'can', 'col', 'lines', 'hoses', 'head', 'pool', 'glow', 'ant0', 'ant1']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(9 * D * sin(w)), (0, 0, 0.05 * sin(w)))
    sc['crystal'] = (1 + 0.02 * sin(2 * w + 0.5), 1 + 0.025 * sin(w + 1.0), 1 + 0.02 * sin(2 * w + 0.5))
    for k in range(2):
        fk['shard%d' % k] = (Rz(6 * D * sin(w + 2 + 3 * k)), (0, 0, 0.04 * sin(w + 2.2 + 2.6 * k)))
    for k in range(2):                                       # the rings wobble round their blades and bob
        ph = w + pi * k
        fk['ring%d' % k] = (Rz(ph) @ Rx(9 * D) @ Rz(-ph), (0, 0, 0.05 * sin(w + 1.5 * k)))
    for k, n in enumerate(GEMN[:4]):                         # a pulse runs round the head's gems
        sc[n] = uni(1 + 0.22 * max(0.0, cos(w - k * pi / 2)) ** 4)
    for k, n in enumerate(GEMN[4:]):
        sc[n] = uni(1 + 0.18 * max(0.0, cos(w + 1.0 + k * pi / 2)) ** 4)
    p = 1 + 0.05 * sin(2 * w)
    sc['pool'] = (p, 1 + 0.35 * sin(2 * w), p)
    g = 1 + 0.035 * sin(2 * w + 1.0)
    sc['glow'] = (g, 1 + 0.03 * sin(w), g)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, i in enumerate((0, 3, 6, 1, 4, 7, 2, 5)):         # the buttresses grow from the plinth one by one
        sc['ft%d' % i] = uni(grow(f, 1.6 * k, 10))
    sc['skirt'] = (1.0, curve([(5, 0.02, 's'), (16, 1.04, 'o'), (19, 1.0, 's')], f), 1.0)       # the skirt rises out of the plinth
    sc['can'] = uni(grow(f, 14, 8))
    sc['col'] = (1.0, curve([(16, 0.02, 's'), (30, 1.03, 'o'), (33, 1.0, 's')], f), 1.0)        # the column rises out of the skirt
    sc['hoses'] = OFF if f < 28 else uni(curve([(28, 0.3, 's'), (37, 1.04, 'o'), (40, 1.0, 's')], f))
    sc['head'] = OFF if f < 28 else uni(grow(f, 28, 10))
    for k in range(2):
        sc['ant%d' % k] = OFF if f < 36 + 3 * k else uni(grow(f, 36 + 3 * k, 9))
        sc['ring%d' % k] = uni(grow(f, 44 + 3 * k, 7))
        fk['ring%d' % k] = (I4, (0, 0, curve([(44 + 3 * k, -0.3, 's'), (53 + 3 * k, 0.0, 'o')], f)))
    for k, n in enumerate(HXN):                              # the winding pipes grow out of their sockets
        sc[n] = OFF if f < 40 + 4 * k else uni(grow(f, 40 + 4 * k, 12))
    sc['pool'] = uni(grow(f, 46, 6))
    sc['glow'] = OFF if f < 50 else uni(grow(f, 50, 10))
    sc['crystal'] = OFF if f < 52 else uni(curve([(52, 0.03, 's'), (64, 1.06, 'o'), (68, 1.0, 's')], f))
    fk['crystal'] = (Rz(curve([(52, -2.0, 's'), (68, 0.0, 'o')], f)), (0, 0, 0))
    c = curve([(54, 0.93, 's'), (60, 1.0, 's')], f)
    sc['lines'] = (c, 1.0, c)                                # the circuit lines surface out of the column
    for k, n in enumerate(GEMN):                             # the gems light
        sc[n] = uni(curve([(58 + 1.3 * k, 0.02, 's'), (60 + 1.3 * k, 1.25, 'o'), (62 + 1.3 * k, 1.0, 's')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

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

NOTE = ('The violet crystal, the diamond gems, the glowing violet bands, lines, hoses and strips glow exactly as rendered: keep their '
        'shapes and paint nothing over them. Keep every pipe, blade, ring and buttress exactly where the render shows it and add no parts.')

UNIT = dict(
    slug='cybernetics_conduit_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/cybernetics_conduit_dome_idle.png',
    describe='an alien psionic energy conduit tower of pale polished silver: eight heavy arched silver buttresses with violet toe caps and violet inlay strips stand on a round plinth with a glowing violet band and lean against a dark violet bell-shaped skirt; above a glowing violet waist ring rises a round column with pale silver panels with fine vertical seams and dark violet panels with glowing violet circuit lines; grey segmented pipes with brass flanges loop out of the column, one of them down into a small silver canister; the column carries an eight-sided silver head with large glowing violet diamond gems on hexagonal silver plaques; out of a glowing cup on the head floats a large violet crystal, grey segmented pipes ending in silver blades wind round it, and two arms at the sides each carry a silver blade inside a floating silver ring',
    paint_style='smooth polished alien silver metal plates with bevelled edges and dark panel seams, cool blue-grey shadows, mid-grey segmented pipes with dark joints and brass collars, dark violet recessed panels, violet enamel inlays, glowing violet lines and diamond gems, a glowing violet crystal. Strong contrast between pale silver, grey pipes and dark violet panels. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},      # write_jobs copies the side prompt for 'left'
    build=build,
    frame=((0, 0, 2.15), 3.85),
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
