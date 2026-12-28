"""Foundry Core Dome (automaton_directorate main base, footprint 5 x 5 cells = 5 x 5 m): an octagonal armoured base
with a door on each axis face and a yellow plate on each diagonal face, eight yellow buttresses on clawed feet at
its corners, and on it a faceted dome of eight plated gores between eight yellow ribs that meet at a steel ring
round the open furnace mouth, where a grate lies over the glowing melt. The front (+X) gore carries a searchlight,
the rear one a dish and two rods; the buttresses carry sparking pipe stubs and antenna spikes.
Run: ../../kit/unit.sh buildings/foundry_core_dome stills clip=Idle clip=Construct

The model is symmetric about the XZ plane, so the mirrored side paint view fits both flanks. Everything that lights
up is a constant emissive material, so the clips work with bones alone: the melt grows out of the dark furnace
floor, lamps sink into their housings, tips and arcs shrink into their carriers."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.64, 0.65, 0.66); STEEL_D = L(0.27, 0.28, 0.31)
NAVY = L(0.22, 0.32, 0.52); NAVY_L = L(0.33, 0.44, 0.64); NAVY_D = L(0.14, 0.20, 0.34)
YEL = L(0.88, 0.65, 0.15); YEL_L = L(0.95, 0.76, 0.30); YEL_D = L(0.62, 0.44, 0.10)
BLACK = L(0.08, 0.08, 0.09); SOOT = L(0.13, 0.11, 0.10)
PLATE, STEELM, GLOWM, ARCM, FIRE, FIREHOT, AMBERM = range(7)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.3),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.22, 0.74, 1.0), emit=1.1, rough=0.3),          # cyan tips, lens, conduits
    dict(name='Arc', color=L(0.70, 0.93, 1.0), emit=1.5, rough=0.3),           # sparks at the pipe stubs
    dict(name='Fire', color=L(0.98, 0.36, 0.07), emit=0.9, rough=0.4),         # the melt under the grate
    dict(name='FireHot', color=L(1.0, 0.66, 0.20), emit=1.3, rough=0.4),       # its hot heart
    dict(name='Amber', color=L(1.0, 0.60, 0.16), emit=1.0, rough=0.3),         # door lights
]
D45 = pi / 4
T8 = sqrt(2) - 1                 # tan(22.5 deg): half a face of an octagon of apothem 1
C8 = 1 / cos(pi / 8)             # corner radius of an octagon of apothem 1

def rad(a): return V((cos(a), sin(a), 0))
def tanv(a): return V((-sin(a), cos(a), 0))
def FA(k): return k * D45                 # angle of face k (0 = front, +X)
def CA(j): return (j + 0.5) * D45         # angle of corner j, between faces j and j + 1

def FP(ap, k, lat, z):
    """Point on face k of an octagon of apothem ap, lat metres along the face from its middle, at height z."""
    return P(ap, FA(k), z) + tanv(FA(k)) * lat

# ------------------------------------------------------------------ dimensions (metres)
KERB = 2.18                       # apothem of the kerb
WZ0, WZ1, WA0, WA1 = 0.18, 0.96, 2.00, 1.925   # wall: heights and apothems of its battered face
DECK = 1.02
DOME = [(1.80, 0.98), (1.79, 1.30), (1.70, 1.60), (1.54, 1.85), (1.38, 2.03)]   # (apothem, z) of the dome's faces
RING = (1.20, 1.46, 2.14)         # furnace ring: inner radius, outer radius, top
MELT_Z = 1.905
FOOT_R = 2.605                    # tip of a buttress foot; the four feet next to the axes define the 5 m footprint
BUTT0, BUTT1 = (2.30, 0.20), (2.10, 1.18)   # (radius, z) of a buttress's axis
PIPES, SPIKES = (0, 3, 4, 7), (1, 2, 5, 6)  # corners whose buttress carries a pipe stub / an antenna spike
TIP = {}                          # corner -> the glowing tip's place

def wall_ap(z):
    return WA0 + (WA1 - WA0) * (z - WZ0) / (WZ1 - WZ0)

def dome_seg(z):
    for (a0, z0), (a1, z1) in zip(DOME, DOME[1:]):
        if z <= z1:
            return a0, z0, a1, z1
    return DOME[-2] + DOME[-1]

def dome_ap(z):
    a0, z0, a1, z1 = dome_seg(z)
    return a0 + (a1 - a0) * (z - z0) / (z1 - z0)

def dome_n(k, z):
    """Outward normal of gore k at height z."""
    a0, z0, a1, z1 = dome_seg(z)
    return (rad(FA(k)) * (z1 - z0) + Z * (a0 - a1)).normalized()

def DP(k, lat, z, off=0.0):
    """Point on the outside of gore k, off metres out along the normal."""
    return FP(dome_ap(z), k, lat, z) + dome_n(k, z) * off

def butt_axis(j, t):
    (r0, z0), (r1, z1) = BUTT0, BUTT1
    return P(r0 + (r1 - r0) * t, CA(j), z0 + (z1 - z0) * t)

# ------------------------------------------------------------------ bones
UP = Z * 0.3
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('drum', (0, 0, 0.12), (0, 0, 0.5), 'root')
bone('glow', (0, 0, MELT_Z), (0, 0, MELT_Z + 0.1), 'drum')
bone('hot', (0, 0, MELT_Z + 0.012), (0, 0, MELT_Z + 0.1), 'glow')
bone('rods', (-1.33, 0, 2.10), (-1.33, 0, 2.4), 'drum')
bone('zap', (0, 0, 0.55), (0, 0, 0.85), 'root')
for k in range(8):
    bone('wall%d' % k, FP(1.93, k, 0, 0.20), FP(1.93, k, 0, 0.5), 'root')
    if k % 2 == 0:
        bone('dlamp%d' % k, FP(2.10, k, 0, 0.84), FP(2.20, k, 0, 0.84), 'wall%d' % k)
    bone('gore%d' % k, FP(1.70, k, 0, 1.0), FP(1.70, k, 0, 1.3), 'root')
for j in range(8):
    bone('butt%d' % j, butt_axis(j, 0), butt_axis(j, 0.4), 'root')
    bone('top%d' % j, butt_axis(j, 0.97), butt_axis(j, 0.97) + UP, 'butt%d' % j)
    TIP[j] = butt_axis(j, 1) + (Z * 0.33 + tanv(CA(j)) * (0.20 if j % 2 == 0 else -0.20) if j in PIPES else Z * 0.74)
    bone('tglow%d' % j, TIP[j], TIP[j] + Z * 0.05, 'top%d' % j)
    if j in PIPES:
        bone('arc%d' % j, TIP[j], TIP[j] + Z * 0.05, 'top%d' % j)
    bone('rib%d' % j, P(2.0, CA(j), 1.0), P(2.0, CA(j), 1.3), 'root')
LENS_D = (rad(0) * 0.88 + Z * 0.20).normalized()
LENS_P = DP(0, 0, 1.72, 0.12) + LENS_D * 0.34
bone('lens', LENS_P - LENS_D * 0.08, LENS_P, 'gore0')
DISH_B = DP(4, 0, 1.78, -0.02)
bone('dish', DISH_B, DISH_B + UP, 'gore4')

# ------------------------------------------------------------------ helpers
def facet(b, prof, k, bone, color, sub=6, w=1.0, mat=0):
    """A flat-faced solid on face k of the octagon: the closed cross-section prof [(apothem, z), ...] swept across
    the face, w of the face's width wide (the width follows the apothem, so a gore narrows upward).
    color is a linear RGB tuple or fn(t along the cross-section, -1..1 across the face, position)."""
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

def placed(b, n0, M):
    """Moves the vertices made since the builder had n0 vertices by the matrix M (for lathed parts off the axis)."""
    for v in list(b.bm.verts)[n0:]:
        v.co = M @ v.co

def bolt(b, p, nrm, bone, r, color, mat=0):
    """A cheap bolt head."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=3, mat=mat)

def slats(b, c, along, nrm, slope, half, rows, bone):
    """Dark louvre slats lying on a box top: centre c, `half` long along `along`, spaced along `slope`."""
    for i in range(rows):
        p = c + slope * (i - (rows - 1) / 2) * 0.062
        box(b, p - along * half, p + along * half, 0.019, 0.012, bone, BLACK, nrm, e=5, n=8, mat=STEELM)

# ------------------------------------------------------------------ model
def kerb_col(t, th, co):
    return mix(STEEL_D, STEEL, ss(0.02, 0.2, co.z)) if hypot(co.x, co.y) > 1.9 else SOOT

def wall_col(t, u, co):
    if co.z > WZ1 - 0.01:
        return STEEL
    return mix(NAVY_D, NAVY, ss(0.2, 0.6, co.z))

def gore_col(k):
    def f(t, u, co):
        if dome_ap(co.z) - co.dot(rad(FA(k))) > 0.03:     # the inside
            return STEEL_D
        if k % 2:      # yellow gore with a blue band below
            return mix(NAVY, NAVY_D, ss(1.3, 1.0, co.z)) if co.z < 1.44 else mix(YEL, YEL_D, ss(1.9, 2.03, co.z))
        return YEL_D if abs(u) > 0.9 and co.z < 1.62 else mix(NAVY, NAVY_L, ss(1.4, 2.0, co.z))
    return f

def base(b):
    """Kerb, foundation, the clawed feet and the kerb teeth: what stands before construction starts."""
    lathe(b, [(0.012, 0), (KERB, 0), (KERB, 0.19), (KERB - 0.04, 0.23), (0.012, 0.23)], 'root', kerb_col, n=16, a0=pi / 8, sides=8)
    for j in range(8):
        c = CA(j)
        b.tube([P(2.05, c, 0.19), P(2.38, c, 0.18), P(FOOT_R, c, 0.132)], [(0.29, 0.17), (0.28, 0.16), (0.22, 0.105)], 'root',
               lambda t, th, co: mix(STEEL, STEEL_L, ss(0.0, 0.12, co.z)) if co.z < 0.15 else NAVY, n=16, up=Z, e=6, capk=0.03)
    for k in range(8):
        for s in (-1, 1):
            lat = s * (0.52 if k % 2 == 0 else 0.30)
            box(b, FP(2.10, k, lat, 0.135), FP(2.36, k, lat, 0.135), 0.085, 0.13, 'root', edge(STEEL, STEEL_L), Z, e=7, n=12, mat=STEELM, bev=0.15)

def walls(b):
    for k in range(8):
        bn = 'wall%d' % k
        facet(b, [(1.86, WZ0), (WA0, WZ0), (WA1, WZ1), (1.95, WZ1 + 0.02), (1.95, 1.04), (1.86, 1.04)], k, bn, wall_col)
        if k % 2 == 0:     # door: two posts, a lintel, the leaf, amber lights
            a = FA(k)
            for s in (-1, 1):
                box(b, FP(2.07, k, s * 0.37, 0.21), FP(2.02, k, s * 0.37, 0.80), 0.07, 0.11, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM)
                box(b, FP(2.165, k, s * 0.37, 0.42), FP(2.155, k, s * 0.37, 0.52), 0.02, 0.012, 'dlamp%d' % k, BLACK, rad(a), e=5, n=8, mat=AMBERM)
            box(b, FP(2.06, k, -0.47, 0.84), FP(2.06, k, 0.47, 0.84), 0.13, 0.075, bn, edge(STEEL, STEEL_L), Z, e=7, n=12, mat=STEELM, bev=0.15)
            box(b, FP(2.03, k, 0, 0.21), FP(2.0, k, 0, 0.78), 0.31, 0.05, bn, STEEL_D, rad(a), e=8, n=12, mat=STEELM, bev=0.05)
            box(b, FP(2.035, k, 0, 0.23), FP(2.005, k, 0, 0.76), 0.012, 0.055, bn, BLACK, rad(a), e=5, n=8, mat=STEELM)
            box(b, FP(2.195, k, -0.13, 0.84), FP(2.195, k, 0.13, 0.84), 0.012, 0.028, 'dlamp%d' % k, BLACK, Z, e=5, n=8, mat=AMBERM)
        else:              # yellow plate with bolts, two low vents, two glowing conduits
            z = 0.63
            box(b, FP(wall_ap(z) + 0.03, k, -0.40, z), FP(wall_ap(z) + 0.03, k, 0.40, z), 0.045, 0.24, bn, edge(YEL, YEL_D, 0.85), Z, e=8, n=12, bev=0.3)
            for s in (-1, 1):
                for dz in (-0.17, 0.17):
                    bolt(b, FP(wall_ap(z + dz) + 0.075, k, s * 0.33, z + dz), rad(FA(k)), bn, 0.022, STEEL_L)
                box(b, FP(wall_ap(0.29) + 0.01, k, s * 0.42, 0.29) - tanv(FA(k)) * 0.07, FP(wall_ap(0.29) + 0.01, k, s * 0.42, 0.29) + tanv(FA(k)) * 0.07,
                    0.02, 0.045, bn, STEEL_D, Z, e=6, n=8, mat=STEELM)
                pts = [FP(wall_ap(zz) + 0.016, k, s * (0.50 + dx), zz) for dx, zz in ((-0.035, 0.42), (0.035, 0.50), (-0.035, 0.58), (0.035, 0.66), (-0.02, 0.74))]
                b.tube(pts, [0.016] * 5, 'zap', BLACK, n=5, mat=GLOWM)

def buttresses(b):
    for j in range(8):
        c, bn, tn = CA(j), 'butt%d' % j, 'top%d' % j
        out = (rad(c) + Z * 0.2).normalized()
        box(b, butt_axis(j, 0), butt_axis(j, 1), 0.25, 0.17, bn, edge(YEL, YEL_D, 0.8), rad(c), e=7, n=16, k=3, bev=0.2)
        p = butt_axis(j, 0.62) + out * 0.165
        box(b, p - Z * 0.13, p + Z * 0.13, 0.16, 0.022, bn, edge(STEEL, STEEL_L), rad(c), e=7, n=12, mat=STEELM, bev=0.2)
        for sx in (-1, 1):
            for t in (0.15, 0.36):
                bolt(b, butt_axis(j, t) + out * 0.172 + tanv(c) * 0.17 * sx, out, bn, 0.024, STEEL_L)
            for dz in (-0.09, 0.09):
                bolt(b, p + out * 0.022 + tanv(c) * 0.11 * sx + Z * dz, out, bn, 0.018, STEEL_L, mat=STEELM)
        top = butt_axis(j, 1)
        box(b, top - Z * 0.03, top + Z * 0.05, 0.20, 0.15, bn, edge(STEEL, STEEL_L), rad(c), e=7, n=12, mat=STEELM, bev=0.15)
        cyl(b, top + Z * 0.04, top + Z * 0.10, 0.085, tn, STEEL_D, rad(c), n=10, mat=STEELM)
        tip = TIP[j]
        if j in PIPES:     # a bent pipe stub with a glowing mouth and a spark
            side = (tip - top - Z * 0.33).normalized()
            b.tube([top + Z * 0.08, top + Z * 0.24, top + Z * 0.32 + side * 0.06, tip], [0.05] * 4, tn, edge(STEEL, STEEL_L, 0.6),
                   n=8, k=8, mat=STEELM, capk=0.05)
            cyl(b, tip - side * 0.05, tip + side * 0.012, 0.062, tn, STEEL_D, Z, n=10, mat=STEELM)
            b.blob(tip + side * 0.02, Z * 0.045, 0.045, 0.03, 'tglow%d' % j, BLACK, up=side, n=8, k=5, mat=GLOWM)
            zig = [tip + side * 0.03, tip + side * 0.10 + Z * 0.07, tip + side * 0.15 + Z * 0.01 - rad(c) * 0.05, tip + side * 0.23 + Z * 0.10, tip + side * 0.27 + Z * 0.04 + rad(c) * 0.04]
            b.tube(zig, [0.006, 0.009, 0.009, 0.008, 0.004], 'arc%d' % j, BLACK, n=5, mat=ARCM)
        else:              # an antenna spike with a glowing tip
            b.tube([top + Z * 0.09, top + Z * 0.20, tip - Z * 0.02], [0.05, 0.03, 0.012], tn, STEEL, n=8, mat=STEELM, capk=0.1)
            b.blob(tip, Z * 0.045, 0.034, 0.034, 'tglow%d' % j, BLACK, n=8, k=5, mat=GLOWM)

def furnace(b):
    """The drum with the deck round it, the ring, the melt and the grate."""
    lathe(b, [(1.15, 0.96), (1.90, 0.96), (1.90, DECK), (1.15, DECK)], 'drum', STEEL_D, n=16, a0=pi / 8, sides=8, mat=STEELM)
    lathe(b, [(0.012, 0.12), (1.21, 0.12), (1.21, 1.90), (0.012, 1.90)], 'drum', lambda t, th, co: SOOT if co.z > 1.5 else STEEL_D, n=32, mat=STEELM)
    r0, r1, zt = RING
    lathe(b, [(r0, 1.90), (r0, zt - 0.04), (r0 + 0.05, zt), (r1 - 0.05, zt), (r1, zt - 0.05), (r1, 1.93)], 'drum',
          lambda t, th, co: mix(STEEL, STEEL_L, ss(2.0, 2.14, co.z)), n=48, mat=STEELM)
    for i in range(16):
        bolt(b, P(1.33, i * pi / 8, zt), Z, 'drum', 0.026, STEEL_L, mat=STEELM)
    lathe(b, [(0.012, MELT_Z), (1.19, MELT_Z), (1.19, MELT_Z + 0.008), (0.012, MELT_Z + 0.008)], 'glow', BLACK, n=32, mat=FIRE)
    lathe(b, [(0.012, MELT_Z + 0.010), (0.60, MELT_Z + 0.010), (0.56, MELT_Z + 0.018), (0.012, MELT_Z + 0.018)], 'hot', BLACK, n=24, mat=FIREHOT)
    lathe(b, [(0.93, 1.93), (1.05, 1.93), (1.05, 2.04), (0.93, 2.04)], 'drum', STEEL, n=8, a0=pi / 8, sides=8, mat=STEELM)
    for k in range(4):     # spokes from the grate frame to the ring
        a = D45 + k * 2 * D45
        box(b, P(1.03, a, 2.0), P(1.23, a, 2.05), 0.075, 0.04, 'drum', STEEL, Z, e=7, n=8, mat=STEELM)
    for i in range(9):     # grate bars
        x = -0.8 + 0.2 * i
        hl = min(0.95, 0.93 * sqrt(2) - abs(x))
        box(b, (x, -hl, 1.985), (x, hl, 1.985), 0.05, 0.03, 'drum', mix(STEEL_D, STEEL, 0.4), Z, e=6, n=8, mat=STEELM, bev=0.1)
    # two rods on the ring at the back
    for x, h in ((-1.26, 0.55), (-1.40, 0.82)):
        cyl(b, (x, 0, 2.12), (x, 0, 2.20), 0.035, 'rods', STEEL_D, V((1, 0, 0)), n=8, mat=STEELM)
        b.tube([(x, 0, 2.18), (x, 0, 2.14 + h)], [0.02, 0.011], 'rods', STEEL, n=6, mat=STEELM, capk=0.3)

def ribs(b):
    for j in range(8):
        c, bn = CA(j), 'rib%d' % j
        ctrl = [(a * C8 + 0.025, z) for a, z in DOME] + [(1.38, 2.165), (1.27, 2.175)]
        ctrl[0] = (ctrl[0][0], 0.99)
        pts = cr([V((r, z)) for r, z in ctrl], 11)
        path = [P(p.x, c, p.y) for p in pts]
        b.tube(path, [(0.165, 0.085)] * 9 + [(0.16, 0.065), (0.15, 0.045)], bn, edge(YEL, YEL_L, 0.8), n=12, up=rad(c), e=7, capk=0.03)
        for i in (1, 3, 5, 7):
            tg = (path[i + 1] - path[i - 1]).normalized()
            nrm = (rad(c) - tg * rad(c).dot(tg)).normalized()
            for sx in (-1, 1):
                bolt(b, path[i] + nrm * 0.082 + tanv(c) * 0.12 * sx, nrm, bn, 0.024, STEEL_L)

def vent(b, k, z0, z1, a, h, bn, rows=3):
    """A grey louvre box lying on gore k from height z0 to z1, a wide (half) and 2 h thick."""
    zm = (z0 + z1) / 2
    n = dome_n(k, zm)
    p0, p1 = DP(k, 0, z0, h * 0.5), DP(k, 0, z1, h * 0.5)
    box(b, p0, p1, a, h, bn, edge(STEEL, STEEL_L), n, e=7, n=16, mat=STEELM, bev=0.2)
    slope = (p1 - p0).normalized()
    slats(b, (p0 + p1) / 2 + n * h, tanv(FA(k)), n, slope, a * 0.68, rows, bn)

def gores(b):
    zs = (0.98, 1.14, 1.30, 1.43, 1.45, 1.60, 1.73, 1.85, 1.95, 2.03)
    prof = [(dome_ap(z), z) for z in zs] + [(dome_ap(z) - 0.06, z) for z in reversed(zs)]
    for k in range(8):
        bn, a = 'gore%d' % k, FA(k)
        facet(b, prof, k, bn, gore_col(k), sub=8, w=0.95)
        if k % 2:          # yellow gore: grille above, hatch below
            n = dome_n(k, 1.76)
            c = DP(k, 0, 1.76, 0.015)
            box(b, c - tanv(a) * 0.27, c + tanv(a) * 0.27, 0.085, 0.035, bn, edge(STEEL, STEEL_L), n, e=7, n=12, mat=STEELM, bev=0.3)
            box(b, c + n * 0.03 - tanv(a) * 0.20, c + n * 0.03 + tanv(a) * 0.20, 0.05, 0.012, bn, BLACK, n, e=6, n=8, mat=STEELM)
            n = dome_n(k, 1.2)
            box(b, DP(k, 0, 1.03, 0.01), DP(k, 0, 1.36, 0.01), 0.19, 0.03, bn, STEEL_D, n, e=8, n=12, mat=STEELM, bev=0.1)
            for s in (-1, 1):
                box(b, DP(k, s * 0.22, 1.0, 0.03), DP(k, s * 0.22, 1.40, 0.03), 0.045, 0.06, bn, edge(STEEL, STEEL_L), n, e=7, n=8, mat=STEELM)
            box(b, DP(k, -0.27, 1.41, 0.04), DP(k, 0.27, 1.41, 0.04), 0.05, 0.06, bn, edge(STEEL, STEEL_L), n, e=7, n=8, mat=STEELM)
            slats(b, DP(k, 0, 1.19, 0.04), tanv(a), n, (DP(k, 0, 1.3) - DP(k, 0, 1.1)).normalized(), 0.15, 3, bn)
        else:              # blue gore: louvre boxes; searchlight in front, dish at the back
            vent(b, k, 1.04, 1.40, 0.20, 0.085, bn, rows=4)
            if k == 0:
                vent(b, k, 1.58, 1.86, 0.19, 0.06, bn, rows=0)
                p = DP(0, 0, 1.72, 0.12)
                cyl(b, p - LENS_D * 0.06, p + LENS_D * 0.30, 0.115, bn, STEEL_D, Z, n=14, mat=STEELM, rings=2)
                cyl(b, p + LENS_D * 0.27, p + LENS_D * 0.36, 0.135, bn, STEEL, Z, n=14, mat=STEELM)
                b.blob(LENS_P + LENS_D * 0.025, LENS_D.orthogonal().normalized() * 0.105, 0.105, 0.04, 'lens', BLACK, up=LENS_D, n=12, k=6, mat=GLOWM)
            elif k == 4:
                vent(b, k, 1.62, 1.86, 0.15, 0.05, bn, rows=0)
                dish(b)
            else:
                vent(b, k, 1.58, 1.88, 0.20, 0.07, bn, rows=3)

def dish(b):
    """A small dish on a mast, turning about the mast."""
    top = DISH_B + Z * 0.50
    cyl(b, DISH_B, top, 0.032, 'dish', STEEL_D, V((1, 0, 0)), n=8, mat=STEELM)
    b.blob(top, Z * 0.05, 0.05, 0.05, 'dish', STEEL, n=8, k=5, mat=STEELM)
    d = V((-0.72, 0, 0.69)).normalized()
    c = top + d * 0.03
    n0 = len(b.bm.verts)
    lathe(b, [(0.012, 0.0), (0.17, 0.035), (0.27, 0.115), (0.255, 0.125), (0.16, 0.06), (0.012, 0.03)], 'dish',
          lambda t, th, co: STEEL_D if t > 0.5 else STEEL_L, n=16, mat=STEELM)
    placed(b, n0, Matrix.Translation(c) @ Z.rotation_difference(d).to_matrix().to_4x4())
    cyl(b, c + d * 0.03, c + d * 0.27, 0.013, 'dish', STEEL_D, V((0, 1, 0)), n=6, mat=STEELM)
    b.blob(c + d * 0.29, d * 0.035, 0.035, 0.035, 'dish', BLACK, n=8, k=5, mat=GLOWM)

def build(b):
    base(b)
    walls(b)
    buttresses(b)
    furnace(b)
    ribs(b)
    gores(b)

# ------------------------------------------------------------------ clips
WALLS = ['wall%d' % k for k in range(8)]
BUTTS = ['butt%d' % j for j in range(8)]
TOPS = ['top%d' % j for j in range(8)]
TGLOW = ['tglow%d' % j for j in range(8)]
ARCS = ['arc%d' % j for j in PIPES]
RIBS = ['rib%d' % j for j in range(8)]
GORES = ['gore%d' % k for k in range(8)]
DLAMPS = ['dlamp%d' % k for k in (0, 2, 4, 6)]
MOVED = GORES + DLAMPS + ['lens']
SCALED = GORES + WALLS + BUTTS + TOPS + TGLOW + ARCS + RIBS + ['drum', 'glow', 'hot', 'rods', 'zap', 'dish']
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

IDLE = 48
# sparks: (first frame, last frame, turn about the vertical in degrees); every arc is on, unturned, at the loop point
ARC_ON = {0: ((0, 2, 0), (13, 16, 70), (30, 32, -50), (47, 48, 0)), 3: ((0, 1, 0), (8, 10, -80), (22, 25, 40), (46, 48, 0)),
          4: ((0, 3, 0), (18, 20, 60), (35, 38, -30), (47, 48, 0)), 7: ((0, 1, 0), (5, 7, -60), (26, 29, 90), (41, 43, 30), (47, 48, 0))}

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['dish'] = (Rz(w),)                                   # one turn per loop
    s = 1 + 0.22 * sin(2 * w)                               # the melt's heart breathes twice per loop
    sc['hot'] = (s, 1.0, s)
    sc['zap'] = (1.0, 1 + 0.07 * sin(3 * w), 1.0)           # the conduits crawl
    for j in range(8):
        ph = j * 2.4
        sc['tglow%d' % j] = uni(1 + 0.28 * (sin(2 * w + ph) - sin(ph)))
    for j, on in ARC_ON.items():
        n = 'arc%d' % j
        sc[n] = GONE
        for f0, f1, deg in on:
            if f0 <= f <= f1:
                sc[n] = uni(1.0 if deg == 0 else 0.8 + 0.07 * ((f * 7 + j * 3) % 5))
                fk[n] = (Rz(radians(deg)),)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that grows from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k in range(8):                                      # walls go up round the base, the furnace drum inside them
        sc['wall%d' % k] = (1.0, grow(f, 1 + k, 8), 1.0)
    sc['drum'] = (1.0, curve([(3, 0.05, 's'), (20, 1.0, 's')], f), 1.0)
    for j in range(8):
        sc['butt%d' % j] = (1.0, grow(f, 11 + 1.2 * j, 8), 1.0) if f > 11 + 1.2 * j else GONE
        sc['rib%d' % j] = uni(grow(f, 24 + 1.3 * j, 9))
        t = 56 + 0.8 * j
        sc['top%d' % j] = (1.0, grow(f, t, 5), 1.0) if f > t else GONE
        sc['tglow%d' % j] = uni(curve([(t + 5, 0.02, 's'), (t + 7, 1.3, 'o'), (t + 9, 1.0, 's')], f))
    for i, k in enumerate((0, 4, 2, 6, 1, 5, 3, 7)):        # gores rise out of the deck, the blue ones first
        t = 36 + 2.0 * i
        sc['gore%d' % k] = GONE if f < 30 else uni(1.0)     # they wait inside the base once its walls and deck stand
        fk['gore%d' % k] = (I4, (0, 0, curve([(t, -1.02, 's'), (t + 7, 0.015, 'o'), (t + 9, 0.0, 's')], f)))
    sc['dish'] = uni(grow(f, 57, 5))
    sc['rods'] = (1.0, grow(f, 55, 5), 1.0) if f > 55 else GONE
    fk['lens'] = (I4, tuple(LENS_D * -0.10 * curve([(60, 1, 's'), (63, 0, 'o')], f)))
    for i, k in enumerate((0, 2, 4, 6)):
        fk['dlamp%d' % k] = (I4, tuple(rad(FA(k)) * -0.06 * curve([(58 + i, 1, 's'), (60 + i, 0, 'o')], f)))
    sc['zap'] = uni(1.0) if f >= 62 and f not in (64, 65) else GONE
    g = curve([(56, 0.02, 's'), (66, 1.0, 'o')], f)         # the melt spreads over the furnace floor, then its heart
    sc['glow'] = (g, 1.0, g)
    h = curve([(62, 0.02, 's'), (68, 1.12, 'o'), (71, 1.0, 's')], f)
    sc['hot'] = (h, 1.0, h)
    for i, j in enumerate(PIPES):                           # the first sparks
        t = 64 + i
        sc['arc%d' % j] = GONE if f < t or f in (t + 2, t + 3) else uni(1.0)
    return fk, planted, sc

UNIT = dict(
    slug='foundry_core_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/foundry_core_dome_idle.png',
    describe='a wide low armoured foundry dome, the main base of a machine faction: an octagonal navy blue base with grey steel door frames, yellow armour plates and grey kerb blocks, eight chunky yellow buttresses on blue and grey clawed feet at its corners, and on it a faceted dome of blue and yellow armour panels with grey louvre vent boxes between eight thick riveted yellow ribs, which meet at a grey steel ring around an open furnace mouth with a dark grate over glowing orange molten metal; a searchlight with a cyan lens on the front, a small dish and two rods at the back, bent pipe stubs and antenna spikes with glowing cyan tips on the buttresses',
    paint_style='heavy worn riveted armour plating in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes at plate edges, scratches, chipped paint and rust streaks, dark louvre slats, glowing orange furnace and amber door lights, glowing cyan lens, conduits and tips.',
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
