"""Amber Ferry Balloon (sylvan_swarm, slug amber_ferry_dome): a floating transport. Run: ../kit/unit.sh amber_ferry_dome nopaint stills quick

An egg-shaped cluster of amber gas sacs in a dark web, a band of orange-rimmed scutes over its back, a small beetle
head, two pairs of pale wings, and a basket of brood sacs hanging below on tendons.
No weapon: the `Attack` clip shows its ability (unloading: the basket drops to the ground and releases its brood in green light)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import acos, asin, atan2, degrees

d = radians
MATS = [
    dict(name='Chitin', tex='carapace', normal=1.6, rough=0.36, coat=0.6, tile=0.55),
    dict(name='Eye', color=L(0.35, 1.0, 0.2), emit=2.2, rough=0.2),
    dict(name='Glow', color=LIME, emit=1.3, rough=0.3),
    dict(name='Wing', rough=0.35, coat=0.5),
    dict(name='Sac', rough=0.30, coat=0.7),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Plate', rough=0.34, coat=0.6),
]
CHITIN, EYE, GLOW, WING, SAC, HORN, PLATE = range(7)

AMB = L(1.0, 0.64, 0.12); AMB_L = L(1.0, 0.86, 0.40); AMB_D = L(0.90, 0.40, 0.06); UNDER = L(0.92, 0.46, 0.08)
YG = L(0.80, 0.86, 0.30); YG_L = L(0.92, 0.96, 0.55)
WEB = L(0.34, 0.24, 0.30); WEB_L = L(0.52, 0.38, 0.36)
PUR = L(0.34, 0.26, 0.46); PTEAL = L(0.22, 0.46, 0.44); PDARK = L(0.22, 0.18, 0.27)
RIM = L(0.90, 0.52, 0.16); RIM_L = L(1.0, 0.72, 0.34)
HB = L(0.32, 0.36, 0.42); HB_L = L(0.52, 0.62, 0.58); CLAW = L(0.36, 0.58, 0.54)
MAND = L(0.86, 0.58, 0.24); MAND_D = L(0.55, 0.32, 0.14)
WY = L(0.84, 0.88, 0.50); WY_T = L(0.74, 0.86, 0.46); VEIN = L(0.50, 0.33, 0.16)
TENDON = L(0.50, 0.34, 0.20); TENDON_L = L(0.72, 0.54, 0.32); TDR = L(0.50, 0.50, 0.26); TDR_L = L(0.80, 0.70, 0.42)
SLIME_RING = mix(WEB, GREEN_D, 0.5)

# ------------------------------------------------------------------ the body surface
C = V((0, 0, 2.3))
RX, RY, RZ = 1.3, 1.05, 0.93
# Sacs: (azimuth from +X toward +Y, elevation, angular radius in radians). Left half; mirrored unless on the midline.
CELLS_L = ((98, 17, 0.52), (50, 13, 0.42), (20, 8, 0.27), (140, 17, 0.38), (168, 12, 0.28),
           (75, 54, 0.42), (130, 54, 0.40), (28, 46, 0.34), (0, 88, 0.40), (180, 46, 0.34), (0, 34, 0.26),
           (110, -45, 0.46), (62, -43, 0.42), (24, -46, 0.30), (152, -43, 0.38), (180, -42, 0.28),
           (45, -76, 0.32), (135, -76, 0.32), (0, -89, 0.28))

def _dir(az, el):
    a, e = d(az), d(el)
    return V((cos(e) * cos(a), cos(e) * sin(a), sin(e)))

CELLS = []
for az, el, r in CELLS_L:
    CELLS.append((_dir(az, el), r))
    if az not in (0, 180):
        CELLS.append((_dir(-az, el), r))

def cell(u):
    """For the unit direction u: (distance to the nearest sac centre / its radius, distance to the web in radians,
    index of the sac)."""
    best = (9.0, 0.3, 0)
    second = 9.0
    for i, (c, r) in enumerate(CELLS):
        dn = acos(max(-1.0, min(1.0, u.dot(c)))) / r
        if dn < best[0]:
            second = best[0]
            best = (dn, r, i)
        elif dn < second:
            second = dn
    edge = (second - best[0]) * best[1] * 0.5
    return best[0], edge, best[2]

def udir(phi, th):
    return V((-cos(phi), -sin(phi) * cos(th), sin(phi) * sin(th)))

def groove(phi, th):
    """Radius factor: every sac bulges between the strands of the web."""
    dn, edge, _ = cell(udir(phi, th))
    return 0.93 - 0.10 * (1 - ss(0.0, 0.19, edge)) + 0.085 * sqrt(max(0.0, 1 - min(dn, 1.0) ** 2))

def surf(phi, th, lift=0.0):
    """Point and normal of the body. phi: angle from the rear pole (0) to the front pole (pi); th: angle around X
    (0 = right side, 90 degrees = top, 180 = left)."""
    f = groove(phi, th)
    p = C + V((-RX * cos(phi), -RY * sin(phi) * cos(th) * f, RZ * sin(phi) * sin(th) * f))
    n = V((-cos(phi) / RX, -sin(phi) * cos(th) / RY, sin(phi) * sin(th) / RZ)).normalized()
    return p + n * lift, n

def on_dir(v, lift=0.0):
    return surf(acos(max(-1, min(1, -v.x))), atan2(v.z, -v.y), lift)

def trace_web():
    """The strands of the web: for every two neighbouring sacs the line between them, as unit directions, and the
    points where three sacs meet."""
    def dn(p, i):
        return acos(max(-1.0, min(1.0, p.dot(CELLS[i][0])))) / CELLS[i][1]
    edges, nodes = [], []
    for i in range(len(CELLS)):
        for j in range(i + 1, len(CELLS)):
            ci, ri = CELLS[i]; cj, rj = CELLS[j]
            if ci.angle(cj) > (ri + rj) * 1.5:
                continue
            g = (cj - ci).normalized()

            def proj(p):
                lo, hi = -0.25, 0.25
                f = lambda s_: dn((p + g * s_).normalized(), i) - dn((p + g * s_).normalized(), j)
                if f(lo) > 0 or f(hi) < 0:
                    return None
                for _ in range(18):
                    mid = (lo + hi) / 2
                    lo, hi = (mid, hi) if f(mid) < 0 else (lo, mid)
                return (p + g * lo).normalized()

            def valid(p):
                return p is not None and all(dn(p, k) >= dn(p, i) - 1e-4 for k in range(len(CELLS)) if k not in (i, j))
            m = proj((ci * rj + cj * ri).normalized())
            if not valid(m):
                continue
            halves = []
            for sgn in (1, -1):
                p, pts = m, []
                for _ in range(60):
                    q = proj((p + p.cross(g).normalized() * sgn * 0.045).normalized())
                    if valid(q):
                        pts.append(q); p = q
                        continue
                    if q is not None:      # a third sac takes over between p and q: find where
                        a, bq = p, q
                        for _ in range(8):
                            mid = proj(((a + bq) / 2).normalized())
                            a, bq = (mid, bq) if valid(mid) else (a, mid)
                        pts.append(a)
                        nodes.append(a)
                    break
                halves.append(pts)
            edges.append(halves[1][::-1] + [m] + halves[0])
    return edges, nodes

def on(az, el, lift=0.0):
    """Point and normal of the body in the direction az (degrees from +X toward +Y), el (degrees up)."""
    v = _dir(az, el)
    return surf(acos(max(-1, min(1, -v.x))), atan2(v.z, -v.y), lift)

P0, P1 = d(2.5), d(177.5)
WEB_EDGES, WEB_NODES = trace_web()

def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('sac', C, C + V((0, 0, 0.5)), 'root')
    m = 82
    phis = [P0 + (P1 - P0) * i / (m - 1) for i in range(m)]

    def col(t, th, co):
        phi = P0 + (P1 - P0) * t
        u = udir(phi, th)
        dn, edge, idx = cell(u)
        c = mix(mix(AMB_D, WEB, 0.25), AMB, ss(0.0, 0.22, edge))
        if idx % 3 == 1:
            c = mix(c, YG, 0.32)
        # honeycomb mottling inside the sacs
        hc = sin(15 * co.x + 2.0 * sin(9 * co.z)) * sin(15 * co.z + 2.0 * sin(8 * co.y + 3 * co.x))
        c = mix(c, YG_L, 0.22 * ss(0.6, 1.0, abs(hc)) * ss(0.05, 0.2, edge))
        # a soft highlight on the upper half of each sac
        c = mix(c, AMB_L, 0.5 * ss(0.8, 0.1, dn) * ss(-0.5, 0.5, u.z))
        c = mix(c, UNDER, 0.55 * ss(-0.5, -0.95, u.z))
        c = mix(mix(WEB_L, YG, 0.25), c, ss(0.035, 0.075, edge))
        return mix(WEB, c, ss(0.0, 0.042, edge))
    b.tube([C + V((-RX * cos(p), 0, 0)) for p in phis], [(RY * sin(p), RZ * sin(p)) for p in phis], 'sac', col,
           n=96, up=Z, mat=SAC, capk=0.5, mod=lambda t, th: groove(P0 + (P1 - P0) * t, th))
    # the web: a strand in every groove between two sacs (not under the scutes)
    for e in WEB_EDGES:
        mid = e[len(e) // 2]
        if len(e) < 2 or (mid.z > 0.80 and abs(mid.y) < 0.5):
            continue
        pts = [on_dir(p, 0.012)[0] for p in e]
        b.tube(pts, [0.03] * len(pts), 'sac', lambda t, th, co: mix(WEB, WEB_L, ss(-0.3, 0.9, sin(th))), n=5, mat=HORN,
               up=on_dir(mid)[1], capk=0.3)

def build_goo(b):
    """Glowing pustules where the web's strands meet, and slime hanging from them."""
    seen = []
    for p in WEB_NODES:
        if p.y > 0.03 and -0.85 < p.z < 0.66 and all(p.angle(q) > 0.08 for q in seen):
            seen.append(p)
    for s in (1, -1):
        b.side = s
        for i, v in enumerate(seen):
            p, n = on_dir(v, 0.02)
            b.spot(p + n * 0.035, n, (0.075, 0.05, 0.062)[i % 3], 'sac', ring=SLIME_RING)
            if i % 2 == 0 and -0.6 < v.z < 0.3:
                ln = (0.22, 0.13, 0.17)[i % 3]
                p = p + n * 0.02 - Z * 0.03
                b.tube([p, p + n * 0.01 - Z * ln * 0.55, p + n * 0.015 - Z * ln], [0.024, 0.012, 0.028], 'sac', LIME,
                       n=7, k=7, mat=GLOW, capk=1.0)
        for i, e in enumerate(WEB_EDGES):       # and smaller ones along some strands
            v = e[len(e) // 2]
            if i % 3 == 0 and v.y > 0.03 and -0.8 < v.z < 0.6 and len(e) > 4:
                p, n = on_dir(v, 0.04)
                b.spot(p, n, 0.038, 'sac', ring=SLIME_RING)
        for az, el, r in ((118, 40, 0.135), (36, 34, 0.10)):
            p, n = on(az, el, 0.03)
            b.spot(p, n, r, 'sac', ring=SLIME_RING)
        # slime running down from the big pustule
        pts = [on(az, el, 0.05)[0] for az, el in ((116, 33), (110, 25), (113, 16), (107, 8))]
        b.tube(pts, [(0.045, 0.014), (0.022, 0.012), (0.028, 0.012), (0.034, 0.016)], 'sac', LIME, n=8, k=9,
               up=on(110, 20)[1], mat=GLOW)
    b.side = 1

# ------------------------------------------------------------------ scutes over the back
def scute(b, phi, th, dphi, w, lift=0.05):
    """One plate lying on the body, centred at (phi, th) degrees: a flat orange plate with a pointed rear end and a
    dark inset field on it."""
    nm = surf(d(phi), d(th))[1]
    bend = -0.27 * w / 0.45
    us = (-0.5, -0.36, -0.2, 0.0, 0.2, 0.36, 0.5)
    tip = lambda u: 0.05 * ss(-0.2, -0.5, u)        # the pointed rear end stands up a little
    pts = [surf(d(phi + dphi * u), d(th), lift + tip(u) + 0.03 * (0.5 - u))[0] for u in us]
    b.tube(pts, [(w * f, 0.012 + 0.016 * f) for f in (0.10, 0.62, 1.0, 1.0, 0.97, 0.80, 0.56)], 'sac',
           lambda t, th_, co: mix(PDARK, mix(RIM, RIM_L, ss(0.5, 1.0, abs(cos(th_)))), ss(-0.4, 0.1, sin(th_))),
           up=nm, n=14, e=4.0, bend=bend, capk=0.4, mat=PLATE)

    def col(t, th_, co):
        feather = abs(sin(4.0 * acos(max(-1.0, min(1.0, cos(th_)))) + 2.5 * t))
        return mix(mix(PUR, PTEAL, ss(0.1, 0.9, t)), PDARK, 0.6 * ss(0.5, 1.0, feather))
    us = (-0.36, -0.24, -0.1, 0.1, 0.28, 0.42)
    pts = [surf(d(phi + dphi * u), d(th), lift + tip(u) + 0.016 + 0.03 * (0.5 - u))[0] for u in us]
    b.tube(pts, [(w * f * 0.84, 0.010 + 0.014 * f) for f in (0.12, 0.62, 1.0, 1.0, 0.86, 0.58)], 'sac', col,
           up=nm, n=14, e=4.0, bend=bend * 0.92, capk=0.4, mat=PLATE)

def build_scutes(b):
    b.side = 1
    mid = ((30, 0.24), (50, 0.33), (72, 0.39), (95, 0.41), (118, 0.39), (140, 0.33), (159, 0.25))
    for phi, w in mid:
        scute(b, phi, 90, 27, w, 0.07)
    for s in (1, -1):
        b.side = s
        for phi, w in ((40, 0.17), (61, 0.22), (83, 0.24), (106, 0.24), (129, 0.22), (150, 0.17)):
            scute(b, phi, 90 + 35, 24, w, 0.045)
    b.side = 1

# ------------------------------------------------------------------ head
PH = on(0, -24)[0]
HD = V((0.82, 0, -0.57)).normalized()     # the way the head points
HF = V((0.57, 0, 0.82)).normalized()      # its upper side
HS = 1.25   # head size

def hp(a, f=0.0, y=0.0):
    """A point of the head: a along its axis, f toward its upper side, y to the left (model units before HS)."""
    return PH + (HD * a + HF * f + V((0, y, 0))) * HS

def build_head(b):
    b.side = 1
    bone('head', hp(-0.1), hp(0.3), 'sac')

    def hcol(t, th, co):
        c = mix(HB, HB_L, ss(0.2, 1.0, sin(th)) * 0.7)
        c = mix(c, PUR, 0.3 * ss(0.3, 0.9, sin(th)) * (0.5 + 0.5 * sin(t * pi * 5) ** 2))
        return mix(c, mix(HB, WEB, 0.5), ss(0.8, 1.0, t))
    b.tube([hp(-0.16), hp(0.08), hp(0.27), hp(0.42)],
           [V(r) * HS for r in ((0.18, 0.11), (0.26, 0.155), (0.21, 0.13), (0.10, 0.07))], 'head', hcol, up=HF, k=12, n=18, e=2.6, mat=PLATE)
    # brow plate with an orange edge, like the scutes
    b.tube([hp(-0.08, 0.12), hp(0.10, 0.15), hp(0.26, 0.10)],
           [V(r) * HS for r in ((0.12, 0.03), (0.22, 0.05), (0.07, 0.03))], 'head',
           lambda t, th, co: mix(mix(PUR, PTEAL, t), RIM, ss(0.6, 0.9, abs(cos(th)))), up=HF, k=9, n=14, e=3.0,
           bend=-0.25, capk=1.4, mat=PLATE)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        up_e = HF + V((0, 0.7, 0))
        b.blob(hp(0.27, 0.035, 0.150), (HD * 0.10 + V((0, -0.045, 0))) * HS, 0.062 * HS, 0.05 * HS, 'head', mix(HB, WEB, 0.6),
               up=up_e, n=10, k=7)
        b.blob(hp(0.275, 0.062, 0.168), (HD * 0.085 + V((0, -0.04, 0))) * HS, 0.048 * HS, 0.042 * HS, 'head', LIME,
               up=up_e, n=10, k=7, mat=EYE)
        # mandible: a hooked pincer
        mp = [hp(0.36, -0.035, 0.085), hp(0.50, -0.06, 0.16), hp(0.63, -0.10, 0.135), hp(0.70, -0.13, 0.05)]
        bone('mand' + sfx, mp[0], mp[3], 'head', s)
        b.tube(mp, [V(r) * HS for r in ((0.042, 0.03), (0.046, 0.03), (0.03, 0.022), (0.005, 0.005))], 'mand' + sfx,
               lambda t, th, co: mix(MAND, MAND_D, ss(0.45, 1.0, t)), up=HF, k=12, n=10, e=2.4, capk=2.0, mat=HORN)
        p = cr(mp, 21)[10]
        b.spine(p + V((0, -0.03, 0)) * HS, p + (V((0, -0.10, 0)) + HD * 0.03) * HS, 0.022 * HS, 'mand' + sfx, c0=MAND, c1=MAND_D)
        for y, ln in ((0.028, 0.10), (0.068, 0.08)):
            b.spine(hp(0.40, -0.045, y), hp(0.45, -0.045 - ln, y), 0.024 * HS, 'head', c0=MAND, c1=TAN)
        # beaded antenna on two bones
        A = [hp(0.20, 0.115, 0.10)]
        A += [A[0] + V((0.20, 0.15, 0.13)), A[0] + V((0.46, 0.29, 0.07))]
        a1, a2 = 'ant1' + sfx, 'ant2' + sfx
        bone(a1, A[0], A[1], 'head', s); bone(a2, A[1], A[2], a1, s)
        b.blob(A[0], (0, 0, 0.03), 0.04, 0.04, 'head', HB, k=6, n=8)
        beads = 8
        b.tube(A, [0.03, 0.024, 0.010], lambda t, co, a1=a1, a2=a2: [(a1, 1 - ss(0.4, 0.6, t)), (a2, ss(0.4, 0.6, t))],
               lambda t, th, co: mix(mix(MAND_D, ORANGE, 0.4 + 0.5 * t), RIM_L, 0.5 * sin(t * pi * beads) ** 2), n=7,
               up=(0, 0, 1), k=beads * 4 + 1, mod=lambda t, th: 0.7 + 0.55 * sin(t * pi * beads) ** 2, mat=HORN, S=0.2)
        # a small fore leg with a teal claw, tucked under the head
        f0 = hp(0.02, -0.11, 0.13)
        f1 = f0 + V((0.10, 0.11, -0.15)); f2 = f1 + V((0.13, -0.02, -0.10)); f3 = f2 + V((0.05, -0.07, -0.13))
        bone('fleg' + sfx, f0, f2, 'head', s)
        b.tube([f0, f1, f2], [0.045, 0.034, 0.03], 'fleg' + sfx, lambda t, th, co: mix(HB, HB_L, t), n=8, k=7, mat=HORN)
        b.blob(f1, (0, 0, 0.035), 0.042, 0.042, 'fleg' + sfx, HB_L, n=8, k=6)
        b.tube([f2, f2.lerp(f3, 0.5) + V((0.04, 0, 0)), f3], [(0.036, 0.026), (0.034, 0.02), (0.004, 0.004)], 'fleg' + sfx,
               lambda t, th, co: mix(HB_L, CLAW, ss(0.0, 0.5, t)), n=8, k=8, capk=2.0, mat=HORN)
        b.spine(f2.lerp(f3, 0.45), f2.lerp(f3, 0.45) + V((-0.07, -0.03, -0.03)), 0.016, 'fleg' + sfx, c0=CLAW, c1=HB_L)
    b.side = 1

# ------------------------------------------------------------------ wings
W0 = on(124, -9, 0.03)[0]
DF, LF = V((-0.32, 0.92, 0.22)).normalized(), 1.55     # fore wing: direction and length
DH, LH = V((-0.22, 0.84, -0.42)).normalized(), 1.40    # hind wing

def wing(b, B, D, ln, a, bones, chord):
    """A flat veined wing from B along D, pale yellow-green."""
    nrm = chord.cross(D).normalized()
    side = D.cross(nrm)
    wf = lambda t, co: [(bones[0], 1 - ss(0.42, 0.62, (co - B).dot(D) / ln)), (bones[1], ss(0.42, 0.62, (co - B).dot(D) / ln))]
    keys = [(0, 0.035), (0.22, 0.60 * a), (0.60, a), (0.86, 0.80 * a), (1, 0.22 * a)]
    half = lambda t: keyed([(k, (v, v)) for k, v in keys], t)[0]

    def col(t, th, co):
        c = mix(WY, WY_T, ss(0.3, 0.95, t))
        c = mix(c, YG_L, 0.4 * sin(t * pi * 6) ** 2 * ss(0.9, 0.3, abs(cos(th))))
        c = mix(c, mix(c, VEIN, 0.6), ss(0.72, 1.0, abs(cos(th))))
        return mix(VEIN, c, ss(0.0, 0.12, t))
    ts = [i / 19 for i in range(20)]
    b.tube([B + D * ln * t for t in ts], [(half(t), 0.007) for t in ts], wf, col, n=12, up=nrm, e=2.0, capk=3.0,
           mat=WING)
    pt = lambda t, u: B + D * ln * t + side * half(t) * u
    for path, r in (([(0.0, 0.0), (0.3, 0.88), (0.62, 0.92), (0.97, 0.3)], 0.024),
                    ([(0.03, 0.0), (0.45, 0.25), (0.92, 0.45)], 0.013), ([(0.03, 0.0), (0.45, -0.15), (0.9, -0.3)], 0.013),
                    ([(0.03, 0.0), (0.35, -0.6), (0.72, -0.9)], 0.013), ([(0.5, 0.86), (0.56, 0.2), (0.6, -0.9)], 0.01),
                    ([(0.76, 0.85), (0.8, 0.3), (0.8, -0.8)], 0.01), ([(0.26, 0.86), (0.3, 0.1), (0.36, -0.75)], 0.01)):
        b.tube([pt(t, u) for t, u in path], [r, r * 0.8, r * 0.5] if len(path) == 3 else [r, r, r * 0.8, r * 0.4], wf,
               VEIN, n=5, k=8, up=nrm, mat=WING)

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    f1, f2, h1, h2 = 'wingF' + sfx, 'wingF2' + sfx, 'wingH' + sfx, 'wingH2' + sfx
    out = V((-0.3, 0.92, -0.05)).normalized()
    B = W0 + out * 0.20
    bone(f1, B, B + DF * LF * 0.52, 'sac', s); bone(f2, B + DF * LF * 0.52, B + DF * LF, f1, s)
    bone(h1, B, B + DH * LH * 0.52, 'sac', s); bone(h2, B + DH * LH * 0.52, B + DH * LH, h1, s)
    # a thick knuckle on the girdle carries both wing roots
    b.tube([W0 - out * 0.06, W0 + out * 0.10, B + out * 0.03], [0.085, 0.06, 0.05], 'sac',
           lambda t, th, co: mix(WEB, TENDON_L, 0.3 + 0.6 * t), n=9, k=7, mat=HORN)
    b.blob(B, out * 0.06, 0.065, 0.065, 'sac', TENDON_L, n=9, k=6, mat=HORN)
    wing(b, B + DF * 0.02 + Z * 0.02, DF, LF, 0.27, (f1, f2), V((1, 0, -0.15)))
    wing(b, B + DH * 0.02 - Z * 0.02, DH, LH, 0.29, (h1, h2), V((1, 0, 0.35)))

# ------------------------------------------------------------------ the basket of brood sacs below
BK = V((0, 0, 1.42))            # where the basket swings from
BC = V((-0.03, 0, 0.86))        # centre of the cluster
NPOD = 6
PR = 0.43
POD = [(BC + V((PR * cos(d(30 + 60 * i)), PR * sin(d(30 + 60 * i)), 0.03 * (-1) ** i)), 0.28 if i % 2 else 0.25) for i in range(NPOD)]

def build_basket(b):
    b.side = 1
    bone('basket', BK, V((BC.x, 0, 0.55)), 'sac')

    def podcol(i):
        def col(t, th, co):
            c = mix(AMB_D, AMB, ss(0.0, 0.5, t))
            c = mix(c, AMB_L, 0.6 * ss(0.45, 0.75, t) * ss(0.2, 0.9, sin(th + i)))
            c = mix(c, YG, 0.5 * ss(0.35, 0.0, t))
            # the grub curled inside shows as a pale banded crescent
            g = ss(0.07, 0.0, abs(t - 0.42 - 0.12 * sin(th))) * ss(-0.2, 0.6, cos(th + 2.0 * i))
            c = mix(c, mix(TDR_L, AMB_L, 0.5 + 0.5 * sin(th * 9)), 0.7 * g)
            # a net of tendon over the top
            return mix(c, TENDON, 0.9 * ss(0.84, 0.95, t))
        return col
    for i, (p, r) in enumerate(POD):
        b.blob(p, (0, 0, r * 1.05), r, r, 'basket', podcol(i), n=14, k=10, mat=SAC)
        for j in range(5):      # a net of tendon holds each sac
            a = d(72 * j + 20 * i)
            pts = [p + V((cos(a) * r * sin(q), sin(a) * r * sin(q), r * 1.05 * cos(q))) * 1.03 for q in (0.1, 0.7, 1.3, 1.9)]
            b.tube(pts, [0.024, 0.017, 0.012, 0.004], 'basket', lambda t, th, co: mix(TENDON, TENDON_L, t), n=5, k=7, mat=HORN)
    b.blob(BC - Z * 0.16, (0, 0, 0.24), 0.26, 0.26, 'basket', podcol(7), n=12, k=8, mat=SAC)
    # glowing slime pooled in the middle and dripping between the sacs
    b.blob(BC + Z * 0.15, (0.27, 0, 0), 0.27, 0.10, 'basket', LIME, n=12, k=7, mat=GLOW)
    for i in (0, 2, 3, 5):
        a = d(60 * i)
        p = BC + V((0.46 * cos(a), 0.46 * sin(a), -0.10))
        b.tube([p + Z * 0.14, p, p - Z * 0.16], [0.03, 0.022, 0.034], 'basket', LIME, n=7, k=7, mat=GLOW, capk=1.0)
    p = POD[0][0] + V((0.20, 0.11, 0.06))
    b.spot(p, (0.7, 0.4, 0.5), 0.07, 'basket', ring=SLIME_RING)
    # tendons: from the body down to a knot, then forking onto the two sacs below
    for i in range(NPOD):
        az = 60 * i
        rr = _dir(az, 0)
        p0 = on(az, -47, -0.03)[0]
        kn = V((BC.x + 0.44 * rr.x, 0.44 * rr.y, 1.27))
        mid = p0.lerp(kn, 0.5) + rr * 0.03
        wf = lambda t, co: [('sac', 1 - ss(0.1, 0.95, t)), ('basket', ss(0.1, 0.95, t))]
        tc = lambda t, th, co: mix(TENDON, TENDON_L, 0.5 + 0.5 * sin(t * 23))
        b.tube([p0, mid, kn], [0.06, 0.034, 0.036], wf, tc, n=7, k=9, mat=HORN)
        # the tendon's root spreads over the body like a web
        for da in (-16, 16):
            q = on(az + da, -30, 0.0)[0]
            b.tube([q, on(az + da * 0.5, -40, 0.01)[0], p0.lerp(mid, 0.3)], [0.012, 0.02, 0.026], 'sac', TENDON, n=5, k=6, mat=HORN)
        b.blob(kn, (0, 0, 0.06), 0.056, 0.056, 'basket', lambda t, th, co: mix(TENDON, TENDON_L, sin(t * pi * 3) ** 2), n=8, k=7, mat=HORN)
        for j in (i, (i - 1) % NPOD):
            pp, pr = POD[j]
            top = pp + V((0, 0, pr * 0.95))
            b.tube([kn, kn.lerp(top, 0.5) - Z * 0.02, top], [0.032, 0.022, 0.034], 'basket', tc, n=6, k=6, mat=HORN)
    # curling tendrils and claws under the sacs
    for i, (p, r) in enumerate(POD):
        a = d(30 + 60 * i)
        rr = V((cos(a), sin(a), 0)); tt = V((-rr.y, rr.x, 0))
        q = p + rr * r * 0.45 - Z * r * 0.8
        name = 'tdr%d' % i
        bone(name, q, q + rr * 0.16 - Z * 0.22, 'basket')
        for sg, ln in ((1, 1.0), (-1, 0.8), (0, 1.15)):
            q0 = q + tt * 0.07 * sg - rr * (0.05 if sg == 0 else 0)
            q1 = q0 + (rr * 0.08 + tt * 0.03 * sg - Z * 0.13) * ln
            q2 = q1 + (rr * 0.12 - tt * 0.03 * sg - Z * 0.07) * ln
            q3 = q2 + (rr * 0.05 + tt * 0.05 * sg + Z * 0.06) * ln
            b.tube([q0, q1, q2, q3], [0.032, 0.024, 0.016, 0.005], name, lambda t, th, co: mix(TDR, TDR_L, t), n=6, k=10,
                   mat=HORN, capk=1.5)
        if i in (0, 5):     # the front sacs carry small claws
            for sg in (1, -1):
                c0 = p + rr * r * 0.9 + tt * 0.07 * sg - Z * 0.05
                b.spine(c0, c0 + rr * 0.10 - Z * 0.13, 0.026, 'basket', c0=TENDON_L, c1=L(0.95, 0.85, 0.6), mid=c0 + rr * 0.10 - Z * 0.03)

def build(b):
    build_body(b)
    build_goo(b)
    build_scutes(b)
    build_head(b)
    for s in (1, -1):
        build_wings(b, s)
    build_basket(b)

# ------------------------------------------------------------------ clips
WALK_FRAMES, ATTACK_FRAMES, TRAVEL = 32, 28, 1.0

def walk(f):
    """Drift: the body bobs once and leans into the motion, the wings beat four times, the basket trails behind and
    swings, its tendrils wave."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    fk = {
        'sac': (Ry(d(3) + d(1.3) * sin(w + 0.6)) @ Rx(d(1.5) * sin(w)), (0, 0, 0.06 * sin(w) + 0.012 * sin(4 * w + 0.5))),
        'head': (Ry(d(3) * sin(w + 1.2)),),
        'basket': (Ry(d(7) + d(4.5) * sin(w - 1.3)) @ Rx(d(3) * sin(w - 0.4)),),
    }
    for i in range(NPOD):
        fk['tdr%d' % i] = (Ry(d(12) + d(11) * sin(2 * w - 1.1 * i)) @ Rx(d(6) * sin(w - 0.9 * i)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.7
        fk['wingF' + sfx] = (Rx(s * d(22) * sin(4 * w)),)
        fk['wingF2' + sfx] = (Rx(s * d(15) * sin(4 * w - 1.0)),)
        fk['wingH' + sfx] = (Rx(s * d(19) * sin(4 * w - 0.8)),)
        fk['wingH2' + sfx] = (Rx(s * d(13) * sin(4 * w - 1.8)),)
        fk['mand' + sfx] = (Rz(s * d(5) * sin(2 * w + 0.4)),)
        fk['ant1' + sfx] = (Ry(d(5) * sin(2 * w - 1.2 + o)) @ Rz(s * d(3) * sin(w + o)),)
        fk['ant2' + sfx] = (Ry(d(9) * sin(2 * w - 2.2 + o)),)
        fk['fleg' + sfx] = (Ry(d(9) * sin(2 * w + 2.0 * o)),)
    return fk, planted, {'sac': 1 + 0.015 * sin(w + pi)}

RELEASE = 12.0   # pose frame at which the basket opens
DROP = 0.30      # how far the basket sinks below its rest height

def attack(f):
    """Unloading: the body swells and rises with the basket drawn up and the wings raised (0-9), then sinks while
    the basket drops to the ground and its tendrils splay open (9-12, the brood leaves at 12), holds over the
    glowing ground, and gathers itself back into the rest pose at 28."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'sac': (Ry(d(c([(9, -3, 's'), (12, 4, 'i'), (18, 1, 's')]))),
                (0, 0, c([(9, 0.09, 's'), (12, -0.10, 'i'), (16, -0.06, 's'), (21, -0.07, 's')]))),
        'head': (Ry(d(c([(9, -8, 's'), (12, 14, 'i'), (17, 6, 's'), (22, 8, 's')]))),),
        'basket': (Ry(d(c([(9, -5, 's'), (12, 2, 'i'), (15, -2, 's')]))),
                   (0, 0, c([(9, 0.10, 's'), (12, -DROP, 'i'), (14, -DROP + 0.05, 'o'), (17, -DROP, 's'), (21, -DROP + 0.02, 's')]))),
    }
    for i in range(NPOD):
        a = d(30 + 60 * i)
        tt = V((-sin(a), cos(a), 0))      # about this axis a negative turn lifts the tendril outward
        keys = [(9, 14, 's'), (12, -62, 'i'), (15, -50, 's'), (21, -56, 's')]
        fk['tdr%d' % i] = (Matrix.Rotation(d(c(keys, 0.2 * (i % 3))), 4, tt),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        wk = [(9, 30, 's'), (12, -30, 'i'), (15, 12, 's'), (18, -14, 's'), (21, 8, 's'), (24, -4, 's')]
        fk['wingF' + sfx] = (Rx(s * d(c(wk))),)
        fk['wingF2' + sfx] = (Rx(s * d(0.7 * c(wk, 1.0))),)
        fk['wingH' + sfx] = (Rx(s * d(0.85 * c(wk, 0.6))),)
        fk['wingH2' + sfx] = (Rx(s * d(0.6 * c(wk, 1.6))),)
        fk['mand' + sfx] = (Rz(s * d(c([(9, 18, 's'), (12, -7, 'i'), (16, 3, 's')]))),)
        fk['ant1' + sfx] = (Ry(d(c([(9, -12, 's'), (12, 16, 'i'), (17, -5, 's')], 0.5))),)
        fk['ant2' + sfx] = (Ry(d(c([(9, -18, 's'), (12, 26, 'i'), (17, -9, 's')], 1.5))),)
        fk['fleg' + sfx] = (Ry(d(c([(9, -20, 's'), (12, 25, 'i'), (17, 8, 's'), (22, 12, 's')]))),)
    return fk, planted, {'sac': 1 + c([(9, 0.07, 's'), (12, -0.08, 'i'), (16, 0.02, 's'), (21, -0.01, 's')]),
                         'basket': 1 + c([(9, -0.10, 's'), (12, 0.16, 'i'), (15, 0.06, 's'), (21, 0.10, 's')])}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering loop from and to the rest pose: the body bobs, rolls and breathes, the wings beat slowly twice, the
    basket swings below like a pendulum with its tendrils curling, the head looks to one side and back while the
    antennae sway, and one small gesture: the pincers open and snap twice (frames 20-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    snap = curve([(0, 0, 's'), (20, 0, 's'), (23, 1, 's'), (26, -0.3, 's'), (29, 1, 's'), (32, -0.3, 's'), (35, 0, 's'),
                  (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'sac': (Ry(d(3.0) * osc(w, 0.6)) @ Rx(d(3.5) * sin(w)), (0, 0, 0.10 * sin(w))),
        'head': (Rz(d(11) * sin(w)) @ Ry(d(5) * osc(2 * w, 0.8)),),
        'basket': (Ry(d(8) * osc(w, 1.3)) @ Rx(d(7) * osc(w, 0.5)),),
    }
    for i in range(NPOD):
        fk['tdr%d' % i] = (Ry(d(16) * osc(2 * w, 1.1 * i)) @ Rx(d(9) * osc(w, 0.9 * i)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.7
        fk['wingF' + sfx] = (Rx(s * d(17) * sin(2 * w)),)
        fk['wingF2' + sfx] = (Rx(s * d(12) * osc(2 * w, 1.0)),)
        fk['wingH' + sfx] = (Rx(s * d(15) * osc(2 * w, 0.8)),)
        fk['wingH2' + sfx] = (Rx(s * d(10) * osc(2 * w, 1.8)),)
        fk['mand' + sfx] = (Rz(s * d(16) * snap),)
        fk['ant1' + sfx] = (Ry(d(9) * osc(w, 1.2 + o)) @ Rz(s * d(6) * osc(2 * w, o)),)
        fk['ant2' + sfx] = (Ry(d(14) * osc(w, 2.2 + o)),)
        fk['fleg' + sfx] = (Ry(d(13) * osc(2 * w, 2.0 * o)),)
    return fk, planted, {'sac': 1 + 0.04 * sin(2 * w), 'basket': 1.0}

# ------------------------------------------------------------------ effect: green light pours from the open basket
VENT = V((BC.x, 0, 0.40))
SIDE = V((0.87, 0.5, 0)).normalized()
F0 = RELEASE + 1     # scene frame of the release
BEAM = (0.22, 1.0, 0.12)
POOL = (0.50, 1.0, 0.10)

def drop(i):
    """A mote falling from the basket to the ground, drifting outward."""
    a = d(i * 40 + 10)
    r = 0.25 + 0.6 * ((i * 37) % 10) / 10
    f0 = F0 + (i % 4) * 1.5
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 3.5))
        p = VENT + V((cos(a), sin(a), 0)) * r * u - Z * 0.39 * u ** 1.6
        return p - SIDE * 0.05, p + SIDE * 0.05
    return dict(seg=seg, window=(f0, f0 + 3.5), reach=1.0, sparks=0.05, fade=3.5)

def burst(i):
    """The flash at the basket as it opens."""
    def seg(f):
        u = (f - (F0 - 0.5)) / 2.5
        a = d(i * 60 + 70 * u)
        return VENT + Z * 0.1, VENT + Z * 0.1 + V((cos(a) * 0.9, sin(a) * 0.9, -0.25)) * (0.15 + 0.45 * u)
    return dict(seg=seg, window=(F0 - 0.5, F0 + 2.0), reach=0.8, sparks=0.0, fade=2.5)

def pool(i, f0, rmax, life):
    """One arc of a ring of light spreading over the ground below."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.15 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = d(i * 20 - 10.4), d(i * 20 + 10.4)
        return V((VENT.x + cos(a0) * r, sin(a0) * r, 0.03)), V((VENT.x + cos(a1) * r, sin(a1) * r, 0.03))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.12, fade=5.0, color=POOL)

FX = dict(clip='Attack', color=BEAM,
          trails=[burst(i) for i in range(6)] + [drop(i) for i in range(9)]
          + [pool(i, F0 + 1.5, 1.5, 6.5) for i in range(18)] + [pool(i, F0 + 5.5, 1.0, 5.5) for i in range(18)])

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one would also bloom the lit amber sacs."""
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
    slug='amber_ferry_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/amber_ferry_dome_idle.png',
    describe='a floating transport balloon creature: an egg-shaped cluster of translucent amber-yellow gas sacs with a honeycomb pattern, held in a dark purple-brown web, a band of dark purple-teal scutes with orange rims over its back, a small beetle head with glowing green eyes, pincers, antennae and two small clawed legs at the front, two pairs of pale yellow-green veined wings on its flanks, glowing green pustules and slime, and below it a basket of small amber brood sacs hanging on brown tendons, with curling tendrils',
    paint_style='glossy translucent amber and yellow-green sacs with honeycomb cells and bright highlights, dark purple-brown web strands, iridescent purple-teal scutes with orange rims, pale yellow-green wings with brown veins, glowing green slime drips and pustules, brown tendons, olive tendrils.',
    build=build,
    materials=MATS,
    limb_bones=('wingF', 'wingH', 'tdr', 'ant', 'mand', 'fleg'),
    legs=[],
    frame=((0.05, 0, 1.78), 2.75),
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=FX,
)
run(UNIT, __file__)
