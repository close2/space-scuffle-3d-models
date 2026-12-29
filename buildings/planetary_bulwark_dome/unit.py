"""Planetary Bulwark Dome (automaton_directorate fortified main base, footprint 5 x 5 cells = 5 x 5 m): the Foundry
Core's octagon turned fortress. A hazard-striped kerb, a sloped lower tier of armour plates between eight grey corner
buttresses (yellow door bunkers on the axis faces, strapped yellow or navy plates on the diagonal faces), a recessed
neck with a cyan light band, a smaller upper tier of yellow faces with arched lamps and navy lamp boxes, two small
secondary turrets on the flank boxes, and on top a turning turret with yellow trunnion cheeks, navy breech blocks and
twin long kinetic cannons with glowing coils.
Run: ../../kit/unit.sh buildings/planetary_bulwark_dome stills clip=Idle clip=Construct

The marker bones `fx_muzzle.L` (+Y barrel) and `fx_muzzle.R` sit at the muzzles and point along the barrels; each is
parented to its barrel bone. The model is symmetric about the XZ plane except for the antenna cluster at the rear
right, so the mirrored side paint view fits both flanks. Glow materials are constant, so lights switch on by
geometry: lenses grow out of the core, the light band and the coils swell out of their dark carriers."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.46, 0.47, 0.48); STEEL_L = L(0.63, 0.64, 0.64); STEEL_D = L(0.27, 0.28, 0.30); GUN = L(0.20, 0.21, 0.23)
NAVY = L(0.22, 0.33, 0.52); NAVY_L = L(0.34, 0.46, 0.64); NAVY_D = L(0.14, 0.21, 0.35)
YEL = L(0.87, 0.64, 0.15); YEL_L = L(0.94, 0.76, 0.31); YEL_D = L(0.60, 0.43, 0.10)
BLACK = L(0.07, 0.07, 0.08); SOOT = L(0.12, 0.12, 0.13)
PLATE, STEELM, GLOWM, GLOWD, HOT = range(5)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.3),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.20, 0.78, 0.95), emit=1.0, rough=0.3),        # lenses, coils, light band
    dict(name='GlowDeep', color=L(0.08, 0.50, 0.78), emit=0.8, rough=0.3),    # their darker tone
    dict(name='GlowHot', color=L(0.66, 0.96, 1.0), emit=1.3, rough=0.3),      # their bright cores
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
D45 = pi / 4
T8 = sqrt(2) - 1                 # tan(22.5 deg): half a face of an octagon of apothem 1
C8 = 1 / cos(pi / 8)             # corner radius of an octagon of apothem 1

def rad(a): return V((cos(a), sin(a), 0))
def tanv(a): return V((-sin(a), cos(a), 0))
def FA(k): return k * D45                 # angle of face k (0 = front, +X)
def CA(j): return (j + 0.5) * D45         # angle of corner j, between faces j and j + 1
def MS(k): return 1 if k < 4 else -1      # sign that mirrors face k's sideways offsets onto face 8 - k

def FP(ap, k, lat, z):
    """Point on face k of an octagon of apothem ap, lat metres along the face from its middle, at height z."""
    return P(ap, FA(k), z) + tanv(FA(k)) * lat

# ------------------------------------------------------------------ dimensions (metres)
KERB = (2.30, 0.18)                               # apothem and top of the kerb
LOW = [(2.24, 0.16), (2.17, 0.52), (1.60, 1.12), (1.56, 1.17)]   # lower tier outside: (apothem, z)
LOW_IN = 1.10
NECK = (1.14, 1.44)                               # neck: apothem, top
UPP = [(1.30, 1.40), (1.36, 1.46), (1.36, 1.60), (1.30, 1.66), (1.02, 2.24), (0.98, 2.27)]   # upper tier outside
DECK = 2.30
RING_Z = 2.42                                     # top of the turret plinth
TRUN = V((0.10, 0, 2.84))                         # trunnion: the guns pitch here
ELEV = 5 * D
GD = V((cos(ELEV), 0, sin(ELEV)))                 # along the barrels
GU = V((-sin(ELEV), 0, cos(ELEV)))                # the guns' own up
BY = 0.31                                         # barrel axis, y
MUZZLE = 2.42                                     # muzzle, metres from the trunnion along GD
ST = V((0, 1.12, 2.18))                           # foot of the left secondary turret
ANT = P(1.68, 225 * D, 1.12)                      # antenna cluster on the lower tier's rim

LOW_N = V((LOW[2][1] - LOW[1][1], LOW[1][0] - LOW[2][0])).normalized()   # (radial, z) of the lower slope's normal
UPP_N = V((UPP[4][1] - UPP[3][1], UPP[3][0] - UPP[4][0])).normalized()

def slope(seg, n2, k, lat, z, off=0.0):
    (a0, z0), (a1, z1) = seg
    return FP(a0 + (a1 - a0) * (z - z0) / (z1 - z0), k, lat, z) + (rad(FA(k)) * n2.x + Z * n2.y) * off

def LP(k, lat, z, off=0.0):
    """Point on the lower tier's slope of face k, off metres out along its normal."""
    return slope((LOW[1], LOW[2]), LOW_N, k, lat, z, off)

def UPt(k, lat, z, off=0.0):
    """Point on the upper tier's slope of face k."""
    return slope((UPP[3], UPP[4]), UPP_N, k, lat, z, off)

def LN(k): return rad(FA(k)) * LOW_N.x + Z * LOW_N.y
def UN(k): return rad(FA(k)) * UPP_N.x + Z * UPP_N.y

def G(x, y, u):
    """Point in the guns' frame: x along the barrels from the trunnion, y to the left, u along the guns' up."""
    return TRUN + GD * x + Y * y + GU * u

def rib_axis(j, t):
    return P(2.45 - 0.06 * t, CA(j), 0.02 + 0.5 * t)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('neck', (0, 0, 0.18), (0, 0, 0.5), 'root')
bone('nglow', (0, 0, 1.31), (0, 0, 1.45), 'neck')
bone('dlight', (0, 0, 0.40), (0, 0, 0.55), 'root')
bone('upper', (0, 0, 0.30), (0, 0, 0.6), 'root')
bone('lens', (0, 0, 1.90), (0, 0, 2.05), 'upper')
for k in range(8):
    bone('wall%d' % k, FP(1.8, k, 0, 0.16), FP(1.8, k, 0, 0.5), 'root')
    bone('up%d' % k, FP(0.95, k, 0, 0.25), FP(0.95, k, 0, 0.55), 'root')
    bone('rib%d' % k, rib_axis(k, 0), rib_axis(k, 0.6), 'root')
bone('ant', ANT - Z * 0.05, ANT + Z * 0.2, 'root')
bone('st_l', ST - Z * 0.25, ST + Z * 0.05, 'up2')
bone('st_r', ST - Z * 0.25, ST + Z * 0.05, 'up6', -1)
bone('ring', (0, 0, 2.10), (0, 0, 2.3), 'upper')
bone('turret', (0, 0, 2.36), (0, 0, 2.66), 'ring')
bone('gun', TRUN, TRUN + GD * 0.3, 'turret')
bone('glamp', G(0.36, 0, 0.02), G(0.36, 0, 0.12), 'gun')
for s, sfx, fx in ((1, '_l', 'fx_muzzle.L'), (-1, '_r', 'fx_muzzle.R')):
    bone('barrel' + sfx, G(0.40, BY, 0), G(0.70, BY, 0), 'gun', s)
    bone('bglow' + sfx, G(0.66, BY, 0), G(0.86, BY, 0), 'barrel' + sfx, s)
    bone(fx, G(MUZZLE, BY, 0), G(MUZZLE + 0.1, BY, 0), 'barrel' + sfx, s)

# ------------------------------------------------------------------ helpers
def facet(b, prof, k, bone, color, sub=6, w=1.0, mat=0):
    """A flat-faced solid on face k of the octagon: the closed cross-section prof [(apothem, z), ...] swept across
    the face, w of the face's width wide (the width follows the apothem, so it narrows upward).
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

def prism(b, poly, O, U, Vv, W, w0, w1, bone, color, mat=0, edge_color=None):
    """A flat-faced armour block: the convex outline poly [(u, v), ...] in the plane through O spanned by U and Vv,
    extruded from w0 to w1 along W. edge_color tints the rim of the two big faces a little (worn edges)."""
    O, U, Vv, W = V(O), V(U), V(Vv), V(W)
    n = len(poly)
    cu = sum(p[0] for p in poly) / n; cv = sum(p[1] for p in poly) / n
    u0 = min(p[0] for p in poly); v0 = min(p[1] for p in poly)
    bw = max(p[0] for p in poly) - u0; bh = max(p[1] for p in poly) - v0
    per = [0.0]
    for i in range(n):
        per.append(per[-1] + hypot(poly[(i + 1) % n][0] - poly[i][0], poly[(i + 1) % n][1] - poly[i][1]))
    ec = edge_color or color
    rows = []
    for w in (w0, w1):
        b.charts.append([bw, bh, []])
        rim_ = [b.vert(O + U * p[0] + Vv * p[1] + W * w, ec, bone, 0.5) for p in poly]
        c = b.vert(O + U * cu + Vv * cv + W * w, color, bone, 0.5)
        for i in range(n):
            i1 = (i + 1) % n
            uv = ((poly[i][0] - u0, poly[i][1] - v0), (poly[i1][0] - u0, poly[i1][1] - v0), (cu - u0, cv - v0))
            b.face((rim_[i], rim_[i1], c), uv, mat, uv)
            b.charts[-1][2][-1].smooth = False
        rows.append(rim_)
    b.charts.append([per[-1], abs(w1 - w0), []])
    side = [[b.vert(O + U * p[0] + Vv * p[1] + W * w, color, bone, 0.5) for p in poly] for w in (w0, w1)]
    for i in range(n):
        i1 = (i + 1) % n
        uv = ((per[i], 0), (per[i + 1], 0), (per[i + 1], abs(w1 - w0)), (per[i], abs(w1 - w0)))
        b.face((side[0][i], side[0][i1], side[1][i1], side[1][i]), uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

def slab(b, c, u, v, w, bone, color, mat=0):
    """An eight-vertex block with centre c and half-extent vectors u, v, w."""
    prism(b, [(-1, -1), (1, -1), (1, 1), (-1, 1)], c, u, v, V(w).normalized(), -V(w).length, V(w).length, bone, color, mat)

def placed(b, n0, M):
    """Moves the vertices made since the builder had n0 vertices by the matrix M (for lathed parts off the axis)."""
    for v in list(b.bm.verts)[n0:]:
        v.co = M @ v.co

def bolt(b, p, nrm, bone, r=0.024, color=STEEL_L, mat=0):
    """A cheap bolt head."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=5, k=3, mat=mat)

def plate(b, p0, p1, a, c, nrm, bone, color, bolts=True, mat=0, bev=0.25):
    """An armour plate lying on a surface with normal nrm from p0 to p1, a wide (half) and 2 c thick, with a bolt
    in each corner."""
    p0, p1 = V(p0), V(p1)
    box(b, p0, p1, a, c, bone, color, nrm, e=7, n=12, mat=mat, bev=bev)
    if bolts:
        d = (p1 - p0).normalized()
        sd = d.cross(V(nrm).normalized())
        for t in (0.07, -0.07):
            for sx in (-1, 1):
                q = (p0 + d * t if t > 0 else p1 + d * t) + sd * (a - 0.06) * sx + V(nrm).normalized() * c
                bolt(b, q, nrm, bone)

# ------------------------------------------------------------------ model: base and lower tier
def kerb_col(t, th, co):
    r = hypot(co.x, co.y)
    if r < 2.0:
        return SOOT
    if co.z < 0.14 and co.z > 0.01:      # hazard stripes on the outer face, two columns each
        return YEL if round(th / (2 * pi / 96)) % 4 < 2 else BLACK
    return mix(STEEL_D, STEEL, ss(0.0, 0.18, co.z))

def wall_col(k):
    def f(t, u, co):
        if co.z > 1.165:
            return STEEL                                   # the rim deck
        if co.z < 0.53:
            return mix(STEEL_D, STEEL, ss(0.15, 0.55, co.z) * 0.6)   # the dark lower band
        if k % 2 == 0 or k in (3, 5):
            return mix(NAVY_D, NAVY, ss(0.5, 1.1, co.z))
        return mix(STEEL_D, STEEL, 0.5)                    # under the yellow plates
    return f

def base(b):
    lathe(b, [(0.012, 0), (KERB[0], 0), (KERB[0], 0.15), (KERB[0] - 0.04, KERB[1]), (0.012, KERB[1])], 'root', kerb_col,
          n=96, a0=pi / 8, sides=8, mat=STEELM)

def bunker(b, k):
    """The yellow door bunker of an axis face: its frame's outer face is the edge of the footprint."""
    bn, a = 'wall%d' % k, FA(k)
    facet(b, [(1.9, 0.16), (2.40, 0.16), (2.40, 0.86), (2.32, 0.97), (1.64, 1.135), (1.64, 0.9)], k, bn,
          lambda t, u, co: mix(YEL_D, YEL, ss(0.2, 0.8, co.z)) if abs(u) < 0.47 else YEL_L, sub=4, w=0.52)
    for s in (-1, 1):
        box(b, FP(2.44, k, s * 0.29, 0.0), FP(2.44, k, s * 0.29, 0.62), 0.075, 0.06, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.1)
        # grey cheek blocks beside the bunker
        box(b, FP(2.30, k, s * 0.62, 0.10), FP(2.26, k, s * 0.62, 0.50), 0.07, 0.07, bn, edge(STEEL, STEEL_L), rad(a), e=6, n=8, mat=STEELM)
    box(b, FP(2.44, k, -0.39, 0.66), FP(2.44, k, 0.39, 0.66), 0.075, 0.06, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.15)
    slab(b, FP(2.405, k, 0, 0.32), tanv(a) * 0.22, Z * 0.30, rad(a) * 0.012, bn, STEEL_D, STEELM)       # door leaf
    slab(b, FP(2.42, k, 0, 0.32), tanv(a) * 0.01, Z * 0.28, rad(a) * 0.006, bn, BLACK, STEELM)          # its seam
    slab(b, FP(2.425, k, 0.10, 0.36), tanv(a) * 0.022, Z * 0.045, rad(a) * 0.008, 'dlight', BLACK, GLOWM)
    # the firing slit on the roof
    n = (rad(a) * 0.236 + Z * 0.972).normalized()
    sl = (rad(a) * -0.972 + Z * 0.236).normalized()
    c = FP(2.06, k, 0, 1.035)
    box(b, c - tanv(a) * 0.25 + n * 0.02, c + tanv(a) * 0.25 + n * 0.02, 0.085, 0.045, bn, edge(STEEL, STEEL_L), n, e=7, n=12, mat=STEELM, bev=0.2)
    slab(b, c + n * 0.066, tanv(a) * 0.17, sl * 0.032, n * 0.004, bn, BLACK, STEELM)

def strap_face(b, k):
    """A diagonal face in front: two yellow plates, a navy strap over a yellow block and a grey foot, navy knobs."""
    bn, a, nrm, m = 'wall%d' % k, FA(k), LN(k), MS(k)
    for s in (-1, 1):
        plate(b, LP(k, s * 0.47, 0.58, 0.02), LP(k, s * 0.40, 1.08, 0.02), 0.22, 0.03, nrm, bn, edge(YEL, YEL_D, 0.85))
        # the notches that make the plates I-shaped
        slab(b, LP(k, s * 0.44, 0.83, 0.052), tanv(a) * 0.05, nrm.cross(tanv(a)) * 0.10, nrm * 0.004, bn, STEEL_D, STEELM)
        box(b, FP(2.24, k, s * 0.60, 0.20), FP(2.19, k, s * 0.60, 0.50), 0.13, 0.08, bn, edge(NAVY, NAVY_L), rad(a), e=4, n=12, bev=0.35)
        bolt(b, FP(2.30, k, s * 0.60, 0.35), rad(a), bn)
    box(b, LP(k, 0, 0.47, 0.05), LP(k, 0, 1.19, 0.05), 0.20, 0.065, bn, edge(NAVY, NAVY_L), nrm, e=7, n=12, k=3, bev=0.15)
    for z in (0.56, 0.84, 1.10):
        for s in (-1, 1):
            bolt(b, LP(k, s * 0.14, z, 0.115), nrm, bn)
    box(b, FP(2.25, k, 0, 0.26), FP(2.21, k, 0, 0.58), 0.13, 0.08, bn, edge(YEL, YEL_D), rad(a), e=7, n=12, bev=0.15)
    for s in (-1, 1):
        bolt(b, FP(2.31, k, s * 0.08, 0.50), rad(a), bn)
    box(b, FP(2.36, k, 0, 0.0), FP(2.36, k, 0, 0.30), 0.17, 0.11, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.15)
    for s in (-1, 1):
        bolt(b, FP(2.47, k, s * 0.11, 0.22), rad(a), bn, mat=STEELM)

def navy_face(b, k):
    """A diagonal face at the back: a wide and a narrow navy armour plate, a yellow tab, a navy knob, a grey foot."""
    bn, a, nrm, m = 'wall%d' % k, FA(k), LN(k), MS(k)
    plate(b, LP(k, -0.26 * m, 0.56, 0.03), LP(k, -0.20 * m, 1.10, 0.03), 0.40, 0.045, nrm, bn, edge(NAVY, NAVY_L, 0.85))
    plate(b, LP(k, 0.50 * m, 0.62, 0.02), LP(k, 0.44 * m, 1.00, 0.02), 0.19, 0.03, nrm, bn, edge(YEL, YEL_D, 0.85))
    box(b, LP(k, 0.50 * m, 0.70, 0.05), LP(k, 0.48 * m, 0.90, 0.05), 0.10, 0.045, bn, edge(NAVY, NAVY_L), nrm, e=4, n=12, bev=0.35)
    box(b, FP(2.25, k, -0.30 * m, 0.22), FP(2.20, k, -0.30 * m, 0.52), 0.30, 0.07, bn, edge(NAVY, NAVY_L), rad(a), e=7, n=12, bev=0.15)
    box(b, FP(2.26, k, 0.42 * m, 0.24), FP(2.22, k, 0.42 * m, 0.50), 0.11, 0.07, bn, edge(YEL, YEL_D), rad(a), e=7, n=12, bev=0.15)
    box(b, FP(2.34, k, 0.05 * m, 0.0), FP(2.34, k, 0.05 * m, 0.24), 0.13, 0.10, bn, edge(STEEL, STEEL_L), rad(a), e=7, n=12, mat=STEELM, bev=0.15)

def lower(b):
    prof = LOW + [(LOW_IN, LOW[3][1]), (LOW_IN, LOW[0][1])]
    for k in range(8):
        facet(b, prof, k, 'wall%d' % k, wall_col(k))
        if k % 2 == 0:
            bunker(b, k)
        elif k in (1, 7):
            strap_face(b, k)
        else:
            navy_face(b, k)

def ribs(b):
    """Eight chunky grey buttresses over the corners: a hazard-striped foot, an angular knee, a slab up the slope
    and a clamp onto the rim."""
    for j in range(8):
        c, bn = CA(j), 'rib%d' % j
        O, R, T = V((0, 0, 0)), rad(c), tanv(c)
        prism(b, [(2.26, 0.0), (2.62, 0.0), (2.62, 0.40), (2.50, 0.44), (2.26, 0.40)], O, R, Z, T, -0.185, 0.185, bn, YEL, STEELM, YEL_D)
        for i in range(2):   # hazard stripes on the foot
            slab(b, P(2.622, c, 0.12 + 0.17 * i), T * 0.185, (Z + T * 0.6).normalized() * 0.035, R * 0.004, bn, BLACK, STEELM)
        prism(b, [(2.26, 0.38), (2.62, 0.38), (2.63, 0.52), (2.56, 0.66), (2.28, 0.60)], O, R, Z, T, -0.19, 0.19, bn, STEEL, STEELM, STEEL_L)
        prism(b, [(2.60, 0.62), (1.93, 1.27), (1.74, 1.14), (2.30, 0.56)], O, R, Z, T, -0.17, 0.17, bn, STEEL, STEELM, STEEL_L)
        prism(b, [(2.00, 1.20), (1.90, 1.31), (1.50, 1.31), (1.46, 1.24), (1.50, 1.12), (1.80, 1.10)], O, R, Z, T, -0.19, 0.19, bn, STEEL_D, STEELM, STEEL)
        n = (R * 0.70 + Z * 0.72).normalized()
        d = (R * -0.72 + Z * 0.70).normalized()
        q = P(2.50, c, 0.72)
        box(b, q + d * 0.20 + n * 0.02, q + d * 0.50 + n * 0.02, 0.05, 0.035, bn, edge(STEEL_L, STEEL), n, e=6, n=8, mat=STEELM)
        for t in (0.08, 0.66):
            for sx in (-1, 1):
                bolt(b, q + d * t + n * 0.012 + T * 0.11 * sx, n, bn, 0.028, STEEL_L, STEELM)
        for sx in (-1, 1):
            bolt(b, P(1.68, c, 1.31) + T * 0.11 * sx, Z, bn, 0.028, STEEL_L, STEELM)

def neck(b):
    """The recessed neck with its cyan light band behind grey clamp struts."""
    ap, top = NECK
    lathe(b, [(0.012, 0.18), (ap, 0.18), (ap, top), (0.012, top)], 'neck', lambda t, th, co: mix(SOOT, STEEL_D, ss(0.3, 1.3, co.z)),
          n=16, a0=pi / 8, sides=8, mat=STEELM)
    lathe(b, [(ap - 0.02, 1.17), (ap + 0.09, 1.17), (ap + 0.09, 1.215), (ap - 0.02, 1.215)], 'neck', edge(STEEL, STEEL_L), n=16, a0=pi / 8, sides=8, mat=STEELM)
    for k in range(8):
        a = FA(k)
        for i, lat in enumerate((-0.33, -0.11, 0.11, 0.33)):
            mat = (GLOWD, GLOWM, HOT, GLOWM, GLOWD)[(i + 2 * k) % 5]
            slab(b, FP(ap + 0.004, k, lat, 1.315), tanv(a) * 0.10, Z * (0.075 if i % 2 else 0.06), rad(a) * 0.006, 'nglow', BLACK, mat)
        for lat in (-0.22, 0.0, 0.22):
            slab(b, FP(ap + 0.03, k, lat, 1.33), tanv(a) * 0.028, Z * 0.115, rad(a) * 0.03, 'neck', STEEL, STEELM)
        slab(b, FP(ap + 0.035, k, 0, 1.255), tanv(a) * 0.37, Z * 0.022, rad(a) * 0.035, 'neck', STEEL_D, STEELM)

# ------------------------------------------------------------------ model: upper tier
def upper_col(k):
    def f(t, u, co):
        if co.z > 2.25:
            return STEEL_D
        if co.z < 1.67:      # the skirt band: hazard stripes on the yellow faces
            if k % 2:
                return YEL if int((u + 1) * 7 + co.z * 3) % 2 else BLACK
            return mix(STEEL_D, STEEL, 0.5)
        if k % 2:
            return mix(YEL_D, YEL, ss(1.66, 1.95, co.z)) if abs(u) < 0.86 else STEEL
        return mix(NAVY_D, NAVY, ss(1.7, 2.3, co.z))
    return f

def small_turret(b, bn):
    """A secondary turret on a flank lamp box: yellow ring, grey dome with a visor, two thin barrels."""
    cyl(b, ST - Z * 0.02, ST + Z * 0.15, 0.31, bn, edge(YEL, YEL_D, 0.9), X, n=16, bev=0.08)
    hs = [0.13, 0.17, 0.26, 0.34, 0.385]
    b.tube([ST + Z * h for h in hs], [0.26, 0.265, 0.25, 0.17, 0.05], bn, lambda t, th, co: mix(STEEL_D, STEEL_L, ss(2.35, 2.6, co.z)),
           n=14, up=X, mat=STEELM, capk=0.1)
    d = V((0.42, 0.90, 0.10)).normalized()
    sd = d.cross(Z).normalized()
    c = ST + Z * 0.27
    box(b, c + d * 0.10, c + d * 0.30, 0.10, 0.06, bn, STEEL_D, Z, e=6, n=8, mat=STEELM)
    for sx in (-1, 1):
        q = c + sd * 0.05 * sx + Z * 0.01
        b.tube([q + d * 0.26, q + d * 0.60], [0.022, 0.018], bn, GUN, n=6, mat=STEELM, capk=0.2)
        cyl(b, q + d * 0.56, q + d * 0.62, 0.028, bn, STEEL_D, Z, n=6, mat=STEELM)
    for i in range(3):       # dark visor slots round the dome's flank
        a = atan2(d.y, d.x) + (i - 1) * 0.9 + pi
        slab(b, ST + rad(a) * 0.262 + Z * 0.21, tanv(a) * 0.06, Z * 0.022, rad(a) * 0.006, bn, BLACK, STEELM)

def upper(b):
    prof = UPP + [(0.86, UPP[-1][1]), (0.86, UPP[0][1])]
    lathe(b, [(0.012, 1.42), (0.88, 1.42), (0.88, DECK - 0.04), (0.94, DECK - 0.04), (0.94, DECK), (0.012, DECK)], 'upper',
          lambda t, th, co: mix(NAVY_D, NAVY, ss(0.5, 1.0, hypot(co.x, co.y))) if co.z > 2.0 else SOOT, n=16, a0=pi / 8, sides=8)
    for k in range(8):
        bn, a = 'up%d' % k, FA(k)
        facet(b, prof, k, bn, upper_col(k))
        if k % 2:            # yellow face: an arched lamp, bolts in the corners
            n = UN(k)
            c = UPt(k, 0, 1.96)
            cyl(b, c - n * 0.04, c + n * 0.075, 0.14, bn, edge(STEEL, STEEL_L, 0.9), tanv(a), n=14, mat=STEELM, bev=0.2)
            box(b, UPt(k, 0, 1.76, 0.02), UPt(k, 0, 1.96, 0.02), 0.14, 0.055, bn, edge(STEEL, STEEL_L), n, e=7, n=12, mat=STEELM, bev=0.1)
            b.blob(c + n * 0.08, tanv(a) * 0.09, 0.09, 0.035, 'lens', BLACK, up=n, n=12, k=6, mat=GLOWM)
            b.blob(c + n * 0.10, tanv(a) * 0.04, 0.04, 0.02, 'lens', BLACK, up=n, n=8, k=4, mat=HOT)
            for lat, z in ((-0.40, 1.74), (0.40, 1.74), (-0.31, 2.17), (0.31, 2.17)):
                bolt(b, UPt(k, lat, z, 0.004), n, bn, 0.028)
            for s in (-1, 1):
                bolt(b, FP(1.365, k, s * 0.45, 1.53), rad(a), bn, 0.026)
        else:                # navy face: a lamp box with a big round lens, grey struts beside it
            box(b, FP(0.86, k, 0, 1.84), FP(1.47, k, 0, 1.84), 0.28, 0.35, bn, edge(NAVY, NAVY_L, 0.8), Z, e=7, n=16, k=3, bev=0.10)
            p = FP(1.47, k, 0, 1.83)
            cyl(b, p - rad(a) * 0.03, p + rad(a) * 0.035, 0.20, bn, edge(STEEL, STEEL_L, 0.9), Z, n=16, mat=STEELM, bev=0.2)
            b.blob(p + rad(a) * 0.04, tanv(a) * 0.145, 0.145, 0.045, 'lens', BLACK, up=rad(a), n=14, k=6, mat=GLOWD)
            b.blob(p + rad(a) * 0.065, tanv(a) * 0.10, 0.10, 0.03, 'lens', BLACK, up=rad(a), n=12, k=5, mat=GLOWM)
            b.blob(p + rad(a) * 0.085 + Z * 0.02, tanv(a) * 0.045, 0.045, 0.018, 'lens', BLACK, up=rad(a), n=8, k=4, mat=HOT)
            for s in (-1, 1):
                for z in (1.58, 2.10):
                    bolt(b, FP(1.475, k, s * 0.21, z), rad(a), bn, 0.026, NAVY_L)
                box(b, UPt(k, s * 0.38, 1.68, 0.02), UPt(k, s * 0.35, 2.22, 0.02), 0.05, 0.05, bn, edge(STEEL, STEEL_L), UN(k), e=6, n=8, mat=STEELM)
    for s, bn in ((1, 'st_l'), (-1, 'st_r')):
        b.side = s
        small_turret(b, bn)
    b.side = 1
    # antenna cluster on the rim at the rear right
    a = 225 * D
    box(b, ANT - rad(a) * 0.20 - Z * 0.02, ANT + rad(a) * 0.18 - Z * 0.02, 0.17, 0.06, 'ant', edge(YEL, YEL_D), Z, e=7, n=12, bev=0.2)
    for dx, dy, h, r in ((-0.06, -0.07, 0.62, 0.022), (0.07, 0.0, 0.84, 0.020), (-0.05, 0.08, 0.50, 0.024)):
        q = ANT + rad(a) * dx + tanv(a) * dy
        cyl(b, q + Z * 0.06, q + Z * 0.16, r * 1.9, 'ant', STEEL_D, X, n=8, mat=STEELM)
        b.tube([q + Z * 0.14, q + Z * h], [r, r * 0.6], 'ant', STEEL, n=6, mat=STEELM, capk=0.3)

# ------------------------------------------------------------------ model: turret
def barrel(b, sfx):
    """One cannon on the +Y side (the caller mirrors it): breech, coil section, slit section, muzzle brake."""
    bn, gl = 'barrel' + sfx, 'bglow' + sfx
    def A(x): return G(x, BY, 0)
    cyl(b, A(0.44), A(0.66), 0.215, bn, edge(STEEL_D, STEEL, 0.9), GU, n=14, mat=STEELM, bev=0.15)
    # the coils: a glowing core inside a ribbed sleeve; the glow shows between the ribs
    b.tube([A(0.64), A(1.24)], [0.158, 0.158], gl, BLACK, n=12, up=GU, k=13,
           mat=lambda t, th: (GLOWM, HOT, GLOWM, GLOWD)[int(t * 12) % 4], caps=(False, False))
    xs, rs = [], []
    for i in range(7):
        x0 = 0.66 + i * 0.09
        xs += [x0, x0 + 0.004, x0 + 0.05, x0 + 0.054]
        rs += [0.115, 0.182, 0.182, 0.115]
    b.tube([A(x) for x in xs], rs, bn, lambda t, th, co: mix(GUN, STEEL, ss(0.13, 0.182, (co - A(0)).cross(GD).length)), n=12, up=GU,
           mat=STEELM, caps=(False, False))
    cyl(b, A(1.22), A(1.40), 0.205, bn, edge(STEEL_D, STEEL, 0.9), GU, n=14, mat=STEELM, bev=0.15)
    b.tube([A(1.38), A(2.0)], [0.148, 0.142], bn, GUN, n=12, up=GU, mat=STEELM, caps=(False, False))
    cyl(b, A(1.66), A(1.71), 0.168, bn, STEEL_D, GU, n=12, mat=STEELM)
    # glowing slits along the top and the outer flank of the slit section
    for ang in (62 * D, -8 * D):
        dr = Y * cos(ang) + GU * sin(ang)
        tg = GD.cross(dr)
        for x0, x1, mat in ((1.43, 1.50, GLOWD), (1.50, 1.60, GLOWM), (1.60, 1.645, HOT), (1.725, 1.80, HOT), (1.80, 1.90, GLOWM), (1.90, 1.96, GLOWD)):
            slab(b, A((x0 + x1) / 2) + dr * 0.141, GD * (x1 - x0) / 2, tg * 0.032, dr * 0.008, gl, BLACK, mat)
    # muzzle brake with dark slots and the bore
    cyl(b, A(1.98), A(MUZZLE), 0.235, bn, edge(GUN, STEEL, 0.92), GU, n=16, mat=STEELM, bev=0.18, rings=0)
    cyl(b, A(1.96), A(2.03), 0.25, bn, STEEL_D, GU, n=16, mat=STEELM)
    for ang in (90 * D, 0, 180 * D, 45 * D, 135 * D):
        dr = Y * cos(ang) + GU * sin(ang)
        tg = GD.cross(dr)
        for i in range(3):
            slab(b, A(2.11 + 0.085 * i) + dr * 0.232, GD * 0.026, tg * 0.052, dr * 0.006, bn, BLACK, STEELM)
    cyl(b, A(MUZZLE - 0.06), A(MUZZLE + 0.004), 0.15, bn, BLACK, GU, n=12, mat=STEELM, bev=0.05)

def turret(b):
    # plinth and turntable
    lathe(b, [(0.012, 2.24), (0.90, 2.24), (0.90, RING_Z - 0.05), (0.84, RING_Z), (0.012, RING_Z)], 'ring',
          lambda t, th, co: mix(STEEL_D, STEEL, ss(2.3, 2.42, co.z)), n=16, a0=pi / 8, sides=8, mat=STEELM)
    for j in range(8):
        bolt(b, P(0.90, CA(j), RING_Z - 0.01), Z, 'ring', 0.03, STEEL_L, STEELM)
    cyl(b, (0, 0, RING_Z - 0.04), (0, 0, RING_Z + 0.10), 0.76, 'turret', edge(STEEL_D, STEEL, 0.9), X, n=28, mat=STEELM, bev=0.04)
    tz = RING_Z + 0.09
    # the housing between the cheeks
    prism(b, [(-0.62, tz), (0.62, tz), (0.74, tz + 0.22), (0.46, tz + 0.50), (-0.50, tz + 0.50), (-0.70, tz + 0.25)], (0, 0, 0), X, Z, Y,
          -0.54, 0.54, 'turret', STEEL_D, STEELM, STEEL)
    for s in (1, -1):
        b.side = s
        # yellow trunnion cheek: a chunky angular shield leaning forward, with a round hub
        prism(b, [(-0.58, tz), (0.66, tz), (0.92, tz + 0.20), (0.80, tz + 0.52), (0.42, tz + 0.74), (-0.22, tz + 0.74), (-0.66, tz + 0.40)],
              (0, 0, 0), X, Z, Y, 0.54, 0.70, 'turret', YEL, PLATE, YEL_L)
        prism(b, [(0.30, tz + 0.02), (0.80, tz + 0.02), (0.98, tz + 0.16), (0.86, tz + 0.38), (0.40, tz + 0.40)],
              (0, 0, 0), X, Z, Y, 0.70, 0.76, 'turret', YEL_D, PLATE, YEL)
        hub = V((TRUN.x, 0.70, TRUN.z))
        cyl(b, hub, hub + Y * 0.09, 0.22, 'turret', edge(STEEL, STEEL_L, 0.9), Z, n=16, mat=STEELM, bev=0.15)
        cyl(b, hub + Y * 0.08, hub + Y * 0.12, 0.12, 'turret', STEEL_D, Z, n=12, mat=STEELM)
        slab(b, hub + Y * 0.122, (X + Z * 0.5).normalized() * 0.09, (Z - X * 0.5).normalized() * 0.018, Y * 0.004, 'turret', BLACK, STEELM)
        for x, z in ((-0.42, tz + 0.10), (0.62, tz + 0.10), (0.66, tz + 0.52), (-0.16, tz + 0.64), (-0.50, tz + 0.40)):
            bolt(b, (x, 0.70, z), Y, 'turret', 0.03, YEL_L)
        # navy breech block at the rear, yellow armour over the middle, grey breech in front
        prism(b, [(-1.16, -0.02), (-1.02, -0.26), (-0.50, -0.30), (-0.40, 0.20), (-0.56, 0.37), (-0.98, 0.37), (-1.14, 0.22)],
              TRUN, GD, GU, Y, 0.05, 0.59, 'gun', NAVY, PLATE, NAVY_L)
        prism(b, [(-0.46, -0.18), (0.10, -0.14), (0.20, 0.16), (0.06, 0.33), (-0.34, 0.41), (-0.48, 0.30)],
              TRUN, GD, GU, Y, 0.08, 0.55, 'gun', YEL, PLATE, YEL_L)
        box(b, G(0.06, BY, 0.02), G(0.50, BY, 0.02), 0.24, 0.24, 'gun', edge(STEEL_D, STEEL), GU, e=6, n=16, mat=STEELM, bev=0.15)
        box(b, G(0.20, BY, 0.26), G(0.46, BY, 0.26), 0.12, 0.05, 'gun', edge(NAVY, NAVY_L), GU, e=6, n=12, bev=0.2)
        slab(b, G(0.40, BY, 0.315), GD * 0.04, Y * 0.05, GU * 0.008, 'glamp', BLACK, GLOWM)
        slab(b, G(0.40, BY, 0.325), GD * 0.022, Y * 0.028, GU * 0.006, 'glamp', BLACK, HOT)
        for x, u in ((-1.04, 0.30), (-0.62, 0.30), (-0.30, 0.34), (0.0, 0.26)):
            for y in (0.14, 0.50):
                if x < -0.5 or y > 0.2:
                    bolt(b, G(x, y, u + (0.07 if x < -0.5 else 0.03 if x < -0.1 else 0.0)), GU, 'gun', 0.03, NAVY_L if x < -0.5 else YEL_L)
        for x, u in ((-1.02, 0.18), (-1.0, -0.14), (-0.54, -0.18), (-0.50, 0.18)):
            bolt(b, G(x, 0.59, u), Y, 'gun', 0.03, NAVY_L)
        barrel(b, '_l' if s > 0 else '_r')
    b.side = 1
    # the spine between the two guns
    box(b, G(-0.70, 0, 0.05), G(0.46, 0, 0.05), 0.10, 0.22, 'gun', STEEL_D, GU, e=6, n=8, mat=STEELM)

def build(b):
    base(b)
    lower(b)
    ribs(b)
    neck(b)
    upper(b)
    turret(b)

# ------------------------------------------------------------------ clips
WALLS = ['wall%d' % k for k in range(8)]
UPS = ['up%d' % k for k in range(8)]
RIBS = ['rib%d' % k for k in range(8)]
MOVED = UPS + ['turret', 'gun', 'st_l', 'st_r']
SCALED = WALLS + UPS + RIBS + ['neck', 'nglow', 'dlight', 'upper', 'lens', 'ant', 'st_l', 'st_r', 'ring', 'turret', 'gun', 'glamp',
                               'barrel_l', 'barrel_r', 'bglow_l', 'bglow_r']
GONE = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def uni(s): return (s, s, s)

IDLE = 48

def idle(f):
    """The turret scans left and right once per loop while the guns nod a little; the secondary turrets sweep
    against it; the light band and the coils breathe."""
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    yaw = Rz(14 * D * sin(w))
    fk['turret'] = (yaw,)
    fk['gun'] = (yaw @ Ry(-1.5 * D * (1 - cos(w))) @ yaw.inverted(),)
    fk['st_l'] = (Rz(22 * D * sin(w + 1.2)),)
    fk['st_r'] = (Rz(-22 * D * sin(w + 2.6)),)
    sc['nglow'] = (1.0, 1 + 0.10 * sin(2 * w), 1.0)
    for sfx, ph in (('_l', 0.0), ('_r', pi)):
        s = 1 + 0.035 * sin(3 * w + ph)
        sc['bglow' + sfx] = (s, 1.0, s)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """A scale that grows from lo, overshoots a little and settles on 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    """Kerb first; the lower walls and the neck rise, the buttresses clamp on; the upper tier's faces come up out
    of the lower tier; plinth, turret and guns follow, the barrels run out, and last the lights come on."""
    fk, sc = rest()
    for i, k in enumerate((0, 4, 2, 6, 1, 7, 3, 5)):
        sc['wall%d' % k] = (1.0, grow(f, 1 + i, 8), 1.0)
    sc['neck'] = (1.0, curve([(2, 0.03, 's'), (15, 1.0, 's')], f), 1.0)
    for j in range(8):
        t = 12 + 1.1 * j
        sc['rib%d' % j] = (1.0, grow(f, t, 7), 1.0) if f > t else GONE
    sc['upper'] = (1.0, curve([(20, 0.05, 's'), (36, 1.0, 's')], f), 1.0) if f > 19 else GONE   # waits inside the neck
    for i, k in enumerate((1, 7, 3, 5, 0, 4, 2, 6)):
        t = 24 + 1.8 * i
        sc['up%d' % k] = GONE if f < 22 else uni(1.0)
        fk['up%d' % k] = (I4, (0, 0, curve([(t, -1.10, 's'), (t + 7, 0.02, 'o'), (t + 9, 0.0, 's')], f)))
    sc['ant'] = (1.0, grow(f, 40, 6), 1.0) if f > 40 else GONE
    sc['st_l'] = uni(grow(f, 45, 6)) if f > 45 else GONE
    sc['st_r'] = uni(grow(f, 47, 6)) if f > 47 else GONE
    sc['ring'] = uni(grow(f, 38, 6)) if f > 38 else GONE
    wide = curve([(43, 0.02, 's'), (48, 1.0, 'o')], f)
    sc['turret'] = (wide, curve([(44, 0.03, 's'), (51, 1.05, 'o'), (53, 1.0, 's')], f), wide)
    sc['gun'] = uni(grow(f, 50, 6))
    fk['gun'] = (Ry(14 * D * curve([(54, 1.0, 's'), (65, -0.1, 'i'), (68, 0.0, 's')], f)),)     # guns come out depressed, then lift
    for sfx, t in (('_l', 55), ('_r', 57)):
        sc['barrel' + sfx] = (1.0, curve([(t, 0.06, 's'), (t + 7, 1.03, 'o'), (t + 9, 1.0, 's')], f), 1.0)
        g = curve([(t + 9, 0.70, 's'), (t + 12, 1.06, 'o'), (t + 14, 1.0, 's')], f)
        sc['bglow' + sfx] = (g, 1.0, g)
    n = curve([(58, 0.90, 's'), (62, 1.0, 'o')], f)
    sc['nglow'] = (n, 1.0, n)
    sc['dlight'] = uni(grow(f, 60, 4)) if f > 60 else GONE
    sc['lens'] = uni(grow(f, 63, 5)) if f > 63 else GONE
    sc['glamp'] = uni(grow(f, 67, 4)) if f > 67 else GONE
    return fk, planted, sc

UNIT = dict(
    slug='planetary_bulwark_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/planetary_bulwark_dome_idle.png',
    describe='a heavily fortified two-tier octagonal command fortress of a machine faction with a twin-barrelled cannon turret on top: a hazard-striped steel kerb, a wide sloped lower tier of yellow and navy blue armour plates between eight chunky grey corner buttresses with hazard-striped feet, yellow door bunkers with grey door frames and firing slits on four sides, navy straps and knobs, a recessed neck with a glowing cyan light band behind grey clamps, a smaller upper tier with yellow faces carrying arched cyan lamps and navy boxes carrying big round cyan lenses, two small grey dome turrets on yellow rings on the flanks, three antenna rods, and on a grey octagonal plinth a turret with yellow trunnion cheeks, navy blue breech blocks and two long thick gunmetal cannon barrels with glowing cyan coils and slotted muzzle brakes',
    paint_style='heavy worn riveted armour plating in yellow, navy blue and gunmetal grey, black-and-yellow hazard stripes at plate edges and feet, scratches, chipped paint and rust streaks, dark slots, glowing cyan lenses, coils and light band.',
    paint_notes={'top': 'The two long cannon barrels point to the right; keep them straight, parallel and exactly where the render shows them.',
                 'back': 'The round cyan lens here is the only one on this side; paint no cannon muzzles.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
