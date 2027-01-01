"""Stealth Eye Orb (stealth_eye_orb, Cosmic Enclave). Run: ../kit/unit.sh stealth_eye_orb nopaint stills clip=Walk clip=Attack

A small hovering reconnaissance probe: a glass sphere with a faceted violet crystal and machinery inside, a silver
eye housing on the front (+X) with a geared ring, a purple bezel, a turning iris and a glowing lens, a silver band
with purple borders over the top and one underneath, a tilted halo ring round the back whose two pointed ends lie
on the eye housing, a thruster port in the rear, three small nozzles underneath and two horn antennae on top.
Twelve sensor vanes lie folded on the halo; the Attack clip is Surveillance Mode, which fans them out.
It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import degrees, floor

SILVER = L(0.86, 0.88, 0.92); SILVER_L = L(0.98, 0.98, 1.0); SILVER_D = L(0.60, 0.63, 0.72)
PURPLE = L(0.52, 0.36, 0.72); PURPLE_D = L(0.33, 0.22, 0.50); PURPLE_L = L(0.70, 0.55, 0.88)
GUNM = L(0.36, 0.37, 0.42); DARK = L(0.12, 0.11, 0.15); BRASS = L(0.62, 0.58, 0.50)
VIOLET = L(0.70, 0.30, 0.96); VCORE = L(0.93, 0.78, 1.0); CYAN = L(0.35, 0.70, 0.95)
GLASS_C = L(0.88, 0.94, 1.0); GLASS_V = L(0.86, 0.76, 1.0)
HULL, JOINT, GLOW, CORE, GLASS, RING, CRYSTAL, GEM = range(8)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=0.8, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25),
        # the shell is real glass (see materials() below): a painting cannot be projected onto it
        dict(name='Glass', rough=0.03, coat=0.25, emit=0.08, paint=False),
        # the turning iris and gear keep their exactly periodic vertex colours
        dict(name='Ring', rough=0.45, coat=0.2, metallic=0.3, paint=False),
        dict(name='Crystal', color=L(0.50, 0.15, 0.86), emit=0.6, rough=0.2),
        # the lens and the diamond crystals take the paint (their painted facets) and glow with it
        dict(name='Gem', rough=0.2, coat=0.6, emit=0.4)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.2            # height of the sphere's centre: the nozzles end about 0.55 above the ground
R = 0.58            # radius of the glass sphere
C = V((0, 0, ZC))

_materials = unitkit.materials
def materials():
    """The kit's materials, with the shell turned into thin tinted glass so the crystal inside shows."""
    out = _materials()
    p = out[GLASS].node_tree.nodes['Principled BSDF']
    p.inputs['Transmission Weight'].default_value = 0.96
    p.inputs['IOR'].default_value = 1.06
    return out
unitkit.materials = materials

_use_atlas = unitkit.use_atlas
def use_atlas(ob):
    """The kit shows a share of the atlas unlit; on the unpainted glass shell that turns it milky, so undo it there."""
    _use_atlas(ob)
    ob.data.materials[GLASS].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.08
unitkit.use_atlas = use_atlas

def P(a, psi, r=R):
    """Point at polar angle a (degrees from +X, the eye's axis), psi degrees round that axis from +Y toward +Z."""
    a, psi = radians(a), radians(psi)
    return C + V((cos(a), sin(a) * cos(psi), sin(a) * sin(psi))) * r

def Q(phi, r=R):
    """Point in the vertical plane of symmetry, phi degrees from +X toward +Z."""
    return C + V((cos(radians(phi)), 0, sin(radians(phi)))) * r

def revx(b, prof, bone_, color, n=48, mat=HULL, **kw):
    """Surface of revolution about the eye's axis from a profile [(x from the centre, radius)]."""
    kw.setdefault('caps', (False, False))
    b.tube([(x, 0, ZC) for x, r in prof], [r for x, r in prof], bone_, color, n=n, up=Z, mat=mat, **kw)

def arc(a0, a1, r0, r1=None, k=4, rear=False):
    """Profile points on a sphere-like surface from polar angle a0 to a1 (from -X if rear)."""
    r1 = r0 if r1 is None else r1
    out = []
    for i in range(k):
        u = i / (k - 1)
        a, r = radians(a0 + (a1 - a0) * u), r0 + (r1 - r0) * u
        out.append(((-1 if rear else 1) * r * cos(a), r * sin(a)))
    return out

def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone):
    """A faceted diamond crystal lying on a surface: purple setting (on frame_bone), glowing stone and bright core
    (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.28 * wd

    def pyr(k, top, color, mat, bn):
        m = c - nrm * 0.004
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (wd * k, 0.004 + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    pyr(1.36, h * 0.35, lambda t, th_, co: mix(PURPLE, PURPLE_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL, frame_bone)
    pyr(1.0, h * 0.8, VIOLET, GEM, bone_)
    pyr(0.5, h * 1.0, mix(VIOLET, VCORE, 0.6), GEM, bone_)

# ------------------------------------------------------------------ shell and core
def glass_col(t, th, co):
    """Pale blue glass with faint facet edges (a brick pattern of panes) and a violet tint low down."""
    d = (co - C).normalized()
    lat, lon = degrees(asin(max(-1, min(1, d.z)))), degrees(atan2(d.y, d.x))
    row = floor((lat + 90) / 30)
    dr = abs((lat + 90) / 30 - round((lat + 90) / 30)) * 30
    lw = 36.0 if abs(lat) < 45 else 72.0
    u = (lon + (lw / 2 if row % 2 else 0)) / lw
    dc = abs(u - round(u)) * lw * cos(radians(lat))
    line = max(ss(4.0, 0.5, dr), ss(4.0, 0.5, dc))
    c = mix(GLASS_C, GLASS_V, ss(0.3, -0.8, d.z))
    return mix(c, SILVER_L, 0.75 * line)

def build_shell(b):
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    bone('core', C - Z * 0.2, C + Z * 0.1, 'body')
    revx(b, arc(44, 178, R, k=46), 'body', glass_col, n=96, mat=GLASS, caps=(False, True), capk=0.0)
    # the crystal in the middle: a faceted violet bipyramid with a pale heart, on its own bone
    b.tube([C - Z * 0.27, C - Z * 0.09, C + Z * 0.09, C + Z * 0.27], [0.012, 0.21, 0.21, 0.012], 'core', VIOLET, n=6, up=X,
           mat=CRYSTAL, capk=0.5)
    b.tube([C - Z * 0.16, C, C + Z * 0.16], [0.01, 0.10, 0.01], 'core', VCORE, n=6, up=Y, mat=CORE, capk=0.5)
    # its sockets, a spindle to the top and bottom of the shell, and two pipes
    for sg in (1, -1):
        b.tube([C + Z * sg * 0.23, C + Z * sg * 0.27, C + Z * sg * 0.31, C + Z * sg * 0.33], [0.085, 0.10, 0.10, 0.06], 'body',
               lambda t, th, co: mix(SILVER_D, PURPLE_D, ss(0.3, 0.6, t)), n=10, up=X, mat=JOINT, capk=0.1)
        b.tube([C + Z * sg * 0.33, C + Z * sg * 0.56], [0.04, 0.05], 'body', GUNM, n=8, up=X, mat=JOINT)
    for s in (1, -1):
        b.side = s
        b.tube([C + V((-0.05, 0.10, 0.31)), C + V((0.10, 0.24, 0.30)), C + V((0.22, 0.26, 0.10)), C + V((0.33, 0.16, 0.0))],
               [0.022] * 4, 'body', mix(GUNM, SILVER_D, 0.4), n=6, k=9, mat=JOINT)
        b.tube([C + V((-0.08, 0.09, -0.31)), C + V((-0.22, 0.20, -0.22)), C + V((-0.30, 0.14, -0.05))],
               [0.026] * 3, 'body', mix(GUNM, PURPLE_D, 0.4), n=6, k=7, mat=JOINT)
    b.side = 1

# ------------------------------------------------------------------ eye housing
NTEETH, NIRIS = 36, 12

def build_eye(b):
    bone('gear', C + X * 0.33, C + X * 0.45, 'body')
    bone('iris', C + X * 0.52, C + X * 0.62, 'body')
    bone('lens', C + X * 0.56, C + X * 0.68, 'body')
    # rim, geared ring (turns), silver cap, purple bezel
    revx(b, [(R * cos(radians(62)), R * sin(radians(62)))] + arc(61.5, 56.5, R * 1.045, k=3) + [(1.0 * R * cos(radians(56)), R * sin(radians(56)))],
         'body', lambda t, th, co: mix(SILVER_D, SILVER_L, ss(0.0, 0.5, t) * ss(1.0, 0.6, t)), n=72)
    revx(b, arc(56.5, 49.5, R * 1.02, k=3), 'gear',
         lambda t, th, co: mix(DARK, BRASS, 0.85 * (sin(th * NTEETH) > 0.0) * ss(0.0, 0.3, t) * ss(1.0, 0.7, t)), n=144, mat=RING,
         mod=lambda t, th: 1 + 0.012 * (sin(th * NTEETH) > 0.0))
    revx(b, [(1.0 * R * cos(radians(50)), R * sin(radians(50)))] + arc(49, 30.5, R * 1.055, k=8) + [(1.03 * R * cos(radians(30)), 1.03 * R * sin(radians(30)))],
         'body', lambda t, th, co: mix(mix(SILVER, SILVER_L, 0.5 + 0.5 * sin(th + 1.0)), SILVER_D, max(ss(0.1, 0.0, t), 0.6 * ss(0.03, 0.0, abs(t - 0.55)))), n=72)
    revx(b, [(1.03 * R * cos(radians(30)), 1.03 * R * sin(radians(30)))] + arc(29, 24.5, R * 1.085, k=4) + [(1.05 * R * cos(radians(24)), 1.05 * R * sin(radians(24)))],
         'body', lambda t, th, co: mix(PURPLE_D, PURPLE_L, ss(0.0, 0.5, t) * ss(1.0, 0.5, t)), n=48)
    # iris: twelve identical leaves with dark gaps (turns in steps of one leaf)
    revx(b, arc(24, 17, R * 1.055, k=4), 'iris',
         lambda t, th, co: mix(mix(SILVER_D, PURPLE, 0.35 + 0.5 * t), DARK, ss(0.90, 0.99, abs(cos(th * NIRIS / 2)))), n=96, mat=RING)
    # lens: a faceted glowing dome with a pale heart
    lx = 1.055 * R * cos(radians(17)); lr = 1.055 * R * sin(radians(17))
    revx(b, [(lx - 0.01, lr), (lx + 0.035, lr * 0.86), (lx + 0.06, lr * 0.62)], 'lens', VIOLET, n=10, mat=GEM)
    revx(b, [(lx + 0.06, lr * 0.62), (lx + 0.075, lr * 0.36)], 'lens', VIOLET, n=10, mat=GEM, caps=(False, True), capk=0.15)
    revx(b, [(lx + 0.074, lr * 0.30), (lx + 0.084, lr * 0.16)], 'lens', mix(VIOLET, VCORE, 0.6), n=10, mat=GEM, caps=(False, True), capk=0.2)

CLAMPS = (42.0, -42.0)   # round the eye's axis, on the left side; the mirror gives the other two
CLAMP_OPEN = {}          # bone -> hinge axis

def build_clamp(b, s, psi):
    """A silver clamp tab lying over the geared ring, hinged at its outer end."""
    name = 'clamp.%s%s' % ('U' if psi > 0 else 'D', '.L' if s > 0 else '.R')
    p0, p1, p2 = P(69, psi, R * 1.04), P(57, psi, R * 1.075), P(44, psi, R * 1.085)
    nrm = (p1 - C).normalized()
    bone(name, p0, p2, 'body', s)
    ax = (p2 - p0).cross(nrm).normalized()
    CLAMP_OPEN[name] = V((ax.x, ax.y * s, ax.z)) * s
    b.tube([p0, p0.lerp(p1, 0.55), p1, p1.lerp(p2, 0.6), p2], [(0.034, 0.02), (0.038, 0.024), (0.075, 0.03), (0.055, 0.027), (0.028, 0.014)], name,
           lambda t, th, co: mix(mix(SILVER_L, SILVER_D, ss(0.4, 1.0, abs(cos(th)))), GUNM, 0.6 * ss(0.03, 0.0, abs(t - 0.38))), up=nrm, e=5, n=12, capk=0.3)
    b.blob(P(47, psi, R * 1.105), (p2 - p1).normalized() * 0.014, 0.012, 0.01, name, VIOLET, up=nrm, n=8, k=4, mat=GLOW)

# ------------------------------------------------------------------ bands
def band_hw(u):
    """Half width of a band along its length u = 0 (pointed front end over the eye housing) .. 1 (rear end)."""
    return 0.012 + 0.15 * ss(0.0, 0.16, u) - 0.07 * ss(0.55, 1.0, u)

def build_band(b, f0, f1, gem_at, name, wk=1.0):
    """A silver band with purple borders in the plane of symmetry, from phi = f0 to f1, with a crystal."""
    K = 26
    us = [i / (K - 1) for i in range(K)]
    pts = [Q(f0 + (f1 - f0) * u, R * 1.03 + 0.03 * ss(0.3, 0.0, u)) for u in us]

    def col(t, th, co):
        e = abs(co.y) / (wk * band_hw(t))
        c = mix(SILVER_L, SILVER, 0.5 + 0.5 * sin(t * 9.0))
        c = mix(c, SILVER_D, 0.7 * ss(0.018, 0.0, abs(t - 0.52)))
        return mix(c, mix(PURPLE, PURPLE_D, ss(0.85, 1.0, e)), ss(0.60, 0.68, e))
    b.tube(pts, [(0.024, wk * band_hw(u)) for u in us], 'body', col, up=Y, e=5, n=20, capk=0.2)
    p = Q(gem_at, R * 1.056)
    bone(name, p - (p - C).normalized() * 0.03, p + (p - C).normalized() * 0.08, 'body')
    gem(b, p, p - C, Q(gem_at + 5) - Q(gem_at), 0.17 * wk, 0.10 * wk, name, 'body')

# ------------------------------------------------------------------ halo ring and sensor vanes
TILT = Ry(radians(14)).to_3x3()     # the halo's plane: its rear is raised
UPH = TILT @ Z
RR = 0.775

def hr(az):
    """Radius of the halo at azimuth az degrees: it closes in on the eye housing toward its front ends."""
    return RR - 0.125 * ss(72.0, 36.0, az)

def hp(az, r=None, dz=0.0):
    r = hr(az) if r is None else r
    return C + TILT @ V((r * cos(radians(az)), r * sin(radians(az)), dz))

def htan(az):
    return TILT @ V((-sin(radians(az)), cos(radians(az)), 0))

def hrad(az):
    return TILT @ V((cos(radians(az)), sin(radians(az)), 0))

HALO0, HALO1 = 35.0, 180.0
VANES = []      # (bone, side, deploy angle in radians about UPH, order, mirrored tilt axis, tilt angle)
CLUSTERS = (('F', 86.0), ('B', 147.0))
VANE_LEN = 0.40

def build_halo_side(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    K = 40
    us = [i / (K - 1) for i in range(K)]
    az = lambda u: HALO0 + (HALO1 - HALO0) * u

    def rad(u):
        return (0.012 + 0.018 * ss(0.0, 0.10, u), 0.012 + 0.066 * ss(0.0, 0.12, u) - 0.022 * ss(0.35, 0.75, u))

    def col(t, th, co):
        a = az(t)
        edge = ss(0.72, 0.86, abs(sin(th)))
        plate = mix(SILVER_L, SILVER, 0.5 + 0.5 * sin(a * 0.21))
        c = mix(plate, PURPLE, edge)
        c = mix(c, mix(PURPLE, PURPLE_D, 0.3 + 0.5 * edge), ss(98.0, 102.0, a) * ss(134.0, 130.0, a))
        c = mix(c, SILVER_D, 0.6 * max(ss(2.0, 0.0, abs(a - 72.0)), ss(2.0, 0.0, abs(a - 160.0))))
        return mix(c, SILVER_D, 0.35 * ss(0.3, 1.0, -cos(th)))       # the inner face, toward the shell, is in shade
    b.tube([hp(az(u)) for u in us], [rad(u) for u in us], 'halo', col, up=UPH, e=5, n=14, caps=(True, False), capk=0.6)
    # a crystal on the pointed front plate
    name = 'gem.halo' + sfx
    p = hp(53.0, hr(53.0) + 0.031)
    bone(name, p - hrad(53.0) * 0.03, p + hrad(53.0) * 0.08, 'halo', s)
    gem(b, p, hrad(53.0), htan(53.0), 0.11, 0.045, name, 'halo')
    # sensor vanes: two clusters of three blades, folded flat along the ring, hinged at their front ends
    for cn, azc in CLUSTERS:
        for j in (-1, 0, 1):
            a = azc + 5.5 * j
            name = 'vane.%s%d%s' % (cn, j + 1, sfx)
            piv = hp(a, hr(a) + 0.036 + 0.013 * (j + 1))
            td = htan(a)
            bone(name, piv, piv + td * VANE_LEN, 'halo', s)
            VANES.append((name, s, -radians(90.0 - 30.0 * j), (0 if cn == 'F' else 3) + j + 1, V((td.x, td.y * s, td.z)), s * radians(30.0 * j)))
            b.blob(piv, UPH * 0.034, 0.018, 0.018, name, GUNM, up=td, n=8, k=5, mat=JOINT)
            b.tube([piv - td * 0.02, piv + td * 0.05, piv + td * VANE_LEN * 0.62, piv + td * VANE_LEN],
                   [(0.006, 0.018), (0.009, 0.040), (0.008, 0.034), (0.003, 0.006)], name,
                   lambda t, th, co: mix(mix(SILVER_L, SILVER_D, ss(0.5, 1.0, abs(sin(th)))), PURPLE, ss(0.56, 0.62, t)),
                   up=UPH, e=4, n=10, capk=0.5)
            b.tube([piv + td * VANE_LEN * 0.66, piv + td * VANE_LEN * 0.93], [(0.0085, 0.012), (0.005, 0.004)], name, VIOLET,
                   up=UPH, e=2, n=8, mat=GLOW, capk=0.5)
    b.side = 1

# ------------------------------------------------------------------ thrusters, horns
FL0 = -0.24          # the flame's inner end, deep in the port's funnel

def build_rear(b):
    """The main thruster port in the back of the sphere: purple collar, silver ring with a cyan line, a dark
    funnel reaching into the shell. The exhaust flame rests hidden inside the funnel and slides out in flight."""
    revx(b, [(-0.485, 0.325), (-0.52, 0.345), (-0.56, 0.335), (-0.585, 0.305)], 'body',
         lambda t, th, co: mix(PURPLE_D, PURPLE_L, ss(0.0, 0.5, t) * ss(1.0, 0.6, t)), n=48)
    revx(b, [(-0.575, 0.305), (-0.63, 0.30), (-0.70, 0.275), (-0.725, 0.25), (-0.73, 0.215)], 'body',
         lambda t, th, co: mix(mix(SILVER_L, SILVER_D, ss(0.3, 1.0, t)), CYAN, ss(0.035, 0.015, abs(t - 0.27))), n=48)
    revx(b, [(-0.73, 0.215), (-0.70, 0.19), (-0.60, 0.165), (-0.20, 0.155)], 'body',
         lambda t, th, co: mix(mix(PURPLE_D, VIOLET, 0.25), DARK, ss(0.0, 0.35, t)), n=32, mat=JOINT, caps=(False, True), capk=0.0)
    bone('flame', C + X * FL0, C + X * (FL0 - 0.3), 'body')
    fx = lambda x: C + X * x
    b.tube([fx(FL0), fx(FL0 - 0.10), fx(FL0 - 0.24), fx(FL0 - 0.36)], [0.10, 0.135, 0.10, 0.012], 'flame', VIOLET, up=Z, n=14, k=9,
           mat=GLOW, capk=1.0)
    b.tube([fx(FL0 - 0.01), fx(FL0 - 0.08), fx(FL0 - 0.18), fx(FL0 - 0.27)], [0.055, 0.075, 0.05, 0.008], 'flame', VCORE, up=Z, n=10, k=7,
           mat=CORE, capk=1.0)

NOZZLES = (('nozzle.R', -95.0, 1), ('nozzle.F', 28.0, 1), ('nozzle.B', 150.0, 1))    # 120 degrees apart, as in the keyframe

def build_nozzle(b, name, az, s):
    """A small manoeuvring nozzle under the sphere, pointing down and outward: collar, finned barrel, glowing bore."""
    b.side = s
    el = radians(-43.0)
    d = V((cos(el) * cos(radians(az)), cos(el) * sin(radians(az)), sin(el)))
    at = lambda r: C + d * (0.50 + (r - 0.50) * 1.3)
    bone(name, at(0.50), at(0.80), 'body', s)
    b.tube([at(0.50), at(0.585), at(0.60), at(0.615)], [0.185, 0.18, 0.165, 0.135], name,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.3), DARK, 0.8 * ss(0.55, 0.9, t)), n=18, capk=0.0)
    b.tube([at(0.61), at(0.64), at(0.79), at(0.815)], [0.13, 0.136, 0.122, 0.11], name,
           lambda t, th, co: mix(mix(SILVER_D, SILVER_L, 0.75 * (sin(th * 8) > 0.2) * ss(0.02, 0.2, t) * ss(0.95, 0.7, t)), GUNM, 0.25 + 0.5 * ss(0.75, 1.0, t)), n=48,
           k=9, mod=lambda t, th: 1 + 0.13 * (sin(th * 8) > 0.2) * ss(0.02, 0.2, t) * ss(0.95, 0.7, t), caps=(False, False))
    b.tube([at(0.815), at(0.81), at(0.72)], [0.11, 0.088, 0.075], name, DARK, n=16, mat=JOINT, caps=(False, True), capk=0.0)
    b.blob(at(0.745), d * 0.02, 0.07, 0.07, name, VIOLET, n=10, k=5, mat=GLOW)
    b.side = 1

def build_horn(b, s):
    """A horn antenna on the upper rear of the shell, on a silver plate with a crystal."""
    b.side = s
    name = 'horn' + ('.L' if s > 0 else '.R')
    hb = V((-0.30, 0.52, 0.80)).normalized()
    B = C + hb * R
    hd = V((-0.62, 0.42, 0.66)).normalized()
    fw = (X - hb * X.dot(hb)).normalized()             # along the shell toward the front
    bone(name, B, B + hd * 0.36, 'body', s)
    b.blob(B + hb * 0.012 + fw * 0.07, fw * 0.17, 0.11, 0.036, 'body',
           lambda t, th, co: mix(SILVER_L, SILVER_D, ss(0.3, 1.0, abs(cos(th)))), up=hb, n=12, k=8, e=4)
    gname = 'gem.' + name
    gp = B + hb * 0.05 + fw * 0.12
    bone(gname, gp - hb * 0.03, gp + hb * 0.08, 'body', s)
    gem(b, gp, hb, fw, 0.10, 0.062, gname, 'body')
    b.tube([B - hb * 0.01 - fw * 0.02, B + hd * 0.12 + hb * 0.03, B + hd * 0.25 + hb * 0.03, B + hd * 0.38 + hb * 0.005 - fw * 0.02],
           [(0.095, 0.055), (0.08, 0.05), (0.052, 0.034), (0.008, 0.006)], name,
           lambda t, th, co: mix(mix(SILVER_L, SILVER, t), SILVER_D, ss(0.2, 1.0, -sin(th))), up=hb, e=3.2, n=12, k=11, capk=1.0)
    b.side = 1

def build(b):
    build_shell(b)
    build_eye(b)
    build_band(b, 36.0, 152.0, 63.0, 'gem.top')
    build_band(b, -37.0, -104.0, -59.0, 'gem.bottom', wk=0.72)
    bone('halo', C, C + UPH * 0.2, 'body')
    build_rear(b)
    for s in (1, -1):
        b.side = s
        for psi in CLAMPS:
            build_clamp(b, s, psi)
        b.side = 1
        build_halo_side(b, s)
        build_horn(b, s)
    for name, az, s in NOZZLES:
        build_nozzle(b, name, az, s)

# ------------------------------------------------------------------ clips
NFRAMES, SURV_FRAMES = 48, 30
GEMS = ('gem.top', 'gem.bottom', 'gem.halo.L', 'gem.halo.R', 'gem.horn.L', 'gem.horn.R')

def about(Rh, Rm):
    """World rotation that turns a child of the body by Rm in the body's own tilted frame."""
    return Rh @ Rm @ Rh.inverted()

def axis_rot(angle, axis):
    return Matrix.Rotation(angle, 4, V(axis))

def walk(f):
    """Forward flight: the eye tilted into the motion, a slow bob and wobble, the crystal turning once, the iris
    stepping three leaves, the gear working four teeth the other way and back (its painted teeth differ, so
    it may not end a partial turn round), the exhaust flame out of the rear port and
    flickering, the nozzles swung back, the horns trailing."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    u = f / NFRAMES
    d = radians
    Rh = Rx(d(2.5) * sin(w + 0.6)) @ Ry(d(9.0 + 1.8 * cos(w + 0.4)))
    fk = {
        'body': (Rh, (0.03 * sin(w - 0.8), 0, 0.06 * sin(w))),
        'core': (about(Rh, Rz(2 * pi * u)),),
        'iris': (about(Rh, Rx(2 * pi * 3 / NIRIS * u)),),
        'gear': (about(Rh, Rx(-2 * pi * 4 / NTEETH * (0.5 - 0.5 * cos(w)))),),
        'halo': (about(Rh, Rx(d(3.0) * sin(w + 1.3)) @ Ry(d(2.0) * sin(w - 0.4))),),
        'flame': (Ry(d(3.0) * sin(2 * w)), Rh.to_3x3() @ V((-0.40, 0, 0))),
    }
    scales = {'flame': 1.45 + 0.20 * sin(4 * w) + 0.10 * sin(6 * w + 1.0), 'lens': 1 + 0.12 * sin(2 * w)}
    for i, g in enumerate(GEMS):
        scales[g] = 1 + 0.22 * sin(2 * w - 2 * pi * i / len(GEMS))
    for i, (name, az, s) in enumerate(NOZZLES):
        fk[name] = (Ry(d(24.0 + 4.0 * sin(2 * w + 1.9 * i))) @ Rx(d(3.0) * sin(w + i)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['horn' + sfx] = (Ry(d(-7.0 + 3.5 * sin(w - 1.4))) @ Rx(d(2.5) * s * sin(2 * w - 0.8 + s)),)
    return fk, planted, scales

def surv_body(f):
    """Body rotation and offset of the Surveillance clip at pose frame f."""
    d = radians
    lean = curve([(0, 0, 's'), (3, -1, 's'), (9, 0.7, 'o'), (20, 0.7, 's'), (26, -0.15, 's'), (SURV_FRAMES, 0, 's')], f)
    hold = curve([(0, 0, 's'), (4, 0, 's'), (9, 1, 's'), (20, 1, 's'), (26, 0, 's'), (SURV_FRAMES, 0, 's')], f)
    Rh = Ry(d(6.0) * lean) @ Rz(d(5.0) * hold * sin((f - 9) * 2 * pi / 11.0))
    off = V((0.05 * lean, 0, 0.07 * hold + 0.008 * hold * sin(f * 2.9)))
    return Rh, off, hold

def vane_open(f, order):
    """0 folded .. 1 fanned out; the blades snap open one after the other and overshoot a little."""
    dl = 0.55 * order
    return curve([(0, 0, 's'), (3 + dl, -0.05, 's'), (7.5 + dl, 1.10, 'o'), (9.5 + dl, 1, 's'), (20 + 0.3 * order, 1, 's'),
                  (26 + 0.3 * order, -0.04, 's'), (SURV_FRAMES, 0, 's')], f)

def surveil(f):
    """Surveillance Mode: the orb draws back (0-3), then leans forward and rises while the sensor vanes fan out of
    the halo one after the other, the clamps lift off the geared ring, the iris opens six leaves and the lens
    swells (3-11); it holds and sweeps its gaze left and right while scan pulses leave the eye (9-20), then
    everything folds back into the rest pose (20-30), the geared ring running back the nine teeth it turned."""
    d = radians
    Rh, off, hold = surv_body(f)
    turn = curve([(0, 0, 's'), (3, 0, 's'), (24, 1, 's'), (SURV_FRAMES, 1, 's')], f)
    gear = curve([(0, 0, 's'), (3, 0, 's'), (13, 1, 's'), (19, 1, 's'), (28, 0, 's'), (SURV_FRAMES, 0, 's')], f)
    fk = {
        'body': (Rh, off),
        'core': (about(Rh, Rz(2 * pi * turn)),),
        'iris': (about(Rh, Rx(2 * pi * 6 / NIRIS * turn)),),
        'gear': (about(Rh, Rx(-2 * pi * 9 / NTEETH * gear)),),
        'flame': (Rx(0), (0, 0, 0)),
    }
    for name, s, ang, order, tax, tilt in VANES:
        o = vane_open(f, order)
        fk[name] = (about(Rh, axis_rot(tilt * o, tax) @ axis_rot(s * ang * o, UPH)),)
    for name, ax in CLAMP_OPEN.items():
        fk[name] = (about(Rh, axis_rot(d(30.0) * vane_open(f, 1), ax)),)
    for i, (name, az, s) in enumerate(NOZZLES):
        fk[name] = (Ry(d(-9.0) * hold),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['horn' + sfx] = (about(Rh, Rx(d(-13.0) * s * vane_open(f, 2))),)
    scales = {'lens': 1 + 0.18 * hold + 0.07 * hold * sin(f * 2.6), 'flame': 1.0}
    for i, g in enumerate(GEMS):
        scales[g] = 1 + 0.35 * hold * (0.7 + 0.3 * sin(f * 1.9 + i))
    return fk, planted, scales

LENS = V((0.66, 0, 0))     # the lens tip, from the sphere's centre

def fx_trails():
    """A glow that flares on the lens, three scan pulses that spiral out of the eye as widening cones, and glints
    swept by the vane tips as they fan out. Scene frame = pose frame + 1."""
    out = []

    def eye(f):
        Rh, off, _ = surv_body(f - 1)
        M = Rh.to_3x3()
        return C + off + M @ LENS, M @ X, M @ Y, M @ Z

    def flash(f, Rf=0.26, ph=0.0):
        E, ax, p, q = eye(f)
        a = 2 * pi * f / 3.0 + ph
        grow = min(1.0, max(0.10, (f - 5.0) / 5.0))
        return E, E + ax * 0.2 * Rf + (p * cos(a) + q * sin(a)) * Rf * grow
    out.append(dict(seg=flash, window=(5.0, 23.0), reach=1.0, fade=3.0, sparks=0.25, spark_size=1.0))
    out.append(dict(seg=lambda f: flash(f, Rf=0.13, ph=1.3), window=(5.0, 23.0), reach=1.0, fade=2.0, sparks=0, color=VCORE))

    def pulse(start, ph):
        def seg(f):
            E, ax, p, q = eye(f)
            u = (f - start) / 5.0
            a = 2 * pi * (f - start) / 4.0 + ph
            c = E + ax * (0.05 + 0.62 * u)
            return c - ax * 0.30 * (0.3 + u), c + (p * cos(a) + q * sin(a)) * (0.12 + 0.50 * u)
        return seg
    for i, start in enumerate((10.0, 13.5, 17.0)):
        for j in range(4):
            out.append(dict(seg=pulse(start, pi / 2 * j + 0.9 * i), window=(start, start + 5.0), reach=0.38, fade=3.4, sparks=0,
                            color=VCORE if j % 2 else VIOLET))
    for name, s, ang, order, tax, tilt in VANES:
        t0 = 4.5 + 0.55 * order
        out.append(dict(bone=name, window=(t0, t0 + 5.5), reach=0.42, fade=3.5, sparks=0.09, spark_size=0.8))
    return out

def violet_bloom(path):
    """The kit's bloom, limited to very bright saturated violet pixels (the lens, the scan pulses, the crystals):
    the stock one also blooms the sun's highlights on the pale silver and the glass. Kept weak: at the stock strength
    the crystal inside the shell and the painted lens washed out to pink-white in every Attack frame."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.90) / 0.10, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.22) / 0.2, 0, 1)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 1:2] * 1.18) & (a[:, :, 0:1] > a[:, :, 1:2] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.30), (16, 0.25), (40, 0.15)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom


# ------------------------------------------------------------------ Idle and Surveillance Mode (the mode clips)
IDLE_FRAMES, ENTER_FRAMES, SIDLE_FRAMES, LEAVE_FRAMES = 48, 36, 48, 30
MODE_LEAN, MODE_RISE = 4.0, 0.06      # degrees nose down and metres up in the locked stance
SIDES = ((1, '.L'), (-1, '.R'))

def orb(Rh, off, vane=lambda order: 0.0, clamp=0.0, horn=0.0, nozzle=0.0, core=0.0, iris=0.0, gear=0.0, lens=1.0,
        gem=lambda i: 1.0, halo=None, horn_sway=lambda s: Rx(0), nozzle_sway=lambda i: Rx(0)):
    """Keys every animated bone of the orb. Rh, off: the body's rotation and offset. vane(order), clamp, horn and
    nozzle are 0 (folded, rest) .. 1 (surveillance stance); core, iris and gear are turns in radians; lens and
    gem(i) are scales; halo is an extra rotation of the halo in the body's frame (only with folded vanes)."""
    d = radians
    Mh = Rx(0) if halo is None else halo
    fk = {'body': (Rh, off),
          'core': (about(Rh, Rz(core)),),
          'iris': (about(Rh, Rx(iris)),),
          'gear': (about(Rh, Rx(gear)),),
          'halo': (about(Rh, Mh),),
          'flame': (Rx(0), (0, 0, 0))}
    Rv = Rh @ Mh
    for name, s, ang, order, tax, tilt in VANES:
        o = vane(order)
        fk[name] = (about(Rv, axis_rot(tilt * o, tax) @ axis_rot(s * ang * o, UPH)),)
    for name, ax in CLAMP_OPEN.items():
        fk[name] = (about(Rh, axis_rot(d(30.0) * clamp, ax)),)
    for i, (name, az, s) in enumerate(NOZZLES):
        fk[name] = (Ry(d(-9.0) * nozzle) @ nozzle_sway(i),)
    for s, sfx in SIDES:
        fk['horn' + sfx] = (about(Rh, Rx(d(-13.0) * s * horn) @ horn_sway(s)),)
    scales = {'lens': lens, 'flame': 1.0}
    for i, g in enumerate(GEMS):
        scales[g] = gem(i)
    return fk, planted, scales

def mode(u, vane=None, clamp=None, lens=None, lean=0.0, rise=0.0, yaw=0.0, back=0.0, **kw):
    """The pose between the rest pose (u = 0) and the surveillance stance (u = 1): the orb a little higher and nose
    down, the twelve sensor vanes fanned out of the halo, the four clamps lifted off the geared ring, the horns
    splayed, the nozzles swung forward, the iris turned six leaves open, the lens and the crystals swollen.
    lean (degrees), rise, back (metres) and yaw (degrees) are added motion; vane, clamp and lens override u."""
    d = radians
    Rh = Rz(d(yaw)) @ Ry(d(MODE_LEAN * u + lean))
    kw.setdefault('gem', lambda i: 1 + 0.25 * u)
    return orb(Rh, (-back, 0, MODE_RISE * u + rise), vane=vane or (lambda order: u), clamp=u if clamp is None else clamp,
               horn=u, nozzle=u, iris=pi * u + kw.pop('iris', 0.0), gear=-2 * pi * 9 / NTEETH * u + kw.pop('gear', 0.0),
               lens=1 + 0.18 * u if lens is None else lens, **kw)

def idle(f):
    """Hovering loop from and to the rest pose: a slow bob and tilt, the halo and the horns swaying after it, the
    crystal turning once, the crystals pulsing one after the other, the nozzles trimming, and one small gesture:
    the iris turns a leaf and back while the lens swells (frames 14-30), as if the eye refocused."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    focus = curve([(0, 0, 's'), (14, 0, 's'), (19, 1, 's'), (25, 1, 's'), (30, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    Rh = Rx(d(1.6) * sin(w)) @ Ry(d(2.2) * osc(w, 0.7)) @ Rz(d(2.0) * osc(w, 1.9))
    return orb(Rh, (0, 0, 0.04 * sin(w)), core=w, iris=2 * pi / NIRIS * focus, gear=-2 * pi * 2 / NTEETH * focus,
               lens=1 + 0.05 * (1 - cos(2 * w)) / 2 + 0.14 * focus,
               gem=lambda i: 1 + 0.18 * osc(2 * w, 2 * pi * i / len(GEMS)) * (1 if i else 1),
               halo=Rx(d(2.4) * osc(w, 0.9)) @ Ry(d(1.6) * osc(w, 1.6)),
               horn_sway=lambda s: Ry(d(3.0) * osc(w, 1.2)) @ Rx(d(2.0) * s * osc(2 * w, 0.6 + s)),
               nozzle_sway=lambda i: Ry(d(3.0) * osc(w, 2.1 * i)) @ Rx(d(2.0) * osc(2 * w, 1.3 * i)))

def surveillance_enter(f):
    """Rest pose to the stance: the orb draws back and dips (0-5), surges up and forward (5-12) while the vanes
    snap out of the halo one after the other with a little overshoot (6-20), the clamps lift off the geared ring
    with a click (17-23), the iris opens and the lens flares (16-27), and the orb locks with a small bounce."""
    N = ENTER_FRAMES
    u = curve([(0, 0, 's'), (5, -0.12, 's'), (13, 1.12, 'o'), (20, 0.96, 's'), (27, 1.02, 's'), (N, 1, 's')], f)
    lean = curve([(0, 0, 's'), (5, -4.5, 's'), (12, 3.0, 'o'), (20, 0, 's'), (24, 1.2, 's'), (N, 0, 's')], f)
    back = curve([(0, 0, 's'), (5, 0.06, 's'), (12, -0.03, 'o'), (22, 0, 's'), (N, 0, 's')], f)

    def vane(order):
        s = 6.0 + 0.9 * order
        return curve([(0, 0, 's'), (s - 2, -0.05, 's'), (s + 4, 1.10, 'o'), (s + 6.5, 1, 's'), (N, 1, 's')], f)
    clamp = curve([(0, 0, 's'), (15, 0, 's'), (17, -0.12, 's'), (21, 1.15, 'o'), (24, 1, 's'), (N, 1, 's')], f)
    turn = curve([(0, 0, 's'), (10, 0, 's'), (26, 1, 's'), (N, 1, 's')], f)
    glow = curve([(0, 0, 's'), (16, 0.1, 's'), (23, 1.9, 'o'), (30, 1, 's'), (N, 1, 's')], f)
    fk, foot, scales = mode(u, vane=vane, clamp=clamp, lens=1 + 0.18 * glow, lean=lean, back=back,
                            gem=lambda i: 1 + 0.25 * curve([(0, 0, 's'), (12 + i, 0, 's'), (18 + i, 1.6, 'o'), (26 + i, 1, 's'), (N, 1, 's')], f))
    Rh = fk['body'][0]
    fk['iris'] = (about(Rh, Rx(pi * turn)),)
    fk['gear'] = (about(Rh, Rx(-2 * pi * 9 / NTEETH * turn)),)
    return fk, foot, scales

def surveillance_idle(f):
    """The locked stance, watching: the orb barely bobs, sweeps its gaze slowly left and right, the vanes ripple
    round the halo like feelers, the iris works a leaf to and fro, the lens and the crystals pulse, the crystal
    inside turns once."""
    w = 2 * pi * f / SIDLE_FRAMES
    return mode(1.0, vane=lambda order: 1 + 0.07 * osc(2 * w, 2 * pi * order / 6.0), lean=1.0 * osc(w, 0.8),
                rise=0.018 * sin(w), yaw=6.0 * sin(w), core=w, iris=2 * pi / NIRIS * sin(w), gear=-2 * pi * 2 / NTEETH * sin(w),
                lens=1.18 + 0.07 * (1 - cos(2 * w)) / 2, gem=lambda i: 1.25 + 0.16 * osc(2 * w, 2 * pi * i / len(GEMS)),
                clamp=1 + 0.06 * osc(2 * w, 1.0))

def surveillance_leave(f):
    """The stance back to the rest pose: the vanes flare once and fold into the halo in reverse order (0-15), the
    clamps snap down onto the ring (13-18), the iris closes and the lens dims, the orb sinks back, nods and settles."""
    N = LEAVE_FRAMES
    u = curve([(0, 1, 's'), (4, 1.10, 's'), (16, -0.10, 's'), (23, 0.04, 's'), (N, 0, 's')], f)
    lean = curve([(0, 0, 's'), (4, -2.0, 's'), (16, 3.0, 's'), (23, -0.8, 's'), (N, 0, 's')], f)

    def vane(order):
        s = 3.0 + 0.8 * (5 - order)
        return curve([(0, 1, 's'), (s, 1.07, 's'), (s + 5, -0.05, 'i'), (s + 7.5, 0, 's'), (N, 0, 's')], f)
    clamp = curve([(0, 1, 's'), (11, 1.1, 's'), (15, -0.10, 'i'), (18, 0, 's'), (N, 0, 's')], f)
    turn = curve([(0, 1, 's'), (3, 1, 's'), (18, 0, 's'), (N, 0, 's')], f)
    glow = curve([(0, 1, 's'), (4, 1.4, 's'), (16, 0, 's'), (N, 0, 's')], f)
    fk, foot, scales = mode(u, vane=vane, clamp=clamp, lens=1 + 0.18 * glow, lean=lean, gem=lambda i: 1 + 0.25 * glow)
    Rh = fk['body'][0]
    fk['iris'] = (about(Rh, Rx(pi * turn)),)
    fk['gear'] = (about(Rh, Rx(-2 * pi * 9 / NTEETH * turn)),)
    return fk, foot, scales

def enter_trails():
    """Glints swept by the vane tips as they snap out. The names and orders are those build_halo_side gives the
    vanes (VANES is still empty when UNIT is put together). Scene frame = pose frame + 1."""
    out = []
    for s, sfx in SIDES:
        for ci, (cn, azc) in enumerate(CLUSTERS):
            for j in (0, 1, 2):
                t0 = 7.0 + 0.9 * (3 * ci + j)
                out.append(dict(bone='vane.%s%d%s' % (cn, j, sfx), window=(t0, t0 + 6.0), reach=0.42, fade=3.5, sparks=0.06, spark_size=0.8))
    return out

UNIT = dict(
    slug='stealth_eye_orb',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/stealth_eye_orb_idle.png',
    describe='a small hovering alien reconnaissance probe: a glass sphere with a violet crystal inside, a silver eye housing with a glowing violet lens on the front, silver bands with purple borders and violet diamond crystals, a silver and purple halo ring round its back, two silver horn antennae and three small grey thruster nozzles underneath',
    paint_style='clear pale blue faceted glass shell over a glowing violet crystal and grey machinery, polished silver-white armour bands and eye housing with fine panel lines, violet-purple trim borders, a dark geared ring round the eye, glowing violet diamond crystals and lens, gunmetal thruster nozzles.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=4.0),
           'Attack': dict(frames=SURV_FRAMES, pose=surveil),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'SurveillanceEnter': dict(frames=ENTER_FRAMES, pose=surveillance_enter),
           'SurveillanceIdle': dict(frames=SIDLE_FRAMES, pose=surveillance_idle, loop=True),
           'SurveillanceLeave': dict(frames=LEAVE_FRAMES, pose=surveillance_leave)},
    fx=[dict(clip='Attack', color=VIOLET, trails=fx_trails()),
        dict(clip='SurveillanceEnter', color=VIOLET, trails=enter_trails())],
)
run(UNIT, __file__)
