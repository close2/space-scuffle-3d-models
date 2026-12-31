"""Mycelium Shaman (sylvan_swarm): a low fungal tortoise under a mushroom-grown shell, with a spore staff.
Run: ../kit/unit.sh mycelium_shaman nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

D = radians
# ------------------------------------------------------------------ palette and materials
SH_BR = L(0.56, 0.42, 0.22); SH_DK = L(0.36, 0.27, 0.14); SH_TAN = L(0.74, 0.60, 0.34); MOSS = L(0.42, 0.52, 0.14)
RIMC = L(0.50, 0.37, 0.22); SKIN = L(0.50, 0.49, 0.22); SKIN_D = L(0.30, 0.33, 0.15); SKIN_L = L(0.68, 0.62, 0.36)
SKIN_BR = L(0.60, 0.46, 0.24); CAPC = L(0.90, 0.56, 0.16); CAP_D = L(0.70, 0.36, 0.10); CAP_L = L(1.0, 0.86, 0.60)
CREAM = L(0.88, 0.82, 0.62); CREAM_D = L(0.62, 0.52, 0.34); PL_D = L(0.17, 0.14, 0.22); PL_T = L(0.13, 0.33, 0.33)
PL_G = L(0.32, 0.42, 0.17); CLAW = L(0.20, 0.25, 0.17); CLAW_L = L(0.45, 0.50, 0.33); TWIG = L(0.36, 0.25, 0.13)
TWIG_L = L(0.55, 0.42, 0.22); VINE = L(0.30, 0.48, 0.14); SLIMEC = L(0.50, 0.74, 0.10); AMB = L(1.0, 0.62, 0.10)
IRON = L(0.16, 0.20, 0.12); WHITE = L(0.95, 0.95, 0.9)
# paint pass: the constant glow parts take no paint, so they are darker and emit less than the kit default
MATS = [dict(m, color=L(0.20, 0.72, 0.14), emit=0.3) if m['name'] == 'Glow' else m for m in MATERIALS] + [
    dict(name='Cap', rough=0.5, coat=0.25),                              # mushrooms, warts, grubs: plain vertex colour
    dict(name='Slime', color=SLIMEC, emit=0.22, rough=0.08, coat=1.0),
    dict(name='AmberGlow', color=L(0.92, 0.52, 0.10), emit=0.45, rough=0.3),
    dict(name='EyeBlack', color=L(0.02, 0.02, 0.02), rough=0.04, coat=1.0),
    dict(name='Plate', rough=0.38, coat=0.6, metallic=0.1),              # iridescent leg armour
    dict(name='Skin', tex='belly', normal=1.0, rough=0.55, coat=0.15),
    dict(name='Shell', rough=0.6, coat=0.1),
] + EARTH_MATS
CAP, SLIME, AMBERGLOW, EYEBLACK, PLATE, SKINM, SHELLM = range(6, 13)
EARTH = (13, 14, 15)

def noise(co, f=1.0, o=0.0):
    x, y, z = co.x * f + o, co.y * f - o, co.z * f
    return 0.5 + 0.5 * sin(x * 7.1 + 1.6 * sin(y * 5.3 + z * 2.0)) * sin(y * 6.3 + z * 4.7 + 1.7 * sin(x * 3.9))

def Rax(axis, a):
    return Matrix.Rotation(a, 4, V(axis).normalized())

# ------------------------------------------------------------------ shell
DC = V((-0.25, 0, 0.52))            # centre of the shell's ellipsoid
AX, AY, AZ = 1.02, 0.90, 0.84

def dome(az, el, out=0.0):
    """Point on the shell (az: degrees from +X toward +Y, el: degrees above the rim) and its normal."""
    a, e = D(az), D(el)
    n = V((cos(e) * cos(a) / AX, cos(e) * sin(a) / AY, sin(e) / AZ)).normalized()
    return DC + V((AX * cos(e) * cos(a), AY * cos(e) * sin(a), AZ * sin(e))) + n * out, n

def shellcol(t, th, co):
    h = (co.z - DC.z) / AZ
    c = mix(SH_BR, SH_DK, ss(0.30, 0.75, noise(co, 0.9)) * 0.9)
    c = mix(c, SH_TAN, ss(0.35, 1.0, h) * 0.45 * ss(0.2, 0.6, noise(co, 1.7, 3.0)))
    c = mix(c, SH_DK, 0.55 * ss(0.94, 1.0, abs(sin(t * 15))) + 0.5 * ss(0.955, 1.0, abs(sin(th * 3.5 + 0.8 * sin(t * 15)))))
    c = mix(c, MOSS, ss(0.58, 0.85, noise(co, 1.3, 2.0)) * 0.7)
    c = mix(c, mix(MOSS, SLIMEC, 0.4), ss(0.80, 0.95, noise(co, 2.1, 5.0)) * 0.7)
    return mix(c, SH_DK, ss(0.14, 0.04, h) * 0.6)

def build_shell(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.35, 0, 0.42), (0.25, 0, 0.42), 'root')
    bone('shell', (DC.x, 0, 0.50), (DC.x, 0, 1.0), 'body')
    # soft body under the shell
    b.blob((-0.25, 0, 0.40), (0.92, 0, 0), 0.74, 0.32, 'body',
           lambda t, th, co: mix(mix(SKIN_L, SKIN, ss(-0.9, -0.2, sin(th))), SKIN_D, ss(0.0, 0.6, sin(th))),
           e=2.3, n=24, k=14, mat=SKINM)
    # dome: rings from just above the rim to the crown, with shallow growth-ring steps
    els = [6 + 80 * (i / 21) ** 0.9 for i in range(22)]
    pts = [DC + Z * AZ * sin(D(e)) for e in els]
    rad = [(AY * cos(D(e)), AX * cos(D(e))) for e in els]
    b.tube(pts, rad, 'shell', shellcol, n=44, up=(1, 0, 0), capk=0.5, mat=SHELLM,
           mod=lambda t, th: 1 + 0.012 * sin(t * 30))
    # skirt: a wider plated band below, with a scalloped lip
    els = [-20, -14, -6, 2, 9, 14]
    pts = [DC + Z * AZ * sin(D(e)) for e in els]
    rad = [(AY * cos(D(e)) * k, AX * cos(D(e)) * k) for e, k in zip(els, (0.95, 1.08, 1.10, 1.09, 1.06, 0.99))]

    def skirt(t, th, co):
        c = mix(RIMC, SH_BR, ss(0.5, 1.0, t))
        c = mix(c, SH_TAN, ss(0.3, 0.12, t) * 0.6)
        c = mix(c, SH_DK, ss(0.12, 0.0, t) * 0.8 + 0.4 * ss(0.85, 1.0, abs(sin(th * 5.5))))
        return mix(c, MOSS, ss(0.6, 0.85, noise(co, 1.3, 2.0)) * 0.7)
    b.tube(pts, rad, 'shell', skirt, n=44, up=(1, 0, 0), k=12, capk=0.1, mat=SHELLM,
           mod=lambda t, th: 1 + 0.025 * (1 - t) * abs(sin(th * 5.5)))
    # stub tail
    bone('tail', (-1.18, 0, 0.34), (-1.42, 0, 0.26), 'body')
    b.tube([(-1.08, 0, 0.36), (-1.25, 0, 0.32), (-1.44, 0, 0.25)], [0.13, 0.09, 0.02], 'tail',
           lambda t, th, co: mix(SKIN, SKIN_D, t), k=7, n=10, capk=1.5, mat=SKINM)

def mushroom(b, base, n, h, r, bn, seed=0.0, stem=0.26):
    """A capped mushroom growing along n; the cap is amber with pale spots, cream gills underneath."""
    base, n = V(base), V(n).normalized()
    top = base + n * h
    b.tube([base - n * 0.04, base.lerp(top, 0.5), top], [r * stem * 1.5, r * stem * 1.1, r * stem], bn,
           lambda t, th, co: mix(CREAM_D, CREAM, ss(0.0, 0.5, t)), n=8, k=5, mat=CAP)

    def cc(t, th, co):
        if t < 0.16:
            return mix(CREAM_D, CREAM, 0.5 + 0.5 * sin(th * 12))
        c = mix(CAP_D, CAPC, ss(0.15, 0.6, t))
        return mix(c, mix(CAPC, CAP_L, 0.5), ss(0.7, 1.0, t) * 0.6)
    b.tube([top - n * r * 0.22, top - n * r * 0.12, top + n * r * 0.18, top + n * r * 0.50, top + n * r * 0.70],
           [r * 0.55, r, r * 0.93, r * 0.66, r * 0.24], bn, cc, n=16, k=11, capk=0.5, mat=CAP)
    if r > 0.1:
        u = n.orthogonal().normalized(); v = n.cross(u)
        for i in range(6):
            a, rr = seed + i * 2.4, r * (0.35 + 0.42 * ((i * 0.37) % 1))
            hgt = r * (0.70 - 0.62 * (rr / r) ** 2)
            b.blob(top + (u * cos(a) + v * sin(a)) * rr + n * hgt, u * r * 0.15, r * 0.15, r * 0.04, bn, CAP_L,
                   up=(n + (u * cos(a) + v * sin(a)) * rr / r).normalized(), n=8, k=5, mat=CAP)

def bracket(b, az, el, w, d, bn='shell', tilt=0.15):
    """A shelf fungus: a half disc sticking out of the shell."""
    p, n = dome(az, el)
    tg = V((-sin(D(az)), cos(D(az)), 0))
    out = V((n.x, n.y, 0)).normalized()
    up = (Z + out * tilt).normalized()

    def col(t, th, co):
        r = (co - p).dot(out) / d
        top = mix(CAP_D, CAPC, 0.5 + 0.5 * sin(r * 14))
        top = mix(top, CAP_L, ss(0.75, 1.0, r) * 0.7)
        return mix(mix(CREAM, CREAM_D, 0.3), top, ss(-0.2, 0.3, sin(th)))
    b.blob(p + out * d * 0.25, tg * w, d, 0.045, bn, col, up=up, n=14, k=10, mat=CAP, e=2.3)

def lantern(b, hang, bn, glow, size=0.085, point=False):
    """A caged glowing orb hanging on a cord from `hang`."""
    hang = V(hang)
    c = hang - Z * (0.10 + size)
    b.tube([hang, c + Z * size], [0.009, 0.009], bn, TWIG, n=5)
    b.blob(c, Z * size * 1.15, size, size, bn, glow, n=14, k=10, mat=AMBERGLOW if glow is AMB else GLOW)
    for ax in (V((1, 0, 0)), V((0, 1, 0))):       # two crossing cage bands and a waist band
        ring = [c + (ax * cos(a) + Z * sin(a) * 1.15) * size * 1.04 for a in [2 * pi * i / 14 for i in range(15)]]
        b.tube(ring, [0.011] * 15, bn, IRON, n=5, caps=(False, False))
    ring = [c + V((cos(a), sin(a), 0)) * size * 1.04 for a in [2 * pi * i / 14 for i in range(15)]]
    b.tube(ring, [0.011] * 15, bn, IRON, n=5, caps=(False, False))
    b.blob(c + Z * size * 1.15, Z * 0.02, 0.03, 0.03, bn, IRON, n=8, k=5)
    if point:
        b.spine(c - Z * size * 1.1, c - Z * (size * 1.1 + 0.09), 0.022, bn, c0=IRON, c1=TWIG_L, mat=CHITIN)

MUSH = [  # name, az, el, height, cap radius  (tall ones, each on its own bone)
    ('mush1', 172, 58, 0.36, 0.235), ('mush2', 78, 60, 0.36, 0.18), ('mush3', -118, 60, 0.13, 0.20),
]
BUTTONS = [(-150, 66, 0.07), (-80, 70, 0.085), (-60, 62, 0.06), (-100, 46, 0.065), (-135, 48, 0.055), (-160, 40, 0.05),
           (100, 50, 0.075), (120, 62, 0.05), (55, 68, 0.045), (150, 40, 0.06), (-20, 74, 0.05), (-178, 76, 0.06)]
GLOWS = [(-38, 40, 0.05), (-22, 22, 0.045), (-66, 30, 0.035), (5, 50, 0.04), (-5, 28, 0.03), (40, 38, 0.045),
         (-128, 26, 0.035), (-100, 58, 0.03), (-150, 22, 0.03), (130, 30, 0.04), (95, 28, 0.035), (-10, 62, 0.03)]
GARLAND = [(-172, 30), (-150, 20), (-128, 26), (-110, 15), (-92, 22), (-74, 14), (-56, 30), (-38, 26), (-20, 36),
           (-2, 30), (16, 38), (34, 28), (52, 34)]

def build_growths(b):
    b.side = 1
    for i, (name, az, el, h, r) in enumerate(MUSH):
        p, n = dome(az, el)
        lean = (n + Z * 0.8).normalized()
        bone(name, p, p + lean * (h + r * 0.4), 'shell')
        mushroom(b, p, lean, h, r, name, seed=i * 1.7)
    p, n = dome(78, 60)       # two small companions of the rear mushroom share its bone
    for az, el, h, r in ((62, 52, 0.12, 0.075), (96, 68, 0.09, 0.06)):
        q, m = dome(az, el)
        mushroom(b, q, (m + Z).normalized(), h, r, 'mush2', seed=az)
    for i, (az, el, r) in enumerate(BUTTONS):
        p, n = dome(az, el)
        mushroom(b, p, n, r * 0.45, r, 'shell', seed=i * 2.3, stem=0.4)
    bracket(b, -168, 30, 0.20, 0.20)
    bracket(b, -176, 16, 0.24, 0.24)
    bracket(b, -158, 6, 0.20, 0.19)
    bracket(b, -96, 36, 0.17, 0.15, tilt=0.5)
    bracket(b, 148, 20, 0.16, 0.15)
    for az, el, r in GLOWS:
        p, n = dome(az, el, 0.005)
        b.spot(p, n, r, 'shell', ring=mix(SH_DK, MOSS, 0.4))
    # the two big glowing bulbs at the front left of the rim
    for az, el, r in ((30, 10, 0.10), (44, 4, 0.085)):
        p, n = dome(az, el, 0.03)
        b.blob(p, Z * r * 0.9, r * 0.9, r, 'shell', LIME, up=n, n=12, k=8, mat=GLOW)
        b.blob(p - n * 0.03, Z * r * 1.15, r * 1.15, r * 0.5, 'shell', mix(SH_DK, MOSS, 0.4), up=n, n=12, k=6)
    # vine garland with leaves, a glowing bud and two lanterns
    path = [dome(az, el, 0.035)[0] for az, el in GARLAND]
    b.tube(path, [0.022] * len(path), 'shell', lambda t, th, co: mix(TWIG, VINE, 0.5 + 0.5 * sin(t * 50)),
           n=6, k=60, mod=lambda t, th: 1 + 0.25 * sin(t * 90))
    for i, (az, el) in enumerate(GARLAND[1:-1]):
        p, n = dome(az, el, 0.04)
        tg = V((-sin(D(az)), cos(D(az)), 0)) * (1 if i % 2 else -1)
        b.leaf(p, p + tg * 0.10 - Z * 0.11 + n * 0.03, 0.05, 'shell', n, 3)
        if i % 3 == 0:
            b.leaf(p, p - tg * 0.08 + Z * 0.10 + n * 0.02, 0.04, 'shell', n, 3)
    p, n = dome(-47, 31, 0.07)
    b.blob(p, Z * 0.05, 0.05, 0.05, 'shell', LIME, n=10, k=7, mat=GLOW)
    for a in (0.4, 1.9, 3.3, 4.7):
        tg = (V((cos(a), sin(a), 0)).cross(n)).normalized()
        b.leaf(p - n * 0.02, p + tg * 0.14 + n * 0.02, 0.05, 'shell', n, 3)
    for name, az, el, glow, size, point in (('lant1', -112, 12, LIME, 0.125, False), ('lant2', -88, 18, AMB, 0.09, True)):
        p, n = dome(az, el, 0.07)
        bone(name, p, p - Z * 0.3, 'shell')
        lantern(b, p, name, glow, size, point)
    # twig sprout with amber buds (rear left) and a leafy sprig (rear right)
    p, n = dome(48, 56)
    bone('sprout', p, p + V((0.05, 0.1, 0.4)), 'shell')
    top = p + V((0.04, 0.08, 0.30))
    b.tube([p - n * 0.03, p + V((0.0, 0.03, 0.13)), top], [0.03, 0.022, 0.014], 'sprout', mix(TWIG_L, VINE, 0.4), n=6, k=7)
    for dx, dy, dz, r in ((0.02, 0.03, 0.16, 0.036), (0.12, 0.10, 0.08, 0.034), (-0.08, 0.10, 0.06, 0.03), (0.10, -0.04, 0.0, 0.028),
                          (-0.06, -0.02, 0.10, 0.026)):
        q = top + V((dx, dy, dz))
        b.tube([top - Z * 0.06, top.lerp(q, 0.5) + Z * 0.02, q], [0.012, 0.010, 0.009], 'sprout', TWIG_L, n=5, k=5)
        b.blob(q, Z * r * 1.3, r, r, 'sprout', lambda t, th, co: mix(CAP_D, CAPC, t), n=8, k=6, mat=CAP)
    p, n = dome(-176, 50)
    bone('sprig', p, p + V((-0.25, -0.1, 0.3)), 'shell')
    top = p + V((-0.20, -0.06, 0.20))
    b.tube([p - n * 0.03, p.lerp(top, 0.5) + Z * 0.03, top], [0.022, 0.015, 0.008], 'sprig', TWIG, n=6, k=6)
    for q, w in ((top + V((-0.16, -0.05, 0.10)), 0.06), (p.lerp(top, 0.6) + V((-0.04, -0.15, 0.10)), 0.05),
                 (p.lerp(top, 0.4) + V((-0.10, 0.10, 0.12)), 0.05)):
        b.leaf(top if w > 0.055 else p.lerp(top, 0.5), q, w, 'sprig', (0, 0, 1), 3)
    # slime running off the rim and the belly
    for az, ln in ((-84, 0.20), (-70, 0.11), (-58, 0.24), (-44, 0.13), (-30, 0.17), (-128, 0.14), (-142, 0.09), (20, 0.14),
                   (68, 0.12), (110, 0.16)):
        p, n = dome(az, -17, 0.02)
        b.tube([p + Z * 0.12 + n * 0.015, p + Z * 0.02, p - Z * ln * 0.6, p - Z * ln], [0.03, 0.022, 0.012, 0.022], 'shell',
               SLIMEC, n=7, k=8, mat=SLIME, capk=1.0)
    for az, el, r in ((-64, -4, 0.09),):
        p, n = dome(az, el, 0.045)
        b.blob(p, Z * r * 1.3, r, 0.018, 'shell', SLIMEC, up=n, n=10, k=7, mat=SLIME)

# ------------------------------------------------------------------ head
HK = 1.22                              # the head is modelled at unit size and scaled about the neck

def hp(x, y, z):
    return V((0.50 + (x - 0.50) * HK, y * HK, 0.43 + (z - 0.43) * HK))

def build_head(b):
    b.side = 1
    bone('neck', (0.42, 0, 0.44), (0.72, 0, 0.46), 'body')
    bone('head', (0.72, 0, 0.46), hp(1.30, 0, 0.40), 'neck')
    b.tube([(0.38, 0, 0.42), (0.66, 0, 0.44)], [(0.40, 0.28), (0.40, 0.30)], 'neck',
           lambda t, th, co: mix(SKIN_L, SKIN_D, ss(-0.4, 0.5, sin(th))), n=16, k=4, mat=SKINM,
           mod=lambda t, th: 1 + 0.05 * sin(t * 14) ** 2)

    def hcol(t, th, co):
        c = mix(SKIN, SKIN_BR, ss(0.1, 0.9, sin(th)))
        c = mix(c, SKIN_D, ss(0.6, 0.95, noise(co, 2.0, 1.0)) * 0.35)
        c = mix(c, mix(SKIN, MOSS, 0.5), ss(0.55, 1.0, t) * 0.6)
        c = mix(c, SKIN_L, ss(-0.2, -0.9, sin(th)) * 0.8)
        return mix(c, SKIN_D, ss(0.80, 1.0, t) * 0.35 * abs(sin(t * 60)))
    b.tube([hp(0.50, 0, 0.46), hp(0.80, 0, 0.50), hp(1.08, 0, 0.47), hp(1.30, 0, 0.38)],
           [(0.30 * HK, 0.27 * HK), (0.44 * HK, 0.37 * HK), (0.42 * HK, 0.34 * HK), (0.28 * HK, 0.20 * HK)], 'head', hcol,
           n=24, k=16, e=2.2, capk=0.75, mat=SKINM, mod=lambda t, th: 1 + 0.02 * ss(0.78, 0.95, t) * sin(t * 60))
    # mouth crease
    b.tube([hp(1.20, -0.27, 0.33), hp(1.36, -0.15, 0.30), hp(1.44, 0, 0.29), hp(1.36, 0.15, 0.30), hp(1.20, 0.27, 0.33)],
           [0.016, 0.024, 0.024, 0.024, 0.016], 'head', L(0.10, 0.10, 0.05), n=6, k=12)
    for s in (1, -1):
        b.side = s
        ec = hp(1.235, 0.245, 0.50)
        b.blob(ec - V((0.03, 0.035, 0.0)), (0.10, -0.10, 0.0), 0.12, 0.145, 'head', SKIN_D, n=12, k=8, mat=SKINM)  # socket
        b.blob(ec, (0.085, -0.085, 0), 0.12, 0.125, 'head', L(0.02, 0.02, 0.02), n=14, k=10, mat=EYEBLACK)
        b.blob(ec + V((0.075, 0.035, 0.07)), (0.026, 0, 0), 0.026, 0.026, 'head', WHITE, n=8, k=5, mat=CAP)
        b.spine(hp(0.90, 0.22, 0.76), hp(0.97, 0.32, 0.98), 0.075, 'head', c0=CREAM_D, c1=CREAM, mid=hp(0.92, 0.26, 0.88))
        b.blob(hp(0.90, 0.22, 0.765), (0, 0, 0.035), 0.09, 0.09, 'head', SKIN_BR, n=10, k=5, mat=SKINM)
        # tusks at the corners of the mouth
        b.spine(hp(1.30, 0.19, 0.31), hp(1.43, 0.13, 0.10), 0.06, 'head', c0=CREAM_D, c1=CREAM, mid=hp(1.41, 0.23, 0.24))
        b.spine(hp(1.17, 0.30, 0.29), hp(1.22, 0.36, 0.11), 0.048, 'head', c0=CREAM_D, c1=CREAM, mid=hp(1.24, 0.37, 0.24))
        b.spine(hp(1.36, 0.07, 0.27), hp(1.44, 0.05, 0.14), 0.034, 'head', c0=CREAM_D, c1=CREAM)
    b.side = 1
    for x, y, z, r in ((0.74, -0.10, 0.865, 0.04), (0.86, 0.02, 0.855, 0.032), (1.00, -0.06, 0.80, 0.036), (1.02, 0.12, 0.79, 0.026),
                       (0.80, -0.27, 0.80, 0.03), (1.10, -0.16, 0.74, 0.024), (0.72, 0.22, 0.83, 0.028), (0.95, -0.36, 0.66, 0.026),
                       (1.20, 0.05, 0.64, 0.022)):
        b.spot(hp(x, y, z), (x - 0.85, y, (z - 0.45) * 1.4), r, 'head', color=CAPC, ring=SKIN_D, mat=CAP)
    # two grubs riding on the head
    for name, path in (('grub1', [(0.80, -0.46, 0.46), (0.92, -0.455, 0.40), (1.02, -0.43, 0.36), (1.10, -0.40, 0.34)]),
                       ('grub2', [(0.70, 0.02, 0.89), (0.80, 0.10, 0.895), (0.90, 0.16, 0.865), (0.97, 0.19, 0.81)])):
        path = [hp(*p) for p in path]
        bone(name, path[0], path[-1], 'head')
        b.tube(path, [0.04, 0.062, 0.06, 0.042], name,
               lambda t, th, co: mix(mix(CREAM, WHITE, 0.4 + 0.4 * sin(t * pi * 8) ** 2), CAP_D, ss(0.86, 0.95, t)),
               n=10, k=33, capk=0.9, mat=CAP, mod=lambda t, th: 0.86 + 0.2 * sin(t * pi * 8) ** 2)
        for t in (0.9, 0.96):
            p = path[2].lerp(path[3], t)
            b.spine(p, p + V((0.04, -0.01, -0.05)), 0.012, name, c0=CAP_D, c1=TWIG)

# ------------------------------------------------------------------ legs
LEGS = {'f': dict(hip=V((0.48, 0.50, 0.40)), ankle=V((0.96, 1.04, 0.15)), toe=V((0.75, 0.66, 0)), L1=0.50, L2=0.46, lift=0.12),
        'r': dict(hip=V((-0.80, 0.50, 0.40)), ankle=V((-1.12, 1.04, 0.15)), toe=V((-0.25, 0.97, 0)), L1=0.46, L2=0.46, lift=0.11)}
POLE = V((0, 0.35, 1))
TOE = 0.24

def platecol(t, th, co):
    f = 0.5 + 0.5 * sin(2 * th + 5 * t + co.x * 3)
    c = mix(mix(SKIN_D, PL_G, 0.5), SKIN_BR, ss(0.3, 0.8, noise(co, 2.5)) * 0.6)
    c = mix(c, PL_T, ss(0.45, 0.9, f) * 0.75)
    return mix(c, L(0.34, 0.24, 0.38), ss(0.25, 0.0, f) * 0.7)

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = g['toe'].normalized()
    T = A + dirh * TOE - Z * 0.11
    th_, sh_, ft = (kind + n + sfx for n in ('thigh', 'shin', 'foot'))
    bone(th_, H, K, 'body', s); bone(sh_, K, A, th_, s); bone(ft, A, T, sh_, s)
    nrm = (K - H).cross(A - K).normalized()
    td = (A - K).normalized()
    outw = V((A.x - H.x, A.y - H.y, 0)).normalized()
    b.blob(H, (K - H).normalized() * 0.12, 0.21, 0.21, 'body', SKIN, n=12, k=7, mat=SKINM)
    b.seg(H, K, [(0, (0.20, 0.20)), (0.5, (0.19, 0.185)), (1, (0.17, 0.17))], 7, th_,
          lambda t, th, co: mix(mix(SKIN, SKIN_D, 0.5 * sin(t * 12) ** 2), platecol(t, th, co), ss(0.55, 0.9, t)), up=nrm, n=14,
          mat=SKINM)
    # knee cap with a spike, armoured shin flaring toward the foot
    b.blob(K, (K - H).normalized() * 0.07, 0.175, 0.175, sh_, platecol, up=nrm, n=12, k=7, mat=PLATE)
    kd = (outw * 0.7 + Z).normalized()
    b.spine(K + kd * 0.14, K + kd * 0.33, 0.06, sh_, c0=PL_D, c1=CLAW_L, mat=PLATE)
    end = A - Z * 0.03
    b.tube([K, K.lerp(end, 0.35), K.lerp(end, 0.7), end], [0.15, 0.165, 0.185, 0.205], sh_, platecol, up=nrm, n=16, k=10, e=3.2,
           mat=PLATE, capk=0.3, mod=lambda t, th: 1 + 0.035 * ss(0.42, 0.5, t) + 0.035 * ss(0.78, 0.86, t))
    side = td.cross(outw).normalized()
    for t, sd, ln in ((0.30, 0.0, 0.15), (0.62, 0.55, 0.13), (0.62, -0.55, 0.13), (0.88, 0.0, 0.11)):
        dr = (outw + side * sd - td * 0.2).normalized()
        p = K.lerp(end, t) + dr * 0.145
        b.spine(p, p + dr * ln - td * 0.02, 0.045, sh_, c0=PL_D, c1=CLAW_L, mat=PLATE)
    b.tube([K.lerp(end, 0.15) + outw * 0.18, K.lerp(end, 0.45) + outw * 0.205 + side * 0.03, K.lerp(end, 0.75) + outw * 0.225],
           [(0.045, 0.012), (0.03, 0.012), (0.015, 0.01)], sh_, SLIMEC, up=outw, n=7, k=7, mat=SLIME)
    # foot: a dark pad with three claws
    b.blob(A + dirh * 0.06 - Z * 0.06, dirh * 0.21, 0.215, 0.10, ft, lambda t, th, co: mix(PL_D, CLAW, t), n=14, k=8, e=2.6,
           mat=PLATE)
    sd = dirh.cross(Z)
    for sg in (1, 0, -1):
        p = A + dirh * 0.20 + sd * sg * 0.13 - Z * 0.08
        b.spine(p, p + dirh * 0.15 + sd * sg * 0.05 - Z * 0.065, 0.07, ft, c0=CLAW, c1=CLAW_L, mid=p + dirh * 0.09 + sd * sg * 0.03 + Z * 0.02,
                mat=HORN)

# ------------------------------------------------------------------ spore staff (left side only)
S0, S1, S2, S3 = V((0.10, 0.74, 0.62)), V((0.30, 1.00, 0.82)), V((0.62, 1.30, 0.90)), V((0.90, 1.56, 0.80))
SDIR = (S3 - S0).normalized()
SPERP = V((-SDIR.y, SDIR.x, 0)).normalized()      # horizontal, across the staff: negative angles about it lift the tip

def build_staff(b):
    b.side = 1
    bone('sarm', S0, S1, 'body'); bone('staff1', S1, S2, 'sarm'); bone('staff2', S2, S3, 'staff1')
    d = (S1 - S0).normalized()
    b.blob(S0, d * 0.12, 0.15, 0.15, 'body', SKIN, n=10, k=6, mat=SKINM)
    b.tube([S0 - d * 0.05, S0.lerp(S1, 0.5), S1], [0.12, 0.125, 0.10], 'sarm', platecol, n=12, k=7, e=3.0, mat=PLATE,
           mod=lambda t, th: 1 + 0.05 * ss(0.4, 0.5, t))
    for t, dr in ((0.3, V((-0.3, 0.3, 1))), (0.7, V((-0.3, 0.3, 1))), (0.5, V((0.6, -0.5, 0.6))), (0.6, V((-0.7, 0.6, 0.1)))):
        p = S0.lerp(S1, t) + dr.normalized() * 0.10
        b.spine(p, p + dr.normalized() * 0.13, 0.04, 'sarm', c0=PL_D, c1=CLAW_L, mat=PLATE)
    b.blob(S1, d * 0.06, 0.09, 0.09, 'staff1', mix(TWIG, PL_D, 0.4), n=8, k=6)
    tw = lambda t, th, co: mix(TWIG, TWIG_L, 0.5 + 0.5 * sin(th + 9 * t))
    b.tube([S1, S1.lerp(S2, 0.5) + Z * 0.02, S2], [0.055, 0.045, 0.042], 'staff1', tw, n=8, k=14,
           mod=lambda t, th: 1 + 0.14 * sin(t * 19) * sin(th * 2 + t * 7))
    b.tube([S2, S2.lerp(S3, 0.5) - Z * 0.015, S3], [0.042, 0.036, 0.022], 'staff2', tw, n=8, k=12,
           mod=lambda t, th: 1 + 0.14 * sin(t * 17) * sin(th * 2 + t * 6))
    # vine wound round the twig, with leaves
    for bn, p0, p1 in (('staff1', S1, S2), ('staff2', S2, S3)):
        dd = (p1 - p0).normalized()
        u = dd.cross(Z).normalized(); v = dd.cross(u)
        hel = [p0.lerp(p1, i / 24) + (u * cos(i * 0.9) + v * sin(i * 0.9)) * 0.058 for i in range(25)]
        b.tube(hel, [0.012] * 25, bn, VINE, n=5)
    b.leaf(S1.lerp(S2, 0.5), S1.lerp(S2, 0.5) + V((-0.12, 0.10, 0.14)), 0.05, 'staff1', (0.5, -0.5, 0.7), 3)
    b.leaf(S2.lerp(S3, 0.3), S2.lerp(S3, 0.3) + V((0.14, -0.10, 0.10)), 0.045, 'staff2', (0.5, 0.5, 0.7), 3)
    b.leaf(S2.lerp(S3, 0.7), S2.lerp(S3, 0.7) + V((-0.08, 0.12, 0.13)), 0.04, 'staff2', (0.5, -0.5, 0.7), 3)
    # forked tip and the cluster of amber spore balls
    for q in (S3 + V((0.12, 0.02, 0.10)), S3 + V((0.02, 0.14, 0.06)), S3 + V((0.14, 0.12, -0.06))):
        b.tube([S3 - SDIR * 0.05, S3.lerp(q, 0.5) + Z * 0.015, q], [0.02, 0.014, 0.006], 'staff2', TWIG, n=5, k=6, capk=2.0)
    for dx, dy, dz, r in ((0.05, 0.03, -0.09, 0.075), (0.13, 0.08, -0.15, 0.07), (0.00, 0.10, -0.17, 0.065), (0.10, -0.03, -0.20, 0.06),
                          (0.06, 0.12, -0.26, 0.06), (0.15, 0.03, -0.27, 0.055), (0.02, 0.02, -0.24, 0.05)):
        q = S3 + V((dx, dy, dz))
        b.tube([S3, S3.lerp(q, 0.5), q + Z * r], [0.008] * 3, 'staff2', TWIG, n=4)
        b.blob(q, Z * r, r, r, 'staff2', lambda t, th, co: mix(CAP_D, mix(CAPC, CAP_L, 0.35 * ss(0.6, 1.0, t)), ss(0.0, 0.6, t)),
               n=10, k=8, mat=CAP)

def build(b):
    build_shell(b)
    build_growths(b)
    build_head(b)
    for s in (1, -1):
        build_leg(b, s, 'f')
        build_leg(b, s, 'r')
    build_staff(b)
    if mode_geometry():
        with extras(b):
            heap(b, MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, peak=MOUND_PEAK, seed=23, clod=0.11)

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

MOUND_C, MOUND_R, MOUND_H, MOUND_PEAK = V((-0.12, 0.05, 0)), (1.48, 1.38), 0.68, (0.20, 0.0)
CLODS = ['clod1', 'clod2', 'clod3']

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
STRIDE, DUTY = 0.30, 0.72
PHASE = {('f', 1): 0.0, ('r', -1): 0.22, ('f', -1): 0.5, ('r', 1): 0.72}   # a slow four-beat creep

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple(kind + n + sfx for n in ('thigh', 'shin', 'foot')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s, droop=22))
    return out

def walk(f):
    """Creeping walk: the shell rolls toward the side that carries it, the growths and lanterns lag behind."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    fk = {
        'body': (Rx(D(2.2) * sin(w + 0.6)) @ Ry(D(1.2) * sin(2 * w + 0.5)) @ Rz(D(1.5) * sin(w)),
                 (0, 0.018 * sin(w + 0.6), 0.014 * cos(2 * w + 0.3))),
        'shell': (Rx(-D(1.6) * sin(w - 0.2)) @ Ry(D(1.0) * sin(2 * w - 0.6)),),
        'neck': (Rz(D(3.0) * sin(w + 1.2)),),
        'head': (Rz(D(3.0) * sin(w + 1.7)) @ Ry(D(3.0) * sin(2 * w + 1.0)),),
        'tail': (Rz(D(10) * sin(w - 1.5)),),
        'lant1': (Ry(D(9) * sin(2 * w - 1.4)) @ Rx(D(7) * sin(w - 0.9)),),
        'lant2': (Ry(D(11) * sin(2 * w - 1.9)) @ Rx(D(8) * sin(w - 1.3)),),
        'sprout': (Ry(D(5) * sin(2 * w - 1.6)) @ Rx(D(4) * sin(w - 1.0)),),
        'sprig': (Ry(D(6) * sin(2 * w - 2.0)) @ Rx(D(5) * sin(w - 1.4)),),
        'sarm': (Rz(D(2.5) * sin(w - 0.3)) @ Rax(SPERP, D(2.0) * sin(2 * w - 0.5)),),
        'staff1': (Rax(SPERP, D(3.0) * sin(2 * w - 1.1)),),
        'staff2': (Rax(SPERP, D(5.0) * sin(2 * w - 1.8)),),
        'grub1': (Rz(D(5) * sin(2 * w)),),
        'grub2': (Rz(D(6) * sin(2 * w + 2.0)),),
    }
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(4.5) * sin(2 * w - 1.2 - i)) @ Rx(D(4.0) * sin(w - 0.8 - i)),)
    scales = {'grub1': 1 + 0.10 * sin(2 * w + 1.0), 'grub2': 1 + 0.10 * sin(2 * w + 3.0)}
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), scales

F_WIND, F_HIT, F_HOLD = 8.0, 11.0, 15.0

def attack(f):
    """Fungal Growth: the shaman crouches back and lifts its spore staff while the shell squats (frames 0-8), whips
    the staff forward as the shell and mushrooms puff up and a glowing spore bolt flies off the tip (hit at 11),
    holds while the bolt bursts into a fungal ring on the ground, and is back in the rest pose at 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    k3 = lambda a, b_, c_: [(F_WIND, a, 's'), (F_HIT, b_, 'i'), (F_HOLD, c_, 'o')]
    fk = {
        'body': (Ry(D(c(k3(-5, 6, 4)))) @ Rx(D(c(k3(-4, 5, 3)))),
                 (c(k3(-0.09, 0.11, 0.08)), c(k3(-0.03, 0.03, 0.02)), c(k3(-0.035, 0.02, 0.0)))),
        'shell': (Ry(D(c(k3(-3, 5, 2)))),),
        'neck': (Ry(D(c(k3(6, -8, -4)))),),
        'head': (Ry(D(c(k3(12, -16, -8)))) @ Rz(D(c(k3(-8, 10, 6)))),),
        'tail': (Rz(D(c([(F_WIND, 18, 's'), (F_HIT + 1, -22, 'i'), (17, 10, 's'), (21, -4, 's')]))),),
        'sarm': (Rz(D(c(k3(32, -42, -36)))) @ Rax(SPERP, D(c(k3(-34, 14, 10)))),),
        'staff1': (Rax(SPERP, D(c(k3(-16, 10, 6), 0.5))) @ Rz(D(c(k3(8, -10, -6), 0.5))),),
        'staff2': (Rax(SPERP, D(c(k3(-20, 16, 8), 1.0))) @ Rz(D(c(k3(10, -14, -6), 1.0))),),
        'sprout': (Ry(D(c([(F_WIND, -14, 's'), (F_HIT + 1, 22, 'i'), (16, -8, 's'), (20, 3, 's')]))),),
        'sprig': (Ry(D(c([(F_WIND, -16, 's'), (F_HIT + 1.5, 24, 'i'), (17, -9, 's'), (21, 3, 's')]))),),
        'grub1': (Rz(D(c(k3(-10, 14, 4)))),),
        'grub2': (Rz(D(c(k3(12, -16, -4)))),),
    }
    for i, name in enumerate(('lant1', 'lant2')):
        fk[name] = (Ry(D(c([(F_WIND, -16, 's'), (F_HIT + 1, 30, 'i'), (16, -16, 's'), (20, 7, 's')], i * 0.7)))
                    @ Rx(D(c([(F_WIND, 8, 's'), (F_HIT + 1, -14, 'i'), (17, 6, 's')], i * 0.7))),)
    scales = {'shell': 1 + c([(F_WIND, -0.07, 's'), (F_HIT, 0.10, 'i'), (14.5, -0.02, 'o'), (18, 0.0, 's')]),
              'staff2': 1 + c([(8.5, 0.0, 's'), (10.0, 0.25, 'i'), (12.5, 0.0, 'o')]),
              'grub1': 1 + c(k3(-0.15, 0.2, 0.0)), 'grub2': 1 + c(k3(-0.15, 0.2, 0.0))}
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(c([(F_WIND, -12, 's'), (F_HIT + 0.5, 18, 'i'), (15, -7, 's'), (19, 3, 's')], i * 0.5))),)
        scales[name] = 1 + c([(F_WIND, -0.12, 's'), (F_HIT + 0.5, 0.28, 'i'), (15, -0.05, 'o'), (19, 0.0, 's')], i * 0.5)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
TARGET = V((2.15, 0.35, 0.05))
F_FLY0, F_FLY1, F_RING1 = 10.5, 15.5, 21.0     # scene frames (pose f is frame f + 1)
_tip = {}

def tip0():
    """Where the staff's tip is when the bolt leaves it."""
    if 'p' not in _tip:
        arm = bpy.data.objects[UNIT['slug'] + 'Rig']
        bpy.context.scene.frame_set(int(F_FLY0), subframe=F_FLY0 - int(F_FLY0))
        _tip['p'] = arm.matrix_world @ arm.pose.bones['staff2'].tail.copy()
    return _tip['p']

def bolt(across):
    def seg(f):
        p0 = tip0()
        u = max(0.0, min(1.0, (f - F_FLY0) / (F_FLY1 - F_FLY0)))
        p = p0.lerp(TARGET, u) + Z * 0.22 * sin(pi * u)
        w = 0.11 * (1 - 0.3 * u)
        return p - across * w, p + across * w
    return seg

def ring(a0):
    def seg(f):
        u = max(0.0, min(1.0, (f - F_FLY1) / (F_RING1 - F_FLY1)))
        a = a0 + 2.2 * u ** 0.7
        r = 0.10 + 0.28 * u ** 0.6
        d = V((cos(a), sin(a), 0))
        return TARGET + d * r * 0.55 + Z * 0.02, TARGET + d * r + Z * (0.03 + 0.14 * sin(pi * u))
    return seg

GREENFX, AMBERFX = (0.25, 1.0, 0.12), (1.0, 0.55, 0.06)

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the shell swells and sinks, the head sways and
    nods once, the tail wags, lanterns, mushrooms and the staff's spore balls swing slowly, the grubs wriggle."""
    w = 2 * pi * f / IDLE_FRAMES
    fk = {
        'body': (Ry(D(0.6) * sin(w)), (0, 0, 0.010 * sin(w))),
        'shell': (Rx(D(0.8) * osc(w, 0.7)),),
        'neck': (Rz(D(3.0) * sin(w)),),
        'head': (Rz(D(3.5) * osc(w, 0.6)) @ Ry(D(5.0) * curve([(0, 0, 's'), (20, 0, 's'), (27, 1, 's'), (36, 0, 's')], f)),),
        'tail': (Rz(D(9) * osc(2 * w, 0.4)),),
        'lant1': (Ry(D(5) * osc(w, 1.0)) @ Rx(D(4) * osc(w, 0.3)),),
        'lant2': (Ry(D(6) * osc(w, 1.6)) @ Rx(D(4) * osc(w, 0.8)),),
        'sprout': (Ry(D(3) * osc(w, 1.2)) @ Rx(D(3) * osc(w, 0.5)),),
        'sprig': (Ry(D(4) * osc(w, 1.7)) @ Rx(D(3) * osc(w, 0.9)),),
        'sarm': (Rax(SPERP, D(1.5) * osc(w, 0.5)),),
        'staff1': (Rax(SPERP, D(2.0) * osc(w, 1.0)),),
        'staff2': (Rax(SPERP, D(3.0) * osc(w, 1.6)) @ Rz(D(2.0) * osc(2 * w, 0.7)),),
        'grub1': (Rz(D(5) * sin(2 * w)),),
        'grub2': (Rz(D(6) * osc(2 * w, 2.0)),),
    }
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(3.0) * osc(w, 0.9 + i)) @ Rx(D(2.5) * osc(w, 0.4 + i)),)
    scales = {'shell': 1 + 0.02 * sin(w), 'grub1': 1 + 0.08 * sin(2 * w), 'grub2': 1 - 0.08 * sin(2 * w)}
    return fk, planted, scales

# ------------------------------------------------------------------ Cast: Neural Parasite
CAST_FRAMES = 30
C_WIND, C_REL, C_HOLD = 9.0, 11.5, 19.0

def cast(f):
    """Neural Parasite: the shaman squats, pulls its head back into the shell and raises the staff upright while
    the mushrooms shrink (frames 0-9), then the head darts forward and up, the mushrooms pop and the tendril
    leaves the mouth (11.5); it holds while the tendril reaches out, and is back in the rest pose at 30. Unlike
    the Attack, the staff stays raised and the body does not lunge."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    k3 = lambda a, b_, c_: [(C_WIND, a, 's'), (C_REL, b_, 'i'), (C_HOLD, c_, 'o')]
    fk = {
        'body': (Ry(D(c(k3(3, -5, -4)))), (c(k3(-0.03, 0.03, 0.02)), 0, c(k3(-0.04, 0.015, 0.01)))),
        'shell': (Ry(D(c(k3(2, -3, -2)))),),
        'neck': (Ry(D(c(k3(8, -14, -11)))), (c(k3(-0.13, 0.16, 0.13)), 0, c(k3(-0.02, 0.05, 0.04)))),
        'head': (Ry(D(c(k3(14, -10, -8)))),),
        'tail': (Rz(D(c([(C_WIND, -14, 's'), (C_REL + 1, 16, 'i'), (18, -8, 's'), (24, 3, 's')]))),),
        'sarm': (Rax(SPERP, D(c(k3(-42, -52, -50)))) @ Rz(D(c(k3(10, 14, 13)))),),
        'staff1': (Rax(SPERP, D(c(k3(-10, -16, -14), 0.5))),),
        'staff2': (Rax(SPERP, D(c(k3(-8, -14, -10), 1.0))) @ Rz(D(4 * sin(2 * pi * f / 5) * c([(C_REL, 0, 's'), (14, 1, 's'), (C_HOLD, 1, 's')]))),),
        'sprout': (Ry(D(c([(C_WIND, 8, 's'), (C_REL + 1, -14, 'i'), (18, 6, 's'), (24, -2, 's')]))),),
        'sprig': (Ry(D(c([(C_WIND, 9, 's'), (C_REL + 1.5, -15, 'i'), (19, 6, 's'), (25, -2, 's')]))),),
        'grub1': (Rz(D(c(k3(8, -12, -4)))),),
        'grub2': (Rz(D(c(k3(-10, 14, 4)))),),
    }
    for i, name in enumerate(('lant1', 'lant2')):
        fk[name] = (Ry(D(c([(C_WIND, 10, 's'), (C_REL + 1, -18, 'i'), (18, 10, 's'), (24, -4, 's')], i * 0.7))),)
    scales = {'shell': 1 + c([(C_WIND, -0.06, 's'), (C_REL, 0.07, 'i'), (16, -0.015, 'o'), (22, 0.0, 's')]),
              'neck': 1 + c(k3(-0.12, 0.22, 0.16))}
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(c([(C_WIND, 8, 's'), (C_REL + 0.5, -12, 'i'), (17, 5, 's'), (23, -2, 's')], i * 0.5))),)
        scales[name] = 1 + c([(C_WIND, -0.18, 's'), (C_REL + 0.5, 0.30, 'i'), (16, 0.10, 'o'), (C_HOLD, 0.12, 's'), (25, 0.0, 's')], i * 0.5)
    return fk, planted, scales

PARA_FROM, PARA_TO = V((1.62, 0, 0.52)), V((2.75, 0.0, 0.62))
PARAFX = (0.95, 0.22, 1.0)

def tendril(across, width, wob):
    """The parasite's tendril: its tip snakes from the mouth to the target and stays there."""
    def seg(fr):
        u = max(0.0, min(1.0, (fr - (C_REL + 1)) / 5.0))
        p = PARA_FROM.lerp(PARA_TO, u) + V((0, wob * sin(7 * u) * (1 - u), 0.10 * sin(pi * u) + 0.6 * wob * sin(9 * u + 1) * (1 - u)))
        a = V(across) * width * (1 - 0.5 * u)
        return p - a, p + a
    return seg

CASTFX = dict(clip='Cast', color=PARAFX,
              trails=[dict(seg=tendril((0, 0, 1), 0.11, 0.10), window=(C_REL + 1, C_REL + 7), reach=1.0, sparks=0.06, fade=9.0),
                      dict(seg=tendril((0, 1, 0), 0.11, 0.10), window=(C_REL + 1, C_REL + 7), reach=1.0, sparks=0.0, fade=9.0)])

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the tortoise lies SINK lower with head, tail and legs drawn in
# and the staff laid down, so that only the top of the shell with its mushrooms stands out of the heap.
SINK = 0.50
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BWALK_FRAMES = 36, 30, 48, 32
BTRAVEL = 0.32
CLOD_FROM = [MOUND_C + V((0.9 * cos(a), 0.8 * sin(a), 0.2)) for a in (0.5, 2.6, 4.4)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, sway=0.0, sw=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs dig with
    phase w; lift, and yaw, pitch, roll (degrees) move the body on top; sway (degrees) rocks the growths on the
    shell with phase sw."""
    v = u * u * (3 - 2 * u)
    fk = {
        'body': (Rz(D(yaw)) @ Rx(D(roll)) @ Ry(D(pitch)), (0, 0, lift - SINK * u)),
        # the head is drawn back under the shell, the tail curls in
        'neck': (Ry(D(16 * v)), (-0.46 * v, 0, -0.14 * v)),
        'head': (Ry(D(14 * v + 6 * churn * sin(w))),),
        'tail': (Rz(D(60 * v + 12 * churn * sin(w))), (0.22 * v, 0, -0.10 * v)),
        # the staff is laid down along the flank, its tip in the ground
        'sarm': (Rax(SPERP, D(40 * v)) @ Rz(D(-18 * v)), (0, -0.16 * v, -0.20 * v)),
        'staff1': (Rax(SPERP, D(8 * v + 5 * churn * sin(w + 1.0))),),
        'staff2': (Rax(SPERP, D(8 * v + 7 * churn * sin(w + 0.4))),),
        'lant1': (Ry(D(sway * sin(sw - 1.4))),),
        'lant2': (Ry(D(sway * sin(sw - 1.9))),),
        'sprout': (Ry(D(sway * sin(sw - 1.6))) @ Rx(D(0.7 * sway * sin(sw - 0.6))),),
        'sprig': (Ry(D(1.2 * sway * sin(sw - 2.0))) @ Rx(D(0.8 * sway * sin(sw - 1.0))),),
    }
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(sway * sin(sw - 1.2 - i))) @ Rx(D(0.8 * sway * sin(sw - 0.4 - i))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.70 * u   # the feet fold in under the shell
        off = V((pull.x, pull.y, -0.80 * u)) + churn * V((0.10 * sin(ph), 0, 0.10 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

def burrowed_enter(f):
    """From the rest pose: the shaman lifts itself, pulls in its head and digs with all four legs, rocking, and
    sinks while the heap spreads and rises around the shell and three clods fly up; the staff is laid down. It
    ends in the burrowed pose and holds."""
    u = curve([(4, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (32, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.05, 's'), (12, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=5.0 * churn * sin(2 * pi * f / 6),
                                roll=4.0 * churn * sin(2 * pi * f / 6 + 1.4),
                                pitch=curve([(0, 0, 's'), (5, -3, 's'), (14, 4, 's'), (31, 0, 's')], f),
                                sway=9.0 * churn, sw=2 * pi * f / 6)
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (20, 0.7, 's'), (27, 1.08, 's'), (33, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 6 + 6 * i, 10, CLOD_FROM[i], apex=0.75 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the shell top heaves slowly out of the earth and the mushrooms on it sway."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.016 * sin(w), roll=0.7 * sin(w), sway=0.0)
    for i, (name, *_r) in enumerate(MUSH):
        fk[name] = (Ry(D(3.0) * osc(w, 0.9 + i)) @ Rx(D(2.5) * osc(w, 0.4 + i)),)
        scales[name] = 1 + 0.04 * osc(2 * w, i)
    fk['sprout'] = (Ry(D(4) * osc(w, 1.2)),)
    fk['sprig'] = (Ry(D(4) * osc(w, 1.7)),)
    scales['shell'] = 1 + 0.02 * sin(w)
    earth(fk, scales, 1.0, 1.0 + 0.025 * sin(w))
    no_clods(fk, scales)
    return fk, foot, scales

def burrowed_walk(f):
    """A moving heap: the earth swells and rocks as a low wave runs through it, the shell top rolls and pitches
    with it, the mushrooms lag behind, and clods tumble off the front and are left behind."""
    w = 2 * pi * f / BWALK_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.03 * sin(2 * w), pitch=2.2 * sin(2 * w + 0.9), roll=3.0 * sin(w), yaw=1.5 * sin(w + 0.7),
                                sway=6.0, sw=2 * w)
    earth(fk, scales, 1.0, 1.0 + 0.07 * sin(2 * w + 0.5), wave=0.07 * sin(2 * w - 1.2),
          tilt=Ry(radians(1.5) * sin(2 * w)) @ Rx(radians(1.2) * sin(w)))
    for i, nm in enumerate(CLODS):
        a = (0.6, -0.7, 0.1)[i]
        p0 = MOUND_C + V((0.95 * cos(a), 0.85 * sin(a), 0.38))
        fling(fk, scales, nm, f, 1 + 10 * i, 10, p0, p0 + V((-0.6 - BTRAVEL * 10 / BWALK_FRAMES, 0.8 * sin(a), -0.40)), apex=0.2, spin=4.0)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the shaman pushes itself up with churning legs, puts out
    its head and shakes the earth off while the soil spreads flat and vanishes; the staff comes up again. It
    settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.05, 's'), (18, 0.07, 's'), (25, -0.015, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=5.0 * shake * sin(2 * pi * f / 4),
                                roll=4.0 * shake * sin(2 * pi * f / 4 + 1.2),
                                pitch=curve([(0, 0, 's'), (7, -4, 's'), (20, 2, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                sway=10.0 * shake, sw=2 * pi * f / 4)
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 2 + 2 * i, 10, CLOD_FROM[i], apex=0.95 - 0.15 * (i % 2))
    return fk, foot, scales

UNIT = dict(
    slug='mycelium_shaman',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/mycelium_shaman_idle.png',
    describe='a low fungal tortoise creature under a domed brown shell overgrown with amber mushrooms, carrying a spore staff',
    paint_style='mottled brown and olive shell with moss patches, amber spotted mushroom caps and shelf fungi, a vine garland '
                'with a glowing green caged lantern and an amber lantern, glowing lime pustules, yellow-green slime drips, '
                'olive wrinkled skin, glossy black eyes, cream horns and tusks, white grubs, dark iridescent teal-purple '
                'spiked leg armour, a gnarled twig staff with a cluster of amber spore balls.',
    build=build,
    materials=MATS,
    limb_bones=('fthigh', 'fshin', 'ffoot', 'rthigh', 'rshin', 'rfoot', 'sarm', 'staff'),
    legs=legs,
    frame=((0.075, 0.155, 0.88), 3.19),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(cast)),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedWalk': dict(frames=BWALK_FRAMES, pose=burrowed_walk, loop=True, travel=BTRAVEL),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=GREENFX,
             trails=[dict(bone='staff2', window=(8.5, 12.5), color=AMBERFX, reach=0.5),
                     dict(seg=bolt(V((0, 0, 1))), window=(F_FLY0, F_FLY1), reach=1.0, sparks=0.03, fade=6.0),
                     dict(seg=bolt(V((0.45, -0.9, 0))), window=(F_FLY0, F_FLY1), reach=1.0, sparks=0.0, fade=6.0)]
                    + [dict(seg=ring(a), window=(F_FLY1, F_RING1), reach=1.0, sparks=0.05, fade=5.0)
                       for a in (0.0, pi / 2, pi, 3 * pi / 2)]),
        CASTFX],
)
run(UNIT, __file__)
