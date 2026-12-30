"""Blood Well (nocturne_coven gas extractor, footprint 3 x 3 cells = 3 x 3 m, about 1.7 m tall): a low round well of
near-black stone over a swirling pool of glowing blood. A stepped plinth, a wall with pointed-arch panels that hold
bone bat-skulls, and a wide flat rim with glowing red runes and steel spikes. Four buttress piers stand on the axes;
on each crouches a winged stone gargoyle facing the pool, and sagging iron chains run from gargoyle to gargoyle over
the blood. Between the piers four banded clamps sit astride the rim, each with a gargoyle-head spout. No weapon, so
no fx_muzzle.
Run: ../../kit/unit.sh buildings/blood_well stills clip=Idle clip=Construct

The building is the same all round (four-fold), so it is not turned: piers on the axes, clamps on the diagonals;
it is mirror-symmetric about the XZ plane, so the mirrored side paint view holds.
Idle: the pool turns a quarter per loop (its pattern is four-fold, so the loop is seamless) and heaves, a bright
core rises through its surface and sinks, bubbles swell and pop, gargoyles breathe, turn their heads and flex their
wings, chains sway.
Construct: plinth, pier feet and a dark floor; the wall rises with the rim riding on it, piers follow, clamps,
bat-skulls and spikes come out of the stone, gargoyles grow and unfold, chains run out, the blood wells up through
the floor and the runes light last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.150, 0.150, 0.170); ST_D = L(0.065, 0.065, 0.078); ST_L = L(0.29, 0.29, 0.32)   # near-black charcoal stone
GARG = L(0.21, 0.21, 0.235); GARG_D = L(0.09, 0.09, 0.105); MEMB = L(0.20, 0.10, 0.10); MEMB_D = L(0.10, 0.05, 0.055)
BONE = L(0.74, 0.68, 0.50); BONE_D = L(0.40, 0.34, 0.22); TAN = L(0.50, 0.45, 0.33)
CLOTH = L(0.48, 0.07, 0.09); CLOTH_D = L(0.24, 0.03, 0.05)
IRON = L(0.27, 0.19, 0.16); IRON_D = L(0.12, 0.085, 0.075); STEEL = L(0.34, 0.33, 0.35)
LIT = L(0.55, 0.05, 0.04)                                           # stone lit by the pool
P_DD = L(0.20, 0.01, 0.02); P_D = L(0.42, 0.02, 0.03); P_M = L(0.74, 0.04, 0.04); P_L = L(1.0, 0.12, 0.08); P_H = L(1.0, 0.22, 0.15)
RUNE_C = L(1.0, 0.13, 0.08); RUNE_E = L(0.85, 0.05, 0.04)
STONE, BONEM, IRONM, POOLM, RUNEM = range(5)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.6, coat=0.05),
    dict(name='Iron', rough=0.5, coat=0.0, metallic=0.6),
    dict(name='Blood', emit=0.24, rough=0.12, coat=1.0, paint=False),     # the pool, its core and the bubbles
    dict(name='Rune', emit=0.55, rough=0.4, coat=0.0, paint=False),       # runes and eyes
]
D = pi / 180
ZP = 0.55                               # the pool's level
R_IN, R_OUT = 0.95, 1.31                # the wall's inner and outer radius
Z_RIM = 0.80                            # the rim's top
PIER_TOP = 0.93
QUAD = [i * 90 * D for i in range(4)]           # piers
DIAG = [(45 + i * 90) * D for i in range(4)]    # clamps
PANELS = [(q, (q * 90 + off) * D) for q in range(4) for off in (24.5, 65.5)]   # wall panels between pier and clamp

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tan_(a): return V((-sin(a), cos(a), 0))

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

# ------------------------------------------------------------------ helpers
def flat(b):
    for f in b.charts[-1][2]:
        f.smooth = False

def loft(b, rings, bone_, col, mat=0, caps=(True, True), smooth=False):
    """Hard-edged solid through closed polygon rings (each a list of n points); col is a colour or fn(i, j, position)."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = col if callable(col) else (lambda i, j, co: col)
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + max(1e-4, sum((rings[i][j] - rings[i - 1][j]).length for j in range(n)) / n))
    wide = max(rings, key=lambda r: sum((r[(j + 1) % n] - r[j]).length for j in range(n)))
    us = [0.0]
    for j in range(n):
        us.append(us[-1] + (wide[(j + 1) % n] - wide[j]).length)
    vs = [[b.vert(p, cf(i, j, p), bone_, i / max(m - 1, 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    if m > 1:
        b.charts.append([us[-1], per[-1], []])
        for i in range(m - 1):
            for j in range(n):
                j1 = (j + 1) % n
                uv = ((us[j], per[i]), (us[j + 1], per[i]), (us[j + 1], per[i + 1]), (us[j], per[i + 1]))
                b.face((vs[i][j], vs[i][j1], vs[i + 1][j1], vs[i + 1][j]), uv, mat, uv)
                b.charts[-1][2][-1].smooth = smooth
    for end, on in ((0, caps[0]), (m - 1, caps[1])):
        if not on:
            continue
        r = rings[end]
        c = sum(r, V((0, 0, 0))) / n
        e1 = (r[0] - c).normalized()
        nr = V((0, 0, 0))
        for j in range(n):
            nr += (r[j] - c).cross(r[(j + 1) % n] - c)
        e2 = nr.normalized().cross(e1)
        R = max((p - c).length for p in r)
        uv = [((p - c).dot(e1) + R, (p - c).dot(e2) + R) for p in r]
        b.charts.append([2 * R, 2 * R, []])
        order = range(n) if end else range(n - 1, -1, -1)
        b.face([vs[end][j] for j in order], [uv[j] for j in order], mat, [uv[j] for j in order])
        b.charts[-1][2][-1].smooth = False

def rect(a, r0, r1, w, z, w1=None):
    """Rectangle at angle a from radius r0 to r1, half width w (w1 at the outer end), at height z."""
    u, t, w1 = rad(a), tan_(a), w if w1 is None else w1
    return [u * r0 - t * w + Z * z, u * r1 - t * w1 + Z * z, u * r1 + t * w1 + Z * z, u * r0 + t * w + Z * z]

def spike(b, base, tip, r, bone_, c0, c1, mat=0, n=4):
    b.tube([V(base), V(tip)], [r, r * 0.06], bone_, lambda t, th, co: mix(c0, c1, t), n=n, mat=mat, capk=0.3)
    flat(b)

def stroke(b, p, q, w, nrm, bone_, col, mat=RUNEM, h=0.006):
    """A thin raised bar from p to q on a surface with normal nrm."""
    p, q, nrm = V(p), V(q), V(nrm).normalized()
    d = (q - p).normalized()
    s = d.cross(nrm).normalized() * w / 2
    p, q = p - d * w * 0.3, q + d * w * 0.3
    ring = [p - s, q - s, q + s, p + s]
    loft(b, [ring, [x + nrm * h for x in ring]], bone_, col, mat, caps=(False, True))

def skin(b, rows, bone_, colf, mat=0, closed=True):
    """A quad grid through rows[i][j]; colf(i, j, position). closed joins the last column to the first."""
    m, n = len(rows), len(rows[0])
    per = [0.0]
    for i in range(1, m):
        per.append(per[-1] + sum((rows[i][j] - rows[i - 1][j]).length for j in range(0, n, 4)) / len(range(0, n, 4)))
    W = max(sum((r[(j + 1) % n] - r[j]).length for j in range(n if closed else n - 1)) for r in rows)
    b.charts.append([W, per[-1], []])
    vs = [[b.vert(p, colf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    cols = n if closed else n - 1
    for i in range(m - 1):
        for j in range(cols):
            uv = ((j / cols * W, per[i]), ((j + 1) / cols * W, per[i]), ((j + 1) / cols * W, per[i + 1]), (j / cols * W, per[i + 1]))
            b.face((vs[i][j], vs[i][(j + 1) % n], vs[i + 1][(j + 1) % n], vs[i + 1][j]), uv, mat, uv)
    return vs

def chain(b, pts, bone_, step=0.072):
    """Iron links along the polyline pts, alternately flat and upright."""
    pts = [V(p) for p in pts]
    arc = [0.0]
    for p0, p1 in zip(pts, pts[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    cnt = max(2, round(arc[-1] / step))
    for k in range(cnt):
        s = (k + 0.5) / cnt * arc[-1]
        i = max(j for j in range(len(pts) - 1) if arc[j] <= s)
        p = pts[i].lerp(pts[i + 1], (s - arc[i]) / (arc[i + 1] - arc[i]))
        d = (pts[i + 1] - pts[i]).normalized()
        u1 = d.orthogonal().normalized() if abs(d.z) > 0.9 else (Z - d * d.z).normalized()
        up = u1 if k % 2 else d.cross(u1)
        tone = 0.35 + 0.65 * (k % 2)
        b.tube([p - d * step * 0.66, p + d * step * 0.66], [(0.032, 0.012)] * 2, bone_,
               lambda t, th, co, tone=tone: mix(IRON_D, IRON, tone * (0.6 + 0.4 * abs(cos(th)))), n=6, up=up, e=2.6, capk=0.8, mat=IRONM)

# ------------------------------------------------------------------ where things are
def pier_face(z):
    """Radius of a pier's battered outer face at height z."""
    return 1.43 - 0.06 * (z - 0.13) / 0.67

def seat(a):
    return P(1.17, a, PIER_TOP)

def hand(a, sgn):
    return P(0.955, a, PIER_TOP + 0.03) + tan_(a) * sgn * 0.06

def chain_pts(i, k=17):
    h0, h1 = hand(QUAD[i], 1), hand(QUAD[(i + 1) % 4], -1)
    return [h0.lerp(h1, s / (k - 1)) - Z * 0.40 * 4 * (s / (k - 1)) * (1 - s / (k - 1)) for s in range(k)]

BUBBLES = [(0.50, 20 * D, 0.045), (0.66, 205 * D, 0.036), (0.33, 290 * D, 0.030), (0.74, 118 * D, 0.028)]

# ------------------------------------------------------------------ bones (all children of the root unless they ride on a gargoyle)
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.2), 'root')
bone('wall', (0, 0, 0.19), (0, 0, 0.39), 'root')
bone('rim', (0, 0, 0.59), (0, 0, 0.79), 'root')
bone('pool', (0, 0, ZP), (0, 0, ZP + 0.2), 'root')
bone('core', (0, 0, ZP), (0, 0, ZP + 0.1), 'root')
for i, a in enumerate(QUAD):
    bone('pier%d' % i, P(1.2, a, 0.13), P(1.2, a, 0.33), 'root')
    bone('prune%d' % i, P(1.2, a, 0.45), P(1.3, a, 0.45), 'root')
    bone('garg%d' % i, P(1.17, a, 0.88), P(1.17, a, 1.08), 'root')
    c, f, t = seat(a), -rad(a), tan_(a)
    bone('head%d' % i, c + f * 0.10 + Z * 0.42, c + f * 0.25 + Z * 0.44, 'garg%d' % i)
    for sgn, nm in ((1, 'L'), (-1, 'R')):
        s0 = c - f * 0.03 + t * sgn * 0.07 + Z * 0.37
        bone('wing%d%s' % (i, nm), s0, s0 + t * sgn * 0.20 + (Z - f * 0.30).normalized() * 0.30, 'garg%d' % i)
    mid = (hand(a, 1) + hand(QUAD[(i + 1) % 4], -1)) / 2
    bone('chain%d' % i, mid, mid - Z * 0.2, 'root')
    bone('emb%d' % i, P(1.15, a + 45 * D, 0.40), P(1.30, a + 45 * D, 0.40), 'root')
    bone('spk%d' % i, P(1.15, a + 45 * D, 0.70), P(1.15, a + 45 * D, 0.85), 'root')
    bone('rune%d' % i, P(1.15, a + 45 * D, 0.70), P(1.15, a + 45 * D, 0.80), 'root')
for i, a in enumerate(DIAG):
    bone('clamp%d' % i, P(1.15, a, 0.70), P(1.35, a, 0.70), 'root')
for k, (r, a, s) in enumerate(BUBBLES):
    bone('bub%d' % k, P(r, a, ZP), P(r, a, ZP + 0.1), 'root')

# ------------------------------------------------------------------ model
def ring_col(t, th, co):
    r = hypot(co.x, co.y)
    c = stone(co, 0.25 if co.z > Z_RIM - 0.005 else 0.0)
    if r < R_IN + 0.03 and co.z > 0.3:                  # the inside is lit by the pool
        c = mix(c, LIT, 0.40 * ss(Z_RIM + 0.02, ZP - 0.05, co.z))
    return c

def build_ring(b):
    lathe(b, [(0.93, 0.0), (1.40, 0.0), (1.40, 0.09), (1.37, 0.10), (1.37, 0.19), (1.34, 0.20), (0.93, 0.20)], 'base', ring_col, n=64)
    floor = [P(R_IN, 2 * pi * j / 32, 0.0) for j in range(32)]
    loft(b, [floor, [p + Z * 0.05 for p in floor]], 'base', mix(ST_D, (0, 0, 0), 0.5), caps=(False, True))
    lathe(b, [(R_IN, 0.19), (R_OUT, 0.19), (R_OUT, 0.60), (R_IN, 0.60)], 'wall', ring_col, n=64)
    lathe(b, [(R_IN, 0.59), (R_OUT, 0.59), (1.36, 0.65), (1.36, 0.77), (1.335, Z_RIM), (0.975, Z_RIM), (0.945, 0.775)], 'rim', ring_col, n=64)

def build_panels(b):
    for q, am in PANELS:
        u, t, hw = rad(am), tan_(am), 10.5 * D
        shape = [(-1, 0.205), (-1, 0.40), (-0.85, 0.47), (-0.5, 0.535), (0, 0.588), (0.5, 0.535), (0.85, 0.47), (1, 0.40), (1, 0.205)]
        b.tube([P(1.318, am + x * hw, z) for x, z in shape], [(0.022, 0.018)] * len(shape), 'wall',
               lambda t_, th, co: stone(co, 0.5 * ss(-0.2, 0.8, sin(th))), n=4, up=u, e=4.0, capk=0.2)
        flat(b)
        nm = 'emb%d' % q
        c = P(1.325, am, 0.385)
        bcol = lambda t_, th, co: mix(BONE_D, BONE, 0.35 + 0.65 * ss(-0.5, 0.8, sin(th)))
        b.blob(c, Z * 0.058, 0.050, 0.036, nm, bcol, up=u, n=8, k=5, mat=BONEM)                      # the skull
        b.blob(c - Z * 0.058, Z * 0.030, 0.030, 0.026, nm, bcol, up=u, n=6, k=3, mat=BONEM)          # its jaw
        for s in (1, -1):
            spike(b, c + t * s * 0.030 + Z * 0.035 + u * 0.01, c + t * s * 0.080 + Z * 0.115 + u * 0.012, 0.015, nm, BONE_D, BONE, BONEM)
            b.tube([c + t * s * 0.035 + u * 0.002, c + t * s * 0.12 + Z * 0.055 + u * 0.004, c + t * s * 0.215 + Z * 0.035 + u * 0.017],
                   [(0.042, 0.010), (0.050, 0.008), (0.012, 0.005)], nm, lambda t_, th, co: mix(BONE_D, TAN, 0.3 + 0.7 * abs(sin(th))),
                   n=4, up=u, e=2.0, capk=0.3, mat=BONEM)                                           # bat wings
            flat(b)

def build_rim_trim(b):
    rng = random.Random(7)
    for q in range(4):
        for off in (15.0, 21.5, 28.0, 34.5, 55.5, 62.0, 68.5, 75.0):                              # steel spikes on the outer edge
            a = (q * 90 + off) * D
            spike(b, P(1.325, a, Z_RIM - 0.01), P(1.36, a, Z_RIM + 0.085), 0.030, 'spk%d' % q, ST_D, STEEL)
        for off in (17.5, 24.5, 31.5, 58.5, 65.5, 72.5):                                          # rune glyphs on the rim
            a = (q * 90 + off) * D
            u, t = rad(a), tan_(a)
            node = lambda ix, iy: u * (1.155 + 0.068 * iy) + t * 0.042 * ix + Z * (Z_RIM + 0.001)
            cur = (rng.choice((-1, 0, 1)), rng.choice((-1, 1)))
            seen = [cur]
            for _ in range(3):
                opts = [(x, y) for x in (-1, 0, 1) for y in (-1, 0, 1) if (x, y) not in seen and (x != cur[0] or y != cur[1]) and abs(y - cur[1]) + abs(x - cur[0]) > 1]
                nxt = rng.choice(opts)
                stroke(b, node(*cur), node(*nxt), 0.021, Z, 'rune%d' % q, lambda i, j, co: mix(RUNE_E, RUNE_C, i))
                seen.append(nxt)
                cur = nxt

def build_piers(b):
    for i, a in enumerate(QUAD):
        u, t, nm = rad(a), tan_(a), 'pier%d' % i
        loft(b, [rect(a, 0.99, 1.50, 0.31, 0.0), rect(a, 0.99, 1.50, 0.31, 0.10), rect(a, 1.0, 1.47, 0.29, 0.14)], 'base',
             lambda k, j, co: mix(BONE_D, TAN, 0.25 + 0.3 * k), mat=BONEM, caps=(False, True))     # the bone-coloured foot
        loft(b, [rect(a, 1.0, pier_face(0.13), 0.25, 0.13), rect(a, 1.0, pier_face(0.80), 0.24, 0.80)], nm,
             lambda k, j, co: stone(co, 0.15 * k), caps=(False, False))
        loft(b, [rect(a, 0.93, 1.41, 0.27, 0.78), rect(a, 0.93, 1.45, 0.30, 0.82), rect(a, 0.93, 1.45, 0.30, 0.90), rect(a, 0.95, 1.42, 0.28, PIER_TOP)], nm,
             lambda k, j, co: stone(co, 0.12 * k))
        face = lambda x, z, lift=0.004: u * (pier_face(z) + lift) + t * x + Z * z
        if i % 2 == 0:                                                                            # a strip of glowing lozenges
            for z0 in (0.29, 0.47, 0.65):
                ps = [face(0, z0 + 0.085), face(0.062, z0), face(0, z0 - 0.085), face(-0.062, z0)]
                for k in range(4):
                    stroke(b, ps[k], ps[(k + 1) % 4], 0.022, u, 'prune%d' % i, lambda k_, j, co: mix(RUNE_E, RUNE_C, k_))
        else:                                                                                     # a red band, an iron ring and a hanging chain
            zb0, zb1 = 0.50, 0.62
            loft(b, [rect(a, 0.99, pier_face(zb0) + 0.014, 0.262, zb0), rect(a, 0.99, pier_face(zb1) + 0.014, 0.262, zb1)], nm,
                 lambda k, j, co: mix(CLOTH_D, CLOTH, 0.3 + 0.5 * k), caps=(False, True))
            c = face(0, 0.47, 0.03)
            b.tube([c + t * 0.075 * cos(ph) + Z * 0.075 * sin(ph) for ph in [2 * pi * k / 10 + pi / 2 for k in range(11)]], [0.017] * 11, nm,
                   lambda t_, th, co: mix(IRON_D, IRON, 0.5 + 0.5 * sin(th)), n=5, up=u, mat=IRONM, capk=0.1)
            loft(b, [rect(a, pier_face(0.56), pier_face(0.56) + 0.05, 0.035, 0.52), rect(a, pier_face(0.56), pier_face(0.56) + 0.05, 0.035, 0.60)], nm, IRON, mat=IRONM)
            chain(b, [face(0, 0.395, 0.03), face(0, 0.17, 0.035)], nm)

def build_clamps(b):
    for i, a in enumerate(DIAG):
        u, t, nm = rad(a), tan_(a), 'clamp%d' % i
        loft(b, [rect(a, 0.92, 1.40, 0.17, 0.56), rect(a, 0.92, 1.40, 0.17, 0.85), rect(a, 0.95, 1.37, 0.15, 0.88)], nm, lambda k, j, co: stone(co, 0.15 * k))
        loft(b, [rect(a, 0.905, 1.415, 0.066, 0.57), rect(a, 0.905, 1.415, 0.066, 0.865), rect(a, 0.935, 1.385, 0.066, 0.895)], nm,
             lambda k, j, co: mix(CLOTH_D, CLOTH, 0.25 + 0.3 * k))                                 # the red band
        for s in (1, -1):
            spike(b, u * 1.20 + t * s * 0.115 + Z * 0.87, u * 1.20 + t * s * 0.115 + Z * 1.01, 0.034, nm, ST, STEEL)
        d = (u - Z * 0.36).normalized()                                                           # the gargoyle-head spout
        up = d.cross(t).normalized()
        if up.z < 0:
            up = -up
        B = P(1.36, a, 0.70)
        hcol = lambda t_, th, co: mix(GARG_D, GARG, 0.3 + 0.7 * ss(-0.6, 0.7, sin(th)))
        b.tube([B - d * 0.03, B + d * 0.10, B + d * 0.20, B + d * 0.31], [(0.090, 0.080), (0.100, 0.088), (0.072, 0.060), (0.046, 0.034)], nm, hcol,
               n=8, up=up, e=3.0, k=6, capk=0.4)
        b.tube([B + d * 0.10 - up * 0.075, B + d * 0.20 - up * 0.095, B + d * 0.28 - up * 0.10], [(0.058, 0.022), (0.048, 0.018), (0.028, 0.012)], nm,
               lambda t_, th, co: mix(GARG_D, GARG, 0.4), n=6, up=up, e=2.5, capk=0.4)             # the open jaw
        for s in (1, -1):
            spike(b, B + d * 0.05 + t * s * 0.07 + up * 0.05, B - d * 0.05 + t * s * 0.125 + up * 0.15, 0.030, nm, GARG_D, GARG)
            e = B + d * 0.155 + t * s * 0.066 + up * 0.058
            b.blob(e, d * 0.02, 0.016, 0.016, nm, RUNE_C, n=5, k=3, mat=RUNEM)

def build_wing(b, i, sgn, c, f, t):
    nm = 'wing%d%s' % (i, 'L' if sgn > 0 else 'R')
    s_, u_ = t * sgn, (Z - f * 0.30).normalized()
    nn = s_.cross(u_).normalized()
    S = c - f * 0.03 + s_ * 0.07 + Z * 0.37
    W = S + s_ * 0.20 + u_ * 0.30
    dirv = lambda ph: s_ * cos(ph * D) + u_ * sin(ph * D)
    fingers = [(15, 0.30), (-30, 0.37), (-75, 0.37), (-118, 0.34)]
    cols, fr = 13, [0.06, 0.40, 0.72, 1.0]
    def edge_pt(j, k):
        x = j / (cols - 1) * 3
        a0, a1 = fingers[min(int(x), 2)], fingers[min(int(x), 2) + 1]
        w = x - min(int(x), 2)
        return W + dirv(a0[0] + (a1[0] - a0[0]) * w) * (a0[1] + (a1[1] - a0[1]) * w) * (1 - 0.24 * sin(pi * w)) * k
    rings = []
    for k in fr:
        front = [edge_pt(j, k) + nn * 0.007 for j in range(cols)]
        back = [edge_pt(j, k) - nn * 0.007 for j in range(cols - 1, -1, -1)]
        rings.append(front + back)
    def mcol(k, j, co):
        jj = j if j < cols else 2 * cols - 1 - j
        return mix(MEMB_D, mix(MEMB, GARG, 0.6 * (jj % 4 == 0)), 0.35 + 0.65 * fr[k])
    loft(b, rings, nm, mcol)
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.4 + 0.6 * ss(-0.5, 0.8, sin(th)))
    b.tube([S - s_ * 0.03 - u_ * 0.03, W], [0.034, 0.024], nm, gcol, n=5, capk=0.5)
    spike(b, W - u_ * 0.01, W + u_ * 0.10 + s_ * 0.025, 0.020, nm, GARG, BONE_D)                   # the thumb claw
    for ph, ln in fingers[:3]:
        b.tube([W, W + dirv(ph) * ln * 1.03], [0.014, 0.006], nm, gcol, n=4, capk=0.5)

def build_gargoyle(b, i, a):
    c, f, t, nm, hd = seat(a), -rad(a), tan_(a), 'garg%d' % i, 'head%d' % i
    G = lambda fw, sd, up: c + f * fw + t * sd + Z * up
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.25 + 0.75 * ss(c.z, c.z + 0.5, co.z) * (0.6 + 0.4 * ss(-0.6, 0.8, sin(th))))
    b.tube([G(-0.11, 0, 0.09), G(-0.05, 0, 0.25), G(0.05, 0, 0.40)], [(0.120, 0.105), (0.125, 0.105), (0.140, 0.092)], nm, gcol,
           n=10, up=f, k=6, capk=0.6)                                                             # rump to shoulders
    b.blob(G(0.165, 0, 0.465), f * 0.10 - Z * 0.015, 0.092, 0.086, hd, gcol, up=Z, n=10, k=6)     # head
    b.tube([G(0.21, 0, 0.445), G(0.305, 0, 0.42)], [(0.062, 0.050), (0.040, 0.032)], hd, gcol, n=6, up=Z, e=2.6, capk=0.5)
    b.tube([G(0.20, 0, 0.405), G(0.285, 0, 0.375)], [(0.040, 0.016), (0.024, 0.010)], hd, lambda t_, th, co: GARG_D, n=6, up=Z, capk=0.5)   # jaw
    for s in (1, -1):
        spike(b, G(0.13, s * 0.055, 0.51), G(0.07, s * 0.14, 0.67), 0.038, hd, GARG_D, GARG)     # ears
        b.blob(G(0.232, s * 0.036, 0.482), f * 0.016, 0.017, 0.015, hd, RUNE_C, n=5, k=3, mat=RUNEM)   # eyes
        b.tube([G(-0.09, s * 0.10, 0.10), G(0.02, s * 0.15, 0.20), G(0.11, s * 0.155, 0.25)], [0.080, 0.076, 0.056], nm, gcol, n=8, k=5, capk=0.7)   # thigh
        b.tube([G(0.11, s * 0.155, 0.25), G(0.09, s * 0.145, 0.04)], [0.048, 0.034], nm, gcol, n=6, capk=0.6)                                       # shin
        b.tube([G(0.06, s * 0.145, 0.025), G(0.21, s * 0.150, 0.022)], [(0.042, 0.024), (0.034, 0.018)], nm, gcol, n=6, up=Z, e=2.5, capk=0.6)       # foot
        b.tube([G(0.06, s * 0.115, 0.385), G(0.15, s * 0.10, 0.22), G(0.215, s * 0.06, 0.05)], [0.044, 0.036, 0.030], nm, gcol, n=6, k=5, capk=0.7)  # arm
        b.blob(G(0.215, s * 0.06, 0.035), f * 0.035, 0.034, 0.030, nm, gcol, up=Z, n=6, k=4)       # fist on the chain
        build_wing(b, i, s, c, f, t)

def pool_z(r, th):
    return ZP + 0.014 * (1 - (r / 0.97) ** 2) + 0.007 * sin(4 * th - 15 * r) * ss(0.97, 0.6, r) * ss(0.30, 0.50, r)

def pool_col(r, th):
    c = ss(0.97, 0.0, r)
    swirl = ss(-0.6, 0.9, sin(4 * th - 15.0 * r + 0.7 * sin(4 * th + 6 * r)))
    fine = 0.5 + 0.5 * sin(8 * th - 31 * r + 1.0)
    col = mix(P_D, P_M, 0.20 * c + 0.80 * swirl * (0.30 + 0.70 * c))
    col = mix(col, P_L, 0.9 * max(swirl ** 2 * ss(0.15, 0.85, c) * (0.6 + 0.4 * fine), 0.6 * ss(0.72, 1.0, c)))
    col = mix(col, P_DD, 0.5 * (1 - swirl) * fine * ss(0.9, 0.3, c))
    return mix(col, P_DD, 0.75 * ss(0.78, 0.97, r))

def build_pool(b):
    n, radii = 72, [0.03] + [0.08 + 0.89 * i / 17 for i in range(18)]
    rows = [[P(r, 2 * pi * j / n, pool_z(r, 2 * pi * j / n)) for j in range(n)] for r in radii]
    vs = skin(b, rows, 'pool', lambda i, j, co: pool_col(radii[i], 2 * pi * j / n), POOLM)
    uv = [(0.04 + 0.03 * cos(2 * pi * j / n), 0.04 + 0.03 * sin(2 * pi * j / n)) for j in range(n)]
    b.charts.append([0.08, 0.08, []])
    b.face(vs[0], uv, POOLM, uv)
    # the bright core: a shallow dome that a clip lifts through the surface and lets sink again
    n, radii = 24, [0.02, 0.07, 0.13, 0.19, 0.25, 0.30]
    rows = [[P(r, 2 * pi * j / n, ZP + 0.026 * (1 - (r / 0.30) ** 2) - 0.002) for j in range(n)] for r in radii]
    vs = skin(b, rows, 'core', lambda i, j, co: mix(P_H, pool_col(radii[i], 2 * pi * j / n), ss(0.04, 0.30, radii[i])), POOLM)
    uv = [(0.03 + 0.02 * cos(2 * pi * j / n), 0.03 + 0.02 * sin(2 * pi * j / n)) for j in range(n)]
    b.charts.append([0.06, 0.06, []])
    b.face(vs[0], uv, POOLM, uv)
    for k, (r, a, s) in enumerate(BUBBLES):
        b.blob(P(r, a, ZP + s * 0.35), Z * s, s, s, 'bub%d' % k, lambda t_, th, co: mix(P_M, P_H, ss(0.2, 1.0, t_)), up=V((1, 0, 0)), n=8, k=5, mat=POOLM)

def build_chains(b):
    for i, a in enumerate(QUAD):
        chain(b, chain_pts(i), 'chain%d' % i)
        top = P(0.90, a, PIER_TOP + 0.01)
        chain(b, [top, V((top.x, top.y, ZP - 0.02))], 'chain%d' % i)                              # a chain hanging into the blood

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                # nothing below the ground or outside the footprint
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_ring(b)
    build_panels(b)
    build_rim_trim(b)
    build_piers(b)
    build_clamps(b)
    for i, a in enumerate(QUAD):
        build_gargoyle(b, i, a)
    build_pool(b)
    build_chains(b)

# ------------------------------------------------------------------ clips
R4 = range(4)
PIERN, PRUNEN, GARGN, HEADN, CHAINN, EMBN, SPKN, RUNEN, CLAMPN = (
    ['%s%d' % (p, i) for i in R4] for p in ('pier', 'prune', 'garg', 'head', 'chain', 'emb', 'spk', 'rune', 'clamp'))
WINGN = ['wing%d%s' % (i, s) for i in R4 for s in 'LR']
BUBN = ['bub%d' % k for k in range(len(BUBBLES))]
ALL = ['wall', 'rim', 'pool', 'core'] + PIERN + PRUNEN + GARGN + HEADN + CHAINN + EMBN + SPKN + RUNEN + CLAMPN + WINGN + BUBN
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in ALL}, {n: (1.0, 1.0, 1.0) for n in ALL}

def axis_rot(ang, ax):
    return Matrix.Rotation(ang, 4, V(ax))

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['pool'] = (Rz(-pi / 2 * f / IDLE), (0, 0, 0.010 * sin(w)))                 # four-fold pattern: a quarter turn loops
    sc['pool'] = (1.0, 1 + 0.6 * sin(2 * w + 0.5), 1.0)                           # the ripples deepen and flatten
    fk['core'] = (Rz(-pi / 2 * f / IDLE), (0, 0, 0.010 * sin(w) - 0.012 + 0.012 * sin(w - 1.2)))
    sc['core'] = uni(1 + 0.10 * sin(w - 1.2))
    for k, n in enumerate(BUBN):                                                  # bubbles swell, rise a little and pop
        u = (f / IDLE + k / len(BUBN)) % 1.0
        s = curve([(0.0, 0.02, 's'), (0.70, 1.0, 'o'), (0.86, 1.12, 's'), (0.92, 0.02, 'i'), (1.0, 0.02, 's')], u)
        fk[n] = (I4, (0, 0, 0.010 * sin(w) + 0.02 * s - 0.02))
        sc[n] = uni(s)
    for i in R4:
        a = QUAD[i]
        sc[GARGN[i]] = uni(1 + 0.012 * sin(w + 1.6 * i))
        fk[HEADN[i]] = (Rz(5 * D * sin(w + 1.3 * i)) @ axis_rot(3 * D * sin(2 * w + i), tan_(a)), (0, 0, 0))
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (i, nm)] = (axis_rot(sgn * 5 * D * sin(w + 0.9 * i + 0.4), -rad(a)), (0, 0, 0))
        h0, h1 = hand(a, 1), hand(QUAD[(i + 1) % 4], -1)
        fk[CHAINN[i]] = (axis_rot(3.5 * D * sin(w + 1.1 * i), h1 - h0), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def hide(fk, sc, n, z=0.10):
    """Shrinks a waiting part to a speck inside the plinth (or under the floor)."""
    fk[n] = (I4, (0, 0, z - BONES[n][0].z))
    sc[n] = OFF

def construct(f):
    fk, sc = rest()
    ws = curve([(2, 0.01, 's'), (24, 1.0, 's')], f)                               # the wall rises out of the plinth
    sc['wall'] = (1.0, ws, 1.0)
    fk['rim'] = (I4, (0, 0, -0.41 * (1 - ws)))                                    # the rim rides on it and thickens
    sc['rim'] = (1.0, curve([(16, 0.01, 's'), (30, 1.0, 's')], f), 1.0)
    for i in R4:
        sc[PIERN[i]] = (1.0, curve([(12 + 3 * i, 0.01, 's'), (28 + 3 * i, 1.04, 'o'), (31 + 3 * i, 1.0, 's')], f), 1.0)
        for n, t0, dur, over in ((CLAMPN[i], 30 + 2 * i, 10, 1.06), (EMBN[i], 28 + 2 * i, 9, 1.15), (SPKN[i], 38 + 1.5 * i, 8, 1.2),
                                 (GARGN[i], 40 + 3 * i, 12, 1.08), (RUNEN[i], 58 + 2 * i, 7, 1.0), (PRUNEN[i], 64 + i, 6, 1.0)):
            if f < t0:
                hide(fk, sc, n)
            else:
                sc[n] = uni(grow(f, t0, dur, 0.02, over))
        t0 = 52 + 2 * i                                                           # chains run out from the middle of their span
        if f < t0:
            hide(fk, sc, CHAINN[i], 0.0)
        else:
            sc[CHAINN[i]] = uni(grow(f, t0, 10, 0.02, 1.03))
        fold = curve([(44 + 3 * i, 1.0, 's'), (58 + 3 * i, -0.08, 'o'), (62 + 3 * i, 0.0, 's')], f)   # wings unfold
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (i, nm)] = (axis_rot(sgn * 75 * D * fold, -rad(QUAD[i])), (0, 0, 0))
            sc['wing%d%s' % (i, nm)] = uni(1 - 0.45 * max(fold, 0.0))
    rise = curve([(48, -(ZP - 0.012), 's'), (65, 0.02, 's'), (70, 0.0, 's')], f)  # the blood wells up through the floor
    turn = Rz(curve([(40, 2.2, 's'), (72, 0.0, 'o')], f))
    fk['pool'] = (turn, (0, 0, rise))
    ps = curve([(48, 0.90, 's'), (66, 1.0, 's')], f)
    sc['pool'] = (ps, 1.0, ps)
    fk['core'] = (turn, (0, 0, rise + curve([(60, -0.04, 's'), (71, 0.0, 's')], f)))
    for k, n in enumerate(BUBN):
        t0 = 66 + 0.5 * k
        if f < t0:
            hide(fk, sc, n, 0.0)
        else:
            sc[n] = uni(grow(f, t0, 4, 0.02, 1.15))
    return fk, planted, sc

# The top paint view draws the glowing runes onto the rim's stone under the rune bars; in Construct the rim is bare
# before the runes light, so turn those red texels into unlit carved grooves after the bake.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        r = hypot(p.center.x, p.center.y)
        if p.material_index == STONE and p.normal.z > 0.9 and abs(p.center.z - Z_RIM) < 0.01 and 0.97 < r < 1.34:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    px, mk = im.load(), mask.load()
    for y in range(im.height):
        for x in range(im.width):
            if mk[x, y]:
                r, g, b_ = px[x, y]
                if r > 1.5 * g + 12:
                    v = int(0.45 * (g + b_) / 2 + 6)
                    px[x, y] = (v, v, v + 2)
    im.save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone is near-black charcoal with only slightly lighter grey edges and must stay as dark as rendered, never pale or mid-grey. '
        'The red pool, the red rune marks on the rim and on the piers and the red eyes glow exactly as rendered: keep their shapes and colours and paint nothing over them. '
        'Keep every gargoyle, wing, chain, spike, skull and block exactly where the render shows it and add no parts, no extra gargoyles, no spires.')
UNIT = dict(
    slug='blood_well',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blood_well_idle.png',
    describe='a gothic vampire blood well: a low, wide round well of near-black charcoal stone blocks around a glowing swirling pool of red blood; a stepped plinth, a wall with pointed-arch panels each holding a bone-coloured horned skull with bat wings, and a wide flat rim with glowing red runes and small steel spikes; four square buttress piers with bone-coloured feet, and on each pier a crouching winged dark grey stone gargoyle with glowing red eyes facing the pool and gripping rusty iron chains that sag across the blood; between the piers four stone clamps wrapped with a dark red cloth band, each with a snarling gargoyle-head spout',
    paint_style='hand-painted dark gothic fantasy look: near-black charcoal stone blocks with clear mortar joints, chipped lighter grey edges and cracks, small pyramid studs on the plinth; dark grey carved stone gargoyles with ribs, claws and leathery dark maroon wing membranes; aged bone-coloured skulls and trim; dark crimson cloth bands with folds; rusty brown-black iron chain links. Very dark values with strong contrast and a faint red glow from the pool on the inner wall. Matte stone, nothing shiny, no bright greys.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
