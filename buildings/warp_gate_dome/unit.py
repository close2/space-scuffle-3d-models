"""Gate Dome (cosmic_enclave warp gate, footprint 3 x 3 cells = 3 x 3 m): a tall, slightly pointed silver arch with
a deep plated hood, purple rims, a purple collar on either leg, flared buttress feet and a diamond keystone, around
a swirling violet portal that is seen from the front (+X) and from the back; on either flank (y = +-1.24) a silver
pylon on four flared feet with a band of diamonds, a glass tube of energy and four claws that hold a tall crystal.
Run: ../../kit/unit.sh buildings/warp_gate_dome stills clip=Idle clip=Construct

Glow materials are constant, so lights switch by bones: the portal is a closed lens that rises out of the sill, the
circuit lines shrink into the arch, the gems into their mounts, the energy into the pylon's cap. Portal and crystals
are unpainted emissive materials that take their tones from vertex colours; two sets of brighter spiral arms turn
over the portal (three arms turning 120 degrees per loop, two arms turning 180 degrees).
Construct: legs and pylons rise from the ground, collars lock on, the hood halves sprout from the collars and meet,
the keystone grows, claws open, crystals rise, then energy, gems, circuit lines, and at last the portal."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import floor, hypot, acos, degrees
import buildingkit

# ------------------------------------------------------------------ colours and materials
SIL = L(0.70, 0.72, 0.78); SIL_L = L(0.88, 0.89, 0.94); SIL_D = L(0.46, 0.47, 0.57)
PUR = L(0.50, 0.39, 0.66); PUR_L = L(0.66, 0.55, 0.80); PUR_D = L(0.32, 0.24, 0.47)
CHAN = L(0.24, 0.17, 0.38)                                         # the dark channel behind the circuit lines
P_DEEP = L(0.07, 0.02, 0.22); P_IND = L(0.20, 0.08, 0.50); P_VIO = L(0.45, 0.16, 0.80)
P_MAG = L(0.76, 0.32, 0.96); P_HOT = L(0.95, 0.74, 1.0)
C_DEEP = L(0.42, 0.20, 0.82); C_MID = L(0.68, 0.42, 0.98); C_HOT = L(0.93, 0.80, 1.0)
PLATE, GLOWM, PORTAL, CRYS, SPARK = range(5)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.55),
    dict(name='Glow', color=L(0.80, 0.42, 1.0), emit=0.9, rough=0.3),          # circuit lines and slots
    dict(name='Portal', emit=1.0, rough=0.9, coat=0.0, paint=False),                     # tones from vertex colours
    dict(name='Crystal', emit=0.9, rough=0.15, coat=1.0, paint=False),        # tones from vertex colours
    dict(name='Spark', color=L(1.0, 0.90, 1.0), emit=1.1, rough=0.3),          # the portal's stars
]
X = V((1, 0, 0)); Y = V((0, 1, 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
HW = 0.50        # half width of the opening
ZS = 1.35        # where the legs end and the arcs begin
CC = 0.22        # the arcs' centres lie this far beyond the middle: makes the arch pointed
ZC = 1.02        # the portal's eye
PY = 1.24        # the pylons' axes are at y = +-PY
BD = 0.29        # half depth (x) of the arch body; frame and rims stand out to 0.35
SIDES = ((1, 'L'), (-1, 'R'))

def arc(off, u):
    """Point on the right arc `off` outside the opening's edge, u = 0 at the leg .. 1 at the apex; and its normal."""
    R = HW + CC + off
    f = u * acos(CC / R)
    return V((0, -CC + R * cos(f), ZS + R * sin(f))), V((0, cos(f), sin(f)))

def apex(off): return arc(off, 1.0)[0].z

def lens_x(r): return 0.035 + 0.11 * ss(0.0, 0.55, r)      # the portal's surface: a shallow bowl on either side

# ------------------------------------------------------------------ bones
UP = lambda p, h=0.3: (V(p), V(p) + Z * h)
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('portal', *UP((0, 0, 0.03)), 'root')
bone('swirl', (0, 0, ZC), (0.2, 0, ZC), 'portal')
bone('swirl2', (0, 0, ZC), (0.2, 0, ZC), 'portal')
STARS = [(0.27, 1.62), (-0.30, 1.30), (0.33, 0.62), (-0.20, 0.42), (0.02, 1.86)]
for i, (y, z) in enumerate(STARS):
    bone('star%d' % i, (0, y, z), (0, y, z + 0.08), 'portal')
bone('key', *UP((0, 0, 2.22), 0.2), 'root')
bone('gemK', (0, 0, 2.17), (0.1, 0, 2.17), 'key')
GEM_U = (0.30, 0.66)
for s, n in SIDES:
    bone('leg' + n, *UP((0, HW + 0.17, 0)), 'root', s)
    bone('lleg' + n, *UP((0, HW + 0.17, 0)), 'leg' + n, s)
    bone('col' + n, *UP((0, HW + 0.17, 1.26), 0.1), 'root', s)
    bone('hood' + n, *UP((0, HW + 0.2, 1.26), 0.3), 'root', s)
    bone('lhood' + n, *UP((0, HW + 0.2, 1.26), 0.3), 'hood' + n, s)
    for i, u in enumerate(GEM_U):
        p, nr = arc(0.33, u)
        bone('gem%s%d' % (n, i), p, p + nr * 0.1, 'hood' + n, s)
    bone('pyl' + n, *UP((0, PY, 0)), 'root', s)
    bone('plit' + n, *UP((0, PY, 0.1)), 'pyl' + n, s)
    bone('ptube' + n, *UP((0, PY, 1.33), 0.2), 'root', s)
    bone('pclaw' + n, *UP((0, PY, 1.60), 0.2), 'root', s)
    bone('pcry' + n, *UP((0, PY, 1.74), 0.3), 'root', s)

# ------------------------------------------------------------------ model
def plates(seed, cz=0.27, cx=0.2):
    """Silver with a tone per plate."""
    def f(t, th, co):
        h = hsh(floor(co.z / cz), floor((co.x + 2) / cx), seed)
        return mix(mix(SIL, SIL_D, 0.5 * ss(0.5, 0.0, h)), SIL_L, 0.6 * ss(0.6, 1.0, h))
    return f

def solid(b, verts, faces, mat, bone, smooth=False):
    """A mesh from [(position, colour)] and index lists; hard-edged unless smooth."""
    b.charts.append([0.3, 0.3, []])
    vs = [b.vert(V(co), col, bone, 0.0) for co, col in verts]
    for f in faces:
        uv = [(0.1 + 0.02 * (i % 3), 0.1 + 0.02 * (i // 3 % 3)) for i in f]
        b.face([vs[i] for i in f], uv, mat, uv)
        b.charts[-1][2][-1].smooth = smooth

def prism(b, prof, c, d, hw, hw_top, bone, color):
    """A hard-edged wedge: the outline prof [(r, z)] in the vertical plane through c along d, hw wide (half) at the
    ground and hw_top at its top. color is fn(r, z)."""
    c, d = V(c), V(d).normalized()
    side = Z.cross(d)
    zt = max(z for _, z in prof)
    vs = []
    for sg in (1, -1):
        vs += [(c + d * r + Z * z + side * sg * (hw + (hw_top - hw) * z / zt), color(r, z)) for r, z in prof]
    m = len(prof)
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m)), tuple(range(2 * m - 1, m - 1, -1))]
    solid(b, vs, fs, PLATE, bone)

def foot_col(r, z): return mix(mix(SIL_D, SIL, ss(0.0, 0.12, z)), SIL_L, 0.6 * ss(0.15, 0.6, z))

def gem(b, c, along, across, nrm, ln, w, th, bone, seed=0.0):
    """A cut diamond lying on a surface: ln long (half), w wide (half), th thick, with a small table."""
    c, along, across, nrm = V(c), V(along).normalized(), V(across).normalized(), V(nrm).normalized()
    tone = lambda k: mix(mix(C_DEEP, C_MID, hsh(k, seed)), C_HOT, 0.75 * ss(0.55, 1.0, hsh(k, seed, 3)))
    vs = [(c + along * ln, tone(0)), (c + across * w, tone(1)), (c - along * ln, tone(2)), (c - across * w, tone(3))]
    vs += [(c + nrm * th + along * ln * 0.38, C_HOT), (c + nrm * th + across * w * 0.38, tone(5)),
           (c + nrm * th - along * ln * 0.38, tone(6)), (c + nrm * th - across * w * 0.38, C_MID), (c - nrm * th * 0.6, C_DEEP)]
    fs = [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [((i + 1) % 4, i, 8) for i in range(4)]
    solid(b, vs, fs, CRYS, bone)

def mount(b, c, along, nrm, ln, w, bone, color):
    """The pointed silver setting under a gem."""
    c, along, nrm = V(c), V(along).normalized(), V(nrm).normalized()
    b.tube([c - along * ln, c, c + along * ln], [(0.012, 0.012), (w, 0.03), (0.012, 0.012)], bone, color, n=8, up=nrm, e=1.3, capk=0.3)

def crystal(b, c, r, z0, z1, z2, z3, bone, seed):
    """A six-sided crystal about the vertical through c: point at z0, widest at z1, shoulder at z2, tip at z3."""
    c = V(c)
    rows = [(z1, r, C_MID), (z2, r * 0.80, C_MID)]
    vs = [(V((c.x, c.y, z0)), C_DEEP)]
    for i, (z, rr, col) in enumerate(rows):
        for j in range(6):
            a = j * pi / 3 + pi / 6
            h = hsh(i, j, seed)
            vs.append((V((c.x + rr * cos(a), c.y + rr * sin(a), z)), mix(mix(C_DEEP, col, 0.3 + 0.7 * h), C_HOT, 0.7 * ss(0.6, 1.0, hsh(j, i, seed + 5)))))
    vs.append((V((c.x, c.y, z3)), C_HOT))
    fs = [(0, 1 + (j + 1) % 6, 1 + j) for j in range(6)] + [(1 + j, 1 + (j + 1) % 6, 7 + (j + 1) % 6, 7 + j) for j in range(6)]
    fs += [(7 + j, 7 + (j + 1) % 6, 13) for j in range(6)]
    solid(b, vs, fs, CRYS, bone)

def sill(b):
    box(b, (0, -HW - 0.12, 0.03), (0, HW + 0.12, 0.03), 0.20, 0.03, 'root', edge(PUR, PUR_L, 0.8), Z, e=7, n=12, bev=0.2)
    box(b, (0, -HW - 0.02, 0.06), (0, HW + 0.02, 0.06), 0.10, 0.025, 'root', edge(SIL_D, SIL, 0.8), Z, e=7, n=12, bev=0.2)

def flare(z): return 0.14 * max(0.0, 1 - max(z, 0.08) / 0.75) ** 2      # how far a leg's outer face swings out near the ground

def legs(b, n):
    bn = 'leg' + n
    zs = (0.0, 0.08, 0.2, 0.35, 0.55, 0.8, 1.1, ZS + 0.02)
    body = lambda t, th, co: CHAN if abs(co.x) > 0.27 else plates(1)(t, th, co)
    b.tube([(0, HW + 0.03 + (0.27 + flare(z)) / 2, z) for z in zs], [((0.27 + flare(z)) / 2, BD) for z in zs], bn, body, n=16, up=X, e=6, capk=0.05)
    # the silver frame round the opening and the pilaster on the outer edge, both standing out of the channel
    b.tube([(0, HW + 0.055, z) for z in (0.0, 0.5, 1.0, ZS + 0.02)], [(0.06, 0.35)] * 4, bn, edge(SIL, SIL_L, 0.7), n=10, up=X, e=6, capk=0.05)
    b.tube([(0, HW + 0.265 + flare(z), z) for z in zs[:-1] + (1.2,)], [(0.048, 0.335)] * len(zs), bn, plates(2, 0.33), n=10, up=X, e=6, capk=0.05)
    # buttress feet to the front and to the back, with a pad
    for sx in (1, -1):
        prof = [(0.2, 0.0), (0.66, 0.0), (0.66, 0.07), (0.60, 0.09)] + [(0.34 + 0.30 * (1 - z / 0.64) ** 2, z) for z in (0.16, 0.28, 0.44, 0.64)] + [(0.2, 0.64)]
        prism(b, prof, (0, HW + 0.17, 0), X * sx, 0.16, 0.10, bn, foot_col)
        z = 0.21
        x = 0.34 + 0.30 * (1 - z / 0.64) ** 2 + 0.004
        nr = V((sx * 0.75, 0, 0.66))
        box(b, V((sx * (x + 0.035), HW + 0.17, z - 0.07)), V((sx * (x - 0.045), HW + 0.17, z + 0.09)), 0.045, 0.008, 'lleg' + n, (0, 0, 0), nr, e=5, n=8, mat=GLOWM)
    b.blob((0, HW + 0.43, 0.10), Y * 0.10, 0.10, 0.10, bn, mix(SIL, SIL_L, 0.4), up=Z, n=10, k=5)   # the small dome at the outer base

def collar(b, n):
    bn = 'col' + n
    box(b, (0, HW - 0.01, 1.26), (0, HW + 0.44, 1.26), 0.385, 0.095, bn, edge(PUR, PUR_L, 0.8), Z, e=7, n=16, bev=0.18)
    box(b, (0, HW + 0.02, 1.26), (0, HW + 0.41, 1.26), 0.40, 0.045, bn, edge(PUR_D, PUR, 0.8), Z, e=7, n=12, bev=0.18)
    for sx in (1, -1):
        box(b, (sx * 0.402, HW + 0.12, 1.26), (sx * 0.402, HW + 0.34, 1.26), 0.022, 0.008, 'lleg' + n, (0, 0, 0), X, e=5, n=8, mat=GLOWM)

def hood(b, n):
    bn = 'hood' + n
    us = [i / 9 for i in range(10)] + [1.05]
    def shell(t, th, co):
        if abs(co.x) > 0.27:
            return CHAN
        f = atan2(co.z - ZS, co.y + CC)
        h = hsh(floor(f / 0.27), floor((co.x + 0.3) / 0.2), 7)
        return mix(mix(SIL, SIL_D, 0.45 * ss(0.5, 0.0, h)), SIL_L, 0.7 * ss(0.55, 1.0, h))
    b.tube([(0, HW + 0.24, 1.16)] + [arc(0.24, u)[0] for u in us], [(0.14, BD)] * (len(us) + 1), bn, shell, n=16, up=X, e=6, capk=0.05)
    b.tube([(0, HW + 0.055, 1.2)] + [arc(0.055, u)[0] for u in us], [(0.06, 0.35)] * (len(us) + 1), bn, edge(SIL, SIL_L, 0.7), n=10, up=X, e=6, capk=0.05)
    for sx in (1, -1):   # the purple rims along the hood's front and rear edge
        b.tube([V((sx * 0.31, HW + 0.33, 1.2))] + [arc(0.33, u)[0] + X * sx * 0.31 for u in us], [(0.075, 0.048)] * (len(us) + 1), bn,
               edge(PUR, PUR_L, 0.6), n=10, up=X, e=5, capk=0.05)
    # two raised plates between the gems, and the gems in their settings on the hood's back
    for u0, u1, w in ((0.06, 0.22, 0.17), (0.40, 0.56, 0.19), (0.76, 0.95, 0.17)):
        (p0, n0), (p1, n1) = arc(0.385, u0), arc(0.385, u1)
        box(b, p0, p1, w, 0.014, bn, edge(SIL_L, SIL, 0.8), (n0 + n1), e=7, n=10, bev=0.15)
    for i, u in enumerate(GEM_U):
        p, nr = arc(0.385, u)
        tg = V((0, -nr.z, nr.y))
        mount(b, p, tg, nr, 0.17, 0.105, bn, edge(SIL, SIL_L, 0.5))
        gem(b, p + nr * 0.022, tg, X, nr, 0.115, 0.062, 0.03, 'gem%s%d' % (n, i), i + (0 if n == 'L' else 2))

def keystone(b):
    bn = 'key'
    zt = apex(0.38)
    box(b, (-0.36, 0, zt - 0.02), (0.36, 0, zt - 0.02), 0.085, 0.06, bn, edge(PUR, PUR_L, 0.7), Z, e=5, n=10, bev=0.2)   # the crest over the apex
    for sx in (1, -1):
        c = V((sx * 0.365, 0, 2.17))
        b.tube([c - Z * 0.33, c - Z * 0.05, c + Z * 0.06, c + Z * 0.30], [(0.02, 0.03), (0.185, 0.06), (0.185, 0.06), (0.02, 0.03)], bn,
               edge(SIL, SIL_L, 0.55), n=10, up=X, e=1.6, capk=0.3)
        gem(b, c + X * sx * 0.058, Z, Y, X * sx, 0.19, 0.10, 0.04, 'gemK', 9 + sx)

def lines(b, n):
    """Glowing circuit lines in the channel on both faces, with a node here and there, and one down each leg's flank."""
    bl, bh = 'lleg' + n, 'lhood' + n
    for sx in (1, -1):
        x = sx * (BD + 0.006)
        pts = [V((x, HW + o, z)) for o, z in ((0.155, 0.34), (0.155, 0.62), (0.19, 0.68), (0.19, 0.95), (0.155, 1.01), (0.155, 1.15))]
        b.tube(pts, [0.011] * len(pts), bl, (0, 0, 0), n=4, up=X, mat=GLOWM)
        for p in (pts[0], V((x, HW + 0.19, 0.82))):
            b.blob(p, Y * 0.026, 0.026, 0.012, bl, (0, 0, 0), up=X, n=6, k=3, mat=GLOWM)
        offs = (0.16, 0.16, 0.21, 0.21, 0.16, 0.16, 0.21, 0.21, 0.16, 0.16)
        pts = [arc(o, 0.07 + 0.86 * i / (len(offs) - 1))[0] + X * x for i, o in enumerate(offs)]
        b.tube(pts, [0.011] * len(pts), bh, (0, 0, 0), n=4, up=X, mat=GLOWM)
        for p in (pts[2], pts[7]):
            b.blob(p, Y * 0.026, 0.026, 0.012, bh, (0, 0, 0), up=X, n=6, k=3, mat=GLOWM)
    y = lambda z: HW + 0.313 + flare(z) + 0.003
    pts = [V((0, y(z), z)) for z in (0.30, 0.45, 0.62, 0.86, 1.10)]
    b.tube(pts, [0.011] * len(pts), bl, (0, 0, 0), n=4, up=Y, mat=GLOWM)
    b.blob(pts[3], Z * 0.03, 0.03, 0.012, bl, (0, 0, 0), up=Y, n=6, k=3, mat=GLOWM)

def boundary():
    """The portal's edge, a little inside the frame: (y, z) points from the bottom middle counter-clockwise."""
    o, zb = 0.03, 0.05
    half = [(HW + o) * i / 4 for i in range(4)]
    pts = [(y, zb) for y in half] + [(HW + o, zb + (ZS - zb) * i / 8) for i in range(8)]
    pts += [(p.y, p.z) for p in (arc(o, i / 12)[0] for i in range(13))]
    return pts + [(-y, z) for y, z in reversed(pts[1:-1])]

def portal_tone(y, z, u):
    r, a = hypot(y, z - ZC), atan2(z - ZC, y)
    arms = 0.5 + 0.5 * sin(3 * a + 11 * r ** 0.8)
    c = mix(P_DEEP, P_IND, ss(0.03, 0.32, r))
    c = mix(c, P_VIO, 0.9 * arms * ss(0.10, 0.40, r))
    c = mix(c, P_MAG, ss(0.62, 1.0, u) * (0.25 + 0.65 * sin(2.5 * a + 7 * r + 1.0) ** 2))
    c = mix(c, P_IND, 0.5 * ss(0.5, 0.9, hsh(round(a * 5), round(r * 9))) * ss(0.2, 0.5, r))
    return mix(c, P_HOT, 0.55 * ss(0.88, 1.0, u) * (0.3 + 0.7 * hsh(round(a * 9), 4)))

def portal(b):
    """A closed lens: the same swirl on the front and on the back, joined at the edge inside the frame."""
    bn = 'portal'
    bd = boundary()
    m = len(bd)
    us = (0.12, 0.25, 0.40, 0.55, 0.70, 0.85)
    b.charts.append([1.2, 2.2, []])
    uv = lambda y, z: (y + 0.6, z)
    def ring(u, sx):
        out = []
        for y, z in bd:
            y, z = y * u, ZC + (z - ZC) * u
            out.append((b.vert(V((sx * lens_x(hypot(y, z - ZC)) if u < 1 else 0.0, y, z)), portal_tone(y, z, u), bn, 0.0), uv(y, z)))
        return out
    edge_ring = ring(1.0, 1)
    for sx in (1, -1):
        rings = [ring(u, sx) for u in us] + [edge_ring]
        c = (b.vert(V((sx * lens_x(0), 0, ZC)), P_DEEP, bn, 0.0), uv(0, ZC))
        for j in range(m):
            q = [c, rings[0][j], rings[0][(j + 1) % m]]
            b.face([v for v, _ in q], [t for _, t in q], PORTAL, [t for _, t in q])
            for r0, r1 in zip(rings, rings[1:]):
                q = [r0[j], r1[j], r1[(j + 1) % m], r0[(j + 1) % m]]
                b.face([v for v, _ in q], [t for _, t in q], PORTAL, [t for _, t in q])
    # spiral arms that turn over the lens (both faces on one bone: it is the same vortex seen from behind)
    def arm(bone, a0, a1, r0, r1, w, c0, c1, lift):
        for sx in (1, -1):
            pts = []
            for i in range(13):
                t = i / 12
                r, a = r0 + (r1 - r0) * t, a0 + (a1 - a0) * t
                pts.append(V((sx * (lens_x(r) + lift), r * cos(a), ZC + r * sin(a))))
            b.tube(pts, [(max(0.003, w * sin(pi * t / 12) ** 0.7), 0.004) for t in range(13)], bone,
                   lambda t, th, co: mix(c0, c1, sin(pi * t) ** 1.5), n=6, up=X, mat=PORTAL, capk=0.3)
    for k in range(3):
        a = k * 2 * pi / 3
        arm('swirl', a + 0.2, a + 2.3, 0.17, 0.47, 0.04, P_IND, mix(P_VIO, P_MAG, 0.6), 0.008)
        arm('swirl', a + 1.4, a + 2.6, 0.30, 0.44, 0.016, P_VIO, mix(P_MAG, P_HOT, 0.5), 0.012)
    for k in range(2):
        a = k * pi
        arm('swirl2', a + 0.4, a + 3.2, 0.05, 0.26, 0.03, P_DEEP, P_VIO, 0.014)
        arm('swirl2', a + 2.2, a + 3.9, 0.15, 0.36, 0.013, P_VIO, mix(P_MAG, P_HOT, 0.3), 0.018)
    for i, (y, z) in enumerate(STARS):   # four-pointed stars
        r = 0.035 + 0.02 * hsh(i, 1)
        for sx in (1, -1):
            c = V((sx * (lens_x(hypot(y, z - ZC)) + 0.016), y, z))
            for d in (Y, Z):
                b.blob(c, d * r, 0.009, 0.004, 'star%d' % i, (0, 0, 0), up=X, n=4, k=3, mat=SPARK)

def pylon(b, n):
    bn = 'pyl' + n
    c = V((0, PY, 0))
    at = lambda z: c + Z * z
    sil = lambda seed: (lambda t, th, co: mix(plates(seed, 0.22, 0.5)(t, th, co), SIL_L, 0.5 * ss(0.8, 1.0, abs(cos(2 * th)))))
    def shaft(zr, color, e=4, nn=12):
        b.tube([at(z) for z, _ in zr], [r for _, r in zr], bn, color, n=nn, up=X, e=e, capk=0.05)
    shaft([(0.0, 0.20), (0.07, 0.20), (0.09, 0.175)], edge(SIL_D, SIL, 0.8), e=5)
    shaft([(0.05, 0.172), (0.30, 0.150), (0.55, 0.128), (0.76, 0.115)], sil(3))
    shaft([(0.74, 0.125), (0.80, 0.150), (0.92, 0.150), (0.98, 0.122)], lambda t, th, co: mix(PUR_D, PUR, ss(0.3, 0.5, abs(t - 0.5))))
    shaft([(0.96, 0.118), (1.14, 0.105), (1.29, 0.098)], sil(5))
    shaft([(1.27, 0.125), (1.31, 0.13), (1.36, 0.105)], edge(SIL, SIL_L, 0.7), e=3)
    shaft([(1.53, 0.105), (1.58, 0.13), (1.63, 0.125), (1.68, 0.08), (1.74, 0.075)], edge(SIL, SIL_L, 0.7), e=3)
    for k in range(4):   # four flared feet with a glowing slot, and a raised panel on each face of the lower shaft
        d = V((cos(k * pi / 2), sin(k * pi / 2), 0))
        prof = [(0.06, 0.0), (0.26, 0.0), (0.26, 0.05), (0.235, 0.07)] + [(0.135 + 0.125 * (1 - z / 0.56) ** 2, z) for z in (0.13, 0.25, 0.40, 0.56)] + [(0.06, 0.56)]
        prism(b, prof, c, d, 0.085, 0.05, bn, foot_col)
        z = 0.15
        r = 0.135 + 0.125 * (1 - z / 0.56) ** 2 + 0.004
        box(b, c + d * (r + 0.022) + Z * (z - 0.055), c + d * (r - 0.026) + Z * (z + 0.065), 0.028, 0.007, 'plit' + n, (0, 0, 0), d * 0.8 + Z * 0.6, e=5, n=8, mat=GLOWM)
        box(b, c + d * 0.136 + Z * 0.47, c + d * 0.114 + Z * 0.72, 0.062, 0.012, bn, edge(SIL_L, SIL, 0.8), d, e=7, n=8, bev=0.3)
        box(b, c + d * 0.108 + Z * 1.02, c + d * 0.098 + Z * 1.24, 0.05, 0.010, bn, edge(SIL_L, SIL, 0.8), d, e=7, n=8, bev=0.3)
        # a diamond on each face of the purple band, and a thin glowing seam down to the feet between the faces
        gem(b, c + d * 0.152 + Z * 0.86, Z, d.cross(Z), d, 0.085, 0.05, 0.022, 'plit' + n, 20 + k)
        q = V((cos(k * pi / 2 + pi / 4), sin(k * pi / 2 + pi / 4), 0))
        b.tube([c + q * 0.168 + Z * 0.80, c + q * 0.175 + Z * 0.55, c + q * 0.19 + Z * 0.30], [0.008] * 3, 'plit' + n, (0, 0, 0), n=4, up=q, mat=GLOWM)
    # the glass tube: energy in two tones winding upward
    def energy(t, th, co):
        v = sin(2 * th + t * 2 * pi * 1.5)
        return mix(mix(C_DEEP, C_MID, ss(-0.6, 0.3, v)), C_HOT, 0.85 * ss(0.5, 1.0, v))
    b.tube([at(z) for z in (1.33, 1.38, 1.43, 1.48, 1.53, 1.57)], [0.068] * 6, 'ptube' + n, energy, n=12, up=X, mat=CRYS, capk=0.05)
    # claws
    bn = 'pclaw' + n
    b.blob(at(1.74), Z * 0.05, 0.10, 0.10, bn, edge(SIL_D, SIL, 0.6), up=X, n=10, k=5)
    for k in range(4):
        d = V((cos(k * pi / 2), sin(k * pi / 2), 0))
        pts = [c + d * r + Z * z for r, z in ((0.05, 1.66), (0.13, 1.72), (0.165, 1.81), (0.155, 1.92), (0.125, 2.02))]
        b.tube(pts, [(0.045, 0.028), (0.06, 0.032), (0.055, 0.03), (0.04, 0.024), (0.012, 0.012)], bn,
               lambda t, th, co: mix(SIL, SIL_L, 0.7 * ss(0.5, 0.95, abs(cos(th)))), n=8, up=d, k=8, e=3, capk=0.4)
    crystal(b, c, 0.125, 1.76, 2.00, 2.24, 2.47, 'pcry' + n, 1.0 if n == 'L' else 2.0)

def build(b):
    sill(b)
    portal(b)
    keystone(b)
    for s, n in SIDES:
        b.side = s
        legs(b, n)
        collar(b, n)
        hood(b, n)
        lines(b, n)
        pylon(b, n)
    b.side = 1

# ------------------------------------------------------------------ clips
NS = ('L', 'R')
GEMS = ['gemL0', 'gemL1', 'gemK', 'gemR1', 'gemR0']
STARN = ['star%d' % i for i in range(len(STARS))]
TURNED = ['swirl', 'swirl2', 'ptubeL', 'ptubeR']
MOVED = ['pcryL', 'pcryR', 'pclawL', 'pclawR', 'ptubeL', 'ptubeR', 'colL', 'colR', 'hoodL', 'hoodR', 'key']
SCALED = (GEMS + STARN + ['portal', 'key'] + [p + n for n in NS for p in ('lleg', 'lhood', 'leg', 'col', 'hood', 'pyl', 'plit', 'ptube', 'pclaw', 'pcry')])
OFF = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4,) for n in TURNED}
    fk.update({n: (I4, (0, 0, 0)) for n in MOVED})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['swirl'] = (Rx(2 * pi / 3 * f / IDLE),)               # the vortex turns: the outer arms slowly, the inner ones faster
    fk['swirl2'] = (Rx(pi * f / IDLE),)
    for k, n in enumerate(NS):                               # crystals bob and sway in turn, the energy winds upward
        ph = w + k * pi
        fk['pcry' + n] = (Rz(0.22 * sin(ph)), (0, 0, 0.028 * (1 - cos(w))))      # from the rest pose, where Construct ends
        fk['ptube' + n] = (Rz(-pi * f / IDLE), (0, 0, 0))
    for k, n in enumerate(GEMS):                             # a pulse runs over the hood's gems
        sc[n] = uni(1 + 0.16 * max(0.0, cos(w - k * 2 * pi / 5)) ** 3 - 0.16 * max(0.0, cos(k * 2 * pi / 5)) ** 3)
    for k, n in enumerate(STARN):                            # stars twinkle
        sc[n] = uni(0.55 + 0.75 * (0.5 + 0.5 * cos(w * (1 + k % 2) + 0.9884 * (-1) ** k)) ** 2)     # the phase at which the scale is 1 at f = 0
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(NS):
        lz = curve([(1 + 3 * k, 0.02, 's'), (13 + 3 * k, 1.0, 'o')], f)          # legs rise out of the ground
        sc['leg' + n] = (1.0, lz, 1.0)
        down = (0, 0, -1.22 * (1 - lz))
        sc['col' + n] = uni(grow(f, 14 + 3 * k, 7)); fk['col' + n] = (I4, down)  # collars lock on
        sc['hood' + n] = uni(grow(f, 21 + 3 * k, 15)); fk['hood' + n] = (I4, down)   # the hood halves sprout and meet
        pz = curve([(5 + 4 * k, 0.02, 's'), (20 + 4 * k, 1.0, 'o')], f)          # pylons rise
        sc['pyl' + n] = (1.0, pz, 1.0)
        for p, z0, t0, d in (('pclaw', 1.60, 22, 8), ('pcry', 1.74, 34, 12), ('ptube', 1.33, 44, 5)):
            sc[p + n] = uni(grow(f, t0 + 4 * k, d))
            fk[p + n] = (I4, (0, 0, -z0 * (1 - pz)))
        sc['plit' + n] = (curve([(48 + 3 * k, 0.55, 's'), (51 + 3 * k, 1.0, 'o')], f),) * 2 + (1.0,)
        sc['plit' + n] = (sc['plit' + n][0], 1.0, sc['plit' + n][0])
    lz = curve([(1, 0.02, 's'), (13, 1.0, 'o')], f)
    sc['key'] = uni(grow(f, 38, 8)); fk['key'] = (I4, (0, 0, -2.1 * (1 - lz)))
    for k, n in enumerate(NS):                               # the circuit lines surface, running up from the feet
        s = curve([(48 + 2 * k, 0.7, 's'), (52 + 2 * k, 1.0, 'o')], f)
        sc['lleg' + n] = (s, 1.0, s)
        sc['lhood' + n] = (curve([(51 + 2 * k, 0.7, 's'), (55 + 2 * k, 1.0, 'o')], f), 1.0, 1.0)
    for k, n in enumerate(GEMS):
        sc[n] = on(f, 53 + 1.5 * k)
    sc['portal'] = (1.0, curve([(57, 0.004, 's'), (68, 1.03, 'o'), (71, 1.0, 's')], f), 1.0)   # the portal rises out of the sill
    for k, n in enumerate(STARN):
        sc[n] = OFF if f < 62 else on(f, 64 + k)
    return fk, planted, sc

# ------------------------------------------------------------------ the turn toward the game camera
# The gate is modelled and painted in its own axes (portal facing +X, pylons on the y axis). After the paint views are
# framed, mesh and bones are turned by YAW about the vertical and scaled so that the turned outline fills the footprint
# again; reference views and the bake work on the unturned mesh, so the painted pictures keep fitting.
YAW = radians(-27)
HALF = 1.5                               # half the footprint (metres)
TURN = {}                                # 'm': the turn as a 4 x 4 matrix, set once the model is built
_bk_views = buildingkit.set_views
_refviews, _bake = buildingkit.unitkit.render_refviews, buildingkit.unitkit.bake_atlas

def _move(ob, m):
    for v in ob.data.vertices:
        v.co = m @ v.co
    ob.data.update()

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    rz = Matrix.Rotation(YAW, 4, 'Z')
    sc = HALF / max(max(abs((rz @ v.co).x), abs((rz @ v.co).y)) for v in ob.data.vertices)
    TURN['m'] = rz @ Matrix.Diagonal((sc, sc, sc, 1.0))
    print('UNIT turned %.1f degrees, scaled %.4f' % (degrees(YAW), sc), flush=True)
    _move(ob, TURN['m'])
    for v in ob.data.vertices:           # cap bevels dip a centimetre below the ground
        v.co.z = max(0.0, v.co.z)
    ob.parent.data.transform(TURN['m'])

def _unturned(fn):
    def g(ob, *a):
        _move(ob, TURN['m'].inverted())
        try:
            return fn(ob, *a)
        finally:
            _move(ob, TURN['m'])
    return g

buildingkit.set_views = set_views
buildingkit.unitkit.render_refviews, buildingkit.unitkit.bake_atlas = _unturned(_refviews), _unturned(_bake)

def turned(pose):
    """The clip `pose`, written in the gate's own axes, as the world-axis rotations and offsets the rig wants."""
    def f(fr):
        fk, foot, sc = pose(fr)
        m = TURN['m']
        r = m.to_quaternion().to_matrix().to_4x4()
        return {n: (r @ v[0] @ r.inverted(),) + tuple(tuple(m.to_3x3() @ V(t)) for t in v[1:]) for n, v in fk.items()}, foot, sc
    return f

UNIT = dict(
    slug='warp_gate_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/warp_gate_dome_idle.png',
    describe='an alien psionic warp gate: a tall, slightly pointed arch of polished silver plates with lilac-purple rims, a purple collar band on either leg, flared silver buttress feet and a large glowing violet diamond in a pointed silver keystone, more glowing diamonds set into the silver hood, dark violet channels with thin glowing lilac circuit lines on its face, around a swirling violet and indigo portal vortex with stars; on either side a slender silver pylon on four flared feet with a band of glowing violet diamonds, a glowing glass tube and four silver claws holding a tall glowing lilac crystal',
    paint_style='smooth polished silver-white alien metal plates with soft lilac reflections and fine engraved panel lines, lilac-purple metal trim, dark violet recessed channels with thin glowing lilac circuit lines, glowing violet crystals and a glowing violet portal.',
    paint_notes={'side_body': 'This is the arch alone seen from the side; the pylon that stands in front of it is deliberately left out: do not add it.',
                 'side': 'The glowing crystal, the glowing diamonds and the glowing tube stay exactly as rendered.',
                 'front': 'The swirling portal inside the arch and the glowing crystals stay exactly as rendered.',
                 'back': 'The swirling portal inside the arch and the glowing crystals stay exactly as rendered.'},
    limb_bones=('pyl', 'plit', 'ptube', 'pclaw', 'pcry'),      # a second side view without the pylons paints the arch's flank
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=turned(idle), loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=turned(construct))},
)
run(UNIT, __file__)
