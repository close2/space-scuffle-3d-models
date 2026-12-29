"""Fortress Bunker Dome (automaton_directorate defence building, footprint 3 x 3 cells = 3 x 3 m): a low plated dome
on a sixteen-sided wall with buttress blocks, four yellow ribs with navy clamps, four glowing firing slits (front,
back and both flanks) with a short gun barrel in each, and a flat roof with a hazard ring, two hatches, two vent
grilles, an antenna box and lamps.
Run: ../../kit/unit.sh buildings/fortress_bunker_dome stills clip=Idle clip=Construct

The catalog gives the building no weapon of its own (it is a garrison bunker: the passengers fire out of it), so the
four `fx_muzzle*` marker bones sit at the tips of the slit guns, where the garrison's shots leave.
Glow materials are constant, so the clips work with bones alone: a slit's glowing pane shrinks into the dark recess
wall, a lens sinks into its housing, the scanning beads and the arcs shrink to a point inside the dome."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.50, 0.51, 0.52); STEEL_L = L(0.66, 0.67, 0.67); STEEL_D = L(0.30, 0.31, 0.33)
STONE = L(0.42, 0.43, 0.44); STONE_D = L(0.27, 0.28, 0.30)
NAVY = L(0.20, 0.33, 0.55); NAVY_L = L(0.33, 0.46, 0.66); NAVY_D = L(0.13, 0.20, 0.34)
YEL = L(0.86, 0.64, 0.15); YEL_D = L(0.60, 0.43, 0.10); BLACK = L(0.07, 0.07, 0.08)
DARK = L(0.11, 0.13, 0.16)
PLATE, STEELM, GLOWM, HOT = range(4)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.25, 0.80, 1.0), emit=1.1, rough=0.3),       # slit panes, lenses
    dict(name='GlowHot', color=L(0.72, 0.94, 1.0), emit=1.5, rough=0.3),    # scanning beads and arcs
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
WALL_R, WALL_Z = 1.44, 0.34      # apothem and top of the sixteen-sided wall; the buttress blocks reach 1.5
Z0, Z1 = 0.32, 0.88              # foot and top of the dome shell
EA, EB, EZ = 1.28, 0.833, 0.20   # the dome is an ellipsoid: horizontal and vertical semi-axis, centre height
SL0, SL1 = 0.482, 0.598          # firing slit
REC = 0.07                       # depth of the slit recess
ROOF_R, ROOF_Z = 0.80, 0.915     # roof disc
RIBS = (32, 148, 212, 328)       # rib directions, degrees
RIB_H = 8                        # rib half-width, degrees
# shell sectors between the ribs: (start, end, has a slit)
SHELLS = ((-24, 24, True), (40, 62, False), (62, 118, True), (118, 140, False),
          (156, 204, True), (220, 242, False), (242, 298, True), (298, 320, False))
SLITS = (0, 2, 4, 6)             # the shell sectors with a slit; slit j looks along j * 90 degrees
MUZZLE = ('fx_muzzle', 'fx_muzzle_1', 'fx_muzzle_2', 'fx_muzzle_3')
ROOF_GEAR = dict(hatch0=(-0.35, -0.20), hatch1=(0.25, -0.22), vent0=(-0.32, 0.27), vent1=(0.25, 0.17), ant=(0.0, -0.50))
ROOF_LAMPS = ((-0.57, -0.12, 0.05), (-0.16, 0.56, 0.05), (0.04, 0.61, 0.02), (0.52, 0.22, 0.02))

def R(z):
    """Radius of the dome surface at height z."""
    return EA * sqrt(max(0.0, 1 - ((z - EZ) / EB) ** 2))

def dn(a, z):
    """Outward normal of the dome at angle a and height z."""
    return V((cos(a) * R(z) / EA ** 2, sin(a) * R(z) / EA ** 2, (z - EZ) / EB ** 2)).normalized()

def dp(a, z, off=0.0):
    """Point on the dome at angle a and height z, lifted off along the normal."""
    return P(R(z), a, z) + dn(a, z) * off

def rc(z):
    """Radius of the back wall of the slit recess."""
    return R(SL0) - REC + (R(SL1) - R(SL0)) * (z - SL0) / (SL1 - SL0)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('frame', (0, 0, 0.30), (0, 0, 0.50), 'root')
bone('roof', (0, 0, 0.86), (0, 0, 0.96), 'root')
for n, (x, y) in ROOF_GEAR.items():
    bone(n, (x, y, 0.905), (x, y, 1.0), 'roof')
bone('rlamps', (0, 0, 0.90), (0, 0, 0.97), 'roof')
for i, a in enumerate(RIBS):
    bone('rib%d' % i, P(1.22, a * D, 0.32), P(1.34, a * D, 0.32), 'root')
for i, (a0, a1, slit) in enumerate(SHELLS):
    am = (a0 + a1) / 2 * D
    bone('sh%d' % i, P(R(0.6) - 0.12, am, 0.58), P(R(0.6), am, 0.58), 'root')
bone('flamp', dp(17 * D, 0.435, -0.03), dp(17 * D, 0.435, 0.04), 'sh0')
bone('scan', (0, 0, 0.54), (0, 0, 0.64), 'root')
for j in range(4):
    a = j * pi / 2
    bone('glow%d' % j, P(rc(0.54) - 0.03, a, 0.54), P(rc(0.54) + 0.05, a, 0.54), 'sh%d' % SLITS[j])
    bone('gun%d' % j, P(rc(0.54) - 0.02, a, 0.54), P(rc(0.54) + 0.10, a, 0.54), 'root')
    tip = P(R(0.54) + 0.055, a, 0.54)
    bone(MUZZLE[j], tip, tip + rad(a) * 0.1, 'gun%d' % j)
    bone('arc%d' % j, P(rc(0.54), a, 0.54), P(rc(0.54) + 0.08, a, 0.54), 'root')

# ------------------------------------------------------------------ model
def wall_col(t, th, co):
    h = hsh(round(th / (pi / 8)), round(co.z * 9))
    if hypot(co.x, co.y) < 1.3:   # the ledge and the floor inside the wall
        return mix(STONE_D, STEEL_D, h)
    return mix(mix(STONE_D, STONE, 0.3 + 0.7 * h), STEEL, ss(0.05, 0.30, co.z) * 0.5)

def hazard(th, period):
    return YEL if (th / (period * D)) % 1.0 < 0.5 else BLACK

def shell_col(a0, a1, slit):
    am = (a0 + a1) / 2 * D
    def f(t, th, co):
        d = abs((th - am + pi) % (2 * pi) - pi) / D
        z, r = co.z, hypot(co.x, co.y)
        if r < R(z) - 0.03:                      # the recess and the inside of the plate
            return BLACK if SL0 - 0.01 < z < SL1 + 0.01 else DARK
        grey = mix(STEEL_D, STEEL, 0.45 + 0.55 * hsh(round(th / (8 * D)), round(z * 7)))
        if z < 0.383:
            return NAVY if slit and d < 9 else hazard(th, 8)
        if z < 0.50:
            return NAVY if slit and d < 9 else grey
        if not slit:
            return mix(NAVY, NAVY_D, 0.3 * hsh(round(th / (11 * D)), 3.0))
        if d < 11:
            return NAVY
        return grey if d < 17.5 or z < 0.70 else YEL
    return f

def roof_col(t, th, co):
    r = hypot(co.x, co.y)
    if r > 0.66:
        return hazard(th, 15) if co.z > 0.90 else STEEL_D
    return mix(STEEL, STEEL_L, 0.6 * hsh(round(co.x * 3.2), round(co.y * 3.2)))

def frame_col(t, th, co):
    """The girder frame under the plates: dark steel with lighter hoops and meridians."""
    lit = max(ss(0.6, 0.95, cos(8 * th) ** 2), 0.8 if abs(co.z - 0.60) < 0.02 else 0.0)
    return mix(DARK, STEEL, 0.75 * lit)

def base(b):
    """The wall, its floor, the buttress blocks and the navy plates: what stands before construction starts."""
    lathe(b, [(1.20, 0), (1.40, 0), (WALL_R, 0.05), (WALL_R, 0.22), (1.37, 0.30), (1.24, WALL_Z), (1.20, WALL_Z)], 'root',
          wall_col, n=32, a0=-pi / 16, sides=16)
    lathe(b, [(0.012, 0.29), (1.22, 0.29), (1.22, 0.31), (0.012, 0.31)], 'root', mix(STONE_D, DARK, 0.5), n=32)
    for k in range(4):   # a grey block with a yellow face on each axis: these reach the footprint edge
        a = k * pi / 2
        box(b, P(1.435, a, 0.014), P(1.40, a, 0.40), 0.17, 0.062, 'root', edge(STEEL, STEEL_L), rad(a), e=7, bev=0.12, mat=STEELM)
        box(b, P(1.482, a, 0.07), P(1.452, a, 0.35), 0.105, 0.018, 'root', edge(YEL, YEL_D, 0.8), rad(a), e=7, n=12, bev=0.15)
        for sx in (-1, 1):
            rivet(b, P(1.49, a, 0.11) + tan(a) * 0.075 * sx, rad(a), 'root', 0.015, STEEL_L)
            rivet(b, P(1.465, a, 0.31) + tan(a) * 0.075 * sx, rad(a), 'root', 0.015, STEEL_L)
    for a in RIBS:       # a wide block with a navy plate under each rib
        a = a * D
        box(b, P(1.415, a, 0.014), P(1.36, a, 0.39), 0.21, 0.07, 'root', edge(STEEL, STEEL_L), rad(a), e=7, bev=0.12, mat=STEELM)
        box(b, P(1.468, a, 0.10), P(1.432, a, 0.33), 0.14, 0.018, 'root', edge(NAVY, NAVY_L, 0.8), rad(a), e=7, n=12, bev=0.15)
        for sx in (-1, 1):
            rivet(b, P(1.468, a, 0.215) + tan(a) * 0.10 * sx, rad(a), 'root', 0.016, STEEL_L)
    for k in range(16):  # navy plates on the free wall faces
        a = k * pi / 8
        if k % 4 == 0 or any(abs((a - r * D + pi) % (2 * pi) - pi) < 14 * D for r in RIBS):
            continue
        c = P(WALL_R + 0.004, a, 0.15)
        box(b, c - tan(a) * 0.15, c + tan(a) * 0.15, 0.014, 0.055, 'root', edge(NAVY, NAVY_L, 0.85), Z, e=7, n=12, bev=0.2)
        for sx in (-1, 1):
            rivet(b, c + tan(a) * 0.105 * sx + rad(a) * 0.014, rad(a), 'root', 0.014, STEEL_L)

def shell(b, i, a0, a1, slit):
    """One plated sector of the dome, with the slit recess and its overhanging upper plate."""
    bn = 'sh%d' % i
    low = [(R(z), z) for z in (Z0, 0.380, 0.386, 0.43, 0.476)]
    mid = [(rc(SL0), SL0), (rc(SL1), SL1)] if slit else [(R(0.50), 0.50), (R(0.55), 0.55), (R(0.596), 0.596)]
    up = [(R(z) + 0.014, z) for z in (0.60, 0.65, 0.697, 0.703, 0.76, 0.82, Z1)]
    lathe(b, [(1.12, Z0)] + low + mid + up + [(0.70, Z1)], bn, shell_col(a0, a1, slit), n=round((a1 - a0) / 2), a0=a0 * D, a1=a1 * D)
    am = (a0 + a1) / 2 * D
    offs = (-21, -11.5, 11.5, 21) if slit else (-8, 8)
    for o in offs:   # plate bolts above and below the slit
        for z, lift in ((0.635, 0.014), (0.435, 0.0)) + (((0.80, 0.014),) if slit else ()):
            rivet(b, dp(am + o * D, z, lift), dn(am + o * D, z), bn, 0.016, STEEL_L)
    if slit:         # the small grey tab under the hazard ring
        c = dp(am, 0.835, 0.02)
        box(b, c - tan(am) * 0.07, c + tan(am) * 0.07, 0.035, 0.012, bn, STEEL, dn(am, 0.835), e=6, n=10, mat=STEELM)

def slit_parts(b, j):
    """The three glowing panes of slit j, their mullions, the scanning bead, the gun and an arc."""
    a = j * pi / 2
    half = 21.5
    pane = [(rc(z) + dr, z) for z, dr in ((0.497, 0.001), (0.497, 0.010), (0.585, 0.010), (0.585, 0.001))]
    for c in (-15, 0, 15):
        lathe(b, pane, 'glow%d' % j, BLACK, n=4, a0=a + (c - 6.3) * D, a1=a + (c + 6.3) * D, mat=GLOWM)
    for c in (-7.5, 7.5):   # mullions
        p = P(rc(0.54) + 0.012, a + c * D, 0.54)
        box(b, p - Z * 0.06, p + Z * 0.06, 0.020, 0.016, 'sh%d' % SLITS[j], STEEL_D, rad(a + c * D), e=6, n=8, mat=STEELM)
    bead = [(rc(z) + dr, z) for z, dr in ((0.502, 0.008), (0.502, 0.016), (0.580, 0.016), (0.580, 0.008))]
    lathe(b, bead, 'scan', BLACK, n=2, a0=a - 1.6 * D, a1=a + 1.6 * D, mat=HOT)
    # the gun: a short barrel with a muzzle ring, looking out of the middle pane
    g0, g1 = P(rc(0.54) - 0.02, a, 0.54), P(R(0.54) + 0.055, a, 0.54)
    cyl(b, g0, g1, 0.021, 'gun%d' % j, STEEL_D, Z, n=10, mat=STEELM)
    cyl(b, g1 - rad(a) * 0.045, g1 - rad(a) * 0.004, 0.030, 'gun%d' % j, BLACK, Z, n=10, mat=STEELM)
    cyl(b, g0 + rad(a) * 0.02, g0 + rad(a) * 0.06, 0.034, 'gun%d' % j, STEEL, Z, n=10, mat=STEELM)
    # an arc crawling from the slit over the lower plate
    s = 1 if j % 2 else -1
    pts = [dp(a + s * 12 * D, 0.50, 0.012), dp(a + s * 9 * D, 0.455, 0.016), dp(a + s * 11.5 * D, 0.43, 0.014),
           dp(a + s * 7 * D, 0.40, 0.018), dp(a + s * 9 * D, 0.365, 0.014)]
    b.tube(pts, [0.003, 0.005, 0.005, 0.005, 0.003], 'arc%d' % j, BLACK, n=5, mat=HOT)

def rib(b, i, a):
    """A yellow rib from the wall to the roof with its bolts, the navy clamp on top and the latch at its foot."""
    bn, a = 'rib%d' % i, a * D
    zs = (0.30, 0.38, 0.46, 0.54, 0.62, 0.70, 0.78, 0.84, 0.90)
    def col(t, th, co):
        d = abs((th - a + pi) % (2 * pi) - pi) / D
        return DARK if hypot(co.x, co.y) < R(min(co.z, Z1)) - 0.02 else mix(YEL, YEL_D, 0.8 * ss(RIB_H - 2.5, RIB_H, d))
    lathe(b, [(1.18, 0.30)] + [(R(z) + 0.055, z) for z in zs] + [(0.70, 0.90)], bn, col, n=8, a0=a - RIB_H * D, a1=a + RIB_H * D)
    for s in (-1, 1):
        for z in (0.44, 0.63, 0.70, 0.77):
            rivet(b, dp(a + s * 6 * D, z, 0.055), dn(a + s * 6 * D, z), bn, 0.017, STEEL_L)
    # clamp over the roof edge
    cl = [(0.63, 0.91), (R(0.79) + 0.03, 0.79), (R(0.79) + 0.075, 0.80), (R(0.86) + 0.075, 0.885), (0.80, 0.958), (0.63, 0.958)]
    lathe(b, cl, bn, lambda t, th, co: mix(NAVY, NAVY_L, ss(0.90, 0.96, co.z) * 0.6), n=6, a0=a - 10.5 * D, a1=a + 10.5 * D)
    for s in (-1, 1):
        rivet(b, P(0.70, a + s * 7 * D, 0.958), Z, bn, 0.016, STEEL_L)
        rivet(b, dp(a + s * 7.5 * D, 0.835, 0.075), dn(a, 0.86), bn, 0.016, STEEL_L)
    # latch: a navy plate on the lower rib and two grey lugs at its foot
    lp = [(R(z) + 0.04, z) for z in (0.40, 0.60)] + [(R(z) + 0.085, z) for z in (0.60, 0.50, 0.40)]
    lathe(b, lp, bn, edge(NAVY, NAVY_L, 0.9), n=4, a0=a - 4.6 * D, a1=a + 4.6 * D)
    for s in (-1, 1):
        c = tan(a) * 0.062 * s
        box(b, P(1.38, a, 0.28) + c, P(R(0.50) + 0.11, a, 0.50) + c, 0.050, 0.060, bn, edge(STEEL, STEEL_L), rad(a), e=6, n=12, mat=STEELM)

def roof(b):
    lathe(b, [(0.012, 0.86), (ROOF_R, 0.86), (ROOF_R, 0.905), (0.775, 0.927), (0.665, 0.927), (0.655, ROOF_Z), (0.012, ROOF_Z)], 'roof',
          roof_col, n=96)
    for k in range(6):   # bolts of the hexagonal centre plate
        rivet(b, P(0.20, k * pi / 3, ROOF_Z), Z, 'roof', 0.014, STEEL_L, mat=STEELM)
    for n in ('hatch0', 'hatch1'):
        x, y = ROOF_GEAR[n]
        cyl(b, (x, y, 0.905), (x, y, 0.940), 0.165, n, edge(STEEL, STEEL_L, 0.9), X, n=20, mat=STEELM, bev=0.08)
        cyl(b, (x, y, 0.938), (x, y, 0.958), 0.125, n, STEEL, X, n=20, mat=STEELM, bev=0.15)
        box(b, (x - 0.045, y + 0.02, 0.968), (x + 0.045, y + 0.02, 0.968), 0.012, 0.010, n, STEEL_D, Z, n=8, mat=STEELM)
        for q in range(3):   # hinge and lugs on the rim
            p = V((x, y, 0.945)) + P(0.15, q * 2 * pi / 3 + 0.5, 0)
            box(b, p - Z * 0.008, p + Z * 0.012, 0.022, 0.016, n, STEEL_D, X, n=8, mat=STEELM)
    for n in ('vent0', 'vent1'):
        x, y = ROOF_GEAR[n]
        box(b, (x, y - 0.19, 0.925), (x, y + 0.19, 0.925), 0.115, 0.024, n, edge(STEEL, STEEL_L, 0.85), Z, e=7, mat=STEELM, bev=0.12)
        box(b, (x, y - 0.15, 0.932), (x, y + 0.15, 0.932), 0.078, 0.020, n, BLACK, Z, e=7, n=12, bev=0.1)
        for q in range(6):
            yy = y - 0.125 + 0.05 * q
            box(b, (x - 0.078, yy, 0.951), (x + 0.078, yy, 0.951), 0.012, 0.006, n, STEEL_L, Z, n=8, e=4, mat=STEELM)
    x, y = ROOF_GEAR['ant']   # antenna box with a tall and a short mast
    box(b, (x - 0.10, y, 0.935), (x + 0.10, y, 0.935), 0.075, 0.032, 'ant', edge(STEEL, STEEL_L, 0.85), Z, e=6, mat=STEELM, bev=0.3)
    for dx, top, r in ((-0.04, 1.46, 0.011), (0.045, 1.20, 0.011)):
        cyl(b, (x + dx, y, 0.955), (x + dx, y, 1.05), 0.026, 'ant', STEEL_D, X, n=8, mat=STEELM)
        cyl(b, (x + dx, y, 1.04), (x + dx, y, top), r, 'ant', STEEL, X, n=6, mat=STEELM)
        cyl(b, (x + dx, y, top - 0.05), (x + dx, y, top + 0.01), r * 1.5, 'ant', STEEL_D, X, n=6, mat=STEELM)
    for x, y, r in ROOF_LAMPS:
        lamp(b, (x, y, ROOF_Z + r * 0.5), Z, r, 'roof', 'rlamps', STEEL, GLOWM, mat=STEELM)

def build(b):
    base(b)
    # the girder frame under the plates, seen during Construct
    fz = (0.31, 0.45, 0.59, 0.61, 0.72, 0.81, 0.865)
    lathe(b, [(0.02, 0.31)] + [(R(z) - 0.10, z) for z in fz] + [(0.02, 0.865)], 'frame', frame_col, n=32)
    for i, (a0, a1, slit) in enumerate(SHELLS):
        shell(b, i, a0, a1, slit)
    for j in range(4):
        slit_parts(b, j)
    for i, a in enumerate(RIBS):
        rib(b, i, a)
    roof(b)
    lamp(b, dp(17 * D, 0.435, 0.0), dn(17 * D, 0.435), 0.03, 'sh0', 'flamp', STEEL, GLOWM, mat=STEELM)

# ------------------------------------------------------------------ clips
GUNS = ['gun%d' % j for j in range(4)]
GEAR = list(ROOF_GEAR)
MOVED = ['roof', 'rlamps', 'flamp', 'scan'] + GUNS + ['sh%d' % i for i in range(8)] + ['ant']
SCALED = (['frame', 'scan'] + GEAR + ['rib%d' % i for i in range(4)] + ['sh%d' % i for i in range(8)]
          + ['glow%d' % j for j in range(4)] + ['arc%d' % j for j in range(4)])
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
ARC_ON = {0: ((5, 8), (30, 32)), 1: ((14, 17),), 2: ((22, 24), (40, 43)), 3: ((10, 12), (34, 37))}

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['scan'] = (Rz(19 * D * sin(w)), (0, 0, 0))          # the beads sweep along the slits and back
    for j in range(4):                                     # the guns traverse, each on its own beat
        fk['gun%d' % j] = (Rz(9 * D * sin(w + j * 1.9)), (0, 0, 0))
        s = 1 + 0.05 * sin(2 * w + j * pi / 2)             # the panes breathe
        sc['glow%d' % j] = (s, s, s)
        sc['arc%d' % j] = GONE
        for f0, f1 in ARC_ON[j]:
            if f0 <= f <= f1:
                k = 0.8 + 0.4 * hsh(f, j)
                sc['arc%d' % j] = (k, k, k)
    fk['ant'] = (Ry(1.2 * D * sin(w)) @ Rx(0.9 * D * sin(2 * w)), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72
FRAME_H = 0.56   # the roof's rest height above the floor it starts on

def pop(f, t0, dur=4.0):
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.7, 1.08, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

def construct(f):
    fk, sc = rest()
    up = curve([(2, 0.02, 's'), (17, 1.0, 'o')], f)        # the frame rises out of the floor and lifts the roof
    sc['frame'] = (1.0, up, 1.0)
    fk['roof'] = (I4, (0, 0, -FRAME_H * (1 - up)))
    for i in range(4):
        sc['rib%d' % i] = pop(f, 15 + 3 * i, 7)
    for k, i in enumerate((0, 4, 2, 6, 1, 3, 5, 7)):       # slit plates first, then the plain ones
        t0 = 28 + 2.6 * k
        sc['sh%d' % i] = pop(f, t0, 6)
        a = (SHELLS[i][0] + SHELLS[i][1]) / 2 * D
        fk['sh%d' % i] = (I4, tuple(rad(a) * 0.12 * curve([(t0, 1, 's'), (t0 + 6, 0, 'o')], f)))
    for k, n in enumerate(GEAR):
        sc[n] = pop(f, 44 + 2.2 * k, 4)
    for j in range(4):
        back = curve([(52 + j, 1, 's'), (56 + j, 0, 'o')], f)
        fk['gun%d' % j] = (I4, tuple(rad(j * pi / 2) * -0.17 * back))
        g = curve([(58 + 1.5 * j, 0.02, 's'), (60 + 1.5 * j, 1.1, 'o'), (62.5 + 1.5 * j, 1.0, 's')], f)
        sc['glow%d' % j] = (g, g, g)
        t0 = 64 + j
        fl = 1.0 if f in (t0, t0 + 1, t0 + 3) else 0.02    # an arc strikes as each slit comes on
        sc['arc%d' % j] = (fl, fl, fl)
    fk['rlamps'] = (I4, (0, 0, -0.06 * curve([(58, 1, 's'), (61, 0, 'o')], f)))
    fk['flamp'] = (I4, tuple(dn(17 * D, 0.435) * -0.045 * curve([(62, 1, 's'), (64, 0, 'o')], f)))
    s = curve([(65, 0.02, 's'), (69, 1.0, 'o')], f)
    sc['scan'] = (s, s, s)
    return fk, planted, sc

UNIT = dict(
    slug='fortress_bunker_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/fortress_bunker_dome_idle.png',
    describe='a low wide armoured bunker: a flattened dome of riveted plates in navy blue, grey and yellow on a faceted grey steel wall with buttress blocks, four broad yellow ribs running from the wall up to the roof with navy blue clamps and grey latches, a horizontal firing slit with three glowing cyan panes and a short dark gun barrel on the front, the back and both flanks, black-and-yellow hazard stripes at the foot of the dome, and a flat round grey roof inside a black-and-yellow hazard ring carrying two round hatches, two vent grilles, a small antenna box with two masts and round cyan lamps',
    paint_style='worn riveted steel plates in grey, navy blue and yellow with black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, glowing cyan slit panes and round cyan lamps.',
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
