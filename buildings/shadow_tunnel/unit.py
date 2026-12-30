"""Shadow Tunnel (nocturne_coven, footprint 3 x 3 cells = 3 x 3 m, about 2.0 m tall): a free-standing gate wall of
near-black stone. A great round arch stands on two square piers: an outer ring of voussoirs bristling with long iron
spikes, a recessed band of pale skulls and bones with a large fanged skull on a keystone plate, and an inner ring of
voussoirs with red runes and a rune shield under the keystone; the jambs carry runes too. Left and right short wing
walls with tattered red cloth and iron chains end in square corner towers crowned with iron spikes. Four winged
stone gargoyles crouch on pedestals in front of the jambs, two on each face, because the gate is seen from both
sides and the rear is a full second front. The opening holds a turning vortex of red and black, and red light lies
on the flagstones before it. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/shadow_tunnel stills clip=Idle clip=Construct

Orientation: everything is modelled in wall coordinates (x through the gate, y along the wall) and turned by YAW
about Z, so the game camera (azimuth -60) sees the gate face obliquely with the opening open, as drawn. The slab and
its paving stay square to the footprint. The model has a half-turn symmetry, not a mirror symmetry, so the side view
is not mirrored and a left view is added.
Idle: the vortex lens turns by one of its three arms per loop and the two wisps in front of it by half a turn, so
the loop is seamless; the light on the ground breathes, gargoyles breathe and flex their wings, cloth and chains sway.
Construct: slab and paving; towers, wing walls, piers and jambs rise; the arch stones are set from both sides and
meet at the keystone; skulls, spikes, gargoyles, cloth and chains; then the runes light and the vortex opens from
its middle."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.20, 0.20, 0.225); ST_D = L(0.085, 0.085, 0.10); ST_L = L(0.33, 0.33, 0.36)        # near-black charcoal stone
PAVE = L(0.17, 0.17, 0.19); PAVE_D = L(0.075, 0.075, 0.085)
GARG = L(0.36, 0.36, 0.385); GARG_D = L(0.15, 0.15, 0.165); MEMB = L(0.26, 0.24, 0.25); MEMB_D = L(0.12, 0.11, 0.12)
BONE = L(0.80, 0.75, 0.56); BONE_D = L(0.44, 0.38, 0.25); SOCK = L(0.05, 0.035, 0.035)
CLOTH = L(0.45, 0.07, 0.08); CLOTH_D = L(0.20, 0.03, 0.04)
IRON = L(0.30, 0.28, 0.28); IRON_D = L(0.11, 0.10, 0.10); IRON_L = L(0.46, 0.44, 0.44)
BACK = L(0.035, 0.03, 0.035)
V_K = L(0.012, 0.004, 0.006); V_DD = L(0.16, 0.008, 0.015); V_D = L(0.38, 0.015, 0.02); V_M = L(0.75, 0.04, 0.03); V_H = L(1.0, 0.28, 0.16)
RUNE_C = L(1.0, 0.13, 0.08); RUNE_E = L(0.85, 0.05, 0.04)
STONE, BONEM, IRONM, BASEM, BACKM, VORT, GLOWM = range(7)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.6, coat=0.05),
    dict(name='Iron', rough=0.5, coat=0.0, metallic=0.55),
    dict(name='Base', rough=0.95, coat=0.0, paint=False),                 # the foundation slab, bare at the start of Construct
    dict(name='Back', rough=0.95, coat=0.0, paint=False),                 # dark plates behind the runes
    dict(name='Vortex', emit=0.55, rough=0.5, coat=0.0, paint=False),     # the vortex, its veil and the light on the ground
    dict(name='Glow', emit=0.55, rough=0.4, coat=0.0, paint=False),       # runes and eyes
]
D = pi / 180
YAW = -27 * D
X, Y = V((1, 0, 0)), V((0, 1, 0))
RYAW = Matrix.Rotation(YAW, 3, 'Z')

HD = 0.33                               # half depth of the arch barrel
ZS = 1.00                               # springing height: pier tops, centre of the arch
R0, R1, R2, R3 = 0.44, 0.57, 0.71, 0.84  # opening | rune ring | skull band | outer ring
XB = 0.27                               # the skull band's recessed face
XI = 0.31                               # face of the rune ring and the jambs
NSEG = 13
PIER_Y1 = 0.86
WALL_Y1, WALL_X, WALL_Z = 1.04, 0.17, 0.78
TOW_Y, TOW_HY, TOW_HX, TOW_Z = 1.22, 0.19, 0.24, 0.98
PED_X, PED_Y, PED_H, PED_Z = 0.56, 0.72, 0.11, 0.44
ZC, RV = 0.74, 0.70                     # the vortex: centre height and radius
GS = 0.62
QUADS = [(1, 1), (1, -1), (-1, 1), (-1, -1)]      # (face sx, side sy)

def uni(s): return (s, s, s)
def W(p): return RYAW @ V(p)
def AP(x, r, a): return V((x, r * cos(a), ZS + r * sin(a)))
def seg_a(k): return k * pi / NSEG, (k + 1) * pi / NSEG
def seg_mid(k): return (k + 0.5) * pi / NSEG
def radial(a): return V((0, cos(a), sin(a)))

def rnd(i, j=0):
    return (sin(i * 12.9898 + j * 78.233 + 1.7) * 43758.5453) % 1.0

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

def iron(t, th, co):
    return mix(IRON_D, IRON, 0.35 + 0.65 * ss(-0.6, 0.8, sin(th)))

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

def spike(b, base, tip, r, bone_, c0, c1, mat=0, n=4):
    b.tube([V(base), V(tip)], [r, r * 0.06], bone_, lambda t, th, co: mix(c0, c1, t), n=n, mat=mat, capk=0.3)
    flat(b)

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

def arch_w(zf, split=0.55):
    """Half width (0..1) of a pointed arch at height fraction zf."""
    return 1.0 if zf <= split else max(0.04, 1 - ((zf - split) / (1 - split)) ** 1.7)

def arch_frame(b, c, u, t, w, h, bone_, wd=0.03, pr=0.04, col=None):
    """A chamfered stone surround along the outline of a pointed arch."""
    zs = [0.0, 0.55, 0.70, 0.82, 0.92, 1.0]
    left = [(-arch_w(z), z) for z in zs[:-1]]
    shape = left + [(0.0, 1.03)] + [(-x, z) for x, z in reversed(left)]
    b.tube([c + t * x * (w + wd * 0.6) + Z * z * (h + wd * 0.5) for x, z in shape], [(wd, pr)] * len(shape), bone_,
           col or (lambda t_, th, co: stone(co, 0.55 * ss(-0.2, 0.8, sin(th)))), n=4, up=u, e=4.0, capk=0.2)
    flat(b)

def cbox(b, x0, x1, y0, y1, z0, z1, bone_, col, c=0.012, mat=STONE):
    """A block with chamfered top and bottom edges."""
    def ring(z, i):
        return [V((x0 + i, y0 + i, z)), V((x1 - i, y0 + i, z)), V((x1 - i, y1 - i, z)), V((x0 + i, y1 - i, z))]
    loft(b, [ring(z0, c), ring(z0 + c, 0), ring(z1 - c, 0), ring(z1, c)] if c else [ring(z0, 0), ring(z1, 0)], bone_, col, mat)

def courses(b, x0, x1, y0, y1, z0, z1, n, bone_, lift=0.0, seed=0):
    """Masonry: n courses of chamfered blocks with open joints over a dark core."""
    g = 0.004
    loft(b, [[V((x0 + 0.012, y0 + 0.012, z)), V((x1 - 0.012, y0 + 0.012, z)), V((x1 - 0.012, y1 - 0.012, z)), V((x0 + 0.012, y1 - 0.012, z))]
             for z in (z0, z1 - 0.004)], bone_, mix(ST_D, BACK, 0.6))
    h = (z1 - z0) / n
    along_y = (y1 - y0) >= (x1 - x0)
    ln = (y1 - y0) if along_y else (x1 - x0)
    for i in range(n):
        if ln < 0.3:
            cuts = [0, 1] if (i + seed) % 2 == 0 else [0, 0.5, 1]
        elif ln < 0.6:
            cuts = [0, 0.55, 1] if (i + seed) % 2 == 0 else [0, 0.3, 1]
        else:
            cuts = [0, 0.36, 0.70, 1] if (i + seed) % 2 == 0 else [0, 0.18, 0.52, 0.84, 1]
        for j in range(len(cuts) - 1):
            tone = lift + 0.22 * (rnd(i + 7 * seed, j) - 0.5)
            u0, u1 = cuts[j] * ln + (g if j else 0), cuts[j + 1] * ln - (g if j + 2 < len(cuts) else 0)
            col = lambda k, j_, co, tone=tone: stone(co, tone + 0.10 * (k >= 2))
            if along_y:
                cbox(b, x0, x1, y0 + u0, y0 + u1, z0 + i * h, z0 + (i + 1) * h, bone_, col)
            else:
                cbox(b, x0 + u0, x0 + u1, y0, y1, z0 + i * h, z0 + (i + 1) * h, bone_, col)

def sector(b, r0, r1, x0, x1, a0, a1, bone_, col, c=0.01, mat=STONE):
    """A voussoir: the radial slot r0..r1 between the arch angles a0 and a1, x0..x1 deep, chamfered at its joints."""
    da = (c / ((r0 + r1) / 2)) if c else 0.0
    def ring(a, i):
        return [AP(x0 + i, r0 + i, a), AP(x0 + i, r1 - i, a), AP(x1 - i, r1 - i, a), AP(x1 - i, r0 + i, a)]
    rings = [ring(a0, c), ring(a0 + da, 0), ring((a0 + a1) / 2, 0), ring(a1 - da, 0), ring(a1, c)] if c else [ring(a0, 0), ring((a0 + a1) / 2, 0), ring(a1, 0)]
    loft(b, rings, bone_, col, mat)

def chain(b, pts, bone_, step=0.07):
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
        b.tube([p - d * step * 0.66, p + d * step * 0.66], [(0.030, 0.012)] * 2, bone_,
               lambda t, th, co, tone=tone: mix(IRON_D, IRON, tone * (0.6 + 0.4 * abs(cos(th)))), n=5, up=up, e=2.6, capk=0.8, mat=IRONM)

def skull(b, c, u, t, w, s, bone_, fangs=False):
    """A bone skull lying on a surface at c with outward normal u, right t and crown direction w: cranium, cheeks,
    jaw, dark sockets and nose; with fangs the jaw hangs open and two long teeth show."""
    bcol = lambda t_, th, co: mix(BONE_D, BONE, 0.30 + 0.70 * ss(-0.5, 0.8, sin(th)) * ss(-0.10 * s, 0.07 * s, (co - c).dot(w)))
    b.blob(c + w * 0.030 * s + u * 0.012 * s, w * 0.078 * s, 0.074 * s, 0.062 * s, bone_, bcol, up=u, n=8, k=5, mat=BONEM)
    b.blob(c - w * 0.050 * s + u * 0.020 * s, w * 0.036 * s, 0.050 * s, 0.042 * s, bone_, bcol, up=u, n=6, k=4, mat=BONEM, e=3.0)   # cheeks, upper jaw
    jz = 0.118
    if fangs:
      b.blob(c - w * jz * s + u * 0.016 * s, w * 0.026 * s, 0.040 * s, 0.036 * s, bone_, lambda t_, th, co: mix(BONE_D, BONE, 0.25 + 0.5 * ss(-0.5, 0.8, sin(th))),
           up=u, n=6, k=3, mat=BONEM, e=3.0)                                                                                          # lower jaw
    for sg in (1, -1):
        e = c + t * sg * 0.031 * s + w * 0.012 * s + u * 0.058 * s
        b.blob(e, t * 0.024 * s, 0.024 * s, 0.012 * s, bone_, SOCK, up=u, n=6, k=3, mat=BONEM)
        if fangs:
            p = c + t * sg * 0.024 * s - w * 0.066 * s + u * 0.050 * s
            spike(b, p, p - w * 0.052 * s, 0.010 * s, bone_, BONE, BONE, BONEM)
    b.blob(c - w * 0.030 * s + u * 0.062 * s, w * 0.016 * s, 0.011 * s, 0.008 * s, bone_, SOCK, up=u, n=4, k=3, mat=BONEM)
    if fangs:                                                                                                                         # the dark open mouth
        b.blob(c - w * 0.090 * s + u * 0.040 * s, t * 0.028 * s, 0.028 * s, 0.014 * s, bone_, SOCK, up=u, n=6, k=3, mat=BONEM)

def longbone(b, p, q, r, bone_):
    """A bone with a knob at each end."""
    p, q = V(p), V(q)
    ts = [0.0, 0.18, 0.30, 0.70, 0.82, 1.0]
    b.tube([p.lerp(q, t) for t in ts], [r * 1.5, r * 1.7, r, r, r * 1.7, r * 1.5], bone_,
           lambda t, th, co: mix(BONE_D, BONE, 0.35 + 0.65 * ss(-0.5, 0.8, sin(th))), n=4, mat=BONEM, capk=0.6)

GLYPHS = [
    [((0, -1), (0, 1)), ((0, 1), (0.7, 0.3)), ((0.7, 0.3), (0, -0.2))],
    [((-0.6, -1), (0.6, 1)), ((0.6, 1), (0.6, -0.1)), ((-0.6, 0.2), (0.3, 0.2))],
    [((-0.6, 1), (0, 0)), ((0.6, 1), (0, 0)), ((0, 0), (0, -1))],
    [((-0.5, -1), (-0.5, 1)), ((-0.5, 1), (0.6, 0)), ((0.6, 0), (-0.5, -0.3))],
    [((0, 1), (-0.6, 0)), ((-0.6, 0), (0.6, 0)), ((0.6, 0), (0, -1))],
    [((-0.6, -1), (0, 1)), ((0, 1), (0.6, -1)), ((-0.3, 0), (0.6, 0.4))],
    [((0.5, 1), (-0.5, 0.2)), ((-0.5, 0.2), (0.5, -0.3)), ((0.5, -0.3), (-0.5, -1))],
]

def rune(b, c, n, rt, up, hw, hh, glyph, stone_bone, rune_bone):
    """A rune: a dark unpainted plate 13 mm proud of the stone at c (on the stone's bone) and glowing strokes on it
    (on the rune's bone, which lies along n with its head inside the plate: flattened, the strokes are hidden)."""
    ring = [c - rt * hw - up * hh, c + rt * hw - up * hh, c + rt * hw + up * hh, c - rt * hw + up * hh]
    loft(b, [[p - n * 0.004 for p in ring], [p + n * 0.013 for p in ring]], stone_bone, BACK, BACKM, caps=(False, True))
    g = lambda x, y: c + n * 0.013 + rt * x * hw * 0.72 + up * y * hh * 0.74
    for p, q in GLYPHS[glyph % len(GLYPHS)]:
        stroke(b, g(*p), g(*q), 0.019, n, rune_bone, lambda k_, j, co: mix(RUNE_E, RUNE_C, k_), h=0.007)

def hexplate(b, c, n, rt, up, hw, hh, d0, d1, bone_, col, mat=STONE):
    """A pointed shield plate standing d0..d1 along n off c."""
    ring = [c + rt * x * hw + up * y * hh for x, y in ((-1, 0.55), (0, 1.0), (1, 0.55), (0.85, -0.5), (0, -1.0), (-0.85, -0.5))]
    loft(b, [[p + n * d0 for p in ring], [p + n * (d1 - 0.012) for p in ring], [c + (p - c) * 0.88 + n * d1 for p in ring]], bone_, col, mat, caps=(False, True))

# ------------------------------------------------------------------ bones
def wb(name, head, tail=None, parent='root'):
    head = V(head)
    tail = head + Z * 0.2 if tail is None else V(tail)
    bone(name, W(head), W(tail), parent)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.2), 'root')
bone('pave', (0, 0, 0.02), (0, 0, 0.22), 'root')
for sy, s in ((1, 'L'), (-1, 'R')):
    wb('tow' + s, (0, sy * TOW_Y, 0.02))
    wb('crown' + s, (0, sy * TOW_Y, TOW_Z - 0.16))
    wb('wall' + s, (0, sy * 0.95, 0.02))
    wb('pier' + s, (0, sy * 0.72, 0.02))
    wb('jamb' + s, (0, sy * 0.505, 0.02))
for k in range(NSEG):
    a = seg_mid(k)
    wb('v%d' % k, AP(0, 0.64, a))
    wb('sk%d' % k, AP(0, 0.64, a), AP(0, 0.84, a))
    wb('spk%d' % k, AP(0, R3 - 0.06, a), AP(0, R3 + 0.14, a))
for sx, f in ((1, 'F'), (-1, 'B')):
    for i in range(2):
        wb('rj%s%d' % (f, i), (sx * (XI + 0.009), 0, 0.3 + 0.4 * i), (sx * (XI + 0.109), 0, 0.3 + 0.4 * i))
    for i in range(3):
        wb('ra%s%d' % (f, i), (sx * (XI + 0.009), 0, ZS + 0.1 * i), (sx * (XI + 0.109), 0, ZS + 0.1 * i))
    wb('rs%s' % f, (sx * (XI + 0.039), 0, ZS + 0.48), (sx * (XI + 0.139), 0, ZS + 0.48))
    wb('spill' + f, (sx * 0.20, 0, 0.075), (sx * 0.20, 0, 0.275))
for q, (sx, sy) in enumerate(QUADS):
    c = V((sx * PED_X, sy * PED_Y, PED_Z))
    fw, sd = X * sx, Y * sx
    wb('ped%d' % q, (sx * PED_X, sy * PED_Y, 0.02))
    wb('garg%d' % q, c, c + Z * 0.2)
    bone('head%d' % q, W(c + (fw * 0.10 + Z * 0.42) * GS), W(c + (fw * 0.25 + Z * 0.44) * GS), 'garg%d' % q)
    for sgn, nm in ((1, 'L'), (-1, 'R')):
        s0 = c + (-fw * 0.03 + sd * sgn * 0.07 + Z * 0.37) * GS
        bone('wing%d%s' % (q, nm), W(s0), W(s0 + (sd * sgn * 0.20 + (Z - fw * 0.30).normalized() * 0.30) * GS), 'garg%d' % q)
    wb('cloth%d' % q, (sx * 0.10, sy * 0.95, 0.72), (sx * 0.10, sy * 0.95, 0.52))
    wb('chain%d' % q, (sx * 0.14, sy * 1.15, 0.70), (sx * 0.14, sy * 1.15, 0.50))
wb('veil', (0, 0, ZC))
wb('vortex', (0, 0, ZC), (0.2, 0, ZC))
wb('wisp', (0, 0, ZC), (0.2, 0, ZC))

# ------------------------------------------------------------------ model
def build_base(b):
    loft(b, [[V((sx * 1.5, sy * 1.5, z)) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for z in (0.0, 0.05)], 'base', PAVE_D, BASEM)
    n = 6
    for i in range(n):                                             # flagstones in staggered rows, up to the footprint's edges
        cuts = [0, 1, 2, 3, 4, 5, 6] if i % 2 == 0 else [0, 0.5, 1.5, 2.5, 3.5, 4.5, 5.5, 6]
        for j in range(len(cuts) - 1):
            tone = 0.35 + 0.5 * rnd(i, j)
            y0, y1 = -1.5 + 0.5 * cuts[j], -1.5 + 0.5 * cuts[j + 1]
            g0, g1 = (0.004 if j else 0), (0.004 if j + 2 < len(cuts) else 0)
            cbox(b, -1.5 + 0.5 * i + (0.004 if i else 0), -1.0 + 0.5 * i - (0.004 if i < n - 1 else 0), y0 + g0, y1 - g1, 0.05, 0.085, 'pave',
                 lambda k, j_, co, tone=tone: mix(PAVE_D, PAVE, tone if k >= 1 else 0.1), c=0)

def build_tower(b, sy, s):
    tw, cr_ = 'tow' + s, 'crown' + s
    y0, y1 = sy * TOW_Y - TOW_HY, sy * TOW_Y + TOW_HY
    cbox(b, -TOW_HX - 0.03, TOW_HX + 0.03, y0 - 0.025, y1 + 0.025, 0.05, 0.16, tw, lambda k, j, co: stone(co, 0.05 * k), c=0.02)
    courses(b, -TOW_HX, TOW_HX, y0, y1, 0.15, 0.86, 4, tw, seed=1 if sy > 0 else 0)
    ring = lambda e, z: [V((sx_ * (TOW_HX + e), sy * TOW_Y + sy_ * (TOW_HY + e), z)) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    loft(b, [ring(-0.01, 0.84), ring(0.0, 0.86), ring(0.04, 0.90), ring(0.04, TOW_Z - 0.012), ring(0.028, TOW_Z)], cr_, lambda k, j, co: stone(co, 0.08 * k))
    loft(b, [ring(-0.03, TOW_Z - 0.03), ring(-0.03, TOW_Z + 0.03), ring(-0.05, TOW_Z + 0.045)], cr_, lambda k, j, co: stone(co, 0.2), caps=(False, True))
    for ix in (-1, 0, 1):                                           # the crown of iron spikes: tall at the corners
        for iy in (-1, 0, 1):
            if ix == 0 and iy == 0:
                continue
            corner = ix != 0 and iy != 0
            p = V((ix * (TOW_HX - 0.005), sy * TOW_Y + iy * (TOW_HY - 0.005), TOW_Z - 0.01))
            spike(b, p, p + Z * (0.20 if corner else 0.12) + V((ix, iy, 0)) * 0.012, 0.040 if corner else 0.028, cr_, IRON_D, IRON_L, IRONM)
    for u, c in ((X, V((TOW_HX, sy * TOW_Y, 0.20))), (-X, V((-TOW_HX, sy * TOW_Y, 0.20))), (Y * sy, V((0, y1 if sy > 0 else y0, 0.20)))):
        t = Z.cross(u)
        arch_frame(b, c + u * 0.002, u, t, 0.085, 0.50, tw, wd=0.026, pr=0.032)
        loft(b, [[c + u * 0.004 + t * x * 0.085 * arch_w(z) + Z * z * 0.50 for x, z in ((-1, 0), (1, 0), (1, 0.55), (0, 1.0), (-1, 0.55))]], tw, ST_D, caps=(False, True))

def build_wall(b, sy, s):
    nm = 'wall' + s
    y0, y1 = sorted((sy * (PIER_Y1 - 0.02), sy * WALL_Y1))
    courses(b, -WALL_X, WALL_X, y0, y1, 0.05, WALL_Z, 5, nm, seed=2)
    cbox(b, -WALL_X - 0.025, WALL_X + 0.025, y0, y1, WALL_Z - 0.005, WALL_Z + 0.05, nm, lambda k, j, co: stone(co, 0.15), c=0.014)
    for ix in (-1, 1):
        for fy in (0.32, 0.72):
            p = V((ix * 0.10, y0 + (y1 - y0) * fy, WALL_Z + 0.04))
            spike(b, p, p + Z * 0.11, 0.026, nm, IRON_D, IRON_L, IRONM)

def build_pier(b, sy, s):
    nm, jb = 'pier' + s, 'jamb' + s
    y0, y1 = sorted((sy * R1, sy * PIER_Y1))
    cbox(b, -HD - 0.05, HD + 0.05, y0 - (0.02 if sy < 0 else 0), y1 + (0.02 if sy > 0 else 0), 0.05, 0.17, nm, lambda k, j, co: stone(co, 0.05 * k), c=0.02)
    courses(b, -HD - 0.02, HD + 0.02, y0, y1, 0.16, 0.84, 4, nm, seed=0 if sy > 0 else 1)
    ring = lambda e, z: [V((sx_ * (HD + 0.02 + e), (y0 + y1) / 2 + sy_ * ((y1 - y0) / 2 + e * 0.6), z)) for sx_, sy_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    loft(b, [ring(-0.01, 0.82), ring(0.0, 0.84), ring(0.035, 0.875), ring(0.035, ZS - 0.012), ring(0.023, ZS)], nm, lambda k, j, co: stone(co, 0.08 * k))
    j0, j1 = sorted((sy * R0, sy * R1))
    courses(b, -XI, XI, j0, j1, 0.05, ZS, 5, jb, lift=0.04, seed=3)
    for sx, f in ((1, 'F'), (-1, 'B')):                              # four runes up each jamb face
        for i in range(4):
            c = V((sx * XI, sy * (R0 + R1) / 2, 0.05 + 0.19 * (i + 1.5)))
            rune(b, c, X * sx, Y * sx, Z, 0.044, 0.064, i + (2 if sy > 0 else 5) + (0 if sx > 0 else 3), jb, 'rj%s%d' % (f, i // 2))

def build_arch(b):
    for k in range(NSEG):
        a0, a1 = seg_a(k)
        am, nm = seg_mid(k), 'v%d' % k
        tone = 0.2 * (rnd(k, 3) - 0.5)
        core = mix(ST_D, BACK, 0.6)
        sector(b, R2 + 0.012, R3 - 0.012, -HD + 0.012, HD - 0.012, a0, a1, nm, core, c=0)
        for i, (x0, x1) in enumerate(((-HD, -0.003), (0.003, HD))):                 # the outer ring: two blocks deep
            sector(b, R2, R3, x0, x1, a0 + 0.004, a1 - 0.004, nm, lambda k_, j, co, tone=tone + 0.12 * (rnd(k, i) - 0.5): stone(co, tone + (0.12 if j in (1, 2) else 0.0)), c=0.012)
        sector(b, R1 - 0.01, R2 + 0.01, -XB, XB, a0, a1, nm, lambda k_, j, co: mix(ST_D, BACK, 0.35), c=0)   # the recessed band
        sector(b, R0, R1, -XI, XI, a0 + 0.004, a1 - 0.004, nm, lambda k_, j, co, tone=-tone: stone(co, tone + 0.04), c=0.010)
        long_ = (k % 2 == 0) and k not in (0, NSEG - 1)
        for x in (-0.18, 0.18):                                      # iron spikes on the extrados, two rows
            spike(b, AP(x, R3 - 0.05, am), AP(x * 1.06, R3 + (0.25 if long_ else 0.12), am), 0.042 if long_ else 0.032, 'spk%d' % k, IRON_D, IRON_L, IRONM)
        for sx, f in ((1, 'F'), (-1, 'B')):
            u, w = X * sx, radial(am)
            t = w.cross(u)
            mid = NSEG // 2
            if k == mid:                                             # keystone plate, the fanged skull, and the rune shield below
                c = AP(sx * XB, (R1 + R2) / 2 + 0.035, am)
                hexplate(b, c, u, t, w, 0.135, 0.185, 0.0, HD - XB + 0.035, nm, lambda k_, j, co: stone(co, 0.05 + 0.1 * k_))
                skull(b, c + u * (HD - XB + 0.035) - w * 0.005, u, t, w, 1.55, 'sk%d' % k, fangs=True)
                c = AP(sx * XI, (R0 + R1) / 2 - 0.02, am)
                hexplate(b, c, u, t, w, 0.085, 0.10, 0.0, 0.03, nm, lambda k_, j, co: stone(co, 0.1 * k_))
                rune(b, c + u * 0.03, u, t, w, 0.045, 0.058, 2, nm, 'rs' + f)
                continue
            rune(b, AP(sx * XI, (R0 + R1) / 2, am), u, t, w, 0.045, 0.050, k + (0 if sx > 0 else 4), nm, 'ra%s%d' % (f, min(k, NSEG - 1 - k) // 2))
            c = AP(sx * XB, (R1 + R2) / 2, am)
            if abs(k - mid) == 1:                                    # ribs beside the keystone
                for da in (-0.30, 0.0, 0.30):
                    a = am + da * (a1 - a0) + 0.2 * (a1 - a0) * (1 if k > mid else -1)
                    longbone(b, AP(sx * (XB + 0.018), R1 + 0.012, a), AP(sx * (XB + 0.018), R2 - 0.012, a), 0.013, 'sk%d' % k)
            else:
                skull(b, c - w * 0.012, u, t, w, 0.80, 'sk%d' % k)
                ab = a1 if k < mid else a0                           # a bone across the band between this skull and the next
                if k not in (mid - 2, mid + 2):
                    longbone(b, AP(sx * (XB + 0.02), R1 + 0.012, ab - 0.02), AP(sx * (XB + 0.02), R2 - 0.012, ab + 0.02), 0.012, 'sk%d' % k)

def build_pedestal(b, q, sx, sy):
    nm = 'ped%d' % q
    cx, cy, h = sx * PED_X, sy * PED_Y, PED_H
    cbox(b, cx - h - 0.025, cx + h + 0.025, cy - h - 0.025, cy + h + 0.025, 0.05, 0.14, nm, lambda k, j, co: stone(co, 0.05 * k), c=0.018)
    courses(b, cx - h, cx + h, cy - h, cy + h, 0.13, PED_Z - 0.07, 2, nm, lift=0.05, seed=q)
    cbox(b, cx - h - 0.022, cx + h + 0.022, cy - h - 0.022, cy + h + 0.022, PED_Z - 0.075, PED_Z, nm, lambda k, j, co: stone(co, 0.15), c=0.016)
    u, t = X * sx, Y * sx
    c = V((cx + sx * h, cy, 0.17))
    arch_frame(b, c + u * 0.002, u, t, 0.055, 0.22, nm, wd=0.02, pr=0.024)

def build_wing(b, q, sgn, c, f, t):
    nm = 'wing%d%s' % (q, 'L' if sgn > 0 else 'R')
    k_ = GS * 1.25
    s_, u_ = t * sgn, (Z - f * 0.30).normalized()
    nn = s_.cross(u_).normalized()
    S = c + (-f * 0.03 + s_ * 0.07 + Z * 0.37) * GS
    Wt = S + (s_ * 0.20 + u_ * 0.30) * k_
    dirv = lambda ph: s_ * cos(ph * D) + u_ * sin(ph * D)
    fingers = [(15, 0.30 * k_), (-30, 0.37 * k_), (-75, 0.37 * k_), (-118, 0.34 * k_)]
    cols, fr = 10, [0.06, 0.40, 0.72, 1.0]
    def edge_pt(j, k):
        x = j / (cols - 1) * 3
        a0, a1 = fingers[min(int(x), 2)], fingers[min(int(x), 2) + 1]
        w = x - min(int(x), 2)
        return Wt + dirv(a0[0] + (a1[0] - a0[0]) * w) * (a0[1] + (a1[1] - a0[1]) * w) * (1 - 0.24 * sin(pi * w)) * k
    rings = []
    for k in fr:
        front = [edge_pt(j, k) + nn * 0.014 for j in range(cols)]
        back = [edge_pt(j, k) - nn * 0.014 for j in range(cols - 1, -1, -1)]
        rings.append(front + back)
    def mcol(k, j, co):
        jj = j if j < cols else 2 * cols - 1 - j
        return mix(MEMB_D, mix(MEMB, GARG, 0.6 * (jj % 3 == 0)), 0.35 + 0.65 * fr[k])
    loft(b, rings, nm, mcol)
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.4 + 0.6 * ss(-0.5, 0.8, sin(th)))
    b.tube([S - (s_ * 0.03 + u_ * 0.03) * GS, Wt], [0.038 * GS, 0.028 * GS], nm, gcol, n=5, capk=0.5)
    spike(b, Wt - u_ * 0.01, Wt + (u_ * 0.10 + s_ * 0.025) * k_, 0.022 * k_, nm, GARG, BONE_D)        # the thumb claw
    for ph, ln in fingers[:3]:
        b.tube([Wt, Wt + dirv(ph) * ln * 1.03], [0.019 * GS, 0.009 * GS], nm, gcol, n=4, capk=0.5)

def build_gargoyle(b, q, sx, sy):
    """A crouching winged stone gargoyle on its pedestal, facing away from the wall."""
    c, f, t, nm, hd, g = V((sx * PED_X, sy * PED_Y, PED_Z)), X * sx, Y * sx, 'garg%d' % q, 'head%d' % q, GS
    G = lambda fw, sd, up: c + (f * fw + t * sd + Z * up) * g
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.25 + 0.75 * ss(c.z, c.z + 0.5 * g, co.z) * (0.6 + 0.4 * ss(-0.6, 0.8, sin(th))))
    b.tube([G(-0.11, 0, 0.09), G(-0.05, 0, 0.25), G(0.05, 0, 0.40)], [(0.120 * g, 0.105 * g), (0.125 * g, 0.105 * g), (0.140 * g, 0.092 * g)], nm, gcol,
           n=8, up=f, k=5, capk=0.6)                                                             # rump to shoulders
    b.blob(G(0.165, 0, 0.465), (f * 0.10 - Z * 0.015) * g, 0.092 * g, 0.086 * g, hd, gcol, up=Z, n=8, k=5)     # head
    b.tube([G(0.21, 0, 0.445), G(0.305, 0, 0.42)], [(0.062 * g, 0.050 * g), (0.040 * g, 0.032 * g)], hd, gcol, n=6, up=Z, e=2.6, capk=0.5)
    b.tube([G(0.20, 0, 0.405), G(0.285, 0, 0.375)], [(0.040 * g, 0.016 * g), (0.024 * g, 0.010 * g)], hd, lambda t_, th, co: GARG_D, n=6, up=Z, capk=0.5)   # jaw
    for s in (1, -1):
        spike(b, G(0.13, s * 0.055, 0.51), G(0.07, s * 0.14, 0.67), 0.038 * g, hd, GARG_D, GARG)   # ears
        b.blob(G(0.232, s * 0.036, 0.482), f * 0.016 * g, 0.019 * g, 0.017 * g, hd, RUNE_C, n=5, k=3, mat=GLOWM)   # eyes
        b.tube([G(-0.09, s * 0.10, 0.10), G(0.02, s * 0.15, 0.20), G(0.11, s * 0.155, 0.25)], [0.080 * g, 0.076 * g, 0.056 * g], nm, gcol, n=6, k=4, capk=0.7)   # thigh
        b.tube([G(0.11, s * 0.155, 0.25), G(0.09, s * 0.145, 0.04)], [0.048 * g, 0.034 * g], nm, gcol, n=6, capk=0.6)                                       # shin
        b.tube([G(0.06, s * 0.145, 0.025), G(0.21, s * 0.150, 0.022)], [(0.042 * g, 0.024 * g), (0.034 * g, 0.018 * g)], nm, gcol, n=6, up=Z, e=2.5, capk=0.6)   # foot
        b.tube([G(0.06, s * 0.115, 0.385), G(0.15, s * 0.10, 0.22), G(0.215, s * 0.06, 0.05)], [0.044 * g, 0.036 * g, 0.030 * g], nm, gcol, n=6, k=5, capk=0.7)  # arm
        b.blob(G(0.215, s * 0.06, 0.035), f * 0.035 * g, 0.034 * g, 0.030 * g, nm, gcol, up=Z, n=6, k=4)       # fist
        build_wing(b, q, s, c, f, t)

def chain_pts(sx, sy):
    return [V((sx * (TOW_HX + 0.03), sy * 1.14, 0.71)), V((sx * 0.27, sy * 1.04, 0.57)), V((sx * 0.28, sy * 0.96, 0.54)), V((sx * 0.30, sy * 0.89, 0.60)), V((sx * 0.32, sy * 0.875, 0.72))]

def build_hangings(b, q, sx, sy):
    """Tattered red cloth on the wing wall and a chain sagging across it from the tower to the pier, with a hanging tail."""
    nm = 'cloth%d' % q
    cols = 9
    ys = [sy * (PIER_Y1 + 0.012 + (WALL_Y1 - PIER_Y1 - 0.03) * j / (cols - 1)) for j in range(cols)]
    tat = [0.30, 0.36, 0.26, 0.40, 0.31, 0.22, 0.37, 0.29, 0.34]
    rings = []
    for j, y in enumerate(ys):
        xf = sx * (WALL_X + 0.022 + 0.012 * sin(j * 2.3))            # folds
        zt, zb = 0.735 - 0.012 * sin(pi * j / (cols - 1)), 0.735 - tat[j]
        rings.append([V((xf, y, zt)), V((xf + sx * 0.012, y, (zt + zb) / 2)), V((xf, y, zb)), V((xf - sx * 0.014, y, zb)), V((xf - sx * 0.016, y, zt))])
    loft(b, rings, nm, lambda i, j, co: mix(CLOTH_D, CLOTH, 0.25 + 0.55 * (0.5 + 0.5 * sin(i * 2.3)) * (1.0 if j < 2 else 0.6)))
    b.tube([V((sx * (WALL_X + 0.03), ys[0], 0.745)), V((sx * (WALL_X + 0.03), ys[-1], 0.745))], [0.012] * 2, nm, iron, n=5, mat=IRONM, capk=0.3)
    ch = 'chain%d' % q
    chain(b, chain_pts(sx, sy), ch)
    chain(b, [V((sx * (TOW_HX + 0.028), sy * 1.15, 0.70)), V((sx * (TOW_HX + 0.028), sy * 1.15, 0.42))], ch)
    for p in (V((sx * TOW_HX, sy * 1.14, 0.72)), V((sx * 0.32, sy * PIER_Y1, 0.735))):          # the rings they hang from
        b.blob(p, Z * 0.03, 0.03, 0.03, ch, IRON, up=X, n=6, k=3, mat=IRONM)

def vcol(r, th):
    """The vortex pattern at radius fraction r: three spiral arms of several reds on near-black, black in the middle."""
    a1 = sin(3 * th - 12.5 * r + 0.7 * sin(6 * th + 5 * r))
    a2 = sin(6 * th - 9 * r + 0.8)
    a3 = sin(9 * th - 21 * r + 2.0)
    col = mix(V_K, V_DD, 0.05 + 0.75 * ss(-0.8, 0.3, a1))
    col = mix(col, V_D, ss(0.0, 0.6, a1))
    col = mix(col, V_M, ss(0.5, 0.98, a1) * (0.35 + 0.65 * ss(-0.6, 0.6, a2)))
    col = mix(col, V_H, 0.8 * ss(0.86, 1.0, a1) * ss(0.2, 1.0, a3) * ss(0.25, 0.5, r))
    col = mix(col, V_M, 0.45 * ss(0.80, 1.0, r) * ss(-0.5, 0.8, a2))
    return mix(V_K, col, ss(0.14, 0.42, r))

def build_vortex(b):
    C = V((0, 0, ZC))
    n, m = 60, 12
    fr = [0.015] + [(i / (m - 1)) ** 0.9 for i in range(1, m)]
    dome = lambda f: 0.045 * (1 - f * f) + 0.012 * ss(0.0, 0.25, f) - 0.012     # a lens with a dimple in the middle
    rows = []
    for side, seq in ((1, fr), (-1, fr[-2::-1])):
        for f in seq:
            rows.append([C + (Y * cos(2 * pi * j / n) + Z * sin(2 * pi * j / n)) * f * RV + X * side * dome(f) for j in range(n)])
    frs = fr + fr[-2::-1]
    vs = skin(b, rows, 'vortex', lambda i, j, co: vcol(frs[i], 2 * pi * j / n), VORT)
    for row in (vs[0], vs[-1]):
        uv = [(0.02 + 0.015 * cos(2 * pi * j / n), 0.02 + 0.015 * sin(2 * pi * j / n)) for j in range(n)]
        b.charts.append([0.04, 0.04, []])
        b.face(row, uv, VORT, uv)
    for side in (1, -1):                                             # two wisps and their sparks float in front of each face
        for arm in range(2):
            pts, rad_ = [], []
            for i in range(11):
                s = i / 10
                r, th = RV * (0.20 + 0.62 * s), arm * pi + 1.2 - 3.4 * s
                pts.append(C + (Y * cos(th) + Z * sin(th)) * r + X * side * (dome(r / RV) + 0.045))
                rad_.append((0.005 + 0.014 * sin(pi * s) ** 0.8, 0.005))
            b.tube(pts, rad_, 'wisp', lambda t, th, co: mix(mix(V_D, V_M, sin(pi * t)), V_H, 0.7 * sin(pi * t) ** 3 * abs(cos(th))), n=4, up=X, mat=VORT, capk=0.5)
            for i, (rf, th) in enumerate(((0.50, 2.4), (0.72, 0.5))):
                p = C + (Y * cos(th + arm * pi) + Z * sin(th + arm * pi)) * rf * RV + X * side * (dome(rf) + 0.05)
                b.blob(p, X * 0.012, 0.012, 0.012, 'wisp', V_H, up=Z, n=4, k=3, mat=VORT)
    # the veil: a still dark sheet that fills the opening's corners, which the turning lens does not reach
    zs = [0.03, 0.12, 0.30, 0.60, ZS] + [ZS + (R0 + 0.02) * sin(a * D) for a in (25, 50, 70, 84)]
    hw = lambda z: (R0 + 0.02) if z <= ZS else sqrt(max(1e-4, (R0 + 0.02) ** 2 - (z - ZS) ** 2))
    rings = [[V((-0.012, -hw(z), z)), V((0.012, -hw(z), z)), V((0.012, hw(z), z)), V((-0.012, hw(z), z))] for z in zs]
    loft(b, rings, 'veil', lambda i, j, co: mix(mix(V_M, V_DD, ss(0.0, 0.30, co.z)), V_K, ss(0.2, 0.7, co.z)), VORT)

def build_spill(b):
    """Red light on the flagstones in front of each face: a flat unpainted patch, dark at its edge."""
    for sx, f in ((1, 'F'), (-1, 'B')):
        fr, n = [0.06, 0.30, 0.55, 0.78, 1.0], 12
        rows = [[V((sx * (0.56 + 0.56 * k * cos(2 * pi * j / n)), 0.47 * k * sin(2 * pi * j / n) * (1.0 - 0.25 * cos(2 * pi * j / n)), 0.089)) for j in range(n)] for k in fr]
        vs = skin(b, rows, 'spill' + f, lambda i, j, co: mix(mix(V_M, V_D, ss(0.0, 0.6, fr[i])), PAVE_D, ss(0.45, 1.0, fr[i])), VORT)
        uv = [(0.02 + 0.015 * cos(2 * pi * j / n), 0.02 + 0.015 * sin(2 * pi * j / n)) for j in range(n)]
        b.charts.append([0.04, 0.04, []])
        b.face(vs[0], uv, VORT, uv)

STATIC = ('base', 'pave')

def build(b):
    vert = b.vert
    def placed(co, color, bone_, t):                 # turn the wall; nothing below the ground or outside the footprint
        if bone_ not in STATIC:
            co = RYAW @ co
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = placed
    build_base(b)
    for sy, s in ((1, 'L'), (-1, 'R')):
        build_tower(b, sy, s)
        build_wall(b, sy, s)
        build_pier(b, sy, s)
    build_arch(b)
    for q, (sx, sy) in enumerate(QUADS):
        build_pedestal(b, q, sx, sy)
        build_gargoyle(b, q, sx, sy)
        build_hangings(b, q, sx, sy)
    build_vortex(b)
    build_spill(b)

# ------------------------------------------------------------------ clips
R4 = range(4)
SIDES = ('L', 'R')
VN, SKN, SPKN = (['%s%d' % (p, k) for k in range(NSEG)] for p in ('v', 'sk', 'spk'))
RUNES = [(f, ['rj%s0' % f, 'rj%s1' % f, 'ra%s0' % f, 'ra%s1' % f, 'ra%s2' % f, 'rs%s' % f]) for f in 'FB']
ALL = (['pave', 'veil', 'vortex', 'wisp', 'spillF', 'spillB'] + [p + s for p in ('tow', 'crown', 'wall', 'pier', 'jamb') for s in SIDES]
       + VN + SKN + SPKN + [n for _, ns in RUNES for n in ns]
       + ['%s%d' % (p, q) for p in ('ped', 'garg', 'head', 'cloth', 'chain') for q in R4] + ['wing%d%s' % (q, s) for q in R4 for s in SIDES])
OFF = (0.01, 0.01, 0.01)
AX = W(X)                                            # the axis through the gate, in world coordinates

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in ALL}, {n: (1.0, 1.0, 1.0) for n in ALL}

def axis_rot(ang, ax):
    return Matrix.Rotation(ang, 4, V(ax))

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['vortex'] = (axis_rot(-2 * pi / 3 * f / IDLE, AX), (0, 0, 0))            # three arms: one arm per loop
    fk['wisp'] = (axis_rot(-pi * f / IDLE, AX), (0, 0, 0))                      # two wisps: half a turn per loop
    sc['wisp'] = uni(1 + 0.03 * sin(2 * w))
    for n, ph in (('spillF', 0.0), ('spillB', 1.5)):
        k = 1 + 0.07 * sin(w + ph) + 0.03 * sin(3 * w + ph)
        sc[n] = (k, 1.0, k)
    for q, (sx, sy) in enumerate(QUADS):
        sc['garg%d' % q] = uni(1 + 0.014 * sin(w + 1.6 * q))
        fk['head%d' % q] = (Rz(6 * D * sin(w + 1.3 * q)) @ axis_rot(3 * D * sin(2 * w + q), W(Y)), (0, 0, 0))
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (q, nm)] = (axis_rot(sgn * sx * 6 * D * sin(w + 0.9 * q + 0.4), AX), (0, 0, 0))
        fk['cloth%d' % q] = (axis_rot(sx * 2.2 * D * sin(w + 1.1 * q), W(Y)), (0, 0, 0))
        fk['chain%d' % q] = (axis_rot(2.0 * D * sin(w + 0.8 * q + 0.5), W(Y)), (0, 0, 0))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.01, over=1.07):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, over, 'o'), (t0 + dur, 1.0, 's')], f)

def hide(fk, sc, n):
    """Shrinks a waiting part to a speck inside the foundation slab."""
    fk[n] = (I4, (0, 0, 0.025 - BONES[n][0].z))
    sc[n] = OFF

def pop(fk, sc, n, f, t0, dur, over=1.08):
    if f < t0:
        hide(fk, sc, n)
    else:
        sc[n] = uni(grow(f, t0, dur, 0.02, over))

def rise(fk, sc, n, f, t0, dur):
    """A part that grows upward out of the slab (its bone stands in the slab)."""
    sc[n] = (1.0, curve([(t0, 0.01, 's'), (t0 + dur * 0.8, 1.04, 'o'), (t0 + dur, 1.0, 's')], f), 1.0)

def construct(f):
    fk, sc = rest()
    rise(fk, sc, 'pave', f, 1, 7)
    for i, s in enumerate(SIDES):
        rise(fk, sc, 'tow' + s, f, 4 + 2 * i, 13)
        pop(fk, sc, 'crown' + s, f, 17 + 2 * i, 7)
        rise(fk, sc, 'wall' + s, f, 8 + 2 * i, 11)
        rise(fk, sc, 'pier' + s, f, 10 + 2 * i, 14)
        rise(fk, sc, 'jamb' + s, f, 12 + 2 * i, 14)
    mid = NSEG // 2
    for k in range(NSEG):                                            # arch stones from both sides, meeting at the keystone
        i = min(k, NSEG - 1 - k)
        pop(fk, sc, VN[k], f, 27 + 3 * i + (1 if k > mid else 0), 5, 1.06)
        pop(fk, sc, SKN[k], f, 46 + 1.2 * i + (0.6 if k > mid else 0) + (2 if k == mid else 0), 6, 1.15)
        n = SPKN[k]
        t0 = 51 + i + (0.5 if k > mid else 0)
        if f < t0:
            hide(fk, sc, n)
        else:
            sc[n] = (1.0, curve([(t0, 0.01, 's'), (t0 + 4, 1.15, 'o'), (t0 + 6, 1.0, 's')], f), 1.0)
    for q, (sx, sy) in enumerate(QUADS):
        rise(fk, sc, 'ped%d' % q, f, 14 + q, 9)
        pop(fk, sc, 'garg%d' % q, f, 52 + q, 9, 1.08)
        fold = curve([(55 + q, 1.0, 's'), (65 + q, -0.08, 'o'), (68 + q, 0.0, 's')], f)   # wings unfold
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            fk['wing%d%s' % (q, nm)] = (axis_rot(-sgn * sx * 70 * D * fold, AX), (0, 0, 0))
            sc['wing%d%s' % (q, nm)] = uni(1 - 0.45 * max(fold, 0.0))
        pop(fk, sc, 'cloth%d' % q, f, 55 + q, 7, 1.05)
        pop(fk, sc, 'chain%d' % q, f, 57 + q, 8, 1.03)
    for f_, names in RUNES:                                          # runes light: up the jambs, round the arch, the shield last
        for i, n in enumerate(names):
            t0 = 59 + 1.6 * i + (0.8 if f_ == 'B' else 0)
            if f < t0:
                hide(fk, sc, n)
            else:
                sc[n] = (1.0, curve([(t0, 0.01, 's'), (t0 + 3, 1.0, 's')], f), 1.0)
    pop(fk, sc, 'veil', f, 62, 7, 1.0)
    pop(fk, sc, 'vortex', f, 63, 9, 1.0)                             # the vortex opens from its middle, spinning down to rest
    pop(fk, sc, 'wisp', f, 66, 6, 1.0)
    if f >= 63:
        fk['vortex'] = (axis_rot(curve([(63, 2.2, 's'), (72, 0.0, 'o')], f), AX), (0, 0, 0))
    if f >= 66:
        fk['wisp'] = (axis_rot(curve([(66, 1.6, 's'), (72, 0.0, 'o')], f), AX), (0, 0, 0))
    for n, t0 in (('spillF', 65), ('spillB', 66)):
        if f < t0:
            hide(fk, sc, n)
        else:
            k = curve([(t0, 0.02, 's'), (72, 1.0, 'o')], f)
            sc[n] = (k, 1.0, k)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the wall is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs
HERE = os.path.dirname(os.path.abspath(__file__))

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W_, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W_, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W_, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(HERE, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

# Flow paints red glow onto the stone round the runes and the vortex; those surfaces are bare at the start of Construct,
# so every strongly red texel of the stone and iron (not the cloth) is turned grey after the bake.
_bake = buildingkit.unitkit.bake_atlas

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw
    path = os.path.join(HERE, 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    cloth = {g.index for g in ob.vertex_groups if g.name.startswith('cloth')}
    for p in ob.data.polygons:
        if p.material_index in (STONE, IRONM, BONEM) and ob.data.vertices[p.vertices[0]].groups[0].group not in cloth:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    a = np.asarray(im).astype(np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    red = (np.asarray(mask) > 0) & (r > 1.35 * g + 10)
    v = 0.5 * (g + b_) + 0.12 * (r - g) + 4
    for c, k in ((0, 1.0), (1, 1.0), (2, 1.06)):
        a[..., c] = np.where(red, np.clip(v * k, 0, 255), a[..., c])
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('PAINT greyed', int(red.sum()), 'red texels on stone, bone and iron', flush=True)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone is near-black charcoal and must stay as dark as rendered, never pale or mid-grey. '
        'The arch opening is filled with a swirl of red and black that glows exactly as rendered: keep that fill as it is, paint nothing over it, '
        'and keep the red rune marks and the red patch of light on the ground as rendered; paint no red glow onto the stone around them. '
        'Keep every block, spike, skull, bone, gargoyle, wing, chain and cloth exactly where the render shows it; add no parts, no ground, no banners on poles. ')
TOP_NOTE = ('Seen from above the gate wall stands turned on a square slab of dark flagstones that fills the whole square of the render: paint that '
            'slab too, as near-black stone flags right up to its four straight edges. ')
UNIT = dict(
    slug='shadow_tunnel',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/shadow_tunnel_idle.png',
    describe='a gothic vampire gate wall standing on a square of dark flagstones: a great round arch of near-black charcoal stone blocks on two square piers, its outer ring bristling with long dark iron spikes, a recessed band of pale bone skulls and bones round the arch with a large fanged skull on a keystone plate, an inner ring of voussoirs and jambs with small glowing red runes, short wing walls with tattered dark red cloth and iron chains, square corner towers crowned with iron spikes, and winged dark grey stone gargoyles crouching on stone pedestals in front of the jambs; the arch opening is filled with a glowing swirl of red and black',
    paint_style='hand-painted dark gothic fantasy look: near-black charcoal stone blocks with clear mortar joints, chipped lighter grey edges and cracks; dark worn iron spikes and brown-black iron chain links with dull grey edge highlights; aged bone-coloured skulls and bones with dark eye sockets and brown shading; slightly lighter grey carved stone gargoyles with ribs, claws and leathery wing membranes; dark crimson tattered cloth with folds; near-black stone flagstones on the ground. Very dark values with strong contrast. Matte stone, iron with only a little sheen, no bright greys.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': TOP_NOTE + NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
