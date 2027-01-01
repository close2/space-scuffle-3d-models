"""Hardened Shield Walker (void_goliath, Cosmic Enclave). Run: ../kit/unit.sh void_goliath stills clip=Walk clip=Attack

A heavy four-legged walker: a boxy chassis with four splayed legs (dark jointed struts, big armoured shin plates,
clawed feet), a rounded helmet hull with a visor, a faceted crystal shield dome in a ribbed cage on top and a
disruptor cannon on each side."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

SILVER = L(0.86, 0.87, 0.91); SILVER_L = L(0.97, 0.97, 1.0); SILVER_D = L(0.60, 0.63, 0.71)
PURPLE = L(0.52, 0.30, 0.72); PURPLE_D = L(0.34, 0.20, 0.50); PURPLE_L = L(0.68, 0.48, 0.86)
GUNM = L(0.36, 0.36, 0.41); DARK = L(0.14, 0.14, 0.17)
VIOLET = L(0.62, 0.28, 0.95); VCORE = L(0.88, 0.70, 1.0); VDEEP = L(0.36, 0.16, 0.74); VMID = L(0.60, 0.34, 0.94); VDOME = L(0.50, 0.22, 0.86)
HULL, JOINT, GLOW, CORE, GLOW_D, GLOW_M, GLOW_S = range(7)
MATS = [dict(name='Hull', rough=0.32, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25),
        dict(name='GlowDeep', color=VDEEP, emit=0.35, rough=0.2),
        dict(name='GlowMid', color=VMID, emit=0.45, rough=0.2),
        dict(name='GlowDome', color=VDOME, emit=0.4, rough=0.2)]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone, frame=PURPLE, R=0.45, fk=1.36):
    """A faceted diamond crystal on a surface curved with radius R (None: flat): a setting, glowing stone, bright
    core. Each is a double pyramid whose girdle is sunk by the surface's sag, so no corner floats."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.25 * wd

    def pyr(k, top, color, mat):
        w = wd * k
        sag = 0.5 * w * w / R if R else 0.0
        m = c - nrm * sag
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, sag + top), tiny], bone, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    if frame:
        pyr(fk, h * 0.35, lambda t, th_, co: mix(frame, PURPLE_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL)
    pyr(1.0, h * 0.8, VIOLET, GLOW)
    pyr(0.5, h * 1.0, VCORE, CORE)

def joint(b, c, axis, r, w, bone, color=GUNM):
    """A hinge: a short cylinder along `axis` with a lighter slotted screw head on each end."""
    c, axis = V(c), V(axis).normalized()
    b.tube([c - axis * w, c - axis * w * 0.98, c + axis * w * 0.98, c + axis * w], [r * 0.9, r, r, r * 0.9], bone,
           lambda t, th, co: mix(color, DARK, 0.3 + 0.3 * sin(th * 4) ** 2), n=14, capk=0.15, mat=JOINT)
    sl = axis.cross(V((0.3, 0.2, 1))).normalized()
    for sg in (1, -1):
        b.blob(c + axis * w * sg, axis * 0.028, r * 0.62, r * 0.62, bone, mix(SILVER_D, GUNM, 0.45), n=10, k=5, mat=JOINT)
        p = c + axis * (w + 0.026) * sg
        b.tube([p - sl * r * 0.5, p + sl * r * 0.5], [(0.012, 0.008), (0.012, 0.008)], bone, DARK, up=axis, e=4, n=6, mat=JOINT)

def plate(lo=-0.34, hi=-0.22, ends=0.0, t_bands=()):
    """Colour of a hull plate: silver with a soft sheen on top, a purple trim band between sin(th) = lo..hi, purple
    ends and rings at the given path fractions, dark underneath."""
    def col(t, th, co):
        s = sin(th)
        c = mix(SILVER, SILVER_L, ss(0.3, 1.0, s) * 0.8)
        c = mix(c, SILVER_D, ss(0.25, -0.1, s) * 0.5)
        trim = ss(hi + 0.05, hi, s) * ss(lo - 0.05, lo, s)
        if ends:
            trim = max(trim, ss(ends, ends * 0.5, t), ss(1 - ends, 1 - ends * 0.5, t))
        for tb, w in t_bands:
            trim = max(trim, ss(w, w * 0.6, abs(t - tb)))
        c = mix(c, PURPLE, trim)
        return mix(c, mix(SILVER_D, GUNM, 0.65), ss(lo, lo - 0.06, s))
    return col

def box(th_edge=0.80, lo_dark=True, ends=0.0):
    """Colour of a boxy part (e >= 4): silver faces, purple along the long edges, darker below."""
    def col(t, th, co):
        s = sin(th)
        c = mix(SILVER, SILVER_L, ss(0.3, 1.0, s) * 0.7)
        edge = ss(th_edge - 0.12, th_edge, abs(sin(2 * th)))
        if ends:
            edge = max(edge, ss(ends, ends * 0.5, t), ss(1 - ends, 1 - ends * 0.5, t))
        c = mix(c, PURPLE, edge * 0.9)
        return mix(c, mix(SILVER_D, GUNM, 0.5), ss(-0.3, -0.8, s)) if lo_dark else c
    return col

# ------------------------------------------------------------------ chassis, hull, dome
HC_Z = 1.46
HR, HF = V((-0.66, 0, HC_Z)), V((0.72, 0, HC_Z - 0.03))
EGG = [(0, (0.24, 0.20)), (0.2, (0.53, 0.40)), (0.5, (0.63, 0.47)), (0.78, (0.58, 0.44)), (1, (0.36, 0.30))]
EXP = 2.4
DC, DR = V((-0.08, 0, 1.78)), 0.46          # centre of the dome's base circle and its radius

def hp(t):
    return HR.lerp(HF, t)

def hull_pt(t, deg, scale=1.0):
    """Point and outward normal on the hull at path fraction t, `deg` degrees from the left side toward the top."""
    def pt(t, deg):
        a, bb = keyed(EGG, t) * scale
        c, s = cos(radians(deg)), sin(radians(deg))
        return hp(t) + Y * copysign(abs(c) ** (2 / EXP), c) * a + Z * copysign(abs(s) ** (2 / EXP), s) * bb
    n = (pt(t + 0.02, deg) - pt(t - 0.02, deg)).cross(pt(t, deg - 3) - pt(t, deg + 3)).normalized()
    return pt(t, deg), n

def dome_pt(az, el, r=1.0):
    """Point and normal on the dome at azimuth az (degrees from +X toward +Y) and elevation el."""
    a, e_ = radians(az), radians(el)
    n = V((cos(e_) * cos(a), cos(e_) * sin(a), sin(e_)))
    return DC + n * DR * r, n

def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 0.82), (0, 0, 1.05), 'root')
    bone('hull', (0, 0, 1.12), (0.4, 0, 1.12), 'pelvis')
    bone('dome', DC, DC + Z * 0.4, 'hull')
    # chassis: a boxy block with cut corners, purple panel band, dark underside
    def ccol(t, th, co):
        c = mix(SILVER_D, SILVER, ss(0.15, 0.7, t))
        c = mix(c, PURPLE, ss(0.50, 0.56, t) * ss(0.80, 0.74, t) * ss(0.55, 0.75, abs(cos(2 * th))))
        return mix(c, PURPLE, ss(0.90, 0.95, t))
    b.tube([(0, 0, 0.62), (0, 0, 0.68), (0, 0, 0.96), (0, 0, 1.02)], [(0.24, 0.28), (0.35, 0.41), (0.36, 0.42), (0.26, 0.30)],
           'pelvis', ccol, up=X, e=3.4, n=28, capk=0.2)
    b.blob((0, 0, 0.62), (0, 0, 0.08), 0.20, 0.24, 'pelvis', GUNM, up=X, mat=JOINT, e=3)
    # chin block in front with a purple inset, tail block behind
    b.tube([(0.36, 0, 0.83), (0.42, 0, 0.83), (0.58, 0, 0.80), (0.62, 0, 0.79)], [(0.17, 0.11), (0.21, 0.14), (0.19, 0.12), (0.14, 0.08)],
           'pelvis', box(0.78), e=4.5, n=20, capk=0.2)
    b.blob((0.625, 0, 0.775), (0.02, 0, 0), 0.11, 0.065, 'pelvis', PURPLE, e=4, n=12, k=5)
    b.tube([(-0.36, 0, 0.84), (-0.42, 0, 0.84), (-0.55, 0, 0.82), (-0.58, 0, 0.82)], [(0.16, 0.10), (0.19, 0.13), (0.17, 0.11), (0.12, 0.07)],
           'pelvis', box(0.78), e=4.5, n=20, capk=0.2)
    # neck: dark bellows between chassis and hull
    b.tube([(0, 0, 0.98), (0.01, 0, 1.06), (0.02, 0, 1.14)], [0.27, 0.25, 0.29], 'pelvis',
           lambda t, th, co: mix(DARK, GUNM, sin(t * pi * 3) ** 2), up=X, k=19, n=20, mat=JOINT,
           mod=lambda t, th: 1 + 0.10 * sin(t * pi * 3) ** 2)
    # hull: rounded helmet in three overlapping shells (rear, centre, face) over an inner body
    ts = [0.05 + 0.90 * i / 11 for i in range(12)]
    b.tube([hp(t) - Z * 0.02 for t in ts], [keyed(EGG, t) * 0.92 for t in ts], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.45), SILVER_D, ss(-0.6, -1.0, sin(th))), up=Z, e=EXP, n=28, capk=0.4)
    for t0, t1, sc, cut, tb in ((0.0, 0.34, 1.0, -0.42, ()), (0.26, 0.70, 1.06, -0.50, ((0.5, 0.035),)), (0.64, 1.0, 1.0, -0.36, ())):
        ts = [t0 + (t1 - t0) * i / 11 for i in range(12)]
        rad = [keyed(EGG, t) * sc * (1 + 0.02 * sin(pi * i / 11)) for i, t in enumerate(ts)]
        b.tube([hp(t) for t in ts], rad, 'hull', plate(cut, cut + 0.12, ends=0.07 if sc > 1 else 0.0, t_bands=tb), up=Z, e=EXP, n=36,
               capk=0.42, mod=lambda t, th, cut=cut: 1.0 if sin(th) > cut else 0.9)
    # visor: a dark slot in a purple frame low on the face, three glowing bars in it
    vc = V((0.865, 0, HC_Z - 0.15))
    b.tube([vc - Y * 0.27, vc - Y * 0.24, vc + Y * 0.24, vc + Y * 0.27], [(0.10, 0.07), (0.12, 0.085), (0.12, 0.085), (0.10, 0.07)], 'hull',
           lambda t, th, co: mix(PURPLE, PURPLE_D, ss(0.2, -0.6, sin(th))), up=Z, e=4, n=16, capk=0.3)
    b.tube([vc + X * 0.05 - Y * 0.20, vc + X * 0.05 + Y * 0.20], [(0.085, 0.05), (0.085, 0.05)], 'hull', DARK, up=Z, e=4, n=12, capk=0.1, mat=JOINT)
    for y in (-0.12, 0.0, 0.12):
        b.tube([vc + V((0.10, y, 0)), vc + V((0.145, y, 0))], [(0.042, 0.03), (0.04, 0.028)], 'hull', VIOLET, up=Z, e=4, n=8, capk=0.15, mat=GLOW)
    # brow ridge over the visor
    b.tube([vc + V((-0.03, -0.30, 0.10)), vc + V((0.03, 0, 0.115)), vc + V((-0.03, 0.30, 0.10))], [(0.07, 0.03), (0.09, 0.035), (0.07, 0.03)],
           'hull', mix(SILVER, SILVER_D, 0.3), up=Z, k=9, e=3, n=10, capk=0.5)
    for s in (1, -1):
        b.side = s
        for t, deg, ln, wd, sc in ((0.86, 38, 0.10, 0.06, 1.0), (0.50, 14, 0.13, 0.075, 1.06), (0.16, 40, 0.10, 0.06, 1.0)):
            p, n = hull_pt(t, deg, sc + 0.02)
            gem(b, p, n, Z, ln, wd, 'hull')
    b.side = 1
    build_dome(b)

def build_dome(b):
    """The shield crystal: a faceted glowing hemisphere in a silver cage (collar, six ribs, crown ring, cap stone)."""
    FACET = (GLOW_S, GLOW_M, GLOW_D, GLOW_S, GLOW, GLOW_D, GLOW_M, GLOW_S, GLOW_D, GLOW_M, GLOW_S)
    NR, NA = 7, 16
    els = [-12] + [78 * i / (NR - 1) for i in range(NR)]
    pts = [DC + Z * DR * sin(radians(e_)) for e_ in els]
    rad = [DR * cos(radians(e_)) for e_ in els]
    b.tube(pts, rad, 'dome', VIOLET, up=X, n=NA, capk=0.42,
           mat=lambda t, th: FACET[(int(t * (NR + 0.999)) * 5 + int(th / (2 * pi) * NA) * 3 + int(t * (NR + 0.999)) // 2) % len(FACET)])
    # collar on the hull
    b.tube([DC - Z * 0.10, DC - Z * 0.06, DC + Z * 0.015, DC + Z * 0.04], [DR * 1.0, DR * 1.09, DR * 1.07, DR * 0.99], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.7, t)), PURPLE, ss(0.25, 0.4, t) * ss(0.6, 0.45, t)), up=X, n=36, capk=0.0,
           caps=(False, False))
    EL1 = 66
    for s in (1, -1):
        b.side = s
        for az in (38, 95, 150):
            path = [dome_pt(az, e_, 1.025)[0] for e_ in (0, 22, 44, EL1)]
            _, n = dome_pt(az, 35)
            b.tube(path, [(0.05, 0.022), (0.036, 0.02), (0.03, 0.018), (0.03, 0.018)], 'dome',
                   lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.2, 1, sin(th))), PURPLE, ss(0.75, 0.95, abs(cos(th))) * 0.7),
                   up=n, k=13, e=3, n=8, capk=0.3)
            # shield plate with a crystal at the foot of each rib
            p, n = dome_pt(az, 15, 1.05)
            gem(b, p, n, Z, 0.125, 0.085, 'dome', frame=SILVER, R=DR, fk=1.6)
    b.side = 1
    # crown ring and cap stone
    cz = DR * sin(radians(EL1))
    cr_ = DR * cos(radians(EL1))
    b.tube([DC + Z * (cz - 0.03), DC + Z * (cz + 0.01), DC + Z * (cz + 0.05)], [cr_ * 1.12, cr_ * 1.22, cr_ * 1.0], 'dome',
           lambda t, th, co: mix(SILVER, PURPLE, ss(0.6, 0.9, t) * 0.6), up=X, n=18, capk=0.1)
    b.tube([DC + Z * (cz + 0.04), DC + Z * (cz + 0.075), DC + Z * (cz + 0.10)], [cr_ * 0.80, cr_ * 0.62, cr_ * 0.2], 'dome', VCORE, up=X, n=8,
           capk=0.3, mat=lambda t, th: (CORE, GLOW_M)[int(th / (2 * pi) * 8) % 2])
    # spike at the front of the collar
    p, n = dome_pt(0, 4, 1.08)
    b.tube([p - Z * 0.06, p + Z * 0.02 + n * 0.02, p + Z * 0.12 + n * 0.05], [(0.05, 0.03), (0.035, 0.025), (0.004, 0.004)], 'hull', SILVER,
           up=n, e=1.5, n=8, capk=1.0)

# ------------------------------------------------------------------ cannons
GUNC = V((-0.10, 0.90, 1.56))
MUZZLE = GUNC + X * 1.46

def build_cannon(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    mount, gun, bar = 'mount' + sfx, 'gun' + sfx, 'barrel' + sfx
    g = GUNC
    bone(mount, (-0.10, 0.48, 1.54), (-0.10, 0.72, 1.56), 'hull', s)
    bone(gun, g, g + X * 0.4, mount, s)
    bone(bar, g + X * 0.3, g + X * 0.8, gun, s)
    # mount: a thick dark axle from the hull flank with a collar
    b.tube([(-0.10, 0.44, 1.52), (-0.10, 0.76, 1.56)], [0.13, 0.12], mount, lambda t, th, co: mix(GUNM, DARK, 0.5 * sin(t * pi * 4) ** 2),
           up=Z, n=14, mat=JOINT)
    b.tube([(-0.10, 0.56, 1.535), (-0.10, 0.63, 1.545)], [0.165, 0.165], mount, mix(SILVER_D, GUNM, 0.3), up=Z, n=8, capk=0.1, mat=JOINT)
    # housing: a boxy shoulder block, chamfered toward the barrel, crystal on top, hexagonal crystal cap outside
    b.tube([g + X * -0.44, g + X * -0.40, g + X * 0.10, g + X * 0.27, g + X * 0.30],
           [(0.14, 0.14), (0.18, 0.175), (0.18, 0.175), (0.145, 0.14), (0.12, 0.115)], gun, box(0.80, ends=0.06), e=5, n=24, capk=0.15)
    gem(b, g + V((-0.15, 0.0, 0.178)), Z, X, 0.15, 0.085, gun, R=None)
    hc = g + V((-0.17, 0.17, 0.0))
    b.tube([hc, hc + Y * 0.035, hc + Y * 0.05], [0.14, 0.14, 0.115], gun, lambda t, th, co: mix(PURPLE, PURPLE_D, ss(0.5, 1.0, t) * 0.5),
           up=Z, n=6, capk=0.05)
    b.tube([hc + Y * 0.045, hc + Y * 0.062, hc + Y * 0.075], [0.095, 0.085, 0.04], gun, VIOLET, up=Z, n=6, capk=0.1,
           mat=lambda t, th: GLOW if t < 0.6 else CORE)
    # rear block
    b.tube([g + X * -0.62, g + X * -0.58, g + X * -0.42], [0.10, 0.135, 0.135], gun, lambda t, th, co: mix(GUNM, DARK, 0.25 * sin(th * 4) ** 2),
           n=8, capk=0.15, mat=JOINT)
    # barrel group (recoils): dark root cylinder, long boxy barrel with a glowing strip on each side, vented muzzle
    # block and a two-pronged emitter around a glowing core
    b.tube([g + X * 0.22, g + X * 0.58], [0.108, 0.10], bar, lambda t, th, co: mix(GUNM, DARK, 0.4 * sin(t * pi * 3) ** 2), n=14, mat=JOINT)
    b.tube([g + X * 0.36, g + X * 0.43], [(0.125, 0.125), (0.125, 0.125)], bar, mix(SILVER_D, GUNM, 0.4), e=4, n=12, capk=0.15, mat=JOINT)
    b.tube([g + X * 0.53, g + X * 0.56, g + X * 1.13, g + X * 1.16], [(0.08, 0.085), (0.098, 0.105), (0.095, 0.10), (0.08, 0.085)], bar,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.3, 1, sin(th)) * 0.7), mix(SILVER_D, GUNM, 0.4), ss(-0.3, -0.8, sin(th))),
           e=6, n=16, capk=0.15)
    for dy in (0.094, -0.094):
        b.tube([g + V((0.60, dy, 0)), g + V((1.10, dy, 0))], [(0.02, 0.05), (0.02, 0.05)], bar, PURPLE_D, e=5, n=8, capk=0.3)
        b.tube([g + V((0.63, dy * 1.14, 0)), g + V((1.07, dy * 1.14, 0))], [(0.014, 0.03), (0.014, 0.03)], bar, VIOLET, e=4, n=8, capk=0.3, mat=GLOW)
    b.tube([g + X * 1.08, g + X * 1.11, g + X * 1.30, g + X * 1.32], [(0.11, 0.11), (0.135, 0.135), (0.135, 0.135), (0.11, 0.11)], bar,
           lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.3, -0.7, sin(th))), PURPLE, ss(0.12, 0.18, t) * ss(0.30, 0.24, t)),
           e=5, n=20, capk=0.15)
    for x in (1.17, 1.215, 1.26):   # vents on the top and on the outer face
        b.tube([g + V((x, -0.07, 0.137)), g + V((x, 0.07, 0.137))], [(0.012, 0.008), (0.012, 0.008)], bar, DARK, up=Z, e=4, n=6, mat=JOINT)
        b.tube([g + V((x, 0.137, -0.06)), g + V((x, 0.137, 0.06))], [(0.012, 0.008), (0.012, 0.008)], bar, DARK, up=Y, e=4, n=6, mat=JOINT)
    b.tube([g + V((1.20, 0, 0.13)), g + V((1.27, 0, 0.175)), g + V((1.31, 0, 0.17))], [(0.03, 0.02), (0.03, 0.02), (0.02, 0.012)], bar, SILVER_D,
           e=4, n=8, capk=0.3)
    for dz in (0.088, -0.088):
        b.tube([g + V((1.28, 0, dz)), g + V((1.42, 0, dz)), g + V((1.48, 0, dz * 0.78))], [(0.115, 0.04), (0.105, 0.04), (0.08, 0.03)], bar,
               lambda t, th, co, dz=dz: mix(mix(SILVER, SILVER_D, ss(0.4, -0.6, sin(th) * (1 if dz > 0 else -1))), PURPLE, ss(0.55, 0.8, t) * 0.8),
               e=5, n=14, capk=0.2)
    b.blob(g + X * 1.37, X * 0.10, 0.085, 0.05, bar, VIOLET, mat=GLOW, n=10, k=6, e=3)
    b.blob(g + X * 1.43, X * 0.06, 0.06, 0.04, bar, VCORE, mat=CORE, n=10, k=6)

# ------------------------------------------------------------------ legs
LEGDEF = (('.FL', radians(45), 1, 0.25), ('.FR', radians(45), -1, 0.75),      # suffix, angle, side, phase
          ('.BL', radians(135), 1, 0.0), ('.BR', radians(135), -1, 0.5))

def build_leg(b, sfx, ang, s):
    b.side = s
    u, tn = V((cos(ang), sin(ang), 0)), V((-sin(ang), cos(ang), 0))

    def P(r, z, l=0.0):
        return u * r + Z * z + tn * l
    H, M, K, A = P(0.44, 0.84), P(0.84, 0.80), P(1.22, 1.00), P(1.30, 0.27)
    T = A + u * 0.30 - Z * 0.23
    th_, sh_, ft_ = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, H, K, 'pelvis', s); bone(sh_, K, A, th_, s); bone(ft_, A, T, sh_, s)
    strut = lambda t, th, co: mix(mix(GUNM, SILVER_D, 0.25), DARK, ss(-0.2, -0.9, sin(th)) * 0.6)
    # hip socket on the chassis; thigh: two dark struts with slotted hinges
    b.tube([P(0.30, 0.84), P(0.42, 0.84)], [(0.15, 0.12), (0.13, 0.11)], 'pelvis', SILVER_D, up=Z, e=3, n=12, capk=0.2)
    joint(b, H, tn, 0.115, 0.12, th_)
    b.tube([H, M], [(0.085, 0.075), (0.08, 0.07)], th_, strut, up=Z, e=4, n=10, mat=JOINT)
    b.tube([H.lerp(M, 0.3), H.lerp(M, 0.75)], [(0.10, 0.045), (0.10, 0.045)], th_, mix(GUNM, DARK, 0.5), up=tn, e=4, n=8, capk=0.3, mat=JOINT)
    joint(b, M, tn, 0.10, 0.105, th_)
    b.tube([M, K], [(0.08, 0.07), (0.085, 0.075)], th_, strut, up=Z, e=4, n=10, mat=JOINT)
    b.tube([M.lerp(K, 0.3), M.lerp(K, 0.75)], [(0.10, 0.045), (0.10, 0.045)], th_, mix(GUNM, DARK, 0.5), up=tn, e=4, n=8, capk=0.3, mat=JOINT)
    joint(b, K, tn, 0.115, 0.125, sh_)
    # shin: inner strut and piston, and a big armour plate standing outside the knee with two crystals
    b.tube([K, P(1.28, 0.62), A], [(0.08, 0.07), (0.075, 0.07), (0.07, 0.065)], sh_, strut, up=tn, e=3.5, n=10, mat=JOINT)
    b.tube([K + u * 0.02, P(1.34, 0.98)], [(0.08, 0.07), (0.10, 0.07)], sh_, GUNM, up=tn, e=3, n=10, mat=JOINT)
    path = [P(1.35, 1.22), P(1.41, 1.00), P(1.44, 0.66), P(1.39, 0.36)]
    rad = [(0.10, 0.045), (0.26, 0.08), (0.24, 0.09), (0.20, 0.08)]

    def scol(t, th, co):
        c = mix(SILVER, SILVER_L, ss(0.3, 1.0, sin(th)) * 0.7)
        c = mix(c, PURPLE, max(ss(0.78, 0.93, abs(cos(th))), ss(0.80, 0.86, t) * ss(0.97, 0.91, t), ss(0.10, 0.03, t)))
        c = mix(c, PURPLE_D, ss(0.95, 1.0, t))
        return mix(c, mix(SILVER_D, GUNM, 0.5), ss(-0.25, -0.7, sin(th)))
    b.tube(path, rad, sh_, scol, up=u, k=21, n=24, e=3.0, bend=-0.16, capk=1.3)
    fine = cr(path, 101)
    for i, ln, wd in ((33, 0.17, 0.10), (70, 0.075, 0.045)):
        gd = (fine[i + 8] - fine[i - 8]).normalized()
        gn = (u * -gd.z + Z * gd.dot(u)).normalized()
        gem(b, fine[i] + gn * 0.09, gn, gd, ln, wd, sh_, R=0.6)
    # foot: ankle block and four claws (one forward, two to the sides, a short heel)
    joint(b, A, tn, 0.075, 0.10, sh_)
    b.tube([A + Z * 0.05, A - Z * 0.10, A - Z * 0.17], [(0.11, 0.11), (0.14, 0.14), (0.15, 0.15)], ft_,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.5), DARK, ss(0.6, 1.0, t) * 0.5), up=u, e=3, n=12, capk=0.1, mat=JOINT)
    for deg, ln in ((0, 0.34), (95, 0.27), (-95, 0.27), (180, 0.20)):
        d = u * cos(radians(deg)) + tn * sin(radians(deg))
        b.tube([A + d * 0.06 - Z * 0.02, A + d * ln * 0.62 - Z * 0.13, A + d * ln - Z * 0.225],
               [(0.075, 0.06), (0.09, 0.065), (0.065, 0.04)], ft_,
               lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.5, -0.2, sin(th))), GUNM, max(ss(0.0, -0.6, sin(th)), ss(0.35, 0.0, t))),
               up=Z, e=4.5, n=10, capk=0.25)

def build(b):
    build_body(b)
    for s in (1, -1):
        build_cannon(b, s)
    for sfx, ang, s, _ in LEGDEF:
        build_leg(b, sfx, ang, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
STRIDE, DUTY, LIFT = 0.34, 0.75, 0.16

def legs():
    return [dict(bones=('thigh' + sfx, 'shin' + sfx, 'foot' + sfx), pole=(0, 0, 1), ph=ph, lift=LIFT, s=s, droop=8)
            for sfx, ang, s, ph in LEGDEF]

def walk(f):
    """A heavy creeping walk, one leg at a time (rear left, front left, rear right, front right). The chassis shifts
    away from the leg in the air and drops a little as each foot lands; hull, dome and cannons follow late."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    lean = V((0, 0, 0))
    for sfx, ang, s, ph in LEGDEF:
        p = (phi + ph) % 1.0
        sw = sin(pi * (p - DUTY) / (1 - DUTY)) if p > DUTY else 0.0
        lean -= V((cos(ang), sin(ang) * s, 0)) * sw
    bob = 0.020 * cos(4 * w + 0.6)
    fk = {
        'pelvis': (Rx(radians(2.4) * lean.y) @ Ry(radians(-1.8) * lean.x), (0.03 * lean.x, 0.045 * lean.y, bob - 0.012)),
        'hull': (Rz(radians(1.6) * sin(w - 0.4)) @ Rx(radians(-1.2) * lean.y) @ Ry(radians(1.4) * sin(4 * w - 0.5)),
                 (0, 0, 0.012 * cos(4 * w - 0.6))),
        'dome': (Ry(0.0), (0, 0, 0.008 * cos(4 * w - 1.6))),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['mount' + sfx] = (Rx(s * radians(1.2) * sin(2 * w - 0.8 + o)),)
        fk['gun' + sfx] = (Ry(radians(2.2) * sin(4 * w - 1.6 + o * 0.5)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing its ground, from and to the rest pose: the chassis shifts slowly from side to side over the four
    planted feet and sinks and rises twice, the hull turns to one side and the other and rocks, the crystal dome
    rides up and down and swells with each breath (a tenth wider, a third higher), and the two cannons track up and down out of step. One small
    gesture: the hull dips its nose and the cannons lift as if sighting (frames 18-34)."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(2 * w)
    sight = curve([(0, 0, 's'), (18, 0, 's'), (23, 1, 's'), (28, 0.8, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(3.0) * sin(w)) @ Ry(d(1.5) * osc(2 * w, 0.4)), (0.02 * osc(2 * w, 1.0), 0.06 * sin(w), -0.055 * br)),
        'hull': (Rz(d(9) * osc(w, 0.5)) @ Rx(-d(2.0) * sin(w)) @ Ry(d(2.5) * osc(2 * w, 0.7) + d(4) * sight),
                 (0, 0, 0.02 * osc(2 * w, 0.8))),
        'dome': (Ry(0.0), (0, 0, 0.03 * osc(2 * w, 1.4))),
    }
    dm = 1 + 0.11 * br
    scales = {'dome': (dm, 1 + 0.32 * br, dm)}       # bone space: the second value is the height
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi / 2
        fk['mount' + sfx] = (Rx(s * d(3) * osc(2 * w, 0.8 + o)),)
        fk['gun' + sfx] = (Ry(d(6) * osc(w, 0.9 + 2 * o) - d(9) * sight),)
        fk['barrel' + sfx] = (Ry(0.0),)
    return fk, planted, scales

FIRE = {'.L': 6.0, '.R': 10.0}   # pose frame at which each cannon fires

def attack(f):
    """Phase Disruptor: squat and brace (0-5), the left cannon fires at 6 and the right at 10, each with a hard
    barrel recoil that rocks the hull back and twists it, then settle into the rest pose at 24. Feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    kick = lambda lag: c([(5.5, 0, 's'), (7, 1, 'o'), (12.5, 0, 's')], lag)   # 0..1 after a shot
    kl, kr = kick(0), kick(4)
    brace = c([(5, 1, 's'), (12, 1, 's'), (18, 0.2, 's')])
    rebound = c([(14, 0, 's'), (17.5, 1, 's'), (21, -0.3, 's')])              # the body swings forward after the volley
    fk = {
        'pelvis': (Ry(d(2.5 * brace - 2.5 * (kl + kr) + 1.5 * rebound)),
                   (-0.03 * brace - 0.06 * (kl + kr) + 0.03 * rebound, 0.025 * (kr - kl), -0.08 * brace)),
        'hull': (Rz(d(4.5 * (kl - kr))) @ Ry(d(3.5 * brace - 7.0 * (kl + kr) + 2.5 * rebound)), (-0.05 * (kl + kr), 0, 0)),
        'dome': (Ry(d(-2.0 * (kl + kr))), (0, 0, 0.012 * (kl + kr))),
    }
    for s, sfx, k in ((1, '.L', kl), (-1, '.R', kr)):
        fk['mount' + sfx] = (Ry(d(-3.0 * k)),)
        fk['gun' + sfx] = (Ry(d(-3.5 * brace - 4.0 * k)),)
        fk['barrel' + sfx] = (Ry(0.0), (-0.26 * k, 0, 0))
    return fk, planted, {}

def fx_trails():
    """Per cannon: a starburst at the muzzle and a bolt that leaves forward with a fading trail (frames = pose + 1)."""
    out = []
    speed = 0.7
    for s, sfx in ((1, '.L'), (-1, '.R')):
        f0 = FIRE[sfx] + 1.0
        M = V((MUZZLE.x, MUZZLE.y * s, MUZZLE.z - 0.02))

        def flash(f, M=M, f0=f0, R=0.55):
            a = 2 * pi * (f - f0) / 1.75 + 0.6
            return M, M + X * 0.6 * R + (Y * cos(a) + Z * sin(a)) * R

        def bolt(off, M=M, f0=f0):
            return lambda f: (M + X * (0.05 + speed * (f - f0)) + off, M + X * (0.05 + speed * (f - f0)))
        out.append(dict(seg=flash, window=(f0, f0 + 1.75), reach=1.0, fade=3.5, sparks=0.07, spark_size=1.3))
        out.append(dict(seg=lambda f, M=M, f0=f0: flash(f, M, f0 - 0.875, 0.33), window=(f0, f0 + 1.75), reach=1.0, fade=2.5,
                        sparks=0, color=VCORE))
        for i, off in enumerate((Z, -Z, Y, -Y)):
            out.append(dict(seg=bolt(off * 0.19), window=(f0, f0 + 5.5), reach=1.0, fade=1.7, sparks=0, color=VCORE))   # the bolt
            out.append(dict(seg=bolt(off * 0.095), window=(f0, f0 + 5.5), reach=1.0, fade=7.0, sparks=0.3 if i == 0 else 0))  # its trail
    return out

def violet_bloom(path):
    """The kit's bloom, limited to very bright saturated violet pixels (the strike effect, crystals and coils): the
    stock one also blooms the pale silver armour and the whole dome and washes the unit out to pink-white."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.88) / 0.12, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.25) / 0.2, 0, 1)
    bright = bright * (a[:, :, 2:3] > a[:, :, 1:2] * 1.15) * np.clip((a[:, :, 0:1] - 0.72) / 0.15, 0, 1)   # not the dome's own facets
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.45), (16, 0.5), (40, 0.4)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = violet_bloom

UNIT = dict(
    slug='void_goliath',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/void_goliath_idle.png',
    describe='a heavy four-legged alien assault walker of polished silver-white armour with purple trim, a glowing violet faceted crystal shield dome on top and two side-mounted disruptor cannons',
    paint_style='polished silver-white armour plates with violet-purple trim bands, dark gunmetal joints and struts, glowing violet diamond crystals, a faceted violet crystal dome and glowing violet cannon coils.',
    build=build,
    materials=MATS,
    limb_bones=('thigh', 'shin', 'foot', 'mount', 'gun', 'barrel'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=VIOLET, trails=fx_trails()),
)
# the muzzle fans and bolt ribbons stack more transparent layers than Cycles' default of 8 (they rendered black edge-on)
bpy.context.scene.cycles.transparent_max_bounces = 48
run(UNIT, __file__)
