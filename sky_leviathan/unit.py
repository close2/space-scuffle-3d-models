"""Sky Leviathan (sylvan_swarm): a massive armoured bio-flyer. A fat body shingled with pointed plates, a shield head
with a beard of armoured tentacles, two bone-and-membrane wings. Run: ../kit/unit.sh sky_leviathan nopaint stills quick"""
import sys, os, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *

X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

# ------------------------------------------------------------------ colours and materials
PG = L(0.17, 0.34, 0.23); PG_L = L(0.34, 0.54, 0.33); PG_D = L(0.07, 0.17, 0.14)       # plate greens
PBR = L(0.46, 0.29, 0.18); PBR_L = L(0.68, 0.50, 0.32); PBR_D = L(0.26, 0.17, 0.12)    # plate rims, wing bones
BLUE = L(0.13, 0.25, 0.29)                                                             # belly
HTAN = L(0.82, 0.70, 0.48)                                                             # horn tips
MEM = L(0.19, 0.36, 0.17); MEM_L = L(0.33, 0.54, 0.25); MEM_D = L(0.25, 0.22, 0.13)    # wing membrane
SUCK = L(0.66, 0.55, 0.32)                                                             # tentacle undersides
AMB = L(1.0, 0.55, 0.08)
MATS = list(MATERIALS) + [dict(name='Amber', color=AMB, emit=1.4, rough=0.3)]
# paint pass: the stock neon lime flares beside the painted plates, so the pustules, eyes and slime glow softer and darker
MATS[GLOW] = dict(name='Glow', color=L(0.20, 0.74, 0.16), emit=0.7, rough=0.3)
AMBM = 6

# ------------------------------------------------------------------ body
BX0, BX1 = -1.55, 0.80
BR = [(0, (0.46, 0.42)), (0.10, (0.64, 0.57)), (0.40, (0.76, 0.64)), (0.72, (0.71, 0.60)), (1, (0.52, 0.44))]

def bax(t):
    """Body axis, t = 0 at the rear rim, 1 at the neck."""
    return V((BX0 + (BX1 - BX0) * t, 0, 1.70 + 0.10 * sin(pi * t) - 0.08 * t))

def brad(t):
    return keyed(BR, max(0.0, min(1.0, t)))

def bsurf(t, phi, lift=0.0):
    r = brad(t)
    return bax(t) + V((0, (r[0] + lift) * cos(phi), (r[1] + lift) * sin(phi)))

def bnorm(t, phi):
    r = brad(t)
    return V((0, cos(phi) / r[0], sin(phi) / r[1])).normalized()

def bw(t, co):
    """Body weights by station: 'body' in front, 'rear1' and 'rear2' behind."""
    u = (co.x - BX0) / (BX1 - BX0)
    w2 = ss(0.34, 0.16, u)
    w1 = ss(0.60, 0.42, u) * (1 - w2)
    return [('body', 1 - w1 - w2), ('rear1', w1), ('rear2', w2)]

def plate_col(seed):
    rnd = random.Random(seed)
    warm, light = rnd.uniform(0.15, 0.65), rnd.uniform(0.1, 0.7)

    def col(t, th, co):
        base = mix(PG_D, mix(PG, PG_L, light * ss(0.2, 0.7, t)), ss(0.0, 0.45, t))
        base = mix(base, PBR, warm * ss(0.3, 1.0, t))
        edge = ss(0.45, 0.92, abs(cos(th)))
        tip = ss(0.62, 1.0, t)
        return mix(base, mix(PBR, PBR_L, max(tip, 0.6 * ss(0.85, 1.0, abs(cos(th))))), max(edge * 0.95, tip))
    return col

def plate(b, t, phi, w, ln, bone_, seed, lift=0.075):
    """One pointed shingle lying on the body at station t and angle phi, its tip toward the rear and lifted."""
    ts = [t + ln * f for f in (0.5, 0.15, -0.25, -0.62)]
    lf = [0.0, lift * 0.55, lift * 0.9, lift * 1.15]
    b.tube([bsurf(tt, phi, l) for tt, l in zip(ts, lf)],
           [(w * 0.7, 0.025), (w, 0.045), (w * 0.9, 0.04), (w * 0.3, 0.018)], bone_, plate_col(seed),
           up=bnorm(t, phi), k=9, n=12, e=2.5, bend=-0.3, capk=5.0)

NBAND, NPL = 8, 6
PHI0, PHI1 = d(-28), d(208)

def gill(t, phi):
    return 0.17 < t < 0.40 and (phi < d(20) or phi > d(160))

def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', bax(0.50), bax(0.85), 'root')
    bone('rear1', bax(0.50), bax(0.25), 'body')
    bone('rear2', bax(0.25), bax(0.0), 'rear1')
    ts = [i / 24 for i in range(25)]

    def col(t, th, co):
        ribs = 0.5 + 0.5 * sin(t * pi * 26)
        belly = mix(BLUE, mix(PG_D, BLUE, 0.4), ribs * 0.6)
        return mix(belly, mix(PG_D, PBR_D, 0.25), ss(-0.35, 0.05, sin(th)))
    b.tube([bax(t) for t in ts], [brad(t) for t in ts], bw, col, n=24, e=2.0, capk=0.25,
           mat=lambda t, th: BELLYM if sin(th) < -0.3 else CHITIN,
           mod=lambda t, th: 1 + 0.035 * ss(-0.2, -0.6, sin(th)) * sin(t * pi * 26))
    # dark hollow of the open rear end
    b.blob(bax(0.0) - X * 0.02, X * 0.10, 0.30, 0.27, 'rear2', mix(PG_D, (0, 0, 0), 0.6), n=14, k=6)
    # shingled plates: staggered bands, none over the gill openings low on the rear flanks
    for i in range(NBAND):
        t = 0.075 + 0.905 * i / (NBAND - 1)
        r = brad(t)
        step = (PHI1 - PHI0) / NPL
        w = step * (r[0] + r[1]) / 2 * 0.66
        for j in range(NPL + (i % 2)):
            phi = PHI0 + step * (j + 0.5 - 0.5 * (i % 2))
            if gill(t, phi):
                continue
            plate(b, t, phi, w, 0.24, bw, 100 * i + j, lift=0.10)
    for s in (1, -1):
        b.side = s
        # gills: amber slits between dark ribs
        for q in range(5):
            t = 0.215 + 0.038 * q
            lo, hi = bsurf(t - 0.012, d(-24), 0.012), bsurf(t + 0.012, d(10), 0.012)
            b.blob(lo.lerp(hi, 0.5), (hi - lo) * 0.5, 0.024, 0.022, bw, AMB, up=bnorm(t, d(-8)), n=8, k=7, mat=AMBM)
            lo, hi = bsurf(t + 0.007, d(-30), 0.02), bsurf(t + 0.031, d(14), 0.02)
            b.tube([lo, lo.lerp(hi, 0.5) + Y * 0.02, hi], [0.02, 0.026, 0.018], bw, mix(PBR_D, PG_D, 0.4), n=6, k=7)
        # slime under the gills and on the flank
        for t, phi, ln in ((0.25, d(-30), 0.16), (0.31, d(-33), 0.09), (0.60, d(-26), 0.11)):
            p = bsurf(t, phi, 0.0)
            b.blob(p, X * 0.05, 0.05, 0.03, bw, LIME, up=bnorm(t, phi), n=8, k=6, mat=GLOW)
            b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.012, 0.01, 0.022], bw, LIME, n=8, k=7, mat=GLOW, capk=1.0)
        # glowing spots on the plates
        for i, j, r in ((1, 4, 0.035), (2, 2, 0.045), (3, 4, 0.03), (4, 1, 0.05), (5, 3, 0.04), (6, 2, 0.035),
                        (7, 4, 0.03), (0, 3, 0.03)):
            t = 0.075 + 0.905 * i / (NBAND - 1) - 0.01
            phi = PHI0 + (PHI1 - PHI0) / NPL * (j + 0.5 - 0.5 * (i % 2))
            if phi > pi / 2:
                phi = pi - phi
            b.spot(bsurf(t, phi, 0.105), bnorm(t, phi), r * 0.8, bw, ring=PG_D)
        # horns: flank and back
        for t, phi, ln, r in ((0.86, 48, 0.24, 0.055), (0.74, 14, 0.34, 0.07), (0.66, 66, 0.30, 0.06),
                              (0.52, 8, 0.36, 0.075), (0.47, 60, 0.34, 0.065), (0.33, 40, 0.26, 0.055),
                              (0.26, 72, 0.28, 0.06), (0.10, 55, 0.22, 0.05)):
            phi = d(phi)
            p = bsurf(t, phi, 0.08)
            nn = bnorm(t, phi)
            b.spine(p, p + nn * ln - X * ln * 0.25, r, bw, c0=PBR, c1=HTAN, mid=p + nn * ln * 0.55 - X * ln * 0.03)
        # ragged frill around the open rear
        for phi, ln in ((-52, 0.30), (-24, 0.36), (6, 0.30), (34, 0.40), (62, 0.32), (84, 0.42)):
            phi = d(phi)
            p0 = bsurf(0.07, phi, 0.02)
            nn = bnorm(0.0, phi)
            p1 = bsurf(0.0, phi, 0.0) - X * ln + nn * (0.10 + 0.2 * ln)
            b.tube([p0, p0.lerp(p1, 0.5) + nn * 0.05, p1], [(0.15, 0.03), (0.13, 0.028), (0.012, 0.01)], 'rear2',
                   plate_col(int(phi * 50) + 7), up=nn, k=8, n=10, e=2.4, bend=-0.25, capk=2.5)
    b.side = 1

# ------------------------------------------------------------------ head and tentacles
H0, H1 = bax(1.0), V((1.42, 0, 1.36))
HD = (H1 - H0).normalized()
HF = V((-HD.z, 0, HD.x))    # the head's dorsal direction

# tentacles (left side): path, base radius, plated?
TENT = {
    'o': ([(1.38, 0.25, 1.42), (1.90, 0.52, 1.26), (2.28, 0.70, 0.90), (2.38, 0.74, 0.50), (2.20, 0.70, 0.26)], 0.14, True),
    'm': ([(1.44, 0.14, 1.37), (1.96, 0.26, 1.13), (2.26, 0.35, 0.70), (2.28, 0.37, 0.32), (2.08, 0.35, 0.12)], 0.15, True),
    'i': ([(1.40, 0.08, 1.29), (1.80, 0.12, 0.97), (2.00, 0.16, 0.56), (1.97, 0.17, 0.22), (1.78, 0.16, 0.06)], 0.125, True),
    'b': ([(1.22, 0.19, 1.20), (1.50, 0.33, 0.90), (1.62, 0.42, 0.55), (1.54, 0.44, 0.28), (1.38, 0.42, 0.16)], 0.07, False),
}
NSEG = 9

def build_tentacle(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    P, r0, plated = TENT[kind]
    fine = cr(P, 37)
    names = ['tn%s%d%s' % (kind, i + 1, sfx) for i in range(3)]
    for i in range(3):
        bone(names[i], fine[12 * i], fine[12 * i + 12], names[i - 1] if i else 'head', s)

    def tw(t, co):
        u = min(t * 3, 2.999)
        i = int(u)
        f = u - i
        wn = ss(0.7, 1.0, f) * 0.5 if i < 2 else 0.0
        wp = ss(0.3, 0.0, f) * 0.5 if i > 0 else 0.0
        w = [(names[i], 1 - wn - wp)]
        if wn: w.append((names[i + 1], wn))
        if wp: w.append((names[i - 1], wp))
        return w
    prof = [(0, 1.0), (0.12, 1.0), (0.6, 0.62), (0.88, 0.30), (1, 0.07)]
    rad = [float(keyed([(a, (c, c)) for a, c in prof], i / 72)[0]) * r0 for i in range(73)]
    saw = lambda t: (t * NSEG) % 1.0

    def col(t, th, co):
        out = ss(-0.25, 0.25, sin(th))
        sg = saw(t)
        top = mix(mix(PG_D, PG, ss(0.0, 0.6, sg)), PG_L, 0.35 * ss(0.5, 1.0, sin(th)) * sg)
        top = mix(top, mix(PBR, PBR_L, 0.4), ss(0.72, 0.95, sg)) if plated else mix(mix(PG_D, PG, 0.4), SUCK, 0.35)
        under = mix(SUCK, PBR, 0.6 * sin(t * pi * NSEG * 2) ** 2)
        return mix(mix(under, top, out), mix(PBR_D, PBR, 0.5), ss(0.9, 1.0, t))

    def mod(t, th):
        if not plated:
            return 1 + 0.10 * ss(0.2, -0.6, sin(th)) * sin(t * pi * NSEG * 2) ** 2
        return 1 + 0.26 * ss(-0.2, 0.5, sin(th)) * saw(t) ** 1.6 * ss(1.0, 0.8, t)
    b.tube(cr(P, 73), rad, tw, col, n=10, up=(1, 0, 0.5), mod=mod, e=2.2, capk=1.5,
           mat=lambda t, th: CHITIN if sin(th) > -0.2 else BELLYM)
    b.blob(V(P[0]) - HD * 0.02, HD * 0.09, r0 * 1.25, r0 * 1.25, 'head', mix(PG_D, PBR_D, 0.5), n=10, k=6)

def build_head(b):
    b.side = 1
    bone('head', H0, H1, 'body')

    def hcol(t, th, co):
        return mix(BLUE, mix(PG_D, PG, 0.5), ss(-0.4, 0.2, sin(th)))
    b.tube([H0 - HD * 0.16, H0 + HD * 0.12, H0 + HD * 0.40, H1 + HD * 0.02],
           [(0.50, 0.41), (0.53, 0.39), (0.46, 0.32), (0.28, 0.20)], 'head', hcol, up=HF, k=12, n=18, e=2.4,
           mat=lambda t, th: BELLYM if sin(th) < -0.4 else CHITIN)
    # crown shield: pointed crest over the neck, a raised inner plate, a brow ridge over the mouth
    b.tube([H1 + HF * 0.18 + HD * 0.03, H0 + HD * 0.38 + HF * 0.36, H0 + HD * 0.08 + HF * 0.47, H0 - HD * 0.34 + HF * 0.62],
           [(0.23, 0.035), (0.50, 0.055), (0.46, 0.055), (0.06, 0.02)], 'head', plate_col(901), up=HF, k=12, n=16,
           e=2.7, bend=-0.34, capk=2.2)
    b.tube([H0 + HD * 0.46 + HF * 0.385, H0 + HD * 0.22 + HF * 0.485, H0 - HD * 0.12 + HF * 0.58],
           [(0.10, 0.025), (0.21, 0.04), (0.03, 0.016)], 'head', plate_col(902), up=HF, k=9, n=12, e=2.6, bend=-0.3, capk=2.0)
    b.tube([H1 + HF * 0.10 + Y * 0.20, H1 + HF * 0.19 + HD * 0.05, H1 + HF * 0.10 - Y * 0.20],
           [(0.05, 0.03), (0.07, 0.04), (0.05, 0.03)], 'head', rim(PBR, PBR_L, 0.4), up=HF, k=9, n=8, e=2.4)
    # throat sac between the tentacle roots
    b.blob(H1 - HF * 0.06, HD * 0.10, 0.24, 0.18, 'head', mix(PG_D, (0, 0, 0), 0.5), up=HF, n=12, k=6)
    for s in (1, -1):
        b.side = s
        # cheek shield, pointed toward the rear
        c0 = H0 + HD * 0.50 + Y * 0.35 - HF * 0.02
        c1 = H0 - HD * 0.16 + Y * 0.56 + HF * 0.10
        cn = (Y + HF * 0.35).normalized()
        b.tube([c0, c0.lerp(c1, 0.4) + cn * 0.07, c0.lerp(c1, 0.75) + cn * 0.08, c1 + cn * 0.06],
               [(0.10, 0.03), (0.23, 0.045), (0.19, 0.04), (0.03, 0.016)], 'head', plate_col(903), up=cn, k=10, n=12,
               e=2.6, bend=-0.3, capk=2.0)
        # eyes: a large one under the crown's edge, a small one on the crown, one more at the temple
        ec = H0 + HD * 0.40 + Y * 0.435 + HF * 0.14
        en = (Y + HF * 0.55 + HD * 0.35).normalized()
        b.blob(ec - en * 0.035, HD * 0.13, 0.13, 0.05, 'head', PG_D, up=en, n=12, k=8)
        b.blob(ec + en * 0.005, HD * 0.085, 0.085, 0.05, 'head', LIME, up=en, n=12, k=8, mat=GLOW)
        b.spot(H0 + HD * 0.30 + HF * 0.46 + Y * 0.17, HF + Y * 0.3, 0.036, 'head', ring=PG_D)
        b.spot(H0 + HD * 0.02 + HF * 0.27 + Y * 0.535, Y + HF * 0.5, 0.034, 'head', ring=PG_D)
        # amber glow in the throat, slime below it
        tc = H0 + HD * 0.04 - HF * 0.22 + Y * 0.38
        b.blob(tc, HD * 0.10, 0.10, 0.07, 'head', AMB, up=(Y - HF).normalized(), n=10, k=7, mat=AMBM)
        p = H0 - HD * 0.12 - HF * 0.34 + Y * 0.20
        b.blob(p, X * 0.07, 0.07, 0.035, bw, LIME, up=-HF, n=8, k=6, mat=GLOW)
        b.tube([p, p - Z * 0.07, p - Z * 0.12], [0.012, 0.01, 0.02], bw, LIME, n=8, k=7, mat=GLOW, capk=1.0)
        # small horns on the crown's rim
        for f, y, ln in ((0.20, 0.36, 0.13), (-0.08, 0.30, 0.16)):
            p = H0 + HD * f + HF * (0.50 - 0.3 * y) + Y * y
            b.spine(p, p + HF * ln + Y * ln * 0.5 - HD * ln * 0.5, 0.035, 'head', c0=PBR, c1=HTAN)
    b.side = 1

# ------------------------------------------------------------------ wings
WS, WE, WW = V((0.25, 0.68, 1.50)), V((0.24, 1.28, 1.60)), V((0.05, 1.85, 1.68))
FT = [V((-0.35, 2.85, 1.82)), V((-1.42, 2.66, 1.95)), V((-1.98, 2.02, 2.00))]    # finger tips, fanning from the wrist
F4 = V((-1.95, 1.32, 1.90))          # strut from the elbow
WB0, WB1 = V((0.02, 0.74, 1.56)), V((-1.15, 0.76, 1.68))     # where the inner membrane meets the body
WN = (WW - WS).cross(FT[2] - WW).normalized()
if WN.z < 0:
    WN = -WN

def wing_bone(b, A, B, r0, r1, bn, joints=(0.5,), n=8):
    def mod(t, th):
        return 1 + sum(0.42 * exp(-((t - j) / 0.045) ** 2) for j in (0.0, 1.0) + tuple(joints))

    def col(t, th, co):
        knob = min(1.0, sum(exp(-((t - j) / 0.06) ** 2) for j in (0.0, 1.0) + tuple(joints)))
        return mix(mix(PBR_D, PBR, ss(-0.5, 0.6, sin(th))), mix(PBR_L, PG, 0.25), 0.7 * knob)
    b.seg(A, B, [(0, (r0, r0)), (1, (r1, r1))], 25, bn, col, up=WN, n=n, mod=mod, e=2.2, capk=1.2, mat=HORN)

def membrane(b, A0, A1, B0, B1, wfn, k=9, m=8, scallop=0.14, t0=0.04, th=0.007):
    """A thin two-sided membrane between the struts A0-A1 and B0-B1, its free edge scalloped, leaf UVs per panel."""
    wid, ln = 2 * max((A1 - B1).length, (A0 - B0).length), max((A1 - A0).length, (B1 - B0).length)
    b.charts.append([wid, ln, []])
    N = 2 * (m + 1)
    rings, meta = [], []
    for i in range(k + 1):
        t = t0 + (1 - t0) * i / k
        ring, mt = [], []
        for q in range(N):
            j, sd = (q, 1) if q <= m else (N - 1 - q, -1)
            u = j / m
            sc = t * (1 - scallop * sin(pi * u) * t * t)
            co = (A0 + (A1 - A0) * sc).lerp(B0 + (B1 - B0) * sc, u) + WN * th * sd
            edge = min(u, 1 - u)
            c = mix(MEM_D, mix(MEM, MEM_L, ss(0.15, 0.5, edge) * (0.4 + 0.6 * ss(0.9, 0.2, t))), ss(0.0, 0.16, edge))
            c = mix(c, MEM_D, 0.8 * ss(0.82, 1.0, t))
            if sd < 0:
                c = mix(c, MEM_D, 0.35)
            ring.append(b.vert(co, c, lambda t_, co_, u=u: wfn(u, co_), t))
            mt.append(((0.02 + 0.96 * t, 0.03 + 0.94 * u), (q / N * wid, t * ln)))
        rings.append(ring); meta.append(mt)
    for i in range(k):
        for q in range(N):
            q1 = (q + 1) % N
            vs = (rings[i][q], rings[i][q1], rings[i + 1][q1], rings[i + 1][q])
            ms = (meta[i][q], meta[i][q1], meta[i + 1][q1], meta[i + 1][q])
            if q1 == 0:     # the closing quad: its atlas chart ends at the full width instead of wrapping back over the chart
                ms = tuple((m_[0], (wid, m_[1][1])) if j_ in (1, 2) else m_ for j_, m_ in enumerate(ms))
            b.face(vs, [x[0] for x in ms], LEAF, [x[1] for x in ms])

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2, w3, w4 = ('wing%d%s' % (i, sfx) for i in (1, 2, 3, 4))
    HM = WW.lerp(FT[1], 0.5)
    bone(w1, WS, WE, 'body', s); bone(w2, WE, WW, w1, s); bone(w3, WW, HM, w2, s); bone(w4, HM, FT[1], w3, s)
    reach = (FT[1] - WW).length

    def hand(t, co):
        w = ss(0.36, 0.64, (co - WW).length / reach)
        return [(w3, 1 - w), (w4, w)]
    # shoulder: socket on the flank, glowing ring, arm
    b.blob(WS - Y * 0.06, Y * 0.12, 0.17, 0.15, 'body', mix(PBR_D, PG_D, 0.5), up=Z, n=12, k=6)
    b.blob(WS + Y * 0.035, Y * 0.035, 0.125, 0.115, 'body', LIME, up=Z, n=12, k=6, mat=GLOW)
    wing_bone(b, WS, WE, 0.125, 0.10, w1, joints=(), n=10)
    wing_bone(b, WE, WW, 0.10, 0.08, w2, joints=(), n=10)
    wing_bone(b, WE + (F4 - WE).normalized() * 0.03, F4, 0.06, 0.016, w2, joints=(0.45,))
    for i, tip in enumerate(FT):
        wing_bone(b, WW, tip, 0.066 - 0.005 * i, 0.016, hand, joints=(0.36, 0.68))
    # joints: glowing knobs, a claw at the wrist, spurs on the leading edge
    for p, r in ((WE, 0.05), (WW, 0.062)):
        b.blob(p, WN * 0.11, 0.125, 0.125, w2, mix(PBR, PG_D, 0.4), n=10, k=6)
        b.spot(p + WN * 0.105, WN, r, w2, ring=PBR_D)
    lead = (X * 0.8 - Z * 0.5 + Y * 0.3).normalized()
    b.spine(WW + lead * 0.05, WW + lead * 0.42 - Z * 0.10, 0.05, w3, c0=PBR, c1=HTAN, mid=WW + lead * 0.26 + Z * 0.03)
    b.spine(WE + X * 0.05, WE + X * 0.22 + Y * 0.06, 0.04, w1, c0=PBR, c1=HTAN)
    fd = (FT[0] - WW).normalized()
    for f in (0.36, 0.68):
        p = WW.lerp(FT[0], f)
        b.spine(p, p + X * 0.16 + fd * 0.10, 0.03, hand, c0=PBR, c1=HTAN)
    # membranes
    hw = lambda u, co: hand(0, co)
    membrane(b, WW, FT[0], WW, FT[1], hw)
    membrane(b, WW, FT[1], WW, FT[2], hw)
    membrane(b, WW, FT[2], WE, F4, lambda u, co: [(w2, ss(0.0, 0.7, u))] + [(n_, x * (1 - ss(0.0, 0.7, u))) for n_, x in hand(0, co)],
             scallop=0.2)
    membrane(b, WE, F4, WB0, WB1, lambda u, co: [(w2, 1 - ss(0.1, 0.9, u)), ('body', ss(0.1, 0.9, u) * 0.6), ('rear1', ss(0.1, 0.9, u) * 0.4)],
             scallop=0.22)
    membrane(b, WS, WE, WB0, WB0.lerp(WB1, 0.02), lambda u, co: [(w1, 1 - u), ('body', u)], scallop=0.0, k=4, m=4)

def build(b):
    build_body(b)
    build_head(b)
    for s in (1, -1):
        build_wing(b, s)
        for kind in TENT:
            build_tentacle(b, s, kind)
    b.side = 1
    # the parts are authored around z = 1.7; lift everything to the hover height
    for v in b.bm.verts:
        v.co.z += LIFT
    for n, (h, t, p) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (h + Z * LIFT, t + Z * LIFT, p)

# ------------------------------------------------------------------ clips
LIFT = 0.30
NF, ATTACK_FRAMES, TRAVEL = 28, 24, 2.6
TLAG = {'o': 0.0, 'm': 0.5, 'i': 1.0, 'b': 1.6}

def flap(fk, a1, a2, a3, a4, twist=0.0):
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wing1' + sfx] = (Rx(s * d(a1)) @ Ry(d(twist)),)
        fk['wing2' + sfx] = (Rx(s * d(a2)),)
        fk['wing3' + sfx] = (Rx(s * d(a3)),)
        fk['wing4' + sfx] = (Rx(s * d(a4)),)

def fly(f):
    """Heavy forward flight: one slow wing beat per loop, each wing joint lagging the one before it, the body rising on
    the downstroke, the rear swaying behind, the tentacles swept back and rippling in a travelling wave."""
    w = 2 * pi * (f % NF) / NF
    fk = {
        'body': (Ry(d(5 + 2.0 * sin(w + 0.4))), (0, 0, -0.09 * sin(w - 0.5))),
        'rear1': (Ry(d(3.5 * sin(w - 1.2))) @ Rz(d(1.5 * sin(w))),),
        'rear2': (Ry(d(5.0 * sin(w - 2.0))) @ Rz(d(2.0 * sin(w - 0.8))),),
        'head': (Ry(d(-3 + 3.0 * sin(w - 0.6))),),
    }
    flap(fk, -3 + 23 * sin(w), 11 * sin(w - 0.8), 13 * sin(w - 1.5), 15 * sin(w - 2.2), twist=7 * cos(w))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.6
        for kind, lag in TLAG.items():
            ph = w - lag - o
            k = 1.3 if kind == 'b' else 1.0
            fk['tn%s1%s' % (kind, sfx)] = (Ry(d(13 + 8 * k * sin(ph))) @ Rz(s * d(4 * sin(ph + 0.6))),)
            fk['tn%s2%s' % (kind, sfx)] = (Ry(d(7 + 13 * k * sin(ph - 0.9))),)
            fk['tn%s3%s' % (kind, sfx)] = (Ry(d(3 + 19 * k * sin(ph - 1.8))) @ Rz(s * d(6 * sin(ph - 1.2))),)
    return fk, planted, {}

FIRE = 10.5     # pose frame at which the spore glob leaves the mouth

def attack(f):
    """Parasitic Spores: the beast rears nose-up, wings raised and tentacles curled in (0-7), lunges and beats its
    wings down while the tentacles burst open around the mouth and the glob leaves (10.5), then settles to rest by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -12, 's'), (10.5, 9, 'i'), (14, 7, 'o')]))),
                 (c([(7, -0.20, 's'), (10.5, 0.24, 'i'), (14, 0.20, 'o')]), 0, c([(7, 0.10, 's'), (10.5, -0.04, 'i'), (14, 0.0, 'o')]))),
        'rear1': (Ry(d(c([(7, 6, 's'), (11.5, -7, 'i'), (16, 3, 'o')]))),),
        'rear2': (Ry(d(c([(7.5, 9, 's'), (12.5, -10, 'i'), (17, 4, 'o')]))),),
        'head': (Ry(d(c([(7, -16, 's'), (10.5, 12, 'i'), (14, 9, 'o')]))),),
    }
    flap(fk, c([(7, 32, 's'), (11, -24, 'i'), (15, -14, 'o')]), c([(7.5, 14, 's'), (12, -14, 'i'), (16, -6, 'o')]),
         c([(8, 14, 's'), (12.8, -16, 'i'), (17, -6, 'o')]), c([(8.5, 16, 's'), (13.6, -20, 'i'), (18, -6, 'o')]),
         twist=c([(7, -8, 's'), (11, 8, 'i')]))
    # how each tentacle opens: (pitch at the burst: negative lifts it, outward yaw)
    OPEN = {'o': (-34, 40), 'm': (-58, 16), 'i': (42, 6), 'b': (48, 22)}
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for kind, (up, out) in OPEN.items():
            curl = 16 if up < 0 else -8      # wind-up: the upper ones curl down over the mouth, the lower ones tuck up
            fk['tn%s1%s' % (kind, sfx)] = (Rz(s * d(c([(7, -out * 0.15, 's'), (10.5, out, 'i'), (14.5, out * 0.8, 'o')])))
                                          @ Ry(d(c([(7, curl, 's'), (10.5, up, 'i'), (14.5, up * 0.8, 'o')]))),)
            fk['tn%s2%s' % (kind, sfx)] = (Ry(d(c([(7, curl * 1.2, 's'), (11.3, up * 0.45, 'i'), (15.5, up * 0.25, 'o')])))
                                          @ Rz(s * d(c([(11.3, out * 0.35, 'i'), (15.5, out * 0.2, 'o')]))),)
            fk['tn%s3%s' % (kind, sfx)] = (Ry(d(c([(7, curl * 1.5, 's'), (12.2, up * 0.5, 'i'), (16.5, -up * 0.15, 's')]))),)
            scales['tn%s3%s' % (kind, sfx)] = 1 + c([(9, 0.0, 's'), (11, 0.22, 'i'), (13.5, 0.0, 'o')])
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: a glowing spore glob spat from the mouth
FXA, FXG = (1.0, 0.24, 0.01), (0.25, 1.0, 0.14)
GDIR = V((1, 0, -0.10)).normalized()
GS1 = Y
GS2 = GDIR.cross(Y).normalized()
GSPEED = 0.23               # units per frame
F0 = FIRE + 1               # scene frame of the launch
_launch = []

def mouth():
    pb = bpy.data.objects['sky_leviathanRig'].pose.bones['head']
    return pb.tail + (pb.tail - pb.head).normalized() * 0.10

def glob(fr):
    if not _launch:     # the first sample of the first glob trail is taken at the launch frame
        _launch.append(mouth())
    return _launch[0] + GDIR * GSPEED * (fr - F0)

def tail(side):
    def seg(fr):
        c = glob(fr)
        return c - side * 0.07, c + side * 0.07
    return seg

def swirl(k, rad, spin):
    def seg(fr):
        c = glob(fr)
        a = spin * (fr - F0) + k * pi / 2
        return c, c + (GS1 * cos(a) + GS2 * sin(a)) * rad * min(1.0, 0.4 + (fr - F0) / 2.0) + GDIR * 0.06
    return seg

def charge(k):
    def seg(fr):
        m = mouth()
        g = max(0.0, min(1.0, (fr - 4.0) / (F0 - 4.0)))
        a = d(75) * fr + k * pi
        return m, m + (GS1 * cos(a) + GS2 * sin(a)) * (0.08 + 0.26 * g)
    return seg

def trails():
    out = [dict(seg=tail(GS1), window=(F0, 24.75), reach=1.0, sparks=0.035, fade=6.0, spark_size=1.5),
           dict(seg=tail(GS2), window=(F0, 24.75), reach=1.0, sparks=0.09, fade=5.0, spark_size=1.3)]
    for k in range(4):
        out.append(dict(seg=swirl(k, 0.27, d(70)), window=(F0, 24.75), reach=1.0, sparks=0.25 if k == 1 else 0, fade=2.2,
                        color=FXG if k == 1 else FXA))
    for k in range(2):
        out.append(dict(seg=charge(k), window=(4.0, F0 + 1.5), reach=1.0, sparks=0.05 if k == 0 else 0, fade=2.5,
                        color=FXA if k == 0 else FXG))
    return out

UNIT = dict(
    slug='sky_leviathan',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/sky_leviathan_idle.png',
    describe='a massive flying armoured beast with a fat body of overlapping pointed plates, a shield head with a beard of '
             'armoured tentacles and two wings of jointed bones and leaf-like membranes',
    paint_style='overlapping dark green carapace plates with reddish brown rims and pale horn spikes, small glowing green '
                'spots and eyes, glowing amber gill slits, dark teal belly, brown jointed wing bones with green leaf-veined '
                'membranes, segmented green and brown tentacles with tan suckered undersides.',
    build=build,
    materials=MATS,
    limb_bones=('wing', 'tn'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXA, trails=trails()),
)
run(UNIT, __file__)
