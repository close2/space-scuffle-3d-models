"""Blood Batling (blood_batling, Nocturne Coven): a small round red-furred bat with huge ears, glowing red eyes, two
white fangs, a spiked harness with a skull and scalloped crimson wings. It flaps in place of walking and bites
(Bat Fangs). Run: ../kit/unit.sh blood_batling nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
GLOWC = L(0.95, 0.02, 0.03)
MATS = [
    dict(name='Fur', rough=0.85, coat=0.0),
    dict(name='Membrane', rough=0.6, coat=0.1),
    dict(name='Glow', color=GLOWC, emit=0.45, rough=0.25, coat=1.0),
    dict(name='Armour', rough=0.42, coat=0.2, metallic=0.45),
    dict(name='Bone', rough=0.45, coat=0.25),
    dict(name='Leather', rough=0.7, coat=0.05),
    dict(name='Shine', color=(1.0, 0.9, 0.85), emit=1.2, rough=0.2),
    dict(name='Skin', rough=0.55, coat=0.1, emit=0.28),      # the inside of the ears: lit a little, it faces away from the sun
]
FURM, MEMBM, GLOWM, ARMM, BONEM, LEATHM, SHINEM, SKINM = range(8)

FUR = L(0.74, 0.20, 0.21); FUR_D = L(0.50, 0.10, 0.13); FUR_L = L(0.88, 0.38, 0.34)
EARIN = L(0.93, 0.56, 0.47); NOSE = L(0.93, 0.56, 0.56)
MEMB = L(0.90, 0.43, 0.38); MEMB_D = L(0.68, 0.22, 0.23)
WBONE = L(0.64, 0.14, 0.17); WBONE_L = L(0.84, 0.30, 0.30)
STEEL = L(0.78, 0.78, 0.80); STEEL_D = L(0.42, 0.42, 0.46)
PLATE = L(0.66, 0.10, 0.15); PLATE_D = L(0.42, 0.06, 0.10)
LEATH = L(0.52, 0.27, 0.19); LEATH_D = L(0.34, 0.16, 0.12)
BONE = L(0.97, 0.90, 0.70); BONE_D = L(0.72, 0.60, 0.42)
MOUTH = L(0.24, 0.03, 0.05); WHITE = L(1.0, 0.98, 0.92)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

def kv(keys, t):
    return keyed([(a, (v, v)) for a, v in keys], t)[0]

def fur(lo=0.35, hi=1.0, light=None, lf=0.0):
    """Red fur: lighter toward the tube's `up` side, with darker tufted streaks; `light` tints it by `lf`."""
    def f(t, th, co):
        c = mix(FUR_D, FUR, lo + (hi - lo) * ss(-0.8, 0.7, sin(th)))
        if light is not None:
            c = mix(c, light, lf)
        streak = 0.5 + 0.5 * sin(co.z * 47 + 5 * sin(co.x * 15 + co.y * 19))
        return mix(mix(c, FUR_D, 0.42 * streak * streak), FUR_L, 0.16 * (1 - streak) ** 2)
    return f

def plate(e0=0.62, base=PLATE):
    """Dark red armour with a steel rim along the outline (both side edges and both ends)."""
    def f(t, th, co):
        r = max(ss(e0, 0.9, abs(cos(th))), ss(e0, 0.9, abs(2 * t - 1)))
        c = mix(PLATE_D, base, 0.5 + 0.5 * ss(-0.3, 0.9, sin(th)))
        return mix(c, mix(STEEL_D, STEEL, 0.5 + 0.5 * ss(-0.2, 0.8, sin(th))), r)
    return f

def bonec(t, th, co):
    return mix(BONE_D, BONE, ss(0.0, 0.6, t))

def tuft(b, base, tip, r, bn, c0=FUR, c1=FUR_L):
    b.spine(base, tip, r, bn, c0=c0, c1=c1, mat=FURM)

def claw(b, base, tip, r, bn, mid=None):
    b.spine(base, tip, r, bn, c0=BONE_D, c1=BONE, mid=mid, mat=BONEM)

def ring(b, c, u, v, R, r, bn, col=STEEL, mat=ARMM, n=14):
    """A torus of radius R, thickness r, in the plane of u and v."""
    c, u, v = V(c), V(u).normalized(), V(v).normalized()
    pts = [c + (u * cos(2 * pi * i / n) + v * sin(2 * pi * i / n)) * R for i in range(n + 1)]
    b.tube(pts, [r] * (n + 1), bn, lambda t, th, co: mix(STEEL_D, col, 0.5 + 0.5 * sin(th)), n=6, mat=mat,
           caps=(False, False), up=u.cross(v))

def sheet(b, P, k, m, wf, cf, mat, th=0.007, size=(1.0, 1.0)):
    """A two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) -> colour
    with face +1 / -1 for the two sides and 0 for the edges."""
    b.charts.append([2 * size[0], size[1], []])
    rows = []
    for i in range(k + 1):
        t = i / k
        row = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            p = P(u, t)
            if off:
                n = (P(min(u + .01, 1), t) - P(max(u - .01, 0), t)).cross(P(u, min(t + .01, 1)) - P(u, max(t - .01, 0)))
                if n.length > 1e-9:
                    p = p + n.normalized() * th * off
            w = wf(u, t)
            row.append(b.vert(p, cf(u, t, off), w if isinstance(w, str) else (lambda t_, co_, w=w: w), t))
        rows.append(row)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [(jj / (2 * m) * 2 * size[0], ii / k * size[1]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, mat, uv)

def along(curve_, t):
    x = max(0.0, min(1.0, t)) * (len(curve_) - 1)
    i = min(int(x), len(curve_) - 2)
    return curve_[i].lerp(curve_[i + 1], x - i)

# ------------------------------------------------------------------ torso (hovering: the feet end about 0.4 up)
TZ = [0.50, 0.60, 0.78, 1.00, 1.20, 1.40, 1.55, 1.66]
TA = [0.18, 0.37, 0.48, 0.50, 0.46, 0.39, 0.30, 0.22]      # half width (y)
TB = [0.16, 0.35, 0.46, 0.48, 0.43, 0.35, 0.27, 0.20]      # half depth (x)

def trad(z):
    return kv(list(zip(TZ, TA)), z), kv(list(zip(TZ, TB)), z)

def tsurf(z, phi, k=1.0):
    """Point on the torso at height z; phi is the angle from the front (+X) toward the left (+Y)."""
    a, bb = trad(z)
    return V((bb * k * cos(phi), a * k * sin(phi), z))

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (0, 0, 1.0), (0, 0, 1.5), 'root')

    def col(t, th, co):
        c = fur(0.4, 1.0)(t, th, co)
        belly = ss(0.25, 0.95, sin(th)) * ss(0.02, 0.2, t) * ss(0.75, 0.5, t)      # the paler belly below the harness
        return mix(c, FUR_L, 0.75 * belly)
    b.tube([(0, 0, z) for z in TZ], list(zip(TA, TB)), 'body', col, n=20, up=X, k=17, mat=FURM, capk=0.5)
    # chest ruff under the chin and a stub of a tail
    for y, zz, ln in ((0, 1.56, 0.17), (0.12, 1.58, 0.15), (-0.12, 1.58, 0.15), (0.24, 1.60, 0.12), (-0.24, 1.60, 0.12),
                      (0.06, 1.47, 0.13), (-0.07, 1.48, 0.12)):
        p = V((0.24 - abs(y) * 0.3, y, zz))
        tuft(b, p + V((0.02, 0, 0)), p + V((0.10, y * 0.2, -ln)), 0.06, 'body', FUR, FUR_L)
    b.side = 1

def build_harness(b):
    b.side = 1
    # chest plate: follows the chest, tallest in the middle, with a point below and a skull on it
    ys = [-0.29 + 0.58 * i / 12 for i in range(13)]
    zc = 1.29
    pts = [V((trad(zc)[1] * sqrt(max(0.05, 1 - (y / trad(zc)[0]) ** 2)) + 0.035, y, zc + 0.03 * abs(y) / 0.29)) for y in ys]
    b.tube(pts, [(0.09 + 0.08 * (1 - abs(y) / 0.29) ** 0.8, 0.035) for y in ys], 'body', plate(0.74), n=12, up=X, e=3.2,
           mat=ARMM, capk=0.3)
    b.blob((0.425, 0, 1.15), (0, 0, -0.07), 0.09, 0.03, 'body', plate(0.5), up=X, n=10, k=6, mat=ARMM, e=2.4)
    b.blob((0.475, 0, 1.285), (0, 0, 0.062), 0.068, 0.05, 'body', BONE, up=X, n=10, k=7, mat=BONEM)           # skull
    b.blob((0.478, 0, 1.215), (0, 0, 0.035), 0.042, 0.035, 'body', mix(BONE, BONE_D, 0.4), up=X, n=8, k=5, mat=BONEM, e=3)
    for y in (0.028, -0.028):
        b.blob((0.518, y, 1.29), (0.012, 0, 0), 0.02, 0.02, 'body', MOUTH, n=6, k=4, mat=BONEM)
    for sy in (1, -1):      # glowing runes: a cross on one side, a hook on the other
        c = V((0.445, 0.165 * sy, 1.30))
        o = V((-0.035 * sy * 0.6, 0, 0))
        if sy > 0:
            strokes = [[(-0.05, 0.045), (0.05, -0.045)], [(-0.05, -0.045), (0.05, 0.045)]]
        else:
            strokes = [[(-0.04, 0.05), (0.03, 0.035), (-0.01, -0.01), (0.04, -0.05)]]
        for st in strokes:
            b.tube([c + V((-abs(u) * 0.35, u, w)) for u, w in st], [0.013] * len(st), 'body', GLOWC, n=5, mat=GLOWM,
                   k=None if len(st) == 2 else 9)
    # belt: from behind the plate down around the waist; buckles at the sides of the plate
    n = 36
    def belt(i):
        ph = 2 * pi * i / n
        return tsurf(1.03 + 0.17 * max(cos(ph), 0.0) ** 1.5, ph, 1.035)
    b.tube([belt(i) for i in range(n + 1)], [(0.016, 0.045)] * (n + 1), 'body',
           lambda t, th, co: mix(LEATH_D, LEATH, 0.5 + 0.5 * cos(th)), n=6, e=3.0, mat=LEATHM, caps=(False, False))
    for s in (1, -1):
        b.side = s
        p = belt(4)
        b.blob(p + V((0.02, 0.012, 0)), (0, 0, 0.05), 0.045, 0.02, 'body', STEEL, up=V((p.x, p.y, 0)), n=8, k=5, mat=ARMM, e=4)
        # shoulder strap from the plate's corner up to the pauldron
        A, B = tsurf(1.36, 0.80, 1.04), V((0.10, 0.40, 1.53))
        M = tsurf(1.47, 1.05, 1.10)
        b.tube([A, M, B], [(0.045, 0.014)] * 3, 'body', lambda t, th, co: mix(LEATH_D, LEATH, 0.5 + 0.5 * sin(th)), n=6, k=7,
               up=V((0.6, 0.6, 0.5)), e=3.0, mat=LEATHM)
        # pauldron: a spiked plate on the shoulder
        pc, pn = V((0.03, 0.47, 1.57)), V((0.12, 0.62, 0.78)).normalized()
        ax = V((1, 0, 0)) - pn * pn.x
        b.blob(pc, ax.normalized() * 0.21, 0.19, 0.075, 'body', plate(0.72), up=pn, n=12, k=8, mat=ARMM, e=2.6)
        for o, ln in ((V((0.02, 0.02, 0.03)), 0.17), (V((-0.09, 0.07, -0.02)), 0.12), (V((0.11, 0.06, -0.03)), 0.11)):
            p = pc + o + pn * 0.05
            claw(b, p, p + (pn + o * 2.5).normalized() * ln, 0.04, 'body')
    b.side = 1

# ------------------------------------------------------------------ head
HC = V((0.05, 0, 1.92))
HA, HB, HH = 0.53, 0.47, 0.42       # half width (y), half depth (x), half height (z)

def hsurf(v, k=1.0):
    """Point on the head ellipsoid in direction v."""
    v = V(v).normalized()
    s = 1.0 / sqrt((v.x / HB) ** 2 + (v.y / HA) ** 2 + (v.z / HH) ** 2)
    return HC + v * s * k

EB = V((-0.03, 0.30, 2.22))
EAR = [EB, V((-0.09, 0.47, 2.50)), V((-0.17, 0.62, 2.79)), V((-0.25, 0.70, 3.02))]

def build_head(b):
    b.side = 1
    bone('head', (0, 0, 1.56), (0, 0, 2.30), 'body')

    def hcol(t, th, co):
        c = fur(0.45, 1.0)(t, th, co)
        return mix(c, FUR_L, 0.35 * ss(0.3, 1.0, sin(th)) * ss(0.7, 0.2, t))        # the paler lower face
    b.blob(HC, (0, 0, HH), HA, HB, 'head', hcol, up=X, n=20, k=12, mat=FURM, e=2.15)
    # muzzle, nose, smile and fangs
    b.blob((0.43, 0, 1.80), (0.105, 0, 0), 0.20, 0.135, 'head', fur(0.8, 1.0, FUR_L, 0.55), n=14, k=8, mat=FURM)
    b.blob((0.535, 0, 1.845), (0.035, 0, 0), 0.08, 0.055, 'head', NOSE, n=10, k=6, mat=LEATHM)
    b.tube([(0.495, -0.14, 1.775), (0.53, -0.07, 1.74), (0.542, 0, 1.752), (0.53, 0.07, 1.74), (0.495, 0.14, 1.775)],
           [0.006, 0.013, 0.012, 0.013, 0.006], 'head', MOUTH, n=5, k=13, mat=LEATHM)
    # tufts: crown, brow and cheeks
    for y, x, ln in ((0, 0.10, 0.20), (0.10, 0.02, 0.17), (-0.10, 0.03, 0.16), (0.03, -0.12, 0.17)):
        p = hsurf((x, y, 1.0), 0.94)
        tuft(b, p, p + V((0.07 + x * 0.4, y * 0.5, ln * 0.75)), 0.065, 'head', FUR, FUR_L)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        b.blob((0.585, 0.03, 1.855), (0.008, 0, 0), 0.014, 0.014, 'head', MOUTH, n=6, k=4, mat=LEATHM)       # nostril
        claw(b, (0.515, 0.075, 1.745), (0.545, 0.078, 1.615), 0.034, 'head')                                 # fang
        fb = 'fang' + sfx   # carries the strike effect
        bone(fb, (0.515, 0.075, 1.745), (0.545, 0.078, 1.615), 'head', s)
        for v, o, r in (((0.25, 1.0, -0.45), V((0.01, 0.10, -0.11)), 0.075), ((0.05, 1.0, -0.2), V((-0.02, 0.12, -0.08)), 0.08),
                        ((0.35, 0.9, -0.75), V((0.03, 0.05, -0.12)), 0.07)):
            p = hsurf(v, 0.90)
            tuft(b, p, p + o, r, 'head', FUR, FUR_L)
        # eye: a dark socket, the glowing ball and a highlight
        en = V((0.86, 0.44, 0.10)).normalized()
        ec = hsurf((0.86, 0.42, 0.07), 0.955)
        ax = V((0, 0, 1)) - en * en.z
        b.blob(ec - en * 0.02, ax.normalized() * 0.155, 0.15, 0.05, 'head', mix(FUR_D, MOUTH, 0.22), up=en, n=12, k=7, mat=FURM)
        b.blob(ec + en * 0.01, ax.normalized() * 0.125, 0.118, 0.07, 'head', GLOWC, up=en, n=14, k=8, mat=GLOWM)
        hp = ec + en * 0.068 + V((0.0, -0.035, 0.045))
        b.blob(hp, ax.normalized() * 0.03, 0.028, 0.014, 'head', WHITE, up=en, n=8, k=5, mat=SHINEM)
        # ear: a big cupped leaf, pink inside, on its own bone
        en_ = 'ear' + sfx
        bone(en_, EB, EAR[-1], 'head', s)
        up = V((1.0, 0.50, 0.40))

        def ecol(t, th, co):
            inner = ss(0.05, 0.55, sin(th)) * ss(0.93, 0.70, abs(cos(th)))
            c = mix(fur(0.5, 0.9)(t, th, co), mix(mix(FUR_L, EARIN, ss(0.0, 0.2, t)), FUR_L, 0.25 * ss(0.7, 1.0, t)), inner)
            return mix(c, FUR_D, 0.55 * ss(0.90, 1.0, abs(cos(th))))
        b.tube(EAR, [(0.16, 0.06), (0.32, 0.05), (0.25, 0.04), (0.012, 0.010)], en_, ecol, n=14, k=13, up=up, bend=0.22,
               mat=lambda t, th: SKINM if sin(th) > 0.12 else FURM, capk=1.5)
        b.blob(EB + V((0.0, 0.01, -0.03)), (0, 0.03, 0.08), 0.15, 0.10, 'head', fur(0.4, 0.9), up=up, n=10, k=6, mat=FURM)
        # two rings through the outer rim, a stud higher up
        fine = cr(EAR, 41)
        for t, R in ((0.16, 0.075), (0.30, 0.06)):
            i = int(t * 40)
            tg = (fine[i + 1] - fine[i - 1]).normalized()
            fw = (up - tg * up.dot(tg)).normalized()
            sd = tg.cross(fw)
            if sd.y < 0:
                sd = -sd
            a = kv([(0, 0.16), (0.33, 0.32), (0.67, 0.25), (1, 0.012)], t)
            edge = fine[i] + sd * a + fw * 0.22 * a
            ring(b, edge + sd * R * 0.55 - tg * R * 0.3, sd, fw, R, 0.017, en_)
        i = 22
        b.blob(fine[i] + V((0.09, 0.13, -0.03)), (0.012, 0, 0), 0.024, 0.024, en_, STEEL, n=6, k=4, mat=ARMM)
    b.side = 1

# ------------------------------------------------------------------ arms and legs
SH, EL, HT = V((0.06, 0.43, 1.42)), V((0.13, 0.61, 1.17)), V((0.27, 0.60, 0.90))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa = 'uarm' + sfx, 'farm' + sfx
    bone(ua, SH, EL, 'body', s); bone(fa, EL, HT, ua, s)
    b.tube([SH + V((-0.02, -0.06, 0.03)), SH.lerp(EL, 0.5) + V((0, 0.02, 0)), EL], [0.12, 0.10, 0.09], ua, fur(0.45, 1.0), n=10,
           k=7, mat=FURM)
    b.blob(EL, (EL - SH).normalized() * 0.05, 0.095, 0.095, fa, fur(0.45, 1.0), n=10, k=6, mat=FURM)
    dr = (HT - EL).normalized()
    W_ = EL.lerp(HT, 0.74)
    b.tube([EL, W_], [0.088, 0.075], fa, fur(0.45, 1.0), n=10, k=5, mat=FURM)
    # bracer: red plate with steel rims and a leather band at the wrist
    b.tube([EL.lerp(HT, 0.16), EL.lerp(HT, 0.60)], [0.118, 0.105], fa, plate(0.6), n=12, k=6, e=3.4, mat=ARMM, capk=0.2,
           up=V((0.3, 1, 0.2)))
    b.tube([EL.lerp(HT, 0.60), EL.lerp(HT, 0.72)], [0.092, 0.088], fa, lambda t, th, co: mix(LEATH_D, LEATH, 0.5 + 0.5 * sin(th)),
           n=10, k=3, mat=LEATHM, capk=0.2)
    b.blob(EL.lerp(HT, 0.86), dr * 0.085, 0.09, 0.075, fa, fur(0.5, 1.0), n=10, k=7, mat=FURM, up=Y)
    sd = dr.cross(Y).normalized()
    for o in (-1, 0, 1):
        p = HT + sd * 0.045 * o - dr * 0.03
        claw(b, p, p + dr * 0.12 + sd * 0.03 * o + V((0.03, -0.02, 0)), 0.028, fa)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, ft = 'thigh' + sfx, 'foot' + sfx
    H, A, T = V((0.0, 0.25, 0.80)), V((0.07, 0.26, 0.52)), V((0.33, 0.28, 0.44))
    bone(th_, H, A, 'body', s); bone(ft, A, T, th_, s)
    b.blob(H.lerp(A, 0.62), (A - H) * 0.52, 0.175, 0.18, th_, fur(0.45, 1.0), up=X, n=12, k=8, mat=FURM)
    b.blob(A.lerp(T, 0.42) - Z * 0.01, (T - A) * 0.50, 0.115, 0.075, ft, fur(0.5, 1.0), n=10, k=7, mat=FURM)
    dr = (T - A).normalized()
    for o in (-1, 0, 1):
        p = T + Y * 0.06 * o - dr * 0.05 - Z * 0.01
        claw(b, p, p + dr * 0.13 + Y * 0.035 * o - Z * 0.05, 0.032, ft, mid=p + dr * 0.08 + Y * 0.02 * o + Z * 0.005)

# ------------------------------------------------------------------ wings
# Laid out flat in (span, height) as in the keyframe, then tilted back so the membranes face up and forward toward
# the game camera, raised and swept a little.
WR_ = V((-0.30, 0.20, 1.47))
WTILT, WDIH, WSWEEP = -24, 22, 8
WM = Rz(radians(WSWEEP)) @ Rx(radians(WDIH)) @ Ry(radians(WTILT))

def W(span, h, x=0.0):
    return WR_ + (WM @ V((x, span, h)))

WE = W(0.32, 0.10, -0.03)
WW = W(0.58, 0.47)
WBODY = V((-0.33, 0.22, 0.90))
FING = [[WW, W(1.04, 0.56), W(1.50, 0.38), W(1.84, -0.06)],
        [WW, W(0.98, 0.22), W(1.32, -0.12), W(1.50, -0.50)],
        [WW, W(0.78, 0.04), W(0.93, -0.32), W(0.96, -0.68)]]
WMID = 0.46

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2, w3, w4 = ('wing%d%s' % (i, sfx) for i in (1, 2, 3, 4))
    curves = [cr(f, 31) for f in FING]
    bone(w1, WR_, WE, 'body', s); bone(w2, WE, WW, w1, s)
    bone(w3, WW, along(curves[1], WMID), w2, s); bone(w4, along(curves[1], WMID), curves[1][-1], w3, s)

    def fw(t, co=None):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        return [(w3, 1 - w), (w4, w)]
    wcol = lambda t, th, co: mix(WBONE, WBONE_L, 0.25 + 0.75 * ss(-0.6, 0.9, sin(th)))
    knuck = lambda t, th: 1 + 0.32 * max(ss(0.05, 0.0, abs(t - 0.34)), ss(0.05, 0.0, abs(t - 0.67)), ss(0.06, 0.0, t))
    b.blob(WR_, (WE - WR_).normalized() * 0.09, 0.11, 0.11, 'body', fur(0.4, 0.9), n=10, mat=FURM)
    b.tube([WR_, WE], [0.085, 0.07], w1, wcol, k=5, n=8, mat=FURM, up=X)
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.08, 0.08, w2, WBONE_L, n=8, k=6, mat=FURM)
    b.tube([WE, WW], [0.07, 0.066], w2, wcol, k=7, n=8, mat=FURM, up=X)
    b.blob(WW, (0, 0.03, 0.03), 0.095, 0.095, w2, WBONE_L, n=8, k=6, mat=FURM)
    # thumb claw hooking up over the wrist
    b.tube([WW + WM @ V((0, 0, 0.03)), WW + WM @ V((0.02, -0.02, 0.15)), WW + WM @ V((0.03, 0.04, 0.27)), WW + WM @ V((0.03, 0.13, 0.33))],
           [0.06, 0.052, 0.034, 0.005], w2, bonec, k=11, n=7, mat=BONEM, capk=2.0)
    for i, f in enumerate(FING):
        r0 = 0.056 - 0.005 * i
        b.tube(f, [r0, r0 * 0.82, r0 * 0.66, r0 * 0.48], fw, wcol, k=22, n=7, mat=FURM, capk=1.0, mod=knuck, up=X)
        tip, dr = curves[i][-1], (curves[i][-1] - curves[i][-4]).normalized()
        claw(b, tip - dr * 0.02, tip + dr * 0.24 + V((0.0, -0.04, -0.02)), 0.036, w4, mid=tip + dr * 0.10 + V((0, 0.01, 0)))
    # steel band on the leading finger
    p0, p1 = along(curves[0], 0.30), along(curves[0], 0.38)
    b.tube([p0, p1], [0.068, 0.066], w3, lambda t, th, co: mix(STEEL_D, STEEL, 0.5 + 0.5 * sin(th)), n=8, k=3, e=3.5, mat=ARMM,
           capk=0.2, up=X)
    inner = [WE, WE.lerp(WBODY, 0.5) + V((-0.03, 0.04, 0)), WBODY]
    back = WM @ V((-1, 0, 0))

    def memb(A, B, sag, scallop, t0=0.0):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            tt = tt * (1 - scallop * sin(pi * u) * tt * tt)
            return along(A, tt).lerp(along(B, tt), u) + back * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.6 * abs(cos(pi * u)) ** 3 + 0.18 * sin(t * 9 + u * 5) ** 2)
        c = mix(c, MEMB_D, 0.35 * ss(0.8, 1.0, t))
        return mix(c, MEMB_D, 0.3) if face < 0 else c       # the rear face is a little darker

    def mw(u, t):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        return [(w3, 1 - w), (w4, w)]
    sheet(b, memb(curves[0], curves[1], 0.05, 0.16, 0.03), 10, 8, mw, mcol, MEMBM, size=(0.5, 1.3))
    sheet(b, memb(curves[1], curves[2], 0.04, 0.15, 0.03), 10, 8, mw, mcol, MEMBM, size=(0.5, 1.1))

    def iw(u, t):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        f3, f4 = (1 - u) * (1 - 0.5 * (1 - t)) * (1 - w), (1 - u) * (1 - 0.5 * (1 - t)) * w
        return [(w3, f3), (w4, f4), (w2, (1 - u) * 0.5 * (1 - t)), (w1, u * (1 - 0.6 * t)), ('body', u * 0.6 * t)]
    sheet(b, memb(curves[2], inner, 0.04, 0.13), 10, 10, iw, mcol, MEMBM, size=(0.8, 1.0))
    sheet(b, memb([WBODY, WR_], [WBODY + V((-0.01, 0.02, -0.01)), WE], 0.0, 0.0, 0.04), 4, 4,
          lambda u, t: w1 if u > 0.5 else 'body', mcol, MEMBM, size=(0.4, 0.5))

def build(b):
    raw, count = b.vert, [0]

    def vert(co, color, bn, t):
        count[0] += 1
        return raw(co, color, bn, t)
    b.vert = vert
    build_torso(b)
    build_harness(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
        build_wing(b, s)
    b.side = 1
    print('UNIT vertices', count[0], 'bones', len(unitkit.BONES), flush=True)

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 12, 24, 1.5

def flap(fk, a1, a2, a3, a4, sweep=0.0, pitch=0.0):
    """Wing angles in degrees, positive up, each joint on top of the one before; sweep swings the wing forward;
    pitch (positive = leading edge down) keeps the wing flat when the body leans."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wing1' + sfx] = (Ry(d(pitch)) @ Rx(s * d(a1)) @ Rz(s * d(sweep)),)
        fk['wing2' + sfx] = (Rx(s * d(a2)),)
        fk['wing3' + sfx] = (Rx(s * d(a3)),)
        fk['wing4' + sfx] = (Rx(s * d(a4)),)

def fly(f):
    """Flapping flight, one quick beat per loop: the body leans into the motion and rises on the downstroke, the
    wing joints follow the shoulder one after the other, ears, arms and legs trail and swing behind the beat."""
    w = 2 * pi * (f % NF) / NF
    lean = 17 + 3.0 * sin(w - 0.9)
    fk = {
        'body': (Ry(d(lean)), (0.03 * sin(w - 1.2), 0, -0.085 * sin(w - 0.35))),
        'head': (Ry(d(-13 - 2.5 * sin(w - 0.8))),),
    }
    flap(fk, 4 + 40 * sin(w), -2 + 20 * sin(w - 0.8), -2 + 16 * sin(w - 1.5), 20 * sin(w - 2.2), sweep=5 * cos(w),
         pitch=-0.9 * lean + 6 * cos(w))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        fk['ear' + sfx] = (Ry(d(-9 + 7 * sin(w - 1.7))) @ Rx(s * d(-4 + 5 * sin(w - 1.3))),)
        fk['fang' + sfx] = (Ry(0.0),)
        fk['uarm' + sfx] = (Ry(d(12 + 6 * sin(w - 1.0 - o))) @ Rx(s * d(5 + 5 * sin(w - 0.6))),)
        fk['farm' + sfx] = (Ry(d(-16 + 7 * sin(w - 1.8 - o))),)
        fk['thigh' + sfx] = (Ry(d(20 + 8 * sin(w - 1.2 - o))),)
        fk['foot' + sfx] = (Ry(d(14 + 10 * sin(w - 2.0 - o))),)
    return fk, planted, {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: four wing beats with the body rising on each downstroke and
    drifting slowly up and down, the joints of the wing following one after the other; the head looks to one side
    and back, arms and legs dangle and swing, and the ears twitch twice (frames 18-32)."""
    w = 2 * pi * f / IDLE_FRAMES
    b4 = 4 * w
    twitch = curve([(0, 0, 's'), (18, 0, 's'), (21, 1, 's'), (24, -0.3, 's'), (27, 1, 's'), (30, -0.2, 's'), (33, 0, 's'),
                    (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'body': (Ry(d(4) * osc(w, 0.8) + d(2.5) * osc(b4, 0.9)) @ Rx(d(3) * sin(w)),
                 (0, 0, 0.07 * sin(w) - 0.06 * osc(b4, 0.35))),
        'head': (Rz(d(13) * sin(w)) @ Ry(-d(3) * osc(b4, 0.8)),),
    }
    flap(fk, 30 * sin(b4), 16 * osc(b4, 0.8), 13 * osc(b4, 1.5), 16 * osc(b4, 2.2), sweep=4 * (cos(b4) - 1),
         pitch=5 * (cos(b4) - 1))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        fk['ear' + sfx] = (Ry(d(6 * osc(b4, 1.7) + 16 * twitch)) @ Rx(s * d(4 * osc(b4, 1.3) + 9 * twitch)),)
        fk['fang' + sfx] = (Ry(0.0),)
        fk['uarm' + sfx] = (Ry(d(7 * osc(b4, 1.0 + o) + 6 * osc(w, 1.0))) @ Rx(s * d(4 * osc(b4, 0.6))),)
        fk['farm' + sfx] = (Ry(d(8 * osc(b4, 1.8 + o))),)
        fk['thigh' + sfx] = (Ry(d(9 * osc(b4, 1.2 + o) + 6 * osc(w, 1.5))),)
        fk['foot' + sfx] = (Ry(d(11 * osc(b4, 2.0 + o))),)
    return fk, planted, {}

BITE = 10.0     # pose frame at which the fangs land

def attack(f):
    """Bat Fangs: hovering, the batling rears back with wings and ears thrown up (frames 0-6), dives forward and down
    with the wings beating down and the head snapping onto the target (7-10), holds the bite (to 14) and flutters back
    to rest by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(6, -20, 's'), (10, 24, 'i'), (14, 19, 'o')]))),
                 (c([(6, -0.24, 's'), (10, 0.66, 'i'), (14, 0.58, 'o')]), 0, c([(6, 0.14, 's'), (10, -0.20, 'i'), (14, -0.15, 'o')]))),
        'head': (Ry(d(c([(6, -14, 's'), (9, -20, 's'), (10.5, 10, 'i'), (14, 2, 'o')]))),),
    }
    flap(fk, c([(6, 34, 's'), (10, -38, 'i'), (14, -18, 'o'), (18, 16, 's'), (21, -8, 's')]),
         c([(6, 12, 's'), (10.6, -26, 'i'), (15, -10, 'o'), (19, 10, 's')]),
         c([(6.5, 16, 's'), (11.2, -26, 'i'), (15.5, -10, 'o'), (19.5, 8, 's')]),
         c([(7, 16, 's'), (11.8, -30, 'i'), (16, -10, 'o'), (20, 8, 's')]),
         sweep=c([(6, -12, 's'), (10, 26, 'i'), (14, 18, 'o')]),
         pitch=c([(6, 12, 's'), (10, -22, 'i'), (14, -18, 'o')]))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['ear' + sfx] = (Ry(d(c([(6, 12, 's'), (10, -30, 'i'), (15, -8, 's'), (19, 5, 's')], 0.6)))
                           @ Rx(s * d(c([(6, 8, 's'), (10, -10, 'i')], 0.6))),)
        fk['fang' + sfx] = (Ry(0.0),)
        fk['uarm' + sfx] = (Ry(d(c([(6, 26, 's'), (10, -74, 'i'), (14, -60, 'o')]))) @ Rx(s * d(c([(6, 14, 's'), (10, -6, 'i')]))),)
        fk['farm' + sfx] = (Ry(d(c([(6, -10, 's'), (10.4, -34, 'i'), (14, -24, 'o')]))),)
        fk['thigh' + sfx] = (Ry(d(c([(6, -22, 's'), (10.5, 34, 'i'), (15, 22, 'o')], 0.5))),)
        fk['foot' + sfx] = (Ry(d(c([(6, -14, 's'), (11, 30, 'i'), (16, 14, 'o')], 1.0))),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect: red slashes drawn by the fangs
FXC = (1.0, 0.02, 0.01)

def fang_seg(sfx, out):
    def seg(fr):
        pb = bpy.data.objects['blood_batlingRig'].pose.bones['fang' + sfx]
        h, t = pb.head.copy(), pb.tail.copy()
        dr = (t - h).normalized()
        side = V((0, 1 if sfx == '.L' else -1, 0))
        return h + side * out * 0.4, h + dr * 0.95 + side * out
    return seg

def trails():
    w = (BITE - 3.5 + 1, BITE + 0.75 + 1)       # scene frames of the dive (pose f is frame f + 1)
    return [dict(seg=fang_seg('.L', 0.10), window=w, reach=0.95, sparks=0.035, fade=5.0),
            dict(seg=fang_seg('.R', 0.10), window=w, reach=0.95, sparks=0.035, fade=5.0),
            dict(seg=fang_seg('.L', 0.34), window=w, reach=0.7, sparks=0, fade=3.5, color=(1.0, 0.10, 0.04)),
            dict(seg=fang_seg('.R', 0.34), window=w, reach=0.7, sparks=0, fade=3.5, color=(1.0, 0.10, 0.04))]

UNIT = dict(
    slug='blood_batling',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blood_batling_idle.png',
    describe='a small chubby bat of red fur with huge pink-lined ears, glowing red eyes, two white fangs, spread crimson wings and a spiked dark red harness with a bone skull',
    paint_style='thick fluffy matte crimson red fur painted as many short soft brush-stroked tufts and strands with darker gaps between them, never smooth or glossy, with a paler belly and muzzle, the fur running right up to the eyes with only a thin dark lid line and no dark rings or goggles around them, huge ears pink inside with steel rings, big glowing red eyes, pink nose, two white fangs, dark red armour plates with worn steel rims and bone spikes, a bone skull and glowing red runes on the chest plate, brown leather straps, salmon-red leathery wing membranes on crimson jointed wing fingers with bone claws.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'wing'),
    legs=[],
    frame=((0.0, 0.0, 1.72), 2.55),
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
