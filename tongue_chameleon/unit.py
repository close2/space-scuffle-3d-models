"""Tongue Chameleon (sylvan_swarm): a flying lizard with leaf wings, a plated back and a tail curled into a spiral.
It has no weapon; the Attack clip is its Abduct cast (the tongue shoots out). Run: ../kit/unit.sh tongue_chameleon nopaint stills"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *
from clipkit import *
from math import exp

# ------------------------------------------------------------------ palette and materials
SKIN = L(0.24, 0.74, 0.42); SKIN_L = L(0.56, 0.90, 0.48); SKIN_D = L(0.12, 0.56, 0.44)
BELLYC = L(0.80, 0.86, 0.46)
PLATE = L(0.50, 0.42, 0.50); PLATE_D = L(0.36, 0.31, 0.40); PLATE_L = L(0.70, 0.60, 0.58); RUST = L(0.93, 0.52, 0.16)
MEMB = L(0.40, 0.78, 0.30); MEMB_L = L(0.70, 0.92, 0.38); MEMB_E = L(0.62, 0.48, 0.28)
SPAR = L(0.50, 0.40, 0.36); SPAR_L = L(0.76, 0.62, 0.42)
PINK = L(0.95, 0.52, 0.56); PINK_D = L(0.70, 0.30, 0.36)
VINE = L(0.62, 0.90, 0.22)
CASQUE = L(0.80, 0.70, 0.40)

MATS = MATERIALS + [
    dict(name='Membrane', rough=0.45, coat=0.25),              # wings: plain colour, the paint supplies the veins
    dict(name='Wet', rough=0.25, coat=0.8),                    # tongue and mouth
    dict(name='Pupil', color=L(0.06, 0.03, 0.02), rough=0.2),
]
MEMBM, WET, PUPIL = 6, 7, 8
# paint pass: the constant lime of the buds read as flat neon beside the painted skin, so it is darker and glows less
MATS[GLOW] = dict(name='Glow', color=L(0.42, 0.86, 0.22), emit=0.75, rough=0.3)
UNDER = L(0.30, 0.47, 0.29)      # wing undersides: no paint view sees them, so they take the paint's dull leaf green
YV = V((0, 1, 0))

# Framing: the kit frames on the largest extent, which is the wing span; the game camera sees the span at about
# two thirds of its length, so it counts less when run() asks (same as ../dread_gargoyle).
FRAME, TIGHT = 0.70, 0.84
_bounds = unitkit.bounds

def _frame_bounds(ob):
    lo, hi = _bounds(ob)
    if sys._getframe(1).f_code.co_name == 'run':
        c, h = (lo + hi) / 2, (hi - lo) / 2
        h *= TIGHT
        h.y *= FRAME
        lo, hi = c - h, c + h
    return lo, hi
unitkit.bounds = _frame_bounds

# ------------------------------------------------------------------ trunk: neck, body and tail as one path in the XZ plane
CS, R0, TURNS, NS = V((-1.20, 0, 1.88)), 0.46, 1.5, 78       # tail spiral: centre, outer radius, turns, samples
PHI0 = radians(-105)

def _spiral(q):
    turns = TURNS * q
    phi, r = PHI0 - 2 * pi * turns, R0 * exp(-0.916 * turns)
    return V((CS.x + r * cos(phi), 0, CS.z + r * sin(phi)))

_ctrl = [V((x, 0, z)) for x, z in ((0.95, 1.33), (0.62, 1.36), (0.25, 1.37), (-0.2, 1.36), (-0.6, 1.345), (-1.0, 1.37))]
PTS = cr(_ctrl + [_spiral(0)], 50)
ISP = len(PTS) - 1
PTS += [_spiral(i / NS) for i in range(1, NS + 1)]
ARC = [0.0]
for _p0, _p1 in zip(PTS, PTS[1:]):
    ARC.append(ARC[-1] + (_p1 - _p0).length)

def at(a):
    """Point and unit tangent (toward the tail) of the trunk at arc length a."""
    a = max(0.0, min(ARC[-1] - 1e-6, a))
    i = max(j for j in range(len(ARC) - 1) if ARC[j] <= a)
    f = (a - ARC[i]) / (ARC[i + 1] - ARC[i])
    tg = (PTS[min(i + 2, len(PTS) - 1)] - PTS[max(i - 1, 0)]).normalized()
    return PTS[i].lerp(PTS[i + 1], f), tg

def arc_x(x):
    for i in range(ISP):
        if PTS[i + 1].x <= x:
            f = (PTS[i].x - x) / (PTS[i].x - PTS[i + 1].x)
            return ARC[i] + f * (ARC[i + 1] - ARC[i])
    return ARC[ISP]

def arc_turn(tn):
    return ARC[ISP + round(tn / TURNS * NS)]

A_SP = ARC[ISP]
RKEYS = [(0, (0.20, 0.19)), (arc_x(0.62), (0.26, 0.235)), (arc_x(0.25), (0.31, 0.27)), (arc_x(-0.2), (0.26, 0.225)),
         (arc_x(-0.6), (0.185, 0.17)), (arc_x(-1.0), (0.14, 0.135)), (A_SP, (0.112, 0.11)), (ARC[-1], (0.042, 0.042))]

def trad(a):
    return keyed(RKEYS, a)

def dorsal(tg):
    return YV.cross(tg).normalized()

TAIL = ['tail%d' % i for i in range(1, 8)]
CHAIN = [('neck', 0.0), ('body', arc_x(0.62)), ('hips', arc_x(0.1)), ('tail1', arc_x(-0.55)), ('tail2', arc_x(-0.95)),
         ('tail3', A_SP)] + [('tail%d' % (4 + i), arc_turn(0.3 * (i + 1))) for i in range(4)]

def wchain(a, bw=0.06):
    s = [1.0] + [ss(aj - bw, aj + bw, a) for _, aj in CHAIN[1:]] + [0.0]
    return [(CHAIN[i][0], s[i] * (1 - s[i + 1])) for i in range(len(CHAIN)) if s[i] * (1 - s[i + 1]) > 1e-4]

def dominant(a):
    return max(wchain(a), key=lambda w: w[1])[0]

def skin(d, x):
    """Body colour from dorsalness d (-1 belly .. 1 back) with a soft mottle along x."""
    m = 0.5 + 0.5 * sin(x * 19.0) * sin(d * 4.0 + x * 7.0)
    c = mix(SKIN, SKIN_L, 0.55 * m * ss(-0.6, 0.3, d))
    c = mix(c, SKIN_D, ss(0.35, 0.95, d) * 0.75)
    return mix(c, BELLYC, ss(-0.25, -0.8, d))

def build_trunk(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    heads = [at(a)[0] for _, a in CHAIN] + [PTS[-1]]
    hb = heads[2]
    bone('body', hb, heads[1], 'root')
    bone('neck', heads[1], heads[0], 'body')
    bone('hips', hb, heads[3], 'body')
    for i in range(3, len(CHAIN)):
        bone(CHAIN[i][0], heads[i], heads[i + 1], CHAIN[i - 1][0])
    ma = ISP + 2
    b.tube(PTS[:ma], [trad(a) for a in ARC[:ma]], lambda t, co: wchain(ARC[round(t * (ma - 1))]),
           lambda t, th, co: skin(sin(th), co.x), n=20, e=2.2, mat=lambda t, th: BELLYM if sin(th) < -0.55 else CHITIN)
    mb = len(PTS) - ISP
    b.tube(PTS[ISP:], [trad(a)[0] for a in ARC[ISP:]], lambda t, co: wchain(ARC[ISP + round(t * (mb - 1))]),
           lambda t, th, co: skin(-cos(th), co.x + co.z), n=14, up=YV, capk=1.5,
           mat=lambda t, th: BELLYM if cos(th) > 0.55 else CHITIN)

def build_plates(b):
    """Overlapping pointed back plates from the nape to the first quarter turn of the tail."""
    b.side = 1

    def pcol(t, th, co):
        c = mix(PLATE_D, PLATE, ss(0.0, 0.5, t))
        c = mix(c, PLATE_L, ss(0.7, 0.97, abs(cos(th))) * 0.8)
        return mix(c, RUST, ss(0.5, 1.0, t) * (0.35 + 0.65 * ss(0.3, 1.0, sin(th))))
    a, end = 0.10, arc_turn(0.22)
    while a < end:
        p, tg = at(a)
        dn, r = dorsal(tg), trad(a)
        w, ln = r[0] * 0.95, r[0] * 1.6 + 0.06
        b.tube([p + dn * r[1] * 0.80 - tg * ln * 0.45, p + dn * r[1] * 1.04 - tg * ln * 0.10,
                p + dn * r[1] * 1.30 + tg * ln * 0.30, p + dn * r[1] * 1.66 + tg * ln * 0.68],
               [(w * 0.6, 0.02), (w, 0.045), (w * 0.8, 0.04), (0.03, 0.014)], dominant(a), pcol,
               up=dn, k=9, n=12, e=2.5, bend=-0.42, capk=1.2)
        a += ln * 0.56

def build_tail_leaves(b):
    """Leaf scales on the outer side of the spiral, pointing toward the tail tip."""
    n = 13
    for i in range(n):
        tn = 0.24 + (TURNS - 0.30) * i / (n - 1)
        a = arc_turn(tn)
        p, tg = at(a)
        out, r = -dorsal(tg), trad(a)[0]
        for s in (1, -1):
            b.side = s
            base = p + out * r * 0.8 + V((0, r * 0.4, 0)) - tg * 0.03
            b.leaf(base, base + tg * (0.14 + r * 1.5) + out * 0.035 + V((0, r * 0.45, 0)), 0.045 + r * 0.6,
                   dominant(a), out + V((0, 0.7, 0)), 2, curl=0.12)
    b.side = 1

def build_vines(b):
    """Two vines wound round the body with glowing buds, a few leaves and slime drips."""
    b.side = 1
    for a0, a1, q0, turns, sgn in ((arc_x(0.72), arc_x(-0.75), 0.6, 1.6, 1), (arc_x(0.5), arc_x(-0.45), 2.6, 1.2, -1)):
        m = 60
        arcs = [a0 + (a1 - a0) * i / (m - 1) for i in range(m)]
        pts, outs = [], []
        for i, a in enumerate(arcs):
            p, tg = at(a)
            dn, r = dorsal(tg), trad(a)
            q = q0 + sgn * turns * 2 * pi * i / (m - 1)
            o = YV * r[0] * cos(q) + dn * r[1] * sin(q)
            pts.append(p + o * 1.05)
            outs.append(o.normalized())
        b.tube(pts, [0.02] * m, lambda t, co, arcs=arcs: wchain(arcs[round(t * (m - 1))]),
               lambda t, th, co: mix(VINE, GREEN, 0.35 + 0.35 * sin(t * 40)), n=6, mat=MEMBM)
        for i in range(4, m - 3, 5):
            if outs[i].z > -0.45:      # buds only where they can be seen
                b.spot(pts[i] + outs[i] * 0.004, outs[i], 0.04 if i % 2 else 0.03, dominant(arcs[i]))
        for i in range(8, m - 6, 13):
            tg = (pts[i + 1] - pts[i - 1]).normalized()
            b.leaf(pts[i], pts[i] + tg * 0.13 + outs[i] * 0.10 + outs[i].cross(tg) * 0.09, 0.06, dominant(arcs[i]), outs[i], 3)
    for x, ln in ((0.40, 0.07), (-0.05, 0.05)):
        for s in (1, -1):
            b.side = s
            r = trad(arc_x(x))
            p = V((x, r[0] * 0.93, 1.37 + r[1] * 0.3))
            b.tube([p + Z * 0.05, p - Z * ln * 0.5, p - Z * ln], [0.009, 0.008, 0.016], dominant(arc_x(x)), LIME, n=8, k=7,
                   mat=GLOW, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ head, jaw and tongue
HP, HS = V((0.95, 0, 1.33)), 1.38       # the head is laid out at a small size and scaled about its neck joint

def H(x, y, z):
    return HP + (V((x, y, z)) - HP) * HS

def HR(*r):
    return tuple(x * HS for x in r) if len(r) > 1 else r[0] * HS

T0, T1 = H(0.98, 0, 1.225), H(1.36, 0, 1.135)        # tongue: hidden root in the skull, tip between the jaws
TDIR = (T1 - T0).normalized()

def build_head(b):
    b.side = 1
    bone('head', PTS[0], H(1.5, 0, 1.215), 'neck')
    bone('jaw', H(1.08, 0, 1.19), H(1.45, 0, 1.03), 'head')
    bone('tongue', T0, T1, 'head')
    bone('tongue_tip', T1, T1 + TDIR * 0.09, 'tongue')

    def hcol(t, th, co):
        c = skin(sin(th) * 0.9, co.x * 1.7)
        c = mix(c, SKIN_L, ss(0.55, 1.0, t) * 0.4)
        return mix(c, PINK_D, ss(-0.5, -0.8, sin(th)) * ss(0.42, 0.55, t))
    b.tube([H(0.90, 0, 1.335), H(1.03, 0, 1.33), H(1.18, 0, 1.305), H(1.33, 0, 1.27), H(1.44, 0, 1.235), H(1.50, 0, 1.215)],
           [HR(0.14, 0.13), HR(0.215, 0.175), HR(0.205, 0.16), HR(0.15, 0.105), HR(0.10, 0.07), HR(0.06, 0.045)], 'head', hcol,
           k=18, n=22, e=2.3)
    # lower jaw, hanging open
    b.tube([H(1.04, 0, 1.20), H(1.2, 0, 1.135), H(1.34, 0, 1.075), H(1.46, 0, 1.03)],
           [HR(0.15, 0.055), HR(0.165, 0.05), HR(0.125, 0.04), HR(0.06, 0.03)], 'jaw',
           lambda t, th, co: mix(mix(BELLYC, SKIN, ss(-0.9, -0.1, sin(th))), PINK, ss(0.25, 0.6, sin(th)) * ss(0.98, 0.8, abs(cos(th)))),
           k=12, n=16, e=2.4, mat=lambda t, th: WET if sin(th) > 0.3 else BELLYM)
    # tongue: a fat shaft that the Attack clip stretches, and a club tip that keeps its size
    b.tube([T0, T0.lerp(T1, 0.5), T1 + TDIR * 0.02], [HR(0.06, 0.045), HR(0.06, 0.045), HR(0.05, 0.04)], 'tongue',
           lambda t, th, co: mix(PINK_D, PINK, ss(-0.4, 0.6, sin(th))), n=12, k=7, mat=WET)
    b.blob(T1 + TDIR * 0.06, TDIR * 0.09, HR(0.062), HR(0.038), 'tongue_tip',
           lambda t, th, co: mix(PINK, L(1.0, 0.72, 0.70), ss(0.4, 1.0, t)), n=12, k=8, mat=WET)
    # casque: a scuted rim round the back of the head, leaning back at the crown
    m = 41
    ring = []
    for i in range(m):
        phi = radians(-35 + 250 * i / (m - 1))
        ring.append(H(0.965 - 0.11 * max(sin(phi), 0.0), 0.222 * cos(phi), 1.325 + 0.20 * sin(phi)))
    b.tube(ring, [HR(0.02, 0.052)] * m, 'head',
           lambda t, th, co: mix(mix(CASQUE, SKIN, 0.35), CASQUE, 0.5 + 0.5 * sin(t * pi * 18)), up=(1, 0, 0), n=10,
           mod=lambda t, th: 0.85 + 0.25 * sin(t * pi * 18) ** 2, mat=HORN)
    # leaf crest
    b.leaf(H(1.02, 0, 1.47), H(0.84, 0, 1.80), HR(0.10), 'head', (1, 0, 0.4), 5)
    for s in (1, -1):
        b.side = s
        b.leaf(H(1.0, 0.03, 1.47), H(0.80, 0.14, 1.70), HR(0.075), 'head', (0.8, 0.5, 0.4), 4)
        b.leaf(H(1.08, 0.02, 1.46), H(0.98, 0.10, 1.70), HR(0.06), 'head', (1, 0.3, 0.3), 4)
        b.leaf(H(1.13, 0.12, 1.13), H(0.98, 0.20, 1.02), HR(0.05), 'jaw', (0.2, 0.7, -0.6), 3)
        # eye: amber ball in a skin turret, slit pupil, brow ridge
        E, d = H(1.20, 0.165, 1.335), V((0.30, 1.0, 0.38)).normalized()
        R = HR(0.092)
        b.blob(E - d * R * 0.55, d * R * 1.08, R * 1.14, R * 1.14, 'head', lambda t, th, co: mix(SKIN_D, mix(SKIN, CASQUE, 0.4), t), n=16, k=10)
        b.blob(E, d * R, R, R, 'head',
               lambda t, th, co: mix(L(0.80, 0.36, 0.05), L(1.0, 0.76, 0.16), ss(0.45, 0.95, t)), n=18, k=12, mat=EYE)
        v = (Z - d * d.z).normalized()
        b.blob(E + d * R * 0.89, v * R * 0.6, R * 0.17, R * 0.2, 'head', (0.01, 0.01, 0.01), up=d, n=8, k=8, mat=PUPIL)
        b.tube([E + V((0.11, 0.03, 0.02)) * HS, E + V((0.05, 0.06, 0.09)) * HS, E + V((-0.04, 0.05, 0.105)) * HS,
                E + V((-0.12, 0.02, 0.06)) * HS], [HR(0.018), HR(0.026), HR(0.026), HR(0.018)], 'head', mix(CASQUE, TAN, 0.4),
               n=8, k=10, mat=HORN)
        b.blob(H(1.455, 0.035, 1.25), (0.02, 0, 0), 0.016, 0.01, 'head', SKIN_D, n=6, k=5)
    b.side = 1

# ------------------------------------------------------------------ wings
SH, WR = V((0.40, 0.25, 1.44)), V((0.36, 1.02, 1.50))
BK = V((-0.52, 0.19, 1.38))                               # where the arm membrane meets the flank
F1T, F2T = WR + V((-1.02, -0.30, -0.03)), WR + V((-1.16, 0.60, -0.02))
JN, T3 = WR + V((-0.34, 0.68, 0.02)), WR + V((-0.96, 1.30, -0.02))
UJ = (JN - WR).length / ((JN - WR).length + (T3 - JN).length)

def lead(u):
    """Point on the leading finger (wrist, joint, tip) at length fraction u."""
    return WR.lerp(JN, u / UJ) if u < UJ else JN.lerp(T3, (u - UJ) / (1 - UJ))

def panel(b, P, W, col, nu, nv, size, th=0.005):
    """A thin two-sided membrane: P(u, v) -> point, W(u, v) -> bone weights, col(u, v, top) -> colour, u, v in 0..1.
    The rim is shared by both sides; each side is its own atlas chart of `size` (width along v, height along u)."""
    def nrm(u, v):
        e = 0.02
        n = (P(min(u + e, 1), v) - P(max(u - e, 0), v)).cross(P(u, min(v + e, 1)) - P(u, max(v - e, 0)))
        n = n.normalized() if n.length > 1e-9 else Z.copy()
        return n if n.z >= 0 else -n
    grid = {}
    for i in range(nu + 1):
        for j in range(nv + 1):
            u, v = i / nu, j / nv
            p, w = P(u, v), W(u, v)
            wf = lambda t, co, w=w: w
            if i in (0, nu) or j in (0, nv):
                grid[i, j, 1] = grid[i, j, -1] = b.vert(p, col(u, v, True), wf, 0)
            else:
                n = nrm(u, v)
                grid[i, j, 1] = b.vert(p + n * th, col(u, v, True), wf, 0)
                grid[i, j, -1] = b.vert(p - n * th, col(u, v, False), wf, 0)
    wd, ht = size
    for sd in (1, -1):
        b.charts.append([wd, ht, []])
        if sd < 0:
            PANELS.append((b.charts[-2], b.charts[-1]))
        for i in range(nu):
            for j in range(nv):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if sd < 0:
                    q.reverse()
                vs = [grid[a, c, sd] for a, c in q]
                if len(set(vs)) < 3:
                    continue
                auv = [(c / nv * wd, a / nu * ht) for a, c in q]
                b.face(vs, [(x / 0.5, y / 0.5) for x, y in auv], MEMBM, auv)

PANELS = []     # (upper chart, lower chart) of every membrane

_pack_atlas = unitkit.Builder.pack_atlas

def _pack_atlas_outward(self):
    """The kit's normal recalculation cannot tell the inside of a paper-thin shell and turned two of the three
    membranes of each wing inside out (upper layer facing down), so the top paint view never reached them. This
    turns such panels back before the atlas is packed."""
    import bmesh
    self.bm.normal_update()
    for top, bot in PANELS:
        if sum(f.normal.z * f.calc_area() for f in top[2]) < 0:
            bmesh.ops.reverse_faces(self.bm, faces=top[2] + bot[2])
    self.bm.normal_update()
    return _pack_atlas(self)
unitkit.Builder.pack_atlas = _pack_atlas_outward

def mcol(edge, spar, vein):
    """Membrane colour from 0..1 measures: edge (toward the trailing edge), spar (near a finger), vein (0 on a vein)."""
    c = mix(MEMB, MEMB_L, 0.75 * (1 - spar) ** 1.5)
    c = mix(c, mix(SKIN, SKIN_D, 0.6), ss(0.35, 1.0, spar) * 0.8)
    c = mix(c, MEMB_L, ss(0.12, 0.0, vein) * 0.85)
    return mix(c, MEMB_E, ss(0.45, 1.0, edge) * 0.9)

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    arm, f1, f2, f3, f3b = ('%s%s' % (n, sfx) for n in ('arm', 'f1', 'f2', 'f3', 'f3b'))
    bone(arm, SH, WR, 'body', s)
    bone(f1, WR, F1T, arm, s); bone(f2, WR, F2T, arm, s); bone(f3, WR, JN, arm, s); bone(f3b, JN, T3, f3, s)
    # arm, hand and two claws
    b.blob(SH, (0, 0.12, 0.01), 0.15, 0.12, 'body', lambda t, th, co: skin(0.2 + 0.5 * sin(th), co.x))
    b.seg(SH, WR, [(0, (0.11, 0.11)), (0.3, (0.095, 0.10)), (0.8, (0.06, 0.065)), (1, (0.065, 0.07))], 12, arm,
          lambda t, th, co: mix(skin(sin(th) * 0.8, co.y * 1.3), SKIN_L, 0.25 * t), n=12, e=2.2)
    b.blob(WR + V((0.02, 0, 0)), (0.085, 0, -0.01), 0.085, 0.065, arm, mix(SKIN, SKIN_L, 0.4), n=10)
    for dy, tip in ((-0.035, V((0.26, -0.09, -0.20))), (0.04, V((0.28, 0.07, -0.16)))):
        p = WR + V((0.06, dy, -0.02))
        b.spine(p, WR + tip, 0.044, arm, c0=L(1.0, 0.80, 0.30), c1=ORANGE, mid=WR + V((tip.x * 0.75, tip.y * 0.6, -0.03)))
    # fingers: jointed spars with a spike or a point at the end
    def fcol(t, th, co):
        return mix(mix(SKIN, SPAR, ss(0.05, 0.22, t)), SPAR_L, 0.7 * sin(pi * t * 3) ** 8)
    knob = lambda t, th: 1 + 0.45 * sin(pi * t * 3) ** 8
    for bn, p0, p1, r0, r1 in ((f1, WR, F1T, 0.032, 0.018), (f2, WR, F2T, 0.034, 0.018), (f3, WR, JN, 0.04, 0.03)):
        b.seg(p0, p1, [(0, (r0, r0)), (1, (r1, r1))], 19, bn, fcol, n=8, mod=knob)
    b.blob(JN, (JN - WR).normalized() * 0.04, 0.042, 0.042, f3b, SPAR_L, n=8)
    b.tube([JN, JN.lerp(T3, 0.5), T3], [0.03, 0.022, 0.005], f3b,
           lambda t, th, co: mix(mix(SPAR, SPAR_L, 0.6 * sin(pi * t * 2) ** 8), PLATE_D, ss(0.6, 1.0, t)), n=8, k=14, capk=3.0,
           mat=HORN)
    for bn, p0, p1 in ((f1, WR, F1T), (f2, WR, F2T)):
        d = (p1 - p0).normalized()
        b.spine(p1 - d * 0.03, p1 + d * 0.17 + Z * 0.02, 0.03, bn, c0=L(0.95, 0.70, 0.30), c1=ORANGE)

    # membranes: arm panel (flank, arm, first finger) and two fans between the fingers
    def PA(u, v):
        return SH.lerp(WR, u).lerp(BK.lerp(F1T, u), v * (1 - 0.22 * sin(pi * u)))

    def WA(u, v):
        return [(f1, u * u * v + (1 - v) * u ** 6), (arm, (1 - v) * (1 - u ** 6)), ('body', v * (1 - u * u))]
    panel(b, PA, WA, lambda u, v, top: mix(mcol(v * (0.6 + 0.4 * sin(pi * u)), max(1 - v * 3, ss(0.8, 1, u)),
                                                abs(((u * 3 + 0.5) % 1) - 0.5)), UNDER, 0.0 if top else 0.7),
          9, 8, (0.8, 0.8))
    U0 = 0.05

    def fan(A, B, sc, wfn, nu, size):
        def P(u, v):
            u = U0 + (1 - U0) * u
            return WR + (A(u).lerp(B(u), v) - WR) * (1 - sc * sin(pi * v) * u ** 1.5) + Z * 0.03 * sin(pi * v) * u

        def col(u, v, top):
            c = mcol(u ** 1.5 * (0.45 + 0.55 * sin(pi * v)), abs(2 * v - 1) ** 2, abs(((v * 4 + 0.5) % 1) - 0.5))
            return c if top else mix(c, UNDER, 0.7)
        panel(b, P, lambda u, v: wfn(U0 + (1 - U0) * u, v), col, nu, 12, size)
    fan(lambda u: WR.lerp(F1T, u), lambda u: WR.lerp(F2T, u), 0.16, lambda u, v: [(f1, 1 - v), (f2, v)], 10, (0.9, 1.0))

    def wc(u, v):
        wb = ss(UJ - 0.08, UJ + 0.08, u)
        return [(f2, 1 - v), (f3, v * (1 - wb)), (f3b, v * wb)]
    fan(lambda u: WR.lerp(F2T, u), lead, 0.22, wc, 15, (0.9, 1.6))

def build(b):
    build_trunk(b)
    build_plates(b)
    build_tail_leaves(b)
    build_vines(b)
    build_head(b)
    for s in (1, -1):
        build_wing(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
d = radians

def wings(fk, arm_deg, fing_deg, tip_deg, lags=(0.0, 0.15, 0.3)):
    """Wing angles in degrees, positive up: arm about the shoulder, fingers and outer tip on top of it. Each of the
    three is a function of a lag, so the wave runs from the shoulder outward and from the rear finger forward."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['arm' + sfx] = (Rx(s * d(arm_deg(0.0))),)
        for n, lag in zip(('f1', 'f2', 'f3'), lags):
            fk[n + sfx] = (Rx(s * d(fing_deg(lag))),)
        fk['f3b' + sfx] = (Rx(s * d(tip_deg(0.0))),)

def walk(f):
    """Gliding flight: one slow wing beat per loop that ripples outward, the body sinking as the wings rise, a wave
    running down the tail."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    fk = {
        'body': (Ry(d(2.5) * sin(w + 0.9)), (0, 0, -0.07 * sin(w))),
        'neck': (Ry(-d(3.0) * sin(w + 0.4)),),
        'head': (Ry(-d(2.5) * sin(w - 0.2)),),
        'jaw': (Ry(d(3.0) * sin(w - 0.8)),),
        'hips': (Rz(d(3.0) * sin(w + 0.6)) @ Ry(d(2.0) * sin(w - 0.4)),),
    }
    for i, n in enumerate(TAIL):
        fk[n] = (Rz(d(2.5 + 0.4 * i) * sin(w - 0.55 * (i + 1))) @ Ry(d(2.2) * sin(w - 0.5 * i - 1.0)),)
    wings(fk, lambda lag: 5 + 16 * sin(w - lag), lambda lag: 12 * sin(w - 1.1 - lag), lambda lag: 11 * sin(w - 2.1))
    # the tongue's scale is keyed here too: a channel without keys would keep the Attack clip's last stretch
    return fk, planted, {'tongue': 1.0, 'tongue_tip': 1.0}

REACH = 3.3   # the tongue's stretch at full length (rest length 0.54): it stays inside the game view

def attack(f):
    """Abduct: rear back with the wings up and the jaw dropping (0-4), head and wings snap forward (4-5.5), the
    tongue shoots out in a straight line from the held head (5.5-8.5), sticks (8.5-11), reels in (11-17) and
    everything eases into the rest pose at 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        # head, neck and body hold still from 5.5 to 11, so the tongue and its glow run along one line
        'body': (Ry(d(c([(4, -6, 's'), (5.5, 3, 'i'), (11, 3, 's')]))),
                 (c([(4, -0.15, 's'), (5.5, 0.12, 'i'), (11, 0.12, 's')]), 0, c([(4, 0.07, 's'), (5.5, -0.03, 'i'), (11, -0.03, 's')]))),
        'neck': (Ry(d(c([(4, -13, 's'), (5.5, 4, 'i'), (11, 4, 's')]))),),
        'head': (Ry(d(c([(4, -10, 's'), (5.5, 1, 'i'), (11, 1, 's')]))),),
        'jaw': (Ry(d(c([(4, 15, 's'), (7, 24, 's'), (16, 12, 's')]))),),
        'hips': (Ry(d(c([(4, 5, 's'), (7.5, -6, 'i'), (13, 2, 'o')]))),),
        'tongue': (Rz(d(c([(8.5, 0, 's'), (9.5, 2.0, 's'), (11, -1.5, 's'), (13, 0.8, 's'), (15, 0, 's')]))),),
    }
    for i, n in enumerate(TAIL):
        fk[n] = (Ry(d(c([(4, 3.5, 's'), (8, -5.5, 'i'), (14, 2.0, 'o')], 0.35 * i))),)
    wings(fk, lambda lag: c([(4, 22, 's'), (7, -17, 'i'), (12, -7, 'o')]),
          lambda lag: c([(4.5, 12, 's'), (8, -13, 'i'), (13, -3, 'o')], lag * 3),
          lambda lag: c([(5.5, 11, 's'), (9, -14, 'i'), (14, 3, 'o')]))
    k = curve([(0, 1, 's'), (5.5, 1, 's'), (8.5, REACH, 'o'), (11, REACH * 0.97, 's'), (17, 1, 's'), (ATTACK_FRAMES, 1, 's')], f)
    return fk, planted, {'tongue': k, 'tongue_tip': 1.0 / k}

def tongue_seg(axis):
    """Effect segment across the tongue tip, along `axis` (0: sideways, 1: upright), for a ribbon swept by the cast."""
    def seg(frame):
        arm = bpy.data.objects['tongue_chameleonRig']
        tip, root = arm.pose.bones['tongue_tip'].head.copy(), arm.pose.bones['tongue'].head.copy()
        dr = (tip - root).normalized()
        n = YV if axis == 0 else dr.cross(YV).normalized()
        return tip - n * 0.14, tip + n * 0.14
    return seg


# ------------------------------------------------------------------ Idle
IDLE_FRAMES, CAST_FRAMES = 48, 30

def idle(f):
    """Hovering on the spot, from and to the rest pose: two soft wing beats per loop rippling outward, the body
    rising on each downstroke, the head turning to one side and back with the jaw working, the tail's coil
    swaying and tightening."""
    w = 2 * pi * f / IDLE_FRAMES
    fk = {
        'body': (Ry(d(3.0) * osc(2 * w, 0.9)) @ Rx(d(2.5) * sin(w)), (0, 0, -0.08 * sin(2 * w))),
        'neck': (Rz(d(9) * sin(w)) @ Ry(-d(3.0) * osc(2 * w, 0.4)),),
        'head': (Rz(d(16) * sin(w)) @ Ry(d(4.0) * osc(2 * w, 0.2)),),
        'jaw': (Ry(d(9.0) * (0.5 - 0.5 * cos(2 * w))),),
        'hips': (Rz(d(5.0) * osc(w, 0.6)) @ Ry(d(3.0) * osc(2 * w, 0.4)),),
        'tongue': (Matrix.Identity(4),),
    }
    for i, n in enumerate(TAIL):
        fk[n] = (Rz(d(4.0 + 0.6 * i) * osc(w, 0.55 * (i + 1))) @ Ry(d(3.0) * osc(2 * w, 0.5 * i + 1.0)),)
    wings(fk, lambda lag: 15 * osc(2 * w, lag), lambda lag: 11 * osc(2 * w, 1.1 + lag), lambda lag: 10 * osc(2 * w, 2.1))
    return fk, planted, {'tongue': 1.0, 'tongue_tip': 1.0}

# ------------------------------------------------------------------ Cast: Blinding Cloud
SPIT = 10.0                         # pose frame at which the glob leaves the mouth
CLOUD_AT = V((1.88, 0, 0.12))       # where it lands and the cloud spreads
GLOB_FLIGHT = 6.0                   # frames in the air
CLOUDC = (0.55, 0.22, 0.02)         # murky orange, against the green of Abduct
CLOUDP = (0.80, 0.55, 0.15)
CLOUD_TONES = ((0.32, 0.12, 0.02), (0.42, 0.19, 0.03), (0.52, 0.29, 0.06))   # the cloud's puffs: low, middle, top

def cast(f):
    """Blinding Cloud: the chameleon rears up with the wings raised high, the neck drawn back and the mouth shut
    (0-8), then whips neck and head forward and down with the jaw wide open and the wings beating down, spitting
    a glob in a high arc (release at 10); it hangs there while the cloud spreads on the ground ahead and eases
    into the rest pose at 30. The tongue stays in the mouth."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(8, -15, 's'), (11, 6, 'i'), (18, 3, 's')]))),
                 (c([(8, -0.16, 's'), (11, 0.10, 'i'), (18, 0.05, 's')]), 0, c([(8, 0.20, 's'), (11, 0.02, 'i'), (18, 0.04, 's')]))),
        'neck': (Ry(d(c([(8, -20, 's'), (10.5, 12, 'i'), (18, 5, 's')]))),),
        'head': (Ry(d(c([(8, -18, 's'), (10.5, 14, 'i'), (18, 5, 's')]))),),
        'jaw': (Ry(d(c([(7, -2, 's'), (10, 34, 'i'), (15, 26, 's'), (22, 4, 's')]))),),
        'hips': (Ry(d(c([(8, 10, 's'), (12, -8, 'i'), (19, 3, 'o')]))),),
        'tongue': (Matrix.Identity(4),),
    }
    for i, n in enumerate(TAIL):
        fk[n] = (Ry(d(c([(8, 6, 's'), (12.5, -8, 'i'), (19, 3, 'o')], 0.4 * i))),)
    wings(fk, lambda lag: c([(8, 34, 's'), (11.5, -24, 'i'), (17, -8, 'o'), (23, 6, 's')]),
          lambda lag: c([(8.5, 16, 's'), (12, -18, 'i'), (18, -4, 'o')], lag * 3),
          lambda lag: c([(9, 14, 's'), (12.5, -18, 'i'), (19, 4, 'o')]))
    return fk, planted, {'tongue': 1.0, 'tongue_tip': 1.0}

_spit = []

def _mouth():
    arm = bpy.data.objects['tongue_chameleonRig']
    return arm.pose.bones['tongue'].head.copy()

def spit_glob(perp_, w_):
    """One blade of the spat glob, flying in an arc from the mouth (where it is at the release) to CLOUD_AT."""
    def seg(fr):
        if not _spit:
            _spit.append(_mouth())
        u = max(0.0, min(1.0, (fr - (SPIT + 1)) / GLOB_FLIGHT))
        p = toss(_spit[0], CLOUD_AT, 0.55, u)
        return p + V((0, perp_[0], perp_[1])) * w_, p - V((0, perp_[0], perp_[1])) * w_
    return seg

# ------------------------------------------------------------------ effect objects of this unit's own
# The kit's effects are ribbons and sparks. An effect may carry `extra=fn`: fn(coll) adds objects of its own to the
# effect's collection (videos and strips only, never the .glb).
_build_fx = unitkit.build_fx

def _build_fx_extra(arm, spec):
    coll = _build_fx(arm, spec)
    if spec.get('extra'):
        hidden_, coll.hide_render = coll.hide_render, False
        spec['extra'](coll)
        coll.hide_render = hidden_
    return coll

unitkit.build_fx = _build_fx_extra

def _shade(name):
    """A new material with helpers: returns (node tree, new(type), link, math(op, a, b))."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree

    def math(op, a, b=0.0, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    return m, nt, nt.nodes.new, nt.links.new, math

def cloud_puffs(at, R, H, t0, end, tones, seed=3, wind=(0.04, 0.16)):
    """The Blinding Cloud as a heap of soft puffs: five low ones in a ring, three above them and one on top, each
    a lumpy ball that is dense where it faces the viewer and clear at its outline, so that they melt into one
    another. They burst out of the ground point `at` from scene frame t0 (higher ones a little later), billow
    (each swells and shrinks at its own pace and turns), drift with the wind and rise slowly, and thin out over
    the last frames before `end`. R, H: the cloud's radius and height; tones: colours of the three levels."""
    def make(coll):
        import random
        rng = random.Random(seed)
        me = bpy.data.meshes.new('FxPuff')
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:   # lumps, so that the sun shades a puff unevenly
            p = v.co
            v.co = p * (1 + 0.10 * sin(3.1 * p.x + 1.0) * sin(2.7 * p.y + 2.0) + 0.08 * sin(4.3 * p.z + 3.1 * p.x))
        bm.to_mesh(me); bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        m, nt, new, link, math = _shade('FxPuff')
        lw = new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        geo, oi, tc = new('ShaderNodeNewGeometry'), new('ShaderNodeObjectInfo'), new('ShaderNodeTexCoord')
        nz = new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 3.0
        link(tc.outputs['Object'], nz.inputs['Vector'])
        xyz = new('ShaderNodeSeparateXYZ'); link(geo.outputs['Position'], xyz.inputs[0])
        soft = math('POWER', math('SUBTRACT', 1.0, lw.outputs[1], clamp=True), PUFF_SOFT)      # 1 facing the viewer, 0 at the outline
        wisp = math('ADD', 0.20, math('MULTIPLY', nz.outputs[0], 1.3), clamp=True)
        low = math('DIVIDE', xyz.outputs['Z'], 0.16, clamp=True)                               # no hard line where a puff meets the ground
        alpha = math('MULTIPLY', math('MULTIPLY', soft, wisp), math('MULTIPLY', low, oi.outputs['Alpha']))
        alpha = math('MULTIPLY', alpha, math('SUBTRACT', 1.0, geo.outputs['Backfacing']), clamp=True)
        df, em, add = new('ShaderNodeBsdfDiffuse'), new('ShaderNodeEmission'), new('ShaderNodeAddShader')
        link(oi.outputs['Color'], df.inputs['Color']); link(oi.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = PUFF_GLOW
        link(df.outputs[0], add.inputs[0]); link(em.outputs[0], add.inputs[1])
        tr, mx = new('ShaderNodeBsdfTransparent'), new('ShaderNodeMixShader')
        link(alpha, mx.inputs[0]); link(tr.outputs[0], mx.inputs[1]); link(add.outputs[0], mx.inputs[2])
        link(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        me.materials.append(m)
        puffs = [(R * 0.56 * rng.uniform(0.85, 1.1), 2 * pi * (i + rng.uniform(-0.3, 0.3)) / 5, H * 0.24 * rng.uniform(0.8, 1.2),
                  R * 0.50 * rng.uniform(0.85, 1.1), 0) for i in range(5)]
        puffs += [(R * 0.26 * rng.uniform(0.8, 1.2), 2 * pi * (i + rng.uniform(-0.3, 0.3)) / 3 + 0.6, H * 0.55 * rng.uniform(0.9, 1.1),
                   R * 0.42 * rng.uniform(0.9, 1.1), 1) for i in range(3)]
        puffs.append((R * 0.06, 0.0, H * 0.78, R * 0.31, 2))
        for r, a, z, size, level in puffs:
            o = bpy.data.objects.new('FxPuff', me)
            coll.objects.link(o)
            delay, ph, pace, spin = 1.1 * level + rng.uniform(0, 1.0), rng.uniform(0, 2 * pi), rng.uniform(0.55, 0.95), rng.uniform(-0.09, 0.09)
            rot = [rng.uniform(0, 2 * pi) for _ in range(3)]
            fr = t0 - 1.0
            while fr <= end + 1e-6:
                u = max(0.0, fr - t0 - delay)
                g = 1 - (1 - min(1.0, u / 5.0)) ** 2                       # bursts out, then eases
                k = size * (0.2 + 0.8 * g) * (1 + 0.02 * u) * (1 + 0.13 * sin(ph + pace * u) * g)
                out = r * (0.25 + 0.75 * g) * (1 + 0.015 * u)
                o.location = V(at) + V((cos(a) * out + wind[0] * u / 10, sin(a) * out + wind[1] * u / 10, (z - at[2]) * g + 0.014 * u * (1 + level)))
                o.scale = (k * 1.1, k * 1.1, k * (0.82 + 0.10 * sin(ph + 1.5 + pace * u)))
                o.rotation_euler = (rot[0], rot[1], rot[2] + spin * u)
                dens = max(0.0, min(1.0, u / 2.0, (end - fr) / PUFF_FADE))
                o.color = (*tones[level], dens)
                for path in ('location', 'scale', 'rotation_euler', 'color'):
                    o.keyframe_insert(path, frame=fr)
                fr += 0.5
    return make

PUFF_SOFT, PUFF_GLOW, PUFF_FADE = 1.5, 0.18, 4.0   # how fast a puff clears toward its outline; its own glow; frames of thinning out

def cast_trails():
    f0 = SPIT + 1
    t0 = f0 + GLOB_FLIGHT - 0.5
    out = [dict(seg=lambda fr: (_mouth(), _mouth() + V((0.10 * cos(fr * 4), 0.10 * sin(fr * 4), 0.05))), window=(6.0, f0 + 0.5), reach=1.0,
                sparks=0.05, fade=2.5)]
    for a in (0.0, pi / 2):
        out.append(dict(seg=spit_glob((cos(a), sin(a)), 0.17), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0, fade=2.4))
    out.append(dict(seg=spit_glob((0.7, 0.7), 0.06), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0.10, fade=6.0, spark_size=1.3, color=CLOUDP))
    def motes(fr):   # a point circling in the cloud; no ribbon (reach 0), only its sparks
        a = 2 * pi * fr / 2.5
        p = CLOUD_AT + V((cos(a) * 0.55, sin(a) * 0.55, 0.35 + 0.25 * sin(2.3 * a)))
        return p, p
    out.append(dict(seg=motes, window=(t0 + 1, CAST_FRAMES - 3.0), reach=0.0, sparks=0.30, fade=1.0, spark_size=1.5, color=CLOUDP))
    return out

UNIT = dict(
    slug='tongue_chameleon',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/tongue_chameleon_idle.png',
    describe='a flying green chameleon lizard with two leaf-veined bat wings and a tail curled into a spiral',
    paint_style='emerald green scaly skin with a yellow-green belly, a row of overlapping purple-grey back plates with rusty orange tips, light green leaf-veined wing membranes with tan trailing edges on brown jointed finger bones with orange spikes and golden hand claws, lime vines with glowing lime buds wound round the body, leaf scales on the curled tail, a tan scuted head rim with a crest of leaves, big amber eyes with slit pupils, pink open mouth and tongue.',
    materials=MATS,
    build=build,
    limb_bones=('arm', 'f1', 'f2', 'f3'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.2),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[dict(clip='Attack', color=(0.25, 1.0, 0.2),
             trails=[dict(seg=tongue_seg(0), window=(6.5, 12.5), reach=1.0, sparks=0.03),
                     dict(seg=tongue_seg(1), window=(6.5, 12.5), reach=1.0, sparks=0.0)]),
        dict(clip='Cast', color=CLOUDC, trails=cast_trails(),
             extra=cloud_puffs(CLOUD_AT, 0.72, 0.85, SPIT + 1 + GLOB_FLIGHT - 0.5, CAST_FRAMES + 1, CLOUD_TONES))],
)
run(UNIT, __file__)
