"""Bone Spine Turret (nocturne_coven ground defence, footprint 2 x 2 cells = 2 x 2 m, about 4.1 m tall): a tall,
waisted cage of yellowed long bones around a glowing red core, rooted in a twelve-sided plinth of near-black stone.
Three tiers: thick bones with pointed-arch tracery over glowing windows, an iron band, a tier of leaning bones
wrapped by a spiral chain of vertebrae whose ribs sweep up to a slanting iron band, and a fine bone lattice under an
iron crown. Curved horns jut out in three rings; ten claw-like bone spikes rise from the crown around a glowing cup.
Weapon "Bone Spike": the marker bone `fx_muzzle` sits at the tip of the crown claw over +X (the front) and points
along it.
Run: ../../kit/unit.sh buildings/bone_turret stills clip=Idle clip=Construct

The tower is nearly the same all round; the spiral (vertebrae, ribs, slanting band) has its seam at 120 degrees,
away from the game camera. Because of the spiral the flanks differ: there is a `left` paint view and the side view
is not mirrored.
Idle: the three tiers sway in a slow circle, one after the other, the crown claws weave like fingers, horns and ribs
breathe, the vertebrae ripple, the core swells and the heart in the crown cup rises and sinks.
Construct: the plinth stands; a dark brick core and the bones of tier one rise, then tier two and the lattice, each
carrying what is above it; tracery, bands and horns come out, the vertebrae appear one by one and their ribs unfold,
the crown and its claws open, and last the glowing shell swells out through the brick core and the runes light."""
import sys, os, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.150, 0.150, 0.170); ST_D = L(0.065, 0.065, 0.078); ST_L = L(0.29, 0.29, 0.32)   # near-black charcoal stone
BONE = L(0.80, 0.69, 0.44); BONE_D = L(0.42, 0.30, 0.16); BONE_L = L(0.90, 0.83, 0.62); BROWN_D = L(0.26, 0.17, 0.09)
CLOTH = L(0.48, 0.09, 0.09); CLOTH_D = L(0.22, 0.03, 0.04)
IRON = L(0.25, 0.24, 0.26); IRON_D = L(0.10, 0.10, 0.115)
P_DD = L(0.22, 0.01, 0.02); P_D = L(0.45, 0.03, 0.03); P_M = L(0.78, 0.07, 0.04); P_L = L(1.0, 0.20, 0.07); P_H = L(1.0, 0.36, 0.12)
RUNE_C = L(1.0, 0.62, 0.35); RUNE_E = L(1.0, 0.36, 0.20)
STONE, BONEM, IRONM, GLOWM, RUNEM = range(5)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.55, coat=0.05),
    dict(name='Iron', rough=0.5, coat=0.0, metallic=0.6),
    dict(name='Core', emit=0.30, rough=0.3, coat=0.3, paint=False),       # the glowing core and the heart
    dict(name='Rune', emit=0.60, rough=0.4, coat=0.0, paint=False),
]
D = pi / 180
RNG = random.Random(11)
Z_BASE, Z_T1, Z_T2, Z_CR = 0.70, 1.40, 2.78, 3.10       # top of the plinth, of tier one, of tier two, the crown's underside
NB = 12                                                  # long bones per tier
NV, NRIB = 18, 9                                         # vertebrae on the spiral, ribs
NCL = 10                                                 # crown claws
SEAM = 120 * D                                           # where the spiral starts and ends
HORNS = ([('hA%d' % i, (22.5 + 45 * i) * D, 1.50, 0.30, 0.22, 0.062) for i in range(8)]
         + [('hB%d' % i, (30 + 60 * i) * D, 2.02, 0.44, 0.30, 0.080) for i in range(6)]
         + [('hC%d' % i, (60 * i) * D, 3.02, 0.44, 0.26, 0.075) for i in range(6)])   # bone, angle, z, reach, rise, radius

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tan_(a): return V((-sin(a), cos(a), 0))
def U(a, b): return RNG.uniform(a, b)

RK = [(0.0, 0.80), (Z_BASE, 0.78), (Z_T1, 0.67), (1.9, 0.59), (2.4, 0.48), (2.85, 0.48), (3.15, 0.57), (3.6, 0.60), (5.0, 0.60)]

def RC(z):
    """Radius of the cage (centre line of its bones) at height z."""
    for (z0, r0), (z1, r1) in zip(RK, RK[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return RK[-1][1]

def RG(z): return RC(z) - 0.10          # the glowing core
def RS(z): return RG(z) - 0.03           # the dark brick core under it

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

def bone_col(dark=0.0):
    """Yellowed bone: lighter where it faces outward (the tube's `up`), browner at its ends."""
    def f(t, th, co):
        c = mix(BONE_D, BONE, 0.30 + 0.70 * ss(-0.5, 0.9, sin(th)))
        c = mix(c, BONE_D, 0.45 * max(ss(0.18, 0.0, t), ss(0.82, 1.0, t)))
        return mix(c, BROWN_D, dark)
    return f

def horn_col(t, th, co):
    c = mix(BONE_D, BONE, 0.30 + 0.70 * ss(-0.5, 0.9, sin(th)))
    return mix(mix(BROWN_D, c, ss(0.0, 0.22, t)), BONE_L, 0.55 * ss(0.45, 1.0, t))

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def loft(b, rings, bone_, col, mat=0, caps=(True, True), smooth=False):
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
    b.charts.append([us[-1], per[-1], []])
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((us[j], per[i]), (us[j + 1], per[i]), (us[j + 1], per[i + 1]), (us[j], per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = smooth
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

def rect(a, r0, r1, w, z):
    """Rectangle at angle a from radius r0 to r1, half width w, at height z."""
    u, t = rad(a), tan_(a)
    return [u * r0 - t * w + Z * z, u * r1 - t * w + Z * z, u * r1 + t * w + Z * z, u * r0 + t * w + Z * z]

def spike(b, base, tip, r, bone_, c0, c1, mat=0, n=4):
    b.tube([V(base), V(tip)], [r, r * 0.06], bone_, lambda t, th, co: mix(c0, c1, t), n=n, mat=mat, capk=0.3)
    flat(b)

def stroke(b, p, q, w, nrm, bone_, col, mat=RUNEM, h=0.008):
    """A thin raised bar from p to q on a surface with normal nrm."""
    p, q, nrm = V(p), V(q), V(nrm).normalized()
    d = (q - p).normalized()
    s = d.cross(nrm).normalized() * w / 2
    p, q = p - d * w * 0.3, q + d * w * 0.3
    ring = [p - s, q - s, q + s, p + s]
    loft(b, [ring, [x + nrm * h for x in ring]], bone_, col, mat, caps=(False, True))

LB_T = [0.0, 0.05, 0.13, 0.30, 0.70, 0.87, 0.95, 1.0]
LB_R = [1.40, 1.75, 1.05, 0.85, 0.85, 1.05, 1.65, 1.30]

def longbone(b, path, r, bone_, n=7, dark=0.0, k0=1.0, k1=1.0):
    """A long bone with knobby ends along path(t); its lighter side faces away from the tower's axis."""
    pts = [path(t) for t in LB_T]
    mid = path(0.5)
    kn = [k0, k0, 1, 1, 1, 1, k1, k1]
    b.tube(pts, [(r * f * kk * 1.08, r * f * kk * 0.92) for f, kk in zip(LB_R, kn)], bone_, bone_col(dark), n=n, up=V((mid.x, mid.y, 0)),
           mat=BONEM, capk=0.55)

def thorn(b, pts, r, bone_, col=horn_col, n=7, k=7, flatk=1.0, up=None, belly=0.0):
    """A smooth curved spike through pts, tapering from radius r to a point."""
    m = len(pts)
    rr = [(r * ((1 - i / (m - 1)) ** 0.85 + belly * sin(pi * i / (m - 1))) + 0.004,) * 2 for i in range(m)]
    rr = [(a, c * flatk) for a, c in rr]
    b.tube(pts, rr, bone_, col, n=n, k=k, up=up, mat=BONEM, capk=1.2)

def wrap(b, c, d, r, bone_, w=0.035):
    """A dark red cloth binding round a bone at c along d."""
    b.tube([c - d * w, c + d * w], [r, r], bone_, lambda t, th, co: mix(CLOTH_D, CLOTH, 0.3 + 0.6 * ss(-0.5, 0.9, sin(th))), n=6, caps=(False, False))

# ------------------------------------------------------------------ where things are
def bone_a(i): return 2 * pi * i / NB

def t1_path(i):
    a = bone_a(i)
    return lambda t: P(RC(0.64 + 0.80 * t), a, 0.64 + 0.80 * t)

def t2_path(i):
    a = bone_a(i) + 15 * D
    return lambda t: P(RC(1.40 + 1.40 * t) + 0.01, a + 20 * D * t, 1.40 + 1.40 * t)

def spiral(s):
    """The vertebra chain, s = 0..1 once round: (angle, height)."""
    return SEAM + 2 * pi * s, 1.56 + 0.52 * s

def vert_frame(k):
    """Centre, direction along the chain, outward and up-along-the-surface vectors of vertebra k."""
    a, z = spiral((k + 0.5) / NV)
    a1, z1 = spiral((k + 0.6) / NV)
    c = P(RC(z) + 0.085, a, z)
    d = (P(RC(z1) + 0.085, a1, z1) - c).normalized()
    u = rad(a)
    return c, d, u, u.cross(d).normalized() * -1 if u.cross(d).z < 0 else u.cross(d).normalized()

def band_z(a):
    """Height of the slanting iron band at angle a."""
    return 2.26 + 0.30 * (((a - SEAM) % (2 * pi)) / (2 * pi))

def claw_pts(i):
    a = 2 * pi * i / NCL
    h = CLAW_H[i]
    prof = [(0.685, 2.96), (0.715, 3.22), (0.75, 3.22 + 0.30 * h), (0.745, 3.22 + 0.60 * h), (0.67, 3.22 + 0.88 * h)]
    return [P(r, a, z) for r, z in prof]

CLAW_H = [1.0, 0.80, 0.93, 0.76, 0.97, 0.84, 0.99, 0.78, 0.92, 0.83]
VERT_S = [U(0.85, 1.18) for _ in range(NV)]
VERT_TW = [U(-0.35, 0.35) for _ in range(NV)]
RUNE_WIN = [0, 2, 3, 5, 7, 8, 10]                   # windows of tier one that carry a rune

def horn_pts(a, z, reach, rise, turn):
    u, t = rad(a), tan_(a)
    B = P(RC(z), a, z)
    return [B - u * 0.10 - Z * 0.03, B + u * reach * 0.30 + t * turn * 0.2, B + u * reach * 0.68 + Z * rise * 0.30 + t * turn * 0.7,
            B + u * reach + Z * rise + t * turn]

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.2), 'root')
bone('seg1', (0, 0, Z_BASE), (0, 0, Z_BASE + 0.2), 'root')
bone('seg2', (0, 0, Z_T1), (0, 0, Z_T1 + 0.2), 'seg1')
bone('seg3', (0, 0, Z_T2), (0, 0, Z_T2 + 0.2), 'seg2')
bone('seg4', (0, 0, Z_CR), (0, 0, Z_CR + 0.2), 'seg3')
for n, z, par in (('st1', Z_BASE, 'seg1'), ('gl1', Z_BASE, 'seg1'), ('rune', Z_BASE, 'seg1'), ('cage1', 0.64, 'seg1'), ('arch', 1.0, 'seg1'),
                  ('st2', Z_T1, 'seg2'), ('gl2', Z_T1, 'seg2'), ('cage2', Z_T1, 'seg2'), ('band1', Z_T1, 'seg2'), ('spear', 1.5, 'seg2'),
                  ('dband', 2.4, 'seg2'), ('spear2', 2.5, 'seg2'),
                  ('st3', Z_T2, 'seg3'), ('gl3', Z_T2, 'seg3'), ('lat', Z_T2, 'seg3'),
                  ('crown', Z_CR, 'seg4'), ('heart', 3.30, 'seg4')):
    bone(n, (0, 0, z), (0, 0, z + 0.15), par)
bone('claw', (0, 0, 0.55), (0, 0, 0.70), 'root')
for n, a, z, reach, rise, r in HORNS:
    h = P(RC(z) - 0.12, a, z)
    bone(n, h, h + (rad(a) + Z * 0.3).normalized() * 0.15, 'seg4' if n[1] == 'C' else 'seg2')
for k in range(NV):
    c, d, u, w = vert_frame(k)
    bone('v%d' % k, c - u * 0.10, c - u * 0.10 + w * 0.12, 'seg2')
for j in range(NRIB):
    c, d, u, w = vert_frame(2 * j + 1)
    bone('rib%d' % j, c - u * 0.03, c - u * 0.03 + w * 0.12, 'v%d' % (2 * j + 1))
for i in range(NCL):
    p = claw_pts(i)
    bone('cl%d' % i, p[0], p[0] + Z * 0.15, 'seg4')
_tip = claw_pts(0)
_tipd = (_tip[-1] - _tip[-2]).normalized()
MUZZLE = _tip[-1] + _tipd * 0.008
bone('fx_muzzle', MUZZLE, MUZZLE + _tipd * 0.1, 'cl0')

# ------------------------------------------------------------------ model
def build_base(b):
    prof = [(0.02, 0.0), (0.955, 0.0), (0.955, 0.07), (0.91, 0.15), (0.88, 0.17), (0.87, 0.56), (0.90, 0.59), (0.90, 0.67), (0.87, Z_BASE), (0.02, Z_BASE)]
    lathe(b, prof, 'base', lambda t, th, co: stone(co, 0.22 if co.z > Z_BASE - 0.005 else 0.0), n=12, sides=12)
    for i in range(12):
        a = i * 30 * D
        u, t = rad(a), tan_(a)
        loft(b, [rect(a, 0.80, r, w, z) for r, w, z in ((1.0, 0.105, 0.0), (1.0, 0.105, 0.10), (0.965, 0.095, 0.16), (0.955, 0.095, 0.60),
                                                         (0.975, 0.105, 0.62), (0.975, 0.105, 0.73), (0.94, 0.085, 0.77))],
             'base', lambda k, j, co: stone(co, 0.10 + 0.04 * k), caps=(False, True))
        loft(b, [rect(a, 0.90, 0.99, 0.112, 0.625), rect(a, 0.90, 0.99, 0.112, 0.70)], 'base', lambda k, j, co: mix(IRON_D, IRON, 0.3 + 0.5 * k),
             mat=IRONM, caps=(False, False))
        c = u * 0.962
        b.tube([c + Z * z for z in (0.21, 0.24, 0.29, 0.44, 0.50, 0.53)], [(0.040, 0.024), (0.046, 0.028), (0.026, 0.02), (0.024, 0.02), (0.040, 0.028), (0.034, 0.022)],
               'base', bone_col(0.1), n=6, up=u, mat=BONEM, capk=0.6)                              # the bone set into the buttress

def build_claws(b):
    for i in range(12):
        a = (15 + 30 * i) * D
        s = 1.0 + 0.35 * (i % 3 == 1) + U(-0.1, 0.1)
        thorn(b, [P(0.84, a, 0.66), P(0.90, a, 0.70 + 0.10 * s), P(0.93, a, 0.70 + 0.22 * s), P(0.90, a + U(-3, 3) * D, 0.70 + 0.36 * s)], 0.050 * s, 'claw', n=6, k=5)

def build_tier1(b):
    for i in range(NB):
        longbone(b, t1_path(i), 0.066, 'cage1', n=8, k0=1.05)
        a0, a1 = bone_a(i), bone_a(i + 1)
        am, e, f = (a0 + a1) / 2, 5.5 * D, 10 * D
        shape = [(a0 + e, 0.72), (a0 + e, 1.02), (a0 + f, 1.20), (am, 1.33), (a1 - f, 1.20), (a1 - e, 1.02), (a1 - e, 0.72)]
        b.tube([P(RC(z) - 0.035, a, z) for a, z in shape], [(0.032, 0.026)] * len(shape), 'arch', bone_col(0.15), n=5, up=rad(am), mat=BONEM, capk=0.3)
        b.tube([P(RC(z) - 0.035, am, z) for z in (1.33, 1.40)], [0.018] * 2, 'arch', bone_col(0.2), n=4, up=rad(am), mat=BONEM, capk=0.3)
    for i in (1, 4, 6, 9, 11):
        p = t1_path(i)
        wrap(b, p(0.42), Z, 0.060, 'cage1')
    lathe(b, [(RC(Z_T1) - 0.03, 1.355), (RC(Z_T1) + 0.082, 1.355), (RC(Z_T1) + 0.082, 1.455), (RC(Z_T1) - 0.03, 1.455)], 'band1',
          lambda t, th, co: mix(IRON_D, IRON, 0.35 + 0.5 * ss(1.36, 1.45, co.z)), n=24, mat=IRONM)
    for i in range(12):                                                                            # studs on the band
        a = (15 + 30 * i) * D
        spike(b, P(RC(Z_T1) + 0.075, a, 1.405), P(RC(Z_T1) + 0.135, a, 1.405), 0.028, 'band1', IRON_D, IRON, IRONM)
    for i in range(6):                                                                             # spearheads standing on the band
        a = 60 * i * D
        s = 1.0 + U(-0.12, 0.15)
        b.blob(P(0.765, a, 1.30), Z * 0.07, 0.058, 0.05, 'spear', bone_col(0.1), up=rad(a), n=7, k=5, mat=BONEM)
        thorn(b, [P(0.775, a, 1.33), P(0.80, a, 1.33 + 0.14 * s), P(0.775, a, 1.33 + 0.30 * s), P(0.715, a, 1.33 + 0.46 * s)], 0.058, 'spear', n=7, k=6, belly=0.25)

def build_tier2(b):
    for i in range(NB):
        longbone(b, t2_path(i), 0.052, 'cage2', n=7, k1=0.9)
    for i in (0, 3, 5, 8, 10):
        p = t2_path(i)
        t = (0.18, 0.30, 0.24, 0.62, 0.36)[i % 5]
        wrap(b, p(t), (p(t + 0.05) - p(t)).normalized(), 0.049, 'cage2')
    rings, m = [], 40                                                                              # the slanting iron band
    for j in range(m + 1):
        a = SEAM + 2 * pi * j / m
        z = 2.26 + 0.30 * j / m
        r = RC(z) + 0.035
        rings.append([P(r, a, z - 0.045), P(r + 0.03, a, z - 0.045), P(r + 0.03, a, z + 0.045), P(r, a, z + 0.045)])
    loft(b, rings, 'dband', lambda k, j, co: mix(IRON_D, IRON, 0.35 + 0.25 * (j in (2, 3))), mat=IRONM)
    for j in range(2, m, 4):
        a = SEAM + 2 * pi * j / m
        z = 2.26 + 0.30 * j / m
        spike(b, P(RC(z) + 0.06, a, z), P(RC(z) + 0.125, a, z), 0.026, 'dband', IRON_D, IRON, IRONM)
    for i in range(4):                                                                             # spearheads at the waist
        a = (40 + 90 * i) * D
        z0 = band_z(a) - 0.02
        b.blob(P(RC(z0) + 0.075, a, z0), Z * 0.06, 0.05, 0.045, 'spear2', bone_col(0.1), up=rad(a), n=7, k=5, mat=BONEM)
        thorn(b, [P(RC(z0) + 0.08, a, z0), P(RC(z0) + 0.10, a, z0 + 0.13), P(RC(z0) + 0.085, a, z0 + 0.27), P(RC(z0) + 0.05, a, z0 + 0.42)], 0.050, 'spear2', n=7, k=6, belly=0.25)

def build_spine(b):
    for k in range(NV):
        c, d, u, w = vert_frame(k)
        s, nm = VERT_S[k], 'v%d' % k
        d2 = (d + w * VERT_TW[k]).normalized()
        b.blob(c, d2 * 0.105 * s, 0.092 * s, 0.078 * s, nm, bone_col(0.05), up=u, n=8, k=5, mat=BONEM)   # the body
        for sg in (1, -1):                                                                         # stubby transverse processes
            ln = 0.085 * s * (1.0 if sg > 0 else 0.8)
            thorn(b, [c + w * sg * 0.05, c + w * sg * (0.05 + ln * 0.55) + u * 0.02, c + w * sg * (0.05 + ln) + u * 0.012 + d * VERT_TW[k] * 0.05],
                  0.044 * s, nm, col=bone_col(0.1), n=5, k=3, up=u)
    for j in range(NRIB):
        k = 2 * j + 1
        c, d, u, w = vert_frame(k)
        a0, z0 = spiral((k + 0.5) / NV)
        z0 += 0.07
        pts = []
        for i in range(6):
            s = i / 5
            a = a0 - (26 + 4 * (j % 3)) * D * s ** 0.8
            z = z0 + (band_z(a) - 0.03 - z0) * s
            pts.append(P(RC(z) + 0.055 + 0.045 * sin(pi * s) * (1 - 0.4 * s), a, z))
        rr = [0.050, 0.047, 0.042, 0.035, 0.026, 0.010]
        b.tube(pts, [(r * 1.15, r * 0.85) for r in rr], 'rib%d' % j, bone_col(0.05), n=6, k=8, up=u, mat=BONEM, capk=1.2)

def build_lattice(b):
    z0, z1 = Z_T2 - 0.02, Z_CR + 0.03
    for i in range(NB):
        a = bone_a(i) + 35 * D
        for sg in (1, -1):
            pts = [P(RC(z) + 0.01 * sg, a + sg * 30 * D * t, z) for t, z in ((0, z0), (0.5, (z0 + z1) / 2), (1, z1))]
            b.tube(pts, [0.036, 0.028, 0.036], 'lat', bone_col(0.12), n=5, up=rad(a + sg * 15 * D), mat=BONEM, capk=0.4)
    lathe(b, [(RC(Z_T2) - 0.03, Z_T2 - 0.045), (RC(Z_T2) + 0.055, Z_T2 - 0.045), (RC(Z_T2) + 0.055, Z_T2 + 0.03), (RC(Z_T2) - 0.03, Z_T2 + 0.03)], 'lat',
          lambda t, th, co: mix(IRON_D, IRON, 0.4), n=20, mat=IRONM)

def build_crown(b):
    icol = lambda t, th, co: mix(IRON_D, IRON, 0.30 + 0.55 * ss(Z_CR, 3.6, co.z))
    lathe(b, [(0.45, Z_CR), (0.675, Z_CR), (0.69, 3.14), (0.69, 3.26), (0.675, 3.30), (0.45, 3.30)], 'crown', icol, n=10, sides=10, a0=18 * D, mat=IRONM)
    lathe(b, [(0.565, 3.29), (0.625, 3.29), (0.625, 3.52), (0.565, 3.52)], 'crown',
          lambda t, th, co: mix(CLOTH_D, mix(CLOTH, P_M, 0.3), (0.25 + 0.5 * ss(0.59, 0.57, hypot(co.x, co.y))) * (0.6 + 0.4 * sin(10 * th) ** 2)), n=20)
    lathe(b, [(0.55, 3.51), (0.655, 3.51), (0.655, 3.575), (0.55, 3.575)], 'crown', icol, n=20, mat=IRONM)
    for i in range(NCL):                                                                           # bat-wing points on the rim
        a = (18 + 36 * i) * D
        u, t = rad(a), tan_(a)
        c = u * 0.635 + Z * 3.57
        spike(b, c, c + Z * 0.15 + u * 0.01, 0.034, 'crown', IRON_D, IRON, IRONM)
        for sg in (1, -1):
            spike(b, c + t * sg * 0.05, c + t * sg * 0.15 + Z * 0.085, 0.030, 'crown', IRON_D, IRON, IRONM)
        spike(b, P(0.685, a, 3.20), P(0.745, a, 3.20), 0.030, 'crown', IRON_D, IRON, IRONM)        # studs on the band
    for i in range(NCL):
        nm, pts, a = 'cl%d' % i, claw_pts(i), 2 * pi * i / NCL
        r = 0.078 * (0.9 + 0.2 * CLAW_H[i])
        def col(t, th, co, a=a):
            c = horn_col(t * 0.8 + 0.2, th, co)
            return mix(c, mix(P_M, BONE_D, 0.5), 0.45 * ss(0.3, -0.6, sin(th)) * ss(0.1, 0.5, t))   # the inner side is lit by the cup
        mod = lambda t, th: 1 + 0.30 * exp(-((t - 0.05) / 0.045) ** 2) + 0.28 * exp(-((t - 0.30) / 0.04) ** 2) - 0.10 * exp(-((t - 0.17) / 0.06) ** 2)
        m = 10
        rr = [(r * ((1 - k / (m - 1)) ** 0.8) + 0.004) for k in range(m)]
        b.tube(cr(pts, m), [(x, x * 0.9) for x in rr], nm, col, n=8, up=rad(a), mat=BONEM, capk=1.2, mod=mod)
        if i % 3 == 1:
            wrap(b, pts[1] + Z * 0.10, Z, r * 0.86, nm)

def build_horns(b):
    for n, a, z, reach, rise, r in HORNS:
        s = 1 + U(-0.12, 0.12)
        pts = horn_pts(a, z, reach * s, rise * s, U(-0.08, 0.08))
        thorn(b, pts, r, n, n=7, k=8, up=Z, belly=0.12)
        d = (pts[1] - pts[0]).normalized()
        b.blob(pts[0] + d * 0.11, d * 0.045, r * 1.25, r * 1.25, n, bone_col(0.15), up=Z, n=7, k=4, mat=BONEM)   # the socket knuckle
        if n[1] != 'A':
            wrap(b, pts[0] + d * 0.20, d, r * 0.98, n, w=0.03)

P_BK = L(0.13, 0.01, 0.015)

def glow_col(t, th, co):
    """Dark behind the bones, deepening to orange-red in the middle of each gap."""
    z, r = co.z, hypot(co.x, co.y)
    if z > 3.355:                                                             # the cup's floor
        return mix(mix(P_L, P_M, ss(0.0, 0.34, r)), P_BK, ss(0.26, 0.50, r))
    if z < Z_T1 + 0.01:                                                       # windows between the bones of tier one
        w = ss(-0.2, 1.0, -cos(NB * th)) * ss(0.72, 0.95, z) * ss(1.36, 1.08, z)
    elif z < Z_T2:                                                            # the gaps between the leaning bones of tier two
        u = (z - Z_T1) / (Z_T2 - Z_T1)
        w = ss(-0.2, 1.0, -cos(NB * (th - (15 + 20 * u) * D))) * ss(0.0, 0.15, u) * ss(1.0, 0.8, u) * (0.55 + 0.45 * sin(pi * u * 3) ** 2)
    else:
        w = 0.25 * ss(Z_T2, 3.0, z)
    return mix(mix(P_BK, P_DD, 0.4), mix(P_D, P_L, w * w * 0.6), w * w)

def brick(t, th, co):
    row = int(co.z / 0.09)
    k = 0.5 + 0.5 * sin(row * 12.9898 + int((th + pi) * 5 + 0.5 * (row % 2)) * 78.233)
    return mix(ST_D, ST, 0.15 + 0.5 * k)

def core_prof(f, z0, z1, rows):
    zs = [z0 + (z1 - z0) * i / rows for i in range(rows + 1)]
    return [(0.02, z0)] + [(f(z), z) for z in zs] + [(0.02, z1)]

def build_core(b):
    for i, (z0, z1, rows) in enumerate(((Z_BASE, Z_T1, 6), (Z_T1, Z_T2, 8), (Z_T2, 3.36, 3))):
        lathe(b, core_prof(RS, z0, z1 - (0.03 if i == 2 else 0.0), 2 + i), 'st%d' % (i + 1), brick, n=16)
        lathe(b, core_prof(RG, z0, z1, rows), 'gl%d' % (i + 1), glow_col, n=36, a0=15 * D, mat=GLOWM)
    b.blob(V((0, 0, 3.345)), Z * 0.085, 0.30, 0.30, 'heart', lambda t, th, co: mix(P_M, P_L, ss(0.3, 1.0, t)), up=V((1, 0, 0)), n=10, k=5, mat=GLOWM)
    rng = random.Random(5)
    for i in RUNE_WIN:                                                        # rune glyphs in the windows
        a = bone_a(i) + pi / NB
        u, t = rad(a), tan_(a)
        node = lambda ix, iy: u * (RG(1.02 + 0.085 * iy) + 0.003) + t * 0.045 * ix + Z * (1.02 + 0.085 * iy)
        cur = (rng.choice((-1, 0, 1)), rng.choice((-1, 1)))
        seen = [cur]
        for _ in range(3):
            opts = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x, y) not in seen and abs(y - cur[1]) + abs(x - cur[0]) > 1]
            nxt = rng.choice(opts)
            stroke(b, node(*cur), node(*nxt), 0.024, u, 'rune', lambda k, j, co: mix(RUNE_E, RUNE_C, k))
            seen.append(nxt)
            cur = nxt

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                # nothing below the ground or outside the footprint
        return vert(V((max(-1.0, min(1.0, co.x)), max(-1.0, min(1.0, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_base(b)
    build_claws(b)
    build_core(b)
    build_tier1(b)
    build_tier2(b)
    build_spine(b)
    build_lattice(b)
    build_crown(b)
    build_horns(b)

# ------------------------------------------------------------------ clips
HORNN = [h[0] for h in HORNS]
VN = ['v%d' % k for k in range(NV)]
RIBN = ['rib%d' % j for j in range(NRIB)]
CLN = ['cl%d' % i for i in range(NCL)]
SEGN = ['seg1', 'seg2', 'seg3', 'seg4']
PARTS = ['st1', 'gl1', 'rune', 'cage1', 'arch', 'st2', 'gl2', 'cage2', 'band1', 'spear', 'dband', 'spear2', 'st3', 'gl3', 'lat', 'crown', 'heart', 'claw']
ALL = SEGN + PARTS + HORNN + VN + RIBN + CLN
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
    for n, amp, ph in (('seg1', 0.5, 0.0), ('seg2', 0.9, -0.7), ('seg3', 1.2, -1.4)):       # a slow circling sway, tier after tier
        fk[n] = (axis_rot(amp * D, (cos(w + ph), sin(w + ph), 0)), (0, 0, 0))
    for i, n in enumerate(CLN):                                                             # the claws weave like fingers
        a = 2 * pi * i / NCL
        fk[n] = (axis_rot(4.5 * D * sin(w + 3 * a) + 2.0 * D * sin(2 * w + a), tan_(a)) @ axis_rot(2.5 * D * sin(w + 2 * a + 1.0), rad(a)), (0, 0, 0))
    for i, (n, a, z, reach, rise, r) in enumerate(HORNS):
        fk[n] = (axis_rot(-3.5 * D * sin(w + 0.8 * i), tan_(a)), (0, 0, 0))
    for k, n in enumerate(VN):                                                              # a ripple runs along the chain
        c, d, u, wv = vert_frame(k)
        ph = w - 2 * pi * k / NV * 2
        fk[n] = (axis_rot(4 * D * sin(ph), d), tuple(u * 0.012 * sin(ph)))
    for j, n in enumerate(RIBN):                                                            # ribs breathe
        c, d, u, wv = vert_frame(2 * j + 1)
        fk[n] = (axis_rot(-3.0 * D * (0.5 + 0.5 * sin(w - 0.5)), d), (0, 0, 0))
    for i, n in enumerate(('gl1', 'gl2', 'gl3')):                                           # the core swells
        s = 1 + 0.035 * sin(2 * w - 0.9 * i)
        sc[n] = (s, 1.0, s)
    sc['rune'] = sc['gl1']
    fk['heart'] = (I4, (0, 0, 0.035 * sin(w + 0.6)))
    sc['heart'] = uni(1 + 0.12 * sin(w + 0.6))
    return fk, planted, sc

CONSTRUCT = 72
SEG_OF = {n: BONES[n][2] for n in PARTS + HORNN + VN + CLN}

def grow(f, t0, dur, lo=0.02, over=1.08):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    s1 = curve([(3, 0.01, 's'), (18, 1.0, 's')], f)
    s2 = curve([(16, 0.01, 's'), (34, 1.0, 's')], f)
    s3 = curve([(32, 0.01, 's'), (44, 1.0, 's')], f)
    drop = {'root': 0.0, 'seg1': 0.0}
    drop['seg2'] = -(1 - s1) * (Z_T1 - Z_BASE)                # each tier carries what stands on it
    drop['seg3'] = drop['seg2'] - (1 - s2) * (Z_T2 - Z_T1)
    drop['seg4'] = drop['seg3'] - (1 - s3) * (Z_CR - Z_T2)
    fk['seg2'] = (I4, (0, 0, drop['seg2']))
    fk['seg3'] = (I4, (0, 0, drop['seg3'] - drop['seg2']))
    fk['seg4'] = (I4, (0, 0, drop['seg4'] - drop['seg3']))
    lit = curve([(59, 0.88, 's'), (67, 1.04, 'o'), (71, 1.0, 's')], f)   # the glowing shell swells out through the brick core
    for i, s in enumerate((s1, s2, s3)):
        sc['st%d' % (i + 1)] = (1.0, s, 1.0)
        sc['gl%d' % (i + 1)] = (lit, s * (min(lit, 1.0) if i == 2 else 1.0), lit)   # the cup's floor stays under the brick top until it lights
    rl = curve([(64, 0.88, 's'), (70, 1.0, 's')], f)
    sc['rune'] = (rl, s1, rl)
    sc['cage1'] = (1.0, s1, 1.0)
    sc['cage2'] = (1.0, s2, 1.0)
    sc['lat'] = (1.0, s3, 1.0)

    def pop(n, t0, dur, lo=0.02, over=1.08, rot=None):
        """Hidden as a speck inside the plinth until t0, then grows in place (rot(u): pose for u = 1 folded .. 0 open)."""
        if f < t0:
            h = BONES[n][0]
            fk[n] = (I4, (-h.x * 0.5, -h.y * 0.5, 0.35 - h.z - drop[SEG_OF.get(n, 'root')]))
            sc[n] = OFF
            return
        sc[n] = uni(grow(f, t0, dur, lo, over))
        if rot:
            fk[n] = (rot(curve([(t0, 1.0, 's'), (t0 + dur * 0.8, -0.06, 'o'), (t0 + dur, 0.0, 's')], f)), (0, 0, 0))
    pop('claw', 4, 9, 0.5)
    pop('arch', 14, 8, 0.6, 1.0)
    pop('band1', 18, 7, 0.6, 1.04)
    pop('spear', 22, 8, 0.05, 1.15)
    pop('dband', 36, 8, 0.6, 1.04)
    pop('spear2', 42, 8, 0.05, 1.15)
    pop('crown', 43, 8, 0.6, 1.05)
    pop('heart', 63, 7, 0.05, 1.2)
    t0s = {'A': 23, 'B': 37, 'C': 47}
    for i, (n, a, z, reach, rise, r) in enumerate(HORNS):
        pop(n, t0s[n[1]] + 1.2 * int(n[2:]), 10, 0.05, 1.1, rot=lambda u, a=a: axis_rot(-70 * D * u, tan_(a)))
    for k, n in enumerate(VN):
        pop(n, 27 + 1.0 * k, 5, 0.05, 1.22)
    for j, n in enumerate(RIBN):                              # a rib rides on its vertebra and unfolds from it
        t0 = 37 + 1.4 * j
        c, d, u, wv = vert_frame(2 * j + 1)
        if f < t0:
            sc[n] = OFF
        else:
            sc[n] = uni(grow(f, t0, 9, 0.03, 1.05))
            fk[n] = (axis_rot(55 * D * curve([(t0, 1.0, 's'), (t0 + 7, -0.06, 'o'), (t0 + 9, 0.0, 's')], f), d), (0, 0, 0))
    for i, n in enumerate(CLN):
        a = 2 * pi * i / NCL
        pop(n, 50 + 0.9 * ((i * 3) % NCL), 10, 0.05, 1.06, rot=lambda u, a=a: axis_rot(-60 * D * u, tan_(a)))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the spiral makes the flanks differ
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

NOTE = ('Bone is aged yellowed ivory with brown shading in the hollows and at the joints, never white. The stone plinth is near-black charcoal with only slightly '
        'lighter grey edges and must stay as dark as rendered; iron bands are dark grey. The red glow between the bones and in the cup on top stays exactly as '
        'rendered: keep its shapes and colours and paint nothing over it. Keep every bone, vertebra, rib, horn, claw, band and block exactly where the render '
        'shows it; add no parts, no skulls, no ground.')
UNIT = dict(
    slug='bone_turret',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/bone_turret_idle.png',
    describe='a gothic undead bone turret: a tall narrow waisted tower made of a cage of yellowed long bones with knobby joints around a glowing red core, standing on a round stepped plinth of near-black charcoal stone with twelve buttress blocks, each with a small bone set into it; pointed bone arches over glowing red windows with runes at the bottom, a dark iron band with studs, a spiral chain of vertebrae with curved ribs wrapped round the middle, a slanting studded iron band, a fine bone lattice under a dark iron crown ring, big curved bone horns jutting outward in three rings, and a crown of ten tall curved bone claws around a glowing red cup',
    paint_style='hand-painted dark gothic fantasy look: aged yellowed ivory bone with brown shading, fine cracks, pores and darker stained joints, lighter worn ridges and pale horn tips; near-black charcoal stone blocks with clear mortar joints and chipped lighter grey edges; dark grey forged iron bands with rivets; a few dark crimson cloth bindings. Strong contrast, matte surfaces, nothing shiny, no white bone, no bright greys.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
