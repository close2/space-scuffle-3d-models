"""Roswell Flying Saucer (flying_saucer, Cosmic Enclave). Run: ../kit/unit.sh flying_saucer stills clip=Walk clip=Attack

A hovering lenticular disc, all surfaces of revolution about the vertical axis through the hull bone: a convex
upper disc of silver panels with eight purple ribs and eight diamond crystals, a panelled dome with a big faceted
crystal on top, a rim band of lights on its own bone (it spins; eight identical sectors, so 45 degrees is one step),
a dark underside with a central pod carrying the beam emitter in a ball joint, a thruster pod on each side and two
small guns under the nose. It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees

SILVER = L(0.86, 0.87, 0.91); SILVER_L = L(0.97, 0.97, 1.0); SILVER_D = L(0.62, 0.65, 0.73)
PURPLE = L(0.54, 0.34, 0.74); PURPLE_D = L(0.34, 0.21, 0.50); PURPLE_L = L(0.70, 0.52, 0.88)
GUNM = L(0.33, 0.33, 0.39); DARK = L(0.13, 0.12, 0.17)
VIOLET = L(0.66, 0.30, 0.96); VCORE = L(0.90, 0.72, 1.0); VBLUE = L(0.50, 0.42, 1.0)
HULL, JOINT, GLOW, CORE, RING, GLOW_B = range(6)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25),
        # the spinning band keeps its exactly eight-fold vertex colours: a projected painting would jump at the loop
        dict(name='Ring', rough=0.45, coat=0.2, metallic=0.3, paint=False),
        dict(name='GlowBlue', color=VBLUE, emit=1.0, rough=0.25)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 2.0            # height of the rim plane: the lowest parts hover about 1.2 above the ground
NSEC = 8            # sectors of the hull and of the rim band

def polar(r, deg, z):
    """World point at radius r, `deg` degrees from +X toward +Y, z above the rim plane."""
    return V((r * cos(radians(deg)), r * sin(radians(deg)), ZC + z))

def rdir(deg):
    return V((cos(radians(deg)), sin(radians(deg)), 0))

def rev(b, prof, bone_, color, n=64, mat=HULL, **kw):
    """Surface of revolution about the vertical axis from a profile [(radius, z above the rim plane)]; z must be
    monotonic."""
    kw.setdefault('caps', (False, False))
    b.tube([(0, 0, ZC + z) for r, z in prof], [r for r, z in prof], bone_, color, n=n, up=X, mat=mat, **kw)

def sector(co):
    """(radius, degrees from the middle of the nearest sector, sector index) of a point; crystals sit at 0."""
    a = degrees(atan2(co.y, co.x))
    i = round(a / 45.0)
    return hypot(co.x, co.y), a - 45.0 * i, i % NSEC

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth. A ring round the whole saucer is 9 units
    wide, wider than the atlas itself, so its end left the unit square and wrapped onto its start. Cut such
    charts into strips along face boundaries first."""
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
R_COL, R_EDGE = 0.66, 1.44       # the upper disc runs from the dome's collar to the rim

def ztop(r):
    u = min(1.0, max(0.0, (r - R_COL) / (R_EDGE - R_COL)))
    return 0.06 + 0.31 * (1 - u ** 1.7)

def top_pt(r, deg, lift=0.0):
    """Point and outward normal on the upper disc."""
    dz = (ztop(r + 0.01) - ztop(r - 0.01)) / 0.02
    n = (rdir(deg) * -dz + Z).normalized()
    return polar(r, deg, ztop(r)) + n * lift, n

def zbot(r):
    u = min(1.0, max(0.0, (r - 0.40) / 1.0))
    return -0.41 + 0.21 * u ** 1.4

DOME_R, DOME_H, DOME_Z = 0.60, 0.30, 0.37

def dome_pt(a, deg, lift=0.0):
    """Point and outward normal on the dome, a = elevation angle on its ellipse in radians."""
    n = (rdir(deg) * (cos(a) / DOME_R) + Z * (sin(a) / DOME_H)).normalized()
    return polar(DOME_R * cos(a), deg, DOME_Z + DOME_H * sin(a)) + n * lift, n

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone, R=None):
    """A faceted diamond crystal lying on a surface: purple setting (on frame_bone), glowing stone and bright core
    (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.25 * wd

    def pyr(k, top, color, mat, bn):
        w = wd * k
        sag = 0.5 * w * w / R if R else 0.004
        m = c - nrm * sag
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, sag + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    pyr(1.36, h * 0.35, lambda t, th_, co: mix(PURPLE, PURPLE_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL, frame_bone)
    pyr(1.0, h * 0.8, VIOLET, GLOW, bone_)
    pyr(0.5, h * 1.0, VCORE, CORE, bone_)

def disc_col(t, th, co):
    """Upper disc: silver panels in three rings, toned per panel, purple toward the collar and the edge."""
    r, da, i = sector(co)
    half = 1 if da > 0 else 0
    if r < 0.90:
        tone = 0.75 if (i + half) % 2 else 0.35
    elif r < 1.24:
        tone = 0.2 if abs(da) < 11.0 else 0.6
    else:
        tone = 0.5 if (i + half) % 2 else 0.15
    c = mix(SILVER_D, SILVER_L, 0.35 + 0.6 * tone)
    c = mix(c, PURPLE, ss(1.39, 1.425, r))
    return mix(c, PURPLE, ss(0.70, 0.675, r))

def dome_col(t, th, co):
    r, da, i = sector(co)
    z = co.z - ZC
    tone = (0.75 if i % 2 else 0.3) if z < 0.55 else (0.3 if i % 2 else 0.8)
    c = mix(SILVER_D, SILVER_L, 0.4 + 0.6 * tone)
    return mix(c, PURPLE, ss(0.63, 0.65, z))

def under_col(t, th, co):
    r, da, i = sector(co)
    c = mix(mix(GUNM, DARK, 0.45), mix(SILVER_D, GUNM, 0.55), ss(0.5, 1.4, r))
    c = mix(c, mix(GUNM, DARK, 0.7), 0.5 * (abs(da) < 2.5))
    return mix(c, PURPLE_D, ss(0.03, 0.0, abs(r - 0.80)) * 0.8)

# ------------------------------------------------------------------ hull
def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    bone('dome', (0, 0, ZC + DOME_Z), (0, 0, ZC + DOME_Z + 0.3), 'hull')
    bone('crystal', (0, 0, ZC + 0.66), (0, 0, ZC + 0.80), 'dome')
    # upper disc, from the collar down to the edge
    rs = [R_COL + (R_EDGE - R_COL) * (i / 17) ** 0.85 for i in range(18)]
    rev(b, [(r, ztop(r)) for r in rs], 'hull', disc_col, n=96)
    # edge ring over the light band, and the lip under it
    rev(b, [(1.425, 0.075), (1.475, 0.05), (1.48, 0.015), (1.45, -0.004)], 'hull',
        lambda t, th, co: mix(PURPLE_L, PURPLE_D, ss(0.2, 1.0, t)), n=96)
    rev(b, [(1.45, -0.156), (1.475, -0.17), (1.47, -0.195), (1.42, -0.215)], 'hull',
        lambda t, th, co: mix(mix(SILVER_D, PURPLE, 0.6), PURPLE_D, ss(0.3, 1.0, t)), n=96)
    # eight ribs from the collar to the edge, between the crystals
    for i in range(NSEC):
        deg = 22.5 + 45 * i
        rr = [0.66 + (1.43 - 0.66) * j / 9 for j in range(10)]
        pts = [top_pt(r, deg, 0.004)[0] for r in rr]
        b.tube(pts, [(0.036 + 0.014 * j / 9, 0.022) for j in range(10)], 'hull',
               lambda t, th, co: mix(PURPLE, PURPLE_D, ss(0.55, 0.98, abs(cos(th)))), up=Z, e=3.0, n=10, capk=0.2)
    # dome: collar ring, panelled shell, seat and the big crystal
    rev(b, [(0.64, 0.325), (0.705, 0.345), (0.71, 0.385), (0.62, 0.42)], 'hull',
        lambda t, th, co: mix(PURPLE_D, PURPLE_L, ss(0.1, 0.8, t)), n=64)
    A1 = 1.21
    rev(b, [(DOME_R * cos(A1 * j / 13), DOME_Z + DOME_H * sin(A1 * j / 13)) for j in range(14)], 'dome', dome_col, n=64)
    rev(b, [(0.225, 0.635), (0.265, 0.652), (0.26, 0.682), (0.205, 0.70)], 'dome',
        lambda t, th, co: mix(PURPLE_D, PURPLE_L, ss(0.1, 0.8, t)), n=32)
    rev(b, [(0.20, 0.69), (0.215, 0.715), (0.12, 0.775)], 'crystal', VIOLET, n=8, mat=GLOW, caps=(False, True), capk=0.06)
    rev(b, [(0.125, 0.774), (0.07, 0.795)], 'crystal', VCORE, n=8, mat=CORE, caps=(False, True), capk=0.08)
    # crystals: eight on the disc (one bone each), eight small ones on the dome
    for i in range(NSEC):
        p, n = top_pt(1.07, 45 * i, 0.004)
        bone('gem.%d' % i, p - n * 0.02, p + n * 0.10, 'hull')
        gem(b, p, n, rdir(45 * i), 0.165, 0.10, 'gem.%d' % i, 'hull')
        p, n = dome_pt(0.52, 22.5 + 45 * i, 0.002)
        gem(b, p, n, Z, 0.085, 0.056, 'dome', 'dome', R=0.6)
    # underside bowl
    rs = [1.43 - (1.43 - 0.36) * j / 11 for j in range(12)]
    rev(b, [(r, zbot(r)) for r in rs], 'hull', under_col, n=64)

def build_ring(b):
    """The spinning band: dark, with a long lamp and three round lights per sector."""
    bone('ring', (0, 0, ZC - 0.08), (0, 0, ZC + 0.12), 'hull')
    rev(b, [(1.44, 0.0), (1.452, -0.02), (1.452, -0.14), (1.44, -0.16)], 'ring',
        lambda t, th, co: mix(DARK, mix(PURPLE_D, SILVER_D, 0.4), max(ss(0.2, 0.05, t), ss(0.8, 0.95, t))), n=96, mat=RING)
    for i in range(NSEC):
        for j in range(4):
            deg = 45 * i + 11.25 * j
            u, tn = rdir(deg), rdir(deg + 90)
            c = polar(1.452, deg, -0.08)
            if j == 0:
                name = 'lamp.%d' % i
                bone(name, c - u * 0.03, c + u * 0.07, 'ring')
                b.blob(c - u * 0.004, tn * 0.092, 0.05, 0.022, 'ring', mix(SILVER_D, PURPLE_D, 0.5), up=u, n=10, k=8, mat=RING)
                b.blob(c, tn * 0.075, 0.037, 0.034, name, VIOLET, up=u, n=10, k=8, mat=GLOW)
                b.blob(c + u * 0.016, tn * 0.036, 0.013, 0.024, name, VCORE, up=u, n=8, k=6, mat=CORE)
            else:
                b.blob(c, tn * 0.031, 0.031, 0.028, 'ring', VBLUE if j % 2 else VIOLET, up=u, n=10, k=6, mat=GLOW_B if j % 2 else GLOW)
                b.blob(c + u * 0.016, tn * 0.009, 0.009, 0.015, 'ring', VCORE, up=u, n=8, k=5, mat=CORE)

# ------------------------------------------------------------------ underside
E0 = V((0, 0, ZC - 0.53))        # centre of the emitter's ball joint
NOZ = 0.27                       # the beam leaves this far below it
THR_X, THR_Y = -0.34, 0.94

def build_emitter(b):
    bone('emitter', E0, E0 - Z * 0.28, 'hull')
    bone('lens', E0 - Z * 0.20, E0 - Z * 0.30, 'emitter')
    # central pod: ribbed drum with a purple band and a socket
    rev(b, [(0.40, -0.385), (0.385, -0.40), (0.365, -0.50), (0.31, -0.535)], 'hull',
        lambda t, th, co: mix(mix(GUNM, DARK, 0.3 + 0.5 * (sin(th * 12) > 0.3)), PURPLE_D, ss(0.62, 0.7, t) * ss(0.95, 0.85, t)),
        n=48, mat=JOINT, k=9, mod=lambda t, th: 1 + 0.03 * (sin(th * 12) > 0.3))
    rev(b, [(0.31, -0.53), (0.24, -0.545)], 'hull', DARK, n=32, mat=JOINT)
    # ball joint and nozzle
    b.blob(E0, Z * 0.215, 0.215, 0.215, 'emitter', lambda t, th, co: mix(SILVER_D, GUNM, 0.3 + 0.4 * (abs(t - 0.5) < 0.06)),
           up=X, n=24, k=12, mat=JOINT)
    b.tube([E0 - Z * 0.15, E0 - Z * 0.20, E0 - Z * 0.245, E0 - Z * 0.26], [0.15, 0.135, 0.125, 0.10], 'emitter',
           lambda t, th, co: mix(PURPLE, PURPLE_D, ss(0.2, 0.9, t)), up=X, n=20, capk=0.05)
    b.blob(E0 - Z * 0.25, Z * 0.035, 0.092, 0.092, 'lens', VIOLET, up=X, n=14, k=6, mat=GLOW)
    b.blob(E0 - Z * 0.265, Z * 0.03, 0.05, 0.05, 'lens', VCORE, up=X, n=10, k=6, mat=CORE)

def build_side(b, s):
    """One side: a thruster pod with its flame and a small gun under the nose."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # thruster pod
    c = V((THR_X, THR_Y, ZC))
    z0 = zbot(hypot(THR_X, THR_Y))
    b.tube([c + Z * (z0 + 0.06), c + Z * (z0 - 0.04), c + Z * (z0 - 0.16), c + Z * (z0 - 0.19)], [0.27, 0.25, 0.235, 0.20], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.6), PURPLE, ss(0.50, 0.58, t) * ss(0.86, 0.78, t)), up=X, n=24, capk=0.0)
    zn = z0 - 0.19
    b.tube([c + Z * zn, c + Z * (zn - 0.02)], [0.20, 0.17], 'hull', DARK, up=X, n=20, mat=JOINT, capk=0.0)
    b.blob(c + Z * (zn - 0.02), Z * 0.03, 0.155, 0.155, 'hull', VIOLET, up=X, n=16, k=6, mat=GLOW)
    fl = 'flame' + sfx
    bone(fl, c + Z * (zn - 0.02), c + Z * (zn - 0.25), 'hull', s)
    b.tube([c + Z * (zn - 0.03), c + Z * (zn - 0.09), c + Z * (zn - 0.18), c + Z * (zn - 0.27)], [0.13, 0.15, 0.11, 0.02], fl, VIOLET,
           up=X, n=14, k=9, mat=GLOW, capk=1.0)
    b.tube([c + Z * (zn - 0.03), c + Z * (zn - 0.08), c + Z * (zn - 0.14), c + Z * (zn - 0.20)], [0.07, 0.085, 0.06, 0.01], fl, VCORE,
           up=X, n=10, k=7, mat=CORE, capk=1.0)
    # gun: strut, receiver, barrel with a muzzle brake
    gn = 'gun' + sfx
    gd = V((cos(radians(38)), sin(radians(38)), -0.22)).normalized()
    g = V((0.50, 0.40, ZC + zbot(0.64) - 0.15))
    bone(gn, g, g + gd * 0.4, 'hull', s)
    b.tube([g + Z * 0.19, g + Z * 0.0], [(0.08, 0.065), (0.065, 0.055)], 'hull', GUNM, up=gd, e=4, n=10, mat=JOINT)
    b.blob(g, gd.cross(Z).normalized() * 0.10, 0.085, 0.085, gn, mix(GUNM, SILVER_D, 0.3), up=gd, n=12, k=6, mat=JOINT)
    b.tube([g - gd * 0.17, g - gd * 0.14, g + gd * 0.19, g + gd * 0.22], [(0.065, 0.07), (0.08, 0.092), (0.08, 0.092), (0.06, 0.065)], gn,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.35), PURPLE, ss(0.70, 0.76, t) * ss(0.92, 0.86, t)), e=5, n=14, capk=0.2)
    b.tube([g + gd * 0.20, g + gd * 0.62], [0.045, 0.041], gn, GUNM, n=10, mat=JOINT)
    b.tube([g + gd * 0.56, g + gd * 0.585, g + gd * 0.70, g + gd * 0.725], [0.048, 0.064, 0.064, 0.048], gn,
           lambda t, th, co: mix(GUNM, DARK, 0.5 * (sin(t * pi * 5) ** 2 > 0.5)), n=10, mat=JOINT, capk=0.1)
    b.blob(g + gd * 0.73, gd * 0.015, 0.03, 0.03, gn, DARK, n=8, k=4, mat=JOINT)
    b.side = 1

def build(b):
    build_hull(b)
    build_ring(b)
    build_emitter(b)
    for s in (1, -1):
        build_side(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
RING_STEPS = 3                   # sectors the band turns per Walk loop
HH = V((0, 0, ZC))

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def glow_scales(w, amp=1.0):
    """Lights pulse by small stretches along their bones: a wave runs round the crystals, lamps blink in pairs."""
    sc = {'crystal': 1 + 0.10 * amp * sin(2 * w), 'lens': 1 + 0.18 * amp * sin(3 * w + 1.0)}
    for i in range(NSEC):
        sc['gem.%d' % i] = 1 + 0.22 * amp * sin(2 * w - 2 * pi * i / NSEC)
        sc['lamp.%d' % i] = 1 + 0.28 * amp * sin(4 * w + pi * i)
    return sc

def walk(f):
    """Forward flight: nose tilted into the motion, a slow bob, a conical wobble, the band spinning three sectors
    per loop, thruster flames swept back and flickering."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(2.2) * sin(w + 0.6)) @ Ry(d(7.0 + 1.6 * cos(w + 0.6)))
    fk = {
        'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.07 * sin(w))),
        'dome': (about(Rh, Rz(d(1.0) * sin(2 * w))),),
        'ring': (about(Rh, Rz(2 * pi * RING_STEPS / NSEC * f / NFRAMES)),),
        'emitter': (Ry(d(4.0) * sin(w - 1.2) - d(5.0)),),
    }
    scales = glow_scales(w)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (Ry(d(14 + 4 * sin(2 * w + o))),)
        fk['gun' + sfx] = (Ry(d(1.8) * sin(2 * w - 0.9 + o)),)
        scales['flame' + sfx] = 1.18 + 0.16 * sin(4 * w + o) + 0.08 * sin(6 * w + 2 * o)
    return fk, planted, scales

F_ON, F_OFF = 7, 19              # the beam is on between these pose frames (half a second)

def beam_state(f):
    """Attack pose at frame f: hull rotation and offset, emitter rotation (absolute), nozzle tip, ground target."""
    d = radians
    dip = curve([(0, 0, 's'), (2, -0.14, 's'), (6.5, 1, 's'), (19, 1, 's'), (22, -0.05, 's'), (ATTACK_FRAMES, 0, 's')], f)
    on = curve([(F_ON - 0.5, 0, 's'), (F_ON + 0.5, 1, 's'), (F_OFF - 0.5, 1, 's'), (F_OFF + 0.5, 0, 's')], f)
    Rh = Ry(d(13.0 * dip + 0.6 * on * sin(f * 2.4))) @ Rx(d(0.8) * on * sin(f * 1.7))
    off = V((0.07 * dip, 0, -0.16 * max(dip, 0.0) + 0.012 * on * sin(f * 3.1)))
    E = HH + off + Rh.to_3x3() @ (E0 - HH)
    g = min(1.0, max(0.0, (f - F_ON) / (F_OFF - F_ON)))
    G = V((1.45 + 0.55 * g, 0.0, 0.03))
    v = G - E
    aim = curve([(0, 0, 's'), (1.5, 0, 's'), (6.0, 1, 's'), (19.5, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    Re = Ry(-atan2(v.x, -v.z) * aim)
    M = E + Re.to_3x3() @ V((0, 0, -NOZ))
    return Rh, off, Re, M, G, on

def attack(f):
    """Disruptor Beam: a slight rear-up (0-2), the nose dips while the emitter swings forward on its ball joint
    (2-6), the beam burns from 7 to 19 with the hull trembling and the lights flaring, then it levels out into
    the rest pose at 24 (the band has turned two sectors, which looks the same)."""
    d = radians
    Rh, off, Re, M, G, on = beam_state(f)
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    charge = c([(6, 1, 's'), (19, 1, 's')])
    fk = {
        'hull': (Rh, off),
        'ring': (about(Rh, Rz(2 * pi * 2 / NSEC * f / ATTACK_FRAMES)),),
        'emitter': (Re @ Rh.inverted(),),
    }
    scales = {'crystal': 1 + 0.25 * charge, 'lens': 1 + 0.5 * charge + 0.25 * on * sin(f * 2.9)}
    for i in range(NSEC):
        scales['gem.%d' % i] = 1 + 0.30 * c([(3 + 0.4 * (i if i <= 4 else 8 - i), 0, 's'), (7, 1, 's'), (19, 1, 's')])
        scales['lamp.%d' % i] = 1 + 0.35 * charge * (0.6 + 0.4 * sin(f * 2.1 + pi * i))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['flame' + sfx] = (Ry(d(-10 * max(0.0, c([(6.5, 1, 's'), (19, 1, 's')])))),)
        fk['gun' + sfx] = (Ry(d(-4.0) * charge),)
        scales['flame' + sfx] = 1 + 0.35 * charge + 0.12 * on * sin(f * 3.7 + s)
    return fk, planted, scales

def fx_trails():
    """A glow that builds at the nozzle, the beam (two twisting sheaths and a pale core, ribbons wound round the
    line from the nozzle to the ground) and a spinning flare with sparks where it burns the ground.
    Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def frame(f):
        _, _, _, M, G, _ = beam_state(f - 1)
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
    out.append(dict(seg=helix(0.11, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    out.append(dict(seg=helix(0.11, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
    for ph in (0.7, pi + 0.7):
        out.append(dict(seg=helix(0.05, ph, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))

    def flare(f, R=0.42, ph=0.0, up=0.22):
        _, G, _, _, _ = frame(f)
        a = 2 * pi * f / 1.25 + ph
        return G, G + V((cos(a) * R, sin(a) * R, up * R + 0.02))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.11, spark_size=1.6))
    out.append(dict(seg=lambda f: flare(f, 0.22, 2.0, 0.9), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=VCORE))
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

_stage = unitkit.stage
def stage():
    """The kit's stage with more transparent bounces: the unborn turns of the nozzle glow and the beam's ribbons
    stack past the kit's 48 in front of the emitter and rendered as black specks."""
    cam = _stage()
    bpy.context.scene.cycles.transparent_max_bounces = 160
    return cam
unitkit.stage = stage


# ------------------------------------------------------------------ Idle and Cast (Graviton Beam)
IDLE_FRAMES, CAST_FRAMES = 48, 32
G_ON, G_OFF = 10, 25             # the graviton beam holds its target between these pose frames
GRAV = V((1.5, 0.0, 0.03))       # the ground point under the lifted target
SIDES = ((1, '.L'), (-1, '.R'))

def idle(f):
    """Hovering loop from and to the rest pose: a slow bob, a small conical wobble, the band turning once round
    (eight sectors), the dome counter-swaying, the emitter swinging idly on its ball joint, crystals and lamps
    pulsing in a wave, the thruster flames flickering."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    Rh = Rx(d(1.6) * sin(w)) @ Ry(d(1.6) * osc(w, pi / 2))
    fk = {'hull': (Rh, (0, 0, 0.05 * sin(w))),
          'dome': (about(Rh, Rz(d(2.0) * sin(w))),),
          'ring': (about(Rh, Rz(w)),),
          'emitter': (Ry(d(5.0) * osc(w, 1.2)) @ Rx(d(4.0) * sin(w)),)}
    scales = {'crystal': 1 + 0.10 * (1 - cos(2 * w)) / 2, 'lens': 1 + 0.15 * osc(2 * w, 1.0)}
    for i in range(NSEC):
        scales['gem.%d' % i] = 1 + 0.18 * osc(2 * w, 2 * pi * i / NSEC)
        scales['lamp.%d' % i] = 1 + 0.22 * osc(3 * w, pi * i)
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (Ry(d(3.0) * osc(2 * w, o)),)
        fk['gun' + sfx] = (Ry(d(1.5) * osc(w, 0.9 + o)),)
        scales['flame' + sfx] = 1 + 0.10 * sin(4 * w) + 0.06 * osc(6 * w, 2 * o)
    return fk, planted, scales

def grav_state(f):
    """Cast pose at frame f: hull rotation and offset, emitter rotation (absolute), nozzle tip, the lifted point, on."""
    d, N = radians, CAST_FRAMES
    lift = curve([(0, 0, 's'), (4, -0.30, 's'), (G_ON, 1, 'o'), (G_OFF, 1, 's'), (G_OFF + 4, -0.08, 's'), (N, 0, 's')], f)
    on = curve([(G_ON - 0.5, 0, 's'), (G_ON + 0.5, 1, 's'), (G_OFF - 0.5, 1, 's'), (G_OFF + 0.5, 0, 's')], f)
    heave = on * sin(2 * pi * (f - G_ON) / (G_OFF - G_ON))
    Rh = Ry(d(-7.0 * lift + 0.5 * on * sin(f * 1.9))) @ Rx(d(1.5) * heave)
    off = V((-0.06 * lift, 0, 0.17 * lift - 0.05 * on * sin(pi * min(1.0, max(0.0, (f - G_ON) / 6.0)))))
    E = HH + off + Rh.to_3x3() @ (E0 - HH)
    h = curve([(G_ON, 0.10, 's'), (G_ON + 7, 1.15, 'o'), (G_OFF - 3, 1.05, 's'), (G_OFF + 0.5, 0.10, 'i')], f)
    T = GRAV + Z * h
    v = T - E
    aim = curve([(0, 0, 's'), (2, 0, 's'), (G_ON - 1.5, 1, 's'), (G_OFF + 1, 1, 's'), (N, 0, 's')], f)
    Re = Ry(-atan2(v.x, -v.z) * aim)
    M = E + Re.to_3x3() @ V((0, 0, -NOZ))
    return Rh, off, Re, M, T, on

def cast(f):
    """Graviton Beam: the saucer dips (0-4), then rises with its nose up while the band spins up and the emitter
    swings forward (4-10); at 10 the beam catches the target ahead and hauls it up off the ground, the saucer
    sagging under the weight and heaving, crystal and lamps flaring and the emitter following the target upward
    (10-25); it lets go and settles into the rest pose at 32 (the band has turned once round). The attack dips the
    nose and burns the ground; this rears up and lifts."""
    d, N = radians, CAST_FRAMES
    Rh, off, Re, M, T, on = grav_state(f)
    c = lambda keys: curve([(0, 0, 's')] + keys + [(N, 0, 's')], f)
    charge = c([(G_ON - 1, 1, 's'), (G_OFF, 1, 's')])
    fk = {'hull': (Rh, off),
          'dome': (about(Rh, Rz(d(-6.0) * c([(G_ON, 1, 's'), (G_OFF, -1, 's')]))),),
          'ring': (about(Rh, Rz(2 * pi * curve([(0, 0, 's'), (N, 1, 's')], f))),),
          'emitter': (Re @ Rh.inverted(),)}
    scales = {'crystal': 1 + 0.32 * charge + 0.10 * on * sin(f * 1.6), 'lens': 1 + 0.45 * charge + 0.2 * on * sin(f * 2.9)}
    for i in range(NSEC):
        scales['gem.%d' % i] = 1 + 0.30 * charge * (0.6 + 0.4 * sin(f * 0.9 - 2 * pi * i / NSEC))
        scales['lamp.%d' % i] = 1 + 0.40 * charge * (0.5 + 0.5 * sin(f * 1.5 - 2 * pi * i / NSEC))
    for s, sfx in SIDES:
        fk['flame' + sfx] = (Ry(d(9.0) * charge),)
        fk['gun' + sfx] = (Ry(d(5.0) * charge),)
        scales['flame' + sfx] = 1 + 0.45 * charge + 0.12 * on * sin(f * 3.7 + s)
    return fk, planted, scales

def cast_trails():
    """The graviton beam: a glow at the nozzle, a thin blue-violet beam to the lifted point, a flat spinning disc
    and a tilted ring there (the bubble that holds the target), and a wide pale funnel winding up from the ground
    under it. Scene frame = pose frame + 1."""
    out = []
    on, off = G_ON + 1, G_OFF + 1

    def frame(f):
        _, _, _, M, T, _ = grav_state(f - 1)
        ax = (T - M).normalized()
        return M, T, ax, Y, ax.cross(Y)

    def flash(f, R=0.22, ph=0.0):
        M, T, ax, p, q = frame(f)
        a = 2 * pi * f / 3.0 + ph
        grow = min(1.0, max(0.10, (f - 5.0) / (on - 5.0)))
        return M, M + ax * 0.25 * R + (p * cos(a) + q * sin(a)) * R * grow
    out.append(dict(seg=flash, window=(6.0, off + 1.0), reach=1.0, fade=3.0, sparks=0.08, spark_size=1.0, color=VBLUE))

    def helix(R, ph, flip):
        def seg(f):
            M, T, ax, p, q = frame(f)
            a = pi * f * 0.7 + ph
            o = (p * cos(a) + q * sin(a)) * R
            return (T + o * 1.8, M + ax * 0.03 + o) if flip else (M + ax * 0.03 + o, T + o * 1.8)
        return seg
    out.append(dict(seg=helix(0.06, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0, color=VBLUE))
    out.append(dict(seg=helix(0.06, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0, color=VCORE))

    def disc(R, ph, tilt, turns):
        def seg(f):
            _, T, _, _, _ = frame(f)
            a = 2 * pi * f * turns + ph
            return T, T + V((cos(a) * R, sin(a) * R * cos(tilt), sin(a) * R * sin(tilt)))
        return seg
    out.append(dict(seg=disc(0.42, 0.0, 0.0, 0.40), window=(on, off + 0.5), reach=1.0, fade=2.4, sparks=0.05, spark_size=1.2, color=VBLUE))
    out.append(dict(seg=disc(0.34, 2.0, 1.1, -0.33), window=(on, off + 0.5), reach=1.0, fade=2.6, sparks=0))
    out.append(dict(seg=disc(0.18, 4.0, -0.8, 0.45), window=(on, off + 0.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))

    def funnel(ph, R=0.50):
        def seg(f):
            _, T, _, _, _ = frame(f)
            a = 2 * pi * f / 5.0 + ph
            o = V((cos(a), sin(a), 0)) * R
            o2 = V((cos(a + 1.2), sin(a + 1.2), 0)) * R * 0.25
            return GRAV + o, T + o2 - Z * 0.10
        return seg
    for i in range(3):
        out.append(dict(seg=funnel(2 * pi * i / 3), window=(on + 0.5, off), reach=0.45, fade=3.0, sparks=0.04, spark_size=0.9,
                        color=VCORE if i == 0 else VBLUE))
    return out

UNIT = dict(
    slug='flying_saucer',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/flying_saucer_idle.png',
    describe='a hovering alien flying saucer of polished silver hull panels with purple trim ribs, glowing violet diamond crystals, a ring of rim lights, two small underside guns and three glowing violet thrusters',
    paint_style='polished silver-white hull panels with fine panel lines, violet-purple trim ribs, collar and rim band, dark gunmetal underside, pods and guns, glowing violet diamond crystals and rim lights.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[dict(clip='Attack', color=VIOLET, trails=fx_trails()),
        dict(clip='Cast', color=VIOLET, trails=cast_trails())],
)
run(UNIT, __file__)
