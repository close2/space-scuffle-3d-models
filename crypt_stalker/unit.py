"""Feral Ghoul (crypt_stalker, Nocturne Coven): a hunched skeleton in a red hood with iron shoulder plates.
Run: ../kit/unit.sh crypt_stalker stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
IVORY = L(0.86, 0.78, 0.56); BONE = L(0.74, 0.65, 0.42); BONE_D = L(0.44, 0.35, 0.20)
RED = L(0.60, 0.13, 0.15); RED_L = L(0.74, 0.22, 0.22); RED_D = L(0.30, 0.06, 0.08)
IRON = L(0.33, 0.34, 0.38); IRON_L = L(0.58, 0.60, 0.64); IRON_D = L(0.17, 0.17, 0.20)
LEATHER = L(0.42, 0.26, 0.14); LEATHER_D = L(0.24, 0.14, 0.08); VOID = L(0.10, 0.06, 0.06)
EMBER = L(1.0, 0.12, 0.06)
MATS = [
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Glow', color=EMBER, emit=4.0, rough=0.3),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.75),
    dict(name='Leather', rough=0.7, coat=0.1),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
]
MBONE, CLOTH, GLOWM, IRONM, LEATH, HORNM = range(6)

def bcol(t, th, co):
    """Aged bone: ivory on top, brown underneath and at the joints."""
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    c = mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.55)
    return mix(c, BONE_D, max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)) * 0.45)

def ccol(t, th, co):
    return mix(mix(RED, RED_L, ss(0.2, 1.0, sin(th)) * 0.6), RED_D, max(ss(0.0, -1.0, sin(th)) * 0.6, ss(0.6, 1.0, t) * 0.5))

def long_bone(b, p0, p1, r, bone, knob=1.7, n=10, up=None):
    """A limb bone: thin shaft, knobby ends."""
    keys = [(0, (r * knob * 0.8,) * 2), (0.07, (r * knob,) * 2), (0.24, (r,) * 2), (0.76, (r * 0.95,) * 2),
            (0.93, (r * knob,) * 2), (1, (r * knob * 0.8,) * 2)]
    b.seg(p0, p1, keys, 12, bone, bcol, n=n, up=up, capk=0.8)

class scaled:
    """with scaled(b, pivot, k): everything built inside is enlarged about the pivot."""
    def __init__(self, b, pivot, k):
        self.b, self.p, self.k = b, V(pivot), k
    def __enter__(self):
        orig, p, k = self.b.vert, self.p, self.k
        self.b.vert = lambda co, color, bone, t: orig(p + (co - p) * k, color, bone, t)
    def __exit__(self, *a):
        del self.b.vert

def rag(b, p0, p1, w, bone, nrm, sag=0.0, col=ccol, mat=CLOTH, fork=True):
    """A ragged strip of cloth from p0 down to p1, flat against `nrm`, ending in one or two points."""
    p0, p1, nrm = V(p0), V(p1), V(nrm).normalized()
    mid = p0.lerp(p1, 0.5) + nrm * sag
    if not fork:
        b.tube([p0, mid, p1], [(w, 0.012), (w * 0.95, 0.012), (w * 0.12, 0.006)], bone, col, up=nrm, k=9, n=8, e=2.6,
               capk=2.0, mat=mat)
        return
    d = (p1 - p0).normalized()
    sd = d.cross(nrm).normalized()
    q = p0.lerp(p1, 0.62) + nrm * sag * 0.8
    b.tube([p0, p0.lerp(q, 0.5) + nrm * sag * 0.6, q], [(w, 0.012), (w, 0.012), (w * 0.9, 0.01)], bone, col, up=nrm, k=6, n=8,
           e=2.6, capk=0.3, mat=mat)
    for sg, ln in ((1, 1.0), (-1, 0.72)):
        tip = q + (p1 - q) * ln + sd * sg * w * 0.55
        b.tube([q + sd * sg * w * 0.45 - d * 0.02, tip], [(w * 0.5, 0.01), (w * 0.06, 0.005)], bone,
               lambda t, th, co: mix(RED, RED_D, 0.3 + 0.6 * t) if col is ccol else col(t, th, co), up=nrm, k=5, n=8,
               e=2.4, capk=2.5, mat=mat)

# ------------------------------------------------------------------ torso
PEL = V((-0.15, 0, 1.06))
C0, C1 = V((-0.10, 0, 1.38)), V((0.15, 0, 1.84))
CU = (C1 - C0).normalized()            # chest axis, toward the neck
CD = V((-CU.z, 0, CU.x))               # dorsal
HC = V((0.40, 0, 1.84))                # centre of the skull
HF = V((1.0, 0, -0.22)).normalized()  # the face looks forward and a little down
HU = V((-HF.z, 0, HF.x))
HS = 1.22                              # the head is built small and enlarged about the neck joint

def cp(t):
    return C0.lerp(C1, t)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', PEL, PEL + V((0, 0, 0.12)), 'root')
    bone('spine', (-0.15, 0, 1.13), (-0.21, 0, 1.42), 'body')
    bone('chest', C0 + CD * 0.1, C1 + CD * 0.1, 'spine')
    # pelvis: two wings and the sacrum
    b.blob(PEL + V((0, 0, 0.02)), (0, 0.19, 0), 0.085, 0.09, 'body', bcol, up=(1, 0, 0.3), e=2.4, n=14, k=10)
    for s in (1, -1):
        b.side = s
        b.blob(PEL + V((-0.02, 0.15, 0.08)), (0.09, 0.03, 0.02), 0.05, 0.10, 'body', bcol, up=(0.1, 0.35, 1), e=2.4)
    b.side = 1
    beads = lambda nb: (lambda t, th: 0.78 + 0.42 * sin(t * pi * nb) ** 2)
    vcol = lambda nb: (lambda t, th, co: mix(BONE_D, mix(BONE, IVORY, 0.5), sin(t * pi * nb) ** 2))
    b.tube([(-0.15, 0, 1.08), (-0.17, 0, 1.28), (-0.22, 0, 1.46)], [0.06, 0.055, 0.055], 'spine', vcol(6), up=(1, 0, 0), k=43,
           n=10, mod=beads(6))
    b.tube([cp(-0.12) + CD * 0.12, cp(0.5) + CD * 0.14, cp(1.05) + CD * 0.11], [0.05, 0.05, 0.045], 'chest', vcol(8),
           up=CD, k=49, n=10, mod=beads(8))
    # the dark inside of the rib cage, then ribs and sternum
    b.blob(cp(0.55) - CD * 0.05, CU * 0.31, 0.24, 0.17, 'chest', VOID, up=CD, e=2.3, n=16, k=10)
    b.tube([cp(0.30) - CD * 0.265, cp(0.95) - CD * 0.20], [(0.045, 0.022), (0.055, 0.022)], 'chest', bcol, up=CD, k=6, n=8, e=2.5)
    W = (0.20, 0.25, 0.285, 0.30, 0.29, 0.26, 0.21)
    for s in (1, -1):
        b.side = s
        for i, w in enumerate(W):
            t = 0.16 + 0.80 * i / (len(W) - 1)
            f = 0.27 - 0.07 * (i == 0) - 0.03 * (i == 1) - 0.03 * (i == 6)
            pts = [cp(t) + CD * 0.13 + V((0, 0.03, 0)), cp(t) + CD * 0.10 + V((0, w * 0.82, 0)) - CU * 0.015,
                   cp(t) - CD * 0.04 + V((0, w, 0)) - CU * 0.05, cp(t) - CD * (f - 0.04) + V((0, w * 0.62, 0)) - CU * 0.09,
                   cp(t) - CD * f + V((0, 0.03, 0)) - CU * 0.10]
            b.tube(pts, [0.026, 0.031, 0.031, 0.027, 0.022], 'chest', bcol, k=13, n=8, up=CU)
        # collar bone and shoulder blade
        b.tube([cp(0.95) - CD * 0.19 + V((0, 0.03, 0)), SH.lerp(cp(0.95) - CD * 0.19, 0.45) + V((0.03, 0, 0.03)), SH], [0.022, 0.02, 0.03], 'chest', bcol, k=7, n=7)
        b.blob(SH + V((-0.12, -0.08, -0.06)), (0.02, 0.03, 0.12), 0.09, 0.02, 'chest', bcol, up=(-1, 0.2, 0.3), e=2.3)
    b.side = 1

def build_cloth(b):
    b.side = 1
    bone('cloth_f', (0.04, 0, 1.12), (0.10, 0, 0.62), 'body')
    bone('cloth_b', (-0.30, 0, 1.10), (-0.38, 0, 0.66), 'body')
    # belt with an iron buckle and studs
    b.tube([(-0.15, 0, 1.085), (-0.15, 0, 1.165)], [(0.225, 0.165), (0.225, 0.165)], 'body',
           lambda t, th, co: mix(LEATHER, LEATHER_D, 0.3 + 0.4 * abs(2 * t - 1)), up=(1, 0, 0), k=4, n=22, e=2.6, mat=LEATH,
           capk=0.1)
    b.tube([(0.005, 0, 1.065), (0.035, 0, 1.125), (0.005, 0, 1.185)], [(0.07, 0.015), (0.075, 0.02), (0.07, 0.015)], 'body',
           rim(IRON, IRON_L, 0.5), up=(1, 0, 0), k=5, n=12, e=5, mat=IRONM)
    b.blob((0.03, 0, 1.125), (0, 0.035, 0), 0.03, 0.03, 'body', IRON_D, up=(1, 0, 0), e=4, n=8, k=5, mat=IRONM)
    for s in (1, -1):
        b.side = s
        for x, y in ((-0.02, 0.15), (-0.15, 0.225), (-0.28, 0.15)):
            d = V((x + 0.15, y * 0.6, 0.25)).normalized()
            b.spine(V((x, y, 1.125)), V((x, y, 1.125)) + d * 0.09, 0.022, 'body', c0=IRON, c1=IRON_L, mat=IRONM)
        # hip rags, short
        rag(b, (-0.08, 0.20, 1.10), (-0.05, 0.25, 0.70), 0.10, 'cloth_f', (0.5, 1, 0.1), 0.03)
        rag(b, (-0.22, 0.20, 1.10), (-0.26, 0.24, 0.78), 0.09, 'cloth_b', (-0.5, 1, 0.1), 0.03)
        # bone talismans on thongs
        tp = V((0.03, 0.075, 1.08))
        b.tube([tp, tp + V((0.02, 0.005, -0.10))], [0.007, 0.007], 'cloth_f', LEATHER_D, n=5, mat=LEATH, up=(1, 0, 0))
        b.tube([tp + V((0.02, 0.005, -0.09)), tp + V((0.035, 0.01, -0.20)), tp + V((0.045, 0.012, -0.33))],
               [(0.028, 0.008), (0.04, 0.01), (0.008, 0.006)], 'cloth_f', lambda t, th, co: mix(IVORY, BONE, t), up=(1, 0, 0.1),
               k=7, n=8, e=3, capk=1.5)
    b.side = 1
    rag(b, (0.01, 0, 1.10), (0.10, 0, 0.42), 0.15, 'cloth_f', (1, 0, 0.1), 0.04)
    rag(b, (-0.01, 0.10, 1.10), (0.05, 0.14, 0.62), 0.09, 'cloth_f', (1, 0.3, 0.1), 0.03, fork=False)
    rag(b, (-0.01, -0.10, 1.10), (0.06, -0.13, 0.55), 0.09, 'cloth_f', (1, -0.3, 0.1), 0.03, fork=False)
    rag(b, (-0.31, 0, 1.10), (-0.38, 0, 0.52), 0.15, 'cloth_b', (-1, 0, 0.1), 0.03)

def build_cowl(b):
    """The cloth on the shoulders and the hood, with the bone spikes of the back coming through it."""
    b.side = 1
    drape = lambda t, th, co: mix(mix(RED, RED_L, ss(0.0, 1.0, sin(th)) * 0.5), RED_D, 0.45 * sin(th * 5) ** 2 + 0.3 * (1 - t))
    b.tube([cp(0.66) - CD * 0.05, cp(0.88) - CD * 0.03, cp(1.08) + CD * 0.04 + V((0.04, 0, 0))],
           [(0.31, 0.26), (0.32, 0.25), (0.15, 0.12)], 'chest', drape, up=CD, k=9, n=22, e=2.3, mat=CLOTH, capk=0.4,
           mod=lambda t, th: 1 + 0.035 * sin(th * 5) * (1 - t))
    # ragged ends hanging over the chest and the back
    fr = cp(0.70) - CD * 0.30
    for y, ln, w in ((0.0, 0.24, 0.09), (0.12, 0.15, 0.08), (-0.12, 0.27, 0.08), (0.22, 0.22, 0.07), (-0.22, 0.13, 0.07)):
        p = fr + V((-(abs(y) ** 2) * 1.6, y, 0))
        rag(b, p, p - CU * ln - CD * 0.02, w, 'chest', -CD + V((0, y * 1.5, 0)), 0.015, fork=(y == 0.0))
    bk = cp(0.68) + CD * 0.20
    for y, ln, w in ((0.0, 0.30, 0.10), (0.15, 0.22, 0.09), (-0.15, 0.25, 0.09)):
        p = bk + V((abs(y) * 0.25, y, 0))
        rag(b, p, p - CU * ln, w, 'chest', CD + V((0, y, 0)), 0.01, fork=(y != 0.0))
    for t, ln, r in ((0.12, 0.10, 0.045), (0.36, 0.16, 0.055), (0.59, 0.26, 0.07), (0.80, 0.30, 0.075),
                     (0.99, 0.17, 0.055)):
        p = cp(t) + CD * 0.14
        d = (CD + Z * 0.75 - CU * 0.15).normalized()
        b.spine(p, p + d * (ln + 0.08), r, 'chest', c0=BONE, c1=IVORY, mid=p + CD * (ln + 0.08) * 0.55, mat=MBONE)
    for z in (1.16, 1.30):
        b.spine((-0.17, 0, z), (-0.30, 0, z + 0.06), 0.03, 'spine', c0=BONE, c1=IVORY, mat=MBONE)

def build_head(b):
    b.side = 1
    bone('neck', (0.12, 0, 1.86), (0.26, 0, 1.87), 'chest')
    bone('head', (0.26, 0, 1.87), HC + HU * 0.2, 'neck')
    JP = HC - HF * 0.02 - HU * 0.085
    NK = V((0.26, 0, 1.87))
    bone('jaw', NK + (JP - NK) * HS, NK + (JP + HF * 0.17 - HU * 0.08 - NK) * HS, 'head')
    b.tube([(0.08, 0, 1.88), (0.30, 0, 1.85)], [0.045, 0.04], 'neck', bcol, n=8, k=9, mod=lambda t, th: 0.8 + 0.4 * sin(t * pi * 4) ** 2)
    with scaled(b, NK, HS):
        at = lambda f, u, y=0.0: HC + HF * f + HU * u + V((0, y, 0))
        # skull: cranium, brow, cheeks, upper jaw
        b.blob(HC + HU * 0.02, HF * 0.17, 0.135, 0.145, 'head', bcol, up=HU, n=18, k=12, e=2.2)
        b.blob(at(0.125, 0.035), V((0, 0.115, 0)), 0.04, 0.035, 'head', mix(BONE, IVORY, 0.6), up=HU, e=2.4, k=8)
        b.blob(at(0.115, -0.085), HF * 0.065, 0.082, 0.045, 'head', bcol, up=HU, e=2.5, k=8, n=14)
        b.blob(at(0.165, -0.03), HU * 0.03 + HF * 0.01, 0.022, 0.02, 'head', VOID, up=HF, k=6, n=8)       # nose hole
        for s in (1, -1):
            b.side = s
            ey = at(0.135, -0.012, 0.062)
            b.blob(ey, V((0, 0.045, 0.004)), 0.036, 0.034, 'head', VOID, up=HF, k=8, n=12)
            b.blob(ey + HF * 0.022, V((0, 0.027, 0.003)), 0.022, 0.022, 'head', EMBER, up=HF, k=6, n=10, mat=GLOWM)
            b.tube([at(0.13, -0.05, 0.10), at(0.02, -0.05, 0.135), at(-0.06, -0.03, 0.12)], [0.022, 0.018, 0.015], 'head', bcol, k=6, n=7)
            # upper teeth
            for i, (y, ln) in enumerate(((0.012, 0.035), (0.034, 0.033), (0.055, 0.055), (0.07, 0.03), (0.078, 0.028))):
                f = 0.178 - y * y * 9 - (0.03 * (i - 2) if i > 2 else 0)
                p = at(f, -0.115, y)
                b.spine(p + HU * 0.02, p - HU * ln, 0.014, 'head', c0=IVORY, c1=IVORY)
            # lower jaw, hanging open
            jd = (HF * 0.17 - HU * 0.115).normalized()
            ju = V((-jd.z, 0, jd.x))
            b.tube([JP + V((0, 0.105, 0)) + HU * 0.03, JP + V((0, 0.10, 0)) - HU * 0.02, JP + jd * 0.10 + V((0, 0.075, 0)),
                    JP + jd * 0.17 + V((0, 0.03, 0)), JP + jd * 0.18], [0.02, 0.026, 0.024, 0.026, 0.026], 'jaw', bcol, k=10, n=8, up=ju)
            for i, (y, ln) in enumerate(((0.014, 0.03), (0.036, 0.045), (0.056, 0.028), (0.068, 0.026))):
                p = JP + jd * (0.175 - y * y * 9 - (0.03 * (i - 1) if i > 1 else 0)) + V((0, y, 0))
                b.spine(p - ju * 0.01, p + ju * ln, 0.013, 'jaw', c0=IVORY, c1=IVORY)
        b.side = 1
        # hood: open at the front, the skull sits inside; a peak at the back and a fold under the chin
        def hcol(t, th, co):
            c = mix(RED, RED_L, ss(-0.1, 1.0, sin(th)) * 0.55)
            return mix(mix(c, RED_D, ss(0.3, -1.0, sin(th)) * 0.5), RED_D, ss(0.9, 1.0, t) * 0.5)
        b.tube([at(-0.36, 0.10), at(-0.23, 0.04), at(-0.09, 0.03), at(0.03, 0.03), at(0.085, 0.03)],
               [(0.03, 0.035), (0.14, 0.15), (0.185, 0.215), (0.18, 0.22), (0.17, 0.215)], 'head', hcol, up=HU, k=13, n=24,
               e=2.1, caps=(True, False), mat=CLOTH)
        b.tube([at(0.085, 0.03), at(0.10, 0.03)], [(0.178, 0.223), (0.165, 0.21)], 'head', RED_D, up=HU, n=24, e=2.1,
               caps=(False, False), mat=CLOTH)                                     # hem
        # the brow of the hood overhangs the face
        b.tube([at(-0.04, 0.228), at(0.09, 0.222), at(0.17, 0.20)], [(0.10, 0.025), (0.125, 0.028), (0.06, 0.02)], 'head', hcol,
               up=HU, k=8, n=14, e=2.4, bend=-0.5, capk=1.2, mat=CLOTH)
        b.tube([at(0.09, -0.22), at(0.02, -0.26), at(-0.10, -0.24)], [(0.08, 0.03), (0.14, 0.045), (0.16, 0.05)], 'neck', hcol,
               up=HU, k=7, n=14, mat=CLOTH, e=2.3)
    b.side = 1

# ------------------------------------------------------------------ arms
SH, WR = V((0.07, 0.44, 1.72)), V((0.36, 0.70, 0.80))
UL, FL = 0.66, 0.62
APOLE = V((-1.0, 0.55, 0.1))
EL, _ = ik2(SH, WR, UL, FL, APOLE)
HD = V((0.30, -0.03, -1.0)).normalized()     # the hand hangs down and a little forward
PALM = WR + HD * 0.13

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha, pa = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx, 'pauld' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, PALM, fa, s)
    bone(pa, SH + V((-0.02, -0.06, 0.02)), SH + V((-0.04, 0.16, 0.16)), 'chest', s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    b.blob(SH, (EL - SH).normalized() * 0.08, 0.08, 0.08, ua, bcol)
    long_bone(b, SH, EL, 0.05, ua, up=nrm)
    # cloth wound round the upper arm, with a loose end
    p0, p1 = SH.lerp(EL, 0.30), SH.lerp(EL, 0.46)
    b.tube([p0, p1], [0.068, 0.066], ua, lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * pi * 3) ** 2), n=10, k=7,
           mat=CLOTH, up=nrm, mod=lambda t, th: 1 + 0.06 * sin(t * pi * 3) ** 2)
    rag(b, p1 + V((0.03, 0.02, 0)), p1 + V((0.05, 0.03, -0.24)), 0.05, ua, (0.6, 0.8, 0), 0.01, fork=False)
    # forearm: two bones side by side
    b.blob(EL, (WR - EL).normalized() * 0.07, 0.075, 0.075, fa, bcol)
    fd = (WR - EL).normalized()
    sd = fd.cross(nrm).normalized()
    for sg, r in ((1, 0.036), (-1, 0.03)):
        mid = EL.lerp(WR, 0.5) + sd * sg * 0.058
        b.tube([EL + sd * sg * 0.02, mid, WR + sd * sg * 0.028], [r * 1.5, r, r * 1.4], fa, bcol, k=11, n=8, up=nrm)
    with scaled(b, WR, 1.25):
        b.blob(WR + HD * 0.02, HD * 0.05, 0.055, 0.035, ha, bcol, up=(0, 1, 0), e=2.4)
        # hand: palm facing inward, four long fingers and a thumb, each ending in a hooked claw
        sp = (V((1, 0.05, 0)) - HD * HD.x).normalized()
        cu = V((0, -1, 0.0))
        b.blob(WR + HD * 0.085, HD * 0.07, 0.075, 0.028, ha, bcol, up=cu, e=2.6)
        for i, (ln, spl) in enumerate(((0.95, -0.30), (1.08, -0.08), (1.0, 0.13), (0.85, 0.36))):
            base = PALM + sp * (i - 1.5) * 0.04
            d = (HD + sp * spl).normalized()
            j1 = base + d * 0.15 * ln
            d2 = (d + cu * 0.35).normalized()
            j2 = j1 + d2 * 0.12 * ln
            d3 = (d + cu * 0.9).normalized()
            j3 = j2 + d3 * 0.07 * ln
            for a, c, r in ((base, j1, 0.017), (j1, j2, 0.015), (j2, j3, 0.013)):
                long_bone(b, a, c, r, ha, knob=1.45, n=6, up=cu)
            b.spine(j3, j3 + (d3 + cu * 0.9 + sp * spl).normalized() * 0.15 * ln, 0.017, ha, c0=BONE, c1=IVORY,
                    mid=j3 + d3 * 0.08 * ln)
        tb = WR + HD * 0.04 + sp * 0.06
        td = (sp * 0.75 + HD * 0.55 + cu * 0.35).normalized()
        t1 = tb + td * 0.11
        t2 = t1 + (td + cu * 0.5 + HD * 0.4).normalized() * 0.09
        long_bone(b, tb, t1, 0.017, ha, knob=1.45, n=6); long_bone(b, t1, t2, 0.014, ha, knob=1.45, n=6)
        b.spine(t2, t2 + (HD + cu * 0.9).normalized() * 0.12, 0.017, ha, c0=BONE, c1=IVORY)
    build_pauldron(b, pa)

def build_pauldron(b, pa):
    """Iron shoulder plate: a domed main plate over a lower one, spikes, a bone claw clasped on top, a rune block."""
    c = SH + V((-0.02, 0.09, 0.11))
    nrm = V((0.0, 0.45, 0.893)).normalized()
    out = V((0, 0.893, -0.45))
    edge = lambda t, th, co: mix(mix(IRON, IRON_D, 0.5 * ss(0.3, 0.0, abs(cos(th)))), IRON_L, ss(0.75, 0.97, abs(cos(th))))
    b.tube([c + V((0.24, 0, 0)) + out * 0.02, c + nrm * 0.03, c + V((-0.24, 0, 0)) + out * 0.02],
           [(0.14, 0.05), (0.25, 0.075), (0.15, 0.05)], pa, edge, up=nrm, k=11, n=20, e=3.2, bend=-0.55, capk=1.3, mat=IRONM)
    lo = c + out * 0.20 - nrm * 0.09
    b.tube([lo + V((0.21, 0, 0)), lo + nrm * 0.02, lo + V((-0.21, 0, 0))], [(0.07, 0.03), (0.13, 0.045), (0.07, 0.03)], pa,
           edge, up=(nrm + out * 1.2).normalized(), k=9, n=16, e=3.2, bend=-0.35, capk=1.3, mat=IRONM)
    for x, o, ln in ((0.20, 0.16, 0.16), (0.0, 0.25, 0.19), (-0.20, 0.16, 0.16), (-0.10, -0.12, 0.14)):
        p = c + V((x, 0, 0)) + out * o + nrm * (0.04 - 0.55 * 0.25 * (o / 0.25) ** 2)
        b.spine(p, p + (nrm * (0.5 if o > 0 else 1) + out * (1.0 if o > 0 else -0.2) + V((x * 1.5, 0, 0))).normalized() * ln, 0.035,
                pa, c0=IRON, c1=IRON_L, mat=IRONM)
    # bone claw: a knuckle on the crest and four fingers spread over the plate
    k0 = c + nrm * 0.105 - out * 0.08
    b.blob(k0, V((0.05, 0, 0)), 0.045, 0.035, pa, bcol, up=nrm)
    for x, o in ((0.20, 0.04), (0.09, 0.15), (-0.07, 0.15), (-0.19, 0.03)):
        tip = c + V((x, 0, 0)) + out * o + nrm * (0.095 - 0.55 * 0.25 * (o / 0.25) ** 2 - 0.3 * x * x)
        mid = k0.lerp(tip, 0.5) + nrm * 0.03
        b.tube([k0, mid, tip], [0.022, 0.02, 0.008], pa, bcol, k=7, n=6, capk=1.5)
    # rune block at the front corner, glowing sign on its face
    rb = c + V((0.25, 0, 0)) - out * 0.10 - nrm * 0.06
    b.blob(rb, V((0.055, 0, 0)), 0.055, 0.06, pa, rim(IRON, IRON_L, 0.6), up=nrm, e=6, n=12, k=6, mat=IRONM)
    b.blob(rb + V((0.045, 0, 0)), nrm * 0.03, 0.03, 0.012, pa, EMBER, up=(1, 0, 0), e=4, n=8, k=5, mat=GLOWM)

# ------------------------------------------------------------------ legs
HIP, ANK = V((-0.14, 0.17, 1.00)), V((-0.06, 0.37, 0.115))
TL, SL = 0.57, 0.55
LPOLE = V((1.0, 0.45, 0.0))
KN, _ = ik2(HIP, ANK, TL, SL, LPOLE)
TOE = ANK + V((0.32, 0.08, -0.075))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KN, 'body', s); bone(sh_, KN, ANK, th_, s); bone(ft, ANK, TOE, sh_, s)
    nrm = (KN - HIP).cross(ANK - KN).normalized()
    b.blob(HIP, (KN - HIP).normalized() * 0.08, 0.085, 0.085, th_, bcol)
    long_bone(b, HIP, KN, 0.058, th_, up=nrm)
    if s < 0:   # a cloth wrap on one thigh only, as in the game's picture
        b.tube([HIP.lerp(KN, 0.42), HIP.lerp(KN, 0.58)], [0.076, 0.073], th_,
               lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * pi * 3) ** 2), n=10, k=7, mat=CLOTH, up=nrm)
    b.blob(KN + nrm.cross(KN - HIP).normalized() * -0.0, (ANK - KN).normalized() * 0.08, 0.09, 0.09, sh_, bcol)
    sd = (ANK - KN).normalized().cross(nrm).normalized()
    for sg, r in ((1, 0.044), (-1, 0.028)):
        mid = KN.lerp(ANK, 0.5) + sd * sg * 0.058
        b.tube([KN + sd * sg * 0.028, mid, ANK + sd * sg * 0.022], [r * 1.5, r, r * 1.4], sh_, bcol, k=11, n=8, up=nrm)
    # foot: ankle, heel, instep and four clawed toes flat on the ground
    b.blob(ANK, (0.07, 0.0, -0.01), 0.07, 0.065, ft, bcol)
    b.blob(ANK + V((-0.07, -0.01, -0.055)), (0.06, 0, -0.005), 0.05, 0.05, ft, bcol)
    fd = V((TOE.x - ANK.x, TOE.y - ANK.y, 0)).normalized()
    sd = V((-fd.y, fd.x, 0))
    for i, (ln, spl) in enumerate(((0.9, -0.34), (1.0, -0.10), (0.95, 0.14), (0.8, 0.40))):
        d = (fd + sd * spl).normalized()
        base = ANK + fd * 0.03 + sd * (i - 1.5) * 0.03 - Z * 0.02
        j1 = ANK + d * 0.24 * ln + sd * (i - 1.5) * 0.045
        j1.z = 0.055
        j2 = j1 + d * 0.12 * ln
        j2.z = 0.035
        long_bone(b, base, j1, 0.026, ft, knob=1.4, n=6); long_bone(b, j1, j2, 0.023, ft, knob=1.4, n=6)
        tip = j2 + d * 0.13
        tip.z = 0.008
        b.spine(j2, tip, 0.026, ft, c0=BONE, c1=IVORY, mid=j2 + d * 0.06 + Z * 0.02)

def build(b):
    build_torso(b)
    build_cloth(b)
    build_cowl(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 14, 24
STRIDE, DUTY = 0.74, 0.44          # a run: each foot is on the ground for less than half the cycle
CLAW_TIP = WR + HD * 0.62          # about where the middle claw ends, in the rest pose

def legs():
    out = []
    for s, sfx in ((1, '.L'), (-1, '.R')):
        out.append(dict(bones=('thigh' + sfx, 'shin' + sfx, 'foot' + sfx), pole=(LPOLE.x, LPOLE.y * s, LPOLE.z),
                        ph=0.0 if s > 0 else 0.5, lift=0.26, s=s, kind='leg'))
        out.append(dict(bones=('uarm' + sfx, 'farm' + sfx, 'hand' + sfx), pole=(APOLE.x, APOLE.y * s, APOLE.z),
                        ph=0.0, lift=0.0, s=s, kind='arm', droop=90))
    return out

def walk(f):
    """A low loping run: the body pitched forward, the arms reaching alternately ahead, opposite to the legs."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    fk = {
        'body': (Ry(d(14 + 2.5 * sin(2 * w + 0.3))) @ Rz(d(4) * sin(w)), (0.04, 0, -0.10 + 0.04 * cos(2 * w + 0.5))),
        'spine': (Rz(-d(5) * sin(w)),),
        'chest': (Rz(-d(9) * sin(w)) @ Rx(d(3) * sin(w + 0.6)),),
        'neck': (Ry(-d(7) + d(2) * sin(2 * w - 0.5)),),
        'head': (Ry(-d(9) + d(3) * sin(2 * w - 1.0)) @ Rz(d(8) * sin(w)),),
        'jaw': (Ry(d(7 + 5 * sin(2 * w - 1.4))),),
        'cloth_f': (Ry(d(16 + 9 * sin(2 * w + 1.0))),),
        'cloth_b': (Ry(d(24 + 11 * sin(2 * w + 2.0))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(4) * sin(2 * w - 0.8 + (0 if s > 0 else 1.2))),)

    def foot(lg):
        if lg['kind'] == 'leg':
            return step(lg, phi, STRIDE, DUTY, swing_out=0.02)
        a = w if lg['s'] > 0 else w + pi
        return V((0.14 - 0.32 * cos(a), -0.05 * lg['s'], -0.10 + 0.16 * max(0.0, sin(a)))), -0.35 * max(0.0, sin(a))
    return fk, foot, {}

def attack(f):
    """Grave Claws: rear back with both claws high (frames 0-7), the left rakes down and forward with the lunge (hit at
    10), the right two and a half frames later; settle and return to the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -13, 's'), (10.5, 15, 'i'), (15, 12, 'o')]))),
                 (c([(7, -0.12, 's'), (10.5, 0.26, 'i'), (15, 0.22, 'o')]), 0, c([(7, 0.05, 's'), (10.5, -0.10, 'i'), (15, -0.08, 'o')]))),
        'spine': (Ry(d(c([(7, -6, 's'), (10.5, 6, 'i'), (15, 4, 'o')]))),),
        'chest': (Rz(d(c([(7, 5, 's'), (10, -14, 'i'), (12.5, 12, 's'), (16, 5, 'o')])))
                  @ Ry(d(c([(7, -8, 's'), (10.5, 8, 'i'), (15, 5, 'o')]))),),
        'neck': (Ry(d(c([(7, 6, 's'), (10.5, -12, 'i'), (15, -9, 'o')]))),),
        'head': (Ry(d(c([(7, 10, 's'), (10.5, -16, 'i'), (15, -10, 'o')]))),),
        'jaw': (Ry(d(c([(6, 4, 's'), (10, 26, 'i'), (15, 14, 'o')]))),),
        'cloth_f': (Ry(d(c([(7, -14, 's'), (11, 22, 'i'), (16, -8, 's'), (20, 4, 's')]))),),
        'cloth_b': (Ry(d(c([(7, -10, 's'), (11.5, 26, 'i'), (17, -8, 's'), (21, 4, 's')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 2.5
        fk['pauld' + sfx] = (Rx(s * d(c([(7, -8, 's'), (10.5, 10, 'i'), (14, -4, 's')], lag))),)
        scales['hand' + sfx] = 1 + c([(7.5, 0.0, 's'), (9.5, 0.45, 'i'), (12, 0.0, 'o')], lag)   # smear on the swing

    def foot(lg):
        if lg['kind'] == 'leg':
            return planted(lg)
        lag = 0.0 if lg['s'] > 0 else 2.5
        x = c([(7, -0.28, 's'), (8.6, 0.30, 'i'), (10, 0.95, 's'), (13, 0.80, 'o')], lag)
        y = c([(7, -0.02, 's'), (10, -0.38, 'i'), (13, -0.55, 'o')], lag)
        z = c([(7, 1.22, 's'), (8.6, 1.25, 's'), (10, 0.42, 'i'), (13, -0.05, 'o')], lag)
        tilt = c([(7, -1.45, 's'), (10, -0.75, 's'), (13, -0.25, 'o')], lag)
        return V((x, y * lg['s'], z)), tilt
    return fk, foot, scales

def claw_seg(sfx):
    """Wrist and claw tip of one hand in world space at the current frame, for the strike trail."""
    def seg(frame):
        arm = bpy.data.objects[UNIT['slug'] + 'Rig']
        s = 1 if sfx == '.L' else -1
        tip = arm.data.bones['hand' + sfx].matrix_local.inverted() @ V((CLAW_TIP.x, CLAW_TIP.y * s, CLAW_TIP.z))
        pb = arm.pose.bones['hand' + sfx]
        return pb.head.copy(), pb.matrix @ tip
    return seg

UNIT = dict(
    slug='crypt_stalker',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/crypt_stalker_idle.png',
    describe='a hunched skeletal ghoul with a red hood, spiked iron shoulder plates, a ragged red loincloth and long clawed bone arms',
    paint_style='aged ivory bone with brown shading, ragged crimson cloth, dark grey iron plates with chipped edges, brown leather belt, glowing red eyes.',
    materials=MATS,
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'pauld', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=(1.0, 0.04, 0.02),
            trails=[dict(seg=claw_seg('.L'), window=(7.5, 14.0), reach=0.85),
                    dict(seg=claw_seg('.R'), window=(10.0, 16.5), reach=0.85)]),
)
run(UNIT, __file__)
