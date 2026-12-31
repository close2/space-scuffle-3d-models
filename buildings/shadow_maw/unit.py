"""Shadow Maw (nocturne_coven, footprint 3 x 3 cells = 3 x 3 m, about 2.7 m tall): the summoned exit of the Shadow
Tunnel network, a free-standing gate of bone. Two heavy piers of near-black stone stand on sloped, splayed feet; each
face of a pier carries a dark iron panel with red diamond gems, a pale skull at the pier head, long bones lashed on
with dark red straps and curved ivory horns jutting outward. The round arch is a ring of voussoirs with red runes,
caged by long bones along both rims, cross bones at the joints and rib bones over the top, with ivory horns and iron
spikes bristling outward and fangs hanging into the opening; a spiked iron crest with a big red gem covers the
keystone on both faces. A gargoyle crouches on the left pier head, three bats with spread wings perch on the arch.
The opening holds a turning vortex of violet and near-black with sparks; a spiked bone lies across each threshold and
a soft violet light lies on the flagstones before each face. No weapon, so no fx_muzzle.
Run: ../../kit/unit.sh buildings/shadow_maw stills clip=Idle clip=Construct

Orientation: everything is modelled in wall coordinates (x through the gate, y along the wall) and turned by YAW
about Z, as the Shadow Tunnel is, so the game camera sees the gate face obliquely with the opening clear. The slab and
its paving stay square to the footprint. The side view is not mirrored and a left view is added.
Idle: the vortex lens turns by one of its three arms per loop and the sparks by half a turn, so the loop is seamless;
gems pulse, the light on the ground breathes, the bats shift their wings, the gargoyle breathes.
Construct: slab and paving; pier feet, piers; arch stones in pairs to the keystone; bones lash on one by one; horns,
spikes and fangs thrust out; skulls, crest; gargoyle and bats land; gems and runes light and the vortex tears open
from its middle last."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
ST = L(0.20, 0.20, 0.225); ST_D = L(0.085, 0.085, 0.10); ST_L = L(0.33, 0.33, 0.36)        # near-black charcoal stone
PAVE = L(0.17, 0.17, 0.19); PAVE_D = L(0.075, 0.075, 0.085)
GARG = L(0.47, 0.47, 0.50); GARG_D = L(0.20, 0.20, 0.22); MEMB = L(0.40, 0.31, 0.32); MEMB_D = L(0.19, 0.14, 0.15)
BONE = L(0.82, 0.77, 0.58); BONE_D = L(0.46, 0.40, 0.27); BONE_L = L(0.93, 0.90, 0.74); SOCK = L(0.05, 0.035, 0.035)
CLOTH = L(0.36, 0.085, 0.075); CLOTH_D = L(0.17, 0.04, 0.04)
IRON = L(0.27, 0.26, 0.27); IRON_D = L(0.10, 0.095, 0.10); IRON_L = L(0.44, 0.43, 0.44)
BACK = L(0.035, 0.03, 0.035)
V_K = L(0.010, 0.004, 0.018); V_DD = L(0.085, 0.015, 0.19); V_D = L(0.22, 0.04, 0.46); V_M = L(0.50, 0.16, 0.85); V_H = L(0.88, 0.62, 1.0)
RUNE_C = L(1.0, 0.13, 0.08); RUNE_E = L(0.85, 0.05, 0.04)
STONE, BONEM, IRONM, BASEM, BACKM, VORT, GLOWM, CLOTHM = range(8)
MATS = [
    dict(name='Stone', rough=0.92, coat=0.0),
    dict(name='Bone', rough=0.7, coat=0.03),
    dict(name='Iron', rough=0.6, coat=0.0, metallic=0.5),
    dict(name='Base', rough=0.95, coat=0.0, paint=False),                 # the foundation slab, bare at the start of Construct
    dict(name='Back', rough=0.95, coat=0.0, paint=False),                 # dark plates behind the runes and gems
    dict(name='Vortex', emit=0.55, rough=0.5, coat=0.0, paint=False),     # the vortex, its veil and the light on the ground
    dict(name='Glow', emit=0.55, rough=0.4, coat=0.0, paint=False),       # runes, gems and eyes
    dict(name='Cloth', rough=0.9, coat=0.0),                              # the dark red straps (kept red after the bake)
]
D = pi / 180
YAW = -27 * D
X, Y = V((1, 0, 0)), V((0, 1, 0))
RYAW = Matrix.Rotation(YAW, 3, 'Z')

HD = 0.30                               # half depth of the arch barrel
ZS = 1.20                               # springing height: the centre of the arch
R0, R1 = 0.74, 1.02                     # opening | extrados
RR = 0.88                               # the rune band's radius
NSEG = 11
MID = NSEG // 2
PX, PY0, PY1 = 0.33, 0.74, 1.30         # pier: half depth, inner and outer face
PZ0, PZ1, CAPZ = 0.52, 1.08, 1.22       # pier body from the foot's top to the cap, top of the cap
FX, FY0, FY1, FZ = 0.46, 0.64, 1.41, 0.20   # the splayed foot at the ground
PAN = 0.035                             # how far the iron panels stand off the pier
ZC, RV = 0.95, 0.72                     # the vortex: centre height and radius
GS = 0.84                               # gargoyle size
GC = V((0.04, -1.18, CAPZ + 0.13))      # where it crouches (wall coordinates)
GYAW = -32 * D                          # it looks outward, as drawn
HORNED = {1: 0.30, 3: 0.34, 4: 0.33, 6: 0.33, 7: 0.34, 9: 0.30}       # voussoirs that carry a pair of horns: length
BATS = [(MID, 1), (2, -1), (8, -1)]     # (voussoir, the face it looks out of)
SIDES2 = ((1, 'L'), (-1, 'R'))
FACES = ((1, 'F'), (-1, 'B'))

def uni(s): return (s, s, s)
def W(p): return RYAW @ V(p)
def AP(x, r, a): return V((x, r * cos(a), ZS + r * sin(a)))
def seg_a(k): return k * pi / NSEG, (k + 1) * pi / NSEG
def seg_mid(k): return (k + 0.5) * pi / NSEG
def radial(a): return V((0, cos(a), sin(a)))
def tangent(a): return V((0, -sin(a), cos(a)))

def rnd(i, j=0):
    return (sin(i * 12.9898 + j * 78.233 + 1.7) * 43758.5453) % 1.0

def stone(co, lift=0.0):
    k = 0.5 + 0.5 * sin(37 * co.x + 1.3) * sin(41 * co.y + 0.7) * sin(29 * co.z + 0.4)
    return mix(ST_D, mix(ST, ST_L, max(0.0, lift)), 0.40 + 0.45 * k + min(0.0, lift))

def iron(t, th, co):
    return mix(IRON_D, IRON, 0.35 + 0.65 * ss(-0.6, 0.8, sin(th)))

def bonec(t, th, co):
    return mix(BONE_D, BONE, 0.35 + 0.65 * ss(-0.5, 0.8, sin(th)))

def clothc(t, th, co):
    return mix(CLOTH_D, CLOTH, 0.3 + 0.7 * ss(-0.5, 0.8, sin(th)))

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

GLYPHS = [
    [((0, -1), (0, 1)), ((0, 1), (0.7, 0.3)), ((0.7, 0.3), (0, -0.2))],
    [((-0.6, -1), (0.6, 1)), ((0.6, 1), (0.6, -0.1)), ((-0.6, 0.2), (0.3, 0.2))],
    [((-0.6, 1), (0, 0)), ((0.6, 1), (0, 0)), ((0, 0), (0, -1))],
    [((-0.5, -1), (-0.5, 1)), ((-0.5, 1), (0.6, 0)), ((0.6, 0), (-0.5, -0.3))],
    [((0, 1), (-0.6, 0)), ((-0.6, 0), (0.6, 0)), ((0.6, 0), (0, -1))],
    [((-0.6, -1), (0, 1)), ((0, 1), (0.6, -1)), ((-0.3, 0), (0.6, 0.4))],
    [((0.5, 1), (-0.5, 0.2)), ((-0.5, 0.2), (0.5, -0.3)), ((0.5, -0.3), (-0.5, -1))],
]

def sector(b, r0, r1, x0, x1, a0, a1, bone_, col, c=0.01, mat=STONE):
    """A voussoir: the radial slot r0..r1 between the arch angles a0 and a1, x0..x1 deep, chamfered at its joints."""
    da = (c / ((r0 + r1) / 2)) if c else 0.0
    def ring(a, i):
        return [AP(x0 + i, r0 + i, a), AP(x0 + i, r1 - i, a), AP(x1 - i, r1 - i, a), AP(x1 - i, r0 + i, a)]
    rings = [ring(a0, c), ring(a0 + da, 0), ring((a0 + a1) / 2, 0), ring(a1 - da, 0), ring(a1, c)] if c else [ring(a0, 0), ring((a0 + a1) / 2, 0), ring(a1, 0)]
    loft(b, rings, bone_, col, mat)

def longbone(b, p, q, r, bone_, n=5):
    """A bone with a knob at each end."""
    p, q = V(p), V(q)
    kn = min(0.30, 2.6 * r / (q - p).length)
    ts = [0.0, kn * 0.55, kn, 1 - kn, 1 - kn * 0.55, 1.0]
    b.tube([p.lerp(q, t) for t in ts], [r * 1.45, r * 1.7, r, r, r * 1.7, r * 1.45], bone_, bonec, n=n, mat=BONEM, capk=0.6)

def horn(b, base, d, bend, ln, r, bone_, n=6, wrap=True):
    """A curved ivory horn from base along d, curving toward bend, with a dark red wrap at its root."""
    base, d, bend = V(base), V(d).normalized(), V(bend).normalized()
    pts = [base + d * ln * s + bend * ln * 0.55 * s * s for s in (-0.12, 0.25, 0.55, 0.82, 1.0)]
    b.tube(pts, [r, r * 0.92, r * 0.66, r * 0.34, r * 0.05], bone_,
           lambda t, th, co: mix((0, 0, 0), mix(mix(BONE_D, BONE, ss(0.0, 0.45, t)), BONE_L, ss(0.5, 1.0, t)), 0.62 + 0.38 * ss(-0.6, 0.8, sin(th))),
           n=n, k=7, mat=BONEM, capk=0.3)
    if wrap:
        b.tube([pts[0] + d * ln * 0.14, pts[0] + d * ln * 0.30], [r * 1.16, r * 1.10], bone_, clothc, n=n, mat=CLOTHM, capk=0.1)

def band(b, loop, h, th, bone_):
    """A dark red strap lashed round the closed polygon loop: h tall, th thick."""
    n = len(loop)
    c = sum(loop, V((0, 0, 0))) / n
    rings = []
    for i in range(n + 1):
        p = loop[i % n]
        o = p - c
        o.z = 0
        o = o.normalized() * th * 1.4
        rings.append([p - Z * h / 2, p + o - Z * h / 2, p + o + Z * h / 2, p + Z * h / 2])
    loft(b, rings, bone_, lambda i, j, co: mix(CLOTH_D, CLOTH, 0.3 + 0.5 * (j in (1, 2)) + 0.2 * rnd(i, 5)), CLOTHM, caps=(False, False))

def skull(b, c, u, t, w, s, bone_):
    """A bone skull lying on a surface at c with outward normal u, right t and crown direction w: cranium, cheeks,
    jaw, dark sockets and nose, a dark mouth and a row of teeth."""
    bcol = lambda t_, th, co: mix(BONE_D, BONE, 0.30 + 0.70 * ss(-0.5, 0.8, sin(th)) * ss(-0.10 * s, 0.07 * s, (co - c).dot(w)))
    jcol = lambda t_, th, co: mix(BONE_D, BONE, 0.25 + 0.5 * ss(-0.5, 0.8, sin(th)))
    b.blob(c + w * 0.030 * s + u * 0.012 * s, w * 0.078 * s, 0.076 * s, 0.064 * s, bone_, bcol, up=u, n=10, k=6, mat=BONEM)
    b.blob(c - w * 0.050 * s + u * 0.020 * s, w * 0.038 * s, 0.052 * s, 0.044 * s, bone_, bcol, up=u, n=6, k=4, mat=BONEM, e=3.0)   # cheeks, upper jaw
    b.blob(c - w * 0.112 * s + u * 0.014 * s, w * 0.022 * s, 0.040 * s, 0.036 * s, bone_, jcol, up=u, n=6, k=3, mat=BONEM, e=3.0)   # lower jaw
    b.blob(c - w * 0.088 * s + u * 0.044 * s, t * 0.034 * s, 0.034 * s, 0.012 * s, bone_, SOCK, up=u, n=5, k=3, mat=BONEM)          # mouth
    for sg in (1, -1):
        e = c + t * sg * 0.032 * s + w * 0.012 * s + u * 0.058 * s
        b.blob(e, t * 0.025 * s, 0.025 * s, 0.013 * s, bone_, SOCK, up=u, n=6, k=3, mat=BONEM)
        for x in (0.011, 0.031):
            p = c + t * sg * x * s - w * 0.070 * s + u * 0.056 * s
            spike(b, p, p - w * 0.026 * s, 0.009 * s, bone_, BONE_L, BONE, BONEM, n=3)
    b.blob(c - w * 0.030 * s + u * 0.064 * s, w * 0.017 * s, 0.011 * s, 0.008 * s, bone_, SOCK, up=u, n=4, k=3, mat=BONEM)

def rune(b, c, n, rt, up, hw, hh, glyph, stone_bone, rune_bone):
    """A rune: a dark unpainted plate 13 mm proud of the stone at c (on the stone's bone) and glowing strokes on it
    (on the rune's bone, which lies along n with its head inside the plate: flattened, the strokes are hidden)."""
    ring = [c - rt * hw - up * hh, c + rt * hw - up * hh, c + rt * hw + up * hh, c - rt * hw + up * hh]
    loft(b, [[p - n * 0.004 for p in ring], [p + n * 0.013 for p in ring]], stone_bone, BACK, BACKM, caps=(False, True))
    g = lambda x, y: c + n * 0.013 + rt * x * hw * 0.70 + up * y * hh * 0.72
    for p, q in GLYPHS[glyph % len(GLYPHS)]:
        stroke(b, g(*p), g(*q), 0.024, n, rune_bone, lambda k_, j, co: mix(RUNE_E, RUNE_C, k_), h=0.007)

def gem(b, c, n, rt, up, hw, hh, back_bone, gem_bone):
    """A red diamond gem: a dark unpainted backing 13 mm proud of the surface at c and a glowing faceted pane on it (on
    the gem's bone, which lies along n with its head inside the backing)."""
    dia = lambda k: [c + rt * x * hw * k + up * y * hh * k for x, y in ((0, -1), (1, 0), (0, 1), (-1, 0))]
    loft(b, [[p - n * 0.004 for p in dia(1.32)], [p + n * 0.013 for p in dia(1.32)]], back_bone, BACK, BACKM, caps=(False, True))
    loft(b, [[p + n * 0.013 for p in dia(1.0)], [p + n * 0.034 for p in dia(0.42)]], gem_bone, lambda i, j, co: mix(RUNE_E, RUNE_C, 0.25 + 0.75 * i), GLOWM, caps=(False, True))

def hexplate(b, c, n, rt, up, hw, hh, d0, d1, bone_, col, mat=STONE):
    """A pointed shield plate standing d0..d1 along n off c."""
    ring = [c + rt * x * hw + up * y * hh for x, y in ((-1, 0.55), (0, 1.0), (1, 0.55), (0.85, -0.5), (0, -1.0), (-0.85, -0.5))]
    loft(b, [[p + n * d0 for p in ring], [p + n * (d1 - 0.012) for p in ring], [c + (p - c) * 0.86 + n * d1 for p in ring]], bone_, col, mat, caps=(False, True))

def ironc(i, j, co):
    return mix(IRON_D, IRON, 0.25 + 0.45 * i + 0.3 * rnd(j, 3))

def wing(b, nm, S, s_, u_, k_, th=0.014, cols=10, body=GARG, body_d=GARG_D):
    """A bat wing on bone nm: the arm from the shoulder S to the wrist, three fingers and a thick membrane; s_ points
    outward, u_ up along the arm, k_ is its size."""
    nn = s_.cross(u_).normalized()
    Wt = S + (s_ * 0.20 + u_ * 0.30) * k_
    dirv = lambda ph: s_ * cos(ph * D) + u_ * sin(ph * D)
    fingers = [(15, 0.30 * k_), (-30, 0.37 * k_), (-75, 0.37 * k_), (-118, 0.34 * k_)]
    fr = [0.06, 0.40, 0.72, 1.0]
    def edge_pt(j, k):
        x = j / (cols - 1) * 3
        a0, a1 = fingers[min(int(x), 2)], fingers[min(int(x), 2) + 1]
        w = x - min(int(x), 2)
        return Wt + dirv(a0[0] + (a1[0] - a0[0]) * w) * (a0[1] + (a1[1] - a0[1]) * w) * (1 - 0.24 * sin(pi * w)) * k
    rings = []
    for k in fr:
        rings.append([edge_pt(j, k) + nn * th for j in range(cols)] + [edge_pt(j, k) - nn * th for j in range(cols - 1, -1, -1)])
    def mcol(k, j, co):
        jj = j if j < cols else 2 * cols - 1 - j
        return mix(MEMB_D, mix(MEMB, body, 0.6 * (jj % 3 == 0)), 0.35 + 0.65 * fr[k])
    loft(b, rings, nm, mcol)
    gcol = lambda t_, th_, co: mix(body_d, body, 0.4 + 0.6 * ss(-0.5, 0.8, sin(th_)))
    b.tube([S - (s_ * 0.03 + u_ * 0.03) * k_, Wt], [0.032 * k_, 0.024 * k_], nm, gcol, n=5, capk=0.5)
    spike(b, Wt - u_ * 0.01, Wt + (u_ * 0.10 + s_ * 0.025) * k_, 0.022 * k_, nm, body, BONE_D)        # the thumb claw
    for ph, ln in fingers[:3]:
        b.tube([Wt, Wt + dirv(ph) * ln * 1.03], [0.017 * k_, 0.008 * k_], nm, gcol, n=4, capk=0.5)

# ------------------------------------------------------------------ bones
def wb(name, head, tail=None, parent='root'):
    head = V(head)
    tail = head + Z * 0.2 if tail is None else V(tail)
    bone(name, W(head), W(tail), parent)

GF = (Y * cos(GYAW) * 0 + X * cos(GYAW) + Y * sin(GYAW))            # the gargoyle's forward and left
GT = Z.cross(GF)
SLOPE_UP = V((PX + 0.015 - FX, 0, PZ0 + 0.03 - FZ)).normalized()    # up the sloped face of a foot (front face)
def slope_n(sx): return V((sx * SLOPE_UP.z, 0, -SLOPE_UP.x))
def slope_p(sx, sy, y, z): return V((sx * (FX + (PX + 0.015 - FX) * (z - FZ) / (PZ0 + 0.03 - FZ)), sy * y, z))
def bat_frame(k, sx):
    a = seg_mid(k)
    w = radial(a)
    f = X * sx
    return AP(0, R1 + 0.005, a), f, w.cross(f), w

bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('base', (0, 0, 0), (0, 0, 0.2), 'root')
bone('pave', (0, 0, 0.02), (0, 0, 0.22), 'root')
for sy, s in SIDES2:
    wb('foot' + s, (0, sy * 1.04, 0.02))
    wb('pier' + s, (0, sy * 1.02, 0.02))
    wb('pbn' + s, (0, sy * 1.02, 0.75))
    wb('ph' + s, (0, sy * (PY1 - 0.12), 0.70), (0, sy * (PY1 + 0.08), 0.70))
    wb('psk' + s, (0, sy * 1.02, 1.12))
for k in range(NSEG):
    a = seg_mid(k)
    wb('v%d' % k, AP(0, 0.88, a))
    wb('cg%d' % k, AP(0, 0.88, a), AP(0, 1.08, a))
    wb('hn%d' % k, AP(0, R1 - 0.07, a), AP(0, R1 + 0.13, a))
for sx, f in FACES:
    for i in range(MID):
        wb('ra%s%d' % (f, i), (sx * (HD + 0.009), 0, ZS + 0.1 * i), (sx * (HD + 0.109), 0, ZS + 0.1 * i))
    wb('gp' + f, (sx * (PX + PAN + 0.009), 0, 0.74), (sx * (PX + PAN + 0.109), 0, 0.74))
    p = slope_p(sx, 1, 0, 0.36) + slope_n(sx) * 0.039
    wb('gf' + f, p, p + slope_n(sx) * 0.1)
    wb('gc' + f, (sx * (HD + 0.094), 0, 2.08), (sx * (HD + 0.194), 0, 2.08))
    wb('crest' + f, (sx * HD, 0, ZS + 0.90), (sx * HD, 0, ZS + 1.10))
    wb('thr' + f, (sx * 0.42, 0, 0.10), (sx * 0.42, 0, 0.30))
    wb('spill' + f, (sx * 0.25, 0, 0.075), (sx * 0.25, 0, 0.275))
wb('garg', GC, GC + Z * 0.2)
bone('head', W(GC + (GF * 0.10 + Z * 0.42) * GS), W(GC + (GF * 0.25 + Z * 0.44) * GS), 'garg')
for sgn, nm in SIDES2:
    s0 = GC + (-GF * 0.03 + GT * sgn * 0.07 + Z * 0.37) * GS
    bone('gw' + nm, W(s0), W(s0 + (GT * sgn * 0.20 + (Z - GF * 0.30).normalized() * 0.30) * GS), 'garg')
for i, (k, sx) in enumerate(BATS):
    P_, f_, t_, w_ = bat_frame(k, sx)
    wb('bat%d' % i, P_, P_ + w_ * 0.2)
    for sgn, nm in SIDES2:
        s0 = P_ + w_ * 0.20 + t_ * sgn * 0.05
        bone('bw%d%s' % (i, nm), W(s0), W(s0 + t_ * sgn * 0.1 + w_ * 0.15), 'bat%d' % i)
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

def build_pier(b, sy, s):
    ft, nm, bn, ph, sk = 'foot' + s, 'pier' + s, 'pbn' + s, 'ph' + s, 'psk' + s
    yc = (PY0 + PY1) / 2
    def ring(hx, y0, y1, z):
        return [V((-hx, sy * y0, z)), V((hx, sy * y0, z)), V((hx, sy * y1, z)), V((-hx, sy * y1, z))]
    loft(b, [ring(FX - 0.02, FY0 + 0.02, FY1 - 0.02, 0.05), ring(FX, FY0, FY1, 0.075), ring(FX, FY0, FY1, FZ - 0.02), ring(FX - 0.012, FY0 + 0.012, FY1 - 0.012, FZ),
             ring(PX + 0.015, PY0 - 0.012, PY1 + 0.015, PZ0 + 0.03)], ft, lambda k, j, co: stone(co, 0.10 * (k == 3) - 0.08 * (k < 2)))
    for ix in (-1, 1):                                              # corner buttresses of the foot
        for y in (FY0 + 0.09, FY1 - 0.09):
            p = V((ix * (FX - 0.09), sy * y, FZ - 0.03))
            loft(b, [[p + V((dx * 0.085, dy * 0.085, 0)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                     [V((ix * (PX + 0.04), sy * (yc + (y - yc) * 0.86), PZ0 - 0.06)) + V((dx * 0.045, dy * 0.045, 0)) for dx, dy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]],
                 ft, lambda k, j, co: stone(co, 0.12 + 0.1 * k))
    y0, y1 = sorted((sy * PY0, sy * PY1))
    courses(b, -PX, PX, y0, y1, PZ0, PZ1 + 0.01, 4, nm, seed=0 if sy > 0 else 1)
    cap = lambda e, z: ring(PX + e, PY0 - e * 0.5, PY1 + e, z)
    loft(b, [cap(-0.01, PZ1 - 0.01), cap(0.0, PZ1), cap(0.045, PZ1 + 0.04), cap(0.045, CAPZ - 0.012), cap(0.033, CAPZ)], nm, lambda k, j, co: stone(co, 0.08 * k))
    for sx, f in FACES:
        u, t = X * sx, Y * sx
        c = V((sx * PX, sy * 1.02, 0.74))                          # the iron panel and its gem
        hexplate(b, c, u, t, Z, 0.135, 0.29, 0.0, PAN, nm, ironc, IRONM)
        gem(b, c + u * PAN, u, t, Z, 0.052, 0.098, nm, 'gp' + f)
        n_ = slope_n(sx)                                            # a smaller plate and gem on the sloped foot
        c = slope_p(sx, sy, 1.02, 0.36)
        up = V((sx * SLOPE_UP.x, 0, SLOPE_UP.z))
        hexplate(b, c, n_, t, up, 0.105, 0.15, -0.01, 0.03, ft, ironc, IRONM)
        gem(b, c + n_ * 0.03, n_, t, up, 0.042, 0.072, ft, 'gf' + f)
        for y in (PY0 + 0.055, PY1 - 0.055):                        # long bones leaning on the face, either side of the panel
            longbone(b, (sx * (FX + 0.025), sy * y, 0.21), (sx * (PX + 0.04), sy * y, 1.07), 0.036, bn, n=6)
        skull(b, V((sx * (PX + 0.045), sy * 1.02, 1.115)), u, t, Z, 1.85, sk)
        d = V((sx * 0.92, sy * 0.38, 0.0))                          # a horn low on the outer corner
        horn(b, V((sx * (PX + 0.05), sy * (PY1 - 0.06), 0.40)), d, Z, 0.17, 0.050, ph)
    longbone(b, (0, sy * (FY1 + 0.025), 0.21), (0, sy * (PY1 + 0.04), 1.07), 0.036, bn, n=6)       # and one on the outer side
    for z, tilt in ((0.60, 0.035), (0.90, -0.03)):                  # two straps lashed round pier and bones
        hx, ya, yb = PX + 0.082, PY0 - 0.012, PY1 + 0.085
        band(b, [V((-hx, sy * ya, z - tilt)), V((hx, sy * ya, z + tilt)), V((hx, sy * yb, z - tilt * 0.4)), V((-hx, sy * yb, z + tilt * 0.6))][::sy], 0.085, 0.016, bn)
    for x, z, ln, r in ((-0.19, 0.44, 0.18, 0.046), (0.19, 0.80, 0.19, 0.048), (0.0, 1.14, 0.17, 0.050)):   # horns on the outer side
        horn(b, V((x, sy * (PY1 + 0.02), z)), Y * sy, Z, ln, r, ph)
    spike(b, V((0, sy * (PY1 - 0.02), 0.36)), V((0, sy * (PY1 + 0.16), 0.30)), 0.04, ph, IRON_D, IRON_L, IRONM)
    # the pier head beside the arch: a block (the gargoyle's seat on one side, a pair of horns on the other)
    cbox(b, -0.20, 0.23, *sorted((sy * 1.03, sy * 1.335)), CAPZ - 0.01, CAPZ + 0.13, nm, lambda k, j, co: stone(co, 0.05 + 0.06 * k), c=0.016)
    if sy > 0:
        for ix in (-1, 1):
            horn(b, V((ix * 0.09, 1.19, CAPZ + 0.11)), V((ix * 0.35, 0.45, 1.0)), V((0, 0.6, 1.0)), 0.28, 0.058, ph)
        spike(b, V((0, 1.24, CAPZ + 0.10)), V((0, 1.33, CAPZ + 0.36)), 0.045, ph, IRON_D, IRON_L, IRONM)

def build_arch(b):
    core = mix(ST_D, BACK, 0.6)
    for k in range(NSEG):
        a0, a1 = seg_a(k)
        am, nm, cg, hn = seg_mid(k), 'v%d' % k, 'cg%d' % k, 'hn%d' % k
        w = radial(am)
        tone = 0.2 * (rnd(k, 3) - 0.5)
        sector(b, R0 + 0.012, R1 - 0.012, -HD + 0.012, HD - 0.012, a0, a1, nm, core, c=0)
        for i, (x0, x1) in enumerate(((-HD, -0.003), (0.003, HD))):                 # the ring: two blocks deep
            sector(b, R0, R1, x0, x1, a0 + 0.004, a1 - 0.004, nm, lambda k_, j, co, tone=tone + 0.12 * (rnd(k, i) - 0.5): stone(co, tone + (0.12 if j in (1, 2) else 0.0)), c=0.012)
        if k in HORNED:                                              # a pair of ivory horns on the extrados
            for x in (-0.17, 0.17):
                sg = 1 if k < MID else -1
                horn(b, AP(x, R1 - 0.02, am), radial(am - sg * 0.42) + X * (0.20 if x > 0 else -0.20), tangent(am) * sg + w * 0.25, HORNED[k], 0.052, hn)
        if MID - 2 <= k <= MID + 2:                                  # fangs hanging into the opening
            for x in (-0.21, 0.21):
                for da in (-0.26, 0.26):
                    a = am + da * (a1 - a0)
                    spike(b, AP(x, R0 + 0.03, a), AP(x * 0.93, R0 - (0.15 if da * (k - MID + 0.1) < 0 else 0.11), a), 0.036, hn, BONE_D, BONE_L, BONEM, n=5)
        j = k + 1 if k < MID - 1 else k if k > MID + 1 else None    # the joint this stone's cage bones cross: joints 1..4 and 7..10
        if j is not None:
            aj = j * pi / NSEG
            for x in (-0.16, 0.16):                                  # iron spikes at the joint
                spike(b, AP(x, R1 - 0.04, aj), AP(x * 1.15, R1 + 0.21, aj), 0.040, hn, IRON_D, IRON_L, IRONM)
            longbone(b, AP(-HD - 0.03, R1 + 0.03, aj), AP(HD + 0.03, R1 + 0.03, aj), 0.028, cg)   # the rib over the top
        for sx, f in FACES:
            u = X * sx
            t = w.cross(u)
            if k == MID:
                continue
            rune(b, AP(sx * HD, RR, am), u, t, w, 0.060, 0.058, k + (0 if sx > 0 else 4), nm, 'ra%s%d' % (f, min(k, NSEG - 1 - k)))
            x = sx * (HD + 0.028)
            e0 = 0.035 if k not in (0, NSEG - 1) else 0.06
            longbone(b, AP(x, R1 - 0.012, a0 + (0.035 if k else 0.07)), AP(x, R1 - 0.012, a1 - (0.035 if k < NSEG - 1 else 0.07)), 0.031, cg)   # along the outer rim
            longbone(b, AP(x, R0 + 0.022, a0 + (0.045 if k else 0.09)), AP(x, R0 + 0.022, a1 - (0.045 if k < NSEG - 1 else 0.09)), 0.027, cg)   # along the inner rim
            if j is not None:
                x2 = sx * (HD + 0.075)
                longbone(b, AP(x2, R0 - 0.075, aj), AP(x2, R1 + 0.10, aj), 0.030, cg)                                                      # across, at the joint
                b.blob(AP(sx * (HD + 0.055), R1 - 0.012, aj), radial(aj) * 0.048, 0.052, 0.050, cg, clothc, up=u, n=6, k=4, mat=CLOTHM)      # lashed with a strap
    for sx, f in FACES:                                              # the spiked iron crest over the keystone, with the big gem
        u, t, cr_ = X * sx, Y * sx, 'crest' + f
        c = V((sx * HD, 0, 2.10))
        hexplate(b, c, u, t, Z, 0.185, 0.30, 0.0, 0.085, cr_, ironc, IRONM)
        gem(b, V((sx * (HD + 0.085), 0, 2.08)), u, t, Z, 0.062, 0.112, cr_, 'gc' + f)
        for dy, dz, ln in ((-1, 0.45, 0.20), (1, 0.45, 0.20), (-1, 1.6, 0.24), (1, 1.6, 0.24)):
            d = V((sx * 0.25, dy, dz)).normalized()
            p = c + u * 0.045 + Y * dy * 0.13 + Z * (0.17 if dz > 1 else 0.02)
            spike(b, p, p + d * ln, 0.042, cr_, IRON_D, IRON_L, IRONM)

def build_gargoyle(b):
    """A crouching winged stone gargoyle on the left pier head, looking outward."""
    c, f, t, nm, hd, g = GC, GF, GT, 'garg', 'head', GS
    G = lambda fw, sd, up: c + (f * fw + t * sd + Z * up) * g
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.25 + 0.75 * ss(c.z, c.z + 0.5 * g, co.z) * (0.6 + 0.4 * ss(-0.6, 0.8, sin(th))))
    b.tube([G(-0.11, 0, 0.09), G(-0.05, 0, 0.25), G(0.05, 0, 0.40)], [(0.125 * g, 0.110 * g), (0.130 * g, 0.110 * g), (0.145 * g, 0.097 * g)], nm, gcol,
           n=8, up=f, k=5, capk=0.6)                                                             # rump to shoulders
    b.blob(G(0.165, 0, 0.465), (f * 0.10 - Z * 0.015) * g, 0.096 * g, 0.090 * g, hd, gcol, up=Z, n=8, k=5)     # head
    b.tube([G(0.21, 0, 0.445), G(0.305, 0, 0.42)], [(0.064 * g, 0.052 * g), (0.042 * g, 0.034 * g)], hd, gcol, n=6, up=Z, e=2.6, capk=0.5)
    b.tube([G(0.20, 0, 0.405), G(0.285, 0, 0.375)], [(0.042 * g, 0.017 * g), (0.026 * g, 0.011 * g)], hd, lambda t_, th, co: GARG_D, n=6, up=Z, capk=0.5)   # jaw
    for s in (1, -1):
        spike(b, G(0.13, s * 0.055, 0.51), G(0.06, s * 0.15, 0.69), 0.040 * g, hd, GARG_D, GARG)   # ears
        b.blob(G(0.232, s * 0.038, 0.484), f * 0.016 * g, 0.021 * g, 0.019 * g, hd, RUNE_C, n=5, k=3, mat=GLOWM)   # eyes
        b.tube([G(-0.09, s * 0.10, 0.10), G(0.02, s * 0.15, 0.20), G(0.11, s * 0.155, 0.25)], [0.084 * g, 0.080 * g, 0.060 * g], nm, gcol, n=6, k=4, capk=0.7)   # thigh
        b.tube([G(0.11, s * 0.155, 0.25), G(0.09, s * 0.145, 0.04)], [0.052 * g, 0.038 * g], nm, gcol, n=6, capk=0.6)                                       # shin
        b.tube([G(0.06, s * 0.145, 0.025), G(0.21, s * 0.150, 0.022)], [(0.044 * g, 0.026 * g), (0.036 * g, 0.020 * g)], nm, gcol, n=6, up=Z, e=2.5, capk=0.6)   # foot
        b.tube([G(0.06, s * 0.115, 0.385), G(0.15, s * 0.10, 0.22), G(0.215, s * 0.06, 0.05)], [0.048 * g, 0.040 * g, 0.033 * g], nm, gcol, n=6, k=5, capk=0.7)  # arm
        b.blob(G(0.215, s * 0.06, 0.035), f * 0.035 * g, 0.036 * g, 0.032 * g, nm, gcol, up=Z, n=6, k=4)       # fist
        wing(b, 'gw' + ('L' if s > 0 else 'R'), G(-0.03, s * 0.07, 0.37), t * s, (Z - f * 0.30).normalized(), g * (1.0 if s > 0 else 1.15), th=0.016)

def build_bat(b, i, k, sx):
    """A bat perched on the arch with its wings spread along the arch."""
    P_, f, t, w = bat_frame(k, sx)
    nm = 'bat%d' % i
    gcol = lambda t_, th, co: mix(GARG_D, GARG, 0.35 + 0.65 * ss(-0.6, 0.8, sin(th)))
    b.blob(P_ + w * 0.12, w * 0.14, 0.088, 0.078, nm, gcol, up=f, n=8, k=5)                        # body
    hc = P_ + w * 0.275 + f * 0.035
    b.blob(hc, f * 0.072, 0.066, 0.062, nm, gcol, up=w, n=8, k=5)                                  # head
    b.tube([hc + f * 0.045 - w * 0.012, hc + f * 0.115 - w * 0.025], [(0.036, 0.030), (0.020, 0.017)], nm, gcol, n=5, up=w, capk=0.5)
    for s in (1, -1):
        spike(b, hc + t * s * 0.034 + w * 0.025, hc + t * s * 0.080 + w * 0.165 - f * 0.01, 0.034, nm, GARG_D, GARG)    # ears
        b.blob(hc + f * 0.060 + t * s * 0.030 + w * 0.020, f * 0.012, 0.016, 0.015, nm, RUNE_C, n=5, k=3, mat=GLOWM)    # eyes
        spike(b, P_ + t * s * 0.05 + f * 0.04 + w * 0.03, P_ + t * s * 0.06 + f * 0.11 - w * 0.01, 0.022, nm, GARG_D, GARG)   # feet
        wing(b, 'bw%d%s' % (i, 'L' if s > 0 else 'R'), P_ + w * 0.20 + t * s * 0.05 - f * 0.015, t * s, (w - f * 0.22).normalized(), 0.84 if k != MID else 0.76, th=0.017, cols=8)

def vcol(r, th, rim=True):
    """The vortex pattern at radius fraction r: three spiral arms, split into fine strands of several violets on
    near-black, black in the middle, dark at the rim where it meets the still veil."""
    wob = 0.9 * sin(6 * th - 7 * r + 1.0) + 0.5 * sin(9 * th + 11 * r)
    a1 = sin(3 * th - 3 * TW * r + wob)
    a2 = sin(6 * th - 31 * r + 0.8 + 0.6 * sin(3 * th + 6 * r))
    a3 = sin(9 * th - 24 * r + 2.0)
    col = mix(V_K, V_DD, 0.15 + 0.85 * ss(-0.9, 0.0, a1))
    col = mix(col, V_D, ss(-0.25, 0.5, a1) * (0.55 + 0.45 * ss(-0.7, 0.4, a2)))
    col = mix(col, V_M, ss(0.35, 0.95, a1) * (0.25 + 0.75 * ss(-0.2, 0.7, a2)))
    col = mix(col, V_D, 0.5 * ss(0.6, 1.0, a2) * ss(-0.2, -0.9, a1))
    col = mix(col, V_H, 0.75 * ss(0.80, 1.0, a1) * ss(0.2, 1.0, a3) * ss(0.2, 0.45, r))
    if rim:
        col = mix(col, VEIL, ss(0.90, 1.0, r))
    return mix(V_K, col, ss(0.10, 0.36, r))

TW = 7.0            # the lens mesh is twisted by TW radians from middle to rim, so its grid runs along the arms and the strands stay fine
VEIL = mix(V_K, V_DD, 0.55)

def build_vortex(b):
    C = V((0, 0, ZC))
    n, m = 64, 15
    fr = [0.015] + [(i / (m - 1)) ** 0.9 for i in range(1, m)]
    dome = lambda f: 0.045 * (1 - f * f) + 0.012 * ss(0.0, 0.25, f) - 0.012     # a lens with a dimple in the middle
    rows = []
    for side, seq in ((1, fr), (-1, fr[-2::-1])):
        for f in seq:
            rows.append([C + (Y * cos(2 * pi * j / n + TW * f) + Z * sin(2 * pi * j / n + TW * f)) * f * RV + X * side * dome(f) for j in range(n)])
    frs = fr + fr[-2::-1]
    vs = skin(b, rows, 'vortex', lambda i, j, co: vcol(frs[i], 2 * pi * j / n + TW * frs[i]), VORT)
    for row in (vs[0], vs[-1]):
        uv = [(0.02 + 0.015 * cos(2 * pi * j / n), 0.02 + 0.015 * sin(2 * pi * j / n)) for j in range(n)]
        b.charts.append([0.04, 0.04, []])
        b.face(row, uv, VORT, uv)
    for side in (1, -1):                                             # pairs of sparks float in front of each face
        for arm in range(2):
            for i, (rf, th, sz) in enumerate(((0.30, 2.6, 0.011), (0.42, 0.9, 0.008), (0.50, 0.3, 0.014), (0.58, 2.0, 0.008), (0.66, 1.5, 0.011), (0.76, 2.9, 0.013), (0.84, 0.2, 0.009), (0.92, 0.9, 0.011))):
                p = C + (Y * cos(th + arm * pi) + Z * sin(th + arm * pi)) * rf * RV + X * side * (dome(rf) + 0.045)
                b.blob(p, X * sz, sz, sz, 'wisp', V_H, up=Z, n=4, k=3, mat=VORT)
    # the veil: a still dark sheet that fills the rest of the opening, which the turning lens does not reach
    Rv = R0 + 0.02
    zs = [0.03, 0.10, 0.20, 0.34, 0.50, 0.70, 0.92, ZS] + [ZS + Rv * sin(a * D) for a in (14, 28, 42, 55, 67, 78, 86)]
    hw = lambda z: Rv if z <= ZS else sqrt(max(1e-4, Rv ** 2 - (z - ZS) ** 2))
    cols = 11
    rings = []
    for z in zs:
        ys = [hw(z) * (2 * j / (cols - 1) - 1) for j in range(cols)]
        rings.append([V((0.012, y, z)) for y in ys] + [V((-0.012, y, z)) for y in reversed(ys)])
    def veil_col(i, j, co):
        r = hypot(co.y, co.z - ZC) / RV
        th = atan2(co.z - ZC, co.y)
        col = mix(VEIL, mix(V_K, V_D, 0.15 + 0.55 * (0.5 + 0.5 * sin(3 * th - 6 * r + 1.0))), ss(0.98, 1.15, r))
        return mix(col, V_D, 0.5 * ss(0.26, 0.03, co.z))
    loft(b, rings, 'veil', veil_col, VORT)

def build_threshold(b):
    """A spiked bone across each threshold, and the violet light on the flagstones before each face: a flat unpainted
    patch that fades to the paving's own dark tone at its rim."""
    for sx, f in FACES:
        nm = 'thr' + f
        longbone(b, (sx * 0.42, -0.60, 0.125), (sx * 0.42, 0.60, 0.125), 0.042, nm, n=6)
        for y, h in ((-0.40, 0.13), (-0.20, 0.16), (0.0, 0.14), (0.20, 0.16), (0.40, 0.13)):
            spike(b, V((sx * 0.42, y, 0.13)), V((sx * 0.50, y + 0.02, 0.13 + h)), 0.034, nm, BONE_D, BONE_L, BONEM, n=5)
        fr, n = [0.05, 0.22, 0.40, 0.58, 0.76, 0.90, 1.0], 14
        rows = [[V((sx * (0.70 + 0.34 * k * cos(2 * pi * j / n)), 0.50 * k * sin(2 * pi * j / n) * (1.0 - 0.2 * cos(2 * pi * j / n)), 0.0885)) for j in range(n)] for k in fr]
        vs = skin(b, rows, 'spill' + f, lambda i, j, co: mix(mix(V_D, V_DD, ss(0.0, 0.5, fr[i])), SPILL_RIM, ss(0.2, 1.0, fr[i]) ** 0.8), VORT)
        uv = [(0.02 + 0.015 * cos(2 * pi * j / n), 0.02 + 0.015 * sin(2 * pi * j / n)) for j in range(n)]
        b.charts.append([0.04, 0.04, []])
        b.face(vs[0], uv, VORT, uv)

SPILL_RIM = mix((0, 0, 0), mix(PAVE_D, PAVE, 0.6), 0.77)

STATIC = ('base', 'pave')
RAW = [0.0, 0.0, 0.0, 0, set()]                               # the largest |x|, |y| and the lowest z before clamping; clamped vertices

def build(b):
    vert = b.vert
    def placed(co, color, bone_, t):                 # turn the gate; nothing below the ground or outside the footprint
        if bone_ not in STATIC:
            co = RYAW @ co
        RAW[0], RAW[1], RAW[2] = max(RAW[0], abs(co.x)), max(RAW[1], abs(co.y)), min(RAW[2], co.z)
        if abs(co.x) > 1.5 or abs(co.y) > 1.5 or co.z < 0:
            RAW[3] += 1
            RAW[4].add(bone_)
        return vert(V((max(-1.5, min(1.5, co.x)), max(-1.5, min(1.5, co.y)), max(0.0, co.z))), color, bone_, t)
    b.vert = placed
    build_base(b)
    for sy, s in SIDES2:
        build_pier(b, sy, s)
    build_arch(b)
    build_gargoyle(b)
    for i, (k, sx) in enumerate(BATS):
        build_bat(b, i, k, sx)
    build_vortex(b)
    build_threshold(b)
    print('UNIT raw extents |x| %.3f |y| %.3f zmin %.3f, clamped vertices %d %s' % (*RAW[:4], sorted(RAW[4])), flush=True)

# ------------------------------------------------------------------ clips
SIDES = ('L', 'R')
NB = range(len(BATS))
VN, CGN, HNN = (['%s%d' % (p, k) for k in range(NSEG)] for p in ('v', 'cg', 'hn'))
RUNES = [(f, ['ra%s%d' % (f, i) for i in range(MID)]) for f in 'FB']
GEMS = [p + f for f in 'FB' for p in ('gf', 'gp', 'gc')]
ALL = (['pave', 'veil', 'vortex', 'wisp', 'garg', 'head', 'gwL', 'gwR'] + [p + s for p in ('foot', 'pier', 'pbn', 'ph', 'psk') for s in SIDES]
       + VN + CGN + HNN + [n for _, ns in RUNES for n in ns] + GEMS + [p + f for p in ('crest', 'thr', 'spill') for f in 'FB']
       + ['bat%d' % i for i in NB] + ['bw%d%s' % (i, s) for i in NB for s in SIDES])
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
    fk['wisp'] = (axis_rot(-pi * f / IDLE, AX), (0, 0, 0))                      # pairs of sparks: half a turn per loop
    sc['wisp'] = uni(1 + 0.03 * sin(2 * w))
    for n, ph in (('spillF', 0.0), ('spillB', 1.5)):
        k = 1 + 0.06 * sin(w + ph) + 0.025 * sin(3 * w + ph)
        sc[n] = (k, 1.0, k)
    for i, n in enumerate(GEMS):                                               # gems pulse
        sc[n] = (1.0, 1 + 0.45 * sin(w + 1.1 * (i % 3) + 0.6 * (i // 3)), 1.0)
    sc['garg'] = uni(1 + 0.014 * sin(w))
    fk['head'] = (Rz(7 * D * sin(w)) @ axis_rot(3 * D * sin(2 * w), W(GT)), (0, 0, 0))
    for sgn, nm in ((1, 'L'), (-1, 'R')):
        fk['gw' + nm] = (axis_rot(sgn * 6 * D * sin(w + 0.4), W(GF)), (0, 0, 0))
    for i, (k, sx) in enumerate(BATS):                                         # the bats shift their wings
        for sgn, nm in ((1, 'L'), (-1, 'R')):
            a = 9 * D * sin(w + 2.1 * i) + 4 * D * sin(2 * w + 1.3 * i + sgn)
            fk['bw%d%s' % (i, nm)] = (axis_rot(sgn * sx * a, AX), (0, 0, 0))
        sc['bat%d' % i] = uni(1 + 0.02 * sin(w + 2.1 * i + 0.8))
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

def thrust(fk, sc, n, f, t0):
    """A part that shoots out along its bone."""
    if f < t0:
        hide(fk, sc, n)
    else:
        sc[n] = (1.0, curve([(t0, 0.01, 's'), (t0 + 4, 1.18, 'o'), (t0 + 6, 1.0, 's')], f), 1.0)

def light(fk, sc, n, f, t0):
    if f < t0:
        hide(fk, sc, n)
    else:
        sc[n] = (1.0, curve([(t0, 0.01, 's'), (t0 + 3, 1.0, 's')], f), 1.0)

def land(fk, sc, n, f, t0, wings, ax, sx=1):
    """A creature that drops onto its perch with beating wings."""
    if f < t0:
        hide(fk, sc, n)
        return
    h = curve([(t0, 0.75, 's'), (t0 + 7, 0.0, 'o')], f)
    fk[n] = (I4, (0, 0, h))
    sc[n] = uni(curve([(t0, 0.25, 's'), (t0 + 4, 1.0, 'o')], f))
    beat = curve([(t0, 1.0, 's'), (t0 + 8, 0.0, 'o')], f) * sin((f - t0) * 1.9)
    for sgn, nm in ((1, wings[0]), (-1, wings[1])):
        fk[nm] = (axis_rot(sgn * sx * 38 * D * beat, ax), (0, 0, 0))

def construct(f):
    fk, sc = rest()
    rise(fk, sc, 'pave', f, 1, 7)
    for i, s in enumerate(SIDES):
        rise(fk, sc, 'foot' + s, f, 4 + 2 * i, 8)
        rise(fk, sc, 'pier' + s, f, 9 + 2 * i, 12)
        pop(fk, sc, 'pbn' + s, f, 33 + 3 * i, 6, 1.06)
        thrust(fk, sc, 'ph' + s, f, 46 + 2 * i)
        pop(fk, sc, 'psk' + s, f, 52 + 2 * i, 6, 1.15)
    for k in range(NSEG):                                            # arch stones in pairs, meeting at the keystone
        i = min(k, NSEG - 1 - k)
        pop(fk, sc, VN[k], f, 20 + 3 * i + (1 if k > MID else 0), 5, 1.06)
        pop(fk, sc, CGN[k], f, 37 + 2 * i + (1 if k > MID else 0), 5, 1.10)      # the cage bones lash on one by one
        thrust(fk, sc, HNN[k], f, 48 + i + (0.5 if k > MID else 0))
    for j, fc in enumerate('FB'):
        pop(fk, sc, 'thr' + fc, f, 44 + 2 * j, 6, 1.06)
        pop(fk, sc, 'crest' + fc, f, 55 + j, 6, 1.10)
        for p, t0 in (('gf', 58), ('gp', 60), ('gc', 62)):
            light(fk, sc, p + fc, f, t0 + 0.8 * j)
    land(fk, sc, 'garg', f, 54, ('gwL', 'gwR'), W(GF))
    for i, (k, sx) in enumerate(BATS):
        land(fk, sc, 'bat%d' % i, f, 56 + 2 * i, ('bw%dL' % i, 'bw%dR' % i), AX, sx)
    for f_, names in RUNES:                                          # runes light from the springing to the crown
        for i, n in enumerate(names):
            light(fk, sc, n, f, 60 + 1.4 * i + (0.7 if f_ == 'B' else 0))
    pop(fk, sc, 'veil', f, 62, 7, 1.0)
    pop(fk, sc, 'vortex', f, 63, 9, 1.0)                             # the vortex tears open from its middle, spinning down to rest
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

# ------------------------------------------------------------------ paint views: the gate is turned, so the flanks differ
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

# Flow paints red and violet glow onto the stone round the gems, the runes and the vortex; those surfaces are bare at the
# start of Construct, so every strongly red or violet texel of the stone, bone and iron (not the straps) is turned grey
# after the bake.
_bake = buildingkit.unitkit.bake_atlas
PAVE_DARKEN = 0.68

def bake_atlas(ob, R=2048):
    _bake(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw
    path = os.path.join(HERE, 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for p in ob.data.polygons:
        if p.material_index in (STONE, IRONM, BONEM):
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    a = np.asarray(im).astype(np.float32)
    r, g, b_ = a[..., 0], a[..., 1], a[..., 2]
    tint = (np.asarray(mask) > 0) & ((r > 1.35 * g + 10) | (b_ > 1.30 * g + 10))
    v = g + 0.12 * np.maximum(np.maximum(r, b_) - g, 0) + 4
    for c, k in ((0, 1.0), (1, 1.0), (2, 1.06)):
        a[..., c] = np.where(tint, np.clip(v * k, 0, 255), a[..., c])
    # the top view paints the paving mid-grey: bring it down to the near-black of the stone
    pm = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(pm)
    pave = ob.vertex_groups['pave'].index
    for p in ob.data.polygons:
        if ob.data.vertices[p.vertices[0]].groups[0].group == pave:
            dr.polygon([(uv[l].uv.x * im.width, (1 - uv[l].uv.y) * im.height) for l in p.loop_indices], fill=255, outline=255)
    pm = np.asarray(pm) > 0
    a[pm] *= PAVE_DARKEN
    print('PAINT paving mean sRGB', [round(float(x), 1) for x in a[pm].mean(axis=0)], flush=True)
    Image.fromarray(a.astype(np.uint8)).save(path)
    print('PAINT greyed', int(tint.sum()), 'red or violet texels on stone, bone and iron', flush=True)

buildingkit.unitkit.bake_atlas = bake_atlas

NOTE = ('The stone and the iron are near-black charcoal and must stay as dark as rendered, never pale or mid-grey; the bones, horns and skulls are pale ivory. '
        'The arch opening is filled with a swirl of violet and black that glows exactly as rendered: keep that fill as it is, paint nothing over it, '
        'and keep the red rune marks, the red diamond gems and the dim violet patch on the ground as rendered; paint no red or violet glow and no light halos onto the stone, the bones or the paving around them. '
        'Keep every block, bone, horn, spike, skull, strap, gargoyle, bat and wing exactly where the render shows it; add no parts, no ground, no banners. ')
TOP_NOTE = ('Seen from above the gate stands turned on a square slab of flagstones that fills the whole square of the render: paint that slab too, right up to its '
            'four straight edges. The paving and the top of the stone arch are near-black charcoal stone, as dark as rendered, with thin darker joints; do not make them pale or mid-grey. ')
UNIT = dict(
    slug='shadow_maw',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/shadow_maw_idle.png',
    describe='a gothic vampire gate of bone standing free on a square of dark flagstones: two heavy piers of near-black charcoal stone on sloped, splayed feet, each face with a dark iron panel carrying red diamond gems and a pale skull at the pier head, long pale bones lashed to the piers with dark red straps and curved ivory horns jutting outward; a round arch of near-black voussoirs with small glowing red runes, caged by long pale bones along and across it that are tied with dark red straps, with ivory horns and dark iron spikes bristling outward, ivory fangs hanging into the opening and a spiked dark iron crest with a big red gem over the keystone; a dark grey stone gargoyle crouching on one pier head and dark grey bats with spread wings perched on top of the arch; the arch opening is filled with a glowing swirl of violet and black',
    paint_style='hand-painted dark gothic fantasy look: near-black charcoal stone blocks with clear mortar joints, chipped lighter grey edges and cracks; dark worn iron plates and spikes with dull grey edge highlights; aged pale ivory bones, horns and skulls with dark eye sockets, fine cracks and brown shading at the joints; dark crimson leather straps; slightly lighter grey gargoyle and bats with ribs, claws and leathery wing membranes; near-black cracked flagstones on the ground. Very dark values with strong contrast. Matte stone, iron with only a little sheen, no bright greys.',
    paint_notes={'side': NOTE, 'front': NOTE, 'back': NOTE, 'top': TOP_NOTE + NOTE},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
