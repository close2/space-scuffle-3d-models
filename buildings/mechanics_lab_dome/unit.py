"""Mechanics Lab Dome (automaton_directorate building, footprint 3 x 3 cells = 3 x 3 m): a riveted steel drum under
a steel dome with yellow and blue straps, a glowing amber skylight under a spoked lattice on top, six bent yellow
buttresses on blue feet, a blue and yellow door housing with two hydraulic struts in front (+X), cyan portholes on
the flanks and a block with two chimneys at the back.
Run: ../../kit/unit.sh buildings/mechanics_lab_dome stills clip=Idle clip=Construct

Everything that lights up is a constant emissive material, so the clips work with bones alone: a lens sinks into
its housing to go out, a spark shrinks into its lamp, the skylight glass grows out of the centre of its dark floor,
and two brighter panes ('hot') turn under the lattice like a lamp inside the lab."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STONE = L(0.42, 0.42, 0.42); STONE_L = L(0.55, 0.55, 0.54); STONE_D = L(0.27, 0.27, 0.29)
STEEL = L(0.47, 0.49, 0.51); STEEL_L = L(0.64, 0.66, 0.67); STEEL_D = L(0.27, 0.29, 0.32)
NAVY = L(0.22, 0.34, 0.56); NAVY_L = L(0.36, 0.48, 0.68)
YEL = L(0.86, 0.62, 0.14); YEL_D = L(0.62, 0.42, 0.10); BLACK = L(0.08, 0.08, 0.09)
RUST = L(0.44, 0.38, 0.34); RUST_L = L(0.60, 0.52, 0.46); COPPER = L(0.60, 0.38, 0.24)
FLOOR = L(0.10, 0.08, 0.06)
PLATE, STEELM, GLOWM, HOT, GLASS, GLASS_C, GLASS_H, DARK = range(8)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.3),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.25, 0.80, 0.95), emit=1.1, rough=0.3),          # portholes and lamps
    dict(name='Spark', color=L(0.72, 0.94, 1.0), emit=1.5, rough=0.3),          # sparks
    dict(name='Glass', color=L(0.93, 0.66, 0.27), emit=0.7, rough=0.25),       # skylight panes
    dict(name='GlassCentre', color=L(0.96, 0.72, 0.33), emit=0.8, rough=0.25),   # the round pane in the middle
    dict(name='GlassHot', color=L(1.0, 0.78, 0.40), emit=0.95, rough=0.25),     # the two turning brighter panes
    dict(name='Dark', rough=0.7, coat=0.0, metallic=0.2, paint=False),          # skylight floor, chimney bores
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4
SIDES = ((1, 'L'), (-1, 'R'))

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
BASE_Z = 0.085                    # top of the foundation
DRUM_Z = 0.66                     # top of the drum wall
BAND_Z = 0.77                     # top of the hazard band = foot of the dome
DR, DZC = 1.30, 0.066             # sphere of the dome: radius 1.09 at z = 0.77, 0.65 at z = 1.20
SKY_Z = 1.25                      # rim of the skylight glass
GR, GZC = 0.911, 0.509            # sphere of the glass: radius 0.53 at z = 1.25, apex at z = 1.42
A_BUTT = (radians(45), radians(90), radians(135))
A_PIST, A_BOX, A_PORT, A_TANK, A_DLAMP = radians(24), radians(56), (radians(67.5), radians(112.5)), radians(152), radians(33.75)
EMIT = P(1.372, pi / 2, 0.38)     # the lamp of the buttress on either flank
SPOKES = 12

def dome_r(z):
    return sqrt(max(DR ** 2 - (z - DZC) ** 2, 0.0))

def dome_pt(a, z, off=0.0):
    """Point on the dome at angle a and height z, moved `off` along the surface normal."""
    r = dome_r(z)
    return P(r, a, z) + V((r * cos(a), r * sin(a), z - DZC)) * (off / DR)

def glass_pt(a, r, off=0.0):
    z = GZC + sqrt(GR ** 2 - r ** 2)
    return P(r, a, z) + V((r * cos(a), r * sin(a), z - GZC)) * (off / GR)

def drum_r(z):
    return 1.235 - 0.045 * (z - 0.22) / (DRUM_Z - 0.22)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for q in range(4):
    a = (q + 0.5) * pi / 2
    bone('drum%d' % q, P(1.1, a, 0.35), P(1.25, a, 0.35), 'root')
bone('dome', (0, 0, BAND_Z), (0, 0, 0.95), 'root')
bone('sky', (0, 0, 1.20), (0, 0, 1.30), 'dome')
bone('lat', (0, 0, SKY_Z), (0, 0, 1.35), 'sky')
bone('glass', (0, 0, SKY_Z), (0, 0, 1.35), 'sky')
bone('hot', (0, 0, 1.30), (0, 0, 1.40), 'glass')
for i in range(16):
    a, z = i * pi / 8, (0.98 if i % 2 else 1.10)
    bone('strap%d' % i, dome_pt(a, z, -0.07), dome_pt(a, z, 0.04), 'dome')
bone('door', (1.0, 0, 0.4), (1.2, 0, 0.4), 'root')
bone('chim', (-1.0, 0, 0.4), (-1.2, 0, 0.4), 'root')
for s, sn in SIDES:
    bone('stack' + sn, (-1.24, 0.19, 0.50), (-1.24, 0.19, 0.70), 'chim', s)
    for k, a in enumerate(A_BUTT):
        bone('butt%d%s' % (k, sn), P(1.38, a, 0.10), P(1.50, a, 0.10), 'root', s)
    bone('elens' + sn, EMIT, EMIT + Y * 0.06, 'butt1' + sn, s)
    bone('arcA' + sn, EMIT, EMIT + Y * 0.08, 'butt1' + sn, s)
    bone('arcB' + sn, EMIT, EMIT + Y * 0.08, 'butt1' + sn, s)
    bone('pist' + sn, P(1.37, A_PIST, 0.05), P(1.37, A_PIST, 0.20), 'root', s)
    for k, a in enumerate(A_PORT):
        bone('lens%d%s' % (k, sn), P(1.25, a, 0.38), P(1.31, a, 0.38), 'drum%d' % ((k, 3 - k)[s < 0]), s)
    bone('dlens' + sn, dome_pt(A_DLAMP, 0.93), dome_pt(A_DLAMP, 0.93, 0.05), 'dome', s)
    bone('darc' + sn, dome_pt(A_DLAMP, 0.93, 0.01), dome_pt(A_DLAMP, 0.93, 0.07), 'dome', s)

# ------------------------------------------------------------------ model
def stone(t, th, co):
    """Foundation: grey blocks round the rim, a dark floor inside (seen only while the building goes up)."""
    r = hypot(co.x, co.y)
    if r < 1.25:
        return mix(STONE_D, STONE, 0.2 + 0.3 * hsh(round(r * 5), round(abs(th) / (pi / 8))))
    return mix(STONE_D, STONE_L, 0.35 + 0.5 * hsh(round(abs(th) / (pi / 12)), 3))

def drum_col(t, th, co):
    """Riveted grey wall plates above a darker plinth course."""
    if hypot(co.x, co.y) < 1.1:
        return STEEL_D
    p = round(abs(th) / (pi / 12))
    if co.z < 0.23:
        return mix(STONE_D, STONE, 0.3 + 0.6 * hsh(p, 1))
    return mix(mix(STEEL_D, STEEL, 0.35 + 0.65 * hsh(p, 2)), STEEL_L, 0.35 * ss(0.5, 0.66, co.z))

def band_col(t, th, co):
    if hypot(co.x, co.y) < 1.05:
        return STEEL_D
    return YEL if int(abs(th) / (pi / 24) + 0.5) % 2 else BLACK

def dome_col(t, th, co):
    """Steel plates, some of the lower ones painted yellow."""
    a = abs(atan2(co.y, co.x))
    p = int(a / (pi / 8) + 0.5)
    c = mix(STEEL_D, STEEL, 0.45 + 0.55 * hsh(p, round(co.z * 5)))
    if co.z < 1.02 and p in (1, 3, 6):
        c = mix(YEL_D, YEL, 0.3 + 0.7 * hsh(p, 9))
    return c

def strap_col(i):
    lo, hi = ((YEL, NAVY), (NAVY, YEL))[(i // 2) % 2]
    return lambda t, th, co: mix(lo if co.z < 1.02 else hi, STEEL_L, 0.5 * ss(0.6, 1.0, abs(cos(th))))

def frame_col(t, th, co):
    blue = (0.26 < co.z < 0.42 and abs(co.y) > 0.2) or (abs(co.y) < 0.10 and co.z > 0.6)
    return NAVY if blue else YEL

def door_col(t, th, co):
    if co.x < 1.40:
        return STEEL_D
    return YEL if 0.05 < abs(co.y) < 0.10 and 0.12 < co.z < 0.52 else STEEL

def spark(b, bone, p, n, t, pts, mat=HOT):
    """A thin zigzag in the plane of n and t starting at p: pts = [(along n, along t, up), ...]."""
    path = [p] + [p + n * u + t * v + Z * w for u, v, w in pts]
    b.tube(path, [0.005] * (len(path) - 1) + [0.002], bone, BLACK, n=5, mat=mat)

def build_shell(b):
    """Foundation, drum, hazard band, dome and its straps."""
    lathe(b, [(0.012, 0.0), (1.36, 0.0), (1.36, 0.06), (1.335, BASE_Z), (0.012, BASE_Z)], 'root', stone, n=48)
    for q in range(4):
        a0 = q * pi / 2
        lathe(b, [(1.05, 0.07), (1.29, 0.07), (1.29, 0.19), (1.235, 0.22), (1.19, DRUM_Z), (1.05, DRUM_Z)], 'drum%d' % q,
              drum_col, n=12, a0=a0, a1=a0 + pi / 2)
        pts = [P(1.212, a0 + radians(4 + 82 * j / 12), 0.605) for j in range(13)]   # the pipe under the hazard band
        b.tube(pts, [0.034] * 13, 'drum%d' % q, mix(STEEL_D, STEEL, 0.4), n=6, up=Z, mat=STEELM, capk=0.3)
    lathe(b, [(1.0, DRUM_Z), (1.155, DRUM_Z), (1.115, BAND_Z), (1.0, BAND_Z)], 'dome', band_col, n=48)
    zs = [BAND_Z + (1.20 - BAND_Z) * j / 8 for j in range(9)]
    b.tube([(0, 0, z) for z in zs], [dome_r(z) for z in zs], 'dome', dome_col, n=48, up=X, mat=STEELM,
           caps=(False, True), capk=0.03)
    for i in range(16):   # straps: long ones between the buttresses, short ones above them
        a = i * pi / 8
        z0 = 0.775 if i % 2 else 1.03
        zs = [z0 + (1.205 - z0) * j / 5 for j in range(6)]
        b.tube([dome_pt(a, z, 0.008) for z in zs], [(0.072, 0.018)] * 6, 'strap%d' % i, strap_col(i), n=8, up=rad(a), e=6, capk=0.03)
        if i % 2:
            rivet(b, dome_pt(a, 0.83, 0.026), dome_pt(a, 0.83, 1.0) - dome_pt(a, 0.83), 'strap%d' % i, 0.016, STEEL_L)

def build_skylight(b):
    """Steel ring, dark floor, amber glass with a round centre pane, the lattice and the two turning panes."""
    lathe(b, [(0.50, 1.19), (0.68, 1.19), (0.685, 1.24), (0.64, 1.275), (0.545, 1.275), (0.51, SKY_Z)], 'sky',
          lambda t, th, co: mix(STEEL, STEEL_L, ss(1.22, 1.275, co.z)), n=32, mat=STEELM)
    lathe(b, [(0.012, 1.20), (0.515, 1.20), (0.515, 1.245), (0.012, 1.245)], 'sky', FLOOR, n=16, mat=DARK)
    for k in range(SPOKES):
        rivet(b, P(0.595, (k + 0.5) * 2 * pi / SPOKES, 1.275), Z, 'sky', 0.015, STEEL_L, mat=STEELM)
    rs = (0.53, 0.45, 0.36, 0.27, 0.17, 0.08)
    b.tube([glass_pt(0, r) - X * r for r in rs], list(rs), 'glass', BLACK, n=24, up=X,
           mat=lambda t, th: GLASS_C if t > 0.7 else GLASS, capk=0.1)
    for a in (0.0, pi):   # the brighter panes, each two lattice fields wide
        rr = (0.185, 0.27, 0.36, 0.44, 0.52)
        prof = [(r, glass_pt(0, r).z + 0.002) for r in rr] + [(r, glass_pt(0, r).z + 0.007) for r in reversed(rr)]
        lathe(b, prof, 'hot', BLACK, n=4, a0=a, a1=a + 2 * pi / SPOKES * 2, mat=GLASS_H)
    for k in range(SPOKES):
        a = k * 2 * pi / SPOKES
        rr = (0.17, 0.29, 0.41, 0.53)
        b.tube([glass_pt(a, r, 0.010) for r in rr], [(0.015, 0.013)] * 4, 'lat', STEEL, n=6, up=Z, e=4, mat=STEELM, capk=0.03)
    for r, w in ((0.17, 0.020), (0.355, 0.015)):
        z = glass_pt(0, r).z
        lathe(b, [(r - w, z + 0.004), (r + w, z - 0.002), (r + w, z + 0.020), (r - w, z + 0.026)], 'lat', STEEL_L, n=24, mat=STEELM)

def build_door(b):
    """Front: the blue housing, the yellow portal with its door, the hatch on top and the step."""
    box(b, (1.30, -0.44, 0.035), (1.30, 0.44, 0.035), 0.20, 0.035, 'root', edge(STONE, STONE_L), Z, e=7, n=12, bev=0.3)
    box(b, (0.95, 0, 0.40), (1.37, 0, 0.40), 0.44, 0.40, 'door', edge(NAVY, NAVY_L, 0.9), Z, e=8, n=20, bev=0.10)
    y0, y1, z1, z2 = 0.30, 0.17, 0.57, 0.715
    path = [(1.43, -y0, 0.03), (1.43, -y0, 0.30), (1.43, -y0, z1), (1.43, -y1, z2), (1.43, 0, z2),
            (1.43, y1, z2), (1.43, y0, z1), (1.43, y0, 0.30), (1.43, y0, 0.03)]
    b.tube(path, [(0.078, 0.065)] * len(path), 'door', frame_col, n=12, up=X, e=6, capk=0.03)
    box(b, (1.385, 0, 0.03), (1.385, 0, 0.66), 0.25, 0.025, 'door', door_col, X, e=8, n=16, mat=STEELM, bev=0.1)
    box(b, (0.96, 0, 0.905), (1.25, 0, 0.83), 0.17, 0.06, 'door', edge(YEL, YEL_D, 0.85), Z, e=6, n=12)
    for s in (-1, 1):
        box(b, (1.20, 0.09 * s, 0.82), (1.30, 0.09 * s, 0.86), 0.025, 0.02, 'door', STEEL, Z, n=8, mat=STEELM)
        rivet(b, (1.065, 0.12 * s, 0.94), (0.25, 0, 1), 'door', 0.016, STEEL_L)
        for z in (0.12, 0.50):
            rivet(b, (1.495, y0 * s, z), X, 'door', 0.016, STEEL_L)

def build_back(b):
    """Back: the machine block with its step and the two chimneys."""
    box(b, (-1.38, -0.42, 0.035), (-1.38, 0.42, 0.035), 0.12, 0.035, 'root', edge(STONE, STONE_L), Z, e=7, n=12, bev=0.3)
    box(b, (-1.00, 0, 0.40), (-1.46, 0, 0.40), 0.38, 0.40, 'chim', edge(STEEL_D, STEEL, 0.9), Z, e=6, n=20, mat=STEELM, bev=0.10)
    # the rear face as a plate of its own: a tube's end cap has too few texels to hold the paint
    box(b, (-1.468, -0.35, 0.40), (-1.468, 0.35, 0.40), 0.022, 0.37, 'chim', edge(STEEL_D, STEEL, 0.9), Z, e=8, n=12, mat=STEELM, bev=0.3)
    for s, sn in SIDES:
        b.side = s
        c = V((-1.24, 0.19, 0))
        zr = ((0.78, 0.155), (0.835, 0.155), (0.85, 0.122), (1.08, 0.116), (1.095, 0.150), (1.185, 0.150), (1.199, 0.138), (1.20, 0.106))
        b.tube([c + Z * z for z, _ in zr], [r for _, r in zr], 'stack' + sn,
               lambda t, th, co: mix(RUST, RUST_L, 0.5 * hsh(round(th * 2), round(co.z * 12))), n=14, up=X, mat=STEELM, caps=(False, False))
        b.tube([c + Z * z for z in (1.20, 1.13, 1.06)], [0.106, 0.100, 0.100], 'stack' + sn, BLACK, n=14, up=X, mat=DARK,
               caps=(False, True), capk=0.03)
        for j in range(3):
            rivet(b, c + Z * 1.14 + rad(pi + (j - 1) * 1.1) * 0.150, rad(pi + (j - 1) * 1.1), 'stack' + sn, 0.016, STEEL_L, mat=STEELM)
    b.side = 1

def build_buttress(b, k, a, sn):
    """A bent yellow arm from a blue foot on a grey footing up onto the shoulder of the dome."""
    bn = 'butt%d%s' % (k, sn)
    c = P(1.40, a, 0.035)
    box(b, c - tan(a) * 0.20, c + tan(a) * 0.20, 0.10, 0.035, 'root', edge(STONE, STONE_L), Z, e=7, n=12, bev=0.3)
    box(b, P(1.365, a, 0.055), P(1.365, a, 0.27), 0.155, 0.085, bn, edge(NAVY, NAVY_L, 0.8), rad(a), e=6, n=12, bev=0.15)
    rz = ((1.325, 0.20), (1.305, 0.42), (1.285, 0.60), (1.235, 0.75), (1.10, 0.885), (0.965, 1.00))
    b.tube([P(r, a, z) for r, z in rz], [(0.13, 0.05)] * 4 + [(0.115, 0.045), (0.10, 0.04)], bn, edge(YEL, YEL_D, 0.85),
           n=12, up=rad(a), e=6, capk=0.03)
    zv = 0.56 if k == 1 else 0.47
    box(b, P(1.352, a, zv) - tan(a) * 0.065, P(1.352, a, zv) + tan(a) * 0.065, 0.045, 0.012, bn, STEEL_D, rad(a), e=6, n=8, mat=STEELM)
    for sx in (-1, 1):
        rivet(b, P(1.372, a, 0.28) + tan(a) * 0.09 * sx, rad(a), bn, 0.016, STEEL_L)
        rivet(b, P(1.05, a, 0.975) + tan(a) * 0.075 * sx, rad(a) + Z, bn, 0.015, STEEL_L)

def build_flank(b, s, sn):
    """Everything on one flank (built for +Y, mirrored for -Y)."""
    dq = (lambda k: 'drum%d' % (k if s > 0 else 3 - k))
    for k, a in enumerate(A_BUTT):
        build_buttress(b, k, a, sn)
    lamp(b, EMIT, Y, 0.05, 'butt1' + sn, 'elens' + sn, STEEL, GLOWM, mat=STEELM)
    spark(b, 'arcA' + sn, EMIT + Y * 0.02, Y, X, [(0.035, 0.04, 0.03), (0.02, 0.09, 0.015), (0.05, 0.12, 0.06), (0.03, 0.17, 0.05)])
    spark(b, 'arcB' + sn, EMIT + Y * 0.02, Y, X, [(0.04, -0.03, -0.03), (0.02, -0.05, -0.08), (0.06, -0.10, -0.10)])
    # hydraulic strut beside the door: footing, yellow clevis, cylinder, rod, yellow bracket on the wall
    a = A_PIST
    c = P(1.39, a, 0.03)
    box(b, c - tan(a) * 0.10, c + tan(a) * 0.10, 0.09, 0.03, 'root', edge(STONE, STONE_L), Z, e=7, n=8, bev=0.3)
    bn = 'pist' + sn
    box(b, P(1.385, a, 0.05), P(1.375, a, 0.22), 0.075, 0.06, bn, YEL, rad(a), e=6, n=12)
    cyl(b, P(1.375, a, 0.20), P(1.325, a, 0.44), 0.048, bn, STEEL, rad(a), n=10, mat=STEELM)
    cyl(b, P(1.325, a, 0.43), P(1.29, a, 0.60), 0.024, bn, STEEL_L, rad(a), n=8, mat=STEELM)
    box(b, P(1.285, a, 0.56), P(1.262, a, 0.70), 0.075, 0.05, bn, YEL, rad(a), e=6, n=12)
    cyl(b, P(1.33, a, 0.615) - tan(a) * 0.085, P(1.33, a, 0.615) + tan(a) * 0.085, 0.022, bn, STEEL_D, Z, n=8, mat=STEELM)
    # small yellow service box with two pipe stubs at the foot of the wall
    a = A_BOX
    box(b, P(1.335, a, 0.085), P(1.335, a, 0.225), 0.095, 0.055, dq(0), edge(YEL, YEL_D, 0.8), rad(a), e=6, n=12)
    for sx in (-1, 1):
        p = P(1.385, a, 0.13) + tan(a) * 0.04 * sx
        b.tube([p, p + rad(a) * 0.035, p + rad(a) * 0.05 - Z * 0.03, p + rad(a) * 0.05 - Z * 0.075], [0.022] * 4, dq(0), STEEL, n=6, mat=STEELM)
    # portholes with a copper pipe up to the ring pipe
    for k, a in enumerate(A_PORT):
        lamp(b, P(1.25, a, 0.38), rad(a), 0.075, dq(k), 'lens%d%s' % (k, sn), STEEL, GLOWM, mat=STEELM)
        d = radians(-9.5 if k == 0 else 9.5)
        b.tube([P(1.25, a + d * 0.5, 0.38), P(1.262, a + d * 0.8, 0.38), P(1.258, a + d, 0.42), P(1.245, a + d, 0.60)], [0.024] * 4, dq(k),
               COPPER, n=6, mat=STEELM, k=7)
    # tank behind the last buttress, with its bracket
    a = A_TANK
    cyl(b, P(1.315, a - radians(7.5), 0.31), P(1.315, a + radians(7.5), 0.31), 0.105, dq(1), mix(STEEL, STEEL_L, 0.3), Z, n=12, mat=STEELM)
    box(b, P(1.30, a, 0.085), P(1.30, a, 0.22), 0.08, 0.06, dq(1), STEEL_D, rad(a), e=6, n=8, mat=STEELM)
    b.tube([P(1.315, a, 0.40), P(1.30, a, 0.50), P(1.25, a, 0.60)], [0.026] * 3, dq(1), COPPER, n=6, mat=STEELM, k=5)
    # the small sparking lamp on the dome
    p, n = dome_pt(A_DLAMP, 0.93), (dome_pt(A_DLAMP, 0.93, 1.0) - dome_pt(A_DLAMP, 0.93))
    lamp(b, p + n * 0.035, n, 0.026, 'dome', 'dlens' + sn, STEEL, GLOWM, mat=STEELM)
    spark(b, 'darc' + sn, p + n * 0.045, n, tan(A_DLAMP), [(0.02, 0.035, 0.02), (0.01, 0.03, 0.06), (0.03, 0.07, 0.08)])

def build(b):
    build_shell(b)
    build_skylight(b)
    build_door(b)
    build_back(b)
    for s, sn in SIDES:
        b.side = s
        build_flank(b, s, sn)
    b.side = 1

# ------------------------------------------------------------------ clips
LR = ('L', 'R')
LENSES = ['lens%d%s' % (k, sn) for sn in LR for k in (0, 1)]
ARCS = [n + sn for sn in LR for n in ('arcA', 'arcB', 'darc')]
BUTTS = ['butt%d%s' % (k, sn) for k in range(3) for sn in LR]
MOVED = (['drum%d' % q for q in range(4)] + ['dome', 'sky', 'door', 'chim'] + ['stack' + sn for sn in LR] + BUTTS + LENSES
         + ['elens' + sn for sn in LR] + ['dlens' + sn for sn in LR])
SCALED = (['strap%d' % i for i in range(16)] + ['lat', 'glass'] + BUTTS + ['pist' + sn for sn in LR] + LENSES + ARCS)
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk['hot'] = (I4,)
    fk.update({n: (I4,) for n in ARCS})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
# (first frame, last frame, turn in degrees about the lamp's axis) of each spark
ARC_ON = {'arcAL': ((2, 4, 0), (26, 28, 140)), 'arcBL': ((11, 13, 0), (37, 39, -90)),
          'arcAR': ((7, 9, 60), (30, 33, 0)), 'arcBR': ((18, 20, 0), (43, 45, 120)),
          'darcL': ((5, 7, 0), (22, 23, 150), (40, 42, -80)), 'darcR': ((14, 16, 0), (33, 35, 100))}
ARC_AXIS = {'arcA': Y, 'arcB': Y, 'darc': dome_pt(A_DLAMP, 0.93, 1.0) - dome_pt(A_DLAMP, 0.93)}

def idle(f):
    fk, sc = rest()
    fk['hot'] = (Rz(pi * f / IDLE),)   # the two bright panes change places once per loop
    g = 1 + 0.012 * sin(2 * pi * f / IDLE)
    sc['glass'] = (g, g, g)
    for i, n in enumerate(LENSES):     # the portholes swell one after another
        u = ((f - 12 * i) % IDLE) / 10.0
        s = 1 + 0.10 * sin(pi * u) ** 2 if u < 1 else 1.0
        sc[n] = (s, s, s)
    for n, on in ARC_ON.items():
        sc[n] = GONE
        ax = ARC_AXIS[n[:-1]]
        ax = V((ax.x, -ax.y, ax.z)) if n.endswith('R') else ax
        for f0, f1, deg in on:
            if f0 <= f <= f1:
                j = 0.85 + 0.3 * hsh(f, deg + 1)
                sc[n] = (j, j, j)
                fk[n] = (Matrix.Rotation(radians(deg + 25 * (f - f0)), 4, ax),)
    return fk, planted, sc

CONSTRUCT = 72

def rise(f, start, dur, depth):
    """Height offset of a part that comes up from `depth` below its place, overshoots a little and settles."""
    return curve([(start, -depth, 's'), (start + dur * 0.75, 0.012, 'o'), (start + dur, 0.0, 's')], f)

def grow(f, start, dur, over=1.08):
    """Scale of a part that grows from nothing, overshoots and settles."""
    s = curve([(start, 0.02, 's'), (start + dur * 0.7, over, 'o'), (start + dur, 1.0, 's')], f)
    return (s, s, s)

def construct(f):
    fk, sc = rest()
    low = 0.0
    for q in range(4):   # the wall comes up in quarters
        z = rise(f, 1 + 2.5 * q, 11, 0.70)
        low = min(low, z)
        fk['drum%d' % q] = (I4, (0, 0, z))
    fk['chim'] = (I4, (0, 0, rise(f, 8, 11, 0.86)))
    fk['door'] = (I4, (0, 0, rise(f, 11, 11, 1.00)))
    # the dome waits inside the wall and is lifted out of it; the skylight ring waits inside the dome
    fk['dome'] = (I4, (0, 0, min(low, 0.0) + curve([(19, -0.80, 's'), (30, 0.012, 'o'), (32, 0.0, 's')], f)))
    for i in range(16):
        sc['strap%d' % i] = grow(f, 30 + (i * 5 % 16) * 0.75, 5)
    for j, n in enumerate(BUTTS):   # each arm grows out of its footing, clear of the wall
        t0 = 33 + 2.0 * j
        s = curve([(t0, 0.02, 's'), (t0 + 7, 1.0, 'o')], f)
        a = A_BUTT[j // 2] * (1 if n.endswith('L') else -1)
        sc[n] = (s, s, s)
        fk[n] = (I4, tuple(rad(a) * 0.22 * sin(pi * min(s, 1.0)) * (1 - s)))
    for i, sn in enumerate(LR):
        sc['pist' + sn] = grow(f, 46 + 2 * i, 5)
        fk['stack' + sn] = (I4, (0, 0, rise(f, 44 + 3 * i, 7, 0.45)))
    fk['sky'] = (I4, (0, 0, rise(f, 44, 8, 0.33)))
    sc['lat'] = grow(f, 51, 6, 1.04)
    sc['glass'] = grow(f, 57, 8, 1.05)   # the light spreads from the centre of the dark floor
    fk['hot'] = (Rz(-pi * curve([(57, 0.5, 's'), (72, 0.0, 'o')], f)),)
    for i, n in enumerate(LENSES):       # lenses come out of their housings
        on = curve([(58 + 1.5 * i, 1, 's'), (60 + 1.5 * i, 0, 'o')], f)
        k, s = int(n[4]), (1 if n.endswith('L') else -1)
        fk[n] = (I4, tuple(rad(A_PORT[k] * s) * -0.11 * on))
    for i, sn in enumerate(LR):
        s = 1 if sn == 'L' else -1
        on = curve([(62 + i, 1, 's'), (64 + i, 0, 'o')], f)
        fk['elens' + sn] = (I4, (0, -0.07 * on * s, 0))
        n = ARC_AXIS['darc']
        fk['dlens' + sn] = (I4, tuple(V((n.x, n.y * s, n.z)) * -0.04 * on))
    for n, t0 in (('arcAL', 64), ('arcBR', 65), ('darcL', 66), ('arcAR', 66), ('darcR', 67), ('arcBL', 67)):   # first sparks
        sc[n] = (1.0, 1.0, 1.0) if f in (t0, t0 + 1, t0 + 3) else GONE
    if f == CONSTRUCT:
        return rest()[0], planted, rest()[1]
    return fk, planted, sc

UNIT = dict(
    slug='mechanics_lab_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/mechanics_lab_dome_idle.png',
    describe='a round armoured engineering laboratory: a riveted grey steel drum wall under a grey steel dome with yellow and blue riveted straps and yellow plates, a black-and-yellow hazard-stripe band round the foot of the dome, on top a large round skylight of glowing amber glass under a grey steel spoked lattice, six bent yellow buttress arms on blue feet around the wall, a blue and yellow armoured door housing with a grey double door and two hydraulic struts in front, round glowing cyan portholes on the sides, and a grey machine block with two rusty chimney pipes at the back',
    paint_style='worn riveted grey steel plates, heavy armour painted yellow and blue with chipped paint, scratches and rust streaks, black-and-yellow hazard stripes, copper pipes, rusty chimneys, warm glowing amber skylight glass, round glowing cyan portholes.',
    paint_notes={'side': 'The door housing is on the right end and the chimney block on the left end, both seen from the side; do not paint a door on the wall facing the viewer.',
                 'back': 'There is no door on this side: the grey machine block with the two chimney pipes is in the middle.',
                 'top': 'The door housing is on the right, the two chimney openings are on the left.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
