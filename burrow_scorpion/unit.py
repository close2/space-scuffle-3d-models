"""Subterranean Ambush Scorpion / burrow_scorpion (sylvan_swarm). Run: ../kit/unit.sh burrow_scorpion stills clip=Walk

Coordinates in build() are design units; everything is scaled by SC on the way into the mesh and the bones, so
clip offsets, strides and the strike effect are in world units (design * SC)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

SC = 0.75
_vert = Builder.vert
Builder.vert = lambda self, co, color, bone_, t: _vert(self, co * SC, color, bone_, t)

def bn(name, head, tail, parent, s=1):
    bone(name, V(head) * SC, V(tail) * SC, parent, s)

# ------------------------------------------------------------------ palette and materials
BRZ = L(0.70, 0.44, 0.22); BRZ_L = L(0.86, 0.62, 0.32); PAT = L(0.36, 0.50, 0.38); PAT_L = L(0.50, 0.66, 0.50)
DKB = L(0.30, 0.19, 0.10); JNT = L(0.66, 0.38, 0.16); CLAW = L(0.34, 0.17, 0.11); CRK = L(1.0, 0.52, 0.08)
MATS = MATERIALS + [dict(name='Crack', color=CRK, emit=1.1, rough=0.4)] + EARTH_MATS
CRACK = 6
EARTH = (7, 8, 9)

def plate(t, th, co):
    """Weathered bronze with a teal patina in the middle of each plate, lighter toward the top."""
    c = mix(mix(PAT, BRZ, 0.35), BRZ, max(ss(0.5, 1.0, t), ss(0.25, 0.0, t) * 0.7))
    return mix(c, PAT_L, 0.3 * ss(0.4, 1.0, sin(th)))

class Lift:
    """A Builder whose tube() calls are shifted by a constant offset (to move a finished part)."""
    def __init__(self, b, off):
        self.__dict__.update(b=b, off=off)
    def __getattr__(self, n):
        return getattr(self.b, n)
    def __setattr__(self, n, v):
        setattr(self.b, n, v)
    def tube(self, pts, *a, **kw):
        self.b.tube([V(p) + self.off for p in pts], *a, **kw)
    def seg(self, *a, **kw): Builder.seg(self, *a, **kw)
    def blob(self, *a, **kw): Builder.blob(self, *a, **kw)
    def spine(self, *a, **kw): Builder.spine(self, *a, **kw)
    def spot(self, *a, **kw): Builder.spot(self, *a, **kw)

def D2(a):
    """Unit vector in the XZ plane at a degrees from +X toward +Z."""
    return V((cos(radians(a)), 0, sin(radians(a))))

# ------------------------------------------------------------------ body
BX0, BX1, BZ = 0.62, -0.85, 0.57
BPROF = [(0, (0.47, 0.31)), (0.3, (0.64, 0.43)), (0.65, (0.58, 0.39)), (1, (0.30, 0.24))]
BPIV = V((0.6, 0, 0.42))          # the body bone's head: the body pitches about its front

def bpos(t):
    return V((BX0 + (BX1 - BX0) * t, 0, BZ + 0.05 * sin(pi * t)))

def brad(t):
    return keyed(BPROF, t)

def bsurf(t, a, k=1.06):
    """Point and normal on the back at body parameter t, a degrees above the flank."""
    r = brad(t) * k
    c, s = cos(radians(a)), sin(radians(a))
    return bpos(t) + V((0, r[0] * c, r[1] * s)), V((0, c / r[0], s / r[1])).normalized()

def build_body(b):
    b.side = 1
    bn('root', (0, 0, 0), (0, 0, 0.3), None)
    bn('body', BPIV, (-0.2, 0, 0.47), 'root')
    nseg = 7
    for i in range(nseg):
        t0, t1 = i / nseg, min((i + 1) / nseg + 0.03, 1.0)
        ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
        rad = [brad(t) * (1.0 + 0.10 * sin(pi * 0.5 * j / 6) ** 2 - (0.05 if j == 6 else 0)) for j, t in enumerate(ts)]

        def col(t, th, co):
            top = mix(mix(PAT, BRZ, 0.3), BRZ, max(ss(0.5, 1.0, t), 0.6 * ss(0.25, 0.0, t)))
            top = mix(top, PAT_L, 0.4 * ss(0.5, 1.0, sin(th)) * ss(0.9, 0.5, t))
            top = mix(top, BRZ_L, 0.5 * ss(0.85, 1.0, t))
            bot = mix(DKB, BRZ, 0.3 + 0.3 * t)
            return mix(bot, top, ss(-0.45, -0.2, sin(th)))
        b.tube([bpos(t) for t in ts], rad, 'body', col, n=26, e=2.3, capk=0.2,
               mat=lambda t, th: BELLYM if sin(th) < -0.4 else CHITIN,
               mod=lambda t, th: 1 + 0.045 * ss(0.86, 1.0, sin(th)) + 0.03 * ss(0.5, 1.0, t) * abs(cos(th * 4)) ** 6 * ss(-0.2, 0.2, sin(th)))
        if i < nseg - 1:   # glowing crack in the groove behind the plate's lip
            ta, tb = t1 + 0.004, t1 + 0.03
            b.tube([bpos(ta), bpos(tb)], [brad(ta) * 1.035, brad(tb) * 1.03], 'body',
                   lambda t, th, co: mix(DKB, CRK, ss(-0.3, -0.1, sin(th))), n=26, e=2.3, caps=(False, False),
                   mat=lambda t, th: CRACK if sin(th) > -0.2 else BELLYM)
    for s in (1, -1):
        b.side = s
        for j, (t, a, r) in enumerate(((0.10, 38, 0.040), (0.24, 22, 0.050), (0.31, 58, 0.030), (0.39, 30, 0.045),
                                       (0.52, 20, 0.050), (0.60, 55, 0.032), (0.68, 30, 0.042), (0.82, 35, 0.036))):
            p, nrm = bsurf(t, a)
            b.spot(p, nrm, r, 'body')
            if a < 35:    # slime running down from the lower spots
                q, _ = bsurf(t, a - 16, 1.03)
                b.tube([p - nrm * 0.01, q, q - Z * 0.07, q - Z * 0.13], [0.012, 0.011, 0.009, 0.017], 'body', LIME,
                       n=7, k=9, mat=GLOW, capk=1.0)
    b.side = 1

def build_head(b_):
    b = Lift(b_, V((0, 0, 0.09)))
    b.side = 1

    def hcol(t, th, co):
        c = mix(mix(PAT, BRZ, 0.3), BRZ, ss(0.4, 1.0, t))
        c = mix(c, PAT_L, 0.3 * ss(0.4, 1.0, sin(th)))
        return mix(mix(DKB, BRZ, 0.35), c, ss(-0.5, -0.15, sin(th)))
    b.tube([(0.50, 0, 0.47), (0.72, 0, 0.46), (0.95, 0, 0.42), (1.14, 0, 0.38)],
           [(0.44, 0.29), (0.47, 0.30), (0.39, 0.24), (0.21, 0.13)], 'body', hcol, k=12, n=22, e=2.6,
           mat=lambda t, th: BELLYM if sin(th) < -0.5 else CHITIN)
    # carapace shield with a raised crest plate
    b.tube([(0.50, 0, 0.745), (0.78, 0, 0.74), (1.0, 0, 0.645), (1.14, 0, 0.51)],
           [(0.30, 0.03), (0.36, 0.045), (0.27, 0.04), (0.12, 0.025)], 'body', rim(PAT, BRZ_L, 0.55), k=10, e=2.7,
           bend=-0.28, n=16, capk=1.4)
    b.tube([(0.58, 0, 0.785), (0.80, 0, 0.78), (1.0, 0, 0.685)], [(0.12, 0.02), (0.17, 0.03), (0.07, 0.02)], 'body',
           rim(mix(PAT, BRZ, 0.5), BRZ_L, 0.5), k=8, e=2.5, bend=-0.25, n=12, capk=1.5)
    for s in (1, -1):
        b.side = s
        b.spot((1.07, 0.15, 0.50), (0.75, 0.35, 0.55), 0.042, 'body')      # eyes
        b.spot((0.98, 0.28, 0.50), (0.45, 0.75, 0.5), 0.026, 'body')
        b.spot((0.72, 0.27, 0.735), (0, 0.45, 0.9), 0.03, 'body')
        for x, y, z in ((0.95, 0.34, 0.58), (0.76, 0.43, 0.63), (0.56, 0.43, 0.66)):   # brow spikes along the shield's edge
            b.spine((x, y, z), (x + 0.03, y + 0.11, z + 0.07), 0.035, 'body', c0=BRZ, c1=BRZ_L)
        # chelicerae: two fangs per side
        b.blob((1.13, 0.10, 0.34), (0.07, 0, -0.02), 0.07, 0.07, 'body', JNT)
        b.spine((1.16, 0.10, 0.35), (1.40, 0.06, 0.20), 0.05, 'body', c0=TAN, c1=CLAW, mid=(1.33, 0.10, 0.33))
        b.spine((1.12, 0.17, 0.29), (1.31, 0.15, 0.13), 0.042, 'body', c0=TAN, c1=CLAW, mid=(1.26, 0.18, 0.26))
    b.side = 1

# ------------------------------------------------------------------ tail
TA = [140, 100, 60, 20, -20]      # rest direction of each segment
TL = 0.52
TBASE = V((-0.80, 0, 0.68))
TELA, BULB, STING = -45, 0.38, 0.36
TP = [TBASE]
for a_ in TA:
    TP.append(TP[-1] + D2(a_) * TL)
TBULB = TP[5] + D2(TELA) * BULB
TMID = TBULB + D2(-68) * STING * 0.5
TTIP = TMID + D2(-92) * STING * 0.5
TAILB = ['tail1', 'tail2', 'tail3', 'tail4', 'tail5', 'sting']
_sd = TTIP - TP[5]
STING_A, STING_L = atan2(_sd.z, _sd.x) * 180 / pi, _sd.length
REST_A = TA + [STING_A]

def build_tail(b):
    b.side = 1
    b.blob(TBASE + V((0.06, 0, -0.04)), (0.12, 0, 0.04), 0.26, 0.23, 'body', mix(DKB, BRZ, 0.5))
    for i in range(5):
        nm = TAILB[i]
        bn(nm, TP[i], TP[i + 1], TAILB[i - 1] if i else 'body')
        d = D2(TA[i])
        outer = V((-d.z, 0, d.x))
        r = 0.245 - 0.014 * i
        keys = [(0, (r * 0.72, r * 0.72)), (0.2, (r * 0.98, r * 0.95)), (0.75, (r * 1.08, r * 1.02)), (1, (r * 0.78, r * 0.78))]

        def tcol(t, th, co, outer=outer, i=i):
            c = mix(mix(PAT, BRZ, 0.3), BRZ, max(ss(0.5, 1.0, t), ss(0.22, 0.0, t) * 0.7))
            c = mix(c, PAT_L, 0.3 * ss(0.3, 1.0, abs(cos(th))))
            return mix(c, mix(DKB, BRZ, 0.4), 0.6 * ss(0.3, 1.0, -sin(th)))
        b.seg(TP[i], TP[i + 1], keys, 10, nm, tcol, up=outer, e=2.8, n=16,
              mod=lambda t, th: 1 + 0.05 * ss(0.8, 1.0, sin(th)))
        b.blob(TP[i + 1], d * 0.07, 0.14, 0.14, TAILB[i + 1], LIME, mat=GLOW, n=12)   # glowing joint
        for s in (1, -1):
            b.side = s
            p = TP[i].lerp(TP[i + 1], 0.74)
            b.spine(p + outer * r * 0.8 + V((0, 0.075, 0)), p + outer * (r + 0.12) + d * 0.07 + V((0, 0.10, 0)), 0.06, nm,
                    c0=BRZ, c1=BRZ_L)
            b.spine(p + V((0, r * 0.9, 0)), p + V((0, r + 0.10, 0)) + d * 0.08, 0.05, nm, c0=BRZ, c1=BRZ_L)
            if i % 2 == 0:
                q = TP[i].lerp(TP[i + 1], 0.42)
                b.spot(q + V((0, r * 1.0, 0)) + outer * r * 0.25, V((0, 1, 0)) + outer * 0.3, 0.034, nm)
        b.side = 1
    bn('sting', TP[5], TTIP, 'tail5')
    d = D2(TELA)
    outer = V((-d.z, 0, d.x))
    b.tube([TP[5] + d * 0.04, TP[5] + d * 0.15, TP[5] + d * 0.27, TBULB + d * 0.02],
           [(0.12, 0.12), (0.20, 0.21), (0.18, 0.19), (0.08, 0.085)], 'sting',
           lambda t, th, co: mix(mix(PAT, BRZ, ss(0.3, 0.9, t)), mix(DKB, BRZ, 0.4), 0.5 * ss(0.3, 1.0, -sin(th))),
           up=outer, k=12, n=14, e=2.3)
    b.tube([TBULB - d * 0.02, TMID, TTIP], [0.085, 0.055, 0.005], 'sting', lambda t, th, co: mix(JNT, CLAW, ss(0.0, 0.6, t)),
           up=outer, k=12, n=10, capk=2.0, mat=HORN)
    for s in (1, -1):
        b.side = s
        b.spot(TP[5] + d * 0.17 + V((0, 0.195, 0)), (0, 1, 0), 0.04, 'sting')
        b.tube([TP[5] + d * 0.20 + V((0, 0.15, 0)) - outer * 0.13, TBULB + V((0, 0.06, 0)) - outer * 0.03, TMID + V((0, 0.035, 0))],
               [0.014, 0.012, 0.008], 'sting', LIME, n=6, k=8, mat=GLOW)     # venom vein
        p = TP[5] + d * 0.16
        b.spine(p + outer * 0.17 + V((0, 0.06, 0)), p + outer * 0.34 + d * 0.04 + V((0, 0.09, 0)), 0.04, 'sting', c0=BRZ, c1=BRZ_L)
    b.side = 1

# ------------------------------------------------------------------ pedipalps (claws)
SH, EL, WR = V((0.86, 0.32, 0.44)), V((1.12, 0.86, 0.54)), V((1.55, 0.82, 0.46))
HE = V((2.12, 0.66, 0.40))
FB, FT = V((2.04, 0.88, 0.40)), V((2.74, 0.62, 0.34))

def build_claw(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ar, fo, ha, fi = 'parm' + sfx, 'pfore' + sfx, 'phand' + sfx, 'pfing' + sfx
    bn(ar, SH, EL, 'body', s); bn(fo, EL, WR, ar, s); bn(ha, WR, HE, fo, s); bn(fi, FB, FT, ha, s)
    b.blob(SH, (0.05, 0.05, 0), 0.11, 0.11, 'body', JNT)
    b.seg(SH, EL, [(0, (0.10, 0.10)), (0.4, (0.16, 0.145)), (0.85, (0.135, 0.125)), (1, (0.11, 0.11))], 10, ar, plate, e=2.6, n=12)
    b.blob(EL, (0.04, 0, 0), 0.125, 0.125, fo, JNT)
    b.seg(EL, WR, [(0, (0.11, 0.11)), (0.35, (0.21, 0.18)), (0.8, (0.18, 0.155)), (1, (0.12, 0.115))], 10, fo, plate, e=2.7, n=14)
    b.spine(EL.lerp(WR, 0.35) + V((0, 0.18, 0.05)), EL.lerp(WR, 0.4) + V((0.02, 0.34, 0.12)), 0.045, fo, c0=BRZ, c1=BRZ_L)
    b.spine(EL.lerp(WR, 0.7) + V((0, 0.15, 0.05)), EL.lerp(WR, 0.75) + V((0.03, 0.29, 0.10)), 0.04, fo, c0=BRZ, c1=BRZ_L)
    b.spot(EL.lerp(WR, 0.45) + V((0, 0.0, 0.18)), (0, 0.1, 1), 0.04, fo)
    b.blob(WR, (0.05, 0, 0), 0.125, 0.115, ha, JNT)
    # the hand: a broad flat bulb
    b.tube([WR + V((0.02, 0, 0)), WR.lerp(HE, 0.3), WR.lerp(HE, 0.7), HE],
           [(0.13, 0.11), (0.35, 0.22), (0.37, 0.225), (0.26, 0.15)], ha,
           lambda t, th, co: mix(plate(t * 0.8, th, co), mix(DKB, BRZ, 0.5), 0.6 * ss(0.2, 0.9, -sin(th))), k=14, n=20, e=2.5)
    b.tube([WR.lerp(HE, 0.12) + Z * 0.19, WR.lerp(HE, 0.5) + Z * 0.235, WR.lerp(HE, 0.92) + Z * 0.17],
           [(0.12, 0.02), (0.26, 0.04), (0.16, 0.02)], ha, rim(PAT, BRZ_L, 0.5), k=9, n=14, e=2.7, bend=-0.2, capk=1.5)
    b.spot(WR.lerp(HE, 0.5) + V((0, 0.02, 0.27)), (0, 0, 1), 0.055, ha)
    b.spot(WR.lerp(HE, 0.75) + V((0, 0.2, 0.2)), (0, 0.5, 1), 0.03, ha)
    for t, ln in ((0.3, 0.13), (0.62, 0.11)):
        p = WR.lerp(HE, t) + V((0, 0.33, 0.04))
        b.spine(p, p + V((0.04, ln, 0.07)), 0.04, ha, c0=BRZ, c1=BRZ_L)
    fcol = lambda t, th, co: mix(mix(BRZ, CLAW, ss(0.0, 0.35, t)), DKB, 0.4 * ss(0.2, 1.0, -sin(th)))
    # fixed finger (inner) and movable finger (outer), toothed on the edges that meet
    fpath = [V((2.02, 0.50, 0.40)), V((2.38, 0.40, 0.37)), V((2.62, 0.43, 0.35)), V((2.74, 0.52, 0.34))]
    b.tube(fpath, [(0.15, 0.125), (0.11, 0.085), (0.06, 0.05), (0.006, 0.006)], ha, fcol, k=14, n=12, e=2.2, capk=2.0, mat=HORN)
    mpath = [FB - V((0.04, 0, 0)), V((2.38, 0.92, 0.37)), V((2.62, 0.80, 0.35)), FT]
    b.tube(mpath, [(0.125, 0.115), (0.10, 0.08), (0.06, 0.05), (0.006, 0.006)], fi, fcol, k=14, n=12, e=2.2, capk=2.0, mat=HORN)
    b.blob(FB, (0.04, 0, 0), 0.12, 0.12, ha, JNT)
    for path, sg, bn_ in ((fpath, 1, ha), (mpath, -1, fi)):
        fine = cr(path, 51)
        for t in (0.22, 0.4, 0.58, 0.74):
            p = fine[int(t * 50)] + V((0, sg * 0.08 * (1 - 0.5 * t), 0))
            b.spine(p, p + V((0.03, sg * 0.075 * (1 - 0.4 * t), 0)), 0.03, bn_, c0=CLAW, c1=TAN)

# ------------------------------------------------------------------ eight walking legs
LEGS = {'1': dict(hip=V((0.48, 0.38, 0.40)), ankle=V((0.78, 1.18, 0.05)), L1=0.62, L2=0.86, lift=0.13),
        '2': dict(hip=V((0.18, 0.44, 0.40)), ankle=V((0.22, 1.32, 0.05)), L1=0.62, L2=0.86, lift=0.13),
        '3': dict(hip=V((-0.14, 0.44, 0.40)), ankle=V((-0.42, 1.32, 0.05)), L1=0.62, L2=0.86, lift=0.13),
        '4': dict(hip=V((-0.46, 0.38, 0.40)), ankle=V((-1.05, 1.14, 0.05)), L1=0.68, L2=0.95, lift=0.14)}
TARSUS, TOE_DROP = 0.24, asin(0.035 / 0.24)
POLE = V((0, 0.25, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = ('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bn(fe, H, K, 'body', s); bn(ti, K, A, fe, s); bn(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = 1.95
    b.tube([(H.x, 0.18, 0.42), H], [0.16, 0.12], 'body', lambda t, th, co: mix(DKB, JNT, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.08, 0.10, 0.10, fe, JNT, up=nrm)

    def fcol(t, th, co):
        c = mix(mix(DKB, BRZ, 0.6), mix(PAT, PAT_L, 0.3), ss(-0.3, 1.0, (co - H.lerp(K, t)).normalized().z))
        return mix(c, JNT, max(ss(0.08, 0.0, t), ss(0.9, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.3, (0.078 * sc, 0.072 * sc)), (0.85, (0.062 * sc, 0.058 * sc)),
                 (1, (0.064 * sc, 0.06 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.5)
    b.blob(K, (K - H).normalized() * 0.05, 0.056 * sc, 0.056 * sc, ti, JNT, up=nrm)
    # tibia: a thick plated half, a joint ring, then a thinner half
    tk = [(0, (0.054 * sc,) * 2), (0.2, (0.066 * sc,) * 2), (0.5, (0.056 * sc,) * 2), (0.56, (0.064 * sc,) * 2),
          (0.64, (0.042 * sc,) * 2), (0.93, (0.034 * sc,) * 2), (1, (0.042 * sc,) * 2)]
    b.seg(K, A, tk, 22, ti, lambda t, th, co: mix(mix(mix(PAT, BRZ, 0.35 + 0.4 * t), PAT_L, 0.2 * ss(0.3, 0.0, t)), JNT,
                                                  max(ss(0.5, 0.57, t) * ss(0.66, 0.58, t), ss(0.9, 1.0, t))),
          up=nrm, n=10, e=2.4)
    td = (A - K).normalized()
    back = nrm.cross(td)
    p = K.lerp(A, 0.56)
    for d_ in (-back, back * 0.3 + nrm, back * 0.3 - nrm):
        d_ = d_.normalized()
        b.spine(p + d_ * 0.05 * sc, p + d_ * 0.13 + td * 0.09, 0.024, ti, c0=BRZ, c1=BRZ_L)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.52, 0.058), (0.46, 1.0, 0.048)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.65, r], ta, lambda t, th, co: mix(mix(DKB, JNT, 0.5), JNT, t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg in (1, -1):
        b.spine(T - d * 0.02, T + d * 0.14 - Z * 0.012 + sd * sg * 0.07, 0.024, ta, c0=JNT, c1=TAN,
                mid=T + d * 0.07 + Z * 0.045 + sd * sg * 0.035)

def build(b):
    build_body(b)
    build_head(b)
    build_tail(b)
    for s in (1, -1):
        build_claw(b, s)
    for s in (1, -1):
        for kind in '1234':
            build_leg(b, s, kind)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth (world units)
MOUND_C, MOUND_R, MOUND_H = V((0.12, 0, 0)), (1.25, 1.05), 0.33
CLODS = ['clod1', 'clod2', 'clod3', 'clod4']

def build_burrow(b):
    """The mound the scorpion lies in and four clods it throws up, on bones of their own (hidden outside the mode)."""
    with extras(b):
        mound(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, k=1 / SC, rough=1.0, lumps=13, pebbles=10)
        clods(b, CLODS, MOUND_C, 1.0, 0.085, EARTH, k=1 / SC, rough=1.0)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 20, 24
STRIDE, DUTY = 0.36, 0.62
# two alternating sets of four: L1 R2 L3 R4, then R1 L2 R3 L4, each set rippling from front to back
PHASE = {(kind, s): (0.0 if (i % 2 == 0) == (s > 0) else 0.5) + 0.03 * i for i, kind in enumerate('1234') for s in (1, -1)}

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s))
    return out

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(1.6) * sin(w)
    fk = {'body': (Rz(yaw) @ Rx(d(1.4) * sin(w + 0.5)) @ Ry(d(0.8) * sin(2 * w)), (0, 0.010 * sin(w), 0.012 * cos(2 * w + 0.6)))}
    for i in range(5):   # the tail sways as a wave running up to the sting
        fk[TAILB[i]] = (Rz(d(1.8) * sin(w - 0.55 * i - 0.6)) @ Ry(d(1.4) * sin(2 * w - 0.6 * i - 0.4)),)
    fk['sting'] = (Ry(d(5.0) * sin(2 * w - 3.4)) @ Rz(d(2.0) * sin(w - 3.4)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['parm' + sfx] = (Rz(s * d(3.0) * sin(w + o)) @ Ry(d(2.5) * sin(w + o + 0.9)),)
        fk['pfore' + sfx] = (Rz(s * d(2.5) * sin(w + o + 0.8)),)
        fk['phand' + sfx] = (Ry(d(3.0) * sin(w + o + 1.7)),)
        fk['pfing' + sfx] = (Rz(s * d(7.0) * (0.5 + 0.5 * sin(2 * w + o))),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

# Attack: the tail is keyed by the world direction of each segment (degrees from +X toward +Z)
WIND = [128, 112, 92, 68, 40, STING_A + 38]
STRIKE_SHAPE = [50, 15, -10, -30, -45, -74]
F_WIND, F_HIT, F_HOLD = 6.0, 9.5, 13.0
PITCH = [(F_WIND, -5, 's'), (F_HIT, 9, 'i'), (F_HOLD, 7, 'o')]
BODY_X = [(F_WIND, -0.08, 's'), (F_HIT, 0.06, 'i'), (F_HOLD, 0.04, 'o')]
BODY_Z = [(F_WIND, 0.03, 's'), (F_HIT, -0.05, 'i'), (F_HOLD, -0.04, 'o')]
STRETCH = 0.30

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def tail_tip(angles, pitch, off, stretch):
    """World position of the sting's tip for segment directions `angles`, body pitch (degrees, nose down) and offset."""
    p, r = radians(pitch), TBASE - BPIV
    q = (BPIV + V((r.x * cos(p) + r.z * sin(p), 0, -r.x * sin(p) + r.z * cos(p)))) * SC + V(off)
    for a in angles[:5]:
        q = q + D2(a) * TL * SC
    return q + D2(angles[5]) * STING_L * (1 + stretch) * SC

def solve_strike():
    """Tilts the strike shape as a whole until the stretched sting's tip is just in the ground."""
    lo, hi = -40.0, 40.0
    for _ in range(40):
        m = (lo + hi) / 2
        z = tail_tip([a + m for a in STRIKE_SHAPE], PITCH[1][1], (BODY_X[1][1], 0, BODY_Z[1][1]), STRETCH).z
        lo, hi = (m, hi) if z < -0.03 else (lo, m)
    return [a + lo for a in STRIKE_SHAPE]

STRIKE = solve_strike()
HIT = tail_tip(STRIKE, PITCH[1][1], (BODY_X[1][1], 0, BODY_Z[1][1]), STRETCH)
print('UNIT strike angles', [round(a) for a in STRIKE], 'tip', [round(x, 2) for x in HIT], flush=True)

def attack(f):
    """Subterranean Spines: the tail rears up and back while the claws spread (frames 0-6), whips down over the
    head and stabs the ground in front (hit at 9.5), holds while the spikes run forward, and returns to rest at 24."""
    d = radians
    pitch = ac(PITCH, f)
    fk = {'body': (Ry(d(pitch)), (ac(BODY_X, f), 0, ac(BODY_Z, f)))}
    prev = -pitch
    for i, nm in enumerate(TAILB):
        r, lag = REST_A[i], 0.12 * i
        a = curve([(0, r, 's'), (F_WIND, WIND[i], 's'), (F_HIT, STRIKE[i], 'i'), (F_HOLD, STRIKE[i] + (2 if i < 5 else -3), 'o'),
                   (18.5, (r + WIND[i]) / 2, 's'), (ATTACK_FRAMES, r, 's')], f - (lag if f < F_HIT else 0))
        fk[nm] = (Ry(-d((a - r) - prev)),)
        prev = a - r
    scales = {'sting': 1 + ac([(7.5, 0.0, 's'), (F_HIT, STRETCH, 'i'), (F_HOLD, STRETCH * 0.8, 's'), (16, 0.0, 's')], f)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['parm' + sfx] = (Rz(s * d(ac([(F_WIND, 20, 's'), (F_HIT, 12, 'i'), (F_HOLD, 10, 'o')], f))) @ Ry(-d(pitch * 0.9)),)
        fk['pfore' + sfx] = (Rz(s * d(ac([(F_WIND, 8, 's'), (F_HIT, -4, 'i'), (F_HOLD, -2, 'o')], f))),)
        fk['phand' + sfx] = (Ry(d(ac([(F_WIND, -10, 's'), (F_HIT, 4, 'i'), (F_HOLD, 2, 'o')], f))),)
        fk['pfing' + sfx] = (Rz(s * d(ac([(F_WIND, 26, 's'), (F_HIT, -7, 'i'), (F_HOLD, -5, 'o'), (17, 8, 's')], f))),)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (0.12, 1.0, 0.18)
NSPIKE, SPIKE_DX, SPIKE_T0, SPIKE_DT, SPIKE_SWEEP = 6, 0.18, F_HIT + 1.5, 1.0, 1.5

def spike(i, plane, x0=None, t0=SPIKE_T0):
    """A spike bursting from the ground as a ribbon: the outer point runs up one flank to the apex and down the
    other while the inner point crosses the base, so the ribbon between them fills a pointed blade."""
    x = (HIT.x + 0.15 if x0 is None else x0) + SPIKE_DX * i
    h, wd = 0.50 + 0.07 * i, 0.30 + 0.02 * i
    f0 = t0 + SPIKE_DT * i
    ax = V((0.6, 0.8, 0)) if plane == 0 else V((0.8, -0.6, 0))
    side = 0.07 if i % 2 == 0 else -0.07

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / SPIKE_SWEEP))
        c = V((x, side, 0.02))
        apex = c + V((0.08 * h, 0, h))
        outer = c.lerp(apex, 1 - abs(2 * u - 1)) + ax * (u - 0.5) * wd * 0.3
        return c + ax * (u - 0.5) * wd, outer
    return dict(seg=seg, window=(f0, f0 + SPIKE_SWEEP), reach=1.0, fade=9.0, sparks=0.14, spark_size=1.4)

def crack(f):
    """The glowing line that runs along the ground ahead of the spikes."""
    u = max(0.0, min(1.0, (f - (F_HIT + 1.0)) / (SPIKE_DT * NSPIKE)))
    x = HIT.x + (0.3 + SPIKE_DX * NSPIKE) * u
    return V((x, -0.075, 0.015)), V((x, 0.075, 0.015))

FX = dict(clip='Attack', color=FXC,
          trails=[dict(bone='sting', window=(F_WIND + 2.0, F_HIT + 1.5), reach=0.75),
                  dict(seg=crack, window=(F_HIT + 1.0, F_HIT + 1.0 + SPIKE_DT * NSPIKE), reach=1.0, fade=6.0, sparks=0.05)]
          + [spike(i, p) for i in range(NSPIKE) for p in (0, 1)])

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one also blooms the emissive orange cracks
    between the back plates and washes the back out to yellow in the attack clip."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = green_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the body rises a little, the tail sways as a
    slow wave, the pincers open and close once."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.7) * sin(w)), (0, 0, 0.012 * sin(w)))}
    for i in range(5):
        fk[TAILB[i]] = (Rz(d(1.6) * osc(w, 0.5 * i + 0.3)) @ Ry(d(1.2) * osc(w, 0.6 * i + 0.9)),)
    fk['sting'] = (Ry(d(4.0) * osc(2 * w, 1.0)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.8
        fk['parm' + sfx] = (Rz(s * d(2.2) * osc(w, o)),)
        fk['pfore' + sfx] = (Rz(s * d(1.5) * osc(w, o + 0.7)),)
        fk['phand' + sfx] = (Ry(d(1.5) * osc(w, o + 1.2)),)
        fk['pfing' + sfx] = (Rz(s * d(7.0) * (0.5 - 0.5 * cos(w + (0 if s > 0 else 0)))),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower, nose down, so that legs, pincers and
# head are below the ground and only the back plates and the tail stand out of the mound.
SINK, NOSE = 0.45, 6.0
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((0.45 * cos(a), 0.40 * sin(a), 0.10)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, fwd=0.0, curl=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes legs and pincers
    dig with phase w; lift, fwd, yaw (degrees) and pitch (degrees) move the body on top; curl (degrees) bends
    each tail segment forward."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Ry(d(NOSE * u + pitch)), (fwd, 0, lift - SINK * u))}
    for i, nm in enumerate(TAILB):
        fk[nm] = (Ry(d((5.0 * u if 0 < i < 4 else -NOSE * u if i == 0 else 0.0) + curl)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        dig = churn * sin(w + o)
        fk['parm' + sfx] = (Rz(-s * d(22 * u + 14 * dig)) @ Ry(d(10 * u + 8 * churn * cos(w + o))),)
        fk['pfore' + sfx] = (Rz(-s * d(10 * u + 8 * dig)),)
        fk['phand' + sfx] = (Ry(d(6 * u)),)
        fk['pfing' + sfx] = (Rz(s * d(10 * churn * (0.5 + 0.5 * sin(2 * w + o)))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.35 * u   # the feet fold in under the body
        off = V((pull.x, pull.y, -0.80 * u)) + churn * V((0.11 * sin(ph), 0, 0.10 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

def earth(fk, scales, grow, height=None):
    """Keys the mound: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the scorpion braces, digs with legs and pincers and sinks, shaking, while the mound
    grows and four clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(4, 0, 's'), (28, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (22, 1, 's'), (31, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.05, 's'), (12, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.5 * churn * sin(2 * pi * f / 5),
                                curl=curve([(0, 0, 's'), (5, -4, 's'), (20, 2, 's'), (32, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (26, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5 + 4.5 * i, 9, CLOD_FROM[i], apex=0.55 + 0.1 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the back heaves slowly under the earth and the tail tip sways."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.012 * sin(w), pitch=0.5 * sin(w))
    d = radians
    for i in range(1, 5):
        fk[TAILB[i]] = (fk[TAILB[i]][0] @ Rz(d(1.4) * osc(w, 0.5 * i)) @ Ry(d(1.0) * osc(w, 0.6 * i + 0.8)),)
    fk['sting'] = (Ry(d(5.0) * osc(2 * w, 1.0)),)
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

# BurrowedAttack: only the tail stands out of the heap, so the tail strikes, keyed like the default Attack by the
# world direction of each segment, from the burrowed pose (body SINK lower and NOSE down, segments 1 to 3 curled).
BA_WIND, BA_HIT, BA_HOLD = 5.0, 8.0, 13.5
BREST = [REST_A[i] - (0, 5, 10, 15, 15, 15)[i] for i in range(6)]
BWIND = [132, 118, 100, 78, 52, STING_A + 50]
BA_PITCH, BA_FWD, BA_LIFT = 4.0, 0.08, 0.07

def solve_bstrike():
    """Tilts the strike shape until the stretched sting's tip is just in the ground, for the buried body."""
    lo, hi = -40.0, 40.0
    off = (BA_FWD, 0, BA_LIFT - SINK)
    for _ in range(40):
        m = (lo + hi) / 2
        lo, hi = (m, hi) if tail_tip([a + m for a in STRIKE_SHAPE], NOSE + BA_PITCH, off, STRETCH).z < -0.03 else (lo, m)
    ang = [a + lo for a in STRIKE_SHAPE]
    return ang, tail_tip(ang, NOSE + BA_PITCH, off, STRETCH)

BSTRIKE, BHIT = solve_bstrike()
print('UNIT burrowed strike angles', [round(a) for a in BSTRIKE], 'tip', [round(x, 2) for x in BHIT], flush=True)

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the tail rears up and back out of the heap (frames 0-5), whips down over the
    buried body and stabs the ground at the heap's front edge (hit at 8, held to 13.5) while the body jolts so that
    the heap heaves and two clods jump; the spines that burst from the ground ahead are the strike effect."""
    d = radians
    pitch = bc([(BA_WIND, -3, 's'), (BA_HIT, BA_PITCH, 'i'), (BA_HOLD, BA_PITCH * 0.7, 'o')], f)
    fk, foot, scales = burrowed(1.0, lift=bc([(BA_WIND, -0.03, 's'), (BA_HIT, BA_LIFT, 'i'), (BA_HOLD, BA_LIFT * 0.7, 'o')], f),
                                fwd=bc([(BA_WIND, -0.05, 's'), (BA_HIT, BA_FWD, 'i'), (BA_HOLD, BA_FWD * 0.7, 'o')], f), pitch=pitch)
    prev = -(NOSE + pitch)
    for i, nm in enumerate(TAILB):
        r = BREST[i]
        a = curve([(0, r, 's'), (BA_WIND, BWIND[i], 's'), (BA_HIT, BSTRIKE[i], 'i'), (BA_HOLD, BSTRIKE[i] + (2 if i < 5 else -3), 'o'),
                   (19, (r + BWIND[i]) / 2, 's'), (BATTACK_FRAMES, r, 's')], f - (0.12 * i if f < BA_HIT else 0))
        fk[nm] = (Ry(-d((a - REST_A[i]) - prev)),)
        prev = a - REST_A[i]
    scales['sting'] = 1 + bc([(6.2, 0.0, 's'), (BA_HIT, STRETCH, 'i'), (BA_HOLD, STRETCH * 0.8, 's'), (16.5, 0.0, 's')], f)
    earth(fk, scales, 1.0 + bc([(BA_HIT, 0.05, 'i'), (12, 0.02, 'o')], f), 1.0 + bc([(BA_WIND, -0.06, 's'), (BA_HIT + 0.5, 0.28, 'i'), (13, 0.06, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BA_HIT - 0.5 + i if i in (0, 3) else -99, 8, CLOD_FROM[i], apex=0.36)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the scorpion pushes itself up with churning legs and
    shakes while the earth is thrown off in two rounds of clods and the rest crumbles into the ground under it
    (`sink_pose`: no frame in which a visible heap vanishes); it settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (17, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (22, 0, 's')], f)
    shake = curve([(8, 0, 's'), (13, 1, 's'), (19, 1, 's'), (26, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.05, 's'), (17, 0.08, 's'), (24, -0.015, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=5.0 * shake * sin(2 * pi * f / 4),
                                curl=curve([(0, 0, 's'), (10, 5, 's'), (20, -3, 's'), (LEAVE_FRAMES, 0, 's')], f))
    if f < LEAVE_SINK[0]:
        earth(fk, scales, 1.0, curve([(0, 1, 's'), (2.5, 1.25, 's'), (LEAVE_SINK[0], 1, 's')], f))
    else:
        sink_pose(fk, scales, 'mound', curve([(LEAVE_SINK[0], 0, 's'), (LEAVE_SINK[1], 1, 's')], f))
    for i, nm in enumerate(CLODS):
        first, again = 2 + 1.5 * i, 12.5 + 1.5 * i
        if f < again:
            clod_pose(fk, scales, nm, f, first, 9, CLOD_FROM[i], apex=0.7 - 0.1 * (i % 2))
        else:
            clod_pose(fk, scales, nm, f, again, 8, CLOD_FROM[(i + 2) % 4] + V((0, 0, 0.25)), apex=0.45 + 0.1 * (i % 2))
    return fk, foot, scales

LEAVE_SINK = (6.0, 22.0)   # frames over which the heap crumbles into the ground

BFX = dict(clip='BurrowedAttack', color=FXC,
           trails=[dict(seg=lambda f: (V((BHIT.x + SPIKE_DX * NSPIKE * max(0.0, min(1.0, (f - BA_HIT - 1) / (SPIKE_DT * NSPIKE))), -0.075, 0.015)),
                                       V((BHIT.x + SPIKE_DX * NSPIKE * max(0.0, min(1.0, (f - BA_HIT - 1) / (SPIKE_DT * NSPIKE))), 0.075, 0.015))),
                        window=(BA_HIT + 1.0, BA_HIT + 1.0 + SPIKE_DT * NSPIKE), reach=1.0, fade=6.0, sparks=0.05)]
           + [spike(i, p, x0=BHIT.x + 0.15, t0=BA_HIT + 1.5) for i in range(NSPIKE) for p in (0, 1)])

UNIT = dict(
    slug='burrow_scorpion',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/burrow_scorpion_idle.png',
    describe='a giant armoured scorpion with eight legs, two big pincers and a segmented tail curled forward over its back',
    paint_style='weathered bronze-brown chitin plates with teal-green patina, orange glowing cracks between the back plates, glowing lime-green spots and slime drips, dark brown claws.',
    build=build,
    materials=MATS,
    frame=((0.42, 0, 0.905), 3.28),   # the bounds before the mound was added, so every picture keeps its framing
    limb_bones=('l1', 'l2', 'l3', 'l4', 'parm', 'pfore', 'phand', 'pfing'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[FX, BFX],
)
run(UNIT, __file__)
