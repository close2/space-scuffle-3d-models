"""Cloaked Abductor (cosmic_enclave, slug shadow_visitor): a tall slender alien in silver and violet plate armour
with a backswept helmet, a sheer scarf and cape, digitigrade clawed feet and a curved violet crystal sabre in its
right hand. Run: ../kit/unit.sh shadow_visitor stills clip=Walk clip=Attack"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *

# ------------------------------------------------------------------ a fifth paint view: the back (cape)
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    f = VIEWS['front']
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back')
    _write_jobs(unit)
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face and eyes are NOT visible; we see the back of the long helmeted head, the sheer sparkling cape hanging down the back, the backs of the arms and legs and the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.80, 0.82, 0.87); SILVER_D = L(0.56, 0.58, 0.66); SILVER_L = L(0.93, 0.94, 0.97)
VIO = L(0.56, 0.38, 0.74); VIO_D = L(0.36, 0.25, 0.52)
SKIN_B = L(0.56, 0.74, 0.88); SKIN_P = L(0.74, 0.62, 0.92); SKIN_D = L(0.42, 0.44, 0.66); SKIN_L = L(0.80, 0.90, 0.96)
CLOTH = L(0.80, 0.76, 0.96); CLOTH_B = L(0.72, 0.88, 0.98); CLOTH_L = L(0.93, 0.92, 1.0)
GEM = L(0.72, 0.36, 1.0); GEM_L = L(0.90, 0.70, 1.0)
CLAW = L(0.62, 0.62, 0.70)
BLADE = (0.34, 0.09, 1.0); CORE = (0.62, 0.36, 1.0); EYE = (0.62, 0.12, 1.0)   # linear; the keyframe's blade and eyes
ARM, SKINM, CLOTHM, GEMM, BLADEM, EYEM, COREM = range(7)
MATS = [
    dict(name='Armour', rough=0.32, coat=0.5, metallic=0.25),
    dict(name='Skin', rough=0.28, coat=0.8),
    dict(name='Cloth', rough=0.55, coat=0.1, emit=0.25),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.9),
    dict(name='Blade', color=BLADE, emit=2.4, rough=0.3),
    dict(name='Eye', color=EYE, emit=3.0, rough=0.2),
    dict(name='BladeCore', color=CORE, emit=2.6, rough=0.3),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

def skin(t, th, co):
    """Pearly skin: blue and lilac drifting over the body."""
    f = 0.5 + 0.5 * sin(co.z * 9.0 + co.x * 6.0 + 2.0 * th)
    return mix(mix(SKIN_B, SKIN_P, f), SKIN_D, 0.35 * ss(0.2, -0.8, sin(th)))

def plate(b, pts, radii, bone, c=SILVER, r=VIO, up=X, bend=-0.25, e0=0.72, **kw):
    """An armour plate: a flat tube whose edges carry the trim colour, also toward both ends."""
    def col(t, th, co):
        return mix(c, r, max(ss(e0, 0.95, abs(cos(th))), ss(0.14, 0.03, t), ss(0.86, 0.97, t)))
    b.tube(pts, radii, bone, col, up=up, bend=bend, **dict(dict(k=10, n=14, e=3.0, capk=0.5), **kw))

def gem(b, c, normal, along, w, h, bone, depth=None):
    """A faceted crystal in a violet setting, lying on a surface: `along` is its long axis."""
    c, normal, along = V(c), V(normal).normalized(), V(along).normalized()
    depth = depth or w * 0.55
    b.tube([c - along * h * 1.25, c, c + along * h * 1.25], [(0.003, 0.003), (w * 1.3, depth * 0.45), (0.003, 0.003)],
           bone, VIO_D, up=normal, e=1.1, n=8, caps=(False, False))
    b.tube([c - along * h, c - along * h * 0.1, c + along * h], [(0.002, 0.002), (w, depth), (0.002, 0.002)], bone,
           lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th)) * (1 - abs(2 * t - 1))),
           up=normal, e=1.15, n=8, caps=(False, False), mat=GEMM)

# ------------------------------------------------------------------ torso
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.28), (0, 0, 1.42), 'root')
    bone('spine', (0, 0, 1.42), (0, 0, 1.64), 'pelvis')
    bone('chest', (0, 0, 1.64), (0, 0, 2.04), 'spine')
    bone('neck', (0.02, 0, 2.04), (0.06, 0, 2.20), 'chest')
    bone('head', (0.06, 0, 2.20), (-0.10, 0, 2.70), 'neck')
    # pelvis: skin with a silver belt
    b.tube([(0, 0, 1.13), (0, 0, 1.21), (0, 0, 1.31), (0, 0, 1.41)],
           [(0.07, 0.08), (0.185, 0.13), (0.20, 0.14), (0.145, 0.105)], 'pelvis', skin, up=X, k=10, n=18, e=2.4, mat=SKINM)
    b.tube([(0, 0, 1.30), (0, 0, 1.38)], [(0.212, 0.15), (0.175, 0.125)], 'pelvis',
           lambda t, th, co: mix(VIO, SILVER, ss(0.15, 0.5, t) * ss(0.95, 0.7, t)), up=X, k=5, n=18, e=2.5)
    # codpiece with its crystal, seat plate behind
    plate(b, [(0.125, 0, 1.38), (0.145, 0, 1.26), (0.09, 0, 1.12)], [(0.13, 0.03), (0.10, 0.035), (0.03, 0.03)], 'pelvis')
    gem(b, (0.178, 0, 1.285), (1, 0, 0.1), Z, 0.04, 0.065, 'pelvis')
    plate(b, [(-0.115, 0, 1.38), (-0.14, 0, 1.26), (-0.09, 0, 1.13)], [(0.14, 0.03), (0.12, 0.035), (0.035, 0.03)],
          'pelvis', up=-X)
    # bare waist with a hint of muscle
    b.tube([(0, 0, 1.37), (0, 0, 1.46), (0, 0, 1.56), (0, 0, 1.67)],
           [(0.14, 0.10), (0.118, 0.088), (0.14, 0.105), (0.19, 0.135)], 'spine', skin, up=X, k=14, n=18, e=2.3, mat=SKINM,
           mod=lambda t, th: 1 + 0.035 * ss(0.3, 0.9, sin(th)) * abs(sin(t * pi * 3)) * abs(cos(th * 2)))
    # chest: banded ribs below, a breastplate above
    def ccol(t, th, co):
        band = mix(SILVER, VIO, sin(t * pi * 5.5) ** 8 * ss(0.62, 0.3, t))
        return mix(band, SILVER_D, 0.4 * ss(0.0, -0.8, sin(th)))
    b.tube([(0, 0, 1.62), (0, 0, 1.72), (0, 0, 1.85), (0, 0, 1.97), (0, 0, 2.06)],
           [(0.18, 0.13), (0.235, 0.165), (0.275, 0.185), (0.25, 0.165), (0.13, 0.11)], 'chest', ccol, up=X, k=16, n=22, e=2.6,
           mod=lambda t, th: 1 + 0.03 * (1 - sin(t * pi * 5.5) ** 8) * ss(0.62, 0.4, t))
    plate(b, [(0.15, 0, 1.76), (0.20, 0, 1.86), (0.205, 0, 1.95), (0.14, 0, 2.04)],
          [(0.12, 0.03), (0.21, 0.035), (0.225, 0.035), (0.13, 0.03)], 'chest', k=12, n=18, bend=-0.3)
    # V-shaped sternum plate with the chest crystal
    plate(b, [(0.245, 0, 1.90), (0.225, 0, 1.80), (0.17, 0, 1.68)], [(0.10, 0.02), (0.075, 0.025), (0.02, 0.02)],
          'chest', c=SILVER_L, k=7, n=10)
    gem(b, (0.262, 0, 1.83), (1, 0, 0.15), Z, 0.04, 0.07, 'chest')
    plate(b, [(-0.13, 0, 1.70), (-0.185, 0, 1.84), (-0.19, 0, 1.95), (-0.13, 0, 2.05)],
          [(0.11, 0.03), (0.20, 0.035), (0.22, 0.035), (0.13, 0.03)], 'chest', up=-X, k=12, n=18, bend=-0.3)
    # neck and gorget ring
    b.tube([(0.0, 0, 2.02), (0.03, 0, 2.12), (0.07, 0, 2.24)], [(0.065, 0.07), (0.055, 0.06), (0.055, 0.06)], 'neck',
           skin, up=X, k=8, n=10, mat=SKINM)
    b.tube([(0.0, 0, 2.03), (0.0, 0, 2.085)], [(0.115, 0.11), (0.095, 0.09)], 'chest',
           lambda t, th, co: mix(SILVER, VIO, ss(0.6, 0.9, t)), up=X, k=4, n=16, e=2.2, capk=-0.3)

def build_scarf(b):
    """A sheer scarf wound twice around the neck and shoulders, lower in front."""
    b.side = 1

    def ccol(t, th, co):
        return mix(mix(CLOTH, CLOTH_B, 0.5 + 0.5 * sin(t * 23 + th)), CLOTH_L, ss(0.3, 1.0, sin(th)) * 0.7)
    for rx, ry, z0, dz, r, ph in ((0.215, 0.255, 2.03, 0.075, 0.062, 0.0), (0.245, 0.30, 1.955, 0.10, 0.07, 0.6)):
        pts = []
        for i in range(17):
            a = 2 * pi * i / 16 + ph
            pts.append((cos(a) * rx - 0.02, sin(a) * ry, z0 - dz * cos(a) + 0.012 * sin(3 * a)))
        b.tube(pts, [(r * (1 + 0.15 * sin(i * 2.4)), r * 0.72) for i in range(17)], 'chest', ccol, up=Z, n=10, mat=CLOTHM,
               caps=(False, False), mod=lambda t, th: 1 + 0.10 * sin(th * 3 + t * 30))
    # the loose end hangs over the chest toward the right hip, as in the keyframe
    b.tube([(0.235, -0.06, 1.93), (0.26, -0.10, 1.84), (0.25, -0.15, 1.74)], [(0.07, 0.02), (0.06, 0.018), (0.012, 0.008)],
           'chest', ccol, up=X, k=8, n=10, mat=CLOTHM, bend=-0.2)

CAPE = ['chest', 'cape1', 'cape2', 'cape3']

def cape_w(t, co):
    x = max(0.0, (t - 0.10) / 0.90) * 3
    i = min(int(x), 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    return [(CAPE[i], 1 - f), (CAPE[i + 1], f)]

def build_cape(b):
    """Two overlapping sheer panels down the back, each ending in a point; smooth weights along three bones."""
    bone('cape1', (-0.20, 0, 1.95), (-0.28, 0, 1.55), 'chest')
    bone('cape2', (-0.28, 0, 1.55), (-0.37, 0, 1.15), 'cape1')
    bone('cape3', (-0.37, 0, 1.15), (-0.45, 0, 0.62), 'cape2')

    def ccol(t, th, co):
        c = mix(CLOTH, CLOTH_B, ss(0.3, 1.0, t) * (0.5 + 0.5 * sin(co.y * 14)))
        return mix(c, CLOTH_L, max(ss(0.85, 1.0, abs(cos(th))), ss(0.9, 1.0, t)))
    for s in (1, -1):
        b.side = s
        b.tube([(-0.17, 0.15, 2.02), (-0.24, 0.21, 1.80), (-0.29, 0.25, 1.50), (-0.35, 0.29, 1.15), (-0.41, 0.33, 0.85),
                (-0.45, 0.40, 0.58)],
               [(0.17, 0.012), (0.29, 0.012), (0.33, 0.012), (0.36, 0.012), (0.27, 0.010), (0.012, 0.006)], cape_w, ccol,
               up=(-1, 0, -0.15), k=22, n=14, e=2.6, bend=-0.22, mat=CLOTHM, capk=1.0,
               mod=lambda t, th: 1 + 0.05 * t * sin(th * 5))
    b.side = 1

# ------------------------------------------------------------------ head
HEAD = [((0.165, 0, 2.07), (0.035, 0.04)), ((0.172, 0, 2.16), (0.11, 0.09)), ((0.14, 0, 2.28), (0.165, 0.135)),
        ((0.06, 0, 2.40), (0.17, 0.165)), ((-0.06, 0, 2.52), (0.17, 0.165)), ((-0.19, 0, 2.64), (0.145, 0.14)),
        ((-0.32, 0, 2.73), (0.10, 0.10)), ((-0.42, 0, 2.79), (0.04, 0.045))]
HUP = V((1, 0, 0.75)).normalized()

def build_head(b):
    b.side = 1

    def hcol(t, th, co):
        # silver mask in front, pearly dome behind and at the sides
        mask = ss(0.25, 0.6, sin(th)) * ss(0.75, 0.5, t)
        return mix(skin(t, th, co), mix(SILVER, SILVER_D, ss(0.3, 0.0, t)), max(mask, ss(0.2, 0.08, t)))
    b.tube([p for p, _ in HEAD], [r for _, r in HEAD], 'head', hcol, up=HUP, k=26, n=24, e=2.2, capk=0.4,
           mat=lambda t, th: ARM if (sin(th) > 0.42 and t < 0.62) or t < 0.14 else SKINM)
    # the raised centre plate of the helmet, from the brow over the crown
    plate(b, [(0.255, 0, 2.31), (0.225, 0, 2.44), (0.13, 0, 2.59), (-0.01, 0, 2.715), (-0.17, 0, 2.815)],
          [(0.06, 0.02), (0.10, 0.026), (0.115, 0.028), (0.09, 0.026), (0.02, 0.016)], 'head', c=SILVER_L, up=HUP,
          k=14, n=12, bend=-0.35)
    # nose plate down to the pointed chin
    plate(b, [(0.272, 0, 2.32), (0.272, 0, 2.21), (0.22, 0, 2.07)], [(0.05, 0.02), (0.055, 0.024), (0.02, 0.016)],
          'head', c=SILVER_L, up=X, k=8, n=10)
    for s in (1, -1):
        b.side = s
        # glowing slanted eyes
        nrm = V((0.93, 0.35, 0.12)).normalized()
        b.blob((0.250, 0.085, 2.275), V((-0.012, 0.048, 0.032)), 0.034, 0.014, 'head', EYE, up=nrm, n=10, k=8, mat=EYEM)
        b.blob((0.240, 0.087, 2.275), V((-0.015, 0.060, 0.040)), 0.048, 0.014, 'head', VIO_D, up=nrm, n=10, k=8)
        # cheek plate and the round ear boss
        plate(b, [(0.20, 0.11, 2.13), (0.17, 0.16, 2.23), (0.07, 0.185, 2.33)], [(0.035, 0.015), (0.055, 0.02), (0.04, 0.015)],
              'head', up=(0.5, 1, 0), k=8, n=10)
        b.blob((0.03, 0.185, 2.30), (0, 0.018, 0), 0.045, 0.045, 'head', lambda t, th, co: mix(VIO, SILVER, ss(0.35, 0.6, t)),
               up=X, n=12, k=6)
    b.side = 1

# ------------------------------------------------------------------ arms
SH, EL, WR = V((0, 0.40, 1.99)), V((-0.04, 0.50, 1.58)), V((0.04, 0.55, 1.19))
HN, FT = V((0.06, 0.555, 1.07)), V((0.085, 0.54, 0.88))
FD = (WR - EL).normalized()
OUT_ = V((0, 1, 0.14)).normalized()
# the sabre lies in the right fist: grip axis SD, the blade's flat in the plane of SD and SP
SD = V((0.80, 0.0, -0.60)).normalized()
SP = V((-0.60, 0.0, -0.80)).normalized()   # toward the cutting edge (down and back)
GRIP = HN + V((0.0, -0.02, 0.0))
GUARD = GRIP + SD * 0.10
TIP = GUARD + SD * 1.08 - SP * 0.17

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, ua, fa, ha, fi = (n + sfx for n in ('shoulder', 'uarm', 'farm', 'hand', 'fingers'))
    bone(sh, (0, 0.24, 2.00), (0, 0.40, 2.04), 'chest', s)
    bone(ua, SH, EL, sh, s); bone(fa, EL, WR, ua, s); bone(ha, WR, HN, fa, s); bone(fi, HN, FT, ha, s)
    # pauldron: a broad angular plate with a large crystal, a lame below it
    plate(b, [(0, 0.23, 2.13), (0, 0.38, 2.19), (0, 0.56, 2.12), (0, 0.65, 1.88)],
          [(0.15, 0.03), (0.23, 0.04), (0.25, 0.04), (0.12, 0.03)], sh, up=(0, 0.75, 0.66), bend=-0.42, k=14, n=20, e=3.2)
    plate(b, [(0, 0.53, 1.98), (0, 0.595, 1.87), (0, 0.585, 1.74)], [(0.15, 0.03), (0.15, 0.03), (0.07, 0.025)], sh,
          up=(0, 1, 0.1), bend=-0.36, k=8, n=16, c=SILVER_D)
    gem(b, (0.02, 0.555, 2.165), (0.0, 0.72, 0.69), (0, 0.69, -0.72), 0.085, 0.12, sh)
    b.blob(SH, (0, 0.03, -0.06), 0.09, 0.09, ua, skin, mat=SKINM, n=12)
    # upper arm: bare pearly skin
    b.seg(SH, EL, [(0, (0.075, 0.08)), (0.35, (0.082, 0.088)), (0.8, (0.064, 0.068)), (1, (0.056, 0.06))], 10, ua, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    b.blob(EL, (EL - SH).normalized() * 0.05, 0.062, 0.066, fa, skin, up=X, mat=SKINM)
    # forearm skin, then the big vambrace plate on its outside with a long crystal
    b.seg(EL, WR, [(0, (0.06, 0.064)), (0.2, (0.075, 0.08)), (0.8, (0.058, 0.062)), (1, (0.05, 0.054))], 10, fa, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    plate(b, [EL.lerp(WR, t) + OUT_ * o for t, o in ((-0.14, 0.05), (0.15, 0.075), (0.55, 0.07), (1.0, 0.045))],
          [(0.05, 0.03), (0.115, 0.045), (0.105, 0.04), (0.07, 0.03)], fa, up=OUT_, bend=-0.5, k=12, n=16, e=3.0)
    gem(b, EL.lerp(WR, 0.42) + OUT_ * 0.118, OUT_, FD, 0.045, 0.13, fa)
    b.tube([WR - FD * 0.05, WR + FD * 0.02], [(0.066, 0.07), (0.058, 0.062)], fa, VIO, up=X, k=4, n=12, e=2.4)
    # hand
    b.blob(WR.lerp(HN, 0.55), (HN - WR) * 0.75, 0.05, 0.03, ha, skin, up=Y, mat=SKINM, n=10)
    fcol = lambda t, th, co: mix(skin(t, th, co), CLAW, ss(0.72, 0.85, t))
    if s > 0:   # the free hand: three long clawed fingers and a thumb, slightly curled
        for dx, ln in ((-0.036, 0.19), (0.0, 0.215), (0.036, 0.195)):
            p = HN + X * dx
            b.tube([p - FD * 0.02, p + FD * ln * 0.45 + Y * 0.012, p + FD * ln * 0.8 - Y * 0.01, p + FD * ln - Y * 0.045],
                   [0.019, 0.017, 0.013, 0.003], fi, fcol, k=10, n=7, mat=SKINM, capk=1.0, up=Y)
        p = WR.lerp(HN, 0.3) + X * 0.045
        b.tube([p, p + V((0.04, -0.01, -0.06)), p + V((0.05, -0.04, -0.14))], [0.019, 0.016, 0.003], ha, fcol, k=8, n=7,
               mat=SKINM, capk=1.0, up=Y)
    else:       # the sword hand: fingers closed around the grip
        for d in (-0.045, 0.0, 0.045):
            p = GRIP + SD * d
            b.tube([p + Y * 0.035 - SP * 0.02, p + Y * 0.04 + SP * 0.03, p + Y * 0.0 + SP * 0.05, p - Y * 0.04 + SP * 0.025,
                    p - Y * 0.045 - SP * 0.015], [0.021, 0.021, 0.02, 0.018, 0.012], ha, skin, k=10, n=7, mat=SKINM, capk=0.8)
        p = GRIP + SD * 0.055
        b.tube([p + Y * 0.035 - SP * 0.035, p - SP * 0.05, p - Y * 0.04 - SP * 0.03], [0.02, 0.019, 0.012], ha, skin, k=7, n=7,
               mat=SKINM, capk=0.8)

def build_sword(b):
    """The Warp Blade: a broad curved crystal sabre, glowing violet, with a silver crossguard. Right hand only."""
    b.side = -1
    bone('sword', GUARD, TIP, 'hand.R', -1)
    # pommel crystal, wrapped grip, crossguard with a crystal on each face
    b.tube([GRIP - SD * 0.115, GRIP + SD * 0.09], [0.021, 0.021], 'sword',
           lambda t, th, co: mix(VIO_D, VIO, sin(t * pi * 7) ** 2), n=8, k=10)
    b.tube([GRIP - SD * 0.24, GRIP - SD * 0.17, GRIP - SD * 0.11], [(0.004, 0.004), (0.035, 0.05), (0.02, 0.024)], 'sword',
           SILVER, up=SP, n=8, e=1.3, k=7)
    gem(b, GRIP - SD * 0.175 + Y * 0.03, Y, SD, 0.022, 0.04, 'sword')
    gem(b, GRIP - SD * 0.175 - Y * 0.03, -Y, SD, 0.022, 0.04, 'sword')
    gc = lambda t, th, co: mix(SILVER_L, SILVER_D, abs(2 * t - 1) ** 2 * 0.6)
    b.tube([GUARD - SP * 0.21 + SD * 0.06, GUARD - SP * 0.10 - SD * 0.01, GUARD, GUARD + SP * 0.10 - SD * 0.01,
            GUARD + SP * 0.21 + SD * 0.06], [(0.012, 0.02), (0.03, 0.04), (0.038, 0.055), (0.03, 0.04), (0.012, 0.02)], 'sword',
           gc, up=SD, n=10, e=2.6, k=14, capk=1.5)
    gem(b, GUARD + Y * 0.036 + SD * 0.01, Y, SD, 0.03, 0.05, 'sword')
    gem(b, GUARD - Y * 0.036 + SD * 0.01, -Y, SD, 0.03, 0.05, 'sword')
    b.tube([GUARD + SD * 0.03, GUARD + SD * 0.20], [(0.022, 0.085), (0.018, 0.07)], 'sword', SILVER, up=SP, n=10, e=1.6, k=5)
    # the blade: belly toward SP, the tip sweeping up
    L_ = 1.08

    def bp(u, off=0.0):
        return GUARD + SD * (L_ * u) + SP * (0.11 * sin(pi * min(u * 1.25, 1.0)) ** 1.2 - 0.17 * u ** 2.2 + off)
    us = [0.06, 0.2, 0.4, 0.6, 0.78, 0.92, 1.0]
    b.tube([bp(u) for u in us], [(0.016, 0.085), (0.017, 0.10), (0.016, 0.115), (0.014, 0.11), (0.011, 0.085), (0.007, 0.045),
                                 (0.002, 0.004)], 'sword', BLADE, up=SP, k=20, n=10, e=1.15, capk=1.5, mat=BLADEM)
    b.tube([bp(u, -0.012) for u in us[:-1]], [(0.021, 0.04), (0.022, 0.05), (0.021, 0.055), (0.018, 0.05), (0.014, 0.035),
                                              (0.004, 0.006)], 'sword', CORE, up=SP, k=16, n=8, e=1.15, capk=1.5, mat=COREM)

# ------------------------------------------------------------------ legs (digitigrade: the heel never touches)
HIP, ANK = V((0, 0.19, 1.26)), V((-0.15, 0.27, 0.42))
L1, L2 = 0.52, 0.50
KNEE, _ = ik2(HIP, ANK, L1, L2, V((1, 0, 0)))
BALL = ANK + V((0.24, 0, -0.33))
TOE = ANK + V((0.44, 0, -0.38))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, shn, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KNEE, 'pelvis', s); bone(shn, KNEE, ANK, th_, s); bone(ft, ANK, TOE, shn, s)
    td, sd = (KNEE - HIP).normalized(), (ANK - KNEE).normalized()
    b.blob(HIP + V((0, 0.0, -0.02)), td * 0.07, 0.12, 0.125, th_, skin, up=X, mat=SKINM, n=14)
    b.seg(HIP, KNEE, [(0, (0.12, 0.135)), (0.3, (0.13, 0.15)), (0.85, (0.092, 0.10)), (1, (0.08, 0.086))], 12, th_, skin,
          up=X, n=16, e=2.2, mat=SKINM)
    # cuisse plate on the front outside with its crystal; tasset over the hip
    nrm = V((0.80, 0.60, 0)).normalized()
    plate(b, [HIP.lerp(KNEE, t) + nrm * o for t, o in ((0.02, 0.115), (0.4, 0.135), (0.92, 0.095))],
          [(0.10, 0.03), (0.13, 0.035), (0.065, 0.025)], th_, up=nrm, bend=-0.42, k=10, n=14)
    gem(b, HIP.lerp(KNEE, 0.40) + nrm * 0.172, nrm, td, 0.04, 0.085, th_)
    plate(b, [(0.0, 0.205, 1.38), (0.01, 0.275, 1.28), (0.01, 0.285, 1.15)], [(0.11, 0.025), (0.12, 0.03), (0.06, 0.022)],
          'pelvis', up=(0.1, 1, 0.2), bend=-0.3, k=8, n=14)
    # knee cap
    b.blob(KNEE, td * 0.05, 0.085, 0.09, shn, skin, up=X, mat=SKINM)
    plate(b, [KNEE + X * 0.07 + Z * 0.11, KNEE + X * 0.115, KNEE + X * 0.08 - Z * 0.11], [(0.05, 0.03), (0.085, 0.04), (0.045, 0.03)],
          shn, c=SILVER_L, bend=-0.4, k=8, n=12, e=3.4)
    # shin: skin behind, a greave in front
    b.seg(KNEE, ANK, [(0, (0.08, 0.088)), (0.25, (0.095, 0.11)), (0.8, (0.064, 0.07)), (1, (0.056, 0.06))], 12, shn, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    fr = (X - sd * X.dot(sd)).normalized()
    plate(b, [KNEE.lerp(ANK, t) + fr * o for t, o in ((0.08, 0.07), (0.4, 0.085), (0.97, 0.05))],
          [(0.08, 0.035), (0.11, 0.045), (0.075, 0.035)], shn, up=fr, bend=-0.55, k=10, n=14)
    b.tube([ANK - sd * 0.07, ANK + sd * 0.0], [(0.066, 0.07), (0.06, 0.064)], shn, VIO, up=X, k=4, n=12, e=2.4)
    # hock and the armoured metatarsus down to the ball of the foot
    b.blob(ANK, (0, 0, 0.03), 0.06, 0.065, ft, skin, up=X, mat=SKINM, n=10)
    md = (BALL - ANK).normalized()
    up_f = V((0.8, 0, 0.6))
    b.seg(ANK, BALL, [(0, (0.055, 0.06)), (0.5, (0.06, 0.065)), (1, (0.075, 0.06))], 8, ft,
          lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.2, -0.6, sin(th))), VIO, max(ss(0.12, 0.04, t), ss(0.80, 0.9, t))),
          up=up_f, n=12, e=2.6)
    b.blob(BALL + V((0.0, 0, 0.0)), (0.05, 0, -0.01), 0.085, 0.06, ft, skin, up=Z, mat=SKINM, n=10)
    # three clawed toes and a spur behind
    ccol = lambda t, th, co: mix(skin(t, th, co), CLAW, ss(0.50, 0.62, t))
    for dy, ln, yaw in ((-0.065, 0.24, -0.30), (0.0, 0.27, 0.0), (0.065, 0.24, 0.30)):
        d = V((cos(yaw), sin(yaw), 0))
        p = BALL + V((0.02, dy, -0.01))
        b.tube([p, p + d * ln * 0.45 + Z * 0.015, p + d * ln * 0.75 + Z * 0.012, p + d * ln - Z * 0.045],
               [(0.032, 0.03), (0.03, 0.028), (0.022, 0.024), (0.003, 0.004)], ft, ccol, k=10, n=8, mat=SKINM, capk=1.0, up=Z)
    b.tube([BALL + V((-0.04, 0, 0.0)), BALL + V((-0.12, 0, 0.02)), BALL + V((-0.17, 0, -0.035))], [0.028, 0.022, 0.003], ft,
           ccol, k=7, n=7, mat=SKINM, capk=1.0, up=Z)

def build(b):
    build_torso(b)
    build_cape(b)
    build_scarf(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    build_sword(b)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 28, 24
STRIDE, DUTY = 0.66, 0.62

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(1, 0, 0), ph=ph, lift=0.20, s=s, droop=26)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A stalking prowl: crouched and leaning forward, the sabre held low and ready at the right side, the free hand
    swinging a little, head level, the cape trailing and swaying behind."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = -d(6.0) * cos(w)            # the hip of the leading leg goes forward (left leads at phi = 0)
    fk = {
        'pelvis': (Rz(yaw) @ Rx(d(2.5) * sin(w)) @ Ry(d(5)), (0.03, 0.025 * sin(w), -0.085 + 0.022 * cos(2 * w + 0.5))),
        'spine': (Rz(-0.8 * yaw) @ Ry(d(6.0)),),
        'chest': (Rz(-0.9 * yaw) @ Rx(-d(1.5) * sin(w)) @ Ry(d(5.0) + d(1.5) * sin(2 * w)),),
        'neck': (Rz(0.4 * yaw) @ Ry(-d(6)),),
        'head': (Rz(0.3 * yaw) @ Ry(-d(8.0) + d(1.5) * sin(2 * w - 0.8)),),
        'cape1': (Ry(-d(9) + d(3) * sin(2 * w)) @ Rx(d(3) * sin(w - 0.5)),),      # hangs plumb although the body leans
        'cape2': (Ry(d(2) + d(4) * sin(2 * w - 0.9)) @ Rx(d(4) * sin(w - 1.2)),),
        'cape3': (Ry(d(5) + d(6) * sin(2 * w - 1.8)) @ Rx(d(5) * sin(w - 1.9)),),
    }
    sw = cos(w - 0.25)                # +1: the left arm is back (the left leg is forward)
    fk['shoulder.L'] = (Ry(d(4) * sw),)
    fk['uarm.L'] = (Ry(d(4) + d(13) * sw) @ Rx(-d(5)),)
    fk['farm.L'] = (Ry(-d(22) - d(9) * (0.5 - 0.5 * cos(w - 0.7))),)
    fk['hand.L'] = (Ry(-d(6) * sw),)
    fk['fingers.L'] = (Rx(d(12) + d(6) * sin(w)),)
    # the sword arm stays cocked: elbow back, forearm forward, only a small counter-swing
    fk['shoulder.R'] = (Ry(-d(2) * sw),)
    fk['uarm.R'] = (Ry(d(14) - d(5) * sw) @ Rx(d(4)),)
    fk['farm.R'] = (Ry(-d(30) + d(4) * sw),)
    fk['sword'] = (Ry(-d(8) + d(3) * sin(2 * w)),)

    def foot(lg):
        off, s_ = step(lg, phi, STRIDE, DUTY, 0.02)
        return off + V((0, -lg['s'] * 0.09, 0)), s_      # the prowl is narrower than the wide rest stance
    return fk, foot, {}

def attack(f):
    """Warp Blade: one decisive slash. Frames 0-7 the body coils to the right and the sabre goes up over the right
    shoulder; 7-11 it cuts down and across to the left while the body lunges (the blade stretches); the pose holds
    for a moment, then returns to rest by 24. The feet stay planted."""
    d = radians

    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    twist = c([(7, -24, 's'), (11, 30, 'i'), (15, 26, 's')])
    lean = c([(7, -8, 's'), (11, 16, 'i'), (15, 14, 's')])
    roll = c([(7, -5, 's'), (11, 9, 'i'), (15, 7, 's')])
    up = c([(7, -140, 's'), (11, -52, 'i'), (15, -46, 'o')])
    side = c([(7, 30, 's'), (11, -38, 'i'), (15, -42, 'o')])
    flare = c([(7, -8, 's'), (12, 12, 'i'), (17, -10, 's')])
    fk = {
        'pelvis': (Rz(d(twist * 0.3)), (c([(7, -0.07, 's'), (11, 0.20, 'i'), (15, 0.19, 's')]), 0,
                                        c([(7, -0.03, 's'), (11, -0.12, 'i'), (15, -0.11, 's')]))),
        'spine': (Rz(d(twist * 0.4)) @ Ry(d(lean * 0.5)),),
        'chest': (Rz(d(twist * 0.5)) @ Ry(d(lean * 0.5)) @ Rx(d(roll)),),
        'neck': (Rz(-d(twist * 0.5)),),
        'head': (Rz(-d(twist * 0.5)) @ Ry(d(c([(7, 5, 's'), (11, -12, 'i'), (15, -10, 's')]))),),
        'cape1': (Ry(d(flare)),),
        'cape2': (Ry(d(c([(8, -6, 's'), (13, 12, 'i'), (18, -4, 's')]))),),
        'cape3': (Ry(d(c([(9, -8, 's'), (14, 14, 'i'), (19, -2, 's')]))),),
        # the sword arm (s = -1)
        'shoulder.R': (Ry(d(up * 0.25)),),
        'uarm.R': (Rz(-d(side)) @ Ry(d(up * 0.75)),),
        'farm.R': (Ry(d(c([(7, -32, 's'), (11, 2, 'i'), (15, 3, 'o')]))),),
        'hand.R': (Ry(d(c([(7, -6, 's'), (11, 6, 'i'), (15, 6, 's')]))),),
        'sword': (Ry(d(c([(7, -10, 's'), (11, 14, 'i'), (15, 16, 's')]))),),
        # the free arm swings back and out as a counterweight
        'uarm.L': (Rz(d(c([(7, -10, 's'), (11, 28, 'i'), (15, 26, 's')]))) @ Ry(d(c([(7, -28, 's'), (11, 34, 'i'), (15, 30, 's')]))),),
        'farm.L': (Ry(d(c([(7, -50, 's'), (11, -12, 'i'), (15, -14, 's')]))),),
        'fingers.L': (Rx(d(c([(7, 30, 's'), (11, -15, 'i'), (15, -10, 's')]))),),
    }
    scales = {'sword': 1 + c([(7.5, 0.0, 's'), (10, 0.35, 'i'), (12.5, 0.0, 'o')])}
    return fk, planted, scales

def violet_bloom(path):
    """The kit's bloom, limited to saturated violet pixels (blade, eyes, trail): the stock one also blooms the pale
    silver armour and the cape and washes the whole figure out in the attack clip."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * np.clip((a[:, :, 2:3] - a[:, :, 1:2] - 0.22) / 0.15, 0, 1)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.4), (16, 0.45), (40, 0.35)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

K.bloom = violet_bloom

UNIT = dict(
    slug='shadow_visitor',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/shadow_visitor_idle.png',
    describe='a tall slender alien infiltrator with a long backswept helmeted head and glowing violet eyes, iridescent pearly blue-violet skin, silver plate armour with violet trim and violet crystals, a translucent scarf and cape, clawed three-toed feet, a curved violet crystal sabre in its right hand',
    paint_style='polished silver armour plates with violet trim lines and faceted violet crystal insets, iridescent pearly blue-lilac skin between the plates, a sheer pale lilac scarf and cape with tiny sparkles, a silver sword crossguard, grey claws.',
    build=build,
    materials=MATS,
    limb_bones=('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'sword'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=BLADE, trails=[dict(bone='sword', window=(8.0, 14.0), reach=0.9)]),
)
run(UNIT, __file__)
