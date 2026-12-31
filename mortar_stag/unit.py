"""Bile-Artillery Beetle / mortar_stag (sylvan_swarm): a stag beetle carrying a hollow log as a bile mortar.
Run: ../kit/unit.sh mortar_stag stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ palette and materials
DK = L(0.17, 0.12, 0.09); BRN = L(0.37, 0.23, 0.12); TEALC = L(0.12, 0.44, 0.36); TEAL_L = L(0.32, 0.66, 0.50)
ORG = L(0.82, 0.50, 0.14); MAND = L(0.44, 0.21, 0.12); MAND_L = L(0.66, 0.36, 0.16)
BARK = L(0.52, 0.34, 0.17); BARK_D = L(0.30, 0.19, 0.10); BARK_L = L(0.66, 0.46, 0.24); WOOD = L(0.84, 0.66, 0.38)
MOSS_C = L(0.36, 0.52, 0.12); MOSS_L = L(0.62, 0.76, 0.20); MOSS_D = L(0.20, 0.36, 0.10)
CREAM = L(0.93, 0.83, 0.58); BLACK = L(0.03, 0.03, 0.03)
BILE = (0.45, 1.0, 0.06)   # linear: the yellow-green of the bile
MATS = MATERIALS + [
    dict(name='Bark', rough=0.8, coat=0.0),
    dict(name='Moss', rough=0.95, coat=0.0),
    dict(name='Hollow', rough=0.8, coat=0.0, emit=0.15, paint=False),   # the dim inside of the log
] + EARTH_MATS
BARKM, MOSSM, HOLLOW = 6, 7, 8
EARTH = (9, 10, 11)

def chit(co):
    """Dark chitin with teal iridescent patches and bronze streaks, by position (co is in left-side space)."""
    y = abs(co.y)
    n = sin(co.x * 8 + y * 5) * sin(co.z * 10 - co.x * 4) + 0.5 * sin(y * 12 + co.x * 3 + 1.0)
    c = mix(mix(DK, BRN, 0.25), TEALC, ss(0.0, 0.8, n))
    c = mix(c, TEAL_L, ss(0.7, 1.2, n) * 0.5)
    return mix(c, ORG, ss(0.88, 0.99, sin(co.x * 6 - y * 9 + 2 * sin(co.z * 7))) * 0.7)

def flat_under(t, th):
    return 1.0 if sin(th) > 0 else 1 - 0.35 * sin(th) ** 2

# ------------------------------------------------------------------ body surfaces
EX0, EX1, EE = 0.03, -1.50, 2.6
EP = cr([V(k) for k in ((.41, .47), (.48, .58), (.51, .63), (.52, .65), (.515, .63), (.49, .58), (.42, .48), (.30, .33), (.10, .10))], 81)
PX0, PX1, PE = -0.05, 0.72, 3.0
PP = cr([V(k) for k in ((.64, .44, .87), (.76, .48, .87), (.74, .44, .85), (.64, .35, .81), (.46, .25, .77))], 41)

def lerp_tab(tab, t):
    u = max(0.0, min(1.0, t)) * (len(tab) - 1)
    i = min(int(u), len(tab) - 2)
    return tab[i].lerp(tab[i + 1], u - i)

def eprof(t):
    """Elytron cross-section at t (0 front .. 1 rear): half width, half height, centre y, centre z."""
    a, b = lerp_tab(EP, t)
    return a, b, 0.27 * a / 0.52, 0.86 - 0.06 * t * t

def surf(x, y):
    """Height of the back at (x, y): the wing covers behind x = 0, the pronotum in front of it."""
    y = abs(y)
    if x <= 0.0:
        a, b, yc, zc = eprof((x - EX0) / (EX1 - EX0))
        u = min(abs(y - yc) / a, 0.999)
        return zc + b * (1 - u ** EE) ** (1 / EE)
    a, b, zc = lerp_tab(PP, (x - PX0) / (PX1 - PX0))
    u = min(y / a, 0.999)
    return zc + b * (1 - u ** PE) ** (1 / PE)

def sp(x, y, lift=0.0):
    p = V((x, y, surf(x, y)))
    return p + snorm(x, y) * lift if lift else p

KX, KY = 1.25, 1.42   # decoration coordinates were laid out on a smaller back: dp/dn scale them onto this one

def dp(x, y, lift=0.0):
    return sp(x * KX, y * KY, lift)

def dn(x, y):
    return snorm(x * KX, y * KY)

def snorm(x, y):
    h = 0.02
    n = V((-(surf(x + h, y) - surf(x - h, y)) / (2 * h), -(surf(x, y + h) - surf(x, y - h)) / (2 * h), 1.0))
    if n.length > 4:
        n = n.normalized() * 4 + Z * 0
    return n.normalized()

def lump(b, c, half, a, bb, bone_, color, up, mat=0, n=12, k=8, bump=0.0, e=2.0):
    """A blob whose surface can be bumpy (moss cushions, bark knots)."""
    c, half = V(c), V(half)
    pts = [c - half * cos(pi * (i + 0.5) / k) for i in range(k)]
    rad = [(a * sin(pi * (i + 0.5) / k), bb * sin(pi * (i + 0.5) / k)) for i in range(k)]
    mod = (lambda t, th: 1 + bump * sin(th * 5 + t * 9) * sin(t * 13 + th * 2)) if bump else None
    b.tube(pts, rad, bone_, color, n=n, up=up, mat=mat, capk=0.35, mod=mod, e=e)

def mosscol(t, th, co):
    return mix(mix(MOSS_D, MOSS_C, 0.5 + 0.5 * sin(co.x * 31 + co.y * 23)), MOSS_L, ss(0.2, 1.0, sin(co.z * 37 + co.x * 17)) * 0.7)

def moss(b, c, nrm, r, bone_, tufts=3, long=None):
    c, nrm = V(c), V(nrm).normalized()
    ax = V(long).normalized() if long else nrm.orthogonal().normalized()
    lump(b, c + nrm * 0.005, ax * r, r * 0.7, 0.035, bone_, mosscol, nrm, mat=MOSSM, n=10, k=7, bump=0.25)
    sd = nrm.cross(ax)
    for i in range(tufts):
        o = ax * r * (0.5 * (i - (tufts - 1) / 2)) + sd * r * 0.25 * (-1) ** i
        p = c + o + nrm * 0.02
        tip = p + nrm * (0.09 + 0.03 * (i % 2)) + ax * 0.04 * (i - 1) + sd * 0.03 * (-1) ** i
        b.spine(p, tip, 0.016, bone_, c0=MOSS_C, c1=MOSS_L, mat=MOSSM)

def drip(b, p, ln, bone_, r=0.011):
    p = V(p)
    b.tube([p + Z * 0.015, p - Z * ln * 0.5, p - Z * ln * 0.85, p - Z * ln], [r * 1.3, r * 0.7, r * 0.8, r * 1.5], bone_, LIME,
           n=8, k=9, mat=GLOW, capk=1.0)

def creeper(b, xy, r0, r1, bone_, color, lift=0.012, mat=BARKM, k=None):
    """A root or vine lying on the back along the (x, y) polyline."""
    pts = [dp(x, y, lift) for x, y in xy]
    rad = [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))]
    b.tube(pts, rad, bone_, color, n=7, k=k or len(pts) * 4, mat=mat, capk=1.5)

# ------------------------------------------------------------------ abdomen, pronotum, head
def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.5, 0, 0.78), (0.0, 0, 0.78), 'root')
    bone('pro', (0.0, 0, 0.80), (0.5, 0, 0.80), 'body')
    # underside: ribbed sternites
    b.tube([(-1.40, 0, 0.60), (-1.0, 0, 0.56), (-0.4, 0, 0.56), (0.02, 0, 0.58)], [(0.16, 0.10), (0.50, 0.20), (0.56, 0.22), (0.50, 0.20)],
           'body', lambda t, th, co: mix(DK, BRN, 0.35 + 0.4 * sin(t * pi * 6) ** 2), k=26, n=16, e=2.6, mat=BELLYM,
           mod=lambda t, th: 1 + 0.05 * sin(t * pi * 6) ** 2)
    for s in (1, -1):
        b.side = s
        ts = [i / 22 for i in range(23)]
        pts, rad = [], []
        for t in ts:
            a, bb, yc, zc = eprof(t)
            pts.append(V((EX0 + (EX1 - EX0) * t, yc, zc)))
            rad.append((a, bb))

        def ecol(t, th, co):
            c = chit(co)
            c = mix(c, DK, 0.35 * sin(co.y * 26) ** 8 * ss(0.2, 0.9, sin(th)))            # faint lengthwise grooves
            c = mix(c, ORG, ss(0.25, 0.05, abs(sin(th) + 0.12)) * ss(0.0, 0.5, cos(th)) * 0.6)   # rim of the wing cover
            return mix(mix(DK, BRN, 0.3), c, ss(-0.45, -0.2, sin(th)))
        b.tube(pts, rad, 'body', ecol, n=24, e=EE, mod=flat_under, capk=0.5,
               mat=lambda t, th: BELLYM if sin(th) < -0.45 else CHITIN)
    b.side = 1
    # scutellum between the wing covers
    lump(b, sp(-0.08, 0, 0.0), (0.13, 0, 0), 0.10, 0.04, 'body', rim(DK, ORG, 0.5), snorm(-0.08, 0), e=2.6)
    # pronotum
    ts = [i / 12 for i in range(13)]
    pts = [V((PX0 + (PX1 - PX0) * t, 0, lerp_tab(PP, t)[2])) for t in ts]
    rad = [tuple(lerp_tab(PP, t)[:2]) for t in ts]

    def pcol(t, th, co):
        c = mix(chit(co), ORG, ss(0.88, 1.0, t) * 0.5 + ss(0.3, 0.05, abs(sin(th) + 0.1)) * 0.5)
        return mix(mix(DK, BRN, 0.3), c, ss(-0.45, -0.2, sin(th)))
    b.tube(pts, rad, 'pro', pcol, n=28, e=PE, mod=flat_under, capk=0.4, mat=lambda t, th: BELLYM if sin(th) < -0.45 else CHITIN)
    for s in (1, -1):
        b.side = s
        # angular side flange with a pointed corner, and a raised shoulder plate with a bronze rim
        b.tube([(-0.02, 0.64, 0.87), (0.27, 0.78, 0.90), (0.62, 0.56, 0.82)], [(0.13, 0.04), (0.20, 0.05), (0.07, 0.03)], 'pro',
               rim(mix(DK, TEALC, 0.5), ORG, 0.45), up=(0, -0.25, 1), k=11, n=14, e=2.2, bend=-0.15, capk=1.5)
        b.spine((0.24, 0.92, 0.91), (0.14, 1.16, 0.98), 0.08, 'pro', c0=BRN, c1=ORG)
        nr = dn(0.26, 0.27)
        b.tube([dp(0.04, 0.24, 0.0), dp(0.26, 0.29, 0.03), dp(0.48, 0.20, 0.0)], [(0.17, 0.03), (0.24, 0.045), (0.11, 0.025)], 'pro',
               lambda t, th, co: mix(chit(co), ORG, ss(0.6, 0.97, abs(cos(th))) * 0.8), up=nr, k=11, n=14, e=2.8, bend=-0.12, capk=1.4)
        # upright pointed fin at the rear corner of the pronotum
        f0 = dp(0.02, 0.30, -0.02)
        b.tube([f0, f0 + V((-0.07, 0.04, 0.19)), f0 + V((-0.19, 0.10, 0.36))], [(0.16, 0.045), (0.11, 0.04), (0.01, 0.01)], 'pro',
               lambda t, th, co: mix(mix(BRN, DK, 0.3), ORG, ss(0.5, 1.0, abs(cos(th))) * 0.7), up=(1, 0.15, 0.3), k=9, n=10, e=2.0, capk=2.0)
        b.spot(dp(0.27, 0.27, 0.055), nr, 0.085, 'pro')
        b.spot(dp(0.40, 0.14, 0.015), dn(0.40, 0.14), 0.036, 'pro')
        b.spot(dp(0.14, 0.40, 0.015), dn(0.14, 0.40), 0.042, 'pro')
        moss(b, dp(0.12, 0.12, 0.0), dn(0.12, 0.12), 0.14, 'pro', long=(1, 0.3, 0))
        creeper(b, [(-0.02, 0.10), (0.12, 0.22), (0.26, 0.16), (0.42, 0.24)], 0.018, 0.006, 'pro', mix(MOSS_C, BRN, 0.3), mat=MOSSM)
    b.side = 1

H0, H1 = V((0.62, 0, 0.76)), V((1.12, 0, 0.71))

def build_head(b):
    b.side = 1
    bone('head', (0.66, 0, 0.76), (1.12, 0, 0.71), 'pro')

    def hcol(t, th, co):
        return mix(mix(DK, BRN, 0.4), mix(chit(co), DK, 0.25), ss(-0.4, 0.1, sin(th)))
    b.tube([H0, H0.lerp(H1, 0.35), H0.lerp(H1, 0.7), H1], [(0.36, 0.17), (0.48, 0.20), (0.46, 0.17), (0.31, 0.10)], 'head', hcol,
           k=12, n=20, e=3.0, mat=lambda t, th: BELLYM if sin(th) < -0.5 else CHITIN)
    # head shield with a bronze rim, clypeus
    b.tube([(0.68, 0, 0.955), (0.86, 0, 0.955), (1.08, 0, 0.85)], [(0.24, 0.03), (0.37, 0.04), (0.19, 0.025)], 'head',
           lambda t, th, co: mix(mix(TEALC, TEAL_L, 0.3), ORG, ss(0.55, 0.97, abs(cos(th))) * 0.85), k=9, n=16, e=3.0, bend=-0.10, capk=1.5)
    b.blob((1.13, 0, 0.72), (0.06, 0, -0.01), 0.18, 0.06, 'head', mix(BRN, ORG, 0.3), e=3.0)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        b.blob((0.86, 0.465, 0.77), (0.075, 0, 0), 0.05, 0.075, 'head', BLACK, mat=EYE, n=12)
        b.blob((0.86, 0.44, 0.77), (0.095, 0, 0), 0.05, 0.095, 'head', mix(BRN, ORG, 0.3), n=12)
        # mandible: a long flat antler, bowed outward, with teeth on its inner edge and a forked tip
        MB, MT = V((1.04, 0.29, 0.72)), V((2.46, 0.36, 0.70))
        mn = 'mand' + sfx
        bone(mn, MB, MT, 'head', s)
        path = [MB - V((0.08, 0, 0)), V((1.50, 0.80, 0.80)), V((2.08, 0.88, 0.80)), MT]
        rad = [(0.22, 0.15), (0.21, 0.12), (0.14, 0.075), (0.012, 0.012)]

        def mcol(t, th, co):
            c = mix(MAND, MAND_L, ss(0.2, 1.0, sin(th)) * 0.7)
            c = mix(c, DK, ss(0.4, 1.0, cos(th)) * 0.5)
            return mix(mix(DK, c, ss(0.0, 0.12, t)), mix(MAND, DK, 0.4), ss(0.85, 1.0, t))
        b.tube(path, rad, mn, mcol, up=(0, -0.1, 1), k=20, n=14, e=1.8, capk=2.5,
               mat=CHITIN)
        fine, fr = cr(path, 101), cr([V(r) for r in rad], 101)
        for t, ln, r in ((0.20, 0.11, 0.06), (0.36, 0.16, 0.07), (0.53, 0.38, 0.10), (0.68, 0.17, 0.065), (0.80, 0.24, 0.075), (0.89, 0.10, 0.04)):
            i = int(t * 100)
            tg = (fine[i + 1] - fine[i - 1]).normalized()
            inn = -Z.cross(tg)
            p = fine[i] + inn * fr[i][0] * 0.6
            b.spine(p, p + inn * (ln + fr[i][0] * 0.4) + tg * ln * 0.45, r, mn, c0=MAND, c1=MAND_L, mat=CHITIN, mid=p + inn * (ln * 0.5 + fr[i][0] * 0.4) + tg * 0.02)
        b.blob(MB, (0.08, 0, 0), 0.16, 0.13, 'head', mix(BRN, DK, 0.4))
        moss(b, fine[40] + Z * 0.10, (0, 0, 1), 0.12, mn, tufts=3, long=fine[45] - fine[35])
        moss(b, fine[66] + Z * 0.075, (0, 0, 1), 0.08, mn, tufts=2, long=fine[70] - fine[62])
        drip(b, fine[55] - Z * 0.08, 0.14, mn)
        drip(b, fine[30] - Z * 0.11, 0.08, mn, r=0.009)
        # elbowed antenna with a comb club
        P = [V((1.06, 0.20, 0.62)), V((1.20, 0.25, 0.50)), V((1.34, 0.31, 0.36))]
        a1, a2 = 'ant1' + sfx, 'ant2' + sfx
        bone(a1, P[0], P[1], 'head', s); bone(a2, P[1], P[2], a1, s)
        b.tube([P[0], P[1]], [0.026, 0.022], a1, mix(BRN, ORG, 0.3), n=8, k=5, mat=HORN)
        b.blob(P[1], (0, 0, 0.02), 0.028, 0.028, a2, BRN, n=8, k=6)
        b.tube([P[1], P[1].lerp(P[2], 0.6), P[2]], [0.02, 0.022, 0.03], a2,
               lambda t, th, co: mix(BRN, ORG, 0.3 + 0.6 * sin(t * pi * 6) ** 2), n=8, k=25,
               mod=lambda t, th: 0.75 + 0.4 * sin(t * pi * 6) ** 2, mat=HORN, S=0.2)
        for f in (0.72, 0.86, 1.0):
            p = P[1].lerp(P[2], f)
            b.spine(p, p + V((0.07, -0.03, -0.02)), 0.02, a2, c0=ORG, c1=TAN)
        # palps hanging under the mouth
        q = V((1.12, 0.10, 0.66))
        b.tube([q, q + V((0.08, 0.02, -0.10)), q + V((0.06, 0.03, -0.24))], [0.022, 0.02, 0.014], 'head',
               lambda t, th, co: mix(BRN, ORG, 0.3 + 0.6 * sin(t * pi * 4) ** 2), n=8, k=17,
               mod=lambda t, th: 0.75 + 0.4 * sin(t * pi * 4) ** 2, mat=HORN, S=0.2)
    b.side = 1

# ------------------------------------------------------------------ the log mortar and what grows on the back
LP, TILT, LR = V((-0.56, 0, 1.86)), radians(20), 0.34
LA, LU = V((cos(TILT), 0, sin(TILT))), V((-sin(TILT), 0, cos(TILT)))
S0, S1 = -0.60, 0.92   # rear end and muzzle along the log's axis

def lpt(s, u=0.0, v=0.0):
    """A point in the log's frame: s along the axis from the pivot, u toward its top, v to the left."""
    return LP + LA * s + LU * u + V((0, v, 0))

def build_log(b):
    b.side = 1
    bone('log', LP, lpt(1.0), 'body')
    # mark for the game: the centre of the log's mouth, pointing out along the barrel
    bone('fx_muzzle', lpt(S1 + 0.03), lpt(S1 + 0.13), 'log')

    def ridges(t, th):
        w = th * 9 + 2.2 * sin(t * 7)
        return 1 + 0.07 * sin(w) ** 3 + 0.02 * sin(th * 21 + 5 * t) + 0.04 * ss(0.92, 1.0, t) + 0.05 * ss(0.1, 0.0, t)

    def bark(t, th, co):
        w = th * 9 + 2.2 * sin(t * 7)
        c = mix(mix(BARK_D, DK, 0.4), mix(BARK, BARK_L, ss(0.0, 1.0, sin(th)) * 0.6), ss(-0.8, 0.2, sin(w)))
        return mix(c, BARK_D, ss(0.2, -0.9, sin(th)) * 0.45)
    b.tube([lpt(S0), lpt(S1)], [LR, LR], 'log', bark, up=LU, n=36, k=26, e=2.2, mod=ridges, caps=(True, False), capk=0.25, mat=BARKM)
    # a broken outer layer of bark around the rear end
    b.tube([lpt(S0 - 0.03), lpt(S0 + 0.12), lpt(S0 + 0.30)], [LR * 1.10, LR * 1.17, LR * 1.08], 'log',
           lambda t, th, co: mix(BARK_D, BARK, 0.3 + 0.4 * sin(th * 7) ** 2), up=LU, n=28, k=9, e=2.2, mat=BARKM, capk=0.2,
           mod=lambda t, th: 1 + 0.04 * sin(th * 7 + 1) + 0.05 * ss(0.5, 1.0, t) * sin(th * 5))
    b.blob(lpt(S0 - 0.07), LA * 0.03, LR * 0.8, LR * 0.8, 'log', lambda t, th, co: mix(WOOD, BARK, 0.25), up=LU, n=16, mat=BARKM)
    # cut face of the muzzle (pale wood with growth rings) and the glowing hollow behind it
    b.tube([lpt(S1 - 0.005), lpt(S1 + 0.03)], [LR * 1.05, LR * 0.72], 'log',
           lambda t, th, co: mix(mix(BARK, WOOD, ss(0.0, 0.25, t)), BARK, 0.35 * sin(t * pi * 4) ** 2), up=LU, n=36, k=9, e=2.2,
           caps=(False, False), mat=BARKM)
    b.tube([lpt(S1 + 0.03), lpt(S1 - 0.3), lpt(S1 - 0.62)], [LR * 0.72, LR * 0.66, LR * 0.5], 'log',
           lambda t, th, co: mix(mix(mix(L(0.34, 0.20, 0.10), L(0.16, 0.08, 0.04), sin(t * pi * 9) ** 2), L(0.60, 0.26, 0.05), ss(0.25, 0.8, t)),
                                 L(0.95, 0.55, 0.12), ss(0.8, 1.0, t)),
           up=LU, n=36, k=28, e=2.2, caps=(False, True), mat=HOLLOW, mod=lambda t, th: 1 + 0.05 * sin(t * pi * 9) ** 2)
    # twig near the muzzle, a mushroom on top, moss
    b.tube([lpt(0.62, LR * 0.95), lpt(0.72, LR + 0.08), lpt(0.86, LR + 0.13), lpt(0.92, LR + 0.22)], [0.04, 0.03, 0.02, 0.006], 'log',
           lambda t, th, co: mix(BARK, BARK_D, t), n=8, k=11, mat=BARKM, capk=1.5)
    b.tube([lpt(-0.28, LR * 0.95), lpt(-0.28, LR + 0.11)], [0.022, 0.018], 'log', CREAM, n=8, k=4, mat=BARKM)
    lump(b, lpt(-0.28, LR + 0.125), LU * 0.035, 0.065, 0.065, 'log', lambda t, th, co: mix(CREAM, L(0.85, 0.60, 0.30), ss(0.3, 0.9, t)), LA,
         mat=BARKM, n=12)
    moss(b, lpt(0.30, LR * 1.02), LU, 0.13, 'log', tufts=4, long=LA)
    moss(b, lpt(-0.12, LR * 1.02), LU, 0.10, 'log', tufts=3, long=LA)
    for s in (1, -1):
        b.side = s
        # shelf fungus on the flank
        for s_, u_, r in ((0.10, 0.10, 0.17), (0.20, 0.0, 0.13)):
            lump(b, lpt(s_, u_, LR * 0.92), LA * r, r * 0.8, 0.035, 'log',
                 lambda t, th, co: mix(L(0.80, 0.52, 0.22), CREAM, ss(0.55, 1.0, abs(cos(th)))), LU, mat=BARKM, n=14, k=9, e=2.3)
        # a grub, glow spots, drips
        g0 = lpt(0.52, 0.17, LR * 0.83)
        b.tube([g0, g0 + LA * 0.07 + V((0, 0.03, 0.015)), g0 + LA * 0.15], [0.02, 0.036, 0.022], 'log',
               lambda t, th, co: mix(CREAM, L(0.80, 0.62, 0.35), 0.6 * sin(t * pi * 5) ** 2), n=8, k=16, mat=BARKM,
               mod=lambda t, th: 0.85 + 0.2 * abs(sin(t * pi * 5)))
        for s_, ang, r in ((-0.26, 62, 0.036), (-0.14, 40, 0.022), (0.40, 75, 0.026), (0.66, 55, 0.020)):
            n_ = LU * cos(radians(ang)) + V((0, sin(radians(ang)), 0))
            b.spot(lpt(s_) + n_ * LR * 1.03, n_, r, 'log')
        drip(b, lpt(0.02, -LR * 0.86, LR * 0.45), 0.12, 'log')
        drip(b, lpt(0.42, -LR * 0.92, LR * 0.3), 0.07, 'log', r=0.009)
    b.side = 1

def build_cradle(b):
    """Roots that strap the log to the back: a collar around it, a stump under it, a cut knot on each side."""
    b.side = 1
    rootc = lambda t, th, co: mix(BARK_D, BARK, 0.35 + 0.5 * sin(co.x * 40 + co.z * 31) ** 2)
    for s0, w in ((-0.12, 0.05), (0.02, 0.06), (0.15, 0.045)):
        b.tube([lpt(s0 - w), lpt(s0), lpt(s0 + w)], [LR * 1.05, LR * 1.17, LR * 1.05], 'body', rootc, up=LU, n=28, k=7, e=2.2, mat=BARKM,
               mod=lambda t, th: 1 + 0.03 * sin(th * 6 + s0 * 30), caps=(False, False))
    lump(b, (LP.x, 0, LP.z - LR - 0.07), (0.26, 0, 0.03), 0.28, 0.17, 'body', rootc, Z, mat=BARKM, n=16, k=9, bump=0.08)
    b.spot(lpt(0.02, LR * 1.18, 0.0), LU, 0.03, 'body')
    for s in (1, -1):
        b.side = s
        kc = lpt(0.0, -0.03, LR * 1.0)
        b.tube([kc, kc + V((0, 0.10, 0)), kc + V((0, 0.15, 0))], [0.15, 0.125, 0.11], 'body',
               lambda t, th, co: mix(BARK, BARK_D, 0.5 * sin(th * 5) ** 2), n=16, k=7, mat=BARKM, caps=(False, False),
               mod=lambda t, th: 1 + 0.05 * sin(th * 5))
        b.tube([kc + V((0, 0.15, 0)), kc + V((0, 0.165, 0))], [0.11, 0.02], 'body',
               lambda t, th, co: mix(WOOD, BARK, 0.25 + 0.5 * sin(t * pi * 3) ** 2), n=16, k=7, mat=BARKM, capk=0.2)
        # thick roots from the knot down to the wing cover, then thin ones spreading over it
        for (x1, y1), r in (((-0.22, 0.36), 0.075), ((-0.52, 0.40), 0.085), ((-0.74, 0.30), 0.07)):
            foot = dp(x1, y1, 0.0)
            top = kc + V(((x1 * KX - LP.x) * 0.3, 0.06, -0.08))
            b.tube([top, top.lerp(foot, 0.5) + V((0, 0.06, 0.02)), foot], [r * 1.5, r * 1.1, r * 0.75], 'body', rootc, n=9, k=9, mat=BARKM)
        for xy, r in (([(-0.22, 0.36), (-0.10, 0.44), (-0.06, 0.52), (0.0, 0.55)], 0.035),
                      ([(-0.22, 0.36), (-0.20, 0.47), (-0.28, 0.55)], 0.03),
                      ([(-0.52, 0.40), (-0.50, 0.50), (-0.42, 0.57)], 0.04),
                      ([(-0.52, 0.40), (-0.60, 0.49), (-0.66, 0.55)], 0.032),
                      ([(-0.74, 0.30), (-0.86, 0.36), (-0.94, 0.42), (-1.0, 0.40)], 0.034),
                      ([(-0.74, 0.30), (-0.84, 0.22), (-0.96, 0.18)], 0.028),
                      ([(-0.30, 0.14), (-0.16, 0.20), (-0.10, 0.30), (-0.02, 0.34)], 0.03)):
            creeper(b, xy, r * 1.4, 0.010, 'body', rootc)
        creeper(b, [(-0.34, 0.36), (-0.20, 0.52), (-0.02, 0.44), (0.0, 0.30)], 0.016, 0.008, 'body', mix(MOSS_C, BRN, 0.2), mat=MOSSM, lift=0.02)
        # moss cushions, glow spots and bile drips on the wing covers
        for x, y, r, tf in ((-0.36, 0.50, 0.10, 3), (-0.16, 0.26, 0.09, 3), (-0.66, 0.42, 0.08, 2), (-0.90, 0.28, 0.07, 2)):
            moss(b, dp(x, y, 0.0), dn(x, y), r * 1.4, 'body', tufts=tf, long=(1, 0.2, 0))
        for x, y, r in ((-0.30, 0.44, 0.034), (-0.58, 0.52, 0.030), (-0.84, 0.40, 0.026), (-0.12, 0.40, 0.022), (-1.02, 0.22, 0.022)):
            b.spot(dp(x, y, 0.018), dn(x, y), r * 1.5, 'body')
        for x, ln in ((-0.30, 0.14), (-0.62, 0.09)):
            x *= KX
            a, bb, yc, zc = eprof((x - EX0) / (EX1 - EX0))
            drip(b, (x, yc + a * 0.97, zc - 0.06), ln, 'body')
    b.side = 1

# ------------------------------------------------------------------ six walking legs
LEGS = {'1': dict(hip=V((0.38, 0.50, 0.60)), ankle=V((0.95, 1.32, 0.07)), L1=0.58, L2=0.90, lift=0.20, par='pro'),
        '2': dict(hip=V((-0.22, 0.56, 0.58)), ankle=V((-0.26, 1.52, 0.07)), L1=0.58, L2=0.90, lift=0.21, par='body'),
        '3': dict(hip=V((-0.80, 0.52, 0.58)), ankle=V((-1.62, 1.28, 0.07)), L1=0.66, L2=0.98, lift=0.22, par='body')}
TARSUS, TOE_DROP = 0.42, asin(0.05 / 0.42)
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
    bone(fe, H, K, g['par'], s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = {'1': 2.9, '2': 3.0, '3': 3.1}[kind]
    b.tube([(H.x, 0.12, 0.64), H], [0.20, 0.16], g['par'], lambda t, th, co: mix(DK, BRN, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.11, 0.14, 0.14, fe, mix(BRN, ORG, 0.25), up=nrm)

    def fcol(t, th, co):
        up_ = (co - H.lerp(K, t)).normalized().z
        c = mix(mix(DK, BRN, 0.6), mix(TEALC, TEAL_L, 0.3), ss(0.1, 0.9, up_) * (0.5 + 0.5 * sin(t * 9 + 1)))
        return mix(c, mix(BRN, ORG, 0.4), max(ss(0.08, 0.0, t), ss(0.88, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.3, (0.078 * sc, 0.07 * sc)), (0.85, (0.056 * sc, 0.052 * sc)),
                 (1, (0.062 * sc, 0.06 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.4)
    b.blob(K, (K - H).normalized() * 0.05, 0.055 * sc, 0.055 * sc, ti, mix(BRN, ORG, 0.3), up=nrm)
    td = (A - K).normalized()
    back = nrm.cross(td)
    out = V((dirh.x, dirh.y, 0.6)).normalized()
    out = (out - td * out.dot(td)).normalized()
    # tibia: widening toward the ankle, with a row of saw teeth along its outer edge
    tk = [(0, (0.042 * sc, 0.046 * sc)), (0.3, (0.042 * sc, 0.052 * sc)), (0.8, (0.04 * sc, 0.066 * sc)), (0.93, (0.036 * sc, 0.042 * sc)), (1, (0.04 * sc,) * 2)]

    def tcol(t, th, co):
        up_ = (co - K.lerp(A, t)).normalized().dot(out)
        c = mix(mix(DK, BRN, 0.7), TEALC, ss(0.2, 0.9, up_) * ss(0.75, 0.3, t) * 0.8)
        return mix(c, mix(BRN, ORG, 0.3), ss(0.86, 1.0, t))
    b.seg(K, A, tk, 16, ti, tcol, up=out, n=10, e=2.4)
    for t, ln in ((0.25, 0.07), (0.42, 0.09), (0.58, 0.11), (0.74, 0.12)):
        p = K.lerp(A, t) + out * 0.045 * sc
        b.spine(p, p + out * ln * 1.6 + td * 0.12, 0.06, ti, c0=BRN, c1=MAND_L)
    for d_ in (back * 0.5 + nrm, back * 0.5 - nrm):
        p = K.lerp(A, 0.95)
        b.spine(p, p + d_.normalized() * 0.13 + td * 0.10, 0.036, ti, c0=BRN, c1=MAND_L)
    if kind == '2':
        b.spot(H.lerp(K, 0.45) + V((0, 0.02, 0.07 * sc)), (0, 0.3, 1), 0.026, fe)
        drip(b, K - Z * 0.07, 0.10, ti, r=0.009)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.30, 0.092), (0.26, 0.54, 0.086), (0.50, 0.78, 0.078), (0.74, 1.0, 0.07)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(DK, BRN, 0.4 + 0.6 * t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.28), (-1, 0.28), (0, 0.18)):
        b.spine(T - d * 0.02, T + d * ln - Z * 0.03 + sd * sg * 0.14, 0.048, ta, c0=BRN, c1=TAN,
                mid=T + d * ln * 0.45 + Z * 0.06 + sd * sg * 0.06)

def build(b):
    build_body(b)
    build_head(b)
    build_log(b)
    build_cradle(b)
    for s in (1, -1):
        for kind in '123':
            build_leg(b, s, kind)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((-0.12, 0, 0)), (1.72, 1.55), 0.80
CLODS = ['clod1', 'clod2', 'clod3']

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (rougher and higher than the kit's `mound`): a bumpy dome
    of radii rx (along X), ry and height h around the ground point c with a ragged outline, covered with `clumps`
    half-sunk clods of three tones between the relative radii `ring`, small ones at the rim. World units; k as in
    `mound`. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the height is the
    second value."""
    import random
    rng = random.Random(seed)
    c = V(c)
    unitkit.bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), "root")
    earth, light, dark = mats
    prof = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)

    def height(r):   # of the dome at relative radius r
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h if r < 0.5 else 0.0
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(min(r, 1.0)) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def build_burrow(b):
    """The heap of earth the beetle lies under and three clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH)
        clods(b, CLODS, MOUND_C, 1.45, 0.10, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 20, 24
STRIDE, DUTY = 0.44, 0.58
# alternating tripods: front and hind of one side step with the middle leg of the other
PHASE = {('1', 1): 0.0, ('2', -1): 0.04, ('3', 1): 0.08, ('1', -1): 0.5, ('2', 1): 0.54, ('3', -1): 0.58}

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
    yaw = radians(1.8) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(1.8) * sin(w + 0.5)) @ Ry(radians(0.8) * sin(2 * w)),
                 (0, 0.012 * sin(w), 0.016 * cos(2 * w + 0.6))),
        'pro': (Rz(-0.8 * yaw) @ Ry(radians(1.2) * sin(2 * w - 0.6)),),
        'head': (Rz(-0.6 * yaw) @ Ry(radians(2.0) * sin(2 * w - 1.2)),),
        # the heavy log lags behind the body's sway
        'log': (Rx(-radians(2.2) * sin(w - 0.4)) @ Ry(radians(1.6) * sin(2 * w - 1.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['ant1' + sfx] = (Ry(radians(6) * sin(w - 1.0 + o)),)
        fk['ant2' + sfx] = (Ry(radians(9) * sin(w - 1.8 + o)) @ Rz(s * radians(5) * sin(w - 0.6 + o)),)
        fk['mand' + sfx] = (Rz(s * radians(2.5) * (0.5 + 0.5 * sin(2 * w + 0.5))),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

FIRE = 10   # pose frame at which the bile ball leaves the muzzle

def attack(f):
    """Corrosive Bile: the body dips with the nose rising (frames 0-7), heaves up and forward (7-10) and the log
    throws the ball at 10; the log kicks back in its cradle and the body is pushed down (10-12), settle to rest at 24."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    slide = c([(6, -0.12, 's'), (FIRE, 0.14, 'i'), (12, -0.24, 'i'), (18, 0.02, 's')])
    fk = {
        'body': (Ry(d(c([(6, 4, 's'), (FIRE, -11, 'i'), (12, -2, 'o'), (16, 1.5, 's')]))),
                 (c([(7, -0.06, 's'), (FIRE, 0.07, 'i'), (12, -0.09, 'o'), (17, 0.01, 's')]), 0,
                  c([(6, -0.22, 's'), (FIRE, 0.05, 'i'), (12, -0.12, 'o'), (17, 0.015, 's')]))),
        'pro': (Ry(d(c([(7, 5, 's'), (FIRE, -4, 'i'), (13, 3, 'o')]))),),
        'head': (Ry(d(c([(7, 8, 's'), (FIRE, -8, 'i'), (13, 5, 'o'), (18, -1, 's')]))),),
        'log': (Ry(d(c([(6, 7, 's'), (FIRE, -10, 'i'), (12, -1, 'o'), (16, 2, 's')]))), tuple(LA * slide)),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['ant1' + sfx] = (Ry(d(c([(7, 12, 's'), (11, -16, 'i'), (16, 5, 's')], 1.0))),)
        fk['ant2' + sfx] = (Ry(d(c([(7, 16, 's'), (11, -22, 'i'), (16, 8, 's')], 2.0))),)
        fk['mand' + sfx] = (Rz(s * d(c([(7, 10, 's'), (FIRE, 22, 'i'), (13, -3, 'o'), (18, 1, 's')]))),)
    scales = {'log': 1 + c([(8, 0.0, 's'), (FIRE, 0.14, 'i'), (12, -0.08, 'o'), (15, 0.02, 's')])}
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
RIGNAME = 'mortar_stagRig'
BALL_V, BALL_G, BALL_LIFE = 0.36, 0.014, 9.0   # units per frame along the barrel, drop per frame squared, frames in flight
_shot = {}

def muzzle(frame=None):
    """Muzzle centre and barrel direction in world space at a scene frame (default: the current one)."""
    if frame is not None:
        bpy.context.scene.frame_set(int(frame), subframe=frame - int(frame))
    pb = bpy.data.objects[RIGNAME].pose.bones['log']
    ax = (pb.tail - pb.head).normalized()
    return pb.head + ax * (S1 + 0.02) * pb.scale.y, ax

def ball(frame):
    """Centre and velocity of the bile ball at a scene frame (it leaves the muzzle at scene frame FIRE + 1)."""
    if not _shot:
        _shot['m'], _shot['ax'] = [x.copy() for x in muzzle(FIRE + 1)]
    t = max(frame - (FIRE + 1), 0.0)
    return _shot['m'] + _shot['ax'] * BALL_V * t - Z * 0.5 * BALL_G * t * t, _shot['ax'] * BALL_V - Z * BALL_G * t

def tail_seg(side):
    def seg(frame):
        p, v = ball(frame)
        n = V((0, 1, 0)) if abs(side) == 2 else v.normalized().cross(V((0, 1, 0)))
        return p + n * (0.11 if side > 0 else -0.11), p
    return seg

def burst_seg(i, n=8):
    def seg(frame):
        ball(frame)
        m, ax = _shot['m'], _shot['ax']
        a = 2 * pi * i / n
        rad = ax.cross(V((0, 1, 0))).normalized() * cos(a) + V((0, 1, 0)) * sin(a)
        r = 0.10 + 0.55 * ss(FIRE + 1, FIRE + 4, frame)
        d = (rad + ax * 0.55).normalized()
        return m + d * r * 0.45, m + d * r
    return seg

def fx_with_ball(arm, spec):
    """The kit's trails, plus the bile ball itself: it swells in the muzzle during the heave, then flies off."""
    coll = _kit_build_fx(arm, spec)
    sc = bpy.context.scene
    me = bpy.data.meshes.new('FxBileBall')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.to_mesh(me); bm.free()
    for p in me.polygons:
        p.use_smooth = True
    m = bpy.data.materials.new('FxBile'); m.use_nodes = True
    nt = m.node_tree
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*BILE, 1); em.inputs['Strength'].default_value = 5
    nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
    me.materials.append(m)
    o = bpy.data.objects.new('FxBileBall', me)
    o.visible_shadow = False
    coll.objects.link(o)
    ball(FIRE + 1)
    keys = []
    for fr in range(FIRE - 3, FIRE + 1):          # charging inside the barrel
        mz, ax = muzzle(fr)
        keys.append((fr, mz - ax * 0.16, 0.05 + 0.10 * (fr - (FIRE - 3)) / 3))
    for i in range(int(BALL_LIFE) + 1):
        keys.append((FIRE + 1 + i, ball(FIRE + 1 + i)[0], 0.16 - 0.004 * i))
    keys = [(FIRE - 4, keys[0][1], 0.0)] + keys + [(keys[-1][0] + 1, keys[-1][1], 0.0)]
    for fr, p, r in keys:
        o.location = p
        o.scale = (r, r, r)
        o.keyframe_insert('location', frame=fr)
        o.keyframe_insert('scale', frame=fr)
    return coll

_kit_build_fx = unitkit.build_fx
unitkit.build_fx = fx_with_ball

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one would also bloom the orange hollow of the
    log and the pale cut wood, in the attack clip only (same remedy as nectar_worker)."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

# ------------------------------------------------------------------ Idle and Cast (default state)
IDLE_FRAMES, CAST_FRAMES, CFIRE = 48, 32, 11
SFX = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Breathing loop from and to the rest pose: the body rises a little, the head turns slowly, the antennae feel
    about, the mandibles open and close once and the log rocks in its cradle."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.6) * sin(w)), (0, 0, 0.014 * sin(w))),
          'pro': (Ry(d(0.8) * osc(w, 0.5)),),
          'head': (Rz(d(2.5) * sin(w)) @ Ry(d(1.5) * osc(w, 0.9)),),
          'log': (Rx(d(1.3) * osc(w, 0.7)) @ Ry(d(1.0) * osc(w, 1.2)), (0, 0, 0))}
    for s, sfx in SFX:
        o = 0.0 if s > 0 else 1.1
        fk['ant1' + sfx] = (Ry(d(6) * osc(w, 0.4 + o)),)
        fk['ant2' + sfx] = (Ry(d(9) * osc(2 * w, 1.0 + o)) @ Rz(s * d(5) * osc(w, o)),)
        fk['mand' + sfx] = (Rz(s * d(5.5) * (0.5 - 0.5 * cos(w))),)
    return fk, planted, {'log': 1.0}

def cast(f):
    """Bile Mortar, a high lob: the beetle squats on its hind legs with the nose rising and the mandibles spread
    while the log is raised steeply and swells (frames 0-9), throws the ball up at 11, is rammed down into the
    crouch by the recoil (11-14) and settles to rest at 32."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    slide = c([(8, 0.15, 's'), (CFIRE, 0.22, 'i'), (13, -0.10, 'i'), (20, 0.10, 's')])
    fk = {
        'body': (Ry(d(c([(8, -13, 's'), (CFIRE, -15, 's'), (14, -9, 'o'), (20, -11, 's')]))),
                 (c([(8, -0.10, 's'), (CFIRE, -0.07, 's'), (14, -0.13, 'o'), (20, -0.06, 's')]), 0,
                  c([(8, -0.09, 's'), (CFIRE, -0.04, 'i'), (14, -0.20, 'o'), (20, -0.05, 's')]))),
        'pro': (Ry(d(c([(8, -4, 's'), (CFIRE, -5, 's'), (14, 3, 'o'), (21, -1, 's')]))),),
        'head': (Ry(d(c([(8, -7, 's'), (CFIRE, -9, 's'), (14, 6, 'o'), (21, -2, 's')]))),),
        'log': (Ry(d(c([(8, -22, 's'), (CFIRE, -25, 's'), (14, -17, 'o'), (20, -20, 's')]))), tuple(LA * slide)),
    }
    for s, sfx in SFX:
        fk['ant1' + sfx] = (Ry(d(c([(8, -14, 's'), (13, 12, 'i'), (19, -4, 's')], 1.0))),)
        fk['ant2' + sfx] = (Ry(d(c([(8, -18, 's'), (13, 18, 'i'), (19, -6, 's')], 2.0))),)
        fk['mand' + sfx] = (Rz(s * d(c([(8, 16, 's'), (CFIRE, 20, 's'), (14, 4, 'o'), (20, 9, 's')]))),)
    scales = {'log': 1 + c([(6, 0.0, 's'), (9, -0.07, 's'), (CFIRE, 0.16, 'i'), (13, -0.08, 'o'), (17, 0.02, 's')])}
    return fk, planted, scales

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower and a little nose down, the feet are
# pulled in and down and the head and mandibles are tucked: only the log lies on the heap of earth.
SINK, NOSE = 1.20, 4.0
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES, BFIRE = 36, 30, 48, 24, 8
CLOD_FROM = [MOUND_C + V((0.55 * cos(a), 0.45 * sin(a), 0.15)) for a in (1.2, 3.3, 5.2)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, logp=0.0, logr=0.0, slide=0.0, swell=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes legs and mandibles
    dig with phase w; lift, yaw, pitch and roll (degrees) move the body on top; logp, logr (degrees), slide (along
    the barrel) and swell move the log in its cradle."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (0, 0, lift - SINK * u)),
          'pro': (Ry(d(5 * u + 3 * churn * sin(w))),),
          'head': (Ry(d(12 * u + 5 * churn * sin(w + 1.0))),),
          'log': (Rx(d(logr)) @ Ry(d(logp)), tuple(LA * slide))}
    for s, sfx in SFX:
        o = 0.0 if s > 0 else pi
        fk['mand' + sfx] = (Rz(s * d(-12 * u + 12 * churn * sin(w + o))),)
        fk['ant1' + sfx] = (Ry(d(-20 * u + 10 * churn * sin(w + o))),)
        fk['ant2' + sfx] = (Ry(d(-25 * u + 14 * churn * sin(w + o - 0.8))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.40 * u   # the feet fold in under the body
        off = V((pull.x, pull.y, -1.08 * u)) + churn * V((0.13 * sin(ph), 0, 0.13 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {'log': 1.0 + swell}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the beetle braces, digs with churning legs and mandibles and sinks, shaking, the log
    rocking on its back, while the heap grows and three clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, curve([(0, 0, 's'), (4, 0.06, 's'), (11, 0, 's')], f),
                                yaw=3.5 * churn * sin(2 * pi * f / 5), roll=2.5 * churn * sin(2 * pi * f / 7),
                                logp=4.0 * churn * sin(2 * pi * f / 6 - 1.0), logr=3.0 * churn * sin(2 * pi * f / 7 - 1.2))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (25, 1.10, 'o'), (ENTER_FRAMES, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 6 * i, 9, CLOD_FROM[i], apex=0.8 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the heap heaves slowly with the buried body and the log rocks on it."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.015 * sin(w), pitch=0.6 * sin(w), logp=1.4 * osc(w, 0.8), logr=1.8 * osc(w, 1.6),
                                swell=0.012 * osc(2 * w, 0.6))
    earth(fk, scales, 1.0, 1.0 + 0.035 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the log sags into the heap and swells, kicks up and spits the bile ball at 8,
    recoils into the earth so that the heap jolts and two clods jump, and settles."""
    fk, foot, scales = burrowed(1.0, lift=bc([(5, -0.03, 's'), (BFIRE, 0.06, 'i'), (10, -0.06, 'o'), (16, 0.01, 's')], f),
                                pitch=bc([(5, 1.5, 's'), (BFIRE, -3, 'i'), (11, 1, 'o')], f),
                                logp=bc([(5, 5, 's'), (BFIRE, -10, 'i'), (11, -2, 'o'), (16, 1.5, 's')], f),
                                slide=bc([(5, -0.05, 's'), (BFIRE, 0.12, 'i'), (10, -0.20, 'i'), (17, 0.015, 's')], f),
                                swell=bc([(6, -0.05, 's'), (BFIRE, 0.14, 'i'), (10, -0.07, 'o'), (14, 0.02, 's')], f))
    earth(fk, scales, 1.0 + bc([(BFIRE + 1, 0.05, 'i'), (13, 0.015, 'o')], f),
          1.0 + bc([(5, -0.05, 's'), (BFIRE + 1, 0.22, 'i'), (13, 0.04, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BFIRE + 0.5 + i if i in (0, 2) else -99, 8, CLOD_FROM[i], apex=0.45)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap swells and bursts, the beetle pushes itself up with churning legs and shakes
    the earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.05, 's'), (18, 0.08, 's'), (25, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.0 * shake * sin(2 * pi * f / 4),
                                roll=2.0 * shake * sin(2 * pi * f / 5),
                                logp=4.0 * shake * sin(2 * pi * f / 5 - 1.0), logr=3.5 * shake * sin(2 * pi * f / 4 - 1.2))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2 * i, 9, CLOD_FROM[i], apex=0.9 - 0.15 * (i % 2))
    return fk, foot, scales

# ------------------------------------------------------------------ the bile ball of Cast and BurrowedAttack
class Shot:
    """A bile ball that leaves the muzzle at pose frame `fire` of `clip` (the Attack's ball stays as it was)."""
    def __init__(self, clip, fire, v=BALL_V, g=BALL_G, life=BALL_LIFE):
        self.clip, self.fire, self.v, self.g, self.life, self.s = clip, fire, v, g, life, None

    def ball(self, frame):
        if self.s is None:
            self.s = [x.copy() for x in muzzle(self.fire + 1)]
        m, ax = self.s
        t = max(frame - (self.fire + 1), 0.0)
        return m + ax * self.v * t - Z * 0.5 * self.g * t * t, ax * self.v - Z * self.g * t

    def tail(self, side):
        def seg(frame):
            p, v = self.ball(frame)
            n = V((0, 1, 0)) if abs(side) == 2 else v.normalized().cross(V((0, 1, 0)))
            return p + n * (0.11 if side > 0 else -0.11), p
        return seg

    def burst(self, i, n=8):
        def seg(frame):
            self.ball(frame)
            m, ax = self.s
            a = 2 * pi * i / n
            rad = ax.cross(V((0, 1, 0))).normalized() * cos(a) + V((0, 1, 0)) * sin(a)
            r = 0.10 + 0.55 * ss(self.fire + 1, self.fire + 4, frame)
            d = (rad + ax * 0.55).normalized()
            return m + d * r * 0.45, m + d * r
        return seg

    def spec(self):
        w0, w1 = self.fire + 1, self.fire + 1 + self.life
        return dict(clip=self.clip, color=BILE, shot=self,
                    trails=[dict(seg=self.tail(sd), window=(w0, w1), reach=1.0, fade=6.0, sparks=0.05 if sd == 1 else 0) for sd in (1, -1, 2, -2)]
                           + [dict(seg=self.burst(i), window=(w0, w0 + 3.5), reach=1.0, fade=4.0, sparks=0.03) for i in range(8)])

    def add_ball(self, coll):
        me = bpy.data.meshes.new('FxBileBall')
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0); bm.to_mesh(me); bm.free()
        for p in me.polygons:
            p.use_smooth = True
        me.materials.append(bpy.data.materials['FxBile'])
        o = bpy.data.objects.new('FxBileBall', me)
        o.visible_shadow = False
        coll.objects.link(o)
        self.ball(self.fire + 1)
        keys = []
        for fr in range(self.fire - 3, self.fire + 1):          # charging inside the barrel
            mz, ax = muzzle(fr)
            keys.append((fr, mz - ax * 0.16, 0.05 + 0.10 * (fr - (self.fire - 3)) / 3))
        for i in range(int(self.life) + 1):
            keys.append((self.fire + 1 + i, self.ball(self.fire + 1 + i)[0], 0.16 - 0.004 * i))
        keys = [(self.fire - 4, keys[0][1], 0.0)] + keys + [(keys[-1][0] + 1, keys[-1][1], 0.0)]
        for fr, p, r in keys:
            o.location = p
            o.scale = (r, r, r)
            o.keyframe_insert('location', frame=fr)
            o.keyframe_insert('scale', frame=fr)

def fx_any(arm, spec):
    """The Attack's effect as before; an effect with a `shot` gets the kit's trails and that shot's ball."""
    if 'shot' not in spec:
        return fx_with_ball(arm, spec)
    coll = _kit_build_fx(arm, spec)
    spec['shot'].add_ball(coll)
    return coll

unitkit.build_fx = fx_any
CFX = Shot('Cast', CFIRE, v=0.40, life=12.0).spec()
BFX = Shot('BurrowedAttack', BFIRE).spec()

W0, W1 = FIRE + 1, FIRE + 1 + BALL_LIFE
UNIT = dict(
    slug='mortar_stag',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/mortar_stag_idle.png',
    describe='a giant stag beetle with huge toothed mandibles carrying a hollow mossy tree log as a mortar barrel on its back',
    paint_style='glossy dark brown and iridescent teal-green chitin plates with orange-bronze streaks and rims, moss tufts, brown roots and vines gripping the wing covers, a hollow brown bark log with a pale cut-wood rim with growth rings and a dark hollow inside, shelf mushrooms, glowing lime bile spots and drips, reddish-brown toothed mandibles.',
    build=build,
    frame=((0.12, 0, 1.0), 3.8),
    materials=MATS,
    limb_bones=('l1', 'l2', 'l3'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(cast)),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=BILE,
            trails=[dict(seg=tail_seg(sd), window=(W0, W1), reach=1.0, fade=6.0, sparks=0.05 if sd == 1 else 0) for sd in (1, -1, 2, -2)]
                   + [dict(seg=burst_seg(i), window=(W0, W0 + 3.5), reach=1.0, fade=4.0, sparks=0.03) for i in range(8)]),
        CFX, BFX],
)
run(UNIT, __file__)
