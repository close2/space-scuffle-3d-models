"""Thorn Viper, the "Spine-Spitter Cobra" (sylvan_swarm): a thick hooded serpent with two small clawed arms.
Run: ../kit/unit.sh thorn_viper stills clip=Walk

The rest pose is the game picture's pose: the lower body lies in a ring on the ground at the animal's right (three
quarters of a turn, the tail leaving it past the front of the trunk and lifting its tip) and the front third rears
out of it in an S-curve in the XZ plane, the big head carried high and pointing forward under a spread, spined
hood. One bone chain follows the 3D centreline (tail bones from the hub back, a hub 'body', neck bones up to the
head); every body ring is one row of scales, skinned smoothly to its bone and the neighbours.
The pose is not left-right symmetric, so the paint views are overridden below (no mirrored side view)."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
import random
from math import hypot

# ------------------------------------------------------------------ colours and materials
SC_G = L(0.19, 0.41, 0.19); SC_D = L(0.07, 0.20, 0.12); SC_L = L(0.38, 0.58, 0.26)
PLATE = L(0.47, 0.31, 0.19); PLATE_L = L(0.63, 0.47, 0.31); PLATE_D = L(0.27, 0.16, 0.10)
VENT = L(0.58, 0.39, 0.23); VENT_L = L(0.70, 0.52, 0.33); VENT_D = L(0.34, 0.21, 0.12)
BONE = L(0.92, 0.86, 0.64); BONE_D = L(0.62, 0.50, 0.30)
TOX = L(0.45, 1.0, 0.15)
MATS = [
    dict(name='Chitin', tex='carapace', normal=2.0, rough=0.36, coat=0.6, tile=0.55),
    dict(name='Eye', tex='eye', normal=0.9, rough=0.15, coat=1.0, emit=0.45, tile=0.3),
    dict(name='Glow', emit=0.7, rough=0.3),          # vertex colour, so the pustules take paint too
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Belly', tex='belly', normal=1.2, rough=0.6, coat=0.1),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
] + EARTH_MATS
EARTH = (6, 7, 8)

# ------------------------------------------------------------------ centreline
Z3 = V((0, 0, 1))
DS = 0.01
RHO0, GROW, SPIRAL, TAILLEN = 0.62, 0.10, radians(270), 2.0

def _spiral_len():
    d = turned = 0.0
    while turned < SPIRAL:
        turned += DS / (RHO0 + GROW * turned / (2 * pi)); d += DS
    return d

D1 = _spiral_len()
DT = D1 + TAILLEN                    # arc length of the body behind the hub
RKEYS = [(0, 0.34), (1.2, 0.33), (2.4, 0.30), (D1, 0.245), (D1 + 0.6, 0.185), (D1 + 1.2, 0.11), (DT, 0.03)]

def lerpk(keys, x):
    for (x0, v0), (x1, v1) in zip(keys, keys[1:]):
        if x <= x1:
            return v0 + (v1 - v0) * max(0.0, (x - x0) / (x1 - x0))
    return keys[-1][1]

def _tail_path():
    """The body behind the hub, walked backward from the hub: a ring on the ground at the animal's right, then
    the tail, which passes the front of the trunk, swings forward and lifts its tip."""
    pts, rad = [], []
    a, turned, x, y, lift, d = pi, 0.0, 0.0, 0.0, 0.0, 0.0
    while d <= DT + 1e-6:
        r = lerpk(RKEYS, d)
        pts.append(V((x, y, 0.9 * r + lift))); rad.append(r)
        u = (d - D1) / TAILLEN
        kap = 1 / (RHO0 + GROW * turned / (2 * pi)) if d < D1 else -0.95 * ss(0.15, 0.55, u)
        p = radians(62) * ss(0.5, 1.0, u) if d >= D1 else 0.0
        a += kap * DS
        if d < D1:
            turned += kap * DS
        x += cos(a) * cos(p) * DS; y += sin(a) * cos(p) * DS; lift += sin(p) * DS
        d += DS
    return pts, rad

# the reared front, in the XZ plane: (x, z, radius) from the hub to the base of the skull
TRUNK = [(0.0, 0.306, 0.34), (0.38, 0.52, 0.38), (0.64, 0.95, 0.41), (0.66, 1.42, 0.41), (0.56, 1.85, 0.38),
         (0.48, 2.20, 0.34), (0.54, 2.50, 0.30), (0.76, 2.72, 0.275)]
SUB = 40
_tp, _tr = _tail_path()
_lead = [(-0.3, 0.306, 0.34)] + TRUNK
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

NTAIL = 24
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

PLATE_SN = 0.72     # sin(th) above which the cross-section lies under the brown back plates

def belly_lim(s):
    """sin(th) below which the cross-section is belly: a strip on the ground, the whole front on the trunk."""
    return -0.30 + 0.38 * ss(S_HUB + 0.1, S_HUB + 0.8, s)

def surf(s, th, lift=1.0):
    """Point on the body surface at arc s, angle th (pi/2 = back, 0 = left flank, pi = right flank), and its
    outward normal."""
    r = crad(s)
    d, sd = cdors(s), cside(s)
    n = (sd * cos(th) / r + d * sin(th) / (r * 0.9)).normalized()
    return cpos(s) + (sd * cos(th) * r + d * sin(th) * r * 0.9) * lift, n

def mth(th, sg):
    return th if sg > 0 else pi - th

def scaled(b, fn, k, parts):
    """Runs parts() with every vertex mapped through fn (a similarity of scale k) and rescales the atlas charts,
    which the Builder measured before the mapping."""
    vert0, c0_ = b.vert, len(b.charts)
    b.vert = lambda co, color, bone_, t: vert0(fn(co), color, bone_, t)
    try:
        parts()
    finally:
        b.vert = vert0
    for c in b.charts[c0_:]:
        c[0] *= k; c[1] *= k
        for f in c[2]:
            for lp in f.loops:
                lp[b.auv].uv = lp[b.auv].uv * k

# ------------------------------------------------------------------ parts
def build_bones():
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', cpos(SC[0]), cpos(SC[1]), 'root')
    for i in range(1, NTAIL + 1):
        bone('t%d' % i, cpos(S_HUB - (i - 1) * LT), cpos(S_HUB - i * LT), 't%d' % (i - 1) if i > 1 else 'body')
    for i, n in enumerate(NECK):
        bone(n, cpos(SC[1 + i]), cpos(SC[2 + i]), NECK[i - 1] if i else 'body')

HOOD_S0 = SC[2] + 0.15        # where the hood begins on the back of the trunk
KSC = 5                       # scales per half turn of a body ring

def build_body(b):
    b.side = 1
    rings = []
    for n, a, e_ in CHAIN:
        m = max(1, round((e_ - a) / 0.21))
        rings += [(n, a + (e_ - a) * i / m, a + (e_ - a) * (i + 1) / m) for i in range(m)]
    for i, (n, a, e_) in enumerate(rings):
        s0, s1 = max(a - 0.03, 0.0), min(e_ + 0.07, STOT)
        ts = [s0 + (s1 - s0) * j / 6 for j in range(7)]
        # every ring is one row of scales: wider at its rear lip, tucked under the lip of the row in front
        rad = [(crad(s) * (1.09 - 0.14 * j / 6), crad(s) * 0.9 * (1.09 - 0.14 * j / 6)) for j, s in enumerate(ts)]
        sm = (a + e_) / 2
        lim = belly_lim(sm)
        ph = (i % 2) * pi / 2

        def flank(th, lim=lim):
            sn = sin(th)
            return ss(lim, lim + 0.14, sn) * ss(PLATE_SN + 0.1, PLATE_SN - 0.08, sn)

        def col(t, th, co, lim=lim, ph=ph, flank=flank):
            sn = sin(th)
            sc_ = abs(sin(KSC * th + ph))                       # 1 on the middle of a scale, 0 between two
            g = mix(SC_D, SC_G, (0.2 + 0.8 * ss(0.85, 0.1, t)) * (0.35 + 0.65 * sc_))
            g = mix(g, SC_L, 0.45 * ss(0.3, 0.0, t) * sc_)
            c = mix(g, mix(PLATE_D, PLATE, ss(0.9, 0.1, t)), ss(PLATE_SN - 0.08, PLATE_SN + 0.06, sn))
            v = mix(VENT_D, VENT, 0.15 + 0.85 * ss(0.9, 0.2, t))
            v = mix(v, VENT_L, 0.6 * ss(0.3, 0.0, t) * ss(-0.3, -0.9, sn))
            return mix(v, c, ss(lim - 0.05, lim + 0.05, sn))
        b.tube([cpos(s) for s in ts], rad, lambda t, co, s0=s0, s1=s1: wchain(s0 + (s1 - s0) * t), col,
               n=40, e=2.15, up=cdors(sm), capk=0.25,
               mod=lambda t, th, ph=ph, flank=flank: 1 + 0.12 * flank(th) * (1 - t) ** 1.5 * (abs(sin(KSC * th + ph)) - 0.35),
               mat=lambda t, th, lim=lim: BELLYM if sin(th) < lim else CHITIN)
        # a big pointed plate on the back of every ring, its rear tip raised over the plate behind
        r = crad(sm)
        if r > 0.05 and sm < HOOD_S0 + 0.25:
            p, nrm = surf(sm, pi / 2, 1.0)
            tg = ctan(sm)
            ln = (e_ - a) * 0.95
            b.blob(p + nrm * 0.02 - tg * 0.03, -tg * ln * 1.3 + nrm * 0.05, r * 0.98, 0.03 + r * 0.05, n,
                   lambda t, th, co: mix(mix(PLATE_D, PLATE, 0.3 + 0.7 * t), PLATE_L, 0.8 * ss(0.6, 0.97, abs(cos(th))) + 0.3 * t),
                   up=nrm, e=3.0, k=8, n=14)
            if i % 3 == 0 and r > 0.12 and sm < S_HUB + 0.4:
                # a thorn on every other plate
                dr = (nrm - tg * 0.75).normalized()
                tl = 0.10 + r * 0.62
                q = p + nrm * 0.03 - tg * ln * 0.35
                b.spine(q - dr * 0.03, q + dr * tl, 0.022 + r * 0.14, n, c0=BONE_D, c1=BONE, mid=q + dr * tl * 0.5 + nrm * tl * 0.10)
    # tail tip
    b.spine(cpos(0.05), cpos(0) - ctan(0.0) * 0.16, 0.03, 't%d' % NTAIL, c0=SC_D, c1=SC_G)
    # toxic pustules: on both flanks of the ring, on the front of the trunk
    for d_, th, r, sg in ((0.45, 0.45, 0.045, 1), (0.95, 0.25, 0.034, 1), (1.45, 0.5, 0.05, 1), (2.0, 0.3, 0.04, 1),
                          (2.5, 0.5, 0.05, 1), (3.0, 0.3, 0.036, 1), (3.6, 0.45, 0.04, 1), (4.2, 0.4, 0.03, 1),
                          (0.7, 0.4, 0.04, -1), (1.7, 0.4, 0.045, -1), (2.7, 0.35, 0.04, -1), (3.4, 0.45, 0.04, -1),
                          (4.0, 0.4, 0.03, -1)):
        p, nrm = surf(S_HUB - d_, mth(th, sg))
        b.spot(p, nrm, r, sbone(S_HUB - d_), color=TOX)
    for sa, th, r, sg in ((SC[1] + 0.25, -0.35, 0.045, 1), (SC[2] + 0.1, -0.75, 0.036, -1), (SC[2] + 0.3, -0.2, 0.04, -1),
                          (SC[3] + 0.05, -1.0, 0.034, 1), (SC[4], -0.7, 0.04, -1), (SC[4] + 0.2, -0.6, 0.036, 1)):
        p, nrm = surf(sa, mth(th, sg))
        b.spot(p, nrm, r, sbone(sa), color=TOX)

HOOD_SV = V((-0.62, 0.79, 0))                   # the left half spreads this way: sideways and swept back
HOOD_UP = V((0.79, 0.62, 0))                    # its front (inner) face
HOOD_W = 1.15                                   # largest half width
_TOP = cpos(STOT)
# (arc on the trunk, distance behind the centreline in body radii, half width) and the peak of the cowl over the head
HOOD_K = [(HOOD_S0, 0.50, 0.08), (SC[3], 0.52, 0.50), (SC[4], 0.56, 0.92), (SC[5], 0.60, HOOD_W),
          (SC[6], 0.62, 1.06), (STOT, 0.72, 0.84)]
HOOD_PEAK = [(_TOP + V((-0.04, 0, 0.38)), 0.50), (_TOP + V((0.19, 0, 0.58)), 0.16)]
HOOD_ARC = [(i / 7, k[0]) for i, k in enumerate(HOOD_K)] + [(1.0, STOT)]

def hood_path():
    return [(cpos(s) + cdors(s) * crad(s) * o, w) for s, o, w in HOOD_K] + HOOD_PEAK

def build_hood(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    hb = 'hood' + sfx
    c = cpos(SC[5]) + cdors(SC[5]) * 0.15
    bone(hb, c, c + HOOD_SV * 0.6, 'n4', s)
    hp = hood_path()
    P = cr([p for p, w in hp], 25)
    W = [v[0] for v in cr([(w, 0) for p, w in hp], 25)]

    def hw(t, co):
        """The middle of the hood follows the neck, its rim the hood bone."""
        f = ss(0.05, 0.62, co.y / HOOD_W)
        return [(hb, f)] + [(n, x * (1 - f)) for n, x in wchain(lerpk(HOOD_ARC, t))]

    def col(t, th, co):
        ribs = sin(t * pi * 11) ** 2
        front = mix(mix(VENT, VENT_L, 0.35), VENT_D, 0.6 * ribs)
        back = mix(mix(SC_D, SC_G, 0.6), PLATE, 0.6 * ss(0.5, 0.95, ribs) * ss(-0.3, -0.9, sin(th)))
        c_ = mix(back, front, ss(-0.15, 0.25, sin(th)))
        return mix(c_, mix(SC_G, SC_D, 0.3), ss(0.80, 0.93, cos(th)))
    b.tube([p + HOOD_SV * w * 0.55 for p, w in zip(P, W)], [(w * 0.6, 0.05 + 0.035 * w) for w in W], hw, col, up=HOOD_UP, n=20, e=2.6,
           bend=0.22, capk=1.0, mod=lambda t, th: 1 + 0.04 * ss(0.0, 0.6, sin(th)) * sin(t * pi * 11) ** 2 * (cos(th) < 0.8),
           mat=lambda t, th: BELLYM if 0.1 < sin(th) and cos(th) < 0.8 else CHITIN)
    # thick scaled rim with the big spines
    edge = [p + HOOD_SV * w * 1.12 + HOOD_UP * 0.13 * w for p, w in zip(P, W)]
    b.tube(edge[2:], [0.05 + 0.05 * sin(pi * i / 22) for i in range(23)], hb,
           lambda t, th, co: mix(SC_D, mix(SC_G, SC_L, 0.3), 0.4 + 0.6 * sin(t * pi * 14) ** 2), n=10, capk=1.0,
           mod=lambda t, th: 1 + 0.14 * sin(t * pi * 14) ** 2)
    out = (HOOD_SV + V((-0.45, 0, 0))).normalized()
    for i, ln in ((4, 0.20), (7, 0.27), (10, 0.34), (13, 0.42), (16, 0.48), (19, 0.44), (21, 0.42), (23, 0.36)):
        tg = (edge[min(i + 1, 24)] - edge[i - 1]).normalized()
        dr = (out + tg * (0.15 + 0.03 * (i - 5)) + V((0, 0, -0.1))).normalized()
        if i >= 21:
            dr = (V((-0.55, 0.42, 0.72)) if i == 21 else V((-0.40, 0.16, 0.90))).normalized()
        b.spine(edge[i] - dr * 0.03, edge[i] + dr * ln, 0.04 + ln * 0.12, hb, c0=BONE_D, c1=BONE,
                mid=edge[i] + dr * ln * 0.5 + tg * ln * 0.10)
    # brown plates down the outside of the cowl, pustules on the inner face
    for i in (15, 18, 21):
        p = P[i] + HOOD_SV * W[i] * 0.30 - HOOD_UP * (0.05 + 0.035 * W[i])
        tg = (P[i + 1] - P[i - 1]).normalized()
        b.blob(p, -tg * 0.20, 0.17, 0.045, hw, rim(PLATE, PLATE_L, 0.5), up=-HOOD_UP, e=3.0, k=7)
    for i, f, r in ((8, 0.8, 0.045), (12, 1.15, 0.055), (15, 0.75, 0.04), (17, 1.25, 0.034), (11, 0.45, 0.036)):
        p = P[i] + HOOD_SV * W[i] * f * 0.6 + HOOD_UP * (0.055 + 0.035 * W[i] + 0.132 * W[i] * (f * 0.6 - 0.55) ** 2 / 0.36)
        b.spot(p, HOOD_UP, r, hb if f > 1 else hw, color=TOX)
    b.side = 1

# The head is authored in the coordinates below and scaled by HSC about HPIV onto the end of the neck (hx).
HB_, SN = V((0.15, 0, 1.80)), V((0.79, 0, 1.47))      # back of the skull, tip of the snout
HD = (SN - HB_).normalized()
HF = V((-HD.z, 0, HD.x))                               # up, seen from the head
JH, JC = V((0.35, 0, 1.565)), V((0.725, 0, 1.365))     # jaw hinge, chin
MOUTH = V((0.70, 0, 1.44))
HPIV, HSC = V((0.26, 0, 1.74)), 1.6

def hx(p):
    """Head coordinates (as modelled) to the model: scaled about the neck top."""
    p = V(p)
    return cpos(STOT) + (p - HPIV) * HSC

def build_head(b):
    b.side = 1
    bone('head', cpos(STOT), hx(SN), NECK[-1])
    bone('jaw', hx(JH), hx(JC), 'head')
    scaled(b, hx, HSC, lambda: build_head_parts(b))
    b.side = 1

def build_head_parts(b):

    def hcol(t, th, co):
        c_ = mix(SC_G, SC_L, 0.5 * ss(0.2, 0.9, sin(th)))
        c_ = mix(c_, SC_D, ss(-0.1, -0.7, sin(th)) * 0.7)
        return mix(c_, mix(SC_G, BONE_D, 0.35), ss(0.85, 1.0, t))
    b.tube([HB_, HB_.lerp(SN, .25), HB_.lerp(SN, .5) + HF * 0.01, HB_.lerp(SN, .78), SN],
           [(0.15, 0.135), (0.215, 0.175), (0.18, 0.135), (0.125, 0.092), (0.08, 0.056)], 'head', hcol,
           up=HF, k=16, n=20, e=2.5, capk=0.5)
    # brown plates down the middle of the skull and a smaller row beside them
    RB = [(0, (0.15, 0.135)), (0.25, (0.215, 0.175)), (0.5, (0.18, 0.14)), (0.78, (0.125, 0.092)), (1, (0.08, 0.056))]
    for t, a, ln in ((0.08, 0.12, 0.11), (0.30, 0.125, 0.11), (0.52, 0.095, 0.095), (0.72, 0.065, 0.075)):
        rb = keyed(RB, t)[1]
        b.blob(HB_.lerp(SN, t) + HF * (rb * 0.97), HD * ln + HF * 0.012, a, 0.034, 'head', rim(PLATE, PLATE_L, 0.5), up=HF, e=3.0, k=7)
    # lower jaw, a little open
    jd = (JC - JH).normalized()
    b.tube([JH - jd * 0.12, JH.lerp(JC, .4), JH.lerp(JC, .8), JC], [(0.155, 0.06), (0.155, 0.055), (0.105, 0.045), (0.065, 0.035)],
           'jaw', lambda t, th, co: mix(mix(BONE_D, VENT, 0.5), mix(SC_G, SC_D, 0.4), ss(-0.2, 0.5, sin(th)) * 0.6 + 0.2 * (1 - t)),
           up=V((-jd.z, 0, jd.x)), k=10, n=16, e=2.6, capk=0.6, mat=lambda t, th: BELLYM if sin(th) < 0.2 else CHITIN)
    b.spine(JC + V((-0.04, 0, -0.02)), JC + V((0.0, 0, -0.13)), 0.03, 'jaw', c0=BONE_D, c1=BONE)
    for s in (1, -1):
        b.side = s
        for t, y, a in ((0.20, 0.11, 0.075), (0.42, 0.10, 0.065)):
            rb = keyed(RB, t)
            b.blob(HB_.lerp(SN, t) + HF * (rb[1] * 0.88) + V((0, y, 0)), HD * 0.085, a, 0.03, 'head', rim(PLATE, PLATE_L, 0.5),
                   up=HF + V((0, 0.5, 0)), e=3.0, k=7)
        # eye under a heavy brow
        ec = HB_.lerp(SN, 0.50) + HF * 0.055 + V((0, 0.148, 0))
        b.blob(ec, HD * 0.065 + HF * 0.012, 0.038, 0.044, 'head',
               lambda t, th, co: mix(L(1.0, 0.72, 0.10), L(0.95, 0.30, 0.03), ss(0.3, 1.0, abs(2 * t - 1))),
               up=HF, n=12, k=8, mat=EYE)
        b.blob(ec + HF * 0.048 - HD * 0.02 - V((0, 0.012, 0)), HD * 0.13 - HF * 0.03, 0.055, 0.035, 'head', SC_D, up=HF, e=2.6, k=7)
        b.spine(ec + HF * 0.05 - HD * 0.10, ec + HF * 0.15 - HD * 0.26 + V((0, 0.07, 0)), 0.034, 'head', c0=BONE_D, c1=BONE)
        # spikes at the back of the skull, pointing out from under the cowl
        hb = HB_.lerp(SN, 0.2) + HF * 0.03 + V((0, 0.17, 0))
        b.spine(hb, hb + V((-0.20, 0.24, 0.08)), 0.045, 'head', c0=BONE_D, c1=BONE)
        hb = HB_.lerp(SN, 0.30) + HF * 0.11 + V((0, 0.10, 0))
        b.spine(hb, hb + V((-0.10, 0.07, 0.17)), 0.036, 'head', c0=BONE_D, c1=BONE)
        # cheek spikes, nostril bump, glowing dots behind the eye
        for t, ln in ((0.30, 0.17), (0.42, 0.12)):
            cb = HB_.lerp(SN, t) - HF * 0.07 + V((0, 0.17, 0))
            b.spine(cb, cb + V((-0.06, ln * 0.9, -ln * 0.5)), 0.028, 'head', c0=BONE_D, c1=BONE)
        b.blob(HB_.lerp(SN, 0.93) + HF * 0.04 + V((0, 0.035, 0)), HD * 0.03, 0.02, 0.018, 'head', SC_D, up=HF, k=6, n=8)
        for t, r in ((0.30, 0.017), (0.37, 0.012)):
            b.spot(HB_.lerp(SN, t) + HF * 0.07 + V((0, 0.178, 0)), V((0, 1, 0.5)), r, 'head', color=TOX)
        # fangs and teeth from the upper lip, small teeth on the jaw
        for t, y, ln, r in ((0.90, 0.055, 0.15, 0.025), (0.78, 0.095, 0.075, 0.015), (0.67, 0.12, 0.06, 0.014), (0.56, 0.135, 0.05, 0.013)):
            tb = HB_.lerp(SN, t) - HF * 0.045 + V((0, y, 0))
            b.spine(tb, tb - HF * ln + HD * 0.015, r, 'head', c0=BONE, c1=BONE)
        for t, y in ((0.62, 0.085), (0.82, 0.055)):
            tb = JH.lerp(JC, t) + V((0, y, 0.03))
            b.spine(tb, tb + V((0.01, 0, 0.06)), 0.012, 'jaw', c0=BONE, c1=BONE)
        cb = JH.lerp(JC, 0.55) + V((0, 0.10, -0.03))
        b.spine(cb, cb + V((-0.02, 0.04, -0.10)), 0.022, 'jaw', c0=BONE_D, c1=BONE)
    b.side = 1

# The arm is authored in the coordinates below and scaled by ARM_K about its shoulder onto the trunk (ax).
ARM = dict(SH=V((0.49, 0.21, 1.17)), EL=V((0.80, 0.43, 0.99)), WR=V((1.0, 0.38, 0.71)), TP=V((1.06, 0.35, 0.53)))
ARM_K, ARM_S = 1.2, SC[3] + 0.20
ARM_SH = surf(ARM_S, -0.12, 0.9)[0]
ARM_BONE = sbone(ARM_S)

def ax(p):
    return ARM_SH + (V(p) - ARM['SH']) * ARM_K

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    SH, EL, WR, TP = ARM['SH'], ARM['EL'], ARM['WR'], ARM['TP']
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(ua, ax(SH), ax(EL), ARM_BONE, s); bone(fa, ax(EL), ax(WR), ua, s); bone(ha, ax(WR), ax(TP), fa, s)
    scaled(b, ax, ARM_K, lambda: build_arm_parts(b, ua, fa, ha))
    b.side = 1

def build_arm_parts(b, ua, fa, ha):
    SH, EL, WR, TP = ARM['SH'], ARM['EL'], ARM['WR'], ARM['TP']

    def acol(t, th, co):
        return mix(mix(SC_D, SC_G, 0.3 + 0.7 * ss(-0.6, 0.6, sin(th))), SC_L, 0.25 * ss(0.5, 1.0, sin(th)))
    b.blob(SH - V((0.03, 0.03, 0)), (0.06, 0.06, 0.0), 0.135, 0.135, ARM_BONE, acol)
    b.spot(SH + V((0.04, 0.05, 0.08)), (0.3, 0.6, 0.8), 0.032, ARM_BONE, color=TOX)
    b.seg(SH, EL, [(0, (0.09, 0.095)), (0.35, (0.105, 0.115)), (1, (0.07, 0.074))], 9, ua, acol, n=12, e=2.2)
    b.blob(EL, (0.03, 0.02, 0), 0.078, 0.078, fa, mix(SC_D, SC_G, 0.4))
    b.spine(EL + V((-0.01, 0.03, 0.02)), EL + V((-0.08, 0.14, 0.07)), 0.028, ua, c0=BONE_D, c1=BONE)
    b.seg(EL, WR, [(0, (0.07, 0.074)), (0.3, (0.085, 0.092)), (1, (0.052, 0.058))], 9, fa, acol, n=12, e=2.2,
          up=(1, 0, 0.4))
    b.spine(EL.lerp(WR, 0.4) + V((0.0, 0.05, 0.0)), EL.lerp(WR, 0.4) + V((-0.03, 0.13, -0.04)), 0.02, fa, c0=BONE_D, c1=BONE)
    hd = (TP - WR).normalized()
    b.blob(WR + hd * 0.05, hd * 0.085, 0.06, 0.04, ha, mix(SC_G, SC_D, 0.3), up=(1, 0, 0.3), e=2.4)
    for dy, dx, ln in ((0.045, 0.0, 0.25), (0.0, 0.03, 0.29), (-0.045, 0.0, 0.25)):
        kb = WR + hd * 0.11 + V((dx, dy, 0))
        b.tube([kb - hd * 0.03, kb + hd * 0.06 + V((0.02, dy * 0.3, 0))], [0.024, 0.02], ha, SC_D, n=8)
        tip = kb + hd * ln + V((-0.07, dy * 0.6, 0))
        b.spine(kb + hd * 0.05 + V((0.02, dy * 0.3, 0)), tip, 0.024, ha, c0=BONE_D, c1=BONE,
                mid=kb + hd * ln * 0.6 + V((0.035, dy * 0.6, 0)))
    b.spine(WR + V((-0.02, -0.03, 0)), WR + V((-0.06, -0.09, -0.12)), 0.02, ha, c0=BONE_D, c1=BONE)   # thumb

def build(b):
    build_bones()
    build_body(b)
    build_head(b)
    for s in (1, -1):
        build_hood(b, s)
        build_arm(b, s)
    b.spot(HOOD_PEAK[0][0] + V((0.14, 0, 0.02)), (0.75, 0, 0.6), 0.07, NECK[-1], color=TOX)   # the gem on the cowl
    if BUILD_EARTH and mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
BUILD_EARTH = True
MOUND_C, MOUND_R, MOUND_H = V((0.30, -0.10, 0)), (1.25, 1.40), 0.60
CLODS = ['clod1', 'clod2', 'clod3', 'clod4']

def heap(b, name, c, rx, ry, h, mats, chunks=13, seed=1, hole=0.45):
    """A rough heap of loose earth on its own bone `name` (head 0.04 under the ground point c): a strongly lumped
    dome of radii rx (along X), ry and height h, and angular chunks of earth piled on it from `hole` (relative
    radius) outward, so the middle stays free for what stands out of the earth. About 70 + 15 per chunk vertices.
    In clips scale the bone (x, height, y)."""
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    prof = [(0.0, 1.00), (0.20, 0.88), (0.50, 0.62), (0.80, 0.36), (1.0, 0.12)]
    ph = [rng.uniform(0, 6.28) for _ in range(4)]

    def lump(t, th):
        return 1 + (0.13 * sin(3 * th + ph[0]) + 0.10 * sin(5 * th + ph[1] + 4 * t) + 0.07 * sin(8 * th + ph[2])
                    + 0.05 * sin(13 * th + ph[3] + 9 * t)) * (1 - 0.25 * t)
    b.tube([c + V((0, 0, -0.03 + (h + 0.03) * t)) for t, _ in prof], [(ry * r, rx * r) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=14, up=(1, 0, 0), mat=mats[0], mod=lump, capk=0.03)

    def height(r):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h if r < 0.5 else 0.0
    for i in range(chunks):
        a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / chunks
        r = rng.uniform(hole, 0.72) if i % 2 else rng.uniform(0.78, 1.02)
        sz = rng.uniform(0.15, 0.25) * (rx + ry) / 2 * (1.0 if i % 2 else 0.72)
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(r) + sz * rng.uniform(0.05, 0.4)))
        ax = V((cos(a + rng.uniform(0.4, 2.2)), sin(a + 1.0), rng.uniform(-0.5, 0.5))).normalized()
        b.blob(p, ax * sz * 1.2, sz, sz * rng.uniform(0.6, 0.85), name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=mats[(i * 2 + i // 3) % 3], e=3.2)

def build_burrow(b):
    """The heap of earth the viper lies in and four clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH)
        clods(b, CLODS, MOUND_C, 1.15, 0.10, EARTH[:2])

# The kit turns every tube's faces outward with recalc_face_normals, which can pick the wrong side for flat
# shells such as the hood. Every tube here is closed, so its signed volume says which way it faces.
_kit_pack = Builder.pack_atlas

def pack_checked(self):
    flipped = 0
    for c in self.charts:
        vol = 0.0
        for f in c[2]:
            vs = [v.co for v in f.verts]
            for i in range(1, len(vs) - 1):
                vol += vs[0].dot(vs[i].cross(vs[i + 1]))
        if vol < 0:
            flipped += 1
            for f in c[2]:
                f.normal_flip()
    print('UNIT tubes turned outward', flipped, 'of', len(self.charts), flush=True)
    _kit_pack(self)

Builder.pack_atlas = pack_checked

# ------------------------------------------------------------------ clips
NW, NA = 32, 24
TH, LW = 1.25, 3.2                # largest heading angle (rad) and arc length of one wave of the slither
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
    return 0.22 + 0.78 * ss(0.1, 1.4, d)

def walk(f):
    """Slither: the ring is paid out into a wide serpentine behind the reared front. The wave runs down the body
    at the speed the ground scrolls, so the bends stay on their spots of ground while the body flows through
    them. The hub and the raised trunk sway against it and the head stays pointed ahead."""
    phi = (f % NW) / NW
    w = 2 * pi * phi
    d = radians
    fk = {}
    yb = 0.6 * TH * env(0) * sin(-w)
    ym = tail_fk(fk, lambda i: TH * env((i + 0.5) * LT) * sin(2 * pi * ((i + 0.5) * LT / LW - phi)), Rz(yb))
    fk['body'] = (Rz(yb), (0, -0.35 * ym, 0))
    sw, cw = sin(w), cos(w)
    fk['n1'] = (Rz(-0.5 * yb) @ Rx(d(3.0) * cw),)
    fk['n2'] = (Rz(-0.5 * yb) @ Rx(d(2.5) * sin(w + 1.1)),)
    fk['n3'] = (Rx(d(-2.5) * sin(w + 0.7)) @ Ry(d(1.5) * sin(2 * w)),)
    fk['n4'] = (Rx(d(-2.5) * sin(w + 0.4)),)
    fk['n5'] = (Rx(d(-2.0) * sin(w + 0.1)) @ Ry(d(-1.5) * sin(2 * w - 0.5)),)
    fk['n6'] = (Rz(d(2.0) * sw),)
    fk['head'] = (Rz(d(-2.0) * sw) @ Rx(d(-2.0) * sin(w - 0.3)) @ Ry(d(2.5) * sin(2 * w - 0.9)),)
    fk['jaw'] = (Ry(d(3.0) + d(3.0) * sin(2 * w - 1.5)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['hood' + sfx] = (Rz(s * d(2.5) * sin(2 * w - 0.6)),)
        fk['uarm' + sfx] = (Ry(d(5.0) * sin(w + o + 0.4)),)
        fk['farm' + sfx] = (Ry(d(6.0) * sin(w + o - 0.4)),)
        fk['hand' + sfx] = (Ry(d(8.0) * sin(w + o - 1.2)),)
    return fk, planted, {}

FIRE = 11.0

def attack(f):
    """Needle Spines: the hood flares and the trunk rears back with the chin tucked (0-8), the head strikes forward
    with the jaws wide (8-11, the volley leaves from 10.5), then everything settles into the rest pose at 24.
    The ring tightens for the strike and the tail tip flicks."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(NA, 0, 's')], f - lag)
    fk = {'body': (Ry(d(c([(8, -3, 's'), (11, 4, 'i'), (14, 3, 'o')]))),)}
    coil = c([(8, 0.9, 's'), (11.5, -0.7, 'i'), (16, 0.25, 'o')])
    flick = c([(8, 5.0, 's'), (12, -7.0, 'i'), (17, 2.0, 'o')])
    for i, n in enumerate(TAILB):
        if i >= NTAIL - 5:
            fk[n] = (Matrix.Rotation(d(flick), 4, V((TDIR[i].y, -TDIR[i].x, 0)).normalized()),)
        else:
            fk[n] = (Rz(d(-coil) if 3 <= i else 0.0),)
    # pitch per bone: positive = nose down and forward
    for n, wind, hit in (('n1', -12, 9), ('n2', -13, 10), ('n3', -10, 8), ('n4', -3, 4), ('n5', 8, -4), ('n6', 12, -6)):
        fk[n] = (Ry(d(c([(8, wind, 's'), (11, hit, 'i'), (14, hit * 0.8, 'o'), (19, -0.12 * hit, 's')]))),)
    fk['head'] = (Ry(d(c([(8, 22, 's'), (11, -10, 'i'), (14, -7, 'o'), (19, 2, 's')]))),)
    fk['jaw'] = (Ry(d(c([(7, 4, 's'), (10, 30, 'i'), (14, 22, 'o'), (19, 4, 's')]))),)
    scales = {'n2': 1 + c([(8.5, 0.0, 's'), (10.8, 0.10, 'i'), (13.5, 0.0, 'o')]),
              'n3': 1 + c([(8.5, 0.0, 's'), (10.8, 0.08, 'i'), (13.5, 0.0, 'o')])}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 0.6
        fk['hood' + sfx] = (Rz(s * d(c([(6, 10, 's'), (11, -8, 'i'), (15, 3, 'o')]))),)
        scales['hood' + sfx] = 1 + c([(6, 0.07, 's'), (9, 0.08, 's'), (11.5, 0.04, 'i'), (16, 0.02, 'o')])
        fk['uarm' + sfx] = (Ry(d(c([(8, -12, 's'), (11, -32, 'i'), (15, -14, 'o')], lag)))
                            @ Rz(s * d(c([(8, 12, 's'), (11, -8, 'i')], lag))),)
        fk['farm' + sfx] = (Ry(d(c([(8, -26, 's'), (11.5, -12, 'i'), (15, -4, 'o')], lag))),)
        fk['hand' + sfx] = (Ry(d(c([(8, -8, 's'), (12, 20, 'i'), (16, 6, 'o')], lag))),)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (0.30, 1.0, 0.10)
_shot = []

def _muzzle():
    """Mouth position at the frame the volley leaves (world space)."""
    if not _shot:
        sc = bpy.context.scene
        sc.frame_set(int(FIRE + 1), subframe=(FIRE + 1) % 1)
        arm = bpy.data.objects['thorn_viperRig']
        M = arm.matrix_world @ arm.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()
        _shot.append(M @ hx(MOUTH))
    return _shot[0]

def needle(yaw, pitch, delay, perp, w, speed=0.40):
    """One blade of a flying spine: a thin streak leaving the mouth; two crossed short-lived blades are the spine,
    a narrow long-lived one its trail."""
    dr = V((1.0, yaw, pitch)).normalized()
    side = dr.cross(Z).normalized()
    upv = side.cross(dr)

    def seg(fr):
        m = _muzzle()
        p = m + dr * (0.08 + speed * max(0.0, fr - (FIRE + 1 + delay)))
        return p + (side * perp[0] + upv * perp[1]) * w, p - (side * perp[0] + upv * perp[1]) * w
    return seg

def puff(turn0, ln, rad):
    """Burst of venom at the mouth: a segment sweeps once around the firing axis and leaves a small cone."""
    def seg(fr):
        m = _muzzle()
        u = (fr - (FIRE + 1.0)) / 1.8
        if u < 0:
            return m, m + V((0.01, 0, 0))
        ang = turn0 + 2 * pi * u
        return m, m + V((ln, cos(ang) * rad, sin(ang) * rad - 0.03))
    return seg

def trails():
    f0 = FIRE + 1
    out = [dict(seg=puff(0.0, 0.40, 0.22), window=(f0 - 0.5, f0 + 1.3), reach=1.0, sparks=0.09, fade=3.0, spark_size=1.2)]
    for yaw, pitch, delay in ((0.0, -0.16, 0.0), (0.16, -0.11, 1.0), (-0.16, -0.20, 2.0)):
        win = (f0 + delay, f0 + delay + 8.0)
        for perp in ((1, 0), (0, 1)):
            out.append(dict(seg=needle(yaw, pitch, delay, perp, 0.06), window=win, reach=1.0, sparks=0, fade=2.2))
        out.append(dict(seg=needle(yaw, pitch, delay, (0.7, 0.7), 0.022), window=win, reach=1.0, sparks=0.3, fade=6.5,
                        spark_size=0.8))
    return out

def green_bloom(path):
    """The kit's bloom, weaker and limited to green-dominant pixels: the stock one washes out the pale spines and
    the painted belly."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * ((a[:, :, 1:2] > a[:, :, 0:1] * 1.25) & (a[:, :, 1:2] > a[:, :, 2:3] * 1.5))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.4), (16, 0.45), (40, 0.35)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

# ------------------------------------------------------------------ paint views
# The coiled pose has no mirror plane, so the kit's mirrored side view would paint ghost detail on the far half.
# Six plain views instead: the game camera's own, its opposite, both sides, top and front.
PVIEWS = dict(game=(unitkit.GAME_VIEW, 'a three-quarter view from the front right and from above'),
              rear=((-0.5, 0.62, 0.6), 'a three-quarter view from behind on the left and from above'),
              side=((0, -1, 0), 'an exact side view from the right, the head on the right'),
              left=((0, 1, 0), 'an exact side view from the left, the head on the left'),
              top=((0, 0, 1), 'an exact top-down view'),
              front=((1, 0, 0), 'an exact front view'))

def viper_views(ob, limb_bones):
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

def viper_jobs(unit):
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

# The slither pays the ring out behind the trunk: the Walk clip is framed wider and further back.
_kit_scroll, _kit_aim, _wide = unitkit.scroll_ground, unitkit.aim, [False]

def viper_scroll(clip):
    _wide[0] = bool(clip['travel'])
    _kit_scroll(clip)

def viper_aim(cam, direction, target, scale):
    if _wide[0]:
        target, scale = V(target) + V((-1.1, 0.3, -0.25)), scale * 1.4
    _kit_aim(cam, direction, target, scale)

unitkit.scroll_ground = viper_scroll
unitkit.aim = viper_aim
unitkit.set_views = viper_views
unitkit.write_jobs = viper_jobs

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def tip_flick(fk, a, first=NTAIL - 6):
    """Lifts (a > 0, degrees per bone) the last tail bones about their own sideways axes."""
    for i in range(first, NTAIL):
        fk[TAILB[i]] = (Matrix.Rotation(radians(a(i - first)), 4, V((TDIR[i].y, -TDIR[i].x, 0)).normalized()),)

def idle(f):
    """Breathing loop from and to the rest pose: the reared trunk sways sideways as a slow wave, the hood opens a
    little and closes, the jaw gapes once, the arms hang and stir and the tail tip curls."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    br = d(0.7) * sin(w)
    fk = {'body': (Ry(br),), 't1': (Ry(-br),)}
    for i, n in enumerate(NECK):
        fk[n] = (Rx(d(1.1) * osc(w, 0.45 * i)) @ Ry(d(0.5) * osc(w, 0.5 * i + 0.8)),)
    fk['head'] = (Rx(d(-4.0) * osc(w, 2.2)) @ Rz(d(3.0) * osc(w, 1.2)) @ Ry(d(2.0) * osc(2 * w, 0.6)),)
    fk['jaw'] = (Ry(d(9.0) * curve([(26, 0, 's'), (32, 1, 's'), (36, 1, 's'), (43, 0, 's')], f)),)
    tip_flick(fk, lambda j: 2.6 * osc(w, 0.5 * j) + 1.2 * osc(2 * w, 0.4 * j + 1.0))
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['hood' + sfx] = (Rz(s * d(3.5) * (0.5 - 0.5 * cos(w))),)
        fk['uarm' + sfx] = (Ry(d(3.5) * osc(w, o)),)
        fk['farm' + sfx] = (Ry(d(5.0) * osc(w, o + 0.7)),)
        fk['hand' + sfx] = (Ry(d(7.0) * osc(2 * w, o + 1.3)),)
    return fk, planted, scales

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the viper has drawn itself down into the earth: the whole animal
# leans forward by LEAN, sinks by SINK and pulls back under the middle of the heap, so that the ring, the trunk and
# the arms are below the ground and only the head (chin in the earth) and, behind it, the top of the half-folded
# hood with its cowl and spines stand out of the heap, as in the artwork.
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES = 36, 30, 48
LEAN, HEAD_UP = 22.0, 12.0
B_OFF = V((-1.02, -0.10, -1.58))
HOOD_FOLD, HOOD_NARROW = 14.0, 0.22
CLOD_FROM = [MOUND_C + V((0.55 * cos(a), 0.50 * sin(a), 0.15)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, lift=0.0, pitch=0.0, yaw=0.0, head=(0.0, 0.0), hood=0.0, wrig=0.0, w=0.0, jaw=0.0, sway=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). lift raises everything; pitch and yaw
    (degrees) turn the whole animal about its hub; head = (pitch, yaw) of the head; hood opens the folded hood
    (degrees); wrig (degrees) makes the ring writhe with phase w; sway (degrees) leans the neck sideways."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Ry(d(LEAN * u + pitch)), B_OFF * u + V((0, 0, lift)))}
    for i in range(NTAIL - 1):
        fk[TAILB[i]] = (Rz(d(wrig) * sin(w - 0.9 * i)),)
    for i, n in enumerate(NECK):
        fk[n] = (Rx(d(sway) * sin(w - 0.5 * i)),)
    fk['head'] = (Rz(d(head[1])) @ Ry(d(-HEAD_UP * u + head[0])),)
    fk['jaw'] = (Ry(d(-3.0 * u + jaw)),)
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hood' + sfx] = (Rz(-s * d(HOOD_FOLD * u - hood)),)
        k = 1 - HOOD_NARROW * u * (1 - hood / HOOD_FOLD)
        scales['hood' + sfx] = (1.0, k, 1.0)
        fk['uarm' + sfx] = (Ry(d(-20.0 * u)),)
        fk['farm' + sfx] = (Ry(d(-25.0 * u)),)
        fk['hand' + sfx] = (Ry(d(-10.0 * u)),)
    return fk, planted, scales

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is relative."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the viper rears back with the hood flared, then screws itself down and back into the
    ground, writhing, while the heap rises around it and clods fly; it ends in the burrowed pose and holds."""
    u = curve([(6, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (8, 1, 's'), (24, 1, 's'), (33, 0, 's')], f)
    back = curve([(0, 0, 's'), (6, 1, 's'), (14, 0, 's')], f)
    lift = curve([(0, 0, 's'), (5, 0.05, 's'), (14, 0, 's'), (29, -0.04, 's'), (ENTER_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 6)
    fk, foot, scales = burrowed(u, lift, pitch=-6.0 * back, yaw=7.0 * churn * sh, head=(5.0 * back, -6.0 * churn * sh),
                                hood=-9.0 * back + 6.0 * churn * (0.5 + 0.5 * sh) * u,
                                wrig=3.0 * churn, w=2 * pi * f / 6, sway=2.0 * churn)
    earth(fk, scales, curve([(5, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 8 + 4.0 * i, 9, CLOD_FROM[i], apex=0.75 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the hood heaves slowly and opens a little, the head turns, the jaw stirs."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.02 * sin(w), pitch=0.8 * sin(w), head=(1.5 * osc(2 * w, 0.7), 5.0 * osc(w, 1.0)),
                                hood=4.0 * (0.5 - 0.5 * cos(2 * w)), jaw=4.0 * (0.5 - 0.5 * cos(w)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the viper pushes up and forward out of it, shaking the
    earth off with the hood spread, while the soil spreads flat and vanishes; it settles in the rest pose."""
    u = curve([(3, 1, 's'), (20, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (24, 0, 's')], f)
    over = curve([(14, 0, 's'), (21, 1, 's'), (LEAVE_FRAMES, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.08, 's'), (18, 0.05, 's'), (LEAVE_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 5)
    fk, foot, scales = burrowed(u, lift, pitch=-4.0 * over, yaw=7.0 * churn * sh, head=(4.0 * over, -6.0 * churn * sh),
                                hood=-9.0 * over + 6.0 * churn * (0.5 + 0.5 * sh) * u,
                                wrig=3.0 * churn, w=2 * pi * f / 6, sway=2.0 * churn)
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (17, 1.15, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.9 - 0.15 * (i % 2))
    return fk, foot, scales

def rest_keys(pose):
    """Wraps a default-state clip so that it also keys what only the mode clips change (the hub's place, the hood's
    width): a clip that leaves them unkeyed would show what the clip played before it left there."""
    def wrapped(f):
        fk, foot, scales = pose(f)
        fk, scales = dict(fk), dict(scales)
        if len(fk.get('body', ())) < 2:
            fk['body'] = (fk['body'][0] if 'body' in fk else Matrix.Identity(4), (0, 0, 0))
        for n in ('hood.L', 'hood.R'):
            scales.setdefault(n, 1.0)
        return fk, foot, scales
    return wrapped

UNIT = dict(
    slug='thorn_viper',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/thorn_viper_idle.png',
    describe='one thick green and brown armoured cobra, its heavy lower body coiled in a ring on the ground and its front reared upright, with a wide spread hood rimmed with big bone spines, a large plated head, two small clawed arms and a tail tip lifted beside it',
    paint_style='dark green scales on the flanks, big brown overlapping plates along the back and on the head, brown ribbed belly plates down the front, a brown ribbed inside of the hood with glowing green veins, bone-coloured spines, thorns, fangs and claws, glowing toxic green pustules and slime drips, orange eyes.',
    build=build,
    materials=MATS,
    legs=[],
    frame=((0.15, -0.3, 1.4), 3.5),
    clips={'Walk': dict(frames=NW, pose=hidden(rest_keys(walk)), loop=True, travel=TRAVEL),
           'Attack': dict(frames=NA, pose=hidden(rest_keys(attack))),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(rest_keys(idle)), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
if __name__ == '__main__':
    run(UNIT, __file__)
