"""Abomination Behemoth (nocturne_coven): a hulking knuckle-walking mound of stitched flesh with tusks, an exposed
spine, spiked iron plates and a spiked mace strapped to each forearm.
Run: ../kit/unit.sh abomination_behemoth stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
MATS = [
    dict(name='Flesh', rough=0.6, coat=0.12),
    dict(name='Bone', tex='horn', normal=1.0, rough=0.35, coat=0.4, tile=0.35),
    dict(name='Iron', rough=0.42, coat=0.15, metallic=0.8),
    dict(name='Leather', rough=0.65, coat=0.1),
    dict(name='Glow', color=L(1.0, 0.08, 0.05), emit=5.0, rough=0.3),
    dict(name='Dark', rough=0.8, coat=0.0),
] + EARTH_MATS
FLESHM, BONEM, IRON, LEATHER, GLOWM, DARKM = range(6)
EARTH = (6, 7, 8)

FLESH = L(0.83, 0.68, 0.62); FLESH_D = L(0.56, 0.38, 0.38); FLESH_L = L(0.93, 0.84, 0.74)
PINK = L(0.64, 0.42, 0.42); RAW = L(0.55, 0.16, 0.16); SCAR = L(0.50, 0.20, 0.20)
BONEC = L(0.90, 0.82, 0.58); BONE_D = L(0.62, 0.50, 0.30); TOOTH = L(0.93, 0.88, 0.62)
STEEL = L(0.36, 0.36, 0.40); STEEL_D = L(0.13, 0.13, 0.16); STEEL_L = L(0.60, 0.60, 0.64)
REDL = L(0.50, 0.13, 0.12); REDL_D = L(0.30, 0.07, 0.07)
LEATH = L(0.40, 0.26, 0.16); LEATH_D = L(0.24, 0.15, 0.09); THREAD = L(0.62, 0.48, 0.30)
MOUTH = L(0.22, 0.04, 0.05)
Y = V((0, 1, 0)); X = V((1, 0, 0))

def flesh(dark=0.55, tint=None):
    """Pale flesh, darker and pinker on the underside of the part."""
    base = FLESH if tint is None else tint
    return lambda t, th, co: mix(mix(base, FLESH_D, dark * ss(0.3, -0.8, sin(th))), FLESH_L, 0.35 * ss(0.6, 1.0, sin(th)))

def iron(t, th, co):
    return mix(STEEL_D, STEEL, 0.25 + 0.75 * abs(cos(th)) ** 2)

def spike(b, base, d, ln, r, bone_, mat=IRON):
    """A straight cone; iron by default, bone with mat=BONEM."""
    base, d = V(base), V(d).normalized()
    c0, c1 = (STEEL_D, STEEL_L) if mat == IRON else (BONE_D, BONEC)
    b.tube([base - d * r * 0.4, base + d * ln * 0.35, base + d * ln], [r, r * 0.62, r * 0.06], bone_,
           lambda t, th, co: mix(c0, c1, t), n=7, capk=1.2, mat=mat, up=d.orthogonal())

def ring_pt(c, tg, up, r, th, e=2.0, out=0.0):
    """Point and outward normal on a tube ring (the same construction as Builder.tube)."""
    nrm = (up - tg * up.dot(tg)).normalized()
    side = tg.cross(nrm)
    cs, sn = cos(th), sin(th)
    x = copysign(abs(cs) ** (2 / e), cs) * r[0]
    y = copysign(abs(sn) ** (2 / e), sn) * r[1]
    n = (side * (x / r[0] ** 2) + nrm * (y / r[1] ** 2)).normalized()
    return c + side * x + nrm * y + n * out, n

def seam(b, pn, bone_, every=2, w=0.055):
    """A stitched scar along [(point, normal), ...]: a raw raised line with thread staples across it."""
    pts = [p + n * 0.004 for p, n in pn]
    b.tube(pts, [(0.02, 0.012)] * len(pts), bone_, SCAR, n=6, up=pn[len(pn) // 2][1], mat=FLESHM, capk=1.0)
    for i in range(1, len(pn) - 1, every):
        p, n = pn[i]
        tg = (pn[i + 1][0] - pn[i - 1][0]).normalized()
        d = n.cross(tg).normalized()
        b.tube([p - d * w - n * 0.008, p - d * w * 0.5 + n * 0.022, p + d * w * 0.5 + n * 0.022, p + d * w - n * 0.008],
               [0.011] * 4, bone_, THREAD, n=5, mat=LEATHER, capk=0.5, up=n)

# ------------------------------------------------------------------ torso
TP = [V((-1.36, 0, 1.24)), V((-1.22, 0, 1.27)), V((-1.00, 0, 1.32)), V((-0.55, 0, 1.40)), V((-0.05, 0, 1.46)), V((0.35, 0, 1.50)),
      V((0.68, 0, 1.52)), V((0.92, 0, 1.52))]
TR = [(0.14, 0.13), (0.38, 0.34), (0.54, 0.46), (0.63, 0.54), (0.64, 0.56), (0.68, 0.56), (0.60, 0.48), (0.40, 0.36)]
TE = 2.3
TFINE, RFINE = cr(TP, 101), cr(TR, 101)

def tw(t, co):
    a, c = ss(-0.80, -0.40, co.x), ss(-0.15, 0.25, co.x)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def tsurf(t, a, out=0.0):
    """Point and normal on the torso at path parameter t; a is the angle from the top of the back toward +Y."""
    i = max(1, min(99, int(round(t * 100))))
    tg = (TFINE[i + 1] - TFINE[i - 1]).normalized()
    return ring_pt(TFINE[i], tg, Z, RFINE[i], pi / 2 + a, TE, out)

def tline(t0, a0, t1, a1, k, out=0.0):
    return [tsurf(t0 + (t1 - t0) * i / (k - 1), a0 + (a1 - a0) * i / (k - 1), out) for i in range(k)]

def band(b, t, half, color, mat, out=0.02):
    """A strap around the torso at path parameter t."""
    ts = [t - half, t, t + half]
    idx = [max(1, min(99, int(round(x * 100)))) for x in ts]
    b.tube([TFINE[i] for i in idx], [RFINE[i] + V((out, out)) for i in idx], tw, color, n=28, e=TE, mat=mat, capk=0.05)

def chain(b, pn, link=0.11):
    """Iron links along [(point, normal), ...], alternately flat and on edge."""
    arc = [0.0]
    for (p0, _), (p1, _) in zip(pn, pn[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    nl = int(arc[-1] / link)
    j = 0
    for i in range(nl):
        s = (i + 0.5) * arc[-1] / nl
        while arc[j + 1] < s:
            j += 1
        f = (s - arc[j]) / (arc[j + 1] - arc[j])
        p, n = pn[j][0].lerp(pn[j + 1][0], f), pn[j][1].lerp(pn[j + 1][1], f).normalized()
        tg = (pn[j + 1][0] - pn[j][0]).normalized()
        up = n if i % 2 else n.cross(tg).normalized()
        b.blob(p + n * 0.035, tg * link * 0.62, 0.05, 0.02, tw, lambda t, th, co: mix(STEEL_D, STEEL, abs(cos(th))),
               up=up, n=6, k=5, mat=IRON, e=2.6)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (-1.05, 0, 1.32), (-0.55, 0, 1.40), 'root')
    bone('spine', (-0.55, 0, 1.40), (0.05, 0, 1.46), 'pelvis')
    bone('chest', (0.05, 0, 1.46), (0.75, 0, 1.52), 'spine')

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.8, 0.1, sin(th)))
        c = mix(c, FLESH_L, 0.4 * ss(-0.5, -1.0, sin(th)) * ss(0.2, 0.6, t))          # pale belly
        c = mix(c, PINK, 0.5 * ss(0.25, 0.0, t))                                       # rump
        return mix(c, RAW, 0.75 * ss(0.90, 0.99, sin(th)) * ss(0.25, 0.40, t))         # torn open along the spine
    b.tube(TP, TR, tw, col, k=41, n=28, e=TE, mat=FLESHM, capk=0.5)
    # sagging belly, chest slabs, the folds of the rump
    b.blob((-0.25, 0, 1.00), (0.50, 0, 0.03), 0.50, 0.20, tw, lambda t, th, co: mix(FLESH, FLESH_L, 0.5 * ss(0.3, -0.6, sin(th))),
           n=18, k=10, mat=FLESHM)
    for s in (1, -1):
        b.side = s
        b.blob((0.62, 0.26, 1.12), (0.20, 0.04, 0.03), 0.27, 0.15, 'chest', flesh(0.4), up=(0, 0.25, -1), n=12, k=8, mat=FLESHM)
        b.blob((0.25, 0.36, 1.96), (0.30, 0.02, 0.02), 0.26, 0.13, 'chest', flesh(0.3), up=(0, 0.45, 1), n=12, k=8, mat=FLESHM)
    b.side = 1
    # exposed vertebrae from the rump to the shoulders; three tall blades stand over the ribs
    n = 11
    hs = (0.05, 0.06, 0.08, 0.10, 0.10, 0.14, 0.22, 0.34, 0.40, 0.36, 0.22)
    for i in range(n):
        t = 0.06 + 0.60 * i / (n - 1)
        p, nr = tsurf(t, 0.0)
        tg = (tsurf(t + 0.02, 0.0)[0] - p).normalized()
        big = ss(0.25, 0.45, t)
        b.blob(p + nr * 0.015, tg * (0.055 + 0.025 * big), 0.075 + 0.055 * big, 0.05 + 0.035 * big, tw,
               lambda t_, th, co: mix(BONE_D, BONEC, ss(-0.3, 0.6, sin(th))), up=nr, n=10, k=6, mat=BONEM)
        d = (nr - tg * (0.3 + 0.25 * big)).normalized()
        base = p + nr * 0.04
        b.tube([base - d * 0.04, base + d * hs[i] * 0.45 - tg * 0.01, base + d * hs[i] - tg * 0.07 * big],
               [(0.03 + 0.02 * big, 0.05 + 0.055 * big), (0.025 + 0.012 * big, 0.04 + 0.05 * big), 0.008], tw,
               lambda t_, th, co: mix(BONE_D, BONEC, ss(0.0, 0.5, t_)), n=8, k=7, capk=1.5, mat=BONEM, up=tg, e=1.7)
    # bare ribs reaching down both flanks like fingers
    for s in (1, -1):
        b.side = s
        for j, t in enumerate((0.40, 0.48, 0.56, 0.64)):
            ln = (0.85, 1.0, 1.05, 0.9)[j]
            pn = tline(t, 0.12, t - 0.035, ln, 9, 0.035)
            b.tube([p for p, _ in pn], [0.062, 0.05, 0.058, 0.046, 0.054, 0.042, 0.05, 0.038, 0.012], tw,
                   lambda t_, th, co: mix(BONEC, BONE_D, 0.25 + 0.5 * sin(t_ * pi * 3) ** 2), n=8, mat=BONEM, capk=1.2,
                   up=pn[4][1])
        # small bone spurs breaking through flank and belly, bony scutes beside the tail end of the spine
        for t, a, ln in ((0.50, 1.75, 0.13), (0.62, 2.15, 0.12), (0.40, 2.4, 0.10), (0.74, 2.3, 0.10)):
            p, nr = tsurf(t, a)
            spike(b, p, nr + V((-0.3, 0, 0)), ln, 0.04, tw, mat=BONEM)
        for t, a in ((0.04, 0.5), (0.10, 0.42), (0.17, 0.36)):
            p, nr = tsurf(t, a)
            spike(b, p, nr + V((-0.4, 0, 0.2)), 0.10, 0.05, tw, mat=BONEM)
        # stitched seams: down the flank, across the shoulder blade, over the haunch
        seam(b, tline(0.36, 1.0, 0.56, 1.75, 14), tw)
        seam(b, tline(0.90, 0.30, 0.74, 1.0, 10), tw)
        seam(b, tline(0.10, 0.45, 0.24, 1.25, 9), tw)
    b.side = 1
    # red leather strap round the body, holding a spiked iron saddle plate over the hips
    red = lambda t, th, co: mix(REDL, REDL_D, 0.3 + 0.4 * ss(0.5, -0.5, sin(th)))
    band(b, 0.29, 0.022, red, LEATHER)
    band(b, 0.84, 0.02, red, LEATHER)
    pn = tline(0.29, -0.62, 0.29, 0.62, 9, 0.05)
    b.tube([p for p, _ in pn], [(0.20, 0.04)] + [(0.27, 0.05)] * 7 + [(0.20, 0.04)], tw, iron, n=12, e=4, mat=IRON, up=Z, capk=0.3)
    pn = tline(0.29, -0.42, 0.29, 0.42, 7, 0.085)
    b.tube([p for p, _ in pn], [(0.17, 0.035)] * 7, tw, lambda t, th, co: mix(STEEL, STEEL_D, 0.45), n=10, e=4, mat=IRON, up=Z, capk=0.3)
    for a in (-0.42, -0.14, 0.14, 0.42):
        for dt in (-0.045, 0.045):
            p, nr = tsurf(0.29 + dt, a, 0.08)
            spike(b, p, nr, 0.17, 0.06, tw)
    for s in (1, -1):
        b.side = s
        for a in (0.80, 1.60):     # buckles on the strap
            p, nr = tsurf(0.29, a, 0.03)
            b.blob(p, V((0.07, 0, 0)), 0.085, 0.022, tw, STEEL, up=nr, n=8, k=5, e=4, mat=IRON)
    b.side = 1
    # chains crossing over the upper back, from each shoulder plate to the far side of the collar
    for s in (1, -1):
        b.side = s
        chain(b, tline(0.70, -1.15, 0.93, 0.85, 22, 0.02))
    b.side = 1

# ------------------------------------------------------------------ head
HS = 1.5
HD = V((0.94, 0, -0.34)).normalized()
HF = V((0.34, 0, 0.94)).normalized()
HC = V((1.30, 0, 1.64))
JAW_OPEN = radians(34)

def hp(along, up=0.0, side=0.0):
    return HC + (HD * along + HF * up + Y * side) * HS

JP = hp(-0.02, -0.17)
JD = HD * cos(JAW_OPEN) - HF * sin(JAW_OPEN)
JF = HF * cos(JAW_OPEN) + HD * sin(JAW_OPEN)

def build_head(b):
    b.side = 1
    S = HS
    bone('neck', (0.80, 0, 1.56), hp(-0.20), 'chest')
    bone('head', hp(-0.20), hp(0.30), 'neck')
    bone('jaw', JP, JP + JD * 0.30 * S, 'head')
    # short bull neck and the spiked iron collar round it
    b.tube([(0.74, 0, 1.54), (0.95, 0, 1.58), hp(-0.10)], [(0.46, 0.42), (0.40, 0.38), (0.30, 0.28)], 'neck', flesh(0.6),
           k=7, n=18, mat=FLESHM)
    CC, ax = V((1.00, 0, 1.61)), (HD + V((0.0, 0, 0.25))).normalized()
    b.tube([CC - ax * 0.075, CC + ax * 0.075], [(0.46, 0.44)] * 2, 'neck', lambda t, th, co: mix(STEEL_D, STEEL, 0.3 + 0.5 * t),
           n=24, mat=IRON, capk=0.08, e=2.2, up=Z)
    for i in range(12):
        th = radians(-40 + 260 * i / 11)
        p, nr = ring_pt(CC, ax, Z, (0.46, 0.44), th, 2.2)
        spike(b, p, nr + ax * 0.15, 0.17, 0.05, 'neck')
        b.blob(p + nr * 0.005 - ax * 0.05 + nr.cross(ax) * 0.06, ax * 0.015, 0.018, 0.012, 'neck', STEEL_L, up=nr, n=6, k=4, mat=IRON)

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.5, 0.3, sin(th)))
        return mix(c, FLESH_L, 0.6 * ss(0.4, 1.0, sin(th)))
    # cranium, then the short upper jaw below and in front of it
    b.tube([hp(-0.215), hp(-0.13, 0.01), hp(-0.01, 0.015), hp(0.10, 0.0), hp(0.175, -0.03)],
           [(0.08 * S, 0.08 * S), (0.185 * S, 0.18 * S), (0.215 * S, 0.205 * S), (0.19 * S, 0.175 * S), (0.12 * S, 0.10 * S)],
           'head', col, up=HF, k=18, n=20, e=2.15, mat=FLESHM, capk=0.3)
    b.tube([hp(0.06, -0.10), hp(0.18, -0.095), hp(0.27, -0.095), hp(0.325, -0.10)],
           [(0.13 * S, 0.07 * S), (0.13 * S, 0.075 * S), (0.115 * S, 0.07 * S), (0.085 * S, 0.055 * S)], 'head',
           lambda t, th, co: mix(FLESH_L, FLESH_D, 0.2 + 0.5 * ss(0.3, -0.6, sin(th))), up=HF, k=9, n=14, e=2.3, mat=FLESHM)
    # brow ridge
    b.tube([hp(0.165, 0.075, -0.17), hp(0.215, 0.10, -0.06), hp(0.205, 0.085, 0), hp(0.215, 0.10, 0.06), hp(0.165, 0.075, 0.17)],
           [0.03 * S, 0.042 * S, 0.034 * S, 0.042 * S, 0.03 * S], 'head', FLESH, k=11, n=8, mat=FLESHM, up=HF)
    # stitched seam over the crown
    crown = [hp(-0.12 + 0.03 * i, 0.0, 0.03 + 0.012 * i) for i in range(8)]
    seam(b, [(V((p.x, p.y, p.z)) + HF * (0.205 * S * sqrt(max(0.05, 1 - (p.y / (0.215 * S)) ** 2))
                                         * (0.86 + 0.14 * sin(pi * i / 7))), HF) for i, p in enumerate(crown)], 'head', w=0.045)
    for s in (1, -1):
        b.side = s
        b.blob(hp(0.19, -0.055, 0.135), HD * 0.08 * S, 0.04 * S, 0.04 * S, 'head', FLESH_L, n=8, k=6, mat=FLESHM)   # cheekbone
        b.blob(hp(0.325, -0.06, 0.024), HF * 0.035 * S, 0.02 * S, 0.016 * S, 'head', MOUTH, up=HF, n=8, k=5, mat=DARKM)  # nose hole
        # eye socket and glowing eye
        n = (HD * 0.9 + HF * 0.25 + Y * 0.35).normalized()
        e = hp(0.185, 0.02, 0.095)
        b.blob(e, n.cross(HF).normalized() * 0.07 * S, 0.07 * S, 0.035 * S, 'head', L(0.14, 0.06, 0.06), up=n, n=12, k=8, mat=DARKM)
        b.blob(e + n * 0.022 * S, n.cross(HF).normalized() * 0.034 * S, 0.034 * S, 0.02 * S, 'head', L(1, 0.1, 0.05), up=n,
               n=10, k=6, mat=GLOWM)
        # pointed ear
        b.tube([hp(0.0, -0.02, 0.19), hp(-0.07, 0.02, 0.26), hp(-0.17, 0.07, 0.31)],
               [(0.035 * S, 0.015 * S), (0.055 * S, 0.014 * S), (0.004, 0.004)],
               'head', lambda t, th, co: mix(PINK, FLESH, t), up=(1, 0.6, 0), k=8, n=8, mat=FLESHM, capk=1.0)
        b.blob(JP + (Y * 0.115 + HD * 0.02) * S, HF * 0.08 * S, 0.04 * S, 0.05 * S, 'head', FLESH_D, up=HD, n=8, k=6, mat=FLESHM)
        # upper fangs on an arc under the muzzle
        for i, a in enumerate((9, 27, 45, 62, 80)):
            p = hp(0.205, -0.135) + (HD * 0.105 * cos(radians(a)) + Y * 0.10 * sin(radians(a))) * S
            ln = (0.07, 0.06, 0.11, 0.06, 0.05)[i] * S
            b.spine(p + HF * 0.02 * S, p - HF * ln + HD * 0.01, 0.019 * S if i == 2 else 0.016 * S, 'head', c0=TOOTH, c1=BONEC, mat=BONEM)
        for i, a in enumerate((12, 34, 55, 76)):
            p = JP + (JD * 0.20 + JF * 0.02 + JD * 0.09 * cos(radians(a)) + Y * 0.085 * sin(radians(a))) * S
            ln = (0.06, 0.095, 0.055, 0.05)[i] * S
            b.spine(p - JF * 0.01, p + JF * ln, 0.017 * S, 'jaw', c0=TOOTH, c1=BONEC, mat=BONEM)
        # the great tusk: out of the cheek beside the mouth, sweeping down, forward and up again
        B = hp(0.10, -0.15, 0.135)
        path = [B + V((-0.08, -0.03, 0.05)), B + V((0.05, 0.08, -0.17)), B + V((0.25, 0.16, -0.32)), B + V((0.50, 0.20, -0.33)),
                B + V((0.70, 0.17, -0.20)), B + V((0.80, 0.11, -0.02))]
        b.tube(path, [0.07, 0.08, 0.075, 0.062, 0.04, 0.008], 'head',
               lambda t, th, co: mix(mix(BONE_D, BONEC, ss(0.0, 0.25, t)), TOOTH, ss(0.5, 1.0, t)), k=22, n=10, mat=BONEM, capk=1.5)
        b.blob(B + V((-0.02, 0.01, -0.01)), V((0.03, 0.03, -0.07)), 0.095, 0.095, 'head', flesh(0.3, PINK), n=10, k=6, mat=FLESHM)
    b.side = 1
    # dark mouth: roof on the skull, floor and tongue on the jaw
    b.blob(hp(0.14, -0.125), HD * 0.15 * S, 0.10 * S, 0.04 * S, 'head', MOUTH, up=HF, n=10, k=7, mat=DARKM)
    b.tube([JP - JD * 0.03 * S, JP + JD * 0.10 * S, JP + JD * 0.24 * S, JP + JD * 0.31 * S],
           [(0.125 * S, 0.04 * S), (0.125 * S, 0.045 * S), (0.105 * S, 0.042 * S), (0.06 * S, 0.03 * S)], 'jaw',
           lambda t, th, co: mix(mix(FLESH_D, FLESH, ss(0.3, -0.5, sin(th))), MOUTH, ss(0.5, 0.9, sin(th))),
           up=JF, k=10, n=14, e=2.4, mat=FLESHM)
    b.blob(JP + (JD * 0.17 + JF * 0.04) * S, JD * 0.10 * S, 0.05 * S, 0.02 * S, 'jaw', L(0.55, 0.16, 0.18), up=JF, n=8, k=6, mat=DARKM)

# ------------------------------------------------------------------ limbs
SH, WR, HT = V((0.45, 0.74, 1.62)), V((0.62, 0.95, 0.30)), V((0.84, 0.95, 0.12))
ARM_L, ARM_POLE = (0.76, 0.72), V((-1, 0.3, 0.2))
HP, AN, TOE = V((-0.90, 0.48, 1.30)), V((-1.08, 0.56, 0.26)), V((-0.78, 0.59, 0.07))
LEG_L, LEG_POLE = (0.62, 0.56), V((1, 0.2, 0.1))
UK = [(0, (0.32, 0.33)), (0.4, (0.33, 0.37)), (0.85, (0.25, 0.27)), (1, (0.23, 0.23))]
FK = [(0, (0.24, 0.24)), (0.3, (0.32, 0.33)), (0.75, (0.27, 0.27)), (1, (0.22, 0.22))]
TK = [(0, (0.35, 0.40)), (0.5, (0.32, 0.36)), (1, (0.23, 0.24))]
SK = [(0, (0.22, 0.22)), (0.35, (0.23, 0.26)), (1, (0.19, 0.19))]

def lsurf(p0, p1, keys, up, t, th, out=0.0):
    return ring_pt(p0.lerp(p1, t), (p1 - p0).normalized(), up, keyed(keys, t), th, 2.0, out)

def wraps(b, p0, p1, keys, t0, t1, bone_, up, turns, c0=LEATH, c1=LEATH_D):
    ts = [t0 + (t1 - t0) * i / 16 for i in range(17)]
    b.tube([p0.lerp(p1, t) for t in ts], [keyed(keys, t) + V((0.016, 0.016)) for t in ts], bone_,
           lambda t, th, co: mix(c0, c1, 0.5 + 0.5 * sin(t * turns * 2 * pi + th)), up=up, n=16, mat=LEATHER, capk=0.1,
           mod=lambda t, th: 1 + 0.04 * sin(t * turns * 2 * pi + th) ** 2)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha, mc = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx, 'mace' + sfx
    EL, _ = ik2(SH, WR, ARM_L[0], ARM_L[1], ARM_POLE)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HT, fa, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    ud, fd = (EL - SH).normalized(), (WR - EL).normalized()
    # shoulder mass, upper arm, elbow, forearm
    b.blob(SH + V((-0.02, -0.04, 0.05)), (0.03, 0.04, 0.12), 0.40, 0.40, ua,
           lambda t, th, co: mix(FLESH, FLESH_L, 0.5 * t), up=X, n=16, k=10, mat=FLESHM)
    b.seg(SH, EL, UK, 12, ua, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    b.blob(SH.lerp(EL, 0.45) + V((0.10, 0.03, 0)), ud * 0.22, 0.20, 0.22, ua, flesh(0.3), up=nrm, n=12, k=8, mat=FLESHM)  # biceps
    b.blob(EL, ud * 0.16, 0.24, 0.24, fa, flesh(0.5, PINK), up=nrm, n=12, mat=FLESHM)
    b.seg(EL, WR, FK, 12, fa, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    seam(b, [lsurf(SH, EL, UK, nrm, 0.52 + 0.05 * sin(i * 0.9), radians(-30 + 22 * i)) for i in range(11)], ua)
    seam(b, [lsurf(EL, WR, FK, nrm, 0.10 + 0.035 * i, radians(200 - 9 * i)) for i in range(8)], fa)
    # leather wraps that hold the mace against the outside of the forearm
    wraps(b, EL, WR, FK, 0.36, 0.60, fa, nrm, 2)
    wraps(b, EL, WR, FK, 0.70, 0.97, fa, nrm, 2)
    o = (Y - fd * Y.dot(fd)).normalized()
    M0, M1 = EL + o * 0.42 - fd * 0.30, WR + o * 0.40 + fd * 0.06
    bone(mc, M0, M1, fa, s)
    md = (M1 - M0).normalized()
    b.tube([M0, M1 - md * 0.3], [0.05, 0.05], mc, lambda t, th, co: mix(LEATH_D, LEATH, sin(t * 60 + th) ** 2), n=8, mat=LEATHER)
    spike(b, M0 + md * 0.01, -md, 0.18, 0.075, mc)
    for t in (0.03, 0.34, 0.50):
        c = M0.lerp(M1, t)
        b.tube([c - md * 0.04, c + md * 0.04], [0.072, 0.072], mc, iron, n=8, mat=IRON, e=4, capk=0.2, up=o)
    H = M1 - md * 0.20
    b.blob(H, md * 0.23, 0.17, 0.17, mc, iron, up=o, n=12, k=8, e=5, mat=IRON)
    b.tube([H - md * 0.035, H + md * 0.035], [0.185, 0.185], mc, lambda t, th, co: mix(STEEL, STEEL_L, 0.3), n=12, mat=IRON, e=5,
           capk=0.1, up=o)
    p2 = md.cross(o).normalized()
    for d in (o, p2, -p2):
        for off in (-0.11, 0.11):
            spike(b, H + md * off + V(d).normalized() * 0.15, V(d) + md * off * 2, 0.18, 0.065, mc)
    spike(b, H + md * 0.19, md, 0.20, 0.075, mc)
    for t in (0.50, 0.85):   # iron clasps over the wraps
        p, nr = lsurf(EL, WR, FK, nrm, t, radians(90))
        b.blob(p + nr * 0.02, fd * 0.06, 0.07, 0.02, fa, STEEL, up=nr, n=8, k=5, e=4, mat=IRON)
    # the fist it walks on: knuckles down, fingers curled under, thumb inside
    hd_ = V((1, 0, 0))
    hand = flesh(0.5, PINK)
    b.blob(WR, fd * 0.10, 0.20, 0.20, ha, hand, up=nrm, n=12, mat=FLESHM)
    b.blob(WR + V((0.10, 0, -0.07)), (0.16, 0, -0.06), 0.29, 0.20, ha, hand, n=14, k=8, e=2.4, mat=FLESHM)
    for i in range(4):
        y = WR.y - 0.235 + 0.157 * i
        b.tube([(WR.x + 0.15, y, 0.27), (WR.x + 0.32, y, 0.19), (WR.x + 0.29, y, 0.06), (WR.x + 0.14, y, 0.05)],
               [0.085, 0.085, 0.078, 0.065], ha, lambda t, th, co: mix(PINK, FLESH_D, 0.6 * t), k=9, n=8, mat=FLESHM)
        b.blob((WR.x + 0.315, y, 0.195), (0, 0, 0.035), 0.055, 0.05, ha, FLESH, up=hd_, n=6, k=4, mat=FLESHM)
    b.tube([(WR.x + 0.02, WR.y - 0.25, 0.22), (WR.x + 0.16, WR.y - 0.30, 0.13), (WR.x + 0.26, WR.y - 0.26, 0.06)],
           [0.08, 0.075, 0.055], ha, hand, k=7, n=8, mat=FLESHM)
    # spiked iron shoulder plate on a red strap; the left one carries two bone horns and glowing runes
    N = V((0.08, 0.72, 0.69)).normalized()
    C = SH + V((-0.02, -0.04, 0.05)) + N * 0.40
    t1 = V((1, 0, -0.1)).normalized()
    t2 = N.cross(t1).normalized()
    b.blob(C, t1 * 0.20, 0.24, 0.06, ua, iron, up=N, n=12, k=8, e=3.0, mat=IRON)
    b.blob(C + N * 0.05, t1 * 0.10, 0.11, 0.05, ua, lambda t, th, co: mix(STEEL, STEEL_L, 0.3), up=N, n=10, k=6, e=2.6, mat=IRON)
    spike(b, C + N * 0.08, N, 0.20, 0.07, ua)
    for sg in (1, -1):          # each wing: three flat pointed fingers fanning out
        b.blob(C + t1 * sg * 0.22 - N * 0.02, t1 * 0.24, 0.17, 0.035, ua, iron, up=N, n=10, k=7, e=2.6, mat=IRON)
        for ang, ln in ((-28, 0.64), (14, 0.46), (52, 0.34)):
            d = (t1 * sg * cos(radians(ang)) + t2 * sin(radians(ang))).normalized()
            w = N.cross(d)
            b.tube([C + d * 0.08, C + d * ln * 0.55 - N * 0.06, C + d * ln * 0.95 - N * 0.24], [(0.17, 0.035), (0.11, 0.03), (0.01, 0.01)], ua,
                   lambda t, th, co: mix(STEEL_D, STEEL, 0.2 + 0.8 * abs(cos(th)) ** 3), up=N, k=8, n=8, mat=IRON, capk=1.5, e=3)
    b.tube([C + t2 * 0.10, C + t2 * 0.34 - N * 0.03, C + t2 * 0.52 - N * 0.10], [(0.11, 0.035), (0.08, 0.03), (0.01, 0.01)], ua, iron,
           up=N, k=7, n=8, mat=IRON, capk=1.5, e=3)
    b.tube([C - t2 * 0.15 - N * 0.03, C - t2 * 0.38 - N * 0.10, C - t2 * 0.55 - N * 0.30], [(0.08, 0.018)] * 3, ua,
           mix(REDL, REDL_D, 0.3), up=N, k=7, n=8, mat=LEATHER)
    if s > 0:
        for dx in (0.16, -0.20):
            base = C + t1 * dx + t2 * 0.12
            d = (N * 0.9 + t2 * 0.5 + t1 * dx).normalized()
            b.tube([base - d * 0.05, base + d * 0.20 + N * 0.03, base + d * 0.36 + N * 0.14, base + d * 0.42 + N * 0.30],
                   [0.075, 0.065, 0.04, 0.006], ua, lambda t, th, co: mix(BONE_D, BONEC, ss(0, 0.4, t)), k=12, n=8, mat=BONEM, capk=1.5)
        for dx, dy in ((0.10, -0.05), (-0.06, -0.09), (-0.16, 0.0), (0.02, 0.07)):
            b.blob(C + t1 * dx + t2 * dy + N * 0.07, t1 * 0.035, 0.012, 0.012, ua, L(1, 0.1, 0.05), up=N, n=6, k=4, mat=GLOWM)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    b.blob(HP + V((-0.06, -0.03, 0.04)), (0.06, 0, 0.12), 0.38, 0.40, th_, flesh(0.5), up=Y, n=16, k=10, mat=FLESHM)   # haunch
    b.seg(HP, KN, TK, 12, th_, flesh(0.6), up=nrm, n=16, mat=FLESHM)
    b.blob(KN, (KN - HP).normalized() * 0.15, 0.24, 0.25, sh_, flesh(0.4, PINK), up=nrm, n=12, mat=FLESHM)
    b.seg(KN, AN, SK, 12, sh_, flesh(0.6, mix(FLESH, PINK, 0.4)), up=nrm, n=14, mat=FLESHM)
    seam(b, [lsurf(HP, KN, TK, nrm, 0.25 + 0.06 * i, radians(150 - 14 * i)) for i in range(10)], th_)
    # heavy flat foot with a wrinkled ankle and four blunt nails
    foot = flesh(0.5, PINK)
    b.blob(AN + V((0.0, 0, -0.07)), (0.02, 0, -0.10), 0.21, 0.21, ft, foot, up=X, n=12, k=7, mat=FLESHM)
    b.blob(AN + V((0.10, 0.01, -0.14)), (0.17, 0.01, -0.02), 0.22, 0.11, ft, foot, n=14, k=8, e=2.5, mat=FLESHM)
    for i in range(4):
        a = radians(-34 + 26 * i)
        d = V((cos(a), sin(a), 0))
        p = AN + V((0.14, 0.01, -0.19)) + d * 0.17
        b.blob(p + Z * 0.02, d * 0.07, 0.06, 0.055, ft, foot, n=8, k=5, mat=FLESHM)
        b.tube([p + d * 0.02 + Z * 0.05, p + d * 0.10 + Z * 0.035, p + d * 0.155 - Z * 0.03], [(0.045, 0.03), (0.04, 0.028), 0.008], ft,
               lambda t, th, co: mix(BONE_D, BONEC, t), k=6, n=7, mat=BONEM, capk=1.2)


def build(b):
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((0.12, 0, 0)), (1.50, 1.35), 0.60
CLODS = ['soil_clod1', 'soil_clod2', 'soil_clod3']   # named to sort after 'pelvis': the glTF export orders sibling bones by name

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
    """The heap of earth the abomination lies under and three clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'soil', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=7)
        clods(b, CLODS, MOUND_C, 1.25, 0.11, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 26
STRIDE, DUTY = 0.50, 0.64
PHASE = {('arm', 1): 0.0, ('leg', -1): 0.08, ('arm', -1): 0.5, ('leg', 1): 0.58}   # diagonal pairs together

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        names, pole, lift, droop = ((('uarm', 'farm', 'hand'), ARM_POLE, 0.20, 25) if kind == 'arm'
                                    else (('thigh', 'shin', 'foot'), LEG_POLE, 0.14, 35))
        out.append(dict(bones=tuple(n + sfx for n in names), pole=(pole.x, pole.y * s, pole.z), ph=ph, lift=lift, s=s,
                        droop=droop, kind=kind))
    return out

def walk(f):
    """A lumbering knuckle-walk: diagonal pairs step together, the body drops onto each planted fist, the shoulders
    roll, the hips sway the other way and the low head swings its tusks from side to side."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(3.5) * sin(w + 0.3)
    fk = {
        'pelvis': (Rz(-yaw) @ Rx(d(3.0) * sin(w + 0.9)), (0, 0.035 * sin(w + 0.6), -0.035 - 0.035 * cos(2 * w - 0.9))),
        'spine': (Rz(yaw) @ Ry(d(1.5) * sin(2 * w - 0.3)),),
        'chest': (Rz(yaw) @ Rx(-d(5.5) * sin(w + 0.6)) @ Ry(d(2.5) * sin(2 * w - 1.2)), (0, 0, -0.02 * cos(2 * w - 1.5))),
        'neck': (Rz(-0.6 * yaw) @ Ry(-d(2.0) * sin(2 * w - 1.8)),),
        'head': (Rz(-d(5.0) * sin(w - 0.5)) @ Rx(d(4.5) * sin(w + 0.2)) @ Ry(d(4.0) * sin(2 * w - 2.3)),),
        'jaw': (Ry(d(5.0) + d(5.0) * sin(2 * w - 2.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['mace' + sfx] = (Ry(d(2.5) * sin(2 * w - 1.0 + o)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def attack(f):
    """Butcher Cleave: the beast heaves its chest up off the ground, the left fist leaving the floor, and hauls the
    right arm high and back (frames 0-8); then it drops and whips the arm in a wide flat arc across its whole front,
    the mace sliding out past the fist (9-13), while the left fist slams down; it follows through over the left arm
    (13-16) and drops the fist back to the ground, returning to the rest pose at 26."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    yaw = c([(8, -24, 's'), (13, 30, 'i'), (16, 34, 'o')])
    fk = {
        'pelvis': (Rz(d(0.25 * yaw)) @ Ry(d(c([(8, -5, 's'), (13, 3, 'i'), (16, 2, 'o')]))),
                   (c([(8, -0.12, 's'), (13, 0.14, 'i'), (16, 0.12, 'o')]), c([(8, 0.05, 's'), (13, 0.08, 's')]),
                    c([(8, -0.03, 's'), (13, -0.08, 'i'), (16, -0.07, 'o')]))),
        'spine': (Rz(d(0.3 * yaw)) @ Ry(d(c([(8, -9, 's'), (13, 6, 'i'), (16, 4, 'o')]))),),
        'chest': (Rz(d(0.45 * yaw)) @ Rx(d(c([(8, 8, 's'), (13, -10, 'i'), (16, -8, 'o')])))
                  @ Ry(d(c([(8, -15, 's'), (13, 9, 'i'), (16, 7, 'o')]))),),
        'neck': (Rz(d(c([(8, -8, 's'), (13, 10, 'i'), (17, 6, 'o')]))) @ Ry(d(c([(8, 10, 's'), (13, -4, 'i')]))),),
        'head': (Rz(d(c([(8, -12, 's'), (13, 16, 'i'), (17, 8, 'o')]))) @ Ry(d(c([(8, 6, 's'), (13, -9, 'i'), (17, -6, 'o')]))),),
        'jaw': (Ry(d(c([(7, -14, 's'), (12, 20, 'i'), (18, 10, 's')]))),),
        'mace.R': (Ry(d(c([(8, 8, 's'), (12, -10, 'i'), (16, 0, 'o')]))),),
        'mace.L': (Ry(d(c([(8, -4, 's'), (12, 6, 'i'), (16, -3, 's')]))),),
    }
    # the right fist: high and back beside the shoulder, then round the front in a wide arc to the far left
    hx = c([(8, -0.42, 's'), (10, 0.70, 'i'), (11.5, 1.12, 's'), (13, 0.78, 's'), (16, 0.50, 'o'), (22, 0.05, 's')])
    hy = c([(8, -0.60, 's'), (10, -0.62, 's'), (11.5, 0.05, 's'), (13, 1.10, 's'), (16, 1.28, 'o'), (22, 0.10, 's')])
    hz = c([(8, 1.55, 's'), (10, 1.05, 'i'), (11.5, 0.80, 's'), (13, 0.42, 's'), (16, 0.30, 'o'), (22, 0.12, 's'), (25, 0.0, 'i')])
    lx = c([(8, -0.10, 's'), (12, 0.04, 'i'), (18, 0.0, 's')])
    lz = c([(8, 0.34, 's'), (12, 0.0, 'i')])

    def foot(lg):
        if lg['kind'] == 'arm' and lg['s'] < 0:
            return V((hx, hy, hz)), c([(8, -0.8, 's'), (13, -1.2, 's'), (21, 0.3, 's')])
        if lg['kind'] == 'arm':
            return V((lx, 0, lz)), c([(8, 0.5, 's'), (12, 0.0, 'i')])
        return V((0, 0, 0)), 0.0
    scales = {'mace.R': 1 + c([(8.5, 0.0, 's'), (11.5, 0.6, 'i'), (15, 0.0, 'o')]),     # the mace shoots out on the swing
              'farm.R': 1 + c([(9, 0.0, 's'), (11.5, 0.15, 'i'), (14, 0.0, 'o')])}
    return fk, foot, scales

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48
SFX = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Breathing loop from and to the rest pose, on planted fists and feet: the chest heaves, the low head swings
    its tusks from side to side, the jaw works and the maces sway on the forearms."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'pelvis': (Ry(d(0.5) * sin(w)), (0, 0, 0.010 * sin(w))),
          'spine': (Ry(d(0.6) * osc(w, 0.4)),),
          'chest': (Ry(d(-1.2) * sin(w)), (0, 0, 0.015 * sin(w))),
          'neck': (Rz(d(4.0) * sin(w)) @ Ry(d(1.5) * osc(w, 0.7)),),
          'head': (Rz(d(6.0) * sin(w)) @ Rx(d(3.0) * osc(w, 0.6)),),
          'jaw': (Ry(d(7.0) * (0.5 - 0.5 * cos(2 * w))),)}
    for s, sfx in SFX:
        fk['mace' + sfx] = (Ry(d(2.5) * osc(w, 0.5 if s > 0 else 1.4)),)
    return fk, planted, {'mace.R': 1.0, 'farm.R': 1.0}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower and nose down, fists and feet are pulled
# in and down and the head is thrown back, so that only the bones of the spine stand out of the top of the heap
# and the two tusks out of its front.
SINK, NOSE, FWD = 1.42, 16.0, 0.25
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((0.5 * cos(a), 0.5 * sin(a), 0.2)) for a in (1.2, 3.3, 5.2)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, rear=0.0, gape=0.0, turn=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes arms, legs and head
    dig with phase w; lift, yaw, pitch and roll (degrees) move the body on top; rear throws chest and head up out
    of the earth, gape (degrees) opens the jaw, turn (degrees) turns the head."""
    d = radians
    fk = {'pelvis': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (FWD * u, 0, lift - SINK * u)),
          'spine': (Ry(d(-5 * rear)),),
          'chest': (Ry(d(8 * u - 20 * rear)), (0, 0, 0)),
          'neck': (Rz(d(0.5 * turn)) @ Ry(d(-28 * u - 14 * rear + 5 * churn * sin(w))),),
          'head': (Rz(d(turn)) @ Ry(d(-42 * u + 10 * rear + 6 * churn * sin(w + 1.0))),),
          'jaw': (Ry(d(8 * churn * (0.5 + 0.5 * sin(2 * w)) + gape)),)}
    for s, sfx in SFX:
        fk['mace' + sfx] = (Ry(d(5 * churn * sin(w + (0 if s > 0 else pi)))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        arm = lg['kind'] == 'arm'
        pull = (lg['H0'] - lg['A0']) * (0.45 if arm else 0.35) * u   # fists and feet fold in under the body
        off = V((pull.x + FWD * u, pull.y, -(1.85 if arm else 1.40) * u)) + churn * V((0.15 * sin(ph), 0, 0.15 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {'mace.R': 1.0, 'farm.R': 1.0}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['soil'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['soil'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['soil'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the abomination braces, digs with churning fists and feet and sinks, shaking, while the
    heap grows and three clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, curve([(0, 0, 's'), (4, 0.06, 's'), (11, 0, 's')], f),
                                yaw=3.5 * churn * sin(2 * pi * f / 5), roll=3.0 * churn * sin(2 * pi * f / 7))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (25, 1.10, 'o'), (ENTER_FRAMES, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 6 * i, 9, CLOD_FROM[i], apex=1.0 + 0.2 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the spine heaves slowly in the heap and the tusks stir."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.02 * sin(w), pitch=0.7 * sin(w), roll=0.6 * osc(w, 0.9), turn=3.0 * sin(w),
                                rear=0.05 * osc(2 * w, 1.0))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

BA_HIT = 10.5

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the heap heaves and the head bursts out of its front with the jaw wide open
    (0-8), lunges and bites shut (8-10.5), hangs, and sinks back under the earth."""
    fk, foot, scales = burrowed(1.0, lift=bc([(8, 0.40, 's'), (BA_HIT, 0.32, 'i'), (14, 0.28, 'o')], f),
                                pitch=bc([(8, -5, 's'), (BA_HIT, -1, 'i'), (14, -1, 'o')], f),
                                rear=bc([(8, 1.0, 's'), (BA_HIT, 0.55, 'i'), (14, 0.5, 'o')], f),
                                gape=bc([(5, 10, 's'), (8, 30, 's'), (BA_HIT, -4, 'i'), (14, 2, 'o')], f),
                                turn=bc([(8, -8, 's'), (BA_HIT, 8, 'i'), (14, 6, 'o')], f))
    earth(fk, scales, 1.0 + bc([(8, 0.06, 's'), (14, 0.03, 'o')], f), 1.0 + bc([(8, 0.24, 's'), (BA_HIT, 0.12, 'i'), (14, 0.10, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5.5 + 1.5 * i if i in (0, 2) else -99, 8, CLOD_FROM[i], apex=0.55)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap swells and bursts, the abomination heaves itself up on churning fists and
    shakes the earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (18, 0.08, 's'), (25, -0.03, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.0 * shake * sin(2 * pi * f / 4),
                                roll=3.0 * shake * sin(2 * pi * f / 5))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2 * i, 9, CLOD_FROM[i], apex=1.1 - 0.2 * (i % 2))
    return fk, foot, scales

FXC = (1.0, 0.07, 0.04)
BFX = dict(clip='BurrowedAttack', color=FXC,
           trails=[dict(bone='jaw', window=(8.0, 12.5), reach=1.0, sparks=0.03, fade=5.5),
                   dict(bone='head', window=(8.0, 12.5), reach=0.7, sparks=0, fade=5.0)])


UNIT = dict(
    slug='abomination_behemoth',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/abomination_behemoth_idle.png',
    describe='a massive hulking gorilla-like abomination of pale stitched flesh walking on four limbs, with huge tusks, exposed spine bones, spiked iron collar and shoulder plates, chains, and spiked iron maces strapped to its forearms',
    paint_style='pale pink-grey stitched flesh with crude stitches and red scars, ivory bone tusks and spine, dark spiked iron plates and chains, red leather straps, glowing red eyes.',
    materials=MATS,
    build=build,
    frame=((0.375, 0, 1.175), 3.59),   # the bounds before the heap was added, so every picture keeps its framing
    limb_bones=('uarm', 'farm', 'hand', 'mace', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    # red, the colour of the eyes and runes in the keyframe
    fx=[dict(clip='Attack', color=(1.0, 0.07, 0.04),
             trails=[dict(bone='mace.R', window=(9.5, 16.5), reach=1.0, sparks=0.03, fade=5.5),
                     dict(bone='farm.R', window=(9.5, 15.5), reach=0.7, sparks=0)]),
        BFX],
)
run(UNIT, __file__)
