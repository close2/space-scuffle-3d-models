"""Nosferatu Shroud (dread faction): the immobile morph stage in which a dread gargoyle hangs in a cocoon of
bat-wing membrane while it becomes the Dread Nosferatu. A floating, pointed cocoon of charcoal wraps with glowing
red seams, two pointed ears poking out near the top, a steel bat pauldron, a small wing strapped across the front,
and two big skeletal bat wings hanging folded at its sides, tied with red straps that carry steel charms.
No Walk, no Attack: Idle and Hatch.
Run: ../kit/unit.sh dread_nosferatu_shroud nopaint stills quick

The keyframe shows the shroud from the front, so the model is built in a local frame (x toward the viewer, y to
the picture's right, z up) that W() turns by AZF about the vertical axis to face the game camera.

The cocoon is one lofted grid whose rows follow the tilted wraps; the row under each wrap is the seam, and where
a seam glows its faces get vertices and a material of their own. The faces are dealt to the bones `shellA`
(picture left) and `shellB`, split along a torn seam down the front, so the Hatch clip opens the cocoon like a
cloak. Inside are a crimson lining on each half and a glowing core."""
import sys, os, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import json
import unitkit as K

# ------------------------------------------------------------------ paint views
# The model is turned by AZF, so the kit's world-axis views are oblique: 'side' looks at the front from a little to
# the picture's left, 'front' is a three-quarter view from the other side. Together they bracket the game camera.
# The kit mirrors the side paint onto the far half, which is wrong for this turned, asymmetric model: no mirror
# here, and a fifth view from straight behind paints the back instead.
_set_views, _write_jobs, _pack = K.set_views, K.write_jobs, Builder.pack_atlas

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    for n in ('side', 'side_body'):
        v = VIEWS[n]
        VIEWS[n] = (*v[:5], False, v[6])
    lo, hi = bounds(ob)
    back = V((-CF, -SF, 0))
    VIEWS['back'] = (V((0, 0, 1)).cross(back), V((0, 0, 1)), 0.0, (lo.z + hi.z) / 2, VIEWS['side'][4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back', None)
    _write_jobs(unit)
    if back is None:
        return
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    turn = {'paint_side': 'a front view, the subject turned a little to the right',
            'paint_side_body': 'a front view, the subject turned a little to the right',
            'paint_front': 'a three-quarter view, the subject turned to the left'}
    for n, t in turn.items():
        jobs[n]['prompt'] = jobs[n]['prompt'].replace('an exact side view', t).replace('an exact front view', t)
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), jobs['paint_front']['ref'][1]],
                          'prompt': jobs['paint_front']['prompt'].replace(turn['paint_front'], 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The ears, the steel ornaments and the small wing are on the far side and NOT visible; we see the plain back of the wrapped cocoon and the backs of the two folded wings')}
    json.dump(jobs, open(p, 'w'), indent=1)

FACING = []   # (chart, fn(face centre) -> the direction its faces must look in)
def pack_atlas(self):
    """The membranes are single sheets, and the kit's normal recalculation may leave them facing away from every
    paint view (the projection only paints faces that look at the camera): turn them before the atlas is packed."""
    for chart, want in FACING:
        for f in chart[2]:
            f.normal_update()
            if f.normal.dot(want(f.calc_center_median())) < 0:
                f.normal_flip()
    _pack(self)

K.set_views, K.write_jobs, Builder.pack_atlas = set_views, write_jobs, pack_atlas

# ------------------------------------------------------------------ frame
AZF = radians(-60)
CF, SF = cos(AZF), sin(AZF)

def W(x, y, z):
    """Local (toward the viewer, picture right, up) to world."""
    return V((x * CF - y * SF, x * SF + y * CF, z))

XL, YL = W(1, 0, 0), W(0, 1, 0)

def RL(axis, deg):
    """Rotation by deg degrees about a world-space axis."""
    return Matrix.Rotation(radians(deg), 4, axis)

# ------------------------------------------------------------------ colours and materials
WRAP_D = L(0.10, 0.09, 0.12); WRAP = L(0.20, 0.18, 0.23); WRAP_L = L(0.32, 0.29, 0.35); WRAP_V = L(0.25, 0.17, 0.25)
CRACK = L(0.20, 0.05, 0.08); RIMRED = L(0.80, 0.12, 0.14)
RED_D = L(0.78, 0.06, 0.10); RED_HOT = L(1.0, 0.30, 0.22)
LIN_D = L(0.13, 0.03, 0.05); LIN_L = L(0.32, 0.05, 0.07)
BONE = L(0.80, 0.74, 0.58); BONE_D = L(0.48, 0.42, 0.35); HORN = L(0.95, 0.90, 0.74)
MEM_D = L(0.14, 0.12, 0.16); MEM = L(0.25, 0.22, 0.27); CRIM = L(0.34, 0.08, 0.11); CRIM_D = L(0.20, 0.07, 0.10)
VEIN = L(0.85, 0.14, 0.16)
STRAP = L(0.82, 0.16, 0.17); STRAP_D = L(0.55, 0.10, 0.12)
STEEL = L(0.44, 0.44, 0.52); STEEL_L = L(0.78, 0.78, 0.86); STEEL_D = L(0.22, 0.21, 0.28)
EAR = L(0.42, 0.36, 0.48); EAR_IN = L(0.72, 0.40, 0.50); FACE = L(0.50, 0.38, 0.48)

MATS = [
    dict(name='Wrap', rough=0.55, coat=0.25, emit=0.10),
    dict(name='Seam', rough=0.40, emit=0.9),
    dict(name='Lining', rough=0.50, emit=0.15),
    dict(name='Bone', rough=0.45, coat=0.3, emit=0.06),
    dict(name='Membrane', rough=0.60, coat=0.15, emit=0.10),
    dict(name='Metal', rough=0.30, coat=0.6, emit=0.05),
    dict(name='Core', rough=0.40, emit=0.30),
]
WRAPM, SEAM, LINING, BONEM, MEMB, METAL, COREM = range(7)

# ------------------------------------------------------------------ cocoon
Z0, CH, CR, DEPTH = 0.40, 2.25, 0.64, 0.92     # tip height, height, radius scale, front-back flattening
NU, NB, RPB = 72, 9, 5                         # columns, wraps, rows per wrap
NV = NB * RPB
V0, V1, TILT = 0.03, 0.985, 0.115
FR = [0.0, 0.09, 0.26, 0.56, 0.87]             # where a wrap's rows lie within it: seam floor, then the swell
LIFT = [-0.014, -0.014, 0.008, 0.026, 0.032]
ZIG = [0, 2, -1, 1, -2, 1, -1, 2, 0]           # the torn front seam, in columns, per wrap
THR = 0.60

def prof(v):
    v = min(max(v, 0.0), 1.0)
    return CR * sin(pi * v ** 1.5) ** 0.6

def coc(az, v, off=0.0, k=1.0):
    """Point on the cocoon: az from the front toward the picture's right, v 0 (tip) to 1 (top)."""
    r = prof(v) * (1 + 0.04 * sin(2 * az + 5 * v)) * k + off
    return W(r * cos(az) * DEPTH, r * sin(az), Z0 + CH * v)

def nrm(az):
    return W(cos(az), sin(az), 0)

def tang(az):
    return W(-sin(az), cos(az), 0)

def row(j):
    band, r = divmod(j, RPB)
    if j == NV:                                 # the top ring closes the last wrap
        return NB - 1, RPB - 1, 1.0
    return band, r, (band + FR[r]) / NB

def vv(az, h):
    return V0 + (V1 - V0) * h ** 0.85 + TILT * sin(pi * h) * sin(az - (2.2 + 4.8 * h))

def glow(az, band):
    return 0.5 + 0.5 * sin(2 * az + band * 2.3 + 2.0)

def half(i, band):
    return 'shellB' if (i - ZIG[min(band, NB - 1)]) % NU < NU // 2 else 'shellA'

def wrap_col(az, j):
    band, r, h = row(j)
    fold = 0.5 + 0.5 * sin(az * 7 + band * 4.1)
    c = mix(WRAP_D, WRAP_L, [0.0, 0.12, 0.45, 0.80, 1.0][r] * 0.8 + 0.2 * fold)
    c = mix(c, WRAP_V, 0.5 * (0.5 + 0.5 * sin(band * 2.7 + az)))
    c = mix(c, WRAP_D, 0.28 * (band % 2))
    c = mix(c, WRAP_D, 0.45 * ss(0.3, 0.0, h))                  # the tip hangs in its own shadow
    if r <= 1:
        c = mix(CRACK, c, 0.30 * r)
        c = mix(c, RIMRED, 0.75 * ss(THR - 0.15, THR + 0.1, glow(az, band)))
    elif r == 2:
        c = mix(c, RIMRED, 0.30 * ss(THR - 0.1, THR + 0.2, glow(az, band)))
    return c

def shell(b):
    circ, hgt = 2 * pi * CR, CH * 1.15
    b.charts.append([circ, hgt, []])
    made = {}

    def vx(i, j, g, kind):
        i %= NU
        key = (i, j, g, kind)
        if key not in made:
            band, r, h = row(j)
            az = 2 * pi * i / NU
            env = ss(0.0, 0.30, h) * ss(1.0, 0.94, h)
            p = coc(az, vv(az, h), LIFT[r] * env)
            col = mix(RED_D, RED_HOT, ss(THR - 0.05, 0.92, glow(az, band))) if kind == 'g' else wrap_col(az, j)
            made[key] = b.vert(p, col, g, j / NV)
        return made[key]
    for j in range(NV):
        band, r, h = row(j)
        for i in range(NU):
            g = half(i, band)
            kind = 'g' if r == 0 and band > 0 and glow(2 * pi * (i + 0.5) / NU, band) > THR else 'w'
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            b.face([vx(a, c, g, kind) for a, c in q], [(a / NU * 9, c / NV * 9) for a, c in q],
                   SEAM if kind == 'g' else WRAPM, [(a / NU * circ, c / NV * hgt) for a, c in q])
    for j, z, band in ((0, Z0 - 0.03, 0), (NV, Z0 + CH + 0.005, NB - 1)):
        pv = {}
        for i in range(NU):
            g = half(i, band)
            if g not in pv:
                pv[g] = b.vert(W(0, 0, z), wrap_col(0.0, j) if j == 0 else WRAP, g, j / NV)
            vs = [vx(i, j, g, 'w'), vx(i + 1, j, g, 'w'), pv[g]]
            b.face(vs if j else vs[::-1], [(0, 0), (1, 0), (0.5, 1)], WRAPM,
                   [(i / NU * circ, j / NV * hgt), ((i + 1) / NU * circ, j / NV * hgt), ((i + 0.5) / NU * circ, j / NV * hgt)])

def sheet(b, pt, col, bone, mat, ku, kv, size=(1.0, 1.0), want=None):
    """A single-layer quad sheet from pt(u, v), u and v in 0..1; want(centre) is the way its faces must look."""
    b.charts.append([size[0], size[1], []])
    if want:
        FACING.append((b.charts[-1], want))
    g = {}
    for j in range(kv + 1):
        for i in range(ku + 1):
            u, v = i / ku, j / kv
            g[i, j] = b.vert(pt(u, v), col(u, v), bone, u)
    for j in range(kv):
        for i in range(ku):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            b.face([g[a] for a in q], [(a / ku, c / kv) for a, c in q], mat,
                   [(a / ku * size[0], c / kv * size[1]) for a, c in q])

def lining(b, s, bone):
    """The crimson inside of one half of the cocoon, seen when it opens."""
    a0, a1 = (0.05, pi - 0.05) if s > 0 else (-0.05, -pi + 0.05)
    sheet(b, lambda u, v: coc(a0 + (a1 - a0) * u, 0.08 + 0.88 * v, k=0.90),
          lambda u, v: mix(mix(LIN_D, LIN_L, 0.5 + 0.5 * sin(11 * v + 5 * u)), VEIN, 0.55 * ss(0.80, 1.0, abs(sin(9 * u + 3 * sin(7 * v))))),
          bone, LINING, 12, 13, (pi * CR * 0.4, CH * 0.4),
          want=lambda c: W(0, 0, c.z) - c)   # no paint view sees it: a small chart is enough

def core(b):
    k = 12
    pts = [W(0, 0, Z0 + CH * (0.08 + 0.74 * (i + 0.5) / k)) for i in range(k)]
    rad = [prof(0.08 + 0.74 * (i + 0.5) / k) * 0.72 for i in range(k)]
    b.tube(pts, rad, 'core', lambda t, th, co: mix(L(0.14, 0.03, 0.06), L(0.40, 0.06, 0.09), 0.5 + 0.5 * cos(2 * th + 5 * t)),   # dark flesh, no neon
           n=12, up=XL, mat=COREM, capk=0.3)

# ------------------------------------------------------------------ wings
def pl(P, u):
    """Point on the polyline P at u in 0..1."""
    x = min(max(u, 0.0), 1.0) * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    return P[i].lerp(P[i + 1], x - i)

SH = (0.25, 2.12, -0.40); EL = (0.46, 2.44, -0.48); WR = (0.42, 2.78, -0.34)   # (outward, up, toward the viewer)
THUMB = [WR, (0.36, 2.96, -0.30), (0.22, 3.00, -0.26), (0.13, 2.88, -0.22)]
F3 = [WR, (0.95, 2.52, -0.32), (1.36, 2.10, -0.18), (1.52, 1.72, -0.04)]
F2 = [WR, (0.88, 2.28, -0.30), (1.20, 1.72, -0.16), (1.34, 1.22, 0.00), (1.34, 0.98, 0.05)]
F1 = [WR, (0.70, 2.20, -0.26), (0.84, 1.80, -0.12), (0.93, 1.30, 0.02), (0.88, 0.74, 0.10), (0.76, 0.48, 0.13)]
F0 = [(0.46, 2.62, -0.40), (0.64, 2.20, -0.44), (0.72, 1.70, -0.44), (0.66, 1.20, -0.38)]

def wp(p, s):
    return W(p[2], s * p[0], p[1])

def bone_col(t, th, co):
    return mix(BONE, BONE_D, 0.40 * (0.5 - 0.5 * sin(th)) + 0.25 * ss(0.9, 1.0, cos(t * 40)))

def finger(b, pts, bone, r0, r1, claw=0.20, cdir=None):
    m = len(pts)
    joints = [i / (m - 1) for i in range(1, m - 1)]
    mod = lambda t, th: 1 + 0.45 * sum(exp(-((t - tj) / 0.035) ** 2) for tj in joints)
    b.tube(pts, [r0 + (r1 - r0) * i / (m - 1) for i in range(m)], bone, bone_col, n=6, k=4 * m - 2, mod=mod, mat=BONEM,
           caps=(True, False))
    d = (pts[-1] - pts[-2]).normalized()
    cd = d if cdir is None else (d + cdir).normalized()
    b.spine(pts[-1] - d * 0.02, pts[-1] + cd * claw, r1 * 1.5, bone, c0=BONE, c1=HORN, mid=pts[-1] + d * claw * 0.55, mat=BONEM)

def membrane(b, A, B, bone, front, seed, sc=0.22, bulge=0.07, ku=11, kv=6):
    rng = random.Random(seed)
    jag = [0.0] + [rng.uniform(0.0, 0.10) for _ in range(kv - 1)] + [0.0]

    def pt(u, v):
        j = min(int(round(v * kv)), kv)
        ue = (0.06 + 0.94 * u) * (1 - sc * sin(pi * v) ** 0.7 - jag[j])
        return pl(A, ue).lerp(pl(B, ue), v) - XL * bulge * sin(pi * v) * sin(pi * min(ue, 1.0))

    def col(u, v):
        c = mix(front[0], front[1], 0.35 + 0.65 * sin(pi * v) * (0.6 + 0.4 * sin(7 * u + seed)))
        c = mix(c, front[2], 0.65 * ss(0.35, 1.0, u))
        return mix(c, VEIN, 0.40 * ss(0.10, 0.0, abs(v - 0.5)) * ss(0.05, 0.3, u))
    sheet(b, pt, col, bone, MEMB, ku, kv, (1.4, 0.7), want=lambda c: XL)

def charm(b, H, bone):
    """A strap hanging from H with a steel hook charm."""
    strap = lambda t, th, co: mix(STRAP, STRAP_D, 0.5 * t)
    b.tube([H, H - Z * 0.20, H - Z * 0.40], [(0.030, 0.009)] * 3, bone, strap, n=6, up=XL, mat=MEMB)
    b.blob(H - Z * 0.42, YL * 0.05, 0.05, 0.03, bone, STEEL_L, up=XL, n=8, k=5, mat=METAL)
    steel = lambda t, th, co: mix(STEEL_D, STEEL_L, 0.25 + 0.75 * abs(cos(th)) ** 2)
    b.tube([H - Z * 0.44, H - Z * 0.50, H - Z * 0.56, H - Z * 0.62, H - Z * 0.72],
           [(0.022, 0.014), (0.080, 0.016), (0.034, 0.014), (0.066, 0.014), (0.004, 0.004)], bone, steel,
           n=8, up=XL, mat=METAL, e=1.6, capk=1.0)

def wing(b, s, S):
    wb, fb, cb = 'wing' + S, 'fing' + S, 'charm' + S
    P = lambda pts: [wp(p, s) for p in pts]
    b.tube(P([SH, EL, WR]), [0.070, 0.054, 0.058], wb, bone_col, n=7, k=8, mat=BONEM)
    b.blob(wp(WR, s), Z * 0.09, 0.075, 0.07, wb, BONE, n=8, k=6, mat=BONEM)
    b.blob(wp(EL, s), Z * 0.08, 0.068, 0.064, wb, BONE, n=8, k=6, mat=BONEM)
    b.tube(P(THUMB), [0.052, 0.046, 0.030, 0.005], wb, lambda t, th, co: mix(BONE, HORN, t), n=6, k=10, mat=BONEM, capk=1.5)
    f3, f2, f1, f0 = P(F3), P(F2), P(F1), P(F0)
    finger(b, f3, fb, 0.042, 0.020, 0.20, -Z * 0.8)
    finger(b, f2, fb, 0.038, 0.019, 0.20)
    finger(b, f1, fb, 0.040, 0.019, 0.22)
    c3, c2, c1, c0 = cr(f3, 16), cr(f2, 16), cr(f1, 16), cr(f0, 16)
    tone = (MEM_D, MEM, mix(CRIM_D, MEM_D, 0.35)) if s < 0 else (MEM_D, mix(MEM, CRIM, 0.35), CRIM_D)
    membrane(b, c3, c2, fb, tone, 3 + s, sc=0.13)
    membrane(b, c2, c1, fb, tone, 7 + s, sc=0.15)
    membrane(b, c1, c0, fb, (MEM_D, mix(MEM, CRIM, 0.35), mix(CRIM_D, MEM_D, 0.5)), 11 + s, sc=0.10, bulge=0.03, kv=4)
    # straps: a wrap round the leading finger, a band sagging to the cocoon, a hanging charm
    K = pl(c1, 0.36)
    kd = (pl(c1, 0.40) - pl(c1, 0.32)).normalized()
    b.blob(K, kd * 0.07, 0.072, 0.072, fb, lambda t, th, co: mix(STRAP_D, STRAP, 0.5 + 0.5 * sin(t * 30)), n=8, k=6, mat=MEMB)
    strap = lambda t, th, co: mix(STRAP, STRAP_D, 0.35 * (0.5 + 0.5 * sin(t * 25)))
    ends = [(K, coc(s * radians(62), 0.60, 0.03), 0.24)]
    if s > 0:
        K3 = pl(c3, 0.42)
        b.blob(K3, (pl(c3, 0.46) - pl(c3, 0.38)).normalized() * 0.06, 0.068, 0.068, fb, STRAP, n=8, k=6, mat=MEMB)
        b.tube([K3, K3.lerp(K, 0.5) + XL * 0.05, K], [(0.030, 0.010)] * 3, fb, strap, n=6, up=XL, mat=MEMB)
        ends.append((K3, coc(s * radians(74), 0.80, 0.03), 0.16))
    for A, C, sag in ends:
        b.tube([A, A.lerp(C, 0.33) - Z * sag, A.lerp(C, 0.70) - Z * sag * 1.1, C], [(0.032, 0.010)] * 4,
               lambda t, co: [(fb, 1 - t), ('shell' + S, t)], strap, n=6, k=9, up=XL, mat=MEMB)
    H = K - YL * s * 0.05 - Z * 0.04
    charm(b, H, cb)
    return H

# ------------------------------------------------------------------ what sits on the cocoon
def steel_col(t, th, co):
    return mix(mix(STEEL_D, STEEL, 0.5 + 0.5 * sin(t * 9)), STEEL_L, 0.8 * abs(cos(th)) ** 3)

def plate(b, az, v, k, bone, spikes):
    """A steel bat plate lying on the cocoon: pointed shield, an ivory spike on top, ivory wing spikes aside."""
    n, sd = nrm(az), tang(az)
    c = coc(az, v, 0.05)
    b.tube([c - Z * 0.36 * k, c - Z * 0.14 * k, c + Z * 0.02 * k, c + Z * 0.14 * k, c + Z * 0.22 * k, c + Z * 0.28 * k + n * 0.02],
           [(0.02 * k, 0.02), (0.15 * k, 0.045), (0.215 * k, 0.055), (0.17 * k, 0.045), (0.07 * k, 0.03), (0.01, 0.01)],
           bone, steel_col, n=10, k=11, up=n, mat=METAL, e=2.6, capk=1.0)
    b.blob(c + n * 0.05, Z * 0.05 * k, 0.045 * k, 0.03, bone, STEEL_L, up=n, n=8, k=5, mat=METAL)
    b.spine(c + Z * 0.20 * k, c + Z * 0.50 * k + n * 0.10 * k, 0.045 * k, bone, c0=STEEL, c1=HORN, mat=BONEM)
    for a, ln in spikes:
        d = sd * cos(radians(a)) + Z * sin(radians(a))
        p = c + sd * 0.12 * k + n * 0.03
        b.spine(p, p + d * ln * k + n * 0.05, 0.05 * k, bone, c0=STEEL_L, c1=HORN, mid=p + d * ln * k * 0.5 + n * 0.06, mat=BONEM)

CLASP = (radians(47), 0.67)
TIPS = [(radians(-42), 0.45), (radians(-28), 0.24), (radians(52), 0.33)]

def small_wing(b, bone):
    """The little wing strapped across the front: three fingers from the clasp, membrane between them."""
    az0, v0 = CLASP

    def on(tip, u, off):
        return coc(az0 + (tip[0] - az0) * u, v0 + (tip[1] - v0) * u, off + 0.035 * sin(pi * u))
    for tip in TIPS:
        pts = [on(tip, u / 8, 0.055) for u in range(9)]
        b.tube(pts, [0.030 - 0.012 * i / 8 for i in range(9)], bone, bone_col, n=5, mat=BONEM, caps=(True, False),
               mod=lambda t, th: 1 + 0.4 * exp(-((t - 0.5) / 0.05) ** 2))
        d = (pts[-1] - pts[-2]).normalized()
        b.spine(pts[-1] - d * 0.02, pts[-1] + d * 0.16 + nrm(tip[0]) * 0.03, 0.028, bone, c0=BONE, c1=HORN, mat=BONEM)
    for (ta, tb), seed in ((TIPS[:2], 1), (TIPS[1:], 2)):
        def pt(u, v, ta=ta, tb=tb):
            ue = (0.08 + 0.92 * u) * (1 - 0.20 * sin(pi * v) ** 0.7)
            tip = (ta[0] + (tb[0] - ta[0]) * v, ta[1] + (tb[1] - ta[1]) * v)
            return on(tip, ue, 0.045)
        col = lambda u, v, seed=seed: mix(mix(mix(mix(MEM, BONE_D, 0.55), WRAP_L, 0.5 * sin(pi * v)), CRIM, 0.40 * ss(0.5, 1.0, u)),
                                          VEIN, 0.6 * ss(0.12, 0.0, abs(v - 0.5)) * ss(0.1, 0.3, u))
        sheet(b, pt, col, bone, MEMB, 9, 6 if seed == 2 else 4, (0.9, 0.5), want=lambda c: c - W(0, 0, c.z))

def head(b):
    """The gargoyle's ears poking out of the wraps, and a patch of its face between them."""
    for az, v, ln, lean, w in ((radians(-8), 0.80, 0.58, 0.25, 0.13), (radians(60), 0.83, 0.50, 0.50, 0.11)):
        n = nrm(az)
        p = coc(az, v, -0.03)
        d = (Z * 0.9 + n * lean).normalized()
        b.tube([p, p + d * ln * 0.5 + n * 0.02, p + d * ln], [(w, 0.035), (w * 0.8, 0.026), (0.008, 0.008)], 'head',
               lambda t, th, co: mix(mix(EAR, EAR_IN, ss(0.0, 0.7, sin(th))), WRAP_D, 0.3 * ss(0.3, 0.0, t)),
               n=8, k=8, up=n, mat=WRAPM, e=1.7, capk=1.2, bend=0.25)
    az, v = radians(24), 0.775
    b.blob(coc(az, v, -0.02), tang(az) * 0.15 - Z * 0.04, 0.10, 0.07, 'head',
           lambda t, th, co: mix(FACE, WRAP_D, 0.6 * ss(0.3, -0.5, sin(th))), up=nrm(az), n=8, k=6, mat=WRAPM)

def build(b):
    del FACING[:]
    bone('root', (0, 0, 0), (0, 0, 0.4), None)
    bone('body', W(0, 0, Z0), W(0, 0, Z0 + 1.0), 'root')
    bone('core', W(0, 0, Z0 + 0.1), W(0, 0, Z0 + 1.1), 'root')
    for S, s in (('A', -1), ('B', 1)):
        bone('shell' + S, W(-0.60, s * 0.02, 0.8), W(-0.60, s * 0.02, 2.2), 'body')
    bone('head', W(0.30, 0.10, 2.10), W(0.35, 0.10, 2.60), 'body')
    for S, s in (('A', -1), ('B', 1)):
        bone('wing' + S, wp(SH, s), wp(WR, s), 'root')
        bone('fing' + S, wp(WR, s), wp(F2[2], s), 'wing' + S)
    shell(b)
    core(b)
    for S, s in (('A', -1), ('B', 1)):
        lining(b, s, 'shell' + S)
        H = wing_hang(s)
        bone('charm' + S, H, H - Z * 0.6, 'fing' + S)
        wing(b, s, S)
    plate(b, radians(-47), 0.745, 1.0, 'shellA', ((18, 0.26), (-18, 0.30), (-55, 0.22)))
    plate(b, CLASP[0], CLASP[1] + 0.03, 0.48, 'shellB', ((150, 0.30), (-150, 0.30)))
    small_wing(b, 'shellB')
    head(b)

def wing_hang(s):
    """Where the charm strap hangs from the leading finger (the charm bone's head)."""
    c1 = cr([wp(p, s) for p in F1], 16)
    return pl(c1, 0.36) - YL * s * 0.05 - Z * 0.04

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)
O = (0, 0, 0)
SIDES = (('A', -1), ('B', 1))

NI = 48
def idle(f):
    """The shroud bobs and sways in the air and breathes; twice a loop the front seam gapes and the glow inside
    shows; the core turns, the ears twitch, the wings sway with lagging fingers, the charms swing."""
    ph = 2 * pi * f / NI
    beat = max(0.0, sin(2 * ph)) ** 2
    fk = {}
    fk['root'] = (RL(XL, 1.8 * sin(ph + 0.8)) @ Rz(radians(2.5) * sin(ph)), (0, 0, 0.06 * sin(ph)))
    fk['body'] = (I4, O)
    scales = {'body': 1 - 0.035 * sin(ph - 0.4) - 0.025 * beat, 'core': 1 + 0.05 * sin(2 * ph)}
    fk['core'] = (Rz(radians(25) * sin(ph)), O)
    fk['head'] = (RL(YL, 4 * sin(2 * ph + 1.0)) @ RL(XL, 3 * sin(ph)), O)
    for S, s in SIDES:
        fk['shell' + S] = (Rz(s * radians(0.5 + 3.0 * beat)), O)
        fk['wing' + S] = (RL(XL, s * 4.0 * sin(ph + 0.5 + 0.4 * s)), O)
        fk['fing' + S] = (RL(XL, s * 5.0 * sin(ph - 0.5 + 0.4 * s)) @ RL(Z, s * 3.0 * sin(ph)), O)
        fk['charm' + S] = (RL(XL, 9 * sin(ph + 1.2 + s)) @ RL(YL, 6 * sin(2 * ph + s)), O)
    return fk, planted, scales

NH = 24
BURST = 9
def hatch(f):
    """Frames 0-9 the shroud swells and shakes, the seam gaping and the wings drawing in; at 9 it bursts: the two
    halves fly open like a cloak, the wings fling wide, the glowing core stretches up out of the opening, the
    ears rise with it, the charms are thrown outward; then everything settles, held open."""
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')], f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 5, 0, 'o')], f)
    op = curve([(BURST, 0, 's'), (BURST + 5, 1.12, 'o'), (BURST + 9, 0.94, 's'), (NH, 1.0, 's')], f)
    fk = {}
    fk['root'] = (RL(XL, 2.2 * shake * sin(f * 2.6)) @ RL(YL, 1.8 * shake * sin(f * 3.4 + 1)),
                  (0, 0, -0.05 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.14, 'o'), (NH, 0.06, 's')], f)))
    fk['body'] = (I4, O)
    scales = {'body': 1 - 0.13 * curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i'), (BURST + 4, 0.15, 'o'), (NH, 0, 's')], f),
              'core': 1 + 0.06 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.36, 'o'), (BURST + 9, 0.18, 's'), (NH, 0.22, 's')], f)}
    fk['core'] = (Rz(radians(70) * op), (0, 0, 0.22 * min(op, 1.0)))
    fk['head'] = (RL(YL, -14 * op + 5 * pre * sin(f * 2.9)), W(0.05 * op, 0, 0.30 * op))
    for S, s in SIDES:
        fk['shell' + S] = (Rz(s * radians(5 * pre * (1 + 0.4 * sin(f * 2.2)) + 62 * op)) @ RL(XL, s * 10 * op), W(0, s * 0.06 * op, 0))
        fk['wing' + S] = (RL(XL, s * (-7 * pre + 30 * op)) @ RL(Z, s * 8 * op), W(0, s * 0.10 * op, 0.04 * op))
        fk['fing' + S] = (RL(XL, s * (-5 * pre + 24 * curve([(BURST + 1, 0, 's'), (BURST + 7, 1.15, 'o'), (NH, 1, 's')], f))), O)
        sw = curve([(BURST, 0, 's'), (BURST + 4, 1, 'o'), (BURST + 9, -0.25, 's'), (BURST + 13, 0.3, 's'), (NH, 0.12, 's')], f)
        fk['charm' + S] = (RL(XL, s * 55 * sw + 6 * shake * sin(f * 2.4 + s)) @ RL(YL, 14 * sw), O)
    return fk, planted, scales

# ------------------------------------------------------------------ the burst
FXC = (1.0, 0.05, 0.04)
HOT = (1.0, 0.32, 0.16)
FB0 = BURST + 1.0
CEN = W(0.15, 0, 1.70)

def ray(i):
    """A ray shooting out of the opening cocoon, fanned in the plane that faces the camera."""
    a = radians(i * 36 + 12)
    dirv = (YL * cos(a) + Z * sin(a) + XL * 0.45).normalized()
    ln = 1.5 if i % 2 else 1.0

    def seg(f):
        u = max(0.0, (f - FB0) / 3.5)
        return CEN + dirv * (0.15 + 0.5 * u), CEN + dirv * (0.30 + ln * u ** 0.7)
    return dict(seg=seg, window=(FB0, FB0 + 3.5), reach=0.9, sparks=0.09, fade=4.5, color=HOT, spark_size=1.5)

def ring(i, f0, z, rmax, life, n=16):
    """One arc of a ring of light spreading from the cocoon."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.30 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = radians(i * 360 / n - 180 / n - 0.4), radians(i * 360 / n + 180 / n + 0.4)
        zz = z + 0.2 * u
        return V((cos(a0) * r, sin(a0) * r, zz)), V((cos(a1) * r, sin(a1) * r, zz))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.22, fade=4.5)

def mote(i):
    """Embers thrown up out of the opening, hanging in the air."""
    a = radians(i * 67 + 10)
    r = 0.35 + 0.6 * ((i * 37) % 10) / 10
    f0 = FB0 + 0.5 + (i % 4)

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = CEN + V((cos(a) * r * u, sin(a) * r * u, 0.3 + 1.0 * u - 0.5 * u * u))
        return p - Z * 0.05, p + Z * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0)

FX = dict(clip='Hatch', color=FXC,
          trails=[ray(i) for i in range(10)] + [ring(i, FB0, 1.55, 1.5, 6.0) for i in range(16)]
          + [ring(i, FB0 + 4, 1.9, 1.0, 5.0) for i in range(16)] + [mote(i) for i in range(8)])

UNIT = dict(
    slug='dread_nosferatu_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/dread_nosferatu_shroud_idle.png',
    describe='a floating pointed cocoon of dark charcoal bat-wing membrane wraps with glowing red seams, two pointed ears poking out near the top, a steel bat-shaped pauldron, a small bony wing strapped across its front, and two large skeletal bat wings with tattered dark membranes hanging folded at its sides, tied with red leather straps that carry steel hook charms',
    paint_style='charcoal and dark violet membrane wraps with glowing red cracks between them, ivory wing bones and claws, tattered charcoal wing membranes with dark crimson undersides and red veins, red leather straps, dark steel bat ornaments with ivory spikes, grey-violet ears with pink insides.',
    materials=MATS,
    build=build,
    limb_bones=('wing', 'fing', 'charm'),
    legs=[],
    frame=((0, 0, 1.62), 2.9),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
    fx=FX,
)
if __name__ == '__main__':
    run(UNIT, __file__)
