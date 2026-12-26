"""Prismatic Saucer (prismatic_saucer, Cosmic Enclave). Run: ../kit/unit.sh prismatic_saucer nopaint stills clip=Walk clip=Attack

An open, hovering warship built round a big faceted crystal: three concentric rings (the two inner ones turn, in
opposite senses, four identical quarters each), four swept armour crescents round the rim (the front pair ends in
forward prongs, the rear pair in rearward ones), four claws that arch from the rim over the rings to the crystal,
diamond crystals on every plate, four thruster pods, two rear nozzles and two guns under the nose.
The Prismatic Beam leaves the crystal's lower point. It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
from math import hypot, degrees

SILVER = L(0.62, 0.65, 0.74); SILVER_L = L(0.82, 0.85, 0.92); SILVER_D = L(0.34, 0.38, 0.52)
PURPLE = L(0.44, 0.21, 0.70); PURPLE_D = L(0.27, 0.13, 0.46); PURPLE_L = L(0.60, 0.38, 0.86)
GUNM = L(0.30, 0.31, 0.37); DARK = L(0.12, 0.11, 0.16)
VIOLET = L(0.58, 0.20, 0.95); VCORE = L(0.88, 0.66, 1.0); PINK = L(0.80, 0.40, 0.97); VBLUE = L(0.42, 0.34, 0.98)
HULL, JOINT, GLOW, CORE, CRYSTAL = range(5)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.15),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=L(0.44, 0.19, 0.78), emit=0.35, rough=0.25),      # dimmed for the paint pass: flat neon beside the atlas
        dict(name='GlowCore', color=L(0.72, 0.52, 0.95), emit=0.5, rough=0.25),
        dict(name='Crystal', emit=0.35, rough=0.12, coat=1.0)]     # vertex-coloured facets that also glow
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.9            # height of the ring plane; the crystal's lower point hovers about 1.25 above the ground

def polar(r, deg, z=0.0):
    """World point at radius r, `deg` degrees from +X toward +Y, z above the ring plane."""
    return V((r * cos(radians(deg)), r * sin(radians(deg)), ZC + z))

def rdir(deg):
    return V((cos(radians(deg)), sin(radians(deg)), 0))

def ky(keys, u):
    """Piecewise-linear value of [(u, value or tuple)] at u."""
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            if isinstance(v0, tuple):
                return tuple(a + (b_ - a) * f for a, b_ in zip(v0, v1))
            return v0 + (v1 - v0) * f
    return keys[-1][1]

def rev(b, prof, bone_, color, n=32, mat=HULL, **kw):
    """Surface of revolution about the vertical axis from a profile [(radius, z above the ring plane)], z monotonic."""
    kw.setdefault('caps', (False, False))
    b.tube([(0, 0, ZC + z) for r, z in prof], [r for r, z in prof], bone_, color, n=n, up=X, mat=mat, **kw)

def arc(b, r, z, a0, a1, radii, bone_, color, steps=12, **kw):
    """Tube along a circular arc from a0 to a1 degrees; r, z and radii may be functions of u = 0..1."""
    g = lambda v, u: v(u) if callable(v) else v
    us = [i / steps for i in range(steps + 1)]
    b.tube([polar(g(r, u), a0 + (a1 - a0) * u, g(z, u)) for u in us], [g(radii, u) for u in us], bone_, color, up=Z, **kw)

def metal(top=SILVER_L, side=SILVER_D, under=None, inner=None):
    """Colour of a boxy bar by the angle round its section: bright top, darker flanks, dark underside."""
    under = mix(GUNM, PURPLE_D, 0.4) if under is None else under
    def f(t, th, co):
        s, c = sin(th), cos(th)
        col = mix(side, top, ss(0.2, 0.75, s))
        if inner is not None:
            col = mix(col, inner, ss(0.35, 0.8, -c) * ss(0.95, 0.5, s))
        return mix(col, under, ss(-0.1, -0.6, s))
    return f

def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone, frame=SILVER, hk=1.6):
    """A faceted diamond crystal lying on a surface: bevelled setting (on frame_bone), glowing stone and bright
    core (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.25 * wd * hk

    def pyr(k, top, color, mat, bn):
        w = wd * k
        m = c - nrm * 0.004
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, 0.004 + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    pyr(1.28, h * 0.35, lambda t, th_, co: mix(mix(frame, SILVER_L, 0.6), mix(frame, SILVER_D, 0.7), ss(0.25, 0.9, abs(2 * t - 1))), HULL, frame_bone)
    pyr(1.0, h * 0.8, VIOLET, GLOW, bone_)
    pyr(0.42, h * 1.0, VCORE, CORE, bone_)

def block(b, c, axis, ln, wd, ht, bone_, color, up=Z):
    """A bevelled box (clamp, mount) centred on c, `ln` half-long along axis."""
    c, axis = V(c), V(axis).normalized()
    b.tube([c - axis * ln, c - axis * ln * 0.8, c + axis * ln * 0.8, c + axis * ln], [(wd * 0.8, ht * 0.8), (wd, ht), (wd, ht), (wd * 0.8, ht * 0.8)],
           bone_, color, up=up, e=5, n=12, capk=0.1)

# ------------------------------------------------------------------ crystal and rings
R_OUT, R_MID, R_IN, R_COL = 1.17, 0.90, 0.67, 0.47
Z_MID, Z_IN, Z_COL = 0.03, 0.07, 0.12
CR_GIRDLE, CR_TOP, CR_BOT = 0.08, 0.68, -0.66     # the crystal's girdle (its bone's head), table and lower point

def crystal_col(t, th, co):
    """Facet look on a smooth mesh: the eight edges alternate pale and deep, paler toward the table and the points."""
    j = round(th / (pi / 4)) % 2
    z = co.z - ZC
    c = mix(VIOLET, VBLUE, 0.15) if j else PINK
    c = mix(c, VCORE, 0.35 * ss(0.40, 0.68, z))
    return mix(c, VBLUE, 0.5 * ss(-0.15, -0.6, z))

def build_core(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    bone('crystal', (0, 0, ZC + CR_GIRDLE), (0, 0, ZC + CR_GIRDLE + 0.3), 'hull')
    bone('ring', (0, 0, ZC + Z_MID), (0, 0, ZC + Z_MID + 0.2), 'hull')
    bone('cage', (0, 0, ZC + Z_IN), (0, 0, ZC + Z_IN + 0.2), 'hull')
    # the crystal: an octagonal bipyramid with a table
    rev(b, [(0.015, CR_BOT), (0.26, -0.20), (0.38, 0.05), (0.34, 0.30), (0.18, 0.55), (0.035, CR_TOP)], 'crystal', crystal_col, n=8,
        mat=CRYSTAL, caps=(True, True), capk=0.25)
    for fc in b.charts[-1][2]:
        fc.smooth = False          # real facets
    # glowing seat inside the collar, collar ring with four clamps, lower collar
    rev(b, [(0.455, 0.075), (0.34, 0.10)], 'hull', VIOLET, n=32, mat=GLOW)
    for q in range(4):
        a0 = 45 + 90 * q
        arc(b, R_COL, Z_COL, a0, a0 + 90, (0.062, 0.055), 'hull', metal(inner=PURPLE), e=4, n=10, caps=(False, False))
        arc(b, 0.335, -0.17, a0, a0 + 90, (0.04, 0.04), 'hull', metal(SILVER, GUNM), e=4, n=8, caps=(False, False), mat=JOINT)
        u = rdir(a0)
        block(b, polar(R_COL - 0.03, a0, Z_COL + 0.035), u, 0.12, 0.075, 0.065, 'hull', metal(SILVER_L, SILVER))
        # spoke from the lower collar out to the outer ring, with a post up to the collar
        b.tube([polar(0.33, a0, -0.17), polar(0.62, a0, -0.10), polar(R_OUT, a0, -0.05)], [(0.05, 0.035), (0.045, 0.03), (0.055, 0.035)], 'hull',
               metal(SILVER, SILVER_D), up=Z, e=4, n=8, mat=JOINT)
        b.tube([polar(0.37, a0, -0.17), polar(0.46, a0, Z_COL)], [(0.035, 0.03), (0.035, 0.03)], 'hull', mix(SILVER_D, GUNM, 0.4), up=u, e=4, n=8, mat=JOINT)
    # outer structural ring: silver on top, purple inside
    for q in range(4):
        arc(b, R_OUT, 0.0, 90 * q, 90 * q + 90, (0.115, 0.095), 'hull', metal(inner=PURPLE), e=4, n=12, steps=14, caps=(False, False))
        arc(b, R_OUT - 0.118, 0.0, 90 * q, 90 * q + 90, (0.012, 0.03), 'hull', VIOLET, e=3, n=6, steps=14, caps=(False, False), mat=GLOW)
    # middle ring (turns) with four crystal blocks; inner ring (turns the other way) with four clamps
    for q in range(4):
        a0 = 45 + 90 * q
        arc(b, R_MID, Z_MID, a0, a0 + 90, (0.066, 0.055), 'ring', metal(inner=PURPLE_L), e=4, n=10, steps=14, caps=(False, False))
        p, u = polar(R_MID, a0, Z_MID + 0.02), rdir(a0)
        block(b, p, rdir(a0 + 90), 0.14, 0.11, 0.075, 'ring', metal(SILVER_L, SILVER))
        gem(b, p + Z * 0.077, Z, rdir(a0 + 90), 0.115, 0.075, 'ring', 'ring')
        a1 = 90 * q
        arc(b, R_IN, Z_IN, a1, a1 + 90, (0.055, 0.048), 'cage', metal(SILVER, SILVER_D, inner=PURPLE), e=4, n=10, caps=(False, False))
        block(b, polar(R_IN, a1, Z_IN + 0.012), rdir(a1 + 90), 0.095, 0.08, 0.065, 'cage', metal(SILVER_L, SILVER_D))

# ------------------------------------------------------------------ armour crescents
B_SH = 86.0          # the shoulder end of a crescent, degrees from the nose (front) or from the tail (rear)
B_W = [(0.0, 0.15), (0.14, 0.31), (0.5, 0.32), (0.78, 0.21), (1.0, 0.02)]

def crescent(b, front, s):
    """One armour crescent of the left side (mirrored by b.side): from its broad shoulder beside the side claw it
    follows the rim and leaves it as a pointed prong, forward (front) or rearward."""
    b.side = s
    sfx = ('.F' if front else '.B') + ('.L' if s > 0 else '.R')
    a_tip = 13.0 if front else 15.0
    ang = lambda u: (B_SH - (B_SH - a_tip) * u) if front else 180 - (B_SH - (B_SH - a_tip) * u)
    rad = lambda u: 1.50 + 0.05 * sin(pi * u) + (0.24 if front else 0.20) * u ** 3
    zc = lambda u: 0.10 - 0.08 * u * u
    wid = lambda u: ky(B_W, u)
    thk = lambda u: 0.15 - 0.10 * u
    N = 30
    us = [i / N for i in range(N + 1)]
    name = 'blade' + sfx
    bone(name, polar(1.35, ang(0), 0.08), polar(1.50, ang(0.5), 0.08), 'hull', s)

    def col(t, th, co):
        sn, c = sin(th), cos(th)
        panel = 0.25 if t < 0.24 else 0.85 if t < 0.52 else 0.45 if t < 0.76 else 0.95
        top = mix(SILVER, SILVER_L, panel)
        line = max(ss(0.012, 0.004, abs(t - 0.24)), ss(0.012, 0.004, abs(t - 0.52)), ss(0.012, 0.004, abs(t - 0.76)))
        top = mix(top, SILVER_D, 0.8 * line)
        top = mix(top, PURPLE, ss(0.86, 0.95, abs(c)))                    # purple lip along both edges
        return mix(top, mix(GUNM, PURPLE_D, 0.5), ss(0.05, -0.35, sn))    # underside
    b.tube([polar(rad(u), ang(u), zc(u)) for u in us], [(wid(u), thk(u)) for u in us], name, col, up=Z, e=3.5, n=20, bend=-0.42, capk=0.4)
    # broad purple band along the inner part of the plate, and a thin one near the outer edge
    for k, w, c0 in ((-0.50, 0.26, PURPLE), (0.66, 0.08, PURPLE)):
        sgn = 1 if front else -1     # the tube's `side` axis points inward on the front crescents
        pts = [polar(rad(u) + k * wid(u), ang(u), zc(u) + thk(u) * (1 - abs(k) ** 3.5) ** (1 / 3.5) - 0.42 * wid(u) * abs(k) ** 3.5 + 0.006) for u in us[1:-1]]
        b.tube(pts, [(max(0.004, w * wid(u)), 0.016) for u in us[1:-1]], name,
               lambda t, th, co, c0=c0: mix(c0, PURPLE_D, ss(0.5, 0.98, abs(cos(th)))), up=Z, e=3.0, n=8, capk=0.3)
    # crystal block in the middle
    u = 0.46
    p = polar(rad(u) + 0.05, ang(u), zc(u) + thk(u) + 0.012)
    tn = rdir(ang(u) + 90)
    gb = 'bgem' + sfx
    bone(gb, p - Z * 0.02, p + Z * 0.10, name, s)
    block(b, p, tn, 0.22, 0.15, 0.06, name, metal(SILVER_L, SILVER))
    gem(b, p + Z * 0.062, Z, tn, 0.18, 0.10, gb, name)
    b.side = 1

# ------------------------------------------------------------------ claws
CLAW = {'F': 0.0, 'L': 90.0, 'B': 180.0, 'R': -90.0}
C_HINGE = (1.20, 0.22)          # radius and height of a claw's hinge
C_TIP = (0.46, 0.30)            # its tip at rest
SWIRL = 30.0                    # degrees the horn's tip leads its shoulder: all four the same way, a pinwheel

def claw(b, key):
    """A claw: a shield-shaped shoulder plate with a big diamond on the rim, and a horn that arches from it over
    the rings and points at the crystal. Hinged at the shoulder so it can open like a petal."""
    d = CLAW[key]
    name = 'claw.' + key
    u, tn = rdir(d), rdir(d + 90)
    P = lambda r, z: polar(r, d + SWIRL * ss(1.25, C_TIP[0], r) ** 1.3, z)
    bone(name, P(*C_HINGE), P(0.85, 0.45), 'hull')
    under = mix(GUNM, PURPLE_D, 0.5)
    # shoulder plate, drooping over the rim
    rs = [1.02, 1.12, 1.30, 1.48, 1.62, 1.70]
    wd = [0.06, 0.19, 0.33, 0.25, 0.11, 0.03]
    zs = [0.20, 0.24, 0.26, 0.22, 0.13, 0.07]
    b.tube([P(r, z) for r, z in zip(rs, zs)], [(w, 0.06 + 0.04 * (w / 0.33)) for w in wd], name,
           lambda t, th, co: mix(mix(mix(SILVER, SILVER_L, ss(0.2, 0.9, sin(th))), PURPLE, ss(0.88, 0.96, abs(cos(th)))),
                                 under, ss(0.0, -0.4, sin(th))), up=Z, e=2.6, n=16, k=14, capk=0.5)
    # horn
    hp = [P(1.24, 0.28), P(1.06, 0.42), P(0.86, 0.49), P(0.68, 0.46), P(0.55, 0.38), P(*C_TIP)]
    hr = [(0.23, 0.075), (0.215, 0.08), (0.17, 0.075), (0.115, 0.06), (0.06, 0.04), (0.006, 0.006)]
    b.tube(hp, hr, name, lambda t, th, co: mix(mix(mix(SILVER, SILVER_L, ss(-0.1, 0.9, sin(th))), PURPLE, 0.9 * ss(0.3, 0.75, -cos(th)) * ss(0.95, 0.6, t) * ss(0.9, 0.3, sin(th))),
                                               mix(SILVER_D, PURPLE_D, 0.6), ss(-0.1, -0.6, sin(th))), up=Z, e=3.4, n=16, k=18, capk=0.6)
    # the big diamond
    g = 'cgem.' + key
    p = P(1.32, 0.26 + 0.112)
    bone(g, p - Z * 0.02, p + Z * 0.10, name)
    gem(b, p, (u * 0.12 + Z).normalized(), u, 0.21, 0.135, g, name, hk=2.2)

# ------------------------------------------------------------------ underside
POD_R, POD_A = 0.98, 45.0
NOZ_P = V((-1.30, 0.34, ZC - 0.21))      # a rear nozzle (left one)
GUN_P = V((0.86, 0.36, ZC - 0.23))       # a gun's pivot (left one)

def build_under(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    for a in (POD_A, 180 - POD_A):
        c = polar(POD_R, a, 0)
        b.tube([c - Z * 0.02, c - Z * 0.10, c - Z * 0.27, c - Z * 0.30], [0.19, 0.185, 0.165, 0.13], 'hull',
               lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.55), PURPLE, ss(0.40, 0.48, t) * ss(0.76, 0.68, t)), up=X, n=18, capk=0.0)
        b.tube([c - Z * 0.30, c - Z * 0.325], [0.13, 0.11], 'hull', DARK, up=X, n=14, mat=JOINT, capk=0.0)
        b.blob(c - Z * 0.325, Z * 0.03, 0.10, 0.10, 'hull', VIOLET, up=X, n=12, k=6, mat=GLOW)
    # rear nozzle with its flame (a short stub at rest; the Walk clip stretches it)
    n0 = NOZ_P
    b.tube([n0 + X * 0.30, n0 + X * 0.22, n0 - X * 0.06, n0 - X * 0.09], [0.08, 0.125, 0.14, 0.115], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.5), PURPLE, ss(0.30, 0.38, t) * ss(0.62, 0.54, t)), n=14, capk=0.1)
    b.tube([n0 + X * 0.2, n0 + X * 0.2 + Z * 0.20], [(0.05, 0.07), (0.05, 0.07)], 'hull', GUNM, up=X, e=4, n=8, mat=JOINT)
    b.blob(n0 - X * 0.085, X * 0.02, 0.105, 0.105, 'hull', VIOLET, n=10, k=5, mat=GLOW)
    fl = 'flame' + sfx
    bone(fl, n0 - X * 0.08, n0 - X * 0.30, 'hull', s)
    b.tube([n0 - X * 0.08, n0 - X * 0.13, n0 - X * 0.20, n0 - X * 0.27], [0.09, 0.11, 0.08, 0.012], fl, VIOLET, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([n0 - X * 0.08, n0 - X * 0.12, n0 - X * 0.17, n0 - X * 0.22], [0.05, 0.065, 0.045, 0.008], fl, VCORE, n=8, k=7, mat=CORE, capk=1.0)
    # gun: strut, receiver, barrel with a muzzle brake
    gn = 'gun' + sfx
    gd = V((1.0, 0.10, -0.10)).normalized()
    g = GUN_P
    bone(gn, g, g + gd * 0.4, 'hull', s)
    b.tube([g + Z * 0.20, g], [(0.075, 0.06), (0.06, 0.05)], 'hull', GUNM, up=gd, e=4, n=10, mat=JOINT)
    b.blob(g, gd.cross(Z).normalized() * 0.095, 0.08, 0.08, gn, mix(GUNM, SILVER_D, 0.3), up=gd, n=12, k=6, mat=JOINT)
    b.tube([g - gd * 0.17, g - gd * 0.14, g + gd * 0.19, g + gd * 0.22], [(0.06, 0.065), (0.075, 0.088), (0.075, 0.088), (0.055, 0.06)], gn,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.35), PURPLE, ss(0.70, 0.76, t) * ss(0.92, 0.86, t)), e=5, n=14, capk=0.2)
    b.tube([g + gd * 0.20, g + gd * 0.66], [0.043, 0.039], gn, GUNM, n=10, mat=JOINT)
    b.tube([g + gd * 0.60, g + gd * 0.625, g + gd * 0.74, g + gd * 0.765], [0.046, 0.062, 0.062, 0.046], gn,
           lambda t, th, co: mix(GUNM, DARK, 0.5 * (sin(t * pi * 5) ** 2 > 0.5)), n=10, mat=JOINT, capk=0.1)
    b.blob(g + gd * 0.77, gd * 0.015, 0.028, 0.028, gn, DARK, n=8, k=4, mat=JOINT)
    b.side = 1

def build(b):
    build_core(b)
    for s in (1, -1):
        crescent(b, True, s)
        crescent(b, False, s)
        build_under(b, s)
    for key in CLAW:
        claw(b, key)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
HH = V((0, 0, ZC))
BLADES = (('.F.L', 1), ('.F.R', -1), ('.B.L', -1), ('.B.R', 1))   # sign of the turn about the vertical that spreads the prong

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def claw_rot(key, ang):
    """Opens a claw: its tip rises by `ang` radians about the hinge."""
    return Matrix.Rotation(ang, 4, rdir(CLAW[key] + 90))

def walk(f):
    """Forward flight: nose tilted into the motion, a slow bob and conical wobble, the middle ring turning one
    quarter per loop and the inner one a quarter the other way, the crystal bobbing in its collar, claws and
    prongs breathing, rear flames stretched and flickering."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    turn = pi / 2 * f / NFRAMES
    Rh = Rx(d(2.4) * sin(w + 0.6)) @ Ry(d(7.0 + 1.6 * cos(w + 0.6)))
    R3 = Rh.to_3x3()
    fk = {
        'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.07 * sin(w))),
        'ring': (about(Rh, Rz(turn)),),
        'cage': (about(Rh, Rz(-turn)),),
        'crystal': (about(Rh, Rz(-2 * turn)), R3 @ V((0, 0, 0.035 * sin(2 * w + 0.5)))),   # an octagon: half a turn is four steps
    }
    scales = {'crystal': 1 + 0.05 * sin(2 * w)}
    for i, key in enumerate('FLBR'):
        fk['claw.' + key] = (about(Rh, claw_rot(key, d(3.0) * sin(2 * w - i * pi / 2) + d(2.0))),)
        scales['cgem.' + key] = 1 + 0.25 * sin(2 * w - i * pi / 2)
    for i, (sfx, sg) in enumerate(BLADES):
        fk['blade' + sfx] = (about(Rh, Rz(sg * d(1.6 * sin(w + 1.0) + (1.5 if 'B' in sfx else -1.0)))),)
        scales['bgem' + sfx] = 1 + 0.22 * sin(2 * w + i * pi / 2)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (about(Rh, Ry(d(-5 + 3 * sin(2 * w + o)))),)
        fk['gun' + sfx] = (about(Rh, Ry(d(1.8) * sin(2 * w - 0.9 + o))),)
        scales['flame' + sfx] = 2.9 + 0.45 * sin(4 * w + o) + 0.2 * sin(6 * w + 2 * o)
    return fk, planted, scales

F_ON, F_OFF = 7, 19              # the beam is on between these pose frames (half a second)
OPEN = radians(40.0)             # how far the claws open
DROP = 0.05                      # how far the crystal sinks through its collar to fire
LEAN = radians(16.0)             # how far its lower point swings forward in the collar, toward the target

def beam_state(f):
    """Attack pose at frame f: hull rotation and offset, how far the claws are open (0..1), crystal offset and
    stretch, the crystal's lower point (the emitter), the ground target, and whether the beam is on (0..1)."""
    d = radians
    dip = curve([(0, 0, 's'), (2, -0.22, 's'), (6.5, 1, 's'), (19, 1, 's'), (22, -0.06, 's'), (ATTACK_FRAMES, 0, 's')], f)
    on = curve([(F_ON - 0.5, 0, 's'), (F_ON + 0.5, 1, 's'), (F_OFF - 0.5, 1, 's'), (F_OFF + 0.5, 0, 's')], f)
    opened = curve([(0, 0, 's'), (1.5, -0.12, 's'), (6, 1, 'o'), (19, 1, 's'), (22.5, -0.05, 's'), (ATTACK_FRAMES, 0, 's')], f)
    charge = curve([(0, 0, 's'), (6, 1, 's'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    Rh = Ry(d(12.0 * dip + 0.6 * on * sin(f * 2.4))) @ Rx(d(0.8) * on * sin(f * 1.7))
    off = V((0.06 * dip, 0, -0.10 * max(dip, 0.0) + 0.012 * on * sin(f * 3.1)))
    k = 1 + 0.10 * charge + 0.04 * on * sin(f * 2.9)
    drop = DROP * charge
    R3 = Rh.to_3x3()
    to_world = lambda p: HH + off + R3 @ (V(p) - HH)
    lean = Ry(-LEAN * charge)
    girdle = V((0, 0, ZC + CR_GIRDLE - drop))
    M = to_world(girdle + lean.to_3x3() @ V((0, 0, (CR_BOT - CR_GIRDLE) * k)))
    g = min(1.0, max(0.0, (f - F_ON) / (F_OFF - F_ON)))
    G = V((1.75 + 0.6 * g, 0.0, 0.03))
    return dict(Rh=Rh, off=off, opened=opened, charge=charge, k=k, drop=drop, M=M, G=G, on=on, to_world=to_world, lean=lean, girdle=girdle)

def attack(f):
    """Prismatic Beam: the claws pinch and the nose lifts (0-2), then the claws open like petals, the prongs
    spread, the nose dips and the crystal sinks a little through its collar, swelling, its lower point swinging forward (2-6); the beam burns from the
    crystal's lower point to the ground ahead from 7 to 19, fed by four rays from the claw tips, the hull
    trembling; then everything closes into the rest pose at 24 (the rings have turned whole quarters)."""
    d = radians
    st = beam_state(f)
    Rh, R3 = st['Rh'], st['Rh'].to_3x3()
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    spin = curve([(0, 0, 's'), (ATTACK_FRAMES, 1, 's')], f)
    fk = {
        'hull': (Rh, st['off']),
        'ring': (about(Rh, Rz(pi * spin)),),
        'cage': (about(Rh, Rz(-pi * spin)),),
        'crystal': (about(Rh, st['lean'] @ Rz(pi * spin)), R3 @ V((0, 0, -st['drop']))),
    }
    scales = {'crystal': st['k']}
    for i, key in enumerate('FLBR'):
        fk['claw.' + key] = (about(Rh, claw_rot(key, OPEN * st['opened'])),)
        scales['cgem.' + key] = 1 + 0.45 * st['charge'] * (0.8 + 0.2 * sin(f * 2.1 + i))
    for i, (sfx, sg) in enumerate(BLADES):
        fk['blade' + sfx] = (about(Rh, Rz(sg * d(9.0) * st['opened'])),)
        scales['bgem' + sfx] = 1 + 0.35 * c([(3 + i, 0, 's'), (7, 1, 's'), (19, 1, 's')])
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['gun' + sfx] = (about(Rh, Ry(d(-4.0) * st['charge'])),)
        scales['flame' + sfx] = 1 + 0.8 * st['charge'] + 0.2 * st['on'] * sin(f * 3.7 + s)
    return fk, planted, scales

def claw_tip(f, key):
    """World position of a claw's tip at pose frame f, and of the crystal's table."""
    st = beam_state(f)
    H, T = polar(C_HINGE[0], CLAW[key], C_HINGE[1]), polar(C_TIP[0], CLAW[key] + SWIRL, C_TIP[1])
    tip = H + claw_rot(key, OPEN * st['opened']).to_3x3() @ (T - H)
    top = st['girdle'] + st['lean'].to_3x3() @ V((0, 0, (CR_TOP - CR_GIRDLE) * st['k']))
    return st['to_world'](tip), st['to_world'](top)

def fx_trails():
    """A glow that builds at the crystal's lower point, the beam (two twisting sheaths and a pale core, ribbons
    wound round the line to the ground), a spinning flare with sparks where it burns the ground, and four thin
    rays from the claw tips into the crystal's table. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def frame(f):
        st = beam_state(f - 1)
        M, G = st['M'], st['G']
        ax = (G - M).normalized()
        return M, G, ax, Y, ax.cross(Y)

    def flash(f, R=0.30, ph=0.0):
        M, G, ax, p, q = frame(f)
        a = 2 * pi * f / 3.0 + ph
        grow = min(1.0, max(0.10, (f - 3.5) / (on - 3.5)))
        return M, M + ax * 0.25 * R + (p * cos(a) + q * sin(a)) * R * grow
    out.append(dict(seg=flash, window=(4.5, off + 1.5), reach=1.0, fade=3.0, sparks=0.2, spark_size=1.1))
    out.append(dict(seg=lambda f: flash(f, R=0.15, ph=1.3), window=(4.5, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))

    def helix(R, ph, flip):
        def seg(f):
            M, G, ax, p, q = frame(f)
            a = pi * f + ph            # half a turn per frame
            o = (p * cos(a) + q * sin(a)) * R
            return (G + o * 0.7, M + ax * 0.03 + o) if flip else (M + ax * 0.03 + o, G + o * 0.7)
        return seg
    out.append(dict(seg=helix(0.15, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    out.append(dict(seg=helix(0.15, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    for ph in (0.7, pi + 0.7):
        out.append(dict(seg=helix(0.07, ph, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))

    def flare(f, R=0.42, ph=0.0, up=0.22):
        _, G, _, _, _ = frame(f)
        a = 2 * pi * f / 1.25 + ph
        return G, G + V((cos(a) * R, sin(a) * R, up * R + 0.02))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.11, spark_size=1.6))
    out.append(dict(seg=lambda f: flare(f, 0.22, 2.0, 0.9), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=VCORE))

    def ray(key, ph):
        def seg(f):
            tip, top = claw_tip(f - 1, key)
            ax = (top - tip).normalized()
            p = ax.cross(Z).normalized()
            q = ax.cross(p)
            a = pi * f + ph
            o = (p * cos(a) + q * sin(a)) * 0.028
            return tip + o, top + o * 0.5
        return seg
    for i, key in enumerate('FLBR'):
        out.append(dict(seg=ray(key, i * 0.8), window=(on - 2, off), reach=1.0, fade=1.6, sparks=0, color=PINK))
    return out

def violet_bloom(path):
    """The kit's bloom, limited to very bright saturated violet pixels (the beam, its flares and the lights): the
    stock one also blooms the sun's highlights on the pale silver hull."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.84) / 0.16, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.22) / 0.2, 0, 1)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 1:2] * 1.18) & (a[:, :, 0:1] > a[:, :, 1:2] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom

UNIT = dict(
    slug='prismatic_saucer',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/prismatic_saucer_idle.png',
    describe='a hovering alien warship: an open ring frame round a big glowing faceted violet crystal, four swept silver armour crescents with purple bands round the rim, four silver claws arching over the rings toward the crystal, violet diamond crystals in silver settings, two small guns and thruster pods underneath',
    paint_style='polished silver-white armour plates with fine panel lines and broad violet-purple bands, silver rings with purple inner faces, dark gunmetal underside, pods and guns, glowing violet diamond crystals and a pale glowing central crystal.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=L(0.68, 0.32, 0.98), trails=fx_trails()),
)
run(UNIT, __file__)
