"""Armored Stag Behemoth (sylvan_swarm): a four-legged colossus shingled with bark plates, with two scythe
mandibles. Run: ../kit/unit.sh stag_behemoth stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# The model is written in its own design units and shrunk by G on the way into the kit, so that it comes out about
# 3 long like the other units. OFF shifts the parts built while it is set (the head).
G = 0.75
OFF = V((0, 0, 0))
_K = None   # (factor, centre): enlarges the parts built while it is set
_vert = Builder.vert

def _scaled_vert(self, co, color, bone_, t):
    w = bone_(t, co) if callable(bone_) else [(bone_, 1.0)]
    p = co + OFF
    if _K:
        p = _K[1] + (p - _K[1]) * _K[0]
    return _vert(self, p * G, color, lambda t_, c_: w, t)
Builder.vert = _scaled_vert

def bone(name, head, tail, parent, s=1):
    unitkit.bone(name, (V(head) + OFF) * G, (V(tail) + OFF) * G, parent, s)

# ------------------------------------------------------------------ palette and materials
DK = L(0.14, 0.10, 0.08); TEALC = L(0.13, 0.36, 0.31); TEAL_L = L(0.30, 0.58, 0.46)
BARK = L(0.29, 0.19, 0.14); BARK_D = L(0.12, 0.08, 0.07); BARK_L = L(0.47, 0.33, 0.23)
BLADE = L(0.28, 0.17, 0.16); BLADE_L = L(0.62, 0.36, 0.19); BLADE_D = L(0.17, 0.11, 0.13)
MOSS_C = L(0.36, 0.50, 0.13); MOSS_L = L(0.60, 0.74, 0.22); MOSS_D = L(0.19, 0.33, 0.10)
ORG_C = (1.0, 0.24, 0.015)     # linear: the glowing seams between the plates
ORB_C = (0.04, 0.62, 0.05)    # linear: the sap orbs
MATS = MATERIALS + [
    dict(name='Bark', rough=0.8, coat=0.0),
    dict(name='Moss', rough=0.95, coat=0.0),
    dict(name='SeamGlow', color=ORG_C, emit=0.55, rough=0.4),
    dict(name='Orb', emit=0.4, rough=0.1, coat=1.0),   # the sap orbs: painted, and glowing
    dict(name='Blade', rough=0.32, coat=0.6),
] + EARTH_MATS
BARKM, MOSSM, SEAM, ORBM, BLADEM = 6, 7, 8, 9, 10
EARTH = (11, 12, 13)

def barkcol(seed=0.0, base=None, light=None):
    base = base or BARK
    light = light or BARK_L

    def col(t, th, co):
        c = mix(BARK_D, base, ss(0.0, 0.3, t))
        streak = sin(th * 7 + seed) * sin(co.x * 23 + co.z * 17 + seed * 3)
        c = mix(c, light, ss(0.6, 0.97, abs(cos(th))) * 0.7 + 0.25 * ss(0.2, 1.0, streak))
        c = mix(c, light, ss(0.8, 1.0, t) * 0.5)
        return mix(c, BARK_D, ss(0.0, -0.6, sin(th)) * 0.7)
    return col

def chit(t, th, co):
    n = sin(co.x * 8 + co.y * 5) * sin(co.z * 10 - co.x * 4) + 0.5 * sin(co.y * 12 + co.x * 3 + 1.0)
    return mix(mix(DK, BARK_D, 0.4), TEALC, ss(-0.2, 0.9, n))

def mosscol(t, th, co):
    return mix(mix(MOSS_D, MOSS_C, 0.5 + 0.5 * sin(co.x * 31 + co.y * 23)), MOSS_L, ss(0.2, 1.0, sin(co.z * 37 + co.x * 17)) * 0.7)

# ------------------------------------------------------------------ body surface
BE = 2.3   # superellipse exponent of the trunk
PROF = cr([V(k) for k in (  # x, centre z, half width, half height: a tall shoulder hump sloping down to the rump
    (-1.45, 1.55, 0.22, 0.20), (-1.15, 1.65, 0.50, 0.42), (-0.70, 1.83, 0.68, 0.60), (-0.20, 2.07, 0.80, 0.80),
    (0.30, 2.25, 0.84, 0.92), (0.75, 2.05, 0.70, 0.78), (1.10, 1.62, 0.48, 0.50), (1.35, 1.28, 0.30, 0.30))], 141)

def prof(x):
    lo, hi = 0, len(PROF) - 1
    if x <= PROF[0][0]: return PROF[0]
    if x >= PROF[-1][0]: return PROF[-1]
    while hi - lo > 1:
        m = (lo + hi) // 2
        if PROF[m][0] <= x: lo = m
        else: hi = m
    return PROF[lo].lerp(PROF[hi], (x - PROF[lo][0]) / (PROF[hi][0] - PROF[lo][0]))

def S(x, phi, lift=0.0):
    """Point on the trunk at x, phi radians down the left flank from the top line."""
    _, zc, a, bb = prof(x)
    s, c = sin(phi), cos(phi)
    p = V((x, a * copysign(abs(s) ** (2 / BE), s), zc + bb * copysign(abs(c) ** (2 / BE), c)))
    return p + N(x, phi) * lift if lift else p

def N(x, phi):
    h = 0.03
    n = (S(x + h, phi) - S(x - h, phi)).cross(S(x, phi + h) - S(x, phi - h))
    return n.normalized()

def trunk_w(x):
    wn = ss(0.75, 1.15, x)
    wc = ss(-0.6, -0.1, x) * (1 - wn)
    return [('body', 1 - wc - wn), ('chest', wc), ('neck', wn)]

def shingle(b, base, tip, w, bone_, up, th=0.035, lift=0.0, seed=0.0, mat=BARKM, glow=False, col=None, bend=-0.22, n=12, P=None):
    """A pointed armour plate from base to tip, `w` half wide, lying against `up`; glow adds the orange seam."""
    base, tip, up = V(base), V(tip), V(up).normalized()
    P = P or [base, base.lerp(tip, .3) + up * (th * 0.6), base.lerp(tip, .7) + up * (th * 0.6 + lift * 0.5), tip + up * lift]
    R = [(w * .75, th * .7), (w, th), (w * .97, th), (w * .14, th * .4)]
    keel = lambda t, th_: 1 + 0.8 * max(0.0, sin(th_)) ** 8 * sin(pi * min(1.0, t * 1.1)) ** 0.5
    if glow:
        b.tube([p - up * 0.016 for p in P], [(r[0] * 1.03 + 0.012, 0.012) for r in R], bone_, ORG_C, up=up, k=6, n=8,
               e=3.0, bend=bend, capk=2.2, mat=SEAM)
    b.tube(P, R, bone_, col or barkcol(seed), up=up, k=9, n=n, e=3.0, bend=bend, capk=2.2, mat=mat, mod=keel)

def plate(b, x, phi, ln, w, lift=0.08, seed=0.0, glow=False, **kw):
    wts = trunk_w(x)
    th = kw.get('th', 0.035)   # the plate follows the curved back instead of cutting through it as a chord
    P = [S(x + ln * 0.45, phi, 0.02), S(x + ln * 0.15, phi, 0.03 + th * 0.6), S(x - ln * 0.25, phi, 0.03 + th * 0.6 + lift * 0.5),
         S(x - ln * 0.55, phi, 0.03) + N(x, phi) * lift]
    shingle(b, P[0], P[-1], w, lambda t, co: wts, N(x, phi), lift=lift, seed=seed, glow=glow, P=P, **kw)

def lump(b, c, half, a, bb, bone_, color, up, mat=0, n=10, k=7, bump=0.0):
    c, half = V(c), V(half)
    pts = [c - half * cos(pi * (i + 0.5) / k) for i in range(k)]
    rad = [(a * sin(pi * (i + 0.5) / k), bb * sin(pi * (i + 0.5) / k)) for i in range(k)]
    mod = (lambda t, th: 1 + bump * sin(th * 5 + t * 9) * sin(t * 13 + th * 2)) if bump else None
    b.tube(pts, rad, bone_, color, n=n, up=up, mat=mat, capk=0.35, mod=mod)

def moss(b, c, nrm, r, bone_, tufts=3):
    c, nrm = V(c), V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    lump(b, c + nrm * 0.005, ax * r, r * 0.8, 0.04, bone_, mosscol, nrm, mat=MOSSM, bump=0.25)
    sd = nrm.cross(ax)
    for i in range(tufts):
        p = c + ax * r * (0.5 * (i - (tufts - 1) / 2)) + sd * r * 0.3 * (-1) ** i + nrm * 0.02
        tip = p + nrm * (0.08 + 0.03 * (i % 2)) + ax * 0.04 * (i - 1) + sd * 0.03 * (-1) ** i
        b.spine(p, tip, 0.015, bone_, c0=MOSS_C, c1=MOSS_L, mat=MOSSM)

def orb(b, c, nrm, r, bone_, cushion=True):
    """A glossy glowing sap orb half sunk into a moss cushion."""
    c, nrm = V(c), V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    if cushion:
        lump(b, c - nrm * r * 0.3, ax * r * 1.5, r * 1.5, r * 0.6, bone_, mosscol, nrm, mat=MOSSM, bump=0.2, n=12)
    b.blob(c + nrm * r * 0.3, ax * r, r, r * 0.9, bone_,
           lambda t, th, co: mix(L(0.03, 0.30, 0.05), L(0.30, 0.85, 0.18), ss(-0.3, 1.0, sin(th)) * sin(pi * t) ** 0.7),
           up=nrm, n=14, k=9, mat=ORBM)

def drip(b, p, ln, bone_, r=0.012):
    p = V(p)
    b.tube([p + Z * 0.015, p - Z * ln * 0.5, p - Z * ln * 0.85, p - Z * ln], [r * 1.3, r * 0.7, r * 0.8, r * 1.5], bone_, LIME,
           n=8, k=9, mat=GLOW, capk=1.0)

def root(b, pts, r0, r1, bone_):
    rad = [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))]
    b.tube(pts, rad, bone_, lambda t, th, co: mix(BARK_D, BARK, 0.3 + 0.5 * t), n=7, k=len(pts) * 4, mat=BARKM, capk=1.5)

# ------------------------------------------------------------------ trunk, tail
TAIL = [V((-1.36, 0, 1.55)), V((-1.60, 0, 1.41)), V((-1.82, 0, 1.27)), V((-2.00, 0, 1.15))]

def build_trunk(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.9, 0, 1.75), (-0.3, 0, 1.95), 'root')
    bone('chest', (-0.3, 0, 1.95), (0.5, 0, 2.15), 'body')
    bone('neck', (0.85, 0, 1.8), (1.32, 0, 1.3), 'chest')

    def col(t, th, co):
        belly = mix(BARK_D, L(0.45, 0.36, 0.22), 0.3 + 0.5 * sin(co.x * 16) ** 2)
        return mix(belly, mix(chit(t, th, co), BARK_D, 0.6), ss(-0.55, -0.25, sin(th)))
    b.tube([(p[0], 0, p[1]) for p in PROF[::5]], [(p[2], p[3]) for p in PROF[::5]], lambda t, co: trunk_w(co.x), col,
           n=24, e=BE, capk=0.5, mat=lambda t, th: BELLYM if sin(th) < -0.5 else CHITIN)
    # shingled back: rows of pointed bark plates, every other row offset by half a plate
    xs = [1.22, 0.96, 0.68, 0.38, 0.08, -0.24, -0.56, -0.88, -1.18]
    for i, x in enumerate(xs):
        a = prof(x)[2]
        w = a * 0.50
        big = 1.0 + 0.5 * ss(-0.6, 0.3, x) * ss(1.25, 0.7, x)   # the hump carries the largest, most upright plates
        for j, phi in enumerate((0.0, 0.66, 1.26, 1.78) if i % 2 == 0 else (0.33, 0.96, 1.52)):
            seed = i * 3.1 + j * 1.7
            teal = (i + 2 * j) % 5 == 3 and phi > 0.5
            kw = dict(col=barkcol(seed, mix(BARK, TEALC, 0.55), mix(BARK_L, TEAL_L, 0.5))) if teal else {}
            for s in ((1,) if phi == 0.0 else (1, -1)):
                b.side = s
                if phi == 0.0:   # the crest: taller, keeled plates
                    plate(b, x, phi, 0.74 * big, w * 1.05, lift=0.42 * big, seed=seed, glow=True, th=0.07)
                else:
                    plate(b, x, phi, 0.64 * big, w * (1.0 if phi < 1.3 else 0.85), lift=(0.19 + 0.06 * (j % 2)) * big, seed=seed + s,
                          glow=(i + j) % 2 == 0, th=0.06, **kw)
    b.side = 1
    # tail
    names = ['tail1', 'tail2', 'tail3']
    for i in range(3):
        bone(names[i], TAIL[i], TAIL[i + 1], names[i - 1] if i else 'body')

    def tw(t, co):
        u = min(t * 3, 2.999)
        i = int(u); f = u - i
        wn = ss(0.7, 1.0, f) * 0.5 if i < 2 else 0.0
        wp = ss(0.3, 0.0, f) * 0.5
        w = [(names[i], 1 - wn - wp), (names[i - 1] if i else 'body', wp)]
        if wn: w.append((names[i + 1], wn))
        return w
    b.tube([TAIL[0] + V((0.12, 0, 0.03))] + TAIL[1:], [(0.30, 0.28), (0.21, 0.20), (0.13, 0.12), (0.04, 0.04)], tw,
           lambda t, th, co: mix(mix(BARK_D, L(0.45, 0.36, 0.22), 0.4), chit(t, th, co), ss(-0.4, 0.0, sin(th))),
           k=16, n=14, e=2.3, capk=1.5)
    for i in range(3):
        d = (TAIL[i + 1] - TAIL[i]).normalized()
        up = V((-d.z, 0, d.x))
        r = (0.28, 0.20, 0.12)[i]
        shingle(b, TAIL[i] + up * r * 0.8 + d * 0.02, TAIL[i + 1] + up * r * 0.75 - d * 0.02, r * 1.0, names[i], up, lift=0.09,
                seed=i * 2.0, glow=True)
        for s in (1, -1):
            b.side = s
            sd = (up * 0.45 + V((0, 1, 0))).normalized()
            shingle(b, TAIL[i] + sd * r * 0.85 + d * 0.06, TAIL[i + 1] + sd * r * 0.7 + d * 0.03, r * 0.75, names[i], sd, lift=0.05,
                    seed=i + 5.0, th=0.03)
        b.side = 1
    b.spine(TAIL[3] - V((0.02, 0, 0)), TAIL[3] + V((-0.20, 0, -0.03)), 0.05, 'tail3', c0=BARK, c1=BARK_L, mat=BARKM)
    # growth on the back: orbs in moss, small sap spots, roots, drips
    for s in (1, -1):
        b.side = s
        orb(b, S(0.20, 1.02, 0.16), N(0.20, 1.02), 0.18, 'chest')        # the big one on the flank
        orb(b, S(-0.10, 0.36, 0.20), N(-0.10, 0.36), 0.14, 'chest')      # the cluster behind the crest
        orb(b, S(-0.92, 0.9, 0.12), N(-0.92, 0.9), 0.11, 'body')
        moss(b, S(0.50, 0.62, 0.18), N(0.50, 0.62), 0.20, 'chest')
        moss(b, S(-0.42, 0.34, 0.17), N(-0.42, 0.34), 0.20, 'body', tufts=4)
        moss(b, S(0.0, 1.30, 0.14), N(0.0, 1.30), 0.18, 'chest')
        for x, phi, r in ((0.52, 1.0, 0.045), (0.80, 0.75, 0.04), (-0.05, 0.80, 0.045), (-0.74, 0.5, 0.035), (0.44, 1.38, 0.04),
                          (-0.60, 1.15, 0.04), (1.02, 0.6, 0.035), (0.30, 0.5, 0.04)):
            b.spot(S(x, phi, 0.19), N(x, phi), r * 1.3, lambda t, co, x=x: trunk_w(x), ring=BARK_D)
        c0 = S(0.20, 1.02, 0.17)
        for dx, dphi in ((-0.50, -0.26), (-0.40, 0.30), (0.34, 0.30), (0.30, -0.3)):
            pts = [c0.lerp(S(0.20 + dx, 1.02 + dphi, 0.22), f) + N(0.20, 1.02) * 0.04 * sin(pi * f) for f in (0.25, 0.5, 0.75, 1.0)]
            root(b, pts, 0.032, 0.008, 'chest')
        for x, ln in ((0.10, 0.20), (-0.50, 0.14), (0.62, 0.16)):
            drip(b, S(x, 2.0), ln, 'body' if x < -0.2 else 'chest', r=0.016)
    b.side = 1
    orb(b, S(-0.62, -0.42, 0.16), N(-0.62, -0.42), 0.13, 'body')   # one-sided, as in the game's picture

# ------------------------------------------------------------------ head and blades
BP = [V((1.55, 0.36, 1.05)), V((1.92, 1.04, 0.90)), V((2.48, 1.44, 0.70)), V((3.06, 1.26, 0.48)), V((3.42, 0.62, 0.30))]
BR = [(0.14, 0.12), (0.25, 0.10), (0.44, 0.09), (0.34, 0.07), (0.014, 0.01)]
BUP = V((0.3, -0.45, 1.0)).normalized()
BFINE, BRAD = cr(BP, 101), cr([V(r) for r in BR], 101)
BMID = BFINE[46]

def bframe(i):
    tg = (BFINE[min(i + 1, 100)] - BFINE[max(i - 1, 0)]).normalized()
    nrm = (BUP - tg * BUP.dot(tg)).normalized()
    return tg, nrm, tg.cross(nrm)   # tangent, flat-face normal, toward the cutting (inner) edge

def build_head(b):
    global OFF
    b.side = 1
    OFF = V((0.50, 0, 0.46))
    _K_set((1.55, V((0.80, 0, 0.72))))
    bone('head', (0.86, 0, 0.75), (1.22, 0, 0.60), 'neck')
    bone('jaw', (0.98, 0, 0.56), (1.25, 0, 0.47), 'head')
    b.tube([(0.78, 0, 0.77), (0.98, 0, 0.70), (1.16, 0, 0.63), (1.27, 0, 0.58)],
           [(0.22, 0.19), (0.25, 0.19), (0.19, 0.13), (0.10, 0.07)], 'head',
           lambda t, th, co: mix(mix(DK, BARK_D, 0.5), chit(t, th, co), ss(-0.2, 0.3, sin(th))), k=10, n=16, e=2.6)
    # layered skull plates: a snout shield, a brow crest and cheek plates
    shingle(b, (1.30, 0, 0.615), (0.98, 0, 0.86), 0.17, 'head', (0.45, 0, 1), lift=0.03, seed=1.0, glow=True, th=0.04)
    shingle(b, (1.10, 0, 0.80), (0.74, 0, 1.02), 0.20, 'head', (0.45, 0, 1), lift=0.08, seed=2.0, glow=True, th=0.045)
    b.tube([(0.98, 0, 0.52), (1.12, 0, 0.485), (1.25, 0, 0.47)], [(0.16, 0.06), (0.15, 0.055), (0.07, 0.035)], 'jaw',
           lambda t, th, co: mix(BARK_D, BARK, ss(0.0, 0.9, abs(cos(th)))), k=7, n=12, e=2.6, mat=BARKM)
    for s in (1, -1):
        b.side = s
        shingle(b, (1.20, 0.15, 0.61), (0.86, 0.30, 0.84), 0.13, 'head', (0.3, 0.75, 0.6), lift=0.05, seed=3.0, th=0.035)
        shingle(b, (1.00, 0.20, 0.74), (0.70, 0.33, 0.93), 0.14, 'head', (0.3, 0.7, 0.65), lift=0.07, seed=4.0, glow=True)
        b.spot((1.17, 0.145, 0.635), (0.45, 0.8, 0.4), 0.028, 'head', ring=DK)           # eye
        # fangs: upper row pointing down, lower row pointing up
        for x, y, ln, r in ((1.25, 0.045, 0.13, 0.03), (1.19, 0.10, 0.10, 0.026), (1.11, 0.14, 0.08, 0.022), (1.03, 0.16, 0.07, 0.02)):
            b.spine((x, y, 0.57), (x + 0.02, y * 0.9, 0.57 - ln), r, 'head', c0=L(0.8, 0.72, 0.5), c1=L(0.95, 0.9, 0.7))
        for x, y, ln in ((1.22, 0.04, 0.08), (1.15, 0.10, 0.07), (1.07, 0.13, 0.06)):
            b.spine((x, y, 0.50), (x + 0.01, y, 0.50 + ln), 0.02, 'jaw', c0=L(0.8, 0.72, 0.5), c1=L(0.95, 0.9, 0.7))
    OFF = V((0, 0, 0))
    _K_set(None)
    for s in (1, -1):
        b.side = s
        build_blade(b, s)
    b.side = 1

def build_blade(b, s):
    sfx = '.L' if s > 0 else '.R'
    b1, b2 = 'blade1' + sfx, 'blade2' + sfx
    bone(b1, BP[0], BMID, 'head', s); bone(b2, BMID, BP[-1], b1, s)
    tg0 = bframe(0)[0]
    b.blob(BP[0] - tg0 * 0.05, tg0 * 0.16, 0.16, 0.14, 'head', lambda t, th, co: mix(DK, BARK, 0.3 + 0.4 * t), up=BUP, e=2.4)
    b.tube([BP[0] + tg0 * 0.055, BP[0] + tg0 * 0.085], [(0.125, 0.105), (0.13, 0.11)], b1, ORG_C, up=BUP, mat=SEAM, n=14)

    def bw(t, co):
        w = ss(0.36, 0.56, t)
        return [(b1, 1 - w), (b2, w)]

    def col(t, th, co):
        c = mix(BLADE, mix(BARK, BARK_L, 0.5), ss(0.1, 0.9, sin(th)) * 0.7)
        c = mix(c, BLADE_L, ss(0.25, 0.95, cos(th)))                      # the bright cutting edge
        c = mix(c, TEALC, ss(-0.55, -0.95, cos(th)) * 0.8)                # teal spine
        return mix(c, BLADE_L, ss(0.9, 1.0, t) * 0.6)
    b.tube(BP, BR, bw, col, up=BUP, k=30, n=14, e=1.45, capk=4.0, mat=BLADEM)
    # barbs along the cutting edge
    for t, ln in ((0.26, 0.20), (0.40, 0.30), (0.54, 0.32), (0.68, 0.26), (0.81, 0.17)):
        i = int(t * 100)
        tg, nrm, inn = bframe(i)
        p = BFINE[i] + inn * BRAD[i][0] * 0.72
        tip = p + inn * ln + tg * ln * 0.9
        b.tube([p - tg * 0.05, p + inn * ln * 0.55 + tg * ln * 0.2, tip], [(0.16, 0.04), (0.095, 0.028), (0.008, 0.006)],
               b1 if t < 0.46 else b2, lambda t, th, co: mix(BLADE, BLADE_L, 0.4 + 0.6 * t), up=nrm, n=8, k=7, e=1.6, capk=2.5, mat=BLADEM)
    # green glow along the spine toward the tip, an orange vein on the flat
    idx = list(range(52, 97, 4))
    out = [BFINE[i] - bframe(i)[2] * BRAD[i][0] * 0.93 for i in idx]
    b.tube(out, [0.008] + [0.02] * (len(idx) - 2) + [0.006], b2, LIME, n=6, mat=GLOW, capk=1.5)
    idx = list(range(6, 64, 4))
    vein = [BFINE[i] + bframe(i)[1] * BRAD[i][1] * 0.96 + bframe(i)[2] * BRAD[i][0] * 0.1 for i in idx]
    b.tube(vein, [0.016] * (len(idx) - 1) + [0.005], lambda t, co: bw(0.06 + 0.57 * t, co), ORG_C, n=6, mat=SEAM, capk=1.5)
    for i, r in ((22, 0.024), (34, 0.018)):
        b.spot(BFINE[i] + bframe(i)[1] * BRAD[i][1] * 1.0 - bframe(i)[2] * 0.04, bframe(i)[1], r, b1, ring=BLADE_D)
    drip(b, BFINE[70] - Z * 0.02, 0.09, b2, r=0.01)

# ------------------------------------------------------------------ legs
# q scales the leg's girth, fq its paw. The forelegs are the long heavy ones: elbows back, paws well ahead and out.
LEGS = {'f': dict(hip=V((0.50, 0.80, 1.95)), ankle=V((1.00, 1.30, 0.33)), L1=1.08, L2=1.00, pole=V((-0.7, 0.6, 0.1)),
                  lift=0.30, parent='chest', k=1.75, fq=1.6),
        'h': dict(hip=V((-0.85, 0.60, 1.62)), ankle=V((-1.15, 1.00, 0.28)), L1=0.90, L2=0.82, pole=V((0.8, 0.4, 0.1)),
                  lift=0.20, parent='body', k=1.45, fq=1.35)}
OUTW = V((0, 1, 0))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], g['pole'])
    q, fq = g['k'], g['fq']
    T = V((A.x + 0.32 * fq, A.y + 0.06 * fq, 0.07 * fq))
    up_, lo_, ft = (kind + n + sfx for n in ('up', 'lo', 'foot'))
    bone(up_, H, K, g['parent'], s); bone(lo_, K, A, up_, s); bone(ft, A, T, lo_, s)
    ud, ld = (K - H).normalized(), (A - K).normalized()
    fwd = V((1, 0, 0))
    # upper leg: a chitin column with a bark plate on its outer face
    b.blob(H, ud * 0.17 * q, 0.19 * q, 0.2 * q, up_, chit, e=2.2)
    b.seg(H, K, [(0, (0.17 * q, 0.19 * q)), (0.5, (0.185 * q, 0.21 * q)), (1, (0.15 * q, 0.165 * q))], 8, up_, chit, up=fwd, e=2.5, n=14)
    if kind == 'h':   # thigh shield with an orb
        c = H.lerp(K, 0.38) + OUTW * 0.17 * q
        shingle(b, c - ud * 0.50 + OUTW * 0.02, c + ud * 0.56, 0.40, up_, (0.1, 1, 0.15), th=0.08, lift=0.02, seed=7.0, glow=True, n=14)
        orb(b, c - ud * 0.04 + OUTW * 0.10, (0, 1, 0.2), 0.13, up_)
        for dz, r in ((0.22, 0.04), (0.34, 0.03)):
            b.spot(c + ud * dz + OUTW * 0.11, (0, 1, 0.1), r, up_, ring=BARK_D)
        drip(b, c + ud * 0.40 + OUTW * 0.11, 0.15, up_, r=0.015)
    else:
        shingle(b, H.lerp(K, 0.15) + OUTW * 0.17 * q, H.lerp(K, 1.05) + OUTW * 0.15 * q, 0.17 * q, up_, (0.1, 1, 0.1), th=0.05, seed=8.0, glow=True)
    # knee
    b.blob(K, ud * 0.13 * q, 0.17 * q, 0.17 * q, lo_, lambda t, th, co: mix(BARK_D, BARK, 0.5), mat=BARKM, e=2.3)
    # lower leg: a bark bracer flaring to the foot, a glowing band above the ankle, spikes up the back
    keys = [(0, (0.14 * q, 0.14 * q)), (0.3, (0.18 * q, 0.19 * q)), (0.8, (0.195 * q, 0.205 * q)), (1, (0.16 * q, 0.16 * q))]
    b.seg(K, A, keys, 10, lo_, barkcol(9.0 + (kind == 'h')), up=fwd, e=3.2, n=14, mat=BARKM,
          mod=lambda t, th: 1 + 0.05 * abs(cos(th * 2)) ** 6)
    b.seg(K.lerp(A, 0.86), K.lerp(A, 0.895), [(0, (0.188 * q, 0.198 * q)), (1, (0.188 * q, 0.198 * q))], 2, lo_, ORG_C, up=fwd, e=3.2, n=14, mat=SEAM)
    back = -fwd
    sq = q / 1.25
    for t, ln in ((0.10, 0.30), (0.40, 0.25), (0.68, 0.19)):
        d = (OUTW * 0.7 + back * 0.7).normalized()
        p = K.lerp(A, t) + d * 0.15 * q
        b.tube([p - ld * 0.05 * sq, p + d * ln * sq * 0.5 - ld * ln * sq * 0.05, p + d * ln * sq * 0.9 + ld * ln * sq * -0.5],
               [(0.10 * sq, 0.065 * sq), (0.065 * sq, 0.045 * sq), (0.006, 0.006)],
               lo_, lambda t, th, co: mix(BARK, BARK_L, t), up=d, n=8, k=7, capk=2.0, mat=BARKM)
    if kind == 'f':   # layered plates down the outer front of the bracer, with nodules and a drip
        fo = (OUTW * 0.75 + fwd * 0.65).normalized()
        for t0, t1, w in ((0.50, -0.06, 0.20), (0.98, 0.42, 0.22)):
            shingle(b, K.lerp(A, t0) + fo * 0.19 * q, K.lerp(A, t1) + fo * 0.20 * q, w, lo_, fo, th=0.05, lift=0.07, seed=15.0 + t0, glow=True)
        orb(b, K.lerp(A, 0.50) + fo * 0.25 * q, fo, 0.075, lo_, cushion=False)
        b.spot(K.lerp(A, 0.66) + fo * 0.25 * q, fo, 0.035, lo_, ring=BARK_D)
        drip(b, K.lerp(A, 0.72) + fo * 0.24 * q, 0.14, lo_, r=0.013)
    else:
        b.spot(K.lerp(A, 0.5) + (OUTW * 0.5 + fwd * 0.85).normalized() * 0.195 * q, OUTW * 0.5 + fwd * 0.85, 0.045, lo_, ring=BARK_D)
    # foot: a broad armoured paw with three claws
    d = (T - A).normalized()
    sd = V((-d.y, d.x, 0)).normalized()
    b.tube([A - d * 0.14 * fq - Z * 0.05 * fq, A.lerp(T, 0.35) - Z * 0.05 * fq, T], [(0.19 * fq, 0.15 * fq), (0.24 * fq, 0.14 * fq), (0.19 * fq, 0.065 * fq)], ft,
           barkcol(11.0), up=Z, k=8, n=14, e=2.8, mat=BARKM)
    shingle(b, A.lerp(T, 1.0) + Z * 0.05 * fq, A - d * 0.05 + Z * 0.12 * fq, 0.17 * fq, ft, (0.3, 0, 1), th=0.03, lift=0.03, seed=12.0, glow=True)
    for sg, ln in ((1, 0.22 * fq), (0, 0.27 * fq), (-1, 0.22 * fq)):
        p = T + sd * sg * 0.13 * fq - d * (0.03 + 0.02 * abs(sg)) * fq
        tip = V((p.x + d.x * ln + sd.x * sg * 0.05, p.y + d.y * ln + sd.y * sg * 0.05, 0.012))
        b.tube([p, p.lerp(tip, 0.5) + Z * 0.06 * fq, tip], [(0.075 * fq, 0.07 * fq), (0.055 * fq, 0.055 * fq), (0.005, 0.005)], ft,
               lambda t, th, co: mix(L(0.22, 0.17, 0.12), L(0.50, 0.44, 0.30), t), n=8, k=7, capk=2.0, mat=HORN)

def _K_set(v):
    global _K
    _K = v

def build_pauldron(b, s):
    """Front shoulder guard: a big domed bark shield with a crest plate, moss and an orb, on its own bone."""
    b.side = s
    name = 'paul' + ('.L' if s > 0 else '.R')
    bone(name, (0.50, 0.80, 2.13), (0.50, 1.20, 2.33), 'chest', s)
    up = V((0.10, 0.84, 0.53)).normalized()
    c = V((0.52, 0.93, 2.06))
    ax = V((0.40, 0.0, -0.03))
    lump(b, c, ax, 0.38, 0.24, name, barkcol(13.0), up, mat=BARKM, n=18, k=11, bump=0.05)
    b.tube([c + ax * f - up * 0.04 for f in (-0.8, 0, 0.8)], [(0.28, 0.03), (0.40, 0.03), (0.28, 0.03)], name, ORG_C,
           up=up, k=7, n=12, mat=SEAM)
    shingle(b, c + V((0.30, 0.02, 0.30)), c + V((-0.46, 0.05, 0.44)), 0.25, name, (0, 0.55, 0.85), lift=0.09, seed=14.0, glow=True, th=0.06)
    moss(b, c + up * 0.21 + V((-0.12, 0, 0.06)), up, 0.17, name)
    orb(b, c + up * 0.21 + V((0.06, 0, -0.04)), up, 0.13, name)
    b.spot(c + up * 0.19 + V((0.28, 0, -0.10)), up, 0.04, name, ring=BARK_D)
    b.spot(c + up * 0.18 + V((-0.20, 0, -0.15)), up, 0.035, name, ring=BARK_D)
    drip(b, c + V((0.08, 0.16, -0.34)), 0.20, name, r=0.016)
    drip(b, c + V((-0.18, 0.14, -0.30)), 0.12, name, r=0.012)


def build(b):
    build_trunk(b)
    build_head(b)
    for s in (1, -1):
        build_pauldron(b, s)
        build_leg(b, s, 'f')
        build_leg(b, s, 'h')
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth (world units)
MOUND_C, MOUND_R, MOUND_H = V((0.22, 0, 0)), (1.68, 1.12), 0.85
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
    """The heap of earth the behemoth lies under and three clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=5, k=1 / G)
        clods(b, CLODS, MOUND_C, 1.20, 0.11, EARTH[:2], k=1 / G)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 26
STRIDE, DUTY = 0.84, 0.68
PHASE = {('h', 1): 0.0, ('f', 1): 0.25, ('h', -1): 0.5, ('f', -1): 0.75}   # lateral sequence: three feet always down

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        g = LEGS[kind]
        out.append(dict(bones=tuple(kind + n + sfx for n in ('up', 'lo', 'foot')),
                        pole=(g['pole'].x, g['pole'].y * s, g['pole'].z), ph=ph, lift=g['lift'], s=s, droop=20))
    return out

def walk(f):
    """A slow four-beat walk: the trunk sinks onto each front foot as it lands and leans over the supporting side."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    sway = cos(w - 2 * pi * 0.22)                 # +1: weight over the left legs
    dip = -cos(2 * (w - 2 * pi * 0.31))           # -1 just after a front foot lands
    fk = {   # heavy: the whole trunk rolls over the supporting side and drops as each forefoot takes the load
        'body': (Rz(d(2.4) * sin(w + 0.4)) @ Rx(d(-3.6) * sway) @ Ry(d(1.4) * sin(2 * w - 1.0)),
                 (0, 0.075 * sway, 0.03 * sin(2 * (w - 2 * pi * 0.06)))),
        'chest': (Rz(d(-3.6) * sin(w + 0.4)) @ Rx(d(-2.4) * sin(w - 2 * pi * 0.4)) @ Ry(d(2.4) * -dip), (0, 0, 0.05 * dip)),
        'neck': (Rz(d(2.5) * sin(w - 0.3)) @ Ry(d(3.5) * sin(2 * w - 2.6)),),
        'head': (Rz(d(3.0) * sin(w - 0.9)) @ Rx(d(3.5) * sin(w - 0.6)) @ Ry(d(3.5) * sin(2 * w - 3.2)),),
        'jaw': (Ry(d(4.0) * (0.5 + 0.5 * sin(2 * w - 3.6))),),
    }
    for i, (amp, lag) in enumerate(((3.5, 0.9), (5.5, 1.6), (7.5, 2.3))):
        fk['tail%d' % (i + 1)] = (Rz(d(amp) * sin(w - lag)) @ Ry(d(amp * 0.5) * sin(2 * w - lag - 1.0)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = PHASE[('f', s)]
        fk['blade1' + sfx] = (Rz(s * d(3.5) * sin(2 * w - 3.4)) @ Ry(d(2.5) * sin(2 * w - 3.8)),)
        fk['blade2' + sfx] = (Rz(s * d(2.2) * sin(2 * w - 4.2)),)
        fk['paul' + sfx] = (Ry(d(6.0) * sin(2 * pi * (phi + ph) + 0.6)), (0, 0, 0.012 * sin(2 * pi * (phi + ph) + 2.0)))
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.03)), {}

def attack(f):
    """Kaiser Blades Cleave: the head and blades rear up to the left (0-9), sweep across the front to the right
    (9-13, lowest in front), hang there (to 16) and come back to the rest pose at 26. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

    def sw(lag=0.0):   # the swing: +1 wound up to the left, -1 swept through to the right
        return c([(9, 1.0, 's'), (13, -1.0, 'i'), (16, -0.86, 'o')], lag)
    rear = c([(8, 1.0, 's'), (12, -0.22, 'i'), (16, -0.12, 'o')])
    up = c([(10, 0.0, 's'), (13, 1.0, 's'), (17, 0.8, 'o')])      # keeps the cut clear of the ground     # +1 reared up, -1 pressed down into the cut
    fk = {
        'body': (Rz(d(6) * sw()) @ Ry(d(-4) * rear),
                 (c([(9, -0.14, 's'), (13, 0.20, 'i'), (16, 0.16, 'o')]), 0.05 * sw(), 0.03 * rear)),
        'chest': (Rz(d(10) * sw()) @ Rx(d(5) * sw()) @ Ry(d(-8) * rear),),
        'neck': (Rz(d(18) * sw(0.3)) @ Ry(d(-14) * rear),),
        'head': (Rz(d(20) * sw(0.6)) @ Rx(d(8) * sw(0.6)) @ Ry(d(-12) * rear - d(4) * up),),
        'jaw': (Ry(d(c([(8, 18, 's'), (12, 26, 's'), (17, 4, 'o')]))),),
    }
    for i, amp in enumerate((7, 11, 15)):
        fk['tail%d' % (i + 1)] = (Rz(d(-amp) * sw(1.0 + i)) @ Ry(d(-amp * 0.5) * c([(9, 1, 's'), (14, -0.6, 'i')], i)),)
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.9 if s > 0 else 1.5      # the right blade leads the cut, the left one follows it through
        spread = c([(8, 1.0, 's'), (12.5, -0.75, 'i'), (16, -0.3, 'o')])   # wide open, then snapping shut through the cut
        fk['blade1' + sfx] = (Rz(d(17) * sw(lag) + s * d(15) * spread) @ Ry(d(-16) * rear - d(6) * up),)
        fk['blade2' + sfx] = (Rz(d(11) * sw(lag + 0.5) + s * d(6) * spread) @ Ry(d(-7) * rear),)
        scales['blade2' + sfx] = 1 + c([(9.5, 0.0, 's'), (12, 0.22, 'i'), (14.5, 0.0, 'o')], lag - 0.9)
        fk['paul' + sfx] = (Ry(d(-6) * rear) @ Rx(s * d(4) * abs(sw())),)
    return fk, planted, scales

def trail(sfx):
    """The outer two thirds of a blade, from the armature's current pose."""
    def seg(frame):
        pb = bpy.data.objects['stag_behemothRig'].pose.bones
        a, m, t = pb['blade1' + sfx].head, pb['blade2' + sfx].head, pb['blade2' + sfx].tail
        return a.lerp(m, 0.55), t.copy()
    return seg

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48
SFX = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Breathing loop from and to the rest pose: the trunk swells and sinks, the head swings slowly from side to
    side, the jaw works, the blades open and close once and the tail sways."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.5) * sin(w)), (0, 0, 0.018 * sin(w))),
          'chest': (Ry(d(-0.8) * sin(w)), (0, 0, 0.012 * sin(w))),
          'neck': (Rz(d(3.0) * sin(w)) @ Ry(d(1.5) * osc(w, 0.7)),),
          'head': (Rz(d(4.0) * sin(w)) @ Rx(d(2.0) * osc(w, 0.5)),),
          'jaw': (Ry(d(6.0) * (0.5 - 0.5 * cos(2 * w))),)}
    for i, (amp, lag) in enumerate(((3.0, 0.5), (4.5, 1.1), (6.0, 1.7))):
        fk['tail%d' % (i + 1)] = (Rz(d(amp) * osc(w, lag)) @ Ry(d(amp * 0.4) * osc(w, lag + 0.8)),)
    for s, sfx in SFX:
        fk['blade1' + sfx] = (Rz(s * d(5.0) * (0.5 - 0.5 * cos(w))) @ Ry(d(1.5) * osc(w, 0.9)),)
        fk['blade2' + sfx] = (Rz(s * d(3.0) * (0.5 - 0.5 * cos(w))),)
        fk['paul' + sfx] = (Ry(d(2.0) * osc(w, 0.4 if s > 0 else 0.9)), (0, 0, 0.008 * sin(w)))
    return fk, planted, {'blade2.L': 1.0, 'blade2.R': 1.0}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the trunk lies SINK lower (world units), the feet are pulled in
# and down and the head is thrown back, so that only the plates of the hump stand out of the heap and the two blade
# tips out of the ground in front of it.
SINK, NOSE = 1.35, 3.0
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((0.6 * cos(a), 0.5 * sin(a), 0.2)) for a in (1.2, 3.3, 5.2)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0, rear=0.0, spread=0.0, stir=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes legs, head and
    blades dig with phase w; lift, yaw, pitch and roll (degrees) move the trunk on top; rear lifts head and blades
    out of the earth (negative: presses them down), spread opens the blades, stir (degrees) turns them a little."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (0, 0, lift - SINK * u)),
          'chest': (Ry(d(-6 * rear)), (0, 0, 0)),
          'neck': (Ry(d(-18 * u - 9 * rear + 5 * churn * sin(w))),),
          'head': (Ry(d(-14 * u - 8 * rear + 5 * churn * sin(w + 1.0))),),
          'jaw': (Ry(d(8 * churn * (0.5 + 0.5 * sin(2 * w)) + 20 * max(rear, 0.0))),)}
    for i, amp in enumerate((4, 6, 8)):
        fk['tail%d' % (i + 1)] = (Rz(d(amp * churn * sin(w - 0.7 * (i + 1)))),)
    for s, sfx in SFX:
        o = 0.0 if s > 0 else pi
        fk['blade1' + sfx] = (Rz(s * d(14 * spread + 9 * churn * sin(w + o) + stir)) @ Ry(d(-26 * u - 12 * rear)),)
        fk['blade2' + sfx] = (Rz(s * d(6 * spread + 0.6 * stir)) @ Ry(d(-8 * u)),)
        fk['paul' + sfx] = (Ry(d(5 * churn * sin(w + o))), (0, 0, 0))

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.35 * u   # the feet fold in under the trunk
        off = V((pull.x, pull.y, -1.25 * u)) + churn * V((0.16 * sin(ph), 0, 0.16 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {'blade2.L': 1.0, 'blade2.R': 1.0}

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
    """From the rest pose: the behemoth braces, digs with churning legs and scything blades and sinks, shaking,
    while the heap grows and three clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, curve([(0, 0, 's'), (4, 0.07, 's'), (11, 0, 's')], f),
                                yaw=3.0 * churn * sin(2 * pi * f / 5), roll=2.5 * churn * sin(2 * pi * f / 7))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (25, 1.10, 'o'), (ENTER_FRAMES, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 6 * i, 9, CLOD_FROM[i], apex=1.0 + 0.2 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the hump heaves slowly in the heap and the blade tips stir."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.02 * sin(w), pitch=0.6 * sin(w), roll=0.5 * osc(w, 0.9), stir=3.0 * osc(2 * w, 0.7),
                                rear=0.06 * osc(w, 1.2))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

BA_HIT = 10.5

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the heap heaves as the buried behemoth throws its head up, the blades rise
    out of the earth wide open (0-7), snap shut and down across the front (7-10.5), hang, and sink back."""
    rear = bc([(7, 1.0, 's'), (BA_HIT, -0.35, 'i'), (14, -0.25, 'o')], f)
    fk, foot, scales = burrowed(1.0, lift=bc([(7, 0.22, 's'), (BA_HIT, 0.05, 'i'), (14, 0.04, 'o')], f),
                                pitch=bc([(7, -4, 's'), (BA_HIT, 3, 'i'), (14, 2, 'o')], f), rear=rear,
                                spread=bc([(7, 1.0, 's'), (BA_HIT, -0.8, 'i'), (14, -0.4, 'o')], f))
    earth(fk, scales, 1.0 + bc([(7, 0.05, 's'), (13, 0.015, 'o')], f), 1.0 + bc([(7, 0.22, 's'), (BA_HIT, 0.02, 'i'), (14, 0.05, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5.5 + 1.5 * i if i in (0, 2) else -99, 8, CLOD_FROM[i], apex=0.55)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap swells and bursts, the behemoth heaves itself up with churning legs and
    shakes the earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (18, 0.09, 's'), (25, -0.03, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=3.5 * shake * sin(2 * pi * f / 4),
                                roll=3.0 * shake * sin(2 * pi * f / 5))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2 * i, 9, CLOD_FROM[i], apex=1.1 - 0.2 * (i % 2))
    return fk, foot, scales

FXC = (0.12, 1.0, 0.18)
BFX = dict(clip='BurrowedAttack', color=FXC,
           trails=[dict(seg=trail('.L'), window=(8.5, 13.0), reach=1.0, fade=5.5),
                   dict(seg=trail('.R'), window=(8.5, 13.0), reach=1.0, fade=5.5)])


UNIT = dict(
    slug='stag_behemoth',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/stag_behemoth_idle.png',
    describe='a massive four-legged armoured beetle-beast covered in overlapping brown bark plates, with two huge scythe-blade mandibles at its head',
    paint_style='thick overlapping dark brown bark-like armour plates with wood grain and thin glowing orange seams, a few teal-green iridescent plates, patches of moss and roots, glowing green sap orbs, dark bronze scythe blades with green edges. Dark, muted colours.',
    build=build,
    frame=((0.5, 0.0, 1.05), 3.3),
    materials=MATS,
    limb_bones=('fup', 'flo', 'ffoot', 'hup', 'hlo', 'hfoot', 'paul'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=(0.12, 1.0, 0.18),
             trails=[dict(seg=trail('.L'), window=(10.5, 16.5), reach=1.0, fade=5.5),
                     dict(seg=trail('.R'), window=(10.0, 16.0), reach=1.0, fade=5.5)]),
        BFX],
)
run(UNIT, __file__)
