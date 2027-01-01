"""Spore Matriarch (sylvan_swarm): a huge manta-shaped swarm flyer. Broad veined chitin wings edged with glowing amber
spore pods, a plated body with a long tail, a parasite mite slung under each wing and two pale larvae under the belly,
which it flings at the enemy. Run: ../kit/unit.sh spore_matriarch nopaint stills quick"""
import sys, os
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

# ------------------------------------------------------------------ colours and materials
CG = L(0.20, 0.50, 0.37); CG_L = L(0.44, 0.76, 0.56); CG_D = L(0.09, 0.23, 0.20)       # carapace greens
RIMB = L(0.82, 0.70, 0.55)                                                            # mauve-brown plate rims
SPAR = L(0.11, 0.30, 0.26); SPAR_L = L(0.32, 0.58, 0.46)                              # wing bones
MEMG = L(0.66, 0.94, 0.26); MEM_M = L(0.32, 0.68, 0.30); MEM_O = L(0.38, 0.28, 0.17)  # membrane: root, middle, rim
VEIN = L(0.06, 0.19, 0.15); LIMEV = L(0.66, 1.0, 0.20)
AMB_C = L(1.0, 0.72, 0.10); AMB_E = L(0.95, 0.42, 0.02); AMB_B = L(0.50, 0.25, 0.07)  # spore pods
BELLYC = L(0.44, 0.42, 0.24); CREAM = L(0.90, 0.82, 0.68); PINK = L(0.88, 0.62, 0.56)
STRAND = L(0.50, 0.58, 0.22); BLACK = L(0.03, 0.03, 0.03)
# Paint pass: the pods are matt and glow less (glossy, they washed out to white under the bloom), and the gems and
# slime drops ('Glow') have no constant colour any more, so they take the paint instead of showing flat neon.
MATS = list(MATERIALS) + [dict(name='Pod', rough=0.45, coat=0.3, emit=0.30),
                          dict(name='Membrane', rough=0.42, coat=0.4, emit=0.30),
                          dict(name='Skin', rough=0.5, coat=0.2)]
MATS[GLOW] = dict(name='Glow', emit=0.55, rough=0.3, coat=0.5)
POD, MEMB, SKIN = 6, 7, 8

def lin(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * max(0.0, (t - t0) / (t1 - t0))
    return keys[-1][1]

def sfx_of(s):
    return '.L' if s > 0 else '.R'

# ------------------------------------------------------------------ wings
# The wing is a fan about the shoulder O: a = 0 is the leading spar, a = 1 the root along the body, v the fraction
# of the way out to the trailing edge. The outer part hooks backward.
O = V((0.45, 0.30, 0))
PH0, PH1, HOOK = d(22), d(96), d(15)
RTIP = 2.62
WX, WY = 1.32, 1.40          # the fan is stretched: chord and span
REDGE = [(0, RTIP), (0.05, 2.45), (0.12, 2.22), (0.25, 1.95), (0.45, 1.62), (0.65, 1.42), (0.85, 1.26), (1.0, 1.12)]
RIBS = [0, 0.10, 0.22, 0.36, 0.52, 0.68, 0.84, 1.0]
M, NV, V0 = 6, 30, 0.03
NA = (len(RIBS) - 1) * M

def afrac(i):
    k, f = divmod(i, M)
    return RIBS[k] if k >= len(RIBS) - 1 else RIBS[k] + (RIBS[k + 1] - RIBS[k]) * f / M

def redge(i):
    """Trailing edge radius at angular index i: scalloped between the rib ends."""
    return lin(REDGE, afrac(i)) * (1 - 0.075 * sin(pi * (i % M) / M))

def wz(x, y):
    s = max(0.0, min(1.15, (y - 0.3) / (2.1 * WY)))
    chord = ss(0.2, -1.05, x)
    return 1.60 + 0.24 * s - 0.20 * s * s + 0.10 * ss(0.8, 1.1, s) - 0.05 * chord * (0.3 + 0.7 * s)

def wpt(a, r):
    ph = PH0 + (PH1 - PH0) * a + HOOK * (r / RTIP) ** 3 * (1 - a)
    x, y = O.x - WX * r * sin(ph), O.y + WY * r * cos(ph)
    return V((x, y, wz(x, y)))

def wing_weights(s):
    sfx = sfx_of(s)

    def w(t, co):
        x, y = O.x + (co.x - O.x) / WX, O.y + (co.y - O.y) / WY
        W3 = ss(1.5, 1.9, y)
        W2 = ss(0.7, 1.1, y) * (1 - W3)
        W1 = 1 - W2 - W3
        xl = 0.45 - 0.404 * (y - 0.3)
        q = ss(0.35, 0.95, (xl - x) / (xl + 0.88)) * ss(0.35, 0.7, y)
        out = []
        for i, W in ((1, W1), (2, W2), (3, W3)):
            out += [('wing%d%s' % (i, sfx), W * (1 - q)), ('wr%d%s' % (i, sfx), W * q)]
        return out
    return w

def memcol(i, j, r, v, sd):
    fa, sec = i % M, i // M
    ga = (j + 3 * (sec % 2)) % 6
    e = min(min(fa, M - fa) / (M / 2), min(ga, 6 - ga) / 3)       # 0 on a vein, 1 in the middle of a cell
    inner = ss(1.5, 0.3, r)
    outer = max(ss(0.70, 0.97, v), ss(1.9, 2.6, r))
    base = mix(mix(MEM_M, MEMG, inner), MEM_O, outer * 0.85)
    cell = mix(mix(base, VEIN, 0.5), mix(base, MEMG, 0.45 * (1 - outer)), ss(0.15, 0.8, e))
    c = mix(mix(VEIN, LIMEV, inner), cell, ss(0.0, 0.6, e))
    if sd < 0:
        c = mix(c, mix(VEIN, MEM_O, 0.4), 0.6)
    return c

def build_membrane(b, wfn):
    wid, ln = 5.0, 2.7
    b.charts.append([wid, ln, []])
    N = 2 * (NA + 1)
    rings, meta = [], []
    for j in range(NV + 1):
        v = V0 + (1 - V0) * j / NV
        ring, mt = [], []
        for q in range(N + 1):
            i, sd = (q, 1) if q <= NA else (N - 1 - q, -1)
            if q == N:
                i, sd = 0, 1
            r = v * redge(i)
            p = wpt(afrac(i), r)
            th = 0.012 * (1 - ss(0.8, 1.0, v)) + 0.0015
            if q < N:
                ring.append(b.vert(p + Z * th * sd, memcol(i, j, r, v, sd), wfn, v))
            mt.append(((afrac(i), v), (q / N * wid, v * ln)))
        rings.append(ring); meta.append(mt)
    for j in range(NV):
        for q in range(N):
            q1 = (q + 1) % N
            vs = (rings[j][q], rings[j][q1], rings[j + 1][q1], rings[j + 1][q])
            ms = (meta[j][q], meta[j][q + 1], meta[j + 1][q + 1], meta[j + 1][q])
            b.face(vs, [x[0] for x in ms], MEMB, [x[1] for x in ms])

PODS = [  # (a, v, radius): clusters along the trailing edge, on the outer leading edge, and strays on the membrane
    (0.30, 0.93, 0.150), (0.37, 0.90, 0.085), (0.235, 0.92, 0.095),
    (0.50, 0.94, 0.130), (0.57, 0.90, 0.075), (0.44, 0.90, 0.065),
    (0.70, 0.93, 0.105), (0.77, 0.90, 0.060),
    (0.14, 0.90, 0.125), (0.10, 0.82, 0.075),
    (0.035, 0.70, 0.150), (0.03, 0.61, 0.105), (0.04, 0.785, 0.090), (0.07, 0.55, 0.060),
    (0.20, 0.66, 0.060), (0.31, 0.68, 0.048), (0.43, 0.72, 0.044), (0.13, 0.52, 0.045),
]

def podcol(t, th, co):
    return mix(mix(AMB_B, AMB_E, ss(-0.5, 0.15, sin(th))), AMB_C, ss(0.2, 0.95, sin(th)) * (0.55 + 0.45 * sin(pi * t)))

def build_wing(b, s):
    b.side = s
    sfx = sfx_of(s)
    w1, w2, w3 = ('wing%d%s' % (i, sfx) for i in (1, 2, 3))
    r1, r2, r3 = ('wr%d%s' % (i, sfx) for i in (1, 2, 3))

    def P(x, y):
        x, y = O.x + (x - O.x) * WX, O.y + (y - O.y) * WY
        return V((x, y, wz(x, y)))
    bone(w1, (-0.10, 0.30, 1.60), P(-0.20, 0.9), 'body', s)
    bone(w2, P(-0.20, 0.9), P(-0.38, 1.7), w1, s)
    bone(w3, P(-0.38, 1.7), P(-0.85, 2.38), w2, s)
    bone(r1, P(-0.30, 0.60), P(-0.85, 0.60), w1, s)
    bone(r2, P(-0.40, 1.30), P(-0.88, 1.30), w2, s)
    bone(r3, P(-0.62, 1.95), P(-0.98, 2.02), w3, s)
    wfn = wing_weights(s)
    build_membrane(b, wfn)
    # leading spar: a thick jointed arm from the shoulder, thinning into the hooked tip
    rs = [RTIP * i / 21 for i in range(22)]
    srad = [(0, 0.14), (0.12, 0.12), (0.40, 0.095), (0.75, 0.055), (1, 0.008)]
    joints = (0.36, 0.62, 0.82)

    def smod(t, th):
        return 1 + sum(0.22 * exp(-((t - j) / 0.03) ** 2) for j in joints)

    def scol(t, th, co):
        knob = min(1.0, sum(exp(-((t - j) / 0.04) ** 2) for j in joints))
        c = mix(mix(CG_D, SPAR, ss(-0.6, 0.2, sin(th))), SPAR_L, ss(0.35, 1.0, sin(th)) * 0.8)
        return mix(mix(c, RIMB, 0.5 * knob), MEM_O, 0.5 * ss(0.75, 1.0, t))
    b.tube([wpt(0, r) + X * 0.03 * (1 - r / RTIP) for r in rs], [lin(srad, r / RTIP) * (1.0 if r else 1.0) for r in rs],
           wfn, scol, n=12, up=Z, mod=smod, e=2.3, capk=1.5)
    b.blob(V((0.42, 0.56, 1.60)), Y * 0.20, 0.22, 0.17, 'body', mix(CG_D, SPAR, 0.5), up=Z, n=12, k=6)
    # ribs fanning from the shoulder to the trailing edge
    for k in range(1, len(RIBS) - 1):
        i = k * M
        R = redge(i)
        rr = [R * (0.06 + 0.94 * j / 15) for j in range(16)]
        b.tube([wpt(RIBS[k], r) + Z * 0.012 for r in rr], [(0.052 - 0.034 * j / 15, 0.032 - 0.020 * j / 15) for j in range(16)],
               wfn, lambda t, th, co: mix(mix(SPAR, SPAR_L, ss(0.2, 1.0, sin(th)) * 0.7), MEM_O, 0.6 * ss(0.6, 1.0, t)),
               n=6, up=Z, capk=1.5)
    # spore pods
    for a, v, r in PODS:
        r *= 1.22
        R = lin(REDGE, a) * v
        p = wpt(a, R)
        if r >= 0.07:
            b.blob(p + Z * 0.012, X * r * 1.22, r * 1.22, r * 0.32, wfn, mix(AMB_B, MEM_O, 0.5), up=Z, n=10, k=6)
        b.blob(p + Z * r * 0.30, X * r, r, r * 0.62, wfn, podcol, up=Z, n=12 if r >= 0.09 else 8, k=7 if r >= 0.09 else 5, mat=POD)
        if r >= 0.12:   # bubbles budding from the big ones
            for da, dv, f in ((0.012, -0.06, 0.42), (-0.016, 0.02, 0.36)):
                q = wpt(a + da, R * (1 + dv)) + Z * r * 0.55
                b.blob(q, X * r * f, r * f, r * f * 0.8, wfn, podcol, up=Z, n=8, k=5, mat=POD)
    # two pointed fins where the trailing edge meets the body
    for base, tip, r in (((-0.92, 0.30, 1.68), (-1.62, 0.50, 1.78), 0.11), ((-1.08, 0.66, 1.62), (-1.66, 0.98, 1.72), 0.09)):
        base, tip = V(base), V(tip)
        b.tube([base, base.lerp(tip, 0.5) + Y * 0.04, tip], [(r, r * 0.45), (r * 0.7, r * 0.3), (0.008, 0.006)],
               wfn if base.y > 0.5 else 'body', lambda t, th, co: mix(mix(SPAR, CG, 0.5), CG_D, t), up=Z, k=8, n=8, capk=1.5)

# ------------------------------------------------------------------ parasite mite slung under the wing
MITE_R = 0.95

def build_mite(b, s):
    b.side = s
    bn = 'mite' + sfx_of(s)
    Pt = wpt(0, MITE_R)
    C = Pt + V((0.08, 0.0, -0.55))
    bone(bn, Pt, C, 'wing2' + sfx_of(s), s)

    def bcol(t, th, co):
        top = mix(mix(CG_D, CG, 0.5 + 0.5 * sin(t * pi * 9)), RIMB, 0.5 * ss(0.5, 1.0, sin(t * pi * 9)))
        bot = mix(BELLYC, CREAM, 0.35 + 0.3 * sin(t * pi * 11) ** 2)
        return mix(bot, top, ss(-0.25, 0.15, sin(th)))
    b.blob(C, X * 0.25, 0.165, 0.135, bn, bcol, up=Z, n=14, k=12, e=2.3)
    for x, h in ((-0.14, 0.07), (-0.04, 0.09), (0.07, 0.085), (0.16, 0.06)):
        for y in (0.07, -0.07):
            p = C + V((x, y, 0.115))
            b.spine(p, p + V((-0.05, y * 0.5, h)), 0.028, bn, c0=RIMB, c1=TAN)
    hc = C + V((0.27, 0, -0.035))
    b.blob(hc, X * 0.09, 0.10, 0.08, bn, lambda t, th, co: mix(BELLYC, mix(CG, RIMB, 0.3), ss(-0.3, 0.3, sin(th))), up=Z, n=10, k=7)
    for y in (0.055, -0.055):
        b.spot(hc + V((0.055, y, 0.045)), (0.6, y * 6, 0.7), 0.024, bn)
        b.spine(hc + V((0.07, y * 0.8, -0.03)), hc + V((0.15, y * 0.5, -0.13)), 0.022, bn, c0=TAN, c1=BROWN,
                mid=hc + V((0.14, y * 1.5, -0.05)))
        for x, ln in ((-0.12, 0.20), (0.0, 0.23), (0.12, 0.22)):
            p = C + V((x, y * 2.4, -0.06))
            b.spine(p, p + V((0.05, y * 1.2, -ln)), 0.024, bn, c0=CG_D, c1=TAN, mid=p + V((0.02, y * 2.6, -ln * 0.45)))
    # the strands it is slung from
    b.blob(Pt, (wpt(0, MITE_R + 0.1) - Pt).normalized() * 0.07, 0.125, 0.12, bn, STRAND, up=Z, n=10, k=6)
    for dx in (-0.13, 0.02, 0.15):
        top = Pt + V((dx * 0.25, 0, -0.07))
        b.tube([top, C + V((dx, 0.19, 0.03)), C + V((dx, 0.13, -0.135)), C + V((dx, -0.13, -0.135)), C + V((dx, -0.19, 0.03)), top],
               [0.013] * 6, bn, lambda t, th, co: mix(STRAND, OLIVE, 0.5 * sin(t * 40) ** 2), n=6, k=26, up=X)

# ------------------------------------------------------------------ body
BAX = [(0.80, 1.555), (0.45, 1.56), (0.0, 1.56), (-0.45, 1.575), (-0.80, 1.62)]
BRAD = [(0.32, 0.25), (0.64, 0.41), (0.70, 0.45), (0.50, 0.33), (0.21, 0.18)]
PW, PT, PZ = 1.40, 2.1, 0.125     # the back plates' width and thickness factors and lift over the first, slender body

def plate_col(seed, rim_e=0.72):
    def f(t, th, co):
        m = 0.5 + 0.5 * sin(co.x * 13 + seed) * sin(co.y * 12 + seed * 1.7)
        c = mix(mix(CG, CG_D, 0.35), CG_L, m * 0.8)
        c = mix(c, CG_D, ss(0.2, -0.5, sin(th)))
        edge = max(ss(rim_e + 0.04, 0.95, abs(cos(th))), ss(0.74, 0.88, t), ss(0.08, 0.0, t) * 0.5)
        c = mix(c, CG_D, 0.85 * ss(0.42, 0.70, t) * ss(0.78, 0.72, t))
        return mix(c, RIMB, edge * 0.95)
    return f

def lift(pts):
    return [(x, y, z + PZ) for x, y, z in pts]

def wide(radii):
    return [(w * PW, t * PT) for w, t in radii]

def plate(b, pts, radii, seed, bend=-0.5, e=2.2, n=20, k=12, bone_='body'):
    pts, radii = lift(pts), wide(radii)     # each plate ends in a blunt point, so that the row reads as chevrons
    pts[-1] = (pts[-1][0], pts[-1][1], pts[-1][2] + 0.04)   # the rear lip stands proud of the next plate
    end = V(pts[-1]) + (V(pts[-1]) - V(pts[-2])) * 0.6 - Z * 0.02
    b.tube(pts + [end], radii + [(radii[-1][0] * 0.28, radii[-1][1] * 0.8)], bone_, plate_col(seed), k=k + 3, e=e, bend=bend,
           n=n, capk=1.2)

def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.3, 0, 1.58), (0.3, 0, 1.58), 'root')

    def ccol(t, th, co):
        rib = sin(co.x * 26) ** 2
        return mix(mix(BELLYC, mix(BELLYC, BROWN, 0.5), rib * 0.6), CG_D, ss(-0.25, 0.25, sin(th)))
    b.tube([(x, 0, z) for x, z in BAX], BRAD, 'body', ccol, k=18, n=20, e=2.3, capk=0.5,
           mat=lambda t, th: BELLYM if sin(th) < -0.15 else CHITIN,
           mod=lambda t, th: 1 + 0.035 * ss(0.0, -0.6, sin(th)) * sin(t * 44) ** 2)
    # back plates, front to rear; each rises to a lip that overlaps the next
    plate(b, [(-0.66, 0, 1.775), (-0.80, 0, 1.79), (-0.94, 0, 1.775)], [(0.19, 0.03), (0.25, 0.045), (0.18, 0.05)], 5.0, k=8)
    plate(b, [(-0.42, 0, 1.83), (-0.58, 0, 1.855), (-0.74, 0, 1.835)], [(0.27, 0.035), (0.34, 0.05), (0.26, 0.055)], 4.0, k=8)
    plate(b, [(-0.14, 0, 1.905), (-0.33, 0, 1.935), (-0.52, 0, 1.90)], [(0.37, 0.04), (0.45, 0.055), (0.36, 0.06)], 3.0, k=9)
    plate(b, [(0.30, 0, 1.90), (0.14, 0, 1.975), (-0.06, 0, 2.00), (-0.26, 0, 1.965)],
          [(0.36, 0.035), (0.54, 0.05), (0.55, 0.06), (0.44, 0.065)], 2.0, bend=-0.52)
    plate(b, [(0.90, 0, 1.73), (0.72, 0, 1.83), (0.48, 0, 1.915), (0.18, 0, 1.955)],
          [(0.03, 0.012), (0.34, 0.04), (0.50, 0.055), (0.43, 0.065)], 1.0, bend=-0.46, e=2.6, k=14)
    # raised inner plates with a ridge, and the glowing gems
    b.tube(lift([(0.70, 0, 1.885), (0.50, 0, 1.97), (0.26, 0, 2.01)]), wide([(0.04, 0.02), (0.26, 0.035), (0.20, 0.03)]), 'body',
           plate_col(7.0, 0.55), k=9, e=1.6, bend=-0.40, n=14, capk=1.2)
    b.tube(lift([(0.16, 0, 2.025), (-0.04, 0, 2.065), (-0.20, 0, 2.04)]), wide([(0.20, 0.025), (0.30, 0.035), (0.22, 0.03)]), 'body',
           plate_col(9.0, 0.55), k=8, e=1.6, bend=-0.42, n=14, capk=1.2)
    b.spot((0.50, 0.000, 2.147), (0.25, 0, 1), 0.105, 'body', ring=CG_D)
    b.spot((0.66, 0.000, 2.070), (0.4, 0, 1), 0.042, 'body', ring=CG_D)
    for s in (1, -1):
        b.side = s
        b.spot((0.44, 0.378, 2.042), (0.1, 0.5, 1), 0.056, 'body', ring=CG_D)
        b.spot((0.62, 0.280, 2.002), (0.3, 0.5, 1), 0.036, 'body', ring=CG_D)
        b.spot((0.02, 0.476, 2.082), (0, 0.5, 1), 0.050, 'body', ring=CG_D)
        b.spot((-0.34, 0.364, 2.074), (0, 0.5, 1), 0.039, 'body', ring=CG_D)
        # side plates over the wing roots
        b.blob((0.12, 0.69, 1.74), (0.36, 0.02, 0), 0.06, 0.17, 'body', plate_col(11.0, 0.5), up=(0, 0.75, 0.65), e=2.6, n=12)
        b.blob((-0.38, 0.55, 1.74), (0.28, -0.07, 0), 0.055, 0.14, 'body', plate_col(12.0, 0.5), up=(0, 0.75, 0.65), e=2.6, n=12)
    b.side = 1

# ------------------------------------------------------------------ tail
TP = [V((-0.80, 0, 1.62)), V((-1.08, 0, 1.665)), V((-1.34, 0, 1.775)), V((-1.57, 0, 1.935)), V((-1.76, 0, 2.125)), V((-1.92, 0, 2.33))]
NTS = 10

def build_tail(b):
    b.side = 1
    for i in range(5):
        bone('tail%d' % (i + 1), TP[i], TP[i + 1], 'tail%d' % i if i else 'body')
    fine = cr(TP, NTS * 10 + 1)
    for i in range(NTS):
        bn = 'tail%d' % (i // 2 + 1)
        pts = [fine[min(i * 10 + j * 2, NTS * 10)] for j in range(7)]
        r0 = 0.20 - 0.155 * i / (NTS - 1)
        rad = [(r0 * (0.86 + 0.26 * (j / 6) ** 2 - (0.10 if j == 6 else 0)),) * 2 for j in range(7)]
        rad = [(a, a * 0.9) for (a, _) in rad]

        def col(t, th, co):
            top = mix(mix(CG_D, CG, 0.3 + 0.7 * t), mix(RIMB, CG_L, 0.4), ss(0.74, 0.98, t) * 0.85)
            return mix(mix(CG_D, BELLYC, 0.35), top, ss(-0.5, 0.0, sin(th)))
        b.tube(pts, rad, bn, col, n=12, e=2.2, capk=0.3)
        tg = (pts[-1] - pts[-3]).normalized()
        up = V((-tg.z, 0, tg.x))
        if up.z < 0:
            up = -up
        p = pts[5] + up * r0 * 0.95
        b.spine(p, p + up * r0 * 0.4 + tg * r0 * 0.8, r0 * 0.26, bn, c0=CG, c1=CG_D)
    # the sting: a long thin spine curving level, with a barb
    E = TP[-1]
    b.tube([E - V((-0.02, 0, 0.03)), E + V((-0.20, 0, 0.17)), E + V((-0.44, 0, 0.245)), E + V((-0.70, 0, 0.21))],
           [0.046, 0.034, 0.02, 0.003], 'tail5', lambda t, th, co: mix(SPAR, CG_D, t), n=8, k=12, capk=2.0, mat=HORN)
    q = E + V((-0.30, 0, 0.20))
    b.spine(q, q + V((-0.05, 0, -0.14)), 0.022, 'tail5', c0=SPAR, c1=CG_D, mid=q + V((0.01, 0, -0.07)))

# ------------------------------------------------------------------ head, arms, feelers
H0 = V((0.76, 0, 1.60))
HD = V((0.80, 0, -0.60)).normalized()
HF = V((-HD.z, 0, HD.x))       # the head's dorsal direction
HS = 1.5                       # the head's size over the first, small one
AO = V((0.30, 0.07, -0.16))    # where the bigger head carries the arms and feelers

def build_head(b):
    b.side = 1
    D, F, W = HD * HS, HF * HS, Y * HS
    H1 = H0 + D * 0.52
    bone('head', H0, H1, 'body')

    def hcol(t, th, co):
        sc = 0.5 + 0.5 * sin(t * 22) * sin(th * 5)
        top = mix(mix(CG_D, CG, 0.7), CG_L, sc * 0.7)
        return mix(mix(BELLYC, TAN, 0.3), top, ss(-0.35, 0.1, sin(th)))
    b.tube([H0 - D * 0.08, H0 + D * 0.14, H0 + D * 0.32, H0 + D * 0.46, H1],
           [(0.20 * HS, 0.16 * HS), (0.275 * HS, 0.21 * HS), (0.26 * HS, 0.20 * HS), (0.18 * HS, 0.14 * HS), (0.09 * HS, 0.075 * HS)],
           'head', hcol, up=HF, k=14, n=18, e=2.4)
    # a crown shield and a snout plate, overlapping like the back plates, and a cheek plate over each eye
    b.tube([H0 + D * -0.10 + F * 0.17, H0 + D * 0.06 + F * 0.215, H0 + D * 0.20 + F * 0.215, H0 + D * 0.30 + F * 0.185],
           [(0.19 * HS, 0.03 * HS), (0.26 * HS, 0.04 * HS), (0.24 * HS, 0.045 * HS), (0.10 * HS, 0.04 * HS)], 'head',
           plate_col(21.0), up=HF, k=12, e=2.2, bend=-0.42, n=18, capk=1.2)
    b.tube([H0 + D * 0.24 + F * 0.185, H0 + D * 0.34 + F * 0.175, H0 + D * 0.44 + F * 0.135, H0 + D * 0.50 + F * 0.10],
           [(0.13 * HS, 0.025 * HS), (0.19 * HS, 0.035 * HS), (0.15 * HS, 0.035 * HS), (0.05 * HS, 0.03 * HS)], 'head',
           plate_col(26.0), up=HF, k=10, e=2.2, bend=-0.42, n=16, capk=1.2)
    for s in (1, -1):
        b.side = s
        b.blob(H0 + D * 0.20 + F * 0.10 + W * 0.215, D * 0.13, 0.11 * HS, 0.03 * HS, 'head', plate_col(33.0, 0.6),
               up=HF * 0.6 + Y, e=2.6, n=10, k=7)
        # big amber compound eyes on the sides of the snout
        ec = H0 + D * 0.36 + F * 0.0 + W * 0.20
        out = (Y + HD * 0.35 + HF * 0.25).normalized()
        b.blob(ec - out * 0.02, D * 0.125 + F * 0.015, 0.108 * HS, 0.05 * HS, 'head', CG_D, up=out, n=14, k=8)
        b.blob(ec + out * 0.015, D * 0.108 + F * 0.015, 0.09 * HS, 0.07 * HS, 'head',
               lambda t, th, co: mix(L(0.90, 0.40, 0.04), L(1.0, 0.76, 0.18), ss(0.0, 0.9, sin(th))), up=out, n=14, k=9, mat=EYE)
        # mandibles and teeth
        m = H1 + W * 0.055 - F * 0.02
        b.spine(m, m + D * 0.10 - F * 0.24 - W * 0.02, 0.042 * HS, 'head', c0=TAN, c1=BROWN, mid=m + D * 0.12 - F * 0.10 + W * 0.04)
        m2 = H1 - D * 0.10 + W * 0.10 - F * 0.07
        b.spine(m2, m2 + D * 0.02 - F * 0.15, 0.03 * HS, 'head', c0=TAN, c1=BROWN)
        m3 = H1 - D * 0.02 + W * 0.02 - F * 0.05
        b.spine(m3, m3 + D * 0.03 - F * 0.11, 0.022 * HS, 'head', c0=CREAM, c1=TAN)
        sfx = sfx_of(s)
        # a pincer arm
        S, E, W_ = V((0.84, 0.15, 1.36)) + AO, V((1.03, 0.35, 1.25)) + AO, V((1.21, 0.29, 1.02)) + AO
        bone('arm' + sfx, S, E, 'head', s); bone('claw' + sfx, E, W_, 'arm' + sfx, s)
        lc = lambda t, th, co: mix(mix(SPAR, CG, 0.5), SPAR_L, ss(0.2, 1.0, sin(th)) * 0.6)
        b.seg(S, E, [(0, (0.05, 0.05)), (0.5, (0.042, 0.042)), (1, (0.05, 0.05))], 6, 'arm' + sfx, lc, n=8)
        b.blob(E, (W_ - E).normalized() * 0.05, 0.054, 0.054, 'claw' + sfx, mix(SPAR, RIMB, 0.4), n=8, k=5)
        b.seg(E, W_, [(0, (0.042, 0.042)), (0.6, (0.037, 0.037)), (1, (0.044, 0.044))], 6, 'claw' + sfx, lc, n=8)
        wd = (W_ - E).normalized()
        b.spine(W_, W_ + wd * 0.20 + V((0.06, -0.02, 0.0)), 0.036, 'claw' + sfx, c0=RIMB, c1=TAN, mid=W_ + wd * 0.10 + V((0.07, 0.0, 0.0)))
        b.spine(W_, W_ + wd * 0.15 + V((-0.06, 0.0, -0.02)), 0.028, 'claw' + sfx, c0=RIMB, c1=TAN, mid=W_ + wd * 0.08 + V((-0.06, 0, 0)))
        # a thin feeler leg with a glowing drop
        F0_, F1_, F2_ = V((0.97, 0.085, 1.31)) + AO, V((1.11, 0.15, 1.24)) + AO, V((1.13, 0.14, 1.03)) + AO
        bone('feel' + sfx, F0_, F2_, 'head', s)
        b.tube([F0_, F1_, F2_], [0.028, 0.023, 0.018], 'feel' + sfx, lc, n=6, k=8)
        b.tube([F2_ + Z * 0.01, F2_ - Z * 0.08, F2_ - Z * 0.18], [0.012, 0.017, 0.040], 'feel' + sfx, LIME, n=8, k=7, mat=GLOW, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ belly larvae (the ammunition)
LC = V((0.56, 0.19, 1.045))
LAX = V((1, 0.06, -0.06)).normalized()

def build_larva(b, s):
    b.side = s
    bn = 'larva' + sfx_of(s)
    bone(bn, LC, LC + LAX * 0.23, 'root', s)

    def col(t, th, co):
        c = mix(mix(CREAM, PINK, 0.25), CREAM, 0.4 + 0.6 * sin(t * pi * 8) ** 2)
        return mix(mix(c, BELLY, 0.3), c, ss(-0.6, 0.3, sin(th)))
    b.tube([LC - LAX * 0.24, LC - LAX * 0.12, LC, LC + LAX * 0.12, LC + LAX * 0.20],
           [0.045, 0.082, 0.09, 0.082, 0.062], bn, col, n=10, k=17, mat=SKIN,
           mod=lambda t, th: 1 + 0.13 * sin(t * pi * 8) ** 2)
    hc = LC + LAX * 0.235
    b.blob(hc, LAX * 0.07, 0.066, 0.064, bn, mix(PINK, CREAM, 0.3), n=10, k=7, mat=SKIN)
    for y in (0.05, -0.05):
        b.blob(hc + V((0.025, y, 0.022)), V((0.016, 0, 0)), 0.018, 0.018, bn, BLACK, n=6, k=4, mat=EYE)
    b.spine(hc + LAX * 0.06 - Z * 0.02, hc + LAX * 0.10 - Z * 0.05, 0.014, bn, c0=TAN, c1=BROWN)

def build(b):
    build_body(b)
    build_tail(b)
    build_head(b)
    for s in (1, -1):
        build_wing(b, s)
        build_mite(b, s)
        build_larva(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NF, TRAVEL = 36, 2.4
ATTACK_FRAMES = 24
FIRE, LAND = 10, 18          # pose frames: the larvae leave the belly, and are under the ground

def follow(bfk, h):
    """Rotation and offset that carry a root bone at h along with the body's pose (the larvae are not its children,
    so that they can fly free)."""
    R = bfk[0]
    T = V(bfk[1]) if len(bfk) > 1 else V((0, 0, 0))
    bh = BONES['body'][0]
    return R, (R @ (V(h) - bh)) + bh + T - V(h)

def flap(fk, a, p, hang=0.7):
    """a: flap angles of the three span bones (degrees, up positive, each on top of the one before); p: pitch of the
    three trailing bones (positive lifts the trailing edge). The mites hang back toward the vertical."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i in range(3):
            fk['wing%d%s' % (i + 1, sfx)] = (Rx(s * d(a[i])),)
            fk['wr%d%s' % (i + 1, sfx)] = (Ry(d(p[i])),)
        fk['mite' + sfx] = (Rx(-s * d(hang * (a[0] + a[1]))),)

def glide(f):
    """Gliding forward: one slow wave per loop runs out along each wing and back across it, the body rising as the
    wings press down, the tail trailing in a slow S, the mites swinging under the wings."""
    w = 2 * pi * (f % NF) / NF
    fk = {
        'body': (Ry(d(2.0 + 1.5 * sin(w + 0.5))), (0, 0, -0.06 * sin(w - 0.5))),
        'head': (Ry(d(-2 + 3.0 * sin(w - 0.7))),),
    }
    for i in range(5):
        fk['tail%d' % (i + 1)] = (Ry(d((2.0 + i) * sin(w - 1.0 - 0.6 * i))) @ Rz(d((1.5 + 0.8 * i) * sin(w - 0.5 * i))),)
    a = (2 + 8 * sin(w), 7 * sin(w - 0.9), 10 * sin(w - 1.8))
    flap(fk, a, (-6 * cos(w - 0.4), -8 * cos(w - 1.3), -9 * cos(w - 2.2)))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['mite' + sfx] = (fk['mite' + sfx][0] @ Ry(d(7 * sin(w - 1.4 - o))),)
        R, off = follow(fk['body'], V((LC.x, LC.y * s, LC.z)))
        fk['larva' + sfx] = (R @ Rz(d(7 * sin(2 * w + o))) @ Ry(d(5 * sin(w + 1.0 + o))), off)
        fk['arm' + sfx] = (Ry(d(6 * sin(w - 1.2 - o))),)
        fk['claw' + sfx] = (Ry(d(8 * sin(w - 2.0 - o))),)
        fk['feel' + sfx] = (Ry(d(9 * sin(w - 1.6 + o))),)
    return fk, planted, {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: two slow wing waves run out along the wings, the body rising as
    they press down and drifting up and down once, rolling a little; the tail swings in a wide slow S, the head looks
    to one side and back, the mites swing under the wings and the larvae squirm. One gesture: the pincer arms are
    thrown up and out and the feelers with their glowing drops swing forward and apart, twice (frames 14-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    b2 = 2 * w
    flick = curve([(0, 0, 's'), (14, 0, 's'), (18, 1, 's'), (22, -0.25, 's'), (26, 1, 's'), (30, -0.2, 's'), (34, 0, 's'),
                   (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'body': (Ry(d(2.5) * osc(b2, -0.5)) @ Rx(d(3.5) * sin(w)), (0, 0, 0.06 * sin(w) - 0.07 * osc(b2, 0.5))),
        'head': (Rz(d(12) * sin(w)) @ Ry(d(4) * osc(b2, 0.7)),),
    }
    for i in range(5):
        fk['tail%d' % (i + 1)] = (Ry(d((2.5 + i) * osc(b2, 1.0 + 0.6 * i))) @ Rz(d((4 + 1.6 * i) * osc(w, 0.5 * i))),)
    a = (13 * sin(b2), 10 * osc(b2, 0.9), 13 * osc(b2, 1.8))
    flap(fk, a, (-7 * osc(b2, 0.4 - pi / 2), -9 * osc(b2, 1.3 - pi / 2), -10 * osc(b2, 2.2 - pi / 2)))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['mite' + sfx] = (fk['mite' + sfx][0] @ Ry(d(10 * osc(b2, 1.4 + o))),)
        R, off = follow(fk['body'], V((LC.x, LC.y * s, LC.z)))
        fk['larva' + sfx] = (R @ Rz(d(10 * osc(b2, -o))) @ Ry(d(7 * osc(w, -1.0 - o))), off)
        fk['arm' + sfx] = (Rz(s * d(22 * flick)) @ Ry(d(7 * osc(b2, 1.2 + o) - 42 * flick)),)
        fk['claw' + sfx] = (Ry(d(9 * osc(b2, 2.0 + o) - 45 * flick)),)
        fk['feel' + sfx] = (Ry(d(10 * osc(b2, 1.6 - o) - 50 * flick)) @ Rz(s * d(28 * flick)),)
    return fk, planted, {'larva.L': 1.0, 'larva.R': 1.0}

def attack(f):
    """Larva Fling: the beast rears nose-up with its wings raised and the larvae drawn back (0-7), beats the wings down
    and pitches forward as both larvae shoot out from under the belly (10), they tumble to the ground ahead (18) while
    it settles, and two new larvae slide out of the belly (21-24)."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

    def body_at(g):
        def cg(keys):
            return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], g)
        return (Ry(d(cg([(7, -11, 's'), (10.5, 9, 'i'), (14, 7, 'o')]))),
                (cg([(7, -0.16, 's'), (10.5, 0.20, 'i'), (14, 0.16, 'o')]), 0, cg([(7, 0.10, 's'), (10.5, -0.05, 'i'), (14, -0.02, 'o')])))
    fk = {'body': body_at(f),
          'head': (Ry(d(c([(7, -14, 's'), (10.5, 12, 'i'), (14, 8, 'o')]))),)}
    for i in range(5):
        fk['tail%d' % (i + 1)] = (Ry(d(c([(7, 5 + i, 's'), (11.5, -(6 + 2 * i), 'i'), (16, 3 + i, 'o')], 0.5 * i))),)
    a = (c([(7, 20, 's'), (11, -17, 'i'), (15, -10, 'o')]), c([(7.5, 11, 's'), (12, -13, 'i'), (16, -5, 'o')]),
         c([(8, 12, 's'), (13, -16, 'i'), (17, -5, 'o')]))
    flap(fk, a, (c([(6, 8, 's'), (10, -16, 'i'), (14, 6, 'o')]), c([(7, 10, 's'), (11, -18, 'i'), (15, 7, 'o')]),
                 c([(8, 10, 's'), (12, -18, 'i'), (16, 7, 'o')])), hang=0.8)
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mite' + sfx] = (fk['mite' + sfx][0] @ Ry(d(c([(7, -14, 's'), (11.5, 20, 'i'), (16, -9, 's'), (20, 4, 's')]))),)
        fk['arm' + sfx] = (Ry(d(c([(7, 18, 's'), (10.5, -34, 'i'), (15, -16, 'o')]))) @ Rz(s * d(c([(10.5, 22, 'i'), (15, 10, 'o')]))),)
        fk['claw' + sfx] = (Ry(d(c([(7, 22, 's'), (11, -30, 'i'), (16, -8, 'o')]))),)
        fk['feel' + sfx] = (Ry(d(c([(7, 14, 's'), (11, -26, 'i'), (16, 8, 's')]))),)
        h = V((LC.x, LC.y * s, LC.z))
        if f <= FIRE:      # drawn back, then thrown forward with the body
            R, off = follow(fk['body'], h)
            loc = V((curve([(0, 0, 's'), (7, -0.12, 's'), (FIRE, 0.16, 'i')], f), 0, curve([(0, 0, 's'), (7, 0.03, 's'), (FIRE, -0.04, 'i')], f)))
            fk['larva' + sfx] = (R @ Ry(d(curve([(0, 0, 's'), (7, -12, 's'), (FIRE, 10, 'i')], f))), off + R @ loc)
            scales['larva' + sfx] = 1 + curve([(7, 0.0, 's'), (FIRE, 0.30, 'i')], f)
        elif f < 21:       # free flight, a tumbling arc down to the ground ahead; it ends below the ground
            R, off = follow(body_at(FIRE), h)
            t = min(f, LAND) - FIRE
            fly = V((0.16 + 0.31 * t, s * 0.055 * t, -0.04 - 0.055 * t - 0.0145 * t * t))
            fk['larva' + sfx] = (Ry(d(10 + 50 * t)) @ Rz(s * d(8 * t)), off + fly)
            scales['larva' + sfx] = 1 + 0.30 * max(0.0, 1 - t / 2.5)
        else:              # the next larva slides out of the belly into the rest pose
            R, off = follow(fk['body'], h)
            u = curve([(21, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
            fk['larva' + sfx] = (R, off + R @ V((-0.24 * u, -s * 0.02 * u, 0.30 * u)))
            scales['larva' + sfx] = 1.0
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: glowing streaks behind the flung larvae
FXG, FXA = (0.22, 1.0, 0.06), (1.0, 0.42, 0.03)
F0, F1 = FIRE + 1, LAND + 0.5        # scene frames of the launch and the landing

def larva_pos(sfx):
    pb = bpy.data.objects['spore_matriarchRig'].pose.bones['larva' + sfx]
    return pb.head.copy()

def streak(sfx, side):
    def seg(fr):
        c = larva_pos(sfx)
        return c - side * 0.085, c + side * 0.085
    return seg

def splash(sfx, k, n=5):
    hit = []

    def seg(fr):
        if not hit:     # the first sample is taken at the landing frame
            p = larva_pos(sfx)
            hit.append(V((p.x, p.y, 0.04)))
        a = 2 * pi * k / n + (0.5 if sfx == '.R' else 0.0)
        g = max(0.0, fr - F1)
        dr = V((cos(a), sin(a), 0))
        return hit[0] + dr * 0.06 * g, hit[0] + dr * (0.12 + 0.10 * g) + Z * (0.05 + 0.10 * g - 0.016 * g * g)
    return seg

def trails():
    out = []
    for sfx in ('.L', '.R'):
        out.append(dict(seg=streak(sfx, Z), window=(F0, F1), reach=1.0, sparks=0.05, fade=3.2, spark_size=1.3))
        out.append(dict(seg=streak(sfx, Y), window=(F0, F1), reach=1.0, sparks=0.12, fade=2.6, color=FXA, spark_size=1.2))
        for k in range(5):
            out.append(dict(seg=splash(sfx, k), window=(F1, F1 + 4.0), reach=1.0, sparks=0.08 if k % 2 else 0, fade=3.0,
                            color=FXA if k % 2 else FXG))
    return out

def soft_bloom(path):
    """The kit's bloom, at full strength only for green-dominant pixels (the strike effect, the gems); the amber pods
    get a quarter of it, because the stock bloom washed them out to yellow-white in the attack clip."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * np.where(a[:, :, 1:2] > a[:, :, 0:1] * 1.08, 1.0, 0.25)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = soft_bloom

UNIT = dict(
    slug='spore_matriarch',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spore_matriarch_idle.png',
    describe='a huge manta-ray-shaped flying insect beast with broad veined chitin wings edged with glowing amber spore '
             'pods, a plated body, a long segmented tail, a small parasite slung under each wing and two pale larvae '
             'under its belly',
    paint_style='overlapping dark teal-green carapace plates with mauve-brown rims and glowing green gems, wings of dark '
                'teal bones and veined membrane cells that glow lime green near the body and turn dark brown toward the '
                'edges, clusters of glowing amber spore pods along the wing edges, amber compound eyes, tan mandibles, '
                'pale cream larvae.',
    build=build,
    frame=((0.05, 0, 1.55), 3.8),
    materials=MATS,
    limb_bones=('wing', 'wr', 'mite'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=glide, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXG, trails=trails()),
)
run(UNIT, __file__)
