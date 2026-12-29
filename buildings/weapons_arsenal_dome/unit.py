"""Weapons Arsenal Dome (automaton_directorate armoury, footprint 3 x 3 cells = 3 x 3 m): a square battered base in
yellow with blue corner plates and a hazard-striped lip, on it a big dome (a navy drum of plates, a hazard ledge, a
grey riveted cap and a hatch hub), four chunky yellow and blue ribs on the diagonals, four barred cyan vents on the
cap, an armoured door porch facing +X with two pipes up to the cap, a generator block at the rear, and on both
flanks a cage of three big brass shells, an ammunition belt chute up to a hatch in the drum, and a missile rack.
Run: ../../kit/unit.sh buildings/weapons_arsenal_dome stills clip=Idle clip=Construct

It has no weapon, so no fx_muzzle. Glow materials are constant, so lights switch by bones: a lens or glow panel
shrinks into its dark housing to go out. Angular parts are flat-shaded prisms (`prism`, `slab`), which cost 8 to 16
vertices each; `XF` turns a part about the Z axis so that the four corners and the four vents are built once."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import acos, floor, hypot, sqrt

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.64, 0.65, 0.66); STEEL_D = L(0.29, 0.30, 0.33); DARK = L(0.12, 0.13, 0.15)
NAVY = L(0.19, 0.31, 0.55); NAVY_L = L(0.32, 0.45, 0.66); NAVY_D = L(0.12, 0.19, 0.35)
YEL = L(0.86, 0.65, 0.17); YEL_L = L(0.93, 0.77, 0.34); YEL_D = L(0.60, 0.44, 0.11); BLACK = L(0.07, 0.07, 0.08)
BROWN = L(0.36, 0.27, 0.20); BRASS = L(0.62, 0.50, 0.22); BRASS_D = L(0.40, 0.32, 0.14); DOOR = L(0.36, 0.34, 0.33)
PLATE, STEELM, GLOWM, HOT, AMBERM, PIT = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.22, 0.74, 0.92), emit=0.9, rough=0.3),      # vent panels, lenses
    dict(name='GlowHot', color=L(0.74, 0.95, 1.0), emit=1.4, rough=0.3),    # the bright bars inside each vent
    dict(name='Amber', color=L(1.0, 0.58, 0.14), emit=1.1, rough=0.3),      # beacons
    dict(name='Pit', rough=0.6, metallic=0.4, paint=False),                 # dark housings under the glow
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
XF = [I4]   # every vertex goes through XF[0] (a turn about Z) before it is stored

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def rz(a, p): return Rz(a) @ V(p)
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
DECK = 0.50                               # top of the base
WALL0, WALL1, LIP = 1.34, 1.225, 1.245    # base wall: apothem at z = 0.10 and at z = 0.43; the hazard lip
DRUM = [(1.20, 0.56), (1.19, 0.75), (1.15, 0.92), (1.09, 1.05)]   # (r, z) of the navy drum
CR, CZ, CH, PW = 1.08, 1.11, 0.47, 2.2    # cap: a superellipse of revolution, radius CR at z = CZ, apex at CZ + CH
PORCH = [(-0.72, 0.0), (0.72, 0.0), (0.72, 0.74), (0.50, 1.02), (-0.50, 1.02), (-0.72, 0.74)]   # (y, z) outline
PX0, PX1 = 0.95, 1.42
REAR = [(-0.52, 0.0), (0.52, 0.0), (0.52, 0.62), (0.38, 0.80), (-0.38, 0.80), (-0.52, 0.62)]
RIBS = [(45 + 90 * i) * D for i in range(4)]
VENT_R = 0.84
CHX = 0.10                                # the chute's x
CHA, CHB = V((CHX, 1.43, 0.12)), V((CHX, 1.20, 0.90))   # the belt's line, from the foot to the hatch in the drum
CHD = (CHB - CHA).normalized()
CHN = V((0, CHD.z, -CHD.y))               # the chute's outward normal
PITCH = 0.09

def cap_rz(phi):
    return CR * cos(phi) ** (2 / PW), CZ + CH * sin(phi) ** (2 / PW)

def phi_r(r): return acos((r / CR) ** (PW / 2))

def cpt(a, phi, off=0.0):
    """Point on the cap at angle a and profile parameter phi, moved `off` along the normal; the normal; the tangent
    up the meridian."""
    r, z = cap_rz(phi)
    (r0, z0), (r1, z1) = cap_rz(max(phi - 0.01, 0.0)), cap_rz(phi + 0.01)
    t = V((r1 - r0, z1 - z0)).normalized()
    n = rad(a) * t.y - Z * t.x
    return P(r, a, z) + n * off, n, rad(a) * t.x + Z * t.y

def drum_r(z):
    for (r0, z0), (r1, z1) in zip(DRUM, DRUM[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * (z - z0) / (z1 - z0)
    return DRUM[-1][0]

def dpt(a, z, off=0.0):
    """Point on the drum at angle a and height z, moved `off` outward."""
    return P(drum_r(z) + off, a, z)

VENT = {}   # vent index -> (centre, normal, tangent across, tangent up), in world space
for i in range(4):
    c, n, t = cpt(i * pi / 2, phi_r(VENT_R))
    VENT[i] = (c, n, tng(i * pi / 2), t)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
BEACON = {}   # beacon bone -> position of its housing
for i in range(4):
    bone('corner%d' % i, rz(i * pi / 2, (1.12, 1.12, 0.25)), rz(i * pi / 2, (1.12, 1.12, 0.45)), 'root')
    BEACON['beac%d' % i] = rz(i * pi / 2, (1.13, 1.13, 0.70))
    bone('beac%d' % i, BEACON['beac%d' % i], BEACON['beac%d' % i] + Z * 0.08, 'corner%d' % i)
bone('porch', (1.10, 0, 0.20), (1.10, 0, 0.45), 'root')
for n, s in (('beac4', 1), ('beac5', -1)):
    BEACON[n] = V((1.33, 0.44 * s, 1.08))
    bone(n, BEACON[n], BEACON[n] + Z * 0.08, 'porch')
for n, s in (('doorL', 1), ('doorR', -1)):
    bone(n, (PX1 + 0.01, 0.47 * s, 0.37), (PX1 + 0.01, 0.20 * s, 0.37), 'porch')
LENS = {'lensL': (V((PX1 + 0.005, 0.27, 0.885)), X), 'lensR': (V((PX1 + 0.005, -0.27, 0.885)), X),
        'lensB': (V((-1.445, 0, 0.70)), -X)}
bone('pipes', (1.02, 0, 0.85), (1.02, 0, 1.05), 'root')
bone('rear', (-1.10, 0, 0.20), (-1.10, 0, 0.45), 'root')
for n, (p, d) in LENS.items():
    bone(n, p - d * 0.03, p + d * 0.05, 'rear' if n == 'lensB' else 'porch')
bone('drum', (0, 0, DECK), (0, 0, 0.8), 'root')
for i, a in enumerate(RIBS):
    bone('rib%d' % i, P(1.12, a, 0.53), P(1.12, a, 0.78), 'root')
bone('cap', (0, 0, 0.60), (0, 0, 0.9), 'root')
bone('hub', (0, 0, 1.40), (0, 0, 1.6), 'cap')
for i, (c, n, tx, tu) in VENT.items():
    bone('vent%d' % i, c - n * 0.08, c + n * 0.06, 'cap')
    bone('vglow%d' % i, c + n * 0.052, c + n * 0.12, 'vent%d' % i)
    bone('scan%d' % i, c + n * 0.052, c + n * 0.12, 'vent%d' % i)
SIDES = ((1, '_l'), (-1, '_r'))
for s, sfx in SIDES:
    bone('srack' + sfx, (-0.74, 1.12, 0.28), (-0.74, 1.30, 0.28), 'root', s)
    bone('shells' + sfx, (-0.74, 1.30, 0.28), (-0.74, 1.45, 0.28), 'srack' + sfx, s)
    bone('chute' + sfx, (CHX, 1.12, 0.40), (CHX, 1.30, 0.40), 'root', s)
    bone('belt' + sfx, CHA, CHA + CHD * 0.2, 'chute' + sfx, s)
    bone('mrack' + sfx, (0.62, 1.12, 0.25), (0.62, 1.30, 0.25), 'root', s)
    bone('mis' + sfx, (0.62, 1.30, 0.25), (0.62, 1.45, 0.25), 'mrack' + sfx, s)

# ------------------------------------------------------------------ helpers
def prism(b, poly, org, u, v, w, d0, d1, bone_, color, mat=0, taper=1.0):
    """The outline poly [(pu, pv), ...] in the plane org + pu * u + pv * v, extruded along w from d0 to d1 and
    scaled by `taper` (a number or (su, sv)) about org at d1. Flat-shaded, both ends closed. color: RGB or fn(co)."""
    org, u, v, w = V(org), V(u), V(v), V(w)
    su, sv = taper if isinstance(taper, tuple) else (taper, taper)
    cf = color if callable(color) else (lambda co: color)
    m = len(poly)
    per = [0.0]
    for i in range(m):
        (y0, z0), (y1, z1) = poly[i], poly[(i + 1) % m]
        per.append(per[-1] + hypot(y1 - y0, z1 - z0))
    L_ = abs(d1 - d0)
    b.charts.append([per[-1], L_, []])
    vs = []
    for d, ku, kv in ((d0, 1.0, 1.0), (d1, su, sv)):
        row = []
        for pu, pv in poly:
            co = org + u * (pu * ku) + v * (pv * kv) + w * d
            row.append(b.vert(co, cf(co), bone_, 0.0))
        vs.append(row)
    for i in range(m):
        i1 = (i + 1) % m
        uv = ((per[i], 0), (per[i + 1], 0), (per[i + 1], L_), (per[i], L_))
        b.face((vs[0][i], vs[0][i1], vs[1][i1], vs[1][i]), uv, mat, uv)
        b.charts[-1][2][-1].smooth = False
    umin, vmin = min(p[0] for p in poly), min(p[1] for p in poly)
    for k in (0, 1):
        b.charts.append([max(p[0] for p in poly) - umin, max(p[1] for p in poly) - vmin, []])
        uv = [(pu - umin, pv - vmin) for pu, pv in poly]
        b.face(vs[k], uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

def slab(b, p0, p1, a, c, bone_, color, up, ch=0.3, mat=0, taper=1.0):
    """A hard-edged bar from p0 to p1: a across, c along `up`; ch > 0 chamfers its four long edges."""
    p0, p1 = V(p0), V(p1)
    w = (p1 - p0).normalized()
    v = V(up) - w * V(up).dot(w)
    v.normalize()
    u = v.cross(w)
    k = min(a, c) * ch
    if ch:
        poly = [(-a + k, -c), (a - k, -c), (a, -c + k), (a, c - k), (a - k, c), (-a + k, c), (-a, c - k), (-a, -c + k)]
    else:
        poly = [(-a, -c), (a, -c), (a, c), (-a, c)]
    prism(b, poly, p0, u, v, w, 0.0, (p1 - p0).length, bone_, color, mat=mat, taper=taper)

def stud(b, p, nrm, bone_, r=0.018, color=STEEL_L, mat=0):
    """A cheap bolt head on a surface with the given normal."""
    nrm = V(nrm).normalized()
    p = V(p)
    b.tube([p - nrm * r * 0.4, p + nrm * r * 0.35, p + nrm * r * 0.6], [r, r, r * 0.6], bone_, color, n=6,
           up=nrm.orthogonal(), caps=(False, True), capk=0.4, mat=mat)

def beacon(b, p, bone_, glow_bone):
    """A small amber dome lamp on a dark socket."""
    p = V(p)
    cyl(b, p - Z * 0.012, p + Z * 0.022, 0.046, bone_, STEEL_D, X, n=8, mat=STEELM)
    b.blob(p + Z * 0.05, Z * 0.045, 0.034, 0.034, glow_bone, BLACK, up=X, n=8, k=5, mat=AMBERM)

def lens(b, p, nrm, r, bone_, glow_bone):
    """A round cyan lens in a grey ring."""
    p, nrm = V(p), V(nrm)
    cyl(b, p - nrm * 0.02, p + nrm * 0.028, r * 1.45, bone_, edge(STEEL, STEEL_L, 0.9), Z, n=10, mat=STEELM)
    b.blob(p + nrm * 0.03, Y * r, r, r * 0.45, glow_bone, BLACK, up=nrm, n=8, k=5, mat=GLOWM)

def tone(c0, c1, sx=3.0, sz=5.0):
    """A colour per plate: tones between c0 and c1 in cells of 1 / sx metres along the wall and 1 / sz in height."""
    return lambda co: mix(c0, c1, hsh(round((co.x + co.y) * sx), round(co.z * sz)))

# ------------------------------------------------------------------ base
def base_col(t, th, co):
    m, tc = max(abs(co.x), abs(co.y)), min(abs(co.x), abs(co.y))
    if co.z > 0.49 and m < LIP - 0.01:                    # the deck; under the dome only Construct shows it
        return DARK if m < 0.8 else mix(STEEL_D, STEEL, 0.3 + 0.5 * hsh(round(th * 4)))
    if co.z > 0.425:                                      # hazard lip
        return YEL if round(tc / 0.104) % 2 else BLACK
    if co.z < 0.105:
        return mix(STEEL_D, STEEL, 0.5 * hsh(round(tc * 4), round(th)))
    return mix(YEL, YEL_D, 0.5 * hsh(round(tc * 4), round(th * 2)))

def base(b):
    lathe(b, [(0.8, 0), (1.38, 0), (1.38, 0.07), (WALL0, 0.10), (WALL0 - 0.004, 0.11), (WALL1 + 0.004, 0.42), (WALL1, 0.43), (LIP, 0.44), (LIP, DECK), (0.9, DECK),
              (0.75, DECK), (0.012, DECK)],
          'root', base_col, n=48, a0=pi / 4, sides=4)
    lathe(b, [(1.0, DECK), (1.235, DECK), (1.235, 0.555), (1.21, 0.58), (1.0, 0.58)], 'root',
          lambda t, th, co: mix(BROWN, STEEL_D, 0.5 * hsh(round(th * 5))), n=48, mat=STEELM)
    for i in range(4):   # corner armour, a post with a beacon, a foot that reaches the corner of the footprint
        XF[0] = Rz(i * pi / 2)
        bn = 'corner%d' % i
        prism(b, [(1.08, 1.08), (1.41, 1.08), (1.41, 1.33), (1.33, 1.41), (1.08, 1.41)], (0, 0, 0), X, Y, Z, 0.05, 0.47, bn,
              tone(NAVY, NAVY_D, 2.0, 3.0), taper=1.27 / 1.41)
        prism(b, [(1.22, 1.22), (1.5, 1.22), (1.5, 1.40), (1.40, 1.5), (1.22, 1.5)], (0, 0, 0), X, Y, Z, 0.0, 0.13, bn,
              tone(STEEL_D, STEEL), mat=STEELM, taper=0.965)
        for u, v in ((1, 0), (0, 1)):   # a grey plate with four bolts on either face
            c0 = V((1.375 if u else 1.22, 1.22 if u else 1.375, 0.17))
            c1 = V((1.325 if u else 1.175, 1.175 if u else 1.325, 0.33))
            nrm = V((u, v, 0.4)).normalized()
            slab(b, c0, c1, 0.085, 0.012, bn, STEEL, nrm, ch=0.2, mat=STEELM)
            for k in (0.12, 0.88):
                for sx in (-0.06, 0.06):
                    stud(b, c0.lerp(c1, k) + V((v, u, 0)) * sx + nrm * 0.012, nrm, bn, 0.015, STEEL_L, STEELM)
        slab(b, (1.13, 1.13, 0.44), (1.13, 1.13, 0.655), 0.085, 0.085, bn, tone(STEEL, STEEL_D, 9, 9), X, mat=STEELM)
        slab(b, (1.13, 1.13, 0.65), (1.13, 1.13, 0.69), 0.10, 0.10, bn, STEEL_L, X, mat=STEELM)
        beacon(b, (1.13, 1.13, 0.70), bn, 'beac%d' % i)
    XF[0] = I4
    for s in (1, -1):   # buttress feet on the front wall beside the porch; their toes reach x = 1.5
        slab(b, (1.39, 0.965 * s, 0.02), (1.29, 0.965 * s, 0.36), 0.075, 0.07, 'root', tone(STEEL, STEEL_D), X, mat=STEELM)
        slab(b, (1.30, 0.965 * s, 0.27), (1.255, 0.965 * s, 0.46), 0.062, 0.06, 'root', NAVY, X)
        slab(b, (1.44, 0.965 * s, 0.0), (1.44, 0.965 * s, 0.11), 0.055, 0.06, 'root', STEEL_D, X, mat=STEELM)

# ------------------------------------------------------------------ porch and rear block
def body_col(co):
    return mix(STEEL_D, STEEL, 0.25 + 0.6 * hsh(round(co.y * 3), round(co.z * 3), round(co.x * 2)))

def porch(b):
    bn = 'porch'
    prism(b, PORCH, (0, 0, 0), Y, Z, X, PX0, PX1, bn, body_col, mat=STEELM)
    FX = PX1 + 0.025
    grey = tone(STEEL, STEEL_L, 7, 4)
    for s in (1, -1):
        # the thick grey face frame and the yellow door frame inside it
        slab(b, (FX, 0.655 * s, 0.0), (FX, 0.655 * s, 0.75), 0.075, 0.03, bn, grey, X, mat=STEELM)
        slab(b, (FX, 0.69 * s, 0.71), (FX, 0.48 * s, 1.0), 0.075, 0.03, bn, grey, X, mat=STEELM)
        slab(b, (FX + 0.005, 0.495 * s, 0.0), (FX + 0.005, 0.495 * s, 0.63), 0.036, 0.03, bn, YEL, X)
        slab(b, (FX + 0.005, 0.505 * s, 0.60), (FX + 0.005, 0.36 * s, 0.775), 0.036, 0.03, bn, YEL, X)
        for z in (0.10, 0.36, 0.62):
            stud(b, (FX + 0.03, 0.675 * s, z), X, bn, 0.016, STEEL_L, STEELM)
        stud(b, (FX + 0.03, 0.60 * s, 0.86), X, bn, 0.016, STEEL_L, STEELM)
        # a door leaf with a raised panel and two hinges
        nm = 'doorL' if s > 0 else 'doorR'
        slab(b, (PX1 + 0.008, 0.47 * s, 0.37), (PX1 + 0.008, 0.004 * s, 0.37), 0.365, 0.012, nm, tone(DOOR, STEEL_D, 6, 4), X, ch=0)
        slab(b, (PX1 + 0.024, 0.40 * s, 0.37), (PX1 + 0.024, 0.07 * s, 0.37), 0.25, 0.008, nm, mix(DOOR, STEEL, 0.4), X, ch=0.25)
        slab(b, (PX1 + 0.03, 0.035 * s, 0.03), (PX1 + 0.03, 0.035 * s, 0.70), 0.022, 0.012, nm, STEEL, X, mat=STEELM)
        for z in (0.19, 0.53):
            slab(b, (PX1 + 0.034, 0.47 * s, z), (PX1 + 0.034, 0.33 * s, z), 0.032, 0.012, nm, STEEL_L, X, mat=STEELM)
        # roof strap with its hook over the door, a pillar with a foot beside the porch, a beacon block on the roof
        slab(b, (PX0 + 0.03, 0.17 * s, 1.035), (PX1 + 0.06, 0.17 * s, 1.035), 0.075, 0.022, bn, grey, Z, mat=STEELM)
        slab(b, (PX1 + 0.055, 0.17 * s, 1.055), (PX1 + 0.055, 0.17 * s, 0.84), 0.075, 0.022, bn, grey, X, mat=STEELM)
        slab(b, (1.40, 0.80 * s, 0.0), (1.40, 0.80 * s, 0.15), 0.06, 0.10, bn, tone(STEEL_D, STEEL), X, mat=STEELM)
        cyl(b, (1.41, 0.80 * s, 0.13), (1.41, 0.80 * s, 0.52), 0.034, bn, STEEL, X, n=8, mat=STEELM)
        slab(b, (1.41, 0.80 * s, 0.50), (1.41, 0.80 * s, 0.60), 0.05, 0.05, bn, STEEL_L, X, mat=STEELM)
        slab(b, (1.33, 0.44 * s, 0.98), (1.33, 0.44 * s, 1.07), 0.075, 0.075, bn, grey, X, mat=STEELM)
        beacon(b, (1.33, 0.44 * s, 1.08), bn, 'beac4' if s > 0 else 'beac5')
        lens(b, LENS['lensL' if s > 0 else 'lensR'][0], X, 0.042, bn, 'lensL' if s > 0 else 'lensR')
        # a fat pipe from the porch roof up to the cap, beside the front vent
        col = lambda t, th, co: mix(STEEL, BROWN, 0.35 + 0.3 * sin(t * 9))
        b.tube([(1.10, 0.36 * s, 0.98), (1.10, 0.36 * s, 1.20), (1.04, 0.36 * s, 1.31), (0.90, 0.35 * s, 1.36)], [0.046] * 4,
               'pipes', col, n=8, up=Y, mat=STEELM, capk=0.1)
        cyl(b, (1.10, 0.36 * s, 1.02), (1.10, 0.36 * s, 1.08), 0.066, 'pipes', STEEL_D, X, n=8, mat=STEELM)
        cyl(b, (1.085, 0.36 * s, 1.235), (1.05, 0.36 * s, 1.30), 0.06, 'pipes', STEEL_D, Y, n=8, mat=STEELM)
    slab(b, (FX, -0.48, 0.975), (FX, 0.48, 0.975), 0.03, 0.045, bn, grey, Z, mat=STEELM)                # top of the face frame
    slab(b, (FX + 0.005, -0.36, 0.775), (FX + 0.005, 0.36, 0.775), 0.03, 0.036, bn, YEL, Z)             # yellow lintel
    slab(b, (1.46, -0.50, 0.012), (1.46, 0.50, 0.012), 0.04, 0.012, bn, lambda co: YEL if round(co.y * 8) % 2 else BLACK, Z, ch=0)

def rear(b):
    bn = 'rear'
    prism(b, REAR, (0, 0, 0), Y, Z, X, -1.46, -0.98, bn, body_col, mat=STEELM)
    for j in range(5):   # louvres
        z = 0.20 + 0.085 * j
        slab(b, (-1.468, -0.31, z), (-1.468, 0.31, z), 0.012, 0.028, bn, STEEL_D if j % 2 else DARK, V((-1, 0, 0.6)), ch=0, mat=STEELM)
    for s in (1, -1):
        slab(b, (-1.468, 0.39 * s, 0.10), (-1.468, 0.39 * s, 0.63), 0.045, 0.02, bn, YEL, X)
        slab(b, (-1.44, 0.44 * s, 0.0), (-1.44, 0.44 * s, 0.15), 0.09, 0.06, bn, tone(STEEL_D, STEEL), X, mat=STEELM)
        col = lambda t, th, co: mix(STEEL, BROWN, 0.35 + 0.3 * sin(t * 9))
        b.tube([(-1.22, 0.25 * s, 0.76), (-1.22, 0.25 * s, 0.93), (-1.17, 0.25 * s, 1.0), (-1.02, 0.24 * s, 1.0)], [0.062] * 4,
               bn, col, n=8, up=Y, mat=STEELM, capk=0.1)
        cyl(b, (-1.22, 0.25 * s, 0.79), (-1.22, 0.25 * s, 0.85), 0.082, bn, STEEL_D, X, n=8, mat=STEELM)
        stud(b, (-1.47, 0.46 * s, 0.70), -X, bn, 0.018, STEEL_L, STEELM)
    slab(b, (-1.30, -0.36, 0.81), (-1.30, 0.36, 0.81), 0.10, 0.015, bn, lambda co: YEL if round(co.y * 7) % 2 else BLACK, Z, ch=0)
    lens(b, LENS['lensB'][0], -X, 0.042, bn, 'lensB')

# ------------------------------------------------------------------ dome
def drum_col(t, th, co):
    k = floor(th / (pi / 8) + 0.5)
    if co.z > 1.052:                                      # the hazard ledge
        return YEL if floor(th / (pi / 24) + 0.01) % 2 else BLACK
    return mix(NAVY, NAVY_D, 0.55 * hsh(k, co.z > 0.8))

def cap_col(t, th, co):
    r = hypot(co.x, co.y)
    return mix(STEEL_D, STEEL_L, 0.3 + 0.5 * hsh(floor(th / (pi / 5) + (0.5 if r < 0.8 else 0.0)), r < 0.8))

def dome(b):
    lathe(b, [(1.0, 0.54)] + DRUM + [(1.12, 1.055), (1.12, 1.10), (1.08, 1.125), (1.0, 1.125)], 'drum', drum_col, n=48)
    phis = [phi_r(0.26) * (j / 9) ** 1.1 for j in range(10)]
    b.tube([(0, 0, cap_rz(p)[1]) for p in phis], [cap_rz(p)[0] for p in phis], 'cap', cap_col, n=40, up=X, mat=STEELM,
           caps=(False, True), capk=0.05)
    for j in range(20):   # a ring of bolts round the cap's rim, one round the vents' height
        a = (j + 0.5) * pi / 10
        p, n, _ = cpt(a, phi_r(1.03))
        stud(b, p, n, 'cap', 0.016, STEEL_L, STEELM)
    for s in (1, -1):     # pipe pairs on the drum
        for a0, r, z0, z1 in ((56, 0.030, 0.60, 0.86), (63, 0.030, 0.60, 0.86), (116, 0.042, 0.56, 0.84), (125, 0.042, 0.56, 0.84)):
            a = a0 * D * s
            b.tube([dpt(a, z0, 0.075), dpt(a, z1 - 0.06, 0.085), dpt(a, z1, 0.06), dpt(a, z1 + 0.01, -0.03)], [r] * 4, 'drum',
                   lambda t, th, co: mix(STEEL, STEEL_D, 0.3 + 0.4 * t), n=6, up=rad(a), mat=STEELM, capk=0.2)
        a = 59.5 * D * s
        slab(b, dpt(a, 0.575, 0.075) - tng(a) * 0.10, dpt(a, 0.575, 0.075) + tng(a) * 0.10, 0.04, 0.035, 'drum', STEEL_D, Z, mat=STEELM)
    # hub: hazard ring, hatch with a hinge, a handle and a clasp
    lathe(b, [(0.30, 1.50), (0.52, 1.50), (0.52, 1.548), (0.49, 1.568), (0.30, 1.578)], 'hub',
          lambda t, th, co: YEL if floor(th / (pi / 16) + 0.01) % 2 else BLACK, n=32)
    cyl(b, (0, 0, 1.55), (0, 0, 1.625), 0.31, 'hub', edge(STEEL, STEEL_L, 0.9), X, n=24, mat=STEELM, bev=0.06)
    cyl(b, (0, 0, 1.62), (0, 0, 1.66), 0.235, 'hub', lambda t, th, co: mix(STEEL_D, STEEL, hsh(round(th * 1.5))), X, n=20, mat=STEELM, bev=0.12)
    slab(b, (-0.36, 0, 1.635), (-0.16, 0, 1.655), 0.085, 0.022, 'hub', STEEL, Z, mat=STEELM)       # hinge arm
    cyl(b, (-0.36, -0.10, 1.62), (-0.36, 0.10, 1.62), 0.032, 'hub', STEEL_D, Z, n=8, mat=STEELM)
    slab(b, (0.10, -0.24, 1.64), (0.33, -0.24, 1.60), 0.05, 0.03, 'hub', STEEL_L, Z, mat=STEELM)   # clasp
    slab(b, (0.02, -0.07, 1.675), (0.02, 0.09, 1.675), 0.022, 0.014, 'hub', STEEL_L, Z, mat=STEELM)   # handle
    for j in range(8):
        stud(b, P(0.275, (j + 0.5) * pi / 4, 1.625), Z, 'hub', 0.016, STEEL_L, STEELM)

def ribs(b):
    """Four chunky ribs on the diagonals: a grey foot, a yellow and a blue plate on the drum, two yellow ones on the cap."""
    for i, a in enumerate(RIBS):
        bn = 'rib%d' % i
        up, tg = rad(a), tng(a)
        slab(b, P(1.29, a, 0.47), P(1.27, a, 0.74), 0.125, 0.09, bn, tone(STEEL, STEEL_D, 9, 6), up, mat=STEELM)
        slab(b, P(1.37, a, 0.47), P(1.36, a, 0.61), 0.09, 0.05, bn, STEEL_D, up, mat=STEELM)
        segs = [([dpt(a, z, 0.035) for z in (0.66, 0.78, 0.905)], YEL, YEL_D, 0.118),
                ([dpt(a, z, 0.035) for z in (0.925, 0.99, 1.05)], NAVY, NAVY_L, 0.118),
                ([P(1.15, a, 1.075)] + [cpt(a, phi_r(r), 0.04)[0] for r in (1.03, 0.94, 0.82)], YEL, YEL_D, 0.115),
                ([cpt(a, phi_r(r), 0.04)[0] for r in (0.80, 0.70, 0.60, 0.515)], YEL, YEL_L, 0.105)]
        for k, (pts, c0, c1, w) in enumerate(segs):
            b.tube(pts, [(w, 0.04)] * len(pts), bn, edge(c0, c1, 0.8), n=12, up=up, e=7, capk=0.05)
            mid = pts[len(pts) // 2] if len(pts) % 2 else pts[1].lerp(pts[2], 0.5)
            nrm = (up + Z * (0.15, 0.3, 1.0, 2.2)[k]).normalized()
            for sx in (-1, 1):
                stud(b, pts[0].lerp(mid, 0.3) + tg * 0.075 * sx + nrm * 0.04, nrm, bn, 0.017, STEEL_L)
                stud(b, pts[-1].lerp(mid, 0.3) + tg * 0.075 * sx + nrm * 0.04, nrm, bn, 0.017, STEEL_L)

def vents(b):
    """Four framed vents on the cap: a dark pit, a cyan glow panel with bright bars, grey slats, a bar that scans."""
    for i in range(4):
        XF[0] = Rz(i * pi / 2)
        c, n, tx, tu = VENT[0]
        bn, gl = 'vent%d' % i, 'vglow%d' % i
        prism(b, [(-0.29, -0.20), (0.29, -0.20), (0.29, 0.20), (-0.29, 0.20)], c, tx, tu, n, -0.09, 0.05, bn,
              tone(STEEL, STEEL_D, 6, 6), mat=STEELM, taper=0.9)
        for sx in (-1, 1):   # the frame, with lugs at the corners
            slab(b, c + tx * 0.228 * sx - tu * 0.175 + n * 0.062, c + tx * 0.228 * sx + tu * 0.175 + n * 0.062, 0.036, 0.028, bn, STEEL_L, n, mat=STEELM)
            slab(b, c + tu * 0.142 * sx - tx * 0.26 + n * 0.062, c + tu * 0.142 * sx + tx * 0.26 + n * 0.062, 0.036, 0.028, bn, STEEL, n, mat=STEELM)
            for sy in (-1, 1):
                stud(b, c + tx * 0.228 * sx + tu * 0.142 * sy + n * 0.09, n, bn, 0.018, STEEL_L, STEELM)
        prism(b, [(-0.20, -0.115), (0.20, -0.115), (0.20, 0.115), (-0.20, 0.115)], c, tx, tu, n, 0.049, 0.054, bn, DARK, mat=PIT)
        prism(b, [(-0.192, -0.106), (0.192, -0.106), (0.192, 0.106), (-0.192, 0.106)], c, tx, tu, n, 0.054, 0.062, gl, BLACK, mat=GLOWM)
        for k in range(5):   # bright bars between the slats: the glow is not one flat colour
            x = -0.156 + 0.078 * k
            prism(b, [(x - 0.017, -0.095), (x + 0.017, -0.095), (x + 0.017, 0.095), (x - 0.017, 0.095)], c, tx, tu, n, 0.062, 0.068, gl, BLACK, mat=HOT, taper=(1.0, 0.9))
        for k in range(4):   # grey slats
            x = -0.117 + 0.078 * k
            slab(b, c + tx * x - tu * 0.11 + n * 0.078, c + tx * x + tu * 0.11 + n * 0.078, 0.013, 0.012, bn, STEEL_D, n, ch=0, mat=STEELM)
        slab(b, c - tx * 0.185 + n * 0.066, c + tx * 0.185 + n * 0.066, 0.016, 0.005, 'scan%d' % i, BLACK, n, ch=0, mat=HOT)
    XF[0] = I4

# ------------------------------------------------------------------ flanks
def bars(b, x0, x1, xs, top, bn):
    """A cage on the wall: uprights at xs, rails at the bottom and at `top`, arms back to the wall."""
    y = 1.478
    for x in xs:
        slab(b, (x, y, 0.0), (x, y, top + 0.02), 0.022, 0.022, bn, STEEL, Y, ch=0, mat=STEELM)
    for z in (0.024, top):
        slab(b, (x0, y - 0.002, z), (x1, y - 0.002, z), 0.022, 0.024, bn, STEEL_L if z > 0.1 else STEEL_D, Z, ch=0, mat=STEELM)
    for x in (x0, x1):
        slab(b, (x, y, top), (x, 1.20, top), 0.022, 0.022, bn, STEEL, Z, ch=0, mat=STEELM)

def flanks(b):
    for s, sfx in SIDES:
        b.side = s
        # --- three big brass shells in a cage, their points toward the front
        bn = 'srack' + sfx
        bars(b, -1.14, -0.36, (-1.14, -0.75, -0.36), 0.565, bn)
        prism(b, [(-1.17, 1.20), (-0.33, 1.20), (-0.33, 1.345), (-1.17, 1.345)], (0, 0, 0), X, Y, Z, 0.0, 0.59, bn, DARK, mat=PIT)
        for k, z in enumerate((0.115, 0.285, 0.455)):
            b.tube([(-1.10, 1.405, z), (-1.07, 1.405, z), (-0.66, 1.405, z), (-0.62, 1.405, z), (-0.52, 1.405, z), (-0.43, 1.405, z)],
                   [0.066, 0.079, 0.079, 0.074, 0.055, 0.014], 'shells' + sfx,
                   lambda t, th, co: mix(STEEL_D, STEEL, 0.4) if co.x > -0.615 else mix(BRASS, BRASS_D, 0.5 + 0.5 * sin(th * 2 + k)),
                   n=10, up=Z, mat=STEELM, capk=0.3)
        b.tube([(-1.10, 1.215, DECK), (-1.10, 1.215, 0.635), (-0.46, 1.215, 0.635), (-0.46, 1.215, DECK)], [0.013] * 4, bn, STEEL_L,
               n=5, up=Y, mat=STEELM, caps=(False, False))
        cyl(b, (-0.78, 1.215, DECK), (-0.78, 1.215, 0.635), 0.011, bn, STEEL, X, n=5, mat=STEELM)
        # --- the belt chute from a foot at the ground to a yellow hatch in the drum
        bn = 'chute' + sfx
        slab(b, CHA + CHD * 0.02 - CHN * 0.03, CHB + CHD * 0.02 - CHN * 0.03, 0.125, 0.035, bn, tone(STEEL_D, STEEL, 2, 7), CHN, mat=STEELM)
        for sx in (-1, 1):
            slab(b, CHA + CHD * 0.02 + X * 0.125 * sx + CHN * 0.005, CHB + X * 0.125 * sx + CHN * 0.005, 0.024, 0.04, bn, STEEL, CHN, mat=STEELM)
        slab(b, (CHX, 1.43, 0.0), (CHX, 1.43, 0.21), 0.17, 0.07, bn, tone(STEEL, STEEL_D, 5, 9), Y, mat=STEELM)         # foot housing
        slab(b, (CHX, 1.45, 0.0), (CHX, 1.45, 0.09), 0.20, 0.05, bn, STEEL_D, Y, mat=STEELM)
        hc = CHA + CHD * 0.80 + CHN * 0.03
        slab(b, hc - CHD * 0.085, hc + CHD * 0.10, 0.19, 0.105, bn, tone(YEL, YEL_D, 4, 9), CHN, ch=0.25)                # hatch housing
        slab(b, hc - CHD * 0.09 + CHN * 0.02, hc - CHD * 0.05 + CHN * 0.02, 0.135, 0.062, bn, DARK, CHN, ch=0.2, mat=PIT)   # its dark mouth
        for sx in (-1, 1):
            stud(b, hc + CHD * 0.06 + X * 0.14 * sx + CHN * 0.105, CHN, bn, 0.017, STEEL_L)
        for k in range(9):   # the belt: brass rounds lying across the chute
            p = CHA + CHD * (PITCH * k) + CHN * 0.038
            b.tube([p - X * 0.085, p + X * 0.045, p + X * 0.07, p + X * 0.095], [0.034, 0.034, 0.026, 0.008], 'belt' + sfx,
                   lambda t, th, co: mix(BRASS, BRASS_D, 0.2 + 0.5 * (t > 0.7)), n=6, up=CHN, mat=STEELM, capk=0.2)
        # --- six missiles seen end-on in a lower cage
        bn = 'mrack' + sfx
        bars(b, 0.40, 0.85, (0.40, 0.625, 0.85), 0.50, bn)
        prism(b, [(0.37, 1.20), (0.88, 1.20), (0.88, 1.33), (0.37, 1.33)], (0, 0, 0), X, Y, Z, 0.0, 0.525, bn, DARK, mat=PIT)
        for x in (0.515, 0.735):
            for z in (0.105, 0.255, 0.405):
                b.tube([(x, 1.30, z), (x, 1.43, z), (x, 1.455, z), (x, 1.47, z)], [0.068, 0.068, 0.05, 0.028], 'mis' + sfx,
                       lambda t, th, co: BRASS if 0.25 < t < 0.5 else mix(STEEL_D, STEEL, t), n=8, up=Z, mat=STEELM, capk=0.2)
        b.tube([(0.42, 1.215, DECK), (0.42, 1.215, 0.625), (0.84, 1.215, 0.625), (0.84, 1.215, DECK)], [0.013] * 4, bn, STEEL_L,
               n=5, up=Y, mat=STEELM, caps=(False, False))
    b.side = 1

def build(b):
    orig = b.vert
    b.vert = lambda co, color, bone_, t: orig(XF[0] @ V(co), color, bone_, t)
    base(b)
    porch(b)
    rear(b)
    dome(b)
    ribs(b)
    vents(b)
    flanks(b)

# ------------------------------------------------------------------ clips
SFX = ('_l', '_r')
LIGHTS = list(BEACON) + list(LENS) + ['vglow%d' % i for i in range(4)] + ['scan%d' % i for i in range(4)]
MOVED = ['scan%d' % i for i in range(4)] + [n + s for n in ('belt', 'shells', 'mis') for s in SFX]
SCALED = (LIGHTS + ['corner%d' % i for i in range(4)] + ['rib%d' % i for i in range(4)] + ['vent%d' % i for i in range(4)]
          + ['porch', 'doorL', 'doorR', 'pipes', 'rear', 'drum', 'cap', 'hub'] + [n + s for n in ('srack', 'chute', 'mrack', 'belt') for s in SFX])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def mirrored(v, sfx):
    return (v.x, v.y * (1 if sfx == '_l' else -1), v.z)

IDLE = 48

def idle(f):
    """The belts feed rounds up into the drum, a bright bar scans each vent, the vents breathe, the beacons flash in
    turn and the door lenses pulse."""
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    step_ = PITCH * ((f * 2 / IDLE) % 1.0)   # two rounds per loop; each round takes the next one's place
    for sfx in SFX:
        fk['belt' + sfx] = (I4, mirrored(CHD * step_, sfx))
    for i in range(4):
        tx = rz(i * pi / 2, VENT[0][3])
        fk['scan%d' % i] = (I4, tuple(tx * 0.085 * sin(w + i * pi / 2)))
        g = 1 + 0.035 * sin(2 * w + i * pi / 2)
        sc['vglow%d' % i] = (g, 1.0, g)
    for j, n in enumerate(BEACON):           # each beacon is lit for a third of the loop
        ph = (f / IDLE + j / 3) % 1.0
        sc[n] = uni(curve([(0.0, 1.0, 's'), (0.28, 1.0, 's'), (0.34, 0.02, 's'), (0.94, 0.02, 's'), (1.0, 1.0, 's')], ph))
    for j, n in enumerate(LENS):
        sc[n] = uni(1.05 + 0.12 * sin(w + j * 2 * pi / 3))
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur=6.0):
    """Scale of a part that grows out of its hiding place, overshoots a little and settles."""
    return uni(curve([(t0, 0.02, 's'), (t0 + dur * 0.7, 1.06, 'o'), (t0 + dur, 1.0, 's')], f))

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    """Base first; corner armour, porch and rear block push out of it; the racks and chutes fold out of the walls;
    the drum rises, the ribs sprout, the cap comes up out of the drum, then hub, vents and pipes; the shells and
    missiles slide into their racks; last the lights."""
    fk, sc = rest()
    for i in range(4):
        sc['corner%d' % i] = pop(f, 1 + 1.5 * i)
        sc['rib%d' % i] = pop(f, 25 + 2 * i, 9)
        sc['vent%d' % i] = pop(f, 46 + 2 * i)
        sc['vglow%d' % i] = on(f, 61 + i)
        sc['scan%d' % i] = on(f, 63 + i)
    sc['porch'], sc['rear'] = pop(f, 4, 8), pop(f, 7, 8)
    d = curve([(13, 0.02, 's'), (24, 1.0, 's')], f)          # the door leaves slide shut
    sc['doorL'] = sc['doorR'] = (1.0, d, 1.0)
    for k, sfx in enumerate(SFX):
        sc['srack' + sfx] = pop(f, 10 + k)
        sc['mrack' + sfx] = pop(f, 13 + k)
        sc['chute' + sfx] = pop(f, 30 + k, 7)
        sc['belt' + sfx] = uni(curve([(40, 0.02, 's'), (45, 1.0, 'o')], f))
        fk['shells' + sfx] = (I4, mirrored(Y * -0.22 * curve([(50 + k, 1.0, 's'), (58 + k, 0.0, 'o')], f), sfx))
        fk['mis' + sfx] = (I4, mirrored(Y * -0.20 * curve([(54 + k, 1.0, 's'), (61 + k, 0.0, 'o')], f), sfx))
    sc['drum'] = (1.0, curve([(14, 0.02, 's'), (25, 1.03, 'o'), (27, 1.0, 's')], f), 1.0)
    wide = curve([(30, 0.86, 's'), (41, 1.0, 's')], f)       # the cap waits flat inside the drum
    sc['cap'] = (wide, curve([(30, 0.02, 's'), (40, 1.03, 'o'), (42, 1.0, 's')], f), wide)
    sc['hub'] = pop(f, 41)
    sc['pipes'] = pop(f, 50)
    for j, n in enumerate(BEACON):
        sc[n] = on(f, 60 + 1.2 * j)
    sc['lensL'], sc['lensR'], sc['lensB'] = on(f, 65), on(f, 66.5), on(f, 68)
    return fk, planted, sc

UNIT = dict(
    slug='weapons_arsenal_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/weapons_arsenal_dome_idle.png',
    describe='a squat armoured arsenal for heavy ordnance: a square sloped base in yellow plates with navy blue corner armour and a black-and-yellow hazard-striped rim, amber beacons on grey corner posts, and on it a big dome with a navy blue plated drum, a hazard-striped ledge, a grey riveted steel cap and a round grey hatch in a hazard ring on top; four chunky yellow and blue ribs run down the dome on the diagonals; four framed rectangular vents with glowing cyan bars sit on the cap; on the front a boxy grey porch with a heavy double door in a yellow frame, two round cyan lenses and two fat pipes up to the dome; on each flank a steel cage with three big brass artillery shells, an ammunition belt chute rising to a yellow hatch in the drum, and a rack of six missiles; at the back a grey generator block with louvres',
    paint_style='worn riveted plate armour in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes, brass shells, scratches, chipped paint and rust streaks, glowing cyan vent bars and lenses, small glowing amber beacons.',
    paint_notes={v: 'The porch with the double door exists only on the front of the building: paint no door here.' for v in ('back',)},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
