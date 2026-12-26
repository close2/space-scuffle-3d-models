"""Blighted Bloater / blighted_bloater (nocturne_coven): a squat, hugely fat stitched corpse with a belly full of
glowing red pustules, a small helmeted skull head sunk between its shoulders, a spiked cleaver and a chained hook.
Run: ../kit/unit.sh blighted_bloater stills clip=Walk clip=Attack"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
MATS = [
    dict(name='Flesh', rough=0.55, coat=0.15),
    dict(name='Bone', rough=0.35, coat=0.4),
    dict(name='Iron', rough=0.42, coat=0.15, metallic=0.8),
    dict(name='Leather', rough=0.65, coat=0.1),
    dict(name='Glow', color=L(1.0, 0.10, 0.05), emit=5.0, rough=0.3),
    dict(name='Dark', rough=0.8, coat=0.0),
    dict(name='Pustule', rough=0.12, coat=1.0, emit=0.9),     # painted, and glowing
    # the side paint view is mirrored onto both halves, so the parts only the left side has keep their vertex colours
    dict(name='IronLeft', rough=0.42, coat=0.15, metallic=0.8, paint=False),
    dict(name='BoneLeft', rough=0.35, coat=0.4, paint=False),
]
FLESHM, BONEM, IRON, LEATHER, GLOWM, DARKM, PUSM, IRONL, BONEL = range(9)

FLESH = L(0.78, 0.70, 0.66); FLESH_D = L(0.55, 0.45, 0.44); FLESH_L = L(0.90, 0.85, 0.78)
PINK = L(0.70, 0.54, 0.51); RAW = L(0.62, 0.17, 0.15); SCAR = L(0.52, 0.20, 0.20); SORE = L(0.86, 0.45, 0.38)
BONEC = L(0.86, 0.81, 0.64); BONE_D = L(0.60, 0.48, 0.30); TOOTH = L(0.93, 0.88, 0.66)
STEEL = L(0.40, 0.40, 0.43); STEEL_D = L(0.19, 0.19, 0.22); STEEL_L = L(0.62, 0.62, 0.64); RUST = L(0.36, 0.21, 0.15)
REDL = L(0.50, 0.14, 0.14); REDL_D = L(0.30, 0.08, 0.08)
LEATH = L(0.38, 0.26, 0.17); LEATH_D = L(0.22, 0.15, 0.10); THREAD = L(0.20, 0.18, 0.18)
CLOTH = L(0.17, 0.16, 0.18); CLOTH_L = L(0.42, 0.36, 0.27)
MOUTH = L(0.22, 0.04, 0.05)
PUS = L(1.0, 0.30, 0.16); PUS_D = L(0.72, 0.10, 0.07); PUS_L = L(1.0, 0.66, 0.50)
X = V((1, 0, 0)); Y = V((0, 1, 0))

def flesh(dark=0.55, tint=None):
    """Pale dead flesh, darker and pinker on the underside of the part."""
    base = FLESH if tint is None else tint
    return lambda t, th, co: mix(mix(base, FLESH_D, dark * ss(0.3, -0.8, sin(th))), FLESH_L, 0.35 * ss(0.6, 1.0, sin(th)))

def iron(t, th, co):
    return mix(mix(STEEL_D, STEEL, 0.25 + 0.75 * abs(cos(th)) ** 2), RUST, 0.35 * ss(0.3, 0.9, sin(t * 23 + th * 3)))

def spike(b, base, d, ln, r, bone_, mat=IRON):
    """A straight cone; iron by default, bone with mat=BONEM."""
    base, d = V(base), V(d).normalized()
    c0, c1 = (STEEL_D, STEEL_L) if mat in (IRON, IRONL) else (BONE_D, BONEC)
    b.tube([base - d * r * 0.4, base + d * ln * 0.35, base + d * ln], [r, r * 0.62, r * 0.06], bone_,
           lambda t, th, co: mix(c0, c1, t), n=7, capk=1.2, mat=mat, up=d.orthogonal())

def horn(b, base, d, bend, ln, r, bone_, mat=BONEM):
    """A curved bone horn from base along d, curling toward bend."""
    base, d, bend = V(base), V(d).normalized(), V(bend).normalized()
    b.tube([base - d * r * 0.5, base + d * ln * 0.4 + bend * ln * 0.03, base + d * ln * 0.75 + bend * ln * 0.14, base + d * ln + bend * ln * 0.34],
           [r, r * 0.8, r * 0.5, r * 0.06], bone_, lambda t, th, co: mix(BONE_D, BONEC, ss(0.0, 0.5, t)), k=10, n=8, mat=mat,
           capk=1.5, up=d.orthogonal())

def ring_pt(c, tg, up, r, th, e=2.0, out=0.0):
    """Point and outward normal on a tube ring (the same construction as Builder.tube)."""
    nrm = (up - tg * up.dot(tg)).normalized()
    side = tg.cross(nrm)
    cs, sn = cos(th), sin(th)
    x = copysign(abs(cs) ** (2 / e), cs) * r[0]
    y = copysign(abs(sn) ** (2 / e), sn) * r[1]
    n = (side * (x / r[0] ** 2) + nrm * (y / r[1] ** 2)).normalized()
    return c + side * x + nrm * y + n * out, n

def seam(b, pn, bone_, every=2, w=0.06):
    """A stitched scar along [(point, normal), ...]: a raw raised line with dark iron staples across it."""
    pts = [p + n * 0.004 for p, n in pn]
    b.tube(pts, [(0.022, 0.012)] * len(pts), bone_, SCAR, n=6, up=pn[len(pn) // 2][1], mat=FLESHM, capk=1.0)
    for i in range(1, len(pn) - 1, every):
        p, n = pn[i]
        tg = (pn[i + 1][0] - pn[i - 1][0]).normalized()
        d = n.cross(tg).normalized()
        b.tube([p - d * w - n * 0.008, p - d * w * 0.5 + n * 0.024, p + d * w * 0.5 + n * 0.024, p + d * w - n * 0.008],
               [0.012] * 4, bone_, THREAD, n=5, mat=IRON, capk=0.5, up=n)

def links(b, p0, p1, bone_, link=0.085, r=0.04, mat=IRON):
    """Iron chain links from p0 to p1, alternately flat and on edge."""
    p0, p1 = V(p0), V(p1)
    d = (p1 - p0).normalized()
    u = d.orthogonal().normalized()
    nl = max(1, round((p1 - p0).length / link))
    for i in range(nl):
        c = p0.lerp(p1, (i + 0.5) / nl)
        b.blob(c, d * link * 0.66, r, r * 0.42, bone_, lambda t, th, co: mix(STEEL_D, STEEL, abs(cos(th))),
               up=u if i % 2 else d.cross(u), n=6, k=5, mat=mat, e=2.6)

# ------------------------------------------------------------------ torso
TP = [V((0.00, 0, 0.56)), V((0.00, 0, 0.70)), V((-0.02, 0, 0.95)), V((-0.04, 0, 1.30)), V((-0.08, 0, 1.65)), V((-0.12, 0, 1.95)),
      V((-0.14, 0, 2.14)), V((-0.12, 0, 2.27))]
TR = [(0.30, 0.26), (0.60, 0.48), (0.76, 0.58), (0.82, 0.60), (0.90, 0.58), (0.92, 0.54), (0.72, 0.44), (0.32, 0.24)]
TFINE, RFINE = cr(TP, 101), cr(TR, 101)

def tw(t, co):
    c = ss(1.0, 1.5, co.z)
    return [('pelvis', 1 - c), ('chest', c)]

def tsurf(t, th, out=0.0):
    """Point and normal on the torso tube: t along it (0 crotch, 1 hump), th = angle from the left (+Y) toward the front."""
    i = max(1, min(99, int(round(t * 100))))
    tg = (TFINE[i + 1] - TFINE[i - 1]).normalized()
    return ring_pt(TFINE[i], tg, X, RFINE[i], th, 2.2, out)

def tline(t0, a0, t1, a1, k, out=0.0):
    return [tsurf(t0 + (t1 - t0) * i / (k - 1), a0 + (a1 - a0) * i / (k - 1), out) for i in range(k)]

# the belly: an ellipsoid hung on the front of the torso, on its own bone so it can swing, swell and burst
BC = V((0.30, 0, 1.13))
BRX, BRY, BRZ, BRZL = 0.76, 0.88, 0.62, 0.60

def bdir(az, el):
    """Unit vector: az degrees from +X toward +Y, el degrees above the horizon."""
    a, e = radians(az), radians(el)
    return V((cos(a) * cos(e), sin(a) * cos(e), sin(e)))

def bpos(d, lift=0.0):
    return BC + V((d.x * (BRX + lift), d.y * (BRY + lift), d.z * ((BRZ if d.z >= 0 else BRZL) + lift)))

def bnorm(d):
    return V((d.x / BRX, d.y / BRY, d.z / (BRZ if d.z >= 0 else BRZL))).normalized()

def bline(az0, el0, az1, el1, k, lift=0.0, wob=0.0):
    out = []
    for i in range(k):
        u = i / (k - 1)
        d = bdir(az0 + (az1 - az0) * u + wob * sin(u * 9.0), el0 + (el1 - el0) * u)
        out.append((bpos(d, lift), bnorm(d)))
    return out

# pustules of the belly: (azimuth, elevation, radius, lobe bone index or None); the camera sees the -Y half best
PUSTULES = [(-14, -24, 0.175, 0), (-33, -9, 0.085, 1), (36, -30, 0.105, 2), (-70, -26, 0.085, 3), (72, -4, 0.075, 4),
            (6, -34, 0.065, None), (-30, -40, 0.06, None), (4, -8, 0.05, None), (-47, -27, 0.055, None), (50, -14, 0.05, None),
            (-8, 14, 0.045, None), (-56, 8, 0.06, None), (22, 22, 0.04, None), (58, -42, 0.05, None), (-20, 2, 0.035, None),
            (18, -14, 0.04, None), (-98, -10, 0.07, None), (104, -24, 0.06, None), (-2, -52, 0.05, None)]
NLOBE = 5

def pustule(b, p, nrm, r, bone_, ring_bone=None):
    """A glowing boil: a swollen sore ring of flesh and a shiny dome in it."""
    nrm = V(nrm).normalized()
    tg = nrm.orthogonal().normalized()
    lit = V((0.3, -0.4, 0.85)).normalized()
    b.blob(p - nrm * r * 0.25, tg * r * 1.5, r * 1.5, r * 0.55, ring_bone or bone_,
           lambda t, th, co: mix(SORE, RAW, 0.35 * ss(0.4, 1.0, abs(cos(th)))), up=nrm, n=12, k=7, mat=FLESHM)

    def col(t, th, co):
        h = (co - p).dot(nrm) / (r * 0.62)
        c = mix(PUS_D, PUS, ss(-0.1, 0.6, h))
        return mix(c, PUS_L, 0.8 * ss(0.5, 1.0, h) * ss(-0.3, 0.6, (co - p).normalized().dot(lit)))
    b.blob(p + nrm * r * 0.05, tg * r, r, r * 0.62, bone_, col, up=nrm, n=12, k=8, mat=PUSM, e=2.1)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 0.85), (-0.03, 0, 1.30), 'root')
    bone('chest', (-0.04, 0, 1.30), (-0.10, 0, 2.0), 'pelvis')
    bone('belly', (-0.22, 0, 1.16), (0.62, 0, 1.12), 'pelvis')

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.9, 0.2, sin(th)))            # the back is darker
        c = mix(c, PINK, 0.5 * ss(0.3, 0.0, t))
        return mix(c, FLESH_L, 0.3 * ss(0.75, 1.0, t))
    b.tube(TP, TR, tw, col, k=33, n=30, e=2.2, mat=FLESHM, capk=0.5, up=X)
    # fat rolls of the back and flanks
    for z, rx, ry in ((1.02, 0.60, 0.80), (1.36, 0.62, 0.86)):
        b.tube([(-0.10, 0, z - 0.14), (-0.12, 0, z), (-0.10, 0, z + 0.14)], [(ry * 0.9, rx * 0.9), (ry + 0.05, rx + 0.05), (ry * 0.9, rx * 0.9)],
               tw, flesh(0.5), k=7, n=28, e=2.2, mat=FLESHM, up=X, capk=0.2)
    # hunched upper back
    b.blob((-0.36, 0, 2.02), (0, 0.42, 0), 0.30, 0.26, 'chest', lambda t, th, co: mix(FLESH, FLESH_D, 0.3), up=Z, n=16, k=10, mat=FLESHM)
    for s in (1, -1):
        b.side = s
        # sagging breasts with small dark nipples
        b.blob((0.40, 0.40, 1.74), (0.04, 0.24, 0.02), 0.25, 0.20, 'chest', flesh(0.5), up=(0.3, 0, -1), n=16, k=10, mat=FLESHM)
        b.blob((0.60, 0.44, 1.64), (0.02, 0, 0), 0.03, 0.03, 'chest', PINK, n=6, k=4, mat=FLESHM)
        # small bone spurs along the hump
        for x, y, ln in ((-0.40, 0.14, 0.13), (-0.44, 0.42, 0.15), (-0.30, 0.30, 0.12)):
            spike(b, (x, y, 2.20 - 0.1 * y), (-0.5, 0.3 * y, 1), ln, 0.045, 'chest', mat=BONEM)
    b.side = 1
    # the belly
    def bcol(t, th, co):
        d = (co - BC).normalized()
        c = mix(mix(FLESH, PINK, 0.6), FLESH, ss(-0.9, -0.1, d.z))
        c = mix(c, FLESH_L, 0.45 * ss(0.2, 0.9, d.z) * ss(-0.2, 0.6, d.x))
        c = mix(c, SORE, 0.55 * ss(0.55, 0.95, d.dot(bdir(-12, -22))))            # inflamed round the big boil
        return mix(c, FLESH_D, 0.5 * ss(0.1, -0.7, d.x))
    k = 22
    els = [-88 + 176 * i / (k - 1) for i in range(k)]
    b.tube([(BC.x, 0, BC.z + (BRZ if e_ >= 0 else BRZL) * sin(radians(e_))) for e_ in els],
           [(BRY * cos(radians(e_)), BRX * cos(radians(e_))) for e_ in els], 'belly', bcol, up=X, n=40, mat=FLESHM, capk=0.3)
    b.blob(bpos(bdir(8, -44), -0.012), (0, 0.035, 0), 0.04, 0.03, 'belly', FLESH_D, up=bnorm(bdir(8, -44)), n=8, k=5, mat=DARKM)   # navel
    for i, (az, el, r, lobe) in enumerate(PUSTULES):
        d = bdir(az, el)
        p, nrm = bpos(d, -0.02), bnorm(d)
        bn = 'belly'
        if lobe is not None:
            bn = 'pust%d' % lobe
            bone(bn, p - nrm * r * 1.2, p + nrm * r * 0.6, 'belly')
        pustule(b, p, nrm, r, bn, 'belly')
    # dark red veins crawling out from the big boil and over the belly
    rng = random.Random(5)
    for az0, el0, az1, el1 in ((-14, -24, 30, 8), (-14, -24, -60, 10), (-14, -24, 14, -55), (-14, -24, -40, -55), (-14, -24, -4, 30),
                               (36, -30, 70, 10), (36, -30, 60, -55), (-33, -9, -75, 30), (10, 0, 40, 36), (-70, -26, -100, 16)):
        pn = bline(az0, el0, az1, el1, 12, 0.002, wob=rng.uniform(3, 7))
        b.tube([p for p, _ in pn], [0.017 - 0.010 * i / 11 for i in range(12)], 'belly', RAW, n=5, mat=FLESHM, up=pn[6][1], capk=1.0)
    # stitched seams: the long one down the belly, one across the chest from the right shoulder, one under the left breast
    seam(b, bline(-24, 58, -34, -62, 19, wob=2.5), 'belly', w=0.07)
    seam(b, bline(34, 50, 14, 20, 8), 'belly')
    seam(b, tline(0.80, radians(150), 0.66, radians(118), 9, 0.0), tw)
    seam(b, tline(0.60, radians(165), 0.42, radians(200), 9, 0.012), tw)
    seam(b, tline(0.83, radians(-60), 0.62, radians(-95), 10, 0.0), tw)       # down the back
    seam(b, tline(0.58, radians(-120), 0.40, radians(-75), 10, 0.06), tw)
    # three tusks tied to the top of the belly on the right, under the chest strap
    for az, el, ln in ((-38, 50, 0.34), (-24, 44, 0.40), (-52, 42, 0.30)):
        d = bdir(az, el)
        p, nrm = bpos(d, 0.03), bnorm(d)
        down = (bdir(az + 24, el - 28) - d).normalized()
        b.tube([p - down * 0.10 + nrm * 0.02, p + down * ln * 0.4 + nrm * 0.03, p + down * ln * 0.8 + nrm * 0.04, p + down * ln + nrm * 0.08],
               [0.04, 0.042, 0.028, 0.004], 'belly', lambda t, th, co: mix(BONE_D, TOOTH, ss(0.0, 0.6, t)), k=9, n=8, mat=BONEM, capk=1.5,
               up=nrm)
        b.tube([p - down * 0.06, p - down * 0.01], [(0.05, 0.052)] * 2, 'belly', LEATH, n=8, mat=LEATHER, up=nrm, capk=0.2)
    # red leather strap across the chest, from the left shoulder to the right flank, with an iron buckle
    C, n_ = V((-0.08, -0.12, 1.72)), V((0.0, -0.55, 0.83)).normalized()
    u, v = X, n_.cross(X).normalized()
    loop = [C + u * 0.66 * cos(a) + v * 0.93 * sin(a) for a in [2 * pi * i / 40 for i in range(41)]]
    b.tube(loop, [(0.02, 0.055)] * 41, 'chest', lambda t, th, co: mix(REDL, REDL_D, 0.3 + 0.5 * ss(0.3, -0.6, sin(th))), n=6, e=4,
           mat=LEATHER, up=n_, caps=(False, False))
    b.blob(loop[0] + X * 0.02, v * 0.075, 0.085, 0.03, 'chest', STEEL, up=X, n=8, k=5, e=4, mat=IRON)
    b.blob(loop[0] + X * 0.04, v * 0.035, 0.04, 0.02, 'chest', REDL_D, up=X, n=8, k=5, e=4, mat=LEATHER)

# ------------------------------------------------------------------ head
HS = 1.5
HD = V((0.97, 0, -0.24)).normalized()
HF = V((0.24, 0, 0.97)).normalized()
HC = V((0.50, 0, 2.20))
JAW_OPEN = radians(22)

def hp(along, up=0.0, side=0.0):
    return HC + (HD * along + HF * up + Y * side) * HS

JP = hp(-0.02, -0.17)
JD = HD * cos(JAW_OPEN) - HF * sin(JAW_OPEN)
JF = HF * cos(JAW_OPEN) + HD * sin(JAW_OPEN)

def build_head(b):
    b.side = 1
    S = HS
    bone('head', hp(-0.22, -0.08), hp(0.28), 'chest')
    bone('jaw', JP, JP + JD * 0.30 * S, 'head')
    # no neck to speak of: a thick fold of flesh between the shoulders
    b.tube([(-0.02, 0, 1.98), (0.18, 0, 2.02), hp(-0.10)], [(0.46, 0.30), (0.40, 0.32), (0.32, 0.30)], 'chest', flesh(0.6),
           k=7, n=18, mat=FLESHM)

    def col(t, th, co):
        c = mix(FLESH_D, FLESH_L, ss(-0.5, 0.3, sin(th)))
        return mix(c, BONEC, 0.35 * ss(0.4, 1.0, sin(th)))
    b.tube([hp(-0.215), hp(-0.13, 0.01), hp(-0.01, 0.015), hp(0.10, 0.0), hp(0.175, -0.03)],
           [(0.08 * S, 0.08 * S), (0.185 * S, 0.18 * S), (0.215 * S, 0.205 * S), (0.19 * S, 0.175 * S), (0.12 * S, 0.10 * S)],
           'head', col, up=HF, k=18, n=20, e=2.15, mat=FLESHM, capk=0.3)
    b.tube([hp(0.06, -0.10), hp(0.18, -0.095), hp(0.26, -0.095), hp(0.30, -0.10)],
           [(0.13 * S, 0.07 * S), (0.13 * S, 0.075 * S), (0.115 * S, 0.07 * S), (0.085 * S, 0.055 * S)], 'head',
           lambda t, th, co: mix(FLESH_L, FLESH_D, 0.2 + 0.5 * ss(0.3, -0.6, sin(th))), up=HF, k=9, n=14, e=2.3, mat=FLESHM)
    # helmet: an iron band over the crown, a brow hoop, cheek plates, all riveted
    arc = [hp(-0.20 + 0.40 * i / 10, 0.0) + HF * (0.215 * S * sin(pi * (0.08 + 0.80 * i / 10)) + 0.012) for i in range(11)]
    b.tube(arc, [(0.062 * S, 0.02)] * 11, 'head', iron, n=8, e=4, mat=IRON, up=HF, capk=0.3)
    hoop = hp(-0.03, 0.075)
    b.tube([hoop - HF * 0.04, hoop + HF * 0.04], [(0.205 * S + 0.012, 0.225 * S + 0.012)] * 2, 'head', iron, n=24, mat=IRON, up=HD,
           capk=0.05, e=2.15)
    for s in (1, -1):
        b.side = s
        # cheek plate hanging from the hoop down the side of the face, with rivets
        b.tube([hp(0.02, 0.07, 0.215), hp(0.06, -0.04, 0.205), hp(0.10, -0.14, 0.175), hp(0.12, -0.24, 0.13)],
               [(0.085 * S, 0.02), (0.095 * S, 0.02), (0.08 * S, 0.02), (0.035 * S, 0.015)], 'head', iron, k=9, n=8, e=4, mat=IRON,
               up=(0.1, 1, 0.1), capk=0.8)
        for al, up_ in ((0.03, 0.04), (0.07, -0.07), (0.10, -0.16)):
            b.blob(hp(al, up_, 0.225 - 0.2 * abs(up_ + 0.02)), Y * 0.012, 0.018, 0.018, 'head', STEEL_L, n=6, k=4, mat=IRON)
        b.blob(hp(0.19, -0.055, 0.135), HD * 0.08 * S, 0.04 * S, 0.04 * S, 'head', FLESH_L, n=8, k=6, mat=FLESHM)   # cheekbone
        b.blob(hp(0.30, -0.06, 0.024), HF * 0.035 * S, 0.02 * S, 0.016 * S, 'head', MOUTH, up=HF, n=8, k=5, mat=DARKM)  # nose hole
        # deep eye socket and a glowing red eye
        n = (HD * 0.9 + HF * 0.2 + Y * 0.35).normalized()
        e = hp(0.185, 0.015, 0.095)
        b.blob(e, n.cross(HF).normalized() * 0.07 * S, 0.07 * S, 0.04 * S, 'head', L(0.14, 0.06, 0.06), up=n, n=12, k=8, mat=DARKM)
        b.blob(e + n * 0.024 * S, n.cross(HF).normalized() * 0.036 * S, 0.036 * S, 0.02 * S, 'head', L(1, 0.1, 0.05), up=n,
               n=10, k=6, mat=GLOWM)
        b.tube([hp(0.165, 0.075, 0.17), hp(0.215, 0.095, 0.07), hp(0.21, 0.085, 0.0)], [0.03 * S, 0.04 * S, 0.034 * S], 'head', iron,
               k=7, n=8, mat=IRON, up=HF)                                                                           # iron brow
        b.blob(JP + (Y * 0.115 + HD * 0.02) * S, HF * 0.08 * S, 0.04 * S, 0.05 * S, 'head', FLESH_D, up=HD, n=8, k=6, mat=FLESHM)
        for i, a in enumerate((9, 27, 45, 62, 80)):
            p = hp(0.19, -0.135) + (HD * 0.105 * cos(radians(a)) + Y * 0.10 * sin(radians(a))) * S
            ln = (0.06, 0.05, 0.10, 0.055, 0.045)[i] * S
            b.spine(p + HF * 0.02 * S, p - HF * ln + HD * 0.01, 0.019 * S if i == 2 else 0.016 * S, 'head', c0=TOOTH, c1=BONEC, mat=BONEM)
        for i, a in enumerate((12, 34, 55, 76)):
            p = JP + (JD * 0.19 + JF * 0.035 + JD * 0.09 * cos(radians(a)) + Y * 0.085 * sin(radians(a))) * S
            ln = (0.055, 0.10, 0.05, 0.045)[i] * S
            b.spine(p - JF * 0.01, p + JF * ln, 0.018 * S, 'jaw', c0=TOOTH, c1=BONEC, mat=BONEM)
    b.side = 1
    # nose guard, the stitched scar over the brow
    b.tube([hp(0.20, 0.10), hp(0.26, 0.02), hp(0.30, -0.05)], [(0.03 * S, 0.018), (0.028 * S, 0.016), (0.02 * S, 0.012)], 'head', iron,
           k=6, n=6, e=4, mat=IRON, up=HD, capk=0.6)
    seam(b, [(hp(0.02 + 0.022 * i, 0.0, -0.10 + 0.004 * i) + HF * 0.185 * S, HF) for i in range(7)], 'head', w=0.04)
    # dark mouth; the lower jaw is an iron guard with fangs
    b.blob(hp(0.14, -0.125), HD * 0.15 * S, 0.10 * S, 0.04 * S, 'head', MOUTH, up=HF, n=10, k=7, mat=DARKM)
    b.tube([JP - JD * 0.03 * S, JP + JD * 0.10 * S, JP + JD * 0.24 * S, JP + JD * 0.31 * S],
           [(0.135 * S, 0.05 * S), (0.135 * S, 0.055 * S), (0.115 * S, 0.05 * S), (0.07 * S, 0.035 * S)], 'jaw',
           lambda t, th, co: mix(mix(STEEL_D, STEEL, ss(0.3, -0.5, sin(th))), MOUTH, ss(0.6, 0.95, sin(th))),
           up=JF, k=10, n=14, e=2.6, mat=lambda t, th: DARKM if sin(th) > 0.7 else IRON)
    spike(b, JP + (JD * 0.30 - JF * 0.03) * S, JD - JF * 0.6, 0.09, 0.035, 'jaw')

# ------------------------------------------------------------------ arms and weapons
SH, WR = V((-0.06, 0.96, 1.97)), V((0.34, 1.32, 1.00))
ARM_L, ARM_POLE = (0.58, 0.58), V((-1, 0.5, 0.1))
HT = WR + V((0.08, 0, -0.24))
FIST = WR + V((0.05, 0, -0.15))
UK = [(0, (0.30, 0.31)), (0.4, (0.31, 0.34)), (0.85, (0.24, 0.26)), (1, (0.22, 0.22))]
FK = [(0, (0.23, 0.23)), (0.3, (0.27, 0.28)), (0.75, (0.22, 0.22)), (1, (0.18, 0.18))]

def lsurf(p0, p1, keys, up, t, th, out=0.0):
    return ring_pt(p0.lerp(p1, t), (p1 - p0).normalized(), up, keyed(keys, t), th, 2.0, out)

def wraps(b, p0, p1, keys, t0, t1, bone_, up, turns, c0=LEATH, c1=LEATH_D, out=0.016):
    ts = [t0 + (t1 - t0) * i / 12 for i in range(13)]
    b.tube([p0.lerp(p1, t) for t in ts], [keyed(keys, t) + V((out, out)) for t in ts], bone_,
           lambda t, th, co: mix(c0, c1, 0.5 + 0.5 * sin(t * turns * 2 * pi + th)), up=up, n=14, mat=LEATHER, capk=0.1,
           mod=lambda t, th: 1 + 0.04 * sin(t * turns * 2 * pi + th) ** 2)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    EL, _ = ik2(SH, WR, ARM_L[0], ARM_L[1], ARM_POLE)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HT, fa, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    ud, fd = (EL - SH).normalized(), (WR - EL).normalized()
    out = (Y - fd * Y.dot(fd)).normalized()
    # shoulder mass, upper arm, elbow, forearm
    b.blob(SH + V((0.0, -0.06, 0.02)), (0.0, 0.04, 0.30), 0.40, 0.40, ua, lambda t, th, co: mix(FLESH, FLESH_L, 0.5 * t), up=X,
           n=18, k=10, mat=FLESHM)
    b.seg(SH, EL, UK, 12, ua, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    b.blob(EL, ud * 0.14, 0.235, 0.235, fa, flesh(0.5, PINK), up=nrm, n=12, mat=FLESHM)
    b.seg(EL, WR, FK, 12, fa, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    seam(b, [lsurf(SH, EL, UK, nrm, 0.50 + 0.05 * sin(i * 0.9), radians(-40 + 24 * i)) for i in range(11)], ua)
    # iron bracer: a boxy sleeve, a raised face plate on the outside, red bands, spikes
    ts = [0.30 + 0.62 * i / 6 for i in range(7)]
    b.tube([EL.lerp(WR, t) for t in ts], [keyed(FK, t) + V((0.035, 0.035)) for t in ts], fa, iron, up=nrm, n=14, e=3.2, mat=IRON, capk=0.1)
    pc = EL.lerp(WR, 0.60) + out * 0.27
    b.tube([pc - fd * 0.20, pc - fd * 0.06, pc + fd * 0.10, pc + fd * 0.19], [(0.10, 0.03), (0.16, 0.035), (0.15, 0.035), (0.07, 0.03)],
           fa, lambda t, th, co: mix(mix(RUST, LEATH, 0.5), STEEL, ss(0.6, 0.95, abs(cos(th)))), up=out, n=10, e=3.5, mat=IRON, capk=0.5)
    b.blob(pc + out * 0.03, fd * 0.05, 0.022, 0.012, fa, L(1, 0.1, 0.05), up=out, n=6, k=4, mat=GLOWM)
    for t in (0.34, 0.88):
        wraps(b, EL, WR, FK, t - 0.035, t + 0.035, fa, nrm, 1, REDL, REDL_D, out=0.05)
    for t, ang in ((0.42, 60), (0.42, 120), (0.80, 60), (0.80, 120)):
        p, n_ = lsurf(EL, WR, FK, nrm, t, radians(ang), 0.03)
        spike(b, p, n_, 0.10, 0.035, fa)
    wraps(b, EL, WR, FK, 0.93, 1.06, fa, nrm, 2)
    # gloved fist
    hand = lambda t, th, co: mix(LEATH, LEATH_D, 0.4 + 0.4 * ss(0.3, -0.6, sin(th)))
    b.blob(FIST, (0.03, 0, -0.10), 0.17, 0.19, ha, hand, up=X, n=12, k=8, mat=LEATHER, e=2.4)
    for i in range(4):
        x = FIST.x - 0.10 + 0.075 * i
        b.tube([(x, FIST.y + 0.10, FIST.z + 0.06), (x, FIST.y + 0.18, FIST.z - 0.02), (x, FIST.y + 0.12, FIST.z - 0.13), (x, FIST.y - 0.02, FIST.z - 0.15)],
               [0.055, 0.058, 0.052, 0.045], ha, lambda t, th, co: mix(PINK, FLESH_D, 0.5 * t), k=8, n=7, mat=FLESHM)
    b.tube([FIST + V((0.10, 0.02, 0.06)), FIST + V((0.19, 0.06, -0.02)), FIST + V((0.17, 0.10, -0.12))], [0.06, 0.058, 0.045], ha,
           flesh(0.4, PINK), k=6, n=7, mat=FLESHM)

def build_right_shoulder(b):
    """Bare right shoulder: bone spikes and glowing boils."""
    b.side = -1
    C = SH + V((0.0, -0.06, 0.02))
    ua = 'uarm.R'
    for d, ln, r in (((-0.2, 0.55, 0.8), 0.28, 0.075), ((0.25, 0.8, 0.45), 0.20, 0.06), ((-0.5, 0.75, 0.3), 0.24, 0.07),
                     ((0.5, 0.6, 0.1), 0.16, 0.05), ((0.1, 0.95, -0.25), 0.15, 0.05)):
        d = V(d).normalized()
        horn(b, C + V((d.x * 0.38, d.y * 0.38, d.z * 0.30)), d, Z, ln, r, ua)
    for d, r in (((0.55, 0.45, 0.70), 0.075), ((0.80, 0.55, 0.2), 0.05), ((0.2, 0.2, 0.96), 0.055), ((0.72, 0.15, 0.6), 0.04),
                 ((0.45, 0.85, -0.1), 0.045), ((0.85, 0.2, -0.2), 0.04)):
        d = V(d).normalized()
        pustule(b, C + V((d.x * 0.385, d.y * 0.385, d.z * 0.31)), d, r, ua)
    # a seam round the upper arm
    b.side = 1

def build_pauldron(b):
    """Left shoulder: a layered, spiked iron pauldron with horns, strapped over a ragged collar."""
    b.side = 1
    C = SH + V((0.0, -0.06, 0.02))
    N = V((0.0, 0.62, 0.78)).normalized()
    t1 = X
    t2 = N.cross(t1).normalized()        # points down the outside of the arm
    plate = lambda t, th, co: mix(mix(STEEL_D, STEEL, 0.15 + 0.6 * abs(cos(th)) ** 3), RUST, 0.55 * ss(-0.2, 0.9, sin(co.x * 23 + co.z * 17) * sin(co.y * 19 + t * 7)))
    b.blob(C + N * 0.20, t1 * 0.50, 0.48, 0.34, 'chest', plate, up=N, n=18, k=10, e=3.2, mat=IRONL)
    b.blob(C + N * 0.33 - t2 * 0.02, t1 * 0.36, 0.32, 0.27, 'chest', lambda t, th, co: mix(mix(STEEL_D, STEEL, 0.7), RUST, 0.4 * ss(0.0, 0.9, sin(co.x * 29) * sin(co.y * 31 + co.z * 13))), up=N,
           n=16, k=8, e=2.6, mat=IRONL)
    b.tube([C + N * 0.22 + t1 * 0.50 * cos(a_) + t2 * -0.48 * sin(a_) for a_ in [radians(-40 + 260 * i / 16) for i in range(17)]],
           [(0.035, 0.05)] * 17, 'chest', lambda t, th, co: mix(STEEL, STEEL_L, 0.4), n=6, e=3, mat=IRONL, up=N, capk=0.5)      # rolled rim
    # lower lame down the upper arm
    N2 = V((0.0, 0.95, 0.30)).normalized()
    b.blob(C + N2 * 0.36 - Z * 0.16, t1 * 0.38, 0.30, 0.10, 'uarm.L', plate, up=N2, n=14, k=8, e=3.2, mat=IRONL)
    for dx in (-0.22, 0.0, 0.22):
        spike(b, C + N2 * 0.44 - Z * 0.18 + t1 * dx, N2 + V((0, 0, -0.1)), 0.13, 0.045, 'uarm.L', mat=IRONL)
    # horns: two tall ones behind, one in front
    horn(b, C + N * 0.50 + t1 * -0.26, (-0.15, 0.35, 1), (0, -1, 0.3), 0.42, 0.10, 'chest', mat=BONEL)
    horn(b, C + N * 0.50 + t1 * 0.20, (0.25, 0.45, 1), (0, -1, 0.3), 0.36, 0.08, 'chest', mat=BONEL)
    horn(b, C + N * 0.42 + t1 * 0.02 - t2 * 0.30, (0.0, 1, 0.45), (0, 0, 1), 0.34, 0.08, 'chest', mat=BONEL)
    for dx, dy in ((0.34, -0.10), (-0.36, -0.06), (0.28, 0.20), (-0.30, 0.22)):
        spike(b, C + N * 0.47 + t1 * dx - t2 * dy, N + t1 * dx * 1.5 - t2 * dy, 0.13, 0.045, 'chest', mat=IRONL)
    for dx, dy in ((0.10, -0.18), (-0.10, -0.22), (0.0, -0.10)):       # glowing red cracks
        b.blob(C + N * 0.60 + t1 * dx - t2 * (dy + 0.12), (t1 * 0.6 + t2 * 0.5) * 0.05, 0.014, 0.012, 'chest', L(1, 0.1, 0.05), up=N,
               n=6, k=4, mat=GLOWM)

CD = V((0.80, 0, -0.60)).normalized()          # the cleaver points forward and down from the right fist
CU = V((0.60, 0, 0.80)).normalized()

def build_cleaver(b):
    b.side = -1
    bone('cleaver', FIST - CD * 0.24, FIST + CD * 1.05, 'hand.R', -1)
    # wrapped handle through the fist, iron pommel with a few loose chain links
    b.tube([FIST - CD * 0.24, FIST + CD * 0.30], [0.052, 0.052], 'cleaver', lambda t, th, co: mix(LEATH_D, LEATH, sin(t * 40 + th) ** 2),
           n=8, mat=LEATHER, up=CU)
    b.blob(FIST - CD * 0.26, CD * 0.05, 0.07, 0.07, 'cleaver', iron, n=8, k=5, mat=IRON, up=CU, e=3)
    b.tube([FIST + CD * 0.27, FIST + CD * 0.34], [(0.06, 0.13), (0.06, 0.13)], 'cleaver', iron, n=10, mat=IRON, up=CU, e=4, capk=0.2)
    # heavy rusted blade: broad, with a notched belly and a row of spikes along the spine
    B0 = FIST + CD * 0.32
    ks = [(0.0, 0.13, 0.00), (0.10, 0.23, -0.07), (0.45, 0.25, -0.08), (0.85, 0.26, -0.08), (0.96, 0.24, -0.06), (1.0, 0.17, -0.01)]
    def bladecol(t, th, co):
        edge = ss(0.55, 0.95, -sin(th))
        c = mix(mix(STEEL_D, RUST, 0.5 + 0.4 * sin(t * 17) * sin(th * 3)), STEEL_L, edge * 0.8)
        return mix(c, RAW, 0.5 * ss(0.5, 0.9, t) * ss(0.2, -0.6, sin(th)) * (1 - edge))
    b.tube([B0 + CD * 0.74 * t + CU * off for t, h, off in ks], [(0.032 if t < 0.9 else 0.02, h) for t, h, off in ks], 'cleaver',
           bladecol, n=12, e=5, mat=IRON, up=CU, capk=0.15)
    for t in (0.18, 0.42, 0.66, 0.88):
        spike(b, B0 + CD * 0.74 * t + CU * 0.15, CU + CD * 0.1, 0.12, 0.04, 'cleaver')
    for t, y in ((0.30, 0.036), (0.62, 0.036)):
        b.blob(B0 + CD * 0.74 * t + Y * y, CD * 0.025, 0.028, 0.012, 'cleaver', STEEL_L, up=Y, n=6, k=4, mat=IRON)
    links(b, FIST - CD * 0.30, FIST - CD * 0.30 - Z * 0.34, 'cleaver')
    b.side = 1

HK0 = FIST + V((0.0, 0, -0.20))        # where the chain leaves the left fist
HK = [HK0, HK0 - Z * 0.14, HK0 - Z * 0.28, HK0 - Z * 0.66]

def build_hook(b):
    """The chained hook in the left hand: a handle ring, two chain bones and an anchor-like double hook with barbs."""
    b.side = 1
    b.tube([FIST + V((0, 0, 0.20)), FIST - V((0, 0, 0.20))], [0.05, 0.05], 'hand.L', lambda t, th, co: mix(LEATH_D, LEATH, sin(t * 30 + th) ** 2),
           n=8, mat=LEATHER)
    b.blob(FIST - V((0, 0, 0.21)), (0, 0, 0.04), 0.062, 0.062, 'hand.L', iron, n=8, k=5, mat=IRONL)
    bone('chain1', HK[0], HK[1], 'hand.L'); bone('chain2', HK[1], HK[2], 'chain1'); bone('hook', HK[2], HK[3], 'chain2')
    links(b, HK[0], HK[1], 'chain1', link=0.07, r=0.04, mat=IRONL)
    links(b, HK[1], HK[2], 'chain2', link=0.07, r=0.04, mat=IRONL)
    links(b, FIST + V((0, 0, 0.21)), FIST + V((-0.10, 0.03, 0.02)), 'hand.L', link=0.07, r=0.036, mat=IRONL)   # loose end of the chain
    top = HK[2]
    hookc = lambda t, th, co: mix(mix(STEEL_D, RUST, 0.55), STEEL_L, 0.5 * ss(0.7, 1.0, t))
    b.tube([top, top - Z * 0.10], [(0.05, 0.03), (0.06, 0.035)], 'hook', iron, n=8, e=3, mat=IRONL, up=X)
    b.tube([top - Z * 0.08, top - Z * 0.28], [(0.045, 0.035), (0.055, 0.04)], 'hook', iron, n=8, e=3, mat=IRONL, up=X, capk=0.3)
    base = top - Z * 0.27
    for sg in (1, -1):
        b.tube([base, base + V((sg * 0.12, 0, -0.07)), base + V((sg * 0.24, 0, -0.02)), base + V((sg * 0.28, 0, 0.10)), base + V((sg * 0.22, 0, 0.21))],
               [(0.04, 0.055), (0.04, 0.06), (0.036, 0.055), (0.03, 0.04), (0.004, 0.004)], 'hook', hookc, k=13, n=8, e=2.6, mat=IRONL,
               up=Y, capk=1.5)
        spike(b, base + V((sg * 0.24, 0, -0.04)), (sg * 0.8, 0, -0.6), 0.10, 0.035, 'hook', mat=IRONL)
        spike(b, base + V((sg * 0.11, 0, -0.09)), (sg * 0.2, 0, -1), 0.08, 0.03, 'hook', mat=IRONL)
    spike(b, base - Z * 0.02, (0, 0, -1), 0.10, 0.035, 'hook', mat=IRONL)

# ------------------------------------------------------------------ legs, belt and loincloth
UPZ = 0.34                         # everything above the legs is modelled this much lower and lifted in build()
HP, AN, TOE = V((-0.02, 0.46, 0.80 + UPZ)), V((0.02, 0.58, 0.23)), V((0.38, 0.66, 0.06))
LEG_L, LEG_POLE = (0.50, 0.46), V((1, 0.25, 0.0))
TK = [(0, (0.34, 0.37)), (0.5, (0.32, 0.34)), (1, (0.25, 0.26))]
SK = [(0, (0.24, 0.25)), (0.4, (0.25, 0.27)), (1, (0.21, 0.21))]

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    b.blob(HP + V((-0.04, -0.02, 0.02)), (0.02, 0, 0.10), 0.36, 0.38, th_, flesh(0.5), up=Y, n=16, k=10, mat=FLESHM)
    b.seg(HP, KN, TK, 10, th_, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    seam(b, [lsurf(HP, KN, TK, nrm, 0.45 + 0.06 * sin(i * 1.1), radians(-60 + 24 * i)) for i in range(9)], th_)
    b.blob(KN, (KN - HP).normalized() * 0.12, 0.25, 0.25, sh_, flesh(0.4, PINK), up=nrm, n=12, mat=FLESHM)
    # iron knee cap with a horn, leather-wrapped shin, iron-shod boot with a toe spike
    kd = V((0.92, 0.25, 0.15)).normalized()
    b.blob(KN + kd * 0.21, Z * 0.15, 0.17, 0.06, sh_, iron, up=kd, n=10, k=7, e=3.2, mat=IRON)
    horn(b, KN + kd * 0.25, kd + V((0, 0.2, 0.1)), Z, 0.20, 0.06, sh_)
    b.seg(KN, AN, SK, 8, sh_, lambda t, th, co: mix(LEATH, LEATH_D, 0.5 + 0.5 * sin(t * 26 + th)), up=nrm, n=14, mat=LEATHER)
    wraps(b, KN, AN, SK, 0.45, 0.60, sh_, nrm, 1, REDL, REDL_D, out=0.02)
    boot = lambda t, th, co: mix(mix(LEATH_D, STEEL_D, 0.5), STEEL, 0.6 * ss(0.3, 1.0, sin(th)))
    b.blob(AN + V((0.0, 0, -0.06)), (0.02, 0, -0.12), 0.25, 0.25, ft, boot, up=X, n=12, k=7, mat=IRON)
    d = (TOE - AN); d.z = 0; d.normalize()
    b.tube([AN + V((-0.14, 0, -0.14)), AN + d * 0.12 - Z * 0.12, AN + d * 0.30 - Z * 0.13, AN + d * 0.40 - Z * 0.14],
           [(0.22, 0.085), (0.25, 0.10), (0.24, 0.095), (0.16, 0.07)], ft, boot, k=9, n=14, e=2.8, mat=IRON, capk=0.5)
    b.blob(AN + d * 0.30 - Z * 0.07, d * 0.13, 0.20, 0.07, ft, iron, up=Z, n=10, k=7, e=3, mat=IRON)          # toe cap
    spike(b, AN + d * 0.40 - Z * 0.07, d + Z * 0.35, 0.13, 0.05, ft)
    for sg in (1, -1):
        spike(b, AN + d * 0.30 - Z * 0.04 + d.cross(Z) * sg * 0.14, d * 0.6 + d.cross(Z) * sg + Z * 0.5, 0.09, 0.035, ft)

def build_belt(b):
    b.side = 1
    red = lambda t, th, co: mix(REDL, REDL_D, 0.3 + 0.4 * ss(0.5, -0.5, sin(th)))
    b.tube([(-0.02, 0, 0.74), (-0.02, 0, 0.86)], [(0.75, 0.585), (0.78, 0.60)], 'pelvis', red, n=30, e=2.2, mat=LEATHER, up=X, capk=0.03)
    bone('cloth_f', (0.50, 0, 0.72), (0.54, 0, 0.20), 'pelvis')
    bone('cloth_b', (-0.60, 0, 0.78), (-0.72, 0, 0.22), 'pelvis')
    rag = lambda t, th, co: mix(mix(CLOTH, CLOTH_L, 0.25 * ss(0.3, 1.0, sin(th * 2 + t * 5))), LEATH_D, 0.3 * t)
    # ragged strips hanging in front and behind (on their own bones), and short tatters all round the hips
    for y, ln, w in ((0.0, 0.68, 0.17), (0.22, 0.52, 0.13), (-0.22, 0.58, 0.13), (0.40, 0.40, 0.10), (-0.40, 0.36, 0.10)):
        x = 0.56 - 0.5 * y * y
        b.tube([(x - 0.04, y, 0.78), (x + 0.02, y, 0.78 - ln * 0.4), (x + 0.03, y * 1.05, 0.78 - ln * 0.8), (x + 0.03, y * 1.05, 0.78 - ln)],
               [(w, 0.02), (w, 0.02), (w * 0.8, 0.016), (w * 0.25, 0.01)], 'cloth_f', rag, k=9, n=8, e=3, mat=DARKM, up=X, capk=1.0)
    for y, ln, w in ((0.0, 0.62, 0.18), (0.26, 0.48, 0.14), (-0.26, 0.54, 0.14)):
        x = -0.62 + 0.4 * y * y
        b.tube([(x + 0.04, y, 0.80), (x - 0.04, y, 0.80 - ln * 0.4), (x - 0.07, y * 1.05, 0.80 - ln * 0.8), (x - 0.08, y * 1.05, 0.80 - ln)],
               [(w, 0.02), (w, 0.02), (w * 0.8, 0.016), (w * 0.25, 0.01)], 'cloth_b', rag, k=9, n=8, e=3, mat=DARKM, up=X, capk=1.0)
    for i in range(14):
        a = radians(40 + i * 280 / 13)
        if abs(sin(a)) < 0.45:
            continue
        p, n_ = ring_pt(V((-0.02, 0, 0.76)), Z, X, (0.76, 0.59), a, 2.2, 0.01)
        ln = 0.20 + 0.10 * sin(i * 2.3) ** 2
        b.tube([p + Z * 0.04, p - Z * ln * 0.5 + n_ * 0.03, p - Z * ln + n_ * 0.02], [(0.11, 0.015), (0.10, 0.015), (0.02, 0.008)], 'pelvis',
               rag, k=6, n=6, mat=DARKM, up=n_, capk=1.0)
    # iron crotch plate with spikes hanging under the belly, a buckle ring at the right hip
    b.tube([(0.58, 0, 0.72), (0.61, 0, 0.56), (0.61, 0, 0.44)], [(0.17, 0.035), (0.15, 0.035), (0.05, 0.03)], 'cloth_f', iron, k=7, n=10, e=3.4,
           mat=IRON, up=X, capk=0.6)
    for y in (-0.10, 0.10):
        spike(b, (0.63, y, 0.60), (1, y * 2, -0.2), 0.10, 0.035, 'cloth_f')
    p, n_ = ring_pt(V((-0.02, 0, 0.80)), Z, X, (0.78, 0.60), radians(205), 2.2, 0.02)
    b.blob(p, Z * 0.07, 0.07, 0.025, 'pelvis', STEEL, up=n_, n=8, k=5, e=4, mat=IRON)

def build(b):
    kit_vert = b.vert
    lift = V((0, 0, UPZ))

    def vert(co, color, bone_, t):
        if callable(bone_):
            w = bone_(t, co)
            return kit_vert(co + lift, color, lambda t_, c_: w, t)
        return kit_vert(co + lift, color, bone_, t)
    b.vert = vert
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
    build_right_shoulder(b)
    build_pauldron(b)
    build_cleaver(b)
    build_hook(b)
    build_belt(b)
    for n, (h, t, p) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (h + lift, t + lift, p)
    b.vert = kit_vert
    for s in (1, -1):
        build_leg(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES, BURST = 32, 24, 12
STRIDE, DUTY = 0.34, 0.62

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(LEG_POLE.x, LEG_POLE.y * s, LEG_POLE.z), ph=ph,
                 lift=0.10, s=s, droop=22) for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A heavy waddle: the whole body rocks over the planted foot and yaws with each short step; the belly swings
    and bounces behind the motion, the arms hang and sway, cleaver and chained hook lag."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    sway = sin(w - 0.38)                 # +1: over the left foot while the right one swings
    lag = lambda a: sin(w - 0.38 - a)
    fk = {
        'pelvis': (Rz(d(5.0) * sin(w + 0.3)) @ Rx(-d(5.0) * sway), (0, 0.075 * sway, -0.03 - 0.028 * cos(2 * w - 0.5))),
        'chest': (Rz(-d(3.0) * sin(w + 0.3)) @ Rx(-d(3.0) * lag(0.4)) @ Ry(d(1.5) * sin(2 * w - 0.9)),),
        'head': (Rx(d(5.0) * lag(0.6)) @ Rz(-d(3.0) * sin(w + 0.3)) @ Ry(d(2.5) * sin(2 * w - 1.6)),),
        'jaw': (Ry(d(4.0) + d(4.0) * sin(2 * w - 2.4)),),
        'belly': (Rx(d(7.0) * lag(1.1)) @ Rz(-d(4.0) * lag(1.0)) @ Ry(d(3.5) * sin(2 * w - 1.7)),
                  (0, -0.035 * lag(1.2), -0.03 * cos(2 * w - 1.6))),
        'cloth_f': (Ry(d(7.0) * sin(2 * w - 1.6) - d(3.0)) @ Rx(d(7.0) * lag(1.3)),),
        'cloth_b': (Ry(d(7.0) * sin(2 * w - 1.9) + d(5.0)) @ Rx(d(7.0) * lag(1.5)),),
    }
    scales = {'belly': 1 + 0.035 * sin(2 * w - 2.3)}
    for i in range(NLOBE):
        scales['pust%d' % i] = 1 + 0.06 * sin(2 * w - 2.8 - i * 1.7)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['uarm' + sfx] = (Ry(d(7.0) * sin(w + o + 0.3)) @ Rx(s * d(3.0) + d(4.0) * lag(0.9)),)
        fk['farm' + sfx] = (Ry(d(5.0) * sin(w + o - 0.3) - d(3.0)),)
    fk['cleaver'] = (Ry(d(3.0) * sin(2 * w - 1.2)),)
    fk['chain1'] = (Ry(-d(7.0) * sin(w + 0.3) + d(9.0) * sin(w - 0.9)) @ Rx(d(6.0) * lag(1.3)),)
    fk['chain2'] = (Ry(d(9.0) * sin(w - 1.5)) @ Rx(d(5.0) * lag(1.8)),)
    fk['hook'] = (Ry(d(10.0) * sin(w - 2.1)) @ Rx(d(5.0) * lag(2.2)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.05)), scales

def _c(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def swell(f):
    """Uniform size of the belly bones in the attack: trembling growth, the burst at BURST, a collapsed skin that
    fills again to the rest size by the last frame."""
    grow = _c([(4, 0.06, 's'), (9, 0.26, 's'), (BURST, 0.46, 'i'), (BURST + 1.5, -0.26, 'i'), (BURST + 5, -0.20, 's'), (BURST + 9, -0.05, 's')], f)
    grow += 0.025 * sin(f * 2.6) * ss(2, 8, f) * ss(BURST + 0.5, BURST - 0.5, f)
    out = {'belly': 1 + grow}
    for i in range(NLOBE):
        pulse = 0.22 * ss(3, BURST, f) * ss(BURST + 1.0, BURST, f) * (0.6 + 0.4 * sin(f * 2.2 + i * 1.9))
        out['pust%d' % i] = 1 + pulse - 0.2 * ss(BURST, BURST + 1.5, f) * ss(ATTACK_FRAMES, BURST + 4, f)
    return out

def attack(f):
    """Plague Burst: the bloater plants its feet, throws its arms back and its head up (frames 0-8) while the belly
    swells and trembles; the belly bursts at frame 12; the emptied body folds forward, the arms drop, and everything
    is back in the rest pose at 24."""
    d = radians
    c = lambda keys, lag=0.0: _c(keys, f, lag)
    lean = c([(8, -9, 's'), (BURST, -13, 's'), (BURST + 2.5, 9, 'i'), (BURST + 6, 5, 's')])
    tremble = sin(f * 2.6) * ss(3, 9, f) * ss(BURST + 1, BURST, f)
    back = c([(7, 62, 's'), (BURST, 74, 's'), (BURST + 3, -12, 'i'), (BURST + 7, 4, 's')])       # arms swing back
    out = c([(7, 32, 's'), (BURST, 42, 's'), (BURST + 3, 6, 'i'), (BURST + 7, 0, 's')])          # and away from the belly
    fk = {
        'pelvis': (Ry(d(0.3 * lean)), (c([(8, -0.05, 's'), (BURST, -0.07, 's'), (BURST + 2.5, 0.04, 'i'), (BURST + 6, 0.02, 's')]), 0,
                                      c([(6, -0.05, 's'), (BURST, -0.02, 's'), (BURST + 2.5, -0.07, 'i'), (BURST + 7, -0.02, 's')]))),
        'chest': (Ry(d(0.7 * lean)) @ Rz(d(1.2 * tremble)),),
        'head': (Ry(d(c([(7, -18, 's'), (BURST, -26, 's'), (BURST + 3, 12, 'i'), (BURST + 7, 2, 's')]))),),
        'jaw': (Ry(d(c([(6, 14, 's'), (BURST, 26, 's'), (BURST + 3, 4, 'i'), (BURST + 7, 0, 's')]))),),
        'belly': (Ry(d(c([(8, -4, 's'), (BURST, -7, 's'), (BURST + 2.5, 10, 'o'), (BURST + 7, -3, 's')]))) @ Rz(d(1.5 * tremble)),),
        'cloth_f': (Ry(d(c([(8, -8, 's'), (BURST, -22, 'i'), (BURST + 3, 14, 's'), (BURST + 7, -5, 's')]))),),
        'cloth_b': (Ry(d(c([(8, 6, 's'), (BURST + 1, 22, 'i'), (BURST + 5, -8, 's')]))),),
        'cleaver': (Ry(d(c([(7, -25, 's'), (BURST, -32, 's'), (BURST + 3, 10, 'i'), (BURST + 7, 0, 's')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['uarm' + sfx] = (Ry(d(back)) @ Rx(s * d(out)),)
        fk['farm' + sfx] = (Ry(d(c([(7, 14, 's'), (BURST, 20, 's'), (BURST + 3, -14, 'i'), (BURST + 7, 0, 's')]))),)
    # the chain keeps hanging while the arm goes back, then whips forward after the burst
    hang = -0.8 * back - 0.5 * c([(7, 14, 's'), (BURST, 20, 's'), (BURST + 3, -14, 'i'), (BURST + 7, 0, 's')])
    fk['chain1'] = (Ry(d(hang) + d(c([(5, 14, 's'), (9, -6, 's'), (BURST + 3, -22, 'i'), (BURST + 7, 8, 's')]))) @ Rx(-d(0.8 * out)),)
    fk['chain2'] = (Ry(d(c([(6, 16, 's'), (10, -8, 's'), (BURST + 4, -24, 'i'), (BURST + 8, 9, 's')]))),)
    fk['hook'] = (Ry(d(c([(7, 18, 's'), (11, -8, 's'), (BURST + 5, -22, 'i'), (BURST + 9, 8, 's')]))),)
    # the belly pushes forward more than sideways before it goes, and hangs slack after
    scales = {'belly': 1 + c([(9, 0.05, 's'), (BURST, 0.14, 'i'), (BURST + 1.5, -0.14, 'i'), (BURST + 5, -0.08, 's')])}
    return fk, planted, scales

# The kit's bone scales only stretch (volume-preserving); the belly has to grow, so the uniform factor from
# UNIFORM[clip](f) is keyed on top of the kit's stretch after each clip is baked (as in ../volatile_tick/unit.py).
UNIFORM = {'Attack': swell}
_kit_bake = Rig.bake

def bake_with_swell(self, name, nframes, pose, loop=False, travel=0.0):
    _kit_bake(self, name, nframes, pose, loop=loop, travel=travel)
    fn = UNIFORM.get(name)
    if not fn:
        return
    arm = self.arm
    arm.animation_data.action = CLIPS[name]['action']
    for f in range(nframes + 1):
        stretch = pose(f)[2]
        for n, u in fn(f).items():
            k = stretch.get(n, 1.0)
            pb = arm.pose.bones[n]
            pb.scale = (u / sqrt(k), u * k, u / sqrt(k))
            pb.keyframe_insert('scale', frame=f + 1)
    for pb in arm.pose.bones:
        pb.scale = (1, 1, 1)

Rig.bake = bake_with_swell

# ------------------------------------------------------------------ strike effect
FXC = V((0.42, 0, 1.22 + UPZ))           # middle of the swollen belly at the burst (the body leans back)
FX0 = BURST + 1                    # scene frame of the burst
FXCOL = (1.0, 0.035, 0.01)          # the red-orange of the pustules in the keyframe

def ray(d, ln, turn, wid=5.0):
    """One ray of the burst: a narrow wedge from the belly, swept through a few degrees while it shoots outward."""
    d = V(d).normalized()
    p = d.cross(V((0.31, 0.2, 0.93))).normalized()
    p = (p * cos(turn) + d.cross(p) * sin(turn)).normalized()

    def seg(frame):
        u = (frame - (FX0 - 0.5)) / 3.0
        a = radians(wid) * (2 * u - 1)
        r = 0.85 + ln * (1 - (1 - max(0.0, min(u, 1.0))) ** 2.2)
        dr = d * cos(a) + p * sin(a)
        return FXC + dr * r * 0.30, FXC + dr * r
    return seg

def trails():
    rng = random.Random(11)
    out = []
    dirs = [bdir(az + rng.uniform(-10, 10), el) for el, azs in ((-14, range(-80, 81, 40)), (6, range(0, 360, 36)), (32, range(18, 360, 45)),
                                                                (58, range(0, 360, 72)), (82, range(40, 360, 180)))
            for az in azs]
    for i, dr in enumerate(dirs):
        out.append(dict(seg=ray(dr, rng.uniform(1.0, 1.6), rng.uniform(0, pi)), window=(FX0 - 0.5, FX0 + 2.5), reach=1.0,
                        fade=rng.uniform(3.5, 5.5), sparks=0.05, spark_size=rng.uniform(1.5, 2.6)))
    for i in range(5):   # the flash itself: short, wide fans close to the belly
        out.append(dict(seg=ray(bdir(72 * i + 20, 30), 0.45, 0.6 * i, wid=30.0), window=(FX0 - 0.5, FX0 + 2.5), reach=1.0, fade=3.0, sparks=0))
    return out

def red_bloom(path):
    """The kit's bloom, limited to the saturated red-orange of the burst, the eyes and the pustules: the stock one
    also blooms the pale flesh and the bone and washes them out."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] < a[:, :, 0:1] * 0.62) * (a[:, :, 2:3] < a[:, :, 0:1] * 0.50)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

UNIT = dict(
    slug='blighted_bloater',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blighted_bloater_idle.png',
    describe='one squat hugely fat stitched undead brute with pale grey-pink skin, a huge round belly covered in glowing red pustules, a small skull-like head in an iron helmet sunk between spiked shoulders, iron bracers, a spiked cleaver in one hand and a chained hook in the other',
    paint_style='pale grey-pink dead flesh crossed with dark iron staple stitches and red veins, glowing red-orange pustules on belly and shoulder, ivory bone spikes, rusty dark iron armour with dark red leather straps, ragged dark loincloth.',
    materials=MATS,
    build=build,
    limb_bones=('uarm', 'farm', 'hand', 'cleaver', 'chain', 'hook'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXCOL, trails=trails()),
)
run(UNIT, __file__)
