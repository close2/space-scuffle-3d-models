"""Acid-Burst Beetle Cocoon (slug baneling_cocoon, sylvan_swarm): the immobile morph stage in which a Razor Mantis
ferments into an Acid-Burst Beetle. The husk of a beetle lying on its belly: a big dome of acid-green jelly with the
curled embryo showing through, a hood of dark teal carapace plates over its rear, a bowl of brown vines with glowing
orbs below, an armoured head with glowing eyes and two pincers in front, six folded legs, horn claws on the dome,
slime, roots and leaves. No Walk, no Attack: clips Idle (loop) and Hatch.
Run: ../kit/unit.sh baneling_cocoon nopaint stills quick

The dome is one lofted grid whose faces are dealt to four shard bones `d0`..`d3` along jagged seams, so the Hatch
clip tears it open. The embryo is painted on a round membrane patch (`emb`) lying on the dome toward the game camera;
it turns in the Idle clip and is thrown off in the Hatch. Inside sits the real curled beetle on `core`."""
import sys, os, random
from math import atan2
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
# darker than the keyframe's jelly: these show only where no paint view reaches (under the membrane, inside the bowl)
J_DEEP = L(0.20, 0.38, 0.10); J_MID = L(0.40, 0.60, 0.14); J_LIGHT = L(0.64, 0.80, 0.28); J_PALE = L(0.80, 0.92, 0.52)
E_DARK = L(0.16, 0.36, 0.16); E_MID = L(0.30, 0.52, 0.20); E_LIGHT = L(0.52, 0.72, 0.26)
SLATE = L(0.22, 0.40, 0.40); SLATE_L = L(0.44, 0.66, 0.58); SLATE_D = L(0.13, 0.24, 0.27); PLUM = L(0.42, 0.32, 0.36)
RIMO = L(0.86, 0.52, 0.20)
BARK = L(0.52, 0.38, 0.25); BARK_D = L(0.34, 0.24, 0.18); MOSS = L(0.36, 0.52, 0.18); MOSS_L = L(0.58, 0.74, 0.26)
HORN_D = L(0.40, 0.27, 0.20); HORN_M = L(0.66, 0.46, 0.30); HORN_L = L(0.92, 0.80, 0.60)
GLOW_M = L(0.42, 0.88, 0.20); GLOW_C = L(0.86, 1.0, 0.52)
LEAF_D = L(0.20, 0.46, 0.22); LEAF_L = L(0.46, 0.70, 0.30)

MATS = [
    dict(name='Jelly', rough=0.14, coat=1.0, emit=0.30),
    dict(name='Glowskin', rough=0.30, coat=0.5, emit=0.55),
    dict(name='Glow', rough=0.3, coat=0.5, emit=0.60),          # painted: a constant colour reads as flat neon
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Bark', rough=0.65, coat=0.1),
    dict(name='Horn', rough=0.30, coat=0.5),
    dict(name='Chitin', rough=0.26, coat=0.8, emit=0.10),
    dict(name='Amber', rough=0.2, coat=1.0, emit=0.30),         # painted resin drops
    # the tick in the dome is hidden in every paint view: inside_texels writes the texels of these two
    dict(name='Embryo', rough=0.32, coat=0.6, emit=0.08, paint=False),
    dict(name='Acid', rough=0.14, coat=1.0, emit=0.45, paint=False),
]
JELLY, GLOWSKIN, GLOW, LEAF, BARKM, HORNM, CHITIN, AMBERM, EMB, ACIDM = range(10)

# ------------------------------------------------------------------ dome layout
C = V((0.0, 0.0, 0.98))                 # centre of the jelly dome
RX, RY, RZ = 0.95, 0.86, 0.84
PHI0, PHI1 = radians(7), radians(131)   # the dome grid runs from near the pole down into the bowl
NU, NV = 48, 20
AZS = radians(-60)                      # a seam faces the game camera (under the membrane patch)
NSH = 4
HL = V((0.62, -0.42, 0.66)).normalized()   # where the jelly is lit brightest
WN = V((0.46, -0.76, 0.46)).normalized()   # axis of the membrane patch (unit-sphere direction)
WX = V((0.75, 0.43, 0)).normalized()       # right, as the game camera sees it
WY = WN.cross(WX)
RHO = 0.60                                 # angular radius of the patch

def P(az, r, z):
    return V((r * cos(az), r * sin(az), z))

def nrm_at(p):
    d = p - C
    return V((d.x / RX ** 2, d.y / RY ** 2, d.z / RZ ** 2)).normalized()

def D(d, o=0.0):
    """Point of the dome in unit-sphere direction d, lifted o off the surface."""
    p = C + V((RX * d.x, RY * d.y, RZ * d.z))
    return p + nrm_at(p) * o

def E(az, phi, o=0.0):
    """Point of the dome at azimuth az and polar angle phi (0 = top)."""
    return D(V((sin(phi) * cos(az), sin(phi) * sin(az), cos(phi))), o)

def udir(p):
    d = p - C
    return V((d.x / RX, d.y / RY, d.z / RZ)).normalized()

def seam_a(az, phi):
    """Azimuth measured from the first seam, with the zigzag of the tear."""
    zig = abs(((phi * 5.2) % 2.0) - 1.0) - 0.5
    return (az - AZS + 0.20 * zig * ss(0.1, 0.5, phi)) % (2 * pi)

def shard_of(az, phi):
    return min(int(seam_a(az, phi) / (2 * pi / NSH)), NSH - 1)

def sh_az(i):
    return AZS + (i + 0.5) * 2 * pi / NSH

def jelly(p):
    d = udir(p)
    h = d.dot(HL)
    c = mix(J_DEEP, J_MID, ss(-0.7, 0.45, h))
    c = mix(c, J_LIGHT, 0.85 * ss(0.45, 0.97, h))
    c = mix(c, J_DEEP, 0.35 * (0.5 + 0.5 * sin(6 * d.x + 2) * sin(5 * d.y + 1) * sin(7 * d.z)))     # soft mottling
    web = ss(0.10, 0.0, abs(sin(7 * d.y + 5 * d.z + 2 * sin(6 * d.x)))) * ss(0.05, -0.35, d.x)   # webbing under the hood
    c = mix(c, J_PALE, 0.6 * web)
    return mix(c, J_DEEP, 0.7 * ss(0.62, 0.42, p.z))

def dome(b):
    circ, hgt = 2 * pi * RX, (PHI1 - PHI0) * RZ
    b.charts.append([circ, hgt, []])
    data = {}
    for j in range(NV + 1):
        phi = PHI0 + (PHI1 - PHI0) * j / NV
        for i in range(NU):
            az = 2 * pi * i / NU
            p = E(az, phi)
            a = seam_a(az, phi) % (2 * pi / NSH)
            edge = min(a, 2 * pi / NSH - a) * sin(phi)
            col = mix(J_PALE, jelly(p), 0.25 + 0.75 * ss(0.0, 0.07, edge))
            data[i, j] = (p - nrm_at(p) * 0.02 * ss(0.05, 0.0, edge), col)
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
            g = 'd%d' % shard_of(2 * pi * (i + 0.5) / NU, PHI0 + (PHI1 - PHI0) * (j + 0.5) / NV)
            b.face([vx(a, c_, g) for a, c_ in q], [(a / NU * 9, c_ / NV * 5) for a, c_ in q], JELLY,
                   [(a / NU * circ, c_ / NV * hgt) for a, c_ in q])
    top = E(0, 0)
    pole = {}
    for i in range(NU):
        g = 'd%d' % shard_of(2 * pi * (i + 0.5) / NU, PHI0 * 0.5)
        if g not in pole:
            pole[g] = b.vert(top, jelly(top), g, 0.0)
        b.face([vx(i, 0, g), vx(i + 1, 0, g), pole[g]], [(i / NU * 9, 0), ((i + 1) / NU * 9, 0), ((i + 0.5) / NU * 9, -0.2)],
               JELLY, [(i / NU * circ, 0), ((i + 1) / NU * circ, 0), ((i + 0.5) / NU * circ, 0)])

# ------------------------------------------------------------------ the embryo, painted on the membrane patch
def cap(x, y, ax, ay, bx, by):
    """Distance from (x, y) to the segment a-b."""
    vx, vy, wx, wy = bx - ax, by - ay, x - ax, y - ay
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / (vx * vx + vy * vy + 1e-9)))
    return sqrt((wx - t * vx) ** 2 + (wy - t * vy) ** 2)

BODY = [(-0.16, 0.30, 0.10), (-0.36, 0.14, 0.13), (-0.40, -0.10, 0.13), (-0.26, -0.32, 0.12), (-0.02, -0.41, 0.11),
        (0.22, -0.35, 0.09), (0.37, -0.20, 0.06)]            # the curled body: x, y, half width
LIMBS = [((-0.06, 0.02), (0.12, -0.08), 0.042), ((0.12, -0.08), (0.08, -0.22), 0.036),       # folded legs
         ((0.14, 0.10), (0.30, 0.00), 0.042), ((0.30, 0.00), (0.27, -0.12), 0.036),
         ((-0.02, 0.36), (-0.12, 0.52), 0.03), ((0.10, 0.36), (0.18, 0.52), 0.03)]         # antennae
HEART = (-0.14, 0.06)

def embryo(x, y, base):
    """Colour of the membrane at patch coordinates (x right, y up, about -0.56..0.56)."""
    best, along = 9.0, 0.0
    for i in range(len(BODY) - 1):
        (ax, ay, aw), (bx, by, bw) = BODY[i], BODY[i + 1]
        vx, vy = bx - ax, by - ay
        t = max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
        d = sqrt((x - ax - t * vx) ** 2 + (y - ay - t * vy) ** 2) - (aw + (bw - aw) * t)
        if d < best:
            best, along = d, i + t
    c = base
    c = mix(c, mix(E_DARK, E_MID, 0.5 + 0.5 * sin(along * 9.5)), ss(0.035, -0.02, best))      # segmented body
    c = mix(c, E_LIGHT, 0.55 * ss(-0.04, -0.13, best))
    hd = sqrt(((x - 0.05) / 0.17) ** 2 + ((y - 0.23) / 0.14) ** 2)                            # head
    c = mix(c, mix(E_MID, E_LIGHT, ss(1.0, 0.2, hd)), ss(1.08, 0.9, hd))
    c = mix(c, E_DARK, ss(0.055, 0.03, sqrt((x - 0.10) ** 2 + (y - 0.20) ** 2)))               # eye
    c = mix(c, E_DARK, ss(0.04, 0.02, cap(x, y, 0.16, 0.10, 0.24, 0.07)))                      # mandible
    for (a, b_, w) in LIMBS:
        c = mix(c, E_DARK, 0.9 * ss(w + 0.02, w - 0.01, cap(x, y, a[0], a[1], b_[0], b_[1])))
    c = mix(J_PALE, c, 0.25 + 0.75 * ss(0.02, 0.11, sqrt((x - HEART[0]) ** 2 + (y - HEART[1]) ** 2)))
    return c

def patch_pt(rho, th, o=0.022):
    return D(WN * cos(rho) + (WX * cos(th) + WY * sin(th)) * sin(rho), o)

def membrane(b):
    NR, NS = 11, 32
    b.charts.append([2 * RHO, 2 * RHO, []])

    def mk(rho, th):
        p = patch_pt(rho, th, 0.030 * ss(1.0, 0.45, rho / RHO) + 0.003)
        x, y = sin(rho) * cos(th), sin(rho) * sin(th)
        col = mix(embryo(x, y, jelly(p)), jelly(p), ss(0.80, 1.0, rho / RHO))
        return b.vert(p, col, 'emb', rho / RHO), (0.5 + 0.5 * rho / RHO * cos(th), 0.5 + 0.5 * rho / RHO * sin(th))
    c0 = mk(0.0, 0.0)
    rings = [[mk(RHO * r / NR, 2 * pi * s / NS) for s in range(NS)] for r in range(1, NR + 1)]

    def f(vs):
        b.face([v[0] for v in vs], [(v[1][0] * 4, v[1][1] * 4) for v in vs], JELLY, [(v[1][0] * 2 * RHO, v[1][1] * 2 * RHO) for v in vs])
    for s in range(NS):
        f([c0, rings[0][s], rings[0][(s + 1) % NS]])
        for r in range(NR - 1):
            f([rings[r][s], rings[r + 1][s], rings[r + 1][(s + 1) % NS], rings[r][(s + 1) % NS]])
    g = patch_pt(0.21, atan2(HEART[1], HEART[0]), 0.045)
    b.blob(g, WX * 0.075, 0.075, 0.028, 'glow', GLOW_C, up=nrm_at(g), n=10, k=6, mat=GLOW)

GLOW_P = patch_pt(0.21, atan2(HEART[1], HEART[0]), 0.045)
EMB_P = patch_pt(0.0, 0.0)

# ------------------------------------------------------------------ the tick inside
# The Volatile Tick curled head down in the bowl: its back is a cluster of glowing acid sacs in a dark web, the belly
# and the head shield are brown plates. No paint view sees it: inside_texels paints the materials Embryo and Acid.
TK_PTS = [(-0.36, 0, 0.74), (-0.44, 0, 1.08), (-0.14, 0, 1.36), (0.26, 0, 1.30), (0.46, 0, 1.00), (0.32, 0, 0.76)]
TK_RAD = [(0.13, 0.20), (0.24, 0.36), (0.27, 0.42), (0.24, 0.36), (0.18, 0.27), (0.12, 0.18)]
TK_K = 26
TK_C, TK_R = cr(TK_PTS, TK_K), cr([V(r) for r in TK_RAD], TK_K)
TA0, TA1 = 0.10, 0.70             # the acid back lies between these shares of the length; beyond TA1 is the head shield
TSEG = 11                         # belly plates along the body
BRN = L(0.40, 0.25, 0.13); BRN_D = L(0.15, 0.09, 0.05); BRN_L = L(0.70, 0.50, 0.26); MOSSY = L(0.22, 0.34, 0.12)
ACID_D = L(0.10, 0.34, 0.04); ACID = L(0.42, 0.80, 0.10); ACID_L = L(0.72, 0.95, 0.26); WEBC = L(0.10, 0.11, 0.05)

def tick_pt(t, th, lift=0.0):
    """Point on the tick's body at t = 0 (tail) .. 1 (head) and ring angle th (0 = the back, pi/2 = its left flank)."""
    u = t * (TK_K - 1)
    i = min(int(u), TK_K - 2)
    p, r = TK_C[i].lerp(TK_C[i + 1], u - i), TK_R[i].lerp(TK_R[i + 1], u - i)
    tg = (TK_C[i + 1] - TK_C[i]).normalized()
    side = tg.cross(V((0, 1, 0)))
    return p + side * (cos(th) * (r[0] + lift)) + V((0, 1, 0)) * (sin(th) * (r[1] + lift))

# acid sacs on the back: (t, ring angle, radius); the flank ones are mirrored
SACS = [(0.20, 0.0, 0.15), (0.385, 0.0, 0.19), (0.57, 0.0, 0.16)] + \
       [(t, s * th, r) for s in (1, -1) for t, th, r in ((0.13, 0.75, 0.10), (0.29, 0.95, 0.15), (0.475, 1.0, 0.16), (0.645, 0.9, 0.12),
                                                       (0.20, 1.75, 0.09), (0.385, 1.85, 0.11), (0.56, 1.75, 0.09))]
SAC_P = [tick_pt(t, th, -0.30 * r) for t, th, r in SACS]

def tick_mod(t, th):
    """Relief of the body: belly plates and head shield in shingled rings, the back swollen between the sacs."""
    back = ss(-0.25, 0.15, cos(th)) * ss(TA0 - 0.02, TA0 + 0.03, t) * ss(TA1 + 0.02, TA1 - 0.03, t)
    f = (t * TSEG) % 1.0
    return 1 + (1 - back) * (0.075 * (1 - f) ** 0.7 - 0.03) + 0.02 * back

def beetle(b):
    b.tube(TK_PTS, TK_RAD, 'core', BRN, n=16, k=TK_K, up=(0, 1, 0), mat=EMB, capk=0.7, mod=tick_mod)
    for (t, th, r), p in zip(SACS, SAC_P):
        nr = (tick_pt(t, th, 0.1) - tick_pt(t, th, 0.0)).normalized()
        b.blob(p, nr.orthogonal().normalized() * r, r, r * 0.92, 'core', ACID, up=nr, n=8, k=6, mat=ACIDM)
    b.blob((0.20, 0, 0.72), (-0.16, 0, -0.03), 0.17, 0.15, 'core', BRN_D, n=10, k=7, mat=EMB)
    for t, th, ln in ((0.80, 0.0, 0.20), (0.90, 0.0, 0.15), (0.78, 0.8, 0.15), (0.78, -0.8, 0.15)):     # horns of the head shield
        p0, p1 = tick_pt(t, th, -0.02), tick_pt(t - 0.10, th, ln)
        b.tube([p0, p0.lerp(p1, 0.55) + (p1 - p0).cross(V((0, 1, 0))) * 0.0, p1], [0.055, 0.035, 0.006], 'core',
               lambda t_, th_, co: mix(HORN_D, HORN_L, t_), n=5, k=5, mat=HORNM, caps=(False, True))
    for s in (1, -1):
        b.side = s
        for t in (0.84,):                                                                      # glowing eyes on the shield
            b.blob(tick_pt(t, 1.05, -0.02), (0.045, 0, 0), 0.05, 0.05, 'core', GLOW_C, n=6, k=5, mat=GLOW)
        b.spine((0.06, 0.07, 0.66), (-0.10, 0.03, 0.56), 0.04, 'core', c0=HORN_M, c1=HORN_L)
        for x, z, dx in ((-0.22, 0.92, 0.16), (-0.02, 1.02, 0.10), (0.18, 0.98, -0.02)):       # folded legs
            b.tube([(x, 0.22, z), (x + dx, 0.38, z - 0.14), (x + dx + 0.04, 0.27, z - 0.30)], [0.06, 0.055, 0.018], 'core',
                   BRN, n=6, k=6, mat=EMB)
    b.side = 1

# ------------------------------------------------------------------ husk: hood, bowl, head, pincers, legs
def chitin(tint, e0=0.72):
    def fn(t, th, co):
        n = 0.5 + 0.5 * sin(9 * co.x + 7 * co.y + 3 * tint) * sin(8 * co.z - 5 * co.y)
        c = mix(SLATE_D, mix(SLATE, SLATE_L, 0.3 + 0.5 * tint), 0.35 + 0.65 * ss(-0.6, 0.9, sin(th)))
        c = mix(c, PLUM, 0.45 * n * ss(0.3, -0.5, sin(th)) + 0.25 * n)
        return mix(c, SLATE_L, 0.9 * ss(e0, 0.97, abs(cos(th))))
    return fn

HOOD_AZ = radians(207)                    # the hood sits over the rear, turned toward the game camera's side
HOOD_R = Matrix.Rotation(HOOD_AZ - pi, 3, 'Z')

def hood(b):
    rng = random.Random(4)
    for alpha, bmax, a in ((radians(34), radians(50), 0.28), (radians(62), radians(60), 0.30), (radians(91), radians(54), 0.30),
                           (radians(118), radians(42), 0.24)):
        up0 = HOOD_R @ V((-sin(alpha), 0, cos(alpha)))
        pts, rad = [], []
        for i in range(9):
            be = -bmax + 2 * bmax * i / 8
            pts.append(D(HOOD_R @ V((-sin(alpha) * cos(be), sin(be), cos(alpha) * cos(be))), 0.075))
            rad.append((a * (0.50 + 0.50 * cos(be / bmax * pi / 2) ** 0.6), 0.055))
        ph = rng.uniform(0, 6)
        b.tube(pts, rad, 'hood', chitin(rng.random()), n=10, k=13, up=up0, mat=CHITIN, e=3.4, bend=-0.10, capk=0.7,
               mod=lambda t, th, ph=ph: 1 + 0.10 * sin(t * 17 + ph) * abs(cos(th)) ** 3)
    for al, be, r in ((30, -34, 0.075), (40, -44, 0.05), (58, -50, 0.045)):       # resin drops on the hood, camera side
        al, be = radians(al), radians(be)
        p = D(HOOD_R @ V((-sin(al) * cos(be), sin(be), cos(al) * cos(be))), 0.135)
        b.blob(p, nrm_at(p).orthogonal().normalized() * r, r, r * 0.55, 'hood', AMBER, up=nrm_at(p), n=6, k=5, mat=AMBERM)
    for s in (1, -1):
        b.side = s
        for alpha, b0, a in ((radians(70), radians(62), 0.26), (radians(96), radians(52), 0.30), (radians(121), radians(40), 0.26)):
            pts = [D(V((-sin(alpha) * cos(be), sin(be), cos(alpha) * cos(be))), 0.045)       # woody flank below the hood
                   for be in (b0 + (radians(112) - b0) * i / 5 for i in range(6))]
            b.tube(pts, [(a, 0.05)] * 6, 'body', bark, n=8, up=V((-sin(alpha), 0.6, cos(alpha))), mat=BARKM, e=3.0, capk=0.5,
                   mod=lambda t, th: 1 + 0.05 * sin(t * 13 + 3 * th))
    b.side = 1
    b.tube([D(HOOD_R @ V((-0.72, 0, 0.70)).normalized(), 0.13), D(HOOD_R @ V((-0.95, 0, 0.30)).normalized(), 0.16),
            D(HOOD_R @ V((-0.95, 0, -0.30)).normalized(), 0.15)],
           [(0.10, 0.05), (0.16, 0.06), (0.11, 0.05)], 'hood', chitin(0.9, 0.5), n=8, k=7, up=HOOD_R @ V((-1, 0, 0.3)), mat=CHITIN, e=3.0)

def bark(t, th, co):
    n = 0.5 + 0.5 * sin(13 * atan2(co.y, co.x) + 9 * co.z) * sin(17 * co.z + 3 * co.x)
    c = mix(BARK_D, BARK, n)
    return mix(c, MOSS, 0.55 * ss(0.55, 0.9, sin(5 * atan2(co.y, co.x) + 6 * co.z)))

def vine(b, path, r0, r1, bone='body', o=0.07):
    pts = [E(radians(az), radians(phi), o) for az, phi in path]
    m = len(pts)
    b.tube(pts, [r0 + (r1 - r0) * i / (m - 1) for i in range(m)], bone,
           lambda t, th, co: mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th)), MOSS_L, 0.45 * ss(0.4, 1.0, sin(th + 20 * t))),
           n=6, k=3 * m, mat=BARKM, capk=1.2)

def orb(b, c, n, r, bone='body', ring=None):
    n = V(n).normalized()
    ax = n.orthogonal().normalized()
    big = r > 0.09
    if big:
        b.blob(c - n * r * 0.3, ax * r * 1.4, r * 1.4, r * 0.6, bone, ring or mix(BARK_D, BARK, 0.4), up=n, n=10, k=5, mat=BARKM)
    b.blob(c + n * r * 0.1, ax * r, r, r * 0.75, bone,
           lambda t, th, co: mix(GLOW_M, J_PALE, ss(0.2, 1.0, (co - c).normalized().dot(V((0.4, -0.4, 0.8)).normalized()))),
           up=n, n=10 if big else 7, k=7 if big else 4, mat=GLOWSKIN)

def bowl(b):
    b.tube([(0, 0, 0.05), (0, 0, 0.20), (0, 0, 0.42), (0, 0, 0.60), (0, 0, 0.70)],
           [(0.60, 0.70), (0.86, 1.00), (0.94, 1.07), (0.90, 1.02), (0.80, 0.92)], 'body', bark, n=28, k=9, up=(1, 0, 0),
           mat=BARKM, caps=(False, False),
           mod=lambda t, th: 1 + 0.035 * sin(9 * th + 14 * t) + 0.025 * sin(17 * th - 9 * t))
    for s in (1, -1):
        b.side = s
        vine(b, [(96, 128), (108, 108), (124, 90), (132, 70), (126, 52)], 0.075, 0.03)
        vine(b, [(150, 128), (140, 112), (146, 92), (156, 76)], 0.065, 0.03)
        vine(b, [(124, 90), (112, 78), (104, 62)], 0.04, 0.015)
        vine(b, [(62, 130), (72, 116), (90, 110), (108, 108)], 0.06, 0.05)
        vine(b, [(30, 130), (36, 118), (30, 106)], 0.06, 0.02)
        for az, phi, r in ((118, 106, 0.17), (140, 116, 0.085), (97, 121, 0.07), (136, 92, 0.06), (78, 124, 0.055), (153, 102, 0.05)):
            p = E(radians(az), radians(phi), 0.11)
            orb(b, p, nrm_at(p) + V((0, 0, 0.1)), r)
    b.side = 1

def head(b):
    # collar plate lying on the front of the dome, with resin on it
    cpts = [E(0, radians(82), 0.07), E(0, radians(102), 0.09), E(0, radians(120), 0.16), V((1.12, 0, 0.60))]
    b.tube(cpts, [(0.12, 0.04), (0.40, 0.07), (0.44, 0.08), (0.30, 0.07)], 'body', chitin(0.7, 0.6), n=12, k=9,
           up=(0.85, 0, 0.5), mat=CHITIN, e=3.2, bend=-0.22, capk=0.8)
    b.blob((1.20, 0, 0.42), (0.33, 0, -0.08), 0.38, 0.28, 'body', chitin(0.5, 0.85), n=14, k=9, mat=CHITIN, e=2.7)
    b.blob((1.20, 0, 0.62), (0.26, 0, -0.10), 0.26, 0.07, 'body', chitin(1.0, 0.55), n=10, k=7, mat=CHITIN, e=3.0,
           up=(0.3, 0, 1))                                                                         # brow plate
    b.spot((1.32, 0, 0.66), (0.3, 0, 1), 0.035, 'body', color=GLOW_C)
    for s in (1, -1):
        b.side = s
        for d, r in ((V((0.93, 0.24, -0.02)), 0.075), (V((0.92, 0.30, -0.16)), 0.055)):
            p = D(d.normalized(), 0.15)
            b.blob(p, nrm_at(p).orthogonal().normalized() * r, r, r * 0.55, 'body', AMBER, up=nrm_at(p), n=6, k=5, mat=AMBERM)
        ec = V((1.30, 0.325, 0.44))
        en = V((0.35, 1, 0.25))
        orb(b, ec, en, 0.115, ring=SLATE_D)
        orb(b, V((1.50, 0.17, 0.52)), V((0.8, 0.5, 0.5)), 0.04)
        b.spine((1.44, 0.12, 0.30), (1.66, 0.03, 0.10), 0.055, 'body', c0=HORN_D, c1=HORN_L, mid=(1.60, 0.13, 0.24))
        b.spine((1.36, 0.20, 0.25), (1.50, 0.16, 0.08), 0.035, 'body', c0=HORN_D, c1=HORN_L)
    b.side = 1

def joint(b, p, r, bone):
    b.blob(p, (0, 0, r), r, r, bone, mix(RIMO, BARK, 0.35), n=7, k=5, mat=CHITIN)

def limb_col(tint):
    def fn(t, th, co):
        c = mix(SLATE_D, mix(SLATE, SLATE_L, tint), 0.3 + 0.7 * ss(-0.5, 0.9, sin(th)))
        return mix(c, mix(RIMO, BARK, 0.3), 0.7 * max(ss(0.08, 0.0, t), ss(0.92, 1.0, t)))
    return fn

def claw(b, p0, mid, tip, r, bone):
    b.tube([p0, mid, tip], [r, r * 0.7, r * 0.08], bone, lambda t, th, co: mix(mix(HORN_D, HORN_M, ss(0, 0.5, t)), HORN_L, ss(0.5, 1, t)),
           n=7, k=7, mat=HORNM, capk=1.5)

PIN0, PIN1, PIN2 = V((1.02, 0.44, 0.30)), V((1.40, 0.90, 0.40)), V((1.80, 0.80, 0.22))
def pincer(b, s):
    b.side = s
    n = 'pin.L' if s > 0 else 'pin.R'
    b.seg(PIN0, PIN1, [(0, (0.10, 0.10)), (0.5, (0.14, 0.12)), (1, (0.11, 0.10))], 6, n, limb_col(0.5), n=8, e=3.0, mat=CHITIN)
    joint(b, PIN1, 0.115, n)
    b.seg(PIN1, PIN2, [(0, (0.10, 0.10)), (0.4, (0.15, 0.12)), (1, (0.10, 0.09))], 6, n, limb_col(0.75), n=8, e=3.0, mat=CHITIN)
    joint(b, PIN2, 0.10, n)
    claw(b, PIN2, V((2.06, 0.62, 0.20)), V((2.14, 0.34, 0.04)), 0.105, n)
    claw(b, PIN2 + V((0, -0.06, 0)), V((1.88, 0.60, 0.14)), V((1.94, 0.44, 0.04)), 0.06, n)
    b.side = 1

def leg(b, s, x0, dx, lift):
    b.side = s
    H, K, A = V((x0, 0.84, 0.34)), V((x0 + dx * 0.4, 1.24, 0.56 + lift)), V((x0 + dx, 1.50, 0.11))
    b.seg(H, K, [(0, (0.09, 0.09)), (0.5, (0.12, 0.10)), (1, (0.085, 0.08))], 5, 'body', limb_col(0.45), n=8, e=2.8, mat=CHITIN)
    joint(b, K, 0.095, 'body')
    b.seg(K, A, [(0, (0.08, 0.08)), (0.4, (0.095, 0.08)), (1, (0.05, 0.05))], 5, 'body', limb_col(0.7), n=8, e=2.8, mat=CHITIN)
    out = V((dx * 0.6, 1, 0)).normalized()
    sd = V((out.y, -out.x, 0))
    for sg in (1, -1):
        claw(b, A, A + out * 0.13 + sd * sg * 0.05 + Z * 0.02, A + out * 0.30 + sd * sg * 0.13 - Z * 0.09, 0.05, 'body')
    b.side = 1

def horn(b, az, phi, ln, r=0.085):
    az, phi = radians(az), radians(phi)
    base = E(az, phi)
    n = nrm_at(base)
    g = 'd%d' % shard_of(az, phi)
    b.blob(base + n * 0.02, n.orthogonal().normalized() * r * 1.35, r * 1.35, 0.05, g, mix(SLATE_D, BARK_D, 0.4), up=n, n=7, k=4, mat=CHITIN)
    b.tube([base, base + n * ln * 0.50 + Z * ln * 0.12, base + n * ln * 0.72 + Z * ln * 0.62], [r, r * 0.72, r * 0.08], g,
           lambda t, th, co: mix(mix(HORN_D, HORN_M, ss(0, 0.45, t)), HORN_L, ss(0.5, 1, t)), n=7, k=8, mat=HORNM, capk=1.5)

def slime(t, th, co):
    return mix(GLOW_M, GLOW_C, 0.3 + 0.6 * sin(t * 9) ** 2)

def ground(b):
    rng = random.Random(11)
    for k in range(8):                                     # roots sprawling from under the bowl
        az = radians(70) + k * 2 * pi / 8 * 0.86 + rng.uniform(-0.12, 0.12)
        w = [rng.uniform(-0.25, 0.25) for _ in range(2)]
        far = rng.uniform(1.55, 1.95)
        pts = [P(az, 0.75, 0.16), P(az + w[0] * 0.5, 1.10, 0.10), P(az + w[0], far - 0.3, 0.06), P(az + w[1], far, 0.02)]
        b.tube(pts, [0.085, 0.07, 0.045, 0.012], 'root', lambda t, th, co: mix(mix(BARK_D, BARK, 0.5 + 0.5 * sin(th)), MOSS, 0.3 * (1 - t)),
               n=5, k=7, mat=BARKM, capk=1.5)
    # leaf sprigs behind the hood and by the legs, grass on the far side
    for (az, r, z), tips in (((radians(196), 1.12, 0.30), ((0.30, -0.25, 0.62), (0.40, 0.05, 0.42), (0.30, 0.20, 0.66), (0.42, -0.42, 0.30))),
                             ((radians(-128), 1.34, 0.10), ((0.34, -0.10, 0.22), (0.26, 0.26, 0.26), (0.36, 0.10, 0.06))),
                             ((radians(-150), 1.20, 0.10), ((0.40, -0.10, 0.16), (0.30, -0.36, 0.30))),
                             ((radians(125), 1.30, 0.08), ((0.30, 0.20, 0.40), (0.36, -0.10, 0.30), (0.24, 0.0, 0.52)))):
        base = P(az, r, z)
        for dr, da, dz in tips:
            tip = P(az + da, r + dr, z + dz)
            b.leaf(base, tip, 0.11, 'root', (0, 0, 1) if dz < 0.5 else P(az, -1, 0.3), teeth=1, curl=0.12)
    for k in range(7):
        az = radians(38 + 9 * k)
        p = P(az, 1.30 + 0.04 * (k % 3), 0.05)
        d = P(az + rng.uniform(-0.5, 0.5), 1, 0)
        ln = 0.34 + 0.22 * rng.random()
        b.tube([p, p + (d * 0.3 + Z * 0.8) * ln, p + (d * 0.85 + Z * 1.1) * ln], [(0.045, 0.008), (0.035, 0.007), (0.005, 0.004)], 'root',
               lambda t, th, co: mix(LEAF_D, LEAF_L, 0.2 + 0.8 * t), n=4, k=5, up=d, mat=LEAF, capk=1.0)
    # slime running from the dome over the bowl into a puddle
    az = radians(-74)
    top = E(az, radians(120), 0.03)
    b.tube([top, P(az, 1.02, 0.52), P(az + 0.03, 1.10, 0.30), P(az + 0.02, 1.16, 0.06)], [0.07, 0.045, 0.035, 0.06], 'body', slime,
           n=7, k=9, mat=GLOWSKIN, capk=0.8)
    b.tube([E(az - 0.22, radians(118), 0.03), P(az - 0.20, 1.03, 0.50), P(az - 0.19, 1.07, 0.36)], [0.05, 0.03, 0.045], 'body', slime,
           n=6, k=6, mat=GLOWSKIN, capk=0.9)
    b.tube([E(az + 0.24, radians(121), 0.03), P(az + 0.24, 1.03, 0.52), P(az + 0.25, 1.07, 0.42)], [0.045, 0.028, 0.04], 'body', slime,
           n=6, k=6, mat=GLOWSKIN, capk=0.9)
    c = P(az + 0.02, 1.30, 0.015)
    b.blob(c, P(az + 0.4, 0.26, 0), 0.20, 0.025, 'root', lambda t, th, co: mix(GLOW_M, GLOW_C, 0.3 + 0.5 * t), up=Z, n=12, k=7, mat=GLOWSKIN)
    b.blob(P(az + 0.22, 1.62, 0.012), (0.07, 0, 0), 0.06, 0.02, 'root', GLOW_C, up=Z, n=8, k=5, mat=GLOWSKIN)

HORNS = ((-88, 113, 0.52), (-22, 112, 0.46), (-6, 62, 0.40), (-112, 34, 0.36), (62, 60, 0.40), (120, 100, 0.40), (10, 20, 0.30))

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.25), None)
    bone('body', (0, 0, 0.05), (0, 0, 0.75), 'root')
    bone('core', (0, 0, 0.55), (0, 0, 1.25), 'root')
    bone('hood', P(HOOD_AZ, 1.02, 0.62), P(HOOD_AZ, 0.80, 1.45), 'body')
    for i in range(NSH):
        a = sh_az(i)
        bone('d%d' % i, E(a, PHI1 - 0.12), E(a, radians(60)), 'body')
    bone('emb', EMB_P, EMB_P + nrm_at(EMB_P) * 0.3, 'body')
    bone('glow', GLOW_P, GLOW_P + nrm_at(GLOW_P) * 0.15, 'emb')
    for s in (1, -1):
        bone('pin.L' if s > 0 else 'pin.R', PIN0, PIN1, 'body', s)
    dome(b)
    membrane(b)
    beetle(b)
    hood(b)
    bowl(b)
    head(b)
    for s in (1, -1):
        pincer(b, s)
        for x0, dx, lift in ((0.46, 0.22, 0.0), (-0.10, 0.02, 0.05), (-0.64, -0.26, 0.0)):
            leg(b, s, x0, dx, lift)
    for az, phi, ln in HORNS:
        horn(b, az, phi, ln)
    ground(b)

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)
AXN = nrm_at(EMB_P)

def tilt(az, deg):
    """Rotation that tips something standing at azimuth az outward (top away from the dome's axis)."""
    return Matrix.Rotation(radians(deg), 4, V((-sin(az), cos(az), 0)))

NI = 48
def idle(f):
    """One slow breath per loop: the husk swells and sinks, the shards of the dome lift one after the other, the
    embryo behind the membrane turns to and fro and pushes it out, its heart glow beats twice, the hood lifts a
    little and the pincers twitch."""
    ph = 2 * pi * f / NI
    fk, scales = {}, {}
    fk['root'] = (I4,)
    fk['body'] = (Rx(radians(0.8) * sin(ph + 0.7)),)
    scales['body'] = 1 + 0.035 * sin(ph)
    fk['hood'] = (tilt(HOOD_AZ, 2.2 * (0.5 - 0.5 * cos(ph - 0.5))), (0, 0, 0))
    for i in range(NSH):
        bump = max(0.0, sin(ph - i * 2 * pi / NSH)) ** 2
        fk['d%d' % i] = (tilt(sh_az(i), 2.6 * bump), P(sh_az(i), 0.016 * bump, 0))
    fk['emb'] = (Matrix.Rotation(radians(13) * sin(ph), 4, AXN) @ Matrix.Rotation(radians(3) * sin(2 * ph + 0.8), 4, WX),
                 AXN * (0.008 + 0.030 * (0.5 - 0.5 * cos(2 * ph))))
    beat = max(0.0, sin(2 * ph)) ** 3
    fk['glow'] = (I4, AXN * 0.010 * beat)
    scales['glow'] = 1 / (1 + 1.6 * beat)                 # squashed along the normal = wider: the glow breathes
    fk['core'] = (Rz(radians(8) * sin(ph)), (0, 0, 0))
    scales['core'] = 1.0
    for s, n in ((1, 'pin.L'), (-1, 'pin.R')):
        tw = sin(ph + (0.0 if s > 0 else 2.1))
        fk[n] = (Rz(s * radians(5) * tw) @ Ry(-radians(3) * max(0.0, tw)), (0, 0, 0))
    return fk, planted, scales

NH = 24
BURST = 9
EMB_AZ = atan2(AXN.y, AXN.x)
def hatch(f):
    """Frames 0-9 the dome swells in two heaves and shakes; at 9 it tears along its seams: the membrane is blown off
    toward the camera and lands on the ground, the four shards peel outward and drop, the hood is thrown back, the
    pincers jerk apart, and the beetle inside swells free and lifts."""
    fk, scales = {}, {}
    heave = [(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')]
    swell = curve(heave, f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 4, 0, 'o')], f)
    fk['root'] = (I4,)
    fk['body'] = (Ry(radians(1.6) * shake * sin(f * 2.6)) @ Rx(radians(1.4) * shake * sin(f * 3.4 + 1)),)
    scales['body'] = 1 + 0.10 * curve(heave + [(BURST + 3, -0.5, 'o'), (NH, -0.35, 's')], f)
    fk['hood'] = (tilt(HOOD_AZ, curve([(0, 0, 's'), (BURST, 5, 's'), (BURST + 5, 64, 'o'), (BURST + 8, 56, 's'), (NH, 58, 's')], f)
                       + 2 * pre * sin(f * 2.9)), P(HOOD_AZ, curve([(BURST, 0, 's'), (BURST + 6, 0.10, 'o')], f), 0))
    for i in range(NSH):
        az = sh_az(i)
        t0 = BURST + (0, 1.0, 1.6, 0.6)[i]
        end = (72, 80, 58, 56)[i]
        ang = curve([(t0, 6 * swell, 's'), (t0 + 6, end + 6, 'i'), (t0 + 8, end - 4, 'o'), (t0 + 10, end, 's')], f) if f > t0 else 6 * swell
        out = curve([(t0, 0, 's'), (t0 + 3, 0.20, 'o'), (t0 + 8, (0.34, 0.34, 0.16, 0.20)[i], 's')], f)
        drop = curve([(t0, 0, 's'), (t0 + 2, 0.05, 'o'), (t0 + 7, -0.20, 'i'), (t0 + 9, -0.17, 'o'), (t0 + 11, -0.20, 's')], f)
        fk['d%d' % i] = (tilt(az, ang), P(az, out + 0.07 * swell, drop + 0.03 * pre))
    u = max(0.0, (f - BURST) / 9.0)
    uu = min(u, 1.0)
    bounce = 0.07 * sin(pi * (u - 1) / 0.5) if 1 < u < 1.5 else 0.0
    fk['emb'] = (tilt(EMB_AZ, -62 * uu ** 0.8) @ Matrix.Rotation(radians(40) * uu, 4, AXN),
                 AXN * 0.07 * pre + P(EMB_AZ, 1.22 * uu, 4 * 0.30 * uu * (1 - uu) - 1.10 * uu * uu + bounce))
    fk['glow'] = (I4, (0, 0, 0))
    scales['glow'] = 1 / (1 + 2.2 * pre) if f <= BURST else 1 + 0 * curve([(BURST, 0, 's')], f)
    rise = curve([(BURST, 0, 's'), (BURST + 5, 1, 'o'), (NH, 0.8, 's')], f)
    fk['core'] = (Ry(-radians(14) * rise) @ Rz(radians(10) * shake * sin(f * 2.2)), (0.06 * rise, 0, 0.16 * rise))
    scales['core'] = 1 + 0.04 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.22, 'o'), (BURST + 9, 0.10, 's'), (NH, 0.14, 's')], f)
    jerk = curve([(BURST - 1, 0, 's'), (BURST + 3, 1, 'o'), (BURST + 8, 0.55, 's'), (NH, 0.65, 's')], f)
    for s, n in ((1, 'pin.L'), (-1, 'pin.R')):
        fk[n] = (Rz(s * radians(24 * jerk + 4 * pre * sin(f * 3.1 + s))) @ Ry(-radians(16) * jerk), (0, 0, 0))
    return fk, planted, scales

# TEXELS: what follows paints the hidden inside
import numpy as np
_TKC = np.array([tuple(p) for p in TK_C], np.float32)

def _tick(Pt):
    """(t along the body, cosine of the ring angle: 1 on the back, -1 on the belly, distance from the centreline)."""
    dist, idx, near = _polyline(Pt, TK_C)
    i = np.clip(idx.astype(int), 0, TK_K - 2)
    tg = _TKC[i + 1] - _TKC[i]
    tg /= np.linalg.norm(tg, axis=1, keepdims=True)
    side = np.cross(tg, np.array((0, 1, 0), np.float32))
    d = Pt - near
    return idx / (TK_K - 1), np.einsum('ij,ij->i', d, side) / np.maximum(dist, 1e-5), dist

def _cells(Pt, seeds):
    """Voronoi cells round the points `seeds`: (distance to the nearest, margin to the border, its index)."""
    S = np.array([tuple(p) for p in seeds], np.float32)
    D = np.linalg.norm(Pt[:, None, :] - S[None, :, :], axis=2)
    o = np.argsort(D, axis=1)[:, :2]
    d0, d1 = np.take_along_axis(D, o[:, :1], 1)[:, 0], np.take_along_axis(D, o[:, 1:2], 1)[:, 0]
    return d0, (d1 - d0) * 0.5, o[:, 0]

def _acid(Pt, N, cen, rad):
    """Colour of an acid sac or cell with the centre cen and radius rad (arrays): deep green below, bright toward the
    top, a pale wet highlight, small bubbles."""
    up = (Pt[:, 2] - cen[:, 2]) / rad
    c = _lerp(_fill(Pt, ACID_D), ACID, _sm(-0.9, 0.2, up))
    c = _lerp(c, ACID_L, 0.8 * _sm(0.2, 1.0, up))
    c = _lerp(c, L(0.95, 1.0, 0.70), 0.8 * _sm(0.88, 0.99, np.einsum('ij,j->i', N, np.array((0.35, -0.50, 0.79), np.float32))))
    n = _noise(Pt, 71, 21.0)
    c = _lerp(c, ACID_D, 0.55 * _sm(0.22, 0.30, n) * (1 - _sm(0.33, 0.40, n)))          # bubbles: a dark ring,
    return _lerp(c, ACID_L, 0.7 * _sm(0.33, 0.42, n))                                   # a pale middle

def tick_rgb(Pt, N):
    """The tick's body, head and legs: brown shingled plates with mossy patches, a dark gap and a seep of acid under
    each overlap, lit from above; on the back a dark web with glowing acid cells between the sacs and a dark ring
    where each sac sits; the head shield darker with pale rims."""
    t, cb, dist = _tick(Pt)
    onbody = dist < 0.50
    back = _sm(-0.25, 0.15, cb) * _sm(TA0 - 0.02, TA0 + 0.03, t) * _sm(TA1 + 0.02, TA1 - 0.03, t) * onbody
    f = np.where(onbody, (t * TSEG) % 1.0, 0.5)
    c = _lerp(_fill(Pt, BRN_D), BRN, _sm(-0.35, 0.25, _noise(Pt, 72, 5.0)))
    c = _lerp(c, MOSSY, 0.55 * _sm(0.05, 0.35, _noise(Pt, 73, 3.0)))
    c = _lerp(c, BRN_L, 0.55 * _sm(0.1, 0.85, N[:, 2]))
    c = _lerp(c, BRN_L, 0.6 * _sm(0.20, 0.03, f) * onbody)                              # the overhanging rim
    c = _lerp(c, L(0.03, 0.02, 0.015), 0.9 * _sm(0.84, 0.97, f))
    c = _lerp(c, ACID, 0.75 * np.exp(-((f - 0.81) / 0.05) ** 2) * onbody)
    c = c * (0.45 + 0.55 * _sm(-0.8, 0.2, N[:, 2]))[:, None]
    sd, _, si = _cells(Pt, SAC_P)
    sr = np.array([s[2] for s in SACS], np.float32)[si]
    seeds = [tick_pt(0.12 + 0.56 * ((i * 0.618) % 1.0), -1.9 + 3.8 * ((i * 0.377 + 0.2) % 1.0), 0.0) for i in range(34)]
    cd, ce, ci = _cells(Pt, seeds)
    cen = np.array([tuple(p) for p in seeds], np.float32)[ci]
    web = _lerp(_fill(Pt, L(0.17, 0.15, 0.07)), L(0.36, 0.30, 0.12), _sm(-0.2, 0.4, _noise(Pt, 74, 6.0)))
    web = _lerp(web, BRN_L, 0.35 * _sm(0.2, 0.9, N[:, 2]))
    cell = _acid(Pt, N, cen, np.full(len(Pt), 0.10, np.float32)) * 0.85
    bc = _lerp(web, cell, _sm(0.022, 0.050, ce))
    bc = bc * (1 - 0.65 * _sm(1.25, 1.0, sd / sr))[:, None]                              # the seat of each sac
    c = _lerp(c, bc, back)
    return np.ones(len(Pt), bool), c * (0.45 + 0.55 * _sm(0.62, 0.95, Pt[:, 2]))[:, None]

def acid_rgb(Pt, N):
    """The acid sacs: each its own deep-to-bright green with a highlight and bubbles, dark where it sinks into the back."""
    sd, _, si = _cells(Pt, SAC_P)
    cen = np.array([tuple(p) for p in SAC_P], np.float32)[si]
    sr = np.array([s[2] for s in SACS], np.float32)[si]
    c = _acid(Pt, N, cen, sr)
    t, cb, dist = _tick(Pt)
    rr = np.array([max(r) for r in TK_R], np.float32)[np.clip((t * (TK_K - 1)).astype(int), 0, TK_K - 1)]
    c = c * (0.30 + 0.70 * _sm(0.0, 0.07, dist - rr * 0.98))[:, None]
    return np.ones(len(Pt), bool), _lerp(c, L(0.55, 0.40, 0.10), 0.35 * _veins(Pt, 75, 7.0, 0.03))

INSIDE = {EMB: tick_rgb, ACIDM: acid_rgb}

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
    slug='baneling_cocoon',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/baneling_cocoon_idle.png',
    describe='the husk of a beetle lying on its belly whose back is one big dome of translucent acid-green jelly with a curled insect embryo inside, a hood of dark teal carapace plates over the rear, brown vines with glowing green orbs on the flanks, an armoured head with glowing green eyes and two pincers in front, six folded legs, brown horn claws on the dome, green slime, roots and leaves',
    paint_style='glossy translucent acid-green jelly dome with bubbles and a darker curled insect embryo inside, iridescent dark teal and plum carapace plates with pale rims and amber resin drops, brown woody vines with moss, glowing lime orbs and eyes, teal segmented legs with orange joints and brown claws, brown horn spikes with pale tips, dripping green slime, roots and green leaves. The embryo is seen in one place only: through the round window where the render shows the darker green curled shape on the dome; paint it there, at that position and size. Everywhere else the dome is clear green jelly with bubbles and pale webbing, with no embryo, no insect and no second shape in the middle of the dome.',
    materials=MATS,
    build=build,
    limb_bones=('pin',),
    legs=[],
    frame=((0.30, 0, 0.80), 2.75),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
)
if __name__ == '__main__':
    run(UNIT, __file__)
