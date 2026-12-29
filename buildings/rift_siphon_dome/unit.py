"""Rift Siphon Dome (Cosmic Enclave gas extractor, footprint 3 x 3 cells = 3 x 3 m): an open ring of silver plates
over a dark ribbed wall, a toothed collar around a pit in which a violet phase rift turns, two tall silver arcs
that rise from crystal-set piers on the flanks and bend in over the pit, and an arched spire at the back. Violet
crystals sit in silver bezels on the buttresses, piers, arcs and spire. The front (the keystone buttress with the
diamond crystal) faces +X.
Run: ../../kit/unit.sh buildings/rift_siphon_dome stills clip=Idle clip=Construct

The building is mirror-symmetric about the XZ plane (the side paint view is mirrored onto both flanks). Around the
ring, by angle from +X: 0 the keystone buttress, +-33 a sweeping strut, +-65 a foot pier that carries an arc,
+-110 a side pier, +-156 a shoulder, 180 the spire.

Glow materials are constant, so the clips work with bones alone: the rift is two discs with a three-armed spiral in
vertex colours that turn a third and two thirds of a turn per loop, the wisps sway on two-bone chains, and in
Construct crystals and glowing lines grow out of the dark parts that carry them."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import radians, log

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.70, 0.70, 0.73); SILVER_L = L(0.86, 0.86, 0.87); SILVER_D = L(0.52, 0.52, 0.56)
GUN = L(0.30, 0.30, 0.35); GUN_D = L(0.19, 0.19, 0.24); GUN_L = L(0.40, 0.40, 0.46)
VIOLET_D = L(0.30, 0.22, 0.44); VIOLET_P = L(0.42, 0.30, 0.60)            # the dark violet panels
CR_DEEP = L(0.36, 0.13, 0.62); CR_MID = L(0.58, 0.30, 0.88); CR_LIGHT = L(0.80, 0.60, 0.98)
RF_DEEP = L(0.30, 0.10, 0.55); RF_MID = L(0.66, 0.32, 0.92); RF_BRIGHT = L(0.88, 0.64, 0.99); RF_CORE = L(0.96, 0.86, 1.0)
PLATE, STEELM, GLOWM, RIFT, CRYSTAL, PIT = range(6)
MATS = [
    dict(name='Plate', rough=0.45, coat=0.15, metallic=0.5),
    dict(name='Steel', rough=0.5, coat=0.1, metallic=0.6),
    dict(name='Glow', color=L(0.72, 0.40, 0.96), emit=0.9, rough=0.3),          # the thin violet lines
    dict(name='Rift', emit=0.95, rough=0.4, paint=False),                       # the rift and its wisps: tones from vertex colours
    dict(name='Crystal', emit=0.42, rough=0.12, coat=1.0, paint=False),         # faceted crystals: tones from vertex colours
    dict(name='Pit', rough=0.6, metallic=0.3, paint=False),                     # the dark pit under the rift
]
X = V((1, 0, 0)); Y = V((0, 1, 0))

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
A_STRUT, A_ARC, A_SIDE, A_SHO = radians(32), radians(65), radians(108), radians(152)
SIDES = (('L', 1), ('R', -1))
ARC_RZ = [(1.27, 0.36), (1.33, 0.70), (1.31, 1.03), (1.19, 1.34), (0.98, 1.57), (0.73, 1.71), (0.47, 1.75)]
ARC_CUTS = (0, 4, 8, 12)
XS = 0.90                         # the spire stands at x = -XS
PIT_R, RIFT_Z = 0.48, 0.45
WISPS = [(0.09, 0.4, 0.62, 1.0), (0.16, 2.6, 0.42, -1.0), (0.14, 4.5, 0.50, 1.0)]   # radius, angle, height, curl
# buttress blocks: (r, z) path in the vertical plane and (across, radial) half-sizes
KEY_RZ = [(1.40, 0.01), (1.40, 0.38), (1.25, 0.62), (1.07, 0.85)]
KEY_R = [(0.15, 0.10), (0.185, 0.10), (0.17, 0.09), (0.10, 0.07)]
FOOT_RZ = [(1.37, 0.01), (1.37, 0.36), (1.30, 0.56), (1.22, 0.70)]
FOOT_R = [(0.21, 0.13), (0.21, 0.13), (0.18, 0.11), (0.14, 0.09)]
SIDE_RZ = [(1.38, 0.01), (1.38, 0.40), (1.31, 0.62), (1.17, 0.82)]
SIDE_R = [(0.16, 0.115), (0.16, 0.115), (0.14, 0.095), (0.09, 0.065)]
SHO_RZ = [(1.38, 0.01), (1.36, 0.40), (1.20, 0.66), (1.00, 0.90)]
SHO_R = [(0.14, 0.10), (0.14, 0.10), (0.12, 0.09), (0.085, 0.065)]

def arc_path(a):
    """Centre line of the arc at angle a: 13 points, their outward normals, and the half-widths (across, thick)."""
    rz = cr([V((r, z)) for r, z in ARC_RZ], 13)
    pts, nrm, rr = [], [], []
    for i, p in enumerate(rz):
        d = (rz[min(i + 1, 12)] - rz[max(i - 1, 0)]).normalized()
        pts.append(P(p.x, a, p.y))
        nrm.append(rad(a) * d.y - Z * d.x)
        rr.append((0.16 - 0.04 * i / 12, 0.072 - 0.024 * i / 12))
    return pts, nrm, rr

def on_face(a, rz, radii, i, f, lift=0.0):
    """Point on the outer face of a buttress block between path points i and i + 1 at fraction f, the face's
    normal there, and the direction up the face."""
    (r0, z0), (r1, z1) = rz[i], rz[i + 1]
    d = V((r1 - r0, z1 - z0)).normalized()
    n = rad(a) * d.y - Z * d.x
    th = radii[i][1] + (radii[i + 1][1] - radii[i][1]) * f
    return P(r0 + (r1 - r0) * f, a, z0 + (z1 - z0) * f) + n * (th + lift), n, rad(a) * d.x + Z * d.y

# the crystals: name -> (centre, normal, up, half-width, half-height, outline, bone of the bezel)
GEMSPEC = {'g_fb': (*on_face(0.0, KEY_RZ, KEY_R, 1, 0.52, 0.004), 0.088, 0.16, 'diamond', 'fb'),
           'g_spire': (V((-XS + 0.105, 0, 1.33)), X, Z, 0.066, 0.10, 'hex', 'spire')}
for sn, s in SIDES:
    pts, nrm, rr = arc_path(s * A_ARC)
    GEMSPEC['g_pier' + sn] = (*on_face(s * A_ARC, FOOT_RZ, FOOT_R, 0, 0.56, 0.002), 0.066, 0.115, 'pent', 'pier' + sn)
    GEMSPEC['g_side' + sn] = (*on_face(s * A_SIDE, SIDE_RZ, SIDE_R, 1, 0.25, 0.002), 0.05, 0.09, 'diamond', 'side' + sn)
    GEMSPEC['g_big' + sn] = (pts[3] + nrm[3] * 0.102, nrm[3], pts[4] - pts[2], 0.10, 0.215, 'diamond', 'pier' + sn)
    GEMSPEC['g_mid' + sn] = (pts[8] + nrm[8] * (rr[8][1] + 0.004), nrm[8], pts[9] - pts[7], 0.06, 0.10, 'diamond', 'arc%s1' % sn)
    GEMSPEC['g_tip' + sn] = (pts[11] - nrm[11] * (rr[11][1] + 0.016), -nrm[11], pts[12] - pts[10], 0.055, 0.085, 'hex', 'arc%s2' % sn)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('band', (0, 0, 0.08), (0, 0, 0.28), 'root')
bone('deck', (0, 0, 0.10), (0, 0, 0.30), 'root')
bone('collar', (0, 0, 0.10), (0, 0, 0.30), 'root')
bone('trim0', (0, 0, 0.40), (0, 0, 0.50), 'band')
bone('trim1', (0, 0, 0.62), (0, 0, 0.72), 'deck')
bone('fb', (1.30, 0, 0.15), (1.30, 0, 0.35), 'root')
for sn, s in SIDES:
    for nm, a in (('strut', A_STRUT), ('pier', A_ARC), ('side', A_SIDE), ('sho', A_SHO)):
        bone(nm + sn, P(1.30, s * a, 0.15), P(1.30, s * a, 0.35), 'root')
    pts, nrm, rr = arc_path(s * A_ARC)
    for j, (c0, c1) in enumerate(zip(ARC_CUTS, ARC_CUTS[1:])):
        bone('arc%s%d' % (sn, j), pts[c0], pts[c1], ('arc%s%d' % (sn, j - 1)) if j else 'pier' + sn)
        m = (c0 + c1) // 2
        bone('ag%s%d' % (sn, j), pts[m], pts[m] - nrm[m] * 0.1, 'arc%s%d' % (sn, j))
bone('spire', (-XS, 0, 0.20), (-XS, 0, 0.40), 'root')
for g, (c, n, u, w, h, shape, carrier) in GEMSPEC.items():
    bone(g, c - V(n).normalized() * 0.03, c + V(n).normalized() * 0.07, carrier)
bone('rift', (0, 0, 0.31), (0, 0, 0.41), 'root')
bone('rift2', (0, 0, 0.32), (0, 0, 0.42), 'root')
for i, (r, a, h, c) in enumerate(WISPS):
    p = P(r, a, RIFT_Z)
    bone('w%d_0' % i, p, p + Z * h * 0.5, 'root')
    bone('w%d_1' % i, p + Z * h * 0.5, p + Z * h, 'w%d_0' % i)

# ------------------------------------------------------------------ helpers
def prism(b, c, nrm, u, pts2, z0, z1, bone, color, mat=PLATE, cap=None):
    """A flat-faced prism: the outline pts2 [(across, along u), ...] in the plane through c with normal nrm, from
    z0 to z1 along nrm, capped at z1."""
    nrm = V(nrm).normalized()
    u = (V(u) - nrm * V(u).dot(nrm)).normalized()
    r = u.cross(nrm)
    at = lambda x, y, z: V(c) + r * x + u * y + nrm * z
    x0, y0 = min(p[0] for p in pts2), min(p[1] for p in pts2)
    b.charts.append([max(p[0] for p in pts2) - x0, max(p[1] for p in pts2) - y0, []])
    uv = [(x - x0, y - y0) for x, y in pts2]
    b.face([b.vert(at(x, y, z1), cap or color, bone, 0.0) for x, y in pts2], uv, mat, uv)
    b.charts[-1][2][-1].smooth = False
    per = 0.0
    n = len(pts2)
    b.charts.append([sum(hypot(pts2[i][0] - pts2[i - 1][0], pts2[i][1] - pts2[i - 1][1]) for i in range(n)), z1 - z0, []])
    for i in range(n):
        (xa, ya), (xb, yb) = pts2[i], pts2[(i + 1) % n]
        ln = hypot(xb - xa, yb - ya)
        uv = [(per, 0), (per + ln, 0), (per + ln, z1 - z0), (per, z1 - z0)]
        vs = [b.vert(at(xa, ya, z0), color, bone, 0.0), b.vert(at(xb, yb, z0), color, bone, 0.0),
              b.vert(at(xb, yb, z1), color, bone, 0.0), b.vert(at(xa, ya, z1), color, bone, 0.0)]
        b.face(vs, uv, mat, uv)
        b.charts[-1][2][-1].smooth = False
        per += ln

OUTLINES = dict(diamond=[(0, 1), (1, 0), (0, -1), (-1, 0)],
                hex=[(0, 1), (1, 0.45), (1, -0.45), (0, -1), (-1, -0.45), (-1, 0.45)],
                pent=[(0, 1), (1, 0.25), (1, -1), (-1, -1), (-1, 0.25)])

def gem(b, c, nrm, u, w, h, bone, carrier, shape='diamond', d=None):
    """A faceted crystal (w, h half-sizes; the table d above the surface) in a silver bezel. The crystal is on
    `bone`, the bezel on `carrier`. Every facet has its own tone, so the crystal never reads as one flat colour."""
    nrm = V(nrm).normalized()
    u = (V(u) - nrm * V(u).dot(nrm)).normalized()
    r = u.cross(nrm)
    d = d or min(w, h) * 0.55
    out = [(x * w, y * h) for x, y in OUTLINES[shape]]
    prism(b, V(c) - nrm * 0.03, nrm, u, [(x * 1.38, y * 1.3) for x, y in out], 0.0, 0.036, carrier, SILVER_L,
          cap=mix(GUN_D, VIOLET_D, 0.5))   # the socket under the crystal shows only during Construct
    at = lambda x, y, z: V(c) + r * x + u * y + nrm * z
    b.charts.append([2 * w, 2 * h, []])
    uvf = lambda x, y: (x + w, y + h)
    n = len(out)
    tab = [(x * 0.48, y * 0.48) for x, y in out]
    for i in range(n):
        (xa, ya), (xb, yb), (ta, tb) = out[i], out[(i + 1) % n], (tab[i], tab[(i + 1) % n])
        lit = 0.5 + 0.5 * ((xa + xb) * 0.35 / w + (ya + yb) * 0.5 / h) / 1.2 + 0.25 * (hsh(i, w * 100) - 0.5)
        lo, hi = mix(CR_DEEP, CR_MID, lit), mix(CR_DEEP, CR_MID, lit + 0.35)
        vs = [b.vert(at(xa, ya, 0.004), lo, bone, 0.0), b.vert(at(xb, yb, 0.004), lo, bone, 0.0),
              b.vert(at(*tb, d), hi, bone, 0.0), b.vert(at(*ta, d), hi, bone, 0.0)]
        b.face(vs, [uvf(xa, ya), uvf(xb, yb), uvf(*tb), uvf(*ta)], CRYSTAL, [uvf(xa, ya), uvf(xb, yb), uvf(*tb), uvf(*ta)])
        b.charts[-1][2][-1].smooth = False
    for i in range(n):   # the table: a fan of tones around a bright centre
        ta, tb = tab[i], tab[(i + 1) % n]
        col = mix(CR_MID, CR_LIGHT, 0.25 + 0.6 * hsh(i * 3 + 1, h * 100))
        vs = [b.vert(at(*ta, d), col, bone, 0.0), b.vert(at(*tb, d), col, bone, 0.0), b.vert(at(0, 0, d * 1.25), CR_LIGHT, bone, 0.0)]
        uv = [uvf(*ta), uvf(*tb), uvf(0, 0)]
        b.face(vs, uv, CRYSTAL, uv)
        b.charts[-1][2][-1].smooth = False

def disc(b, z, R, dome, bone, colf, rings, seg):
    """A glowing disc at height z, `dome` higher in the middle; colf(rho 0..1, angle) gives the tone."""
    b.charts.append([2 * R, 2 * R, []])
    uvf = lambda v: (v.co.x + R, v.co.y + R)
    rows = [[b.vert(V((0, 0, z + dome)), colf(0.0, 0.0), bone, 0.0)]]
    for i in range(1, rings + 1):
        rho = (i / rings) ** 0.8
        rows.append([b.vert(P(R * rho, 2 * pi * j / seg, z + dome * (1 - rho * rho)), colf(rho, 2 * pi * j / seg), bone, 0.0) for j in range(seg)])
    for i in range(rings):
        for j in range(seg):
            j1 = (j + 1) % seg
            vs = [rows[0][0], rows[1][j], rows[1][j1]] if i == 0 else [rows[i][j], rows[i + 1][j], rows[i + 1][j1], rows[i][j1]]
            uv = [uvf(v) for v in vs]
            b.face(vs, uv, RIFT, uv)

def rift_tone(arms, twist, core, ph):
    def f(rho, th):
        s = arms * (th + twist * log(rho + 0.12)) + ph
        v = 0.46 + 0.42 * sin(s) + 0.16 * sin(2 * s + 1.3 + 5 * rho) + 0.10 * sin(arms * th * 3 - 9 * rho)
        v = v * (0.55 + 0.45 * ss(1.0, 0.25, rho)) + 0.55 * ss(core, 0.0, rho)
        c = mix(mix(RF_DEEP, RF_MID, ss(0.08, 0.5, v)), RF_BRIGHT, ss(0.5, 0.92, v))
        return mix(c, RF_CORE, ss(0.95, 1.4, v))
    return f

def pier(b, a, bone, rz, radii, col=None):
    """A buttress block in the vertical plane at angle a through the (r, z) points, radii (across, radial)."""
    b.tube([P(r, a, z) for r, z in rz], radii, bone, col or edge(SILVER, SILVER_L, 0.8), n=12, up=rad(a), e=6, capk=0.08)

# ------------------------------------------------------------------ model
def build_base(b):
    skirt = lambda t, th, co: mix(GUN_D, GUN, 0.3 + 0.7 * hsh(round(th / (pi / 12)))) if co.z > 0.04 else GUN_D
    lathe(b, [(0.012, 0), (1.5, 0), (1.5, 0.045), (1.47, 0.075), (0.012, 0.075)], 'root', skirt, n=48, mat=STEELM)
    rib = lambda t, th: 1 + 0.02 * (sin(36 * th + pi / 4) > 0)   # the ribbed wall: 36 raised slats
    b.tube([(0, 0, 0.07), (0, 0, 0.42)], [1.395, 1.395], 'root',
           lambda t, th, co: GUN_L if hypot(co.x, co.y) > 1.405 else GUN_D, n=144, up=X, mat=STEELM, caps=(False, False), mod=rib)
    lathe(b, [(0.012, 0.2), (PIT_R + 0.02, 0.2), (PIT_R + 0.02, 0.30), (0.012, 0.30)], 'root', L(0.13, 0.08, 0.20), n=24, mat=PIT)

def build_ring(b):
    def plates(t, th, co):
        k = round(th / (pi / 9))
        return mix(SILVER_D, SILVER, 0.35 + 0.65 * hsh(k, 3)) if co.z > 0.41 else GUN
    # the band: a cone of silver plates from the top of the ribbed wall in to the rim
    lathe(b, [(1.0, 0.40), (1.44, 0.40), (1.45, 0.43), (1.13, 0.62), (1.09, 0.64), (1.0, 0.64)], 'band', plates, n=64)
    feats = [0.0, A_STRUT, A_ARC, A_SIDE, A_SHO, pi]
    for s in (1, -1):   # a raised lighter plate in every bay between two buttresses
        for k, (a0, a1) in enumerate(zip(feats, feats[1:])):
            m0, m1 = (0.20 if k == 0 else 0.17), (0.34 if k == 4 else 0.17)
            lo, hi = a0 + m0, a1 - m1
            lathe(b, [(1.25, 0.45), (1.438, 0.458), (1.158, 0.623), (1.10, 0.60)], 'band', mix(SILVER, SILVER_L, 0.3 + 0.5 * hsh(k)),
                  n=5, a0=lo if s > 0 else -hi, a1=hi if s > 0 else -lo)
    lathe(b, [(1.40, 0.403), (1.462, 0.403), (1.468, 0.424), (1.40, 0.424)], 'trim0', (0, 0, 0), n=64, mat=GLOWM)
    lathe(b, [(1.10, 0.607), (1.172, 0.607), (1.142, 0.632), (1.10, 0.632)], 'trim0', (0, 0, 0), n=64, mat=GLOWM)
    deck = lambda t, th, co: mix(GUN, mix(SILVER_D, SILVER, hsh(round(th / (pi / 8)), 7)), ss(0.50, 0.64, co.z))
    lathe(b, [(0.79, 0.42), (0.79, 0.655), (0.83, 0.672), (1.09, 0.64), (1.09, 0.42)], 'deck', deck, n=48)
    lathe(b, [(0.66, 0.36), (0.80, 0.36), (0.80, 0.44), (0.66, 0.44)], 'deck', GUN_D, n=32, mat=STEELM)
    lathe(b, [(0.782, 0.645), (0.845, 0.665), (0.84, 0.69), (0.782, 0.675)], 'trim1', (0, 0, 0), n=48, mat=GLOWM)
    coll = lambda t, th, co: mix(GUN, SILVER_D, ss(0.44, 0.52, co.z) * (0.5 + 0.5 * hsh(round(th / (pi / 9)), 5)))
    lathe(b, [(PIT_R, 0.2), (PIT_R, 0.49), (0.51, 0.52), (0.67, 0.52), (0.71, 0.48), (0.71, 0.2)], 'collar', coll, n=48)
    for k in range(9):   # the teeth of the collar; none at the front, one in front of the spire
        a = pi + k * 2 * pi / 9
        box(b, P(0.465, a, 0.555), P(0.745, a, 0.535), 0.10, 0.052, 'collar', edge(SILVER, SILVER_L, 0.8), Z, e=7, n=8, bev=0.3)
    for s in (1, -1):    # two feed pipes from the collar to the ring at the front
        a = s * 0.33
        cyl(b, P(0.69, a, 0.50), P(0.82, a, 0.52), 0.028, 'deck', GUN_L, Z, n=8, mat=STEELM)

def build_buttresses(b):
    def key(t, th, co):   # the keystone at the front: two dark stripes down its foot
        return mix(VIOLET_D, GUN, 0.4) if co.z < 0.24 and abs(abs(co.y) - 0.065) < 0.028 and co.x > 1.4 else edge(SILVER, SILVER_L, 0.8)(t, th, co)
    b.tube([P(r, 0, z) for r, z in KEY_RZ], KEY_R, 'fb', key, n=16, up=X, e=6, capk=0.1)
    for sn, s in SIDES:
        a = s * A_STRUT   # a strut sweeping from the rim down to the foot
        pts = cr([P(r, a, z) for r, z in ((0.98, 0.67), (1.17, 0.66), (1.44, 0.46), (1.475, 0.02))], 9)
        b.tube(pts, [(0.10, 0.06)] * 9, 'strut' + sn, edge(SILVER, SILVER_L, 0.75), n=10, up=rad(a) + Z, e=5, capk=0.1)
        pier(b, s * A_ARC, 'pier' + sn, FOOT_RZ, FOOT_R)     # the foot pier of the arc
        pier(b, s * A_SIDE, 'side' + sn, SIDE_RZ, SIDE_R)    # the side pier
        pier(b, s * A_SHO, 'sho' + sn, SHO_RZ, SHO_R)        # the shoulder beside the spire

def build_arcs(b):
    for sn, s in SIDES:
        a = s * A_ARC
        pts, nrm, rr = arc_path(a)
        up = rad(a) + Z
        col = lambda t, th, co: mix(SILVER, SILVER_L, ss(0.2, 0.9, sin(th))) if sin(th) > -0.55 else VIOLET_D
        # the sheath on the pier that holds the foot of the arc and the big diamond
        b.tube(pts[0:6], [(0.21, 0.10), (0.21, 0.10), (0.21, 0.10), (0.20, 0.10), (0.185, 0.095), (0.16, 0.08)], 'pier' + sn,
               edge(SILVER_D, SILVER, 0.8), n=12, up=up, e=6, capk=0.15)
        for j, (c0, c1) in enumerate(zip(ARC_CUTS, ARC_CUTS[1:])):
            b.tube(pts[c0:c1 + 1], rr[c0:c1 + 1], 'arc%s%d' % (sn, j), col, n=12, up=up, e=6, capk=0.12)
            # the glowing line along the inner face
            b.tube([p - n * (r[1] + 0.002) for p, n, r in zip(pts[c0:c1 + 1], nrm[c0:c1 + 1], rr[c0:c1 + 1])],
                   [(r[0] * 0.42, 0.012) for r in rr[c0:c1 + 1]], 'ag%s%d' % (sn, j), (0, 0, 0), n=6, up=up, e=4, mat=GLOWM, capk=0.1)
            for sd in (1, -1):   # and one along each edge
                b.tube([p + tan(a) * sd * (r[0] + 0.001) - n * r[1] * 0.3 for p, n, r in zip(pts[c0:c1 + 1], nrm[c0:c1 + 1], rr[c0:c1 + 1])],
                       [(0.011, r[1] * 0.34) for r in rr[c0:c1 + 1]], 'ag%s%d' % (sn, j), (0, 0, 0), n=6, up=up, e=4, mat=GLOWM, capk=0.1)

def build_spire(b):
    # the silver frame: an arch standing across the back of the ring
    ctl = [(-0.19, 0.45), (-0.19, 0.95), (-0.165, 1.27), (-0.10, 1.53), (0.0, 1.63), (0.10, 1.53), (0.165, 1.27), (0.19, 0.95), (0.19, 0.45)]
    pts = cr([V((-XS, y, z)) for y, z in ctl], 25)
    b.tube(pts, [(0.052, 0.13 - 0.04 * ss(0.9, 1.6, p.z)) for p in pts], 'spire', edge(SILVER, SILVER_L, 0.7), n=10, up=X, e=6, capk=0.1)
    def panel(t, th, co):   # dark violet toward the pit, banded; grey steel at the back
        if co.x < -XS:
            return mix(GUN, SILVER_D, 0.5)
        return mix(VIOLET_D, VIOLET_P, 0.5 + 0.5 * sin(co.z * 21 + 1.0) * ss(0.3, 0.6, co.z))
    zs = [0.45, 0.70, 0.95, 1.22, 1.42, 1.55]
    b.tube([(-XS, 0, z) for z in zs], [(0.17, 0.075), (0.17, 0.075), (0.17, 0.075), (0.15, 0.07), (0.10, 0.06), (0.03, 0.05)], 'spire', panel,
           n=12, up=X, e=6, capk=0.1)
    for s in (1, -1):   # stepped blocks at its foot
        box(b, (-XS, s * 0.285, 0.45), (-XS, s * 0.285, 0.98), 0.075, 0.145, 'spire', edge(SILVER, SILVER_L, 0.8), X, e=6, n=12, bev=0.2)
        box(b, (-XS - 0.02, s * 0.42, 0.45), (-XS - 0.02, s * 0.42, 0.82), 0.07, 0.125, 'spire', edge(SILVER_D, SILVER, 0.8), X, e=6, n=12, bev=0.2)

def build_rift(b):
    disc(b, RIFT_Z, PIT_R - 0.004, 0.025, 'rift', rift_tone(3, 2.3, 0.35, 0.0), 12, 48)
    disc(b, RIFT_Z + 0.03, 0.25, 0.035, 'rift2', rift_tone(3, 1.6, 0.75, 1.1), 7, 36)
    for i, (r, a, h, c) in enumerate(WISPS):
        p = P(r, a, RIFT_Z)
        sw = [p - Z * 0.02] + [p + Z * h * u + (rad(a + c * 2.6 * u) * 0.075 * sin(pi * u * 0.95) + tan(a) * c * 0.05 * u) for u in (0.25, 0.5, 0.75, 1.0)]
        w = lambda t, co, i=i: [('w%d_0' % i, 1 - ss(0.35, 0.75, t)), ('w%d_1' % i, ss(0.35, 0.75, t))]
        tone = lambda t, th, co: mix(mix(RF_BRIGHT, RF_MID, ss(0.0, 0.6, t) + 0.3 * sin(2 * th + 9 * t)), RF_DEEP, ss(0.55, 1.0, t) * 0.6)
        b.tube(sw, [(0.060, 0.028), (0.052, 0.022), (0.040, 0.017), (0.024, 0.011), (0.005, 0.004)], w, tone, n=8, k=11, mat=RIFT, capk=0.5)

def build(b):
    build_base(b)
    build_ring(b)
    build_buttresses(b)
    build_arcs(b)
    build_spire(b)
    build_rift(b)
    for g, (c, n, u, w, h, shape, carrier) in GEMSPEC.items():
        gem(b, c, n, u, w, h, g, carrier, shape)

# ------------------------------------------------------------------ clips
GEMS = list(GEMSPEC)
ARCS = ['arc%s%d' % (sn, j) for sn, _ in SIDES for j in range(3)]
LINES = ['ag%s%d' % (sn, j) for sn, _ in SIDES for j in range(3)]
PIERS = ['fb'] + [nm + sn for nm in ('strut', 'pier', 'side', 'sho') for sn, _ in SIDES]
WB = ['w%d_%d' % (i, j) for i in range(len(WISPS)) for j in range(2)]
MOVED = ['rift', 'rift2', 'trim1'] + WB
SCALED = ['band', 'deck', 'collar', 'trim0', 'spire', 'rift', 'rift2'] + PIERS + ARCS + LINES + GEMS + WB
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    u = 2 * pi * f / IDLE
    fk['rift'] = (Rz(u / 3), (0, 0, 0))          # the spirals have three arms: a third of a turn closes the loop
    fk['rift2'] = (Rz(2 * u / 3), (0, 0, 0))
    for i, (r, a, h, c) in enumerate(WISPS):
        ph = 2.1 * i
        fk['w%d_0' % i] = (Rz(c * 0.5 * sin(u + ph)) @ Rx(0.10 * sin(u + ph + 1.0)), (0, 0, 0))
        fk['w%d_1' % i] = (Rz(c * 0.7 * sin(u + ph - 0.9)) @ Ry(0.16 * sin(u + ph + 0.4)), (0, 0, 0))
        sc['w%d_1' % i] = (1.0, 1 + 0.14 * sin(u + ph + 2.0), 1.0)
    for k, g in enumerate(GEMS):                 # the crystals breathe, the pairs in step
        s = 1 + 0.07 * sin(u + 1.3 * (k if k < 2 else (k - 2) % 5 + 2))
        sc[g] = (s, s, s)
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur=5):
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

def rise(f, t0, t1):
    return (1.0, curve([(t0, 0.02, 's'), (t1 - 2, 1.04, 'o'), (t1, 1.0, 's')], f), 1.0)

def construct(f):
    fk, sc = rest()
    sc['band'] = rise(f, 2, 13)
    sc['deck'] = rise(f, 6, 16)
    sc['collar'] = rise(f, 10, 20)
    for i, n in enumerate(PIERS):                # buttresses and piers lock on around the ring, front to back
        sc[n] = pop(f, 15 + 1.5 * i, 6)
    sc['spire'] = rise(f, 27, 43)
    for sn, _ in SIDES:                          # each arc grows piece out of piece
        for j in range(3):
            sc['arc%s%d' % (sn, j)] = pop(f, 31 + 6 * j, 7)
            sc['ag%s%d' % (sn, j)] = pop(f, 52 + 3 * j, 4)
    for k, g in enumerate(GEMS):                 # the crystals light up one after another
        sc[g] = pop(f, 49 + 0.9 * k, 5)
    t = curve([(54, 0.93, 's'), (59, 1.0, 'o')], f)     # the lines: out of the band, up out of the deck
    sc['trim0'] = (t, 1.0, t)
    fk['trim1'] = (I4, (0, 0, curve([(56, -0.05, 's'), (61, 0.0, 'o')], f)))
    sc['rift'] = pop(f, 57, 8)
    sc['rift2'] = pop(f, 61, 8)
    for i in range(len(WISPS)):
        sc['w%d_0' % i] = pop(f, 64 + 1.2 * i, 5)
    return fk, planted, sc

UNIT = dict(
    slug='rift_siphon_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/rift_siphon_dome_idle.png',
    describe='an alien psionic gas extractor building: a round open ring of polished silver-grey armour plates over a dark ribbed gunmetal wall, a toothed inner collar around a pit that holds a swirling glowing violet rift, two tall curved silver arcs with violet crystals that rise from the flanks and bend in over the pit, an arched silver spire with a dark violet panel at the back, faceted violet diamond crystals in silver bezels on the buttresses, and thin glowing violet lines along the rim',
    paint_style='smooth polished silver-grey alien metal plates with soft painted highlights and darker gunmetal recesses, dark ribbed grilles, dark violet inlay panels, thin glowing violet seams, faceted glowing violet crystals; clean and elegant, no rivets, no rust, no hazard stripes.',
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
