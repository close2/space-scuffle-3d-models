"""Plague Mortar (necro_mortar, Nocturne Coven): a sprawling four-legged skeleton beast carrying a bone-and-iron
cannon whose muzzle is a fanged skull. Run: ../kit/unit.sh necro_mortar stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ colours and materials
IVORY = L(0.86, 0.78, 0.56); BONE = L(0.74, 0.65, 0.42); BONE_D = L(0.44, 0.35, 0.20)
RED = L(0.50, 0.13, 0.13); RED_L = L(0.64, 0.22, 0.20); RED_D = L(0.28, 0.07, 0.08)
IRON = L(0.33, 0.34, 0.38); IRON_L = L(0.58, 0.60, 0.64); IRON_D = L(0.17, 0.17, 0.20)
WOOD = L(0.42, 0.28, 0.17); WOOD_L = L(0.55, 0.40, 0.24); WOOD_D = L(0.22, 0.14, 0.09)
VOID = L(0.10, 0.06, 0.06)
EMBER = L(1.0, 0.12, 0.06)
SHELL = (1.0, 0.10, 0.02)   # linear: the red glow of the muzzle in the game's picture
MATS = [
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Wood', rough=0.8, coat=0.0),
    dict(name='Glow', color=EMBER, emit=4.0, rough=0.3),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.75),
    dict(name='Leather', rough=0.7, coat=0.1),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Hollow', rough=0.7, coat=0.0, emit=0.45, paint=False),   # the glowing bore
] + EARTH_MATS
MBONE, WOODM, GLOWM, IRONM, LEATH, HORNM, HOLLOW = range(7)
EARTH = (7, 8, 9)

def bcol(t, th, co):
    """Aged bone: ivory on top, brown underneath and at the joints."""
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    c = mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.55)
    return mix(c, BONE_D, max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)) * 0.45)

def icol(t, th, co):
    """Dark iron with lighter edges."""
    return mix(mix(IRON, IRON_D, 0.5 * ss(0.3, 0.0, abs(cos(th)))), IRON_L, ss(0.75, 0.97, abs(cos(th))) * 0.7)

def lcol(t, th, co):
    return mix(mix(RED, RED_L, ss(0.0, 1.0, sin(th)) * 0.6), RED_D, 0.5 * sin(t * pi * 3) ** 2)

def long_bone(b, p0, p1, r, bone_, knob=1.7, n=10, up=None, k=12):
    """A limb bone: thin shaft, knobby ends."""
    keys = [(0, (r * knob * 0.8,) * 2), (0.07, (r * knob,) * 2), (0.24, (r,) * 2), (0.76, (r * 0.95,) * 2),
            (0.93, (r * knob,) * 2), (1, (r * knob * 0.8,) * 2)]
    b.seg(p0, p1, keys, k, bone_, bcol, n=n, up=up, capk=0.8)

def spike(b, p, d, ln, r, bone_):
    p, d = V(p), V(d).normalized()
    b.spine(p - d * r * 0.4, p + d * ln, r, bone_, c0=IRON, c1=IRON_L, mat=IRONM)

def rune(b, c, nrm, along, bone_, seed):
    """A small glowing sign of two or three strokes on a surface."""
    c, nrm, along = V(c), V(nrm).normalized(), V(along).normalized()
    across = nrm.cross(along)
    for i in range(2 + seed % 2):
        a = 0.9 * sin(seed * 2.3 + i * 2.1)
        d = along * cos(a) + across * sin(a)
        o = along * 0.018 * (i - 1) + across * 0.012 * sin(seed + i * 1.7)
        b.blob(c + o + nrm * 0.004, d * 0.028, 0.009, 0.006, bone_, EMBER, up=nrm, n=6, k=5, mat=GLOWM)

class scaled:
    """with scaled(b, pivot, k): everything built inside is enlarged about the pivot."""
    def __init__(self, b, pivot, k):
        self.b, self.p, self.k = b, V(pivot), k
    def __enter__(self):
        orig, p, k = self.b.vert, self.p, self.k
        self.b.vert = lambda co, color, bone, t: orig(p + (co - p) * k, color, bone, t)
    def __exit__(self, *a):
        del self.b.vert

def skull(b, C, F, U, k, hb, jb=None):
    """A human skull centred on C, looking along F, crown toward U, k times life size (cranium radius 0.14).
    hb: bone of the skull, jb: bone of the lower jaw (None: no lower jaw)."""
    C, F, U = V(C), V(F).normalized(), V(U).normalized()
    at = lambda f, u, y=0.0: C + F * f + U * u + V((0, y, 0))
    JP = C - F * 0.02 - U * 0.085
    with scaled(b, C, k):
        b.side = 1
        b.blob(C + U * 0.02, F * 0.17, 0.135, 0.145, hb, bcol, up=U, n=18, k=12, e=2.2)
        b.blob(at(0.125, 0.035), V((0, 0.115, 0)), 0.04, 0.035, hb, mix(BONE, IVORY, 0.6), up=U, e=2.4, k=8)
        b.blob(at(0.115, -0.085), F * 0.065, 0.082, 0.045, hb, bcol, up=U, e=2.5, k=8, n=14)
        b.blob(at(0.165, -0.03), U * 0.03 + F * 0.01, 0.022, 0.02, hb, VOID, up=F, k=6, n=8)       # nose hole
        for s in (1, -1):
            b.side = s
            ey = at(0.122, -0.012, 0.062)
            b.blob(ey, V((0, 0.045, 0.004)), 0.036, 0.034, hb, VOID, up=F, k=8, n=12)
            b.blob(ey + F * 0.024, V((0, 0.027, 0.003)), 0.022, 0.022, hb, EMBER, up=F, k=6, n=10, mat=GLOWM)
            # angry brow ridge slanting down to the nose
            b.tube([at(0.15, 0.03, 0.015), at(0.155, 0.045, 0.07), at(0.12, 0.05, 0.12)], [0.014, 0.02, 0.012], hb,
                   mix(BONE, IVORY, 0.5), k=6, n=6)
            b.tube([at(0.13, -0.05, 0.10), at(0.02, -0.05, 0.135), at(-0.06, -0.03, 0.12)], [0.022, 0.018, 0.015], hb, bcol, k=6, n=7)
            for i, (y, ln) in enumerate(((0.012, 0.035), (0.034, 0.033), (0.055, 0.06), (0.07, 0.03), (0.078, 0.028))):
                f = 0.178 - y * y * 9 - (0.03 * (i - 2) if i > 2 else 0)
                p = at(f, -0.115, y)
                b.spine(p + U * 0.02, p - U * ln, 0.014, hb, c0=IVORY, c1=IVORY, mat=MBONE)
            if jb:
                jd = (F * 0.17 - U * 0.095).normalized()
                ju = U - jd * U.dot(jd)
                ju.normalize()
                b.tube([JP + V((0, 0.105, 0)) + U * 0.03, JP + V((0, 0.10, 0)) - U * 0.02, JP + jd * 0.10 + V((0, 0.075, 0)),
                        JP + jd * 0.17 + V((0, 0.03, 0)), JP + jd * 0.18], [0.02, 0.026, 0.024, 0.026, 0.026], jb, bcol, k=10, n=8, up=ju)
                for i, (y, ln) in enumerate(((0.014, 0.03), (0.036, 0.05), (0.056, 0.028), (0.068, 0.026))):
                    p = JP + jd * (0.175 - y * y * 9 - (0.03 * (i - 1) if i > 1 else 0)) + V((0, y, 0))
                    b.spine(p - ju * 0.01, p + ju * ln, 0.013, jb, c0=IVORY, c1=IVORY, mat=MBONE)
                # iron jaw guard with spikes
                b.tube([JP + jd * 0.03 + V((0, 0.10, 0)) - ju * 0.03, JP + jd * 0.12 + V((0, 0.075, 0)) - ju * 0.035,
                        JP + jd * 0.19 + V((0, 0.02, 0)) - ju * 0.035], [(0.02, 0.028), (0.02, 0.03), (0.02, 0.03)], jb, icol,
                       k=7, n=8, up=ju, e=4, mat=IRONM)
                for f_, y in ((0.05, 0.10), (0.12, 0.085), (0.18, 0.04)):
                    p = JP + jd * f_ + V((0, y, 0)) - ju * 0.05
                    spike(b, p, -ju + jd * 0.5 + V((0, y * 4, 0)), 0.05, 0.014, jb)
        b.side = 1
    return C + (JP - C) * k

# ------------------------------------------------------------------ torso
SPINE = [V((-0.80, 0, 0.60)), V((-0.30, 0, 0.69)), V((0.20, 0, 0.70)), V((0.54, 0, 0.64))]
HC = V((1.06, 0, 0.60))                # centre of the head skull
HF = V((1.0, 0, 0.10)).normalized()
HU = V((-HF.z, 0, HF.x))
HK = 1.75

def beads(nb):
    return lambda t, th: 0.78 + 0.42 * sin(t * pi * nb) ** 2

def vcol(nb):
    return lambda t, th, co: mix(BONE_D, mix(BONE, IVORY, 0.5), sin(t * pi * nb) ** 2)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.5, 0, 0.66), (0.1, 0, 0.70), 'root')
    b.tube(SPINE, [0.075, 0.07, 0.07, 0.06], 'body', vcol(14), up=Z, k=99, n=10, mod=beads(14))
    for x, ln in ((0.10, 0.17), (0.24, 0.19), (0.38, 0.17), (0.50, 0.12)):
        b.spine((x, 0, 0.74), (x - 0.07, 0, 0.74 + ln), 0.04, 'body', c0=BONE, c1=IVORY, mat=HORNM)
    # the dark inside of the rib cage, ribs, breast bone
    b.blob((0.13, 0, 0.49), (0.36, 0, 0), 0.24, 0.16, 'body', VOID, e=2.3, n=16, k=10)
    b.tube([(-0.22, 0, 0.30), (0.15, 0, 0.26), (0.50, 0, 0.30)], [(0.045, 0.022), (0.06, 0.025), (0.05, 0.022)], 'body', bcol, k=8, n=8, e=2.5)
    W = (0.23, 0.28, 0.31, 0.325, 0.32, 0.29, 0.25)
    for s in (1, -1):
        b.side = s
        for i, w in enumerate(W):
            x = -0.22 + i * 0.115
            zt = 0.69 - 0.02 * (i == 6)
            pts = [V((x, 0.03, zt)), V((x - 0.01, w * 0.8, zt - 0.02)), V((x - 0.04, w, 0.50)), V((x - 0.03, w * 0.65, 0.34)),
                   V((x + 0.02, 0.04, 0.29))]
            b.tube(pts, [0.03, 0.034, 0.034, 0.03, 0.024], 'body', bcol, k=13, n=8, up=(1, 0, 0))
        # shoulder blade, pelvis wing
        b.blob((0.40, 0.21, 0.70), (0.13, 0.0, 0.02), 0.02, 0.10, 'body', bcol, up=(0, 0.5, 1), e=2.3)
        b.blob((-0.74, 0.17, 0.64), (0.11, 0.03, 0.02), 0.05, 0.11, 'body', bcol, up=(0.1, 0.35, 1), e=2.4)
    b.side = 1
    b.blob((-0.76, 0, 0.58), (0, 0.24, 0), 0.10, 0.10, 'body', bcol, up=(1, 0, 0.3), e=2.4, n=14, k=10)
    # iron chest band over the shoulders with spikes and runes, and a second narrow band further back
    for x, wd, top, sidew in ((0.36, 0.085, 0.80, 0.40), (0.02, 0.05, 0.775, 0.385)):
        for s in (1, -1):
            b.side = s
            pts = [V((x, 0.0, top)), V((x, sidew * 0.55, top - 0.02)), V((x, sidew * 0.95, top - 0.14)), V((x, sidew, 0.52)),
                   V((x, sidew * 0.9, 0.38))]
            b.tube(pts, [(0.022, wd), (0.022, wd), (0.022, wd), (0.022, wd), (0.02, wd * 0.8)], 'body', icol, up=(1, 0, 0), k=13,
                   n=10, e=5, mat=IRONM, capk=0.3)
            fine = cr(pts, 21)
            for j, i in enumerate((5, 9, 13)):
                n_ = V((0, fine[i].y, (fine[i].z - 0.5) * 1.2)).normalized()
                if x > 0.3:
                    spike(b, fine[i] + n_ * 0.015 + V((0.04, 0, 0)), n_, 0.10, 0.028, 'body')
                    if i > 5:
                        rune(b, fine[i] + n_ * 0.024 + V((-0.03, 0, 0)) + (fine[i + 1] - fine[i]) * 1.0, n_, fine[i + 1] - fine[i], 'body', j + 3)
                        rune(b, fine[i] + n_ * 0.024 + V((-0.03, 0, 0)) - (fine[i + 1] - fine[i]) * 1.2, n_, fine[i + 1] - fine[i], 'body', j + 7)
                else:
                    b.blob(fine[i] + n_ * 0.02, n_ * 0.012, 0.016, 0.016, 'body', IRON_L, n=6, k=5, mat=IRONM)
    b.side = 1
    # pauldron plates over the front shoulders
    for s in (1, -1):
        b.side = s
        c = V((0.43, 0.33, 0.73))
        nrm = V((0.1, 0.55, 0.83)).normalized()
        b.tube([c + V((0.17, 0, -0.02)), c + nrm * 0.03, c + V((-0.17, 0, -0.02))], [(0.10, 0.035), (0.17, 0.05), (0.10, 0.035)], 'body',
               icol, up=nrm, k=9, n=16, e=3.2, bend=-0.5, capk=1.3, mat=IRONM)
        spike(b, c + nrm * 0.07, nrm, 0.13, 0.035, 'body')
        spike(b, c + nrm * 0.03 + V((0.12, 0.08, 0)), nrm + V((0.5, 0.4, 0)), 0.10, 0.028, 'body')
        spike(b, c + nrm * 0.03 + V((-0.12, 0.08, 0)), nrm + V((-0.5, 0.4, 0)), 0.10, 0.028, 'body')
    b.side = 1

def build_tail(b):
    b.side = 1
    P = [V((-0.84, 0, 0.60)), V((-1.10, 0, 0.56)), V((-1.36, 0, 0.47)), V((-1.58, 0, 0.42))]
    names = ['tail1', 'tail2', 'tail3']
    for i, n in enumerate(names):
        bone(n, P[i], P[i + 1], names[i - 1] if i else 'body')

    def tw(t, co):
        u = min(t * 3, 2.999)
        i = int(u)
        f = u - i
        wn = ss(0.7, 1.0, f) * 0.5 if i < 2 else 0.0
        wp = ss(0.3, 0.0, f) * 0.5 if i > 0 else 0.0
        return [(names[i], 1 - wn - wp)] + ([(names[i + 1], wn)] if wn else []) + ([(names[i - 1], wp)] if wp else [])
    b.tube(P, [0.065, 0.055, 0.04, 0.02], tw, vcol(9), up=Z, k=64, n=10, mod=beads(9), capk=1.5)
    fine = cr(P, 31)
    for i, nm in ((4, 'tail1'), (11, 'tail2'), (17, 'tail2'), (23, 'tail3')):
        p = fine[i]
        b.spine(p + Z * 0.04, p + V((-0.07, 0, 0.16 - i * 0.003)), 0.03, nm, c0=BONE, c1=IVORY, mat=HORNM)

def build_head(b):
    b.side = 1
    NK = V((0.80, 0, 0.61))
    bone('neck', SPINE[-1], NK, 'body')
    bone('head', NK, HC + HU * 0.25, 'neck')
    b.tube([SPINE[-1] - V((0.04, 0, 0)), NK + V((0.05, 0, 0))], [0.06, 0.055], 'neck', vcol(4), n=10, k=25, mod=beads(4))
    JP = HC - HF * 0.02 - HU * 0.085
    JP = HC + (JP - HC) * HK
    bone('jaw', JP, JP + (HF * 0.17 - HU * 0.095) * HK, 'head')
    skull(b, HC, HF, HU, HK, 'head', 'jaw')

# ------------------------------------------------------------------ the cannon
LP, TILT, LR = V((-0.30, 0, 1.29)), radians(16), 0.40
LA, LU = V((cos(TILT), 0, sin(TILT))), V((-sin(TILT), 0, cos(TILT)))
S0, S1 = -0.74, 0.96     # breech and muzzle face along the barrel's axis
BORE = LR * 0.80
BANDS = (-0.64, -0.14, 0.36)
YV = V((0, 1, 0))
MK = 1.8                 # the muzzle skull is 1.8 times life size
MC = LP + LA * (S1 - 0.24) + LU * (BORE + 0.125 * MK)   # its centre: the upper teeth sit on the top edge of the bore

def lpt(s, u=0.0, v=0.0):
    """A point in the barrel's frame: s along the axis from the trunnion, u toward its top, v to the left."""
    return LP + LA * s + LU * u + V((0, v, 0))

def rdir(deg):
    """Radial direction around the barrel: 0 = top, 90 = left side, 180 = underside."""
    return LU * cos(radians(deg)) + YV * sin(radians(deg))

def build_barrel(b):
    b.side = 1
    bone('barrel', LP, lpt(1.0), 'body')

    def staves(t, th, co):
        c = mix(WOOD_D, mix(WOOD, WOOD_L, ss(0.0, 1.0, sin(th)) * 0.6), ss(-0.9, -0.3, cos(th * 16)))
        return mix(c, WOOD_D, ss(0.2, -0.9, sin(th)) * 0.4)
    b.tube([lpt(S0), lpt(S1 - 0.02)], [LR, LR], 'barrel', staves, up=LU, n=32, k=14, e=2.0, caps=(True, False), capk=0.2, mat=WOODM,
           mod=lambda t, th: 1 - 0.025 * ss(-0.8, -1.0, cos(th * 16)))
    # breech: an iron dome with a knob
    b.blob(lpt(S0 - 0.03), LA * 0.16, LR * 0.97, LR * 0.97, 'barrel', lambda t, th, co: mix(IRON, IRON_D, ss(0.6, 0.0, t)), up=LU, n=24,
           k=10, mat=IRONM)
    b.blob(lpt(S0 - 0.19), LA * 0.06, 0.10, 0.10, 'barrel', icol, up=LU, n=12, mat=IRONM)
    # iron bands with spikes and rivets
    for i, s0 in enumerate(BANDS):
        b.tube([lpt(s0 - 0.055), lpt(s0 + 0.055)], [LR * 1.13, LR * 1.13], 'barrel',
               lambda t, th, co: mix(mix(IRON, IRON_L, 0.3 * ss(0.0, 1.0, sin(th))), IRON_D, 0.6 * abs(2 * t - 1) ** 3), up=LU, n=32, k=5,
               mat=IRONM, capk=0.05)
        for s in (1, -1):
            b.side = s
            for ang in ((0, 40, 80, 120) if i else (0, 40, 80)):
                if ang == 0 and s < 0:
                    continue
                d = rdir(ang)
                spike(b, lpt(s0) + d * LR * 1.13, d, 0.15, 0.045, 'barrel')
            for ang in (20, 60, 100, 140):
                d = rdir(ang)
                b.blob(lpt(s0) + d * LR * 1.135, d * 0.012, 0.018, 0.018, 'barrel', IRON_L, n=6, k=5, mat=IRONM)
        b.side = 1
    # bones lashed lengthwise between the bands
    gaps = ((BANDS[0] + 0.06, BANDS[1] - 0.06, 0), (BANDS[1] + 0.06, BANDS[2] - 0.06, 1), (BANDS[2] + 0.06, S1 - 0.27, 0))
    for g0, g1, kind in gaps:
        for s in (1, -1):
            b.side = s
            for j in range(6):
                ang = 15 + 30 * j
                if kind and j % 2 == 0:
                    continue
                d = rdir(ang)
                long_bone(b, lpt(g0) + d * (LR + 0.02), lpt(g1) + d * (LR + 0.02), 0.05, 'barrel', knob=1.5, n=8, up=d, k=8)
        b.side = 1
    # red leather straps wound slanting across the middle
    for sl, s0 in ((0.32, 0.08), (-0.30, 0.14), (0.22, -0.40)):
        ax = (LA + YV * sl).normalized()
        c = lpt(s0)
        b.tube([c - ax * 0.03, c + ax * 0.03], [LR + 0.075, LR + 0.075], 'barrel', lambda t, th, co: mix(RED, RED_D, 0.6 * abs(2 * t - 1) ** 2),
               up=LU, n=32, k=4, mat=LEATH, capk=0.05)
    # muzzle ring with runes, the muzzle face and the glowing bore
    m0 = S1 - 0.26
    b.tube([lpt(m0), lpt(m0 + 0.03), lpt(S1 - 0.03), lpt(S1)], [LR * 1.10, LR * 1.20, LR * 1.20, LR * 1.12], 'barrel',
           lambda t, th, co: mix(mix(IRON, IRON_L, 0.35 * ss(0.0, 1.0, sin(th))), IRON_D, 0.5 * ss(0.6, 1.0, abs(2 * t - 1))), up=LU, n=36,
           mat=IRONM, caps=(False, False))
    b.tube([lpt(m0 + 0.01), lpt(m0)], [LR * 0.98, LR * 1.10], 'barrel', IRON_D, up=LU, n=36, mat=IRONM, caps=(False, False))
    b.tube([lpt(S1), lpt(S1 + 0.015), lpt(S1 + 0.017)], [LR * 1.12, LR * 0.98, BORE], 'barrel', lambda t, th, co: mix(IRON_L, IRON_D, t),
           up=LU, n=36, mat=IRONM, caps=(False, False))
    b.tube([lpt(S1 + 0.017), lpt(S1 - 0.24), lpt(S1 - 0.44)], [BORE, BORE * 0.97, BORE * 0.8], 'barrel',
           lambda t, th, co: mix(mix(mix(L(0.16, 0.02, 0.02), L(0.62, 0.05, 0.03), ss(0.1, 0.85, t)), L(0.10, 0.01, 0.01), 0.45 * sin(t * pi * 5) ** 4), L(0.85, 0.15, 0.05), ss(0.9, 1.0, t)),
           up=LU, n=36, k=9, caps=(False, True), capk=0.1, mat=HOLLOW, mod=lambda t, th: 1 + 0.03 * sin(t * pi * 5) ** 2)
    for s in (1, -1):
        b.side = s
        for j, ang in enumerate((62, 84, 106, 128, 150)):
            d = rdir(ang)
            rune(b, lpt(S1 - 0.13) + d * LR * 1.20, d, d.cross(LA), 'barrel', j * 3 + 1)
        for ang in (110, 150):
            d = rdir(ang)
            spike(b, lpt(m0 + 0.02) + d * LR * 1.12, d - LA * 0.3, 0.12, 0.04, 'barrel')
    b.side = 1

def build_muzzle_skull(b):
    """The upper skull rides on top of the muzzle ring, its fangs hang into the bore; the lower jaw is an arc of bone
    under the bore with fangs pointing up."""
    b.side = 1
    hinge = lpt(S1 - 0.16)
    bone('mjaw', hinge, lpt(S1 + 0.15, -LR), 'barrel')
    skull(b, MC, LA, LU, MK, 'barrel')
    for s in (1, -1):
        b.side = s
        # cheek bone running down the side of the ring to the jaw hinge
        b.tube([MC + LA * 0.10 * MK + YV * 0.125 * MK - LU * 0.08 * MK, lpt(S1 - 0.04) + rdir(62) * LR * 1.2, lpt(S1 - 0.05) + rdir(104) * LR * 1.22],
               [0.06, 0.055, 0.07], 'barrel', bcol, k=9, n=8)
        # lower jaw
        ring = [(108, -0.05, 1.24), (124, -0.01, 1.22), (150, 0.04, 1.17), (172, 0.07, 1.14), (180, 0.075, 1.14)]
        b.tube([lpt(S1 + ds) + rdir(a) * LR * k for a, ds, k in ring], [(0.05, 0.08), (0.05, 0.075), (0.05, 0.07), (0.055, 0.075), (0.055, 0.08)], 'mjaw', bcol, k=14, n=10, up=LA, e=2.4)
        for a, ln in ((176, 0.13), (163, 0.20), (148, 0.12), (134, 0.11), (120, 0.10)):
            ds = 0.08 - 0.14 * ((180 - a) / 84) ** 1.3
            p = lpt(S1 + ds) + rdir(a) * LR * (1.10 + 0.08 * (180 - a) / 84)
            b.spine(p, p - rdir(a) * ln + LA * 0.02, 0.04, 'mjaw', c0=IVORY, c1=IVORY, mat=MBONE)
    b.side = 1

def build_mount(b):
    """Iron carriage: a saddle on the spine, a trunnion disc on each side of the barrel, struts and red straps."""
    b.side = 1
    b.tube([(-0.66, 0, 0.80), (-0.30, 0, 0.88), (0.04, 0, 0.84)], [(0.22, 0.07), (0.25, 0.12), (0.20, 0.07)], 'body',
           lambda t, th, co: mix(IRON_D, IRON, ss(-0.5, 1.0, sin(th))), k=9, n=14, e=5, mat=IRONM)
    for s in (1, -1):
        b.side = s
        tc = lpt(0, 0, LR * 1.13)
        b.tube([tc, tc + YV * 0.07], [0.20, 0.19], 'body', lambda t, th, co: mix(IRON, IRON_L, 0.3 * ss(0.0, 1.0, sin(th))), up=LU, n=20,
               k=3, mat=IRONM, capk=0.1)
        b.tube([tc + YV * 0.07, tc + YV * 0.12], [0.11, 0.10], 'body', icol, up=LU, n=14, k=3, mat=IRONM, capk=0.25)
        b.blob(tc + YV * 0.14, YV * 0.03, 0.05, 0.05, 'body', IRON_L, up=LU, n=8, mat=IRONM)
        for a in range(6):
            d = LU * cos(a * pi / 3) + LA * sin(a * pi / 3)
            b.blob(tc + YV * 0.075 + d * 0.155, YV * 0.012, 0.016, 0.016, 'body', IRON_L, up=LU, n=6, k=5, mat=IRONM)
        for foot in (V((-0.64, 0.25, 0.74)), V((0.02, 0.25, 0.76))):
            top = tc + YV * 0.03 + (foot - tc).normalized() * 0.10
            b.tube([top, top.lerp(foot, 0.6) + YV * 0.04, foot], [(0.07, 0.04), (0.06, 0.04), (0.075, 0.045)], 'body', icol, up=(0, 1, 0.2),
                   k=7, n=10, e=5, mat=IRONM)
            b.blob(foot, (0.06, 0, 0), 0.05, 0.05, 'body', icol, e=4, n=8, k=5, mat=IRONM)
        # straps from the saddle round the flank
        for x0, x1 in ((-0.52, -0.40), (-0.16, -0.30)):
            pts = [V((x0, 0.0, 0.93)), V((x0 * 0.6 + x1 * 0.4, 0.25, 0.86)), V((x1, 0.33, 0.62)), V((x1, 0.26, 0.44))]
            b.tube(pts, [(0.012, 0.035)] * 4, 'body', lcol, up=(1, 0, 0), k=11, n=8, e=4, mat=LEATH)
    b.side = 1

# ------------------------------------------------------------------ wings
def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    B0, W1, TP = V((0.26, 0.30, 0.74)), V((0.18, 0.60, 1.05)), V((0.05, 0.98, 1.27))
    wn = 'wing' + sfx
    bone(wn, B0, TP, 'body', s)
    up = V((0.15, -0.35, 1)).normalized()
    b.tube([B0, W1, TP], [0.035, 0.028, 0.008], wn, bcol, k=9, n=7, capk=1.5)
    b.blob(W1, (0, 0.03, 0), 0.035, 0.035, wn, bcol, n=8, k=6)
    tips = [TP, V((-0.25, 0.92, 1.06)), V((-0.36, 0.68, 0.88)), V((-0.27, 0.42, 0.76))]
    for tp in tips[1:]:
        b.tube([W1, W1.lerp(tp, 0.55) + up * 0.02, tp], [0.022, 0.016, 0.005], wn, bcol, k=7, n=6, capk=1.5)
    # membrane: a fan of thin panels between the fingers, each with a scalloped outer edge
    mcol = lambda t, th, co: mix(mix(BONE, BONE_D, 0.45), IVORY, ss(0.5, 1.0, abs(cos(th))) * 0.5)
    for a, c in zip(tips, tips[1:]):
        m = a.lerp(c, 0.5)
        hw = (a - c).length / 2
        root = W1.lerp(B0, 0.15)
        ax = (m - root).normalized()
        sd = (a - c).normalized()
        nr = ax.cross(sd).normalized()
        pts = [root.lerp(m, f) for f in (0.0, 0.35, 0.7, 0.86)]
        b.tube(pts, [(0.012, 0.005), (hw * 0.42, 0.005), (hw * 0.80, 0.005), (hw * 0.72, 0.004)], wn, mcol, up=nr, k=9, n=8, e=2.0,
               capk=3.0)
    b.tube([B0, B0.lerp(tips[3], 0.5) - Z * 0.02, tips[3]], [(0.01, 0.004), (0.06, 0.005), (0.008, 0.004)], wn, mcol, up=up, k=7, n=6,
           capk=2.0)

# ------------------------------------------------------------------ four sprawled legs
LEGS = {'f': dict(hip=V((0.42, 0.27, 0.62)), ankle=V((0.86, 1.04, 0.15)), L1=0.56, L2=0.68, lift=0.20),
        'h': dict(hip=V((-0.74, 0.27, 0.60)), ankle=V((-1.12, 1.06, 0.15)), L1=0.58, L2=0.70, lift=0.20)}
HAND, POLE = 0.42, V((0, 0.2, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * HAND - Z * 0.11
    up_, lo_, ha_ = (kind + n + sfx for n in ('upper', 'lower', 'hand'))
    bone(up_, H, K, 'body', s); bone(lo_, K, A, up_, s); bone(ha_, A, T, lo_, s)
    nrm = (K - H).cross(A - K).normalized()
    ud, td = (K - H).normalized(), (A - K).normalized()
    b.blob(H, ud * 0.09, 0.10, 0.10, up_, bcol)
    long_bone(b, H, K, 0.072, up_, up=nrm)
    b.tube([H.lerp(K, 0.34), H.lerp(K, 0.52)], [0.092, 0.09], up_, lcol, n=10, k=7, mat=LEATH, up=nrm,
           mod=lambda t, th: 1 + 0.06 * sin(t * pi * 3) ** 2)
    # elbow with a spur that continues the upper bone
    b.blob(K, td * 0.08, 0.105, 0.105, lo_, bcol)
    b.spine(K - td * 0.02, K - td * 0.26 + ud * 0.07, 0.07, lo_, c0=BONE, c1=IVORY, mat=HORNM)
    # two bones side by side
    sd = td.cross(nrm).normalized()
    for sg, r in ((1, 0.05), (-1, 0.04)):
        mid = K.lerp(A, 0.5) + nrm * sg * 0.06
        b.tube([K + nrm * sg * 0.03, mid, A + nrm * sg * 0.03], [r * 1.5, r, r * 1.4], lo_, bcol, k=11, n=8, up=sd)
    # iron greave on the outer face, spiked, tied on with red wraps
    out = V((dirh.x, dirh.y, 0.25))
    out = (out - td * out.dot(td)).normalized()
    g0, g1 = K.lerp(A, 0.26), K.lerp(A, 0.80)
    b.tube([g0 + out * 0.06, g0.lerp(g1, 0.5) + out * 0.075, g1 + out * 0.06], [(0.11, 0.035), (0.125, 0.04), (0.10, 0.035)], lo_, icol,
           up=out, k=9, n=12, e=4.5, bend=-0.25, capk=0.8, mat=IRONM)
    for f in (0.2, 0.5, 0.8):
        spike(b, g0.lerp(g1, f) + out * 0.105, out + td * 0.25, 0.11, 0.035, lo_)
    for f in (0.30, 0.76):
        c = K.lerp(A, f)
        b.tube([c - td * 0.035, c + td * 0.035], [(0.12, 0.09), (0.12, 0.09)], lo_, lcol, up=out, n=12, k=5, e=2.6, mat=LEATH, capk=0.1)
    # hand (built small, enlarged about the wrist): wrist, palm, four clawed fingers spread on the ground
    Aw = V((A.x, A.y, A.z / 1.3))
    with scaled(b, V((A.x, A.y, 0.0)), 1.3):
        b.blob(Aw, dirh * 0.06, 0.07, 0.06, ha_, bcol)
        b.blob(Aw + dirh * 0.07 - Z * 0.03, dirh * 0.07, 0.085, 0.035, ha_, bcol, e=2.5)
        sdh = V((-dirh.y, dirh.x, 0))
        for i, (ln, spl) in enumerate(((0.85, -0.62), (1.0, -0.20), (1.0, 0.20), (0.85, 0.62))):
            d = (dirh + sdh * spl).normalized()
            base = Aw + dirh * 0.09 + sdh * (i - 1.5) * 0.04 - Z * 0.03
            j1 = base + d * 0.15 * ln
            j1.z = 0.115
            j2 = j1 + d * 0.11 * ln
            j2.z = 0.075
            long_bone(b, base, j1, 0.025, ha_, knob=1.4, n=6, k=8); long_bone(b, j1, j2, 0.022, ha_, knob=1.4, n=6, k=8)
            tip = j2 + d * 0.14
            tip.z = 0.008
            b.spine(j2, tip, 0.028, ha_, c0=BONE, c1=IVORY, mid=j2 + d * 0.07 + Z * 0.015, mat=HORNM)
        # thumb claw pointing back
        d = (-dirh * 0.6 + sdh * (0.8 if kind == 'f' else -0.8)).normalized()
        j1 = Aw + d * 0.12 - Z * 0.05
        long_bone(b, Aw - Z * 0.02, j1, 0.022, ha_, knob=1.4, n=6)
        b.spine(j1, V((j1.x, j1.y, 0.008)) + d * 0.10, 0.025, ha_, c0=BONE, c1=IVORY, mat=HORNM)

def build(b):
    build_torso(b)
    build_tail(b)
    build_head(b)
    build_mount(b)
    build_barrel(b)
    build_muzzle_skull(b)
    for s in (1, -1):
        build_wing(b, s)
        build_leg(b, s, 'f')
        build_leg(b, s, 'h')
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((-0.05, 0, 0)), (1.33, 1.25), 0.62
CLODS = ['clod1', 'clod2', 'clod3']

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (rougher and higher than the kit's `mound`): a bumpy dome
    of radii rx (along X), ry and height h around the ground point c with a ragged outline, covered with `clumps`
    half-sunk clods of three tones between the relative radii `ring`, small ones at the rim. World units; k as in
    `mound`. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the height is the
    second value."""
    import random
    rng = random.Random(seed)
    c = V(c)
    unitkit.bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), "root")
    earth, light, dark = mats
    prof = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)

    def height(r):   # of the dome at relative radius r
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h if r < 0.5 else 0.0
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(min(r, 1.0)) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def build_burrow(b):
    """The heap of earth the beast lies under and three clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=3)
        clods(b, CLODS, MOUND_C, 1.05, 0.085, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.40, 0.60
PHASE = {('f', 1): 0.0, ('h', -1): 0.06, ('f', -1): 0.5, ('h', 1): 0.56}   # diagonal pairs step together

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple(kind + n + sfx for n in ('upper', 'lower', 'hand')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s, droop=28))
    return out

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = radians(3.5) * sin(w + 0.3)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(2.5) * sin(w + 0.8)) @ Ry(radians(1.0) * sin(2 * w)),
                 (0, 0.02 * sin(w), 0.022 * cos(2 * w + 0.6))),
        'neck': (Rz(-0.7 * yaw) @ Ry(radians(2.0) * sin(2 * w - 0.6)),),
        'head': (Rz(-0.5 * yaw) @ Rx(-radians(2.5) * sin(w + 0.8)) @ Ry(radians(3.0) * sin(2 * w - 1.2)),),
        'jaw': (Ry(radians(3.0) * (0.5 + 0.5 * sin(2 * w - 2.0))),),
        'tail1': (Rz(-radians(6) * sin(w - 0.6)) @ Ry(radians(2.0) * sin(2 * w - 0.8)),),
        'tail2': (Rz(-radians(8) * sin(w - 1.3)) @ Ry(radians(3.0) * sin(2 * w - 1.5)),),
        'tail3': (Rz(-radians(10) * sin(w - 2.0)) @ Ry(radians(4.0) * sin(2 * w - 2.2)),),
        # the heavy barrel lags behind the body's sway and nods at every step
        'barrel': (Rx(-radians(3.0) * sin(w + 0.2)) @ Rz(-radians(1.5) * sin(w - 0.4)) @ Ry(radians(2.0) * sin(2 * w - 1.2)),),
        'mjaw': (Ry(radians(3.0) * (0.5 + 0.5 * sin(2 * w - 2.4))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['wing' + sfx] = (Rx(s * radians(7) * sin(2 * w - 1.0)) @ Rz(s * radians(4) * sin(w + o)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.07)), {}

FIRE = 10   # pose frame at which the shell leaves the muzzle

def barrel_pitch(f):
    return curve([(0, 0, 's'), (7, -14, 's'), (FIRE, -13, 's'), (12, -22, 'o'), (17, 3, 's'), (ATTACK_FRAMES, 0, 's')], f)

def attack(f):
    """Plague Shell: the beast braces, crouches on its hind legs, lifts its chest and raises the barrel (frames 0-7), the muzzle skull gapes;
    the shell leaves at 10, the barrel kicks back in its carriage and flips up, the body is shoved down and back
    (10-12), then everything settles to the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    bp = d(barrel_pitch(f))
    ax = Ry(bp) @ LA
    slide = c([(7, 0.03, 's'), (FIRE, 0.06, 's'), (12, -0.30, 'o'), (19, 0.02, 's')])
    fk = {
        'body': (Ry(d(c([(7, -8, 's'), (FIRE, -9, 's'), (12, 4, 'o'), (17, -1.5, 's')]))),
                 (c([(7, -0.03, 's'), (FIRE, 0.0, 's'), (12, -0.13, 'o'), (18, 0.015, 's')]), 0,
                  c([(7, -0.07, 's'), (FIRE, -0.06, 's'), (12, -0.20, 'o'), (17, 0.02, 's')]))),
        'neck': (Ry(d(c([(7, 10, 's'), (FIRE, 9, 's'), (12, -9, 'o'), (17, 3, 's')]))),),
        'head': (Ry(d(c([(7, 12, 's'), (FIRE, 10, 's'), (12, -14, 'o'), (17, 4, 's')]))),),
        'jaw': (Ry(d(c([(8, 4, 's'), (11, 22, 'i'), (15, -2, 'o')]))),),
        'tail1': (Ry(d(c([(7, 8, 's'), (12, -12, 'i'), (17, 4, 's')]))),),
        'tail2': (Ry(d(c([(7, 12, 's'), (12, -16, 'i'), (17, 6, 's')], 1.0))),),
        'tail3': (Ry(d(c([(7, 14, 's'), (12, -20, 'i'), (17, 8, 's')], 2.0))),),
        'barrel': (Ry(bp), tuple(ax * slide)),
        'mjaw': (Ry(d(c([(7, 16, 's'), (FIRE, 26, 'i'), (13, -3, 'o'), (17, 2, 's')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wing' + sfx] = (Rx(s * d(c([(7, 14, 's'), (11, -30, 'i'), (16, 8, 's')]))),)
    scales = {'barrel': 1 + c([(8, 0.0, 's'), (FIRE, 0.12, 'i'), (12, -0.08, 'o'), (15, 0.02, 's')])}
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
RIGNAME = 'necro_mortarRig'
BALL_V, BALL_G, BALL_LIFE = 0.30, 0.03, 9.0   # units per frame (lobbed a little above the barrel's axis), drop per frame squared, frames in flight
BALL_R = 0.20
_shot = {}

def muzzle(frame=None):
    """Muzzle centre and barrel direction in world space at a scene frame (default: the current one)."""
    if frame is not None:
        bpy.context.scene.frame_set(int(frame), subframe=frame - int(frame))
    pb = bpy.data.objects[RIGNAME].pose.bones['barrel']
    ax = (pb.tail - pb.head).normalized()
    return pb.head + ax * (S1 + 0.02) * pb.scale.y, ax

def ball(frame):
    """Centre and velocity of the shell at a scene frame (it leaves the muzzle at scene frame FIRE + 1)."""
    if not _shot:
        _shot['m'], _shot['ax'] = [x.copy() for x in muzzle(FIRE + 1)]
        _shot['ax'] = (_shot['ax'] + Z * 0.3).normalized()
    t = max(frame - (FIRE + 1), 0.0)
    return _shot['m'] + _shot['ax'] * BALL_V * t - Z * 0.5 * BALL_G * t * t, _shot['ax'] * BALL_V - Z * BALL_G * t

def tail_seg(side):
    def seg(frame):
        p, v = ball(frame)
        n = YV if abs(side) == 2 else v.normalized().cross(YV)
        return p + n * (0.15 if side > 0 else -0.15), p
    return seg

def burst_seg(i, n=8):
    def seg(frame):
        ball(frame)
        m, ax = _shot['m'], _shot['ax']
        a = 2 * pi * i / n
        rad = ax.cross(YV).normalized() * cos(a) + YV * sin(a)
        r = 0.16 + 0.75 * ss(FIRE + 1, FIRE + 4, frame)
        dr = (rad + ax * 0.55).normalized()
        return m + dr * r * 0.45, m + dr * r
    return seg

def fx_with_shell(arm, spec):
    """The kit's trails, plus the shell itself: it swells in the bore while the beast braces, then flies off."""
    coll = _kit_build_fx(arm, spec)
    me = bpy.data.meshes.new('FxShell')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new('FxShell'); m.use_nodes = True
    nt = m.node_tree
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (1.0, 0.14, 0.03, 1); em.inputs['Strength'].default_value = 3
    nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
    me.materials.append(m)
    o = bpy.data.objects.new('FxShell', me)
    o.visible_shadow = False
    coll.objects.link(o)
    ball(FIRE + 1)
    keys = []
    for fr in range(FIRE - 4, FIRE + 1):          # charging inside the bore
        mz, ax = muzzle(fr)
        keys.append((fr, mz - ax * 0.22, 0.06 + (BALL_R - 0.08) * (fr - (FIRE - 4)) / 4))
    for i in range(int(BALL_LIFE) + 1):
        keys.append((FIRE + 1 + i, ball(FIRE + 1 + i)[0], BALL_R - 0.005 * i))
    keys = [(FIRE - 5, keys[0][1], 0.0)] + keys + [(keys[-1][0] + 1, keys[-1][1], 0.0)]
    for fr, p, r in keys:
        o.location = p
        o.scale = (r, r, r)
        o.keyframe_insert('location', frame=fr)
        o.keyframe_insert('scale', frame=fr)
    return coll

_kit_build_fx = unitkit.build_fx
unitkit.build_fx = fx_with_shell

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels: the stock one would also bloom the pale bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.25)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

# ------------------------------------------------------------------ Idle and Cast (default state)
IDLE_FRAMES, CAST_FRAMES, CFIRE = 48, 32, 11
SFX = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Breathing loop from and to the rest pose: the chest rises, the head turns from side to side, both skulls
    work their jaws, the tail sways as a slow wave, the wings twitch and the barrel rocks in its carriage."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.6) * sin(w)), (0, 0, 0.012 * sin(w))),
          'neck': (Rz(d(4.0) * sin(w)) @ Ry(d(1.5) * osc(w, 0.6)),),
          'head': (Rz(d(6.0) * sin(w)) @ Ry(d(2.0) * osc(w, 1.0)),),
          'jaw': (Ry(d(6.0) * (0.5 - 0.5 * cos(2 * w))),),
          'barrel': (Rx(d(1.3) * osc(w, 0.6)) @ Ry(d(1.2) * osc(w, 1.1)), (0, 0, 0)),
          'mjaw': (Ry(d(5.0) * (0.5 - 0.5 * cos(w))),)}
    for i in range(3):
        fk['tail%d' % (i + 1)] = (Rz(d(5 + 2 * i) * osc(w, 0.4 + 0.6 * i)) @ Ry(d(1.5 + i) * osc(w, 1.0 + 0.6 * i)),)
    for s, sfx in SFX:
        fk['wing' + sfx] = (Rx(s * d(6) * osc(2 * w, 0.5 if s > 0 else 1.3)),)
    return fk, planted, {'barrel': 1.0}

def cast(f):
    """Bile Mortar, a high lob: the beast rears its chest, throws its head back and spreads its wings while the
    barrel swings steeply up out of its carriage and the muzzle skull gapes (frames 0-9); the shell goes up at 11,
    the recoil rams barrel and body down (11-14), and everything settles to rest at 32."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    bp = d(c([(8, -35, 's'), (CFIRE, -37, 's'), (13, -31, 'o'), (19, -34, 's')]))
    ax = Ry(bp) @ LA
    slide = c([(8, 0.16, 's'), (CFIRE, 0.20, 's'), (13, -0.12, 'o'), (19, 0.10, 's')])
    fk = {
        'body': (Ry(d(c([(8, -10, 's'), (CFIRE, -11, 's'), (14, 3, 'o'), (20, -2, 's')]))),
                 (c([(8, -0.06, 's'), (CFIRE, -0.05, 's'), (14, -0.12, 'o'), (20, 0.01, 's')]), 0,
                  c([(8, -0.05, 's'), (CFIRE, -0.03, 's'), (14, -0.20, 'o'), (20, 0.02, 's')]))),
        'neck': (Ry(d(c([(8, -14, 's'), (CFIRE, -16, 's'), (14, 8, 'o'), (20, -3, 's')]))),),
        'head': (Ry(d(c([(8, -18, 's'), (CFIRE, -20, 's'), (14, 10, 'o'), (20, -4, 's')]))),),
        'jaw': (Ry(d(c([(8, 10, 's'), (CFIRE, 24, 'i'), (16, -2, 'o')]))),),
        'tail1': (Ry(d(c([(8, -8, 's'), (13, 12, 'i'), (18, -4, 's')]))),),
        'tail2': (Ry(d(c([(8, -12, 's'), (13, 16, 'i'), (18, -6, 's')], 1.0))),),
        'tail3': (Ry(d(c([(8, -14, 's'), (13, 20, 'i'), (18, -8, 's')], 2.0))),),
        'barrel': (Ry(bp), tuple(ax * slide + Z * c([(8, 0.08, 's'), (CFIRE, 0.09, 's'), (13, 0.02, 'o'), (19, 0.07, 's')]))),
        'mjaw': (Ry(d(c([(8, 20, 's'), (CFIRE, 30, 'i'), (15, -3, 'o'), (19, 2, 's')]))),),
    }
    for s, sfx in SFX:
        fk['wing' + sfx] = (Rx(s * d(c([(8, 22, 's'), (13, -25, 'i'), (18, 8, 's')]))),)
    scales = {'barrel': 1 + c([(6, 0.0, 's'), (9, -0.06, 's'), (CFIRE, 0.14, 'i'), (13, -0.08, 'o'), (16, 0.02, 's')])}
    return fk, planted, scales

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower and a little nose down, the feet are
# pulled in and down, head, tail and wings are folded under: only the barrel with its skull lies in the heap.
SINK, NOSE = 0.88, 4.0
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES, BFIRE = 36, 30, 48, 24, 8
CLOD_FROM = [MOUND_C + V((0.45 * cos(a), 0.45 * sin(a), 0.15)) for a in (1.2, 3.3, 5.2)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, bp=0.0, br=0.0, slide=0.0, swell=0.0, gape=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes legs, head and
    wings dig with phase w; lift, yaw, pitch and roll (degrees) move the body on top; bp, br (degrees), slide
    (along the barrel) and swell move the barrel in its carriage; gape (degrees) opens the muzzle skull."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (0, 0, lift - SINK * u)),
          'neck': (Ry(d(14 * u + 6 * churn * sin(w))),),
          'head': (Ry(d(18 * u + 6 * churn * sin(w + 1.0))),),
          'jaw': (Ry(d(9 * churn * (0.5 + 0.5 * sin(2 * w)))),),
          'barrel': (Rx(d(br)) @ Ry(d(bp)), tuple(LA * slide)),
          'mjaw': (Ry(d(gape)),)}
    for i in range(3):
        fk['tail%d' % (i + 1)] = (Ry(d(-6 * u)) @ Rz(d((7 + 2 * i) * churn * sin(w - 0.6 * (i + 1)))),)
    for s, sfx in SFX:
        fk['wing' + sfx] = (Rx(-s * d(52 * u + 12 * churn * sin(2 * w + (0 if s > 0 else 1.5)))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.50 * u   # the feet fold in under the body
        off = V((pull.x, pull.y, -1.05 * u)) + churn * V((0.12 * sin(ph), 0, 0.12 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {'barrel': 1.0 + swell}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the beast braces, digs with churning legs, beating wings and lashing tail and sinks,
    shaking, the barrel rocking on its back, while the heap grows and three clods fly up; it ends in the burrowed
    pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, curve([(0, 0, 's'), (4, 0.05, 's'), (11, 0, 's')], f),
                                yaw=4.0 * churn * sin(2 * pi * f / 5), roll=3.0 * churn * sin(2 * pi * f / 7),
                                bp=4.0 * churn * sin(2 * pi * f / 6 - 1.0), br=3.5 * churn * sin(2 * pi * f / 7 - 1.2),
                                gape=10.0 * churn * (0.5 + 0.5 * sin(2 * pi * f / 8)))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (25, 1.10, 'o'), (ENTER_FRAMES, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 6 * i, 9, CLOD_FROM[i], apex=0.7 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the heap heaves slowly with the buried body, the barrel rocks on it and the
    muzzle skull opens its jaw once."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.012 * sin(w), pitch=0.6 * sin(w), bp=1.4 * osc(w, 0.8), br=1.8 * osc(w, 1.6),
                                gape=6.0 * (0.5 - 0.5 * cos(w)))
    earth(fk, scales, 1.0, 1.0 + 0.035 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the barrel sags into the heap, the muzzle skull gapes, the barrel kicks up and
    spits the shell at 8, recoils into the earth so that the heap jolts and two clods jump, and settles."""
    fk, foot, scales = burrowed(1.0, lift=bc([(5, -0.03, 's'), (BFIRE, 0.05, 'i'), (10, -0.05, 'o'), (16, 0.01, 's')], f),
                                pitch=bc([(5, 1.5, 's'), (BFIRE, -3, 'i'), (11, 1, 'o')], f),
                                bp=bc([(5, 4, 's'), (BFIRE, -10, 'i'), (11, -3, 'o'), (16, 1.5, 's')], f),
                                slide=bc([(5, -0.04, 's'), (BFIRE, 0.08, 'i'), (10, -0.20, 'i'), (17, 0.015, 's')], f),
                                swell=bc([(6, -0.04, 's'), (BFIRE, 0.12, 'i'), (10, -0.07, 'o'), (14, 0.02, 's')], f),
                                gape=bc([(5, 14, 's'), (BFIRE, 28, 'i'), (12, -2, 'o'), (16, 2, 's')], f))
    earth(fk, scales, 1.0 + bc([(BFIRE + 1, 0.05, 'i'), (13, 0.015, 'o')], f),
          1.0 + bc([(5, -0.05, 's'), (BFIRE + 1, 0.22, 'i'), (13, 0.04, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BFIRE + 0.5 + i if i in (0, 2) else -99, 8, CLOD_FROM[i], apex=0.4)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap swells and bursts, the beast pushes itself up with churning legs and shakes
    the earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.04, 's'), (18, 0.07, 's'), (25, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.5 * shake * sin(2 * pi * f / 4),
                                roll=2.5 * shake * sin(2 * pi * f / 5),
                                bp=4.0 * shake * sin(2 * pi * f / 5 - 1.0), br=3.5 * shake * sin(2 * pi * f / 4 - 1.2))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2 * i, 9, CLOD_FROM[i], apex=0.8 - 0.15 * (i % 2))
    return fk, foot, scales

# ------------------------------------------------------------------ the shell of Cast and BurrowedAttack
class Shot:
    """A shell that leaves the muzzle at pose frame `fire` of `clip` (the Attack's shell stays as it was)."""
    def __init__(self, clip, fire, v=BALL_V, g=BALL_G, life=BALL_LIFE, lob=0.3):
        self.clip, self.fire, self.v, self.g, self.life, self.lob, self.s = clip, fire, v, g, life, lob, None

    def ball(self, frame):
        if self.s is None:
            m, ax = muzzle(self.fire + 1)
            self.s = [m.copy(), (ax + Z * self.lob).normalized()]
        m, ax = self.s
        t = max(frame - (self.fire + 1), 0.0)
        return m + ax * self.v * t - Z * 0.5 * self.g * t * t, ax * self.v - Z * self.g * t

    def tail(self, side):
        def seg(frame):
            p, v = self.ball(frame)
            n = YV if abs(side) == 2 else v.normalized().cross(YV)
            return p + n * (0.15 if side > 0 else -0.15), p
        return seg

    def burst(self, i, n=8):
        def seg(frame):
            self.ball(frame)
            m, ax = self.s
            a = 2 * pi * i / n
            rad = ax.cross(YV).normalized() * cos(a) + YV * sin(a)
            r = 0.16 + 0.75 * ss(self.fire + 1, self.fire + 4, frame)
            dr = (rad + ax * 0.55).normalized()
            return m + dr * r * 0.45, m + dr * r
        return seg

    def spec(self):
        w0, w1 = self.fire + 1, self.fire + 1 + self.life
        return dict(clip=self.clip, color=SHELL, shot=self,
                    trails=[dict(seg=self.tail(sd), window=(w0, w1), reach=1.0, fade=6.0, sparks=0.05 if sd == 1 else 0) for sd in (1, -1, 2, -2)]
                           + [dict(seg=self.burst(i), window=(w0, w0 + 3.5), reach=1.0, fade=4.0, sparks=0.03) for i in range(8)])

    def add_ball(self, coll):
        me = bpy.data.meshes.new('FxShell')
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(bpy.data.materials['FxShell'])
        o = bpy.data.objects.new('FxShell', me)
        o.visible_shadow = False
        coll.objects.link(o)
        self.ball(self.fire + 1)
        keys = []
        for fr in range(self.fire - 4, self.fire + 1):          # charging inside the bore
            mz, ax = muzzle(fr)
            keys.append((fr, mz - ax * 0.22, 0.06 + (BALL_R - 0.08) * (fr - (self.fire - 4)) / 4))
        for i in range(int(self.life) + 1):
            keys.append((self.fire + 1 + i, self.ball(self.fire + 1 + i)[0], BALL_R - 0.005 * i))
        keys = [(self.fire - 5, keys[0][1], 0.0)] + keys + [(keys[-1][0] + 1, keys[-1][1], 0.0)]
        for fr, p, r in keys:
            o.location = p
            o.scale = (r, r, r)
            o.keyframe_insert('location', frame=fr)
            o.keyframe_insert('scale', frame=fr)

def fx_any(arm, spec):
    """The Attack's effect as before; an effect with a `shot` gets the kit's trails and that shot's shell."""
    if 'shot' not in spec:
        return fx_with_shell(arm, spec)
    coll = _kit_build_fx(arm, spec)
    spec['shot'].add_ball(coll)
    return coll

unitkit.build_fx = fx_any
CFX = Shot('Cast', CFIRE, v=0.38, life=12.0, lob=0.1).spec()
BFX = Shot('BurrowedAttack', BFIRE).spec()

W0, W1_ = FIRE + 1, FIRE + 1 + BALL_LIFE
UNIT = dict(
    slug='necro_mortar',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/necro_mortar_idle.png',
    describe='a four-legged skeletal siege beast of old bone and dark spiked iron, crouched low on sprawled bony clawed legs, with a big bone-and-iron cannon barrel mounted on its back whose muzzle is a fanged skull with a glowing red mouth, a small red-eyed skull head and two tiny bat wings',
    paint_style='ivory old bone with brown shading, dark riveted iron bands with spikes, dark red leather straps, glowing red runes and a glowing red muzzle.',
    build=build,
    materials=MATS,
    frame=((-0.115, 0, 1.16), 3.36),   # the bounds before the heap was added, so every picture keeps its framing
    limb_bones=('fupper', 'flower', 'fhand', 'hupper', 'hlower', 'hhand'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(cast)),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=SHELL,
            trails=[dict(seg=tail_seg(sd), window=(W0, W1_), reach=1.0, fade=6.0, sparks=0.05 if sd == 1 else 0) for sd in (1, -1, 2, -2)]
                   + [dict(seg=burst_seg(i), window=(W0, W0 + 3.5), reach=1.0, fade=4.0, sparks=0.03) for i in range(8)]),
        CFX, BFX],
)
run(UNIT, __file__)
