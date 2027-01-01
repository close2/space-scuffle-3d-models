"""Shock Golem (automaton_directorate): a hunched two-legged assault mech with a cannon as each forearm.
Run: ../kit/unit.sh shock_golem stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.50, 0.49, 0.46); STEEL_L = L(0.64, 0.63, 0.60); STEEL_D = L(0.30, 0.30, 0.31)
GUN = L(0.20, 0.21, 0.23); GUN_L = L(0.33, 0.34, 0.36); BLACK = L(0.07, 0.07, 0.08)
NAVY = L(0.20, 0.31, 0.52); NAVY_L = L(0.32, 0.45, 0.66)
YEL = L(0.86, 0.66, 0.16); YEL_D = L(0.62, 0.45, 0.10)
RUST = L(0.44, 0.31, 0.22); BRASS = L(0.78, 0.60, 0.22)
CYAN = L(0.35, 0.95, 1.0)
PLATE, DARK, GLOWM = 0, 1, 2
MATS = [
    dict(name='Plate', rough=0.5, coat=0.1, metallic=0.45),
    dict(name='Gunmetal', rough=0.38, coat=0.1, metallic=0.85),
    dict(name='Glow', color=CYAN, emit=3.0, rough=0.3),
]

def hazard(freq=7.0, a=YEL, c=BLACK):
    """Diagonal warning stripes in world space (the paint-over sharpens them)."""
    return lambda t, th, co: a if ((co.x + co.z) * freq) % 1.0 < 0.55 else c

def edge(c, r=None, e0=0.75):
    """Plate colour with a worn lighter border across the plate."""
    r = mix(c, STEEL_L, 0.55) if r is None else r
    return lambda t, th, co: mix(c, r, max(ss(e0, 0.98, abs(cos(th))), ss(0.42, 0.5, abs(t - 0.5))))

def box(b, p0, p1, a, c, bone, color, up, e=6, n=16, mat=PLATE, k=2, bev=0.22, bend=0.0, caps=(True, True)):
    """A rounded-edge slab from p0 to p1: a across, c along `up`, flat bevelled ends."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(min(a, c) * bev, ln * 0.3)
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    rad = [(a - bl, c - bl * min(1, c / a))] + [(a, c)] * k + [(a - bl, c - bl * min(1, c / a))]
    b.tube([p0.lerp(p1, t) for t in ts], rad, bone, color, n=n, up=up, e=e, mat=mat, capk=0.03, bend=bend, caps=caps)

def cyl(b, p0, p1, r, bone, color, up, n=14, mat=DARK, rings=0, k=2, bev=0.15):
    """A cylinder with flat ends and optional raised rings."""
    mod = (lambda t, th: 1 + 0.07 * ss(0.55, 0.9, sin(t * pi * rings) ** 2)) if rings else None
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(r * bev, ln * 0.3)
    k = max(k, rings * 6 + 1) if rings else k
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    b.tube([p0.lerp(p1, t) for t in ts], [r - bl] + [r] * k + [r - bl], bone, color, n=n, up=up, mat=mat, capk=0.03, mod=mod)

def rivet(b, p, nrm, bone, r=0.024, color=STEEL_L):
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    b.blob(V(p), ax * r, r, r * 0.7, bone, color, up=nrm, n=6, k=4, mat=PLATE)

def lamp(b, p, nrm, r, bone):
    """A cyan lens in a dark round housing."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 1.2, V(p) + nrm * r * 0.25, r * 1.5, bone, lambda t, th, co: mix(GUN, GUN_L, t), ax, n=12)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.5, bone, CYAN, up=nrm, n=12, k=6, mat=GLOWM)

# ------------------------------------------------------------------ torso
HC = V((0.12, 0, 2.12))            # hull centre
HAX = (0.62, 0.70, 0.64)           # hull half axes

def hull(n):
    """Point on the hull's surface in direction n from its centre, and the surface normal there."""
    n = V(n).normalized()
    p = n / sqrt(sum((n[i] / HAX[i]) ** 2 for i in range(3)))
    nr = V([p[i] / HAX[i] ** 2 for i in range(3)]).normalized()
    return HC + p, nr

def plate(b, n, hw, hh, color, bone='torso', lift=0.03, th=0.05, tang=None, e=5, bend=-0.22, k=5):
    """A curved armour plate lying on the hull: hw half length along `tang` (default: upward), hh half width."""
    p, nr = hull(n)
    tang = V(tang) if tang else Z
    u = (tang - nr * tang.dot(nr)).normalized()
    c = p + nr * lift
    pts = [c + u * hw * f - nr * (0.5 * hw * f * f / 0.66) for f in (-1, -0.5, 0, 0.5, 1)]
    b.tube(pts, [(hh * 0.9, th), (hh, th), (hh, th), (hh, th), (hh * 0.9, th)], bone, color, up=nr, e=e, n=16,
           bend=bend, capk=0.1, k=k, mat=PLATE)
    def at(f, g, out=0.0):
        """Point on the plate's outer face: f along (-1..1), g across (-1..1)."""
        return c + u * hw * f + nr.cross(u) * hh * g + nr * (th + out - 0.5 * hw * f * f / 0.66 + bend * hh * g * g)
    return at, nr

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    ubone('pelvis', (-0.05, 0, 1.42), (-0.05, 0, 1.62), 'root')
    ubone('torso', (-0.02, 0, 1.62), (0.10, 0, 2.5), 'pelvis')
    ubone('eye', (0.60, 0, 2.16), (0.80, 0, 2.12), 'torso')
    # pelvis block, waist rings, codpiece
    box(b, (-0.05, -0.36, 1.42), (-0.05, 0.36, 1.42), 0.26, 0.19, 'pelvis', GUN_L, Z, mat=DARK)
    cyl(b, (-0.04, 0, 1.50), (0.0, 0, 1.74), 0.33, 'pelvis', lambda t, th, co: mix(GUN, GUN_L, sin(t * pi * 3) ** 2),
        (1, 0, 0), rings=3, n=18)
    box(b, (0.24, 0, 1.52), (0.30, 0, 1.10), 0.20, 0.09, 'pelvis', edge(NAVY), (1, 0, 0.2), k=3)
    box(b, (0.22, 0, 1.56), (0.25, 0, 1.44), 0.25, 0.11, 'pelvis', edge(STEEL), (1, 0, 0.2))
    box(b, (-0.30, 0, 1.56), (-0.36, 0, 1.22), 0.22, 0.08, 'pelvis', edge(STEEL_D), (-1, 0, 0.2), k=3)
    for s in (1, -1):
        b.side = s
        cyl(b, (-0.05, 0.30, 1.42), (-0.05, 0.62, 1.42), 0.17, 'pelvis', GUN, (1, 0, 0))
        rivet(b, (0.345, 0.12, 1.42), (1, 0, 0.1), 'pelvis'); rivet(b, (0.385, 0.12, 1.20), (1, 0, 0.1), 'pelvis')
    b.side = 1
    # hull: a hunched egg
    b.blob(HC, (0.07, 0, HAX[2]), HAX[1], HAX[0], 'torso',
           lambda t, th, co: mix(STEEL_D, STEEL, ss(-0.4, 0.6, sin(th))), up=(1, 0, -0.11), e=2.5, n=28, k=16, mat=PLATE)
    # face: navy hood over the eye, yellow chin plate under it
    plate(b, (1, 0, 0.42), 0.30, 0.25, edge(NAVY), lift=0.06, th=0.07)
    plate(b, (1, 0, 0.95), 0.16, 0.20, edge(STEEL), lift=0.07, th=0.05)
    at, nr = plate(b, (1, 0, -0.48), 0.25, 0.30, edge(YEL, YEL_D), lift=0.06, th=0.08)
    for g in (-0.65, 0.65):
        for f in (-0.6, 0.6):
            rivet(b, at(f, g), nr, 'torso')
    plate(b, (0.25, 0, 1), 0.30, 0.26, edge(YEL, YEL_D), lift=0.05, th=0.06, tang=(1, 0, 0))   # collar
    # the eye: a dark socket block with one big lens and a small one under it
    box(b, (0.60, 0, 2.15), (0.80, 0, 2.11), 0.15, 0.13, 'eye', GUN_L, Z, mat=DARK, e=4)
    lamp(b, (0.81, 0, 2.125), (1, 0, -0.15), 0.075, 'eye')
    lamp(b, (0.77, -0.07, 1.985), (1, 0, -0.3), 0.03, 'eye')
    for s in (1, -1):
        b.side = s
        # riveted grey cheek plates, navy flank plates, lamps
        at, nr = plate(b, (0.72, 0.62, 0.38), 0.30, 0.22, edge(STEEL), lift=0.05)
        for f, g in ((-0.7, -0.65), (0.7, -0.65), (-0.7, 0.65), (0.7, 0.65)):
            rivet(b, at(f, g), nr, 'torso')
        plate(b, (0.72, 0.66, -0.42), 0.24, 0.22, edge(NAVY), lift=0.05)
        plate(b, (-0.05, 1, -0.1), 0.34, 0.30, edge(STEEL_D), lift=0.03)
        plate(b, (-0.8, 0.55, 0.2), 0.36, 0.28, edge(STEEL), lift=0.04)
        plate(b, (-0.8, 0.5, -0.6), 0.22, 0.26, edge(NAVY), lift=0.04)
        p, nr = hull((0.8, 0.42, 0.5)); lamp(b, p + nr * 0.10, nr, 0.062, 'torso')
        p, nr = hull((0.75, 0.5, -0.75)); lamp(b, p + nr * 0.07, nr, 0.05, 'torso')
        # roof: vent box with a glowing grille, exhaust stub
        p, nr = hull((-0.1, 0.5, 1))
        box(b, p - nr * 0.05 + V((-0.16, 0, 0)), p - nr * 0.05 + V((0.16, 0, 0)), 0.14, 0.12, 'torso', edge(STEEL), nr)
        for i in range(3):
            x = -0.09 + 0.09 * i
            box(b, p + nr * 0.075 + V((x, -0.09, 0)), p + nr * 0.075 + V((x, 0.09, 0)), 0.028, 0.012, 'torso', CYAN, nr, mat=GLOWM, n=8)
        p, nr = hull((-0.7, 0.42, 1))
        cyl(b, p - nr * 0.05, p + nr * 0.2, 0.10, 'torso', lambda t, th, co: mix(GUN_L, GUN, t), (1, 0, 0), rings=2)
        # shoulder axle
        cyl(b, (0.10, 0.55, 2.34), (0.10, 0.84, 2.34), 0.22, 'torso', GUN, (1, 0, 0), rings=2)
    b.side = 1
    plate(b, (-1, 0, 0.3), 0.40, 0.26, edge(STEEL_D), lift=0.04)
    p, nr = hull((-1, 0, -0.1)); lamp(b, p + nr * 0.06, nr, 0.05, 'torso')

# ------------------------------------------------------------------ arms and guns
SH, EL = V((0.10, 1.08, 2.30)), V((0.14, 1.14, 1.52))
GD = V((0.86, 0, -0.51)).normalized()     # gun axis at rest
GU = V((-GD.z, 0, GD.x))                  # gun "up"
MUZ = 1.40                                # muzzle distance from the elbow along GD

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ba, dr = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'barrel', 'drum'))
    ubone(pa, (0.10, 0.80, 2.36), (0.10, 1.45, 2.40), 'torso', s)
    ubone(ua, SH, EL, 'torso', s)
    ubone(fa, EL, EL + GD * 0.5, ua, s)
    ubone(ba, EL + GD * 0.5, EL + GD * MUZ, fa, s)
    # mark for the game: where the shell leaves (the front face of the muzzle ring) and its direction
    ubone('fx_muzzle' + sfx, EL + GD * (MUZ + 0.004), EL + GD * (MUZ + 0.104), ba, s)
    ubone(dr, EL - GD * 0.30 + V((0, 0.3, 0)), EL + GD * 0.14 + V((0, 0.3, 0)), fa, s)
    # pauldron: hazard band next to the body, navy dome, grey trim
    PC = V((0.10, 0, 2.46))
    def pcol(t, th, co):
        if t < 0.30:
            return hazard(5.0)(t, th, co)
        return mix(NAVY, NAVY_L, ss(0.2, 1.0, sin(th)) * 0.6)
    b.tube([PC + V((0, y, dz)) for y, dz in ((0.74, 0), (0.80, 0), (1.00, 0.01), (1.18, -0.01), (1.34, -0.05), (1.46, -0.12))],
           [(0.36, 0.30), (0.43, 0.36), (0.45, 0.38), (0.43, 0.36), (0.35, 0.29), (0.20, 0.16)], pa, pcol,
           up=Z, e=4.2, n=28, k=16, capk=0.35, mat=PLATE)
    for y0, y1, g in ((0.76, 0.84, 1.045), (0.97, 1.03, 1.035)):     # trim hoops
        b.tube([PC + V((0, y0, 0)), PC + V((0, y1, 0.004))], [(0.445 * g, 0.375 * g)] * 2, pa, STEEL, up=Z, e=4.2, n=28, capk=0.02)
    b.tube([PC + V((0, 1.20, -0.06)), PC + V((0, 1.36, -0.09)), PC + V((0, 1.47, -0.14))],
           [(0.27, 0.20), (0.29, 0.22), (0.19, 0.13)], pa, edge(STEEL, STEEL_L, 0.9), up=Z, e=4.5, n=20, k=7, capk=0.25)
    for x in (-0.17, 0.17):
        rivet(b, PC + V((x, 1.50, -0.13)), (0, 1, 0.2), pa, r=0.035)
    box(b, PC + V((-0.40, 1.08, -0.36)), PC + V((0.40, 1.08, -0.36)), 0.30, 0.05, pa, edge(STEEL), Z, k=3)        # lower lip
    for ang in (-60, -20, 20, 60):
        p = PC + V((0.46 * sin(radians(ang)) * 0.95, 0.90, 0.39 * cos(radians(ang)) * 0.95))
        rivet(b, p, (sin(radians(ang)), 0, cos(radians(ang))), pa, r=0.03)
    # upper arm, elbow
    cyl(b, SH + V((0, 0, 0.05)), SH.lerp(EL, 0.35), 0.17, ua, GUN, (1, 0, 0), rings=2)
    box(b, SH.lerp(EL, 0.28), SH.lerp(EL, 0.86), 0.19, 0.21, ua, edge(YEL, YEL_D), (1, 0, 0), k=3)
    cyl(b, EL + V((0, -0.27, 0)), EL + V((0, 0.27, 0)), 0.20, ua, lambda t, th, co: mix(GUN, GUN_L, abs(2 * t - 1)), (1, 0, 0), n=16)
    # gun housing
    G = lambda f, u=0.0, y=0.0: EL + GD * f + GU * u + V((0, y, 0))
    box(b, G(-0.36), G(0.52), 0.235, 0.27, fa, edge(mix(STEEL_D, RUST, 0.35)), GU, k=4)
    box(b, G(-0.28, 0.27), G(0.46, 0.27), 0.13, 0.055, fa, hazard(6.0), GU, k=12)                 # top rail
    box(b, G(-0.30, -0.27), G(0.40, -0.27), 0.15, 0.05, fa, RUST, GU, k=3)
    for f in (-0.22, 0.38):
        box(b, G(f, -0.02), G(f + 0.10, -0.02), 0.275, 0.31, fa, edge(RUST, STEEL), GU)             # clamps
        for y in (-0.19, 0.19):
            rivet(b, G(f + 0.05, 0.30, y), GU, fa)
    box(b, G(-0.42, 0.12), G(-0.34, 0.12), 0.13, 0.10, fa, STEEL_D, GU)
    for i in range(3):
        box(b, G(-0.435, 0.07 + 0.05 * i, -0.09), G(-0.435, 0.07 + 0.05 * i, 0.09), 0.012, 0.016, fa, CYAN, GD * -1, mat=GLOWM, n=8)
    # shell drums on both flanks, brass banded
    def dcol(t, th, co):
        return BRASS if 0.12 < t < 0.24 or 0.76 < t < 0.88 else mix(GUN, GUN_L, ss(-1, 1, sin(th)))
    for u in (-0.12, 0.12):
        cyl(b, G(-0.30, u, 0.27), G(0.14, u, 0.27), 0.105, dr, dcol, GU, k=18, n=12)
    cyl(b, G(-0.26, 0.0, -0.26), G(0.10, 0.0, -0.26), 0.10, fa, dcol, GU, k=18, n=12)
    # barrel: sleeve on the housing, sliding barrel with a heavy muzzle ring, bore
    cyl(b, G(0.50), G(0.68), 0.215, fa, GUN_L, GU, n=16)
    bc = lambda t, th, co: mix(mix(GUN, GUN_L, ss(-0.2, 1.0, sin(th)) * 0.8), STEEL_D, ss(0.80, 0.84, t))
    b.tube([G(0.40), G(0.46), G(1.12), G(1.14), G(MUZ - 0.02), G(MUZ), G(MUZ + 0.004)],
           [0.14, 0.155, 0.155, 0.205, 0.205, 0.19, 0.125], ba, bc, up=GU, n=18, caps=(True, False), mat=DARK)
    b.tube([G(MUZ + 0.004), G(MUZ - 0.30)], [0.125, 0.11], ba, BLACK, up=GU, n=18, caps=(False, True), mat=DARK)
    for f in (0.80, 0.95):
        cyl(b, G(f), G(f + 0.05), 0.175, ba, STEEL_D, GU, n=16)
    # under-barrel tube
    cyl(b, G(0.30, -0.25), G(MUZ - 0.08, -0.25), 0.06, ba, GUN_L, GU, n=10)
    b.tube([G(MUZ - 0.08, -0.25), G(MUZ - 0.2, -0.25)], [0.04, 0.04], ba, BLACK, up=GU, n=10, mat=DARK)
    box(b, G(1.00, -0.30), G(1.00, -0.08), 0.05, 0.035, ba, STEEL_D, GD, n=8)

# ------------------------------------------------------------------ legs
DZ = 0.24                          # the upper body (modelled around a hip height of 1.42) is lifted by this
HIP, ANK = V((-0.05, 0.52, 1.42 + DZ)), V((-0.16, 0.62, 0.25))
L1, L2 = 0.86, 0.90
POLE = V((1, 0, 0.12))
TOE = V((0.36, 0.62, 0.08))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = ('%s%s' % (n, sfx) for n in ('thigh', 'shin', 'foot'))
    K, _ = ik2(HIP, ANK, L1, L2, POLE)
    bone(th, HIP, K, 'pelvis', s); bone(sh, K, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td, sd = (K - HIP).normalized(), (ANK - K).normalized()
    tf, sf = V((0, 1, 0)).cross(td) * -1, V((0, 1, 0)).cross(sd) * -1     # "front" of each segment
    if tf.x < 0: tf = -tf
    if sf.x < 0: sf = -sf
    cyl(b, HIP + V((0, -0.20, 0)), HIP + V((0, 0.22, 0)), 0.21, th, lambda t, a, co: mix(GUN, GUN_L, t), (1, 0, 0), n=16)
    box(b, HIP + td * 0.05, K - td * 0.05, 0.17, 0.19, th, GUN_L, tf, mat=DARK)
    box(b, HIP + td * 0.10 + tf * 0.13, K - td * 0.12 + tf * 0.13, 0.215, 0.13, th, edge(STEEL), tf, k=4, bend=-0.12)
    for f in (0.2, 0.8):
        for y in (-0.15, 0.15):
            rivet(b, HIP.lerp(K, f) + tf * 0.265 + V((0, y, 0)), tf, th)
    box(b, HIP + td * 0.10 + V((0, 0.19, 0)), K - td * 0.20 + V((0, 0.19, 0)), 0.16, 0.045, th, edge(STEEL_D), (0, 1, 0), k=3)
    # knee: axle and a hazard-striped guard on the shin
    cyl(b, K + V((0, -0.23, 0)), K + V((0, 0.25, 0)), 0.17, sh, lambda t, a, co: mix(GUN, GUN_L, t), (1, 0, 0), n=16)
    box(b, K + sf * 0.20 - sd * 0.10, K + sf * 0.22 + sd * 0.24, 0.235, 0.085, sh, hazard(6.0), sf, k=10, bend=-0.15)
    box(b, K + sd * 0.05, ANK - sd * 0.02, 0.16, 0.17, sh, GUN_L, sf, mat=DARK)
    # greave
    b.tube([K + sd * 0.30 + sf * 0.03, K + sd * 0.40 + sf * 0.04, ANK - sd * 0.10 + sf * 0.04, ANK + sd * 0.0 + sf * 0.04],
           [(0.20, 0.20), (0.235, 0.24), (0.27, 0.29), (0.24, 0.26)], sh, lambda t, th, co: mix(NAVY, NAVY_L, 0.35 * ss(0.3, 1.0, sin(th))), up=sf, e=5, n=16, capk=0.05)
    for y in (-0.17, 0.17):
        rivet(b, K + sd * 0.50 + sf * 0.275 + V((0, y, 0)), sf, sh); rivet(b, ANK - sd * 0.14 + sf * 0.32 + V((0, y, 0)), sf, sh)
    # pistons: hip to thigh, thigh to calf (blended between the two bones they join)
    def piston(p0, p1, b0, b1, r):
        w = lambda t, co: [(b0, 1 - t), (b1, t)]
        b.tube([p0, p0.lerp(p1, 0.55), p0.lerp(p1, 0.56), p1], [r, r, r * 0.55, r * 0.55], w,
               lambda t, a, co: GUN if t < 0.555 else STEEL_L, up=(0, 1, 0), n=8, mat=DARK, capk=0.3)
    piston(V((-0.28, 0.42, 1.50 + DZ)), HIP.lerp(K, 0.45) - tf * 0.20, 'pelvis', th, 0.05)
    piston(HIP.lerp(K, 0.45) - tf * 0.22, K.lerp(ANK, 0.45) - sf * 0.22, th, sh, 0.05)
    # foot: ankle block, sole, three toes, heel spur
    A = ANK
    cyl(b, A + V((0, -0.2, 0)), A + V((0, 0.2, 0)), 0.13, ft, GUN, (1, 0, 0))
    box(b, A + V((-0.20, 0, -0.14)), A + V((0.22, 0, -0.15)), 0.24, 0.10, ft, edge(STEEL_D), Z)
    for y, x1, yaw in ((-0.19, 0.50, -0.10), (0.0, 0.58, 0.0), (0.19, 0.50, 0.10)):
        p0 = A + V((0.16, y, -0.12))
        p1 = A + V((x1, y + yaw, -0.18))
        b.tube([p0, p0.lerp(p1, 0.5) + Z * 0.03, p1], [(0.085, 0.10), (0.085, 0.085), (0.07, 0.055)], ft, edge(STEEL, STEEL_L, 0.9),
               up=Z, e=5, n=12, capk=0.3)
    b.tube([A + V((-0.14, 0, -0.10)), A + V((-0.34, 0, -0.19))], [(0.11, 0.10), (0.08, 0.05)], ft, STEEL_D, up=Z, e=5, n=12, capk=0.3)

def ubone(name, head, tail, parent, s=1):
    bone(name, V(head) + Z * DZ, V(tail) + Z * DZ, parent, s)

def build(b):
    raw, lift = b.vert, [DZ]
    b.vert = lambda co, color, bn, t: raw(co + Z * lift[0], color, bn, t)
    build_torso(b)
    for s in (1, -1):
        build_arm(b, s)
    lift[0] = 0.0
    for s in (1, -1):
        build_leg(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 26
STRIDE, DUTY = 0.56, 0.62

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.20, s=s, droop=14)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """Heavy two-legged walk: the body drops after each footfall, leans over the standing leg, the guns lag."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    sway = cos(w - 0.62 * pi)                    # +1 when the left leg carries
    dip = -0.045 - 0.05 * cos(2 * w - 0.9)
    fk = {
        'pelvis': (Rz(d(4.0) * sin(w + 0.3)) @ Rx(d(-2.5) * sway), (0.02 * sin(2 * w - 0.4), 0.075 * sway, dip)),
        'torso': (Rz(d(-6.0) * sin(w + 0.3)) @ Rx(d(-1.5) * sway) @ Ry(d(3.0) + d(2.5) * sin(2 * w - 1.6)),),
        'eye': (Rz(d(4.0) * sin(w - 0.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['uarm' + sfx] = (Ry(d(7.0) * sin(w + o + 0.4)) @ Rx(s * d(1.5) * sin(2 * w - 2.0)),)
        fk['pauld' + sfx] = (Ry(d(3.0) * sin(w + o + 0.4)) @ Rx(s * d(-2.5) * (0.5 + 0.5 * sin(2 * w - 2.2))),)
        fk['farm' + sfx] = (Ry(d(4.0) * sin(2 * w - 2.4) + d(3.0) * sin(w + o - 0.4)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), {}

IDLE_FRAMES = 48
CHECK = {'.L': 8.0, '.R': 26.0}                 # pose frames at which each gun is lifted and its drum cycled

def idle(f):
    """Standing guard, from and to the rest pose: the hydraulics sink and lift the body twice while the weight
    shifts from leg to leg, the torso swivels left and right with the eye scanning ahead of it, the arms swing,
    and each gun in turn is lifted while its drum makes one whole turn (left 8-24, right 26-42)."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(2 * w)
    Rp = Rz(d(3.0) * sin(w)) @ Rx(d(-2.5) * sin(w))
    Rt = Rz(d(9.0) * osc(w, 0.5)) @ Ry(d(3.5) * br) @ Rx(d(2.0) * sin(w))
    fk = {
        'pelvis': (Rp, (-0.015 * br, 0.06 * sin(w), -0.07 * br)),
        'torso': (Rt,),
        'eye': (Rz(d(14.0) * osc(w, 1.3)) @ Ry(d(-4.0) * br),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        t0 = CHECK[sfx]
        up = curve([(0, 0, 's'), (t0, 0, 's'), (t0 + 5, 1, 's'), (t0 + 11, 1, 's'), (t0 + 16, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
        Ru = Ry(d(5.0) * osc(w, 1.2 + 0.6 * s) - d(7.0) * up) @ Rx(s * d(-3.0) * up)
        Rf = Ry(d(-4.0) * br - d(15.0) * up)
        fk['uarm' + sfx] = (Ru,)
        fk['pauld' + sfx] = (Ry(d(-3.0) * up) @ Rx(s * d(-4.0) * br),)
        fk['farm' + sfx] = (Rf,)
        ax = (Rf @ Ru @ Rt @ Rp).to_3x3() @ GD
        fk['barrel' + sfx] = (Matrix.Identity(4), (0, 0, 0))
        fk['drum' + sfx] = (Matrix.Rotation(d(360) * curve([(t0 + 4, 0, 's'), (t0 + 13, 1, 's')], f), 4, ax),)
    return fk, planted, {}

FIRE = {'.L': 8.0, '.R': 12.0}                  # pose frames at which each gun fires
AIM = 26.0                                      # degrees the guns are raised to level them

def attack(f):
    """Concussive Shells: brace and level both guns (0-7), the left fires at 8 and the right at 12, each with a hard
    barrel recoil, an arm kick and the whole body rocking back; settle and lower the guns to the rest pose at 26."""
    d = radians
    N = ATTACK_FRAMES

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(N, 0, 's')], f - lag)

    def kick(t0, amp, rise=1.5, fall=7.0):
        return curve([(t0, 0, 's'), (t0 + rise, amp, 'o'), (t0 + rise + fall, 0, 's')], f)
    rock = kick(8, 1.0) + kick(12, 1.0)
    crouch = c([(6, -0.10, 's'), (16, -0.08, 's')])
    pitch = c([(6, 5, 's'), (16, 4, 's')]) - 7.0 * rock
    fk = {
        'pelvis': (Ry(d(-2.0 * rock)), (-0.02 * c([(6, 1, 's'), (16, 1, 's')]) - 0.11 * rock, 0, crouch + 0.02 * rock)),
        'torso': (Ry(d(pitch)) @ Rz(d(3.0) * (kick(8, 1.0) - kick(12, 1.0))),),
        'eye': (Ry(d(c([(6, -4, 's'), (16, -4, 's')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        t0 = FIRE[sfx]
        k = kick(t0, 1.0, 1.2, 8.0)
        up = c([(6, 1, 's'), (18, 1, 's')])
        fk['uarm' + sfx] = (Ry(d(-12 * up - 5 * k)) @ Rx(s * d(-3 * up)),)
        fk['pauld' + sfx] = (Ry(d(-5 * up - 4 * k)) @ Rx(s * d(-5 * k)),)
        fk['farm' + sfx] = (Ry(d(-(AIM - 7) * up - 7 * k)),)
        # the barrel slides back into the housing along its own (pitched) axis
        ang = d(pitch - 2.0 * rock - 12 * up - 5 * k - (AIM - 7) * up - 7 * k)
        ax = Ry(ang) @ GD
        slide = kick(t0, 1.0, 1.0, 9.0)
        fk['barrel' + sfx] = (Matrix.Identity(4), tuple(ax * (-0.34 * slide)))
        fk['drum' + sfx] = (Matrix.Rotation(d(360) * curve([(t0, 0, 's'), (t0 + 9, 1, 'o')], f), 4, ax),)   # a full turn: ends at rest
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
_shot = {}

def shot(sfx):
    """Muzzle point and firing direction of one gun at the frame it fires (read from the posed rig)."""
    if sfx not in _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(FIRE[sfx]) + 1)
        pb = bpy.data.objects['shock_golemRig'].pose.bones['barrel' + sfx]
        _shot[sfx] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot[sfx]

SPEED = 0.5    # shell travel per frame

def shell(sfx, across, half):
    def seg(fr):
        m, dr_ = shot(sfx)
        p = m + dr_ * (0.15 + SPEED * max(0.0, fr - (FIRE[sfx] + 1)))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half
        return p - a, p + a
    return seg

def flash(sfx, across, half):
    """A cone of fire growing out of the muzzle over two frames."""
    def seg(fr):
        m, dr_ = shot(sfx)
        u = max(0.0, min(1.0, (fr - (FIRE[sfx] + 1)) / 1.5))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (0.25 + 1.2 * sin(pi * min(u * 1.1, 1.0)))
        p = m + dr_ * (0.02 + 0.75 * u)
        return p - a, p + a
    return seg

def fx_trails():
    out = []
    for sfx in ('.L', '.R'):
        t0 = FIRE[sfx] + 1
        for across in ((0, 0, 1), (0, 1, 0)):
            # every window opens before the shot, while the segment still rests at the muzzle, so that the ribbon
            # has its full width and brightness from the muzzle on
            out.append(dict(seg=flash(sfx, across, 0.42), window=(t0 - 1.5, t0 + 1.5), reach=1.0, sparks=0.05 if across[2] else 0,
                            fade=2.4, color=(0.35, 0.95, 1.0), spark_size=1.4))
            out.append(dict(seg=shell(sfx, across, 0.085), window=(t0 - 7, t0 + 8), reach=1.0, sparks=0.12 if across[2] else 0, fade=6.0))
            out.append(dict(seg=shell(sfx, across, 0.17), window=(t0 - 7, t0 + 8), reach=1.0, sparks=0, fade=1.6, color=(0.8, 1.0, 1.0)))
    return out

def _unkeyed_marks(bake):
    """The `fx_` bones are marks for the game (docs/media/effects-3d.md, 3.1) and carry no animation, but the kit
    keys every bone of the skeleton: their curves are removed from each clip after it is baked."""
    def wrapped(self, name, *args, **kw):
        bake(self, name, *args, **kw)
        for layer in bpy.data.actions[name].layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in [fc for fc in bag.fcurves if fc.data_path.startswith('pose.bones["fx_')]:
                        bag.fcurves.remove(fc)
    return wrapped

Rig.bake = _unkeyed_marks(Rig.bake)

UNIT = dict(
    slug='shock_golem',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/shock_golem_idle.png',
    describe='a heavy two-legged armoured assault mech with a hunched round torso, huge shoulder pauldrons and a big cannon as each forearm',
    paint_style='worn riveted steel armour plates in grey, navy blue and yellow with black-and-yellow hazard stripes, scratches and rust, dark gunmetal joints and cannon barrels, glowing cyan lenses and vents.',
    build=build,
    materials=MATS,
    limb_bones=('pauld', 'uarm', 'farm', 'barrel', 'drum', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=(0.20, 0.85, 1.0), trails=fx_trails()),
)
run(UNIT, __file__)
