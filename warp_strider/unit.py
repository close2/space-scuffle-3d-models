"""Phase Tripod (warp_strider, Cosmic Enclave). Run: ../kit/unit.sh warp_strider stills clip=Walk clip=Attack

A three-legged walker: one leg on the centre line at the back, two in front at +-60 degrees. A pelvis block carries
a ribbed waist and an egg-shaped plated hull with shoulder domes, swept fins and two particle guns."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

SILVER = L(0.88, 0.89, 0.93); SILVER_L = L(0.98, 0.98, 1.0); SILVER_D = L(0.62, 0.65, 0.73)
PURPLE = L(0.56, 0.34, 0.76); PURPLE_D = L(0.36, 0.22, 0.52); PURPLE_L = L(0.70, 0.50, 0.88)
GUNM = L(0.33, 0.34, 0.39); DARK = L(0.14, 0.14, 0.17)
VIOLET = L(0.60, 0.26, 0.93); VCORE = L(0.86, 0.68, 1.0)
HULL, JOINT, GLOW, CORE = range(4)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.1),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25)]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone, th=0.03, frame=PURPLE, R=0.45):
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

def plate(lo_c=SILVER_D, band=(-0.34, -0.10), ends=0.06):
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

# ------------------------------------------------------------------ hull
HR, HF = V((-0.64, 0, 2.06)), V((0.74, 0, 1.86))
AX = (HF - HR).normalized()
DORS = V((-AX.z, 0, AX.x))
EGG = [(0, (0.20, 0.20)), (0.22, (0.43, 0.42)), (0.5, (0.50, 0.50)), (0.8, (0.42, 0.41)), (1, (0.21, 0.22))]
EXP = 2.3

def hp(t):
    return HR.lerp(HF, t)

def hull_pt(t, deg, scale=1.0):
    """Point and outward normal on the hull shell at path fraction t, `deg` degrees from the left side toward the top."""
    def pt(t, deg):
        a, bb = keyed(EGG, t) * scale
        c, s = cos(radians(deg)), sin(radians(deg))
        return hp(t) + Y * copysign(abs(c) ** (2 / EXP), c) * a + DORS * copysign(abs(s) ** (2 / EXP), s) * bb
    n = (pt(t + 0.02, deg) - pt(t - 0.02, deg)).cross(pt(t, deg - 3) - pt(t, deg + 3)).normalized()
    return pt(t, deg), n

def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.0), (0, 0, 1.3), 'root')
    bone('hull', (0, 0, 1.5), (0.4, 0, 1.5), 'pelvis')
    bone('crest', (-0.40, 0, 2.42), (-0.80, 0, 2.62), 'hull')
    # pelvis: a boxy block with a collar, three hip sockets are added by the legs
    b.tube([(0, 0, 0.84), (0, 0, 0.90), (0, 0, 1.08), (0, 0, 1.16)], [(0.20, 0.20), (0.30, 0.30), (0.32, 0.32), (0.22, 0.22)],
           'pelvis', lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.8, t)), PURPLE, ss(0.78, 0.9, t) * ss(1.0, 0.94, t)),
           up=X, e=3.2, n=24, capk=0.25)
    b.blob((0, 0, 0.82), (0, 0, 0.07), 0.16, 0.16, 'pelvis', GUNM, up=X, mat=JOINT)
    gem(b, (0.325, 0, 1.0), X, Z, 0.07, 0.07, 'pelvis', R=0.3)
    # waist: dark bellows
    b.tube([(0, 0, 1.12), (0.01, 0, 1.3), (0.03, 0, 1.52)], [0.17, 0.155, 0.19], 'pelvis',
           lambda t, th, co: mix(DARK, GUNM, sin(t * pi * 5) ** 2), up=X, k=31, n=18, mat=JOINT,
           mod=lambda t, th: 1 + 0.14 * sin(t * pi * 5) ** 2)
    b.tube([(0.03, 0, 1.47), (0.03, 0, 1.56)], [(0.27, 0.25), (0.31, 0.28)], 'hull', mix(SILVER_D, GUNM, 0.3), up=X, e=2.6, n=20, capk=0.2)
    # inner body under the shell
    ts = [0.06 + 0.88 * i / 11 for i in range(12)]
    b.tube([hp(t) - DORS * 0.03 for t in ts], [keyed(EGG, t) * 0.88 for t in ts], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.45), SILVER_D, ss(-0.6, -1.0, sin(th))), up=DORS, e=EXP, n=24)
    # three overlapping shell plates: rear, centre (largest, on top), visor
    for t0, t1, sc, cut in ((0.0, 0.36, 1.0, -0.30), (0.27, 0.72, 1.075, -0.38), (0.66, 1.0, 1.0, -0.24)):
        ts = [t0 + (t1 - t0) * i / 11 for i in range(12)]
        rad = [keyed(EGG, t) * sc * (1 + 0.025 * sin(pi * i / 11)) for i, t in enumerate(ts)]
        b.tube([hp(t) for t in ts], rad, 'hull', plate(band=(cut, cut + 0.11), ends=0.07 if sc > 1 else 0.0), up=DORS, e=EXP, n=32,
               capk=0.55, mod=lambda t, th, cut=cut: 1.0 if sin(th) > cut else 0.9)
    # panel ridge along the spine of the centre plate and the big crystal on it
    p, n = hull_pt(0.5, 90, 1.10)
    gem(b, p, n, AX, 0.25, 0.17, 'hull', th=0.04)
    for s in (1, -1):
        b.side = s
        for t, deg, ln, wd in ((0.52, 36, 0.13, 0.075), (0.36, 50, 0.07, 0.04), (0.17, 55, 0.10, 0.06), (0.84, 50, 0.08, 0.05)):
            p, n = hull_pt(t, deg, 1.10 if 0.27 < t < 0.72 else 1.025)
            gem(b, p, n, AX, ln, wd, 'hull')
        # fangs under the visor
        b.tube([HF + V((-0.02, 0.15, -0.14)), HF + V((0.04, 0.16, -0.30)), HF + V((0.03, 0.13, -0.47))],
               [(0.07, 0.04), (0.055, 0.03), (0.008, 0.008)], 'hull', lambda t, th, co: mix(PURPLE, PURPLE_D, t), up=X, k=9, n=8, capk=1.5)
    b.side = 1
    # the eye: a large crystal on the nose in a purple visor frame
    b.blob(HF + AX * 0.08 - DORS * 0.06, DORS * 0.20, 0.17, 0.10, 'hull', rim(PURPLE, PURPLE_D, 0.4), up=AX, e=2.6, n=16)
    gem(b, HF + AX * 0.175 - DORS * 0.06, AX, DORS, 0.15, 0.10, 'hull', th=0.045, frame=PURPLE_L)
    # rear crest: a raised plate sweeping up and back
    cd = (V(BONES['crest'][1]) - V(BONES['crest'][0])).normalized()
    cn = V((-cd.z, 0, cd.x))
    c0 = V(BONES['crest'][0])
    b.tube([c0 - cd * 0.34 - cn * 0.07, c0 - cn * 0.01, c0 + cd * 0.26, c0 + cd * 0.44], [(0.24, 0.04), (0.38, 0.05), (0.33, 0.045), (0.12, 0.03)], 'crest',
           lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.0, -0.6, sin(th))), PURPLE, ss(0.72, 0.9, abs(cos(th)))),
           up=cn, k=13, n=20, e=2.8, bend=-0.3, capk=1.0)
    gem(b, c0 + cd * 0.12 + cn * 0.05, cn, cd, 0.11, 0.07, 'crest')

def build_shoulder(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, fin, arm, gun, bar = ('shoulder' + sfx, 'fin' + sfx, 'arm' + sfx, 'gun' + sfx, 'barrel' + sfx)
    SC = V((0.02, 0.86, 2.04))
    bone(sh, (0.0, 0.52, 1.97), (0.0, 0.90, 2.02), 'hull', s)
    bone(fin, (-0.26, 0.94, 2.12), (-0.66, 1.08, 2.46), sh, s)
    bone(arm, (-0.02, 0.84, 1.86), (0.0, 0.82, 1.60), sh, s)
    bone(gun, GUNC, GUNC + X * 0.5, arm, s)
    bone(bar, GUNC + X * 0.1, GUNC + X * 0.6, gun, s)
    # mark for the game: where the bolt leaves (the open muzzle between the rails) and its direction
    bone('fx_muzzle' + sfx, MUZZLE, MUZZLE + X * 0.1, bar, s)
    # pauldron: a dome, nose down like the hull, with a trim band above its lower edge
    ax = V((0.985, 0, -0.17))
    k = 16
    b.tube([SC - ax * 0.40 * cos(pi * (i + 0.5) / k) for i in range(k)],
           [(0.31 * sin(pi * (i + 0.5) / k) ** 0.8, 0.29 * sin(pi * (i + 0.5) / k) ** 0.8) for i in range(k)], sh,
           plate(band=(-0.10, 0.10), ends=0.0), up=V((0.17, 0, 0.985)), e=2.5, n=32, capk=0.35,
           mod=lambda t, th: 1.0 if sin(th) > -0.10 else 0.5)
    b.blob(SC - Z * 0.02, ax * 0.30, 0.24, 0.10, sh, mix(GUNM, DARK, 0.3), up=Z, e=2.4, n=16, k=8, mat=JOINT)
    up = V((0.17, 0.25, 0.95))
    gem(b, SC + V((0.06, 0.07, 0.275)), up, ax, 0.17, 0.11, sh, th=0.035)
    gem(b, SC + V((0.27, 0.13, 0.15)), V((0.5, 0.4, 0.75)), ax, 0.07, 0.045, sh)
    gem(b, SC + V((0.02, 0.27, 0.13)), V((0, 1, 0.45)), ax, 0.09, 0.055, sh)
    # strut to the hull
    b.tube([(0.0, 0.42, 1.95), (0.0, 0.72, 1.98)], [0.11, 0.12], sh, GUNM, up=Z, n=10, mat=JOINT)
    # fin: a blade swept up and back from behind the dome
    f0, f1 = V(BONES[fin][0]), V(BONES[fin][1])
    f0.y *= s; f1.y *= s
    fd = (f1 - f0).normalized()
    fn = V((0.25, 1, -0.15)).normalized()
    b.tube([f0 - fd * 0.22, f0, f0.lerp(f1, 0.5), f1], [(0.10, 0.03), (0.15, 0.035), (0.10, 0.025), (0.012, 0.01)], fin,
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.8, t)), PURPLE, max(ss(0.28, 0.1, t), ss(0.8, 0.97, abs(cos(th))) * 0.8)),
           up=fn, k=13, n=12, e=2.2, capk=2.0)
    # arm: shoulder hinge, strut, elbow hinge on top of the gun
    a0, a1 = V((-0.02, 0.84, 1.86)), V((0.0, 0.82, 1.66))
    joint(b, a0, Y, 0.085, 0.10, arm)
    b.tube([a0, a1], [(0.07, 0.055), (0.06, 0.05)], arm, GUNM, up=X, e=4, n=10, mat=JOINT)
    joint(b, a1, Y, 0.075, 0.12, gun)
    build_gun(b, gun, bar)

GUNC = V((0.0, 0.82, 1.50))
MUZZLE = GUNC + X * 1.02

def build_gun(b, gun, bar):
    g = GUNC
    # receiver: boxy housing with a crystal on the outer face and a purple band
    b.tube([g + X * -0.34, g + X * -0.30, g + X * 0.16, g + X * 0.20], [(0.09, 0.11), (0.115, 0.14), (0.115, 0.14), (0.09, 0.11)], gun,
           lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.3, -0.7, sin(th))), PURPLE, ss(0.80, 0.86, t) * ss(0.97, 0.92, t)),
           e=5, n=20, capk=0.2)
    b.tube([g + X * -0.42, g + X * -0.33], [(0.05, 0.06), (0.08, 0.10)], gun, GUNM, e=4, n=12, mat=JOINT)
    gem(b, g + V((-0.07, 0.118, 0.0)), Y, X, 0.10, 0.065, gun, R=None)
    gem(b, g + V((-0.07, 0.0, 0.142)), Z, X, 0.08, 0.045, gun, R=None)
    # barrel group (recoils): two rails around a glowing coil, open glowing muzzle
    for dz, h in ((0.078, 0.036), (-0.078, 0.036)):
        b.tube([g + V((0.14, 0, dz)), g + V((0.92, 0, dz)), g + V((1.0, 0, dz * 0.92))], [(0.085, h), (0.075, h), (0.06, h * 0.8)], bar,
               lambda t, th, co, dz=dz: mix(mix(SILVER, SILVER_D, ss(0.4, -0.6, sin(th) * (1 if dz > 0 else -1))), PURPLE,
                                            ss(0.93, 0.97, t) * 0.8), e=5, n=14, capk=0.2)
    b.tube([g + X * 0.18, g + X * 0.90], [0.048, 0.044], bar, GUNM, n=10, mat=JOINT)
    b.tube([g + X * 0.26, g + X * 0.80], [(0.07, 0.036), (0.066, 0.034)], bar, VIOLET, k=41, n=12, mat=GLOW,
           mod=lambda t, th: 0.72 + 0.32 * (sin(t * pi * 7) ** 2 > 0.35))
    for x in (0.22, 0.84):
        b.tube([g + X * (x - 0.03), g + X * (x + 0.03)], [(0.088, 0.05), (0.088, 0.05)], bar, SILVER_D, e=4, n=12, capk=0.2)
    b.blob(g + X * 0.955, X * 0.06, 0.05, 0.036, bar, VCORE, mat=CORE, n=10, k=6)
    # sight block on top
    b.tube([g + V((0.70, 0, 0.125)), g + V((0.86, 0, 0.12))], [(0.03, 0.022), (0.03, 0.016)], bar, SILVER_D, e=4, n=8, capk=0.3)

# ------------------------------------------------------------------ legs
L1, L2 = 0.56, 0.84
HIP_R, HIP_Z, ANK_R, ANK_Z = 0.30, 1.0, 1.15, 0.22
LEGDEF = (('.B', pi, 1, 0.0), ('.L', radians(60), 1, 1 / 3), ('.R', radians(60), -1, 2 / 3))   # suffix, angle, side, phase

def build_leg(b, sfx, ang, s):
    b.side = s
    u, tn = V((cos(ang), sin(ang), 0)), V((-sin(ang), cos(ang), 0))

    def P(r, z, l=0.0):
        return u * r + Z * z + tn * l
    H, A = P(HIP_R, HIP_Z), P(ANK_R, ANK_Z)
    K, _ = ik2(H, A, L1, L2, Z)
    T = A + u * 0.05 - Z * 0.215
    th_, sh_, to_ = 'thigh' + sfx, 'shin' + sfx, 'toe' + sfx
    bone(th_, H, K, 'pelvis', s); bone(sh_, K, A, th_, s); bone(to_, A, T, sh_, s)
    # hip socket on the pelvis and the thigh: two struts with a hinge between them
    b.tube([P(0.16, HIP_Z), P(HIP_R - 0.02, HIP_Z)], [(0.13, 0.11), (0.11, 0.10)], 'pelvis', SILVER_D, up=Z, e=3, n=12, capk=0.2)
    joint(b, H, tn, 0.095, 0.11, th_)
    M = H.lerp(K, 0.5) - Z * 0.20
    b.tube([H, M], [(0.085, 0.07), (0.075, 0.065)], th_, mix(GUNM, SILVER_D, 0.25), up=tn, e=4, n=10, mat=JOINT)
    b.tube([H.lerp(M, 0.25), H.lerp(M, 0.8)], [(0.10, 0.05), (0.09, 0.05)], th_, SILVER_D, up=Z, e=4, n=10, capk=0.4)
    joint(b, M, tn, 0.075, 0.085, th_)
    b.tube([M, K], [(0.075, 0.065), (0.08, 0.07)], th_, mix(GUNM, SILVER_D, 0.25), up=tn, e=4, n=10, mat=JOINT)
    joint(b, K, tn, 0.09, 0.10, sh_)
    # shin: a broad curved blade standing outside the knee, pointed at the top, with a crystal on its outer face
    path = [P(0.99, 1.33), P(1.07, 1.06), P(1.16, 0.66), P(ANK_R + 0.02, ANK_Z + 0.03)]
    rad = [(0.045, 0.03), (0.185, 0.065), (0.15, 0.075), (0.08, 0.06)]
    b.tube([K, P(1.05, 1.0)], [(0.07, 0.06), (0.09, 0.06)], sh_, GUNM, up=tn, e=3, n=10, mat=JOINT)

    def scol(t, th, co):
        c = mix(SILVER, SILVER_L, ss(0.3, 1.0, sin(th)) * 0.7)
        c = mix(c, PURPLE, max(ss(0.70, 0.90, abs(cos(th))), ss(0.80, 0.86, t)))
        c = mix(c, PURPLE_D, ss(0.93, 1.0, t))
        return mix(c, mix(SILVER_D, GUNM, 0.5), ss(-0.25, -0.7, sin(th)))
    b.tube(path, rad, sh_, scol, up=u, k=21, n=20, e=2.5, bend=-0.22, capk=2.2)
    fine = cr(path, 101)
    gc = fine[36]
    gd = (fine[46] - fine[26]).normalized()
    gn = V((gd.dot(Z) * -1 * u.x, gd.dot(Z) * -1 * u.y, gd.dot(u))).normalized()
    gem(b, gc + gn * 0.082, gn, gd, 0.20, 0.105, sh_, th=0.03)
    gem(b, fine[72] + gn * 0.078, gn, gd, 0.06, 0.035, sh_, th=0.02)
    # ankle rivets and the claw
    joint(b, A, tn, 0.062, 0.085, sh_)
    b.tube([A + Z * 0.04, A.lerp(T, 0.5) + u * 0.015, T], [(0.085, 0.07), (0.07, 0.06), (0.012, 0.012)], to_,
           lambda t, th, co: mix(mix(PURPLE, PURPLE_L, ss(0.2, 1.0, sin(th)) * 0.5), PURPLE_D, ss(0.5, 1.0, t)),
           up=u, k=9, n=12, e=2.4, capk=1.2)


def build(b):
    build_hull(b)
    for s in (1, -1):
        build_shoulder(b, s)
    for sfx, ang, s, _ in LEGDEF:
        build_leg(b, sfx, ang, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY, LIFT = 0.34, 0.72, 0.24

def legs():
    return [dict(bones=('thigh' + sfx, 'shin' + sfx, 'toe' + sfx), pole=(0, 0, 1), ph=ph, lift=LIFT,
                 s=(0 if sfx == '.B' else s), droop=10, dir=V((cos(ang), sin(ang) * s, 0)))
            for sfx, ang, s, ph in LEGDEF]

def walk(f):
    """One leg at a time, rear, left, right. The pelvis leans away from the leg in the air and dips as it lands;
    the hull lags behind the pelvis and the guns, fins and crest bob after it."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    lean = V((0, 0, 0))
    for sfx, ang, s, ph in LEGDEF:
        p = (phi + ph) % 1.0
        sw = sin(pi * (p - DUTY) / (1 - DUTY)) if p > DUTY else 0.0
        lean -= V((cos(ang), sin(ang) * s, 0)) * sw
    bob = 0.022 * cos(3 * w + 0.9)
    fk = {
        'pelvis': (Rx(radians(2.2) * lean.y) @ Ry(radians(-2.0) * lean.x), (0.035 * lean.x, 0.045 * lean.y, bob - 0.01)),
        'hull': (Rz(radians(2.0) * sin(w - 0.5)) @ Rx(radians(-1.4) * lean.y) @ Ry(radians(1.6) * sin(3 * w - 0.3)),
                 (0, 0, 0.012 * cos(3 * w - 0.2))),
        'crest': (Ry(radians(2.5) * sin(3 * w - 1.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 2.1
        fk['shoulder' + sfx] = (Rx(s * radians(1.5) * sin(3 * w - 1.0 + o)),)
        fk['fin' + sfx] = (Ry(radians(3.0) * sin(3 * w - 1.8 + o)) @ Rz(s * radians(2.0) * sin(3 * w - 2.2 + o)),)
        fk['arm' + sfx] = (Ry(radians(3.0) * sin(3 * w - 1.2 + o)),)
        fk['gun' + sfx] = (Ry(radians(-2.2) * sin(3 * w - 1.9 + o)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """A restless scout, from and to the rest pose: the pelvis dips twice and shifts over the three planted feet,
    the hull looks quickly to the left, holds, swings to the right, holds and comes back, with the guns following
    late and the crest and fins swaying after each turn. One small gesture: on the second look the hull cranes up
    and the fins prick (frames 24-38)."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(2 * w)
    look = lambda g: curve([(0, 0, 's'), (4, 0, 's'), (10, 1, 's'), (19, 1, 's'), (27, -1, 's'), (37, -1, 's'), (44, 0, 's'),
                            (IDLE_FRAMES, 0, 's')], g)
    lk, late = look(f), look(max(0.0, f - 2.5))
    crane = curve([(0, 0, 's'), (24, 0, 's'), (29, 1, 's'), (34, 1, 's'), (39, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(2.5) * lk) @ Ry(d(1.5) * osc(2 * w, 0.4)), (0.02 * osc(2 * w, 1.0), 0.05 * lk, -0.05 * br + 0.03 * crane)),
        'hull': (Rz(d(17) * lk) @ Rx(-d(3) * lk) @ Ry(d(2.5) * osc(2 * w, 0.6) - d(6) * crane), (0, 0, 0.02 * osc(2 * w, 0.9))),
        'crest': (Ry(d(5) * osc(2 * w, 1.6) - d(12) * crane),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 2.1
        fk['shoulder' + sfx] = (Rx(s * d(2.5) * osc(2 * w, 1.0 + o)),)
        fk['fin' + sfx] = (Ry(d(5 * osc(2 * w, 1.8 + o) - 14 * crane)) @ Rz(s * d(3 * osc(2 * w, 2.2 + o) + 9 * crane)),)
        fk['arm' + sfx] = (Rz(d(7) * (late - lk)) @ Ry(d(4) * osc(2 * w, 1.2 + o)),)
        fk['gun' + sfx] = (Ry(d(5) * osc(w, 0.9 + o) + d(5) * crane),)
        fk['barrel' + sfx] = (Ry(0.0),)
    return fk, planted, {}

FIRE = {'.L': 6.0, '.R': 10.0}   # pose frame at which each gun fires

def attack(f):
    """Particle Disruptor: brace and aim (0-5), the left gun fires at 6 and the right at 10, each with a hard barrel
    recoil that kicks the hull back and to the side, then settle into the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    kick = lambda lag: c([(5.5, 0, 's'), (7, 1, 'o'), (12, 0, 's')], lag)   # 0..1 after a shot
    kl, kr = kick(0), kick(4)
    brace = c([(5, 1, 's'), (12, 1, 's'), (18, 0.2, 's')])
    fk = {
        'pelvis': (Ry(d(2.5 * brace - 2.0 * (kl + kr))), (-0.03 * brace - 0.05 * (kl + kr), 0.02 * (kr - kl), -0.07 * brace)),
        'hull': (Rz(d(4.0 * (kl - kr))) @ Ry(d(4.0 * brace - 6.5 * (kl + kr))), (-0.06 * (kl + kr), 0, 0)),
        'crest': (Ry(d(-10 * brace + 9 * (kl + kr))),),
    }
    scales = {}
    for s, sfx, k in ((1, '.L', kl), (-1, '.R', kr)):
        fk['fin' + sfx] = (Ry(d(-9 * brace + 8 * k)) @ Rz(s * d(7 * brace)),)
        fk['shoulder' + sfx] = (Ry(d(-3.0 * k)),)
        fk['arm' + sfx] = (Ry(d(3 * brace - 6 * k)),)
        fk['gun' + sfx] = (Ry(d(-3.0 * brace - 2.0 * k)),)
        fk['barrel' + sfx] = (Ry(0.0), (-0.24 * k, 0, 0))
    return fk, planted, scales

def fx_trails():
    """Per gun: a starburst at the muzzle and a bolt that leaves forward with a fading trail (frames = pose + 1)."""
    out = []
    speed = 1.15
    for s, sfx in ((1, '.L'), (-1, '.R')):
        f0 = FIRE[sfx] + 1.0
        M = V((MUZZLE.x, MUZZLE.y * s, MUZZLE.z))

        def flash(f, M=M, f0=f0, R=0.5):
            a = 2 * pi * (f - f0) / 1.75 + 0.6
            return M, M + X * 0.6 * R + (Y * cos(a) + Z * sin(a)) * R

        def bolt(off, M=M, f0=f0):
            return lambda f: (M + X * (0.05 + speed * (f - f0)) + off, M + X * (0.05 + speed * (f - f0)))
        out.append(dict(seg=flash, window=(f0, f0 + 1.75), reach=1.0, fade=3.5, sparks=0.07, spark_size=1.3))
        out.append(dict(seg=lambda f, M=M, f0=f0: flash(f, M, f0 - 0.875, 0.3), window=(f0, f0 + 1.75), reach=1.0, fade=2.5,
                        sparks=0, color=VCORE))
        for i, off in enumerate((Z, -Z, Y, -Y)):
            out.append(dict(seg=bolt(off * 0.17), window=(f0, f0 + 4.5), reach=1.0, fade=1.7, sparks=0, color=VCORE))   # the bolt
            out.append(dict(seg=bolt(off * 0.085), window=(f0, f0 + 4.5), reach=1.0, fade=7.0, sparks=0.3 if i == 0 else 0))  # its trail
    return out

def _unkeyed_marks(bake):
    """The `fx_` bones are marks for the game (docs/media/effects-3d.md, 3.1) and carry no animation, but the kit
    keys every bone of the skeleton: their curves are removed from each clip after it is baked."""
    def wrapped(self, name, *args, **kw):
        bake(self, name, *args, **kw)
        for layer in bpy.data.actions[name].layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in [fc for fc in bag.fcurves if fc.data_path.startswith('pose.bones["fx_')]:
                        bag.fcurves.remove(fc)
    return wrapped

Rig.bake = _unkeyed_marks(Rig.bake)

UNIT = dict(
    slug='warp_strider',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/warp_strider_idle.png',
    describe='a three-legged alien scout-walker of polished silver armour with purple trim, glowing violet crystals and two side-mounted particle guns',
    paint_style='polished silver-white armour plates with violet-purple trim bands, dark gunmetal joints and struts, glowing violet diamond crystals and gun coils.',
    build=build,
    materials=MATS,
    limb_bones=('thigh', 'shin', 'toe', 'arm', 'gun', 'barrel'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=VIOLET, trails=fx_trails()),
)
# the muzzle fans and bolt ribbons stack more transparent layers than Cycles' default of 8 (they rendered black edge-on)
bpy.context.scene.cycles.transparent_max_bounces = 48
run(UNIT, __file__)
