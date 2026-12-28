"""Assembly Bay Dome (automaton_directorate barracks, footprint 3 x 3 cells = 3 x 3 m): a plated yellow, blue and grey
dome on a toothed ring base, eight ribs from yellow shoes to a hub with a small sensor turret, round glowing vents
in geared frames, and a boxy armoured door porch facing +X.
Run: ../../kit/unit.sh buildings/assembly_bay_dome stills clip=Idle clip=Construct

Glow materials are constant, so lights switch by bones: a lens or glow disc shrinks into its dark housing to go out.
Construct: porch and shoes grow from the base, the ribs sprout from the shoes and meet at the top, a dark core dome
rises under them, the hub comes up out of the core, the armour panels pop out of the core, then vents and lights."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import acos, asin, floor, hypot, sqrt

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.64, 0.65, 0.66); STEEL_D = L(0.29, 0.30, 0.33); DARK = L(0.13, 0.14, 0.16)
NAVY = L(0.17, 0.29, 0.52); NAVY_L = L(0.30, 0.43, 0.64); NAVY_D = L(0.11, 0.18, 0.33)
YEL = L(0.87, 0.66, 0.16); YEL_D = L(0.62, 0.45, 0.11); BLACK = L(0.07, 0.07, 0.08)
BROWN_M = L(0.36, 0.30, 0.24)
PLATE, STEELM, GLOWM, HOT, AMBERM, PIT = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.25, 0.78, 1.0), emit=1.0, rough=0.3),       # vents, lenses, window
    dict(name='GlowHot', color=L(0.72, 0.94, 1.0), emit=1.4, rough=0.3),    # the bar that scans each vent
    dict(name='Amber', color=L(1.0, 0.60, 0.16), emit=1.1, rough=0.3),      # door lights
    dict(name='Pit', rough=0.6, metallic=0.4, paint=False),                 # dark housings under the glow
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
R, Z0, H, PW = 1.28, 0.14, 1.08, 2.3     # dome: a superellipse of revolution, radius R at z = Z0, apex at Z0 + H
HUB_R = 0.45                             # the panels end here, under the hub
PORCH = [(-0.74, 0.0), (0.74, 0.0), (0.74, 0.66), (0.50, 0.93), (-0.50, 0.93), (-0.74, 0.66)]   # (y, z) outline
PX0, PX1, FX = 0.55, 1.40, 1.43          # porch body from PX0 to PX1; the door frame is centred on FX
WIDE = (0, 2, 4, 6)                      # ribs (index * 45 degrees): wide blue and yellow armour ribs
STRAP = (1, 3, 5, 7)                     # narrow grey straps, each with a lamp pod
PORTS = (1, 2, 3, 4, 5, 6)               # panels (centred on 22.5 + 45 i degrees) that carry a round vent
PORT_PHI = 0.19

def dome_rz(phi):
    return R * cos(phi) ** (2 / PW), Z0 + H * sin(phi) ** (2 / PW)

def phi_r(r): return acos((r / R) ** (PW / 2))
def phi_z(z): return asin(((z - Z0) / H) ** (PW / 2))

def dpt(a, phi, off=0.0):
    """Point on the dome at angle a and profile parameter phi, moved `off` along the normal; its normal and its
    tangent up the meridian."""
    r, z = dome_rz(phi)
    (r0, z0), (r1, z1) = dome_rz(max(phi - 0.01, 0.0)), dome_rz(phi + 0.01)
    t = V((r1 - r0, z1 - z0)).normalized()
    n = rad(a) * t.y - Z * t.x
    return P(r, a, z) + n * off, n, rad(a) * t.x + Z * t.y

PHI_HUB = phi_r(HUB_R)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('porch', (1.0, 0, 0), (1.0, 0, 0.3), 'root')
for n, s in (('doorL', 1), ('doorR', -1)):
    bone(n, (PX1, 0.68 * s, 0.34), (PX1, 0.38 * s, 0.34), 'porch')
for n, y, z in (('amb0', 0.36, 0.775), ('amb1', -0.36, 0.775), ('ambc', 0.0, 0.725)):
    bone(n, (PX1 - 0.01, y, z), (PX1 + 0.09, y, z), 'porch')
for i in range(1, 8):
    bone('shoe%d' % i, P(1.38, i * D45, 0), P(1.38, i * D45, 0.3), 'root')
bone('core', (0, 0, 0.09), (0, 0, 0.4), 'root')
for i in range(8):
    bone('rib%d' % i, (1.15, 0, 0.88) if i == 0 else P(1.31, i * D45, 0.20), (1.15, 0, 1.1) if i == 0 else P(1.31, i * D45, 0.45), 'root')
LAMP = {}   # lens bone -> (position, direction)
for i in STRAP:
    p, n, t = dpt(i * D45, phi_z(0.62), 0.10)
    LAMP['lens%d' % i] = (p, (n * 0.75 - t * 0.66).normalized())
LAMP['lens0'] = (V((1.335, 0, 1.035)), V((0.95, 0, 0.31)).normalized())
for n, (p, d) in LAMP.items():
    bone(n, p - d * 0.05, p + d * 0.05, 'rib' + n[4:])
PORT = {}   # panel index -> (centre, normal, tangent across, tangent up)
for i in range(8):
    bone('panel%d' % i, (0, 0, 0.08), (0, 0, 0.4), 'root')
for i in PORTS:
    a = (i + 0.5) * D45
    c, n, t = dpt(a, PORT_PHI)
    PORT[i] = (c, n, tng(a), t)
    bone('port%d' % i, c - n * 0.06, c + n * 0.10, 'panel%d' % i)
    bone('pglow%d' % i, c + n * 0.03, c + n * 0.10, 'port%d' % i)
    bone('scan%d' % i, c + n * 0.04, c + n * 0.10, 'port%d' % i)
bone('hub', (0, 0, 0.08), (0, 0, 0.4), 'root')
bone('turret', (0, 0, 1.33), (0, 0, 1.45), 'hub')
bone('ant', (-0.11, 0, 1.40), (-0.11, 0, 1.6), 'turret')
bone('win', (0.06, 0, 1.452), (0.16, 0, 1.452), 'turret')
bone('bglow', (-0.36, 0, 1.25), (-0.36, 0, 1.35), 'hub')

# ------------------------------------------------------------------ helpers
def shell(b, a0, a1, phis, bone, color, nc=8, mat=0):
    """One smooth sector of the dome's skin between the angles a0 and a1. color = fn(angle, position)."""
    per = [0.0]
    for p0, p1 in zip(phis, phis[1:]):
        (r0, z0), (r1, z1) = dome_rz(p0), dome_rz(p1)
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    W = (a1 - a0) * R
    b.charts.append([W, per[-1], []])
    vs = []
    for ph in phis:
        r, z = dome_rz(ph)
        vs.append([b.vert(P(r, a0 + (a1 - a0) * j / nc, z), color(a0 + (a1 - a0) * j / nc, P(r, a0 + (a1 - a0) * j / nc, z)), bone, 0.0)
                   for j in range(nc + 1)])
    for i in range(len(phis) - 1):
        for j in range(nc):
            uv = ((j / nc * W, per[i]), ((j + 1) / nc * W, per[i]), ((j + 1) / nc * W, per[i + 1]), (j / nc * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j + 1], vs[i + 1][j + 1], vs[i + 1][j]), uv, mat, uv)

def prism(b, poly, x0, x1, bone, color, nx=4, mat=0):
    """The convex outline poly [(y, z), ...] extruded along X from x0 to x1, flat-shaded, with both ends closed."""
    m = len(poly)
    per = [0.0]
    for i in range(m):
        (y0, z0), (y1, z1) = poly[i], poly[(i + 1) % m]
        per.append(per[-1] + hypot(y1 - y0, z1 - z0))
    b.charts.append([per[-1], x1 - x0, []])
    vs = [[b.vert(V((x0 + (x1 - x0) * k / nx, y, z)), color(V((x0 + (x1 - x0) * k / nx, y, z))), bone, 0.0) for y, z in poly] for k in range(nx + 1)]
    for k in range(nx):
        for i in range(m):
            i1 = (i + 1) % m
            uv = ((per[i], (x1 - x0) * k / nx), (per[i + 1], (x1 - x0) * k / nx), (per[i + 1], (x1 - x0) * (k + 1) / nx), (per[i], (x1 - x0) * (k + 1) / nx))
            b.face((vs[k][i], vs[k][i1], vs[k + 1][i1], vs[k + 1][i]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = False
    ymin, zmin = min(y for y, _ in poly), min(z for _, z in poly)
    for k in (0, nx):
        b.charts.append([max(y for y, _ in poly) - ymin, max(z for _, z in poly) - zmin, []])
        uv = [(y - ymin, z - zmin) for y, z in poly]
        b.face(vs[k], uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

def panel_col(i):
    """The dome's plating: grey below, a blue band, a yellow belt, grey and blue toward the hub."""
    def f(th, co):
        k = floor(th / (D45 / 2) + 0.001)
        h = hsh(k, i)
        z = co.z
        if z < 0.50:
            return mix(STEEL_D, STEEL, 0.25 + 0.5 * h)
        if z < 0.62:
            return mix(NAVY, NAVY_D, 0.4 * h)
        if z < 0.90:
            return mix(YEL, YEL_D, 0.45 * h)
        return mix(STEEL, NAVY, 0.6) if (i + k) % 3 == 0 else mix(STEEL_D, STEEL, 0.5 + 0.4 * h)
    return f

def plating(t, th, co):
    """Grey ring plates, a tone per plate."""
    return mix(STEEL_D, STEEL, 0.2 + 0.6 * hsh(round(th / (pi / 12)), round(co.z * 9)))

# ------------------------------------------------------------------ model
def base(b):
    lathe(b, [(1.0, 0), (1.42, 0), (1.42, 0.075), (1.39, 0.11), (1.0, 0.11)], 'root', plating, n=48)
    lathe(b, [(0.012, 0.04), (1.21, 0.04), (1.21, 0.12), (0.012, 0.12)], 'root', mix(DARK, STEEL_D, 0.5), n=32)
    lathe(b, [(1.18, 0.10), (1.37, 0.10), (1.36, 0.30), (1.32, 0.34), (1.18, 0.34)], 'root', plating, n=48)
    box(b, (PX0, 0, 0.05), (1.5, 0, 0.05), 0.84, 0.05, 'root', edge(STEEL_D, STEEL), Z, e=10, bev=0.3, n=20)   # the porch's floor slab
    for j in range(24):   # grey teeth between the shoes, rivets on the ring
        a = j * pi / 12
        if abs((a + pi) % (2 * pi) - pi) < radians(40):
            continue
        if j % 3:
            box(b, P(1.385, a, 0.012), P(1.35, a, 0.22), 0.05, 0.065, 'root', edge(STEEL, STEEL_L), rad(a), e=6, n=8)
        rivet(b, P(1.365, a + pi / 24, 0.235), rad(a + pi / 24), 'root', 0.017, STEEL_L)

def porch(b):
    bn = 'porch'
    prism(b, PORCH, PX0, PX1, bn, lambda co: mix(STEEL_D, STEEL, ss(0.15, 0.95, co.z) * 0.8))
    fr = edge(STEEL, STEEL_L)
    for s in (1, -1):
        box(b, (FX, 0.72 * s, 0.004), (FX, 0.72 * s, 0.69), 0.07, 0.06, bn, fr, X, e=7, mat=STEELM, bev=0.12)
        box(b, (FX, 0.735 * s, 0.645), (FX, 0.475 * s, 0.935), 0.07, 0.06, bn, fr, X, e=7, mat=STEELM, bev=0.12)
        box(b, (FX, 0.75 * s, 0.004), (FX, 0.75 * s, 0.17), 0.085, 0.06, bn, edge(STEEL_D, STEEL), X, e=7, n=12, mat=STEELM)   # pillar foot
        box(b, (FX - 0.005, 0.725 * s, 0.20), (FX - 0.005, 0.725 * s, 0.40), 0.06, 0.062, bn, YEL, X, e=7, n=12)             # hazard plate
        for z in (0.12, 0.50, 0.63):
            rivet(b, (FX + 0.06, 0.72 * s, z), X, bn, 0.014, STEEL_L, mat=STEELM)
        rivet(b, (FX + 0.06, 0.60 * s, 0.80), X, bn, 0.014, STEEL_L, mat=STEELM)
        # hazard plate with black bars on the chamfer of the roof
        d, n = V((0, -0.24 * s, 0.27)).normalized(), V((0, 0.27 * s, 0.24)).normalized()
        mid = V((0, 0.62 * s, 0.795))
        box(b, mid + X * 0.98 + n * 0.008, mid + X * 1.37 + n * 0.008, 0.13, 0.012, bn, YEL, n, e=8, n=8)
        for x in (1.05, 1.15, 1.25, 1.33):
            box(b, mid - d * 0.115 + X * (x - 0.04) + n * 0.018, mid + d * 0.115 + X * (x + 0.04) + n * 0.018, 0.022, 0.007, bn, BLACK, n, e=6, n=8)
        # roof strap with its hook over the door
        box(b, (0.92, 0.21 * s, 0.945), (1.47, 0.21 * s, 0.945), 0.05, 0.028, bn, fr, Z, e=7, n=12, mat=STEELM)
        box(b, (1.475, 0.21 * s, 0.97), (1.475, 0.21 * s, 0.84), 0.05, 0.025, bn, fr, X, e=7, n=12, mat=STEELM)
        # a door leaf with hinges, and the amber lamp over it
        nm = 'doorL' if s > 0 else 'doorR'
        box(b, (PX1 + 0.005, 0.66 * s, 0.34), (PX1 + 0.005, 0.004 * s, 0.34), 0.32, 0.02, nm, edge(BROWN_M, STEEL, 0.9), X, e=10, bev=0.05, n=12)
        box(b, (PX1 + 0.022, 0.50 * s, 0.34), (PX1 + 0.022, 0.16 * s, 0.34), 0.20, 0.012, nm, edge(mix(BROWN_M, STEEL_D, 0.5), STEEL, 0.9), X, e=4, n=8)
        for z in (0.17, 0.52):
            box(b, (PX1 + 0.03, 0.655 * s, z), (PX1 + 0.03, 0.50 * s, z), 0.035, 0.018, nm, STEEL, X, e=6, n=8, mat=STEELM)
        b.blob((PX1 + 0.035, 0.36 * s, 0.775), Y * 0.075, 0.034, 0.03, 'amb0' if s > 0 else 'amb1', BLACK, up=X, n=10, k=6, mat=AMBERM)
        box(b, (PX1 + 0.02, 0.45 * s, 0.775), (PX1 + 0.02, 0.27 * s, 0.775), 0.05, 0.02, bn, DARK, X, e=6, n=8, mat=PIT)
    box(b, (FX, -0.50, 0.925), (FX, 0.50, 0.925), 0.07, 0.06, bn, fr, X, e=7, mat=STEELM, bev=0.1)
    box(b, (PX1 + 0.005, -0.60, 0.775), (PX1 + 0.005, 0.60, 0.775), 0.115, 0.012, bn, edge(STEEL_D, BROWN_M, 0.9), X, e=5, n=12)   # header over the door
    box(b, (PX1 + 0.03, -0.16, 0.725), (PX1 + 0.03, 0.16, 0.725), 0.05, 0.028, bn, edge(STEEL, STEEL_L), X, e=6, n=12, mat=STEELM)
    box(b, (PX1 + 0.058, -0.10, 0.725), (PX1 + 0.058, 0.10, 0.725), 0.018, 0.008, 'ambc', BLACK, X, e=5, n=8, mat=AMBERM)
    # the front rib's lamp housing on the roof
    box(b, (1.10, 0, 1.02), (1.33, 0, 1.02), 0.095, 0.075, 'rib0', edge(NAVY, NAVY_L, 0.8), Z, e=7, bev=0.18)
    p, d = LAMP['lens0']
    lamp(b, p, d, 0.05, 'rib0', 'lens0', STEEL, GLOWM, mat=STEELM)

def ribs(b):
    for i in range(8):
        a = i * D45
        bn = 'rib%d' % i
        wide = i in WIDE
        up = (rad(a) + Z).normalized()
        if i == 0:   # from the porch roof up to the hub
            pts = [V((1.24, 0, 0.975)), V((1.08, 0, 0.985))] + [dpt(0, phi_r(r), 0.03)[0] for r in (0.90, 0.78, 0.66, 0.54)]
            w = [(0.11, 0.045)] * 2 + [(0.115, 0.05), (0.11, 0.05), (0.10, 0.05), (0.085, 0.045)]
        else:
            phis = [phi_z(0.17)] + [phi_z(0.30) + (phi_r(0.53) - phi_z(0.30)) * j / 8 for j in range(9)]
            pts = [dpt(a, ph, 0.03)[0] for ph in phis]
            w = [((0.155 if wide else 0.075) * (1 - 0.45 * j / 9), 0.05 if wide else 0.042) for j in range(10)]
        if wide:
            col = lambda t, th, co: mix(YEL if 0.90 < co.z < 1.09 and hypot(co.x, co.y) < 0.98 else NAVY, NAVY_L if co.z < 0.9 else YEL_D,
                                        0.7 * ss(0.75, 0.98, abs(cos(th))))
        else:
            col = edge(STEEL, STEEL_L, 0.7)
        b.tube(pts, w, bn, col, n=12, up=up, e=6, mat=PLATE if wide else STEELM, capk=0.05)
        if wide:   # a raised yellow cap near the hub
            (p0, n0, _), (p1, _, _) = dpt(a, phi_r(0.84), 0.075), dpt(a, phi_r(0.64), 0.075)
            box(b, p0, p1, 0.125, 0.03, bn, edge(YEL, YEL_D, 0.8), n0, e=7, n=12, bev=0.2)
            for s in (-1, 1):
                rivet(b, p0.lerp(p1, 0.5) + tng(a) * 0.09 * s + n0 * 0.03, n0, bn, 0.014, STEEL_L)
        if wide and i:   # louvre grille
            (p0, n0, _), (p1, n1, _) = dpt(a, phi_z(0.40), 0.07), dpt(a, phi_z(0.80), 0.07)
            box(b, p0, p1, 0.105, 0.022, bn, edge(STEEL, STEEL_L, 0.8), n0.lerp(n1, 0.5), e=7, n=12, mat=STEELM, bev=0.2)
            for j in range(5):
                c, n, _ = dpt(a, phi_z(0.46 + 0.07 * j), 0.092)
                box(b, c - tng(a) * 0.075, c + tng(a) * 0.075, 0.017, 0.012, bn, STEEL_D if j % 2 else DARK, n, e=5, n=8, mat=STEELM)
        if not wide:   # lamp pod: a barrel along the strap, the lens at its lower end
            p, d = LAMP['lens%d' % i]
            q, n, t = dpt(a, phi_z(0.62), 0.10)
            cyl(b, q + t * 0.02, q + t * 0.27 + n * 0.02, 0.062, bn, edge(STEEL, STEEL_L, 0.6), n, n=12, mat=STEELM, bev=0.3)
            lamp(b, p, d, 0.045, bn, 'lens%d' % i, STEEL_D, GLOWM, mat=STEELM)
            for z in (0.30, 0.45, 0.98):
                c, n, _ = dpt(a, phi_z(z), 0.072)
                rivet(b, c, n, bn, 0.016, STEEL_L, mat=STEELM)
    for i in range(1, 8):   # yellow shoes with a grey clamp block
        a = i * D45
        bn = 'shoe%d' % i
        box(b, P(1.38, a, 0.012), P(1.345, a, 0.40), 0.165 if i in WIDE else 0.13, 0.12, bn, edge(YEL, YEL_D, 0.8), rad(a), e=7, bev=0.10)
        box(b, P(1.405, a, 0.20), P(1.37, a, 0.50), 0.07, 0.085, bn, edge(STEEL, STEEL_L, 0.8), rad(a), e=7, n=12, mat=STEELM, bev=0.15)
        box(b, P(1.43, a, 0.006), P(1.42, a, 0.14), 0.085, 0.07, bn, edge(STEEL_D, STEEL, 0.8), rad(a), e=7, n=12, mat=STEELM, bev=0.15)

def dome(b):
    cuts = [phi_z(z) + d for z in (0.50, 0.62, 0.90) for d in (-0.004, 0.004)]   # two rows at each colour boundary keep the bands sharp
    phis = sorted([p for p in (PHI_HUB * (j / 10) ** 1.15 for j in range(11)) if min(abs(p - c) for c in cuts) > 0.03] + cuts)
    for i in range(8):
        shell(b, i * D45, (i + 1) * D45, phis, 'panel%d' % i, panel_col(i))
    # the dark core under the plating: 0.9 of the dome about its base centre
    cp = [phi_r(0.02) * j / 9 for j in range(10)]
    b.tube([(0, 0, 0.09 + (dome_rz(p)[1] - Z0) * 0.9) for p in cp], [dome_rz(p)[0] * 0.9 for p in cp], 'core',
           lambda t, th, co: mix(DARK, STEEL_D, 0.25 + 0.6 * max(ss(0.8, 0.97, cos(8 * th) ** 2), ss(0.75, 0.95, cos(co.z * 22) ** 2))),
           n=32, up=X, mat=PIT, caps=(False, True), capk=0.05)
    for i in PORTS:   # round vents: geared frame, dark pit, glow disc, scanning bar, slats
        c, n, tx, tu = PORT[i]
        bn = 'port%d' % i
        gear = lambda t, th: 1 + 0.11 * ss(0.35, 0.65, cos(4 * th) ** 2)
        b.tube([c - n * 0.04, c + n * 0.035, c + n * 0.05], [0.20, 0.20, 0.175], bn, edge(STEEL, STEEL_L, 0.5), n=32, up=tu, mat=STEELM,
               mod=gear, capk=0.02)
        cyl(b, c + n * 0.02, c + n * 0.062, 0.160, bn, DARK, tu, n=16, mat=PIT, bev=0.05)
        b.blob(c + n * 0.060, tx * 0.142, 0.142, 0.014, 'pglow%d' % i, BLACK, up=n, n=14, k=5, mat=GLOWM)
        box(b, c + n * 0.074 - tx * 0.10, c + n * 0.074 + tx * 0.10, 0.017, 0.005, 'scan%d' % i, BLACK, n, e=4, n=8, mat=HOT)
        for v in (-0.084, -0.028, 0.028, 0.084):
            hl = sqrt(0.150 ** 2 - v ** 2)
            box(b, c + n * 0.088 + tu * v - tx * hl, c + n * 0.088 + tu * v + tx * hl, 0.013, 0.012, bn, STEEL_L, n, e=5, n=8, mat=STEELM)

def hub(b):
    lathe(b, [(0.34, 1.12), (0.53, 1.12), (0.53, 1.185), (0.49, 1.21), (0.34, 1.21)], 'hub', lambda t, th, co: mix(STEEL, STEEL_L, 0.5 * hsh(round(th / D45))), n=32, mat=STEELM)
    k = 24
    b.tube([P(0.625, 2 * pi * j / k, 1.135) for j in range(k + 1)], [0.022] * (k + 1), 'hub', BROWN_M, n=6, up=Z, mat=STEELM, caps=(False, False))
    for j in range(8):
        a = j * D45 + D45 / 2
        box(b, P(0.60, a, 1.11), P(0.65, a, 1.165), 0.03, 0.03, 'hub', STEEL, tng(a), e=6, n=8, mat=STEELM)
        rivet(b, P(0.495, j * D45 + D45 / 2, 1.20), Z, 'hub', 0.016, STEEL_L, mat=STEELM)
    b.tube([(0, 0, z) for z in (1.20, 1.235, 1.305, 1.335)], [0.45, 0.42, 0.30, 0.275], 'hub',
           lambda t, th, co: mix(STEEL, STEEL_L, ss(1.2, 1.33, co.z)), n=24, up=X, mat=STEELM, capk=0.03)
    # beacon at the rear: a small grey dome on a glowing collar
    cyl(b, (-0.36, 0, 1.22), (-0.36, 0, 1.292), 0.10, 'hub', STEEL_D, X, n=14, mat=STEELM)
    cyl(b, (-0.36, 0, 1.285), (-0.36, 0, 1.305), 0.106, 'bglow', BLACK, X, n=14, mat=GLOWM, bev=0.05)
    b.blob((-0.36, 0, 1.30), Z * 0.085, 0.088, 0.088, 'hub', STEEL_L, up=X, n=14, k=6, mat=STEELM)
    # turret: body, cabin with a window, side pods, two antennas
    cyl(b, (0, 0, 1.33), (0, 0, 1.36), 0.17, 'turret', STEEL_D, X, n=16, mat=STEELM)
    box(b, (-0.15, 0, 1.395), (0.16, 0, 1.395), 0.115, 0.045, 'turret', edge(STEEL, STEEL_L), Z, e=7, mat=STEELM)
    box(b, (-0.07, 0, 1.455), (0.105, 0, 1.455), 0.078, 0.036, 'turret', edge(STEEL_L, STEEL), Z, e=7, n=12, mat=STEELM)
    box(b, (0.106, -0.05, 1.455), (0.106, 0.05, 1.455), 0.02, 0.008, 'win', BLACK, X, e=5, n=8, mat=GLOWM)
    for s in (1, -1):
        box(b, (-0.05, 0.14 * s, 1.385), (0.09, 0.14 * s, 1.385), 0.035, 0.035, 'turret', BROWN_M, Z, e=6, n=8, mat=STEELM)
        cyl(b, (-0.11, 0.05 * s, 1.42), (-0.11, 0.05 * s, 1.50), 0.022, 'turret', STEEL_D, X, n=8, mat=STEELM)
        cyl(b, (-0.11, 0.05 * s, 1.44), (-0.11, 0.05 * s, 1.74 if s > 0 else 1.66), 0.011, 'ant', STEEL, X, n=6, mat=STEELM)

def build(b):
    base(b)
    porch(b)
    ribs(b)
    dome(b)
    hub(b)

# ------------------------------------------------------------------ clips
LIGHTS = list(LAMP) + ['pglow%d' % i for i in PORTS] + ['scan%d' % i for i in PORTS] + ['amb0', 'amb1', 'ambc', 'win', 'bglow']
MOVED = ['hub'] + ['scan%d' % i for i in PORTS]
SCALED = (LIGHTS + ['porch', 'doorL', 'doorR', 'core', 'hub', 'ant'] + ['shoe%d' % i for i in range(1, 8)] + ['rib%d' % i for i in range(8)]
          + ['panel%d' % i for i in range(8)] + ['port%d' % i for i in PORTS])
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk['turret'] = (I4,)
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['turret'] = (Rz(0.5 * sin(w)),)                       # the sensor turret sweeps
    for j, i in enumerate(PORTS):                            # a bright bar scans every vent, one after another
        fk['scan%d' % i] = (I4, tuple(PORT[i][3] * 0.085 * sin(w + j * pi / 3)))
        sc['pglow%d' % i] = uni(1 + 0.04 * sin(2 * w + j * pi / 3))
    for j, n in enumerate(LAMP):
        sc[n] = uni(1.06 + 0.10 * sin(w + j * 2 * pi / 5))
    p = 0.5 - 0.5 * cos(2 * w)
    sc['bglow'] = (1 + 0.22 * p, 1.0, 1 + 0.22 * p)          # the beacon's collar swells twice per loop
    sc['amb0'] = uni(curve([(0, 1, 's'), (20, 1, 's'), (23, 0.02, 's'), (44, 0.02, 's'), (47, 1, 's')], f))   # the door lamps take turns
    sc['amb1'] = uni(curve([(0, 0.02, 's'), (20, 0.02, 's'), (23, 1, 's'), (44, 1, 's'), (47, 0.02, 's')], f))
    return fk, planted, sc

CONSTRUCT = 72
RIB_ORDER = (4, 3, 5, 2, 6, 1, 7, 0)

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.15, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    sc['porch'] = (1.0, grow(f, 1, 12), 1.0)
    d = curve([(13, 0.02, 's'), (27, 1.0, 's')], f)          # the door leaves slide shut
    sc['doorL'] = sc['doorR'] = (1.0, d, 1.0)
    for i in range(1, 8):
        sc['shoe%d' % i] = (1.0, grow(f, 1 + 1.2 * i, 8), 1.0)
    for k, i in enumerate(RIB_ORDER):                        # ribs sprout from their shoes and meet at the top
        sc['rib%d' % i] = uni(grow(f, 10 + 1.4 * k, 11))
    cz = curve([(24, 0.02, 's'), (35, 1.0, 'o')], f)
    sc['core'] = (1.0, cz, 1.0)
    sc['hub'] = OFF if f < 36 else (1.0, 1.0, 1.0)           # the hub waits as a speck in the floor, then rises out of the core
    fk['hub'] = (I4, (0, 0, curve([(36, -0.45, 's'), (43, 0.012, 'o'), (45, 0.0, 's')], f)))
    sc['ant'] = (1.0, curve([(45, 0.02, 's'), (49, 1.08, 'o'), (51, 1.0, 's')], f), 1.0)
    for i in range(8):                                       # armour panels pop out of the core, then the vents
        t0 = 41 + 1.9 * i
        s = curve([(t0, 0.85, 's'), (t0 + 3, 1.012, 'o'), (t0 + 5, 1.0, 's')], f)
        sc['panel%d' % i] = (s, s * cz, s)               # inside the core, also while the core is still flat in the floor
        if i in PORTS:
            sc['port%d' % i] = uni(curve([(t0 + 5, 0.02, 's'), (t0 + 8, 1.08, 'o'), (t0 + 9.5, 1.0, 's')], f))
            sc['pglow%d' % i] = on(f, 62 + 0.6 * i)
            sc['scan%d' % i] = on(f, 63 + 0.6 * i)
    for j, n in enumerate(LAMP):
        sc[n] = on(f, 60 + j)
    sc['win'], sc['bglow'] = on(f, 62), on(f, 64)
    sc['amb0'], sc['ambc'], sc['amb1'] = on(f, 65), on(f, 66.5), on(f, 68)
    return fk, planted, sc

UNIT = dict(
    slug='assembly_bay_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/assembly_bay_dome_idle.png',
    describe='a wide low armoured factory dome where robots are built: a dome plated in grey steel with a navy blue band and a yellow belt, eight ribs running from yellow shoes at its foot to a grey hub with a small sensor turret and two antennas on top, wide blue ribs with slatted louvre grilles and yellow caps, narrow grey straps each carrying a round cyan lamp, round glowing cyan vents with slats in toothed gear-like steel frames, a toothed grey ring base, and on the front a boxy grey steel porch with chamfered corners, black-and-yellow hazard stripes and a heavy double sliding door under small amber lights',
    paint_style='worn riveted plate armour in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, glowing cyan vents and lamps, small glowing amber door lights.',
    paint_notes={v: 'The porch with the double door exists only on the front of the building: paint no door here.' for v in ('back',)},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
