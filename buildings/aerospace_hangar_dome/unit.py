"""Aerospace Hangar Dome (automaton_directorate flight bay, footprint 3 x 3 cells = 3 x 3 m): a wide apron ring with
clamp blocks and small cyan lamps, a plated drum with a door, vents and hatches, eight grey buttress clamps gripping
an octagonal yellow belt, and on it a clamshell dome of two armoured halves that meet in a glowing seam between two
rails. The seam runs front to back (the X axis); the door and the seam's front latches face +X.
Run: ../../kit/unit.sh buildings/aerospace_hangar_dome stills clip=Idle clip=Construct

The model is mirror-symmetric about the XZ plane on its flanks (the side paint view is mirrored onto both); only the
roof plates on top differ, and the top view paints those.
Glow materials are constant, so lights switch by bones: a lens shrinks into its housing, an apron lamp sinks into the
apron, the seam's light strip shrinks into the dark core dome.
Construct: buttresses grow from the apron, the drum telescopes up and carries the belt, the clamps close on the belt,
the dark core rises, the two dome halves swing up out of the drum like a clamshell and meet, the latches grip, then
the seam and the lamps come on."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import asin, atan2, floor, hypot, sqrt

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.48, 0.50); STEEL_L = L(0.63, 0.64, 0.65); STEEL_D = L(0.30, 0.31, 0.34); DARK = L(0.13, 0.14, 0.16)
NAVY = L(0.22, 0.31, 0.47); NAVY_L = L(0.32, 0.42, 0.58); NAVY_D = L(0.14, 0.20, 0.33)
YEL = L(0.86, 0.64, 0.16); YEL_D = L(0.62, 0.45, 0.11); BLACK = L(0.07, 0.07, 0.08)
CYAN_D = L(0.06, 0.50, 0.80); CYAN = L(0.25, 0.80, 1.0); CYAN_L = L(0.70, 0.96, 1.0)
PLATE, STEELM, GLOWM, HOT, SEAMM, PIT = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=CYAN, emit=1.0, rough=0.3),                  # lamps
    dict(name='GlowHot', color=CYAN_L, emit=1.4, rough=0.3),             # the seam's core line and its runner
    dict(name='Seam', emit=0.9, rough=0.3, paint=False),                 # the seam strip: glows in its vertex colours
    dict(name='Pit', rough=0.6, metallic=0.4, paint=False),              # dark insides
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
R, ZC = 0.95, 0.83                 # the dome: a sphere of radius R about C; its apex is at 1.78
C = V((0, 0, ZC))
RD, ZD = 0.95, 0.87                # drum radius and the height of its lid
BELT = [(0.90, 0.76), (1.00, 0.76), (1.03, 0.80), (1.03, 0.90), (1.00, 0.93), (0.90, 0.93)]   # octagon, r = apothem
RAIL_Y = 0.095                     # the rails run in the planes y = +-RAIL_Y
LAMPS = [(0.95, 0.58), (1.75, 0.82), (2.15, 0.30)]   # dome lamps of one flank: (angle from +X, latitude)

def sph(a, lat, off=0.0):
    """Point of the dome at angle a from +X and latitude lat, `off` above the surface, and its normal."""
    n = V((cos(lat) * cos(a), cos(lat) * sin(a), sin(lat)))
    return C + n * (R + off), n

def arc(u, y, off=0.0):
    """Point of the dome in the plane at distance y from the seam, at angle u along the seam (0 front, pi back)."""
    rho = sqrt((R + off) ** 2 - y * y)
    return V((rho * cos(u), y, ZC + rho * sin(u)))

def on_dome(p, off):
    """The dome point above the ground point p = (x, y)."""
    n = V((p[0], p[1], sqrt(R * R - p[0] ** 2 - p[1] ** 2))) / R
    return C + n * (R + off)

def on_dome_al(p, off): return sph(p[0], p[1], off)[0]
def on_drum(p, off): return P(RD + off, p[0], p[1])

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for g in range(3):
    bone('chase%d' % g, (0, 0, 0.09), (0, 0, 0.19), 'root')
bone('drum', (0, 0, 0.10), (0, 0, 0.40), 'root')
bone('belt', (0, 0, 0.76), (0, 0, 0.96), 'root')
for i in range(8):
    a = (i + 0.5) * D45
    bone('but%d' % i, P(1.0, a, 0.10), P(1.0, a, 0.35), 'root')
    bone('clamp%d' % i, P(1.06, a, 0.85), P(1.06, a, 1.0), 'root')
bone('core', (0, 0, ZD), (0, 0, ZD + 0.2), 'root')
LENS = {}   # lens bone -> (position, normal)
for sfx, s in (('L', 1), ('R', -1)):
    bone('half' + sfx, C, C + Z * 0.2, 'root')
    for j, (a, lat) in enumerate(LAMPS):
        p, n = sph(a * s, lat, 0.04)
        LENS['lens%s%d' % (sfx, j)] = (p, n)
        bone('lens%s%d' % (sfx, j), p - n * 0.05, p + n * 0.05, 'half' + sfx)
bone('seam', C, C + Z * 0.2, 'root')
bone('score', C, C + Z * 0.2, 'seam')
bone('runner', C, C + Z * 0.2, 'seam')
bone('latchF', (0.96, 0, 0.86), (1.06, 0, 0.86), 'root')
bone('latchB', (-0.96, 0, 0.86), (-1.06, 0, 0.86), 'root')

# ------------------------------------------------------------------ helpers
def slab(b, outline, mapf, off, bone, color, edgec=None, mat=0, sub=2, S=(1.0, 1.0), base=-0.012):
    """A raised armour plate: the outline [(u, v), ...] (any shape that is star-shaped about its centre) is laid on a
    surface by mapf((u, v), height) -> point, `off` above it, with hard-edged walls down to `base`."""
    ring = []
    for i, p in enumerate(outline):
        q = outline[(i + 1) % len(outline)]
        ring += [(p[0] + (q[0] - p[0]) * k / sub, p[1] + (q[1] - p[1]) * k / sub) for k in range(sub)]
    m = len(ring)
    cx, cy = sum(p[0] for p in ring) / m, sum(p[1] for p in ring) / m
    u0, v0 = min(p[0] for p in ring), min(p[1] for p in ring)
    uv = lambda p: ((p[0] - u0) * S[0], (p[1] - v0) * S[1])
    edgec = edgec or color
    b.charts.append([(max(p[0] for p in ring) - u0) * S[0], (max(p[1] for p in ring) - v0) * S[1], []])
    rows = [[(cx + (p[0] - cx) * s, cy + (p[1] - cy) * s) for p in ring] for s in (1.0, 0.5)]
    vr = [[b.vert(mapf(p, off), edgec if li == 0 else color, bone, 0.0) for p in row] for li, row in enumerate(rows)]
    vc = b.vert(mapf((cx, cy), off), color, bone, 0.0)
    for j in range(m):
        j1 = (j + 1) % m
        ps = (rows[0][j], rows[0][j1], rows[1][j1], rows[1][j])
        b.face((vr[0][j], vr[0][j1], vr[1][j1], vr[1][j]), [uv(p) for p in ps], mat, [uv(p) for p in ps])
        ps = (rows[1][j], rows[1][j1], (cx, cy))
        b.face((vr[1][j], vr[1][j1], vc), [uv(p) for p in ps], mat, [uv(p) for p in ps])
    per = [0.0]
    for j in range(m):
        p, q = ring[j], ring[(j + 1) % m]
        per.append(per[-1] + hypot((q[0] - p[0]) * S[0], (q[1] - p[1]) * S[1]))
    b.charts.append([per[-1], off - base, []])
    wall = mix(edgec, DARK, 0.45)
    top = [b.vert(mapf(p, off), edgec, bone, 0.0) for p in ring]
    bot = [b.vert(mapf(p, base), wall, bone, 0.0) for p in ring]
    for j in range(m):
        j1 = (j + 1) % m
        uvs = ((per[j], off - base), (per[j + 1], off - base), (per[j + 1], 0.0), (per[j], 0.0))
        b.face((top[j], top[j1], bot[j1], bot[j]), uvs, mat, uvs)
        b.charts[-1][2][-1].smooth = False

def rivet(b, p, nrm, bone, r, color, mat=0):
    """The kit's bolt head with fewer vertices (this building has many)."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=3, mat=mat)

def rect(a0, a1, l0, l1, cut=0.0):
    """A rectangle in (angle, height) with its two upper corners cut off by `cut`."""
    if not cut:
        return [(a0, l0), (a1, l0), (a1, l1), (a0, l1)]
    return [(a0, l0), (a1, l0), (a1, l1 - cut * 1.6), (a1 - cut, l1), (a0 + cut, l1), (a0, l1 - cut * 1.6)]

BANDS = [   # the dome's flat plating by latitude band: (upper latitude, [(from angle, colour), ...]); irregular on purpose
    (0.30, [(0.0, NAVY), (0.30, STEEL), (0.66, NAVY), (1.24, NAVY_D), (1.60, STEEL_D), (1.92, NAVY), (2.40, STEEL), (2.90, NAVY)]),
    (0.70, [(0.0, STEEL), (0.44, NAVY), (0.74, STEEL), (1.18, NAVY), (1.50, NAVY_D), (1.96, STEEL_D), (2.38, NAVY), (2.84, STEEL)]),
    (1.06, [(0.0, STEEL), (0.52, NAVY_D), (1.20, STEEL), (1.56, NAVY), (2.02, STEEL), (2.46, NAVY_D)]),
    (1.60, [(0.0, STEEL), (1.0, STEEL_D), (2.1, STEEL)]),
]

def plate_col(co):
    """Vertex colour of the dome's skin: a grey band beside the seam, irregular navy and grey plates elsewhere."""
    d = (co - C) / R
    if abs(co.y) < 0.21:
        return mix(STEEL, STEEL_L, 0.2 + 0.5 * hsh(floor(atan2(d.z, d.x) / 0.37)))
    lat, a = asin(max(-1.0, min(1.0, d.z))), atan2(abs(d.y), d.x)
    for bi, (l1, cuts) in enumerate(BANDS):
        if lat < l1:
            k = max(i for i, (a0, _) in enumerate(cuts) if a >= a0)
            return mix(cuts[k][1], STEEL_D, 0.25 * hsh(bi, k))
    return STEEL

def drum_col(t, th, co):
    """Vertex colour of the drum: a dark foot, navy and grey wall panels (one per 45 degree bay), a grey top strip."""
    if hypot(co.x, co.y) < RD - 0.02:
        return DARK
    k = round(abs(th) / D45)
    if co.z < 0.30:
        return mix(STEEL_D, STEEL, 0.5 * hsh(k, 1))
    if co.z < 0.66:
        return mix(NAVY if k in (1, 3) else STEEL, STEEL_D, 0.4 * hsh(k, 2))
    return mix(NAVY_D if k in (0, 2) else STEEL, STEEL_D, 0.3 * hsh(k, 3))

def apron_col(t, th, co):
    """Grey apron plates, one tone per 30 degree segment."""
    return mix(STEEL_D, STEEL, 0.25 + 0.6 * hsh(floor((abs(th) + pi / 12) / (pi / 6)), round(hypot(co.x, co.y) * 3)))

# ------------------------------------------------------------------ model
def apron(b):
    lathe(b, [(0.012, 0.0), (1.44, 0.0), (1.44, 0.055), (1.39, 0.09), (1.14, 0.09), (1.12, 0.11), (0.012, 0.11)], 'root', apron_col, n=48)
    lathe(b, [(0.93, 0.10), (1.10, 0.10), (1.10, 0.17), (1.02, 0.27), (0.93, 0.27)], 'root', apron_col, n=48)   # the drum's skirt
    for j in range(12):   # clamp blocks on the rim; the four on the axes reach the footprint's edge
        a = j * pi / 6
        box(b, P(1.31, a, 0.072), P(1.4985, a, 0.072), 0.085, 0.068, 'root', edge(STEEL, STEEL_L, 0.6), Z, e=7, n=8, mat=STEELM, bev=0.25)
        box(b, P(1.36, a, 0.146), P(1.46, a, 0.146), 0.05, 0.012, 'root', STEEL_D, Z, e=6, n=8, mat=STEELM)
        for k in (1, 2):   # two small lamps per segment; they sink into the apron to go out
            q = P(1.27, a + k * pi / 18, 0.092)
            b.blob(q, tng(a) * 0.036, 0.036, 0.02, 'chase%d' % ((2 * j + k) % 3), BLACK, up=Z, n=6, k=3, mat=GLOWM)
    for i in range(8):    # teeth on the skirt, two per bay
        for d in (-0.2, 0.2):
            a = i * D45 + d
            box(b, P(1.11, a, 0.10), P(1.08, a, 0.24), 0.04, 0.03, 'root', edge(STEEL, STEEL_L), rad(a), e=6, n=8, mat=STEELM)

def round_vent(b, a, z, r, bn):
    """A round louvred vent on the drum."""
    c, n = P(RD, a, z), rad(a)
    cyl(b, c - n * 0.02, c + n * 0.045, r, bn, edge(STEEL, STEEL_L, 0.5), Z, n=16, mat=STEELM, bev=0.25)
    cyl(b, c + n * 0.03, c + n * 0.052, r * 0.74, bn, DARK, Z, n=12, mat=PIT, bev=0.05)
    for v in (-0.5, -0.17, 0.17, 0.5):
        hl = r * 0.74 * sqrt(1 - v * v)
        q = c + n * 0.056 + Z * v * r * 0.74
        box(b, q - tng(a) * hl, q + tng(a) * hl, 0.012, 0.008, bn, STEEL_L, n, e=5, n=8, mat=STEELM)

def drum(b):
    bn = 'drum'
    lathe(b, [(0.012, 0.10), (RD, 0.10), (RD, ZD), (0.012, ZD)], bn, drum_col, n=48)
    S = (RD, 1.0)
    # front bay: the door, an X-braced panel in a frame with a hazard strip beside it
    slab(b, rect(-0.30, 0.30, 0.20, 0.72, 0.05), on_drum, 0.03, bn, STEEL_D, STEEL, S=S, sub=3)
    slab(b, rect(-0.21, 0.13, 0.27, 0.66), on_drum, 0.045, bn, mix(STEEL_D, NAVY_D, 0.5), STEEL, S=S, sub=3, base=0.02)
    for d in (1, -1):
        box(b, on_drum((-0.19, 0.465 - 0.17 * d), 0.05), on_drum((0.11, 0.465 + 0.17 * d), 0.05), 0.022, 0.012, bn, STEEL, X, e=5, n=8, mat=STEELM)
    box(b, on_drum((-0.04, 0.465), 0.06), on_drum((-0.04, 0.47), 0.06), 0.05, 0.012, bn, STEEL_L, X, e=6, n=8, mat=STEELM)
    slab(b, rect(0.16, 0.27, 0.27, 0.66), on_drum, 0.045, bn, YEL, YEL_D, S=S, base=0.02)
    for z in (0.33, 0.42, 0.51, 0.60):
        box(b, on_drum((0.165, z - 0.03), 0.049), on_drum((0.265, z + 0.03), 0.049), 0.016, 0.004, bn, BLACK, X, e=4, n=8)
    for s in (1, -1):
        b.side = s
        round_vent(b, D45, 0.44, 0.15, bn)                    # bays at 45 degrees: a round vent
        slab(b, rect(D45 - 0.2, D45 + 0.2, 0.68, 0.74), on_drum, 0.02, bn, STEEL, STEEL_L, S=S)
        # flank bays: a hatch under a yellow lintel, with a small grille
        slab(b, rect(pi / 2 - 0.24, pi / 2 + 0.24, 0.18, 0.66, 0.05), on_drum, 0.03, bn, STEEL_D, STEEL, S=S, sub=3)
        slab(b, rect(pi / 2 - 0.15, pi / 2 + 0.15, 0.20, 0.50, 0.04), on_drum, 0.045, bn, mix(NAVY_D, STEEL_D, 0.4), STEEL, S=S, base=0.02)
        slab(b, rect(pi / 2 - 0.27, pi / 2 + 0.27, 0.61, 0.72), on_drum, 0.06, bn, YEL, YEL_D, S=S, base=0.02)
        for d in (-0.23, 0.23):
            slab(b, rect(pi / 2 + d - 0.045, pi / 2 + d + 0.045, 0.52, 0.62), on_drum, 0.06, bn, YEL, YEL_D, S=S, sub=1, base=0.02)
        for z in (0.535, 0.56, 0.585):
            box(b, on_drum((pi / 2 - 0.10, z), 0.05), on_drum((pi / 2 + 0.10, z), 0.05), 0.008, 0.008, bn, STEEL_L, rad(pi / 2), e=5, n=8, mat=STEELM)
        # rear quarter bays: a tall slatted grille
        a = 3 * D45
        slab(b, rect(a - 0.22, a + 0.22, 0.24, 0.70), on_drum, 0.028, bn, STEEL_D, STEEL, S=S, sub=3)
        for j in range(6):
            z = 0.30 + 0.068 * j
            box(b, on_drum((a - 0.17, z), 0.04), on_drum((a + 0.17, z), 0.04), 0.014, 0.012, bn, STEEL_L if j % 2 else STEEL, rad(a), e=5, n=8, mat=STEELM)
        # small yellow plates beside some buttresses
        for a, z in ((0.5 * D45 + 0.17, 0.30), (2.5 * D45 - 0.17, 0.34), (3.5 * D45 + 0.16, 0.50)):
            slab(b, rect(a - 0.045, a + 0.045, z, z + 0.20), on_drum, 0.035, bn, YEL, YEL_D, S=S, sub=1)
        b.side = 1
    # rear bay: a plain plate with two pipes and a small round vent
    slab(b, rect(pi - 0.28, pi + 0.28, 0.22, 0.70, 0.06), on_drum, 0.028, bn, mix(STEEL, NAVY_D, 0.5), STEEL, S=S, sub=3)
    round_vent(b, pi, 0.50, 0.10, bn)
    for s in (1, -1):
        cyl(b, on_drum((pi + 0.2 * s, 0.12), 0.05), on_drum((pi + 0.2 * s, 0.74), 0.05), 0.03, bn, edge(STEEL, STEEL_L, 0.5), X, n=8, mat=STEELM, rings=3)

def belt(b):
    lathe(b, BELT, 'belt', lambda t, th, co: mix(YEL, YEL_D, 0.5 * hsh(round(abs(th) / D45), round(co.z * 14))), n=16, a0=D45 / 2, sides=8)
    for ac in (0.0, D45, -D45):   # black hazard bars on the three front faces
        n, t = rad(ac), tng(ac)
        d = (t * 0.55 + Z).normalized()
        for j in range(-3, 4):
            if ac == 0.0 and abs(j) < 2:
                continue    # the latch block sits here
            c = n * 1.033 + t * j * 0.098 + Z * 0.85
            box(b, c - d * 0.05, c + d * 0.05, 0.022, 0.004, 'belt', BLACK, n, e=4, n=8)
    for i in range(8):
        for d in (-0.16, 0.16):
            if i % 4 == 0 and abs(d) < 0.2 and i == 0:
                continue
            a = i * D45 + d
            rivet(b, rad(i * D45) * 1.032 + tng(i * D45) * (1.03 * d) + Z * 0.895, rad(i * D45), 'belt', 0.015, YEL_D)

def buttresses(b):
    for i in range(8):
        a = (i + 0.5) * D45
        r, bn, cb = rad(a), 'but%d' % i, 'clamp%d' % i
        fr = edge(STEEL, STEEL_L, 0.7)
        box(b, P(1.0, a, 0.12), P(1.0, a, 0.74), 0.058, 0.05, bn, fr, r, e=7, n=12, mat=STEELM, bev=0.15)            # post
        nrm = (r * 0.8 + Z * 0.6).normalized()
        box(b, P(1.03, a, 0.52), P(1.31, a, 0.15), 0.048, 0.042, bn, edge(STEEL_D, STEEL, 0.7), nrm, e=7, n=8, mat=STEELM, bev=0.15)   # strut
        box(b, P(1.09, a, 0.44) + nrm * 0.036, P(1.21, a, 0.28) + nrm * 0.036, 0.036, 0.012, bn, YEL, nrm, e=6, n=8)
        box(b, P(1.19, a, 0.128), P(1.41, a, 0.128), 0.078, 0.042, bn, fr, Z, e=7, n=8, mat=STEELM, bev=0.2)        # foot
        box(b, P(1.13, a, 0.69), P(1.13, a, 1.0), 0.075, 0.05, cb, fr, r, e=7, n=12, mat=STEELM, bev=0.15)        # clamp over the belt
        box(b, P(1.17, a, 0.97), P(0.91, a, 1.01), 0.075, 0.045, cb, fr, Z, e=7, n=8, mat=STEELM, bev=0.2)
        box(b, P(1.17, a, 0.715), P(1.0, a, 0.715), 0.075, 0.04, cb, fr, Z, e=7, n=8, mat=STEELM, bev=0.2)
        rivet(b, P(1.183, a, 0.85), r, cb, 0.02, STEEL_L, mat=STEELM)
        rivet(b, P(1.052, a, 0.60), r, bn, 0.016, STEEL_L, mat=STEELM)

def half(b, s):
    """One half of the clamshell (s = 1: +Y) with its rail, armour plates, bracket and lamps."""
    b.side = s
    bn = 'half' + ('L' if s > 0 else 'R')
    nu, nv, vmax = 36, 12, pi / 2 - 0.055
    b.charts.append([pi * R, vmax * R, []])
    vs = []
    for i in range(nu + 1):
        u = 0.04 + (pi - 0.08) * i / nu
        row = []
        for j in range(nv + 1):
            v = vmax * j / nv
            co = C + V((cos(u), sin(u) * cos(v), sin(u) * sin(v))) * R
            row.append(b.vert(co, plate_col(co), bn, 0.0))
        vs.append(row)
    for i in range(nu):
        for j in range(nv):
            uv = [(R * pi * ii / nu, R * vmax * jj / nv) for ii, jj in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]
            b.face((vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]), uv, PLATE, uv)
    # the rail beside the seam, with rivets on the grey band outside it
    us = [0.10 + (pi - 0.20) * i / 30 for i in range(31)]
    b.tube([arc(u, RAIL_Y, 0.012) for u in us], [(0.03, 0.04)] * 31, bn, edge(STEEL_L, STEEL, 0.6), n=8, up=Y, e=6, mat=STEELM, capk=0.1)
    for i in range(10):
        u = 0.42 + (pi - 0.84) * i / 9
        p = arc(u, 0.175, 0.0)
        rivet(b, p, p - C, bn, 0.014, STEEL_L)
    S = (R, R)
    # raised armour (angle, latitude): yellow plates front and rear, the big notched yellow bracket on the flank, grey and navy plates
    slab(b, [(0.28, 0.10), (0.66, 0.10), (0.66, 0.36), (0.58, 0.52), (0.36, 0.52), (0.28, 0.36)], on_dome_al, 0.03, bn, YEL, YEL_D, S=S)
    slab(b, [(2.45, 0.10), (2.86, 0.10), (2.86, 0.32), (2.78, 0.47), (2.55, 0.47), (2.45, 0.32)], on_dome_al, 0.03, bn, YEL, YEL_D, S=S)
    slab(b, [(1.27, 0.11), (1.87, 0.11), (1.87, 0.46), (1.82, 0.52), (1.32, 0.52), (1.27, 0.46)], on_dome_al, 0.045, bn, YEL, YEL_D, S=S)
    for a0 in (1.32, 1.68):
        slab(b, [(a0, 0.50), (a0 + 0.14, 0.50), (a0 + 0.14, 0.60), (a0 + 0.11, 0.64), (a0 + 0.03, 0.64), (a0, 0.60)], on_dome_al, 0.045, bn,
             YEL, YEL_D, S=S, sub=1)
    slab(b, [(0.74, 0.36), (1.16, 0.36), (1.16, 0.70), (1.07, 0.80), (0.74, 0.80)], on_dome_al, 0.018, bn, STEEL, STEEL_L, S=S)
    slab(b, [(1.52, 0.68), (1.98, 0.68), (1.98, 0.98), (1.62, 0.98), (1.52, 0.90)], on_dome_al, 0.018, bn, NAVY, NAVY_L, S=S)
    slab(b, [(1.96, 0.12), (2.36, 0.12), (2.36, 0.48), (2.05, 0.48), (1.96, 0.40)], on_dome_al, 0.018, bn, STEEL, STEEL_L, S=S)
    slab(b, rect(0.70, 1.20, 0.09, 0.30), on_dome_al, 0.015, bn, NAVY, NAVY_L, S=S)
    slab(b, [(2.42, 0.56), (2.80, 0.56), (2.80, 0.84), (2.52, 0.84), (2.42, 0.74)], on_dome_al, 0.015, bn, NAVY_D, NAVY, S=S)
    for a, lat in ((0.34, 0.16), (0.60, 0.16), (0.47, 0.46), (2.52, 0.16), (2.80, 0.16), (1.33, 0.14), (1.81, 0.14), (1.39, 0.57), (1.75, 0.57),
                   (0.80, 0.42), (1.10, 0.42), (2.02, 0.18), (2.30, 0.18)):
        p, n = sph(a, lat, 0.045 if 1.2 < a < 1.9 and lat < 0.62 else 0.03 if (a < 0.7 or a > 2.4) else 0.018)
        rivet(b, p, n, bn, 0.014, STEEL_L)
    # the bracket's grey claw: two arms coming up from the belt and a block between them
    for a in (1.47, 1.67):
        b.tube([P(1.0, a, 0.94), sph(a, 0.12, 0.10)[0], sph(a, 0.38, 0.085)[0]], [(0.036, 0.032)] * 3, bn, edge(STEEL, STEEL_L, 0.6),
               n=8, up=rad(a), e=6, mat=STEELM, capk=0.1)
    box(b, sph(1.47, 0.27, 0.09)[0], sph(1.67, 0.27, 0.09)[0], 0.05, 0.03, bn, STEEL_D, sph(1.57, 0.27)[1], e=6, n=8, mat=STEELM)
    for j, (a, lat) in enumerate(LAMPS):
        p, n = sph(a, lat, 0.04)
        lamp(b, p, n, 0.055, bn, 'lens%s%d' % ('L' if s > 0 else 'R', j), STEEL, GLOWM, mat=STEELM)
    b.side = 1

def roof(b):
    """The plates on top, which differ between the halves: a notched round cap and a louvre on the left, a hatch plate on the right."""
    cap = [(0.44, 0.15), (0.44, 0.30), (0.33, 0.47), (0.21, 0.47), (0.17, 0.55), (-0.10, 0.58), (-0.14, 0.50), (-0.30, 0.46), (-0.44, 0.30), (-0.44, 0.15)]
    slab(b, cap, on_dome, 0.028, 'halfL', STEEL, STEEL_L, mat=STEELM)
    slab(b, [(0.30, 0.19), (0.30, 0.28), (0.21, 0.38), (0.06, 0.38), (0.01, 0.45), (-0.20, 0.42), (-0.30, 0.28), (-0.30, 0.19)], on_dome, 0.05,
         'halfL', mix(STEEL, STEEL_L, 0.5), STEEL_L, mat=STEELM, base=0.02)
    for x, y in ((0.39, 0.21), (-0.39, 0.21), (0.27, 0.43), (-0.26, 0.43), (0.03, 0.52), (0.0, 0.30)):
        p = on_dome((x, y), 0.05 if (x, y) == (0.0, 0.30) else 0.028)
        rivet(b, p, p - C, 'halfL', 0.015, STEEL_L, mat=STEELM)
    slab(b, rect(0.42, 0.74, 0.66, 0.86), on_dome_al, 0.025, 'halfL', STEEL_D, STEEL)
    for lat in (0.71, 0.76, 0.81):
        box(b, sph(0.46, lat, 0.034)[0], sph(0.70, lat, 0.034)[0], 0.012, 0.008, 'halfL', STEEL_L if lat != 0.76 else STEEL, sph(0.58, lat)[1], e=5, n=8, mat=STEELM)
    b.side = -1
    slab(b, [(0.38, 0.15), (0.38, 0.27), (0.25, 0.41), (-0.04, 0.41), (-0.20, 0.30), (-0.20, 0.15)], on_dome, 0.025, 'halfR', STEEL, STEEL_L, mat=STEELM)
    p = on_dome((-0.36, 0.30), 0.0)
    n = (p - C).normalized()
    cyl(b, p - n * 0.02, p + n * 0.035, 0.085, 'halfR', edge(STEEL, STEEL_L, 0.5), X, n=12, mat=STEELM, bev=0.3)
    for x, y in ((0.33, 0.20), (-0.15, 0.20), (0.22, 0.36), (0.0, 0.36)):
        p = on_dome((x, y), 0.025)
        rivet(b, p, p - C, 'halfR', 0.015, STEEL_L, mat=STEELM)
    b.side = 1

def seam(b):
    """The light between the halves: a strip that glows in mottled vertex colours, a brighter core line and a runner."""
    def col(t, th, co):
        f = 0.25 + 0.45 * sin(t * 23) ** 2 + 0.3 * hsh(round(t * 30))
        return mix(mix(CYAN_D, CYAN, f), CYAN_L, 0.7 * ss(0.05, 0.0, abs(co.y)) * f)
    us = [0.16 + (pi - 0.32) * i / 30 for i in range(31)]
    b.tube([arc(u, 0, -0.02) for u in us], [(0.012, 0.062)] * 31, 'seam', col, n=8, up=Y, e=4, mat=SEAMM, capk=0.1)
    b.tube([arc(u, 0, -0.008) for u in us], [(0.006, 0.014 + 0.006 * sin(i * 1.7)) for i in range(31)], 'score', BLACK, n=6, up=Y, e=3, mat=HOT, capk=0.1)
    ur = [pi / 2 + 0.11 * (i / 6 - 1) for i in range(13)]
    b.tube([arc(u, 0, -0.004) for u in ur], [(0.008, 0.05 * sin(pi * (i + 0.6) / 13.2)) for i in range(13)], 'runner', BLACK, n=6, up=Y, e=3, mat=HOT, capk=0.1)
    # the dark core dome under the halves
    cp = [1.52 * j / 9 for j in range(10)]
    b.tube([(0, 0, ZD - 0.02 + 0.76 * sin(p)) for p in cp], [0.80 * cos(p) for p in cp], 'core',
           lambda t, th, co: mix(DARK, STEEL_D, 0.25 + 0.6 * max(ss(0.8, 0.97, cos(6 * th) ** 2), ss(0.75, 0.95, cos(co.z * 20) ** 2))),
           n=32, up=X, mat=PIT, caps=(False, True), capk=0.05)

def latches(b):
    for bn, sx in (('latchF', 1), ('latchB', -1)):
        u = 0.42 if sx > 0 else pi - 0.42
        fr = edge(STEEL, STEEL_L, 0.6)
        box(b, (sx * 1.06, -0.20, 0.87), (sx * 1.06, 0.20, 0.87), 0.08, 0.055, bn, edge(STEEL_D, STEEL, 0.6), X, e=7, n=12, mat=STEELM, bev=0.15)
        for sy in (1, -1):
            box(b, (sx * 1.08, sy * 0.12, 0.80), (sx * 1.08, sy * 0.12, 1.03), 0.055, 0.05, bn, fr, X, e=7, n=8, mat=STEELM, bev=0.15)
            box(b, (sx * 1.07, sy * 0.12, 0.99), arc(u, sy * 0.12, 0.05), 0.055, 0.042, bn, fr, (X * sx + Z).normalized(), e=7, n=8, mat=STEELM, bev=0.15)
            rivet(b, (sx * 1.132, sy * 0.12, 0.87), X * sx, bn, 0.018, STEEL_L, mat=STEELM)

def build(b):
    apron(b)
    drum(b)
    belt(b)
    buttresses(b)
    seam(b)
    half(b, 1)
    half(b, -1)
    roof(b)
    latches(b)

# ------------------------------------------------------------------ clips
HALVES = ('halfL', 'halfR')
CHASE = ['chase%d' % g for g in range(3)]
MOVED = CHASE + ['belt', 'core', 'seam', 'latchF', 'latchB'] + ['clamp%d' % i for i in range(8)]
SCALED = (list(LENS) + ['drum', 'belt', 'core', 'seam', 'score', 'runner', 'latchF', 'latchB'] + list(HALVES)
          + ['but%d' % i for i in range(8)] + ['clamp%d' % i for i in range(8)])
OFF = (0.02, 0.02, 0.02)
SINK = 0.05      # an apron lamp this far down is under the apron's surface

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED + list(HALVES)}
    fk['runner'] = (I4,)
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['runner'] = (Ry(1.12 * sin(w)),)                      # a bright patch runs along the seam, front to back and home again
    sc['score'] = uni(1 - 0.012 * max(0.0, sin(2 * w)) ** 2)  # the core line dips into the strip twice per loop
    sc['seam'] = uni(1 + 0.004 * sin(2 * w))
    for g, n in enumerate(CHASE):                            # the apron lamps chase round the ring
        fk[n] = (I4, (0, 0, -SINK * ss(0.25, 0.6, cos(2 * w - g * 2 * pi / 3))))
    for j, n in enumerate(LENS):
        sc[n] = uni(1.05 + 0.12 * sin(w + j * 2 * pi / 3))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.15, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for i in range(8):                                       # buttresses grow out of the apron, front ones last
        sc['but%d' % i] = uni(grow(f, 1 + 1.3 * ((i + 4) % 8), 8))
        t0 = 26 + 0.8 * ((i + 4) % 8)
        sc['clamp%d' % i] = uni(grow(f, t0, 6))
        fk['clamp%d' % i] = (I4, (0, 0, -0.8 if f < t0 else 0.0))    # until then a speck inside the apron
    d = curve([(8, 0.02, 's'), (26, 1.0, 'o')], f)           # the drum telescopes up and carries the belt
    sc['drum'] = (1.0, d, 1.0)
    sc['belt'] = (1.0, curve([(8, 0.4, 's'), (13, 1.0, 's')], f), 1.0)
    fk['belt'] = (I4, (0, 0, -0.74 * (1 - d)))
    sc['core'] = OFF if f < 26 else (1.0, curve([(26, 0.05, 's'), (36, 1.0, 'o')], f), 1.0)
    fk['core'] = (I4, (0, 0, -0.8 if f < 26 else 0.0))
    for k, (n, sgn) in enumerate((('halfL', -1), ('halfR', 1))):   # the halves wait folded down inside the drum, then swing shut
        t0 = 34 + 4 * k
        if f < 28:
            sc[n], fk[n] = OFF, (I4, (0, 0, -0.8))
        else:
            ang = curve([(t0, pi / 2, 's'), (t0 + 15, -0.03, 's'), (t0 + 18, 0.0, 's')], f)
            sc[n] = uni(curve([(t0 + 6, 0.84, 's'), (t0 + 16, 1.0, 's')], f))
            fk[n] = (Rx(sgn * ang), (0, 0, 0))
    for n, t0 in (('latchB', 56), ('latchF', 58)):
        sc[n] = uni(grow(f, t0, 6))
        fk[n] = (I4, (0, 0, -0.8 if f < t0 else 0.0))
    if f < 58:                                               # the seam's light waits as a speck in the apron, then inside the dark core,
        sc['seam'], fk['seam'] = OFF, (I4, (0, 0, -0.78))
    else:                                                    # and rises out of it
        sc['seam'] = uni(curve([(60, 0.74, 's'), (65, 1.0, 'o')], f))
    sc['score'] = uni(curve([(64, 0.97, 's'), (67, 1.004, 'o'), (69, 1.0, 's')], f))
    sc['runner'] = uni(curve([(66, 0.95, 's'), (70, 1.0, 'o')], f))
    for j, n in enumerate(LENS):
        sc[n] = on(f, 60 + 1.2 * j)
    for g, n in enumerate(CHASE):
        fk[n] = (I4, (0, 0, -SINK * curve([(63 + 2 * g, 1.0, 's'), (66 + 2 * g, 0.0, 's')], f)))
    return fk, planted, sc

UNIT = dict(
    slug='aerospace_hangar_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/aerospace_hangar_dome_idle.png',
    describe='an armoured aircraft hangar of a robot faction: a wide flat grey apron ring with chunky clamp blocks on its rim and small round cyan lamps, a round drum of riveted navy blue and grey wall panels with round louvred vents, an X-braced door and hatches, eight heavy grey buttress clamps that grip a thick octagonal yellow belt with black hazard stripes, and on the belt a clamshell dome of irregular riveted navy and grey plates with raised yellow armour plates, a big notched yellow bracket with a grey claw on each flank, round cyan lamps in grey bezels, a notched round grey cap plate on top, and one straight glowing cyan seam between two grey rails running over the top of the dome from front to back',
    paint_style='worn riveted plate armour in gunmetal grey, navy blue and yellow, black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, glowing cyan seam and round cyan lamps.',
    paint_notes={'side': 'The glowing seam runs over the top along the viewing plane and is not seen from this side: paint no glowing line on the flank.',
                 'back': 'The door is only on the front: paint no door here.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
