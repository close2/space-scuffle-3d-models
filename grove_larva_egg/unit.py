"""Grove Larva Egg (sylvan_swarm): the immobile morph stage of the grove larva. A big green egg of raised plates
with glowing golden seams and one translucent plate behind which something glows and turns, sitting in a nest of
roots, dark crystals, thorny vines with curled tips, leaves, glowing mushrooms and orbs. No Walk, no Attack.
Run: ../kit/unit.sh grove_larva_egg nopaint stills quick

The shell is one lofted grid coloured by a Voronoi pattern of plates. Its faces are dealt, plate by plate, to the
bones `egg` (the cup that stays in the nest), `sh0`..`sh4` (five side shards) and `cap`, so the Hatch clip tears
it along the seams. Inside sits a glowing sac on `core`, seen through the cracks and after the hatch."""
import sys, os, random
from math import acos, atan2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
P_MID = L(0.40, 0.68, 0.24); P_LIGHT = L(0.68, 0.88, 0.40); P_RIM = L(0.18, 0.46, 0.20); P_TEAL = L(0.28, 0.56, 0.46)
GOLD = L(1.0, 0.76, 0.24); GOLD_D = L(0.92, 0.56, 0.14)
GLOW_C = L(0.86, 1.0, 0.50); GLOW_M = L(0.44, 0.90, 0.22); GLOW_D = L(0.20, 0.58, 0.20)
BARK = L(0.56, 0.40, 0.24); BARK_D = L(0.40, 0.27, 0.17); MOSS = L(0.46, 0.58, 0.24); SHOOT = L(0.50, 0.66, 0.28)
SLATE = L(0.42, 0.38, 0.54); SLATE_L = L(0.56, 0.68, 0.78); SLATE_D = L(0.30, 0.26, 0.38); RIMO = L(0.90, 0.58, 0.22)
EARTH = L(0.44, 0.38, 0.32); EARTH_L = L(0.56, 0.52, 0.46)
THORN = L(0.80, 0.68, 0.42)

MATS = [
    dict(name='Shell', rough=0.34, coat=0.45, emit=0.15),
    dict(name='Glowskin', rough=0.30, coat=0.4, emit=0.35),
    dict(name='Glow', color=L(0.45, 1.0, 0.25), emit=1.4, rough=0.3),
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Bark', rough=0.62, coat=0.1),
    dict(name='Crystal', rough=0.25, coat=0.7),
    dict(name='Sac', rough=0.35, coat=0.5, emit=0.12),   # no paint view sees it: dim, so it does not read as a neon blob
]
SHELL, GLOWSKIN, GLOW, LEAF, BARKM, CRYSTAL, SAC = range(7)

# ------------------------------------------------------------------ egg layout
CZ, EH, ER = 1.30, 1.08, 0.84          # centre height, half height, radius scale
NU, NV, V0, V1 = 88, 52, 0.05, 0.985   # shell grid
AZW, VW, RW = radians(-55), 0.53, 0.27 # the glowing plate: azimuth (toward the game camera), height 0..1, radius
NSH = 5
Z_CUP, Z_CAP = 0.98, 1.88              # plates centred below / above belong to the cup / the cap

def egg_pt(az, v, k=1.0):
    phi = pi * v
    r = ER * sin(phi) * (1 + 0.16 * cos(phi)) * k
    return V((r * cos(az), r * sin(az), CZ - EH * cos(phi) * k + (1 - k) * 0.0))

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

def seeds():
    rng = random.Random(11)
    out = [W.copy()]
    n = 40
    for k in range(n):
        v = acos(1 - 2 * (k + 0.5) / n) / pi + rng.uniform(-0.012, 0.012)
        p = egg_pt(k * 2.39996 + rng.uniform(-0.12, 0.12), min(max(v, 0.03), 0.97))
        if (p - W).length > 0.50:
            out.append(p)
    return out
SEEDS = seeds()
TINT = [random.Random(5 + i).random() for i in range(len(SEEDS))]

def group_of(i):
    s = SEEDS[i]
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
    b.charts.append([2 * pi * ER, pi * EH, []])
    data = {}
    for j in range(NV + 1):
        v = V0 + (V1 - V0) * j / NV
        for i in range(NU):
            az = 2 * pi * i / NU
            p0 = egg_pt(az, v)
            c, edge = nearest(p0)
            plate = ss(0.008, 0.045, edge)
            s = SEEDS[c]
            hi = 0.45 + 1.6 * (p0.z - s.z) + 0.5 * (TINT[c] - 0.5)
            body = mix(P_MID, P_LIGHT, hi)
            body = mix(body, P_TEAL, 0.55 * ss(1.5, 0.4, p0.z) + 0.25 * ss(0.2, -0.8, cos(az - AZW)))
            col = mix(mix(GOLD_D, GOLD, ss(0.0, 0.02, edge)), mix(P_RIM, body, ss(0.04, 0.15, edge)), plate)
            data[i, j] = (p0 + egg_n(az, v) * 0.04 * plate, col, edge)
    made = {}

    def vx(i, j, g):
        key = (i % NU, j, g)
        if key not in made:
            p, col, _ = data[i % NU, j]
            made[key] = b.vert(p, col, g, j / NV)
        return made[key]
    circ, hgt = 2 * pi * ER, pi * EH
    for j in range(NV):
        for i in range(NU):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            c, edge = nearest(sum((data[a % NU, c_][0] for a, c_ in q), V((0, 0, 0))) / 4)
            g = GROUP[c]
            b.face([vx(a, c_, g) for a, c_ in q], [(a / NU * 11, c_ / NV * 7) for a, c_ in q], SHELL,
                   [(a / NU * circ, c_ / NV * hgt) for a, c_ in q])
    top = egg_pt(0, 1.0)
    pv = b.vert(V((0, 0, top.z + 0.03)), mix(P_MID, P_LIGHT, 0.6), 'cap', 1.0)
    for i in range(NU):
        b.face([vx(i, NV, 'cap'), vx(i + 1, NV, 'cap'), pv], [(i / NU * 11, 7), ((i + 1) / NU * 11, 7), ((i + 0.5) / NU * 11, 7.2)],
               SHELL, [(i / NU * circ, hgt), ((i + 1) / NU * circ, hgt), ((i + 0.5) / NU * circ, hgt)])

def swirl(centre, normal, r, spot=(-0.3, 0.3)):
    """Colour function of a glowing disc: a bright core off centre and spiral bands, fading to plate green."""
    ax = normal.orthogonal().normalized()
    ay = normal.cross(ax)

    def fn(t, th, co):
        d = co - centre
        x, y = d.dot(ax) / r, d.dot(ay) / r
        rr = sqrt(x * x + y * y)
        band = 0.5 + 0.5 * cos(2 * atan2(y, x) + 7.5 * rr)
        # muted: the paint covers the outer face, these colours show on the inner face once the plate has fallen
        c = mix(L(0.42, 0.74, 0.26), L(0.12, 0.38, 0.14), ss(0.25, 0.75, band))
        c = mix(L(0.66, 0.90, 0.42), c, ss(0.05, 0.42, sqrt((x - spot[0]) ** 2 + (y - spot[1]) ** 2)))
        return mix(c, P_MID, ss(0.82, 1.0, rr))
    return fn

def sac(b):
    """The glowing sac inside the shell (seen through opening cracks and after the hatch)."""
    k = 14
    pts = [V((0, 0, CZ - 0.02 - 0.80 * EH * cos(pi * (i + 0.5) / k))) for i in range(k)]
    rad = [egg_r(CZ - EH * cos(pi * (i + 0.5) / k)) * 0.80 for i in range(k)]

    def col(t, th, co):
        # no paint view sees the sac, so its vertex colours carry the painted look: deep green coils (the shape of
        # what grows inside), thin pale veins, dark toward the nest, a lighter crown
        band = ss(0.3, 0.7, 0.5 + 0.5 * cos(3 * th + 11 * t))
        c = mix(L(0.10, 0.30, 0.12), L(0.30, 0.62, 0.18), band)
        c = mix(c, L(0.62, 0.84, 0.34), 0.7 * ss(0.80, 0.97, 0.5 + 0.5 * cos(5 * th - 23 * t)))
        c = mix(c, L(0.86, 0.66, 0.26), 0.5 * ss(0.90, 1.0, 0.5 + 0.5 * cos(2 * th + 31 * t)))
        c = mix(c, L(0.05, 0.14, 0.08), 0.55 * ss(0.55, 0.0, t))
        return mix(c, L(0.58, 0.86, 0.36), 0.40 * ss(0.78, 1.0, t))
    b.tube(pts, rad, 'core', col, n=28, k=30, mat=SAC, capk=0.3)

# ------------------------------------------------------------------ nest
def P(az, r, z):
    return V((r * cos(az), r * sin(az), z))

def spiral(c, e1, e2, r0, r1, turns, n):
    """Points of a curl in the plane (e1, e2) about c, entered at c - e1 * r0 going along +e2."""
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = pi - 2 * pi * turns * u
        r = r0 + (r1 - r0) * u
        out.append(c + (e1 * cos(a) + e2 * sin(a)) * r)
    return out

def bark(t, th, co):
    return mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th)), MOSS, 0.40 * ss(0.3, 1.0, sin(th)) * (0.4 + 0.6 * t))

def vine_col(t, th, co):
    return mix(mix(BARK, MOSS, ss(0.1, 0.6, t)), SHOOT, ss(0.55, 1.0, t))

def vine(b, stem, curl, bone, r0=0.085):
    pts = cr(stem, 9)[:-1] + curl
    m = len(pts)
    b.tube(pts, [r0 * (1 - 0.8 * i / (m - 1)) for i in range(m)], bone, vine_col, n=6, mat=BARKM, capk=1.0)
    return pts

def side_vine(b, az, bone, leafside):
    rd = P(az, 1, 0)
    c = P(az, 1.40, 1.50)
    pts = vine(b, [P(az - 0.25, 1.30, 0.04), P(az - 0.10, 1.10, 0.45), P(az + 0.04, 1.08, 0.90),
                   P(az, 1.18, 1.28), c - rd * 0.17 - Z * 0.03], spiral(c, rd, Z, 0.17, 0.05, 1.3, 14), bone)
    for i, ln in ((3, 0.10), (5, 0.12), (7, 0.09)):
        p = pts[i]
        b.spine(p, p + (rd * 0.8 + Z * 0.5).normalized() * ln, 0.022, bone, c0=BARK, c1=THORN, mat=BARKM)
    tg = P(az + pi / 2, 1, 0) * leafside
    for i, (ln, w, up) in ((4, (0.56, 0.16, 0.35)), (6, (0.46, 0.13, 0.6))):
        p = pts[i]
        b.leaf(p, p + (tg * 0.8 + rd * 0.5 + Z * up).normalized() * ln, w, bone, Z, teeth=2)
        tg = -tg

def front_vine(b):
    """The vine that climbs the cup in front and ends in a curl, dripping slime."""
    az = AZW - 0.22
    tg = -P(az + pi / 2, 1, 0)
    rr = egg_r(0.86) + 0.085
    c = P(az, rr, 0.86)
    pts = vine(b, [P(AZW + 0.75, 1.45, 0.04), P(AZW + 0.55, 1.12, 0.26), P(AZW + 0.30, 0.98, 0.50),
                   P(AZW + 0.02, rr + 0.01, 0.70), c - tg * 0.14], spiral(c, tg, Z, 0.14, 0.045, 1.35, 14), 'root', r0=0.075)
    slime = lambda t, th, co: mix(GLOW_M, GLOW_C, 0.3 + 0.5 * t)
    for i, ln in ((3, 0.20), (5, 0.30), (6, 0.16)):
        p = pts[i] - Z * 0.03
        b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.022, 0.016, 0.034], 'root', slime, n=6, k=5, mat=GLOWSKIN, capk=0.9)
    b.blob(P(AZW + 0.2, 1.30, 0.045), P(AZW + 0.2, 0.2, 0), 0.13, 0.03, 'root', slime, n=8, k=5, mat=GLOWSKIN)
    for i, ln in ((2, 0.09), (4, 0.10)):
        p = pts[i]
        b.spine(p, p + (P(AZW, 1, 0) + Z * 0.6).normalized() * ln, 0.02, 'root', c0=BARK, c1=THORN, mat=BARKM)

def crystal_col(tint):
    def fn(t, th, co):
        c = mix(SLATE_D, mix(SLATE, SLATE_L, tint), 0.5 + 0.5 * cos(th * 2 + 1.0))
        c = mix(c, SLATE_L, 0.6 * ss(0.6, 1.0, t))
        return mix(RIMO, c, ss(0.02, 0.24, t))
    return fn

def flat(b):
    """Facets the part made last (crystals)."""
    for f in b.charts[-1][2]:
        f.smooth = False

def nest(b):
    rng = random.Random(4)
    b.blob((0, 0, 0.05), (1.18, 0, 0), 1.15, 0.17, 'root',
           lambda t, th, co: mix(EARTH, EARTH_L, 0.5 + 0.5 * sin(9 * co.x) * sin(8 * co.y)), n=16, k=8, mat=BARKM)
    for k in range(11):                                   # roots sprawling over the ground
        az = k * 2 * pi / 11 + rng.uniform(-0.15, 0.15)
        w = [rng.uniform(-0.22, 0.22) for _ in range(3)]
        far = rng.uniform(1.35, 1.65)
        pts = [P(az, 0.50, 0.22), P(az + w[0] * 0.4, 0.92, 0.22), P(az + w[0], 1.25, 0.12),
               P(az + w[1], far - 0.25, 0.06), P(az + w[2], far, 0.03)]
        b.tube(pts, [0.125, 0.105, 0.075, 0.05, 0.016], 'root', bark, n=6, k=9, mat=BARKM, capk=1.5)
        if k % 2 == 0:                                    # a fork
            s = 1 if k % 4 else -1
            b.tube([pts[2], P(az + w[0] + s * 0.22, 1.38, 0.07), P(az + w[0] + s * 0.36, far - 0.1, 0.03)],
                   [0.05, 0.035, 0.012], 'root', bark, n=5, k=6, mat=BARKM, capk=1.5)
    for k in range(9):                                    # the crown of crystals that holds the egg
        az = AZW + 0.35 + k * 2 * pi / 9 + rng.uniform(-0.1, 0.1)
        h = rng.uniform(0.70, 1.05)
        w = rng.uniform(0.20, 0.26)
        rd = P(az, 1, 0)
        b.tube([P(az, 0.84, 0.10), P(az, 0.93, 0.12 + h * 0.55), P(az + rng.uniform(-0.1, 0.1), 1.02, 0.12 + h)],
               [(w, w * 0.55), (w * 0.9, w * 0.45), (0.02, 0.015)], 'root', crystal_col(rng.random()),
               n=6, up=rd, mat=CRYSTAL, capk=1.0, e=1.5)
        flat(b)
    for az, ln in ((AZW - 0.75, 0.62), (AZW + 0.05, 0.55), (AZW + 1.0, 0.60), (AZW + 2.6, 0.58), (AZW - 2.2, 0.6)):
        w = 0.17                                          # talons lying outward on the ground
        b.tube([P(az, 1.00, 0.27), P(az, 1.00 + ln * 0.55, 0.26), P(az, 1.00 + ln, 0.05)],
               [(w, w * 0.7), (w * 0.9, w * 0.62), (0.02, 0.015)], 'root', crystal_col(rng.random()),
               n=6, k=5, mat=CRYSTAL, capk=1.0, e=1.5)
        flat(b)
    orb = lambda c, r: (lambda t, th, co: mix(GLOW_M, GLOW_C, ss(0.2, 1.0, (co - c).normalized().dot(V((0.3, -0.5, 0.8))))))
    for az, r, rad in ((AZW - 0.62, 1.28, 0.16), (AZW + 1.30, 1.24, 0.13)):
        c = P(az, r, rad + 0.07)
        b.blob(c, (rad, 0, 0), rad, rad, 'root', orb(c, rad), n=10, k=7, mat=GLOWSKIN)
    cap_c = lambda t, th, co: mix(GLOW_D, GLOW_C, 0.3 + 0.7 * t)
    for az, r, h in ((AZW - 1.0, 1.36, 0.30), (AZW - 0.86, 1.47, 0.22), (AZW - 1.14, 1.48, 0.17),
                     (AZW + 1.62, 1.34, 0.28), (AZW + 1.80, 1.42, 0.19), (AZW + 1.50, 1.46, 0.16)):
        p = P(az, r, 0.04)                                # glowing mushrooms
        b.tube([p, p + Z * h], [0.022, 0.016], 'root', GLOW_M, n=5, mat=GLOWSKIN, caps=(False, False))
        b.tube([p + Z * (h - 0.02), p + Z * (h + 0.03), p + Z * (h + 0.07)], [0.075, 0.055, 0.012], 'root', cap_c,
               n=8, mat=GLOWSKIN, capk=0.5)
    for az, r, ln, lift in ((AZW + 0.42, 1.45, 0.42, 0.25), (AZW - 1.5, 1.35, 0.40, 0.45), (AZW + 2.1, 1.30, 0.38, 0.4),
                            (AZW + 3.3, 1.35, 0.40, 0.4)):
        p = P(az, r, 0.14)                                # leaves at the rim of the nest
        b.leaf(p, p + (P(az + 0.5, 1, 0) + Z * lift).normalized() * (ln + 0.12), 0.16, 'root', Z, teeth=2)

AZL, AZR = AZW + radians(88), AZW - radians(96)       # side vines, in silhouette from the game camera

def sh_az(i):
    return AZW + i * 2 * pi / NSH

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.25), None)
    bone('egg', (0, 0, 0.25), (0, 0, 1.25), 'root')
    bone('core', (0, 0, 0.45), (0, 0, 1.30), 'root')
    bone('cap', (0, 0, 1.95), (0, 0, 2.40), 'egg')
    for i in range(NSH):
        a = sh_az(i)
        bone('sh%d' % i, P(a, egg_r(Z_CUP), Z_CUP), P(a, egg_r(1.65), 1.65), 'egg')
    bone('eye', W, W + WN * 0.3, 'sh0')
    bone('vineL', P(AZL, 1.12, 0.3), P(AZL, 1.15, 1.3), 'root')
    bone('vineR', P(AZR, 1.12, 0.3), P(AZR, 1.15, 1.3), 'root')
    shell(b)
    ax = WN.orthogonal().normalized()
    b.blob(W + WN * 0.02, ax * RW, RW, 0.06, 'eye', swirl(W, WN, RW), up=WN, n=16, k=9, mat=GLOWSKIN)
    sac(b)
    nest(b)
    front_vine(b)
    side_vine(b, AZL, 'vineL', 1)
    side_vine(b, AZR, 'vineR', -1)

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)

def tilt(az, deg):
    """Rotation that tips something standing at azimuth az outward (top away from the egg's axis)."""
    return Matrix.Rotation(radians(deg), 4, V((-sin(az), cos(az), 0)))

NI = 48
def idle(f):
    """Slow breathing of the whole egg, the plates lifting one after the other as something turns inside, the
    glowing plate swelling and its light turning, the vines swaying."""
    ph = 2 * pi * f / NI
    fk, scales = {}, {}
    fk['root'] = (I4,)
    fk['egg'] = (Rx(radians(1.2) * sin(ph)) @ Ry(radians(1.4) * sin(ph + 1.3)),)
    scales['egg'] = 1 + 0.035 * sin(ph - 0.6)
    for i in range(NSH):
        bump = max(0.0, sin(2 * ph - i * 2 * pi / NSH)) ** 2
        fk['sh%d' % i] = (tilt(sh_az(i), 3.2 * bump), P(sh_az(i), 0.012 * bump, 0))
    lift = max(0.0, sin(2 * ph + 1.0)) ** 2
    fk['cap'] = (Rx(radians(2.0) * sin(ph * 2 + 0.5)), (0, 0, 0.022 * lift))
    fk['eye'] = (Matrix.Rotation(radians(38) * sin(ph), 4, WN), WN * (0.012 + 0.03 * (0.5 - 0.5 * cos(2 * ph))))
    fk['core'] = (Rz(radians(20) * sin(ph)), (0, 0, 0))
    scales['core'] = 1 + 0.04 * sin(2 * ph)
    fk['vineL'] = (tilt(AZL, 3.5 * sin(ph + 0.4)) @ Rz(radians(2.5) * sin(ph)), (0, 0, 0))
    fk['vineR'] = (tilt(AZR, 3.5 * sin(ph + 2.0)) @ Rz(radians(2.5) * sin(ph + 1.1)), (0, 0, 0))
    return fk, planted, scales

NH = 24
BURST = 9
CAP_AZ = AZW - radians(48)
def hatch(f):
    """Frames 0-9 the egg swells, shakes and its seams gape; at 9 it bursts: the cap is thrown off and tumbles to
    the ground, the five shards topple outward and drop onto the nest, the glowing sac inside swells free."""
    fk, scales = {}, {}
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')], f)
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 4, 0, 'o')], f)
    fk['root'] = (I4,)
    fk['egg'] = (Ry(radians(2.6) * shake * sin(f * 2.6)) @ Rx(radians(2.0) * shake * sin(f * 3.4 + 1)),)
    scales['egg'] = 1 - 0.085 * curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i'), (BURST + 4, 0.1, 'o'), (NH, 0, 's')], f)
    for i in range(NSH):
        az = sh_az(i)
        t0 = BURST + (i * 2) % NSH * 0.6
        end = 108 + 9 * ((i * 3) % NSH)
        ang = curve([(0, 0, 's'), (t0, 7 * swell, 's'), (t0 + 7, end + 6, 'i'), (t0 + 9, end - 4, 'o'), (t0 + 11, end, 's')], f) if f > t0 else 7 * swell
        out = curve([(t0, 0, 's'), (t0 + 3, 0.22, 'o'), (t0 + 8, 0.36, 's')], f)
        drop = curve([(t0, 0, 's'), (t0 + 2, 0.06, 'o'), (t0 + 7, -0.50, 'i'), (t0 + 9, -0.46, 'o'), (t0 + 11, -0.50, 's')], f)
        fk['sh%d' % i] = (Rz(radians(14 * (i % 2 * 2 - 1)) * ss(t0, t0 + 8, f)) @ tilt(az, ang), P(az, out + 0.02 * swell, drop))
    u = max(0.0, (f - BURST) / 11.0)
    uu = min(u, 1.0)
    bounce = 0.10 * sin(pi * (u - 1) / 0.36) if 1 < u < 1.36 else 0.0
    fk['cap'] = (tilt(CAP_AZ, 5 * swell * sin(f * 2.2) * (f <= BURST) + 168 * uu ** 0.9),
                 P(CAP_AZ, 1.75 * uu, 4 * 0.42 * uu * (1 - uu) - 1.82 * uu * uu + bounce) + V((0, 0, 0.03 * swell)))
    fk['eye'] = (I4, (0, 0, 0))
    rise = curve([(BURST, 0, 's'), (BURST + 5, 1, 'o'), (NH, 0.8, 's')], f)
    fk['core'] = (Rz(radians(50) * rise), (0, 0, 0.16 * rise))
    scales['core'] = 1 + 0.05 * swell * (f <= BURST) + curve([(BURST, 0, 's'), (BURST + 4, 0.20, 'o'), (BURST + 9, 0.08, 's'), (NH, 0.13, 's')], f)
    push = curve([(BURST, 0, 's'), (BURST + 5, 1, 'o'), (BURST + 10, 0.55, 's'), (NH, 0.65, 's')], f)
    fk['vineL'] = (tilt(AZL, 20 * push + 2 * shake * sin(f * 2.6)), (0, 0, 0))
    fk['vineR'] = (tilt(AZR, 20 * push + 2 * shake * sin(f * 2.6 + 1)), (0, 0, 0))
    return fk, planted, scales

# ------------------------------------------------------------------ paint views
# The egg is not mirror-symmetric (plate pattern, the glowing plate, the front vine), so the side paint must not be
# mirrored onto the far half: that would paint a second glowing plate and seams across the plates there. The far
# half gets its own paint view 'back' (seen from +Y) instead.
import json
import unitkit as _kit
_set_views, _write_jobs = _kit.set_views, _kit.write_jobs

def _views(ob, limb_bones):
    _set_views(ob, limb_bones)
    for n in ('side', 'side_body'):
        VIEWS[n] = VIEWS[n][:5] + (False,) + VIEWS[n][6:]
    _, up, cr_, cu, w, _, _ = VIEWS['side']
    VIEWS['back'] = (V((-1, 0, 0)), up, -cr_, cu, w, False, False)

def _jobs(unit):
    back = VIEWS.pop('back')
    _write_jobs(unit)
    VIEWS['back'] = back
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_back'] = {'ref': [r.replace('ref_side.png', 'ref_back.png') for r in side['ref']],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact view of the far side')
                          .replace(' one translucent plate with a bright green glow and a curled shape inside,', '')
                          .replace('Flat even', 'This far side shows only ordinary green plates: no translucent or glowing plate, '
                                   'no window, nothing inside the egg visible, and the seams run exactly where the render has them. Flat even')}
    json.dump(jobs, open(path, 'w'), indent=1)
_kit.set_views, _kit.write_jobs = _views, _jobs

UNIT = dict(
    slug='grove_larva_egg',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grove_larva_egg_idle.png',
    describe='a big green egg of raised plates with glowing golden seams and one translucent glowing plate, in a nest of roots, dark crystals, thorny curled vines, leaves and glowing mushrooms',
    paint_style='glossy leaf-green egg plates with lighter centres and glowing golden-orange seams, one translucent plate with a bright green glow and a curled shape inside, dark slate-purple crystals with orange rims, brown mossy roots and vines with curled tips, green slime drips, small glowing green mushrooms and orbs, green leaves.',
    materials=MATS,
    build=build,
    limb_bones=('vine',),
    legs=[],
    frame=((0, 0, 1.12), 2.95),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
)
if __name__ == '__main__':
    run(UNIT, __file__)
