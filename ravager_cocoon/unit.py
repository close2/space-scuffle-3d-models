"""Mortar Stag Cocoon (slug ravager_cocoon, sylvan_swarm): the immobile morph stage in which a Bombardier
Rhino-Beetle remakes itself into a Mortar Stag. A beetle crouching under a swollen husk of polygonal carapace
plates with glowing bile in the seams, a hollow wooden stump (the future mortar) growing out of the rear, the first
antlers pushing out over the collar plate, roots, moss and dripping bile. No Walk, no Attack: clips Idle (loop) and
Hatch.
Run: ../kit/unit.sh ravager_cocoon nopaint stills quick

The husk is a glowing inner body (`core`) covered by separate plates, dealt by azimuth to four bones `p0`..`p3`,
so the Hatch clip can throw them off; the stump, the antlers, the head and the two fore claws have their own bones."""
import sys, os, random
from math import atan2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inside
from inside import noise, sm, lerp, flat, veins

# ------------------------------------------------------------------ colours and materials
PL = L(0.24, 0.54, 0.36); PL_L = L(0.52, 0.76, 0.50); PL_D = L(0.10, 0.27, 0.22); PLUM = L(0.50, 0.38, 0.42)
RIMC = L(0.86, 0.54, 0.24); RIM_D = L(0.46, 0.28, 0.16)
BARK = L(0.60, 0.42, 0.24); BARK_L = L(0.80, 0.60, 0.36); BARK_D = L(0.34, 0.23, 0.15); HOLE = L(0.10, 0.07, 0.05)
MOSS = L(0.50, 0.66, 0.16); MOSS_L = L(0.72, 0.84, 0.26)
HORN_D = L(0.22, 0.15, 0.14); HORN_M = L(0.44, 0.27, 0.18); HORN_L = L(0.95, 0.62, 0.28)
SEG = L(0.20, 0.46, 0.24); SEG_L = L(0.34, 0.58, 0.28); SEG_D = L(0.09, 0.24, 0.16)
BILE = L(0.36, 0.95, 0.16); BILE_L = L(0.80, 1.0, 0.45); BILE_D = L(0.10, 0.34, 0.12)
BELLYC = L(0.36, 0.26, 0.20); BELLY_D = L(0.20, 0.15, 0.13)
LEG = L(0.26, 0.50, 0.40); LEG_L = L(0.50, 0.70, 0.54); LEG_D = L(0.13, 0.26, 0.24)

MATS = [
    dict(name='Chitin', rough=0.34, coat=0.6),
    dict(name='Glowskin', rough=0.45, coat=0.2, emit=0.25),
    dict(name='Glow', rough=0.3, coat=0.5, emit=0.8),      # vertex colours, so the orbs and knots take paint
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Bark', rough=0.7, coat=0.05),
    dict(name='Horn', rough=0.30, coat=0.5),
    # the inner side of the husk plates: no paint view sees it, its atlas texels are written by TEXELS below
    dict(name='Lining', rough=0.4, coat=0.5, emit=0.15, paint=False),
]
CHITIN, GLOWSKIN, GLOW, LEAF, BARKM, HORNM, LININGM = range(7)

# ------------------------------------------------------------------ husk layout
C = V((-0.22, 0.0, 0.95))
RX, RY, RZ = 1.02, 0.86, 0.74
NG = 4

def nrm_at(p):
    d = p - C
    return V((d.x / RX ** 2, d.y / RY ** 2, d.z / RZ ** 2)).normalized()

def D(d, o=0.0):
    """Point of the husk in unit-sphere direction d, lifted o off the surface."""
    p = C + V((RX * d.x, RY * d.y, RZ * d.z))
    return p + nrm_at(p) * o

def sph(az, phi):
    return V((sin(phi) * cos(az), sin(phi) * sin(az), cos(phi)))

def E(az, phi, o=0.0):
    """Point of the husk at azimuth az and polar angle phi (0 = top), both in degrees."""
    return D(sph(radians(az), radians(phi)), o)

def grp(az):
    """Plate bone for an azimuth in degrees: p0 faces the game camera (front right), then counter-clockwise."""
    return 'p%d' % (int(((az + 90) % 360) / 90) % NG)

def g_az(i):
    return -45 + 90 * i

# (azimuth, polar angle, angular radius in degrees, corners, turn, tint)
PLATES = [
    (0, 36, 25, 6, 0.3, 0.6), (-68, 30, 24, 5, 0.9, 0.3), (68, 30, 24, 5, 0.2, 0.8),
    (-28, 72, 26, 6, 0.5, 0.9), (28, 72, 26, 6, 0.1, 0.4), (-80, 70, 27, 6, 0.0, 0.5), (80, 70, 27, 6, 0.7, 0.2),
    (-130, 66, 26, 5, 0.4, 0.7), (130, 66, 26, 5, 0.6, 0.6), (180, 80, 26, 6, 0.2, 0.3),
    (-54, 106, 22, 5, 0.8, 0.2), (54, 106, 22, 5, 0.3, 0.7), (-105, 106, 23, 5, 0.1, 0.8), (105, 106, 23, 5, 0.5, 0.4),
    (-153, 108, 22, 5, 0.6, 0.5), (153, 108, 22, 5, 0.9, 0.3),
]
PDIR = [(sph(radians(a), radians(p)), radians(r)) for a, p, r, *_ in PLATES]
HOT = [sph(radians(a), radians(p)) for a, p in ((-48, 52), (-12, 56), (-100, 90), (40, 50), (110, 88), (-150, 86))]

def poly(th, ns, rot):
    """Outline of a regular polygon with ns corners (1 at a corner), slightly rounded."""
    w = 2 * pi / ns
    a = ((th - rot * w) % w) - w / 2
    return min(1.0, cos(w / 2) / cos(a) + 0.04)

def plate(b, az, phi, rad, ns, rot, tint):
    n0 = sph(radians(az), radians(phi))
    ex = Z.cross(n0).normalized()
    ey = n0.cross(ex)
    R = radians(rad)
    bone_ = grp(az)
    NS = 3 * ns
    b.charts.append([2 * R, 2 * R, []])
    base = mix(mix(PL, PLUM, 0.55 * tint), PL_L, 0.25 * (1 - tint))

    def mk(rr, th, lift, ring):
        rho = R * rr * poly(th, ns, rot)
        d = n0 * cos(rho) + (ex * cos(th) + ey * sin(th)) * sin(rho)
        p = D(d, lift)
        lit = ss(-0.5, 0.9, nrm_at(p).dot(V((0.35, -0.45, 0.82))))
        c = mix(mix(PL_D, base, 0.35 + 0.65 * lit), PL_L, 0.45 * lit * (0.5 + 0.5 * sin(9 * p.x + 7 * p.z + 5 * tint)))
        blot = sin(13 * p.x + 5 * tint * 9) * sin(11 * p.y + 3) * sin(12 * p.z + 7 * tint)
        c = mix(c, mix(RIM_D, RIMC, lit), 0.40 * ss(0.15, 0.6, blot))      # rusty patches
        if ring == 1:
            c = mix(c, mix(RIM_D, RIMC, lit), 0.35)
        elif ring == 2:
            c = mix(mix(c, PL_L, 0.4), RIMC, 0.45)                 # the bevel catches the light
        elif ring == 3:
            c = mix(RIM_D, RIMC, 0.25 + 0.75 * lit)
        elif ring == 4:
            c = RIM_D
        return b.vert(p, c, bone_, rr), (0.5 + 0.5 * rr * cos(th), 0.5 + 0.5 * rr * sin(th))
    c0 = mk(0.0, 0.0, 0.105, 0)
    prof = ((0.50, 0.10, 0), (0.80, 0.092, 1), (0.92, 0.07, 2), (1.0, 0.03, 3), (1.0, -0.045, 4))
    rings = [[mk(rr, 2 * pi * s / NS, lift, k) for s in range(NS)] for rr, lift, k in prof]

    def f(vs):
        b.face([v[0] for v in vs], [(v[1][0] * 2, v[1][1] * 2) for v in vs], CHITIN, [(v[1][0] * 2 * R, v[1][1] * 2 * R) for v in vs])
    for s in range(NS):
        f([c0, rings[0][s], rings[0][(s + 1) % NS]])
        for r in range(len(rings) - 1):
            f([rings[r][s], rings[r + 1][s], rings[r + 1][(s + 1) % NS], rings[r][(s + 1) % NS]])

NEW = []    # charts added after the paint was baked: build() tucks them into empty atlas space
PART = {}   # vertex index ranges: core, core1, thr, thr1

def lining(b, az, phi, rad, ns, rot):
    """The inner side of a plate: a shallower sheet just under it, so a thrown-off plate shows a wet membrane
    instead of the back of its own paint."""
    n0 = sph(radians(az), radians(phi))
    ex = Z.cross(n0).normalized()
    ey = n0.cross(ex)
    R = radians(rad)
    NS = 2 * ns
    b.charts.append([2 * R, 2 * R, []])
    NEW.append(b.charts[-1])

    def mk(rr, th, lift):
        rho = R * rr * poly(th, ns, rot)
        d = n0 * cos(rho) + (ex * cos(th) + ey * sin(th)) * sin(rho)
        return b.vert(D(d, lift), mix(L(0.62, 0.66, 0.36), L(0.16, 0.22, 0.12), ss(0.6, 1.0, rr)), grp(az), rr), \
            (0.5 + 0.5 * rr * cos(th), 0.5 + 0.5 * rr * sin(th))
    c0 = mk(0.0, 0.0, 0.085)
    rings = [[mk(rr, 2 * pi * s / NS, lift) for s in range(NS)] for rr, lift in ((0.5, 0.08), (0.82, 0.066), (0.97, 0.018))]

    def f(vs):
        b.face([v[0] for v in vs], [(v[1][0] * 2, v[1][1] * 2) for v in vs], LININGM, [(v[1][0] * 2 * R, v[1][1] * 2 * R) for v in vs])
    for s in range(NS):
        f([c0, rings[0][(s + 1) % NS], rings[0][s]])
        for r in range(len(rings) - 1):
            f([rings[r][s], rings[r][(s + 1) % NS], rings[r + 1][(s + 1) % NS], rings[r + 1][s]])

def threads(b):
    """Strings of bile between the body and the plates: short and hidden under the plates, drawn out long when the
    husk bursts (one end follows the plate's bone, the other the body)."""
    PART['thr'] = len(b.bm.verts)
    for j in (0, 3, 5, 7, 10, 12, 4):
        az, phi, rad = PLATES[j][:3]
        for da, dp in ((0.35, -0.25), (-0.3, 0.3)) if j == 3 else ((0.2, 0.2),):
            a = E(az + rad * da, phi + rad * dp, 0.07)
            e = E(az + rad * da * 0.4, phi + rad * dp * 0.4, 0.0)
            g = grp(az)
            b.tube([a, a.lerp(e, 0.5), e], [0.014, 0.006, 0.020], lambda t, co, g=g: [(g, 1 - t), ('core', t)],
                   lambda t, th, co: mix(BILE_D, BILE, 0.35 + 0.3 * sin(9 * t)), n=3, mat=LININGM, capk=0.3)
            NEW.append(b.charts[-1])
    PART['thr1'] = len(b.bm.verts)

def inner(t, th, co):
    """The body under the plates: dark wet green in the seams, glowing bile where it wells up and under the plates."""
    d = co - C
    d = V((d.x / RX, d.y / RY, d.z / RZ)).normalized()
    under = max(ss(0.72, 0.50, d.angle(pd) / r) for pd, r in PDIR)
    hot = max(ss(0.42, 0.10, d.angle(h)) for h in HOT)
    c = mix(mix(BILE_D, PL_D, 0.5), BILE, 0.03 + 0.97 * hot)
    # under the plates (no paint view sees it; the Hatch clip bares it): one dark pupal segment per plate, mottled,
    # with the bile glowing in the furrows between the segments
    j = min(range(len(PDIR)), key=lambda i: d.angle(PDIR[i][0]) / PDIR[i][1])
    rr = d.angle(PDIR[j][0]) / PDIR[j][1]
    seg = mix(SEG_D, SEG, 0.5 + 0.5 * sin(2.3 * j + 1.0))
    seg = mix(seg, SEG_L, 0.6 * ss(0.45, 0.0, rr) * (0.6 + 0.4 * sin(5.1 * j)))
    seg = mix(seg, PLUM, 0.25 * (0.5 + 0.5 * sin(7 * co.x + 5 * co.z + j)))
    c = mix(c, mix(seg, BILE, 0.9 * ss(0.62, 0.85, rr)), under)
    return mix(c, BELLY_D, ss(0.74, 0.56, co.z))

def husk(b):
    b.side = 1
    PART['core'] = len(b.bm.verts)
    b.blob(C, (RX, 0, 0), RY, RZ, 'core', inner, n=26, k=15, mat=GLOWSKIN)
    PART['core1'] = len(b.bm.verts)
    for az, phi, rad, ns, rot, tint in PLATES:
        plate(b, az, phi, rad, ns, rot, tint)
        lining(b, az, phi, rad, ns, rot)
    threads(b)
    # glowing knots on the plates
    for az, phi, r in ((-62, 30, 0.05), (-22, 70, 0.055), (-84, 72, 0.06), (-128, 64, 0.045), (4, 34, 0.045), (30, 70, 0.05),
                       (82, 68, 0.055), (-58, 104, 0.04), (132, 66, 0.045), (176, 80, 0.05)):
        p = E(az, phi, 0.10)
        b.spot(p, nrm_at(p), r, grp(az), color=BILE_L, ring=PL_D)
    # two big bile blisters between the plates
    for az, phi, r in ((-40, 16, 0.12), (36, 50, 0.10)):
        p = E(az, phi, 0.05)
        n = nrm_at(p)
        b.blob(p, n.orthogonal().normalized() * r, r, r * 0.8, 'core',
               lambda t, th, co, p=p: mix(BILE, BILE_L, ss(-0.02, 0.10, co.z - p.z)), up=n, n=10, k=6, mat=GLOW)

def slime(t, th, co):
    return mix(BILE_L, BILE, ss(0.0, 0.7, t))

def bile(b):
    """Bile welling out of the seams on the camera side and running down."""
    b.side = 1
    for path, r in (([(-52, 50), (-50, 62), (-55, 74), (-52, 88)], (0.075, 0.05, 0.035, 0.05)),
                    ([(-44, 54), (-38, 66), (-40, 78)], (0.06, 0.035, 0.045)),
                    ([(-62, 56), (-66, 70), (-64, 80)], (0.05, 0.03, 0.04)),
                    ([(-74, 96), (-76, 108), (-76, 120)], (0.06, 0.035, 0.045)),
                    ([(-18, 88), (-17, 100), (-18, 110)], (0.05, 0.03, 0.04)),
                    ([(60, 52), (62, 66), (58, 78)], (0.06, 0.035, 0.045))):
        pts = [E(a, p, 0.085 if 0 < i else 0.03) for i, (a, p) in enumerate(path)]
        b.tube(pts, list(r), 'core', slime, n=7, k=3 * len(pts), mat=GLOWSKIN, capk=0.9)
    for az, phi, ln in ((-52, 88, 0.26), (-76, 120, 0.22), (-18, 110, 0.20)):       # hanging drops
        p = E(az, phi, 0.085)
        b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.03, 0.014, 0.03], 'core', slime, n=6, k=6, mat=GLOWSKIN, capk=1.0)

# ------------------------------------------------------------------ stump, roots, moss
ST_AZ, ST_PHI = 180, 34
ST0 = E(ST_AZ, ST_PHI, -0.34)
ST_AX = V((-0.50, 0.05, 0.86)).normalized()
ST_LEN = 0.76
ST1 = ST0 + ST_AX * ST_LEN

def bark(t, th, co):
    n = 0.5 + 0.5 * sin(6 * th + 2.0) * sin(11 * t + 3 * th)
    c = mix(BARK_D, mix(BARK, BARK_L, ss(0.3, 1.0, t)), 0.35 + 0.65 * n)
    c = mix(c, mix(PL_D, PL, 0.6), 0.55 * ss(0.75, 0.1, t))               # the husk's green runs up into the wood
    return mix(c, MOSS, 0.6 * ss(0.5, 0.95, sin(3 * th + 7 * t + 1)) * ss(0.9, 0.3, t))

def stump(b):
    b.side = 1
    lobes = lambda t, th: 1 + 0.15 * abs(cos(3 * th)) ** 0.6 * (0.5 + 0.5 * t) - 0.06 + 0.04 * sin(13 * th + 9 * t)
    ks = ((0.0, 0.62), (0.3, 0.58), (0.6, 0.50), (0.9, 0.44), (0.97, 0.41), (1.0, 0.35))
    b.tube([ST0 + ST_AX * ST_LEN * t for t, _ in ks], [r for _, r in ks], 'stump', bark, n=18, k=13, mat=BARKM,
           caps=(False, False), mod=lobes)
    # the hollow: a dark funnel inside the rim
    b.tube([ST1, ST1 - ST_AX * 0.10, ST1 - ST_AX * 0.34], [0.355, 0.29, 0.12], 'stump',
           lambda t, th, co: mix(BARK_D, HOLE, ss(0.0, 0.5, t)), n=18, k=7, mat=BARKM, caps=(False, True), capk=0.3, mod=lobes)
    # broken teeth of the rim
    sd = ST_AX.orthogonal().normalized()
    up2 = ST_AX.cross(sd)
    for i, h in enumerate((0.09, 0.04, 0.11, 0.05, 0.08, 0.03)):
        a = 2 * pi * (i + 0.5) / 6 + pi / 6
        p = ST1 + (sd * cos(a) + up2 * sin(a)) * 0.40 - ST_AX * 0.03
        b.tube([p - ST_AX * 0.10, p + ST_AX * h * 0.5, p + ST_AX * h], [(0.14, 0.06), (0.12, 0.05), (0.05, 0.025)], 'stump',
               lambda t, th, co: mix(BARK, BARK_L, t), n=6, up=(p - ST1).normalized(), mat=BARKM, e=3.0, capk=0.8)
    p = ST0 + ST_AX * 0.52 + V((0.1, -0.33, 0.12)).normalized() * 0.52        # a glowing knot on the stump, camera side
    b.spot(p, (p - ST0 - ST_AX * 0.52), 0.055, 'stump', color=BILE_L, ring=BARK_D)

def vine(b, path, r0, r1, o=0.11):
    pts = [E(az, phi, o) for az, phi in path]
    m = len(pts)
    az = path[m // 2][0]
    b.tube(pts, [r0 + (r1 - r0) * i / (m - 1) for i in range(m)], grp(az),
           lambda t, th, co: mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th)), MOSS_L, 0.5 * ss(0.3, 1.0, sin(th + 17 * t))),
           n=6, k=3 * m, mat=BARKM, capk=1.2)

def growth(b):
    b.side = 1
    vine(b, [(-150, 44), (-128, 52), (-118, 70), (-122, 90), (-112, 112)], 0.07, 0.02)
    vine(b, [(-118, 70), (-100, 82), (-92, 100), (-98, 118)], 0.045, 0.015)
    vine(b, [(-122, 90), (-138, 100), (-136, 118)], 0.04, 0.012)
    vine(b, [(-160, 30), (-110, 22), (-60, 14), (-20, 22), (0, 40)], 0.05, 0.015)
    vine(b, [(150, 44), (126, 56), (116, 76), (120, 100)], 0.07, 0.02)
    vine(b, [(126, 56), (100, 60), (86, 76)], 0.04, 0.012)
    vine(b, [(200, 60), (190, 84), (196, 110)], 0.06, 0.02)
    for az, phi, r in ((-120, 60, 0.11), (-138, 78, 0.09), (-14, 78, 0.10), (-96, 40, 0.07), (120, 46, 0.10), (60, 86, 0.08)):   # moss
        p = E(az, phi, 0.105)
        n = nrm_at(p)
        b.blob(p, n.orthogonal().normalized() * r, r * 0.8, 0.035, grp(az),
               lambda t, th, co: mix(MOSS, MOSS_L, 0.5 + 0.5 * sin(40 * co.x + 31 * co.y)), up=n, n=8, k=5, mat=BARKM)
    for (az, phi), tips in (((-142, 74), ((-0.20, -0.16, 0.16), (-0.26, -0.04, -0.02))), ((-104, 104), ((-0.06, -0.22, -0.10),)),
                            ((-62, 12), ((0.06, -0.10, 0.24), (0.16, -0.02, 0.20))), ((150, 60), ((-0.16, 0.18, 0.14),))):
        p = E(az, phi, 0.12)
        for t_ in tips:
            b.leaf(p, p + V(t_), 0.07, grp(az), nrm_at(p), teeth=1, curl=0.12)

# ------------------------------------------------------------------ the beetle under the husk
def chit(tint, e0=0.72):
    def fn(t, th, co):
        c = mix(LEG_D, mix(LEG, LEG_L, tint), 0.3 + 0.7 * ss(-0.5, 0.9, sin(th)))
        c = mix(c, PLUM, 0.35 * (0.5 + 0.5 * sin(11 * co.x + 8 * co.z)) * tint)
        return mix(c, RIMC, 0.8 * ss(e0, 0.97, abs(cos(th))))
    return fn

def limb(tint):
    def fn(t, th, co):
        c = mix(LEG_D, mix(LEG, LEG_L, tint), 0.3 + 0.7 * ss(-0.5, 0.9, sin(th)))
        return mix(c, RIMC, 0.8 * max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)))
    return fn

def claw(b, p0, mid, tip, r, bone_):
    b.tube([p0, mid, tip], [r, r * 0.7, r * 0.08], bone_,
           lambda t, th, co: mix(mix(HORN_D, HORN_M, ss(0, 0.45, t)), HORN_L, ss(0.45, 1, t)), n=7, k=7, mat=HORNM, capk=1.5)

def joint(b, p, r, bone_):
    b.blob(p, (0, 0, r), r, r, bone_, mix(RIMC, BARK, 0.4), n=7, k=5, mat=CHITIN)

def belly(b):
    b.side = 1
    b.tube([(-1.12, 0, 0.42), (-0.80, 0, 0.36), (-0.20, 0, 0.33), (0.45, 0, 0.36), (0.92, 0, 0.42)],
           [(0.28, 0.20), (0.60, 0.28), (0.70, 0.30), (0.62, 0.28), (0.34, 0.22)], 'body',
           lambda t, th, co: mix(BELLY_D, mix(BELLYC, RIMC, 0.2 * (0.5 + 0.5 * sin(26 * co.x))), 0.6 * ss(-0.8, 0.6, sin(th))),
           n=20, k=11, mat=CHITIN, e=2.5, capk=0.5)

NECK = V((0.92, 0, 0.50))
def collar_head(b):
    b.side = 1
    # collar plate (pronotum) lying over the front of the husk
    b.tube([E(0, 46, 0.13), E(0, 64, 0.16), E(0, 84, 0.17), (1.14, 0, 0.74)], [(0.40, 0.07), (0.64, 0.10), (0.66, 0.10), (0.44, 0.08)],
           'body', chit(0.8, 0.62), n=14, k=9, up=(0.72, 0, 0.70), mat=CHITIN, e=3.2, bend=-0.40, capk=0.8)
    b.blob(E(0, 76, 0.27), (0.10, 0, -0.08), 0.14, 0.03, 'body', lambda t, th, co: mix(MOSS, MOSS_L, 0.5 + 0.5 * sin(37 * co.y)),
           up=(0.6, 0, 0.8), n=8, k=5, mat=BARKM)
    # head
    b.blob((1.26, 0, 0.45), (0.33, 0, -0.08), 0.35, 0.25, 'head', chit(0.5, 0.86), n=14, k=9, mat=CHITIN, e=2.6)
    b.blob((1.22, 0, 0.67), (0.17, 0, -0.07), 0.14, 0.035, 'head', mix(HORN_L, RIMC, 0.3), n=8, k=6, mat=HORNM, up=(0.4, 0, 1), e=1.6)
    for s in (1, -1):
        b.side = s
        ec = E(40, 86, 0.20)                               # big bile orb in the flank of the collar
        en = nrm_at(ec)
        b.blob(ec - en * 0.03, en.orthogonal().normalized() * 0.17, 0.17, 0.07, 'body', PL_D, up=en, n=10, k=5, mat=CHITIN)
        b.blob(ec + en * 0.02, en.orthogonal().normalized() * 0.115, 0.115, 0.08, 'body',
               lambda t, th, co: mix(BILE, BILE_L, ss(0.95, 1.12, co.z)), up=en, n=10, k=6, mat=GLOW)
        b.spot((1.38, 0.285, 0.52), (0.45, 1, 0.35), 0.085, 'head', color=BILE_L, ring=LEG_D)
        b.spot((1.54, 0.12, 0.55), (0.8, 0.3, 0.6), 0.035, 'head', color=BILE_L, ring=LEG_D)
        b.spine((1.50, 0.14, 0.33), (1.68, 0.05, 0.10), 0.055, 'head', c0=HORN_M, c1=HORN_L, mid=(1.64, 0.15, 0.24), mat=HORNM)
        b.spine((1.38, 0.23, 0.30), (1.48, 0.21, 0.10), 0.04, 'head', c0=HORN_M, c1=HORN_L, mat=HORNM)
    b.side = 1

ANT0 = V((0.70, 0.0, 1.30))
def antlers(b):
    hc = lambda t, th, co: mix(mix(HORN_D, HORN_M, 0.3 + 0.7 * ss(-0.3, 0.9, sin(th))), HORN_L, 0.9 * ss(0.72, 1.0, t))
    for s in (1, -1):
        b.side = s
        beam = [V((0.68, 0.24, 1.30)), V((0.92, 0.38, 1.62)), V((1.24, 0.50, 1.82)), V((1.54, 0.56, 2.08)), V((1.60, 0.48, 2.46))]
        b.tube(beam, [(0.14, 0.20), (0.12, 0.18), (0.11, 0.16), (0.08, 0.11), (0.008, 0.008)], 'antlers', hc, n=8, k=13, mat=HORNM,
               capk=1.5, e=2.4, up=(0, 1, 0.2))
        b.blob(beam[0], (0.10, 0.03, 0.08), 0.19, 0.17, 'antlers', mix(HORN_D, BARK_D, 0.5), n=8, k=5, mat=HORNM)
        for p, tip, r in ((beam[1], V((0.84, 0.44, 2.12)), 0.11), (beam[2], V((1.30, 0.62, 2.30)), 0.095),
                          (beam[2] + V((0.06, 0, -0.02)), V((1.72, 0.74, 1.68)), 0.08), (beam[3], V((1.94, 0.62, 2.16)), 0.07)):
            b.spine(p, tip, r, 'antlers', c0=HORN_M, c1=HORN_L, mid=p.lerp(tip, 0.5) + V((0.03, 0, -0.04)), mat=HORNM)
    b.side = 1

CL0, CL1, CL2 = V((0.72, 0.52, 0.38)), V((1.14, 1.00, 0.52)), V((1.52, 0.92, 0.20))
def fore(b, s):
    b.side = s
    n = 'claw.L' if s > 0 else 'claw.R'
    b.seg(CL0, CL1, [(0, (0.11, 0.11)), (0.5, (0.16, 0.13)), (1, (0.12, 0.11))], 6, n, limb(0.4), n=8, e=3.0, mat=CHITIN)
    joint(b, CL1, 0.125, n)
    b.seg(CL1, CL2, [(0, (0.11, 0.11)), (0.4, (0.17, 0.13)), (1, (0.11, 0.10))], 6, n, limb(0.75), n=8, e=3.0, mat=CHITIN)
    b.spine(CL1.lerp(CL2, 0.4) + V((0, 0.10, 0.08)), CL1.lerp(CL2, 0.3) + V((0.02, 0.26, 0.22)), 0.05, n, c0=HORN_M, c1=HORN_L, mat=HORNM)
    joint(b, CL2, 0.105, n)
    claw(b, CL2, V((1.80, 0.78, 0.22)), V((1.96, 0.50, 0.03)), 0.11, n)
    claw(b, CL2 + V((0, -0.05, 0)), V((1.66, 0.74, 0.12)), V((1.76, 0.56, 0.02)), 0.07, n)
    claw(b, CL2 + V((0, 0.04, 0)), V((1.74, 0.98, 0.14)), V((1.92, 0.84, 0.02)), 0.06, n)
    b.side = 1

def leg(b, s, x0, dx, lift):
    b.side = s
    H, K, A = V((x0, 0.62, 0.36)), V((x0 + dx * 0.4, 1.10, 0.56 + lift)), V((x0 + dx, 1.42, 0.12))
    b.seg(H, K, [(0, (0.10, 0.10)), (0.5, (0.14, 0.11)), (1, (0.10, 0.09))], 5, 'body', limb(0.4), n=8, e=2.8, mat=CHITIN)
    joint(b, K, 0.11, 'body')
    b.seg(K, A, [(0, (0.09, 0.09)), (0.4, (0.13, 0.10)), (1, (0.06, 0.06))], 5, 'body', limb(0.75), n=8, e=2.8, mat=CHITIN)
    b.spine(K.lerp(A, 0.35) + V((0, 0.05, 0.08)), K.lerp(A, 0.25) + V((dx * 0.2, 0.20, 0.22)), 0.04, 'body', c0=HORN_M, c1=HORN_L, mat=HORNM)
    out = V((dx * 0.7, 1, 0)).normalized()
    sd = V((out.y, -out.x, 0))
    for sg in (1, -1):
        claw(b, A, A + out * 0.13 + sd * sg * 0.05 + Z * 0.02, A + out * 0.32 + sd * sg * 0.12 - Z * 0.10, 0.055, 'body')
    b.side = 1

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.25), None)
    bone('body', (0, 0, 0.05), (0, 0, 0.55), 'root')
    bone('core', (C.x, 0, 0.30), (C.x, 0, 1.30), 'body')
    for i in range(NG):
        bone('p%d' % i, E(g_az(i), 112), E(g_az(i), 55), 'body')
    bone('stump', ST0, ST1, 'body')
    bone('antlers', ANT0, ANT0 + V((0.5, 0, 0.5)), 'body')
    bone('head', NECK, NECK + V((0.45, 0, -0.08)), 'body')
    for s in (1, -1):
        bone('claw.L' if s > 0 else 'claw.R', CL0, CL1, 'body', s)
    belly(b)
    husk(b)
    bile(b)
    stump(b)
    growth(b)
    collar_head(b)
    antlers(b)
    for s in (1, -1):
        fore(b, s)
        leg(b, s, -0.10, 0.04, 0.05)
        leg(b, s, -0.70, -0.36, 0.0)
    inside.tuck(b, NEW, inside.free_rooms(b, skip=NEW))

# ------------------------------------------------------------------ what the hatch bares
PDn = np.array([tuple(p) for p, _ in PDIR], np.float32)
PRn = np.array([r for _, r in PDIR], np.float32)
PEX = np.array([tuple(Z.cross(p).normalized()) for p, _ in PDIR], np.float32)
PEY = np.cross(PDn, PEX)
PNS = np.array([p[3] for p in PLATES], np.float32)

def cell(P):
    """For points on the husk: (unit direction, index of the plate over it, distance from that plate's centre in plate
    radii, angle round the centre)."""
    d = (P - np.array(tuple(C), np.float32)) / np.array([RX, RY, RZ], np.float32)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    rr = np.arccos(np.clip(d @ PDn.T, -1, 1)) / PRn[None]
    j = rr.argmin(1)
    return d, j, rr.min(1), np.arctan2((d * PEY[j]).sum(1), (d * PEX[j]).sum(1))

def core_rgb(P, old):
    """The body under the plates: one swollen pupal segment per plate, dark wet green, lit on its upper slope, with
    wrinkles round its edge, mauve mottling and glowing capillaries; bile glows in the furrows between the
    segments. In the seams the paint views saw, and on the belly, the baked colour stays."""
    d, j, rr, th = cell(P)
    n = len(P)
    rnd = 0.5 + 0.5 * np.sin(2.3 * j + 1.0)
    base = lerp(flat(SEG_D, n), SEG, rnd)
    nf = d + (d - PDn[j]) * 1.8
    nf /= np.linalg.norm(nf, axis=1, keepdims=True)
    lit = sm(-0.25, 0.9, nf @ np.array([0.35, -0.45, 0.82], np.float32))
    c = lerp(base * 0.40, lerp(base, SEG_L, 0.8), lit)
    c = c * (1 + 0.25 * np.sin(rr * 28 + 5 * noise(P, 3, 4.0)) * sm(0.15, 0.45, rr))[:, None]
    c = lerp(c, PLUM, 0.35 * sm(0.05, 0.45, noise(P, 4, 5.0)))
    c = lerp(c, BILE, 0.6 * veins(P, 5, 4.5, 0.04))
    c = lerp(c, L(0.78, 1.0, 0.62), 0.55 * sm(0.38, 0.55, noise(P, 9, 15.0)) * lit)
    c = lerp(c, L(0.03, 0.09, 0.06), 0.8 * sm(0.45, 0.70, rr) * sm(0.86, 0.74, rr))       # the fold beside the furrow
    c = lerp(c, mix(BILE_D, BILE, 0.7), sm(0.76, 0.88, rr))
    c = lerp(c, BILE_L, 0.35 * sm(0.84, 0.92, rr))
    return lerp(old, c, sm(0.97, 0.84, rr) * sm(0.56, 0.72, P[:, 2]))

def glowskin_rgb(P, col, vid, X):
    core = (vid >= PART['core']) & (vid < PART['core1'])
    out = np.zeros_like(P)
    if core.any():
        out[core] = core_rgb(P[core], inside.OLD[core])
    return out, core

def lining_rgb(P, col, vid, X):
    """Inner side of a plate: a pale wet membrane, ribbed from the middle outward, dark toward the rim, with dark
    green veins, growth rings and smears of bile."""
    d, j, rr, th = cell(P)
    n = len(P)
    c = lerp(flat(L(0.36, 0.42, 0.20), n), L(0.66, 0.64, 0.36), sm(-0.3, 0.4, noise(P, 20, 3.0)))
    c = c * (1 - 0.38 * sm(0.3, 1.0, np.sin(th * PNS[j] * 2)) * sm(0.15, 0.5, rr))[:, None]
    c = c * (1 + 0.14 * np.sin(rr * 34))[:, None]
    c = lerp(c, L(0.08, 0.26, 0.14), 0.75 * veins(P, 21, 6.0, 0.05))
    c = lerp(c, mix(BILE_D, BILE, 0.35), 0.6 * sm(0.18, 0.42, noise(P, 25, 3.5)))
    c = lerp(c, L(0.40, 0.22, 0.16), 0.6 * sm(0.20, 0.06, rr))
    c = lerp(c, L(0.10, 0.16, 0.09), 0.85 * sm(0.66, 0.98, rr))
    thr = (vid >= PART['thr']) & (vid < PART['thr1'])      # the bile strings: their vertex colours
    c[thr] = col[thr]
    return c
TEXELS = {GLOWSKIN: glowskin_rgb, LININGM: lining_rgb}

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)
O3 = (0, 0, 0)
d = radians

def tilt(az, deg):
    """Rotation that tips something standing at azimuth az (degrees) outward, top away from the husk's axis."""
    a = radians(az)
    return Matrix.Rotation(radians(deg), 4, V((-sin(a), cos(a), 0)))

def out(az, r, z=0.0):
    a = radians(az)
    return V((r * cos(a), r * sin(a), z))

NI = 48
def idle(f):
    """One slow breath per loop: the inner body swells, the plate groups lift one after the other so the bile
    seams open and close, the stump sways, the antlers and the head stir, the fore claws twitch."""
    ph = 2 * pi * f / NI
    fk, sc = {}, {}
    fk['root'] = (I4, O3)
    fk['body'] = (Rx(d(0.9) * sin(ph + 0.7)), O3)
    sc['body'] = 1 + 0.02 * sin(ph)
    fk['core'] = (I4, (0, 0, 0.02 * sin(ph)))
    sc['core'] = 1 + 0.05 * sin(ph)
    for i in range(NG):
        bump = max(0.0, sin(ph - i * 2 * pi / NG)) ** 2
        fk['p%d' % i] = (tilt(g_az(i), 3.2 * bump), out(g_az(i), 0.030 * bump, 0.012 * bump))
    fk['stump'] = (Ry(d(2.5) * sin(ph + 1.0)) @ Rx(d(2.0) * sin(2 * ph)), O3)
    sc['stump'] = 1 + 0.03 * sin(ph - 0.6)
    fk['antlers'] = (Ry(-d(3.5) * (0.5 - 0.5 * cos(ph - 0.8))) @ Rx(d(1.5) * sin(2 * ph)), (0, 0, 0.02 * (0.5 - 0.5 * cos(ph - 0.8))))
    sc['antlers'] = 1.0
    fk['head'] = (Rz(d(6) * sin(ph)) @ Ry(d(3) * sin(2 * ph + 0.5)), O3)
    for s, n in ((1, 'claw.L'), (-1, 'claw.R')):
        tw = sin(ph + (0.0 if s > 0 else 2.1))
        fk[n] = (Rz(s * d(5) * tw) @ Ry(-d(3) * max(0.0, tw)), O3)
    return fk, planted, sc

NH = 24
BURST = 9
def hatch(f):
    """Frames 0-9: the husk heaves twice and shakes while the seams gape. Frame 9: it bursts; the four plate groups
    are thrown outward and drop, the stump is flung up and back, the glowing body swells free, the antlers thrust up
    and grow, the head rears and the fore claws spread."""
    fk, sc = {}, {}
    heave = [(0, 0, 's'), (4, 0.6, 's'), (6, 0.4, 's'), (BURST, 1, 'i')]
    swell = curve(heave, f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 5, 0, 'o')], f)
    fk['root'] = (I4, O3)
    fk['body'] = (Ry(d(1.6) * shake * sin(f * 2.6)) @ Rx(d(1.6) * shake * sin(f * 3.4 + 1)), O3)
    sc['body'] = 1 + 0.05 * curve(heave + [(BURST + 3, -0.4, 'o'), (NH, 0.9, 's')], f)
    fk['core'] = (I4, (0, 0, 0.05 * pre + curve([(BURST, 0, 's'), (BURST + 5, 0.16, 'o'), (NH, 0.12, 's')], f)))
    sc['core'] = 1 + 0.10 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.30, 'o'), (BURST + 9, 0.16, 's'), (NH, 0.20, 's')], f)
    for i in range(NG):
        az = g_az(i)
        t0 = BURST + (0, 0.8, 1.5, 0.5)[i]
        end = (96, 88, 80, 92)[i]
        far = (0.62, 0.50, 0.46, 0.60)[i]
        if f > t0:
            ang = curve([(t0, 7 * swell, 's'), (t0 + 6, end + 8, 'i'), (t0 + 8, end - 4, 'o'), (t0 + 10, end, 's')], f)
        else:
            ang = 7 * swell + 1.5 * pre * sin(f * 3.0 + i)
        o = curve([(t0, 0, 's'), (t0 + 3, far * 0.6, 'o'), (t0 + 8, far, 's')], f)
        z = curve([(t0, 0, 's'), (t0 + 2, 0.16, 'o'), (t0 + 7, -0.26, 'i'), (t0 + 9, -0.22, 'o'), (t0 + 11, -0.26, 's')], f)
        fk['p%d' % i] = (tilt(az, ang), out(az, o + 0.05 * swell, z + 0.02 * pre))
    u = max(0.0, min(1.0, (f - BURST) / 10.0))
    fk['stump'] = (tilt(ST_AZ, 150 * u ** 0.8 + 4 * pre * sin(f * 2.8)),
                   out(ST_AZ, 1.25 * u, 0.05 * pre + 4 * 0.42 * u * (1 - u) - 1.42 * u * u) + V((0, 0, 0.0)))
    sc['stump'] = 1 + 0.08 * pre
    rise = curve([(BURST - 1, 0, 's'), (BURST + 4, 1.15, 'o'), (BURST + 8, 0.9, 's'), (NH, 1.0, 's')], f)
    fk['antlers'] = (Ry(-d(20) * rise + d(2.5) * pre * sin(f * 3.2)), (0.04 * rise, 0, 0.20 * rise + 0.03 * pre))
    sc['antlers'] = 1 + 0.28 * rise
    fk['head'] = (Ry(-d(18) * rise) @ Rz(d(5) * shake * sin(f * 2.4)), (0.05 * rise, 0, 0.07 * rise))
    for s, n in ((1, 'claw.L'), (-1, 'claw.R')):
        fk[n] = (Rz(s * d(26 * rise + 4 * pre * sin(f * 3.1 + s))) @ Ry(-d(20) * rise), O3)
    return fk, planted, sc

# ------------------------------------------------------------------ effect: bile-green burst out of the husk
F0 = BURST + 1          # scene frame of the burst
TOP = C + V((0, 0, 0.35))
BEAM = (0.22, 1.0, 0.12)
HOTC = (0.62, 1.0, 0.22)

def ray(i):
    a = d(i * 45 + 20)
    up = 0.95 if i % 2 else 0.40
    dirv = V((cos(a), sin(a), up)).normalized()
    def seg(f):
        u = max(0.0, (f - F0) / 3.0)
        return TOP + dirv * (0.3 + 0.5 * u), TOP + dirv * (0.6 + 1.3 * u ** 0.7)
    return dict(seg=seg, window=(F0, F0 + 3.0), reach=0.9, sparks=0.10, fade=4.0, color=HOTC, spark_size=1.5)

def ring(i, f0, z, rmax, life, n=16, fade=2.2):
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.5 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = d(i * 360 / n - 180 / n - 0.4), d(i * 360 / n + 180 / n + 0.4)
        zz = z + 0.2 * u
        return V((C.x + cos(a0) * r, sin(a0) * r, zz)), V((C.x + cos(a1) * r, sin(a1) * r, zz))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.22, fade=fade)

def mote(i):
    a = d(i * 67 + 10)
    r = 0.5 + 0.7 * ((i * 37) % 10) / 10
    f0 = F0 + 0.5 + (i % 4)
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = TOP + V((cos(a) * r * u, sin(a) * r * u, 0.2 + 1.0 * u - 0.6 * u * u))
        return p - Z * 0.05, p + Z * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0)

FX = dict(clip='Hatch', color=BEAM,
          trails=[ray(i) for i in range(8)] + [ring(i, F0, 0.22, 1.5, 6.0) for i in range(16)]
          + [ring(i, F0 + 4, 0.10, 1.1, 5.0) for i in range(16)] + [mote(i) for i in range(8)])

UNIT = dict(
    slug='ravager_cocoon',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/ravager_cocoon_idle.png',
    describe='a beetle crouching under a swollen dome-shaped husk of polygonal grey-green carapace plates with glowing green bile in the seams, a hollow broken wooden stump growing out of the rear top of the husk, two dark brown branching antlers with orange tips over a collar plate, a small armoured head with glowing green eyes, six thick clawed legs, brown roots, moss and small leaves on the husk, green bile dripping down',
    paint_style='weathered grey-green and teal carapace plates with mauve sheen and brown-orange rims, glowing lime-green bile in the seams and dripping, glowing green orbs, brown mossy wood for the hollow stump and roots, dark brown antlers with orange tips, teal segmented legs with brown joints and horn claws.',
    materials=MATS,
    build=build,
    limb_bones=('claw',),
    legs=[],
    frame=((0.15, 0, 1.05), 3.3),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
    fx=FX,
)
def green_bloom(path):
    """The kit's bloom at reduced strength and for green pixels only: the stock one washed the bared body out."""
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.25)
    g = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.3), (16, 0.3), (40, 0.2)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom
inside.install(TEXELS)
if __name__ == '__main__':
    run(UNIT, __file__)
    inside.probe(UNIT)
