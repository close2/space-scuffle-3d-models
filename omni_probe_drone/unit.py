"""Omni-Probe Drone (Automaton Directorate): a hovering spherical electronic-warfare and detector drone. A ball of
riveted yellow, blue and grey armour panels with a big cyan sensor lens in front and one on each side, small lenses
around them, a fixed sensor dish with a feed mast on top, three antenna fins (the fourth mount, front right, carries
a small utility box instead, as in the game's picture), four thruster pods hanging underneath and four small dish
antennas between them. No weapon: the Attack clip shows its targeting beam.
Run: ../kit/unit.sh omni_probe_drone nopaint stills clip=Walk clip=Attack fast"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import *

SLUG = 'omni_probe_drone'
BLUE = L(0.33, 0.47, 0.70); BLUE_L = L(0.42, 0.56, 0.78); BLUE_D = L(0.24, 0.34, 0.54)
GREY = L(0.47, 0.48, 0.50); GREY_L = L(0.68, 0.69, 0.70); GREY_D = L(0.29, 0.30, 0.32)
STEEL = L(0.56, 0.58, 0.61); SEAM = L(0.07, 0.06, 0.06)
YELLOW = L(0.86, 0.63, 0.13); YELLOW_D = L(0.68, 0.44, 0.09); YELLOW_L = L(0.95, 0.77, 0.26)
BLACK = L(0.10, 0.09, 0.08); CYAN = L(0.16, 0.78, 0.95); PALE = L(0.80, 1.0, 1.0); RUST = L(0.50, 0.30, 0.16)
ARMOR, METAL, GLOWM, COREM, FLAMEM, ARMOR_NP, METAL_NP = range(7)
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.35),
    dict(name='Metal', rough=0.45, coat=0.05, metallic=0.5),
    # toned down for the painted atlas: at full strength the lenses read as flat neon beside the paint
    dict(name='Glow', color=L(0.10, 0.52, 0.70), emit=0.55, rough=0.3),
    dict(name='Core', color=L(0.60, 0.90, 0.96), emit=0.9, rough=0.3),
    dict(name='Flame', color=L(0.30, 0.68, 1.0), emit=2.0, rough=0.3),
    # the left front fin and the right front utility box have no mirror twin: the mirrored side paint-over must
    # not land on them
    dict(name='ArmorOdd', rough=0.5, coat=0.15, metallic=0.35, paint=False),
    dict(name='MetalOdd', rough=0.45, coat=0.05, metallic=0.5, paint=False),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

R = 0.80                          # hull radius
HZ = 1.55                         # height of the hull's centre above the ground
C = V((0, 0, HZ))

def dirv(az, lat):
    """Unit vector at azimuth az (degrees from +X toward +Y) and latitude lat (degrees above the equator)."""
    return V((cos(d(lat)) * cos(d(az)), cos(d(lat)) * sin(d(az)), sin(d(lat))))

def tang(az):
    """Horizontal unit vector along increasing azimuth."""
    return V((-sin(d(az)), cos(d(az)), 0))

def about(axis, ang):
    return Matrix.Rotation(ang, 4, axis)

# ------------------------------------------------------------------ primitives (as in ../welder_drone/unit.py)
def sharpen(b, deg):
    """Marks the edges of the last tube that bend more than `deg` as sharp, so plates shade flat."""
    fs = b.charts[-1][2]
    for f in fs:
        f.normal_update()
    lim = radians(deg)
    for f in fs:
        for ed in f.edges:
            if len(ed.link_faces) == 2 and ed.calc_face_angle(0.0) > lim:
                ed.smooth = False

def P(b, pts, radii, bn, col, bev=0.14, hard=24, e=6, n=16, capk=0.2, **kw):
    """A hard-surface prism along pts with chamfered ends. radii as for tube: (a across, b along up)."""
    pts = [V(p) for p in pts]
    radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    if bev:
        v0, v1 = bev * min(radii[0]), bev * min(radii[-1])
        d0, d1 = (pts[1] - pts[0]).normalized(), (pts[-1] - pts[-2]).normalized()
        pts = [pts[0], pts[0] + d0 * v0] + pts[1:-1] + [pts[-1] - d1 * v1, pts[-1]]
        radii = [radii[0] - V((v0, v0)), radii[0]] + radii[1:-1] + [radii[-1], radii[-1] - V((v1, v1))]
    b.tube(pts, radii, bn, col, n=n, e=e, capk=capk, **kw)
    sharpen(b, hard)

def bx(b, c, half, a, bb, bn, col, up=Z, **kw):
    c, half = V(c), V(half)
    P(b, [c - half, c + half], [(a, bb), (a, bb)], bn, col, up=up, **kw)

def cy(b, c, half, r, bn, col, up=None, mat=METAL, n=16, **kw):
    """A round disc or cylinder centred on c, reaching `half` each way; the chamfer adapts to thin discs."""
    c, half = V(c), V(half)
    if up is None:
        up = half.orthogonal()
    P(b, [c - half, c + half], [r, r], bn, col, up=up, e=2, hard=50, bev=min(0.18, 0.7 * half.length / r), mat=mat, n=n, **kw)

def rivet(b, p, nrm, bn, r=0.02, col=GREY_L, mat=METAL):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=mat)

def lens(b, c, nrm, r, bn, mat=GLOWM, col=CYAN, n=14):
    nrm = V(nrm).normalized()
    b.blob(V(c), nrm.orthogonal().normalized() * r, r, r * 0.4, bn, col, up=nrm, n=n, k=12 if r > 0.06 else 8, mat=mat)

# ------------------------------------------------------------------ hull: one sphere, panels by colour and grooves
E_LAT = (-66, -33, 15, 60, 72)                  # band edges, degrees of latitude (the mesh has a ring on each)
MID_EDGES = (37.5, 60, 120, 150)                # panel edges of the equator band, mirrored
LENSES = []                                      # (az, lat, angular radius of the housing) of every porthole

def wrap(az):
    return (az + 180.0) % 360.0 - 180.0

def panel(lat, az):
    """(band 0..5 from the bottom, sector id, on a seam) of a hull point; lat and az in degrees."""
    az = wrap(az)
    band = sum(1 for e in E_LAT if lat > e - 0.01)
    seam = any(abs(lat - e) < 0.01 for e in E_LAT)
    if band == 0:
        k = az / 90.0
        seam = seam or abs(k - round(k)) < 1e-3
        return band, int(floor(k)), seam
    if band in (1, 3):
        k = (az - 22.5) / 45.0
        seam = seam or abs(k - round(k)) < 1e-3
        return band, int(round(az / 45.0)) % 8, seam
    if band == 2:
        a = abs(az)
        seam = seam or any(abs(a - e) < 0.01 for e in MID_EDGES)
        return band, sum(1 for e in MID_EDGES if a > e), seam
    if band == 4:
        k = (az - 15.0) / 30.0
        seam = seam or abs(k - round(k)) < 1e-3
        return band, int(round(az / 30.0)) % 12, seam
    return band, 0, seam

def hull_colour(lat, az):
    band, sec, seam = panel(lat, az)
    if seam:
        return SEAM
    if band == 0:
        base = GREY_D
    elif band == 1:
        base = BLUE if sec == 0 else GREY if sec == 4 else mix(YELLOW, YELLOW_D, 0.55)
    elif band == 2:
        base = (BLUE, YELLOW, GREY, YELLOW, BLUE_D)[sec]
    elif band == 3:
        base = mix(YELLOW, YELLOW_L, 0.25)
    elif band == 4:
        base = STEEL
    else:
        base = GREY_D
    # top lit, underside in shade; worn patches; chipped lighter edges beside the seams
    base = mix(base, mix(base, BLACK, 0.5), ss(10, -80, lat) * 0.55)
    wear = sin(d(az) * 5.3 + d(lat) * 7.1) * sin(d(az) * 2.9 - d(lat) * 4.3 + 1.7)
    base = mix(base, mix(base, RUST, 0.5), 0.5 * ss(0.45, 0.9, wear))
    near = any(panel(lat + dl, az + da)[2] for dl, da in ((3, 0), (-3, 0), (0, 2.5), (0, -2.5)))
    if near and band in (1, 2, 3):
        base = mix(base, mix(base, GREY_L, 0.5), 0.45)
    return base

def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    NR = 57                                      # rings every 3 degrees of latitude, 144 columns every 2.5 of azimuth
    lats = [-84 + 3 * i for i in range(NR)]
    pts = [C + Z * R * sin(d(la)) for la in lats]
    rad = [R * cos(d(la)) for la in lats]

    def where(t, th):
        return lats[int(round(t * (NR - 1)))], 90.0 - degrees(th)
    b.tube(pts, rad, 'body', lambda t, th, co: hull_colour(*where(t, th)), n=144, up=X, capk=0.3,
           mod=lambda t, th: 0.972 if panel(*where(t, th))[2] else 1.0)
    # bottom plate with a small downward sensor
    cy(b, C - Z * (R - 0.02), Z * 0.035, 0.27, 'body', GREY, up=X, n=20)
    cy(b, C - Z * (R + 0.03), Z * 0.02, 0.13, 'body', GREY_D, up=X, n=16)
    lens(b, C - Z * (R + 0.05), -Z, 0.085, 'body')

def rivets(b):
    """Four rivets in the corners of every panel of the three main bands, where no porthole or plate sits."""
    spans = {1: [(c - 22.5, c + 22.5) for c in range(-180, 180, 45)], 3: [(c - 22.5, c + 22.5) for c in range(-180, 180, 45)],
             2: [(-37.5, 37.5), (37.5, 60), (60, 120), (120, 150), (150, 210), (-60, -37.5), (-120, -60), (-150, -120)]}
    lat_span = {1: (-66, -33), 2: (-33, 15), 3: (15, 60)}
    for band, sp in spans.items():
        l0, l1 = lat_span[band]
        for a0, a1 in sp:
            for la in (l0 + 5.5, l1 - 5.5):
                ia = 5.0 / cos(d(la))
                for az in (a0 + ia, a1 - ia):
                    p = dirv(az, la)
                    if any(p.angle(dirv(za, zl)) < zr + d(2.5) for za, zl, zr in LENSES):
                        continue
                    rivet(b, C + p * (R + 0.004), p, 'body', r=0.019)

def porthole(b, az, lat, r, bn='body'):
    """A sensor lens of glow radius r in a bolted steel housing let into the hull."""
    n = dirv(az, lat)
    ro = 1.75 * r
    sag = R - sqrt(R * R - ro * ro)
    LENSES.append((az, lat, asin(ro / R)))
    h = (sag + 0.03) / 2
    cy(b, C + n * (R + 0.018 - h), n * h, ro, 'body', STEEL, n=24)
    for i in range(8):
        w = i * pi / 4 + pi / 8
        u = n.orthogonal().normalized()
        o = (u * cos(w) + n.cross(u) * sin(w)) * ro * 0.86
        rivet(b, C + n * (R + 0.02) + o, n, 'body', r=max(0.012, 0.11 * r), col=GREY_D)
    cy(b, C + n * (R + 0.03), n * 0.03, 1.42 * r, bn, GREY_D, n=24)
    cy(b, C + n * (R + 0.055), n * 0.02, 1.17 * r, bn, GREY_L, n=24)
    lens(b, C + n * (R + 0.062), n, r, bn, n=20)
    lens(b, C + n * (R + 0.062 + 0.22 * r), n, 0.55 * r, bn, mat=COREM, col=PALE, n=16)

EYE_AZ, EYE_LAT = 0.0, -9.0
EYE_N = dirv(EYE_AZ, EYE_LAT)
MUZ = C + EYE_N * (R + 0.14)       # where the targeting beam leaves the main lens

def build_lenses(b):
    b.side = 1
    bone('eye', C + EYE_N * (R - 0.05), C + EYE_N * (R + 0.15), 'body')
    porthole(b, EYE_AZ, EYE_LAT, 0.155, 'eye')
    for s in (1, -1):
        porthole(b, 90 * s, -9, 0.14)
        porthole(b, 29 * s, 6.5, 0.05)                    # the two small lenses in the corners of the blue front panel
        # grey square plate with a small lens between the front and side panels
        n = dirv(48.75 * s, -15)
        t = tang(48.75 * s)
        bx(b, C + n * (R + 0.006), t * 0.115, 0.125, 0.018, 'body', GREY, up=n)
        for du in (-0.085, 0.085):
            for dv in (-0.095, 0.095):
                rivet(b, C + n * (R + 0.026) + t * du + n.cross(t) * dv, n, 'body', r=0.016, col=GREY_D)
        cy(b, C + n * (R + 0.03), n * 0.02, 0.085, 'body', GREY_D, n=16)
        cy(b, C + n * (R + 0.048), n * 0.012, 0.066, 'body', GREY_L, n=16)
        lens(b, C + n * (R + 0.056), n, 0.052, 'body')
        lens(b, C + n * (R + 0.066), n, 0.028, 'body', mat=COREM, col=PALE, n=10)
        LENSES.append((48.75 * s, -15, d(12)))
    porthole(b, 180, -9, 0.075)                           # rear lens

def hazard(b, az, lat=37.0, half=16.0, mat=ARMOR):
    """A raised hazard plate bent onto the upper band: worn yellow with three black diagonal bars."""
    m = 20
    pts = [C + dirv(az - half + 2 * half * i / m, lat) * (R + 0.008) for i in range(m + 1)]
    b.tube(pts, [(0.235, 0.012)] * (m + 1), 'body', mix(YELLOW, YELLOW_L, 0.4), up=dirv(az, lat), n=12, e=8, capk=0.2, mat=mat, bend=-0.16)
    sharpen(b, 30)
    for i in range(3):
        a0 = az - half + 1.8 + i * 8.6
        bar = [C + dirv(a0 + 11.0 * u, lat - 14.5 + 29.0 * u) * (R + 0.019) for u in (0, 0.25, 0.5, 0.75, 1)]
        b.tube(bar, [(0.032, 0.006)] * 5, 'body', mix(BLACK, GREY_D, 0.3), up=dirv(az, lat), n=8, e=6, capk=0.2, mat=mat)

# ------------------------------------------------------------------ dish
def build_dish(b):
    b.side = 1
    z0 = HZ + 0.735
    bone('dish', (0, 0, z0 + 0.08), (0, 0, z0 + 0.38), 'body')
    cy(b, (0, 0, z0 + 0.03), Z * 0.04, 0.275, 'body', STEEL, up=X, n=28)
    for i in range(8):
        w = i * pi / 4
        bx(b, (0.275 * cos(w), 0.275 * sin(w), z0 + 0.02), Z * 0.045, 0.04, 0.02, 'body', GREY_D, up=(cos(w), sin(w), 0), mat=METAL, n=8)
    cy(b, (0, 0, z0 + 0.075), Z * 0.015, 0.21, 'body', GREY_D, up=X, n=24)
    cy(b, (0, 0, z0 + 0.10), Z * 0.02, 0.13, 'dish', GREY, up=X, n=20)
    # the bowl: a solid shallow cone, hollowed by a sunken cap
    zb = z0 + 0.115

    def bowl(t, th, co):
        return GREY_L if co.z > zb + 0.07 else mix(GREY, STEEL, ss(zb, zb + 0.07, co.z))
    b.tube([(0, 0, zb), (0, 0, zb + 0.025), (0, 0, zb + 0.06), (0, 0, zb + 0.082), (0, 0, zb + 0.096)], [0.09, 0.25, 0.355, 0.378, 0.36],
           'dish', bowl, up=X, n=32, capk=-0.12)
    sharpen(b, 35)
    b.tube([(0, 0, zb + 0.092), (0, 0, zb + 0.055)], [0.345, 0.03], 'dish', lambda t, th, co: mix(GREY_L, STEEL, t), up=X, n=32, caps=(False, True),
           capk=0.1)
    # feed mast, its collar and head, four struts from the rim, rim clamps, a cable
    cy(b, (0, 0, zb + 0.16), Z * 0.11, 0.032, 'dish', GREY, up=X, n=10)
    cy(b, (0, 0, zb + 0.105), Z * 0.03, 0.065, 'dish', GREY_D, up=X, n=12)
    cy(b, (0, 0, zb + 0.30), Z * 0.035, 0.05, 'dish', GREY_L, up=X, n=12)
    cy(b, (0, 0, zb + 0.235), Z * 0.012, 0.058, 'dish', GREY_D, up=X, n=12)
    for i in range(4):
        w = i * pi / 2 + pi / 4
        o = V((cos(w), sin(w), 0))
        b.tube([o * 0.335 + Z * (zb + 0.092), o * 0.045 + Z * (zb + 0.235)], [0.015, 0.015], 'dish', GREY, n=6, mat=METAL)
        bx(b, o * 0.368 + Z * (zb + 0.088), o.cross(Z) * 0.05, 0.03, 0.028, 'dish', GREY, up=Z, mat=METAL, n=8)
        rivet(b, o * 0.368 + Z * (zb + 0.118), Z, 'dish', r=0.014)
        o = V((cos(w + pi / 4), sin(w + pi / 4), 0))
        P(b, [o * 0.16 + Z * (z0 + 0.08), o * 0.23 + Z * (zb + 0.035)], [(0.035, 0.02)] * 2, 'dish', GREY, up=o, mat=METAL, n=8)
    b.tube([(0.02, 0.05, zb + 0.27), (-0.09, 0.14, zb + 0.29), (-0.24, 0.22, zb + 0.17), (-0.29, 0.21, zb + 0.085)], [0.013] * 4, 'dish',
           L(0.60, 0.38, 0.18), k=10, n=6, mat=METAL)

# ------------------------------------------------------------------ antenna fins and the utility box
FIN_LAT, FIN_EL = 37.0, 46.0
FINS = [(0, 45.0), (1, 135.0), (2, -135.0)]      # (index, azimuth); the mount at -45 carries the utility box
BOX_AZ = -45.0

def build_fin(b, i, az):
    fb = 'fin%d' % i
    am, mm = (ARMOR_NP, METAL_NP) if i == 0 else (ARMOR, METAL)
    n, t, fd = dirv(az, FIN_LAT), tang(az), dirv(az, FIN_EL)
    w = fd.cross(t).normalized()                 # the blade's wide axis, in the meridian plane
    bp = C + n * R
    bone(fb, bp + fd * 0.07, bp + fd * 0.68, 'body')
    bx(b, bp + n * 0.004, t * 0.13, 0.10, 0.022, 'body', GREY, up=n, mat=mm)
    for du in (-0.10, 0.10):
        for dv in (-0.07, 0.07):
            rivet(b, bp + n * 0.028 + t * du + n.cross(t) * dv, n, 'body', r=0.015, mat=mm)
    for sg in (1, -1):
        bx(b, bp + t * 0.075 * sg + fd * 0.045, fd * 0.05, 0.022, 0.06, 'body', GREY_D, up=w, mat=mm, n=8)
    cy(b, bp + fd * 0.07, t * 0.10, 0.058, fb, GREY_D, mat=mm, n=14)
    cy(b, bp + fd * 0.07, t * 0.112, 0.028, fb, GREY_L, mat=mm, n=10)
    P(b, [bp + fd * 0.06, bp + fd * 0.17, bp + fd * 0.58, bp + fd * 0.68], [(0.036, 0.06), (0.044, 0.088), (0.044, 0.088), (0.03, 0.052)], fb,
      lambda tt, th, co: mix(GREY, GREY_L, 0.5 * abs(sin(th)) ** 6), up=w, mat=mm, e=6, n=16)
    for sg in (1, -1):
        bx(b, bp + fd * 0.42 + t * 0.044 * sg, fd * 0.13, 0.058, 0.008, fb, BLUE, up=t * sg, mat=am, n=8)
        bx(b, bp + fd * 0.215 + t * 0.044 * sg, fd * 0.03, 0.058, 0.007, fb, GREY_D, up=t * sg, mat=mm, n=8)
        for u in (0.215, 0.60):
            rivet(b, bp + fd * u + t * 0.048 * sg + w * 0.035, t * sg, fb, r=0.013, mat=mm)
    bx(b, bp + fd * 0.40 + w * 0.09, fd * 0.16, 0.02, 0.008, fb, BLUE_L, up=w, mat=am, n=8)

def build_box(b):
    """The small utility box on the fourth mount (front right): a plate, a hinge and a stubby box with a lens."""
    az = BOX_AZ
    n, t = dirv(az, FIN_LAT), tang(az)
    up = n.cross(t).normalized() * -1            # up the hull, along the meridian
    if up.z < 0:
        up = -up
    gp = C + n * R
    bone('box', gp, gp + n * 0.22, 'body')
    bx(b, gp + n * 0.004, t * 0.13, 0.115, 0.022, 'body', GREY_L, up=n, mat=METAL_NP)
    for du in (-0.10, 0.10):
        for dv in (-0.085, 0.085):
            rivet(b, gp + n * 0.028 + t * du + up * dv, n, 'body', r=0.016, col=GREY_D, mat=METAL_NP)
    cy(b, gp + n * 0.05 - up * 0.07, t * 0.085, 0.036, 'box', GREY_D, mat=METAL_NP, n=12)
    P(b, [gp + n * 0.075 - up * 0.085, gp + n * 0.075 + up * 0.095], [(0.06, 0.05), (0.06, 0.05)], 'box', GREY, up=n, mat=METAL_NP, n=12)
    bx(b, gp + n * 0.128 + up * 0.035, up * 0.045, 0.05, 0.007, 'box', BLUE, up=n, mat=ARMOR_NP, n=8)
    cy(b, gp + n * 0.075 - up * 0.02 - t * 0.062, t * 0.012, 0.03, 'box', GREY_L, mat=METAL_NP, n=10)
    lens(b, gp + n * 0.075 - up * 0.02 - t * 0.076, -t, 0.02, 'box', n=8)

# ------------------------------------------------------------------ thruster pods
POD_AZ = (45.0, 135.0, -135.0, -45.0)
POD_LAT = -47.0
POD_A = {}                                       # pod index -> its axis (toward the nozzle)

def pod_frame(az):
    n, t = dirv(az, POD_LAT), tang(az)
    h = dirv(az, 0)
    a = (h * 0.62 - Z).normalized()
    return n, t, a, C + n * (R + 0.13)

def build_pod(b, i, az):
    pb, fb = 'pod%d' % i, 'flame%d' % i
    n, t, a, k = pod_frame(az)
    o = t.cross(a).normalized()
    if o.dot(n) < 0:
        o = -o                                   # the pod's outward side
    POD_A[i] = a
    bone(pb, k, k + a * 0.3, 'body')
    bone(fb, k + a * 0.36, k + a * 0.56, pb)
    hm = C + n * R
    bx(b, hm + n * 0.004, t * 0.14, 0.12, 0.024, 'body', STEEL, up=n, mat=METAL)
    for du in (-0.11, 0.11):
        for dv in (-0.09, 0.09):
            rivet(b, hm + n * 0.03 + t * du + n.cross(t) * dv, n, 'body', r=0.015, col=GREY_D)
    P(b, [hm - n * 0.02, k], [(0.075, 0.055), (0.065, 0.05)], 'body', GREY, up=t, mat=METAL, n=12)
    cy(b, k, t * 0.095, 0.07, pb, GREY_D, n=14)
    cy(b, k, t * 0.108, 0.035, pb, GREY_L, n=10)
    P(b, [k + a * 0.02, k + a * 0.11], [(0.05, 0.065), (0.06, 0.08)], pb, GREY, up=t, mat=METAL, n=12)
    cy(b, k + a * 0.115, a * 0.022, 0.145, pb, GREY, up=t, n=20)

    def shell(tt, th, co):
        f = (co - k).dot(o)
        return mix(mix(YELLOW_D, YELLOW, ss(-0.12, 0.10, f)), RUST, 0.35 * ss(0.5, 1.0, sin(th * 3 + tt * 9)))
    P(b, [k + a * 0.135, k + a * 0.17, k + a * 0.37, k + a * 0.405], [0.135, 0.165, 0.165, 0.145], pb, shell, up=t, e=2.6, n=20, hard=40, bev=0)
    bx(b, k + a * 0.27 + o * 0.162, a * 0.055, 0.055, 0.012, pb, STEEL, up=o, mat=METAL, n=8)
    for dv in (-0.035, 0.035):
        rivet(b, k + a * 0.27 + o * 0.177 + t * dv, o, pb, r=0.012, col=GREY_D)
    cy(b, k + a * 0.425, a * 0.025, 0.155, pb, STEEL, up=t, n=20)
    b.tube([k + a * 0.45, k + a * 0.50, k + a * 0.56], [0.122, 0.132, 0.152], pb, lambda tt, th, co: mix(GREY, GREY_L, 0.5 + 0.5 * cos(th * 10)),
           up=t, n=20, mat=METAL, capk=0.0, mod=lambda tt, th: 1 + 0.05 * cos(th * 10))
    cy(b, k + a * 0.56, a * 0.006, 0.118, pb, GREY_D, up=t, n=16)
    # the exhaust flame: hidden inside the pod at rest, pushed out and stretched by the clips
    b.tube([k + a * 0.36, k + a * 0.45, k + a * 0.52, k + a * 0.553], [0.115, 0.112, 0.066, 0.016], fb, CYAN, up=t, n=12, k=9, mat=FLAMEM, capk=0.3)

# ------------------------------------------------------------------ small dish antennas underneath
ANT_AZ = (0.0, 90.0, 180.0, -90.0)
ANT_T = {}

def build_ant(b, j, az):
    ab = 'ant%d' % j
    n, t, h = dirv(az, -70), tang(az), dirv(az, 0)
    am = C + n * R
    s1 = am + h * 0.10 - Z * 0.17
    nn = (h * 0.9 - Z * 0.42).normalized()
    dc = s1 + h * 0.10 - Z * 0.05
    ANT_T[j] = t
    bone(ab, am, dc, 'body')
    cy(b, am + n * 0.005, n * 0.02, 0.06, 'body', GREY, n=12)
    b.tube([am, s1], [0.02, 0.018], ab, GREY_D, n=8, mat=METAL)
    b.tube([am + t * 0.05, s1], [0.012, 0.012], ab, GREY, n=6, mat=METAL)
    b.blob(s1, t * 0.045, 0.036, 0.036, ab, GREY, n=10, k=6, mat=METAL)
    b.tube([s1, dc - nn * 0.035], [0.018, 0.016], ab, GREY_D, n=8, mat=METAL)
    b.tube([dc - nn * 0.04, dc - nn * 0.015, dc + nn * 0.005, dc + nn * 0.016], [0.03, 0.10, 0.132, 0.126], ab,
           lambda tt, th, co: mix(GREY, GREY_L, tt), up=t, n=18, capk=-0.16)
    sharpen(b, 35)
    b.tube([dc - nn * 0.01, dc + nn * 0.10], [0.012, 0.010], ab, GREY, n=6, mat=METAL)
    b.blob(dc + nn * 0.105, nn * 0.024, 0.024, 0.024, ab, GREY_L, n=8, k=5, mat=METAL)

def build(b):
    build_hull(b)
    build_lenses(b)
    for az in (0.0, 90.0, 180.0):
        hazard(b, az)
    hazard(b, -90.0)
    rivets(b)
    build_dish(b)
    for i, az in FINS:
        build_fin(b, i, az)
    build_box(b)
    for i, az in enumerate(POD_AZ):
        build_pod(b, i, az)
    for j, az in enumerate(ANT_AZ):
        build_ant(b, j, az)

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 24, 24, 2.0
F_ON, F_OFF = 9, 18              # the targeting beam is on between these pose frames
TARGET = V((1.75, 0, 0.03))      # the point on the ground ahead that the beam marks
AIM = 33.0                       # degrees the hull pitches down to bring the main lens onto it

def thrust(fk, scales, i, Rb, swing, out, stretch):
    """Pod i swung back by `swing` degrees (about the world's Y) with its flame pushed `out` along the pod's axis
    and stretched."""
    Rp = Ry(d(swing))
    fk['pod%d' % i] = (Rp,)
    fk['flame%d' % i] = (Matrix.Identity(4), (Rp @ Rb).to_3x3() @ POD_A[i] * out)
    scales['flame%d' % i] = stretch

def glide(f):
    """Forward flight, one second: the ball leans into the motion with a quick small bob (twice a loop) and a slow
    roll, the pods swing back and their flames flare in steady bursts, fins and antennas trail and flutter, the dish
    stays level."""
    w = 2 * pi * (f % NF) / NF
    Rb = Ry(d(8 + 1.5 * sin(2 * w + 0.6))) @ Rx(d(2.5 * sin(w)))
    fk = {'body': (Rb, (0, 0.02 * sin(w), 0.045 * sin(2 * w))),
          'dish': (Ry(d(-5 - 1.5 * sin(2 * w + 0.6))),),
          'box': (Ry(d(2 * sin(2 * w - 1.0))),)}
    scales = {}
    for i, az in FINS:
        ph = 0.9 * i
        fk['fin%d' % i] = (about(Rb.to_3x3() @ tang(az), d(3 * sin(2 * w - 1.5 + ph))) @ Ry(d(-5 + 3 * sin(2 * w - 1.9 + ph))),)
    for i in range(4):
        ph = 1.57 * i
        burst = 0.5 + 0.5 * sin(3 * w + ph)
        thrust(fk, scales, i, Rb, 20 + 4 * sin(2 * w - 0.8 + ph), 0.13 + 0.03 * burst, 1.45 + 0.5 * burst + 0.12 * sin(6 * w + 2 * ph))
    for j in range(4):
        ph = 1.3 * j
        fk['ant%d' % j] = (Ry(d(10 + 6 * sin(2 * w - 2.2 + ph))) @ Rx(d(4 * sin(w - 1.0 + ph))),)
    return fk, planted, scales

def attack(f):
    """Targeting beam: the drone rises and rears a little while its fins fold in (0-5), dips its main lens onto the
    ground point ahead with the fins flaring out and the dish swinging round (5-9), holds the beam (9-18) with a
    tremble, the pods flaring against the recoil, then rises back into the rest pose."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    on = F_ON <= f <= F_OFF
    shake = 0.8 * sin(f * 2.6) if on else 0.0
    pitch = c([(5, -9, 's'), (9, AIM, 'i'), (18, AIM + shake, 's'), (22, -2, 's')])
    Rb = Ry(d(pitch)) @ Rx(d(0.5 * shake))
    fk = {'body': (Rb, (c([(5, -0.10, 's'), (9, 0.10, 'i'), (11, 0.03, 'o'), (18, 0.04, 's')]), 0,
                        c([(5, 0.09, 's'), (9, 0.02, 'i'), (11, 0.05, 'o'), (18, 0.04, 's'), (22, 0.02, 's')])))}
    fk['eye'] = (Matrix.Identity(4), Rb.to_3x3() @ EYE_N * c([(6, -0.02, 's'), (9, 0.045, 'i'), (18, 0.04, 's')]))
    turn = 2 * pi * curve([(0, 0, 's'), (3, 0, 's'), (19, 1, 's'), (ATTACK_FRAMES, 1, 's')], f)
    fk['dish'] = (about(Rb.to_3x3() @ Z, turn),)
    pop = c([(6, 0, 's'), (9, 1, 'i'), (18, 0.9, 's')])
    fk['box'] = (about(Rb.to_3x3() @ tang(BOX_AZ), d(-28 * pop)), Rb.to_3x3() @ dirv(BOX_AZ, FIN_LAT) * 0.03 * pop)
    for i, az in FINS:
        op = c([(5, -14, 's'), (9, 24, 'i'), (11, 17, 'o'), (18, 19 + 2 * sin(f * 2.2 + i), 's'), (21, -3, 's')], 0.4 * i)
        fk['fin%d' % i] = (about(Rb.to_3x3() @ tang(az), d(op)),)
    scales = {}
    burn = c([(7, 0, 's'), (10, 1, 'i'), (18, 0.8, 's')])
    for i in range(4):
        thrust(fk, scales, i, Rb, -0.75 * pitch, 0.13 * burn, 1 + 0.75 * burn + (0.12 * sin(f * 2.9 + i) if on else 0.0))
    for j in range(4):
        fk['ant%d' % j] = (Ry(d(c([(5, 7, 's'), (9, -16, 'i'), (12, -8, 'o'), (18, -10, 's'), (21, 3, 's')], 0.3 * j))),)
    return fk, planted, scales

# ------------------------------------------------------------------ effect: the targeting beam
FXC = (0.20, 0.80, 1.0)
CORE = (0.75, 1.0, 1.0)

def muzzle():
    """World position of the main lens in the pose of the current scene frame."""
    arm = bpy.data.objects[SLUG + 'Rig']
    pb = arm.pose.bones['eye']
    return arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ MUZ

def fx_trails():
    """A glow that builds on the main lens, then a continuous beam down to the ground point (a twisting cyan sheath
    and a pale core, ribbons wound round the beam's axis), and where it lands a marker flare spinning flat on the
    ground with sparks. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def frame():
        m = muzzle()
        ax = (TARGET - m).normalized()
        p = ax.cross(Y).normalized()
        return m, ax, p, ax.cross(p)

    def flash(f, Rr=0.19, ph=0.0):
        m, ax, p, q = frame()
        a = 2 * pi * f / 1.5 + ph
        grow = min(1.0, max(0.12, (f - 5) / (on - 5)))
        return m, m + ax * 0.2 * Rr + (p * cos(a) + q * sin(a)) * Rr * grow
    out.append(dict(seg=flash, window=(6, off + 1.5), reach=1.0, fade=2.2, sparks=0.12, spark_size=0.8))
    out.append(dict(seg=lambda f: flash(f, Rr=0.09, ph=1.3), window=(6, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=CORE))

    def helix(Rr, turns, ph, flip):
        def seg(f):
            m, ax, p, q = frame()
            a = 2 * pi * f * turns + ph
            o = (p * cos(a) + q * sin(a)) * Rr
            return (TARGET + o * 0.6, m + ax * 0.02 + o) if flip else (m + ax * 0.02 + o, TARGET + o * 0.6)
        return seg
    out.append(dict(seg=helix(0.11, 0.5, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    out.append(dict(seg=helix(0.11, 0.5, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    out.append(dict(seg=helix(0.05, 0.5, 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=CORE))

    def flare(f, Rr=0.34, ph=0.0):
        a = 2 * pi * f / 1.25 + ph
        return TARGET, TARGET + V((cos(a) * Rr, sin(a) * Rr, 0.04 + 0.08 * abs(sin(a * 1.5))))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.0, sparks=0.07, spark_size=1.0))
    out.append(dict(seg=lambda f: flare(f, 0.15, 1.0), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=CORE))
    return out

def cyan_bloom(path):
    """The kit's bloom, limited to cyan pixels (the beam, its flares, the lenses and flames): the stock one also
    blooms the sunlit yellow armour."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 2:3] > a[:, :, 0:1] * 1.15)
    bl = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(bl.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = cyan_bloom

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hover loop from and to the rest pose: the ball bobs and turns its main lens left and then right, scanning,
    with a small nod; the dish makes one full turn, the fins flap, the pods swing and puff their flames, the
    antennas whip after the hull, the lens pushes out, and once per loop the utility box flips open and shut
    (frames 26-40)."""
    w = 2 * pi * f / IDLE_FRAMES
    Rb = Rz(d(26 * sin(w))) @ Ry(d(5 * sin(2 * w))) @ Rx(d(3 * osc(w, 0.8)))
    R3 = Rb.to_3x3()
    pop = curve([(0, 0, 's'), (26, 0, 's'), (30, 1, 'o'), (35, 1, 's'), (40, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    puff = 0.5 - 0.5 * cos(2 * w)
    fk = {'body': (Rb, (0, 0, 0.09 * sin(w))),
          'eye': (Matrix.Identity(4), R3 @ EYE_N * 0.035 * puff),
          'dish': (about(R3 @ Z, w),),
          'box': (about(R3 @ tang(BOX_AZ), d(-28 * pop)), R3 @ dirv(BOX_AZ, FIN_LAT) * 0.03 * pop)}
    scales = {}
    for i, az in FINS:
        fk['fin%d' % i] = (about(R3 @ tang(az), d(11 * osc(2 * w, 0.9 * i))),)
    for i in range(4):
        ph = 1.57 * i
        thrust(fk, scales, i, Rb, 7 * osc(w, ph), 0.06 * puff, 1 + 0.45 * puff + 0.10 * osc(4 * w, ph))
    for j in range(4):
        fk['ant%d' % j] = (Ry(d(11 * osc(2 * w, 1.0 + 1.3 * j))) @ Rx(d(6 * osc(w, 1.2 + j))),)
    return fk, planted, scales

UNIT = dict(
    slug=SLUG,
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/omni_probe_drone_idle.png',
    describe='a hovering spherical electronic-warfare drone: a ball of riveted yellow, blue and grey armour panels with large glowing cyan sensor lenses, a round sensor dish with a feed mast on top, short grey antenna fins with blue inserts sticking out of its upper half, four yellow thruster pods hanging underneath and small dish antennas between them',
    paint_style='worn yellow armour panels with chipped edges and rivets, blue panels round the front lens, grey steel panels and housings, yellow and black hazard stripe plates, dark gunmetal joints, glowing cyan lenses.',
    materials=MATS,
    build=build,
    limb_bones=('fin', 'pod', 'flame', 'ant', 'box'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=glide, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=fx_trails()),
)
run(UNIT, __file__)
