"""Plague Vat (nocturne_coven, footprint 3 x 3 cells = 3 x 3 m, about 1.65 m tall): a huge round cauldron of
near-black stone blocks bound with riveted iron, brimming with bubbling glowing red plague (the artwork is red, not
green). A stepped round stone base with small gothic windows that glow, a bulging belly with an iron hoop, vertical
iron straps and bone skulls, and a thick stone rim held by iron clamps with pyramid studs. Four buttress piers with
red cloth wraps and glowing rune panels each carry a winged stone gargoyle facing outward. A furnace house with a
glowing barred arch and a red-eyed skull stands at the front right, a horizontal pipe with a valve wheel runs above
it, a vertical pipe with a valve drops to the ground at the front left, short elbow pipes leave the base and iron
chains sag from pier to pier. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/plague_vat stills clip=Idle clip=Construct

Orientation: the artwork has a distinct front (one pier toward the viewer, furnace to its right, vertical pipe to
its left), so the piers stand at -60, 30, 120 and 210 degrees: the game camera (azimuth -60) sees the building as
drawn and the furnace faces about +X. The flanks differ, so the side view is not mirrored and a left view is added.
Idle: the plague swings slowly to and fro (its pattern is irregular, so it cannot turn seamlessly) and heaves, bubbles swell and pop with spreading
ripples, a drip runs down the belly, the furnace flames flicker, gargoyles breathe and flex their wings, chains sway.
Construct: base, pier feet and furnace; piers; the belly rises in two courses with the rim riding on it; hoops,
straps and clamps; skulls, pipes, gargoyles, chains; the plague wells up and the windows, runes and fire light last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.215, 0.215, 0.24); ST_D = L(0.095, 0.095, 0.11); ST_L = L(0.35, 0.35, 0.38)       # near-black charcoal stone
GARG = L(0.31, 0.31, 0.335); GARG_D = L(0.12, 0.12, 0.135); MEMB = L(0.22, 0.20, 0.21); MEMB_D = L(0.10, 0.09, 0.10)
BONE = L(0.80, 0.75, 0.56); BONE_D = L(0.44, 0.38, 0.25); SOCK = L(0.06, 0.04, 0.04)
CLOTH = L(0.42, 0.08, 0.10); CLOTH_D = L(0.20, 0.03, 0.05)
IRON = L(0.37, 0.34, 0.33); IRON_D = L(0.15, 0.135, 0.13); IRON_L = L(0.50, 0.47, 0.46)
PIPE = L(0.34, 0.29, 0.27); PIPE_D = L(0.12, 0.10, 0.095)
LIT = L(0.55, 0.05, 0.04)                                           # stone lit by the plague
P_DD = L(0.16, 0.01, 0.015); P_D = L(0.36, 0.015, 0.02); P_M = L(0.62, 0.03, 0.03); P_L = L(0.86, 0.07, 0.05); P_H = L(1.0, 0.27, 0.20)
G_E = L(0.45, 0.02, 0.02); G_M = L(0.95, 0.08, 0.05); G_C = L(1.0, 0.36, 0.20)    # window glow: edge, body, middle
RUNE_C = L(1.0, 0.13, 0.08); RUNE_E = L(0.85, 0.05, 0.04)
STONE, BONEM, IRONM, POOLM, GLOWM = range(5)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.6, coat=0.05),
    dict(name='Iron', rough=0.5, coat=0.0, metallic=0.55),
    dict(name='Plague', emit=0.24, rough=0.5, coat=0.15, paint=False),    # the surface, bubbles, ripples and drips
    dict(name='Glow', emit=0.50, rough=0.4, coat=0.0, paint=False),       # windows, fire, runes and eyes
]
D = pi / 180
YAW = -60 * D
PIER = [YAW + i * 90 * D for i in range(4)]             # pier 0 faces the game camera
BAY = [YAW + (45 + i * 90) * D for i in range(4)]       # bay 0: furnace (front right); bay 3: window and vertical pipe
A_PA = BAY[3] - 15 * D                                  # the vertical pipe
WINDOWS = [(3, BAY[3] + 9 * D), (1, BAY[1] - 17 * D), (1, BAY[1] + 17 * D), (2, BAY[2] - 17 * D), (2, BAY[2] + 17 * D)]
ELBOWS = [BAY[0] - 23 * D, BAY[0] + 20 * D, BAY[1], BAY[2]]
R_BASE, Z_BASE = 1.27, 0.70
BELLY = [(1.04, 0.64), (1.16, 0.78), (1.225, 1.00), (1.25, 1.24), (1.215, 1.47), (1.13, 1.64), (1.08, 1.71)]
Z_SPLIT = 1.24
Z_B0, Z_B1 = BELLY[0][1], BELLY[-1][1]
R_IN = 0.90
Z_RIM0, Z_RIM = 1.69, 1.89
ZP = 1.76                                # the plague's level
PIER_TOP = 1.14
R_SEAT = 1.31
GS = 0.80                                # gargoyle size against the blood well's

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def tan_(a): return V((-sin(a), cos(a), 0))

def belly_r(z):
    for (r0, z0), (r1, z1) in zip(BELLY, BELLY[1:]):
        if z <= z1:
            return r0 + (r1 - r0) * max(0.0, (z - z0) / (z1 - z0))
    return BELLY[-1][0]

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

def iron(t, th, co):
    return mix(IRON_D, IRON, 0.35 + 0.65 * ss(-0.6, 0.8, sin(th)))

def pipec(t, th, co):
    return mix(PIPE_D, PIPE, 0.25 + 0.75 * ss(-0.5, 0.9, sin(th)))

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

def stud(b, p, nrm, r, bone_):
    """A four-sided iron pyramid stud on a surface with normal nrm."""
    nrm = V(nrm).normalized()
    spike(b, V(p) - nrm * r * 0.2, V(p) + nrm * r * 0.9, r, bone_, IRON, IRON_L, IRONM)

def stroke(b, p, q, w, nrm, bone_, col, mat=GLOWM, h=0.015):
    """A raised bar from p to q on a surface with normal nrm (15 mm proud, so the bake leaves no glow ghost)."""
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

def chain(b, pts, bone_, step=0.085):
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
        b.tube([p - d * step * 0.66, p + d * step * 0.66], [(0.038, 0.015)] * 2, bone_,
               lambda t, th, co, tone=tone: mix(IRON_D, IRON, tone * (0.6 + 0.4 * abs(cos(th)))), n=6, up=up, e=2.6, capk=0.8, mat=IRONM)

def arch_w(zf, split=0.55):
    """Half width (0..1) of a pointed arch at height fraction zf."""
    return 1.0 if zf <= split else max(0.04, 1 - ((zf - split) / (1 - split)) ** 1.7)

def arch_pane(b, c, u, t, w, h, bone_, mat=GLOWM):
    """A glowing pointed-arch pane with its bottom centre at c, facing u: dark at the edge, bright in the middle."""
    zs = [0.0, 0.14, 0.30, 0.46, 0.62, 0.76, 0.88, 0.97]
    xs = [-1.0, -0.6, -0.2, 0.2, 0.6, 1.0]
    rows = [[c + t * x * w * arch_w(zf) + Z * zf * h for x in xs] for zf in zs]
    def col(i, j, co):
        k = (1 - xs[j] ** 2) * sin(pi * min(1.0, 0.12 + zs[i] * 0.95)) ** 0.8
        return mix(mix(G_E, G_M, ss(0.0, 0.55, k)), G_C, ss(0.5, 1.0, k))
    skin(b, rows, bone_, col, mat, closed=False)

def arch_frame(b, c, u, t, w, h, bone_, wd=0.03, pr=0.04, col=None):
    """A chamfered stone surround along the outline of a pointed arch."""
    zs = [0.0, 0.55, 0.70, 0.82, 0.92, 1.0]
    left = [(-arch_w(z), z) for z in zs[:-1]]
    shape = left + [(0.0, 1.03)] + [(-x, z) for x, z in reversed(left)]
    b.tube([c + t * x * (w + wd * 0.6) + Z * z * (h + wd * 0.5) for x, z in shape], [(wd, pr)] * len(shape), bone_,
           col or (lambda t_, th, co: stone(co, 0.55 * ss(-0.2, 0.8, sin(th)))), n=4, up=u, e=4.0, capk=0.2)
    flat(b)

def bars(b, c, u, t, w, h, bone_, cnt=3, cross=True):
    """Iron bars in front of a pane."""
    for k in range(cnt):
        x = (k + 1) / (cnt + 1) * 2 - 1
        top = h * (0.55 + 0.45 * (1 - abs(x) ** 1.7) ** (1 / 1.7))
        b.tube([c + t * x * w, c + t * x * w + Z * top], [0.013] * 2, bone_, iron, n=4, up=u, mat=IRONM, capk=0.1)
    if cross:
        b.tube([c - t * w + Z * h * 0.42, c + t * w + Z * h * 0.42], [0.013] * 2, bone_, iron, n=4, up=u, mat=IRONM, capk=0.1)

def skull(b, c, u, t, s, bone_, eyes=None):
    """A bone skull lying on a surface at c with outward normal u: cranium, cheeks and jaw, dark sockets and nose.
    eyes: a glow colour for the sockets."""
    bcol = lambda t_, th, co: mix(BONE_D, BONE, 0.30 + 0.70 * ss(-0.5, 0.8, sin(th)) * ss(-0.10 * s, 0.07 * s, (co - c).z))
    b.blob(c + Z * 0.030 * s + u * 0.012 * s, Z * 0.078 * s, 0.074 * s, 0.062 * s, bone_, bcol, up=u, n=8, k=5, mat=BONEM)
    b.blob(c - Z * 0.062 * s + u * 0.018 * s, Z * 0.045 * s, 0.047 * s, 0.042 * s, bone_, bcol, up=u, n=6, k=4, mat=BONEM, e=3.0)
    for sg in (1, -1):
        e = c + t * sg * 0.031 * s + Z * 0.012 * s + u * 0.058 * s
        if eyes:
            b.blob(e + u * 0.006 * s, t * 0.022 * s, 0.022 * s, 0.014 * s, bone_, eyes, up=u, n=6, k=3, mat=GLOWM)
        else:
            b.blob(e, t * 0.024 * s, 0.024 * s, 0.012 * s, bone_, SOCK, up=u, n=6, k=3, mat=BONEM)
    b.blob(c - Z * 0.030 * s + u * 0.062 * s, Z * 0.016 * s, 0.011 * s, 0.008 * s, bone_, SOCK, up=u, n=4, k=3, mat=BONEM)

def pipe(b, pts, r, bone_, n=10):
    b.tube(pts, [r] * len(pts), bone_, pipec, n=n, mat=IRONM, capk=0.1)

def flange(b, p, d, r, bone_, ln=0.03):
    d = V(d).normalized()
    b.tube([V(p) - d * ln, V(p) + d * ln], [r, r], bone_, lambda t, th, co: mix(IRON_D, IRON, 0.4 + 0.6 * ss(-0.5, 0.9, sin(th))), n=10, mat=IRONM, capk=0.08)
    flat(b)

def wheel(b, c, ax, r, bone_):
    """A valve hand wheel at c about the axis ax, with four spokes and a hub."""
    ax = V(ax).normalized()
    e1 = ax.orthogonal().normalized()
    e2 = ax.cross(e1)
    ring = [c + (e1 * cos(2 * pi * k / 12) + e2 * sin(2 * pi * k / 12)) * r for k in range(13)]
    b.tube(ring, [0.019] * 13, bone_, iron, n=5, up=ax, mat=IRONM, capk=0.1)
    for e in (e1, e2):
        b.tube([c - e * r, c + e * r], [0.013] * 2, bone_, iron, n=4, up=ax, mat=IRONM, capk=0.1)
    b.blob(c, ax * 0.03, 0.03, 0.03, bone_, IRON, up=e1, n=6, k=3, mat=IRONM)

def arc_rz(a, rc, zc, rr, p0, p1, k=5):
    """Points of an elbow in the radial plane at angle a: centre (rc, zc), bend radius rr, from angle p0 to p1."""
    return [P(rc + rr * cos(p0 + (p1 - p0) * i / k), a, zc + rr * sin(p0 + (p1 - p0) * i / k)) for i in range(k + 1)]

# ------------------------------------------------------------------ where things are
def pier_face(z):
    """Radius of a pier's battered outer face at height z."""
    return 1.51 - 0.07 * (z - 0.2) / 0.94

def seat(a):
    return P(R_SEAT, a, PIER_TOP)

R_CH = 1.305
def chain_pts(i, k=19):
    """The chain of bay i: round the belly from pier to pier, sagging in the middle."""
    a0, a1 = PIER[i] + 8.5 * D, PIER[(i + 1) % 4] - 8.5 * D
    return [P(R_CH, a0 + (a1 - a0) * s / (k - 1), 1.10 - 0.32 * 4 * (s / (k - 1)) * (1 - s / (k - 1))) for s in range(k)]

CHAINS = [1, 2, 3]
SKULLS = [(-31 * D, 1.535), (-14 * D, 1.57), (22 * D, 1.55)]           # per bay: (angle from the bay's middle, height)
BUBBLES = [(0.42, 205 * D, 0.105), (0.50, 20 * D, 0.085), (0.36, 290 * D, 0.066), (0.66, 118 * D, 0.045),
           (0.70, 250 * D, 0.036), (0.64, 335 * D, 0.050), (0.22, 80 * D, 0.034)]
RIPPLES = 3                                                             # the first three bubbles get a spreading ripple
DRIPS = [BAY[3] + 22 * D, BAY[0] + 11 * D]

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.2), 'root')
bone('belly0', (0, 0, Z_B0), (0, 0, Z_B0 + 0.2), 'root')
bone('belly1', (0, 0, Z_SPLIT), (0, 0, Z_SPLIT + 0.2), 'root')
bone('rim', (0, 0, Z_RIM0), (0, 0, Z_RIM0 + 0.2), 'root')
bone('clamps', (0, 0, Z_RIM0 + 0.06), (0, 0, Z_RIM0 + 0.26), 'rim')
bone('hoop0', (0, 0, 1.34), (0, 0, 1.54), 'root')
bone('hoop1', (0, 0, 0.84), (0, 0, 1.04), 'root')
bone('straps', (0, 0, 1.40), (0, 0, 1.60), 'root')
bone('pool', (0, 0, ZP), (0, 0, ZP + 0.2), 'root')
bone('liner', (0, 0, ZP), (0, 0, ZP + 0.2), 'root')
bone('furn', P(1.2, BAY[0], 0.0), P(1.2, BAY[0], 0.2), 'root')
bone('fglow', P(1.36, BAY[0], 0.22), P(1.36, BAY[0], 0.32), 'root')
bone('flame', P(1.42, BAY[0], 0.04), P(1.42, BAY[0], 0.24), 'root')
bone('fskull', P(1.38, BAY[0], 0.62), P(1.50, BAY[0], 0.62), 'root')
bone('pipeA', P(1.10, A_PA, 1.34), P(1.30, A_PA, 1.34), 'root')
bone('valveA', P(1.44, A_PA, 0.46), P(1.44, A_PA, 0.46) - tan_(A_PA) * 0.2, 'pipeA')
bone('pipeB', P(1.10, BAY[0], 1.0), P(1.30, BAY[0], 1.0), 'root')
bone('valveB', P(1.36, BAY[0] + 6 * D, 1.0), P(1.36, BAY[0] + 6 * D, 1.2), 'pipeB')
for i, a in enumerate(PIER):
    bone('pier%d' % i, P(1.3, a, 0.16), P(1.3, a, 0.36), 'root')
    bone('prune%d' % i, P(1.40, a, 0.30), P(1.50, a, 0.30), 'root')
    bone('wrap%d' % i, P(1.30, a, 0.74), P(1.30, a, 0.94), 'root')
    bone('garg%d' % i, seat(a), seat(a) + Z * 0.2, 'root')
    c, f, t = seat(a), rad(a), tan_(a)
    bone('head%d' % i, c + (f * 0.10 + Z * 0.42) * GS, c + (f * 0.25 + Z * 0.44) * GS, 'garg%d' % i)
    for sgn, nm in ((1, 'L'), (-1, 'R')):
        s0 = c + (-f * 0.03 + t * sgn * 0.07 + Z * 0.37) * GS
        bone('wing%d%s' % (i, nm), s0, s0 + (t * sgn * 0.20 + (Z - f * 0.30).normalized() * 0.30) * GS, 'garg%d' % i)
    bone('sk%d' % i, P(1.0, BAY[i], 1.55), P(1.2, BAY[i], 1.55), 'root')
for i in CHAINS:
    pts = chain_pts(i)
    mid = (pts[0] + pts[-1]) / 2
    bone('chain%d' % i, mid, mid - Z * 0.2, 'root')
for k, (bay, a) in enumerate(WINDOWS):
    bone('win%d' % k, P(1.18, a, 0.36), P(1.28, a, 0.36), 'root')
for k, a in enumerate(ELBOWS):
    bone('elb%d' % k, P(1.12, a, 0.30), P(1.32, a, 0.30), 'root')
for k, (r, a, s) in enumerate(BUBBLES):
    bone('bub%d' % k, P(r, a, ZP), P(r, a, ZP + 0.1), 'root')
    if k < RIPPLES:
        bone('rip%d' % k, P(r, a, ZP), P(r, a, ZP + 0.1), 'root')
for k, a in enumerate(DRIPS):
    bone('trail%d' % k, P(1.0, a, Z_RIM0 + 0.06), P(1.0, a, Z_RIM0 + 0.26), 'root')
    bone('drip%d' % k, P(1.17, a, Z_RIM - 0.03), P(1.17, a, Z_RIM + 0.07), 'root')

# ------------------------------------------------------------------ model
def body_col(t, th, co):
    r = hypot(co.x, co.y)
    c = stone(co, 0.25 if co.z > Z_RIM - 0.005 else 0.0)
    return c

def build_body(b):
    lathe(b, [(0.5, 0.0), (1.345, 0.0), (1.345, 0.11), (1.30, 0.14), (R_BASE, 0.15), (R_BASE, Z_BASE - 0.11), (1.305, Z_BASE - 0.09), (1.305, Z_BASE - 0.02),
              (1.27, Z_BASE), (0.5, Z_BASE)], 'base', body_col, n=48)
    floor = [P(0.52, 2 * pi * j / 16, Z_BASE - 0.005) for j in range(16)]
    loft(b, [floor], 'base', ST_D, caps=(False, True))
    lo = [p for p in BELLY if p[1] <= Z_SPLIT]
    hi = [p for p in BELLY if p[1] >= Z_SPLIT]
    lathe(b, [(R_IN, Z_B0)] + lo + [(R_IN, Z_SPLIT)], 'belly0', body_col, n=48)
    lathe(b, [(R_IN, Z_SPLIT)] + hi + [(R_IN, Z_B1)], 'belly1', body_col, n=48)
    # the inner wall lit by the plague is a thin liner that rises with it, so the bare vat shows no glow in Construct
    lathe(b, [(R_IN - 0.006, ZP - 0.06), (R_IN + 0.002, ZP - 0.06), (R_IN + 0.002, Z_RIM - 0.034), (R_IN - 0.006, Z_RIM - 0.034)], 'liner',
          lambda t, th, co: mix(stone(co), LIT, 0.55 * ss(Z_RIM, ZP - 0.02, co.z)), n=48)
    lathe(b, [(R_IN, Z_RIM0), (1.13, Z_RIM0), (1.165, Z_RIM0 + 0.05), (1.165, Z_RIM - 0.035), (1.13, Z_RIM), (0.935, Z_RIM), (R_IN, Z_RIM - 0.03)], 'rim', body_col, n=48)

def build_hoops(b):
    for nm, z0, z1, pr, riv, nriv in (('hoop0', 1.275, 1.405, 0.04, 0.037, 24), ('hoop1', 0.81, 0.875, 0.03, 0.0, 0)):
        r0, r1 = belly_r(z0), belly_r(z1)
        lathe(b, [(r0 - 0.03, z0), (r0 + pr, z0), (r1 + pr, z1), (r1 - 0.03, z1)], nm,
              lambda t, th, co: mix(IRON_D, IRON, 0.45 + 0.4 * sin(13 * th) * sin(7 * th + 1)), n=48, mat=IRONM)
        for k in range(nriv):
            a = YAW + (k + 0.5) * 2 * pi / nriv
            if abs((a - YAW) % (pi / 4) - pi / 8) > pi / 8 - 4.5 * D:        # under a strap
                continue
            zc = (z0 + z1) / 2
            rivet(b, P(belly_r(zc) + pr, a, zc), rad(a), nm, riv, lambda t, th, co: mix(IRON, IRON_L, ss(-0.2, 0.9, sin(th))), IRONM)

def build_straps(b):
    """Vertical iron straps down the belly: wide ones over the piers, pointed ones in the middle of each bay."""
    for i in range(4):
        for a, hw, zs in ((PIER[i], 0.10, [1.695, 1.64, 1.47, 1.36, 1.24, 1.12]), (BAY[i], 0.08, [1.695, 1.64, 1.47, 1.36, 1.24, 1.13, 1.02])):
            u, t = rad(a), tan_(a)
            rings = []
            for k, z in enumerate(zs):
                w = hw * (0.12 if (a == BAY[i] and k == len(zs) - 1) else 1.0)
                r = max(belly_r(z), 1.085) - 0.02
                rings.append([u * r - t * w + Z * z, u * (r + 0.07) - t * w + Z * z, u * (r + 0.07) + t * w + Z * z, u * r + t * w + Z * z])
            loft(b, rings, 'straps', lambda k, j, co: mix(IRON_D, IRON, 0.75 if j in (1, 2) else 0.3), IRONM)
            for z in ((1.60, 1.17) if a == BAY[i] else (1.60,)):
                stud(b, P(belly_r(z) + 0.05, a, z), u, 0.05, 'straps')

def build_clamps(b):
    """Sixteen iron clamps astride the rim, each with a pyramid stud on top and on its face."""
    for k in range(16):
        a = YAW + k * 22.5 * D
        hw = 0.10 if k % 2 == 0 else 0.08
        loft(b, [rect(a, 0.875, 1.195, hw, Z_RIM0 - 0.01), rect(a, 0.875, 1.195, hw, Z_RIM + 0.015), rect(a, 0.90, 1.17, hw - 0.012, Z_RIM + 0.04)], 'clamps',
             lambda i, j, co: mix(IRON_D, IRON, 0.35 + 0.3 * i), IRONM)
        stud(b, P(1.035, a, Z_RIM + 0.038), Z, 0.055, 'clamps')
        stud(b, P(1.195, a, Z_RIM0 + 0.105), rad(a), 0.05, 'clamps')

def build_skulls(b):
    for i in range(4):
        for off, z in SKULLS:
            a = BAY[i] + off
            skull(b, P(belly_r(z) + 0.01, a, z), rad(a), tan_(a), 1.18, 'sk%d' % i)

def build_piers(b):
    for i, a in enumerate(PIER):
        u, t, nm = rad(a), tan_(a), 'pier%d' % i
        loft(b, [rect(a, 1.12, 1.62, 0.255, 0.0), rect(a, 1.12, 1.62, 0.255, 0.13), rect(a, 1.12, 1.55, 0.215, 0.21)], 'base',
             lambda k, j, co: stone(co, 0.15 * k), caps=(False, True))
        loft(b, [rect(a, 1.12, pier_face(0.2), 0.205, 0.2), rect(a, 1.12, pier_face(1.04), 0.185, 1.04)], nm,
             lambda k, j, co: stone(co, 0.15 * k), caps=(False, False))
        loft(b, [rect(a, 1.10, 1.47, 0.20, PIER_TOP - 0.12), rect(a, 1.10, 1.51, 0.225, PIER_TOP - 0.08), rect(a, 1.10, 1.51, 0.225, PIER_TOP - 0.025), rect(a, 1.11, 1.49, 0.21, PIER_TOP)], nm,
             lambda k, j, co: stone(co, 0.12 * k))
        for z0, z1, tilt in ((0.66, 0.76, 0.04), (0.72, 0.82, -0.04)):                           # two crossed red cloth wraps
            ring0 = [p + Z * tilt * (1 if (p - u * p.dot(u)).dot(t) > 0 else -1) for p in rect(a, 1.115, pier_face(z0) + 0.016, 0.212, z0)]
            ring1 = [p + Z * (z1 - z0) for p in ring0]
            loft(b, [ring0, ring1], 'wrap%d' % i, lambda k, j, co: mix(CLOTH_D, CLOTH, 0.3 + 0.5 * k), caps=(True, True))
        c = u * (pier_face(0.2) + 0.012) + Z * 0.235                                                # the glowing rune panel at the foot
        arch_frame(b, c, u, t, 0.085, 0.27, nm, wd=0.024, pr=0.03)
        loft(b, [[c - u * 0.006 + t * x * 0.085 * arch_w(z) + Z * z * 0.27 for x, z in ((-1, 0), (1, 0), (1, 0.55), (0, 1.0), (-1, 0.55))]], nm, ST_D, caps=(False, True))
        g = lambda x, z: c + t * x + Z * z + u * 0.002
        rc = lambda k_, j, co: mix(RUNE_E, RUNE_C, k_)
        for p, q in (((0, 0.04), (0, 0.15)), ((-0.04, 0.15), (0, 0.215)), ((0.04, 0.15), (0, 0.215)), ((-0.04, 0.15), (-0.04, 0.09)), ((0.04, 0.15), (0.04, 0.09))):
            stroke(b, g(*p), g(*q), 0.020, u, 'prune%d' % i, rc)

def build_wing(b, i, sgn, c, f, t):
    nm = 'wing%d%s' % (i, 'L' if sgn > 0 else 'R')
    k_ = GS * 1.25
    s_, u_ = t * sgn, (Z - f * 0.30).normalized()
    nn = s_.cross(u_).normalized()
    S = c + (-f * 0.03 + s_ * 0.07 + Z * 0.37) * GS
    W = S + (s_ * 0.20 + u_ * 0.30) * k_
    dirv = lambda ph: s_ * cos(ph * D) + u_ * sin(ph * D)
    fingers = [(15, 0.30 * k_), (-30, 0.37 * k_), (-75, 0.37 * k_), (-118, 0.34 * k_)]
    cols, fr = 13, [0.06, 0.40, 0.72, 1.0]
    def edge_pt(j, k):
        x = j / (cols - 1) * 3
        a0, a1 = fingers[min(int(x), 2)], fingers[min(int(x), 2) + 1]
        w = x - min(int(x), 2)
        return W + dirv(a0[0] + (a1[0] - a0[0]) * w) * (a0[1] + (a1[1] - a0[1]) * w) * (1 - 0.24 * sin(pi * w)) * k
    rings = []
    for k in fr:
        front = [edge_pt(j, k) + nn * 0.008 for j in range(cols)]
        back = [edge_pt(j, k) - nn * 0.008 for j in range(cols - 1, -1, -1)]
        rings.append(front + back)
    def mcol(k, j, co):
        jj = j if j < cols else 2 * cols - 1 - j
        return mix(MEMB_D, mix(MEMB, GARG, 0.6 * (jj % 4 == 0)), 0.35 + 0.65 * fr[k])
    loft(b, rings, nm, mcol)
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.4 + 0.6 * ss(-0.5, 0.8, sin(th)))
    b.tube([S - (s_ * 0.03 + u_ * 0.03) * GS, W], [0.034 * GS, 0.024 * GS], nm, gcol, n=5, capk=0.5)
    spike(b, W - u_ * 0.01, W + (u_ * 0.10 + s_ * 0.025) * k_, 0.020 * k_, nm, GARG, BONE_D)        # the thumb claw
    for ph, ln in fingers[:3]:
        b.tube([W, W + dirv(ph) * ln * 1.03], [0.016 * GS, 0.007 * GS], nm, gcol, n=4, capk=0.5)

def build_gargoyle(b, i, a):
    """A crouching winged stone gargoyle on the pier, facing outward."""
    c, f, t, nm, hd, g = seat(a), rad(a), tan_(a), 'garg%d' % i, 'head%d' % i, GS
    G = lambda fw, sd, up: c + (f * fw + t * sd + Z * up) * g
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.25 + 0.75 * ss(c.z, c.z + 0.5 * g, co.z) * (0.6 + 0.4 * ss(-0.6, 0.8, sin(th))))
    b.tube([G(-0.11, 0, 0.09), G(-0.05, 0, 0.25), G(0.05, 0, 0.40)], [(0.120 * g, 0.105 * g), (0.125 * g, 0.105 * g), (0.140 * g, 0.092 * g)], nm, gcol,
           n=10, up=f, k=6, capk=0.6)                                                             # rump to shoulders
    b.blob(G(0.165, 0, 0.465), (f * 0.10 - Z * 0.015) * g, 0.092 * g, 0.086 * g, hd, gcol, up=Z, n=10, k=6)     # head
    b.tube([G(0.21, 0, 0.445), G(0.305, 0, 0.42)], [(0.062 * g, 0.050 * g), (0.040 * g, 0.032 * g)], hd, gcol, n=6, up=Z, e=2.6, capk=0.5)
    b.tube([G(0.20, 0, 0.405), G(0.285, 0, 0.375)], [(0.040 * g, 0.016 * g), (0.024 * g, 0.010 * g)], hd, lambda t_, th, co: GARG_D, n=6, up=Z, capk=0.5)   # jaw
    for s in (1, -1):
        spike(b, G(0.13, s * 0.055, 0.51), G(0.07, s * 0.14, 0.67), 0.038 * g, hd, GARG_D, GARG)   # ears
        b.blob(G(0.232, s * 0.036, 0.482), f * 0.016 * g, 0.019 * g, 0.017 * g, hd, RUNE_C, n=5, k=3, mat=GLOWM)   # eyes
        b.tube([G(-0.09, s * 0.10, 0.10), G(0.02, s * 0.15, 0.20), G(0.11, s * 0.155, 0.25)], [0.080 * g, 0.076 * g, 0.056 * g], nm, gcol, n=8, k=5, capk=0.7)   # thigh
        b.tube([G(0.11, s * 0.155, 0.25), G(0.09, s * 0.145, 0.04)], [0.048 * g, 0.034 * g], nm, gcol, n=6, capk=0.6)                                       # shin
        b.tube([G(0.06, s * 0.145, 0.025), G(0.21, s * 0.150, 0.022)], [(0.042 * g, 0.024 * g), (0.034 * g, 0.018 * g)], nm, gcol, n=6, up=Z, e=2.5, capk=0.6)   # foot
        b.tube([G(0.06, s * 0.115, 0.385), G(0.15, s * 0.10, 0.22), G(0.215, s * 0.06, 0.05)], [0.044 * g, 0.036 * g, 0.030 * g], nm, gcol, n=6, k=5, capk=0.7)  # arm
        b.blob(G(0.215, s * 0.06, 0.035), f * 0.035 * g, 0.034 * g, 0.030 * g, nm, gcol, up=Z, n=6, k=4)       # fist
        build_wing(b, i, s, c, f, t)

def build_windows(b):
    for k, (bay, a) in enumerate(WINDOWS):
        u, t = rad(a), tan_(a)
        c = P(R_BASE, a, 0.20)
        arch_frame(b, c + u * 0.002, u, t, 0.105, 0.34, 'base', wd=0.032, pr=0.045)
        arch_pane(b, c + u * 0.016, u, t, 0.105, 0.34, 'win%d' % k)
        bars(b, c + u * 0.034, u, t, 0.105, 0.34, 'base', cnt=3, cross=False)

def build_furnace(b):
    """The furnace house: a gabled stone block with a glowing barred arch, a red-eyed skull over it and runes."""
    a = BAY[0]
    u, t = rad(a), tan_(a)
    R0, R1, hw, zw, zr = 1.15, 1.43, 0.30, 0.57, 0.75
    scol = lambda k, j, co: stone(co, 0.12)
    loft(b, [rect(a, R0, R1 + 0.03, hw + 0.03, 0.0), rect(a, R0, R1 + 0.03, hw + 0.03, 0.07), rect(a, R0, R1, hw, 0.09), rect(a, R0, R1, hw, zw)],
         'furn', scol, caps=(False, False))
    gable = lambda r: [u * r - t * (hw + 0.035) + Z * (zw - 0.02), u * r - t * (hw + 0.035) + Z * (zw + 0.03), u * r + Z * (zr + 0.03),
                       u * r + t * (hw + 0.035) + Z * (zw + 0.03), u * r + t * (hw + 0.035) + Z * (zw - 0.02)]
    loft(b, [gable(R0), gable(R1 + 0.035)], 'furn', lambda k, j, co: stone(co, 0.3))
    c = u * R1 + Z * 0.085
    arch_frame(b, c + u * 0.002, u, t, 0.15, 0.43, 'furn', wd=0.036, pr=0.05)
    arch_pane(b, c + u * 0.016, u, t, 0.15, 0.43, 'fglow')
    bars(b, c + u * 0.050, u, t, 0.15, 0.43, 'furn', cnt=4, cross=True)
    for x, h, w in ((-0.085, 0.17, 0.034), (0.0, 0.23, 0.042), (0.08, 0.15, 0.032)):              # flames behind the bars
        p = c + u * 0.030 + t * x
        b.tube([p, p + Z * h * 0.45, p + Z * h], [(w, 0.008), (w * 0.8, 0.008), (0.004, 0.003)], 'flame',
               lambda t_, th, co: mix(G_C, L(1.0, 0.62, 0.30), t_), n=4, up=u, mat=GLOWM, capk=0.3)
    skull(b, u * (R1 + 0.035) + Z * 0.635, u, t, 1.3, 'fskull', eyes=RUNE_C)
    rc = lambda k_, j, co: mix(RUNE_E, RUNE_C, k_)
    g = lambda x, z: u * (R1 + 0.001) + t * x + Z * z
    for sg in (1, -1):                                                                             # a rune on each jamb
        x0 = sg * 0.245
        for p, q in (((x0, 0.16), (x0, 0.30)), ((x0 - 0.03, 0.30), (x0 + 0.03, 0.36)), ((x0 - 0.03, 0.36), (x0 + 0.03, 0.30)) if sg > 0 else ((x0 - 0.03, 0.24), (x0 + 0.03, 0.24))):
            stroke(b, g(*p), g(*q), 0.020, u, 'fglow', rc)

def build_pipes(b):
    # A: out of the hoop, an elbow, then straight down to the ground, with flanges and a valve wheel
    a, u, t = A_PA, rad(A_PA), tan_(A_PA)
    pts = [P(1.16, a, 1.34), P(1.31, a, 1.34)] + arc_rz(a, 1.31, 1.21, 0.13, pi / 2, 0, k=5)[1:] + [P(1.44, a, 0.0)]
    pipe(b, pts, 0.095, 'pipeA')
    flange(b, P(1.275, a, 1.34), u, 0.14, 'pipeA', 0.04)
    for z in (1.15, 0.80, 0.05):
        flange(b, P(1.44, a, z), Z, 0.125, 'pipeA', 0.04)
    flange(b, P(1.44, a, 0.46), Z, 0.112, 'pipeA', 0.06)
    hub = P(1.44, a, 0.46)
    b.tube([hub, hub - t * 0.20], [0.030] * 2, 'pipeA', pipec, n=6, mat=IRONM, capk=0.1)
    wheel(b, hub - t * 0.20, -t, 0.115, 'valveA')
    # B: round the belly above the furnace, down into the base at one end and into the belly at the other
    a0, a1, rp, zp = BAY[0] - 25 * D, BAY[0] + 31 * D, 1.36, 1.0
    arc = [P(rp, a0 + (a1 - a0) * k / 10, zp) for k in range(11)]
    down = [P(rp - 0.02, a0 - 4.0 * D, zp - 0.04), P(rp - 0.05, a0 - 6.5 * D, zp - 0.13), P(rp - 0.07, a0 - 7 * D, Z_BASE - 0.03)]
    inn = [P(rp - 0.05, a1 + 3.5 * D, zp + 0.02), P(1.15, a1 + 6 * D, zp + 0.04)]
    pipe(b, list(reversed(down)) + arc + inn, 0.088, 'pipeB')
    for k in (1, 5, 9):
        aa = a0 + (a1 - a0) * k / 10
        flange(b, P(rp, aa, zp), tan_(aa), 0.115, 'pipeB', 0.035)
    flange(b, P(rp - 0.07, a0 - 7 * D, Z_BASE + 0.02), Z, 0.105, 'pipeB', 0.03)
    av = BAY[0] + 6 * D
    b.tube([P(rp, av, zp), P(rp, av, zp + 0.19)], [0.028] * 2, 'pipeB', pipec, n=6, mat=IRONM, capk=0.1)
    wheel(b, P(rp, av, zp + 0.19), Z, 0.12, 'valveB')
    # short elbows out of the base into the ground
    for k, a in enumerate(ELBOWS):
        nm = 'elb%d' % k
        pts = [P(1.22, a, 0.36), P(1.30, a, 0.36)] + arc_rz(a, 1.30, 0.25, 0.11, pi / 2, 0, k=4)[1:] + [P(1.41, a, 0.0)]
        pipe(b, pts, 0.075, nm)
        flange(b, P(1.295, a, 0.36), rad(a), 0.10, nm, 0.028)
        flange(b, P(1.41, a, 0.045), Z, 0.10, nm, 0.035)

def build_chains(b):
    for i in CHAINS:
        chain(b, chain_pts(i), 'chain%d' % i)

def swirl(r, th):
    """The plague's pattern, -1..1: one irregular spiral, without rotational symmetry."""
    sw = sin(2 * th - 11 * r + 2.0 * sin(th + 5 * r + 0.6) + 1.5 * sin(3 * th - 7 * r + 1.0) + 0.9 * sin(5 * th + 9 * r))
    return sw * ss(0.05, 0.35, r) + sin(1.0 - 15 * r + 1.2 * sin(th)) * ss(0.35, 0.05, r)

def pool_z(r, th):
    return ZP + 0.030 * (1 - (r / R_IN) ** 2) + 0.011 * swirl(r, th) * ss(R_IN, 0.6, r)

def pool_col(r, th):
    patch = ss(-0.5, 0.9, swirl(r, th))
    fine = 0.5 + 0.5 * sin(7 * th + 19 * r + 2.0 * sin(3 * th - 4 * r) + 1.3 * sin(th + 8 * r))
    col = mix(P_D, P_M, 0.30 + 0.70 * patch)
    col = mix(col, P_L, 0.55 * patch ** 2 * (0.25 + 0.75 * fine))
    col = mix(col, P_H, 0.45 * ss(0.88, 1.0, fine * patch) * ss(0.86, 0.60, r))                # pale foam
    col = mix(col, P_DD, 0.70 * (1 - patch) * (1 - 0.6 * fine))                              # dark swirl lines
    return mix(col, P_DD, 0.80 * ss(0.70, 0.90, r))

def build_pool(b):
    n, radii = 60, [0.03] + [0.08 + (R_IN + 0.005 - 0.08) * i / 14 for i in range(15)]
    rows = [[P(r, 2 * pi * j / n, pool_z(r, 2 * pi * j / n)) for j in range(n)] for r in radii]
    vs = skin(b, rows, 'pool', lambda i, j, co: pool_col(radii[i], 2 * pi * j / n), POOLM)
    uv = [(0.04 + 0.03 * cos(2 * pi * j / n), 0.04 + 0.03 * sin(2 * pi * j / n)) for j in range(n)]
    b.charts.append([0.08, 0.08, []])
    b.face(vs[0], uv, POOLM, uv)
    for k, (r, a, s) in enumerate(BUBBLES):
        c = P(r, a, ZP + 0.02)
        b.blob(c + Z * s * 0.30, Z * s * 0.9, s, s, 'bub%d' % k, lambda t_, th, co, c=c, s=s: mix(mix(P_M, P_L, ss(0.0, 0.6, t_)), P_H, ss(0.55, 1.0, t_) * ss(-0.2, 0.9, sin(th))),
               up=V((1, 0, 0)), n=8, k=5, mat=POOLM)
        if k < RIPPLES:
            ring = [V((q.x, q.y, ZP + 0.030 * (1 - (hypot(q.x, q.y) / R_IN) ** 2) + 0.010)) for q in (c + (X * cos(2 * pi * j / 14) + Y * sin(2 * pi * j / 14)) * s * 1.9 for j in range(15))]
            b.tube(ring, [(0.020, 0.006)] * 15, 'rip%d' % k, lambda t_, th, co: mix(P_L, P_H, ss(0.0, 1.0, sin(th))), n=4, up=Z, mat=POOLM, capk=0.1)

def drip_path(a, s):
    """Point at fraction s of a drip's run: over the rim's edge and down the belly."""
    z = Z_RIM - 0.03 - 0.52 * s
    r = (1.165 if z > Z_RIM0 + 0.05 else max(belly_r(z), 1.09)) + 0.016
    return P(r, a, z)

def build_drips(b):
    for k, a in enumerate(DRIPS):
        pts = [P(0.93, a, Z_RIM + 0.012), P(1.12, a, Z_RIM + 0.014), P(1.175, a, Z_RIM - 0.03)] + [drip_path(a, s / 6) for s in range(1, 5)]
        rr = [(0.030, 0.012), (0.028, 0.012), (0.026, 0.014), (0.024, 0.014), (0.022, 0.014), (0.018, 0.013), (0.010, 0.010)]
        ups = rad(a)
        b.tube(pts, rr, 'trail%d' % k, lambda t_, th, co: mix(P_M, P_D, t_), n=6, up=ups + Z * 0.5, mat=POOLM, capk=0.5)
        b.blob(drip_path(a, 0.0), Z * 0.034, 0.024, 0.022, 'drip%d' % k, lambda t_, th, co: mix(P_L, P_M, t_), up=ups, n=6, k=4, mat=POOLM)

X, Y = V((1, 0, 0)), V((0, 1, 0))

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                # nothing below the ground or outside the footprint
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_body(b)
    build_hoops(b)
    build_straps(b)
    build_clamps(b)
    build_skulls(b)
    build_piers(b)
    for i, a in enumerate(PIER):
        build_gargoyle(b, i, a)
    build_windows(b)
    build_furnace(b)
    build_pipes(b)
    build_chains(b)
    build_pool(b)
    build_drips(b)

# ------------------------------------------------------------------ clips
R4 = range(4)
PIERN, PRUNEN, GARGN, HEADN, SKN, WRAPN = (['%s%d' % (p, i) for i in R4] for p in ('pier', 'prune', 'garg', 'head', 'sk', 'wrap'))
WINGN = ['wing%d%s' % (i, s) for i in R4 for s in 'LR']
CHAINN = ['chain%d' % i for i in CHAINS]
WINN = ['win%d' % k for k in range(len(WINDOWS))]
ELBN = ['elb%d' % k for k in range(len(ELBOWS))]
BUBN = ['bub%d' % k for k in range(len(BUBBLES))]
RIPN = ['rip%d' % k for k in range(RIPPLES)]
TRAILN = ['trail%d' % k for k in range(len(DRIPS))]
DRIPN = ['drip%d' % k for k in range(len(DRIPS))]
ALL = (['belly0', 'belly1', 'rim', 'clamps', 'hoop0', 'hoop1', 'straps', 'pool', 'liner', 'furn', 'fglow', 'flame', 'fskull', 'pipeA', 'valveA', 'pipeB', 'valveB']
       + PIERN + PRUNEN + WRAPN + GARGN + HEADN + SKN + WINGN + CHAINN + WINN + ELBN + BUBN + RIPN + TRAILN + DRIPN)
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in ALL}, {n: (1.0, 1.0, 1.0) for n in ALL}

def axis_rot(ang, ax):
    return Matrix.Rotation(ang, 4, V(ax))

IDLE = 48

def drip_pose(fk, sc, k, u):
    """Drop k at phase u of its run: it swells at the rim, runs down the belly and thins out."""
    a = DRIPS[k]
    s = curve([(0.0, 0.0, 's'), (0.25, 0.06, 'i'), (0.85, 1.0, 's'), (1.0, 1.0, 's')], u)
    off = drip_path(a, s) - drip_path(a, 0.0)
    fk[DRIPN[k]] = (I4, tuple(off))
    sc[DRIPN[k]] = uni(curve([(0.0, 0.05, 's'), (0.25, 1.0, 'o'), (0.75, 0.9, 's'), (0.92, 0.05, 'i'), (1.0, 0.05, 's')], u))

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    heave = 0.012 * sin(w)
    fk['pool'] = (Rz(9 * D * sin(w)), (0, 0, heave))                        # the pattern has no symmetry: it swings, not turns
    sc['pool'] = (1.0, 1 + 0.45 * sin(2 * w + 0.5), 1.0)                          # the lumps deepen and flatten
    for k, n in enumerate(BUBN):                                                  # bubbles swell, rise a little and pop
        u = (f / IDLE + k * 0.37) % 1.0
        s = curve([(0.0, 0.02, 's'), (0.66, 1.0, 'o'), (0.84, 1.14, 's'), (0.90, 0.02, 'i'), (1.0, 0.02, 's')], u)
        fk[n] = (I4, (0, 0, heave + 0.025 * s - 0.025))
        sc[n] = uni(s)
        if k < RIPPLES:                                                           # the ripple spreads after the pop and sinks
            v = (u - 0.84) % 1.0
            rs = curve([(0.0, 0.45, 's'), (0.45, 1.5, 'o'), (1.0, 1.5, 's')], v)
            fk[RIPN[k]] = (I4, (0, 0, heave + curve([(0.0, -0.004, 's'), (0.06, 0.004, 's'), (0.30, 0.0, 's'), (0.45, -0.05, 's'), (1.0, -0.05, 's')], v)))
            sc[RIPN[k]] = (rs, 1.0, rs)
    for k in range(len(DRIPS)):
        drip_pose(fk, sc, k, (f / IDLE + 0.5 * k) % 1.0)
    sc['flame'] = (1 + 0.10 * sin(3 * w + 1), 1 + 0.22 * sin(2 * w) + 0.12 * sin(5 * w + 2), 1.0)
    fk['flame'] = (axis_rot(4 * D * sin(4 * w), rad(BAY[0])), (0, 0, 0))
    sc['fglow'] = uni(1 + 0.025 * sin(3 * w) + 0.015 * sin(5 * w + 1))
    fk['valveA'] = (axis_rot(9 * D * sin(w), tan_(A_PA)), (0, 0, 0))
    fk['valveB'] = (Rz(7 * D * sin(w + 1.0)), (0, 0, 0))
    for i in R4:
        a = PIER[i]
        sc[GARGN[i]] = uni(1 + 0.014 * sin(w + 1.6 * i))
        fk[HEADN[i]] = (Rz(6 * D * sin(w + 1.3 * i)) @ axis_rot(3 * D * sin(2 * w + i), tan_(a)), (0, 0, 0))
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (i, nm)] = (axis_rot(sgn * 6 * D * sin(w + 0.9 * i + 0.4), rad(a)), (0, 0, 0))
    for i in CHAINS:
        pts = chain_pts(i)
        fk['chain%d' % i] = (axis_rot(1.6 * D * sin(w + 1.1 * i), pts[-1] - pts[0]), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def hide(fk, sc, n, z=0.30):
    """Shrinks a waiting part to a speck inside the base (or a pier foot)."""
    fk[n] = (I4, (0, 0, z - BONES[n][0].z))
    sc[n] = OFF

def pop(fk, sc, n, f, t0, dur, over=1.08, z=0.30):
    if f < t0:
        hide(fk, sc, n, z)
    else:
        sc[n] = uni(grow(f, t0, dur, 0.02, over))

def construct(f):
    fk, sc = rest()
    sc['furn'] = (1.0, curve([(2, 0.01, 's'), (14, 1.04, 'o'), (17, 1.0, 's')], f), 1.0)
    s0 = curve([(8, 0.01, 's'), (24, 1.0, 's')], f)                                # the belly rises in two courses
    s1 = curve([(20, 0.01, 's'), (34, 1.0, 's')], f)
    d0 = -(Z_SPLIT - Z_B0) * (1 - s0)
    d1 = d0 - (Z_RIM0 - Z_SPLIT) * (1 - s1)
    sc['belly0'] = (1.0, s0, 1.0)
    fk['belly1'] = (I4, (0, 0, d0)); sc['belly1'] = (1.0, s1, 1.0)
    fk['rim'] = (I4, (0, 0, d1)); sc['rim'] = (1.0, curve([(28, 0.01, 's'), (40, 1.0, 's')], f), 1.0)
    sc['clamps'] = (1.0, 1.0, 1.0) if f >= 50 else (1.0, curve([(40, 0.01, 's'), (48, 1.08, 'o'), (50, 1.0, 's')], f), 1.0)
    for n, t0, lo in (('hoop0', 34, 0.90), ('hoop1', 30, 0.90), ('straps', 38, 0.90)):   # hoops and straps come out of the stone
        if f < t0:
            fk[n] = (I4, (0, 0, 0.30 - BONES[n][0].z)); sc[n] = (0.8, 0.01, 0.8)
        else:
            k = curve([(t0, lo, 's'), (t0 + 7, 1.012, 'o'), (t0 + 9, 1.0, 's')], f)
            sc[n] = (k, 1.0, k)
    for i in R4:
        sc[PIERN[i]] = (1.0, curve([(4 + 3 * i, 0.01, 's'), (20 + 3 * i, 1.04, 'o'), (23 + 3 * i, 1.0, 's')], f), 1.0)
        pop(fk, sc, WRAPN[i], f, 25 + 3 * i, 8, 1.06, z=0.08)
        pop(fk, sc, SKN[i], f, 44 + 2 * i, 8, 1.15)
        pop(fk, sc, GARGN[i], f, 44 + 3 * i, 12, 1.08, z=0.08)
        fold = curve([(48 + 3 * i, 1.0, 's'), (61 + 3 * i, -0.08, 'o'), (65 + 3 * i, 0.0, 's')], f)   # wings unfold
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (i, nm)] = (axis_rot(-sgn * 70 * D * fold, rad(PIER[i])), (0, 0, 0))
            sc['wing%d%s' % (i, nm)] = uni(1 - 0.45 * max(fold, 0.0))
        if f < 63 + i:                                                            # pier runes light
            sc[PRUNEN[i]] = OFF
        else:
            sc[PRUNEN[i]] = uni(grow(f, 63 + i, 6, 0.02, 1.0))
    pop(fk, sc, 'pipeA', f, 42, 12, 1.04)
    pop(fk, sc, 'pipeB', f, 46, 12, 1.04)
    for k, n in enumerate(ELBN):
        sc[n] = OFF if f < 36 + 3 * k else uni(grow(f, 36 + 3 * k, 9, 0.02, 1.06))
    for k, i in enumerate(CHAINS):
        pop(fk, sc, 'chain%d' % i, f, 54 + 2 * k, 10, 1.03)
    pop(fk, sc, 'fskull', f, 40, 8, 1.15, z=0.30)
    # the plague waits inside the base, wells up inside the belly and settles
    rise = curve([(50, -(ZP - 0.50), 's'), (52, -(ZP - 0.66), 's'), (66, 0.025, 's'), (71, 0.0, 's')], f)
    ps = curve([(50, 0.50, 's'), (53, 0.97, 's'), (66, 1.0, 's')], f)
    fk['pool'] = (Rz(curve([(48, 1.8, 's'), (72, 0.0, 'o')], f)), (0, 0, rise))
    fk['liner'] = (I4, (0, 0, rise)); sc['liner'] = (1.0, curve([(50, 0.02, 's'), (56, 1.0, 's')], f), 1.0)
    sc['pool'] = (ps, curve([(50, 0.05, 's'), (60, 1.0, 's')], f), ps)
    for k, n in enumerate(BUBN):
        pop(fk, sc, n, f, 65 + 0.8 * k, 4, 1.15)
    for n in RIPN:
        hide(fk, sc, n)
        if f >= 71:
            fk[n] = (I4, (0, 0, 0.0)); sc[n] = uni(curve([(71, 0.02, 's'), (72, 1.0, 's')], f))
    for k in range(len(DRIPS)):
        t0 = 64 + 2 * k
        pop(fk, sc, TRAILN[k], f, t0, 6, 1.0)
        pop(fk, sc, DRIPN[k], f, t0 + 3, 4, 1.1)
    for k, n in enumerate(WINN):                                                  # windows and the fire light last
        sc[n] = OFF if f < 60 + 1.5 * k else uni(grow(f, 60 + 1.5 * k, 5, 0.02, 1.0))
    sc['fglow'] = OFF if f < 58 else uni(grow(f, 58, 6, 0.02, 1.0))
    sc['flame'] = OFF if f < 62 else (1.0, grow(f, 62, 8, 0.02, 1.25), 1.0)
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

# Flow paints red glow onto the stone and iron round the windows, the fire, the runes and the rim; those surfaces are
# bare at the start of Construct, so turn every strongly red texel of the stone and iron (not the cloth wraps) grey.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    wraps = {g.index for g in ob.vertex_groups if g.name.startswith('wrap')}
    for p in ob.data.polygons:
        if p.material_index in (STONE, IRONM) and ob.data.vertices[p.vertices[0]].groups[0].group not in wraps:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    a = np.asarray(im).astype(np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    red = (np.asarray(mask) > 0) & (r > 1.35 * g + 10)
    v = 0.5 * (g + b_) + 0.12 * (r - g) + 4
    for c, k in ((0, 1.0), (1, 1.0), (2, 1.06)):
        a[..., c] = np.where(red, np.clip(v * k, 0, 255), a[..., c])
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('PAINT greyed', int(red.sum()), 'red texels on stone and iron', flush=True)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone and the iron are near-black charcoal and must stay as dark as rendered, never pale or mid-grey. '
        'The glowing red liquid with its bubbles, the red windows, the red fire behind the bars, the red rune marks and the red eyes glow exactly as rendered: '
        'keep their shapes and colours, paint nothing over them and paint no red glow onto the stone or iron around them. '
        'Keep every gargoyle, wing, chain, pipe, valve wheel, skull, stud and block exactly where the render shows it; add no parts, no ground.')
UNIT = dict(
    slug='plague_vat',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/plague_vat_idle.png',
    describe='a gothic vampire plague vat: a huge round cauldron built of near-black charcoal stone blocks and bound with riveted dark iron, brimming with bubbling glowing red liquid; a stepped round stone base with small pointed-arch barred windows glowing red, a bulging belly with a riveted iron hoop, vertical iron straps with pyramid studs and bone-coloured skulls, and a thick stone rim gripped by sixteen iron clamps; four square stone buttress piers wrapped with dark red cloth, each carrying a small crouching winged dark grey stone gargoyle that faces outward; a gabled stone furnace house with a glowing barred arch and a bone skull, dark iron pipes with flanges and valve hand wheels, and iron chains sagging from pier to pier',
    paint_style='hand-painted dark gothic fantasy look: near-black charcoal stone blocks with clear mortar joints, chipped lighter grey edges and cracks; dark worn iron bands, clamps and pipes with round rivets, scratches and dull grey edge highlights; dark grey carved stone gargoyles with ribs, claws and leathery wing membranes; aged bone-coloured skulls with dark eye sockets; dark crimson cloth wraps with folds; brown-black iron chain links. Very dark values with strong contrast. Matte stone, iron with only a little sheen, no bright greys.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
