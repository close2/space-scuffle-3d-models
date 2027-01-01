"""Sky Bastion (sky_bastion, Automaton Directorate). Run: ../kit/unit.sh sky_bastion stills clip=Walk clip=Attack

A heavy twin-fan gunship at hover height: a boxy fuselage (tail boom, wide mid section with shoulder boxes and a
blue spine, tapered nose with a grey snout), a ducted lift fan on a stub arm at each side (the nacelle tilts about
its arm, the twelve-bladed rotor spins inside), sensor clusters with cyan lenses, a twin-tube rocket pod at each
side of the nose (each holds a rocket on its own bone, which really leaves the tube in the attack), a multi-tube
chin pod, canted ventral fins, tail stubs, two tail thrusters and landing skids. It flies: no legs, all FK.

The rotors and the inside of the ducts are never painted (paint=False): the rotor turns a whole number of blade
steps per loop and a projected painting would differ from blade to blade and pop at the loop."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees

# ------------------------------------------------------------------ colours and materials
YEL = L(0.86, 0.65, 0.17); YEL_D = L(0.66, 0.47, 0.11); YEL_L = L(0.95, 0.77, 0.30)
BLUE = L(0.23, 0.33, 0.56); BLUE_D = L(0.15, 0.22, 0.40); BLUE_L = L(0.36, 0.47, 0.70)
STEEL = L(0.46, 0.46, 0.45); STEEL_L = L(0.62, 0.62, 0.60); STEEL_D = L(0.30, 0.30, 0.31)
GUN = L(0.21, 0.22, 0.24); GUN_L = L(0.34, 0.35, 0.37); BLACK = L(0.07, 0.07, 0.08)
ORANGE = L(0.90, 0.36, 0.12)
CYAN = L(0.35, 0.92, 1.0); CYAN_L = L(0.80, 1.0, 1.0)
FIRE_C = (1.0, 0.16, 0.02); FIRE_L = (1.0, 0.70, 0.30)       # linear: rocket flame and its pale core
PLATE, DARK, GLOWM, ROTOR, CORE = range(5)
MATS = [
    dict(name='Plate', rough=0.5, coat=0.1, metallic=0.45),
    dict(name='Gunmetal', rough=0.38, coat=0.1, metallic=0.85),
    dict(name='Glow', color=L(0.22, 0.74, 0.86), emit=2.0, rough=0.3),     # dimmed: flat neon beside the painted plates
    dict(name='Rotor', rough=0.4, coat=0.1, metallic=0.8, paint=False),
    dict(name='GlowCore', color=CYAN_L, emit=3.5, rough=0.3),
    dict(name='Mount', color=L(0.20, 0.205, 0.22), rough=0.42, coat=0.0, metallic=0.8),        # defender mode geometry (unpainted)
    dict(name='MountPaint', color=L(0.72, 0.52, 0.12), rough=0.55, coat=0.0, metallic=0.3),
    dict(name='MountGlow', color=L(0.10, 0.50, 0.62), emit=0.9, rough=0.3),   # the bore: dim, or it blooms into a white dot while the cannon grows
]
MOUNT, MOUNTP, MGLOW = 5, 6, 7
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 2.2            # height of the fuselage axis: the skids hover about 1.35 above the ground

STRETCH = 1.3      # the nose (x > 0.42) and the tail boom (x < -0.55) are drawn this much longer than first laid out

def SX(x):
    """Fuselage station x of the first layout -> world x."""
    return 0.42 + (x - 0.42) * STRETCH if x > 0.42 else -0.55 + (x + 0.55) * STRETCH if x < -0.55 else x

def P(x, y, z):
    """World point from fuselage coordinates (x a station of the first layout, z above the fuselage axis)."""
    return V((SX(x), y, ZC + z))

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth. The ring of a fan duct is 3.5 units
    round, wider than the atlas itself, so its end would leave the unit square and wrap onto its start. Cut such
    charts into strips along face boundaries first. (Copied from flying_saucer.)"""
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

# ------------------------------------------------------------------ helpers
def hazard(freq=9.0, a=YEL, c=BLACK):
    """Diagonal warning stripes in world space (the paint-over sharpens them)."""
    return lambda t, th, co: a if ((co.x + co.z + abs(co.y)) * freq) % 1.0 < 0.55 else c

def edge(c, r=None, e0=0.78):
    """Plate colour with a worn lighter border."""
    r = mix(c, STEEL_L, 0.45) if r is None else r
    return lambda t, th, co: mix(c, r, max(ss(e0, 0.98, abs(cos(th))), ss(0.44, 0.5, abs(t - 0.5))))

def box(b, p0, p1, a, c, bone_, color, up=Z, e=6, n=16, mat=PLATE, k=2, bev=0.2):
    """A rounded-edge slab from p0 to p1: a across, c along `up`, flat bevelled ends."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(min(a, c) * bev, ln * 0.3)
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    rad = [(a - bl, c - bl * min(1, c / a))] + [(a, c)] * k + [(a - bl, c - bl * min(1, c / a))]
    b.tube([p0.lerp(p1, t) for t in ts], rad, bone_, color, n=n, up=up, e=e, mat=mat, capk=0.03)

def cyl(b, p0, p1, r, bone_, color, up=Z, n=14, mat=DARK, rings=0, k=2, bev=0.15):
    """A cylinder with flat ends and optional raised rings."""
    mod = (lambda t, th: 1 + 0.07 * ss(0.55, 0.9, sin(t * pi * rings) ** 2)) if rings else None
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(r * bev, ln * 0.3)
    k = max(k, rings * 6 + 1) if rings else k
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    b.tube([p0.lerp(p1, t) for t in ts], [r - bl] + [r] * k + [r - bl], bone_, color, n=n, up=up, mat=mat, capk=0.03, mod=mod)

def rivet(b, p, nrm, bone_, r=0.02, color=STEEL_L, mat=PLATE):
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    b.blob(V(p), ax * r, r, r * 0.7, bone_, color, up=nrm, n=6, k=4, mat=mat)

def lens(b, p, r, bone_, hood=GUN_L):
    """A cyan lens looking forward out of a round housing."""
    p = V(p)
    cyl(b, p - X * r * 1.8, p + X * r * 0.3, r * 1.45, bone_, lambda t, th, co: mix(hood, GUN, ss(0.6, 0.9, t)), n=12)
    b.blob(p + X * r * 0.3, Y * r, r, r * 0.5, bone_, CYAN, up=X, n=12, k=6, mat=GLOWM)
    b.blob(p + X * r * 0.55, Y * r * 0.45, r * 0.45, r * 0.3, bone_, CYAN_L, up=X, n=8, k=5, mat=CORE)

# ------------------------------------------------------------------ fuselage
# Fuselage coordinates: x forward, y left, z above the fuselage axis. The mid section is 1.2 wide and 1.0 deep
# (1.95 wide over the shoulder boxes), the tail boom 0.92 x 0.74, the nose tapers to a 0.76 x 0.60 snout.
def nose_col(t, th, co):
    x, y, z = co.x, abs(co.y), co.z - ZC
    if x > SX(1.50):
        return STEEL_D
    if z < -0.34:
        return mix(STEEL_D, GUN, 0.4)
    return mix(YEL, YEL_D, 0.35 * (x < SX(0.84)) + 0.2 * ss(0.05, -0.34, z))

def tail_col(t, th, co):
    x, z = co.x, co.z - ZC
    if z < -0.17:
        return mix(STEEL_D, GUN, 0.3)
    seg = int((x + 1.6) / 0.35) % 2
    return mix(mix(YEL, YEL_D, 0.3 * seg), STEEL_D, 0.8 * (abs((x + 1.6) % 0.35) < 0.025))

def shoulder_col(t, th, co):
    x, z = co.x, co.z - ZC
    if z < -0.30:
        return STEEL_D
    return mix(YEL, YEL_D, 0.3 * (x < -0.30))

def slats(axis, freq, a=GUN_L, c=BLACK):
    """Vent slats across world axis `axis` (0 = x, 2 = z)."""
    return lambda t, th, co: a if (co[axis] * freq) % 1.0 < 0.5 else c

def build_fuselage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', P(0, 0, 0), P(0.4, 0, 0), 'root')
    # mid section: dark core, belly pan, blue spine with an octagonal hatch, a vent box and a front tab
    box(b, P(-0.62, 0, 0), P(0.50, 0, 0), 0.60, 0.50, 'hull', edge(STEEL_D), k=3)
    box(b, P(-0.50, 0, -0.49), P(0.45, 0, -0.49), 0.44, 0.08, 'hull', edge(GUN, GUN_L), mat=DARK)
    box(b, P(-0.58, 0, 0.52), P(0.56, 0, 0.52), 0.40, 0.10, 'hull', edge(BLUE, BLUE_L), k=3)
    box(b, P(-0.20, 0, 0.635), P(0.24, 0, 0.635), 0.26, 0.055, 'hull', edge(STEEL, STEEL_L), e=3.2)
    box(b, P(-0.10, 0, 0.70), P(0.14, 0, 0.70), 0.15, 0.025, 'hull', edge(STEEL_L, STEEL), e=3.2)
    box(b, P(-0.54, 0, 0.625), P(-0.28, 0, 0.625), 0.25, 0.06, 'hull', slats(0, 26, GUN, STEEL_D))
    box(b, P(0.34, 0, 0.615), P(0.52, 0, 0.615), 0.11, 0.045, 'hull', edge(STEEL_D, STEEL))
    for x, y in ((-0.13, 0.19), (-0.13, -0.19), (0.17, 0.19), (0.17, -0.19)):
        rivet(b, P(x, y, 0.69), Z, 'hull', r=0.028)
    # nose: tapered shell with chamfered upper edges, grey snout with a brow, chin bracket
    b.tube([P(0.42, 0, 0.0), P(0.82, 0, -0.01), P(1.25, 0, -0.06), P(1.55, 0, -0.12), P(1.72, 0, -0.15)],
           [(0.60, 0.50), (0.58, 0.485), (0.50, 0.42), (0.41, 0.34), (0.36, 0.29)], 'hull', nose_col, up=Z, e=4, n=32, k=17, capk=0.1)
    # blue trim as plates of its own (vertex colours on the shell would smear): the spine runs a little onto the
    # nose, a band goes round the nose behind the snout (build_side joins them along the chamfers)
    b.tube([P(0.48, 0, 0.485), P(0.62, 0, 0.48), P(0.74, 0, 0.47), P(0.80, 0, 0.455)], [(0.30, 0.035), (0.29, 0.035), (0.25, 0.035), (0.20, 0.03)],
           'hull', edge(BLUE, BLUE_L), up=Z, e=5, n=14, capk=0.1)
    b.tube([P(1.29, 0, -0.068), P(1.305, 0, -0.071), P(1.43, 0, -0.096), P(1.455, 0, -0.10)],
           [(0.482, 0.405), (0.508, 0.428), (0.468, 0.392), (0.44, 0.365)], 'hull',
           lambda t, th, co: mix(STEEL_D, GUN, 0.4) if co.z - ZC < -0.36 else mix(BLUE, BLUE_L, 0.4 * ss(0.8, 0.98, abs(cos(th)))), up=Z, e=4, n=32,
           capk=0.05)
    box(b, P(0.90, 0, 0.435), P(1.12, 0, 0.415), 0.13, 0.03, 'hull', edge(STEEL, STEEL_L), e=3.2)
    for y in (-0.085, 0.085):
        rivet(b, P(0.95, y, 0.468), Z, 'hull')
    box(b, P(1.52, 0, -0.14), P(1.83, 0, -0.17), 0.385, 0.305, 'hull', edge(STEEL_D, STEEL), e=5)
    box(b, P(1.78, 0, -0.03), P(1.87, 0, -0.035), 0.16, 0.10, 'hull', edge(STEEL, STEEL_L), e=4)
    box(b, P(1.62, 0, 0.165), P(1.80, 0, 0.14), 0.055, 0.03, 'hull', STEEL_D)
    box(b, P(1.36, 0, -0.47), P(1.70, 0, -0.47), 0.20, 0.10, 'hull', GUN, mat=DARK)
    # tail boom with a grey top channel, a collar at the mid section and the end block
    b.tube([P(-1.62, 0, 0.05), P(-1.58, 0, 0.05), P(-0.60, 0, 0.05), P(-0.55, 0, 0.05)],
           [(0.40, 0.32), (0.46, 0.37), (0.46, 0.37), (0.44, 0.35)], 'hull', tail_col, up=Z, e=6, n=24, k=13, capk=0.05)
    box(b, P(-1.54, 0, 0.42), P(-0.56, 0, 0.42), 0.21, 0.045, 'hull', edge(GUN_L, STEEL), k=3)
    box(b, P(-1.24, 0, 0.475), P(-0.90, 0, 0.475), 0.14, 0.035, 'hull', edge(STEEL_D, STEEL))
    box(b, P(-0.82, 0, 0.04), P(-0.56, 0, 0.04), 0.55, 0.45, 'hull', edge(STEEL_D, STEEL))
    box(b, P(-1.72, 0, 0.10), P(-1.50, 0, 0.10), 0.19, 0.31, 'hull', edge(STEEL_D, STEEL))

def build_chin(b):
    """The multi-tube rocket pod under the nose, on its own bone."""
    b.side = 1
    bone('chin', P(1.30, 0, -0.64), P(1.82, 0, -0.64), 'hull')
    box(b, P(1.28, 0, -0.64), P(1.80, 0, -0.64), 0.31, 0.15, 'chin', edge(STEEL_D, STEEL), k=3)
    box(b, P(1.74, 0, -0.64), P(1.825, 0, -0.64), 0.29, 0.13, 'chin', GUN, mat=DARK)
    box(b, P(1.50, 0, -0.50), P(1.76, 0, -0.50), 0.12, 0.05, 'chin', edge(STEEL, STEEL_L))
    for z, ys in ((-0.57, (-0.172, -0.057, 0.057, 0.172)), (-0.64, (-0.23, -0.115, 0.0, 0.115, 0.23)), (-0.71, (-0.172, -0.057, 0.057, 0.172))):
        for y in ys:
            b.blob(P(1.827, y, z), X * 0.02, 0.032, 0.032, 'chin', ORANGE, up=Z, n=8, k=5)

SH_Y, SH_A, SH_C = 0.76, 0.215, 0.45     # centre line, half width and half height of a shoulder box

def build_side(b, s):
    """Everything that exists once per side, except the fan."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # shoulder box with a blue bracket over its top and outer face, hazard bars, and on its front face an
    # octagonal frame holding real vent slats
    box(b, P(-0.52, SH_Y, 0.02), P(0.36, SH_Y, 0.02), SH_A, SH_C, 'hull', shoulder_col, e=7, k=9)
    box(b, P(-0.36, SH_Y + 0.012, 0.25), P(-0.02, SH_Y + 0.012, 0.25), SH_A + 0.012, 0.235, 'hull', edge(BLUE, BLUE_L), e=7)
    for x0 in (0.05, 0.125, 0.20, 0.275):      # hazard stripes on the top, as bars of their own
        b.tube([P(x0, SH_Y - 0.19, 0.472), P(x0 + 0.07, SH_Y + 0.19, 0.472)], [(0.024, 0.006)] * 2, 'hull', BLACK, up=Z, e=4, n=8, capk=0.1)
    b.tube([P(0.34, SH_Y, 0.0), P(0.40, SH_Y, 0.0), P(0.43, SH_Y, 0.0)], [(0.195, 0.38), (0.195, 0.38), (0.165, 0.34)], 'hull',
           edge(STEEL_D, STEEL), up=Z, e=3.2, n=16, caps=(False, False))
    b.tube([P(0.43, SH_Y, 0.0), P(0.385, SH_Y, 0.0)], [(0.165, 0.34), (0.15, 0.32)], 'hull', BLACK, up=Z, e=3.2, n=16, caps=(False, True), capk=0.02)
    for i in range(7):
        z = -0.24 + 0.08 * i
        hw = 0.135 - 0.05 * max(0.0, abs(z) - 0.16) / 0.08
        b.tube([P(0.41, SH_Y - hw, z), P(0.41, SH_Y + hw, z)], [(0.022, 0.016)] * 2, 'hull', GUN_L, up=X, e=4, n=6, mat=DARK, capk=0.1)
    for x in (-0.30, -0.08):
        rivet(b, P(x, SH_Y + 0.13, 0.49), Z, 'hull', r=0.026)
    for x, z in ((-0.45, 0.33), (-0.45, -0.16), (0.28, -0.16), (-0.30, 0.10), (-0.08, 0.10)):
        rivet(b, P(x, SH_Y + SH_A + 0.004 + 0.012 * (z == 0.10), z), Y, 'hull', r=0.026)
    # ribbed vent between the spine and the shoulder
    box(b, P(-0.02, 0.475, 0.53), P(0.30, 0.475, 0.53), 0.075, 0.07, 'hull', slats(0, 22, GUN_L, GUN), e=5)
    # blue trim along the chamfered upper edge of the nose, from the spine to the band behind the snout
    ch = V((0, 0.62, 0.78))
    b.tube([P(0.52, 0.415, 0.435), P(0.60, 0.43, 0.425), P(0.95, 0.405, 0.385), P(1.24, 0.36, 0.315), P(1.30, 0.35, 0.30)],
           [(0.07, 0.03), (0.08, 0.032), (0.08, 0.032), (0.075, 0.03), (0.07, 0.028)], 'hull', edge(BLUE, BLUE_L), up=ch, e=5, n=12, capk=0.1)
    # ribbed vent in the flank of the nose behind the snout
    box(b, P(1.27, 0.455, -0.17), P(1.50, 0.40, -0.19), 0.045, 0.12, 'hull', slats(2, 20, GUN_L, GUN), e=5)
    # sensor cluster on the chamfer in front of the shoulder
    sn = 'sensor' + sfx
    bone(sn, P(0.48, 0.60, 0.33), P(0.76, 0.60, 0.33), 'hull', s)
    box(b, P(0.46, 0.60, 0.33), P(0.74, 0.60, 0.33), 0.155, 0.125, sn, edge(GUN_L, STEEL), mat=DARK)
    box(b, P(0.48, 0.60, 0.465), P(0.64, 0.60, 0.465), 0.09, 0.04, sn, edge(STEEL_D, STEEL), mat=DARK)
    lens(b, P(0.77, 0.535, 0.375), 0.06, sn)
    lens(b, P(0.77, 0.675, 0.375), 0.06, sn)
    lens(b, P(0.77, 0.66, 0.25), 0.038, sn)
    # tail: blue end cap, thruster with its flame, a trimming stub and a canted ventral fin
    box(b, P(-1.74, 0.34, 0.10), P(-1.38, 0.34, 0.10), 0.17, 0.32, 'hull', edge(BLUE, BLUE_L))
    box(b, P(-1.78, 0.34, 0.26), P(-1.66, 0.34, 0.26), 0.12, 0.10, 'hull', edge(STEEL_D, STEEL))
    cyl(b, P(-1.72, 0.30, -0.02), P(-1.83, 0.30, -0.02), 0.14, 'hull', GUN, rings=1)
    b.blob(P(-1.83, 0.30, -0.02), X * 0.02, 0.10, 0.10, 'hull', CYAN, up=Z, n=12, k=5, mat=GLOWM)
    fl = 'flame' + sfx
    bone(fl, P(-1.83, 0.30, -0.02), P(-1.98, 0.30, -0.02), 'hull', s)
    b.tube([P(-1.83, 0.30, -0.02), P(-1.86, 0.30, -0.02), P(-1.91, 0.30, -0.02), P(-1.97, 0.30, -0.02)], [0.07, 0.078, 0.06, 0.02], fl, CYAN,
           up=Z, n=10, k=8, mat=GLOWM, capk=0.8)
    el = 'elevon' + sfx
    bone(el, P(-1.45, 0.49, 0.14), P(-1.45, 0.80, 0.14), 'hull', s)
    b.tube([P(-1.45, 0.49, 0.14), P(-1.45, 0.53, 0.14), P(-1.47, 0.77, 0.14), P(-1.48, 0.80, 0.14)],
           [(0.20, 0.07), (0.20, 0.07), (0.155, 0.058), (0.13, 0.048)], el,
           lambda t, th, co: mix(GUN, mix(STEEL_D, STEEL, 0.5 * ss(0.8, 0.98, abs(cos(th)))), ss(0.2, 0.3, t)), up=Z, e=5, n=14, capk=0.1)
    ru = 'rudder' + sfx
    r0, r1 = P(-1.22, 0.32, -0.26), P(-1.42, 0.58, -0.78)
    bone(ru, r0, r1, 'hull', s)
    out = V((0, 0.86, 0.5))
    b.tube([r0, r0.lerp(r1, 0.12), r0.lerp(r1, 0.9), r1], [(0.26, 0.055), (0.26, 0.055), (0.17, 0.04), (0.13, 0.03)], ru,
           lambda t, th, co: mix(STEEL_D, mix(BLUE_D, BLUE, 0.6 * ss(0.8, 0.98, abs(cos(th)))), ss(0.25, 0.35, t)), up=out, e=5, n=14, capk=0.1)
    # landing skid
    b.tube([P(-0.46, 0.42, -0.76), P(-0.37, 0.42, -0.82), P(0.32, 0.42, -0.82), P(0.43, 0.42, -0.75)], [0.042] * 4, 'hull', GUN_L, n=8, mat=DARK)
    for x in (-0.24, 0.20):
        b.tube([P(x, 0.42, -0.82), P(x, 0.37, -0.50)], [0.034, 0.042], 'hull', GUN, n=8, mat=DARK)
    b.side = 1

# ------------------------------------------------------------------ side rocket pods
POD_Y, POD_Z, TUBE_DZ = 0.92, -0.24, 0.108
PX = 0.22          # the pods sit this far forward of where they were first drawn
POD_HEAD = P(0.58 + PX, POD_Y, POD_Z + TUBE_DZ)       # the pod bone lies along the upper (firing) tube
MUZZLE_X = SX(1.0 + PX) + 0.085
ROCKET_HEAD = V((MUZZLE_X - 0.225, POD_Y, ZC + POD_Z + TUBE_DZ))

def build_pod(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pd, rk = 'pod' + sfx, 'rocket' + sfx
    bone(pd, POD_HEAD, V((MUZZLE_X, POD_HEAD.y, POD_HEAD.z)), 'hull', s)
    bone(rk, ROCKET_HEAD, ROCKET_HEAD + X * 0.22, pd, s)
    cyl(b, P(0.74 + PX, 0.42, POD_Z), P(0.74 + PX, 0.80, POD_Z), 0.17, 'hull', lambda t, th, co: mix(GUN, GUN_L, ss(0.6, 0.9, t)), rings=1)
    box(b, P(0.56 + PX, POD_Y, POD_Z), P(0.93 + PX, POD_Y, POD_Z), 0.14, 0.235, pd,
        lambda t, th, co: mix(mix(YEL, YEL_L, 0.4 * ss(0.8, 0.98, abs(cos(th)))), STEEL_D, ss(0.03, 0.0, co.x - SX(0.56 + PX))), e=7, k=3)
    box(b, P(0.90 + PX, POD_Y, POD_Z), P(1.015 + PX, POD_Y, POD_Z), 0.15, 0.25, pd, edge(STEEL_D, STEEL), mat=DARK)
    for dz in (TUBE_DZ, -TUBE_DZ):
        c = P(1.0 + PX, POD_Y, POD_Z + dz)
        # an open tube: outer wall and a recessed dark bottom, so that the rocket's tip shows in the upper one
        b.tube([c, c + X * 0.07, c + X * 0.085], [0.088, 0.088, 0.074], pd, lambda t, th, co: mix(GUN_L, GUN, ss(0.2, 0.9, t)), n=14, mat=DARK,
               caps=(False, False))
        b.tube([c + X * 0.085, c + X * 0.03], [0.074, 0.071], pd, BLACK, n=14, mat=ROTOR, caps=(False, True), capk=0.02)
    rivet(b, P(0.66 + PX, POD_Y + 0.14, POD_Z + 0.13), Y, pd, r=0.026)
    rivet(b, P(0.66 + PX, POD_Y + 0.14, POD_Z - 0.13), Y, pd, r=0.026)
    # the rocket: body, orange nose cone, dark nozzle
    r0 = ROCKET_HEAD
    b.tube([r0, r0 + X * 0.015, r0 + X * 0.17, r0 + X * 0.20, r0 + X * 0.235], [0.036, 0.052, 0.052, 0.042, 0.008], rk,
           lambda t, th, co: mix(mix(STEEL, STEEL_L, 0.3), ORANGE, ss(0.60, 0.66, t)), n=10, mat=ROTOR, capk=0.3)
    b.side = 1

# ------------------------------------------------------------------ fans
R_OUT, R_IN, FH = 0.75, 0.59, 0.19
FAN_X, FAN_Y, FAN_Z = -0.12, SH_Y + SH_A + 0.17 + R_OUT, 0.0
NBLADE = 12
CLAMPS = (40, 140, 220, 320)        # degrees from +X toward +Y (left fan); the arm joins at 270

def build_fan(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    fan, rot = 'fan' + sfx, 'rotor' + sfx
    C = P(FAN_X, FAN_Y, FAN_Z)
    bone(fan, C, C + X * 0.3, 'hull', s)
    bone(rot, C - Z * 0.05, C + Z * 0.15, fan, s)
    # stub arm: a housing on the shoulder, two stepped cylinders, and the lug on the ring it carries
    y_ring = FAN_Y - R_OUT
    y_sh = SH_Y + SH_A
    box(b, P(FAN_X, y_sh - 0.06, FAN_Z), P(FAN_X, y_sh + 0.07, FAN_Z), 0.30, 0.29, 'hull', edge(STEEL, STEEL_L), up=Z, e=5)
    cyl(b, P(FAN_X, y_sh + 0.02, FAN_Z), P(FAN_X, y_sh + 0.12, FAN_Z), 0.235, 'hull', lambda t, th, co: mix(GUN_L, STEEL, 0.5), rings=1)
    cyl(b, P(FAN_X, y_sh + 0.08, FAN_Z), P(FAN_X, y_ring + 0.03, FAN_Z), 0.19, 'hull', lambda t, th, co: mix(GUN_L, GUN, 0.5 + 0.5 * sin(t * 40)), rings=1)
    box(b, P(FAN_X, y_ring - 0.05, FAN_Z), P(FAN_X, y_ring + 0.07, FAN_Z), 0.27, FH + 0.02, fan, edge(STEEL_D, STEEL), up=Z, e=5)

    def ang(co):
        return degrees(atan2(co.y - FAN_Y, co.x - FAN_X)) % 360

    def ring_col(t, th, co):
        z = co.z - C.z
        r = hypot(co.x - C.x, co.y - C.y)
        if z > 0.05:
            return mix(mix(YEL, YEL_L, 0.3 * ss(R_OUT - 0.06, R_OUT, r)), STEEL_D, ss(R_IN + 0.035, R_IN + 0.015, r))
        if z > -0.14 and 150 < ang(co) < 200:
            return hazard(8.0)(t, th, co)
        return mix(STEEL_D, STEEL, 0.5 * ss(-0.16, 0.0, z))
    # duct: outer shell (bottom, wall, top), inner wall, glowing liner, backing disc
    prof = [(R_IN + 0.004, -FH), (R_OUT - 0.04, -FH + 0.004), (R_OUT, -FH + 0.04), (R_OUT, -0.02), (R_OUT + 0.008, 0.04), (R_OUT + 0.008, FH - 0.05),
            (R_OUT - 0.035, FH - 0.008), (R_IN + 0.03, FH - 0.002), (R_IN, FH)]
    b.tube([C + Z * z for r, z in prof], [r for r, z in prof], fan, ring_col, n=64, up=X, caps=(False, False))
    b.tube([C - Z * FH, C + Z * FH], [R_IN, R_IN], fan, lambda t, th, co: mix(GUN, STEEL_D, t), n=64, up=X, mat=ROTOR, caps=(False, False))
    b.tube([C + Z * 0.07, C + Z * 0.085, C + Z * 0.145, C + Z * 0.16], [R_IN, R_IN - 0.03, R_IN - 0.03, R_IN], fan, CYAN, n=64, up=X, mat=GLOWM,
           caps=(False, False))
    b.tube([C - Z * (FH - 0.01), C - Z * (FH - 0.02)], [R_IN + 0.01, R_IN + 0.01], fan, BLACK, n=32, up=X, mat=ROTOR, capk=0.02)
    for a in CLAMPS:
        u, tn = V((cos(radians(a)), sin(radians(a)), 0)), V((-sin(radians(a)), cos(radians(a)), 0))
        m = C + u * (R_OUT - 0.05)
        box(b, m - tn * 0.13, m + tn * 0.13, 0.10, FH + 0.025, fan, edge(BLUE, BLUE_L), up=Z, e=6, k=2)
        for dz in (0.09, -0.09):
            rivet(b, C + u * (R_OUT + 0.05) + Z * dz, u, fan, r=0.024)
    # rotor: hub with a pointed spinner, twelve overlapping pitched blades (exactly twelve-fold symmetric)
    hub = [(0.19, -0.10), (0.195, -0.01), (0.175, 0.045), (0.10, 0.11), (0.035, 0.17)]
    b.tube([C + Z * z for r, z in hub], [r for r, z in hub], rot, lambda t, th, co: mix(GUN, STEEL, ss(0.2, 1.0, t)), n=24, up=X, mat=ROTOR,
           capk=0.3)
    for i in range(NBLADE):
        a = 2 * pi * i / NBLADE
        u, tn = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0))
        up = (Z * cos(radians(24)) + tn * sin(radians(24))).normalized()
        base = C - Z * 0.02
        b.tube([base + u * 0.12, base + u * 0.23, base + u * (R_IN - 0.06), base + u * (R_IN - 0.014)],
               [(0.05, 0.008), (0.085, 0.008), (0.16, 0.007), (0.15, 0.006)], rot,
               lambda t, th, co: mix(GUN, STEEL, 0.5 + 0.5 * cos(th)), up=up, e=2.5, n=8, mat=ROTOR, capk=0.2)
    b.side = 1

def build(b):
    build_fuselage(b)
    build_chin(b)
    for s in (1, -1):
        build_side(b, s)
        build_pod(b, s)
        build_fan(b, s)
    if mode_geometry():
        build_cannon(b)

# ------------------------------------------------------------------ defender mode: the belly cannon
# Mode geometry (artwork sky_bastion-defender_mode.png): a heavy cannon on a strut that swings down from under the right shoulder
# and points at the ground ahead. Both bones hang on the root, so that they sort after every old bone; the clips
# key them by world transforms that follow the hull.
PIV = V((0.0, -0.72, ZC - 0.44))     # the strut's hinge under the right shoulder box (artwork: the cannon hangs off to that side)
CAN = PIV + V((0.05, 0, -0.57))      # the cannon's trunnion at the strut's end
DEPR = 28.0                          # degrees the deployed cannon points below the horizon
CAX = V((cos(radians(DEPR)), 0, -sin(radians(DEPR))))
CLEN = 1.40                          # trunnion to muzzle

def build_cannon(b):
    with extras(b):
        b.side = 1
        bone('mstrut', PIV, CAN, 'root')
        bone('mgun', CAN, CAN + CAX * CLEN, 'root')
        up = CAX.cross(Y)
        t2 = lambda p0, p1, rad, bn, mat, n=8, upv=X, e=2: b.tube([V(p0), V(p1)], [rad, rad], bn, (0.3, 0.3, 0.3), n=n, up=upv, e=e, mat=mat, capk=0.03)
        t2(PIV - Y * 0.22, PIV + Y * 0.22, 0.13, 'mstrut', MOUNT)                                  # hinge drum
        t2(PIV + (CAN - PIV) * 0.1, CAN, (0.14, 0.10), 'mstrut', MOUNT, upv=X, e=5)                  # strut
        t2(CAN - Y * 0.27, CAN + Y * 0.27, 0.15, 'mgun', MOUNT)                                   # trunnion
        t2(CAN - CAX * 0.42, CAN + CAX * 0.50, (0.22, 0.19), 'mgun', MOUNTP, upv=up, e=5)           # receiver
        t2(CAN - CAX * 0.50, CAN - CAX * 0.30, (0.245, 0.215), 'mgun', MOUNT, upv=up, e=5)            # breech block
        t2(CAN + CAX * 0.40, CAN + CAX * (CLEN - 0.05), 0.11, 'mgun', MOUNT, upv=up)                # barrel
        t2(CAN + CAX * (CLEN - 0.34), CAN + CAX * CLEN, 0.16, 'mgun', MOUNTP, upv=up)               # muzzle sleeve
        t2(CAN + CAX * (CLEN - 0.02), CAN + CAX * (CLEN + 0.015), 0.085, 'mgun', MGLOW, upv=up)        # glowing bore

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
WALK_STEPS, ATTACK_STEPS = 13, 6     # blade steps the rotors turn per clip (a step looks the same as none)
HH = V((0, 0, ZC))
I4 = Matrix.Identity(4)
SIDES = ((1, '.L'), (-1, '.R'))

def about(M, R):
    """World rotation that turns a bone by R in the frame of an already rotated parent M."""
    return M @ R @ M.inverted()

def delta(parent, head, R, T=(0, 0, 0)):
    """World transform (rest -> posed) of a bone whose parent's is `parent`, for the fk entry (R, T): the same
    arithmetic as Rig.solve."""
    h = parent @ V(head)
    return Matrix.Translation(V(T) + h) @ R @ Matrix.Translation(-h) @ parent

def to_fk(parent, head, W):
    """The fk entry that gives a bone the world transform W (rest -> posed) under a parent posed by `parent`."""
    A = W @ parent.inverted()
    R = A.to_3x3().to_4x4()
    h = parent @ V(head)
    return (R, tuple(A.translation - h + R @ h))

def mirror(v, s):
    return V((v.x, v.y * s, v.z))

def walk(f):
    """Forward flight: nose down, a slow bob and roll, the fan nacelles tilted forward and trimming against each
    other, rotors spinning (counter-rotating), tail stubs and fins trimming, thruster flames pulsing."""
    w = 2 * pi * f / NFRAMES
    d = radians
    Rh = Rx(d(2.2) * sin(w + 0.6)) @ Ry(d(6.5 + 1.5 * cos(w + 0.5)))
    fk = {'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.075 * sin(w))),
          'chin': (about(Rh, Ry(d(2.0) * sin(w - 1.0) - d(3.0))),)}
    scales = {}
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.4
        Rf = about(Rh, Ry(d(13.0 + 3.5 * sin(w + 2.0 + o) + 2.2 * s * sin(w + 0.6))))
        fk['fan' + sfx] = (Rf,)
        fk['rotor' + sfx] = (about(Rf @ Rh, Rz(s * 2 * pi * WALK_STEPS / NBLADE * f / NFRAMES)),)
        fk['elevon' + sfx] = (about(Rh, Ry(d(7.0) * sin(w + 1.2) + d(4.0) * s * sin(w + 0.6))),)
        fk['rudder' + sfx] = (about(Rh, Rz(d(5.0) * sin(w + 0.2))),)
        fk['sensor' + sfx] = (about(Rh, Rz(d(6.0) * sin(w + o)) @ Ry(d(-5.0))),)
        fk['pod' + sfx] = (about(Rh, Ry(d(-4.0) + d(1.5) * sin(2 * w + o))),)
        fk['flame' + sfx] = (about(Rh, Ry(d(-5.0) + d(3.0) * sin(2 * w + o))),)
        scales['flame' + sfx] = 1.35 + 0.28 * sin(4 * w + o) + 0.12 * sin(6 * w + 2 * o)
    return fk, planted, scales

FIRE = {'.L': 6, '.R': 9}        # pose frames at which the pods fire
FLIGHT = 5                       # frames a rocket flies before it is far out of the picture
RECOIL = 0.14

def flown(t):
    """Distance a rocket has flown t frames after it fired."""
    return 0.22 * t + 0.13 * t * t

def kick(f, t0, amp=1.0, rise=1.5, fall=7.0):
    return curve([(t0, 0, 's'), (t0 + rise, amp, 'o'), (t0 + rise + fall, 0, 's')], f)

def attack_body(f):
    """Hull rotation and offset, and per side the pod's fk entry and world transform, at pose frame f."""
    d = radians
    N = ATTACK_FRAMES
    wind = curve([(0, 0, 's'), (4.5, 1, 's'), (7, 0.3, 's'), (N, 0, 's')], f)
    kl, kr = kick(f, FIRE['.L']), kick(f, FIRE['.R'])
    rock = 0.8 * kl + 0.9 * kr - 0.2 * curve([(17, 0, 's'), (20.5, 1, 's'), (N, 0, 's')], f)
    Rh = Ry(d(2.0 * wind - 3.4 * rock)) @ Rx(d(1.6) * (kl - kr)) @ Rz(d(1.0) * (kr - kl))
    Th = V((0.04 * wind - 0.10 * rock, 0, -0.03 * wind + 0.035 * rock))
    H = delta(I4, HH, Rh, Th)
    ax = Rh.to_3x3() @ X
    pods = {}
    for s, sfx in SIDES:
        t0 = FIRE[sfx]
        slide = kick(f, t0, 1.0, 1.0, 8.0)
        creep = 0.03 * curve([(t0 - 5, 0, 's'), (t0 - 0.5, 1, 's'), (t0, 0, 'i')], f)
        Rp = about(Rh, Ry(d(-2.5) * kick(f, t0, 1.0, 1.0, 5.0)))
        Tp = ax * (creep - RECOIL * slide)
        pods[sfx] = (Rp, Tp, delta(H, mirror(POD_HEAD, s), Rp, Tp))
    return Rh, Th, rock, wind, pods

def attack(f):
    """Lexington Rockets: the gunship leans into the shot and the pods creep forward (0-5), the left pod fires at 6
    and the right at 9: each rocket leaves its tube and flies straight ahead, the pod slams back on its mount, the
    hull kicks back and nose-up with the nacelles swinging after it, then everything settles into the rest pose
    at 24 (the rotors have turned six blade steps, which looks the same; each tube holds a fresh rocket)."""
    d = radians
    Rh, Th, rock, wind, pods = attack_body(f)
    lag = attack_body(max(0.0, f - 1.5))
    fk = {'hull': (Rh, tuple(Th)),
          'chin': (about(Rh, Ry(d(-3.0) * rock + d(2.0) * wind)),)}
    scales = {}
    for s, sfx in SIDES:
        t0 = FIRE[sfx]
        Rp, Tp, G = pods[sfx]
        fk['pod' + sfx] = (Rp, tuple(Tp))
        t = f - t0
        if 0 < t <= FLIGHT:
            G0 = attack_body(t0)[4][sfx][2]
            W = Matrix.Translation((G0.to_3x3() @ X) * flown(t)) @ G0
            fk['rocket' + sfx] = to_fk(G, mirror(ROCKET_HEAD, s), W)
        else:
            fk['rocket' + sfx] = (I4, (0, 0, 0))
        Rf = about(Rh, Ry(d(-7.0 * lag[2] + 5.0 * lag[3] + 2.0 * s * (kick(f, FIRE['.L']) - kick(f, FIRE['.R'])))))
        fk['fan' + sfx] = (Rf,)
        fk['rotor' + sfx] = (about(Rf @ Rh, Rz(s * 2 * pi * ATTACK_STEPS / NBLADE * f / ATTACK_FRAMES)),)
        fk['elevon' + sfx] = (about(Rh, Ry(d(-9.0 * rock + 5.0 * wind))),)
        fk['rudder' + sfx] = (about(Rh, Rz(d(3.0) * s * lag[2])),)
        fk['sensor' + sfx] = (about(Rh, Ry(d(-4.0) * wind)),)
        fk['flame' + sfx] = (about(Rh, Ry(d(4.0) * rock)),)
        scales['flame' + sfx] = 1.0 + 0.5 * wind + 0.25 * rock * sin(f * 2.3 + s)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
_shot = {}

def rig():
    return bpy.data.objects['sky_bastionRig']

def shot(sfx):
    """Muzzle point and firing direction of a pod at the frame it fires (read from the posed rig)."""
    if sfx not in _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(FIRE[sfx] + 1)
        pb = rig().pose.bones['pod' + sfx]
        _shot[sfx] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot[sfx]

def flash(sfx, across, half, reach=0.55):
    """A short sharp cone of fire jumping out of the muzzle."""
    def seg(fr):
        m, dr_ = shot(sfx)
        u = max(0.0, min(1.0, (fr - (FIRE[sfx] + 1)) / 1.2))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (0.2 + 1.3 * sin(pi * min(u * 1.15, 1.0)))
        p = m + dr_ * (0.02 + reach * u)
        return p - a, p + a
    return seg

def exhaust(sfx, across, half, back=0.0):
    """A segment across the rocket's nozzle, following the rocket bone as it flies."""
    def seg(fr):
        pb = rig().pose.bones['rocket' + sfx]
        dr_ = (pb.tail - pb.head).normalized()
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half
        p = pb.head - dr_ * back
        return p - a, p + a
    return seg

def fx_trails():
    """Per pod: a muzzle flash (two crossed cones and a pale core), and behind the rocket an exhaust trail (two
    crossed ribbons that hang and fade, with sparks, round a short pale core). Scene frame = pose frame + 1."""
    out = []
    for s, sfx in SIDES:
        t0 = FIRE[sfx] + 1
        end = t0 + FLIGHT
        for across in ((0, 0, 1), (0, 1, 0)):
            up = bool(across[2])
            out.append(dict(seg=flash(sfx, across, 0.24, 1.0), window=(t0 - 1.0, t0 + 1.4), reach=1.0, fade=2.4, sparks=0.05 if up else 0,
                            spark_size=1.3))
            out.append(dict(seg=flash(sfx, across, 0.10, 0.7), window=(t0 - 1.0, t0 + 1.4), reach=1.0, fade=1.8, sparks=0, color=FIRE_L))
            out.append(dict(seg=exhaust(sfx, across, 0.10), window=(t0 - 1.0, end), reach=1.0, fade=6.5, sparks=0.13 if up else 0,
                            spark_size=1.2))
            out.append(dict(seg=exhaust(sfx, across, 0.042), window=(t0 - 1.0, end), reach=1.0, fade=2.6, sparks=0, color=FIRE_L))
    return out

def orange_bloom(path):
    """The kit's bloom, limited to very bright orange pixels (the flashes and the rocket trails): the stock one
    also blooms the cyan fan rings and lenses and sunlit pale plates."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    # the sunlit yellow plates are as bright but less red (green about 0.8 of red; the flames 0.65 or less)
    bright = a * np.clip((r - 0.90) / 0.10, 0, 1) * np.clip((0.72 * r - g) / 0.05, 0, 1) * (g > bl * 1.15)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(q))).astype(np.float32) / 255 * k for q, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = orange_bloom

_stage = unitkit.stage
def stage():
    """Unpainted clips are rendered with the view transform and light of the painted mode: under the kit's AgX look
    for unpainted models the orange flames come out as dull as the yellow plates and nothing glows."""
    cam = _stage()
    if 'nopaint' in ARGS and any(a.startswith('clip=') for a in ARGS):
        sc = bpy.context.scene
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        bpy.data.objects['Sun'].data.energy = 2.1      # the yellow plates must not clip, or they bloom too
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
    return cam
unitkit.stage = stage

# ------------------------------------------------------------------ paint views
# The fans double the craft's width, so in the kit's top view the hull, which the game camera sees most of, is small.
# 'top_body' is a second top view of the hull alone at twice the resolution; 'top' then paints the fans only.
_set_views, _write_jobs, _load_painted = unitkit.set_views, unitkit.write_jobs, unitkit.load_painted
Y_HULL = SH_Y + SH_A + 0.10        # beyond this |y| the full top view is used

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    t = VIEWS['top']
    lo, hi = bounds(ob)
    VIEWS['top_body'] = (t[0], t[1], t[2], 0.0, max(hi.x - lo.x, 2 * (Y_HULL + 0.12) * 16 / 9) * 1.1, False, True)

def write_jobs(unit):
    import json
    tb = VIEWS.pop('top_body', None)
    _write_jobs(unit)
    if tb is None:
        return
    VIEWS['top_body'] = tb
    p = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    top = jobs['paint_top']
    jobs['paint_top_body'] = {
        'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_top_body.png'), top['ref'][1]],
        'prompt': top['prompt'].replace('an exact top-down view', 'an exact top-down view of the fuselage alone, with the two lift fans deliberately left out')
                               .replace('Flat even #808080', 'Do not add the missing lift fans: the fuselage stays without them, exactly as rendered. Flat even #808080')}
    if 'paint_side_body' in jobs:
        q = jobs['paint_side_body']
        q['prompt'] = q['prompt'].replace('with the limbs deliberately left out', 'with the lift fans deliberately left out') \
                                 .replace('Do not add the missing limbs: the body stays without them', 'Do not add the missing lift fans: the fuselage stays without them')
    json.dump(jobs, open(p, 'w'), indent=1)

def load_painted(name):
    lin, valid = _load_painted(name)
    if name == 'top':
        import numpy as np
        H, Wp = valid.shape
        y = (np.arange(H) + 0.5 - H / 2) * VIEWS['top'][4] / Wp
        valid = valid & (np.abs(y) > Y_HULL)[:, None]
    return lin, valid

unitkit.set_views, unitkit.write_jobs, unitkit.load_painted = set_views, write_jobs, load_painted

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def hover(Rh, Th, w, steps, phase, fan=0.0, flame=1.0, k=1.0, sensor=0.0, elevon=0.0):
    """fk and scales of the hovering craft for the hull pose (Rh, Th): fans held `fan` degrees against the hull's
    pitch and trimming, rotors turned `steps` blade steps at `phase` (0..1), tail and sensors trimming (k scales the
    small motion, w is its phase)."""
    d = radians
    fk = {'hull': (Rh, tuple(Th)), 'chin': (about(Rh, Ry(d(1.5 * k) * osc(w, 0.7))),)}
    scales = {}
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.4
        Rf = about(Rh, Ry(d(fan + 2.0 * k * osc(w, 1.0 + o))))
        fk['fan' + sfx] = (Rf,)
        fk['rotor' + sfx] = (about(Rf @ Rh, Rz(s * 2 * pi * steps / NBLADE * phase)),)
        fk['elevon' + sfx] = (about(Rh, Ry(d(elevon + 4.0 * k * osc(w, 1.2)) + d(2.5 * k) * s * sin(w))),)
        fk['rudder' + sfx] = (about(Rh, Rz(d(3.0 * k) * sin(w))),)
        fk['sensor' + sfx] = (about(Rh, Rz(d(5.0 * k) * osc(w, o)) @ Ry(d(sensor))),)
        fk['pod' + sfx] = (about(Rh, Ry(d(1.0 * k) * osc(2 * w, o))),)
        fk['rocket' + sfx] = (I4, (0, 0, 0))
        fk['flame' + sfx] = (about(Rh, Ry(d(2.0 * k) * osc(2 * w, o))),)
        scales['flame' + sfx] = flame * (1.0 + 0.12 * k * sin(4 * w) + 0.06 * k * (sin(6 * w + o) - sin(o)))
    return fk, scales

def idle(f):
    """Hover loop from and to the rest pose: a slow bob and roll, the fans trimming, the rotors making one turn,
    the sensors scanning, the flames flickering."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    Rh = Rx(d(1.4) * sin(w)) @ Ry(d(0.9) * osc(w, 0.8))
    fk, scales = hover(Rh, (0, -0.015 * sin(w), 0.045 * sin(w)), w, NBLADE, f / IDLE_FRAMES)
    return fk, planted, scales

# ------------------------------------------------------------------ defender mode clips
# Defender mode: the gunship stops, noses down a little with its fans held level, and a heavy cannon swings down
# from the belly and locks pointing at the ground ahead. It does not move in this mode.
DNOSE, DSINK = 4.0, 0.10             # nose-down pitch (degrees) and how far the hull comes down
STOW = 72.0                          # degrees the strut folds back against the belly
DENTER, DLEAVE, DIDLE, DATTACK = 36, 30, 48, 26

def cannon(fk, scales, Rh, Th, u, gun=None, aim=0.0, slide=0.0, flex=0.0):
    """Keys the cannon under the hull posed by (Rh, Th): u = 0 hidden; up to 0.15 it grows out of the belly, stowed;
    then the strut swings down (u = 1). gun (default u) lowers the barrel from level to DEPR; aim (degrees, positive
    down), slide (along the barrel) and flex (degrees of the strut) come on top."""
    d = radians
    gun = u if gun is None else gun
    H = delta(I4, HH, Rh, Th)
    k = max(HIDE[0], min(1.0, u / 0.15))
    fold = 1.0 - max(0.0, (u - 0.12) / 0.88)
    Ws = delta(H, PIV, about(Rh, Ry(d(STOW * fold + flex))))
    hinge = Ws @ PIV
    pos = hinge + (Ws @ CAN - hinge) * k
    Ra = Rh @ Ry(d(-DEPR * (1.0 - gun) + aim))
    Wg = Matrix.Translation(pos + (Ra.to_3x3() @ CAX) * slide) @ Ra @ Matrix.Translation(-CAN)
    fk['mstrut'] = to_fk(I4, PIV, Ws)
    fk['mgun'] = to_fk(I4, CAN, Wg)
    scales['mstrut'] = scales['mgun'] = HIDE if u <= 0 else (k, k, k)

def defender(u, gun=None, w=0.0, steps=NBLADE, phase=0.0, pitch=0.0, roll=0.0, off=(0, 0, 0), k=0.0, aim=0.0, slide=0.0,
             flex=0.0, fan=0.0, flame=None, body=None):
    """The pose between the rest pose (u = 0) and the defender pose (u = 1): the hull noses down and sinks, fans
    stay level, the cannon deploys (gun: its barrel, default u). On top: hull pitch and roll (degrees) and offset,
    hover motion k at phase w, rotor steps at `phase`, cannon aim, slide and flex, extra fan tilt."""
    d = radians
    body = u if body is None else body
    Rh = Rx(d(roll)) @ Ry(d(DNOSE * body + pitch))
    Th = V((off[0], off[1], off[2] - DSINK * body))
    fk, scales = hover(Rh, Th, w, steps, phase, fan=-(DNOSE * body + pitch) + fan, k=k, sensor=9.0 * body, elevon=10.0 * body,
                       flame=(1.0 - 0.45 * max(0.0, min(1.0, body))) if flame is None else flame)
    cannon(fk, scales, Rh, Th, u, gun, aim, slide, flex)
    for sfx in ('.L', '.R'):                 # uniform flame scale: a scalar stretches along the bone and fattens it
        scales['flame' + sfx] = (scales['flame' + sfx],) * 3
    return fk, planted, scales

def defender_enter(f):
    """From the rest pose: the craft brakes nose up, then noses down and sinks while the cannon drops out of the
    belly, its strut swings down and locks (22) with a jolt, and the barrel lowers onto the target (20-31)."""
    body = curve([(0, 0, 's'), (6, -0.5, 's'), (20, 1.1, 's'), (26, 1, 's')], f)
    u = curve([(5, 0, 's'), (10, 0.2, 's'), (22, 1, 'i')], f)
    gun = curve([(19, 0, 's'), (29, 1.08, 's'), (33, 1, 's')], f)
    jolt = curve([(21, 0, 's'), (23, 1, 'o'), (30, 0, 's')], f)
    return defender(u, gun, phase=f / DENTER, body=body, pitch=0.8 * jolt, off=(0, 0, -0.03 * jolt), flex=-5.0 * jolt)

def defender_idle(f):
    """Loop in the defender pose: the craft hovers almost still, the cannon searches a little up and down."""
    w = 2 * pi * f / DIDLE
    return defender(1.0, w=w, phase=f / DIDLE, k=0.6, roll=0.8 * sin(w), off=(0, 0, 0.025 * sin(w)), aim=1.5 * osc(w, 0.6))

DFIRE = 8.0                          # pose frame at which the cannon fires

def defender_attack(f):
    """Concord Cannon from the defender pose: the barrel creeps forward as it charges and the craft leans on it
    (0-7), it fires at 8: the cannon slams back and its strut gives, the hull is thrown up and back with the fans
    swinging after it, and everything settles by 26."""
    N = DATTACK
    charge = curve([(0, 0, 's'), (DFIRE - 1, 1, 's'), (DFIRE, 0, 'i')], f)
    kick = curve([(DFIRE, 0, 's'), (DFIRE + 1.3, 1, 'o'), (DFIRE + 9, 0, 's')], f)
    rock = kick - 0.22 * curve([(DFIRE + 9, 0, 's'), (DFIRE + 13, 1, 's'), (N, 0, 's')], f)
    lag = curve([(DFIRE + 1.5, 0, 's'), (DFIRE + 3.5, 1, 'o'), (DFIRE + 11, 0, 's')], f)
    slide = 0.04 * charge - 0.24 * curve([(DFIRE, 0, 's'), (DFIRE + 1, 1, 'o'), (DFIRE + 11, 0, 's')], f)
    return defender(1.0, phase=f / N, pitch=1.0 * charge - 3.2 * rock, off=(-0.07 * rock, 0, 0.05 * rock - 0.015 * charge),
                    aim=-3.5 * kick + 0.8 * charge, slide=slide, flex=4.0 * kick, fan=5.0 * lag,
                    flame=0.55 * (1 + 0.5 * kick))

def defender_leave(f):
    """From the defender pose: the barrel levels, the strut folds back and the cannon vanishes into the belly
    (0-18), the engines pick up and the craft rises and levels out into the rest pose."""
    gun = curve([(0, 1, 's'), (9, 0, 's')], f)
    u = curve([(5, 1, 's'), (8, 0.95, 's'), (19, 0, 's')], f)
    body = curve([(8, 1, 's'), (20, -0.25, 's'), (26, 0.04, 's'), (DLEAVE, 0, 's')], f)
    flame = curve([(6, 0.55, 's'), (14, 1.5, 's'), (24, 1.1, 's'), (DLEAVE, 1, 's')], f)
    return defender(u, gun, phase=f / DLEAVE, body=body, flame=flame)

_dshot = {}

def dshot():
    if 'm' not in _dshot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(DFIRE) + 1)
        pb = rig().pose.bones['mgun']
        _dshot['m'] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _dshot['m']

def dseg(across, half, speed, grow=0.0, lead=0.05):
    def seg(fr):
        m, dr_ = dshot()
        t = max(0.0, fr - (DFIRE + 1))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (1.0 if not grow else 0.25 + grow * sin(pi * min(t / 1.4 * 1.1, 1.0)))
        p = m + dr_ * (lead + speed * (min(t / 1.4, 1.0) if grow else t))
        return p - a, p + a
    return seg

def defender_trails():
    out = []
    t0 = DFIRE + 1
    for across in ((1, 0, 1), (0, 1, 0)):
        up = not across[1]
        out.append(dict(seg=dseg(across, 0.34, 0.8, grow=1.3, lead=0.02), window=(t0 - 1.2, t0 + 1.5), reach=1.0, fade=2.6,
                        sparks=0.06 if up else 0, spark_size=1.4, color=(0.35, 0.92, 1.0)))
        out.append(dict(seg=dseg(across, 0.10, 0.55), window=(t0 - 6, t0 + 4), reach=1.0, fade=5.0, sparks=0.2 if up else 0, color=(0.30, 0.90, 1.0)))
        out.append(dict(seg=dseg(across, 0.045, 0.55), window=(t0 - 6, t0 + 4), reach=1.0, fade=2.4, sparks=0, color=(0.8, 1.0, 1.0)))
    return out

UNIT = dict(
    slug='sky_bastion',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/sky_bastion_idle.png',
    describe='a heavy armoured twin-rotor gunship: a long boxy fuselage of yellow and blue riveted armour plates with gunmetal frames, a ducted lift fan with a glowing cyan ring on a short stub wing at each side, cyan sensor lenses, two twin-barrel guns at the nose sides and a multi-tube rocket pod under the chin',
    paint_style='weathered yellow painted armour plates with blue trim plates, gunmetal frames, rivets, black and yellow hazard stripes, vent grilles, glowing cyan lenses and fan rings.',
    build=build,
    materials=MATS,
    limb_bones=('fan', 'rotor'),
    frame=((0.0, 0.0, ZC - 0.05), 3.6),     # the kit's own framing leaves the craft small in every picture
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'DefenderModeEnter': dict(frames=DENTER, pose=defender_enter),
           'DefenderModeIdle': dict(frames=DIDLE, pose=defender_idle, loop=True),
           'DefenderModeAttack': dict(frames=DATTACK, pose=defender_attack),
           'DefenderModeLeave': dict(frames=DLEAVE, pose=defender_leave)},
    fx=[dict(clip='Attack', color=FIRE_C, trails=fx_trails()),
        dict(clip='DefenderModeAttack', color=(0.25, 0.88, 1.0), trails=defender_trails())],
)
run(UNIT, __file__)
