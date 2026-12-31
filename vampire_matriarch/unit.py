"""Vampire Matriarch (vampire_matriarch, Nocturne Coven): a tall horned vampire in black and gold spiked armour and a
long crimson gown, with large spread bat wings, a spiked mace in her left hand and a free clawed right hand that
flings Blood Talons. Run: ../kit/unit.sh vampire_matriarch stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
import random

# ------------------------------------------------------------------ materials and colours
GLOWC = L(1.0, 0.07, 0.05)
MATS = [
    dict(name='Skin', rough=0.5, coat=0.1),
    dict(name='Cloth', rough=0.8, coat=0.0),
    dict(name='Glow', color=GLOWC, emit=2.2, rough=0.3),
    dict(name='Membrane', rough=0.7, coat=0.05),
    dict(name='Armour', rough=0.38, coat=0.2, metallic=0.7),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.4, coat=0.3, tile=0.35),
    dict(name='Gold', rough=0.35, coat=0.2, metallic=0.8),
    dict(name='Hair', rough=0.45, coat=0.3),
] + EARTH_MATS
EARTH = (8, 9, 10)
SKINM, CLOTHM, GLOWM, MEMBM, ARMM, HORNM, GOLDM, HAIRM = range(8)

SKIN = L(0.80, 0.80, 0.87); SKIN_D = L(0.56, 0.56, 0.68)
BLK = L(0.15, 0.15, 0.18); BLK_L = L(0.34, 0.34, 0.40); BLK_D = L(0.07, 0.07, 0.09)
GOLD = L(0.82, 0.68, 0.40); GOLD_D = L(0.50, 0.37, 0.17)
RED = L(0.60, 0.08, 0.09); RED_D = L(0.32, 0.04, 0.06); RED_L = L(0.80, 0.20, 0.16)
MEMB = L(0.68, 0.15, 0.13); MEMB_D = L(0.42, 0.07, 0.08); WBONE = L(0.40, 0.08, 0.10)
HORNC = L(0.74, 0.62, 0.44); HORN_D = L(0.40, 0.29, 0.20)
HAIR = L(0.07, 0.06, 0.09); HAIR_L = L(0.17, 0.15, 0.22)
CLAW = L(0.10, 0.09, 0.11)
LEATH = L(0.36, 0.20, 0.11)
X, Y = V((1, 0, 0)), V((0, 1, 0))

def armour(t, th, co):
    return mix(BLK, BLK_L, ss(0.3, 1.0, sin(th)) * 0.7)

def trim(c=BLK, e0=0.72):
    """Black plate with a gold rim along its two edges."""
    return lambda t, th, co: mix(c, GOLD, ss(e0, 0.9, abs(cos(th))))

def perp(v, d):
    v, d = V(v), V(d).normalized()
    return (v - d * v.dot(d)).normalized()

def gem(b, c, n, r, bone, along=Z):
    """A red glowing diamond in a gold setting, lying on a surface with normal n."""
    c, n = V(c), V(n).normalized()
    al = perp(along, n)
    b.blob(c, al * r * 1.75, r * 1.25, r * 0.5, bone, GOLD, up=n, n=4, k=5, mat=GOLDM)
    b.blob(c + n * r * 0.35, al * r * 1.3, r * 0.85, r * 0.5, bone, GLOWC, up=n, n=4, k=5, mat=GLOWM)

def sheet(b, P, k, m, wf, cf, mat, th=0.008, size=(1.0, 1.0)):
    """A two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) -> colour
    with face +1 / -1 for the two sides and 0 for the edges."""
    b.charts.append([2 * size[0], size[1], []])
    rows = []
    for i in range(k + 1):
        t = i / k
        ring = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            p = P(u, t)
            if off:
                n = (P(min(u + .01, 1), t) - P(max(u - .01, 0), t)).cross(P(u, min(t + .01, 1)) - P(u, max(t - .01, 0)))
                if n.length > 1e-9:
                    p = p + n.normalized() * th * off
            w = wf(u, t)
            ring.append(b.vert(p, cf(u, t, off), w if isinstance(w, str) else (lambda t_, co_, w=w: w), t))
        rows.append(ring)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [(jj / (2 * m) * 2 * size[0], ii / k * size[1]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, mat, uv)

def along(curve, t):
    x = max(0.0, min(1.0, t)) * (len(curve) - 1)
    i = min(int(x), len(curve) - 2)
    return curve[i].lerp(curve[i + 1], x - i)

# ------------------------------------------------------------------ torso
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.08), (0, 0, 1.28), 'root')
    bone('spine', (0, 0, 1.28), (0, 0, 1.52), 'pelvis')
    bone('chest', (0, 0, 1.52), (0, 0, 1.80), 'spine')
    bone('neck', (0, 0, 1.80), (0.02, 0, 1.92), 'chest')

    def tw(t, co):
        a, c = ss(1.22, 1.36, co.z), ss(1.46, 1.58, co.z)
        return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]
    # hips in black plate
    b.tube([(0, 0, 0.98), (0, 0, 1.06), (0, 0, 1.15), (0, 0, 1.25)], [(0.12, 0.10), (0.19, 0.145), (0.205, 0.15), (0.165, 0.125)],
           'pelvis', lambda t, th, co: mix(BLK_D, BLK, t), up=X, k=9, n=20, mat=ARMM)
    # laced crimson corset
    b.tube([(0, 0, 1.20), (0, 0, 1.30), (0.005, 0, 1.40), (0.01, 0, 1.52)], [(0.18, 0.135), (0.15, 0.115), (0.128, 0.102), (0.155, 0.12)],
           tw, lambda t, th, co: mix(mix(RED, RED_D, 0.6 * abs(sin(th * 5))), BLK, ss(0.93, 0.99, sin(th)) * 0.7),
           up=X, k=13, n=20, mat=CLOTHM, caps=(False, False))
    # breastplate
    b.tube([(0.01, 0, 1.48), (0.012, 0, 1.58), (0.012, 0, 1.67), (0.005, 0, 1.735)], [(0.15, 0.118), (0.172, 0.13), (0.19, 0.132), (0.19, 0.115)],
           'chest', lambda t, th, co: mix(mix(BLK, BLK_L, 0.5 * ss(0.2, 1, sin(th))), GOLD, max(ss(0.12, 0.0, t), ss(0.9, 1.0, t)) * ss(-0.2, 0.3, sin(th))),
           up=X, k=11, n=20, mat=ARMM, caps=(False, False))
    # pale shoulders, upper chest and neck
    b.tube([(0.005, 0, 1.70), (0.0, 0, 1.765), (0.0, 0, 1.81), (0.01, 0, 1.845)], [(0.19, 0.115), (0.205, 0.10), (0.13, 0.085), (0.058, 0.055)],
           'chest', lambda t, th, co: mix(SKIN_D, SKIN, ss(-0.3, 0.6, sin(th))), up=X, k=9, n=18, mat=SKINM)
    b.tube([(0.005, 0, 1.82), (0.015, 0, 1.88), (0.025, 0, 1.94)], [(0.055, 0.052), (0.05, 0.05), (0.052, 0.052)], 'neck',
           lambda t, th, co: mix(SKIN_D, SKIN, ss(-0.2, 0.7, sin(th))), up=X, k=7, n=12, mat=SKINM)
    # gorget: gold collar with a gem
    b.tube([(0.01, 0, 1.835), (0.012, 0, 1.865)], [(0.064, 0.062), (0.058, 0.057)], 'neck', trim(BLK, 0.5), up=X, n=14, mat=GOLDM, capk=0.1)
    gem(b, (0.075, 0, 1.825), (1, 0, 0.3), 0.028, 'chest')
    for s in (1, -1):
        b.side = s
        # cups with a gold rim, pale skin above them
        b.blob((0.105, 0.078, 1.645), (0, 0, 0.082), 0.085, 0.075, 'chest',
               lambda t, th, co: mix(mix(BLK, BLK_L, ss(0.3, 0.9, t) * 0.6), GOLD, ss(0.80, 0.9, t)), up=X, n=14, k=10, mat=ARMM)
        b.blob((0.10, 0.07, 1.70), (0, 0.01, 0.05), 0.07, 0.06, 'chest', SKIN, up=X, n=12, k=8, mat=SKINM)
        # gold filigree sweeping from the sternum under each cup to the flank
        b.tube([(0.135, 0.0, 1.57), (0.15, 0.07, 1.55), (0.10, 0.15, 1.58), (0.03, 0.185, 1.64)], [0.014, 0.016, 0.013, 0.008], 'chest',
               GOLD, k=9, n=6, mat=GOLDM)
    b.side = 1
    gem(b, (0.155, 0, 1.585), (1, 0, 0), 0.03, 'chest')
    b.spine((0.14, 0, 1.55), (0.13, 0, 1.40), 0.03, tw, c0=GOLD, c1=GOLD_D, mat=GOLDM)
    # belt with a gold skull buckle
    b.tube([(0, 0, 1.215), (0, 0, 1.265)], [(0.182, 0.137), (0.17, 0.13)], 'pelvis',
           lambda t, th, co: mix(LEATH, GOLD, ss(0.6, 0.9, abs(2 * t - 1))), up=X, n=20, mat=CLOTHM, capk=0.1)
    b.blob((0.15, 0, 1.225), (0, 0, 0.065), 0.06, 0.035, 'pelvis', lambda t, th, co: mix(GOLD_D, GOLD, t), up=X, n=10, k=8, mat=GOLDM)
    for s in (1, -1):
        b.side = s
        b.blob((0.178, 0.022, 1.24), (0, 0, 0.014), 0.014, 0.01, 'pelvis', BLK_D, up=X, n=6, k=4, mat=ARMM)
        b.spine((0.15, 0.04, 1.27), (0.17, 0.10, 1.33), 0.02, 'pelvis', c0=GOLD, c1=GOLD_D, mat=GOLDM)
    b.side = 1

# ------------------------------------------------------------------ head
def build_head(b):
    b.side = 1
    bone('head', (0.02, 0, 1.92), (0.02, 0, 2.17), 'neck')
    bone('hair1', (-0.10, 0, 2.02), (-0.16, 0, 1.76), 'head')
    bone('hair2', (-0.16, 0, 1.76), (-0.20, 0, 1.46), 'hair1')

    def face(t, th, co):
        c = mix(SKIN_D, SKIN, ss(-0.4, 0.5, sin(th)))
        return mix(c, SKIN_D, ss(2.07, 2.12, co.z) * 0.5)
    b.tube([(0.055, 0, 1.875), (0.048, 0, 1.92), (0.035, 0, 1.98), (0.028, 0, 2.05), (0.02, 0, 2.11), (0.012, 0, 2.165)],
           [(0.04, 0.045), (0.074, 0.088), (0.094, 0.108), (0.098, 0.112), (0.092, 0.105), (0.055, 0.065)], 'head', face,
           up=X, k=16, n=18, e=2.2, mat=SKINM)
    b.blob((0.142, 0, 2.005), (0.0, 0, 0.035), 0.014, 0.02, 'head', SKIN, up=X, n=8, k=6, mat=SKINM)        # nose
    b.blob((0.128, 0, 1.948), (0, 0.026, 0), 0.012, 0.012, 'head', L(0.35, 0.04, 0.08), up=X, n=8, k=6, mat=CLOTHM)   # lips
    for s in (1, -1):
        b.side = s
        n = V((1, 0.42, 0.05)).normalized()
        e = V((0.117, 0.046, 2.04))
        ax = perp(V((0, 1, 0.22)), n)
        b.blob(e - n * 0.004, ax * 0.034, 0.02, 0.012, 'head', BLK_D, up=n, n=10, k=7, mat=HAIRM)          # dark lids
        b.blob(e + n * 0.004, ax * 0.024, 0.0115, 0.01, 'head', GLOWC, up=n, n=8, k=6, mat=GLOWM)          # glowing eye
        b.tube([(0.128, 0.012, 2.062), (0.12, 0.05, 2.078), (0.09, 0.085, 2.082)], [0.008, 0.008, 0.005], 'head', HAIR, k=7, n=6, mat=HAIRM)
        # long pointed ear with a gem
        b.tube([(0.0, 0.10, 2.02), (-0.05, 0.155, 2.06), (-0.12, 0.215, 2.12)], [(0.035, 0.014), (0.04, 0.012), (0.004, 0.004)], 'head',
               lambda t, th, co: mix(SKIN_D, SKIN, t), up=(1, 0.6, 0), k=9, n=8, mat=SKINM, capk=1.0)
        gem(b, (0.005, 0.112, 1.975), (0.3, 1, 0), 0.014, 'head')
        # the two great ridged horns: up and out from the crown, the tips turning in and up
        H = [V((0.0, 0.075, 2.13)), V((-0.02, 0.17, 2.21)), V((-0.04, 0.25, 2.33)), V((-0.035, 0.25, 2.45)), V((-0.01, 0.19, 2.54)),
             V((0.0, 0.15, 2.62))]
        b.tube(H, [0.058, 0.058, 0.05, 0.04, 0.026, 0.005], 'head',
               lambda t, th, co: mix(mix(HORN_D, HORNC, sin(t * pi * 9) ** 2), HORN_D, ss(0.75, 1.0, t) * 0.6), k=46, n=10,
               mod=lambda t, th: 1 + 0.13 * sin(t * pi * 9) ** 2 * (1 - t), mat=HORNM, capk=1.5)
        b.tube([H[0] - V((0, 0.02, 0.03)), H[0].lerp(H[1], 0.45)], [0.068, 0.066], 'head', trim(BLK, 0.3), n=10, mat=ARMM, capk=0.2,
               up=(1, 0, 0))
        # crown blades beside the horns, side locks of hair in front of the shoulders
        b.tube([(0.03, 0.10, 2.10), (-0.02, 0.19, 2.16), (-0.07, 0.30, 2.30)], [(0.05, 0.012), (0.045, 0.012), (0.004, 0.004)], 'head',
               trim(BLK, 0.55), up=(1, 0.3, 0), k=9, n=8, mat=ARMM, capk=1.5)
        b.spine((0.07, 0.065, 2.12), (0.085, 0.085, 2.25), 0.022, 'head', c0=BLK, c1=GOLD, mat=ARMM)
        b.tube([(0.03, 0.098, 2.06), (0.035, 0.115, 1.93), (0.055, 0.12, 1.80), (0.085, 0.115, 1.70)],
               [(0.03, 0.02), (0.028, 0.02), (0.024, 0.016), (0.006, 0.005)], 'hair1' if False else 'head',
               lambda t, th, co: mix(HAIR, HAIR_L, 0.5 * sin(th * 3) ** 2), up=X, k=11, n=8, mat=HAIRM, capk=1.5)
    b.side = 1
    # tiara: a black and gold band with a pointed front plate and a gem
    b.tube([(0.022, 0, 2.085), (0.02, 0, 2.125)], [(0.099, 0.114), (0.094, 0.108)], 'head', trim(BLK, 0.4), up=X, n=18, mat=ARMM, capk=0.1)
    b.tube([(0.128, 0, 2.07), (0.125, 0, 2.15), (0.10, 0, 2.27)], [(0.045, 0.012), (0.05, 0.012), (0.004, 0.004)], 'head', trim(BLK, 0.5),
           up=X, k=9, n=8, mat=ARMM, capk=1.5)
    gem(b, (0.137, 0, 2.125), (1, 0, 0.15), 0.026, 'head')
    # black hair: over the skull and down the back

    def hair(t, th, co):
        return mix(HAIR, HAIR_L, 0.6 * sin(th * 4) ** 2 * ss(-0.2, 0.5, -cos(th)))
    b.blob((-0.03, 0, 2.065), (0, 0, 0.115), 0.118, 0.115, 'head', hair, up=X, n=16, k=10, mat=HAIRM)

    def hw(t, co):
        a, c = ss(2.02, 1.86, co.z), ss(1.84, 1.66, co.z)
        return [('head', 1 - a), ('hair1', a * (1 - c)), ('hair2', a * c)]
    b.tube([(-0.07, 0, 2.08), (-0.13, 0, 1.94), (-0.165, 0, 1.76), (-0.185, 0, 1.58), (-0.20, 0, 1.42)],
           [(0.105, 0.06), (0.12, 0.055), (0.125, 0.05), (0.10, 0.04), (0.02, 0.012)], hw, hair, up=X, k=17, n=14, mat=HAIRM, capk=1.5)

# ------------------------------------------------------------------ collar and pauldrons
def build_shoulders(b, s):
    b.side = s
    # high pointed collar: black outside, crimson inside, gold edge
    inn = V((0.75, -0.65, 0.1)).normalized()
    b.tube([(-0.07, 0.07, 1.78), (-0.085, 0.15, 1.90), (-0.07, 0.22, 2.02), (-0.03, 0.275, 2.14)],
           [(0.10, 0.012), (0.105, 0.012), (0.075, 0.01), (0.004, 0.004)], 'chest',
           lambda t, th, co: mix(RED if sin(th) > 0 else BLK, GOLD, ss(0.75, 0.92, abs(cos(th)))), up=inn, k=11, n=10, mat=CLOTHM,
           capk=1.5, bend=0.25)
    # pauldron: three overlapping lames, the top one with spikes
    C = V((-0.01, 0.305, 1.80))
    out = V((0, 0.8, 0.6)).normalized()
    for i, (dz, w, ln) in enumerate(((0.0, 0.15, 0.15), (-0.085, 0.135, 0.14), (-0.16, 0.115, 0.125))):
        c = C + V((0, 0.035 * i, dz))
        o = V((0, 0.8 + 0.12 * i, 0.6 - 0.25 * i)).normalized()
        b.blob(c, X * ln, w, 0.055, 'chest' if i == 0 else 'uarm' + ('.L' if s > 0 else '.R'),
               lambda t, th, co: mix(mix(BLK, BLK_L, ss(0.2, 1.0, sin(th)) * 0.6), GOLD, ss(0.72, 0.9, abs(cos(th))) * ss(0.3, -0.5, sin(th)) + ss(0.86, 0.95, abs(2 * t - 1))),
               up=o, n=14, k=10, e=2.6, mat=ARMM)
    for dx, ln in ((0.07, 0.12), (-0.02, 0.16), (-0.10, 0.12)):
        p = C + out * 0.055 + X * dx
        b.spine(p, p + out * ln + V((0, 0.03, 0.03)), 0.034, 'chest', c0=GOLD_D, c1=HORNC, mat=HORNM)
    gem(b, C + V((0.12, -0.005, -0.03)), (1, 0.25, 0.25), 0.026, 'chest')

# ------------------------------------------------------------------ arms and mace
SH, EL, WRI = V((0.0, 0.285, 1.755)), V((-0.05, 0.355, 1.45)), V((0.06, 0.385, 1.20))
HT = V((0.10, 0.39, 1.02))
MD = V((0.56, 0.30, -0.77)).normalized()        # mace axis, from the grip toward its head
MG = WRI.lerp(HT, 0.5) + V((0.02, -0.02, 0))    # grip

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WRI, ua, s); bone(ha, WRI, HT, fa, s)
    nrm = (EL - SH).cross(WRI - EL).normalized()
    ud, fd = (EL - SH).normalized(), (WRI - EL).normalized()
    b.blob(SH, ud * 0.06, 0.07, 0.07, ua, SKIN_D, n=10, mat=SKINM)
    b.seg(SH, EL, [(0, (0.062, 0.062)), (0.4, (0.06, 0.062)), (1, (0.05, 0.05))], 9, ua,
          lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * 14) ** 2 * ss(0.3, 1.0, t)), up=nrm, n=12, mat=CLOTHM)
    # elbow cop with a spike
    b.blob(EL, ud * 0.06, 0.066, 0.066, fa, trim(BLK, 0.6), up=nrm, n=10, mat=ARMM)
    b.spine(EL - fd * 0.02, EL - fd * 0.10 + V((-0.14, 0.03, 0.02)), 0.032, fa, c0=GOLD_D, c1=HORNC, mat=HORNM)
    # vambrace: black plate with gold bands and three spikes along the outside
    vk = [(0, (0.056, 0.056)), (0.2, (0.07, 0.068)), (0.75, (0.056, 0.052)), (1, (0.05, 0.044))]
    b.seg(EL, WRI, vk, 13, fa, lambda t, th, co: mix(mix(BLK, BLK_L, ss(0.2, 1.0, abs(sin(th))) * 0.5), GOLD,
                                                    max(ss(0.10, 0.0, t), ss(0.9, 1.0, t), ss(0.06, 0.0, abs(t - 0.5)))),
          up=nrm, n=12, e=2.5, mat=ARMM)
    outw = perp(V((-0.4, 1, 0)), fd)
    for t, ln in ((0.2, 0.10), (0.45, 0.09), (0.7, 0.075)):
        p = EL.lerp(WRI, t) + outw * 0.05
        b.spine(p, p + outw * ln - fd * 0.03, 0.022, fa, c0=GOLD_D, c1=HORNC, mat=HORNM)
    # hand: red fingerless glove over the palm, pale fingers ending in dark claws
    hd = (HT - WRI).normalized()
    sd = perp(X, hd)
    palm = sd.cross(hd) * s
    palm = palm if palm.y < 0 else -palm          # toward the body
    b.blob(WRI + hd * 0.055, hd * 0.07, 0.052, 0.03, ha, mix(RED, RED_D, 0.4), up=palm, n=10, k=8, mat=CLOTHM)
    for o in (-1.5, -0.5, 0.5, 1.5):
        base = WRI + hd * 0.105 + sd * o * 0.024
        d = (hd + sd * o * 0.14).normalized()
        k1 = base + d * 0.055 + palm * 0.004
        k2 = k1 + d * 0.04 + palm * 0.02
        b.tube([base, k1, k2], [0.014, 0.013, 0.011], ha, SKIN, k=7, n=6, mat=SKINM)
        b.spine(k2 - d * 0.005, k2 + d * 0.05 + palm * 0.035, 0.011, ha, c0=SKIN_D, c1=CLAW, mid=k2 + d * 0.03 + palm * 0.008, mat=HORNM)
    base = WRI + hd * 0.05 + sd * 0.05
    k2 = base + sd * 0.03 + hd * 0.05 + palm * 0.02
    b.tube([base, k2], [0.016, 0.012], ha, SKIN, n=6, k=5, mat=SKINM)
    b.spine(k2, k2 + hd * 0.04 + palm * 0.03, 0.011, ha, c0=SKIN_D, c1=CLAW, mat=HORNM)

def build_mace(b):
    """The spiked mace in her left hand: wrapped shaft, gold collars, a flanged black head around a glowing gem."""
    b.side = 1
    ha = 'hand.L'
    u = perp(Z, MD)
    v = MD.cross(u)
    butt, neck, head = MG - MD * 0.20, MG + MD * 0.52, MG + MD * 0.70
    b.tube([butt, neck], [0.022, 0.022], ha, lambda t, th, co: mix(RED_D, RED, sin(t * 60 + th) ** 2), n=8, k=24, mat=CLOTHM,
           mod=lambda t, th: 1 + 0.12 * sin(t * 60 + th) ** 2)
    b.spine(butt + MD * 0.02, butt - MD * 0.09, 0.028, ha, c0=GOLD, c1=BLK, mat=GOLDM)
    for t in (0.42, 0.50):
        p = MG + MD * t
        b.blob(p, MD * 0.035, 0.036, 0.036, ha, GOLD, n=8, k=6, mat=GOLDM)
    b.blob(head, MD * 0.13, 0.085, 0.085, ha, lambda t, th, co: mix(BLK, BLK_L, 0.5 * abs(cos(th * 3))), n=12, k=10, e=2.4, mat=ARMM)
    for sg in (1, -1):
        gem(b, head + v * sg * 0.075, v * sg, 0.042, ha, along=MD)
    # six flanges, each a curved black blade with a gold spine, and the spike at the tip
    for i in range(6):
        a = pi / 3 * i + pi / 6
        r = u * cos(a) + v * sin(a)
        b.tube([head - MD * 0.13 + r * 0.03, head - MD * 0.05 + r * 0.15, head + MD * 0.06 + r * 0.17, head + MD * 0.15 + r * 0.05],
               [(0.012, 0.03), (0.014, 0.045), (0.012, 0.04), (0.004, 0.004)], ha, trim(BLK, 0.6), up=r, k=11, n=8, mat=ARMM, capk=1.5)
        p = head + r * 0.16
        b.spine(p, p + r * 0.10 + MD * 0.02, 0.022, ha, c0=BLK_L, c1=BLK_D, mat=ARMM)
    b.spine(head + MD * 0.10, head + MD * 0.33, 0.035, ha, c0=GOLD, c1=BLK_L, mat=GOLDM)

# ------------------------------------------------------------------ legs
HP, AN, TOE = V((0.0, 0.115, 1.08)), V((-0.02, 0.135, 0.13)), V((0.20, 0.15, 0.035))
LEG_L, LEG_POLE = (0.50, 0.475), V((1, 0, 0.05))
KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    td, sdn = (KN - HP).normalized(), (AN - KN).normalized()
    # pale thigh above a black thigh-high plate boot with a gold top edge
    b.seg(HP, KN, [(0, (0.10, 0.105)), (0.4, (0.092, 0.098)), (1, (0.068, 0.07))], 13, th_,
          lambda t, th, co: SKIN if t < 0.38 else mix(mix(BLK, BLK_L, 0.4 * ss(0.3, 1, abs(sin(th)))), GOLD, ss(0.46, 0.40, t)),
          up=nrm, n=14, mat=lambda t, th: SKINM if t < 0.38 else ARMM)
    # knee cop: a pointed gold-rimmed plate with a spike
    kf = perp(X, sdn)
    b.blob(KN + kf * 0.045, td * 0.10, 0.07, 0.04, sh_, trim(BLK, 0.6), up=kf, n=12, k=8, e=2.6, mat=ARMM)
    b.spine(KN + kf * 0.07 - td * 0.03, KN + kf * 0.12 - td * 0.15, 0.03, sh_, c0=GOLD, c1=GOLD_D, mat=GOLDM)
    # greave with a gold ridge down the front
    b.seg(KN, AN, [(0, (0.066, 0.07)), (0.3, (0.07, 0.082)), (0.85, (0.05, 0.055)), (1, (0.05, 0.055))], 12, sh_,
          lambda t, th, co: mix(mix(BLK, BLK_L, 0.4 * ss(0.3, 1, abs(cos(th)))), GOLD, ss(0.9, 0.98, sin(th)) + ss(0.92, 1.0, t)),
          up=kf, n=14, mat=ARMM)
    # pointed sabaton
    fwd = V((TOE.x - AN.x, TOE.y - AN.y, 0)).normalized()
    b.blob(AN + V((-0.02, 0, -0.06)), (0.045, 0, -0.035), 0.055, 0.065, ft, BLK, n=10, mat=ARMM)
    b.tube([AN + V((0, 0, -0.02)), AN + fwd * 0.09 - Z * 0.065, AN + fwd * 0.20 - Z * 0.095, AN + fwd * 0.30 - Z * 0.105],
           [(0.052, 0.06), (0.058, 0.05), (0.048, 0.036), (0.008, 0.01)], ft,
           lambda t, th, co: mix(mix(BLK, BLK_L, 0.5 * ss(0.2, 1, sin(th))), GOLD, 0.8 * ss(0.05, 0.0, abs(t - 0.45))), n=12, mat=ARMM,
           k=9, capk=1.5)

# ------------------------------------------------------------------ gown
GZ0, GZ1 = 1.205, 0.03
GPHI0 = radians(56)
GANG = (('gown_f', radians(68)), ('gown_s', radians(118)), ('gown_b', pi))

def gown_r(phi, t):
    r0 = 1 / sqrt((cos(phi) / 0.158) ** 2 + (sin(phi) / 0.212) ** 2) + 0.012
    r1 = 0.56 - 0.12 * cos(phi) + 0.26 * ss(radians(115), pi, phi)
    f = 0.30 * t + 0.70 * t ** 2.3
    return (r0 + (r1 - r0) * f) * (1 + 0.075 * f ** 0.6 * sin(7 * phi + 0.5))

def gown_p(phi, t, push=0.0):
    r = gown_r(phi, t) + push
    z = GZ0 + (GZ1 - GZ0) * t
    return V((cos(phi) * r - 0.05 * t, sin(phi) * r, z))

def gown_w(phi, t, sfx, hold=1.0):
    """Weights of a gown vertex: the pelvis at the belt, the hem bones of its sector further down."""
    free = ss(0.06, 0.62, t) * hold
    w = [('pelvis', 1 - free)]
    names = ['gown_f' + sfx, 'gown_s' + sfx, 'gown_b']
    if phi <= GANG[0][1]:
        w.append((names[0], free))
    else:
        for i in (0, 1):
            a0, a1 = GANG[i][1], GANG[i + 1][1]
            if phi <= a1 + 1e-6:
                f = ss(0, 1, (phi - a0) / (a1 - a0))
                w += [(names[i], free * (1 - f)), (names[i + 1], free * f)]
                break
    return w

def build_gown(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    for (name, a) in GANG[:2]:
        bone(name + sfx, gown_p(a, 0.08), gown_p(a, 1.0), 'pelvis', s)
    if s > 0:
        bone('gown_b', gown_p(pi, 0.08), gown_p(pi, 1.0), 'pelvis')

    def phi_of(u):
        return GPHI0 + (pi - GPHI0) * u

    def col(u, t, face):
        phi = phi_of(u)
        fold = 0.5 + 0.5 * sin(7 * phi + 0.5)
        c = mix(RED_D, RED, 0.25 + 0.75 * fold) if face <= 0 else mix(RED_D, BLK, 0.3)   # face +1 is the inside
        # gold embroidered border along the hem and the open front edge
        band = max(ss(0.045, 0.0, abs(t - 0.93)), ss(0.05, 0.02, u) * ss(0.1, 0.3, t))
        band = max(band, 0.8 * ss(0.03, 0.0, abs(t - 0.84 - 0.03 * sin(phi * 12))))
        return mix(c, GOLD, band) if face <= 0 else c
    sheet(b, lambda u, t: gown_p(phi_of(u), t) + Z * (0.03 * t * sin(phi_of(u) * 9) ** 2), 26, 22,
          lambda u, t: gown_w(phi_of(u), t, sfx), col, CLOTHM, th=0.007, size=(2.2, 1.6))

    # darker ragged overskirt on the hips
    def phi2(u):
        return radians(44) + (pi - radians(44)) * u

    def over_t(u, t):
        return t * (0.47 + 0.07 * sin(phi2(u) * 6 + 1) + 0.05 * sin(phi2(u) * 17))
    sheet(b, lambda u, t: gown_p(phi2(u), over_t(u, t), push=0.016 + 0.01 * t), 10, 22,
          lambda u, t: gown_w(phi2(u), over_t(u, t), sfx, hold=0.8),
          lambda u, t, face: mix(mix(RED_D, RED, 0.25 + 0.2 * sin(phi2(u) * 9) ** 2), BLK_D, 0.5 * ss(0.8, 1.0, t)), CLOTHM,
          th=0.007, size=(1.5, 0.6))
    # tassets: two black plates with gold rims on each hip
    for a, z, w, ln in ((radians(62), 1.07, 0.10, 0.15), (radians(100), 1.10, 0.085, 0.12)):
        t = (GZ0 - z) / (GZ0 - GZ1)
        p = gown_p(a, t, push=0.035)
        o = V((cos(a), sin(a), 0.25)).normalized()
        b.blob(p, perp(-Z, o) * ln, w, 0.025, 'pelvis', trim(BLK, 0.62), up=o, n=12, k=8, e=2.8, mat=ARMM)
        b.blob(p + o * 0.012, perp(-Z, o) * ln * 0.5, w * 0.45, 0.022, 'pelvis', GOLD, up=o, n=8, k=6, e=2.2, mat=GOLDM)

def build_tabard(b):
    b.side = 1
    T0, T1 = V((0.165, 0, 1.17)), V((0.235, 0, 0.30))
    bone('tab', T0, T1, 'pelvis')

    def tw(t, co):
        f = ss(1.15, 0.85, co.z)
        return [('pelvis', 1 - f), ('tab', f)]
    # crimson panel with a gold border and a gold lozenge, ending in a point
    b.tube([T0, T0.lerp(T1, 0.3) + X * 0.02, T0.lerp(T1, 0.7) + X * 0.01, T1, T1 + V((0.0, 0, -0.14))],
           [(0.085, 0.01), (0.095, 0.01), (0.11, 0.01), (0.115, 0.01), (0.004, 0.004)], tw,
           lambda t, th, co: mix(mix(RED, RED_D, 0.3 * sin(t * 9) ** 2), GOLD, max(ss(0.72, 0.86, abs(cos(th))), ss(0.05, 0.03, abs(t - 0.66)) * ss(0.3, 0.2, abs(cos(th))))),
           up=X, k=17, n=12, e=2.6, mat=CLOTHM, capk=1.0)
    # the black and gold plate hanging from the buckle over it
    b.tube([(0.185, 0, 1.19), (0.215, 0, 1.02), (0.228, 0, 0.84), (0.232, 0, 0.66)],
           [(0.075, 0.014), (0.085, 0.016), (0.065, 0.014), (0.004, 0.004)], tw, trim(BLK, 0.6), up=X, k=11, n=10, e=2.4, mat=ARMM, capk=1.5)
    gem(b, (0.232, 0, 1.0), (1, 0, 0.1), 0.03, tw)

# ------------------------------------------------------------------ wings
WR_ = V((-0.15, 0.12, 1.72))
WBODY = V((-0.19, 0.13, 1.30))

def _sweep(p):
    """Wing points are laid out spread straight to the side, then swept back about the root and drawn in a little."""
    q = Rz(radians(32)) @ (V((p[0], p[1] * 0.92, p[2])) - WR_)
    return WR_ + V((q.x, q.y, q.z * 0.93))

WE, WW = _sweep((-0.40, 0.48, 2.02)), _sweep((-0.42, 0.82, 2.52))
FING = [[WW] + [_sweep(p) for p in ((-0.47, 1.36, 2.16), (-0.52, 1.62, 1.62), (-0.55, 1.66, 1.10))],
        [WW] + [_sweep(p) for p in ((-0.50, 1.16, 1.80), (-0.56, 1.26, 1.20))],
        [WW] + [_sweep(p) for p in ((-0.50, 0.86, 1.90), (-0.55, 0.82, 1.36))]]

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2, w3 = 'wing1' + sfx, 'wing2' + sfx, 'wing3' + sfx
    bone(w1, WR_, WE, 'chest', s); bone(w2, WE, WW, w1, s); bone(w3, WW, FING[1][-1], w2, s)
    wcol = lambda t, th, co: mix(mix(WBONE, RED_D, 0.5), WBONE, ss(-0.3, 0.8, sin(th)))
    b.blob(WR_, (WE - WR_).normalized() * 0.08, 0.075, 0.075, 'chest', WBONE, n=10, mat=MEMBM)
    b.tube([WR_, WR_.lerp(WE, 0.5) + V((-0.02, 0, 0.03)), WE], [0.06, 0.052, 0.048], w1, wcol, k=9, n=10, mat=MEMBM)
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.058, 0.058, w2, WBONE, n=8, mat=MEMBM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.02, -0.03, 0.02)), WW], [0.05, 0.044, 0.045], w2, wcol, k=9, n=10, mat=MEMBM)
    b.blob(WW, (0, 0, 0.05), 0.06, 0.06, w2, WBONE, n=8, mat=MEMBM)
    # the great black thumb claw hooking up and out over the wrist
    b.spine(WW + V((0, 0, 0.02)), WW + V((0.03, 0.22, 0.22)), 0.055, w2, c0=BLK_L, c1=CLAW, mid=WW + V((0.02, 0.03, 0.16)), mat=HORNM)
    curves = []
    for i, f in enumerate(FING):
        fine = cr(f, 41)
        curves.append(fine)
        b.tube(f, [0.04, 0.032, 0.026, 0.016][:len(f) - 1] + [0.012], w3, wcol, k=25, n=8, mat=MEMBM, capk=1.0,
               mod=lambda t, th: 1 + 0.25 * ss(0.06, 0.0, abs(t - 0.5)))
        tip, d = fine[-1], (fine[-1] - fine[-3]).normalized()
        b.spine(tip - d * 0.02, tip + d * 0.22 + V((0, -0.05, 0)), 0.03, w3, c0=BLK_L, c1=CLAW, mid=tip + d * 0.12 + V((0, 0.015, 0)), mat=HORNM)
    # spur on the leading finger
    p = along(curves[0], 0.36)
    b.spine(p, p + V((0.02, 0.17, 0.12)), 0.035, w3, c0=BLK_L, c1=CLAW, mat=HORNM)
    inner = [WE, WBODY]
    back = V((-0.85, -0.53, 0))

    def memb(A, B, sag, scallop, t0=0.0):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            tt = tt * (1 - scallop * sin(pi * u) * tt)
            return along(A, tt).lerp(along(B, tt), u) + back * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.7 * abs(cos(pi * u)) ** 3 + 0.2 * sin(t * 9 + u * 5) ** 2)
        c = mix(c, RED_L, 0.25 * sin(pi * u) * ss(0.2, 0.9, t))
        return mix(c, MEMB_D, 0.35) if face < 0 else c       # the rear face is darker
    sheet(b, memb(curves[0], curves[1], 0.06, 0.16, 0.04), 10, 7, lambda u, t: w3, mcol, MEMBM, size=(0.6, 1.6))
    sheet(b, memb(curves[1], curves[2], 0.05, 0.15, 0.04), 10, 7, lambda u, t: w3, mcol, MEMBM, size=(0.5, 1.4))
    sheet(b, memb(curves[2], inner, 0.04, 0.12), 10, 8,
          lambda u, t: [(w3, (1 - u) * (1 - 0.5 * (1 - t))), (w2, (1 - u) * 0.5 * (1 - t)), (w1, u)], mcol, MEMBM, size=(0.8, 1.3))
    sheet(b, memb([WBODY, WR_], [WBODY, WE], 0.0, 0.0, 0.04), 4, 4, lambda u, t: w1, mcol, MEMBM, size=(0.5, 0.6))
    # red gems set in the membrane near the leading edge
    for (ci, t, u) in ((0, 0.42, 0.22), (0, 0.50, 0.62), (1, 0.45, 0.5)):
        A, B = curves[ci], (curves[ci + 1] if ci < 2 else inner)
        p = along(A, t).lerp(along(B, t), u) - back * 0.012
        gem(b, p, -back, 0.024, w3, along=(0, 0.3, 1))


def build(b):
    build_torso(b)
    build_head(b)
    build_tabard(b)
    for s in (1, -1):
        build_arm(b, s)
        build_shoulders(b, s)
        build_leg(b, s)
        build_gown(b, s)
        build_wing(b, s)
    build_mace(b)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((-0.10, 0, 0)), (0.95, 1.10), 0.55
CLODS = ['soil_clod1', 'soil_clod2', 'soil_clod3', 'soil_clod4']   # named to sort after 'pelvis': the exporter orders joints by name, and old joints must keep their index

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
    """The heap of earth the matriarch lies in and four clods she throws up, on bones of their own."""
    with extras(b):
        heap(b, 'soil', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=9)
        clods(b, CLODS, MOUND_C, 0.90, 0.085, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
STRIDE, DUTY = 0.32, 0.64

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(LEG_POLE.x, 0, LEG_POLE.z),
                 ph=ph, lift=0.07, s=s, droop=22) for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A regal gliding walk: short smooth steps under the gown, a small bob and hip sway, the gown's hem swinging
    from front to back behind the beat, wings and hair lagging, the mace held steady and the free hand poised."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(3.0) * cos(w)
    fk = {
        'pelvis': (Rz(-yaw) @ Rx(-d(2.0) * sin(w)), (0, 0.018 * sin(w), -0.03 - 0.008 * cos(2 * w - 0.3))),
        'spine': (Rz(yaw * 0.8) @ Rx(d(1.5) * sin(w)),),
        'chest': (Rz(yaw * 0.8) @ Rx(d(1.5) * sin(w)) @ Ry(d(1.0) * sin(2 * w - 0.3)),),
        'neck': (Rz(-0.3 * yaw),),
        'head': (Rz(-0.3 * yaw) @ Rx(-d(1.0) * sin(w)) @ Ry(d(1.2) * sin(2 * w - 1.2)),),
        'hair1': (Ry(d(3.0) * sin(2 * w - 1.6)) @ Rx(d(3.0) * sin(w - 1.0)),),
        'hair2': (Ry(d(5.0) * sin(2 * w - 2.4)) @ Rx(d(5.0) * sin(w - 1.8)),),
        'tab': (Ry(-d(4.0) + d(5.0) * sin(2 * w - 0.9)) @ Rx(d(4.0) * sin(w - 0.6)),),
        'gown_b': (Ry(-d(3.0) + d(3.5) * sin(2 * w - 2.6)) @ Rx(d(4.0) * sin(w - 2.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['gown_f' + sfx] = (Ry(d(5.0) * sin(w + o + 1.2) - d(1.0)) @ Rx(s * d(2.5) * sin(2 * w - 0.8)),)
        fk['gown_s' + sfx] = (Ry(d(3.5) * sin(w + o + 0.3) - d(2.0)) @ Rx(s * d(3.0) * sin(2 * w - 1.7) + d(3.0) * sin(w - 1.5)),)
        fk['uarm' + sfx] = (Ry(d(3.5 if s < 0 else 1.5) * s * cos(w)) @ Rx(s * d(1.0) * sin(2 * w)),)
        fk['farm' + sfx] = (Ry(d(3.0) * s * cos(w - 0.6) - d(2.0)),)
        fk['hand' + sfx] = (Ry(d(4.0) * s * cos(w - 1.2)),)
        fk['wing1' + sfx] = (Rx(s * d(3.0) * sin(2 * w - 1.0)) @ Rz(d(2.0) * sin(w - 0.9)),)
        fk['wing2' + sfx] = (Rx(s * d(4.0) * sin(2 * w - 1.8)) @ Rz(d(2.5) * sin(w - 1.6)),)
        fk['wing3' + sfx] = (Rx(s * d(5.0) * sin(2 * w - 2.6)) @ Rz(d(3.0) * sin(w - 2.3)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.01)), {}

FIRE = 10.0     # pose frame at which the talons leave the hand

def attack(f):
    """Blood Talons: she turns her right shoulder back and draws the clawed hand up behind her, wings folding in
    (frames 0-7), flings the hand forward and across with the wings flaring wide (8-10.5, the talons leave at 10),
    and settles back to the rest pose by 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    twist = c([(7, -24, 's'), (10.5, 20, 'i'), (14, 12, 'o')])
    fk = {
        'pelvis': (Rz(d(twist * 0.25)), (c([(7, -0.05, 's'), (10.5, 0.09, 'i'), (14, 0.06, 'o')]), 0,
                                         c([(7, -0.03, 's'), (10.5, -0.05, 'i'), (14, -0.04, 'o')]))),
        'spine': (Rz(d(twist * 0.35)) @ Ry(d(c([(7, -4, 's'), (10.5, 7, 'i'), (14, 4, 'o')]))),),
        'chest': (Rz(d(twist * 0.4)) @ Ry(d(c([(7, -6, 's'), (10.5, 9, 'i'), (14, 5, 'o')]))),),
        'neck': (Rz(d(-twist * 0.4)),),
        'head': (Rz(d(-twist * 0.45)) @ Ry(d(c([(7, -6, 's'), (10.5, 8, 'i'), (15, 2, 's')]))),),
        'hair1': (Ry(d(c([(7, -8, 's'), (11.5, 14, 'i'), (16, -5, 's')]))),),
        'hair2': (Ry(d(c([(8, -12, 's'), (12.5, 20, 'i'), (17, -7, 's')]))),),
        'tab': (Ry(d(c([(7, 8, 's'), (11.5, -14, 'i'), (16, 6, 's'), (20, -2, 's')]))),),
        'gown_b': (Ry(d(c([(8, 5, 's'), (12.5, -9, 'i'), (17, 4, 's')]))),),
        # the free right arm: back, up and out with the elbow bent, then thrown forward to shoulder height
        'uarm.R': (Rx(d(c([(7, -72, 's'), (10.5, -6, 'i'), (14, -5, 'o')]))) @ Ry(d(c([(7, 42, 's'), (10.5, -98, 'i'), (14, -84, 'o')]))),),
        'farm.R': (Rx(d(c([(7, -75, 's'), (10, 0, 'i')]))) @ Ry(d(c([(7, -20, 's'), (10.5, 14, 'i'), (14, 6, 'o')]))),),
        'hand.R': (Rx(d(c([(7, -25, 's'), (10, 0, 'i')]))) @ Ry(d(c([(7, -20, 's'), (10.5, 28, 'i'), (15, 6, 's')]))),),
        # the mace arm swings back as a counterweight
        'uarm.L': (Ry(d(c([(7, -12, 's'), (10.5, 22, 'i'), (14, 14, 'o')]))) @ Rx(d(c([(10.5, 8, 's'), (15, 4, 's')]))),),
        'farm.L': (Ry(d(c([(7, -10, 's'), (11, 12, 'i'), (15, 5, 'o')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['gown_f' + sfx] = (Ry(d(c([(7, 5, 's'), (11.5, -9, 'i'), (16, 4, 's')]))) @ Rz(d(c([(8, -5, 's'), (12, 6, 'i'), (17, -2, 's')]))),)
        fk['gown_s' + sfx] = (Ry(d(c([(7.5, 5, 's'), (12, -9, 'i'), (16.5, 4, 's')]))) @ Rz(d(c([(8.5, -7, 's'), (12.5, 8, 'i'), (17.5, -3, 's')]))),)
        fk['wing1' + sfx] = (Rx(s * d(c([(7, -8, 's'), (10.5, 11, 'i'), (15, 4, 's'), (19, -1, 's')])))
                             @ Rz(-s * d(c([(7, -10, 's'), (10.5, 24, 'i'), (15, 8, 's')]))),)
        fk['wing2' + sfx] = (Rx(s * d(c([(7.5, -10, 's'), (11, 9, 'i'), (16, 3, 's'), (20, -1, 's')]))),)
        fk['wing3' + sfx] = (Rx(s * d(c([(8, -14, 's'), (11.5, 13, 'i'), (16.5, -4, 's'), (21, 1, 's')])))
                             @ Rz(-s * d(c([(8, -12, 's'), (11.5, 16, 'i'), (17, -4, 's')]))),)
    scales = {'farm.R': 1 + c([(8, 0.0, 's'), (10, 0.25, 'i'), (12.5, 0.0, 'o')])}      # smear on the fling
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (1.0, 0.04, 0.03)
_shot = []

def _release():
    """Position of the right hand's claws and the throw direction when the talons leave (read once from the rig)."""
    if not _shot:
        fr = FIRE + 1
        bpy.context.scene.frame_set(int(fr), subframe=fr % 1)
        arm = bpy.data.objects['vampire_matriarchRig']
        pb = arm.pose.bones['hand.R']
        _shot.append((arm.matrix_world @ pb.tail.copy(), V((1, 0, -0.05)).normalized()))
    return _shot[0]

def talon(yaw, roll, h, back=0.0, speed=0.42, off=0.0):
    """One blade of a flying blood talon: a curved streak leaving the hand, `yaw` off the throw direction; `roll`
    tilts the blade about its flight line, h is its half height, `off` moves it across the fan."""
    def seg(fr):
        m, dr = _release()
        dr = (Rz(yaw) @ dr.to_4d()).to_3d().normalized()
        side = dr.cross(Z).normalized()
        upv = (side.cross(dr) * cos(roll) + side * sin(roll)).normalized()
        age = max(0.0, fr - (FIRE + 1))
        p = m + dr * (0.05 + speed * age) + side * off * min(1.0, age / 2)
        grow = min(1.0, 0.35 + age / 2.5)
        # a hooked claw: the bright tip leads low, the heel trails above it
        return p + upv * h * grow - dr * (0.10 + back) * grow, p + dr * 0.20 * grow - upv * h * 0.4 * grow
    return seg

def trails():
    f0 = FIRE + 1
    out = [dict(bone='farm.R', window=(f0 - 3.2, f0 + 2.5), reach=0.55, sparks=0.03, fade=5.0),
           dict(bone='hand.R', window=(f0 - 3.2, f0 + 2.5), reach=1.0, sparks=0, fade=5.0)]
    for yaw, roll in ((radians(15), radians(-28)), (0.0, 0.0), (radians(-15), radians(28))):
        out.append(dict(seg=talon(yaw, roll, 0.12), window=(f0 - 0.5, f0 + 8.0), reach=1.0, sparks=0.16, fade=1.7, spark_size=1.3))
        out.append(dict(seg=talon(yaw, roll + pi / 2, 0.03), window=(f0 - 0.5, f0 + 8.0), reach=1.0, sparks=0, fade=4.0))
    return out

def red_bloom(path):
    """The kit's bloom, limited to saturated red pixels: the stock one also blooms her pale skin and the gold trim
    and washes them out."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = a * np.clip((r - 0.80) / 0.18, 0, 1) * (np.maximum(g, bl) < 0.5 * r)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES, CAST_FRAMES = 48, 30

def idle(f):
    """Breathing loop from and to the rest pose: the chest rises, the head turns aside and back, hair and gown
    sway, the wings open a little and close, the free hand's claws flex. The feet stay planted."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)
    fk = {
        'pelvis': (Rz(d(1.0) * sin(w)), (0, 0, -0.010 * br)),
        'spine': (Ry(-d(1.2) * br),),
        'chest': (Ry(-d(1.8) * br),),
        'neck': (Rz(d(3.0) * osc(w, 0.8)),),
        'head': (Rz(d(6.0) * osc(w, 1.3)) @ Ry(d(1.5) * osc(2 * w, 0.5)),),
        'hair1': (Rx(d(2.5) * osc(w, 1.6)) @ Ry(d(2.0) * osc(2 * w, 1.0)),),
        'hair2': (Rx(d(4.0) * osc(w, 2.3)) @ Ry(d(3.0) * osc(2 * w, 1.8)),),
        'tab': (Ry(d(2.5) * osc(w, 1.0)),),
        'gown_b': (Ry(d(2.0) * osc(w, 1.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['gown_f' + sfx] = (Ry(d(1.5) * osc(w, 0.8 + o)),)
        fk['gown_s' + sfx] = (Ry(d(1.5) * osc(w, 1.3 + o)) @ Rx(s * d(1.5) * br),)
        fk['uarm' + sfx] = (Ry(d(2.0) * osc(w, o)),)
        fk['farm' + sfx] = (Ry(d(3.0) * osc(w, o + 0.7)),)
        fk['hand' + sfx] = (Ry(d(10.0 if s < 0 else 3.0) * (0.5 - 0.5 * cos(2 * w))),)
        fk['wing1' + sfx] = (Rz(-s * d(5.0) * br),)
        fk['wing2' + sfx] = (Rx(s * d(3.0) * osc(w, 0.7)),)
        fk['wing3' + sfx] = (Rx(s * d(4.0) * osc(w, 1.4)),)
    return fk, planted, {}

# ------------------------------------------------------------------ Cast: Inject Larva
REL = 10.5      # pose frame at which the glob leaves the mace
GLOB_TO, GLOB_FLIGHT = V((1.7, 0.15, 0.2)), 9.0
MACE_HEAD = MG + MD * 0.70

def cc(keys, f):
    return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f)

def cast(f):
    """Inject Larva: she leans back and thrusts the mace up and forward over her head while the wings spread wide
    (frames 0-9), jerks it forward so that a glowing glob is lobbed from its head (release at 10.5), holds, and
    settles into the rest pose at 30. The clawed right hand, which does the attack, stays low."""
    d = radians
    fk = {
        'pelvis': (Ry(d(cc([(9, -2, 's'), (11.5, 3, 'i'), (16, 1, 'o')], f))), (cc([(9, -0.03, 's'), (11.5, 0.04, 'i'), (16, 0.02, 'o')], f), 0,
                                                                                cc([(9, -0.02, 's'), (11.5, -0.04, 'i'), (16, -0.02, 'o')], f))),
        'spine': (Ry(d(cc([(9, -5, 's'), (11.5, 5, 'i'), (16, 2, 'o')], f))),),
        'chest': (Ry(d(cc([(9, -7, 's'), (11.5, 6, 'i'), (16, 3, 'o')], f))),),
        'neck': (Ry(d(cc([(9, -8, 's'), (12, -3, 's')], f))),),
        'head': (Ry(d(cc([(9, -12, 's'), (12, -4, 'i'), (18, 0, 's')], f))),),
        'hair1': (Ry(d(cc([(9, 8, 's'), (12.5, -10, 'i'), (18, 4, 's')], f))),),
        'hair2': (Ry(d(cc([(10, 12, 's'), (13.5, -14, 'i'), (19, 5, 's')], f))),),
        'tab': (Ry(d(cc([(9, -6, 's'), (12.5, 9, 'i'), (18, -3, 's')], f))),),
        'gown_b': (Ry(d(cc([(9, -4, 's'), (13, 6, 'i'), (19, -2, 's')], f))),),
        'uarm.L': (Ry(d(cc([(9, -118, 's'), (11.5, -96, 'i'), (17, -100, 'o'), (24, -30, 's')], f))) @ Rx(-d(cc([(9, 10, 's'), (17, 8, 's')], f))),),
        'farm.L': (Ry(d(cc([(9, -34, 's'), (11.5, 6, 'i'), (17, 0, 'o')], f))),),
        'hand.L': (Ry(d(cc([(9, -16, 's'), (11.5, 14, 'i'), (17, 4, 'o')], f))),),
        'uarm.R': (Rx(-d(cc([(9, 16, 's'), (12, 10, 's')], f))) @ Ry(d(cc([(9, 12, 's'), (12, 4, 's')], f))),),
        'farm.R': (Ry(d(cc([(9, -8, 's'), (12, 4, 's')], f))),),
        'hand.R': (Ry(d(cc([(9, -12, 's'), (12, 6, 's')], f))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['gown_f' + sfx] = (Ry(d(cc([(9, -4, 's'), (12.5, 6, 'i'), (18, -2, 's')], f))),)
        fk['gown_s' + sfx] = (Ry(d(cc([(9.5, -4, 's'), (13, 6, 'i'), (18.5, -2, 's')], f))),)
        fk['wing1' + sfx] = (Rz(-s * d(cc([(9, 20, 's'), (11.5, 28, 'i'), (17, 16, 'o')], f))) @ Rx(s * d(cc([(9, 6, 's'), (12, 10, 'i'), (18, 3, 's')], f))),)
        fk['wing2' + sfx] = (Rx(s * d(cc([(9.5, 6, 's'), (12, 10, 'i'), (18, 2, 's')], f))),)
        fk['wing3' + sfx] = (Rx(s * d(cc([(10, 8, 's'), (12.5, 13, 'i'), (19, -3, 's')], f))),)
    return fk, planted, {}

_glob = []

def glob(perp_, w):
    """One blade of the lobbed glob: it leaves the mace's head at the release and flies in an arc to the ground
    ahead (crossed wide blades are the glob, a narrow long-lived one its trail)."""
    def seg(fr):
        if not _glob:     # the first sample is taken at the release: remember where the mace's head is then
            arm = bpy.data.objects['vampire_matriarchRig']
            _glob.append(arm.matrix_world @ arm.pose.bones['hand.L'].matrix @ arm.data.bones['hand.L'].matrix_local.inverted() @ MACE_HEAD)
        u = max(0.0, min(1.0, (fr - (REL + 1)) / GLOB_FLIGHT))
        p = toss(_glob[0], GLOB_TO, 0.45, u)
        return p + V((0, perp_[0], perp_[1])) * w, p - V((0, perp_[0], perp_[1])) * w
    return seg

def cast_trails():
    f0 = REL + 1
    out = [dict(bone='hand.L', window=(4.0, f0 + 1.5), reach=0.9, sparks=0.04, fade=5.0)]
    for a in (0.0, pi / 2):
        out.append(dict(seg=glob((cos(a), sin(a)), 0.14), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0, fade=2.4))
    out.append(dict(seg=glob((0.7, 0.7), 0.05), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0.10, fade=7.0, spark_size=1.3))
    return out

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the matriarch has sunk straight down by SINK, head bowed: gown,
# legs, arms, mace and trunk are below the ground and only the crown with the horns and the upper parts of the two
# wings stand out of the heap, as in the artwork.
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES = 36, 30, 48
SINK = 1.68
CLOD_FROM = [MOUND_C + V((0.4 * cos(a), 0.45 * sin(a), 0.15)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, lift=0.0, pitch=0.0, yaw=0.0, churn=0.0, w=0.0, flare=0.0, head=(0.0, 0.0)):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). lift moves the body (not above the
    rest height while u = 0: the legs are nearly straight); pitch and yaw (degrees) turn it; churn (0..1) makes arms,
    legs and gown work with phase w; flare (degrees) spreads the wings; head = (pitch, yaw) of the head in degrees."""
    d = radians
    fk = {
        'pelvis': (Rz(d(yaw)) @ Ry(d(pitch)), (0, 0, lift - SINK * u)),
        'spine': (Ry(d(5.0 * u)),),
        'chest': (Ry(d(5.0 * u)),),
        'neck': (Ry(d(6.0 * u)),),
        'head': (Rz(d(head[1])) @ Ry(d(10.0 * u + head[0])),),
        'hair1': (Ry(d(6.0) * churn * sin(w - 1.0)),),
        'hair2': (Ry(d(9.0) * churn * sin(w - 1.8)),),
        'tab': (Ry(d(6.0) * churn * sin(w)),),
        'gown_b': (Ry(d(5.0) * churn * sin(w - 1.2)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['gown_f' + sfx] = (Ry(d(5.0) * churn * sin(w + o)),)
        fk['gown_s' + sfx] = (Ry(d(5.0) * churn * sin(w + o - 0.8)),)
        fk['uarm' + sfx] = (Ry(d(12.0) * churn * sin(w + o)) @ Rx(-s * d(8.0) * churn),)
        fk['farm' + sfx] = (Ry(d(-14.0) * churn * (0.5 + 0.5 * cos(w + o))),)
        fk['hand' + sfx] = (Ry(d(8.0) * churn * sin(w + o + 1.0)),)
        fk['wing1' + sfx] = (Rz(-s * d(flare - 10.0 * u)) @ Ry(-d(10.0 * u)),)
        fk['wing2' + sfx] = (Rx(s * d(0.4 * flare)),)
        fk['wing3' + sfx] = (Rx(s * d(0.6 * flare)),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        return V((0, 0, max(lift, 0.0) - SINK * u)) + churn * V((0.05 * sin(ph), 0, 0.07 * max(0.0, cos(ph)) * (1 - u))), 0.0
    return fk, foot, {}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is relative."""
    fk['soil'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['soil'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['soil'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: she crouches with the wings flared, then sinks into the ground, shaking, her gown and
    arms churning the earth, while the heap rises around her and clods fly; she ends in the burrowed pose."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (6, 1, 's'), (24, 1, 's'), (33, 0, 's')], f)
    brace = curve([(0, 0, 's'), (5, 1, 's'), (13, 0, 's')], f)
    lift = -0.08 * brace + curve([(26, 0, 's'), (30, -0.04, 's'), (ENTER_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 5)
    fk, foot, scales = burrowed(u, lift, pitch=4.0 * brace, yaw=5.0 * churn * sh, churn=churn, w=2 * pi * f / 6,
                                flare=16.0 * brace + 5.0 * churn * sh * u, head=(-6.0 * brace, -4.0 * churn * sh))
    earth(fk, scales, curve([(4, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 7 + 4.0 * i, 9, CLOD_FROM[i], apex=0.7 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the buried body heaves slowly, the horned head turns a little and the wings
    open slightly and fold again."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.018 * sin(w), flare=4.0 * (0.5 - 0.5 * cos(2 * w)),
                                head=(1.5 * osc(2 * w, 0.7), 5.0 * osc(w, 1.0)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, she rises out of it, shakes the earth off with spread
    wings while the soil spreads flat and vanishes, and settles in the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (12, 0, 's'), (18, 0, 's'), (23, -0.04, 's'), (LEAVE_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 4)
    fk, foot, scales = burrowed(u, lift, yaw=5.0 * shake * sh, churn=churn, w=2 * pi * f / 6,
                                flare=18.0 * curve([(6, 0, 's'), (16, 1, 's'), (LEAVE_FRAMES, 0, 's')], f) + 4.0 * shake * sh,
                                head=(-5.0 * shake, -4.0 * shake * sh))
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (16, 1.15, 's')], f)
    earth(fk, scales, g if f < 17 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (16, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.85 - 0.15 * (i % 2))
    return fk, foot, scales

UNIT = dict(
    slug='vampire_matriarch',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/vampire_matriarch_idle.png',
    describe='a tall horned vampire matriarch in black and gold spiked armour and a long crimson gown, with large spread dark red bat wings, holding a spiked mace',
    paint_style='pale grey skin, black hair, black plate armour with gold trim and red gems, crimson gown with gold embroidered hem, dark red leathery bat wings with black claws, curved tan ridged horns.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'wing'),
    legs=legs,
    frame=((-0.27, 0, 1.345), 2.69),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(cast)),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=FXC, trails=trails()), dict(clip='Cast', color=FXC, trails=cast_trails())],
)
run(UNIT, __file__)
