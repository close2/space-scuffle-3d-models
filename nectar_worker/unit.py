"""Forager Ant / nectar_worker (sylvan_swarm). Run: ../kit/unit.sh nectar_worker stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ palette and materials
DK = L(0.07, 0.22, 0.17); MG = L(0.13, 0.40, 0.27); HL = L(0.40, 0.62, 0.36); BRZ = L(0.45, 0.38, 0.17)
JOINT = L(0.30, 0.20, 0.10); AMB = L(1.0, 0.60, 0.08); AMB_D = L(0.86, 0.36, 0.03); AMB_L = L(1.0, 0.86, 0.38)
BLACK = L(0.03, 0.04, 0.04)
MATS = MATERIALS + [
    dict(name='Nectar', rough=0.12, coat=1.0, emit=0.75),          # the amber globe: painted, and glowing
    dict(name='AmberGlow', color=AMB, emit=1.6, rough=0.3),        # antenna clubs
] + EARTH_MATS
NECTAR, AMBERGLOW = 6, 7
EARTH = (8, 9, 10)

def plate(t, th, co):
    """Dark iridescent chitin: teal core, lighter green toward the top, bronze at the rims."""
    return mix(mix(DK, MG, ss(-0.4, 0.6, sin(th))), HL, ss(0.6, 1.0, sin(th)) * 0.45)

# ------------------------------------------------------------------ gaster: the nectar globe
G, GR, GRF, GRB = V((-1.0, 0, 0.86)), 0.48, 0.52, 0.64

def gpos(d, lift=0.0):
    """Point on the egg-shaped gaster in direction d: longer and narrowing behind, lift = height above it."""
    sx = GRF if d.x > 0 else GRB
    lat = (1 - 0.2 * ss(-0.2, -0.95, d.x)) * (GR + lift)
    return G + V((d.x * (sx + lift), d.y * lat, d.z * lat))

def gdir(pol, rol):
    """Unit vector on the globe: pol = degrees from the front pole (+X), rol = degrees around X from the top."""
    p, r = radians(pol), radians(rol)
    return V((cos(p), sin(p) * sin(r), sin(p) * cos(r)))

def shell(b, a0, a1, wkeys, color, thick=0.03, lift=0.0, k=12, n=12, e=2.6, mat=CHITIN):
    """A curved plate lying on the globe along the great circle from gdir(*a0) to gdir(*a1)."""
    d0, d1 = gdir(*a0), gdir(*a1)
    ts = [i / (k - 1) for i in range(k)]
    pts = [gpos(d0.slerp(d1, t), lift) for t in ts]
    rad = [(keyed(wkeys, t)[0], thick * (0.5 + 0.5 * sin(pi * t) ** 0.5)) for t in ts]
    wmax = max(r[0] for r in rad)
    b.tube(pts, rad, 'gaster', color, up=d0.slerp(d1, 0.5), n=n, e=e, bend=-wmax / (2 * GR), capk=1.2, mat=mat)

def band(b, p0, p1, lift, color, mat=CHITIN, mod=None, n=28):
    """A ring-shaped plate around the globe's axis between two polar angles."""
    pols = [p0] + [p0 + (p1 - p0) * i / 6 for i in range(7)] + [p1]
    lifts = [-0.02] + [lift * (0.55 + 0.45 * i / 6) for i in range(7)] + [-0.02]
    pp = [gpos(gdir(p, 0), l) for p, l in zip(pols, lifts)]
    pts = [V((p.x, 0, G.z)) for p in pp]
    rad = [max(p.z - G.z, 0.003) for p in pp]
    b.tube(pts, rad, 'gaster', color, n=n, mat=mat, mod=mod, capk=0.5, up=Z)

def build_gaster(b):
    b.side = 1
    bone('gaster', (-0.46, 0, 0.66), (-1.4, 0, 0.86), 'body')

    def gcol(t, th, co):
        d = (co - G).normalized()
        c = mix(AMB_D, AMB, ss(-0.9, 0.2, d.z))
        c = mix(c, AMB_L, ss(0.55, 0.95, d.dot(V((0.2, 0.55 if co.y > 0 else -0.55, 0.8)).normalized())) * 0.8)
        return mix(c, AMB_D, 0.35 * sin(t * pi * 9) ** 8 * ss(0.1, -0.4, d.z))   # faint rings low on the globe
    k = 26
    pp = [gpos(gdir(180 - 180 * (i + 0.5) / k, 0)) for i in range(k)]
    b.tube([V((p.x, 0, G.z)) for p in pp], [p.z - G.z for p in pp], 'gaster', gcol, n=32, mat=NECTAR, capk=0.35, up=Z)

    # rear cap: three overlapping tergites, green on the back and flanks, amber rings underneath
    for p0, p1, lim in ((180, 153, -2.0), (157, 136, -0.8), (140, 120, -0.5)):
        def rearcol(t, th, co, lim=lim):
            c = mix(mix(DK, MG, 0.35 + 0.5 * t), HL, ss(0.75, 1.0, t) * 0.5)
            return mix(mix(AMB_D, AMB, 0.4 + 0.3 * t), c, ss(lim - 0.03, lim + 0.04, sin(th)))
        lip = lambda t, th, lim=lim: 1 - 0.09 * ss(lim + 0.06, lim - 0.06, sin(th)) + 0.012 * sin(th * 7) ** 2 * ss(0.6, 1.0, t)
        band(b, p0, p1, 0.035, rearcol, mat=lambda t, th, lim=lim: NECTAR if sin(th) < lim else CHITIN, mod=lip)
    # collar behind the waist
    band(b, 0, 30, 0.03, lambda t, th, co: mix(JOINT, mix(DK, MG, 0.5), ss(0.25, 0.8, t)))
    band(b, 26, 44, 0.035, lambda t, th, co: mix(mix(DK, MG, ss(0.0, 1.0, t)), HL, ss(0.75, 1.0, t) * 0.5),
         mod=lambda t, th: 1 + 0.012 * sin(th * 4) ** 2 * ss(0.5, 1.0, t))
    # leaf-shaped scales along the back
    leafw = lambda w: [(0, (w * 0.35, 0)), (0.35, (w, 0)), (0.8, (w * 0.7, 0)), (1, (w * 0.12, 0))]
    scol = lambda t, th, co: mix(mix(MG, HL, ss(0.5, 1.0, abs(cos(th))) * 0.6), BRZ, ss(0.85, 1.0, t) * 0.5)
    shell(b, (40, 0), (78, 0), leafw(0.13), scol, lift=0.02)
    shell(b, (122, 0), (84, 0), leafw(0.12), scol, lift=0.012)
    for s in (1, -1):
        b.side = s
        shell(b, (42, 44), (72, 40), leafw(0.10), scol, lift=0.015)
        shell(b, (122, 44), (96, 40), leafw(0.10), scol, lift=0.01)
        shell(b, (44, 96), (66, 100), leafw(0.10), scol, lift=0.012)
        # Y-shaped strap across the flank
        strap = lambda w: [(0, (w, 0)), (0.5, (w * 0.7, 0)), (1, (w, 0))]
        stc = lambda t, th, co: mix(mix(DK, MG, 0.4), BRZ, ss(0.6, 1.0, abs(cos(th))) * 0.5)
        node = (84, 78)
        shell(b, (80, 0), node, strap(0.05), stc, thick=0.028, n=8, e=2.2)
        shell(b, node, (120, 112), strap(0.045), stc, thick=0.028, n=8, e=2.2)
        shell(b, node, (42, 118), strap(0.045), stc, thick=0.028, n=8, e=2.2)
        shell(b, (120, 112), (44, 150), strap(0.035), stc, thick=0.024, n=8, e=2.2)
        for a, r in ((node, 0.036), ((102, 96), 0.026), ((124, 62), 0.03), ((62, 100), 0.024), ((130, 100), 0.022)):
            d = gdir(*a)
            b.spot(gpos(d, 0.035), d, r, 'gaster')
        # nectar dripping from the lower front strap
        p = gpos(gdir(50, 125), 0.02)
        b.tube([p + V((0, 0, 0.05)), p - Z * 0.03, p - Z * 0.10, p - Z * 0.15], [0.02, 0.012, 0.009, 0.02], 'gaster',
               mix(LIME, AMB, 0.25), n=8, k=9, mat=GLOW, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ thorax, waist, head
def build_thorax(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.30, 0, 0.65), (0.45, 0, 0.70), 'root')

    def core(t, th, co):
        c = mix(mix(JOINT, DK, ss(-0.9, -0.2, sin(th))), MG, ss(0.0, 0.9, sin(th)))
        return mix(JOINT, c, ss(0.0, 0.12, t) * ss(1.0, 0.9, t))
    b.tube([(-0.36, 0, 0.62), (-0.18, 0, 0.65), (0.08, 0, 0.68), (0.34, 0, 0.71), (0.58, 0, 0.71)],
           [(0.08, 0.08), (0.19, 0.19), (0.21, 0.20), (0.235, 0.22), (0.12, 0.12)], 'body', core, k=16, n=18, e=2.6,
           mat=lambda t, th: BELLYM if sin(th) < -0.6 else CHITIN)
    # pronotum shield, mesonotum and propodeum plates, each overlapping the next
    prim = lambda t, th, co: mix(mix(MG, HL, ss(0.2, 1.0, sin(th)) * 0.45), BRZ, ss(0.75, 0.98, abs(cos(th))) * 0.6)
    for (x0, z0), (x1, z1), w, th_ in (((-0.34, 0.78), (-0.10, 0.86), 0.19, 0.045), ((-0.14, 0.85), (0.14, 0.90), 0.22, 0.05),
                                       ((0.06, 0.89), (0.54, 0.87), 0.275, 0.06)):
        xm, zm = (x0 + x1) / 2, (z0 + z1) / 2 + 0.03
        b.tube([(x0, 0, z0), (x0 * 0.6 + x1 * 0.4, 0, zm), (x0 * 0.2 + x1 * 0.8, 0, zm), (x1, 0, z1)],
               [(w * 0.75, th_ * 0.6), (w, th_), (w * 0.95, th_), (w * 0.6, th_ * 0.6)], 'body', prim, k=10, n=16, e=3.2,
               bend=-0.42, capk=1.2)
    for s in (1, -1):
        b.side = s
        # glowing "eye" spots on the shoulders of the pronotum, one on the mesonotum, a patch on the flank
        b.spot((0.32, 0.19, 0.895), (0.1, 0.6, 0.8), 0.045, 'body')
        b.spot((-0.02, 0.15, 0.89), (0, 0.5, 0.85), 0.028, 'body')
        b.blob((0.14, 0.215, 0.68), (0.14, 0, 0.01), 0.035, 0.11, 'body', rim(MG, BRZ, 0.6), up=(0, 0.2, 1), e=3.0)
        b.blob((-0.17, 0.185, 0.65), (0.11, 0, 0.0), 0.035, 0.10, 'body', rim(DK, MG, 0.6), up=(0, 0.2, 1), e=3.0)
        b.spot((0.0, 0.235, 0.70), (0, 1, 0.25), 0.032, 'body')
    b.side = 1
    # petiole: a brown node with an upright scale
    b.blob((-0.43, 0, 0.63), (0.08, 0, 0.0), 0.085, 0.085, 'body', JOINT)
    b.tube([(-0.42, 0, 0.64), (-0.43, 0, 0.75), (-0.45, 0, 0.83)], [(0.035, 0.08), (0.03, 0.075), (0.012, 0.03)], 'body',
           lambda t, th, co: mix(JOINT, MG, ss(0.2, 0.9, t)), up=(0, 1, 0), k=7, n=10, e=2.4)

H0, H1 = V((0.58, 0, 0.73)), V((1.12, 0, 0.54))

def build_head(b):
    b.side = 1
    bone('head', H0, H1, 'body')
    hd = (H1 - H0).normalized()
    F = V((-hd.z, 0, hd.x))   # dorsal direction of the head

    def hcol(t, th, co):
        c = mix(mix(DK, MG, ss(-0.5, 0.5, sin(th))), HL, ss(0.55, 1.0, sin(th)) * 0.4)
        return mix(mix(JOINT, c, ss(0.0, 0.15, t)), DK, ss(0.85, 1.0, t) * 0.6)
    b.tube([H0 - hd * 0.02, H0.lerp(H1, 0.22), H0.lerp(H1, 0.5), H0.lerp(H1, 0.8), H1],
           [(0.12, 0.11), (0.295, 0.25), (0.32, 0.265), (0.27, 0.215), (0.17, 0.13)], 'head', hcol, up=F, k=16, n=20, e=2.7)
    # brow ridges, clypeus and labrum
    b.blob(H0.lerp(H1, 0.80) + F * 0.17, hd * 0.11, 0.14, 0.05, 'head', rim(MG, HL, 0.5), up=F, e=3.0, k=8, n=14)
    b.blob(H1 + F * 0.03 + hd * 0.0, hd * 0.07, 0.11, 0.06, 'head', rim(DK, BRZ, 0.5), up=F, e=3.0, k=8)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        b.blob(H0.lerp(H1, 0.42) + F * 0.22 + V((0, 0.13, 0)), hd * 0.17, 0.10, 0.04, 'head', rim(MG, HL, 0.5), up=F + V((0, 0.5, 0)), e=2.6, k=8)
        # black eyes on the cheeks
        ec = H0.lerp(H1, 0.62) + F * 0.04 + V((0, 0.275, 0))
        b.blob(ec, hd * 0.10, 0.05, 0.085, 'head', BLACK, up=F, n=14, k=10, mat=EYE)
        b.blob(ec - V((0, 0.02, 0)), hd * 0.12, 0.045, 0.102, 'head', DK, up=F, n=12, k=8)
        # mandible: a flat sickle with a serrated inner edge, hinged below the cheek
        MB, MT = V((1.08, 0.16, 0.47)), V((1.47, 0.035, 0.27))
        bone('mand' + sfx, MB, MT, 'head', s)
        path = [MB - V((0.05, 0, -0.02)), V((1.24, 0.25, 0.41)), V((1.41, 0.21, 0.33)), MT]
        rad = [(0.095, 0.065), (0.105, 0.055), (0.075, 0.038), (0.006, 0.006)]

        def mcol(t, th, co):
            c = mix(mix(DK, MG, ss(-0.3, 0.8, sin(th)) * 0.8), BRZ, ss(0.5, 1.0, cos(th)) * 0.7)
            return mix(c, JOINT, ss(0.8, 1.0, t) * 0.6)
        b.tube(path, rad, 'mand' + sfx, mcol, up=(0.0, -0.12, 1), k=16, n=12, e=1.7, capk=2.5,
               mat=lambda t, th: HORN if cos(th) > 0.45 or t > 0.85 else CHITIN)
        fine, fr = cr(path, 101), cr([V(r) for r in rad], 101)
        for t, ln in ((0.22, 0.07), (0.36, 0.10), (0.50, 0.085), (0.63, 0.075), (0.76, 0.055)):
            i = int(t * 100)
            tg = (fine[i + 1] - fine[i - 1]).normalized()
            inn = V((0, 0, 1)).cross(tg) * -1   # toward the midline
            p = fine[i] + inn * fr[i][0] * 0.8
            b.spine(p, p + inn * ln + tg * 0.03, 0.03, 'mand' + sfx, c0=BRZ, c1=JOINT)
        b.blob(MB, (0.05, 0, 0), 0.075, 0.07, 'head', JOINT)
        # elbowed antenna: thin scape, beaded funiculus, glowing amber club
        P = [H0.lerp(H1, 0.78) + F * 0.19 + V((0, 0.12, 0)), V((1.18, 0.38, 1.04)), V((1.40, 0.50, 0.90)), V((1.56, 0.57, 0.66))]
        names = ['ant%d%s' % (i + 1, sfx) for i in range(3)]
        for i in range(3):
            bone(names[i], P[i], P[i + 1], names[i - 1] if i else 'head', s)
        b.blob(P[0], (0, 0, 0.03), 0.04, 0.04, 'head', JOINT, k=6, n=8)
        b.tube([P[0], P[0].lerp(P[1], 0.5), P[1]], [0.026, 0.018, 0.024], names[0], mix(DK, JOINT, 0.4), n=8, k=7)
        b.blob(P[1], (0, 0, 0.025), 0.03, 0.03, names[1], JOINT, k=6, n=8)
        beads = 8

        def fw(t, co):
            w = ss(0.42, 0.58, t)
            return [(names[1], 1 - w), (names[2], w)]
        b.tube([P[1], P[2], P[3].lerp(P[2], 0.3)], [0.022, 0.03, 0.036], fw,
               lambda t, th, co: mix(mix(JOINT, L(0.75, 0.40, 0.10), ss(0.2, 1.0, t)), BLACK, 0.5 * (1 - sin(t * pi * beads) ** 2)),
               n=8, k=beads * 5 + 1, mod=lambda t, th: 0.7 + 0.42 * abs(sin(t * pi * beads)) ** 0.7, mat=HORN, S=0.2)
        b.tube([P[3].lerp(P[2], 0.32), P[3].lerp(P[2], 0.15), P[3]], [0.034, 0.042, 0.012], names[2], AMB, n=10, k=8,
               mat=AMBERGLOW, capk=1.2)
    b.side = 1

# ------------------------------------------------------------------ six walking legs
LEGS = {'1': dict(hip=V((0.38, 0.17, 0.55)), ankle=V((0.95, 0.66, 0.05)), L1=0.52, L2=0.76, lift=0.15),
        '2': dict(hip=V((0.10, 0.18, 0.53)), ankle=V((0.04, 0.86, 0.05)), L1=0.54, L2=0.80, lift=0.16),
        '3': dict(hip=V((-0.17, 0.16, 0.52)), ankle=V((-0.96, 0.78, 0.05)), L1=0.68, L2=0.96, lift=0.17)}
TARSUS, TOE_DROP = 0.26, asin(0.035 / 0.26)
POLE = V((0, 0.25, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = ('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = {'1': 1.25, '2': 1.3, '3': 1.45}[kind]
    b.tube([(H.x, 0.05, 0.62), H], [0.11, 0.08], 'body', lambda t, th, co: mix(DK, JOINT, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.07, 0.07, 0.07, fe, JOINT, up=nrm)

    def fcol(t, th, co):
        c = mix(DK, mix(MG, HL, 0.35), ss(-0.3, 1.0, (co - H.lerp(K, t)).normalized().z))
        return mix(c, JOINT, max(ss(0.07, 0.0, t), ss(0.9, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.3, (0.075 * sc, 0.07 * sc)), (0.85, (0.052 * sc, 0.05 * sc)),
                 (1, (0.06 * sc, 0.058 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.2)
    b.blob(K, (K - H).normalized() * 0.05, 0.05 * sc, 0.05 * sc, ti, JOINT, up=nrm)
    tk = [(0, (0.05 * sc,) * 2), (0.25, (0.058 * sc,) * 2), (0.62, (0.05 * sc,) * 2), (0.72, (0.03 * sc,) * 2),
          (0.93, (0.028 * sc,) * 2), (1, (0.04 * sc,) * 2)]
    b.seg(K, A, tk, 20, ti, lambda t, th, co: mix(mix(mix(DK, MG, 0.75 - 0.3 * t), HL, 0.2 * ss(0.3, 0.0, t)), JOINT,
                                                  max(ss(0.62, 0.72, t) * 0.8, ss(0.9, 1.0, t))),
          up=nrm, n=10, e=2.2)
    td = (A - K).normalized()
    back = nrm.cross(td)
    out = V((dirh.x, dirh.y, 0.6)).normalized()
    out = (out - td * out.dot(td)).normalized()
    # spurs at the end of the thick part of the tibia, a lime droplet on its outer face
    p = K.lerp(A, 0.64)
    for d_ in (-back, back * 0.3 + nrm, back * 0.3 - nrm):
        d_ = d_.normalized()
        b.spine(p + d_ * 0.045 * sc, p + d_ * 0.11 + td * 0.10, 0.022, ti, c0=MG, c1=JOINT)
    if kind != '3':
        b.spot(K.lerp(A, 0.3) + out * 0.058 * sc, out, 0.026, ti)
    else:
        b.spot(H.lerp(K, 0.45) + V((0, 0.02, 0.07 * sc)), (0, 0.3, 1), 0.026, fe)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.34, 0.036), (0.30, 0.56, 0.032), (0.52, 0.78, 0.029), (0.74, 1.0, 0.027)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(mix(DK, JOINT, 0.5), JOINT, t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.13), (-1, 0.13), (0, 0.09)):
        b.spine(T - d * 0.02, T + d * ln - Z * 0.012 + sd * sg * 0.07, 0.018, ta, c0=JOINT, c1=TAN,
                mid=T + d * ln * 0.45 + Z * 0.04 + sd * sg * 0.035)

def build(b):
    build_thorax(b)
    build_gaster(b)
    build_head(b)
    for s in (1, -1):
        for kind in '123':
            build_leg(b, s, kind)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((0.20, 0, 0)), (1.34, 1.12), 0.50
CLODS = ['clod1', 'clod2', 'clod3', 'clod4']
HEAP_PROF = [(0.0, 1.00), (0.30, 0.90), (0.62, 0.70), (0.88, 0.42), (1.0, 0.10)]

def heap_height(r, h):
    """Height of the heap's dome at relative radius r."""
    for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
        if r1 <= r <= r0:
            return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
    return h if r < 0.5 else 0.0

def heap(b, name, c, rx, ry, h, mats, seed=1, clumps=14, ring=(0.30, 1.0), k=1.0):
    """A rough heap of loose earth on its own bone `name` (copied from mortar_stag; rougher and higher than the
    kit's `mound`): a bumpy dome of radii rx (along X), ry and height h around the ground point c with a ragged
    outline, covered with `clumps` half-sunk clods of three tones between the relative radii `ring`, small ones at
    the rim. World units. 72 + 17 per clump vertices. The bone's head is 0.04 below the ground; in bone space the
    height is the second value."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    earth, light, dark = mats
    prof = HEAP_PROF
    N = 14
    ph = [rng.uniform(0, 6.28) for _ in range(2)]
    jit = [[rng.uniform(-1, 1) for _ in range(N)] for _ in prof]

    def rough(t, th):
        i, j = min(range(len(prof)), key=lambda q: abs(prof[q][0] - t)), round(th * N / (2 * pi)) % N
        return 1 + (0.10 * sin(3 * th + ph[0]) + 0.07 * sin(5 * th + ph[1] + 5 * t)) * (1 - 0.4 * t) + 0.10 * jit[i][j]

    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=N, up=(1, 0, 0), mat=earth, mod=rough, capk=0.03)
    for i in range(clumps):
        a = 2 * pi * (i * 0.618 + rng.uniform(-0.05, 0.05)) + ph[1]
        r = ring[0] + (ring[1] - ring[0]) * ((i + 0.6) / clumps) ** 0.6
        s = rng.uniform(0.85, 1.2) * (0.20 - 0.10 * ss(0.55, 1.0, r)) * (rx + ry) / 3.2
        p = c + V((rx * r * cos(a), ry * r * sin(a), heap_height(min(r, 1.0), h) + s * 0.12))
        ax = V((cos(a + rng.uniform(0.4, 1.6)), sin(a + 1.0), rng.uniform(-0.35, 0.35))).normalized()
        b.blob(p * k, ax * s * 1.35 * k, s * k, s * 0.75 * k, name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=(light, earth, dark, earth, light)[i % 5], e=2.8)

def build_burrow(b):
    """The heap of earth the ant lies under and four clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=3, clumps=12)
        clods(b, CLODS, MOUND_C, 1.0, 0.08, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 16, 24
STRIDE, DUTY = 0.38, 0.56
# alternating tripods: front and hind of one side step with the middle leg of the other
PHASE = {('1', 1): 0.0, ('2', -1): 0.04, ('3', 1): 0.08, ('1', -1): 0.5, ('2', 1): 0.54, ('3', -1): 0.58}

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s))
    return out

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = radians(2.2) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(1.5) * sin(w + 0.5)) @ Ry(radians(1.0) * sin(2 * w)),
                 (0, 0.012 * sin(w), 0.014 * cos(2 * w + 0.6))),
        'gaster': (Rz(-radians(3.0) * sin(w - 0.8)) @ Ry(radians(2.2) * sin(2 * w - 1.0)),),
        'head': (Rz(-1.2 * yaw) @ Rx(-radians(2.0) * sin(w + 0.5)) @ Ry(radians(2.0) * sin(2 * w - 1.2)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        for i, (amp, lag) in enumerate(((5, 1.0), (7, 1.8), (10, 2.6))):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(radians(amp) * sin(w - lag + o)) @ Rz(s * radians(amp * 0.6) * sin(w - lag + o + 1.2)),)
        fk['mand' + sfx] = (Rz(s * radians(3.0) * (0.5 + 0.5 * sin(2 * w))),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def attack(f):
    """Mandible Bite: crouch back with the head raised and the mandibles spreading wide (frames 0-7), lunge
    (7-10), the mandibles snap shut past their rest angle at 10-11, settle and return to rest at 24."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -5, 's'), (10, 5, 'i'), (14, 3, 'o')]))),
                 (c([(7, -0.13, 's'), (10, 0.27, 'i'), (14, 0.22, 'o')]), 0, c([(7, 0.03, 's'), (10, -0.05, 'i'), (14, -0.04, 'o')]))),
        'gaster': (Ry(d(c([(7, 5, 's'), (11, -9, 'i'), (15, 4, 'o'), (19, -1, 's')]))),),
        'head': (Ry(d(c([(7, -20, 's'), (10, 4, 'i'), (11.5, 12, 'o'), (15, 5, 's')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i, amp in enumerate((14, 18, 24)):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(c([(7, -amp, 's'), (11, amp * 1.3, 'i'), (16, -amp * 0.4, 's')], 1.0 + i))),)
        fk['mand' + sfx] = (Rz(s * d(c([(6, 52, 's'), (9, 58, 's'), (10.7, -9, 'i'), (13, -5, 's'), (17, 0, 's')]))),)
        scales['mand' + sfx] = 1 + c([(8, 0.0, 's'), (10, 0.22, 'i'), (12, 0.0, 'o')])
    return fk, planted, scales

def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one also blooms the emissive amber globe and
    washes it out to yellow-white in the attack clip only."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = green_bloom

# ------------------------------------------------------------------ Idle and Cast (default state)
IDLE_FRAMES, CAST_FRAMES = 48, 32
SIDES = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the thorax rises a little, the nectar globe
    sways, the antennae feel about as slow lagging waves and the mandibles open and close once."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.8) * sin(w)), (0, 0, 0.012 * sin(w))),
          'gaster': (Rz(d(1.6) * sin(w)) @ Ry(d(1.4) * osc(w, 0.9)),),
          'head': (Rz(d(4.0) * sin(w)) @ Ry(d(2.0) * osc(2 * w, 0.6)),)}
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.3
        for i, amp in enumerate((6, 9, 12)):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(amp) * osc(2 * w, 0.7 * i + o)) @ Rz(s * d(amp * 0.6) * osc(w, 0.5 * i + o)),)
        fk['mand' + sfx] = (Rz(s * d(16.0) * curve([(18, 0, 's'), (24, 1, 's'), (28, 1, 's'), (33, 0, 's')], f)),)
    return fk, planted, {}

def cast(f):
    """Harvesting, readable when repeated: the ant bows its head to the ground ahead, bites twice with wide
    mandibles and tugs back after each bite; the globe bobs. Rest pose to rest pose."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)
    tug = c([(8, 0, 's'), (11, 1, 'i'), (14, -1, 's'), (19, 1, 'i'), (22, -1, 's'), (26, 0, 's')])
    bow = c([(6, 1, 's'), (25, 1, 's')])
    fk = {'body': (Ry(d(7.0 * bow + 1.5 * tug)), (0.05 * bow + 0.035 * tug, 0, -0.03 * bow)),
          'gaster': (Ry(d(c([(6, -4, 's'), (12, 3, 's'), (16, -3, 's'), (20, 3, 's'), (25, -2, 's')]))),),
          'head': (Ry(d(20.0 * bow + 5.0 * tug)),)}
    for s, sfx in SIDES:
        for i, amp in enumerate((8, 10, 14)):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(c([(6, -amp, 's'), (11, amp * 0.6, 's'), (15, -amp, 's'), (19, amp * 0.6, 's'), (25, -amp * 0.5, 's')], 0.8 * i))),)
        fk['mand' + sfx] = (Rz(s * d(c([(7, 44, 's'), (10.5, -7, 'i'), (13, -5, 's'), (16, 44, 's'), (18.5, -7, 'i'), (22, -5, 's'), (27, 0, 's')]))),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the thorax lies SINK lower and nose down, the head bows under and
# the legs stretch straight down, so that only the nectar globe at the back and the two antennae stand out of the heap.
SINK, NOSE, HEAD, ANT_UP, DROP = 0.58, 15.0, 26.0, 52.0, 1.25
ANT_OFF = V((-0.20, 0, 0.72))
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES, BCAST_FRAMES = 36, 30, 48, 26, 32
CLOD_FROM = [MOUND_C + V((0.45 * cos(a), 0.40 * sin(a), 0.12)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, fwd=0.0, head=0.0, gape=0.0, gast=0.0, feel=0.0, out=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs and
    mandibles dig with phase w; lift, fwd, yaw and pitch (degrees) move the thorax on top; head and gast (degrees)
    pitch the head and the globe, gape opens the mandibles, feel (-1..1) waves the antennae. The antennae are
    lifted off the buried head (ANT_OFF) so that they stand out of the heap; out (0..1) puts them back on the
    head when it breaks out."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Ry(d(NOSE * u + pitch)), (fwd, 0, lift - SINK * u)),
          'gaster': (Rz(-d(yaw) * 0.6) @ Ry(d(5.0 * u + gast)),),
          'head': (Ry(d(HEAD * u + head + 5.0 * churn * sin(w))),)}
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else pi
        fk['ant1' + sfx] = (Ry(d(-ANT_UP * u * (1 - 0.5 * out) - (pitch + head) * (1 - out) + 7 * feel)) @ Rz(s * d(10.0 * u)), ANT_OFF * (u * (1 - out)))
        fk['ant2' + sfx] = (Ry(d(10 * feel + 9 * churn * sin(w + o))),)
        fk['ant3' + sfx] = (Ry(d(14 * feel + 12 * churn * sin(w + o - 0.9))),)
        fk['mand' + sfx] = (Rz(s * d(gape + 16 * churn * (0.5 + 0.5 * sin(2 * w + o)))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.30 * u   # the feet fold in under the body and reach straight down
        off = V((pull.x, pull.y, -DROP * u)) + churn * V((0.11 * sin(ph), 0, 0.10 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

def post(fk, name, R):
    """Adds the rotation R to what the pose already gives the bone."""
    fk[name] = (fk[name][0] @ R,) + tuple(fk[name][1:])

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def burrowed_enter(f):
    """From the rest pose: the ant braces, digs with churning legs and mandibles and sinks nose first, shaking,
    while the heap grows and four clods fly up; the globe stays out. It ends in the burrowed pose and holds."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (31, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.05, 's'), (12, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=4.5 * churn * sin(2 * pi * f / 5),
                                pitch=curve([(0, 0, 's'), (5, -3, 's'), (14, 5, 's'), (30, 0, 's')], f),
                                gast=curve([(0, 0, 's'), (10, 5, 's'), (22, -3, 's'), (33, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5 + 4.5 * i, 9, CLOD_FROM[i], apex=0.55 + 0.1 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the globe heaves slowly and the two antennae feel about above the earth."""
    d, w = radians, 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.012 * sin(w), gast=1.6 * sin(w))
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.4
        post(fk, 'ant1' + sfx, Ry(d(5.0) * osc(w, o)) @ Rz(s * d(4.0) * osc(2 * w, o)))
        post(fk, 'ant2' + sfx, Ry(d(9.0) * osc(2 * w, o + 0.7)))
        post(fk, 'ant3' + sfx, Ry(d(12.0) * osc(2 * w, o + 1.4)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

BA_HIT = 9.0

def bc(keys, f, n=BATTACK_FRAMES):
    return curve([(0, 0, 's')] + keys + [(n, 0, 's')], f)

def burrowed_attack(f):
    """Mandible Bite from the heap: the earth heaves, head and thorax break out of its front with the mandibles
    wide, snap shut at frame 9 while two clods jump, and sink back into the burrowed pose."""
    fk, foot, scales = burrowed(1.0,
                                lift=bc([(3, -0.03, 's'), (7, 0.36, 's'), (BA_HIT, 0.40, 'i'), (13, 0.36, 'o'), (21, 0, 's')], f),
                                fwd=bc([(3, -0.05, 's'), (7, 0.10, 's'), (BA_HIT, 0.30, 'i'), (13, 0.24, 'o'), (21, 0, 's')], f),
                                pitch=bc([(3, 2, 's'), (7, -22, 's'), (BA_HIT, -14, 'i'), (13, -15, 'o'), (21, 0, 's')], f),
                                head=bc([(3, 0, 's'), (7, -34, 's'), (BA_HIT, -16, 'i'), (10.5, -8, 'o'), (14, -14, 's'), (21, 0, 's')], f),
                                gape=bc([(5, 30, 's'), (7.5, 56, 's'), (BA_HIT + 0.7, -9, 'i'), (12, -5, 's'), (16, 0, 's')], f),
                                gast=bc([(7, 8, 's'), (BA_HIT + 1, -4, 'i'), (15, 3, 's')], f),
                                feel=bc([(6, -1, 's'), (BA_HIT + 1, 1.2, 'i'), (15, -0.4, 's')], f),
                                out=bc([(3, 0, 's'), (7, 1, 's'), (14, 1, 's'), (21, 0, 's')], f))
    earth(fk, scales, 1.0 + bc([(7, 0.05, 's'), (13, 0.03, 'o')], f), 1.0 + bc([(3, -0.05, 's'), (7, 0.22, 's'), (13, 0.10, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 5.0 + 1.5 * i if i in (0, 3) else -99, 9, CLOD_FROM[i], apex=0.40)
    return fk, foot, scales

def burrowed_cast(f):
    """Harvesting while burrowed, readable when repeated: the buried ant tugs twice, so the heap heaves and
    settles, the globe bobs and the antennae jerk down and back."""
    n = BCAST_FRAMES
    tug = bc([(6, 0, 's'), (10, 1, 'i'), (14, -0.5, 's'), (18, 1, 'i'), (22, -0.5, 's'), (27, 0, 's')], f, n)
    fk, foot, scales = burrowed(1.0, lift=0.035 * tug, fwd=0.03 * tug, pitch=1.5 * tug, gast=5.0 * bc([(8, 0, 's'), (12, 1, 's'), (16, -0.6, 's'), (20, 1, 's'), (24, -0.6, 's'), (29, 0, 's')], f, n),
                                feel=bc([(5, 0, 's'), (9, -0.8, 's'), (12, 1.3, 'i'), (16, -0.8, 's'), (20, 1.3, 'i'), (25, -0.3, 's')], f, n))
    earth(fk, scales, 1.0 + 0.02 * max(tug, 0.0), 1.0 + 0.12 * tug)
    no_clods(fk, scales, f)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the ant pushes itself up with churning legs, shakes the
    earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (17, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (22, 0, 's')], f)
    shake = curve([(8, 0, 's'), (13, 1, 's'), (19, 1, 's'), (26, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.05, 's'), (17, 0.08, 's'), (24, -0.015, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=5.0 * shake * sin(2 * pi * f / 4),
                                pitch=curve([(0, 0, 's'), (8, -6, 's'), (18, 2, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                gast=curve([(0, 0, 's'), (10, -5, 's'), (20, 4, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (16, 1.2, 's')], f)
    earth(fk, scales, g if f < 17 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (16, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.7 - 0.1 * (i % 2))
    return fk, foot, scales

GREENFX = (0.12, 1.0, 0.18)

def crack(a, f0, n=7.0):
    """A glowing crack running out over the heap in direction a (radians) from frame f0: the harvest's glow."""
    def seg(f):
        r = 0.30 + 0.62 * max(0.0, min(1.0, (f - f0) / n))
        p = MOUND_C + V((MOUND_R[0] * r * cos(a), MOUND_R[1] * r * sin(a), heap_height(r, MOUND_H) + 0.10))
        t = V((-sin(a), cos(a), 0)) * 0.035
        return p - t, p + t
    return dict(seg=seg, window=(f0, f0 + n), reach=1.0, fade=7.0, sparks=0.10)

FX = dict(clip='Attack', color=GREENFX,
          trails=[dict(bone='mand.L', window=(10.0, 13.5)), dict(bone='mand.R', window=(10.0, 13.5))])
CFX = dict(clip='Cast', color=GREENFX,
           trails=[dict(bone='mand' + sfx, window=win, reach=0.5, sparks=0.03) for sfx in ('.L', '.R') for win in ((9.0, 12.5), (17.0, 20.5))])
BFX = dict(clip='BurrowedAttack', color=GREENFX,
           trails=[dict(bone='mand.L', window=(BA_HIT - 0.5, BA_HIT + 3.0)), dict(bone='mand.R', window=(BA_HIT - 0.5, BA_HIT + 3.0))])
BCFX = dict(clip='BurrowedCast', color=GREENFX,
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

UNIT = dict(
    slug='nectar_worker',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/nectar_worker_idle.png',
    describe='a giant iridescent dark green ant whose abdomen is a translucent amber nectar globe held in green chitin plates',
    paint_style='glossy dark teal-green iridescent chitin plates with bronze sheen, brown joints, a translucent glowing amber-orange nectar globe as abdomen wrapped in green plate straps, glowing lime droplets, amber-tipped segmented antennae, black eyes.',
    build=build,
    materials=MATS,
    limb_bones=('l1', 'l2', 'l3'),
    legs=legs,
    frame=((-0.045, 0, 0.68), 3.23),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(at_rest(walk, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R'))), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(at_rest(attack, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R')))),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(at_rest(idle, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R'))), loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=hidden(at_rest(cast, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R')))),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=at_rest(burrowed_enter, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R'))),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=at_rest(burrowed_idle, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R')), loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=at_rest(burrowed_attack, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R'))),
           'BurrowedCast': dict(frames=BCAST_FRAMES, pose=at_rest(burrowed_cast, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R'))),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=at_rest(burrowed_leave, ('ant1.L', 'ant1.R'), ('mand.L', 'mand.R')))},
    fx=[FX, CFX, BFX, BCFX],
)
run(UNIT, __file__)
