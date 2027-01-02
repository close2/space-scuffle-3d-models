"""Machining Plant Dome (automaton_directorate heavy vehicle factory, footprint 3 x 3 cells = 3 x 3 m): a riveted grey
dome with a navy foot band and a yellow hazard belt on a sixteen-sided toothed skirt, a navy ring round its shoulder,
four furnace vents glowing orange (front, both flanks, rear), four yellow workshop cranes between them (the front
pair folded down the dome, the rear pair reaching out with hanging hooks), a geared octagonal hatch hub on top and a
chunky grey door porch facing +X.
Run: ../../kit/unit.sh buildings/machining_plant_dome stills clip=Idle clip=Construct

Glow materials are constant, so lights switch by bones: a glow panel or lens shrinks into its dark housing to go out.
Construct: porch and shoes grow from the base, the dark girder core rises, the ribs sprout from the shoes, ring and
hub come up out of the core, the armour panels pop out of it, vents and cranes unfold, then the lights come on."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import acos, asin, floor, hypot

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.63, 0.64, 0.65); STEEL_D = L(0.30, 0.31, 0.34); DARK = L(0.13, 0.14, 0.16)
NAVY = L(0.22, 0.34, 0.54); NAVY_L = L(0.34, 0.46, 0.65); NAVY_D = L(0.13, 0.20, 0.35)
YEL = L(0.85, 0.63, 0.16); YEL_D = L(0.62, 0.44, 0.11); BLACK = L(0.07, 0.07, 0.08)
BROWN = L(0.42, 0.33, 0.24); BROWN_D = L(0.27, 0.22, 0.18)
PLATE, STEELM, GLOWM, FURN, FURN_HOT, FURN_DEEP, PIT, GEARM = range(8)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.35, 0.85, 1.0), emit=1.0, rough=0.3),          # cyan lenses and light bars
    dict(name='Furnace', color=L(1.0, 0.50, 0.12), emit=0.85, rough=0.3),      # the furnace vents' glow
    dict(name='FurnaceHot', color=L(1.0, 0.72, 0.26), emit=1.0, rough=0.3),    # the hotter patch that wanders in each vent
    dict(name='FurnaceDeep', color=L(0.86, 0.27, 0.07), emit=0.7, rough=0.3),  # the cooler ends of each vent
    dict(name='Pit', rough=0.6, metallic=0.4, paint=False),                    # dark housings and the girder core
    dict(name='Gear', rough=0.5, metallic=0.5, paint=False),                   # the turning gear: unpainted, so the loop is seamless
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))

def rivet(b, p, nrm, bone, r, color, mat=0):
    """A bolt head, coarser than the kit's: this building has about a hundred of them."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=3, mat=mat)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
R, Z0, H, PW = 1.22, 0.16, 1.05, 2.2     # dome: a superellipse of revolution, radius R at z = Z0, apex at Z0 + H
HUB_R = 0.42                             # the panels end here, under the hub
RING = (0.92, 0.75)                      # the navy shoulder ring, outer and inner radius
PORCH = [(-0.62, 0.0), (0.62, 0.0), (0.62, 0.56), (0.40, 0.86), (-0.40, 0.86), (-0.62, 0.56)]   # (y, z) outline
PX0, PX1, FX = 0.60, 1.40, 1.44          # porch body from PX0 to PX1; the door frame is centred on FX
VENTS = {0: 1.02, 2: 0.80, 4: 0.97, 6: 0.80}
HZ = 0.15                                # the hub's parts were laid out for a dome 0.15 lower   # rib index (* 45 degrees) -> height of its furnace vent
CRANES = (1, 3, 5, 7)                    # ribs that carry a crane
FOLDED = (1, 7)                          # cranes folded down the dome; the others reach out
SHOES = (1, 2, 3, 4, 5, 6, 7)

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
    bone(n, (PX1, 0.58 * s, 0.30), (PX1, 0.30 * s, 0.30), 'porch')
    bone('dlens' + n[-1], (PX1, 0.27 * s, 0.33), (PX1 + 0.1, 0.27 * s, 0.33), n)
    bone('side' + n[-1], (FX + 0.03, 0.64 * s, 0.33), (FX + 0.13, 0.64 * s, 0.33), 'porch')
bone('bar', (FX + 0.03, 0, 0.87), (FX + 0.13, 0, 0.87), 'porch')
for i in SHOES:
    bone('shoe%d' % i, P(1.38, i * D45, 0), P(1.38, i * D45, 0.3), 'root')
bone('core', (0, 0, 0.09), (0, 0, 0.4), 'root')
for i in range(8):
    bone('rib%d' % i, (0.95, 0, 0.86) if i == 0 else P(1.26, i * D45, 0.22), (0.95, 0, 1.06) if i == 0 else P(1.26, i * D45, 0.45), 'root')
VENT = {}    # rib index -> (centre on the dome, normal, tangent across, tangent up)
for i, zv in VENTS.items():
    c, n, t = dpt(i * D45, phi_z(zv))
    VENT[i] = (c, n, tng(i * D45), t)
    bone('vent%d' % i, c - n * 0.05, c + n * 0.10, 'rib%d' % i)
    bone('vglow%d' % i, c + n * 0.085, c + n * 0.16, 'vent%d' % i)
    bone('vhot%d' % i, c + n * 0.085, c + n * 0.16, 'vent%d' % i)
CRANE = {}   # rib index -> (pivot, elbow, wrist)
for i in CRANES:
    a = i * D45
    pv = dpt(a, phi_r(0.80), 0.125)[0]
    if i in FOLDED:
        el, wr = dpt(a, phi_z(0.66), 0.125)[0], dpt(a, phi_z(0.44), 0.115)[0]
    else:
        el = pv + rad(a) * 0.47 - Z * 0.05
        wr = el + rad(a) * 0.03 - Z * 0.30
    CRANE[i] = (pv, el, wr)
    bone('boom%d' % i, pv, el, 'rib%d' % i)
    bone('fore%d' % i, el, wr, 'boom%d' % i)
    bone('hook%d' % i, wr, wr - Z * 0.1, 'fore%d' % i)
for i in range(8):
    bone('panel%d' % i, (0, 0, 0.08), (0, 0, 0.4), 'root')
LAMP = {}    # lens bone -> (position, direction, parent)
for s, nm in ((1, 'L'), (-1, 'R')):
    p, n, t = dpt(67.5 * s * pi / 180, phi_z(0.53), 0.035)
    LAMP['lamp' + nm] = (p, n, 'panel%d' % (1 if s > 0 else 6))
    p, n, t = dpt(152 * s * pi / 180, phi_z(0.80), 0.03)
    LAMP['spark' + nm] = (p, n, 'panel%d' % (3 if s > 0 else 4))
for n, (p, d, par) in LAMP.items():
    bone(n, p - d * 0.05, p + d * 0.05, par)
bone('ring', (0, 0, 0.08), (0, 0, 0.4), 'root')
bone('hub', (0, 0, 0.08), (0, 0, 0.4), 'root')
bone('gear', (0, 0, 1.0 + HZ), (0, 0, 1.2 + HZ), 'hub')

# ------------------------------------------------------------------ helpers
def shell(b, a0, a1, phis, bone, color, nc=6, mat=0):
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
        vs.append([b.vert(P(r, a0 + (a1 - a0) * j / nc, z), color(a0 + (a1 - a0) * (j + (0.01 if j < nc / 2 else -0.01)) / nc, P(r, a0, z)), bone, 0.0)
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

NAVY_TOP = (0.37, 0.43)      # the foot band ends at one of these heights, plate by plate
YEL_TOP = (0.59, 0.66)       # and so does the hazard belt

def panel_col(i):
    """The dome's plating: a navy foot band, the yellow belt, grey plates above, with stepped borders."""
    def f(th, co):
        k = floor(th / (D45 / 2))
        h = hsh(k, 3)
        z = co.z
        if z < NAVY_TOP[k % 3 == 0]:
            return mix(STEEL_D, STEEL, 0.5) if k % 5 == 2 else mix(NAVY, NAVY_D, 0.5 * h)
        if z < YEL_TOP[(k + k // 4) % 2]:
            return mix(YEL, YEL_D, 0.5 * h)
        return mix(STEEL_D, STEEL_L, 0.25 + 0.5 * hsh(k, round(z * 5)))
    return f

def plating(t, th, co):
    """Grey skirt plates, a tone per plate."""
    return mix(STEEL_D, STEEL, 0.2 + 0.6 * hsh(round(th / (pi / 8)), round(co.z * 7)))

def slab(b, a, z0, z1, w, th, bone, color, off=0.0, mat=PLATE, rivets=True):
    """A raised armour plate lying on the dome at angle a from height z0 to z1, w wide (half) and th thick (half)."""
    (p0, n0, _), (p1, n1, _) = dpt(a, phi_z(z0), th * 0.6 + off), dpt(a, phi_z(z1), th * 0.6 + off)
    n = (n0 + n1).normalized()
    box(b, p0, p1, w, th, bone, color, n, e=7, n=12, bev=0.16, mat=mat)
    if rivets:
        for u in (0.12, 0.88):
            for s in (-1, 1):
                rivet(b, p0.lerp(p1, u) + tng(a) * w * 0.78 * s + n * th * 0.95, n, bone, 0.013, STEEL_L, mat=mat)

# ------------------------------------------------------------------ model
def base(b):
    lathe(b, [(1.0, 0), (1.44, 0), (1.44, 0.07), (1.31, 0.25), (1.0, 0.25)], 'root', plating, n=16, a0=pi / 16, sides=16)
    lathe(b, [(0.012, 0.04), (1.21, 0.04), (1.21, 0.12), (0.012, 0.12)], 'root', mix(DARK, STEEL_D, 0.5), n=32)   # floor under the core
    box(b, (PX0, 0, 0.045), (1.495, 0, 0.045), 0.72, 0.045, 'root', edge(STEEL_D, STEEL), Z, e=10, bev=0.3, n=20)   # the porch's floor slab
    for j in range(16):   # small teeth between the shoes, rivets on the skirt
        a = j * pi / 8
        if j in (0, 1, 15):
            continue
        if j % 2:
            box(b, P(1.43, a, 0.02), P(1.40, a, 0.17), 0.085, 0.06, 'root', edge(STEEL, STEEL_L), rad(a), e=7, n=12, bev=0.2)
            box(b, P(1.36, a, 0.15), P(1.29, a, 0.30), 0.12, 0.05, 'root', edge(STEEL_D, STEEL), rad(a), e=7, n=12, bev=0.2)
        for s in (-1, 1):
            rivet(b, P(1.375, a + s * 0.12, 0.165) + Z * 0.012, (rad(a) * 0.8 + Z * 0.6), 'root', 0.016, STEEL_L)

def porch(b):
    bn = 'porch'
    prism(b, PORCH, PX0, PX1, bn, lambda co: mix(STEEL_D, STEEL, ss(0.1, 0.8, co.z) * 0.8))
    fr = edge(STEEL, STEEL_L)
    for s, nm in ((1, 'L'), (-1, 'R')):
        box(b, (FX, 0.64 * s, 0.004), (FX, 0.64 * s, 0.60), 0.085, 0.052, bn, fr, X, e=7, mat=STEELM, bev=0.12)
        box(b, (FX, 0.655 * s, 0.54), (FX, 0.395 * s, 0.875), 0.085, 0.052, bn, fr, X, e=7, mat=STEELM, bev=0.12)
        box(b, (FX, 0.66 * s, 0.004), (FX, 0.66 * s, 0.17), 0.105, 0.06, bn, edge(STEEL_D, STEEL), X, e=7, n=12, mat=STEELM)   # pillar foot
        for y, z in ((0.64, 0.11), (0.64, 0.50), (0.56, 0.70), (0.44, 0.84)):
            rivet(b, (FX + 0.05, y * s, z), X, bn, 0.015, STEEL_L, mat=STEELM)
        # the clamp over the roof edge
        box(b, (1.02, 0.22 * s, 0.885), (1.49, 0.22 * s, 0.885), 0.075, 0.035, bn, fr, Z, e=7, n=12, mat=STEELM)
        box(b, (1.478, 0.22 * s, 0.92), (1.478, 0.22 * s, 0.76), 0.075, 0.021, bn, fr, X, e=7, n=12, mat=STEELM)
        # a yellow plate on the roof's chamfer
        d, n = V((0, -0.22 * s, 0.30)).normalized(), V((0, 0.30 * s, 0.22)).normalized()
        mid = V((0, 0.51 * s, 0.71))
        box(b, mid + X * 0.95 + n * 0.008, mid + X * 1.36 + n * 0.008, 0.12, 0.012, bn, edge(YEL, YEL_D, 0.85), n, e=8, n=8)
        # the pillar's light bar
        box(b, (FX + 0.047, 0.64 * s, 0.25), (FX + 0.047, 0.64 * s, 0.41), 0.03, 0.006, bn, DARK, X, e=6, n=8, mat=PIT)
        box(b, (FX + 0.05, 0.64 * s, 0.27), (FX + 0.05, 0.64 * s, 0.39), 0.017, 0.007, 'side' + nm, BLACK, X, e=5, n=8, mat=GLOWM)
        # a door leaf: slab, raised panel, hinge bars, hazard sill, round lens
        dn = 'door' + nm
        leaf = edge(mix(STEEL, BROWN, 0.35), STEEL, 0.9)
        box(b, (PX1 + 0.005, 0.56 * s, 0.30), (PX1 + 0.005, 0.03 * s, 0.30), 0.30, 0.02, dn, leaf, X, e=10, bev=0.05, n=12)
        box(b, (PX1 + 0.024, 0.46 * s, 0.34), (PX1 + 0.024, 0.09 * s, 0.34), 0.17, 0.012, dn, edge(STEEL_D, STEEL, 0.9), X, e=5, n=8)
        for z in (0.48,):
            box(b, (PX1 + 0.032, 0.555 * s, z), (PX1 + 0.032, 0.40 * s, z), 0.032, 0.016, dn, STEEL, X, e=6, n=8, mat=STEELM)
        box(b, (PX1 + 0.027, 0.53 * s, 0.065), (PX1 + 0.027, 0.07 * s, 0.065), 0.04, 0.008, dn, YEL, X, e=6, n=8)
        cyl(b, (PX1 + 0.02, 0.27 * s, 0.33), (PX1 + 0.05, 0.27 * s, 0.33), 0.075, dn, edge(STEEL, STEEL_L, 0.5), Z, n=12, mat=STEELM)
        lamp(b, (PX1 + 0.05, 0.27 * s, 0.33), X, 0.036, dn, 'dlens' + nm, STEEL_D, GLOWM, mat=STEELM)
    box(b, (FX, -0.40, 0.87), (FX, 0.40, 0.87), 0.085, 0.052, bn, fr, X, e=7, mat=STEELM, bev=0.1)
    box(b, (PX1 + 0.005, -0.56, 0.71), (PX1 + 0.005, 0.56, 0.71), 0.12, 0.014, bn, edge(STEEL_D, BROWN, 0.9), X, e=5, n=12)   # header over the door
    for z0, z1, y in ((0.0, 0.2, 0.025), (0.2, 0.4, -0.025), (0.4, 0.6, 0.025)):   # the stepped seam between the leaves
        box(b, (PX1 + 0.03, y, z0 + 0.004), (PX1 + 0.03, y, z1 + 0.012), 0.045, 0.016, bn, edge(STEEL, STEEL_L, 0.8), X, e=6, n=8, mat=STEELM)
    box(b, (FX + 0.045, -0.13, 0.87), (FX + 0.045, 0.13, 0.87), 0.036, 0.007, bn, DARK, X, e=6, n=8, mat=PIT)
    box(b, (FX + 0.049, -0.10, 0.87), (FX + 0.049, 0.10, 0.87), 0.02, 0.007, 'bar', BLACK, X, e=5, n=8, mat=GLOWM)

def crane(b, i):
    a = i * D45
    bn = 'rib%d' % i
    pv, el, wr = CRANE[i]
    t = tng(a)
    q, n, tu = dpt(a, phi_r(0.80), 0.0)
    yel = edge(YEL, YEL_D, 0.75)
    # the bracket: a yellow strap over the ring with two ears and a pin
    box(b, dpt(a, phi_r(0.95), 0.06)[0], dpt(a, phi_r(0.60), 0.06)[0], 0.10, 0.028, bn, yel, n, e=7, n=12, bev=0.15)
    for s in (-1, 1):
        box(b, q + t * 0.065 * s + n * 0.09, q + t * 0.065 * s + n * 0.165, 0.022, 0.05, bn, yel, tu, e=6, n=8, bev=0.35)
    cyl(b, pv - t * 0.10, pv + t * 0.10, 0.026, bn, STEEL_L, n, n=8, mat=STEELM)
    # boom, elbow, forearm
    up = (pv - el).cross(t).normalized()
    girder = edge(mix(BROWN, STEEL, 0.4), STEEL_L, 0.7)
    box(b, pv, el, 0.038, 0.034, 'boom%d' % i, girder, up, e=6, n=8, mat=STEELM, bev=0.3)
    for s in (-1, 1):
        box(b, el + t * 0.052 * s + (pv - el).normalized() * 0.07, el + t * 0.052 * s + (wr - el).normalized() * 0.07, 0.045, 0.014,
            'boom%d' % i, yel, t, e=5, n=8, bev=0.3)
    cyl(b, el - t * 0.075, el + t * 0.075, 0.028, 'boom%d' % i, STEEL_L, up, n=8, mat=STEELM)
    up2 = (el - wr).cross(t).normalized()
    box(b, el, wr, 0.032, 0.028, 'fore%d' % i, girder, up2, e=6, n=8, mat=STEELM, bev=0.3)
    box(b, wr + (el - wr).normalized() * 0.07, wr - (el - wr).normalized() * 0.02, 0.047, 0.04, 'fore%d' % i, yel, up2, e=6, n=8, bev=0.25)
    # cable and hook
    hn = 'hook%d' % i
    cyl(b, wr, wr - Z * 0.07, 0.009, hn, STEEL_D, t, n=6, mat=STEELM)
    box(b, wr - Z * 0.06, wr - Z * 0.105, 0.022, 0.018, hn, YEL_D, t, e=5, n=8, bev=0.25)
    r0 = rad(a)
    c = wr - Z * 0.135
    b.tube([c + Z * 0.03, c + r0 * 0.028 + Z * 0.005, c - Z * 0.03, c - r0 * 0.03 - Z * 0.005, c - r0 * 0.03 + Z * 0.012], [0.009, 0.01, 0.01, 0.008, 0.004],
           hn, STEEL_L, n=6, up=t, mat=STEELM, k=9)

def vent(b, i):
    c, n, tx, tu = VENT[i]
    bn = 'vent%d' % i
    frame = edge(STEEL, STEEL_L, 0.8)
    box(b, c - tu * 0.25 + n * 0.02, c + tu * 0.25 + n * 0.02, 0.215, 0.03, bn, edge(NAVY, NAVY_L, 0.8), n, e=8, n=12, bev=0.2)       # mounting plate
    box(b, c - tu * 0.195 + n * 0.055, c + tu * 0.195 + n * 0.055, 0.17, 0.05, bn, frame, n, e=6, n=12, mat=STEELM, bev=0.35)       # chunky frame
    box(b, c - tu * 0.14 + n * 0.10, c + tu * 0.14 + n * 0.10, 0.125, 0.012, bn, DARK, n, e=8, n=8, mat=PIT, bev=0.05)             # pit
    gn = 'vglow%d' % i
    for u0, u1, m in ((-0.128, -0.07, FURN_DEEP), (-0.07, 0.085, FURN), (0.085, 0.128, FURN_DEEP)):   # glow bands
        box(b, c + tu * u0 + n * 0.113, c + tu * u1 + n * 0.113, 0.113, 0.004, gn, BLACK, n, e=8, n=8, mat=m, bev=0.02)
    box(b, c - tu * 0.045 + n * 0.117, c + tu * 0.045 + n * 0.117, 0.10, 0.004, 'vhot%d' % i, BLACK, n, e=8, n=8, mat=FURN_HOT, bev=0.3)
    for v in (-0.075, -0.025, 0.025, 0.075):   # slats
        box(b, c + tx * v - tu * 0.135 + n * 0.128, c + tx * v + tu * 0.135 + n * 0.128, 0.011, 0.011, bn, STEEL_D, n, e=5, n=8, mat=STEELM)
    for s in (-1, 1):   # raised rim and two lugs at the lower edge
        box(b, c + tx * 0.135 * s - tu * 0.165 + n * 0.115, c + tx * 0.135 * s + tu * 0.165 + n * 0.115, 0.024, 0.022, bn, frame, n, e=6, n=8, mat=STEELM, bev=0.3)
        box(b, c + tu * 0.155 * s - tx * 0.14 + n * 0.115, c + tu * 0.155 * s + tx * 0.14 + n * 0.115, 0.024, 0.022, bn, frame, n, e=6, n=8, mat=STEELM, bev=0.3)
        box(b, c + tx * 0.09 * s - tu * 0.19 + n * 0.05, c + tx * 0.09 * s - tu * 0.26 + n * 0.035, 0.035, 0.03, bn, edge(STEEL_D, STEEL), n, e=6, n=8, mat=STEELM)
        rivet(b, c + tx * 0.185 * s + tu * 0.20 + n * 0.05, n, bn, 0.014, STEEL_L)
        rivet(b, c + tx * 0.185 * s - tu * 0.20 + n * 0.05, n, bn, 0.014, STEEL_L)

def ribs(b):
    for i in range(1, 8):
        a = i * D45
        bn = 'rib%d' % i
        up = (rad(a) + Z).normalized()
        if i in VENTS:   # wide navy rib from its shoe up to the ring
            phis = [phi_z(0.19)] + [phi_z(0.30) + (phi_r(0.90) - phi_z(0.30)) * j / 6 for j in range(7)]
            pts = [dpt(a, ph, 0.028)[0] for ph in phis]
            b.tube(pts, [(0.16 - 0.006 * j, 0.045) for j in range(8)], bn,
                   lambda t, th, co: mix(NAVY, NAVY_L, 0.7 * ss(0.75, 0.98, abs(cos(th)))), n=12, up=up, e=6, capk=0.05)
            if i != 4:
                slab(b, a, 0.36, 0.56, 0.115, 0.022, bn, edge(STEEL, STEEL_L, 0.8), off=0.045, mat=STEELM)
        else:            # narrow grey rib up to the gear, a hydraulic ram in its lower part
            phis = [phi_z(0.19)] + [phi_z(0.30) + (phi_r(0.60) - phi_z(0.30)) * j / 8 for j in range(9)]
            pts = [dpt(a, ph, 0.028)[0] for ph in phis]
            b.tube(pts, [(0.095 - 0.003 * j, 0.045) for j in range(10)], bn, edge(STEEL, STEEL_L, 0.7), n=12, up=up, e=6, mat=STEELM, capk=0.05)
            if i not in FOLDED:
                (p0, n0, _), (p1, _, _) = dpt(a, phi_z(0.36), 0.085), dpt(a, phi_z(0.66), 0.085)
                cyl(b, p0, p1, 0.028, bn, STEEL_D, n0, n=8, mat=STEELM)
                cyl(b, p0, p0.lerp(p1, 0.45), 0.04, bn, mix(STEEL, BROWN, 0.3), n0, n=8, mat=STEELM)
            crane(b, i)
    for i in VENTS:
        vent(b, i)
    for i in SHOES:   # shoes: navy under the vent ribs, grey with a yellow plate under the crane ribs
        a = i * D45
        bn = 'shoe%d' % i
        if i in VENTS:
            box(b, P(1.40, a, 0.04), P(1.30, a, 0.42), 0.19, 0.10, bn, edge(NAVY, NAVY_L, 0.8), rad(a), e=7, bev=0.14)
            box(b, P(1.42, a, 0.20), P(1.36, a, 0.36), 0.10, 0.07, bn, edge(STEEL_D, STEEL, 0.8), rad(a), e=7, n=12, mat=STEELM, bev=0.2)
        else:
            box(b, P(1.40, a, 0.04), P(1.27, a, 0.50), 0.125, 0.095, bn, edge(STEEL, STEEL_L, 0.8), rad(a), e=7, mat=STEELM, bev=0.14)
            box(b, P(1.455, a, 0.17), P(1.40, a, 0.36), 0.075, 0.03, bn, edge(YEL, YEL_D, 0.8), rad(a), e=7, n=12, bev=0.15)
        box(b, P(1.44, a, 0.004), P(1.44, a, 0.17), 0.105, 0.06, bn, edge(STEEL_D, STEEL, 0.8), rad(a), e=7, n=12, mat=STEELM, bev=0.15)

def dome(b):
    cuts = [phi_z(z) + d for z in NAVY_TOP + YEL_TOP for d in (-0.004, 0.004)]   # two rows at each colour boundary keep the bands sharp
    phis = sorted([p for p in (PHI_HUB * (j / 9) ** 1.15 for j in range(10)) if min(abs(p - c) for c in cuts) > 0.03] + cuts)
    for i in range(8):
        shell(b, i * D45, (i + 1) * D45, phis, 'panel%d' % i, panel_col(i))
    # the dark girder core under the plating: 0.9 of the dome about its base centre
    cp = [phi_r(0.02) * j / 9 for j in range(10)]
    b.tube([(0, 0, 0.09 + (dome_rz(p)[1] - Z0) * 0.9) for p in cp], [dome_rz(p)[0] * 0.9 for p in cp], 'core',
           lambda t, th, co: mix(DARK, STEEL_D, 0.25 + 0.6 * max(ss(0.8, 0.97, cos(8 * th) ** 2), ss(0.75, 0.95, cos(co.z * 22) ** 2))),
           n=24, up=X, mat=PIT, caps=(False, True), capk=0.05)
    # raised armour plates, a different set in every sector (mirrored left and right)
    for s in (1, -1):
        d = lambda deg: radians(deg) * s
        pn = lambda k: 'panel%d' % (k if s > 0 else 7 - k)
        slab(b, d(112), 0.44, 0.82, 0.15, 0.028, pn(2), edge(STEEL, STEEL_L, 0.85), mat=STEELM)      # big grey plate over the belt
        slab(b, d(112), 0.24, 0.40, 0.19, 0.03, pn(2), edge(YEL, YEL_D, 0.85))
        slab(b, d(158), 0.27, 0.52, 0.16, 0.03, pn(3), edge(NAVY, NAVY_L, 0.85))
        slab(b, d(24), 0.92, 1.08, 0.10, 0.02, pn(0), edge(STEEL_D, STEEL, 0.85), mat=STEELM, rivets=False)
        slab(b, d(64), 0.24, 0.37, 0.14, 0.028, pn(1), edge(NAVY, NAVY_L, 0.85))
        # a pipe from the flank vent down to a round lamp, and one from the rear vent to a spark gap
        for name, path in (('lamp', [(81, 0.76), (74, 0.75), (69, 0.68), (67.5, 0.59)]), ('spark', [(171, 0.92), (163, 0.91), (156, 0.87), (152, 0.82)])):
            nm = name + ('L' if s > 0 else 'R')
            p, n, par = LAMP[nm]
            pts = [dpt(d(deg), phi_z(z), 0.03)[0] for deg, z in path]
            b.tube(pts, [0.022] * len(pts), par, mix(STEEL_D, BROWN_D, 0.5), n=6, up=Z, mat=STEELM, k=9)
            if name == 'lamp':
                cyl(b, p - n * 0.02, p + n * 0.035, 0.07, par, edge(STEEL, STEEL_L, 0.5), Z, n=12, mat=STEELM)
                lamp(b, p + n * 0.035, n, 0.04, par, nm, STEEL_D, GLOWM, mat=STEELM)
            else:
                cyl(b, p - n * 0.02, p + n * 0.03, 0.04, par, STEEL_D, Z, n=8, mat=STEELM)
                b.blob(p + n * 0.04, n * 0.025, 0.028, 0.028, nm, BLACK, n=8, k=5, mat=GLOWM)

def ring_and_hub(b):
    # the navy shoulder ring, lying on the dome
    ro, ri = RING
    prof = [dome_rz(phi_r(ro))]
    for r in (ro, (ro + ri) / 2, ri):
        p = dpt(0, phi_r(r), 0.04)[0]
        prof.append((p.x, p.z))
    prof.append(dome_rz(phi_r(ri)))
    prof = [prof[0]] + prof[1:]
    lathe(b, prof, 'ring', lambda t, th, co: mix(NAVY, NAVY_D if hsh(round(th / (pi / 8))) > 0.5 else NAVY_L, 0.35 * hsh(round(th / (pi / 8)), 2)), n=48)
    for j in range(16):
        a = j * pi / 8 + pi / 16
        p, n, _ = dpt(a, phi_r(0.81), 0.04)
        rivet(b, p, n, 'ring', 0.015, STEEL_L)
    # the gear: sixteen brown teeth on a dark collar, turning under the hub
    hz = lambda pr: [(r, z + HZ) for r, z in pr]
    lathe(b, hz([(0.30, 0.97), (0.50, 0.97), (0.50, 1.035), (0.44, 1.07), (0.30, 1.07)]), 'gear', BROWN_D, n=32, mat=GEARM)
    for j in range(16):
        a = j * pi / 8
        box(b, P(0.57, a, 0.985 + HZ), P(0.42, a, 1.07 + HZ), 0.06, 0.035, 'gear', BROWN if j % 2 else mix(BROWN, YEL_D, 0.35), (rad(a) * 0.45 + Z).normalized(),
            e=6, n=8, mat=GEARM, bev=0.25)
    # the hub: a yellow collar, the grey octagon and its hatch
    lathe(b, hz([(0.20, 1.02), (0.40, 1.02), (0.40, 1.095), (0.20, 1.095)]), 'hub', edge(YEL, YEL_D), n=32)
    lathe(b, hz([(0.012, 1.08), (0.375, 1.08), (0.375, 1.135), (0.335, 1.165), (0.012, 1.165)]), 'hub',
          lambda t, th, co: mix(STEEL, STEEL_L, 0.6 * hsh(round(th / D45)) if co.z < 1.16 + HZ else 0.4), n=16, a0=pi / 8, sides=8, mat=STEELM)
    box(b, (-0.17, 0, 1.172 + HZ), (0.17, 0, 1.172 + HZ), 0.12, 0.014, 'hub', edge(STEEL_L, STEEL, 0.85), Z, e=8, n=16, mat=STEELM, bev=0.5)
    for s in (-1, 1):
        box(b, (0.185, 0.05 * s, 1.172 + HZ), (0.235, 0.05 * s, 1.172 + HZ), 0.02, 0.012, 'hub', STEEL_D, Z, e=6, n=8, mat=STEELM)
    for j in range(8):
        rivet(b, P(0.315, j * D45 + D45 / 2, 1.165 + HZ), Z, 'hub', 0.017, STEEL_L, mat=STEELM)

def build(b):
    base(b)
    porch(b)
    ribs(b)
    dome(b)
    ring_and_hub(b)

# ------------------------------------------------------------------ clips
GLOWS = ['vglow%d' % i for i in VENTS] + ['vhot%d' % i for i in VENTS]
LIGHTS = list(LAMP) + GLOWS + ['dlensL', 'dlensR', 'sideL', 'sideR', 'bar']
MOVED = ['hub'] + ['vhot%d' % i for i in VENTS]
ARMS = [n + str(i) for i in CRANES for n in ('boom', 'fore', 'hook')]
SCALED = (LIGHTS + ['porch', 'doorL', 'doorR', 'core', 'hub', 'ring'] + ['shoe%d' % i for i in SHOES] + ['rib%d' % i for i in range(8)]
          + ['panel%d' % i for i in range(8)] + ['vent%d' % i for i in VENTS] + ['boom%d' % i for i in CRANES])
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk.update({n: (I4,) for n in ARMS + ['gear']})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

def rot(axis, ang): return Matrix.Rotation(ang, 4, axis)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['gear'] = (Rz(-pi / 4 * f / IDLE),)                   # two teeth per loop: the teeth alternate between two tones
    for j, i in enumerate(CRANES):
        a = i * D45
        ph = w + j * pi / 2
        if i not in FOLDED:                                  # the reaching cranes dip and lift, the forearm stays plumb
            lift = 0.07 * sin(ph)
            fk['boom%d' % i] = (rot(tng(a), lift),)
            fk['fore%d' % i] = (rot(tng(a), -lift),)
            fk['hook%d' % i] = (rot(rad(a), 0.16 * sin(ph + 1.2)) @ rot(tng(a), 0.10 * sin(2 * ph)),)
        else:
            fk['hook%d' % i] = (rot(rad(a), 0.10 * sin(ph)),)
    for j, i in enumerate(VENTS):                            # the hot patch wanders in each furnace vent and the glow breathes
        ph = w + j * pi / 2
        fk['vhot%d' % i] = (I4, tuple(VENT[i][3] * 0.045 * sin(ph)))
        sc['vhot%d' % i] = uni(1 + 0.10 * sin(2 * ph + 1.0))
    for j, n in enumerate(LAMP):
        sc[n] = uni(1.0 + 0.12 * sin(w * (2 if n.startswith('spark') else 1) + j * 1.7))
    sc['dlensL'] = uni(1.05 + 0.10 * sin(w)); sc['dlensR'] = uni(1.05 + 0.10 * sin(w + pi))
    sc['bar'] = (1.0, 1.0, 1.0) if (f % IDLE) < 30 else (0.5, 1.0, 1.0)   # the door's status bar blinks short once a loop
    if 36 <= (f % IDLE) < 42:
        sc['bar'] = (1.0, 1.0, 1.0)
    return fk, planted, sc

CONSTRUCT = 72
RIB_ORDER = (4, 3, 5, 2, 6, 1, 7)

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
    for i in SHOES:
        sc['shoe%d' % i] = (1.0, grow(f, 1 + 1.2 * i, 8), 1.0)
    cz = curve([(9, 0.02, 's'), (22, 1.0, 'o')], f)          # the girder core rises
    sc['core'] = (1.0, cz, 1.0)
    for k, i in enumerate(RIB_ORDER):                        # ribs sprout from their shoes
        sc['rib%d' % i] = uni(grow(f, 14 + 1.4 * k, 11))
    sc['rib0'] = uni(grow(f, 30, 8))
    rs = curve([(30, 0.78, 's'), (35, 1.012, 'o'), (37, 1.0, 's')], f)   # the ring swells out of the core
    sc['ring'] = (rs, rs * cz, rs)
    sc['hub'] = OFF if f < 32 else (1.0, 1.0, 1.0)           # the hub waits as a speck in the floor, then rises out of the core
    fk['hub'] = (I4, (0, 0, curve([(32, -0.40, 's'), (39, 0.012, 'o'), (41, 0.0, 's')], f)))
    fk['gear'] = (Rz(curve([(39, 1.2, 's'), (56, 0.0, 'o')], f)),)       # the gear runs in
    for i in range(8):                                       # armour panels pop out of the core
        t0 = 36 + 1.9 * i
        s = curve([(t0, 0.85, 's'), (t0 + 3, 1.012, 'o'), (t0 + 5, 1.0, 's')], f)
        sc['panel%d' % i] = (s, s * cz, s)
    for j, i in enumerate(VENTS):                            # vents pop out of the ribs, then light
        sc['vent%d' % i] = uni(curve([(44 + 2 * j, 0.02, 's'), (48 + 2 * j, 1.08, 'o'), (50 + 2 * j, 1.0, 's')], f))
        sc['vglow%d' % i] = on(f, 60 + 1.5 * j)
        sc['vhot%d' % i] = on(f, 62 + 1.5 * j)
    for j, i in enumerate(CRANES):                           # cranes grow from their brackets and swing down into place
        t0 = 46 + 2.5 * j
        a = i * D45
        sc['boom%d' % i] = uni(curve([(t0, 0.02, 's'), (t0 + 6, 1.0, 'o')], f))
        swing = curve([(t0, -1.0, 's'), (t0 + 9, 0.06, 's'), (t0 + 12, 0.0, 's')], f)
        fk['boom%d' % i] = (rot(tng(a), swing),)
        fk['fore%d' % i] = (rot(tng(a), -swing * (0.9 if i in FOLDED else 1.0)),)
        fk['hook%d' % i] = (rot(tng(a), -0.25 * swing * sin(f * 0.9)),)
    for j, n in enumerate(LAMP):
        sc[n] = on(f, 61 + 1.5 * j)
    sc['dlensL'], sc['dlensR'] = on(f, 63), on(f, 64.5)
    sc['sideL'], sc['bar'], sc['sideR'] = on(f, 65), on(f, 66.5), on(f, 68)
    return fk, planted, sc

UNIT = dict(
    slug='machining_plant_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/machining_plant_dome_idle.png',
    describe='a wide low armoured heavy vehicle factory dome: a riveted grey steel dome with a navy blue band at its foot and a yellow belt with black-and-yellow hazard stripes, a navy blue ring round its shoulder, four square furnace vents with dark slats glowing orange in chunky grey frames on navy plates, four yellow and grey workshop crane arms with hooks on grey ribs between the vents, a grey octagonal hub with a bolted hatch plate on top above a ring of brown gear teeth, a sixteen-sided grey skirt with chunky grey, navy and yellow feet, dark pipes ending in small round cyan lamps, and on the front a chunky grey steel porch with chamfered corners, two clamps on its roof and a heavy riveted double door with two round cyan lenses and small cyan light bars',
    paint_style='worn riveted plate armour in gunmetal grey, navy blue and yellow, black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, orange glowing furnace vents, small glowing cyan lamps.',
    paint_notes={v: 'The porch with the double door exists only on the front of the building: paint no door here.' for v in ('back',)},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
