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
]
SHELL, GLOWSKIN, GLOW, LEAF, BARKM, CHITIN, MOSSM = range(7)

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

def sac(b):
    """The glowing sac inside the shell and the coiled larva on it (seen through the cracks and after the hatch)."""
    k = 12
    pts = [V((0, 0, CZ - 0.04 - 0.78 * EH * cos(pi * (i + 0.5) / k))) for i in range(k)]
    rad = [egg_r(CZ - EH * cos(pi * (i + 0.5) / k)) * 0.78 for i in range(k)]

    heart = P(AZW, 0.60, CZ + 0.10)

    def col(t, th, co):
        """Wet dark-olive membrane with a net of pale veins and the heart's glow on the window side, so the bared
        sac matches the painted shell instead of being one bright blob."""
        c = mix(L(0.05, 0.13, 0.06), L(0.15, 0.27, 0.10), 0.5 + 0.5 * sin(3 * th + 4 * t))
        v = sin(6 * th + 3 * sin(9 * t)) * sin(15 * t + 2 * sin(3 * th))
        c = mix(L(0.62, 0.56, 0.18), c, ss(0.0, 0.30, abs(v)))
        c = mix(c, L(0.24, 0.38, 0.14), 0.5 * ss(0.75, 1.0, t))
        return mix(c, L(0.50, 0.90, 0.32), 0.8 * ss(0.36, 0.08, (co - heart).length))
    b.tube(pts, rad, 'core', col, n=22, k=20, mat=SHELL, capk=0.3)
    coil, cr_ = [], []                                   # the larva: a segmented coil wound round the sac
    n = 34
    for i in range(n):
        u = i / (n - 1)
        z = 0.72 + 1.20 * u
        a = AZW - 1.0 + 2 * pi * 1.6 * u
        coil.append(P(a, egg_r(z) * 0.80 + 0.01, z))
        cr_.append(0.10 * (0.45 + 0.55 * sin(pi * min(u * 1.25, 1.0)) ** 0.7) * (1 + 0.16 * (i % 3 == 0)))
    def larva_col(t, th, co):                              # dark back, pale belly, a darker ring per segment
        c = mix(L(0.06, 0.12, 0.08), L(0.22, 0.32, 0.14), 0.5 + 0.5 * sin(th))
        return mix(c, L(0.66, 0.62, 0.30), 0.8 * ss(0.5, 0.95, sin(2 * pi * t * (n - 1) / 3)))
    b.tube(coil, cr_, 'core', larva_col, n=7, mat=SHELL, capk=1.2)
    for i in range(4, n - 2, 4):                          # its back spines
        p = coil[i]
        out = V((p.x, p.y, 0)).normalized()
        b.spine(p, p + (out + Z * 0.5).normalized() * 0.15, 0.03, 'core', c0=HORN_D, c1=HORN_L, mat=CHITIN)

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
