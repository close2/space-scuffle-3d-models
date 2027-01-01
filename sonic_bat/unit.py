"""Glaive Wasp (sylvan_swarm, slug sonic_bat): a flying armoured wasp with long spread wings that barks a green sonic blast from its jaws.
Run: ../kit/unit.sh sonic_bat stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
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
MATS = MATERIALS + [dict(name='Wing', rough=0.5, coat=0.25)]     # membranes: plain colour, the paint supplies the veins
MATS[GLOW] = dict(name='Glow', color=L(0.20, 0.80, 0.16), emit=0.6, rough=0.3)     # softer than the kit's: flat neon beside the paint
WINGM = 6

# ------------------------------------------------------------------ body axis (side view, y = 0)
TH0, TH1 = V((0.76, 0, 1.36)), V((-0.16, 0, 1.44))          # thorax front and rear
TRAD = [(0, 0.23), (0.22, 0.34), (0.5, 0.40), (0.78, 0.39), (1, 0.27)]
TCUT = [0.0, 0.40, 0.72, 1.0]
ABD = [V((-0.24, 0, 1.44)), V((-0.60, 0, 1.60)), V((-1.02, 0, 1.73)), V((-1.42, 0, 1.74)), V((-1.72, 0, 1.60)),
       V((-1.90, 0, 1.40))]
ARAD = [(0, 0.12), (0.10, 0.30), (0.28, 0.46), (0.46, 0.50), (0.66, 0.40), (0.85, 0.22), (1, 0.11)]
AFINE = cr(ABD, 101)
ALEN = sum((q - p).length for p, q in zip(AFINE, AFINE[1:]))
NSEG = 6
SEGBONE = ['abd1', 'abd1', 'abd2', 'abd2', 'abd3', 'abd3']
ST = [ABD[-1], V((-2.08, 0, 1.22)), V((-2.14, 0, 0.98)), V((-1.98, 0, 0.74))]       # sting: a dark hook curving down
LIP = 0.10

def apos(t):
    return AFINE[max(0, min(100, int(round(t * 100))))].copy()

def adir(t):
    i = max(1, min(99, int(round(t * 100))))
    return (AFINE[i + 1] - AFINE[i - 1]).normalized()

def kv(keys, t):
    """Scalar version of the kit's keyed()."""
    return keyed([(a, (v, v)) for a, v in keys], max(0.0, min(1.0, t)))[0]

def arad(t):
    return kv(ARAD, t)

def tpos(t):
    return TH0.lerp(TH1, t) + Z * 0.02 * sin(pi * t)

def trad(t):
    return kv(TRAD, t)

def lipf(f):
    return 1.0 + LIP * f ** 2.5

def plate_col(t, th, co):
    top = mix(mix(DARK, PLATE, 0.45 + 0.55 * ss(0.0, 0.6, t)), SHEEN, 0.45 * ss(0.3, 1.0, sin(th)) * ss(0.15, 0.6, t))
    top = mix(top, BRONZE, ss(0.84, 0.97, t) * 0.85)
    bot = mix(UNDER, BRONZE, ss(0.85, 1.0, t) * 0.4)
    return mix(bot, top, ss(-0.6, -0.25, sin(th)))

SCALE_PROF = [(0, 0.62), (0.3, 0.95), (0.55, 1.0), (0.78, 0.72), (0.92, 0.34), (1, 0.03)]

def scale_col(t, th, co):
    c = mix(mix(mix(DARK, PLATE, 0.45 + 0.55 * t), SHEEN, 0.4 * ss(0.15, 0.7, t)), DARK, 0.5 * ss(0.25, 0.0, t))
    return mix(c, BRONZE, 0.9 * max(ss(0.62, 0.97, abs(cos(th))) * ss(0.25, 0.5, t), ss(0.85, 1, t)))

def scale(b, posf, dirf, radf, plen, t0, t1, ang, hw, bone_, lift=0.03):
    """One pointed armour plate lying on a body ring at angle `ang` (90 = dorsal): it wraps the ring, stands proud
    toward its rear point, which overhangs the next ring, and carries a raised copper rim along its rear edges."""
    R = radf(t1)
    a_ = radians(ang)
    ts0 = t0 + 0.12 * (t1 - t0)
    ts1 = t1 + 0.55 * R / plen
    K = 11
    pts, rad, left, right = [], [], [], []
    boxy = 1 + 0.046 * sin(2 * a_) ** 2
    for j in range(K):
        f = j / (K - 1)
        t = ts0 + (ts1 - ts0) * f
        tc = min(t, 1.0)
        tg = dirf(tc)
        up = V((-tg.z, 0, tg.x)); up = up if up.z > 0 else -up
        n = Y * cos(a_) + up * sin(a_)
        r = radf(tc) * boxy * (1 + LIP * min(1.0, (t - t0) / (t1 - t0)) ** 2.5)
        p = posf(tc) + tg * (t - tc) * plen + n * (r + lift * (0.35 + 0.65 * f))
        a = hw * R * kv(SCALE_PROF, f)
        pts.append(p); rad.append((a, 0.03))
        side = tg.cross(n)
        bend = -(1 - sqrt(1 - hw * hw)) / hw
        if f >= 0.38:
            left.append(p + side * a * 0.96 + n * (bend * a + 0.012))
            right.append(p - side * a * 0.96 + n * (bend * a + 0.012))
    tg = dirf(min(t1, 1.0))
    up = V((-tg.z, 0, tg.x)); up = up if up.z > 0 else -up
    n = Y * cos(a_) + up * sin(a_)
    b.tube(pts, rad, bone_, scale_col, up=n, n=12, e=2.0, bend=bend, capk=1.2)
    w = 0.02 * (R / 0.3) ** 0.5
    path = left + right[::-1][1:]
    m = len(path)
    b.tube(path, [w * (0.7 + 0.5 * sin(pi * i / (m - 1))) for i in range(m)], bone_,
           lambda t, th, co: mix(BRONZE, mix(BRONZE, TAN, 0.5), ss(0.2, 1, sin(th))), n=6, mat=HORN, up=n)

SCALES = ((90, 0.56, 0.040), (34, 0.50, 0.028), (146, 0.50, 0.028), (-18, 0.42, 0.020), (198, 0.42, 0.020))

def plate_ring(b, posf, dirf, radf, plen, t0, t1, bone_, n=22, flat=1.0, scales=True):
    """One armour ring that swells toward its rear lip, covered by five pointed plates (see scale)."""
    ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
    pts = [posf(t) for t in ts]
    rad = [(radf(t) * lipf(j / 6), radf(t) * flat * lipf(j / 6)) for j, t in enumerate(ts)]
    tg = (pts[-1] - pts[-2]).normalized()
    up = V((-tg.z, 0, tg.x))
    up = up if up.z > 0 else -up
    b.tube(pts, rad, bone_, plate_col, n=n, e=2.3, up=up, capk=0.3)
    if scales:
        for ang, hw, lift in SCALES:
            scale(b, posf, dirf, radf, plen, t0, t1, ang, hw, bone_, lift)

def build_thorax(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (0.0, 0, 1.40), (0.6, 0, 1.36), 'root')
    # underside core, then three overlapping armour plates from the neck back
    b.blob(TH0.lerp(TH1, 0.5) - Z * 0.05, (TH0 - TH1) * 0.5, 0.33, 0.31, 'body', UNDER, n=16, k=10, mat=BELLYM)
    for i in range(3):
        plate_ring(b, tpos, lambda t: (TH1 - TH0).normalized(), trad, 0.93, TCUT[i], TCUT[i + 1] + (0.04 if i < 2 else 0), 'body',
                   scales=i < 2)
    # petiole
    b.tube([TH1 + V((0.08, 0, 0)), TH1.lerp(ABD[0], 0.6), ABD[0] + V((-0.08, 0, 0.03))], [0.17, 0.11, 0.13], 'body',
           mix(DARK, BROWN, 0.3), n=10, k=6)
    for s in (1, -1):
        b.side = s
        for t, ang in ((0.20, 42), (0.52, 22), (0.56, 64), (0.86, 40)):
            a = radians(ang)
            n = V((0, cos(a), sin(a)))
            b.spot(tpos(t) + n * (trad(t) * 1.05 + 0.055), n, 0.032, 'body')
    b.side = 1

def build_abdomen(b):
    b.side = 1
    cuts = [0.0, 0.36, 0.66, 1.0]
    names = ['abd1', 'abd2', 'abd3']
    for i, nme in enumerate(names):
        bone(nme, apos(cuts[i]), apos(cuts[i + 1]), names[i - 1] if i else 'body')
    for i in range(NSEG):
        t0, t1 = i / NSEG, min((i + 1) / NSEG + 0.03, 1.0)
        plate_ring(b, apos, adir, arad, ALEN, t0, t1, SEGBONE[i], n=24, scales=0 < i < NSEG - 1)
    # glowing dots on the flanks and back, a drip under the belly
    for s in (1, -1):
        b.side = s
        for t, ang, r in ((0.24, 35, 0.036), (0.40, 62, 0.030), (0.42, 12, 0.028), (0.58, 38, 0.034), (0.74, 25, 0.028),
                          (0.74, 65, 0.024), (0.88, 40, 0.02)):
            a = radians(ang)
            dd = adir(t)
            up = V((-dd.z, 0, dd.x)); up = up if up.z > 0 else -up
            n = Y * cos(a) + up * sin(a)
            i = min(int(t * NSEG), NSEG - 1)
            b.spot(apos(t) + n * (arad(t) * lipf(t * NSEG - i) * 1.03 + 0.05), n, r, SEGBONE[i])
    b.side = 1
    for t, ln in ((0.36, 0.12), (0.52, 0.08)):
        p = apos(t) - Z * arad(t) * 0.98
        b.tube([p + Z * 0.03, p - Z * ln * 0.6, p - Z * ln], [0.014, 0.012, 0.024], SEGBONE[int(t * NSEG)], LIME, n=8, k=7, mat=GLOW,
               capk=1.0)
    # sting: a dark hook on its own bone, with two barbs on its back
    bone('sting', ST[0], ST[-1], 'abd3')
    b.blob(ST[0] + V((0.01, 0, 0.01)), adir(0.98) * 0.08, 0.13, 0.13, 'sting', mix(DARK, BRONZE, 0.4), n=10)
    up = V((1, 0, 0.15)).normalized()       # the cutting edge faces forward (inside of the curve)
    b.tube(ST, [(0.06, 0.10), (0.05, 0.105), (0.035, 0.075), (0.005, 0.009)], 'sting',
           lambda t, th, co: mix(mix(STING, DARK, 0.5 * ss(0, 1, sin(th))), BRONZE, 0.45 * ss(0.3, 0.95, -sin(th)) + 0.25 * ss(0.8, 1, t)),
           up=up, k=18, e=1.5, capk=3.0, n=12, mat=HORN)
    fine = cr(ST, 101)
    for t in (0.18, 0.42):
        i = int(t * 100)
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        out = V((-tg.z, 0, tg.x)); out = out if out.x < 0 else -out     # the back of the hook
        p = fine[i] + out * 0.08 * (1 - 0.5 * t)
        b.spine(p, p + out * 0.13 * (1 - 0.4 * t) - tg * 0.10, 0.04 * (1 - 0.4 * t), 'sting', c0=STING, c1=BRONZE)

HC = V((1.04, 0, 1.25))
HD = V((0.85, 0, -0.52)).normalized()        # from crown to mouth
HF = V((-HD.z, 0, HD.x))                     # the brow side of the head
MUZZLE = V((1.50, 0, 0.90))                  # where the sonic blast leaves: just in front of the mandible tips

def build_head(b):
    b.side = 1
    hd, F = HD, HF
    bone('head', (0.82, 0, 1.33), (1.27, 0, 1.08), 'body')
    bone('fx_muzzle', MUZZLE, MUZZLE + X * 0.1, 'head')     # mark for the game: origin and direction of the blast
    b.blob((0.82, 0, 1.33), (0.10, 0, -0.03), 0.17, 0.17, 'body', mix(DARK, BROWN, 0.4), n=10)       # neck
    armour = mix(DARK, PLATE, 0.55)
    # skull: broad and flat-topped, wider than it is long
    b.tube([HC - hd * 0.25, HC - hd * 0.10, HC + hd * 0.08, HC + hd * 0.26],
           [(0.22, 0.17), (0.35, 0.25), (0.33, 0.23), (0.17, 0.12)], 'head',
           lambda t, th, co: mix(mix(UNDER, armour, ss(-0.5, 0.1, sin(th))), SHEEN, 0.3 * ss(0.5, 1, sin(th))),
           up=F, k=12, n=20, e=2.7)
    # crown shield with a copper rim, a centre keel, and the clypeus stepping down to the mouth
    b.tube([HC - hd * 0.27 + F * 0.15, HC - hd * 0.06 + F * 0.215, HC + hd * 0.13 + F * 0.17],
           [(0.13, 0.03), (0.215, 0.045), (0.11, 0.03)], 'head', rim(mix(armour, PLATE, 0.5), BRONZE, 0.5), up=F, k=8, n=14, e=2.6, bend=-0.3)
    b.tube([HC - hd * 0.22 + F * 0.20, HC - hd * 0.04 + F * 0.265, HC + hd * 0.12 + F * 0.20], [(0.03, 0.02), (0.04, 0.03), (0.02, 0.015)],
           'head', mix(PLATE, SHEEN, 0.5), up=F, k=7, n=8)
    b.blob(HC + hd * 0.20 + F * 0.085, hd * 0.09, 0.12, 0.045, 'head', rim(armour, BRONZE, 0.5), up=F, e=2.8, k=7)
    b.blob(HC + hd * 0.30 + F * 0.005, hd * 0.06, 0.09, 0.05, 'head', mix(BRONZE, BROWN, 0.5), up=F, e=2.8, k=7)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        # compound eye on the upper side of the head, a ridged brow over it and a dark socket rim behind it
        ec = HC + hd * 0.05 + F * 0.075 + Y * 0.275
        b.blob(ec, hd * 0.145 + Y * 0.03, 0.10, 0.115, 'head',
               lambda t, th, co: mix(L(1.0, 0.60, 0.07), L(0.72, 0.24, 0.03), ss(0.35, 1.0, abs(2 * t - 1))),
               up=F, n=18, k=12, mat=EYE)
        b.blob(ec - hd * 0.02 - Y * 0.045 - F * 0.035, hd * 0.185 + Y * 0.03, 0.10, 0.125, 'head', DARK, up=F, n=14, k=10)
        r0, r1 = HC - hd * 0.20 + F * 0.20 + Y * 0.17, HC + hd * 0.22 + F * 0.13 + Y * 0.20
        b.tube([r0, r0.lerp(r1, 0.5) + F * 0.035 + Y * 0.035, r1], [0.035, 0.048, 0.03], 'head',
               lambda t, th, co: mix(mix(PLATE, BRONZE, 0.7), TAN, 0.3 * ss(0.3, 1, sin(th))), up=F, k=13, n=8, mat=HORN,
               mod=lambda t, th: 1 + 0.35 * sin(t * pi * 5) ** 2)
        b.spot(HC - hd * 0.13 + F * 0.255 + Y * 0.085, F, 0.022, 'head')
        # mandibles: short jagged hooks closing under the mouth
        mn = 'mand' + sfx
        M0 = HC + hd * 0.29 - F * 0.03 + Y * 0.13
        M1 = M0 + hd * 0.19 - F * 0.13 + Y * -0.02
        bone(mn, M0, M1, 'head', s)
        b.blob(M0, hd * 0.05, 0.06, 0.06, mn, mix(DARK, BRONZE, 0.4), n=8, k=6)
        b.tube([M0, M0 + hd * 0.11 - F * 0.04 + Y * 0.04, M1 + Y * 0.01, M1 + hd * 0.01 - F * 0.09 + Y * -0.06],
               [(0.055, 0.04), (0.06, 0.042), (0.04, 0.028), (0.005, 0.005)], mn,
               lambda t, th, co: mix(mix(DARK, PLATE, 0.5), BRONZE, ss(0.25, 0.9, t)), up=Y, k=12, n=8, e=1.7, capk=2.5, mat=HORN)
        for t in (0.3, 0.52, 0.72):
            p = M0.lerp(M1, t) + Y * -0.03
            b.spine(p, p + Y * -0.055 - F * 0.03, 0.024, mn, c0=BRONZE, c1=TAN)
        # feelers: two bones; a green stalk, then orange beads to the tip
        P = [HC - hd * 0.02 + F * 0.21 + Y * 0.115, V((1.30, 0.20, 1.66)), V((1.58, 0.30, 1.64)), V((1.84, 0.38, 1.43))]
        a1, a2 = 'ant1' + sfx, 'ant2' + sfx
        bone(a1, P[0], P[1].lerp(P[2], 0.4), 'head', s); bone(a2, P[1].lerp(P[2], 0.4), P[3], a1, s)
        b.blob(P[0], F * 0.04, 0.05, 0.05, 'head', mix(DARK, PLATE, 0.6), n=8, k=6)

        def antw(t, co, a1=a1, a2=a2):
            w = ss(0.38, 0.55, t)
            return [(a1, 1 - w), (a2, w)]
        beads = 9
        b.tube(P, [0.034, 0.032, 0.030, 0.014], antw,
               lambda t, th, co: mix(mix(PLATE, BROWN, 0.3), mix(ORANGE, BROWN, 0.2), ss(0.38, 0.62, t)), n=7, up=Y,
               k=beads * 4 + 1, mod=lambda t, th: 0.72 + 0.5 * sin(t * pi * beads) ** 2 if t > 0.4 else 1.0, mat=HORN, S=0.2)
    b.side = 1

# hip, knee, ankle, toe of the dangling legs (left side)
LEGS = {'f': (V((0.58, 0.22, 1.10)), V((0.96, 0.60, 1.00)), V((1.06, 0.70, 0.54)), V((1.20, 0.74, 0.30))),
        'm': (V((0.30, 0.24, 1.08)), V((0.38, 0.78, 1.00)), V((0.30, 0.92, 0.48)), V((0.30, 1.00, 0.22))),
        'h': (V((0.02, 0.22, 1.10)), V((-0.28, 0.70, 1.04)), V((-0.62, 0.84, 0.54)), V((-0.80, 0.90, 0.28)))}

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    H, K, A, T = LEGS[kind]
    fe, ti, ta = (kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = {'f': 1.0, 'm': 1.05, 'h': 1.12}[kind]
    b.tube([(H.x, 0.06, H.z + 0.10), H], [0.14, 0.10], 'body', lambda t, th, co: mix(UNDER, BROWN, t), up=X, k=5)
    b.blob(H, (K - H).normalized() * 0.09, 0.10, 0.10, fe, mix(DARK, BRONZE, 0.35), up=nrm)

    def fcol(t, th, co):
        c = mix(mix(DARK, PLATE, 0.7), SHEEN, 0.35 * ss(0.2, 1.0, sin(th)))
        return mix(c, mix(BRONZE, BROWN, 0.4), max(ss(0.08, 0.0, t), ss(0.86, 1.0, t)))
    # thigh: a thick armoured club
    b.seg(H, K, [(0, (0.075 * sc, 0.085 * sc)), (0.35, (0.115 * sc, 0.135 * sc)), (0.85, (0.085 * sc, 0.09 * sc)),
                 (1, (0.095 * sc, 0.095 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.6)
    fd = (K - H).normalized()
    for t in (0.4, 0.68):
        p = H.lerp(K, t) + Z * 0.10 * sc
        b.spine(p, p + Z * 0.10 + fd * 0.09, 0.034, fe, c0=PLATE, c1=BRONZE)
    b.blob(K, fd * 0.08, 0.095 * sc, 0.095 * sc, ti, mix(DARK, BRONZE, 0.4), up=nrm)
    tk = [(0, (0.08 * sc,) * 2), (0.25, (0.10 * sc,) * 2), (0.6, (0.075 * sc,) * 2), (0.72, (0.055 * sc,) * 2),
          (0.93, (0.05 * sc,) * 2), (1, (0.068 * sc,) * 2)]
    b.seg(K, A, tk, 16, ti, lambda t, th, co: mix(mix(mix(DARK, PLATE, 0.8), PLATE, 0.3), mix(BRONZE, BROWN, 0.5),
                                                  max(ss(0.5, 0.75, t) * 0.7, ss(0.9, 1.0, t))), up=nrm, n=12, e=2.6)
    td = (A - K).normalized()
    back = nrm.cross(td)
    for t, ln in ((0.18, 0.15), (0.40, 0.13), (0.62, 0.10)):
        p = K.lerp(A, t) - back * 0.07 * sc
        b.spine(p, p - back * ln + td * 0.09, 0.036, ti, c0=PLATE, c1=BRONZE)
    for sg in (1, -1):
        p = K.lerp(A, 0.95)
        b.spine(p, p + nrm * sg * 0.10 + td * 0.07, 0.026, ti, c0=BROWN, c1=TAN)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.40, 0.058), (0.36, 0.72, 0.052), (0.68, 1.0, 0.046)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(mix(BRONZE, BROWN, 0.6), BROWN, t),
               k=5, n=8, capk=0.5)
    sd = d.cross(nrm).normalized()
    for sg in (1, 0, -1):       # three claws
        b.spine(T - d * 0.03, T + d * 0.17 + nrm * sg * 0.09 + sd * 0.07, 0.03, ta, c0=BROWN, c1=TAN,
                mid=T + d * 0.10 + nrm * sg * 0.055 - sd * 0.03)

# wings: root, length, sweep back and dihedral in degrees; the forewing has a lagging outer bone
def wing_tip(R, ln, sweep, dih):
    sw, dh = radians(sweep), radians(dih)
    return R + V((-sin(sw) * cos(dh), cos(sw) * cos(dh), sin(dh))) * ln

WF0 = V((0.44, 0.25, 1.67)); WF1 = wing_tip(WF0, 3.5, 20, 12)
WH0 = V((0.10, 0.25, 1.64)); WH1 = wing_tip(WH0, 2.45, 40, 7)
WMID = 0.48
WTHICK = 0.011              # half thickness of a membrane: thinner shells get their normals flipped by the kit

def wing_surface(b, R, T, chord, bone_, nveins):
    span = T - R
    ln = span.length
    sd = span.normalized()
    up = V((0.06, -0.1, 1.0))
    up = (up - sd * up.dot(sd)).normalized()
    ch = sd.cross(up)                      # toward the leading edge (+x-ish)
    if ch.x < 0:
        ch = -ch
    prof = [(0, 0.035), (0.10, 0.09), (0.35, 0.70 * chord), (0.62, chord), (0.84, 0.88 * chord), (0.94, 0.62 * chord),
            (1, 0.30 * chord)]
    k = 33
    ts = [i / (k - 1) for i in range(k)]
    # the leading edge stays straight: the path is shifted back by the half chord
    lead = lambda t: R + sd * ln * t + up * 0.02 * ln * sin(pi * t)
    pts = [lead(t) - ch * kv(prof, t) for t in ts]
    b.tube(pts, [(kv(prof, t), WTHICK) for t in ts], bone_,
           lambda t, th, co: mix(mix(WING, WING_D, 0.25 + 0.5 * ss(0.4, 0.0, t)), WING_D, 0.7 * abs(cos(th)) ** 6),
           n=12, up=up, capk=10.0, mat=WINGM, e=2.0)
    # veins: the leading edge rod, long veins fanning from the root and cross veins
    vcol = lambda t, th, co: mix(VEIN, WING_D, 0.5 * t)
    b.tube([lead(t) - ch * 0.02 for t in (0, 0.25, 0.5, 0.75, 0.97)], [0.045, 0.036, 0.028, 0.02, 0.01], bone_, vcol, n=6, k=17,
           mat=HORN, up=up)
    for j in range(nveins):
        f = (j + 1) / (nveins + 1)
        vp = [lead(t) - ch * kv(prof, t) * 2 * f * (1.0 if t > 0.15 else t / 0.15) for t in (0.02, 0.2, 0.45, 0.7, 0.92 - 0.1 * abs(f - 0.5))]
        b.tube(vp, [0.022, 0.02, 0.018, 0.016, 0.012], bone_, vcol, n=5, k=17, mat=HORN, up=up)
    for t in (0.26, 0.40, 0.53, 0.65, 0.76, 0.86)[:nveins + 2]:
        c = kv(prof, t)
        dt = 0.05
        b.tube([lead(t), lead(t + dt * 0.5) - ch * c * 0.7, lead(t - dt * 0.3) - ch * c * 1.35, lead(t + dt * 0.2) - ch * c * 1.95],
               [0.016, 0.016, 0.015, 0.012], bone_, vcol, n=5, k=9, mat=HORN, up=up)

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    f1, f2, h1 = 'wingF' + sfx, 'wingF2' + sfx, 'wingH' + sfx
    mid = WF0.lerp(WF1, WMID)
    bone(f1, WF0, mid, 'body', s); bone(f2, mid, WF1, f1, s); bone(h1, WH0, WH1, 'body', s)
    for R, T, bn in ((WF0, WF1, f1), (WH0, WH1, h1)):
        d = (T - R).normalized()
        b.blob(R - d * 0.03, d * 0.10, 0.09, 0.08, 'body', mix(BRONZE, BROWN, 0.3), n=10, k=6)
        b.tube([R + d * 0.02, R + d * 0.24], [0.06, 0.045], bn, mix(BRONZE, BROWN, 0.5), n=8, k=4, mat=HORN)

    def fw(t, co):
        u = (co - WF0).dot((WF1 - WF0).normalized()) / (WF1 - WF0).length
        w = ss(WMID - 0.12, WMID + 0.12, u)
        return [(f1, 1 - w), (f2, w)]
    wing_surface(b, WF0, WF1, 0.36, fw, 4)
    wing_surface(b, WH0, WH1, 0.27, h1, 3)

def build(b):
    build_thorax(b)
    build_abdomen(b)
    build_head(b)
    for s in (1, -1):
        build_wings(b, s)
        for kind in 'fmh':
            build_leg(b, s, kind)
    b.side = 1

# The kit recomputes face normals for the whole mesh, which can turn a thin closed shell inside out. Each wing
# membrane is a closed tube: if its signed volume is negative its faces point inward, so flip them back.
_assemble = unitkit.assemble

def assemble(build_fn, name):
    ob, arm = _assemble(build_fn, name)
    me = ob.data
    hind = {g.index for g in ob.vertex_groups if g.name.startswith('wingH')}
    shells = {}
    for p in me.polygons:
        if p.material_index != WINGM:
            continue
        v = me.vertices[p.vertices[0]]
        key = (p.center.y > 0, any(g.group in hind for g in v.groups))
        shells.setdefault(key, []).append(p)
    for key, polys in sorted(shells.items()):
        c = sum((p.center for p in polys), V((0, 0, 0))) / len(polys)
        vol = sum((p.center - c).dot(p.normal) * p.area for p in polys) / 3
        print('UNIT wing shell', key, 'faces', len(polys), 'volume %.4f' % vol, 'FLIPPED' if vol < 0 else 'ok', flush=True)
        if vol < 0:
            for p in polys:
                p.flip()
    me.update()
    return ob, arm

unitkit.assemble = assemble

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 12, 24, 1.7
BEAT = 4                    # frames per wing beat
d = radians
LEG_LAG = {'f': 0.0, 'm': 0.7, 'h': 1.4}

def wings(fk, f, amp=1.0, mean=6.0, ph=0.0):
    """Fast beats about the body axis around the spread position; the outer forewing and the hind wing lag."""
    wb = 2 * pi * f / BEAT + ph
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wingF' + sfx] = (Rx(s * d(mean + 26 * amp * sin(wb))) @ Ry(d(7 * amp * cos(wb))),)
        fk['wingF2' + sfx] = (Rx(s * d(14 * amp * sin(wb - 1.1))),)
        fk['wingH' + sfx] = (Rx(s * d(mean * 0.6 + 22 * amp * sin(wb - 0.6))) @ Ry(d(6 * amp * cos(wb - 0.6))),)

def fly(f):
    """Forward flight: nose down, the body bobbing once per loop and shaking with each of the three wing beats, the
    abdomen, sting, tucked legs and feelers trailing and swaying behind the body's motion."""
    w = 2 * pi * (f % NF) / NF
    wb = 2 * pi * f / BEAT
    fk = {
        'body': (Ry(d(8) + d(1.5) * sin(w + 0.6)) @ Rx(d(2.0) * sin(w)), (0, 0.02 * sin(w), 0.06 * sin(w) - 0.02 * sin(wb))),
        'head': (Ry(d(-4) + d(2.0) * sin(w - 0.5)) @ Rz(d(3) * sin(w + 0.4)),),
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
            fk[kind + 'femur' + sfx] = (Ry(d(12) + d(5) * sin(ph - 0.8)) @ Rx(s * d(-10 + 3 * sin(ph))),)
            fk[kind + 'tibia' + sfx] = (Ry(d(10) + d(7) * sin(ph - 1.6)),)
            fk[kind + 'tarsus' + sfx] = (Ry(d(8) + d(9) * sin(ph - 2.4)),)
    return fk, planted, {}

IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: twelve fast wing beats with the outer forewing and the hind
    wing lagging, the body bobbing and yawing slowly and shaking with each beat, the abdomen curling under and the
    sting flicking, the legs dangling and paddling, the feelers sweeping and the jaws working twice (frames 14-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    wb = 2 * pi * f / BEAT
    chew = curve([(0, 0, 's'), (14, 0, 's'), (18, 1, 's'), (22, 0.1, 's'), (26, 1, 's'), (30, 0.1, 's'), (34, 0, 's'),
                  (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'body': (Rz(d(7.0) * sin(w)) @ Ry(d(4.0) * osc(w, 1.0)) @ Rx(d(4.0) * osc(w, 0.5)),
                 (0, 0, 0.12 * sin(w) - 0.025 * sin(wb))),
        'head': (Rz(d(9.0) * osc(w, 0.8)) @ Ry(d(5.0) * osc(2 * w, 0.6)),),
        'abd1': (Ry(d(6.0) * osc(2 * w, 0.9)) @ Rz(d(4.0) * osc(w, 0.6)),),
        'abd2': (Ry(d(7.0) * osc(2 * w, 1.6)) @ Rz(d(5.0) * osc(w, 1.3)),),
        'abd3': (Ry(d(8.0) * osc(2 * w, 2.3)) @ Rz(d(6.0) * osc(w, 2.0)),),
        'sting': (Ry(d(12.0) * osc(2 * w, 3.0)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['wingF' + sfx] = (Rx(s * d(26 * sin(wb))) @ Ry(d(7 * (cos(wb) - 1))),)
        fk['wingF2' + sfx] = (Rx(s * d(14 * osc(wb, 1.1))),)
        fk['wingH' + sfx] = (Rx(s * d(22 * osc(wb, 0.6))) @ Ry(d(6 * (cos(wb - 0.6) - cos(0.6)))),)
        fk['ant1' + sfx] = (Ry(d(9) * osc(w, 1.2 + o)) @ Rz(s * d(6) * osc(2 * w, 0.4 + o)),)
        fk['ant2' + sfx] = (Ry(d(13) * osc(w, 2.0 + o)) @ Rz(s * d(7) * osc(2 * w, 1.5)),)
        fk['mand' + sfx] = (Rz(s * d(26) * chew),)
        for kind, lag in LEG_LAG.items():
            ph = lag + o
            fk[kind + 'femur' + sfx] = (Ry(d(8) * osc(2 * w, ph + 0.8)) @ Rx(s * d(5) * osc(w, ph)),)
            fk[kind + 'tibia' + sfx] = (Ry(d(11) * osc(2 * w, ph + 1.6)),)
            fk[kind + 'tarsus' + sfx] = (Ry(d(14) * osc(2 * w, ph + 2.4)),)
    return fk, planted, {}

FIRE = 10.0     # pose frame at which the blast leaves the jaws

def attack(f):
    """Sonic blast: hovering, the wasp rears back with its head up and jaws closing (0-6), then lunges, drops its
    head, throws the jaws wide and barks the blast (7-10, it leaves at 10), holds, and settles back to rest by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(6, -10, 's'), (10, 8, 'i'), (15, 5, 'o')]))),
                 (c([(6, -0.24, 's'), (10, 0.20, 'i'), (15, 0.13, 'o')]), 0, c([(6, 0.10, 's'), (10, -0.10, 'i'), (15, -0.05, 'o')]))),
        'head': (Ry(d(c([(6, -14, 's'), (10, 5, 'i'), (15, 3, 'o')]))),),
        'abd1': (Ry(d(c([(6, 10, 's'), (10, -14, 'i'), (15, -8, 'o')]))),),
        'abd2': (Ry(d(c([(6, 10, 's'), (10.5, -12, 'i'), (15.5, -7, 'o')]))),),
        'abd3': (Ry(d(c([(6, 8, 's'), (11, -10, 'i'), (16, -6, 'o')]))),),
        'sting': (Ry(d(c([(6, 10, 's'), (11.5, -14, 'i'), (16.5, -6, 'o')]))),),
    }
    wings(fk, f, amp=max(0.0, min(1.0, f / 2.0, (ATTACK_FRAMES - f) / 2.0)),      # eased in and out of rest
          mean=c([(6, -8, 's'), (10, 14, 'i'), (15, 9, 'o')]), ph=0.8)
    spread = c([(6, -6, 's'), (10, 22, 'i'), (15, 16, 'o')])
    tuck = c([(6, 10, 's'), (10, -24, 'i'), (15, -16, 'o')])
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['ant1' + sfx] = (Ry(d(c([(6, 8, 's'), (10, -26, 'i'), (16, -8, 's')], 0.5))),)
        fk['ant2' + sfx] = (Ry(d(c([(6, 12, 's'), (10, -34, 'i'), (16, -10, 's')], 1.5))),)
        fk['mand' + sfx] = (Rz(s * d(c([(6, -6, 's'), (9.5, 40, 'i'), (15, 30, 'o')]))),)
        for kind, k in (('f', 1.0), ('m', 0.8), ('h', 0.6)):
            # the legs pull in on the wind-up and kick out and back with the lunge
            fk[kind + 'femur' + sfx] = (Rx(s * d(spread * k)) @ Ry(d(tuck * k)),)
            fk[kind + 'tibia' + sfx] = (Ry(d(c([(6, 8, 's'), (10, -18, 'i'), (16, 6, 's')], 1.0) * k)),)
            fk[kind + 'tarsus' + sfx] = (Ry(d(c([(6, 10, 's'), (10.5, -20, 'i'), (17, 8, 's')], 1.5) * k)),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect: sonic wave fronts from the jaws
FXC = (0.12, 1.0, 0.18)
F0 = FIRE + 1                                                 # scene frame of the launch
PSPEED, PGAP, PLIFE, HALF = 0.15, 2.5, 7.0, d(46)             # units per frame, frames between waves, frames a wave lives
_muzzle = []

def muzzle():
    """Origin and direction of the blast: the fx_muzzle mark as it stands at the launch frame (the first sample)."""
    if not _muzzle:
        pb = bpy.data.objects['sonic_batRig'].pose.bones['fx_muzzle']
        _muzzle.append((pb.head.copy(), (pb.tail - pb.head).normalized()))
    return _muzzle[0]

def wave(k, vertical, sg):
    """Half of one expanding wave front: from the arc's end (inner) to its centre on the blast axis (outer)."""
    t0 = F0 + k * PGAP

    def seg(fr):
        m, dr = muzzle()
        side = dr.cross(Y).normalized() if vertical else Y
        # each wave lies in its own slightly rolled plane: Cycles drops exactly coincident transparent faces
        side = Matrix.Rotation(d(9) * (k - 1) + d(4), 3, dr) @ side
        r = 0.22 + PSPEED * (fr - t0)
        return m + (dr * cos(HALF) + side * sg * sin(HALF)) * r, m + dr * r
    return seg

def trails():
    out = []
    for k in range(3):
        t0 = F0 + k * PGAP
        for vertical in (False, True):
            for sg in (1, -1):
                out.append(dict(seg=wave(k, vertical, sg), window=(t0, min(t0 + PLIFE, 24.75)), reach=1.0, fade=3.0,
                                sparks=0.10 if (not vertical and sg > 0) else 0,
                                color=(0.45, 1.0, 0.35) if vertical else FXC))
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
    describe='a giant armoured green wasp in flight with four long narrow amber veined wings spread out sideways and a dark curved sting',
    paint_style='iridescent dark green chitin armour: overlapping pointed plates with raised copper-orange rims, small glowing green dots, a broad dark green armoured head with two big amber-orange compound eyes on its sides and orange-tipped segmented feelers, translucent pale amber wings with brown veins, dark hooked sting, sturdy green and bronze spiny legs with claws.',
    build=build,
    materials=MATS,
    limb_bones=('ffemur', 'ftibia', 'ftarsus', 'mfemur', 'mtibia', 'mtarsus', 'hfemur', 'htibia', 'htarsus', 'wingF', 'wingH'),
    legs=[],
    frame=((-0.15, 0, 1.8), 4.0),      # the body fills about half the picture; the beating wing tips still fit
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
