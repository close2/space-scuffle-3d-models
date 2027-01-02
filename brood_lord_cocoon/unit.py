"""Spore Matriarch Cocoon (sylvan_swarm, slug brood_lord_cocoon): the drifting chitin pod in which an Armoured
Leviathan swells into a Spore Matriarch. Run: ../kit/unit.sh brood_lord_cocoon nopaint stills quick

An upright egg of overlapping dark green chitin plates laid in a spiral, a spiral band of amber sacs between them,
glowing green pustules, slime drips, vines, and two pairs of green veined wings on its flanks. Its top is a bud of
four petal plates over a glowing core. Immobile stage: `Idle` (drifts, breathes) and `Hatch` (the bud bursts open)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
import numpy as np

d = radians
I4 = Matrix.Identity(4)
MATS = [
    dict(name='Chitin', tex='carapace', normal=1.4, rough=0.34, coat=0.7, tile=0.5),
    # pustules and slime take the paint (a constant colour looked flat neon beside it) and glow moderately
    dict(name='Eye', emit=0.45, rough=0.15, coat=1.0),
    dict(name='Glow', emit=0.45, rough=0.3),
    dict(name='Wing', rough=0.3, coat=0.6),
    dict(name='Sac', rough=0.25, coat=0.8, emit=0.22),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
    dict(name='Body', rough=0.4, coat=0.4),
    # the larva and its wing buds are hidden in every paint view: inside_texels writes their texels
    dict(name='Core', emit=0.12, rough=0.45, coat=0.3, paint=False),
    dict(name='Bud', emit=0.12, rough=0.35, coat=0.5, paint=False),
]
CHITIN, EYE, GLOW, WING, SAC, HORN, BODY, CORE, BUD = range(9)

AMB = L(1.0, 0.56, 0.05); AMB_L = L(1.0, 0.88, 0.42); AMB_D = L(0.78, 0.34, 0.04)
BAND = L(0.50, 0.27, 0.08)
PL_G = L(0.34, 0.64, 0.34); PL_T = L(0.26, 0.58, 0.46); PL_O = L(0.50, 0.62, 0.30); PL_P = L(0.52, 0.40, 0.56)
PL_HI = L(0.66, 0.86, 0.62); PL_RIM = L(0.42, 0.30, 0.16); PL_DK = L(0.14, 0.26, 0.20)
CRACK = L(0.30, 0.80, 0.14)
SLIME_RING = L(0.20, 0.34, 0.12)
SLIME = L(0.30, 0.78, 0.12); SLIME_D = L(0.16, 0.46, 0.10); SLIME_L = L(0.70, 1.0, 0.45)
WG = L(0.45, 0.88, 0.48); WG_T = L(0.38, 0.84, 0.62); WY = L(1.0, 0.82, 0.25); WCELL = L(0.78, 1.0, 0.70)
VEIN = L(0.40, 0.28, 0.12)
VINE = L(0.44, 0.32, 0.14); VINE_G = L(0.42, 0.62, 0.20)

# ------------------------------------------------------------------ the egg
CZ = 1.75            # height of the widest ring
HB, HT = 1.15, 0.90  # from there down to the tip and up to the top
RX, RY = 0.62, 0.68  # half thickness (front to back) and half width
KS, Q0 = 3.2, 0.42   # turns of the spiral per pole-to-pole, and its phase
QA = 0.25            # the amber band is the spiral's fraction 0..QA
PLID = 2.30          # above this angle the top is a bud of four petals

def prof(phi):
    """(radius factor, height) at the angle phi from the lower tip (0) to the top (pi)."""
    return sin(phi) * (0.84 + 0.16 * ss(0.25, 1.5, phi)), CZ - (HB if phi < pi / 2 else HT) * cos(phi)

def surf(phi, az, lift=0.0):
    """Point and outward normal of the egg at phi and the azimuth az (radians from +X toward +Y)."""
    rho, z = prof(phi)
    p = V((RX * rho * cos(az), RY * rho * sin(az), z))
    n = V((rho * cos(az) / RX, rho * sin(az) / RY, -cos(phi) / (HB if phi < pi / 2 else HT))).normalized()
    return p + n * lift, n

def spiral_q(phi, az):
    return (KS * phi / pi + az / (2 * pi) + Q0) % 1.0

def spiral_phi(q, A):
    """phi of the spiral line q at the unwrapped azimuth A."""
    return (q - Q0 - A / (2 * pi)) * pi / KS

def spiral_range(q, p_lo, p_hi):
    """Unwrapped azimuths at which the spiral line q runs from p_hi down to p_lo."""
    return 2 * pi * (q - Q0 - KS * p_hi / pi), 2 * pi * (q - Q0 - KS * p_lo / pi)

P0, P1 = 0.05, pi - 0.05

def build_egg(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pod', (0, 0, CZ), (0, 0, CZ + 0.5), 'root')
    m = 34
    phis = [P0 + (P1 - P0) * i / (m - 1) for i in range(m)]

    def col(t, th, co):
        phi = P0 + (P1 - P0) * t
        q = spiral_q(phi, pi / 2 - th)
        if phi > PLID:
            return mix(SLIME_D, SLIME, 0.6)
        if q < QA:      # the bed of the amber sacs
            return mix(BAND, AMB_D, 0.5 * ss(0.0, 0.5, sin(pi * q / QA)))
        return mix(PL_DK, CRACK, 0.55)      # slime glows in the cracks between the plates
    b.tube([V((0, 0, prof(p)[1])) for p in phis], [(RY * prof(p)[0], RX * prof(p)[0]) for p in phis], 'pod', col,
           n=32, up=(1, 0, 0), capk=0.5, mat=lambda t, th: GLOW if P0 + (P1 - P0) * t > PLID + 0.1 else BODY)

def plate_col(i):
    base = (PL_G, PL_T, PL_O, PL_G, PL_P, PL_T)[i % 6]

    def col(t, th, co):
        s = sin(th)
        c = mix(PL_DK, base, ss(-0.3, 0.5, s))
        # growth ridges along the plate and a pale sheen on its upper half
        c = mix(c, PL_DK, 0.30 * ss(0.5, 1.0, abs(sin(9 * cos(th) + 5 * t + i))))
        c = mix(c, PL_HI, 0.55 * ss(0.1, 0.9, cos(th)) * ss(0.3, 1.0, s) * ss(0.0, 0.3, t) * ss(1.0, 0.7, t))
        return mix(c, PL_RIM, 0.8 * ss(0.80, 0.97, abs(cos(th))))
    return col

def build_plates(b):
    """Two rows of chitin plates along the spiral between the turns of the amber band."""
    b.side = 1
    hw = 0.5 * (1 - QA) / 2 * pi / KS      # half width of a row, as an angle
    i = 0
    for row, qc in enumerate((QA + (1 - QA) * 0.25, QA + (1 - QA) * 0.75)):
        a0, a1 = spiral_range(qc, 0.30, PLID + 0.05)
        step = d(58)
        A = a0 + row * step * 0.5
        while A < a1:
            mid = A + step * 0.45
            pm = spiral_phi(qc, mid)
            i += 1
            if pm < 0.28:
                A += step
                continue
            us = [k / 5 for k in range(6)]
            lift = 0.045 + 0.018 * (i % 3)
            pts = [surf(spiral_phi(qc, A + step * 0.9 * u), A + step * 0.9 * u, lift + 0.03 * u)[0] for u in us]
            w = hw * 1.06 * (0.8 + 0.2 * ss(0.3, 1.0, pm))
            b.tube(pts, [(w * f, 0.02 + 0.022 * f) for f in (0.55, 0.92, 1.0, 1.0, 0.94, 0.62)], 'pod', plate_col(i),
                   up=surf(pm, mid)[1], n=10, e=3.2, bend=-0.20, capk=0.5, mat=CHITIN)
            A += step
    # the lower tip is a cone of three small plates
    for j in range(3):
        az = d(120 * j + 40)
        pts = [surf(p, az, 0.035)[0] for p in (0.48, 0.34, 0.20, 0.08)]
        b.tube(pts, [(0.20, 0.035), (0.17, 0.035), (0.11, 0.03), (0.03, 0.02)], 'pod', plate_col(j + 2),
               up=surf(0.3, az)[1], n=10, e=3.0, bend=-0.38, capk=0.5, mat=CHITIN)

def sac(b, p, n, r, bone_='pod'):
    def col(t, th, co):
        c = mix(AMB_D, AMB, ss(0.1, 0.55, t))
        return mix(c, AMB_L, 0.85 * ss(0.62, 0.95, t) * ss(-0.2, 0.8, sin(th + 0.6)))
    b.blob(p + n * r * 0.2, n * r * 0.75, r, r, bone_, col, n=8, k=4, mat=SAC)

def build_sacs(b):
    """Amber sacs: big and small ones alternating along the spiral band, and clusters in the seams of the bud."""
    b.side = 1
    a0, a1 = spiral_range(QA / 2, 0.42, PLID - 0.02)
    A, i = a0, 0
    sizes = (0.125, 0.07, 0.10, 0.06, 0.135, 0.08, 0.055, 0.11)
    while A < a1:
        r = sizes[i % len(sizes)]
        phi = spiral_phi(QA / 2 + (0.05, -0.06, 0.03, -0.04)[i % 4], A)
        rho = max(prof(phi)[0], 0.3)
        r *= 0.75 + 0.25 * rho
        p, n = surf(phi, A, 0.0)
        sac(b, p, n, r)
        if r < 0.09:        # a small one beside it fills the band
            p2, n2 = surf(phi + (0.11 if i % 2 else -0.11), A + 0.03 / rho, 0.0)
            sac(b, p2, n2, r * 0.75)
        A += (r * 1.55 + 0.03) / (0.65 * rho)
        i += 1
    for az, items in ((0, ((2.40, 0.10), (2.58, 0.11), (2.76, 0.075))),
                      (90, ((2.42, 0.075), (2.58, 0.06))), (-90, ((2.40, 0.07), (2.56, 0.085), (2.72, 0.055))),
                      (180, ((2.42, 0.09), (2.60, 0.07)))):
        for j, (phi, r) in enumerate(items):
            p, n = surf(phi, d(az + (5 if j % 2 else -5)), 0.0)
            sac(b, p, n, r)

# ------------------------------------------------------------------ the bud: four petal plates over the glowing core
LIDS = []   # (bone, azimuth in degrees)
PTOP = 3.02

AZC = radians(-60)           # the larva's belly faces the game camera
CB, CLEN = CZ + 0.04, 0.72   # foot height and length of the larva at rest (Hatch stretches it to about 1.6 times)

def larva_r(t):
    """Radius of the larva at t = 0 (foot) .. 1 (head)."""
    return 0.33 * np.sin(pi * (0.05 + 0.93 * t)) ** 0.8 * (1 - 0.28 * t)

def larva_axis(t):
    """Its axis: the head is bowed a little toward the camera."""
    o = 0.06 * (lambda u: u * u * (3 - 2 * u))(np.clip((t - 0.55) / 0.45, 0, 1))
    return o * cos(AZC), o * sin(AZC), CB + CLEN * t

def larva_relief(a, t):
    """Relief of the curled larva at the azimuth a from its belly and t along it, about -1..1: back plates that
    overlap like shingles, a keel down the back, a ringed belly with three pairs of folded legs, and on the bowed
    head two bulging eyes over the mandibles. Works on floats and arrays."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    sm = lambda e0, e1, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = (a + pi) % (2 * pi) - pi
    front = sm(1.5, 0.8, np.abs(a))
    plate = ((6 * t + 0.10 * np.cos(a)) % 1.0) ** 0.6 - 0.5
    h = 0.9 * plate * (1 - 0.6 * front) * sm(0.93, 0.80, t)
    h = h + 0.45 * G(np.abs(a) - pi, 0.22)
    h = h + 0.35 * front * np.sin(2 * pi * 9 * t) * sm(0.74, 0.66, t)
    for s in (1, -1):
        h = h + 0.55 * G(a - s * 0.50, 0.15) * (0.5 + 0.5 * np.sin(2 * pi * 4.5 * t + 1)) * sm(0.26, 0.34, t) * sm(0.74, 0.66, t)
        h = h + 0.85 * G(a - s * 0.55, 0.24) * G(t - 0.86, 0.055)
        h = h + 0.45 * G(a - s * 0.17, 0.10) * G(t - 0.765, 0.035)
    return h

def build_larva(b):
    """The Spore Matriarch's larva curled in the bud (colours: larva_rgb, bud_rgb per texel), a collar of amber sacs
    where it will emerge, two folded wing buds on its flanks, and slime threads to the four petals that stretch
    when the bud bursts."""
    k = 22
    ts = [i / (k - 1) for i in range(k)]
    fcol = mix(SLIME_D, PL_G, 0.5)
    # the tube's ring angle th runs from +Y toward +X: azimuth = pi/2 - th
    b.tube([V(larva_axis(t)) for t in ts], [float(larva_r(t)) for t in ts], 'core', fcol, n=24, up=(1, 0, 0), mat=CORE,
           capk=0.5, mod=lambda t, th: 1 + 0.10 * float(larva_relief(pi / 2 - th - AZC, t)))
    def on(t, az, lift=0.0):
        ax = larva_axis(t)
        r = float(larva_r(t)) + lift
        return V((ax[0] + r * cos(az), ax[1] + r * sin(az), ax[2]))
    for i in range(7):                                   # amber sacs
        az = AZC + d(25 + i * 51)
        p = on(0.40 + 0.04 * (i % 2), az, -0.01)
        sac(b, p, V((cos(az), sin(az), 0.25)).normalized(), 0.055 + 0.015 * (i % 3), 'core')
    for s in (1, -1):                                    # wing buds, folded down the flanks
        az = lambda t: AZC + s * (1.75 + 0.35 * t)
        pts = [on(t, az(t), 0.022) for t in (0.80, 0.68, 0.56, 0.44, 0.32, 0.22)]
        nrm = V((cos(az(0.5)), sin(az(0.5)), 0))
        b.tube(pts, [(0.03, 0.02), (0.085, 0.022), (0.11, 0.022), (0.10, 0.02), (0.07, 0.018), (0.02, 0.012)], 'core',
               mix(WG, WY, 0.4), n=8, k=9, up=nrm, mat=BUD, capk=1.5)
    for name, azd in (('lid0.L', 45), ('lid1.L', 135), ('lid0.R', -45), ('lid1.R', -135)):      # slime threads
        az = d(azd)
        p0, p1 = on(0.70, az, -0.02), surf(2.62, az, 0.04)[0]
        b.tube([p0, p0.lerp(p1, 0.5), p1], [0.034, 0.008, 0.026],
               (lambda name: lambda t, co: [('core', 1 - ss(0.1, 0.9, t)), (name, ss(0.1, 0.9, t))])(name),
               SLIME, n=5, k=6, mat=CORE, caps=(False, False))

# ------------------------------------------------------------------ the inside, painted per texel into the atlas
# The game keeps of a material only the atlas colour and one emission strength, so hollows, veins and wet highlights
# of the parts the Hatch clip bares are written into the atlas here (the idea of twin_soul_avatar's energy_texels).
def _noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    G = np.random.RandomState(seed).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    Q = P * freq + 100.0
    i = np.floor(Q).astype(int)
    f = Q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * G[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out

def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def _lerp(a, b, f):
    return a + (np.array(b, np.float32) - a) * np.asarray(f, np.float32)[:, None]

def _larva(P):
    """(azimuth from the belly, t along the larva) of rest-pose points."""
    t = np.clip((P[:, 2] - CB) / CLEN, 0, 1)
    ax = larva_axis(t)
    return (np.arctan2(P[:, 1] - ax[1], P[:, 0] - ax[0]) - AZC + pi) % (2 * pi) - pi, t

def larva_rgb(P):
    """Linear colour of the larva at the rest-pose points P (n, 3): dark green back plates with teal and plum
    patches, lime slime glowing under each overlap, a pale ringed belly, brown folded legs, amber speckles on the
    flanks, lime veins, a highlight on every upper slope, two bright lime eyes in dark rings."""
    a, t = _larva(P)
    ax = larva_axis(t)
    thread = _sm(1.25, 1.45, np.hypot(P[:, 0] - ax[0], P[:, 1] - ax[1]) / (larva_r(t) + 0.02))
    h = larva_relief(a, t)
    lit = np.clip((h - larva_relief(a, t + 0.035)) * 1.6, 0, 1)
    shd = np.clip((h - larva_relief(a, t - 0.035)) * 1.6, 0, 1)
    front = _sm(1.5, 0.8, np.abs(a))
    belly = front * _sm(0.78, 0.68, t)
    c = _lerp(np.tile(np.array(PL_DK, np.float32), (len(P), 1)), PL_G, _sm(-0.4, 0.3, h))
    c = _lerp(c, PL_T, 0.6 * _sm(0.0, 0.4, _noise(P, 1, 3.0)))
    c = _lerp(c, PL_P, 0.5 * _sm(0.1, 0.5, _noise(P, 2, 2.4)) * (1 - belly))
    c = _lerp(c, L(0.66, 0.74, 0.30), 0.8 * belly)
    c = _lerp(c, L(0.36, 0.42, 0.14), 0.6 * belly * _sm(0.2, -0.6, np.sin(2 * pi * 9 * t)))
    f = (6 * t + 0.10 * np.cos(a)) % 1.0
    c = _lerp(c, PL_RIM, 0.6 * _sm(0.80, 0.97, f) * (1 - belly))                     # the rim of each plate
    c = _lerp(c, CRACK, 0.85 * _sm(0.12, 0.0, f) * (1 - 0.7 * belly) * _sm(0.93, 0.85, t))
    for s in (1, -1):                                                                 # legs
        leg = np.exp(-((a - s * 0.50) / 0.15) ** 2) * _sm(0.26, 0.34, t) * _sm(0.74, 0.66, t)
        c = _lerp(c, VINE, 0.8 * leg * _sm(-0.2, 0.5, np.sin(2 * pi * 4.5 * t + 1)))
    warp = np.stack([_noise(P, 3 + k, 9.0) for k in range(3)], 1) * 0.04
    c = _lerp(c, CRACK, 0.45 * np.exp(-(_noise(P + warp, 6, 7.0) / 0.04) ** 2) * (1 - belly))
    n = _noise(P, 7, 9.0) * _sm(0.5, 1.2, np.abs(a)) * _sm(2.6, 1.9, np.abs(a))
    c = _lerp(c, AMB, 0.9 * _sm(0.22, 0.30, n))
    c = _lerp(c, AMB_L, 0.8 * _sm(0.33, 0.42, n))
    c = _lerp(c, mix(PL_DK, (0, 0, 0), 0.5), 0.7 * shd)
    c = _lerp(c, PL_HI, 0.55 * lit + 0.3 * lit * np.exp(-(_noise(P, 8, 18.0) / 0.12) ** 2))
    for s in (1, -1):                                                                 # eyes
        e = np.hypot((a - s * 0.55) / 0.26, (t - 0.86) / 0.060)
        c = _lerp(c, mix(PL_DK, (0, 0, 0), 0.6), _sm(1.15, 0.85, e))
        c = _lerp(c, SLIME, _sm(0.85, 0.65, e))
        c = _lerp(c, SLIME_L, _sm(0.55, 0.15, np.hypot((a - s * 0.50) / 0.26, (t - 0.875) / 0.060)))
    c = c * (0.45 + 0.55 * _sm(0.10, 0.45, t))[:, None]                               # its foot is deep in the pod
    c = np.clip(c, 0, 1) ** 1.1
    return _lerp(c, mix(SLIME_D, SLIME, 0.6), thread)

def bud_rgb(P):
    """Linear colour of the folded wing buds: wing green with an amber middle, crumpled, with brown veins."""
    a, t = _larva(P)
    c = _lerp(np.tile(np.array(WG, np.float32), (len(P), 1)), WG_T, _sm(0.6, 0.25, t))
    c = _lerp(c, WY, 0.8 * _sm(0.25, 0.45, t) * _sm(0.78, 0.55, t) * _sm(-0.2, 0.3, _noise(P, 31, 5.0)))
    c = _lerp(c, PL_DK, 0.5 * _sm(0.0, 0.4, _noise(P, 32, 11.0)))                     # crumples
    c = _lerp(c, VEIN, 0.8 * np.exp(-(_noise(P, 33, 9.0) / 0.05) ** 2))
    return _lerp(c, WCELL, 0.35 * _sm(0.1, 0.4, _noise(P, 34, 16.0)))

def petal_inside(P, N):
    """(mask, colours) for the chitin texels: the inner faces of the four petals, which no paint view sees, are a
    dark wet green with lime veins, pale slime strands and a darker hinge."""
    r = np.hypot(P[:, 0], P[:, 1])
    # an inner face looks toward the axis and down; near the crown the outer faces look up and must keep their paint
    inward = (P[:, 0] * N[:, 0] + P[:, 1] * N[:, 1]) / np.maximum(r, 1e-4) + 0.6 * N[:, 2]
    mask = (P[:, 2] > surf(PLID, 0.0)[0].z - 0.04) & (inward < -0.25)
    c = _lerp(np.tile(np.array(L(0.07, 0.24, 0.10), np.float32), (len(P), 1)), L(0.24, 0.55, 0.16), _sm(-0.2, 0.4, _noise(P, 41, 4.0)))
    c = _lerp(c, L(0.04, 0.12, 0.07), 0.6 * _sm(0.05, 0.4, _noise(P, 42, 7.0)))
    warp = np.stack([_noise(P, 43 + k, 7.0) for k in range(3)], 1) * 0.05
    c = _lerp(c, CRACK, 0.8 * np.exp(-(_noise(P + warp, 46, 6.0) / 0.045) ** 2))
    c = _lerp(c, SLIME_L, 0.55 * np.exp(-(_noise(P - warp, 47, 3.5) / 0.03) ** 2))
    c = _lerp(c, L(0.03, 0.10, 0.05), 0.6 * _sm(CZ + 0.80, CZ + 0.58, P[:, 2]))
    # the petals' edges and tips show in the gaps of the closed bud: they keep the glow they had
    az = np.arctan2(P[:, 1], P[:, 0])
    off = np.abs((az - pi / 4 + pi / 4) % (pi / 2) - pi / 4)
    return mask, _lerp(c, CRACK, np.maximum(_sm(d(22), d(34), off), _sm(0.30, 0.16, np.hypot(P[:, 0] / RX, P[:, 1] / RY))))

INSIDE = {CORE: larva_rgb, BUD: bud_rgb}
def cap_inside(P, N):
    """(mask, colours) for the slime texels: the pod's top under the petals, bared when the bud opens, is a torn
    wet membrane: dark green folds running to the hole the larva leaves, lime veins, pale bubbles."""
    r = np.hypot(P[:, 0] / RX, P[:, 1] / RY)
    az = np.arctan2(P[:, 1], P[:, 0])
    # only under the petals: along the four seams between them the closed bud shows this surface, and keeps its paint
    off = np.abs((az - pi / 4 + pi / 4) % (pi / 2) - pi / 4)          # angle from the middle of the nearest petal
    mask = (P[:, 2] > surf(PLID + 0.06, 0.0)[0].z) & (off < d(29)) & (r > 0.30)
    fold = np.sin(az * 9 + 2.5 * _noise(P, 51, 3.0) + 6 * r)
    c = _lerp(np.tile(np.array(L(0.05, 0.20, 0.06), np.float32), (len(P), 1)), L(0.22, 0.58, 0.12), _sm(-0.6, 0.7, fold))
    c = _lerp(c, L(0.55, 0.90, 0.30), 0.5 * _sm(0.75, 1.0, fold))
    c = _lerp(c, PL_P, 0.35 * _sm(0.1, 0.5, _noise(P, 52, 3.0)))
    warp = np.stack([_noise(P, 53 + k, 8.0) for k in range(3)], 1) * 0.04
    c = _lerp(c, CRACK, 0.7 * np.exp(-(_noise(P + warp, 56, 7.0) / 0.04) ** 2))
    n = _noise(P, 57, 13.0)
    c = _lerp(c, L(0.04, 0.14, 0.05), 0.7 * _sm(0.24, 0.31, n))                       # bubbles: dark ring,
    c = _lerp(c, SLIME_L, 0.6 * _sm(0.34, 0.42, n))                                   # pale drop
    return mask, _lerp(c, mix(SLIME_D, SLIME, 0.6), np.maximum(_sm(d(16), d(29), off), _sm(0.48, 0.30, r)))

INSIDE_N = {CHITIN: petal_inside, GLOW: cap_inside}

def inside_texels(ob, R=2048):
    """Repaints the atlas texels of the INSIDE materials from their rest position."""
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8)
    for t in range(T):          # the kit's rasterisation (bake_atlas), so the texels are the same ones
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W_ = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W_ @ co[tv[t]]
        nor[ys, xs] = W_ @ cn[tl[t]]
        mat[ys, xs] = tm[t]
    path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
    out = ((np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    n = 0
    for mi, fn in INSIDE.items():
        sel = mat == mi
        out[sel] = np.clip(fn(pos[sel]), 0, 1)
        n += int(sel.sum())
    for mi, fn in INSIDE_N.items():      # hidden faces of a painted material: fn gives (mask, colours)
        ys, xs = np.nonzero(mat == mi)
        m, rgb = fn(pos[ys, xs], nor[ys, xs])
        out[ys[m], xs[m]] = np.clip(rgb[m], 0, 1)
        n += int(m.sum())
    filled = mat >= 0
    for _ in range(8):          # grow the islands into the empty texels around them, as the kit does
        f = filled.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(path)
    print('PAINT inside: %d texels' % n, flush=True)

_bake_atlas, _use_atlas = unitkit.bake_atlas, unitkit.use_atlas
def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    inside_texels(ob, R)
def use_atlas(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the inside texels again, without a new projection
        inside_texels(ob)
    _use_atlas(ob)
unitkit.bake_atlas, unitkit.use_atlas = bake_atlas, use_atlas

def build_bud(b):
    b.side = 1
    bone('core', (0, 0, CZ + 0.05), (0, 0, CZ + 0.55), 'pod')
    build_larva(b)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        for j, azd in enumerate((45, 135)):
            name = 'lid%d%s' % (j, sfx)
            az = d(azd)
            bone(name, surf(PLID, az)[0], surf(2.95, az)[0], 'pod', s)
            LIDS.append((name, azd * s))
            phis = [PLID - 0.06 + (PTOP - PLID + 0.06) * k / 7 for k in range(8)]
            pts = [surf(p, az, 0.085 + 0.03 * (p - PLID))[0] for p in phis]
            rad = []
            for k, p in enumerate(phis):
                r = 0.5 * (RX + RY) * prof(p)[0] * sin(d(44))
                rad.append((r * (0.80 if k == 0 else 1.0), 0.026 + 0.018 * sin(pi * k / 7)))
            base = (PL_G, PL_T)[j]

            def col(t, th, co, base=base, j=j):
                sn = sin(th)
                c = mix(PL_DK, base, ss(-0.3, 0.5, sn))
                c = mix(c, PL_P, 0.45 * ss(0.5, 1.0, t))
                c = mix(c, PL_DK, 0.30 * ss(0.5, 1.0, abs(sin(7 * cos(th) + 9 * t + j))))
                c = mix(c, PL_HI, 0.55 * ss(0.3, 1.0, sn) * ss(0.75, 0.2, abs(cos(th) - 0.25)) * ss(0.05, 0.4, t))
                c = mix(c, PL_RIM, 0.8 * ss(0.80, 0.97, abs(cos(th))))
                return mix(c, CRACK, 0.9 * ss(0.2, -0.5, sn))      # the inner face glows
            b.tube(pts, rad, name, col, up=surf(2.65, az)[1], n=14, e=2.6, bend=-0.40, capk=0.6, mat=CHITIN)
    b.side = 1

# ------------------------------------------------------------------ pustules, slime, vines
SPOTS = ((2.08, 22, 0.085), (1.72, -38, 0.05), (1.30, 62, 0.055), (0.92, -28, 0.085), (1.45, -84, 0.055),
         (0.50, 12, 0.07), (1.60, 150, 0.065), (1.00, -150, 0.07), (1.15, 110, 0.05))
DRIPS = ((1.90, 22, 0.20), (1.52, -20, 0.26), (1.62, 44, 0.16), (1.10, 5, 0.30), (1.02, 30, 0.20), (0.82, -28, 0.30),
         (0.42, 12, 0.34), (0.36, -40, 0.22), (1.20, 95, 0.22), (1.30, -100, 0.26),
         (0.80, 150, 0.24), (1.20, -160, 0.20))

def build_goo(b):
    b.side = 1
    for phi, az, r in SPOTS:
        p, n = surf(phi, d(az), 0.085)
        pc = p + n * r * 0.12
        b.spot(p, n, r, 'pod', ring=SLIME_RING, mat=EYE,
               color=lambda t, th, co, pc=pc, r=r: mix(mix(SLIME_L, SLIME, ss(0.15, 0.6, (V(co) - pc).length / r)),
                                                        SLIME_D, ss(0.6, 1.0, (V(co) - pc).length / r)))
    for i, (phi, az, ln) in enumerate(DRIPS):
        pts = [surf(phi, d(az), 0.085)[0]]
        for j in (1, 2, 3):
            pj = phi - ln * j / 3
            pts.append(surf(pj, d(az), 0.085)[0] if pj >= 1.3 else pts[-1] - Z * ln / 3)
        b.tube(pts, [0.020, 0.012, 0.012, 0.028], 'pod', lambda t, th, co: mix(SLIME_D, SLIME, ss(0.0, 0.8, t)),
               n=6, k=6, mat=GLOW, capk=1.0,
               up=surf(phi, d(az))[1])

def vine(b, phi, az, offs, r, bone_='pod', leaf=None):
    """A tendril growing out of the egg at (phi, az degrees). offs: steps (outward, up, sideways); leaf: its length."""
    p, n = surf(phi, d(az), -0.02)
    nh = V((n.x, n.y, 0)).normalized()
    t = V((-nh.y, nh.x, 0))
    pts = [p]
    for o, u, s_ in offs:
        pts.append(pts[-1] + nh * o + Z * u + t * s_)
    k = len(pts)
    b.tube(pts, [r * (1 - 0.85 * i / (k - 1)) for i in range(k)], bone_,
           lambda t_, th, co: mix(VINE, VINE_G, ss(0.3, 1.0, t_)), n=5, k=k * 2, capk=1.5, mat=HORN)
    if leaf:
        q = pts[-2]
        b.leaf(q, q + (nh * 0.6 + t * 0.6 + Z * 0.5).normalized() * leaf, leaf * 0.32, bone_, nh, teeth=1, mat=WING)

def build_vines(b):
    b.side = 1
    # the curling one on the bud, toward the camera
    vine(b, 2.55, -52, ((0.08, 0.14, 0.0), (0.05, 0.16, 0.03), (0.07, 0.13, 0.05), (0.12, 0.05, 0.03),
                        (0.08, -0.07, 0.0), (-0.04, -0.08, -0.01), (-0.07, 0.0, -0.01), (-0.01, 0.05, 0.0)), 0.036,
         'lid0.R', leaf=0.20)
    vine(b, 2.50, 60, ((0.05, 0.12, 0.0), (0.02, 0.12, -0.04), (0.06, 0.08, -0.03)), 0.034, 'lid0.L', leaf=0.16)
    vine(b, 2.50, 150, ((0.07, 0.10, 0.0), (0.06, 0.12, 0.04), (0.02, 0.10, 0.03)), 0.034, 'lid1.L')
    for phi, az, sg, lf in ((1.05, -70, 1, 0.18), (1.0, 100, -1, 0.17), (0.62, 45, 1, None), (0.70, -125, -1, None),
                            (1.35, -128, 1, 0.16), (0.55, 165, 1, None)):
        vine(b, phi, az, ((0.10, -0.03, 0.03 * sg), (0.07, -0.10, 0.05 * sg), (0.03, -0.12, 0.0),
                          (0.06, -0.08, -0.04 * sg), (0.06, 0.02, -0.03 * sg), (0.0, 0.05, 0.0)), 0.028, leaf=lf)

# ------------------------------------------------------------------ wings
def wing(b, B, D, ln, a, bn, chord, flip):
    """A flat veined wing from B along D: green at the rim and tip, amber along its middle, brown veins."""
    nrm = chord.cross(D).normalized()
    side = D.cross(nrm)
    keys = [(0, 0.04), (0.22, 0.62 * a), (0.58, a), (0.86, 0.80 * a), (1, 0.20 * a)]
    half = lambda t: keyed([(k, (v, v)) for k, v in keys], t)[0]

    def col(t, th, co):
        u = cos(th) * flip
        c = mix(WG, WG_T, ss(0.4, 1.0, t))
        c = mix(c, WY, 0.85 * ss(0.75, 0.1, abs(u - 0.1)) * ss(0.04, 0.25, t) * ss(0.92, 0.5, t))
        c = mix(c, WCELL, 0.45 * ss(0.55, 1.0, sin(t * 17 + 2.5 * u) * sin(u * 5.5 + t * 3)))
        c = mix(c, VEIN, 0.75 * ss(0.84, 1.0, abs(cos(th))))
        return mix(VEIN, c, ss(0.0, 0.10, t))
    ts = [i / 13 for i in range(14)]
    b.tube([B + D * ln * t for t in ts], [(half(t), 0.008) for t in ts], bn, col, n=10, up=nrm, e=2.0, capk=3.0,
           mat=WING)
    pt = lambda t, u: B + D * ln * t + side * half(t) * u * flip
    for path, r in (([(0.0, 0.0), (0.3, 0.90), (0.62, 0.94), (0.97, 0.3)], 0.028),
                    ([(0.03, 0.0), (0.45, 0.28), (0.92, 0.45)], 0.014), ([(0.03, 0.0), (0.45, -0.18), (0.9, -0.3)], 0.014),
                    ([(0.03, 0.0), (0.35, -0.62), (0.72, -0.9)], 0.014), ([(0.5, 0.88), (0.56, 0.2), (0.6, -0.9)], 0.010),
                    ([(0.76, 0.85), (0.8, 0.3), (0.8, -0.8)], 0.010)):
        b.tube([pt(t, u) for t, u in path], [r, r * 0.8, r * 0.5] if len(path) == 3 else [r, r, r * 0.8, r * 0.4], bn,
               VEIN, n=5, k=6, up=nrm, mat=WING)
    return pt

DF, LF = V((-0.25, 0.86, 0.45)).normalized(), 1.60     # fore wing: direction and length
DH, LH = V((-0.10, 0.95, -0.25)).normalized(), 1.22    # hind wing

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    fw, hw = 'wingF' + sfx, 'wingH' + sfx
    WF = surf(1.86, d(93), -0.03)[0]
    WH = surf(1.52, d(96), -0.03)[0]
    out = V((-0.1, 1, 0)).normalized()
    BF, BH = WF + out * 0.13 + Z * 0.03, WH + out * 0.12
    bone(fw, BF, BF + DF * LF, 'pod', s)
    bone(hw, BH, BH + DH * LH, 'pod', s)
    for W, B_ in ((WF, BF), (WH, BH)):      # a woody knuckle carries each wing root
        b.tube([W - out * 0.05, W + out * 0.08, B_ + out * 0.03], [0.085, 0.06, 0.045], 'pod',
               lambda t, th, co: mix(VINE, PL_RIM, t), n=8, k=6, mat=HORN)
    pt = wing(b, BF, DF, LF, 0.36, fw, V((0.8, 0, -0.6)), -1)
    q = pt(0.30, 0.92)
    b.spine(q, q + (DF * 0.25 + Z * 0.20) * 0.5, 0.035, fw, c0=VEIN, c1=TAN)      # the thorn on its leading edge
    pt = wing(b, BH, DH, LH, 0.25, hw, V((0.8, 0, -0.6)), -1)
    q = pt(0.34, 0.92)
    b.spine(q, q + (DH * 0.25 + Z * 0.20) * 0.35, 0.028, hw, c0=VEIN, c1=TAN)

def build(b):
    build_egg(b)
    build_plates(b)
    build_sacs(b)
    build_bud(b)
    build_goo(b)
    build_vines(b)
    for s in (1, -1):
        build_wings(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NI, NH, BURST = 48, 24, 10

def tilt(azd, deg):
    """Rotation that tips a petal at the azimuth azd outward by deg."""
    a = d(azd)
    return Matrix.Rotation(d(deg), 4, V((-sin(a), cos(a), 0)))

def idle(f):
    """One slow breath per loop: the pod drifts up and down and sways, swells and sinks, the petals of the bud part
    a little one after the other so the glow between them pulses, the core beats twice, the wings stroke slowly."""
    w = 2 * pi * (f % NI) / NI
    fk, scales = {'root': (I4,)}, {}
    fk['pod'] = (Ry(d(1.6) * sin(w + 0.8)) @ Rx(d(2.0) * sin(w)), (0, 0, 0.07 * sin(w) + 0.012 * sin(3 * w + 0.5)))
    scales['pod'] = 1 - 0.03 * sin(w + 0.6)
    for i, (name, azd) in enumerate(LIDS):
        bump = max(0.0, sin(w - i * pi / 2)) ** 2
        fk[name] = (tilt(azd, 5.0 * bump), (0, 0, 0.012 * bump))
    beat = max(0.0, sin(2 * w)) ** 3
    fk['core'] = (I4, (0, 0, 0.05 * beat))
    scales['core'] = 1 + 0.10 * beat
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wingF' + sfx] = (Rx(s * d(4 + 11 * sin(3 * w))),)
        fk['wingH' + sfx] = (Rx(s * d(-2 + 9 * sin(3 * w - 0.9))),)
    return fk, planted, scales

def hatch(f):
    """Frames 0-10 the pod heaves twice, squat and wide, shaking, with the petals straining apart; at 10 the bud
    bursts: the four petals snap outward and stay open, the glowing core shoots up through them, the wings are flung
    up and the pod recoils downward, then hangs open."""
    fk, scales = {'root': (I4,)}, {}
    heave = [(0, 0, 's'), (4, 0.6, 's'), (6, 0.35, 's'), (BURST, 1, 'i')]
    swell = curve(heave, f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 5, 0, 'o')], f)
    rec = curve([(BURST, 0, 's'), (BURST + 3, -0.16, 'o'), (BURST + 8, 0.03, 's'), (NH, 0.0, 's')], f)
    fk['pod'] = (Ry(d(2.2) * shake * sin(f * 2.6)) @ Rx(d(2.0) * shake * sin(f * 3.3 + 1)), (0, 0, 0.05 * pre + rec))
    scales['pod'] = 1 - 0.14 * curve(heave + [(BURST + 3, -0.7, 'o'), (BURST + 8, -0.2, 's'), (NH, -0.3, 's')], f)
    for i, (name, azd) in enumerate(LIDS):
        t0 = BURST + (0, 0.8, 0.4, 1.2)[i]
        end = (72, 64, 78, 60)[i]
        strain = 14 * swell + 3.0 * pre * sin(f * 2.9 + i)
        ang = curve([(t0, 14, 's'), (t0 + 3, end + 14, 'i'), (t0 + 6, end - 5, 'o'), (t0 + 9, end, 's')], f) if f > t0 else strain
        out = curve([(t0, 0, 's'), (t0 + 3, 0.10, 'o'), (NH, 0.08, 's')], f)
        a = d(azd)
        fk[name] = (tilt(azd, ang), (cos(a) * out, sin(a) * out, 0.03 * pre))
    rise = curve([(BURST - 1, 0, 's'), (BURST + 3, 1, 'o'), (BURST + 7, 0.78, 's'), (NH, 0.85, 's')], f)
    fk['core'] = (Rz(d(20) * shake * sin(f * 2.2)), (0, 0, 0.06 * pre + 0.55 * rise))
    scales['core'] = 1 + 0.12 * pre * (f <= BURST) + 0.75 * rise
    flare = curve([(0, 0, 's'), (BURST - 1, -8, 's'), (BURST + 3, 34, 'o'), (BURST + 7, 14, 's'), (BURST + 10, 22, 's'),
                   (NH, 18, 's')], f)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['wingF' + sfx] = (Rx(s * d(flare + 3 * pre * sin(f * 3.1))),)
        fk['wingH' + sfx] = (Rx(s * d(-0.8 * curve([(0, 0, 's'), (BURST, -6, 's'), (BURST + 4, 30, 'o'), (BURST + 8, 12, 's'),
                                                    (NH, 16, 's')], f) + 3 * pre * sin(f * 2.7 + 1))),)
    return fk, planted, scales

# ------------------------------------------------------------------ effect: the burst of green light from the bud
F0 = BURST + 1          # scene frame of the burst
TOP = V((0, 0, CZ + 0.75))
BEAM = (0.22, 1.0, 0.12)
HOT = (0.60, 1.0, 0.20)

def ray(i):
    """A ray shooting up and out of the opening bud."""
    a = d(i * 45 + 20)
    up = 0.9 if i % 2 else 0.45
    dirv = V((cos(a), sin(a), up)).normalized()
    def seg(f):
        u = max(0.0, (f - F0) / 3.0)
        return TOP + dirv * (0.1 + 0.5 * u), TOP + dirv * (0.25 + 1.25 * u ** 0.7)
    return dict(seg=seg, window=(F0, F0 + 3.0), reach=0.9, sparks=0.10, fade=4.0, color=HOT, spark_size=1.4)

def ring(i, f0, z, rmax, life, n=16):
    """One arc of a ring of light spreading from the bud."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.25 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = d(i * 360 / n - 180 / n - 0.4), d(i * 360 / n + 180 / n + 0.4)
        zz = z + 0.25 * u
        return V((cos(a0) * r, sin(a0) * r, zz)), V((cos(a1) * r, sin(a1) * r, zz))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.20, fade=2.2)

def mote(i):
    """Spores thrown up from the bud, hanging in the air."""
    a = d(i * 67 + 10)
    r = 0.3 + 0.5 * ((i * 37) % 10) / 10
    f0 = F0 + 0.5 + (i % 4)
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = TOP + V((cos(a) * r * u, sin(a) * r * u, 0.2 + 1.0 * u - 0.5 * u * u))
        return p - Z * 0.05, p + Z * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0)

FX = dict(clip='Hatch', color=BEAM,
          trails=[ray(i) for i in range(8)] + [ring(i, F0, CZ + 0.55, 1.5, 6.0) for i in range(16)]
          + [ring(i, F0 + 4, CZ + 0.65, 1.0, 5.0) for i in range(16)] + [mote(i) for i in range(8)])

def green_bloom(path):
    """The kit's bloom at 60 %, limited to green-dominant pixels: the stock one also blooms the painted amber sacs and
    the pale tip of the core and washes them out to yellow-white in the Hatch clip."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.3), (16, 0.36), (40, 0.3)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

UNIT = dict(
    slug='brood_lord_cocoon',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/brood_lord_cocoon_idle.png',
    describe='a floating upright egg-shaped cocoon of overlapping dark green chitin plates laid in a spiral, with a spiral band of glossy amber sacs between the plates, glowing green pustules, green slime dripping from the cracks, brown vines with small leaves curling out of it, and two pairs of green translucent veined insect wings with amber centres on its flanks',
    paint_style='dark iridescent green, teal and plum chitin plates with brown rims, glossy translucent amber-orange sacs with bright highlights, glowing lime-green pustules and dripping slime, brown woody vines with green leaves, translucent green wings with amber centres and brown veins.',
    build=build,
    materials=MATS,
    limb_bones=('wing',),
    legs=[],
    frame=((0, 0, 1.68), 2.7),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch)},
    fx=FX,
)
if __name__ == '__main__':
    run(UNIT, __file__)
