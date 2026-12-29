"""Covert Ops Nexus Dome (automaton_directorate research building, footprint 3 x 3 cells = 3 x 3 m): a low faceted
dome of dark gunmetal armour on an eight-sided skirt. Four wide faces (on the diagonals) carry a slit of glowing
purple panes between raised armour plates, two chunky buttress blocks with hazard faces and an armoured box; four
narrow faces (front +X, back, flanks) carry a navy clamp over the conduit ring and a navy plate with a cyan lamp (the
front one low on the facet, the other three standing up at the shoulder like ears). On the flat cap: a raked stealth
fin on a stepped housing and a vent wedge. It has no weapon.
Run: ../../kit/unit.sh buildings/covert_ops_nexus_dome stills clip=Idle clip=Construct

All armour is made of flat-shaded prisms (`prism`) so the plates keep their hard, angular outlines. Glow materials
are constant, so the clips work with bones alone: panes grow out of the dark slit, a lens sinks into its housing, the
scanning bead and the arcs shrink to a point inside the armour."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.37, 0.38, 0.41); STEEL_L = L(0.55, 0.56, 0.58); STEEL_D = L(0.24, 0.25, 0.28)
GUN = L(0.29, 0.30, 0.33); GUN_D = L(0.19, 0.20, 0.23)
BLOCK = L(0.44, 0.45, 0.47); BLOCK_L = L(0.60, 0.61, 0.62)
NAVY = L(0.25, 0.37, 0.60); NAVY_L = L(0.40, 0.52, 0.72)
YEL = L(0.86, 0.62, 0.14); BLACK = L(0.07, 0.07, 0.08); DARK = L(0.10, 0.11, 0.14)
PLATE, STEELM, GLOWM, HOT, PURP, PURP_H, PURP_S, DARKM = range(8)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.25, 0.82, 1.0), emit=1.1, rough=0.3),        # lamp lenses
    dict(name='Spark', color=L(0.70, 0.95, 1.0), emit=1.5, rough=0.3),       # arcs
    dict(name='Pane', color=L(0.52, 0.30, 0.86), emit=0.75, rough=0.25),     # rim of a slit pane
    dict(name='PaneCore', color=L(0.74, 0.52, 1.0), emit=0.95, rough=0.25),  # brighter middle of a pane
    dict(name='PaneScan', color=L(0.86, 0.66, 1.0), emit=1.05, rough=0.25),   # the bead travelling along a slit
    dict(name='Dark', rough=0.7, coat=0.0, metallic=0.2, paint=False),       # slit recess, grille
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D45 = pi / 4
C45 = cos(D45)

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
# Face k looks along k * 45 degrees: even k are the narrow faces (front, flanks, back), odd k the wide ones.
TZ = (0.26, 0.66, 0.80)          # foot of the dome, the break between its two tiers, the cap edge
AN = (1.20, 0.93, 0.64)          # apothem of the narrow faces at those heights
AW = (1.18, 0.80, 0.55)          # apothem of the wide faces
SK_A, SK_Z = 1.345, 0.24         # skirt: apothem at its top, height
PIPE_A, PIPE_Z, PIPE_R = 1.30, 0.275, 0.032
WIDE, NARROW = (1, 3, 5, 7), (0, 2, 4, 6)
MIR = {1: 1, 3: -1, 5: 1, 7: -1}                 # plate layouts are mirrored so both flanks match
SL0, SL1 = 0.468, 0.562                          # slit
PANES = ((-0.33, -0.20), (-0.18, 0.12), (0.14, 0.33))
F_A = radians(70)                                # the fin housing runs along this direction on the cap
F_C = rad(F_A) * -0.035
FRAME_H = 0.53

def tier(z):
    return 0 if z <= TZ[1] else 1

def ap(k, z, t=None):
    """Apothem of face k at height z (t forces a tier)."""
    A, i = (AW if k % 2 else AN), (tier(z) if t is None else t)
    return A[i] + (A[i + 1] - A[i]) * (z - TZ[i]) / (TZ[i + 1] - TZ[i])

def hw(k, z, t=None):
    """Half-width of face k at height z."""
    return (ap(k + 1, z, t) - ap(k, z, t) * C45) / C45

def fn(k, z, t=None):
    """Outward normal of face k in the tier of height z."""
    A, i = (AW if k % 2 else AN), (tier(z) if t is None else t)
    return (rad(k * D45) * (TZ[i + 1] - TZ[i]) - Z * (A[i + 1] - A[i])).normalized()

def fp(k, u, z, off=0.0, t=None):
    """Point on face k: u metres along the face (toward +angle), height z, lifted `off` along the normal."""
    a = k * D45
    return rad(a) * ap(k, z, t) + tan(a) * u + Z * z + fn(k, z, t) * off

def gp(s, w, z):
    """Point of the cap gear: s along the housing axis, w across it, height z."""
    return F_C + rad(F_A) * s + tan(F_A) * w + Z * z

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('frame', (0, 0, 0.26), (0, 0, 0.46), 'root')
bone('pipe', (0, 0, PIPE_Z), (0, 0, PIPE_Z + 0.1), 'root')
bone('cap', (0, 0, 0.78), (0, 0, 0.88), 'root')
bone('gear', (0, 0, 0.84), (0, 0, 0.94), 'cap')
bone('fin', gp(-0.13, 0, 0.90), gp(-0.13, 0, 1.00), 'gear')
for c in range(2):
    bone('carc%d' % c, gp(0.03, 0, 0.90), gp(0.03, 0, 0.98), 'gear')
for k in range(8):
    bone('lo%d' % k, fp(k, 0, 0.46, -0.16), fp(k, 0, 0.46, -0.04), 'root')
    bone('up%d' % k, fp(k, 0, 0.73, -0.12, 1), fp(k, 0, 0.73, -0.02, 1), 'cap')
for k in WIDE:
    bone('glow%d' % k, fp(k, 0, 0.51, -0.05), fp(k, 0, 0.51, 0.03), 'lo%d' % k)
    bone('scan%d' % k, fp(k, 0, 0.51, -0.03), fp(k, 0, 0.51, 0.04), 'lo%d' % k)
    for j, s in enumerate((-1, 1)):
        bone('butt%d%d' % (k, j), P(1.36, k * D45, 0.03) + tan(k * D45) * 0.37 * s,
             P(1.48, k * D45, 0.03) + tan(k * D45) * 0.37 * s, 'root')
for k in NARROW:
    bone('clamp%d' % k, P(1.28, k * D45, 0.22), P(1.40, k * D45, 0.22), 'root')
    for j, s in enumerate((-1, 1)):
        c = P(PIPE_A, k * D45, PIPE_Z) + tan(k * D45) * 0.17 * s
        bone('arc%d%d' % (k, j), c, c + rad(k * D45) * 0.08, 'pipe')

# ------------------------------------------------------------------ prism helpers
def planar(pts, n):
    e1 = (pts[1] - pts[0]).normalized()
    e2 = n.cross(e1)
    uv = [((p - pts[0]).dot(e1), (p - pts[0]).dot(e2)) for p in pts]
    u0, v0 = min(u for u, _ in uv), min(v for _, v in uv)
    uv = [(u - u0, v - v0) for u, v in uv]
    return uv, max(u for u, _ in uv) + 1e-4, max(v for _, v in uv) + 1e-4

def flat(b):
    b.charts[-1][2][-1].smooth = False

def prism(b, pts, out, thick, bone, color, mat=PLATE, bev=0.012, back=False, worn=0.3):
    """A hard-edged plate: the polygon pts is its outer face (looking along `out`), chamfered by bev and extruded
    `thick` inward. back=True chamfers and closes the far face too (a free-standing slab). color is a linear RGB
    tuple or fn(position)."""
    pts = [V(p) for p in pts]
    m = len(pts)
    n = V((0, 0, 0))
    for i in range(m):
        n += pts[i].cross(pts[(i + 1) % m])
    n.normalize()
    if n.dot(V(out)) < 0:
        n = -n
    c = sum(pts, V((0, 0, 0))) / m
    inset = [p + (c - p) * min(0.45, bev * 1.4 / max((c - p).length, 1e-6)) for p in pts]
    cf = color if callable(color) else (lambda co: color)
    levels = [(inset, 0.0, 0.0), (pts, bev, worn)]
    levels += [(pts, thick - bev, worn * 0.5), (inset, thick, -0.3)] if back else [(pts, thick, -0.35)]
    rings = []
    for ring, depth, w in levels:
        row = []
        for p in ring:
            co = p - n * depth
            col = cf(co)
            col = mix(col, STEEL_L, w) if w > 0 else mix(col, BLACK, -w)
            row.append(b.vert(co, col, bone, 0.0))
        rings.append(row)
    uv, W, H = planar(inset, n)
    b.charts.append([W, H, []])
    b.face(rings[0], uv, mat, uv); flat(b)
    per = [0.0]
    for i in range(m):
        per.append(per[-1] + (pts[(i + 1) % m] - pts[i]).length)
    vv = [0.0]
    for (_, d0, _), (_, d1, _) in zip(levels, levels[1:]):
        vv.append(vv[-1] + max(d1 - d0, bev * 1.4))
    b.charts.append([per[-1], vv[-1], []])
    for r in range(len(rings) - 1):
        for i in range(m):
            i1 = (i + 1) % m
            q = ((per[i], vv[r]), (per[i + 1], vv[r]), (per[i + 1], vv[r + 1]), (per[i], vv[r + 1]))
            b.face((rings[r][i], rings[r][i1], rings[r + 1][i1], rings[r + 1][i]), q, mat, q); flat(b)
    if back:
        b.charts.append([W, H, []])
        b.face(rings[-1][::-1], uv[::-1], mat, uv[::-1]); flat(b)

def on_face(k, uz, off, m=1, t=None):
    """Face-local outline [(u, z), ...] as points on face k, lifted off; m = -1 mirrors it."""
    return [fp(k, u * m, z, off, t) for u, z in uz]

def plate(b, k, uz, off, thick, bone, color, m=1, t=None, **kw):
    """A raised armour plate on face k with the outline uz."""
    prism(b, on_face(k, uz, off, m, t), fn(k, uz[0][1], t), thick, bone, color, **kw)

def slab(b, a, u0, w, prof, bone, color, **kw):
    """A block with the side profile prof [(r, z), ...] in the vertical plane through direction a, w wide, centred
    u0 beside that plane."""
    prism(b, [rad(a) * r + tan(a) * (u0 + w / 2) + Z * z for r, z in prof], tan(a), w, bone, color, back=True, **kw)

def gslab(b, w, prof, bone, color, **kw):
    """The same for the cap gear: prof [(s, z), ...] along the housing axis."""
    prism(b, [gp(s, w / 2, z) for s, z in prof], tan(F_A), w, bone, color, back=True, **kw)

def hazard(b, p00, p10, p11, p01, n, bone, out):
    """Diagonal yellow and black stripes filling the quad (bottom left, bottom right, top right, top left)."""
    p00, p10, p11, p01 = V(p00), V(p10), V(p11), V(p01)
    cl = lambda x: max(0.0, min(1.0, x))
    for i in range(-1, n):
        raw = [p00.lerp(p10, cl(i / n)), p00.lerp(p10, cl((i + 1) / n)), p01.lerp(p11, cl((i + 2) / n)), p01.lerp(p11, cl((i + 1) / n))]
        pts = [p for j, p in enumerate(raw) if (p - raw[j - 1]).length > 1e-5]
        if len(pts) < 3:
            continue
        nrm = V(out).normalized()
        uv, W, H = planar(pts, nrm)
        b.charts.append([W, H, []])
        col = YEL if i % 2 == 0 else BLACK
        b.face([b.vert(p, col, bone, 0.0) for p in pts], uv, PLATE, uv); flat(b)

def face_hazard(b, k, u0, u1, z0, z1, off, n, bone, m=1):
    hazard(b, fp(k, u0 * m, z0, off), fp(k, u1 * m, z0, off), fp(k, u1 * m, z1, off), fp(k, u0 * m, z1, off), n, bone, fn(k, z0))

def shade(base, lo, hi, *key):
    """A plate colour varied a little from plate to plate."""
    return mix(lo, hi, 0.25 + 0.6 * hsh(*key)) if base is None else mix(base, hi, 0.35 * hsh(*key))

def arc(b, bone, pts, mat=HOT):
    b.tube(pts, [0.003] + [0.005] * (len(pts) - 2) + [0.002], bone, BLACK, n=5, mat=mat)

# ------------------------------------------------------------------ model
def skirt_col(t, th, co):
    r = hypot(co.x, co.y)
    if r < 1.2:
        return GUN_D
    return mix(mix(GUN_D, GUN, 0.3 + 0.7 * hsh(round(th / D45 * 2), 4)), STEEL, 0.6 * ss(0.08, 0.02, co.z))

def base(b):
    """The skirt with its floor, the armoured boxes and the foot blocks: what stands before construction starts."""
    lathe(b, [(1.05, 0), (1.40, 0), (1.40, 0.07), (1.37, 0.10), (SK_A, SK_Z), (1.05, SK_Z)], 'root', skirt_col,
          n=16, a0=-pi / 8, sides=8)
    lathe(b, [(0.012, 0.20), (1.07, 0.20), (1.07, 0.25), (0.012, 0.25)], 'root', DARK, n=16)
    for k in NARROW:
        a = k * D45
        # grey foot under the clamp: the four feet reach the footprint edge
        slab(b, a, 0, 0.24, [(1.34, 0), (1.50, 0), (1.50, 0.09), (1.455, 0.14), (1.34, 0.14)], 'root', BLOCK, mat=STEELM, bev=0.014)
        for s in (-1, 1):   # a riveted plate on the skirt on either side of the clamp
            o = rad(a) * 0.985 + Z * 0.17
            pts = [rad(a) * r + tan(a) * u * s + Z * z for u, r, z in ((0.19, 1.385, 0.115), (0.50, 1.385, 0.115), (0.47, 1.363, 0.222), (0.19, 1.363, 0.222))]
            prism(b, pts, o, 0.025, 'root', shade(None, GUN, STEEL, k, s, 1), bev=0.008)
            for u in (0.225, 0.455):
                rivet(b, rad(a) * 1.378 + tan(a) * u * s + Z * 0.17, o, 'root', 0.014, STEEL_L)
    for k in WIDE:
        a = k * D45
        box_uz = [(-0.20, 0.03), (0.20, 0.03), (0.25, 0.08), (0.25, 0.24), (0.20, 0.29), (-0.20, 0.29), (-0.25, 0.24), (-0.25, 0.08)]
        prism(b, [rad(a) * 1.435 + tan(a) * u + Z * z for u, z in box_uz], rad(a), 0.12, 'root', shade(None, GUN, STEEL, k, 7), bev=0.02)
        pan = [(-0.13, 0.07), (0.13, 0.07), (0.18, 0.115), (0.18, 0.20), (0.13, 0.245), (-0.13, 0.245), (-0.18, 0.20), (-0.18, 0.115)]
        prism(b, [rad(a) * 1.452 + tan(a) * u + Z * z for u, z in pan], rad(a), 0.03, 'root', STEEL, mat=STEELM, bev=0.01)
        for u in (-0.215, 0.215):
            rivet(b, rad(a) * 1.436 + tan(a) * u + Z * 0.16, rad(a), 'root', 0.014, STEEL_L)

def conduit(b):
    """The conduit ring on the skirt ledge with a coupling at every corner, and the arcs that crawl along it."""
    cr_ = PIPE_A / cos(pi / 8)
    col = mix(STEEL_D, STEEL, 0.6)
    for k in range(8):
        p0, p1 = P(cr_, (k - 0.5) * D45, PIPE_Z), P(cr_, (k + 0.5) * D45, PIPE_Z)
        b.tube([p0, p1], [PIPE_R, PIPE_R], 'pipe', col, n=8, up=Z, mat=STEELM, caps=(False, False))
        d = tan((k + 0.5) * D45)
        cyl(b, p1 - d * 0.045, p1 + d * 0.045, PIPE_R * 1.45, 'pipe', STEEL, Z, n=8, mat=STEELM)
    for k in NARROW:
        a = k * D45
        for j, s in enumerate((-1, 1)):
            c = P(PIPE_A, a, PIPE_Z) + tan(a) * 0.17 * s
            zig = ((0.0, 0.030, 0.012), (0.05, 0.040, 0.034), (0.09, 0.044, -0.004), (0.15, 0.038, 0.038), (0.20, 0.046, 0.004), (0.26, 0.034, 0.024))
            arc(b, 'arc%d%d' % (k, j), [c + tan(a) * s * al + rad(a) * ro + Z * (up_ if (k // 2 + j) % 2 else 0.03 - up_)
                                        for al, ro, up_ in zig])

def frame(b):
    """The dark girder core under the armour, seen during Construct and in the seams between the plates."""
    def col(t, th, co):
        return mix(DARK, STEEL_D, 0.8 * ss(0.5, 0.95, cos(4 * th) ** 2))
    prof = [(0.02, 0.26), (1.11, 0.26), (0.73, 0.655), (0.47, 0.795), (0.02, 0.795)]
    lathe(b, prof, 'frame', col, n=16, a0=-pi / 8, sides=8)

def buttress(b, k, j, s):
    """A chunky block leaning against a wide face, with a hazard face."""
    a, bn, u = k * D45, 'butt%d%d' % (k, j), 0.37 * s
    w = 0.21 if (k + j) % 3 else 0.19
    slab(b, a, u, w, [(1.20, 0.0), (1.48, 0.0), (1.48, 0.24), (1.40, 0.34), (1.10, 0.42), (1.10, 0.36)], bn,
         lambda co: mix(BLOCK, BLOCK_L, 0.5 * ss(0.25, 0.42, co.z)), mat=STEELM, bev=0.02)
    o = rad(a) * 1.4835
    hazard(b, o + tan(a) * (u - 0.055) + Z * 0.05, o + tan(a) * (u + 0.055) + Z * 0.05,
           o + tan(a) * (u + 0.055) + Z * 0.215, o + tan(a) * (u - 0.055) + Z * 0.215, 4, bn, rad(a))
    cap_uz = [(1.385, 0.365), (1.13, 0.435)]   # a lighter wear plate on the sloping top
    nrm = (rad(a) * 0.08 + Z * 0.30).normalized()
    prism(b, [rad(a) * cap_uz[0][0] + tan(a) * (u - w * 0.36) + Z * cap_uz[0][1], rad(a) * cap_uz[0][0] + tan(a) * (u + w * 0.36) + Z * cap_uz[0][1],
              rad(a) * cap_uz[1][0] + tan(a) * (u + w * 0.36) + Z * cap_uz[1][1], rad(a) * cap_uz[1][0] + tan(a) * (u - w * 0.36) + Z * cap_uz[1][1]],
          nrm, 0.02, bn, BLOCK_L, mat=STEELM, bev=0.008)

def wide_face(b, k):
    """A wide lower facet: slit with purple panes, brow, cheeks, sill with its hazard stripe."""
    m, bn = MIR[k], 'lo%d' % k
    g = 0.012
    plate(b, k, [(-hw(k, 0.262) + g, 0.262), (hw(k, 0.262) - g, 0.262), (hw(k, 0.655) - g, 0.655), (-hw(k, 0.655) + g, 0.655)],
          0.0, 0.07, bn, shade(None, GUN_D, GUN, k, 0), bev=0.012)
    R = 0.05   # how far the armour stands off the facet: the slit lies this deep
    brow = [(-0.44, 0.575), (0.455, 0.575), (0.455, 0.615), (0.41, 0.648), (-0.39, 0.648), (-0.44, 0.61)]
    plate(b, k, brow, R, R, bn, shade(None, GUN, STEEL, k, 1), m)
    plate(b, k, [(0.36, 0.452), (0.475, 0.452), (0.475, 0.565), (0.36, 0.565)], R, R, bn, shade(None, GUN, STEEL, k, 2), m)
    plate(b, k, [(-0.49, 0.43), (-0.355, 0.43), (-0.355, 0.565), (-0.49, 0.565)], R, R, bn, shade(None, GUN, STEEL, k, 3), m)
    sill = [(-0.20, 0.285), (0.20, 0.285), (0.245, 0.33), (0.245, 0.405), (0.19, 0.455), (-0.19, 0.455), (-0.245, 0.405), (-0.245, 0.33)]
    plate(b, k, sill, R, R, bn, shade(None, GUN, STEEL, k, 4), m)
    plate(b, k, [(-0.345, 0.432), (0.35, 0.432), (0.35, 0.459), (-0.345, 0.459)], R + 0.006, R, bn, STEEL_D, m, bev=0.006)
    face_hazard(b, k, -0.16, 0.16, 0.30, 0.35, R + 0.002, 7, bn, m)
    for u, z in ((-0.40, 0.612), (0.415, 0.612), (-0.12, 0.612), (0.16, 0.612), (-0.20, 0.395), (0.20, 0.395)):
        rivet(b, fp(k, u * m, z, R), fn(k, z), bn, 0.014, STEEL_L)
    for u in (-0.27, 0.22):   # clip lugs holding the brow
        plate(b, k, [(u - 0.03, 0.56), (u + 0.03, 0.56), (u + 0.03, 0.60), (u - 0.03, 0.60)], R + 0.018, 0.03, bn, BLOCK, m, mat=STEELM, bev=0.006)
    # the slit: dark recess, three unequal panes (a rim and a brighter core each), mullions, the scanning bead
    plate(b, k, [(-0.36, SL0 - 0.012), (0.365, SL0 - 0.012), (0.365, SL1 + 0.016), (-0.36, SL1 + 0.016)], 0.004, 0.004, bn, BLACK, m, mat=DARKM, bev=0.001)
    for u0, u1 in PANES:
        plate(b, k, [(u0, SL0), (u1, SL0), (u1, SL1), (u0, SL1)], 0.012, 0.008, 'glow%d' % k, BLACK, m, mat=PURP, bev=0.004)
        plate(b, k, [(u0 + 0.022, SL0 + 0.017), (u1 - 0.022, SL0 + 0.017), (u1 - 0.014, SL1 - 0.015), (u0 + 0.014, SL1 - 0.015)],
              0.017, 0.006, 'glow%d' % k, BLACK, m, mat=PURP_H, bev=0.003)
    for u in (-0.19, 0.13, -0.03):
        plate(b, k, [(u - 0.009, SL0 - 0.008), (u + 0.009, SL0 - 0.008), (u + 0.009, SL1 + 0.008), (u - 0.009, SL1 + 0.008)],
              0.03 if u != -0.03 else 0.022, 0.02, bn, STEEL_D, m, mat=STEELM, bev=0.003)
    plate(b, k, [(-0.016, SL0 + 0.004), (0.016, SL0 + 0.004), (0.016, SL1 - 0.004), (-0.016, SL1 - 0.004)], 0.024, 0.006,
          'scan%d' % k, BLACK, mat=PURP_S, bev=0.002)

def lamp_on(b, p, n, r, bn, lens):
    lamp(b, p, n, r, bn, lens, STEEL, GLOWM, mat=STEELM)

def narrow_face(b, k):
    """A narrow lower facet: side plates, hazard chevrons, and the navy lamp plate (front) or ear (other faces)."""
    bn = 'lo%d' % k
    g = 0.012
    plate(b, k, [(-hw(k, 0.262) + g, 0.262), (hw(k, 0.262) - g, 0.262), (hw(k, 0.655) - g, 0.655), (-hw(k, 0.655) + g, 0.655)],
          0.0, 0.07, bn, shade(None, GUN_D, GUN, k, 0), bev=0.012)
    for s in (-1, 1):
        top = 0.52 if (k // 2 + (s > 0)) % 2 else 0.46
        uz = [(0.19, 0.285), (hw(k, 0.285) - 0.028, 0.285), (hw(k, top) - 0.028, top), (0.19, top)]
        plate(b, k, uz, 0.03, 0.03, bn, shade(None, GUN, STEEL, k, s), s)
        rivet(b, fp(k, 0.225 * s, top - 0.035, 0.03), fn(k, 0.4), bn, 0.014, STEEL_L)
        rivet(b, fp(k, (hw(k, 0.32) - 0.065) * s, 0.32, 0.03), fn(k, 0.4), bn, 0.014, STEEL_L)
        face_hazard(b, k, 0.085, 0.165, 0.30, 0.43, 0.004, 4, bn, s)
    n = fn(k, 0.5)
    if k == 0:   # front: a strut from the clamp up to a navy shield with the lamp
        plate(b, k, [(-0.055, 0.30), (0.055, 0.30), (0.055, 0.50), (-0.055, 0.50)], 0.035, 0.035, bn, BLOCK, mat=STEELM)
        plate(b, k, [(-0.075, 0.39), (0.075, 0.39), (0.075, 0.43), (-0.075, 0.43)], 0.05, 0.03, bn, BLOCK_L, mat=STEELM, bev=0.006)
        sh = [(-0.14, 0.455), (-0.075, 0.455), (-0.06, 0.485), (0.06, 0.485), (0.075, 0.455), (0.14, 0.455), (0.155, 0.61), (0.115, 0.645), (-0.115, 0.645), (-0.155, 0.61)]
        plate(b, k, sh, 0.055, 0.05, bn, lambda co: mix(NAVY, NAVY_L, 0.5 * ss(0.5, 0.65, co.z)), bev=0.014)
        for u, z in ((-0.115, 0.49), (0.115, 0.49), (-0.105, 0.615), (0.105, 0.615)):
            rivet(b, fp(k, u, z, 0.055), n, bn, 0.014, STEEL_L)
        lamp_on(b, fp(k, 0, 0.56, 0.062), n, 0.036, bn, 'lens%d' % k)
    else:        # flanks and back: a wider plate below and a navy ear standing up at the shoulder
        plate(b, k, [(-0.10, 0.30), (0.10, 0.30), (0.10, 0.455), (-0.10, 0.455)], 0.03, 0.03, bn, shade(None, GUN, STEEL, k, 9))
        a = k * D45
        d = (Z * 0.75 - rad(a) * 0.66).normalized()
        out = (rad(a) * 0.75 + Z * 0.66).normalized()
        c0, t = fp(k, 0, 0.50, 0.085), tan(a)
        pts = [c0 - t * 0.155, c0 + t * 0.155, c0 + d * 0.24 + t * 0.155, c0 + d * 0.30 + t * 0.10, c0 + d * 0.30 - t * 0.10, c0 + d * 0.24 - t * 0.155]
        prism(b, pts, out, 0.085, bn, lambda co: mix(NAVY, NAVY_L, 0.5 * ss(0.55, 0.75, co.z)), bev=0.016, back=True)
        for su in (-1, 1):
            rivet(b, c0 + d * 0.04 + t * 0.115 * su, out, bn, 0.014, STEEL_L)
            rivet(b, c0 + d * 0.235 + t * 0.105 * su, out, bn, 0.014, STEEL_L)
        lamp_on(b, c0 + d * 0.145 + out * 0.008, out, 0.036, bn, 'lens%d' % k)

for k in NARROW:   # lens bones: declared here because their place depends on the face
    if k == 0:
        p, n = fp(k, 0, 0.56, 0.062), fn(k, 0.5)
    else:
        a = k * D45
        p = fp(k, 0, 0.50, 0.085) + (Z * 0.75 - rad(a) * 0.66).normalized() * 0.145
        n = (rad(a) * 0.75 + Z * 0.66).normalized()
    bone('lens%d' % k, p - n * 0.05, p + n * 0.02, 'lo%d' % k)

def clamp(b, k):
    """The navy clamp block that grips the conduit on a narrow face (wider on the flanks)."""
    a, bn = k * D45, 'clamp%d' % k
    w = 0.26 if k in (0, 4) else 0.34
    top = 0.40 if k in (0, 4) else 0.37
    slab(b, a, 0, w, [(1.12, 0.12), (1.47, 0.12), (1.47, top - 0.08), (1.38, top), (1.12, top)], bn,
         lambda co: mix(NAVY, NAVY_L, 0.45 * ss(0.25, 0.40, co.z)), bev=0.018)
    for su in (-1, 1):
        for z in (0.16, top - 0.105):
            rivet(b, rad(a) * 1.47 + tan(a) * (w / 2 - 0.04) * su + Z * z, rad(a), bn, 0.015, STEEL_L)
    # a grey collar on either side where the conduit enters
    for su in (-1, 1):
        c = P(PIPE_A, a, PIPE_Z) + tan(a) * (w / 2 + 0.012) * su
        cyl(b, c - tan(a) * 0.022, c + tan(a) * 0.022, PIPE_R * 1.5, bn, STEEL, Z, n=8, mat=STEELM)

def upper(b, k):
    """An upper facet with its raised plates."""
    bn = 'up%d' % k
    g = 0.012
    plate(b, k, [(-hw(k, 0.667, 1) + g, 0.667), (hw(k, 0.667, 1) - g, 0.667), (hw(k, 0.795, 1) - g, 0.795), (-hw(k, 0.795, 1) + g, 0.795)],
          0.0, 0.05, bn, shade(None, GUN_D, GUN, k, 5), t=1, bev=0.01)
    n = fn(k, 0.7, 1)
    if k % 2:
        m = MIR[k]
        for i, uz in enumerate(([(-0.43, 0.688), (-0.045, 0.688), (-0.045, 0.776), (-0.33, 0.776)],
                                [(0.05, 0.688), (0.40, 0.688), (0.305, 0.776), (0.05, 0.776)])):
            plate(b, k, uz, 0.022, 0.022, bn, shade(None, GUN, STEEL, k, 6 + i), m, t=1, bev=0.008)
        for u, z in ((-0.385, 0.70), (-0.08, 0.70), (-0.08, 0.764), (-0.31, 0.764), (0.085, 0.70), (0.355, 0.70), (0.085, 0.764), (0.285, 0.764)):
            rivet(b, fp(k, u * m, z, 0.022, 1), n, bn, 0.013, STEEL_L)
    else:
        plate(b, k, [(-0.135, 0.688), (0.135, 0.688), (0.095, 0.776), (-0.095, 0.776)], 0.022, 0.022, bn, shade(None, GUN, STEEL, k, 8), t=1, bev=0.008)
        for u in (-0.085, 0.085):
            rivet(b, fp(k, u, 0.732, 0.022, 1), n, bn, 0.013, STEEL_L)

def oct_pts(an, aw, z):
    out = []
    for k in range(8):
        a0, a1 = (an, aw) if k % 2 == 0 else (aw, an)
        out.append(rad(k * D45) * a0 + tan(k * D45) * ((a1 - a0 * C45) / C45) + Z * z)
    return out

def cap(b):
    """The flat cap: a deck and a raised eight-sided platform."""
    prism(b, oct_pts(0.648, 0.558, 0.805), Z, 0.045, 'cap', GUN_D, bev=0.008)
    prism(b, oct_pts(0.585, 0.50, 0.855), Z, 0.055, 'cap', lambda co: mix(GUN, STEEL, 0.6 * hsh(round(co.x * 3), round(co.y * 3))), bev=0.022)
    for i, p in enumerate(oct_pts(0.50, 0.425, 0.855)):
        rivet(b, p, Z, 'cap', 0.014, STEEL_L)

def gear(b):
    """On the cap: the stepped fin housing, the raked fin and the vent wedge with its grille."""
    gslab(b, 0.24, [(-0.33, 0.85), (0.05, 0.85), (0.05, 0.905), (0.0, 0.94), (-0.28, 0.94), (-0.33, 0.905)], 'gear', STEEL, mat=STEELM, bev=0.016)
    gslab(b, 0.13, [(-0.265, 0.935), (-0.015, 0.935), (-0.05, 0.98), (-0.245, 0.98)], 'gear', BLOCK, mat=STEELM, bev=0.01)
    for s in (-0.25, -0.06):   # feet of the housing
        for w in (-1, 1):
            box(b, gp(s, 0.10 * w, 0.872), gp(s, 0.158 * w, 0.866), 0.028, 0.02, 'gear', STEEL_D, Z, n=8, mat=STEELM)
    fin = [(-0.245, 0.95), (-0.03, 0.95), (-0.25, 1.40), (-0.335, 1.425)]
    gslab(b, 0.075, fin, 'fin', lambda co: mix(STEEL, BLOCK, ss(0.95, 1.4, co.z)), mat=STEELM, bev=0.012)
    gslab(b, 0.091, [(-0.22, 1.0), (-0.09, 1.0), (-0.215, 1.27), (-0.268, 1.27)], 'fin', BLOCK, mat=STEELM, bev=0.006)
    gslab(b, 0.087, [(-0.272, 1.30), (-0.222, 1.30), (-0.258, 1.385), (-0.30, 1.395)], 'fin', BLOCK, mat=STEELM, bev=0.005)
    gslab(b, 0.19, [(0.05, 0.85), (0.40, 0.85), (0.40, 0.885), (0.13, 0.965), (0.05, 0.965)], 'gear', mix(STEEL_D, STEEL, 0.5), mat=STEELM, bev=0.014)
    e, t = rad(F_A), tan(F_A)
    sl = (e * 0.27 - Z * 0.08).normalized()   # down the slope of the wedge
    nrm = (e * 0.08 + Z * 0.27).normalized()
    c = gp(0.155, 0, 0.9576) + nrm * 0.002
    prism(b, [c - t * 0.062, c + t * 0.062, c + sl * 0.215 + t * 0.062, c + sl * 0.215 - t * 0.062], nrm, 0.004, 'gear', BLACK, mat=DARKM, bev=0.001)
    for i in range(5):
        p = c + sl * (0.022 + 0.043 * i) + nrm * 0.008
        prism(b, [p - t * 0.062, p + t * 0.062, p + sl * 0.018 + t * 0.062, p + sl * 0.018 - t * 0.062], nrm, 0.01, 'gear', STEEL_L, mat=STEELM, bev=0.003)
    # arcs between the housing and the vent
    arc(b, 'carc0', [gp(0.02, 0.05, 0.945), gp(0.055, 0.075, 0.925), gp(0.035, 0.10, 0.905), gp(0.07, 0.125, 0.89), gp(0.05, 0.14, 0.862)])
    arc(b, 'carc1', [gp(0.03, -0.03, 0.945), gp(0.065, -0.01, 0.975), gp(0.06, -0.06, 0.985), gp(0.10, -0.075, 0.97), gp(0.085, -0.10, 0.93)])

def build(b):
    base(b)
    conduit(b)
    frame(b)
    for k in range(8):
        (wide_face if k % 2 else narrow_face)(b, k)
        upper(b, k)
    for k in WIDE:
        for j, s in enumerate((-1, 1)):
            buttress(b, k, j, s)
    for k in NARROW:
        clamp(b, k)
    cap(b)
    gear(b)

# ------------------------------------------------------------------ clips
LO = ['lo%d' % k for k in range(8)]; UP = ['up%d' % k for k in range(8)]
BUTTS = ['butt%d%d' % (k, j) for k in WIDE for j in (0, 1)]
CLAMPS = ['clamp%d' % k for k in NARROW]
LENSES = ['lens%d' % k for k in NARROW]
GLOWS = ['glow%d' % k for k in WIDE]; SCANS = ['scan%d' % k for k in WIDE]
ARCS = ['arc%d%d' % (k, j) for k in NARROW for j in (0, 1)] + ['carc0', 'carc1']
MOVED = ['cap', 'pipe', 'fin'] + LENSES + SCANS
SCALED = ['frame', 'gear', 'fin'] + LO + UP + BUTTS + CLAMPS + LENSES + GLOWS + SCANS + ARCS
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
ARC_ON = {'arc00': ((3, 6), (27, 29)), 'arc01': ((14, 17), (38, 40)), 'arc20': ((9, 11),), 'arc21': ((21, 24), (44, 46)),
          'arc40': ((6, 8), (31, 34)), 'arc41': ((18, 20),), 'arc60': ((12, 15), (36, 38)), 'arc61': ((1, 3), (25, 27)),
          'carc0': ((8, 11), (29, 31), (41, 43)), 'carc1': ((17, 19), (34, 37))}

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for i, k in enumerate(WIDE):
        u = 0.27 * sin(w + i * pi / 2)                       # the bead scans along the slit and back
        fk['scan%d' % k] = (I4, tuple(tan(k * D45) * u))
        s = 1 + 0.035 * sin(2 * w + i * 1.3)                 # the panes breathe
        sc['glow%d' % k] = (s, s, s)
    for i, n in enumerate(LENSES):                           # the lamps swell one after another
        u = ((f - 12 * i) % IDLE) / 10.0
        s = 1 + 0.12 * sin(pi * u) ** 2 if u < 1 else 1.0
        sc[n] = (s, s, s)
    for n, on in ARC_ON.items():
        sc[n] = GONE
        for f0, f1 in on:
            if f0 <= f <= f1:
                j = 0.8 + 0.4 * hsh(f, len(n) + f0)
                sc[n] = (j, 1.0, j) if n.startswith('arc') else (j, j, j)
    fk['fin'] = (Rz(radians(4) * sin(w)), (0, 0, 0))         # the fin trims a few degrees to and fro
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur=5.0, over=1.08):
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.7, over, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

def construct(f):
    fk, sc = rest()
    up = curve([(2, 0.02, 's'), (16, 1.0, 'o')], f)          # the core rises out of the floor and lifts the cap
    sc['frame'] = (1.0, up, 1.0)
    fk['cap'] = (I4, (0, 0, -FRAME_H * (1 - up)))
    fk['pipe'] = (I4, (0, 0, -0.10 * curve([(5, 1, 's'), (12, 0, 'o')], f)))
    for i, n in enumerate(BUTTS):
        sc[n] = pop(f, 12 + 1.6 * ((i * 3) % 8), 6)
    for i, n in enumerate(CLAMPS):
        sc[n] = pop(f, 20 + 2.5 * i, 6)
    for i, k in enumerate((1, 5, 3, 7, 0, 4, 2, 6)):         # the wide facets first, then the narrow ones
        t0 = 26 + 2.4 * i
        sc['lo%d' % k] = pop(f, t0, 6, 1.05)
    for i, k in enumerate((0, 3, 6, 1, 4, 7, 2, 5)):
        sc['up%d' % k] = pop(f, 42 + 1.3 * i, 5, 1.05)
    sc['gear'] = pop(f, 51, 5)
    s = curve([(55, 0.02, 's'), (60, 1.06, 'o'), (62, 1.0, 's')], f)
    sc['fin'] = (1.0, s, 1.0)                                # the fin slides up out of its housing
    for i, k in enumerate(WIDE):                             # the panes grow out of the dark slits
        g = curve([(58 + 1.5 * i, 0.02, 's'), (61 + 1.5 * i, 1.08, 'o'), (63 + 1.5 * i, 1.0, 's')], f)
        sc['glow%d' % k] = (g, g, g)
        s = curve([(65 + i, 0.02, 's'), (68 + i, 1.0, 'o')], f)
        sc['scan%d' % k] = (s, s, s)
    for i, n in enumerate(LENSES):                           # lenses come out of their housings
        on = curve([(60 + 1.5 * i, 1, 's'), (62 + 1.5 * i, 0, 'o')], f)
        h, t, _ = BONES[n]
        fk[n] = (I4, tuple((h - t).normalized() * 0.05 * on))
    for i, n in enumerate(ARCS):                             # first arcs
        t0 = 62 + (i * 3) % 8
        sc[n] = (1.0, 1.0, 1.0) if f in (t0, t0 + 1, t0 + 3) else GONE
    if f == CONSTRUCT:
        return rest()[0], planted, rest()[1]
    return fk, planted, sc

UNIT = dict(
    slug='covert_ops_nexus_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/covert_ops_nexus_dome_idle.png',
    describe='a low faceted eight-sided armoured dome of dark gunmetal steel plates on an eight-sided riveted skirt: four wide faces each with a horizontal slit of three glowing purple panes between raised riveted armour plates, two chunky grey buttress blocks with black-and-yellow hazard faces and an armoured box between them; four narrow faces each with a navy blue clamp block gripping a steel conduit ring and a navy blue plate with a round glowing cyan lamp; a flat eight-sided cap carrying a raked dark steel fin on a stepped housing and a vent wedge with a grille',
    paint_style='dark worn gunmetal armour plates with rivets, scratches, chipped edges and faint rust, navy blue painted clamps and lamp plates with chipped paint, black-and-yellow hazard stripes, lighter grey buttress blocks, glowing purple slit panes, round glowing cyan lamps, thin cyan electric arcs.',
    paint_notes={'top': 'The fin and the vent wedge on the cap are seen from straight above; keep the eight-sided plate layout.',
                 'side': 'The front of the building is on the right. Keep every plate dark gunmetal; only the clamps and lamp plates are navy blue.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
