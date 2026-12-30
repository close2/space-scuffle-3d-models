"""Caustic Nursery Dome (sylvan_swarm acid nursery, footprint 3 x 3 cells = 3 x 3 m, about 1.3 m tall): a dome heap
of big olive-green acid eggs (one lobed skin: the union of egg spheres round a core) bound by a web of thick roots
that run in the seams between the eggs. Thorns stand on the root junctions, ribs of dark chitin slabs climb the
dome from the ground, a crown of slabs and two chitin horns sits on top, small green sacs glow in the gaps, two
pairs of amber insect wings stick out near the top, and at the front right a dark cave with a chitin hood and horn
claws opens onto glowing acid. Roots sprawl over the ground to the footprint's edge. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/caustic_nursery_dome stills clip=Idle clip=Construct

Everything is modelled in the artwork's frame (x = picture right, y = away from the game camera, angles in degrees
from picture right, elevations in degrees above the ground as seen from the dome's centre) and turned 30 degrees
about the vertical by the builder, so that the game camera sees the cave and the tall front rib as the artwork
does. The flanks differ, hence the added 'left' paint view.
Idle: the dome breathes, every egg swells and sinks at its own pace, sacs and the cave's glow pulse, wings twitch.
Construct: ground roots creep out, the heap swells out of the ground egg by egg, roots climb and weave the web,
chitin ribs slide out, thorns, sacs and the cave's claws grow, the wings unfold and slime runs last."""
import sys, os, random
from math import exp, log
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
BARK = L(0.36, 0.23, 0.13); BARK_L = L(0.52, 0.37, 0.22); BARK_D = L(0.16, 0.10, 0.06)
EGG = L(0.44, 0.54, 0.13); EGG_L = L(0.66, 0.74, 0.26); EGG_D = L(0.17, 0.26, 0.06); VEIN = L(0.70, 0.52, 0.12)
SEAM = L(0.10, 0.09, 0.04); CAVE = L(0.04, 0.06, 0.02); CAVE_G = L(0.22, 0.42, 0.06)
CH = L(0.13, 0.19, 0.22); CH_D = L(0.06, 0.07, 0.10); CH_TEAL = L(0.09, 0.30, 0.27); CH_PUR = L(0.21, 0.15, 0.25)
CH_RIM = L(0.62, 0.36, 0.12)
HORN = L(0.80, 0.56, 0.24); HORN_D = L(0.34, 0.19, 0.08)
WING = L(0.92, 0.72, 0.36); WING_D = L(0.52, 0.30, 0.10)
CLUTCH = L(0.66, 0.62, 0.22); CLUTCH_D = L(0.28, 0.27, 0.08)
SAC_D = L(0.03, 0.22, 0.03); SAC_M = L(0.24, 0.70, 0.10); SAC_L = L(0.72, 0.98, 0.40)
SLIME_D = L(0.26, 0.48, 0.04); SLIME_L = L(0.62, 0.90, 0.14)
WOOD, EGGM, CHITIN, HORNM, WINGM, SAC, SLIMEM = range(7)
MATS = [
    dict(name='Wood', rough=0.9, coat=0.0),
    dict(name='Egg', rough=0.5, coat=0.25),
    dict(name='Chitin', rough=0.62, coat=0.1),
    dict(name='Horn', rough=0.5, coat=0.2),
    dict(name='Wing', rough=0.4, coat=0.3),
    dict(name='Sac', emit=0.32, rough=0.2, coat=1.0, paint=False),       # tones from vertex colours
    dict(name='Slime', emit=0.12, rough=0.08, coat=1.0, paint=False),
]
D = pi / 180
TURN = Rz(30 * D)                      # artwork frame -> world
LIM = 1.5                              # half the footprint

def uni(s): return (s, s, s)
def AP(r, A, z): return P(r, A * D, z)
def dirv(A, el): return V((cos(el * D) * cos(A * D), cos(el * D) * sin(A * D), sin(el * D)))
def rad(A): return V((cos(A * D), sin(A * D), 0))
def adiff(a, b): return (a - b + 180) % 360 - 180

def sq(A):
    """How far the footprint square reaches at artwork angle A, relative to its half width (1 .. 1.41)."""
    w = (A + 30) * D
    return 1 / max(abs(cos(w)), abs(sin(w)))

# ------------------------------------------------------------------ the heap of eggs
_r = random.Random(7)
PH = [_r.uniform(0, 2 * pi) for _ in range(8)]
CAVE_A, CAVE_W, CAVE_EL = 302.0, 17.0, 30.0
RINGS = [(13, 9, 0.40, 22), (38, 8, 0.375, 0), (62, 5, 0.37, 54)]            # (elevation, eggs, radius, first azimuth), from the ground up
RINGA = [[a0 + 360 / k * i + _r.uniform(-4, 4) for i in range(k)] for el, k, r, a0 in RINGS]
EGGS = [(250.0, 83.0, 0.37)]                                                 # (azimuth, elevation, radius)
for (el, k, r, a0), az in zip(RINGS, RINGA):
    EGGS += [(a, el + _r.uniform(-3, 3), r * _r.uniform(0.93, 1.07)) for a in az if el > 20 or abs(adiff(a, CAVE_A)) > 12]
GAPS = [[az[i] + ((az[(i + 1) % len(az)] - az[i]) % 360) / 2 for i in range(len(az))] for az in RINGA]   # the seams between neighbours
GAP2 = GAPS[0]
SEAMS = [25.5, 50.0, 74.0]                                                   # the seams above each ring

def Rb(el):
    """The heap's nominal radius at elevation el: taller than a hemisphere."""
    return 1.15 + 0.17 * sin(el * D) ** 2

EGGC = [(dirv(a, el) * (Rb(el) - 0.60 * r), r) for a, el, r in EGGS]

def Rfun(A, el):
    """(radius, index of the egg that makes it, how far that egg stands out of the core) in direction (A, el)."""
    d = dirv(A, el)
    a, e = A * D, el * D
    core = Rb(el) - 0.10 + 0.022 * sin(3 * a + PH[0]) * sin(4 * e + PH[1]) + 0.014 * sin(7 * a + PH[2]) * sin(6 * e + PH[3])
    acc, best, bt = 1.0, -1, -1.0
    for i, (c, r) in enumerate(EGGC):
        bq = d.dot(c)
        disc = bq * bq - c.length_squared + r * r
        if disc > 0:
            t = bq + sqrt(disc) - core
            acc += exp(45 * t)
            if t > bt:
                best, bt = i, t
    rr = core + log(acc) / 45
    f = ss(CAVE_W, CAVE_W - 8, abs(adiff(A, CAVE_A))) * ss(CAVE_EL, CAVE_EL - 9, el)   # the cave: a dent
    return rr * (1 - 0.27 * f), best, bt

def surf(A, el):
    p = dirv(A, el) * Rfun(A, el)[0]
    return V((p.x, p.y, max(p.z, 0.0)))

def nrm(A, el):
    if el > 85:
        return V((0, 0, 1))
    e = 1.5
    n = (surf(A + e, el) - surf(A - e, el)).cross(surf(A, el + e) - surf(A, max(el - e, 0)))
    return n.normalized() if n.length > 1e-9 else dirv(A, el)

def on(A, el, off=0.0):
    return surf(A, el) + nrm(A, el) * off

def settle(A, el, steps=4, st=1.5):
    """Rolls a point into the nearest seam between eggs (a few steps downhill on the radius)."""
    if abs(adiff(A, CAVE_A)) < 26 and el < CAVE_EL + 2:
        return A, el
    for _ in range(steps):
        best = (Rfun(A, el)[0] - Rb(el), A, el)
        for da in (-st, 0, st):
            for de in (-st * 0.6, 0, st * 0.6):
                e2 = max(1.0, min(86.0, el + de))
                c = (Rfun(A + da / max(cos(e2 * D), 0.3), e2)[0] - Rb(e2), A + da / max(cos(e2 * D), 0.3), e2)
                if c[0] < best[0] - 1e-4:
                    best = c
        if best[1] == A and best[2] == el:
            break
        A, el = best[1], best[2]
    return A, el

def R0(A):
    return Rfun(A, 0.0)[0]

# ------------------------------------------------------------------ where things sit
# ribs of chitin slabs: (azimuth, el of the foot, el of the top, segments, half width, sac at the foot?)
RIBS = [(GAP2[5] - 1, 4, 52, 5, 0.165, True), (GAP2[4] + 2, 4, 44, 5, 0.15, True), (GAP2[6] - 5, 3, 25, 3, 0.14, True),
        (GAP2[7] + 6, 3, 27, 3, 0.15, True), (GAP2[8] + 2, 4, 44, 4, 0.15, False), (GAP2[2], 4, 40, 4, 0.15, False),
        (GAP2[0] + 2, 4, 30, 3, 0.14, False)]
# clusters of glowing sacs in the gaps: (azimuth, elevation, biggest radius, count)
SACS = [(232, 27, 0.065, 3), (268, 26, 0.055, 3), (290, 50, 0.060, 3), (250, 52, 0.050, 3), (318, 44, 0.055, 2), (338, 27, 0.065, 3),
        (205, 12, 0.065, 2), (262, 4, 0.060, 3), (20, 50, 0.060, 3), (62, 26, 0.065, 2), (105, 50, 0.060, 3), (148, 26, 0.065, 3),
        (182, 50, 0.055, 2), (95, 74, 0.050, 2), (178, 4, 0.11, 2), (352, 4, 0.11, 2), (40, 6, 0.08, 2), (130, 5, 0.08, 2)]
CLUTCHES = [(248, 40, 0.042), (246, 22, 0.045), (286, 3, 0.048), (70, 24, 0.042)]         # heaps of small yellow eggs
# wings: (azimuth, elevation of the root, direction in the artwork frame, length, half width)
WINGS = [(212, 57, (-1.0, -0.25, 0.30), 0.56, 0.115), (216, 53, (-0.9, -0.50, -0.02), 0.44, 0.095),
         (28, 70, (0.50, 0.25, 0.82), 0.50, 0.105), (24, 66, (0.92, 0.10, 0.34), 0.42, 0.090)]
DRIPS = [(262, 29, 0.20, 0.026), (236, 27, 0.14, 0.022), (326, 31, 0.17, 0.024), (196, 29, 0.13, 0.020)]

def sector(A): return int(((A % 360) + 22.5) // 45) % 8
def quadrant(A): return int((A % 360) // 90)

# ------------------------------------------------------------------ bones (given in the artwork frame)
def abone(name, head, tail, parent):
    bone(name, TURN @ V(head), TURN @ V(tail), parent)

abone('root', (0, 0, 0), (0, 0, 0.1), None)
abone('body', (0, 0, 0), (0, 0, 0.3), 'root')
for i, (c, r) in enumerate(EGGC):
    abone('egg%d' % i, c, c + c.normalized() * 0.2, 'body')
for i in range(8):
    abone('gr%d' % i, AP(1.05, 45 * i, 0.05), AP(1.25, 45 * i, 0.05), 'body')        # ground roots
for i, g in enumerate(GAP2):
    abone('rt%d' % i, AP(1.0, g, 0.04), AP(1.0, g, 0.24), 'body')                    # trunks climbing the dome
for i in range(4):
    abone('hp%d' % i, dirv(45 + 90 * i, 35) * 0.5, dirv(45 + 90 * i, 35) * 0.7, 'body')   # the hoops of the web
    abone('th%d' % i, dirv(45 + 90 * i, 35) * 0.55, dirv(45 + 90 * i, 35) * 0.75, 'body') # thorns
for i, rb in enumerate(RIBS):
    h = dirv(rb[0], 12) * 0.85
    abone('pl%d' % i, h, h + rad(rb[0]) * 0.2, 'body')
abone('crown', (0, 0, 0.8), (0, 0, 1.0), 'body')
abone('cave', dirv(CAVE_A, 22) * 0.8, dirv(CAVE_A, 22) * 1.0, 'body')
abone('glow', dirv(CAVE_A, 6) * 0.7, dirv(CAVE_A, 6) * 0.9, 'body')
for i, (A, el, r, k) in enumerate(SACS):
    abone('sac%d' % i, on(A, el, -0.05), on(A, el, 0.10), 'body')
for i, (A, el, r) in enumerate(CLUTCHES):
    abone('cl%d' % i, on(A, el, -0.04), on(A, el, 0.10), 'body')
for i, (A, el, dr, ln, w) in enumerate(WINGS):
    abone('wing%d' % i, on(A, el, 0.03), on(A, el, 0.03) + V(dr).normalized() * ln, 'body')
for i, (A, el, ln, r) in enumerate(DRIPS):
    abone('drip%d' % i, on(A, el, 0.05), on(A, el, 0.05) - Z * 0.1, 'body')
abone('slime', (0, 0, 0), (0, 0, 0.1), 'root')

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def root(b, ctrl, r0, r1, bone_, tone, n=7, lift=0.38, hold=2.2, k=None):
    """A tapering root through ctrl: ('s', azimuth, elevation) lies on the heap, ('g', azimuth, radius) on the
    ground. The thickness holds until late in the taper."""
    m = len(ctrl)
    pts, rr = [], []
    for i, c in enumerate(ctrl):
        r = r0 + (r1 - r0) * (i / (m - 1)) ** hold
        pts.append(on(c[1], c[2], r * lift) if c[0] == 's' else AP(c[2], c[1], r * 0.75))
        rr.append(r * (1 + 0.16 * sin(4.3 * i + tone * 9)))
    c0, c1 = mix(BARK_D, BARK, 0.3 + 0.7 * tone), mix(BARK, BARK_L, 0.3 + 0.7 * tone)
    def col(t, th, co):
        lit = ss(-0.3, 0.9, sin(th)) * (0.55 + 0.45 * sin(23 * t + tone * 40))
        return mix(mix(c0, BARK_D, 0.6 * ss(0.18, 0.0, co.z)), c1, lit)
    b.tube(pts, rr, bone_, col, n=n, k=k or 2 * m + 2, capk=1.2, mat=WOOD,
           mod=lambda t, th: 1 + 0.10 * sin(3 * th + 9 * t + tone * 20))

def slab(b, c, s, u, n, w, h, bone_, base, thick=0.032, flare=0.035, ridge=0.024, rim=0.0):
    """A thin, nearly flat, faceted chitin slab with a ridge: c is the middle of its lower edge, s its width axis,
    u its length axis (toward the point), n its outward normal; the lower edge stands off by `flare`."""
    out = [(-0.80 * w, 0.0), (0.80 * w, 0.0), (w, 0.52 * h), (0.0, h), (-w, 0.52 * h)]
    rid = [(0.0, 0.03 * h), (0.0, 0.62 * h)]
    def pos(x, y, z): return c + s * x + u * y + n * z
    def zt(y): return thick + flare * (1 - y / h) ** 1.5 - 0.5 * thick * ss(0.7, 1.0, y / h)
    ox, oy = 1.25 * w, 0.2 * h
    b.charts.append([2.5 * w, 1.4 * h, []])
    edge_c, top_c = mix(CH_D, base, 0.45), mix(base, CH_TEAL, 0.25)
    vo = [b.vert(pos(x, y, zt(y)), mix(edge_c, CH_RIM, rim * (0.4 + 0.6 * (y / h))), bone_, y / h) for x, y in out]
    vr = [b.vert(pos(x, y, zt(y) + ridge), mix(top_c, CH_RIM, rim), bone_, y / h) for x, y in rid]
    vs = [b.vert(pos(0.82 * x, 0.5 * h + 0.86 * (y - 0.5 * h), -0.035), CH_D, bone_, y / h) for x, y in out]
    uo = [(x + ox, y + oy) for x, y in out]
    ur = [(x + ox, y + oy) for x, y in rid]
    us = [(1.22 * x + ox, 0.5 * h + 1.22 * (y - 0.5 * h) + oy) for x, y in out]
    for idx in ((('o', 0), ('r', 0), ('r', 1), ('o', 4)), (('r', 0), ('o', 1), ('o', 2), ('r', 1)), (('o', 4), ('r', 1), ('o', 3)),
                (('r', 1), ('o', 2), ('o', 3)), (('o', 0), ('o', 1), ('r', 0))):
        vv = [(vo if a == 'o' else vr)[i] for a, i in idx]
        uu = [(uo if a == 'o' else ur)[i] for a, i in idx]
        b.face(vv, uu, CHITIN, uu)
    for i in range(5):
        j = (i + 1) % 5
        uu = (uo[i], uo[j], us[j], us[i])
        b.face((vo[i], vo[j], vs[j], vs[i]), uu, CHITIN, uu)
    flat(b)

def sac(b, c, n, r, bone_, tone, squash=0.6):
    """A glowing cap: dark rim, bright core, flattened onto the surface."""
    ax = n.orthogonal().normalized()
    def col(t, th, co):
        v = ss(0.38, 0.88, t) * (0.8 + 0.2 * sin(3 * th + 7 * tone))
        return mix(mix(SAC_D, mix(SAC_M, SAC_D, 0.35 * tone), v), SAC_L, (0.85 - 0.45 * tone) * ss(0.70, 1.0, t))
    b.blob(c, n * r * squash, r, r, bone_, col, up=ax, n=7, k=5, mat=SAC)

# ------------------------------------------------------------------ model
def build_heap(b):
    NU, NV = 112, 28
    els = [88.0 * (i / (NV - 1)) for i in range(NV)]
    W = 2 * pi * 1.2
    b.charts.append([W, 1.3 * pi / 2 + 0.05, []])
    def mk(A, el):
        r, e, t = Rfun(A, el)
        p = dirv(A, el) * r
        cav = ss(CAVE_W + 1, CAVE_W - 6, abs(adiff(A, CAVE_A))) * ss(CAVE_EL + 1, CAVE_EL - 7, el)
        up = ss(-0.2, 0.9, (p - EGGC[e][0]).normalized().z) if e >= 0 else 0.0
        vein = ss(0.75, 1.0, sin(19 * A * D + 3 * sin(9 * el * D + e)) * sin(17 * el * D + 2 * sin(11 * A * D) + e)) if e >= 0 else 0.0
        c = mix(mix(EGG_D, EGG, 0.25 + 0.75 * up), EGG_L, 0.55 * ss(0.6, 1.0, up))
        c = mix(SEAM, mix(c, VEIN, 0.45 * vein), ss(0.0, 0.07, t))
        c = mix(c, mix(CAVE, CAVE_G, ss(0.22, 0.0, p.z) * 0.6), cav)
        w = ss(0.02, 0.12, t) * (1 - cav) if e >= 0 else 0.0
        bw = (lambda t_, co, e=e, w=w: [('egg%d' % e, w), ('body', 1 - w)]) if w > 0 else 'body'
        return b.vert(V((p.x, p.y, max(p.z, 0.0))), c, bw, el / 90)
    vs = [[mk(360.0 * j / NU, el) for j in range(NU)] for el in els]
    uvf = lambda i, j: (j / NU * W, els[i] * D * 1.3)
    for i in range(NV - 1):
        for j in range(NU):
            uv = (uvf(i, j), uvf(i, j + 1), uvf(i + 1, j + 1), uvf(i + 1, j))
            b.face((vs[i][j], vs[i][(j + 1) % NU], vs[i + 1][(j + 1) % NU], vs[i + 1][j]), uv, EGGM, uv)
    top = mk(0.0, 90.0)
    for j in range(NU):
        uv = (uvf(NV - 1, j), uvf(NV - 1, j + 1), ((j + 0.5) / NU * W, 1.3 * pi / 2 + 0.04))
        b.face((vs[-1][j], vs[-1][(j + 1) % NU], top), uv, EGGM, uv)

def build_roots(b):
    rng = random.Random(21)
    S = lambda A, el, st=4: ('s',) + settle(A, el, st)
    lim = lambda A: 1.47 * sq(A)
    junctions, taken = [[], [], []], [set(), set()]
    for i, g in enumerate(GAP2):                              # trunks: thick at the foot, up the seams as far as a free seam leads
        ctrl = [('s', g, 1.5), S(g, 9), S(g + rng.uniform(-3, 3), 18), S(g, SEAMS[0])]
        junctions[0].append(ctrl[-1][1:])
        cur = g
        for lv in (1, 2):
            free = [u for u in GAPS[lv] if u not in taken[lv - 1] and abs(adiff(u, cur)) < 24]
            if not free:
                w = rng.choice((-1, 1))
                ctrl += [S(cur + w * 10, SEAMS[lv - 1] + 4), S(cur + w * 20, SEAMS[lv - 1] + 9)]
                break
            u = min(free, key=lambda u: abs(adiff(u, cur)))
            taken[lv - 1].add(u)
            du, e0, e1 = adiff(u, cur), SEAMS[lv - 1], SEAMS[lv]
            ctrl += [S(cur + 0.6 * du, e0 + 0.3 * (e1 - e0)), S(cur + du, e0 + 0.65 * (e1 - e0)), S(cur + du, e1)]
            junctions[lv].append(ctrl[-1][1:])
            cur = cur + du
        root(b, ctrl, rng.uniform(0.115, 0.14), 0.055, 'rt%d' % i, rng.random(), n=8, hold=1.5)
    for lv in (1, 2):                                         # seams no trunk reached get a root of their own
        for u in GAPS[lv]:
            if u not in taken[lv - 1]:
                ctrl = [S(u + rng.uniform(-8, 8), SEAMS[lv - 1] - 2), S(u, SEAMS[lv - 1] + 0.5 * (SEAMS[lv] - SEAMS[lv - 1])), S(u, SEAMS[lv])]
                root(b, ctrl, rng.uniform(0.075, 0.095), 0.05, 'hp%d' % quadrant(u), rng.random(), n=7, hold=1.0)
                junctions[lv].append(ctrl[-1][1:])
    for lv in range(3):                                       # hoops along the seams between the rings
        js = sorted(junctions[lv], key=lambda j: j[0] % 360)
        for i in range(len(js)):
            (a0, e0), (a1, e1) = js[i], js[(i + 1) % len(js)]
            da, sag = (a1 - a0) % 360, rng.uniform(-5, 6) * (1 - 0.25 * lv)
            if da < 4:
                continue
            ctrl = [S(a0 + da * t, e0 + (e1 - e0) * t + sag * sin(pi * t), 3) for t in (0, 0.25, 0.5, 0.75, 1)]
            r0 = rng.uniform(0.072, 0.098) * (1 - 0.12 * lv)
            root(b, ctrl, r0, r0 * rng.uniform(0.65, 0.8), 'hp%d' % quadrant(a0 + da / 2), rng.random(), hold=1.0, k=9)
    for A, el, dA, dE in [(252, 30, 34, 18), (300, 62, -40, -12), (192, 14, 30, 20), (345, 14, 28, 24), (60, 44, 36, -14), (128, 16, -30, 22),
                          (150, 60, 40, 8), (25, 40, -34, 14)]:   # thin branches that cross the eggs
        ctrl = [('s', A + dA * t, el + dE * t + 4 * sin(2 * pi * t)) for t in (0, 0.25, 0.5, 0.75, 1)]
        root(b, ctrl, 0.040, 0.022, 'hp%d' % quadrant(A + dA / 2), rng.random(), n=6, lift=0.5, hold=1.0, k=8)
    for i, g in enumerate(GAP2):                              # ground roots: two or three from the foot of every trunk
        for w in rng.sample((-1, 1, 0), rng.choice((2, 3))):
            a = g + w * rng.uniform(5, 9)
            tip = min(lim(a + w * 12), R0(a) + rng.uniform(0.22, 0.40) + 0.55 * (sq(a) - 1))
            ctrl = [('s', g + w * 2, 4), ('g', a, R0(a) + 0.07), ('g', a + w * rng.uniform(3, 8) + rng.uniform(-3, 3), (R0(a) + tip) / 2 + 0.03),
                    ('g', a + w * rng.uniform(5, 14) + rng.uniform(-4, 4), tip)]
            root(b, ctrl, rng.uniform(0.085, 0.115), 0.028, 'gr%d' % sector(g), rng.random(), n=7, hold=2.4, k=8)
    for a in RINGA[0]:                                        # and shorter ones under the eggs
        if abs(adiff(a, CAVE_A)) < 12:
            continue
        for w in (-1, 1):
            a2 = a + w * rng.uniform(4, 9)
            tip = min(lim(a2 + w * 6), R0(a2) + rng.uniform(0.14, 0.30) + 0.5 * (sq(a2) - 1))
            ctrl = [('s', a2, 3), ('g', a2, R0(a2) + 0.05), ('g', a2 + w * rng.uniform(1, 6), (R0(a2) + tip) / 2), ('g', a2 + w * rng.uniform(2, 10), tip)]
            root(b, ctrl, rng.uniform(0.06, 0.085), 0.022, 'gr%d' % sector(a), rng.random(), n=6, hold=2.4, k=7)
    return junctions

def build_thorns(b, junctions):
    rng = random.Random(33)
    spots = [(a, e + 1) for lv in range(3) for a, e in junctions[lv]]
    spots += [settle(g + rng.uniform(-3, 3), 13) for g in GAP2[::2]] + [settle(u + rng.uniform(-3, 3), 38) for u in GAPS[1][::2]]
    for lv in (0, 1):                                         # and on the hoops between the junctions
        js = sorted(junctions[lv], key=lambda j: j[0] % 360)
        for (a0, e0), (a1, e1) in zip(js, js[1:] + js[:1]):
            if lv == 0 or rng.random() < 0.6:
                spots.append(settle(a0 + ((a1 - a0) % 360) * rng.uniform(0.35, 0.65), (e0 + e1) / 2, 3))
    for i, (A, el) in enumerate(spots):
        if any(abs(adiff(A, rb[0])) < 10 and rb[1] <= el <= rb[2] + 5 for rb in RIBS) or (abs(adiff(A, 235)) < 14 and 48 < el < 82) \
                or (abs(adiff(A, CAVE_A)) < 22 and el < 42):
            continue
        n = nrm(A, el)
        tang = V((-sin(A * D), cos(A * D), 0)) * rng.uniform(-0.35, 0.35)
        d = (n * 0.75 + Z * 0.55 + tang).normalized()
        ln, r = rng.uniform(0.20, 0.32), rng.uniform(0.045, 0.060)
        base = on(A, el, 0.03)
        pts = [base - d * 0.03, base + d * ln * 0.4 + n * 0.015, base + d * ln * 0.75 + Z * 0.02, base + d * ln + Z * 0.05]
        b.tube(pts, [r, r * 0.85, r * 0.5, r * 0.08], 'th%d' % quadrant(A),
               lambda t, th, co: mix(mix(HORN_D, HORN, ss(0.05, 0.55, t)), HORN_D, 0.45 * ss(0.2, -0.7, sin(th))), n=6, k=7, capk=1.5, mat=HORNM)

def rib_frame(A, el, lift):
    c = dirv(A, el) * (Rb(el) + lift)
    n = dirv(A, el)
    u = dirv(A, el + 90)
    return V((c.x, c.y, max(c.z, 0.02))), u.cross(n).normalized(), u, n

def build_ribs(b):
    rng = random.Random(41)
    for i, (A, e0, e1, k, w, has_sac) in enumerate(RIBS):
        step = (e1 - e0) / k
        for j in range(k - 1, -1, -1):
            t = j / max(k - 1, 1)
            el = e0 + step * j
            c, s, u, n = rib_frame(A + rng.uniform(-1.5, 1.5), el, 0.125 + 0.01 * t)
            base = mix(mix(CH, CH_PUR, rng.random() * 0.8), CH_TEAL, 0.25 + 0.5 * rng.random() * t)
            h = step * D * Rb(el) * (1.55 if j < k - 1 else 2.0)
            slab(b, c, s, u, n, w * (1 - 0.36 * t) * rng.uniform(0.93, 1.05), h, 'pl%d' % i, base, rim=0.10 * (j == k - 1))
        if has_sac:
            c, s, u, n = rib_frame(A, e0 + 0.45 * step, 0.125)
            sac(b, c + n * 0.075, n, w * 0.42, 'pl%d' % i, 0.3)
    for j, (A, el, w, h, tilt) in enumerate([(GAPS[2][2] + 1, 53, 0.15, 0.27, 0.0), (GAPS[2][2], 62, 0.13, 0.26, 0.2), (GAPS[2][2] - 2, 71, 0.105, 0.27, 0.45)]):   # the crown's front slabs
        c, s, u, n = rib_frame(A, el, 0.10)
        u2 = (u + n * tilt).normalized()
        slab(b, c, s, u2, s.cross(u2).normalized() * -1 if s.cross(u2).dot(n) < 0 else s.cross(u2).normalized(), w, h, 'crown',
             mix(CH, CH_TEAL, 0.3 + 0.2 * j), flare=0.05)
    for A, el, lean in [(196, 76, 1), (332, 78, -1), (112, 74, 1)]:          # chitin horns hooking over the top
        base, n = on(A, el, 0.0), nrm(A, el)
        inw = -rad(A)
        pts = [base - n * 0.05, base + n * 0.12, base + n * 0.22 + inw * 0.06, base + n * 0.30 + inw * 0.16 + Z * 0.02]
        b.tube(pts, [(0.075, 0.05), (0.065, 0.042), (0.04, 0.028), (0.006, 0.006)], 'crown',
               lambda t, th, co: mix(mix(CH_D, CH_TEAL, 0.5 * ss(-0.2, 0.9, sin(th))), CH_PUR, 0.4 * ss(0.5, 1.0, t)), n=6, k=8, up=inw, e=1.3, capk=1.2, mat=CHITIN)
        flat(b)

def build_cave(b):
    rng = random.Random(51)
    for dA, el, w, h in [(-13, 30, 0.15, 0.25), (13, 31, 0.15, 0.25), (0, 37, 0.17, 0.27)]:      # the hood: slabs pointing down over the hole
        c, s, u, n = rib_frame(CAVE_A + dA, el, 0.10)
        slab(b, c, -s, -u, n, w, h, 'cave', mix(CH, CH_TEAL, 0.5), rim=0.16, flare=0.05)
    for dA, el, w, h in [(-19, 3, 0.11, 0.30), (19, 3, 0.11, 0.30)]:                             # jamb slabs
        c, s, u, n = rib_frame(CAVE_A + dA, el, 0.07)
        slab(b, c, s, u, n, w, h, 'cave', mix(CH, CH_PUR, 0.5), rim=0.2)
    for dA, el, ln, down in [(-12, 21, 0.13, 1), (-5, 24, 0.15, 1), (3, 24.5, 0.14, 1), (11, 21.5, 0.12, 1), (-15, 3, 0.11, -1), (15, 2, 0.12, -1),
                             (-16, 12, 0.10, 0), (16, 11, 0.10, 0)]:                             # horn claws round the hole
        n = dirv(CAVE_A + dA, el)
        base = n * (Rb(el) + 0.05)
        side = V((-sin((CAVE_A + dA) * D), cos((CAVE_A + dA) * D), 0)) * (-1 if dA > 0 else 1)   # toward the hole's middle
        d = (-Z * 0.9 + n * 0.3) if down == 1 else (Z * 0.7 + side * 0.5 + n * 0.3) if down == -1 else (side * 0.9 + n * 0.3)
        d = d.normalized()
        r = rng.uniform(0.026, 0.034)
        pts = [base - d * 0.03, base + d * ln * 0.45 + n * 0.02, base + d * ln - n * 0.02]
        b.tube(pts, [r, r * 0.75, r * 0.08], 'cave', lambda t, th, co: mix(HORN_D, HORN, ss(0.0, 0.6, t)), n=5, k=6, capk=1.5, mat=HORNM)
    # the acid glowing inside: overlapping caps on the cave's back wall and floor, in several tones
    for dA, el, r, tone in [(0, 9, 0.15, 0.0), (-6, 14, 0.10, 0.5), (6, 5, 0.11, 0.7), (-5, 3, 0.09, 0.3), (5, 16, 0.08, 0.9)]:
        sac(b, on(CAVE_A + dA, el, 0.0), dirv(CAVE_A + dA, el), r, 'glow', tone, squash=0.35)

def build_sacs(b):
    rng = random.Random(61)
    for i, (A, el, r, k) in enumerate(SACS):
        A, el = settle(A, el, 3) if el > 8 else (A, el)
        for j in range(k):
            a2, e2 = (A, el) if j == 0 else (A + rng.uniform(-1, 1) * 60 * r / 0.06 * 0.14 / max(cos(el * D), 0.4), el + rng.uniform(-1, 1) * 7 * r / 0.06)
            rr = r * (1.0 if j == 0 else rng.uniform(0.5, 0.8))
            sac(b, on(a2, max(e2, 2), 0.045 + rr * 0.25), nrm(a2, max(e2, 2)), rr, 'sac%d' % i, rng.random())
    for i, (A, el, r) in enumerate(CLUTCHES):                 # heaps of small yellow eggs (painted)
        for j in range(5):
            a2, e2 = A + rng.uniform(-1, 1) * 4.5 / max(cos(el * D), 0.4), el + rng.uniform(-1, 1) * 4.5
            n, rr = nrm(a2, max(e2, 2)), r * rng.uniform(0.7, 1.0)
            ph = rng.random()
            b.blob(on(a2, max(e2, 2), 0.05 + rr * 0.4), n * rr * 0.9, rr, rr, 'cl%d' % i,
                   lambda t, th, co, ph=ph: mix(CLUTCH_D, CLUTCH, ss(0.25, 0.9, t) * (0.75 + 0.25 * sin(4 * th + 9 * ph))), up=n.orthogonal(), n=6, k=4, mat=EGGM)

def build_wings(b):
    for i, (A, el, dr, ln, w) in enumerate(WINGS):
        base, d = on(A, el, 0.03), V(dr).normalized()
        up = (nrm(A, el) - d * nrm(A, el).dot(d)).normalized()
        up = (up + d.cross(up) * (0.35 if i % 2 else -0.35)).normalized()
        ts = [0.0, 0.12, 0.3, 0.5, 0.7, 0.86, 0.96, 1.0]
        prof = [0.10, 0.34, 0.74, 1.0, 0.97, 0.74, 0.42, 0.10]
        pts = [base + d * ln * t + up * 0.05 * ln * sin(pi * t) for t in ts]
        b.tube(pts, [(w * f, 0.007) for f in prof], 'wing%d' % i,
               lambda t, th, co: mix(mix(WING_D, WING, ss(0.0, 0.35, t)), WING_D, 0.5 * ss(0.8, 1.0, abs(cos(th))) + 0.25 * ss(0.6, 1.0, sin(34 * t))),
               n=6, up=up, e=1.5, capk=0.5, mat=WINGM, uv='leaf')
        r = 0.05                                               # the body it grows from: a small chitin knob
        b.blob(base, d * r * 1.3, r, r * 0.8, 'wing%d' % i, lambda t, th, co: mix(CH_D, CH_TEAL, 0.4 * ss(-0.2, 0.9, sin(th))), up=nrm(A, el), n=6, k=5, mat=CHITIN) if i % 2 == 0 else None

def build_slime(b):
    for i, (A, el, ln, r) in enumerate(DRIPS):                # few, tapered and curved
        top, out = on(A, el, 0.05), rad(A)
        pts = [top + Z * 0.02, top + out * 0.03 - Z * ln * 0.3, top + out * 0.045 - Z * ln * 0.72, top + out * 0.035 - Z * ln]
        b.tube(pts, [r, r * 0.55, r * 0.38, r * 0.62], 'drip%d' % i, lambda t, th, co: mix(SLIME_D, SLIME_L, 0.25 + 0.75 * t), n=5, k=7, capk=0.9, mat=SLIMEM)
    for A, rr, a, c in [(CAVE_A + 2, 1.36, 0.20, 0.13), (268, 1.36, 0.15, 0.08), (228, 1.38, 0.12, 0.08), (352, 1.40, 0.11, 0.07), (150, 1.38, 0.12, 0.08)]:
        tang = V((-sin(A * D), cos(A * D), 0))
        ctr = AP(min(rr, 1.44 * sq(A) - c), A, 0.004)
        b.blob(ctr, tang * a, c, 0.022, 'slime',
               lambda t, th, co, ctr=ctr, a=a: mix(SLIME_D, SLIME_L, ss(1.0, 0.2, (co - ctr).length / a) * ss(-0.2, 0.8, sin(th))), up=Z, n=8, k=7, mat=SLIMEM)

def build(b):
    vert = b.vert
    def turned(co, color, bone_, t):                # artwork frame -> world, kept inside the footprint and above ground
        w = TURN @ V(co)
        return vert(V((max(-LIM, min(LIM, w.x)), max(-LIM, min(LIM, w.y)), max(0.0, w.z))), color, bone_, t)
    b.vert = turned
    n0 = [0]
    def cnt(name):
        print('UNIT part', name, len(b.bm.verts) - n0[0], flush=True)
        n0[0] = len(b.bm.verts)
    build_heap(b); cnt('heap')
    junctions = build_roots(b); cnt('roots')
    build_thorns(b, junctions); cnt('thorns')
    build_ribs(b); cnt('ribs')
    build_cave(b); cnt('cave')
    build_sacs(b); cnt('sacs')
    build_wings(b); cnt('wings')
    build_slime(b); cnt('slime')

# ------------------------------------------------------------------ clips
EGGN = ['egg%d' % i for i in range(len(EGGC))]
GRN, RTN, HPN, THN = (['%s%d' % (p, i) for i in range(k)] for p, k in (('gr', 8), ('rt', 9), ('hp', 4), ('th', 4)))
PLN = ['pl%d' % i for i in range(len(RIBS))]
SACN, CLN, WINGN, DRIPN = (['%s%d' % (p, i) for i in range(len(l))] for p, l in (('sac', SACS), ('cl', CLUTCHES), ('wing', WINGS), ('drip', DRIPS)))
MOVED = PLN + WINGN + ['cave', 'crown']
SCALED = ['body', 'crown', 'cave', 'glow', 'slime'] + EGGN + GRN + RTN + HPN + THN + PLN + SACN + CLN + WINGN + DRIPN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def wing_rot(k, ang):
    A, el, dr, ln, w = WINGS[k]
    axis = TURN @ V(dr).normalized().cross(nrm(A, el)).normalized()
    return Matrix.Rotation(ang, 4, axis)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    br = sin(w)
    sc['body'] = (1 + 0.004 * br, 1 + 0.020 * br, 1 + 0.004 * br)                  # breathing
    for k, n in enumerate(EGGN):                                                   # every egg swells at its own pace
        sc[n] = uni(1 + 0.035 * sin((2 if k % 4 == 1 else 1) * w + 2.1 * k) + 0.012 * sin(3 * w + 1.3 * k))
    for k, n in enumerate(SACN):
        sc[n] = uni(1 + 0.10 * sin((2 if k % 3 == 0 else 1) * w + 2.4 * k))
    for k, n in enumerate(CLN):
        sc[n] = uni(1 + 0.03 * sin(2 * w + 1.7 * k))
    sc['glow'] = uni(1 + 0.07 * sin(2 * w + 0.6))
    sc['cave'] = uni(1 + 0.012 * sin(w + 1.0))
    for k, n in enumerate(WINGN):                                                  # a slow sway and a short buzz each
        buzz = max(0.0, sin(w - 1.4 * k)) ** 10 * sin(8 * w)
        fk[n] = (wing_rot(k, (5 * sin(w + 1.1 * k) + 7 * buzz) * D), (0, 0, 0))
    for k, n in enumerate(DRIPN):
        sc[n] = (1.0, 1 + 0.14 * sin(w + 1.3 * k), 1.0)
    for k, n in enumerate(PLN):
        sc[n] = uni(1 + 0.006 * sin(w + 0.9 * k + 0.5))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    for k, n in enumerate(GRN):                                                    # ground roots creep out first
        sc[n] = uni(grow(f, 0.8 * ((k * 3) % 8), 14, 0.02, 1.03))
    xy = curve([(0, 0.78, 's'), (30, 1.02, 's'), (38, 1.0, 's')], f)               # the heap swells and rises
    sc['body'] = (xy, curve([(3, 0.08, 's'), (30, 1.06, 's'), (38, 1.0, 's')], f), xy)
    for k, n in enumerate(EGGN):                                                   # egg by egg
        sc[n] = uni(grow(f, 8 + 1.2 * ((k * 5) % len(EGGN)), 16, 0.5, 1.10))
    for k, n in enumerate(RTN):                                                    # trunks climb the dome
        t0 = 20 + 1.2 * ((k * 4) % 9)
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 16, 0.02, 1.03))
    for k, n in enumerate(HPN):                                                    # the web weaves itself
        t0 = 30 + 3 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 14, 0.3, 1.03))
    for k, n in enumerate(PLN):                                                    # chitin ribs slide out
        t0 = 38 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12, 0.5, 1.03))
        d = TURN @ rad(RIBS[k][0])
        fk[n] = (I4, tuple(d * curve([(t0, -0.25, 's'), (t0 + 10, 0.012, 'o'), (t0 + 13, 0.0, 's')], f)))
    for n, t0 in (('cave', 44), ('crown', 48)):
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 12, 0.3, 1.05))
    for k, n in enumerate(THN):
        t0 = 46 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 10, 0.4, 1.06))
    sc['glow'] = OFF if f < 50 else uni(grow(f, 50, 12, 0.05, 1.15))               # the acid lights
    for k, n in enumerate(SACN):
        t0 = 50 + 0.7 * ((k * 5) % len(SACN))
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.2))
    for k, n in enumerate(CLN):
        t0 = 54 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 9, 0.05, 1.15))
    sc['slime'] = OFF if f < 56 else uni(curve([(56, 0.05, 's'), (68, 1.0, 'o')], f))
    for k, n in enumerate(WINGN):                                                  # wings unfold
        t0 = 57 + 2 * k
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8, 0.05, 1.08))
        fk[n] = (wing_rot(k, curve([(t0, 0.9, 's'), (t0 + 8, 0.0, 'o')], f)), (0, 0, 0))
    for k, n in enumerate(DRIPN):                                                  # slime runs last
        t0 = 62 + k
        sc[n] = OFF if f < t0 else (lambda s: (1.0, s, 1.0))(curve([(t0, 0.03, 's'), (t0 + 6, 1.0, 'i')], f))
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

# The projected paint leaves the chitin paler than the artwork's plates: darken the chitin's texels after the bake.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    from PIL import Image, ImageDraw, ImageChops
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == CHITIN:
            pts = [(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices]
            dr.polygon(pts, fill=255, outline=255)
    dark = im.point(lambda v: int(v * CHITIN_DARKEN))
    Image.composite(dark, im, mask).save(path)

CHITIN_DARKEN = 0.66
buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The small round bright green sacs, the green glow inside the cave and the slime drips and puddles glow exactly as rendered: keep their shapes '
        'and colours and paint nothing over them. The chitin slabs are very dark teal, blue-black and dark purple and must stay that dark: do not '
        'lighten them to grey or pale blue. The cave is a dark hole: keep it dark. Keep every egg, root, thorn, slab, wing and sac exactly where the '
        'render shows it and add no parts: no extra plates, sacs, wings or eggs.')
UNIT = dict(
    slug='caustic_nursery_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/caustic_nursery_dome_idle.png',
    describe='a living insect acid nursery grown from a forest floor: a dome-shaped heap of big round olive-green acid eggs with amber veins, bound together by a web of thick twisting brown roots that run in the seams between the eggs, amber horn thorns standing on the roots, ribs of dark teal and purple chitin slabs climbing the dome from the ground, small bright glowing green sacs in the gaps, heaps of tiny yellow eggs, amber translucent insect wings sticking out near the top, a dark cave with a chitin hood and horn claws glowing green inside, and roots sprawling outward over the ground',
    paint_style='hand-painted organic fantasy creature-hive look: big eggs with a leathery olive-green shell, a lighter yellow-green top, a net of thin amber-orange veins and dark green shadow toward the seams; dark brown bark with deep grain and knots on the roots, dark moss and fine rootlets in the gaps, wet yellow-green slime webs stretched between roots; very dark teal, blue-black and purple chitin slabs with a faint iridescent sheen and worn edges; amber horn thorns with dark bases; amber translucent wings with dark brown veins. Rich dark colours and strong contrast with deep shadow in the gaps. Matte wood and eggs, wet gloss only on slime. No metal, no machinery, no straight lines.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
