"""Phase Gate Dome (cosmic_enclave phase gate, footprint 3 x 3 cells = 3 x 3 m): a heavy silver hoop that leans back
in a cradle, around a swirling violet portal. The hoop has purple bands, a dark inner liner with small lilac lights,
striped rims and ten pointed silver clamps at irregular angles, each with a glowing diamond. On either flank a pointed
silver pylon with a large gem carries the hoop; from each pylon a heavy curved leg sweeps forward and one backward to a
foot with a glowing toe, with a violet inlay along its back; curved rails on the ground join the feet.
Run: ../../kit/unit.sh buildings/phase_gate_dome stills clip=Idle clip=Construct

The building is modelled in a local frame (portal axis in the x-z plane) and turned by YAW about the vertical, so the
portal faces +X but shows well from the game camera; the two flanks therefore differ and get a paint view each.
Glow materials are constant, so lights switch by bones: gems shrink into their mounts, the small lights and gems of a
hoop segment are squashed into the hoop along its axis, the portal grows from a point. Portal and gems are unpainted
emissive materials that take their tones from vertex colours; two sets of brighter arms turn over the portal.
Construct: rails and cradle are the bare base; the pylons and legs rise, the hoop grows segment by segment from the
cradle up both sides and closes at the top, then the lights come on and the portal opens."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import floor, hypot

# ------------------------------------------------------------------ colours and materials
SIL = L(0.76, 0.77, 0.82); SIL_L = L(0.93, 0.93, 0.96); SIL_D = L(0.48, 0.49, 0.58)
PUR = L(0.50, 0.27, 0.64); PUR_L = L(0.66, 0.42, 0.78); PUR_D = L(0.26, 0.15, 0.40)
CHAN = L(0.17, 0.11, 0.30)                                         # dark recesses
P_DEEP = L(0.08, 0.02, 0.22); P_IND = L(0.24, 0.07, 0.50); P_VIO = L(0.52, 0.16, 0.78)
P_MAG = L(0.80, 0.30, 0.92); P_HOT = L(0.96, 0.70, 1.0); P_BLU = L(0.22, 0.30, 0.78)
C_DEEP = L(0.30, 0.08, 0.66); C_MID = L(0.55, 0.22, 0.90); C_HOT = L(0.84, 0.58, 1.0)
PLATE, GLOWM, PORTAL, CRYS, SPARK = range(5)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.3),
    dict(name='Glow', color=L(0.80, 0.42, 1.0), emit=0.7, rough=0.3),          # small lights and inlay lines
    dict(name='Portal', emit=0.6, rough=0.9, coat=0.0, paint=False),          # tones from vertex colours
    dict(name='Crystal', emit=0.55, rough=0.15, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Spark', color=L(1.0, 0.90, 1.0), emit=1.1, rough=0.3),          # the portal's stars
]
X = V((1, 0, 0)); Y = V((0, 1, 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres) and frames
YAW = radians(-18)       # the whole building is turned this far about Z, toward the game camera
TILT = radians(26)       # the portal's axis points this far above the horizon: the hoop leans back
RO, RI = 1.0, 0.655      # the hoop's outer radius and the opening's radius, before RSC
RSC = 1.06               # every hoop measure below is multiplied by this
HD = 0.17                # half depth of the hoop's body along its axis
ZC = 1.125               # height of the hoop's centre
RM = 0.85                # the hoop's middle radius: where the segment bones sit
YS = 1.07                # the pylons and legs stand at local y = +-YS
PZ = 1.16                # height of the pylons' large gems
FX = 1.02                # the feet reach local x = +-FX
AX = V((cos(TILT), 0, sin(TILT)))            # the portal's axis (local)
WV = V((-sin(TILT), 0, cos(TILT)))           # "up" in the hoop's plane (local)
CEN = V((0.02, 0, ZC))
YAWM = Matrix.Rotation(YAW, 4, 'Z')
SIDE = [1]               # +1 or -1: mirrors what is built across the local x-z plane

def G(p):
    """Local point (mirrored when SIDE is -1) to world."""
    p = V(p)
    return YAWM @ V((p.x, p.y * SIDE[0], p.z))

def GD(d):
    """Local direction to world (not mirrored)."""
    return YAWM @ V(d)

def RP(r, a, ax=0.0):
    """Local point of the hoop at radius r, angle a (0 at +Y, pi/2 at the top) and distance ax along the axis."""
    return CEN + (Y * cos(a) + WV * sin(a)) * (r * RSC) + AX * (ax * RSC)

def RDIR(a): return Y * cos(a) + WV * sin(a)
def TDIR(a): return WV * cos(a) - Y * sin(a)

SEGS = []                # (bone, a0, a1): six hoop segments, three up either side from the bottom
for sd, nm in ((1, 'a'), (-1, 'b')):
    for k in range(3):
        SEGS.append(('seg%s%d' % (nm, k), -pi / 2 + sd * k * pi / 3, -pi / 2 + sd * (k + 1) * pi / 3))

def seg_of(a):
    """Name of the hoop segment that holds angle a."""
    a = (a + pi / 2) % (2 * pi) - pi / 2
    return 'sega%d' % min(2, int((a + pi / 2) / (pi / 3))) if a < pi / 2 else 'segb%d' % min(2, int((3 * pi / 2 - a) / (pi / 3)))

# clamps: (angle in degrees, size); irregular, as in the artwork, and clear of the pylons at 0 and 180
CLAMPS = [(29, 0.95), (58, 0.8), (84, 1.2), (115, 1.0), (150, 1.25), (206, 1.05), (237, 0.85), (266, 1.1), (299, 0.8), (332, 0.95)]
STARS = [(0.30, 0.9), (0.44, 2.3), (0.36, 3.6), (0.50, 4.9), (0.22, 5.6)]     # (radius, angle) on the portal

# ------------------------------------------------------------------ bones
def bn(name, head, tail, parent):
    bone(name, G(head), G(tail), parent)

bn('root', (0, 0, 0), (0, 0, 0.1), None)
bn('portal', CEN, CEN + AX * 0.2, 'root')
bn('swirl', CEN, CEN + AX * 0.2, 'portal')
bn('swirl2', CEN, CEN + AX * 0.2, 'portal')
for i, (r, a) in enumerate(STARS):
    bn('star%d' % i, RP(r, a), RP(r, a) + AX * 0.08, 'portal')
for name, a0, a1 in SEGS:
    par = 'root' if name.endswith('0') else name[:-1] + str(int(name[-1]) - 1)
    bn(name, RP(RM, a0), RP(RM, a0) + TDIR(a0) * (0.2 if a1 > a0 else -0.2), par)
    bn('lit' + name[3:], RP(RM, a0), RP(RM, a0) + AX * 0.2, name)
for i, (deg, k) in enumerate(CLAMPS):
    a = radians(deg)
    bn('cg%d' % i, RP(0.865, a, HD + 0.07), RP(0.865, a, HD + 0.17), seg_of(a))
for s, n in ((1, 'L'), (-1, 'R')):
    SIDE[0] = s
    bn('stand' + n, (0, YS, 0), (0, YS, 0.3), 'root')
    bn('sline' + n, (0, YS - 0.02, 0), (0, YS - 0.02, 0.3), 'stand' + n)
    bn('sgem' + n, (0, YS + 0.05, PZ), (0, YS + 0.15, PZ), 'stand' + n)
    for sx, m in ((1, 'f'), (-1, 'r')):
        bn('toe' + n + m, (sx * (FX - 0.10), YS, 0.09), (sx * FX, YS, 0.09), 'stand' + n)
SIDE[0] = 1

# ------------------------------------------------------------------ helpers
def solid(b, verts, faces, mat, bone, smooth=False):
    """A mesh from [(local position, colour)] and index lists; hard-edged unless smooth."""
    b.charts.append([0.3, 0.3, []])
    vs = [b.vert(V(co), col, bone, 0.0) for co, col in verts]
    for f in faces:
        uv = [(0.1 + 0.02 * (i % 3), 0.1 + 0.02 * (i // 3 % 3)) for i in f]
        b.face([vs[i] for i in f], uv, mat, uv)
        b.charts[-1][2][-1].smooth = smooth

def slab(b, o, e1, e2, e3, outline, h0, h1, bone, c_side, c_top=None, mat=PLATE, inset=0.0, rise=0.0):
    """A hard-edged plate: the outline [(u, v)] in the plane through o spanned by e1 and e2, from h0 to h1 along e3;
    with inset > 0 a smaller top face (shrunk by that fraction) stands `rise` higher, which bevels the edge."""
    o, e1, e2, e3 = V(o), V(e1), V(e2), V(e3)
    c_top = c_top or c_side
    m = len(outline)
    cu, cv = sum(u for u, _ in outline) / m, sum(v for _, v in outline) / m
    vs = [(o + e1 * u + e2 * v + e3 * h0, c_side) for u, v in outline]
    vs += [(o + e1 * u + e2 * v + e3 * h1, mix(c_side, c_top, 0.5)) for u, v in outline]
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m - 1, -1, -1))]
    top = m
    if inset:
        vs += [(o + e1 * (u + (cu - u) * inset) + e2 * (v + (cv - v) * inset) + e3 * (h1 + rise), c_top) for u, v in outline]
        fs += [(m + i, m + (i + 1) % m, 2 * m + (i + 1) % m, 2 * m + i) for i in range(m)]
        top = 2 * m
    fs.append(tuple(range(top, top + m)))
    solid(b, vs, fs, mat, bone)

def gem(b, c, along, across, nrm, ln, w, th, bone, seed=0.0):
    """A cut diamond lying on a surface: ln long (half), w wide (half), th thick, with a small table."""
    c, along, across, nrm = V(c), V(along).normalized(), V(across).normalized(), V(nrm).normalized()
    tone = lambda k: mix(mix(C_DEEP, C_MID, hsh(k, seed)), C_HOT, 0.75 * ss(0.55, 1.0, hsh(k, seed, 3)))
    vs = [(c + along * ln, tone(0)), (c + across * w, tone(1)), (c - along * ln, tone(2)), (c - across * w, tone(3))]
    vs += [(c + nrm * th + along * ln * 0.38, C_HOT), (c + nrm * th + across * w * 0.38, tone(5)),
           (c + nrm * th - along * ln * 0.38, tone(6)), (c + nrm * th - across * w * 0.38, C_MID), (c - nrm * th * 0.6, C_DEEP)]
    fs = [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)] + [((i + 1) % 4, i, 8) for i in range(4)]
    solid(b, vs, fs, CRYS, bone)

def hoop(b, prof, a0, a1, n, bone, color, mat=PLATE):
    """Sweeps the closed cross-section prof [(r, ax)] round the hoop's axis from angle a0 to a1 in n steps; the
    cross-section's corners stay sharp, both ends are closed. color is a tuple or fn(i, r, ax, a)."""
    m = len(prof)
    cf = color if callable(color) else (lambda i, r, ax, a: color)
    per = [0.0]
    for i in range(m):
        (r0, x0), (r1, x1) = prof[i], prof[(i + 1) % m]
        per.append(per[-1] + hypot(r1 - r0, x1 - x0))
    rmax = max(r for r, _ in prof)
    W = abs(a1 - a0) * rmax
    b.charts.append([W, per[-1], []])
    vs = []
    for i, (r, ax) in enumerate(prof):
        row = []
        for j in range(n + 1):
            a = a0 + (a1 - a0) * j / n
            row.append(b.vert(RP(r, a, ax), cf(i, r, ax, a), bone, 0.0))
        vs.append(row)
    for i in range(m):
        i1 = (i + 1) % m
        for j in range(n):
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j + 1], vs[i1][j + 1], vs[i1][j]), uv, mat, uv)
            b.bm.edges.get((vs[i][j], vs[i][j + 1])).smooth = False
    rmin, xmin = min(r for r, _ in prof), min(x for _, x in prof)
    for j in (0, n):
        b.charts.append([rmax - rmin, max(x for _, x in prof) - xmin, []])
        uv = [(r - rmin, x - xmin) for r, x in prof]
        b.face([vs[i][j] for i in range(m)], uv, mat, uv)
        b.charts[-1][2][-1].smooth = False

# ------------------------------------------------------------------ the hoop
CA = sorted(radians(d) for d, _ in CLAMPS)

def plate_tone(a, seed):
    """Silver with a tone per plate; the plates end under the clamps."""
    a = a % (2 * pi)
    k = sum(1 for c in CA if c < a)
    h = hsh(k, seed)
    return mix(mix(SIL, SIL_D, 0.5 * ss(0.45, 0.0, h)), SIL_L, 0.65 * ss(0.55, 1.0, h))

def ring(b):
    def core(i, r, ax, a):
        if r > 0.9:                                   # the outer face between the rims: dark, with a starry mottle
            h = hsh(round(a * 23), round(ax * 40))
            return mix(mix(PUR_D, CHAN, 0.6), P_VIO, 0.5 * ss(0.72, 1.0, h))
        return mix(PUR, PUR_L, 0.35 * hsh(round(a * 9), 2))
    for name, a0, a1 in SEGS:
        n = 12
        # body: purple faces, dark outer face
        hoop(b, [(0.70, -HD), (0.70, HD), (0.955, HD), (0.975, HD - 0.03), (0.975, -HD + 0.03), (0.955, -HD)], a0, a1, n, name, core)
        # the raised silver band on the front and on the back face, with a chamfer
        for sg in (1, -1):
            hoop(b, [(0.795, sg * (HD - 0.01)), (0.795, sg * (HD + 0.028)), (0.812, sg * (HD + 0.045)), (0.908, sg * (HD + 0.045)),
                     (0.925, sg * (HD + 0.028)), (0.925, sg * (HD - 0.01))], a0, a1, n, name,
                 lambda i, r, ax, a, sg=sg: mix(plate_tone(a, 3 + sg), SIL_D, 0.5 if i in (0, 1, 5) else 0.0))
            # a silver rim along either edge of the outer face
            hoop(b, [(0.94, sg * 0.085), (1.0, sg * 0.085), (1.0, sg * (HD + 0.01)), (0.985, sg * (HD + 0.03)), (0.955, sg * (HD + 0.03))],
                 a0, a1, n, name, lambda i, r, ax, a, sg=sg: plate_tone(a + 0.2, 6 + sg))
        hoop(b, [(0.95, -0.035), (0.992, -0.035), (0.992, 0.035), (0.95, 0.035)], a0, a1, n, name, mix(PUR, PUR_L, 0.3))   # middle stripe
        # the dark liner round the opening, with a lilac lip toward the portal
        hoop(b, [(RI, -0.09), (RI, 0.09), (0.675, HD - 0.025), (0.715, HD + 0.012), (0.735, HD + 0.012), (0.735, -HD - 0.012),
                 (0.715, -HD - 0.012), (0.675, -HD + 0.025)], a0, a1, n, name,
             lambda i, r, ax, a: mix(PUR_D, CHAN, 0.5) if r > 0.66 else mix(PUR, P_MAG, 0.35))

def clamps(b):
    for i, (deg, k) in enumerate(CLAMPS):
        a = radians(deg)
        bn_ = seg_of(a)
        rd, tg = RDIR(a), TDIR(a)
        w = 0.102 * k
        tone = mix(SIL, SIL_L, 0.25 + 0.5 * hsh(i, 9))
        # the shield on the front face: pointed toward the portal, reaching over the rim
        front = [(0.0, 0.672), (w * 0.95, 0.775), (w, 0.97), (w * 0.72, 1.062), (-w * 0.72, 1.062), (-w, 0.97), (-w * 0.95, 0.775)]
        slab(b, CEN, tg, rd * RSC, AX * RSC, front, HD - 0.02, HD + 0.075, bn_, mix(tone, SIL_D, 0.45), mix(tone, SIL_L, 0.5), inset=0.24, rise=0.022)
        # the bracket over the outer face, and a shorter shield on the back
        over = [(-w * 0.72, -HD - 0.07), (w * 0.72, -HD - 0.07), (w * 0.72, HD + 0.07), (-w * 0.72, HD + 0.07)]
        slab(b, CEN, tg, AX * RSC, rd * RSC, over, 0.96, 1.045, bn_, mix(tone, SIL_D, 0.3), tone, inset=0.16, rise=0.02)
        back = [(0.0, 0.80), (w * 0.9, 0.87), (w * 0.72, 1.062), (-w * 0.72, 1.062), (-w * 0.9, 0.87)]
        slab(b, CEN, tg, rd * RSC, -AX * RSC, back, HD - 0.02, HD + 0.065, bn_, mix(tone, SIL_D, 0.45), tone, inset=0.2, rise=0.015)
        # purple lugs where the clamp grips the band
        for sg in (1, -1):
            lug = [(sg * w * 0.9, 0.80), (sg * (w + 0.05), 0.82), (sg * (w + 0.05), 0.90), (sg * w * 0.9, 0.92)]
            slab(b, CEN, tg, rd * RSC, AX * RSC, lug if sg > 0 else lug[::-1], HD - 0.02, HD + 0.058, bn_, PUR_D, PUR)
        # the diamond: long along the radius
        gem(b, RP(0.868, a, HD + 0.092), rd, tg, AX, 0.125 * k, 0.06 * k, 0.034, 'cg%d' % i, i * 1.7)

def lights(b):
    """Small diamonds on the silver band between the clamps and lilac slot lights on the purple band, on both faces."""
    m = len(CA)
    for i in range(m):
        a0, a1 = CA[i], CA[(i + 1) % m] + (2 * pi if i == m - 1 else 0)
        mids = [(a0 + a1) / 2] if a1 - a0 < 0.85 else [a0 + (a1 - a0) * 0.3, a0 + (a1 - a0) * 0.7]
        for a in mids:
            lb = 'lit' + seg_of(a)[3:]
            for sg in (1, -1):
                gem(b, RP(0.86, a, sg * (HD + 0.046)), TDIR(a), RDIR(a), AX * sg, 0.05, 0.036, 0.018, lb, i + sg)
        na = max(2, round((a1 - a0 - 0.30) / 0.13))
        for j in range(na):
            a = a0 + 0.15 + (a1 - a0 - 0.30) * (j + 0.5) / na
            lb = 'lit' + seg_of(a)[3:]
            lw = 0.022 + 0.014 * hsh(i, j)
            for sg in (1, -1):
                o = [(-lw, 0.752), (lw, 0.752), (lw, 0.776), (-lw, 0.776)]
                slab(b, CEN, TDIR(a), RDIR(a) * RSC, AX * (sg * RSC), o, HD - 0.01, HD + 0.007, lb, (0, 0, 0), mat=GLOWM)

# ------------------------------------------------------------------ the portal
RPORT = 0.70

def lens(r): return 0.022 + 0.06 * ss(0.0, 0.6, r)      # the portal's surface: a shallow bowl on either face

def portal_tone(r, a):
    u = r / RPORT
    arms = 0.5 + 0.5 * sin(3 * a - 9 * u ** 0.8)
    c = mix(P_DEEP, P_IND, ss(0.10, 0.50, u))
    c = mix(c, P_VIO, 0.85 * arms * ss(0.22, 0.62, u))
    c = mix(c, P_BLU, 0.35 * ss(0.7, 1.0, sin(2 * a - 7 * u + 2.0)) * ss(0.3, 0.5, u) * ss(0.9, 0.7, u))
    c = mix(c, P_MAG, ss(0.55, 0.95, u) * (0.55 + 0.45 * sin(2.5 * a - 6 * u + 1.0) ** 2))
    c = mix(c, P_IND, 0.45 * ss(0.5, 0.9, hsh(round(a * 5), round(u * 8))) * ss(0.3, 0.6, u) * ss(0.95, 0.8, u))
    return mix(c, P_HOT, 0.6 * ss(0.86, 1.0, u) * (0.3 + 0.7 * hsh(round(a * 9), 4)))

def portal(b):
    """A closed lens: the same vortex on the front and on the back, joined at the edge inside the liner."""
    bn_ = 'portal'
    m = 44
    us = (0.10, 0.20, 0.31, 0.42, 0.53, 0.64, 0.75, 0.85, 0.93)
    b.charts.append([1.5, 1.5, []])
    def ring_(u, sg):
        out = []
        for j in range(m):
            a = 2 * pi * j / m - sg * 0.9 * (1 - u)       # the inner rows are turned: the mesh itself spirals
            r = u * RPORT
            out.append((b.vert(RP(r, a, sg * lens(r) if u < 1 else 0.0), portal_tone(r, a * sg), bn_, 0.0),
                        (0.75 + r * cos(a), 0.75 + r * sin(a))))
        return out
    edge_ring = ring_(1.0, 0)
    for sg in (1, -1):
        rings = [ring_(u, sg) for u in us] + [edge_ring]
        c = (b.vert(RP(0, 0, sg * lens(0)), P_DEEP, bn_, 0.0), (0.75, 0.75))
        for j in range(m):
            q = [c, rings[0][j], rings[0][(j + 1) % m]]
            b.face([v for v, _ in q], [t for _, t in q], PORTAL, [t for _, t in q])
            for r0, r1 in zip(rings, rings[1:]):
                q = [r0[j], r1[j], r1[(j + 1) % m], r0[(j + 1) % m]]
                b.face([v for v, _ in q], [t for _, t in q], PORTAL, [t for _, t in q])
    # arms that turn over the lens (both faces on one bone: it is the same vortex seen from behind)
    def arm(bone_, a0, a1, r0, r1, w, c0, c1, lift):
        for sg in (1, -1):
            pts = []
            for i in range(13):
                t = i / 12
                r, a = r0 + (r1 - r0) * t, a0 + (a1 - a0) * t
                pts.append(RP(r, a, sg * (lens(r) + lift)))
            b.tube(pts, [(max(0.003, w * sin(pi * t / 12) ** 0.7), 0.004) for t in range(13)], bone_,
                   lambda t, th, co: mix(c0, c1, sin(pi * t) ** 1.5), n=6, up=AX, mat=PORTAL, capk=0.3)
    for k in range(3):
        a = k * 2 * pi / 3
        arm('swirl', a + 2.4, a + 0.2, 0.26, 0.64, 0.045, P_IND, mix(P_VIO, P_MAG, 0.35), 0.008)
        arm('swirl', a + 3.3, a + 1.9, 0.44, 0.63, 0.016, P_VIO, mix(P_MAG, P_HOT, 0.35), 0.012)
        arm('swirl', a + 1.6, a + 0.5, 0.36, 0.56, 0.016, P_IND, mix(P_BLU, P_VIO, 0.4), 0.011)
    for k in range(2):
        a = k * pi
        arm('swirl2', a + 3.2, a + 0.4, 0.07, 0.36, 0.04, P_DEEP, mix(P_IND, P_VIO, 0.5), 0.014)
        arm('swirl2', a + 3.9, a + 2.2, 0.20, 0.46, 0.013, P_VIO, P_MAG, 0.018)
    for i, (r, a) in enumerate(STARS):   # four-pointed stars
        s = 0.018 + 0.012 * hsh(i, 1)
        for sg in (1, -1):
            c = RP(r, a, sg * (lens(r) + 0.02))
            for d in (Y, WV):
                b.blob(c, d * s, 0.006, 0.004, 'star%d' % i, (0, 0, 0), up=AX, n=4, k=3, mat=SPARK)

# ------------------------------------------------------------------ the cradle
LEG = [(0.06, 1.16), (0.13, 0.84), (0.28, 0.54), (0.50, 0.31), (0.74, 0.16), (0.93, 0.095)]     # a leg's centre line (x, z)
LEGR = [(0.10, 0.19), (0.105, 0.17), (0.11, 0.14), (0.112, 0.115), (0.115, 0.098), (0.12, 0.09)]   # (half width in y, half thickness)

def leg_path(sx, k=12):
    """The smoothed centre line of the front (sx = 1) or rear leg: points, outward normals, radii."""
    pts = cr([V((sx * x, YS, z)) for x, z in LEG], k)
    rad = cr([V(r) for r in LEGR], k)
    nrm = []
    for i in range(len(pts)):
        tg = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up = V((sx, 0, 1)).normalized()
        nrm.append((up - tg * up.dot(tg)).normalized())
    return pts, nrm, rad

def stand(b, n):
    bn_, ln_, gm = 'stand' + n, 'sline' + n, 'sgem' + n
    for sx, m in ((1, 'f'), (-1, 'r')):
        pts, nrm, rad = leg_path(sx)
        up = V((sx, 0, 1))
        body = lambda t, th, co: mix(mix(SIL, SIL_D, 0.55 * ss(0.3, -0.9, sin(th))), SIL_L, 0.6 * ss(0.75, 1.0, abs(cos(th))))
        b.tube(pts, rad, bn_, body, n=16, up=up, e=5, capk=0.05)
        # the violet inlay along the leg's back (seen from above) and along its outer face, each with a glowing line
        ins = range(2, len(pts) - 1)
        b.tube([pts[i] + nrm[i] * (rad[i][1] - 0.012) for i in ins], [(rad[i][0] * 0.58, 0.02) for i in ins], bn_,
               lambda t, th, co: mix(PUR_D, PUR, 0.5 + 0.5 * sin(t * 9)), n=8, up=up, e=5, capk=0.3)
        b.tube([pts[i] + nrm[i] * (rad[i][1] + 0.006) for i in ins[1:-1]], [(0.02, 0.008)] * (len(ins) - 2), ln_, (0, 0, 0), n=6, up=up, mat=GLOWM, capk=0.5)
        b.tube([pts[i] + Y * (rad[i][0] - 0.01) for i in ins], [(0.018, rad[i][1] * 0.5) for i in ins], bn_, mix(PUR_D, CHAN, 0.4), n=8, up=up, e=5, capk=0.3)
        b.tube([pts[i] + Y * (rad[i][0] + 0.008) for i in ins[1:-1]], [(0.006, 0.014)] * (len(ins) - 2), ln_, (0, 0, 0), n=6, up=up, mat=GLOWM, capk=0.5)
        # silver cuffs across the leg
        for i in (3, 7):
            b.tube([pts[i] - (pts[i + 1] - pts[i]).normalized() * 0.022, pts[i] + (pts[i + 1] - pts[i]).normalized() * 0.022],
                   [(rad[i][0] + 0.012, rad[i][1] + 0.012)] * 2, bn_, mix(SIL, SIL_L, 0.5), n=16, up=up, e=5, capk=0.1)
        # the foot: a wedge block with a glowing trapezoid toe
        o = V((sx * (FX - 0.17), YS, 0))
        prof = [(-0.135, 0.0), (0.135, 0.0), (0.135, 0.11), (0.105, 0.20), (-0.105, 0.20), (-0.135, 0.11)]
        slab(b, o, Y, Z, X * sx, prof if sx > 0 else prof[::-1], 0.0, 0.15, bn_, mix(SIL, SIL_D, 0.35), mix(SIL, SIL_L, 0.5), inset=0.22, rise=0.02)
        toe = [(-0.08, 0.035), (0.08, 0.035), (0.06, 0.155), (-0.06, 0.155)]
        o = V((sx * (FX - 0.012), YS, 0))
        vs = [(o + Y * u + Z * v, mix(C_DEEP, C_MID, hsh(u, v, sx))) for u, v in toe]
        vs += [(o + Y * u * 0.6 + Z * (0.09 + (v - 0.09) * 0.6) + X * sx * 0.014, mix(C_MID, C_HOT, 0.3 + 0.5 * hsh(v, u))) for u, v in toe]
        solid(b, vs, [(4, 5, 6, 7)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)], CRYS, 'toe' + n + m)
        # a diamond on the leg's outer face above the foot
        i = 8
        tg = (pts[i + 1] - pts[i - 1]).normalized()
        slab(b, pts[i] + Y * (rad[i][0] - 0.01), tg, nrm[i], Y, [(0.14, 0), (0, 0.075), (-0.14, 0), (0, -0.075)] if sx > 0 else [(0.14, 0), (0, -0.075), (-0.14, 0), (0, 0.075)],
             0.0, 0.03, bn_, mix(SIL, SIL_D, 0.3), SIL_L, inset=0.2, rise=0.01)
        gem(b, pts[i] + Y * (rad[i][0] + 0.032), tg, nrm[i], Y, 0.10, 0.05, 0.028, gm, 30 + sx)
    # the pylon: a pointed post where the legs meet, with the large gem on its outer face
    zr = [(0.56, (0.03, 0.03)), (0.74, (0.09, 0.16)), (1.02, (0.105, 0.21)), (1.30, (0.10, 0.18)), (1.56, (0.07, 0.11)), (1.76, (0.02, 0.025))]
    b.tube([(0, YS, z) for z, _ in zr], [r for _, r in zr], bn_,
           lambda t, th, co: mix(mix(SIL, SIL_D, 0.5 * ss(0.6, 0.2, abs(cos(th)))), SIL_L, 0.6 * ss(0.85, 1.0, abs(sin(2 * th)))), n=12, up=X, e=3.2, capk=0.3)
    b.tube([(0, YS, z) for z in (0.70, 0.90, 1.12, 1.34)], [(0.112, 0.07), (0.122, 0.10), (0.122, 0.10), (0.112, 0.07)], bn_, mix(PUR_D, PUR, 0.5), n=10, up=X, e=3, capk=0.3)
    slab(b, (0, YS + 0.085, PZ), Z, X, Y, [(0.34, 0), (0.12, 0.12), (-0.15, 0.12), (-0.31, 0), (-0.15, -0.12), (0.12, -0.12)], 0.0, 0.04, bn_,
         mix(SIL, SIL_D, 0.3), SIL_L, inset=0.18, rise=0.012)
    # the large gem: a long hexagon
    c = V((0, YS + 0.132, PZ))
    hexo = [(0.27, 0), (0.10, 0.088), (-0.12, 0.088), (-0.25, 0), (-0.12, -0.088), (0.10, -0.088)]
    vs = [(c + Z * u + X * v, mix(C_DEEP, C_MID, hsh(u, v, 1))) for u, v in hexo]
    vs += [(c + Z * u * 0.5 + X * v * 0.5 + Y * 0.035, mix(C_MID, C_HOT, 0.2 + 0.5 * hsh(v, u, 2))) for u, v in hexo]
    solid(b, vs, [tuple(range(6, 12))] + [(i, (i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)], CRYS, gm)
    # the trunnion between pylon and hoop, and a brace from the rear leg up to the hoop's back
    b.tube([(0.02, YS - 0.20, ZC), (0.02, YS - 0.02, ZC)], [(0.12, 0.12)] * 2, bn_, mix(PUR_D, PUR, 0.3), n=10, up=AX, e=3, capk=0.1)
    p0, p1 = V((-0.56, YS - 0.04, 0.26)), RP(0.90, radians(-33), -HD - 0.02)
    b.tube([p0, p0.lerp(p1, 0.5) + V((-0.03, 0, 0.05)), p1], [(0.055, 0.07), (0.05, 0.06), (0.055, 0.07)], bn_,
           lambda t, th, co: mix(SIL_D, SIL, 0.5 + 0.5 * cos(th)), n=10, up=Y, e=4, k=6, capk=0.1)

def base(b):
    """The bare base: a curved rail on the ground between the front feet and one between the rear feet, and the
    saddle under the hoop's lowest point."""
    for sx in (1, -1):
        pts = [V((sx * xx, yy, 0.055)) for xx, yy in ((FX - 0.1, -YS + 0.05), (0.78, -0.62), (0.70, 0.0), (0.78, 0.62), (FX - 0.1, YS - 0.05))]
        b.tube(pts, [(0.075, 0.055)] * 5, 'root', lambda t, th, co: mix(mix(SIL_D, SIL, ss(-0.2, 0.6, sin(th))), SIL_L, 0.5 * ss(0.8, 1.0, sin(th))),
               n=10, up=Z, e=5, k=14, capk=0.1)
        b.tube([p + Z * 0.05 for p in cr(pts, 14)[2:-2]], [(0.03, 0.012)] * 10, 'root', mix(PUR_D, PUR, 0.4), n=6, up=Z, e=4, capk=0.3)
    bot = RP(RM, -pi / 2)
    sad = [(-0.28, 0.0), (0.28, 0.0), (0.28, 0.12), (0.18, bot.z + 0.03), (-0.18, bot.z + 0.03), (-0.28, 0.12)]
    slab(b, (bot.x - 0.17, 0, 0), Y, Z, X, sad, 0.0, 0.40, 'root', mix(SIL_D, PUR_D, 0.3), mix(SIL, SIL_D, 0.3), inset=0.15, rise=0.02)
    b.tube([(bot.x + 0.15, 0, 0.05), (0.73, 0, 0.05)], [(0.09, 0.05)] * 2, 'root', mix(SIL_D, SIL, 0.5), n=8, up=Z, e=5, capk=0.1)
    b.tube([(bot.x - 0.1, 0, 0.05), (-0.73, 0, 0.05)], [(0.09, 0.05)] * 2, 'root', mix(SIL_D, SIL, 0.5), n=8, up=Z, e=5, capk=0.1)

def build(b):
    orig = b.vert
    b.vert = lambda co, color, bone_, t: orig(G(co), color, bone_, t)     # everything is modelled in the local frame
    base(b)
    ring(b)
    clamps(b)
    lights(b)
    portal(b)
    for s, n in ((1, 'L'), (-1, 'R')):
        SIDE[0] = s
        stand(b, n)
    SIDE[0] = 1

# ------------------------------------------------------------------ clips
NS = ('L', 'R')
SEGN = [s[0] for s in SEGS]
LITN = ['lit' + s[3:] for s in SEGN]
CGN = ['cg%d' % i for i in range(len(CLAMPS))]
STARN = ['star%d' % i for i in range(len(STARS))]
TOES = ['toe' + n + m for n in NS for m in 'fr']
TURNED = ['swirl', 'swirl2']
SCALED = SEGN + LITN + CGN + STARN + TOES + ['portal'] + [p + n for n in NS for p in ('stand', 'sline', 'sgem')]
AXW = GD(AX)
OFF = (0.02, 0.02, 0.02)

def uni(s): return (s, s, s)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['swirl'] = (Matrix.Rotation(-2 * pi / 3 * f / IDLE, 4, AXW),)      # the vortex turns: the outer arms slowly, the inner ones faster
    fk['swirl2'] = (Matrix.Rotation(-pi * f / IDLE, 4, AXW),)
    sc['portal'] = uni(1 + 0.012 * sin(w))
    order = sorted(range(len(CLAMPS)), key=lambda i: CLAMPS[i][0])
    for k, i in enumerate(order):                             # a pulse runs round the hoop's diamonds
        ph = k * 2 * pi / len(order)
        sc['cg%d' % i] = uni(1 + 0.22 * max(0.0, cos(w - ph)) ** 3 - 0.22 * max(0.0, cos(ph)) ** 3)
    for k, n in enumerate(NS):                                # the pylons' gems breathe in turn
        sc['sgem' + n] = uni(1 + 0.07 * sin(w + k * pi))
    for k, n in enumerate(STARN):                             # stars twinkle
        sc[n] = uni(0.55 + 0.75 * (0.5 + 0.5 * cos(w * (1 + k % 2) + k * 1.9)) ** 2)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(NS):
        sc['stand' + n] = (1.0, curve([(1 + 4 * k, 0.02, 's'), (16 + 4 * k, 1.0, 'o')], f), 1.0)    # pylons and legs rise
        sc['sline' + n] = uni(curve([(44 + 3 * k, 0.8, 's'), (48 + 3 * k, 1.0, 'o')], f))           # the inlay lines surface
        sc['sgem' + n] = on(f, 47 + 3 * k)
        for j, m in enumerate('fr'):
            sc['toe' + n + m] = on(f, 50 + 2 * k + j)
    for name in SEGN:                                         # the hoop grows up both sides from the saddle and closes
        k, late = int(name[-1]), 2 if name[3] == 'b' else 0
        sc[name] = OFF if f < 14 + late + 9 * k else uni(grow(f, 14 + late + 9 * k, 11))
        s = curve([(47 + 3 * k + late, 0.02, 's'), (50 + 3 * k + late, 1.0, 'o')], f)       # its small lights rise out of it
        sc['lit' + name[3:]] = (1.0, s, 1.0)
    for i, (deg, _) in enumerate(CLAMPS):                     # the diamonds light from the bottom upward
        h = 0.5 - 0.5 * sin(radians(deg))
        sc['cg%d' % i] = on(f, 58 - 8 * h)
    sc['portal'] = OFF if f < 50 else uni(curve([(50, 0.02, 's'), (65, 1.04, 'o'), (70, 1.0, 's')], f))   # the portal opens last
    fk['swirl'] = (Matrix.Rotation(curve([(50, 2.0, 's'), (72, 0.0, 'o')], f), 4, AXW),)
    fk['swirl2'] = (Matrix.Rotation(curve([(50, 3.0, 's'), (72, 0.0, 'o')], f), 4, AXW),)
    for k, n in enumerate(STARN):
        sc[n] = OFF if f < 62 else on(f, 64 + k)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

NOTE = ('The swirling portal and the glowing violet diamonds stay exactly as rendered: keep their shapes and paint nothing over them. '
        'Keep the hoop, every clamp and every leg exactly where the render shows it and add no parts.')
UNIT = dict(
    slug='phase_gate_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/phase_gate_dome_idle.png',
    describe='an alien psionic phase gate: a large heavy hoop of polished silver plates with purple bands, a dark violet inner liner with small glowing lilac lights and striped silver and violet rims, gripped at irregular intervals by pointed silver clamps that each hold a glowing violet diamond, leaning back in a cradle around a swirling violet and indigo portal vortex; on either flank a pointed silver pylon with a large glowing violet gem, from which heavy curved silver legs with violet inlays sweep forward and backward to feet with glowing violet toes, joined by curved silver rails on the ground',
    paint_style='smooth polished silver-white alien metal plates with bevelled edges, soft lilac reflections and fine engraved panel lines, purple metal bands, dark violet recessed channels and inlays, glowing violet diamond gems and a glowing violet portal. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
