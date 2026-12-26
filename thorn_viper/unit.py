"""Thorn Viper, the "Spine-Spitter Cobra" (sylvan_swarm): a hooded serpent with two small clawed arms.
Run: ../kit/unit.sh thorn_viper stills clip=Walk

The body is one chain of bones along a centreline in the XZ plane: fourteen tail bones on the ground, a hub
('body') where the trunk leaves the ground, five trunk bones up to the head. Every body segment is skinned
smoothly to its bone and the two neighbours, so the slither bends without creases."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours
SC_G = L(0.22, 0.44, 0.20); SC_D = L(0.10, 0.25, 0.14); SC_L = L(0.42, 0.62, 0.28)
PLATE = L(0.50, 0.35, 0.21); PLATE_L = L(0.66, 0.50, 0.32); PLATE_D = L(0.30, 0.19, 0.11)
VENT = L(0.56, 0.39, 0.22); VENT_D = L(0.36, 0.23, 0.13)
BONE = L(0.90, 0.84, 0.62); BONE_D = L(0.62, 0.50, 0.30)
TOX = L(0.45, 1.0, 0.15)

# ------------------------------------------------------------------ centreline
# (x, z, radius) from the tail tip to the base of the head
CTRL = [(-1.85, 0.30, 0.012), (-1.78, 0.14, 0.035), (-1.62, 0.065, 0.06), (-1.40, 0.075, 0.085),
        (-1.10, 0.115, 0.13), (-0.80, 0.155, 0.175), (-0.50, 0.19, 0.215), (-0.22, 0.215, 0.245),
        (0.12, 0.29, 0.255), (0.36, 0.56, 0.25), (0.42, 0.95, 0.235), (0.33, 1.33, 0.215),
        (0.24, 1.66, 0.195), (0.28, 1.92, 0.17)]
SUB = 40
FINE = cr([(x, 0, z) for x, z, r in CTRL], (len(CTRL) - 1) * SUB + 1)
FRAD = [v[0] for v in cr([(r, 0) for x, z, r in CTRL], len(FINE))]
ARC = [0.0]
for _a, _b in zip(FINE, FINE[1:]):
    ARC.append(ARC[-1] + (_b - _a).length)
STOT = ARC[-1]
SC = [ARC[i * SUB] for i in range(len(CTRL))]   # arc position of every control point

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
    return (cpos(s + 0.02) - cpos(s - 0.02)).normalized()

def cdors(s):
    t = ctan(s)
    return V((-t.z, 0, t.x))

NTAIL = 14
LT = SC[7] / NTAIL
NECK = ['n1', 'n2', 'n3', 'n4', 'n5']
# (bone, arc start, arc end), ascending along the body
CHAIN = [('t%d' % (NTAIL - i), i * LT, (i + 1) * LT) for i in range(NTAIL)] + [('body', SC[7], SC[8])] + \
        [(n, SC[8 + i], SC[9 + i]) for i, n in enumerate(NECK)]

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

def belly_lim(s):
    """sin(th) below which the cross-section is belly: a strip on the ground, the whole front on the trunk."""
    return -0.42 + 0.45 * ss(SC[7], SC[9], s)

def surf(s, th, lift=1.0):
    """Point on the body surface at arc s, angle th (pi/2 = back), and its outward normal."""
    r = crad(s)
    d, sd = cdors(s), V((0, 1, 0))
    n = (sd * cos(th) / r + d * sin(th) / (r * 0.9)).normalized()
    return cpos(s) + (sd * cos(th) * r + d * sin(th) * r * 0.9) * lift, n

# ------------------------------------------------------------------ parts
def build_bones():
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', cpos(SC[7]), cpos(SC[8]), 'root')
    for i in range(1, NTAIL + 1):
        bone('t%d' % i, cpos(SC[7] - (i - 1) * LT), cpos(SC[7] - i * LT), 't%d' % (i - 1) if i > 1 else 'body')
    for i, n in enumerate(NECK):
        bone(n, cpos(SC[8 + i]), cpos(SC[9 + i]), NECK[i - 1] if i else 'body')

def build_body(b):
    b.side = 1
    rings = []
    for n, a, e_ in CHAIN:
        m = max(1, round((e_ - a) / 0.17))
        rings += [(n, a + (e_ - a) * i / m, a + (e_ - a) * (i + 1) / m) for i in range(m)]
    for n, a, e_ in rings:
        s0, s1 = max(a - 0.015, 0.0), min(e_ + 0.05, STOT)
        ts = [s0 + (s1 - s0) * j / 6 for j in range(7)]
        # every segment is one ring of scales: wider at its rear lip, tucked under the lip of the one in front
        rad = [(crad(s) * (1.055 - 0.075 * j / 6), crad(s) * 0.9 * (1.055 - 0.075 * j / 6)) for j, s in enumerate(ts)]
        lim = belly_lim((a + e_) / 2)

        def col(t, th, co, lim=lim):
            sn = sin(th)
            g = mix(SC_D, SC_G, 0.35 + 0.65 * t)
            g = mix(g, SC_L, 0.35 * ss(0.2, 0.7, sn) * t)
            c = mix(g, mix(PLATE_D, PLATE, t), ss(0.62, 0.82, sn))
            v = mix(VENT_D, VENT, 0.25 + 0.75 * ss(0.0, 0.8, t))
            return mix(v, c, ss(lim - 0.08, lim + 0.08, sn))
        b.tube([cpos(s) for s in ts], rad, lambda t, co, s0=s0, s1=s1: wchain(s0 + (s1 - s0) * t), col,
               n=20, e=2.15, up=cdors((a + e_) / 2), capk=0.25,
               mat=lambda t, th, lim=lim: BELLYM if sin(th) < lim else CHITIN)
        # a pointed plate on the back of every segment (the hood covers the upper trunk)
        sm = (a + e_) / 2
        r = crad(sm)
        if r > 0.045 and sm < SC[10] + 0.1:
            p, nrm = surf(sm, pi / 2, 0.96)
            tg = ctan(sm)
            b.blob(p - tg * 0.012, -tg * (e_ - a) * 0.72, r * 0.62, 0.03 + r * 0.06, n, rim(PLATE, PLATE_L, 0.55), up=nrm, e=3.0, k=7)
    # tail tip
    b.spine(cpos(0.03), cpos(0) + V((-0.03, 0, 0.14)), 0.016, 't%d' % NTAIL, c0=SC_D, c1=SC_G)
    # toxic pustules on the flanks and the upper side
    for s in (1, -1):
        b.side = s
        for sa, th, r in ((SC[3] + 0.1, 0.9, 0.022), (SC[4] + 0.1, 0.55, 0.03), (SC[5] + 0.05, 1.0, 0.026), (SC[5] + 0.3, 0.45, 0.034),
                          (SC[6] + 0.15, 0.8, 0.03), (SC[7] + 0.1, 0.35, 0.036), (SC[8] + 0.2, 0.6, 0.03), (SC[9] + 0.2, 0.25, 0.03)):
            p, nrm = surf(sa, th)
            b.spot(p, nrm, r, sbone(sa), color=TOX)
    b.side = 1

HOOD_SV = V((0.28, 0, 0)) + V((0, 0.96, 0))     # the left half spreads this way: sideways and a little forward
HOOD_UP = V((0.96, -0.28, 0))                   # its front (inner) face

def hood_path():
    d = cdors
    return [(cpos(SC[10]) + d(SC[10]) * 0.05, 0.06), (cpos(SC[10] + 0.2) + d(SC[10] + 0.2) * 0.09, 0.29),
            (cpos(SC[11]) + d(SC[11]) * 0.14, 0.49), (cpos(SC[12]) + d(SC[12]) * 0.19, 0.62),
            (cpos(STOT) + d(STOT) * 0.22, 0.60), (V((0.0, 0, 2.17)), 0.42), (V((0.15, 0, 2.33)), 0.15)]

def build_hood(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    hb = 'hood' + sfx
    c = cpos(SC[12]) + cdors(SC[12]) * 0.11
    bone(hb, c, c + HOOD_SV * 0.5, 'n4', s)
    hp = hood_path()
    P = cr([p for p, w in hp], 25)
    W = [v[0] for v in cr([(w, 0) for p, w in hp], 25)]

    def col(t, th, co):
        ribs = sin(t * pi * 11) ** 2
        front = mix(mix(VENT, PLATE_L, 0.35), VENT_D, 0.55 * ribs)
        back = mix(mix(SC_D, SC_G, 0.6), PLATE, 0.5 * ss(0.5, 0.95, ribs) * ss(-0.3, -0.9, sin(th)))
        c_ = mix(back, front, ss(-0.15, 0.25, sin(th)))
        return mix(c_, mix(SC_G, SC_D, 0.3), ss(0.80, 0.93, cos(th)))
    b.tube([p + HOOD_SV * w * 0.55 for p, w in zip(P, W)], [(w * 0.6, 0.028 + 0.02 * w) for w in W], hb, col, up=HOOD_UP, n=20, e=2.6,
           bend=0.20, capk=1.0, mod=lambda t, th: 1 + 0.035 * ss(0.0, 0.6, sin(th)) * sin(t * pi * 11) ** 2 * (cos(th) < 0.8),
           mat=lambda t, th: BELLYM if 0.1 < sin(th) and cos(th) < 0.8 else CHITIN)
    # thick scaled rim with the big spines
    edge = [p + HOOD_SV * w * 1.12 + HOOD_UP * 0.12 * w for p, w in zip(P, W)]
    b.tube(edge[2:], [0.035 + 0.035 * sin(pi * i / 22) for i in range(23)], hb,
           lambda t, th, co: mix(SC_D, SC_G, 0.5 + 0.5 * sin(t * pi * 14) ** 2), n=8, capk=1.0,
           mod=lambda t, th: 1 + 0.12 * sin(t * pi * 14) ** 2)
    out = (HOOD_SV + V((-0.45, 0, 0))).normalized()
    for i, ln in ((5, 0.16), (8, 0.20), (11, 0.25), (14, 0.30), (17, 0.33), (20, 0.30), (22, 0.24)):
        tg = (edge[min(i + 1, 24)] - edge[i - 1]).normalized()
        dr = (out + tg * (0.15 + 0.03 * (i - 5)) + V((0, 0, -0.1))).normalized()
        if i >= 20:
            dr = (V((-0.5, 0.45, 0.75)) if i == 20 else V((-0.35, 0.2, 0.9))).normalized()
        b.spine(edge[i] - dr * 0.02, edge[i] + dr * ln, 0.03 + ln * 0.11, hb, c0=BONE_D, c1=BONE,
                mid=edge[i] + dr * ln * 0.5 + tg * ln * 0.10)
    # pustules and veins on the inner face
    for i, f, r in ((9, 0.8, 0.034), (13, 1.15, 0.042), (16, 0.75, 0.03), (18, 1.25, 0.026)):
        p = P[i] + HOOD_SV * W[i] * f * 0.6 + HOOD_UP * (0.035 + 0.12 * W[i] * (f * 0.6 - 0.55) ** 2 / 0.36)
        b.spot(p, HOOD_UP, r, hb, color=TOX)
    b.side = 1

HB_, SN = V((0.15, 0, 1.80)), V((0.84, 0, 1.52))      # back of the skull, tip of the snout
HD = (SN - HB_).normalized()
HF = V((-HD.z, 0, HD.x))                               # up, seen from the head
JH, JC = V((0.36, 0, 1.585)), V((0.78, 0, 1.45))       # jaw hinge, chin
MOUTH = V((0.74, 0, 1.50))

HPIV, HSC = V((0.26, 0, 1.74)), 1.28

def hx(p):
    """Head coordinates (as modelled) to the model: scaled about the neck top."""
    p = V(p)
    return cpos(STOT) + (p - HPIV) * HSC

def build_head(b):
    b.side = 1
    bone('head', cpos(STOT), hx(SN), 'n5')
    bone('jaw', hx(JH), hx(JC), 'head')
    orig = b.vert
    b.vert = lambda co, color, bn, t: orig(hx(co), color, bn, t)
    try:
        build_head_parts(b)
    finally:
        b.vert = orig
    b.side = 1

def build_head_parts(b):

    def hcol(t, th, co):
        c_ = mix(SC_G, SC_L, 0.5 * ss(0.2, 0.9, sin(th)))
        c_ = mix(c_, SC_D, ss(-0.1, -0.7, sin(th)) * 0.7)
        return mix(c_, mix(SC_G, BONE_D, 0.35), ss(0.85, 1.0, t))
    b.tube([HB_, HB_.lerp(SN, .25), HB_.lerp(SN, .5) + HF * 0.01, HB_.lerp(SN, .78), SN],
           [(0.14, 0.115), (0.205, 0.15), (0.175, 0.115), (0.12, 0.08), (0.075, 0.05)], 'head', hcol,
           up=HF, k=16, n=20, e=2.5, capk=0.5)
    # brown plates down the middle of the skull
    for t, a, ln in ((0.10, 0.10, 0.10), (0.32, 0.105, 0.10), (0.53, 0.08, 0.085), (0.72, 0.055, 0.07)):
        rb = keyed([(0, (0.14, 0.115)), (0.25, (0.205, 0.15)), (0.5, (0.175, 0.125)), (0.78, (0.12, 0.08)), (1, (0.075, 0.05))], t)[1]
        b.blob(HB_.lerp(SN, t) + HF * (rb * 0.97), HD * ln, a, 0.03, 'head', rim(PLATE, PLATE_L, 0.5), up=HF, e=3.0, k=7)
    # lower jaw
    jd = (JC - JH).normalized()
    b.tube([JH - jd * 0.12, JH.lerp(JC, .4), JH.lerp(JC, .8), JC], [(0.15, 0.06), (0.15, 0.055), (0.10, 0.045), (0.06, 0.035)],
           'jaw', lambda t, th, co: mix(mix(BONE_D, VENT, 0.5), mix(SC_G, SC_D, 0.4), ss(-0.2, 0.5, sin(th)) * 0.6 + 0.2 * (1 - t)),
           up=V((-jd.z, 0, jd.x)), k=10, n=16, e=2.6, capk=0.6, mat=lambda t, th: BELLYM if sin(th) < 0.2 else CHITIN)
    b.spine(JC + V((-0.04, 0, -0.02)), JC + V((0.0, 0, -0.13)), 0.03, 'jaw', c0=BONE_D, c1=BONE)
    for s in (1, -1):
        b.side = s
        # eye under a heavy brow
        ec = HB_.lerp(SN, 0.50) + HF * 0.055 + V((0, 0.145, 0))
        b.blob(ec, HD * 0.06 + HF * 0.012, 0.035, 0.04, 'head',
               lambda t, th, co: mix(L(1.0, 0.72, 0.10), L(0.95, 0.30, 0.03), ss(0.3, 1.0, abs(2 * t - 1))),
               up=HF, n=12, k=8, mat=EYE)
        b.blob(ec + HF * 0.045 - HD * 0.02 - V((0, 0.012, 0)), HD * 0.13 - HF * 0.03, 0.055, 0.035, 'head', SC_D, up=HF, e=2.6, k=7)
        b.spine(ec + HF * 0.05 - HD * 0.10, ec + HF * 0.13 - HD * 0.24 + V((0, 0.06, 0)), 0.03, 'head', c0=BONE_D, c1=BONE)
        # horns on the crown
        hb = HB_.lerp(SN, 0.14) + HF * 0.10 + V((0, 0.085, 0))
        b.spine(hb, hb + V((-0.20, 0.13, 0.36)), 0.05, 'head', c0=BONE_D, c1=BONE, mid=hb + V((-0.03, 0.06, 0.20)))
        hb = HB_.lerp(SN, 0.2) + HF * 0.03 + V((0, 0.17, 0))
        b.spine(hb, hb + V((-0.22, 0.20, 0.10)), 0.04, 'head', c0=BONE_D, c1=BONE)
        # cheek spikes, nostril bump, glowing dots behind the eye
        for t, ln in ((0.30, 0.15), (0.42, 0.11)):
            cb = HB_.lerp(SN, t) - HF * 0.07 + V((0, 0.165, 0))
            b.spine(cb, cb + V((-0.06, ln * 0.9, -ln * 0.5)), 0.026, 'head', c0=BONE_D, c1=BONE)
        b.blob(HB_.lerp(SN, 0.93) + HF * 0.04 + V((0, 0.035, 0)), HD * 0.03, 0.02, 0.018, 'head', SC_D, up=HF, k=6, n=8)
        for t, r in ((0.30, 0.016), (0.37, 0.011)):
            b.spot(HB_.lerp(SN, t) + HF * 0.07 + V((0, 0.17, 0)), V((0, 1, 0.5)), r, 'head', color=TOX)
        # fangs and teeth from the upper lip, small teeth on the jaw
        for t, y, ln, r in ((0.90, 0.055, 0.11, 0.02), (0.78, 0.095, 0.06, 0.013), (0.67, 0.12, 0.05, 0.012)):
            tb = HB_.lerp(SN, t) - HF * 0.045 + V((0, y, 0))
            b.spine(tb, tb - HF * ln + HD * 0.015, r, 'head', c0=BONE, c1=BONE)
        for t, y in ((0.62, 0.085), (0.82, 0.055)):
            tb = JH.lerp(JC, t) + V((0, y, 0.03))
            b.spine(tb, tb + V((0.01, 0, 0.05)), 0.011, 'jaw', c0=BONE, c1=BONE)
        cb = JH.lerp(JC, 0.55) + V((0, 0.10, -0.03))
        b.spine(cb, cb + V((-0.02, 0.04, -0.10)), 0.022, 'jaw', c0=BONE_D, c1=BONE)
    b.side = 1

ARM = dict(SH=V((0.49, 0.21, 1.17)), EL=V((0.80, 0.43, 0.99)), WR=V((1.0, 0.38, 0.71)), TP=V((1.06, 0.35, 0.53)))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    SH, EL, WR, TP = ARM['SH'], ARM['EL'], ARM['WR'], ARM['TP']
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(ua, SH, EL, 'n3', s); bone(fa, EL, WR, ua, s); bone(ha, WR, TP, fa, s)

    def acol(t, th, co):
        return mix(mix(SC_D, SC_G, 0.3 + 0.7 * ss(-0.6, 0.6, sin(th))), SC_L, 0.25 * ss(0.5, 1.0, sin(th)))
    b.blob(SH - V((0.03, 0.03, 0)), (0.06, 0.06, 0.0), 0.125, 0.125, 'n3', acol)
    b.spot(SH + V((0.04, 0.045, 0.075)), (0.3, 0.6, 0.8), 0.03, 'n3', color=TOX)
    b.seg(SH, EL, [(0, (0.09, 0.095)), (0.35, (0.105, 0.115)), (1, (0.07, 0.074))], 9, ua, acol, n=12, e=2.2)
    b.blob(EL, (0.03, 0.02, 0), 0.078, 0.078, fa, mix(SC_D, SC_G, 0.4))
    b.spine(EL + V((-0.01, 0.03, 0.02)), EL + V((-0.08, 0.14, 0.07)), 0.026, ua, c0=BONE_D, c1=BONE)
    b.seg(EL, WR, [(0, (0.07, 0.074)), (0.3, (0.085, 0.092)), (1, (0.052, 0.058))], 9, fa, acol, n=12, e=2.2,
          up=(1, 0, 0.4))
    b.spine(EL.lerp(WR, 0.4) + V((0.0, 0.05, 0.0)), EL.lerp(WR, 0.4) + V((-0.03, 0.13, -0.04)), 0.02, fa, c0=BONE_D, c1=BONE)
    hd = (TP - WR).normalized()
    b.blob(WR + hd * 0.05, hd * 0.085, 0.06, 0.04, ha, mix(SC_G, SC_D, 0.3), up=(1, 0, 0.3), e=2.4)
    for dy, dx, ln in ((0.045, 0.0, 0.25), (0.0, 0.03, 0.29), (-0.045, 0.0, 0.25)):
        kb = WR + hd * 0.11 + V((dx, dy, 0))
        b.tube([kb - hd * 0.03, kb + hd * 0.06 + V((0.02, dy * 0.3, 0))], [0.024, 0.02], ha, SC_D, n=8)
        tip = kb + hd * ln + V((-0.07, dy * 0.6, 0))
        b.spine(kb + hd * 0.05 + V((0.02, dy * 0.3, 0)), tip, 0.022, ha, c0=BONE_D, c1=BONE,
                mid=kb + hd * ln * 0.6 + V((0.035, dy * 0.6, 0)))
    b.spine(WR + V((-0.02, -0.03, 0)), WR + V((-0.06, -0.09, -0.12)), 0.02, ha, c0=BONE_D, c1=BONE)   # thumb
    b.side = 1

def build(b):
    build_bones()
    build_body(b)
    build_head(b)
    for s in (1, -1):
        build_hood(b, s)
        build_arm(b, s)
    b.spot((0.135, 0, 2.245), (0.75, 0, 0.6), 0.045, 'n5', color=TOX)   # the gem on the cowl

# ------------------------------------------------------------------ clips
from math import hypot
NW, NA = 24, 24
LAM, AMP = 1.15, 0.17            # wavelength and amplitude of the slither; one wavelength is covered per cycle
X0 = CTRL[7][0]                  # where the tail chain starts (the hub)
TLEN = [hypot(cpos(SC[7] - i * LT).x - cpos(SC[7] - (i + 1) * LT).x, 0.0) for i in range(NTAIL)]   # plan lengths

def tail_fk(yfn):
    """Lays the tail chain on the ground curve y = yfn(x): yaw per bone, relative to the bone before it.
    Returns the fk entries and the sideways offset of the hub."""
    out = {}
    x, y, prev = X0, yfn(X0), 0.0
    for i in range(NTAIL):
        ln = max(TLEN[i], 0.02)
        xn = x - ln
        for _ in range(6):
            d = hypot(x - xn, yfn(xn) - y)
            xn = x - (x - xn) * ln / d
        yn = yfn(xn)
        th = atan2(y - yn, x - xn)
        out['t%d' % (i + 1)] = (Rz(th - prev),)
        x, y, prev = xn, yn, th
    return out, yfn(X0)

def env(x):
    return 0.22 + 0.78 * ss(X0, X0 - 0.7, x)

def walk(f):
    """Slither: a lateral wave runs down the tail at exactly the speed the ground scrolls, so every coil stays
    on its spot of ground while the body flows through it. The raised trunk only sways."""
    phi = (f % NW) / NW
    w = 2 * pi * phi
    d = radians
    fk, y0 = tail_fk(lambda x: AMP * env(x) * sin(2 * pi * (x / LAM + phi)))
    sw = sin(w + 2 * pi * X0 / LAM)          # in phase with the hub's own sideways motion
    cw = cos(w + 2 * pi * X0 / LAM)
    fk['body'] = (Rz(d(3.0) * cw), (0, y0, 0))
    fk['n1'] = (Rx(d(3.5) * sw) @ Rz(d(-2.0) * cw),)
    fk['n2'] = (Rx(d(3.0) * sin(w + 2 * pi * X0 / LAM - 0.5)),)
    fk['n3'] = (Rx(d(-3.0) * sin(w + 2 * pi * X0 / LAM - 0.9)) @ Ry(d(1.5) * sin(2 * w)),)
    fk['n4'] = (Rx(d(-2.5) * sin(w + 2 * pi * X0 / LAM - 1.2)),)
    fk['head'] = (Rz(d(-3.0) * cw) @ Rx(d(-2.0) * sin(w + 2 * pi * X0 / LAM - 1.4)) @ Ry(d(2.0) * sin(2 * w - 0.9)),)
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
    """Needle Spines: the hood flares and the trunk rears back with the chin tucked (0-8), the head snaps forward
    with the jaws wide (8-11, the volley leaves from 10.5), then everything settles into the rest pose at 24."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(NA, 0, 's')], f - lag)
    coil = c([(8, 0.075, 's'), (11.5, -0.06, 'i'), (16, 0.025, 'o')])
    fk, y0 = tail_fk(lambda x: coil * env(x) * sin(2 * pi * (x / 1.0) + 0.6))
    fk['body'] = (Ry(d(c([(8, -3, 's'), (11, 2, 'i'), (14, 1, 'o')]))), (0, y0, 0))
    fk['n1'] = (Ry(d(c([(8, -11, 's'), (11, 4, 'i'), (14, 3, 'o'), (19, -1.5, 's')]))),)
    fk['n2'] = (Ry(d(c([(8, -13, 's'), (11, 5, 'i'), (14, 4, 'o'), (19, -1.5, 's')]))),)
    fk['n3'] = (Ry(d(c([(8, -8, 's'), (11, 4, 'i'), (14, 3, 'o'), (19, -1, 's')]))),)
    fk['n4'] = (Ry(d(c([(8, -4, 's'), (11, 3, 'i'), (14, 2, 'o')]))),)
    fk['head'] = (Ry(d(c([(8, 30, 's'), (11, -12, 'i'), (14, -7, 'o'), (19, 2, 's')]))),)
    fk['jaw'] = (Ry(d(c([(7, 5, 's'), (10, 32, 'i'), (14, 24, 'o'), (19, 4, 's')]))),)
    scales = {'n2': 1 + c([(8.5, 0.0, 's'), (10.8, 0.14, 'i'), (13.5, 0.0, 'o')]),
              'n3': 1 + c([(8.5, 0.0, 's'), (10.8, 0.12, 'i'), (13.5, 0.0, 'o')])}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 0.6
        fk['hood' + sfx] = (Rz(s * d(c([(6, 12, 's'), (11, -10, 'i'), (15, 4, 'o')]))),)
        scales['hood' + sfx] = 1 + c([(6, 0.32, 's'), (9, 0.36, 's'), (11.5, 0.20, 'i'), (16, 0.08, 'o')])
        fk['uarm' + sfx] = (Ry(d(c([(8, -26, 's'), (11, 16, 'i'), (15, 7, 'o')], lag)))
                            @ Rz(s * d(c([(8, 12, 's'), (11, -8, 'i')], lag))),)
        fk['farm' + sfx] = (Ry(d(c([(8, -38, 's'), (11.5, 22, 'i'), (15, 9, 'o')], lag))),)
        fk['hand' + sfx] = (Ry(d(c([(8, -30, 's'), (12, 25, 'i'), (16, 6, 'o')], lag))),)
    return fk, planted, scales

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

def needle(yaw, pitch, delay, perp, w, speed=0.36):
    """One blade of a flying spine: a thin streak leaving the mouth; two crossed short-lived blades are the spine,
    a narrow long-lived one its trail."""
    dr = V((1.0, yaw, pitch)).normalized()
    side = dr.cross(Z).normalized()
    upv = side.cross(dr)

    def seg(fr):
        m = _muzzle()
        p = m + dr * (0.06 + speed * max(0.0, fr - (FIRE + 1 + delay)))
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
    out = [dict(seg=puff(0.0, 0.30, 0.17), window=(f0 - 0.5, f0 + 1.3), reach=1.0, sparks=0.09, fade=3.0, spark_size=1.2)]
    for yaw, pitch, delay in ((0.0, -0.08, 0.0), (0.16, -0.03, 1.0), (-0.16, -0.12, 2.0)):
        win = (f0 + delay, f0 + delay + 8.0)
        for perp in ((1, 0), (0, 1)):
            out.append(dict(seg=needle(yaw, pitch, delay, perp, 0.045), window=win, reach=1.0, sparks=0, fade=2.2))
        out.append(dict(seg=needle(yaw, pitch, delay, (0.7, 0.7), 0.016), window=win, reach=1.0, sparks=0.3, fade=6.5,
                        spark_size=0.8))
    return out

UNIT = dict(
    slug='thorn_viper',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/thorn_viper_idle.png',
    describe='a green and brown armoured cobra with a spined hood, two small clawed arms and a long tail',
    paint_style='green scales, brown overlapping belly and back plates, bone-coloured spines and claws, glowing toxic green pustules and slime, orange eyes.',
    build=build,
    limb_bones=('uarm', 'farm', 'hand'),
    legs=[],
    clips={'Walk': dict(frames=NW, pose=walk, loop=True, travel=LAM),
           'Attack': dict(frames=NA, pose=attack)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
if __name__ == '__main__':
    run(UNIT, __file__)
