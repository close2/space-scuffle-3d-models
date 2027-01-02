"""Orbital Relay Dome (automaton_directorate upgraded main base, footprint 5 x 5 cells = 5 x 5 m): the foundry's
octagonal armoured base (doors front and back, navy bastions with yellow caps on the flanks, grey housings on the
diagonal faces, eight yellow straps on clawed feet at its corners) under a grey shoulder and a riveted collar, and
on it a round plated dome: eight gores of irregular navy and yellow armour plates with round cyan lamps and cyan
zigzag conduits in the plate joints, between eight grey ribs that rise out of slatted dormers and meet at a bolted
ring. On the ring stands the uplink: a stepped plinth, a finned tower with cyan slats and a four-pronged crown
round a glowing emitter.
Run: ../../kit/unit.sh buildings/orbital_relay_dome stills clip=Idle clip=Construct

Gore k and gore 8 - k mirror each other, so the mirrored side paint view fits both flanks (only the front gore is
lopsided, as in the artwork). Everything that lights up is a constant emissive material, so the clips work with
bones alone: lamps and slats sink into their housings, conduits shrink into the dome, the emitter grows out of its
dark bowl, and the uplink's signal rings rise out of the emitter."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import ceil

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.64, 0.65, 0.66); STEEL_D = L(0.27, 0.28, 0.31)
NAVY = L(0.22, 0.32, 0.52); NAVY_L = L(0.33, 0.44, 0.64); NAVY_D = L(0.14, 0.20, 0.34)
YEL = L(0.88, 0.65, 0.15); YEL_L = L(0.95, 0.76, 0.30); YEL_D = L(0.62, 0.44, 0.10)
BLACK = L(0.08, 0.08, 0.09); SOOT = L(0.13, 0.12, 0.12)
PAL = {'N': (NAVY, NAVY_D, NAVY_L), 'Y': (YEL, YEL_D, YEL_L), 'S': (STEEL, STEEL_D, STEEL_L)}
PLATE, STEELM, GLOWM, GLOWHOT, GLOWDEEP, ARCM = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.3),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.22, 0.74, 1.0), emit=1.1, rough=0.3),          # cyan lamps, slats, conduits
    dict(name='GlowHot', color=L(0.66, 0.93, 1.0), emit=1.4, rough=0.3),       # their pale hearts
    dict(name='GlowDeep', color=L(0.10, 0.46, 0.86), emit=0.9, rough=0.3),     # the emitter's deep rim
    dict(name='Arc', color=L(0.80, 0.96, 1.0), emit=1.6, rough=0.3),           # sparks over the emitter
]
D45 = pi / 4
T8 = sqrt(2) - 1                 # tan(22.5 deg): half a face of an octagon of apothem 1
C8 = 1 / cos(pi / 8)             # corner radius of an octagon of apothem 1

def rad(a): return V((cos(a), sin(a), 0))
def tanv(a): return V((-sin(a), cos(a), 0))
def FA(k): return k * D45                 # angle of face and gore k (0 = front, +X)
def CA(j): return (j + 0.5) * D45         # angle of corner and rib j, between faces j and j + 1

def FP(ap, k, lat, z):
    """Point on face k of an octagon of apothem ap, lat metres along the face from its middle, at height z."""
    return P(ap, FA(k), z) + tanv(FA(k)) * lat

# ------------------------------------------------------------------ dimensions (metres)
KERB = 2.16                       # apothem of the kerb
WZ0, WZ1, WA0, WA1 = 0.18, 0.92, 2.00, 1.94   # wall: heights and apothems of its battered face
BS = 0.78                         # the base is modelled 1.1 m tall and squashed to this above the kerb
C0Z, R, VS = 0.86, 1.66, 1.0      # dome: height of its equator, radius, vertical squash
HALF = radians(18)                # half the width of a gore; the ribs cover the rest
RZ = 2.26                         # underside of the ring on the dome
TZ = 2.50                         # foot of the uplink tower
DZ = -0.19                        # the dormers are modelled for a shoulder at 1.05 and stand this much lower

def TH(h):
    """Height of a point h up the uplink tower (modelled 1.22 tall, stretched)."""
    return TZ + 1.2 * h

def squash(z):
    return z if z < 0.2 else 0.2 + (z - 0.2) * BS

EMIT = TH(0.96)                   # floor of the emitter bowl

def wall_ap(z):
    return WA0 + (WA1 - WA0) * (z - WZ0) / (WZ1 - WZ0)

def SP(a, el, off=0.0):
    """Point on the dome at azimuth a and elevation el (radians), off metres outside its surface."""
    r = R + off
    return V((r * cos(el) * cos(a), r * cos(el) * sin(a), C0Z + VS * r * sin(el)))

def SN(a, el):
    """Outward normal of the dome there."""
    return V((cos(el) * cos(a), cos(el) * sin(a), sin(el) / VS)).normalized()

# ------------------------------------------------------------------ the dome's plate layout
def sh(z, d): return [(u, e + d) for u, e in z]

def pv(spec, u):
    """Value at u of a number or a polyline [(u, value), ...]."""
    if not isinstance(spec, list):
        return spec
    if u <= spec[0][0]:
        return spec[0][1]
    for (u0, v0), (u1, v1) in zip(spec, spec[1:]):
        if u <= u1:
            return v0 + (v1 - v0) * (u - u0) / (u1 - u0)
    return spec[-1][1]

# Per gore: the conduit's line (u across the gore -1..1, elevation in degrees), the plates (u0, u1, lower edge,
# upper edge, colour) and the lamps (u, elevation). Gores 5..7 are gores 3..1 mirrored.
Z0 = [(-1, 31), (-0.35, 31), (0.0, 17), (1, 17)]
Z1 = [(-1, 24), (-0.2, 24), (0.1, 34), (0.45, 26), (1, 26)]
Z3 = [(-1, 20), (0.3, 20), (0.6, 32), (1, 32)]
Z4 = [(-1, 18), (-0.45, 18), (-0.2, 30), (0.2, 30), (0.45, 18), (1, 18)]
G = 1.4                           # half the joint a conduit lies in, degrees
GORE = {
    0: dict(zig=Z0, lamps=[(0, 52.5), (0.66, 33)],
            plates=[(-1, 0.55, 3, sh(Z0, -G), 'N'), (0.6, 1, 3, 17 - G, 'Y'), (-1, -0.36, sh(Z0, G), 60, 'Y'),
                    (-0.32, 0.32, 45, 60, 'N'), (-0.32, 0.32, sh(Z0, G), 43.5, 'Y'), (0.36, 1, sh(Z0, G), 60, 'Y')]),
    1: dict(zig=Z1, lamps=[(-0.4, 46), (0.62, 50)],
            plates=[(-1, 1, 3, sh(Z1, -G), 'N'), (-1, 0.2, sh(Z1, G), 60, 'Y'), (0.25, 1, 40, 60, 'N'),
                    (0.25, 1, sh(Z1, G), 38.5, 'Y')]),
    2: dict(zig=None, lamps=[(-0.3, 41)],
            plates=[(-1, -0.1, 3, 22, 'Y'), (-0.05, 1, 3, 22, 'N'), (-1, 0.4, 23.8, 60, 'N'), (0.45, 1, 23.8, 47, 'Y'),
                    (0.45, 1, 48.5, 60, 'S')]),
    3: dict(zig=Z3, lamps=[(-0.65, 50.5), (0.3, 40)],
            plates=[(-1, 1, 3, sh(Z3, -G), 'N'), (-1, -0.3, sh(Z3, G), 40, 'Y'), (-1, -0.3, 41.5, 60, 'N'),
                    (-0.25, 1, sh(Z3, G), 60, 'Y')]),
    4: dict(zig=Z4, lamps=[(0, 38.5)],
            plates=[(-1, 1, 3, sh(Z4, -G), 'N'), (-1, -0.25, sh(Z4, G), 60, 'Y'), (-0.2, 0.2, sh(Z4, G), 45, 'N'),
                    (-0.2, 0.2, 46.5, 60, 'Y'), (0.25, 1, sh(Z4, G), 60, 'Y')]),
}

def gore_spec(k):
    """(spec, sign of u) of gore k."""
    return (GORE[k], 1) if k <= 4 else (GORE[8 - k], -1)

LAMP = []                         # (gore, azimuth, elevation) of every lamp
for _k in range(8):
    _s, _sg = gore_spec(_k)
    LAMP += [(_k, FA(_k) + _sg * u * HALF, radians(e)) for u, e in _s['lamps']]
LAMP_R = 0.085

# ------------------------------------------------------------------ bones
UP = Z * 0.3
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('deck', (0, 0, 0.25), (0, 0, 0.55), 'root')
bone('shell', (0, 0, 1.0), (0, 0, 1.3), 'root')
bone('zig', (0, 0, 1.2), (0, 0, 1.5), 'shell')
for k in range(8):
    bone('wall%d' % k, FP(1.93, k, 0, 0.20), FP(1.93, k, 0, 0.5), 'root')
    h = V((0, 0, C0Z)) + SN(FA(k), radians(35)) * 1.0
    bone('gore%d' % k, h, h + UP, 'root')
for k in (0, 4):
    bone('dlamp%d' % k, FP(2.10, k, 0.38, squash(0.78)), FP(2.10, k, 0.38, squash(0.78) + 0.12), 'wall%d' % k)
for j in range(8):
    c = CA(j)
    bone('strap%d' % j, P(2.08, c, 0.45), P(2.08, c, 0.75), 'root')
    bone('dorm%d' % j, P(1.72, c, 1.0 + DZ), P(1.72, c, 1.3 + DZ), 'root')
    bone('dslat%d' % j, P(1.88, c, 1.29 + DZ), P(1.88, c, 1.45 + DZ), 'dorm%d' % j)
    bone('rib%d' % j, SP(c, radians(13), -0.05), SP(c, radians(13), -0.05) + UP, 'root')
for i, (k, a, el) in enumerate(LAMP):
    p = SP(a, el, 0.03)
    bone('lamp%d' % i, p - SN(a, el) * 0.03, p + SN(a, el) * 0.05, 'gore%d' % k)
bone('ring', (0, 0, RZ - 0.1), (0, 0, RZ + 0.2), 'root')
bone('tower', (0, 0, TZ), (0, 0, TZ + 0.3), 'root')
bone('tslat', (0, 0, TH(0.55)), (0, 0, TH(0.55) + 0.3), 'tower')
bone('crown', (0, 0, TH(0.90)), (0, 0, TH(0.90) + 0.3), 'tower')
bone('core', (0, 0, EMIT), (0, 0, EMIT + 0.1), 'tower')
bone('hot', (0, 0, EMIT + 0.08), (0, 0, EMIT + 0.18), 'core')
bone('white', (0, 0, EMIT + 0.13), (0, 0, EMIT + 0.23), 'core')
for i in range(3):
    bone('pulse%d' % i, (0, 0, EMIT + 0.08), (0, 0, EMIT + 0.18), 'tower')
for i in range(2):
    bone('arc%d' % i, (0, 0, EMIT + 0.2), (0, 0, EMIT + 0.3), 'tower')

# ------------------------------------------------------------------ helpers
def facet(b, prof, k, bone, color, sub=6, w=1.0, mat=0):
    """A flat-faced solid on face k of the octagon: the closed cross-section prof [(apothem, z), ...] swept across
    the face, w of the face's width wide. color is a linear RGB tuple or fn(t, -1..1 across the face, position)."""
    a, m, cols = FA(k), len(prof), sub + 1
    cf = color if callable(color) else (lambda t, u, co: color)
    per = [0.0]
    for i in range(m):
        (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % m]
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    W = 2 * max(r for r, _ in prof) * T8 * w
    b.charts.append([W, per[-1], []])
    vs = []
    for i, (r, z) in enumerate(prof):
        row = []
        for j in range(cols):
            u = (2 * j / sub - 1) * w
            co = P(r, a, z) + tanv(a) * (u * r * T8)
            row.append(b.vert(co, cf(per[i] / per[-1], u, co), bone, per[i] / per[-1]))
        vs.append(row)
    for i in range(m):
        i1 = (i + 1) % m
        for j in range(sub):
            uv = ((j / sub * W, per[i]), ((j + 1) / sub * W, per[i]), ((j + 1) / sub * W, per[i + 1]), (j / sub * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j + 1], vs[i1][j + 1], vs[i1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = False
            b.bm.edges.get((vs[i][j], vs[i][j + 1])).smooth = False
    rmin, zmin = min(r for r, _ in prof), min(z for _, z in prof)
    for j in (0, sub):
        b.charts.append([max(r for r, _ in prof) - rmin, max(z for _, z in prof) - zmin, []])
        uv = [(r - rmin, z - zmin) for r, z in prof]
        b.face([vs[i][j] for i in range(m)], uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

def bolt(b, p, nrm, bone, r, color, mat=0):
    """A cheap bolt head."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=3, mat=mat)

def plate(b, k, sg, u0, u1, lo, hi, pal, th=0.06):
    """An armour plate of gore k: the patch of the dome between u0 and u1 across the gore and between the lower
    and upper edges lo and hi (degrees of elevation; numbers or polylines over u), th thick, with a bolt in each
    corner. The outside is smooth, the rim sharp."""
    bn = 'gore%d' % k
    c, cd, cl = PAL[pal]
    us = {u0, u1}
    for s in (lo, hi):
        if isinstance(s, list):
            us |= {u for u, _ in s if u0 < u < u1}
    us = sorted(us)
    fine = [us[0]]
    for ua, ub in zip(us, us[1:]):
        n = max(1, ceil((ub - ua) / 0.34 - 1e-6))
        fine += [ua + (ub - ua) * i / n for i in range(1, n + 1)]
    cols = sorted((FA(k) + sg * u * HALF, radians(pv(lo, u)), radians(pv(hi, u))) for u in fine)
    nr, nc = max(2, ceil(max(h - l for _, l, h in cols) / radians(9))), len(cols) - 1
    emin = min(l for _, l, _ in cols)
    W, H = (cols[-1][0] - cols[0][0]) * R * cos(emin), (max(h for _, _, h in cols) - emin) * R
    b.charts.append([W, H, []])
    g, uvs = [], []
    for i in range(nr + 1):
        row, urow = [], []
        for j, (az, l, h) in enumerate(cols):
            el = l + (h - l) * i / nr
            border = i in (0, nr) or j in (0, nc)
            col = mix(cd, c, 0.45) if border else mix(c, cl, 0.5 * sin(el) + (0.15 if (i + j) % 2 else 0.0))
            row.append(b.vert(SP(az, el), col, bn, 0.5))
            urow.append(((az - cols[0][0]) * R * cos(emin), (el - emin) * R))
        g.append(row); uvs.append(urow)
    for i in range(nr):
        for j in range(nc):
            b.face((g[i][j], g[i][j + 1], g[i + 1][j + 1], g[i + 1][j]), (uvs[i][j], uvs[i][j + 1], uvs[i + 1][j + 1], uvs[i + 1][j]), 0,
                   (uvs[i][j], uvs[i][j + 1], uvs[i + 1][j + 1], uvs[i + 1][j]))
    loop = [(0, j) for j in range(nc)] + [(i, nc) for i in range(nr)] + [(nr, j) for j in range(nc, 0, -1)] + [(i, 0) for i in range(nr, 0, -1)]
    def place(i, j):
        az, l, h = cols[j]
        return az, l + (h - l) * i / nr
    inner = [b.vert(SP(*place(i, j), -th), mix(cd, SOOT, 0.5), bn, 0.5) for i, j in loop]
    m = len(loop)
    per = [0.0]
    for q in range(m):
        (i0, j0), (i1, j1) = loop[q], loop[(q + 1) % m]
        per.append(per[-1] + (g[i0][j0].co - g[i1][j1].co).length)
    b.charts.append([per[-1], th, []])
    for q in range(m):
        q1 = (q + 1) % m
        (i0, j0), (i1, j1) = loop[q], loop[q1]
        uv = ((per[q + 1], th), (per[q], th), (per[q], 0), (per[q + 1], 0))
        b.face((g[i1][j1], g[i0][j0], inner[q], inner[q1]), uv, 0, uv)
        b.charts[-1][2][-1].smooth = False
        b.bm.edges.get((g[i0][j0], g[i1][j1])).smooth = False
    if W > 0.3:
        for j, s in ((0, 1), (nc, -1)):
            az, l, h = cols[j]
            if h - l > radians(9):
                for el in (l + radians(2.8), h - radians(2.8)):
                    a = az + s * 0.055 / (R * cos(el))
                    bolt(b, SP(a, el, 0.004), SN(a, el), bn, 0.02, STEEL_L)

def claw(b, a, lat, r0, r1, w, bone='root'):
    """A grey claw reaching from radius r0 down and out to its tip on the ground at r1, lat metres off angle a."""
    q = lambda r, z: P(r, a, z) + tanv(a) * lat
    b.tube([q(r0, 0.31), q((r0 + r1) / 2 + 0.03, 0.27), q(r1, 0.105)], [(w, 0.16), (w * 0.95, 0.15), (w * 0.72, 0.10)], bone,
           lambda t, th, co: mix(STEEL_D, mix(STEEL, STEEL_L, ss(0.1, 0.4, co.z)), ss(-0.3, 0.6, sin(th))), n=12, up=Z, e=6, capk=0.03, mat=STEELM)

# ------------------------------------------------------------------ model: the base
def kerb_col(t, th, co):
    return mix(STEEL_D, STEEL, ss(0.02, 0.2, co.z)) if hypot(co.x, co.y) > 1.9 else SOOT

def wall_col(t, u, co):
    return mix(NAVY_D, NAVY, ss(0.2, 0.6, co.z))

def base(b):
    """Kerb, door sills and the claws: what stands before construction starts."""
    lathe(b, [(0.012, 0), (KERB, 0), (KERB, 0.17), (KERB - 0.04, 0.21), (0.012, 0.21)], 'root', kerb_col, n=16, a0=pi / 8, sides=8)
    for k in (0, 4):       # the sill before each door, with four stub posts
        box(b, FP(2.28, k, -0.62, 0.09), FP(2.28, k, 0.62, 0.09), 0.22, 0.09, 'root', edge(STEEL, STEEL_L), Z, e=8, n=16, mat=STEELM, bev=0.1)
        for lat in (-0.52, -0.19, 0.19, 0.52):
            box(b, FP(2.435, k, lat, 0.03), FP(2.435, k, lat, 0.33), 0.05, 0.065, 'root', edge(STEEL, STEEL_L), rad(FA(k)), e=7, n=8, mat=STEELM)
    for k in (2, 6):
        for lat in (-0.36, 0.36):
            claw(b, FA(k), lat, 2.2, 2.41, 0.15)
    for k in (1, 3, 5, 7):
        for lat in (-0.30, 0.30):
            claw(b, FA(k), lat, 2.12, 2.47, 0.13)
    for j in range(8):
        for lat in (-0.125, 0.125):
            claw(b, CA(j), lat, 2.2, 2.50, 0.10)

def door(b, k, bn):
    a = FA(k)
    for s in (-1, 1):
        box(b, FP(2.07, k, s * 0.52, 0.20), FP(2.03, k, s * 0.52, 0.66), 0.085, 0.10, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM)
    box(b, FP(2.03, k, 0, 0.20), FP(2.0, k, 0, 0.64), 0.44, 0.05, bn, STEEL_D, rad(a), e=8, n=12, mat=STEELM, bev=0.05)
    for z in (0.30, 0.42, 0.54):
        box(b, FP(2.07, k, -0.38, z), FP(2.07, k, 0.38, z), 0.014, 0.032, bn, BLACK, Z, e=5, n=8, mat=STEELM)
    box(b, FP(2.07, k, -0.64, 0.79), FP(2.07, k, 0.64, 0.79), 0.12, 0.12, bn, edge(NAVY, NAVY_L, 0.85), Z, e=8, n=16, bev=0.15)
    box(b, FP(2.19, k, 0.30, 0.79), FP(2.19, k, 0.46, 0.79), 0.012, 0.075, bn, BLACK, Z, e=6, n=8, mat=STEELM)
    for i, lat in enumerate((0.33, 0.38, 0.43)):
        box(b, FP(2.203, k, lat, 0.735), FP(2.203, k, lat, 0.845), 0.014, 0.008, 'dlamp%d' % k, BLACK, rad(a), e=5, n=8, mat=GLOWHOT if i == 1 else GLOWM)
    b.tube([FP(2.20, k, -0.34, 0.82), FP(2.21, k, -0.16, 0.82), FP(2.21, k, -0.16, 0.70)], [0.022] * 3, bn, STEEL, n=6, mat=STEELM, capk=0.2)

def bastion(b, k, bn):
    """A navy block with a yellow cap over its top and front edge."""
    a = FA(k)
    box(b, FP(2.20, k, 0, 0.14), FP(2.15, k, 0, 0.98), 0.52, 0.21, bn, edge(NAVY, NAVY_L, 0.85), rad(a), e=8, n=16, k=3, bev=0.15)
    box(b, FP(2.12, k, -0.56, 1.04), FP(2.12, k, 0.56, 1.04), 0.27, 0.075, bn, edge(YEL, YEL_D, 0.85), Z, e=8, n=16, bev=0.2)
    box(b, FP(2.40, k, -0.56, 0.91), FP(2.40, k, 0.56, 0.91), 0.06, 0.18, bn, edge(YEL, YEL_D, 0.85), Z, e=8, n=16, bev=0.2)
    box(b, FP(2.40, k, 0, 0.26), FP(2.385, k, 0, 0.66), 0.30, 0.035, bn, edge(STEEL, STEEL_L), rad(a), e=8, n=12, mat=STEELM, bev=0.2)
    for s in (-1, 1):
        for r in (1.98, 2.26):
            bolt(b, FP(r, k, s * 0.44, 1.115), Z, bn, 0.026, STEEL_L)
        bolt(b, FP(2.46, k, s * 0.44, 0.88), rad(a), bn, 0.026, STEEL_L)

def housing(b, k, bn):
    """A grey armoured housing with a hazard band, a vent slot and a step on the shoulder."""
    a = FA(k)
    box(b, FP(2.13, k, 0, 0.22), FP(2.07, k, 0, 0.97), 0.44, 0.15, bn, edge(STEEL, STEEL_L), rad(a), e=8, n=16, k=3, mat=STEELM, bev=0.2)
    box(b, FP(2.265, k, -0.36, 0.72), FP(2.255, k, 0.36, 0.72), 0.03, 0.075, bn, edge(YEL_D, BLACK, 0.5), Z, e=7, n=12)
    box(b, FP(2.275, k, -0.28, 0.44), FP(2.275, k, 0.28, 0.44), 0.02, 0.085, bn, STEEL_D, Z, e=7, n=8, mat=STEELM)
    for z in (0.40, 0.48):
        box(b, FP(2.295, k, -0.22, z), FP(2.295, k, 0.22, z), 0.008, 0.018, bn, BLACK, Z, e=5, n=8, mat=STEELM)
    box(b, FP(1.99, k, -0.40, 1.08), FP(1.99, k, 0.40, 1.08), 0.19, 0.06, bn, edge(STEEL, STEEL_L), Z, e=8, n=12, mat=STEELM, bev=0.25)

def walls(b):
    for k in range(8):
        bn = 'wall%d' % k
        facet(b, [(1.86, WZ0), (WA0, WZ0), (WA1, WZ1), (1.86, WZ1)], k, bn, wall_col)
        (door if k in (0, 4) else bastion if k in (2, 6) else housing)(b, k, bn)

def straps(b):
    """A yellow strap over the shoulder and down the wall at each corner, on a grey knuckle."""
    for j in range(8):
        c, bn = CA(j), 'strap%d' % j
        up = (rad(c) + Z).normalized()
        b.tube([P(1.92, c, 1.105), P(2.13, c, 1.125), P(2.30, c, 0.97), P(2.36, c, 0.40)], [(0.21, 0.06)] * 4, bn, edge(YEL, YEL_D, 0.82),
               n=16, up=up, e=7, capk=0.03)
        box(b, P(2.25, c, 0.33), P(2.20, c, 0.62), 0.17, 0.10, bn, edge(STEEL, STEEL_L), rad(c), e=7, n=12, mat=STEELM)
        out = (rad(c) * 0.994 + Z * 0.105).normalized()
        for s in (-1, 1):
            bolt(b, P(2.02, c, 1.178) + tanv(c) * 0.14 * s, Z, bn, 0.026, STEEL_L)
            for z in (0.86, 0.52):
                bolt(b, P(2.30 + (0.97 - z) * 0.105 + 0.06, c, z) + tanv(c) * 0.14 * s, out, bn, 0.026, STEEL_L)

def deck(b):
    """The grey shoulder on the walls and the riveted collar the dome stands in."""
    lathe(b, [(1.50, 0.90), (2.00, 0.90), (2.00, 1.0), (1.93, 1.05), (1.50, 1.05)], 'deck', lambda t, th, co: mix(STEEL_D, STEEL, ss(0.9, 1.05, co.z)),
          n=16, a0=pi / 8, sides=8, mat=STEELM)
    lathe(b, [(1.50, 1.03), (1.83, 1.03), (1.81, 1.17), (1.71, 1.21), (1.50, 1.21)], 'deck', lambda t, th, co: mix(STEEL_D, STEEL_L, ss(1.03, 1.21, co.z)),
          n=32, mat=STEELM)
    for i in range(16):
        a = i * pi / 8
        bolt(b, P(1.83, a, 1.10), rad(a), 'deck', 0.028, STEEL_L, mat=STEELM)

# ------------------------------------------------------------------ model: the dome
def shell(b):
    """The dark dome under the plates: what shows in the joints, and the frame the plates are hung on."""
    rc = R - 0.055
    prof = [(rc * cos(radians(e)), C0Z + VS * rc * sin(radians(e))) for e in range(0, 73, 9)]
    lathe(b, prof + [(0.012, prof[-1][1]), (0.012, C0Z)], 'shell', lambda t, th, co: mix(SOOT, STEEL_D, 0.5 + 0.5 * sin(8 * th) * sin(co.z * 14)), n=32, mat=STEELM)

def gores(b):
    for k in range(8):
        spec, sg = gore_spec(k)
        for u0, u1, lo, hi, pal in spec['plates']:
            plate(b, k, sg, u0, u1, lo, hi, pal)
        if spec['zig']:    # the conduit in the joint, a pale strand on a cyan one
            pts = []
            for (ua, ea), (ub, eb) in zip(spec['zig'], spec['zig'][1:]):
                n = max(1, ceil((ub - ua) / 0.3))
                pts += [(ua + (ub - ua) * i / n, ea + (eb - ea) * i / n) for i in range(n)]
            pts.append(spec['zig'][-1])
            for off, r, mat in ((-0.012, 0.026, GLOWM), (0.012, 0.010, GLOWHOT)):
                b.tube([SP(FA(k) + sg * u * HALF, radians(e), off) for u, e in pts], [r] * len(pts), 'zig', BLACK, n=5, mat=mat, capk=0.2)
    for i, (k, a, el) in enumerate(LAMP):
        p, n = SP(a, el, 0.03), SN(a, el)
        lamp(b, p, n, LAMP_R, 'gore%d' % k, 'lamp%d' % i, STEEL, GLOWM, mat=STEELM)
        b.blob(p + n * LAMP_R * 0.62, n.orthogonal().normalized() * LAMP_R * 0.5, LAMP_R * 0.5, LAMP_R * 0.3, 'lamp%d' % i, BLACK, up=n, n=8, k=4, mat=GLOWHOT)

def ribs(b):
    """Eight ribs up the dome; the odd ones turn navy in their upper half. Each carries a raised shoe."""
    for j in range(8):
        c, bn = CA(j), 'rib%d' % j
        els = [radians(13 + 47 * i / 9) for i in range(10)]
        up = SN(c, radians(45))
        top = NAVY if j % 2 else STEEL
        zs = SP(c, radians(40)).z
        b.tube([SP(c, e, 0.035) for e in els], [(0.035 + 0.105 * cos(e), 0.05) for e in els], bn,
               lambda t, th, co: mix(mix(STEEL, top, ss(zs - 0.02, zs + 0.02, co.z)), STEEL_D, 0.5 * ss(0.8, 0.98, abs(cos(th)))),
               n=12, up=up, e=7, capk=0.03)
        e0, e1 = radians(21), radians(31)
        box(b, SP(c, e0, 0.085), SP(c, e1, 0.085), 0.165, 0.035, bn, edge(STEEL, STEEL_L), SN(c, radians(26)), e=7, n=12, mat=STEELM, bev=0.3)
        for e in (36, 46, 56):
            el = radians(e)
            for s in (-1, 1):
                a = c + s * (0.015 + 0.06 * cos(el)) / (R * cos(el))
                bolt(b, SP(a, el, 0.086), SN(c, el), bn, 0.02, STEEL_L)

def dormers(b):
    """A hooded dormer with glowing slats at the foot of each rib; the hoods alternate yellow and navy."""
    for j in range(8):
        c, bn = CA(j), 'dorm%d' % j
        hood = edge(NAVY, NAVY_L, 0.82) if j % 2 else edge(YEL, YEL_D, 0.82)
        box(b, P(1.73, c, 1.03 + DZ), P(1.66, c, 1.64 + DZ), 0.26, 0.19, bn, hood, rad(c), e=7, n=16, k=3, bev=0.25)
        box(b, P(1.90, c, 1.07 + DZ), P(1.84, c, 1.54 + DZ), 0.18, 0.055, bn, edge(STEEL, STEEL_L), rad(c), e=7, n=12, mat=STEELM, bev=0.25)
        box(b, P(1.94, c, 1.15 + DZ), P(1.895, c, 1.46 + DZ), 0.10, 0.03, bn, BLACK, rad(c), e=7, n=8, mat=STEELM, bev=0.1)
        for i, z in enumerate((1.22, 1.30, 1.38)):
            p = P(1.975 - (z - 1.15) * 0.145, c, z + DZ)
            box(b, p - tanv(c) * 0.075, p + tanv(c) * 0.075, 0.012, 0.022, 'dslat%d' % j, BLACK, Z, e=5, n=8, mat=GLOWHOT if i == 1 else GLOWM)

# ------------------------------------------------------------------ model: the uplink
def ring(b):
    lathe(b, [(0.012, RZ), (0.86, RZ), (0.86, RZ + 0.11), (0.80, RZ + 0.16), (0.012, RZ + 0.16)], 'ring',
          lambda t, th, co: mix(STEEL, STEEL_L, ss(RZ, RZ + 0.16, co.z)), n=32, mat=STEELM)
    for i in range(12):
        bolt(b, P(0.73, i * pi / 6, RZ + 0.16), Z, 'ring', 0.03, STEEL_L, mat=STEELM)
    lathe(b, [(0.012, RZ + 0.16), (0.63, RZ + 0.16), (0.59, RZ + 0.26), (0.012, RZ + 0.26)], 'ring', STEEL_D, n=24, mat=STEELM)

def tower(b):
    """Stepped plinth, shaft with four fins and four slat panels, the crown and the emitter."""
    H = TH
    lathe(b, [(0.012, H(0)), (0.50, H(0)), (0.50, H(0.14)), (0.44, H(0.20)), (0.012, H(0.20))], 'tower', edge(STEEL, STEEL_L, 0.9), n=8, a0=pi / 8, sides=8, mat=STEELM)
    lathe(b, [(0.012, H(0.20)), (0.40, H(0.20)), (0.38, H(0.30)), (0.012, H(0.30))], 'tower', STEEL_D, n=8, a0=pi / 8, sides=8, mat=STEELM)
    lathe(b, [(0.012, H(0.28)), (0.33, H(0.28)), (0.33, H(0.36)), (0.29, H(0.39)), (0.29, H(0.76)), (0.335, H(0.80)), (0.335, H(0.90)), (0.012, H(0.90))],
          'tower', lambda t, th, co: mix(STEEL_D, STEEL, ss(H(0.3), H(0.9), co.z)), n=16, mat=STEELM)
    for q in range(4):
        a = q * pi / 2
        box(b, P(0.385, a, H(0.30)), P(0.365, a, H(0.88)), 0.08, 0.075, 'tower', edge(STEEL, STEEL_L), rad(a), e=7, n=12, k=3, mat=STEELM)
        box(b, P(0.52, a, H(0.02)), P(0.50, a, H(0.36)), 0.11, 0.10, 'tower', edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM)
        a += D45
        box(b, P(0.287, a, H(0.44)), P(0.287, a, H(0.72)), 0.085, 0.02, 'tower', BLACK, rad(a), e=7, n=8, mat=STEELM, bev=0.1)
        for i in range(4):
            p = P(0.308, a, H(0.49) + 0.06 * i)
            box(b, p - tanv(a) * 0.055, p + tanv(a) * 0.055, 0.008, 0.016, 'tslat', BLACK, Z, e=5, n=8, mat=GLOWHOT if i in (1, 2) else GLOWM)
        # the crown's prong above the fin
        a -= D45
        box(b, P(0.385, a, H(0.92)), P(0.385, a, H(1.22)), 0.085, 0.06, 'crown', edge(STEEL_L, STEEL), rad(a), e=7, n=12, k=3, mat=STEELM)
    lathe(b, [(0.24, H(0.90)), (0.40, H(0.90)), (0.40, H(1.0)), (0.36, H(1.03)), (0.24, H(1.03))], 'crown',
          lambda t, th, co: mix(STEEL, STEEL_L, ss(H(0.9), H(1.03), co.z)), n=16, mat=STEELM)
    lathe(b, [(0.012, H(0.90)), (0.26, H(0.90)), (0.26, EMIT), (0.012, EMIT)], 'tower', BLACK, n=16, mat=STEELM)
    # the emitter in three tones: deep rim, cyan orb, pale heart
    lathe(b, [(0.012, EMIT), (0.235, EMIT), (0.20, EMIT + 0.05), (0.10, EMIT + 0.085), (0.012, EMIT + 0.09)], 'core', BLACK, n=16, mat=GLOWDEEP)
    b.blob((0, 0, EMIT + 0.10), Z * 0.085, 0.165, 0.165, 'hot', BLACK, up=V((1, 0, 0)), n=14, k=8, mat=GLOWM)
    b.blob((0, 0, EMIT + 0.17), Z * 0.06, 0.085, 0.085, 'white', BLACK, up=V((1, 0, 0)), n=10, k=6, mat=GLOWHOT)
    for i in range(3):     # signal rings, at rest inside the orb
        lathe(b, [(0.085, EMIT + 0.085), (0.11, EMIT + 0.085), (0.11, EMIT + 0.10), (0.085, EMIT + 0.10)], 'pulse%d' % i, BLACK, n=12,
              mat=(GLOWM, GLOWHOT, GLOWM)[i])
    o = V((0, 0, EMIT + 0.2))
    for i, zig in enumerate((((0.03, 0.02, 0.0), (-0.05, 0.05, 0.10), (0.02, -0.03, 0.17), (-0.03, 0.04, 0.27), (0.01, 0.0, 0.33)),
                             ((-0.04, -0.03, 0.0), (0.06, -0.06, 0.08), (0.10, 0.01, 0.16), (0.05, -0.04, 0.24), (0.08, -0.02, 0.29)))):
        b.tube([o + V(p) for p in zig], [0.006, 0.009, 0.009, 0.008, 0.004], 'arc%d' % i, BLACK, n=5, mat=ARCM)

def build(b):
    base(b)
    walls(b)
    straps(b)
    deck(b)
    for v in b.bm.verts:   # the base so far is modelled tall; see BS
        v.co.z = squash(v.co.z)
    shell(b)
    gores(b)
    ribs(b)
    dormers(b)
    ring(b)
    tower(b)

# ------------------------------------------------------------------ clips
WALLS = ['wall%d' % k for k in range(8)]
GORES = ['gore%d' % k for k in range(8)]
STRAPS = ['strap%d' % j for j in range(8)]
DORMS = ['dorm%d' % j for j in range(8)]
DSLATS = ['dslat%d' % j for j in range(8)]
RIBS = ['rib%d' % j for j in range(8)]
LAMPS = ['lamp%d' % i for i in range(len(LAMP))]
PULSES = ['pulse%d' % i for i in range(3)]
ARCS = ['arc0', 'arc1']
MOVED = GORES + LAMPS + PULSES + ARCS + ['tower', 'crown']
SCALED = WALLS + GORES + STRAPS + DORMS + DSLATS + RIBS + LAMPS + PULSES + ARCS + ['deck', 'shell', 'zig', 'ring', 'tower', 'tslat',
                                                                                 'core', 'hot', 'white', 'dlamp0', 'dlamp4']
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

IDLE = 48
# sparks: (first frame, last frame, turn about the vertical in degrees); both are on, unturned, at the loop point
ARC_ON = {0: ((0, 2, 0), (11, 14, 110), (27, 29, -70), (38, 40, 200), (47, 48, 0)),
          1: ((0, 1, 0), (6, 8, -120), (19, 22, 60), (33, 35, 170), (46, 48, 0))}

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crown'] = (Rz(w),)                                  # one turn per loop: the prongs are painted, each its own wear
    sc['hot'] = uni(1 + 0.10 * sin(2 * w))                  # the emitter breathes twice per loop
    sc['white'] = uni(1 + 0.22 * sin(2 * w + 0.8) - 0.22 * sin(0.8))
    for i in range(3):                                      # signal rings rise out of the emitter, widen and thin out
        p = (2 * f / IDLE + i / 3) % 1.0
        s = (1 + 1.9 * p) * (1 - ss(0.72, 1.0, p)) + 0.02 * ss(0.72, 1.0, p)
        fk['pulse%d' % i] = (I4, (0, 0, 0.85 * p))
        sc['pulse%d' % i] = (s, 1 - 0.9 * ss(0.5, 1.0, p), s)
    for i in range(len(LAMP)):                              # the dome's lamps swell one after another
        sc['lamp%d' % i] = uni(1 + 0.16 * (sin(2 * w - i * 0.9) + sin(i * 0.9)))
    for j in range(8):                                      # a light runs round the dormers
        sc['dslat%d' % j] = uni(1 + 0.30 * max(0.0, cos(w - j * D45)) ** 4 - (0.30 if j == 0 else 0.0) * 0)
    sc['tslat'] = (1 + 0.012 * sin(2 * w), 1 + 0.05 * sin(2 * w), 1 + 0.012 * sin(2 * w))
    for i, on in ARC_ON.items():
        n = 'arc%d' % i
        sc[n] = GONE
        for f0, f1, deg in on:
            if f0 <= f <= f1:
                sc[n] = uni(1.0 if deg == 0 else 0.8 + 0.08 * ((f * 7 + i * 3) % 5))
                fk[n] = (Rz(radians(deg)),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that grows from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k in range(8):                                      # walls go up round the base, then the shoulder on them
        sc['wall%d' % k] = (1.0, grow(f, 1 + k, 8), 1.0)
    sc['deck'] = (1.0, curve([(9, 0.05, 's'), (19, 1.0, 's')], f), 1.0) if f > 9 else GONE
    for j in range(8):
        t = 13 + 1.1 * j
        sc['strap%d' % j] = uni(grow(f, t, 8)) if f > t else GONE
        t = 24 + j
        sc['dorm%d' % j] = (1.0, grow(f, t, 7), 1.0) if f > t else GONE
        sc['rib%d' % j] = uni(grow(f, 27 + j, 8))
        sc['dslat%d' % j] = uni(1.0) if f >= 58 + 0.6 * j else GONE
    sc['shell'] = uni(curve([(16, 0.02, 's'), (29, 1.0, 'o')], f))     # the dome's frame swells out of the collar
    for i, k in enumerate((0, 4, 2, 6, 1, 5, 3, 7)):        # the plates of each gore come out of the frame
        t = 36 + 2.0 * i
        sc['gore%d' % k] = GONE if f < t else uni(1.0)
        fk['gore%d' % k] = (I4, tuple(SN(FA(k), radians(35)) * -0.16 * curve([(t, 1.0, 's'), (t + 6, -0.06, 'o'), (t + 8, 0.0, 's')], f)))
    for i, (k, a, el) in enumerate(LAMP):
        fk['lamp%d' % i] = (I4, tuple(SN(a, el) * -0.075 * curve([(55 + 0.6 * i, 1, 's'), (57 + 0.6 * i, 0, 'o')], f)))
    sc['zig'] = uni(1.0) if f >= 61 and f not in (63, 64) else GONE
    for k in (0, 4):
        sc['dlamp%d' % k] = uni(1.0) if f >= 59 else GONE
    sc['ring'] = uni(grow(f, 44, 7)) if f > 44 else GONE
    sc['tower'] = uni(1.0) if f >= 50 else GONE             # the uplink rises through the ring and its crown spins home
    fk['tower'] = (I4, (0, 0, curve([(50, -1.5, 's'), (62, 0.02, 'o'), (64, 0.0, 's')], f)))
    fk['crown'] = (Rz(curve([(56, -pi, 's'), (68, 0.0, 'o')], f)),)
    s = 0.8 if f < 63 else 1.0
    sc['tslat'] = (s, 1.0, s)
    sc['core'] = uni(curve([(62, 0.02, 's'), (67, 1.0, 'o')], f))
    sc['hot'] = uni(curve([(64, 0.02, 's'), (69, 1.15, 'o'), (71, 1.0, 's')], f))
    sc['white'] = uni(curve([(66, 0.02, 's'), (70, 1.2, 'o'), (72, 1.0, 's')], f))
    for i in range(3):
        sc['pulse%d' % i] = uni(1.0) if f >= 68 else GONE
    for i in range(2):
        sc['arc%d' % i] = GONE if f < 68 + i or f in (70, 71) else uni(1.0)
    return fk, planted, sc

UNIT = dict(
    slug='orbital_relay_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/orbital_relay_dome_idle.png',
    describe='a round armoured command dome with an orbital uplink tower, the upgraded main base of a machine faction: an octagonal navy blue base on a grey kerb with a dark grille door behind a grey sill, grey armoured housings with a black-and-yellow hazard band, navy side blocks with yellow caps, and eight chunky riveted yellow straps on grey clawed feet at its corners; on a grey riveted collar a smooth dome of large riveted navy blue and yellow armour plates with round glowing cyan lamps and glowing cyan zigzag lines in the plate joints, between eight grey ribs that rise from small hooded dormers with glowing cyan slats; on top a grey bolted ring and a stepped grey steel tower with four fins, cyan slat panels and a four-pronged crown around a glowing cyan emitter',
    paint_style='heavy worn riveted armour plating in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes on the sill and the housings, scratches, chipped paint and rust streaks at plate edges, dark grilles, glowing cyan lamps, slats, conduits and emitter.',
    paint_notes={v: 'The dome carries only the plates, round lamps and zigzag lines the render shows: add no windows, hatches or extra lamps.' for v in ('side', 'back', 'top')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
