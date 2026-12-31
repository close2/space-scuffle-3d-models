"""Razor Mantis (sylvan_swarm): the reference unit of the kit. Run: ../kit/unit.sh razor_mantis stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ parts
# Proportions follow the three orthographic views in flow/sheet_{side,top,front}.png.
A0, A1 = V((-0.26, 0, 0.86)), V((-1.20, 0, 0.93))
N0, N1 = V((0.24, 0, 0.98)), V((0.86, 0, 1.48))
ARAD = [(0, (0.17, 0.17)), (0.35, (0.30, 0.26)), (0.7, (0.26, 0.21)), (1, (0.08, 0.07))]

def apos(t):
    p = A0.lerp(A1, t)
    p.z += 0.03 * sin(pi * t)
    return p

def arad(t):
    return keyed(ARAD, t)

def belly_if(lim):
    return lambda t, th: BELLYM if sin(th) < lim else CHITIN

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.2, 0, 0.84), (0.15, 0, 0.88), 'root')
    bone('abd1', A0, apos(0.5), 'body')
    bone('abd2', apos(0.5), A1, 'abd1')
    b.blob((0.02, 0, 0.84), (0.33, 0, 0.03), 0.19, 0.17, 'body',
           lambda t, th, co: mix(mix(BROWN, OLIVE, 0.3), GREEN, ss(-0.3, 0.3, sin(th))), e=2.4, n=16, k=10,
           mat=belly_if(-0.45))
    # mesonotum: two overlapping back plates with a light rim
    for x0, x1, w in ((-0.30, 0.02, 0.16), (-0.04, 0.27, 0.18)):
        b.tube([(x0, 0, 0.985), ((x0 + x1) / 2, 0, 1.012), (x1, 0, 1.0)], [(w * 0.7, 0.02), (w, 0.032), (w * 0.75, 0.024)],
               'body', rim(GREEN_D, GREEN_L), k=8, e=2.6, bend=-0.22, n=14)
    # side plates above the hips
    for s in (1, -1):
        b.side = s
        for x in (0.15, -0.16):
            b.blob((x, 0.175, 0.83), (0.12, 0, 0.02), 0.035, 0.085, 'body', rim(GREEN, GREEN_L, 0.5), up=(0, 0.3, 1), e=2.6)
    b.side = 1

    def aw(t, co):
        w = ss(0.38, 0.62, (A0.x - co.x) / (A0.x - A1.x))
        return [('abd1', 1 - w), ('abd2', w)]
    nseg = 6
    for i in range(nseg):
        t0, t1 = i / nseg, min((i + 1) / nseg + 0.035, 1.0)
        ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
        # each tergite swells toward its rear lip, then tucks in under the next one
        rad = [arad(t) * (1.0 + 0.07 * sin(pi * 0.5 * j / 6) ** 2 - (0.05 if j == 6 else 0)) for j, t in enumerate(ts)]

        def col(t, th, co):
            top = mix(mix(GREEN_D, GREEN, 0.6 + 0.4 * t), GREEN_L, ss(0.78, 0.97, t) * 0.8)
            top = mix(top, TEAL, 0.25 * ss(0.5, 1.0, sin(th)))
            bot = mix(BELLY, BROWN, ss(0.55, 1.0, t))
            return mix(bot, top, ss(-0.3, 0.0, sin(th)))
        b.tube([apos(t) for t in ts], rad, aw, col, n=20, e=2.25, capk=0.2, mat=belly_if(-0.15),
               mod=lambda t, th: 1 + 0.05 * abs(cos(th)) ** 8)
    for s in (1, -1):
        b.side = s
        tip = apos(0.96)
        b.spine(tip + V((0, 0.035, 0.03)), tip + V((-0.20, 0.08, 0.11)), 0.04, 'abd2', mid=tip + V((-0.09, 0.07, 0.04)))
        b.spine(tip + V((0, 0.045, -0.02)), tip + V((-0.14, 0.10, -0.01)), 0.03, 'abd2')
        for t in (0.88,):
            r = arad(t)
            base = apos(t) + V((0, r[0] * 0.5, r[1] * 0.86))
            b.spine(base, base + V((-0.10, 0.03, 0.09)), 0.028, 'abd2')
        for t, f in ((0.2, 0.7), (0.42, 0.78), (0.62, 0.72)):
            r = arad(t)
            b.spot(apos(t) + V((0, r[0] * f, r[1] * sqrt(1 - f * f) * 0.98)), (0, f / r[0], sqrt(1 - f * f) / r[1]), 0.026, aw)
    b.side = 1

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    bone('wing' + sfx, (-0.05, 0.08, 1.0), (-0.5, 0.2, 1.25), 'body', s)
    # wing covers: leaf-shaped plates lying on the flank, pointed at the rear
    nrm = V((0, 0.8, 0.6))
    b.tube([(0.30, 0.07, 1.02), (0.04, 0.20, 0.975), (-0.40, 0.25, 0.84)],
           [(0.04, 0.012), (0.15, 0.018), (0.012, 0.008)], 'body',
           lambda t, th, co: mix(mix(GREEN, GREEN_L, 0.25), mix(GREEN_L, TAN, 0.35), ss(0.55, 0.97, abs(cos(th)))),
           up=nrm, k=12, bend=-0.14, capk=2.0, mat=LEAF, uv='leaf', n=10)
    b.spot((0.02, 0.235, 1.0), nrm, 0.022, 'body')
    b.spot((-0.16, 0.265, 0.95), nrm, 0.017, 'body')
    w = 'wing' + sfx
    up = (0.3, 0.8, 0.5)
    b.leaf((-0.04, 0.07, 1.0), (-0.58, 0.20, 1.30), 0.13, w, up, 5)
    b.leaf((-0.12, 0.12, 0.98), (-0.70, 0.33, 1.13), 0.11, w, up, 5)
    b.leaf((0.0, 0.05, 1.0), (-0.30, 0.10, 1.32), 0.085, w, up, 4)
    b.leaf((-0.16, 0.04, 1.0), (-0.62, 0.07, 1.17), 0.075, w, (0.2, 0.5, 0.85), 6)

def build_neck_head(b):
    b.side = 1
    nd = (N1 - N0).normalized()
    dors = V((-nd.z, 0, nd.x))
    bone('neck', N0, N1, 'body')
    bone('head', N1, (1.05, 0, 1.62), 'neck')
    # ribbed underside, smooth back
    b.tube([N0 - nd * 0.10, N0.lerp(N1, .5) + dors * 0.01, N1 + nd * 0.05],
           [(0.17, 0.16), (0.145, 0.14), (0.125, 0.115)], 'neck',
           lambda t, th, co: mix(mix(OLIVE, BROWN, 0.45 + 0.35 * sin(t * pi * 7) ** 2), GREEN, ss(-0.15, 0.4, sin(th))),
           up=dors, k=22, n=16, e=2.5,
           mod=lambda t, th: 1 + 0.07 * ss(0.1, -0.5, sin(th)) * sin(t * pi * 7) ** 2)
    # two pointed shield plates on the back, each with a raised inner plate
    for t0, t1, w in ((-0.08, 0.60, 0.22), (0.50, 1.06, 0.19)):
        pts = [N0.lerp(N1, t0 + (t1 - t0) * f) + dors * 0.125 for f in (0, .3, .7, 1)]
        b.tube(pts, [(w * 0.45, 0.02), (w, 0.04), (w * 0.9, 0.04), (w * 0.4, 0.02)], 'neck', rim(TEAL, GREEN_L, 0.6),
               up=dors, k=12, n=16, e=2.7, bend=-0.32, capk=1.6)
        pts = [N0.lerp(N1, t0 + (t1 - t0) * f) + dors * 0.15 for f in (0.12, .4, .7, 0.9)]
        b.tube(pts, [(w * 0.25, 0.012), (w * 0.6, 0.022), (w * 0.55, 0.022), (w * 0.2, 0.012)], 'neck',
               rim(mix(TEAL, GREEN_D, 0.5), TEAL, 0.5), up=dors, k=10, n=12, e=2.4, bend=-0.3, capk=1.6)
    for s in (1, -1):
        b.side = s
        for t, lat, r in ((0.08, 0.10, 0.024), (0.30, 0.11, 0.03), (0.66, 0.10, 0.024), (0.86, 0.09, 0.03)):
            w = 0.22 if t < 0.55 else 0.19
            drop = 0.32 * w * (lat / w) ** 2
            b.spot(N0.lerp(N1, t) + dors * (0.162 - drop) + V((0, lat, 0)), dors + V((0, 0.45, 0)), r, 'neck')
        sh = N1 + dors * 0.13
        b.leaf(sh + V((-0.02, 0.05, 0)), sh + V((-0.22, 0.11, 0.08)), 0.055, 'neck', (0.2, 0.6, 0.75), 5)
        b.leaf(sh + V((-0.05, 0.08, -0.03)), sh + V((-0.20, 0.20, -0.04)), 0.045, 'neck', (0.2, 0.5, 0.8), 4)
        b.leaf(sh + V((-0.08, 0.03, 0.0)), sh + V((-0.27, 0.05, 0.03)), 0.04, 'neck', (0.3, 0.3, 0.9), 5)
    b.side = 1
    # head: an inverted triangle from crown C to mouth M, face toward F
    C, M = V((1.0, 0, 1.79)), V((1.19, 0, 1.36))
    hd = (M - C).normalized()
    F = V((-hd.z, 0, hd.x))

    def hcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(0.0, 0.9, sin(th)) * 0.7)
        return mix(mix(GREEN_D, c, ss(0.0, 0.25, t)), OLIVE, ss(0.82, 1.0, t))
    b.tube([C, C.lerp(M, .2), C.lerp(M, .45), C.lerp(M, .75), M],
           [(0.12, 0.10), (0.195, 0.16), (0.185, 0.165), (0.11, 0.115), (0.06, 0.06)], 'head', hcol,
           up=F, k=14, n=18, e=2.2)
    # face plates: frons between the eyes, then clypeus and labrum stepping down to the mouth
    b.blob(C.lerp(M, 0.30) + F * 0.135, hd * 0.10, 0.075, 0.035, 'head', rim(GREEN_L, GREEN, 0.4), up=F, e=2.8, k=7)
    b.blob(C.lerp(M, 0.56) + F * 0.135, hd * 0.075, 0.085, 0.035, 'head', rim(GREEN, GREEN_L, 0.5), up=F, e=3.0, k=7)
    b.blob(C.lerp(M, 0.76) + F * 0.105, hd * 0.06, 0.065, 0.032, 'head', rim(GREEN_L, OLIVE, 0.5), up=F, e=3.0, k=7)
    b.blob(C.lerp(M, 0.92) + F * 0.065, hd * 0.05, 0.045, 0.03, 'head', mix(OLIVE, TAN, 0.4), up=F, e=3.0, k=7)
    b.blob(C + hd * 0.03 + F * 0.01, V((0, 0.10, 0)), 0.06, 0.05, 'head', GREEN_D, up=F, e=2.4, k=7)
    for s in (1, -1):
        b.side = s
        ec = C.lerp(M, 0.31) + F * 0.03 + V((0, 0.175, 0))
        b.blob(ec, hd * 0.17 + V((0, -0.05, 0)), 0.095, 0.15, 'head',
               lambda t, th, co: mix(L(1.0, 0.66, 0.10), L(0.80, 0.30, 0.03), ss(0.35, 1.0, abs(2 * t - 1))),
               up=F, n=20, k=14, mat=EYE)
        # eye socket rim
        b.blob(ec - F * 0.03 - V((0, 0.014, 0)), hd * 0.185 + V((0, -0.055, 0)), 0.09, 0.14, 'head', GREEN_D, up=F, n=16, k=10)
        b.spine(M + V((0, 0.045, 0)) - hd * 0.03 + F * 0.02, M + hd * 0.15 + F * 0.0 + V((0, 0.012, 0)), 0.028, 'head',
                c0=TAN, c1=BROWN, mid=M + hd * 0.06 + F * 0.04 + V((0, 0.07, 0)))
        b.tube([M - hd * 0.04 - F * 0.03 + V((0, 0.035, 0)), M + hd * 0.05 - F * 0.07 + V((0, 0.06, 0)),
                M + hd * 0.13 - F * 0.04 + V((0, 0.045, 0))], [0.014, 0.011, 0.007], 'head', OLIVE, n=6, k=6, mat=HORN)
        sfx = '.L' if s > 0 else '.R'
        P = [V((1.07, 0.07, 1.775)), V((1.17, 0.12, 2.0)), V((1.33, 0.17, 2.15)), V((1.53, 0.22, 2.21))]
        b.blob(P[0] - V((0.01, 0, 0.02)), (0, 0, 0.04), 0.035, 0.035, 'head', OLIVE, k=6, n=8)
        names = ['ant%d%s' % (i + 1, sfx) for i in range(3)]
        for i in range(3):
            bone(names[i], P[i], P[i + 1], names[i - 1] if i else 'head', s)

        def antw(t, co):
            u = min(t * 3, 2.999)
            i = int(u)
            f = u - i
            wn = ss(0.75, 1.0, f) * 0.5 if i < 2 else 0.0
            wp = ss(0.25, 0.0, f) * 0.5 if i > 0 else 0.0
            w = [(names[i], 1 - wn - wp)]
            if wn: w.append((names[i + 1], wn))
            if wp: w.append((names[i - 1], wp))
            return w
        beads = 20
        b.tube(P, [0.021, 0.016, 0.011, 0.006], antw,
               lambda t, th, co: mix(BROWN, mix(TAN, OLIVE, 0.4), sin(t * pi * beads) ** 2), n=6, up=(0, 1, 0),
               k=beads * 4 + 1, mod=lambda t, th: 0.72 + 0.5 * sin(t * pi * beads) ** 2, mat=HORN, S=0.2)
    b.side = 1

def build_foreleg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    SH, CE = V((0.74, 0.15, 1.30)), V((0.72, 0.30, 0.82))
    FE, TT = V((1.32, 0.46, 1.12)), V((0.96, 0.40, 0.42))
    cx, fe, ti = 'fcoxa' + sfx, 'ffemur' + sfx, 'ftibia' + sfx
    bone(cx, SH, CE, 'neck', s); bone(fe, CE, FE, cx, s); bone(ti, FE, TT, fe, s)
    base = mix(GREEN, GREEN_L, 0.55)
    b.blob(SH, (0, 0, 0.065), 0.06, 0.065, cx, KNOB)
    b.seg(SH, CE, [(0, (0.05, 0.065)), (0.25, (0.062, 0.085)), (0.8, (0.055, 0.07)), (1, (0.06, 0.075))], 10, cx,
          lambda t, th, co: mix(mix(base, GREEN_D, ss(0.3, -0.8, sin(th)) * 0.6), BROWN, ss(0.86, 1, t)),
          up=(1, 0, 0.05), e=3.0, n=14)
    for t in (0.3, 0.5, 0.7):
        p = SH.lerp(CE, t) + V((0.075, 0, 0))
        b.spine(p, p + V((0.07, 0.0, -0.03)), 0.016, cx)
    b.blob(CE, (0, 0, 0.06), 0.058, 0.058, fe, KNOB)
    fd = (FE - CE).normalized()
    upf = V((fd.z, 0, -fd.x)).normalized()  # lower edge of the femur plate
    fkeys = [(0, (0.048, 0.07)), (0.3, (0.066, 0.145)), (0.7, (0.058, 0.12)), (1, (0.046, 0.075))]

    def fcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(0.55, 1.0, abs(sin(th))) * 0.8)
        return mix(c, mix(BROWN, ORANGE, 0.35), ss(0.8, 1.0, sin(th)) * 0.85)
    b.seg(CE, FE, fkeys, 12, fe, fcol, up=upf, e=2.6, n=16)
    # raised inner plate on both faces
    b.seg(CE.lerp(FE, 0.12), CE.lerp(FE, 0.85), [(0, (0.06, 0.03)), (0.3, (0.082, 0.09)), (0.7, (0.073, 0.07)), (1, (0.05, 0.025))],
          9, fe, rim(mix(GREEN, GREEN_D, 0.45), GREEN, 0.3), up=upf, e=2.4, n=12)
    for t in (0.2, 0.36, 0.52, 0.68, 0.84):
        w = keyed(fkeys, t)[1]
        p = CE.lerp(FE, t) + upf * w * 0.9
        b.spine(p, p + upf * 0.14 * (1 - 0.35 * t) + fd * 0.07, 0.026, fe, mid=p + upf * 0.08 * (1 - 0.35 * t) + fd * 0.01)
    b.spot(CE.lerp(FE, 0.32) + V((0, 0.07, 0)), (0, 1, 0), 0.034, fe)
    b.spot(CE.lerp(FE, 0.58) + V((0, 0.066, 0)) - upf * 0.02, (0, 1, 0), 0.018, fe)
    b.blob(FE, fd * 0.05, 0.05, 0.06, ti, KNOB, up=upf)
    path = [FE, V((1.27, 0.455, 0.84)), V((1.14, 0.43, 0.58)), TT]
    upt = V((-0.89, 0, 0.46)).normalized()  # inner (cutting) edge, toward the femur
    trad = [(0.03, 0.065), (0.032, 0.082), (0.024, 0.06), (0.005, 0.008)]

    def tcol(t, th, co):
        c = mix(GREEN_L, GREEN, ss(-0.2, -1.0, sin(th)))
        c = mix(c, mix(ORANGE, BROWN, 0.35), ss(0.25, 0.85, sin(th)))
        return mix(c, TAN, ss(0.85, 1.0, t))
    b.tube(path, trad, ti, tcol, up=upt, k=18, e=1.55, capk=3.0, n=14,
           mat=lambda t, th: HORN if sin(th) > 0.5 or t > 0.9 else CHITIN)
    fine = cr(path, 101)
    for t in (0.14, 0.27, 0.40, 0.53, 0.66, 0.78):
        i = int(t * 100)
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        w = cr(trad, 101)[i][1]
        p = fine[i] + upt * w * 0.85
        b.spine(p, p + upt * 0.11 * (1 - 0.5 * t) + tg * 0.07, 0.024, ti, mid=p + upt * 0.07 * (1 - 0.5 * t) + tg * 0.015)
    # slime: a strand along the outer edge and drips from the tip
    b.tube([fine[30] - upt * 0.07, fine[55] - upt * 0.075 + V((0, 0.02, 0)), fine[78] - upt * 0.045, fine[94] - upt * 0.02],
           [0.007, 0.01, 0.008, 0.006], ti, LIME, n=6, k=10, mat=GLOW)
    for p, ln in ((TT, 0.09), (fine[80] - upt * 0.03, 0.05)):
        b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.006, 0.007, 0.014], ti, LIME, n=8, k=7, mat=GLOW, capk=1.0)

LEGS = {'m': dict(hip=V((0.14, 0.16, 0.74)), ankle=V((0.60, 0.95, 0.05)), L1=0.52, L2=0.84, lift=0.16),
        'h': dict(hip=V((-0.18, 0.16, 0.72)), ankle=V((-1.05, 0.95, 0.05)), L1=0.68, L2=1.06, lift=0.18)}
TARSUS, TOE_DROP = 0.27, asin(0.035 / 0.27)
POLE = V((0, 0.25, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = (kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = 1.2 if kind == 'm' else 1.35
    # coxa stub and hip ball
    b.tube([(H.x, 0.06, 0.80), H], [0.085, 0.065], 'body', lambda t, th, co: mix(OLIVE, BROWN, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.06, 0.06, 0.06, fe, KNOB, up=nrm)

    def fcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(-0.2, 1.0, (co - H.lerp(K, t)).normalized().z) * 0.9)
        return mix(c, BROWN, max(ss(0.07, 0.0, t), ss(0.9, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.25, (0.085 * sc, 0.074 * sc)), (0.85, (0.05 * sc, 0.048 * sc)),
                 (1, (0.058 * sc, 0.056 * sc))], 12, fe, fcol, up=nrm, n=12, e=1.75)
    if kind == 'h':
        b.spot(H.lerp(K, 0.3) + V((0, 0.03, 0.068)), (0, 0.4, 1), 0.024, fe)
    b.blob(K, (K - H).normalized() * 0.05, 0.047 * sc, 0.047 * sc, ti, KNOB, up=nrm)
    # tibia with a spurred node two thirds down
    tk = [(0, (0.05 * sc,) * 2), (0.5, (0.04 * sc,) * 2), (0.6, (0.054 * sc,) * 2), (0.68, (0.032 * sc,) * 2),
          (0.93, (0.028 * sc,) * 2), (1, (0.04 * sc,) * 2)]
    b.seg(K, A, tk, 22, ti, lambda t, th, co: mix(mix(mix(GREEN, GREEN_L, 0.3), OLIVE, t),
                                                  BROWN, max(ss(0.5, 0.6, t) * ss(0.72, 0.62, t), ss(0.88, 1.0, t))),
          up=nrm, n=10, e=1.8)
    td = (A - K).normalized()
    back = nrm.cross(td)
    for t, ln in ((0.14, 0.09), (0.34, 0.06)):
        p = K.lerp(A, t) - back * 0.035
        b.spine(p, p - back * ln + td * 0.05, 0.018, ti)
    p = K.lerp(A, 0.6)
    for d in (-back, nrm, -nrm):
        b.spine(p + d * 0.04, p + d * 0.12 + td * 0.07, 0.02, ti)
    for sg in (1, -1):
        p = K.lerp(A, 0.95)
        b.spine(p, p + nrm * sg * 0.07 + td * 0.06, 0.018, ti)
    # tarsus: three flaring segments and three claws
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.40, 0.034), (0.36, 0.72, 0.03), (0.68, 1.0, 0.027)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(OLIVE, BROWN, 0.3 + 0.7 * t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.14), (-1, 0.14), (0, 0.10)):
        b.spine(T - d * 0.02, T + d * ln - Z * 0.012 + sd * sg * 0.07, 0.018, ta, c0=BROWN, c1=TAN,
                mid=T + d * ln * 0.45 + Z * 0.04 + sd * sg * 0.035)


def build(b):
    build_torso(b)
    build_neck_head(b)
    for s in (1, -1):
        build_wings(b, s)
        build_foreleg(b, s)
        build_leg(b, s, 'm')
        build_leg(b, s, 'h')
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
EARTH = (6, 7, 8)
MOUND_C, MOUND_R, MOUND_H = V((0.08, 0, 0)), (1.36, 1.08), 0.62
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
    """The heap the mantis lies under and three clods it throws up, on bones of their own (hidden outside the mode)."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=3)
        clods(b, CLODS, MOUND_C, 1.05, 0.09, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 20, 24
STRIDE, DUTY = 0.44, 0.62
PHASE = {('m', 1): 0.0, ('h', -1): 0.05, ('m', -1): 0.5, ('h', 1): 0.55}   # diagonal pairs step together

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple(kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s))
    return out

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = radians(2.5) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(2.0) * sin(w + 0.5)) @ Ry(radians(1.2) * sin(2 * w)),
                 (0, 0.015 * sin(w), 0.02 * cos(2 * w + 0.6))),
        'abd1': (Rz(-radians(3.5) * sin(w - 0.6)) @ Ry(radians(2.0) * sin(2 * w - 0.8)),),
        'abd2': (Rz(-radians(4.5) * sin(w - 1.2)) @ Ry(radians(3.0) * sin(2 * w - 1.5)),),
        'neck': (Rz(-0.6 * yaw) @ Ry(-radians(1.5) * sin(2 * w - 0.4)),),
        'head': (Rz(-0.4 * yaw) @ Rx(-radians(2.0) * sin(w + 0.5)) @ Ry(radians(2.5) * sin(2 * w - 1.2)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        for i, (amp, lag) in enumerate(((5, 1.5), (8, 2.3), (11, 3.1))):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(radians(amp) * sin(2 * w - lag))
                                            @ Rx(radians(amp * 0.5) * sin(w - lag + o)),)
        fk['wing' + sfx] = (Ry(radians(3.5) * sin(2 * w - 1.0)) @ Rx(s * radians(2.5) * sin(2 * w - 1.6)),)
        fk['fcoxa' + sfx] = (Ry(radians(5.0) * sin(w + o)),)
        fk['ffemur' + sfx] = (Ry(radians(3.0) * sin(w + o + 0.8)),)
        fk['ftibia' + sfx] = (Ry(radians(4.5) * sin(w + o + 1.6)),)

    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def attack(f):
    """Scythe Slash: rear back (frames 0-6), both scythes whip down and forward with a lunge (impact at 10, the
    right one two frames after the left), settle and return to the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    pitch = c([(6, -9, 's'), (10, 6, 'i'), (13, 5, 'o')])
    fk = {
        'body': (Ry(d(pitch)), (c([(6, -0.12, 's'), (10, 0.24, 'i'), (13, 0.20, 'o')]), 0,
                                c([(6, 0.05, 's'), (10, -0.04, 'i'), (13, -0.03, 'o')]))),
        'abd1': (Ry(d(c([(6, 7, 's'), (11, -8, 'i'), (15, 4, 'o')]))),),
        'abd2': (Ry(d(c([(7, 9, 's'), (12, -11, 'i'), (16, 5, 'o')]))),),
        'neck': (Ry(d(c([(6, -10, 's'), (10, 7, 'i'), (13, 5, 'o')]))),),
        'head': (Ry(d(c([(6, 14, 's'), (10, -12, 'i'), (14, 4, 'o')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 2.0
        for i, amp in enumerate((10, 16, 22)):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(c([(6, -amp, 's'), (11, amp * 1.4, 'i'), (16, -amp * 0.4, 's')], 1.0 + i))),)
        fk['wing' + sfx] = (Ry(d(c([(6, -14, 's'), (11, 10, 'i'), (15, -4, 'o')]))) @ Rx(s * d(c([(6, -12, 's'), (11, 4, 'i')]))),)
        # negative angles lift a segment forward and up; the shin opens to -85 and snaps shut past its rest angle
        fk['fcoxa' + sfx] = (Rz(s * d(c([(6, 14, 's'), (10, -10, 'i'), (13, -8, 'o')], lag)))
                             @ Ry(d(c([(6, -38, 's'), (10, -62, 'i'), (13, -52, 'o')], lag))),)
        fk['ffemur' + sfx] = (Ry(d(c([(6, -30, 's'), (10, 38, 'i'), (13, 42, 'o')], lag))),)
        fk['ftibia' + sfx] = (Ry(d(c([(6, -85, 's'), (10, 24, 'i'), (13, 30, 'o')], lag))),)
        scales['ftibia' + sfx] = 1 + c([(7, 0.0, 's'), (9.5, 0.28, 'i'), (12, 0.0, 'o')], lag)  # smear on the swing
    return fk, planted, scales


# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the body rises a little, the abdomen and the
    antennae sway, the head turns once to the side and the scythes flex."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    look = curve([(0, 0, 's'), (10, 0, 's'), (18, 1, 's'), (30, 1, 's'), (40, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {'body': (Ry(d(0.8) * sin(w)), (0, 0, 0.014 * sin(w))),
          'abd1': (Ry(d(1.6) * osc(w, 0.5)) @ Rz(d(1.2) * sin(w)),),
          'abd2': (Ry(d(2.2) * osc(w, 1.1)) @ Rz(d(1.8) * osc(w, 0.6)),),
          'neck': (Ry(-d(1.2) * osc(w, 0.4)) @ Rz(d(3.0) * look),),
          'head': (Rz(d(9.0) * look) @ Rx(d(4.0) * look) @ Ry(d(1.5) * osc(w, 0.9)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.3
        for i, (amp, lag) in enumerate(((3, 0.4), (5, 1.0), (7, 1.6))):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(amp) * osc(2 * w, lag + o)) @ Rx(d(amp * 0.6) * osc(w, lag + o)),)
        fk['wing' + sfx] = (Ry(d(2.0) * osc(w, 0.8)) @ Rx(s * d(1.5) * sin(w)),)
        fk['fcoxa' + sfx] = (Ry(d(2.0) * osc(w, o)),)
        fk['ffemur' + sfx] = (Ry(d(2.5) * osc(w, o + 0.7)),)
        fk['ftibia' + sfx] = (Ry(-d(5.0) * (0.5 - 0.5 * cos(2 * w)) * (1 if s > 0 else 0.6)),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower and a little back, the neck flat forward
# and the head under the heap; the folded scythes stand out of its front flank knee up, and the antennae out of its top.
SINK, BACK = 1.0, 0.50
NECK, HEAD = 39.0, -50.0                 # pitch of neck and head (degrees, nose down)
E_MODE = (112.0, 48.0, 32.0)             # how far coxa, femur and tibia of a scythe are lifted from rest (degrees)
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((0.5 * cos(a), 0.42 * sin(a), 0.25)) for a in (0.8, 2.9, 4.9)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, fwd=0.0, arms=None, head=0.0, ant=None):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs dig with
    phase w; lift, fwd, yaw and pitch (degrees) move the body on top. arms = {side: (coxa, femur, tibia)} are
    extra lifts of the scythe segments in degrees (world pitch, positive up), head an extra head pitch (nose down),
    ant = fn(side, joint) -> extra rotation of an antenna joint."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Ry(d(pitch)), (fwd - BACK * u, 0, lift - SINK * u)),
          'abd1': (Ry(-d(27.0 * u)) @ Rz(d(5.0 * churn * sin(w))),),
          'abd2': (Ry(-d(10.0 * u)) @ Rz(d(7.0 * churn * sin(w - 0.8))),),
          'neck': (Ry(d(NECK * u)),),
          'head': (Ry(d(HEAD * u + head)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ec, ef, et = (E_MODE[i] * u + (arms[s][i] if arms else 0.0) for i in range(3))
        fk['fcoxa' + sfx] = (Rz(s * d(7.0 * u)) @ Ry(-d(ec + NECK * u)),)
        fk['ffemur' + sfx] = (Ry(-d(ef - ec)),)
        fk['ftibia' + sfx] = (Ry(-d(et - ef)),)
        fk['wing' + sfx] = (Ry(-d(48.0 * u)) @ Rx(s * d(4.0 * churn * sin(2 * w))),)
        for i in range(3):
            extra = ant(s, i) if ant else Matrix.Identity(4)
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(-d((14.0, 6.0, 0.0)[i] * u)) @ extra,)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        out = lg['A0'] - lg['H0']
        out = V((out.x, out.y, 0)).normalized()
        off = out * 0.12 * u + V((0, 0, -(1.3 if lg['bones'][0][0] == 'h' else 1.0) * u)) + churn * V((0.10 * sin(ph), 0, 0.09 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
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

def burrowed_enter(f):
    """From the rest pose: the mantis rears a little, digs with churning legs and a shake and sinks while the
    scythes swing up and fold knee-high; the heap grows around it and three clods fly up. Ends in the mode pose."""
    u = curve([(4, 0, 's'), (28, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (22, 1, 's'), (31, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.06, 's'), (12, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.0 * churn * sin(2 * pi * f / 5),
                                pitch=curve([(0, 0, 's'), (4, -4, 's'), (14, 3, 's'), (30, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (26, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 5.5 * i, 9, CLOD_FROM[i], apex=0.75 + 0.12 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the mode pose: the heap breathes, the scythe knees rise and sink slowly and the antennae feel around."""
    d, w = radians, 2 * pi * f / BIDLE_FRAMES
    twitch = curve([(0, 0, 's'), (20, 0, 's'), (23, 1, 's'), (27, -0.6, 's'), (31, 0, 's'), (BIDLE_FRAMES, 0, 's')], f)
    arms = {s: (1.5 * osc(w, o), 3.0 * osc(w, o + 0.5), 4.0 * osc(w, o + 1.1) + 5.0 * twitch * (s > 0)) for s, o in ((1, 0.0), (-1, 1.2))}
    fk, foot, scales = burrowed(1.0, lift=0.012 * sin(w), arms=arms,
                                ant=lambda s, i: Ry(d((4, 7, 10)[i]) * osc(2 * w, 0.6 * i + (0 if s > 0 else 1.4)))
                                @ Rx(d((5, 8, 10)[i]) * osc(w, 0.5 * i + (0 if s > 0 else 2.0))))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

BA_HIT = 8.0

def burrowed_attack(f):
    """From and to the mode pose: the heap heaves as the body pushes up, the scythes open high over it and slash
    down into the ground ahead (hit at 8, the right one 1.5 frames later), then fold back; two clods jump."""
    def bc(keys, lag=0.0):   # the lag runs out over the last six frames, so every part ends exactly in the mode pose
        return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f - lag * min(1.0, (BATTACK_FRAMES - f) / 6))
    arms = {s: (bc([(4, 10, 's'), (BA_HIT, -25, 'i'), (12, -22, 'o')], lag), bc([(4, 25, 's'), (BA_HIT, -45, 'i'), (12, -40, 'o')], lag),
                bc([(4, 75, 's'), (BA_HIT, 35, 'i'), (12, 30, 'o')], lag)) for s, lag in ((1, 0.0), (-1, 1.5))}
    fk, foot, scales = burrowed(1.0, lift=bc([(4, 0.05, 's'), (BA_HIT, 0.17, 'i'), (12, 0.12, 'o')]),
                                fwd=bc([(4, -0.04, 's'), (BA_HIT, 0.12, 'i'), (12, 0.09, 'o')]),
                                pitch=bc([(4, -3, 's'), (BA_HIT, 4, 'i'), (12, 3, 'o')]), arms=arms,
                                head=bc([(4, -12, 's'), (BA_HIT, 6, 'i'), (13, 0, 'o')]),
                                ant=lambda s, i: Ry(radians((8, 14, 20)[i] * bc([(5, -1, 's'), (BA_HIT + 2, 1.3, 'i'), (15, -0.4, 's')], i))))
    for s, sfx, lag in ((1, '.L', 0.0), (-1, '.R', 1.5)):
        scales['ftibia' + sfx] = 1 + bc([(5.5, 0.0, 's'), (BA_HIT - 0.5, 0.25, 'i'), (10.5, 0.0, 'o')], lag)
    earth(fk, scales, 1.0 + bc([(BA_HIT, 0.04, 'i'), (12, 0.02, 'o')]), 1.0 + bc([(4, 0.08, 's'), (BA_HIT, 0.22, 'i'), (13, 0.05, 'o')]))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BA_HIT - 1 + 1.5 * i if i < 2 else -99, 8, CLOD_FROM[i], apex=0.4)
    return fk, foot, scales

def burrowed_leave(f):
    """From the mode pose: the heap heaves and bursts, the mantis pushes itself up with churning legs while the
    scythes swing down, shakes the earth off as it spreads flat and vanishes, and settles into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (22, 0, 's')], f)
    shake = curve([(8, 0, 's'), (13, 1, 's'), (19, 1, 's'), (26, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (18, 0.08, 's'), (24, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=5.0 * shake * sin(2 * pi * f / 4),
                                pitch=curve([(0, 0, 's'), (8, -4, 's'), (20, 2, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (17, 1.18, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2.0 * i, 9, CLOD_FROM[i], apex=0.9 - 0.12 * (i % 2))
    return fk, foot, scales

FXC = (0.12, 1.0, 0.18)
FX = dict(clip='Attack', color=FXC,
          trails=[dict(bone='ftibia.L', window=(7.0, 14.5)), dict(bone='ftibia.R', window=(9.0, 16.5))])
BFX = dict(clip='BurrowedAttack', color=FXC,
           trails=[dict(bone='ftibia.L', window=(5.0, 12.0)), dict(bone='ftibia.R', window=(6.5, 13.5))])

UNIT = dict(
    slug='razor_mantis',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/razor_mantis_idle.png',
    describe='a giant green praying mantis with scythe forelegs',
    paint_style='glossy green chitin plates with yellow-green highlights, brown joints and spines, leaf-veined wing cases, glowing lime spots.',
    build=build,
    materials=MATERIALS + EARTH_MATS,
    frame=((0.065, 0, 1.10), 2.93),   # the bounds before the heap was added, so every picture keeps its framing
    limb_bones=('mfemur', 'mtibia', 'mtarsus', 'hfemur', 'htibia', 'htarsus', 'fcoxa', 'ffemur', 'ftibia'),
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
