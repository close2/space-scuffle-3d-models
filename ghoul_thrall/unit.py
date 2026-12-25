"""Ghoul Thrall (nocturne_coven): a hunched ghoul on all fours with crystal shards growing from its back.
Run: ../kit/unit.sh ghoul_thrall stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ materials and colours
MATS = [
    dict(name='Flesh', rough=0.62, coat=0.12),
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.45),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.35, coat=0.4, tile=0.35),
    dict(name='Glow', color=L(1.0, 0.10, 0.08), emit=4.0, rough=0.3),
    dict(name='Leather', rough=0.6, coat=0.15),
    dict(name='Metal', rough=0.38, coat=0.2, metallic=0.8),
]
FLESHM, CLOTH, CRYSTAL, HORNM, GLOWM, LEATHER, METAL = range(7)

FLESH = L(0.74, 0.76, 0.72); FLESH_D = L(0.47, 0.50, 0.51); FLESH_L = L(0.87, 0.88, 0.83)
PINK = L(0.63, 0.50, 0.50)
RED = L(0.52, 0.15, 0.17); RED_D = L(0.30, 0.08, 0.10); RED_L = L(0.68, 0.26, 0.26)
LEATH = L(0.38, 0.26, 0.14); LEATH_D = L(0.22, 0.14, 0.08)
BONEC = L(0.88, 0.82, 0.62); TOOTH = L(0.92, 0.86, 0.55); CLAW = L(0.40, 0.32, 0.20)
STEEL = L(0.52, 0.54, 0.58); STEEL_D = L(0.24, 0.25, 0.29)
CRY = L(0.85, 0.06, 0.09); CRY_D = L(0.36, 0.01, 0.04); CRY_L = L(1.0, 0.36, 0.32)
WOOD = L(0.42, 0.28, 0.16)
Y = V((0, 1, 0)); X = V((1, 0, 0))

def flesh(dark=0.5):
    """Pale flesh, darker on the underside of the part."""
    return lambda t, th, co: mix(FLESH, FLESH_D, dark * ss(0.2, -0.8, sin(th)))

def cloth(t, th, co):
    return mix(mix(RED, RED_D, 0.5 + 0.5 * sin(t * 37 + th * 2)), RED_L, 0.35 * ss(0.5, 1.0, sin(th)))

def tatter(b, base, tip, w, bone, up, sag=0.0):
    """A torn strip of cloth hanging from base to a pointed tip."""
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.55) + V(up).normalized() * sag
    b.tube([base, base.lerp(mid, 0.6), mid, tip], [(w, 0.01), (w * 0.95, 0.01), (w * 0.7, 0.009), (0.004, 0.004)], bone,
           lambda t, th, co: mix(RED, RED_D, 0.25 + 0.6 * t), up=up, k=9, n=8, mat=CLOTH, capk=1.0)

def wrap(b, p0, p1, keys, t0, t1, bone, up, turns=5):
    """Cloth bandage wound around part of a limb segment."""
    ts = [t0 + (t1 - t0) * i / 20 for i in range(21)]
    b.tube([V(p0).lerp(V(p1), t) for t in ts], [keyed(keys, t) + V((0.012, 0.012)) for t in ts], bone,
           lambda t, th, co: mix(RED, RED_D, 0.5 + 0.5 * sin(t * turns * 2 * pi + th)), up=up, n=14, mat=CLOTH, capk=0.2,
           mod=lambda t, th: 1 + 0.06 * sin(t * turns * 2 * pi + th) ** 2)

def strap(b, p0, p1, keys, t, bone, up, buckle):
    """Leather strap with a steel buckle around a limb segment."""
    p0, p1 = V(p0), V(p1)
    d = (p1 - p0).normalized()
    c = p0.lerp(p1, t)
    r = keyed(keys, t) + V((0.022, 0.022))
    b.tube([c - d * 0.03, c + d * 0.03], [r, r], bone, mix(LEATH, LEATH_D, 0.2), up=up, n=14, mat=LEATHER, e=2.3, capk=0.1)
    bk = V(buckle).normalized()
    b.blob(c + bk * (max(r) + 0.004), d * 0.045, 0.04, 0.014, bone, STEEL, up=bk, e=5, mat=METAL, n=10, k=6)

# ------------------------------------------------------------------ torso
TP = [V((-0.64, 0, 0.86)), V((-0.40, 0, 0.93)), V((-0.12, 0, 1.05)), V((0.16, 0, 1.19)), V((0.42, 0, 1.26)), V((0.57, 0, 1.28))]
TR = [(0.17, 0.15), (0.215, 0.175), (0.18, 0.15), (0.29, 0.25), (0.33, 0.25), (0.19, 0.17)]
TFINE, RFINE = cr(TP, 101), cr(TR, 101)

def lift(x):
    """The side sheet has hips and, more so, shoulders higher than the first layout: torso parts are raised by this."""
    return 0.05 + 0.10 * ss(-0.7, 0.45, x)

def W(p):
    p = V(p)
    return V((p.x, p.y, p.z + lift(p.x)))

def tw(t, co):
    a, c = ss(-0.48, -0.26, co.x), ss(-0.04, 0.18, co.x)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def tframe(t):
    """Centre, axis, dorsal direction and radii of the torso at t."""
    i = max(1, min(99, int(t * 100)))
    tg = (TFINE[i + 1] - TFINE[i - 1]).normalized()
    return TFINE[i], tg, V((-tg.z, 0, tg.x)), RFINE[i]

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', W((-0.62, 0, 0.88)), W((-0.35, 0, 0.95)), 'root')
    bone('spine', W((-0.35, 0, 0.95)), W((0.08, 0, 1.14)), 'pelvis')
    bone('chest', W((0.08, 0, 1.14)), W((0.50, 0, 1.27)), 'spine')
    bone('neck', W((0.50, 0, 1.29)), (0.70, 0, 1.50), 'chest')

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.7, 0.2, sin(th)))
        ribs = ss(0.42, 0.52, t) * ss(0.86, 0.76, t) * ss(0.45, -0.3, sin(th))
        c = mix(c, FLESH_D, 0.6 * ribs * sin(t * pi * 22) ** 2)
        return mix(c, FLESH_L, 0.5 * ss(0.7, 1.0, sin(th)))

    def ribs(t, th):
        return 1 + 0.035 * ss(0.42, 0.52, t) * ss(0.86, 0.76, t) * ss(0.45, -0.3, sin(th)) * sin(t * pi * 22) ** 2
    b.tube(TP, TR, tw, col, k=45, n=24, e=2.2, mod=ribs, mat=FLESHM)
    # hump of the upper back, where the crystals break through
    b.blob((0.20, 0, 1.39), (0.22, 0, 0.05), 0.25, 0.13, 'chest',
           lambda t, th, co: mix(FLESH, PINK, 0.5 * ss(0.3, 1.0, sin(th))), n=18, k=10, e=2.2, mat=FLESHM)
    for s in (1, -1):
        b.side = s
        b.blob((0.26, 0.20, 1.36), (0.13, 0.05, 0.03), 0.11, 0.07, 'chest', FLESH_L, up=(0, 0.4, 1), n=10, k=7, mat=FLESHM)
        b.blob((0.36, 0.15, 1.03), (0.10, 0.02, 0.03), 0.13, 0.06, 'chest', FLESH, up=(0, 0.2, -1), n=10, k=7, mat=FLESHM)
    b.side = 1
    # vertebrae showing along the lower back
    for t in (0.06, 0.14, 0.22, 0.30, 0.38, 0.46):
        c, tg, up, r = tframe(t)
        b.blob(c + up * (r[1] - 0.005), tg * 0.035, 0.035, 0.03, tw, FLESH_L, up=up, n=8, k=6, mat=FLESHM)
    b.tube([(0.44, 0, 1.24), (0.58, 0, 1.31), (0.72, 0, 1.36)], [(0.17, 0.16), (0.135, 0.13), (0.12, 0.12)], 'neck',
           flesh(0.7), k=7, n=14, mat=FLESHM)
    # ragged collar and the rags hanging from it
    ts = [0.60 + 0.34 * i / 10 for i in range(11)]
    b.tube([tframe(t)[0] for t in ts], [tframe(t)[3] * 1.06 + V((0.01, 0.01)) for t in ts], 'chest', cloth, n=24, e=2.2,
           mat=CLOTH, capk=0.1, mod=lambda t, th: 1 + 0.02 * sin(th * 9 + t * 5))
    for s in (1, -1):
        b.side = s
        for y, x, ln in ((0.10, 0.34, 0.30), (0.24, 0.36, 0.22)):
            tatter(b, (x, y, 1.02 + 0.06 * (y > 0.2)), (x - 0.05, y * 0.9, 1.02 - ln), 0.07, 'chest', X)
        tatter(b, (0.10, 0.20, 1.40), (-0.16, 0.24, 1.26), 0.07, 'chest', (0, 0.5, 1), sag=0.02)
    b.side = 1
    tatter(b, (0.10, 0.0, 1.44), (-0.22, 0.03, 1.27), 0.08, 'chest', Z, sag=0.03)

def build_crystals(b):
    b.side = 1
    shards = [((0.18, 0.00, 1.46), (-0.22, 0.05, 1), 0.46, 0.080), ((0.31, 0.10, 1.45), (0.30, 0.30, 1), 0.34, 0.062),
              ((0.04, -0.10, 1.43), (-0.55, -0.30, 1), 0.38, 0.062), ((0.25, -0.13, 1.43), (0.10, -0.50, 1), 0.30, 0.052),
              ((0.06, 0.13, 1.43), (-0.30, 0.55, 1), 0.27, 0.050), ((-0.08, 0.02, 1.37), (-0.80, 0.10, 1), 0.25, 0.046),
              ((0.38, -0.03, 1.42), (0.60, -0.10, 1), 0.21, 0.042), ((0.12, 0.21, 1.37), (0.0, 1.0, 0.8), 0.15, 0.032),
              ((0.30, -0.22, 1.35), (0.2, -1.0, 0.7), 0.14, 0.030), ((-0.04, -0.17, 1.33), (-0.5, -1.0, 0.8), 0.13, 0.028)]
    for i, (base, d, ln, r) in enumerate(shards):
        base, d = V(base), V(d).normalized()

        def col(t, th, co, i=i):
            c = mix(CRY_D, CRY, ss(0.0, 0.5, t))
            c = mix(c, CRY_L, 0.6 * ss(0.6, 1.0, t) + 0.25 * max(0.0, cos(th * 3 + i)))
            return c
        b.tube([base - d * 0.06, base + d * ln * 0.12, base + d * ln * 0.68, base + d * ln],
               [r * 0.7, r, r * 0.92, 0.004], 'chest', col, n=6, mat=CRYSTAL, capk=0.2, up=d.orthogonal(), S=0.3)
        for f in b.charts[-1][2]:
            f.smooth = False   # facets
        # torn skin around the root
        b.blob(base - d * 0.03, d.orthogonal().normalized() * r * 1.5, r * 1.5, 0.03, 'chest', PINK, up=d, n=8, k=6, mat=FLESHM)

# ------------------------------------------------------------------ head
HD = V((0.96, 0, -0.28)).normalized()
HF = V((0.28, 0, 0.96)).normalized()
HC = V((0.86, 0, 1.52))
JAW_OPEN = radians(22)
JP = HC - HD * 0.02 - HF * 0.17
JD = HD * cos(JAW_OPEN) - HF * sin(JAW_OPEN)
JF = HF * cos(JAW_OPEN) + HD * sin(JAW_OPEN)
MUZZLE = HC + HD * 0.32 - HF * 0.10

def hp(along, up=0.0, side=0.0):
    return HC + HD * along + HF * up + Y * side

def build_head(b):
    b.side = 1
    bone('head', (0.70, 0, 1.50), HC + HD * 0.30, 'neck')
    bone('jaw', JP, JP + JD * 0.30, 'head')

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.5, 0.3, sin(th)))
        return mix(c, FLESH_L, 0.6 * ss(0.5, 1.0, sin(th)))
    # cranium, then the short upper jaw below and in front of it
    b.tube([hp(-0.215), hp(-0.13, 0.01), hp(-0.01, 0.015), hp(0.10, 0.0), hp(0.175, -0.03)],
           [(0.08, 0.08), (0.185, 0.18), (0.215, 0.205), (0.19, 0.175), (0.12, 0.10)], 'head', col,
           up=HF, k=18, n=20, e=2.15, mat=FLESHM, capk=0.3)
    b.tube([hp(0.06, -0.10), hp(0.18, -0.095), hp(0.27, -0.095), hp(0.325, -0.10)],
           [(0.13, 0.07), (0.13, 0.075), (0.115, 0.07), (0.085, 0.055)], 'head',
           lambda t, th, co: mix(FLESH, FLESH_D, 0.3 + 0.5 * ss(0.3, -0.6, sin(th))), up=HF, k=9, n=14, e=2.3, mat=FLESHM)
    # brow ridge, cheekbones, nose holes
    b.tube([hp(0.165, 0.075, -0.17), hp(0.215, 0.10, -0.06), hp(0.205, 0.085, 0), hp(0.215, 0.10, 0.06), hp(0.165, 0.075, 0.17)],
           [0.03, 0.042, 0.034, 0.042, 0.03], 'head', FLESH, k=11, n=8, mat=FLESHM, up=HF)
    for s in (1, -1):
        b.side = s
        b.blob(hp(0.19, -0.055, 0.135), HD * 0.08, 0.04, 0.04, 'head', FLESH_L, n=8, k=6, mat=FLESHM)
        b.blob(hp(0.33, -0.065, 0.026), HF * 0.03, 0.018, 0.014, 'head', L(0.12, 0.08, 0.08), up=HF, n=8, k=5, mat=CLOTH)
        # eye socket and glowing eye
        n = (HD * 0.9 + HF * 0.25 + Y * 0.35).normalized()
        e = hp(0.185, 0.02, 0.095)
        b.blob(e, n.cross(HF).normalized() * 0.07, 0.07, 0.035, 'head', L(0.14, 0.08, 0.08), up=n, n=12, k=8, mat=CLOTH)
        b.blob(e + n * 0.022, n.cross(HF).normalized() * 0.036, 0.036, 0.02, 'head', CRY, up=n, n=10, k=6, mat=GLOWM)
        # pointed ear
        b.tube([hp(0.0, -0.02, 0.19), hp(-0.08, 0.03, 0.26), hp(-0.20, 0.10, 0.31)], [(0.035, 0.015), (0.06, 0.014), (0.004, 0.004)],
               'head', lambda t, th, co: mix(PINK, FLESH, t), up=(1, 0.6, 0), k=8, n=8, mat=FLESHM, capk=1.0)
        # jaw hinge
        b.blob(JP + Y * 0.115 + HD * 0.02, HF * 0.08, 0.04, 0.05, 'head', FLESH_D, up=HD, n=8, k=6, mat=FLESHM)
        # upper teeth on an arc under the muzzle; the fourth is the fang
        for i, a in enumerate((9, 27, 45, 62, 80)):
            p = hp(0.205, -0.135) + HD * 0.105 * cos(radians(a)) + Y * 0.10 * sin(radians(a))
            ln = 0.10 if i == 2 else 0.055
            b.spine(p + HF * 0.02, p - HF * ln + HD * 0.01, 0.019 if i == 2 else 0.015, 'head', c0=TOOTH, c1=BONEC, mat=HORNM)
        # lower teeth
        for i, a in enumerate((12, 34, 55, 76)):
            p = JP + JD * 0.20 + JF * 0.02 + JD * 0.09 * cos(radians(a)) + Y * 0.085 * sin(radians(a))
            ln = 0.085 if i == 1 else 0.05
            b.spine(p - JF * 0.01, p + JF * ln, 0.017 if i == 1 else 0.014, 'jaw', c0=TOOTH, c1=BONEC, mat=HORNM)
    b.side = 1
    # dark mouth: roof on the skull, floor and tongue on the jaw
    b.blob(hp(0.14, -0.125), HD * 0.15, 0.10, 0.04, 'head', L(0.22, 0.04, 0.05), up=HF, n=10, k=7, mat=CLOTH)
    b.tube([JP - JD * 0.03, JP + JD * 0.10, JP + JD * 0.24, JP + JD * 0.31],
           [(0.125, 0.04), (0.125, 0.045), (0.105, 0.042), (0.06, 0.03)], 'jaw',
           lambda t, th, co: mix(mix(FLESH_D, FLESH, ss(0.3, -0.5, sin(th))), L(0.25, 0.05, 0.06), ss(0.5, 0.9, sin(th))),
           up=JF, k=10, n=14, e=2.4, mat=FLESHM)
    b.blob(JP + JD * 0.17 + JF * 0.04, JD * 0.10, 0.05, 0.02, 'jaw', L(0.55, 0.16, 0.18), up=JF, n=8, k=6, mat=CLOTH)

# ------------------------------------------------------------------ limbs
SH, WR, HT = V((0.44, 0.38, 1.35)), V((0.66, 0.44, 0.13)), V((0.93, 0.47, 0.04))
ARM_L, ARM_POLE = (0.73, 0.73), V((-1, 0.35, 0.3))
HP, AN, TOE = V((-0.55, 0.21, 0.93)), V((-0.74, 0.27, 0.13)), V((-0.43, 0.31, 0.04))
LEG_L, LEG_POLE = (0.54, 0.52), V((1, 0.25, 0.1))

def digits(b, wrist, tip, bone, offs, ln, r, thumb=False):
    """Palm or sole plus clawed fingers or toes lying on the ground, from the wrist toward tip."""
    fwd = V((tip.x - wrist.x, tip.y - wrist.y, 0)).normalized()
    sd = Z.cross(fwd)
    b.blob(wrist + fwd * 0.09 - Z * 0.035, fwd * 0.12, r * 2.6, 0.05, bone, lambda t, th, co: mix(FLESH, PINK, 0.3 + 0.5 * t),
           n=12, k=8, mat=FLESHM)
    todo = [(o, o * 0.22, ln * (1 - 0.12 * abs(o))) for o in offs]
    if thumb:
        todo.append((-2.6, -0.9, ln * 0.7))
    for o, yaw, l in todo:
        d = (fwd * cos(yaw) + sd * sin(yaw)).normalized()
        base = wrist + fwd * (0.15 if abs(o) < 2 else 0.05) + sd * o * r * 1.25
        base.z = 0.075
        tipp = base + d * l
        tipp.z = 0.03
        b.tube([base, base + d * l * 0.5 + Z * 0.035, tipp], [r, r * 0.95, r * 0.7], bone,
               lambda t, th, co: mix(FLESH, PINK, 0.4 + 0.5 * t), k=7, n=8, mat=FLESHM)
        end = tipp + d * 0.10
        end.z = 0.004
        b.spine(tipp - d * 0.02 + Z * 0.006, end, r * 0.72, bone, c0=CLAW, c1=BONEC, mid=tipp + d * 0.045 + Z * 0.022, mat=HORNM)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    EL, _ = ik2(SH, WR, ARM_L[0], ARM_L[1], ARM_POLE)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HT, fa, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    b.blob(SH + V((-0.03, -0.03, 0.02)), (0.02, 0.05, 0.10), 0.16, 0.17, ua,
           lambda t, th, co: mix(FLESH, FLESH_L, 0.5 * t), up=X, n=14, k=9, mat=FLESHM)
    uk = [(0, (0.12, 0.12)), (0.35, (0.125, 0.135)), (0.8, (0.085, 0.09)), (1, (0.08, 0.08))]
    b.seg(SH, EL, uk, 12, ua, flesh(0.6), up=nrm, n=14, mat=FLESHM)
    b.blob(EL, (EL - SH).normalized() * 0.07, 0.082, 0.082, fa, FLESH_D, up=nrm, n=10, mat=FLESHM)
    fk = [(0, (0.085, 0.085)), (0.25, (0.115, 0.11)), (0.7, (0.09, 0.085)), (1, (0.07, 0.06))]
    b.seg(EL, WR, fk, 12, fa, flesh(0.6), up=nrm, n=14, mat=FLESHM)
    wrap(b, EL, WR, fk, 0.42, 0.97, fa, nrm)
    strap(b, EL, WR, fk, 0.62, fa, nrm, (0.5, 1, 0))
    fd = (WR - EL).normalized()
    tatter(b, EL.lerp(WR, 0.45) - X * 0.09, EL.lerp(WR, 0.45) + V((-0.26, 0.02, -0.10)), 0.045, fa, nrm)
    b.blob(WR, fd * 0.05, 0.07, 0.06, ha, PINK, up=nrm, n=10, mat=FLESHM)
    digits(b, WR, HT, ha, (-1.5, -0.5, 0.5, 1.5), 0.17, 0.026, thumb=True)
    if s < 0:   # the rag over the right shoulder
        b.blob(SH + V((-0.04, -0.01, 0.05)), (0.03, 0.06, 0.09), 0.18, 0.19, ua, cloth, up=X, n=14, k=9, mat=CLOTH)
        tatter(b, SH + V((0.02, 0.14, -0.08)), SH + V((0.0, 0.17, -0.36)), 0.07, ua, Y)
        tatter(b, SH + V((-0.12, 0.10, -0.08)), SH + V((-0.20, 0.12, -0.30)), 0.06, ua, Y)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    b.blob(HP + V((-0.03, -0.02, 0.0)), (0.05, 0, 0.09), 0.15, 0.15, th_, flesh(0.5), up=Y, n=12, k=8, mat=FLESHM)
    tk = [(0, (0.135, 0.14)), (0.35, (0.13, 0.14)), (1, (0.09, 0.09))]
    b.seg(HP, KN, tk, 12, th_, flesh(0.6), up=nrm, n=14, mat=FLESHM)
    if s > 0:
        wrap(b, HP, KN, tk, 0.45, 0.72, th_, nrm, turns=3)
    b.blob(KN, (KN - HP).normalized() * 0.07, 0.09, 0.095, sh_, FLESH_L, up=nrm, n=10, mat=FLESHM)
    sk = [(0, (0.09, 0.09)), (0.3, (0.095, 0.11)), (1, (0.062, 0.062))]
    b.seg(KN, AN, sk, 12, sh_, flesh(0.6), up=nrm, n=12, mat=FLESHM)
    wrap(b, KN, AN, sk, 0.38, 1.0, sh_, nrm)
    tatter(b, KN.lerp(AN, 0.4) - X * 0.09, KN.lerp(AN, 0.4) + V((-0.24, 0.02, -0.02)), 0.04, sh_, nrm)
    # heel, wrapped instep and toes
    b.blob(AN + V((-0.03, 0, -0.06)), (0.07, 0, -0.02), 0.06, 0.065, ft, PINK, n=10, mat=FLESHM)
    b.tube([AN + V((0.0, 0, 0.0)), AN.lerp(TOE, 0.45) + Z * 0.0], [(0.07, 0.07), (0.085, 0.05)], ft,
           lambda t, th, co: mix(RED, RED_D, 0.5 + 0.5 * sin(t * 14 + th)), n=12, mat=CLOTH, k=6)
    fwd = TOE - AN
    digits(b, AN + V((fwd.x, fwd.y, 0)) * 0.25, TOE, ft, (-1.2, 0, 1.2), 0.13, 0.03)

# ------------------------------------------------------------------ gear
def build_gear(b):
    b.side = 1
    c, tg, up, r = tframe(0.19)
    b.tube([c - tg * 0.04, c + tg * 0.04], [r * 1.07 + V((0.012, 0.012))] * 2, tw, mix(LEATH, LEATH_D, 0.3), n=24, e=2.2,
           mat=LEATHER, capk=0.1)
    for y in (0.0, 0.215, -0.215):   # buckles: under the belly and on both hips
        d = (Y * (1 if y > 0 else -1) if y else -up)
        p = c + d * ((r[0] if y else r[1]) * 1.07 + 0.016)
        b.blob(p, (Z if y else Y) * 0.05, 0.045, 0.014, 'pelvis', STEEL, up=d, e=5, mat=METAL, n=10, k=6)
    # two bones dangling from the right hip
    for x, ln, yy in ((-0.30, 0.24, -0.25), (-0.40, 0.20, -0.255)):
        p = V((x, yy, 0.90))
        b.tube([p, p - Z * 0.03, p - Z * ln * 0.5, p - Z * (ln - 0.03), p - Z * ln], [0.03, 0.017, 0.015, 0.017, 0.03], 'bones',
               BONEC, k=13, n=8, mat=HORNM, up=X)
        b.tube([p + Z * 0.05, p - Z * 0.01], [0.008, 0.008], 'bones', LEATH_D, n=6, mat=LEATHER)
    bone('bones', W((-0.35, -0.25, 0.95)), W((-0.35, -0.25, 0.70)), 'pelvis')
    # loincloth: a long front flap under the belly and a shorter one behind
    bone('cloth_f1', W((-0.36, 0, 0.78)), W((-0.34, 0, 0.52)), 'pelvis')
    bone('cloth_f2', W((-0.34, 0, 0.52)), W((-0.32, 0, 0.24)), 'cloth_f1')
    bone('cloth_b', W((-0.70, 0, 0.96)), W((-0.90, 0, 0.45)), 'pelvis')

    def fw(t, co):
        w = ss(0.58, 0.46, co.z)
        return [('cloth_f1', 1 - w), ('cloth_f2', w)]
    b.tube([(-0.36, 0, 0.80), (-0.35, 0, 0.62), (-0.335, 0, 0.44), (-0.325, 0, 0.32)],
           [(0.17, 0.014), (0.16, 0.014), (0.14, 0.012), (0.12, 0.01)], fw, cloth, up=X, k=14, n=12, mat=CLOTH, e=3)
    for y, z in ((0.07, 0.14), (-0.06, 0.20), (0.0, 0.24)):
        tatter(b, (-0.325, y, 0.34), (-0.32, y * 1.2, z), 0.045, 'cloth_f2', X)
    b.tube([(-0.36, 0, 0.72), (-0.35, 0, 0.60)], [(0.035, 0.012), (0.03, 0.012)], 'cloth_f1', LEATH, up=X, n=8, mat=LEATHER)
    b.blob((-0.335, 0, 0.57), (0, 0, 0.03), 0.028, 0.012, 'cloth_f1', STEEL, up=X, e=4, mat=METAL, n=8, k=5)
    b.tube([(-0.69, 0, 0.98), (-0.83, 0, 0.82), (-0.88, 0, 0.62)], [(0.17, 0.014), (0.17, 0.014), (0.13, 0.01)],
           'cloth_b', cloth, up=X, k=10, n=12, mat=CLOTH, e=3)
    for y, z in ((0.08, 0.42), (-0.07, 0.36), (0.0, 0.48)):
        tatter(b, (-0.88, y, 0.64), (-0.91, y * 1.2, z), 0.05, 'cloth_b', X)
    for s in (1, -1):
        b.side = s
        tatter(b, (-0.42, 0.22, 0.92), (-0.50, 0.30, 0.60), 0.07, 'pelvis', Y)
        tatter(b, (-0.56, 0.20, 0.95), (-0.68, 0.27, 0.66), 0.06, 'pelvis', Y)
    b.side = 1
    # pickaxe carried across the back, its head behind the hips
    A, B = V((-0.74, -0.13, 1.06)), V((0.00, -0.30, 1.33))
    hd = (B - A).normalized()
    b.tube([A - hd * 0.06, B], [0.03, 0.026], 'spine', lambda t, th, co: mix(WOOD, LEATH_D, 0.4 * sin(t * 40) ** 2),
           n=8, mat=LEATHER, k=6)
    b.tube([A.lerp(B, 0.72), A.lerp(B, 0.95)], [0.033, 0.033], 'spine', cloth, n=8, mat=CLOTH, k=5)
    b.tube([A + V((0.03, -0.40, -0.16)), A + V((0.0, -0.20, -0.03)), A, A + V((0.0, 0.20, -0.02)), A + V((0.03, 0.36, -0.12))],
           [(0.008, 0.008), (0.035, 0.03), (0.05, 0.04), (0.035, 0.03), (0.008, 0.008)], 'spine',
           lambda t, th, co: mix(STEEL_D, STEEL, abs(2 * t - 1)), k=17, n=8, e=4, mat=METAL, up=hd, capk=1.5)
    b.tube([A.lerp(B, 0.30) + V((0, 0.02, 0.04)), A.lerp(B, 0.30) + V((0, -0.02, -0.10))], [0.016, 0.016], 'spine', LEATH,
           n=6, mat=LEATHER)


def build(b):
    plain = b.vert
    b.vert = lambda co, color, bone_, t: plain(W(co), color, bone_, t)
    build_torso(b)
    build_crystals(b)
    build_gear(b)
    b.vert = plain
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.56, 0.58
PHASE = {('arm', 1): 0.0, ('leg', -1): 0.06, ('arm', -1): 0.5, ('leg', 1): 0.56}   # diagonal pairs together

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        names, pole, lift, droop = ((('uarm', 'farm', 'hand'), ARM_POLE, 0.20, 35) if kind == 'arm'
                                    else (('thigh', 'shin', 'foot'), LEG_POLE, 0.15, 40))
        out.append(dict(bones=tuple(n + sfx for n in names), pole=(pole.x, pole.y * s, pole.z), ph=ph, lift=lift, s=s,
                        droop=droop))
    return out

def walk(f):
    """A loping walk on all fours: diagonal pairs step together, the shoulders dip onto the planted hand, the hips
    sway the other way, the head stays level and the rags lag behind."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(4.0) * sin(w)
    fk = {
        'pelvis': (Rz(-yaw) @ Rx(d(3.5) * sin(w + 0.4)), (0, 0.02 * sin(w), 0.03 * cos(2 * w + 0.5) - 0.01)),
        'spine': (Rz(yaw) @ Ry(d(2.0) * sin(2 * w + 0.3)),),
        'chest': (Rz(yaw) @ Rx(-d(5.0) * sin(w + 0.4)) @ Ry(d(2.5) * sin(2 * w - 0.5)),),
        'neck': (Rz(-0.7 * yaw) @ Ry(-d(3.0) * sin(2 * w - 0.9)),),
        'head': (Rz(-0.5 * yaw) @ Rx(d(4.0) * sin(w + 0.4)) @ Ry(d(3.5) * sin(2 * w - 1.6)),),
        'jaw': (Ry(d(5.0) * sin(2 * w - 2.2)),),
        'cloth_f1': (Ry(d(9.0) * sin(2 * w - 1.2) + d(6.0)) @ Rx(d(5.0) * sin(w - 0.6)),),
        'cloth_f2': (Ry(d(11.0) * sin(2 * w - 2.2) + d(6.0)) @ Rx(d(7.0) * sin(w - 1.4)),),
        'cloth_b': (Ry(d(8.0) * sin(2 * w - 1.5) + d(8.0)) @ Rx(d(6.0) * sin(w - 1.0)),),
        'bones': (Ry(d(12.0) * sin(2 * w - 1.4)) @ Rx(d(6.0) * sin(w - 0.8)),),
    }
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def attack(f):
    """Gnawing Bite: the ghoul sinks back and rears its head with the jaw dropping wide (frames 0-6), lunges head and
    shoulders forward (7-10), the jaw snaps shut at 11, then it settles back into the rest pose by 24. Hands and
    feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'pelvis': (Ry(d(c([(6, -4, 's'), (10, 5, 'i'), (14, 3, 'o')]))),
                   (c([(6, -0.12, 's'), (10, 0.17, 'i'), (14, 0.12, 'o')]), 0, c([(6, -0.05, 's'), (10, -0.02, 'i'), (14, -0.02, 'o')]))),
        'spine': (Ry(d(c([(6, -6, 's'), (10, 7, 'i'), (14, 4, 'o')]))),),
        'chest': (Ry(d(c([(6, -9, 's'), (10, 11, 'i'), (14, 7, 'o')]))), (c([(6, -0.04, 's'), (10, 0.10, 'i'), (14, 0.07, 'o')]), 0, 0)),
        'neck': (Ry(d(c([(6, -20, 's'), (10, 6, 'i'), (14, 4, 'o')]))),),
        'head': (Ry(d(c([(6, -24, 's'), (9, -14, 's'), (11, 10, 'i'), (15, 5, 'o')]))),),
        'jaw': (Ry(d(c([(6, 36, 's'), (9.5, 42, 's'), (11, -21, 'i'), (16, -17, 's')]))),),
        'cloth_f1': (Ry(d(c([(6, -10, 's'), (11, 16, 'i'), (16, -6, 's')]))),),
        'cloth_f2': (Ry(d(c([(7, -14, 's'), (12, 22, 'i'), (17, -8, 's')]))),),
        'cloth_b': (Ry(d(c([(6, -8, 's'), (11, 20, 'i'), (16, -6, 's')]))),),
        'bones': (Ry(d(c([(6, -14, 's'), (11, 24, 'i'), (16, -10, 's'), (20, 4, 's')]))),),
    }
    scales = {'neck': 1 + c([(7, 0.0, 's'), (10, 0.45, 'i'), (13, 0.0, 'o')])}   # the neck stretches into the bite
    return fk, planted, scales

def _bone_point(name, p):
    """World position, in the current frame, of a rest-pose point carried by a bone."""
    arm = bpy.data.objects['ghoul_thrallRig']
    return arm.matrix_world @ arm.pose.bones[name].matrix @ arm.data.bones[name].matrix_local.inverted() @ V(p)

def upper_teeth(frame):
    return _bone_point('head', hp(0.10, -0.14)), _bone_point('head', hp(0.33, -0.17))

def lower_teeth(frame):
    return _bone_point('jaw', JP + JD * 0.06 + JF * 0.05), _bone_point('jaw', JP + JD * 0.31 + JF * 0.07)


UNIT = dict(
    slug='ghoul_thrall',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/ghoul_thrall_idle.png',
    describe='a hunched pale grey ghoul with red crystal shards growing from its back, torn crimson rags, a belt with bones and a pickaxe',   # the sheets were asked for with: here crouched down on all fours, the pickaxe strapped across its back,
    paint_style='pale grey dead flesh with painted muscle shading and scars, torn crimson cloth wraps, brown leather straps with steel buckles, glowing red crystals and eyes.',
    materials=MATS,
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    # the glow follows the crystals and eyes of the keyframe, which are blood red (the catalog text says cyan)
    fx=dict(clip='Attack', color=(1.0, 0.07, 0.05),
            trails=[dict(seg=upper_teeth, window=(7.5, 13.0), reach=0.9, sparks=0.03),
                    dict(seg=lower_teeth, window=(9.5, 13.0), reach=0.9, sparks=0.03)]),
)
run(UNIT, __file__)
