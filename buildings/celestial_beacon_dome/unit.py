"""Celestial Beacon Dome (cosmic_enclave starlight beacon, footprint 3 x 3 cells = 3 x 3 m, about 4.6 m tall): a
stepped round base of three silver tiers with dark arcade walls and violet gems, clasped by seven heavy silver fins
that sweep from angular feet up the tapering silver column, a straight pilaster and a small arched shrine with a
glowing door in front; the column carries dark violet panels with glowing circuit lines and diamonds. On top a round
platform with two arms that carry antenna pods, a cradle (a block with a glowing square top and two crescent horns
with diamonds) and in it a large upright silver ring with three heavy clamps, filled by a glowing violet disc in
front of which a star-shaped crystal floats.
Run: ../../kit/unit.sh buildings/celestial_beacon_dome stills clip=Idle clip=Construct

The building is modelled in a local frame (the disc faces local +X, the arms lie along local Y) and turned by YAW
about the vertical, so that the game camera sees the disc at the artwork's angle with the pilaster in front; four of
the fins then point along the map axes and reach the footprint's edge. The flanks differ: a paint view each.
No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
Idle: the star rocks, bobs and pulses, shards circle it, the disc's core breathes, gems pulse in turn, the antenna
rings slide. Construct: base and column are the bare base; lights come on, the platform grows out of the neck, the
arms and pods extend, the cradle rises, the ring grows out of the block, then disc, core, star and shards."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, ceil, floor

# ------------------------------------------------------------------ colours and materials
SIL = L(0.60, 0.61, 0.66); SIL_L = L(0.80, 0.81, 0.85); SIL_D = L(0.38, 0.38, 0.46)
DARK = L(0.17, 0.14, 0.24); DARK_L = L(0.26, 0.21, 0.36)
PUR = L(0.42, 0.25, 0.60); PUR_D = L(0.25, 0.15, 0.40)
C_DEEP = L(0.32, 0.12, 0.66); C_MID = L(0.58, 0.28, 0.88); C_HOT = L(0.88, 0.66, 1.0)
D_RIM = L(0.56, 0.27, 0.86); D_MID = L(0.74, 0.42, 0.95); D_HOT = L(0.90, 0.68, 1.0)
D_PINK = L(0.86, 0.50, 0.95); D_BLU = L(0.60, 0.44, 0.95)
S_MID = L(0.68, 0.42, 0.95); S_HOT = L(0.94, 0.80, 1.0); S_BLU = L(0.62, 0.62, 1.0)
PLATE, GLOWM, CRYS, DISC = range(4)
MATS = [
    dict(name='Plate', rough=0.40, coat=0.2, metallic=0.45),
    dict(name='Glow', color=L(0.74, 0.40, 1.0), emit=0.7, rough=0.3),            # thin circuit lines
    dict(name='Crystal', emit=0.5, rough=0.2, coat=1.0, paint=False),            # gems and the star: vertex tones
    dict(name='Disc', emit=0.3, rough=0.35, paint=False),                       # the disc: vertex tones, low emission
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres), local frame
YAW = -25 * D
YAWM = Matrix.Rotation(YAW, 4, 'Z')
NX = YAWM.to_3x3() @ X                     # the disc's normal in the world

def G(p):
    """Local point to world."""
    return YAWM @ V(p)

FINS = [(25, 1.96, 0.095, 1.5), (66, 1.50, 0.075, 1.44), (115, 1.96, 0.085, 1.5), (163, 1.70, 0.075, 1.45),
        (205, 1.96, 0.09, 1.5), (247, 1.55, 0.075, 1.44), (295, 1.96, 0.095, 1.5)]   # angle, top, half width, foot radius
PIL = -40 * D                              # the straight pilaster
SHR = -13 * D                              # the shrine
TIERS = [(1.21, 0.10, 0.34, 20), (0.96, 0.34, 0.60, 14), (0.75, 0.60, 0.84, 10)]     # wall radius, z0, z1, bays
COL = [(0.84, 0.60), (1.3, 0.52), (1.7, 0.47), (2.0, 0.44)]                         # the column's (z, radius)
PANELS = [(-18, 18), (32, 60), (122, 156), (170, 198), (254, 288)]                   # dark panels on the column (degrees)
ZP = 2.20                                  # the platform's underside
ZC, R = 3.63, 0.97                         # the ring: centre height and outer radius
RIN = 0.76                                 # its inner radius
CLAMPS = (-12, 76, -112)                   # clamp blocks: angle from the top, clockwise seen from the front
BANDS = (34, 124, -57, -152)               # thin bands
RM = Matrix(((0, 0, 1, 0), (0, 1, 0, 0), (-1, 0, 0, ZC), (0, 0, 0, 1)))   # a lathe about Z becomes the ring about X

def col_r(z):
    for (z0, r0), (z1, r1) in zip(COL, COL[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return COL[-1][1]

def RP(rho, phi, x=0.0):
    """Point in the ring's frame: rho from its centre, phi from the top clockwise seen from the front, x forward."""
    return V((x, rho * sin(phi), ZC + rho * cos(phi)))

def fin_profile(top, foot):
    """A fin's outer edge as (r, z): an angular foot, a shoulder, then a concave sweep up the column."""
    sweep = cr([V(p) for p in ((1.27, 0.44), (1.05, 0.56), (0.88, 0.80), (0.76, 1.10), (0.68, 1.45), (0.62, 1.78), (0.59, 1.96))], 13)
    pts = [V((foot, 0.0)), V((foot, 0.10)), V((foot - 0.09, 0.16)), V((1.36, 0.34))] + [p for p in sweep if p.y <= top + 0.01]
    return pts

def fin_crystal(i):
    a = FINS[i][0] * D
    return P(1.31, a, 0.39), (rad(a) * 0.45 + Z * 0.9).normalized()

# ------------------------------------------------------------------ bones
def bn(name, head, tail, parent):
    bone(name, G(head), G(tail), parent)

bn('root', (0, 0, 0), (0, 0, 0.1), None)
for k, (r, z0, z1, _) in enumerate(TIERS):
    bn('tg%d' % k, (0, 0, z0), (0, 0, z0 + 0.1), 'root')
bn('cgems', (0, 0, 1.5), (0, 0, 1.6), 'root')
for i in range(len(FINS)):
    p, d = fin_crystal(i)
    bn('fc%d' % i, p - d * 0.03, p + d * 0.07, 'root')
bn('door', P(0.95, SHR, 0.85), P(1.05, SHR, 0.85), 'root')
bn('pgem', P(1.0, PIL, 0.5), P(1.1, PIL, 0.5), 'root')
bn('plat', (0, 0, 2.12), (0, 0, 2.22), 'root')
NS = (('L', -1), ('R', 1))
for n, s in NS:
    bn('arm' + n, (0, s * 0.44, 2.26), (0, s * 0.54, 2.26), 'plat')
    bn('pod' + n, (0, s * 1.0, 2.30), (0, s * 1.0, 2.40), 'arm' + n)
bn('aring', (0, -1.0, 2.62), (0, -1.0, 2.72), 'podL')
bn('cradle', (0, 0, 2.30), (0, 0, 2.40), 'plat')
bn('csq', (0, 0, 2.84), (0, 0, 2.94), 'cradle')
bn('hgem', (0, 0, 2.70), (0, 0, 2.80), 'cradle')
bn('ring', (0, 0, 2.70), (0, 0, 2.90), 'cradle')
for i, deg in enumerate(CLAMPS):
    bn('rg%d' % i, RP(0.865, deg * D), RP(0.865, deg * D, 0.1), 'ring')
bn('disc', (0, 0, ZC), (0.1, 0, ZC), 'ring')
bn('core', (0.02, 0, ZC), (0.12, 0, ZC), 'disc')
bn('star', (0.23, 0, ZC), (0.33, 0, ZC), 'ring')
bn('shards', (0.13, 0, ZC), (0.23, 0, ZC), 'ring')

# ------------------------------------------------------------------ helpers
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

def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def plane_uv(pts):
    e1 = (pts[1] - pts[0]).normalized()
    n = V((0, 0, 0))
    for i in range(1, len(pts) - 1):
        n += (pts[i] - pts[0]).cross(pts[i + 1] - pts[0])
    e2 = n.normalized().cross(e1)
    uv = [((p - pts[0]).dot(e1), (p - pts[0]).dot(e2)) for p in pts]
    u0, v0 = min(u for u, _ in uv), min(v for _, v in uv)
    return [(u - u0, v - v0) for u, v in uv]

def poly(b, pts, cols, bone_, mat):
    """A flat polygon with its own vertices, a colour per corner and its own atlas chart at true size."""
    pts = [V(p) for p in pts]
    uv = plane_uv(pts)
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)

def loft(b, secs, bone_, col, mat=PLATE, caps=(True, True)):
    """A hard-edged solid through the cross-sections secs (lists of equally many points); the edges along it stay
    sharp, the surface along it is smooth. col is a tuple or fn(j round the section, i along)."""
    cf = col if callable(col) else (lambda j, i: col)
    secs = [[V(p) for p in s] for s in secs]
    m, K = len(secs[0]), len(secs)
    pers = []
    for s in secs:
        per = [0.0]
        for j in range(m):
            per.append(per[-1] + (s[(j + 1) % m] - s[j]).length)
        pers.append(per)
    per = max(pers, key=lambda p: p[-1])
    arc = [0.0]
    for i in range(K - 1):
        arc.append(arc[-1] + max((secs[i + 1][j] - secs[i][j]).length for j in range(m)))
    b.charts.append([per[-1] + 1e-3, arc[-1] + 1e-3, []])
    rows = [[b.vert(secs[i][j], cf(j, i), bone_, 0.0) for i in range(K)] for j in range(m)]
    for j in range(m):
        j1 = (j + 1) % m
        for i in range(K - 1):
            uv = ((per[j], arc[i]), (per[j], arc[i + 1]), (per[j + 1], arc[i + 1]), (per[j + 1], arc[i]))
            b.face((rows[j][i], rows[j][i + 1], rows[j1][i + 1], rows[j1][i]), uv, mat, uv)
            b.bm.edges.get((rows[j][i], rows[j][i + 1])).smooth = False
    for k, on in ((0, caps[0]), (K - 1, caps[1])):
        if on:
            uv = plane_uv(secs[k])
            b.charts.append([max(u for u, _ in uv) + 1e-3, max(v for _, v in uv) + 1e-3, []])
            b.face([rows[j][k] for j in range(m)], uv, mat, uv)
            flat(b)

def solid(b, verts, faces, mat, bone_):
    """A hard-edged mesh from [(position, colour)] and index lists."""
    b.charts.append([0.3, 0.3, []])
    vs = [b.vert(V(co), col, bone_, 0.0) for co, col in verts]
    for f in faces:
        uv = [(0.1 + 0.02 * (i % 3), 0.1 + 0.02 * (i // 3 % 3)) for i in f]
        b.face([vs[i] for i in f], uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

def slab(b, o, e1, e2, e3, outline, h0, h1, bone_, c_side, c_top=None, mat=PLATE, inset=0.0, rise=0.0):
    """A hard-edged plate: the outline [(u, v)] in the plane through o spanned by e1 and e2, from h0 to h1 along e3;
    with inset > 0 a smaller top face (shrunk by that fraction) stands `rise` higher, which bevels the edge."""
    o, e1, e2, e3 = V(o), V(e1), V(e2), V(e3)
    c_top = c_top or c_side
    m = len(outline)
    cu, cv = sum(u for u, _ in outline) / m, sum(v for _, v in outline) / m
    vs = [(o + e1 * u + e2 * v + e3 * h0, c_side) for u, v in outline]
    vs += [(o + e1 * u + e2 * v + e3 * h1, mix(c_side, c_top, 0.5)) for u, v in outline]
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m - 1, -1, -1))]
    top = m
    if inset:
        vs += [(o + e1 * (u + (cu - u) * inset) + e2 * (v + (cv - v) * inset) + e3 * (h1 + rise), c_top) for u, v in outline]
        fs += [(m + i, m + (i + 1) % m, 2 * m + (i + 1) % m, 2 * m + i) for i in range(m)]
        top = 2 * m
    fs.append(tuple(range(top, top + m)))
    solid(b, vs, fs, mat, bone_)

def gem(b, c, along, across, nrm, outline, th, bone_, seed=0.0):
    """A cut gem lying on a surface: the outline [(u along, v across)], th thick, with a small bright table."""
    c, along, across, nrm = V(c), V(along).normalized(), V(across).normalized(), V(nrm).normalized()
    m = len(outline)
    tone = lambda k: mix(mix(C_DEEP, C_MID, hsh(k, seed)), C_HOT, 0.7 * ss(0.5, 1.0, hsh(k, seed, 3)))
    vs = [(c + along * u + across * v, tone(k)) for k, (u, v) in enumerate(outline)]
    vs += [(c + nrm * th + along * u * 0.4 + across * v * 0.4, mix(tone(k + 7), C_HOT, 0.5 * (k % 2))) for k, (u, v) in enumerate(outline)]
    vs.append((c - nrm * th * 0.6, C_DEEP))
    fs = [tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, i, 2 * m) for i in range(m)]
    solid(b, vs, fs, CRYS, bone_)

def diamond(ln, w): return [(ln, 0), (0, w), (-ln, 0), (0, -w)]
def hexagon(ln, w): return [(ln, 0), (ln * 0.42, w), (-ln * 0.42, w), (-ln, 0), (-ln * 0.42, -w), (ln * 0.42, -w)]

def set_gem(b, c, along, across, nrm, ln, w, bone_, gem_bone, seed, shape=diamond):
    """A gem in a raised silver setting."""
    nrm = V(nrm).normalized()
    slab(b, c, along, across, nrm, shape(ln * 1.5, w * 1.55), -0.02, 0.012, bone_, mix(SIL, SIL_D, 0.3), SIL_L, inset=0.2, rise=0.008)
    gem(b, V(c) + nrm * 0.018, along, across, nrm, shape(ln, w), 0.028, gem_bone, seed)

def metal(lo=SIL_D, mid=SIL, hi=SIL_L):
    """Tube colour: light on the side facing `up`, dark on the other."""
    return lambda t, th, co: mix(mix(lo, mid, ss(-0.9, 0.2, sin(th))), hi, 0.8 * ss(0.3, 1.0, sin(th)))

# ------------------------------------------------------------------ base: plinth, tiers, fins, pilaster, shrine
def build_tiers(b):
    lathe(b, [(1.0, 0.0), (1.37, 0.0), (1.37, 0.06), (1.31, 0.11), (1.0, 0.11)], 'root',
          lambda t, th, co: mix(SIL_D, SIL, ss(0.0, 0.11, co.z) * (0.7 + 0.3 * hsh(round(th * 2.5), 1))), n=16, sides=16, a0=11.25 * D)
    for k, (r, z0, z1, bays) in enumerate(TIERS):
        rin = TIERS[k + 1][0] - 0.06 if k < 2 else 0.2
        lip = z1 - 0.07
        def col(t, th, co, r=r, lip=lip, k=k):
            rr = hypot(co.x, co.y)
            if co.z < lip - 0.005 and rr > r - 0.01:
                return mix(DARK, DARK_L, 0.6 * hsh(round(th * 5), k) + 0.4 * ss(lip - 0.25, lip, co.z))   # the arcade wall
            tone = hsh(round(th / (2 * pi) * bays * 0.5), k, 4)
            return mix(mix(SIL, SIL_L, 0.3 + 0.7 * tone), SIL_D, 0.45 * ss(r - 0.1, rin + 0.05, rr))
        lathe(b, [(rin, z0), (r, z0), (r, lip), (r + 0.04, lip + 0.012), (r + 0.04, z1 - 0.012), (r + 0.025, z1), (rin, z1)], 'root', col, n=48 if k < 2 else 36)
        for j in range(bays):          # mullions of the arcade and a gem in some bays
            a = 2 * pi * (j + 0.5) / bays + 0.3 * k
            b.tube([P(r + 0.004, a, z0 + 0.005), P(r + 0.004, a, lip)], [(0.022, 0.016)] * 2, 'root',
                   lambda t, th, co: mix(SIL_D, SIL_L, 0.5 + 0.5 * sin(th)), n=4, up=rad(a), caps=(False, False))
            am = a + pi / bays
            h = lip - z0
            b.tube([P(r + 0.004, a + (am - a) * 2 * u, z0 + h * (0.50 + 0.36 * sin(pi * u) ** 0.7)) for u in (0.0, 0.2, 0.5, 0.8, 1.0)], [(0.014, 0.012)] * 5, 'root',
                   lambda t, th, co: mix(SIL_D, SIL_L, 0.5 + 0.5 * sin(th)), n=4, up=rad(am), caps=(False, False))
            if hsh(j, k, 2) > 0.3:
                big = hsh(j, k, 9) > 0.55
                gem(b, P(r + 0.003, am, (z0 + lip) / 2 - 0.01), Z, tng(am), rad(am), diamond(0.07 if big else 0.045, 0.045 if big else 0.028), 0.022, 'tg%d' % k, j + 10 * k)
    # glowing arcs on the two lower tiers' top plates, between the fins
    angs = sorted([f[0] for f in FINS] + [PIL / D + 360, SHR / D + 360])
    for i, a0 in enumerate(angs):
        a1 = angs[(i + 1) % len(angs)] + (360 if i == len(angs) - 1 else 0)
        for k, rr in ((0, 1.09), (1, 0.86)):
            if a1 - a0 > 24 and hsh(i, k, 6) > 0.25:
                z = TIERS[k][2]
                lathe(b, [(rr - 0.014, z - 0.004), (rr + 0.014, z - 0.004), (rr + 0.014, z + 0.005), (rr - 0.014, z + 0.005)], 'root', (0, 0, 0),
                      n=max(2, ceil((a1 - a0 - 18) / 8)), a0=(a0 + 9) * D, a1=(a1 - 9) * D, mat=GLOWM)

FINCOL = (SIL_D, mix(SIL, SIL_D, 0.3), SIL_L, mix(SIL, SIL_L, 0.6), PUR_D, PUR_D, mix(SIL, SIL_L, 0.6), SIL_L, SIL, SIL_D)

def fin_sections(a, prof, w, depth):
    """Cross-sections of a fin at angle a along the outer edge prof [(r, z)]: w half width, depth(t) radial depth; the outer
    face has two rails and a violet groove between them."""
    K = len(prof)
    secs, frames = [], []
    for i, p in enumerate(prof):
        tg = (prof[min(i + 1, K - 1)] - prof[max(i - 1, 0)]).normalized()
        nin = V((-tg.y, tg.x))
        inner = p + nin * depth(i / (K - 1))
        inner.y = max(inner.y, 0.0)
        ww = w * (0.35 if i == K - 1 else 1.0)
        k = min(0.03, ww * 0.45)
        g = ww * 0.36
        mid, low = p + nin * k, p + nin * 0.022
        pt = lambda q, t: rad(a) * q.x + tng(a) * t + Z * q.y
        secs.append([pt(inner, -ww), pt(mid, -ww), pt(p, -ww + k), pt(p, -g), pt(low, -g * 0.8), pt(low, g * 0.8), pt(p, g), pt(p, ww - k), pt(mid, ww), pt(inner, ww)])
        frames.append((p, nin))
    return secs, frames

def build_fins(b):
    for i, (deg, top, w, foot) in enumerate(FINS):
        a = deg * D
        prof = fin_profile(top, foot)
        secs, frames = fin_sections(a, prof, w, lambda t: 0.30 - 0.17 * t)
        h = hsh(i, 3)
        def col(j, k, h=h, n=len(prof)):
            c = FINCOL[j] if j in (4, 5) else mix(FINCOL[j], SIL_D, 0.3 * h)
            return mix(c, SIL_D, 0.25 * ss(0.5, 1.0, k / (n - 1)))
        loft(b, secs, 'root', col)
        if top > 1.9:                  # a glowing line down the outer face of the tall fins
            pt = lambda q, t: rad(a) * q.x + tng(a) * t + Z * q.y
            gs = [[pt(p + nin * 0.024, -0.013), pt(p + nin * 0.024, 0.013), pt(p + nin * 0.012, 0.013), pt(p + nin * 0.012, -0.013)]
                  for p, nin in frames[6:-1]]
            loft(b, gs, 'root', (0, 0, 0), GLOWM)
        # the crystal on the shoulder, in a socket
        p, d = fin_crystal(i)
        cyl(b, p - d * 0.05, p + d * 0.03, 0.07, 'root', lambda t, th, co: mix(SIL_D, SIL_L, t), d.orthogonal(), n=8)
        s = 0.85 + 0.4 * hsh(i, 8)
        b.tube([p + d * 0.02, p + d * 0.08 * s, p + d * 0.16 * s, p + d * 0.24 * s], [0.02, 0.066 * s, 0.056 * s, 0.006], 'fc%d' % i,
               lambda t, th, co, i=i: mix(mix(C_DEEP, C_MID, 0.5 + 0.5 * sin(th * 2 + i)), C_HOT, ss(0.3, 1.0, t) * (0.5 + 0.5 * sin(th + 1))),
               n=6, up=d.orthogonal(), mat=CRYS, caps=(False, True), capk=0.5)
        flat(b)
        if deg in (25, 295, 205):      # a diamond on the foot's outer slope
            c = P(foot - 0.045, a, 0.13)
            n = (rad(a) * 0.55 + Z * 0.83).normalized()
            gem(b, c + n * 0.004, tng(a), n.cross(tng(a)), n, diamond(0.04, 0.03), 0.02, 'tg0', 40 + i)

def build_pilaster(b):
    a = PIL
    prof = [V(p) for p in ((1.46, 0.0), (1.46, 0.10), (1.39, 0.15), (1.33, 0.32), (1.20, 0.62), (1.06, 0.95), (0.93, 1.30), (0.87, 1.47), (0.83, 1.58))]
    secs, frames = fin_sections(a, prof, 0.085, lambda t: 0.26 - 0.10 * t)
    loft(b, secs, 'root', lambda j, k: FINCOL[j])
    for (p, nin), ln, wd, k in ((frames[4], 0.085, 0.04, 0), (frames[3], 0.045, 0.028, 1)):
        up = rad(a) * (-nin.y) + Z * nin.x          # along the outer face, upward
        n = rad(a) * (-nin.x) + Z * (-nin.y)
        c = rad(a) * p.x + Z * (p.y - 0.06 * k)
        gem(b, c + n * 0.004, up, tng(a), n, hexagon(ln, wd) if k == 0 else diamond(ln, wd), 0.022, 'pgem', 60 + k)

def build_shrine(b):
    a = SHR
    tg, rd = tng(a), rad(a)
    # the stepped buttress in front, a diamond on its slope
    slab(b, (0, 0, 0), rd, Z, tg, [(0.95, 0.08), (1.40, 0.08), (1.40, 0.19), (1.15, 0.53), (0.95, 0.53)], -0.15, 0.15, 'root', mix(SIL, SIL_D, 0.4), SIL)
    slab(b, (0, 0, 0), rd, Z, tg, [(0.95, 0.10), (1.34, 0.21), (1.13, 0.56), (0.95, 0.56)], -0.085, 0.085, 'root', SIL, SIL_L)
    n = (rd * 0.85 + Z * 0.53).normalized()
    gem(b, rd * 1.245 + Z * 0.385 + n * 0.012, n.cross(tg) * -1, tg, n, hexagon(0.085, 0.045), 0.022, 'door', 70)
    # the house: a gabled block with an arched glowing door
    slab(b, (0, 0, 0), tg, Z, rd, [(-0.19, 0.50), (0.19, 0.50), (0.19, 0.66), (-0.19, 0.66)], 0.6, 1.16, 'root', mix(SIL, SIL_D, 0.3), SIL_L)
    house = [(-0.155, 0.64), (0.155, 0.64), (0.155, 1.08), (0.0, 1.30), (-0.155, 1.08)]
    slab(b, (0, 0, 0), tg, Z, rd, house, 0.5, 1.08, 'root', mix(SIL, SIL_D, 0.35), SIL_L, inset=0.12, rise=0.03)
    slab(b, (0, 0, 0), tg, Z, rd, [(-0.10, 0.67), (0.10, 0.67), (0.10, 1.04), (0.0, 1.19), (-0.10, 1.04)], 1.105, 1.118, 'root', DARK)
    slab(b, (0, 0, 0), tg, Z, rd, [(-0.07, 0.69), (0.07, 0.69), (0.07, 1.01), (0.0, 1.12), (-0.07, 1.01)], 1.11, 1.124, 'door', C_MID, C_HOT,
         mat=CRYS, inset=0.45, rise=0.008)

# ------------------------------------------------------------------ the column
def build_column(b):
    def col(t, th, co):
        if hypot(co.x, co.y) < 0.3:
            return DARK
        k = round(th / (36 * D))
        return mix(mix(SIL, SIL_L, 0.2 + 0.8 * hsh(k, 5)), SIL_D, 0.35 * ss(1.6, 0.9, co.z) + 0.3 * hsh(k, round(co.z * 3), 2))
    lathe(b, [(0.2, 0.84), (0.67, 0.84), (0.67, 0.90), (0.61, 0.93)] + [(r, z) for z, r in COL[1:]] + [(0.2, 2.0)], 'root', col, n=40)
    lathe(b, [(0.36, 1.92), (0.48, 1.92), (0.505, 1.95), (0.505, 2.01), (0.48, 2.04), (0.36, 2.04)], 'root',
          lambda t, th, co: mix(SIL, SIL_L, ss(1.92, 2.04, co.z)), n=32)
    lathe(b, [(0.2, 2.04), (0.43, 2.04), (0.43, ZP), (0.2, ZP)], 'root', lambda t, th, co: mix(DARK, DARK_L, hsh(round(th * 4), 3)), n=24)
    for k in range(5):                 # diamonds on the dark neck
        a = (k * 72 + 4) * D
        gem(b, P(0.432, a, 2.12), Z, tng(a), rad(a), diamond(0.05, 0.035), 0.02, 'cgems', 80 + k)
    for i, (d0, d1) in enumerate(PANELS):
        z0, z1 = (0.97, 1.90) if i == 0 else (1.02 + 0.1 * hsh(i, 1), 1.86)
        prof = [(col_r(z0) - 0.01, z0)] + [(col_r(z) + 0.007, z) for z in (z0, 1.3, 1.7, z1)] + [(col_r(z1) - 0.01, z1)]
        lathe(b, prof, 'root', lambda t, th, co, i=i: mix(DARK, DARK_L, 0.7 * hsh(round(co.z * 4), round(th * 9), i)),
              n=max(2, ceil((d1 - d0) / 9)), a0=d0 * D, a1=d1 * D)
        for d in (d0, d1):             # silver rails along the panel's edges
            a = d * D
            b.tube([P(col_r(z) + 0.012, a, z) for z in (z0 - 0.03, 1.3, 1.7, z1 + 0.03)], [(0.03, 0.022)] * 4, 'root',
                   lambda t, th, co: mix(SIL, SIL_L, 0.5 + 0.5 * sin(th)), n=4, up=rad(a), e=3)
        am = (d0 + d1) / 2
        if i == 0:
            circuit(b, am, [(1.22, 0.05, 0.03), (1.53, 0.08, 0.042), (1.80, 0.055, 0.032)], 7.5, z0 + 0.04, z1 - 0.03, 90)
            for d in (d0 + 5, d1 - 5):
                cline(b, [(d, z0 + 0.05), (d, z1 - 0.05)])
        else:
            circuit(b, am, [(1.25 + 0.3 * hsh(i, 7), 0.05, 0.03)], 5.5, z0 + 0.04, z1 - 0.04, 100 + i)

def cline(b, pts, w=0.014):
    """A thin glowing line on the column through the points [(angle in degrees, z)]."""
    for (a0, z0), (a1, z1) in zip(pts, pts[1:]):
        p0, p1 = P(col_r(z0) + 0.004, a0 * D, z0), P(col_r(z1) + 0.004, a1 * D, z1)
        n = rad((a0 + a1) / 2 * D)
        s = n.cross(p1 - p0).normalized() * w / 2
        e = (p1 - p0).normalized() * w * 0.4
        loft(b, [[p - e * k - s, p - e * k + s, p - e * k + s + n * 0.009, p - e * k - s + n * 0.009] for p, k in ((p0, 1), (p1, -1))], 'root', (0, 0, 0), GLOWM)

def circuit(b, am, gems, w, z0, z1, seed):
    """A chain of diamonds at angle am (degrees) joined by glowing lines that part into a hexagon round each."""
    z = z0
    for k, (zg, ln, wd) in enumerate(gems):
        a = am * D
        gem(b, P(col_r(zg) + 0.008, a, zg), Z, tng(a), rad(a), diamond(ln, wd), 0.02, 'cgems', seed + k)
        h = ln + 0.06
        cline(b, [(am, z), (am, zg - h)])
        for s in (-1, 1):
            cline(b, [(am, zg - h), (am + s * w, zg - h * 0.5), (am + s * w, zg + h * 0.5), (am, zg + h)])
        z = zg + h
    cline(b, [(am, z), (am, z1)])

# ------------------------------------------------------------------ platform, arms and pods
def build_platform(b):
    lathe(b, [(0.1, ZP - 0.01), (0.52, ZP - 0.01), (0.65, ZP + 0.05), (0.65, ZP + 0.10), (0.60, ZP + 0.13), (0.1, ZP + 0.13)], 'plat',
          lambda t, th, co: mix(mix(SIL_D, SIL_L, ss(ZP, ZP + 0.13, co.z)), SIL, 0.4 * hsh(round(th * 2), 2)), n=32)
    for n, s in NS:
        arm = 'arm' + n
        secs = []
        for y, hw in ((0.42, 0.21), (0.66, 0.14), (0.94, 0.11)):
            secs.append([V((x, s * y, z)) for x, z in ((-hw, ZP + 0.045), (-hw, ZP + 0.105), (hw, ZP + 0.105), (hw, ZP + 0.045), (hw * 0.55, ZP + 0.01), (-hw * 0.55, ZP + 0.01))])
        loft(b, secs, arm, lambda j, i: (SIL, SIL_L, SIL_L, SIL, SIL_D, SIL_D)[j])
        # a curved brace from the column to the arm
        b.tube([V((0, s * r, z)) for r, z in ((0.46, 1.70), (0.52, 1.93), (0.65, 2.11), (0.86, ZP + 0.02))], [(0.075, 0.04), (0.07, 0.036), (0.065, 0.034), (0.06, 0.03)],
               arm, metal(), n=6, up=V((0, s, -0.6)), e=4, k=8, capk=0.2)
        # the pod: a round housing with a point hanging below
        c = lambda z, dx=0.0: V((dx, s * 1.0, z))
        b.tube([c(2.09), c(2.14), c(2.19), c(2.215), c(2.325), c(2.36), c(2.41)], [0.03, 0.06, 0.095, 0.115, 0.115, 0.09, 0.05], arm,
               lambda t, th, co: mix(mix(SIL_D, SIL, ss(2.1, 2.2, co.z)), SIL_L, ss(2.25, 2.36, co.z)), n=10, up=X, capk=0.1)
        b.tube([c(2.255), c(2.285)], [0.122, 0.122], arm, PUR, n=10, up=X, capk=0.05)
        pod = 'pod' + n
        tip = lambda t, th, co: mix(C_MID, C_HOT, t)
        if s < 0:      # a ringed antenna with a glowing ball, a glowing point below
            b.tube([c(2.11), c(2.04), c(1.95)], [0.035, 0.03, 0.004], pod, lambda t, th, co: mix(C_HOT, C_DEEP, t), n=6, up=X, mat=CRYS, caps=(False, True))
            cyl(b, c(2.40), c(2.50), 0.035, pod, SIL, X, n=8)
            cyl(b, c(2.48), c(2.97), 0.011, pod, SIL_L, X, n=5)
            for dx in (-0.045, 0.045):
                b.tube([c(2.40, dx), c(2.60, dx)], [0.013, 0.004], pod, SIL, n=4, up=X)
            for z in (2.63, 2.70):
                lathe_at(b, c(z), [(0.03, -0.008), (0.062, -0.008), (0.062, 0.008), (0.03, 0.008)], 'aring', SIL_L, 10)
            b.blob(c(2.985), Z * 0.028, 0.028, 0.028, pod, tip, n=6, k=4, mat=CRYS)
        else:          # twin spikes, two glowing points below
            for dx, z1 in ((-0.035, 2.92), (0.04, 2.74)):
                b.tube([c(2.39, dx), c(2.50, dx), c(z1, dx)], [0.034, 0.024, 0.003], pod, metal(), n=6, up=Y)
                b.tube([c(2.12, dx), c(2.05, dx), c(1.97 + 0.04 * (dx > 0), dx)], [0.03, 0.024, 0.003], pod, lambda t, th, co: mix(C_HOT, C_DEEP, t), n=5, up=Y,
                       mat=CRYS, caps=(False, True))

def lathe_at(b, c, prof, bone_, color, n, mat=PLATE):
    with moved(b, Matrix.Translation(c)):
        lathe(b, prof, bone_, color, n=n, mat=mat)

# ------------------------------------------------------------------ the cradle
def build_cradle(b):
    z = ZP + 0.13
    lathe(b, [(0.1, z), (0.52, z), (0.52, z + 0.05), (0.40, z + 0.14), (0.34, z + 0.27), (0.1, z + 0.27)], 'cradle',
          lambda t, th, co: mix(DARK, PUR_D, 0.5) if z + 0.055 < co.z < z + 0.135 else mix(SIL, SIL_L, ss(z, z + 0.27, co.z)), n=28)
    secs = [[V((sx * hx, sy * hy, zz)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for zz, hx, hy in ((2.37, 0.25, 0.23), (2.62, 0.215, 0.19), (2.90, 0.13, 0.12))]
    loft(b, secs, 'cradle', lambda j, i: mix(SIL, SIL_L, (0.2, 0.7, 1.0)[i] * (0.6 + 0.4 * (j % 2))))
    slab(b, (0, 0, 0), X, Y, Z, [(-0.085, -0.08), (0.085, -0.08), (0.085, 0.08), (-0.085, 0.08)], 2.88, 2.906, 'csq', C_MID, C_HOT, mat=CRYS, inset=0.4, rise=0.006)
    for (xs, n0) in ((1, X), (-1, -X)):       # a violet inlay on the block's front and back
        slab(b, V((xs * 0.228, 0, 2.52)), Y, V((-xs * 0.135, 0, 1)).normalized(), V((xs, 0, 0.135)).normalized(),
             [(-0.07, -0.10), (0.07, -0.10), (0.05, 0.14), (-0.05, 0.14)], 0.0, 0.012, 'cradle', PUR_D, PUR)
    for n, s in NS:                            # the crescent horns that clasp the ring from its sides
        ro = R + 0.085
        pts = [V((0, s * 0.42, 2.34))] + [V((0, s * ro * sin(f * D), ZC - ro * cos(f * D))) for f in (25, 35, 45, 55, 64, 71)]
        rr = [(0.21, 0.075), (0.21, 0.075), (0.20, 0.072), (0.17, 0.066), (0.13, 0.055), (0.08, 0.04), (0.012, 0.012)]
        def col(t, th, co):
            if sin(th) < -0.3:
                return mix(PUR_D, DARK, 0.4)
            return mix(mix(SIL_D, SIL, ss(0.0, 0.5, t)), SIL_L, ss(0.5, 0.95, abs(cos(th))) * 0.8 + 0.2 * ss(0.3, 1.0, sin(th)))
        b.tube(pts, rr, 'cradle', col, n=10, up=V((0, s, -0.35)), e=4, k=12, capk=0.6)
        # a waisted web from the arm up to the horn, a small diamond on either face
        web = [(0.58, ZP + 0.10), (0.92, ZP + 0.10), (0.80, 2.52), (0.85, 2.93), (0.60, 2.75), (0.70, 2.52)]
        slab(b, (0, 0, 0), Y * s, Z, X, web, -0.04, 0.04, 'cradle', mix(SIL, SIL_D, 0.3), SIL)
        for sg in (1, -1):
            gem(b, V((sg * 0.042, s * 0.75, 2.52)), Z, Y, X * sg, diamond(0.07, 0.035), 0.018, 'hgem', 150 + sg + s)
        for k, (f, ln, wd) in enumerate(((35, 0.12, 0.065), (53, 0.085, 0.048))):
            nr = V((0, s * sin(f * D), -cos(f * D)))
            tgv = V((0, s * cos(f * D), sin(f * D)))
            gem(b, V((0, 0, ZC)) + nr * (ro + 0.062), tgv, X, nr, diamond(ln, wd), 0.026, 'hgem', 120 + k + s)

# ------------------------------------------------------------------ the ring, the disc and the star
def build_ring(b):
    def col(t, th, co):
        rho = hypot(co.x, co.y)
        if rho < RIN + 0.01:
            return mix(SIL_D, PUR_D, 0.5)
        return mix(mix(SIL, SIL_L, 0.5 + 0.5 * sin(3 * th + 1.0)), SIL_D, 0.3 * hsh(round(th * 4), 1))
    with moved(b, RM):
        lathe(b, [(RIN, -0.08), (RIN, 0.08), (RIN + 0.03, 0.10), (R - 0.03, 0.10), (R, 0.07), (R, -0.07), (R - 0.03, -0.10), (RIN + 0.03, -0.10)], 'ring', col, n=64)
        for sg in (1, -1):                       # a violet channel with a thin glowing line on either face
            lathe(b, [(0.825, sg * 0.095), (0.825, sg * 0.106), (0.905, sg * 0.106), (0.905, sg * 0.095)], 'ring',
                  lambda t, th, co: mix(PUR_D, PUR, 0.5 + 0.5 * sin(5 * th + sg)), n=64)
            lathe(b, [(0.856, sg * 0.103), (0.856, sg * 0.112), (0.874, sg * 0.112), (0.874, sg * 0.103)], 'ring', (0, 0, 0), n=48, mat=GLOWM)
        lathe(b, [(R - 0.006, -0.038), (R + 0.006, -0.038), (R + 0.006, 0.038), (R - 0.006, 0.038)], 'ring', lambda t, th, co: mix(PUR_D, PUR, 0.5 + 0.5 * sin(7 * th)), n=64)
        for i, deg in enumerate(CLAMPS):         # heavy clamp blocks
            a = pi - deg * D
            lathe(b, [(RIN - 0.04, -0.12), (RIN - 0.04, 0.12), (RIN, 0.16), (R + 0.01, 0.16), (R + 0.06, 0.12), (R + 0.06, -0.12), (R + 0.01, -0.16), (RIN, -0.16)],
                  'ring', lambda t, th, co, a=a: mix(SIL, SIL_L, 0.3 + 0.7 * ss(0.0, 0.14, abs(co.z)) * ss(0.2, 0.0, abs(th - (a if a <= pi else a - 2 * pi)) - 0.05)),
                  n=3, a0=a - 0.17, a1=a + 0.17)
        for i, deg in enumerate(BANDS):          # thin bands
            a = pi - deg * D
            lathe(b, [(RIN - 0.012, -0.09), (RIN - 0.012, 0.09), (RIN + 0.02, 0.115), (R - 0.02, 0.115), (R + 0.014, 0.08), (R + 0.014, -0.08), (R - 0.02, -0.115), (RIN + 0.02, -0.115)],
                  'ring', SIL_L, n=1, a0=a - 0.04, a1=a + 0.04)
    for i, deg in enumerate(CLAMPS):
        f = deg * D
        rd, tg = V((0, sin(f), cos(f))), V((0, cos(f), -sin(f)))
        for sg in (1, -1):
            gem(b, RP(0.865, f, sg * 0.162), tg, rd, X * sg, diamond(0.10, 0.06), 0.03, 'rg%d' % i, 130 + i + sg)
        gem(b, RP(R + 0.062, f), tg, X, rd, diamond(0.08, 0.055), 0.026, 'rg%d' % i, 140 + i)

def build_disc(b):
    RD = RIN + 0.012
    xf = lambda rho: 0.034 * (1 - (rho / RD) ** 2)
    rs = (0.012, 0.15, 0.30, 0.45, 0.58, 0.69)
    prof = [(r, xf(r)) for r in rs] + [(RD, 0.0)] + [(r, -xf(r)) for r in reversed(rs)]
    def col(t, th, co):
        rho = hypot(co.x, co.y)
        c = mix(D_MID, D_RIM, ss(0.40, 0.77, rho))
        c = mix(c, D_PINK, 0.55 * ss(0.2, 1.0, sin(3 * th + 7 * rho + (2.0 if co.z < 0 else 0.0))) * ss(0.05, 0.3, rho))
        c = mix(c, D_BLU, 0.45 * ss(0.3, 1.0, sin(5 * th - 9 * rho + 1.3)) * ss(0.25, 0.5, rho))
        return mix(c, D_HOT, 0.7 * ss(0.45, 0.0, rho) + 0.3 * ss(0.66, 0.76, rho))
    with moved(b, RM):
        lathe(b, prof, 'disc', col, n=36, mat=DISC)
        cr_ = (0.012, 0.10, 0.20, 0.29)
        lathe(b, [(r, 0.040 + 0.014 * (1 - (r / 0.29) ** 2)) for r in cr_] + [(0.29, 0.030), (0.012, 0.030)], 'core',
              lambda t, th, co: mix(D_HOT, D_MID, ss(0.05, 0.29, hypot(co.x, co.y)) * (0.75 + 0.25 * sin(6 * th))), n=24, mat=DISC)

def build_star(b):
    """A stellated octahedron (two crossed tetrahedra), one point toward the viewer, each facet with its own tones."""
    ex = V((1, 1, 1)).normalized(); ez = V((-1, -1, 2)).normalized(); ey = ez.cross(ex)
    c0, s = V((0.23, 0, ZC + 0.02)), 0.20
    def q(v):
        v = V(v)
        return c0 + V((v.dot(ex) * 0.62, v.dot(ey), v.dot(ez) * 1.22)) * s
    k = 0
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                tip = q((sx, sy, sz))
                base = [q((sx, 0, 0)), q((0, sy, 0)), q((0, 0, sz))]
                for j in range(3):
                    h = hsh(k, 1); k += 1
                    c = mix(mix(C_MID, S_MID, h), S_BLU, 0.5 * ss(0.6, 1.0, hsh(k, 2)))
                    poly(b, [tip, base[j], base[(j + 1) % 3]], [mix(c, C_DEEP, 0.35 * hsh(k, 5)), mix(c, S_HOT, 0.85), mix(c, S_HOT, 0.45 + 0.4 * h)], 'star', CRYS)
    for i in range(6):       # small shards circling the star
        f = (15 + 60 * i) * D
        d = V((0, sin(f), cos(f)))
        c = RP(0.50 if i % 2 == 0 else 0.60, f, 0.14)
        ln = 0.075 if i % 2 == 0 else 0.055
        b.tube([c - d * ln, c - d * 0.01, c + d * 0.015, c + d * ln], [0.003, 0.024, 0.024, 0.003], 'shards',
               lambda t, th, co: mix(C_MID, S_HOT, 0.3 + 0.6 * sin(th + 1) ** 2), n=4, up=X, mat=CRYS, caps=(False, False))
        flat(b)

def build(b):
    orig = b.vert
    b.vert = lambda co, color, bone_, t: orig(G(co), color, bone_, t)     # everything is modelled in the local frame
    build_tiers(b)
    build_fins(b)
    build_pilaster(b)
    build_shrine(b)
    build_column(b)
    build_platform(b)
    build_cradle(b)
    build_ring(b)
    build_disc(b)
    build_star(b)

# ------------------------------------------------------------------ clips
FCN = ['fc%d' % i for i in range(len(FINS))]
RGN = ['rg%d' % i for i in range(len(CLAMPS))]
TGN = ['tg0', 'tg1', 'tg2']
MOVED = ['star', 'shards', 'aring']
SCALED = MOVED + FCN + RGN + TGN + ['cgems', 'door', 'pgem', 'plat', 'armL', 'armR', 'podL', 'podR', 'cradle', 'csq', 'hgem', 'ring', 'disc', 'core']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def spin(a): return Matrix.Rotation(a, 4, NX)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['star'] = (spin(0.32 * sin(w)), (0, 0, 0.035 * sin(w + 0.8)))           # the star rocks and bobs
    sc['star'] = uni(1 + 0.05 * sin(2 * w))
    fk['shards'] = (spin(2 * pi / 3 * f / IDLE), (0, 0, 0))                    # the shards circle it: a third of a turn per loop
    sc['core'] = uni(1 + 0.22 * sin(w))                                        # the disc's bright core breathes
    sc['disc'] = uni(1 + 0.004 * sin(w))
    fk['aring'] = (I4, (0, 0, 0.05 * sin(w)))                                  # the antenna rings slide
    for k, n in enumerate(RGN):                                                # the clamps' gems pulse in turn
        sc[n] = uni(1 + 0.16 * max(0.0, cos(w - k * 2 * pi / 3)) ** 3)
    for k, n in enumerate(FCN):                                                # a pulse runs round the fins' crystals
        sc[n] = uni(1 + 0.22 * max(0.0, cos(w - k * 2 * pi / len(FCN))) ** 4)
    sc['csq'] = uni(1 + 0.08 * sin(2 * w + 1))
    sc['door'] = uni(1 + 0.05 * sin(w + 2))
    sc['hgem'] = uni(1 + 0.012 * sin(2 * w))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(TGN):                                    # the base's gems push out of the walls, tier by tier
        s = curve([(1 + 3 * k, 0.93, 's'), (5 + 3 * k, 1.0, 's')], f)
        sc[n] = (s, 1.0, s)
    s = curve([(8, 0.80, 's'), (13, 1.0, 's')], f)
    sc['cgems'] = (s, 1.0, s)
    for k, n in enumerate(FCN):
        sc[n] = on(f, 3 + 1.5 * k)
    sc['door'] = on(f, 6)
    sc['pgem'] = on(f, 9)
    sc['plat'] = OFF if f < 6 else uni(grow(f, 6, 11))             # the platform grows out of the neck
    for j, n in enumerate(('L', 'R')):
        t0 = 14 + 3 * j
        sc['arm' + n] = OFF if f < t0 else uni(grow(f, t0, 10))    # the arms reach out, the antennas rise
        sc['pod' + n] = OFF if f < t0 + 9 else uni(grow(f, t0 + 9, 8))
    sc['cradle'] = OFF if f < 18 else uni(grow(f, 18, 11))         # the block and the horns rise
    sc['csq'] = on(f, 30)
    sc['hgem'] = OFF if f < 31 else on(f, 32)
    sc['ring'] = OFF if f < 28 else uni(grow(f, 28, 17))           # the ring grows out of the block
    for k, n in enumerate(RGN):
        sc[n] = on(f, 45 + 2 * k)
    sc['disc'] = OFF if f < 46 else uni(curve([(46, 0.02, 's'), (58, 1.0, 's')], f))    # the disc spreads from its centre
    sc['core'] = OFF if f < 54 else uni(curve([(54, 0.05, 's'), (61, 1.3, 'o'), (66, 1.0, 's')], f))
    sc['star'] = OFF if f < 56 else uni(curve([(56, 0.03, 's'), (65, 1.12, 'o'), (70, 1.0, 's')], f))
    fk['star'] = (spin(curve([(56, 2.1, 's'), (70, 0.0, 'o')], f)), (0, 0, 0))
    sc['shards'] = OFF if f < 62 else uni(grow(f, 62, 8))
    fk['shards'] = (spin(curve([(62, -1.2, 's'), (72, 0.0, 'o')], f)), (0, 0, 0))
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

NOTE = ('The glowing violet disc inside the ring, the star-shaped crystal and the small shards in front of it, the violet gems and crystals and the thin '
        'glowing violet lines stay exactly as rendered: keep their shapes and paint nothing over them. Keep every fin, tier, arm, antenna, horn and the '
        'ring exactly where the render shows them and add no parts. Dark panels stay dark, silver metal stays grey silver, not pink.')
UNIT = dict(
    slug='celestial_beacon_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/celestial_beacon_dome_idle.png',
    describe='an alien psionic starlight beacon: a tall tapering column of polished silver metal with dark violet panels that carry thin glowing circuit lines and diamonds, on a round stepped base of three silver tiers with dark arcade walls and violet gems, clasped by heavy curved silver fins with angular feet and violet crystals, a small arched shrine with a glowing door; on top a round platform with two arms carrying antenna pods and a cradle with two crescent horns holding a large upright silver ring with heavy clamp blocks, filled by a glowing violet disc with a star-shaped crystal floating in front of it',
    paint_style='smooth polished grey-silver alien metal plates with bevelled edges, fine engraved panel seams and painted highlights, dark grey-violet recessed walls with silver gothic arch tracery, dark violet panels with thin glowing violet circuit lines, glowing violet diamond gems. Strong contrast between bright silver and dark violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
