"""Ghoul Thrall (nocturne_coven): an upright, hunched, gaunt ghoul with red crystal shards growing from its upper
back, long arms with clawed hands, a pickaxe in its right hand and torn crimson rags.
Run: ../kit/unit.sh ghoul_thrall stills clip=Walk clip=Attack"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ paint views
# The pickaxe, the sash and the thigh wrap are not symmetric, so the kit's mirrored side view would paint the
# left half with the right half's picture. The unit is painted from both sides, and from the back as well.
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, ())
    s, f = VIEWS['side'], VIEWS['front']
    VIEWS['side'] = s[:5] + (False, False)
    VIEWS['left'] = (V((-1, 0, 0)), V((0, 0, 1)), -s[2], s[3], s[4], False, False)
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    extra = {n: VIEWS.pop(n) for n in ('left', 'back')}
    _write_jobs(unit)
    VIEWS.update(extra)
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    side, front = jobs['paint_side'], jobs['paint_front']
    ref = lambda n: os.path.join(K.OUT, 'paint', 'ref_%s.png' % n)
    jobs['paint_side']['prompt'] = side['prompt'].replace('an exact side view', 'an exact side view from its right, facing right')
    jobs['paint_left'] = {'ref': [ref('left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('from its right, facing right', 'from its left, facing left')}
    jobs['paint_back'] = {'ref': [ref('back'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face and eyes are NOT visible; we see the bald back of the head, the hunched back with the crystals and the red cloth, the backs of the arms and legs and the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ materials and colours
MATS = [
    dict(name='Flesh', rough=0.62, coat=0.12),
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.22),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.35, coat=0.4, tile=0.35),
    dict(name='Glow', color=L(1.0, 0.10, 0.08), emit=2.2, rough=0.3),
    dict(name='Leather', rough=0.6, coat=0.15),
    dict(name='Metal', rough=0.38, coat=0.2, metallic=0.8),
] + EARTH_MATS
EARTH = (7, 8, 9)
FLESHM, CLOTH, CRYSTAL, HORNM, GLOWM, LEATHER, METAL = range(7)

FLESH = L(0.70, 0.72, 0.68); FLESH_D = L(0.44, 0.47, 0.47); FLESH_L = L(0.83, 0.84, 0.79)
PINK = L(0.60, 0.50, 0.52)
RED = L(0.50, 0.16, 0.19); RED_D = L(0.30, 0.08, 0.11); RED_L = L(0.64, 0.26, 0.28)
LEATH = L(0.40, 0.28, 0.16); LEATH_D = L(0.24, 0.16, 0.09)
BONEC = L(0.88, 0.82, 0.62); TOOTH = L(0.92, 0.86, 0.55); CLAW = L(0.52, 0.44, 0.28)
STEEL = L(0.52, 0.54, 0.58); STEEL_D = L(0.24, 0.25, 0.29)
CRY = L(0.72, 0.05, 0.09); CRY_D = L(0.36, 0.01, 0.04); CRY_L = L(1.0, 0.36, 0.32)
WOOD = L(0.44, 0.30, 0.17)
DARK = L(0.13, 0.08, 0.08)
Y = V((0, 1, 0)); X = V((1, 0, 0))

def flesh(dark=0.5):
    """Pale flesh, darker on the underside of the part."""
    return lambda t, th, co: mix(FLESH, FLESH_D, dark * ss(0.2, -0.8, sin(th)))

LEGF = L(0.64, 0.60, 0.57); LEGF_D = L(0.40, 0.35, 0.35)

def legflesh(t, th, co):
    """Leg flesh where no paint view reaches (behind the hanging hands): the warm grey of the painted skin, with
    a darker underside and a faint muscle streak so it does not show as a flat pale patch."""
    return mix(LEGF, LEGF_D, 0.6 * ss(0.2, -0.8, sin(th)) + 0.18 * sin(th * 3 + t * 5) ** 2)

def cloth(t, th, co):
    return mix(mix(RED, RED_D, 0.5 + 0.5 * sin(t * 37 + th * 2)), RED_L, 0.35 * ss(0.5, 1.0, sin(th)))

def tatter(b, base, tip, w, bone, up, sag=0.0):
    """A torn strip of cloth hanging from base to a pointed tip."""
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.55) + V(up).normalized() * sag
    b.tube([base, base.lerp(mid, 0.6), mid, tip], [(w, 0.016), (w * 0.95, 0.016), (w * 0.7, 0.013), (0.005, 0.005)], bone,
           lambda t, th, co: mix(RED, RED_D, 0.25 + 0.6 * t), up=up, k=9, n=8, mat=CLOTH, capk=1.0)

def wrap(b, p0, p1, keys, t0, t1, bone, up, turns=5):
    """Cloth bandage wound around part of a limb segment."""
    ts = [t0 + (t1 - t0) * i / 20 for i in range(21)]
    b.tube([V(p0).lerp(V(p1), t) for t in ts], [keyed(keys, t) + V((0.014, 0.014)) for t in ts], bone,
           lambda t, th, co: mix(RED, RED_D, 0.5 + 0.5 * sin(t * turns * 2 * pi + th)), up=up, n=14, mat=CLOTH, capk=0.2,
           mod=lambda t, th: 1 + 0.07 * sin(t * turns * 2 * pi + th) ** 2)

def strap(b, p0, p1, keys, t, bone, up, buckle):
    """Leather strap with a steel buckle around a limb segment."""
    p0, p1 = V(p0), V(p1)
    d = (p1 - p0).normalized()
    c = p0.lerp(p1, t)
    r = keyed(keys, t) + V((0.026, 0.026))
    b.tube([c - d * 0.035, c + d * 0.035], [r, r], bone, mix(LEATH, LEATH_D, 0.2), up=up, n=14, mat=LEATHER, e=2.3, capk=0.1)
    bk = V(buckle).normalized()
    b.blob(c + bk * (max(r) + 0.004), d * 0.05, 0.045, 0.016, bone, STEEL, up=bk, e=5, mat=METAL, n=10, k=6)

def ribbon(b, pts, nrms, widths, thick, bone, color, mat, k=30, n=10):
    """A flat band lofted along pts whose flat side faces nrms[i] at each point (the kit's tube has one fixed up)."""
    pts, nrms = cr(pts, k), cr(nrms, k)
    ws = [w[0] for w in cr([V((w, w)) for w in widths], k)]
    arc = [0.0]
    for p0, p1 in zip(pts, pts[1:]):
        arc.append(arc[-1] + (p1 - p0).length)
    circ = 4 * (max(ws) + thick)
    b.charts.append([circ, arc[-1], []])
    rings = []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized()
        nr = (nrms[i] - tg * nrms[i].dot(tg)).normalized()
        sd = tg.cross(nr)
        ring = []
        for j in range(n):
            th = 2 * pi * j / n
            c, s = cos(th), sin(th)
            co = p + sd * copysign(abs(c) ** 0.5, c) * ws[i] + nr * copysign(abs(s) ** 0.5, s) * thick
            ring.append(b.vert(co, color(i / (k - 1), th, co), bone, i / (k - 1)))
        rings.append(ring)
    uv = lambda i, j: (j / n, arc[i] / 0.5)
    auv = lambda i, j: (j / n * circ, arc[i])
    for i in range(k - 1):
        for j in range(n):
            j1 = (j + 1) % n
            b.face((rings[i][j], rings[i][j1], rings[i + 1][j1], rings[i + 1][j]),
                   (uv(i, j), uv(i, j + 1), uv(i + 1, j + 1), uv(i + 1, j)), mat,
                   (auv(i, j), auv(i, j + 1), auv(i + 1, j + 1), auv(i + 1, j)))
    for end in (0, k - 1):
        pv = b.vert(pts[end], color(end / (k - 1), pi / 2, pts[end]), bone, end / (k - 1))
        for j in range(n):
            b.face((rings[end][j], rings[end][(j + 1) % n], pv), (uv(end, j), uv(end, j + 1), uv(end, j + 0.5)), mat,
                   (auv(end, j), auv(end, j + 1), auv(end, j + 0.5)))

# ------------------------------------------------------------------ torso
# The spine rises from the hips and bends forward into the hunched chest; the hump of the upper back sits on top.
TP = [V((-0.14, 0, 0.88)), V((-0.135, 0, 1.00)), V((-0.10, 0, 1.15)), V((-0.03, 0, 1.32)), V((0.05, 0, 1.47)), V((0.13, 0, 1.59))]
TR = [(0.185, 0.15), (0.205, 0.16), (0.15, 0.12), (0.225, 0.185), (0.29, 0.215), (0.20, 0.16)]
TFINE, RFINE = cr(TP, 101), cr(TR, 101)

def tw(t, co):
    a, c = ss(1.00, 1.14, co.z), ss(1.28, 1.42, co.z)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def tz(z):
    """Torso parameter at height z."""
    return min(range(101), key=lambda i: abs(TFINE[i].z - z)) / 100

def tframe(t):
    """Centre, axis, front direction and radii (across, front-back) of the torso at t."""
    i = max(1, min(99, int(t * 100)))
    tg = (TFINE[i + 1] - TFINE[i - 1]).normalized()
    return TFINE[i], tg, (X - tg * X.dot(tg)).normalized(), RFINE[i]

def tsurf(z, phi, out=0.0):
    """Point on the torso at height z and angle phi (degrees: 0 left, 90 front, 180 right, 270 back) and its normal."""
    c, tg, fr, r = tframe(tz(z))
    cs, sn = cos(radians(phi)), sin(radians(phi))
    x = copysign(abs(cs) ** (2 / 2.2), cs) * r[0]
    y = copysign(abs(sn) ** (2 / 2.2), sn) * r[1]
    n = (Y * x / r[0] ** 2 + fr * y / r[1] ** 2).normalized()
    return c + Y * x + fr * y + n * out, n

HUMP = V((-0.08, 0, 1.59))

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (-0.135, 0, 0.95), (-0.10, 0, 1.14), 'root')
    bone('spine', (-0.10, 0, 1.14), (-0.01, 0, 1.36), 'pelvis')
    bone('chest', (-0.01, 0, 1.36), (0.10, 0, 1.57), 'spine')
    bone('neck', (0.12, 0, 1.56), (0.29, 0, 1.57), 'chest')

    def ribband(t, th):
        return ss(0.47, 0.55, t) * ss(0.84, 0.74, t) * ss(0.25, 0.55, abs(cos(th)) + 0.35 * ss(0.62, 0.5, t) * max(0.0, sin(th)))

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.9, 0.1, sin(th)))
        c = mix(c, FLESH_D, 0.65 * ribband(t, th) * sin(t * pi * 26) ** 2)
        c = mix(c, FLESH_D, 0.45 * ss(0.5, 0.28, t) * ss(0.12, 0.3, t) * ss(0.5, 1.0, sin(th)))        # sunken belly
        c = mix(c, FLESH_D, 0.5 * ss(0.985, 1.0, sin(th)) * ss(0.25, 0.5, t))                              # midline
        return mix(c, FLESH_L, 0.45 * ss(0.72, 0.9, t) * ss(0.2, 0.9, sin(th)))

    def ribs(t, th):
        return 1 + 0.045 * ribband(t, th) * sin(t * pi * 26) ** 2
    b.tube(TP, TR, tw, col, k=45, n=28, e=2.2, mod=ribs, mat=FLESHM, up=X)
    # hump of the upper back, where the crystals break through
    b.blob(HUMP, (0.07, 0, 0.18), 0.245, 0.17, 'chest',
           lambda t, th, co: mix(FLESH, mix(PINK, FLESH_L, 0.5), 0.6 * ss(1.62, 1.76, co.z)), up=(-1, 0, 0.35), n=20, k=12, e=2.2, mat=FLESHM)
    for s in (1, -1):
        b.side = s
        # the muscle from neck to shoulder, shoulder blade, hip bone
        b.blob((0.05, 0.20, 1.565), (0.0, 0.12, -0.02), 0.10, 0.05, 'chest', flesh(0.3), up=Z, n=12, k=8, mat=FLESHM)
        b.blob((-0.17, 0.17, 1.44), (0.0, 0.05, 0.10), 0.07, 0.045, 'chest', FLESH, up=(-1, 0.3, 0), n=10, k=7, mat=FLESHM)
        b.blob((-0.05, 0.165, 1.02), (0.06, 0.0, 0.02), 0.05, 0.045, 'pelvis', FLESH_L, up=(0.3, 1, 0), n=10, k=7, mat=FLESHM)
    b.side = 1
    # vertebrae showing along the lower back
    for z in (1.00, 1.07, 1.14, 1.21, 1.28, 1.35):
        p, n = tsurf(z, 270, -0.008)
        b.blob(p, Z * 0.032, 0.034, 0.03, tw, FLESH_L, up=n, n=8, k=6, mat=FLESHM)
    b.tube([(0.09, 0, 1.545), (0.19, 0, 1.555), (0.31, 0, 1.56)], [(0.125, 0.115), (0.105, 0.10), (0.095, 0.095)], 'neck',
           flesh(0.7), k=7, n=14, mat=FLESHM)

def build_rags(b):
    """The cloth over the hump, the sash across the chest and the strap under it."""
    b.side = 1
    # mantle: covers the back and the right of the hump, the flesh with the crystals shows above and in front
    b.blob(HUMP + V((-0.03, -0.03, -0.02)), (0.06, 0, 0.18), 0.30, 0.21, 'chest', cloth, up=(-1, -0.1, 0.35), n=20, k=12,
           e=2.2, mat=CLOTH)
    for y, x, ln in ((-0.31, -0.02, 0.20), (-0.27, -0.16, 0.26), (-0.12, -0.27, 0.30), (0.03, -0.29, 0.24), (0.15, -0.25, 0.18)):
        tatter(b, (x, y, 1.47), (x * 1.04, y * 1.03, 1.47 - ln), 0.07, 'chest', V((x + 0.08, y, 0)).normalized())
    # sash: from the right shoulder down across the chest to the left flank and up the back
    path = [(1.63, 152), (1.56, 128), (1.47, 100), (1.385, 70), (1.31, 38), (1.275, 5), (1.29, -30), (1.34, -62), (1.41, -88)]
    pn = [tsurf(z, phi, 0.012) for z, phi in path]
    ribbon(b, [p for p, n in pn], [n for p, n in pn], [0.075, 0.095, 0.105, 0.105, 0.09, 0.08, 0.08, 0.085, 0.09], 0.016, tw,
           cloth, CLOTH)
    for (z, phi), ln in (((1.36, 96), 0.20), ((1.325, 76), 0.25), ((1.28, 55), 0.17), ((1.245, 30), 0.21)):
        p, n = tsurf(z, phi, 0.025)
        tatter(b, p, p + n * 0.03 - Z * ln, 0.05, tw, n)
    # leather strap around the lower ribs
    c, tg, fr, r = tframe(tz(1.245))
    b.tube([c - tg * 0.022, c + tg * 0.022], [r * 1.04 + V((0.008, 0.008))] * 2, tw, mix(LEATH, LEATH_D, 0.3), n=24, e=2.2,
           mat=LEATHER, capk=0.1, up=X)

def build_crystals(b):
    b.side = 1
    shards = [((-0.07, 0.00, 1.755), (-0.22, 0.03, 1), 0.44, 0.078), ((0.03, 0.09, 1.745), (0.22, 0.34, 1), 0.31, 0.058),
              ((-0.16, -0.08, 1.72), (-0.60, -0.26, 1), 0.34, 0.060), ((0.01, -0.11, 1.735), (0.16, -0.50, 1), 0.28, 0.050),
              ((-0.13, 0.11, 1.72), (-0.42, 0.50, 1), 0.25, 0.048), ((-0.22, 0.02, 1.68), (-0.95, 0.10, 1), 0.23, 0.044),
              ((0.09, -0.02, 1.72), (0.62, -0.08, 1), 0.19, 0.040), ((-0.06, 0.20, 1.68), (0.0, 1.0, 0.8), 0.14, 0.032),
              ((0.02, -0.20, 1.67), (0.2, -1.0, 0.7), 0.13, 0.030), ((-0.20, -0.17, 1.64), (-0.6, -1.0, 0.8), 0.13, 0.028)]
    for i, (base, d, ln, r) in enumerate(shards):
        base, d, ln, r = V(base) - Z * 0.02, V(d).normalized(), ln * 0.78, r * 0.9

        def col(t, th, co, i=i):
            c = mix(CRY_D, CRY, ss(0.0, 0.5, t))
            return mix(c, CRY_L, 0.6 * ss(0.6, 1.0, t) + 0.25 * max(0.0, cos(th * 3 + i)))
        b.tube([base - d * 0.07, base + d * ln * 0.12, base + d * ln * 0.68, base + d * ln],
               [r * 0.7, r, r * 0.92, 0.004], 'chest', col, n=6, mat=CRYSTAL, capk=0.2, up=d.orthogonal(), S=0.3)
        for f in b.charts[-1][2]:
            f.smooth = False   # facets
        # torn skin around the root
        b.blob(base - d * 0.035, d.orthogonal().normalized() * r * 1.5, r * 1.5, 0.03, 'chest', PINK, up=d, n=8, k=6, mat=FLESHM)

# ------------------------------------------------------------------ head
# The head is modelled in its own space (HC centre, HD nose direction, HF up) and placed by HX: pushed forward
# in front of the chest and pitched down, as the hunched ghoul carries it.
HD = V((0.96, 0, -0.28)).normalized()
HF = V((0.28, 0, 0.96)).normalized()
HC = V((0.86, 0, 1.52))
JAW_OPEN = radians(24)
JP = HC - HD * 0.02 - HF * 0.17
JD = HD * cos(JAW_OPEN) - HF * sin(JAW_OPEN)
JF = HF * cos(JAW_OPEN) + HD * sin(JAW_OPEN)
HEAD_AT, HEAD_SIZE, HEAD_PITCH = V((0.41, 0, 1.555)), 0.79, radians(-9)

def HX(p):
    return HEAD_AT + (Ry(HEAD_PITCH) @ (V(p) - HC)) * HEAD_SIZE

def hp(along, up=0.0, side=0.0):
    return HC + HD * along + HF * up + Y * side

def build_head(b):
    b.side = 1
    bone('head', (0.29, 0, 1.57), HX(HC + HD * 0.30), 'neck')
    bone('jaw', HX(JP), HX(JP + JD * 0.30), 'head')
    plain = b.vert
    b.vert = lambda co, color, bone_, t: plain(HX(co), color, bone_, t)

    def col(t, th, co):
        c = mix(FLESH_D, FLESH, ss(-0.5, 0.3, sin(th)))
        return mix(c, FLESH_L, 0.6 * ss(0.5, 1.0, sin(th)))
    # cranium, then the short upper jaw below and in front of it
    b.tube([hp(-0.215), hp(-0.13, 0.01), hp(-0.01, 0.015), hp(0.10, 0.0), hp(0.175, -0.03)],
           [(0.08, 0.08), (0.185, 0.18), (0.21, 0.205), (0.185, 0.175), (0.12, 0.10)], 'head', col,
           up=HF, k=18, n=20, e=2.15, mat=FLESHM, capk=0.3)
    b.tube([hp(0.06, -0.10), hp(0.17, -0.095), hp(0.225, -0.095), hp(0.262, -0.10)],
           [(0.13, 0.07), (0.13, 0.075), (0.115, 0.07), (0.085, 0.055)], 'head',
           lambda t, th, co: mix(FLESH, FLESH_D, 0.3 + 0.5 * ss(0.3, -0.6, sin(th))), up=HF, k=9, n=14, e=2.3, mat=FLESHM)
    # brow ridge, cheekbones, nose holes
    b.tube([hp(0.165, 0.075, -0.17), hp(0.215, 0.10, -0.06), hp(0.205, 0.085, 0), hp(0.215, 0.10, 0.06), hp(0.165, 0.075, 0.17)],
           [0.022, 0.03, 0.024, 0.03, 0.022], 'head', FLESH, k=11, n=8, mat=FLESHM, up=HF)
    for s in (1, -1):
        b.side = s
        b.blob(hp(0.19, -0.055, 0.135), HD * 0.08, 0.04, 0.04, 'head', FLESH_L, n=8, k=6, mat=FLESHM)
        b.blob(hp(0.268, -0.065, 0.026), HF * 0.03, 0.018, 0.014, 'head', DARK, up=HF, n=8, k=5, mat=CLOTH)
        # eye socket and glowing eye
        n = (HD * 0.9 + HF * 0.25 + Y * 0.35).normalized()
        e = hp(0.185, 0.02, 0.095)
        b.blob(e - HF * 0.01, n.cross(HF).normalized() * 0.088, 0.085, 0.04, 'head', DARK, up=n, n=12, k=8, mat=CLOTH)
        b.blob(e + n * 0.03 - HF * 0.01, n.cross(HF).normalized() * 0.034, 0.034, 0.02, 'head', CRY, up=n, n=10, k=6, mat=GLOWM)
        # pointed ear
        b.tube([hp(0.0, -0.02, 0.19), hp(-0.07, 0.01, 0.255), hp(-0.15, 0.03, 0.30)], [(0.035, 0.018), (0.06, 0.018), (0.005, 0.005)],
               'head', lambda t, th, co: mix(PINK, FLESH, t), up=(1, 0.6, 0), k=8, n=8, mat=FLESHM, capk=1.0)
        # jaw hinge
        b.blob(JP + Y * 0.115 + HD * 0.02, HF * 0.08, 0.04, 0.05, 'head', FLESH_D, up=HD, n=8, k=6, mat=FLESHM)
        # upper teeth on an arc under the muzzle; the third is the fang
        for i, a in enumerate((9, 27, 45, 62, 80)):
            p = hp(0.16, -0.135) + HD * 0.10 * cos(radians(a)) + Y * 0.10 * sin(radians(a))
            ln = 0.105 if i == 2 else 0.06
            b.spine(p + HF * 0.02, p - HF * ln + HD * 0.01, 0.021 if i == 2 else 0.017, 'head', c0=TOOTH, c1=BONEC, mat=HORNM)
        # lower teeth
        for i, a in enumerate((12, 34, 55, 76)):
            p = JP + JD * 0.15 + JF * 0.02 + JD * 0.09 * cos(radians(a)) + Y * 0.085 * sin(radians(a))
            ln = 0.09 if i == 1 else 0.055
            b.spine(p - JF * 0.01, p + JF * ln, 0.019 if i == 1 else 0.016, 'jaw', c0=TOOTH, c1=BONEC, mat=HORNM)
    b.side = 1
    # dark mouth: roof on the skull, floor and tongue on the jaw
    b.blob(hp(0.13, -0.125), HD * 0.14, 0.10, 0.04, 'head', L(0.22, 0.04, 0.05), up=HF, n=10, k=7, mat=CLOTH)
    b.tube([JP - JD * 0.03, JP + JD * 0.10, JP + JD * 0.20, JP + JD * 0.255],
           [(0.125, 0.04), (0.125, 0.045), (0.105, 0.042), (0.06, 0.03)], 'jaw',
           lambda t, th, co: mix(mix(FLESH_D, FLESH, ss(0.3, -0.5, sin(th))), L(0.25, 0.05, 0.06), ss(0.5, 0.9, sin(th))),
           up=JF, k=10, n=14, e=2.4, mat=FLESHM)
    b.blob(JP + JD * 0.14 + JF * 0.04, JD * 0.08, 0.05, 0.02, 'jaw', L(0.55, 0.16, 0.18), up=JF, n=8, k=6, mat=CLOTH)
    b.vert = plain

# ------------------------------------------------------------------ arms
# Left-side coordinates; the right arm is the mirror image except for its wrist, which hangs straighter to carry
# the pickaxe.
SH, EL = V((0.02, 0.375, 1.52)), V((-0.13, 0.57, 1.15))
WRIST = {1: V((0.16, 0.60, 0.84)), -1: V((0.07, 0.62, 0.80))}
HAND_D = {1: V((0.30, -0.04, -0.95)).normalized(), -1: V((-0.30, -0.03, -0.95)).normalized()}
PICK_D = V((0.72, 0.07, -0.69)).normalized()          # along the handle, from the fist to the head
HAND_LEN = 0.30

def hand(b, wr, d, pn, bone_, grip):
    """A large hand hanging from the wrist along d, its claws curling toward pn; grip closes it into a fist."""
    wa = d.cross(pn).normalized()
    pn = wa.cross(d).normalized()
    skin = lambda t, th, co: mix(FLESH, PINK, 0.35 + 0.5 * t)
    b.blob(wr + d * 0.105, d * 0.115, 0.088, 0.042, bone_, skin, up=pn, n=12, k=8, mat=FLESHM)
    for o in (-1.5, -0.5, 0.5, 1.5):
        base = wr + d * 0.185 + wa * o * 0.046
        d1 = (d + wa * o * 0.13 + pn * (0.55 if grip else 0.12)).normalized()
        l1 = 0.105 * (1 - 0.06 * abs(o))
        mid = base + d1 * l1
        d2 = ((pn * 1.0 - d * 0.35) if grip else (d * 0.55 + pn * 0.85 + wa * o * 0.05)).normalized()
        tip = mid + d2 * 0.085
        b.tube([base, mid, tip], [0.027, 0.024, 0.019], bone_, skin, k=7, n=8, mat=FLESHM)
        d3 = ((-d * 1.0 + pn * 0.1) if grip else (pn * 1.0 - d * 0.15)).normalized()
        b.spine(tip - d2 * 0.015, tip + d2 * 0.035 + d3 * (0.03 if grip else 0.075), 0.019, bone_, c0=CLAW, c1=BONEC,
                mid=tip + d2 * 0.035, mat=HORNM)
    base = wr + d * 0.07 - wa * 0.078
    dt = (d * 0.6 - wa * 0.55 + pn * (0.75 if grip else 0.35)).normalized()
    tip = base + dt * 0.105
    b.tube([base, tip], [0.03, 0.021], bone_, skin, k=5, n=8, mat=FLESHM)
    d3 = (dt * 0.5 + pn + wa * (0.8 if grip else 0.0)).normalized()
    b.spine(tip - dt * 0.015, tip + d3 * 0.065, 0.019, bone_, c0=CLAW, c1=BONEC, mat=HORNM)
    return wr + d * 0.215 + pn * 0.052     # where a gripped handle passes

def pickaxe(b, g, bone_):
    """Miner's pick: wooden handle through the fist at g, steel head with a long curved pick and a short poll."""
    h = PICK_D
    up = (Z - h * Z.dot(h)).normalized()
    butt, top = g - h * 0.20, g + h * 0.47
    b.tube([butt, top], [0.03, 0.028], bone_, lambda t, th, co: mix(WOOD, LEATH_D, 0.4 * sin(t * 40) ** 2), n=8, mat=LEATHER, k=6)
    b.blob(butt, h * 0.03, 0.038, 0.038, bone_, LEATH_D, n=8, k=5, mat=LEATHER)
    b.tube([butt.lerp(top, 0.08), butt.lerp(top, 0.22)], [0.034, 0.034], bone_, cloth, n=8, mat=CLOTH, k=5)
    hc = top - h * 0.03
    b.tube([hc - h * 0.055, hc + h * 0.055], [(0.045, 0.05), (0.045, 0.05)], bone_, STEEL_D, n=8, e=5, mat=METAL, up=up, capk=0.3)
    b.tube([hc + up * 0.12, hc + up * 0.05, hc, hc - up * 0.13 - h * 0.02, hc - up * 0.26 - h * 0.085, hc - up * 0.335 - h * 0.17],
           [(0.03, 0.035), (0.034, 0.04), (0.036, 0.045), (0.03, 0.036), (0.02, 0.026), (0.004, 0.006)], bone_,
           lambda t, th, co: mix(STEEL, STEEL_D, ss(0.75, 0.2, t) * 0.6 + 0.3 * ss(0.3, -0.5, sin(th))), k=17, n=8, e=4,
           mat=METAL, up=h, capk=1.2)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    WR, hd = WRIST[s], HAND_D[s]
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, WR + hd * HAND_LEN, fa, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    # big bony shoulder, then the upper arm with its biceps
    b.blob(SH + V((-0.01, 0.01, 0.0)), (0.0, 0.065, -0.07), 0.135, 0.125, ua,
           lambda t, th, co: mix(FLESH, FLESH_L, 0.5 * ss(1.45, 1.62, co.z)), up=X, n=14, k=9, mat=FLESHM)
    uk = [(0, (0.10, 0.10)), (0.4, (0.103, 0.113)), (0.85, (0.074, 0.078)), (1, (0.072, 0.072))]
    b.seg(SH, EL, uk, 12, ua, flesh(0.6), up=nrm, n=14, mat=FLESHM)
    b.blob(EL, (EL - SH).normalized() * 0.07, 0.076, 0.076, fa, FLESH_D, up=nrm, n=10, mat=FLESHM)
    fk = [(0, (0.078, 0.078)), (0.25, (0.10, 0.094)), (0.7, (0.082, 0.076)), (1, (0.066, 0.058))]
    b.seg(EL, WR, fk, 12, fa, flesh(0.6), up=nrm, n=14, mat=FLESHM)
    wrap(b, EL, WR, fk, 0.40, 0.98, fa, nrm)
    strap(b, EL, WR, fk, 0.66, fa, nrm, (0.9, 0.5 if s > 0 else 1.0, 0.1))
    mid = EL.lerp(WR, 0.45)
    tatter(b, mid + V((-0.07, 0.05, 0)), mid + V((-0.12, 0.07, -0.26)), 0.05, fa, (-0.6, 1, 0))
    tatter(b, mid + V((-0.09, -0.02, 0.04)), mid + V((-0.16, -0.03, -0.17)), 0.04, fa, (-1, 0, 0))
    b.blob(WR, hd * 0.05, 0.07, 0.06, ha, PINK, up=nrm, n=10, mat=FLESHM)
    if s > 0:
        hand(b, WR, hd, V((-0.55, -0.8, 0.1)), ha, False)
    else:
        pn = PICK_D.cross(hd)
        pn = pn if pn.y < 0 else -pn
        pickaxe(b, hand(b, WR, hd, pn, ha, True), ha)

# ------------------------------------------------------------------ legs
HP, AN, TOE = V((-0.11, 0.15, 0.95)), V((-0.05, 0.27, 0.12)), V((0.23, 0.335, 0.04))
LEG_L, LEG_POLE = (0.47, 0.45), V((1, 0.35, 0))

def toes(b, heel, tip, bone_, offs, ln, r):
    """Sole plus clawed toes lying on the ground, from heel toward tip."""
    fwd = V((tip.x - heel.x, tip.y - heel.y, 0)).normalized()
    sd = Z.cross(fwd)
    skin = lambda t, th, co: mix(FLESH, PINK, 0.3 + 0.5 * t)
    b.blob(heel + fwd * 0.09 - Z * 0.035, fwd * 0.12, r * 2.9, 0.05, bone_, skin, n=12, k=8, mat=FLESHM)
    for o in offs:
        d = (fwd * cos(o * 0.2) + sd * sin(o * 0.2)).normalized()
        base = heel + fwd * 0.15 + sd * o * r * 1.3
        base.z = 0.07
        tipp = base + d * ln * (1 - 0.1 * abs(o))
        tipp.z = 0.032
        b.tube([base, base.lerp(tipp, 0.5) + Z * 0.03, tipp], [r, r * 0.95, r * 0.72], bone_, skin, k=7, n=8, mat=FLESHM)
        end = tipp + d * 0.09
        end.z = 0.006
        b.spine(tipp - d * 0.02 + Z * 0.006, end, r * 0.72, bone_, c0=CLAW, c1=BONEC, mid=tipp + d * 0.04 + Z * 0.02, mat=HORNM)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    b.blob(HP + V((-0.02, 0.0, 0.0)), (0.03, 0.02, 0.09), 0.135, 0.14, th_, legflesh, up=Y, n=12, k=8, mat=FLESHM)
    tk = [(0, (0.115, 0.12)), (0.35, (0.112, 0.122)), (0.85, (0.084, 0.088)), (1, (0.082, 0.082))]
    b.seg(HP, KN, tk, 12, th_, legflesh, up=nrm, n=14, mat=FLESHM)
    if s > 0:
        wrap(b, HP, KN, tk, 0.42, 0.74, th_, nrm, turns=3)
    b.blob(KN + X * 0.015, (KN - HP).normalized() * 0.07, 0.088, 0.092, sh_, LEGF, up=nrm, n=10, mat=FLESHM)
    sk = [(0, (0.085, 0.088)), (0.3, (0.09, 0.105)), (1, (0.06, 0.06))]
    b.seg(KN, AN, sk, 12, sh_, legflesh, up=nrm, n=12, mat=FLESHM)
    wrap(b, KN, AN, sk, 0.42, 1.0, sh_, nrm)
    mid = KN.lerp(AN, 0.45)
    tatter(b, mid + V((-0.07, 0.05, 0)), mid + V((-0.20, 0.09, -0.10)), 0.045, sh_, (-0.5, 1, 0.3))
    tatter(b, mid + V((0.05, 0.08, 0.02)), mid + V((0.04, 0.16, -0.14)), 0.04, sh_, (0.3, 1, 0))
    # heel, wrapped instep and toes
    b.blob(AN + V((-0.03, 0, -0.06)), (0.07, 0, -0.02), 0.06, 0.065, ft, PINK, n=10, mat=FLESHM)
    b.tube([AN, AN.lerp(TOE, 0.5)], [(0.07, 0.07), (0.088, 0.052)], ft,
           lambda t, th, co: mix(RED, RED_D, 0.5 + 0.5 * sin(t * 14 + th)), n=12, mat=CLOTH, k=6)
    fwd = TOE - AN
    toes(b, AN + V((fwd.x, fwd.y, 0)) * 0.22, TOE, ft, (-1.5, -0.5, 0.5, 1.5), 0.12, 0.027)

# ------------------------------------------------------------------ gear
def build_gear(b):
    b.side = 1
    # belt with a big buckle
    c, tg, fr, r = tframe(tz(1.03))
    b.tube([c - tg * 0.04, c + tg * 0.04], [r * 1.07 + V((0.012, 0.012))] * 2, 'pelvis', mix(LEATH, LEATH_D, 0.3), n=24, e=2.2,
           mat=LEATHER, capk=0.1, up=X)
    p, n = tsurf(1.03, 96, 0.03)
    b.blob(p, Y * 0.055, 0.055, 0.016, 'pelvis', STEEL, up=n, e=5, mat=METAL, n=10, k=6)
    b.blob(p + n * 0.012, Y * 0.03, 0.03, 0.012, 'pelvis', LEATH_D, up=n, e=5, mat=LEATHER, n=8, k=5)
    # two bones dangling in front of the right hip
    bone('bones', (0.03, -0.17, 1.00), (0.05, -0.17, 0.76), 'pelvis')
    for (x, yy), ln in (((0.045, -0.20), 0.25), ((0.065, -0.115), 0.21)):
        p = V((x, yy, 0.985))
        b.tube([p, p - Z * 0.03, p - Z * ln * 0.5, p - Z * (ln - 0.03), p - Z * ln], [0.032, 0.018, 0.016, 0.018, 0.032], 'bones',
               BONEC, k=13, n=8, mat=HORNM, up=X)
        b.tube([p + Z * 0.06, p - Z * 0.01], [0.009, 0.009], 'bones', LEATH_D, n=6, mat=LEATHER)
    # loincloth: a long torn flap in front, a shorter one behind, rags on the hips
    bone('cloth_f1', (0.05, 0, 1.00), (0.10, 0, 0.74), 'pelvis')
    bone('cloth_f2', (0.10, 0, 0.74), (0.11, 0, 0.46), 'cloth_f1')
    bone('cloth_b', (-0.30, 0, 1.00), (-0.34, 0, 0.60), 'pelvis')

    def fw(t, co):
        w = ss(0.80, 0.68, co.z)
        return [('cloth_f1', 1 - w), ('cloth_f2', w)]
    b.tube([(0.045, 0, 1.03), (0.085, 0, 0.88), (0.105, 0, 0.72), (0.11, 0, 0.58)],
           [(0.16, 0.018), (0.15, 0.018), (0.125, 0.016), (0.105, 0.014)], fw, cloth, up=X, k=14, n=12, mat=CLOTH, e=3)
    for y, z in ((0.065, 0.40), (-0.06, 0.45), (0.0, 0.34)):
        tatter(b, (0.11, y, 0.60), (0.115, y * 1.2, z), 0.045, 'cloth_f2', X)
    b.tube([(0.075, 0, 0.99), (0.12, 0, 0.80)], [(0.036, 0.014), (0.03, 0.014)], 'cloth_f1', LEATH, up=X, n=8, mat=LEATHER)
    b.blob((0.125, 0, 0.775), (0, 0, 0.035), 0.03, 0.014, 'cloth_f1', STEEL, up=X, e=4, mat=METAL, n=8, k=5)
    b.tube([(-0.30, 0, 1.03), (-0.33, 0, 0.86), (-0.335, 0, 0.72)], [(0.16, 0.018), (0.155, 0.018), (0.12, 0.014)],
           'cloth_b', cloth, up=X, k=10, n=12, mat=CLOTH, e=3)
    for y, z in ((0.075, 0.52), (-0.07, 0.47), (0.0, 0.57)):
        tatter(b, (-0.335, y, 0.74), (-0.34, y * 1.2, z), 0.05, 'cloth_b', X)
    for s in (1, -1):
        b.side = s
        tatter(b, (-0.06, 0.225, 1.02), (-0.03, 0.30, 0.70), 0.075, 'pelvis', Y)
        tatter(b, (-0.19, 0.20, 1.02), (-0.22, 0.27, 0.74), 0.065, 'pelvis', Y)
    b.side = 1


MODE = mode_geometry()      # False in stills and paint runs: no heap, so no Burrowed clips or effects either

def build(b):
    build_torso(b)
    build_rags(b)
    build_crystals(b)
    build_gear(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    b.side = 1
    if MODE:
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((0.17, -0.06, 0)), (0.86, 0.82), 0.53
CLODS = ['soil_clod1', 'soil_clod2', 'soil_clod3', 'soil_clod4']   # named to sort after 'pelvis': the glTF export orders sibling bones by name
HEAP_PROF = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]

def heap_height(r, h):
    """Height of the heap's dome at relative radius r."""
    for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
        if r1 <= r <= r0:
            return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
    return h if r < 0.5 else 0.0

def build_burrow(b):
    """The heap of earth the ghoul crouches under and four clods it throws up, on bones of their own."""
    with extras(b):
        mound(b, 'soil', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=5, rough=1.0, cell=0.24)   # a small unit: finer clumps
        clods(b, CLODS, MOUND_C, 0.74, 0.06, EARTH, rough=1.0)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.62, 0.60

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(1, 0.35 * s, 0), ph=ph, lift=0.17, s=s, droop=24)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A hunched shamble on two legs: the trunk sinks onto each planted foot and rolls from side to side, the long
    arms swing loosely against the legs, the head stays level, the rags lag behind."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = -d(6.0) * cos(w)            # the hip of the leading leg goes forward (left leads at phi = 0)
    fk = {
        'pelvis': (Rz(yaw) @ Rx(d(3.0) * sin(w)) @ Ry(d(3.0)), (0.03, 0.03 * sin(w), -0.06 + 0.025 * cos(2 * w + 0.5))),
        'spine': (Rz(-0.8 * yaw) @ Ry(d(3.0) + d(1.5) * sin(2 * w + 0.3)),),
        'chest': (Rz(-1.3 * yaw) @ Rx(-d(3.0) * sin(w)) @ Ry(d(2.0) + d(2.0) * sin(2 * w - 0.5)),),
        'neck': (Rz(0.7 * yaw) @ Ry(-d(3.0)),),
        'head': (Rz(0.4 * yaw) @ Ry(-d(4.0) + d(2.5) * sin(2 * w - 1.2)),),
        'jaw': (Ry(d(4.0) * sin(2 * w - 2.0)),),
        'cloth_f1': (Ry(-d(8.0) * sin(2 * w - 1.2) - d(8.0)) @ Rx(d(4.0) * sin(w - 0.6)),),
        'cloth_f2': (Ry(-d(10.0) * sin(2 * w - 2.2) + d(5.0)) @ Rx(d(6.0) * sin(w - 1.4)),),
        'cloth_b': (Ry(d(8.0) * sin(2 * w - 1.5) + d(8.0)) @ Rx(d(6.0) * sin(w - 1.0)),),
        'bones': (Ry(d(12.0) * sin(2 * w - 1.4)) @ Rx(d(6.0) * sin(w - 0.8)),),
    }
    for s, sfx, amp in ((1, '.L', 17.0), (-1, '.R', 10.0)):
        sw = s * cos(w - 0.25)           # +1: this arm is back while its own leg is forward
        fk['uarm' + sfx] = (Ry(d(amp) * sw - d(3)),)
        fk['farm' + sfx] = (Ry(-d(4) - d(0.7 * amp) * (0.5 - 0.5 * s * cos(w - 0.7))),)   # the elbow bends on the forward swing
        fk['hand' + sfx] = (Ry(-d(0.4 * amp) * s * cos(w - 1.1)),)

    def foot(lg):
        off, sw = step(lg, phi, STRIDE, DUTY, 0.02)
        return off + V((0, -lg['s'] * 0.05, 0)), sw      # the walk is narrower than the wide rest stance
    return fk, foot, {}

def attack(f):
    """Claw swipe: the ghoul twists back and raises its open left hand beside the head (frames 0-6), then throws the
    shoulder forward and rakes the claws down across the front (7-11), the body following through, and settles back
    into the rest pose by 24. The feet stay planted, the pickaxe arm swings back as a counterweight."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    twist = c([(6, 26, 's'), (10, -30, 'i'), (14, -20, 'o')])
    lean = c([(6, -7, 's'), (10, 15, 'i'), (14, 10, 'o')])
    fk = {
        'pelvis': (Rz(d(twist * 0.25)), (c([(6, -0.05, 's'), (10, 0.10, 'i'), (14, 0.07, 'o')]), 0,
                                         c([(6, -0.02, 's'), (10, -0.07, 'i'), (14, -0.05, 'o')]))),
        'spine': (Rz(d(twist * 0.35)) @ Ry(d(lean * 0.5)),),
        'chest': (Rz(d(twist * 0.40)) @ Ry(d(lean * 0.5)),),
        'neck': (Rz(-d(twist * 0.5)) @ Ry(-d(lean * 0.4)),),
        'head': (Rz(-d(twist * 0.4)) @ Ry(d(c([(6, -8, 's'), (10, 6, 'i'), (14, 3, 'o')]))),),
        'jaw': (Ry(d(c([(6, 10, 's'), (10, 24, 'i'), (15, 8, 's')]))),),
        'uarm.L': (Rx(d(c([(6, 100, 's'), (10, -12, 'i'), (14, -8, 'o')]))) @ Ry(d(c([(6, -30, 's'), (10, -82, 'i'), (14, -48, 'o')]))),),
        'farm.L': (Rx(d(c([(6, 45, 's'), (10, 0, 'i')]))) @ Ry(d(c([(6, -10, 's'), (10, 14, 'i'), (14, 6, 'o')]))),),
        'hand.L': (Ry(d(c([(6, -30, 's'), (10, 22, 'i'), (14, 8, 'o')]))),),
        'uarm.R': (Ry(d(c([(6, -10, 's'), (10, 20, 'i'), (14, 12, 'o')]))),),
        'farm.R': (Ry(d(c([(6, -6, 's'), (10, 6, 'i'), (14, 4, 'o')]))),),
        'hand.R': (Ry(0.0),),
        'cloth_f1': (Ry(d(c([(6, 8, 's'), (11, -16, 'i'), (16, 6, 's')]))),),
        'cloth_f2': (Ry(d(c([(7, 12, 's'), (12, -22, 'i'), (17, 8, 's')]))),),
        'cloth_b': (Ry(d(c([(6, -8, 's'), (11, 20, 'i'), (16, -6, 's')]))),),
        'bones': (Ry(d(c([(6, 12, 's'), (11, -24, 'i'), (16, 10, 's'), (20, -4, 's')]))),),
    }
    scales = {'hand.L': 1 + c([(7, 0.0, 's'), (9.5, 0.35, 'i'), (12, 0.0, 'o')])}   # the claws smear into the swipe
    return fk, planted, scales


def red_bloom(path):
    """The kit's bloom at reduced strength and only on red pixels (trail, sparks, crystals, eyes): the stock one also
    blooms the pale painted flesh and washes the ghoul white during the swipe."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.5)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.3), (16, 0.35), (40, 0.3)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

K.bloom = red_bloom

# ------------------------------------------------------------------ Idle and Cast (default state)
IDLE_FRAMES, CAST_FRAMES = 48, 28
ARMS = ((1, '.L'), (-1, '.R'))
RAGS = ('cloth_f1', 'cloth_f2', 'cloth_b', 'bones')

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the chest heaves, the head turns a little
    and the jaw works, the arms and the pickaxe sway, the rags stir, the left claws flex once."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'pelvis': (Ry(d(0.6) * sin(w)), (0, 0, -0.010 * (0.5 - 0.5 * cos(w)))),
          'spine': (Ry(d(1.4) * sin(w)),),
          'chest': (Ry(d(1.8) * osc(w, 0.5)) @ Rz(d(1.5) * sin(w)),),
          'neck': (Ry(-d(1.5) * osc(w, 0.8)),),
          'head': (Rz(d(5.0) * sin(w)) @ Ry(d(2.0) * osc(2 * w, 0.7)),),
          'jaw': (Ry(d(5.0) * (0.5 - 0.5 * cos(2 * w))),),
          'cloth_f1': (Ry(d(3.0) * osc(w, 0.6)),), 'cloth_f2': (Ry(d(4.0) * osc(w, 1.3)),),
          'cloth_b': (Ry(d(3.0) * osc(w, 0.9)),), 'bones': (Ry(d(4.0) * osc(w, 1.1)) @ Rx(d(2.0) * sin(w)),)}
    for s, sfx in ARMS:
        o = 0.0 if s > 0 else 1.2
        fk['uarm' + sfx] = (Ry(d(3.0) * osc(w, o)) @ Rx(s * d(1.5) * sin(w)),)
        fk['farm' + sfx] = (Ry(-d(3.0) * osc(w, o + 0.7)),)
        fk['hand' + sfx] = (Ry(d(4.0) * osc(w, o + 1.3)),)
    fk['hand.L'] = (fk['hand.L'][0] @ Ry(-d(16.0) * curve([(20, 0, 's'), (26, 1, 's'), (30, 1, 's'), (36, 0, 's')], f)),)
    return fk, planted, {}

CAST_HIT = 11.0

def cast(f):
    """Harvesting, readable when repeated: the ghoul swings the pickaxe up over its right shoulder (frames 0-8),
    bows and drives it into the ground ahead (8-11), wrenches it loose and straightens. Rest pose to rest pose."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    lean = c([(7, -8, 's'), (CAST_HIT, 24, 'i'), (16, 21, 'o'), (19, 15, 's')])
    drop = c([(7, 0.2, 's'), (CAST_HIT, 1, 'i'), (16, 0.9, 'o'), (20, 0.5, 's')])
    fk = {'pelvis': (Rz(d(c([(7, -10, 's'), (CAST_HIT, 8, 'i'), (17, 4, 's')]))) @ Ry(d(lean * 0.3)), (0.07 * drop, 0, -0.14 * drop)),
          'spine': (Ry(d(lean * 0.35)),),
          'chest': (Rz(d(c([(7, -14, 's'), (CAST_HIT, 10, 'i'), (17, 5, 's')]))) @ Ry(d(lean * 0.35)),),
          'neck': (Ry(-d(lean * 0.35)),),
          'head': (Ry(-d(lean * 0.25)),),
          'jaw': (Ry(d(c([(7, 6, 's'), (CAST_HIT, 20, 'i'), (17, 6, 's')]))),),
          'uarm.R': (Ry(d(c([(4, -60, 's'), (8, -150, 's'), (CAST_HIT, -30, 'i'), (16, -24, 'o'), (19, -40, 's')]))),),
          'farm.R': (Ry(d(c([(4, -40, 's'), (8, -50, 's'), (CAST_HIT, -4, 'i'), (16, -2, 'o'), (19, -12, 's')]))),),
          'hand.R': (Ry(d(c([(8, -25, 's'), (CAST_HIT, 12, 'i'), (16, 10, 'o'), (19, -6, 's')]))),),
          'uarm.L': (Ry(d(c([(8, 22, 's'), (CAST_HIT, -18, 'i'), (17, -10, 's')]))),),
          'farm.L': (Ry(d(c([(8, -6, 's'), (CAST_HIT, -22, 'i'), (17, -12, 's')]))),),
          'hand.L': (Ry(0.0),),
          'cloth_f1': (Ry(d(c([(7, 6, 's'), (12, -14, 'i'), (18, 5, 's')]))),),
          'cloth_f2': (Ry(d(c([(8, 10, 's'), (13, -18, 'i'), (19, 6, 's')]))),),
          'cloth_b': (Ry(d(c([(7, -6, 's'), (12, 16, 'i'), (18, -5, 's')]))),),
          'bones': (Ry(d(c([(7, 10, 's'), (12, -20, 'i'), (17, 8, 's'), (22, -3, 's')]))),)}
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the ghoul squats SINK lower and bows, its head tucked under, so
# that only the crystals on its back stand out of the top of the heap and its two hands lie on the front slope.
SINK, FWD = 1.15, 0.05
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES, BCAST_FRAMES = 36, 30, 48, 26, 32
CLOD_FROM = [MOUND_C + V((0.34 * cos(a), 0.30 * sin(a), 0.14)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, ua=None, churn=0.0, w=0.0, lift=0.0, yaw=0.0, bow=0.0, fwd=0.0, claw=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). ua (default u) folds head and arms;
    churn (0..1) makes the arms dig and the feet tread with phase w; lift, fwd, yaw and bow (degrees) move the
    trunk on top; claw (degrees) curls both hands."""
    d = radians
    ua = u if ua is None else ua
    fk = {'pelvis': (Rz(d(yaw)) @ Ry(d(8.0 * u + 0.3 * bow)), (FWD * u + fwd, 0, lift - SINK * u)),
          'spine': (Ry(d(10.0 * u + 0.35 * bow)),),
          'chest': (Rz(-d(yaw) * 0.5) @ Ry(d(12.0 * u + 0.35 * bow)),),
          'neck': (Ry(d(40.0 * ua)),),
          'head': (Ry(d(28.0 * ua)),),
          'jaw': (Ry(d(4.0 * churn * (0.5 + 0.5 * sin(w)))),)}
    for n in RAGS:
        fk[n] = (Ry(d(6.0 * churn * sin(w + len(n)))),)
    for s, sfx in ARMS:
        dig = churn * (1 - ua) * sin(w + (0.0 if s > 0 else pi))
        fk['uarm' + sfx] = (Rz(-s * d(ARM_IN * ua)) @ Ry(d(ARM_UP[0] * ua - churn * (1 - ua) * 38 + 26 * dig)),)
        fk['farm' + sfx] = (Ry(d(ARM_UP[1] * ua - churn * (1 - ua) * 30 - 20 * dig)),)
        fk['hand' + sfx] = (Ry(d(HAND_UP[s] * ua + claw + 14 * dig)),)
    # the right hand turns about its own axis, so that the pickaxe points down into the heap instead of out of it
    R = fk['hand.R'][0] @ fk['farm.R'][0] @ fk['uarm.R'][0] @ fk['chest'][0] @ fk['spine'][0] @ fk['pelvis'][0]
    fk['hand.R'] = (Matrix.Rotation(pi * ua, 4, (R.to_3x3() @ HAND_D[-1]).normalized()) @ fk['hand.R'][0],)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        off = V((FWD * u, 0, -SINK * u)) + churn * V((0.05 * sin(ph), 0, 0.07 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

ARM_UP, ARM_IN, HAND_UP = (-80.0, -55.0), 22.0, {1: 47.0, -1: 81.0}

def post(fk, name, R):
    """Adds the rotation R to what the pose already gives the bone."""
    fk[name] = (fk[name][0] @ R,) + tuple(fk[name][1:])

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['soil'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['soil'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['soil'] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def burrowed_enter(f):
    """From the rest pose: the ghoul crouches, claws the earth away with both arms and treads itself down,
    shaking, while the heap grows and four clods fly up; it bows under until only the crystals and the hands
    show, and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    ua = curve([(17, 0, 's'), (33, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (24, 1, 's'), (32, 0, 's')], f)
    fk, foot, scales = burrowed(u, ua, churn, 2 * pi * f / 6, lift=curve([(0, 0, 's'), (4, -0.10, 's'), (14, 0, 's')], f),
                                yaw=5.0 * churn * sin(2 * pi * f / 5),
                                bow=curve([(0, 0, 's'), (5, 22, 's'), (20, 14, 's'), (32, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5 + 4.5 * i, 9, CLOD_FROM[i], apex=0.60 + 0.1 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the crystal back heaves slowly under the earth and the claws flex."""
    d, w = radians, 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.015 * sin(w), bow=1.5 * sin(w))
    for s, sfx in ARMS:
        post(fk, 'hand' + sfx, Ry(d(7.0) * osc(2 * w, 0.0 if s > 0 else 1.6)))
        post(fk, 'farm' + sfx, Ry(d(2.0) * osc(w, 0.0 if s > 0 else 1.6)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

BA_HIT = 10.0

def bc(keys, f, n=BATTACK_FRAMES):
    return curve([(0, 0, 's')] + keys + [(n, 0, 's')], f)

def burrowed_attack(f):
    """Claw swipe from the heap: the earth heaves, head and shoulders burst out of it with the left hand raised
    (frames 0-7), the claws rake down across the front at frame 10 while two clods jump, and the ghoul sinks back
    into the burrowed pose."""
    d = radians
    up = bc([(3, -0.06, 's'), (7, 1, 's'), (14, 0.9, 's'), (22, 0, 's')], f)
    fk, foot, scales = burrowed(1.0, ua=1.0 - 0.85 * max(up, 0.0), lift=0.62 * up, fwd=0.10 * max(up, 0.0),
                                yaw=bc([(7, 16, 's'), (BA_HIT, -18, 'i'), (14, -12, 'o'), (21, 0, 's')], f),
                                bow=bc([(7, -14, 's'), (BA_HIT, 22, 'i'), (14, 16, 'o'), (21, 0, 's')], f))
    post(fk, 'jaw', Ry(d(bc([(6, 8, 's'), (BA_HIT, 24, 'i'), (15, 6, 's')], f))))
    sw = max(up, 0.0)
    fk['uarm.L'] = (Rx(d(bc([(7, 95, 's'), (BA_HIT, -12, 'i'), (14, -8, 'o'), (20, 0, 's')], f))) @ Ry(d(bc([(7, -30, 's'), (BA_HIT, -82, 'i'), (14, -48, 'o'), (20, 0, 's')], f))) @ fk['uarm.L'][0],)
    fk['farm.L'] = (Rx(d(bc([(7, 45, 's'), (BA_HIT, 0, 'i')], f))) @ Ry(d(bc([(7, -10, 's'), (BA_HIT, 14, 'i'), (14, 6, 'o')], f))) @ fk['farm.L'][0],)
    post(fk, 'hand.L', Ry(d(bc([(7, -30, 's'), (BA_HIT, 22, 'i'), (14, 8, 'o')], f))))
    scales['hand.L'] = 1 + bc([(7.5, 0.0, 's'), (9.5, 0.35, 'i'), (12, 0.0, 'o')], f)
    earth(fk, scales, 1.0 + 0.05 * sw, 1.0 + bc([(3, -0.05, 's'), (7, 0.20, 's'), (14, 0.10, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 4.0 + 2.0 * i if i in (0, 3) else -99, 9, CLOD_FROM[i], apex=0.45)
    scales.setdefault('hand.L', 1.0)
    return fk, foot, scales

def burrowed_cast(f):
    """Harvesting while burrowed, readable when repeated: the buried ghoul hacks twice, so the heap and the
    crystals jolt up and settle and the hands claw at the slope."""
    n = BCAST_FRAMES
    tug = bc([(6, 0, 's'), (10, 1, 'i'), (14, -0.5, 's'), (18, 1, 'i'), (22, -0.5, 's'), (27, 0, 's')], f, n)
    fk, foot, scales = burrowed(1.0, lift=0.05 * tug, bow=4.0 * tug, yaw=3.0 * tug,
                                claw=14.0 * bc([(6, 0, 's'), (9, -1, 's'), (12, 1, 'i'), (17, -1, 's'), (20, 1, 'i'), (26, 0, 's')], f, n))
    earth(fk, scales, 1.0 + 0.02 * max(tug, 0.0), 1.0 + 0.12 * tug)
    no_clods(fk, scales, f)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the ghoul straightens up out of it, pushing with its
    arms, shakes the earth off while the heap crumbles into the ground, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    ua = curve([(1, 1, 's'), (12, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (22, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (26, 0, 's')], f)
    fk, foot, scales = burrowed(u, ua, churn, 2 * pi * f / 6,
                                lift=curve([(0, 0, 's'), (3, 0.05, 's'), (18, 0.04, 's'), (24, -0.03, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                yaw=6.0 * shake * sin(2 * pi * f / 4),
                                bow=curve([(0, 0, 's'), (8, 10, 's'), (18, -6, 's'), (LEAVE_FRAMES, 0, 's')], f))
    if f < 6:      # the heap heaves, then crumbles into the ground under the unit: no frame in which a heap vanishes
        earth(fk, scales, 1.0, curve([(0, 1, 's'), (2.5, 1.25, 's'), (6, 1, 's')], f))
    else:
        sink_pose(fk, scales, 'soil', curve([(6, 0, 's'), (22, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.75 - 0.1 * (i % 2))
    return fk, foot, scales

REDFX = (1.0, 0.07, 0.05)

def crack(a, f0, n=7.0):
    """A glowing crack running out over the heap in direction a (radians) from frame f0: the harvest's glow."""
    def seg(f):
        r = 0.30 + 0.62 * max(0.0, min(1.0, (f - f0) / n))
        p = MOUND_C + V((MOUND_R[0] * r * cos(a), MOUND_R[1] * r * sin(a), heap_height(r, MOUND_H) + 0.08))
        t = V((-sin(a), cos(a), 0)) * 0.025
        return p - t, p + t
    return dict(seg=seg, window=(f0, f0 + n), reach=1.0, fade=7.0, sparks=0.08)

# the glow follows the crystals and eyes of the keyframe, which are blood red (the catalog text says cyan)
FX = dict(clip='Attack', color=REDFX, trails=[dict(bone='hand.L', window=(6.5, 13.0), reach=0.9, sparks=0.03)])
CFX = dict(clip='Cast', color=REDFX, trails=[dict(bone='hand.R', window=(8.5, 13.0), reach=0.9, sparks=0.03)])
BFX = dict(clip='BurrowedAttack', color=REDFX, trails=[dict(bone='hand.L', window=(BA_HIT - 2.5, BA_HIT + 3.0), reach=0.9, sparks=0.03)])
BCFX = dict(clip='BurrowedCast', color=REDFX,
            trails=[crack(a, f0) for f0 in (9.0, 17.0) for a in ((-0.5, 0.5, 2.3, -2.2) if f0 < 10 else (0.0, 1.2, -1.3, 3.0))])

def at_rest(pose, moved=(), stretched=()):
    """Wraps a clip so that it also keys, at rest, the offsets and stretches that only other clips use: no clip
    then inherits what another one left."""
    def wrapped(f):
        fk, foot, sc = pose(f)
        fk, sc = dict(fk), dict(sc)
        for n in moved:
            v = fk.get(n, (Matrix.Identity(4),))
            if len(v) < 2:
                fk[n] = (v[0], (0, 0, 0))
        for n in stretched:
            sc.setdefault(n, 1.0)
        return fk, foot, sc
    return wrapped

# ------------------------------------------------------------------ texels no paint view sees
# Inner leg faces, the backs of the calves and whatever another part hides in every paint view keep their flat
# vertex colour in the kit's bake. After the bake such a texel takes the colours of the nearest painted texels (in
# space, not in the atlas) of the same material on the same bone. (With FILL_THROUGH > 0 it would first try the
# paint of the opposite side of its part: the first painted texel of its material that a ray straight through
# the part meets. That suits boxy machine parts, not this unit.)
_bake_atlas, _use_atlas = K.bake_atlas, K.use_atlas

def _texels(ob, R):
    """The kit's rasterisation (bake_atlas): per atlas texel the rest position, normal, material (-1: empty) and
    bone, and the triangles as (vertex positions, vertex indices, atlas uv per corner)."""
    import numpy as np
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    vb = np.array([v.groups[0].group if v.groups else 0 for v in me.vertices], np.int16)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8); bon = np.zeros((R, R), np.int16)
    for t in range(T):
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W @ co[tv[t]]
        nor[ys, xs] = W @ cn[tl[t]]
        mat[ys, xs] = tm[t]; bon[ys, xs] = vb[tv[t][0]]
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
    return pos, nor, mat, bon, (co, tv, ua[tl])

def _through(tris, P, N, M, mat, painted, out, R):
    """For points P with normals N and materials M: the colour of the first painted texel of the same material
    that the ray from P against N meets within FILL_THROUGH. Returns (colours, found)."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    co, tv, tuv = tris
    bvh = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(int(i) for i in t) for t in tv])
    col = np.zeros((len(P), 3), np.float32); found = np.zeros(len(P), bool)
    for i in range(len(P)):
        d = -V(N[i]); o = V(P[i]) + d * 0.003; left = FILL_THROUGH
        for _ in range(8):
            loc, _n, t, dist = bvh.ray_cast(o, d, left)
            if loc is None:
                break
            a, b, c = co[tv[t]]
            v0, v1, v2 = b - a, c - a, np.array(loc, np.float32) - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            den = d00 * d11 - d01 * d01
            if den > 1e-14:
                w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den
                u, v = tuv[t][0] * (1 - w1 - w2) + tuv[t][1] * w1 + tuv[t][2] * w2
                x, y = min(max(int(u * R), 0), R - 1), min(max(int(v * R), 0), R - 1)
                if painted[y, x] and mat[y, x] == M[i]:
                    col[i] = out[y, x]; found[i] = True
                    break
            o = loc + d * 0.003; left -= dist + 0.003
            if left <= 0:
                break
    return col, found

def _coverage(ob, R):
    """Runs the kit's bake with black materials and white paint pictures: the atlas it writes is then w / (w + 0.03)
    per texel, w being the weight the real bake gives the paint there. Saved as paint/cover.png."""
    import numpy as np
    from PIL import Image, ImageFilter
    mats, load = list(K.MATERIALS), K.load_painted

    def white(name):
        ref = Image.open(os.path.join(K.OUT, 'paint', 'mask_%s.png' % name)).convert('L')
        valid = np.asarray(ref.point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.MinFilter(5))) > 127
        return np.ones(valid.shape + (3,), np.float32), valid[::-1]
    K.MATERIALS[:] = [dict({k: v for k, v in md.items() if k != 'tex'}, color=(0, 0, 0), paint=True)
                      if md.get('paint', 'color' not in md) else md for md in mats]
    K.load_painted = white
    try:
        _bake_atlas(ob, R)
    finally:
        K.MATERIALS[:] = mats
        K.load_painted = load
    os.replace(os.path.join(K.OUT, 'tex', 'atlas.png'), os.path.join(K.OUT, 'paint', 'cover.png'))

def fill_unpainted(ob, R=2048):
    """Rewrites tex/atlas.png from paint/atlas_projected.png (the kit's bake) and paint/cover.png."""
    import numpy as np
    from PIL import Image, ImageFilter
    from mathutils.kdtree import KDTree
    rd = lambda n: ((np.asarray(Image.open(os.path.join(K.OUT, 'paint', n)).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    out, cov = rd('atlas_projected.png'), rd('cover.png')[..., 0]
    pos, nor, mat, bon, tris = _texels(ob, R)
    paintable = mat >= 0
    for mi, md in enumerate(K.MATERIALS):
        if not md.get('paint', 'color' not in md):
            paintable &= mat != mi
    keep = np.clip((cov - 0.30) / 0.40, 0, 1)
    keep = keep * keep * (3 - 2 * keep)         # share of the projected paint a texel keeps
    src = paintable & (cov > 0.85)
    if FILL_FRINGE > 0:
        # Beside a hidden area of a leg the projection put the occluder's picture (the hanging hand, a rag's
        # shadow: Flow never redraws them exactly in place). That fringe is neither kept nor used as a source.
        legb = np.array([g.name.startswith(FILL_FRINGE_BONES) for g in ob.vertex_groups])[bon] & paintable
        core = legb & (cov < 0.70)
        step = np.linalg.norm(pos[:, 1:] - pos[:, :-1], axis=2)[core[:, 1:] & core[:, :-1]]
        r = max(2, int(round(FILL_FRINGE / max(float(np.median(step)), 1e-5)))) if len(step) else 2
        soft = Image.fromarray(core.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * r + 1)).filter(ImageFilter.GaussianBlur(r / 4))
        soft = np.where(legb, np.asarray(soft).astype(np.float32) / 255, 0.0)
        keep *= 1 - soft
        src &= soft < 0.01
        print('PAINT fill: leg fringe %d texels wide' % r, flush=True)
    dst = paintable & (keep < 0.999)
    ys0, xs0 = ys, xs = np.nonzero(dst)
    if FILL_THROUGH > 0:
        col, found = _through(tris, pos[ys, xs], nor[ys, xs], mat[ys, xs], mat, src, out, R)
    else:
        col, found = np.zeros((len(ys), 3), np.float32), np.zeros(len(ys), bool)
    fill = np.zeros_like(out); done = np.zeros_like(dst)
    fill[ys, xs] = col; done[ys, xs] = found
    rng = np.random.RandomState(7)
    trees = {}

    def tree(sel):
        ys, xs = np.nonzero(sel)
        if len(ys) < 40:
            return None
        pick = rng.permutation(len(ys))[:FILL_SOURCES]
        ys, xs = ys[pick], xs[pick]
        if FILL_TYPICAL > 0:    # only the group's usual tones: not a hand's pink or a rag's shadow that landed on a leg
            g = out[ys, xs] ** (1 / 2.2)
            d = np.linalg.norm(g - np.median(g, axis=0), axis=1)
            usual = d <= FILL_TYPICAL * np.median(d)
            if usual.sum() >= 40:
                ys, xs = ys[usual], xs[usual]
        kd = KDTree(len(ys))
        for i, p in enumerate(pos[ys, xs]):
            kd.insert(p, i)
        kd.balance()
        return kd, out[ys, xs].copy()
    key = mat.astype(np.int32) * 1000 + bon
    n = 0
    for k in np.unique(key[dst & ~done]):
        sel = dst & ~done & (key == k)
        t = tree(src & (key == k))
        if t is None:
            mi = k // 1000
            if mi not in trees:
                trees[mi] = tree(src & (mat == mi))
            t = trees[mi]
        if t is None:
            continue
        kd, cols = t
        ys, xs = np.nonzero(sel)
        near = np.zeros((len(ys), 3), np.float32)
        for i, p in enumerate(pos[ys, xs]):
            ws = 0.0
            for _, j, d in kd.find_n(p, FILL_NEAR):
                w = 1.0 / (d + 0.004) ** 2
                near[i] += cols[j] * w; ws += w
            near[i] /= ws
        fill[ys, xs] = near; done[ys, xs] = True
        n += len(ys)
    a = np.where(done, keep, 1.0)[..., None]
    out = fill * (1 - a) + out * a
    if 'showcover' in ARGS:     # diagnosis: through-filled texels magenta, nearest-filled yellow, unfilled red
        out[dst] = (1.0, 0.0, 0.0)
        out[dst & done] = (1.0, 1.0, 0.0)
        out[ys0, xs0] = np.where(found[:, None], np.array((1.0, 0.0, 1.0), np.float32), out[ys0, xs0])
    filled = mat >= 0
    for _ in range(8):          # grow the islands into the empty texels around them, as the kit does
        f = filled.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(os.path.join(K.OUT, 'tex', 'atlas.png'))
    print('PAINT fill: %d of %d paintable texels had no paint: %d from the opposite side, %d from the nearest paint'
          % (int(dst.sum()), int(paintable.sum()), int(found.sum()), n), flush=True)

FILL_SOURCES, FILL_NEAR = 60000, 12  # painted texels kept per material and bone; neighbours blended per texel
# How far the opposite side of a part may be, in units. 0: never. On this unit the opposite side of a limb has
# another tone (shade, a hand painted over it), which shows as angular patches; the nearest paint blends in.
FILL_THROUGH = 0.0
FILL_FRINGE, FILL_FRINGE_BONES = 0.010, ('thigh', 'shin')   # width in units of the fringe dropped beside hidden leg areas
FILL_TYPICAL = 1.5   # sources further from their group's median colour than this many median distances are left out

def bake_atlas(ob, R=2048):
    import shutil
    _coverage(ob, R)
    _bake_atlas(ob, R)
    shutil.copyfile(os.path.join(K.OUT, 'tex', 'atlas.png'), os.path.join(K.OUT, 'paint', 'atlas_projected.png'))
    fill_unpainted(ob, R)

def use_atlas(ob):
    if 'refill' in ARGS and 'bake' not in ARGS:     # only the fill again, without a new projection
        fill_unpainted(ob)
    _use_atlas(ob)
K.bake_atlas, K.use_atlas = bake_atlas, use_atlas

UNIT = dict(
    slug='ghoul_thrall',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/ghoul_thrall_idle.png',
    describe='a hunched pale grey ghoul standing upright, with red crystal shards growing from its upper back, torn crimson rags, a belt with bones and a pickaxe in its right hand',
    paint_style='pale grey dead flesh with painted muscle shading, ribs and scars, torn crimson cloth wraps, brown leather straps with steel buckles, a wooden pickaxe with a dark steel head, glowing red crystals and eyes.',
    materials=MATS,
    frame=((0.10, 0.0, 1.02), 1.72),
    build=build,
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(at_rest(walk, (), ('hand.L',))), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(at_rest(idle, (), ('hand.L',))), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(at_rest(cast, (), ('hand.L',)))),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=at_rest(burrowed_enter, (), ('hand.L',))),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=at_rest(burrowed_idle, (), ('hand.L',)), loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedCast': dict(frames=BCAST_FRAMES, pose=at_rest(burrowed_cast, (), ('hand.L',))),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=at_rest(burrowed_leave, (), ('hand.L',)))},
    fx=[FX, CFX, BFX, BCFX],
)
if not MODE:
    UNIT['clips'] = {n: c for n, c in UNIT['clips'].items() if not n.startswith('Burrowed')}
    UNIT['fx'] = [FX, CFX]
run(UNIT, __file__)
