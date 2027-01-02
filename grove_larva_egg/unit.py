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
    dict(name='Sac', rough=0.35, coat=0.5, emit=0.12, paint=False),   # no paint view sees it: inside_texels writes its texels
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

# ------------------------------------------------------------------ the grub
# Hatch turns the core by 40 to 50 degrees: the grub's belly is built at AZC, so that after the turn the game camera
# sees its flank with the orange spots in the middle, the face to the right and the back plates to the left.
AZC = AZW + radians(5)
GZ0, GZ1 = CZ - 0.02 - 0.80 * EH * cos(pi * 0.5 / 14), CZ - 0.02 + 0.80 * EH * cos(pi * 0.5 / 14)
GT0, GT1, GNS = 0.05, 0.765, 7     # the body segments lie between these shares of the height; above is the head
GBACK = 1.45                       # half width (radians) of the back plates

def wrap(a):
    return (a + pi) % (2 * pi) - pi

def grub_axis(t):
    """(x, y) of the grub's axis at t = 0 (tail, in the cup) .. 1 (crown of the head): the head is bowed to the belly."""
    u = np.clip((t - 0.62) / 0.38, 0, 1)
    o = 0.10 * u * u * (3 - 2 * u)
    return o * cos(AZC), o * sin(AZC)

def grub_parts(a, t):
    """Where on the grub the azimuth a (from the belly) and height share t lie, as 0..1 masks and coordinates:
    body (below the neck), seg (position up the segment), plate (back plates and head shield), leg, spot, eye, gem, jaw."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    sm = lambda e0, e1, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = wrap(a)
    s = (t - GT0) / (GT1 - GT0) * GNS
    body = sm(GT0 - 0.01, GT0 + 0.01, t) * sm(GT1 + 0.008, GT1 - 0.008, t)
    seg = s % 1.0
    back = np.abs(wrap(a - pi))
    plate = np.maximum(sm(GBACK, GBACK - 0.10, back) * sm(0.29, 0.31, t) * body,
                       sm(1.75, 1.62, back) * sm(GT1 + 0.01, GT1 + 0.03, t) * sm(0.99, 0.95, t) * sm(0.02, 0.10, t - 0.86 + 0.10 * (back / 1.7) ** 2 + 0.2))
    plate = np.maximum(plate, sm(1.30, 1.18, back + 2.2 * (0.97 - t)) * sm(GT1 + 0.02, GT1 + 0.04, t))   # the shield narrows to the brow
    leg = (G(a - 0.40, 0.12) + G(a + 0.40, 0.12)) * G(seg - 0.5, 0.24) * body * sm(0.8, 1.2, s)
    spot = (G(a - 1.15, 0.13) + G(a + 1.15, 0.13)) * G(seg - 0.5, 0.30) * body * sm(0.8, 1.2, s)
    eye = (G(a - 0.60, 0.13) + G(a + 0.60, 0.13)) * G(t - 0.872, 0.030)
    gem = G(a, 0.17) * G(t - 0.935, 0.032)
    jaw = (G(a - 0.17, 0.09) + G(a + 0.17, 0.09)) * G(t - 0.805, 0.024)
    return dict(body=body, seg=seg, s=s, plate=plate, leg=leg, spot=spot, eye=eye, gem=gem, jaw=jaw, back=back)

def grub_relief(a, t):
    """Relief of the grub as a share of its radius: swelling segments with creases, shingled back plates, stubby legs,
    the neck, and on the head the brow shield, eyes, forehead gem and jaws."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    p = grub_parts(a, t)
    bulge = np.abs(np.sin(pi * p['s'])) ** 0.55 * p['body']
    h = 0.075 * bulge * (1 - p['plate']) + p['plate'] * (0.055 + 0.065 * (1 - p['seg']) ** 0.8 * p['body'])
    h = h + 0.10 * p['leg'] * (1 + 0.5 * (p['s'] > 4)) + 0.025 * p['spot']
    h = h - 0.085 * G(t - GT1, 0.020) * (1 - 0.5 * (p['back'] < 1.2))
    h = h + 0.045 * G(wrap(a), 1.0) * G(t - 0.86, 0.075) + 0.05 * p['eye'] + 0.055 * p['gem'] + 0.075 * p['jaw']
    return h - 0.22 * (lambda u: u * u * (3 - 2 * u))(np.clip((t - 0.72) / 0.23, 0, 1))      # the head is slimmer than the body

def sac(b):
    """The grove larva curled upright in the egg (seen through opening cracks and after the hatch): a fat ringed grub
    with dark shingled back plates, orange flank spots, stubby legs and a bowed head with a brow shield, two feelers
    with glowing tips, and slime strands to the shards. No paint view sees it: inside_texels paints the material Sac."""
    k = 14
    ts = [(i + 0.5) / k for i in range(k)]
    zs = [CZ - 0.02 - 0.80 * EH * cos(pi * t) for t in ts]
    pts = [V((*[float(v) for v in grub_axis((z - GZ0) / (GZ1 - GZ0))], z)) for z in zs]
    rad = [egg_r(CZ - EH * cos(pi * t)) * 0.80 for t in ts]
    # the tube's ring angle th runs from +Y toward +X: azimuth = pi/2 - th
    b.tube(pts, rad, 'core', L(0.50, 0.70, 0.36), n=36, k=38, mat=SAC, capk=0.3, up=(1, 0, 0),
           mod=lambda t, th: 1 + float(grub_relief(pi / 2 - th - AZC, t)))

    def on(a, t, lift=0.0):
        ax = grub_axis(t)
        z = GZ0 + (GZ1 - GZ0) * t
        r = egg_r(z + 0.02) * 0.80 * (1 + float(grub_relief(a, t))) + lift
        return V((float(ax[0]) + r * cos(AZC + a), float(ax[1]) + r * sin(AZC + a), z))
    for s in (1, -1):                                    # feelers laid back along the head, glowing bulbs at their tips
        path = [on(s * 0.45, 0.975, -0.01), on(s * 0.95, 0.975, 0.03), on(s * 1.45, 0.955, 0.04), on(s * 1.80, 0.915, 0.035)]
        b.tube(path, [0.030, 0.024, 0.02, 0.018], 'core', L(0.40, 0.48, 0.22), n=5, k=7, mat=SAC, caps=(True, False))
        b.blob(path[-1] - Z * 0.03, Z * 0.06, 0.05, 0.05, 'core', GLOW_C, n=7, k=5, mat=GLOWSKIN)
    for i in range(1, NSH):     # slime strands from the grub to the foot of each side and rear shard, drawn out as it falls
        az = sh_az(i)
        p0 = on(az - radians(45) - AZC, 0.55, -0.05)
        p1 = V((egg_r(1.18) * cos(az), egg_r(1.18) * sin(az), 1.18)) * 1.0 - V((cos(az), sin(az), 0)) * 0.02
        name = 'sh%d' % i
        b.tube([p0, p0.lerp(p1, 0.5), p1], [0.055, 0.016, 0.040],
               (lambda name: lambda t, co: [('core', 1 - ss(0.15, 0.85, t)), (name, ss(0.15, 0.85, t))])(name),
               L(0.40, 0.66, 0.20), n=5, k=7, mat=SAC, capk=1.0)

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

# TEXELS: what follows paints the hidden inside
G_BODY = L(0.56, 0.70, 0.42); G_PALE = L(0.86, 0.91, 0.68); G_CREASE = L(0.22, 0.36, 0.17); G_OLIVE = L(0.40, 0.52, 0.24)
G_PLATE = L(0.17, 0.15, 0.21); G_PLATE_L = L(0.36, 0.36, 0.46); G_TEAL = L(0.13, 0.36, 0.32); G_RIM = L(0.62, 0.40, 0.18)
G_SPOT = L(1.0, 0.56, 0.10); G_SPOT_L = L(1.0, 0.80, 0.36); G_LEG = L(0.42, 0.34, 0.14)

def grub_rgb(Pt, N):
    """Linear colour of the grub at the rest-pose points Pt with normals N: pale green rings, lighter on every swell
    and down the belly, dark wet creases; orange spots ringed dark on the flanks; slate back plates with a teal sheen,
    brown rims, glowing seams under each overlap and green gems; olive legs; a pale face with dark eyes, brown jaws
    and the glowing forehead gem; lit from above, dark where it sinks into the cup; slime strands."""
    z = Pt[:, 2]
    t = np.clip((z - GZ0) / (GZ1 - GZ0), 0, 1)
    ax = grub_axis(t)
    a = wrap(np.arctan2(Pt[:, 1] - ax[1], Pt[:, 0] - ax[0]) - AZC)
    r = np.hypot(Pt[:, 0] - ax[0], Pt[:, 1] - ax[1])
    p = grub_parts(a, t)
    bulge = np.abs(np.sin(pi * p['s'])) ** 0.55 * p['body'] + (1 - p['body'])
    belly = _sm(1.3, 0.3, np.abs(a))
    c = _lerp(_fill(Pt, G_CREASE), G_BODY, _sm(0.05, 0.55, bulge))
    c = _lerp(c, G_PALE, 0.75 * _sm(0.70, 1.0, bulge) * (0.45 + 0.55 * belly))
    c = _lerp(c, G_OLIVE, 0.45 * _sm(0.0, 0.4, _noise(Pt, 61, 3.0)) * (1 - belly))
    c = _lerp(c, G_PALE, 0.5 * (t > GT1) * _sm(1.6, 0.6, np.abs(a)))                  # the face
    c = _lerp(c, G_CREASE, 0.7 * np.exp(-((t - GT1) / 0.016) ** 2))                    # the neck
    c = _lerp(c, L(0.30, 0.18, 0.05), _sm(0.10, 0.30, p['spot']))                       # spots: dark ring,
    c = _lerp(c, G_SPOT, _sm(0.30, 0.50, p['spot']))                                    # orange,
    c = _lerp(c, G_SPOT_L, 0.8 * _sm(0.70, 0.95, p['spot']))                            # a light middle
    c = _lerp(c, G_CREASE, 0.6 * _sm(0.12, 0.3, p['leg']) * (1 - _sm(0.3, 0.5, p['leg'])))
    c = _lerp(c, G_LEG, _sm(0.30, 0.60, p['leg']))
    c = _lerp(c, L(0.86, 0.78, 0.50), _sm(0.80, 0.97, p['leg']))
    pc = _lerp(_fill(Pt, G_PLATE), G_TEAL, 0.7 * _sm(-0.05, 0.3, _noise(Pt, 62, 3.4)))
    pc = _lerp(pc, G_PLATE_L, 0.3 * _sm(0.0, 0.5, _noise(Pt, 63, 2.5)))
    f = np.where(p['body'] > 0.5, p['seg'], 0.5)
    pc = _lerp(pc, G_RIM, 0.8 * _sm(0.22, 0.04, f))                                     # the overhanging rim
    pc = _lerp(pc, L(0.03, 0.03, 0.04), 0.9 * _sm(0.86, 0.98, f))                       # the gap under the plate above
    pc = _lerp(pc, GOLD, 0.8 * np.exp(-((f - 0.83) / 0.05) ** 2))
    g = np.exp(-((f - 0.52) / 0.17) ** 2) * np.exp(-((p['back'] - np.where(np.floor(p['s']) % 2 == 0, 0.95, 0.35)) / 0.16) ** 2) * (p['body'] > 0.5)
    pc = _lerp(pc, GLOW_M, _sm(0.4, 0.65, g)); pc = _lerp(pc, GLOW_C, _sm(0.8, 0.98, g))
    edge = p['plate'] * (1 - p['plate']) * 4
    c = _lerp(c, pc, _sm(0.35, 0.65, p['plate']))
    c = _lerp(c, L(0.05, 0.07, 0.05), 0.75 * edge * (p['plate'] < 0.5))                 # the shadow under the plates' side edge
    c = _lerp(c, G_RIM, 0.8 * edge * (p['plate'] >= 0.5))
    c = _lerp(c, L(0.03, 0.05, 0.03), _sm(0.25, 0.50, p['eye']))                        # eyes,
    c = _lerp(c, L(0.75, 0.95, 0.60), _sm(0.93, 0.99, np.exp(-((a - np.sign(a) * 0.56) / 0.13) ** 2) * np.exp(-((t - 0.882) / 0.030) ** 2)))
    c = _lerp(c, L(0.40, 0.24, 0.10), _sm(0.30, 0.60, p['jaw']))                        # jaws,
    c = _lerp(c, L(0.10, 0.30, 0.08), _sm(0.15, 0.35, p['gem']))                        # the forehead gem
    c = _lerp(c, GLOW_M, _sm(0.35, 0.6, p['gem'])); c = _lerp(c, GLOW_C, _sm(0.75, 0.97, p['gem']))
    c = _lerp(c, L(0.50, 0.62, 0.30), 0.25 * _veins(Pt, 64, 6.0, 0.03) * (1 - p['plate']))
    c = c * (0.62 + 0.48 * _sm(-0.7, 0.75, N[:, 2]))[:, None]                           # lit from above
    c = _lerp(c, L(0.95, 1.0, 0.80), 0.45 * np.exp(-(_noise(Pt, 65, 17.0) / 0.08) ** 2) * _sm(0.3, 0.8, N[:, 2]) * (1 - 0.85 * p['plate']))
    c = c * (0.40 + 0.60 * _sm(0.60, 1.10, z))[:, None]                                 # its tail is deep in the cup
    sr = np.array([egg_r(v + 0.02) for v in z], np.float32) * 0.80 * (1 + grub_relief(a, t))
    away = r / np.maximum(sr, 0.05)
    feeler = _sm(1.03, 1.08, away) * (t > 0.84)
    c = _lerp(c, L(0.44, 0.50, 0.22), feeler)
    thread = _sm(1.06, 1.14, away) * (z > 1.0) * (z < 1.5)
    c = _lerp(c, L(0.34, 0.50, 0.16), thread)
    return np.ones(len(Pt), bool), _lerp(c, L(0.74, 0.88, 0.46), 0.6 * thread * _sm(0.2, 0.8, N[:, 2]))

INSIDE = {SAC: grub_rgb}

# ------------------------------------------------------------------ the inside, painted per texel into the atlas
# The game keeps of a material only the atlas colour and one emission strength, so the hollows, veins and wet
# highlights of the parts the Hatch clip bares are written into the atlas here (as brood_lord_cocoon does).
import numpy as np
import unitkit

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
