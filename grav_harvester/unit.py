"""Levitation Drone / grav_harvester (Cosmic Enclave worker). Run: ../kit/unit.sh grav_harvester stills clip=Walk clip=Attack

The game's picture is not an emerald saucer but a violet one-ball machine, and the picture wins: a polished silver
sphere seen from its front right, a big round socket with a faceted violet gem on each front flank, a violet glass
dome on each rear flank clasped by swept-back pointed plates, brow and cheek plates with diamond crystals, crests on
the centre line and two blocky emitter guns hanging underneath, pointing forward and down. Glow and beam are violet."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import acos

SILVER = L(0.84, 0.85, 0.90); SILVER_L = L(0.97, 0.97, 1.0); SILVER_D = L(0.55, 0.58, 0.68)
PURPLE = L(0.55, 0.33, 0.76); PURPLE_D = L(0.34, 0.21, 0.50); PURPLE_L = L(0.70, 0.50, 0.88)
GUNM = L(0.36, 0.38, 0.45); DARK = L(0.13, 0.12, 0.18)
VIOLET = L(0.62, 0.27, 0.95); VCORE = L(0.87, 0.70, 1.0)
HULL, JOINT, GLOW, CORE, LENS, CRYSTAL = range(6)
MATS = [dict(name='Hull', rough=0.28, coat=0.5, metallic=0.25),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=VIOLET, emit=1.0, rough=0.25),
        dict(name='GlowCore', color=VCORE, emit=1.2, rough=0.25),
        dict(name='Lens', rough=0.06, coat=1.0, emit=0.35),
        dict(name='Crystal', rough=0.10, coat=1.0, emit=0.5)]
X, Y = V((1, 0, 0)), V((0, 1, 0))

CZ = 1.32                      # hover height of the centre: the guns end about 0.4 above the ground
C = V((0, 0, CZ))
RS = 0.58                      # sphere

def sph(az, el):
    """Unit vector at azimuth az (from +X toward +Y) and elevation el, both in degrees."""
    az, el = radians(az), radians(el)
    return V((cos(az) * cos(el), sin(az) * cos(el), sin(el)))

SOCK, SOCK_R = sph(55, 8), 0.33      # gem socket on the front flank
DOME, DOME_R = sph(128, 0), 0.185    # glass dome on the rear flank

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
        pyr(1.45, h * 0.4, lambda t, th_, co: mix(frame, SILVER, ss(0.2, 0.9, abs(2 * t - 1))), HULL)
    pyr(1.0, h * 0.9, VIOLET, GLOW)
    pyr(0.5, h * 1.15, VCORE, CORE)

def plate_col(seam_at=None, edge=PURPLE):
    """Silver armour plate: lighter outer face, darker inner face, purple bevelled rim and ends, one panel line."""
    def col(t, th, co):
        c = mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.6)
        c = mix(c, SILVER_D, ss(0.0, -0.6, sin(th)) * 0.8)
        if seam_at is not None:
            c = mix(c, SILVER_D, ss(0.035, 0.012, abs(t - seam_at)) * 0.8)
        c = mix(c, edge, ss(0.70, 0.9, abs(cos(th))))
        return mix(c, edge, ss(0.90, 0.97, abs(2 * t - 1)))
    return col

def plate(b, way, widths, lifts, bone, color=None, thick=0.04, k=22, n=14, e=5.0):
    """A curved armour plate lying on the sphere along the unit directions `way`; widths are half widths across,
    lifts the height of the plate's middle above the sphere (large at a free tip). Returns point(t), normal(t)."""
    dirs = [d.normalized() for d in cr([V(d) for d in way], k)]
    wd = [x[0] for x in cr([V((w, 0)) for w in widths], k)]
    lf = [x[0] for x in cr([V((l, 0)) for l in lifts], k)]
    up = sum(dirs, V((0, 0, 0))).normalized()
    pts = [C + d * (RS + l) for d, l in zip(dirs, lf)]
    amax = max(wd)
    b.tube(pts, [(max(w, 0.004), thick) for w in wd], bone, color or plate_col(), up=up, e=e, n=n, capk=0.5,
           bend=-0.8 * amax / (2 * RS))

    def at(t):
        i = min(k - 1, max(0, round(t * (k - 1))))
        return pts[i] + dirs[i] * thick, dirs[i], (pts[min(i + 1, k - 1)] - pts[max(i - 1, 0)]).normalized()
    return at

# ------------------------------------------------------------------ core
SEEDS = [sph(0, 12), sph(0, 90), sph(0, -90), sph(180, -8), sph(180, 55), sph(0, -55), sph(0, 55)]
for _s in (1, -1):
    SEEDS += [sph(_s * 55, 8), sph(_s * 128, 0), sph(_s * 92, 48), sph(_s * 92, -48), sph(_s * 150, 45), sph(_s * 150, -45)]
RINGS = [(SOCK, asin(SOCK_R / RS) + 0.10), (V((SOCK.x, -SOCK.y, SOCK.z)), asin(SOCK_R / RS) + 0.10)]

def seam(d):
    """0..1: how deep direction d lies in a panel seam of the sphere (Voronoi edges of SEEDS, a ring round each socket)."""
    ang = sorted(acos(max(-1.0, min(1.0, d.dot(s)))) for s in SEEDS)
    v = ss(0.09, 0.03, ang[1] - ang[0])
    for e_, r in RINGS:
        a = acos(max(-1.0, min(1.0, d.dot(e_))))
        if a < r + 0.05:
            v = ss(0.05, 0.02, abs(a - r))
    return v

def build_core(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')

    def col(t, th, co):
        d = (co - C).normalized()
        c = mix(SILVER, SILVER_L, ss(0.1, 0.9, d.z) * 0.8)
        c = mix(c, SILVER_D, ss(0.1, -0.8, d.z) * 0.75)
        s = seam(d)
        return mix(mix(c, SILVER_D, ss(0.0, 0.5, s)), PURPLE, ss(0.5, 1.0, s) * 0.8)
    K, Nn = 40, 60

    def groove(t, th):
        a = pi * (t * (K - 1) + 0.5) / K
        return 1 - 0.014 * seam(V((sin(a) * sin(th), sin(a) * cos(th), -cos(a))))
    b.tube([C - Z * RS * cos(pi * (i + 0.5) / K) for i in range(K)], [RS * sin(pi * (i + 0.5) / K) for i in range(K)],
           'body', col, up=X, n=Nn, capk=0.35, mod=groove)
    # rear thruster: dark ring with a glowing throat
    d = sph(180, -8)
    P = C + d * (RS - 0.035)
    b.tube([P - d * 0.05, P + d * 0.05, P + d * 0.075], [0.175, 0.17, 0.14], 'body',
           lambda t, th, co: mix(GUNM, SILVER_D, 0.5 + 0.5 * sin(th * 6)), n=20, capk=0.02, mat=JOINT)
    b.tube([P + d * 0.06, P + d * 0.085], [0.12, 0.105], 'body', mix(PURPLE_D, DARK, 0.5), n=20, capk=0.02, mat=JOINT)
    b.blob(P + d * 0.085, d * 0.025, 0.085, 0.085, 'body', VIOLET, n=14, k=6, mat=GLOW)
    # tractor lens underneath
    P = C - Z * (RS - 0.03)
    b.tube([P + Z * 0.04, P - Z * 0.04, P - Z * 0.06], [0.15, 0.145, 0.12], 'body',
           lambda t, th, co: mix(GUNM, SILVER_D, 0.5 + 0.5 * sin(th * 4)), n=20, up=X, capk=0.02, mat=JOINT)
    b.blob(P - Z * 0.06, Z * 0.035, 0.10, 0.10, 'body', VIOLET, up=X, n=14, k=6, mat=GLOW)
    b.blob(P - Z * 0.09, Z * 0.012, 0.04, 0.04, 'body', VCORE, up=X, n=8, k=4, mat=CORE)
    # centre line: a prow horn in front, a crest over the top and back
    bone('prow', C + sph(0, 5) * RS, C + sph(0, 50) * (RS + 0.3), 'body')
    plate(b, [sph(0, -42), sph(0, -18), sph(0, 6), sph(0, 26), sph(0, 40)], [0.02, 0.08, 0.10, 0.075, 0.012],
          [0.04, 0.06, 0.08, 0.09, 0.10], 'prow', plate_col(0.35), thick=0.05)
    gem(b, C + sph(0, 2) * (RS + 0.125), sph(0, 2), Z, 0.085, 0.04, 'prow', frame=PURPLE_D)
    bone('crest', C + sph(180, 85) * RS, C + sph(180, 30) * (RS + 0.3), 'body')
    at = plate(b, [sph(0, 64), sph(0, 80), sph(180, 78), sph(180, 55), sph(180, 34)], [0.015, 0.09, 0.11, 0.08, 0.008],
               [0.04, 0.055, 0.06, 0.10, 0.22], 'crest', plate_col(0.62), thick=0.04)
    p, nr, tg = at(0.36)
    gem(b, p + nr * 0.004, nr, tg, 0.10, 0.05, 'crest', frame=PURPLE_D)

def build_socket(b, s):
    """The big round socket on a front flank: stepped steel bezel, glowing throat and a faceted gem that turns."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    d = SOCK
    u = d.cross(Z).normalized()
    up = u.cross(d)
    P = C + d * sqrt(RS * RS - SOCK_R * SOCK_R)
    g = 'gem' + sfx
    bone(g, P + d * 0.09, P + d * 0.3, 'body', s)
    b.tube([P - d * 0.10, P + d * 0.03, P + d * 0.075, P + d * 0.095], [SOCK_R * 1.03, SOCK_R, SOCK_R * 0.95, SOCK_R * 0.84], 'body',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(-0.2, 1, sin(th)) * 0.8), GUNM, 0.6 * ss(0.3, 0.9, sin(th * 6) ** 2)),
           up=up, n=32, capk=0.02)
    b.tube([P + d * 0.08, P + d * 0.105], [SOCK_R * 0.86, SOCK_R * 0.82], 'body', VIOLET, up=up, n=32, capk=0.02, mat=GLOW)
    b.tube([P + d * 0.09, P + d * 0.112], [SOCK_R * 0.76, SOCK_R * 0.72], 'body',
           lambda t, th, co: mix(PURPLE_D, DARK, 0.2 + 0.3 * sin(th * 4) ** 2), up=up, n=32, capk=0.02, mat=JOINT)
    # clasps on the bezel
    for a in (45, 135, 225, 315):
        q = u * cos(radians(a)) + up * sin(radians(a))
        b.blob(P + q * SOCK_R * 0.97 + d * 0.05, d * 0.055, 0.05, 0.035, 'body', SILVER, up=q, n=8, k=5, e=5.0)
    # the gem: a brilliant cut (girdle, crown, table), eight flat-shaded facets, floating in the glowing throat
    RG = SOCK_R * 0.56
    G0 = P + d * 0.105

    def cut(t, th, co):
        f = int(th / (2 * pi) * 8 + 0.5) % 2
        c = mix(VIOLET, L(0.80, 0.62, 1.0), 0.15 + 0.55 * f)
        c = mix(c, L(0.42, 0.16, 0.74), ss(0.35, 0.0, t) * 0.7)
        return mix(c, VCORE, ss(0.70, 1.0, t) * 0.8)
    b.tube([G0, G0 + d * 0.05, G0 + d * 0.125, G0 + d * 0.15], [RG * 0.72, RG, RG * 0.60, RG * 0.50], g, cut, up=up, n=8,
           capk=0.02, mat=CRYSTAL)
    for f in b.charts[-1][2]:
        f.smooth = False

def build_dome(b, s):
    """The glass dome on a rear flank: bevelled housing, dark iris ring and a glossy violet dome."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    d = DOME
    u = d.cross(Z).normalized()
    up = u.cross(d)
    P = C + d * sqrt(RS * RS - DOME_R * DOME_R)
    lens = 'lens' + sfx
    bone(lens, P + d * 0.05, P + d * 0.25, 'body', s)
    b.tube([P - d * 0.06, P + d * 0.03, P + d * 0.07, P + d * 0.085], [DOME_R * 1.03, DOME_R, DOME_R * 0.93, DOME_R * 0.80], 'body',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(-0.2, 1, sin(th)) * 0.8), GUNM, ss(0.75, 1.0, t)),
           up=up, n=24, capk=0.02)
    b.tube([P + d * 0.075, P + d * 0.098], [DOME_R * 0.78, DOME_R * 0.72], lens, mix(PURPLE_D, DARK, 0.4), up=up, n=24, capk=0.02,
           mat=JOINT)
    RL, HL, K = DOME_R * 0.68, 0.085, 8
    pts = [P + d * (0.095 + HL * sin(pi / 2 * i / K)) for i in range(K + 1)]
    rad = [RL * cos(pi / 2 * i / K) + 0.004 for i in range(K + 1)]

    def glass(t, th, co):
        r = (co - P - d * (co - P).dot(d)).length / RL
        c = mix(L(0.82, 0.58, 1.0), VIOLET, ss(0.1, 0.55, r))
        return mix(c, L(0.30, 0.10, 0.55), ss(0.6, 1.0, r))
    b.tube(pts, rad, lens, glass, up=up, n=24, capk=0.3, mat=LENS)

def build_plates(b, s):
    """Brow plate over the socket (with the big diamond), cheek plate under it, two swept-back fins clasping the
    dome and a small ventral fin."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    at = plate(b, [sph(8, 40), sph(34, 57), sph(80, 63), sph(124, 60), sph(156, 48)], [0.02, 0.15, 0.17, 0.12, 0.01],
               [0.04, 0.055, 0.06, 0.09, 0.26], 'body', plate_col(0.55), thick=0.045, k=26)
    p, nr, tg = at(0.30)
    gem(b, p + nr * 0.004, nr, tg, 0.12, 0.062, 'body', frame=PURPLE_D)
    at = plate(b, [sph(6, -24), sph(28, -43), sph(60, -51), sph(96, -44)], [0.015, 0.10, 0.11, 0.02],
               [0.04, 0.05, 0.05, 0.05], 'body', plate_col(0.6), thick=0.04)
    p, nr, tg = at(0.36)
    gem(b, p + nr * 0.004, nr, tg, 0.085, 0.045, 'body', frame=PURPLE_D)
    for nm, sg in (('finU', 1), ('finL', -1)):
        fb = nm + sfx
        bone(fb, C + sph(84, 33 * sg) * RS, C + sph(150, 22 * sg) * (RS + 0.25), 'body', s)
        at = plate(b, [sph(74, 31 * sg), sph(100, 35 * sg), sph(130, 31 * sg), sph(158, 20 * sg)], [0.03, 0.095, 0.085, 0.01],
                   [0.04, 0.055, 0.10, 0.34], fb, plate_col(0.4), thick=0.04)
        p, nr, tg = at(0.30)
        gem(b, p + nr * 0.004, nr, tg, 0.06, 0.03, fb, frame=None)
    d = sph(142, -50)
    vf = 'vfin' + sfx
    B0 = C + d * (RS - 0.03)
    T = C + d * (RS + 0.20) + V((-0.10, 0, -0.10))
    bone(vf, B0, T, 'body', s)
    b.tube([B0, B0.lerp(T, 0.45), T], [(0.095, 0.03), (0.075, 0.026), (0.012, 0.008)], vf,
           lambda t, th, co: mix(mix(SILVER, SILVER_D, 0.5 * t), PURPLE, ss(0.7, 0.92, abs(cos(th)))), up=d.cross(Z).cross(d) * -1,
           e=4.0, n=10, k=7, capk=0.6)

GD = V((cos(radians(22)), 0, -sin(radians(22))))     # the guns point forward and 22 degrees down
GU = V((sin(radians(22)), 0, cos(radians(22))))
GJ = C + sph(28, -68) * RS                           # ball joint under the sphere
GM = GJ + V((0.05, 0.15, -0.15))
GS = 1.25                                            # gun scale                     # gun mount
MUZ = GM + GD * 0.415 * GS                                # emitter tip

def build_gun(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    arm, gun = 'arm' + sfx, 'gun' + sfx
    bone(arm, GJ, GM, 'body', s)
    bone(gun, GM, GM + GD * 0.3, arm, s)
    dj = (GJ - C).normalized()
    b.tube([GJ - dj * 0.05, GJ + dj * 0.02], [0.095, 0.085], 'body', GUNM, n=14, capk=0.1, mat=JOINT)
    b.blob(GJ + dj * 0.02, dj * 0.07, 0.07, 0.07, arm, SILVER_D, n=12, k=6, mat=JOINT)
    b.tube([GJ + dj * 0.03, GM], [0.036, 0.04], arm, GUNM, n=10, mat=JOINT)

    def shell(t, th, co):
        c = mix(SILVER, SILVER_L, ss(0.2, 1, sin(th)) * 0.6)
        c = mix(c, SILVER_D, ss(0.0, -0.8, sin(th)) * 0.7)
        return mix(c, SILVER_D, ss(0.04, 0.015, abs(t - 0.55)) * 0.8)
    b.tube([GM - GD * GS * 0.15, GM - GD * GS * 0.12, GM + GD * GS * 0.25, GM + GD * GS * 0.28], [(0.0562, 0.0688), (0.0750, 0.0938), (0.0750, 0.0938), (0.0625, 0.0775)],
           gun, shell, up=GU, e=6.0, n=16, capk=0.15)
    # clamp block on top, barrel shroud, muzzle
    b.tube([GM - GD * GS * 0.07, GM - GD * GS * 0.05, GM + GD * GS * 0.07, GM + GD * GS * 0.09], [(0.0750, 0.0875), (0.0900, 0.1100), (0.0900, 0.1100), (0.0750, 0.0875)],
           gun, lambda t, th, co: mix(SILVER_D, GUNM, 0.3 + 0.4 * ss(0.3, -0.5, sin(th))), up=GU, e=6.0, n=16, capk=0.15)
    b.tube([GM + GD * GS * 0.27, GM + GD * GS * 0.38, GM + GD * GS * 0.40], [(0.0575, 0.0725), (0.0575, 0.0725), (0.0475, 0.0625)], gun,
           lambda t, th, co: mix(GUNM, SILVER_D, 0.4 * ss(0, 1, sin(th))), up=GU, e=6.0, n=16, capk=0.1, mat=JOINT)
    b.tube([GM + GD * GS * 0.395, GM + GD * GS * 0.415], [(0.0325, 0.0475), (0.0275, 0.0425)], gun, VIOLET, up=GU, e=4.0, n=10, capk=0.3, mat=GLOW)
    b.blob(GM + GD * GS * 0.418, GD * GS * 0.008, 0.012, 0.02, gun, VCORE, up=GU, n=8, k=4, mat=CORE)
    # glowing slots along both flanks and a vent row on top
    for sy in (1, -1):
        b.tube([GM + GD * GS * 0.11 + Y * sy * 0.061 * GS, GM + GD * GS * 0.23 + Y * sy * 0.061 * GS], [(0.0075, 0.0325), (0.0075, 0.0250)], gun, VIOLET,
               up=GU, e=4, n=8, mat=GLOW, capk=0.3)
        b.tube([GM + GD * GS * 0.30 + Y * sy * 0.047 * GS, GM + GD * GS * 0.36 + Y * sy * 0.047 * GS], [(0.0063, 0.0250), (0.0063, 0.0250)], gun, VIOLET,
               up=GU, e=4, n=8, mat=GLOW, capk=0.3)
    for i in range(3):
        q = GM + GD * GS * (0.13 + 0.04 * i) + GU * GS * 0.076
        b.tube([q - Y * 0.03, q + Y * 0.03], [(0.0100, 0.0063), (0.0100, 0.0063)], gun, DARK, up=GU, e=4, n=6, mat=JOINT)

def build(b):
    build_core(b)
    for s in (1, -1):
        build_socket(b, s)
        build_dome(b, s)
        build_plates(b, s)
        build_gun(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
SLUG = 'grav_harvester'
NFRAMES, ATTACK_FRAMES = 24, 24
F_ON, F_OFF = 8, 16            # the beam is on between these pose frames (a third of a second)
TARGET = V((1.02, 0, 0.03))    # the point on the ground just ahead that both beams hit
PARTS = [(s, '.L' if s > 0 else '.R') for s in (1, -1)]

def mirror(v, s):
    return V((v.x, v.y * s, v.z))

def walk(f):
    """Forward hover glide, one second: the ball leans into the motion with a quick small bob (twice a loop) and a
    roll wobble, the gems turn once, the fins flutter behind the motion and the guns trail and sway."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    d = radians
    fk = {
        'body': (Ry(d(9 + 1.5 * sin(2 * w + 0.6))) @ Rx(d(2.5 * sin(w))) @ Rz(d(1.5 * sin(w + 1.2))),
                 (0, 0.02 * sin(w), 0.035 * sin(2 * w))),
        'prow': (Ry(d(1.5 * sin(2 * w - 1.0))),),
        'crest': (Ry(d(-3 + 3 * sin(2 * w - 1.4))),),
    }
    for s, sfx in PARTS:
        ph = 0.6 * s
        fk['gem' + sfx] = (Matrix.Rotation(s * 2 * pi * f / NFRAMES, 4, mirror(SOCK, s)),)
        fk['lens' + sfx] = (Matrix.Identity(4), mirror(DOME, s) * 0.01 * sin(2 * w + 1.0))
        fk['finU' + sfx] = (Ry(d(-4 + 4 * sin(2 * w - 1.6 + ph))) @ Rz(d(s * (3 + 3 * sin(2 * w - 2.0 + ph)))),)
        fk['finL' + sfx] = (Ry(d(4 + 4 * sin(2 * w - 2.2 + ph))) @ Rz(d(s * (3 + 3 * sin(2 * w - 2.6 + ph)))),)
        fk['vfin' + sfx] = (Ry(d(8 + 6 * sin(2 * w - 2.4 + ph))),)
        fk['arm' + sfx] = (Ry(d(10 + 6 * sin(2 * w - 1.8 + ph))) @ Rx(d(4 * sin(w - 1.0))),)
        fk['gun' + sfx] = (Ry(d(-12 + 7 * sin(2 * w - 2.7 + ph))),)
    return fk, planted, {}

def attack(f):
    """Particle Beam: the drone rears a little (0-5), dips nose down toward the ground point just ahead while both
    guns swing in onto it (5-8), holds the beam (8-16) with a recoil shudder, then rises back into the rest pose."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    shake = 0.7 * sin(f * 2.6) if F_ON <= f <= F_OFF else 0.0
    fk = {
        'body': (Ry(d(c([(4, -9, 's'), (8, 17, 'i'), (16, 16 + shake, 's'), (21, -2, 's')]))),
                 (c([(4, -0.08, 's'), (8, 0.10, 'i'), (16, 0.07, 's')]), 0,
                  c([(4, 0.07, 's'), (8, -0.07, 'i'), (10, -0.04, 'o'), (16, -0.05, 's'), (21, 0.02, 's')]))),
        'prow': (Ry(d(c([(8, 3, 's'), (16, 3, 's')]))),),
        'crest': (Ry(d(c([(5, 6, 's'), (9, -9, 'i'), (12, -3, 's'), (16, -4, 's')], 0.5))),),
    }
    spin = curve([(0, 0, 's'), (4, 0.02, 's'), (17, 0.98, 's'), (ATTACK_FRAMES, 1, 's')], f) * 2 * pi
    for s, sfx in PARTS:
        fk['gem' + sfx] = (Matrix.Rotation(s * spin, 4, mirror(SOCK, s)),)
        fk['lens' + sfx] = (Matrix.Identity(4), mirror(DOME, s) * c([(7, 0.02, 's'), (16, 0.015, 's')]))
        op = c([(5, -5, 's'), (9, 14, 'i'), (16, 11, 's'), (20, -3, 's')], 0.6)
        fk['finU' + sfx] = (Ry(d(-op)) @ Rz(d(s * op)),)
        fk['finL' + sfx] = (Ry(d(op)) @ Rz(d(s * op)),)
        fk['vfin' + sfx] = (Ry(d(c([(5, -10, 's'), (9, 16, 'i'), (16, 12, 's')], 0.8))),)
        fk['arm' + sfx] = (Rz(d(-s * c([(4, -6, 's'), (8, AIM_YAW, 'i'), (16, AIM_YAW, 's')]))),)
        fk['gun' + sfx] = (Ry(d(c([(4, -14, 's'), (8, AIM_PITCH, 'i'), (9, AIM_PITCH - 4, 'o'), (16, AIM_PITCH, 's')]))),)
    return fk, planted, {}

AIM_YAW, AIM_PITCH = 22.0, -4.0

def muzzle(s):
    """World position of a gun's emitter tip in the pose of the current scene frame."""
    arm = bpy.data.objects[SLUG + 'Rig']
    pb = arm.pose.bones['gun' + ('.L' if s > 0 else '.R')]
    return arm.matrix_world @ pb.matrix @ pb.bone.matrix_local.inverted() @ mirror(MUZ, s)

def fx_trails():
    """Per gun: a glow that builds at the emitter, then a short continuous beam down to the ground point (a twisting
    violet sheath and a pale core, ribbons wound round the beam's axis). Where the beams land: a spinning flare
    lying on the ground, throwing sparks. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1
    for s in (1, -1):
        def frame(s=s):
            m = muzzle(s)
            ax = (TARGET - m).normalized()
            p = ax.cross(Z).normalized()
            return m, ax, p, ax.cross(p)

        def flash(f, s=s, R=0.13, ph=0.0):
            m, ax, p, q = frame(s)
            a = 2 * pi * f / 1.5 + ph
            grow = min(1.0, max(0.15, (f - 5) / (on - 5)))
            return m, m + ax * 0.2 * R + (p * cos(a) + q * sin(a)) * R * grow
        out.append(dict(seg=flash, window=(6, off + 1.5), reach=1.0, fade=2.2, sparks=0.10, spark_size=0.8))
        out.append(dict(seg=lambda f, fl=flash: fl(f, R=0.065, ph=1.3), window=(6, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))

        def helix(R, turns, ph, flip, s=s):
            def seg(f):
                m, ax, p, q = frame(s)
                a = 2 * pi * f * turns + ph
                o = (p * cos(a) + q * sin(a)) * R
                return (TARGET + o * 0.7, m + ax * 0.02 + o) if flip else (m + ax * 0.02 + o, TARGET + o * 0.7)
            return seg
        out.append(dict(seg=helix(0.085, 0.5, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(0.085, 0.5, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(0.04, 0.5, 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))
    # impact: a flare spinning flat on the ground and a smaller pale one, with sparks
    def flare(f, R=0.30, ph=0.0):
        a = 2 * pi * f / 1.25 + ph
        return TARGET, TARGET + V((cos(a) * R, sin(a) * R, 0.05 + 0.10 * abs(sin(a * 1.5))))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.0, sparks=0.065, spark_size=1.0))
    out.append(dict(seg=lambda f: flare(f, 0.14, 1.0), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=VCORE))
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
    # 0.4: the painted gems and domes are much brighter than their vertex colours were and washed out to white
    Image.fromarray((np.clip(a + glow * 0.4, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom


# ------------------------------------------------------------------ Idle and Cast
IDLE_FRAMES, CAST_FRAMES = 48, 30
PULSES = [(7, 1), (12, -1), (17, 1), (22, -1)]   # Cast: (pose frame a pulse starts, side): left and right in turn
PULSE = 3.5                    # frames a pulse burns
WORK = V((1.02, 0.44, 0.03))   # ground point the left gun works on; the right one is mirrored
INTAKE = V((0.30, 0, 0.78))    # under the ball, between the guns: where what is gathered goes

def idle(f):
    """Hovering loop from and to the rest pose: a slow bob and tilt, the gems turning once, the domes breathing,
    the fins and crests swaying after the ball, the guns hanging loose, and one small gesture: both guns swing
    out, look about and come back (frames 16-36)."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    look = curve([(0, 0, 's'), (16, 0, 's'), (22, 1, 's'), (29, -0.5, 's'), (36, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {'body': (Ry(d(2.0) * osc(w, 0.6)) @ Rx(d(1.6) * sin(w)) @ Rz(d(1.5) * osc(w, 1.4)), (0, 0, 0.035 * sin(w))),
          'prow': (Ry(d(1.5) * osc(w, 1.0)),),
          'crest': (Ry(d(3.0) * osc(w, 1.4)),)}
    for s, sfx in PARTS:
        ph = 0.6 * s
        fk['gem' + sfx] = (Matrix.Rotation(s * w, 4, mirror(SOCK, s)),)
        fk['lens' + sfx] = (Matrix.Identity(4), mirror(DOME, s) * 0.012 * (1 - cos(2 * w)) / 2)
        fk['finU' + sfx] = (Ry(d(-3.5) * osc(w, 1.6 + ph)) @ Rz(d(s * 3.0) * osc(w, 2.0 + ph)),)
        fk['finL' + sfx] = (Ry(d(3.5) * osc(w, 2.2 + ph)) @ Rz(d(s * 3.0) * osc(w, 2.6 + ph)),)
        fk['vfin' + sfx] = (Ry(d(5.0) * osc(w, 2.4 + ph)),)
        fk['arm' + sfx] = (Ry(d(3.0) * osc(w, 1.8 + ph)) @ Rz(d(s * 9.0) * look),)
        fk['gun' + sfx] = (Ry(d(4.0) * osc(w, 2.7 + ph) - d(7.0) * abs(look)),)
    return fk, planted, {}

def rock(f):
    """Cast: -1..1, the side the drone turns to (1 = left). It peaks in the middle of each pulse, on that pulse's
    side, and is 0 at both ends of the clip."""
    env = curve([(3, 0, 's'), (7, 1, 's'), (24, 1, 's'), (CAST_FRAMES - 2, 0, 's')], f)
    return env * sin(2 * pi * (f - PULSES[0][0] - PULSE / 2 + 2.5) / 10.0)

def pulse_on(f, s):
    """Cast: 0..1, how strongly the gun of side s fires at pose frame f."""
    return max(curve([(t - 1, 0, 's'), (t, 1, 's'), (t + PULSE, 1, 's'), (t + PULSE + 1, 0, 's')], f) for t, side in PULSES if side == s)

def cast(f):
    """Gathering (harvesting, building; repeats while the work lasts): the drone rises level with its nose a little
    up (0-7) and works the ground ahead from side to side: it turns and rolls to the left and the left gun stabs a
    short pulse into the ground there (7-10), then to the right (12-15), left (17-20) and right (22-25), the fins
    of the working side flaring and its dome swelling each time, the gems spinning; then it sinks back into the
    rest pose (25-30). The attack dips the nose and holds both beams on one point; this stays high, swings from
    side to side and fires the guns in turn."""
    d, N = radians, CAST_FRAMES

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(N, 0, 's')], f - lag)
    up = c([(7, 1, 'o'), (24, 1, 's')])
    r = rock(f)
    fk = {'body': (Rz(d(15.0) * r) @ Rx(d(-7.0) * r) @ Ry(d(-5.0) * up),
                   (-0.03 * up, 0.03 * r, 0.12 * up - 0.025 * abs(r))),
          'prow': (Ry(d(-3.0) * up),),
          'crest': (Ry(d(c([(6, 8, 's'), (24, 6, 's')], 0.5))) @ Rx(d(-5.0) * rock(f - 1.0)),)}
    spin = 2 * pi * curve([(0, 0, 's'), (4, 0.02, 's'), (24, 0.98, 's'), (N, 1, 's')], f)
    for s, sfx in PARTS:
        lean = max(0.0, s * r)
        lean = lean * lean * (3 - 2 * lean)                 # 1 while this side works, 0 while the other does
        late = max(0.0, s * rock(f - 1.0))
        on = pulse_on(f, s)
        fk['gem' + sfx] = (Matrix.Rotation(-s * spin, 4, mirror(SOCK, s)),)
        fk['lens' + sfx] = (Matrix.Identity(4), mirror(DOME, s) * (0.012 * up + 0.022 * on))
        op = 4.0 * up + 13.0 * late
        fk['finU' + sfx] = (Ry(d(-op)) @ Rz(d(s * op)),)
        fk['finL' + sfx] = (Ry(d(op)) @ Rz(d(s * op)),)
        fk['vfin' + sfx] = (Ry(d(-6.0 * up - 10.0 * late)),)
        fk['arm' + sfx] = (Rz(d(s * (3.0 * up + 9.0 * lean))),)
        fk['gun' + sfx] = (Ry(d(7.0 * up + 17.0 * lean - 5.0 * on + 0.8 * on * sin(f * 2.6))),)
    return fk, planted, {}

def cast_trails():
    """Per pulse: a short beam from the working gun down to its ground point with a flat flare and sparks there, and
    after it a pale strand that climbs from that point to the drone's belly: what it gathers. Scene frame = pose
    frame + 1."""
    out = []
    for t, s in PULSES:
        on, off = t + 1, t + PULSE + 1
        G = mirror(WORK, s)

        def helix(R, ph, flip, s=s, G=G):
            def seg(f):
                m = muzzle(s)
                ax = (G - m).normalized()
                p = ax.cross(Z).normalized()
                a = pi * f * 0.6 + ph
                o = (p * cos(a) + ax.cross(p) * sin(a)) * R
                return (G + o * 1.4, m + ax * 0.02 + o) if flip else (m + ax * 0.02 + o, G + o * 1.4)
            return seg
        out.append(dict(seg=helix(0.07, 0.0, True), window=(on, off), reach=1.0, fade=1.6, sparks=0))
        out.append(dict(seg=helix(0.07, pi, False), window=(on, off), reach=1.0, fade=1.6, sparks=0))
        out.append(dict(seg=helix(0.03, 0.7, True), window=(on, off), reach=1.0, fade=1.4, sparks=0, color=VCORE))

        def flare(f, s=s, G=G, R=0.22):
            a = 2 * pi * f / 1.5 + s
            return G, G + V((cos(a) * R, sin(a) * R, 0.04 + 0.06 * abs(sin(a * 1.5))))
        out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.07, spark_size=0.9))

        def strand(f, s=s, G=G, off=off):
            u = min(1.0, max(0.0, (f - off + 1) / 4.5))
            p = G.lerp(INTAKE, u) + V((0.10, 0, 0.12)) * sin(pi * u)
            q = G.lerp(INTAKE, max(0.0, u - 0.22)) + V((0.10, 0, 0.12)) * sin(pi * max(0.0, u - 0.22))
            return q, p
        out.append(dict(seg=strand, window=(off - 1, off + 3.5), reach=1.0, fade=2.6, sparks=0.05, spark_size=0.8, color=VCORE))
    return out

UNIT = dict(
    slug=SLUG,
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grav_harvester_idle.png',
    describe='a small hovering spherical silver drone: a polished silver-grey armoured ball with a big round socket on each front flank holding a large faceted violet gem, a violet glass dome on each rear flank clasped by curved swept-back pointed silver armour plates with purple edges, brow plates over the top with violet diamond crystals, and two short blocky emitter guns with violet glowing slots hanging underneath',
    paint_style='polished silver-grey panelled metal with purple bevelled edges and violet glowing seams, faceted glowing violet crystals set in dark steel bezels, glossy violet glass domes, gunmetal emitter barrels with violet slots.',
    build=build,
    materials=MATS,
    limb_bones=('arm', 'gun'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=2.6),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[dict(clip='Attack', color=VIOLET, trails=fx_trails()),
        dict(clip='Cast', color=VIOLET, trails=cast_trails())],
)
run(UNIT, __file__)
