"""Metamorphic Chamber Dome (Sylvan Swarm upgrade building, footprint 3 x 3 cells = 3 x 3 m): a squat, lumpy gestation
organ of bulging green lobes held in a cage of heavy bone-like wooden struts. Nine uneven struts stand on clawed feet
at the footprint's edge and climb to two uneven belts; the lower belt's joints carry glowing green sacs, the upper
belt's joints carry horn spikes. Below the lower belt the lobes are fat rolls with pores, between the belts one big
bulge per bay, above the upper belt a cap of scale plates whose central seams glow amber. On the front (+X) a shield of
iridescent chitin plates with a spined arm and a claw, egg clusters with slime drips beside it, roots at the ground.
Run: ../../kit/unit.sh buildings/metamorphic_chamber_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Sacs, amber seams, slime and egg spots are unpainted materials with vertex-colour tones.
Idle: the body breathes and the cage rides on it, the cap swells out of phase, a pulse runs round the sacs, eggs and
the chitin arm twitch, the drips stretch. Construct: the body swells from a low mound while roots creep out, the struts
grow from their feet round from the front, spikes pop, the chitin slides on, eggs swell, slime drips, sacs swell and
the amber seams rise out of the cap."""
import sys, os, random, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, acos, asin, floor

RNG = random.Random(7)             # every "random" size, angle and spacing comes from this seed
D = pi / 180
def rnd(a, b): return a + (b - a) * RNG.random()

# ------------------------------------------------------------------ colours and materials
G_SEAM = L(0.05, 0.08, 0.05); G_DARK = L(0.11, 0.18, 0.08); G_MID = L(0.21, 0.31, 0.11); G_LIT = L(0.40, 0.48, 0.17)
G_TEAL = L(0.10, 0.24, 0.22); G_WARM = L(0.66, 0.46, 0.14); G_HOT = L(0.90, 0.62, 0.20)
W_DARK = L(0.17, 0.10, 0.06); W_MID = L(0.40, 0.26, 0.14); W_LIT = L(0.62, 0.45, 0.26)
H_DARK = L(0.30, 0.21, 0.12); H_MID = L(0.56, 0.45, 0.28); H_LIT = L(0.80, 0.70, 0.48)
C_DARK = L(0.07, 0.10, 0.17); C_BLUE = L(0.12, 0.26, 0.42); C_TEAL = L(0.14, 0.52, 0.46); C_PURP = L(0.30, 0.18, 0.40)
C_RIM = L(0.72, 0.42, 0.14)
GEM_D = L(0.03, 0.22, 0.07); GEM_M = L(0.16, 0.66, 0.20); GEM_L = L(0.50, 0.98, 0.42); GEM_H = L(0.86, 1.0, 0.78)
AMB_D = L(0.50, 0.22, 0.05); AMB_M = L(0.96, 0.52, 0.10); AMB_L = L(1.0, 0.86, 0.40)
SL_D = L(0.20, 0.36, 0.06); SL_L = L(0.56, 0.76, 0.20)
EGG_D = L(0.26, 0.22, 0.10); EGG_L = L(0.56, 0.48, 0.24)
BODY, WOOD, CHITIN, HORN, GEM, AMBER, SLIME = range(7)
MATS = [
    dict(name='Lobe', rough=0.62, coat=0.12),
    dict(name='Wood', rough=0.85, coat=0.0),
    dict(name='Chitin', rough=0.30, coat=0.55),
    dict(name='Horn', rough=0.50, coat=0.25),
    dict(name='Sac', emit=0.42, rough=0.15, coat=1.0, paint=False),          # tones from vertex colours
    dict(name='Amber', emit=0.75, rough=0.3, paint=False),
    dict(name='Slime', emit=0.10, rough=0.08, coat=1.0, paint=False),
]

def rad(a): return V((cos(a), sin(a), 0))
def tng(a): return V((-sin(a), cos(a), 0))
def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def n3(x, y, z):
    """Smooth value noise in 0..1."""
    ix, iy, iz = floor(x), floor(y), floor(z)
    fx, fy, fz = x - ix, y - iy, z - iz
    fx, fy, fz = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy), fz * fz * (3 - 2 * fz)
    def h(i, j, k): return hsh(ix + i, iy + j, iz + k)
    def lx(j, k): return h(0, j, k) * (1 - fx) + h(1, j, k) * fx
    def ly(k): return lx(0, k) * (1 - fy) + lx(1, k) * fy
    return ly(0) * (1 - fz) + ly(1) * fz

def lim(a):
    """How far the 3 x 3 footprint reaches from the centre in direction a."""
    return 1.5 / max(abs(cos(a)), abs(sin(a)))

# ------------------------------------------------------------------ dimensions (metres) and layout
R0, H0, EXP = 1.25, 1.60, 0.60                       # the body before lobes: r = R cos(u)^EXP, z = H sin u
A = [a * D for a in (-24, 22, 62, 96, 140, 184, 226, 264, 300)]      # the struts, unevenly spaced
NR = len(A)
EDGE = [a - A[0] for a in A] + [2 * pi]
Z1 = [0.66, 0.52, 0.70, 0.55, 0.64, 0.50, 0.68, 0.58, 0.50]          # height of each strut's joint with the lower belt
Z2 = [1.10, 1.22, 1.04, 1.18, 1.08, 1.24, 1.12, 1.03, 1.20]          # and with the upper belt
ARCH = ([rnd(-0.07, 0.08) for _ in range(NR)], [rnd(0.05, 0.17) for _ in range(NR)])   # how far each belt arches up (or sags) across its bay
BAYK = [rnd(0.8, 1.2) for _ in range(NR)]            # how fat each bay's big bulge is
SPLIT = [rnd(0.44, 0.58) for _ in range(NR)]         # where each bay's two lower rolls meet
GEMS = [1, 2, 3, 4, 5, 6, 7, 8]                      # struts whose lower joint carries a sac (0 carries the chitin shield)
GEM_R = {i: rnd(0.10, 0.135) for i in GEMS}
SITES = ([V((0.05, -0.03))] + [V((0.31 * cos(a), 0.31 * sin(a))) * rnd(0.85, 1.15) for a in [(20 + 60 * i + rnd(-12, 12)) * D for i in range(6)]]
         + [V((0.64 * cos(a), 0.64 * sin(a))) * rnd(0.9, 1.1) for a in [(360 / 11 * i + rnd(-9, 9)) * D for i in range(11)]]
         + [V((1.0 * cos(a), 1.0 * sin(a))) * rnd(0.93, 1.07) for a in [(360 / 15 * i + rnd(-6, 6)) * D for i in range(15)]])

def Rl(a): return R0 * (1 + 0.10 * (n3(cos(a) * 1.2 + 4, sin(a) * 1.2 + 4, 9.3) - 0.5))
def Hl(a): return H0 * (1 + 0.06 * (n3(cos(a) * 1.0 + 7, sin(a) * 1.0 + 7, 2.1) - 0.5))
def tw(a, z): return 0.20 * (n3(cos(a) * 1.4 + 5, sin(a) * 1.4 + 5, z * 2.2 + 3) - 0.5) * ss(0.0, 0.25, z)   # seams meander

def base(a, v):
    """The body before lobes at angle a and v (0 ground .. 1 pole)."""
    u = v * pi / 2
    r = Rl(a) * cos(u) ** EXP * (1 - 0.11 * ss(0.24, 0.0, sin(u)))
    return P(r, a, Hl(a) * sin(u))

def bnorm(a, v):
    pa = base(a + 0.02, v) - base(a - 0.02, v)
    pv = base(a, min(v + 0.01, 0.995)) - base(a, max(v - 0.01, 0.0))
    n = pa.cross(pv).normalized()
    return n if n.dot(rad(a) + Z) > 0 else -n

def v_of(a, z): return asin(max(0.0, min(0.999, z / Hl(a)))) * 2 / pi

def pil(x): return max(0.0, 1 - abs(2 * x - 1) ** 2.6) ** 0.6

def vor(x, y):
    """Distance to the nearest plate seam of the cap (0 on a seam)."""
    d = sorted((x - s.x) ** 2 + (y - s.y) ** 2 for s in SITES)
    return sqrt(d[1]) - sqrt(d[0])

def lobes(a, v):
    """Height of the lobes over the body at (a, v), the bulge factor 0..1 (0 in a seam) and the zone (0 rolls, 1 bulges, 2 cap)."""
    p = base(a, v)
    z = p.z
    x = (a - tw(a, z) - A[0]) % (2 * pi)
    i = max(k for k in range(NR) if EDGE[k] <= x)
    s = (x - EDGE[i]) / (EDGE[i + 1] - EDGE[i])
    j = (i + 1) % NR
    zb1, zb2 = Z1[i] + (Z1[j] - Z1[i]) * s + ARCH[0][i] * sin(pi * s), Z2[i] + (Z2[j] - Z2[i]) * s + ARCH[1][i] * sin(pi * s)
    if z < zb1:
        t = z / zb1
        g = pil(s) * (pil(0.5 + 0.5 * t / SPLIT[i]) if t < SPLIT[i] else pil((t - SPLIT[i]) / (1 - SPLIT[i])))
        return 0.085 * g * (0.85 + 0.3 * hsh(i, t < SPLIT[i], 3)), g, 0
    if z < zb2:
        g = pil(s) * pil((z - zb1) / (zb2 - zb1))
        return 0.16 * BAYK[i] * g, g, 1
    g = ss(0.0, 0.075, vor(p.x, p.y)) * ss(zb2, zb2 + 0.07, z)
    return 0.05 * g + 0.03 * ss(zb2, zb2 + 0.2, z), g, 2

def at(a, z, off=0.0):
    """Point `off` above the lobe-less body at angle a and height z (where the seams and so the struts run), and the normal."""
    v = v_of(a, z)
    n = bnorm(a, v)
    return base(a, v) + n * off, n

def skin(a, z, off=0.0):
    """Point `off` above the lobes."""
    v = v_of(a, z)
    n = bnorm(a, v)
    return base(a, v) + n * (lobes(a, v)[0] + off), n

def ra(i, z): return A[i] + tw(A[i], z)
def joint(i, lvl, off=0.06): return at(ra(i, (Z1, Z2)[lvl][i]), (Z1, Z2)[lvl][i], off)
def foot(i): return P(min(1.30, lim(A[i]) - 0.19), A[i], 0.15)

CL0 = skin(-45 * D, 0.66)          # the egg clusters: beside the shield, and above it on the other side
CL1 = skin(-2 * D, 1.00)
SH_P, SH_N = at(ra(0, 0.84), 0.84, 0.15)          # the chitin shield's centre, over strut 0
ARM_A = A[0] - 0.19                # the chitin arm runs down beside strut 0
ROOTS = []                         # (angle, start radius, length, thickness, sideways drift)
for q, a0 in enumerate((-50, -34, -12, 2, 10, 40, 78, 90, 118, 160, 176, 205, 245, 282)):
    ROOTS.append(((a0 + rnd(-3, 3)) * D, rnd(0.98, 1.06), rnd(0.30, 0.52), rnd(0.036, 0.066), rnd(-0.22, 0.22)))
NROOT = (len(ROOTS) + 1) // 2      # two roots share a bone

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('body', (0, 0, 0), (0, 0, 0.3), 'root')
bone('cap', (0, 0, 0.8), (0, 0, 1.05), 'body')
bone('glow', (0, 0, 1.3), (0, 0, 1.5), 'cap')
for i in range(NR):
    bone('rib%d' % i, P(1.02, A[i], 0.05), P(1.14, A[i], 0.05), 'root')
    p, n = joint(i, 1)
    bone('spike%d' % i, p - n * 0.05, p + n * 0.08, 'rib%d' % i)
for i in GEMS:
    p, n = joint(i, 0)
    bone('gem%d' % i, p - n * 0.06, p + n * 0.06, 'rib%d' % i)
bone('shield', SH_P - SH_N * 0.22, SH_P - SH_N * 0.08, 'root')
bone('arm', at(ARM_A, 0.58, -0.05)[0], at(ARM_A, 0.44, 0.0)[0], 'root')
for k, (p, n) in enumerate((CL0, CL1)):
    bone('eggs%d' % k, p - n * 0.12, p - n * 0.02, 'body')
bone('slime', CL0[0] - CL0[1] * 0.02, CL0[0] - CL0[1] * 0.02 - Z * 0.12, 'root')
for k in range(NROOT):
    a = ROOTS[2 * k][0]
    bone('root%d' % k, P(0.80, a, 0.05), P(0.92, a, 0.05), 'root')

# ------------------------------------------------------------------ helpers
def loft(b, rings, color, bone_, mat=0, pole=None):
    """Quads between successive closed rings of points; color is fn(ring, column, position); pole closes the last ring."""
    m, n = len(rings), len(rings[0])
    us, vs = [0.0], [0.0]
    for j in range(n):
        us.append(us[-1] + max((r[(j + 1) % n] - r[j]).length for r in rings))
    for i in range(m - 1):
        vs.append(vs[-1] + max((rings[i + 1][j] - rings[i][j]).length for j in range(n)))
    top = vs[-1] + (0.05 if pole is not None else 0.0)
    b.charts.append([us[-1] + 1e-4, top + 1e-4, []])
    vt = [[b.vert(p, color(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = ((us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1]))
            b.face((vt[i][j], vt[i][j1], vt[i + 1][j1], vt[i + 1][j]), uv, mat, uv)
    if pole is not None:
        pv = b.vert(pole, color(m, 0, pole), bone_, 1.0)
        for j in range(n):
            uv = ((us[j], vs[-1]), (us[j + 1], vs[-1]), ((us[j] + us[j + 1]) / 2, top))
            b.face((vt[-1][j], vt[-1][(j + 1) % n], pv), uv, mat, uv)

def wood(seed, dark=0.0):
    """Bark-brown: paler on the outward face, dark underneath and in the grooves near both knobbed ends."""
    def col(t, th, co):
        k = 0.5 + 0.5 * sin(th)
        c = mix(W_DARK, W_MID, ss(0.05, 0.6, k) * (0.75 + 0.5 * n3(co.x * 9 + seed, co.y * 9, co.z * 9)))
        c = mix(c, W_LIT, ss(0.6, 1.0, k) * (0.45 + 0.4 * hsh(seed, round(t * 5))))
        g = max(ss(0.035, 0.0, abs(t - 0.2)), ss(0.035, 0.0, abs(t - 0.8)))
        return mix(c, W_DARK, max(0.75 * g, dark))
    return col

def knob(t, th):
    """A bone's swollen ends."""
    return 1 + 0.38 * (ss(0.24, 0.02, t) + ss(0.76, 0.98, t)) - 0.10 * sin(pi * t)

def strut(b, pts, w, bone_, seed, up, k=7, n=8):
    """A bone-like wooden strut along pts: w across, flatter against the body, knobbed at both ends."""
    b.tube(pts, [(w, w * 0.72)] * len(pts), bone_, wood(seed), n=n, up=up, k=k, mat=WOOD, mod=knob, capk=0.5, e=2.4)

def horn(b, base_, tip, r, bone_, lift=None, n=7, k=6, mat=HORN, dark=H_DARK):
    """A curved horn, claw or spine: dark at the root, pale at the point."""
    base_, tip = V(base_), V(tip)
    mid = base_.lerp(tip, 0.5) + (V(lift) if lift is not None else V((0, 0, 0)))
    b.tube([base_, mid, tip], [r, r * 0.68, r * 0.10], bone_,
           lambda t, th, co: mix(mix(dark, H_MID, ss(0.0, 0.45, t)), H_LIT, ss(0.4, 1.0, t) * (0.6 + 0.4 * sin(th))), n=n, k=k, capk=1.5, mat=mat)

def chitin(seed):
    """Iridescent dark chitin: blue, teal and violet patches, a copper rim."""
    def col(t, th, co):
        q = n3(co.x * 7 + seed, co.y * 7, co.z * 7)
        c = mix(mix(C_DARK, C_BLUE, ss(0.2, 0.5, q)), C_TEAL, ss(0.5, 0.8, q) * ss(-0.2, 0.8, sin(th)))
        c = mix(c, C_PURP, 0.6 * ss(0.6, 0.9, n3(co.x * 5, co.y * 5 + seed, co.z * 5)))
        rim_ = max(ss(0.74, 0.95, abs(cos(th))), ss(0.14, 0.0, t), ss(0.86, 1.0, t)) * ss(-0.6, 0.0, sin(th))
        return mix(c, C_RIM, 0.85 * rim_)
    return col

def plate(b, c, n, ax, ln, w, th_, bone_, seed, point=0.25):
    """A chitin plate lying on a surface with normal n: ln along ax, w half across, arched, pointed at its far end."""
    c, n, ax = V(c), V(n).normalized(), V(ax).normalized()
    ts = (-0.5, -0.36, -0.12, 0.14, 0.36, 0.5)
    ws = (0.40, 0.86, 1.0, 0.84, 0.46, point * 0.3)
    b.tube([c + ax * ln * t + n * 0.022 * (1 - (2 * t) ** 2) for t in ts], [(w * k, th_ * (0.5 + 0.5 * k)) for k in ws], bone_, chitin(seed),
           n=10, up=n, mat=CHITIN, e=3.4, capk=0.6)

def sac(b, p, n, r, frame_bone, gem_bone, seed):
    """A glowing green sac in a wooden socket: dark rim, bright core, a pale highlight toward the upper left."""
    ax = (Z - n * Z.dot(n)).normalized()
    b.blob(p + n * 0.005, n * 0.075, r * 1.55, r * 1.75, frame_bone, wood(seed, 0.25), up=ax, n=10, k=6, mat=WOOD)
    c = p + n * 0.045
    hi = (ax * 0.6 - n.cross(ax) * 0.5 + n * 0.7).normalized()
    def col(t, th, co):
        d = (co - c).normalized()
        k = ss(0.15, 0.95, d.dot(n)) * (0.82 + 0.18 * sin(3 * th + seed))
        c_ = mix(mix(GEM_D, GEM_M, k / 0.55), GEM_L, (k - 0.55) / 0.45)
        return mix(c_, GEM_H, ss(0.90, 0.985, d.dot(hi)))
    b.blob(c, n * r * 0.85, r, r * 1.18, gem_bone, col, up=ax, n=12, k=8, mat=GEM)

# ------------------------------------------------------------------ model
def build_body(b):
    NA, NV = 112, 32
    vs = [0.985 * (i / (NV - 1)) ** 0.92 for i in range(NV)]
    rings, cols = [], []
    for v in vs:
        ring, crow = [], []
        for j in range(NA):
            a = 2 * pi * j / NA
            p, n = base(a, v), bnorm(a, v)
            d, g, zone = lobes(a, v)
            lump = 0.02 * (n3(p.x * 3.1, p.y * 3.1, p.z * 3.1) - 0.5)
            q_ = p + n * (d + lump)
            ring.append(V((q_.x, q_.y, max(q_.z, 0.0))))
            q = n3(p.x * 6, p.y * 6 + 3, p.z * 6)
            c = mix(G_DARK, G_MID, ss(0.15, 0.7, g))
            c = mix(c, G_LIT, ss(0.55, 1.0, g) * (0.35 + 0.45 * q) * ss(0.1, 0.5, n.z + 0.35))
            c = mix(c, G_TEAL, 0.55 * ss(0.5, 0.0, g) * ss(0.5, 0.2, p.z))
            if zone == 2:
                r = hypot(p.x, p.y)
                c = mix(c, G_WARM, 0.85 * ss(0.62, 0.12, r))
                c = mix(c, G_HOT, ss(0.6, 0.0, g) * ss(0.42, 0.10, r))
            c = mix(c, G_SEAM, ss(0.22, 0.0, g) * (0.9 if zone < 2 else 0.75 * ss(0.25, 0.5, hypot(p.x, p.y))))
            crow.append(mix(c, G_SEAM, 0.6 * ss(0.10, 0.0, p.z)))
        rings.append(ring); cols.append(crow)
    pole = base(0, 1.0) + Z * 0.05
    b_w = lambda t, co: [('body', 1 - ss(1.05, 1.28, co.z)), ('cap', ss(1.05, 1.28, co.z))]
    loft(b, rings, lambda i, j, co: cols[i][j] if i < NV else mix(G_WARM, G_HOT, 0.5), b_w, mat=BODY, pole=pole)

def build_pores(b):
    for i in range(NR):
        for q in range(2):
            if hsh(i, q, 11) < 0.28 or (i == 0 and q == 0) or i == NR - 1:
                continue
            s = (0.30, 0.68)[q] + 0.12 * (hsh(i, q, 12) - 0.5)
            a = A[0] + EDGE[i] + (EDGE[i + 1] - EDGE[i]) * s
            z1 = Z1[i] + (Z1[(i + 1) % NR] - Z1[i]) * s + ARCH[0][i] * sin(pi * s)
            z = z1 * ((0.28, 0.74)[(i + q) % 2] + 0.06 * (hsh(i, q, 13) - 0.5))
            p, n = skin(a + tw(a, z), z)
            r = 0.055 + 0.025 * hsh(i, q, 14)
            ax = (tng(a) + Z * 0.5 * (hsh(i, q, 15) - 0.5)).normalized()
            b.blob(p - n * 0.012, ax * r * 1.7, r * 1.25, r * 0.6, 'body', lambda t, th, co: mix(G_MID, G_LIT, 0.5 * ss(0.0, 1.0, sin(th))),
                   up=n, n=8, k=5, mat=BODY)
            b.blob(p + n * 0.006, ax * r * 1.0, r * 0.62, r * 0.42, 'body', mix(W_DARK, G_SEAM, 0.5), up=n, n=6, k=4, mat=BODY)

def build_seams(b):
    """The glowing amber seams between the cap's central plates: bright at the centre, dull further out."""
    c0 = SITES[0]
    for i in range(18):
        for j in range(i + 1, 18):
            if i >= 7 and j >= 7:
                continue
            si, sj = SITES[i], SITES[j]
            m, d = (si + sj) / 2, V((-(sj - si).y, (sj - si).x)).normalized()
            ok = []
            for q in range(-70, 71):
                p = m + d * q * 0.01
                dd = (p - si).length
                if all((p - s).length >= dd - 1e-6 for k, s in enumerate(SITES) if k not in (i, j)):
                    ok.append(q * 0.01)
            if not ok or ok[-1] - ok[0] < 0.04 or (m + d * (ok[0] + ok[-1]) / 2 - c0).length > 0.56:
                continue
            pts, rr, cc = [], [], []
            for q in range(5):
                p2 = m + d * (ok[0] + (ok[-1] - ok[0]) * q / 4)
                a, r = atan2(p2.y, p2.x), p2.length
                v = acos(min(1.0, r / Rl(a)) ** (1 / EXP)) * 2 / pi
                n = bnorm(a, v)
                pts.append(base(a, v) + n * (lobes(a, v)[0] + 0.004))
                f = (p2 - c0).length
                rr.append((0.030 - 0.028 * ss(0.15, 0.62, f) + 0.007, 0.010))
                cc.append(mix(mix(AMB_L, AMB_M, ss(0.08, 0.32, f)), AMB_D, ss(0.30, 0.60, f)))
            b.tube(pts, rr, 'glow', lambda t, th, co, cc=cc: mix(cc[min(4, int(t * 4 + 0.5))], AMB_D, 0.5 * ss(0.5, 1.0, abs(cos(th)))),
                   n=5, up=Z, mat=AMBER, capk=0.8)

def build_cage(b):
    for i in range(NR):
        bn, a = 'rib%d' % i, A[i]
        j = (i + 1) % NR
        w = 0.118 + 0.025 * hsh(i, 21)
        f = foot(i)
        (j1, n1), (j2, n2) = joint(i, 0), joint(i, 1)
        # foot to lower belt: the heaviest bone, leaning against the rolls like a buttress
        strut(b, [f + Z * 0.02, at(ra(i, 0.30), 0.30, 0.12)[0], at(ra(i, 0.46), 0.46, 0.085)[0], j1], w, bn, i, rad(a), k=8)
        # lower belt to upper belt
        zs = [Z1[i] + (Z2[i] - Z1[i]) * t for t in (0.33, 0.67)]
        strut(b, [j1] + [at(ra(i, z), z, 0.065)[0] for z in zs] + [j2], w * 0.88, bn, i + 20, (n1 + n2) / 2)
        # the belts toward the next strut, each sagging or arching a little
        for lvl, ww in ((0, 0.102), (1, 0.092)):
            za, zb = (Z1, Z2)[lvl][i], (Z1, Z2)[lvl][j]
            aa, ab = ra(i, za), ra(j, zb) + (2 * pi if j == 0 else 0)
            mids = [at(aa + (ab - aa) * t, za + (zb - za) * t + ARCH[lvl][i] * sin(pi * t), 0.06 + 0.012 * hsh(i, lvl, 22))[0] for t in (0.25, 0.5, 0.75)]
            strut(b, [joint(i, lvl)[0]] + mids + [joint(j, lvl)[0]], ww * (0.88 + 0.3 * hsh(i, lvl, 23)), bn, 40 + 9 * lvl + i, Z, k=8)
        # the foot: a knuckle and three claws of unequal size
        b.blob(f, rad(a) * 0.19, 0.185, 0.135, bn, wood(i + 60, 0.15), up=Z, n=10, k=5, mat=WOOD)
        rt = min(1.49, lim(a) - 0.012)
        for q, (da, ln, r) in enumerate(((0.0, 1.0, 0.105), (0.62 + 0.2 * hsh(i, 24), 0.66, 0.078), (-0.60 - 0.2 * hsh(i, 25), 0.70, 0.080))):
            d = rad(a + da)
            tip = f + d * (rt - f.xy.length) * ln
            tip = V((tip.x, tip.y, 0.03))
            if q:
                tip = tip + tng(a) * 0.09 * (1 if da > 0 else -1)
                tip *= min(1.0, 1.485 / max(abs(tip.x), abs(tip.y)))
            horn(b, f + d * 0.07 - Z * 0.025, tip, r, bn, lift=Z * 0.05)
        # the upper joint: a knuckle and a horn spike that leans out and curls up
        b.blob(j2, n2 * 0.10, 0.115, 0.125, bn, wood(i + 80, 0.1), up=Z, n=8, k=5, mat=WOOD)
        ln = 0.32 + 0.30 * hsh(i, 26)
        up2 = (at(ra(i, Z2[i]), min(1.5, Z2[i] + 0.35), 0.06)[0] - j2).normalized()      # along the cap, toward the top
        d = (up2 + n2 * (0.22 + 0.30 * hsh(i, 27)) + tng(a) * 0.7 * (hsh(i, 28) - 0.5)).normalized()
        horn(b, j2 + n2 * 0.03, j2 + d * ln, 0.078 + 0.035 * hsh(i, 26), 'spike%d' % i, lift=n2 * 0.07 * ln / 0.4, n=8)
        if i in GEMS:
            sac(b, j1 + n1 * 0.03, n1, GEM_R[i], bn, 'gem%d' % i, i)
        else:
            b.blob(j1, n1 * 0.10, 0.13, 0.14, bn, wood(i + 90, 0.1), up=Z, n=8, k=5, mat=WOOD)

def build_chitin(b):
    n = SH_N
    tu = (Z - n * Z.dot(n)).normalized()
    ts = n.cross(tu)                                   # toward +Y on the front
    plate(b, SH_P - tu * 0.02, n, -tu, 0.66, 0.27, 0.040, 'shield', 1, point=0.1)                  # the big pointed scale
    plate(b, SH_P + tu * 0.17 + ts * 0.28 - n * 0.04, n, (ts * 0.8 + tu * 0.5), 0.46, 0.155, 0.042, 'shield', 2)
    plate(b, SH_P + tu * 0.13 - ts * 0.29 - n * 0.04, n, (-ts * 0.85 + tu * 0.35), 0.48, 0.165, 0.042, 'shield', 3)
    plate(b, SH_P + tu * 0.36 + ts * 0.01 - n * 0.05, n, (ts * 0.95 - tu * 0.1), 0.42, 0.125, 0.038, 'shield', 4, point=0.6)
    plate(b, SH_P - tu * 0.22 + ts * 0.23 - n * 0.05, n, (-tu * 0.9 + ts * 0.4), 0.36, 0.115, 0.038, 'shield', 5)
    # the arm: three overlapping segments running down beside the strut, spines on its side, a big claw at the ground
    zs = (0.64, 0.47, 0.30, 0.14)
    pp = [skin(ARM_A + 0.03 * k, z, 0.045) for k, z in enumerate(zs)]
    for k in range(3):
        (p0, n0), (p1, _) = pp[k], pp[k + 1]
        ax = (p1 - p0).normalized()
        plate(b, (p0 + p1) / 2 + n0 * 0.012 * (2 - k), n0, ax, (p1 - p0).length * 1.35, 0.135 - 0.012 * k, 0.07, 'arm', 6 + k, point=0.7)
        sd = n0.cross(ax).normalized()
        for s, f in ((1, 0.35), (-1, 0.55)):
            base_ = p0.lerp(p1, f) + sd * s * 0.09 + n0 * 0.02
            ln = 0.15 + 0.07 * hsh(k, s, 31)
            horn(b, base_, base_ + (sd * s * 0.8 + n0 * 0.45 + ax * 0.45).normalized() * ln, 0.038 + 0.008 * hsh(k, s, 32), 'arm', n=6, k=5)
    p, n0 = pp[3]
    a = ARM_A + 0.09
    tip = P(min(1.49, lim(a) - 0.012), a - 0.05, 0.035)
    horn(b, p - n0 * 0.02 + Z * 0.04, tip, 0.105, 'arm', lift=rad(a) * 0.10 + Z * 0.06, n=8, k=7)

def build_eggs(b):
    for k, (p, n) in enumerate((CL0, CL1)):
        bn = 'eggs%d' % k
        tu = (Z - n * Z.dot(n)).normalized()
        ts = n.cross(tu)
        for q in range(6):
            r = (0.085 - 0.007 * q) * (0.9 + 0.25 * hsh(k, q, 41)) * (1.0, 0.85)[k]
            ang = 2.4 * q + hsh(k, q, 42)
            c = p + (ts * cos(ang) + tu * sin(ang)) * (0.035 + 0.027 * q) * (q > 0) + n * r * 0.55
            ax = (tu + ts * (hsh(k, q, 43) - 0.5) + n * 0.4).normalized()
            def col(t, th, co, c=c, q=q):
                return mix(EGG_D, EGG_L, ss(-0.3, 0.9, (co - c).normalized().dot((n + Z).normalized())) * (0.8 + 0.2 * hsh(k, q, 44)))
            b.blob(c, ax * r * 1.2, r, r, bn, col, up=n, n=8, k=6, mat=BODY)
            for s in range(2):                          # glowing green specks
                d = (n * 0.8 + ts * (hsh(k, q, s, 45) - 0.5) * 1.3 + tu * (hsh(k, q, s, 46) - 0.2) * 1.0).normalized()
                b.blob(c + d * r * 0.93, d.orthogonal().normalized() * r * 0.30, r * 0.30, r * 0.16, bn,
                       lambda t, th, co: mix(GEM_M, GEM_L, ss(0.2, 0.8, sin(pi * t))), up=d, n=5, k=3, mat=GEM)

def build_slime(b):
    p, n = CL0
    def col(t, th, co): return mix(SL_D, SL_L, ss(-0.4, 0.9, sin(th)) * (0.6 + 0.4 * ss(0.5, 1.0, t)))
    a0 = atan2(p.y, p.x)
    for q, (da, z1, r) in enumerate(((-0.035, 0.26, 0.021), (0.03, 0.40, 0.017), (0.085, 0.10, 0.024))):
        zs = [p.z - 0.03 + (z1 - (p.z - 0.03)) * t for t in (0, 0.35, 0.7, 0.92, 1.0)]
        pts = [skin(a0 + da * (0.5 + 0.5 * t), z, 0.012)[0] for t, z in zip((0, 0.35, 0.7, 0.92, 1.0), zs)]
        b.tube(pts, [r * 1.3, r * 0.7, r * 0.6, r * 1.25, r * 0.9], 'slime', col, n=6, k=7, mat=SLIME, capk=1.0, up=rad(a0))
    a1 = a0 + 0.07
    b.blob(P(1.30, a1, 0.022), tng(a1) * 0.17, 0.11, 0.019, 'slime',
           lambda t, th, co: mix(SL_D, SL_L, ss(0.2, 0.9, sin(pi * t)) * (0.6 + 0.4 * ss(0.0, 1.0, sin(th)))), up=Z, n=8, k=6, mat=SLIME)

def build_roots(b):
    for q, (a, r0, ln, th_, drift) in enumerate(ROOTS):
        bn = 'root%d' % (q // 2)
        k = 6
        pts, rr = [], []
        for s in range(k):
            t = s / (k - 1)
            aa = a + drift * t * t + 0.07 * sin(5 * t + 6 * hsh(q, 51)) * t
            r = min(r0 + (0.14 + ln) * t, lim(aa) - 0.03)
            rad_ = th_ * (1 - 0.82 * t ** 0.8)
            pts.append(P(r, aa, max(rad_ + 0.016, 0.115 - 0.11 * t + 0.018 * sin(7 * t + q) * t * (1 - t) * 4)))
            rr.append(rad_)
        b.tube(pts, rr, bn, wood(q + 100, 0.12), n=6, k=9, mat=WOOD, capk=1.2, up=Z)

def build(b):
    build_body(b)
    build_pores(b)
    build_seams(b)
    build_cage(b)
    build_chitin(b)
    build_eggs(b)
    build_slime(b)
    build_roots(b)

# ------------------------------------------------------------------ clips
RIBN = ['rib%d' % i for i in range(NR)]
SPIKEN = ['spike%d' % i for i in range(NR)]
GEMN = ['gem%d' % i for i in GEMS]
ROOTN = ['root%d' % k for k in range(NROOT)]
MOVED = RIBN + SPIKEN + ROOTN + ['shield', 'arm', 'glow', 'eggs0', 'eggs1']
SCALED = MOVED + GEMN + ['body', 'cap', 'slime']
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    s = sin(w)
    sc['body'] = (1 + 0.012 * s, 1 + 0.020 * s, 1 + 0.012 * s)          # slow breathing
    for i, n in enumerate(RIBN):                                        # the cage rides on the breath, each bone a little late
        k = sin(w - 0.25 - 0.1 * (i % 3))
        fk[n] = (I4, tuple(rad(A[i]) * 0.014 * k + Z * 0.008 * k))
    sc['cap'] = uni(1 + 0.014 * sin(w - 1.3))
    fk['glow'] = (I4, (0, 0, 0.003 + 0.003 * sin(2 * w)))
    for k, n in enumerate(GEMN):                                        # a pulse runs round the sacs
        sc[n] = uni(1 + 0.20 * max(0.0, cos(w - k * 2 * pi / len(GEMN))) ** 4)
    for i, n in enumerate(SPIKEN):
        fk[n] = (Rz(2.5 * D * sin(w + 1.7 * i)), (0, 0, 0))
    for k, n in enumerate(('eggs0', 'eggs1')):
        sc[n] = uni(1 + 0.05 * sin(2 * w + 2.0 * k))
        fk[n] = (Rz(3 * D * max(0.0, sin(w + 2.5 * k)) ** 6), (0, 0, 0))
    fk['arm'] = (Ry(-5 * D * max(0.0, sin(w - 0.6)) ** 8), (0, 0, 0))   # a small twitch of the claw
    sc['shield'] = uni(1 + 0.012 * sin(w + 0.5))
    sc['slime'] = (1.0, 1 + 0.07 * sin(w + 2.0), 1.0)
    for k, n in enumerate(ROOTN):
        fk[n] = (Rz(1.5 * D * sin(w + 0.9 * k)), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.07):
    """Scale of a part that swells from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.72, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    r = curve([(0, 0.64, 's'), (21, 1.04, 'o'), (27, 1.0, 's')], f)     # the body swells from a low mound
    sc['body'] = (r, curve([(0, 0.30, 's'), (19, 1.07, 'o'), (27, 1.0, 's')], f), r)
    sc['cap'] = uni(curve([(12, 0.72, 's'), (30, 1.05, 'o'), (35, 1.0, 's')], f))
    for k, n in enumerate(ROOTN):                                       # roots creep out
        sc[n] = uni(grow(f, 1 + 2.4 * ((k * 3) % NROOT), 15, over=1.03))
    for k, i in enumerate((0, 8, 1, 7, 2, 6, 3, 5, 4)):                 # struts grow from their feet, round from the front
        t0 = 19 + 2.7 * k
        sc['rib%d' % i] = uni(grow(f, t0, 12, over=1.04))
        sc['spike%d' % i] = OFF if f < t0 + 9 else uni(curve([(t0 + 9, 0.02, 's'), (t0 + 13, 1.25, 'o'), (t0 + 16, 1.0, 's')], f))
    sc['shield'] = OFF if f < 42 else uni(grow(f, 42, 10))              # the chitin slides on
    fk['shield'] = (I4, tuple(SH_N * curve([(42, 0.25, 's'), (52, 0.0, 'o')], f)))
    sc['arm'] = OFF if f < 47 else uni(grow(f, 47, 10))
    fk['arm'] = (Ry(curve([(47, -0.5, 's'), (57, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(('eggs0', 'eggs1')):
        sc[n] = OFF if f < 52 + 4 * k else uni(grow(f, 52 + 4 * k, 9, over=1.15))
    sc['slime'] = OFF if f < 60 else (1.0, curve([(60, 0.03, 's'), (69, 1.06, 'i'), (71, 1.0, 's')], f), 1.0)
    for k, n in enumerate(GEMN):                                        # the sacs swell
        t0 = 55 + 1.3 * k
        sc[n] = uni(curve([(t0, 0.02, 's'), (t0 + 4, 1.22, 'o'), (t0 + 7, 1.0, 's')], f))
    fk['glow'] = (I4, (0, 0, curve([(58, -0.06, 's'), (70, 0.0, 'o')], f)))          # the amber seams rise out of the cap
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: nothing is mirrored, so both flanks get their own view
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

NOTE = ('The glowing green sacs, the thin glowing amber seams on the top, the pale green slime drips and the tiny glowing specks on the eggs stay '
        'exactly as rendered: keep their shapes and paint nothing over them. Keep every strut, spike, claw, plate, egg and root exactly where the '
        'render shows it and add no parts. Keep the deep shadows between the lobes dark.')
UNIT = dict(
    slug='metamorphic_chamber_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/metamorphic_chamber_dome_idle.png',
    describe='an organic insect-hive gestation organ: a squat lumpy dome of bulging dark green lobes covered in turtle-shell scale plates, held in a cage of heavy brown bone-like wooden struts that stand on clawed feet; glowing green sacs sit in the lower joints of the cage and tan horn spikes on the upper joints; the lower lobes are fat rolls with small dark pores; the top is a cap of scale plates whose central plates are lit warm amber-orange from glowing seams; on the front a shield of iridescent blue-green chitin plates with copper rims and a spined chitin arm ending in a horn claw, clusters of small tan eggs with glowing green specks, green slime drips and brown roots at the ground',
    paint_style='dark mossy green organic lobes with a turtle-shell pattern of rounded scale plates and deep dark-green to black seams, yellow-green highlights on the bulges, bluish teal in the shadows; rough brown bark-and-bone struts with grain, cracks and knuckles; pale tan horn claws and spikes with dark roots; glossy iridescent blue, teal and violet chitin with copper-orange edges; thin webs and drips of translucent green slime between struts; warm amber-orange light on the central top plates. Strong contrast, dark saturated colours, nothing pale or washed out, nothing metallic.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
