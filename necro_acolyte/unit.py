"""Necromancer Acolyte (necro_acolyte, Nocturne Coven): a short hooded figure in a tattered purple robe, a black void
for a face, bat-winged iron shoulder plates, and a gnarled staff topped with a bat-winged skull with red eyes.
Run: ../kit/unit.sh necro_acolyte stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ colours and materials
PUR = L(0.30, 0.20, 0.36); PUR_L = L(0.45, 0.29, 0.50); PUR_D = L(0.17, 0.11, 0.22); PUR_VD = L(0.07, 0.04, 0.09)
DIRT = L(0.27, 0.20, 0.19); PATCH = L(0.42, 0.27, 0.40)
RED = L(0.56, 0.15, 0.17); RED_L = L(0.72, 0.24, 0.24); RED_D = L(0.30, 0.07, 0.09)
IVORY = L(0.90, 0.85, 0.70); BONE = L(0.78, 0.70, 0.52); BONE_D = L(0.46, 0.37, 0.25)
IRON = L(0.33, 0.33, 0.37); IRON_L = L(0.60, 0.61, 0.65); IRON_D = L(0.16, 0.16, 0.19)
WOOD = L(0.44, 0.27, 0.16); WOOD_L = L(0.58, 0.38, 0.22); WOOD_D = L(0.24, 0.14, 0.09)
BOOT = L(0.27, 0.19, 0.16); BOOT_D = L(0.14, 0.10, 0.09)
MEMB = L(0.50, 0.36, 0.44); MEMB_D = L(0.26, 0.18, 0.26)
PAGE = L(0.80, 0.74, 0.58); COVER = L(0.36, 0.22, 0.13)
EMBER = L(1.0, 0.10, 0.08)
MATS = [
    dict(name='Cloth', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Glow', color=EMBER, emit=5.0, rough=0.3),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.7),
    dict(name='Leather', rough=0.7, coat=0.1),
    dict(name='Wood', rough=0.75, coat=0.05),
    dict(name='Void', color=(0.0015, 0.001, 0.002), rough=1.0, coat=0.0),
    dict(name='Book', rough=0.7, coat=0.1, paint=False),   # only on the left hip: the mirrored side view would paint it wrong
] + EARTH_MATS
CLOTH, MBONE, GLOWM, IRONM, LEATH, WOODM, VOIDM, BOOKM = range(8)
EARTH = (8, 9, 10)

def rnd(i):
    return (sin(i * 12.9898 + 4.1) * 43758.5453) % 1.0

def ccol(t, th, co):
    """Robe cloth: dark folds running down, dirt toward the hem."""
    c = mix(PUR, PUR_D, 0.55 * sin(th * 4.5 + co.z * 2.0) ** 2)
    c = mix(c, PUR_L, 0.25 * ss(1.0, 2.2, co.z))
    return mix(c, DIRT, ss(0.75, 0.10, co.z) * 0.75)

def lcol(t, th, co):
    """The lighter cloth of mantle and hood."""
    c = mix(PUR_L, PUR, 0.6 * sin(th * 3.5 + co.z * 3.0) ** 2)
    return mix(c, PUR_D, ss(0.25, -1.0, sin(th)) * 0.4)

def bcol(t, th, co):
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    return mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.5)

def wcol(t, th, co):
    return mix(mix(WOOD, WOOD_L, ss(0.2, 1.0, sin(th * 3 + t * 40))), WOOD_D, 0.6 * sin(t * 31) ** 2 * ss(-0.3, 0.6, cos(th * 2)))

def flat(b, p0, p1, w, bone, nrm, col, mat=CLOTH, sag=0.0, tip=0.08, th=0.012, n=8, k=7):
    """A flat strip from p0 to p1, lying against `nrm`, ending in a point."""
    p0, p1, nrm = V(p0), V(p1), V(nrm).normalized()
    mid = p0.lerp(p1, 0.5) + nrm * sag
    b.tube([p0, mid, p1], [(w, th), (w * 0.9, th), (w * tip, th * 0.5)], bone, col, up=nrm, k=k, n=n, e=2.6, capk=2.0, mat=mat)

def membrane(b, root, tips, bone, col, mat=CLOTH, sag=0.32, m=5, n=4):
    """A bat-wing skin: one sheet between each pair of neighbouring fingers running from `root` to `tips`, its free
    edge scalloped. col(v, u, co) with v along the fingers."""
    root, tips = V(root), [V(t) for t in tips]
    for A, B in zip(tips, tips[1:]):
        W, H = (A - B).length, max((A - root).length, (B - root).length)
        b.charts.append([W, H, []])
        grid = []
        for r in range(m + 1):
            row = []
            for c in range(n + 1):
                u, v = c / n, r / m
                p = root + (A - root).lerp(B - root, u) * v * (1 - sag * sin(pi * u) * v * v)
                row.append(b.vert(p, col(v, u, p), bone, v))
            grid.append(row)
        for r in range(m):
            for c in range(n):
                uvs = [(c / n, r / m), ((c + 1) / n, r / m), ((c + 1) / n, (r + 1) / m), (c / n, (r + 1) / m)]
                b.face((grid[r][c], grid[r][c + 1], grid[r + 1][c + 1], grid[r + 1][c]), uvs, mat, [(u * W, v * H) for u, v in uvs])

def mcol(v, u, co):
    return mix(MEMB_D, MEMB, 0.25 + 0.75 * v * (0.4 + 0.6 * sin(pi * u)))

def batwing(b, root, tips, bone, r=0.016, horn=0.07):
    """Membrane plus the iron fingers that carry it; the first finger ends in a bone horn."""
    root, tips = V(root), [V(t) for t in tips]
    membrane(b, root, tips, bone, mcol)
    for i, t in enumerate(tips):
        mid = root.lerp(t, 0.55) + (t - root).cross(V((1, 0, 0))).normalized() * 0.0
        b.tube([root, mid, t], [r * 1.3, r, r * 0.55], bone, rim(IRON, IRON_L, 0.4), n=6, k=5, mat=IRONM, capk=1.0)
        if i == 0 and horn:
            d = (t - root).normalized()
            b.spine(t - d * 0.01, t + d * horn, r * 1.5, bone, c0=BONE, c1=IVORY, mat=MBONE)

class warped:
    """with warped(b, fn): every vertex built inside is moved to fn(co)."""
    def __init__(self, b, fn):
        self.b, self.fn = b, fn
    def __enter__(self):
        orig, fn = self.b.vert, self.fn
        self.b.vert = lambda co, color, bone, t: orig(fn(co), color, bone, t)
    def __exit__(self, *a):
        del self.b.vert

def scaled(b, pivot, k):
    """with scaled(b, pivot, k): everything built inside is enlarged about the pivot."""
    p = V(pivot)
    return warped(b, lambda co: p + (co - p) * k)

# ------------------------------------------------------------------ robe
def skw(t, co):
    """Skin weights of the skirt: the waist follows the body, the hem four swinging bones (front, back, left, right)."""
    a = atan2(co.y, co.x + 0.03)
    s = ss(0.98, 0.30, co.z) * 0.92
    c, sn = cos(a), sin(a)
    return [('body', 1 - s), ('hem_f', s * max(0.0, c) ** 2), ('hem_b', s * max(0.0, -c) ** 2),
            ('hem.L', s * max(0.0, sn) ** 2), ('hem.R', s * max(0.0, -sn) ** 2)]

def ring(cx, ra, rb, z, a):
    """Point and outward normal on a horizontal ellipse (ra across, rb fore-aft) at angle a from +X."""
    return V((cx + rb * cos(a), ra * sin(a), z)), V((cos(a) / rb, sin(a) / ra, 0)).normalized()

def build_robe(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.03, 0, 1.0), (-0.03, 0, 1.18), 'root')
    bone('chest', (0.0, 0, 1.2), (0.06, 0, 1.5), 'body')
    bone('hem_f', (0.28, 0, 0.95), (0.40, 0, 0.2), 'body')
    bone('hem_b', (-0.33, 0, 0.95), (-0.46, 0, 0.2), 'body')
    for s in (1, -1):
        bone('hem' + ('.L' if s > 0 else '.R'), (-0.03, 0.36, 0.95), (-0.03, 0.50, 0.2), 'body', s)
    # torso
    tw = lambda t, co: [('body', 1 - ss(0.2, 0.6, t)), ('chest', ss(0.2, 0.6, t))]
    b.tube([(-0.04, 0, 0.95), (0.0, 0, 1.25), (0.04, 0, 1.50), (0.07, 0, 1.64)], [(0.36, 0.29), (0.40, 0.30), (0.36, 0.27), (0.17, 0.15)],
           tw, ccol, up=(1, 0, 0), k=9, n=22, e=2.3, mat=CLOTH)
    # skirt: outer layer with flutes, a darker under-layer below it
    flute = lambda t, th: 1 + 0.045 * sin(th * 7 + 0.6) * t + 0.02 * sin(th * 13) * t
    b.tube([(-0.04, 0, 1.02), (-0.035, 0, 0.66), (-0.03, 0, 0.33)], [(0.37, 0.30), (0.45, 0.37), (0.50, 0.42)], skw, ccol,
           up=(1, 0, 0), k=9, n=32, e=2.2, mat=CLOTH, mod=flute, caps=(True, False))
    under = lambda t, th, co: mix(mix(PUR_D, DIRT, 0.5), PUR_VD, 0.4 * sin(th * 6) ** 2)
    b.tube([(-0.035, 0, 0.50), (-0.03, 0, 0.19)], [(0.44, 0.36), (0.475, 0.40)], skw, under, up=(1, 0, 0), k=4, n=28, e=2.2,
           mat=CLOTH, capk=0.05)
    for i in range(20):   # tatters of the outer hem
        a = 2 * pi * (i + 0.7 * rnd(i)) / 20
        p, nr = ring(-0.03, 0.50, 0.42, 0.37, a)
        ln = 0.06 + 0.24 * rnd(i + 20) ** 1.5
        flat(b, p - nr * 0.01, p + nr * 0.035 - Z * ln, 0.05 + 0.08 * rnd(i + 40), skw, nr,
             lambda t, th, co: mix(mix(PUR, DIRT, 0.35 + 0.5 * t), PUR_D, 0.3 * (i % 3 == 0)), sag=0.012)
    for i in range(14):   # and of the under-layer
        a = 2 * pi * (i + 0.5 + 0.7 * rnd(i + 7)) / 14
        p, nr = ring(-0.03, 0.475, 0.40, 0.21, a)
        flat(b, p - nr * 0.01, p + nr * 0.03 - Z * (0.05 + 0.12 * rnd(i + 60)), 0.05 + 0.07 * rnd(i + 70), skw, nr,
             lambda t, th, co: mix(DIRT, PUR_VD, 0.2 + 0.4 * t), sag=0.01)
    # front tabard with red borders
    tab = lambda t, th, co: mix(mix(PUR_L, PUR, 0.5 * t), mix(RED, RED_D, 0.4 * t), ss(0.60, 0.80, abs(cos(th))))
    b.tube([(0.275, 0, 1.0), (0.37, 0, 0.66), (0.435, 0, 0.36), (0.45, 0, 0.20)], [(0.125, 0.014), (0.13, 0.014), (0.12, 0.012), (0.012, 0.006)],
           skw, tab, up=(1, 0, 0.15), k=11, n=10, e=3.0, capk=2.0, mat=CLOTH)
    # belts: one level, one hanging askew, a strap across the chest
    lth = lambda t, th, co: mix(RED, RED_D, 0.25 + 0.5 * abs(2 * t - 1))
    b.tube([(-0.04, 0, 0.985), (-0.04, 0, 1.055)], [(0.385, 0.312), (0.39, 0.315)], 'body', lth, up=(1, 0, 0), k=4, n=26, e=2.3,
           mat=LEATH, capk=0.05)
    ax = V((0.0, 0.26, 1.0)).normalized()
    c2 = V((-0.035, 0, 0.84))
    b.tube([c2 - ax * 0.03, c2 + ax * 0.03], [(0.435, 0.355), (0.43, 0.35)], 'body', lth, up=(1, 0, 0), k=4, n=26, e=2.2, mat=LEATH,
           capk=0.05)
    b.tube([(0.275, 0.02, 0.975), (0.30, 0.02, 1.02), (0.275, 0.02, 1.065)], [(0.065, 0.014), (0.07, 0.02), (0.065, 0.014)], 'body',
           rim(IRON, IRON_L, 0.5), up=(1, 0, 0), k=5, n=12, e=5, mat=IRONM)
    b.blob((0.30, 0.02, 1.02), (0, 0.03, 0), 0.028, 0.028, 'body', RED_D, up=(1, 0, 0), e=4, n=8, k=5, mat=LEATH)
    b.tube([(0.20, 0.27, 1.40), (0.30, 0.12, 1.25), (0.315, -0.08, 1.10), (0.26, -0.24, 1.02)], [(0.04, 0.012)] * 4, 'chest',
           lth, up=(1, 0, 0.1), k=9, n=8, e=3, mat=LEATH)
    b.tube([(0.31, 0.06, 1.16), (0.335, 0.03, 1.19), (0.31, 0.0, 1.22)], [(0.035, 0.012), (0.04, 0.016), (0.035, 0.012)], 'chest',
           rim(IRON, IRON_L, 0.5), up=(1, 0, 0), k=5, n=10, e=5, mat=IRONM)
    # two crossed bones hanging from the lower belt, a book on the left hip
    for p0, p1 in (((0.39, -0.20, 0.86), (0.44, -0.08, 0.52)), ((0.40, -0.05, 0.84), (0.43, -0.22, 0.60))):
        keys = [(0, (0.03,) * 2), (0.08, (0.036,) * 2), (0.25, (0.02,) * 2), (0.75, (0.02,) * 2), (0.92, (0.036,) * 2), (1, (0.03,) * 2)]
        b.seg(p0, p1, keys, 10, skw, bcol, n=8, capk=0.8, mat=MBONE)
    bone('book', (0.02, 0.40, 0.98), (0.02, 0.50, 0.70), 'body')
    b.tube([(0.02, 0.40, 1.0), (0.02, 0.44, 0.92)], [0.012, 0.012], 'book', RED_D, n=5, mat=BOOKM)
    bc = V((0.02, 0.475, 0.80))
    bx = V((0, 0.94, -0.34)); bz = V((0, 0.34, 0.94))
    b.blob(bc, bz * 0.19, 0.125, 0.052, 'book', lambda t, th, co: mix(PAGE, BONE_D, 0.5 * sin(th * 9) ** 2), up=bx, e=7, n=14, k=8, mat=BOOKM)
    for sg in (1, -1):
        b.blob(bc + bx * 0.05 * sg - V((0.012, 0, 0)), bz * 0.20, 0.135, 0.014, 'book', rim(COVER, WOOD_L, 0.6), up=bx, e=7, n=12, k=8, mat=BOOKM)
    b.blob(bc - V((0.125, 0, 0)), bz * 0.20, 0.016, 0.06, 'book', COVER, up=bx, e=5, n=8, k=8, mat=BOOKM)
    b.blob(bc + V((0.12, 0, 0)), bx * 0.07, 0.022, 0.03, 'book', IRON, up=(1, 0, 0), e=4, n=8, k=5, mat=BOOKM)

def build_mantle(b):
    """Shoulder cape with a ragged edge, the scarf under the hood, and the necklace of skulls and fangs."""
    b.side = 1
    b.tube([(0.07, 0, 1.66), (0.05, 0, 1.54), (0.03, 0, 1.36)], [(0.20, 0.18), (0.47, 0.33), (0.54, 0.37)], 'chest', lcol,
           up=(1, 0, 0), k=8, n=26, e=2.3, mat=CLOTH, caps=(True, True), capk=-0.4,
           mod=lambda t, th: 1 + 0.03 * sin(th * 9) * t)
    for i in range(16):
        a = 2 * pi * (i + 0.7 * rnd(i + 90)) / 16
        p, nr = ring(0.03, 0.54, 0.37, 1.385, a)
        flat(b, p - nr * 0.015, p + nr * 0.02 - Z * (0.05 + 0.18 * rnd(i + 100) ** 1.4), 0.05 + 0.07 * rnd(i + 110), 'chest', nr,
             lambda t, th, co: mix(PUR_L, PUR, 0.3 + 0.5 * t), sag=0.01)
    b.tube([(0.10, 0, 1.50), (0.12, 0, 1.58), (0.13, 0, 1.66)], [(0.31, 0.29), (0.30, 0.30), (0.25, 0.25)], 'chest',
           lambda t, th, co: mix(PUR, PUR_D, 0.3 + 0.5 * sin(t * pi * 2.5 + th) ** 2), up=(1, 0, 0), k=7, n=20, mat=CLOTH,
           mod=lambda t, th: 1 + 0.04 * sin(t * pi * 3))
    # necklace
    pts = [V((0.27, 0.33, 1.52)), V((0.40, 0.17, 1.44)), V((0.435, 0.0, 1.40)), V((0.40, -0.17, 1.44)), V((0.27, -0.33, 1.52))]
    b.tube(pts, [0.011] * 5, 'chest', RED, k=13, n=6, mat=LEATH)
    for sg in (1, -1):
        sk = V((0.335, 0.265 * sg, 1.455))
        fw = V((0.75, 0.45 * sg, -0.1)).normalized()
        b.blob(sk, fw * 0.062, 0.062, 0.066, 'chest', bcol, up=Z, n=10, mat=MBONE)
        b.blob(sk + fw * 0.04 - Z * 0.05, fw * 0.03, 0.04, 0.03, 'chest', BONE, up=Z, e=2.5, n=8, k=6, mat=MBONE)
        sd = fw.cross(Z).normalized()
        for e_ in (1, -1):
            b.blob(sk + fw * 0.052 + sd * 0.024 * e_ + Z * 0.004, fw * 0.012, 0.016, 0.017, 'chest', PUR_VD, up=Z, n=6, k=5, mat=MBONE)
        for j, (dy, ln) in enumerate(((0.02, 0.20), (-0.035, 0.15))):
            p = sk + sd * dy - Z * 0.06 + fw * 0.02
            flat(b, p, p - Z * ln + fw * 0.01, 0.03, 'chest', fw, lambda t, th, co: mix(RED, RED_D, 0.6 * t), tip=0.5, k=5)
        for j, yy in enumerate((0.055, 0.15)):
            p = V((0.435 - yy * yy * 1.5, yy * sg, 1.405 + yy * 0.22))
            b.spine(p, p + V((0.02, 0.01 * sg, -0.12 + 0.02 * j)), 0.02, 'chest', c0=IVORY, c1=BONE, mat=MBONE)

# ------------------------------------------------------------------ hood
HF = V((1.0, 0, -0.22)).normalized()
HU = V((-HF.z, 0, HF.x))
HC = V((0.12, 0, 1.90))

def build_hood(b):
    b.side = 1
    bone('head', (0.09, 0, 1.58), (0.12, 0, 1.95), 'chest')
    bone('hood_tip', (-0.20, 0, 2.12), (-0.47, 0, 2.27), 'head')
    hw = lambda t, co: [('hood_tip', ss(0.33, 0.05, t)), ('head', 1 - ss(0.33, 0.05, t))]
    def hcol(t, th, co):
        c = mix(PUR, PUR_L, ss(-0.2, 1.0, sin(th)) * 0.75)
        return mix(c, PUR_D, ss(0.2, -1.0, sin(th)) * 0.55)
    front = HC + HF * 0.19

    def sweep(co):
        """The rim of the hood runs back from the brow to the cheeks and the chin, so the void shows from the side."""
        fr = ss(-0.45, 0.35, co.x)
        return V((co.x - fr * (0.27 * (co.y / 0.30) ** 2 + 0.10 * ss(1.95, 1.55, co.z)), co.y, co.z))
    with warped(b, sweep):
        b.tube([(-0.47, 0, 2.27), (-0.38, 0, 2.27), (-0.25, 0, 2.15), (-0.07, 0, 1.99), HC, front],
               [(0.012, 0.012), (0.075, 0.065), (0.21, 0.18), (0.29, 0.30), (0.305, 0.335), (0.295, 0.33)], hw, hcol, up=HU, k=15, n=26,
               e=2.15, caps=(True, False), mat=CLOTH)
        b.tube([front, front + HF * 0.03, front + HF * 0.012], [(0.295, 0.33), (0.28, 0.315), (0.257, 0.293)], 'head',
               lambda t, th, co: mix(PUR_L, PUR_D, t), up=HU, n=26, e=2.15, caps=(False, False), mat=CLOTH)   # rolled rim
        b.blob(HC + HF * 0.01, HF * 0.16, 0.278, 0.312, 'head', (0, 0, 0), up=HU, n=22, k=12, e=2.15, mat=VOIDM)   # the void
    # a patch on the side of the hood, as in the game's picture (the paint adds the stitches)
    for s in (1, -1):
        b.side = s
        b.blob(HC + V((-0.16, 0.285, 0.08)), (0.07, 0, 0.02), 0.075, 0.012, 'head', PATCH, up=(0.15, 1, 0.2), e=5, n=10, k=6, mat=CLOTH)
    b.side = 1

# ------------------------------------------------------------------ shoulders, arms, hands
SH = V((0.02, 0.42, 1.47))
UL = FL = 0.38
APOLE = V((-1.0, 0.5, -0.3))
WR_R = V((0.10, 0.60, 0.80))                  # right hand hangs (built on the left, mirrored)
EL_R, _ = ik2(SH, WR_R, UL, FL, APOLE)
SX, SY, GZ = 0.56, 0.85, 1.27                 # the staff stands here; the left hand grips it at height GZ
GRIP = V((SX, SY, GZ))
WR_L = GRIP - V((0.075, 0, 0))
EL_L, _ = ik2(SH, WR_L, UL, FL, V((-0.4, 0.6, -1.0)))

def build_sleeve(b, s, EL, WR, hang):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa = 'uarm' + sfx, 'farm' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    b.blob(SH, (EL - SH).normalized() * 0.10, 0.15, 0.15, ua, ccol, mat=CLOTH)
    b.tube([SH, EL], [0.14, 0.125], ua, ccol, n=12, k=5, up=nrm, mat=CLOTH)
    fd = (WR - EL).normalized()
    b.blob(EL, fd * 0.06, 0.13, 0.13, fa, ccol, mat=CLOTH)
    end = WR + fd * 0.03
    b.tube([EL, EL.lerp(end, 0.55), end], [0.12, 0.155, 0.205], fa, ccol, n=16, k=7, up=nrm, mat=CLOTH, caps=(True, False),
           mod=lambda t, th: 1 + 0.05 * sin(th * 5) * t)
    b.blob(end - fd * 0.05, fd * 0.03, 0.19, 0.19, fa, PUR_VD, up=nrm, n=14, k=6, mat=CLOTH)
    side = fd.cross(nrm).normalized()
    for i in range(9):   # ragged cuff; the long tatters hang on the side given by `hang`
        a = 2 * pi * i / 9 + 0.3
        rad = (side * cos(a) + nrm * sin(a)).normalized()
        low = max(0.0, rad.dot(V(hang).normalized()))
        p = end + rad * 0.20
        d = (fd * 0.8 + V(hang) * (0.1 + 1.5 * low)).normalized()
        flat(b, p - fd * 0.03, p + d * (0.03 + 0.26 * low + 0.04 * rnd(i + 130)), 0.05 + 0.05 * low + 0.03 * rnd(i + 140), fa, rad,
             lambda t, th, co: mix(PUR, mix(PUR_D, DIRT, 0.4), 0.3 + 0.5 * t), sag=0.01)

def finger(b, base, d, curl, ln, r, bone_, segs=(0.42, 0.33, 0.25), claw=0.0):
    """A bony finger from `base` along d, each joint bending further toward `curl`."""
    p, d, curl = V(base), V(d).normalized(), V(curl).normalized()
    for i, f in enumerate(segs):
        q = p + d * ln * f
        b.tube([p, q], [r * (1 - 0.12 * i), r * (0.88 - 0.12 * i)], bone_, bcol, n=6, k=3, mat=MBONE, capk=0.9)
        b.blob(q, d * r * 0.6, r * 1.05, r * 1.05, bone_, BONE, n=6, k=4, mat=MBONE)
        p, d = q, (d + curl * 0.55).normalized()
    if claw:
        b.spine(p, p + d * claw, r * 0.85, bone_, c0=BONE_D, c1=IRON_D, mat=MBONE)

def build_right_hand(b):
    b.side = -1
    hd = V((0.22, -0.08, -1.0)).normalized()
    bone('hand.R', WR_R, WR_R + hd * 0.16, 'farm.R', -1)
    sp = V((1, 0.1, 0.2)).normalized()
    cu = V((0, -1, 0.0))   # palm faces the thigh
    b.blob(WR_R + hd * 0.01, hd * 0.06, 0.05, 0.04, 'hand.R', bcol, up=cu, mat=MBONE)
    b.blob(WR_R + hd * 0.10, hd * 0.085, 0.085, 0.035, 'hand.R', bcol, up=cu, e=2.5, mat=MBONE)
    for i, (ln, spl) in enumerate(((0.21, -0.32), (0.24, -0.10), (0.23, 0.12), (0.19, 0.34))):
        finger(b, WR_R + hd * 0.165 + sp * (i - 1.5) * 0.043, hd + sp * spl, cu, ln, 0.021, 'hand.R', claw=0.06)
    finger(b, WR_R + hd * 0.06 + sp * 0.075, sp * 0.8 + hd * 0.6, cu + hd, 0.16, 0.022, 'hand.R', segs=(0.55, 0.45), claw=0.05)

def build_left_hand(b):
    """A fist round the staff: the fingers wrap its far side, the thumb the near one."""
    b.side = 1
    bone('hand.L', WR_L, WR_L + V((0.15, 0, 0)), 'farm.L')
    b.blob(WR_L + V((0.0, 0, 0)), (0.05, 0, 0), 0.05, 0.055, 'hand.L', bcol, mat=MBONE)
    b.blob(GRIP + V((-0.045, 0.0, 0.0)), (0, 0, 0.10), 0.05, 0.075, 'hand.L', bcol, up=(0, 1, 0), e=2.6, mat=MBONE)
    R = 0.073
    for i in range(4):
        z = GZ + 0.075 - 0.05 * i
        pts = [GRIP + V((R * cos(a), -R * sin(a), z - GZ - 0.012 * (j / 5))) for j, a in enumerate([radians(x) for x in (165, 115, 65, 15, -40, -85)])]
        b.tube(pts, [0.024, 0.026, 0.024, 0.024, 0.021, 0.017], 'hand.L', bcol, k=11, n=7, mat=MBONE, up=Z, capk=1.0,
               mod=lambda t, th: 1 + 0.16 * sin(t * pi * 3) ** 2)
    pts = [GRIP + V((R * cos(a), R * sin(a), 0.10 + 0.03 * j / 3)) for j, a in enumerate([radians(x) for x in (170, 120, 70, 25)])]
    b.tube(pts, [0.027, 0.026, 0.023, 0.017], 'hand.L', bcol, k=8, n=7, mat=MBONE, up=Z, capk=1.0)

def build_pauldron(b, s):
    """Iron shoulder plate with a spiked rim, and a small bat wing standing up behind it."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, pw = 'pauld' + sfx, 'pwing' + sfx
    c = SH + V((0.0, 0.05, 0.135))
    bone(pa, SH + V((0, -0.08, 0.06)), SH + V((0, 0.16, 0.14)), 'chest', s)
    bone(pw, c + V((-0.08, 0.02, 0.05)), c + V((-0.12, 0.30, 0.30)), pa, s)
    nrm = V((0.0, 0.42, 0.907)).normalized()
    out = V((0, 0.907, -0.42))
    edge = lambda t, th, co: mix(mix(IRON, IRON_D, 0.5 * ss(0.3, 0.0, abs(cos(th)))), IRON_L, ss(0.75, 0.97, abs(cos(th))))
    b.tube([c + V((0.23, 0, 0)) + out * 0.02, c + nrm * 0.03, c + V((-0.23, 0, 0)) + out * 0.02],
           [(0.13, 0.05), (0.235, 0.075), (0.14, 0.05)], pa, edge, up=nrm, k=11, n=20, e=3.2, bend=-0.55, capk=1.3, mat=IRONM)
    lo = c + out * 0.19 - nrm * 0.085
    b.tube([lo + V((0.20, 0, 0)), lo + nrm * 0.02, lo + V((-0.20, 0, 0))], [(0.065, 0.03), (0.12, 0.045), (0.065, 0.03)], pa,
           edge, up=(nrm + out * 1.2).normalized(), k=9, n=16, e=3.2, bend=-0.35, capk=1.3, mat=IRONM)
    for x, o, ln in ((0.19, 0.17, 0.11), (0.0, 0.27, 0.12), (-0.19, 0.17, 0.11)):
        p = lo + V((x, 0, 0)) + out * (o - 0.19) * 0.4
        b.spine(p, p + (out + V((x * 1.5, 0, 0)) - nrm * 0.3).normalized() * ln, 0.03, pa, c0=IRON, c1=IRON_L, mat=IRONM)
    # a ragged purple flap under the plate
    for i, x in enumerate((0.16, 0.0, -0.16)):
        p = lo + V((x, 0, 0)) + out * 0.05 - nrm * 0.02
        flat(b, p, p + out * 0.07 - Z * (0.16 + 0.05 * (i == 1)), 0.09, pa, out, lambda t, th, co: mix(PUR_L, PUR, 0.3 + 0.5 * t))
    root = c + V((-0.09, 0.02, 0.06))
    batwing(b, root, [root + V(t) for t in ((-0.06, 0.12, 0.38), (-0.18, 0.36, 0.32), (-0.24, 0.47, 0.10), (-0.16, 0.32, -0.04))], pw)

# ------------------------------------------------------------------ staff
SKC = V((SX + 0.03, SY, 2.03))                # centre of the staff's skull
SF = V((1.0, 0, -0.12)).normalized()         # it looks forward and a little down
SU = V((-SF.z, 0, SF.x))
SKS = 1.22
SK_PIV = V((SX, SY, 1.86))

def build_staff(b):
    b.side = 1
    bone('staff', (SX, SY, 0), (SX, SY, 1.0), 'root')
    bone('skull', SK_PIV, (SX + 0.02, SY, 2.26), 'staff')
    o = V((SX, SY, 0))
    b.tube([o + V(p) for p in ((0, 0, 0.0), (0.022, -0.016, 0.32), (-0.022, 0.012, 0.66), (0.016, 0.02, 0.98), (0, 0, GZ),
                               (-0.02, -0.012, 1.56), (0.004, 0, 1.84))],
           [0.028, 0.036, 0.038, 0.04, 0.04, 0.044, 0.05], 'staff', wcol, k=41, n=10, mat=WOODM, capk=0.8,
           mod=lambda t, th: 1 + 0.13 * sin(t * 27) * sin(th * 2 + t * 13) + 0.08 * sin(t * 61 + th))
    for z, a in ((0.52, 0.8), (1.05, 3.6), (1.50, 2.2)):   # stumps of twigs
        d = V((cos(a), sin(a), 0.5)).normalized()
        b.spine(o + V((0, 0, z)), o + V((0, 0, z)) + d * 0.09, 0.028, 'staff', c0=WOOD, c1=WOOD_D, mat=WOODM)
    # iron collar with spikes
    b.tube([o + V((0, 0, 1.70)), o + V((0, 0, 1.80))], [0.078, 0.082], 'staff', rim(IRON, IRON_L, 0.3), n=12, k=3, e=2.4, mat=IRONM,
           capk=0.15)
    for i in range(5):
        a = 2 * pi * i / 5 + 0.3
        p = o + V((0.07 * cos(a), 0.07 * sin(a), 1.75))
        b.spine(p, p + V((cos(a), sin(a), -0.15)).normalized() * 0.12, 0.026, 'staff', c0=IRON, c1=IRON_L, mat=IRONM)
    with scaled(b, SK_PIV, SKS):
        at = lambda f, u, y=0.0: SKC + SF * f + SU * u + V((0, y, 0))
        b.blob(SKC + SU * 0.02, SF * 0.17, 0.135, 0.145, 'skull', bcol, up=SU, n=18, k=12, e=2.2, mat=MBONE)
        b.blob(at(0.125, 0.035), V((0, 0.115, 0)), 0.04, 0.035, 'skull', mix(BONE, IVORY, 0.6), up=SU, e=2.4, k=8, mat=MBONE)
        b.blob(at(0.115, -0.085), SF * 0.065, 0.082, 0.05, 'skull', bcol, up=SU, e=2.5, k=8, n=14, mat=MBONE)
        b.blob(at(0.168, -0.035), SU * 0.03 + SF * 0.01, 0.02, 0.02, 'skull', PUR_VD, up=SF, k=6, n=8, mat=MBONE)
        for sg in (1, -1):
            ey = at(0.135, -0.012, 0.062 * sg)
            b.blob(ey, V((0, 0.046, 0.004 * sg)), 0.038, 0.036, 'skull', PUR_VD, up=SF, k=8, n=12, mat=MBONE)
            b.blob(ey + SF * 0.02, V((0, 0.03, 0.003 * sg)), 0.026, 0.025, 'skull', EMBER, up=SF, k=6, n=10, mat=GLOWM)
            b.tube([at(0.13, -0.05, 0.10 * sg), at(0.02, -0.05, 0.135 * sg), at(-0.06, -0.03, 0.12 * sg)], [0.022, 0.018, 0.015], 'skull',
                   bcol, k=6, n=7, mat=MBONE)
            for i, (y, ln) in enumerate(((0.012, 0.035), (0.034, 0.033), (0.057, 0.085), (0.072, 0.03))):   # teeth, one fang
                f = 0.178 - y * y * 9 - (0.03 * (i - 2) if i > 2 else 0)
                p = at(f, -0.125, y * sg)
                b.spine(p + SU * 0.02, p - SU * ln, 0.015, 'skull', c0=IVORY, c1=IVORY, mat=MBONE)
        # iron crown: a band over the brow, a peak down the forehead, three spikes, and the wings at the temples
        b.tube([at(-0.01, 0.085), at(-0.015, 0.12)], [(0.134, 0.176), (0.115, 0.152)], 'skull', rim(IRON, IRON_L, 0.3), up=SF, n=20,
               k=3, e=2.2, mat=IRONM, capk=0.3)
        b.tube([at(0.165, 0.10), at(0.178, 0.045), at(0.18, 0.0)], [(0.04, 0.012), (0.025, 0.01), (0.006, 0.006)], 'skull', IRON,
               up=SF, k=5, n=8, e=3, mat=IRONM)
        for y, f, ln in ((0.0, 0.0, 0.12), (0.07, 0.07, 0.085), (-0.07, 0.07, 0.085), (0.0, 0.12, 0.08)):
            p = at(f, 0.135 - abs(y) * 0.25, y)
            b.spine(p, p + (SU + SF * f * 2 + V((0, y * 3, 0))).normalized() * ln, 0.026, 'skull', c0=IRON, c1=IRON_L, mat=IRONM)
    for sg, sfx in ((1, '.L'), (-1, '.R')):
        root = SK_PIV + (SKC + SU * 0.085 + V((-0.02, 0.135 * sg, 0)) - SK_PIV) * SKS
        bone('swing' + sfx, root, root + V((0, 0.30 * sg, 0.20)), 'skull')
        tips = [root + V((x, y * sg, z)) for x, y, z in ((-0.03, 0.13, 0.36), (-0.09, 0.36, 0.24), (-0.12, 0.47, 0.03), (-0.09, 0.36, -0.14),
                                                       (-0.03, 0.12, -0.10))]
        batwing(b, root, tips, 'swing' + sfx, r=0.02, horn=0.10)

# ------------------------------------------------------------------ boots
def build_boot(b, s):
    b.side = s
    ft = 'foot' + ('.L' if s > 0 else '.R')
    bone(ft, (0.06, 0.21, 0.12), (0.46, 0.235, 0.05), 'root', s)
    bcl = lambda t, th, co: mix(BOOT, BOOT_D, ss(0.3, -0.8, sin(th)) * 0.7)
    b.blob((0.29, 0.225, 0.085), (0.235, 0.015, -0.01), 0.115, 0.085, ft, bcl, e=2.4, n=12, k=9, mat=LEATH)
    b.blob((0.44, 0.232, 0.075), (0.10, 0.008, 0), 0.10, 0.075, ft, bcl, e=2.3, n=10, k=7, mat=LEATH)
    b.tube([(0.12, 0.21, 0.10), (0.06, 0.20, 0.45)], [0.10, 0.11], ft, PUR_VD, n=8, k=3, mat=CLOTH)

def build(b):
    build_robe(b)
    build_mantle(b)
    build_hood(b)
    build_sleeve(b, 1, EL_L, WR_L, (0, 0, -1))
    build_sleeve(b, -1, EL_R, WR_R, (0.3, 0.5, -0.4))
    build_left_hand(b)
    build_right_hand(b)
    for s in (1, -1):
        build_pauldron(b, s)
        build_boot(b, s)
    build_staff(b)
    b.side = 1
    if mode_geometry():
        with extras(b):
            heap(b, MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, peak=MOUND_PEAK, seed=31, clod=0.08)

# ------------------------------------------------------------------ burrowed mode: the earth (world units)
HEAP_PROF = [(0.0, 1.00), (0.22, 0.93), (0.50, 0.72), (0.78, 0.44), (1.0, 0.16)]

def heap(b, c, rx, ry, h, mats, peak=(0.0, 0.0), seed=1, k=1.0, parent='root', clod=0.10):
    """A rough heap of loose earth around the ground point c: radii rx (along X), ry, height h, its top shifted
    by `peak`. The lobed main heap with nine big and six small clumps sits on the bone 'zmound', two flank humps
    and three pebbles on 'zmound2' (so that a wave can run through the heap), three loose clods of size `clod` on
    the bones CLODS, resting on the rim. The clumps take the three earth materials at random. World units; k
    rescales for a Builder that scales its vertices. 396 vertices. Bone heads are 0.04 below the ground: a
    hidden part is out of sight; in bone space the height is the second scale value."""
    import random
    rng = random.Random(seed)
    c, pk = V(c), V((peak[0], peak[1], 0))
    earth, light, dark = mats
    for nm in ('zmound', 'zmound2'):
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
           'zmound', (0.3, 0.2, 0.1), n=n, up=(1, 0, 0), capk=0.5, caps=(False, True),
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
        b.blob(p * k, V((-sin(a), cos(a), 0)) * s * 1.2 * k, s * 0.9 * k, h * rng.uniform(0.50, 0.62) * k, 'zmound2', (0.3, 0.2, 0.1),
               up=(0, 0, 1), n=8, k=3, mat=earth if i else dark, e=2.4)
    for i in range(15):     # clumps on the heap: nine big ones, six small ones between them
        big = i < 9
        a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / (9 if big else 6) + (0.0 if big else 0.4)
        r = rng.uniform(0.25, 0.88) if big else rng.uniform(0.10, 0.70)
        z, sh = surf(r)
        s = R * (rng.uniform(0.11, 0.20) * (0.7 + 0.5 * r) if big else rng.uniform(0.065, 0.095))
        chunk('zmound', c + sh + V((rx * r * cos(a), ry * r * sin(a), z + s * 0.2)), s, *((5, 3) if big else (4, 2)))
    for i in range(3):      # pebbles beside it
        a = rng.uniform(0, 2 * pi)
        s = R * rng.uniform(0.045, 0.07)
        chunk('zmound2', c + V((rx * 1.10 * cos(a), ry * 1.10 * sin(a), s * 0.3)), s, 4, 2)
    for i, nm in enumerate(CLODS):
        a = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / len(CLODS) + 0.9
        p = c + V((rx * 1.05 * cos(a), ry * 1.05 * sin(a), -0.04))
        bone(nm, p, p + V((0, 0, 0.2)), parent)
        chunk(nm, p, clod * rng.uniform(0.8, 1.2), 4, 2, mat=(earth, light, dark)[i % 3])

def earth(fk, scales, grow, height=None, wave=0.0, tilt=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow); wave swells the flank humps against the main heap; tilt is a rotation of the heap."""
    for nm, sg in (('zmound', 1.0), ('zmound2', -1.0)):
        fk[nm] = (tilt if tilt is not None and nm == 'zmound' else Matrix.Identity(4), (0, 0, 0))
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

MOUND_C, MOUND_R, MOUND_H, MOUND_PEAK = V((0.18, 0.20, 0)), (0.78, 1.02), 0.52, (-0.06, 0.10)
# The exporter orders sibling joints by name, and this rig has old joints directly under the root (feet, staff):
# the earth bones are named to sort after them (z...), so the old joints keep their numbers.
CLODS = ['zclod1', 'zclod2', 'zclod3']

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 28, 24
STRIDE, DUTY = 0.34, 0.62           # a shuffle: short steps, both feet down for a while
TRAVEL = STRIDE / DUTY
STAFF_DUTY = 0.60                   # the staff is planted once per cycle and stays down this long
D = radians

def legs():
    """The left arm is the kit's only IK chain here: its wrist follows the staff. The legs are hidden by the robe."""
    return [dict(bones=('uarm.L', 'farm.L', 'hand.L'), pole=(-0.4, 0.6, -1.0), ph=0.0, lift=0.0, s=1, droop=90)]

def staff_pose(grip, a, roll=0.0):
    """FK entry of the staff for the hand's grip point at GRIP + grip and the staff tilted forward by `a` (radians,
    0 = upright) and sideways by `roll`; also the arm's IK answer (wrist offset, hand pitch)."""
    R = Rx(roll) @ Ry(a)
    g = GRIP + V(grip)
    base = g - R @ V((0, 0, GZ))
    return (R, base - V((SX, SY, 0))), (V(grip), a / (pi / 2))

def walk(f):
    """Hunched shuffle: short steps, the body bobbing and swaying, the staff swung forward and planted once a cycle
    and then left behind with the ground until the hand has passed it."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    fk = {
        'body': (Ry(D(8 + 2.5 * sin(2 * w + 0.3))) @ Rz(D(5) * sin(w)) @ Rx(D(3.5) * sin(w + 0.5)),
                 (0, 0.025 * sin(w), -0.012 + 0.022 * cos(2 * w + 0.4))),
        'chest': (Rz(-D(4) * sin(w)) @ Ry(D(2 * sin(2 * w - 0.6))),),
        'head': (Ry(D(4 + 3 * sin(2 * w - 0.9))) @ Rz(D(3) * sin(w + 0.4)),),
        'hood_tip': (Ry(D(9 * sin(2 * w - 1.9))),),
        'hem_f': (Ry(D(3 + 7 * sin(2 * w + 1.2))),),
        'hem_b': (Ry(D(5 + 6 * sin(2 * w + 2.2))),),
        'book': (Rx(D(7 * sin(2 * w + 0.8))),),
        'uarm.R': (Ry(D(9 * sin(w + pi))),),
        'farm.R': (Ry(-D(7 + 6 * sin(w + pi - 0.6))),),
        'hand.R': (Ry(D(8 * sin(w + pi - 1.2))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Rx(D(6) * sin(w - 0.8)) @ Ry(D(5 + 4 * sin(2 * w + 1.6))),)
        fk['pwing' + sfx] = (Rx(s * D(7 * sin(2 * w - 0.8 + (0 if s > 0 else 1.0)))),)
        fk['swing' + sfx] = (Rx(s * D(6 * sin(2 * w - 2.0))),)
        off, sw = step(dict(ph=0.0 if s > 0 else 0.5, lift=0.06, s=s), phi, STRIDE, DUTY, swing_out=0.0)
        fk['foot' + sfx] = (Ry(D(10) * sw), off)
    # the staff's foot steps like a third leg, in time with the right foot; the grip stays near the body
    off, sw = step(dict(ph=0.42, lift=0.13, s=1), phi, TRAVEL * STAFF_DUTY, STAFF_DUTY, swing_out=0.0)
    bx, bz = off.x + 0.06, off.z
    gx, gz = 0.30 * off.x + 0.02, 0.55 * bz + 0.012 * cos(2 * w + 0.4)
    a = atan2(GRIP.x + gx - (SX + bx), GRIP.z + gz - bz)
    gz = bz + GZ * cos(a) - GZ          # exactly on the staff
    gx = bx + GZ * sin(a)
    fk['staff'], arm = staff_pose((gx, 0, gz), a)
    return fk, (lambda lg: arm), {}

F_WIND, F_HIT, F_HOLD = 7.0, 10.5, 15.0

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def attack(f):
    """Grave Grasp: the staff is lifted and drawn back while the skull flares (frames 0-7), then thrust forward to
    point ahead, the right hand clawing out beside it (10.5); it is held there while the hands of the dead rise,
    and returns to the rest pose at 24. The feet stay planted."""
    k3 = lambda a, b, c: [(F_WIND, a, 's'), (F_HIT, b, 'i'), (F_HOLD, c, 'o')]
    pitch = ac(k3(-8, 12, 10), f)
    fk = {
        'body': (Ry(D(pitch)), (ac(k3(-0.06, 0.10, 0.08), f), 0, ac(k3(0.02, -0.04, -0.03), f))),
        'chest': (Rz(D(ac(k3(10, -8, -6), f))) @ Ry(D(ac(k3(-5, 6, 4), f))),),
        'head': (Ry(D(ac(k3(-12, 9, 6), f))),),
        'hood_tip': (Ry(D(ac([(F_WIND, 10, 's'), (F_HIT + 1, -22, 'i'), (16, 8, 's'), (20, -3, 's')], f))),),
        'hem_f': (Ry(D(ac([(F_WIND, -9, 's'), (11, 15, 'i'), (16, -6, 's'), (20, 3, 's')], f))),),
        'hem_b': (Ry(D(ac([(F_WIND, -7, 's'), (11.5, 10, 'i'), (17, -6, 's'), (21, 3, 's')], f))),),
        'book': (Rx(D(ac([(F_WIND, -8, 's'), (11.5, 14, 'i'), (16, -6, 's'), (20, 3, 's')], f))),),
        'uarm.R': (Ry(D(ac(k3(28, -84, -78), f))) @ Rz(D(ac(k3(-10, 10, 8), f))),),
        'farm.R': (Ry(D(ac(k3(-35, -8, -10), f))),),
        'hand.R': (Ry(D(ac(k3(-20, -32, -26), f))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Ry(D(ac([(F_WIND, -6, 's'), (11, 12, 'i'), (16, -5, 's'), (20, 2, 's')], f))),)
        fk['pwing' + sfx] = (Rx(s * D(ac([(F_WIND, 22, 's'), (F_HIT, -24, 'i'), (14, 10, 's'), (18, -4, 's')], f))),)
        fk['swing' + sfx] = (Rx(s * D(ac([(F_WIND - 1, 30, 's'), (F_HIT, -28, 'i'), (14, 12, 's'), (18, -5, 's')], f))),)
    grip = (ac(k3(-0.12, 0.22, 0.20), f), ac(k3(-0.15, -0.20, -0.20), f), ac(k3(0.45, 0.12, 0.10), f))
    fk['staff'], arm = staff_pose(grip, D(ac(k3(-18, 52, 48), f)))
    scales = {'skull': 1 + ac([(8.5, 0.0, 's'), (10.0, 0.30, 'i'), (12.5, 0.0, 'o')], f)}
    return fk, (lambda lg: arm), scales

# ------------------------------------------------------------------ strike effect (frames here are scene frames: pose f + 1)
FXC = (1.0, 0.05, 0.07)                       # the red of the staff skull's glow in the game's picture
CAM_AX = V((0.866, 0.5, 0))                   # horizontal axis that both render cameras see broadside
CAM_AX2 = V((-0.5, 0.866, 0))

def skull_centre():
    pb = bpy.data.objects[UNIT['slug'] + 'Rig'].pose.bones['skull']
    return pb.head.lerp(pb.tail, 0.45)

def flare(f0, f1, r, turns=1.0, ax=CAM_AX):
    """A burst round the staff's skull: a spoke swept once round it, leaving a fading disc."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / (f1 - f0)))
        a = 2 * pi * turns * u + 0.6
        c = skull_centre()
        return c, c + (ax * cos(a) + Z * sin(a)) * r * (0.75 + 0.25 * sin(pi * u))
    return dict(seg=seg, window=(f0, f1), reach=1.0, fade=5.0, sparks=0.10)

def tendril(path, width, f0, f1, ax, **kw):
    """A ribbon growing along path(u): at each moment it spans the width across `ax`."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / (f1 - f0)))
        p, wd = path(u), width(u)
        return p - ax * wd, p + ax * wd
    return dict(dict(seg=seg, window=(f0, f1), reach=1.0, fade=9.0, sparks=0), **kw)

def grave_hand(P, t0, size, lean):
    """One hand of the dead: a ring opens on the ground, an arm rises out of it and spreads four fingers and a
    thumb that hook inward. P: where it stands, t0: frame it starts, lean: sideways lean of the arm."""
    P = V(P)
    out = []
    def circle(f):
        u = max(0.0, min(1.0, (f - (t0 - 1.5)) / 3.0))
        a = 2 * pi * 1.3 * u
        return P + V((0, 0, 0.015)), P + V((cos(a), sin(a), 0)) * 0.26 * size + V((0, 0, 0.015))
    out.append(dict(seg=circle, window=(t0 - 1.5, t0 + 1.5), reach=0.55, fade=10.0, sparks=0.12))
    H = 0.52 * size
    arm = lambda u: P + V((0, 0, 0.02 + H * u)) + CAM_AX * lean * u * u
    palm = arm(1.0)
    for ax in (CAM_AX, CAM_AX2):
        out.append(tendril(arm, lambda u: (0.055 + 0.065 * u) * size, t0, t0 + 2.2, ax, sparks=0.2 if ax is CAM_AX else 0))
    for j in range(4):
        o = (j - 1.5)
        def fing(u, o=o):
            return (palm - Z * 0.06 * size + CAM_AX * (o * 0.065 + lean * 0.3 * u + o * 0.16 * u - o * 0.15 * u ** 3) * size
                    + Z * (0.40 - 0.05 * abs(o)) * u * size + CAM_AX2 * 0.10 * u * u * size)
        out.append(tendril(fing, lambda u: 0.038 * size, t0 + 1.3 + 0.12 * j, t0 + 3.0 + 0.12 * j, CAM_AX))
    sg = 1 if lean <= 0 else -1
    thumb = lambda u: arm(0.72) + (CAM_AX * sg * (0.06 + 0.22 * u) + Z * (0.22 * u - 0.06 * u * u)) * size
    out.append(tendril(thumb, lambda u: 0.038 * size, t0 + 1.2, t0 + 2.6, CAM_AX))
    return out

FW, FH = F_WIND + 1, F_HIT + 1
FX = dict(clip='Attack', color=FXC,
          trails=[dict(bone='skull', window=(FW + 1.5, FH + 3.5), reach=0.95, sparks=0.05),
                  flare(FW - 1.5, FW + 1.5, 0.42), flare(FH + 1.0, FH + 3.5, 0.55, ax=V((0, 1, 0)))]
          + grave_hand((1.15, -0.45, 0), FH + 1.5, 1.45, 0.10) + grave_hand((1.50, 0.60, 0), FH + 2.3, 1.5, -0.12)
          + grave_hand((1.68, -0.30, 0), FH + 3.1, 1.6, 0.08) + grave_hand((1.35, -1.25, 0), FH + 3.9, 1.35, -0.10))

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels, so that the pale skull, the bone hands and the iron
    highlights do not glow, only the staff's red."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * ((a[:, :, 0:1] > a[:, :, 1:2] * 1.3) & (a[:, :, 0:1] > a[:, :, 2:3] * 1.3))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = red_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Loop that starts and ends exactly in the rest pose: the acolyte breathes under the robe, the hood turns
    slowly as if listening, the free hand curls, the staff tilts a little and the skull's wings beat twice."""
    w = 2 * pi * f / IDLE_FRAMES
    fk = {
        'body': (Ry(D(0.8) * sin(w)), (0, 0, -0.012 * (0.5 - 0.5 * cos(w)))),
        'chest': (Ry(D(-1.2) * sin(w)) @ Rz(D(1.5) * osc(w, 0.7)),),
        'head': (Rz(D(7.0) * sin(w)) @ Ry(D(2.0) * osc(2 * w, 0.6)),),
        'hood_tip': (Ry(D(5) * osc(w, 1.4)),),
        'hem_f': (Ry(D(2.5) * osc(w, 1.0)),),
        'hem_b': (Ry(D(2.5) * osc(w, 1.8)),),
        'book': (Rx(D(3) * osc(w, 1.2)),),
        'uarm.R': (Ry(D(2.0) * osc(w, 0.5)),),
        'farm.R': (Ry(D(-4.0) * (0.5 - 0.5 * cos(w))),),
        'hand.R': (Ry(D(-12) * (0.5 - 0.5 * cos(2 * w))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Rx(D(2.5) * osc(w, 0.9)),)
        fk['pwing' + sfx] = (Rx(s * D(5) * osc(w, 1.1)),)
        fk['swing' + sfx] = (Rx(s * D(14) * (0.5 - 0.5 * cos(2 * w)) ** 2),)
    fk['staff'], arm = staff_pose((0.012 * sin(w), 0, 0.012 * (0.5 - 0.5 * cos(w))), D(1.5) * sin(w), D(1.0) * osc(w, 0.8))
    return fk, (lambda lg: arm), {}

# ------------------------------------------------------------------ Cast: Neural Parasite
CAST_FRAMES = 30
C_WIND, C_REL, C_HOLD = 8.0, 11.0, 19.0
CAST_GRIP = (0.02, -0.10, 0.42)       # where the hand holds the staff while the spell is out

def cc(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)

def cast(f):
    """Neural Parasite: the acolyte hunches and draws the staff down and in, the free hand at its chest (frames
    0-8), then throws the staff straight up over its head and the free arm out to the side, the hood tipped back
    and the skull's wings spread (11); it holds while the tendril leaves the skull, and returns to the rest pose
    at 30. Unlike the Attack nothing is thrust forward."""
    k3 = lambda a, b, c: [(C_WIND, a, 's'), (C_REL, b, 'i'), (C_HOLD, c, 'o')]
    fk = {
        'body': (Ry(D(cc(k3(9, -7, -6), f))), (cc(k3(0.03, -0.05, -0.04), f), 0, cc(k3(-0.06, 0.03, 0.02), f))),
        'chest': (Ry(D(cc(k3(6, -8, -7), f))) @ Rz(D(cc(k3(-6, 6, 5), f))),),
        'head': (Ry(D(cc(k3(12, -20, -17), f))),),
        'hood_tip': (Ry(D(cc([(C_WIND, -8, 's'), (C_REL + 1, 20, 'i'), (17, -7, 's'), (23, 3, 's')], f))),),
        'hem_f': (Ry(D(cc([(C_WIND, 7, 's'), (12, -12, 'i'), (18, 5, 's'), (24, -2, 's')], f))),),
        'hem_b': (Ry(D(cc([(C_WIND, 6, 's'), (12.5, -9, 'i'), (19, 5, 's'), (25, -2, 's')], f))),),
        'book': (Rx(D(cc([(C_WIND, 6, 's'), (12, -12, 'i'), (18, 5, 's'), (24, -2, 's')], f))),),
        'uarm.R': (Rx(D(cc(k3(8, -98, -92), f))) @ Ry(D(cc(k3(-38, 6, 4), f))),),
        'farm.R': (Ry(D(cc(k3(-70, -14, -18), f))),),
        'hand.R': (Ry(D(cc(k3(-25, -40, -34), f))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Rx(-s * D(cc([(C_WIND, -5, 's'), (12, 12, 'i'), (18, -4, 's'), (24, 2, 's')], f))),)
        fk['pwing' + sfx] = (Rx(s * D(cc([(C_WIND, -20, 's'), (C_REL, 26, 'i'), (16, 14, 's'), (C_HOLD, 18, 's')], f))),)
        fk['swing' + sfx] = (Rx(s * D(cc([(C_WIND, -24, 's'), (C_REL, 34, 'i'), (14, 20, 's'), (16.5, 34, 's'), (C_HOLD, 24, 's')], f))),)
    g = CAST_GRIP
    grip = (cc(k3(-0.10, g[0], g[0]), f), cc(k3(-0.14, g[1], g[1]), f), cc(k3(-0.16, g[2], g[2] - 0.02), f))
    fk['staff'], arm = staff_pose(grip, D(cc(k3(14, -5, -4), f)), D(cc(k3(8, -4, -3), f)))
    scales = {'skull': 1 + cc([(C_WIND, -0.06, 's'), (C_REL, 0.32, 'i'), (14, 0.12, 'o'), (C_HOLD, 0.14, 's'), (24, 0, 's')], f)}
    return fk, (lambda lg: arm), scales

CASTC = (1.0, 0.06, 0.40)
PARA_FROM, PARA_TO = SKC + V(CAST_GRIP), V((2.05, 0.10, 0.75))
CR = C_REL + 1

def parasite(u):
    return PARA_FROM.lerp(PARA_TO, u) + V((0, 0.10 * sin(7 * u) * (1 - u), 0.30 * sin(pi * u) + 0.07 * sin(9 * u + 1) * (1 - u)))

CASTFX = dict(clip='Cast', color=CASTC,
              trails=[flare(CR - 1.0, CR + 1.5, 0.50), flare(CR + 4.5, CR + 7.0, 0.34, ax=V((0, 1, 0))),
                      tendril(parasite, lambda u: 0.065 * (1 - 0.45 * u), CR + 0.5, CR + 6.5, Z, sparks=0.06),
                      tendril(parasite, lambda u: 0.065 * (1 - 0.45 * u), CR + 0.5, CR + 6.5, V((0, 1, 0)))])

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the acolyte stands SINK deeper in the ground with the shoulder
# plates drawn down, the staff STAFF_SINK deeper and closer to it, so that only the hood and the staff's winged
# skull stand out of the heap.
SINK, STAFF_SINK = 1.44, 1.27
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BWALK_FRAMES = 36, 30, 48, 28
BTRAVEL = 0.34
CLOD_FROM = [MOUND_C + V((0.35 * cos(a), 0.45 * sin(a), 0.12)) for a in (0.3, 2.5, 4.4)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, nod=0.0, turn=0.0, tilt=0.0, sroll=0.0, slift=0.0, flap=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the feet tread and
    the robe flap with phase w; lift, and yaw, pitch, roll (degrees) move the body on top; nod and turn (degrees)
    move the hood; tilt and sroll (degrees) lean the staff, slift raises it, flap (degrees) beats the skull's wings."""
    v = u * u * (3 - 2 * u)
    fk = {
        'body': (Rz(D(yaw)) @ Rx(D(roll)) @ Ry(D(pitch)), (0, 0, lift - SINK * u)),
        'head': (Rz(D(turn)) @ Ry(D(8 * v + nod)),),
        'hood_tip': (Ry(D(10 * churn * sin(w - 1.0))),),
        'hem_f': (Ry(D(-14 * churn * (0.5 + 0.5 * sin(w)))),),
        'hem_b': (Ry(D(14 * churn * (0.5 + 0.5 * sin(w + 1.0)))),),
        'uarm.R': (Rx(D(10 * v)) @ Ry(D(12 * churn * sin(w))),),
        'farm.R': (Ry(D(-10 * churn * (0.5 + 0.5 * sin(w + 0.6)))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Rx(-s * D(10 * churn * (0.5 + 0.5 * sin(w + 0.5)))),)
        fk['pauld' + sfx] = (Rx(s * D(12 * v)), (0, -s * 0.10 * v, -0.30 * v))
        fk['pwing' + sfx] = (Rx(-s * D(65 * v)),)
        fk['swing' + sfx] = (Rx(s * D(flap)),)
        ph = w + (0 if s > 0 else pi)
        fk['foot' + sfx] = (Ry(D(8) * churn * max(0.0, cos(ph)) * (1 - u)),
                            V((0.04 * churn * sin(ph), 0, -SINK * u + 0.07 * churn * max(0.0, cos(ph)) * (1 - u))))
    fk['staff'], arm = staff_pose((-0.06 * v, -0.20 * v, slift - STAFF_SINK * u), D(tilt), D(sroll - 5 * v))
    return fk, (lambda lg: arm), {}

def burrowed_enter(f):
    """From the rest pose: the acolyte hunches, lifts the staff and stamps it down, then treads and twists itself
    into the ground while the heap spreads and rises and three clods fly up; the staff sinks with it. It ends in
    the burrowed pose and holds."""
    u = curve([(6, 0, 's'), (30, 1, 's')], f)
    churn = curve([(2, 0, 's'), (7, 1, 's'), (24, 1, 's'), (32, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, yaw=8.0 * churn * sin(2 * pi * f / 6),
                                roll=2.5 * churn * sin(2 * pi * f / 6 + 1.2),
                                lift=curve([(0, 0, 's'), (5, -0.07, 's'), (14, -0.03, 's'), (30, 0, 's')], f),
                                pitch=curve([(0, 0, 's'), (5, 9, 's'), (20, 4, 's'), (32, 0, 's')], f),
                                nod=curve([(0, 0, 's'), (5, 8, 's'), (20, -4, 's'), (33, 0, 's')], f),
                                slift=curve([(0, 0, 's'), (3.5, 0.16, 's'), (6, 0, 'i'), (36, 0, 's')], f),
                                tilt=curve([(0, 0, 's'), (4, -5, 's'), (12, 4, 's'), (31, 0, 's')], f),
                                flap=curve([(0, 0, 's'), (4, 25, 's'), (8, -10, 's'), (14, 0, 's')], f))
    earth(fk, scales, curve([(5, 0, 's'), (28, 1, 'o')], f), curve([(5, 0, 's'), (20, 0.7, 's'), (28, 1.08, 's'), (34, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 8 + 6 * i, 10, CLOD_FROM[i], apex=0.7 + 0.12 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the hood turns slowly from side to side and rises with a breath, the staff's
    skull beats its wings twice."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.014 * sin(w), turn=10.0 * sin(w), nod=1.5 * osc(2 * w, 0.6),
                                sroll=1.5 * osc(w, 0.9), flap=16 * (0.5 - 0.5 * cos(2 * w)) ** 2)
    earth(fk, scales, 1.0, 1.0 + 0.025 * sin(w))
    no_clods(fk, scales)
    return fk, foot, scales

def burrowed_walk(f):
    """A moving heap: the earth swells and rocks as a low wave runs through it, the hood bobs and sways with it,
    the staff's skull leans back and forth like a pole being pushed along, and clods tumble off the front."""
    w = 2 * pi * f / BWALK_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.03 * sin(2 * w), roll=3.5 * sin(w), pitch=2.0 * sin(2 * w + 0.8), yaw=4.0 * sin(w + 0.5),
                                turn=-4.0 * sin(w + 0.5), nod=2.5 * sin(2 * w - 0.6), tilt=5.0 * sin(2 * w - 0.9),
                                sroll=3.0 * sin(w - 0.4), slift=0.03 * sin(2 * w - 1.5), flap=10 * sin(2 * w - 2.0))
    earth(fk, scales, 1.0, 1.0 + 0.07 * sin(2 * w + 0.5), wave=0.07 * sin(2 * w - 1.2),
          tilt=Ry(radians(1.5) * sin(2 * w)) @ Rx(radians(1.2) * sin(w)))
    for i, nm in enumerate(CLODS):
        a = (0.7, -0.8, 0.0)[i]
        p0 = MOUND_C + V((0.45 * cos(a), 0.62 * sin(a), 0.27))
        fling(fk, scales, nm, f, 1 + 8 * i, 9, p0, p0 + V((-0.42 - BTRAVEL * 9 / BWALK_FRAMES, 0.5 * sin(a), -0.29)), apex=0.16, spin=4.0)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the acolyte climbs out on its staff with treading feet,
    twisting the earth off, while the soil spreads flat and vanishes; it settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (19, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (17, 1, 's'), (24, 0, 's')], f)
    shake = curve([(10, 0, 's'), (15, 1, 's'), (21, 1, 's'), (27, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, yaw=7.0 * shake * sin(2 * pi * f / 5),
                                lift=curve([(0, 0, 's'), (3, 0.05, 's'), (19, 0.0, 's'), (23, -0.05, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                pitch=curve([(0, 0, 's'), (8, -5, 's'), (21, 6, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                nod=curve([(0, 0, 's'), (8, -10, 's'), (21, 5, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                tilt=curve([(0, 0, 's'), (10, 5, 's'), (20, -3, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                flap=curve([(0, 0, 's'), (5, 28, 's'), (10, -8, 's'), (15, 22, 's'), (22, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (18, 1.2, 's')], f)
    earth(fk, scales, g if f < 19 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (18, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 2 + 2 * i, 10, CLOD_FROM[i], apex=0.85 - 0.12 * (i % 2))
    return fk, foot, scales

UNIT = dict(
    slug='necro_acolyte',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/necro_acolyte_idle.png',
    describe='a short hooded necromancer acolyte in a long tattered purple robe, the face a black void under the hood, bat-wing iron shoulder plates, a necklace of small skulls and fangs, red leather belts with a book, holding a gnarled wooden staff topped with a bat-winged skull with glowing red eyes',
    paint_style='patched tattered dark purple cloth with stitched patches, dark grey iron plates, crimson leather belts, ivory bone, brown gnarled wood, glowing red eyes.',
    materials=MATS,
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'staff', 'skull', 'swing'),
    legs=legs,
    frame=((0.17, 0.265, 1.305), 2.65),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(cast)),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedWalk': dict(frames=BWALK_FRAMES, pose=burrowed_walk, loop=True, travel=BTRAVEL),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[FX, CASTFX],
)
run(UNIT, __file__)
