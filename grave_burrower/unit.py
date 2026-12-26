"""Grave Wyrm (grave_burrower, Nocturne Coven): a serpent of black iron plates, bone ribs and spines with a horned
skull head and a bladed tail. Run: ../kit/unit.sh grave_burrower stills clip=Walk

Layout as in ../thorn_viper: one bone chain along a centreline in the XZ plane (fourteen tail bones on the ground,
a hub 'body', five neck bones up to the head), every body ring skinned smoothly to its bone and the neighbours.
The rest pose is straight (left-right symmetric); the game's picture shows the same animal coiled."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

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
    dict(name='Glow', color=EMBER, emit=3.0, rough=0.3),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.7),
    dict(name='Scale', rough=0.45, coat=0.3),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
]
MBONE, LEATH, GLOWM, IRONM, SCALEM, HORNM = range(6)

# ------------------------------------------------------------------ centreline
# (x, z, radius) from the tail tip to the base of the head
CTRL = [(-2.02, 0.09, 0.03), (-1.82, 0.065, 0.058), (-1.56, 0.085, 0.09), (-1.26, 0.115, 0.122),
        (-0.95, 0.145, 0.152), (-0.64, 0.17, 0.178), (-0.33, 0.19, 0.198), (0.0, 0.205, 0.212),
        (0.34, 0.28, 0.22), (0.58, 0.54, 0.218), (0.62, 0.86, 0.208), (0.52, 1.15, 0.195),
        (0.52, 1.42, 0.18), (0.72, 1.57, 0.165)]
CTRL = [(x, z * (1.2 if i < 8 else 1.0) + (0.02 if i == 8 else 0), r * 1.2) for i, (x, z, r) in enumerate(CTRL)]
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

PLATE_SN = 0.30     # sin(th) above which the cross-section is the iron back plate

def belly_lim(s):
    """sin(th) below which the cross-section is bone belly: a strip on the ground, the whole front on the trunk."""
    return -0.42 + 0.42 * ss(SC[7], SC[9], s)

def surf(s, th, lift=1.0):
    """Point on the body surface at arc s, angle th (pi/2 = back, 0 = left flank), and its outward normal."""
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

def ring_list():
    rings = []
    for n, a, e_ in CHAIN:
        m = max(1, round((e_ - a) / 0.17))
        rings += [(n, a + (e_ - a) * i / m, a + (e_ - a) * (i + 1) / m) for i in range(m)]
    return rings

def build_body(b):
    b.side = 1
    rings = ring_list()
    for n, a, e_ in rings:
        s0, s1 = max(a - 0.02, 0.0), min(e_ + 0.05, STOT)
        ts = [s0 + (s1 - s0) * j / 6 for j in range(7)]
        # every ring is one shingle: wider at its rear lip, tucked under the lip of the one in front
        rad = [(crad(s) * (1.06 - 0.085 * j / 6), crad(s) * 0.9 * (1.06 - 0.085 * j / 6)) for j, s in enumerate(ts)]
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
               mod=lambda t, th: 1 + 0.10 * ss(PLATE_SN - 0.06, PLATE_SN + 0.06, sin(th)) * (1 - 0.4 * t),
               mat=lambda t, th, lim=lim: MBONE if sin(th) < lim else IRONM if sin(th) > PLATE_SN else SCALEM)
    # tail blade: a sickle of dark iron with two barbs
    tip = cpos(0)
    bl = [tip + V((0.05, 0, 0)), tip + V((-0.12, 0, 0.0)), tip + V((-0.29, 0, 0.08)), tip + V((-0.40, 0, 0.23)), tip + V((-0.43, 0, 0.40))]
    tb = 't%d' % NTAIL
    b.tube(bl, [(0.022, 0.03), (0.02, 0.06), (0.016, 0.07), (0.012, 0.045), (0.003, 0.006)], tb,
           lambda t, th, co: mix(mix(IRON_D, IRON, 0.5 + 0.5 * t), IRON_L, 0.6 * abs(sin(th)) ** 6), up=(1, 0, 0.3), k=14, n=10,
           e=1.5, capk=1.5, mat=IRONM)
    b.spine(tip + V((-0.17, 0, 0.06)), tip + V((-0.11, 0, 0.25)), 0.026, tb, c0=IRON, c1=IRON_L, mid=tip + V((-0.17, 0, 0.15)), mat=IRONM)
    b.spine(tip + V((-0.22, 0, -0.03)), tip + V((-0.06, 0, -0.07)), 0.02, tb, c0=IRON, c1=IRON_L, mat=IRONM)
    return rings

def build_spines(b, rings):
    """Bone spines along both edges of the back plates, ribs clawing round the front of the raised trunk,
    a crest of spikes on the neck, glowing runes on the plates."""
    th_p = asin(PLATE_SN) + 0.10
    for i, (n, a, e_) in enumerate(rings):
        sm = a + (e_ - a) * 0.3
        r = crad(sm)
        if r < 0.05:
            continue
        tg = ctan(sm)
        up_ = ss(SC[8], SC[9], sm)        # 0 on the ground, 1 on the trunk
        for s in (1, -1):
            b.side = s
            # upper row, at the plate edge
            p, nrm = surf(sm, th_p, 0.98)
            ln = 0.07 + r * 0.55
            dr = (nrm + V((0, 0, 0.35)) * (1 - up_) - tg * 0.55).normalized()
            b.spine(p - dr * 0.02, p + dr * ln, 0.014 + r * 0.11, n, c0=BONE_D, c1=IVORY, mid=p + dr * ln * 0.5 + nrm * ln * 0.12)
            if up_ < 0.5:
                # lower row, where the belly begins
                p, nrm = surf(sm, asin(belly_lim(sm)) + 0.06, 0.97)
                ln = 0.05 + r * 0.42
                dr = (nrm - tg * 0.6 + V((0, 0, 0.1))).normalized()
                b.spine(p - dr * 0.02, p + dr * ln, 0.012 + r * 0.09, n, c0=BONE_D, c1=IVORY)
            else:
                # a rib: from the plate edge round the flank, its claw free in front
                for sr in (sm,):
                    ths = [0.24, -0.1, -0.42, -0.72, -0.98]
                    lf = [1.0, 1.06, 1.08, 1.10, 1.20]
                    pts = [surf(sr - 0.02 * k_, th, l)[0] + ctan(sr) * 0.0 for k_, (th, l) in enumerate(zip(ths, lf))]
                    b.tube(pts, [0.034, 0.036, 0.03, 0.02, 0.004], sbone(sr), lambda t, th, co: mix(BONE_D, IVORY, 0.25 + 0.75 * t),
                           k=11, n=8, capk=1.5, mat=MBONE)
            # runes and glowing cracks on the plate
            if i % 3 == 0 and r > 0.1:
                p, nrm = surf(sm + 0.05, 0.95, 1.10)
                b.blob(p, tg * 0.05 + nrm.cross(tg) * 0.018, 0.012, 0.012, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
                b.blob(p + tg * 0.03, nrm.cross(tg) * 0.035, 0.011, 0.011, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
            elif i % 3 == 1 and r > 0.1:
                p, nrm = surf(sm + 0.04, 0.62, 1.10)
                b.blob(p, tg * 0.035 - nrm.cross(tg) * 0.03, 0.012, 0.012, n, EMBER, up=nrm, n=6, k=5, mat=GLOWM)
        b.side = 1
        # crest on the neck, growing toward the head
        if sm > SC[9]:
            g = ss(SC[9], STOT, sm)
            p, nrm = surf(sm, pi / 2, 1.0)
            ln = 0.14 + 0.16 * g
            dr = (nrm - tg * 0.55).normalized()
            b.spine(p - dr * 0.03, p + dr * ln, 0.035 + 0.012 * g, n, c0=HORN_C, c1=HORN_D, mid=p + dr * ln * 0.5 + nrm * 0.03)
        elif i % 2 == 0:
            # a rivet boss on the middle of every other plate
            p, nrm = surf(sm, pi / 2, 1.07)
            b.blob(p, tg * 0.03, 0.03, 0.02, n, IRON_L, up=nrm, n=8, k=5, mat=IRONM)

def build_harness(b):
    """Leather straps round the base of the trunk and the pointed iron plate they hold on its front."""
    b.side = 1
    for sa in (SC[8] + 0.10, SC[9] + 0.02, SC[11]):
        r = crad(sa) * 1.075
        b.tube([cpos(sa - 0.035), cpos(sa + 0.035)], [(r, r * 0.9)] * 2, lambda t, co, sa=sa: wchain(sa), RED, n=24, e=2.2,
               up=cdors(sa), caps=(False, False), mat=LEATH,
               mod=lambda t, th: 1 + 0.12 * ss(PLATE_SN - 0.06, PLATE_SN + 0.06, sin(th)))
        p, nrm = surf(sa, -0.5, 1.1)
        for s in (1, -1):
            b.side = s
            b.blob(p, ctan(sa) * 0.045, 0.03, 0.02, sbone(sa), IRON_L, up=nrm, n=8, k=5, e=3.5, mat=IRONM)   # buckle
        b.side = 1
    sa = SC[8] + 0.27
    p, nrm = surf(sa, -pi / 2, 1.06)
    tg = ctan(sa)
    b.tube([p + tg * 0.20, p + tg * 0.08, p - tg * 0.06, p - tg * 0.24], [(0.10, 0.03), (0.17, 0.04), (0.14, 0.04), (0.01, 0.012)],
           sbone(sa), rim(IRON, IRON_L, 0.55), up=nrm, n=12, e=2.6, k=10, bend=-0.25, mat=IRONM)
    b.blob(p + nrm * 0.035, tg * 0.03, 0.03, 0.02, sbone(sa), IRON_L, up=nrm, n=8, k=5, mat=IRONM)

HB_, SN = V((0.62, 0, 1.58)), V((1.46, 0, 1.22))      # back of the skull, tip of the snout
HD = (SN - HB_).normalized()
HF = V((-HD.z, 0, HD.x))                               # up, seen from the head
JAW_OPEN = radians(27)
JH = HB_.lerp(SN, 0.20) - HF * 0.15
JD = V((HD.x * cos(JAW_OPEN) + HD.z * sin(JAW_OPEN), 0, -HD.x * sin(JAW_OPEN) + HD.z * cos(JAW_OPEN)))
JC = JH + JD * 0.62
SKULL = [(0, (0.17, 0.15)), (0.2, (0.255, 0.205)), (0.45, (0.24, 0.185)), (0.68, (0.175, 0.14)), (0.9, (0.15, 0.125)), (1, (0.105, 0.085))]

def build_head(b):
    b.side = 1
    bone('head', cpos(STOT), SN, 'n5')
    bone('jaw', JH, JC, 'head')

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
    b.tube([JH - JD * 0.10, JH.lerp(JC, .35), JH.lerp(JC, .75), JC], [(0.19, 0.065), (0.20, 0.06), (0.145, 0.05), (0.09, 0.042)],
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
        b.blob(ec + V((0, 0.042, 0)) + HD * 0.01, HD * 0.048, 0.034, 0.044, 'head', EMBER, up=HF, n=10, k=6, mat=GLOWM)
        b.blob(ec + HF * 0.095 - V((0, 0.03, 0)) - HD * 0.01, HD * 0.15 - HF * 0.045, 0.042, 0.028, 'head', IVORY, up=HF, e=2.6, k=7)
        b.blob(ec - HF * 0.105 + V((0, 0.02, 0)) - HD * 0.05, HD * 0.19, 0.045, 0.032, 'head', BONE, up=HF, e=2.6, k=7)
        # red cracks beside the forehead plate and under the eye
        b.blob(fh + HD * 0.09 + V((0, 0.035, 0)) - HF * 0.012, HD * 0.035 + V((0, 0.02, 0)), 0.010, 0.010, 'head', EMBER, up=HF, n=6, k=5, mat=GLOWM)
        b.blob(ec - HF * 0.085 + HD * 0.11 + V((0, 0.035, 0)), HD * 0.03 - HF * 0.03, 0.009, 0.009, 'head', EMBER, n=6, k=5, mat=GLOWM)
        # nostril
        b.blob(HB_.lerp(SN, 0.91) + HF * 0.10 + V((0, 0.055, 0)), HD * 0.05, 0.03, 0.026, 'head', VOID, up=HF, n=8, k=6, mat=SCALEM)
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
        for t, ln, r in ((0.96, 0.17, 0.032), (0.86, 0.11, 0.024), (0.76, 0.10, 0.022), (0.66, 0.09, 0.022), (0.56, 0.08, 0.02), (0.46, 0.07, 0.02)):
            ra = keyed(SKULL, t)
            tb = HB_.lerp(SN, t) - HF * ra[1] * 0.75 + V((0, ra[0] * 0.72, 0))
            b.spine(tb, tb - HF * ln + HD * 0.02, r, 'head', c0=BONE, c1=IVORY)
        for t, ln, r, y in ((0.93, 0.13, 0.026, 0.06), (0.80, 0.09, 0.021, 0.105), (0.66, 0.085, 0.02, 0.13), (0.52, 0.07, 0.019, 0.15)):
            tb = JH.lerp(JC, t) + jf * 0.02 + V((0, y, 0))
            b.spine(tb, tb + jf * ln + JD * 0.015, r, 'jaw', c0=BONE, c1=IVORY)
        # bone hooks along the jaw
        for t, ln in ((0.35, 0.10), (0.60, 0.08)):
            cb = JH.lerp(JC, t) + V((0, 0.165 - 0.06 * t, 0)) - jf * 0.02
            b.spine(cb, cb - jf * ln * 0.8 + V((0, ln * 0.5, 0)) - JD * 0.03, 0.02, 'jaw', c0=BONE_D, c1=IVORY)
    b.side = 1

def build(b):
    build_bones()
    rings = build_body(b)
    build_spines(b, rings)
    build_harness(b)
    build_head(b)

# ------------------------------------------------------------------ clips
from math import hypot
NW, NA = 24, 24
LAM, AMP = 1.25, 0.21            # wavelength and amplitude of the slither; one wavelength is covered per cycle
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
    return 0.30 + 0.70 * ss(X0, X0 - 0.8, x)

def walk(f):
    """Slither: a lateral wave runs down the body at exactly the speed the ground scrolls, so every coil stays on
    its spot of ground while the body flows through it. The raised neck sways against the hub and the head stays
    level and pointed ahead."""
    phi = (f % NW) / NW
    w = 2 * pi * phi
    d = radians
    k0 = 2 * pi * X0 / LAM
    fk, y0 = tail_fk(lambda x: AMP * env(x) * sin(2 * pi * (x / LAM + phi)))
    sw, cw = sin(w + k0), cos(w + k0)      # in phase with the hub's own sideways motion
    fk['body'] = (Rz(d(5.0) * cw), (0, y0, 0))
    fk['n1'] = (Rx(d(4.0) * sw) @ Rz(d(-2.5) * cw),)
    fk['n2'] = (Rx(d(3.5) * sin(w + k0 - 0.5)),)
    fk['n3'] = (Rx(d(-3.5) * sin(w + k0 - 0.9)) @ Ry(d(1.5) * sin(2 * w)),)
    fk['n4'] = (Rx(d(-3.0) * sin(w + k0 - 1.2)) @ Rz(d(-1.5) * cw),)
    fk['n5'] = (Rx(d(-2.0) * sin(w + k0 - 1.4)),)
    fk['head'] = (Rz(d(-2.0) * cw) @ Rx(d(-2.5) * sin(w + k0 - 1.6)) @ Ry(d(2.5) * sin(2 * w - 0.9)),)
    fk['jaw'] = (Ry(d(-4.0) + d(4.0) * sin(2 * w - 1.5)),)
    return fk, planted, {}

# Attack: the neck is keyed by the pitch of every bone against its rest direction (degrees, positive = up and back)
NCH = NECK + ['head']
JR = [cpos(SC[8 + i]) for i in range(6)]                 # heads of n1..n5 and of the head bone
WIND = [12, 24, 32, 36, 34, 34]
STRIKE_SHAPE = [-16, -38, -62, -90, -110, -72]
F_WIND, F_HIT, F_HOLD = 7.0, 10.0, 14.0
BODY_X = [(F_WIND, -0.08, 's'), (F_HIT, 0.04, 'i'), (F_HOLD, 0.03, 'o')]

def rot2(v, a):
    a = radians(a)
    return V((v.x * cos(a) - v.z * sin(a), 0, v.x * sin(a) + v.z * cos(a)))

def snout(angles, dx):
    """World position of the tip of the snout for the given neck pitches and forward offset of the hub."""
    p = JR[0] + V((dx, 0, 0))
    for i in range(5):
        p = p + rot2(JR[i + 1] - JR[i], angles[i])
    return p + rot2(SN - JR[5], angles[5])

def solve_strike():
    """Scales the strike shape until the snout is just in the ground."""
    lo, hi = 0.3, 1.6
    for _ in range(40):
        m = (lo + hi) / 2
        z = snout([a * m for a in STRIKE_SHAPE], BODY_X[1][1]).z
        lo, hi = (lo, m) if z < -0.02 else (m, hi)
    return [a * lo for a in STRIKE_SHAPE]

STRIKE = solve_strike()
HIT = snout(STRIKE, BODY_X[1][1])
print('UNIT strike angles', [round(a) for a in STRIKE], 'snout', [round(x, 2) for x in HIT], flush=True)

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(NA, 0, 's')], f - lag)

def attack(f):
    """Ossuary Spines: the neck rears up and back with the jaws wide (frames 0-7), the head slams into the ground
    in front (hit at 10) and stays there while the spines run forward, then the neck lifts back into rest at 24."""
    d = radians
    coil = ac([(F_WIND, 0.07, 's'), (F_HIT + 0.5, -0.05, 'i'), (16, 0.02, 'o')], f)
    fk, y0 = tail_fk(lambda x: coil * env(x) * sin(2 * pi * (x / 1.1) + 0.6))
    fk['body'] = (Ry(d(ac([(F_WIND, -2, 's'), (F_HIT, 2, 'i'), (F_HOLD, 1.5, 'o')], f))), (ac(BODY_X, f), y0, 0))
    prev = 0.0
    for i, nm in enumerate(NCH):
        lag = 0.10 * i
        a = curve([(0, 0, 's'), (F_WIND, WIND[i], 's'), (F_HIT, STRIKE[i], 'i'), (F_HOLD, STRIKE[i] * 0.985, 'o'),
                   (19.0, STRIKE[i] * 0.30 + WIND[i] * 0.15, 's'), (NA, 0, 's')], f - (lag if f < F_HIT - 1 else 0))
        fk[nm] = (Ry(-d(a - prev)),)
        prev = a
    fk['jaw'] = (Ry(d(ac([(F_WIND, 16, 's'), (F_HIT, -14, 'i'), (F_HOLD, -12, 'o'), (19, 6, 's')], f))),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
FXC = (1.0, 0.07, 0.03)          # linear: the red of the eyes and runes
FXBONE = (1.0, 0.78, 0.50)
NSPIKE, SPIKE_DX, SPIKE_T0, SPIKE_DT, SPIKE_SWEEP = 5, 0.23, F_HIT + 1.0, 1.0, 1.5

def spike(i, plane):
    """A bone spine bursting from the ground as a ribbon: the outer point runs up one flank to the apex and down
    the other while the inner point crosses the base, so the ribbon between them fills a pointed blade.
    Planes 0 and 1 are the crossed red blades, plane 2 a narrower bone-coloured core."""
    x = HIT.x + 0.20 + SPIKE_DX * i
    h, wd = 0.62 + 0.10 * i, 0.50 + 0.04 * i
    f0 = SPIKE_T0 + SPIKE_DT * i
    ax = (V((0.6, 0.8, 0)), V((0.8, -0.6, 0)), V((0.3, -0.95, 0)))[plane]
    if plane == 2:
        h, wd = h * 0.9, wd * 0.7
    side = 0.06 if i % 2 == 0 else -0.06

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
    return V((x, -0.075, 0.015)), V((x, 0.075, 0.015))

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

UNIT = dict(
    slug='grave_burrower',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grave_burrower_idle.png',
    describe='one long serpent wyrm of dark segmented bone plates and black scales with bone spines along its back and flanks, a pale bone belly, a horned skull head with glowing red eyes and open fanged jaws, and a bladed tail tip',
    paint_style='black iron-like overlapping back plates with rivets and glowing red runes and cracks, black scales on the flanks, pale ivory bone ribs and belly plates with brown shading, bone-coloured spines, dark curved horns, a pale skull head, glowing red eyes, dark red leather straps.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NW, pose=walk, loop=True, travel=LAM),
           'Attack': dict(frames=NA, pose=attack)},
    fx=FX,
)
if __name__ == '__main__':
    run(UNIT, __file__)
