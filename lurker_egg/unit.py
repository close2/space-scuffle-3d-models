"""Burrow Scorpion Egg (slug lurker_egg, sylvan_swarm): the immobile morph stage in which a Thorn Viper coils
itself into a Burrow Scorpion. A leathery olive-green egg of large plates with thin golden seams and one big
translucent window behind which the coiled embryo glows, held by a calyx of iridescent slate chitin scales with
orange rims and horn spikes, draped with moss vines, twigs and slime, on a mossy mound with roots, armoured
claws, glowing orbs, bulb sprouts and grass. No Walk, no Attack: clips Idle (loop) and Hatch.
Run: ../kit/unit.sh lurker_egg nopaint stills quick

The shell is one lofted grid coloured by a Voronoi pattern of plates. Its faces are dealt, plate by plate, to the
bones `egg` (the cup that stays in the calyx), `sh0`..`sh3` (four side shards) and `cap`, so the Hatch clip tears
it along the seams. Inside sits a glowing sac with the coiled larva on `core`."""
import sys, os, random
from math import acos, atan2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
P_MID = L(0.21, 0.33, 0.14); P_LIGHT = L(0.42, 0.52, 0.25); P_RIM = L(0.09, 0.18, 0.10); P_TEAL = L(0.15, 0.29, 0.25)
GOLD = L(0.90, 0.62, 0.20); GOLD_D = L(0.70, 0.42, 0.12)
GLOW_C = L(0.66, 0.92, 0.36); GLOW_M = L(0.34, 0.72, 0.18); GLOW_D = L(0.16, 0.42, 0.16)
BARK = L(0.48, 0.36, 0.24); BARK_D = L(0.30, 0.22, 0.16); MOSS = L(0.30, 0.44, 0.12); MOSS_L = L(0.52, 0.66, 0.18)
SLATE = L(0.31, 0.28, 0.42); SLATE_L = L(0.40, 0.44, 0.48); SLATE_D = L(0.16, 0.14, 0.25); RIMO = L(0.85, 0.52, 0.16)
HORN_D = L(0.36, 0.22, 0.15); HORN = L(0.66, 0.42, 0.20); HORN_L = L(0.90, 0.76, 0.52)
EARTH = L(0.17, 0.26, 0.10); EARTH_L = L(0.32, 0.42, 0.13)
LARVA = L(0.14, 0.28, 0.15); LARVA_L = L(0.40, 0.60, 0.26)

MATS = [
    dict(name='Shell', rough=0.34, coat=0.6, emit=0.10),
    dict(name='Glowskin', rough=0.30, coat=0.5, emit=0.35),
    dict(name='Glow', color=L(0.50, 0.95, 0.30), emit=1.0, rough=0.3),
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Bark', rough=0.65, coat=0.1),
    dict(name='Chitin', rough=0.24, coat=0.8, emit=0.04),
    dict(name='Moss', rough=0.85, emit=0.04),
    # the sac and the embryo are hidden in every paint view: inside_texels writes their texels
    dict(name='Sac', rough=0.30, coat=0.7, emit=0.10, paint=False),
    dict(name='Embryo', rough=0.30, coat=0.7, emit=0.06, paint=False),
]
SHELL, GLOWSKIN, GLOW, LEAF, BARKM, CHITIN, MOSSM, SACM, EMB = range(9)

# ------------------------------------------------------------------ egg layout
CZ, EH, ER = 1.34, 1.12, 0.86          # centre height, half height, radius scale
NU, NV, V0, V1 = 88, 50, 0.05, 0.985   # shell grid
AZW, VW, RW = radians(-58), 0.48, 0.50 # the window: azimuth (toward the game camera), height 0..1, radius
NSH = 4
Z_CUP, Z_CAP = 0.92, 1.95              # plates centred below / above belong to the cup / the cap

def P(az, r, z):
    return V((r * cos(az), r * sin(az), z))

def egg_pt(az, v):
    phi = pi * v
    r = ER * sin(phi) * (1 + 0.16 * cos(phi))
    return V((r * cos(az), r * sin(az), CZ - EH * cos(phi)))

def egg_n(az, v):
    a = egg_pt(az + 0.01, v) - egg_pt(az - 0.01, v)
    c = egg_pt(az, v + 0.004) - egg_pt(az, v - 0.004)
    return a.cross(c).normalized()

def egg_r(z):
    """Shell radius at height z."""
    c = max(-1.0, min(1.0, (CZ - z) / EH))
    return ER * sqrt(1 - c * c) * (1 + 0.16 * c)

W = egg_pt(AZW, VW)
WN = egg_n(AZW, VW)
WX = WN.orthogonal().normalized()
WY = WN.cross(WX)

def seeds():
    rng = random.Random(23)
    out = [W.copy()]
    n = 30
    for k in range(n):
        v = acos(1 - 2 * (k + 0.5) / n) / pi + rng.uniform(-0.015, 0.015)
        p = egg_pt(k * 2.39996 + rng.uniform(-0.15, 0.15), min(max(v, 0.03), 0.97))
        if (p - W).length > 0.78:
            out.append(p)
    return out
SEEDS = seeds()
TINT = [random.Random(7 + i).random() for i in range(len(SEEDS))]

def sh_az(i):
    return AZW + i * 2 * pi / NSH

def group_of(i):
    s = SEEDS[i]
    if i == 0:
        return 'sh0'
    if s.z < Z_CUP:
        return 'egg'
    if s.z > Z_CAP:
        return 'cap'
    a = (atan2(s.y, s.x) - AZW + pi / NSH) % (2 * pi)
    return 'sh%d' % min(int(a / (2 * pi / NSH)), NSH - 1)
GROUP = [group_of(i) for i in range(len(SEEDS))]

def nearest(p):
    d = sorted(((p - s).length, i) for i, s in enumerate(SEEDS))
    return d[0][1], (d[1][0] - d[0][0]) * 0.5

def shell(b):
    """The plated shell: a grid whose faces go to the bone of the plate they lie on (vertices are doubled on
    the borders between bones, so the pieces come apart)."""
    circ, hgt = 2 * pi * ER, pi * EH
    b.charts.append([circ, hgt, []])
    data = {}
    for j in range(NV + 1):
        v = V0 + (V1 - V0) * j / NV
        for i in range(NU):
            az = 2 * pi * i / NU
            p0 = egg_pt(az, v)
            c, edge = nearest(p0)
            plate = ss(0.0, 0.050, edge)
            s = SEEDS[c]
            hi = 0.40 + 1.3 * (p0.z - s.z) + 0.6 * (TINT[c] - 0.5)
            body = mix(P_MID, P_LIGHT, hi)
            body = mix(body, P_TEAL, 0.45 * ss(1.4, 0.3, p0.z) + 0.35 * ss(0.2, -0.8, cos(az - AZW)))
            body = mix(body, P_LIGHT, 0.35 * ss(1.7, 2.4, p0.z))
            col = mix(GOLD, mix(P_RIM, body, ss(0.04, 0.17, edge)), ss(0.0, 0.042, edge))
            data[i, j] = (p0 + egg_n(az, v) * 0.035 * plate, col)
    made = {}

    def vx(i, j, g):
        key = (i % NU, j, g)
        if key not in made:
            p, col = data[i % NU, j]
            made[key] = b.vert(p, col, g, j / NV)
        return made[key]
    for j in range(NV):
        for i in range(NU):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            c, _ = nearest(sum((data[a % NU, c_][0] for a, c_ in q), V((0, 0, 0))) / 4)
            g = GROUP[c]
            b.face([vx(a, c_, g) for a, c_ in q], [(a / NU * 11, c_ / NV * 7) for a, c_ in q], SHELL,
                   [(a / NU * circ, c_ / NV * hgt) for a, c_ in q])
    top = egg_pt(0, 1.0)
    pv = b.vert(V((0, 0, top.z + 0.03)), mix(P_MID, P_LIGHT, 0.7), 'cap', 1.0)
    for i in range(NU):
        b.face([vx(i, NV, 'cap'), vx(i + 1, NV, 'cap'), pv], [(i / NU * 11, 7), ((i + 1) / NU * 11, 7), ((i + 0.5) / NU * 11, 7.2)],
               SHELL, [(i / NU * circ, hgt), ((i + 1) / NU * circ, hgt), ((i + 0.5) / NU * circ, hgt)])

GSPOT = (-0.08, 0.30)   # the embryo's glowing heart, in window coordinates (fractions of RW)

def window_col(t, th, co):
    """The translucent window: pale green jelly, the coiled embryo as one darker spiral arm, a bright halo round
    the heart, fading into the plate colour at the rim."""
    d = co - W
    x, y = d.dot(WX) / RW, d.dot(WY) / RW
    rr = sqrt(x * x + y * y)
    arm = 0.5 + 0.5 * cos(atan2(y, x) - 7.5 * rr + 0.6)
    c = mix(L(0.40, 0.66, 0.24), L(0.12, 0.30, 0.14), ss(0.35, 0.7, arm) * ss(0.10, 0.25, rr))
    c = mix(L(0.80, 1.0, 0.55), c, ss(0.06, 0.42, sqrt((x - GSPOT[0]) ** 2 + (y - GSPOT[1]) ** 2)))
    return mix(c, P_RIM, ss(0.84, 1.0, rr))

def window(b):
    b.blob(W - WN * 0.03, WX * RW, RW, 0.085, 'eye', window_col, up=WN, n=18, k=10, mat=GLOWSKIN)
    g = W + (WX * GSPOT[0] + WY * GSPOT[1]) * RW + WN * 0.05
    b.blob(g, WX * 0.07, 0.07, 0.03, 'glow', L(0.80, 1.0, 0.55), up=WN, n=10, k=6, mat=GLOWSKIN)

# ------------------------------------------------------------------ the embryo
# Hatch turns the core by about 56 degrees, so the embryo's front (heart, claws, back plates) is built that much
# before the window's azimuth and ends up facing the game camera once the shards have fallen.
AZH = AZW - radians(58)
NSEG, SR = 9, 4              # tail segments, rings per segment
NC = NSEG * SR + 1
SK = 0.74                    # the sac's radius as a share of the shell's
SZ0, SZ1 = CZ - 0.04 - 0.78 * EH * cos(pi * 0.5 / 12), CZ - 0.04 + 0.78 * EH * cos(pi * 0.5 / 12)
BZ0, BH, NB = 1.50, 0.165, 4  # the back plates on the sac's front: lowest edge, height of one, how many
HZ = 1.26                    # height of the heart
BR = L(0.42, 0.25, 0.11); BR_D = L(0.17, 0.09, 0.05); BR_L = L(0.70, 0.48, 0.23); TEALS = L(0.13, 0.38, 0.31)
SEAM = L(1.0, 0.50, 0.10); GEM = L(0.42, 0.95, 0.22); GEM_L = L(0.85, 1.0, 0.55)

def sac_r(z):
    """Radius of the sac at height z."""
    return egg_r(min(max(z + 0.04, CZ - EH), CZ + EH)) * SK

def wrap(a):
    return (a + pi) % (2 * pi) - pi

def sac_relief(az, z):
    """Relief of the sac as a share of its radius at the azimuth az and height z (floats or arrays): long wet folds,
    the bulging heart, and above it the embryo's back pressing through as four overlapping plates.
    Returns (relief, plate share 0..1, position 0..1 up the plate, plate number)."""
    da = wrap(az - AZH)
    t = (z - SZ0) / (SZ1 - SZ0)
    fold = np.sin(7 * az + 3 * np.sin(5 * t)) * np.sin(pi * np.clip(t, 0, 1))
    w = 1.15 - 0.25 * np.clip((z - BZ0) / (NB * BH), 0, 1)
    body = np.clip((w - np.abs(da)) / 0.16, 0, 1) * np.clip((z - BZ0) / 0.03, 0, 1) * np.clip((BZ0 + NB * BH - z) / 0.03, 0, 1)
    f = ((z - BZ0) / BH) % 1.0
    heart = np.exp(-((da * 0.62) ** 2 + (z - HZ) ** 2) / 0.17 ** 2)
    rel = 0.032 * fold * (1 - body) + body * (0.035 + 0.075 * (1 - f) ** 0.8 * (1 - 0.5 * (da / w) ** 2)) + 0.11 * heart
    return rel, body, f, np.floor((z - BZ0) / BH)

def coil_path():
    """The scorpion's tail: from the nest in front it climbs half a turn round the sac to the back of the crown, arches
    over the top and ends in the sting bulb above the front. Returns points and radii."""
    pts, rad = [], []
    for i in range(NC):
        u = i / (NC - 1)
        z = 0.72 + 1.26 * u
        a = AZH - 0.47 + 2 * pi * 0.575 * u
        r = 0.20 - 0.075 * u
        pts.append(P(a, egg_r(z) * 0.93 - r, z)); rad.append(r)
    a = AZH + pi
    for r_, z, r in ((0.30, 2.12, 0.12), (0.10, 2.20, 0.115), (-0.08, 2.215, 0.15), (-0.20, 2.17, 0.11)):
        pts.append(P(a, r_, z)); rad.append(r)
    return pts, rad
COIL, COIL_R = coil_path()
STING = (COIL[-1], P(AZH, 0.44, 1.97))
SEGMOD = (1.13, 1.10, 1.03, 0.80)                          # three swelling rings and a crease per segment

def claw_paths(s):
    """Arm and pincer of one claw, folded on the sac beside the heart: (points, radii) of both and the two fingers."""
    R = lambda z, k=0.77: egg_r(z) * k
    arm = ([P(AZH + s * 1.18, R(0.94), 0.94), P(AZH + s * 0.90, R(1.00), 1.00), P(AZH + s * 0.66, R(1.08), 1.06)], [0.08, 0.105, 0.085])
    hand = ([P(AZH + s * 0.68, R(1.04), 1.03), P(AZH + s * 0.62, R(1.16, 0.78), 1.15), P(AZH + s * 0.56, R(1.30, 0.78), 1.30), P(AZH + s * 0.48, R(1.41, 0.78), 1.41)],
            [(0.08, 0.07), (0.175, 0.125), (0.165, 0.12), (0.075, 0.06)])
    tip = P(AZH + s * 0.12, R(1.50, 0.86), 1.49)
    f1 = (hand[0][-1], P(AZH + s * 0.40, R(1.50, 0.84), 1.52), tip)
    f2 = (hand[0][-2] + P(AZH, 0.05, 0.05), P(AZH + s * 0.28, R(1.38, 0.88), 1.40), tip - Z * 0.035)
    return arm, hand, f1, f2

def sac(b):
    """The sac inside the shell and the Burrow Scorpion curled in it: the glowing heart between the two folded claws,
    its plated back pressing through the membrane above them, the segmented tail climbing round the sac and arching
    over the crown to the sting, slime threads that the falling shards pull out. No paint view sees any of it:
    inside_texels paints the materials Sac and Embryo per texel."""
    k = 12
    pts = [V((0, 0, CZ - 0.04 - 0.78 * EH * cos(pi * (i + 0.5) / k))) for i in range(k)]
    rad = [egg_r(CZ - EH * cos(pi * (i + 0.5) / k)) * SK for i in range(k)]
    # the tube's ring angle th runs from +Y toward +X: azimuth = pi/2 - th
    b.tube(pts, rad, 'core', L(0.10, 0.20, 0.08), n=24, k=34, mat=SACM, capk=0.3, up=(1, 0, 0),
           mod=lambda t, th: 1 + float(sac_relief(pi / 2 - th, SZ0 + (SZ1 - SZ0) * t)[0]))
    b.tube(COIL, COIL_R, 'core', BR, n=9, mat=EMB, capk=1.0,
           mod=lambda t, th: SEGMOD[round(t * (len(COIL) - 1)) % SR] if t * (len(COIL) - 1) < NC - 1.5 else 1.0)
    b.tube([STING[0], STING[0].lerp(STING[1], 0.5) + Z * 0.06, STING[1]], [0.06, 0.04, 0.006], 'core', BR, n=6, k=5, mat=EMB, caps=(False, True))
    for s in (1, -1):
        arm, hand, f1, f2 = claw_paths(s)
        out = P(AZH + s * 0.55, 1, 0)
        b.tube(arm[0], arm[1], 'core', BR, n=7, k=6, mat=EMB, capk=1.0)
        b.tube(hand[0], hand[1], 'core', BR, n=8, k=8, mat=EMB, up=out, capk=0.8, e=2.6)
        for f, r in ((f1, 0.062), (f2, 0.05)):
            b.tube(list(f), [(r, r * 0.8), (r * 0.8, r * 0.6), (0.010, 0.008)], 'core', BR_L, n=5, k=5, mat=EMB, up=out, caps=(False, True))
    for i in range(1, NSH):     # slime strands from the sac to the foot of each side and rear shard, drawn out as it falls
        az = sh_az(i)
        p0, p1 = P(az - radians(56), sac_r(1.42) - 0.04, 1.42), P(az, egg_r(1.14) - 0.02, 1.14)
        name = 'sh%d' % i
        b.tube([p0, p0.lerp(p1, 0.5), p1], [0.055, 0.016, 0.040],
               (lambda name: lambda t, co: [('core', 1 - ss(0.15, 0.85, t)), (name, ss(0.15, 0.85, t))])(name),
               L(0.40, 0.66, 0.20), n=5, k=7, mat=SACM, capk=1.0)

# ------------------------------------------------------------------ calyx, moss and nest
def pr(z):
    """Radius of the chitin calyx at height z."""
    return 0.76 + 0.26 * (z - 0.08)

def chitin(tint):
    def fn(t, th, co):
        c = mix(SLATE_D, mix(SLATE, SLATE_L, 0.25 + 0.5 * tint), 0.5 + 0.5 * sin(th))
        c = mix(c, SLATE_L, 0.55 * ss(0.5, 1.0, t))               # teal sheen toward the tip
        c = mix(c, RIMO, ss(0.90, 0.99, abs(cos(th))) * ss(0.1, 0.3, t))   # orange rims
        return mix(c, RIMO, 0.5 * ss(0.05, 0.0, abs(t - 0.5)))    # the seam between two segments
    return fn

def horn_col(t, th, co):
    c = mix(HORN_D, HORN, ss(0.0, 0.45, t))
    c = mix(c, RIMO, 0.8 * ss(0.07, 0.0, abs(t - 0.38)))
    return mix(c, HORN_L, ss(0.55, 1.0, t))

def horn(b, az, z0, ln, lean=0.35, r=0.10):
    base = P(az, pr(z0) + 0.05, z0)
    rd = P(az, 1, 0)
    b.tube([base, base + rd * ln * lean + Z * ln * 0.5, base + rd * ln * lean * 0.9 + Z * ln], [(r, r * 0.8), (r * 0.8, r * 0.62), (0.012, 0.01)],
           'root', horn_col, n=7, k=7, up=rd, mat=CHITIN, capk=1.2, e=2.6)

def calyx(b):
    rng = random.Random(3)
    n = 7
    for k in range(n):
        az = AZW + 0.42 + k * 2 * pi / n
        front = 0.5 + 0.5 * cos(az - AZW)                 # lower in front, so the window shows
        h = 1.04 - 0.22 * front + rng.uniform(-0.04, 0.04)
        zs = [0.06, 0.06 + (h - 0.06) * 0.42, 0.06 + (h - 0.06) * 0.78, h]
        w = 0.47
        b.tube([P(az, pr(z) + 0.03 * i, z) for i, z in enumerate(zs)],
               [(w * 0.80, 0.10), (w, 0.10), (w * 0.78, 0.085), (w * 0.16, 0.035)], 'root', chitin(rng.random()),
               n=10, k=9, up=P(az, 1, 0), mat=CHITIN, e=3.5, bend=-0.20, capk=0.8)
    for az, z0, ln in ((AZW + 1.52, 0.86, 0.74), (AZW - 1.62, 0.52, 0.50), (AZW + 0.50, 0.40, 0.56),
                       (AZW + 2.5, 0.90, 0.66), (AZW - 2.6, 0.84, 0.60), (AZW - 0.30, 0.40, 0.40)):
        horn(b, az, z0, ln)

def moss_col(t, th, co):
    n = sin(31 * co.x + 5 * co.z) * sin(27 * co.y - 9 * co.z)
    return mix(MOSS, MOSS_L, 0.55 + 0.45 * n + 0.25 * sin(th))

def moss_vine(b, path, r=0.085):
    pts = [P(az, pr(z) + 0.15 + dr, z) for az, z, dr in path]
    m = 26
    b.tube(pts, [r * 0.6, r, r * 1.1, r, r * 0.6], 'root', moss_col,
           n=7, k=m, mat=MOSSM, capk=0.8, mod=lambda t, th: 1 + 0.38 * sin(83 * t + 2 * th) * sin(3 * th + 29 * t) + 0.25 * sin(41 * t))
    return cr(pts, m)

def slime(t, th, co):
    return mix(GLOW_M, GLOW_C, 0.25 + 0.6 * t)

def drip(b, p, ln):
    b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.026, 0.015, 0.036], 'root', slime, n=6, k=5, mat=GLOWSKIN, capk=0.9)

def orb(b, c, rad, bone='root'):
    c = V(c)
    b.blob(c, (rad, 0, 0), rad, rad, bone,
           lambda t, th, co: mix(GLOW_M, L(0.78, 0.98, 0.50), ss(0.3, 1.0, (co - c).normalized().dot(V((0.3, -0.5, 0.8))))),
           n=10, k=7, mat=GLOWSKIN)

def twig(b, path, r0=0.036):
    pts = [P(az, egg_r(z) + 0.035, z) for az, z in path]
    b.tube(pts, [r0 * (1 - 0.75 * i / (len(pts) - 1)) for i in range(len(pts))], 'egg',
           lambda t, th, co: mix(BARK_D, BARK, 0.4 + 0.6 * t), n=5, k=3 * len(pts), mat=BARKM, capk=1.5)

def bark(t, th, co):
    return mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th)), MOSS, 0.5 * ss(0.2, 1.0, sin(th)) * (1 - 0.6 * t))

def sprout(b, az, r, bone, hs):
    """Thin pale shoots ending in glowing bulbs."""
    for k, h in enumerate(hs):
        a = az + 0.10 * (k - 1)
        tip = P(a + 0.05, r + 0.12 + 0.05 * k, h)
        b.tube([P(a, r, h - 0.42), P(a, r + 0.09, h - 0.2), tip], [0.022, 0.017, 0.014], bone,
               lambda t, th, co: mix(MOSS, MOSS_L, t), n=5, k=6, mat=MOSSM, caps=(False, False))
        b.tube([tip - Z * 0.02, tip + Z * 0.05, tip + Z * 0.12], [0.03, 0.052, 0.012], bone,
               lambda t, th, co: mix(GLOW_M, GLOW_C, t), n=7, k=5, mat=GLOWSKIN, capk=0.6)

def blade(b, p, d, ln, w=0.05):
    b.tube([p, p + (d * 0.35 + Z * 0.75) * ln, p + (d * 0.9 + Z * 1.0) * ln], [(w, 0.008), (w * 0.8, 0.007), (0.006, 0.004)], 'root',
           lambda t, th, co: mix(MOSS, MOSS_L, 0.25 + 0.75 * t), n=4, k=5, up=Z.cross(d).cross(d) if abs(d.z) < 0.9 else None,
           mat=MOSSM, capk=1.0)

def nest(b):
    rng = random.Random(9)
    b.tube([(0, 0, 0.0), (0, 0, 0.05), (0, 0, 0.11), (0, 0, 0.14)], [1.50, 1.44, 1.05, 0.4], 'root',
           lambda t, th, co: mix(EARTH, EARTH_L, 0.5 + 0.5 * sin(6 * co.x + 1) * sin(5 * co.y) + 0.3 * sin(17 * co.x) * sin(19 * co.y)),
           n=26, k=6, up=(1, 0, 0), mat=MOSSM, capk=0.1, caps=(False, True),
           mod=lambda t, th: 1 + 0.07 * sin(5 * th + 1) + 0.05 * sin(11 * th) + 0.03 * sin(17 * th + 2))
    for k in range(8):                                    # roots sprawling from under the calyx, forked at the tips
        az = AZW - 0.55 + k * 2 * pi / 8 + rng.uniform(-0.15, 0.15)
        w = [rng.uniform(-0.2, 0.2) for _ in range(2)]
        far = rng.uniform(1.42, 1.72)
        pts = [P(az, 0.62, 0.20), P(az + w[0] * 0.5, 1.02, 0.17), P(az + w[0], far - 0.30, 0.09), P(az + w[1], far, 0.03)]
        b.tube(pts, [0.105, 0.085, 0.055, 0.014], 'root', bark, n=6, k=8, mat=BARKM, capk=1.5)
        s = 1 if k % 2 else -1
        b.tube([pts[2], P(az + w[0] + s * 0.20, far - 0.12, 0.05), P(az + w[0] + s * 0.34, far + 0.02, 0.03)],
               [0.045, 0.03, 0.01], 'root', bark, n=5, k=5, mat=BARKM, capk=1.5)
    for az, ln in ((AZW + 0.42, 0.60), (AZW - 0.50, 0.46)):   # armoured claws under the calyx
        knee = P(az, 1.08, 0.30)
        b.tube([P(az, 0.80, 0.22), knee, P(az + 0.05, 1.08 + ln * 0.55, 0.16)], [(0.12, 0.10), (0.125, 0.105), (0.085, 0.07)],
               'root', chitin(rng.random()), n=8, k=6, mat=CHITIN, e=3.5)
        b.spine(P(az + 0.05, 1.06 + ln * 0.5, 0.16), P(az + 0.10, 1.10 + ln, 0.02), 0.075, 'root', c0=HORN, c1=HORN_L, mat=CHITIN)
    for az, r, ln in ((AZW - 0.9, 1.28, 0.24), (AZW - 0.75, 1.42, 0.18), (AZW + 0.75, 1.40, 0.22), (AZW + 0.05, 1.50, 0.17),
                      (AZW + 1.7, 1.38, 0.26), (AZW + 1.85, 1.30, 0.20), (AZW + 2.9, 1.36, 0.24), (AZW - 2.0, 1.40, 0.26),
                      (AZW - 2.15, 1.30, 0.19), (AZW + 3.6, 1.42, 0.22)):
        blade(b, P(az, r, 0.08), P(az + rng.uniform(-0.6, 0.6), 1, 0), ln)

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.25), None)
    bone('egg', (0, 0, 0.25), (0, 0, 1.25), 'root')
    bone('core', (0, 0, 0.45), (0, 0, 1.30), 'root')
    bone('cap', (0, 0, 2.0), (0, 0, 2.45), 'egg')
    for i in range(NSH):
        a = sh_az(i)
        bone('sh%d' % i, P(a, egg_r(Z_CUP), Z_CUP), P(a, egg_r(1.65), 1.65), 'egg')
    bone('eye', W, W + WN * 0.3, 'sh0')
    g = W + (WX * GSPOT[0] + WY * GSPOT[1]) * RW + WN * 0.06
    bone('glow', g, g + WN * 0.15, 'eye')
    bone('sproutL', P(AZL, 1.12, 0.75), P(AZL, 1.2, 1.25), 'root')
    bone('sproutR', P(AZR, 1.25, 0.10), P(AZR, 1.35, 0.60), 'root')
    shell(b)
    window(b)
    sac(b)
    calyx(b)
    nest(b)
    # moss vines: one from the left shoulder of the calyx down across the front, one from the right down to the ground
    v1 = moss_vine(b, [(AZW - 1.75, 1.04, 0.0), (AZW - 1.15, 0.86, 0.02), (AZW - 0.50, 0.62, 0.03), (AZW + 0.10, 0.44, 0.04), (AZW + 0.62, 0.36, 0.0)])
    v2 = moss_vine(b, [(AZW + 1.75, 0.98, 0.0), (AZW + 1.20, 0.74, 0.03), (AZW + 0.80, 0.46, 0.08), (AZW + 0.42, 0.20, 0.22), (AZW + 0.20, 0.07, 0.40)], r=0.075)
    for i, ln in ((7, 0.20), (12, 0.30), (16, 0.17), (20, 0.24)):
        drip(b, v1[i] - Z * 0.06, ln)
    for i, ln in ((5, 0.26), (10, 0.18)):
        drip(b, v2[i] - Z * 0.06, ln)
    twig(b, [(AZW - 0.95, 0.74), (AZW - 0.62, 0.96), (AZW - 0.40, 1.04), (AZW - 0.12, 1.20)])
    twig(b, [(AZW - 0.62, 0.96), (AZW - 0.66, 1.14), (AZW - 0.52, 1.30)], r0=0.026)
    twig(b, [(AZW + 1.05, 0.80), (AZW + 0.86, 1.02), (AZW + 0.90, 1.24), (AZW + 0.74, 1.40)])
    twig(b, [(AZW + 0.86, 1.02), (AZW + 0.66, 1.12), (AZW + 0.56, 1.10)], r0=0.026)
    orb(b, v1[3] + P(AZW - 1.5, 0.10, 0.02), 0.085)       # the cluster in the moss on the left
    orb(b, v1[5] + P(AZW - 1.2, 0.09, 0.03), 0.055)
    orb(b, v1[6] + P(AZW - 1.1, 0.08, -0.05), 0.04)
    orb(b, P(AZW - 0.85, 1.36, 0.17), 0.12)               # on the ground
    orb(b, P(AZW + 0.95, 1.46, 0.11), 0.07)
    orb(b, P(AZW + 2.4, 1.34, 0.13), 0.09)
    sprout(b, AZL, 1.14, 'sproutL', (1.18, 1.36, 1.24))
    sprout(b, AZR, 1.26, 'sproutR', (0.50, 0.66, 0.56))

AZL, AZR = AZW - radians(100), AZW + radians(96)       # the sprouts, in silhouette from the game camera

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)

def tilt(az, deg):
    """Rotation that tips something standing at azimuth az outward (top away from the egg's axis)."""
    return Matrix.Rotation(radians(deg), 4, V((-sin(az), cos(az), 0)))

NI = 48
def idle(f):
    """One slow breath per loop; the plates lift one after the other as the larva turns inside, the window bulges
    and its coil turns to and fro, the glowing heart beats twice, the sprouts sway."""
    ph = 2 * pi * f / NI
    fk, scales = {}, {}
    fk['root'] = (I4,)
    fk['egg'] = (Rx(radians(1.3) * sin(ph)) @ Ry(radians(1.5) * sin(ph + 1.3)),)
    scales['egg'] = 1 + 0.04 * sin(ph - 0.6)
    for i in range(NSH):
        bump = max(0.0, sin(ph - i * 2 * pi / NSH)) ** 2
        fk['sh%d' % i] = (tilt(sh_az(i), 3.6 * bump), P(sh_az(i), 0.014 * bump, 0))
    fk['cap'] = (Rx(radians(2.2) * sin(ph * 2 + 0.5)), (0, 0, 0.024 * max(0.0, sin(2 * ph + 1.0)) ** 2))
    fk['eye'] = (Matrix.Rotation(radians(34) * sin(ph), 4, WN), WN * (0.012 + 0.034 * (0.5 - 0.5 * cos(2 * ph))))
    beat = max(0.0, sin(2 * ph)) ** 3
    fk['glow'] = (I4, WN * 0.012 * beat)
    scales['glow'] = 1 / (1 + 1.5 * beat)                # squashed along the normal = wider: the glow breathes
    fk['core'] = (Rz(radians(22) * sin(ph)), (0, 0, 0))
    scales['core'] = 1 + 0.04 * sin(2 * ph)
    fk['sproutL'] = (tilt(AZL, 5 * sin(ph + 0.4)) @ Rz(radians(3) * sin(ph)), (0, 0, 0))
    fk['sproutR'] = (tilt(AZR, 6 * sin(ph + 2.0)) @ Rz(radians(4) * sin(ph + 1.1)), (0, 0, 0))
    return fk, planted, scales

NH = 24
BURST = 9
CAP_AZ = AZW + radians(150)
def hatch(f):
    """Frames 0-9 the egg swells in two heaves, shakes and its seams gape; at 9 it tears: the cap is thrown off to
    the back and tumbles to the ground, the four shards peel outward and drop onto the calyx, the sac with the
    coiled larva swells free and turns."""
    fk, scales = {}, {}
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')], f)
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 4, 0, 'o')], f)
    fk['root'] = (I4,)
    fk['egg'] = (Ry(radians(2.8) * shake * sin(f * 2.6)) @ Rx(radians(2.2) * shake * sin(f * 3.4 + 1)),)
    scales['egg'] = 1 - 0.09 * curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i'), (BURST + 4, 0.1, 'o'), (NH, 0, 's')], f)
    for i in range(NSH):
        az = sh_az(i)
        t0 = BURST + (0, 1.2, 0.5, 1.8)[i]
        end = (100, 118, 108, 124)[i]
        ang = curve([(t0, 8 * swell, 's'), (t0 + 7, end + 6, 'i'), (t0 + 9, end - 4, 'o'), (t0 + 11, end, 's')], f) if f > t0 else 8 * swell
        out = curve([(t0, 0, 's'), (t0 + 3, 0.26, 'o'), (t0 + 8, 0.44, 's')], f)
        drop = curve([(t0, 0, 's'), (t0 + 2, 0.06, 'o'), (t0 + 7, -0.40, 'i'), (t0 + 9, -0.36, 'o'), (t0 + 11, -0.40, 's')], f)
        fk['sh%d' % i] = (Rz(radians(12 * (i % 2 * 2 - 1)) * ss(t0, t0 + 8, f)) @ tilt(az, ang), P(az, out + 0.02 * swell, drop))
    u = max(0.0, (f - BURST) / 11.0)
    uu = min(u, 1.0)
    bounce = 0.10 * sin(pi * (u - 1) / 0.36) if 1 < u < 1.36 else 0.0
    fk['cap'] = (tilt(CAP_AZ, 5 * swell * sin(f * 2.2) * (f <= BURST) + 165 * uu ** 0.9),
                 P(CAP_AZ, 1.85 * uu, 4 * 0.55 * uu * (1 - uu) - 1.84 * uu * uu + bounce) + V((0, 0, 0.03 * swell)))
    fk['eye'] = (I4, WN * 0.05 * swell * (f <= BURST))
    fk['glow'] = (I4, (0, 0, 0))
    scales['glow'] = 1 / (1 + 1.5 * swell * (f <= BURST))
    rise = curve([(BURST, 0, 's'), (BURST + 5, 1, 'o'), (NH, 0.8, 's')], f)
    fk['core'] = (Rz(radians(70) * rise), (0, 0, 0.14 * rise))
    scales['core'] = 1 + 0.05 * swell * (f <= BURST) + curve([(BURST, 0, 's'), (BURST + 4, 0.20, 'o'), (BURST + 9, 0.07, 's'), (NH, 0.12, 's')], f)
    push = curve([(BURST, 0, 's'), (BURST + 4, 1, 'o'), (BURST + 9, 0.5, 's'), (NH, 0.6, 's')], f)
    fk['sproutL'] = (tilt(AZL, 22 * push + 3 * shake * sin(f * 2.6)), (0, 0, 0))
    fk['sproutR'] = (tilt(AZR, 18 * push + 3 * shake * sin(f * 2.6 + 1)), (0, 0, 0))
    return fk, planted, scales

# The unit is not mirror symmetric (window, vines, twigs sit on one side), so the kit's mirrored side view would
# paint a second window on the far side: 'side' is used unmirrored and a 'left' view from +Y paints the other half.
import unitkit, json
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views2(ob, limb_bones):
    _set_views(ob, limb_bones)
    r, up, cx, cz, w, _, _ = unitkit.VIEWS['side']
    unitkit.VIEWS['side'] = (r, up, cx, cz, w, False, False)
    unitkit.VIEWS['left'] = (-r, up, -cx, cz, w, False, False)

def write_jobs2(unit):
    left = unitkit.VIEWS.pop('left')
    _write_jobs(unit)
    unitkit.VIEWS['left'] = left
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    back = ('This render shows the BACK of the egg, the side away from the window: here the shell has only leathery plates with '
            'golden seams, no translucent window, no embryo and no glowing heart anywhere. ')
    jobs['paint_left'] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_left.png'), side['ref'][1]],
                          'prompt': side['prompt'].replace('Flat even #808080', back + 'Flat even #808080')}
    top = ('Seen from above the dome of the egg shows only leathery plates with golden seams: paint no window, no embryo and no '
           'glowing heart on the dome; the window is only the thin lens at the lower right edge of the egg. ')
    jobs['paint_top']['prompt'] = jobs['paint_top']['prompt'].replace('Flat even #808080', top + 'Flat even #808080')
    json.dump(jobs, open(path, 'w'), indent=1)
unitkit.set_views, unitkit.write_jobs = set_views2, write_jobs2

# TEXELS: what follows paints the hidden inside
def plate_rgb(Pt, N, f, crease, seam, gem, seed):
    """Linear colour of scorpion plates: bronze with a teal sheen, lit from above and dark underneath; crease, seam
    and gem are 0..1 masks of the dark gap between plates, the glowing orange line beside it and the green gem."""
    c = _lerp(_fill(Pt, BR_D), BR, _sm(-0.35, 0.25, _noise(Pt, seed, 5.0)))
    c = _lerp(c, TEALS, 0.7 * _sm(-0.05, 0.30, _noise(Pt, seed + 1, 3.2)))
    c = _lerp(c, BR_L, 0.6 * _sm(0.10, 0.85, N[:, 2]))
    c = c * (0.42 + 0.58 * _sm(-0.75, 0.15, N[:, 2]))[:, None]
    c = _lerp(c, BR_L, 0.5 * np.exp(-(_noise(Pt, seed + 2, 19.0) / 0.09) ** 2) * _sm(0.1, 0.7, N[:, 2]))
    c = _lerp(c, L(0.03, 0.02, 0.015), 0.92 * crease)
    c = _lerp(c, SEAM, 0.9 * seam)
    c = _lerp(c, mix(GEM, (0, 0, 0), 0.55), _sm(0.18, 0.40, gem))
    c = _lerp(c, GEM, _sm(0.40, 0.65, gem))
    return _lerp(c, GEM_L, _sm(0.80, 0.98, gem))

def embryo_rgb(Pt, N):
    """Tail, sting and claws: a dark crease and a thin glowing seam between the tail segments, a green gem on the
    outward face of every second one, cracked claws with one gem each, pale horn at the finger tips and the sting."""
    dist, idx, near = _polyline(Pt, COIL)
    tail = ((dist < 0.27) & (idx < NC - 1.5)).astype(np.float32)
    ph = (idx + 0.5) % SR                                              # the crease ring sits at SR - 0.5
    out = near.copy(); out[:, 2] = 0
    out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
    face = np.einsum('ij,ij->i', N, out + np.array((0, 0, 0.35), np.float32))
    gem = np.exp(-((ph - 1.5) / 0.38) ** 2) * _sm(0.80, 1.02, face) * (np.floor((idx + 0.5) / SR) % 2 == 0) * tail
    for s in (1, -1):                                                  # one gem on the back of each pincer
        g = np.array(claw_paths(s)[1][0][1].lerp(claw_paths(s)[1][0][2], 0.45) + P(AZH + s * 0.6, 0.13, 0), np.float32)
        gem = np.maximum(gem, np.exp(-(np.linalg.norm(Pt - g, axis=1) / 0.055) ** 2))
    c = plate_rgb(Pt, N, ph / SR, np.exp(-((ph - (SR - 0.5)) / 0.32) ** 2) * tail,
                  np.maximum(np.exp(-((ph - (SR - 1.15)) / 0.12) ** 2) * tail, 0.6 * _veins(Pt, 13, 6.0, 0.025) * (1 - tail)), gem, 11)
    horn = np.maximum(_sm(1.42, 1.50, Pt[:, 2]) * (1 - tail) * (dist > 0.24) * (Pt[:, 2] < 1.70), _sm(0.08, 0.22, dist) * (idx > NC + 2.9))
    return np.ones(len(Pt), bool), _lerp(c, HORN_L, 0.9 * horn)

def sac_rgb(Pt, N):
    """The sac: dark wet olive membrane in long folds with mottling, thin veins and wet highlights, darker where the
    tail and the claws press into it; the heart glowing through it with veins running to it; the embryo's back plates
    above the heart; pale slime on the crown and in the threads."""
    r = np.hypot(Pt[:, 0], Pt[:, 1])
    az = np.arctan2(Pt[:, 1], Pt[:, 0])
    z = Pt[:, 2]
    rel, body, f, nb = sac_relief(az, z)
    da = wrap(az - AZH)
    t = np.clip((z - SZ0) / (SZ1 - SZ0), 0, 1)
    fold = np.sin(7 * az + 3 * np.sin(5 * t)) * np.sin(pi * t)
    c = _lerp(_fill(Pt, L(0.03, 0.08, 0.04)), L(0.16, 0.30, 0.10), _sm(-0.7, 0.8, fold))
    c = _lerp(c, L(0.36, 0.48, 0.17), 0.6 * _sm(0.55, 1.0, fold))
    c = _lerp(c, L(0.09, 0.22, 0.20), 0.55 * _sm(0.05, 0.4, _noise(Pt, 21, 2.6)))
    c = _lerp(c, L(0.30, 0.20, 0.10), 0.45 * _sm(0.12, 0.45, _noise(Pt, 25, 3.4)))
    c = _lerp(c, L(0.52, 0.56, 0.22), 0.55 * _veins(Pt, 22, 5.5, 0.022))
    c = _lerp(c, L(0.62, 0.78, 0.40), 0.5 * np.exp(-(_noise(Pt, 26, 17.0) / 0.08) ** 2) * _sm(0.25, 0.8, N[:, 2]))
    hd = np.sqrt((da * 0.62) ** 2 + (z - HZ) ** 2)
    ray = _veins(Pt, 23, 4.0, 0.05)
    hc = _lerp(_fill(Pt, L(0.10, 0.34, 0.10)), L(0.34, 0.80, 0.20), _sm(0.40, 0.14, hd))
    hc = _lerp(hc, L(0.80, 1.0, 0.52), _sm(0.15, 0.03, np.sqrt((da * 0.62 + 0.03) ** 2 + (z - HZ - 0.04) ** 2)))
    hc = _lerp(hc, L(0.05, 0.20, 0.07), 0.7 * ray * _sm(0.05, 0.16, hd))
    c = _lerp(c, hc, _sm(0.40, 0.17, hd))
    pc = plate_rgb(Pt, N, f, np.maximum(_sm(0.86, 0.98, f), _sm(0.75, 0.15, body) * (body > 0)),
                   np.exp(-((f - 0.80) / 0.06) ** 2) * _sm(0.5, 1.0, body),
                   np.exp(-((f - 0.36) / 0.16) ** 2) * np.exp(-((da - 0.32 * np.where(nb % 2 == 0, 1, -1)) / 0.13) ** 2), 31)
    pc = pc * (0.80 + 0.35 * (1 - f))[:, None]
    c = _lerp(c, pc, _sm(0.0, 0.3, body))
    dist, idx, _ = _polyline(Pt, COIL)
    rr = np.interp(idx, np.arange(len(COIL_R)), np.array(COIL_R, np.float32))
    ao = _sm(1.8, 1.0, dist / rr)
    for s in (1, -1):
        arm, hand, f1, f2 = claw_paths(s)
        for pts, w in ((arm[0], 0.19), (hand[0], 0.27), (list(f1), 0.10), (list(f2), 0.09)):
            ao = np.maximum(ao, _sm(w, w * 0.55, _polyline(Pt, pts)[0]))
    c = c * (1 - 0.75 * ao)[:, None]
    c = _lerp(c, L(0.46, 0.62, 0.22), 0.5 * _sm(2.02, 2.16, z) * _sm(-0.2, 0.5, _noise(Pt, 24, 6.0)))
    c = c * (0.40 + 0.60 * _sm(0.55, 1.05, z))[:, None]               # its foot is deep in the cup
    sr = np.array([sac_r(v) for v in z], np.float32) * (1 + rel)
    thread = _sm(1.05, 1.13, r / np.maximum(sr, 0.05)) * (z > 1.0) * (z < 1.6)
    c = _lerp(c, L(0.30, 0.42, 0.14), thread)
    return np.ones(len(Pt), bool), _lerp(c, L(0.70, 0.80, 0.42), 0.6 * thread * _sm(0.2, 0.8, N[:, 2]))

INSIDE = {EMB: embryo_rgb, SACM: sac_rgb}

# ------------------------------------------------------------------ the inside, painted per texel into the atlas
# The game keeps of a material only the atlas colour and one emission strength, so the hollows, veins and wet
# highlights of the parts the Hatch clip bares are written into the atlas here (as brood_lord_cocoon does).
import numpy as np

def _noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    G = np.random.RandomState(seed).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    Q = P * freq + 100.0
    i = np.floor(Q).astype(int)
    f = Q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * G[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out

def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def _lerp(a, b, f):
    return a + (np.array(b, np.float32) - a) * np.asarray(f, np.float32)[:, None]

def _fill(P, c):
    return np.tile(np.array(c, np.float32), (len(P), 1))

def _veins(P, seed, freq, width, warp=0.05):
    """A net of thin lines (0..1): the zero crossings of a warped noise."""
    w = np.stack([_noise(P, seed + 1 + k, freq * 1.3) for k in range(3)], 1) * warp
    return np.exp(-(_noise(P + w, seed, freq) / width) ** 2)

def _polyline(P, pts):
    """(distance, index along the polyline as a float, nearest point) of the points P to the polyline pts."""
    best = np.full(len(P), 1e9, np.float32); idx = np.zeros(len(P), np.float32); near = np.zeros((len(P), 3), np.float32)
    A = np.array([tuple(p) for p in pts], np.float32)
    for i in range(len(A) - 1):
        a, d = A[i], A[i + 1] - A[i]
        u = np.clip(((P - a) @ d) / max(float(d @ d), 1e-9), 0, 1)
        q = a + u[:, None] * d
        dist = np.linalg.norm(P - q, axis=1)
        m = dist < best
        best[m] = dist[m]; idx[m] = i + u[m]; near[m] = q[m]
    return best, idx, near

def inside_texels(ob, R=2048):
    """Repaints the atlas texels of the INSIDE materials from their rest position and normal: INSIDE[material] is
    fn(P, N) -> (mask, linear colours)."""
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8)
    for t in range(T):          # the kit's rasterisation (bake_atlas), so the texels are the same ones
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W_ = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W_ @ co[tv[t]]
        nor[ys, xs] = W_ @ cn[tl[t]]
        mat[ys, xs] = tm[t]
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
    path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
    out = ((np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    n = 0
    for mi, fn in INSIDE.items():
        ys, xs = np.nonzero(mat == mi)
        if not len(ys):
            continue
        m, rgb = fn(pos[ys, xs], nor[ys, xs])
        out[ys[m], xs[m]] = np.clip(rgb[m], 0, 1)
        n += int(m.sum())
    filled = mat >= 0
    for _ in range(8):          # grow the islands into the empty texels around them, as the kit does
        f = filled.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(path)
    print('PAINT inside: %d texels' % n, flush=True)

_bake_atlas, _use_atlas = unitkit.bake_atlas, unitkit.use_atlas
def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    inside_texels(ob, R)
unitkit.bake_atlas = bake_atlas
def use_atlas(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the inside texels again, without a new projection
        inside_texels(ob)
    _use_atlas(ob)
unitkit.use_atlas = use_atlas

UNIT = dict(
    slug='lurker_egg',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/lurker_egg_idle.png',
    describe='a leathery olive-green egg of large plates with thin golden seams and one big translucent window showing a glowing coiled embryo, held by a calyx of iridescent slate chitin scales with horn spikes, draped with moss, twigs and slime, on a mossy mound with roots and glowing orbs',
    paint_style='glossy dark olive-green leathery egg plates with thin glowing golden seams, one large translucent jelly window with a bright green glowing heart and a curled embryo inside, iridescent slate-purple and teal chitin armour scales with orange rims, brown-orange horn spikes with pale tips, bright moss, brown twigs and roots, green slime drips, small glowing green orbs and bulb sprouts, grass.',
    materials=MATS,
    build=build,
    legs=[],
    frame=((0, 0, 1.18), 3.05),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
)
if __name__ == '__main__':
    run(UNIT, __file__)
