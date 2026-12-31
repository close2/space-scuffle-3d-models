"""Bone Juggernaut (bone_juggernaut, Nocturne Coven): a huge upright skeleton in dark iron plate with bone trim, a
horned helm, a spiked mace in the right hand and a tall wooden shield with a bone emblem on the left arm.
Run: ../kit/unit.sh bone_juggernaut stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ colours and materials
IVORY = L(0.86, 0.78, 0.56); BONE = L(0.74, 0.65, 0.42); BONE_D = L(0.44, 0.35, 0.20)
RED = L(0.50, 0.11, 0.13); RED_L = L(0.64, 0.18, 0.19); RED_D = L(0.26, 0.05, 0.07)
IRON = L(0.28, 0.28, 0.31); IRON_L = L(0.52, 0.53, 0.56); IRON_D = L(0.16, 0.16, 0.18)
LEATHER = L(0.42, 0.22, 0.13); LEATHER_D = L(0.22, 0.12, 0.07); VOID = L(0.09, 0.06, 0.05)
WOOD = L(0.42, 0.26, 0.14); WOOD_L = L(0.55, 0.36, 0.20); WOOD_D = L(0.26, 0.15, 0.08)
EMBER = L(1.0, 0.12, 0.06)
MATS = [
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Glow', color=EMBER, emit=4.0, rough=0.3),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.45),
    dict(name='Leather', rough=0.7, coat=0.1),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Wood', rough=0.75, coat=0.05),
] + EARTH_MATS
MBONE, CLOTH, GLOWM, IRONM, LEATH, HORNM, WOODM = range(7)
EARTH = (7, 8, 9)

def bcol(t, th, co):
    """Aged bone: ivory on top, brown underneath and at the joints."""
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    c = mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.55)
    return mix(c, BONE_D, max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)) * 0.45)

def ccol(t, th, co):
    return mix(mix(RED, RED_L, ss(0.2, 1.0, sin(th)) * 0.6), RED_D, max(ss(0.0, -1.0, sin(th)) * 0.6, ss(0.6, 1.0, t) * 0.5))

def icol(t, th, co):
    """Dark plate: lighter chipped edges where the superellipse turns, darker below."""
    c = mix(IRON, IRON_L, ss(0.72, 0.98, abs(cos(th))) * 0.8)
    return mix(c, IRON_D, ss(0.2, -1.0, sin(th)) * 0.5)

def plate(t, th, co):
    return mix(mix(IRON, IRON_D, 0.5 * ss(0.3, 0.0, abs(cos(th)))), IRON_L, ss(0.75, 0.97, abs(cos(th))))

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
        b.tube([p0, mid, p1], [(w, 0.014), (w * 0.95, 0.014), (w * 0.12, 0.007)], bone, col, up=nrm, k=9, n=8, e=2.6,
               capk=2.0, mat=mat)
        return
    d = (p1 - p0).normalized()
    sd = d.cross(nrm).normalized()
    q = p0.lerp(p1, 0.62) + nrm * sag * 0.8
    b.tube([p0, p0.lerp(q, 0.5) + nrm * sag * 0.6, q], [(w, 0.014), (w, 0.014), (w * 0.9, 0.012)], bone, col, up=nrm, k=6, n=8,
           e=2.6, capk=0.3, mat=mat)
    for sg, ln in ((1, 1.0), (-1, 0.72)):
        tip = q + (p1 - q) * ln + sd * sg * w * 0.55
        b.tube([q + sd * sg * w * 0.45 - d * 0.02, tip], [(w * 0.5, 0.012), (w * 0.06, 0.006)], bone,
               lambda t, th, co: mix(RED, RED_D, 0.3 + 0.6 * t), up=nrm, k=5, n=8, e=2.4, capk=2.5, mat=mat)

def rune(b, c, normal, r, bone):
    """A small glowing red sign in an iron boss."""
    b.spot(c, normal, r, bone, color=EMBER, ring=IRON_D, mat=GLOWM)

# ------------------------------------------------------------------ torso
PEL = V((0, 0, 1.22))
C0, C1 = V((0.0, 0, 1.50)), V((0.0, 0, 2.08))
CU = (C1 - C0).normalized()            # chest axis, toward the neck
CD = V((-CU.z, 0, CU.x))               # dorsal
SH = V((0.0, 0.60, 2.00))

def cp(t):
    return C0.lerp(C1, t)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', PEL, PEL + V((0, 0, 0.14)), 'root')
    bone('spine', (-0.04, 0, 1.36), (-0.06, 0, 1.52), 'body')
    bone('chest', C0 + CD * 0.1, C1 + CD * 0.1, 'spine')
    # pelvis block in dark plate
    b.blob(PEL, (0, 0, 0.16), 0.35, 0.25, 'body', icol, up=(1, 0, 0), e=2.8, n=18, k=8, mat=IRONM)
    beads = lambda nb: (lambda t, th: 0.78 + 0.42 * sin(t * pi * nb) ** 2)
    vcol = lambda nb: (lambda t, th, co: mix(BONE_D, mix(BONE, IVORY, 0.5), sin(t * pi * nb) ** 2))
    # waist: spine in front of a dark leather wrap
    b.tube([(-0.02, 0, 1.30), (-0.03, 0, 1.45), (-0.02, 0, 1.60)], [(0.25, 0.17), (0.22, 0.15), (0.26, 0.17)], 'spine',
           lambda t, th, co: mix(VOID, LEATHER_D, 0.5 * sin(t * pi * 4) ** 2), up=(1, 0, 0), k=7, n=16, mat=LEATH)
    b.tube([(0.14, 0, 1.30), (0.13, 0, 1.45), (0.15, 0, 1.62)], [0.065, 0.06, 0.06], 'spine', vcol(5), up=(1, 0, 0), k=31,
           n=10, mod=beads(5))
    # back plate, the dark inside of the rib cage, ribs and sternum
    b.blob(cp(0.50) + CD * 0.10, CU * 0.37, 0.43, 0.22, 'chest', icol, up=-CD, e=2.7, n=20, k=10, mat=IRONM)
    b.blob(cp(0.52) - CD * 0.03, CU * 0.34, 0.36, 0.25, 'chest', VOID, up=CD, e=2.3, n=16, k=10)
    b.tube([cp(0.24) - CD * 0.29, cp(0.60) - CD * 0.325, cp(0.97) - CD * 0.30], [(0.025, 0.02), (0.06, 0.025), (0.115, 0.03)],
           'chest', bcol, up=CD, k=8, n=10, e=2.5)
    W = (0.29, 0.36, 0.41, 0.44, 0.44, 0.41, 0.36)
    for s in (1, -1):
        b.side = s
        for i, w in enumerate(W):
            t = 0.14 + 0.80 * i / (len(W) - 1)
            f = 0.33 - 0.08 * (i == 0) - 0.03 * (i == 1) - 0.02 * (i == 6)
            pts = [cp(t) + CD * 0.12 + V((0, w * 0.85, 0)), cp(t) - CD * 0.05 + V((0, w, 0)) - CU * 0.03,
                   cp(t) - CD * (f - 0.06) + V((0, w * 0.64, 0)) - CU * 0.065, cp(t) - CD * f + V((0, 0.04, 0)) - CU * 0.075]
            b.tube(pts, [0.036, 0.04, 0.036, 0.03], 'chest', bcol, k=12, n=8, up=CU)
        # leather strap from the boss on the chest up to the collar, with a rune boss
        bs = V((0.27, 0.33, 1.97))
        b.tube([bs + V((-0.03, 0.14, -0.10)), bs, V((0.20, 0.17, 2.10))], [(0.045, 0.015)] * 3, 'chest',
               lambda t, th, co: mix(LEATHER, LEATHER_D, 0.3), up=(1, 0, 0.3), k=7, n=8, e=3, mat=LEATH)
        b.blob(bs, V((0, 0.085, 0)), 0.085, 0.035, 'chest', plate, up=(1, 0, 0.25), e=2.2, n=14, k=8, mat=IRONM)
        rune(b, bs + V((0.03, 0, 0.008)), (1, 0, 0.25), 0.032, 'chest')
    b.side = 1
    # yoke across the shoulders and the gorget
    b.tube([(-0.05, -0.56, 2.02), (-0.05, 0, 2.06), (-0.05, 0.56, 2.02)], [(0.20, 0.10), (0.24, 0.12), (0.20, 0.10)], 'chest',
           icol, up=(0, 0, 1), k=9, n=16, e=3, mat=IRONM)
    b.tube([(0.0, 0, 2.06), (0.01, 0, 2.13), (0.02, 0, 2.19)], [(0.31, 0.29), (0.29, 0.27), (0.25, 0.24)], 'chest',
           lambda t, th, co: mix(icol(t, th, co), IRON_L, ss(0.8, 1.0, t) * 0.7), up=(1, 0, 0), k=5, n=20, e=2.6,
           caps=(True, False), mat=IRONM)
    b.tube([(0.02, 0, 2.19), (0.02, 0, 2.16)], [(0.235, 0.225), (0.20, 0.19)], 'chest', IRON_D, up=(1, 0, 0), n=20, e=2.6,
           caps=(False, True), capk=0.05, mat=IRONM)
    # angular chin plate on the front of the gorget
    b.tube([(0.27, 0, 2.00), (0.31, 0, 2.08), (0.29, 0, 2.17)], [(0.10, 0.025), (0.17, 0.03), (0.15, 0.025)], 'chest', plate,
           up=(1, 0, 0.1), k=5, n=12, e=4, mat=IRONM)

def build_waist(b):
    b.side = 1
    bone('cloth_f', (0.24, 0, 1.24), (0.30, 0, 0.70), 'body')
    bone('cloth_b', (-0.24, 0, 1.24), (-0.32, 0, 0.74), 'body')
    b.tube([(0, 0, 1.28), (0, 0, 1.40)], [(0.375, 0.275), (0.375, 0.275)], 'body',
           lambda t, th, co: mix(LEATHER, LEATHER_D, 0.3 + 0.4 * abs(2 * t - 1)), up=(1, 0, 0), k=4, n=24, e=2.6, mat=LEATH,
           capk=0.1)
    b.tube([(0.26, 0, 1.24), (0.31, 0, 1.34), (0.26, 0, 1.44)], [(0.09, 0.02), (0.12, 0.03), (0.09, 0.02)], 'body',
           plate, up=(1, 0, 0), k=5, n=12, e=5, mat=IRONM)
    b.blob((0.32, 0, 1.34), (0, 0.045, 0), 0.045, 0.04, 'body', IRON_D, up=(1, 0, 0), e=4, n=8, k=5, mat=IRONM)
    for s in (1, -1):
        b.side = s
        for x, y in ((0.20, 0.22), (0.0, 0.375), (-0.20, 0.22)):
            d = V((x, y * 0.6, 0.15)).normalized()
            b.spine(V((x, y, 1.34)), V((x, y, 1.34)) + d * 0.09, 0.028, 'body', c0=IRON, c1=IRON_L, mat=IRONM)
        rag(b, (0.14, 0.24, 1.28), (0.20, 0.30, 0.80), 0.13, 'cloth_f', (0.7, 1, 0.1), 0.03)
        rag(b, (-0.14, 0.24, 1.28), (-0.22, 0.28, 0.86), 0.13, 'cloth_b', (-0.7, 1, 0.1), 0.03)
    b.side = 1
    rag(b, (0.26, 0, 1.28), (0.34, 0, 0.42), 0.21, 'cloth_f', (1, 0, 0.1), 0.04)
    rag(b, (-0.26, 0, 1.28), (-0.36, 0, 0.50), 0.22, 'cloth_b', (-1, 0, 0.1), 0.03)
    # layered plates hanging over the front cloth
    for i, (z, w) in enumerate(((1.20, 0.12), (1.07, 0.11), (0.94, 0.095))):
        x = 0.30 + 0.012 * i + (1.28 - z) * 0.09
        b.tube([(x, 0, z + 0.07), (x + 0.02, 0, z), (x + 0.01, 0, z - 0.09)], [(w, 0.02), (w, 0.025), (w * 0.35, 0.015)],
               'cloth_f', plate, up=(1, 0, 0.1), k=5, n=10, e=4, mat=IRONM, capk=1.0)

# ------------------------------------------------------------------ head
NK = V((0.03, 0, 2.21))                # neck joint; the head is built small and enlarged about it
HC = NK + V((0.035, 0, 0.125))         # centre of the skull, before enlarging
HF = V((1.0, 0, -0.05)).normalized()
HU = V((-HF.z, 0, HF.x))
HS = 1.45
JP = HC - HF * 0.02 - HU * 0.085

def hat(f, u, y=0.0):
    return HC + HF * f + HU * u + V((0, y, 0))

def hsc(p):
    return NK + (V(p) - NK) * HS

def build_head(b):
    b.side = 1
    bone('neck', (0.0, 0, 2.08), NK, 'chest')
    bone('head', NK, hsc(HC + HU * 0.2), 'neck')
    bone('jaw', hsc(JP), hsc(JP + HF * 0.17 - HU * 0.07), 'head')
    b.tube([(0.0, 0, 2.04), (0.02, 0, 2.26)], [0.07, 0.065], 'neck', bcol, n=8, k=9, mod=lambda t, th: 0.8 + 0.4 * sin(t * pi * 3) ** 2)
    at = hat
    with scaled(b, NK, HS):
        # skull: cranium, brow, cheeks, upper jaw
        b.blob(HC + HU * 0.02, HF * 0.17, 0.135, 0.145, 'head', bcol, up=HU, n=18, k=12, e=2.2)
        b.blob(at(0.125, 0.035), V((0, 0.115, 0)), 0.04, 0.035, 'head', mix(BONE, IVORY, 0.6), up=HU, e=2.4, k=8)
        b.blob(at(0.115, -0.085), HF * 0.065, 0.082, 0.045, 'head', bcol, up=HU, e=2.5, k=8, n=14)
        b.blob(at(0.165, -0.03), HU * 0.03 + HF * 0.01, 0.022, 0.02, 'head', VOID, up=HF, k=6, n=8)       # nose hole
        jd = (HF * 0.17 - HU * 0.07).normalized()
        ju = V((-jd.z, 0, jd.x))
        for s in (1, -1):
            b.side = s
            ey = at(0.135, -0.012, 0.062)
            b.blob(ey, V((0, 0.045, 0.004)), 0.036, 0.034, 'head', VOID, up=HF, k=8, n=12)
            b.blob(ey + HF * 0.022, V((0, 0.03, 0.003)), 0.025, 0.024, 'head', EMBER, up=HF, k=6, n=10, mat=GLOWM)
            b.tube([at(0.13, -0.05, 0.10), at(0.02, -0.05, 0.135), at(-0.06, -0.03, 0.12)], [0.022, 0.018, 0.015], 'head', bcol, k=6, n=7)
            for i, (y, ln) in enumerate(((0.012, 0.03), (0.034, 0.03), (0.055, 0.034), (0.07, 0.028), (0.078, 0.026))):
                f = 0.178 - y * y * 9 - (0.03 * (i - 2) if i > 2 else 0)
                p = at(f, -0.115, y)
                b.spine(p + HU * 0.02, p - HU * ln, 0.015, 'head', c0=IVORY, c1=IVORY, mat=MBONE)
            b.tube([JP + V((0, 0.105, 0)) + HU * 0.03, JP + V((0, 0.10, 0)) - HU * 0.02, JP + jd * 0.10 + V((0, 0.075, 0)),
                    JP + jd * 0.17 + V((0, 0.03, 0)), JP + jd * 0.18], [0.02, 0.028, 0.026, 0.028, 0.028], 'jaw', bcol, k=10, n=8, up=ju)
            for i, (y, ln) in enumerate(((0.014, 0.028), (0.036, 0.03), (0.056, 0.026), (0.068, 0.024))):
                p = JP + jd * (0.175 - y * y * 9 - (0.03 * (i - 1) if i > 1 else 0)) + V((0, y, 0))
                b.spine(p - ju * 0.01, p + ju * ln, 0.014, 'jaw', c0=IVORY, c1=IVORY, mat=MBONE)
            # cheek guard of the helm
            b.tube([at(0.045, 0.02, 0.158), at(0.085, -0.07, 0.150), at(0.115, -0.165, 0.115)],
                   [(0.055, 0.012), (0.05, 0.012), (0.02, 0.01)], 'head', plate, up=(0, 1, 0.2), k=6, n=10, e=3, mat=IRONM)
            # horn: out of the side of the helm, curving up and back in
            hp = [at(-0.03, 0.10, 0.14), at(-0.03, 0.13, 0.25), at(-0.025, 0.22, 0.325), at(-0.015, 0.33, 0.315),
                  at(0.0, 0.42, 0.255)]
            b.tube(hp, [0.058, 0.052, 0.042, 0.028, 0.006], 'head', lambda t, th, co: mix(BONE_D, mix(BONE, IVORY, t), 0.35 + 0.65 * t),
                   k=17, n=10, capk=1.5, mat=HORNM, mod=lambda t, th: 1 + 0.08 * sin(t * pi * 9) ** 2 * (1 - t))
            b.tube([at(-0.03, 0.09, 0.13), at(-0.03, 0.12, 0.185)], [0.07, 0.066], 'head', plate, n=10, mat=IRONM)   # horn socket
        b.side = 1
        # helm: a dome open at the front, a rim round the face, a nasal point and a crest of spikes
        b.tube([at(-0.205, 0.07), at(-0.15, 0.07), at(-0.06, 0.07), at(0.02, 0.07), at(0.06, 0.07)],
               [(0.05, 0.05), (0.125, 0.125), (0.168, 0.168), (0.17, 0.172), (0.168, 0.17)], 'head', icol, up=HU, k=11, n=24,
               e=2.2, caps=(True, False), mat=IRONM)
        b.tube([at(0.06, 0.07), at(0.082, 0.07)], [(0.175, 0.178), (0.166, 0.168)], 'head', IRON_L, up=HU, n=24, e=2.2,
               caps=(False, False), mat=IRONM)
        b.tube([at(0.082, 0.07), at(0.07, 0.07)], [(0.166, 0.168), (0.15, 0.152)], 'head', IRON_D, up=HU, n=24, e=2.2,
               caps=(False, False), mat=IRONM)
        b.tube([at(0.06, 0.238), at(0.125, 0.19), at(0.172, 0.06)], [(0.05, 0.016), (0.04, 0.016), (0.008, 0.008)], 'head', plate,
               up=(HF + HU).normalized(), k=6, n=8, e=3, mat=IRONM, capk=1.5)
        for f, ln in ((0.03, 0.10), (-0.06, 0.12), (-0.14, 0.09)):
            p = at(f, 0.07 + 0.165 * sqrt(max(0.0, 1 - (f / 0.21) ** 2)) - 0.01)
            b.spine(p, p + (HU - HF * 0.25 * (f < 0)).normalized() * ln, 0.03, 'head', c0=IRON, c1=IRON_L, mat=IRONM)
    b.side = 1

# ------------------------------------------------------------------ arms, mace and shield
WR = V((0.26, 0.80, 1.20))
UL, FL = 0.50, 0.48
APOLE = V((-1.0, 0.35, 0.1))
EL, _ = ik2(SH, WR, UL, FL, APOLE)
FD = (WR - EL).normalized()
PALM = WR + FD * 0.13
MD = V((0.72, -0.20, -0.66)).normalized()     # the mace hangs forward, down and a little inward
MHEAD = PALM + MD * 0.80
SC = V((0.70, 0.85, 1.06))                    # shield centre, normal, across axis
SN = V((0.87, -0.5, 0.0)).normalized()
SS = Z.cross(SN)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha, pa = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx, 'pauld' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, PALM, fa, s)
    bone(pa, SH + V((-0.02, -0.06, 0.02)), SH + V((-0.04, 0.2, 0.2)), 'chest', s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    b.blob(SH, (EL - SH).normalized() * 0.11, 0.11, 0.11, ua, bcol)
    long_bone(b, SH, EL, 0.068, ua, up=nrm)
    p0, p1 = SH.lerp(EL, 0.34), SH.lerp(EL, 0.62)
    b.tube([p0, p1], [0.092, 0.088], ua, lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * pi * 3) ** 2), n=10, k=7,
           mat=CLOTH, up=nrm, mod=lambda t, th: 1 + 0.06 * sin(t * pi * 3) ** 2)
    rag(b, p1 + V((0.0, 0.04, 0)), p1 + V((-0.03, 0.06, -0.26)), 0.06, ua, (0.3, 1, 0), 0.01, fork=False)
    # elbow cop with a spike, vambrace with a bone frame and horn spikes
    b.blob(EL, (0, 0.0, 0.03), 0.125, 0.125, fa, icol, mat=IRONM, e=2.4)
    b.spine(EL, EL + (V((-1, 0.25, 0.25))).normalized() * 0.27, 0.06, fa, c0=BONE, c1=IVORY)
    sd = FD.cross(nrm).normalized()            # across the forearm, toward the back of the hand
    out = V((0, 1, 0)) - FD * FD.y
    out.normalize()
    b.tube([EL + FD * 0.04, EL.lerp(WR, 0.5), WR - FD * 0.02], [(0.14, 0.135), (0.135, 0.125), (0.11, 0.10)], fa, icol,
           up=out, k=7, n=14, e=3.0, mat=IRONM)
    b.tube([EL + FD * 0.02 + out * 0.12, EL.lerp(WR, 0.5) + out * 0.135, WR - FD * 0.03 + out * 0.105],
           [(0.115, 0.03), (0.10, 0.03), (0.075, 0.025)], fa, bcol, up=out, k=7, n=10, e=3.5)
    b.tube([EL + FD * 0.08 + out * 0.14, EL.lerp(WR, 0.5) + out * 0.155, WR - FD * 0.08 + out * 0.125],
           [(0.07, 0.022), (0.06, 0.022), (0.04, 0.02)], fa, plate, up=out, k=5, n=10, e=4, mat=IRONM)
    rune(b, EL.lerp(WR, 0.5) + out * 0.178, out, 0.028, fa)
    for sg in (1, -1):
        p = EL + FD * 0.03 + out * 0.11 + sd * sg * 0.09
        b.spine(p, p - FD * 0.22 + out * 0.10 + sd * sg * 0.05, 0.045, fa, c0=BONE, c1=IVORY)
    # gauntlet: a closed fist with bone knuckles
    b.blob(WR + FD * 0.10, FD * 0.115, 0.11, 0.10, ha, icol, up=out, e=3.2, n=14, mat=IRONM)
    for i in range(4):
        p = WR + FD * 0.17 + out * 0.075 + sd * (i - 1.5) * 0.05
        b.blob(p, sd * 0.024, 0.028, 0.028, ha, mix(BONE, IVORY, 0.5))
    build_pauldron(b, pa)

def build_pauldron(b, pa):
    """A big domed iron plate over a lower one, bone horns on the rim, a bone wing clasped over the top."""
    piv = SH + V((0.0, 0.06, 0.10))
    with scaled(b, piv, 1.35):
        c = SH + V((-0.02, 0.08, 0.10))
        nrm = V((0.0, 0.45, 0.893)).normalized()
        out = V((0, 0.893, -0.45))
        b.tube([c + V((0.24, 0, 0)) + out * 0.02, c + nrm * 0.03, c + V((-0.24, 0, 0)) + out * 0.02],
               [(0.14, 0.05), (0.25, 0.085), (0.15, 0.05)], pa, plate, up=nrm, k=11, n=20, e=3.2, bend=-0.55, capk=1.3, mat=IRONM)
        lo = c + out * 0.20 - nrm * 0.09
        b.tube([lo + V((0.21, 0, 0)), lo + nrm * 0.02, lo + V((-0.21, 0, 0))], [(0.07, 0.03), (0.13, 0.045), (0.07, 0.03)], pa,
               plate, up=(nrm + out * 1.2).normalized(), k=9, n=16, e=3.2, bend=-0.35, capk=1.3, mat=IRONM)
        # horns: a tall one on the outer crest, shorter ones fore and aft
        for x, o, ln, r in ((0.0, 0.14, 0.40, 0.065), (0.19, 0.14, 0.20, 0.045), (-0.19, 0.14, 0.22, 0.045), (-0.02, 0.27, 0.16, 0.04)):
            p = c + V((x, 0, 0)) + out * o + nrm * (0.05 - 0.55 * 0.25 * (o / 0.25) ** 2)
            d = (nrm * 0.75 + out * 0.75 + V((x * 1.6, 0, 0)) + Z * (0.55 if x == 0.0 and o < 0.2 else 0)).normalized()
            b.spine(p, p + d * ln, r, pa, c0=BONE, c1=IVORY, mid=p + (d + out * 0.25).normalized() * ln * 0.5)
        # bone wing: a knuckle on the crest and four finger bones spread over the plate
        k0 = c + nrm * 0.115 - out * 0.08
        b.blob(k0, V((0.05, 0, 0)), 0.05, 0.04, pa, bcol, up=nrm)
        for x, o in ((0.21, 0.03), (0.10, 0.15), (-0.08, 0.15), (-0.20, 0.02)):
            tip = c + V((x, 0, 0)) + out * o + nrm * (0.10 - 0.55 * 0.25 * (o / 0.25) ** 2 - 0.3 * x * x)
            mid = k0.lerp(tip, 0.5) + nrm * 0.03
            b.tube([k0, mid, tip], [0.026, 0.023, 0.009], pa, bcol, k=7, n=6, capk=1.5)
        rune(b, c + V((0.20, 0, 0)) + out * 0.13 + nrm * 0.02, (0.8, 0.4, 0.45), 0.022, pa)

def build_mace(b):
    """In the right hand: built on the left and mirrored."""
    b.side = -1
    bone('mace', PALM, MHEAD, 'hand.R', -1)
    butt = PALM - MD * 0.30
    b.tube([butt, PALM + MD * 0.55], [0.036, 0.034], 'mace', lambda t, th, co: mix(RED_D, RED, 0.5 * sin(t * pi * 14) ** 2)
           if t < 0.55 else mix(WOOD_D, WOOD, 0.5), n=8, k=23, mat=LEATH)
    b.blob(butt, MD * 0.05, 0.055, 0.055, 'mace', plate, e=3, mat=IRONM)
    b.spine(butt - MD * 0.03, butt - MD * 0.17 + Z * 0.04, 0.035, 'mace', c0=BONE, c1=IVORY)
    b.tube([PALM + MD * 0.50, PALM + MD * 0.64], [0.06, 0.075], 'mace', plate, n=10, e=3, mat=IRONM)
    b.blob(MHEAD, MD * 0.20, 0.20, 0.20, 'mace', lambda t, th, co: mix(IRON_D, IRON, 0.5 + 0.5 * sin(th)), n=16, k=12, mat=IRONM)
    N = 14
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / N
        r = sqrt(1 - z * z)
        a = i * 2.39996
        d = V((r * cos(a), r * sin(a), z))
        if d.dot(MD) < -0.75:
            continue
        b.spine(MHEAD + d * 0.16, MHEAD + d * 0.37, 0.055, 'mace', c0=BONE, c1=IVORY)
    b.side = 1

def spt(u, v, w=0.0):
    return SC + SS * u + Z * v + SN * w

def build_shield(b):
    """On the left forearm: a tall wooden heater shield in an iron rim, with a bone wing-and-ribs emblem."""
    b.side = 1
    bone('shield', WR, WR + V((0, 0, 0.4)), 'farm.L')
    # grip bar from the fist to the board
    b.tube([PALM, spt(-0.08, 0.14, -0.03)], [0.045, 0.045], 'shield', IRON_D, n=8, mat=IRONM)
    OUTL = [(0.0, 0.90), (0.40, 0.83), (0.44, 0.30), (0.42, -0.30), (0.30, -0.68), (0.0, -0.92)]
    vs = [v for _, v in OUTL]

    def half(v):
        for (u0, v0), (u1, v1) in zip(OUTL, OUTL[1:]):
            if v1 <= v <= v0:
                return u0 + (u1 - u0) * (v0 - v) / (v0 - v1)
        return 0.0

    def wood(t, th, co):
        u = (V(co) - SC).dot(SS)
        c = mix(WOOD, WOOD_L, 0.5 + 0.5 * sin(u * 31))
        c = mix(c, WOOD_D, ss(0.6, 1.0, abs(sin(u * 15.7))) * 0.6)
        return mix(c, WOOD_D, 0.55) if sin(th) < 0 else c
    K = 25
    hv = [0.895 - 1.81 * i / (K - 1) for i in range(K)]
    b.tube([spt(0, v) for v in hv], [(max(half(v), 0.012), 0.032) for v in hv], 'shield', wood, up=SN, n=28, e=5,
           mat=WOODM, capk=0.2)
    # iron rim round the outline, corner plates and rivets
    ring = OUTL + [(-u, v) for u, v in reversed(OUTL[1:-1])] + [OUTL[0]]
    pts = []
    for (u0, v0), (u1, v1) in zip(ring, ring[1:]):
        pts += [spt(u0 + (u1 - u0) * j / 4, v0 + (v1 - v0) * j / 4, 0.005) for j in range(4)]
    pts.append(pts[0])
    b.tube(pts, [(0.045, 0.05)] * len(pts), 'shield', plate, up=SN, n=8, e=3.5, caps=(False, False), mat=IRONM)
    for u, v in ((0.0, 0.84), (0.37, 0.78), (-0.37, 0.78), (0.0, -0.84), (0.40, 0.0), (-0.40, 0.0), (0.27, -0.66), (-0.27, -0.66)):
        b.blob(spt(u, v, 0.035), Z * 0.07, 0.07, 0.03, 'shield', plate, up=SN, e=3.5, n=8, k=5, mat=IRONM)
        b.blob(spt(u, v, 0.07), Z * 0.02, 0.02, 0.02, 'shield', IRON_L, up=SN, n=6, k=4, mat=IRONM)
    # emblem: a spine, ribs, two long bones below and a pair of bat-wing hands above
    F = 0.055
    b.tube([spt(0.02, 0.50, F), spt(0.0, 0.10, F + 0.01), spt(0.01, -0.36, F)], [0.042, 0.045, 0.036], 'shield',
           lambda t, th, co: mix(BONE_D, IVORY, sin(t * pi * 9) ** 2), up=SN, k=37, n=8,
           mod=lambda t, th: 0.75 + 0.45 * sin(t * pi * 9) ** 2)
    for sg in (1, -1):
        for i in range(4):
            v = 0.06 - 0.125 * i
            b.tube([spt(0.02 * sg, v, F), spt(0.17 * sg, v + 0.03, F + 0.012), spt(0.31 * sg, v - 0.04, F), spt(0.34 * sg, v - 0.10, F - 0.01)],
                   [0.024, 0.027, 0.024, 0.014], 'shield', bcol, up=SN, k=9, n=6, capk=1.2)
        long_bone(b, spt(0.03 * sg, -0.36, F), spt(0.13 * sg, -0.76, F), 0.026, 'shield', n=7, up=SN)
        sh0, elb = spt(0.03 * sg, 0.46, F), spt(0.25 * sg, 0.66, F)
        long_bone(b, sh0, elb, 0.022, 'shield', n=6, up=SN)
        tips = [spt(0.37 * sg, 0.36, F), spt(0.28 * sg, 0.20, F), spt(0.16 * sg, 0.22, F)]
        for tp in tips:
            b.tube([elb, elb.lerp(tp, 0.5) + SS * sg * 0.03, tp], [0.018, 0.016, 0.006], 'shield', bcol, up=SN, k=7, n=6, capk=1.5)
        for t0, t1 in zip(tips, tips[1:]):      # membranes between the fingers
            m = t0.lerp(t1, 0.5)
            b.tube([elb.lerp(m, 0.15), elb.lerp(m, 0.6), elb.lerp(m, 0.88)], [(0.012, 0.006), (0.05, 0.006), (0.075, 0.006)],
                   'shield', lambda t, th, co: mix(BONE, BONE_D, 0.35), up=SN, k=5, n=6, e=2.5, capk=0.5)

# ------------------------------------------------------------------ legs
HIP, ANK = V((0.0, 0.25, 1.15)), V((-0.02, 0.35, 0.20))
TL, SL = 0.53, 0.53
LPOLE = V((1.0, 0.25, 0.0))
KN, _ = ik2(HIP, ANK, TL, SL, LPOLE)
TOE = ANK + V((0.36, 0.05, -0.135))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KN, 'body', s); bone(sh_, KN, ANK, th_, s); bone(ft, ANK, TOE, sh_, s)
    nrm = (KN - HIP).cross(ANK - KN).normalized()
    td, sd_ = (KN - HIP).normalized(), (ANK - KN).normalized()
    fw = nrm.cross(td).normalized()
    if fw.x < 0:
        fw = -fw
    b.blob(HIP, td * 0.14, 0.17, 0.17, th_, IRON_D, mat=IRONM)
    b.tube([HIP + td * 0.04, HIP.lerp(KN, 0.5), KN - td * 0.04], [(0.175, 0.18), (0.165, 0.17), (0.135, 0.14)], th_,
           lambda t, th, co: mix(IRON_D, IRON, 0.35 + 0.3 * sin(t * pi * 5) ** 2), up=fw, k=7, n=14, e=2.4, mat=IRONM)
    # tasset: a plate with a rune hanging over the outside front of the thigh
    tn = (fw * 0.75 + V((0, 0.7, 0))).normalized()
    tp = HIP + td * 0.20 + tn * 0.175
    b.tube([tp - td * 0.20, tp + tn * 0.015, tp + td * 0.20], [(0.15, 0.03), (0.165, 0.035), (0.09, 0.03)], th_, plate, up=tn, k=7,
           n=12, e=4, mat=IRONM, capk=1.0)
    rune(b, tp + tn * 0.045, tn, 0.03, th_)
    # knee cop with a bone cap, greave with a bone ridge down the front
    b.blob(KN + fw * 0.02, sd_ * 0.13, 0.15, 0.16, sh_, icol, up=fw, e=2.6, mat=IRONM)
    b.blob(KN + fw * 0.15, sd_ * 0.09, 0.085, 0.04, sh_, bcol, up=fw, e=2.6)
    b.spine(KN + fw * 0.15 - sd_ * 0.03, KN + fw * 0.27 - sd_ * 0.13, 0.045, sh_, c0=BONE, c1=IVORY)
    fs = nrm.cross(sd_).normalized()
    if fs.x < 0:
        fs = -fs
    b.tube([KN + sd_ * 0.06, KN.lerp(ANK, 0.45), ANK - sd_ * 0.02], [(0.14, 0.15), (0.15, 0.16), (0.115, 0.12)], sh_, icol, up=fs,
           k=7, n=14, e=2.8, mat=IRONM)
    b.tube([KN + sd_ * 0.13 + fs * 0.145, KN.lerp(ANK, 0.5) + fs * 0.16, ANK - sd_ * 0.07 + fs * 0.12],
           [(0.085, 0.025), (0.075, 0.028), (0.05, 0.022)], sh_, bcol, up=fs, k=7, n=8, e=3.2)
    out = V((0, 1, 0))
    b.tube([KN + sd_ * 0.14 + out * 0.15, KN.lerp(ANK, 0.5) + out * 0.158, ANK - sd_ * 0.09 + out * 0.12],
           [(0.07, 0.022), (0.06, 0.025), (0.035, 0.02)], sh_, bcol, up=out, k=7, n=8, e=3.2)
    # sabaton: ankle, heel, a broad boot and three bone claws
    b.blob(ANK, (0.02, 0.0, -0.05), 0.12, 0.12, ft, IRON_D, mat=IRONM)
    fd = V((TOE.x - ANK.x, TOE.y - ANK.y, 0)).normalized()
    sdw = V((-fd.y, fd.x, 0))
    b.tube([ANK - fd * 0.15 - Z * 0.11, ANK + fd * 0.06 - Z * 0.085, ANK + fd * 0.24 - Z * 0.115, TOE + fd * 0.03],
           [(0.105, 0.085), (0.14, 0.115), (0.145, 0.085), (0.12, 0.055)], ft, icol, up=Z, k=9, n=14, e=3.2, mat=IRONM)
    b.tube([ANK + fd * 0.10 + Z * 0.02, ANK + fd * 0.22 - Z * 0.035], [(0.125, 0.03), (0.135, 0.03)], ft, plate,
           up=(Z + fd * 0.5).normalized(), n=10, e=3.5, mat=IRONM, capk=1.0)
    for i in (-1, 0, 1):
        p = TOE + sdw * i * 0.075 - fd * 0.02 * abs(i) + Z * 0.0
        tip = p + (fd + sdw * i * 0.25).normalized() * 0.15
        tip.z = 0.012
        b.spine(p, tip, 0.045, ft, c0=BONE, c1=IVORY, mid=p.lerp(tip, 0.5) + Z * 0.03)

def build(b):
    build_torso(b)
    build_waist(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    build_mace(b)
    build_shield(b)
    if mode_geometry():
        with extras(b):
            heap(b, MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, peak=MOUND_PEAK, seed=11, clod=0.10)

# ------------------------------------------------------------------ burrowed mode: the earth (world units)
HEAP_PROF = [(0.0, 1.00), (0.22, 0.93), (0.50, 0.72), (0.78, 0.44), (1.0, 0.16)]

def heap(b, c, rx, ry, h, mats, peak=(0.0, 0.0), seed=1, k=1.0, parent='root', clod=0.10):
    """A rough heap of loose earth around the ground point c: radii rx (along X), ry, height h, its top shifted
    by `peak`. The lobed main heap with nine big and six small clumps sits on the bone 'mound', two flank humps
    and three pebbles on 'mound2' (so that a wave can run through the heap), three loose clods of size `clod` on
    the bones CLODS, resting on the rim. The clumps take the three earth materials at random. World units; k
    rescales for a Builder that scales its vertices. 396 vertices. Bone heads are 0.04 below the ground: a
    hidden part is out of sight; in bone space the height is the second scale value."""
    import random
    rng = random.Random(seed)
    c, pk = V(c), V((peak[0], peak[1], 0))
    earth, light, dark = mats
    for nm in ('mound', 'mound2'):
        bone(nm, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), parent)
    m, n = len(HEAP_PROF), 14
    p1, p2, p3 = (rng.uniform(0, 6.28) for _ in range(3))
    thp = atan2(pk.x, pk.y)
    jit = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(m)]

    def lump(t, th):
        i, j = round(t * (m - 1)), round(th * n / (2 * pi)) % n
        lean = min(0.6, pk.length * t / ((rx + ry) / 2 * HEAP_PROF[i][1])) * cos(th - thp)   # the rings lean toward the peak
        return (1 + 0.11 * sin(2 * th + p1) + 0.09 * sin(3 * th + p2 + 2 * t) + 0.06 * sin(5 * th + p3 - 3 * t) + 0.13 * jit[i][j]) * (1 + lean)
    b.tube([(c + V((0, 0, -0.14 + (h + 0.14) * t))) * k for t, _ in HEAP_PROF], [(ry * r * k, rx * r * k) for _, r in HEAP_PROF],
           'mound', (0.3, 0.2, 0.1), n=n, up=(1, 0, 0), capk=0.5, caps=(False, True),
           mat=earth, mod=lump)

    def surf(r):   # height and centre shift of the heap at relative radius r
        for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
            if r1 <= r <= r0:
                t = t0 + (t1 - t0) * (r0 - r) / (r0 - r1)
                return h * t, pk * t
        return h, pk
    R = (rx + ry) / 2

    def chunk(name, p, s, n=5, kk=3, mat=None):
        ax = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.4))).normalized()
        b.blob(p * k, ax * s * 1.25 * k, s * k, s * rng.uniform(0.65, 0.9) * k, name, (0.4, 0.3, 0.2), n=n, k=kk,
               mat=rng.choice((earth, light, light, dark)) if mat is None else mat, e=3.4)
    a0 = rng.uniform(0, 6.28)
    for i in range(2):      # flank humps: they break the round footprint
        a = a0 + pi * i + rng.uniform(-0.5, 0.5)
        s = R * rng.uniform(0.30, 0.38)
        p = c + V((rx * 0.72 * cos(a), ry * 0.72 * sin(a), h * 0.2))
        b.blob(p * k, V((-sin(a), cos(a), 0)) * s * 1.2 * k, s * 0.9 * k, h * rng.uniform(0.50, 0.62) * k, 'mound2', (0.3, 0.2, 0.1),
               up=(0, 0, 1), n=8, k=3, mat=earth if i else dark, e=2.4)
    for i in range(15):     # clumps on the heap: nine big ones, six small ones between them
        big = i < 9
        a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / (9 if big else 6) + (0.0 if big else 0.4)
        r = rng.uniform(0.25, 0.88) if big else rng.uniform(0.10, 0.70)
        z, sh = surf(r)
        s = R * (rng.uniform(0.11, 0.20) * (0.7 + 0.5 * r) if big else rng.uniform(0.065, 0.095))
        chunk('mound', c + sh + V((rx * r * cos(a), ry * r * sin(a), z + s * 0.2)), s, *((5, 3) if big else (4, 2)))
    for i in range(3):      # pebbles beside it
        a = rng.uniform(0, 2 * pi)
        s = R * rng.uniform(0.045, 0.07)
        chunk('mound2', c + V((rx * 1.10 * cos(a), ry * 1.10 * sin(a), s * 0.3)), s, 4, 2)
    for i, nm in enumerate(CLODS):
        a = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / len(CLODS) + 0.9
        p = c + V((rx * 1.05 * cos(a), ry * 1.05 * sin(a), -0.04))
        bone(nm, p, p + V((0, 0, 0.2)), parent)
        chunk(nm, p, clod * rng.uniform(0.8, 1.2), 4, 2, mat=(earth, light, dark)[i % 3])

def earth(fk, scales, grow, height=None, wave=0.0, tilt=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow); wave swells the flank humps against the main heap; tilt is a rotation of the heap."""
    for nm, sg in (('mound', 1.0), ('mound2', -1.0)):
        fk[nm] = (tilt if tilt is not None and nm == 'mound' else Matrix.Identity(4), (0, 0, 0))
        if grow <= 0:
            scales[nm] = HIDE
        else:
            r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
            hh = max(0.02, grow if height is None else height)
            scales[nm] = (r * (1 + 0.5 * sg * wave), hh * (1 + sg * wave), r * (1 + 0.5 * sg * wave))

def fling(fk, scales, name, f, launch, flight, p0, p1=None, apex=0.5, spin=5.0):
    """Keys the clod bone `name` for frame f: in the air from `launch` for `flight` frames on its way from p0 to
    p1 (default: its resting place), shrinking to nothing as it lands; hidden before and after."""
    u = (f - launch) / flight
    head = unitkit.BONES[name][0]
    if 0.0 <= u < 1.0:
        kk = max(HIDE[0], min(1.0, u / 0.12, (1.0 - u) / 0.18))
        fk[name] = (Matrix.Rotation(spin * u, 4, 'X') @ Matrix.Rotation(0.7 * spin * u, 4, 'Y'),
                    toss(p0, head if p1 is None else p1, apex, u) - head)
        scales[name] = (kk, kk, kk)
    else:
        fk[name] = (Matrix.Identity(4), (0, 0, 0))
        scales[name] = HIDE

def no_clods(fk, scales):
    for nm in CLODS:
        fling(fk, scales, nm, 0, -99, 1, (0, 0, 0))

MOUND_C, MOUND_R, MOUND_H, MOUND_PEAK = V((0.36, 0, 0)), (0.98, 1.18), 0.60, (0.22, -0.15)
CLODS = ['clod1', 'clod2', 'clod3']

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 28, 24
STRIDE, DUTY = 0.62, 0.62          # a heavy walk: both feet are on the ground for a quarter of the cycle

def legs():
    return [dict(bones=('thigh' + sfx, 'shin' + sfx, 'foot' + sfx), pole=(LPOLE.x, LPOLE.y * s, LPOLE.z),
                 ph=0.0 if s > 0 else 0.5, lift=0.17, s=s, droop=24) for s, sfx in ((1, '.L'), (-1, '.R'))]

def walk(f):
    """A slow stomp: the trunk drops onto each planted foot and rolls over it, the shoulders counter the hips, the
    mace arm swings, the shield arm stays up."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    fk = {
        'body': (Ry(d(4 + 1.5 * sin(2 * w + 0.6))) @ Rx(d(3.5) * sin(w + 0.5)) @ Rz(d(5) * sin(w)),
                 (0.0, 0.05 * sin(w + 0.5), -0.015 + 0.03 * cos(2 * w + 0.9))),
        'spine': (Rz(-d(4) * sin(w)),),
        'chest': (Rz(-d(8) * sin(w)) @ Rx(-d(3) * sin(w + 0.5)) @ Ry(d(1.5) * sin(2 * w - 0.4)),),
        'neck': (Rz(d(4) * sin(w)),),
        'head': (Rz(d(3) * sin(w)) @ Ry(d(2.5) * sin(2 * w - 0.9)),),
        'cloth_f': (Ry(-d(5 + 7 * sin(2 * w + 0.8))),),
        'cloth_b': (Ry(d(8 + 7 * sin(2 * w + 1.8))),),
        'uarm.R': (Ry(d(4 - 11 * sin(w - 0.3))),),
        'farm.R': (Ry(d(-6 - 8 * sin(w - 0.7))),),
        'mace': (Ry(d(5 * sin(w - 1.2))),),
        'uarm.L': (Ry(d(-3 + 4 * sin(w + 0.3))),),
        'farm.L': (Ry(d(-5 + 3 * sin(w + 0.6))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(3) * sin(2 * w - 0.9 + (0 if s > 0 else 1.2))),)

    def foot(lg):
        return step(lg, phi, STRIDE, DUTY, swing_out=0.03)
    return fk, foot, {}

REL = 10.5      # pose frame at which the glob leaves the jaw

def attack(f):
    """Marrow Spit: rears back with the chest and skull, mace and shield drawn apart (frames 0-8), snaps forward with
    the jaw thrown open and spits at 10.5, holds, then settles into the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    lean = lambda k: c([(8, -22 * k, 's'), (10.5, 24 * k, 'i'), (15, 17 * k, 'o')])   # share of the trunk's pitch
    fk = {
        'body': (Ry(d(lean(0.22))),
                 (c([(8, -0.10, 's'), (10.5, 0.13, 'i'), (15, 0.10, 'o')]), 0, c([(8, 0.02, 's'), (10.5, -0.05, 'i'), (15, -0.04, 'o')]))),
        'spine': (Ry(d(lean(0.32))),),
        'chest': (Ry(d(lean(0.46))),),
        'neck': (Ry(d(c([(8, -10, 's'), (10.5, 6, 'i'), (15, 4, 'o')]))),),
        'head': (Ry(d(c([(8, -14, 's'), (10.5, 3, 'i'), (15, 0, 'o')]))),),
        'jaw': (Ry(d(c([(7, 6, 's'), (9, 14, 's'), (10.5, 46, 'i'), (14, 34, 's'), (19, 4, 'o')]))),),
        'cloth_f': (Ry(d(c([(8, 10, 's'), (11, -20, 'i'), (16, 6, 's'), (20, -3, 's')]))),),
        'cloth_b': (Ry(d(c([(8, -8, 's'), (11.5, 18, 'i'), (17, -6, 's'), (21, 3, 's')]))),),
        # the arms hang against the lean so mace and shield stay off the ground; they spread on the wind-up and the
        # mace is lifted clear of the ground
        'uarm.R': (Ry(d(-0.85 * lean(1.0) + c([(8, -10, 's'), (10.5, -13, 'i'), (15, -9, 'o')])))
                   @ Rx(d(c([(8, -15, 's'), (10.5, -6, 'i'), (15, -3, 'o')]))),),
        'uarm.L': (Ry(d(-0.9 * lean(1.0))) @ Rx(d(c([(8, 11, 's'), (10.5, 3, 'i'), (15, 0, 'o')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(c([(8, -7, 's'), (10.5, 8, 'i'), (14, -3, 's')]))),)
    scales = {'neck': 1 + c([(8, -0.10, 's'), (10.5, 0.45, 'i'), (13, 0.0, 'o')])}   # the skull lunges out of the gorget
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (1.0, 0.05, 0.025)
RELF = REL + 1                                   # scene frame
MOUTH = hsc(hat(0.21, -0.135))
_spit = {}

def _mouth(fr):
    """Mouth position and spit direction; frozen from the release frame on."""
    if 'm' in _spit:
        return _spit['m']
    arm = bpy.data.objects[UNIT['slug'] + 'Rig']
    pb = arm.pose.bones['head']
    inv = arm.data.bones['head'].matrix_local.inverted()
    m = pb.matrix @ (inv @ MOUTH)
    dr = ((pb.matrix @ (inv @ (MOUTH + HF))) - m).normalized()
    dr = V((dr.x, dr.y, 0)).normalized()
    dr = (dr - Z * 0.42).normalized()      # aimed at the ground about four units ahead
    if fr >= RELF:
        _spit['m'] = (m, dr)
    return m, dr

def glob(perp, w, lag=0.0, speed=0.5):
    """One blade of the flying glob (crossed blades make it round; `lag` sweeps the rim back for a rounded nose);
    it stays in the mouth until the release."""
    def seg(fr):
        m, dr = _mouth(fr)
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        p = m + dr * (0.04 + speed * max(0.0, fr - RELF))
        return p + (side * perp[0] + upv * perp[1]) * w - dr * w * lag, p
    return seg

def burst(turn0, ln, rad):
    """Splash at the jaw: a segment from the mouth sweeps once round the spit axis and leaves a cone."""
    def seg(fr):
        m, dr = _mouth(fr)
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        u = (fr - (RELF - 0.75)) / 1.75
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + upv * sin(ang)) * rad
    return seg

def trails():
    out = [dict(seg=burst(0.0, 0.26, 0.24), window=(RELF - 1.75, RELF + 1.0), reach=1.0, sparks=0.05, fade=3.0),
           dict(seg=burst(pi, 0.40, 0.11), window=(RELF - 1.75, RELF + 1.0), reach=1.0, sparks=0, fade=3.0)]
    for i, perp in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        out.append(dict(seg=glob(perp, 0.045), window=(RELF - 2.0, RELF + 7.0), reach=1.0, sparks=0.09 if i == 3 else 0, fade=3.6))
    for perp in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7), (1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append(dict(seg=glob(perp, 0.20, 1.1), window=(RELF - 2.0, RELF + 7.0), reach=1.0, sparks=0, fade=1.25))
    return out

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels: the stock one also blooms the pale bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.25)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Loop that starts and ends exactly in the rest pose: the ribcage heaves, the skull turns slowly from side to
    side and the jaw chatters once, the mace swings a little on its hand, the shield shifts, the rags sway."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {
        'body': (Ry(d(0.5) * sin(w)), (0, 0, -0.010 * (0.5 - 0.5 * cos(w)))),
        'spine': (Ry(d(0.8) * sin(w)),),
        'chest': (Ry(d(-1.4) * sin(w)) @ Rz(d(1.2) * osc(w, 0.7)),),
        'neck': (Rz(d(4.0) * sin(w)),),
        'head': (Rz(d(5.0) * osc(w, 0.5)) @ Ry(d(1.5) * osc(2 * w, 0.8)),),
        'jaw': (Ry(d(9) * curve([(0, 0, 's'), (26, 0, 's'), (29, 1, 's'), (32, 0.2, 's'), (35, 1, 's'), (40, 0, 's')], f)),),
        'cloth_f': (Ry(d(3.0) * osc(w, 1.0)),),
        'cloth_b': (Ry(d(3.0) * osc(w, 1.9)),),
        'uarm.R': (Ry(d(2.0) * osc(w, 0.6)),),
        'farm.R': (Ry(d(2.5) * osc(w, 1.1)),),
        'mace': (Ry(d(4.0) * osc(w, 1.7)) @ Rx(d(2.0) * osc(2 * w, 0.5)),),
        'uarm.L': (Rx(d(1.5) * osc(w, 0.9)),),
        'farm.L': (Ry(d(1.5) * osc(w, 1.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(-2.0) * sin(w)),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the skeleton stands SINK deeper in the ground, shoulders
# drawn in, so that only the horned helm and, held up beside it, the top of the shield stand out of the heap.
SINK, SHIELD_UP = 2.02, 0.80
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BWALK_FRAMES, BATTACK_FRAMES = 36, 30, 48, 28, 24
BTRAVEL = 0.40
CLOD_FROM = [MOUND_C + V((0.4 * cos(a), 0.5 * sin(a), 0.15)) for a in (0.6, 2.7, 4.6)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, fwd=0.0, nod=0.0, turn=0.0, jaw=0.0, shield=0.0, crouch=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs tread and
    the arms work with phase w; lift, fwd, and yaw, pitch, roll (degrees) move the trunk on top; crouch bends the
    knees; nod and turn (degrees) move the skull, jaw opens it; shield (degrees) tips the shield."""
    d = radians
    v = u * u * (3 - 2 * u)
    fk = {
        'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(pitch)), (fwd, 0, lift - crouch - SINK * u)),
        'chest': (Ry(d(4 * v)),),
        'neck': (Rz(d(0.5 * turn)),),
        'head': (Rz(d(0.5 * turn)) @ Ry(d(6 * v + nod)),),
        'jaw': (Ry(d(jaw)),),
        'cloth_f': (Ry(d(-12 * churn * (0.5 + 0.5 * sin(w)))),),
        'cloth_b': (Ry(d(12 * churn * (0.5 + 0.5 * sin(w + 1.0)))),),
        # the mace arm hangs in against the hip, the shield arm lifts the shield up and tips it over the heap
        'uarm.R': (Rx(d(-14 * v)) @ Ry(d(10 * churn * sin(w))),),
        'farm.R': (Ry(d(-8 * churn * (0.5 + 0.5 * sin(w + 0.6)))),),
        'mace': (Ry(d(-12 * v + 8 * churn * sin(w + 1.2))),),
        'uarm.L': (Rx(d(10 * v)) @ Ry(d(-6 * churn * sin(w))),),
        'shield': (Rx(d(-16 * v)) @ Ry(d(18 * v + shield)), (0.10 * v, -0.22 * v, SHIELD_UP * v)),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(14 * v)), (0, -s * 0.16 * v, -0.30 * v))

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        return V((0.05 * churn * sin(ph), 0, -SINK * u + 0.10 * churn * max(0.0, cos(ph)) * (1 - u))), 0.0
    return fk, foot, {}

def burrowed_enter(f):
    """From the rest pose: the skeleton braces, crouches and treads itself into the ground, twisting from side to
    side, while the heap spreads and rises around it and three clods fly up; the shield is lifted clear as the
    helm goes down. It ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (30, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (24, 1, 's'), (32, 0, 's')], f)
    crouch = curve([(0, 0, 's'), (6, 0.16, 's'), (18, 0.10, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, yaw=7.0 * churn * sin(2 * pi * f / 6),
                                roll=2.0 * churn * sin(2 * pi * f / 6 + 1.2), crouch=crouch,
                                pitch=curve([(0, 0, 's'), (6, 6, 's'), (22, 3, 's'), (32, 0, 's')], f),
                                nod=curve([(0, 0, 's'), (6, 8, 's'), (20, -4, 's'), (33, 0, 's')], f))
    earth(fk, scales, curve([(4, 0, 's'), (28, 1, 'o')], f), curve([(4, 0, 's'), (20, 0.7, 's'), (28, 1.08, 's'), (34, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 7 + 6 * i, 10, CLOD_FROM[i], apex=0.8 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the helm rises and sinks a little and turns slowly as if watching, the shield
    top shifts."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.014 * sin(w), turn=9.0 * sin(w), nod=1.5 * osc(2 * w, 0.6), shield=2.0 * osc(w, 1.2))
    earth(fk, scales, 1.0, 1.0 + 0.025 * sin(w))
    no_clods(fk, scales)
    return fk, foot, scales

def burrowed_walk(f):
    """A moving heap: the earth swells and rocks as a low wave runs through it, helm and shield top sway and bob
    with it as if wading, and clods tumble off the front and are left behind."""
    w = 2 * pi * f / BWALK_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.035 * sin(2 * w), roll=3.0 * sin(w), pitch=1.5 * sin(2 * w + 0.8),
                                yaw=4.0 * sin(w + 0.5), turn=-4.0 * sin(w + 0.5), nod=2.0 * sin(2 * w - 0.6), shield=4.0 * sin(w - 0.9))
    earth(fk, scales, 1.0, 1.0 + 0.07 * sin(2 * w + 0.5), wave=0.07 * sin(2 * w - 1.2),
          tilt=Ry(radians(1.5) * sin(2 * w)) @ Rx(radians(1.2) * sin(w)))
    for i, nm in enumerate(CLODS):
        a = (0.7, -0.8, 0.0)[i]
        p0 = MOUND_C + V((0.60 * cos(a), 0.75 * sin(a), 0.36))
        fling(fk, scales, nm, f, 1 + 8 * i, 9, p0, p0 + V((-0.55 - BTRAVEL * 9 / BWALK_FRAMES, 0.6 * sin(a), -0.38)), apex=0.2, spin=4.0)
    return fk, foot, scales

BA_REL = 9.5     # pose frame at which the glob leaves the jaw

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the helm ducks, then the skull thrusts up out of the heap with the jaw thrown
    open and spits at 9.5; the heap heaves, two clods jump, and the skull sinks back."""
    fk, foot, scales = burrowed(1.0, lift=bc([(5, -0.06, 's'), (BA_REL, 0.30, 'i'), (14, 0.24, 'o')], f),
                                fwd=bc([(5, -0.04, 's'), (BA_REL, 0.10, 'i'), (14, 0.07, 'o')], f),
                                pitch=bc([(5, -4, 's'), (BA_REL, 7, 'i'), (14, 5, 'o')], f),
                                nod=bc([(5, -12, 's'), (BA_REL, 4, 'i'), (14, 2, 'o')], f),
                                jaw=bc([(6, 8, 's'), (BA_REL, 46, 'i'), (13, 34, 's'), (18, 4, 'o')], f),
                                shield=bc([(5, -4, 's'), (BA_REL, 8, 'i'), (15, 3, 'o')], f))
    scales['neck'] = 1 + bc([(5, -0.08, 's'), (BA_REL, 0.40, 'i'), (13, 0.10, 'o')], f)
    earth(fk, scales, 1.0 + bc([(BA_REL, 0.05, 'i'), (13, 0.02, 'o')], f), 1.0 + bc([(5, -0.05, 's'), (BA_REL, 0.22, 'i'), (14, 0.05, 'o')], f))
    for i, nm in enumerate(CLODS):
        p0 = MOUND_C + V((0.1, 0.45 - 0.45 * i, 0.4))
        fling(fk, scales, nm, f, BA_REL - 1.5 + i if i != 1 else -99, 9, p0, p0 + V((0.3, 0.9 - 0.9 * i, -0.44)), apex=0.5)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the skeleton climbs out with treading legs, twisting the
    earth off, while the soil spreads flat and vanishes; it settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (19, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (17, 1, 's'), (24, 0, 's')], f)
    shake = curve([(10, 0, 's'), (15, 1, 's'), (21, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (19, 0.03, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=6.0 * shake * sin(2 * pi * f / 5),
                                crouch=curve([(0, 0, 's'), (16, 0.04, 's'), (22, 0.12, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                pitch=curve([(0, 0, 's'), (8, -4, 's'), (21, 4, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                nod=curve([(0, 0, 's'), (8, -8, 's'), (21, 5, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (18, 1.2, 's')], f)
    earth(fk, scales, g if f < 19 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (18, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 2 + 2 * i, 10, CLOD_FROM[i], apex=1.0 - 0.15 * (i % 2))
    return fk, foot, scales

# the burrowed spit: as the Attack's, from the skull that has pushed out of the heap, aimed flatter
BRELF = BA_REL + 1
_bspit = {}

def _bmouth(fr):
    if 'm' in _bspit:
        return _bspit['m']
    arm = bpy.data.objects[UNIT['slug'] + 'Rig']
    pb = arm.pose.bones['head']
    inv = arm.data.bones['head'].matrix_local.inverted()
    m = pb.matrix @ (inv @ MOUTH)
    dr = ((pb.matrix @ (inv @ (MOUTH + HF))) - m).normalized()
    dr = (V((dr.x, dr.y, 0)).normalized() - Z * 0.10).normalized()
    if fr >= BRELF:
        _bspit['m'] = (m, dr)
    return m, dr

def bglob(perp, w, lag=0.0, speed=0.5):
    def seg(fr):
        m, dr = _bmouth(fr)
        side = dr.cross(Z).normalized()
        p = m + dr * (0.04 + speed * max(0.0, fr - BRELF))
        return p + (side * perp[0] + side.cross(dr) * perp[1]) * w - dr * w * lag, p
    return seg

def bburst(turn0, ln, rad):
    def seg(fr):
        m, dr = _bmouth(fr)
        side = dr.cross(Z).normalized()
        u = (fr - (BRELF - 0.75)) / 1.75
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + side.cross(dr) * sin(ang)) * rad
    return seg

def btrails():
    out = [dict(seg=bburst(0.0, 0.26, 0.24), window=(BRELF - 1.75, BRELF + 1.0), reach=1.0, sparks=0.05, fade=3.0),
           dict(seg=bburst(pi, 0.40, 0.11), window=(BRELF - 1.75, BRELF + 1.0), reach=1.0, sparks=0, fade=3.0)]
    for i, perp in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
        out.append(dict(seg=bglob(perp, 0.045), window=(BRELF - 2.0, BRELF + 7.0), reach=1.0, sparks=0.09 if i == 3 else 0, fade=3.6))
    for perp in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7), (1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append(dict(seg=bglob(perp, 0.20, 1.1), window=(BRELF - 2.0, BRELF + 7.0), reach=1.0, sparks=0, fade=1.25))
    return out

UNIT = dict(
    slug='bone_juggernaut',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/bone_juggernaut_idle.png',
    describe='a huge upright skeleton warrior in dark iron plate armour trimmed with yellowed bone, an exposed bone ribcage, a horned iron helm over a skull with glowing red eyes, a spiked iron mace in its right hand and a tall iron-rimmed wooden shield with a bone bat-wing emblem on its left arm',
    paint_style='dark grey iron plates with chipped lighter edges and rivets, yellowed ivory bone trim and ribs with brown shading, ragged crimson loincloth, brown leather belts, brown wooden shield planks, small glowing red runes, glowing red eyes.',
    materials=MATS,
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'pauld', 'thigh', 'shin', 'foot', 'mace', 'shield'),
    legs=legs,
    frame=((0.415, 0.005, 1.505), 3.01),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedWalk': dict(frames=BWALK_FRAMES, pose=burrowed_walk, loop=True, travel=BTRAVEL),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=FXC, trails=trails()), dict(clip='BurrowedAttack', color=FXC, trails=btrails())],
)
run(UNIT, __file__)
