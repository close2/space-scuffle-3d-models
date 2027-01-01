"""Mothership Carrier (mothership_carrier, Cosmic Enclave). Run: ../kit/unit.sh mothership_carrier nopaint stills

A wide hovering carrier disc, eight-fold about the vertical axis through the hull bone: an open ring of hangar bays
round the rim (floor, back wall with amber doors, gold hoop and arches over them), a white panelled roof ring, eight
gold spokes (white on the diagonals, glowing purple on the axes) ending in piers with purple crystals, four raised
flight decks over the purple spokes, a white and gold dome with a turning gold crown round a cyan core, and four
thruster nacelles under a grey bowl. Six small gold saucer drones are parked inside the hull behind the two front
bays; the Attack clip opens those bay doors and launches them. It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees, ceil

GOLD = L(0.86, 0.65, 0.25); GOLD_L = L(0.96, 0.81, 0.42); GOLD_D = L(0.62, 0.43, 0.15)
WHITE = L(0.90, 0.88, 0.91); WHITE_L = L(0.99, 0.98, 0.99); WHITE_D = L(0.74, 0.72, 0.79)
DECK = L(0.46, 0.46, 0.52); DECK_L = L(0.62, 0.62, 0.68); DECK_D = L(0.28, 0.28, 0.35)
PURPLE = L(0.60, 0.22, 0.98); PURPLE_D = L(0.42, 0.20, 0.70); VCORE = L(0.80, 0.52, 1.0)
CYAN = L(0.10, 0.80, 1.0); CYAN_L = L(0.78, 0.98, 1.0)
AMBER = L(1.0, 0.55, 0.10); AMBER_L = L(1.0, 0.76, 0.30)
HULL, METAL, DECKM, LIGHTS, GLOW, CORE, CYANM, CYANC = range(8)
MATS = [dict(name='Hull', rough=0.32, coat=0.5, metallic=0.05),
        dict(name='Gold', rough=0.36, coat=0.4, metallic=0.25),
        dict(name='Deck', rough=0.55, coat=0.1, metallic=0.3),
        # lamps, doors and light strips keep their vertex colours and shine with them
        dict(name='Lights', rough=0.4, coat=0.1, emit=0.35),
        dict(name='Glow', color=PURPLE, emit=0.38, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=0.5, rough=0.25),
        dict(name='Cyan', color=CYAN, emit=0.3, rough=0.25),
        dict(name='CyanCore', color=CYAN_L, emit=0.4, rough=0.25)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.95           # height of the rim plane: the thrusters hover about 1.35 above the ground
NSEC = 8

def polar(r, deg, z):
    """World point at radius r, `deg` degrees from +X toward +Y, z above the rim plane."""
    return V((r * cos(radians(deg)), r * sin(radians(deg)), ZC + z))

def rdir(deg):
    return V((cos(radians(deg)), sin(radians(deg)), 0))

def rev(b, prof, bone_, color, n=96, mat=HULL, **kw):
    """Surface of revolution about the vertical axis from a profile [(radius, z above the rim plane)]; z must be
    strictly monotonic."""
    kw.setdefault('caps', (False, False))
    b.tube([(0, 0, ZC + z) for r, z in prof], [r for r, z in prof], bone_, color, n=n, up=X, mat=mat, **kw)

def spoke_of(co):
    """(radius, degrees from the nearest spoke, spoke index) of a point; spokes lie at 0, 45, 90, ..."""
    a = degrees(atan2(co.y, co.x))
    i = round(a / 45.0)
    return hypot(co.x, co.y), a - 45.0 * i, i % NSEC

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth. A ring round the whole disc is wider than
    the atlas itself, so cut such charts into strips along face boundaries first (as ../flying_saucer does)."""
    limit = 0.45 * sqrt(sum(w * h for w, h, _ in self.charts))
    out = []
    for w, h, faces in self.charts:
        parts = ceil(w / limit)
        if parts <= 1:
            out.append([w, h, faces])
            continue
        groups = [[] for _ in range(parts)]
        for f in faces:
            cx = sum(lp[self.auv].uv.x for lp in f.loops) / len(f.loops)
            groups[min(parts - 1, int(cx / (w / parts)))].append(f)
        for g in groups:
            if not g:
                continue
            xs = [lp[self.auv].uv.x for f in g for lp in f.loops]
            x0 = min(xs)
            for f in g:
                for lp in f.loops:
                    u = lp[self.auv].uv
                    lp[self.auv].uv = (u.x - x0, u.y)
            out.append([max(xs) - x0, h, g])
    self.charts[:] = out
    _pack(self)
Builder.pack_atlas = pack_atlas

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone, frame=True):
    """A faceted diamond crystal lying on a surface: gold setting (on frame_bone), glowing stone and pale core
    (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.30 * wd

    def pyr(k, top, color, mat, bn):
        w = wd * k
        b.tube([c - axis * ln * k, c, c + axis * ln * k], [tiny, (w, top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    if frame:
        pyr(1.4, h * 0.4, lambda t, th_, co: mix(GOLD_L, GOLD_D, ss(0.3, 0.9, abs(2 * t - 1))), METAL, frame_bone)
    pyr(1.0, h * 0.9, PURPLE, GLOW, bone_)
    pyr(0.4, h * 1.15, VCORE, CORE, bone_)

def gold(t, th, co):
    return mix(GOLD_D, GOLD_L, 0.5 + 0.5 * sin(th))

def box(b, p0, p1, a, bb, bone_, color, up, mat=HULL, e=6, n=12, **kw):
    b.tube([p0, p1], [(a, bb), (a, bb)], bone_, color, up=up, e=e, n=n, mat=mat, capk=0.05, **kw)

# ------------------------------------------------------------------ profiles
# Radii and heights (above the bay floor, which is the rim plane). The ship is a cone, not a drum: a low rim hoop,
# bay mouths sloping up and inward to the roof ring, a sunken well inside it, and the dome on a neck above all.
R_RIM, R_LIP, R_WALL, R_IN, R_NECK = 1.65, 1.37, 1.14, 1.02, 0.56
FLOOR_Z, ROOF_Z0, ROOF_Z1, WELL_Z = 0.0, 0.37, 0.47, 0.25
SPOKE = [(0.62, 0.66), (0.82, 0.60), (1.02, 0.545), (1.20, 0.50), (1.37, 0.44), (1.52, 0.30), (1.67, 0.12)]

def lin(keys, x):
    for (x0, y0), (x1, y1) in zip(keys, keys[1:]):
        if x <= x1:
            return y0 + (y1 - y0) * max(0.0, x - x0) / (x1 - x0)
    return keys[-1][1]

def zroof(r):
    return ROOF_Z0 + (ROOF_Z1 - ROOF_Z0) * (R_LIP - r) / (R_LIP - R_IN)

def zspoke(r):
    return lin(SPOKE, r)

DOME_R, DOME_H, DOME_Z = 0.62, 0.44, 0.62
DOME_A1, DOME_RING = 1.22, 0.90    # elevation angle where the crown takes over, and of the gold ring
CROWN_Z, CROWN_K = DOME_Z - 0.145, 1.3     # the crown's profile below was drawn for a lower dome: lift and widen it

def dome_pt(a, deg, lift=0.0):
    """Point and outward normal on the dome, a = elevation angle on its ellipse in radians."""
    n = (rdir(deg) * (cos(a) / DOME_R) + Z * (sin(a) / DOME_H)).normalized()
    return polar(DOME_R * cos(a), deg, DOME_Z + DOME_H * sin(a)) + n * lift, n

def roof_col(t, th, co):
    """Roof ring: white panels, two per sector, toned per panel, with gold lips."""
    r, da, i = spoke_of(co)
    half = 1 if da > 0 else 0
    c = mix(WHITE_D, WHITE_L, 0.35 + 0.6 * ((i + half) % 2))
    c = mix(c, mix(WHITE_D, PURPLE, 0.35), ss(21.0, 22.2, abs(da)))        # seam in the middle of a sector
    c = mix(c, GOLD, ss(R_LIP - 0.04, R_LIP - 0.015, r))
    return mix(c, GOLD, ss(R_IN + 0.05, R_IN + 0.025, r))

def deck_col(t, th, co):
    r, da, i = spoke_of(co)
    c = mix(DECK, DECK_L, 0.5 + 0.5 * sin(radians(da) * 24))
    return mix(c, DECK_D, ss(0.02, 0.0, abs(r - 0.80)) * 0.7)

def floor_col(t, th, co):
    """Bay floor: deck plates with amber guide marks in front of the doors."""
    r, da, i = spoke_of(co)
    m = abs(abs(da) - 14.0)                # the doors are 14 degrees either side of a spoke
    c = mix(DECK, DECK_D, 0.6 * ss(3.5, 5.5, m))
    c = mix(c, DECK_D, 0.5 * ss(0.012, 0.0, abs(r - 1.42)))
    return mix(c, AMBER, 0.2 * ss(1.6, 0.6, abs(m - 3.4)))

def under_col(t, th, co):
    r, da, i = spoke_of(co)
    c = mix(mix(DECK, DECK_D, 0.5), mix(DECK_L, DECK, 0.4), ss(0.4, 1.6, r))
    c = mix(c, DECK_D, 0.6 * (abs(da) < 2.0))
    return mix(c, PURPLE_D, ss(0.04, 0.0, abs(r - 1.0)) * 0.8)

def dome_col(t, th, co):
    r, da, i = spoke_of(co)
    half = 1 if da > 0 else 0
    z = co.z - ZC
    tone = ((i + half) % 2) if z < DOME_Z + DOME_H * sin(DOME_RING) else ((i + half + 1) % 2)
    return mix(WHITE_D, WHITE_L, 0.45 + 0.55 * tone)

# ------------------------------------------------------------------ hull
def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    bone('dome', (0, 0, ZC + DOME_Z), (0, 0, ZC + DOME_Z + 0.3), 'hull')
    bone('crown', (0, 0, ZC + CROWN_Z + 0.55), (0, 0, ZC + CROWN_Z + 0.70), 'dome')
    bone('core', (0, 0, ZC + CROWN_Z + 0.58), (0, 0, ZC + CROWN_Z + 0.70), 'dome')
    # underside bowl
    rev(b, [(R_RIM - 0.01, -0.15), (1.50, -0.23), (1.20, -0.33), (0.80, -0.40), (0.40, -0.44), (0.06, -0.45)], 'hull',
        under_col, mat=DECKM, caps=(False, True), capk=0.05)
    # rim band under the bays: gold with a strip of purple lights
    def band(t, th, co):
        lit = sin(th * 48) > -0.2
        return mix(GOLD, PURPLE if lit else DECK_D, ss(0.25, 0.32, t) * ss(0.75, 0.68, t))
    rev(b, [(R_RIM - 0.01, -0.175), (1.675, -0.155), (1.68, -0.12), (1.68, -0.06), (1.675, -0.03), (R_RIM - 0.01, -0.012)], 'hull', band,
        n=192, mat=lambda t, th: LIGHTS if 0.3 < t < 0.7 and sin(th * 48) > -0.2 else METAL)
    # bay floor and back wall
    rev(b, [(1.66, FLOOR_Z - 0.012), (1.50, FLOOR_Z - 0.008), (1.30, FLOOR_Z - 0.004), (R_WALL - 0.01, FLOOR_Z)], 'hull', floor_col,
        n=192, mat=DECKM)
    rev(b, [(R_WALL, FLOOR_Z), (R_WALL, 0.14), (R_WALL, 0.28), (R_WALL - 0.005, zroof(R_WALL) - 0.01)], 'hull',
        lambda t, th, co: mix(mix(DECK, DECK_D, 0.5), PURPLE_D, ss(0.80, 0.92, t) * 0.6), mat=DECKM)
    # roof ring with its gold lips, and the wall down into the well
    rs = [R_LIP + 0.02 - (R_LIP + 0.02 - R_IN) * j / 7 for j in range(8)]
    rev(b, [(r, zroof(r)) for r in rs], 'hull', roof_col, n=192)
    rev(b, [(R_LIP - 0.04, ROOF_Z0 - 0.04), (R_LIP + 0.04, ROOF_Z0 - 0.015), (R_LIP + 0.04, ROOF_Z0 + 0.02), (R_LIP - 0.02, ROOF_Z0 + 0.04)],
        'hull', gold, mat=METAL)
    rev(b, [(R_IN + 0.05, ROOF_Z1 - 0.012), (R_IN + 0.035, ROOF_Z1 + 0.028), (R_IN, ROOF_Z1 + 0.042)], 'hull', gold, mat=METAL)
    rev(b, [(R_IN, ROOF_Z1 + 0.042), (R_IN - 0.005, 0.36), (R_IN - 0.005, WELL_Z - 0.005)], 'hull',
        lambda t, th, co: mix(GOLD_D, DECK, ss(0.15, 0.4, t)), mat=DECKM)
    rev(b, [(R_IN - 0.012, 0.325), (R_IN - 0.022, 0.345), (R_IN - 0.012, 0.365)], 'hull', lambda t, th, co: PURPLE if sin(th * 40) > 0 else DECK_D,
        n=160, mat=lambda t, th: LIGHTS if sin(th * 40) > 0 else DECKM)
    # low hoop round the rim
    hoop = [(R_RIM, -0.015), (R_RIM + 0.045, 0.005), (R_RIM + 0.058, 0.05), (R_RIM + 0.045, 0.095), (R_RIM, 0.115)]
    rev(b, hoop, 'hull', gold, n=128, mat=METAL)
    rev(b, [(2 * R_RIM - r, z) for r, z in hoop], 'hull', gold, n=128, mat=METAL)
    # well deck with a ring of purple lights, a gold skirt, the neck with its cyan lights, the dome's collar
    rev(b, [(R_IN - 0.005, WELL_Z - 0.002), (0.86, WELL_Z + 0.002), (0.74, WELL_Z + 0.006), (R_NECK, WELL_Z + 0.01)], 'hull', deck_col, mat=DECKM)
    rev(b, [(0.90, WELL_Z + 0.002), (0.895, WELL_Z + 0.018), (0.87, WELL_Z + 0.024)], 'hull', lambda t, th, co: PURPLE if sin(th * 32) > 0 else DECK_D,
        n=192, mat=lambda t, th: LIGHTS if sin(th * 32) > 0 else DECKM)
    rev(b, [(0.71, WELL_Z + 0.005), (0.72, WELL_Z + 0.06), (0.66, WELL_Z + 0.10), (R_NECK, WELL_Z + 0.12)], 'hull',
        lambda t, th, co: mix(mix(DECK_D, DECK, 0.4), GOLD_D, 0.6 * ss(0.25, 0.4, t) * ss(0.6, 0.45, t)), mat=DECKM)
    rev(b, [(R_NECK, WELL_Z + 0.10), (R_NECK, 0.42), (R_NECK, 0.50), (R_NECK + 0.01, DOME_Z - 0.05)], 'hull',
        lambda t, th, co: mix(DECK_D, DECK, 0.25 + 0.25 * sin(th * 16)), mat=DECKM)
    rev(b, [(R_NECK + 0.004, 0.43), (R_NECK + 0.02, 0.46), (R_NECK + 0.004, 0.49)], 'hull', lambda t, th, co: CYAN if sin(th * 24) > 0 else GOLD_D,
        n=192, mat=lambda t, th: LIGHTS if sin(th * 24) > 0 else METAL)
    rev(b, [(R_NECK + 0.01, DOME_Z - 0.075), (0.68, DOME_Z - 0.04), (0.70, DOME_Z + 0.005), (0.64, DOME_Z + 0.05)], 'hull', gold, mat=METAL)

def build_dome(b):
    A1 = DOME_A1
    rev(b, [(DOME_R * cos(A1 * j / 13), DOME_Z + DOME_H * sin(A1 * j / 13)) for j in range(14)], 'dome', dome_col)
    rr, rz = DOME_R * cos(DOME_RING), DOME_Z + DOME_H * sin(DOME_RING)
    rev(b, [(rr + 0.018, rz - 0.022), (rr + 0.026, rz), (rr - 0.006, rz + 0.022)], 'dome', gold, mat=METAL)
    for i in range(NSEC):
        deg = 45 * i
        pts = [dome_pt(A1 * j / 9, deg, 0.004)[0] for j in range(10)]
        b.tube(pts, [(0.036, 0.02)] * 10, 'dome', gold, up=(rdir(deg) + Z).normalized(), e=3.0, n=8, mat=METAL, capk=0.2)
        if i % 2:      # big crystals at the foot of the ribs over the white spokes, small ones high on the panels
            p, n = dome_pt(0.30, deg, 0.03)
            gem(b, p, n, Z, 0.15, 0.075, 'dome', 'dome')
        p, n = dome_pt(0.42, deg + 22.5, 0.004)
        gem(b, p, n, Z, 0.085, 0.045, 'dome', 'dome')
    # crown: a gold seat and eight claws round the cyan core; it turns
    K, dz = CROWN_K, CROWN_Z
    cp = lambda r, deg, z: polar(r * K, deg, z + dz)
    rev(b, [(0.185 * K, 0.535 + dz), (0.245 * K, 0.555 + dz), (0.245 * K, 0.585 + dz), (0.19 * K, 0.61 + dz)], 'crown', gold, n=48, mat=METAL)
    for i in range(NSEC):
        deg = 45 * i
        b.tube([cp(0.25, deg, 0.57), cp(0.262, deg, 0.635), cp(0.215, deg, 0.685), cp(0.15, deg, 0.70)],
               [(0.042, 0.028), (0.04, 0.026), (0.03, 0.02), (0.01, 0.008)], 'crown', gold, up=rdir(deg), k=8, e=3, n=8, mat=METAL)
        c = cp(0.25, deg + 22.5, 0.592)
        b.blob(c, rdir(deg + 112.5) * 0.055, 0.024, 0.018, 'crown', CYAN, up=rdir(deg + 22.5), n=8, k=5, mat=CYANM)
    rev(b, [(0.19 * K, 0.60 + dz), (0.18 * K, 0.635 + dz), (0.12 * K, 0.672 + dz), (0.03 * K, 0.688 + dz)], 'core', CYAN, n=24, mat=CYANM,
        caps=(False, True), capk=0.1)
    rev(b, [(0.10 * K, 0.668 + dz), (0.07 * K, 0.69 + dz), (0.02 * K, 0.70 + dz)], 'core', CYAN_L, n=16, mat=CYANC, caps=(False, True), capk=0.1)

def build_spokes(b):
    """Eight spokes sloping from the dome down to piers with crystals at the rim. The four diagonal ones are white
    and reach the dome; the four on the axes glow purple and start under a flight deck."""
    for i in range(NSEC):
        deg = 45 * i
        u, tn = rdir(deg), rdir(deg + 90)
        axis_spoke = i % 2 == 0
        keys = SPOKE[3:] if axis_spoke else SPOKE
        wof = lambda r: 0.10 + 0.10 * (r - 0.62) / 1.05
        b.tube([polar(r, deg, z) for r, z in keys], [(wof(r), 0.04) for r, z in keys], 'hull', gold, up=Z, e=6, n=12, mat=METAL, capk=0.1)
        inl = PURPLE if axis_spoke else (lambda t, th, co: mix(WHITE, WHITE_L, 0.5 + 0.5 * sin(t * 9)))
        ik = keys[:-1] if axis_spoke else keys[1:-1]
        b.tube([polar(r, deg, z + 0.018) for r, z in ik] + [polar(1.63, deg, zspoke(1.63) + 0.018)],
               [(wof(r) * 0.56, 0.036) for r, z in ik] + [(wof(1.63) * 0.56, 0.036)], 'hull', inl, up=Z, e=5, n=10,
               mat=LIGHTS if axis_spoke else HULL, capk=0.1)
        # wall between two bays under the spoke, pier down the rim with an inlay
        b.tube([polar(R_WALL - 0.03, deg, 0.20), polar(1.40, deg, 0.18), polar(1.63, deg, 0.06)], [(0.07, 0.20), (0.08, 0.18), (0.09, 0.07)], 'hull',
               lambda t, th, co: mix(DECK, GOLD_D, 0.35), up=Z, e=6, n=12, mat=DECKM, capk=0.05)
        box(b, polar(1.665, deg, 0.14), polar(1.665, deg, -0.19), 0.15, 0.055, 'hull',
            lambda t, th, co: mix(GOLD_L, GOLD_D, ss(0.1, 1.0, t)), up=u, mat=METAL)
        box(b, polar(1.70, deg, 0.10), polar(1.70, deg, -0.02), 0.085, 0.03, 'hull', PURPLE_D if axis_spoke else WHITE, up=u)
        # crystals: one lying on the spoke's slope, one standing on the pier
        g = 'gem.%d' % i
        nrm = (Z + u * 0.93).normalized()
        p = polar(1.47, deg, zspoke(1.47)) + nrm * 0.055
        bone(g, p - nrm * 0.03, p + nrm * 0.09, 'hull')
        gem(b, p, nrm, u - Z * 0.93, 0.15, 0.072, g, 'hull')
        gem(b, polar(1.735, deg, -0.07), u, Z, 0.16, 0.075, g, 'hull')
        if axis_spoke:
            build_flight_deck(b, deg)
        else:
            gem(b, polar(1.14, deg, zspoke(1.14) + 0.05), Z + u * 0.25, u, 0.12, 0.05, 'hull', 'hull')

def build_flight_deck(b, deg):
    """An oblong landing deck on struts, level with the dome's collar: gold border, grey plate, masts and a beacon."""
    u, tn = rdir(deg), rdir(deg + 90)
    zd = 0.615
    keys = [(0.0, (0.08, 0.035)), (0.10, (0.185, 0.035)), (0.28, (0.225, 0.035)), (0.72, (0.225, 0.035)), (0.90, (0.185, 0.035)), (1.0, (0.08, 0.035))]
    b.seg(polar(0.68, deg, zd), polar(1.36, deg, zd - 0.02), keys, 13, 'hull', gold, up=Z, e=3.5, n=20, mat=METAL, capk=0.3)
    plate = [(t, (a * 0.80, bb)) for t, (a, bb) in keys]
    b.seg(polar(0.71, deg, zd + 0.012), polar(1.33, deg, zd - 0.008), plate, 13, 'hull',
          lambda t, th, co: mix(DECK_L, mix(DECK, GOLD, 0.5), ss(0.05, 0.0, abs(abs(2 * t - 1) - 0.45))), up=Z, e=3.5, n=20, mat=DECKM, capk=0.3)
    for r in (0.84, 1.20):
        for s in (1, -1):
            c = polar(r, deg, 0) + tn * s * 0.13
            b.tube([c + Z * zd, c + Z * (zroof(r) - 0.02 if r > R_IN else WELL_Z)], [0.026, 0.034], 'hull', DECK, n=6, mat=DECKM)
    for r, h, s in ((0.84, 0.30, 1), (0.84, 0.22, -1), (1.24, 0.17, 1), (1.24, 0.24, -1)):
        c = polar(r, deg, zd + 0.02) + tn * s * 0.15
        b.tube([c, c + Z * 0.025, c + Z * 0.055], [0.036, 0.036, 0.016], 'hull', DECK_L, n=6, e=4, mat=DECKM)
        b.tube([c + Z * 0.05, c + Z * h], [0.016, 0.005], 'hull', mix(WHITE_D, GOLD_L, 0.3), n=6, mat=DECKM, capk=1.0)
    # landing mark: a gold octagon on the plate
    m = polar(1.02, deg, zd + 0.036)
    ring = [m + (u * cos(radians(45 * j + 22.5)) + tn * sin(radians(45 * j + 22.5))) * 0.105 for j in range(9)]
    b.tube(ring, [(0.012, 0.006)] * 9, 'hull', GOLD_L, up=Z, e=3, n=6, mat=METAL, caps=(False, False))
    c = polar(1.27, deg, zd + 0.016)
    b.blob(c, tn * 0.05, 0.03, 0.022, 'hull', AMBER_L, up=Z, n=8, k=5, mat=LIGHTS)

DOOR = 14.0          # doors are this many degrees either side of a spoke, i.e. 8.5 from the middle of a sector
DOOR_H = 0.27

def door_bone(i, half):
    """The two front sectors' doors slide on bones; the others are fixed."""
    return {0: 'door.L', NSEC - 1: 'door.R'}.get(i, 'hull')

def build_bays(b):
    """Per sector between two spokes: a gold arch leaning from the rim hoop up to the roof ring, a pillar and two
    amber doors in the back wall."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        c = polar(R_WALL, 22.5 * s, 0)
        bone('door' + sfx, c + Z * 0.20, c + Z * -0.05, 'hull')
    for i in range(NSEC):
        mid = 22.5 + 45 * i
        arch = [(R_RIM - 0.01, -16.6, 0.085), (1.53, -16.0, 0.25), (R_LIP + 0.035, -12.0, 0.375), (R_LIP + 0.02, 0.0, 0.385),
                (R_LIP + 0.035, 12.0, 0.375), (1.53, 16.0, 0.25), (R_RIM - 0.01, 16.6, 0.085)]
        b.tube([polar(r, mid + a, z) for r, a, z in arch], [(0.042, 0.032)] * len(arch), 'hull', gold, up=Z, k=21, e=3, n=8, mat=METAL)
        u = rdir(mid)
        box(b, polar(R_WALL + 0.02, mid, zroof(R_WALL) - 0.02), polar(R_WALL + 0.02, mid, FLOOR_Z - 0.01), 0.04, 0.035, 'hull',
            mix(DECK, GOLD_D, 0.4), up=u, mat=DECKM)
        b.blob(polar(R_WALL + 0.06, mid, 0.19), Z * 0.07, 0.018, 0.016, 'hull', PURPLE, up=u, n=8, k=5, mat=GLOW)
        for half in (-1, 1):
            deg = mid + half * (22.5 - DOOR)
            ud, bn = rdir(deg), door_bone(i, half)
            # door: dark frame fixed to the wall, glowing amber panel, lamp above
            box(b, polar(R_WALL + 0.004, deg, DOOR_H + 0.035), polar(R_WALL + 0.004, deg, FLOOR_Z), 0.135, 0.01, 'hull', DECK_D, up=ud, mat=DECKM)
            box(b, polar(R_WALL + 0.012, deg, DOOR_H), polar(R_WALL + 0.012, deg, FLOOR_Z + 0.005), 0.11, 0.012, bn,
                lambda t, th, co: mix(mix(AMBER, DECK_D, 0.6), mix(AMBER_L, DECK, 0.25), ss(0.25, 1.0, t)), up=ud, mat=LIGHTS)
            b.blob(polar(R_WALL + 0.03, deg, DOOR_H + 0.065), rdir(deg + 90) * 0.04, 0.018, 0.016, 'hull', AMBER_L, up=ud, n=8, k=5, mat=LIGHTS)

# ------------------------------------------------------------------ underside
THR = [(0.93, 1.00), (-0.93, 1.00)]          # nacelle centres (x, y), mirrored to the right side
THR_Z, THR_L, FLAME_L, THR_K = -0.42, 0.30, 0.40, 1.25

def build_thrusters(b):
    """Four nacelles under the bowl, exhausts aft. Each flame is parked inside its nacelle and slides out in flight."""
    K = THR_K
    for s in (1, -1):
        b.side = s
        for j, (x, y) in enumerate(THR):
            c = V((x, y, ZC + THR_Z))
            name = 'flame.%d%s' % (j, '.L' if s > 0 else '.R')
            b.tube([c + X * THR_L, c + X * 0.24, c + X * 0.06, c - X * 0.18, c - X * THR_L], [0.09 * K, 0.135 * K, 0.15 * K, 0.145 * K, 0.125 * K], 'hull',
                   lambda t, th, co: mix(mix(DECK_D, DECK, 0.5 + 0.5 * sin(th)), GOLD_D, 0.8 * ss(0.60, 0.63, t) * ss(0.72, 0.69, t)), up=Z, n=16,
                   mat=DECKM, capk=0.5, caps=(True, False))
            b.tube([c - X * THR_L, c - X * (THR_L - 0.03)], [0.125 * K, 0.10 * K], 'hull', DECK_D, up=Z, n=16, mat=DECKM, caps=(False, False))
            b.blob(c - X * (THR_L - 0.04), X * 0.02, 0.10 * K, 0.10 * K, 'hull', PURPLE, up=Z, n=14, k=5, mat=GLOW)
            b.tube([c + Z * 0.12, c + Z * 0.26], [(0.14, 0.06), (0.17, 0.07)], 'hull', DECK, up=X, e=3, n=10, mat=DECKM)
            tip = c - X * (THR_L - 0.03)
            bone(name, tip, tip - X * 0.25, 'hull', s)
            b.tube([tip + X * FLAME_L, tip + X * (FLAME_L - 0.10), tip + X * 0.16, tip + X * 0.01], [0.085, 0.10, 0.07, 0.012], name, PURPLE,
                   up=Z, n=12, k=9, mat=GLOW, capk=1.0)
            b.tube([tip + X * (FLAME_L - 0.01), tip + X * (FLAME_L - 0.09), tip + X * 0.22, tip + X * 0.10], [0.045, 0.055, 0.038, 0.008], name, VCORE,
                   up=Z, n=8, k=7, mat=CORE, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ drones
NDRONE = 6
LAUNCH = [2, 4, 6, 8, 10, 12]    # pose frame at which each drone leaves; even drones use the left bay
FLIGHT = 8                       # frames from its parking place to far outside the picture

def drone_path(i):
    """Parking place inside the hull, a point in the bay mouth, and the far point (rest-pose coordinates)."""
    s, j = (1 if i % 2 == 0 else -1), i // 2
    deg = s * (22.5 + (-8.5, 8.5, -8.5)[j])
    p0 = polar((0.90, 0.90, 0.68)[j], deg, 0.08)
    p1 = polar(1.80, deg, 0.13)
    p2 = V((5.2, s * (0.55 + 0.32 * j), ZC + 0.16 + 0.14 * (j - 1)))
    return p0, p1, p2

def build_drones(b):
    """Tiny gold saucers with an amber dome, parked out of sight under the well deck."""
    for i in range(NDRONE):
        c = drone_path(i)[0]
        name = 'drone.%d' % i
        bone(name, c, c + X * 0.1, 'hull')
        b.tube([c - Z * 0.03, c - Z * 0.012, c + Z * 0.004, c + Z * 0.022], [0.045, 0.125, 0.13, 0.06], name,
               lambda t, th, co: mix(GOLD_D, GOLD_L, t), up=X, n=12, mat=LIGHTS, capk=0.3)
        b.blob(c + Z * 0.025, Z * 0.024, 0.06, 0.06, name, AMBER_L, up=X, n=8, k=5, mat=LIGHTS)

def build(b):
    build_hull(b)
    build_dome(b)
    build_spokes(b)
    build_bays(b)
    build_thrusters(b)
    build_drones(b)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
CROWN_STEPS = 8                  # eighths of a turn the crown makes per Walk loop: one whole turn, as in Idle (its paint does not repeat)
HH = V((0, 0, ZC))
FLAMES = [('flame.%d%s' % (j, sfx), j, s) for j in range(len(THR)) for s, sfx in ((1, '.L'), (-1, '.R'))]

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

# Channels a clip does not key keep whatever the clip played before left in them (a drone launched by Attack hung
# beside the carrier in Walk), so each clip keys every bone that the other one moves.
PARKED = {n: (Matrix.Identity(4), (0, 0, 0)) for n in ['door.L', 'door.R'] + ['drone.%d' % i for i in range(NDRONE)]}

def walk(f):
    """Forward flight: nose tilted into the motion, a slow heavy bob and roll, the crown turning once per loop,
    thruster flames out and flickering, a wave of light running round the rim crystals."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(1.3) * sin(w + 0.6)) @ Ry(d(5.0 + 1.0 * cos(w + 0.6)))
    fk = {
        'hull': (Rh, (0.02 * sin(w - 0.8), 0, 0.05 * sin(w))),
        'crown': (about(Rh, Rz(2 * pi * CROWN_STEPS / NSEC * f / NFRAMES)),),
    }
    scales = {'core': 1 + 0.16 * sin(2 * w)}
    for i in range(NSEC):
        scales['gem.%d' % i] = 1 + 0.22 * sin(2 * w - 2 * pi * i / NSEC)
    for name, j, s in FLAMES:
        o = 1.3 * j + (0.0 if s > 0 else 2.1)
        out = FLAME_L + 0.03 * sin(3 * w + o)
        fk[name] = (Ry(d(3.0 * sin(2 * w + o))), Rh.to_3x3() @ V((-out, 0, 0)))
        scales[name] = 1.25 + 0.16 * sin(4 * w + o) + 0.08 * sin(6 * w + 2 * o)
    fk.update(PARKED)
    return fk, planted, scales

def hull_state(f):
    """Attack: hull rotation and offset, how far the front doors are open (0..1), launch glow (0..1)."""
    d = radians
    brace = curve([(0, 0, 's'), (2.5, 1, 's'), (14, 1, 's'), (20, -0.08, 's'), (ATTACK_FRAMES, 0, 's')], f)
    live = curve([(1, 0, 's'), (3, 1, 's'), (13, 1, 's'), (16, 0, 's')], f)
    kick = live * sin(pi * (f - LAUNCH[0]))            # one small jolt per launch (every second frame)
    Rh = Ry(d(-2.6 * brace + 0.5 * kick)) @ Rx(d(0.5) * kick)
    off = V((-0.06 * brace - 0.012 * kick, 0, 0.03 * brace))
    doors = curve([(0, 0, 's'), (2.5, 1, 's'), (15, 1, 's'), (19, 0, 's')], f)
    return Rh, off, doors, live

def drone_local(i, f):
    """Drone i at pose frame f, in rest-pose (hull) coordinates: parked, then out through its bay door along a
    curve that bends forward, then far outside the picture until it is parked again on the last frame."""
    p0, p1, p2 = drone_path(i)
    if f <= LAUNCH[i] or f > ATTACK_FRAMES - 0.5:
        return p0
    u = min(1.0, (f - LAUNCH[i]) / FLIGHT)
    u = 0.6 * u + 0.4 * u * u
    return p0 * (1 - u) ** 2 + p1 * 2 * u * (1 - u) + p2 * u * u

def to_world(f, p):
    Rh, off, _, _ = hull_state(f)
    return HH + off + Rh.to_3x3() @ (V(p) - HH)

def attack(f):
    """Interceptor launch: the carrier braces nose-up and the two front bays' doors drop (0-2.5), six drones shoot out
    of them one after another, alternating sides, each jolting the hull (2-20), the doors close (15-19) and the
    hull settles into the rest pose at 24. The drones leave the picture; each is back in its parking place inside
    the hull on the last frame."""
    Rh, off, doors, live = hull_state(f)
    R3 = Rh.to_3x3()
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    fk = {'hull': (Rh, off)}
    for sfx in ('.L', '.R'):
        fk['door' + sfx] = (Matrix.Identity(4), R3 @ V((0, 0, -(DOOR_H + 0.02) * doors)))
    for i in range(NDRONE):
        fk['drone.%d' % i] = (Matrix.Identity(4), R3 @ (drone_local(i, f) - drone_path(i)[0]))
    charge = c([(2.5, 1, 's'), (14, 1, 's'), (19, 0, 's')])
    scales = {'core': 1 + 0.35 * charge + 0.12 * live * sin(pi * f)}
    for i in range(NSEC):
        near = 1.0 if i in (0, 1, NSEC - 1) else 0.35
        scales['gem.%d' % i] = 1 + 0.40 * near * charge
    for name, j, s in FLAMES:
        fk[name] = (Matrix.Identity(4), (0, 0, 0))
        scales[name] = 1.0
    return fk, planted, scales

GOLDFX = L(1.0, 0.60, 0.08)
PALEFX = L(1.0, 0.84, 0.36)

def fx_trails():
    """A flare in each front bay mouth while it launches, and behind every drone a flat gold wake with a pale
    upright core, so the stream reads from above and from the side. Scene frame = pose frame + 1."""
    out = []

    def wake(i, axis, half):
        def seg(f):
            p = to_world(f - 1, drone_local(i, f - 1))
            return p - axis * half, p + axis * half
        return seg
    for i in range(NDRONE):
        win = (LAUNCH[i] + 1.5, LAUNCH[i] + 1 + FLIGHT)
        out.append(dict(seg=wake(i, Y, 0.13), window=win, reach=1.0, fade=3.2, sparks=0.45, spark_size=1.2))
        out.append(dict(seg=wake(i, Z, 0.07), window=win, reach=1.0, fade=2.4, sparks=0, color=PALEFX))
    for s in (1, -1):
        def flare(f, s=s, R=0.30, ph=0.0):
            m = to_world(f - 1, polar(1.50, 22.5 * s, 0.2))
            a = 2 * pi * f / 1.5 + ph + s
            return m, m + (rdir(22.5 * s + 90) * cos(a) * 1.6 + Z * sin(a) * 0.6) * R
        out.append(dict(seg=flare, window=(2.5, 16.5), reach=1.0, fade=2.0, sparks=0.5, spark_size=1.0))
        out.append(dict(seg=lambda f, fl=flare: fl(f, R=0.16, ph=1.4), window=(2.5, 16.5), reach=1.0, fade=1.6, sparks=0, color=PALEFX))
    return out

def warm_bloom(path):
    """The kit's bloom, limited to very bright, strongly saturated warm pixels (drone wakes, bay flares): the stock one
    also blooms the sun's highlights on the white panels, and blooming the violet crystals washed the painted hull pale."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    sat = (mx - mn) / np.maximum(mx, 1e-3)
    warm = np.clip((a[..., 0:1] - a[..., 2:3]) / np.maximum(mx, 1e-3) / 0.5, 0, 1)   # gold wakes, not violet or cyan lights
    bright = a * np.clip((mx - 0.84) / 0.16, 0, 1) * np.clip((sat - 0.6) / 0.2, 0, 1) * warm
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.45), (16, 0.45), (40, 0.3)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = warm_bloom

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

SORTIE_R, SORTIE_Z = 1.90, 0.22   # where an idling drone hovers: radius from the axis, height over the rim plane

def idle_sortie(i, f):
    """Idle: how far drone i is from its parking place at pose frame f (hull coordinates). The first two drones of
    each front bay leave through their door one after the other, rise over the rim hoop, hover outside it with a
    small sideways drift and return; the third stays parked."""
    s, j = (1 if i % 2 == 0 else -1), i // 2
    if j > 1:
        return V((0, 0, 0))
    t0 = 15 + 4 * j
    u = curve([(0, 0, 's'), (t0, 0, 's'), (t0 + 8, 1, 's'), (t0 + 13, 1, 's'), (t0 + 21, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    deg = s * (22.5 + (-8.5, 8.5)[j])
    p0 = drone_path(i)[0]
    lift = curve([(0, 0, 's'), (0.25, 0, 's'), (0.7, 1, 's'), (1, 1, 's')], u)     # level through the door, then up
    hover = u * u * sin(2 * pi * (f - t0) / 10.0)
    p = polar(p0.to_2d().length + (SORTIE_R - p0.to_2d().length) * u, deg + s * 2.5 * hover, 0.08 + (SORTIE_Z - 0.08) * lift + 0.02 * hover)
    return p - p0

def idle(f):
    """Hover loop from and to the rest pose: a slow heavy bob with the disc rocking in a figure of eight, the crown
    making one full turn, a wave of light running round the rim crystals, the core pulsing, the thruster flames
    trimming, and once per loop the two front bays work: their doors drop (11-15), two drones from each glide out
    under the arch to hover just outside the rim and glide back in (15-40), and the doors close (40-45). The door
    panels sit deep in the shadowed back wall and hardly show from the game camera; the drones do."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    Rh = Rx(d(4.0) * sin(w)) @ Ry(d(3.0) * sin(2 * w))
    R3 = Rh.to_3x3()
    doors = curve([(0, 0, 's'), (11, 0, 's'), (15, 1, 's'), (40, 1, 's'), (45, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    puff = 0.5 - 0.5 * cos(2 * w)
    fk = {'hull': (Rh, (0, 0, 0.11 * sin(w))),
          'crown': (about(Rh, Rz(w)),)}
    fk.update(PARKED)
    for i in range(NDRONE):
        fk['drone.%d' % i] = (Matrix.Identity(4), R3 @ idle_sortie(i, f))
    for sfx in ('.L', '.R'):
        fk['door' + sfx] = (Matrix.Identity(4), R3 @ V((0, 0, -(DOOR_H + 0.02) * doors)))
    scales = {'core': 1 + 0.30 * sin(2 * w)}
    for i in range(NSEC):
        scales['gem.%d' % i] = 1 + 0.20 * osc(2 * w, 2 * pi * i / NSEC)
    for name, j, s in FLAMES:
        o = 1.3 * j + (0.0 if s > 0 else 2.1)
        fk[name] = (Ry(d(4.0) * osc(2 * w, o)), R3 @ V((-0.5 * FLAME_L * puff, 0, 0)))
        scales[name] = 1 + 0.30 * puff + 0.08 * osc(4 * w, o)
    return fk, planted, scales

UNIT = dict(
    slug='mothership_carrier',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/mothership_carrier_idle.png',
    describe='a huge hovering alien carrier saucer: a wide disc of white hull panels in ornate gold frames with eight gold spokes, glowing purple diamond crystals, open hangar bays with amber lights round the rim, four grey flight decks, a white and gold dome with a glowing cyan core, and dark thruster pods underneath',
    paint_style='pearl-white hull panels with fine panel lines in ornate polished gold frames and spokes, glowing violet diamond crystals and light strips, grey hangar decks with amber-lit bay doors, a glowing cyan core on the dome, grey thruster pods underneath.',
    build=build,
    materials=MATS,
    legs=[],
    frame=((0, 0, ZC + 0.22), 2.75),
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=GOLDFX, trails=fx_trails()),
)
run(UNIT, __file__)
