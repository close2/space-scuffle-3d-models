"""Graveyard Pit (Nocturne Coven, footprint 3 x 3 cells = 3 x 3 m): a walled graveyard on a raised terrace round a
square sunken pit that holds a glowing red mist. The outline is a square with cut corners: dark stone walls with iron
railings between spiked pillars, a gate with an iron arch and gargoyles on +X (steps lead up into the lower court),
a closed iron gate between winged-skull pillars on -Y, a gargoyle gate with two red lanterns and a stair down into the
court on -X, and a gabled crypt with an open grave on +Y. Dead trees stand in three corners; gravestones, a bone altar
and kerb stones fill the terrace and the court. The artwork's mist and lights are red (the catalog text says green).
Run: ../../kit/unit.sh buildings/graveyard_pit stills clip=Idle clip=Construct

The kit's game camera stands at the (+x, -y) corner, which is the artwork's near corner, so nothing is turned; the
flanks differ, hence the added 'left' paint view. No weapon, so no fx_muzzle.
Idle: the mist heaves and drifts, the brighter upper sheet rises through the lower one (the glow pulses), tree limbs
sway, the lanterns swing a little. Construct: the terrace swells out of a flat slab and leaves the pit sunk, the walls
rise side by side, pillars, kerbs and stairs follow, railings, crypt, gates and gravestones grow, statues appear, the
trees grow, the mist fills the pit and the lights come on last."""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.25, 0.25, 0.28); ST_L = L(0.40, 0.40, 0.44); ST_D = L(0.11, 0.11, 0.13)
DIRT = L(0.27, 0.21, 0.15); DIRT_D = L(0.15, 0.12, 0.09); FLAG = L(0.33, 0.31, 0.32)
GRAVE = L(0.50, 0.52, 0.50); GRAVE_D = L(0.24, 0.27, 0.25)
BONE = L(0.82, 0.76, 0.58); BONE_D = L(0.42, 0.36, 0.25)
IRON_C = L(0.17, 0.12, 0.11); IRON_L = L(0.30, 0.22, 0.19)
BARK = L(0.34, 0.25, 0.19); BARK_D = L(0.15, 0.11, 0.09); BARK_L = L(0.48, 0.38, 0.29)
BAN = L(0.50, 0.07, 0.07); BAN_D = L(0.24, 0.03, 0.04)
GARG = L(0.22, 0.22, 0.27); GARG_L = L(0.36, 0.36, 0.43)
PIT_D = L(0.10, 0.05, 0.06); PIT_R = L(0.55, 0.08, 0.06)
M_D = L(0.30, 0.02, 0.02); M_M = L(0.72, 0.08, 0.05); M_L = L(1.0, 0.36, 0.22)
G_D = L(0.20, 0.01, 0.01); G_L = L(1.0, 0.22, 0.12)
STONE, IRON, MISTM, GLOWM = range(4)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Iron', rough=0.6, coat=0.0, paint=False),                  # railings, gates, arches: too thin to paint
    dict(name='Mist', emit=0.20, rough=0.5, coat=0.0, paint=False),       # tones from vertex colours
    dict(name='Glow', emit=0.9, rough=0.3, coat=0.0, paint=False),        # lanterns, crypt door, grave, runes
]
D = pi / 180
X, Y = V((1, 0, 0)), V((0, 1, 0))
LIM = 1.5                    # half the footprint
ZT, ZW, ZC, ZF = 0.56, 0.62, 0.37, 0.03      # terrace, wall top, lower court, pit floor
RP = 0.50                    # half the pit
OCT = [(1.5, -0.95), (1.5, 0.95), (0.95, 1.5), (-0.95, 1.5), (-1.5, 0.95), (-1.5, -0.95), (-0.95, -1.5), (0.95, -1.5)]
# the lower court's outline (anticlockwise, star-shaped about the origin): gate on +X, stair notch on -X
RET = [(1.20, -0.24), (1.20, 0.24), (1.02, 0.30), (0.98, 0.62), (0.62, 0.74), (-0.30, 0.70), (-0.66, 0.58), (-0.74, 0.22), (-0.74, 0.14),
       (-1.22, 0.12), (-1.22, -0.32), (-0.74, -0.34), (-0.74, -0.40), (-0.86, -0.80), (-0.52, -1.02), (0.30, -1.04), (0.82, -0.98),
       (1.04, -0.66), (1.02, -0.30)]
RET_SKIP = (0, 9)            # edges without coping: the gate and the head of the stair
GATE_A = 11.4 * D            # half angle of the +X gate channel
# side -> (distance of the gate's centre along the side, half opening)
GATES = {0: (0.95, 0.24), 4: (1.05, 0.24), 6: (1.10, 0.22)}
NOFENCE = {2: (0.10, 0.74)}  # the crypt stands here

def uni(s): return (s, s, s)
def rad(a): return V((cos(a), sin(a), 0))
def dk(c, f): return tuple(x * f for x in c)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37))) + 1.3) * 43758.5453) % 1.0

def ray(poly, a):
    """Distance from the origin to a star-shaped polygon along angle a."""
    dx, dy = cos(a), sin(a)
    best = 9.0
    for i in range(len(poly)):
        (x0, y0), (x1, y1) = poly[i], poly[(i + 1) % len(poly)]
        ex, ey = x1 - x0, y1 - y0
        den = dx * ey - dy * ex
        if abs(den) < 1e-9:
            continue
        t = (x0 * ey - y0 * ex) / den
        u = (x0 * dy - y0 * dx) / den
        if t > 0 and -1e-6 <= u <= 1 + 1e-6:
            best = min(best, t)
    return best

def side(i):
    """Side i of the outline: start, direction, length, inward normal."""
    a, c = V((*OCT[i], 0)), V((*OCT[(i + 1) % 8], 0))
    d = c - a
    ln = d.length
    d /= ln
    return a, d, ln, V((-d.y, d.x, 0))

def spt(i, s, inset, z=0.0):
    a, d, ln, n = side(i)
    return a + d * s + n * inset + Z * z

# ------------------------------------------------------------------ bones
def bn(name, head, parent='root'):
    bone(name, V(head), V(head) + Z * 0.2, parent)

bn('root', (0, 0, 0), None)
bn('ground', (0, 0, 0))
PILLARS = []                 # (bone, centre, height, kind)
for i in range(8):
    bn('wall%d' % i, spt(i, side(i)[2] / 2, 0.08))
    bn('fence%d' % i, spt(i, side(i)[2] / 2, 0.085, ZW - 0.08))
    c = V((*OCT[i], 0)) * 0.925
    bn('pc%d' % i, c)
    PILLARS.append(('pc%d' % i, c, 0.86 + 0.10 * hsh(i, 3), 'broken' if i == 2 else 'spike'))
for i, (gc, gh) in GATES.items():
    for k, sg in enumerate((-1, 1)):
        c = spt(i, gc + sg * (gh + 0.10), 0.115)
        bn('pg%d%d' % (i, k), c)
        PILLARS.append(('pg%d%d' % (i, k), c, 0.90, 'flat'))
for q in range(4):
    bn('cope%d' % q, P(0.85, (45 + 90 * q) * D, ZC - 0.05))
    bn('kerb%d' % q, P(RP + 0.05, 90 * q * D, ZC - 0.12))
bn('stairs', (-0.98, -0.10, ZC - 0.05))
bn('steps', (1.30, 0, 0.0))
# gravestones: (x, y, facing in degrees, half width, height, kind, lean, on the court?)
GRAVES = [(-0.52, 1.08, -60, 0.085, 0.30, 'round', 0.06, 0), (-0.22, 1.20, -80, 0.06, 0.20, 'round', -0.10, 0), (0.12, 1.12, -75, 0.07, 0.24, 'point', 0.05, 0),
          (1.22, 0.62, -20, 0.075, 0.34, 'cross', 0.04, 0), (1.26, 0.40, -30, 0.05, 0.16, 'round', -0.12, 0), (1.22, -0.48, -20, 0.065, 0.24, 'round', 0.10, 0),
          (1.23, -0.74, -40, 0.055, 0.19, 'point', -0.08, 0), (1.06, -1.06, -45, 0.085, 0.27, 'round', 0.03, 0), (0.60, -1.22, -70, 0.06, 0.20, 'round', 0.12, 0),
          (-0.34, -1.21, -65, 0.075, 0.28, 'round', -0.07, 0), (-1.10, -0.62, -30, 0.07, 0.25, 'round', 0.08, 0), (-1.06, -0.86, -50, 0.05, 0.17, 'point', -0.10, 0),
          (-1.08, 0.46, -30, 0.075, 0.28, 'point', 0.05, 0), (-1.16, 0.72, -25, 0.055, 0.36, 'cross', -0.04, 0),
          (-0.42, 0.60, -70, 0.07, 0.22, 'round', 0.10, 1), (-0.08, 0.62, -80, 0.08, 0.27, 'round', -0.04, 1), (-0.60, -0.62, -20, 0.075, 0.25, 'round', 0.09, 1),
          (0.20, 0.64, -85, 0.055, 0.17, 'point', 0.14, 1)]
for k, g in enumerate(GRAVES):
    bn('gs%d' % k, (g[0], g[1], (ZC if g[7] else ZT) - 0.04))
# trees: (x, y, height above the terrace, seed, first limb's direction in degrees)
TREES = [(-1.02, 1.02, 1.18, 5, -70), (-1.10, -1.08, 0.90, 9, 20), (1.10, 1.10, 0.96, 14, 200)]
for k, t in enumerate(TREES):
    bn('tree%d' % k, (t[0], t[1], ZT - 0.05))
    for c in 'abc':
        bn('tree%d%s' % (k, c), (t[0], t[1], ZT + t[2] * 0.40), 'tree%d' % k)
STATUES = [('gar0', 'pg00'), ('gar1', 'pg01'), ('gar2', 'pg40'), ('gar3', 'pg41'), ('sk0', 'pg60'), ('sk1', 'pg61')]
for n, pb in STATUES:
    c = [p for p in PILLARS if p[0] == pb][0]
    bn(n, c[1] + Z * (c[2] + 0.03))
for i in (0, 4):
    bn('arch%d' % i, spt(i, GATES[i][0], 0.115, 0.87))
bn('gate6', spt(6, GATES[6][0], 0.04, 0.10))
bn('gate4', spt(4, GATES[4][0], 0.10, ZT - 0.05))
LANS = [spt(4, 0.36, 0.10, ZW - 0.1), spt(4, 1.72, 0.10, ZW - 0.1)]
LAN_H = (1.45, 1.31)
for k, p in enumerate(LANS):
    bn('lan%d' % k, p)
    bn('lamp%d' % k, V((p.x + 0.17, p.y, LAN_H[k] - 0.02)), 'lan%d' % k)
CRYPT = V((0.52, 1.27, ZT - 0.02))
bn('crypt', CRYPT)
bn('cglow', CRYPT + V((0, 0.02, 0.25)))
GRAVE_C = V((0.52, 0.97, ZT))
bn('grave', GRAVE_C - Z * 0.05)
bn('gglow', GRAVE_C - Z * 0.03)
ALTAR = V((0.80, 0.44, ZC))
bn('altar', ALTAR - Z * 0.04)
bn('runes', (0, 0, 0.05))
bn('mist0', (0, 0, 0.02))
bn('mist1', (0, 0, 0.02))

# ------------------------------------------------------------------ solids (flat shaded, one chart each)
def fl(b, vs, uvs, mat):
    b.face(vs, uvs, mat, uvs)
    b.charts[-1][2][-1].smooth = False

def hexa(b, bot, top, bone_, cs, ct=None, mat=STONE, shade=0.55):
    """A six-sided block from four bottom and four top corners (anticlockwise seen from above)."""
    bot, top = [V(p) for p in bot], [V(p) for p in top]
    ct = ct or cs
    e = [(bot[(i + 1) % 4] - bot[i]).length for i in range(4)]
    h = max((top[i] - bot[i]).length for i in range(4))
    w, d = (top[1] - top[0]).length, (top[2] - top[1]).length
    per = sum(e)
    b.charts.append([per + w + 0.01, max(h, d), []])
    vb = [b.vert(p, dk(cs, shade), bone_, 0.0) for p in bot]
    vt = [b.vert(p, ct, bone_, 1.0) for p in top]
    x = 0.0
    for i in range(4):
        j = (i + 1) % 4
        fl(b, (vb[i], vb[j], vt[j], vt[i]), ((x, 0), (x + e[i], 0), (x + e[i], h), (x, h)), mat)
        x += e[i]
    uv = ((per + 0.01, 0), (per + 0.01 + w, 0), (per + 0.01 + w, d), (per + 0.01, d))
    fl(b, vt, uv, mat)
    fl(b, vb[::-1], uv[::-1], mat)

SG = ((-1, -1), (1, -1), (1, 1), (-1, 1))

def frust(b, c, sx, sy, h, bone_, cs, ct=None, yaw=0.0, tp=(1.0, 1.0), lean=(0.0, 0.0), dz=None, mat=STONE, shade=0.55):
    """A block standing on c: half sizes sx (along yaw) and sy, height h; tp scales the top, lean shifts it, dz
    raises its four corners."""
    c, u, v = V(c), rad(yaw), rad(yaw + pi / 2)
    bot = [c + u * sx * p + v * sy * q for p, q in SG]
    top = [c + u * (sx * tp[0] * p + lean[0]) + v * (sy * tp[1] * q + lean[1]) + Z * (h + (dz[i] if dz else 0.0)) for i, (p, q) in enumerate(SG)]
    hexa(b, bot, top, bone_, cs, ct, mat, shade)

def pyr(b, c, sx, sy, h, bone_, cs, ct=None, yaw=0.0, lean=(0.0, 0.0), mat=STONE):
    c, u, v = V(c), rad(yaw), rad(yaw + pi / 2)
    b.charts.append([4 * (sx + sy), max(h, 2 * sy), []])
    vb = [b.vert(c + u * sx * p + v * sy * q, cs, bone_, 0.0) for p, q in SG]
    va = b.vert(c + u * lean[0] + v * lean[1] + Z * h, ct or cs, bone_, 1.0)
    x = 0.0
    for i in range(4):
        w = 2 * (sx if i % 2 == 0 else sy)
        fl(b, (vb[i], vb[(i + 1) % 4], va), ((x, 0), (x + w, 0), (x + w / 2, h)), mat)
        x += w
    fl(b, vb[::-1], ((0, 0), (2 * sx, 0), (2 * sx, 2 * sy), (0, 2 * sy)), mat)

def extr(b, prof, o, U, W, th, bone_, colf, mat=STONE):
    """A flat slab: the outline prof [(u, w)] in the plane through o spanned by U and W, th thick.
    colf(u, w, front) gives the colour; the front looks along U x W."""
    o, U, W = V(o), V(U).normalized(), V(W).normalized()
    N = U.cross(W).normalized()
    u0, w0 = min(p[0] for p in prof), min(p[1] for p in prof)
    pw, ph = max(p[0] for p in prof) - u0, max(p[1] for p in prof) - w0
    m = len(prof)
    seg = [hypot(prof[(i + 1) % m][0] - prof[i][0], prof[(i + 1) % m][1] - prof[i][1]) for i in range(m)]
    b.charts.append([max(2 * pw + 0.01, sum(seg)), ph + th + 0.005, []])
    vf = [b.vert(o + U * u + W * w + N * th / 2, colf(u, w, True), bone_, 0.0) for u, w in prof]
    vk = [b.vert(o + U * u + W * w - N * th / 2, colf(u, w, False), bone_, 0.0) for u, w in prof]
    fl(b, vf, [(u - u0, w - w0) for u, w in prof], mat)
    fl(b, vk[::-1], [(pw + 0.01 + u - u0, w - w0) for u, w in prof][::-1], mat)
    x = 0.0
    for i in range(m):
        j = (i + 1) % m
        fl(b, (vf[i], vk[i], vk[j], vf[j]), ((x, ph + 0.005), (x, ph + 0.005 + th), (x + seg[i], ph + 0.005 + th), (x + seg[i], ph + 0.005)), mat)
        x += seg[i]

def skin(b, rows, bone_, colf, mat=0, closed=True, flat=True):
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
            b.charts[-1][2][-1].smooth = not flat
    return vs

def stone(tone):
    """(side colour, top colour) of a block; tone 0 .. 1."""
    return mix(ST_D, ST, 0.35 + 0.65 * tone), mix(ST, ST_L, 0.45 + 0.55 * tone)

# ------------------------------------------------------------------ the ground: terrace, court and pit in one skin
def columns():
    """The angles of the ground's columns: evenly spread, plus every corner of the outlines."""
    fixed = [atan2(y, x) for x, y in RET + OCT] + [(45 + 90 * i) * D for i in range(4)]
    fixed += [s * (GATE_A - 0.4 * D) for s in (1, -1)] + [s * (GATE_A + 0.5 * D) for s in (1, -1)]
    fixed = [a % (2 * pi) for a in fixed]
    out = list(fixed)
    for i in range(44):
        a = 2 * pi * i / 44
        if all(min(abs(a - f), 2 * pi - abs(a - f)) > 2.2 * D for f in fixed):
            out.append(a)
    return sorted(out)

OCT_IN = [(x - 0.06 * (1 if x > 0 else -1), y - 0.06 * (1 if y > 0 else -1)) for x, y in OCT]

def build_ground(b):
    A = columns()
    def col(a):
        gate = min(a, 2 * pi - a) < GATE_A
        ro = 1.21 / cos(a) if gate else ray(OCT_IN, a)
        rin, rp = min(ray(RET, a), ro - 0.008), RP / max(abs(cos(a)), abs(sin(a)))
        zt = ZC if gate else ZT
        bump = lambda r, k: 0.022 * (hsh(round(a * 40), k) - 0.5)
        return [(ro, 0.0), (ro, zt), ((ro + rin) / 2, zt + bump(0, 1)), (rin + 0.004, zt), (rin + 0.002, max(zt - 0.04, ZC)), (rin, ZC),
                ((rin + rp) / 2 + 0.03, ZC + 0.4 * bump(0, 2)), (rp + 0.004, ZC), (rp, ZF + 0.02), (rp * 0.5, ZF), (0.03, ZF)]
    rows = list(zip(*[[P(r, a, z) for r, z in col(a)] for a in A]))
    def colf(i, j, p):
        n = hsh(j, i)
        if i == 0: return ST_D
        if i <= 3: return mix(DIRT_D, DIRT, 0.25 + 0.75 * n) if p.z > ZC + 0.05 else mix(ST_D, FLAG, 0.4 + 0.5 * n)
        if i <= 5: return mix(ST_D, ST, 0.5 * n if i == 5 else 0.5 + 0.4 * n)
        if i <= 7: return mix(ST, FLAG, 0.3 + 0.7 * n)
        return mix(PIT_D, PIT_R, 0.12) if i == 8 else dk(PIT_D, 0.5)             # the floor is dark until the mist covers it
    vs = skin(b, [list(r) for r in rows], 'ground', colf)
    n = len(A)
    uv = [(0.03 + 0.03 * cos(a), 0.03 + 0.03 * sin(a)) for a in A]
    b.charts.append([0.06, 0.06, []])
    fl(b, vs[-1], uv, STONE)

# ------------------------------------------------------------------ walls, pillars, railings
def spans(i):
    """The stretches of side i between pillars: [(s0, s1)]."""
    ln = side(i)[2]
    if i in GATES:
        gc, gh = GATES[i]
        return [(0.14, gc - gh - 0.20), (gc + gh + 0.20, ln - 0.14)]
    return [(0.14, ln - 0.14)]

def build_walls(b):
    for i in range(8):
        a, d, ln, n = side(i)
        yaw = atan2(d.y, d.x)
        for s0, s1 in spans(i):
            frust(b, spt(i, (s0 + s1) / 2, 0.085), (s1 - s0) / 2 + 0.03, 0.085, 0.11, 'wall%d' % i, *stone(0.3), yaw=yaw, tp=(1.0, 0.9))
            k = max(1, round((s1 - s0) / 0.27))
            cuts = [s0] + [s0 + (s1 - s0) * (j + 0.5 * (hsh(i, j, 1) - 0.5)) / k for j in range(1, k)] + [s1]
            for j in range(k):
                h = hsh(i, j, 2)
                broken = h < 0.16
                top = ZW - 0.11 * hsh(i, j, 5) - 0.06 if broken else ZW + 0.035 * (hsh(i, j, 3) - 0.5)
                dz = [0.07 * (hsh(i, j, 6 + c) - 0.5) for c in range(4)] if broken else [0.012 * (hsh(i, j, 6 + c) - 0.5) for c in range(4)]
                frust(b, spt(i, (cuts[j] + cuts[j + 1]) / 2, 0.088, 0.09), (cuts[j + 1] - cuts[j]) / 2 - 0.004, 0.064 + 0.008 * hsh(i, j, 4), top - 0.09,
                      'wall%d' % i, *stone(hsh(i, j, 9)), yaw=yaw + 0.03 * (hsh(i, j, 10) - 0.5), dz=dz)
                if not broken and hsh(i, j, 11) > 0.2:             # a cap stone, a little wider than the wall
                    frust(b, spt(i, (cuts[j] + cuts[j + 1]) / 2, 0.088, top - 0.012), (cuts[j + 1] - cuts[j]) / 2 - 0.012, 0.082, 0.04, 'wall%d' % i,
                          *stone(0.6 + 0.4 * hsh(i, j, 12)), yaw=yaw + 0.04 * (hsh(i, j, 13) - 0.5), tp=(0.97, 0.9))

def build_pillars(b):
    for name, c, h, kind in PILLARS:
        cs, ct = stone(0.55)
        lean = (0.012 * (hsh(c.x, c.y) - 0.5), 0.012 * (hsh(c.y, c.x) - 0.5))
        frust(b, c, 0.125, 0.125, 0.11, name, *stone(0.35), tp=(0.92, 0.92))
        if kind == 'broken':
            frust(b, c + Z * 0.10, 0.098, 0.098, h * 0.72, name, cs, ct, lean=lean, dz=(0.0, 0.10, 0.03, -0.06))
            continue
        frust(b, c + Z * 0.10, 0.098, 0.098, h - 0.10, name, cs, ct, lean=lean)
        top = c + V((lean[0], lean[1], h))
        frust(b, top, 0.122, 0.122, 0.055, name, *stone(0.75), tp=(0.94, 0.94))
        if kind == 'spike':
            pyr(b, top + Z * 0.05, 0.082, 0.082, 0.22, name, ST_D, ST, lean=(lean[0] * 2, lean[1] * 2))

def spear(b, p, h, bone_, w=0.011, lean=(0.0, 0.0)):
    frust(b, p, w, w, h, bone_, IRON_C, IRON_L, lean=lean, mat=IRON, shade=0.8)
    pyr(b, V(p) + V((lean[0], lean[1], h - 0.004)), 0.021, 0.021, 0.055, bone_, IRON_C, IRON_L, mat=IRON)

def build_fences(b):
    for i in range(8):
        a, d, ln, n = side(i)
        yaw = atan2(d.y, d.x)
        for s0, s1 in spans(i):
            if i in NOFENCE:
                s0 = max(s0, NOFENCE[i][1])
            s0, s1 = s0 - 0.03, s1 + 0.03
            k = max(2, round((s1 - s0) / 0.092))
            for j in range(k):
                if hsh(i, j, 21) < 0.07:
                    continue                                   # a missing bar
                s = s0 + (s1 - s0) * (j + 0.5) / k
                bent = hsh(i, j, 22) < 0.12
                spear(b, spt(i, s, 0.085, ZW - 0.03), (0.34 if j % 2 else 0.28) - (0.05 if bent else 0.0), 'fence%d' % i,
                      lean=(0.05 * (hsh(i, j, 23) - 0.5), 0.03 * (hsh(i, j, 24) - 0.5)) if bent else (0.0, 0.0))
            for z in (ZW + 0.07, ZW + 0.19):
                frust(b, spt(i, (s0 + s1) / 2, 0.085, z), (s1 - s0) / 2, 0.009, 0.018, 'fence%d' % i, IRON_C, IRON_L, yaw=yaw, mat=IRON, shade=0.8)

def gate_bars(b, i, z0, h, inset, bone_):
    gc, gh = GATES[i]
    yaw = atan2(side(i)[1].y, side(i)[1].x)
    k = 9
    for j in range(k):
        u = (j + 0.5) / k
        spear(b, spt(i, gc - gh + 2 * gh * u, inset, z0), h * (0.72 + 0.28 * sin(pi * u)), bone_, w=0.012)
    for z in (z0 + 0.06, z0 + h * 0.55):
        frust(b, spt(i, gc, inset, z), gh, 0.010, 0.02, bone_, IRON_C, IRON_L, yaw=yaw, mat=IRON, shade=0.8)

def build_banners(b):
    # (pillar bone, outward direction of the face that carries the banner)
    for k, (name, nrm) in enumerate([('pc7', -Y), ('pc0', X), ('pc6', -Y), ('pc5', -Y), ('pg40', X), ('pg41', X), ('pc1', X), ('pc4', -Y)]):
        c, h = [(p[1], p[2]) for p in PILLARS if p[0] == name][0]
        U = Z.cross(nrm)                                       # U x Z = nrm
        w, ln = 0.062, 0.25 + 0.05 * hsh(k, 31)
        prof = [(-w, 0), (w, 0), (w, -ln), (0.01, -ln * 0.78), (-w, -ln * (0.9 + 0.1 * hsh(k, 32)))]
        extr(b, prof, c + nrm * 0.106 + Z * (h - 0.06), U, Z, 0.012, name, lambda u, w_, f: mix(BAN, BAN_D, ss(0.0, -0.3, w_)))

def build_reliefs(b):
    """A ribcage and spine in bone on the gate pillars' outer faces."""
    for name, nrm in (('pg60', -Y), ('pg61', -Y), ('pg00', X), ('pg01', X)):
        c, h = [(p[1], p[2]) for p in PILLARS if p[0] == name][0]
        yaw = atan2(nrm.y, nrm.x)
        o = c + nrm * 0.100
        frust(b, o + Z * (h - 0.50), 0.012, 0.014, 0.42, name, BONE_D, BONE, yaw=yaw, shade=1.0)
        for j in range(4):
            frust(b, o + Z * (h - 0.13 - 0.058 * j), 0.011, 0.07 - 0.008 * j, 0.026, name, BONE_D, BONE, yaw=yaw, shade=1.0)
        frust(b, o + Z * (h - 0.44), 0.011, 0.055, 0.035, name, BONE_D, BONE, yaw=yaw, shade=1.0)

# ------------------------------------------------------------------ court: coping, kerbs, pit lining, stairs
def build_coping(b):
    m = len(RET)
    for e in range(m):
        if e in RET_SKIP:
            continue
        p0, p1 = V((*RET[e], 0)), V((*RET[(e + 1) % m], 0))
        d = p1 - p0
        ln = d.length
        d /= ln
        out = V((d.y, -d.x, 0))
        k = max(1, round(ln / 0.21))
        cuts = [0.0] + [ln * (j + 0.4 * (hsh(e, j, 41) - 0.5)) / k for j in range(1, k)] + [ln]
        for j in range(k):
            mid = p0 + d * (cuts[j] + cuts[j + 1]) / 2 + out * 0.036
            q = int((atan2(mid.y, mid.x) % (2 * pi)) // (pi / 2))
            sunk = hsh(e, j, 42) < 0.14
            frust(b, mid + Z * (ZT - 0.08), (cuts[j + 1] - cuts[j]) / 2 + (0.03 if j in (0, k - 1) else -0.004), 0.066, 0.115 - (0.05 if sunk else 0.0) + 0.02 * hsh(e, j, 43),
                  'cope%d' % q, *stone(0.3 + 0.7 * hsh(e, j, 44)), yaw=atan2(d.y, d.x) + 0.05 * (hsh(e, j, 45) - 0.5),
                  dz=[0.014 * (hsh(e, j, 46 + c) - 0.5) for c in range(4)])

def build_pit(b):
    for q in range(4):
        out, along = rad(q * pi / 2), rad(q * pi / 2 + pi / 2)
        name = 'kerb%d' % q
        cuts = [-RP, -RP + 0.26 + 0.06 * hsh(q, 51), 0.02 + 0.08 * (hsh(q, 52) - 0.5), RP - 0.2 - 0.07 * hsh(q, 53), RP + 0.17]
        for j in range(4):                                     # kerb stones round the edge
            mid = out * (RP + 0.085) + along * (cuts[j] + cuts[j + 1]) / 2
            frust(b, mid + Z * (ZC - 0.03), 0.085 + 0.012 * (hsh(q, j, 54) - 0.5), (cuts[j + 1] - cuts[j]) / 2 - 0.006, 0.06 + 0.022 * hsh(q, j, 55), name,
                  *stone(0.5 + 0.5 * hsh(q, j, 56)), yaw=q * pi / 2 + 0.04 * (hsh(q, j, 57) - 0.5), dz=[0.012 * (hsh(q, j, 58 + c) - 0.5) for c in range(4)])
        cuts = [-RP + 0.05, -0.22 + 0.06 * hsh(q, 61), 0.04 + 0.05 * hsh(q, 62), 0.27 + 0.05 * hsh(q, 63), RP - 0.05]
        for j in range(4):                                     # upright slabs lining the wall, lit red from below
            mid = out * (RP - 0.028) + along * (cuts[j] + cuts[j + 1]) / 2
            frust(b, mid + Z * ZF, 0.03, (cuts[j + 1] - cuts[j]) / 2 - 0.005, ZC - ZF - 0.03 - 0.09 * hsh(q, j, 64), name, mix(PIT_R, PIT_D, 0.62),
                  mix(PIT_D, ST, 0.5), yaw=q * pi / 2, dz=[0.03 * (hsh(q, j, 65 + c) - 0.5) for c in range(4)], shade=1.0)
        for j in range(2):                                     # glowing runes
            mid = out * (RP - 0.062) + along * (-0.2 + 0.4 * j + 0.1 * (hsh(q, j, 71) - 0.5))
            frust(b, mid + Z * (0.19 + 0.04 * hsh(q, j, 72)), 0.004, 0.012, 0.085, 'runes', G_L, G_L, yaw=q * pi / 2, lean=(0.0, 0.02 * (hsh(q, j, 73) - 0.5)), mat=GLOWM, shade=1.0)

def build_stairs(b):
    n = 5
    for i in range(n):                                         # down from the -X gate into the court
        top = ZT - (i + 1) * (ZT - ZC) / (n + 1)
        frust(b, (-1.22 + 0.048 + 0.096 * i, -0.10, ZC - 0.01), 0.05, 0.215, top - ZC + 0.01, 'stairs', *stone(0.5 + 0.5 * hsh(i, 81)),
              yaw=0.03 * (hsh(i, 82) - 0.5), dz=[0.012 * (hsh(i, 83 + c) - 0.5) for c in range(4)])
    for i in range(3):                                         # up through the +X gate
        frust(b, (1.25 + 0.1 * i, 0, 0.0), 0.052, 0.235, ZC * (3 - i) / 4 + 0.012, 'steps', *stone(0.5 + 0.5 * hsh(i, 91)),
              dz=[0.012 * (hsh(i, 93 + c) - 0.5) for c in range(4)])

# ------------------------------------------------------------------ gravestones, crypt, grave, altar
def grave_prof(w, h, kind):
    if kind == 'round':
        return [(-w, 0), (w, 0), (w, h - w), (0.72 * w, h - 0.28 * w), (0, h), (-0.72 * w, h - 0.28 * w), (-w, h - w)]
    if kind == 'point':
        return [(-w, 0), (w, 0), (w, 0.74 * h), (0, h), (-w, 0.74 * h)]
    a, t = 0.34 * w, 0.62 * h                                  # a cross on a foot
    return [(-w, 0), (w, 0), (w, 0.30 * h), (a, 0.36 * h), (a, t), (w, t), (w, t + 2 * a), (a, t + 2 * a), (a, h), (-a, h), (-a, t + 2 * a),
            (-w, t + 2 * a), (-w, t), (-a, t), (-a, 0.36 * h), (-w, 0.30 * h)]

def build_graves(b):
    for k, (x, y, face, w, h, kind, lean, court) in enumerate(GRAVES):
        nrm = rad(face * D)
        U = Z.cross(nrm)
        W = (Z + U * lean - nrm * 0.06).normalized()
        base = V((x, y, (ZC if court else ZT) - 0.02))
        tone = 0.5 + 0.5 * hsh(k, 101)
        colf = lambda u, w_, f, h=h, tone=tone: mix(GRAVE_D, GRAVE, (0.25 + 0.75 * ss(0.0, h, w_)) * tone * (1.0 if f else 0.6))
        extr(b, grave_prof(w, h, kind), base, U, W, 0.05 if kind != 'cross' else 0.045, 'gs%d' % k, colf)
        if w > 0.07:
            frust(b, base - nrm * 0.0, w * 1.25, 0.05, 0.05, 'gs%d' % k, *stone(0.6), yaw=face * D + pi / 2)

def build_crypt(b):
    W = V((0.03, 0, 1)).normalized()
    out = [(-0.25, 0), (0.25, 0), (0.25, 0.50), (0.30, 0.50), (0.30, 0.565), (0.0, 0.80), (-0.30, 0.565), (-0.30, 0.50), (-0.25, 0.50)]
    extr(b, out, CRYPT, X, W, 0.20, 'crypt', lambda u, w, f: mix(ST_D, ST_L, (0.3 + 0.5 * ss(0.0, 0.8, w)) * (1.0 if f else 0.5)))
    door = [(-0.15, 0.03), (0.15, 0.03), (0.15, 0.36), (0.0, 0.57), (-0.15, 0.36)]              # the dark doorway
    extr(b, door, CRYPT - Y * 0.104, X, W, 0.012, 'crypt', lambda u, w, f: dk(ST_D, 0.35 + 0.5 * ss(0.2, 0.57, w)))
    low = [(-0.13, 0.035), (0.13, 0.035), (0.13, 0.21), (-0.13, 0.21)]                           # red light low in the doorway
    extr(b, low, CRYPT - Y * 0.112, X, W, 0.008, 'cglow', lambda u, w, f: mix(dk(G_L, 0.6), dk(G_D, 0.15), ss(0.035, 0.21, w)), GLOWM)
    for s in (-1, 1):                                          # jamb blocks beside the door
        frust(b, CRYPT + V((s * 0.215, -0.115, 0)), 0.045, 0.03, 0.47, 'crypt', *stone(0.7))
    c = GRAVE_C                                                # the open grave in front of it
    for dx, dy, sx, sy in ((0, 0.20, 0.17, 0.035), (0, -0.20, 0.17, 0.035), (0.14, 0, 0.035, 0.17), (-0.14, 0, 0.035, 0.17)):
        frust(b, c + V((dx, dy, -0.02)), sx, sy, 0.07 + 0.015 * hsh(dx, dy), 'grave', *stone(0.7), dz=[0.012 * (hsh(dx, dy, q) - 0.5) for q in range(4)])
    frust(b, c + Z * 0.0, 0.11, 0.17, 0.016, 'gglow', dk(G_D, 0.35), mix(G_D, G_L, 0.22), tp=(0.6, 0.6), mat=GLOWM, shade=1.0)

def skull(b, c, r, face, bone_):
    f, s = rad(face), rad(face + pi / 2)
    def col(t, th, co):
        q = co - c
        fw, lat, up = q.dot(f), q.dot(s), q.z
        eye = fw > 0.35 * r and abs(abs(lat) - 0.40 * r) < 0.27 * r and abs(up + 0.08 * r) < 0.30 * r
        return BONE_D if eye else mix(BONE_D, BONE, 0.45 + 0.55 * ss(-r, r, up))
    b.blob(c, f * r * 1.08, r * 0.86, r * 0.92, bone_, col, up=Z, n=10, k=7, mat=STONE)
    frust(b, c + f * r * 0.42 - Z * r * 1.22, r * 0.34, r * 0.46, r * 0.52, bone_, BONE_D, BONE, yaw=face, tp=(1.1, 1.15), shade=1.0)

WING = [(0.0, -0.03), (0.02, 0.05), (0.10, 0.15), (0.23, 0.12), (0.185, 0.04), (0.155, 0.075), (0.125, -0.015), (0.095, 0.035), (0.06, -0.055), (0.035, -0.01)]

def wings(b, c, face, bone_, sc, c0, c1):
    """A pair of bat wings spread across the facing direction, their roots at c."""
    f, s = rad(face), rad(face + pi / 2)
    for sg in (1, -1):
        U = (s * sg - f * 0.25).normalized()
        prof = [(u * sc, w * sc) for u, w in WING]
        extr(b, prof if sg == 1 else prof[::-1], c, U, Z, 0.014 * sc, bone_, lambda u, w, fr: mix(c0, c1, ss(-0.05 * sc, 0.17 * sc, w) * (1.0 if fr == (sg == 1) else 0.6)))

def gargoyle(b, c, face, bone_):
    f, s = rad(face), rad(face + pi / 2)
    col = lambda t, th, co: mix(dk(GARG, 0.5), GARG_L, ss(c.z, c.z + 0.26, co.z))
    b.blob(c + Z * 0.085 - f * 0.01, (Z + f * 0.25) * 0.105, 0.062, 0.070, bone_, col, up=f, n=8, k=6, mat=STONE)       # crouching body
    b.blob(c + Z * 0.205 + f * 0.045, f * 0.058, 0.046, 0.048, bone_, col, up=Z, n=7, k=5, mat=STONE)                  # head
    for sg in (1, -1):
        pyr(b, c + Z * 0.235 + s * sg * 0.030 + f * 0.03, 0.014, 0.014, 0.055, bone_, GARG, GARG_L, yaw=face, lean=(0.0, sg * 0.012))   # ears
        frust(b, c + s * sg * 0.045 + f * 0.05, 0.022, 0.018, 0.085, bone_, GARG, GARG_L, yaw=face, tp=(0.7, 0.7))     # forelegs
    wings(b, c + Z * 0.14 - f * 0.045, face, bone_, 1.0, dk(GARG, 0.6), GARG_L)

def build_statues(b):
    top = {n: BONES[n][0] - Z * 0.03 + Z * 0.05 for n, _ in STATUES}
    for n in ('gar0', 'gar1', 'gar2', 'gar3'):
        gargoyle(b, top[n], -35 * D, n)
    for n in ('sk0', 'sk1'):
        c = top[n] + Z * 0.085
        skull(b, c, 0.072, -75 * D, n)
        wings(b, c + Z * 0.0 - rad(-75 * D) * 0.03, -75 * D, n, 1.0, BONE_D, BONE)

def build_arches(b):
    for i in (0, 4):
        gc, gh = GATES[i]
        name = 'arch%d' % i
        p0, p1 = spt(i, gc - gh - 0.10, 0.115, 0.95), spt(i, gc + gh + 0.10, 0.115, 0.95)
        for rise, r in ((0.34, 0.020), (0.20, 0.014)):
            pts = [p0.lerp(p1, t) + Z * rise * (1 - abs(2 * t - 1) ** 1.7) for t in [j / 10 for j in range(11)]]
            b.tube(pts[1:-1], [r] * 9, name, lambda t, th, co: mix(IRON_C, IRON_L, ss(-0.2, 1.0, sin(th))), n=4, mat=IRON, capk=0.3)
            for f in b.charts[-1][2]:
                f.smooth = False
        mid = p0.lerp(p1, 0.5)
        for t in (0.26, 0.74):
            pyr(b, p0.lerp(p1, t) + Z * (0.34 * (1 - abs(2 * t - 1) ** 1.7)), 0.016, 0.016, 0.09, name, IRON_C, IRON_L, mat=IRON)
        skull(b, mid + Z * 0.33 + rad(-35 * D) * 0.02, 0.060, -35 * D, name)

def build_lanterns(b):
    for k, p in enumerate(LANS):
        h = LAN_H[k]
        top = V((p.x, p.y, h))
        col = lambda t, th, co: mix(IRON_C, IRON_L, ss(-0.2, 1.0, sin(th)))
        b.tube([p, V((p.x + 0.01, p.y, h * 0.6)), top - Z * 0.10, top + V((0.05, 0, 0.02)), top + V((0.13, 0, 0.0)), top + V((0.17, 0, -0.05))],
               [0.020, 0.017, 0.015, 0.013, 0.012, 0.010], 'lan%d' % k, col, n=5, mat=IRON, capk=0.4)
        pyr(b, top - Z * 0.11, 0.022, 0.022, 0.20, 'lan%d' % k, IRON_C, IRON_L, mat=IRON)                  # the post's spike
        c = top + V((0.17, 0, -0.06))                                                                    # the lantern hangs from the hook
        pyr(b, c - Z * 0.035, 0.050, 0.050, 0.045, 'lamp%d' % k, IRON_C, IRON_L, mat=IRON)
        frust(b, c - Z * 0.15, 0.030, 0.030, 0.118, 'lamp%d' % k, G_D, G_L, tp=(1.35, 1.35), mat=GLOWM, shade=1.0)
        frust(b, c - Z * 0.165, 0.034, 0.034, 0.018, 'lamp%d' % k, IRON_C, IRON_L, mat=IRON)

def build_altar(b):
    c = ALTAR
    face = -40 * D
    f, s = rad(face), rad(face + pi / 2)
    frust(b, c - Z * 0.02, 0.085, 0.075, 0.17, 'altar', *stone(0.8), yaw=face, tp=(0.9, 0.9))
    skull(b, c + Z * 0.215, 0.055, face, 'altar')
    for sg in (1, -1):                                         # ribs fanning out on both sides
        for j in range(3):
            p = c + s * sg * 0.07 + Z * (0.05 + 0.045 * j) + f * 0.03
            q = p + s * sg * (0.17 - 0.02 * j) + Z * (0.04 + 0.03 * j) + f * 0.03
            b.tube([p, p.lerp(q, 0.5) + Z * 0.035, q, q + s * sg * 0.03 - Z * 0.035], [0.014, 0.013, 0.011, 0.004], 'altar',
                   lambda t, th, co: mix(BONE_D, BONE, ss(-0.4, 0.8, sin(th))), n=4, k=5, mat=STONE, capk=0.8)

# ------------------------------------------------------------------ dead trees
def bark(tone):
    return lambda t, th, co: mix(mix(BARK_D, BARK, 0.3 + 0.7 * tone), BARK_L, 0.7 * ss(0.1, 1.0, sin(th + 0.6)) * (0.6 + 0.4 * sin(17 * t + 9 * tone)))

def branch(b, p, d, ln, r, depth, bone_, rng, inward):
    """A twisting branch that forks twice and ends in thin points."""
    d = (d + inward * 0.22).normalized()
    sd = d.cross(Z).normalized()
    k1, k2 = rng.uniform(-0.45, 0.45), rng.uniform(-0.45, 0.45)
    p1 = p + (d + sd * k1 + Z * 0.15).normalized() * ln * 0.38
    p2 = p1 + (d + sd * (k2 - k1) + Z * 0.35).normalized() * ln * 0.34
    p3 = p2 + (d * 0.7 + sd * rng.uniform(-0.6, 0.6) + Z * rng.uniform(0.1, 0.7)).normalized() * ln * 0.30
    rr = [r, r * 0.86, r * 0.62, max(r * 0.07, 0.003)] if depth else [r, r * 0.8, r * 0.5, 0.003]
    b.tube([p, p1, p2, p3], rr, bone_, bark(rng.random()), n=5 if depth else 4, k=6 if depth else 5, capk=1.5, mat=STONE)
    if depth:
        for q, sg, rk in ((p1, 1, 0.62), (p2, -1, 0.5)):
            dd = (d * 0.6 + sd * sg * rng.uniform(0.6, 1.1) + Z * rng.uniform(0.2, 0.8)).normalized()
            branch(b, q, dd, ln * rng.uniform(0.55, 0.72), r * rk, depth - 1, bone_, rng, inward)

def build_trees(b):
    for k, (x, y, h, seed, az) in enumerate(TREES):
        rng = random.Random(seed)
        name = 'tree%d' % k
        base = V((x, y, ZT - 0.03))
        inward = -V((x, y, 0)).normalized()
        r0 = h * 0.098
        top = base + Z * h * 0.42 + inward * h * 0.05
        pts = [base, base + Z * h * 0.12 + rad(rng.uniform(0, 6.28)) * r0 * 0.5, base + Z * h * 0.28 + rad(rng.uniform(0, 6.28)) * r0 * 0.8, top]
        b.tube(pts, [r0 * 1.7, r0 * 1.08, r0 * 0.95, r0 * 0.80], name, bark(0.4), n=7, k=7, capk=0.4, mat=STONE)
        for j in range(4):                                     # roots
            a = az * D + j * pi / 2 + rng.uniform(-0.4, 0.4)
            b.tube([base + Z * h * 0.10, base + rad(a) * r0 * 1.8 + Z * 0.045, base + rad(a + 0.3) * r0 * 3.6 + Z * 0.012], [r0 * 0.7, r0 * 0.5, r0 * 0.1], name, bark(0.2),
                   n=5, k=5, capk=1.0, mat=STONE)
        for li, c in enumerate('abc'):
            a = az * D + li * 2.1 + rng.uniform(-0.35, 0.35)
            branch(b, top - Z * r0 * 0.8, (rad(a) * rng.uniform(0.55, 0.9) + Z).normalized(), h * rng.uniform(0.52, 0.64), r0 * 0.66, 3 if k == 0 else 2, name + c, rng, inward)

# ------------------------------------------------------------------ the mist
def build_mist(b):
    for k, (half, z0, dome, n) in enumerate(((RP - 0.01, 0.105, 0.035, 11), (RP * 0.74, 0.118, 0.075, 9))):
        def pt(i, j):
            u, v = 2 * i / (n - 1) - 1, 2 * j / (n - 1) - 1
            e = (1 - u * u) * (1 - v * v)
            lump = 0.022 * sin(4.1 * u + 1.7 * k + 2.2 * v) * sin(3.3 * v - 1.1 * u + k) + 0.012 * sin(7.0 * u - 5.0 * v + 2 * k)
            return V((u * half * (0.92 + 0.08 * hsh(i, j, k)), v * half * (0.92 + 0.08 * hsh(j, i, k)), z0 + dome * e ** 0.7 + lump * (0.3 + 0.7 * e)
                      - (0.06 * (1 - e) ** 3 if k else 0.0)))
        rows = [[pt(i, j) for j in range(n)] for i in range(n)]
        def colf(i, j, p, k=k, half=half):
            d = max(abs(p.x), abs(p.y)) / RP
            wisp = 0.5 + 0.5 * sin(9 * p.x + 4 * sin(7 * p.y) + 2.0 * k)
            if k == 0:
                return mix(mix(M_D, M_M, ss(1.0, 0.35, d) * (0.55 + 0.45 * wisp)), M_L, 0.18 * ss(0.5, 0.0, d) * wisp)
            return mix(mix(M_D, M_M, 0.45 + 0.55 * ss(0.75, 0.2, d)), M_L, (0.10 + 0.30 * wisp) * ss(0.6, 0.05, d))
        skin(b, rows, 'mist%d' % k, colf, MISTM, closed=False, flat=False)

def build(b):
    vert = b.vert
    def clamped(co, color, bone_, t):                          # nothing leaves the footprint or goes below the ground
        return vert(V((max(-LIM, min(LIM, co.x)), max(-LIM, min(LIM, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = clamped
    build_ground(b)
    build_walls(b)
    build_pillars(b)
    build_fences(b)
    gate_bars(b, 6, 0.10, 0.82, 0.04, 'gate6')
    gate_bars(b, 4, ZT - 0.02, 0.46, 0.10, 'gate4')
    build_banners(b)
    build_reliefs(b)
    build_coping(b)
    build_pit(b)
    build_stairs(b)
    build_graves(b)
    build_crypt(b)
    build_statues(b)
    build_arches(b)
    build_lanterns(b)
    build_altar(b)
    build_trees(b)
    build_mist(b)

# ------------------------------------------------------------------ clips
WALLN, FENCEN = ['wall%d' % i for i in range(8)], ['fence%d' % i for i in range(8)]
PILN = [p[0] for p in PILLARS]
COPEN, KERBN = ['cope%d' % q for q in range(4)], ['kerb%d' % q for q in range(4)]
GSN = ['gs%d' % k for k in range(len(GRAVES))]
TREEN = ['tree%d' % k for k in range(len(TREES))]
LIMBN = [t + c for t in TREEN for c in 'abc']
STATN = [n for n, _ in STATUES]
MISC = ['stairs', 'steps', 'arch0', 'arch4', 'gate6', 'gate4', 'lan0', 'lan1', 'lamp0', 'lamp1', 'crypt', 'cglow', 'grave', 'gglow', 'altar', 'runes']
MOVED = ['mist0', 'mist1', 'lamp0', 'lamp1'] + LIMBN
SCALED = ['ground', 'mist0', 'mist1'] + WALLN + FENCEN + PILN + COPEN + KERBN + GSN + TREEN + LIMBN + STATN + MISC
OFF = (0.01, 0.01, 0.01)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['mist0'] = (Rz(0.07 * sin(w)), (0.012 * sin(w + 1.0), 0.012 * cos(w + 1.0), 0.010 * sin(w)))
    sc['mist0'] = (1 + 0.02 * sin(w + 0.5), 1 + 0.25 * sin(w), 1 + 0.02 * sin(w + 0.5))
    fk['mist1'] = (Rz(-0.16 * sin(w + 0.7)), (0.035 * cos(w), 0.035 * sin(w), 0.022 * sin(w - 1.2)))     # drifts in a small circle, rises and sinks
    sc['mist1'] = (1 + 0.07 * sin(w - 1.2), 1 + 0.5 * sin(w - 1.2), 1 + 0.07 * sin(w - 1.2))
    for k, n in enumerate(LIMBN):
        fk[n] = (Rx(1.6 * D * sin(w + 1.3 * k)) @ Ry(1.2 * D * sin(w + 0.9 * k + 1.0)), (0, 0, 0))
    for k in range(2):
        fk['lamp%d' % k] = (Ry(4 * D * sin(w + 2.0 * k)), (0, 0, 0))
        sc['lamp%d' % k] = uni(1 + 0.05 * sin(2 * w + k))
    sc['gglow'] = (1.0, 1 + 0.4 * sin(w + 2.0), 1.0)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02, over=1.05):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def up(f, t0, dur, over=1.04):
    """A part that rises out of what it stands on: full width, growing height; hidden before t0."""
    return OFF if f < t0 else (1.0, grow(f, t0, dur, 0.02, over), 1.0)

def pop(f, t0, dur, over=1.1):
    return OFF if f < t0 else uni(grow(f, t0, dur, 0.05, over))

def construct(f):
    fk, sc = rest()
    sc['ground'] = (1.0, curve([(0, 0.05, 's'), (22, 1.0, 's')], f), 1.0)          # the terrace swells, the pit stays sunk
    for k, n in enumerate(WALLN):                                                 # the wall rises side by side
        sc[n] = up(f, 3 + 2.4 * ((k * 3) % 8), 11)
    for k, n in enumerate(PILN):
        sc[n] = up(f, 12 + 1.3 * ((k * 5) % len(PILN)), 11)
    for k, n in enumerate(KERBN):
        sc[n] = up(f, 20 + 2 * k, 9)
    for k, n in enumerate(COPEN):
        sc[n] = up(f, 23 + 2 * k, 9)
    sc['stairs'] = up(f, 27, 9)
    sc['steps'] = up(f, 24, 9)
    for k, n in enumerate(FENCEN):                                                # railings grow out of the wall tops
        sc[n] = up(f, 33 + 1.2 * ((k * 3) % 8), 9)
    sc['crypt'] = up(f, 35, 11)
    sc['grave'] = up(f, 38, 7)
    sc['altar'] = pop(f, 40, 8)
    sc['gate6'] = up(f, 38, 9)
    sc['gate4'] = up(f, 40, 9)
    sc['arch0'], sc['arch4'] = pop(f, 42, 9, 1.04), pop(f, 44, 9, 1.04)
    for k, n in enumerate(GSN):                                                   # gravestones push out of the earth
        sc[n] = up(f, 38 + 0.9 * ((k * 7) % len(GSN)), 8, 1.08)
    for k, n in enumerate(STATN):
        sc[n] = pop(f, 47 + 1.5 * k, 7)
    for k, n in enumerate(TREEN):                                                 # the trees grow, limbs after the trunks
        sc[n] = pop(f, 42 + 3 * k, 14, 1.03)
        for j, c in enumerate('abc'):
            sc[n + c] = pop(f, 48 + 3 * k + 2 * j, 12, 1.05)
    for k in range(2):
        sc['lan%d' % k] = up(f, 52 + 2 * k, 9)
    for k, t0 in ((0, 55), (1, 60)):                                              # the mist wells up from the floor
        s = curve([(t0, 0.05, 's'), (t0 + 10, 1.0, 'o')], f)
        sc['mist%d' % k] = OFF if f < t0 else (s, curve([(t0, 0.1, 's'), (t0 + 8, 1.25, 'o'), (t0 + 11, 1.0, 's')], f), s)
    sc['runes'] = pop(f, 62, 6, 1.0)
    sc['gglow'] = pop(f, 63, 6)                                                    # lights last
    sc['cglow'] = pop(f, 65, 6, 1.0)
    for k in range(2):
        sc['lamp%d' % k] = pop(f, 65 + 2 * k, 5, 1.2)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up_, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up_, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up_, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    sd = jobs['paint_side']
    jobs['paint_left'] = {'ref': [sd['ref'][0].replace('ref_side', 'ref_left'), sd['ref'][1]],
                          'prompt': sd['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

# The projected paint can leave the stone paler than the artwork: darken the stone's texels after the bake (1.0 = off).
STONE_DARKEN = 1.0
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    if STONE_DARKEN >= 1.0:
        return
    from PIL import Image, ImageDraw
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index == STONE:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    # a gamma keeps the light edges and the hue, and lowers the mid tones
    dark = im.point(lambda v: int(255 * (v / 255) ** (1 / STONE_DARKEN)))
    Image.composite(dark, im, mask).save(path)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone is dark: blackish blue-grey blocks with only slightly lighter worn edges; it must stay as dark as rendered, never pale or light grey. '
        'The red mist in the pit, the red lanterns, the red crypt door, the red grave and the red runes glow exactly as rendered, and the thin iron '
        'railings stay as rendered: paint nothing over them. Keep every wall block, pillar, gravestone, tree, statue and railing exactly where the render '
        'shows it and add no parts.')
UNIT = dict(
    slug='graveyard_pit',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/graveyard_pit_idle.png',
    describe='a gothic vampire graveyard built round an open pit: a low eight-sided enclosure of crumbling blackish grey stone block walls with rusty iron spear railings between square stone pillars topped with dark spikes, dark red tattered banners on the pillars, a raised terrace of brown earth with weathered grey gravestones and three bare dead trees, stone gargoyles and bone-coloured winged skulls on the gate pillars, iron gate arches, a gabled stone crypt with a red glowing door, two red lanterns on iron posts, worn stone stairs down to a flagstone court, and in the middle a square pit lined with stone slabs and filled with glowing red mist',
    paint_style='hand-painted dark gothic fantasy look: blackish blue-grey stone blocks with clear mortar joints, chipped corners, cracks and a little moss, slightly lighter worn top edges; dark brown trodden earth with sparse dry grass tufts and small bones; pale grey-green gravestones with carved inscriptions and cracks; bone-coloured skulls with dark eye sockets; dark grey gargoyles; gnarled grey-brown dead bark; deep red cloth. Dark, moody colours with strong contrast and deep shadow in the gaps. Matte stone, no shine.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
