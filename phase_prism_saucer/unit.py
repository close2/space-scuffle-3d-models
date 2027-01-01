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
from clipkit import *
import unitkit
from math import hypot, degrees

SILVER = L(0.74, 0.78, 0.85); SILVER_L = L(0.93, 0.95, 0.99); SILVER_D = L(0.50, 0.56, 0.67)
PURPLE = L(0.46, 0.25, 0.70); PURPLE_D = L(0.28, 0.14, 0.46); PURPLE_L = L(0.63, 0.44, 0.85)
GUNM = L(0.30, 0.31, 0.37); DARK = L(0.12, 0.12, 0.16)
VIOLET = L(0.66, 0.30, 0.96); VCORE = L(0.88, 0.66, 1.0)
# the big crystal's facet tones, dark to highlight (the artwork's violet with pink-lilac lit faces)
CRY = [L(0.26, 0.08, 0.56), L(0.40, 0.13, 0.74), L(0.57, 0.22, 0.87), L(0.74, 0.38, 0.94), L(0.87, 0.62, 0.98)]
GEMV = L(0.48, 0.19, 0.82); GEMC = L(0.78, 0.60, 0.97)   # set gems: dimmer than the jets, to sit beside the paint
HULL, JOINT, GLOW, CORE, CRYSTAL, GEM, GEMCORE = range(7)
MATS = [dict(name='Hull', rough=0.32, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=0.8, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=0.9, rough=0.25),
        dict(name='Crystal', emit=0.10, rough=0.45, coat=0.10),      # vertex colours per facet; takes paint
        dict(name='Gem', color=GEMV, emit=0.35, rough=0.25), dict(name='GemCore', color=GEMC, emit=0.45, rough=0.25)]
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

def facets(b, polys, bone_, colf, centre, mat=CRYSTAL):
    """Flat facets: every polygon gets its own vertices (the kit shades smooth, so shared ones would round the
    cut off), its own atlas chart and colours from colf(i, centroid, outward normal, point)."""
    centre = V(centre)
    for i, poly in enumerate(polys):
        pts = [V(p) for p in poly]
        c = sum(pts, V((0, 0, 0))) / len(pts)
        nrm = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if nrm.dot(c - centre) < 0:
            nrm = -nrm
        u = (pts[1] - pts[0]).normalized()
        w = nrm.cross(u)
        uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(w)) for p in pts]
        u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
        uv = [(x - u0 + 0.01, y - v0 + 0.01) for x, y in uv]
        b.charts.append([max(x for x, _ in uv) + 0.01, max(y for _, y in uv) + 0.01, []])
        vs = [b.vert(p, colf(i, c, nrm, p), bone_, 0.5) for p in pts]
        b.face(vs, uv, mat, uv)
        OUTWARD.append((vs, V((nrm.x, nrm.y * b.side, nrm.z))))

OUTWARD = []   # (vertices of a facet, its outward normal): the kit's normal recalculation cannot orient lone faces
_pack = Builder.pack_atlas
def pack_atlas(self):
    """Turns every facet outward before the atlas is packed (a facet facing inward would take no paint)."""
    for vs, nrm in OUTWARD:
        f = self.bm.faces.get(vs)
        f.normal_update()
        if f.normal.dot(nrm) < 0:
            f.normal_flip()
    _pack(self)
Builder.pack_atlas = pack_atlas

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
    return ZC - 0.13 - 0.07 * ss(0.6, 1.6, x)

def hull_col(t, th, co):
    """Silver deck, a purple trim line at the waist, a shaded silver flank band, a second trim line, dark belly."""
    zr = co.z - hz(co.x)
    line = min(abs(co.x - k) for k in (-0.75, -0.2, 0.4, 0.95)) < 0.014
    top = mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(co.x * 5.0 + 1.0))
    flank = mix(SILVER, SILVER_D, ss(-0.02, -0.20, zr))
    flank = mix(flank, SILVER_D, 0.6 * line)
    low = mix(GUNM, DARK, 0.35 + 0.3 * (sin(co.x * 11.0) > 0.2))
    c = mix(flank, top, ss(0.06, 0.10, zr))
    c = mix(c, PURPLE, ss(0.065, 0.04, abs(zr - 0.03)))
    c = mix(c, PURPLE_D, ss(0.03, 0.015, abs(zr + 0.19)))
    c = mix(low, c, ss(-0.23, -0.20, zr))
    return mix(c, mix(GUNM, DARK, 0.5), ss(-1.02, -1.12, co.x))

def shield_col(t, th, co):
    ay = abs(co.y)
    edge = max(ss(0.76, 0.86, abs(cos(th))), ss(0.06, 0.03, t), ss(0.88, 0.93, t))
    c = mix(SILVER, SILVER_L, ss(0.30, 0.0, ay) * 0.8)
    c = mix(c, PURPLE_L, 0.5 * ss(0.03, 0.0, abs(co.x - 0.66 - 0.5 * ay)))   # panel seam
    c = mix(c, PURPLE, edge)
    return mix(c, mix(PURPLE_D, GUNM, 0.5), ss(-0.1, -0.5, sin(th)))

C0 = V((-0.05, 0, ZC + 0.20))     # centre of the big crystal's girdle
CH = 0.60                         # height of its table above the girdle
CTOP = C0 + Z * CH                # centre of its table facet

def ell(ax, ay, z, n, ph=0.0):
    return [C0 + V((ax * cos(2 * pi * (j + ph) / n), ay * sin(2 * pi * (j + ph) / n), z)) for j in range(n)]

def build_crystal(b):
    """A brilliant-cut gem, long along the hull: a pointed eight-sided table, eight star triangles and eight big
    kite facets round it, sixteen girdle triangles, and a girdle band sunk into the purple cradle."""
    bone('crystal', C0 - Z * 0.15, C0 + Z * 0.30, 'hull')
    n = 8
    table = ell(0.56, 0.20, CH, n)
    mid = ell(0.80, 0.385, CH * 0.60, n, 0.5)
    gird = ell(0.95, 0.54, 0.10, 2 * n)
    foot = ell(0.90, 0.50, -0.06, 2 * n)
    polys = [table]
    for j in range(n):
        j1 = (j + 1) % n
        polys.append([table[j], mid[j], table[j1]])
        polys.append([table[j], mid[j - 1], gird[2 * j], mid[j]])
        polys.append([mid[j], gird[2 * j], gird[2 * j + 1]])
        polys.append([mid[j], gird[2 * j + 1], gird[(2 * j + 2) % (2 * n)]])
    for k in range(2 * n):
        k1 = (k + 1) % (2 * n)
        polys.append([gird[k], gird[k1], foot[k1], foot[k]])
    sun = V((0.75, -0.35, 0.55)).normalized()

    def colf(i, c, nrm, p):
        h = (sin(i * 12.9898) * 43758.5453) % 1.0
        tone = 0.3 + 2.6 * max(0.0, nrm.dot(sun)) ** 1.5 + 1.6 * (h - 0.5)
        if i == 0:
            tone = 2.5
        tone += 0.9 * ((p - c).dot(V((0.5, -0.6, 0.6))))        # a gradient inside the facet, as painted
        tone = max(0.0, min(3.999, tone))
        return mix(CRY[int(tone)], CRY[int(tone) + 1], tone % 1.0)
    facets(b, polys, 'crystal', colf, C0)
    # cradle: a heavy purple frame round the girdle, dark inside
    m = 48
    ring = [C0 + V((1.00 * cos(2 * pi * j / m), 0.60 * sin(2 * pi * j / m), -0.02)) for j in range(m + 1)]
    b.tube(ring, [(0.11, 0.10)] * (m + 1), 'hull',
           lambda t, th, co: mix(mix(PURPLE, PURPLE_L, ss(0.2, 1.0, sin(th))), PURPLE_D, ss(-0.1, -0.8, sin(th))),
           up=Z, n=10, e=3.0, caps=(False, False))

def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    xs = [-1.18, -0.85, -0.2, 0.5, 1.0, 1.4, 1.6]
    rr = [(0.30, 0.17), (0.56, 0.29), (0.68, 0.34), (0.66, 0.33), (0.53, 0.27), (0.30, 0.17), (0.08, 0.06)]
    b.tube([(x, 0, hz(x)) for x in xs], rr, 'hull', hull_col, up=Z, k=16, e=2.6, n=28, capk=0.5)
    # nose shield
    sx = [0.40, 0.68, 1.0, 1.3, 1.55, 1.70]
    sz = [0.25, 0.22, 0.15, 0.05, -0.06, -0.14]
    sw = [0.32, 0.60, 0.58, 0.45, 0.25, 0.03]
    b.tube([(x, 0, ZC + z) for x, z in zip(sx, sz)], [(w, 0.09 if w > 0.1 else 0.035) for w in sw], 'hull', shield_col,
           up=Z, k=14, e=2.3, n=40, bend=-0.16, capk=0.4)
    gem(b, (1.10, 0, ZC + 0.215), (0.34, 0, 1), X, 0.27, 0.16, 'hull')
    # scroll bosses on the flanks of the shield
    for s in (1, -1):
        b.side = s
        b.blob((1.32, 0.27, ZC + 0.02), X * 0.07, 0.05, 0.03, 'hull', PURPLE_L, up=(0, 0.5, 1), n=8, k=6)
        b.blob((0.52, 0.50, ZC + 0.13), X * 0.06, 0.05, 0.03, 'hull', PURPLE_L, up=(0, 0.5, 1), n=8, k=6)
    b.side = 1
    build_crystal(b)
    # crest plate over the stern, in the middle
    bone('crest', (-0.90, 0, ZC + 0.30), (-1.3, 0, ZC + 0.6), 'hull')
    m = plate(b, (-0.86, 0, ZC + 0.22), (-1.50, 0, ZC + 0.80), (0.5, 0, 1), (0.18, 0.36, 0.03), 0.07, 'crest', silver_plate, lift=0.10)
    gem(b, m + V((0.03, 0, 0.075)), (0.5, 0, 1), (-1, 0, 0.8), 0.19, 0.11, 'crest')
    # belly: the phasing emitter in the middle
    bone('lens', (-0.1, 0, ZC - 0.60), (-0.1, 0, ZC - 0.72), 'hull')
    b.tube([(-0.1, 0, ZC - 0.36), (-0.1, 0, ZC - 0.54), (-0.1, 0, ZC - 0.64), (-0.1, 0, ZC - 0.67)], [0.36, 0.34, 0.30, 0.24], 'hull',
           lambda t, th, co: mix(mix(GUNM, DARK, 0.3 + 0.5 * (sin(th * 10) > 0.3)), PURPLE_D, ss(0.55, 0.62, t) * ss(0.85, 0.78, t)),
           up=X, n=40, mat=JOINT, capk=0.0)
    b.blob((-0.1, 0, ZC - 0.67), Z * 0.035, 0.17, 0.17, 'lens', VIOLET, up=X, n=16, k=6, mat=GLOW)
    b.blob((-0.1, 0, ZC - 0.69), Z * 0.03, 0.09, 0.09, 'lens', VCORE, up=X, n=12, k=6, mat=CORE)

# ------------------------------------------------------------------ one side
POD = V((-0.30, 1.52, ZC - 0.02))
FINS = [((-0.86, 0.34, ZC + 0.26), (-1, 0.34, 0.44), 0.84, (0.25, 0.25, 1)),
        ((-0.84, 0.52, ZC + 0.14), (-1, 0.74, 0.20), 0.86, (0.2, 0.45, 1)),
        ((-0.72, 0.64, ZC + 0.02), (-0.86, 1.0, 0.0), 0.74, (0.1, 0.4, 1))]
NBLADES = 12
JET_OUT, FLAME_OUT = 0.27, 0.27
PK = 1.18                         # the lift turbines' size against the first build   # how far the lift jets and stern flames are drawn in at rest

def build_pod(b, s, sfx):
    """Lift turbine: barrel with purple bands and four gems, intake fan and spinner on top, dark skirt and jet."""
    pod, fan, jet = 'pod' + sfx, 'fan' + sfx, 'jet' + sfx
    bone(pod, POD + Z * PK * 0.05, POD - Z * PK * 0.30, 'hull', s)
    bone(fan, POD + Z * PK * 0.27, POD + Z * PK * 0.45, pod, s)
    bone(jet, POD - Z * (PK * 0.47 - JET_OUT), POD - Z * (PK * 0.72 - JET_OUT), pod, s)

    def pod_col(t, th, co):
        c = mix(SILVER, SILVER_L, 0.5 + 0.5 * cos(4 * th))
        c = mix(c, SILVER_D, 0.5 * ss(0.03, 0.0, abs(t - 0.5)))
        c = mix(c, PURPLE, max(ss(0.27, 0.22, t), ss(0.78, 0.83, t)))
        return mix(c, PURPLE_D, ss(0.95, 1.0, t))
    zs = [0.36, 0.31, 0.14, -0.10, -0.30]
    b.tube([POD + Z * PK * z for z in zs], [0.325, 0.354, 0.401, 0.395, 0.319], pod, pod_col, up=X, k=14, n=28, caps=(False, False))
    b.tube([POD + Z * PK * 0.36, POD + Z * PK * 0.365, POD + Z * PK * 0.30], [0.325, 0.295, 0.283], pod, PURPLE, up=X, n=28, caps=(False, False))
    b.tube([POD + Z * PK * 0.30, POD + Z * PK * 0.20], [0.283, 0.035], fan,
           lambda t, th, co: mix(DARK, mix(GUNM, SILVER_D, 0.5), 0.5 + 0.5 * sin(NBLADES * th)), up=X, n=48, mat=JOINT, capk=0.0)
    b.tube([POD + Z * PK * 0.19, POD + Z * PK * 0.30, POD + Z * PK * 0.42], [0.100, 0.083, 0.009], fan, GUNM, up=X, n=12, mat=JOINT, capk=0.3)
    for j in range(4):
        a = radians(45 + 90 * j)
        u = V((cos(a), sin(a), 0))
        gem(b, POD + u * 0.332 * PK, u, Z, 0.26, 0.15, pod)
    b.tube([POD - Z * PK * 0.29, POD - Z * PK * 0.33, POD - Z * PK * 0.47, POD - Z * PK * 0.49], [0.283, 0.313, 0.301, 0.260], pod,
           lambda t, th, co: mix(GUNM, DARK, 0.3 + 0.5 * (sin(th * 14) > 0.2)), up=X, n=28, mat=JOINT, capk=0.0,
           mod=lambda t, th: 1 + 0.03 * (sin(th * 14) > 0.2))
    b.blob(POD - Z * PK * 0.48, Z * 0.03, 0.22, 0.22, pod, VIOLET, up=X, n=16, k=6, mat=GLOW)
    # the jet's flame rests drawn up inside the skirt; the clips push it out along its bone (JET_OUT)
    J = POD + Z * JET_OUT
    b.tube([J - Z * PK * 0.47, J - Z * PK * 0.53, J - Z * PK * 0.61, J - Z * PK * 0.70], [0.165, 0.177, 0.118, 0.018], jet, VIOLET,
           up=X, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([J - Z * PK * 0.47, J - Z * PK * 0.52, J - Z * PK * 0.58, J - Z * PK * 0.64], [0.083, 0.094, 0.059, 0.012], jet, VCORE,
           up=X, n=10, k=7, mat=CORE, capk=1.0)

def build_side(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # plate leaning on the crystal's flank
    n = V((0, 0.72, 0.69))
    m = plate(b, (-0.50, 0.70, ZC + 0.24), (0.40, 0.70, ZC + 0.24), n, (0.03, 0.25, 0.03), 0.06, 'hull', silver_plate, lift=0.03)
    gem(b, m + n * 0.065, n, X, 0.21, 0.115, 'hull')
    # stern fins
    for i, (base, d, ln, up) in enumerate(FINS):
        name = 'fin.%d%s' % (i, sfx)
        base, d = V(base), V(d).normalized()
        bone(name, base, base + d * 0.4, 'crest' if i == 0 else 'hull', s)
        up = V(up)
        nrm = (up - d * up.dot(d)).normalized()
        m = plate(b, base - d * 0.12, base + d * ln, nrm, (0.12, 0.27 - 0.02 * i, 0.02), 0.07, name, silver_plate, lift=0.10)
        gem(b, m + nrm * 0.075, nrm, d, 0.19, 0.10, name)
    # swept arm and lift turbine
    b.tube([(0.02, 0.50, ZC + 0.0), (-0.17, 0.88, ZC + 0.12), (-0.29, 1.24, ZC + 0.09)], [(0.27, 0.12), (0.21, 0.10), (0.17, 0.09)],
           'hull', silver_plate, up=Z, k=10, e=2.6, n=16, capk=0.3)
    b.blob((-0.11, 0.74, ZC + 0.20), X * 0.06, 0.05, 0.02, 'hull', mix(SILVER_D, PURPLE, 0.4), up=Z, n=10, k=6)
    build_pod(b, s, sfx)
    # nose nacelle: a small turbine facing forward and outward
    N = V((0.80, 0.64, ZC - 0.33))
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
    for g0, g1 in (((0.92, 0.50, ZC - 0.53), (1.74, 0.53, ZC - 0.62)), ((0.98, 0.115, ZC - 0.46), (1.72, 0.115, ZC - 0.55))):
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
        b.tube([(px, 0.34, ZC - 0.34), (px, 0.34, ZC - 0.56), (px, 0.34, ZC - 0.64)], [0.19, 0.18, 0.14], 'hull',
               lambda t, th, co: mix(GUNM, DARK, 0.25 + 0.5 * ss(0.5, 0.9, t)), up=X, n=16, mat=JOINT, capk=0.15)
    # stern thruster and its flame
    T = V((-1.06, 0.27, ZC - 0.14))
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
HALO_R, NSH = 2.1, 4

def shard_rest(i, twist=0.0):
    """Rest position of shard i (optionally with the halo turned by `twist` radians) and its outward direction."""
    a = radians(45 + 90 * i) + twist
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
        b.tube([c + Z * 0.47, c + Z * 0.05, c - Z * 0.47], [(0.004, 0.003), (0.23, 0.15), (0.004, 0.003)], name, col,
               up=u, e=1.0, n=8, capk=0.3)
        for sg in (1, -1):
            gem(b, c - Z * 0.10 + u * sg * 0.108, u * sg + Z * -0.12, Z, 0.20, 0.10, name)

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
    shard ring making one whole turn per loop (the four shards are painted differently, so a quarter turn would
    show at the loop) while the shards bob in opposite pairs, twice per loop."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(1.8) * sin(w + 0.6)) @ Ry(d(6.5 + 1.3 * cos(w + 0.6)))
    bob = 0.06 * sin(w)
    fk = {'hull': (Rh, (0.03 * sin(w - 0.8), 0, bob)),
          'crest': (Ry(d(1.5) * sin(2 * w + 0.4)),)}
    scales = {'crystal': 1 + 0.03 * sin(2 * w), 'lens': 1 + 0.2 * sin(3 * w + 1.0)}
    turn = 2 * pi * f / NFRAMES
    fk['halo'] = (Rz(turn), (-0.05, 0, 0.05 * sin(w - 0.9)))
    for i in range(NSH):
        fk['shard.%d' % i] = (Ry(d(7.0)), (0, 0, 0.08 * sin(2 * w + radians(90 + 180 * i))))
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
    scales = {'crystal': 1 + 0.10 * charge + 0.04 * on * sin(f * 2.9), 'lens': 1 + 0.6 * charge + 0.25 * on * sin(f * 2.9)}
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

FXV = tuple(0.65 * c for c in L(0.62, 0.26, 0.95))   # the kit's ribbons emit at a fixed strength: a dim colour keeps them violet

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
    out.append(dict(seg=lambda f: flash(f, 0.20), window=(5.5, off + 1.5), reach=0.5, fade=1.6, sparks=0.25, spark_size=1.0))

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
        out.append(dict(seg=beam(i, 0.05, 0.0, True), window=(on, off), reach=1.0, fade=1.5, sparks=0))
        out.append(dict(seg=beam(i, 0.05, pi, False), window=(on, off), reach=1.0, fade=1.5, sparks=0))
        out.append(dict(seg=flare(i, 0.24, 0.0, 0.3), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0.2, spark_size=1.3))

    def ring(f, ph=0.0, lag=0.0):
        g = min(1.0, max(0.0, (f - on - lag) / (off - on - lag)))
        R = 0.7 + 2.0 * g ** 0.7
        a = 2 * pi * f / 4.0 + ph
        u = V((cos(a), sin(a), 0))
        return u * (R - 0.30) + Z * 0.03, u * R + Z * 0.03
    for q in range(4):
        out.append(dict(seg=lambda f, q=q: ring(f, q * pi / 2), window=(on, off + 1.0), reach=1.0, fade=2.4, sparks=0))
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
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.35), (16, 0.30), (40, 0.18)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hover loop from and to the rest pose: the ship bobs and rocks in a figure of eight, the lift turbines trim
    with their fans making one full turn and their jets puffing, the fins and the crest fan slowly, the crystal
    and the lens pulse; the shard ring swings a quarter turn to one side and back to the other while the shards
    bob in opposite pairs and each turns once about its own axis."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    Rh = Rx(d(4.0) * sin(w)) @ Ry(d(3.0) * sin(2 * w))
    puff = 0.5 - 0.5 * cos(2 * w)
    fk = {'hull': (Rh, (0, 0, 0.10 * sin(w))),
          'crest': (Ry(d(6.0) * sin(2 * w)),),
          'halo': (Rz(d(22.5) * sin(w)), (0, 0, 0.05 * osc(w, 0.9)))}
    scales = {'crystal': 1 + 0.07 * sin(2 * w), 'lens': 1 + 0.35 * sin(2 * w)}
    for i in range(NSH):
        fk['shard.%d' % i] = (Rz(w), (0, 0, 0.14 * sin(w) * (1 if i % 2 == 0 else -1)))
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.7
        Rp = Ry(d(7.0) * osc(w, 0.9 + o)) @ Rx(-s * d(5.0) * puff)
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about(Rp @ Rh, Rz(s * w)),)
        fk['jet' + sfx] = (Rz(0), tuple((Rp @ Rh).to_3x3() @ V((0, 0, -0.6 * JET_OUT * puff))))
        fk['flame' + sfx] = (Ry(d(3.0) * osc(2 * w, o)), tuple(Rh.to_3x3() @ V((-0.4 * FLAME_OUT * puff, 0, 0))))
        scales['jet' + sfx] = 1 + 0.30 * puff + 0.08 * osc(4 * w, o)
        scales['flame' + sfx] = 1 + 0.40 * puff + 0.08 * osc(4 * w, o)
        for i in range(3):
            fk['fin.%d%s' % (i, sfx)] = (Rz(s * d(2.0 + 1.5 * i) * puff) @ Ry(d(4.0) * osc(2 * w, 0.9 * i + o)),)
    return fk, planted, scales

UNIT = dict(
    slug='phase_prism_saucer',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/phase_prism_saucer_idle.png',
    describe='a levitating alien crystalline dropship: a long silver hull with purple trim, a huge faceted violet crystal amidships, a shield-shaped nose plate, a fan of pointed fin plates over the stern, a barrel-shaped lift turbine on a swept arm on each side, small guns under the nose and four diamond crystal shards floating around it',
    paint_style='polished silver-white armour plates with fine panel lines and engraved scrolls, violet-purple trim borders, a large faceted glowing violet crystal, small glowing violet diamond gems set in purple frames, dark gunmetal belly, turbine intakes and guns.',
    build=build,
    materials=MATS,
    legs=[],
    limb_bones=('shard', 'pod', 'fan', 'jet'),   # painted from the full side view; the hull from a view without them
    frame=((0.0, 0, ZC - 0.10), 3.3),
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXV, trails=fx_trails()),
)
run(UNIT, __file__)
