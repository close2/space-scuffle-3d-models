"""Cloaked Abductor (cosmic_enclave, slug shadow_visitor): a tall slender alien in silver and violet plate armour
with a backswept helmet, a sheer scarf and cape, digitigrade clawed feet and a curved violet crystal sabre in its
right hand. Run: ../kit/unit.sh shadow_visitor stills clip=Walk clip=Attack"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ paint views
# side: limbs, cape and sabre from the right, not mirrored (the sabre is in the right hand only); left: the same from
# the left; side_body: the bare body, mirrored; back: for the cape.
_set_views, _write_jobs, _materials = K.set_views, K.write_jobs, K.materials

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    s, f = VIEWS['side'], VIEWS['front']
    VIEWS['side'] = (s[0], s[1], s[2], s[3], s[4], False, False)
    VIEWS['left'] = (V((-1, 0, 0)), s[1], -s[2], s[3], s[4], False, False)
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    keep = {n: VIEWS.pop(n) for n in ('left', 'back')}
    _write_jobs(unit)
    VIEWS.update(keep)
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front, side = jobs['paint_front'], jobs['paint_side']
    jobs['paint_left'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_left.png'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view from the left, the subject facing left; its left hand is open and empty')}
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face and eyes are NOT visible; we see the back of the long helmeted head, the sheer sparkling cape hanging in strips down the back, the backs of the arms and legs and the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

def materials():
    """The kit's materials; the cloth becomes translucent in every render except the paint reference views."""
    out = _materials()
    if 'refviews' not in K.ARGS:
        for m, md in zip(out, MATS):
            if 'alpha' in md:
                m.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = md['alpha']
    return out

K.set_views, K.write_jobs, K.materials = set_views, write_jobs, materials

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.80, 0.82, 0.87); SILVER_D = L(0.56, 0.58, 0.66); SILVER_L = L(0.93, 0.94, 0.97)
VIO = L(0.56, 0.38, 0.74); VIO_D = L(0.36, 0.25, 0.52)
SKIN_B = L(0.56, 0.74, 0.88); SKIN_P = L(0.74, 0.62, 0.92); SKIN_D = L(0.42, 0.44, 0.66); SKIN_L = L(0.80, 0.90, 0.96)
CLOTH = L(0.80, 0.74, 0.96); CLOTH_B = L(0.70, 0.86, 0.98); CLOTH_L = L(0.93, 0.92, 1.0)
GEM = L(0.66, 0.30, 0.95); GEM_L = L(0.88, 0.68, 1.0)
CLAW = L(0.62, 0.62, 0.70)
BL_D = L(0.46, 0.22, 0.80); BL_M = L(0.64, 0.40, 0.92); BL_L = L(0.80, 0.62, 0.98); BL_E = L(0.93, 0.84, 1.0)
BLADE = (0.34, 0.09, 1.0); EYE = (0.62, 0.12, 1.0)   # linear: the colour of the attack arc, the eyes
ARM, SKINM, CLOTHM, GEMM, BLADEM, EYEM = range(6)
MATS = [
    dict(name='Armour', rough=0.32, coat=0.5, metallic=0.25),
    dict(name='Skin', rough=0.28, coat=0.8),
    dict(name='Cloth', rough=0.55, coat=0.1, emit=0.15, alpha=0.5),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.45),
    dict(name='Blade', rough=0.14, coat=1.0, emit=0.3),
    dict(name='Eye', color=EYE, emit=3.0, rough=0.2),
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
    """A faceted diamond crystal in a violet setting, lying on a surface: `along` is its long axis."""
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
    # pelvis: skin, a silver belt, hip plates and the diamond belt plate in front
    b.tube([(0, 0, 1.13), (0, 0, 1.21), (0, 0, 1.31), (0, 0, 1.41)],
           [(0.07, 0.08), (0.19, 0.13), (0.205, 0.14), (0.135, 0.10)], 'pelvis', skin, up=X, k=10, n=18, e=2.4, mat=SKINM)
    b.tube([(0, 0, 1.31), (0, 0, 1.385)], [(0.218, 0.152), (0.165, 0.118)], 'pelvis',
           lambda t, th, co: mix(VIO, SILVER, ss(0.15, 0.5, t) * ss(0.95, 0.7, t)), up=X, k=5, n=18, e=2.5)
    plate(b, [(0.115, 0, 1.43), (0.155, 0, 1.33), (0.15, 0, 1.24), (0.09, 0, 1.11)],
          [(0.02, 0.02), (0.125, 0.032), (0.085, 0.035), (0.02, 0.025)], 'pelvis', e=1.6, k=12)
    gem(b, (0.192, 0, 1.315), (1, 0, 0.1), Z, 0.05, 0.085, 'pelvis')
    plate(b, [(-0.115, 0, 1.38), (-0.14, 0, 1.26), (-0.09, 0, 1.13)], [(0.14, 0.03), (0.12, 0.035), (0.035, 0.03)],
          'pelvis', up=-X)
    # bare narrow waist with a hint of muscle
    b.tube([(0, 0, 1.37), (0, 0, 1.46), (0, 0, 1.56), (0, 0, 1.67)],
           [(0.13, 0.095), (0.108, 0.082), (0.13, 0.10), (0.19, 0.135)], 'spine', skin, up=X, k=14, n=18, e=2.3, mat=SKINM,
           mod=lambda t, th: 1 + 0.035 * ss(0.3, 0.9, sin(th)) * abs(sin(t * pi * 3)) * abs(cos(th * 2)))
    # chest: skin widening to broad shoulders; two rib bands; the V-shaped breastplate
    b.tube([(0, 0, 1.62), (0, 0, 1.72), (0, 0, 1.85), (0, 0, 1.97), (0, 0, 2.06)],
           [(0.17, 0.125), (0.24, 0.16), (0.315, 0.185), (0.31, 0.17), (0.14, 0.11)], 'chest',
           lambda t, th, co: mix(skin(t, th, co), SILVER_D, 0.5 * ss(0.0, -0.8, sin(th))), up=X, k=16, n=22, e=2.6, mat=SKINM)
    for z, ra, rb in ((1.665, 0.212, 0.148), (1.745, 0.262, 0.172)):
        b.tube([(0.0, 0, z - 0.028), (0.0, 0, z + 0.028)], [(ra, rb), (ra + 0.022, rb + 0.008)], 'chest',
               lambda t, th, co: mix(SILVER, VIO, max(ss(0.72, 0.95, t), ss(0.25, 0.05, t))), up=X, k=4, n=22, e=2.6, capk=-0.2)
    plate(b, [(0.13, 0, 2.065), (0.20, 0, 2.00), (0.225, 0, 1.90), (0.215, 0, 1.79), (0.16, 0, 1.655)],
          [(0.15, 0.03), (0.29, 0.035), (0.235, 0.038), (0.12, 0.034), (0.012, 0.02)], 'chest', k=16, n=20, bend=-0.32, e=2.4)
    plate(b, [(0.262, 0, 1.955), (0.258, 0, 1.86), (0.21, 0, 1.72)], [(0.11, 0.02), (0.08, 0.025), (0.015, 0.02)],
          'chest', c=SILVER_L, k=8, n=10, e=1.8)
    gem(b, (0.288, 0, 1.875), (1, 0, 0.12), Z, 0.05, 0.085, 'chest')
    plate(b, [(-0.13, 0, 1.70), (-0.185, 0, 1.84), (-0.19, 0, 1.95), (-0.13, 0, 2.05)],
          [(0.12, 0.03), (0.23, 0.035), (0.26, 0.035), (0.14, 0.03)], 'chest', up=-X, k=12, n=18, bend=-0.3)
    # neck and gorget ring
    b.tube([(0.0, 0, 2.02), (0.03, 0, 2.12), (0.07, 0, 2.24)], [(0.065, 0.07), (0.055, 0.06), (0.055, 0.06)], 'neck',
           skin, up=X, k=8, n=10, mat=SKINM)
    b.tube([(0.0, 0, 2.03), (0.0, 0, 2.085)], [(0.115, 0.11), (0.095, 0.09)], 'chest',
           lambda t, th, co: mix(SILVER, VIO, ss(0.6, 0.9, t)), up=X, k=4, n=16, e=2.2, capk=-0.3)

def build_scarf(b):
    """A gauzy scarf wound twice around the neck and shoulders, lower in front."""
    b.side = 1

    def ccol(t, th, co):
        return mix(mix(CLOTH, CLOTH_B, 0.5 + 0.5 * sin(t * 23 + th)), CLOTH_L, ss(0.3, 1.0, sin(th)) * 0.7)
    for rx, ry, z0, dz, r, ph in ((0.20, 0.25, 2.04, 0.07, 0.058, 0.0), (0.235, 0.31, 1.97, 0.10, 0.066, 0.6)):
        pts = []
        for i in range(17):
            a = 2 * pi * i / 16 + ph
            pts.append((cos(a) * rx - 0.02, sin(a) * ry, z0 - dz * cos(a) + 0.012 * sin(3 * a)))
        b.tube(pts, [(r * (1 + 0.15 * sin(i * 2.4)), r * 0.72) for i in range(17)], 'chest', ccol, up=Z, n=10, mat=CLOTHM,
               caps=(False, False), mod=lambda t, th: 1 + 0.10 * sin(th * 3 + t * 30))

CAPE = ['chest', 'cape1', 'cape2', 'cape3']

def cape_w(t, co):
    x = max(0.0, (t - 0.10) / 0.90) * 3
    i = min(int(x), 2)
    f = x - i
    f = f * f * (3 - 2 * f)
    if i == 0:
        f = max(f, 0.01)     # every cape vertex belongs to a cape bone: the body-only paint view hides them
    return [(CAPE[i], 1 - f), (CAPE[i + 1], f)]

def build_cape(b):
    """A thin cape from the shoulders to the calves: five overlapping strips per side, alternately nearer and
    farther (the folds), each ending in its own tatter; smooth weights along three bones."""
    bone('cape1', (-0.20, 0, 1.95), (-0.28, 0, 1.55), 'chest')
    bone('cape2', (-0.28, 0, 1.55), (-0.37, 0, 1.15), 'cape1')
    bone('cape3', (-0.37, 0, 1.15), (-0.45, 0, 0.62), 'cape2')
    hem = {1: (0.60, 0.78, 0.56, 0.70, 0.88), -1: (0.70, 0.58, 0.80, 0.54, 0.74)}
    for s in (1, -1):
        b.side = s
        for i in range(5):
            y0, y1 = 0.035 + 0.08 * i, 0.05 + 0.125 * i
            zb = hem[s][i]
            fold = 0.022 * (1 if i % 2 else -1)

            def ccol(t, th, co, i=i):
                c = mix(CLOTH, CLOTH_B, ss(0.25, 1.0, t) * (0.5 + 0.5 * sin(co.y * 17 + i)))
                c = mix(c, VIO, 0.22 * ss(0.5, 0.0, abs(cos(th))) * (i % 2))
                return mix(c, CLOTH_L, max(ss(0.8, 1.0, abs(cos(th))), ss(0.88, 1.0, t)))
            pts = [(-0.175 - 0.03 * (i == 4), y0, 2.03 - 0.035 * i)]
            for u in (0.22, 0.45, 0.68, 0.88, 1.0):
                pts.append((-0.20 - 0.26 * u ** 0.8 + fold * sin(pi * min(u * 1.4, 1.0)), y0 + (y1 - y0) * u ** 0.9,
                            2.0 - 0.035 * i + (zb - 2.0 + 0.035 * i) * u))
            b.tube(pts, [(0.06, 0.011), (0.09, 0.011), (0.115, 0.011), (0.13, 0.011), (0.115, 0.010), (0.03, 0.008)], cape_w,
                   ccol, up=(-1, 0, -0.2), k=20, n=10, e=2.4, bend=0.30 * (1 if i % 2 else -1), mat=CLOTHM, capk=1.0)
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

# ------------------------------------------------------------------ arms (held away from the body, elbows out)
SH, EL, WR = V((0, 0.45, 1.98)), V((-0.09, 0.69, 1.61)), V((0.09, 0.73, 1.26))
HN, FT = WR + V((0.035, 0.0, -0.125)), WR + V((0.075, -0.02, -0.33))
FD = (WR - EL).normalized()
OUT_ = V((-0.15, 1, 0.14)).normalized()
# the sabre lies in the right fist: grip axis SD, the blade's flat in the plane of SD and SP
SD = V((0.74, 0.0, -0.67)).normalized()
SP = V((-0.67, 0.0, -0.74)).normalized()   # toward the cutting edge (down and back)
GRIP = HN + V((0.0, -0.02, 0.0))
GUARD = GRIP + SD * 0.10
TIP = GUARD + SD * 1.12 - SP * 0.17

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, ua, fa, ha, fi = (n + sfx for n in ('shoulder', 'uarm', 'farm', 'hand', 'fingers'))
    bone(sh, (0, 0.26, 2.00), (0, 0.45, 2.03), 'chest', s)
    bone(ua, SH, EL, sh, s); bone(fa, EL, WR, ua, s); bone(ha, WR, HN, fa, s); bone(fi, HN, FT, ha, s)
    # pauldron: three layered plates, the widest part of the figure, with a big diamond crystal on the top plate
    up1 = V((0, 0.50, 0.87))
    plate(b, [(0, 0.25, 2.10), (0, 0.42, 2.21), (0, 0.62, 2.20), (0, 0.77, 2.07), (0, 0.86, 1.94)],
          [(0.13, 0.03), (0.225, 0.038), (0.25, 0.04), (0.17, 0.034), (0.03, 0.025)], sh, up=up1, bend=-0.26, k=16, n=22, e=2.3)
    plate(b, [(0, 0.58, 2.05), (0, 0.765, 1.95), (0, 0.84, 1.78)], [(0.20, 0.03), (0.195, 0.032), (0.07, 0.026)], sh,
          up=(0, 0.9, 0.44), bend=-0.36, k=10, n=18, c=SILVER_L, e=2.6)
    plate(b, [(0, 0.64, 1.92), (0, 0.765, 1.81), (0, 0.775, 1.67)], [(0.14, 0.03), (0.135, 0.03), (0.05, 0.025)], sh,
          up=(0, 1, 0.1), bend=-0.36, k=8, n=16, c=SILVER_D)
    gem(b, V((0.0, 0.56, 2.21)) + up1.normalized() * 0.05, up1, (1, 0, 0), 0.085, 0.15, sh)
    b.blob(SH, (0, 0.03, -0.06), 0.095, 0.095, ua, skin, mat=SKINM, n=12)
    # upper arm: bare pearly skin
    b.seg(SH, EL, [(0, (0.078, 0.084)), (0.35, (0.086, 0.094)), (0.8, (0.066, 0.07)), (1, (0.058, 0.062))], 10, ua, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    b.blob(EL, (EL - SH).normalized() * 0.05, 0.064, 0.068, fa, skin, up=X, mat=SKINM)
    # forearm skin, then the big bracer on its outside with a long diamond crystal
    b.seg(EL, WR, [(0, (0.062, 0.066)), (0.2, (0.078, 0.084)), (0.8, (0.06, 0.064)), (1, (0.052, 0.056))], 10, fa, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    plate(b, [EL.lerp(WR, t) + OUT_ * o for t, o in ((-0.16, 0.05), (0.15, 0.08), (0.55, 0.075), (1.0, 0.048))],
          [(0.05, 0.03), (0.13, 0.048), (0.12, 0.042), (0.075, 0.03)], fa, up=OUT_, bend=-0.5, k=12, n=16, e=3.0)
    gem(b, EL.lerp(WR, 0.42) + OUT_ * 0.128, OUT_, FD, 0.055, 0.15, fa)
    b.tube([WR - FD * 0.05, WR + FD * 0.02], [(0.068, 0.072), (0.06, 0.064)], fa, VIO, up=X, k=4, n=12, e=2.4)
    # hand
    b.blob(WR.lerp(HN, 0.55), (HN - WR) * 0.75, 0.055, 0.032, ha, skin, up=Y, mat=SKINM, n=10)
    fcol = lambda t, th, co: mix(skin(t, th, co), CLAW, ss(0.72, 0.85, t))
    HD = (FT - HN).normalized()
    if s > 0:   # the free hand: three long clawed fingers and a thumb, spread and slightly curled
        for dx, ln in ((-0.04, 0.23), (0.0, 0.26), (0.04, 0.235)):
            p = HN + X * dx
            d = (HD + X * dx * 4.0).normalized()
            b.tube([p - d * 0.02, p + d * ln * 0.45 + Y * 0.02, p + d * ln * 0.8 - Y * 0.005, p + d * ln - Y * 0.05],
                   [0.021, 0.019, 0.014, 0.003], fi, fcol, k=10, n=7, mat=SKINM, capk=1.0, up=Y)
        p = WR.lerp(HN, 0.3) + X * 0.05
        b.tube([p, p + V((0.05, -0.02, -0.06)), p + V((0.07, -0.06, -0.15))], [0.021, 0.017, 0.003], ha, fcol, k=8, n=7,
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
    """The Warp Blade: a broad curved crystal sabre, faceted violet with a pale edge, a silver crossguard with a
    diamond on each face and a pommel. Right hand only."""
    b.side = -1
    bone('sword', GUARD, TIP, 'hand.R', -1)
    b.tube([GRIP - SD * 0.115, GRIP + SD * 0.09], [0.021, 0.021], 'sword',
           lambda t, th, co: mix(VIO_D, VIO, sin(t * pi * 7) ** 2), n=8, k=10)
    b.tube([GRIP - SD * 0.27, GRIP - SD * 0.18, GRIP - SD * 0.11], [(0.004, 0.004), (0.04, 0.06), (0.02, 0.024)], 'sword',
           SILVER, up=SP, n=8, e=1.2, k=7)
    gem(b, GRIP - SD * 0.185 + Y * 0.034, Y, SD, 0.026, 0.048, 'sword')
    gem(b, GRIP - SD * 0.185 - Y * 0.034, -Y, SD, 0.026, 0.048, 'sword')
    gc = lambda t, th, co: mix(SILVER_L, SILVER_D, abs(2 * t - 1) ** 2 * 0.6)
    b.tube([GUARD - SP * 0.25 + SD * 0.08, GUARD - SP * 0.11 - SD * 0.01, GUARD, GUARD + SP * 0.11 - SD * 0.01,
            GUARD + SP * 0.25 + SD * 0.08], [(0.012, 0.02), (0.032, 0.045), (0.042, 0.065), (0.032, 0.045), (0.012, 0.02)], 'sword',
           gc, up=SD, n=10, e=2.6, k=14, capk=1.5)
    gem(b, GUARD + Y * 0.04 + SD * 0.01, Y, SD, 0.036, 0.06, 'sword')
    gem(b, GUARD - Y * 0.04 + SD * 0.01, -Y, SD, 0.036, 0.06, 'sword')
    b.tube([GUARD + SD * 0.03, GUARD + SD * 0.20], [(0.022, 0.09), (0.018, 0.075)], 'sword', SILVER, up=SP, n=10, e=1.6, k=5)
    # the blade: a diamond cross-section (a ridge down each face), belly toward SP, the tip sweeping up
    L_ = 1.12

    def bp(u):
        return GUARD + SD * (L_ * u) + SP * (0.12 * sin(pi * min(u * 1.25, 1.0)) ** 1.2 - 0.17 * u ** 2.2)

    def bcol(t, th, co):
        # slanted facets in three violets, mirrored about the ridge; both edges pale, the cutting edge most
        g = t * 4.5 + 0.6 * abs(sin(th))
        tone = (BL_D, BL_M, BL_L)[int(g * 2) % 3] if abs(cos(th)) > 0.3 else (BL_M, BL_L, BL_D)[int(g * 2) % 3]
        return mix(tone, BL_E, max(ss(0.75, 1.0, sin(th)), 0.6 * ss(0.8, 1.0, -sin(th))))
    us = [0.06, 0.2, 0.4, 0.6, 0.78, 0.92, 1.0]
    b.tube([bp(u) for u in us], [(0.024, 0.095), (0.026, 0.118), (0.025, 0.135), (0.022, 0.128), (0.017, 0.098), (0.01, 0.05),
                                 (0.002, 0.004)], 'sword', bcol, up=SP, k=44, n=8, e=1.0, capk=1.5, mat=BLADEM)

# ------------------------------------------------------------------ legs (wide stance; digitigrade: the heel never touches)
HIP, ANK = V((0, 0.17, 1.26)), V((-0.15, 0.42, 0.42))
L1, L2 = 0.52, 0.50
KNEE, _ = ik2(HIP, ANK, L1, L2, V((1, 0, 0)))
BALL = ANK + V((0.24, 0.035, -0.33))
TOE = ANK + V((0.46, 0.07, -0.38))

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
          [(0.10, 0.03), (0.135, 0.035), (0.065, 0.025)], th_, up=nrm, bend=-0.42, k=10, n=14)
    gem(b, HIP.lerp(KNEE, 0.40) + nrm * 0.175, nrm, td, 0.045, 0.095, th_)
    plate(b, [(0.0, 0.20, 1.39), (0.01, 0.28, 1.29), (0.01, 0.31, 1.15)], [(0.11, 0.025), (0.125, 0.03), (0.06, 0.022)],
          'pelvis', up=(0.1, 1, 0.2), bend=-0.3, k=8, n=14)
    # knee cap
    b.blob(KNEE, td * 0.05, 0.085, 0.09, shn, skin, up=X, mat=SKINM)
    plate(b, [KNEE + X * 0.07 + Z * 0.12, KNEE + X * 0.12, KNEE + X * 0.08 - Z * 0.12], [(0.05, 0.03), (0.095, 0.042), (0.045, 0.03)],
          shn, c=SILVER_L, bend=-0.4, k=8, n=12, e=3.4)
    # shin: skin behind, a greave with a diamond crystal in front
    b.seg(KNEE, ANK, [(0, (0.08, 0.088)), (0.25, (0.095, 0.11)), (0.8, (0.064, 0.07)), (1, (0.056, 0.06))], 12, shn, skin,
          up=X, n=14, e=2.2, mat=SKINM)
    fr = (V((1, 0.35, 0)) - sd * V((1, 0.35, 0)).dot(sd)).normalized()
    plate(b, [KNEE.lerp(ANK, t) + fr * o for t, o in ((0.08, 0.07), (0.4, 0.09), (0.97, 0.05))],
          [(0.085, 0.035), (0.12, 0.048), (0.075, 0.035)], shn, up=fr, bend=-0.55, k=10, n=14)
    gem(b, KNEE.lerp(ANK, 0.42) + fr * 0.142, fr, sd, 0.042, 0.10, shn)
    b.tube([ANK - sd * 0.07, ANK + sd * 0.0], [(0.068, 0.072), (0.062, 0.066)], shn, VIO, up=X, k=4, n=12, e=2.4)
    # hock (the raised heel) and the armoured metatarsus down to the ball of the foot
    b.blob(ANK, (-0.02, 0, 0.035), 0.065, 0.07, ft, skin, up=X, mat=SKINM, n=10)
    up_f = V((0.8, 0, 0.6))
    b.seg(ANK, BALL, [(0, (0.058, 0.064)), (0.5, (0.064, 0.07)), (1, (0.085, 0.066))], 8, ft,
          lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.2, -0.6, sin(th))), VIO, max(ss(0.12, 0.04, t), ss(0.80, 0.9, t))),
          up=up_f, n=12, e=2.6)
    b.blob(BALL, (0.05, 0.01, -0.01), 0.10, 0.066, ft, skin, up=Z, mat=SKINM, n=10)
    # two big front toes, each ending in a large claw, and a spur behind
    ccol = lambda t, th, co: mix(skin(t, th, co), CLAW, ss(0.42, 0.52, t))
    for dy, yaw in ((-0.055, -0.16), (0.06, 0.52)):
        d = V((cos(yaw), sin(yaw), 0))
        p = BALL + V((0.02, dy, -0.012))
        b.tube([p, p + d * 0.10 + Z * 0.02, p + d * 0.18 + Z * 0.012, p + d * 0.245 - Z * 0.02, p + d * 0.27 - Z * 0.075],
               [(0.05, 0.044), (0.05, 0.044), (0.042, 0.042), (0.026, 0.034), (0.003, 0.004)], ft, ccol, k=12, n=8, mat=SKINM,
               capk=1.0, up=Z)
    b.tube([BALL + V((-0.04, 0, 0.0)), BALL + V((-0.13, -0.01, 0.025)), BALL + V((-0.19, -0.015, -0.04))], [0.032, 0.025, 0.003], ft,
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
        return off + V((0, -lg['s'] * 0.07, 0)), s_      # the prowl is a little narrower than the wide rest stance
    return fk, foot, {}

IDLE_FRAMES = 48

def idle(f):
    """Waiting, alert, from and to the rest pose: two slow breaths that sink the hips and lift the chest, the weight
    swaying from one foot to the other, the long head turning left and right, the cape swinging behind in a lagging
    wave, the free hand flexing its claws, and the sword arm raising the sabre's point for a moment (frames 14-36)."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    br = 0.5 - 0.5 * cos(2 * w)
    lag = ss(0, 14, f) * (1 - ss(IDLE_FRAMES - 14, IDLE_FRAMES, f))
    lift = curve([(0, 0, 's'), (14, 0, 's'), (22, 1, 's'), (28, 0.9, 's'), (36, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rz(d(5.0) * sin(w)) @ Rx(d(-3.0) * sin(w)), (-0.02 * br, 0.06 * sin(w), -0.07 * br)),
        'spine': (Rz(d(4.0) * osc(w, 0.4)) @ Ry(d(4.0) * br),),
        'chest': (Rz(d(4.0) * osc(w, 0.8)) @ Ry(d(-6.0) * br) @ Rx(d(3.0) * sin(w)),),
        'neck': (Rz(d(10.0) * osc(w, 1.0)) @ Ry(d(3.0) * br),),
        'head': (Rz(d(14.0) * osc(w, 1.3)) @ Ry(d(-4.0) * br + d(5.0) * lift),),
        # the cape's wave lags from segment to segment; the lag builds up and runs out (lag = 0 at both ends), so each
        # segment swings evenly to both sides of its rest place and the loop closes exactly
        'cape1': (Ry(d(3.0) * sin(2 * w - 0.5 * lag)) @ Rx(d(6.0) * sin(w - 0.5 * lag)),),
        'cape2': (Ry(d(4.0) * sin(2 * w - 1.1 * lag)) @ Rx(d(8.0) * sin(w - 1.0 * lag)),),
        'cape3': (Ry(d(5.0) * sin(2 * w - 1.7 * lag)) @ Rx(d(10.0) * sin(w - 1.5 * lag)),),
        'shoulder.L': (Ry(d(-4.0) * br),),
        'uarm.L': (Ry(d(6.0) * osc(w, 1.8)) @ Rx(d(-4.0) * br),),
        'farm.L': (Ry(d(-10.0) * br + d(5.0) * osc(w, 2.4)),),
        'hand.L': (Ry(d(5.0) * osc(2 * w, 1.2)),),
        'fingers.L': (Rx(d(22.0) * sin(2 * w) ** 2),),
        'shoulder.R': (Ry(d(-4.0) * br - d(6.0) * lift),),
        'uarm.R': (Ry(d(5.0) * osc(w, 0.9) + d(8.0) * lift) @ Rx(d(4.0) * br + d(6.0) * lift),),
        'farm.R': (Ry(d(-6.0) * br - d(38.0) * lift),),
        'hand.R': (Ry(d(-8.0) * lift),),
        'sword': (Ry(d(-22.0) * lift + d(3.0) * osc(2 * w, 1.0)),),
    }
    return fk, planted, {'sword': 1.0}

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
    describe='a tall slender alien infiltrator with a long backswept helmeted head and glowing violet eyes, iridescent pearly blue-violet skin, silver plate armour with violet trim and violet crystals, a translucent scarf and a thin cape of sheer strips, digitigrade feet with two big claws, a curved violet crystal sabre in its right hand',
    paint_style='polished silver armour plates with violet trim lines and faceted violet crystal insets, iridescent pearly blue-lilac skin between the plates, a sheer pale lilac scarf and cape with tiny sparkles, a silver sword crossguard, grey claws.',
    build=build,
    materials=MATS,
    limb_bones=('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'sword', 'cape'),
    frame=((0.15, 0.0, 1.38), 2.3),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=BLADE, trails=[dict(bone='sword', window=(8.0, 14.0), reach=0.9)]),
)
run(UNIT, __file__)
