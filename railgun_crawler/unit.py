"""Railgun Crawler (automaton_directorate): a tank on four track units with a turret carrying two railguns.
Run: ../kit/unit.sh railgun_crawler stills clip=Walk clip=Attack

The tread of each track is 18 cleats on a stadium-shaped path. In the drive clip every cleat advances exactly one
pitch per loop, so the loop is seamless: the cleats on a straight run or on a wheel share one bone (slide or
rotate), and the one cleat that crosses each of the four tangent points during the loop has a bone of its own.
Treads and wheels are never painted (their material has paint=False): a paint-over would differ from cleat to
cleat and pop at every loop."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.50, 0.49, 0.46); STEEL_L = L(0.64, 0.63, 0.60); STEEL_D = L(0.30, 0.30, 0.31)
GUN = L(0.20, 0.21, 0.23); GUN_L = L(0.33, 0.34, 0.36); BLACK = L(0.07, 0.07, 0.08)
NAVY = L(0.22, 0.33, 0.55); NAVY_L = L(0.34, 0.47, 0.68)
YEL = L(0.88, 0.67, 0.16); YEL_D = L(0.62, 0.45, 0.10)
RUST = L(0.40, 0.31, 0.24); BRASS = L(0.78, 0.60, 0.22)
TRK = L(0.25, 0.22, 0.19); TRK_L = L(0.43, 0.39, 0.33); TRK_D = L(0.10, 0.09, 0.085); HUB = L(0.40, 0.38, 0.35)
CYAN = L(0.35, 0.95, 1.0)
PLATE, DARK, GLOWM, TRACK = 0, 1, 2, 3
MATS = [
    dict(name='Plate', rough=0.5, coat=0.1, metallic=0.45),
    dict(name='Gunmetal', rough=0.38, coat=0.1, metallic=0.85),
    dict(name='Glow', color=CYAN, emit=2.0, rough=0.3),
    dict(name='Track', rough=0.55, coat=0.0, metallic=0.6, paint=False),
    dict(name='Strut', color=L(0.27, 0.27, 0.29), rough=0.45, coat=0.0, metallic=0.7),          # siege mode geometry (unpainted)
    dict(name='StrutPaint', color=L(0.70, 0.52, 0.13), rough=0.55, coat=0.0, metallic=0.3),
    dict(name='StrutBlue', color=L(0.20, 0.30, 0.50), rough=0.55, coat=0.0, metallic=0.3),
    dict(name='Mantlet', color=L(0.34, 0.40, 0.50), rough=0.5, coat=0.0, metallic=0.45),
]
STRUT, STRUTP, STRUTB, MANT = 4, 5, 6, 7
Y = V((0, 1, 0)); X = V((1, 0, 0))

def hazard(freq=7.0, a=YEL, c=BLACK):
    """Diagonal warning stripes in world space (the paint-over sharpens them)."""
    return lambda t, th, co: a if ((co.x + co.z + co.y) * freq) % 1.0 < 0.55 else c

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

def lamp(b, p, nrm, r, bone, hood=NAVY):
    """A cyan lens in a round housing."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 1.6, V(p) + nrm * r * 0.25, r * 1.5, bone, lambda t, th, co: mix(hood, GUN, ss(0.6, 0.9, t)), ax, n=12, mat=PLATE)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.5, bone, CYAN, up=nrm, n=12, k=6, mat=GLOWM)

# ------------------------------------------------------------------ tracks
N1, N2 = 3, 5                       # cleats on a straight run, cleats on half a wheel
NC = 2 * (N1 + N2)                  # cleats per track
RC = 0.36                           # radius of the cleat line on the end wheels
PITCH = pi * RC / N2                # cleat pitch = ground distance per drive loop
DD = N1 * PITCH                     # distance between the end wheel axles
CT, GR = 0.035, 0.052               # half thickness of a cleat, height of its grouser bar
ZC = RC + CT + GR                   # axle height: the grousers touch the ground
TW = 0.25                           # half width of the tread
RROAD, NROAD = PITCH * 6 / (2 * pi), 6      # the road wheel turns a sixth per loop and has six-fold symmetry
ZROAD = 0.30
TRACKS = (('kF', 0.93, 1.04), ('kR', -0.83, 1.04))    # name, centre x, centre y (left side)
SECT = ('top', 'fa', 'bot', 'ra')

def path(s):
    """Cleat line of a track: (x from the track centre, z, pitch angle) at arc length s. The top run goes forward,
    the front arc down, the bottom run back, the rear arc up."""
    s %= NC * PITCH
    if s < DD:
        return -DD / 2 + s, ZC + RC, 0.0
    s -= DD
    if s < pi * RC:
        a = s / RC
        return DD / 2 + RC * sin(a), ZC + RC * cos(a), a
    s -= pi * RC
    if s < DD:
        return DD / 2 - s, ZC - RC, pi
    a = (s - DD) / RC
    return -DD / 2 - RC * sin(a), ZC - RC * cos(a), pi + a

def cleat_bone(i):
    """Section a cleat belongs to, or 'x<n>' for the last cleat of a section, which crosses into the next one."""
    for j, n in enumerate((N1, N2, N1, N2)):
        if i < n:
            return SECT[j] if i < n - 1 else 'x%d' % j
        i -= n

def wheel(b, cx, cz, y0, y1, r, bone, nsym, teeth=0.0):
    """A wheel on a Y axle from y0 (inboard) to y1 (the dished outer face), n-fold symmetric about its axle."""
    prof = [(y0, r * 0.92), (y0 + 0.012, r), (y1 - 0.045, r), (y1 - 0.030, r * 0.96), (y1 - 0.027, r * 0.80),
            (y1 - 0.024, r * 0.78), (y1 - 0.010, r * 0.42), (y1 - 0.008, r * 0.40), (y1 + 0.006, r * 0.36), (y1 + 0.016, r * 0.20)]
    def col(t, th, co):
        rr = hypot(co.x - cx, co.z - cz) / r
        ang = atan2(co.z - cz, co.x - cx)
        if rr > 0.9:
            return mix(TRK, TRK_L, 0.8 if co.y > y1 - 0.04 else 0.2)
        if rr > 0.41:
            return TRK_D if cos(nsym * ang) > 0.0 else TRK_L
        return TRK_L if rr > 0.3 else HUB
    mod = (lambda t, th: 1 + (teeth * cos(nsym * th) if t < 0.25 else 0.0)) if teeth else None
    b.tube([(cx, y, cz) for y, _ in prof], [q for _, q in prof], bone, col, n=4 * nsym if nsym < 8 else 2 * nsym, up=X, mat=TRACK, capk=0.05, mod=mod)

def build_track(b, name, xc, yc, s, plate):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    bn = lambda part: '%s_%s%s' % (name, part, sfx)
    top = V((xc, yc, ZC + RC))
    for part, head in (('top', top), ('bot', V((xc, yc, ZC - RC))),
                       ('fa', V((xc + DD / 2, yc, ZC))), ('ra', V((xc - DD / 2, yc, ZC))),
                       ('wf', V((xc + DD / 2, yc, ZC))), ('wr', V((xc - DD / 2, yc, ZC)))):
        bone(bn(part), head, head + V((0.2, 0, 0)), 'root', s)
    for j, dx in enumerate((0.0,)):
        h = V((xc + dx, yc + TW, ZROAD))
        bone(bn('r%d' % j), h, h + V((0, 0.12, 0)), 'root', s)
    # the tread: cleats with a grouser bar, on a black belt
    ccol = edge(TRK, TRK_L, 0.6)
    for i in range(NC):
        x, z, a = path((i + 0.5) * PITCH)
        c = V((xc + x, yc, z))
        nr = V((sin(a), 0, cos(a)))
        part = cleat_bone(i)
        if part.startswith('x'):
            bone(bn(part), c, c + V((cos(a), 0, -sin(a))) * 0.1, 'root', s)
        box(b, c - Y * TW, c + Y * TW, PITCH * 0.42, CT, bn(part), ccol, nr, n=8, mat=TRACK, e=5)
        box(b, c - Y * (TW - 0.03) + nr * (CT + GR / 2), c + Y * (TW - 0.03) + nr * (CT + GR / 2), PITCH * 0.21, GR / 2 + 0.004,
            bn(part), edge(TRK_L, HUB, 0.5), nr, n=8, mat=TRACK, e=4)
    k = 2 * NC
    belt = []
    for i in range(4 * NC + 1):
        x, z, a = path((i / 4 + 0.5 * N1) * PITCH)
        belt.append(V((xc + x, yc, z)) - V((sin(a), 0, cos(a))) * 0.042)
    b.tube(belt, [(0.022, TW - 0.012)] * len(belt), 'root', TRK_D, n=8, up=Y, e=5, mat=TRACK, caps=(False, False))
    # sprocket and idler, two road wheels on the outer face
    wheel(b, xc + DD / 2, ZC, yc - TW + 0.04, yc + TW + 0.015, 0.295, bn('wf'), 2 * N2, teeth=0.05)
    wheel(b, xc - DD / 2, ZC, yc - TW + 0.04, yc + TW + 0.015, 0.295, bn('wr'), 2 * N2, teeth=0.05)
    for j, dx in enumerate((0.0,)):
        wheel(b, xc + dx, ZROAD, yc + TW + 0.012, yc + TW + 0.075, RROAD, bn('r%d' % j), NROAD)
    # the pod: frame inside the loop, armour plate on its outer face, bogie arm, axle beam to the hull
    box(b, (xc - 0.38, yc, ZC), (xc + 0.38, yc, ZC), TW - 0.035, 0.21, 'root', GUN_L, Z, mat=DARK)
    box(b, (xc - 0.17, yc + TW - 0.012, ZC + 0.19), (xc + 0.17, yc + TW - 0.012, ZC + 0.19), 0.07, 0.028, 'root', plate, Y, k=3)
    for dx in (-0.1, 0.1):
        rivet(b, (xc + dx, yc + TW + 0.018, ZC + 0.19), Y, 'root')
    box(b, (xc - 0.30, yc + TW + 0.02, ZC), (xc + 0.30, yc + TW + 0.02, ZC), 0.06, 0.02, 'root', edge(STEEL_D), Y, n=12)
    cyl(b, (xc, yc - 0.45, ZC), (xc, yc - 0.15, ZC), 0.10, 'root', GUN, X, rings=2)

# ------------------------------------------------------------------ hull
def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, 0.42), (0.4, 0, 0.42), 'root')
    H = 'hull'
    # tub between the tracks, superstructure deck, nose
    box(b, (-1.30, 0, 0.49), (1.18, 0, 0.49), 0.56, 0.25, H, lambda t, th, co: mix(GUN_L, STEEL_D, ss(0.3, 0.7, co.z)), Z, k=4)
    def deck(t, th, co):
        if co.z > 1.05 and abs(co.y) < 0.50 and co.x < -0.72:
            return STEEL_D if (co.x * 14) % 1.0 < 0.5 else GUN            # engine grille
        return mix(YEL_D, YEL, ss(0.72, 1.0, co.z)) if abs(co.y) > 0.36 or co.x < -0.9 else mix(NAVY, NAVY_L, 0.3)
    box(b, (-1.34, 0, 0.89), (0.52, 0, 0.89), 0.77, 0.18, H, deck, Z, k=14, n=28)
    def glacis(t, th, co):
        return mix(NAVY, NAVY_L, 0.5 * ss(0.5, 0.95, co.z)) if abs(co.y) < 0.42 else STEEL
    up = V((0.51, 0, 0.76)).normalized()
    box(b, (0.44, 0, 0.98), (1.20, 0, 0.47), 0.58, 0.06, H, glacis, up, k=6, n=24)
    box(b, (1.16, 0, 0.40), (1.27, 0, 0.40), 0.50, 0.15, H, edge(STEEL_D), Z)                              # lower nose plate
    for y in (-0.3, 0.3):
        box(b, (1.25, y, 0.48), (1.33, y, 0.36), 0.035, 0.05, H, STEEL, X, n=8)                            # tow lugs
    # yellow chevron plate with a hatch and the driver's lamp on the glacis
    g = lambda f, y, out=0.0: V((0.44, y, 0.98)).lerp(V((1.20, y, 0.47)), f) + up * (0.06 + out)
    box(b, g(0.10, 0, 0.012), g(0.55, 0, 0.012), 0.30, 0.03, H, edge(YEL, YEL_D), up, k=3)
    cyl(b, g(0.28, 0, 0.03), g(0.28, 0, 0.07), 0.12, H, STEEL_D, X, n=14, mat=PLATE)
    box(b, g(0.62, 0, 0.02), g(0.80, 0, 0.02), 0.09, 0.07, H, edge(NAVY), up)
    lamp(b, g(0.82, 0, 0.05), (1, 0, -0.15), 0.05, H)
    for y in (-0.47, 0.47):
        for f in (0.12, 0.5, 0.9):
            rivet(b, g(f, y, 0.0), up, H)
    b.side = 1
    for s in (1, -1):
        b.side = s
        # armour box over the rear track with a hazard-striped front lip and a skirt plate
        def rbox(t, th, co):
            if -1.02 < co.x < -0.52 and co.y > 1.2 and 0.86 < co.z < 1.16:
                return mix(STEEL_D, STEEL, 0.4)
            if -1.12 < co.x < -0.42:
                return mix(NAVY, NAVY_L, 0.35 * ss(0.9, 1.25, co.z))
            return mix(YEL_D, YEL, ss(0.8, 1.2, co.z))
        box(b, (-1.56, 1.04, 1.09), (-0.22, 1.04, 1.09), 0.30, 0.16, H, rbox, Z, k=16, n=28, e=7)
        box(b, (-0.24, 1.04, 1.17), (0.02, 1.04, 0.98), 0.30, 0.05, H, hazard(6.0), V((0.6, 0, 0.8)), k=10, n=24)
        for x in (-1.40, -1.16, -0.38):
            for z in (1.0, 1.17):
                rivet(b, (x, 1.345, z), Y, H)
        # mudguard over the back of the front track
        box(b, (0.18, 1.04, 0.975), (1.22, 1.04, 0.975), 0.28, 0.05, H, edge(YEL, YEL_D), Z, k=3)
        box(b, (1.20, 1.04, 0.975), (1.50, 1.04, 0.89), 0.28, 0.045, H, hazard(6.0), V((0.27, 0, 0.96)), k=10, n=24)
        box(b, (0.05, 0.62, 0.70), (0.05, 1.27, 0.70), 0.05, 0.24, H, edge(STEEL_D), Z)                  # bulkhead between the tracks
        # exhaust stack on a yellow base
        box(b, (-1.18, 0.50, 1.04), (-1.18, 0.50, 1.32), 0.15, 0.15, H, edge(YEL, YEL_D), X, k=3)
        def stack(t, th, co):
            row = (co.z - 1.40) / 0.085
            hole = 0 <= row < 4 and row % 1.0 < 0.5 and cos(6 * th + (pi if int(row) % 2 else 0)) > 0.35
            return BLACK if hole else mix(GUN_L, RUST, 0.35)
        cyl(b, (-1.18, 0.50, 1.30), (-1.18, 0.50, 1.76), 0.12, H, stack, X, n=24, k=34)
        b.tube([(-1.18, 0.50, 1.74), (-1.18, 0.50, 1.90), (-1.18, 0.50, 1.905)], [0.095, 0.095, 0.065], H, GUN_L, up=X, n=14, mat=DARK, caps=(True, False))
        b.tube([(-1.18, 0.50, 1.905), (-1.18, 0.50, 1.76)], [0.065, 0.06], H, BLACK, up=X, n=14, mat=DARK, caps=(False, True))
        # pipes from the engine deck to the stack base, rear lamp
        b.tube([(-0.86, 0.28, 1.05), (-0.88, 0.34, 1.20), (-1.04, 0.44, 1.20)], [0.045] * 3, H, GUN_L, k=7, n=8, mat=DARK)
        lamp(b, (-1.36, 0.50, 0.90), (-1, 0, 0), 0.04, H, hood=STEEL_D)
        for x in (-1.2, -0.7, -0.1, 0.4):
            rivet(b, (x, 0.70, 1.075), Z, H)
    b.side = 1
    box(b, (-1.36, 0, 0.60), (-1.30, 0, 0.60), 0.45, 0.12, H, edge(STEEL_D), Z)                            # rear plate
    cyl(b, (TX, 0, 1.05), (TX, 0, 1.13), 0.80, H, lambda t, th, co: mix(GUN, GUN_L, t), X, n=24)          # turret ring

# ------------------------------------------------------------------ turret and railguns
TX = 0.0                            # turret axis
TZ = 1.11                           # turret base
TA, TB = 0.86, 0.94                 # turret half width (y) and half length (x) across the flats
BY, BZ = 0.31, 1.36                 # railgun axis: y offset, height
BX0, MUZ = 0.50, 3.80               # breech and muzzle x (the gun is about 1.3 hull lengths)
STATIONS = (1.46, 2.05, 2.64, 3.23)  # clamp frames along the rails

def octa(t, th):
    """Radius factor that turns the kit's elliptic ring into an octagon with flats on the axes."""
    return cos(pi / 8) / cos((th + pi / 8) % (pi / 4) - pi / 8)

def build_guns(b, T):
    for s, sfx in ((1, '.L'), (-1, '.R')):
        b.side = s
        ba = 'barrel' + sfx
        bone(ba, (BX0, BY, BZ), (MUZ, BY, BZ), T, s)
        # mark for the game: the front tip of the rail and its direction
        bone('fx_muzzle' + sfx, (MUZ, BY, BZ), (MUZ + 0.1, BY, BZ), ba, s)
        G = lambda x, dy=0.0, dz=0.0: V((x, BY + dy, BZ + dz))
        box(b, G(BX0), G(1.42), 0.17, 0.18, ba, edge(GUN_L, STEEL), Z, mat=DARK, k=4)                    # breech sleeve
        for dy in (0.118, -0.118):                                                                       # four corner bars
            for dz in (0.118, -0.118):
                box(b, G(1.40, dy, dz), G(MUZ, dy, dz), 0.05, 0.05, ba, edge(GUN, GUN_L, 0.6), Z, mat=DARK, k=8, n=8)
        for x in STATIONS:                                                                               # clamp frames
            box(b, G(x), G(x + 0.13), 0.19, 0.19, ba, edge(STEEL_D, STEEL_L), Z, mat=DARK)
        for dz in (0.14, -0.14):                                                                         # open muzzle shoe
            box(b, G(MUZ - 0.30, 0, dz), G(MUZ + 0.012, 0, dz), 0.19, 0.055, ba, edge(STEEL_D, STEEL_L), Z, mat=DARK)
        cyl(b, G(1.44), G(MUZ - 0.03), 0.06, ba, CYAN, Z, n=10, mat=GLOWM)                               # glowing core
        for x0 in STATIONS:
            for i in range(3 if x0 < 3.0 else 2):
                x = x0 + 0.21 + 0.125 * i
                cyl(b, G(x), G(x + 0.065), 0.108, ba, BRASS, Z, n=12)
        for i in range(7):                                                                               # teeth near the muzzle
            x = 3.42 + 0.05 * i
            box(b, G(x, 0, -0.07), G(x + 0.025, 0, -0.07), 0.06, 0.016, ba, STEEL_D, Z, mat=DARK, n=8)

def build_turret(b):
    b.side = 1
    T = 'turret'
    bone(T, (TX, 0, TZ), (TX, 0, TZ + 0.5), 'hull')
    P3 = lambda x, y, z: V((TX + x, y, TZ + z))
    def body(t, th, co):
        return mix(YEL_D, YEL, ss(0.02, 0.45, co.z - TZ))
    # an octagonal armour block: skirt, upright lower plates, sloped upper plates, flat roof
    prof = ((0.0, 0.88), (0.07, 1.0), (0.34, 1.0), (0.355, 0.99), (0.60, 0.67), (0.62, 0.65))
    b.tube([P3(0, 0, z) for z, _ in prof], [(TA * f, TB * f) for _, f in prof], T, body, up=X, n=48, capk=0.02, mod=octa)
    for f in b.charts[-1][2]:                                # flat armour plates
        f.smooth = False
    nd = V((1 / TB, 1 / TA, 0)).normalized()                 # normal and tangent of the front left corner plate
    td = V((-nd.y, nd.x, 0))
    cd = V((0.7071 * TB * 0.924, 0.7071 * TA * 0.924, 0))
    grey = edge(STEEL_D, STEEL)
    for s in (1, -1):
        b.side = s
        for sg in (1, -1):                                   # blue corner blocks, the front ones carry the sensor lamps
            n_, t_, c_ = V((nd.x * sg, nd.y, 0)), V((td.x * sg, td.y, 0)), V((TX + cd.x * sg, cd.y, TZ + 0.205))
            box(b, c_ - t_ * 0.25 + n_ * 0.03, c_ + t_ * 0.25 + n_ * 0.03, 0.135, 0.06, T, edge(NAVY, NAVY_L), n_, k=3)
            for dt in (-0.2, 0.2):
                for dz in (-0.09, 0.09):
                    rivet(b, c_ + t_ * dt + n_ * 0.09 + Z * dz, n_, T)
            if sg > 0:
                lamp(b, c_ + n_ * 0.17, n_, 0.075, T)
            # blue shoulder plate on the sloped corner above it
            u_ = (n_ * 0.6 + Z * 0.8).normalized()
            box(b, c_ - n_ * 0.13 - t_ * 0.12 + Z * 0.275, c_ - n_ * 0.13 + t_ * 0.12 + Z * 0.275, 0.085, 0.02, T, grey, u_)
        # grey inset panel and bolts on the side plate, grey panel on the side slope
        box(b, P3(-0.25, TA, 0.205), P3(0.25, TA, 0.205), 0.105, 0.022, T, grey, Y, k=3)
        for dx in (-0.31, 0.31):
            for dz in (0.09, 0.32):
                rivet(b, P3(dx, TA + 0.005, dz), Y, T, r=0.028)
        box(b, P3(-0.22, 0.715, 0.49), P3(0.22, 0.715, 0.49), 0.10, 0.02, T, grey, (0, 0.66, 0.75))
        for sg in (1, -1):
            rivet(b, P3(sg * 0.30, 0.20, 0.625), Z, T, r=0.026)
            rivet(b, P3(sg * 0.30, 0.47, 0.625), Z, T, r=0.026)
    b.side = 1
    for sg in (1, -1):                                       # grey panels on the front and rear plates, blue band over the slopes
        box(b, P3(sg * TB, -0.24, 0.205), P3(sg * TB, 0.24, 0.205), 0.105, 0.022, T, grey, (sg, 0, 0), k=3)
        box(b, P3(sg * 0.60, 0, 0.625), P3(sg * 0.935, 0, 0.365), 0.17, 0.026, T, edge(NAVY, NAVY_L), (sg * 0.62, 0, 0.78), k=3)
    box(b, P3(-0.60, 0, 0.625), P3(0.60, 0, 0.625), 0.17, 0.024, T, edge(NAVY, NAVY_L), Z, k=3)            # roof band
    box(b, P3(-0.56, 0, 0.66), P3(-0.40, 0, 0.66), 0.10, 0.022, T, grey, Z)
    box(b, P3(0.36, 0, 0.66), P3(0.50, 0, 0.66), 0.08, 0.022, T, grey, Z)
    # mantlet: a heavy blue-grey block with a collar for each gun
    mant = edge(mix(NAVY, STEEL_D, 0.45), mix(NAVY_L, STEEL, 0.5))
    box(b, (TX + TB - 0.10, 0, BZ), (TX + TB + 0.30, 0, BZ), 0.64, 0.235, T, mant, Z, k=3)
    box(b, (TX + TB - 0.04, 0, BZ + 0.245), (TX + TB + 0.24, 0, BZ + 0.245), 0.20, 0.03, T, edge(STEEL_D), Z)
    for s in (1, -1):
        b.side = s
        cyl(b, (TX + TB + 0.28, BY, BZ), (TX + TB + 0.40, BY, BZ), 0.25, T, GUN_L, Z, n=16)
        rivet(b, (TX + TB + 0.10, 0.52, BZ + 0.24), Z, T, r=0.028); rivet(b, (TX + TB + 0.10, 0.30, BZ + 0.24), Z, T, r=0.028)
    b.side = 1
    # low round hatch with small cyan windows
    hc = P3(-0.06, 0, 0.645)
    cyl(b, hc, hc + Z * 0.085, 0.27, T, lambda t, th, co: mix(YEL_D, YEL, t), X, n=24, mat=PLATE)
    b.blob(hc + Z * 0.085, X * 0.245, 0.245, 0.055, T, mix(STEEL_D, STEEL, 0.6), up=Z, n=16, k=6)
    box(b, hc + V((-0.12, 0, 0.14)), hc + V((0.08, 0, 0.14)), 0.05, 0.012, T, STEEL_D, Z, n=8)
    for i in range(8):
        a = 2 * pi * (i + 0.5) / 8
        d = V((cos(a), sin(a), 0))
        box(b, hc + d * 0.268 + Z * 0.045 - d.cross(Z) * 0.06, hc + d * 0.268 + Z * 0.045 + d.cross(Z) * 0.06, 0.024, 0.012, T,
            CYAN, d, mat=GLOWM, n=8)
    build_guns(b, T)

def build(b):
    build_hull(b)
    build_turret(b)
    for name, xc, yc in TRACKS:
        for s in (1, -1):
            plate = edge(YEL, YEL_D) if name == 'kF' else edge(NAVY)
            build_track(b, name, xc, yc, s, plate)
    if mode_geometry():
        build_struts(b)

# ------------------------------------------------------------------ siege mode: four outrigger legs, tilting mantlet
# One leg per track pod, hinged on the pod's outer armour plate (artwork railgun_crawler-siege_mode.png): two
# parallel rams up and out to a knee, an armoured shin (yellow above, blue below) down to a foot pad with upturned
# ends. Their bones hang on the root (the feet stay planted while the hull rocks) and sort after every old bone.
# The mantlet sleeve is a blue-grey housing around both breeches; it follows the rails' elevation (keyed by
# `siege`), because the painted mantlet block belongs to the turret and cannot tilt.
STRUTS = [(tag, e, s) for tag, e in (('F', 1), ('R', -1)) for s in (1, -1)]
MBONE = 'zmantlet'                  # on the root and last by name, so the old joints keep their places
MHEAD = V((1.20, 0, 1.36))          # inside the painted mantlet block: the hidden speck and the folded sleeve are out of sight

def strut_geo(e, s):
    """Hip, knee, foot (on the ground) and the horizontal direction of a deployed strut; e = 1 front, -1 rear."""
    xc = TRACKS[0][1] if e > 0 else TRACKS[1][1]
    h = V((0.6 * e, 0.8 * s, 0))
    hip = V((xc + 0.10 * e, s * 1.33, 0.67))
    knee = hip + h * 0.46 + Z * 0.24
    foot = knee + h * 0.36 - Z * 0.91
    return hip, knee, foot, h

def bar(b, p0, p1, a, c, bone, up, mat, n=8):
    b.tube([V(p0), V(p1)], [(a, c)] * 2, bone, (0.3, 0.3, 0.3), n=n, up=up, e=6, mat=mat, capk=0.03)

def build_struts(b):
    with extras(b):
        for tag, e, s in STRUTS:
            sfx = '.L' if s > 0 else '.R'
            hip, knee, foot, h = strut_geo(e, s)
            A, B = 'strutA_%s%s' % (tag, sfx), 'strutB_%s%s' % (tag, sfx)
            k0 = hip + h * 0.50 + Z * 0.12           # the bones keep their first places (old joints, old default clips):
            bone(A, hip, k0, 'root')                 # the shin folds about a point 0.13 from the drawn knee
            bone(B, k0, k0 + h * 0.36 - Z * 0.79, A)
            side = h.cross(Z)
            for q in (-0.085, 0.085):                                                                # two rams
                bar(b, hip - h * 0.05 + side * q, knee + side * q, 0.05, 0.05, A, Z, STRUT, n=4)
            bar(b, knee - side * 0.17, knee + side * 0.17, 0.12, 0.12, A, Z, STRUT, n=6)              # knee hinge
            ank = foot + Z * 0.12
            d = (ank - knee).normalized()
            b.tube([knee - d * 0.10, knee.lerp(ank, 0.5), ank], [(0.165, 0.115), (0.145, 0.10), (0.10, 0.075)], B, (0.3, 0.3, 0.3),
                   n=8, up=h, e=6, mat=lambda t, th: STRUTP if t < 0.5 else STRUTB, capk=0.03)      # armoured shin
            b.tube([foot - h * 0.25 + Z * 0.16, foot - h * 0.14 + Z * 0.045, foot + h * 0.14 + Z * 0.045, foot + h * 0.25 + Z * 0.16],
                   [(0.19, 0.04)] * 4, B, (0.3, 0.3, 0.3), n=8, up=Z, e=6, mat=STRUT, capk=0.03)    # foot pad, both ends turned up
        bone(MBONE, MHEAD, MHEAD + X * 0.3, 'root')
        bar(b, (1.12, 0, BZ), (1.68, 0, BZ), 0.575, 0.262, MBONE, Z, MANT)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 10, 26

def drive_fk(fk, phi):
    """Every cleat advances phi pitches along its path, the wheels turn with the tread."""
    for name, xc, yc in TRACKS:
        for sfx in ('.L', '.R'):
            bn = lambda part: '%s_%s%s' % (name, part, sfx)
            turn = Ry(phi * PITCH / RC)
            fk[bn('top')] = (Matrix.Identity(4), (PITCH * phi, 0, 0))
            fk[bn('bot')] = (Matrix.Identity(4), (-PITCH * phi, 0, 0))
            fk[bn('fa')] = fk[bn('ra')] = fk[bn('wf')] = fk[bn('wr')] = (turn,)
            fk[bn('r0')] = (Ry(phi * 2 * pi / NROAD),)
            i = -1
            for j, n in enumerate((N1, N2, N1, N2)):
                i += n
                x0, z0, a0 = path((i + 0.5) * PITCH)
                x1, z1, a1 = path((i + 0.5 + phi) * PITCH - 1e-9)
                fk[bn('x%d' % j)] = (Ry(a1 - a0), (x1 - x0, 0, z1 - z0))

def walk(f):
    """Drive cycle: one cleat pitch per loop; the hull nods on its suspension, turret and barrels trail it."""
    d = radians
    phi = f / NFRAMES
    w = 2 * pi * phi
    fk = {
        'hull': (Ry(d(0.45) * sin(w)) @ Rx(d(0.25) * sin(w + 1.3)), (0, 0, 0.007 * sin(w + 0.9))),
        'turret': (Rz(d(0.6) * sin(w - 1.0)) @ Ry(d(0.25) * sin(w - 0.8)),),
        'barrel.L': (Ry(d(0.45) * sin(w - 1.7)),),
        'barrel.R': (Ry(d(0.45) * sin(w - 2.1)),),
    }
    drive_fk(fk, phi)
    return fk, planted, {}

FIRE = {'.L': 9.0, '.R': 11.0}      # pose frames at which each railgun fires
RECOIL = 0.34

def attack(f):
    """Twin Heavy Railgun: the turret swings a little and settles on the target while the hull squats (0-8), the left
    rail fires at 9 and the right at 11 with a hard barrel recoil, the turret kicks and the hull rocks back on its
    suspension, rebounds once and settles into the rest pose at 26."""
    d = radians
    N = ATTACK_FRAMES

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(N, 0, 's')], f - lag)

    def kick(t0, amp, rise=1.5, fall=7.0):
        return curve([(t0, 0, 's'), (t0 + rise, amp, 'o'), (t0 + rise + fall, 0, 's')], f)
    kl, kr = kick(FIRE['.L'], 1.0), kick(FIRE['.R'], 1.0)
    rock = 0.75 * kl + 0.85 * kr - 0.22 * curve([(18, 0, 's'), (21.5, 1, 's'), (N, 0, 's')], f)
    squat = c([(7, 1, 's'), (13, 0.6, 's')])
    yaw = c([(3, 5.0, 's'), (6.5, -1.2, 's'), (8.5, 0, 's')]) + 1.3 * (kl - kr)
    hp = -2.6 * rock + 0.5 * squat                                      # hull pitch, degrees (negative: nose up)
    tp = -1.6 * (kick(FIRE['.L'], 1.0, 1.2, 6.0) + kick(FIRE['.R'], 1.0, 1.2, 6.0)) - 1.2 * c([(7, 1, 's'), (14, 1, 's')])
    fk = {
        'hull': (Ry(d(hp)) @ Rx(d(0.5) * (kl - kr)), (-0.055 * rock, 0, -0.022 * squat + 0.012 * rock)),
        'turret': (Rz(d(yaw)) @ Ry(d(tp)), (-0.02 * rock, 0, 0)),
    }
    for sfx in ('.L', '.R'):
        t0 = FIRE[sfx]
        slide = kick(t0, 1.0, 1.0, 9.0)
        charge = 0.05 * curve([(t0 - 6, 0, 's'), (t0 - 0.5, 1, 's'), (t0, 0, 'i')], f)                    # creeps forward before the shot
        ax = Ry(d(hp + tp)) @ X
        fk['barrel' + sfx] = (Ry(d(-0.8 * kick(t0, 1.0, 1.0, 5.0))), tuple(ax * (charge - RECOIL * slide)))
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
_shot = {}

def shot(sfx):
    """Muzzle point and firing direction of one railgun at the frame it fires (read from the posed rig)."""
    if sfx not in _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(FIRE[sfx]) + 1)
        pb = bpy.data.objects['railgun_crawlerRig'].pose.bones['barrel' + sfx]
        _shot[sfx] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot[sfx]

SPEED = 2.6    # slug travel per frame: it leaves the picture within two frames and its trail hangs for a moment

def slug(sfx, across, half):
    def seg(fr):
        m, dr_ = shot(sfx)
        p = m + dr_ * (0.05 + SPEED * max(0.0, fr - (FIRE[sfx] + 1)))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half
        return p - a, p + a
    return seg

def flash(sfx, across, half):
    """A short sharp cone of light jumping out of the muzzle."""
    def seg(fr):
        m, dr_ = shot(sfx)
        u = max(0.0, min(1.0, (fr - (FIRE[sfx] + 1)) / 1.0))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (0.2 + 1.3 * sin(pi * min(u * 1.15, 1.0)))
        p = m + dr_ * (0.02 + 0.55 * u)
        return p - a, p + a
    return seg

def fx_trails():
    out = []
    for sfx in ('.L', '.R'):
        t0 = FIRE[sfx] + 1
        for across in ((0, 0, 1), (0, 1, 0)):
            # every window opens before the shot, while the segment still rests at the muzzle, so that the ribbon
            # has its full width and brightness from the muzzle on
            out.append(dict(seg=flash(sfx, across, 0.30), window=(t0 - 1.0, t0 + 1.0), reach=1.0, sparks=0.06 if across[2] else 0,
                            fade=2.0, color=(0.35, 0.95, 1.0), spark_size=1.3))
            out.append(dict(seg=slug(sfx, across, 0.028), window=(t0 - 6, t0 + 6), reach=1.0, sparks=0, fade=2.6, color=(0.55, 1.0, 1.0)))
            out.append(dict(seg=slug(sfx, across, 0.075), window=(t0 - 6, t0 + 6), reach=1.0, sparks=0.5 if across[2] else 0, fade=5.0))
    return out

def cyan_bloom(path):
    """The kit's bloom, limited to cyan pixels (the colour of the coils, lenses and slugs): the stock one also
    blooms sunlit yellow and pale steel plates."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 0:1] * 1.15) & (a[:, :, 1:2] > a[:, :, 0:1] * 1.10))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = cyan_bloom

_scroll = unitkit.scroll_ground

def scroll_ground(clip):
    """The kit doubles small checker cells, which for a travel of one cleat pitch would make the ground jump at
    every loop. Here one pair of cells is exactly one pitch along the direction of travel, and the cells are
    stretched sideways into bars so that they can still be seen."""
    _scroll(clip)
    nt = bpy.data.objects['Ground'].data.materials[0].node_tree
    mp = nt.nodes.get('Bars')
    if mp is None:
        mp = nt.nodes.new('ShaderNodeMapping'); mp.name = 'Bars'
        tc = next(n for n in nt.nodes if n.type == 'TEX_COORD')
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        nt.links.new(mp.outputs['Vector'], nt.nodes['Checker'].inputs['Vector'])
    mp.inputs['Scale'].default_value = (1, 1, 1)
    if clip['travel']:
        nt.nodes['Checker'].inputs['Scale'].default_value = 2.0 / clip['travel']
        mp.inputs['Scale'].default_value = (1, clip['travel'] / 2 / 0.75, 1)

unitkit.scroll_ground = scroll_ground

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Loop from and to the rest pose: the engine makes the hull breathe, the turret scans a little to one side
    and back, the two rails sway out of step."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {
        'hull': (Ry(d(0.3) * sin(w)), (0, 0, 0.008 * sin(w))),
        'turret': (Rz(d(3.0) * sin(w)) @ Ry(d(0.3) * osc(w, 0.8)),),
        'barrel.L': (Ry(d(-0.9) * osc(w, 0.6)),),
        'barrel.R': (Ry(d(-0.9) * osc(w, 1.5)),),
    }
    drive_fk(fk, 0.0)
    return fk, planted, {}

# ------------------------------------------------------------------ siege mode clips
# Siege mode (artwork railgun_crawler-siege_mode.png): four outrigger struts swing out from the track pods and
# brace on the ground, the hull settles on them and both rails elevate. The tank does not move in this mode.
ELEV, SQUAT = 22.0, 0.035           # rail elevation in degrees, how far the hull settles
TRUNNION = 1.28 - BX0               # the rails pitch about the mantlet collar, this far ahead of their bone
ENTER_FRAMES, LEAVE_FRAMES, SIDLE_FRAMES, SATTACK_FRAMES = 36, 30, 48, 28

def strut_pose(fk, scales, u):
    """Keys the four struts: u = 0 hidden, up to 0.12 they grow out of the pod folded up, then swing out and
    down; u = 1 braced on the ground."""
    k = max(HIDE[0], min(1.0, u / 0.12))
    g = 1.0 - max(0.0, (u - 0.10) / 0.90)            # 1 folded .. 0 deployed
    if u <= 0:
        g = 0.0                                      # hidden: no rotation, as in the default clips
    for tag, e, s in STRUTS:
        sfx = '.L' if s > 0 else '.R'
        hip, knee, foot, h = strut_geo(e, s)
        ax = h.cross(Z).normalized()                 # a positive turn about it lifts the arm
        fk['strutA_%s%s' % (tag, sfx)] = (Matrix.Rotation(radians(72) * g, 4, ax), (0, 0, 0))
        fk['strutB_%s%s' % (tag, sfx)] = (Matrix.Rotation(radians(-105) * g, 4, ax), (0, 0, 0))
        scales['strutA_%s%s' % (tag, sfx)] = (k, k, k)
        scales['strutB_%s%s' % (tag, sfx)] = (1, 1, 1) if u > 0 else HIDE     # hidden like its parent, as hidden() keys it

def under(parent, head, entry):
    """World transform a bone with this rest head gets from its fk entry under its parent's transform (as Rig.solve)."""
    r, t = (tuple(entry) + ((0, 0, 0),))[:2]
    h = parent @ V(head)
    return Matrix.Translation(V(t) + h) @ r @ Matrix.Translation(-h) @ parent

def mantlet_pose(fk, scales, u, elev):
    """Keys the mantlet sleeve: it rides on hull and turret and pitches with the rails (elev degrees) about their
    trunnion, without their recoil slide. It slides out of the painted mantlet block over the first part of u."""
    m = under(Matrix.Identity(4), (0, 0, 0.42), fk['hull'])
    m = under(m, (TX, 0, TZ), fk['turret'])
    m = under(m, (BX0, 0, BZ), rail(elev))
    fk[MBONE] = (m.to_3x3().to_4x4(), tuple(m @ MHEAD - MHEAD))
    g = min(1.0, u / 0.35)
    scales[MBONE] = (0.8 + 0.2 * g, max(g, 0.02), 0.8 + 0.2 * g) if u > 0 else HIDE

def rail(elev, slide=0.0, dip=0.0):
    """fk entry of a railgun pitched up by elev degrees about the mantlet collar and slid along its own axis."""
    r = Ry(radians(-elev + dip))
    p = V((TRUNNION, 0, 0))
    return (r, tuple(p - r @ p + (r @ X) * slide))

def siege(u, gun=None, squat=None, pitch=0.0, yaw=0.0, dx=0.0, dz=0.0, slide=(0.0, 0.0), sway=(0.0, 0.0)):
    """The pose between the rest pose (u = 0) and the siege pose (u = 1): u deploys the struts, gun (default u)
    elevates the rails, squat (default u) settles the hull. On top: hull pitch (degrees, positive nose down) and
    offsets, turret yaw (degrees), a slide and a sway (degrees) per rail."""
    gun = u if gun is None else gun
    squat = u if squat is None else squat
    fk, scales = {}, {}
    fk['hull'] = (Ry(radians(pitch)), (dx, 0, dz - SQUAT * squat))
    fk['turret'] = (Rz(radians(yaw)),)
    fk['barrel.L'] = rail(ELEV * gun, slide[0], sway[0])
    fk['barrel.R'] = rail(ELEV * gun, slide[1], sway[1])
    drive_fk(fk, 0.0)
    strut_pose(fk, scales, u)
    mantlet_pose(fk, scales, u, ELEV * gun - (sway[0] + sway[1]) / 2)
    return fk, planted, scales

def siege_enter(f):
    """From the rest pose: the hull lifts a little as the struts unfold from the pods, they swing out and slam
    down (20), the hull drops onto them and rocks, then the rails dip, elevate and lock with a small overshoot."""
    u = curve([(2, 0, 's'), (9, 0.3, 's'), (20, 1, 'i')], f)
    squat = curve([(0, 0, 's'), (6, -0.6, 's'), (19, -0.6, 's'), (22, 1.7, 'i'), (26, 0.8, 's'), (30, 1, 's')], f)
    pitch = curve([(19, 0, 's'), (22, 0.9, 'o'), (26, -0.4, 's'), (31, 0, 's')], f)
    gun = curve([(13, 0, 's'), (17, -0.09, 's'), (29, 1.07, 's'), (33, 1, 's')], f)
    return siege(u, gun, squat, pitch=pitch)

def siege_idle(f):
    """Loop in the siege pose: the turret scans slowly, the rails breathe up and down, the hull barely moves."""
    w = 2 * pi * f / SIDLE_FRAMES
    return siege(1.0, pitch=0.2 * sin(w), dz=0.004 * sin(w), yaw=2.5 * sin(w), sway=(0.8 * osc(w, 0.5), 0.8 * osc(w, 1.3)))

SFIRE = 8.0                          # pose frame at which the siege cannon fires (both rails at once)

def siege_attack(f):
    """Crucio Shock Cannon from the locked stance: the rails creep forward while charging and the hull presses
    down (0-7), both fire at 8 and slam back along their axis, the hull is driven down and back between the planted
    struts, rebounds once and is back in the siege pose at 28."""
    N = SATTACK_FRAMES
    c = lambda keys: curve([(0, 0, 's')] + keys + [(N, 0, 's')], f)
    kick = curve([(SFIRE, 0, 's'), (SFIRE + 1.2, 1, 'o'), (SFIRE + 9, 0, 's')], f)
    rock = kick - 0.25 * curve([(SFIRE + 9, 0, 's'), (SFIRE + 13, 1, 's'), (N, 0, 's')], f)
    charge = c([(SFIRE - 1, 1, 's'), (SFIRE, 0, 'i')])
    slide = 0.06 * charge - 0.55 * curve([(SFIRE, 0, 's'), (SFIRE + 1, 1, 'o'), (SFIRE + 12, 0, 's')], f)
    dip = -1.8 * curve([(SFIRE, 0, 's'), (SFIRE + 1.2, 1, 'o'), (SFIRE + 7, 0, 's')], f) + 0.6 * charge
    return siege(1.0, pitch=-3.0 * rock + 0.5 * charge, dx=-0.08 * rock, dz=-0.045 * rock - 0.012 * charge,
                 slide=(slide, slide), sway=(dip, dip))

def siege_leave(f):
    """From the siege pose: the rails lower and bounce on their stops, the struts lift off, fold up and vanish into
    the pods while the hull springs up on its suspension and settles exactly into the rest pose."""
    gun = curve([(0, 1, 's'), (3, 1.05, 's'), (14, -0.06, 's'), (18, 0.02, 's'), (22, 0, 's')], f)
    u = curve([(6, 1, 's'), (9, 0.94, 's'), (22, 0, 's')], f)
    squat = curve([(6, 1, 's'), (11, -0.9, 's'), (16, 0.5, 's'), (22, -0.2, 's'), (LEAVE_FRAMES, 0, 's')], f)
    pitch = curve([(6, 0, 's'), (11, -0.7, 's'), (17, 0.4, 's'), (24, 0, 's')], f)
    return siege(u, gun, squat, pitch=pitch)

# the siege shot: both rails at once, a wider flash and thicker slugs than in tank mode
_mshot = {}

def mshot(sfx):
    if sfx not in _mshot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(SFIRE) + 1)
        pb = bpy.data.objects['railgun_crawlerRig'].pose.bones['barrel' + sfx]
        _mshot[sfx] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _mshot[sfx]

def mseg(sfx, across, half, speed, grow=0.0, lead=0.05):
    def seg(fr):
        m, dr_ = mshot(sfx)
        t = max(0.0, fr - (SFIRE + 1))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (1.0 if not grow else 0.2 + grow * sin(pi * min(t * 1.15, 1.0)))
        p = m + dr_ * (lead + speed * (min(t, 1.0) if grow else t))
        return p - a, p + a
    return seg

def siege_trails():
    out = []
    t0 = SFIRE + 1
    for sfx in ('.L', '.R'):
        for across in ((0, 0, 1), (0, 1, 0)):
            out.append(dict(seg=mseg(sfx, across, 0.40, 0.7, grow=1.4, lead=0.02), window=(t0 - 1.0, t0 + 1.2), reach=1.0,
                            sparks=0.08 if across[2] else 0, fade=2.5, color=(0.35, 0.95, 1.0), spark_size=1.5))
            out.append(dict(seg=mseg(sfx, across, 0.04, SPEED), window=(t0 - 6, t0 + 6), reach=1.0, sparks=0, fade=3.0, color=(0.55, 1.0, 1.0)))
            out.append(dict(seg=mseg(sfx, across, 0.10, SPEED), window=(t0 - 6, t0 + 6), reach=1.0, sparks=0.5 if across[2] else 0, fade=6.0))
    return out

UNIT = dict(
    slug='railgun_crawler',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/railgun_crawler_idle.png',
    describe='a heavy armoured assault tank on four separate track units (two front, two rear) with a big angular turret of flat faceted armour plates, as wide as the hull, carrying two long parallel railgun barrels and two exhaust stacks at the rear',
    paint_style='worn riveted steel armour plates in yellow, navy blue and grey with black-and-yellow hazard stripes, scratches and rust, dark steel tracks and road wheels, dark gunmetal railgun rails with glowing cyan coils, lenses and vents.',
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=PITCH),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'SiegeModeEnter': dict(frames=ENTER_FRAMES, pose=siege_enter),
           'SiegeModeIdle': dict(frames=SIDLE_FRAMES, pose=siege_idle, loop=True),
           'SiegeModeAttack': dict(frames=SATTACK_FRAMES, pose=siege_attack),
           'SiegeModeLeave': dict(frames=LEAVE_FRAMES, pose=siege_leave)},
    frame=((1.1, 0, 0.6), 4.4),   # the body with the whole length of the rails
    fx=[dict(clip='Attack', color=(0.20, 0.85, 1.0), trails=fx_trails()),
        dict(clip='SiegeModeAttack', color=(0.20, 0.85, 1.0), trails=siege_trails())],
)
run(UNIT, __file__)
