"""Force-Matrix Grey / prism_weaver (Cosmic Enclave). Run: ../kit/unit.sh prism_weaver stills clip=Walk clip=Attack

The game's picture is not a grey alien but a hovering machine, and the picture wins: a polished silver sphere with
two big violet lens eyes inside a gyroscope of three hoops. All three hoops turn on one axle (the Y axis) that ends
in a hub with an emitter pod on each side, so the rest pose is mirror-symmetric for the paint views:
ring A (silver, level) carries the hubs and pods, ring B (silver, steep) and ring C (violet crystal) spin inside it."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import acos

SILVER = L(0.86, 0.87, 0.91); SILVER_L = L(0.98, 0.98, 1.0); SILVER_D = L(0.58, 0.61, 0.70)
PURPLE = L(0.56, 0.34, 0.76); PURPLE_D = L(0.36, 0.22, 0.52); PURPLE_L = L(0.70, 0.50, 0.88)
GUNM = L(0.33, 0.34, 0.39); DARK = L(0.13, 0.12, 0.17)
VIOLET = L(0.62, 0.27, 0.95); VCORE = L(0.87, 0.70, 1.0)
HULL, JOINT, GLOW, CORE, LENS, CRYSTAL = range(6)
MATS = [dict(name='Hull', rough=0.28, coat=0.5, metallic=0.25),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25),
        dict(name='Lens', rough=0.06, coat=1.0, emit=0.35),
        dict(name='Crystal', rough=0.12, coat=1.0, emit=0.55)]
X, Y = V((1, 0, 0)), V((0, 1, 0))

CZ = 1.62                      # hover height of the centre
C = V((0, 0, CZ))
RS = 0.70                      # sphere
RA, RB, RC = 1.22, 1.08, 0.94  # hoops
PITCH_C = radians(-24)        # the crystal hoop's front point sits this far above the horizon
EYE_AZ, EYE_EL, EYE_R = radians(37), radians(2), 0.33

def sph(az, el):
    """Unit vector at azimuth az (from +X toward +Y) and elevation el, both in degrees."""
    az, el = radians(az), radians(el)
    return V((cos(az) * cos(el), sin(az) * cos(el), sin(el)))

# ------------------------------------------------------------------ helpers
def gem(b, c, nrm, axis, ln, wd, bone, frame=PURPLE, R=None):
    """A faceted diamond crystal on a surface (curved with radius R, or flat): setting, glowing stone, bright core."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.3 * wd

    def pyr(k, top, color, mat):
        w = wd * k
        sag = 0.5 * w * w / R if R else 0.004
        m = c - nrm * sag
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, sag + top), tiny], bone, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
    if frame:
        pyr(1.4, h * 0.4, lambda t, th_, co: mix(frame, SILVER, ss(0.2, 0.9, abs(2 * t - 1))), HULL)
    pyr(1.0, h * 0.9, VIOLET, GLOW)
    pyr(0.5, h * 1.15, VCORE, CORE)

def hoop_frame(R, pitch):
    """Point, tangent and outward radial of a hoop. A number: the hoop holds the Y axis and its front point is
    pitched that far above the horizon (phi = 0 at the left hub, 90 degrees in front). None: the upright hoop in the
    XZ plane (phi = 0 on top, 90 degrees in front)."""
    A, U = (Z, X) if pitch is None else (Y, V((cos(pitch), 0, sin(pitch))))
    N = A.cross(U)

    def at(phi):
        r = A * cos(phi) + U * sin(phi)
        return C + r * R, -A * sin(phi) + U * cos(phi), r
    return at, N

def hoop(b, R, pitch, a, w, bone, color, e=6.0, n=16, mat=HULL, mod=None, k=96):
    """A closed band: a = radial half thickness, w = half width along the hoop's own axis. The seam is at a hub."""
    at, N = hoop_frame(R, pitch)
    b.tube([at(2 * pi * i / k)[0] for i in range(k + 1)], [(a, w)] * (k + 1), bone, color, n=n, up=N, e=e,
           caps=(False, False), mat=mat, mod=mod)

def band(t, th, co):
    """Silver band with a violet inlay along the middle of the outer and inner faces and darker edges."""
    c = mix(SILVER, SILVER_L, ss(0.2, 1.0, sin(th)) * 0.7)
    c = mix(c, SILVER_D, ss(0.0, -0.9, sin(th)) * 0.6)
    inlay = ss(0.34, 0.22, abs(sin(th)))
    return mix(c, mix(PURPLE, PURPLE_L, 0.3 if cos(th) > 0 else 0.0), inlay * 0.9)

def stud(b, R, pitch, phi, bone, a, w, size=1.0):
    """A bevelled silver block clasping a hoop, with a diamond crystal on its outer and inner face."""
    at, N = hoop_frame(R, pitch)
    p, tg, r = at(phi)
    Lh = 0.20 * size
    b.tube([p - tg * Lh, p - tg * Lh * 0.5, p + tg * Lh * 0.5, p + tg * Lh],
           [(a * 0.9, w * 0.5), (a * 1.7, w * 1.45), (a * 1.7, w * 1.45), (a * 0.9, w * 0.5)], bone,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0, 1, sin(th)) * 0.6), SILVER_D, ss(0.55, 1.0, abs(2 * t - 1)) * 0.7),
           up=N, e=4.0, n=12, capk=0.4)
    for sg in (1, -1):
        gem(b, p + r * sg * a * 1.72, r * sg, tg, Lh * 0.62, w * 1.05, bone, frame=PURPLE_D)

# ------------------------------------------------------------------ core
SEEDS = [sph(0, 50), sph(0, -50), sph(0, 90), sph(0, -90), sph(180, 35), sph(180, -35)]
for _s in (1, -1):
    SEEDS += [sph(_s * 37, 2), sph(_s * 98, 40), sph(_s * 98, -40), sph(_s * 142, 0)]
EYES = [sph(37, 2), sph(-37, 2)]

def seam(d):
    """0..1: how deep direction d lies in a panel seam of the sphere (Voronoi edges of SEEDS, a ring round each eye)."""
    ang = sorted(acos(max(-1.0, min(1.0, d.dot(s)))) for s in SEEDS)
    v = ss(0.10, 0.03, ang[1] - ang[0])
    for e in EYES:
        a = acos(max(-1.0, min(1.0, d.dot(e))))
        if a < 0.60:
            v = ss(0.05, 0.02, abs(a - 0.55))
    return v

def build_core(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    bone('core', C, C + Z * 0.3, 'body')

    def col(t, th, co):
        d = (co - C).normalized()
        c = mix(SILVER, SILVER_L, ss(0.1, 0.9, d.z) * 0.8)
        c = mix(c, SILVER_D, ss(0.1, -0.8, d.z) * 0.7)
        s = seam(d)
        return mix(mix(c, PURPLE, ss(0.0, 0.5, s)), PURPLE_D, ss(0.6, 1.0, s))
    K, Nn = 60, 88

    def groove(t, th):
        a = pi * (t * (K - 1) + 0.5) / K
        return 1 - 0.012 * seam(V((sin(a) * sin(th), sin(a) * cos(th), -cos(a))))
    b.tube([C - Z * RS * cos(pi * (i + 0.5) / K) for i in range(K)], [RS * sin(pi * (i + 0.5) / K) for i in range(K)],
           'core', col, up=X, n=Nn, capk=0.35, mod=groove)
    # crystals in the panels
    gem(b, C + sph(0, 46) * RS, sph(0, 46), Z, 0.15, 0.085, 'core', R=RS)
    gem(b, C + sph(0, -40) * RS, sph(0, -40), Y, 0.085, 0.045, 'core', R=RS)
    gem(b, C + sph(0, 90) * RS, Z, X, 0.12, 0.07, 'core', R=RS)
    gem(b, C + sph(180, 35) * RS, sph(180, 35), Z, 0.14, 0.08, 'core', R=RS)
    gem(b, C + sph(180, -35) * RS, sph(180, -35), Z, 0.10, 0.055, 'core', R=RS)
    for s in (1, -1):
        b.side = s
        gem(b, C + sph(96, 40) * RS, sph(96, 40), Z, 0.12, 0.065, 'core', R=RS)
        gem(b, C + sph(96, -40) * RS, sph(96, -40), Z, 0.09, 0.05, 'core', R=RS)
        gem(b, C + sph(142, 0) * RS, sph(142, 0), Z, 0.11, 0.06, 'core', R=RS)
        gem(b, C + sph(64, 30) * RS, sph(64, 30), sph(64, 30).cross(Y), 0.07, 0.035, 'core', R=RS)
        # rivets round the eye
        for k in range(8):
            a = 2 * pi * (k + 0.5) / 8
            d = EYES[0]
            u = d.cross(Z).normalized(); v = d.cross(u)
            q = (d * cos(0.66) + (u * cos(a) + v * sin(a)) * sin(0.66))
            b.blob(C + q * RS, q * 0.012, 0.022, 0.022, 'core', SILVER_D, n=8, k=4, mat=JOINT)
    b.side = 1

def build_eye(b, s):
    """A camera eye: bevelled silver housing, dark iris ring, and a glossy violet glass dome that stands proud of
    the housing so it reads from the side as well."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    d = EYES[0]
    u = d.cross(Z).normalized()
    up = u.cross(d)
    P = C + d * sqrt(RS * RS - EYE_R * EYE_R)      # centre of the circle where the housing meets the sphere
    eye, lens = 'eye' + sfx, 'lens' + sfx
    bone(eye, P - d * 0.1, P + d * 0.2, 'core', s)
    bone(lens, P + d * 0.08, P + d * 0.3, eye, s)
    b.tube([P - d * 0.10, P + d * 0.02, P + d * 0.085, P + d * 0.105], [EYE_R * 1.02, EYE_R, EYE_R * 0.93, EYE_R * 0.80], eye,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(-0.2, 1, sin(th)) * 0.8), PURPLE, ss(0.25, 0.1, t)),
           up=up, n=28, capk=0.02)
    # stepped iris rings
    b.tube([P + d * 0.09, P + d * 0.118], [EYE_R * 0.80, EYE_R * 0.74], lens,
           lambda t, th, co: mix(GUNM, DARK, 0.5 + 0.5 * sin(th * 6) ** 2), up=up, n=28, capk=0.02, mat=JOINT)
    b.tube([P + d * 0.10, P + d * 0.135], [EYE_R * 0.66, EYE_R * 0.62], lens, mix(PURPLE_D, DARK, 0.4), up=up, n=28, capk=0.02,
           mat=JOINT)
    # glass dome
    RL, HL, K = EYE_R * 0.60, 0.115, 9
    pts = [P + d * (0.125 + HL * sin(pi / 2 * i / K)) for i in range(K + 1)]
    rad = [RL * cos(pi / 2 * i / K) + 0.004 for i in range(K + 1)]

    def glass(t, th, co):
        r = (co - P - d * (co - P).dot(d)).length / RL
        c = mix(L(0.80, 0.55, 1.0), VIOLET, ss(0.15, 0.5, r))
        c = mix(c, L(0.30, 0.10, 0.55), ss(0.55, 1.0, r))
        return mix(c, L(0.10, 0.03, 0.22), ss(0.33, 0.27, r) * ss(0.13, 0.19, r))   # pupil ring
    b.tube(pts, rad, lens, glass, up=up, n=28, capk=0.3, mat=LENS)
    b.blob(P + d * (0.125 + HL), d * 0.012, RL * 0.14, RL * 0.14, lens, VCORE, up=up, n=10, k=5, mat=CORE)

# ------------------------------------------------------------------ rings and pods
STUDS = [radians(a) for a in (38, 90, 142, 218, 270, 322)]

def build_rings(b):
    b.side = 1
    for n_ in ('ringA', 'ringB', 'ringC'):
        bone(n_, C, C + Z * 0.3, 'body')
    hoop(b, RA, 0.0, 0.04, 0.095, 'ringA', band)
    for phi in STUDS:
        stud(b, RA, 0.0, phi, 'ringA', 0.04, 0.095)
    hoop(b, RB, None, 0.038, 0.09, 'ringB', band)
    for k in range(6):
        stud(b, RB, None, radians(60 * k), 'ringB', 0.038, 0.09, 1.25 if k in (0, 3) else 1.0)
    # the crystal hoop: a diamond section cut into facets
    nf = 28
    hoop(b, RC, PITCH_C, 0.03, 0.085, 'ringC',
         lambda t, th, co: mix(mix(VIOLET, PURPLE_L, 0.35 + 0.35 * sin(t * pi * nf) ** 2), VCORE, ss(0.75, 1.0, abs(sin(th))) * 0.7),
         e=1.25, n=12, mat=CRYSTAL, mod=lambda t, th: 1 + 0.05 * abs(sin(t * pi * nf)), k=168)

PS = 1.3                  # pod scale
POD_Z = 0.60 * PS         # the emitter tip lies this far below the hub centre in the rest pose

def build_pod(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    H = V((0, RA, CZ))
    x, y, z = X * PS, Y * PS, Z * PS
    r = lambda a, c=None: (a * PS, (a if c is None else c) * PS)
    pod = 'pod' + sfx
    bone(pod, H, H - Z * 0.3, 'ringA', s)
    # the crystal hoop's pivot collar
    b.tube([(0, RC - 0.075, CZ), (0, RC + 0.06, CZ)], [0.062, 0.062], 'ringC', mix(PURPLE_D, GUNM, 0.4), n=12, up=Z, e=3, capk=0.2)
    # hub: a drum on the level hoop with a glowing boss outside
    b.tube([H - y * 0.04, H - y * 0.025, H + y * 0.09, H + y * 0.115], [r(0.14), r(0.175), r(0.175), r(0.14)], pod,
           lambda t, th, co: mix(SILVER, SILVER_D, 0.25 + 0.45 * ss(0.3, -0.6, sin(th))), n=20, up=Z, capk=0.05)
    b.tube([H + y * 0.11, H + y * 0.135], [r(0.115), r(0.105)], pod, mix(PURPLE_D, DARK, 0.3), n=20, up=Z, capk=0.05, mat=JOINT)
    b.blob(H + y * 0.135, y * 0.03, 0.075 * PS, 0.075 * PS, pod, VIOLET, up=Z, n=14, k=6, mat=GLOW)
    b.blob(H + y * 0.158, y * 0.012, 0.03 * PS, 0.03 * PS, pod, VCORE, up=Z, n=8, k=4, mat=CORE)
    # housing: a shield-shaped block hanging from the hub
    Q = H + y * 0.015

    def shell(t, th, co):
        c = mix(SILVER, SILVER_L, ss(0.2, 1, sin(th)) * 0.6)
        c = mix(c, SILVER_D, ss(0.6, 1.0, abs(cos(th))) * 0.6)
        return mix(c, PURPLE, ss(0.90, 0.96, t))
    b.tube([Q - z * 0.10, Q - z * 0.20, Q - z * 0.33, Q - z * 0.40], [r(0.12, 0.10), r(0.155, 0.125), r(0.145, 0.125), r(0.10, 0.09)],
           pod, shell, up=Y, e=5.0, n=16, capk=0.15)
    b.tube([Q - z * 0.16 + y * 0.12, Q - z * 0.34 + y * 0.12], [r(0.07, 0.02), r(0.05, 0.02)], pod, PURPLE_D, up=Y, e=4, n=10, capk=0.3)
    gem(b, Q - z * 0.25 + y * 0.14, Y, Z, 0.075 * PS, 0.04 * PS, pod, frame=None)
    # emitter: a glowing core between two prongs
    b.tube([Q - z * 0.38, Q - z * 0.50], [r(0.035, 0.05), r(0.022, 0.03)], pod, VIOLET, up=Y, n=10, mat=GLOW, capk=0.8)
    for sg, nm in ((1, 'claw1'), (-1, 'claw2')):
        cl = nm + sfx
        B0 = Q - z * 0.37 + x * sg * 0.085
        bone(cl, B0, B0 - z * 0.23, pod, s)
        b.tube([B0 + z * 0.02, B0 - z * 0.07, B0 - z * 0.19, B0 - z * 0.23],
               [r(0.05, 0.085), r(0.052, 0.09), r(0.045, 0.08), r(0.025, 0.05)], cl,
               lambda t, th, co: mix(mix(SILVER, SILVER_D, 0.2 + 0.5 * t), PURPLE_D, ss(0.80, 0.9, t)), up=Y, e=5.0, n=12, capk=0.2)
        # glowing slot on the outer and inner face
        for sy in (1, -1):
            b.tube([B0 - z * 0.04 + y * sy * 0.088, B0 - z * 0.16 + y * sy * 0.08], [r(0.018, 0.008), r(0.014, 0.008)], cl, VIOLET,
                   up=Y, e=4, n=8, mat=GLOW, capk=0.3)

def build(b):
    build_core(b)
    build_rings(b)
    for s in (1, -1):
        build_eye(b, s)
        build_pod(b, s)

# ------------------------------------------------------------------ clips
SLUG = 'prism_weaver'
NFRAMES, ATTACK_FRAMES = 48, 24
F_ON, F_OFF = 9, 17            # the beam is on between these pose frames (a third of a second)
TARGET = V((6.0, 0, 1.15))     # where both beams meet
MUZ = V((0, RA + 0.015 * PS, CZ - POD_Z))

def eye_axis(s):
    d = EYES[0]
    return V((d.x, d.y * s, d.z))

def walk(f):
    """Forward hover glide: the whole machine leans into the motion and bobs slowly, the level hoop tilts and lags,
    the pods trail behind, the upright hoop turns about the vertical and the crystal hoop about the axle."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    d = radians
    fk = {
        'body': (Ry(d(7 + 1.5 * sin(w + 0.6))) @ Rx(d(2.0 * sin(w))), (0, 0.03 * sin(w), 0.06 * sin(2 * w))),
        'core': (Ry(d(-4 + 2.0 * sin(2 * w - 0.9))) @ Rz(d(4 * sin(w + 0.4))),),
        'ringA': (Ry(d(5 + 3.5 * sin(2 * w - 1.2))) @ Rx(d(4 * sin(w - 0.9))),),
        'ringB': (Rz(w),),
        'ringC': (Ry(-w),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pod' + sfx] = (Ry(d(16 + 7 * sin(2 * w - 2.0 + 0.5 * s))),)
        fk['claw1' + sfx] = (Ry(d(-4 - 4 * sin(2 * w - 2.6))),)
        fk['claw2' + sfx] = (Ry(d(4 + 6 * sin(2 * w - 2.9))),)
        fk['lens' + sfx] = (Matrix.Identity(4), eye_axis(s) * 0.012 * sin(2 * w + 1.0))
    return fk, planted, {}

def attack(f):
    """Disruption Beam: the machine rears back while both pods swing up to point forward and open (0-8), the
    hoops whirl one full turn, the beams fire (9-17) with a recoil, then everything settles into the rest pose."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    spin = curve([(0, 0, 's'), (3, 0.03, 's'), (20, 0.97, 's'), (ATTACK_FRAMES, 1, 's')], f) * 2 * pi
    fk = {
        'body': (Ry(d(c([(6, -8, 's'), (9, 3, 'i'), (17, 2, 's')]))),
                 (c([(6, -0.05, 's'), (10, -0.16, 'o'), (17, -0.12, 's')]), 0, c([(6, 0.10, 's'), (10, 0.02, 'i'), (17, 0.03, 's')]))),
        'core': (Ry(d(c([(6, 6, 's'), (10, -3, 'i'), (17, -2, 's')]))),),
        'ringA': (Ry(d(c([(5, -10, 's'), (10, 4, 'i'), (13, -2, 's'), (17, 0, 's')]))),),
        'ringB': (Rz(spin),),
        'ringC': (Ry(-spin),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pod' + sfx] = (Ry(d(c([(3, 12, 's'), (8, -92, 'i'), (10, -84, 'o'), (17, -86, 's')]))),)
        op = c([(5, 0, 's'), (8.5, 24, 'o'), (17, 20, 's'), (20, -3, 's')])
        fk['claw1' + sfx] = (Ry(d(-op)),)
        fk['claw2' + sfx] = (Ry(d(op)),)
        fk['eye' + sfx] = (Matrix.Identity(4), eye_axis(s) * c([(7, 0.03, 's'), (9, -0.015, 'i'), (17, 0, 's')]))
        fk['lens' + sfx] = (Matrix.Identity(4), eye_axis(s) * c([(7, 0.03, 's'), (17, 0.02, 's')]))
    return fk, planted, {}

def muzzle(s):
    """World position of a pod's emitter tip in the pose of the current scene frame."""
    arm = bpy.data.objects[SLUG + 'Rig']
    pb = arm.pose.bones['pod' + ('.L' if s > 0 else '.R')]
    return arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ V((MUZ.x, MUZ.y * s, MUZ.z))

def fx_trails():
    """Per pod: a glow that builds between the prongs, then a continuous beam to the point where both meet (two
    twisting sheaths and a pale core, each a ribbon wound round the beam's axis), with sparks drifting off the
    emitter end. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1
    for s in (1, -1):
        def frame(s=s):
            m = muzzle(s)
            ax = (TARGET - m).normalized()
            p = ax.cross(Z).normalized()
            return m, ax, p, ax.cross(p)

        def flash(f, s=s, R=0.34, ph=0.0):
            m, ax, p, q = frame(s)
            a = 2 * pi * f / 1.5 + ph
            grow = min(1.0, max(0.12, (f - 4) / (on - 4)))
            return m, m + ax * 0.2 * R + (p * cos(a) + q * sin(a)) * R * grow
        out.append(dict(seg=flash, window=(5, off + 2.0), reach=1.0, fade=2.5, sparks=0.10, spark_size=1.2))
        out.append(dict(seg=lambda f, fl=flash: fl(f, R=0.17, ph=1.3), window=(5, off + 2.0), reach=1.0, fade=2.0, sparks=0, color=VCORE))

        def helix(R, turns, ph, flip, s=s):
            def seg(f):
                m, ax, p, q = frame(s)
                a = 2 * pi * f * turns + ph
                o = (p * cos(a) + q * sin(a)) * R
                return (TARGET + o * 0.6, m + ax * 0.05 + o) if flip else (m + ax * 0.05 + o, TARGET + o * 0.6)
            return seg
        # few ribbons, half a turn per frame: more layers than Cycles' transparent bounces would render black
        out.append(dict(seg=helix(0.14, 0.5, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0.06, spark_size=1.3))
        out.append(dict(seg=helix(0.14, 0.5, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        for ph in (0.0, pi):
            out.append(dict(seg=helix(0.065, 0.5, ph + 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))
    # where the beams meet: a spinning flare
    def flare(f):
        a = 2 * pi * f / 1.25
        return TARGET, TARGET + V((0.05, cos(a) * 0.34, sin(a) * 0.34))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.0, sparks=0.08, spark_size=1.5))
    return out

def violet_bloom(path):
    """The kit's bloom, limited to violet pixels (blue and red both above green): the stock one also blooms the
    sun's highlights on the polished silver."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 1:2] * 1.22) & (a[:, :, 0:1] > a[:, :, 1:2] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

# ------------------------------------------------------------------ Idle
IDLE_FRAMES, CAST_FRAMES = 48, 30

def idle(f):
    """Hover loop from and to the rest pose: the machine bobs and rocks, the sphere looks left and right, the
    upright hoop and the crystal hoop each make one slow full turn, the level hoop wobbles and the pods swing
    under it; once per loop the prongs of both pods open and snap shut."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    snap = curve([(0, 0, 's'), (28, 0, 's'), (33, 1, 'o'), (37, 1, 's'), (40, 0, 'i'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'body': (Ry(d(3.0) * osc(w, 0.9)) @ Rx(d(4.0) * sin(w)), (0, 0, 0.09 * sin(w))),
        'core': (Rz(d(16) * sin(w)) @ Ry(d(4.0) * osc(2 * w, 0.6)),),
        'ringA': (Rx(d(7) * osc(w, 1.2)) @ Ry(d(6) * osc(2 * w, 0.8)),),
        'ringB': (Rz(w),),
        'ringC': (Ry(-w),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['pod' + sfx] = (Ry(d(12) * osc(w, 1.9 + 0.5 * s)) @ Rx(s * d(6) * (0.5 - 0.5 * cos(w))),)
        fk['claw1' + sfx] = (Ry(-d(20) * snap),)
        fk['claw2' + sfx] = (Ry(d(20) * snap),)
        fk['eye' + sfx] = (Matrix.Identity(4), (0, 0, 0))
        fk['lens' + sfx] = (Matrix.Identity(4), eye_axis(s) * 0.02 * (0.5 - 0.5 * cos(2 * w)))
    return fk, planted, {}

# ------------------------------------------------------------------ Cast: Guardian Shield
SH_ON, SH_FULL, SH_OFF = 9.0, 15.0, 22.0     # pose frames: the bubble appears, is full size, starts to fade
SH_R = 1.75                                  # its radius

def cast(f):
    """Guardian Shield: the machine dips while both pods are flung out sideways and open (0-8), then it rises as
    the level hoop whirls one full turn with the pods held out like a governor, throwing the bubble outward
    (from 9); the other hoops turn the other way, and everything settles into the rest pose at 30. The attack
    points the pods forward; this never does."""
    d = radians

    def c(keys):
        return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f)
    spin = curve([(0, 0, 's'), (5, 0.02, 's'), (9, 0.16, 'i'), (20, 0.90, 'o'), (CAST_FRAMES, 1, 's')], f) * 2 * pi
    fk = {
        'body': (Ry(d(c([(7, 5, 's'), (11, -4, 'i'), (20, -2, 's')]))),
                 (0, 0, c([(7, -0.16, 's'), (11, 0.20, 'i'), (20, 0.14, 's')]))),
        'core': (Ry(d(c([(7, -6, 's'), (11, 5, 'i'), (20, 2, 's')]))),),
        'ringA': (Rz(spin),),
        'ringB': (Rz(-spin),),
        'ringC': (Ry(spin),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        out = c([(3, -10, 's'), (8, 62, 'i'), (11, 84, 'o'), (20, 78, 's'), (25, -5, 's')])
        fk['pod' + sfx] = (Rx(s * d(out)),)
        op = c([(5, 0, 's'), (9, 26, 'o'), (20, 22, 's'), (24, -3, 's')])
        fk['claw1' + sfx] = (Ry(d(-op)),)
        fk['claw2' + sfx] = (Ry(d(op)),)
        fk['eye' + sfx] = (Matrix.Identity(4), eye_axis(s) * c([(7, -0.015, 's'), (10, 0.03, 'i'), (20, 0.02, 's')]))
        fk['lens' + sfx] = (Matrix.Identity(4), eye_axis(s) * c([(7, 0.0, 's'), (10, 0.03, 'i'), (20, 0.02, 's')]))
    return fk, planted, {}

# ------------------------------------------------------------------ effect objects of this unit's own
# The kit's effects are ribbons and sparks. An effect may carry `extra=fn`: fn(coll) adds objects of its own to the
# effect's collection (videos and strips only, never the .glb).
_build_fx = unitkit.build_fx

def _build_fx_extra(arm, spec):
    coll = _build_fx(arm, spec)
    if spec.get('extra'):
        hidden_, coll.hide_render = coll.hide_render, False
        spec['extra'](coll)
        coll.hide_render = hidden_
    return coll

unitkit.build_fx = _build_fx_extra

def _shade(name):
    """A new material with helpers: returns (node tree, new(type), link, math(op, a, b))."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree

    def math(op, a, b=0.0, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    return m, nt, nt.nodes.new, nt.links.new, math

def shield_bubble(coll):
    """The Guardian Shield: one smooth sphere round the machine in the unit's violet, clear in the middle (the
    machine stays visible) and denser toward its outline, with a faint shimmer running up it. It swells from the
    hoops to SH_R (pose frames SH_ON to SH_FULL), holds and fades out from SH_OFF. Scene frame = pose frame + 1."""
    me = bpy.data.meshes.new('FxBubble')
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=64, v_segments=32, radius=1.0); bm.to_mesh(me); bm.free()
    for poly in me.polygons:
        poly.use_smooth = True
    m, nt, new, link, math = _shade('FxBubble')
    lw = new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
    geo, oi, tc = new('ShaderNodeNewGeometry'), new('ShaderNodeObjectInfo'), new('ShaderNodeTexCoord')
    xyz = new('ShaderNodeSeparateXYZ'); link(tc.outputs['Object'], xyz.inputs[0])
    rim = math('POWER', lw.outputs[1], 2.2)                                   # 0 facing the viewer, 1 at the outline
    wave = math('POWER', math('ADD', 0.5, math('MULTIPLY', 0.5, math('SINE', math('ADD', math('MULTIPLY', xyz.outputs['Z'], 9.0), oi.outputs['Random'])))), 6.0)
    dens = math('ADD', math('ADD', BUBBLE_CLEAR, math('MULTIPLY', rim, BUBBLE_RIM)), math('MULTIPLY', wave, 0.05))
    alpha = math('MULTIPLY', math('MULTIPLY', dens, oi.outputs['Alpha']), math('SUBTRACT', 1.0, geo.outputs['Backfacing']), clamp=True)
    em = new('ShaderNodeEmission'); em.inputs['Color'].default_value = (*VIOLET, 1); em.inputs['Strength'].default_value = BUBBLE_GLOW
    tr, mx = new('ShaderNodeBsdfTransparent'), new('ShaderNodeMixShader')
    link(alpha, mx.inputs[0]); link(tr.outputs[0], mx.inputs[1]); link(em.outputs[0], mx.inputs[2])
    link(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
    me.materials.append(m)
    o = bpy.data.objects.new('FxBubble', me)
    o.visible_shadow = False
    o.location = C
    coll.objects.link(o)
    on, full, off, end = SH_ON + 1, SH_FULL + 1, SH_OFF + 1, CAST_FRAMES + 1
    fr = on - 1.0
    while fr <= end + 1e-6:
        u = max(0.0, min(1.0, (fr - on) / (full - on)))
        R = SH_R * (0.35 + 0.65 * (1 - (1 - u) ** 2)) * (1 + 0.025 * sin(0.9 * max(0.0, fr - full)))
        a = max(0.0, min(1.0, (fr - on) / 2.5, (end - 1 - fr) / (end - 1 - off)))
        o.scale = (R, R, R)
        o.color = (1, 1, 1, a * a * (3 - 2 * a))
        o.keyframe_insert('scale', frame=fr); o.keyframe_insert('color', frame=fr)
        fr += 0.5

BUBBLE_CLEAR, BUBBLE_RIM, BUBBLE_GLOW = 0.08, 0.62, 1.0   # density in the middle, added at the outline; emission strength

def cast_trails():
    """The glow gathering at both emitters, then sparks thrown off the equator of the swelling shield (the shield
    itself is `shield_bubble`). Scene frame = pose frame + 1."""
    out = []
    on, full, off = SH_ON + 1, SH_FULL + 1, SH_OFF + 1
    for s in (1, -1):
        def flash(f, s=s, R=0.30):
            m = muzzle(s)
            a = 2 * pi * f / 1.5
            grow = min(1.0, max(0.15, (f - 4) / (on - 4)))
            return m, m + V((0.2 * cos(a), 0.2 * sin(a), 0)) * R + V((cos(a), 0, sin(a))) * R * grow
        out.append(dict(seg=flash, window=(5, full + 1), reach=1.0, fade=2.5, sparks=0.10, spark_size=1.2))   # over once the bubble stands

    def equator(f):   # a point whirling round the bubble's equator; no ribbon (reach 0), only its sparks
        u = max(0.0, min(1.0, (f - on) / (full - on)))
        R = SH_R * (0.35 + 0.65 * (1 - (1 - u) ** 2))
        a = 2 * pi * f * 0.25
        p = C + V((cos(a), sin(a), 0.25 * sin(3 * a))) * R
        return p, p
    out.append(dict(seg=equator, window=(on, full + 3), reach=0.0, fade=1.0, sparks=0.8, spark_size=1.3))
    return out

unitkit.bloom = violet_bloom

UNIT = dict(
    slug=SLUG,
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/prism_weaver_idle.png',
    describe='a hovering polished silver sphere drone with two big round violet camera-lens eyes on its front, enclosed in a gyroscope of three crossing rings: two silver metal hoops studded with violet diamond crystals, the horizontal one carrying a blocky emitter pod on each side, and one translucent violet crystal hoop',
    paint_style='polished silver-grey panelled metal with dark violet panel seams and bevelled edges, faceted glowing violet diamond crystals set in silver bezels, glossy violet glass lens eyes with concentric rings, translucent violet crystal ring.',
    build=build,
    materials=MATS,
    limb_bones=('pod', 'claw'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.2),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[dict(clip='Attack', color=VIOLET, trails=fx_trails()), dict(clip='Cast', color=VIOLET, trails=cast_trails(), extra=shield_bubble)],
)
run(UNIT, __file__)
