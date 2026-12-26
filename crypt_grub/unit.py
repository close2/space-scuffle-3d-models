"""Crypt Grub (crimson coven): a fat pale grave maggot in strapped iron plates, the coven's larva.
Run: ../kit/unit.sh crypt_grub nopaint stills clip=Walk fast

The body is one lofted tube along +X, skinned smoothly to eight segment bones and the head. All of them are
children of the root: a clip gives every segment a stretch, a yaw and a lift, and `chain` places the bones so the
segments stay joined. Plates, legs and trophies ride rigidly on one segment each."""
import sys, os
from bisect import bisect_right
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
SK = L(0.76, 0.70, 0.64); SK_L = L(0.88, 0.84, 0.77); SK_D = L(0.55, 0.43, 0.41); SK_C = L(0.36, 0.25, 0.25)
SK_B = L(0.60, 0.57, 0.47)                                # blotches
CLAW = L(0.50, 0.42, 0.38); CLAW_D = L(0.30, 0.25, 0.23)
MAND = L(0.30, 0.25, 0.25); MAND_D = L(0.12, 0.10, 0.10)
IRON = L(0.27, 0.27, 0.30); IRON_L = L(0.56, 0.57, 0.60); IRON_D = L(0.17, 0.16, 0.18)
STRAP = L(0.62, 0.20, 0.17); STRAP_D = L(0.40, 0.11, 0.10)
BONE = L(0.92, 0.87, 0.68); BONE_D = L(0.72, 0.64, 0.45)
MEMB = L(0.45, 0.13, 0.13)
RED = (1.0, 0.06, 0.03)

MATS = [
    dict(name='Skin', rough=0.5, coat=0.25),
    dict(name='Iron', rough=0.42, coat=0.2, metallic=0.55),
    dict(name='Glow', color=RED, emit=4.0, rough=0.3),
    dict(name='Leather', rough=0.65, coat=0.1),
    dict(name='Bone', rough=0.55, coat=0.15),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
]
SKIN, IRONM, GLOWM, LEATHER, BONEM, HORNM = range(6)

# ------------------------------------------------------------------ body profile
# (x, centre z, half width, half height) from the tail tip to the neck
CTRL = [(-1.08, 0.10, 0.02, 0.02), (-1.00, 0.12, 0.09, 0.09), (-0.88, 0.17, 0.17, 0.16), (-0.70, 0.25, 0.27, 0.25),
        (-0.45, 0.345, 0.38, 0.345), (-0.15, 0.40, 0.45, 0.40), (0.15, 0.42, 0.47, 0.42), (0.40, 0.40, 0.46, 0.40),
        (0.58, 0.35, 0.42, 0.35), (0.72, 0.29, 0.35, 0.29), (0.80, 0.26, 0.30, 0.25)]
CTRL = [(x, z * 1.16, a * 1.16, b_ * 1.16) for x, z, a, b_ in CTRL]
TAB = cr(CTRL, 240)
TABX = [v[0] for v in TAB]
SEG_X = [-1.08, -0.92, -0.72, -0.48, -0.22, 0.05, 0.31, 0.55, 0.74]    # joints: segment j spans SEG_X[j]..[j+1]
SEGS = ['s%d' % (j + 1) for j in range(8)]
LEN = [b_ - a for a, b_ in zip(SEG_X, SEG_X[1:])]
HEAD_END = 1.25
CHAIN = [(n, SEG_X[j], SEG_X[j + 1]) for j, n in enumerate(SEGS)] + [('head', SEG_X[8], HEAD_END)]
EXP = 2.3

def cidx(x):
    return max(0, min(len(CHAIN) - 1, bisect_right(SEG_X, x) - 1))

def sbone(x):
    return CHAIN[cidx(x)][0]

def wx(t, co):
    """Smooth skin weights from the x position: the segment there and, toward each joint, half of its neighbour."""
    i = cidx(co.x)
    n, a, b_ = CHAIN[i]
    u = max(0.0, min(1.0, (co.x - a) / (b_ - a)))
    wn = 0.5 * ss(0.45, 1.0, u) if i < len(CHAIN) - 1 else 0.0
    wp = 0.5 * ss(0.55, 0.0, u) if i > 0 else 0.0
    w = [(n, 1 - wn - wp)]
    if wn: w.append((CHAIN[i + 1][0], wn))
    if wp: w.append((CHAIN[i - 1][0], wp))
    return w

def swell(x):
    """0 in the crease between two segments, 1 on the fattest ring of a segment."""
    i = cidx(x)
    if i >= len(SEGS):
        return 1.0
    u = max(0.0, min(1.0, (x - SEG_X[i]) / LEN[i]))
    return sin(pi * u) ** 0.55

def prof(x):
    """(centre z, half width, half height) of the body at x, with the segment folds; the belly stays on z = 0."""
    x = max(TABX[0], min(TABX[-1], x))
    i = max(0, min(len(TAB) - 2, bisect_right(TABX, x) - 1))
    v = TAB[i].lerp(TAB[i + 1], (x - TABX[i]) / max(TABX[i + 1] - TABX[i], 1e-9))
    f = 0.86 + 0.14 * swell(x)
    return v[1] - v[3] + v[3] * f, v[2] * f, v[3] * f

def surf(x, th, lift=0.0):
    """Point on the body surface at x and angle th (0 = left flank, pi/2 = back), pushed out by `lift`, and its normal."""
    zc, a, b_ = prof(x)
    c, s = cos(th), sin(th)
    y = copysign(abs(c) ** (2 / EXP), c) * a
    z = copysign(abs(s) ** (2 / EXP), s) * b_
    n = V((0, copysign(abs(c) ** (2 - 2 / EXP), c) / a, copysign(abs(s) ** (2 - 2 / EXP), s) / b_)).normalized()
    return V((x, y, zc + z)) + n * lift, n

def skin(t, th, co):
    h = co.z / 0.97
    c = mix(SK_D, SK, ss(-0.05, 0.62, h))
    c = mix(c, SK_L, 0.6 * ss(0.55, 1.0, h))
    spots = sin(co.x * 17.0 + co.y * 11.0) * sin(co.z * 19.0 + co.x * 7.0 + abs(co.y) * 5.0)
    c = mix(c, SK_B, 0.8 * ss(0.35, 0.8, spots))
    return mix(c, SK_C, 0.85 * (1 - swell(co.x)) ** 1.2)

# ------------------------------------------------------------------ parts
BZ = 0.02     # the segment bones lie on the ground, so a squeezed segment swells upward and its belly stays down
NECK = V((SEG_X[8], 0, 0.28))

def build_bones():
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    for j, n in enumerate(SEGS):
        bone(n, (SEG_X[j], 0, BZ), (SEG_X[j + 1], 0, BZ), 'root')
    bone('head', NECK, NECK + V((0.40, 0, -0.04)), 'root')

def build_body(b):
    b.side = 1
    m = 76
    xs = [TABX[0] + (TABX[-1] - TABX[0]) * i / (m - 1) for i in range(m)]
    P = [prof(x) for x in xs]
    b.tube([(x, 0, p[0]) for x, p in zip(xs, P)], [(p[1], p[2]) for p in P], wx, skin, n=28, e=EXP, capk=0.3, mat=SKIN)
    # low warts on the back and flanks
    for s in (1, -1):
        b.side = s
        for x, th, r in ((0.63, 0.72, 0.035), (0.58, 0.30, 0.03), (0.22, 0.25, 0.04), (-0.33, 0.55, 0.035), (-0.36, 0.12, 0.03),
                         (-0.80, 0.50, 0.028), (-0.86, 0.15, 0.025), (0.02, 0.80, 0.03)):
            p, n = surf(x, th * pi / 2 * 1.6, -r * 0.3)
            b.blob(p, n.orthogonal().normalized() * r, r, r * 0.6, sbone(x), mix(SK_B, SK_L, 0.4), up=n, n=8, k=5, mat=SKIN)
    b.side = 1

HC, HR = V((0.90, 0, 0.255)), (0.27, 0.30, 0.25)     # head ellipsoid as modelled; hx scales it about the ground
HSC = 1.2

def hx(p):
    p = V(p)
    return V((0.80, 0, 0)) + (p - V((0.80, 0, 0))) * HSC

def hp(d, lift=0.0):
    """Point on the head ellipsoid in direction d, pushed out by `lift`, and its normal (modelled coordinates)."""
    d = V(d)
    t = 1 / sqrt(sum((d[i] / HR[i]) ** 2 for i in range(3)))
    n = V([d[i] / HR[i] ** 2 for i in range(3)]).normalized()
    return HC + d * t + n * lift, n

def build_head(b):
    b.side = 1
    orig = b.vert
    b.vert = lambda co, color, bn, t: orig(hx(co), color, bn, t)
    try:
        build_head_parts(b)
    finally:
        b.vert = orig
    b.side = 1

def build_head_parts(b):
    C = HC
    ax = V((1, 0, -0.10)).normalized()
    hup = V((-ax.z, 0, ax.x))

    def hcol(t, th, co):
        c = mix(SK_D, SK, ss(0.02, 0.34, co.z))
        c = mix(c, SK_L, 0.5 * ss(0.44, 0.60, co.z))
        return mix(c, mix(SK_D, SK_C, 0.6), 0.8 * ss(1.02, 1.15, co.x) * ss(0.34, 0.14, co.z))      # the muzzle
    b.blob(C, ax * HR[0], HR[1], HR[2], 'head', hcol, up=hup, n=22, k=14, e=2.0, mat=SKIN)
    # wrinkles of the brow
    for dx, dz, w, r in ((0.25, 0.97, 0.17, 0.026), (0.52, 0.85, 0.15, 0.025), (0.74, 0.67, 0.115, 0.022)):
        pts = [hp((dx, w * u, dz), -0.008)[0] for u in (-1.6, -0.8, 0, 0.8, 1.6)]
        b.tube(pts, [r * 0.5, r, r, r, r * 0.5], 'head', mix(SK, SK_L, 0.6), n=8, k=9, mat=SKIN)
    for s in (1, -1):
        b.side = s
        # glowing eye under a heavy brow
        e, en = hp((0.80, 0.50, 0.24), 0.004)
        b.spot(e, en, 0.04, 'head', color=RED, ring=mix(SK_C, MAND, 0.6), mat=GLOWM)
        b.tube([hp((0.92, 0.26, 0.42), 0.012)[0], hp((0.78, 0.50, 0.50), 0.022)[0], hp((0.52, 0.74, 0.40), 0.01)[0]], [0.024, 0.04, 0.024],
               'head', mix(SK, SK_D, 0.45), n=8, k=7, mat=SKIN)
        # teeth under the lip, then the hooked mandible on its own bone
        for dy, ln in ((0.10, 0.08), (0.27, 0.07)):
            tb = hp((0.90, dy, -0.42), -0.012)[0]
            b.spine(tb, tb + V((0.035, 0, -ln)), 0.026, 'head', c0=CLAW, c1=MAND_D, mat=HORNM)
        mb, mt = hp((0.80, 0.50, -0.42), -0.02)[0], V((1.245, 0.045, 0.015))
        nm = 'mand.L' if s > 0 else 'mand.R'
        bone(nm, hx(mb), hx(mt), 'head', s)
        b.blob(mb, (0.03, 0.0, -0.005), 0.055, 0.05, nm, mix(SK_C, MAND, 0.4), n=8, k=5, mat=SKIN)
        b.spine(mb, mt, 0.05, nm, c0=MAND, c1=MAND_D, mid=mb.lerp(mt, 0.6) + V((0.03, 0.055, 0.035)), mat=HORNM)
    b.side = 1

LEG_X = (0.44, 0.17, -0.10, -0.36, -0.62)

def build_legs(b):
    for i, x in enumerate(LEG_X):
        sg = sbone(x)
        k = 1.0 - 0.09 * i
        for s in (1, -1):
            b.side = s
            h, n = surf(x, -0.62)
            h = h - n * 0.05
            tip = V((x + 0.03, h.y + 0.13 * k, 0.0))
            nm = 'leg%d%s' % (i + 1, '.L' if s > 0 else '.R')
            bone(nm, h, tip, sg, s)
            b.tube([h - (tip - h) * 0.25, h, h.lerp(tip, 0.45), h.lerp(tip, 0.74)], [0.095 * k, 0.115 * k, 0.095 * k, 0.062 * k], nm,
                   lambda t, th, co: mix(SK_D, SK, ss(0.0, 0.22, co.z) * 0.8 + 0.2), n=10, k=7, mat=SKIN)
            b.spine(h.lerp(tip, 0.48), tip, 0.066 * k, nm, c0=CLAW, c1=CLAW_D, mat=HORNM)
    b.side = 1

def build_strap(b, x, w=0.04, bone_=None):
    zc, a, b_ = prof(x)

    def col(t, th, co):
        return mix(STRAP, STRAP_D, ss(0.25, 0.5, abs(t - 0.5)) * 0.8 + 0.25 * ss(0.3, 0.0, co.z))
    b.side = 1
    b.tube([(x - w, 0, zc), (x - w * 0.9, 0, zc), (x + w * 0.9, 0, zc), (x + w, 0, zc)],
           [(a * 0.99, b_ * 0.99), (a + 0.016, b_ + 0.016), (a + 0.016, b_ + 0.016), (a * 0.99, b_ * 0.99)], bone_ or wx, col,
           n=28, e=EXP, caps=(False, False), mat=LEATHER)

def build_buckle(b, x, th, bn):
    for s in (1, -1):
        b.side = s
        p, n = surf(x, th, 0.022)
        tg = V((0, -n.z, n.y))
        for d in (-1, 1):       # a square iron frame: two bars across the strap, two along it
            b.tube([p + tg * 0.045 * d - V((0.062, 0, 0)), p + tg * 0.045 * d + V((0.062, 0, 0))], [0.013, 0.013], bn, IRON_L, n=6, e=4, mat=IRONM)
            b.tube([p - tg * 0.045 + V((0.055 * d, 0, 0)), p + tg * 0.045 + V((0.055 * d, 0, 0))], [0.013, 0.013], bn, IRON_L, n=6, e=4, mat=IRONM)
        b.tube([p - V((0.05, 0, 0)), p + V((0.02, 0, 0))], [0.009, 0.009], bn, IRON_D, n=6, mat=IRONM)       # the pin
        # the loose end of the strap hangs below the buckle
        q, n2 = surf(x, th - 0.33, 0.02)
        b.tube([p - tg * 0.04 + n * 0.008, p.lerp(q, 0.5) + n * 0.014, q + n2 * 0.01], [(0.034, 0.008), (0.034, 0.008), (0.022, 0.006)], bn,
               mix(STRAP, STRAP_D, 0.25), n=8, up=n, e=3, mat=LEATHER)
    b.side = 1

def build_plate(b, x, th0, th1, hl, bn, spikes=(), runes=()):
    """An iron saddle plate across the back at x, from angle th0 to th1, `hl` long each way along the body."""
    b.side = 1
    slope = (prof(x + 0.08)[2] + prof(x + 0.08)[0] - prof(x - 0.08)[2] - prof(x - 0.08)[0]) / 0.16
    upv = V((1, 0, slope)).normalized()
    k = 17
    ths = [th0 + (th1 - th0) * i / (k - 1) for i in range(k)]
    pts = [surf(x, th, 0.034)[0] for th in ths]

    def half(t):          # a shield: widest on the spine, notched shoulders, pointed lower ends
        return hl * (0.34 + 0.66 * sin(pi * t) ** 0.5) * (1 + 0.16 * cos(4 * pi * t))

    def col(t, th, co):
        edge = max(ss(0.5, 0.86, abs(sin(th))), ss(0.84, 0.97, abs(2 * t - 1)))
        return mix(mix(IRON_D, IRON, 0.5 + 0.5 * sin(t * pi)), IRON_L, edge)
    b.tube(pts, [(0.026, half(i / (k - 1))) for i in range(k)], bn, col, up=upv, n=12, e=4.0, capk=0.5, mat=IRONM)
    for th, ln in spikes:
        p, n = surf(x, th, 0.05)
        b.spine(p - upv * hl * 0.55, p - upv * (hl * 0.55 + ln * 0.35) + n * ln, 0.032, bn, c0=IRON, c1=IRON_L, mat=1)
    for th, glyph in runes:
        for s in (1, -1):
            b.side = s
            for stroke in glyph:
                b.tube([surf(x, th + dth, 0.066)[0] + upv * dx for dx, dth in stroke], [0.0105] * len(stroke), bn, RED,
                       n=5, capk=1.0, mat=GLOWM)
    b.side = 1

G1 = [[(0.055, 0.07), (0.055, -0.06), (-0.005, -0.06), (-0.005, 0.07), (-0.06, 0.07)], [(-0.06, -0.01), (-0.06, -0.08)]]
G2 = [[(0.06, -0.05), (0.01, 0.05), (-0.04, -0.05)], [(-0.065, 0.06), (-0.065, 0.0)]]
G3 = [[(0.045, 0.05), (0.0, -0.04), (-0.045, 0.05)]]

def femur(b, p0, p1, r, bn):
    """A long bone: a shaft with two knuckles at each end."""
    p0, p1 = V(p0), V(p1)
    d = (p1 - p0).normalized()
    sd = d.cross(Z).normalized()
    b.seg(p0, p1, [(0, (r * 1.25, r * 1.25)), (0.2, (r, r)), (0.8, (r, r)), (1, (r * 1.25, r * 1.25))], 9, bn,
          lambda t, th, co: mix(BONE_D, BONE, 0.45 + 0.55 * ss(-0.4, 0.6, sin(th))), n=10, mat=BONEM)
    for e, sg in ((p0, -1), (p1, 1)):
        for w in (-1, 1):
            b.blob(e + d * sg * r * 0.5 + sd * w * r * 0.85, d * r * 1.1, r * 1.05, r * 1.05, bn, BONE, n=8, k=6, mat=BONEM)

def build_trophies(b):
    b.side = 1
    # a thigh bone tied across the back between the front and the middle plate
    xa = 0.165
    top = surf(xa, pi / 2, 0.016 + 0.05)[0]
    p0 = surf(xa - 0.07, pi / 2 + 0.62, 0.066)[0]
    p1 = surf(xa + 0.07, pi / 2 - 0.62, 0.066)[0]
    p0.z = p1.z = top.z + 0.012
    femur(b, p0, p1, 0.05, 's6')
    c = p0.lerp(p1, 0.5)
    d = (p1 - p0).normalized()
    b.tube([c - d * 0.045, c + d * 0.045], [0.068, 0.068], 's6', STRAP, n=10, capk=0.2, mat=LEATHER)
    # a shin bone on each flank under the middle straps
    for s in (1, -1):
        b.side = s
        femur(b, surf(-0.30, 0.50, 0.055)[0], surf(0.03, 0.22, 0.055)[0] + V((0, 0.012, 0)), 0.042, 's5')
        c = surf(-0.13, 0.36, 0.05)[0]
        b.tube([c - V((0.04, 0, 0)), c + V((0.04, 0, 0))], [0.06, 0.06], 's5', STRAP, n=10, capk=0.2, mat=LEATHER)
        # a small iron bat wing stands on the back behind the front plate
        base = surf(0.25, pi / 2 - 0.42, 0.0)[0]
        dr = V((-0.42, 0.20, 0.88)).normalized()
        nrm = dr.cross(V((1, 0, 0.2))).normalized()
        k = 31
        pts = [base + dr * 0.40 * i / (k - 1) - V((0.10, 0, 0)) * (i / (k - 1)) ** 2 for i in range(k)]

        def wid(t):
            return (0.03 + 0.12 * sin(pi * min(1.0, t * 1.1)) ** 0.6 * (1 - 0.6 * ((t * 3.0) % 1.0))) * (1 - ss(0.9, 1.0, t)) + 0.006

        def wcol(t, th, co):
            rib = max(ss(0.25, 0.75, abs(cos(th))), ss(0.3, 0.0, (t * 3.0) % 1.0), ss(0.25, 0.0, t))
            return mix(mix(MEMB, IRON_D, 0.45), IRON, rib)
        b.tube(pts, [(wid(i / (k - 1)), 0.012) for i in range(k)], 's6', wcol, up=nrm, n=10, e=1.7, capk=1.5, mat=IRONM)
    b.side = 1

def build(b):
    build_bones()
    build_body(b)
    build_head(b)
    build_legs(b)
    # front, middle and rear harness: a strap around the body, buckles on the flanks, a plate on the back
    for x, w in ((0.43, 0.045), (0.175, 0.036), (-0.09, 0.045), (-0.60, 0.04)):
        build_strap(b, x, w)
    build_buckle(b, 0.43, 0.12, 's7')
    build_buckle(b, 0.175, 0.02, 's6')
    build_buckle(b, -0.09, -0.02, 's5')
    build_buckle(b, -0.60, 0.20, 's3')
    build_plate(b, 0.43, 0.24, pi - 0.24, 0.17, 's7', runes=((pi / 2 - 0.55, G1), (pi / 2 - 0.18, G2)))
    build_plate(b, -0.09, 0.62, pi - 0.62, 0.15, 's5', spikes=((pi / 2 - 0.5, 0.11), (pi / 2 + 0.5, 0.11)),
                runes=((pi / 2 - 0.30, G2),))
    build_plate(b, -0.60, 0.50, pi - 0.50, 0.11, 's3', spikes=((pi / 2 - 0.55, 0.12), (pi / 2, 0.14), (pi / 2 + 0.55, 0.12)),
                runes=((pi / 2 - 0.28, G3),))
    build_trophies(b)

# ------------------------------------------------------------------ clips
NW, NI = 20, 48
LAM, TRAVEL = 1.6, 0.17         # wavelength of the crawl wave and ground covered per cycle
MOVE = 0.7                      # share of a cycle in which a ring of the body moves; it rests on the ground for the rest
LIFT = 0.045
JOINT = [V((x, 0, 0)) for x in SEG_X]
MIDX = [(a + b_) / 2 for a, b_ in zip(SEG_X, SEG_X[1:])]

def gait(p):
    """Phase p (cycles) -> (ground speed as a multiple of the average, 0 while planted; progress 0..1 of the move)."""
    p %= 1.0
    if p >= MOVE:
        return 0.0, 1.0
    return (1 - cos(2 * pi * p / MOVE)) / MOVE, p / MOVE

def shift(p):
    """Forward displacement of a ring at phase p from its rest place, in the body's frame (integral of gait - 1)."""
    p %= 1.0
    g = 1 - p if p >= MOVE else p / MOVE - sin(2 * pi * p / MOVE) / (2 * pi) - p
    return TRAVEL * ((1 - MOVE) / 2 - g)

def chain(ks, yaws, lifts, start=None, anchor=None, head=None):
    """fk entries of the eight segments and the head: segment j is stretched by ks[j] (returned as scales), turned
    by yaws[j] (absolute) and raised by lifts[j]; the joints stay closed. The tail joint starts at `start`
    (an x offset), or joint `anchor` keeps its rest place."""
    P = [JOINT[0] + V((start or 0.0, 0, 0))]
    for j in range(8):
        P.append(P[-1] + Rz(yaws[j]) @ V((ks[j] * LEN[j], 0, 0)))
    if anchor is not None:
        d = JOINT[anchor] - P[anchor]
        P = [p + d for p in P]
    fk = {n: (Rz(yaws[j]), P[j] - JOINT[j] + V((0, 0, lifts[j]))) for j, n in enumerate(SEGS)}
    fk['head'] = (head or Matrix.Identity(4), P[8] - JOINT[8] + V((0, 0, lifts[8])))
    return fk, {n: ks[j] for j, n in enumerate(SEGS)}

def walk(f):
    """Crawl: a wave of bunching runs from the tail to the head. A ring of the body rests on the ground, stretched,
    for 30 % of the cycle and is carried forward, squeezed fat and lifted, for the rest, so the planted rings and
    their feet stand still on the scrolling ground."""
    t = (f % NW) / NW
    w = 2 * pi * t
    d = radians

    def ph(x):
        return x / LAM - t
    u = [shift(ph(x)) for x in SEG_X]
    ks = [1 + (u[j + 1] - u[j]) / LEN[j] for j in range(8)]
    lifts = [LIFT * gait(ph(x))[0] * MOVE / 2 for x in MIDX] + [LIFT * 0.8 * gait(ph(0.95))[0] * MOVE / 2]
    hd = Rz(d(7.0) * sin(w + 0.6)) @ Ry(d(-7.0) * gait(ph(0.95))[0] * MOVE / 2 + d(2.0))
    fk, scales = chain(ks, [0.0] * 8, lifts, start=u[0], head=hd)
    for i, x in enumerate(LEG_X):
        g, s_ = gait(ph(x))
        gn = g * MOVE / 2
        for s, sfx in ((1, '.L'), (-1, '.R')):
            fk['leg%d%s' % (i + 1, sfx)] = (Ry(d(13.0) * sin(2 * pi * s_)) @ Rx(s * d(16.0) * gn),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mand' + sfx] = (Rz(s * d(7.0 + 7.0 * sin(2 * w + 1.0))),)
    return fk, planted, scales

def idle(f):
    """Idle: slow breathing runs down the body, the head looks left and right, the mandibles work, the tail curls."""
    w = 2 * pi * (f % NI) / NI
    d = radians
    ks = [1 + 0.065 * sin(w - 0.55 * (7 - j)) for j in range(8)]
    look = d(13.0) * sin(w)
    yaws = [d(14.0) * sin(w + 1.9), d(7.0) * sin(w + 1.5), d(2.5) * sin(w + 1.2), 0.0, 0.0, 0.0, look * 0.15, look * 0.4]
    hd = Rz(look) @ Ry(d(3.5) * sin(2 * w + 0.5))
    fk, scales = chain(ks, yaws, [0.0] * 9, anchor=4, head=hd)
    for i, x in enumerate(LEG_X):
        for s, sfx in ((1, '.L'), (-1, '.R')):
            fk['leg%d%s' % (i + 1, sfx)] = (Rx(s * d(5.0) * (0.5 + 0.5 * sin(w - 0.55 * i + (0.0 if s > 0 else 0.8)))),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mand' + sfx] = (Rz(s * d(9.0 + 9.0 * sin(2 * w - 0.7))),)
    return fk, planted, scales

UNIT = dict(
    slug='crypt_grub',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/crypt_grub_idle.png',
    describe='a fat pale grey maggot with stubby clawed legs, strapped into dark iron plates with glowing red runes',
    paint_style='pale grey-white wrinkled skin, dark iron plates with glowing red runes, red leather straps with iron buckles, '
                'cream bones tied to the back, small glowing red eyes, dark hooked mandibles.',
    build=build,
    materials=MATS,
    limb_bones=('leg',),
    legs=[],
    frame=((0.10, 0, 0.42), 2.0),
    clips={'Walk': dict(frames=NW, pose=walk, loop=True, travel=TRAVEL),
           'Idle': dict(frames=NI, pose=idle, loop=True)},
)
if __name__ == '__main__':
    run(UNIT, __file__)
