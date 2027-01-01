"""Thermal Tripod (tripod_annihilator, Cosmic Enclave). Run: ../kit/unit.sh tripod_annihilator stills clip=Walk clip=Attack

A towering three-legged walker: one long leg on the centre line at the back, two in front at +-60 degrees. A small
pelvis block carries a ribbed neck and a nose-down layered shell head with two pauldron shells, swept crests and
two heat-lance cannons hanging under the pauldrons. The attack sweeps both lances across the ground in front."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

SLUG = 'tripod_annihilator'
SILVER = L(0.74, 0.76, 0.81); SILVER_L = L(0.86, 0.87, 0.91); SILVER_D = L(0.52, 0.55, 0.63)
PURPLE = L(0.56, 0.34, 0.76); PURPLE_D = L(0.36, 0.22, 0.52); PURPLE_L = L(0.70, 0.50, 0.88)
GUNM = L(0.33, 0.34, 0.39); DARK = L(0.14, 0.14, 0.17)
VIOLET = L(0.62, 0.28, 0.95); VCORE = L(0.88, 0.70, 1.0)
HULL, JOINT, GLOW, CORE = range(4)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25)]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone, frame=PURPLE, R=0.45):
    """A faceted diamond crystal on a surface curved with radius R (None: flat): purple setting, glowing stone,
    bright core. Each is a double pyramid whose girdle is sunk by the surface's sag, so no corner floats."""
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
        pyr(1.36, h * 0.35, lambda t, th_, co: mix(frame, PURPLE_D, ss(0.3, 0.9, abs(2 * t - 1))), HULL)
    pyr(1.0, h * 0.8, VIOLET, GLOW)
    pyr(0.5, h * 1.0, VCORE, CORE)

def joint(b, c, axis, r, w, bone, color=GUNM):
    """A hinge: a short cylinder along `axis` with a lighter boss on each end."""
    c, axis = V(c), V(axis).normalized()
    b.tube([c - axis * w, c - axis * w * 0.98, c + axis * w * 0.98, c + axis * w], [r * 0.9, r, r, r * 0.9], bone,
           lambda t, th, co: mix(color, DARK, 0.3 + 0.3 * sin(th * 4) ** 2), n=14, capk=0.15, mat=JOINT)
    for sg in (1, -1):
        b.blob(c + axis * w * sg, axis * 0.025, r * 0.55, r * 0.55, bone, mix(SILVER_D, GUNM, 0.4), n=10, k=5, mat=JOINT)

def plate(band=(-0.34, -0.10), ends=0.06):
    """Colour of a hull plate: silver with a soft sheen on top, a purple trim band above the lower edge and at
    both ends, dark underneath."""
    def col(t, th, co):
        s = sin(th)
        c = mix(SILVER, SILVER_L, ss(0.3, 1.0, s) * 0.8)
        c = mix(c, SILVER_D, ss(0.25, -0.1, s) * 0.5)
        trim = ss(band[1] + 0.06, band[1], s) * ss(band[0] - 0.04, band[0], s)
        trim = max(trim, ss(ends, ends * 0.5, t), ss(1 - ends, 1 - ends * 0.5, t)) if ends else trim
        c = mix(c, PURPLE, trim)
        return mix(c, mix(SILVER_D, GUNM, 0.65), ss(band[0], band[0] - 0.05, s))
    return col

# ------------------------------------------------------------------ head
PEL = V((0, 0, 2.10))
HR, HF = V((-0.62, 0, 3.16)), V((0.78, 0, 2.56))
AX = (HF - HR).normalized()
DORS = V((-AX.z, 0, AX.x))
EGG = [(0, (0.15, 0.14)), (0.22, (0.37, 0.32)), (0.5, (0.41, 0.36)), (0.8, (0.28, 0.25)), (1, (0.05, 0.06))]
EXP = 2.3
HULLB = (0.06, 0, 2.60)   # head of the hull bone: top of the neck

def hp(t):
    return HR.lerp(HF, t)

def hull_pt(t, deg, scale=1.0):
    """Point and outward normal on the head shell at path fraction t, `deg` degrees from the left side toward the top."""
    def pt(t, deg):
        a, bb = keyed(EGG, t) * scale
        c, s = cos(radians(deg)), sin(radians(deg))
        return hp(t) + Y * copysign(abs(c) ** (2 / EXP), c) * a + DORS * copysign(abs(s) ** (2 / EXP), s) * bb
    n = (pt(t + 0.02, deg) - pt(t - 0.02, deg)).cross(pt(t, deg - 3) - pt(t, deg + 3)).normalized()
    return pt(t, deg), n

PLATES = ((0.0, 0.40, 1.12, -0.22), (0.32, 0.74, 1.05, -0.30), (0.68, 1.0, 1.0, -0.18))   # t0, t1, scale, lower edge

def plate_scale(t):
    return 1.12 if t < 0.32 else 1.05 if t < 0.70 else 1.0

def build_head(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', PEL, PEL + Z * 0.3, 'root')
    bone('hull', HULLB, V(HULLB) + X * 0.4, 'pelvis')
    bone('crest', (-0.50, 0, 3.30), (-1.00, 0, 3.45), 'hull')
    # pelvis: a compact block with a collar; the hip struts are added by the legs
    b.tube([PEL - Z * 0.19, PEL - Z * 0.13, PEL + Z * 0.08, PEL + Z * 0.15], [(0.16, 0.16), (0.25, 0.25), (0.27, 0.27), (0.18, 0.18)],
           'pelvis', lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.8, t)), PURPLE, ss(0.78, 0.9, t) * ss(1.0, 0.94, t)),
           up=X, e=3.2, n=24, capk=0.25)
    b.blob(PEL - Z * 0.21, (0, 0, 0.07), 0.14, 0.14, 'pelvis', GUNM, up=X, mat=JOINT)
    gem(b, PEL + X * 0.272, X, Z, 0.07, 0.06, 'pelvis', R=0.3)
    # neck: dark bellows up into the head
    b.tube([PEL + Z * 0.12, (0.02, 0, 2.40), (0.07, 0, 2.64)], [0.14, 0.125, 0.16], 'pelvis',
           lambda t, th, co: mix(DARK, GUNM, sin(t * pi * 6) ** 2), up=X, k=37, n=18, mat=JOINT,
           mod=lambda t, th: 1 + 0.15 * sin(t * pi * 6) ** 2)
    b.tube([(0.06, 0, 2.56), (0.08, 0, 2.67)], [(0.20, 0.18), (0.25, 0.22)], 'hull', mix(SILVER_D, GUNM, 0.3), up=X, e=2.6, n=20, capk=0.2)
    # inner body under the shell
    ts = [0.06 + 0.86 * i / 11 for i in range(12)]
    b.tube([hp(t) - DORS * 0.03 for t in ts], [keyed(EGG, t) * 0.9 for t in ts], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.45), SILVER_D, ss(-0.6, -1.0, sin(th))), up=DORS, e=EXP, n=24)
    # three overlapping shell plates, the rear one highest, the last a pointed beak
    for t0, t1, sc, cut in PLATES:
        ts = [t0 + (t1 - t0) * i / 13 for i in range(14)]
        rad = [keyed(EGG, t) * sc * (1 + 0.03 * sin(pi * i / 13)) for i, t in enumerate(ts)]
        b.tube([hp(t) + DORS * 0.02 * (sc - 1) * 10 for t in ts], rad, 'hull', plate(band=(cut, cut + 0.12), ends=0.07 if t1 < 1 else 0.0),
               up=DORS, e=EXP, n=32, capk=0.55 if t1 < 1 else 1.6, mod=lambda t, th, cut=cut: 1.0 if sin(th) > cut else 0.9)
    # crystals: one large on each plate's ridge, smaller ones down the flanks
    for t, ln, wd in ((0.20, 0.17, 0.11), (0.53, 0.22, 0.14), (0.86, 0.10, 0.06)):
        p, n = hull_pt(t, 90, plate_scale(t) * 1.03)
        gem(b, p + DORS * 0.02 * (plate_scale(t) - 1) * 10, n, AX, ln, wd, 'hull')
    for s in (1, -1):
        b.side = s
        for t, deg, ln, wd in ((0.56, 30, 0.12, 0.07), (0.80, 38, 0.07, 0.04), (0.10, 50, 0.07, 0.045)):
            p, n = hull_pt(t, deg, plate_scale(t) * 1.03)
            gem(b, p, n, AX, ln, wd, 'hull')
        # mandibles under the beak and a glowing eye slit on each side of the dark face
        f0 = hp(0.80) - DORS * 0.14
        b.tube([f0 + Y * 0.15 - AX * 0.12, f0 + Y * 0.16 + AX * 0.06 - DORS * 0.10, f0 + Y * 0.10 + AX * 0.20 - DORS * 0.22],
               [(0.06, 0.035), (0.05, 0.03), (0.008, 0.008)], 'hull', lambda t, th, co: mix(PURPLE, PURPLE_D, t), up=X, k=9, n=8, capk=1.5)
        b.tube([f0 + Y * 0.075 + AX * 0.02 - DORS * 0.085, f0 + Y * 0.095 + AX * 0.12 - DORS * 0.07], [(0.028, 0.014), (0.02, 0.012)],
               'hull', VIOLET, up=DORS, n=8, mat=GLOW)
    b.side = 1
    f0 = hp(0.80) - DORS * 0.14
    b.blob(f0, AX * 0.20, 0.15, 0.09, 'hull', mix(GUNM, DARK, 0.5), up=DORS, e=2.4, n=16, mat=JOINT)
    # rear crest: a raised plate sweeping up and back over the rear shell
    c0, c1 = V(BONES['crest'][0]), V(BONES['crest'][1])
    cd = (c1 - c0).normalized()
    cn = V((-cd.z, 0, cd.x))
    b.tube([c0 - cd * 0.36 - cn * 0.05, c0 - cn * 0.0, c0 + cd * 0.26, c0 + cd * 0.50], [(0.16, 0.035), (0.26, 0.045), (0.19, 0.035), (0.02, 0.015)], 'crest',
           lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.0, -0.6, sin(th))), PURPLE, ss(0.72, 0.9, abs(cos(th)))),
           up=cn, k=13, n=20, e=2.6, bend=-0.3, capk=1.5)
    gem(b, c0 + cd * 0.10 + cn * 0.05, cn, cd, 0.11, 0.07, 'crest')

# ------------------------------------------------------------------ pauldrons, arms, heat lances
GD = V((cos(radians(18)), 0, -sin(radians(18))))     # barrel axis in the rest pose: forward and 18 degrees down
GU = V((-GD.z, 0, GD.x))
GUNC = V((0.05, 0.78, 2.36))                         # the gun's pivot, on the barrel axis
MUZ = GUNC + GD * 1.50

FIN0, FIN1 = (-0.36, 0.74, 3.08), (-0.70, 0.86, 3.27)

def gp(a, l=0.0, u=0.0):
    return GUNC + GD * a + Y * l + GU * u

def build_shoulder(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, fin, arm, gun, bar = ('shoulder' + sfx, 'fin' + sfx, 'arm' + sfx, 'gun' + sfx, 'barrel' + sfx)
    SC = V((-0.06, 0.66, 2.90))
    a0 = V((-0.04, 0.76, 2.70))
    a1 = gp(-0.10, 0, 0.17)
    bone(sh, (-0.06, 0.38, 2.86), (-0.06, 0.78, 2.90), 'hull', s)
    bone(fin, FIN0, FIN1, sh, s)
    bone(arm, a0, a1, sh, s)
    bone(gun, GUNC, GUNC + GD * 0.5, arm, s)
    bone(bar, gp(0.1), gp(0.6), gun, s)
    # pauldron: a dome, nose down like the head, with a trim band above its lower edge
    k = 16
    up = (DORS + Y * 0.25).normalized()
    b.tube([SC - AX * 0.42 * cos(pi * (i + 0.5) / k) for i in range(k)],
           [(0.27 * sin(pi * (i + 0.5) / k) ** 0.8, 0.23 * sin(pi * (i + 0.5) / k) ** 0.8) for i in range(k)], sh,
           plate(band=(-0.10, 0.10), ends=0.0), up=up, e=2.5, n=32, capk=0.35,
           mod=lambda t, th: 1.0 if sin(th) > -0.10 else 0.5)
    b.blob(SC - DORS * 0.02, AX * 0.30, 0.20, 0.09, sh, mix(GUNM, DARK, 0.3), up=DORS, e=2.4, n=16, k=8, mat=JOINT)
    gem(b, SC + up * 0.225 + AX * 0.04, up, AX, 0.16, 0.10, sh)
    gem(b, SC + AX * 0.28 + up * 0.14, up + AX * 0.6, AX, 0.06, 0.04, sh)
    gem(b, SC + Y * 0.245 + DORS * 0.09, Y + DORS * 0.4, AX, 0.09, 0.055, sh)
    b.tube([(-0.06, 0.28, 2.84), (-0.06, 0.56, 2.87)], [0.09, 0.10], sh, GUNM, up=Z, n=10, mat=JOINT)
    # fin: a blade swept up and back from behind the dome
    f0, f1 = V(FIN0), V(FIN1)
    fd = (f1 - f0).normalized()
    fn = V((0.25, 1, -0.15)).normalized()
    b.tube([f0 - fd * 0.22, f0, f0.lerp(f1, 0.5), f1], [(0.08, 0.025), (0.12, 0.03), (0.08, 0.022), (0.01, 0.01)], fin,
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.8, t)), PURPLE, max(ss(0.28, 0.1, t), ss(0.8, 0.97, abs(cos(th))) * 0.8)),
           up=fn, k=13, n=12, e=2.2, capk=2.0)
    # arm: shoulder hinge under the dome, a bowed strut, elbow hinge on top of the lance
    joint(b, a0, Y, 0.085, 0.10, arm)
    b.tube([a0, a0.lerp(a1, 0.5) - X * 0.07, a1], [(0.065, 0.055), (0.055, 0.05), (0.06, 0.05)], arm, GUNM, up=X, e=3, k=9, n=10, mat=JOINT)
    joint(b, a1, Y, 0.075, 0.12, gun)
    build_gun(b, gun, bar)

def build_gun(b, gun, bar):
    def hull_c(t, th, co):
        return mix(mix(SILVER, SILVER_D, ss(0.3, -0.7, sin(th))), PURPLE, ss(0.80, 0.86, t) * ss(0.97, 0.92, t))
    # receiver: boxy housing with crystals on the outer and upper faces, a counterweight block and a cable behind
    b.tube([gp(-0.40), gp(-0.36), gp(0.16), gp(0.20)], [(0.09, 0.11), (0.115, 0.14), (0.115, 0.14), (0.09, 0.11)], gun, hull_c,
           up=GU, e=5, n=20, capk=0.2)
    b.tube([gp(-0.50), gp(-0.38)], [(0.06, 0.07), (0.08, 0.10)], gun, GUNM, up=GU, e=4, n=12, mat=JOINT)
    b.tube([gp(-0.68), gp(-0.64), gp(-0.50), gp(-0.47)], [(0.08, 0.09), (0.105, 0.12), (0.105, 0.12), (0.08, 0.09)], gun,
           lambda t, th, co: mix(SILVER, SILVER_D, ss(0.3, -0.7, sin(th))), up=GU, e=5, n=16, capk=0.2)
    b.tube([gp(-0.58, 0, -0.10), gp(-0.50, 0, -0.26), gp(-0.30, 0, -0.27), gp(-0.20, 0, -0.12)], [0.028] * 4, gun, DARK, k=13, n=8, mat=JOINT)
    gem(b, gp(-0.09, 0.118), Y, GD, 0.11, 0.07, gun, R=None)
    gem(b, gp(-0.09, 0, 0.142), GU, GD, 0.09, 0.05, gun, R=None)
    gem(b, gp(-0.57, 0.108), Y, GD, 0.05, 0.04, gun, R=None)
    # barrel group: two rails around a glowing coil, a forked muzzle holding the emitter crystal
    for du, h in ((0.078, 0.036), (-0.078, 0.036)):
        b.tube([gp(0.14, 0, du), gp(1.24, 0, du), gp(1.44, 0, du * 0.75)], [(0.085, h), (0.075, h), (0.03, h * 0.6)], bar,
               lambda t, th, co, du=du: mix(mix(SILVER, SILVER_D, ss(0.4, -0.6, sin(th) * (1 if du > 0 else -1))), PURPLE,
                                            ss(0.90, 0.96, t) * 0.8), up=GU, e=5, n=14, capk=0.6)
    b.tube([gp(0.18), gp(1.24)], [0.048, 0.044], bar, GUNM, n=10, mat=JOINT)
    b.tube([gp(0.28), gp(1.10)], [(0.07, 0.036), (0.066, 0.034)], bar, VIOLET, up=GU, k=57, n=12, mat=GLOW,
           mod=lambda t, th: 0.72 + 0.32 * (sin(t * pi * 11) ** 2 > 0.35))
    for a in (0.22, 1.16):
        b.tube([gp(a - 0.03), gp(a + 0.03)], [(0.088, 0.05), (0.088, 0.05)], bar, SILVER_D, up=GU, e=4, n=12, capk=0.2)
    b.tube([gp(1.24), gp(1.35), gp(1.51)], [(0.035, 0.03), (0.055, 0.042), (0.004, 0.004)], bar, VIOLET, up=GU, e=1.3, n=8, mat=GLOW, capk=0.3)
    b.tube([gp(1.29), gp(1.36), gp(1.46)], [(0.02, 0.016), (0.03, 0.024), (0.004, 0.004)], bar, VCORE, up=GU, e=1.3, n=8, mat=CORE, capk=0.3)
    b.tube([gp(0.90, 0, 0.125), gp(1.10, 0, 0.12)], [(0.03, 0.022), (0.03, 0.016)], bar, SILVER_D, up=GU, e=4, n=8, capk=0.3)

# ------------------------------------------------------------------ legs
LEN = 1.06
HIP_R, ANK_R, ANK_Z = 0.40, 1.00, 0.18
LEGDEF = (('.B', pi, 1, 0.0), ('.L', radians(60), 1, 1 / 3), ('.R', radians(60), -1, 2 / 3))   # suffix, angle, side, phase

def build_leg(b, sfx, ang, s):
    b.side = s
    u, tn = V((cos(ang), sin(ang), 0)), V((-sin(ang), cos(ang), 0))

    def P(r, z, l=0.0):
        return u * r + Z * z + tn * l
    H, A = P(HIP_R, PEL.z), P(ANK_R, ANK_Z)
    K, _ = ik2(H, A, LEN, LEN, Z)
    T = A + u * 0.06 - Z * 0.17
    th_, sh_, to_ = 'thigh' + sfx, 'shin' + sfx, 'toe' + sfx
    bone(th_, H, K, 'pelvis', s); bone(sh_, K, A, th_, s); bone(to_, A, T, sh_, s)
    # hip: a strut out of the pelvis with a ring hinge
    b.tube([P(0.14, PEL.z), P(HIP_R - 0.04, PEL.z)], [(0.10, 0.09), (0.085, 0.08)], 'pelvis', GUNM, up=Z, e=3, n=12, capk=0.2, mat=JOINT)
    joint(b, H, tn, 0.115, 0.12, th_)
    # thigh: an armour blade, pointed above the hip, widest below it, with a large crystal on the outer face
    td = (K - H).normalized()
    tno = (Z - td * Z.dot(td)).normalized()      # outward and up, at a right angle to the thigh

    def scol(lo, hi):
        def col(t, th, co):
            c = mix(SILVER, SILVER_L, ss(0.3, 1.0, sin(th)) * 0.7)
            c = mix(c, PURPLE, max(ss(0.80, 0.95, abs(cos(th))) * ss(hi + 0.1, hi, t), ss(lo + 0.06, lo, t), ss(hi - 0.04, hi, t) * ss(hi + 0.08, hi + 0.04, t)))
            return mix(c, mix(SILVER_D, GUNM, 0.5), ss(-0.25, -0.7, sin(th)))
        return col
    tp = [H - td * 0.25 + tno * 0.04, H + td * 0.08 + tno * 0.035, H + td * 0.5 + tno * 0.01, K - td * 0.06]
    b.tube(tp, [(0.03, 0.025), (0.19, 0.09), (0.12, 0.08), (0.07, 0.065)], th_, scol(0.08, 0.86), up=tno, k=19, n=20, e=2.6, capk=1.8)
    fine = cr(tp, 101)
    gd = (fine[40] - fine[24]).normalized()
    gem(b, fine[33] + tno * 0.09, tno, gd, 0.22, 0.10, th_)
    # knee hinge, then the shin: slimmer, tapering to the ankle, with a small crystal under the knee
    joint(b, K, tn, 0.10, 0.105, sh_)
    sd = (A - K).normalized()
    sno = (u - sd * u.dot(sd)).normalized()
    sp = [K + sd * 0.03, K + sd * 0.20 + sno * 0.015, K.lerp(A, 0.6), A - sd * 0.02]
    b.tube(sp, [(0.075, 0.07), (0.095, 0.08), (0.065, 0.06), (0.045, 0.045)], sh_, scol(0.04, 0.40), up=sno, k=17, n=18, e=2.6, capk=0.5)
    fine = cr(sp, 101)
    gem(b, fine[24] + sno * 0.082, sno, sd, 0.11, 0.05, sh_)
    gem(b, fine[66] + sno * 0.058, sno, sd, 0.05, 0.025, sh_)
    # ankle hinge, a hub, and three splayed claws
    joint(b, A, tn, 0.06, 0.075, sh_)
    b.blob(A - Z * 0.05, Z * 0.07, 0.085, 0.085, to_, SILVER_D, up=u, n=12, e=2.5)
    for da in (0.0, radians(118), -radians(118)):
        c = V((cos(ang + da), sin(ang + da), 0))
        base = A - Z * 0.05
        b.tube([base + c * 0.03, base + c * 0.17 + Z * 0.0, base + c * 0.30 - Z * 0.07, base + c * 0.36 - Z * 0.125],
               [(0.06, 0.055), (0.07, 0.06), (0.05, 0.045), (0.006, 0.006)], to_,
               lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.55), SILVER, ss(0.55, 0.95, t)), up=Z, k=11, n=10, e=2.4, capk=1.0)


def build(b):
    build_head(b)
    for s in (1, -1):
        build_shoulder(b, s)
    for sfx, ang, s, _ in LEGDEF:
        build_leg(b, sfx, ang, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 36, 26
STRIDE, DUTY, LIFT = 0.50, 0.70, 0.42

def legs():
    return [dict(bones=('thigh' + sfx, 'shin' + sfx, 'toe' + sfx), pole=(0, 0, 1), ph=ph, lift=LIFT,
                 s=(0 if sfx == '.B' else s), droop=14)
            for sfx, ang, s, ph in LEGDEF]

def walk(f):
    """A slow towering stride, one leg at a time: rear, left, right. The pelvis leans away from the leg in the air
    and sinks as it lands; the head lags behind and nods, the lances, fins and crest sway after it."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    lean = V((0, 0, 0))
    for sfx, ang, s, ph in LEGDEF:
        p = (phi + ph) % 1.0
        sw = sin(pi * (p - DUTY) / (1 - DUTY)) if p > DUTY else 0.0
        lean -= V((cos(ang), sin(ang) * s, 0)) * sw
    bob = 0.03 * cos(3 * w + 0.9)
    fk = {
        'pelvis': (Rx(radians(2.4) * lean.y) @ Ry(radians(-2.2) * lean.x), (0.04 * lean.x, 0.05 * lean.y, bob - 0.035)),
        'hull': (Rz(radians(2.5) * sin(w - 0.5)) @ Rx(radians(-1.6) * lean.y) @ Ry(radians(2.2) * sin(3 * w - 0.3)),
                 (0, 0, 0.015 * cos(3 * w - 0.2))),
        'crest': (Ry(radians(3.0) * sin(3 * w - 1.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 2.1
        fk['shoulder' + sfx] = (Rx(s * radians(1.5) * sin(3 * w - 1.0 + o)),)
        fk['fin' + sfx] = (Ry(radians(3.5) * sin(3 * w - 1.8 + o)) @ Rz(s * radians(2.0) * sin(3 * w - 2.2 + o)),)
        fk['arm' + sfx] = (Ry(radians(2.5) * sin(3 * w - 1.2 + o)),)
        fk['gun' + sfx] = (Ry(radians(-3.0) * sin(3 * w - 1.9 + o)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing watch, from and to the rest pose: the pelvis circles slowly over the three planted feet and sinks and
    rises twice, the head turns to one side and then the other and nods, the crest and fins sway after it and the
    two lances track up and down out of step. One small gesture: both fins flare up and settle (frames 18-34)."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(2 * w)
    flare = curve([(0, 0, 's'), (18, 0, 's'), (23, 1, 's'), (27, 0.7, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(2.5) * sin(w)) @ Ry(d(2.0) * (1 - cos(w))), (0.045 * (1 - cos(w)), 0.07 * sin(w), -0.07 * br)),
        'hull': (Rz(d(13) * osc(w, 0.5)) @ Rx(-d(2.5) * sin(w)) @ Ry(d(3.5) * osc(2 * w, 0.6)), (0, 0, 0.025 * osc(2 * w, 0.9))),
        'crest': (Ry(d(6) * osc(2 * w, 1.6) - d(10) * flare),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 2.1
        fk['shoulder' + sfx] = (Rx(s * d(3) * osc(2 * w, 1.0 + o)),)
        fk['fin' + sfx] = (Ry(d(5 * osc(2 * w, 1.8 + o) - 15 * flare)) @ Rz(s * d(3 * osc(2 * w, 2.2 + o) + 10 * flare)),)
        fk['arm' + sfx] = (Ry(d(4) * osc(w, 1.2 + o)),)
        fk['gun' + sfx] = (Ry(d(8) * osc(w, 0.9 + o)),)
        fk['barrel' + sfx] = (Ry(0.0),)
        scales['barrel' + sfx] = 1.0
    return fk, planted, scales

SWEEP = radians(42)          # the beam's far end goes from this angle on the left to the same on the right
REACH = 2.75                 # ... at this distance from the walker's centre
F_ON, F_OFF = 7.0, 17.0      # pose frames between which the lances burn

def aim_at(f):
    """(weight 0..1 of the aiming pose, yaw of the target, target point on the ground) at pose frame f."""
    w = curve([(0, 0, 's'), (6, 1, 's'), (F_OFF + 1, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    a = curve([(0, 0, 's'), (5.5, SWEEP, 's'), (F_ON, SWEEP, 's'), (F_OFF, -SWEEP, 's'), (F_OFF + 1.5, -SWEEP, 's'), (ATTACK_FRAMES, 0, 's')], f)
    return w, a, V((REACH * cos(a), REACH * sin(a), 0))

def attack(f):
    """Thermal Lance Sweep: the head rears and turns left while both lances swing down onto a point on the ground
    (0-6), they burn from 7 to 17 while head and lances sweep that point across the front to the right, then
    everything eases back to the rest pose at 26. The feet stay planted, the body braces low."""
    d = radians
    w, a, T = aim_at(f)
    burn = curve([(0, 0, 's'), (F_ON - 1, 0, 's'), (F_ON, 1, 'o'), (F_OFF, 1, 's'), (F_OFF + 2, 0, 's'), (ATTACK_FRAMES, 0, 's')], f)
    rear = curve([(0, 0, 's'), (3.5, 1, 's'), (F_ON, 0, 'i'), (ATTACK_FRAMES, 0, 's')], f)     # wind-up
    shake = burn * sin(f * 2.6)
    Rp = Rz(0.14 * a) @ Ry(d(3.0 * w - 2.0 * rear))
    Tp = V((-0.05 * w - 0.03 * rear, 0.04 * sin(a), -0.12 * w + 0.03 * rear))
    Rh = Rz(0.50 * a) @ Ry(d(13.0 * w - 12.0 * rear + 0.5 * shake)) @ Rx(-0.10 * a)
    fk = {'pelvis': (Rp, Tp), 'hull': (Rh, (0, 0, 0.004 * shake)),
          'crest': (Ry(d(-16 * rear - 9 * burn + 1.5 * shake)),)}
    Rinh = Rh @ Rp
    ph, hh = V(BONES['pelvis'][0]), V(BONES['hull'][0])
    hh2 = ph + Tp + Rp.to_3x3() @ (hh - ph)
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        g0 = V(BONES['gun' + sfx][0])
        g = hh2 + Rh.to_3x3() @ (ph + Tp + Rp.to_3x3() @ (g0 - ph) - hh2)
        cur = (Rinh.to_3x3() @ GD).normalized()
        want = cur.slerp((T - g).normalized(), w)
        kick = V((-0.05 * burn - 0.012 * burn * sin(f * 2.6 + s), 0, 0))
        fk['fin' + sfx] = (Ry(d(-14 * rear - 8 * burn)) @ Rz(s * d(9 * burn + 6 * rear)),)
        fk['gun' + sfx] = (cur.rotation_difference(want).to_matrix().to_4x4(),)
        fk['barrel' + sfx] = (Ry(0.0), Rinh.to_3x3() @ kick)
        scales['barrel' + sfx] = 1.0 + 0.06 * burn
    return fk, planted, scales

def muzzle(s):
    """World position of a lance's emitter tip in the pose of the current scene frame."""
    arm = bpy.data.objects[SLUG + 'Rig']
    pb = arm.pose.bones['barrel' + ('.L' if s > 0 else '.R')]
    return arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ V((MUZ.x, MUZ.y * s, MUZ.z))

def fx_trails():
    """Per lance: a glow that builds at the emitter, then the beam from the emitter to a point on the ground that
    sweeps from left to right (a fading sheet plus a bright twisting core), and along the ground a scorch line with
    sparks. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1
    tgt = lambda f: aim_at(f - 1)[2]
    for s in (1, -1):
        def flash(f, s=s, R=0.22, ph=0.0):
            m = muzzle(s)
            ax = (tgt(f) - m).normalized()
            p, q = ax.orthogonal().normalized(), ax.cross(ax.orthogonal().normalized())
            a2 = 2 * pi * (f / 1.5) + ph
            grow = min(1.0, max(0.15, (f - 3) / (on - 3)))
            return m, m + ax * 0.25 * R + (p * cos(a2) + q * sin(a2)) * R * grow
        out.append(dict(seg=flash, window=(4, off + 1.5), reach=1.0, fade=2.5, sparks=0))
        out.append(dict(seg=lambda f, fl=flash: fl(f, R=0.11, ph=1.3), window=(4, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))
        # the beam: muzzle -> ground, bright at the ground; and ground -> muzzle, bright at the muzzle
        out.append(dict(seg=lambda f, s=s: (muzzle(s), tgt(f)), window=(on, off), reach=1.0, fade=1.5, sparks=0))
        out.append(dict(seg=lambda f, s=s: (tgt(f), muzzle(s)), window=(on, off), reach=1.0, fade=1.2, sparks=0))
        for ph in (0.0, pi):
            def core(f, s=s, ph=ph):
                m, t = muzzle(s), tgt(f)
                ax = (t - m).normalized()
                p = ax.orthogonal().normalized()
                q = ax.cross(p)
                o = (p * cos(2 * pi * f + ph) + q * sin(2 * pi * f + ph)) * 0.055
                return m + o, t + o * 1.5
            out.append(dict(seg=core, window=(on, off), reach=1.0, fade=1.4, sparks=0, color=VCORE))

    def scorch(f, lift=0.02, wd=0.16):
        t = tgt(f)
        r = V((t.x, t.y, 0)).normalized()
        return t - r * wd + Z * lift, t + r * wd + Z * lift
    out.append(dict(seg=scorch, window=(on, off), reach=1.0, fade=9.0, sparks=0.045, spark_size=1.7))
    out.append(dict(seg=lambda f: scorch(f, 0.05, 0.07), window=(on, off), reach=1.0, fade=5.0, sparks=0.09, spark_size=1.2, color=VCORE))
    # the impact flare: a short spinning spoke standing on the ground where the beams meet
    def flare(f):
        t = tgt(f)
        a2 = 2 * pi * f / 1.25
        return t + Z * 0.03, t + V((cos(a2) * 0.30, sin(a2) * 0.30, 0.26))
    out.append(dict(seg=flare, window=(on, off), reach=1.0, fade=1.6, sparks=0, color=VCORE))
    return out


UNIT = dict(
    slug=SLUG,
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/tripod_annihilator_idle.png',
    describe='a towering three-legged alien war walker on very long slender legs, with a layered silver armoured head, purple trim, glowing violet crystals and two forward-pointing heat-lance cannons on arms',
    paint_style='polished silver-white armour plates with violet-purple trim bands, dark gunmetal joints and struts, glowing violet diamond crystals and cannon coils.',
    build=build,
    materials=MATS,
    limb_bones=('thigh', 'shin', 'toe', 'arm', 'gun', 'barrel'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=VIOLET, trails=fx_trails()),
)
run(UNIT, __file__)
