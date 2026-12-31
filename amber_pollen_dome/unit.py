"""Amber Spore Balloon (sylvan_swarm, slug amber_pollen_dome): a floating gas sac. Run: ../kit/unit.sh amber_pollen_dome nopaint stills quick

No weapon: the `Attack` clip shows its ability (it seeds the ground below: the sac squeezes and vents glowing spores)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import acos, atan2, degrees

d = radians
MATS = [
    dict(name='Chitin', tex='carapace', normal=1.6, rough=0.36, coat=0.6, tile=0.55),
    dict(name='Eye', color=L(0.30, 0.88, 0.18), emit=0.8, rough=0.2),
    # toned down for the painted atlas: constant neon looked flat beside the painted slime
    dict(name='Glow', color=L(0.38, 0.68, 0.12), emit=0.18, rough=0.2, coat=0.7),
    dict(name='Wing', rough=0.42, coat=0.3),
    dict(name='Sac', rough=0.42, coat=0.45),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Plate', rough=0.34, coat=0.6),
]
CHITIN, EYE, GLOW, WING, SAC, HORN, PLATE = range(7)

AMB = L(0.97, 0.62, 0.22); AMB_L = L(1.0, 0.80, 0.44); AMB_D = L(0.80, 0.42, 0.12); GROOVE = L(0.48, 0.25, 0.09)
UNDER = L(0.66, 0.40, 0.18)
RIB = L(0.56, 0.37, 0.20); RIB_L = L(0.76, 0.57, 0.36)
HB = L(0.50, 0.31, 0.17); HB_L = L(0.70, 0.47, 0.27); SHEEN = L(0.36, 0.62, 0.66)
CRY = L(0.26, 0.64, 0.52); CRY_L = L(0.60, 0.92, 0.66); CRY_D = L(0.22, 0.36, 0.42)
WG = L(0.36, 0.74, 0.36); WP = L(0.52, 0.40, 0.70); VEIN = L(0.24, 0.17, 0.20)
ROOT = L(0.66, 0.53, 0.32); ROOT_L = L(0.84, 0.74, 0.48); GRUB = L(0.90, 0.80, 0.54)

# ------------------------------------------------------------------ the sac surface
C = V((0, 0, 1.9))
RX, RY, RZ = 1.08, 1.08, 1.0
# The sac is lofted along X. phi is the angle from the rear pole (0) to the front pole (180 degrees), th the angle
# around X (0 = right side, 90 = top, 180 = left). Ribs: four rings and meridian pieces, staggered like a shell.
RING = (36, 74, 108, 146)
BAND = ((90, 210, 330), (0, 60, 120, 180, 240, 300), (30, 90, 150, 210, 270, 330), (0, 60, 120, 180, 240, 300),
        (90, 210, 330))
ZIG = 6.0
JUNC = [sorted([(m, -1) for m in BAND[i]] + [(m, 1) for m in BAND[i + 1]]) for i in range(4)]

def ringphi(i, td):
    """phi (degrees) of ring i at th = td degrees: it zigzags toward the band whose rib ends on it, as in a honeycomb."""
    td %= 360
    js = JUNC[i]
    js = [(js[-1][0] - 360, js[-1][1])] + js + [(js[0][0] + 360, js[0][1])]
    for (t0, s0), (t1, s1) in zip(js, js[1:]):
        if t0 <= td <= t1:
            return RING[i] + ZIG * (s0 + (s1 - s0) * (td - t0) / (t1 - t0))
    return RING[i]

def ribdist(phi, th):
    """Distance on the sac (radians) from (phi, th) to the nearest rib line."""
    pd, td = degrees(phi), degrees(th) % 360
    rp = [ringphi(i, td) for i in range(4)]
    dd = min(abs(pd - r) for r in rp) * 0.92
    for m in BAND[sum(1 for r in rp if r < pd)]:
        dd = min(dd, abs((td - m + 180) % 360 - 180) * sin(phi))
    return radians(dd)

def fold(phi, th):
    """0..1: soft creases across the panels (1 on a crease line)."""
    return (1 - abs(sin(7 * phi + 2.5 * sin(th) + 3 * abs(cos(th))))) ** 2

def groove(phi, th):
    """Radius factor: every panel bulges like a pillow between the ribs, with soft wrinkles."""
    g = 1 - min(ribdist(phi, th) / 0.2, 1.0)
    return 1 - 0.085 * g * g - 0.02 * fold(phi, th) * (1 - g) ** 2

def surf(phi, th, lift=0.0):
    f = groove(phi, th)
    p = C + V((-RX * cos(phi), -RY * sin(phi) * cos(th) * f, RZ * sin(phi) * sin(th) * f))
    n = V((-cos(phi) / RX, -sin(phi) * cos(th) / RY, sin(phi) * sin(th) / RZ)).normalized()
    return p + n * lift, n

def on(az, el, lift=0.0):
    """Point and normal of the sac in the direction az (degrees from +X toward +Y), el (degrees up)."""
    a, e = d(az), d(el)
    v = V((cos(e) * cos(a), cos(e) * sin(a), sin(e)))
    return surf(acos(max(-1, min(1, -v.x))), atan2(v.z, -v.y), lift)

P0, P1 = d(2.5), d(177.5)

def build_sac(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('sac', C, C + V((0, 0, 0.5)), 'root')
    m = 84
    phis = [P0 + (P1 - P0) * i / (m - 1) for i in range(m)]

    def col(t, th, co):
        phi = P0 + (P1 - P0) * t
        dd = ribdist(phi, th)
        nz = sin(phi) * sin(th)
        c = mix(AMB_D, AMB, ss(0.0, 0.16, dd))
        c = mix(c, AMB_L, 0.75 * ss(0.10, 0.30, dd) * ss(-0.1, 0.9, nz))
        c = mix(c, AMB_D, 0.35 * (0.5 + 0.5 * sin(9 * phi + 3 * sin(th) + 5 * abs(cos(th)))) * ss(0.05, 0.2, dd))
        c = mix(c, AMB_D, 0.55 * fold(phi, th) * ss(0.03, 0.15, dd))
        c = mix(c, UNDER, 0.7 * ss(-0.45, -0.95, nz))
        return mix(GROOVE, c, ss(0.0, 0.045, dd))
    b.tube([C + V((-RX * cos(p), 0, 0)) for p in phis], [(RY * sin(p), RZ * sin(p)) for p in phis], 'sac', col,
           n=96, up=Z, mat=SAC, capk=0.5, mod=lambda t, th: groove(P0 + (P1 - P0) * t, th))

    def rib(pp, nb, w=0.05):
        pts = [surf(d(p), d(t), 0.012)[0] for p, t in pp]
        nm = surf(d(pp[len(pp) // 2][0]), d(pp[len(pp) // 2][1]))[1]
        b.tube(pts, [(w, w * 0.72)] * len(pts), 'sac',
               lambda t, th, co: mix(mix(RIB, RIB_L, cos(pi * t * nb) ** 6), GROOVE, 0.5 * ss(0.2, -0.7, sin(th))),
               up=nm, k=6 * nb + 1, n=7, e=2.3, capk=0.5, mat=HORN,
               mod=lambda t, th: 0.78 + 0.45 * cos(pi * t * nb) ** 8)
    for i in range(4):
        js = [m for m, _ in JUNC[i]]
        for j0, j1 in zip(js, js[1:] + [js[0] + 360]):
            rib([(ringphi(i, j0 + (j1 - j0) * u / 4), j0 + (j1 - j0) * u / 4) for u in range(5)], 1)
    for i, ms in enumerate(BAND):
        for mth in ms:
            q0 = ringphi(i - 1, mth) if i else 5
            q1 = ringphi(i, mth) if i < 4 else 175
            rib([(q0 + (q1 - q0) * u / 4, mth) for u in range(5)], 2 if q1 - q0 > 30 else 1)
    # vent at the bottom
    p, n = on(0, -90)
    b.spot(p, n, 0.13, 'sac', ring=RIB)

def build_goo(b):
    """Glowing pustules and slime runs on both flanks."""
    for s in (1, -1):
        b.side = s
        for az, el, r in ((112, 3, 0.10), (95, 9, 0.045), (127, 11, 0.04), (100, -9, 0.035), (130, -6, 0.05),
                          (60, 55, 0.055), (38, 62, 0.028), (150, 42, 0.045), (22, 30, 0.032), (72, -42, 0.04),
                          (160, 8, 0.05), (48, 20, 0.03)):
            p, n = on(az, el, 0.005)
            b.spot(p, n, r, 'sac', ring=mix(GROOVE, GREEN_D, 0.5))
        runs = ([(ringphi(1, t), t) for t in (176, 166, 156, 146, 136)],
                [(q, 150) for q in (ringphi(1, 150), 88, 96, ringphi(2, 150))] + [(ringphi(2, t), t) for t in (160, 172, 186)],
                [(ringphi(0, t), t) for t in (96, 108, 120, 134)],
                [(q, 120) for q in (ringphi(2, 120) , 118, 126)],
                [(ringphi(2, t), t) for t in (228, 216, 204)])
        for run_ in runs:
            pts = [surf(d(p), d(t), 0.045)[0] for p, t in run_]
            nm = surf(d(run_[len(run_) // 2][0]), d(run_[len(run_) // 2][1]))[1]
            b.tube(pts, [(0.022, 0.012)] + [(0.034, 0.015)] * (len(pts) - 2) + [(0.024, 0.012)], 'sac', LIME, n=8, up=nm,
                   k=5 * len(pts), mat=GLOW, mod=lambda t, th: 0.75 + 0.4 * sin(t * pi * 4.3 + 0.5) ** 2)
            p, n = surf(d(run_[-1][0]), d(run_[-1][1]), 0.05)
            b.tube([p, p + n * 0.02 - Z * 0.08, p + n * 0.03 - Z * 0.17], [0.014, 0.009, 0.022], 'sac', LIME,
                   n=7, k=7, mat=GLOW, capk=1.0)
            p = pts[len(pts) // 2]
            b.tube([p, p + nm * 0.01 - Z * 0.06, p + nm * 0.015 - Z * 0.11], [0.011, 0.007, 0.016], 'sac', LIME,
                   n=7, k=7, mat=GLOW, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ head
PH = on(0, -24)[0]
HD = V((0.82, 0, -0.57)).normalized()     # the way the head points
HF = V((0.57, 0, 0.82)).normalized()      # its upper side

HS = 1.3   # head size

def hp(a, f=0.0, y=0.0):
    """A point of the head: a along its axis, f toward its upper side, y to the left (model units before HS)."""
    return PH + (HD * a + HF * f + V((0, y, 0))) * HS

def build_head(b):
    b.side = 1
    bone('head', hp(-0.1), hp(0.3), 'sac')

    def hcol(t, th, co):
        c = mix(HB, HB_L, ss(0.2, 1.0, sin(th)) * 0.7)
        c = mix(c, SHEEN, 0.28 * ss(0.3, 0.9, sin(th)) * (0.5 + 0.5 * sin(t * pi * 5) ** 2))
        return mix(c, mix(HB, GROOVE, 0.5), ss(0.8, 1.0, t))
    b.tube([hp(-0.14), hp(0.08), hp(0.27), hp(0.42)],
           [V(r) * HS for r in ((0.17, 0.10), (0.26, 0.155), (0.21, 0.13), (0.10, 0.07))], 'head', hcol, up=HF, k=12, n=18, e=2.6, mat=PLATE)
    # ridged forehead shield and a brow plate
    b.tube([hp(-0.06, 0.12), hp(0.10, 0.15), hp(0.26, 0.10)],
           [V(r) * HS for r in ((0.10, 0.03), (0.21, 0.05), (0.07, 0.03))], 'head',
           lambda t, th, co: mix(mix(HB, SHEEN, 0.3), HB_L, ss(0.5, 0.97, abs(cos(th)))), up=HF, k=9, n=14, e=3.0,
           bend=-0.25, capk=1.4, mat=PLATE, mod=lambda t, th: 1 + 0.07 * cos(5 * th) * ss(0.0, 0.5, sin(th)))
    b.blob(hp(0.33, 0.075), V((0, 0.09 * HS, 0)), 0.05 * HS, 0.035 * HS, 'head', HB_L, up=HF, e=2.6, k=7, mat=PLATE)
    # collar of angular shield plates on the sac behind the head, the middle one on top
    for az0, el0, az1, el1, w in ((40, -36, 66, -22, 0.19), (-40, -36, -66, -22, 0.19),
                                  (22, -16, 44, 10, 0.23), (-22, -16, -44, 10, 0.23), (0, -12, 0, 22, 0.27)):
        lift = 0.07 if az0 == 0 else 0.04
        pts = [on(az0 + (az1 - az0) * u, el0 + (el1 - el0) * u, lift + 0.03 * u)[0] for u in (0, 0.35, 0.7, 1)]
        b.tube(pts, [(w * 0.75, 0.04), (w, 0.05), (w * 0.9, 0.045), (w * 0.3, 0.025)], 'sac',
               lambda t, th, co: mix(mix(HB, SHEEN, 0.12 + 0.2 * t), HB_L, ss(0.5, 0.97, abs(cos(th))) * 0.9),
               up=on((az0 + az1) / 2, (el0 + el1) / 2)[1], n=14, e=4.2, bend=-0.16, capk=1.2, mat=PLATE,
               mod=lambda t, th: 1 + 0.05 * cos(4 * th) * ss(0.0, 0.5, sin(th)))
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        up_e = HF + V((0, 0.7, 0))
        b.blob(hp(0.29, 0.043, 0.155), (HD * 0.085 + V((0, -0.045, 0))) * HS, 0.045 * HS, 0.036 * HS, 'head', mix(HB, GROOVE, 0.6),
               up=up_e, n=10, k=7)
        b.blob(hp(0.29, 0.067, 0.167), (HD * 0.065 + V((0, -0.035, 0))) * HS, 0.03 * HS, 0.027 * HS, 'head', LIME,
               up=up_e, n=10, k=7, mat=EYE)
        # mandible: a hooked pincer with two teeth on its inner edge
        mp = [hp(0.36, -0.035, 0.085), hp(0.51, -0.055, 0.17), hp(0.66, -0.095, 0.145), hp(0.73, -0.115, 0.05)]
        bone('mand' + sfx, mp[0], mp[3], 'head', s)
        b.tube(mp, [V(r) * HS for r in ((0.05, 0.036), (0.058, 0.036), (0.038, 0.026), (0.006, 0.006))], 'mand' + sfx,
               lambda t, th, co: mix(mix(HB_L, HB, 0.4), L(0.42, 0.24, 0.13), ss(0.45, 1.0, t)), up=HF, k=12, n=10,
               e=2.4, capk=2.0, mat=HORN)
        for t in (0.4, 0.62):
            p = cr(mp, 21)[int(t * 20)]
            b.spine(p + V((0, -0.03, 0)) * HS, p + (V((0, -0.10, 0)) + HD * 0.03) * HS, 0.022 * HS, 'mand' + sfx, c0=HB_L, c1=HB)
        for y, ln in ((0.028, 0.11), (0.068, 0.085)):
            b.spine(hp(0.40, -0.045, y), hp(0.45, -0.045 - ln, y), 0.024 * HS, 'head', c0=ROOT_L, c1=TAN)
        # beaded antenna on two bones
        A = [hp(0.20, 0.115, 0.10)]
        A += [A[0] + V((0.22, 0.17, 0.14)), A[0] + V((0.52, 0.33, 0.07))]
        a1, a2 = 'ant1' + sfx, 'ant2' + sfx
        bone(a1, A[0], A[1], 'head', s); bone(a2, A[1], A[2], a1, s)
        b.blob(A[0], (0, 0, 0.03), 0.04, 0.04, 'head', HB, k=6, n=8)
        beads = 9
        b.tube(A, [0.03, 0.024, 0.009], lambda t, co, a1=a1, a2=a2: [(a1, 1 - ss(0.4, 0.6, t)), (a2, ss(0.4, 0.6, t))],
               lambda t, th, co: mix(mix(HB, ORANGE, 0.35 + 0.5 * t), HB_L, 0.5 * sin(t * pi * beads) ** 2), n=7,
               up=(0, 0, 1), k=beads * 4 + 1, mod=lambda t, th: 0.7 + 0.55 * sin(t * pi * beads) ** 2, mat=HORN, S=0.2)
    b.side = 1

# ------------------------------------------------------------------ flank crystals and wings
W0 = on(128, 33, 0.05)[0]
DF, LF = V((-0.60, 0.77, 0.12)).normalized(), 1.02     # fore wing: direction and length
DH, LH = V((-0.86, 0.50, 0.04)).normalized(), 0.80     # hind wing

def shard(b, az0, el0, az1, el1, w, h=0.09):
    """A chunky six-sided crystal lying on the sac, pointed at its far end."""
    pts = [on(az0 + (az1 - az0) * u, el0 + (el1 - el0) * u, l)[0] for u, l in ((0, 0.02), (0.25, 0.06), (0.7, 0.06), (1, 0.03))]
    b.tube(pts, [(w * 0.5, h * 0.5), (w, h), (w * 0.95, h * 0.95), (w * 0.12, h * 0.2)], 'sac',
           lambda t, th, co: mix(mix(CRY_D, CRY, ss(-0.4, 0.4, sin(th))), CRY_L, 0.85 * ss(0.5, 1.0, sin(th)) * (0.35 + 0.65 * ss(0.1, 0.8, t))),
           up=on((az0 + az1) / 2, (el0 + el1) / 2)[1], n=6, e=1.7, capk=0.5)

def wing(b, B, D, ln, a, bones, chord=V((1, 0, -0.2))):
    """A flat veined wing from B along D: green at the root, violet at the tip."""
    nrm = chord.cross(D).normalized()
    side = D.cross(nrm)
    if len(bones) == 2:
        wf = lambda t, co: [(bones[0], 1 - ss(0.42, 0.62, (co - B).dot(D) / ln)), (bones[1], ss(0.42, 0.62, (co - B).dot(D) / ln))]
    else:
        wf = bones[0]
    keys = [(0, 0.03), (0.25, 0.62 * a), (0.62, a), (0.88, 0.78 * a), (1, 0.25 * a)]
    half = lambda t: keyed([(k, (v, v)) for k, v in keys], t)[0]

    def col(t, th, co):
        c = mix(WG, WP, ss(0.3, 0.95, t))
        c = mix(c, mix(c, VEIN, 0.55), ss(0.55, 1.0, abs(cos(th))))
        return mix(mix(RIB, c, ss(0.0, 0.14, t)), L(0.50, 0.38, 0.62), 0.6 * ss(0.85, 1.0, t))
    ts = [i / 19 for i in range(20)]
    b.tube([B + D * ln * t for t in ts], [(half(t), 0.006) for t in ts], wf, col, n=12, up=nrm, e=2.0, capk=3.0,
           mat=WING)
    pt = lambda t, u: B + D * ln * t + side * half(t) * u
    for path, r in (([(0.0, 0.0), (0.3, 0.86), (0.62, 0.9), (0.97, 0.3)], 0.02),
                    ([(0.03, 0.0), (0.45, 0.25), (0.92, 0.45)], 0.013), ([(0.03, 0.0), (0.45, -0.15), (0.9, -0.3)], 0.013),
                    ([(0.03, 0.0), (0.35, -0.6), (0.72, -0.9)], 0.013), ([(0.5, 0.86), (0.56, 0.2), (0.6, -0.9)], 0.01),
                    ([(0.76, 0.85), (0.8, 0.3), (0.8, -0.8)], 0.01), ([(0.26, 0.86), (0.3, 0.1), (0.36, -0.75)], 0.01)):
        b.tube([pt(t, u) for t, u in path], [r, r * 0.8, r * 0.5] if len(path) == 3 else [r, r, r * 0.8, r * 0.4], wf,
               VEIN, n=5, k=8, up=nrm, mat=WING)

def build_flank(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    shard(b, 128, 35, 94, 21, 0.15, 0.12)
    shard(b, 119, 17, 93, 7, 0.11, 0.09)
    shard(b, 137, 20, 121, 11, 0.08, 0.07)
    shard(b, 130, -17, 98, -29, 0.14, 0.11)
    shard(b, 119, -33, 96, -42, 0.10, 0.085)
    shard(b, 141, -9, 127, -20, 0.075, 0.065)
    f1, f2, h1 = 'wingF' + sfx, 'wingF2' + sfx, 'wingH' + sfx
    B = W0 + DF * 0.16
    bone(f1, B, B + DF * LF * 0.52, 'sac', s); bone(f2, B + DF * LF * 0.52, B + DF * LF, f1, s)
    bone(h1, B, B + DH * LH, 'sac', s)
    # stalk from the upper crystal to the wing roots
    b.tube([W0 - DF * 0.05, W0 + DF * 0.08, B + DF * 0.02], [0.05, 0.034, 0.03], 'sac',
           lambda t, th, co: mix(RIB, RIB_L, 0.5 * t), n=8, k=6)
    b.blob(B, DF * 0.045, 0.045, 0.045, 'sac', RIB_L, n=8, k=6)
    wing(b, B, DF, LF, 0.20, (f1, f2))
    wing(b, B - Z * 0.015, DH, LH, 0.17, (h1,))

# ------------------------------------------------------------------ roots and grubs below
TEN = ((22, 0.50), (62, 0.60), (112, 0.52), (152, 0.62))   # left side: azimuth, length
GRUBS = ((-28, -74), (152, -76))

def build_below(b):
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        for i, (az, ln) in enumerate(TEN):
            rr = V((cos(d(az)), sin(d(az)), 0)); tt = V((-rr.y, rr.x, 0))
            sg = 1 if i % 2 else -1
            p0 = on(az, -64, -0.03)[0]
            p1 = p0 + rr * 0.07 - Z * 0.45 * ln
            p2 = p1 - rr * 0.03 + tt * 0.06 * sg - Z * 0.35 * ln
            p3 = p2 + rr * 0.06 - tt * 0.03 * sg - Z * 0.2 * ln
            na, nb = 'ten%da%s' % (i, sfx), 'ten%db%s' % (i, sfx)
            bone(na, p0, p1, 'sac', s); bone(nb, p1, p3, na, s)
            rc = lambda t, th, co: mix(ROOT, ROOT_L, t)
            b.tube([p0, p1, p2, p3], [0.038, 0.026, 0.016, 0.005], lambda t, co, na=na, nb=nb: [(na, 1 - ss(0.35, 0.55, t)), (nb, ss(0.35, 0.55, t))],
                   rc, n=7, k=13, mat=HORN, capk=1.5)
            pa = p0.lerp(p1, 0.6)
            b.tube([pa, pa + rr * 0.07 + tt * 0.06 * sg - Z * 0.05, pa + rr * 0.13 + tt * 0.08 * sg - Z * 0.15], [0.02, 0.013, 0.004],
                   na, rc, n=5, k=6, mat=HORN, capk=1.5)
            b.tube([p1, p1 - tt * 0.07 * sg - Z * 0.06, p1 - tt * 0.10 * sg + rr * 0.04 - Z * 0.16], [0.018, 0.012, 0.004],
                   nb, rc, n=5, k=6, mat=HORN, capk=1.5)
            b.tube([p2, p2 + tt * 0.05 * sg + rr * 0.05 - Z * 0.04, p2 + tt * 0.06 * sg + rr * 0.10 - Z * 0.11], [0.012, 0.008, 0.003],
                   nb, rc, n=5, k=5, mat=HORN, capk=1.5)
    b.side = 1
    # a fringe of short rootlets fixed to the sac
    for i in range(17):
        az, el, ln = i * 360 / 17 + 9, (-76 if i % 2 else -57), (0.17 if i % 2 else 0.23)
        rr = V((cos(d(az)), sin(d(az)), 0)); tt = V((-rr.y, rr.x, 0))
        p0 = on(az, el, -0.02)[0]
        sg = 1 if i % 3 else -1
        b.tube([p0, p0 + rr * 0.04 - Z * ln * 0.55, p0 + rr * 0.02 + tt * 0.05 * sg - Z * ln], [0.026, 0.016, 0.004], 'sac',
               lambda t, th, co: mix(ROOT, ROOT_L, t), n=5, k=6, mat=HORN, capk=1.5)
    for i, (az, el) in enumerate(GRUBS):
        rr = V((cos(d(az)), sin(d(az)), 0))
        p0 = on(az, el, -0.03)[0]
        p1, p2 = p0 - Z * 0.17 + rr * 0.02, p0 - Z * 0.34 + rr * 0.07
        bone('grub%d' % i, p0, p2, 'sac')
        b.tube([p0, p1, p2], [0.03, 0.05, 0.045, 0.02], 'grub%d' % i,
               lambda t, th, co: mix(mix(GRUB, ROOT, 0.55 * cos(t * pi * 7) ** 6), HB, ss(0.86, 1.0, t)), n=9, k=22,
               mod=lambda t, th: 0.86 + 0.2 * sin(t * pi * 7) ** 2, capk=0.8)
        for t in (0.55, 0.72, 0.88):
            for sg in (1, -1):
                p = p0.lerp(p2, t) + rr * 0.035
                b.tube([p, p + rr * 0.05 + V((-rr.y, rr.x, 0)) * 0.03 * sg - Z * 0.02], [0.008, 0.003], 'grub%d' % i, ROOT, n=4)

def build(b):
    build_sac(b)
    build_goo(b)
    build_head(b)
    for s in (1, -1):
        build_flank(b, s)
    build_below(b)

# ------------------------------------------------------------------ clips
WALK_FRAMES, ATTACK_FRAMES, TRAVEL = 24, 26, 1.2

def walk(f):
    """Drift: the sac bobs once and breathes, the wings beat three times, the roots trail back in a slow wave."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    fk = {
        'sac': (Ry(d(2.5) + d(1.2) * sin(w + 0.6)) @ Rx(d(1.5) * sin(w)), (0, 0, 0.05 * sin(w) + 0.012 * sin(3 * w + 0.5))),
        'head': (Ry(d(3) * sin(w + 1.2)),),
        'grub0': (Ry(d(10) + d(8) * sin(w - 2.0)) @ Rx(d(5) * sin(w - 1.0)),),
        'grub1': (Ry(d(12) + d(8) * sin(w - 3.5)) @ Rx(d(5) * sin(w - 2.6)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.7
        fk['wingF' + sfx] = (Rx(s * d(24) * sin(3 * w)),)
        fk['wingF2' + sfx] = (Rx(s * d(15) * sin(3 * w - 1.0)),)
        fk['wingH' + sfx] = (Rx(s * d(20) * sin(3 * w - 0.7)),)
        fk['mand' + sfx] = (Rz(s * d(5) * sin(2 * w + 0.4)),)
        fk['ant1' + sfx] = (Ry(d(5) * sin(2 * w - 1.2 + o)) @ Rz(s * d(3) * sin(w + o)),)
        fk['ant2' + sfx] = (Ry(d(9) * sin(2 * w - 2.2 + o)),)
        for i in range(len(TEN)):
            ph = i * 1.3 + o
            fk['ten%da%s' % (i, sfx)] = (Ry(d(9) + d(6) * sin(w - ph)) @ Rx(s * d(4) * sin(w - ph + 1.0)),)
            fk['ten%db%s' % (i, sfx)] = (Ry(d(8) + d(9) * sin(w - ph - 1.0)),)
    return fk, planted, {'sac': 1 + 0.018 * sin(w + pi)}

RELEASE = 10.0   # pose frame at which the spores leave the vent

def attack(f):
    """Seeding the ground: the sac swells and rises with wings and roots drawn up (0-8), squeezes flat and drops while
    the roots splay open and the wings snap down (8-11, spores leave the vent at 10), then rebounds and is back in the
    rest pose at 26."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'sac': (Ry(d(c([(8, -4, 's'), (11, 5, 'i'), (16, -1.5, 's')]))),
                (0, 0, c([(8, 0.10, 's'), (11, -0.10, 'i'), (15, 0.05, 's'), (20, -0.012, 's')]))),
        'head': (Ry(d(c([(8, -9, 's'), (11, 13, 'i'), (16, -3, 's')]))),),
    }
    for i in range(2):
        fk['grub%d' % i] = (Ry(d(c([(8, -10, 's'), (12, 26, 'i'), (17, -9, 's'), (22, 3, 's')], i * 0.8))),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wingF' + sfx] = (Rx(s * d(c([(8, 30, 's'), (11, -34, 'i'), (15, 11, 's'), (20, -3, 's')]))),)
        fk['wingF2' + sfx] = (Rx(s * d(c([(8, 14, 's'), (11, -24, 'i'), (15, 12, 's'), (20, -3, 's')], 1.0))),)
        fk['wingH' + sfx] = (Rx(s * d(c([(8, 24, 's'), (11, -28, 'i'), (15, 9, 's'), (20, -2, 's')], 0.6))),)
        fk['mand' + sfx] = (Rz(s * d(c([(8, 20, 's'), (11, -7, 'i'), (15, 3, 's')]))),)
        fk['ant1' + sfx] = (Ry(d(c([(8, -12, 's'), (11, 16, 'i'), (16, -5, 's')], 0.5))),)
        fk['ant2' + sfx] = (Ry(d(c([(8, -18, 's'), (11, 26, 'i'), (16, -9, 's')], 1.5))),)
        for i, (az, ln) in enumerate(TEN):
            tt = V((-sin(d(az)), cos(d(az)) * s, 0))      # about this axis a positive turn curls the root inward
            keys = [(8, 13, 's'), (11, -44, 'i'), (16, 9, 's'), (21, -3, 's')]
            fk['ten%da%s' % (i, sfx)] = (Matrix.Rotation(s * d(c(keys, 0.3 * i)), 4, tt),)
            fk['ten%db%s' % (i, sfx)] = (Matrix.Rotation(s * d(0.7 * c(keys, 1.3 + 0.3 * i)), 4, tt),)
    return fk, planted, {'sac': 1 + c([(8, 0.11, 's'), (11, -0.15, 'i'), (15, 0.05, 's'), (20, -0.015, 's')])}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering loop from and to the rest pose: the sac bobs, rolls and breathes, the wings beat slowly twice, the
    roots hang and sway in a slow wave, the grubs wriggle, the head looks to one side and back with swaying antennae,
    and one small gesture: the pincers open and snap twice (frames 20-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    snap = curve([(0, 0, 's'), (20, 0, 's'), (23, 1, 's'), (26, -0.3, 's'), (29, 1, 's'), (32, -0.3, 's'), (35, 0, 's'),
                  (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'sac': (Ry(d(4.5) * osc(w, 0.6)) @ Rx(d(6.0) * sin(w)), (0, 0, 0.14 * sin(w))),
        'head': (Rz(d(16) * sin(w)) @ Ry(d(7) * osc(2 * w, 0.8)),),
        'grub0': (Ry(d(14) * osc(2 * w, 2.0)) @ Rx(d(8) * osc(w, 1.0)),),
        'grub1': (Ry(d(14) * osc(2 * w, 3.5)) @ Rx(d(8) * osc(w, 2.6)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.7
        fk['wingF' + sfx] = (Rx(s * d(30) * sin(2 * w)),)
        fk['wingF2' + sfx] = (Rx(s * d(20) * osc(2 * w, 1.0)),)
        fk['wingH' + sfx] = (Rx(s * d(26) * osc(2 * w, 0.7)),)
        fk['mand' + sfx] = (Rz(s * d(16) * snap),)
        fk['ant1' + sfx] = (Ry(d(9) * osc(w, 1.2 + o)) @ Rz(s * d(6) * osc(2 * w, o)),)
        fk['ant2' + sfx] = (Ry(d(14) * osc(w, 2.2 + o)),)
        for i in range(len(TEN)):
            ph = i * 1.3 + o
            fk['ten%da%s' % (i, sfx)] = (Ry(d(15) * osc(w, ph)) @ Rx(s * d(11) * osc(w, ph + 1.0)),)
            fk['ten%db%s' % (i, sfx)] = (Ry(d(20) * osc(w, ph + 1.0)),)
    return fk, planted, {'sac': 1 + 0.06 * sin(2 * w)}

# ------------------------------------------------------------------ effect: spores fall from the vent and spread
VENT = V((0, 0, 0.96))
SIDE = V((0.87, 0.5, 0)).normalized()
F0 = RELEASE + 1     # scene frame of the release
SPORE = (0.22, 1.0, 0.12)
POOL = (0.50, 1.0, 0.10)

def drop(i):
    a = d(i * 40 + 10)
    r = 0.22 + 0.55 * ((i * 37) % 10) / 10
    f0 = F0 + (i % 3) * 0.8
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = VENT + V((cos(a), sin(a), 0)) * r * u - Z * 0.93 * u ** 1.7
        return p - SIDE * 0.05, p + SIDE * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.05, fade=3.5)

def burst(i):
    def seg(f):
        u = (f - (F0 - 0.5)) / 2.5
        a = d(i * 60 + 70 * u)
        return VENT, VENT + V((cos(a) * 0.8, sin(a) * 0.8, -0.6)) * (0.12 + 0.34 * u)
    return dict(seg=seg, window=(F0 - 0.5, F0 + 2.0), reach=0.8, sparks=0.0, fade=2.5)

def pool(i):
    def seg(f):
        u = max(0.0, min(1.0, (f - (F0 + 4.5)) / 6.5))
        r = 0.12 + 1.3 * (1 - (1 - u) ** 2.2)
        a0, a1 = d(i * 20 - 10.4), d(i * 20 + 10.4)
        return V((cos(a0) * r, sin(a0) * r, 0.03)), V((cos(a1) * r, sin(a1) * r, 0.03))
    return dict(seg=seg, window=(F0 + 4.5, F0 + 11.0), reach=1.0, sparks=0.14, fade=5.0, color=POOL)

FX = dict(clip='Attack', color=SPORE,
          trails=[burst(i) for i in range(6)] + [drop(i) for i in range(9)] + [pool(i) for i in range(18)])

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one would also bloom the lit amber sac."""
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
    slug='amber_pollen_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/amber_pollen_dome_idle.png',
    describe='a huge round floating seed-pod creature: an opaque leathery amber-orange gas sac of bulging panels between dark brown bone-like ribs, a small brown chitin head with green eyes, pincers and antennae at its front, teal crystal plates and two pairs of green-violet insect wings on its flanks, glowing green pustules and slime, a fringe of root-like tendrils below',
    paint_style='leathery amber-orange skin with soft folds and darker creases, brown segmented bone ribs, brown chitin head plates with a blue-green sheen, faceted dark teal crystal plates, translucent green wings with dark veins and violet tips, glowing green pustules and slime drips, tan roots.',
    build=build,
    materials=MATS,
    limb_bones=('wingF', 'wingH', 'ten', 'grub', 'ant', 'mand'),
    legs=[],
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=FX,
)
run(UNIT, __file__)
