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
import random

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
    # hidden in every paint view (the new balloon under the husk, the husk's inner skin): inside_texels writes their texels
    dict(name='Core', rough=0.28, coat=0.8, emit=0.12, paint=False),
    dict(name='Lining', rough=0.35, coat=0.6, emit=0.10, paint=False),
]
CHITIN, EYE, GLOW, WING, SAC, HORN, PLATE, CORM, LINM = range(9)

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
                    b.face([grid[a] for a in q], [(a[0] / NA * 5, a[1] / NT * 3) for a in q], LINM if inner else SAC,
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

# ------------------------------------------------------------------ the new balloon under the husk
CP0, CP1 = d(3), d(177)
DS0, DS1, DSN = d(26), d(112), 8       # the row of back scales on the new balloon: from, to (phi), how many
DSW = 0.50                             # its half width in th (radians)

def core_k(phi):
    return 0.87 + 0.13 * ss(d(108), d(128), phi)       # full size under the thorax plates

def core_groove(phi, th):
    """Radius factor of the new balloon: sacs that bulge between deep creases, and along the back a row of scales
    that overlap toward the rear."""
    dn, edge, _ = cell(udir(phi, th))
    g = 0.93 - 0.15 * (1 - ss(0.0, 0.16, edge)) + 0.09 * sqrt(max(0.0, 1 - min(dn, 1.0) ** 2))
    band = ss(DSW, DSW - 0.12, abs(th - pi / 2)) * ss(DS0, DS0 + d(3), phi) * ss(DS1, DS1 - d(3), phi)
    f = ((phi - DS0) / (DS1 - DS0) * DSN) % 1.0
    return g * (1 - band) + band * (0.975 + 0.045 * (1 - f) ** 0.8)

def core_pt(u, lift=0.0):
    """Point of the new balloon in the unit direction u."""
    phi, th = acos(max(-1, min(1, -u.x))), atan2(u.z, -u.y)
    k = core_k(phi)
    g = core_groove(phi, th) * k
    return C + V((-RX * cos(phi) * k, -RY * sin(phi) * cos(th) * g, RZ * sin(phi) * sin(th) * g)) + u * lift

def junctions():
    """Directions where three sacs meet, on the flanks and the back under the husk: the pustules sit there."""
    rng, out = random.Random(4), []
    for _ in range(5000):
        v = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.45, 1))).normalized()
        phi = acos(max(-1, min(1, -v.x)))
        if not (d(30) < phi < d(108)) or abs(atan2(v.z, -v.y) - pi / 2) < DSW + 0.1:
            continue
        ds = sorted(acos(max(-1.0, min(1.0, v.dot(c)))) / r for c, r in CELLS)
        if ds[2] - ds[0] < 0.035 and all(v.angle(o) > 0.42 for o in out):
            out.append(v)
    return out
PUST = junctions()

def build_core(b):
    """What stays after the hatch: the new balloon and, in front, the thorax. Under the husk no paint view sees it:
    there it has the material Core, which inside_texels paints (amber sacs in a dark web with green veins, a row of
    teal scales down the back); glowing pustules sit where three sacs meet."""
    m = 56
    phis = [CP0 + (CP1 - CP0) * i / (m - 1) for i in range(m)]

    def col(t, th, co):
        phi = CP0 + (CP1 - CP0) * t
        u = udir(phi, th)
        dn, edge, idx = cell(u)
        c = mix(CORE_D, CORE, ss(0.0, 0.25, edge))
        c = mix(c, CORE_L, 0.45 * ss(0.8, 0.1, dn) * ss(-0.5, 0.5, u.z))
        c = mix(mix(VEIN_D, WEB, 0.35), c, ss(0.015, 0.075, edge))
        thx = mix(THX, mix(HB, PUR, 0.4), ss(-0.6, 0.6, u.z))
        thx = mix(thx, WEB, 0.5 * sin(phi * 30) ** 2)
        return mix(c, thx, ss(d(112), d(124), phi))
    b.tube([C + V((-RX * cos(p) * core_k(p), 0, 0)) for p in phis], [(RY * sin(p) * core_k(p), RZ * sin(p) * core_k(p)) for p in phis],
           'body', col, n=40, up=Z, capk=0.5, mod=lambda t, th: core_groove(CP0 + (CP1 - CP0) * t, th),
           mat=lambda t, th: CORM if d(18) < CP0 + (CP1 - CP0) * t < PS1 - d(3) else SAC)
    for i, u in enumerate(PUST):
        r = 0.060 + 0.022 * (i % 3)
        b.blob(core_pt(u, -0.3 * r), u.orthogonal().normalized() * r, r, r * 0.8, 'body',
               (lambda u: lambda t, th, co: mix(L(0.26, 0.62, 0.10), L(0.82, 1.0, 0.45), ss(-0.2, 0.9, (co - core_pt(u)).normalized().dot(V((0.2, -0.3, 0.9))))))(u),
               up=u, n=7, k=5, mat=GLOW)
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

# TEXELS: what follows paints the hidden inside
import numpy as np
_CN = np.array([tuple(c) for c, r in CELLS], np.float32)
_CR = np.array([r for c, r in CELLS], np.float32)

def _sacs(U):
    """For unit directions U (n, 3): (distance to the nearest lobe centre / its radius, distance to the vein in radians,
    index of the lobe, margin to the third nearest: small where three lobes meet)."""
    D = np.arccos(np.clip(U @ _CN.T, -1, 1)) / _CR[None, :]
    o = np.argsort(D, axis=1)[:, :3]
    d0, d1, d2 = (np.take_along_axis(D, o[:, k:k + 1], 1)[:, 0] for k in range(3))
    return d0, (d1 - d0) * _CR[o[:, 0]] * 0.5, o[:, 0], d2 - d0

def _dirs(Pt, core):
    """(phi, th, unit direction) of rest-pose points on the new balloon (core) or on the husk."""
    x = (Pt[:, 0] - C.x) / RX
    if core:
        ph = np.linspace(0.0, pi, 400)
        phi = np.interp(x, np.array([-cos(p) * core_k(p) for p in ph]), ph)
    else:
        phi = np.arccos(np.clip(-x, -1, 1))
    th = np.arctan2((Pt[:, 2] - C.z) / RZ, -(Pt[:, 1] - C.y) / RY)
    return phi, th, np.stack([-np.cos(phi), -np.sin(phi) * np.cos(th), np.sin(phi) * np.sin(th)], 1)

def core_rgb(Pt, N):
    """The new balloon: every sac deep amber below and golden above with a darker yolk, fine veins, bubbles and a wet
    highlight; between them a dark brown web with a bright green vein in each crease and a green seep where three
    meet; down the back teal scales with orange rims; dark toward the belly; the thorax colours in front."""
    phi, th, U = _dirs(Pt, True)
    dn, edge, idx, tri = _sacs(U)
    tint = ((idx * 0.618) % 1.0)[:, None]
    c = _lerp(_fill(Pt, L(0.50, 0.19, 0.04)), L(0.93, 0.52, 0.10), _sm(0.0, 0.22, edge))
    c = _lerp(c, L(1.0, 0.76, 0.26), 0.7 * _sm(0.95, 0.15, dn) * _sm(-0.5, 0.6, N[:, 2]))
    c = c * (0.86 + 0.28 * tint)
    yolk = _sm(0.55, 0.15, np.hypot(dn, 0.0)) * _sm(-0.1, 0.35, _noise(Pt, 81, 4.0))
    c = _lerp(c, L(0.66, 0.26, 0.05), 0.55 * yolk)
    c = _lerp(c, L(0.42, 0.30, 0.10), 0.5 * _veins(Pt, 82, 7.0, 0.028) * _sm(0.03, 0.12, edge))
    n = _noise(Pt, 85, 27.0)
    c = _lerp(c, L(0.55, 0.22, 0.05), 0.4 * _sm(0.27, 0.33, n) * (1 - _sm(0.35, 0.42, n)))
    c = _lerp(c, L(1.0, 0.86, 0.48), 0.4 * _sm(0.35, 0.44, n))
    c = _lerp(c, L(1.0, 0.95, 0.72), 0.75 * _sm(0.86, 0.985, np.einsum('ij,j->i', N, np.array((0.30, -0.45, 0.84), np.float32))))
    web = _lerp(_fill(Pt, L(0.13, 0.08, 0.05)), L(0.34, 0.22, 0.12), _sm(-0.2, 0.4, _noise(Pt, 83, 8.0)))
    c = _lerp(c, web, _sm(0.070, 0.028, edge))
    c = _lerp(c, VEIN_G, 0.9 * _sm(0.020, 0.008, edge))
    c = _lerp(c, L(0.70, 1.0, 0.35), 0.8 * _sm(0.10, 0.03, tri) * _sm(0.06, 0.02, edge))
    c = c * (0.50 + 0.50 * _sm(-0.95, 0.05, U[:, 2]))[:, None]
    band = _sm(DSW, DSW - 0.12, np.abs(th - pi / 2)) * _sm(DS0, DS0 + d(3), phi) * _sm(DS1, DS1 - d(3), phi)
    f = ((phi - DS0) / (DS1 - DS0) * DSN) % 1.0
    sc = _lerp(_fill(Pt, PUR), PTEAL, _sm(-0.2, 0.3, _noise(Pt, 84, 3.0)))
    sc = _lerp(sc, PDARK, 0.5 * _sm(0.0, 0.5, np.sin(9 * (th - pi / 2)) ** 2 * f))
    sc = _lerp(sc, L(0.62, 0.86, 0.72), 0.35 * _sm(0.2, 0.9, N[:, 2]) * _sm(0.7, 0.3, f))
    sc = _lerp(sc, RIM, 0.9 * _sm(0.20, 0.05, f))
    sc = _lerp(sc, RIM_L, 0.6 * _sm(0.08, 0.02, f))
    sc = _lerp(sc, L(0.03, 0.03, 0.03), 0.9 * _sm(0.88, 0.98, f))
    sc = _lerp(sc, RIM, 0.8 * _sm(0.75, 0.45, band))
    c = _lerp(c, sc, _sm(0.30, 0.50, band))
    thx = _lerp(_fill(Pt, THX), mix(HB, PUR, 0.4), _sm(-0.6, 0.6, U[:, 2]))
    thx = _lerp(thx, WEB, 0.5 * np.sin(phi * 30) ** 2)
    return np.ones(len(Pt), bool), _lerp(c, thx, _sm(d(112), d(124), phi))

def lining_rgb(Pt, N):
    """The inner skin of the two husk halves: wet amber-brown hollows, one behind each lobe, the green veins showing
    through, dark blotches, pale slime strands hanging from the seam, a green-gold glow along the torn seam, dry rims."""
    phi, th, U = _dirs(Pt, False)
    dn, edge, idx, tri = _sacs(U)
    c = _lerp(_fill(Pt, L(0.34, 0.15, 0.05)), L(0.74, 0.44, 0.13), _sm(0.0, 0.20, edge))
    c = _lerp(c, L(0.50, 0.20, 0.06), 0.55 * _sm(0.75, 0.15, dn))                       # each hollow is deepest in its middle
    c = _lerp(c, L(0.90, 0.62, 0.22), 0.5 * _sm(0.45, 0.9, dn) * _sm(0.04, 0.12, edge) * _sm(-0.3, 0.5, np.sin(th)))
    c = _lerp(c, L(0.24, 0.10, 0.05), 0.5 * _sm(0.10, 0.42, _noise(Pt, 91, 3.0)))
    c = _lerp(c, L(0.22, 0.30, 0.08), _sm(0.045, 0.020, edge))
    c = _lerp(c, VEIN_G, 0.85 * _sm(0.018, 0.006, edge))
    Q = Pt * np.array((1.0, 0.35, 0.35), np.float32)
    strand = np.exp(-(_noise(Q, 92, 9.0) / 0.05) ** 2) * _sm(-0.2, 0.3, _noise(Pt, 93, 2.0))
    c = _lerp(c, L(0.96, 0.86, 0.52), 0.55 * strand)
    c = _lerp(c, L(0.98, 0.90, 0.60), 0.45 * np.exp(-(_noise(Pt, 94, 18.0) / 0.07) ** 2) * _sm(0.1, 0.5, _noise(Pt, 95, 4.0)))
    top = np.abs(th - pi / 2)
    c = _lerp(c, L(0.62, 0.92, 0.24), 0.65 * _sm(0.42, 0.04, top) * (0.55 + 0.45 * np.sin(phi * 23 + 3 * _noise(Pt, 96, 5.0)) ** 2))
    c = _lerp(c, HUSK_L, 0.6 * np.maximum(_sm(PS0 + d(9), PS0, phi), _sm(PS1 - d(8), PS1, phi)))
    return np.ones(len(Pt), bool), c

INSIDE = {CORM: core_rgb, LINM: lining_rgb}

# ------------------------------------------------------------------ the inside, painted per texel into the atlas
# The game keeps of a material only the atlas colour and one emission strength, so the hollows, veins and wet
# highlights of the parts the Hatch clip bares are written into the atlas here (as brood_lord_cocoon does).
import numpy as np
import unitkit

def _noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    G = np.random.RandomState(seed).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    Q = P * freq + 100.0
    i = np.floor(Q).astype(int)
    f = Q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * G[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out

def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def _lerp(a, b, f):
    return a + (np.array(b, np.float32) - a) * np.asarray(f, np.float32)[:, None]

def _fill(P, c):
    return np.tile(np.array(c, np.float32), (len(P), 1))

def _veins(P, seed, freq, width, warp=0.05):
    """A net of thin lines (0..1): the zero crossings of a warped noise."""
    w = np.stack([_noise(P, seed + 1 + k, freq * 1.3) for k in range(3)], 1) * warp
    return np.exp(-(_noise(P + w, seed, freq) / width) ** 2)

def _polyline(P, pts):
    """(distance, index along the polyline as a float, nearest point) of the points P to the polyline pts."""
    best = np.full(len(P), 1e9, np.float32); idx = np.zeros(len(P), np.float32); near = np.zeros((len(P), 3), np.float32)
    A = np.array([tuple(p) for p in pts], np.float32)
    for i in range(len(A) - 1):
        a, d = A[i], A[i + 1] - A[i]
        u = np.clip(((P - a) @ d) / max(float(d @ d), 1e-9), 0, 1)
        q = a + u[:, None] * d
        dist = np.linalg.norm(P - q, axis=1)
        m = dist < best
        best[m] = dist[m]; idx[m] = i + u[m]; near[m] = q[m]
    return best, idx, near

def inside_texels(ob, R=2048):
    """Repaints the atlas texels of the INSIDE materials from their rest position and normal: INSIDE[material] is
    fn(P, N) -> (mask, linear colours)."""
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8)
    for t in range(T):          # the kit's rasterisation (bake_atlas), so the texels are the same ones
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W_ = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W_ @ co[tv[t]]
        nor[ys, xs] = W_ @ cn[tl[t]]
        mat[ys, xs] = tm[t]
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
    path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
    out = ((np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    n = 0
    for mi, fn in INSIDE.items():
        ys, xs = np.nonzero(mat == mi)
        if not len(ys):
            continue
        m, rgb = fn(pos[ys, xs], nor[ys, xs])
        out[ys[m], xs[m]] = np.clip(rgb[m], 0, 1)
        n += int(m.sum())
    filled = mat >= 0
    for _ in range(8):          # grow the islands into the empty texels around them, as the kit does
        f = filled.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(path)
    print('PAINT inside: %d texels' % n, flush=True)

_bake_atlas, _use_atlas = unitkit.bake_atlas, unitkit.use_atlas
def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    inside_texels(ob, R)
unitkit.bake_atlas = bake_atlas
def use_atlas(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the inside texels again, without a new projection
        inside_texels(ob)
    _use_atlas(ob)
unitkit.use_atlas = use_atlas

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
