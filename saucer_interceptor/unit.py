"""Saucer Interceptor (saucer_interceptor, Cosmic Enclave). Run: ../kit/unit.sh saucer_interceptor nopaint stills

A small golden saucer drone, surfaces of revolution about the vertical axis through the hull bone: an upper disc
with four silver panels framed in purple between four golden spokes, a golden rim with twelve amber lights, a
panelled dome with an amber core, purple diamond crystals on panels, spokes and dome, a nose block with an intake
grille on the forward spoke, a gun under the rim on each side of the nose, two small rear thrusters and a dark
ribbed pod underneath (on its own bone: it turns). It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees

GOLD = L(0.95, 0.66, 0.15); GOLD_L = L(1.0, 0.84, 0.36); GOLD_D = L(0.70, 0.42, 0.08)
SILVER = L(0.87, 0.87, 0.89); SILVER_L = L(0.98, 0.98, 0.99); SILVER_D = L(0.79, 0.79, 0.84)
PURPLE = L(0.60, 0.30, 0.88); PURPLE_D = L(0.42, 0.20, 0.66)
GUNM = L(0.47, 0.47, 0.53); DARK = L(0.20, 0.19, 0.24); UNDER = L(0.50, 0.44, 0.52)
AMBER_G = L(1.0, 0.52, 0.04); ACORE = L(1.0, 0.82, 0.30); GEMC = L(0.56, 0.20, 0.95); GEML = L(0.78, 0.52, 1.0)
HULL, JOINT, GLOW, CORE, GEM, GEMHI = range(6)
MATS = [dict(name='Hull', rough=0.32, coat=0.5, metallic=0.4),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.4),
        dict(name='Glow', color=AMBER_G, emit=0.9, rough=0.25),
        dict(name='GlowCore', color=ACORE, emit=1.0, rough=0.25),
        dict(name='Gem', color=GEMC, emit=0.22, rough=0.15, coat=1.0),
        dict(name='GemCore', color=GEML, emit=0.3, rough=0.15, coat=1.0)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.5            # height of the rim plane above the ground
NLAMP = 16          # lamp positions round the rim; every fourth is a spoke and carries a crystal instead

def polar(r, deg, z):
    """World point at radius r, `deg` degrees from +X toward +Y, z above the rim plane."""
    return V((r * cos(radians(deg)), r * sin(radians(deg)), ZC + z))

def rdir(deg):
    return V((cos(radians(deg)), sin(radians(deg)), 0))

def rev(b, prof, bone_, color, n=64, mat=HULL, **kw):
    """Surface of revolution about the vertical axis from a profile [(radius, z above the rim plane)]."""
    kw.setdefault('caps', (False, False))
    b.tube([(0, 0, ZC + z) for r, z in prof], [r for r, z in prof], bone_, color, n=n, up=X, mat=mat, **kw)

def quad(co):
    """(radius, degrees from the nearest spoke, quadrant index, distance from that spoke's centre line)."""
    a = degrees(atan2(co.y, co.x))
    i = round(a / 90.0)
    r = hypot(co.x, co.y)
    da = a - 90.0 * i
    return r, da, i % 4, r * abs(sin(radians(da)))

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth; a ring round the whole saucer is wider
    than the atlas, so cut such charts into strips along face boundaries first (as flying_saucer does)."""
    from math import ceil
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

# ------------------------------------------------------------------ profiles
R_COL, R_PAN, R_EDGE = 0.70, 1.20, 1.42     # collar, outer end of the panels, rim

def ztop(r):
    if r <= R_PAN:
        u = max(0.0, (r - R_COL) / (R_PAN - R_COL))
        return 0.30 - 0.17 * u ** 1.3
    u = min(1.0, (r - R_PAN) / (R_EDGE - R_PAN))
    return 0.13 - 0.06 * u ** 1.5

def top_pt(r, deg, lift=0.0):
    """Point and outward normal on the upper disc."""
    dz = (ztop(r + 0.01) - ztop(r - 0.01)) / 0.02
    n = (rdir(deg) * -dz + Z).normalized()
    return polar(r, deg, ztop(r)) + n * lift, n

def zbot(r):
    u = min(1.0, max(0.0, (r - 0.36) / 1.02))
    return -0.36 + 0.19 * u ** 1.4

DOME_R, DOME_H, DOME_Z = 0.60, 0.36, 0.29

def dome_pt(a, deg, lift=0.0):
    """Point and outward normal on the dome, a = elevation angle on its ellipse in radians."""
    n = (rdir(deg) * (cos(a) / DOME_R) + Z * (sin(a) / DOME_H)).normalized()
    return polar(DOME_R * cos(a), deg, DOME_Z + DOME_H * sin(a)) + n * lift, n

# ------------------------------------------------------------------ colours
def gold(f):
    return mix(mix(GOLD_D, GOLD, min(1.0, 2 * f)), GOLD_L, 2 * f - 1)

def disc_col(t, th, co):
    """Upper disc: gold, with a silver panel in each quadrant, framed in purple and split into toned plates."""
    r, da, i, lat = quad(co)
    k = 0.11                                   # corner radius of the panels
    ds = (r - 0.765, 1.215 - r, radians(abs(da)) - 0.20)   # radial sides: they follow the mesh rings
    if min(ds) >= k:
        d = min(ds)
    else:
        d = k - sqrt(sum(max(0.0, k - x) ** 2 for x in ds))
    g = gold(0.45 + 0.35 * ss(0.75, 1.42, r) + 0.12 * sin(co.x * 9 + co.y * 5))
    if d < 0:
        return g
    half = 1 if da > 0 else 0
    tone = (0.75 if half else 0.35) if r < 0.96 else (0.25 if abs(abs(da) - 45) < 14 else 0.65 if half else 0.5)
    c = mix(SILVER_D, SILVER_L, 0.3 + 0.7 * tone)
    return mix(mix(PURPLE_D, PURPLE, 0.7), c, ss(0.062, 0.076, d))

def dome_col(t, th, co):
    """Dome: silver plates between four golden meridian bands, golden at the foot and round the core's seat."""
    r, da, i, lat = quad(co)
    z = co.z - ZC
    band = min(lat - 0.085, z - 0.335, 0.60 - z)
    if band < 0:
        return gold(0.5 + 0.3 * ss(0.3, 0.62, z))
    c = mix(SILVER_D, SILVER_L, 0.45 + 0.5 * (da > 0))
    return mix(mix(PURPLE_D, PURPLE, 0.6), c, ss(0.022, 0.032, band))

def under_col(t, th, co):
    r, da, i, lat = quad(co)
    c = mix(mix(UNDER, DARK, 0.35), mix(UNDER, GOLD_D, 0.35), ss(0.5, 1.4, r))
    return mix(c, PURPLE_D, ss(0.035, 0.0, abs(r - 0.86)) * 0.8)

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone, R=None):
    """A faceted purple diamond crystal lying on a surface: golden setting (on frame_bone), stone and bright core
    (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.3 * wd

    def pyr(k, top, color, mat, bn):
        w = wd * k
        sag = 0.5 * w * w / R if R else 0.004
        m = c - nrm * sag
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, sag + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    pyr(1.42, h * 0.35, lambda t, th_, co: mix(GOLD_L, GOLD_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL, frame_bone)
    pyr(1.0, h * 0.8, GEMC, GEM, bone_)
    pyr(0.5, h * 1.0, GEML, GEMHI, bone_)

# ------------------------------------------------------------------ hull
def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    bone('dome', (0, 0, ZC + DOME_Z), (0, 0, ZC + DOME_Z + 0.3), 'hull')
    bone('core', (0, 0, ZC + 0.62), (0, 0, ZC + 0.76), 'dome')
    # upper disc from the collar to the rim
    rs = [R_COL + (R_EDGE - R_COL) * i / 43 for i in range(44)]
    rev(b, [(r, ztop(r)) for r in rs], 'hull', disc_col, n=224)
    # rim: rounded golden band, a purple groove, a golden lip
    rev(b, [(1.415, 0.072), (1.445, 0.05), (1.45, -0.03), (1.43, -0.055)], 'hull',
        lambda t, th, co: gold(0.85 - 0.5 * ss(0.15, 1.0, t)), n=128)
    rev(b, [(1.43, -0.055), (1.40, -0.065), (1.40, -0.105), (1.425, -0.115)], 'hull',
        lambda t, th, co: mix(PURPLE, PURPLE_D, ss(0.0, 1.0, t)), n=128)
    rev(b, [(1.425, -0.115), (1.44, -0.13), (1.43, -0.16), (1.38, -0.175)], 'hull',
        lambda t, th, co: gold(0.6 - 0.4 * ss(0.2, 1.0, t)), n=128)
    # three golden spokes lying on the disc (the fourth is the nose block)
    for i in (1, 2, 3):
        deg = 90 * i
        rr = [0.70 + (1.41 - 0.70) * j / 9 for j in range(10)]
        pts = [top_pt(r, deg, 0.004)[0] for r in rr]
        b.tube(pts, [(0.125 + 0.045 * j / 9, 0.03) for j in range(10)], 'hull',
               lambda t, th, co: gold(0.62 + 0.3 * abs(sin(th)) - 0.25 * ss(0.8, 1.0, abs(cos(th)))), up=Z, e=4.0, n=12, capk=0.2)
        p, n = top_pt(1.25, deg, 0.034)
        gem(b, p, n, rdir(deg), 0.15, 0.08, 'hull', 'hull')
    # dome: golden collar ring with a purple foot, shell, seat and the amber core
    rev(b, [(0.635, 0.30), (0.655, 0.275), (0.73, 0.275), (0.76, 0.305), (0.73, 0.345), (0.655, 0.35), (0.62, 0.335)], 'hull',
        lambda t, th, co: gold(0.35 + 0.55 * ss(0.2, 0.75, t)), n=96)
    rev(b, [(0.62, 0.333), (0.60, 0.35), (0.585, 0.37)], 'hull', mix(PURPLE, PURPLE_D, 0.3), n=96)
    A1 = 1.20
    rev(b, [(DOME_R * cos(A1 * j / 15), DOME_Z + DOME_H * sin(A1 * j / 15)) for j in range(16)], 'dome', dome_col, n=128)
    rev(b, [(0.215, 0.615), (0.265, 0.632), (0.262, 0.662), (0.20, 0.682)], 'dome',
        lambda t, th, co: gold(0.4 + 0.5 * ss(0.1, 0.8, t)), n=32)
    rev(b, [(0.20, 0.672), (0.19, 0.70), (0.13, 0.735)], 'core', AMBER_G, n=24, mat=GLOW, caps=(False, True), capk=0.06)
    rev(b, [(0.13, 0.734), (0.085, 0.752)], 'core', ACORE, n=20, mat=CORE, caps=(False, True), capk=0.12)
    # crystals: one on each panel (own bone: they pulse), three on the dome; the fourth dome plate has a vent
    for i in range(4):
        deg = 45 + 90 * i
        p, n = top_pt(0.99, deg, 0.004)
        bone('gem.%d' % i, p - n * 0.02, p + n * 0.10, 'hull')
        gem(b, p, n, rdir(deg + 90), 0.17, 0.095, 'gem.%d' % i, 'hull')
        if i != 2:
            p, n = dome_pt(0.50, deg, 0.002)
            gem(b, p, n, Z, 0.12, 0.07, 'dome', 'dome', R=0.6)
    p, n = dome_pt(0.42, 225, 0.0)
    tn = rdir(315)
    b.tube([p - n * 0.05, p + n * 0.012], [(0.135, 0.085), (0.125, 0.075)], 'dome', gold(0.45), up=Z, e=5, n=14, capk=0.0)
    b.tube([p + n * 0.010, p + n * 0.016], [(0.105, 0.058), (0.105, 0.058)], 'dome', DARK, up=Z, e=5, n=12, mat=JOINT, capk=0.0)
    for j in range(4):
        c = p + n * 0.02 + Z * (-0.042 + 0.028 * j)
        b.tube([c - tn * 0.095, c + tn * 0.095], [(0.012, 0.009)] * 2, 'dome', GUNM, up=Z, e=4, n=6, mat=JOINT)
    # underside bowl
    rs = [1.38 - (1.38 - 0.34) * j / 11 for j in range(12)]
    rev(b, [(r, zbot(r) + 0.01 * (j == 0)) for j, r in enumerate(rs)], 'hull', under_col, n=96)

def build_lamps(b):
    """Twelve amber lights on the golden rim, three per quadrant, each on its own bone (they blink)."""
    for i in range(NLAMP):
        if i % 4 == 0:
            continue
        deg = 360.0 * i / NLAMP
        p, n = top_pt(1.325, deg, 0.0)
        name = 'lamp.%d' % i
        bone(name, p - n * 0.02, p + n * 0.08, 'hull')
        tn = rdir(deg + 90)
        b.blob(p + n * 0.002, n * 0.018, 0.068, 0.068, 'hull', gold(0.2), up=tn, n=12, k=6)
        b.blob(p + n * 0.012, n * 0.032, 0.054, 0.054, name, AMBER_G, up=tn, n=12, k=7, mat=GLOW)
        b.blob(p + n * 0.03, n * 0.018, 0.026, 0.026, name, ACORE, up=tn, n=8, k=5, mat=CORE)

def build_nose(b):
    """The forward spoke: a golden block widening to a chamfered snout with a dark intake grille, and a crystal."""
    xs = [0.72, 0.95, 1.20, 1.40, 1.52, 1.60]
    zs = [0.285, 0.205, 0.115, 0.045, 0.015, 0.0]
    rad = [(0.17, 0.03), (0.22, 0.05), (0.29, 0.085), (0.335, 0.115), (0.335, 0.12), (0.30, 0.108)]
    b.tube([(x, 0, ZC + z) for x, z in zip(xs, zs)], rad, 'hull',
           lambda t, th, co: gold(0.55 + 0.35 * max(0.0, sin(th)) - 0.3 * ss(0.75, 1.0, abs(cos(th))) - 0.15 * ss(0.9, 1.0, t)),
           up=Z, e=5.0, n=20, capk=0.0)
    b.tube([(1.595, 0, ZC), (1.612, 0, ZC)], [(0.235, 0.06), (0.235, 0.06)], 'hull', DARK, up=Z, e=6, n=16, mat=JOINT, capk=0.0)
    for j in range(9):
        y = -0.20 + 0.05 * j
        b.tube([(1.618, y, ZC - 0.052), (1.618, y, ZC + 0.052)], [(0.009, 0.011)] * 2, 'hull', GUNM, up=X, e=4, n=6, mat=JOINT)
    gem(b, (1.13, 0, ZC + 0.232), (0.36, 0, 1), X, 0.19, 0.105, 'hull', 'hull')

def build_pod(b):
    """Underside: a ribbed drum that turns, with a small amber lens."""
    bone('pod', (0, 0, ZC - 0.34), (0, 0, ZC - 0.52), 'hull')
    rev(b, [(0.36, -0.33), (0.35, -0.35), (0.33, -0.445), (0.27, -0.475)], 'pod',
        lambda t, th, co: mix(mix(GUNM, DARK, 0.25 + 0.5 * (sin(th * 12) > 0.3)), GOLD_D, ss(0.60, 0.68, t) * ss(0.92, 0.84, t)),
        n=72, mat=JOINT, k=9, mod=lambda t, th: 1 + 0.035 * (sin(th * 12) > 0.3))
    rev(b, [(0.27, -0.472), (0.15, -0.492)], 'pod', mix(GUNM, DARK, 0.6), n=32, mat=JOINT)
    b.blob((0, 0, ZC - 0.49), Z * 0.035, 0.15, 0.15, 'pod', AMBER_G, up=X, n=16, k=6, mat=GLOW)

GUN_Y, GUN_Z = 0.66, -0.215
MUZZLE = V((1.69, GUN_Y, ZC + GUN_Z))
THR = 23.0                        # the rear thrusters sit this many degrees either side of the tail

def build_side(b, s):
    """One side: a gun under the rim beside the nose, and a rear thruster with its flame."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = V((1.02, GUN_Y, ZC + GUN_Z))
    gn = 'gun' + sfx
    bone(gn, g, g + X * 0.4, 'hull', s)
    b.tube([g + Z * 0.14 - X * 0.08, g - X * 0.08], [(0.07, 0.11), (0.06, 0.10)], 'hull', mix(GUNM, GOLD_D, 0.4), up=X, e=4, n=10, mat=JOINT)
    b.tube([g - X * 0.22, g - X * 0.19, g + X * 0.10, g + X * 0.13], [(0.06, 0.06), (0.078, 0.078), (0.078, 0.078), (0.06, 0.06)], gn,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.6), GOLD, ss(0.66, 0.72, t) * ss(0.9, 0.84, t)), e=4, n=14, capk=0.2, mat=JOINT)
    b.tube([g + X * 0.12, g + X * 0.56], [0.047, 0.043], gn, mix(GUNM, SILVER_D, 0.25), n=12, mat=JOINT)
    b.tube([g + X * 0.50, g + X * 0.525, g + X * 0.645, g + X * 0.67], [0.05, 0.066, 0.066, 0.05], gn,
           lambda t, th, co: mix(GUNM, DARK, 0.6 * (sin(t * pi * 5) ** 2 > 0.5)), n=12, mat=JOINT, capk=0.1)
    b.blob(g + X * 0.672, X * 0.012, 0.032, 0.032, gn, DARK, n=8, k=4, mat=JOINT)
    # rear thruster: a short nozzle through the rim, glowing inside, with a small flame that grows in flight
    c = polar(1.33, 180 - THR, -0.01)
    b.tube([c + X * 0.10, c - X * 0.10, c - X * 0.16, c - X * 0.19], [0.105, 0.105, 0.12, 0.10], 'hull',
           lambda t, th, co: mix(mix(GUNM, SILVER_D, 0.3), GOLD_D, ss(0.55, 0.62, t) * ss(0.8, 0.74, t)), up=Z, n=16, mat=JOINT, capk=0.0)
    b.blob(c - X * 0.185, X * 0.02, 0.085, 0.085, 'hull', AMBER_G, up=Z, n=12, k=5, mat=GLOW)
    fl = 'flame' + sfx
    bone(fl, c - X * 0.18, c - X * 0.36, 'hull', s)
    b.tube([c - X * 0.18, c - X * 0.23, c - X * 0.29, c - X * 0.36], [0.075, 0.088, 0.062, 0.008], fl, AMBER_G,
           up=Z, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([c - X * 0.18, c - X * 0.22, c - X * 0.26, c - X * 0.30], [0.042, 0.05, 0.034, 0.005], fl, ACORE,
           up=Z, n=10, k=7, mat=CORE, capk=1.0)
    b.side = 1

def build(b):
    build_hull(b)
    build_lamps(b)
    build_nose(b)
    build_pod(b)
    for s in (1, -1):
        build_side(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
HH = V((0, 0, ZC))
LAMPS = [i for i in range(NLAMP) if i % 4]

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def walk(f):
    """Full-speed flight in place: nose tilted into the motion, a quick bob and a small roll wobble, the pod
    turning a quarter turn per loop (three of its twelve ribs), the rim lights running in a chase, the thruster
    flames long and flickering."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(3.0) * sin(2 * w + 0.6)) @ Ry(d(9.0 + 1.5 * cos(2 * w)))
    fk = {
        'hull': (Rh, (0.035 * sin(2 * w - 0.8), 0.02 * sin(w), 0.06 * sin(2 * w))),
        'pod': (about(Rh, Rz(2 * pi * 3 / 12 * f / NFRAMES)),),
    }
    scales = {'core': 1 + 0.14 * sin(2 * w)}
    for i in range(4):
        scales['gem.%d' % i] = 1 + 0.2 * sin(2 * w - pi * i / 2)
    for i in LAMPS:
        scales['lamp.%d' % i] = 1.15 + 0.3 * sin(3 * w - 2 * pi * i / NLAMP * 2)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (about(Rh, Ry(d(-4 + 3 * sin(4 * w + o)))),)
        fk['gun' + sfx] = (about(Rh, Ry(d(1.2) * sin(4 * w - 0.9 + o))),)
        scales['flame' + sfx] = 2.3 + 0.4 * sin(6 * w + o) + 0.25 * sin(10 * w + 2 * o)
    return fk, planted, scales

IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: a slow bob and a wobble that rolls and nods the disc, the dome
    turning to one side and back as if scanning, the pod making one whole turn, the rim lights running in a chase,
    core and crystals pulsing, the thruster flames short and puffing, the guns trimming."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    Rh = Rx(d(7.0) * sin(w)) @ Ry(d(5.0) * sin(2 * w))
    Rd = Rz(d(28.0) * sin(w))
    fk = {
        'hull': (Rh, (0, 0, 0.15 * sin(w))),
        'dome': (about(Rh, Rd),),
        'pod': (about(Rh, Rz(2 * pi * f / IDLE_FRAMES)),),
    }
    scales = {'core': 1 + 0.35 * sin(2 * w) ** 2}
    for i in range(4):
        scales['gem.%d' % i] = 1 + 0.22 * osc(2 * w, pi * i / 2)
    for i in LAMPS:
        scales['lamp.%d' % i] = 1 + 0.28 * osc(3 * w, 2 * pi * i / NLAMP * 2)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (about(Rh, Ry(d(4.0) * osc(2 * w, o))),)
        fk['gun' + sfx] = (about(Rh, Rz(s * d(5.0) * (0.5 - 0.5 * cos(2 * w))) @ Ry(d(3.0) * osc(2 * w, 0.9 + o))),)
        scales['flame' + sfx] = 1 + 0.45 * (0.5 - 0.5 * cos(4 * w)) + 0.12 * osc(6 * w, o)
    return fk, planted, scales

FIRE = {1: 6.0, -1: 9.0}          # pose frame at which each gun fires (left, right)
BOLT_V, BOLT_LIFE = 0.62, 7.0     # bolt speed in units per frame and frames of flight

def hull_state(f):
    """Attack pose at frame f: hull rotation and offset."""
    d = radians
    pitch = curve([(0, 0, 's'), (3.5, -6.0, 's'), (5.5, 4.5, 'i'), (7.5, 2.5, 's'), (9, 4.5, 's'), (11, 2.5, 's'),
                   (17, -1.0, 's'), (ATTACK_FRAMES, 0, 's')], f)
    x = curve([(0, 0, 's'), (3.5, -0.13, 's'), (5.5, 0.12, 'i'), (7.5, 0.05, 's'), (9, 0.08, 's'), (11, 0.0, 's'),
               (17, -0.03, 's'), (ATTACK_FRAMES, 0, 's')], f)
    z = curve([(0, 0, 's'), (3.5, 0.06, 's'), (5.5, -0.05, 'i'), (12, -0.03, 's'), (18, 0.015, 's'), (ATTACK_FRAMES, 0, 's')], f)
    roll = curve([(0, 0, 's'), (5.5, 0, 's'), (6.5, -2.2, 'o'), (8.5, 0, 's'), (9.5, 2.2, 'o'), (12, 0, 's')], f)
    return Rx(d(roll)) @ Ry(d(pitch)), V((x, 0, z))

def recoil(f, s):
    f0 = FIRE[s]
    return curve([(f0 - 0.5, 0, 's'), (f0 + 0.7, 1, 'o'), (f0 + 5, 0, 's')], f)

def muzzle(f, s):
    """World position of a gun's muzzle and the direction it fires in, at pose frame f."""
    Rh, off = hull_state(f)
    R3 = Rh.to_3x3()
    return HH + off + R3 @ (V((MUZZLE.x, MUZZLE.y * s, MUZZLE.z)) - HH), (R3 @ X).normalized()

def attack(f):
    """Interceptor Beam: the saucer rears back with its nose up (0-3.5), snaps forward and down (3.5-5.5), fires
    the left gun at 6 and the right at 9, each kicking back in its mount and rocking the hull, then levels out
    into the rest pose at 24. The core and the lights flare with the shots."""
    Rh, off = hull_state(f)
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    charge = c([(5, 1, 's'), (11, 1, 's'), (18, 0, 's')])
    fk = {'hull': (Rh, off)}
    scales = {'core': 1 + 0.4 * charge}
    for i in range(4):
        scales['gem.%d' % i] = 1 + 0.35 * charge
    for i in LAMPS:
        near = 1.0 if i in (1, 2, 14, 15) else 0.5       # the lights beside the nose flare most
        scales['lamp.%d' % i] = 1 + 0.3 * charge * near
    for s, sfx in ((1, '.L'), (-1, '.R')):
        k = recoil(f, s)
        fk['gun' + sfx] = (about(Rh, Ry(radians(-3.0) * k)), Rh.to_3x3() @ (X * (-0.16 * k)))
        scales['flame' + sfx] = 1 + 1.2 * c([(3.5, 0, 's'), (5.5, 1, 's'), (9, 0.6, 's'), (14, 0, 's')])
    return fk, planted, scales

def fx_trails():
    """Per gun: a muzzle flash that spins up as it fires, and a short amber bolt flying straight ahead: two
    crossed ribbons swept by a short segment across the line of fire, with a pale core. Scene frame = pose + 1."""
    out = []
    for s in (1, -1):
        f0 = FIRE[s] + 1
        M0, D0 = muzzle(FIRE[s], s)
        side = D0.cross(Z).normalized()
        upv = side.cross(D0).normalized()

        def bolt(axis, w, M0=M0, D0=D0, f0=f0):
            def seg(f):
                p = M0 + D0 * (0.05 + BOLT_V * (f - f0))
                return p - axis * w, p + axis * w
            return seg
        win = (f0, f0 + BOLT_LIFE)
        out.append(dict(seg=bolt(side, 0.15), window=win, reach=1.0, fade=4.0, sparks=0))
        out.append(dict(seg=bolt(upv, 0.15), window=win, reach=1.0, fade=4.0, sparks=0))
        out.append(dict(seg=bolt(side, 0.065), window=win, reach=1.0, fade=4.5, sparks=0, color=ACORE))
        out.append(dict(seg=bolt(upv, 0.065), window=win, reach=1.0, fade=4.5, sparks=0, color=ACORE))

        def flash(f, R=0.30, ph=0.0, s=s, side=side, upv=upv):
            M, D = muzzle(f - 1, s)
            a = 2 * pi * f / 1.5 + ph
            return M + D * 0.02, M + D * (0.03 + 0.5 * R) + (side * cos(a) + upv * sin(a)) * R
        out.append(dict(seg=flash, window=(f0 - 0.75, f0 + 2.25), reach=1.0, fade=2.0, sparks=0.3, spark_size=1.2))
        out.append(dict(seg=lambda f, fl=flash: fl(f, R=0.15, ph=1.3), window=(f0 - 0.75, f0 + 2.25), reach=1.0, fade=1.6,
                        sparks=0, color=ACORE))
    return out

def amber_bloom(path):
    """The kit's bloom, limited to very bright saturated amber pixels (the bolts, flashes and lights): the stock
    one also blooms the sun's highlights on the pale gold and silver hull."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.86) / 0.14, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.5) / 0.25, 0, 1)
    bright = bright * (a[:, :, 0:1] > a[:, :, 2:3] * 1.3)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = amber_bloom

UNIT = dict(
    slug='saucer_interceptor',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/saucer_interceptor_idle.png',
    describe='a small golden flying saucer drone: a flat golden disc with four silver-white panels framed in purple, a low dome with a glowing amber core, purple diamond crystals, small amber rim lights, a nose intake grille and two small guns under the front rim',
    paint_style='warm polished gold hull, spokes and rim, silver-white plates with fine panel lines framed in violet-purple, faceted purple diamond crystals in gold settings, glowing amber core and rim lights, gunmetal guns, grille and underside pod.',
    build=build,
    materials=MATS,
    frame=((0.05, 0, ZC + 0.05), 2.9),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=4.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=AMBER_G, trails=fx_trails()),
)
run(UNIT, __file__)
