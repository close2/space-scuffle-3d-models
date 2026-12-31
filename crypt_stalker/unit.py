"""Crypt Stalker (crypt_stalker, Nocturne Coven): a standing, hunched skeleton in a red hood with iron shoulder plates.
Run: ../kit/unit.sh crypt_stalker stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit as K, json

# a fifth paint view from behind (the kit has side, side_body, top and front)
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    f = VIEWS['front']
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)
    # the view from above is painted without arms and legs: Flow invented limbs in the full one
    VIEWS['top_body'] = VIEWS.pop('top')[:6] + (True,)

def write_jobs(unit):
    extra, top = VIEWS.pop('back'), VIEWS.pop('top_body')
    _write_jobs(unit)
    VIEWS['back'], VIEWS['top_body'] = extra, top
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face and eyes are NOT visible; we see the back of the red hood, the three bone spines on the hunched back, the torn red cape, the backs of the iron shoulder plates, the spine, the back of the belt and loincloth, the backs of the arms and legs and the heels')}
    jobs['paint_top_body'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_top_body.png'), front['ref'][1]],
                              'prompt': front['prompt'].replace('an exact front view', 'an exact top-down view from straight above of the head, shoulders and trunk alone, with the arms and legs deliberately left out. The head is on the right and looks to the right: we see the bare cream crown and forehead of the skull, the red hood covering only the back of the skull and ending in a point, the two broad flat iron shoulder plates from above, each with a raised rim, short spikes and a small flat bone ornament, the red cloth collar, the bone spines of the back and the red rags of the loincloth').replace('Flat even #808080', 'Do not add arms, hands, legs or feet: the body stays without them, exactly as rendered. Flat even #808080')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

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
    dict(name='Rune', color=L(0.85, 0.10, 0.06), emit=1.3, rough=0.4),
]
MBONE, CLOTH, GLOWM, IRONM, LEATH, HORNM, RUNEM = range(7)
CREAM = L(0.86, 0.80, 0.60)
X = V((1, 0, 0))

def bcol(t, th, co):
    """Aged bone: ivory on top, brown underneath and at the joints."""
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    c = mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.55)
    return mix(c, BONE_D, max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)) * 0.45)

def ccol(t, th, co):
    return mix(mix(RED, RED_L, ss(0.2, 1.0, sin(th)) * 0.6), RED_D, max(ss(0.0, -1.0, sin(th)) * 0.6, ss(0.6, 1.0, t) * 0.5))

def long_bone(b, p0, p1, r, bone, knob=1.7, n=10, up=None):
    """A limb bone: thin shaft, knobby ends."""
    keys = [(0, (r * knob * 0.8,) * 2), (0.08, (r * knob,) * 2), (0.26, (r,) * 2), (0.74, (r * 0.95,) * 2),
            (0.92, (r * knob,) * 2), (1, (r * knob * 0.8,) * 2)]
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
# The rest pose stands: legs apart and a little bent, the spine leaning forward into a hunched upper back,
# wide shoulders, the long arms hanging out to the sides with the hands at knee height.
PEL = V((-0.10, 0, 1.06))
C0, C1 = V((-0.08, 0, 1.36)), V((0.14, 0, 1.84))
CU = (C1 - C0).normalized()            # chest axis, toward the neck
CD = V((-CU.z, 0, CU.x))               # dorsal
NK = V((0.24, 0, 1.90))                # neck joint
HC = V((0.41, 0, 1.89))                # centre of the skull
HF = V((1.0, 0, -0.10)).normalized()  # the face looks forward
HU = V((-HF.z, 0, HF.x))
HS = 1.5                               # the head is built small and enlarged about the neck joint
SH = V((0.08, 0.50, 1.76))

def cp(t):
    return C0.lerp(C1, t)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', PEL, PEL + V((0, 0, 0.12)), 'root')
    bone('spine', (-0.10, 0, 1.13), (-0.17, 0, 1.40), 'body')
    bone('chest', C0 + CD * 0.1, C1 + CD * 0.1, 'spine')
    # pelvis: two wings and the sacrum
    b.blob(PEL + V((0, 0, 0.0)), (0, 0.20, 0), 0.10, 0.10, 'body', bcol, up=(1, 0, 0.3), e=2.4, n=14, k=10)
    for s in (1, -1):
        b.side = s
        b.blob(PEL + V((-0.01, 0.15, 0.10)), (0.10, 0.03, 0.02), 0.05, 0.11, 'body', bcol, up=(0.1, 0.35, 1), e=2.4)
    b.side = 1
    beads = lambda nb: (lambda t, th: 0.74 + 0.46 * sin(t * pi * nb) ** 2)
    vcol = lambda nb: (lambda t, th, co: mix(BONE_D, mix(BONE, IVORY, 0.5), sin(t * pi * nb) ** 2))
    b.tube([(-0.10, 0, 1.08), (-0.11, 0, 1.25), C0 + CD * 0.13], [0.075, 0.07, 0.065], 'spine', vcol(5), up=(1, 0, 0), k=41,
           n=10, mod=beads(5))
    b.tube([cp(-0.06) + CD * 0.13, cp(0.5) + CD * 0.15, cp(1.05) + CD * 0.11], [0.06, 0.06, 0.05], 'chest', vcol(8),
           up=CD, k=49, n=10, mod=beads(8))
    # a dark core behind the ribs, then ribs and sternum
    b.blob(cp(0.58) + CD * 0.0, CU * 0.26, 0.17, 0.10, 'chest', VOID, up=CD, e=2.3, n=14, k=10)
    b.tube([cp(0.36) - CD * 0.265, cp(0.95) - CD * 0.20], [(0.05, 0.026), (0.065, 0.026)], 'chest', bcol, up=CD, k=6, n=8, e=2.5)
    W = (0.21, 0.27, 0.31, 0.33, 0.32, 0.29, 0.23)
    for s in (1, -1):
        b.side = s
        for i, w in enumerate(W):
            t = 0.14 + 0.82 * i / (len(W) - 1)
            f = 0.27 - 0.08 * (i == 0) - 0.03 * (i == 1) - 0.03 * (i == 6)
            pts = [cp(t) + CD * 0.13 + V((0, 0.03, 0)), cp(t) + CD * 0.10 + V((0, w * 0.82, 0)) - CU * 0.015,
                   cp(t) - CD * 0.04 + V((0, w, 0)) - CU * 0.05, cp(t) - CD * (f - 0.04) + V((0, w * 0.62, 0)) - CU * 0.09,
                   cp(t) - CD * f + V((0, 0.03, 0)) - CU * 0.10]
            b.tube(pts, [0.03, 0.037, 0.037, 0.032, 0.026], 'chest', bcol, k=13, n=8, up=CU)
        # collar bone and shoulder blade
        b.tube([cp(0.95) - CD * 0.19 + V((0, 0.03, 0)), SH.lerp(cp(0.95) - CD * 0.19, 0.45) + V((0.03, 0, 0.03)), SH],
               [0.03, 0.028, 0.04], 'chest', bcol, k=7, n=7)
        b.blob(SH + V((-0.13, -0.10, -0.06)), (0.02, 0.03, 0.13), 0.10, 0.025, 'chest', bcol, up=(-1, 0.2, 0.3), e=2.3)
    b.side = 1

def runecol(t, th, co):
    """Cream strip with two red signs on its outer face."""
    sign = (0.22 < t < 0.40 or 0.50 < t < 0.68) and sin(th) > 0.3 and abs(cos(th)) < 0.75
    return L(0.70, 0.10, 0.08) if sign else mix(CREAM, BONE, ss(0.7, 1.0, t))

def build_cloth(b):
    b.side = 1
    bone('cloth_f', (0.06, 0, 1.12), (0.13, 0, 0.60), 'body')
    bone('cloth_b', (-0.26, 0, 1.10), (-0.34, 0, 0.62), 'body')
    # belt with a square iron buckle and spiked studs
    b.tube([(-0.10, 0, 1.075), (-0.10, 0, 1.165)], [(0.235, 0.17), (0.235, 0.17)], 'body',
           lambda t, th, co: mix(LEATHER, LEATHER_D, 0.3 + 0.4 * abs(2 * t - 1)), up=(1, 0, 0), k=4, n=22, e=2.6, mat=LEATH,
           capk=0.1)
    b.tube([(0.065, 0, 1.12), (0.095, 0, 1.12)], [(0.085, 0.075), (0.085, 0.075)], 'body', rim(IRON, IRON_L, 0.5), up=(0, 0, 1),
           n=12, e=6, mat=IRONM, capk=0.15)
    b.tube([(0.095, 0, 1.12), (0.108, 0, 1.12)], [(0.05, 0.04), (0.05, 0.04)], 'body', LEATHER_D, up=(0, 0, 1), n=8, e=6,
           mat=LEATH, capk=0.1)
    for s in (1, -1):
        b.side = s
        for x, y in ((0.03, 0.16), (-0.10, 0.235), (-0.23, 0.16)):
            d = V((x + 0.10, y * 0.6, 0.20)).normalized()
            b.spine(V((x, y, 1.12)), V((x, y, 1.12)) + d * 0.12, 0.03, 'body', c0=IRON, c1=IRON_L, mat=IRONM)
        # hip rags, short
        rag(b, (-0.03, 0.235, 1.09), (0.0, 0.31, 0.72), 0.12, 'cloth_f', (0.5, 1, 0.1), 0.03)
        rag(b, (-0.17, 0.235, 1.09), (-0.22, 0.30, 0.80), 0.11, 'cloth_b', (-0.5, 1, 0.1), 0.03)
        rag(b, (0.045, 0.12, 1.09), (0.11, 0.17, 0.62), 0.10, 'cloth_f', (1, 0.3, 0.1), 0.03, fork=False)
        # cream rune strips in front of the loincloth
        rag(b, (0.085, 0.075, 1.08), (0.175, 0.085, 0.72), 0.05, 'cloth_f', (1, 0.1, 0.15), 0.02, col=runecol, fork=False)
    b.side = 1
    rag(b, (0.06, 0, 1.09), (0.15, 0, 0.44), 0.17, 'cloth_f', (1, 0, 0.1), 0.04)
    rag(b, (-0.26, 0, 1.09), (-0.34, 0, 0.52), 0.17, 'cloth_b', (-1, 0, 0.1), 0.03)

def build_cowl(b):
    """The short torn cape on the shoulders, and the three bone spines of the upper back coming through it."""
    b.side = 1
    drape = lambda t, th, co: mix(mix(RED, RED_L, ss(0.0, 1.0, sin(th)) * 0.5), RED_D, 0.45 * sin(th * 5) ** 2 + 0.3 * (1 - t))
    b.tube([cp(0.80) - CD * 0.04, cp(0.94) - CD * 0.02, cp(1.08) + CD * 0.04 + V((0.04, 0, 0))],
           [(0.33, 0.27), (0.31, 0.25), (0.16, 0.13)], 'chest', drape, up=CD, k=9, n=22, e=2.3, mat=CLOTH, capk=0.4,
           mod=lambda t, th: 1 + 0.035 * sin(th * 5) * (1 - t))
    # torn ends hanging over the chest and the back
    fr = cp(0.82) - CD * 0.30
    for y, ln, w in ((0.0, 0.24, 0.10), (0.13, 0.13, 0.09), (-0.13, 0.17, 0.09), (0.24, 0.16, 0.08), (-0.24, 0.10, 0.08)):
        p = fr + V((-(abs(y) ** 2) * 1.6, y, 0))
        rag(b, p, p - CU * ln - CD * 0.02, w, 'chest', -CD + V((0, y * 1.5, 0)), 0.015, fork=(y == 0.0))
    bk = cp(0.82) + CD * 0.24
    for y, ln, w in ((0.0, 0.34, 0.11), (0.16, 0.24, 0.10), (-0.16, 0.28, 0.10)):
        p = bk + V((abs(y) * 0.25, y, 0))
        rag(b, p, p - CU * ln, w, 'chest', CD + V((0, y, 0)), 0.01, fork=(y != 0.0))
    for t, ln, r in ((0.62, 0.30, 0.075), (0.82, 0.38, 0.085), (1.0, 0.26, 0.07)):
        p = cp(t) + CD * 0.14
        d = (CD + Z * 0.85 - CU * 0.1).normalized()
        b.spine(p, p + d * (ln + 0.10), r, 'chest', c0=BONE, c1=IVORY, mid=p + CD * (ln + 0.10) * 0.55, mat=MBONE)

def build_head(b):
    b.side = 1
    bone('neck', (0.10, 0, 1.895), NK, 'chest')
    bone('head', NK, HC + HU * 0.2, 'neck')
    JP = HC - HF * 0.02 - HU * 0.085
    bone('jaw', NK + (JP - NK) * HS, NK + (JP + HF * 0.17 - HU * 0.08 - NK) * HS, 'head')
    b.tube([(0.05, 0, 1.905), (0.28, 0, 1.895)], [0.055, 0.05], 'neck', bcol, n=8, k=9, mod=lambda t, th: 0.8 + 0.4 * sin(t * pi * 4) ** 2)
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
            b.blob(ey, V((0, 0.05, 0.004)), 0.042, 0.038, 'head', VOID, up=HF, k=8, n=12)
            b.blob(ey + HF * 0.022, V((0, 0.027, 0.003)), 0.022, 0.022, 'head', EMBER, up=HF, k=6, n=10, mat=GLOWM)
            b.tube([at(0.13, -0.05, 0.10), at(0.02, -0.05, 0.135), at(-0.06, -0.03, 0.12)], [0.022, 0.018, 0.015], 'head', bcol, k=6, n=7)
            # upper teeth
            for i, (y, ln) in enumerate(((0.012, 0.035), (0.034, 0.033), (0.055, 0.055), (0.07, 0.03), (0.078, 0.028))):
                f = 0.178 - y * y * 9 - (0.03 * (i - 2) if i > 2 else 0)
                p = at(f, -0.115, y)
                b.spine(p + HU * 0.02, p - HU * ln, 0.014, 'head', c0=IVORY, c1=IVORY, mat=MBONE)
            # lower jaw, hanging open
            jd = (HF * 0.17 - HU * 0.115).normalized()
            ju = V((-jd.z, 0, jd.x))
            b.tube([JP + V((0, 0.105, 0)) + HU * 0.03, JP + V((0, 0.10, 0)) - HU * 0.02, JP + jd * 0.10 + V((0, 0.075, 0)),
                    JP + jd * 0.17 + V((0, 0.03, 0)), JP + jd * 0.18], [0.02, 0.026, 0.024, 0.026, 0.026], 'jaw', bcol, k=10, n=8, up=ju)
            for i, (y, ln) in enumerate(((0.014, 0.03), (0.036, 0.045), (0.056, 0.028), (0.068, 0.026))):
                p = JP + jd * (0.175 - y * y * 9 - (0.03 * (i - 1) if i > 1 else 0)) + V((0, y, 0))
                b.spine(p - ju * 0.01, p + ju * ln, 0.013, 'jaw', c0=IVORY, c1=IVORY, mat=MBONE)
        b.side = 1
        # hood: it covers only the back of the skull and the neck and ends in a point behind. Its rim lies behind the
        # brow and the cheekbones, so the crown, the forehead and the whole face are bare from every side and from above.
        def hcol(t, th, co):
            c = mix(RED, RED_L, ss(-0.1, 1.0, sin(th)) * 0.55)
            return mix(c, RED_D, ss(0.3, -1.0, sin(th)) * 0.5)
        b.tube([at(-0.32, 0.10), at(-0.23, 0.05), at(-0.13, 0.025), at(-0.07, 0.02), at(-0.03, 0.022)],
               [(0.025, 0.03), (0.10, 0.11), (0.15, 0.16), (0.158, 0.168), (0.156, 0.166)], 'head', hcol, up=HU, k=13, n=24,
               e=2.1, caps=(True, False), mat=CLOTH)
        b.tube([at(-0.038, 0.022), at(-0.006, 0.024)], [(0.166, 0.176), (0.158, 0.168)], 'head', mix(RED, RED_L, 0.5), up=HU, n=24,
               e=2.1, caps=(False, False), mat=CLOTH)                                     # hem
        b.blob(at(-0.08, -0.05), HF * 0.10, 0.125, 0.08, 'head', VOID, up=HU, n=14, k=8, e=2.1, mat=CLOTH)
        # the fold of the hood under the chin, lying on the collar, with torn ends hanging onto the chest
        b.tube([at(0.07, -0.20), at(-0.01, -0.235), at(-0.12, -0.22)], [(0.08, 0.03), (0.15, 0.045), (0.17, 0.05)], 'neck', hcol,
               up=HU, k=7, n=14, mat=CLOTH, e=2.3)
        for y, ln, w in ((0.0, 0.15, 0.07), (0.09, 0.10, 0.06), (-0.09, 0.12, 0.06)):
            p = at(0.045 - abs(y) * 0.4, -0.215, y)
            rag(b, p, p - HU * ln - HF * 0.04, w, 'neck', HF, 0.01, fork=(y == 0.0))
        # the sides of the hood drape from behind the cheekbones down onto the shoulders
        for s in (1, -1):
            b.side = s
            rag(b, at(-0.03, -0.07, 0.15), at(-0.10, -0.27, 0.21), 0.10, 'neck', (0.2, 1, 0.3), 0.015, fork=False)
    b.side = 1

# ------------------------------------------------------------------ arms
WR = V((0.16, 0.90, 0.93))
UL, FL = 0.54, 0.56
APOLE = V((-0.5, 1.0, 0.15))
EL, _ = ik2(SH, WR, UL, FL, APOLE)
HD = V((0.12, 0.0, -1.0)).normalized()     # the hand hangs down
PALM = WR + HD * 0.18
HAND_S = 1.22

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha, pa = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx, 'pauld' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, PALM, fa, s)
    bone(pa, SH + V((-0.02, -0.06, 0.02)), SH + V((-0.04, 0.16, 0.16)), 'chest', s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    wrap = lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * pi * 3) ** 2)
    b.blob(SH, (EL - SH).normalized() * 0.09, 0.095, 0.095, ua, bcol)
    long_bone(b, SH, EL, 0.06, ua, up=nrm)
    # cloth wound round the upper arm, with a loose end
    p0, p1 = SH.lerp(EL, 0.36), SH.lerp(EL, 0.56)
    b.tube([p0, p1], [0.078, 0.076], ua, wrap, n=10, k=7, mat=CLOTH, up=nrm, mod=lambda t, th: 1 + 0.06 * sin(t * pi * 3) ** 2)
    rag(b, p1 + V((0.0, -0.05, -0.02)), p1 + V((0.02, -0.08, -0.28)), 0.06, ua, (0.3, -1, 0), 0.01, fork=False)
    # forearm: two bones side by side, a wrap above the wrist
    b.blob(EL, (WR - EL).normalized() * 0.09, 0.10, 0.10, fa, bcol)
    fd = (WR - EL).normalized()
    sd = fd.cross(nrm).normalized()
    for sg, r in ((1, 0.045), (-1, 0.038)):
        mid = EL.lerp(WR, 0.5) + sd * sg * 0.068
        b.tube([EL + sd * sg * 0.025, mid, WR + sd * sg * 0.035], [r * 1.5, r, r * 1.4], fa, bcol, k=11, n=8, up=nrm)
    b.tube([EL.lerp(WR, 0.70), EL.lerp(WR, 0.86)], [(0.10, 0.062), (0.10, 0.062)], fa, wrap, n=12, k=6, mat=CLOTH, up=nrm,
           e=2.4, mod=lambda t, th: 1 + 0.05 * sin(t * pi * 3) ** 2)
    with scaled(b, WR, HAND_S):
        b.blob(WR + HD * 0.02, HD * 0.05, 0.06, 0.04, ha, bcol, up=(0, 1, 0), e=2.4)
        # hand: palm facing inward, four long fingers and a thumb, each ending in a long hooked claw
        sp = (V((1, 0.05, 0)) - HD * HD.x).normalized()
        cu = V((0, -1, 0.0))
        b.blob(WR + HD * 0.085, HD * 0.07, 0.085, 0.032, ha, bcol, up=cu, e=2.6)
        for i, (ln, spl) in enumerate(((0.95, -0.34), (1.08, -0.10), (1.0, 0.14), (0.85, 0.40))):
            base = WR + HD * 0.13 + sp * (i - 1.5) * 0.046
            d = (HD + sp * spl).normalized()
            j1 = base + d * 0.14 * ln
            d2 = (d + cu * 0.35).normalized()
            j2 = j1 + d2 * 0.11 * ln
            d3 = (d + cu * 0.9).normalized()
            j3 = j2 + d3 * 0.07 * ln
            for a, c, r in ((base, j1, 0.022), (j1, j2, 0.02), (j2, j3, 0.018)):
                long_bone(b, a, c, r, ha, knob=1.4, n=6, up=cu)
            b.spine(j3, j3 + (d3 * 0.6 + cu * 1.0 + sp * spl * 0.5).normalized() * 0.17 * ln, 0.023, ha, c0=BONE, c1=IVORY,
                    mid=j3 + d3 * 0.10 * ln, mat=MBONE)
        tb = WR + HD * 0.04 + sp * 0.07
        td = (sp * 0.75 + HD * 0.55 + cu * 0.35).normalized()
        t1 = tb + td * 0.11
        t2 = t1 + (td + cu * 0.5 + HD * 0.4).normalized() * 0.09
        long_bone(b, tb, t1, 0.022, ha, knob=1.4, n=6); long_bone(b, t1, t2, 0.019, ha, knob=1.4, n=6)
        b.spine(t2, t2 + (HD + cu * 0.9).normalized() * 0.14, 0.022, ha, c0=BONE, c1=IVORY, mat=MBONE)
    build_pauldron(b, pa)

def build_pauldron(b, pa):
    """Broad angular iron shoulder plate: a flat top with a raised rim, a short skirt dropping over the arm, two short
    spikes, a small flat bone ornament (a little bat-wing claw) on the top and a square rune plate at the front corner."""
    c = SH + V((0.0, 0.06, 0.13))
    nrm = V((0.0, 0.30, 0.954))
    out = V((0.0, 0.954, -0.30))
    edge = lambda t, th, co: mix(mix(IRON, IRON_D, 0.5 * ss(0.3, 0.0, abs(cos(th)))), IRON_L, ss(0.80, 0.97, abs(cos(th))))
    A, B, C = c - out * 0.23, c + out * 0.17, c + out * 0.31 - nrm * 0.20
    b.tube([A, B], [(0.25, 0.04), (0.30, 0.04)], pa, edge, up=nrm, n=16, e=7, capk=0.15, mat=IRONM)
    b.tube([B - nrm * 0.005, C], [(0.29, 0.035), (0.16, 0.03)], pa, edge, up=nrm.lerp(out, 0.55), n=14, e=6, capk=0.3, mat=IRONM)
    rimb = lambda p, q: b.tube([p, q], [(0.024, 0.016), (0.024, 0.016)], pa, IRON_L, up=nrm, n=6, e=4, capk=0.3, mat=IRONM)
    for sg in (1, -1):
        rimb(A + X * sg * 0.245 + nrm * 0.042, B + X * sg * 0.295 + nrm * 0.042)
    rimb(A + X * 0.26 + nrm * 0.042, A - X * 0.26 + nrm * 0.042)
    rimb(B + X * 0.31 + nrm * 0.042, B - X * 0.31 + nrm * 0.042)
    for p, d, ln in ((B + X * 0.24, X * 0.5 + nrm * 0.8 + out * 0.5, 0.15), (B - X * 0.24, -X * 0.8 + nrm * 0.6 + out * 0.4, 0.17)):
        b.spine(p, p + d.normalized() * ln, 0.042, pa, c0=IRON, c1=IRON_L, mat=IRONM)
    # bone ornament, flat on the plate: a hub near the neck side, three short ribs fanning outward, a web between them
    h0 = c - out * 0.13 + nrm * 0.05
    web = lambda t, th, co: mix(BONE, BONE_D, 0.35 + 0.3 * sin(th * 3) ** 2)
    b.tube([h0, h0 + out * 0.17], [(0.035, 0.008), (0.11, 0.006)], pa, web, up=nrm, k=5, n=10, e=2.6, capk=1.5, mat=MBONE)
    b.blob(h0, X * 0.035, 0.03, 0.02, pa, mix(BONE, IVORY, 0.6), up=nrm)
    for x in (0.135, 0.0, -0.135):
        tip = h0 + out * (0.25 - abs(x) * 0.3) + X * x - nrm * 0.004
        b.tube([h0, h0.lerp(tip, 0.55) + nrm * 0.006, tip], [(0.02, 0.013), (0.016, 0.012), (0.007, 0.005)], pa,
               mix(BONE, IVORY, 0.7), up=nrm, k=6, n=6, capk=1.5)
    # square rune plate hanging from the front corner
    rp = A.lerp(B, 0.72) + X * 0.30 - Z * 0.10
    b.tube([rp - X * 0.02, rp + X * 0.02], [(0.08, 0.08), (0.08, 0.08)], pa, rim(IRON, IRON_L, 0.6), up=(0, 0, 1), n=12, e=6,
           capk=0.15, mat=IRONM)
    b.tube([rp + X * 0.018, rp + X * 0.03], [(0.048, 0.048), (0.048, 0.048)], pa, EMBER, up=(0, 0, 1), n=8, e=5, capk=0.1,
           mat=RUNEM)

# ------------------------------------------------------------------ legs
HIP, ANK = V((-0.08, 0.17, 1.00)), V((0.0, 0.42, 0.13))
TL, SL = 0.50, 0.50
LPOLE = V((1.0, 0.35, 0.0))
KN, _ = ik2(HIP, ANK, TL, SL, LPOLE)
TOE = ANK + V((0.34, 0.10, -0.08))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KN, 'body', s); bone(sh_, KN, ANK, th_, s); bone(ft, ANK, TOE, sh_, s)
    nrm = (KN - HIP).cross(ANK - KN).normalized()
    b.blob(HIP, (KN - HIP).normalized() * 0.08, 0.085, 0.085, th_, bcol)
    long_bone(b, HIP, KN, 0.07, th_, up=nrm)
    if s > 0:   # a cloth wrap on one thigh only, as in the game's picture
        b.tube([HIP.lerp(KN, 0.45), HIP.lerp(KN, 0.66)], [0.09, 0.087], th_,
               lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * sin(t * pi * 3) ** 2), n=10, k=7, mat=CLOTH, up=nrm)
    b.blob(KN, (ANK - KN).normalized() * 0.09, 0.115, 0.115, sh_, bcol)
    sd = (ANK - KN).normalized().cross(nrm).normalized()
    for sg, r in ((1, 0.054), (-1, 0.036)):
        mid = KN.lerp(ANK, 0.5) + sd * sg * 0.066
        b.tube([KN + sd * sg * 0.03, mid, ANK + sd * sg * 0.026], [r * 1.5, r, r * 1.4], sh_, bcol, k=11, n=8, up=nrm)
    # foot: ankle, heel, instep and three long clawed toes flat on the ground
    b.blob(ANK, (0.08, 0.0, -0.01), 0.085, 0.08, ft, bcol)
    b.blob(ANK + V((-0.08, -0.01, -0.06)), (0.07, 0, -0.005), 0.06, 0.06, ft, bcol)
    fd = V((TOE.x - ANK.x, TOE.y - ANK.y, 0)).normalized()
    sd = V((-fd.y, fd.x, 0))
    b.blob(ANK + fd * 0.10 - Z * 0.045, fd * 0.10, 0.085, 0.05, ft, bcol, e=2.4)
    for i, (ln, spl) in enumerate(((0.92, -0.42), (1.0, 0.0), (0.92, 0.42))):
        d = (fd + sd * spl).normalized()
        base = ANK + fd * 0.08 + sd * (i - 1) * 0.045 - Z * 0.045
        j1 = ANK + d * 0.30 * ln + sd * (i - 1) * 0.05
        j1.z = 0.06
        j2 = j1 + d * 0.13 * ln
        j2.z = 0.045
        long_bone(b, base, j1, 0.036, ft, knob=1.35, n=6); long_bone(b, j1, j2, 0.032, ft, knob=1.35, n=6)
        tip = j2 + d * 0.17
        tip.z = 0.008
        b.spine(j2, tip, 0.036, ft, c0=BONE, c1=IVORY, mid=j2 + d * 0.08 + Z * 0.035, mat=MBONE)

def build(b):
    build_torso(b)
    build_cloth(b)
    build_cowl(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
EARTH = (7, 8, 9)
MOUND_C, MOUND_R, MOUND_H = V((0.70, 0, 0)), (1.3, 1.25), 0.50
CLODS = ['clod1', 'clod2', 'clod3']

def heap(b, name, c, rx, ry, h, mats, seed=1, lumps=9, k=1.0):
    """A rough heap of loose earth on its own bone `name` (head 0.04 below the ground point c): a jagged dome of
    radii rx (along X), ry and height h, in patches of the three earth colours, with
    half-sunk clumps on it. World units; k rescales for a Builder that scales its vertices. mats = material
    indices (earth, light, dark). 162 + 17 per clump vertices."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    prof = [(0.0, 1.00), (0.12, 0.95), (0.30, 0.86), (0.50, 0.74), (0.68, 0.58), (0.83, 0.40), (0.94, 0.22), (1.0, 0.07)]
    ph = [rng.uniform(0, 6.28) for _ in range(4)]

    def noise(t, th, q):
        x = sin(th * 12.9898 + t * 78.233 + q + ph[3]) * 43758.5453
        return x - int(x) if x >= 0 else x - int(x) + 1

    def lump(t, th):   # broad lobes plus a jag at every vertex
        return 1 + (0.08 * sin(2 * th + ph[0]) + 0.08 * sin(3 * th + ph[1] + 4 * t) + 0.07 * sin(5 * th + ph[2] - 7 * t)
                    + 0.22 * (noise(t, th, 0.0) - 0.5) * (0.35 + t))

    def patch(t, th):
        x = noise(round(t * 9) / 9, round(th * 3.2) / 3.2, 1.7)
        return mats[1] if x > 0.88 else mats[2] if x < 0.06 else mats[0]
    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=20, up=(1, 0, 0), mat=patch, mod=lump, capk=0.03)

    def height(r):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h
    for i in range(lumps):
        a = 2 * pi * (i * 0.382 + rng.uniform(-0.06, 0.06))
        r = (0.35, 0.62, 0.85, 1.0)[i % 4] + rng.uniform(-0.07, 0.07)
        s = rng.uniform(0.08, 0.15) * (rx + ry) / 2.4 * (0.75 if r > 0.9 else 1.0)
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(min(r, 1.0)) + s * 0.2))
        ax = V((cos(a + rng.uniform(0.5, 2.5)), sin(a + 1.0), rng.uniform(-0.4, 0.4))).normalized()
        b.blob(p * k, ax * s * 1.25 * k, s * k, s * 0.7 * k, name, (0.4, 0.3, 0.2), n=5, k=3, mat=mats[2 if i % 3 == 2 else 1], e=2.8)

def build_burrow(b):
    """The heap the stalker lies under and three clods it throws up, on bones of their own (hidden outside the mode)."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=5)
        clods(b, CLODS, MOUND_C, 1.0, 0.08, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 18, 24
STRIDE, DUTY = 0.80, 0.56          # a stalking walk: each foot is on the ground for more than half the cycle
CLAW_TIP = WR + HD * 0.68          # about where the middle claw ends, in the rest pose

def legs():
    out = []
    for s, sfx in ((1, '.L'), (-1, '.R')):
        out.append(dict(bones=('thigh' + sfx, 'shin' + sfx, 'foot' + sfx), pole=(LPOLE.x, LPOLE.y * s, LPOLE.z),
                        ph=0.0 if s > 0 else 0.5, lift=0.24, s=s, kind='leg'))
        out.append(dict(bones=('uarm' + sfx, 'farm' + sfx, 'hand' + sfx), pole=(APOLE.x, APOLE.y * s, APOLE.z),
                        ph=0.0, lift=0.0, s=s, kind='arm', droop=90))
    return out

def walk(f):
    """A loping stalk: the body leans forward, sinks onto each landing foot and sways over it; the long arms swing
    from the shoulders, opposite to the legs, and the head lags behind the sway."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    ms = 2 * pi * DUTY / 2                       # phase of the left foot's mid-stance
    sway = cos(w - ms)                           # +1: weight on the left foot
    fk = {
        'body': (Ry(d(6 + 2.5 * cos(2 * (w - ms) + 0.6))) @ Rx(-d(4) * sway) @ Rz(d(5) * sin(w - ms)),
                 (0.03, 0.055 * sway, -0.045 + 0.04 * cos(2 * (w - ms)))),
        'spine': (Rz(-d(4) * sin(w - ms)) @ Rx(d(3) * sway),),
        'chest': (Rz(-d(10) * sin(w - ms)) @ Rx(d(3) * sway),),
        'neck': (Ry(-d(4) + d(3) * cos(2 * (w - ms) - 0.9)),),
        'head': (Ry(-d(4) + d(3) * cos(2 * (w - ms) - 1.4)) @ Rz(d(7) * sin(w - ms)) @ Rx(d(4) * cos(w - ms - 0.7)),),
        'jaw': (Ry(d(6 + 5 * cos(2 * (w - ms) - 1.8))),),
        'cloth_f': (Ry(-d(8 + 10 * cos(2 * (w - ms) + 1.0))),),
        'cloth_b': (Ry(d(16 + 10 * cos(2 * (w - ms) + 2.0))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(4) * cos(2 * (w - ms) - 0.8 + (0 if s > 0 else 1.2))),)

    def foot(lg):
        if lg['kind'] == 'leg':
            return step(lg, phi, STRIDE, DUTY, swing_out=0.03)
        a = (w - ms) + (pi / 2 if lg['s'] > 0 else -pi / 2) + 0.35     # the arm swings forward as its own leg goes back
        fwd = -sin(a)
        return V((0.10 + 0.30 * fwd, -0.03 * lg['s'], 0.02 + 0.07 * fwd * fwd + 0.05 * max(0.0, fwd))), -0.30 * fwd
    return fk, foot, {}

def attack(f):
    """Grave Claws: rear back with both claws high (frames 0-7), the left rakes down and forward with the lunge (hit at
    10), the right two and a half frames later; settle and return to the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -10, 's'), (10.5, 16, 'i'), (15, 12, 'o')]))),
                 (c([(7, -0.10, 's'), (10.5, 0.24, 'i'), (15, 0.20, 'o')]), 0, c([(7, 0.02, 's'), (10.5, -0.12, 'i'), (15, -0.10, 'o')]))),
        'spine': (Ry(d(c([(7, -6, 's'), (10.5, 7, 'i'), (15, 5, 'o')]))),),
        'chest': (Rz(d(c([(7, 5, 's'), (10, -14, 'i'), (12.5, 12, 's'), (16, 5, 'o')])))
                  @ Ry(d(c([(7, -8, 's'), (10.5, 9, 'i'), (15, 6, 'o')]))),),
        'neck': (Ry(d(c([(7, 6, 's'), (10.5, -12, 'i'), (15, -9, 'o')]))),),
        'head': (Ry(d(c([(7, 8, 's'), (10.5, -14, 'i'), (15, -9, 'o')]))),),
        'jaw': (Ry(d(c([(6, 4, 's'), (10, 26, 'i'), (15, 14, 'o')]))),),
        'cloth_f': (Ry(d(c([(7, -14, 's'), (11, 22, 'i'), (16, -8, 's'), (20, 4, 's')]))),),
        'cloth_b': (Ry(d(c([(7, -10, 's'), (11.5, 26, 'i'), (17, -8, 's'), (21, 4, 's')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 2.5
        fk['pauld' + sfx] = (Rx(s * d(c([(7, -8, 's'), (10.5, 10, 'i'), (14, -4, 's')], lag))),)
        scales['hand' + sfx] = 1 + c([(7.5, 0.0, 's'), (9.5, 0.35, 'i'), (12, 0.0, 'o')], lag)   # smear on the swing

    def foot(lg):
        if lg['kind'] == 'leg':
            return planted(lg)
        lag = 0.0 if lg['s'] > 0 else 2.5
        x = c([(7, -0.26, 's'), (8.6, 0.25, 'i'), (10, 0.90, 's'), (13, 0.66, 'o')], lag)
        y = c([(7, -0.10, 's'), (8.6, -0.16, 's'), (10, -0.46, 'i'), (13, -0.60, 'o')], lag)
        z = c([(7, 1.35, 's'), (8.6, 1.30, 's'), (10, 0.38, 'i'), (13, 0.0, 'o')], lag)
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

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Loop that starts and ends exactly in the rest pose: the rib cage breathes, the skull turns to one side and
    back, the jaw chatters once, the long arms and the rags sway."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    look = curve([(0, 0, 's'), (8, 0, 's'), (17, 1, 's'), (28, 1, 's'), (38, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    chat = curve([(0, 0, 's'), (19, 0, 's'), (21, 1, 's'), (23, 0.2, 's'), (25, 1, 's'), (28, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {'body': (Ry(d(1.0) * sin(w)), (0, 0, -0.012 * (1 - cos(w)))),
          'spine': (Ry(d(1.2) * osc(w, 0.4)),),
          'chest': (Ry(-d(2.0) * osc(w, 0.8)) @ Rz(d(3.0) * look),),
          'neck': (Rz(d(6.0) * look),),
          'head': (Rz(d(14.0) * look) @ Rx(d(4.0) * look) @ Ry(d(1.5) * osc(w, 1.2)),),
          'jaw': (Ry(d(9.0) * chat),),
          'cloth_f': (Ry(d(3.0) * osc(w, 1.0)),),
          'cloth_b': (Ry(d(4.0) * osc(w, 1.6)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(s * d(2.0) * osc(w, 0.6)),)

    def foot(lg):
        if lg['kind'] == 'leg':
            return planted(lg)
        o = 0.0 if lg['s'] > 0 else 1.1
        return V((0.03 * osc(w, o), 0.012 * lg['s'] * osc(w, o + 0.8), 0.015 * (1 - cos(w)))), -0.06 * osc(w, o + 0.5)
    return fk, foot, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the stalker has sunk straight down to the neck and leans forward:
# the hood stands out of the top of the heap and both hands lie on its front slope, claws dug in.
SINK, LEAN, CRANE = 1.48, 10.0, 60.0     # CRANE: the neck cranes up (degrees), lifting the hood out of the buried shoulders
HAND = V((1.20, 0.40, 0.36))              # the left wrist in the mode pose (world)
HAND_TILT = -0.60                         # claws pointing forward and down into the earth
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((0.35 * cos(a), 0.35 * sin(a), 0.2)) for a in (0.7, 2.6, 5.2)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, fwd=0.0, head=None, jaw=0.0, hands=None):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the hands rake the
    earth alternately with phase w; lift, fwd, yaw and pitch (degrees) move the body on top; head is an extra
    rotation of the skull, jaw opens it (degrees); hands = {side: (offset, tilt)} moves a hand on top."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Ry(d(LEAN * u + pitch)), (fwd + 0.05 * u, 0, lift - SINK * u)),
          'spine': (Ry(d(4.0 * u)),),
          'chest': (Ry(d(4.0 * u)) @ Rz(d(6.0 * churn * sin(w))),),
          'neck': (Ry(-d(CRANE * u)),),
          'head': (Ry(d((CRANE - 8.0) * u)) @ (head or Matrix.Identity(4)),),
          'jaw': (Ry(d(jaw)),),
          'cloth_f': (Ry(-d(20.0 * churn * (1 - u))),),
          'cloth_b': (Ry(d(20.0 * churn * (1 - u))),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pauld' + sfx] = (Rx(-s * d(85.0 * u)),)

    def foot(lg):
        s = lg['s']
        if lg['kind'] == 'leg':
            return V((fwd + 0.05 * u, 0, (lift - SINK) * u)), 0.0
        ph = w + (0 if s > 0 else pi)
        rest = lg['A0']
        tgt = V((HAND.x, HAND.y * s, HAND.z))
        off = (tgt - rest) * u + churn * V((0.16 * sin(ph) + 0.12, -0.05 * s, 0.14 * max(0.0, cos(ph)) + 0.05)) * (1 - 0.6 * u)
        tilt = HAND_TILT * u - 0.25 * churn * max(0.0, cos(ph)) * (1 - 0.6 * u)
        if hands:
            off, tilt = off + V(hands[s][0]), tilt + hands[s][1]
        return off, tilt
    return fk, foot, {}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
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


def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def burrowed_enter(f):
    """From the rest pose: the stalker crouches, rakes the earth with both hands in turn and sinks straight down,
    leaning forward, while the heap grows and three clods fly up; it ends in the mode pose, hands on the heap."""
    u = curve([(4, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (32, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 7, lift=curve([(0, 0, 's'), (5, -0.10, 's'), (14, 0, 's')], f),
                                yaw=3.5 * churn * sin(2 * pi * f / 7),
                                pitch=curve([(0, 0, 's'), (6, 10, 's'), (20, 5, 's'), (32, 0, 's')], f),
                                jaw=curve([(0, 0, 's'), (8, 14, 's'), (24, 8, 's'), (33, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 5.5 * i, 9, CLOD_FROM[i], apex=0.7 + 0.1 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the mode pose: the hood turns slowly to one side and back, the heap breathes, the left claws tap."""
    d, w = radians, 2 * pi * f / BIDLE_FRAMES
    look = sin(w)
    tap = curve([(0, 0, 's'), (26, 0, 's'), (29, 1, 's'), (32, 0, 's'), (35, 1, 's'), (38, 0, 's'), (BIDLE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(1.0, lift=0.012 * (1 - cos(w)), head=Rz(d(13.0) * look) @ Rx(d(3.0) * look),
                                hands={1: ((0, 0, 0.05 * tap), -0.22 * tap), -1: ((0.02 * osc(w, 0.8), 0, 0), 0.0)})
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

BA_HIT = 9.0

def burrowed_attack(f):
    """From and to the mode pose: the stalker heaves itself half out of the heap, the left claw reaches high and
    rakes down into the ground ahead (hit at 9) while the right braces; it sinks back. Two clods jump."""
    d = radians

    def bc(keys):
        return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)
    hands = {1: ((bc([(5, -0.45, 's'), (7.5, 0.0, 'i'), (BA_HIT, 0.55, 's'), (13, 0.45, 'o')]),
                  bc([(5, 0.05, 's'), (BA_HIT, -0.25, 'i'), (13, -0.30, 'o')]),
                  bc([(5, 1.05, 's'), (7.5, 0.95, 's'), (BA_HIT, 0.0, 'i'), (13, -0.08, 'o')])),
                 bc([(5, -0.85, 's'), (BA_HIT, -0.2, 's'), (13, 0.1, 'o')])),
             -1: ((bc([(5, 0.05, 's'), (BA_HIT, 0.12, 's'), (13, 0.10, 'o')]), 0, bc([(5, 0.04, 's'), (BA_HIT, 0.0, 's')])), 0.0)}
    fk, foot, scales = burrowed(1.0, lift=bc([(5, 0.50, 's'), (BA_HIT, 0.36, 'i'), (13, 0.30, 'o')]),
                                fwd=bc([(5, -0.06, 's'), (BA_HIT, 0.16, 'i'), (13, 0.12, 'o')]),
                                pitch=bc([(5, -12, 's'), (BA_HIT, 12, 'i'), (13, 9, 'o')]),
                                head=Ry(d(bc([(5, 8, 's'), (BA_HIT, -10, 'i'), (13, -6, 'o')]))),
                                jaw=bc([(5, 6, 's'), (BA_HIT, 26, 'i'), (14, 12, 'o')]), hands=hands)
    fk['chest'] = (fk['chest'][0] @ Rz(d(bc([(5, 12, 's'), (BA_HIT, -16, 'i'), (13, -10, 'o')]))),)
    scales['hand.L'] = 1 + bc([(6.5, 0.0, 's'), (8.5, 0.35, 'i'), (11, 0.0, 'o')])
    scales['hand.R'] = 1.0
    earth(fk, scales, 1.0 + bc([(5, 0.04, 's'), (13, 0.02, 'o')]), 1.0 + bc([(5, 0.25, 's'), (BA_HIT, 0.12, 's'), (14, 0.05, 'o')]))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, (2.0, BA_HIT, -99)[i], 8, CLOD_FROM[i], apex=0.45)
    return fk, foot, scales

def burrowed_leave(f):
    """From the mode pose: the heap heaves and bursts, the stalker pushes itself up on its hands and rises,
    shakes the earth off as it spreads flat and vanishes, and straightens into the rest pose."""
    u = curve([(3, 1, 's'), (19, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 0.7, 's'), (14, 0.7, 's'), (21, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (26, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 7, lift=curve([(0, 0, 's'), (3, 0.06, 's'), (19, 0.05, 's'), (24, -0.03, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                yaw=5.0 * shake * sin(2 * pi * f / 4),
                                pitch=curve([(0, 0, 's'), (8, 8, 's'), (20, -3, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                jaw=curve([(0, 0, 's'), (8, 16, 's'), (22, 6, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (17, 1.18, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2.0 * i, 9, CLOD_FROM[i], apex=0.9 - 0.12 * (i % 2))
    return fk, foot, scales

FXC = (1.0, 0.04, 0.02)

UNIT = dict(
    slug='crypt_stalker',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/crypt_stalker_idle.png',
    describe='a standing, hunched skeleton with a red cloth hood framing its skull, broad flat angular iron shoulder plates with a raised rim, short spikes and a small bone ornament on each, an open rib cage, a belt with a square buckle, a ragged red loincloth and very long clawed bone arms',
    paint_style='aged cream bone with brown shading and dark gaps between the ribs, ragged crimson cloth, dark grey iron plates with chipped lighter edges, brown leather belt, cream rune strips with red signs, glowing red eyes.',
    materials=MATS + EARTH_MATS,
    frame=((0.30, 0.0, 1.30), 2.5),   # room for the raised claws and the arc of the swipe
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot'),   # the shoulder plates stay in the body views
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=FXC,
             trails=[dict(seg=claw_seg('.L'), window=(7.5, 14.0), reach=0.85),
                     dict(seg=claw_seg('.R'), window=(10.0, 16.5), reach=0.85)]),
        dict(clip='BurrowedAttack', color=FXC, trails=[dict(seg=claw_seg('.L'), window=(6.5, 13.0), reach=0.85)])],
)
run(UNIT, __file__)
