"""Psi-Blade Grey (cosmic_enclave): a grey alien in silver and violet plate armour with an energy blade on each
forearm. Run: ../kit/unit.sh psi_grey stills clip=Walk clip=Attack"""
import sys, os, json
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ a fifth paint view: the back
# The kit paints from the side, top and front; a biped that turns in the game also shows its back.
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
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face, eyes and chest crystal are NOT visible; we see the smooth bald back of the head, the back plate of the armour, the backs of the arms and legs and the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.72, 0.74, 0.79); SILVER_D = L(0.48, 0.50, 0.58); SILVER_L = L(0.88, 0.89, 0.93)
VIO = L(0.60, 0.42, 0.82); VIO_D = L(0.38, 0.26, 0.56)
SUIT = L(0.20, 0.18, 0.26)
# the artwork's skin is a mid grey with a green cast, clearly darker than the silver plates
SKIN = L(0.52, 0.56, 0.55); SKIN_D = L(0.36, 0.40, 0.41); SKIN_L = L(0.62, 0.66, 0.64); SKIN_DD = L(0.20, 0.22, 0.24)
MOUTH = L(0.17, 0.18, 0.21)
GEM = L(0.66, 0.34, 0.96); GEM_L = L(0.86, 0.66, 1.0)
BLADE = (0.24, 0.10, 1.0); CORE = (0.80, 0.55, 1.0)   # linear; the keyframe's blades are violet with a pale core
ARM, SKINM, SUITM, GEMM, BLADEM, EYEM, COREM, GLINTM = range(8)
MATS = [
    dict(name='Armour', rough=0.32, coat=0.5, metallic=0.25),
    dict(name='Skin', rough=0.62, coat=0.0),
    dict(name='Suit', rough=0.65, coat=0.05),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.45),
    dict(name='Blade', color=BLADE, emit=1.6, rough=0.3),
    dict(name='Eye', color=(0.010, 0.010, 0.016), rough=0.10, coat=1.0),
    dict(name='BladeCore', color=CORE, emit=1.2, rough=0.3),
    dict(name='EyeGlint', color=(0.9, 0.92, 1.0), emit=1.0, rough=0.2),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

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

# ------------------------------------------------------------------ torso and head
# Heights: sole 0, knee 0.80, crotch 1.17, belt 1.40, shoulders 2.0, chin 2.12, crown 2.70 (the keyframe's figure
# is a little over four heads tall with legs of nearly half its height).
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.28), (0, 0, 1.44), 'root')
    bone('spine', (0, 0, 1.44), (0, 0, 1.64), 'pelvis')
    bone('chest', (0, 0, 1.64), (0, 0, 2.04), 'spine')
    bone('neck', (0.0, 0, 2.04), (0.02, 0, 2.16), 'chest')
    bone('head', (0.02, 0, 2.16), (0.02, 0, 2.74), 'neck')
    # pelvis: dark undersuit with a silver belt
    b.tube([(0, 0, 1.15), (0, 0, 1.24), (0, 0, 1.33), (0, 0, 1.44)],
           [(0.08, 0.09), (0.19, 0.13), (0.21, 0.145), (0.18, 0.125)], 'pelvis',
           lambda t, th, co: mix(SUIT, SILVER_D, ss(0.6, 0.75, t)), up=X, k=10, n=18, e=2.5,
           mat=lambda t, th: ARM if t > 0.68 else SUITM)
    b.tube([(0, 0, 1.355), (0, 0, 1.425)], [(0.222, 0.156), (0.20, 0.142)], 'pelvis',
           lambda t, th, co: mix(VIO, SILVER, ss(0.1, 0.5, t)), up=X, k=4, n=18, e=2.5)
    # codpiece and its crystal, seat plate behind
    plate(b, [(0.132, 0, 1.42), (0.148, 0, 1.30), (0.095, 0, 1.155)], [(0.115, 0.03), (0.09, 0.033), (0.03, 0.028)], 'pelvis')
    gem(b, (0.182, 0, 1.325), (1, 0, 0.1), Z, 0.04, 0.068, 'pelvis')
    plate(b, [(-0.122, 0, 1.42), (-0.148, 0, 1.29), (-0.095, 0, 1.165)], [(0.135, 0.03), (0.12, 0.033), (0.04, 0.028)],
          'pelvis', up=-X)
    # abdomen: banded plates in front and behind, dark flanks
    def acol(t, th, co):
        band = mix(SILVER, SILVER_D, sin(t * pi * 4) ** 8)
        return mix(SUIT, band, ss(0.5, 0.66, abs(sin(th))))
    b.tube([(0, 0, 1.40), (0, 0, 1.49), (0, 0, 1.58), (0, 0, 1.69)],
           [(0.18, 0.125), (0.158, 0.112), (0.172, 0.122), (0.21, 0.145)], 'spine', acol, up=X, k=18, n=20, e=2.4,
           mod=lambda t, th: 1 + 0.05 * ss(0.45, 0.7, abs(sin(th))) * (1 - sin(t * pi * 4) ** 8),
           mat=lambda t, th: ARM if abs(sin(th)) > 0.55 else SUITM)
    # chest
    b.tube([(0, 0, 1.62), (0, 0, 1.72), (0, 0, 1.85), (0, 0, 1.96), (0, 0, 2.05)],
           [(0.20, 0.14), (0.262, 0.178), (0.29, 0.192), (0.295, 0.17), (0.21, 0.125)], 'chest',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.1, 0.4, t)), SUIT, ss(0.85, 1.0, abs(cos(th))) * ss(0.75, 0.4, t)),
           up=X, k=14, n=22, e=2.7)
    plate(b, [(0.15, 0, 1.67), (0.207, 0, 1.79), (0.217, 0, 1.92), (0.145, 0, 2.04)],
          [(0.10, 0.03), (0.215, 0.035), (0.245, 0.035), (0.14, 0.03)], 'chest', k=12, n=18, bend=-0.3)
    gem(b, (0.263, 0, 1.885), (1, 0, 0.1), Z, 0.052, 0.085, 'chest')
    # V-shaped sternum plate below the crystal
    plate(b, [(0.237, 0, 1.79), (0.217, 0, 1.70), (0.165, 0, 1.585)], [(0.10, 0.02), (0.07, 0.025), (0.02, 0.02)],
          'chest', c=SILVER_L, k=7, n=10)
    plate(b, [(-0.14, 0, 1.67), (-0.197, 0, 1.79), (-0.202, 0, 1.92), (-0.135, 0, 2.04)],
          [(0.11, 0.03), (0.21, 0.035), (0.235, 0.035), (0.14, 0.03)], 'chest', up=-X, k=12, n=18, bend=-0.3)
    # spine ridge and a small crystal on the back
    plate(b, [(-0.227, 0, 1.67), (-0.242, 0, 1.86), (-0.20, 0, 2.03)], [(0.035, 0.02), (0.05, 0.025), (0.03, 0.02)],
          'chest', c=SILVER_L, up=-X, k=8, n=10)
    gem(b, (-0.267, 0, 1.88), (-1, 0, 0.1), Z, 0.028, 0.055, 'chest')
    # gorget: a low collar open at the top, so the neck shows above it from the game camera
    b.tube([(0.0, 0, 2.01), (-0.003, 0, 2.05), (-0.012, 0, 2.088)], [(0.12, 0.115), (0.128, 0.122), (0.134, 0.129)], 'chest',
           lambda t, th, co: mix(mix(SILVER, VIO, ss(0.7, 0.92, t)), SUIT, ss(0.985, 1.0, t)),
           up=(1, 0, 0.25), k=7, n=18, e=2.3, capk=-0.25)
    # neck: ribbed dark collar below, bare grey skin up into the skull
    b.tube([(0.0, 0, 2.0), (0.008, 0, 2.13), (0.02, 0, 2.27)], [(0.062, 0.066), (0.052, 0.057), (0.05, 0.056)], 'neck',
           lambda t, th, co: mix(mix(SUIT, SKIN_DD, sin(t * pi * 9) ** 2 * 0.5), mix(SKIN_D, SKIN, ss(-0.3, 0.6, sin(th))), ss(0.44, 0.5, t)),
           up=X, k=19, n=12, mat=lambda t, th: SUITM if t < 0.47 else SKINM,
           mod=lambda t, th: 1 + 0.07 * sin(t * pi * 9) ** 2 * ss(0.5, 0.42, t))

# head: rings around a vertical axis at x = HX. Per height above the chin: (half width, front extent, back extent).
# The face (eye sockets, brow ridges, cheek hollows) is sculpted by the ring modifier `feat`.
HT = [(0.032, 0.118, 0.020), (0.072, 0.152, 0.062), (0.098, 0.166, 0.104), (0.122, 0.177, 0.138), (0.150, 0.188, 0.164),
      (0.176, 0.200, 0.186), (0.196, 0.208, 0.207), (0.208, 0.214, 0.224), (0.213, 0.216, 0.232), (0.208, 0.210, 0.227),
      (0.190, 0.191, 0.210), (0.155, 0.154, 0.176), (0.095, 0.085, 0.113)]
HZ, HB, HX = 0.564, 2.165, 0.0
EZ, EAZ, SL, ER = 0.228, 0.60, radians(27), 0.19     # eye centre (height, azimuth from the nose), slant, head radius there
EHL, EHW = 0.100, 0.055                                # half length and half height of an eye lens

def prof(z):
    """(half width, front, back) of the head at height z above the chin (Catmull-Rom through HT)."""
    n = len(HT)
    u = max(0.0, min(1.0, z / HZ)) * (n - 1)
    j = min(int(u), n - 2)
    t = u - j
    p0, p1, p2, p3 = (V(HT[max(j - 1, 0)]), V(HT[j]), V(HT[j + 1]), V(HT[min(j + 2, n - 1)]))
    return 0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3)

def feat(z, az):
    """Face relief at height z and azimuth az (0 = nose, either side): radius factor, eye distance, brow, cheek."""
    du0, dz = (az - EAZ) * ER, z - EZ
    du, dv = du0 * cos(SL) + dz * sin(SL), -du0 * sin(SL) + dz * cos(SL)
    d = sqrt((du / 0.108) ** 2 + (dv / 0.062) ** 2)
    brow = exp(-((dv - 0.076) / 0.024) ** 2) * ss(0.15, 0.07, abs(du))
    cheek = exp(-((az - 1.05) / 0.38) ** 2 - ((z - 0.115) / 0.05) ** 2)
    dish = exp(-(az / 0.42) ** 2 - ((z - 0.215) / 0.055) ** 2)        # the bridge between the eyes is set back
    return 1 - 0.055 * ss(1.25, 0.55, d) + 0.06 * brow - 0.075 * cheek - 0.075 * dish, d, brow, cheek

def hmod(z, az):
    a, fr, bk = prof(z)
    bm, sn = (fr + bk) / 2, cos(az)
    # the face is a flattish front with rounded corners, so both eyes show from well off the nose
    box = 0.13 * sin(2 * az) ** 2 * ss(0.03, 0.14, z) * ss(0.40, 0.27, z) if sn > 0 else 0.0
    return (1 + (fr / bm - 1) * max(sn, 0) ** 2 + (bk / bm - 1) * max(-sn, 0) ** 2 + box) * feat(z, abs(az))[0]

def hsurf(z, az, out=0.0):
    """World point on the left half of the head at height z above the chin and azimuth az, `out` off the surface."""
    def P(z, az):
        a, fr, bk = prof(z)
        f = hmod(z, az)
        return V((HX + (fr + bk) / 2 * cos(az) * f, a * sin(az) * f, HB + z))
    p = P(z, az)
    return p + hnorm(z, az) * out if out else p

def hnorm(z, az):
    def P(z, az):
        a, fr, bk = prof(z)
        f = hmod(z, az)
        return V((HX + (fr + bk) / 2 * cos(az) * f, a * sin(az) * f, HB + z))
    e = 0.004
    n = (P(z, az + e / ER) - P(z, az - e / ER)).cross(P(z + e, az) - P(z - e, az)).normalized()
    return n if n.x * cos(az) + n.y * sin(az) > 0 else -n

# The paint views are projected onto the level head. Everywhere else (stills, clips, glb) the head is tipped back
# about the top of the neck, so the high game camera sees the face and both eyes instead of the cranium only.
# A rigid turn leaves the atlas charts as they are, so the bake still fits.
HEAD_TILT = 0.0 if ('bake' in K.ARGS or 'refviews' in K.ARGS) else radians(11)

def build_head(b):
    b.side = 1
    n0 = len(b.bm.verts)
    az_of = lambda th: abs(atan2(cos(th), sin(th)))

    def hcol(t, th, co):
        z, az = t * HZ, az_of(th)
        _, d, brow, cheek = feat(z, az)
        c = mix(SKIN_D, SKIN, ss(0.02, 0.22, t))
        c = mix(c, SKIN_L, 0.7 * ss(0.5, 0.95, t))
        c = mix(c, SKIN_D, 0.55 * cheek)
        c = mix(c, SKIN_L, 0.35 * brow)
        c = mix(c, SKIN_DD, 0.6 * ss(1.35, 0.95, d))                       # shadowed socket around the lens
        return mix(c, SKIN_D, 0.5 * ss(0.5, 1.0, -sin(th)) * ss(0.35, 0.05, t))   # nape
    K_ = 38
    zs = [HZ * i / (K_ - 1) for i in range(K_)]
    b.tube([(HX, 0, HB + z) for z in zs], [(prof(z)[0], (prof(z)[1] + prof(z)[2]) / 2) for z in zs], 'head', hcol,
           up=X, n=44, mat=SKINM, capk=0.3, mod=lambda t, th: hmod(t * HZ, atan2(cos(th), sin(th))))
    # nose: a low ridge from between the eyes, widening to the tip
    b.tube([hsurf(0.215, 0, -0.004), hsurf(0.175, 0, 0.004), hsurf(0.135, 0, 0.012), hsurf(0.112, 0, -0.002)],
           [(0.011, 0.008), (0.014, 0.012), (0.021, 0.017), (0.012, 0.008)], 'head',
           lambda t, th, co: mix(SKIN, SKIN_D, 0.6 * ss(0.75, 1.0, t)), up=X, mat=SKINM, n=10, k=9)
    # mouth: a thin dark line, corners a little lower; chin boss below it
    b.tube([hsurf(0.066 - 0.010 * abs(u) ** 1.5, 0.42 * u, 0.0015) for u in (-1, -0.5, 0, 0.5, 1)], [0.0035, 0.006, 0.0065, 0.006, 0.0035],
           'head', MOUTH, up=X, mat=SKINM, n=6, k=11, capk=1.5)
    b.blob(hsurf(0.028, 0, -0.012), (0, 0, 0.012), 0.03, 0.022, 'head', SKIN, up=X, mat=SKINM, n=10, k=6)
    for s in (1, -1):
        b.side = s
        nrm = hnorm(EZ, EAZ)
        # lens: an almond, pointed toward the nose, fuller outside, lying along the slanted socket
        us = [i / 5 - 1 for i in range(11)]
        pts = [hsurf(EZ + u * EHL * sin(SL), EAZ + u * EHL * cos(SL) / ER, -0.005) for u in us]
        w = [(1 - u * u) ** 0.7 * (1 + 0.22 * u) for u in us]
        b.tube(pts, [(EHW * x + 0.001, 0.026 * x + 0.001) for x in w], 'head', (0, 0, 0), up=nrm, n=14, mat=EYEM, capk=1.0)
        gl = hsurf(EZ + 0.018, EAZ - 0.10, 0.016)
        b.blob(gl, (0, 0, 0.010), 0.012, 0.004, 'head', (1, 1, 1), up=nrm, n=8, k=5, mat=GLINTM)
        b.blob(hsurf(EZ - 0.012, EAZ + 0.2, 0.016), (0, 0, 0.005), 0.006, 0.003, 'head', (1, 1, 1), up=hnorm(EZ, EAZ + 0.2), n=6, k=5, mat=GLINTM)
        # nostril
        b.blob(hsurf(0.122, 0.085, 0.001), (0.0, 0.0, 0.007), 0.0045, 0.004, 'head', MOUTH, up=hnorm(0.122, 0.085), mat=SKINM, n=6, k=5)
    b.side = 1
    if HEAD_TILT:
        b.bm.verts.ensure_lookup_table()
        ca, sa, px, pz = cos(HEAD_TILT), sin(HEAD_TILT), 0.01, 2.20
        for v in b.bm.verts[n0:]:
            x, z = v.co.x - px, v.co.z - pz
            v.co.x, v.co.z = px + x * ca - z * sa, pz + z * ca + x * sa

# ------------------------------------------------------------------ arms
# held away from the body, elbows out, forearms hanging forward-down as in the keyframe
SH, EL, WR = V((0, 0.355, 1.99)), V((-0.04, 0.485, 1.585)), V((0.06, 0.55, 1.20))
FD = (WR - EL).normalized()
HK = 1.24                                    # hand size against the first model: the artwork's hands are large
HN = WR + FD * 0.15 * HK
FT = HN + (FD - Y * 0.12).normalized() * 0.17 * HK
OUT_ = V((-0.1, 1, 0.22)).normalized()
BD = (FD - OUT_ * 0.07).normalized()        # the blade leans a little outward from the forearm
B0 = EL.lerp(WR, 0.84) + OUT_ * 0.135
B1 = B0 + BD * 0.86

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, ua, fa, ha, fi, bl = (n + sfx for n in ('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'blade'))
    bone(sh, (0, 0.22, 2.02), (0, 0.35, 2.06), 'chest', s)
    bone(ua, SH, EL, sh, s); bone(fa, EL, WR, ua, s); bone(ha, WR, HN, fa, s); bone(fi, HN, FT, ha, s)
    bone(bl, B0, B1, fa, s)
    # pauldron: a domed main plate, a lame under it, a rim boss in front and behind, a crystal on its outer face
    plate(b, [(0, 0.19, 2.10), (0, 0.34, 2.175), (0, 0.495, 2.095), (0, 0.57, 1.91)],
          [(0.125, 0.03), (0.185, 0.04), (0.205, 0.04), (0.155, 0.03)], sh, up=(0, 0.75, 0.66), bend=-0.42, k=14, n=20, e=2.6)
    plate(b, [(0, 0.49, 1.97), (0, 0.56, 1.86), (0, 0.57, 1.745)], [(0.15, 0.03), (0.155, 0.03), (0.11, 0.025)], sh,
          up=(0, 1, 0.1), bend=-0.36, k=8, n=16, c=SILVER_D)
    gem(b, (0, 0.472, 2.148), (0, 0.62, 0.78), (0, 0.78, -0.62), 0.055, 0.085, sh)
    for sx in (1, -1):
        b.blob((0.175 * sx, 0.525, 1.94), (0.012 * sx, 0, 0), 0.032, 0.032, sh, VIO, n=8, k=6)
    b.blob(SH, (0, 0.03, -0.06), 0.095, 0.095, ua, SUIT, mat=SUITM, n=12)
    b.seg(SH, EL, [(0, (0.088, 0.092)), (0.35, (0.10, 0.104)), (0.8, (0.082, 0.086)), (1, (0.068, 0.072))], 10, ua,
          lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.2, 0.5, t) * ss(0.8, 0.6, t)), SUIT, ss(0.82, 0.92, t)),
          up=X, n=14, e=2.3)
    b.blob(EL, (EL - SH).normalized() * 0.05, 0.072, 0.076, fa, SUIT, up=X, mat=SUITM)
    # vambrace with a raised outer plate, its crystal, a wrist cuff and the blade emitter
    b.seg(EL, WR, [(0, (0.068, 0.072)), (0.18, (0.106, 0.112)), (0.75, (0.10, 0.106)), (0.93, (0.092, 0.097)), (1, (0.074, 0.078))],
          12, fa, lambda t, th, co: mix(SILVER, VIO, max(ss(0.12, 0.04, t), ss(0.86, 0.94, t))), up=X, n=16, e=2.5)
    plate(b, [EL.lerp(WR, t) + OUT_ * o for t, o in ((0.02, 0.09), (0.4, 0.124), (0.88, 0.108))],
          [(0.055, 0.022), (0.10, 0.03), (0.06, 0.024)], fa, up=OUT_, bend=-0.3, k=9, n=12)
    gem(b, EL.lerp(WR, 0.42) + OUT_ * 0.15, OUT_, FD, 0.04, 0.105, fa)
    b.blob(EL.lerp(WR, 0.88) + OUT_ * 0.128, FD * 0.07, 0.036, 0.032, fa, VIO_D, up=OUT_, e=4.0, n=10)
    # the blade: constant-colour emissive shard, a pale core inside a violet edge; flat side toward the viewer in
    # front. Its edges are jagged: barbs that point back toward the wrist and fade out toward the tip.
    path = [B0, B0 + BD * 0.10, B0 + BD * 0.42, B1]

    def jag(t, th):
        u = (t - 0.14) * 7.5
        saw = (1 - u % 1.0) if 0.0 < u < 5.0 else 0.0
        return 1 + 0.42 * saw * (1 - 0.6 * t) * abs(sin(th)) ** 3
    b.tube(path, [(0.014, 0.024), (0.03, 0.078), (0.022, 0.056), (0.002, 0.004)], bl, BLADE, up=X, k=61, n=10, e=1.1,
           capk=2.0, mat=BLADEM, mod=jag)
    b.tube([B0, B0 + BD * 0.10, B0 + BD * 0.40, B0 + BD * 0.70], [(0.016, 0.014), (0.034, 0.03), (0.026, 0.02), (0.003, 0.003)],
           bl, CORE, up=X, k=12, n=8, e=1.1, capk=2.0, mat=COREM)
    # hand: palm toward the thigh, four long fingers and a thumb
    b.blob(WR.lerp(HN, 0.55), (HN - WR) * 0.75, 0.068 * HK, 0.036 * HK, ha, SKIN, up=Y, mat=SKINM, n=10)
    b.tube([WR - FD * 0.035, WR + FD * 0.04], [(0.082, 0.086), (0.064, 0.066)], ha, VIO, up=X, k=4, n=12, e=2.4)
    FG = (FT - HN).normalized()
    for dx, ln in ((-0.054, 0.15), (-0.018, 0.18), (0.018, 0.172), (0.054, 0.135)):
        dx, ln = dx * HK, ln * HK
        p = HN + X * dx
        b.tube([p - FG * 0.02, p + FG * ln * 0.5 + X * dx * 0.25, p + FG * ln + X * dx * 0.5 - Y * 0.025], [0.025, 0.0225, 0.016], fi,
               lambda t, th, co: mix(SKIN, SKIN_D, 0.5 * sin(t * pi * 3) ** 6), k=8, n=7, mat=SKINM, capk=1.0, up=Y)
    p = WR.lerp(HN, 0.3) + X * 0.062 * HK
    b.tube([p, p + V((0.045, -0.01, -0.06)) * HK, p + V((0.06, -0.03, -0.14)) * HK], [0.027, 0.024, 0.017], ha, SKIN, k=7, n=7,
           mat=SKINM, capk=1.0, up=Y)

# ------------------------------------------------------------------ legs
HIP, ANK = V((0, 0.145, 1.30)), V((-0.02, 0.29, 0.15))
L1, L2 = 0.535, 0.685
POLE = V((1, 0, 0))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.31, 0, -0.10))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, shn, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KNEE, 'pelvis', s); bone(shn, KNEE, ANK, th_, s); bone(ft, ANK, TOE, shn, s)
    td, sd = (KNEE - HIP).normalized(), (ANK - KNEE).normalized()
    b.blob(HIP + V((0, 0.01, -0.02)), td * 0.07, 0.132, 0.136, th_, SUIT, up=X, mat=SUITM, n=14)
    # thigh: silver front and outside, dark undersuit inside and behind
    def tcol(t, th, co):
        outer = ss(-0.35, 0.2, sin(th) * 0.7 + cos(th) * 0.7)
        return mix(SUIT, mix(SILVER, SILVER_D, ss(0.6, 1.0, t)), outer)
    b.seg(HIP, KNEE, [(0, (0.124, 0.13)), (0.3, (0.134, 0.142)), (0.85, (0.102, 0.108)), (1, (0.09, 0.096))], 12, th_, tcol,
          up=X, n=18, e=2.3, mat=lambda t, th: ARM if sin(th) * 0.7 + cos(th) * 0.7 > -0.1 else SUITM)
    # cuisse plate on the front outside with its crystal; tasset over the hip
    nrm = V((0.74, 0.67, 0)).normalized()
    plate(b, [HIP.lerp(KNEE, t) + nrm * o for t, o in ((0.04, 0.134), (0.4, 0.144), (0.86, 0.11))],
          [(0.095, 0.025), (0.118, 0.03), (0.06, 0.022)], th_, up=nrm, bend=-0.34, k=10, n=14)
    gem(b, HIP.lerp(KNEE, 0.36) + nrm * 0.174, nrm, td, 0.04, 0.085, th_)
    plate(b, [(0.0, 0.215, 1.41), (0.01, 0.275, 1.31), (0.01, 0.288, 1.19)], [(0.115, 0.025), (0.125, 0.03), (0.08, 0.022)],
          'pelvis', up=(0.1, 1, 0.2), bend=-0.3, k=8, n=14)
    # knee cap: an angular plate with a trim rim
    plate(b, [KNEE + X * 0.075 + Z * 0.125, KNEE + X * 0.118, KNEE + X * 0.098 - Z * 0.125], [(0.06, 0.03), (0.105, 0.045), (0.055, 0.03)],
          shn, c=SILVER_L, bend=-0.4, k=8, n=12, e=3.4)
    b.blob(KNEE, td * 0.05, 0.09, 0.095, shn, SUIT, up=X, mat=SUITM)
    # greave
    b.seg(KNEE, ANK, [(0, (0.092, 0.096)), (0.25, (0.122, 0.132)), (0.75, (0.098, 0.104)), (0.92, (0.10, 0.106)), (1, (0.086, 0.09))],
          14, shn, lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.2, -0.6, sin(th))), VIO, max(ss(0.86, 0.94, t), ss(0.1, 0.03, t))),
          up=X, n=16, e=2.5)
    plate(b, [KNEE.lerp(ANK, t) + X * o for t, o in ((0.14, 0.108), (0.45, 0.114), (0.86, 0.094))],
          [(0.06, 0.02), (0.078, 0.025), (0.05, 0.02)], shn, bend=-0.4, k=8, n=12)
    # boot
    y = ANK.y

    def bcol(t, th, co):
        c = mix(SILVER, VIO_D, 0.7 * max(ss(0.5, 0.54, t) * ss(0.62, 0.58, t), ss(0.24, 0.27, t) * ss(0.33, 0.3, t)))
        return mix(c, SUIT, ss(-0.55, -0.8, sin(th)))
    b.tube([(ANK.x - 0.13, y, 0.07), (ANK.x - 0.03, y, 0.095), (ANK.x + 0.12, y, 0.075), (ANK.x + 0.25, y, 0.052), (ANK.x + 0.31, y, 0.044)],
           [(0.092, 0.07), (0.122, 0.098), (0.138, 0.078), (0.13, 0.056), (0.088, 0.044)], ft, bcol, up=Z, k=14, n=16, e=3.0, capk=0.5)
    b.blob(ANK + Z * 0.02, (0, 0, 0.055), 0.108, 0.11, ft, VIO_D, up=X, n=12)
    b.blob(ANK + V((0.0, 0.112, -0.02)), (0, 0.012, 0), 0.03, 0.03, ft, SILVER_L, n=8, k=6, up=X)

def build(b):
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.74, 0.60

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(1, 0, 0), ph=ph, lift=0.20, s=s, droop=22)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = -d(5.0) * cos(w)            # the hip of the leading leg goes forward (left leads at phi = 0)
    # the trunk leans into the walk (Ry positive = nose down); the head's built-in backward tilt (HEAD_TILT) keeps the
    # face showing, so the neck and head add next to nothing
    fk = {
        'pelvis': (Rz(yaw) @ Rx(d(2.0) * sin(w)) @ Ry(d(4.0)), (0.035, 0.02 * sin(w), -0.065 + 0.02 * cos(2 * w + 0.5))),
        'spine': (Rz(-0.8 * yaw) @ Ry(d(4.0)),),
        'chest': (Rz(-1.2 * yaw) @ Rx(-d(1.5) * sin(w)) @ Ry(d(5.0) + d(1.5) * sin(2 * w)),),
        'neck': (Rz(0.6 * yaw),),
        'head': (Rz(0.4 * yaw) @ Ry(d(1.0) + d(1.5) * sin(2 * w - 0.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        sw = s * cos(w - 0.2)           # +1: this arm is back while its own leg is forward
        fk['shoulder' + sfx] = (Ry(d(5) * sw),)
        fk['uarm' + sfx] = (Ry(d(18) * sw - d(4)) @ Rx(-s * d(3)),)
        fk['farm' + sfx] = (Ry(-d(6) - d(13) * (0.5 - 0.5 * s * cos(w - 0.55))),)   # the elbow bends on the forward swing
        fk['hand' + sfx] = (Ry(-d(5) * sw),)
        fk['fingers' + sfx] = (Rx(s * d(10)),)

    def foot(lg):
        # The ankle path is the kit's (fixed on the scrolling ground during stance). The foot rolls: toes up on
        # landing (pivot at the heel), heel off before the swing (pivot at the toes); the ankle rises to match.
        off, _ = step(lg, phi, STRIDE, DUTY, 0.02)
        p = (phi + lg['ph']) % 1.0
        if p < DUTY:
            v = p / DUTY
            land, push = max(0.0, 1 - v / 0.14), ss(0.70, 1.0, v)
        else:
            u = (p - DUTY) / (1 - DUTY)
            land, push = u ** 3, (1 - u) ** 2
        droop = 0.6 * push - 0.4 * land + (0.5 * sin(pi * (p - DUTY) / (1 - DUTY)) if p >= DUTY else 0.0)
        off.z += 0.071 * push + 0.020 * land
        return off + V((0, -lg['s'] * 0.11, 0)), droop      # the walk is narrower than the wide rest stance
    return fk, foot, {}

def attack(f):
    """Psi-Blade Double Slash: the left blade is raised over the shoulder (frames 0-6) and cuts down across the
    front (impact at 10), the right one follows three frames later; the body lunges, settles and is back in the rest
    pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    twist = c([(6, 14, 's'), (10, -16, 'i'), (13, 12, 's'), (16, -4, 'o')]) if True else 0
    lean = c([(6, -7, 's'), (10, 11, 'i'), (13, 9, 's'), (17, 7, 'o')])
    fk = {
        'pelvis': (Rz(d(twist * 0.3)), (c([(6, -0.05, 's'), (10, 0.13, 'i'), (16, 0.12, 's')]), 0,
                                        c([(6, -0.02, 's'), (10, -0.07, 'i'), (16, -0.06, 's')]))),
        'spine': (Rz(d(twist * 0.4)) @ Ry(d(lean * 0.5)),),
        'chest': (Rz(d(twist * 0.6)) @ Ry(d(lean * 0.5)),),
        'neck': (Rz(-d(twist * 0.6)),),
        'head': (Rz(-d(twist * 0.6)) @ Ry(d(c([(6, 4, 's'), (10, -8, 'i'), (16, -5, 's')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        # the right blade follows three frames late; the delay runs out over the last frames (17-24), so that the
        # right arm too is exactly back in the rest pose at the end
        lag = 0.0 if s > 0 else 3.0 * (1 - ss(17, ATTACK_FRAMES, f))
        up = c([(6, -128, 's'), (10, -58, 'i'), (13, -34, 'o')], lag)
        side = c([(6, 24, 's'), (10, -30, 'i'), (13, -36, 'o')], lag)
        fk['shoulder' + sfx] = (Ry(d(up * 0.3)),)
        fk['uarm' + sfx] = (Rz(s * d(side)) @ Ry(d(up * 0.7)),)
        fk['farm' + sfx] = (Ry(d(c([(6, -80, 's'), (10, 4, 'i'), (13, 8, 'o')], lag))),)
        fk['hand' + sfx] = (Ry(d(c([(6, -10, 's'), (10, 12, 'i')], lag))),)
        fk['fingers' + sfx] = (Rx(s * d(c([(5, 55, 's'), (15, 55, 's')], lag))),)
        scales['blade' + sfx] = 1 + c([(7, 0.0, 's'), (9.5, 0.30, 'i'), (12, 0.0, 'o')], lag)
    return fk, planted, scales


def violet_bloom(path):
    """The kit's bloom at half strength and only on violet pixels (blades, trail, sparks): the stock one also blooms
    the pale head and the silver plates and washes the painted model white during the strike."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 2:3] > a[:, :, 1:2] * 1.25)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.25), (16, 0.3), (40, 0.25)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

K.bloom = violet_bloom

# ------------------------------------------------------------------ skin after the bake
# The painted atlas is shown partly unlit (emission) under a strong sun, which bleached the pale grey head to
# white. The skin's texels are scaled by SKIN_GAIN after the bake and its material gets less emission.
SKIN_GAIN, SKIN_EMIT = 1.0, 0.12
_bake_atlas, _use_atlas = K.bake_atlas, K.use_atlas

def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    if SKIN_GAIN == 1.0:
        return
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(K.OUT, 'tex', 'atlas.png')
    im = Image.open(path).convert('RGB')
    mask = Image.new('L', im.size, 0)
    dr = ImageDraw.Draw(mask)
    uv = ob.data.uv_layers['Atlas'].data
    for poly in ob.data.polygons:
        if poly.material_index == SKINM:
            dr.polygon([(uv[i].uv.x * im.width, (1 - uv[i].uv.y) * im.height) for i in poly.loop_indices], fill=255)
    m = np.asarray(mask.filter(ImageFilter.MaxFilter(7))).astype(np.float32)[..., None] / 255
    a = np.asarray(im).astype(np.float32)
    Image.fromarray(np.clip(a * (1 - m + m * SKIN_GAIN), 0, 255).astype(np.uint8)).save(path)

def use_atlas(ob):
    _use_atlas(ob)
    ob.data.materials[SKINM].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = SKIN_EMIT

K.bake_atlas, K.use_atlas = bake_atlas, use_atlas

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose, both blades low at the sides all the way: the weight shifts from
    foot to foot, the chest breathes, the big head turns left and right and nods, the hanging arms sway, the blades
    pulse faintly, and once per loop the left wrist turns its blade a little outward and back (frames 10-34).
    Feet planted."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    sway, breath = sin(w), 0.5 - 0.5 * cos(2 * w)
    turn = curve([(0, 0, 's'), (10, 0, 's'), (18, 1, 's'), (26, 1, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(-4.0) * sway), (0, 0.065 * sway, -0.045 * breath)),
        'spine': (Rx(d(2.0) * sway) @ Rz(d(4.0) * sway),),
        'chest': (Rx(d(2.0) * sway) @ Rz(d(5.0) * sway) @ Ry(d(-3.0) * breath),),
        'neck': (Rz(d(7.0) * osc(w, 0.3)),),
        'head': (Rz(d(13.0) * osc(w, 0.5)) @ Ry(d(5.0) * sin(2 * w)),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        tn = turn if s > 0 else 0.0
        fk['shoulder' + sfx] = (Ry(-d(3.0) * breath),)
        fk['uarm' + sfx] = (Ry(d(5.0) * osc(w, 0.9 + 0.6 * s)) @ Rx(-s * d(4.0) * breath - d(5.0) * tn),)
        fk['farm' + sfx] = (Rz(d(16) * tn) @ Ry(d(7.0) * osc(w, 1.6 + 0.6 * s) - d(6) * tn),)
        fk['hand' + sfx] = (Ry(d(-6) * tn),)
        fk['fingers' + sfx] = (Rx(s * d(20 * tn + 12 * breath)),)
        scales['blade' + sfx] = 1 + 0.08 * breath + 0.06 * tn
    return fk, planted, scales

UNIT = dict(
    slug='psi_grey',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/psi_grey_idle.png',
    describe='a grey alien with a large bald head and black almond eyes, in silver plate armour with violet trim and violet crystals, a glowing violet energy blade on each forearm',
    paint_style='polished silver-white armour plates with violet trim lines and faceted violet crystal insets, dark grey-violet undersuit at the joints, smooth pale grey skin, glossy black eyes.',
    build=build,
    frame=((0, 0, 1.33), 2.35),
    materials=MATS,
    limb_bones=('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'blade'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=(0.42, 0.13, 1.0),
            trails=[dict(bone='blade.L', window=(7.0, 14.5)), dict(bone='blade.R', window=(10.0, 17.5))]),
)
run(UNIT, __file__)
