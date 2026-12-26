"""Grove Larva (sylvan_swarm): a fat pale-green grub with dark bark plates on its back, sprouting twigs, glowing
green gems and two antennae that carry glowing drops. No weapon.
Run: ../kit/unit.sh grove_larva nopaint stills quick

The body is seven barrel segments plus the head. Every segment bone hangs directly on the root (not in a chain),
so the crawl can give each segment its own place on the ground; the skin between two segments is blended."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# ------------------------------------------------------------------ colours and materials
SKIN = L(0.66, 0.78, 0.50); SKIN_L = L(0.83, 0.89, 0.62); SKIN_D = L(0.40, 0.55, 0.36)
SKIN_T = L(0.50, 0.70, 0.60); BELLY_C = L(0.74, 0.80, 0.56)
FACE = L(0.80, 0.86, 0.60); BLUSH = L(0.86, 0.74, 0.50)
SPOT = L(0.96, 0.60, 0.16); SPOT_L = L(1.0, 0.80, 0.40); SPOT_R = L(0.42, 0.50, 0.26)
BARK = L(0.36, 0.26, 0.21); BARK_L = L(0.64, 0.50, 0.38); BARK_D = L(0.18, 0.14, 0.13)
SLATE = L(0.27, 0.25, 0.27); SLATE_L = L(0.38, 0.33, 0.31)
TWIG = L(0.46, 0.42, 0.22); TWIG_L = L(0.52, 0.60, 0.28)
CLAW = L(0.62, 0.60, 0.34); CLAW_D = L(0.30, 0.26, 0.14)
SLIME = L(0.62, 0.95, 0.30)
GEM = L(0.30, 1.0, 0.16)

MATS = [
    dict(name='Plate', tex='bark', normal=1.6, rough=0.45, coat=0.4, tile=0.5),
    dict(name='Eye', tex='eye', normal=0.9, rough=0.15, coat=1.0, emit=0.2, tile=0.3),
    # no constant colour: the gems take the paint (rims, highlights), with GEM as the fallback where no view sees
    dict(name='Glow', emit=0.8, rough=0.25, coat=0.8),
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Skin', rough=0.46, coat=0.35),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
]
PLATE, EYE, GLOW, LEAF, SKINM, HORN = range(6)

# ------------------------------------------------------------------ body layout
NSEG = 7
SP = 0.20                                            # spacing of the segment centres
SEGX = [0.42 - SP * j for j in range(NSEG)]          # seg0 is behind the head, seg6 is the tail
SEGA = [0.35, 0.41, 0.44, 0.44, 0.41, 0.35, 0.25]   # half width
SEGB = [0.33, 0.39, 0.42, 0.42, 0.385, 0.32, 0.225]   # half height
CLEAR = 0.06                                         # belly above the ground
SEGZ = [b_ + CLEAR for b_ in SEGB]
SEGS = ['seg%d' % j for j in range(NSEG)]
HC = V((0.74, 0, 0.33))                              # head centre
HAX = (0.255, 0.285, 0.27)                           # head half axes (x, y, z)

def wx(x):
    """Skin weights at x: the segment there, blended into its neighbour across the groove."""
    if x >= SEGX[0]:
        return [(SEGS[0], 1.0)]
    if x <= SEGX[-1]:
        return [(SEGS[-1], 1.0)]
    j = min(int((SEGX[0] - x) / SP), NSEG - 2)
    f = ss(0.3, 0.7, (SEGX[j] - x) / SP)
    return [(SEGS[j], 1 - f), (SEGS[j + 1], f)]

def surf(j, th, lift=1.0):
    """Point on the widest ring of segment j at angle th (0 = left side, pi/2 = top) and its outward normal."""
    a, b_ = SEGA[j], SEGB[j]
    p = V((SEGX[j], a * cos(th) * lift, SEGZ[j] + b_ * sin(th) * lift))
    return p, V((0, cos(th) / a, sin(th) / b_)).normalized()

def hsurf(al, be, lift=1.0):
    """Point on the head: al = angle from straight ahead, be = angle around the nose axis (0 = left, pi/2 = up)."""
    d = V((HAX[0] * cos(al), HAX[1] * sin(al) * cos(be), HAX[2] * sin(al) * sin(be)))
    n = V((cos(al) / HAX[0], sin(al) * cos(be) / HAX[1], sin(al) * sin(be) / HAX[2])).normalized()
    return HC + d * lift, n

# ------------------------------------------------------------------ parts
def build_bones():
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    for j in range(NSEG):
        bone(SEGS[j], (SEGX[j], 0, SEGZ[j]), (SEGX[j] + 0.13, 0, SEGZ[j]), 'root')
    bone('head', (0.58, 0, 0.33), (0.90, 0, 0.31), 'root')

def build_body(b):
    b.side = 1
    for j in range(NSEG):
        c, a, b_, z = SEGX[j], SEGA[j], SEGB[j], SEGZ[j]
        hl = 0.122
        K = 9
        pts, rad = [], []
        for i in range(K):
            t = i / (K - 1)
            f = 0.86 + 0.14 * sin(pi * t) ** 0.55
            if j == NSEG - 1:                      # the tail closes
                f *= 0.45 + 0.55 * ss(-0.05, 0.5, t)
            if j == 0:                             # the neck narrows into the head
                f *= 1.0 - 0.10 * ss(0.5, 1.0, t)
            pts.append((c - hl + 2 * hl * t, 0, z - b_ * (1 - f) * 0.55))   # the belly line stays low
            rad.append((a * f, b_ * f))
        teal = 0.25 + 0.5 * j / (NSEG - 1)

        def col(t, th, co, teal=teal):
            sn = sin(th)
            c_ = mix(SKIN, SKIN_L, ss(-0.35, 0.45, sn) * (1 - 0.6 * ss(0.5, 0.9, sn)))
            c_ = mix(c_, SKIN_T, teal * ss(0.15, 0.9, sn))
            c_ = mix(c_, BELLY_C, ss(-0.45, -0.85, sn))
            g = ss(0.0, 0.2, t) * ss(1.0, 0.8, t)
            return mix(mix(SKIN_D, c_, 0.35), c_, g)
        b.tube(pts, rad, lambda t, co: wx(co.x), col, n=20, e=2.25, capk=0.5, mat=SKINM)
        # orange eye-spot on each flank, a paler centre in a dull ring
        for s in (1, -1):
            b.side = s
            p, n = surf(j, 0.20)
            r = 0.075 * a / 0.44 * (0.75 if j == 0 else 1.0)
            tg = V((0, -n.z, n.y))

            def scol(t, th, co):
                rimness = max(abs(2 * t - 1), abs(cos(th)) * 0.9)
                c_ = mix(SPOT_L, SPOT, ss(0.0, 0.45, rimness))
                return mix(c_, SPOT_R, ss(0.60, 0.72, rimness))
            b.blob(p - n * 0.006, tg * r * 1.3, r * 0.85, 0.024, SEGS[j], scol, up=n, n=14, k=9, mat=SKINM)
        b.side = 1
    # tail nub
    b.blob((SEGX[-1] - 0.15, 0, SEGZ[-1] - 0.03), (0.06, 0, 0), 0.10, 0.09, SEGS[-1], mix(SKIN, SKIN_T, 0.6), mat=SKINM)

def build_legs(b):
    for j in range(NSEG):
        a, b_ = SEGA[j], SEGB[j]
        k = a / 0.44
        for s in (1, -1):
            b.side = s
            hip, _ = surf(j, radians(-50), 0.80)
            knee = V((hip.x + 0.015, hip.y + 0.085 * k, 0.10 * k + 0.01))
            tip = V((knee.x + 0.04, knee.y + 0.05 * k, 0.0))
            if j == NSEG - 1:                      # the last pair trails behind as two small hooks
                hip = V((SEGX[j] - 0.06, 0.12, 0.16)); knee = V((SEGX[j] - 0.16, 0.18, 0.085)); tip = V((SEGX[j] - 0.25, 0.21, 0.0))
                ln = SEGS[j]
            else:
                ln = 'leg%d%s' % (j, '.L' if s > 0 else '.R')
                bone(ln, hip, tip, SEGS[j], s)
            b.tube([hip, hip.lerp(knee, 0.5), knee], [0.105 * k, 0.10 * k, 0.075 * k], ln,
                   lambda t, th, co: mix(mix(SKIN, SKIN_L, 0.4), SKIN_D, 0.5 * sin(t * pi * 2.5) ** 2), n=12, k=7,
                   mod=lambda t, th: 1 + 0.07 * cos(t * pi * 4), mat=SKINM)
            d = (tip - knee).normalized()
            b.spine(knee - d * 0.04, tip, 0.06 * k, ln, c0=CLAW, c1=CLAW_D,
                    mid=knee.lerp(tip, 0.5) + V((-0.012, 0.022 * k, 0.0)))
    b.side = 1

PSC = [1.08, 1.12, 1.0, 0.86, 0.70]                    # size of the five back plates, front to back
PBEND, PE = -0.72, 3.0

def plate_line(j):
    """Centreline of plate j: (point, half width) from its raised rear crest to its front lip."""
    c, a, top = SEGX[j], SEGA[j] * 1.04, SEGZ[j] + SEGB[j]
    k = PSC[j]
    fr = (0.20 if j else 0.27) * k
    a *= 0.9 + 0.1 * k
    return [(V((c - 0.19 * k, 0, top + 0.15 * k)), a * 0.42), (V((c - 0.13 * k, 0, top + 0.125 * k)), a * 0.80),
            (V((c, 0, top + 0.07 * k)), a * 1.0), (V((c + fr * 0.6, 0, top + 0.04)), a * 1.03),
            (V((c + fr, 0, top + 0.0)), a * 0.92)]

def plate_pt(j, t, u, lift=0.03):
    """Point on the upper face of plate j: t along it (0 = rear crest), u across (-1..1, + = left), and its normal."""
    pl = plate_line(j)
    P = cr([p for p, w in pl], 33)
    W = [v[0] for v in cr([(w, 0) for p, w in pl], 33)]
    i = max(0, min(32, round(t * 32)))
    p, w = P[i], W[i]
    tg = (P[min(i + 1, 32)] - P[max(i - 1, 0)]).normalized()
    up = V((-tg.z, 0, tg.x))
    drop = PBEND * w * abs(u) ** 3
    n = (up - V((0, 1, 0)) * 3 * PBEND * u * abs(u)).normalized()
    return p + V((0, u * w, 0)) + up * drop + n * lift, n

def build_plates(b):
    b.side = 1
    for j in range(len(PSC)):
        pl = plate_line(j)

        def col(t, th, co, j=j):
            edge = abs(cos(th))
            top = mix(SLATE, SLATE_L, 0.5 + 0.5 * sin(co.y * 23 + j * 2.0) * sin(co.x * 17))
            c_ = mix(top, BARK, ss(0.35, 0.85, edge) * 0.8 + 0.25 * ss(0.35, 0.0, t))
            c_ = mix(c_, BARK_L, ss(0.86, 0.97, edge))
            c_ = mix(c_, BARK_L, ss(0.12, 0.0, t) * 0.8 + ss(0.9, 1.0, t) * 0.6)
            return mix(BARK_D, c_, ss(-0.5, 0.0, sin(th)))
        b.tube([p for p, w in pl], [(w, 0.038) for p, w in pl], SEGS[j], col, n=22, k=11, e=PE, bend=PBEND,
               capk=0.8, mat=PLATE)
        # keel along the middle, highest at the rear crest
        P = cr([p for p, w in pl], 9)
        b.tube([p + V((0, 0, 0.022)) for p in P[:7]], [(0.06 * PSC[j] * (1 - 0.1 * i), 0.05 * PSC[j] * (1 - 0.1 * i)) for i in range(7)], SEGS[j],
               lambda t, th, co: mix(BARK_L, SLATE, ss(0.0, 0.6, t)), n=8, e=1.5, capk=1.2, mat=PLATE)
    # glowing gems set into the plates
    for j, t, u, r in ((0, 0.62, 0.62, 0.045), (0, 0.80, 0.30, 0.026), (0, 0.55, -0.50, 0.04), (0, 0.30, 0.25, 0.022),
                       (1, 0.55, 0.70, 0.075), (1, 0.50, -0.55, 0.05), (1, 0.28, 0.10, 0.03),
                       (2, 0.55, 0.52, 0.036), (2, 0.60, -0.45, 0.04), (2, 0.35, -0.12, 0.022),
                       (3, 0.55, 0.58, 0.042), (3, 0.62, 0.34, 0.024), (3, 0.50, -0.50, 0.032),
                       (4, 0.60, 0.50, 0.028), (4, 0.55, -0.40, 0.026)):
        p, n = plate_pt(j, t, u, 0.028)
        b.spot(p, n, r * 1.3, SEGS[j], color=GEM, ring=mix(BARK_D, TWIG, 0.3), mat=GLOW)
    # slime running down from under the plates
    for j, th, ln in ((1, 0.62, 0.11), (2, 0.50, 0.15), (4, 0.66, 0.09), (0, 0.50, 0.08)):
        for s in ((1, -1) if j != 2 else (-1,)):
            b.side = s
            p, n = surf(j, th, 1.0)
            p = p + V((0.07 if j != 4 else -0.03, 0, 0))
            q, _ = surf(j, th - ln / SEGB[j], 1.0)
            q = V((p.x, q.y, q.z))
            b.tube([p + n * 0.004, p.lerp(q, 0.6) + n * 0.01, q + n * 0.012], [(0.028, 0.012), (0.014, 0.01), (0.022, 0.016)],
                   SEGS[j], SLIME, n=8, k=6, up=n, mat=SKINM)
    b.side = 1

def twig(b, bn, base, pts, leaves, r=0.024):
    """A woody shoot through pts with leaves [(position 0..1 along it, direction, length)]."""
    path = cr([base] + pts, 9)
    b.tube(path, [r * (1 - 0.6 * i / 8) for i in range(9)], bn, lambda t, th, co: mix(TWIG, TWIG_L, t), n=7, capk=1.0, mat=SKINM)
    for t, d, ln in leaves:
        p = path[round(t * 8)]
        d = V(d).normalized()
        up = (Z - d * d.z).normalized() if abs(d.z) < 0.9 else V((1, 0, 0))
        b.leaf(p, p + d * ln * 1.5, ln * 0.6, bn, up, teeth=1, curl=0.12)

def build_growth(b):
    b.side = 1
    # the vine that crosses the second plate around its big gem, with leaves hanging over the flank
    pts = [plate_pt(1, t, u, 0.03)[0] for t, u in ((0.25, -0.15), (0.38, 0.25), (0.42, 0.62), (0.60, 0.93), (0.75, 1.0))]
    path = cr(pts, 13)
    b.tube(path, [0.027 - 0.010 * i / 12 for i in range(13)], SEGS[1], lambda t, th, co: mix(TWIG, TWIG_L, t), n=7, capk=1.0, mat=SKINM)
    for i, d, ln in ((4, (-0.5, 0.5, 0.7), 0.13), (7, (-0.7, 0.6, 0.3), 0.14), (10, (-0.6, 0.75, -0.1), 0.15),
                     (12, (0.2, 0.8, -0.45), 0.14), (12, (-0.5, 0.6, -0.6), 0.13), (8, (0.6, 0.6, 0.45), 0.10)):
        d = V(d).normalized()
        b.leaf(path[i], path[i] + d * ln * 1.4, ln * 0.55, SEGS[1], (Z - d * d.z).normalized(), teeth=1, curl=0.12)
    pts = [plate_pt(1, t, u, 0.03)[0] for t, u in ((0.30, 0.05), (0.45, -0.35), (0.62, -0.80), (0.75, -0.98))]
    path = cr(pts, 9)
    b.tube(path, [0.023 - 0.009 * i / 8 for i in range(9)], SEGS[1], lambda t, th, co: mix(TWIG, TWIG_L, t), n=7, capk=1.0, mat=SKINM)
    for i, d, ln in ((4, (-0.5, -0.6, 0.6), 0.12), (8, (0.1, -0.8, -0.4), 0.13), (7, (-0.6, -0.7, 0.1), 0.12)):
        d = V(d).normalized()
        b.leaf(path[i], path[i] + d * ln * 1.4, ln * 0.55, SEGS[1], (Z - d * d.z).normalized(), teeth=1, curl=0.12)
    # upright shoots on their own bones, so they can sway
    for name, j, t, u, top, leaves in (
            ('twig0', 0, 0.22, -0.30, (0.03, -0.05, 0.19), [(0.55, (0.7, -0.3, 0.5), 0.12), (0.8, (-0.6, 0.2, 0.6), 0.12), (1.0, (0.1, -0.2, 1.0), 0.13)]),
            ('twig2', 2, 0.25, 0.25, (-0.05, 0.05, 0.21), [(0.5, (-0.7, 0.3, 0.5), 0.12), (0.75, (0.6, -0.2, 0.6), 0.12), (1.0, (0.15, 0.2, 1.0), 0.14), (1.0, (-0.6, 0.1, 0.7), 0.11)]),
            ('twig4', 4, 0.30, -0.10, (-0.12, -0.04, 0.14), [(0.6, (-0.3, -0.7, 0.5), 0.10), (1.0, (-0.8, 0.2, 0.5), 0.11), (1.0, (-0.1, 0.5, 0.8), 0.10)])):
        base, n = plate_pt(j, t, u, 0.0)
        tp = base + V(top)
        bone(name, base, tp, SEGS[j])
        twig(b, name, base, [base.lerp(tp, 0.5) + V((0.03, 0.02, 0.0)), tp], leaves)

def build_head(b):
    b.side = 1

    def hcol(t, th, co):
        c_ = mix(FACE, SKIN_L, ss(0.2, 0.9, sin(th)))
        c_ = mix(c_, SKIN, ss(0.45, 0.0, t) * 0.7)
        return mix(c_, BELLY_C, ss(-0.3, -0.9, sin(th)) * 0.6)
    b.blob(HC, (HAX[0], 0, -0.012), HAX[1], HAX[2], 'head', hcol, n=24, k=12, mat=SKINM, e=2.2)
    # mouth: an upper lip, a chin, and the fold between them
    b.blob((0.965, 0, 0.235), (0.0, 0.08, 0), 0.066, 0.062, 'head', mix(FACE, BLUSH, 0.3), mat=SKINM, k=7)
    b.blob((0.94, 0, 0.15), (0.0, 0.065, 0), 0.055, 0.045, 'head', mix(FACE, SKIN_D, 0.35), mat=SKINM, k=7)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        # cheek, brow and a small dark eye under it
        b.blob((0.895, 0.14, 0.245), (0.035, 0.03, 0), 0.095, 0.09, 'head', mix(FACE, BLUSH, 0.55), mat=SKINM, k=7)
        ep, en = hsurf(radians(47), radians(28), 1.0)
        b.blob(ep + en * 0.004, V((0.022, 0.055, -0.024)), 0.038, 0.022, 'head', L(0.14, 0.16, 0.08), up=en, n=10, k=6, mat=EYE)
        bp, bn_ = hsurf(radians(46), radians(43), 1.0)
        b.blob(bp + bn_ * 0.0, V((0.025, 0.07, -0.03)), 0.036, 0.03, 'head', mix(FACE, SKIN_D, 0.3), up=bn_, n=10, k=7, mat=SKINM)
        # mandible: a hooked claw beside the mouth
        mb = V((0.95, 0.095, 0.16)); mt = V((1.03, 0.035, 0.03))
        bone('mand' + sfx, mb, mt, 'head', s)
        b.blob(mb, (0.02, 0.01, -0.02), 0.045, 0.045, 'mand' + sfx, mix(SKIN, SKIN_D, 0.3), mat=SKINM, k=6, n=10)
        b.spine(mb + V((0.005, 0.0, -0.02)), mt, 0.036, 'mand' + sfx, c0=CLAW, c1=CLAW_D, mid=mb.lerp(mt, 0.5) + V((0.03, 0.03, 0.0)))
        # a second, smaller mouth hook behind it
        pb = V((0.89, 0.17, 0.15))
        b.spine(pb, pb + V((0.045, 0.01, -0.12)), 0.03, 'head', c0=CLAW, c1=CLAW_D, mid=pb + V((0.04, 0.02, -0.05)))
        # antenna: a stalk that arches forward and carries a glowing drop
        a0, _ = hsurf(radians(62), radians(62), 0.97)
        a1 = a0 + V((0.10, 0.07, 0.17)); a2 = a1 + V((0.15, 0.04, 0.02)); a3 = a2 + V((0.045, 0.01, -0.05))
        bone('ant1' + sfx, a0, a1, 'head', s)
        bone('ant2' + sfx, a1, a3, 'ant1' + sfx, s)
        b.tube([a0, a0.lerp(a1, 0.55) + V((-0.01, 0, 0.02)), a1], [0.032, 0.027, 0.023], 'ant1' + sfx,
               lambda t, th, co: mix(SKIN_D, TWIG_L, t), n=8, k=6, mat=SKINM)
        b.tube([a1, a1.lerp(a2, 0.5) + V((0, 0, 0.035)), a2, a3], [0.023, 0.02, 0.017, 0.014], 'ant2' + sfx,
               lambda t, th, co: mix(TWIG_L, TWIG, t), n=8, k=7, mat=SKINM)
        b.tube([a3 + V((0, 0, 0.01)), a3 + V((0.004, 0, -0.035)), a3 + V((0.008, 0, -0.085)), a3 + V((0.01, 0, -0.125))],
               [0.014, 0.042, 0.064, 0.042], 'ant2' + sfx, GEM, n=12, k=8, capk=0.7, mat=GLOW)
    b.side = 1

def build(b):
    build_bones()
    build_body(b)
    build_legs(b)
    build_plates(b)
    build_growth(b)
    build_head(b)

# ------------------------------------------------------------------ clips
NW, NI = 24, 48
TRAVEL = 0.28            # ground covered per crawl cycle
DUTY = 0.55              # share of the cycle a segment rests on the ground
DELTA = 1.0 / 8          # phase lag from one segment to the next one ahead of it
HUMP = 0.055             # how high a segment lifts while it moves forward
CH = ['head'] + SEGS     # front to back
LEGS = ['leg%d%s' % (j, sfx) for j in range(NSEG - 1) for sfx in ('.L', '.R')]

def seg_move(i, phi):
    """Offset (x, z) and lift 0..1 of body part i of CH: it rests on its spot of the scrolling ground, then lifts
    and reaches forward. The tail goes first and the wave runs to the head."""
    p = (phi - (len(CH) - 1 - i) * DELTA) % 1.0
    A = TRAVEL * DUTY / 2
    if p < DUTY:
        return A - 2 * A * p / DUTY, 0.0, 0.0
    u = (p - DUTY) / (1 - DUTY)
    # leave and reach the ground at the ground's own speed, so nothing skids at lift-off or touch-down
    v0 = -(1 - DUTY) / DUTY
    h = u * u * (3 - 2 * u)
    x = -A + 2 * A * (h + v0 * (u * (1 - u) ** 2 - u * u * (1 - u)))
    lift = sin(pi * u) ** 2
    return x, HUMP * lift, lift

def common(w, fk, lifts):
    d = radians
    for n in ('twig0', 'twig2', 'twig4'):
        o = float(n[-1])
        fk[n] = (Ry(d(4.0) * sin(w * 2 + o)) @ Rx(d(3.0) * sin(w + o * 1.3)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.1
        fk['ant1' + sfx] = (Ry(d(5.0) * sin(w * 2 + o)) @ Rz(s * d(4.0) * sin(w + o)),)
        fk['ant2' + sfx] = (Ry(d(9.0) * sin(w * 2 + o - 0.9)),)
    for j in range(NSEG - 1):
        for s, sfx in ((1, '.L'), (-1, '.R')):
            fk['leg%d%s' % (j, sfx)] = (Rx(s * d(34.0) * lifts[j]),)

def walk(f):
    """Crawl: a wave of lifting and reaching runs from the tail to the head; segments on the ground stay on their
    spot of the scrolling ground, squeezed segments fatten."""
    phi = (f % NW) / NW
    w = 2 * pi * phi
    mv = [seg_move(i, phi) for i in range(len(CH))]
    fk, scales = {}, {}
    for i, n in enumerate(CH):
        x, z, lift = mv[i]
        f0, r0 = mv[max(i - 1, 0)], mv[min(i + 1, len(CH) - 1)]
        span = SP * (min(i + 1, len(CH) - 1) - max(i - 1, 0))
        pitch = -atan2(f0[1] - r0[1], span) * 0.6
        fk[n] = (Ry(pitch), (x, 0, z))
        if n != 'head':
            scales[n] = max(0.8, min(1.22, 1 + 0.8 * (f0[0] - r0[0]) / span))
    hx_, hz, hl = mv[0]
    fk['head'] = (Ry(fk['head'][0].to_euler().y * 0 + radians(-9.0) * hl + radians(2.0) * sin(w * 2)), (hx_, 0, hz))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mand' + sfx] = (Rz(s * radians(7.0) * (0.5 + 0.5 * sin(w * 2))),)
    common(w, fk, [mv[j + 1][2] for j in range(NSEG)])
    return fk, planted, scales

def idle(f):
    """Idle: slow breathing that runs down the body, the head looks from side to side, mandibles chew, antennae and
    shoots sway, now and then a leg lifts."""
    phi = (f % NI) / NI
    w = 2 * pi * phi
    d = radians
    fk, scales = {}, {}
    for j, n in enumerate(SEGS):
        br = sin(w - j * 0.55)
        fk[n] = (Ry(d(0.8) * sin(w - j * 0.55 + 1.0)), (0, 0, 0.006 * br))
        scales[n] = 1 - 0.045 * br
    fk[SEGS[-1]] = (Rz(d(5.0) * sin(w + 0.5)) @ Ry(d(-3.0) * (0.5 + 0.5 * sin(w * 2))), (0, 0, 0))
    fk['head'] = (Rz(d(10.0) * sin(w)) @ Ry(d(-5.0) * (0.5 + 0.5 * sin(w * 2 + 0.6))) @ Rx(d(3.0) * sin(w + 0.8)), (0.008 * sin(w), 0, 0))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mand' + sfx] = (Rz(s * d(11.0) * (0.5 + 0.5 * sin(w * 4))),)
    lifts = [0.0] * NSEG
    lifts[0] = 0.5 * ss(0.55, 1.0, sin(w * 2))
    lifts[3] = 0.4 * ss(0.6, 1.0, sin(w * 2 + 2.0))
    common(w, fk, lifts)
    return fk, planted, scales

def bake_dark_plates(ob, R=2048):
    """The kit's bake, then the bark plates pushed towards the keyframe's dark slate-brown: Flow paints them a
    mid grey-brown with moss, which reads too light and too green from the game camera."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    _kit_bake(ob, R)
    me = ob.data
    me.calc_loop_triangles()
    ua = me.uv_layers['Atlas'].data
    idx = Image.new('L', (R, R), 255)
    dr = ImageDraw.Draw(idx)
    for t in me.loop_triangles:
        dr.polygon([(ua[l].uv[0] * R, (1 - ua[l].uv[1]) * R) for l in t.loops], fill=t.material_index)
    idx = np.asarray(idx)
    near = np.asarray(Image.fromarray(((idx == PLATE) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(17))) > 0
    sel = (idx == PLATE) | (near & (idx == 255))
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    c = a[sel]
    lum = c @ np.array([0.3, 0.59, 0.11], np.float32)
    c = lum[:, None] + (c - lum[:, None]) * 0.8
    a[sel] = np.clip(c, 0, 1) ** 1.3 * np.array([0.86, 0.83, 0.88], np.float32)
    Image.fromarray((a * 255).astype(np.uint8)).save(path)
    print('PAINT plates darkened: %d texels' % int(sel.sum()), flush=True)

import unitkit
_kit_bake = unitkit.bake_atlas
unitkit.bake_atlas = bake_dark_plates

UNIT = dict(
    slug='grove_larva',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grove_larva_idle.png',
    describe='a fat pale green grub with dark bark plates on its back, sprouting leafy twigs, glowing green gems and two antennae with glowing drops',
    paint_style='soft pale green segmented skin with an orange eye-spot on every flank, dark slate and brown bark plates with pale chipped rims, glowing green gems and slime, small green leaves, olive claws.',
    materials=MATS,
    build=build,
    limb_bones=('leg', 'ant', 'mand'),
    legs=[],
    frame=((0.05, 0, 0.50), 1.92),
    clips={'Walk': dict(frames=NW, pose=walk, loop=True, travel=TRAVEL),
           'Idle': dict(frames=NI, pose=idle, loop=True)},
)
if __name__ == '__main__':
    run(UNIT, __file__)
