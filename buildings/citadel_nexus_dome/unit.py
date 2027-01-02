"""Citadel Nexus Dome (cosmic_enclave main base, footprint 5 x 5 cells = 5 x 5 m): a steep stepped pyramid of pale
silver stone. A low walled terrace with a leaning obelisk at each corner and a gatehouse in the middle of each face
(stairs, a glowing doorway under an A-frame pylon with a diamond gem, a railed balcony beside it), a second tier
with small crystals on pedestals at its corners, then three telescoping pyramid tiers with dark violet rune bands,
upper gates leaning on them (open glowing arches on the flanks, gem plaques front and back), corner fins, four
horns round the top platform and, floating above it, the great crystal with its ring, two stone arcs and shards.
The front is +X.
Run: ../../kit/unit.sh buildings/citadel_nexus_dome stills clip=Idle clip=Construct

Everything is hard-edged stone, so the parts are lofted flat-faced solids (`loft`) rather than the kit's rounded
tubes. The model is symmetric about the XZ plane except for where the door and the balcony sit on the front and rear
gatehouses, which does not show in the mirrored side view. Crystals and gems are one unpainted emissive material
that takes several violet tones from vertex colours. Glow is constant, so the clips work with bones alone: tiers
telescope out of each other, gems come out of their carriers, the great crystal grows out of the platform."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import floor, hypot

# ------------------------------------------------------------------ colours and materials
STONE = L(0.69, 0.69, 0.73); STONE_L = L(0.84, 0.84, 0.87); STONE_D = L(0.47, 0.48, 0.56); STONE_B = L(0.58, 0.62, 0.72)
VIO = L(0.42, 0.33, 0.62); VIO_D = L(0.27, 0.21, 0.44); FOUND = L(0.36, 0.37, 0.45)
C_DEEP = L(0.33, 0.11, 0.62); C_MID = L(0.52, 0.24, 0.86); C_LIGHT = L(0.70, 0.44, 0.97); C_PALE = L(0.86, 0.70, 1.0)
TONES = (C_DEEP, C_DEEP, C_MID, C_LIGHT, C_PALE, C_PALE)
ROCK, CRYS, PSI = range(3)
MATS = [
    dict(name='Stone', rough=0.5, coat=0.25, metallic=0.15),
    dict(name='Crystal', emit=0.75, rough=0.2, coat=0.6, paint=False),          # crystals, gems, doorways: tones from vertex colours
    dict(name='Psi', color=L(0.70, 0.40, 1.0), emit=1.0, rough=0.3),            # thin light strips and rune dashes
]
SQ2 = sqrt(2)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

def N(k): return V((round(cos(k * pi / 2)), round(sin(k * pi / 2)), 0))      # outward normal of face k (0 = front, +X)
def T(k): return V((-round(sin(k * pi / 2)), round(cos(k * pi / 2)), 0))     # along face k
def F(k, a, lat, z):
    """Point of face k's frame: a metres out from the axis, lat along the face, at height z."""
    return N(k) * a + T(k) * lat + Z * z
def SX(j): return (1, -1, -1, 1)[j]                                          # corner j: (+,+), (-,+), (-,-), (+,-)
def SY(j): return (1, 1, -1, -1)[j]
def DG(j): return V((SX(j), SY(j), 0)) / SQ2                                 # outward along corner j's diagonal
def DT(j): return V((-SY(j), SX(j), 0)) / SQ2

def rect(k, a0, a1, l0, l1, z): return [F(k, a0, l0, z), F(k, a1, l0, z), F(k, a1, l1, z), F(k, a0, l1, z)]
def sq(a, z): return [V((a, a, z)), V((-a, a, z)), V((-a, -a, z)), V((a, -a, z))]

# ------------------------------------------------------------------ helpers
def _cap(b, vs, pts, mat):
    n = V((0, 0, 0))
    for i in range(len(pts)):
        n += pts[i].cross(pts[(i + 1) % len(pts)])
    n.normalize()
    u = (pts[1] - pts[0]).normalized()
    w = n.cross(u)
    uv = [(p.dot(u), p.dot(w)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-4, max(y for _, y in uv) + 1e-4, []])
    b.face(vs, uv, mat, uv)
    b.charts[-1][2][-1].smooth = False

def loft(b, rings, bone, color, mat=0, caps=(True, True)):
    """A flat-faced solid: consecutive rings (lists of the same number of points) joined by quads, the first and
    last ring closed by a polygon. color is a linear RGB tuple or fn(position)."""
    rings = [[V(p) for p in r] for r in rings]
    m = len(rings[0])
    cf = color if callable(color) else (lambda co: color)
    per = []
    for r in rings:
        c = [0.0]
        for j in range(m):
            c.append(c[-1] + (r[(j + 1) % m] - r[j]).length)
        per.append(c)
    hs = [0.0]
    for r0, r1 in zip(rings, rings[1:]):
        hs.append(hs[-1] + max((p1 - p0).length for p0, p1 in zip(r0, r1)))
    b.charts.append([max(c[-1] for c in per), hs[-1], []])
    vs = [[b.vert(p, cf(p), bone, 0.0) for p in r] for r in rings]
    for i in range(len(rings) - 1):
        for j in range(m):
            j1 = (j + 1) % m
            uv = ((per[i][j], hs[i]), (per[i][j + 1], hs[i]), (per[i + 1][j + 1], hs[i + 1]), (per[i + 1][j], hs[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = False
    if caps[0]:
        _cap(b, vs[0], rings[0], mat)
    if caps[1]:
        _cap(b, vs[-1], rings[-1], mat)

def block(b, k, a0, a1, l0, l1, z0, z1, bone, color, mat=0):
    loft(b, [rect(k, a0, a1, l0, l1, z0), rect(k, a0, a1, l0, l1, z1)], bone, color, mat)

def prism(b, k, prof, l0, l1, bone, color, mat=0):
    """The cross-section prof [(a, z), ...] of face k's frame, extruded along the face from l0 to l1."""
    loft(b, [[F(k, a, l0, z) for a, z in prof], [F(k, a, l1, z) for a, z in prof]], bone, color, mat)

def beam(b, pts, w, d, up, bone, color, mat=0):
    """A square-edged bar along pts: w half across, d half along `up`."""
    pts = [V(p) for p in pts]
    rings = []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        un = (V(up) - tg * V(up).dot(tg)).normalized()
        sd = tg.cross(un)
        rings.append([p - sd * w - un * d, p + sd * w - un * d, p + sd * w + un * d, p - sd * w + un * d])
    loft(b, rings, bone, color, mat)

def tier(b, prof, bone, color):
    loft(b, [sq(a, z) for a, z in prof], bone, color)

def gem(b, c, up, right, nrm, ht, hb, w, t, bone, seed=0.0):
    """A cut gem lying on a surface: a kite (ht up, hb down, w to either side of c) with a raised middle."""
    c, up, right, nrm = V(c), V(up).normalized(), V(right).normalized(), V(nrm).normalized()
    rim = [c + up * ht, c + right * w, c - up * hb, c - right * w]
    cols = [C_PALE, C_DEEP if hsh(seed, 1) > 0.5 else C_MID, C_MID if hsh(seed, 2) > 0.4 else C_DEEP, C_LIGHT]
    b.charts.append([4 * w, ht + hb, []])
    rv = [b.vert(p, col, bone, 0.0) for p, col in zip(rim, cols)]
    fv = b.vert(c + nrm * t, mix(C_LIGHT, C_PALE, hsh(seed, 3)), bone, 0.0)
    bv = b.vert(c - nrm * t * 0.6, C_DEEP, bone, 0.0)
    uvr = [(w, ht + hb), (2 * w, hb), (w, 0.0), (0.0, hb)]
    for i in range(4):
        i1 = (i + 1) % 4
        for apex, du in ((fv, 0.0), (bv, 2 * w)):
            uv = [(uvr[i][0] + du, uvr[i][1]), (uvr[i1][0] + du, uvr[i1][1]), (w + du, hb)]
            b.face((rv[i], rv[i1], apex), uv, CRYS, uv)
            b.charts[-1][2][-1].smooth = False

def xtal(b, c, axis, r, h, bone, sides=6, seed=0.0, shape=((-0.5, 0.06), (-0.24, 0.80), (0.10, 1.0), (0.31, 0.72), (0.5, 0.06))):
    """A free-standing crystal: a faceted spindle along `axis`, h long and r in radius, its corners in several tones."""
    c, axis = V(c), V(axis).normalized()
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    rings, cols = [], {}
    for i, (t, rr) in enumerate(shape):
        ring = []
        for j in range(sides):
            a = 2 * pi * (j + 0.25 * (i % 2)) / sides + seed
            k = rr * r * (0.86 + 0.28 * hsh(i, j, seed))
            ring.append(c + axis * t * h + (u * cos(a) + w * sin(a)) * k)
        rings.append(ring)
    def col(co):
        v = hsh(round(co.x * 97), round(co.y * 89), round(co.z * 83 + seed * 7))
        tone = TONES[int(v * len(TONES)) % len(TONES)]
        return mix(tone, C_PALE, 0.35 * ss(0.1, 0.5, (co - c).dot(axis) / h))
    loft(b, rings, bone, col, CRYS)

def plaque(b, k, wf, lat, zc, ht, hb, w, bone, gbone, th=0.05, back=0.02, color=None):
    """A diamond-shaped stone plate with a gem, lying on the wall of face k whose distance from the axis at height z
    is wf(z)."""
    def pt(dz, dl, off):
        return F(k, wf(zc + dz) + off, lat + dl, zc + dz)
    up = (pt(ht, 0, 0) - pt(-hb, 0, 0)).normalized()
    nrm = T(k).cross(up)
    loft(b, [[pt(ht, 0, o), pt(0, w, o), pt(-hb, 0, o), pt(0, -w, o)] for o in (-back, th)], bone,
         color or (lambda co: STONE_L if (co - pt(0, 0, 0)).dot(nrm) > 0 else STONE_D))
    gem(b, pt(0, 0, th + 0.003), up, T(k), nrm, ht * 0.62, hb * 0.62, w * 0.58, 0.03, gbone, seed=k + lat + zc)

def stone(seed=0.0, c0=STONE, c1=STONE_B, f=0.45):
    """Stone with a cool cast that differs from corner to corner."""
    return lambda co: mix(c0, c1, f * hsh(round(co.x * 31), round(co.y * 29), round(co.z * 37) + seed))

# ------------------------------------------------------------------ dimensions (metres)
DS = (1, 1, 1, -1)                 # per face: the side of the gatehouse the door is on (the balcony is on the other)
A_TOP, B_TOP, C1_TOP, C2_TOP, C3_TOP = 0.80, 1.45, 2.12, 2.64, 3.06
TB = (1.93, 1.84, A_TOP, B_TOP, 0.15)       # tier: half-width at the foot and at the top, foot, top, height of the rune band
TC1 = (1.47, 1.36, B_TOP, C1_TOP, 0.14)
TC2 = (1.04, 0.94, C1_TOP, C2_TOP, 0.12)
TC3 = (0.69, 0.60, C2_TOP, C3_TOP, 0.10)
XC = V((0, 0, 4.02))                        # the great crystal's centre
HANG = [(0, B_TOP - 0.74), (0, -0.69), (0, -0.55), (0, -0.50)]

def tprof(ab, at, z0, z1, bh):
    return [(ab - 0.04, z0 - 0.02), (ab - 0.04, z0 + bh), (ab + 0.03, z0 + bh), (ab + 0.03, z0 + bh + 0.05), (at, z1 - 0.07), (at - 0.08, z1)]

def twall(tp):
    """Distance of a tier's battered wall from the axis at height z."""
    ab, at, z0, z1, bh = tp
    return lambda z: ab + 0.03 + (at - ab - 0.03) * (z - z0 - bh - 0.05) / (z1 - 0.07 - z0 - bh - 0.05)

def tcol(tp, seed):
    ab, at, z0, z1, bh = tp
    st = stone(seed)
    def f(co):
        if co.z < z0 + bh + 0.001:
            return VIO_D if co.z < z0 + bh - 0.01 else VIO
        if co.z < z0 + bh + 0.06 or co.z > z1 - 0.01:
            return STONE_L
        return st(co)
    return f

WUG = lambda z: 1.76 - (z - 1.53) * 0.56 / 0.91     # the slope of an upper gate's housing

# ------------------------------------------------------------------ bones
AXB = lambda z: ((0, 0, z), (0, 0, z + 0.3))        # a bone on the axis: x and z scale are radial, y is vertical
def up_bone(name, head, parent):
    bone(name, head, V(head) + Z * 0.3, parent)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('wallA', *AXB(0.10), 'root')
bone('strip', *AXB(0.10), 'wallA')
for j in range(4):
    c = V((SX(j) * 2.2, SY(j) * 2.2, 0))
    up_bone('ob%d' % j, c + Z * 0.10, 'root')
    up_bone('obg%d' % j, c + Z * 0.75, 'ob%d' % j)
for k in range(4):
    up_bone('gate%d' % k, F(k, 1.9, 0, 0.10), 'root')
    bone('gg%d' % k, F(k, 1.95, DS[k] * 0.38, 0.8), F(k, 2.05, DS[k] * 0.38, 0.8), 'gate%d' % k)
bone('tB', *AXB(A_TOP), 'root')
bone('staffs', *AXB(A_TOP), 'tB')
bone('sg', *AXB(1.5), 'staffs')
bone('peds', *AXB(B_TOP), 'tB')
PC = [V((SX(j) * 1.52, SY(j) * 1.52, 1.99)) for j in range(4)]
for j in range(4):
    up_bone('pc%d' % j, PC[j], 'peds')
bone('c1', *AXB(B_TOP), 'tB')
for k in range(4):
    up_bone('ug%d' % k, F(k, 1.38, 0, 1.50), 'c1')
    bone('ugg%d' % k, F(k, 1.30, 0, 1.95), F(k, 1.40, 0, 1.95), 'ug%d' % k)
bone('c2', *AXB(C1_TOP), 'c1')
bone('fins', *AXB(2.30), 'c2')
bone('cg2', *AXB(2.43), 'c2')
bone('c3', *AXB(C2_TOP), 'c2')
bone('horns', *AXB(2.80), 'c3')
bone('hg', *AXB(3.0), 'horns')
bone('pad', *AXB(3.10), 'c3')
bone('crystal', XC, XC + Z * 0.3, 'c3')
for n in ('ring', 'arcs', 'shA', 'shB'):
    bone(n, XC, XC + Z * 0.3, 'crystal')

# ------------------------------------------------------------------ model
def dashes(b, tp, bone, seed):
    """Glowing rune dashes in a tier's dark band: a broken line on each face, different on every face."""
    ab, at, z0, z1, bh = tp
    a = ab - 0.04
    for k in range(4):
        x = -a + 0.10
        i = 0
        while x < a - 0.2:
            ln = (0.16 + 0.34 * hsh(k, i, seed)) * min(1.0, a)
            x1 = min(x + ln, a - 0.08)
            zc = z0 + bh * (0.36 + 0.3 * (hsh(i, k, seed + 1) > 0.5))
            block(b, k, a - 0.01, a + 0.008, x, x1, zc - 0.012, zc + 0.012, bone, (0, 0, 0), PSI)
            if hsh(k, i, seed + 2) > 0.45:      # a short riser, as on a circuit
                block(b, k, a - 0.01, a + 0.008, x1 - 0.024, x1, zc, zc + bh * 0.3, bone, (0, 0, 0), PSI)
            x = x1 + 0.05 + 0.06 * hsh(i, seed, k)
            i += 1

def base(b):
    loft(b, [sq(2.40, 0.0), sq(2.40, 0.10), sq(2.36, 0.14)], 'root', lambda co: FOUND if co.z > 0.05 else mix(FOUND, VIO_D, 0.5))

def walls(b):
    """The terrace wall with its light strip and the leaning ribs."""
    st = stone(1.0)
    tier(b, [(2.33, 0.10), (2.33, 0.24), (2.27, 0.27), (2.21, 0.70), (2.27, 0.72), (2.27, A_TOP)], 'wallA',
         lambda co: STONE_D if co.z < 0.25 else STONE_L if co.z > 0.71 else st(co))
    for k in range(4):
        for s in (-1, 1):
            l0, l1 = sorted((s * 0.92, s * 1.92))
            block(b, k, 2.25, 2.283, l0, l1, 0.30, 0.355, 'strip', (0, 0, 0), PSI)
            l = s * 1.36
            p0, p1 = F(k, 2.41, l, 0.13), F(k, 2.23, l, 0.88)
            beam(b, [p0, p1], 0.11, 0.07, N(k), 'wallA', lambda co: STONE_L if co.z > 0.5 else STONE)
            block(b, k, 2.14, 2.33, l - 0.135, l + 0.135, 0.83, 0.92, 'wallA', STONE_L)
            block(b, k, 2.34, 2.50, l - 0.15, l + 0.15, 0.0, 0.13, 'wallA', STONE_D)
            tg = (p1 - p0).normalized()
            un = (N(k) - tg * N(k).dot(tg)).normalized()
            beam(b, [p0.lerp(p1, 0.14) + un * 0.072, p0.lerp(p1, 0.86) + un * 0.072], 0.042, 0.012, N(k), 'strip', (0, 0, 0), PSI)

def obelisks(b):
    for j in range(4):
        c = V((SX(j) * 2.2, SY(j) * 2.2, 0))
        ex, ey = V((SX(j), 0, 0)), V((0, SY(j), 0))
        bn = 'ob%d' % j
        def ring(h, zo, zi=None):
            zi = zo if zi is None else zi
            pts = [c + ex * h + Z * zo, c + ey * h + Z * zo, c - ex * h + Z * zi, c - ey * h + Z * zi]
            return pts if SX(j) * SY(j) > 0 else pts[::-1]
        loft(b, [ring(0.30, 0.0), ring(0.30, 0.15), ring(0.25, 0.21)], bn, STONE_D)
        loft(b, [ring(0.215, 0.20), ring(0.20, 0.42), ring(0.13, 1.44, 1.16)], bn,
             lambda co: STONE_L if co.z > 1.3 else mix(STONE_B, STONE, ss(0.2, 0.6, co.z)))
        hw = lambda z: (0.215 + (0.13 - 0.215) * (z - 0.20) / 1.10) / SQ2
        for nf in (DG(j), DT(j), -DT(j)):       # a long gem on the outer face and on either side face
            pa, pb = c + nf * hw(0.45) + Z * 0.45, c + nf * hw(1.05) + Z * 1.05
            upv = (pb - pa).normalized()
            right = Z.cross(nf)
            gem(b, (pa + pb) / 2 + nf * 0.004, upv, right, nf, 0.36, 0.36, 0.062, 0.03, 'obg%d' % j, seed=j + nf.x)

def gates(b):
    stair = [(2.16, 0.10), (2.50, 0.10), (2.50, 0.17), (2.41, 0.17), (2.41, 0.26), (2.32, 0.26), (2.32, 0.36), (2.16, 0.36)]
    cheek = [(2.16, 0.08), (2.50, 0.08), (2.50, 0.20), (2.24, 0.48), (2.16, 0.48)]
    for k in range(4):
        ds, bn, gn = DS[k], 'gate%d' % k, 'gg%d' % k
        ld, lb = ds * 0.38, -ds * 0.40
        st = stone(3.0 + k)
        loft(b, [rect(k, 1.7, 2.18, -0.86, 0.86, 0.10), rect(k, 1.7, 2.18, -0.86, 0.86, 0.30), rect(k, 1.7, 2.15, -0.84, 0.84, 0.32),
                 rect(k, 1.7, 2.12, -0.82, 0.82, 1.20)], bn, lambda co: VIO if co.z < 0.31 else st(co))
        # the balcony: a slab on a corbel, with a railing
        plan = [(1.75, lb - 0.55), (2.25, lb - 0.55), (2.42, lb - 0.36), (2.42, lb + 0.36), (2.25, lb + 0.55), (1.75, lb + 0.55)]
        ring = lambda sc, z: [F(k, 2.0 + (a - 2.0) * sc, lb + (l - lb) * sc, z) for a, l in plan]
        loft(b, [ring(0.72, 1.04), ring(1.0, 1.18), ring(1.0, 1.30)], bn, lambda co: STONE_L if co.z > 1.25 else STONE_D if co.z < 1.1 else STONE)
        rail = [(1.84, lb - 0.52), (2.23, lb - 0.52), (2.39, lb - 0.345), (2.39, lb + 0.345), (2.23, lb + 0.52), (1.84, lb + 0.52)]
        beam(b, [F(k, a, l, 1.47) for a, l in rail], 0.026, 0.022, Z, bn, STONE_L)
        posts = list(rail)
        for (a0, l0), (a1, l1) in zip(rail, rail[1:]):
            m = max(1, round(hypot(a1 - a0, l1 - l0) / 0.2))
            posts += [(a0 + (a1 - a0) * i / m, l0 + (l1 - l0) * i / m) for i in range(1, m)]
        for a, l in posts:
            beam(b, [F(k, a, l, 1.29), F(k, a, l, 1.46)], 0.017, 0.017, N(k), bn, STONE)
        # the door: an A-frame pylon with a gem plaque over a glowing doorway, stairs between two cheeks
        for s in (-1, 1):
            beam(b, [F(k, 2.38, ld + s * 0.44, 0.10), F(k, 2.22, ld + s * 0.13, 1.56)], 0.07, 0.06, N(k), bn,
                 lambda co: mix(STONE, STONE_L, ss(0.3, 1.3, co.z)))
            l0, l1 = sorted((ld + s * 0.30, ld + s * 0.38))
            prism(b, k, cheek, l0, l1, bn, lambda co: STONE_D if co.z < 0.15 else STONE)
        plaque(b, k, lambda z: 2.22, ld, 1.42, 0.38, 0.36, 0.18, bn, gn, th=0.07)
        block(b, k, 2.10, 2.19, ld - 0.25, ld + 0.25, 0.36, 1.06, bn, VIO_D)
        door = [(ld - 0.19, 0.38), (ld + 0.19, 0.38), (ld + 0.17, 0.80), (ld, 1.0), (ld - 0.17, 0.80)]
        loft(b, [[F(k, a, l, z) for l, z in door] for a in (2.17, 2.205)], gn,
             lambda co: mix(C_DEEP, C_LIGHT, ss(0.38, 1.0, co.z) * (0.7 + 0.3 * hsh(co.x * 9, co.y * 9, co.z * 9))), CRYS)
        prism(b, k, stair, ld - 0.30, ld + 0.30, bn, lambda co: mix(STONE_D, STONE_L, ss(0.1, 0.36, co.z)))

def tier_b(b):
    tier(b, tprof(*TB), 'tB', tcol(TB, 5.0))
    dashes(b, TB, 'tB', 1.0)
    for k in range(4):                         # leaning staffs with a gem head, two on each face
        for s in (-1, 1):
            l = s * 1.14
            beam(b, [F(k, 2.07, l, A_TOP), F(k, 1.91, l, 1.40)], 0.036, 0.032, N(k), 'staffs', STONE)
            plaque(b, k, lambda z: 1.90, l, 1.52, 0.18, 0.17, 0.09, 'staffs', 'sg', th=0.045)
    for j in range(4):                         # a pedestal with two prongs and a floating crystal on each corner
        c = V((SX(j) * 1.52, SY(j) * 1.52, 0))
        ex, ey = V((SX(j), 0, 0)), V((0, SY(j), 0))
        def ring(h, z):
            pts = [c + ex * h + Z * z, c + ey * h + Z * z, c - ex * h + Z * z, c - ey * h + Z * z]
            return pts if SX(j) * SY(j) > 0 else pts[::-1]
        loft(b, [ring(0.21, 1.44), ring(0.21, 1.52), ring(0.14, 1.56), ring(0.14, 1.65)], 'peds', lambda co: VIO if co.z < 1.53 else STONE_L)
        for s in (-1, 1):
            p = c + DT(j) * s * 0.085
            beam(b, [p + Z * 1.62, p + DT(j) * s * 0.07 + Z * 1.84], 0.03, 0.026, DG(j), 'peds', STONE_L)
        xtal(b, PC[j], Z, 0.085, 0.46, 'pc%d' % j, sides=4, seed=1.0 + j)

def upper_gates(b):
    housing = [(1.30, 1.45), (1.76, 1.45), (1.76, 1.53), (1.20, 2.44), (0.98, 2.44)]
    for k in range(4):
        bn, gn = 'ug%d' % k, 'ugg%d' % k
        arch = k % 2 == 1                       # the flanks have an open glowing arch, front and rear a gem plaque
        st = stone(7.0 + k)
        prism(b, k, housing, -0.36, 0.36, bn, VIO_D if arch else (lambda co: st(co)))
        for s in (-1, 1):
            beam(b, [F(k, 1.81, s * 0.45, 1.45), F(k, WUG(2.52) + 0.05, s * 0.10, 2.52)], 0.065, 0.06, N(k), bn,
                 lambda co: mix(STONE, STONE_L, ss(1.5, 2.4, co.z)))
        block(b, k, WUG(2.5) - 0.10, WUG(2.5) + 0.08, -0.17, 0.17, 2.44, 2.56, bn, STONE_L)
        if arch:
            shape = [(1.58, -0.25), (1.58, 0.25), (2.12, 0.12), (2.30, 0.0), (2.12, -0.12)]
            loft(b, [[F(k, WUG(z) + o, l, z) for z, l in shape] for o in (0.004, 0.022)], gn,
                 lambda co: mix(C_DEEP, C_LIGHT, ss(1.58, 2.33, co.z) * (0.65 + 0.35 * hsh(co.x * 7, co.y * 7, co.z * 7))), CRYS)
        else:
            plaque(b, k, WUG, 0, 2.0, 0.36, 0.36, 0.19, bn, gn, th=0.045)

def pyramid(b):
    tier(b, tprof(*TC1), 'c1', tcol(TC1, 9.0))
    dashes(b, TC1, 'c1', 2.0)
    tier(b, tprof(*TC2), 'c2', tcol(TC2, 11.0))
    dashes(b, TC2, 'c2', 3.0)
    tier(b, tprof(*TC3), 'c3', tcol(TC3, 13.0))
    dashes(b, TC3, 'c3', 4.0)
    tier(b, [(0.50, 3.05), (0.50, 3.10), (0.46, 3.12)], 'c3', STONE_L)
    for k in range(4):
        plaque(b, k, twall(TC2), 0, 2.44, 0.17, 0.16, 0.13, 'c2', 'cg2', th=0.045)
    for j in range(4):                          # a fin on the deck at each corner, leaning on the tier above
        prof = [(1.40, C1_TOP), (1.80, C1_TOP), (1.80, C1_TOP + 0.06), (1.30, 2.62), (1.18, 2.62)]
        rings = [[DG(j) * r + DT(j) * o + Z * z for r, z in prof] for o in (-0.06, 0.06)]
        loft(b, rings, 'fins', lambda co: mix(STONE_B, STONE_L, ss(2.1, 2.6, co.z)))

def crown(b):
    """Four horns and four corner shields round the platform, the glowing pad on it."""
    for k in range(4):
        top = [F(k, 0.62, -0.05, 3.40), F(k, 0.72, -0.05, 3.62), F(k, 0.72, 0.05, 3.62), F(k, 0.62, 0.05, 3.40)]
        loft(b, [rect(k, 0.56, 0.80, -0.14, 0.14, 2.70), rect(k, 0.58, 0.76, -0.12, 0.12, 3.10), top], 'horns',
             lambda co: mix(STONE, STONE_L, ss(2.8, 3.5, co.z)))
        upv = (F(k, 0.76, 0, 3.10) - F(k, 0.80, 0, 2.70)).normalized()
        gem(b, F(k, 0.783, 0, 2.98), upv, T(k), N(k), 0.20, 0.20, 0.07, 0.03, 'hg', seed=20.0 + k)
    for j in range(4):
        r = lambda z: 0.98 - (z - 2.74) * 0.5
        def pt(z, dl, off):
            return DG(j) * (r(z) + off) + DT(j) * dl + Z * z
        loft(b, [[pt(3.30, 0, o), pt(2.98, 0.21, o), pt(2.66, 0, o), pt(2.98, -0.21, o)] for o in (-0.20, 0.05)], 'horns',
             lambda co: STONE_L if co.z > 3.2 else STONE)
        upv = (pt(3.30, 0, 0) - pt(2.66, 0, 0)).normalized()
        gem(b, pt(2.98, 0, 0.053), upv, DT(j), DT(j).cross(upv), 0.17, 0.17, 0.10, 0.03, 'hg', seed=30.0 + j)
    hexr = lambda rr, z: [P(rr, i * pi / 3, z) for i in range(6)]
    tones = (C_LIGHT, C_MID, C_PALE, C_MID, C_LIGHT, C_DEEP)
    loft(b, [hexr(0.34, 3.115), hexr(0.31, 3.14)], 'pad', lambda co: tones[int(round(atan2(co.y, co.x) / (pi / 3))) % 6], CRYS)

def nexus(b):
    """The great crystal, the ring of light round it, two stone arcs and six shards."""
    xtal(b, XC, Z, 0.31, 1.26, 'crystal', sides=6, seed=0.4,
         shape=((-0.5, 0.05), (-0.36, 0.42), (-0.20, 0.86), (0.08, 1.0), (0.27, 0.80), (0.40, 0.42), (0.5, 0.05)))
    tilt = Ry(radians(14))
    path = [XC + tilt @ P(0.46, i * 2 * pi / 28, 0) for i in range(29)]
    b.tube(path, [0.016] * 29, 'ring', (0, 0, 0), n=4, mat=PSI, caps=(False, False))
    for i in range(2):
        a0 = i * pi + radians(35)
        pts = [XC + P(0.68, a0 + radians(d), 0) for d in range(0, 61, 10)]
        beam(b, pts, 0.045, 0.085, Z, 'arcs', lambda co: mix(STONE_D, STONE_L, ss(-0.08, 0.08, co.z - XC.z)))
    for i in range(3):
        a = i * 2 * pi / 3
        xtal(b, XC + P(0.50, a + 0.5, 0.36), Z + P(0.3, a, 0), 0.05, 0.25, 'shA', sides=4, seed=2.0)
        xtal(b, XC + P(0.57, a + 1.7, -0.36), Z - P(0.35, a, 0), 0.04, 0.18, 'shB', sides=4, seed=3.0)

def floors(b):
    """Dark floors on the decks that the next tier covers: no paint view sees them, they show only in Construct."""
    dark = mix(STONE_D, VIO_D, 0.55)
    for a, z, bn in ((1.86, A_TOP, 'wallA'), (1.40, B_TOP, 'tB'), (0.97, C1_TOP, 'c1'), (0.62, C2_TOP, 'c2')):
        loft(b, [sq(a, z - 0.01), sq(a, z + 0.003)], bn, dark)

def build(b):
    base(b)
    floors(b)
    walls(b)
    obelisks(b)
    gates(b)
    tier_b(b)
    upper_gates(b)
    pyramid(b)
    crown(b)
    nexus(b)

# ------------------------------------------------------------------ clips
R4 = range(4)
MOVED = ['tB', 'c1', 'c2', 'c3', 'crystal', 'shA', 'shB'] + ['pc%d' % j for j in R4]
TURNED = ['ring', 'arcs']
SCALED = (['wallA', 'strip', 'tB', 'staffs', 'sg', 'peds', 'fins', 'cg2', 'horns', 'hg', 'pad', 'crystal', 'ring', 'arcs', 'shA', 'shB']
          + [p + str(i) for p in ('ob', 'obg', 'gate', 'gg', 'pc', 'ug', 'ugg') for i in R4])
GONE = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk.update({n: (I4,) for n in TURNED})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(0.22 * sin(w)), (0, 0, 0.05 * sin(w)))          # the great crystal bobs and sways
    fk['ring'] = (Rz(w),)                                                # the tilted ring of light precesses once
    fk['arcs'] = (Rz(w),)                                                # the arcs' paint differs: a whole turn per loop
    fk['shA'] = (Rz(w), (0, 0, 0.035 * sin(w)))                          # the shards are irregular: a whole turn each
    fk['shB'] = (Rz(-w), (0, 0, -0.03 * sin(w)))
    s = 1 + 0.035 * sin(w)
    sc['crystal'] = (s, 1.0, s)
    for j in R4:
        ph = j * pi / 2
        fk['pc%d' % j] = (Rz(0.5 * (sin(w + ph) - sin(ph))), (0, 0, 0.035 * (sin(w + ph) - sin(ph))))
        g = 1 + 0.25 * (sin(w + ph) - sin(ph))                           # the gems swell in turn
        sc['obg%d' % j] = (g, 1.0, g)
        sc['gg%d' % j] = uni(1 + 0.03 * sin(2 * w + ph) - 0.03 * sin(ph))
        sc['ugg%d' % j] = uni(1 + 0.03 * sin(2 * w - ph) + 0.03 * sin(ph))
    p = 1 + 0.07 * sin(2 * w)
    sc['pad'] = (p, 1.0, p)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that grows from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def rise(f, t0, dur, depth):
    return (I4, (0, 0, curve([(t0, depth, 's'), (t0 + dur * 0.8, 0.02, 'o'), (t0 + dur, 0.0, 's')], f)))

def out(f, t0):
    """Radial scale of gems that come out of the axis to their places."""
    s = curve([(t0, 0.02, 's'), (t0 + 3.5, 1.04, 'o'), (t0 + 5, 1.0, 's')], f)
    return (s, 1.0, s)

def construct(f):
    fk, sc = rest()
    sc['wallA'] = (1.0, grow(f, 1, 11, 0.03), 1.0)                       # the terrace wall goes up on the foundation
    sc['strip'] = (1.0, 1.0, 1.0) if f >= 16 and f not in (18, 19) else (0.94, 1.0, 0.94)
    for j in R4:
        t = 7 + 1.5 * j
        sc['ob%d' % j] = (1.0, grow(f, t, 9), 1.0) if f > t else GONE
        g = curve([(t + 9, 0.3, 's'), (t + 12, 1.2, 'o'), (t + 14, 1.0, 's')], f)
        sc['obg%d' % j] = (g, 1.0, g)
    for i, k in enumerate((2, 1, 3, 0)):                                 # gatehouses, the front one last
        t = 10 + 1.5 * i
        sc['gate%d' % k] = (1.0, grow(f, t, 9), 1.0) if f > t else GONE
        sc['gg%d' % k] = uni(curve([(t + 9, 0.02, 's'), (t + 12, 1.1, 'o'), (t + 14, 1.0, 's')], f))
    # the tiers telescope out of each other; until the terrace stands they wait as a speck under its floor
    sc['tB'] = GONE if f < 15 else uni(1.0)
    fk['tB'] = rise(f, 17, 11, -0.70)
    fk['c1'] = rise(f, 26, 10, -0.69)
    fk['c2'] = rise(f, 34, 9, -0.55)
    fk['c3'] = rise(f, 41, 8, -0.50)
    sc['staffs'] = (1.0, grow(f, 27, 6, 0.03), 1.0) if f > 27 else GONE
    sc['sg'] = out(f, 37)
    sc['peds'] = (1.0, grow(f, 28, 6, 0.03), 1.0) if f > 28 else GONE
    for j in R4:
        t = 58 + 1.2 * j
        sc['pc%d' % j] = uni(curve([(t, 0.02, 's'), (t + 3, 1.25, 'o'), (t + 5, 1.0, 's')], f))
    for i, k in enumerate((2, 1, 3, 0)):
        t = 43 + 1.5 * i
        sc['ug%d' % k] = uni(grow(f, t, 8)) if f > t else GONE
        sc['ugg%d' % k] = uni(curve([(t + 8, 0.02, 's'), (t + 11, 1.1, 'o'), (t + 13, 1.0, 's')], f))
    sc['fins'] = uni(grow(f, 44, 7, 0.3)) if f > 44 else GONE
    sc['cg2'] = out(f, 46)
    sc['horns'] = uni(grow(f, 49, 8, 0.3)) if f > 49 else GONE
    sc['hg'] = out(f, 57)
    p = curve([(55, 0.02, 's'), (60, 1.1, 'o'), (62, 1.0, 's')], f)       # the pad lights, then the crystal grows out of it
    sc['pad'] = (p, 1.0, p)
    sc['crystal'] = uni(curve([(57, 0.02, 's'), (66, 1.08, 'o'), (70, 1.0, 's')], f))
    fk['crystal'] = (I4, (0, 0, curve([(57, -0.88, 's'), (66, 0.04, 'o'), (70, 0.0, 's')], f)))
    sc['ring'] = uni(curve([(63, 0.3, 's'), (68, 1.1, 'o'), (71, 1.0, 's')], f))
    sc['arcs'] = uni(curve([(62, 0.3, 's'), (67, 1.06, 'o'), (70, 1.0, 's')], f))
    fk['arcs'] = (Rz(curve([(60, -pi / 2, 's'), (70, 0.0, 'o')], f)),)
    for n, t in (('shA', 63), ('shB', 64)):
        sc[n] = uni(curve([(t, 0.25, 's'), (t + 5, 1.08, 'o'), (t + 7, 1.0, 's')], f))
    return fk, planted, sc

UNIT = dict(
    slug='citadel_nexus_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/citadel_nexus_dome_idle.png',
    describe='a steep stepped alien pyramid temple of pale silver-white stone, the main base of a psionic alien faction: a low walled terrace with glowing violet light strips, leaning ribs and a tall leaning obelisk with long violet gem inlays at each corner, a gatehouse in the middle of each side with stairs, a glowing violet doorway under an A-frame pylon that carries a diamond-shaped violet gem, and a railed balcony beside it; above it stacked pyramid tiers, each a smooth pale stone block over a recessed dark violet band of glowing rune lines, with small violet crystals on pedestals at the corners, gem-headed staffs, leaning upper gates, corner fins, four horns round the top platform and a large glowing violet crystal floating above it inside a thin ring of light, with two curved stone arcs and small crystal shards around it',
    paint_style='smooth pale silver-white and pearl-grey stone with soft blue-grey and lilac shading, bevelled light edges, thin engraved panel lines and large engraved arcs filled with glowing violet light on the wall panels, dark violet recessed bands with glowing lilac circuit-like rune lines, glowing violet and lilac faceted crystals and gems.',
    paint_notes={'top': 'The square stepped roofs stay pale stone exactly as rendered, with the glowing violet crystal in the middle.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
