"""Vampire Bat-Fiend (slug vampire_bat_fiend): a flying humanoid bat in bone-and-steel armour whose fangs fly off
and ricochet. Run: ../kit/unit.sh vampire_bat_fiend nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ colours and materials
FUR = L(0.34, 0.26, 0.30); FUR_D = L(0.21, 0.16, 0.19); SKIN = L(0.50, 0.37, 0.41)
MEMB = L(0.82, 0.25, 0.22); MEMB_D = L(0.50, 0.14, 0.16); MEMB_L = L(0.93, 0.42, 0.34)
WBONE = L(0.36, 0.24, 0.31); CLAW = L(0.78, 0.66, 0.44); BONEC = L(0.90, 0.82, 0.62); BONE_D = L(0.60, 0.50, 0.34)
METAL = L(0.40, 0.41, 0.45); METAL_L = L(0.66, 0.67, 0.70); METAL_D = L(0.16, 0.16, 0.19)
REDL = L(0.52, 0.12, 0.13); CLOTH = L(0.36, 0.26, 0.17); CLOTH_D = L(0.22, 0.15, 0.10)
PINK = L(0.78, 0.45, 0.46); FANG = L(0.96, 0.93, 0.84); MOUTH = L(0.42, 0.06, 0.07); HORNC = L(0.20, 0.17, 0.17)
GLOWC = L(0.95, 0.16, 0.10)
MATS = [
    dict(name='Hide', rough=0.75, coat=0.0),
    dict(name='Membrane', rough=0.6, coat=0.1),
    dict(name='Glow', color=GLOWC, emit=0.9, rough=0.3),
    dict(name='Leather', rough=0.7, coat=0.05),
    dict(name='Metal', rough=0.4, coat=0.2, metallic=0.75),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.35, coat=0.4, tile=0.35),
    dict(name='Bone', rough=0.5, coat=0.15),
]
HIDE, MEMBM, GLOWM, LEATHER, METALM, HORNM, BONEM = range(7)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

def perp(v, a):
    v, a = V(v), V(a).normalized()
    return (v - a * v.dot(a)).normalized()

def along(curve, t):
    x = max(0.0, min(1.0, t)) * (len(curve) - 1)
    i = min(int(x), len(curve) - 2)
    return curve[i].lerp(curve[i + 1], x - i)

def sheet(b, P, k, m, wf, cf, mat, th=0.014, size=(1.0, 1.0)):
    """A closed two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) ->
    colour with face +1 / -1 for the two sides and 0 for the edges."""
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

def fur(b, base, direction, ln, r, bone_, c0=FUR, c1=FUR_D):
    base, direction = V(base), V(direction).normalized()
    b.spine(base, base + direction * ln, r, bone_, c0=c0, c1=c1, mat=HIDE)

def plate(b, c, n, dn, w, h, bone_, rune=True):
    """A pointed steel shield plate with a dark red inner panel and a glowing zigzag rune, lying on normal n."""
    c, n = V(c), V(n).normalized()
    dn = perp(dn, n)
    sd = n.cross(dn)
    b.tube([c - dn * h * 0.5, c - dn * h * 0.2, c + dn * h * 0.2, c + dn * h * 0.5],
           [(w * 0.75, 0.022), (w, 0.028), (w * 0.8, 0.026), (w * 0.12, 0.012)], bone_, rim(METAL, METAL_L, 0.6),
           up=n, k=9, e=3.5, n=12, mat=METALM, capk=0.5)
    b.tube([c - dn * h * 0.3 + n * 0.018, c + n * 0.022, c + dn * h * 0.3 + n * 0.016],
           [(w * 0.5, 0.012), (w * 0.62, 0.014), (w * 0.2, 0.01)], bone_, mix(REDL, METAL_D, 0.55), up=n, k=7, e=3, n=10, mat=METALM)
    if rune:
        o = c + n * 0.037
        b.tube([o + sd * w * 0.25 - dn * h * 0.16, o - sd * w * 0.2 - dn * h * 0.04, o + sd * w * 0.2 + dn * h * 0.03,
                o - sd * w * 0.12 + dn * h * 0.17], [0.010] * 4, bone_, GLOWC, n=5, mat=GLOWM)

# ------------------------------------------------------------------ torso (leaning forward in flight)
PEL, WAIST, CHEST, NK0 = V((0, 0, 1.45)), V((0.07, 0, 1.66)), V((0.19, 0, 1.90)), V((0.27, 0, 2.06))
TD = (NK0 - PEL).normalized()                 # torso axis
FT = V((TD.z, 0, -TD.x))                      # front of the torso
TP = [PEL - TD * 0.13, PEL, WAIST, CHEST, NK0]
TR = [(0.13, 0.10), (0.215, 0.155), (0.175, 0.13), (0.275, 0.19), (0.19, 0.13)]
TF, TRF = cr(TP, 101), cr(TR, 101)

# Every body part is built in the old leaning, slim coordinates and passes through a transform on the way into the
# mesh (bones likewise): G stands the body up (nose-up about the pelvis) and widens it; about(c, k) also enlarges a
# part about its joint c; fs(c, k) scales in final coordinates (arms, hands), ident leaves final coordinates alone.
LEAN, SXK, SYK = radians(13), 1.30, 1.36

def G(p):
    p = V(p)
    x, z = p.x * SXK, p.z - PEL.z
    return V((x * cos(LEAN) - z * sin(LEAN), p.y * SYK, PEL.z + x * sin(LEAN) + z * cos(LEAN)))

def about(c, k):
    cf = G(c)
    return lambda p: cf + (G(p) - cf) * k

def fs(c, k, inner=None):
    c = V(c)
    return lambda p: (inner or ident)(c + (V(p) - c) * k)

def ident(p):
    return V(p)

def thick(a, b_, k, inner=None):
    """Thickens a limb: scales by k across the axis a -> b_ (in the coordinates the part is built in)."""
    a, ax = V(a), (V(b_) - V(a)).normalized()
    def f(p):
        r = V(p) - a
        al = ax * r.dot(ax)
        return (inner or ident)(a + al + (r - al) * k)
    return f

def head_xf(p):
    """The head: a shorter, broader muzzle than the parts were laid out for, enlarged about the neck."""
    r = V(p) - HC
    t = r.dot(HD)
    if t > 0.06:
        r = r - HD * (t - 0.06) * 0.42
    r.y *= 1.12
    return about(NK0, HEADK)(HC + r)

_xf = [G]

def bone(name, head, tail, parent, s=1):
    unitkit.bone(name, _xf[0](head), _xf[0](tail), parent, s)

def tsurf(tt, y, k=1.06):
    """A point on the front surface of the torso: tt along the axis (0.25 pelvis, 0.5 waist, 0.75 chest), y sideways."""
    i = max(0, min(100, int(round(tt * 100))))
    a, bb = TRF[i]
    x = bb * max(0.0, 1 - min(1.0, abs(y / a)) ** 2.3) ** (1 / 2.3)
    return TF[i] + Y * y * k + FT * x * k

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', PEL, WAIST, 'root')
    bone('chest', WAIST, NK0, 'pelvis')

    def tw(t, co):
        w = ss(0.38, 0.62, t)
        return [('pelvis', 1 - w), ('chest', w)]

    def tcol(t, th, co):
        c = mix(FUR, SKIN, 0.85 * ss(0.15, 0.9, sin(th)) * ss(0.2, 0.45, t) * ss(1.0, 0.8, t))
        c = mix(c, FUR_D, 0.5 * ss(0.3, 1.0, -sin(th)))
        return mix(c, mix(SKIN, FUR_D, 0.5), 0.35 * ss(0.5, 1, sin(th)) * sin(t * pi * 14) ** 8)       # rib and belly lines
    b.tube(TP, TR, tw, tcol, up=FT, k=17, e=2.3, n=18, mat=HIDE)
    # pectorals
    for s in (1, -1):
        b.side = s
        b.blob(tsurf(0.74, 0.10, 0.93), Y * 0.10 + TD * 0.02, 0.085, 0.05, 'chest', mix(FUR, SKIN, 0.75), up=FT, n=10, mat=HIDE)
    b.side = 1
    # belt, chest strap and the diagonal strap from the right shoulder to the left hip
    b.tube([TF[21], TF[30]], [TRF[21] * 1.05, TRF[30] * 1.05], 'pelvis', REDL, up=FT, e=2.3, n=18, caps=(False, False), mat=LEATHER)
    b.tube([TF[57], TF[63]], [TRF[57] * 1.05, TRF[63] * 1.05], 'chest', REDL, up=FT, e=2.3, n=18, caps=(False, False), mat=LEATHER)
    b.blob(tsurf(0.60, 0.07, 1.10), Y * 0.035, 0.03, 0.014, 'chest', rim(METAL, METAL_L, 0.5), up=FT, e=4, n=8, mat=METALM)
    strap = [tsurf(tt, y, 1.07) for tt, y in ((0.99, -0.165), (0.90, -0.13), (0.80, -0.06), (0.70, 0.02), (0.61, 0.10), (0.54, 0.155))]
    b.tube([V((0.14, -0.19, 2.10))] + strap + [V((0.02, 0.19, 1.60))], [(0.036, 0.016)] * 8, 'chest', REDL, up=FT, k=22, e=3, n=8, mat=LEATHER)
    b.blob(tsurf(0.86, -0.10, 1.13), Y * 0.03 + TD * 0.03, 0.032, 0.014, 'chest', rim(METAL, METAL_L, 0.5), up=FT, e=4, n=8, mat=METALM)
    # bone charm on the chest
    c = tsurf(0.70, 0.03, 1.13)
    b.blob(c, TD * 0.085 + Y * 0.02, 0.034, 0.018, 'chest', mix(BONEC, BONE_D, 0.2), up=FT, n=8, mat=BONEM)
    b.blob(c + TD * 0.01, Y * 0.075 - TD * 0.02, 0.03, 0.018, 'chest', BONEC, up=FT, n=8, mat=BONEM)
    # hip armour: buckle plate and two side plates
    plate(b, tsurf(0.27, 0.0, 1.14), FT, (0.1, 0, -1), 0.10, 0.21, 'pelvis')
    for s in (1, -1):
        b.side = s
        plate(b, tsurf(0.24, 0.165, 1.16) + V((0, 0.02, -0.03)), Y * 0.85 + FT * 0.55, (0.1, 0, -1), 0.095, 0.25, 'pelvis')
        # ruff of dark fur round the neck and shoulders
        for ang, ln in ((25, 0.13), (60, 0.15), (95, 0.17), (130, 0.19), (165, 0.20)):
            a = d(ang)
            rad_ = FT * cos(a) + Y * sin(a)
            p = NK0 - TD * 0.03 + rad_ * 0.12
            fur(b, p, rad_ * 0.9 - TD * 0.55, ln, 0.06, 'chest')
            fur(b, p + TD * 0.07 + rad_ * -0.02, rad_ * 0.9 - TD * 0.25, ln * 0.8, 0.05, 'chest', c0=FUR_D, c1=FUR)
        for ang in (110, 150):          # shoulder-blade fur
            a = d(ang)
            rad_ = FT * cos(a) + Y * sin(a)
            fur(b, CHEST + TD * 0.02 + rad_ * 0.2, rad_ - TD * 0.7, 0.14, 0.05, 'chest')
    b.side = 1
    # tattered loincloth: strips of different lengths front and back, each on its own swaying bone
    bone('cloth', (0.16, 0, 1.40), (0.27, 0, 1.0), 'pelvis')
    bone('clothB', (-0.15, 0, 1.38), (-0.26, 0, 1.0), 'pelvis')
    ccol = lambda t, th, co: mix(mix(CLOTH, CLOTH_D, 0.3 + 0.5 * t), CLOTH_D, 0.6 * abs(cos(th)) ** 4)
    for y, ln, w in ((0.0, 0.50, 0.085), (0.085, 0.36, 0.06), (-0.075, 0.42, 0.065), (0.15, 0.27, 0.045), (-0.14, 0.30, 0.05)):
        top = V((0.165 - abs(y) * 0.25, y, 1.42))
        b.tube([top, top + V((0.085, y * 0.15, -ln * 0.45)), top + V((0.10, y * 0.25, -ln * 0.8)), top + V((0.08, y * 0.3, -ln))],
               [(w * 0.8, 0.012), (w, 0.012), (w * 0.8, 0.01), (w * 0.15, 0.006)], 'cloth', ccol, up=X, k=9, e=2.6, n=8, mat=LEATHER, capk=2.0)
    for y, ln, w in ((0.03, 0.46, 0.09), (-0.08, 0.34, 0.07), (0.12, 0.30, 0.055)):
        top = V((-0.14 + abs(y) * 0.2, y, 1.40))
        b.tube([top, top + V((-0.07, y * 0.15, -ln * 0.45)), top + V((-0.10, y * 0.25, -ln * 0.8)), top + V((-0.09, y * 0.3, -ln))],
               [(w * 0.8, 0.012), (w, 0.012), (w * 0.8, 0.01), (w * 0.15, 0.006)], 'clothB', ccol, up=X, k=9, e=2.6, n=8, mat=LEATHER, capk=2.0)

# ------------------------------------------------------------------ head
HC = V((0.45, 0, 2.23))
HD = V((0.93, 0, -0.37)).normalized()         # from the back of the skull to the nose
HF = V((-HD.z, 0, HD.x))                      # brow side
JOPEN = d(24)
HEADK = 1.10

def build_head(b):
    b.side = 1
    bone('neck', NK0, HC - HD * 0.10, 'chest')
    b.tube([NK0 - TD * 0.04, NK0.lerp(HC, 0.5) - HD * 0.03, HC - HD * 0.06], [0.135, 0.12, 0.115], 'neck',
           lambda t, th, co: mix(FUR_D, FUR, 0.5), k=7, n=12, mat=HIDE)
    _xf[0] = head_xf
    bone('head', HC - HD * 0.10, HC + HD * 0.30, 'neck')

    def fcol(t, th, co):
        c = mix(FUR_D, FUR, ss(0.1, 0.4, t))
        c = mix(c, SKIN, 0.8 * ss(0.5, 0.85, t))
        return mix(c, MOUTH, 0.8 * ss(0.62, 0.8, t) * ss(-0.55, -0.9, sin(th)))        # roof of the mouth
    b.tube([HC - HD * 0.17, HC - HD * 0.05, HC + HD * 0.08, HC + HD * 0.20 + HF * 0.025, HC + HD * 0.30 + HF * 0.03],
           [(0.10, 0.10), (0.165, 0.16), (0.155, 0.145), (0.095, 0.07), (0.07, 0.05)], 'head', fcol, up=HF, k=15, n=18, e=2.2,
           mat=HIDE)
    # snub leaf nose and the heavy brow
    b.blob(HC + HD * 0.325 + HF * 0.05, Y * 0.055, 0.04, 0.04, 'head', mix(PINK, SKIN, 0.55), up=HF, n=10, mat=HIDE)
    b.blob(HC + HD * 0.30 + HF * 0.085, HF * 0.035 - HD * 0.01, 0.03, 0.02, 'head', mix(PINK, SKIN, 0.4), up=HD, n=8, mat=HIDE)
    b.blob(HC + HD * 0.20 - HF * 0.045, HD * 0.10, 0.07, 0.03, 'head', MOUTH, up=HF, n=10, mat=HIDE)
    # lower jaw on its own bone, hanging open in a snarl
    jd = HD * cos(JOPEN) - HF * sin(JOPEN)
    ju = HF * cos(JOPEN) + HD * sin(JOPEN)
    J0 = HC + HD * 0.03 - HF * 0.10
    J1 = J0 + jd * 0.25
    bone('jaw', J0, J1, 'head')
    b.tube([J0 - jd * 0.03, J0 + jd * 0.12, J1], [(0.115, 0.05), (0.085, 0.04), (0.055, 0.03)], 'jaw',
           lambda t, th, co: mix(mix(FUR, SKIN, 0.5 * t), MOUTH, 0.85 * ss(0.3, 0.8, sin(th))), up=ju, k=9, n=14, e=2.2, mat=HIDE)
    for i in range(3):          # chin beard
        fur(b, J0 + jd * (0.10 + 0.06 * i) - ju * 0.03, -ju * 0.8 - jd * 0.6, 0.09, 0.035, 'jaw')
    for s in (1, -1):
        b.side = s
        # long upper fangs, short lower fangs, rows of small teeth
        p = HC + HD * 0.275 - HF * 0.005 + Y * 0.042
        b.spine(p, p - HF * 0.15 + HD * 0.015, 0.024, 'head', c0=FANG, c1=FANG, mat=BONEM)
        p = J1 - jd * 0.03 + ju * 0.01 + Y * 0.036
        b.spine(p, p + ju * 0.085, 0.018, 'jaw', c0=FANG, c1=FANG, mat=BONEM)
        for i in range(3):
            p = HC + HD * (0.15 + 0.035 * i) - HF * 0.04 + Y * (0.075 - 0.008 * i)
            b.spine(p, p - HF * 0.05, 0.013, 'head', c0=FANG, c1=FANG, mat=BONEM)
            p = J0 + jd * (0.10 + 0.04 * i) + ju * 0.025 + Y * (0.072 - 0.01 * i)
            b.spine(p, p + ju * 0.04, 0.012, 'jaw', c0=FANG, c1=FANG, mat=BONEM)
        # glowing eyes under dark brows
        ec = HC + HD * 0.125 + HF * 0.075 + Y * 0.078
        en = (HD * 0.7 + HF * 0.45 + Y * 0.5).normalized()
        b.blob(ec + en * 0.05, perp(Y - HD * 0.3, en) * 0.036, 0.036, 0.022, 'head', GLOWC, up=en, n=10, mat=GLOWM)
        b.blob(ec + en * 0.035 + HF * 0.035, perp(Y * 1.0 - HF * 0.45, en) * 0.07, 0.04, 0.035, 'head', FUR_D, up=en, n=10, mat=HIDE)
        # big pointed ears, pink inside
        sfx = '.L' if s > 0 else '.R'
        EB = HC - HD * 0.03 + HF * 0.10 + Y * 0.125
        ET = EB + HF * 0.33 + Y * 0.21 - HD * 0.05
        bone('ear' + sfx, EB, ET, 'head', s)
        en = (HD * 0.85 + Y * 0.35 + HF * 0.1).normalized()
        b.tube([EB - HF * 0.03, EB.lerp(ET, 0.45) + Y * 0.035, ET], [(0.05, 0.022), (0.115, 0.022), (0.008, 0.006)], 'ear' + sfx,
               lambda t, th, co: mix(FUR, PINK, ss(0.0, 0.5, sin(th)) * ss(0.95, 0.55, abs(cos(th)))), up=en, k=11, n=12, e=2.0,
               bend=0.38, capk=2.0, mat=HIDE)
        # ridged horns curving up and in
        HB = HC + HD * 0.03 + HF * 0.135 + Y * 0.065
        b.tube([HB - HF * 0.03, HB + HF * 0.13 + Y * 0.05 - HD * 0.05, HB + HF * 0.26 + Y * 0.06 - HD * 0.12,
                HB + HF * 0.37 + Y * 0.02 - HD * 0.10, HB + HF * 0.44 - Y * 0.02 - HD * 0.02],
               [0.052, 0.044, 0.034, 0.02, 0.004], 'head', lambda t, th, co: mix(HORNC, mix(HORNC, CLAW, 0.5), ss(0.6, 1, t)),
               k=33, n=8, mat=HORNM, capk=2.0, mod=lambda t, th: 1 + 0.16 * sin(t * pi * 9) ** 2 * (1 - t))
        # mane
        for ang, x, ln in ((12, -0.02, 0.13), (50, -0.06, 0.15), (95, -0.10, 0.17), (140, -0.10, 0.17), (172, -0.04, 0.15),
                           (75, 0.03, 0.12), (120, 0.02, 0.13)):
            a = d(ang)
            rad_ = HF * cos(a) + Y * sin(a)
            fur(b, HC + HD * x + rad_ * 0.135, rad_ * 0.8 - HD * 0.75, ln, 0.05, 'head', c0=FUR_D, c1=FUR)
    b.side = 1
    _xf[0] = G

# ------------------------------------------------------------------ arms
SHP = V((0.26, 0.33, 1.98))                    # the shoulder in body coordinates (the pauldron sits on it)
ARMK, HANDK = 1.14, 1.08
SH = G(SHP)                                    # the arm is built in final coordinates, enlarged about the shoulder
EL = SH + V((-0.07, 0.27, -0.31))
WRI = EL + V((0.19, 0.07, -0.28))
HE = WRI + V((0.06, 0.01, -0.13))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    _xf[0] = fs(SH, ARMK)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WRI, ua, s); bone(ha, WRI, HE, fa, s)
    acol = lambda t, th, co: mix(FUR, SKIN, 0.45 * ss(-0.2, 0.8, sin(th)))
    b.blob(SH, (EL - SH).normalized() * 0.07, 0.125, 0.125, 'chest', FUR, n=12, mat=HIDE)
    _xf[0] = thick(SH, EL, 1.3, fs(SH, ARMK))
    b.seg(SH, EL, [(0, (0.085, 0.09)), (0.35, (0.095, 0.10)), (1, (0.065, 0.065))], 9, ua, acol, n=12, mat=HIDE)
    _xf[0] = thick(EL, WRI, 1.22, fs(SH, ARMK))
    b.blob(EL, (WRI - EL).normalized() * 0.04, 0.068, 0.068, fa, FUR, n=10, mat=HIDE)
    b.seg(EL, WRI, [(0, (0.062, 0.062)), (0.3, (0.075, 0.08)), (1, (0.045, 0.05))], 9, fa, acol, n=12, mat=HIDE)
    fd = (WRI - EL).normalized()
    out = perp(Y * 0.8 + Z * 0.5 - X * 0.2, fd)                # outer face of the forearm
    for t in (0.08, 0.2):       # elbow fur
        fur(b, EL.lerp(WRI, t) - fd * 0.02 + out * 0.03 - X * 0.03, -fd * 0.7 + out * 0.5 - X * 0.5, 0.12, 0.04, fa)
    # bracer: steel with red bands, a glowing rune, bone spikes, and red wrappings at the wrist
    B0, B1 = EL.lerp(WRI, 0.30), EL.lerp(WRI, 0.86)
    b.tube([B0, B0.lerp(B1, 0.5), B1], [(0.088, 0.092), (0.082, 0.086), (0.066, 0.07)], fa,
           lambda t, th, co: mix(mix(METAL, METAL_L, 0.5 * ss(0.3, 1, sin(th))), REDL, max(ss(0.14, 0.06, t), ss(0.84, 0.93, t))),
           up=out, k=9, e=3.6, n=14, mat=METALM, capk=0.2)
    sd = fd.cross(out)
    o = B0.lerp(B1, 0.5) + out * 0.092
    b.tube([o - fd * 0.10 + sd * 0.025, o - fd * 0.03 - sd * 0.025, o + fd * 0.03 + sd * 0.025, o + fd * 0.10 - sd * 0.02],
           [0.010] * 4, fa, GLOWC, n=5, mat=GLOWM)
    for t in (0.12, 0.45, 0.78):
        p = B0.lerp(B1, t) + out * 0.07 + sd * 0.05
        b.spine(p, p + out * 0.10 + sd * 0.10 - fd * 0.05, 0.03, fa, c0=BONE_D, c1=BONEC, mat=HORNM)
    b.tube([EL.lerp(WRI, 0.88), EL.lerp(WRI, 0.99)], [0.058, 0.054], fa, lambda t, th, co: mix(REDL, CLOTH, 0.5 + 0.5 * sin(t * 9)),
           n=10, k=5, mat=LEATHER, mod=lambda t, th: 1 + 0.05 * sin(t * pi * 3) ** 2)
    # hand: palm and four curled, clawed fingers plus the thumb
    _xf[0] = fs(WRI, HANDK, fs(SH, ARMK))
    hd_ = (HE - WRI).normalized()
    A = perp(X, hd_)
    PN = hd_.cross(A)
    if PN.y > 0:
        PN = -PN                 # the palm faces inward
    b.tube([WRI, WRI.lerp(HE, 0.6), HE], [(0.05, 0.04), (0.075, 0.04), (0.07, 0.035)], ha, lambda t, th, co: mix(FUR, SKIN, 0.6),
           up=PN, k=7, n=10, mat=HIDE)
    for i in (-1.5, -0.5, 0.5, 1.5):
        p0 = HE + A * i * 0.04 - hd_ * 0.01
        p1 = p0 + hd_ * 0.10 + A * i * 0.025 - PN * 0.01
        p2 = p1 + hd_ * 0.075 + PN * 0.05
        b.tube([p0, p1, p2], [0.024, 0.021, 0.016], ha, mix(FUR, SKIN, 0.7), n=7, k=7, mat=HIDE)
        b.spine(p2 - hd_ * 0.01, p2 + hd_ * 0.03 + PN * 0.10, 0.018, ha, c0=CLAW, c1=BONEC, mid=p2 + hd_ * 0.035 + PN * 0.04, mat=HORNM)
    p0 = WRI.lerp(HE, 0.35) + A * 0.06
    p1 = p0 + A * 0.07 + hd_ * 0.06 + PN * 0.03
    b.tube([p0, p1], [0.026, 0.018], ha, mix(FUR, SKIN, 0.7), n=7, k=5, mat=HIDE)
    b.spine(p1, p1 + hd_ * 0.05 + PN * 0.08 + A * 0.02, 0.018, ha, c0=CLAW, c1=BONEC, mat=HORNM)
    _xf[0] = G

def build_pauldron(b):
    """The right shoulder: a horned beast skull on a steel and red-leather plate."""
    b.side = -1
    _xf[0] = about(SHP, 1.0)
    SH = SHP
    up = (Y * 0.45 + Z).normalized()
    b.blob(SH + V((-0.01, 0.03, 0.075)), Y * 0.19 - Z * 0.07 + X * 0.02, 0.19, 0.05, 'chest', rim(METAL, METAL_L, 0.55), up=up, e=3.2, n=14,
           k=9, mat=METALM)
    b.blob(SH + V((0.0, 0.10, 0.02)), Y * 0.15 - Z * 0.12, 0.16, 0.035, 'chest', rim(REDL, METAL, 0.7), up=(Y + Z * 0.5), e=3.2, n=12,
           mat=METALM)
    SK = SH + V((0.04, 0.05, 0.16))
    sf = V((0.80, 0.42, -0.30)).normalized()          # where the skull looks
    side = sf.cross(Z).normalized()
    su = side.cross(sf).normalized()
    if su.z < 0:
        su = -su
    bcol = lambda t, th, co: mix(BONE_D, BONEC, ss(-0.6, 0.5, sin(th)))
    b.blob(SK, sf * 0.13, 0.115, 0.105, 'chest', bcol, up=su, n=14, k=9, mat=BONEM)
    b.tube([SK + sf * 0.07 - su * 0.02, SK + sf * 0.17 - su * 0.05, SK + sf * 0.25 - su * 0.065],
           [(0.085, 0.06), (0.062, 0.045), (0.045, 0.03)], 'chest', bcol, up=su, k=7, n=12, mat=BONEM)
    for sg in (1, -1):
        b.blob(SK + sf * 0.105 + side * sg * 0.055 + su * 0.02, sf * 0.012, 0.036, 0.04, 'chest', L(0.06, 0.04, 0.05), up=su, n=10, mat=HIDE)
        for i in range(3):
            p = SK + sf * (0.15 + 0.035 * i) - su * 0.085 + side * sg * (0.045 - 0.006 * i)
            b.spine(p, p - su * 0.045, 0.014, 'chest', c0=BONEC, c1=BONE_D, mat=BONEM)
    b.blob(SK + sf * 0.235 - su * 0.035, sf * 0.01, 0.022, 0.026, 'chest', L(0.06, 0.04, 0.05), up=su, n=8, mat=HIDE)
    # the skull's horn standing up, and a smaller one behind
    b.spine(SK + su * 0.07 - sf * 0.02, SK + V((-0.03, 0.03, 0.40)), 0.062, 'chest', c0=BONE_D, c1=BONEC,
            mid=SK + V((-0.04, 0.0, 0.24)), mat=HORNM)
    b.spine(SK - sf * 0.10 + su * 0.04 + side * 0.05, SK - sf * 0.22 + su * 0.20 + side * 0.07, 0.04, 'chest', c0=BONE_D, c1=BONEC, mat=HORNM)
    b.side = 1
    _xf[0] = G

# ------------------------------------------------------------------ legs (dangling; the left one tucked higher)
HIP = G(V((0.0, 0.125, 1.40)))                 # the legs are built in final coordinates
LEGP = {-1: (V((0.19, 0.23, 0.97)), V((-0.06, 0.21, 0.66)), V((0.12, 0.225, 0.47))),
        1: (V((0.42, 0.25, 1.15)), V((0.19, 0.23, 0.84)), V((0.38, 0.245, 0.69)))}

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    K, A, T = LEGP[s]
    _xf[0] = ident
    th_, sh_, ft_ = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, K, 'pelvis', s); bone(sh_, K, A, th_, s); bone(ft_, A, T, sh_, s)
    lcol = lambda t, th, co: mix(FUR, mix(FUR, SKIN, 0.5), ss(0.0, 0.9, sin(th)))
    b.blob(HIP, (K - HIP).normalized() * 0.06, 0.14, 0.14, 'pelvis', FUR, n=12, mat=HIDE)
    _xf[0] = thick(HIP, K, 1.45)
    b.seg(HIP, K, [(0, (0.115, 0.12)), (0.35, (0.115, 0.125)), (1, (0.07, 0.075))], 10, th_, lcol, up=X, n=12, mat=HIDE)
    _xf[0] = thick(K, A, 1.4)
    b.blob(K, (A - K).normalized() * 0.04, 0.075, 0.075, sh_, FUR, n=10, mat=HIDE)
    b.seg(K, A, [(0, (0.07, 0.072)), (0.3, (0.075, 0.085)), (1, (0.042, 0.045))], 10, sh_, lcol, up=X, n=12, mat=HIDE)
    sd_ = (A - K).normalized()
    for t in (0.2, 0.38, 0.56):         # calf fur
        fur(b, K.lerp(A, t) - X * 0.06, -X * 0.8 + sd_ * 0.6, 0.11, 0.04, sh_)
    _xf[0] = thick(A, T, 1.25)
    b.blob(A, (T - A).normalized() * 0.03, 0.05, 0.05, ft_, FUR, n=8, mat=HIDE)
    fd = (T - A).normalized()
    b.tube([A, A.lerp(T, 0.6), T], [(0.045, 0.042), (0.055, 0.04), (0.065, 0.035)], ft_, lambda t, th, co: mix(FUR, SKIN, 0.4 * t),
           k=7, n=10, mat=HIDE)
    dn = perp(-Z, fd)
    for sg in (-1, 0, 1):
        p1 = T + fd * 0.10 + Y * sg * 0.055 + dn * 0.03
        b.tube([T - fd * 0.02 + Y * sg * 0.03, p1], [0.026, 0.019], ft_, mix(FUR, SKIN, 0.5), n=7, k=5, mat=HIDE)
        b.spine(p1 - fd * 0.01, p1 + fd * 0.06 + dn * 0.09, 0.02, ft_, c0=CLAW, c1=BONEC, mid=p1 + fd * 0.055 + dn * 0.03, mat=HORNM)
    b.spine(A - fd * 0.02 + dn * 0.02, A - fd * 0.07 + dn * 0.10, 0.02, ft_, c0=CLAW, c1=BONEC, mat=HORNM)
    _xf[0] = G

# ------------------------------------------------------------------ tail with a blade, curling out to the right
TAILP = [V((-0.10, 0, 1.37)), V((-0.34, -0.03, 1.10)), V((-0.60, -0.14, 0.88)), V((-0.88, -0.36, 0.81)), V((-1.10, -0.62, 0.90)),
         V((-1.20, -0.84, 1.06))]
TAILN = ['tail1', 'tail2', 'tail3', 'tail4']

def build_tail(b):
    b.side = 1
    cuts = [0, 1, 2, 3, 5]
    for i, nme in enumerate(TAILN):
        bone(nme, TAILP[cuts[i]], TAILP[cuts[i + 1]], TAILN[i - 1] if i else 'pelvis')

    def tw(t, co):
        u = t * 5
        ws = []
        for i, (a, bb) in enumerate(((-1, 1), (1, 2), (2, 3), (3, 6))):
            w = ss(a - 0.3, a + 0.3, u) * (1 - ss(bb - 0.3, bb + 0.3, u)) if i else 1 - ss(bb - 0.3, bb + 0.3, u)
            ws.append((TAILN[i], w))
        tot = sum(w for _, w in ws)
        return [(n, w / tot) for n, w in ws]
    b.tube(TAILP, [0.055, 0.042, 0.032, 0.025, 0.02, 0.016], tw,
           lambda t, th, co: mix(mix(FUR, WBONE, t), FUR_D, 0.5 * sin(t * pi * 22) ** 2), k=45, n=10, mat=HIDE,
           mod=lambda t, th: 1 + 0.10 * sin(t * pi * 22) ** 2)
    # the blade: a notched steel crescent
    T0 = TAILP[-1]
    td = (TAILP[-1] - TAILP[-2]).normalized()
    bn = perp(Z - X * 0.3, td)                         # in-plane direction of the cutting edge
    path = [T0 - td * 0.02, T0 + td * 0.12 + bn * 0.05, T0 + td * 0.24 + bn * 0.16, T0 + td * 0.30 + bn * 0.33]
    b.tube(path, [(0.012, 0.03), (0.014, 0.075), (0.012, 0.06), (0.003, 0.006)], 'tail4',
           lambda t, th, co: mix(METAL_D, METAL_L, 0.8 * ss(0.5, 1.0, -sin(th))), up=-bn + td * 0.6, k=13, e=1.6, n=10, mat=METALM, capk=3.0)
    for t in (0.25, 0.5):
        p = along(cr(path, 21), t) + (bn - td * 0.6).normalized() * 0.05
        b.spine(p, p + (bn * 0.4 - td).normalized() * 0.08, 0.022, 'tail4', c0=METAL_D, c1=METAL, mat=METALM)

# ------------------------------------------------------------------ wings
# Built in final coordinates. The wings stand behind the shoulders in a plane that leans back (WU is "up" in that
# plane, WS the span, WN its front face), spread wide and raised as in the artwork: the game camera, high and 60
# degrees off the nose, sees the front of both membranes with the body in front of them.
WR_ = G(V((-0.10, 0.13, 2.00)))                            # wing root on the shoulder blade
WLEAN = radians(30)
WS = V((0.0, 1.0, 0.0))                                    # span
WU = perp((-sin(WLEAN), 0, cos(WLEAN)), WS)                # up the wing
WC = -WU                                                   # chord, toward the trailing edge
WN = WS.cross(WU)
WN = WN if WN.x > 0 else -WN                               # front face
WK = 1.0

def wp(s_, u_, n_=0.0):
    return WR_ + (WS * s_ + WU * u_ + WN * n_) * WK

W_EL, W_WR = wp(0.36, 0.40, -0.06), wp(0.62, 0.86, -0.02)
FTIPS = [wp(2.12, 0.86, -0.10), wp(1.78, 0.02, -0.14), wp(1.12, -0.42, -0.16), wp(0.50, -0.34, -0.12)]
FBOW = [wp(1.34, 1.10, 0.03), wp(1.24, 0.56, 0.02), wp(0.93, 0.28, 0.0), wp(0.62, 0.30, -0.02)]
WBODY = G(V((-0.12, 0.10, 1.62)))

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2 = 'warm' + sfx, 'wfore' + sfx
    _xf[0] = ident
    fn = ['wf%d%s' % (i + 1, sfx) for i in range(4)]
    bone(w1, WR_, W_EL, 'chest', s); bone(w2, W_EL, W_WR, w1, s)
    for i in range(4):
        bone(fn[i], W_WR, FTIPS[i], w2, s)
    wcol = lambda t, th, co: mix(mix(WBONE, FUR_D, 0.5), WBONE, ss(-0.4, 0.7, sin(th)))
    knuckle = lambda t, th: 1 + 0.30 * max(ss(0.05, 0.0, abs(t - 0.36)), ss(0.05, 0.0, abs(t - 0.68)))
    b.blob(WR_, (W_EL - WR_).normalized() * 0.09, 0.09, 0.09, 'chest', FUR, n=10, mat=HIDE)
    b.tube([WR_, WR_.lerp(W_EL, 0.5) + WN * 0.02, W_EL], [0.075, 0.066, 0.056], w1, wcol, k=9, n=10, up=WN, mat=HIDE)
    b.blob(W_EL, (W_WR - W_EL).normalized() * 0.05, 0.068, 0.068, w2, WBONE, n=8, mat=HIDE)
    b.tube([W_EL, W_EL.lerp(W_WR, 0.5) + WN * 0.02, W_WR], [0.056, 0.05, 0.05], w2, wcol, k=9, n=10, up=WN, mat=HIDE)
    b.blob(W_WR, WS * 0.06, 0.075, 0.075, w2, WBONE, n=10, mat=HIDE)
    # the thumb claw standing on the wrist, and a spur on the elbow
    b.spine(W_WR - WC * 0.03, W_WR - WC * 0.36 + WS * 0.10 + WN * 0.05, 0.06, w2, c0=BONE_D, c1=BONEC,
            mid=W_WR - WC * 0.22 - WS * 0.03 + WN * 0.05, mat=HORNM)
    b.spine(W_EL - WC * 0.02, W_EL - WC * 0.16 - WS * 0.10, 0.04, w1, c0=BONE_D, c1=BONEC, mat=HORNM)
    curves = []
    for i in range(4):
        fine = cr([W_WR, FBOW[i], FTIPS[i]], 41)
        curves.append(fine)
        b.tube([W_WR, FBOW[i], FTIPS[i]], [0.05 - 0.004 * i, 0.034, 0.016], fn[i], wcol, k=25, n=8, up=WN, mat=HIDE, capk=1.0, mod=knuckle)
        tip, dr = fine[-1], (fine[-1] - fine[-3]).normalized()
        cl = 1.0 if i == 0 else 0.68          # the leading finger carries the big hook
        b.spine(tip - dr * 0.03, tip + (dr * 0.24 + WC * 0.07) * cl, 0.034 * cl, fn[i], c0=BONE_D, c1=BONEC,
                mid=tip + (dr * 0.13 - WC * 0.01) * cl, mat=HORNM)
    p = along(curves[0], 0.40)
    b.spine(p, p - WC * 0.20 + WS * 0.08, 0.036, fn[0], c0=BONE_D, c1=BONEC, mat=HORNM)
    inner = [W_EL, WR_, WBODY]

    def memb(A, B, sag, scallop, t0, jag):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            tt = tt * (1 - (scallop * sin(pi * u) + 0.045 * max(0.0, sin(u * pi * jag[0] + jag[1])) ** 6) * tt)
            return along(A, tt).lerp(along(B, tt), u) - WN * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.75 * abs(cos(pi * u)) ** 4 + 0.25 * ss(0.75, 1.0, t))
        c = mix(c, MEMB_L, 0.30 * sin(pi * u) ** 2 * ss(0.15, 0.6, t) * ss(1.0, 0.7, t))
        c = mix(c, MEMB_D, 0.45 * max(0.0, sin(u * 17 + t * 6)) ** 10)          # veins
        return mix(c, MEMB_D, 0.45) if face < 0 else c                         # the underside is darker
    for i in range(3):
        sheet(b, memb(curves[i], curves[i + 1], 0.05, 0.17 - 0.02 * i, 0.03, (5 + i, 0.7 * i)), 12, 9,
              lambda u, t, i=i: [(fn[i], 1 - u), (fn[i + 1], u)], mcol, MEMBM, size=(0.7, 1.3))

    def iw(u, t):
        a = ss(0.0, 0.25, t)
        c = ss(0.35, 0.62, t)
        return [(w2, (1 - u) * (1 - a) + u * 0.0), (fn[3], (1 - u) * a), (w1, u * (1 - c)), ('chest', u * c)]
    sheet(b, memb(curves[3], inner, 0.04, 0.10, 0.0, (4, 1.0)), 12, 10, iw, mcol, MEMBM, size=(0.9, 1.3))
    _xf[0] = G

def build(b):
    raw = b.vert
    b.vert = lambda co, color, bn, t: raw(_xf[0](co), color, bn, t)
    _xf[0] = G
    build_torso(b)
    build_head(b)
    build_tail(b)
    build_pauldron(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
        build_wing(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 16, 24, 2.2

def fw(s, a):
    """A wing stroke: the wing of side s swings a degrees forward (toward the nose) about the wing's own up axis."""
    return Matrix.Rotation(-s * d(a), 4, WU)

def fly(f):
    """Forward flight, one wing beat per loop: the wings sweep from high to low with the forearm and the fingers
    lagging the upper arm, the body rises on the downstroke and sinks on the upstroke, and the legs, tail, cloth,
    arms and ears trail and sway behind the body's motion."""
    w = 2 * pi * (f % NF) / NF
    fk = {
        'pelvis': (Ry(d(7) + d(3.0) * sin(w - 0.3)), (0, 0, -0.10 * cos(w - 0.55))),
        'chest': (Ry(d(-3.0) * cos(w - 0.2)),),
        'neck': (Ry(d(-8) + d(2.5) * cos(w - 0.6)),),
        'head': (Ry(d(-6) + d(3.0) * cos(w - 1.0)),),
        'jaw': (Ry(d(4.0) * sin(w - 0.8)),),
        'cloth': (Ry(d(16) + d(9) * sin(w - 1.6)),),
        'clothB': (Ry(d(10) + d(9) * sin(w - 1.9)),),
    }
    for i, n in enumerate(TAILN):
        fk[n] = (Ry(d(3 + 4.5 * sin(w - 1.0 - 0.7 * i))) @ Rz(d((3 + i) * sin(w - 0.5 - 0.6 * i))),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        # the stroke is fore and aft (the wing plane stands up), with a little rise on the back stroke
        fk['warm' + sfx] = (fw(s, -14 - 20 * cos(w)) @ Rx(s * d(9 * cos(w - 0.4))),)
        fk['wfore' + sfx] = (fw(s, -4 - 13 * cos(w - 0.85)),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (fw(s, -3 - (11 + 2 * i) * cos(w - 1.6 - 0.12 * i)),)
        fk['ear' + sfx] = (Ry(d(7 * sin(w - 1.2))),)
        fk['uarm' + sfx] = (Rx(s * d(4 * cos(w - 0.8))) @ Ry(d(10 + 4 * sin(w - 0.9 - o))),)
        fk['farm' + sfx] = (Ry(d(-12 + 6 * sin(w - 1.5 - o))),)
        fk['hand' + sfx] = (Ry(d(8 * sin(w - 2.2 - o))),)
        fk['thigh' + sfx] = (Ry(d(14 + 5 * sin(w - 1.1 - o))),)
        fk['shin' + sfx] = (Ry(d(8 + 7 * sin(w - 1.8 - o))),)
        fk['foot' + sfx] = (Ry(d(8 + 8 * sin(w - 2.5 - o))),)
    return fk, planted, {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hovering at rest, from and to the rest pose: the wings stay spread as in the rest pose and only breathe, twice
    per loop, folding a few degrees back and opening again (upper arm 9, forearm 7, fingers 6 to 9 degrees; `Walk`
    sweeps 40, 26 and 22 to 28), the chest swelling and the body lifting a little with each breath and drifting up
    and down once; the head looks to one side and back, the tail swings wide, cloth, arms and legs dangle and sway.
    One small gesture: the jaws open in a snarl and the ears flatten (frames 18-32)."""
    w = 2 * pi * f / IDLE_FRAMES
    b2 = 2 * w
    up = 0.5 - 0.5 * cos(w)
    oc = lambda x, ph: cos(x - ph) - cos(ph)          # like osc(): 0 at x = 0
    snarl = curve([(0, 0, 's'), (18, 0, 's'), (22, 1, 's'), (27, 0.8, 's'), (32, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Ry(-d(4) * up + d(1.5) * osc(b2, 0.3)) @ Rx(d(3) * sin(w)), (0, 0, 0.07 * sin(w) - 0.03 * oc(b2, 0.55))),
        'chest': (Ry(-d(3.0) * oc(b2, 0.2)),),
        'neck': (Rz(d(5) * sin(w)) @ Ry(d(2.5) * oc(b2, 0.6)),),
        'head': (Rz(d(13) * osc(w, 0.4)) @ Ry(d(3.0) * oc(b2, 1.0) - d(6) * snarl),),
        'jaw': (Ry(d(3.0) * osc(b2, 0.8) + d(20) * snarl),),
        'cloth': (Ry(d(7) * osc(b2, 1.6) + d(6) * osc(w, 1.0)),),
        'clothB': (Ry(d(7) * osc(b2, 1.9) + d(5) * osc(w, 1.4)),),
    }
    for i, n in enumerate(TAILN):
        fk[n] = (Ry(d(3.5 * osc(b2, 1.0 + 0.7 * i))) @ Rz(d((5 + 2 * i) * osc(w, 0.5 + 0.6 * i))),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.5
        fk['warm' + sfx] = (fw(s, 4.5 * oc(b2, 0.0)) @ Rx(s * d(2.0 * oc(b2, 0.4))),)
        fk['wfore' + sfx] = (fw(s, 3.5 * oc(b2, 0.5)),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (fw(s, (3.0 + 0.5 * i) * oc(b2, 0.9 + 0.1 * i)),)
        fk['ear' + sfx] = (Ry(d(6 * osc(b2, 1.2) + 20 * snarl)) @ Rx(s * d(8 * snarl)),)
        fk['uarm' + sfx] = (Rx(s * d(3 * oc(b2, 0.8))) @ Ry(d(4 * osc(b2, 0.9 + o) + 7 * osc(w, 0.8))),)
        fk['farm' + sfx] = (Ry(d(6 * osc(b2, 1.5 + o) - 10 * snarl)),)
        fk['hand' + sfx] = (Ry(d(7 * osc(b2, 2.2 + o))),)
        fk['thigh' + sfx] = (Ry(d(4 * osc(b2, 1.1 + o) + 6 * osc(w, 1.2))),)
        fk['shin' + sfx] = (Ry(d(6 * osc(b2, 1.8 + o))),)
        fk['foot' + sfx] = (Ry(d(7 * osc(b2, 2.5 + o))),)
    return fk, planted, {'hand.L': 1.0, 'hand.R': 1.0}

FIRE = 10.5     # pose frame at which the fangs leave the mouth

def attack(f):
    """Ricochet Fang: the fiend rears back with wings high and jaws gaping (0-7), then snaps forward and down, wings
    and claws sweeping forward and the jaws clapping shut as a pair of glowing fangs flies off (10.5); it holds, then
    settles back to the rest pose by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'pelvis': (Ry(d(c([(7, -15, 's'), (11, 24, 'i'), (15, 18, 'o')]))),
                   (c([(7, -0.20, 's'), (11, 0.42, 'i'), (15, 0.34, 'o')]), 0, c([(7, 0.12, 's'), (11, -0.14, 'i'), (15, -0.08, 'o')]))),
        'chest': (Ry(d(c([(7, -9, 's'), (11, 11, 'i'), (15, 7, 'o')]))),),
        'neck': (Ry(d(c([(7, -12, 's'), (10.5, 12, 'i'), (15, 5, 'o')]))),),
        'head': (Ry(d(c([(7, -18, 's'), (10.5, 12, 'i'), (15, -4, 'o')]))),),
        'jaw': (Ry(d(c([(7, 28, 's'), (10.5, -22, 'i'), (14, -18, 's'), (19, 0, 's')]))),),
        'cloth': (Ry(d(c([(7, -14, 's'), (12, 30, 'i'), (17, -6, 's')], 1.0))),),
        'clothB': (Ry(d(c([(7, -10, 's'), (12, 26, 'i'), (17, -6, 's')], 1.5))),),
    }
    for i, n in enumerate(TAILN):
        fk[n] = (Ry(d(c([(7, -9, 's'), (11.5, 14, 'i'), (17, -4, 's')], 0.8 * i))) @ Rz(d(c([(7, 6, 's'), (12, -8, 'i')], 0.8 * i))),)
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 1.0
        fk['warm' + sfx] = (fw(s, c([(7, -30, 's'), (11, 17, 'i'), (15, 9, 'o')])) @ Rx(s * d(c([(7, 14, 's'), (11, -10, 'i'), (15, -5, 'o')]))),)
        fk['wfore' + sfx] = (fw(s, c([(7, -12, 's'), (11.5, 11, 'i'), (16, 4, 'o')], 0.6)),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (fw(s, c([(7, -10, 's'), (12, 11, 'i'), (17, -3, 's')], 1.2)),)
        fk['ear' + sfx] = (Ry(d(c([(7, -14, 's'), (11, 20, 'i'), (16, -5, 's')], 1.0))),)
        # the arms cock back and out, then rake forward
        fk['uarm' + sfx] = (Rx(s * d(c([(7, 22, 's'), (10.5, -6, 'i'), (14, -2, 'o')], lag)))
                            @ Ry(d(c([(7, 26, 's'), (10.5, -58, 'i'), (14, -46, 'o')], lag))),)
        fk['farm' + sfx] = (Ry(d(c([(7, -30, 's'), (10.8, -34, 'i'), (14, -22, 'o')], lag))),)
        fk['hand' + sfx] = (Ry(d(c([(7, -25, 's'), (11, 30, 'i'), (15, 10, 'o')], lag))),)
        scales['hand' + sfx] = 1 + c([(8, 0.0, 's'), (10, 0.30, 'i'), (12.5, 0.0, 'o')], lag)
        fk['thigh' + sfx] = (Ry(d(c([(7, -16, 's'), (11.5, 30, 'i'), (16, 18, 'o')], lag * 0.5))),)
        fk['shin' + sfx] = (Ry(d(c([(7, 18, 's'), (12, -8, 'i'), (17, 6, 's')], lag * 0.5))),)
        fk['foot' + sfx] = (Ry(d(c([(7, -14, 's'), (12.5, 22, 'i'), (18, -4, 's')], lag * 0.5))),)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: claw trails and the flying fangs
FXC = (1.0, 0.07, 0.04)
GDIR = V((1, 0, -0.22)).normalized()
GS = GDIR.cross(Z).normalized()
GU = GS.cross(GDIR)
GSPEED, GSPIN = 0.36, d(48)                   # units per frame, spin per frame
F0 = FIRE + 1                                 # scene frame of the launch
_launch = []

def bolt_centre(fr):
    if not _launch:     # the first sample is taken at the launch frame: remember where the mouth is
        pb = bpy.data.objects['vampire_bat_fiendRig'].pose.bones['jaw']
        _launch.append(pb.tail.copy())
    return _launch[0] + GDIR * GSPEED * (fr - F0)

def fang(k):
    """One of two curved fangs spiralling round the line of flight, points forward."""
    def seg(fr):
        c = bolt_centre(fr)
        a = GSPIN * (fr - F0) + k * pi
        grow = min(1.0, 0.4 + (fr - F0) / 2.5)
        r = (GS * cos(a) + GU * sin(a)) * 0.15 * grow
        return c + r - GDIR * 0.30 * grow, c + r * 0.25 + GDIR * 0.20 * grow
    return seg

def streak(fr):
    c = bolt_centre(fr)
    return c - GU * 0.04, c + GU * 0.04

def trails():
    out = [dict(seg=streak, window=(F0, 24.5), reach=1.0, sparks=0.06, fade=6.0, color=(1.0, 0.16, 0.08))]
    for k in range(2):
        out.append(dict(seg=fang(k), window=(F0, 24.5), reach=1.0, sparks=0.10 if k == 0 else 0, fade=2.4))
    out.append(dict(bone='hand.L', window=(F0 - 2.5, F0 + 2.5), reach=0.9, sparks=0.04, fade=4.0))
    out.append(dict(bone='hand.R', window=(F0 - 1.5, F0 + 3.5), reach=0.9, sparks=0.04, fade=4.0))
    return out

def red_bloom(path):
    """The kit's bloom, limited to saturated red pixels (the fangs' glow, the eyes and runes): the stock one also
    blooms the pale skull and fangs."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = a * np.clip((r - 0.86) / 0.13, 0, 1) * (np.maximum(g, bl) < 0.28 * r)
    im = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

# Paint reference without wings: from the side the wings are an edge-on streak that makes Flow redraw the whole view,
# so after the normal references the 'side' one is rendered again with the wings masked out.
_refviews = unitkit.render_refviews

def _refviews_side_nowing(ob, cam):
    _refviews(ob, cam)
    keep = dict(unitkit.VIEWS)
    vg = ob.vertex_groups.new(name='paint_wings')
    idx = {g.index for g in ob.vertex_groups if g.name.startswith(('warm', 'wfore', 'wf'))}
    vg.add([v.index for v in ob.data.vertices if any(g.group in idx for g in v.groups)], 1.0, 'REPLACE')
    m = ob.modifiers.new('HideWings', 'MASK')
    m.vertex_group, m.invert_vertex_group = 'paint_wings', True
    unitkit.VIEWS.clear(); unitkit.VIEWS['side'] = keep['side']
    _refviews(ob, cam)
    unitkit.VIEWS.clear(); unitkit.VIEWS.update(keep)
    unitkit.strip([os.path.join(unitkit.OUT, 'paint', 'ref_%s.png' % n) for n in keep], os.path.join(unitkit.OUT, 'paint', 'refs.jpg'), 800, 2)
unitkit.render_refviews = _refviews_side_nowing

UNIT = dict(
    slug='vampire_bat_fiend',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/vampire_bat_fiend_idle.png',
    describe='a flying humanoid bat-fiend with wide crimson membrane wings, horns, big ears, glowing red eyes and long fangs, '
             'wearing a beast-skull pauldron, leather straps, steel bracers and hip plates with glowing red runes',
    paint_style='dark purple-brown fur, lighter purplish skin on chest and hands, crimson leathery wing membranes with dark finger '
                'bones and tan claws, cream bone skull and charms, grey steel plates with dark red panels and glowing red runes, '
                'dark red leather straps, tattered brown loincloth, glowing red eyes, white fangs.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot', 'warm', 'wfore', 'wf'),
    legs=[],
    frame=((0.0, 0.0, 1.88), 2.9),
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
