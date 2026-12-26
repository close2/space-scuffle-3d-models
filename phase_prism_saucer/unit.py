"""Phase Transporter (phase_prism_saucer, Cosmic Enclave). Run: ../kit/unit.sh phase_prism_saucer nopaint stills clip=Walk clip=Attack

A levitating crystalline dropship: a long silver hull with purple trim, a huge faceted violet crystal in a cradle
amidships, a shield-shaped nose plate with a diamond gem, a fan of pointed fin plates over the stern, a barrel-shaped
lift turbine on a swept arm on each side (vertical axis: intake fan on top, dark exhaust skirt below), a small
nacelle and gun barrels beside and under the nose, dark pods under the belly, and four diamond shards floating in a
ring around it. It flies (no legs, FK only) and has no weapon: the Attack clip shows Phasing Mode, the ship
anchoring low while the shards drop outward and the crystal feeds them a psionic power field."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
from math import hypot, degrees

SILVER = L(0.80, 0.83, 0.88); SILVER_L = L(0.95, 0.96, 1.0); SILVER_D = L(0.56, 0.61, 0.70)
PURPLE = L(0.42, 0.19, 0.68); PURPLE_D = L(0.27, 0.12, 0.45); PURPLE_L = L(0.58, 0.36, 0.84)
GUNM = L(0.30, 0.31, 0.37); DARK = L(0.12, 0.12, 0.16)
VIOLET = L(0.66, 0.30, 0.96); VCORE = L(0.92, 0.74, 1.0)
CRY = [L(0.16, 0.03, 0.40), L(0.27, 0.06, 0.58), L(0.40, 0.12, 0.74), L(0.55, 0.26, 0.86)]
GEMV = L(0.48, 0.19, 0.82); GEMC = L(0.78, 0.60, 0.97)   # set gems: dimmer than the jets, to sit beside the paint
HULL, JOINT, GLOW, CORE, CRY0 = range(5)
MATS = [dict(name='Hull', rough=0.32, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25)] + \
       [dict(name='Crystal%d' % i, color=c, emit=0.06 + 0.05 * i, rough=0.5, coat=0.08) for i, c in enumerate(CRY)] + \
       [dict(name='Gem', color=GEMV, emit=0.35, rough=0.25), dict(name='GemCore', color=GEMC, emit=0.45, rough=0.25)]
GEM, GEMCORE = 8, 9
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.75           # height of the hull's deck line: the lowest parts hover about 1.2 above the ground

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone=None, R=None):
    """A faceted diamond crystal lying on a surface: purple setting, glowing stone and bright core."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.25 * wd

    def pyr(k, top, color, mat, bn):
        w = wd * k
        sag = 0.5 * w * w / R if R else 0.004
        m = c - nrm * sag
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, sag + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    pyr(1.30, h * 0.35, lambda t, th_, co: mix(PURPLE, PURPLE_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL, frame_bone or bone_)
    pyr(1.0, h * 0.8, GEMV, GEM, bone_)
    pyr(0.5, h * 1.0, GEMC, GEMCORE, bone_)

def facets(b, polys, bone_, matf):
    """Flat facets, each with its own vertices so the smooth shading of the kit cannot round them off.
    polys: lists of points; matf(i, centre) -> material index (constant-colour materials: never painted)."""
    b.charts.append([0.3, 0.3, []])
    for i, poly in enumerate(polys):
        c = sum((V(p) for p in poly), V((0, 0, 0))) / len(poly)
        m = matf(i, c)
        vs = [b.vert(V(p), MATS[m]['color'], bone_, 0.5) for p in poly]
        uv = [(0.05 + 0.2 * (j % 2), 0.05 + 0.2 * (j // 2 % 2)) for j in range(len(poly))]
        b.face(vs, uv, m, uv)

def plate(b, base, tip, n, widths, thick, bone_, color, lift=0.0, k=9, e=2.6, nseg=20, **kw):
    """A pointed flat plate from base to tip, flat side facing n; widths = half widths at start, middle, end."""
    base, tip, n = V(base), V(tip), V(n).normalized()
    mid = base.lerp(tip, 0.45) + n * lift
    b.tube([base, mid, tip], [(widths[0], thick), (widths[1], thick), (widths[2], thick * 0.5)], bone_, color,
           up=n, k=k, e=e, n=nseg, capk=0.4, **kw)
    return mid

def silver_plate(t, th, co):
    """Silver plate with a purple border and a pale ridge down the middle."""
    edge = ss(0.56, 0.70, abs(cos(th)))
    c = mix(SILVER, SILVER_L, ss(0.35, 0.0, abs(cos(th))) * 0.7)
    c = mix(c, SILVER_D, 0.5 * (sin(th) < -0.2))
    c = mix(c, PURPLE, edge)
    return mix(c, PURPLE_D, max(ss(0.08, 0.0, t), ss(0.93, 1.0, t)))

# ------------------------------------------------------------------ hull
def hz(x):
    """Height of the hull's centre line."""
    return ZC - 0.06 - 0.10 * ss(0.6, 1.6, x)

def hull_col(t, th, co):
    zr = co.z - hz(co.x)
    line = min(abs(co.x - k) for k in (-0.75, -0.2, 0.4, 0.95)) < 0.014
    top = mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(co.x * 5.0 + 1.0))
    top = mix(top, SILVER_D, 0.6 * line)
    low = mix(GUNM, DARK, 0.35 + 0.3 * (sin(co.x * 11.0) > 0.2))
    c = mix(low, top, ss(0.0, 0.03, zr))
    c = mix(c, PURPLE, ss(0.055, 0.035, abs(zr - 0.0)))
    return mix(c, mix(GUNM, DARK, 0.5), ss(-0.98, -1.08, co.x))

def shield_col(t, th, co):
    ay = abs(co.y)
    edge = max(ss(0.76, 0.86, abs(cos(th))), ss(0.06, 0.03, t), ss(0.88, 0.93, t))
    c = mix(SILVER, SILVER_L, ss(0.30, 0.0, ay) * 0.8)
    c = mix(c, PURPLE_L, 0.5 * ss(0.03, 0.0, abs(co.x - 0.66 - 0.5 * ay)))   # panel seam
    c = mix(c, PURPLE, edge)
    return mix(c, mix(PURPLE_D, GUNM, 0.5), ss(-0.1, -0.5, sin(th)))

C0 = V((-0.05, 0, ZC + 0.20))     # centre of the big crystal's girdle
CTOP = C0 + Z * 0.54              # centre of its table facet

def ell(ax, ay, z, n, ph=0.0):
    return [C0 + V((ax * cos(2 * pi * (j + ph) / n), ay * sin(2 * pi * (j + ph) / n), z)) for j in range(n)]

def build_crystal(b):
    """A cut gem: a long table facet on top, two staggered bands of triangles down to the girdle in the cradle."""
    bone('crystal', C0 - Z * 0.15, C0 + Z * 0.30, 'hull')
    n = 10
    table = ell(0.46, 0.20, 0.54, n)
    mid = ell(0.74, 0.39, 0.36, n, 0.5)
    gird = ell(0.90, 0.51, 0.0, n)
    polys = [table]
    for j in range(n):
        j1 = (j + 1) % n
        polys += [[table[j], mid[j], table[j1]], [mid[j], mid[j1], table[j1]]]
        polys += [[mid[j], gird[j1], mid[j1]], [gird[j], gird[j1], mid[j]]]
    sun = V((0.35, -0.5, 0.8)).normalized()

    def matf(i, c):
        if i == 0:
            return CRY0 + 3
        nrm = V(((c.x - C0.x) / 0.90, c.y / 0.51, (c.z - C0.z) / 0.40)).normalized()
        return CRY0 + max(0, min(3, int(1.5 + 2.2 * nrm.dot(sun) + 0.9 * sin(i * 2.4))))
    facets(b, polys, 'crystal', matf)
    # cradle: a purple rim round the girdle
    m = 44
    ring = [C0 + V((0.95 * cos(2 * pi * j / m), 0.56 * sin(2 * pi * j / m), 0.0)) for j in range(m + 1)]
    b.tube(ring, [(0.075, 0.07)] * (m + 1), 'hull',
           lambda t, th, co: mix(PURPLE, PURPLE_L if sin(th) > 0 else PURPLE_D, ss(0.2, 0.9, abs(sin(th)))),
           up=Z, n=10, caps=(False, False))

def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    xs = [-1.18, -0.85, -0.2, 0.5, 1.0, 1.4, 1.6]
    rr = [(0.26, 0.13), (0.50, 0.22), (0.62, 0.26), (0.60, 0.25), (0.48, 0.20), (0.27, 0.12), (0.07, 0.05)]
    b.tube([(x, 0, hz(x)) for x in xs], rr, 'hull', hull_col, up=Z, k=16, e=2.6, n=28, capk=0.5)
    # nose shield
    sx = [0.40, 0.68, 1.0, 1.3, 1.55, 1.70]
    sz = [0.25, 0.22, 0.15, 0.05, -0.06, -0.14]
    sw = [0.30, 0.56, 0.53, 0.41, 0.23, 0.03]
    b.tube([(x, 0, ZC + z) for x, z in zip(sx, sz)], [(w, 0.07 if w > 0.1 else 0.03) for w in sw], 'hull', shield_col,
           up=Z, k=14, e=2.3, n=40, bend=-0.16, capk=0.4)
    gem(b, (1.12, 0, ZC + 0.185), (0.34, 0, 1), X, 0.23, 0.135, 'hull')
    # scroll bosses on the flanks of the shield
    for s in (1, -1):
        b.side = s
        b.blob((1.32, 0.27, ZC + 0.02), X * 0.07, 0.05, 0.03, 'hull', PURPLE_L, up=(0, 0.5, 1), n=8, k=6)
        b.blob((0.52, 0.50, ZC + 0.13), X * 0.06, 0.05, 0.03, 'hull', PURPLE_L, up=(0, 0.5, 1), n=8, k=6)
    b.side = 1
    build_crystal(b)
    # crest plate over the stern, in the middle
    bone('crest', (-0.90, 0, ZC + 0.30), (-1.3, 0, ZC + 0.6), 'hull')
    m = plate(b, (-0.84, 0, ZC + 0.24), (-1.50, 0, ZC + 0.84), (0.5, 0, 1), (0.12, 0.27, 0.02), 0.04, 'crest', silver_plate, lift=0.06)
    gem(b, m + V((0.02, 0, 0.045)), (0.5, 0, 1), (-1, 0, 0.8), 0.15, 0.085, 'crest')
    # belly: the phasing emitter in the middle
    bone('lens', (-0.1, 0, ZC - 0.46), (-0.1, 0, ZC - 0.58), 'hull')
    b.tube([(-0.1, 0, ZC - 0.24), (-0.1, 0, ZC - 0.40), (-0.1, 0, ZC - 0.50), (-0.1, 0, ZC - 0.53)], [0.36, 0.34, 0.30, 0.24], 'hull',
           lambda t, th, co: mix(mix(GUNM, DARK, 0.3 + 0.5 * (sin(th * 10) > 0.3)), PURPLE_D, ss(0.55, 0.62, t) * ss(0.85, 0.78, t)),
           up=X, n=40, mat=JOINT, capk=0.0)
    b.blob((-0.1, 0, ZC - 0.53), Z * 0.035, 0.17, 0.17, 'lens', VIOLET, up=X, n=16, k=6, mat=GLOW)
    b.blob((-0.1, 0, ZC - 0.55), Z * 0.03, 0.09, 0.09, 'lens', VCORE, up=X, n=12, k=6, mat=CORE)

# ------------------------------------------------------------------ one side
POD = V((-0.30, 1.45, ZC - 0.02))
FINS = [((-0.84, 0.30, ZC + 0.30), (-1, 0.30, 0.46), 1.00, (0.25, 0.25, 1)),
        ((-0.80, 0.46, ZC + 0.20), (-1, 0.66, 0.22), 1.00, (0.2, 0.55, 1)),
        ((-0.70, 0.58, ZC + 0.10), (-0.9, 1.0, 0.02), 0.86, (0.1, 0.5, 1))]
NBLADES = 12
JET_OUT, FLAME_OUT = 0.22, 0.27   # how far the lift jets and stern flames are drawn in at rest

def build_pod(b, s, sfx):
    """Lift turbine: barrel with purple bands and four gems, intake fan and spinner on top, dark skirt and jet."""
    pod, fan, jet = 'pod' + sfx, 'fan' + sfx, 'jet' + sfx
    bone(pod, POD + Z * 0.05, POD - Z * 0.30, 'hull', s)
    bone(fan, POD + Z * 0.27, POD + Z * 0.45, pod, s)
    bone(jet, POD - Z * (0.47 - JET_OUT), POD - Z * (0.72 - JET_OUT), pod, s)

    def pod_col(t, th, co):
        c = mix(SILVER, SILVER_L, 0.5 + 0.5 * cos(4 * th))
        c = mix(c, SILVER_D, 0.5 * ss(0.03, 0.0, abs(t - 0.5)))
        c = mix(c, PURPLE, max(ss(0.27, 0.22, t), ss(0.78, 0.83, t)))
        return mix(c, PURPLE_D, ss(0.95, 1.0, t))
    zs = [0.36, 0.31, 0.14, -0.10, -0.30]
    b.tube([POD + Z * z for z in zs], [0.275, 0.30, 0.34, 0.335, 0.27], pod, pod_col, up=X, k=14, n=28, caps=(False, False))
    b.tube([POD + Z * 0.36, POD + Z * 0.365, POD + Z * 0.30], [0.275, 0.25, 0.24], pod, PURPLE, up=X, n=28, caps=(False, False))
    b.tube([POD + Z * 0.30, POD + Z * 0.275], [0.24, 0.03], fan,
           lambda t, th, co: mix(DARK, mix(GUNM, SILVER_D, 0.5), 0.5 + 0.5 * sin(NBLADES * th)), up=X, n=48, mat=JOINT, capk=0.0)
    b.tube([POD + Z * 0.27, POD + Z * 0.33, POD + Z * 0.44], [0.085, 0.07, 0.008], fan, GUNM, up=X, n=12, mat=JOINT, capk=0.3)
    for j in range(4):
        a = radians(45 + 90 * j)
        u = V((cos(a), sin(a), 0))
        gem(b, POD + u * 0.332 + Z * 0.0, u, Z, 0.22, 0.13, pod)
    b.tube([POD - Z * 0.29, POD - Z * 0.33, POD - Z * 0.47, POD - Z * 0.49], [0.24, 0.265, 0.255, 0.22], pod,
           lambda t, th, co: mix(GUNM, DARK, 0.3 + 0.5 * (sin(th * 14) > 0.2)), up=X, n=28, mat=JOINT, capk=0.0,
           mod=lambda t, th: 1 + 0.03 * (sin(th * 14) > 0.2))
    b.blob(POD - Z * 0.48, Z * 0.03, 0.19, 0.19, pod, VIOLET, up=X, n=16, k=6, mat=GLOW)
    # the jet's flame rests drawn up inside the skirt; the clips push it out along its bone (JET_OUT)
    J = POD + Z * JET_OUT
    b.tube([J - Z * 0.47, J - Z * 0.53, J - Z * 0.61, J - Z * 0.70], [0.14, 0.15, 0.10, 0.015], jet, VIOLET,
           up=X, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([J - Z * 0.47, J - Z * 0.52, J - Z * 0.58, J - Z * 0.64], [0.07, 0.08, 0.05, 0.01], jet, VCORE,
           up=X, n=10, k=7, mat=CORE, capk=1.0)

def build_side(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # plate leaning on the crystal's flank
    n = V((0, 0.72, 0.69))
    m = plate(b, (-0.52, 0.61, ZC + 0.27), (0.36, 0.61, ZC + 0.27), n, (0.03, 0.22, 0.03), 0.04, 'hull', silver_plate, lift=0.03)
    gem(b, m + n * 0.045, n, X, 0.19, 0.10, 'hull')
    # stern fins
    for i, (base, d, ln, up) in enumerate(FINS):
        name = 'fin.%d%s' % (i, sfx)
        base, d = V(base), V(d).normalized()
        bone(name, base, base + d * 0.4, 'crest' if i == 0 else 'hull', s)
        up = V(up)
        nrm = (up - d * up.dot(d)).normalized()
        m = plate(b, base - d * 0.12, base + d * ln, nrm, (0.09, 0.20 - 0.02 * i, 0.015), 0.04, name, silver_plate, lift=0.07)
        gem(b, m + nrm * 0.045, nrm, d, 0.17, 0.085, name)
    # swept arm and lift turbine
    b.tube([(0.02, 0.48, ZC + 0.03), (-0.17, 0.86, ZC + 0.13), (-0.29, 1.20, ZC + 0.09)], [(0.24, 0.085), (0.18, 0.075), (0.15, 0.075)],
           'hull', silver_plate, up=Z, k=10, e=2.6, n=16, capk=0.3)
    b.blob((-0.11, 0.70, ZC + 0.185), X * 0.06, 0.05, 0.02, 'hull', mix(SILVER_D, PURPLE, 0.4), up=Z, n=10, k=6)
    build_pod(b, s, sfx)
    # nose nacelle: a small turbine facing forward and outward
    N = V((0.80, 0.60, ZC - 0.25))
    d = V((0.82, 0.57, 0)).normalized()
    b.tube([N - d * 0.26, N - d * 0.10, N + d * 0.14, N + d * 0.22], [0.12, 0.185, 0.195, 0.175], 'hull',
           lambda t, th, co: mix(mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(th)), PURPLE, max(ss(0.80, 0.86, t), ss(0.12, 0.06, t))),
           k=10, n=20, caps=(True, False))
    b.tube([N + d * 0.22, N + d * 0.225, N + d * 0.17], [0.175, 0.155, 0.145], 'hull', PURPLE_D, n=20, caps=(False, False))
    b.tube([N + d * 0.17, N + d * 0.15], [0.145, 0.02], 'hull',
           lambda t, th, co: mix(DARK, mix(GUNM, SILVER_D, 0.4), 0.5 + 0.5 * sin(10 * th)), n=40, mat=JOINT, capk=0.0)
    b.tube([N + d * 0.15, N + d * 0.20, N + d * 0.28], [0.06, 0.05, 0.006], 'hull', GUNM, n=10, mat=JOINT, capk=0.3)
    b.tube([N + V((-0.05, -0.12, 0.16)), N + V((-0.02, -0.02, 0.08))], [(0.12, 0.07), (0.10, 0.06)], 'hull', mix(SILVER_D, PURPLE, 0.3), e=3, n=10)
    # guns: one beside the nacelle, one of the twin pair under the nose
    for g0, g1 in (((0.92, 0.47, ZC - 0.43), (1.74, 0.50, ZC - 0.52)), ((0.98, 0.115, ZC - 0.34), (1.72, 0.115, ZC - 0.43))):
        g0, g1 = V(g0), V(g1)
        gd = (g1 - g0).normalized()
        b.tube([g0 - gd * 0.16, g0 - gd * 0.13, g0 + gd * 0.16, g0 + gd * 0.19], [(0.05, 0.05), (0.07, 0.075), (0.07, 0.075), (0.05, 0.05)],
               'hull', mix(GUNM, SILVER_D, 0.35), e=5, n=12, mat=JOINT, capk=0.2)
        b.tube([g0 + gd * 0.17, g1], [0.032, 0.029], 'hull', GUNM, n=10, mat=JOINT)
        b.tube([g1 - gd * 0.13, g1 - gd * 0.11, g1 + gd * 0.01, g1 + gd * 0.03], [0.034, 0.047, 0.047, 0.036], 'hull',
               mix(GUNM, SILVER_D, 0.25), n=10, mat=JOINT, capk=0.1)
        b.blob(g1 + gd * 0.035, gd * 0.01, 0.022, 0.022, 'hull', DARK, n=8, k=4, mat=JOINT)
        b.tube([g0 + Z * 0.14, g0 + Z * 0.02], [(0.05, 0.05), (0.045, 0.045)], 'hull', GUNM, up=gd, e=4, n=8, mat=JOINT)
    # belly pods
    for px in (0.42, -0.66):
        b.tube([(px, 0.32, ZC - 0.20), (px, 0.32, ZC - 0.40), (px, 0.32, ZC - 0.47)], [0.17, 0.16, 0.13], 'hull',
               lambda t, th, co: mix(GUNM, DARK, 0.25 + 0.5 * ss(0.5, 0.9, t)), up=X, n=16, mat=JOINT, capk=0.15)
    # stern thruster and its flame
    T = V((-1.02, 0.25, ZC - 0.09))
    fl = 'flame' + sfx
    bone(fl, T - X * (0.22 - FLAME_OUT), T - X * (0.50 - FLAME_OUT), 'hull', s)
    b.tube([T + X * 0.05, T - X * 0.06, T - X * 0.20, T - X * 0.23], [0.13, 0.16, 0.15, 0.125], 'hull',
           lambda t, th, co: mix(mix(GUNM, SILVER_D, 0.3), DARK, ss(0.3, 0.9, t)), n=18, mat=JOINT, capk=0.0)
    b.blob(T - X * 0.21, X * 0.025, 0.115, 0.115, 'hull', VIOLET, n=14, k=6, mat=GLOW)
    F = T + X * FLAME_OUT
    b.tube([F - X * 0.20, F - X * 0.27, F - X * 0.36, F - X * 0.46], [0.085, 0.095, 0.065, 0.01], fl, VIOLET, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([F - X * 0.20, F - X * 0.25, F - X * 0.32, F - X * 0.39], [0.045, 0.05, 0.035, 0.006], fl, VCORE, n=10, k=7, mat=CORE, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ the floating shards
HALO = V((0, 0, ZC - 0.05))
HALO_R, NSH = 2.0, 4

def shard_rest(i, twist=0.0):
    """Rest position of shard i (optionally with the halo turned by `twist` radians) and its outward direction."""
    a = radians(22 + 90 * i) + twist
    u = V((cos(a), sin(a), 0))
    return HALO + u * HALO_R, u

def build_shards(b):
    bone('halo', HALO, HALO + Z * 0.3, 'root')
    for i in range(NSH):
        c, u = shard_rest(i)
        name = 'shard.%d' % i
        bone(name, c, c + Z * 0.3, 'halo')

        def col(t, th, co):
            c_ = mix(SILVER_L, mix(SILVER_D, PURPLE_L, 0.35), ss(0.0, 1.0, abs(cos(th))) * 0.8)
            c_ = mix(c_, SILVER_D, 0.45 * ss(0.45, 0.9, t))
            return mix(c_, PURPLE, 0.75 * ss(0.12, 0.0, abs(t - 0.56)) * ss(0.5, 0.2, abs(cos(th))))
        b.tube([c + Z * 0.52, c + Z * 0.06, c - Z * 0.52], [(0.004, 0.003), (0.21, 0.13), (0.004, 0.003)], name, col,
               up=u, e=1.0, n=8, capk=0.3)
        for sg in (1, -1):
            gem(b, c - Z * 0.12 + u * sg * 0.092, u * sg + Z * -0.12, Z, 0.21, 0.095, name)

def build(b):
    build_hull(b)
    for s in (1, -1):
        build_side(b, s)
    build_shards(b)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 30
HH = V((0, 0, ZC))
SIDES = ((1, '.L'), (-1, '.R'))

def about(Rh, R):
    """World rotation that turns a child by R in its parent's own tilted frame Rh."""
    return Rh @ R @ Rh.inverted()

def walk(f):
    """Forward flight: nose tilted into the motion, a slow bob and roll, the lift turbines tilted forward with
    their fans turning sixteen blade steps per loop, stern flames long and flickering, fins trembling, and the
    shard ring turning a quarter per loop (four identical shards) while the shards bob in pairs."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(1.8) * sin(w + 0.6)) @ Ry(d(6.5 + 1.3 * cos(w + 0.6)))
    bob = 0.06 * sin(w)
    fk = {'hull': (Rh, (0.03 * sin(w - 0.8), 0, bob)),
          'crest': (Ry(d(1.5) * sin(2 * w + 0.4)),)}
    scales = {'crystal': 1 + 0.03 * sin(2 * w), 'lens': 1 + 0.2 * sin(3 * w + 1.0)}
    turn = pi / 2 * f / NFRAMES
    fk['halo'] = (Rz(turn), (-0.05, 0, 0.05 * sin(w - 0.9)))
    for i in range(NSH):
        th = radians(22 + 90 * i) + turn
        fk['shard.%d' % i] = (Ry(d(7.0)), (0, 0, 0.08 * sin(w + 2 * th)))
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.7
        Rp = Ry(d(17 + 3.5 * sin(w + 0.9 + o)))
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about(Rp @ Rh, Rz(s * 2 * pi * 16 / NBLADES * f / NFRAMES)),)
        fk['jet' + sfx] = (Ry(d(10)), tuple((Rp @ Rh).to_3x3() @ V((0, 0, -JET_OUT))))
        fk['flame' + sfx] = (Ry(d(-3 + 3 * sin(2 * w + o))), tuple(Rh.to_3x3() @ V((-FLAME_OUT, 0, 0))))
        scales['jet' + sfx] = 1.25 + 0.18 * sin(4 * w + o)
        scales['flame' + sfx] = 1.9 + 0.28 * sin(4 * w + o) + 0.15 * sin(6 * w + 2 * o)
        for i in range(3):
            fk['fin.%d%s' % (i, sfx)] = (Rz(s * d(3.0 + 1.5 * i)) @ Ry(d(1.6) * sin(2 * w + 0.9 * i + o) - d(2.0)),)
    return fk, planted, scales

F_ON, F_OFF = 9, 22               # the field is fed between these pose frames

def phase_state(f):
    """Phasing Mode at pose frame f: hull rotation and offset, how far the shards are deployed (0..1, negative in
    the wind-up), the halo's twist in radians, and whether the field is on (0..1)."""
    dip = curve([(0, 0, 's'), (4, -0.30, 's'), (9, 1, 'i'), (22, 1, 's'), (26, -0.08, 's'), (ATTACK_FRAMES, 0, 's')], f)
    out = curve([(0, 0, 's'), (4, -0.22, 's'), (9, 1, 'i'), (22, 1, 's'), (27, -0.05, 's'), (ATTACK_FRAMES, 0, 's')], f)
    on = curve([(F_ON - 0.5, 0, 's'), (F_ON + 0.5, 1, 's'), (F_OFF - 0.5, 1, 's'), (F_OFF + 0.5, 0, 's')], f)
    Rh = Ry(radians(-2.5 * min(dip, 0.0) * 3 + 0.5 * on * sin(f * 2.4))) @ Rx(radians(0.7) * on * sin(f * 1.7))
    off = V((0, 0, -0.26 * dip + 0.012 * on * sin(f * 3.1)))
    twist = radians(40) * max(out, 0.0)
    return Rh, off, out, twist, on

def shard_state(i, f):
    """World position of shard i's centre at pose frame f and the offset from where the turned halo carries it."""
    _, _, out, twist, _ = phase_state(f)
    c, u = shard_rest(i, twist)
    o = u * (0.55 * out) + Z * (-1.02 * max(out, 0.0) - 0.45 * min(out, 0.0))
    return c + o, o

def attack(f):
    """Phasing Mode: the ship lifts a little while the shards draw in and up (0-4), drops and anchors low as the
    shards fly outward and down toward the ground, turning (4-9); from 9 to 22 the crystal swells and feeds a beam
    to each shard while fins and turbines are splayed and the hull trembles; then everything returns to rest."""
    d = radians
    Rh, off, out, twist, on = phase_state(f)
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    charge = c([(8, 1, 's'), (22, 1, 's')])
    spread = c([(4, -0.2, 's'), (9, 1, 'i'), (22, 1, 's'), (26, -0.06, 's')])
    spin = 2 * pi * curve([(3, 0, 's'), (27, 1, 's')], f)
    fk = {'hull': (Rh, off),
          'crest': (Ry(d(9.0) * spread),),
          'halo': (Rz(twist),)}
    scales = {'crystal': 1 + 0.16 * charge + 0.05 * on * sin(f * 2.9), 'lens': 1 + 0.6 * charge + 0.25 * on * sin(f * 2.9)}
    for i in range(NSH):
        fk['shard.%d' % i] = (Rz(spin), tuple(shard_state(i, f)[1]))
    for s, sfx in SIDES:
        fk['pod' + sfx] = (Rx(-s * d(20) * spread),)
        fk['fan' + sfx] = (about(Rx(-s * d(20) * spread) @ Rh, Rz(s * 2 * pi * 12 / NBLADES * f / ATTACK_FRAMES)),)
        Rp = Rx(-s * d(20) * spread)
        fk['jet' + sfx] = (Rz(0), tuple((Rp @ Rh).to_3x3() @ V((0, 0, -JET_OUT * max(0.0, charge)))))
        scales['jet' + sfx] = 1 + 0.5 * charge + 0.15 * on * sin(f * 3.7 + s)
        for i in range(3):
            fk['fin.%d%s' % (i, sfx)] = (Rz(-s * d(5.0 + 5.0 * i) * spread) @ Ry(d(6.0 + 2.0 * i) * spread),)
    return fk, planted, scales

def fx_trails():
    """A glow gathering over the crystal, a twisting beam from the crystal to every shard, a flare on the ground
    under each shard and a ring of light spreading over the ground: the power field. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def apex(f):
        Rh, o, _, _, _ = phase_state(f - 1)
        return HH + o + Rh.to_3x3() @ (CTOP + Z * 0.05 - HH)

    def flash(f, R=0.34, ph=0.0):
        a = 2 * pi * f / 3.0 + ph
        grow = min(1.0, max(0.10, (f - 4.5) / (on - 4.5)))
        A = apex(f)
        return A, A + Z * 0.2 * R + (X * cos(a) + Y * sin(a)) * R * grow
    out.append(dict(seg=flash, window=(5.5, off + 1.5), reach=1.0, fade=3.0, sparks=0.25, spark_size=1.1))
    out.append(dict(seg=lambda f: flash(f, 0.17, 1.3), window=(5.5, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))

    def beam(i, R, ph, flip):
        def seg(f):
            A = apex(f)
            S = shard_state(i, f - 1)[0] + Z * 0.30
            ax = (S - A).normalized()
            p = ax.cross(Z).normalized()
            q = ax.cross(p)
            a = pi * f + ph            # half a turn per frame
            o = (p * cos(a) + q * sin(a)) * R
            return (S + o * 0.6, A + o) if flip else (A + o, S + o * 0.6)
        return seg

    def flare(i, R, ph, up):
        def seg(f):
            S = shard_state(i, f - 1)[0]
            G = V((S.x, S.y, 0.03))
            a = 2 * pi * f / 1.25 + ph + i
            return G, G + V((cos(a) * R, sin(a) * R, up * R + 0.02))
        return seg
    for i in range(NSH):
        out.append(dict(seg=beam(i, 0.075, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=beam(i, 0.075, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=beam(i, 0.03, 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))
        out.append(dict(seg=flare(i, 0.30, 0.0, 0.3), window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.2, spark_size=1.5))

    def ring(f, ph=0.0, lag=0.0):
        g = min(1.0, max(0.0, (f - on - lag) / (off - on - lag)))
        R = 0.7 + 2.0 * g ** 0.7
        a = 2 * pi * f / 4.0 + ph
        u = V((cos(a), sin(a), 0))
        return u * (R - 0.30) + Z * 0.03, u * R + Z * 0.03
    for q in range(4):
        out.append(dict(seg=lambda f, q=q: ring(f, q * pi / 2), window=(on, off + 1.0), reach=1.0, fade=3.2, sparks=0))
    return out

def violet_bloom(path):
    """The kit's bloom, limited to very bright saturated violet pixels (beams, flares, lights): the stock one
    also blooms the sun's highlights on the pale silver hull."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.84) / 0.16, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.22) / 0.2, 0, 1)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 1:2] * 1.18) & (a[:, :, 0:1] > a[:, :, 1:2] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom

UNIT = dict(
    slug='phase_prism_saucer',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/phase_prism_saucer_idle.png',
    describe='a levitating alien crystalline dropship: a long silver hull with purple trim, a huge faceted violet crystal amidships, a shield-shaped nose plate, a fan of pointed fin plates over the stern, a barrel-shaped lift turbine on a swept arm on each side, small guns under the nose and four diamond crystal shards floating around it',
    paint_style='polished silver-white armour plates with fine panel lines and engraved scrolls, violet-purple trim borders, a large faceted glowing violet crystal, small glowing violet diamond gems set in purple frames, dark gunmetal belly, turbine intakes and guns.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=VIOLET, trails=fx_trails()),
)
run(UNIT, __file__)
