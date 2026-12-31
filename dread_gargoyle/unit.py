"""Dread Gargoyle (dread_gargoyle, Nocturne Coven): a hovering horned gargoyle of black stone in dark iron armour with
wide ribbed bat wings; it rears and spits Petrifying Spit. Run: ../kit/unit.sh dread_gargoyle nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
GLOWC = L(0.92, 0.10, 0.07)
MATS = [
    dict(name='Stone', rough=0.62, coat=0.08),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glow', color=GLOWC, emit=0.7, rough=0.3),
    dict(name='Membrane', rough=0.72, coat=0.05),
    dict(name='Armour', rough=0.5, coat=0.1, metallic=0.25),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.4, coat=0.3, tile=0.35),
    dict(name='Bone', rough=0.55, coat=0.1),
]
STONEM, CLOTHM, GLOWM, MEMBM, ARMM, HORNM, BONEM = range(7)

STONE = L(0.39, 0.39, 0.44); STONE_L = L(0.60, 0.60, 0.66); STONE_D = L(0.25, 0.25, 0.29); CRACK = L(0.14, 0.14, 0.17)
ARM = L(0.27, 0.26, 0.27); ARM_D = L(0.17, 0.165, 0.17); STEEL = L(0.70, 0.69, 0.68)
RED = L(0.62, 0.13, 0.13); RED_D = L(0.38, 0.07, 0.08)
LEATH = L(0.40, 0.24, 0.15); LEATH_D = L(0.22, 0.13, 0.09)
BONE = L(0.90, 0.83, 0.62); BONE_D = L(0.55, 0.47, 0.32)
HORNC = L(0.74, 0.66, 0.50); HORN_D = L(0.22, 0.19, 0.17)
MEMB = L(0.36, 0.33, 0.34); MEMB_D = L(0.23, 0.21, 0.22); MEMB_R = L(0.42, 0.29, 0.27)   # charcoal with a brown-red cast
WBONE = L(0.23, 0.23, 0.26); WBONE_L = L(0.41, 0.41, 0.46)
MOUTH = L(0.30, 0.03, 0.04)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

# ------------------------------------------------------------------ bulk: every body part is built in the old slim
# coordinates and passes through a transform on the way into the mesh (and its bones likewise): G widens and deepens
# the whole body, about(c, k) also enlarges a part (head, forearm, shin, pauldron) about its joint c.
SX, SY, ZUP = 1.30, 1.18, 0.22        # ZUP lifts the whole unit to its hover height

def G(p):
    p = V(p)
    return V((p.x * SX, p.y * SY, p.z + ZUP))

def about(c, k):
    c = V(c)
    return lambda p: G(c + (V(p) - c) * k)

def ident(p):
    return V(p)

_xf = [G]

def bone(name, head, tail, parent, s=1):
    unitkit.bone(name, _xf[0](head), _xf[0](tail), parent, s)

# Paint reference without wings: from the side the wings are an edge-on streak that makes Flow redraw the whole view,
# so after the normal references the 'side' one is rendered again with the wings masked out.
_refviews = unitkit.render_refviews

def _refviews_side_nowing(ob, cam):
    _refviews(ob, cam)
    keep = dict(unitkit.VIEWS)
    vg = ob.vertex_groups.new(name='paint_wings')
    idx = {g.index for g in ob.vertex_groups if g.name.startswith('wing')}
    vg.add([v.index for v in ob.data.vertices if any(g.group in idx for g in v.groups)], 1.0, 'REPLACE')
    m = ob.modifiers.new('HideWings', 'MASK')
    m.vertex_group, m.invert_vertex_group = 'paint_wings', True
    unitkit.VIEWS.clear(); unitkit.VIEWS['side'] = keep['side']
    _refviews(ob, cam)
    unitkit.VIEWS.clear(); unitkit.VIEWS.update(keep)
    unitkit.strip([os.path.join(unitkit.OUT, 'paint', 'ref_%s.png' % n) for n in keep], os.path.join(unitkit.OUT, 'paint', 'refs.jpg'), 800, 2)
unitkit.render_refviews = _refviews_side_nowing

def perp(v, a):
    v, a = V(v), V(a).normalized()
    return (v - a * v.dot(a)).normalized()

def veins(co):
    """0 on a crack line, 1 away from it: a cheap marbling of the stone."""
    v = abs(sin(co.x * 13 + 2.5 * sin(co.z * 8 + co.y * 6)) * sin(co.y * 11 + 2.0 * sin(co.x * 7 - co.z * 9)))
    return ss(0.0, 0.10, v)

def stone(lo=0.2, hi=0.85, tint=None):
    """Black stone: lighter where the tube's `up` side is, with dark crack lines."""
    def f(t, th, co):
        c = mix(STONE_D, mix(STONE, STONE_L, 0.5), lo + (hi - lo) * ss(-0.7, 0.9, sin(th)))
        if tint is not None:
            c = mix(c, tint, 0.25)
        return mix(CRACK, c, 0.35 + 0.65 * veins(co))
    return f

def plate(e0=0.70, ends=0.0, base=ARM, side=1.0):
    """Dark iron with a worn steel rim along both side edges (and the ends when `ends` > 0)."""
    def f(t, th, co):
        r = side * ss(e0, 0.93, abs(cos(th)))      # side=0 for boxy plates whose side faces are panels too
        if ends:
            r = max(r, ss(1 - ends, 1 - ends * 0.4, t), ss(ends, ends * 0.4, t))
        c = mix(ARM_D, base, 0.55 + 0.45 * sin(co.z * 23 + co.x * 17) * sin(co.y * 19 + co.x * 5))
        c = mix(c, STEEL, 0.22 * ss(0.3, 1.0, sin(th)))
        c = mix(c, STEEL, 0.85 * ss(0.80, 0.97, abs(sin(2 * th))))      # the four corner edges of a boxy plate
        return mix(c, STEEL, r)
    return f

def cloth(t, th, co):
    return mix(mix(RED, RED_D, 0.55 * sin(co.y * 40 + co.x * 9) ** 2), RED_D, 0.6 * ss(0.6, 1.0, t))

PA_E = 5.0

def ell(c, half, a, bb, up, x, y, z):
    """Surface point and normal of the ellipsoid drawn by b.blob(c, half, a, bb, up=up), in direction (x, y, z) =
    (along half, across, along up)."""
    c, half = V(c), V(half)
    tg = half.normalized()
    nrm = perp(up, tg)
    side = tg.cross(nrm)
    v = V((x, y, z)).normalized()
    sr, th = sqrt(max(0.0, 1 - v.x * v.x)), atan2(v.z, v.y)
    q = lambda w: copysign(abs(w) ** (2 / PA_E), w)       # the blob's boxy cross-section
    p = c + half * v.x + side * a * sr * q(cos(th)) + nrm * bb * sr * q(sin(th))
    n = (tg * v.x / half.length + side * v.y / a + nrm * v.z / bb).normalized()
    return p, n

def disc(b, c, n, r, thick, bone_, color, mat=ARMM, e=2.0):
    n = V(n).normalized()
    b.blob(c, n.orthogonal().normalized() * r, r, thick, bone_, color, up=n, n=12, k=8, mat=mat, e=e)

RUNES = [[[(-0.9, 0.7), (0.0, 0.1), (0.9, 0.8)], [(0.0, 0.1), (-0.1, -0.9)]],
         [[(-0.8, 0.8), (-0.8, -0.7), (0.5, -0.8)], [(0.2, 0.9), (0.8, 0.1), (0.2, -0.2)]],
         [[(-0.8, -0.8), (0.8, 0.8)], [(-0.8, 0.8), (0.8, -0.8)]],
         [[(-0.9, 0.5), (-0.2, 0.9), (0.3, 0.1), (0.9, 0.4)], [(-0.5, -0.8), (0.6, -0.6)]]]

def rune(b, c, n, sz, bone_, kind=0, w=0.007):
    """Angular glowing strokes lying on a surface with normal n."""
    c, n = V(c), V(n).normalized()
    u = perp(Z if abs(n.z) < 0.9 else X, n)
    r = u.cross(n)
    for pl in RUNES[kind % len(RUNES)]:
        b.tube([c + n * w * 0.3 + r * x * sz + u * y * sz for x, y in pl], [w] * len(pl), bone_, GLOWC, n=5, mat=GLOWM, capk=1.0)

def skull(b, c, n, r, bone_, up=Z, horns=False):
    """A small bone skull facing n."""
    c, n = V(c), V(n).normalized()
    u = perp(up, n)
    sd = u.cross(n)
    col = lambda t, th, co: mix(BONE_D, BONE, ss(-0.4, 0.7, sin(th)))
    b.blob(c + u * r * 0.18, n * r * 0.95, r, r * 0.95, bone_, col, up=u, n=10, k=7, mat=BONEM)
    b.blob(c - u * r * 0.62 + n * r * 0.38, u * r * 0.45, r * 0.6, r * 0.42, bone_, col, up=n, n=8, k=6, mat=BONEM, e=3.0)
    for sg in (1, -1):
        b.blob(c + n * r * 0.80 + sd * sg * r * 0.40 + u * r * 0.10, n * r * 0.22, r * 0.27, r * 0.25, bone_, CRACK, up=u, n=7, k=5, mat=BONEM)
        if horns:
            p = c + sd * sg * r * 0.8 + u * r * 0.55
            b.spine(p, p + sd * sg * r * 0.9 + u * r * 0.9, r * 0.3, bone_, c0=BONE_D, c1=BONE, mat=BONEM)
    b.blob(c + n * r * 0.88 - u * r * 0.22, u * r * 0.14, r * 0.10, r * 0.12, bone_, CRACK, up=n, n=6, k=4, mat=BONEM)

def sheet(b, P, k, m, wf, cf, mat, th=0.02, size=(1.0, 1.0)):
    """A two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) -> colour
    with face +1 / -1 for the two sides and 0 for the edges."""
    b.charts.append([2 * size[0], size[1], []])
    rows = []
    for i in range(k + 1):
        t = i / k
        ring = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            p = P(u, t)
            if off:
                n = (P(min(u + .01, 1), t) - P(max(u - .01, 0), t)).cross(P(u, min(t + .01, 1)) - P(u, max(t - .01, 0)))
                if n.length > 1e-9:
                    p = p + n.normalized() * th * off
            w = wf(u, t)
            ring.append(b.vert(p, cf(u, t, off), w if isinstance(w, str) else (lambda t_, co_, w=w: w), t))
        rows.append(ring)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [(jj / (2 * m) * 2 * size[0], ii / k * size[1]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, mat, uv)

def along(curve_, t):
    x = max(0.0, min(1.0, t)) * (len(curve_) - 1)
    i = min(int(x), len(curve_) - 2)
    return curve_[i].lerp(curve_[i + 1], x - i)

# ------------------------------------------------------------------ torso
def tw(t, co):
    a, c = ss(1.40, 1.56, co.z), ss(1.66, 1.82, co.z)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def cw(t, co):
    w = ss(1.16, 0.98, co.z)
    return [('cloth1', 1 - w), ('cloth2', w)]

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.30), (0.02, 0, 1.50), 'root')
    bone('spine', (0.02, 0, 1.50), (0.06, 0, 1.75), 'pelvis')
    bone('chest', (0.06, 0, 1.75), (0.12, 0, 2.08), 'spine')
    bone('cloth1', (0.25, 0, 1.34), (0.27, 0, 1.08), 'pelvis')
    bone('cloth2', (0.27, 0, 1.08), (0.26, 0, 0.80), 'cloth1')

    def tcol(t, th, co):
        c = stone(0.15, 0.9)(t, th, co)
        # abdominal furrows on the front
        ab = ss(0.3, 1.0, sin(th)) * ss(1.40, 1.48, co.z) * ss(1.74, 1.66, co.z)
        return mix(c, CRACK, 0.6 * ab * max(ss(0.80, 1.0, abs(sin((co.z - 1.44) * pi / 0.11))), ss(0.03, 0.0, abs(co.y))))
    b.tube([(-0.03, 0, 1.20), (0.0, 0, 1.34), (0.02, 0, 1.52), (0.05, 0, 1.72), (0.09, 0, 1.92), (0.12, 0, 2.07)],
           [(0.23, 0.16), (0.30, 0.21), (0.285, 0.185), (0.37, 0.235), (0.45, 0.265), (0.33, 0.21)], tw, tcol,
           up=X, k=22, n=22, e=2.8, mat=STONEM, capk=0.5)
    for s in (1, -1):
        b.side = s
        # pectorals under the breastplate and shoulder muscles toward the neck
        b.blob((0.25, 0.19, 1.80), (0.0, 0.17, 0.02), 0.14, 0.11, 'chest', stone(0.3, 0.9), up=X, n=12, mat=STONEM)
        b.blob((0.08, 0.27, 2.08), (0.0, 0.22, -0.04), 0.19, 0.13, 'chest', stone(0.3, 0.8), n=12, mat=STONEM)
        b.blob((-0.12, 0.21, 1.86), (0.0, 0.05, 0.22), 0.19, 0.11, 'chest', stone(0.2, 0.6), up=-X, n=10, mat=STONEM)
    b.side = 1
    # spines down the upper back
    for z, ln in ((2.10, 0.20), (1.96, 0.17), (1.80, 0.14), (1.64, 0.11)):
        x = -0.15 - 0.05 * ss(2.1, 1.8, z) + 0.06 * ss(1.8, 1.6, z)
        b.spine((x + 0.04, 0, z), (x - ln * 0.9, 0, z + ln * 0.55), 0.05, 'chest' if z > 1.7 else 'spine', c0=STONE_D, c1=HORNC, mat=HORNM)
    # breastplate: a wide rimmed plate wrapping the upper chest, a keel ridge, runes
    BP = [V((0.315, 0, 2.08)), V((0.36, 0, 1.94)), V((0.355, 0, 1.79)), V((0.31, 0, 1.62))]
    b.tube(BP, [(0.31, 0.05), (0.42, 0.06), (0.36, 0.06), (0.10, 0.04)], 'chest', plate(0.80, 0.12), up=X, k=13, n=24, e=6.0,
           bend=-0.36, mat=ARMM, capk=1.0)
    b.tube([BP[0] + X * 0.035, BP[1] + X * 0.045, BP[2] + X * 0.045, BP[3] + X * 0.02], [(0.035, 0.02), (0.05, 0.025), (0.04, 0.025), (0.012, 0.01)],
           'chest', lambda t, th, co: mix(ARM, STEEL, 0.75), up=X, k=9, n=8, e=2.6, mat=ARMM)
    for s in (1, -1):
        b.side = s
        rune(b, (0.422, 0.16, 1.90), (1, 0.12, 0.05), 0.052, 'chest', 0 if s > 0 else 1)
        rune(b, (0.416, 0.13, 1.77), (1, 0.1, -0.1), 0.042, 'chest', 3 if s > 0 else 2)
        # strap from the breastplate over the shoulder, a round skull medallion on it, a red ribbon below
        b.tube([(0.32, 0.27, 1.84), (0.33, 0.32, 1.98), (0.23, 0.32, 2.17), (0.02, 0.31, 2.23), (-0.18, 0.27, 2.07)],
               [(0.06, 0.02)] * 5, 'chest', plate(0.6), up=(0.6, 0.4, 0.7), k=13, n=8, e=5.0, mat=ARMM)
        mc, mn = V((0.375, 0.37, 1.875)), V((1, 0.45, 0.0)).normalized()
        disc(b, mc, mn, 0.095, 0.03, 'chest', plate(0.55), e=2.2)
        disc(b, mc + mn * 0.014, mn, 0.07, 0.024, 'chest', ARM_D)
        skull(b, mc + mn * 0.034 + Z * 0.008, mn, 0.044, 'chest')
        rp = mc - Z * 0.07 + mn * 0.01
        b.tube([rp, rp - Z * 0.11 + mn * 0.01, rp - Z * 0.22 + V((0, 0.01, 0))], [(0.032, 0.008), (0.03, 0.008), (0.012, 0.006)], 'chest',
               cloth, up=mn, k=7, n=6, mat=CLOTHM, capk=2.0)
    b.side = 1
    # belt, studs, the horned skull buckle, the pointed plate and the tattered red cloth below it
    b.tube([(0.0, 0, 1.345), (0.005, 0, 1.39), (0.01, 0, 1.435)], [(0.315, 0.228), (0.32, 0.233), (0.305, 0.218)], 'pelvis',
           lambda t, th, co: mix(mix(RED_D, RED, 0.5 + 0.5 * sin(th * 3)), LEATH, max(ss(0.75, 0.95, t), ss(0.25, 0.05, t))),
           up=X, n=22, e=2.4, mat=CLOTHM, capk=0.1)
    for i in range(10):
        th = 2 * pi * (i + 0.5) / 10
        if abs(th - pi / 2) < 0.5:
            continue
        cx, sy = cos(th), sin(th)
        p = V((0.005 + copysign(abs(sy) ** (2 / 2.4), sy) * 0.238, copysign(abs(cx) ** (2 / 2.4), cx) * 0.325, 1.39))
        disc(b, p, V((sy * 1.2, cx, 0)), 0.024, 0.014, 'pelvis', STEEL)
    disc(b, (0.248, 0, 1.385), X, 0.12, 0.028, 'pelvis', plate(0.5), e=5.0)
    skull(b, (0.278, 0, 1.39), (1, 0, 0.08), 0.078, 'pelvis', horns=True)
    b.tube([(0.24, 0, 1.33), (0.275, 0, 1.18), (0.275, 0, 1.00), (0.265, 0, 0.86), (0.25, 0, 0.74)],
           [(0.16, 0.014), (0.18, 0.014), (0.17, 0.014), (0.14, 0.012), (0.07, 0.008)], cw, cloth, up=X, k=17, n=12, e=2.2,
           mat=CLOTHM, capk=2.0, mod=lambda t, th: 1 + 0.22 * ss(0.6, 1.0, t) * sin(th * 5) * abs(cos(th)))
    b.tube([(0.262, 0, 1.31), (0.30, 0, 1.19), (0.30, 0, 1.06), (0.29, 0, 0.95)], [(0.10, 0.024), (0.12, 0.026), (0.09, 0.024), (0.006, 0.006)],
           cw, plate(0.6), up=X, k=11, n=12, e=5.0, mat=ARMM, capk=1.5)
    rune(b, (0.327, 0, 1.15), X, 0.036, 'cloth1', 2)
    # rear cloth
    b.tube([(-0.20, 0, 1.33), (-0.25, 0, 1.15), (-0.26, 0, 0.98), (-0.24, 0, 0.84)], [(0.18, 0.012), (0.19, 0.012), (0.16, 0.01), (0.07, 0.008)],
           'pelvis', cloth, up=-X, k=11, n=10, mat=CLOTHM, capk=2.0, mod=lambda t, th: 1 + 0.2 * ss(0.6, 1.0, t) * sin(th * 5) * abs(cos(th)))

# ------------------------------------------------------------------ head
HC = V((0.36, 0, 2.27))
FD = V((0.95, 0, -0.30)).normalized()       # from the back of the skull to the snout
HU = V((-FD.z, 0, FD.x))                    # crown side
JP, JT = HC + FD * 0.03 - HU * 0.085, HC + FD * 0.27 - HU * 0.215     # jaw hinge and chin (the jaw hangs open at rest)
MAW = HC + FD * 0.26 - HU * 0.10

NB = V((0.14, 0, 2.08))      # neck base: the head is enlarged about it
HEADK = 1.30

def build_head(b):
    b.side = 1
    _xf[0] = about(NB, HEADK)
    bone('neck', (0.14, 0, 2.08), (0.30, 0, 2.18), 'chest')
    bone('head', (0.30, 0, 2.18), HC + FD * 0.30, 'neck')
    bone('jaw', JP, JT, 'head')
    b.tube([(0.10, 0, 2.02), (0.22, 0, 2.12), HC - FD * 0.10], [(0.17, 0.15), (0.15, 0.14), (0.13, 0.13)], 'neck', stone(0.2, 0.8),
           up=HU, k=7, n=14, mat=STONEM)
    b.tube([HC - FD * 0.20, HC - FD * 0.07, HC + FD * 0.08, HC + FD * 0.20, HC + FD * 0.31 - HU * 0.01],
           [(0.11, 0.11), (0.165, 0.15), (0.15, 0.125), (0.105, 0.085), (0.075, 0.055)], 'head', stone(0.1, 0.95),
           up=HU, k=15, n=18, e=2.3, mat=STONEM)
    # heavy brow, nose ridge and nostril bulge, cheek plates
    b.blob(HC + FD * 0.115 + HU * 0.118, Y * 0.135, 0.05, 0.035, 'head', stone(0.5, 1.0), up=HU, n=10, mat=STONEM, e=2.6)
    b.tube([HC + FD * 0.11 + HU * 0.13, HC + FD * 0.22 + HU * 0.085, HC + FD * 0.315 + HU * 0.04], [(0.035, 0.025), (0.03, 0.022), (0.045, 0.028)],
           'head', stone(0.5, 1.0), up=HU, k=7, n=8, mat=STONEM)
    # roof of the mouth and tongue
    b.blob(HC + FD * 0.17 - HU * 0.085, FD * 0.12, 0.07, 0.03, 'head', MOUTH, up=HU, n=8, mat=CLOTHM)
    # lower jaw with a chin spike
    b.tube([JP - FD * 0.02, JP.lerp(JT, 0.5) - HU * 0.01, JT], [(0.115, 0.04), (0.09, 0.04), (0.055, 0.035)], 'jaw', stone(0.2, 0.8),
           up=HU, k=9, n=12, e=2.4, mat=STONEM)
    b.blob(JP.lerp(JT, 0.55) + HU * 0.03, (JT - JP) * 0.35, 0.05, 0.015, 'jaw', mix(MOUTH, RED, 0.3), up=HU, n=8, mat=CLOTHM)
    b.spine(JT - HU * 0.01, JT + FD * 0.03 - HU * 0.13, 0.035, 'jaw', c0=STONE_D, c1=STONE_L, mat=STONEM)
    # crest spikes over the crown and down the neck
    for t, ln in ((0.10, 0.10), (-0.02, 0.13), (-0.14, 0.12), (-0.25, 0.10)):
        p = HC + FD * t + HU * (0.14 if t > -0.2 else 0.11)
        b.spine(p, p + HU * ln - FD * ln * 0.7, 0.035, 'head', c0=STONE_D, c1=STONE_L, mat=STONEM)
    for s in (1, -1):
        b.side = s
        # glowing eyes deep under the brow
        e = HC + FD * 0.150 + HU * 0.070 + Y * 0.078
        b.blob(e, (FD * 0.5 + Y * 0.9).normalized() * 0.036, 0.022, 0.02, 'head', GLOWC, up=HU, n=8, k=6, mat=GLOWM)
        b.blob(e - FD * 0.02 - HU * 0.006, (FD * 0.5 + Y * 0.9).normalized() * 0.05, 0.035, 0.03, 'head', CRACK, up=HU, n=8, k=6, mat=STONEM)
        b.blob(HC + FD * 0.10 - HU * 0.01 + Y * 0.13, FD * 0.09, 0.045, 0.06, 'head', stone(0.3, 0.9), up=HU, n=8, mat=STONEM)
        # fangs: upper row from the snout, lower row from the jaw
        for t, y, ln in ((0.29, 0.035, 0.085), (0.25, 0.062, 0.05), (0.20, 0.075, 0.04), (0.15, 0.085, 0.035)):
            p = HC + FD * t - HU * 0.045 + Y * y
            b.spine(p, p - HU * ln + FD * 0.01, 0.017 + ln * 0.09, 'head', c0=BONE_D, c1=BONE, mat=BONEM)
        for t, y, ln in ((0.93, 0.03, 0.075), (0.72, 0.052, 0.045), (0.50, 0.068, 0.035)):
            p = JP.lerp(JT, t) + HU * 0.025 + Y * y
            b.spine(p, p + HU * ln + FD * 0.005, 0.016 + ln * 0.09, 'jaw', c0=BONE_D, c1=BONE, mat=BONEM)
        # pointed ear swept back and out
        eb = HC - FD * 0.03 + HU * 0.04 + Y * 0.145
        b.tube([eb, eb + V((-0.09, 0.10, 0.05)), eb + V((-0.22, 0.17, 0.12))], [(0.045, 0.02), (0.06, 0.015), (0.006, 0.005)], 'head',
               lambda t, th, co: mix(STONE_D, STONE, ss(0.3, 0.9, abs(cos(th)))), up=(0.3, 0.6, -0.4), k=9, n=8, mat=STONEM, capk=2.0)
        # great ridged horn: out and up from the temple, the tip curling in and forward
        hb = HC - FD * 0.02 + HU * 0.125 + Y * 0.095
        HP = [hb - HU * 0.03, hb + V((-0.04, 0.10, 0.11)), hb + V((-0.07, 0.16, 0.26)), hb + V((-0.04, 0.15, 0.40)), hb + V((0.04, 0.08, 0.50))]
        b.blob(hb, (HP[1] - HP[0]).normalized() * 0.05, 0.075, 0.075, 'head', STONE_D, n=10, mat=STONEM)
        b.tube(HP, [0.072, 0.066, 0.052, 0.032, 0.006], 'head',
               lambda t, th, co: mix(mix(HORN_D, HORNC, ss(0.05, 0.75, t)), HORN_D, 0.45 * sin(t * pi * 11) ** 2 * ss(1.0, 0.5, t)),
               n=10, k=34, mat=HORNM, capk=2.0, mod=lambda t, th: 1 + 0.10 * sin(t * pi * 11) ** 2 * ss(1.0, 0.6, t))
    b.side = 1
    _xf[0] = G

# ------------------------------------------------------------------ arms
SH, EL, WRI, HT = V((0.06, 0.52, 1.97)), V((0.00, 0.80, 1.55)), V((0.20, 0.90, 1.15)), V((0.30, 0.88, 0.90))
ARMK, LEGK, PAULK = 1.38, 1.24, 1.22       # enlargement of forearm and hand, shin and foot, pauldron
PA_C, PA_H, PA_A, PA_B = V((0.07, 0.60, 2.08)), V((0.0, 0.27, -0.10)), 0.25, 0.17       # main pauldron ellipsoid

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    _xf[0] = G
    bone(ua, SH, EL, 'chest', s)
    out = perp(Y, EL - SH)
    b.blob(SH, (0, 0.05, -0.05), 0.18, 0.18, ua, stone(0.3, 0.8), n=12, mat=STONEM)
    b.seg(SH, EL, [(0, (0.18, 0.19)), (0.35, (0.20, 0.21)), (0.8, (0.16, 0.165)), (1, (0.14, 0.14))], 10, ua, stone(0.15, 0.9),
          up=out, n=14, e=2.3, mat=STONEM)
    _xf[0] = about(EL, ARMK)
    bone(fa, EL, WRI, ua, s); bone(ha, WRI, HT, fa, s)
    b.blob(EL, (EL - SH).normalized() * 0.06, 0.115, 0.115, fa, stone(0.2, 0.7), n=10, mat=STONEM)
    fd = (WRI - EL).normalized()
    fo = perp(Y, fd)                           # the outer face of the forearm
    b.seg(EL, WRI, [(0, (0.10, 0.10)), (0.3, (0.115, 0.12)), (1, (0.085, 0.085))], 8, fa, stone(0.15, 0.85), up=fo, n=12, mat=STONEM)
    # red cloth wrap and leather band below the elbow
    b.seg(EL.lerp(WRI, 0.10), EL.lerp(WRI, 0.36), [(0, (0.122, 0.125)), (1, (0.125, 0.128))], 6, fa,
          lambda t, th, co: mix(mix(RED, RED_D, 0.5 + 0.5 * sin(t * 22 + th)), LEATH, ss(0.72, 0.8, t)), up=fo, n=12, mat=CLOTHM, capk=0.1)
    # vambrace: a boxy rimmed plate over the outer forearm and the back of the hand, three spikes
    V0, V1 = EL.lerp(WRI, 0.34), WRI + (HT - WRI) * 0.22
    b.tube([V0 + fo * 0.035, V0.lerp(V1, 0.5) + fo * 0.05, V1 + fo * 0.035], [(0.14, 0.11), (0.16, 0.125), (0.135, 0.105)], fa,
           plate(0.70, 0.16, side=0), up=fo, n=24, k=11, e=6.0, mat=ARMM, capk=0.25)
    for t, ln in ((0.2, 0.15), (0.5, 0.17), (0.8, 0.13)):
        p = V0.lerp(V1, t) + fo * 0.15
        b.spine(p, p + fo * ln - fd * 0.05, 0.045, fa, c0=BONE_D, c1=BONE, mat=BONEM)
    for sg in (1, -1):      # the scratched X on the outer face
        q = V0.lerp(V1, 0.5) + fo * 0.178
        sdv = fd.cross(fo)
        b.tube([q + fd * 0.07 + sdv * 0.06 * sg, q - fd * 0.07 - sdv * 0.06 * sg], [0.008, 0.008], fa, STEEL, n=4, mat=ARMM)
    # hand: palm, four clawed fingers curling in, a thumb toward the front
    hd = (HT - WRI).normalized()
    pn = perp(V((-0.75, -0.6, 0.1)), hd)       # the palm faces back and in
    sd = hd.cross(pn)
    sd = sd if sd.x > 0 else -sd
    b.blob(WRI + hd * 0.09, hd * 0.12, 0.10, 0.055, ha, stone(0.2, 0.8), up=-pn, n=12, mat=STONEM, e=2.6)
    for i, ln in ((-1.5, 0.9), (-0.5, 1.0), (0.5, 1.0), (1.5, 0.88)):
        base = WRI + hd * 0.17 + sd * i * 0.052
        k1 = base + (hd * 0.105 - pn * 0.02 + sd * i * 0.012) * ln
        k2 = k1 + (hd * 0.075 + pn * 0.055) * ln
        b.tube([base, k1, k2], [0.036, 0.033, 0.026], ha, stone(0.2, 0.8), up=-pn, n=7, k=7, mat=STONEM,
               mod=lambda t, th: 1 + 0.18 * ss(0.12, 0.0, abs(t - 0.5)))
        b.spine(k2 - hd * 0.01, k2 + (hd * 0.03 + pn * 0.13) * ln, 0.027, ha, c0=HORN_D, c1=HORNC, mid=k2 + (hd * 0.04 + pn * 0.05) * ln, mat=HORNM)
    tb = WRI + hd * 0.07 + sd * 0.085
    t1 = tb + sd * 0.07 + hd * 0.07 + pn * 0.03
    b.tube([tb, t1, t1 + hd * 0.06 + pn * 0.05], [0.04, 0.034, 0.026], ha, stone(0.2, 0.8), n=7, k=7, mat=STONEM)
    b.spine(t1 + hd * 0.05 + pn * 0.04, t1 + hd * 0.10 + pn * 0.15 - sd * 0.03, 0.027, ha, c0=HORN_D, c1=HORNC, mat=HORNM)
    _xf[0] = G

def build_pauldron(b, s):
    b.side = s
    _xf[0] = about(PA_C, PAULK)
    up = V((0, 0.3, 1))
    b.blob(PA_C, PA_H, PA_A, PA_B, 'chest', plate(0.86, 0.0, side=0), up=up, n=24, k=14, mat=ARMM, e=5.0)
    # raised rim band around the edge and a lower lame over the upper arm
    b.blob(PA_C - V((0, 0.01, 0.035)), PA_H * 1.04, PA_A * 1.05, PA_B * 0.55, 'chest', lambda t, th, co: mix(ARM, STEEL, 0.9), up=up, n=24, k=14,
           mat=ARMM, e=5.0)
    b.blob((0.06, 0.80, 1.90), (0.0, 0.10, -0.15), 0.21, 0.085, 'chest', plate(0.70, side=0), up=(0, 1, 0.5), n=24, k=10, mat=ARMM, e=5.0)
    for (x, y, z), kind, sz in (((-0.1, 0.62, 0.62), 2, 0.05), ((0.45, 0.50, 0.55), 1, 0.04), ((-0.55, 0.35, 0.6), 3, 0.035)):
        p, n = ell(PA_C, PA_H, PA_A, PA_B, up, x, y, z)
        rune(b, p, n, sz, 'chest', kind + (0 if s > 0 else 1))
    # bone spike standing on the shoulder
    p, n = ell(PA_C, PA_H, PA_A, PA_B, up, -0.25, -0.15, 0.95)
    b.blob(p, n * 0.03, 0.06, 0.06, 'chest', BONE_D, n=8, mat=BONEM)
    b.spine(p, p + n * 0.30 + V((-0.04, 0.05 if s > 0 else 0.0, 0)), 0.055, 'chest', c0=BONE_D, c1=BONE, mat=BONEM)
    if s < 0:
        # the right shoulder (toward the game camera) carries a skull over crossed bones
        p, n = ell(PA_C, PA_H, PA_A, PA_B, up, -0.35, 0.50, 0.75)
        u = perp(Z, n)
        r = u.cross(n)
        # (on a bone of its own that counts as a limb: the body-only side paint view, which is mirrored onto both
        # shoulders, then shows a plain pauldron and the left shoulder gets no painted skull)
        bone('trophy', PA_C, PA_C + Z * 0.2, 'chest')
        for sg in (1, -1):
            a, c = p + n * 0.015 + (r * sg + u * 0.55) * 0.16, p + n * 0.015 - (r * sg + u * 0.55) * 0.16
            b.tube([a, c], [0.022, 0.022], 'trophy', lambda t, th, co: mix(BONE_D, BONE, ss(-0.3, 0.6, sin(th))), n=6, mat=BONEM,
                   mod=lambda t, th: 1 + 0.7 * max(ss(0.12, 0.0, t), ss(0.88, 1.0, t)), k=9)
        skull(b, p + n * 0.05, n, 0.085, 'trophy')
    _xf[0] = G

# ------------------------------------------------------------------ legs
HIP, KNEE, ANK, TOE = V((0.0, 0.21, 1.28)), V((0.11, 0.31, 0.88)), V((0.07, 0.32, 0.52)), V((0.21, 0.33, 0.33))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft_ = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    _xf[0] = G
    bone(th_, HIP, KNEE, 'pelvis', s)
    td = (KNEE - HIP).normalized()
    fr = perp(V((1, 0.25, 0.3)), td)            # front-outer face of the thigh
    b.blob(HIP, td * 0.08, 0.20, 0.20, th_, stone(0.2, 0.7), n=12, mat=STONEM)
    b.seg(HIP, KNEE, [(0, (0.21, 0.22)), (0.3, (0.225, 0.235)), (0.85, (0.17, 0.175)), (1, (0.15, 0.15))], 10, th_, stone(0.15, 0.9),
          up=fr, n=14, e=2.3, mat=STONEM)
    # cuisse plate on the thigh, a red strap around it
    b.tube([HIP.lerp(KNEE, 0.10) + fr * 0.165, HIP.lerp(KNEE, 0.5) + fr * 0.185, HIP.lerp(KNEE, 0.88) + fr * 0.14],
           [(0.19, 0.04), (0.20, 0.045), (0.13, 0.04)], th_, plate(0.80, 0.14), up=fr, k=11, n=24, e=5.0, bend=-0.45, mat=ARMM, capk=1.0)
    b.seg(HIP.lerp(KNEE, 0.60), HIP.lerp(KNEE, 0.72), [(0, (0.185, 0.19)), (1, (0.17, 0.175))], 3, th_,
          lambda t, th, co: mix(RED, LEATH, 0.4), up=fr, n=14, mat=CLOTHM, capk=0.1)
    sd_ = (ANK - KNEE).normalized()
    kf = perp(X, sd_)
    _xf[0] = about(KNEE, LEGK)
    bone(sh_, KNEE, ANK, th_, s); bone(ft_, ANK, TOE, sh_, s)
    b.blob(KNEE, td * 0.05, 0.13, 0.13, sh_, stone(0.2, 0.7), n=10, mat=STONEM)
    b.blob(KNEE + V((0.08, 0, 0.0)), (0.02, 0, -0.09), 0.13, 0.08, sh_, plate(0.6, side=0), up=X, n=24, mat=ARMM, e=5.0)       # knee cop
    b.spine(KNEE + V((0.12, 0, 0.02)), KNEE + V((0.26, 0, 0.07)), 0.04, sh_, c0=ARM, c1=STEEL, mat=ARMM)
    b.seg(KNEE, ANK, [(0, (0.115, 0.115)), (0.3, (0.12, 0.125)), (1, (0.075, 0.08))], 8, sh_, stone(0.15, 0.85), up=kf, n=12, mat=STONEM)
    b.tube([KNEE.lerp(ANK, 0.22) + kf * 0.02, KNEE.lerp(ANK, 0.55) + kf * 0.025, KNEE.lerp(ANK, 0.90) + kf * 0.015],
           [(0.15, 0.145), (0.14, 0.135), (0.115, 0.11)], sh_, plate(0.72, 0.16, side=0), up=kf, k=11, n=24, e=6.0, mat=ARMM, capk=0.25)    # greave
    # foot: a clawed gargoyle paw hanging toes-down
    fdn = (TOE - ANK).normalized()
    fu = perp(V((1, 0, 0.9)), fdn)              # top of the foot
    lat = fdn.cross(fu)
    b.blob(ANK, sd_ * 0.05, 0.085, 0.085, ft_, stone(0.2, 0.7), n=8, mat=STONEM)
    b.tube([ANK, ANK.lerp(TOE, 0.6), TOE], [(0.075, 0.07), (0.10, 0.065), (0.11, 0.05)], ft_, stone(0.2, 0.85), up=fu, k=7, n=12, mat=STONEM)
    for i in (-1, 0, 1):
        base = TOE + lat * i * 0.065 - fdn * 0.02
        k1 = base + fdn * 0.11 + lat * i * 0.03 + fu * 0.01
        b.tube([base, k1], [0.045, 0.036], ft_, stone(0.2, 0.8), n=7, k=4, mat=STONEM)
        b.spine(k1 - fdn * 0.01, k1 + fdn * 0.15 - fu * 0.05 + lat * i * 0.02, 0.034, ft_, c0=HORN_D, c1=HORNC, mid=k1 + fdn * 0.08 + fu * 0.01, mat=HORNM)
    b.spine(ANK - fu * 0.02 - fdn * 0.03, ANK - fdn * 0.02 - fu * 0.16, 0.035, ft_, c0=STONE_D, c1=HORNC, mat=HORNM)
    _xf[0] = G

# ------------------------------------------------------------------ wings
# The wings are built in their final place (no bulk transform): laid out flat in (span, height) as in the keyframe's
# front view, then tilted back so the membranes face up and forward toward the game camera, raised and swept a little.
WR_ = V((-0.36, 0.26, 2.04 + ZUP))        # shoulder joint on the back
WTILT, WDIH, WSWEEP = -46, 10, 6    # degrees: top edge back / tips up / tips back
WS = 0.90                           # size of the wing against the body
WM = Rz(radians(WSWEEP)) @ Rx(radians(WDIH)) @ Ry(radians(WTILT))

def W(span, h, x=0.0):
    return WR_ + (WM @ (V((x, span, h)) * WS))

WE = W(0.70, 0.50, -0.05)           # elbow
WW = W(1.30, 1.00)                  # wrist, the top of the wing
WBODY = V((-0.33, 0.22, 1.50 + ZUP))
FING = [[WW, W(2.00, 1.02), W(2.55, 0.72), W(2.90, 0.12)],
        [WW, W(1.85, 0.62), W(2.25, 0.12), W(2.42, -0.45)],
        [WW, W(1.62, 0.42), W(1.82, -0.08), W(1.85, -0.60)],
        [WW, W(1.34, 0.36), W(1.33, -0.10), W(1.22, -0.52)]]
WMID = 0.48                         # where the outer finger bone starts, as a fraction of each finger

def build_wing(b, s):
    b.side = s
    _xf[0] = ident
    sfx = '.L' if s > 0 else '.R'
    w1, w2, w3, w4 = ('wing%d%s' % (i, sfx) for i in (1, 2, 3, 4))
    curves = [cr(f, 41) for f in FING]
    bone(w1, WR_, WE, 'chest', s); bone(w2, WE, WW, w1, s)
    bone(w3, WW, along(curves[1], WMID), w2, s); bone(w4, along(curves[1], WMID), curves[1][-1], w3, s)

    def fw(t, co=None):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        return [(w3, 1 - w), (w4, w)]
    wcol = lambda t, th, co: mix(mix(WBONE, WBONE_L, 0.3 + 0.7 * ss(-0.6, 0.9, sin(th))), CRACK, 0.4 * (1 - veins(co)))
    knuck = lambda t, th: 1 + 0.35 * max(ss(0.05, 0.0, abs(t - 0.34)), ss(0.05, 0.0, abs(t - 0.67)), ss(0.06, 0.0, t))
    b.blob(WR_, (WE - WR_).normalized() * 0.11, 0.13, 0.13, 'chest', stone(0.2, 0.7), n=10, mat=STONEM)
    b.tube([WR_, WR_.lerp(WE, 0.5) + V((-0.02, 0, 0.02)), WE], [0.10, 0.085, 0.075], w1, wcol, k=9, n=10, mat=STONEM)
    b.blob(WE, (WW - WE).normalized() * 0.06, 0.10, 0.10, w2, WBONE, n=8, mat=STONEM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.02, -0.02, 0.02)), WW], [0.075, 0.068, 0.072], w2, wcol, k=9, n=10, mat=STONEM)
    b.blob(WW, (0, 0.03, 0.04), 0.115, 0.115, w2, WBONE_L, n=10, mat=STONEM)
    # the great thumb claw hooking up over the wrist
    b.tube([WW + WM @ V((0, 0, 0.03)), WW + WM @ V((0.02, -0.03, 0.18)), WW + WM @ V((0.03, 0.03, 0.33)), WW + WM @ V((0.03, 0.14, 0.42))],
           [0.075, 0.065, 0.042, 0.006], w2, lambda t, th, co: mix(HORN_D, HORNC, ss(0.0, 0.7, t)), k=13, n=8, mat=HORNM, capk=2.0)
    for i, f in enumerate(FING):
        r0 = 0.078 - 0.004 * i
        b.tube(f, [r0, r0 * 0.8, r0 * 0.62, r0 * 0.42], fw, wcol, k=31, n=8, mat=STONEM, capk=1.0, mod=knuck, up=X)
        tip, dr = curves[i][-1], (curves[i][-1] - curves[i][-4]).normalized()
        b.spine(tip - dr * 0.02, tip + dr * 0.32 + V((0.0, -0.05, -0.03)), 0.045, w4, c0=HORN_D, c1=HORNC,
                mid=tip + dr * 0.13 + V((0, 0.012, 0)), mat=HORNM)
    inner = [WE, WE.lerp(WBODY, 0.5) + V((-0.04, 0.05, 0)), WBODY + V((-0.02, 0.02, -0.02))]
    back = WM @ V((-1, 0, 0))

    def memb(A, B, sag, scallop, t0=0.0, ragged=0.0, seed=0.0):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            cut = scallop * sin(pi * u) + ragged * abs(sin(u * pi * 5 + seed)) * sin(pi * u) ** 0.5
            tt = tt * (1 - cut * tt * tt)
            return along(A, tt).lerp(along(B, tt), u) + back * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.65 * abs(cos(pi * u)) ** 3 + 0.25 * sin(t * 11 + u * 4) ** 2)
        c = mix(c, MEMB_R, 0.5 * sin(pi * u) * ss(0.25, 0.95, t))
        return mix(c, MEMB_D, 0.25) if face < 0 else c      # the rear face is a little darker

    def mw(u, t):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        return [(w3, 1 - w), (w4, w)]
    sheet(b, memb(curves[0], curves[1], 0.07, 0.17, 0.03, 0.05, 0.4), 12, 10, mw, mcol, MEMBM, size=(0.6, 1.5))
    sheet(b, memb(curves[1], curves[2], 0.06, 0.16, 0.03, 0.06, 1.3), 12, 10, mw, mcol, MEMBM, size=(0.5, 1.3))
    sheet(b, memb(curves[2], curves[3], 0.05, 0.15, 0.03, 0.05, 2.1), 12, 10, mw, mcol, MEMBM, size=(0.5, 1.2))

    def iw(u, t):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        f3, f4 = (1 - u) * (1 - 0.5 * (1 - t)) * (1 - w), (1 - u) * (1 - 0.5 * (1 - t)) * w
        return [(w3, f3), (w4, f4), (w2, (1 - u) * 0.5 * (1 - t)), (w1, u * (1 - 0.6 * t)), ('chest', u * 0.6 * t)]
    sheet(b, memb(curves[3], inner, 0.05, 0.13, 0.0, 0.05, 0.9), 12, 12, iw, mcol, MEMBM, size=(0.9, 1.2))
    sheet(b, memb([WBODY, WR_], [WBODY + V((-0.02, 0.02, -0.02)), WE], 0.0, 0.0, 0.04), 4, 4, lambda u, t: w1 if u > 0.5 else 'chest',
          mcol, MEMBM, size=(0.5, 0.6))

def build(b):
    raw = b.vert
    b.vert = lambda co, color, bn, t: raw(_xf[0](co), color, bn, t)
    _xf[0] = G
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_pauldron(b, s)
        build_arm(b, s)
        build_leg(b, s)
        build_wing(b, s)
    b.side = 1
    _xf[0] = G

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 16, 24, 1.8
FIRE = 10.0     # pose frame at which the spit leaves the maw

def flap(fk, a1, a2, a3, a4, sweep=0.0, pitch=0.0):
    """Wing angles in degrees, positive up, each joint on top of the one before; sweep swings the wing forward;
    pitch (positive = leading edge down) keeps the wing flat when the body leans."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wing1' + sfx] = (Ry(d(pitch)) @ Rx(s * d(a1)) @ Rz(s * d(sweep)),)
        fk['wing2' + sfx] = (Rx(s * d(a2)),)
        fk['wing3' + sfx] = (Rx(s * d(a3)),)
        fk['wing4' + sfx] = (Rx(s * d(a4)),)

def fly(f):
    """Flapping flight, one beat per loop: the body leans into the motion and rises on the downstroke, the wing
    joints follow the shoulder one after the other, legs, arms and cloth trail and swing behind the beat."""
    w = 2 * pi * (f % NF) / NF
    lean = 12 + 3.0 * sin(w - 0.9)
    fk = {
        'pelvis': (Ry(d(lean)), (0.03 * sin(w - 1.2), 0, -0.09 * sin(w - 0.35))),
        'spine': (Ry(d(2.5 * sin(w - 0.6))),),
        'chest': (Ry(d(3.0 * sin(w - 0.3))),),
        'neck': (Ry(d(-11 - 2.5 * sin(w - 0.8))),),
        'head': (Ry(d(-6 - 2.0 * sin(w - 1.2))),),
        'jaw': (Ry(d(3 + 3 * sin(w - 1.5))),),
        'cloth1': (Ry(d(16 + 7 * sin(w - 1.4))),),
        'cloth2': (Ry(d(12 + 10 * sin(w - 2.2))),),
    }
    flap(fk, 2 + 26 * sin(w), -2 + 15 * sin(w - 0.9), -2 + 12 * sin(w - 1.6), 15 * sin(w - 2.3), sweep=4 * cos(w),
         pitch=-1.2 * lean + 5 * cos(w))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        fk['uarm' + sfx] = (Ry(d(10 + 5 * sin(w - 1.0 - o))) @ Rx(s * d(6 + 5 * sin(w - 0.6))),)
        fk['farm' + sfx] = (Ry(d(-12 + 6 * sin(w - 1.8 - o))),)
        fk['hand' + sfx] = (Ry(d(6 * sin(w - 2.5 - o))),)
        fk['thigh' + sfx] = (Ry(d(14 + 6 * sin(w - 1.2 - o))),)
        fk['shin' + sfx] = (Ry(d(12 + 8 * sin(w - 2.0 - o))),)
        fk['foot' + sfx] = (Ry(d(10 + 9 * sin(w - 2.8 - o))),)
    return fk, planted, {}

def attack(f):
    """Petrifying Spit: hovering, the gargoyle rears back with its wings spread and lifted and its head thrown up (frames 0-7),
    beats the wings down and whips its head forward with the jaw wide, the spit leaving at 10, holds (to 14), and
    drifts back to the rest pose by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'pelvis': (Ry(d(c([(7, -12, 's'), (10.5, 15, 'i'), (14, 12, 'o')]))),
                   (c([(7, -0.14, 's'), (10.5, 0.20, 'i'), (14, 0.16, 'o')]), 0, c([(7, -0.08, 's'), (10.5, 0.14, 'i'), (15, 0.08, 'o')]))),
        'spine': (Ry(d(c([(7, -6, 's'), (10.5, 8, 'i'), (14, 6, 'o')]))),),
        'chest': (Ry(d(c([(7, -8, 's'), (10.5, 9, 'i'), (14, 7, 'o')]))),),
        'neck': (Ry(d(c([(7, -20, 's'), (10, 14, 'i'), (14, 8, 'o')]))),),
        'head': (Ry(d(c([(7, -16, 's'), (10, -6, 'i'), (14, -4, 'o')]))),),
        'jaw': (Ry(d(c([(6, -10, 's'), (9.5, 26, 'i'), (13, 20, 's'), (18, -4, 's')]))),),
        'cloth1': (Ry(d(c([(7, -14, 's'), (11, 22, 'i'), (16, -6, 's')], 1.0))),),
        'cloth2': (Ry(d(c([(7, -12, 's'), (11, 26, 'i'), (16, -9, 's')], 2.0))),),
    }
    flap(fk, c([(7, 20, 's'), (10.5, -24, 'i'), (15, 8, 's'), (19, -3, 's')]),
         c([(7, 8, 's'), (10.5, -14, 'i'), (15, 6, 's'), (19, -2, 's')], 0.7),
         c([(7, 6, 's'), (10.5, -12, 'i'), (15, 6, 's'), (19, -2, 's')], 1.3),
         c([(7, 8, 's'), (10.5, -16, 'i'), (15, 8, 's'), (19, -3, 's')], 1.9),
         sweep=c([(7, -6, 's'), (10.5, 12, 'i'), (15, 3, 's')]))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        # the arms draw up and forward in the wind-up and are flung back and out by the spit
        fk['uarm' + sfx] = (Ry(d(c([(7, -22, 's'), (10.5, 30, 'i'), (15, 20, 'o')]))) @ Rx(s * d(c([(7, 6, 's'), (10.5, 20, 'i'), (15, 14, 'o')]))),)
        fk['farm' + sfx] = (Ry(d(c([(7, -30, 's'), (11, 16, 'i'), (15, 10, 'o')], 0.5))),)
        fk['hand' + sfx] = (Ry(d(c([(7, -20, 's'), (11.5, 22, 'i'), (16, 8, 'o')], 1.0))),)
        fk['thigh' + sfx] = (Ry(d(c([(7, -16, 's'), (11, 14, 'i'), (15, 10, 'o')], 0.5))),)
        fk['shin' + sfx] = (Ry(d(c([(7, 12, 's'), (11.5, 16, 'i'), (16, 8, 'o')], 1.0))),)
        fk['foot' + sfx] = (Ry(d(c([(7, -10, 's'), (12, 18, 'i'), (17, 6, 'o')], 1.5))),)
    scales = {'neck': 1 + c([(8, 0.0, 's'), (9.8, 0.30, 'i'), (13, 0.0, 'o')])}     # the neck stretches into the spit
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: the spit and its splash at the maw
FXC = (0.50, 1.0, 0.55)        # pale ash green: the petrifying spit
_shot = []

def _muzzle():
    """Mouth position and spit direction at the frame the spit leaves (read once from the posed rig)."""
    if not _shot:
        sc = bpy.context.scene
        sc.frame_set(int(FIRE + 1), subframe=(FIRE + 1) % 1)
        arm = bpy.data.objects['dread_gargoyleRig']
        M = arm.matrix_world @ arm.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()
        _shot.append((M @ about(NB, HEADK)(MAW), V((1, 0, -0.16)).normalized()))
    return _shot[0]

def clot(perp_, w, speed=0.42):
    """One blade of the flying spit: a flat streak leaving the maw along the spit direction (crossed blades make it
    round; wide short-lived ones are its head, narrow long-lived ones its trail)."""
    def seg(fr):
        m, dr = _muzzle()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        p = m + dr * (0.05 + speed * max(0.0, fr - (FIRE + 1)))
        return p + (side * perp_[0] + upv * perp_[1]) * w, p
    return seg

def burst(turn0, ln, rad):
    """Splash at the maw: a segment from the mouth sweeps once around the spit axis and leaves a cone."""
    def seg(fr):
        m, dr = _muzzle()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        u = (fr - (FIRE + 0.5)) / 1.8
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + upv * sin(ang)) * rad
    return seg

def trails():
    f0 = FIRE + 1
    out = [dict(seg=burst(0.0, 0.36, 0.28), window=(f0 - 1.5, f0 + 1.3), reach=1.0, sparks=0.05, fade=3.0, spark_size=1.5),
           dict(seg=burst(pi, 0.52, 0.12), window=(f0 - 1.5, f0 + 1.3), reach=1.0, sparks=0, fade=3.0)]
    for i in range(4):
        a = pi / 2 * i
        out.append(dict(seg=clot((cos(a), sin(a)), 0.21), window=(f0 - 2.0, f0 + 7.0), reach=1.0, sparks=0, fade=1.1))
        out.append(dict(seg=clot((cos(a + 0.8), sin(a + 0.8)), 0.06), window=(f0 - 2.0, f0 + 7.0), reach=1.0,
                        sparks=0.10 if i == 0 else 0, fade=4.5, spark_size=1.4, color=(0.75, 0.95, 0.72)))
    return out
# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: three slow wing beats with the body rising on each downstroke
    and drifting up and down, the wing joints following one after the other; the head turns aside and back with the
    jaw working, arms, legs and loincloth dangle and swing, and the claws of both hands flex once (frames 18-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    b3 = 3 * w
    grip = curve([(0, 0, 's'), (18, 0, 's'), (24, 1, 's'), (28, 0.8, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Ry(d(3 * osc(w, 0.8) + 2.5 * osc(b3, 0.9))) @ Rx(d(2.5) * sin(w)),
                   (0, 0, 0.06 * sin(w) - 0.07 * osc(b3, 0.35))),
        'spine': (Ry(d(2.5 * osc(b3, 0.6))),),
        'chest': (Ry(d(3.0 * osc(b3, 0.3))),),
        'neck': (Rz(d(7) * sin(w)) @ Ry(d(-2.5 * osc(b3, 0.8))),),
        'head': (Rz(d(11) * osc(w, 0.5)) @ Ry(d(-2.0 * osc(b3, 1.2))),),
        'jaw': (Ry(d(9) * (0.5 - 0.5 * cos(2 * w))),),
        'cloth1': (Ry(d(8 * osc(b3, 1.4))) @ Rx(d(4) * osc(w, 1.0)),),
        'cloth2': (Ry(d(11 * osc(b3, 2.2))),),
    }
    flap(fk, 22 * sin(b3), 13 * osc(b3, 0.9), 11 * osc(b3, 1.6), 13 * osc(b3, 2.3), sweep=3.5 * (cos(b3) - 1),
         pitch=4 * (cos(b3) - 1))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        fk['uarm' + sfx] = (Ry(d(5 * osc(b3, 1.0 + o) + 5 * osc(w, 1.0))) @ Rx(s * d(4 * osc(b3, 0.6))),)
        fk['farm' + sfx] = (Ry(d(6 * osc(b3, 1.8 + o) - 12 * grip)),)
        fk['hand' + sfx] = (Ry(d(6 * osc(b3, 2.5 + o) - 22 * grip)),)
        fk['thigh' + sfx] = (Ry(d(6 * osc(b3, 1.2 + o) + 4 * osc(w, 1.5))),)
        fk['shin' + sfx] = (Ry(d(8 * osc(b3, 2.0 + o))),)
        fk['foot' + sfx] = (Ry(d(9 * osc(b3, 2.8 + o))),)
    return fk, planted, {'neck': 1.0}


UNIT = dict(
    slug='dread_gargoyle',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/dread_gargoyle_idle.png',
    describe='a hovering horned gargoyle of black stone with wide ribbed bat wings spread, dark iron armour with glowing red runes, bone skulls on its shoulder, chest and belt, a red tattered loincloth and big clawed hands and feet',
    paint_style='cracked black-grey stone skin, dark iron armour plates with worn steel rims and glowing red runes, bone-coloured skulls, spikes, fangs and claws, ridged tan horns, dark red cloth wraps and tattered loincloth, charcoal leathery wing membranes with torn edges on dark jointed wing bones, glowing red eyes.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot', 'wing', 'trophy'),
    legs=[],
    frame=((0.0, 0.0, 1.95), 3.5),     # the body, not the 5 wide wingspan
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
