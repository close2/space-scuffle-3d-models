"""Grave Wyrm (grave_burrower, Nocturne Coven): a heavy bone wyrm of black iron plates, bone ribs and spines with a
big horned skull and a bladed tail. Run: ../kit/unit.sh grave_burrower stills clip=Walk

The rest pose is the game picture's pose: the body lies in a flat coil (one spiral turn round the hub, the tail
peeling off to the rear and lifting its blade) and the front rears out of it in an S-curve in the XZ plane, the
skull carried high and pointing forward. One bone chain follows the 3D centreline (tail bones from the hub back,
a hub 'body', neck bones up to the head); every body ring is skinned smoothly to its bone and the neighbours.
The pose is not left-right symmetric, so the paint views are overridden below (no mirrored side view)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees

# ------------------------------------------------------------------ colours and materials
IVORY = L(0.88, 0.80, 0.58); BONE = L(0.76, 0.66, 0.44); BONE_D = L(0.46, 0.36, 0.22)
IRON = L(0.25, 0.25, 0.28); IRON_L = L(0.46, 0.46, 0.50); IRON_D = L(0.11, 0.11, 0.13)
SCALE = L(0.20, 0.17, 0.16); SCALE_D = L(0.08, 0.07, 0.07)
RED = L(0.46, 0.12, 0.12); RED_D = L(0.24, 0.05, 0.06)
HORN_C = L(0.30, 0.24, 0.20); HORN_D = L(0.09, 0.08, 0.08)
VOID = L(0.05, 0.03, 0.03)
EMBER = L(1.0, 0.10, 0.05)
MATS = [
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Leather', rough=0.7, coat=0.1),
    dict(name='Glow', emit=1.0, rough=0.3),          # vertex colour, so the eyes and runes take paint too
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.7),
    dict(name='Scale', rough=0.45, coat=0.3),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
] + EARTH_MATS
EARTH = (6, 7, 8)
MBONE, LEATH, GLOWM, IRONM, SCALEM, HORNM = range(6)

# ------------------------------------------------------------------ centreline
Z3 = V((0, 0, 1))
DS = 0.01
RHO0, GROW, SPIRAL, TAILLEN = 0.47, 0.56, radians(345), 2.0

def _spiral_len():
    d = turned = 0.0
    while turned < SPIRAL:
        turned += DS / (RHO0 + GROW * turned / (2 * pi)); d += DS
    return d

D1 = _spiral_len()
DT = D1 + TAILLEN                    # arc length of the body behind the hub
RKEYS = [(0, 0.27), (0.8, 0.245), (D1, 0.21), (D1 + 0.7, 0.17), (D1 + 1.4, 0.11), (DT, 0.04)]

def lerpk(keys, x):
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            return v0 + (v1 - v0) * max(0.0, (x - x0) / (x1 - x0))
    return keys[-1][1]

def _tail_path():
    """The body behind the hub, walked backward from the hub: a spiral turn on the ground, then the tail."""
    pts, rad = [], []
    a, turned, x, y, lift, d = pi, 0.0, 0.0, 0.0, 0.0, 0.0
    k1 = 1 / (RHO0 + GROW * SPIRAL / (2 * pi))
    while d <= DT + 1e-6:
        r = lerpk(RKEYS, d)
        pts.append(V((x, y, 0.9 * r + lift))); rad.append(r)
        u = (d - D1) / TAILLEN
        kap = 1 / (RHO0 + GROW * turned / (2 * pi)) if d < D1 else k1 * (1 - 1.5 * u)
        p = radians(64) * ss(0.42, 0.95, u) if d >= D1 else 0.0
        a -= kap * DS; turned += kap * DS
        x += cos(a) * cos(p) * DS; y += sin(a) * cos(p) * DS; lift += sin(p) * DS
        d += DS
    return pts, rad

# the reared front, in the XZ plane: (x, z, radius) from the hub to the base of the skull
TRUNK = [(0.0, 0.243, 0.27), (0.30, 0.46, 0.29), (0.52, 0.86, 0.32), (0.48, 1.26, 0.33), (0.32, 1.62, 0.32),
         (0.30, 1.96, 0.31), (0.50, 2.22, 0.29), (0.82, 2.30, 0.275), (1.10, 2.16, 0.26)]
SUB = 40
_tp, _tr = _tail_path()
_lead = [(-0.3, 0.243, 0.27)] + TRUNK
_up = cr([(x, 0, z) for x, z, r in _lead], (len(_lead) - 1) * SUB + 1)[SUB:]
_ur = [v[0] for v in cr([(r, 0) for x, z, r in _lead], (len(_lead) - 1) * SUB + 1)][SUB:]
FINE = _tp[::-1] + _up[1:]
FRAD = _tr[::-1] + _ur[1:]
IHUB = len(_tp) - 1
ARC = [0.0]
for _a, _b in zip(FINE, FINE[1:]):
    ARC.append(ARC[-1] + (_b - _a).length)
STOT = ARC[-1]
S_HUB = ARC[IHUB]
SC = [ARC[IHUB + i * SUB] for i in range(len(TRUNK))]   # arc position of every trunk control point

def _at(s):
    s = max(0.0, min(STOT, s))
    lo, hi = 0, len(ARC) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if ARC[m] <= s:
            lo = m
        else:
            hi = m
    return lo, (s - ARC[lo]) / max(ARC[hi] - ARC[lo], 1e-9)

def cpos(s):
    i, f = _at(s)
    return FINE[i].lerp(FINE[i + 1], f)

def crad(s):
    i, f = _at(s)
    return FRAD[i] * (1 - f) + FRAD[i + 1] * f

def ctan(s):
    return (cpos(min(s + 0.03, STOT)) - cpos(max(s - 0.03, 0.0))).normalized()

def cdors(s):
    """The back's direction: up for the body on the ground, in the XZ plane for the reared front."""
    t = ctan(s)
    if s > S_HUB:
        return V((-t.z, 0, t.x)).normalized()
    return (Z3 - t * t.z).normalized()

def cside(s):
    return cdors(s).cross(ctan(s)).normalized()      # the animal's left

NTAIL = 26
LT = S_HUB / NTAIL
NECK = ['n%d' % i for i in range(1, len(TRUNK) - 1)]
# (bone, arc start, arc end), ascending along the body
CHAIN = [('t%d' % (NTAIL - i), i * LT, (i + 1) * LT) for i in range(NTAIL)] + [('body', SC[0], SC[1])] + \
        [(n, SC[1 + i], SC[2 + i]) for i, n in enumerate(NECK)]

def cidx(s):
    for i, (_, a, b_) in enumerate(CHAIN):
        if s <= b_:
            return i
    return len(CHAIN) - 1

def sbone(s):
    return CHAIN[cidx(s)][0]

def wchain(s):
    """Smooth skin weights at arc position s: the bone there and, toward each joint, half of its neighbour."""
    i = cidx(s)
    n, a, b_ = CHAIN[i]
    u = max(0.0, min(1.0, (s - a) / (b_ - a)))
    wn = 0.5 * ss(0.4, 1.0, u) if i < len(CHAIN) - 1 else 0.0
    wp = 0.5 * ss(0.6, 0.0, u) if i > 0 else 0.0
    w = [(n, 1 - wn - wp)]
    if wn: w.append((CHAIN[i + 1][0], wn))
    if wp: w.append((CHAIN[i - 1][0], wp))
    return w

PLATE_SN = 0.30     # sin(th) above which the cross-section is the iron back plate

def belly_lim(s):
    """sin(th) below which the cross-section is bone belly: a strip on the ground, the whole front on the trunk."""
    return -0.42 + 0.42 * ss(S_HUB + 0.1, S_HUB + 0.9, s)

def surf(s, th, lift=1.0):
    """Point on the body surface at arc s, angle th (pi/2 = back, 0 = left flank, pi = right flank), and its
    outward normal."""
    r = crad(s)
    d, sd = cdors(s), cside(s)
    n = (sd * cos(th) / r + d * sin(th) / (r * 0.9)).normalized()
    return cpos(s) + (sd * cos(th) * r + d * sin(th) * r * 0.9) * lift, n

def mth(th, sg):
    return th if sg > 0 else pi - th

# ------------------------------------------------------------------ parts
def build_bones():
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', cpos(SC[0]), cpos(SC[1]), 'root')
    for i in range(1, NTAIL + 1):
        bone('t%d' % i, cpos(S_HUB - (i - 1) * LT), cpos(S_HUB - i * LT), 't%d' % (i - 1) if i > 1 else 'body')
    for i, n in enumerate(NECK):
        bone(n, cpos(SC[1 + i]), cpos(SC[2 + i]), NECK[i - 1] if i else 'body')

def ring_list():
    rings = []
    for n, a, e_ in CHAIN:
        m = max(1, round((e_ - a) / 0.23))
        rings += [(n, a + (e_ - a) * i / m, a + (e_ - a) * (i + 1) / m) for i in range(m)]
    return rings

def build_body(b):
    b.side = 1
    rings = ring_list()
    for n, a, e_ in rings:
        s0, s1 = max(a - 0.03, 0.0), min(e_ + 0.07, STOT)
        ts = [s0 + (s1 - s0) * j / 6 for j in range(7)]
        # every ring is one shingle: wider at its rear lip, tucked under the lip of the one in front
        rad = [(crad(s) * (1.10 - 0.15 * j / 6), crad(s) * 0.9 * (1.10 - 0.15 * j / 6)) for j, s in enumerate(ts)]
        lim = belly_lim((a + e_) / 2)

        def col(t, th, co, lim=lim):
            sn = sin(th)
            plate = mix(mix(IRON, IRON_L, 0.7 * ss(0.22, 0.0, t)), IRON_D, 0.8 * ss(0.45, 1.0, t))
            flank = mix(SCALE, SCALE_D, ss(0.2, 0.9, t))
            c = mix(flank, plate, ss(PLATE_SN - 0.05, PLATE_SN + 0.05, sn))
            v = mix(BONE_D, BONE, 0.2 + 0.8 * ss(0.9, 0.15, t))
            v = mix(v, IVORY, 0.5 * ss(-0.5, -1.0, sn) * ss(0.9, 0.2, t))
            return mix(v, c, ss(lim - 0.08, lim + 0.08, sn))
        b.tube([cpos(s) for s in ts], rad, lambda t, co, s0=s0, s1=s1: wchain(s0 + (s1 - s0) * t), col,
               n=24, e=2.2, up=cdors((a + e_) / 2), capk=0.25,
               mod=lambda t, th: 1 + 0.16 * ss(PLATE_SN - 0.06, PLATE_SN + 0.06, sin(th)) * (1 - 0.5 * t),
               mat=lambda t, th, lim=lim: MBONE if sin(th) < lim else IRONM if sin(th) > PLATE_SN else SCALEM)
    # tail blade: a sickle of dark iron with two barbs, in the plane of the tail's back
    tip, e_, u_ = cpos(0), -ctan(0.0), cdors(0.03)
    tl = lambda x, z: tip + (e_ * -x + u_ * z) * 2.0
    tb = 't%d' % NTAIL
    b.tube([tl(0.05, 0), tl(-0.12, 0), tl(-0.29, 0.08), tl(-0.40, 0.23), tl(-0.43, 0.40)],
           [(0.03, 0.05), (0.03, 0.11), (0.024, 0.13), (0.018, 0.08), (0.004, 0.01)], tb,
           lambda t, th, co: mix(mix(IRON_D, IRON, 0.5 + 0.5 * t), IRON_L, 0.6 * abs(sin(th)) ** 6), up=e_ + u_ * 0.3, k=14, n=10,
           e=1.5, capk=1.5, mat=IRONM)
    b.spine(tl(-0.17, 0.06), tl(-0.11, 0.25), 0.045, tb, c0=IRON, c1=IRON_L, mid=tl(-0.17, 0.15), mat=IRONM)
    b.spine(tl(-0.22, -0.03), tl(-0.06, -0.09), 0.036, tb, c0=IRON, c1=IRON_L, mat=IRONM)
    return rings

def build_spines(b, rings):
    """Bone spines along both edges of the back plates, ribs clawing round the front of the raised trunk,
    a crest of spikes on the neck, glowing runes on the plates."""
    b.side = 1
    th_p = asin(PLATE_SN) + 0.10
    for i, (n, a, e_) in enumerate(rings):
        sm = a + (e_ - a) * 0.3
        r = crad(sm)
        if r < 0.05:
            continue
        tg = ctan(sm)
        up_ = ss(S_HUB + 0.25, S_HUB + 0.85, sm)        # 0 on the ground, 1 on the trunk
        for sg in (1, -1):
            # upper row, at the plate edge
            p, nrm = surf(sm, mth(th_p, sg), 0.98)
            ln = 0.10 + r * (0.85 + 0.35 * up_)
            dr = (nrm + Z3 * 0.35 * (1 - up_) - tg * 0.55).normalized()
            b.spine(p - dr * 0.03, p + dr * ln, 0.02 + r * 0.16, n, c0=BONE_D, c1=IVORY, mid=p + dr * ln * 0.5 + nrm * ln * 0.12)
            if up_ < 0.5:
                # lower row, where the belly begins
                p, nrm = surf(sm, mth(asin(belly_lim(sm)) + 0.06, sg), 0.97)
                ln = 0.07 + r * 0.6
                dr = (nrm - tg * 0.6 + Z3 * 0.1).normalized()
                b.spine(p - dr * 0.03, p + dr * ln, 0.016 + r * 0.13, n, c0=BONE_D, c1=IVORY)
            else:
                # a rib: from the plate edge round the flank, its claw free in front
                ths = [0.24, -0.1, -0.42, -0.72, -0.98]
                lf = [1.0, 1.07, 1.10, 1.14, 1.34]
                pts = [surf(sm - 0.03 * k_, mth(th, sg), l)[0] for k_, (th, l) in enumerate(zip(ths, lf))]
                b.tube(pts, [0.05, 0.054, 0.046, 0.03, 0.005], sbone(sm), lambda t, th, co: mix(BONE_D, IVORY, 0.25 + 0.75 * t),
                       k=11, n=8, capk=1.5, mat=MBONE)
            # runes and glowing cracks on the plate
            if i % 3 == 0 and r > 0.1:
                p, nrm = surf(sm + 0.06, mth(0.95, sg), 1.17)
                b.blob(p, tg * 0.07 + nrm.cross(tg) * 0.025, 0.018, 0.014, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
                b.blob(p + tg * 0.04, nrm.cross(tg) * 0.05, 0.016, 0.014, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
            elif i % 3 == 1 and r > 0.1:
                p, nrm = surf(sm + 0.05, mth(0.62, sg), 1.17)
                b.blob(p, tg * 0.05 - nrm.cross(tg) * 0.04, 0.017, 0.014, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
        # crest on the neck, growing toward the head
        if sm > SC[3]:
            g = ss(SC[3], STOT, sm)
            p, nrm = surf(sm, pi / 2, 1.0)
            ln = 0.22 + 0.26 * g
            dr = (nrm - tg * 0.55).normalized()
            b.spine(p - dr * 0.04, p + dr * ln, 0.05 + 0.02 * g, n, c0=HORN_C, c1=HORN_D, mid=p + dr * ln * 0.5 + nrm * 0.04)
        elif i % 2 == 0:
            # a rivet boss on the middle of every other plate
            p, nrm = surf(sm, pi / 2, 1.12)
            b.blob(p, tg * 0.04, 0.04, 0.026, n, IRON_L, up=nrm, n=8, k=5, mat=IRONM)

def build_harness(b):
    """Leather straps round the base of the trunk and the pointed iron plate they hold on its front."""
    b.side = 1
    for sa in (SC[1] + 0.05, SC[2] + 0.10, SC[4]):
        r = crad(sa) * 1.12
        b.tube([cpos(sa - 0.045), cpos(sa + 0.045)], [(r, r * 0.9)] * 2, lambda t, co, sa=sa: wchain(sa), RED, n=24, e=2.2,
               up=cdors(sa), caps=(False, False), mat=LEATH,
               mod=lambda t, th: 1 + 0.16 * ss(PLATE_SN - 0.06, PLATE_SN + 0.06, sin(th)))
        for sg in (1, -1):
            p, nrm = surf(sa, mth(-0.5, sg), 1.14)
            b.blob(p, ctan(sa) * 0.06, 0.04, 0.026, sbone(sa), IRON_L, up=nrm, n=8, k=5, e=3.5, mat=IRONM)   # buckle
    sa = SC[1] + 0.22
    p, nrm = surf(sa, -pi / 2, 1.08)
    tg = ctan(sa)
    b.tube([p + tg * 0.27, p + tg * 0.11, p - tg * 0.08, p - tg * 0.32], [(0.13, 0.04), (0.22, 0.05), (0.18, 0.05), (0.012, 0.015)],
           sbone(sa), rim(IRON, IRON_L, 0.55), up=nrm, n=12, e=2.6, k=10, bend=-0.25, mat=IRONM)
    b.blob(p + nrm * 0.045, tg * 0.04, 0.04, 0.026, sbone(sa), IRON_L, up=nrm, n=8, k=5, mat=IRONM)

# The skull is authored in the coordinates below and then scaled by HS about HO onto the end of the neck (hmap).
HS, HO = 1.3, V((0.72, 0, 1.57))

def hmap(p):
    p = V(p)
    return cpos(STOT) + (p - HO) * HS

HB_, SN = V((0.62, 0, 1.58)), V((1.46, 0, 1.22))      # back of the skull, tip of the snout
HD = (SN - HB_).normalized()
HF = V((-HD.z, 0, HD.x))                               # up, seen from the head
JAW_OPEN = radians(22)
JH = HB_.lerp(SN, 0.20) - HF * 0.15
JD = V((HD.x * cos(JAW_OPEN) + HD.z * sin(JAW_OPEN), 0, -HD.x * sin(JAW_OPEN) + HD.z * cos(JAW_OPEN)))
JC = JH + JD * 0.62
SKULL = [(0, (0.17, 0.15)), (0.2, (0.255, 0.205)), (0.45, (0.24, 0.185)), (0.68, (0.175, 0.14)), (0.9, (0.15, 0.125)), (1, (0.105, 0.085))]

def build_head(b):
    b.side = 1
    bone('head', cpos(STOT), hmap(SN), NECK[-1])
    bone('jaw', hmap(JH), hmap(JC), 'head')
    vert0, c0_ = b.vert, len(b.charts)
    b.vert = lambda co, color, bone_, t: vert0(hmap(co), color, bone_, t)

    def hcol(t, th, co):
        c_ = mix(BONE, IVORY, ss(-0.1, 0.9, sin(th)))
        c_ = mix(c_, BONE_D, 0.6 * ss(0.0, -0.9, sin(th)))
        return mix(c_, RED_D, 0.85 * ss(-0.55, -0.9, sin(th)))        # the roof of the mouth
    b.tube([HB_.lerp(SN, t) for t, _ in SKULL], [r for _, r in SKULL], 'head', hcol, up=HF, k=18, n=20, e=2.6, capk=0.5,
           mat=lambda t, th: LEATH if sin(th) < -0.75 else MBONE)
    # iron diamond and glowing rune on the forehead
    fh = HB_.lerp(SN, 0.30) + HF * 0.192
    b.blob(fh, HD * 0.07, 0.042, 0.02, 'head', rim(IRON, IRON_L, 0.4), up=HF, n=8, k=6, mat=IRONM)
    # lower jaw, open
    jf = V((-JD.z, 0, JD.x))
    b.tube([JH - JD * 0.10, JH.lerp(JC, .35), JH.lerp(JC, .75), JC], [(0.19, 0.10), (0.20, 0.095), (0.15, 0.075), (0.10, 0.055)],
           'jaw', lambda t, th, co: mix(mix(BONE_D, BONE, 0.3 + 0.7 * t), RED_D, 0.85 * ss(0.5, 0.9, sin(th)) * (abs(cos(th)) < 0.5)),
           up=jf, k=12, n=16, e=2.8, capk=0.6, mat=lambda t, th: LEATH if sin(th) > 0.8 else MBONE)
    # the dark gullet between the jaws
    b.blob(HB_.lerp(SN, 0.22) - HF * 0.12, HD * 0.20, 0.16, 0.13, 'head', mix(RED_D, VOID, 0.5), up=HF, n=10, k=6, mat=LEATH)
    b.blob(JH + JD * 0.20 + jf * 0.045, JD * 0.15, 0.06, 0.022, 'jaw', RED, up=jf, n=8, k=6, mat=LEATH)      # tongue
    for dx in (-0.02, 0.03):
        b.spine(JC + jf * -0.02 + JD * dx, JC - jf * 0.10 + JD * (dx - 0.03), 0.022, 'jaw', c0=BONE_D, c1=IVORY)
    for s in (1, -1):
        b.side = s
        # eye socket, glowing eye, brow, cheekbone
        ec = HB_.lerp(SN, 0.46) + HF * 0.07 + V((0, 0.185, 0))
        b.blob(ec, HD * 0.10 + HF * 0.012, 0.07, 0.075, 'head', VOID, up=HF, n=10, k=7, mat=SCALEM)
        b.blob(ec + V((0, 0.046, 0)) + HD * 0.01, HD * 0.06, 0.042, 0.054, 'head', EMBER, up=HF, n=10, k=6, mat=GLOWM)
        b.blob(ec + HF * 0.095 - V((0, 0.03, 0)) - HD * 0.01, HD * 0.15 - HF * 0.045, 0.042, 0.028, 'head', IVORY, up=HF, e=2.6, k=7)
        b.blob(ec - HF * 0.105 + V((0, 0.02, 0)) - HD * 0.05, HD * 0.19, 0.045, 0.032, 'head', BONE, up=HF, e=2.6, k=7)
        # red cracks beside the forehead plate and under the eye
        b.blob(fh + HD * 0.09 + V((0, 0.035, 0)) - HF * 0.012, HD * 0.035 + V((0, 0.02, 0)), 0.010, 0.010, 'head', EMBER, up=HF, n=6, k=5, mat=GLOWM)
        b.blob(ec - HF * 0.085 + HD * 0.11 + V((0, 0.035, 0)), HD * 0.03 - HF * 0.03, 0.009, 0.009, 'head', EMBER, n=6, k=5, mat=GLOWM)
        # nostril
        b.blob(HB_.lerp(SN, 0.91) + HF * 0.10 + V((0, 0.055, 0)), HD * 0.06, 0.036, 0.04, 'head', VOID, up=HF, n=8, k=6, mat=SCALEM)
        # the hollow of the cheek behind the eye
        b.blob(HB_.lerp(SN, 0.24) - HF * 0.035 + V((0, 0.225, 0)), HD * 0.085 - HF * 0.02, 0.05, 0.06, 'head', VOID, up=HF, n=8, k=6, mat=SCALEM)
        # great horns: up and back, the tips swept up
        hb = HB_.lerp(SN, 0.15) + HF * 0.13 + V((0, 0.13, 0))
        b.tube([hb - V((-0.02, 0.01, 0.05)), hb + V((-0.14, 0.07, 0.16)), hb + V((-0.27, 0.12, 0.36)), hb + V((-0.30, 0.15, 0.54))],
               [0.085, 0.07, 0.046, 0.004], 'head', lambda t, th, co: mix(HORN_C, HORN_D, 0.3 + 0.7 * t), n=9, k=14, capk=1.5, mat=HORNM,
               mod=lambda t, th: 1 + 0.06 * sin(t * pi * 9) ** 2 * (t < 0.8))
        hb = HB_.lerp(SN, 0.08) + HF * 0.03 + V((0, 0.20, 0))
        b.spine(hb, hb + V((-0.30, 0.13, 0.22)), 0.05, 'head', c0=HORN_C, c1=HORN_D, mid=hb + V((-0.16, 0.09, 0.07)))
        # dark spikes behind the jaw hinge
        for t, ln, dz in ((0.16, 0.22, -0.02), (0.24, 0.17, -0.10)):
            cb = HB_.lerp(SN, t) - HF * 0.11 + V((0, 0.215, 0))
            b.spine(cb, cb + V((-ln, ln * 0.45, dz)), 0.034, 'head', c0=HORN_C, c1=HORN_D)
        # teeth of the upper jaw (fangs in front) and of the lower jaw
        for t, ln, r in ((0.96, 0.20, 0.04), (0.86, 0.14, 0.032), (0.76, 0.13, 0.03), (0.66, 0.12, 0.03), (0.56, 0.10, 0.027), (0.46, 0.09, 0.026)):
            ra = keyed(SKULL, t)
            tb = HB_.lerp(SN, t) - HF * ra[1] * 0.75 + V((0, ra[0] * 0.72, 0))
            b.spine(tb, tb - HF * ln + HD * 0.02, r, 'head', c0=BONE, c1=IVORY)
        for t, ln, r, y in ((0.93, 0.15, 0.033, 0.06), (0.80, 0.11, 0.028, 0.105), (0.66, 0.10, 0.026, 0.13), (0.52, 0.09, 0.025, 0.15)):
            tb = JH.lerp(JC, t) + jf * 0.02 + V((0, y, 0))
            b.spine(tb, tb + jf * ln + JD * 0.015, r, 'jaw', c0=BONE, c1=IVORY)
        # bone hooks along the jaw
        for t, ln in ((0.35, 0.10), (0.60, 0.08)):
            cb = JH.lerp(JC, t) + V((0, 0.165 - 0.06 * t, 0)) - jf * 0.02
            b.spine(cb, cb - jf * ln * 0.8 + V((0, ln * 0.5, 0)) - JD * 0.03, 0.02, 'jaw', c0=BONE_D, c1=IVORY)
    b.side = 1
    b.vert = vert0
    for c in b.charts[c0_:]:                 # the atlas charts were measured before the scaling
        c[0] *= HS; c[1] *= HS
        for f in c[2]:
            for lp in f.loops:
                lp[b.auv].uv = lp[b.auv].uv * HS

def build(b):
    build_bones()
    rings = build_body(b)
    build_spines(b, rings)
    build_harness(b)
    build_head(b)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((0.10, 0.30, 0)), (1.50, 1.30), 0.22
CLODS = ['clod1', 'clod2', 'clod3']
HEAP_PROF = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]

def heap_height(r, h):
    """Height of the heap's dome at relative radius r."""
    for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
        if r1 <= r <= r0:
            return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
    return h if r < 0.5 else 0.0

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (copied from mortar_stag; rougher than the kit's
    `mound`): a bumpy dome of radii rx (along X), ry and height h around the ground point c with a ragged outline,
    covered with `clumps` half-sunk clods of three tones between the relative radii `ring`, small ones at the rim.
    World units. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the height is
    the second value."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    earth, light, dark = mats
    prof = HEAP_PROF
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), heap_height(min(r, 1.0), h) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def build_burrow(b):
    """The bed of earth the wyrm sinks its coil into and three clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=4, clumps=14, ring=(0.72, 1.02))
        clods(b, CLODS, MOUND_C, 1.25, 0.10, EARTH[:2])

# ------------------------------------------------------------------ clips
NW, NA = 36, 24
TH, LW = 1.45, 3.6                # largest heading angle (rad) and arc length of one wave of the slither
TRAVEL = sum(cos(TH * sin(2 * pi * (i + 0.5) / 400)) for i in range(400)) / 400 * LW   # ground covered by one wave
TAILB = ['t%d' % i for i in range(1, NTAIL + 1)]
TJ = [cpos(S_HUB - i * LT) for i in range(NTAIL + 1)]
TDIR = [(TJ[i + 1] - TJ[i]).normalized() for i in range(NTAIL)]      # rest direction of every tail bone (backward)
TLEN = [(TJ[i + 1] - TJ[i]).length for i in range(NTAIL)]

def fr3(t):
    """Frame of a tail bone pointing along t with its back up."""
    t = t.normalized()
    d = (Z3 - t * t.z).normalized()
    return Matrix((t, d, t.cross(d))).transposed()

TREST = [fr3(t) for t in TDIR]

def tail_fk(fk, yaw, q0):
    """Lays the tail out behind the hub: yaw(i) is the heading of the body at tail bone i (0 = straight behind,
    along -X); every bone keeps the pitch of its rest pose. q0 is the hub's own rotation. Returns the mean
    sideways position of the tail."""
    qp, y, ysum = q0.to_3x3(), 0.0, 0.0
    for i, n in enumerate(TAILB):
        bz = TDIR[i].z
        hz = sqrt(1 - bz * bz)
        a = yaw(i)
        t = V((-hz * cos(a), -hz * sin(a), bz))
        q = fr3(t) @ TREST[i].transposed()
        fk[n] = ((q @ qp.transposed()).to_4x4(),)
        qp = q
        y += t.y * TLEN[i]; ysum += y
    return ysum / NTAIL

def env(d):
    return 0.22 + 0.78 * ss(0.1, 1.5, d)

def walk(f):
    """Slither: the coil is paid out into a wide serpentine behind the reared front. The wave runs down the body
    at the speed the ground scrolls, so the bends stay on their spots of ground while the body flows through
    them. The hub and the raised neck sway against it and the head stays pointed ahead."""
    phi = (f % NW) / NW
    w = 2 * pi * phi
    d = radians
    fk = {}
    yb = 0.6 * TH * env(0) * sin(-w)
    ym = tail_fk(fk, lambda i: TH * env((i + 0.5) * LT) * sin(2 * pi * ((i + 0.5) * LT / LW - phi)), Rz(yb))
    fk['body'] = (Rz(yb), (0, -0.35 * ym, 0))
    sw, cw = sin(w), cos(w)
    fk[NECK[0]] = (Rz(-0.5 * yb) @ Rx(d(3.0) * cw),)
    fk[NECK[1]] = (Rx(d(2.5) * sin(w + 1.1)),)
    fk[NECK[2]] = (Rz(-0.5 * yb) @ Rx(d(-2.5) * sin(w + 0.7)) @ Ry(d(1.5) * sin(2 * w)),)
    fk[NECK[3]] = (Rx(d(-2.5) * sin(w + 0.4)),)
    fk[NECK[4]] = (Rx(d(-2.0) * sin(w + 0.1)) @ Ry(d(-1.5) * sin(2 * w - 0.5)),)
    fk[NECK[5]] = (Rz(d(2.0) * sw),)
    fk[NECK[6]] = (Rz(d(-2.0) * sw),)
    fk['head'] = (Rx(d(-2.0) * sin(w - 0.3)) @ Ry(d(2.5) * sin(2 * w - 0.9)),)
    fk['jaw'] = (Ry(d(-4.0) + d(4.0) * sin(2 * w - 1.5)),)
    return fk, planted, {}

# Attack: the neck is keyed by the pitch of every bone against its rest direction (degrees, positive = up and back)
NCH = NECK + ['head']
JR = [cpos(SC[1 + i]) for i in range(len(NCH))]          # heads of the neck bones and of the head bone
SNW = hmap(SN)
WIND = [8, 14, 16, 14, 16, 22, 26, 30]
STRIKE_SHAPE = [-8, -22, -55, -78, -80, -74, -58, -52]
F_WIND, F_HIT, F_HOLD = 7.0, 10.0, 14.0

def rot2(v, a):
    a = radians(a)
    return V((v.x * cos(a) - v.z * sin(a), 0, v.x * sin(a) + v.z * cos(a)))

def snout(angles):
    """World position of the tip of the snout for the given neck pitches."""
    p = JR[0].copy()
    for i in range(len(JR) - 1):
        p = p + rot2(JR[i + 1] - JR[i], angles[i])
    return p + rot2(SNW - JR[-1], angles[-1])

def solve_strike():
    """Scales the strike shape until the snout is just in the ground."""
    lo, hi = 0.3, 1.6
    for _ in range(40):
        m = (lo + hi) / 2
        z = snout([a * m for a in STRIKE_SHAPE]).z
        lo, hi = (lo, m) if z < -0.02 else (m, hi)
    return [a * lo for a in STRIKE_SHAPE]

STRIKE = solve_strike()
HIT = snout(STRIKE)
print('UNIT strike angles', [round(a) for a in STRIKE], 'snout', [round(x, 2) for x in HIT], 'travel', round(TRAVEL, 2), flush=True)

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(NA, 0, 's')], f - lag)

def attack(f):
    """Ossuary Spines: the neck rears up and back with the jaws wide (frames 0-7), the head slams into the ground
    in front of the coil (hit at 10) and stays there while the spines run forward, then the neck lifts back into
    rest at 24. The coil tightens for the strike and the tail blade flicks."""
    d = radians
    fk = {'body': (Rz(0.0),)}
    coil = ac([(F_WIND, 1.1, 's'), (F_HIT + 0.5, -0.9, 'i'), (16, 0.3, 'o')], f)
    flick = ac([(F_WIND, 5.0, 's'), (F_HIT + 1.0, -7.0, 'i'), (17, 2.0, 'o')], f)
    for i, n in enumerate(TAILB):
        if i >= NTAIL - 6:
            fk[n] = (Matrix.Rotation(d(flick), 4, V((TDIR[i].y, -TDIR[i].x, 0)).normalized()),)
        else:
            fk[n] = (Rz(d(coil) if 3 <= i else 0.0),)
    prev = 0.0
    for i, nm in enumerate(NCH):
        lag = 0.07 * i
        a = curve([(0, 0, 's'), (F_WIND, WIND[i], 's'), (F_HIT, STRIKE[i], 'i'), (F_HOLD, STRIKE[i] * 0.985, 'o'),
                   (19.0, STRIKE[i] * 0.30 + WIND[i] * 0.15, 's'), (NA, 0, 's')], f - (lag if f < F_HIT - 1 else 0))
        fk[nm] = (Ry(-d(a - prev)),)
        prev = a
    fk['jaw'] = (Ry(d(ac([(F_WIND, 16, 's'), (F_HIT, -14, 'i'), (F_HOLD, -12, 'o'), (19, 6, 's')], f))),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
FXC = (1.0, 0.07, 0.03)          # linear: the red of the eyes and runes
FXBONE = (1.0, 0.78, 0.50)
NSPIKE, SPIKE_DX, SPIKE_T0, SPIKE_DT, SPIKE_SWEEP = 4, 0.23, F_HIT + 1.0, 1.0, 1.5

def spike(i, plane):
    """A bone spine bursting from the ground as a ribbon: the outer point runs up one flank to the apex and down
    the other while the inner point crosses the base, so the ribbon between them fills a pointed blade.
    Planes 0 and 1 are the crossed red blades, plane 2 a narrower bone-coloured core."""
    x = HIT.x + 0.22 + SPIKE_DX * i
    h, wd = 0.80 + 0.13 * i, 0.62 + 0.05 * i
    f0 = SPIKE_T0 + SPIKE_DT * i
    ax = (V((0.6, 0.8, 0)), V((0.8, -0.6, 0)), V((0.3, -0.95, 0)))[plane]
    if plane == 2:
        h, wd = h * 0.9, wd * 0.7
    side = 0.07 if i % 2 == 0 else -0.07

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / SPIKE_SWEEP))
        c = V((x, side, 0.02))
        apex = c + V((0.10 * h, 0, h))
        outer = c.lerp(apex, 1 - abs(2 * u - 1)) + ax * (u - 0.5) * wd * 0.3
        return c + ax * (u - 0.5) * wd, outer
    tr = dict(seg=seg, window=(f0, f0 + SPIKE_SWEEP), reach=1.0, fade=7.0, sparks=0.14 if plane < 2 else 0, spark_size=1.4)
    if plane == 2:
        tr.update(color=FXBONE, fade=9.0)
    return tr

def crack(f):
    """The glowing line that runs along the ground ahead of the spines."""
    u = max(0.0, min(1.0, (f - (F_HIT + 1.0)) / (SPIKE_DT * NSPIKE)))
    x = HIT.x + (0.25 + SPIKE_DX * NSPIKE) * u
    return V((x, -0.09, 0.015)), V((x, 0.09, 0.015))

FX = dict(clip='Attack', color=FXC,
          trails=[dict(bone='head', window=(F_WIND + 1.0, F_HIT + 1.3), reach=0.7),
                  dict(seg=crack, window=(F_HIT + 1.0, F_HIT + 1.0 + SPIKE_DT * NSPIKE), reach=1.0, fade=6.0, sparks=0.05)]
          + [spike(i, p) for i in range(NSPIKE) for p in (0, 1, 2)])

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels: the stock one would also bloom the pale bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.6)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48
TPITCH = [degrees(asin(max(-1.0, min(1.0, t.z)))) for t in TDIR]                   # rest pitch of every tail bone
TAXIS = [V((t.y, -t.x, 0)).normalized() for t in TDIR]                             # turning about it lifts the bone

def neck_fk(fk, angles):
    """Keys the neck and head from the pitch of every bone against its rest direction (degrees, up and back)."""
    prev = 0.0
    for nm, a in zip(NCH, angles):
        fk[nm] = (Ry(-radians(a - prev)),)
        prev = a

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the reared neck sways slowly from side to
    side, the head tilts, the jaw works once and the tail blade stirs."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Rz(0.0), (0, 0, 0))}
    for i, n in enumerate(TAILB):
        fk[n] = (Matrix.Rotation(d(1.6) * osc(w, 0.5 * (i - NTAIL + 6)), 4, TAXIS[i]),) if i >= NTAIL - 6 else (Rz(d(0.25) * sin(w)),)
    neck_fk(fk, [1.2 * osc(w, 0.35 * i) for i in range(len(NCH))])
    for i, nm in enumerate(NECK):
        fk[nm] = (Rx(d(1.3) * osc(w, 0.4 * i + 0.4)) @ fk[nm][0],)
    fk['head'] = (Rz(d(4.0) * sin(w)) @ Rx(d(2.0) * osc(w, 1.2)) @ fk['head'][0],)
    fk['jaw'] = (Ry(d(7.0) * curve([(14, 0, 's'), (22, 1, 's'), (26, 1, 's'), (34, 0, 's')], f)),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the coil lies SINK lower in a bed of loose earth, so that only
# the ridge of its back with the spines shows in arcs; the lifted tail blade is laid flat into the earth and the
# reared neck leans forward and lower, as in the artwork.
SINK = 0.24
MODE_N = [-14, -24, -8, 22, 30, 8, -14, -4]
TFLAT = 9                                 # the last tail bones, which the mode lays flat
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 26
CLOD_FROM = [MOUND_C + V((0.6 * cos(a), 0.5 * sin(a), 0.10)) for a in (0.6, 2.7, 4.6)]

def burrowed(u, writhe=0.0, w=0.0, lift=0.0, neck=None, sway=0.0, jaw=0.0, stir=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). writhe (degrees) runs a wave of
    phase w down the coil; lift raises the hub; neck adds pitches (degrees, as in `neck_fk`) to the mode's own;
    sway (degrees) swings the neck sideways, jaw opens the jaws, stir (degrees) lifts the tail blade."""
    d = radians
    fk = {'body': (Rz(0.0), (0, 0, lift - SINK * u))}
    for i, n in enumerate(TAILB):
        r = Rz(d(writhe * sin(w - 0.6 * i)))
        if i >= NTAIL - TFLAT:
            down = TPITCH[i] - TPITCH[i - 1] + 2.5          # undoes the rest lift of the blade and tucks it under
            r = Matrix.Rotation(d(stir * (i - NTAIL + TFLAT) / TFLAT - down * min(1.0, 2.2 * u)), 4, TAXIS[i]) @ r   # flat before it sinks
        fk[n] = (r,)
    neck_fk(fk, [MODE_N[i] * u + (neck[i] if neck else 0.0) for i in range(len(NCH))])
    fk[NECK[0]] = (Rz(d(sway)) @ fk[NECK[0]][0],)
    fk[NECK[3]] = (Rz(-d(sway) * 0.6) @ fk[NECK[3]][0],)
    fk['jaw'] = (Ry(d(jaw)),)
    return fk, planted, {}

def earth(fk, scales, grow, height=None):
    """Keys the bed: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def burrowed_enter(f):
    """From the rest pose: the wyrm rears, then writhes its coil down into the ground, the neck swaying and
    sinking forward, while the bed of earth spreads and three clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (24, 1, 's'), (32, 0, 's')], f)
    rear = curve([(0, 0, 's'), (5, 1, 's'), (15, 0, 's')], f)
    fk, foot, scales = burrowed(u, 3.2 * churn, 2 * pi * f / 8, lift=0.04 * rear, neck=[4.0 * rear] * len(NCH),
                                sway=5.0 * churn * sin(2 * pi * f / 10), jaw=10.0 * rear,
                                stir=curve([(0, 0, 's'), (5, 14, 's'), (12, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 5.0 * i, 9, CLOD_FROM[i], apex=0.6 + 0.1 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the coil heaves slowly in the earth, the neck sways and the jaw works."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.012 * sin(w), neck=[1.2 * osc(w, 0.35 * i) for i in range(len(NCH))],
                                sway=2.5 * sin(w), jaw=5.0 * (0.5 - 0.5 * cos(2 * w)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

BA_HIT = 9.0
BSTRIKE = [a * 0.30 for a in STRIKE]

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """Ossuary Spines from the bed: the neck rears back with the jaws wide (frames 0-6), snaps forward and down
    at frame 9 while the coil jolts, the earth heaves and two clods jump, and returns to the burrowed pose. The
    spines that burst from the ground ahead are the strike effect."""
    k = bc([(6, -1, 's'), (BA_HIT, 1, 'i'), (13, 0.95, 'o'), (20, 0.2, 's')], f)
    neck = [(-k * WIND[i] * 0.8 if k < 0 else k * BSTRIKE[i]) for i in range(len(NCH))]
    fk, foot, scales = burrowed(1.0, bc([(6, 1.0, 's'), (BA_HIT + 0.5, -1.6, 'i'), (15, 0.5, 'o')], f), 0.0,
                                lift=bc([(6, -0.03, 's'), (BA_HIT, 0.07, 'i'), (13, 0.04, 'o')], f), neck=neck,
                                jaw=bc([(6, 16, 's'), (BA_HIT, -10, 'i'), (13, -8, 'o'), (18, 5, 's')], f))
    earth(fk, scales, 1.0 + bc([(BA_HIT, 0.04, 'i'), (13, 0.02, 'o')], f), 1.0 + bc([(5, -0.06, 's'), (BA_HIT, 0.30, 'i'), (14, 0.08, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BA_HIT - 0.5 + 1.5 * i if i < 2 else -99, 8, CLOD_FROM[i], apex=0.40)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the bed heaves and bursts, the wyrm writhes its coil up out of it and rears,
    the soil spreads flat and vanishes, and the neck settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (17, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    rear = curve([(6, 0, 's'), (15, 1, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, 3.2 * churn, 2 * pi * f / 8,
                                lift=curve([(0, 0, 's'), (3, 0.04, 's'), (16, 0.05, 's'), (24, -0.01, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                neck=[5.0 * rear] * len(NCH), sway=5.0 * churn * sin(2 * pi * f / 8), jaw=12.0 * rear,
                                stir=curve([(16, 0, 's'), (22, 12, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (16, 1.15, 's')], f)
    earth(fk, scales, g if f < 17 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (16, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2.0 * i, 9, CLOD_FROM[i], apex=0.7 - 0.1 * (i % 2))
    return fk, foot, scales

BHIT = snout([MODE_N[i] + BSTRIKE[i] for i in range(len(NCH))]) - V((0, 0, SINK))
print('UNIT burrowed strike snout', [round(x, 2) for x in BHIT], flush=True)

def bspike(i, plane, x0, t0):
    """`spike` for the burrowed attack: the same blade, starting at x0 on frame t0."""
    x = x0 + SPIKE_DX * i
    h, wd = 0.80 + 0.13 * i, 0.62 + 0.05 * i
    f0 = t0 + SPIKE_DT * i
    ax = (V((0.6, 0.8, 0)), V((0.8, -0.6, 0)), V((0.3, -0.95, 0)))[plane]
    if plane == 2:
        h, wd = h * 0.9, wd * 0.7
    side = 0.07 if i % 2 == 0 else -0.07

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / SPIKE_SWEEP))
        c = V((x, side, 0.02))
        apex = c + V((0.10 * h, 0, h))
        outer = c.lerp(apex, 1 - abs(2 * u - 1)) + ax * (u - 0.5) * wd * 0.3
        return c + ax * (u - 0.5) * wd, outer
    tr = dict(seg=seg, window=(f0, f0 + SPIKE_SWEEP), reach=1.0, fade=7.0, sparks=0.14 if plane < 2 else 0, spark_size=1.4)
    if plane == 2:
        tr.update(color=FXBONE, fade=9.0)
    return tr

BX0 = max(BHIT.x + 0.25, MOUND_C.x + MOUND_R[0] + 0.15)
BFX = dict(clip='BurrowedAttack', color=FXC,
           trails=[dict(bone='head', window=(6.5, BA_HIT + 1.3), reach=0.7)]
           + [bspike(i, p, BX0, BA_HIT + 1.0) for i in range(NSPIKE) for p in (0, 1, 2)])

# ------------------------------------------------------------------ paint views
# The coiled pose has no mirror plane, so the kit's mirrored side view would paint ghost detail on the far half.
# Six plain views instead: the game camera's own, its opposite, both sides, top and front.
PVIEWS = dict(game=(unitkit.GAME_VIEW, 'a three-quarter view from the front right and from above'),
              rear=((-0.5, 0.62, 0.6), 'a three-quarter view from behind on the left and from above'),
              side=((0, -1, 0), 'an exact side view from the right, the head on the right'),
              left=((0, 1, 0), 'an exact side view from the left, the head on the left'),
              top=((0, 0, 1), 'an exact top-down view'),
              front=((1, 0, 0), 'an exact front view'))

def wyrm_views(ob, limb_bones):
    unitkit.LIMB_BONES = ()
    cs = [v.co for v in ob.data.vertices]
    unitkit.VIEWS.clear()
    for name, (back, _) in PVIEWS.items():
        back = V(back).normalized()            # from the model toward the camera
        right = (Z3.cross(back) if abs(back.z) < 0.99 else V((1, 0, 0))).normalized()
        up = back.cross(right)
        us, vs = [c.dot(right) for c in cs], [c.dot(up) for c in cs]
        W = max(max(us) - min(us), (max(vs) - min(vs)) * 16 / 9) * 1.1
        unitkit.VIEWS[name] = (right, up, (max(us) + min(us)) / 2, (max(vs) + min(vs)) / 2, W, False, False)

_kit_jobs = unitkit.write_jobs

def wyrm_jobs(unit):
    """The kit's job file knows only its own view names: let it write those, then add one job per view here."""
    VW = unitkit.VIEWS
    keep = dict(VW)
    VW.clear(); VW.update({k: keep[k] for k in ('side', 'top', 'front')})
    _kit_jobs(unit)
    VW.clear(); VW.update(keep)
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    base = json.load(open(path))['paint_side']
    jobs = {'paint_' + n: {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_%s.png' % n), base['ref'][1]],
                           'prompt': base['prompt'].replace('an exact side view', desc)} for n, (_, desc) in PVIEWS.items()}
    assert all(desc in jobs['paint_' + n]['prompt'] for n, (_, desc) in PVIEWS.items())
    json.dump(jobs, open(path, 'w'), indent=1)

# The slither pays the coil out to twice the rest pose's length: the Walk clip is framed wider and further back.
_kit_scroll, _kit_aim, _wide = unitkit.scroll_ground, unitkit.aim, [False]

def wyrm_scroll(clip):
    _wide[0] = bool(clip['travel'])
    _kit_scroll(clip)

def wyrm_aim(cam, direction, target, scale):
    if _wide[0]:
        target, scale = V(target) + V((-0.8, 0, -0.25)), scale * 1.4
    _kit_aim(cam, direction, target, scale)

unitkit.scroll_ground = wyrm_scroll
unitkit.aim = wyrm_aim
unitkit.set_views = wyrm_views
unitkit.write_jobs = wyrm_jobs

def at_rest(pose, moved=(), stretched=()):
    """Wraps a clip so that it also keys, at rest, the offsets and stretches that only other clips use: no clip
    then inherits what another one left."""
    def wrapped(f):
        fk, foot, sc = pose(f)
        fk, sc = dict(fk), dict(sc)
        for n in moved:
            v = fk.get(n, (Matrix.Identity(4),))
            if len(v) < 2:
                fk[n] = (v[0], (0, 0, 0))
        for n in stretched:
            sc.setdefault(n, 1.0)
        return fk, foot, sc
    return wrapped

UNIT = dict(
    slug='grave_burrower',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grave_burrower_idle.png',
    describe='one thick heavy bone wyrm, coiled on the ground with its front reared up in an S-curve: dark segmented bone plates and black scales with big bone spines along its back and flanks, a pale bone belly with rib claws, a big horned dragon skull with glowing red eyes and open fanged jaws, and a bladed tail tip',
    paint_style='black iron-like overlapping back plates with rivets and glowing red runes and cracks, black scales on the flanks, pale ivory bone ribs and belly plates with brown shading, bone-coloured spines, dark curved horns, a pale skull head, glowing red eyes, dark red leather straps.',
    build=build,
    materials=MATS,
    legs=[],
    frame=((-0.1, 0.25, 1.15), 3.4),
    clips={'Walk': dict(frames=NW, pose=hidden(walk), loop=True, travel=TRAVEL),
           'Attack': dict(frames=NA, pose=hidden(at_rest(attack, ('body',)))),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[FX, BFX],
)
if __name__ == '__main__':
    run(UNIT, __file__)
