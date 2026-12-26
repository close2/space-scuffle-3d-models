"""Glaive Wasp (sylvan_swarm, slug sonic_bat): a flying armoured wasp that whips a spinning glaive off its stinger.
Run: ../kit/unit.sh sonic_bat stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

# ------------------------------------------------------------------ colours
DARK = L(0.05, 0.22, 0.14)
PLATE = L(0.10, 0.42, 0.26)
SHEEN = L(0.22, 0.62, 0.50)
BRONZE = L(0.72, 0.44, 0.14)
UNDER = mix(DARK, BROWN, 0.35)
WING = L(0.96, 0.74, 0.40)
WING_D = L(0.86, 0.52, 0.20)
VEIN = L(0.55, 0.30, 0.10)
STING = L(0.16, 0.20, 0.10)
X, Y = V((1, 0, 0)), V((0, 1, 0))
MATS = MATERIALS + [dict(name='Wing', rough=0.22, coat=0.7)]     # membranes: plain colour, the paint supplies the veins
MATS[GLOW] = dict(name='Glow', color=L(0.20, 0.80, 0.16), emit=0.6, rough=0.3)     # softer than the kit's: flat neon beside the paint
WINGM = 6

# ------------------------------------------------------------------ body axis (side view, y = 0)
TH0, TH1 = V((0.72, 0, 1.33)), V((-0.10, 0, 1.42))          # thorax front and rear
ABD = [V((-0.16, 0, 1.43)), V((-0.50, 0, 1.60)), V((-0.90, 0, 1.76)), V((-1.26, 0, 1.79)), V((-1.52, 0, 1.68)),
       V((-1.68, 0, 1.52))]
ARAD = [(0, 0.09), (0.12, 0.25), (0.30, 0.36), (0.48, 0.38), (0.68, 0.29), (0.86, 0.15), (1, 0.085)]
AFINE = cr(ABD, 101)
NSEG = 7
SEGBONE = ['abd1', 'abd1', 'abd1', 'abd2', 'abd2', 'abd3', 'abd3']
ST = [ABD[-1], V((-1.86, 0, 1.36)), V((-1.90, 0, 1.12)), V((-1.74, 0, 0.90))]       # stinger: a scythe curving down

def apos(t):
    return AFINE[max(0, min(100, int(round(t * 100))))].copy()

def adir(t):
    i = max(1, min(99, int(round(t * 100))))
    return (AFINE[i + 1] - AFINE[i - 1]).normalized()

def kv(keys, t):
    """Scalar version of the kit's keyed()."""
    return keyed([(a, (v, v)) for a, v in keys], t)[0]

def arad(t):
    return kv(ARAD, t)

def plate_col(t, th, co):
    top = mix(mix(DARK, PLATE, 0.35 + 0.65 * ss(0.0, 0.7, t)), SHEEN, 0.45 * ss(0.3, 1.0, sin(th)) * ss(0.2, 0.7, t))
    top = mix(top, BRONZE, ss(0.80, 0.95, t) * 0.9)
    bot = mix(UNDER, BRONZE, ss(0.85, 1.0, t) * 0.4)
    return mix(bot, top, ss(-0.55, -0.2, sin(th)))

def tergite(b, pts, rads, bone_, tooth=0.09, n=20, flat=1.0):
    """One armour ring: swells toward its rear lip, which carries a bronze rim, a dorsal point and side teeth."""
    m = len(pts)
    rad = [(r * (1.0 + 0.09 * (j / (m - 1)) ** 2 - (0.07 if j == m - 1 else 0)),
            r * flat * (1.0 + 0.09 * (j / (m - 1)) ** 2 - (0.07 if j == m - 1 else 0))) for j, r in enumerate(rads)]
    tg = (pts[-1] - pts[0]).normalized()
    up = V((-tg.z, 0, tg.x)) * (1 if tg.x < 0 else -1)
    up = up if up.z > 0 else -up
    b.tube(pts, rad, bone_, plate_col, n=n, e=2.3, up=up, capk=0.25,
           mod=lambda t, th: 1 + 0.10 * ss(0.55, 1.0, t) * max(0.0, sin(th)) ** 6 + 0.04 * abs(cos(th)) ** 10)
    r = rads[-1]
    if tooth:
        for s in (1, -1):
            b.side = s
            for ang, k in ((90, 1.0), (52, 0.7), (18, 0.6)):
                if ang == 90 and s < 0:
                    continue
                a = radians(ang)
                o = Y * cos(a) * r + up * sin(a) * r * flat
                base = pts[-2] + o * 1.02
                b.spine(base, base + tg * tooth * k * 1.5 + o.normalized() * tooth * k * 0.35, 0.05 * k * (r / 0.3) ** 0.5 + 0.012,
                        bone_ if not callable(bone_) else SEGB[0], c0=BRONZE, c1=mix(BRONZE, TAN, 0.5))
        b.side = 1

SEGB = ['body']

def build_thorax(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (0.0, 0, 1.38), (0.6, 0, 1.34), 'root')
    # underside core, then three overlapping armour rings from the neck back
    b.blob(TH0.lerp(TH1, 0.5) - Z * 0.04, (TH0 - TH1) * 0.5, 0.25, 0.23, 'body', UNDER, n=16, k=10, mat=BELLYM)
    SEGB[0] = 'body'
    for t0, t1, r0, r1 in ((0.0, 0.40, 0.19, 0.275), (0.33, 0.72, 0.25, 0.30), (0.66, 1.0, 0.27, 0.22)):
        ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
        tergite(b, [TH0.lerp(TH1, t) + Z * 0.015 * sin(pi * t) for t in ts],
                [r0 + (r1 - r0) * sin(pi * 0.5 * j / 6) for j in range(7)], 'body', tooth=0.075, flat=0.95)
    # petiole
    b.tube([TH1 + V((0.05, 0, 0)), TH1.lerp(ABD[0], 0.6), ABD[0] + V((-0.06, 0, 0.03))], [0.13, 0.085, 0.10], 'body',
           mix(DARK, BROWN, 0.3), n=10, k=6)
    for s in (1, -1):
        b.side = s
        for t, ang in ((0.22, 40), (0.55, 28), (0.55, 62), (0.86, 45)):
            a = radians(ang)
            r = 0.285 if t < 0.8 else 0.25
            n = V((0, cos(a), sin(a)))
            b.spot(TH0.lerp(TH1, t) + n * r * 0.99 + Z * 0.012, n, 0.026, 'body')
    b.side = 1

def build_abdomen(b):
    b.side = 1
    cuts = [0.0, 0.36, 0.62, 1.0]
    names = ['abd1', 'abd2', 'abd3']
    for i, nme in enumerate(names):
        bone(nme, apos(cuts[i]), apos(cuts[i + 1]), names[i - 1] if i else 'body')
    for i in range(NSEG):
        t0, t1 = i / NSEG, min((i + 1) / NSEG + 0.03, 1.0)
        ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
        SEGB[0] = SEGBONE[i]
        tergite(b, [apos(t) for t in ts], [arad(t) for t in ts], SEGBONE[i], tooth=0.10 if i < 6 else 0.06, n=22)
    # glowing seams and dots on the flanks, a drip under the belly
    for s in (1, -1):
        b.side = s
        for t, ang, r in ((0.20, 30, 0.030), (0.34, 55, 0.024), (0.34, 5, 0.022), (0.48, 35, 0.028), (0.62, 20, 0.022),
                          (0.62, 60, 0.02), (0.76, 40, 0.018)):
            a = radians(ang)
            d = adir(t)
            up = V((-d.z, 0, d.x)); up = up if up.z > 0 else -up
            n = Y * cos(a) + up * sin(a)
            i = min(int(t * NSEG), NSEG - 1)
            f = (t * NSEG - i)
            rr = arad(t) * (1.0 + 0.09 * f * f)
            b.spot(apos(t) + n * rr * 1.0, n, r, SEGBONE[i])
    b.side = 1
    for t, ln in ((0.30, 0.10), (0.44, 0.07)):
        p = apos(t) - Z * arad(t) * 0.98
        b.tube([p + Z * 0.03, p - Z * ln * 0.6, p - Z * ln], [0.012, 0.010, 0.02], SEGBONE[int(t * NSEG)], LIME, n=8, k=7, mat=GLOW,
               capk=1.0)
    # stinger: a serrated scythe on its own bone
    bone('sting', ST[0], ST[-1], 'abd3')
    b.blob(ST[0] + V((0.01, 0, 0.01)), adir(0.98) * 0.07, 0.10, 0.10, 'sting', mix(DARK, BRONZE, 0.4), n=10)
    up = V((1, 0, 0.15)).normalized()       # the cutting edge faces forward (inside of the curve)
    b.tube(ST, [(0.045, 0.085), (0.04, 0.095), (0.03, 0.07), (0.004, 0.008)], 'sting',
           lambda t, th, co: mix(mix(STING, DARK, 0.5 * ss(0, 1, sin(th))), BRONZE, 0.65 * ss(0.3, 0.95, -sin(th)) + 0.3 * ss(0.8, 1, t)),
           up=up, k=18, e=1.5, capk=3.0, n=12, mat=HORN)
    fine = cr(ST, 101)
    for t in (0.12, 0.28, 0.44, 0.60, 0.74):
        i = int(t * 100)
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        out = V((-tg.z, 0, tg.x)); out = out if out.x < 0 else -out     # the back of the scythe
        p = fine[i] + out * 0.07 * (1 - 0.5 * t)
        b.spine(p, p + out * 0.10 * (1 - 0.4 * t) - tg * 0.08, 0.03 * (1 - 0.4 * t), 'sting', c0=STING, c1=BRONZE)

def build_head(b):
    b.side = 1
    HC = V((0.98, 0, 1.22))
    hd = V((0.82, 0, -0.57)).normalized()       # from crown to mouth
    F = V((-hd.z, 0, hd.x)); F = F if F.z > 0 else -F    # brow side
    bone('head', (0.76, 0, 1.30), (1.20, 0, 1.12), 'body')
    b.blob((0.78, 0, 1.30), (0.09, 0, -0.03), 0.13, 0.13, 'body', mix(DARK, BROWN, 0.4), n=10)       # neck
    b.tube([HC - hd * 0.20, HC - hd * 0.08, HC + hd * 0.08, HC + hd * 0.22],
           [(0.16, 0.14), (0.25, 0.20), (0.23, 0.18), (0.12, 0.10)], 'head',
           lambda t, th, co: mix(mix(UNDER, mix(DARK, PLATE, 0.8), ss(-0.5, 0.1, sin(th))), SHEEN, 0.4 * ss(0.5, 1, sin(th))),
           up=F, k=12, n=18, e=2.3)
    # brow plate with a bronze rim, clypeus stepping down to the mouth
    b.tube([HC - hd * 0.22 + F * 0.13, HC - hd * 0.05 + F * 0.19, HC + hd * 0.10 + F * 0.16],
           [(0.10, 0.02), (0.17, 0.035), (0.08, 0.02)], 'head', rim(PLATE, BRONZE, 0.55), up=F, k=8, n=14, e=2.6, bend=-0.35)
    b.blob(HC + hd * 0.17 + F * 0.08, hd * 0.07, 0.09, 0.035, 'head', rim(mix(DARK, PLATE, 0.5), BRONZE, 0.5), up=F, e=2.8, k=7)
    b.blob(HC + hd * 0.25 + F * 0.01, hd * 0.05, 0.07, 0.04, 'head', mix(BRONZE, BROWN, 0.5), up=F, e=2.8, k=7)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        ec = HC + hd * 0.09 + F * 0.065 + Y * 0.155
        b.blob(ec, hd * 0.16 + Y * -0.03, 0.11, 0.145, 'head',
               lambda t, th, co: mix(L(1.0, 0.62, 0.08), L(0.78, 0.26, 0.03), ss(0.3, 1.0, abs(2 * t - 1))),
               up=F, n=18, k=12, mat=EYE)
        b.blob(ec - Y * 0.035 - F * 0.025, hd * 0.165 + Y * -0.03, 0.10, 0.145, 'head', DARK, up=F, n=14, k=10)
        b.spot(HC - hd * 0.10 + F * 0.205 + Y * 0.07, F, 0.02, 'head')
        # mandibles: toothed hooks closing under the mouth
        mn = 'mand' + sfx
        M0 = HC + hd * 0.24 - F * 0.03 + Y * 0.10
        M1 = M0 + hd * 0.17 - F * 0.14 + Y * -0.02
        bone(mn, M0, M1, 'head', s)
        b.blob(M0, hd * 0.04, 0.045, 0.045, mn, mix(DARK, BRONZE, 0.4), n=8, k=6)
        b.tube([M0, M0 + hd * 0.10 - F * 0.04 + Y * 0.035, M1 + Y * 0.01, M1 + hd * 0.01 - F * 0.08 + Y * -0.05],
               [(0.04, 0.03), (0.045, 0.03), (0.03, 0.02), (0.004, 0.004)], mn,
               lambda t, th, co: mix(mix(DARK, PLATE, 0.5), BRONZE, ss(0.25, 0.9, t)), up=Y, k=12, n=8, e=1.7, capk=2.5, mat=HORN)
        for t in (0.35, 0.6):
            p = M0.lerp(M1, t) + Y * -0.025
            b.spine(p, p + Y * -0.035 - F * 0.02, 0.016, mn, c0=BRONZE, c1=TAN)
        # antennae: two bones, beaded, green at the base and orange-brown toward the tip
        P = [HC - hd * 0.06 + F * 0.19 + Y * 0.09, V((1.20, 0.15, 1.52)), V((1.43, 0.22, 1.50)), V((1.66, 0.28, 1.33))]
        a1, a2 = 'ant1' + sfx, 'ant2' + sfx
        bone(a1, P[0], P[1].lerp(P[2], 0.4), 'head', s); bone(a2, P[1].lerp(P[2], 0.4), P[3], a1, s)
        b.blob(P[0], F * 0.03, 0.035, 0.035, 'head', mix(DARK, PLATE, 0.6), n=8, k=6)

        def antw(t, co, a1=a1, a2=a2):
            w = ss(0.38, 0.55, t)
            return [(a1, 1 - w), (a2, w)]
        beads = 13
        b.tube(P, [0.022, 0.02, 0.017, 0.008], antw,
               lambda t, th, co: mix(mix(PLATE, BROWN, 0.4), mix(ORANGE, BROWN, 0.35), ss(0.35, 0.75, t)), n=6, up=Y,
               k=beads * 4 + 1, mod=lambda t, th: 0.75 + 0.45 * sin(t * pi * beads) ** 2 if t > 0.4 else 1.0, mat=HORN, S=0.2)
    b.side = 1

# hip, knee, ankle, toe of the dangling legs (left side)
LEGS = {'f': (V((0.60, 0.15, 1.15)), V((0.92, 0.40, 0.98)), V((1.00, 0.46, 0.58)), V((1.10, 0.48, 0.36))),
        'm': (V((0.34, 0.17, 1.13)), V((0.40, 0.56, 0.98)), V((0.30, 0.66, 0.52)), V((0.28, 0.72, 0.28))),
        'h': (V((0.08, 0.16, 1.15)), V((-0.16, 0.52, 1.04)), V((-0.50, 0.62, 0.60)), V((-0.66, 0.66, 0.38)))}

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    H, K, A, T = LEGS[kind]
    fe, ti, ta = (kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = {'f': 1.0, 'm': 1.05, 'h': 1.15}[kind]
    b.tube([(H.x, 0.05, H.z + 0.08), H], [0.085, 0.06], 'body', lambda t, th, co: mix(UNDER, BROWN, t), up=X, k=5)
    b.blob(H, (K - H).normalized() * 0.06, 0.06, 0.06, fe, mix(DARK, BRONZE, 0.35), up=nrm)

    def fcol(t, th, co):
        c = mix(mix(DARK, PLATE, 0.7), SHEEN, 0.35 * ss(0.2, 1.0, sin(th)))
        return mix(c, mix(BRONZE, BROWN, 0.4), max(ss(0.08, 0.0, t), ss(0.86, 1.0, t)))
    b.seg(H, K, [(0, (0.045 * sc, 0.05 * sc)), (0.3, (0.07 * sc, 0.075 * sc)), (0.85, (0.048 * sc, 0.048 * sc)),
                 (1, (0.055 * sc, 0.055 * sc))], 12, fe, fcol, up=nrm, n=10, e=2.4)
    fd = (K - H).normalized()
    for t in (0.45, 0.7):
        p = H.lerp(K, t) + Z * 0.05 * sc
        b.spine(p, p + Z * 0.07 + fd * 0.06, 0.02, fe, c0=PLATE, c1=BRONZE)
    b.blob(K, fd * 0.05, 0.05 * sc, 0.05 * sc, ti, mix(DARK, BRONZE, 0.4), up=nrm)
    tk = [(0, (0.048 * sc,) * 2), (0.25, (0.06 * sc,) * 2), (0.6, (0.045 * sc,) * 2), (0.7, (0.03 * sc,) * 2),
          (0.93, (0.028 * sc,) * 2), (1, (0.04 * sc,) * 2)]
    b.seg(K, A, tk, 16, ti, lambda t, th, co: mix(mix(mix(DARK, PLATE, 0.8), PLATE, 0.3), mix(BRONZE, BROWN, 0.5),
                                                  max(ss(0.5, 0.75, t) * 0.7, ss(0.9, 1.0, t))), up=nrm, n=10, e=2.4)
    td = (A - K).normalized()
    back = nrm.cross(td)
    for t, ln in ((0.2, 0.09), (0.42, 0.08), (0.62, 0.06)):
        p = K.lerp(A, t) - back * 0.04 * sc
        b.spine(p, p - back * ln + td * 0.06, 0.02, ti, c0=PLATE, c1=BRONZE)
    for sg in (1, -1):
        p = K.lerp(A, 0.95)
        b.spine(p, p + nrm * sg * 0.06 + td * 0.05, 0.016, ti, c0=BROWN, c1=TAN)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.40, 0.032), (0.36, 0.72, 0.028), (0.68, 1.0, 0.025)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(mix(BRONZE, BROWN, 0.6), BROWN, t),
               k=5, n=8, capk=0.5)
    sd = d.cross(nrm).normalized()
    for sg in (1, -1):
        b.spine(T - d * 0.02, T + d * 0.11 + nrm * sg * 0.06 + sd * 0.05, 0.017, ta, c0=BROWN, c1=TAN,
                mid=T + d * 0.07 + nrm * sg * 0.035 - sd * 0.02)

# wings: root, tip, half chord; the forewing has a lagging outer bone
WF0, WF1 = V((0.42, 0.17, 1.58)), V((-0.62, 1.92, 2.02))
WH0, WH1 = V((0.16, 0.16, 1.57)), V((-1.02, 1.18, 1.74))
WMID = 0.48

def wing_surface(b, R, T, chord, bone_, nveins):
    span = T - R
    ln = span.length
    sd = span.normalized()
    up = V((0.1, -0.25, 1.0))
    up = (up - sd * up.dot(sd)).normalized()
    ch = sd.cross(up)                      # toward the leading edge (+x-ish)
    if ch.x < 0:
        ch = -ch
    prof = [(0, 0.03), (0.12, 0.09 * chord / 0.27), (0.35, 0.72 * chord), (0.62, chord), (0.85, 0.86 * chord), (1, 0.42 * chord)]
    k = 25
    ts = [i / (k - 1) for i in range(k)]
    # the leading edge stays straight: the path is shifted back by the half chord
    lead = lambda t: R + sd * ln * t + up * 0.05 * ln * sin(pi * t) * 0.5
    pts = [lead(t) - ch * kv(prof, t) for t in ts]
    b.tube(pts, [(kv(prof, t), 0.007) for t in ts], bone_,
           lambda t, th, co: mix(mix(WING, WING_D, 0.25 + 0.5 * ss(0.4, 0.0, t)), WING_D, 0.7 * abs(cos(th)) ** 6),
           n=10, up=up, capk=8.0, mat=WINGM, e=2.0)
    # veins: the leading edge rod, long veins fanning from the root and cross veins
    vcol = lambda t, th, co: mix(VEIN, WING_D, 0.5 * t)
    b.tube([lead(t) - ch * 0.012 for t in (0, 0.25, 0.5, 0.75, 0.97)], [0.026, 0.02, 0.016, 0.012, 0.006], bone_, vcol, n=6, k=13,
           mat=HORN, up=up)
    for j in range(nveins):
        f = (j + 1) / (nveins + 1)
        vp = [lead(t) - ch * kv(prof, t) * 2 * f * (1.0 if t > 0.15 else t / 0.15) for t in (0.02, 0.2, 0.45, 0.7, 0.92 - 0.1 * abs(f - 0.5))]
        b.tube(vp, [0.013, 0.011, 0.010, 0.008, 0.005], bone_, vcol, n=5, k=13, mat=HORN, up=up)
    for t in (0.3, 0.45, 0.6, 0.74, 0.86)[:nveins + 2]:
        c = kv(prof, t)
        dt = 0.06
        b.tube([lead(t), lead(t + dt * 0.5) - ch * c * 0.7, lead(t - dt * 0.3) - ch * c * 1.35, lead(t + dt * 0.2) - ch * c * 1.95],
               [0.008, 0.008, 0.007, 0.005], bone_, vcol, n=5, k=9, mat=HORN, up=up)

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    f1, f2, h1 = 'wingF' + sfx, 'wingF2' + sfx, 'wingH' + sfx
    mid = WF0.lerp(WF1, WMID)
    bone(f1, WF0, mid, 'body', s); bone(f2, mid, WF1, f1, s); bone(h1, WH0, WH1, 'body', s)
    for R, T, bn in ((WF0, WF1, f1), (WH0, WH1, h1)):
        d = (T - R).normalized()
        b.blob(R - d * 0.02, d * 0.07, 0.06, 0.055, 'body', mix(BRONZE, BROWN, 0.3), n=10, k=6)
        b.tube([R + d * 0.02, R + d * 0.16], [0.04, 0.03], bn, mix(BRONZE, BROWN, 0.5), n=8, k=4, mat=HORN)

    def fw(t, co):
        u = (co - WF0).dot((WF1 - WF0).normalized()) / (WF1 - WF0).length
        w = ss(WMID - 0.12, WMID + 0.12, u)
        return [(f1, 1 - w), (f2, w)]
    wing_surface(b, WF0, WF1, 0.33, fw, 3)
    wing_surface(b, WH0, WH1, 0.25, h1, 2)

def build(b):
    build_thorax(b)
    build_abdomen(b)
    build_head(b)
    for s in (1, -1):
        build_wings(b, s)
        for kind in 'fmh':
            build_leg(b, s, kind)
    b.side = 1

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 12, 24, 1.7
BEAT = 4                    # frames per wing beat
d = radians
LEG_LAG = {'f': 0.0, 'm': 0.7, 'h': 1.4}

def wings(fk, f, amp=1.0, mean=8.0, ph=0.0):
    """Fast beats about the body axis; the outer forewing and the hind wing lag the forewing root."""
    wb = 2 * pi * f / BEAT + ph
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wingF' + sfx] = (Rx(s * d(mean + 40 * amp * sin(wb))) @ Ry(d(10 * amp * cos(wb))),)
        fk['wingF2' + sfx] = (Rx(s * d(20 * amp * sin(wb - 1.1))),)
        fk['wingH' + sfx] = (Rx(s * d(mean * 0.6 + 32 * amp * sin(wb - 0.6))) @ Ry(d(8 * amp * cos(wb - 0.6))),)

def fly(f):
    """Forward flight: nose down, the body bobbing once per loop and shaking with each of the three wing beats, the
    abdomen, stinger, legs and antennae trailing and swaying behind the body's motion."""
    w = 2 * pi * (f % NF) / NF
    wb = 2 * pi * f / BEAT
    fk = {
        'body': (Ry(d(9) + d(1.5) * sin(w + 0.6)) @ Rx(d(2.0) * sin(w)), (0, 0.02 * sin(w), 0.05 * sin(w) - 0.014 * sin(wb))),
        'head': (Ry(d(-5) + d(2.0) * sin(w - 0.5)) @ Rz(d(3) * sin(w + 0.4)),),
        'abd1': (Ry(d(3) + d(3.0) * sin(w - 0.9)) @ Rz(d(2.0) * sin(w - 0.6)),),
        'abd2': (Ry(d(2) + d(3.5) * sin(w - 1.6)) @ Rz(d(2.5) * sin(w - 1.3)),),
        'abd3': (Ry(d(4.0) * sin(w - 2.3)) @ Rz(d(3.0) * sin(w - 2.0)),),
        'sting': (Ry(d(6.0) * sin(w - 3.0)),),
    }
    wings(fk, f)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['ant1' + sfx] = (Ry(d(-8) + d(5) * sin(w - 1.2 + o)),)
        fk['ant2' + sfx] = (Ry(d(-10) + d(8) * sin(w - 2.0 + o)) @ Rz(s * d(4) * sin(w - 1.5)),)
        fk['mand' + sfx] = (Rz(s * d(5) * sin(w)),)
        for kind, lag in LEG_LAG.items():
            ph = w - lag - o
            fk[kind + 'femur' + sfx] = (Ry(d(14) + d(5) * sin(ph - 0.8)) @ Rx(s * d(3) * sin(ph)),)
            fk[kind + 'tibia' + sfx] = (Ry(d(10) + d(7) * sin(ph - 1.6)),)
            fk[kind + 'tarsus' + sfx] = (Ry(d(8) + d(9) * sin(ph - 2.4)),)
    return fk, planted, {}

FIRE = 10.5     # pose frame at which the glaive leaves the stinger

def attack(f):
    """Glaive Stinger: hovering, the wasp rears nose-up and cocks its abdomen high (0-7), then curls the abdomen under
    the body and whips the stinger forward (8-11, the glaive leaves at 10.5), holds, and uncurls back to rest by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, 8, 's'), (11, -36, 'i'), (15, -30, 'o')]))),
                 (c([(7, -0.20, 's'), (11, 0.05, 'i'), (15, 0.0, 'o')]), 0, c([(7, -0.05, 's'), (10.5, 0.72, 'i'), (15, 0.64, 'o')]))),
        'head': (Ry(d(c([(7, -6, 's'), (11, 30, 'i'), (15, 24, 'o')]))),),
        'abd1': (Ry(d(c([(7, 20, 's'), (10.5, -58, 'i'), (14, -50, 'o')]))),),
        'abd2': (Ry(d(c([(6.5, 20, 's'), (9.7, -46, 'i'), (14, -40, 'o')]))),),
        'abd3': (Ry(d(c([(6, 18, 's'), (9.4, -30, 'i'), (14, -24, 'o')]))),),
        'sting': (Ry(d(c([(7, 34, 's'), (9.4, -20, 'i'), (10.6, 34, 's'), (13, 22, 'o')]))),),
    }
    wings(fk, f, amp=max(0.0, min(1.0, f / 2.0, (ATTACK_FRAMES - f) / 2.0)), mean=0.0, ph=0.8)   # eased in and out of rest
    spread = c([(7, 6, 's'), (10.5, 30, 'i'), (15, 24, 'o')])
    tuck = c([(7, -8, 's'), (10.5, -30, 'i'), (15, -22, 'o')])
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['ant1' + sfx] = (Ry(d(c([(7, -12, 's'), (11, 16, 'i'), (16, -5, 's')], 1.0))),)
        fk['ant2' + sfx] = (Ry(d(c([(7, -18, 's'), (11, 24, 'i'), (16, -7, 's')], 2.0))),)
        fk['mand' + sfx] = (Rz(s * d(c([(7, 14, 's'), (11, -8, 'i')]))),)
        for kind, k in (('f', 0.5), ('m', 0.8), ('h', 1.0)):
            # the legs swing out of the abdomen's way and forward
            fk[kind + 'femur' + sfx] = (Rx(s * d(spread * k)) @ Ry(d(tuck * k)),)
            fk[kind + 'tibia' + sfx] = (Ry(d(c([(7, 8, 's'), (11, -18, 'i'), (16, 6, 's')], 1.0) * k)),)
            fk[kind + 'tarsus' + sfx] = (Ry(d(c([(7, 10, 's'), (11.5, -20, 'i'), (17, 8, 's')], 1.5) * k)),)
    scales = {'sting': 1 + c([(8.5, 0.0, 's'), (10.5, 0.35, 'i'), (12.5, 0.0, 'o')])}
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: stinger trail and the flying glaive
FXC = (0.12, 1.0, 0.18)
GDIR = V((1, 0, -0.04)).normalized()
GSIDE = (Y * cos(d(32)) + Z * sin(d(32))).normalized()        # the disc is tilted so that it reads from the side too
GSPEED, GRAD, GSPIN = 0.34, 0.48, d(66)                       # units per frame, blade length, spin per frame
F0 = FIRE + 1                                                 # scene frame of the launch
_launch = []

def glaive_centre(fr):
    if not _launch:     # the first sample is taken at the launch frame: remember where the stinger tip is
        pb = bpy.data.objects['sonic_batRig'].pose.bones['sting']
        _launch.append(pb.tail.copy())
    return _launch[0] + GDIR * GSPEED * (fr - F0)

def blade(k):
    def seg(fr):
        c = glaive_centre(fr)
        a = GSPIN * (fr - F0) + k * pi / 2
        grow = min(1.0, 0.35 + (fr - F0) / 2.0)
        return c, c + (GDIR * cos(a) + GSIDE * sin(a)) * GRAD * grow
    return seg

def streak(fr):
    c = glaive_centre(fr)
    return c - GSIDE * 0.05, c + GSIDE * 0.05

def trails():
    out = [dict(bone='sting', window=(F0 - 2.75, F0 + 2.5), reach=0.9, sparks=0.03, fade=4.5)]
    out.append(dict(seg=streak, window=(F0, 24.5), reach=1.0, sparks=0.05, fade=6.0))
    for k in range(4):
        out.append(dict(seg=blade(k), window=(F0, 24.5), reach=1.0, sparks=0.12 if k % 2 == 0 else 0, fade=2.2,
                        color=(0.45, 1.0, 0.35) if k % 2 else FXC))
    return out

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels (the glaive, its trail and the glowing dots): the stock one
    also blooms the pale amber wings."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

UNIT = dict(
    slug='sonic_bat',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/sonic_bat_idle.png',
    describe='a giant armoured green wasp in flight with four amber veined wings and a curved serrated stinger',
    paint_style='iridescent dark green chitin armour plates with bronze-orange rims and points, small glowing green dots, big amber-orange eyes, translucent pale amber wings with brown veins, dark serrated scythe stinger, green and bronze spiny legs.',
    build=build,
    materials=MATS,
    limb_bones=('ffemur', 'ftibia', 'ftarsus', 'mfemur', 'mtibia', 'mtarsus', 'hfemur', 'htibia', 'htarsus'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
