"""Fusion Reactor Dome (automaton_directorate plasma containment reactor, footprint 3 x 3 cells = 3 x 3 m): a chunky
yellow skirt with navy clamps and stepped grey vents on a sixteen-sided plinth, a navy drum with a hazard band, a
ring of windows onto the glowing plasma between grey straps that carry cyan lamps, a hazard-striped rim, a yellow
and navy cap with eight grey spokes and a hatch hub. The front (+X) has a junction box with a thick pipe elbow down
to a machine housing on the skirt; pipes climb the rear and run round the rear flanks.
Run: ../../kit/unit.sh buildings/fusion_reactor_dome stills clip=Idle clip=Construct

Glow materials are constant, so lights switch by bones: the plasma shell shrinks into the dark core to go out, a lens
shrinks into its housing, a lightning bolt shrinks into the core. The plasma is one unpainted emissive material that
takes its tones from vertex colours; two sets of brighter streaks turn in opposite directions over it (each set
repeats every 90 degrees and turns 90 degrees per loop).
Construct: skirt plates rise from the plinth, drum and dark core rise, straps sprout from their shoes, rim, window
bars and cap plates come out of the core, the hub rises and pushes out its spokes, pipes grow, then the lights."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import floor, hypot

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.63, 0.64, 0.65); STEEL_D = L(0.30, 0.31, 0.34); DARK = L(0.12, 0.13, 0.15)
NAVY = L(0.22, 0.34, 0.54); NAVY_L = L(0.34, 0.46, 0.65); NAVY_D = L(0.13, 0.20, 0.35)
YEL = L(0.86, 0.64, 0.16); YEL_D = L(0.62, 0.44, 0.11); BLACK = L(0.07, 0.07, 0.08)
COPPER = L(0.66, 0.42, 0.22); COPPER_L = L(0.82, 0.58, 0.34)
FRAME = L(0.36, 0.52, 0.58); FRAME_L = L(0.52, 0.70, 0.75)       # the window frames: steel in the plasma's light
PIPE = L(0.36, 0.37, 0.40); PIPE_L = L(0.55, 0.56, 0.58)
PL_DEEP = L(0.05, 0.45, 0.64); PL_MID = L(0.18, 0.80, 0.93); PL_BRIGHT = L(0.72, 0.95, 1.0)
PLATE, STEELM, GLOWM, PLASMA, HOT, PIT = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.30, 0.85, 1.0), emit=1.0, rough=0.3),           # cyan lenses and slit lamps
    dict(name='Plasma', emit=0.85, rough=0.3, paint=False),                     # the plasma: tones from vertex colours
    dict(name='PlasmaHot', color=L(0.86, 0.98, 1.0), emit=1.4, rough=0.3),      # lightning
    dict(name='Pit', rough=0.6, metallic=0.4, paint=False),                     # the dark core and vent pits
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def deg(d): return radians(d)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

def rivet(b, p, nrm, bone, r, color, mat=0):
    """A coarse bolt head: this building has more than a hundred."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=2, mat=mat)

def lens(b, p, nrm, r, bone, lens_bone, hood, mat=STEELM):
    """A round cyan lens in a short housing; the lens shrinks into the housing to go out."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 0.8, V(p) + nrm * r * 0.3, r * 1.45, bone, hood, ax, n=8, mat=mat)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.45, lens_bone, (0, 0, 0), up=nrm, n=8, k=4, mat=GLOWM)

# ------------------------------------------------------------------ dimensions (metres)
SK = [(1.0, 0.09), (1.41, 0.09), (1.395, 0.27), (1.20, 0.40), (1.0, 0.40)]      # the skirt's cross-section (r, z)
WALL = [(0.34, 1.09), (0.60, 1.068), (0.71, 1.045), (0.80, 1.015), (0.90, 0.965), (1.00, 0.895), (1.115, 0.83)]   # (z, r)
CAP = [(0.30, 1.33), (0.48, 1.28), (0.66, 1.205), (0.845, 1.105)]                # (r, z)
W0, W1 = 0.70, 1.00              # the window band
STAIRS = (2, 4, 6)               # skirt sectors (* 45 degrees) with a stepped vent
LOUVRES = (0, 3, 4, 7)           # spokes with a louvre in their end block
BARS = {1: (-8, 8), 2: (-11, 0, 11), 3: (0,), 4: (-8, 8), 5: (0,), 6: (-11, 0, 11), 7: (-8, 8)}   # window bars per sector, degrees
BOLTS = (-45, 90, -90, 135)      # where each lightning bolt rests, degrees

def lin(keys, x):
    if x <= keys[0][0]:
        return keys[0][1]
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * (x - x0) / (x1 - x0)
    return keys[-1][1]

def wall(z): return lin(WALL, z)
def capz(r): return lin(CAP, r)

def wpt(a, z, off=0.0):
    """Point on the wall at angle a and height z, moved `off` along the outward normal; and that normal."""
    dr = wall(z + 0.02) - wall(z - 0.02)
    n = (rad(a) * 0.04 - Z * dr).normalized()
    return P(wall(z), a, z) + n * off, n

def cpt(a, r, off=0.0):
    """Point on the cap at angle a and radius r, moved `off` along the upward normal; and that normal."""
    dz = capz(r + 0.02) - capz(r - 0.02)
    n = (rad(a) * -dz + Z * 0.04).normalized()
    return P(r, a, capz(r)) + n * off, n

# ------------------------------------------------------------------ bones
ZK = 1.18   # everything above the skirt was laid out for a lower dome and is stretched upward by this factor

RK = 0.07   # and is widened by this share, so that the drum fills the skirt as in the artwork

def zmap(z): return z if z < 0.40 else 0.40 + (z - 0.40) * ZK

def pmap(co):
    k = 1 + RK * ss(0.36, 0.50, co.z)
    return V((co.x * k, co.y * k, zmap(co.z)))

_bone = bone
def bone(name, head, tail, parent, s=1):
    h, t = V(head), V(tail)
    _bone(name, pmap(h), pmap(t), parent, s)

AX = ((0, 0, 0.1), (0, 0, 0.4))   # a bone on the axis: its x and z scale are radial, its y scale is vertical
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for k in range(8):
    bone('skirt%d' % k, P(1.2, k * D45, 0.09), P(1.2, k * D45, 0.3), 'root')
for k in (1, 7):
    bone('skl%d' % k, P(1.37, k * D45, 0.19), P(1.45, k * D45, 0.19), 'skirt%d' % k)
for n in ('drum', 'core', 'plasma', 'swirl', 'swirl2', 'bars', 'header'):
    bone(n, *AX, 'root')
for k in range(4):
    bone('bolt%d' % k, (0, 0, 0.85), (0, 0, 1.0), 'root')
for k in range(8):
    a = k * D45 + D45 / 2
    bone('strap%d' % k, wpt(a, 0.40, -0.02)[0], wpt(a, 0.60, -0.02)[0], 'root')
    p, n = wpt(a, 1.035, 0.075)
    bone('lens%d' % k, p, p + n * 0.08, 'strap%d' % k)
    bone('cap%d' % k, *AX, 'root')
for k in (1, 7):
    p, n = cpt(k * D45 + deg(-15 if k == 1 else 15), 0.70, 0.0)
    bone('capl%d' % k, p - n * 0.02, p + n * 0.06, 'cap%d' % k)
bone('hub', (0, 0, 1.27), (0, 0, 1.40), 'root')
bone('spokes', (0, 0, 1.33), (0, 0, 1.43), 'hub')
bone('jbox', (0.88, 0, 0.85), (0.98, 0, 0.85), 'root')
bone('slit', (0.88, 0, 0.86), (0.98, 0, 0.86), 'bars')
bone('rearp', (0, 0, 0.3), (0, 0, 0.5), 'root')
bone('sidep', (0, 0, 0.3), (0, 0, 0.5), 'root')

# ------------------------------------------------------------------ model
def plates(c0, c1, cell, seed=0.0):
    """A tone per plate: plates are `cell` radians wide."""
    return lambda t, th, co: mix(c0, c1, hsh(floor(th / cell), seed))

def hazard(pairs, z0, hz):
    """Black and yellow diagonal stripes, `pairs` of them round the building."""
    return lambda t, th, co: YEL if (th / (2 * pi) * pairs + 0.5 * (co.z - z0) / hz + 0.125) % 1.0 < 0.5 else BLACK

def base(b):
    lathe(b, [(0.012, 0.0), (1.44, 0.0), (1.44, 0.075), (1.41, 0.10), (0.012, 0.10)], 'root',
          lambda t, th, co: mix(STEEL_D, STEEL, 0.2 + 0.6 * hsh(round(th / (pi / 8)), 1)) if hypot(co.x, co.y) > 1.3 else mix(DARK, STEEL_D, 0.5),
          n=16, a0=pi / 16, sides=16)
    for k in range(8):   # a gate-shaped foot under every skirt plate, a tooth under every clamp
        a = k * D45
        box(b, P(1.45, a, 0.004), P(1.45, a, 0.15), 0.10, 0.04, 'root', edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.2)
        box(b, P(1.492, a, 0.0), P(1.492, a, 0.09), 0.05, 0.008, 'root', DARK, rad(a), e=8, n=8, mat=PIT, bev=0.05)
        a += D45 / 2
        box(b, P(1.45, a, 0.004), P(1.45, a, 0.09), 0.065, 0.035, 'root', edge(STEEL_D, STEEL), rad(a), e=7, n=8, mat=STEELM, bev=0.2)

def skirt(b):
    stair = [(1.0, 0.09), (1.40, 0.09), (1.40, 0.15), (1.33, 0.15), (1.33, 0.22), (1.26, 0.22), (1.26, 0.29), (1.19, 0.29), (1.19, 0.36), (1.0, 0.36)]
    for k in range(8):
        a, bn = k * D45, 'skirt%d' % k
        yel = lambda t, th, co, k=k: mix(mix(YEL, YEL_D, 0.45 * hsh(floor((th + 0.07 * k) / 0.21), k)), YEL_D, 0.35 * ss(0.2, 0.09, co.z))
        if k in STAIRS:   # two yellow cheeks and grey terraces between them
            for s in (-1, 1):
                lathe(b, SK, bn, yel, n=2, a0=a + deg(8 if s > 0 else -22.5), a1=a + deg(22.5 if s > 0 else -8))
            lathe(b, stair, bn, lambda t, th, co: mix(STEEL_D, STEEL, 0.25 + 0.6 * hsh(round(co.z * 14))), n=2, a0=a - deg(8), a1=a + deg(8), mat=STEELM)
        else:
            lathe(b, SK, bn, yel, n=6, a0=a - deg(22.5), a1=a + deg(22.5))
            for da, z in ((-13, 0.13), (-13, 0.24), (13, 0.13), (13, 0.24)):
                rivet(b, P(1.412 - (z - 0.09) * 0.08, a + deg(da), z), rad(a + deg(da)), bn, 0.015, STEEL_L)
        # the navy clamp on the joint to the next plate: big blocks and slimmer straps in turn
        a += D45 / 2
        hw = 0.15 if k % 2 == 0 else 0.105
        nav = edge(NAVY, NAVY_L, 0.8)
        sl = (rad(a) * 0.55 + Z * 0.83).normalized()
        box(b, P(1.43, a, 0.105), P(1.43, a, 0.285), hw, 0.04, bn, nav, rad(a), e=7, n=12, bev=0.2)
        box(b, P(1.435, a, 0.25), P(1.215, a, 0.415), hw, 0.04, bn, nav, sl, e=7, n=12, bev=0.2)
        box(b, P(1.467, a, 0.135), P(1.467, a, 0.255), hw * 0.6, 0.014, bn, edge(NAVY_L, STEEL_L, 0.8) if k % 2 else edge(STEEL, STEEL_L, 0.8), rad(a), e=7, n=8)
        for s in (-1, 1):
            for r, z in ((1.39, 0.325), (1.26, 0.42)):
                rivet(b, P(r, a, z) + tng(a) * hw * 0.72 * s + sl * 0.012, sl, bn, 0.015, STEEL_L)
    for k in (1, 7):   # a status lamp on either front plate
        lens(b, P(1.405, k * D45, 0.19), rad(k * D45), 0.042, 'skirt%d' % k, 'skl%d' % k, STEEL_D)
    # the machine housing under the big pipe, with a small louvre
    bn = 'skirt0'
    box(b, (1.24, 0, 0.30), (1.24, 0, 0.60), 0.17, 0.13, bn, edge(STEEL, STEEL_L, 0.8), X, e=7, n=16, mat=STEELM, bev=0.2)
    box(b, (1.33, 0, 0.12), (1.33, 0, 0.36), 0.21, 0.10, bn, edge(STEEL_D, STEEL, 0.8), X, e=7, n=12, mat=STEELM, bev=0.15)
    box(b, (1.372, 0, 0.40), (1.372, 0, 0.53), 0.085, 0.006, bn, DARK, X, e=8, n=8, mat=PIT, bev=0.05)
    for z in (0.425, 0.465, 0.505):
        box(b, (1.378, -0.075, z), (1.378, 0.075, z), 0.012, 0.009, bn, STEEL_L, X, e=5, n=8, mat=STEELM)
    for s in (-1, 1):
        rivet(b, (1.37, 0.13 * s, 0.56), X, bn, 0.015, STEEL_L, mat=STEELM)
        rivet(b, (1.43, 0.16 * s, 0.17), X, bn, 0.015, STEEL_L, mat=STEELM)

def drum(b):
    bn = 'drum'
    def navy(t, th, co):
        k = floor((th + 0.1) / (pi / 10))
        return mix(STEEL_D, STEEL, 0.5) if k % 7 == 3 else mix(NAVY, NAVY_D if hsh(k) > 0.5 else NAVY_L, 0.45 * hsh(k, 2))
    lathe(b, [(0.95, 0.34), (1.09, 0.34), (1.068, 0.60), (0.95, 0.60)], bn, navy, n=48)
    lathe(b, [(0.95, 0.60), (1.085, 0.60), (1.085, 0.665), (0.95, 0.665)], bn, hazard(21, 0.60, 0.065), n=84)
    lathe(b, [(0.95, 0.665), (1.07, 0.665), (1.066, 0.70), (1.04, 0.712), (0.95, 0.712)], bn, plates(FRAME, FRAME_L, pi / 7), n=48, mat=STEELM)
    for s in (-1, 1):   # a slatted vent on either flank
        a = s * pi / 2
        c, t = P(1.082, a, 0.47), tng(a)
        box(b, c - t * 0.20, c + t * 0.20, 0.105, 0.032, bn, edge(STEEL, STEEL_L, 0.85), rad(a), e=7, n=12, mat=STEELM, bev=0.25)
        box(b, c - t * 0.155 + rad(a) * 0.03, c + t * 0.155 + rad(a) * 0.03, 0.072, 0.006, bn, DARK, rad(a), e=8, n=8, mat=PIT, bev=0.05)
        for j in range(5):
            p = c + t * (j - 2) * 0.062 + rad(a) * 0.04
            box(b, p - Z * 0.068, p + Z * 0.068, 0.013, 0.011, bn, STEEL_D, rad(a), e=5, n=8, mat=STEELM)
        for sx in (-1, 1):
            for sz in (-1, 1):
                rivet(b, c + t * 0.178 * sx + Z * 0.082 * sz + rad(a) * 0.032, rad(a), bn, 0.013, STEEL_L, mat=STEELM)

def streak(b, a0, a1, z0, z1, h, bone, c0, c1, off, seg=6):
    """A lens-shaped patch lying on the plasma from (a0, z0) to (a1, z1), h high in the middle."""
    b.charts.append([0.2, 0.1, []])
    top, bot = [], []
    uv = lambda j, hi: (0.2 * j / seg, 0.1 if hi else 0.0)   # real atlas texels, so that the bake keeps the vertex colours
    for j in range(seg + 1):
        u = j / seg
        a, z, w = a0 + (a1 - a0) * u, z0 + (z1 - z0) * u, h * sin(pi * u) ** 0.7
        col = mix(c0, c1, sin(pi * u))
        top.append(b.vert(wpt(a, z + w, off)[0], col, bone, 0.0))
        bot.append(top[-1] if j in (0, seg) else b.vert(wpt(a, z - w, off)[0], mix(c0, col, 0.5), bone, 0.0))
    for j in range(seg):
        q = [(bot[j], uv(j, 0)), (bot[j + 1], uv(j + 1, 0)), (top[j + 1], uv(j + 1, 1)), (top[j], uv(j, 1))]
        q = [x for i, x in enumerate(q) if not (j == 0 and i == 3) and not (j == seg - 1 and i == 2)]
        b.face([v for v, _ in q], [u for _, u in q], PLASMA, [u for _, u in q])

def plasma(b):
    # the dark core: girders under the windows and under the cap
    zs = [0.12, 0.45, 0.71, 0.80, 0.90, 1.00, 1.11]
    pts = [(0, 0, z) for z in zs] + [(0, 0, capz(r) - 0.045) for r in (0.66, 0.48, 0.30, 0.10)]
    rs = [wall(z) - 0.07 for z in zs] + [0.66, 0.48, 0.30, 0.10]
    b.tube(pts, rs, 'core', lambda t, th, co: mix(DARK, STEEL_D, 0.2 + 0.6 * max(ss(0.8, 0.97, cos(8 * th) ** 2), ss(0.75, 0.95, cos(co.z * 20) ** 2))),
           n=24, up=X, mat=PIT, caps=(False, True), capk=0.05)
    # the glowing shell: bright in the middle of the band, mottled in three tones
    def tone(t, th, co):
        v = 0.55 * cos((t - 0.5) * pi * 0.9) + 0.30 * sin(3 * th + 1 + 4 * t) + 0.22 * sin(7 * th - 2.3 - 3 * t) + 0.3 * (hsh(round(th * 9), round(t * 5)) - 0.5)
        return mix(mix(PL_DEEP, PL_MID, ss(-0.05, 0.42, v)), PL_BRIGHT, ss(0.42, 0.95, v))
    zs = [0.69, 0.75, 0.81, 0.87, 0.93, 0.98, 1.02]
    b.tube([(0, 0, z) for z in zs], [wall(z) - 0.035 for z in zs], 'plasma', tone, n=64, up=X, mat=PLASMA, caps=(False, False))
    for q in range(4):   # streaks: each set repeats every quarter turn
        a = q * pi / 2
        streak(b, a + 0.10, a + 0.62, 0.78, 0.86, 0.035, 'swirl', PL_MID, PL_BRIGHT, 0.006)
        streak(b, a + 0.85, a + 1.30, 0.93, 0.89, 0.028, 'swirl', PL_MID, PL_BRIGHT, 0.006)
        streak(b, a + 0.30, a + 0.95, 0.90, 0.80, 0.026, 'swirl2', PL_MID, mix(PL_MID, PL_BRIGHT, 0.7), 0.010)
        streak(b, a + 1.15, a + 1.50, 0.76, 0.79, 0.022, 'swirl2', PL_DEEP, PL_MID, 0.010)
    shapes = ([(-9, 0.74), (-5, 0.80), (-7, 0.85), (-1, 0.88), (-3, 0.93), (4, 0.97)], [(8, 0.73), (3, 0.79), (6, 0.84), (-2, 0.90), (1, 0.96)],
              [(-6, 0.98), (-2, 0.92), (-7, 0.87), (2, 0.82), (-1, 0.77), (7, 0.73)], [(5, 0.97), (9, 0.90), (2, 0.86), (5, 0.80), (-4, 0.75)])
    for k, (a0, sh) in enumerate(zip(BOLTS, shapes)):
        b.tube([wpt(deg(a0 + d), z, -0.022)[0] for d, z in sh], [0.004] + [0.007] * (len(sh) - 2) + [0.003], 'bolt%d' % k, BLACK, n=4, mat=HOT)

def windows(b):
    bn = 'bars'
    zs = (W0, 0.80, 0.90, W1)
    fr = lambda t, th, co: mix(FRAME, FRAME_L, 0.6 * ss(0.6, 0.98, abs(cos(th))))
    for k in range(8):   # a wide jamb under every strap
        a = k * D45 + D45 / 2
        b.tube([wpt(a, z, -0.014)[0] for z in zs], [(0.125, 0.02)] * 4, bn, fr, n=8, up=rad(a), e=6, mat=STEELM, capk=0.05)
    for k, offs in BARS.items():
        for d in offs:
            a = k * D45 + deg(d)
            b.tube([wpt(a, z, -0.012)[0] for z in zs], [(0.017, 0.02)] * 4, bn, fr, n=6, up=rad(a), e=4, mat=STEELM, capk=0.05)
    # the front sector is a plated wall behind the junction box
    prof = [(wall(z), z) for z in zs] + [(wall(z) - 0.05, z) for z in reversed(zs)]
    lathe(b, prof, bn, lambda t, th, co: mix(STEEL_D, STEEL, 0.3 + 0.5 * hsh(round(th * 6), round(co.z * 6))), n=4, a0=-deg(22.5), a1=deg(22.5), mat=STEELM)
    for a, z in ((deg(14.5), 0.80), (deg(-14.5), 0.93)):   # two slit lamps
        p, n = wpt(a, z, 0.0)
        box(b, p - tng(a) * 0.05, p + tng(a) * 0.05, 0.026, 0.008, bn, STEEL_D, n, e=6, n=8, mat=STEELM)
        box(b, p - tng(a) * 0.038 + n * 0.006, p + tng(a) * 0.038 + n * 0.006, 0.014, 0.006, 'slit', BLACK, n, e=5, n=8, mat=GLOWM)

def straps(b):
    for k in range(8):
        a, bn = k * D45 + D45 / 2, 'strap%d' % k
        hw = 0.085 if k % 2 == 0 else 0.066
        zs = (0.41, 0.56, 0.70, 0.80, 0.90, 1.00, 1.075)
        b.tube([wpt(a, z, 0.03)[0] for z in zs], [(hw, 0.04)] * len(zs), bn, edge(STEEL, STEEL_L, 0.7), n=10, up=rad(a) + Z * 0.3, e=6, mat=STEELM, capk=0.05)
        ztop = 0.60 if k in (0, 3, 4, 7) else 0.655
        (p0, n0), (p1, _) = wpt(a, 0.385, 0.055), wpt(a, ztop, 0.055)
        box(b, p0, p1, hw + 0.035, 0.05, bn, edge(YEL, YEL_D, 0.8), n0, e=7, n=12, bev=0.15)
        for s in (-1, 1):
            for u in (0.15, 0.85):
                rivet(b, p0.lerp(p1, u) + tng(a) * (hw + 0.012) * s + n0 * 0.05, n0, bn, 0.014, STEEL_L)
            p, n = wpt(a, 0.80, 0.07)
            rivet(b, p + tng(a) * hw * 0.55 * s, n, bn, 0.013, STEEL_L, mat=STEELM)
        (p0, n0), (p1, _) = wpt(a, 0.985, 0.06), wpt(a, 1.09, 0.06)   # the lamp block over the rim
        box(b, p0, p1, hw + 0.018, 0.045, bn, edge(STEEL, STEEL_L, 0.8), n0, e=7, n=12, mat=STEELM, bev=0.2)
        p, n = wpt(a, 1.035, 0.105)
        lens(b, p, n, 0.03, bn, 'lens%d' % k, STEEL_D)

def header(b):
    lathe(b, [(0.80, 0.99), (0.905, 0.99), (0.91, 1.045), (0.80, 1.045)], 'header', plates(STEEL_D, STEEL, pi / 9, 4), n=48, mat=STEELM)
    lathe(b, [(0.80, 1.045), (0.90, 1.045), (0.85, 1.115), (0.80, 1.115)], 'header', hazard(21, 1.045, 0.07), n=84)

def cslab(b, a, r0, r1, hw, bone, color, th=0.014, mat=PLATE, rivets=True):
    """A raised plate lying on the cap along the meridian at angle a from radius r0 to r1, hw wide (half)."""
    (p0, n0), (p1, n1) = cpt(a, r0, th * 0.6), cpt(a, r1, th * 0.6)
    n = (n0 + n1).normalized()
    box(b, p0, p1, hw, th, bone, color, n, e=7, n=8, bev=0.16, mat=mat)
    if rivets:
        for u in (0.14, 0.86):
            for s in (-1, 1):
                rivet(b, p0.lerp(p1, u) + tng(a) * hw * 0.75 * s + n * th * 0.95, n, bone, 0.013, STEEL_L, mat=mat)

def cap(b):
    prof = [(0.845, 1.105), (0.66, 1.205), (0.48, 1.28), (0.33, 1.322), (0.33, 1.28), (0.845, 1.06)]
    for k in range(8):
        lathe(b, prof, 'cap%d' % k, mix(YEL, YEL_D, 0.1 + 0.4 * hsh(k, 7)), n=6, a0=k * D45 - deg(22.5), a1=k * D45 + deg(22.5))
    nav, gry = edge(NAVY, NAVY_L, 0.85), edge(STEEL, STEEL_L, 0.85)
    cslab(b, 0.0, 0.44, 0.80, 0.115, 'cap0', nav)                                   # the navy stripe down the front
    cslab(b, pi, 0.42, 0.56, 0.10, 'cap4', gry, mat=STEELM)
    for s in (1, -1):
        d = lambda x: deg(x) * s
        cn = lambda k: 'cap%d' % (k if s > 0 else 8 - k)
        cslab(b, d(59), 0.56, 0.80, 0.075, cn(1), nav)
        cslab(b, d(34), 0.43, 0.57, 0.06, cn(1), gry, mat=STEELM, rivets=False)
        cslab(b, d(90), 0.42, 0.66, 0.105, cn(2), nav)
        cslab(b, d(90), 0.70, 0.81, 0.13, cn(2), edge(YEL_D, YEL, 0.85), rivets=False)
        cslab(b, d(124), 0.60, 0.80, 0.07, cn(3), nav)
        cslab(b, d(146), 0.60, 0.80, 0.07, cn(3), nav, rivets=False)
        cslab(b, d(169), 0.58, 0.80, 0.045, cn(4), nav, rivets=False)
        k = 1 if s > 0 else 7                                                      # a small lamp on the cap
        p, n = cpt(k * D45 - d(15), 0.70, 0.015)
        lens(b, p, n, 0.028, 'cap%d' % k, 'capl%d' % k, STEEL_D)

def hub(b):
    for k in range(8):   # spokes: a chunky arm to an end block over the rim
        a = k * D45 + D45 / 2
        b.tube([cpt(a, r, 0.035)[0] for r in (0.34, 0.50, 0.66)], [(0.06, 0.04), (0.07, 0.04), (0.08, 0.04)], 'spokes', edge(STEEL, STEEL_L, 0.7),
               n=10, up=Z, e=6, mat=STEELM, capk=0.05)
        (p0, n), (p1, _) = cpt(a, 0.62, 0.05), cpt(a, 0.83, 0.05)
        box(b, p0, p1, 0.115, 0.055, 'spokes', edge(STEEL, STEEL_L, 0.8), n, e=7, n=12, mat=STEELM, bev=0.2)
        if k in LOUVRES:
            box(b, cpt(a, 0.665, 0.108)[0], cpt(a, 0.795, 0.108)[0], 0.078, 0.006, 'spokes', DARK, n, e=8, n=8, mat=PIT, bev=0.05)
            for r in (0.69, 0.73, 0.77):
                c = cpt(a, r, 0.116)[0]
                box(b, c - tng(a) * 0.072, c + tng(a) * 0.072, 0.011, 0.008, 'spokes', STEEL_L, n, e=5, n=8, mat=STEELM)
        else:
            for s in (-1, 1):
                rivet(b, cpt(a, 0.73, 0.105)[0] + tng(a) * 0.07 * s, n, 'spokes', 0.016, STEEL_L, mat=STEELM)
    lathe(b, [(0.012, 1.27), (0.40, 1.27), (0.40, 1.325), (0.365, 1.345), (0.012, 1.345)], 'hub', plates(STEEL_D, STEEL, D45, 2), n=32, mat=STEELM)
    lathe(b, [(0.19, 1.34), (0.285, 1.34), (0.285, 1.385), (0.265, 1.405), (0.21, 1.405), (0.19, 1.385)], 'hub', edge(YEL, YEL_D), n=32)
    lathe(b, [(0.012, 1.34), (0.20, 1.34), (0.20, 1.388), (0.012, 1.388)], 'hub', mix(STEEL, STEEL_L, 0.3), n=24, mat=STEELM)
    for k in range(4):   # the hatch's four notches
        a = k * pi / 2
        box(b, P(0.125, a, 1.39), P(0.20, a, 1.39), 0.032, 0.005, 'hub', DARK, Z, e=8, n=8, mat=PIT, bev=0.05)
    for k in range(8):
        rivet(b, P(0.33, k * D45, 1.345), Z, 'hub', 0.016, STEEL_L, mat=STEELM)

def pipes(b):
    pipe = lambda t, th, co: mix(PIPE, PIPE_L, 0.8 * ss(0.3, 0.95, sin(th)))
    cop = edge(COPPER, COPPER_L, 0.6)
    # front: the junction box, its copper flange and the thick elbow down to the housing
    bn = 'jbox'
    (p0, n), (p1, _) = wpt(0, 0.74, 0.05), wpt(0, 0.98, 0.05)
    box(b, p0, p1, 0.17, 0.07, bn, edge(STEEL, STEEL_L, 0.8), n, e=7, n=16, mat=STEELM, bev=0.18)
    box(b, wpt(0, 0.775, 0.125)[0], wpt(0, 0.945, 0.125)[0], 0.125, 0.012, bn, edge(STEEL_L, STEEL, 0.8), n, e=7, n=8, mat=STEELM)
    for sy in (-1, 1):
        for z in (0.79, 0.93):
            rivet(b, wpt(0, z, 0.135)[0] + Y * 0.10 * sy, n, bn, 0.015, STEEL_L, mat=STEELM)
    c = wpt(0, 0.86, 0.13)[0]
    cyl(b, c, c + n * 0.05, 0.115, bn, cop, Y, n=10)
    b.tube([c, (1.20, 0, 0.885), (1.255, 0, 0.83), (1.26, 0, 0.72), (1.26, 0, 0.59)], [0.085] * 5, bn, pipe, n=10, up=Y, k=9, mat=STEELM, caps=(False, False))
    cyl(b, (1.26, 0, 0.655), (1.26, 0, 0.71), 0.103, bn, cop, Y, n=10)
    for a0, z0, a1 in ((-14.5, 0.80, -15.5), (-10.5, 0.74, -11.5)):   # two thin pipes down to the skirt
        pts = [wpt(deg(a0), z0, -0.01)[0], wpt(deg(a0), z0, 0.07)[0], wpt(deg(a1), z0 - 0.17, 0.085)[0], P(1.18, deg(a1), 0.50), P(1.18, deg(a1), 0.39)]
        b.tube(pts, [0.021] * 5, bn, pipe, n=6, up=rad(deg(a0)), k=8, mat=STEELM)
    # rear: three pipes from the cap down the wall into a manifold
    bn = 'rearp'
    for j, d in enumerate((-9.5, 0, 9.5)):
        a, h = pi + deg(d), 0.05 if j == 1 else 0.0
        rz = [(0.55, 1.23), (0.62, 1.30 + h), (0.86, 1.23 + h), (1.04, 1.15 + h), (1.125, 1.02), (1.13, 0.85), (1.12, 0.68)]
        b.tube([P(r, a, z) for r, z in rz], [0.043] * len(rz), bn, pipe, n=8, up=rad(a), k=11, mat=STEELM)
        cyl(b, P(1.13, a, 0.80 + 0.07 * j), P(1.13, a, 0.84 + 0.07 * j), 0.056, bn, cop, rad(a), n=8)
    c = P(1.125, pi, 0.655)
    box(b, c - Y * 0.24, c + Y * 0.24, 0.07, 0.075, bn, edge(STEEL, STEEL_L, 0.85), X, e=7, n=12, mat=STEELM, bev=0.2)
    # rear flanks: a pipe out of the wall and round the skirt, and a lower one along the skirt's face
    bn = 'sidep'
    for s in (1, -1):
        b.side = s
        d = deg
        pts = ([wpt(d(100), 0.78, -0.01)[0], wpt(d(100), 0.78, 0.10)[0], P(1.21, d(100.5), 0.60), P(1.30, d(103), 0.47)]
               + [P(1.31, d(x), 0.435) for x in (110, 120, 130, 140, 150)] + [P(1.35, d(156), 0.40), P(1.44, d(160), 0.30), P(1.45, d(160), 0.11)])
        b.tube(pts, [0.06] * len(pts), bn, pipe, n=8, up=Z, k=22, mat=STEELM)
        for x in (114, 146):
            cyl(b, P(1.31, d(x - 1.4), 0.435), P(1.31, d(x + 1.4), 0.435), 0.074, bn, cop, Z, n=8)
        cyl(b, wpt(d(100), 0.78, 0.03)[0], wpt(d(100), 0.78, 0.075)[0], 0.08, bn, cop, Z, n=8)
        pts = [P(1.455, d(116), 0.10)] + [P(1.455, d(x), 0.235) for x in (118, 124, 132, 140, 148, 153)] + [P(1.455, d(155), 0.10)]
        b.tube(pts, [0.045] * len(pts), bn, pipe, n=8, up=Z, k=14, mat=STEELM)
    b.side = 1

def build(b):
    vert = b.vert
    b.vert = lambda co, color, bone, t: vert(pmap(co), color, bone, t)   # colour functions still see the layout heights
    base(b)
    skirt(b)
    drum(b)
    plasma(b)
    windows(b)
    straps(b)
    header(b)
    cap(b)
    hub(b)
    pipes(b)

# ------------------------------------------------------------------ clips
LENSES = ['lens%d' % k for k in range(8)] + ['skl1', 'skl7', 'capl1', 'capl7', 'slit']
BOLTN = ['bolt%d' % k for k in range(4)]
TURNED = ['swirl', 'swirl2'] + BOLTN
MOVED = ['hub']
SCALED = (LENSES + BOLTN + ['skirt%d' % k for k in range(8)] + ['strap%d' % k for k in range(8)] + ['cap%d' % k for k in range(8)]
          + ['drum', 'core', 'plasma', 'swirl', 'swirl2', 'bars', 'header', 'hub', 'spokes', 'jbox', 'rearp', 'sidep'])
OFF = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk.update({n: (I4,) for n in TURNED})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
BOLT_ON = {'bolt0': ((0, 3, 0.0), (22, 26, 135.0), (45, 48, 0.0)), 'bolt1': ((0, 2, 0.0), (12, 15, -138.0), (34, 37, -180.0), (47, 48, 0.0)),
           'bolt2': ((0, 1, 0.0), (7, 10, 45.0), (28, 31, 180.0), (48, 48, 0.0)), 'bolt3': ((0, 4, 0.0), (17, 20, 178.0), (39, 42, -90.0), (46, 48, 0.0))}

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['swirl'] = (Rz(pi / 2 * f / IDLE),)                   # the plasma streaks drift round, the two sets against each other
    fk['swirl2'] = (Rz(-pi / 2 * f / IDLE),)
    p = 1 + 0.006 * sin(w)
    sc['plasma'] = (p, 1.0, p)
    for n, on in BOLT_ON.items():                            # lightning jumps from window to window
        sc[n] = OFF
        for f0, f1, dg in on:
            if f0 <= f <= f1:
                sc[n] = (1.0, 1.0, 1.0) if dg == 0.0 else (1.0, 0.92 + 0.16 * hsh(f, dg), 1.0)
                fk[n] = (Rz(radians(dg)),)
    for k in range(8):                                       # a pulse runs round the strap lamps
        sc['lens%d' % k] = uni(1 + 0.22 * max(0.0, cos(w - k * D45)) ** 4 - 0.22 * max(0.0, cos(k * D45)) ** 4)
    sc['skl1'] = uni(1 + 0.12 * sin(w)); sc['skl7'] = uni(1 - 0.12 * sin(w))
    sc['capl1'] = uni(1 + 0.15 * sin(2 * w)); sc['capl7'] = uni(1 - 0.15 * sin(2 * w))
    sc['slit'] = (1.0, 1.0, 1.0) if f % IDLE < 30 or 36 <= f % IDLE < 42 else (0.45, 1.0, 1.0)
    return fk, planted, sc

CONSTRUCT = 72
STRAP_ORDER = (4, 3, 5, 2, 6, 1, 7, 0)

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.15, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for k in range(8):                                       # skirt plates rise out of the plinth, round from the rear
        sc['skirt%d' % k] = (1.0, grow(f, 1 + 1.2 * ((k + 4) % 8), 9), 1.0)
    sc['drum'] = (1.0, curve([(6, 0.02, 's'), (18, 1.0, 'o')], f), 1.0)
    cz = curve([(8, 0.02, 's'), (24, 1.0, 'o')], f)          # the girder core rises
    sc['core'] = (1.0, cz, 1.0)
    for j, k in enumerate(STRAP_ORDER):                      # straps sprout from their shoes
        sc['strap%d' % k] = uni(grow(f, 17 + 1.3 * j, 10))
    s = curve([(26, 0.84, 's'), (31, 1.012, 'o'), (33, 1.0, 's')], f)    # the rim and the window bars come out of the core
    sc['header'] = (s, cz, s)
    s = curve([(29, 0.90, 's'), (34, 1.006, 'o'), (36, 1.0, 's')], f)
    sc['bars'] = (s, cz, s)
    for k in range(8):                                       # cap plates pop out of the core
        t0 = 34 + 1.5 * ((k + 4) % 8)
        u = curve([(t0, 0.0, 's'), (t0 + 3, 1.08, 'o'), (t0 + 5, 1.0, 's')], f)
        sc['cap%d' % k] = (0.85 + 0.15 * u, (0.92 + 0.08 * min(u, 1.0)) * cz, 0.85 + 0.15 * u)
    sc['hub'] = OFF if f < 44 else (1.0, 1.0, 1.0)           # the hub rises out of the core and pushes out its spokes
    fk['hub'] = (I4, (0, 0, curve([(44, -0.20, 's'), (50, 0.012, 'o'), (52, 0.0, 's')], f)))
    sc['spokes'] = OFF if f < 49 else uni(curve([(49, 0.25, 's'), (56, 1.03, 'o'), (58, 1.0, 's')], f))
    sc['sidep'] = uni(grow(f, 43, 9))
    sc['jbox'] = uni(grow(f, 47, 8))
    sc['rearp'] = OFF if f < 51 else uni(grow(f, 51, 8, 0.6))
    p = curve([(57, 0.90, 's'), (59.5, 1.008, 'o'), (62, 1.0, 's')], f)   # the plasma lights: the shell swells out of the core
    sc['plasma'] = sc['swirl'] = sc['swirl2'] = (p, cz, p)
    for k, n in enumerate(BOLTN):                            # the first bolts strike
        t0 = 60 + 1.5 * k
        sc[n] = OFF if f < t0 or f in (t0 + 2, t0 + 3, t0 + 6) else (1.0, 1.0, 1.0)
    for k in range(8):
        sc['lens%d' % k] = on(f, 60 + 0.9 * k)
    sc['skl1'], sc['skl7'] = on(f, 63), on(f, 64.5)
    sc['capl1'], sc['capl7'] = on(f, 65), on(f, 66)
    sc['slit'] = on(f, 67)
    return fk, planted, sc

UNIT = dict(
    slug='fusion_reactor_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/fusion_reactor_dome_idle.png',
    describe='a round armoured fusion reactor dome: a wide yellow plated skirt with chunky navy blue clamps, stepped grey vents and small grey feet on a low grey plinth, a navy blue drum with a black-and-yellow hazard band, above it a ring of large windows with teal steel frames and thin bars through which bright cyan plasma with white lightning glows, grey riveted straps with yellow shoes and small round cyan lamps between the windows, a black-and-yellow hazard-striped rim, and a shallow yellow cap with navy blue plates, eight chunky grey spokes with louvres and a grey hub with a yellow ring round a round grey hatch; on the front a grey junction box with a copper flange and a thick grey pipe elbow down to a grey machine housing on the skirt; grey pipes with copper collars at the back',
    paint_style='worn riveted plate armour in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes, copper pipe collars, scratches, chipped paint and rust streaks, glowing cyan plasma windows and small glowing cyan lamps.',
    paint_notes={'back': 'The junction box with the thick pipe elbow exists only on the front of the building: here three thinner grey pipes come down the wall into a grey manifold.',
                 'side': 'The windows between the grey straps stay glowing cyan exactly as rendered.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
