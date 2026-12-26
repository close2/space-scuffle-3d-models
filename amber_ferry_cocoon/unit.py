"""Amber Ferry Balloon Cocoon (sylvan_swarm, slug amber_ferry_cocoon): the morph stage of the Amber Ferry Balloon.
Run: ../kit/unit.sh amber_ferry_cocoon nopaint stills quick

A floating beetle-headed creature carrying a big sagging amber husk laced with green veins: plated thorax and head in
front, a plated husk tip behind, two pairs of pale wings, brood sacs dripping below. The husk is two half shells
(doubled along the top seam, where light shows through) over the new balloon inside.
Clips: `Walk` (a slow drift), `Idle` (pulsing, bulges stirring under the skin, the seam breathing light) and `Hatch`
(it swells, the husk splits along the seam and the halves and the tip fall away). No weapon, no `Attack`."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
from math import acos, atan2, exp

d = radians
I4 = Matrix.Identity(4)
MATS = [
    dict(name='Chitin', tex='carapace', normal=1.6, rough=0.36, coat=0.6, tile=0.55),
    dict(name='Eye', emit=0.9, rough=0.2),
    dict(name='Glow', emit=0.7, rough=0.3),
    dict(name='Wing', rough=0.35, coat=0.5),
    dict(name='Sac', rough=0.30, coat=0.7),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Plate', rough=0.34, coat=0.6),
]
CHITIN, EYE, GLOW, WING, SAC, HORN, PLATE = range(7)

AMB = L(1.0, 0.68, 0.16); AMB_L = L(1.0, 0.88, 0.46); AMB_D = L(0.92, 0.46, 0.08); UNDER = L(0.90, 0.50, 0.12)
VEIN_G = L(0.56, 0.78, 0.24); VEIN_D = L(0.36, 0.50, 0.14)
INNER = L(0.78, 0.60, 0.28); INNER_D = L(0.52, 0.33, 0.12)
CORE = L(0.80, 0.46, 0.11); CORE_L = L(0.93, 0.66, 0.24); CORE_D = L(0.52, 0.25, 0.07)
WEB = L(0.40, 0.28, 0.26); HUSK = L(0.40, 0.32, 0.20); HUSK_L = L(0.60, 0.50, 0.28)
PUR = L(0.30, 0.34, 0.46); PTEAL = L(0.24, 0.56, 0.50); PDARK = L(0.22, 0.24, 0.27)
RIM = L(0.92, 0.56, 0.18); RIM_L = L(1.0, 0.76, 0.38)
HB = L(0.26, 0.42, 0.40); HB_L = L(0.46, 0.68, 0.58); CLAW = L(0.36, 0.58, 0.50)
MAND = L(0.86, 0.58, 0.24); MAND_D = L(0.55, 0.32, 0.14)
WY = L(0.82, 0.90, 0.58); WY_T = L(0.78, 0.84, 0.50); VEIN = L(0.50, 0.38, 0.18)
TENDON = L(0.50, 0.34, 0.20); TENDON_L = L(0.72, 0.54, 0.32)
THX = L(0.50, 0.32, 0.24)

# ------------------------------------------------------------------ the husk surface
C = V((-0.12, 0, 2.02))
RX, RY, RZ = 1.30, 0.98, 0.86
# Lobes: (azimuth from +X toward +Y, elevation, angular radius). Left half; mirrored unless on the midline.
CELLS_L = ((95, 20, 0.60), (40, 22, 0.52), (150, 20, 0.50), (70, 62, 0.50), (128, 60, 0.48), (0, 62, 0.36),
           (180, 58, 0.40), (0, 10, 0.40), (180, 8, 0.36), (115, -38, 0.56), (55, -40, 0.52), (160, -42, 0.42),
           (0, -50, 0.40), (90, -80, 0.40), (0, 89, 0.34))
CELLS = []
for az, el, r in CELLS_L:
    for sg in ((1,) if az in (0, 180) else (1, -1)):
        a, e_ = d(az * sg), d(el)
        CELLS.append((V((cos(e_) * cos(a), cos(e_) * sin(a), sin(e_))), r))

def cell(u):
    """For the unit direction u: (distance to the nearest lobe centre / its radius, distance to the vein in radians,
    index of the lobe)."""
    best, second = (9.0, 0.3, 0), 9.0
    for i, (c, r) in enumerate(CELLS):
        dn = acos(max(-1.0, min(1.0, u.dot(c)))) / r
        if dn < best[0]:
            second, best = best[0], (dn, r, i)
        elif dn < second:
            second = dn
    return best[0], (second - best[0]) * best[1] * 0.5, best[2]

def udir(phi, th):
    return V((-cos(phi), -sin(phi) * cos(th), sin(phi) * sin(th)))

def groove(phi, th):
    """Radius factor: every lobe bulges between the veins."""
    dn, edge, _ = cell(udir(phi, th))
    return 0.93 - 0.10 * (1 - ss(0.0, 0.19, edge)) + 0.08 * sqrt(max(0.0, 1 - min(dn, 1.0) ** 2))

def surf(phi, th, lift=0.0, k=1.0):
    """Point and normal of the husk. phi: angle from the rear pole (0) to the front pole (pi); th: angle around X
    (0 = right side, 90 degrees = top, 180 = left). k scales the whole surface about its centre."""
    f = groove(phi, th) * k
    p = C + V((-RX * cos(phi) * k, -RY * sin(phi) * cos(th) * f, RZ * sin(phi) * sin(th) * f))
    n = V((-cos(phi) / RX, -sin(phi) * cos(th) / RY, sin(phi) * sin(th) / RZ)).normalized()
    return p + n * lift, n

def on(az, el, lift=0.0):
    """Point and normal of the husk in the direction az (degrees from +X toward +Y), el (degrees up)."""
    a, e_ = d(az), d(el)
    v = V((cos(e_) * cos(a), cos(e_) * sin(a), sin(e_)))
    return surf(acos(max(-1, min(1, -v.x))), atan2(v.z, -v.y), lift)

def on_dir(v, lift=0.0):
    return surf(acos(max(-1, min(1, -v.x))), atan2(v.z, -v.y), lift)

def trace_web():
    """The veins: for every two neighbouring lobes the line between them, as lists of unit directions."""
    def dn(p, i):
        return acos(max(-1.0, min(1.0, p.dot(CELLS[i][0])))) / CELLS[i][1]
    edges = []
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
                    if q is not None:      # a third lobe takes over between p and q: find where
                        a, bq = p, q
                        for _ in range(8):
                            mid = proj(((a + bq) / 2).normalized())
                            a, bq = (mid, bq) if valid(mid) else (a, mid)
                        pts.append(a)
                    break
                halves.append(pts)
            edges.append(halves[1][::-1] + [m] + halves[0])
    return edges

WEB_EDGES = trace_web()
PS0, PS1 = d(21), d(124)      # the husk covers this range of phi; the tip plate behind it, the thorax before it
NA_, NT_ = 40, 18
STIR = {1: on(62, 34), -1: on(128, 8)}      # where something pushes against the skin (left half, right half)

def seam(phi):
    """How far (radians of th) each half stays back from the top line: a ragged gap that shows the light inside."""
    return d(1.2) + d(2.6) * abs(sin(phi * 9.0)) ** 1.5

def husk_col(phi, th, co):
    u = udir(phi, th)
    dn, edge, idx = cell(u)
    c = mix(AMB_D, AMB, ss(0.0, 0.25, edge))
    c = mix(c, AMB_L, 0.65 * ss(0.85, 0.1, dn) * ss(-0.6, 0.5, u.z))
    # fine side veins inside the lobes
    fine = abs(sin(11 * co.x + 2.2 * sin(7 * co.z + 3 * co.y))) * abs(sin(10 * co.z + 2.0 * sin(8 * co.x)))
    c = mix(c, mix(AMB_D, VEIN_G, 0.35), 0.5 * ss(0.10, 0.02, fine) * ss(0.03, 0.12, edge))
    c = mix(c, UNDER, 0.6 * ss(-0.4, -0.95, u.z))
    c = mix(mix(VEIN_D, AMB_D, 0.4), c, ss(0.0, 0.10, edge))
    # the husk dries toward its rear and front rims
    c = mix(c, HUSK_L, 0.55 * ss(d(30), PS0, phi) + 0.4 * ss(d(116), PS1, phi))
    return c

def build_husk(b):
    """Two half shells with an inner skin. Their vertices are doubled along the top seam and the belly line."""
    for s in (1, -1):
        b.side = s
        sh, st = ('shellL', 'stirL') if s > 0 else ('shellR', 'stirR')
        sp = STIR[s][0]

        def wf(t, co, sh=sh, st=st, sp=sp):
            w = 0.8 * exp(-((co - sp).length / 0.42) ** 2)
            return [(sh, 1 - w), (st, w)]
        for lift, inner, NA, NT in ((0.0, False, NA_, NT_), (-0.04, True, 18, 8)):
            b.charts.append([pi * RZ, (PS1 - PS0) * RX, []])
            grid = {}
            for i in range(NA + 1):
                phi = PS0 + (PS1 - PS0) * i / NA
                th0, th1 = d(90) + seam(phi), d(270) - d(1.0)
                for j in range(NT + 1):
                    th = th0 + (th1 - th0) * j / NT
                    p, n = surf(phi, th, lift)
                    if inner:
                        col = mix(INNER, INNER_D, ss(0.3, -0.8, sin(th)))
                        col = mix(col, VEIN_G, 0.5 * (1 - ss(0.0, 0.05, cell(udir(phi, th))[1])))
                    else:
                        col = husk_col(phi, th, p)
                    grid[i, j] = b.vert(p, col, wf, i / NA)
            for i in range(NA):
                for j in range(NT):
                    q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                    b.face([grid[a] for a in q], [(a[0] / NA * 5, a[1] / NT * 3) for a in q], SAC,
                           [(a[1] / NT * pi * RZ, a[0] / NA * (PS1 - PS0) * RX) for a in q])
        # brown creepers over the flank
        for path in (((70, -20), (95, -6), (120, 4), (140, 22)), ((75, -24), (100, -30), (128, -22), (150, -4)),
                     ((95, -6), (100, 14), (88, 32)), ((128, -22), (140, -36), (152, -34))):
            ae = cr([V((a_, e_, 0)) for a_, e_ in path], 9)
            pts = [on(q.x, q.y, 0.025)[0] for q in ae]
            b.tube(pts, [0.046 - 0.004 * i for i in range(9)], sh, lambda t, th, co: mix(TENDON, mix(TENDON_L, VEIN_G, 0.4), ss(-0.3, 0.9, sin(th))),
                   n=5, up=on(*path[1])[1], mat=HORN, capk=1.0)
    b.side = 1
    # the veins: a raised green strand in every groove between two lobes, on the half it lies on
    for e in WEB_EDGES:
        for s in (1, -1):
            run = []
            for v in e[::2] + ([e[-1]] if len(e) % 2 == 0 else []):
                phi = acos(max(-1, min(1, -v.x)))
                ok = v.y * s > 0.05 and PS0 + d(2) < phi < PS1 - d(2)
                if ok:
                    run.append(v)
                if (not ok or v is e[-1]) and run:
                    if len(run) > 1:
                        sh, st = ('shellL', 'stirL') if s > 0 else ('shellR', 'stirR')
                        sp = V((STIR[s][0].x, STIR[s][0].y * s, STIR[s][0].z))
                        wf = lambda t, co, sh=sh, st=st, sp=sp: [(sh, 1 - 0.8 * exp(-((co - sp).length / 0.42) ** 2)), (st, 0.8 * exp(-((co - sp).length / 0.42) ** 2))]
                        pts = [on_dir(q, 0.012)[0] for q in run]
                        b.tube(pts, [0.034] * len(pts), wf, lambda t, th, co: mix(VEIN_D, VEIN_G, ss(-0.4, 0.8, sin(th))), n=4,
                               mat=SAC, up=on_dir(run[len(run) // 2])[1], capk=0.3)
                    run = []

def build_core(b):
    """What stays after the hatch: the new balloon (amber sacs in a dark web) and, in front, the thorax."""
    P0, P1 = d(3), d(177)
    m = 72      # dense enough for the vertex-coloured web, which no paint view reaches
    phis = [P0 + (P1 - P0) * i / (m - 1) for i in range(m)]
    kf = lambda phi: 0.87 + 0.13 * ss(d(108), d(128), phi)       # full size under the thorax plates

    def col(t, th, co):
        phi = P0 + (P1 - P0) * t
        u = udir(phi, th)
        dn, edge, idx = cell(u)
        # no paint view sees the new balloon: its colours follow the painted husk (deep amber, dark green web)
        c = mix(CORE_D, CORE, ss(0.0, 0.25, edge))
        c = mix(c, CORE_L, 0.45 * ss(0.8, 0.1, dn) * ss(-0.5, 0.5, u.z))
        fine = abs(sin(11 * co.x + 2.2 * sin(7 * co.z + 3 * co.y))) * abs(sin(10 * co.z + 2.0 * sin(8 * co.x)))
        c = mix(c, mix(CORE_D, VEIN_D, 0.5), 0.6 * ss(0.10, 0.02, fine) * ss(0.03, 0.12, edge))
        c = mix(c, CORE_D, 0.6 * ss(-0.5, -0.95, u.z))
        c = mix(mix(VEIN_D, WEB, 0.35), c, ss(0.015, 0.075, edge))
        thx = mix(THX, mix(HB, PUR, 0.4), ss(-0.6, 0.6, u.z))
        thx = mix(thx, WEB, 0.5 * sin(phi * 30) ** 2)
        return mix(c, thx, ss(d(112), d(124), phi))
    b.tube([C + V((-RX * cos(p) * kf(p), 0, 0)) for p in phis], [(RY * sin(p) * kf(p), RZ * sin(p) * kf(p)) for p in phis],
           'body', col, n=44, up=Z, mat=SAC, capk=0.5, mod=lambda t, th: groove(P0 + (P1 - P0) * t, th))
    # the light inside, under the seam
    ph = [PS0 + d(4) + (PS1 - PS0 - d(8)) * i / 15 for i in range(16)]
    b.tube([surf(p, d(90), -0.05)[0] for p in ph], [(0.10, 0.035)] * 16, 'glow', L(0.80, 1.0, 0.35), n=8, up=Z,
           mat=GLOW, capk=1.0, mod=lambda t, th: 0.75 + 0.35 * sin(t * pi * 9) ** 2)

# ------------------------------------------------------------------ scutes
def scute(b, phi, th, dphi, w, lift, bn, spike=0.05):
    """One plate lying on the body, centred at (phi, th) degrees: an orange-rimmed plate with a pointed rear end
    and a dark teal field on it."""
    nm = surf(d(phi), d(th))[1]
    bend = -0.27 * w / 0.45
    us = (-0.5, -0.36, -0.2, 0.0, 0.2, 0.36, 0.5)
    tip = lambda u: spike * ss(-0.15, -0.5, u)        # the pointed rear end stands up
    pts = [surf(d(phi + dphi * u), d(th), lift + tip(u) + 0.03 * (0.5 - u))[0] for u in us]
    b.tube(pts, [(w * f, 0.014 + 0.018 * f) for f in (0.08, 0.60, 1.0, 1.0, 0.97, 0.80, 0.56)], bn,
           lambda t, th_, co: mix(PDARK, mix(RIM, RIM_L, ss(0.5, 1.0, abs(cos(th_)))), ss(-0.4, 0.1, sin(th_))),
           up=nm, n=10, e=4.0, bend=bend, capk=0.4, mat=PLATE)

    def col(t, th_, co):
        return mix(mix(PUR, PTEAL, ss(0.1, 0.9, t)), PDARK, 0.45 * ss(0.5, 1.0, abs(sin(5 * th_ + 2.5 * t))))
    us = (-0.34, -0.2, 0.0, 0.2, 0.40)
    pts = [surf(d(phi + dphi * u), d(th), lift + tip(u) + 0.02 + 0.03 * (0.5 - u))[0] for u in us]
    b.tube(pts, [(w * f * 0.80, 0.012 + 0.014 * f) for f in (0.15, 0.8, 1.0, 0.9, 0.58)], bn, col,
           up=nm, n=10, e=4.0, bend=bend * 0.92, capk=0.4, mat=PLATE)

def build_plates(b):
    b.side = 1
    for phi, w in ((127, 0.36), (149, 0.33), (167, 0.22)):      # thorax
        scute(b, phi, 90, 30, w, 0.07, 'body', 0.10)
    scute(b, 14, 90, 26, 0.24, 0.08, 'tail', 0.09)               # husk tip
    scute(b, 33, 90, 26, 0.33, 0.07, 'tail', 0.11)
    for s in (1, -1):
        b.side = s
        for phi, th, w in ((137, 132, 0.30), (158, 130, 0.24), (128, 172, 0.27), (149, 170, 0.24)):
            scute(b, phi, th, 28, w, 0.05, 'body', 0.09)
        scute(b, 25, 136, 28, 0.27, 0.05, 'tail', 0.10)
        # leaves tucked under the plates
        for bn, (az, el), dr, ln in (('tail', (162, 12), (-0.8, 0.5, 0.25), 0.50), ('tail', (166, -22), (-0.9, 0.35, -0.2), 0.42),
                                     ('body', (34, 30), (0.3, 0.7, 0.6), 0.26)):
            p, n = on(az, el, 0.0)
            b.leaf(p, p + V(dr).normalized() * ln, ln * 0.30, bn, n, teeth=2)
    b.side = 1
    # the dry tip of the husk
    P0, P1 = d(4), PS0 + d(3)
    phis = [P0 + (P1 - P0) * i / 7 for i in range(8)]
    b.tube([C + V((-RX * cos(p) * 1.01, 0, 0)) for p in phis], [(RY * sin(p) * 0.97, RZ * sin(p) * 0.97) for p in phis], 'tail',
           lambda t, th, co: mix(mix(HUSK, PTEAL, 0.35), HUSK_L, ss(-0.2, 0.9, sin(th)) * (0.5 + 0.5 * sin(th * 7) ** 2)),
           n=18, up=Z, mat=PLATE, caps=(True, False), capk=0.6)

# ------------------------------------------------------------------ head (after the Amber Ferry Balloon's)
PH = on(0, -24)[0]
HD = V((0.90, 0, -0.44)).normalized()     # the way the head points
HF = V((0.44, 0, 0.90)).normalized()      # its upper side
HS = 1.35

def hp(a, f=0.0, y=0.0):
    """A point of the head: a along its axis, f toward its upper side, y to the left (model units before HS)."""
    return PH + (HD * a + HF * f + V((0, y, 0))) * HS

def build_head(b):
    b.side = 1
    bone('head', hp(-0.1), hp(0.3), 'body')

    def hcol(t, th, co):
        c = mix(HB, HB_L, ss(0.2, 1.0, sin(th)) * 0.7)
        c = mix(c, PUR, 0.3 * ss(0.3, 0.9, sin(th)) * (0.5 + 0.5 * sin(t * pi * 5) ** 2))
        return mix(c, mix(HB, WEB, 0.5), ss(0.8, 1.0, t))
    b.tube([hp(-0.16), hp(0.08), hp(0.27), hp(0.42)],
           [V(r) * HS for r in ((0.18, 0.11), (0.26, 0.155), (0.21, 0.13), (0.10, 0.07))], 'head', hcol, up=HF, k=10, n=16, e=2.6, mat=PLATE)
    b.tube([hp(-0.08, 0.12), hp(0.10, 0.15), hp(0.26, 0.10)],
           [V(r) * HS for r in ((0.12, 0.03), (0.22, 0.05), (0.07, 0.03))], 'head',
           lambda t, th, co: mix(mix(PUR, PTEAL, t), RIM, ss(0.6, 0.9, abs(cos(th)))), up=HF, k=7, n=12, e=3.0,
           bend=-0.25, capk=1.4, mat=PLATE)
    for s in (1, -1):
        b.side = s
        up_e = HF + V((0, 0.7, 0))
        b.blob(hp(0.27, 0.035, 0.150), (HD * 0.10 + V((0, -0.045, 0))) * HS, 0.066 * HS, 0.054 * HS, 'head', mix(HB, WEB, 0.6),
               up=up_e, n=8, k=6)
        b.blob(hp(0.275, 0.062, 0.168), (HD * 0.085 + V((0, -0.04, 0))) * HS, 0.052 * HS, 0.046 * HS, 'head', LIME,
               up=up_e, n=8, k=6, mat=EYE)
        mp = [hp(0.36, -0.035, 0.085), hp(0.50, -0.06, 0.16), hp(0.63, -0.10, 0.135), hp(0.70, -0.13, 0.05)]
        b.tube(mp, [V(r) * HS for r in ((0.042, 0.03), (0.046, 0.03), (0.03, 0.022), (0.005, 0.005))], 'head',
               lambda t, th, co: mix(MAND, MAND_D, ss(0.45, 1.0, t)), up=HF, k=9, n=8, e=2.4, capk=2.0, mat=HORN)
        b.spine(hp(0.40, -0.045, 0.045), hp(0.45, -0.145, 0.045), 0.026 * HS, 'head', c0=MAND, c1=TAN)
        # beaded antenna
        A = [hp(0.20, 0.115, 0.10)]
        A += [A[0] + V((0.20, 0.15, 0.13)), A[0] + V((0.46, 0.29, 0.07))]
        beads = 6
        b.tube(A, [0.032, 0.026, 0.012], 'head',
               lambda t, th, co: mix(mix(MAND_D, ORANGE, 0.4 + 0.5 * t), RIM_L, 0.5 * sin(t * pi * beads) ** 2), n=6,
               up=(0, 0, 1), k=beads * 3 + 1, mod=lambda t, th: 0.7 + 0.55 * sin(t * pi * beads) ** 2, mat=HORN, S=0.2)
        # two small clawed legs hanging under the thorax
        for (az, el), sc_ in (((22, -52), 1.0), ((46, -60), 0.85)):
            f0 = on(az, el, -0.02)[0]
            f1 = f0 + V((0.10, 0.10, -0.20)) * sc_; f2 = f1 + V((0.12, -0.03, -0.17)) * sc_; f3 = f2 + V((-0.02, -0.06, -0.17)) * sc_
            b.tube([f0, f1, f2], [0.05, 0.038, 0.03], 'body', lambda t, th, co: mix(HB, HB_L, t), n=6, k=6, mat=HORN)
            b.tube([f2, f2.lerp(f3, 0.5) + V((0.04, 0, 0)), f3], [(0.036, 0.026), (0.034, 0.02), (0.004, 0.004)], 'body',
                   lambda t, th, co: mix(HB_L, MAND, ss(0.0, 0.7, t)), n=6, k=6, capk=2.0, mat=HORN)
    b.side = 1

# ------------------------------------------------------------------ wings
W0 = on(74, -26, 0.03)[0]
DF, LF = V((-0.50, 0.84, 0.20)).normalized(), 1.75     # fore wing: direction and length
DH, LH = V((-0.58, 0.72, -0.38)).normalized(), 1.60    # hind wing

def wing(b, B, D, ln, a, bn, chord):
    """A flat veined wing from B along D, pale yellow-green."""
    nrm = chord.cross(D).normalized()
    side = D.cross(nrm)
    keys = [(0, 0.035), (0.22, 0.60 * a), (0.60, a), (0.86, 0.80 * a), (1, 0.22 * a)]
    half = lambda t: keyed([(k, (v, v)) for k, v in keys], t)[0]

    def col(t, th, co):
        c = mix(WY, WY_T, ss(0.3, 0.95, t))
        c = mix(c, L(0.94, 0.98, 0.70), 0.4 * sin(t * pi * 6) ** 2 * ss(0.9, 0.3, abs(cos(th))))
        c = mix(c, mix(c, VEIN, 0.6), ss(0.72, 1.0, abs(cos(th))))
        return mix(VEIN, c, ss(0.0, 0.12, t))
    ts = [i / 15 for i in range(16)]
    b.tube([B + D * ln * t for t in ts], [(half(t), 0.007) for t in ts], bn, col, n=10, up=nrm, e=2.0, capk=3.0, mat=WING)
    pt = lambda t, u: B + D * ln * t + side * half(t) * u
    for path, r in (([(0.0, 0.0), (0.3, 0.88), (0.62, 0.92), (0.97, 0.3)], 0.026),
                    ([(0.03, 0.0), (0.45, 0.25), (0.92, 0.45)], 0.014), ([(0.03, 0.0), (0.4, -0.4), (0.8, -0.8)], 0.014),
                    ([(0.5, 0.86), (0.56, 0.2), (0.6, -0.9)], 0.011)):
        b.tube([pt(t, u) for t, u in path], [r, r * 0.8, r * 0.5] if len(path) == 3 else [r, r, r * 0.8, r * 0.4], bn,
               VEIN, n=4, k=7, up=nrm, mat=WING)

def build_wings(b, s):
    b.side = s
    bn = 'wingL' if s > 0 else 'wingR'
    out = V((-0.3, 0.92, -0.05)).normalized()
    B = W0 + out * 0.20
    bone(bn, B, B + DF * LF * 0.5, 'body', s)
    b.tube([W0 - out * 0.06, W0 + out * 0.10, B + out * 0.03], [0.095, 0.07, 0.055], 'body',
           lambda t, th, co: mix(WEB, TENDON_L, 0.3 + 0.6 * t), n=8, k=6, mat=HORN)
    wing(b, B + DF * 0.02 + Z * 0.02, DF, LF, 0.30, bn, V((1, 0, -0.15)))
    wing(b, B + DH * 0.02 - Z * 0.02, DH, LH, 0.31, bn, V((1, 0, 0.35)))

# ------------------------------------------------------------------ brood sacs growing below
PK = V((C.x + 0.05, 0, C.z - RZ * 0.80))
PODS = ((V((-0.36, 0.20, 0.0)), 0.20, 0.30), (V((0.10, -0.06, -0.06)), 0.24, 0.36), (V((0.50, 0.16, 0.02)), 0.18, 0.27),
        (V((-0.16, -0.30, 0.04)), 0.16, 0.25))

def build_pods(b):
    b.side = 1
    bone('pods', PK, PK - Z * 0.5, 'body')
    for i, (o, r, h) in enumerate(PODS):
        top = PK + o
        c = top - Z * (0.10 + h)

        def col(t, th, co, i=i):
            cc = mix(L(0.40, 0.40, 0.14), L(0.62, 0.42, 0.13), ss(0.0, 0.5, t))
            cc = mix(cc, L(0.78, 0.54, 0.16), 0.5 * ss(0.4, 0.7, t) * ss(0.2, 0.9, sin(th + i)))
            web = min(abs(sin(th * 3 + t * 5 + i)), abs(sin(th * 3 - t * 5)))
            cc = mix(mix(TENDON, cc, 0.35), cc, ss(0.06, 0.2, web))
            return mix(cc, TENDON, 0.9 * ss(0.86, 0.97, t))
        b.blob(c, (0, 0, h), r, r, 'pods', col, n=10, k=9, mat=SAC)
        b.tube([top + Z * 0.14, top - Z * 0.06, c + Z * h * 0.7], [0.06, 0.035, 0.07], 'pods',
               lambda t, th, co: mix(TENDON, TENDON_L, 0.5 + 0.5 * sin(t * 17)), n=6, k=6, mat=HORN)
        for j in range(3):          # glowing grubs showing through, and slime dripping
            a = d(120 * j + 50 * i - 60)
            q = c + V((cos(a) * r * 0.86, sin(a) * r * 0.86, -h * (0.15 + 0.2 * (j % 2))))
            b.blob(q, (0, 0, 0.075), 0.06, 0.06, 'pods', L(0.28, 0.58, 0.12), n=6, k=5, mat=GLOW)
        q = c - Z * h * 0.92
        ln = 0.16 + 0.05 * (i % 2)
        b.tube([q, q - Z * ln * 0.6, q - Z * ln], [0.035, 0.014, 0.03], 'pods', L(0.42, 0.78, 0.14), n=6, k=6, mat=GLOW, capk=1.0)

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + V((0, 0, 0.5)), 'root')
    bone('glow', C, C + V((0, 0, 0.5)), 'body')
    bone('tail', C + V((-RX * 0.86, 0, 0)), C + V((-RX * 1.1, 0, 0)), 'body')
    hinge = C - Z * RZ
    for s, sh, st in ((1, 'shellL', 'stirL'), (-1, 'shellR', 'stirR')):
        bone(sh, hinge, hinge + V((0, 0.4, 0)), 'body', s)
        p, n = STIR[s]
        bone(st, p, p + n * 0.3, sh, s)
    build_core(b)
    build_husk(b)
    build_plates(b)
    build_head(b)
    for s in (1, -1):
        build_wings(b, s)
    build_pods(b)

# ------------------------------------------------------------------ clips
ALL = ('root', 'body', 'glow', 'tail', 'shellL', 'shellR', 'stirL', 'stirR', 'head', 'wingL', 'wingR', 'pods')
SN = {s: V((STIR[s][1].x, STIR[s][1].y * s, STIR[s][1].z)) for s in (1, -1)}    # outward at each stirring spot

def full(fk, scales):
    """Every clip keys rotation, location and scale of every bone, so no clip inherits another's pose."""
    for n in ALL:
        v = fk.get(n, (I4,))
        fk[n] = (v[0], v[1] if len(v) > 1 else (0, 0, 0))
        scales.setdefault(n, 1.0)
    return fk, planted, scales

def bump(x):
    """A push from inside: mostly at rest, one quick heave per turn of x."""
    return max(0.0, sin(x)) ** 3

def stir(fk, s, amt, twist):
    n = 'stirL' if s > 0 else 'stirR'
    fk[n] = (Matrix.Rotation(twist, 4, SN[s]), SN[s] * amt)

IDLE_FRAMES, WALK_FRAMES, HATCH_FRAMES, TRAVEL = 48, 32, 26, 0.8

def idle(f):
    """Hovering in place: the body breathes (squatter and wider, then back), the seam opens a little and the light
    under it swells, something heaves under the left flank once and under the right flank twice a loop, the wings
    stroke slowly, the brood sacs sway."""
    w = 2 * pi * (f % IDLE_FRAMES) / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)                  # breath, 0..1
    fk = {
        'body': (Ry(d(1.0) * sin(w + 0.5)) @ Rx(d(1.2) * sin(w)), (0, 0, 0.035 * sin(w - 0.6))),
        'head': (Ry(d(4) * sin(w + 1.0)) @ Rz(d(3) * sin(w - 0.8)),),
        'pods': (Ry(d(4) * sin(w - 1.2)) @ Rx(d(3.5) * sin(2 * w + 0.4)),),
        'tail': (Ry(d(-2.5) * br),),
        'shellL': (Rx(d(-2.6) * br),), 'shellR': (Rx(d(2.6) * br),),
        'glow': (I4, (0, 0, 0.035 * br)),
        'wingL': (Rx(d(9) * sin(2 * w)),), 'wingR': (Rx(-d(9) * sin(2 * w + 0.5)),),
    }
    stir(fk, 1, 0.19 * bump(w - 0.9) + 0.07 * bump(2 * w + 2.4), d(16) * sin(w - 0.9))
    stir(fk, -1, 0.16 * bump(2 * w + 0.7), d(14) * sin(2 * w + 0.7))
    return full(fk, {'body': 1 - 0.045 * br, 'glow': 1 + 0.10 * br,
                     'pods': 1 + 0.05 * sin(2 * w + 1.0)})

def walk(f):
    """A slow drift: the body leans into the motion and bobs once, the wings beat four times, the brood sacs
    trail behind and swing, the husk still heaves."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    br = 0.5 - 0.5 * cos(w)
    fk = {
        'body': (Ry(d(3.5) + d(1.3) * sin(w + 0.6)) @ Rx(d(1.5) * sin(w)), (0, 0, 0.06 * sin(w) + 0.012 * sin(4 * w + 0.5))),
        'head': (Ry(d(3) * sin(w + 1.2)),),
        'pods': (Ry(d(8) + d(5) * sin(w - 1.3)) @ Rx(d(3) * sin(w - 0.4)),),
        'tail': (Ry(d(-2) * br),),
        'shellL': (Rx(d(-1.6) * br),), 'shellR': (Rx(d(1.6) * br),),
        'glow': (I4, (0, 0, 0.02 * br)),
        'wingL': (Rx(d(21) * sin(4 * w)),), 'wingR': (Rx(-d(21) * sin(4 * w)),),
    }
    stir(fk, 1, 0.09 * bump(w + 1.0), d(10) * sin(w + 1.0))
    stir(fk, -1, 0.08 * bump(w - 1.6), d(10) * sin(w - 1.6))
    return full(fk, {'body': 1 - 0.03 * br, 'glow': 1 + 0.06 * br, 'pods': 1 + 0.04 * sin(w - 1.0)})

BURST = 10

def hatch(f):
    """Frames 0-10 the cocoon swells in two heaves and shakes, the seam gapes and the light pushes out; at 10 the
    husk splits: the two halves swing open on the belly line and drop to the ground beside it, the tip is thrown
    off to the rear and tumbles down, the freed balloon rises, spreads its wings and settles."""
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')], f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 4, 0, 'o')], f)
    u = max(0.0, f - BURST)
    rise = curve([(BURST, 0, 's'), (BURST + 4, 0.16, 'o'), (BURST + 10, 0.05, 's'), (HATCH_FRAMES, 0.07, 's')], f)
    fk = {
        'body': (Ry(d(2.5) * shake * sin(f * 2.6)) @ Rx(d(2.0) * shake * sin(f * 3.4 + 1)), (0, 0, 0.03 * pre + rise)),
        'head': (Ry(d(curve([(0, 0, 's'), (BURST, 12, 's'), (BURST + 4, -16, 'o'), (BURST + 10, 2, 's'), (HATCH_FRAMES, -3, 's')], f))),),
        'pods': (Ry(d(curve([(0, 0, 's'), (BURST, -4, 's'), (BURST + 4, 12, 'o'), (BURST + 9, -6, 's'), (BURST + 13, 3, 's'), (HATCH_FRAMES, 0, 's')], f))),),
        'glow': (I4, (0, 0, 0.035 * pre - curve([(BURST, 0, 's'), (BURST + 3, 0.30, 's')], f))),
    }
    # the halves: gaping before the split; then a quarter turn outward and down to the ground, a short rock, rest
    for s, n, lag in ((1, 'shellL', 0.0), (-1, 'shellR', 1.0)):
        t0 = BURST + lag
        ang = 7 * swell if f <= t0 else curve([(t0, 7, 's'), (t0 + 7, 96, 'i'), (t0 + 9, 86, 'o'), (t0 + 12, 91, 's')], f)
        out = curve([(t0, 0, 's'), (t0 + 3, 0.34, 'o'), (t0 + 8, 0.85, 's')], f)
        drop = curve([(t0, 0, 's'), (t0 + 2, 0.05, 'o'), (t0 + 7, -0.24, 'i'), (t0 + 9, -0.19, 'o'), (t0 + 11, -0.24, 's')], f)
        back = curve([(t0, 0, 's'), (t0 + 8, 1, 'o')], f)
        fk[n] = (Rz(s * d(9) * back) @ Rx(-s * d(ang)), (-0.12 * back, s * out, drop - rise))
    # the tip flies off to the rear in an arc and lands on the ground
    uu = min(u / 10.0, 1.0)
    bounce = 0.08 * sin(pi * (u - 10) / 3.5) if 10 < u < 13.5 else 0.0
    fk['tail'] = (Ry(d(-4 * pre * (1 + sin(f * 2.2)) - 200 * uu ** 0.9)),
                  (-1.25 * uu, 0.15 * uu, 4 * 0.5 * uu * (1 - uu) - 1.62 * uu * uu + bounce - rise * uu))
    stir(fk, 1, pre * (0.10 + 0.10 * abs(sin(f * 1.1))), d(20) * pre * sin(f * 1.3))
    stir(fk, -1, pre * (0.08 + 0.12 * abs(sin(f * 1.1 + 1.4))), d(20) * pre * sin(f * 1.3 + 2))
    wk = curve([(0, 0, 's'), (BURST, -14, 's'), (BURST + 3, 34, 'o'), (BURST + 6, -22, 's'), (BURST + 9, 16, 's'),
                (BURST + 12, -8, 's'), (HATCH_FRAMES, 0, 's')], f) + 3 * shake * sin(f * 4.1)
    fk['wingL'] = (Rx(d(wk)),); fk['wingR'] = (Rx(-d(wk)),)
    core = curve([(BURST, 0, 's'), (BURST + 4, 0.09, 'o'), (BURST + 9, -0.02, 's'), (HATCH_FRAMES, 0, 's')], f)
    return full(fk, {'body': 1 - 0.11 * pre - core,
                     'glow': 1 + 0.14 * pre})

# ------------------------------------------------------------------ effect: light bursts from the seam as it splits
F0 = BURST + 1     # scene frame of the split
TOP = C + Z * (RZ - 0.05)

def ray(i):
    """One ray of the flash along the seam, fanning up and outward."""
    x = -0.9 + 1.5 * (i // 2) / 4
    sg = 1 if i % 2 else -1
    def seg(f):
        k = (f - (F0 - 0.5)) / 3.0
        base = TOP + V((x, 0, -0.08 * abs(x)))
        return base, base + V((0.25 * x, sg * (0.35 + 0.6 * k), 0.45 + 0.35 * k)) * (0.35 + 0.65 * k)
    return dict(seg=seg, window=(F0 - 0.5, F0 + 2.5), reach=0.85, sparks=0.10, fade=3.0)

def mote(i):
    """A mote of light drifting up out of the open husk."""
    a = d(i * 47 + 15)
    f0 = F0 + 1 + (i % 4) * 1.2
    def seg(f):
        k = max(0.0, min(1.0, (f - f0) / 6.0))
        p = C + V((cos(a) * (0.5 + 0.5 * k) * 1.0, sin(a) * (0.3 + 0.5 * k), 0.5 + 1.0 * k ** 0.7))
        return p - V((0.05, 0, 0)), p + V((0.05, 0, 0))
    return dict(seg=seg, window=(f0, f0 + 6.0), reach=1.0, sparks=0.06, fade=3.5, color=(0.55, 1.0, 0.15))

FX = dict(clip='Hatch', color=(0.30, 1.0, 0.14), trails=[ray(i) for i in range(10)] + [mote(i) for i in range(8)])

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one would also bloom the lit amber husk."""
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
    slug='amber_ferry_cocoon',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/amber_ferry_cocoon_idle.png',
    describe='a floating cocoon creature: a large egg-shaped glossy amber-orange husk of bulging lobes laced with a net of bright green veins and brown creepers, a ragged glowing seam along its top, dark teal chitin plates with orange rims and spiked tips over its front and its rear tip, a small teal beetle head with glowing green eyes, pincers and beaded antennae, two pairs of long pale yellow-green veined wings on its flanks, small clawed legs, leaves, and below it a few hanging amber brood sacs with glowing green beads and dripping green slime',
    paint_style='glossy translucent amber-orange husk lobes with bright highlights and a net of raised bright green veins, brown woody creepers with moss, iridescent dark teal and green chitin plates with orange-brown rims, pale yellow-green transparent wings with brown veins, glowing green eyes, glowing green slime drips and beads, green leaves.',
    build=build,
    materials=MATS,
    limb_bones=('wing',),
    legs=[],
    frame=((0.10, 0, 1.72), 3.3),
    clips={'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Hatch': dict(frames=HATCH_FRAMES, pose=hatch)},
    fx=FX,
)
run(UNIT, __file__)
