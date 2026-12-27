"""Mind-Storm Elder (cosmic_enclave): a gaunt grey-violet alien elder levitating cross-legged in silver plate and
cream robes, a halo of silver crescents and crystals behind his head and a floating trident ornament at each side.
Run: ../kit/unit.sh cerebral_elder stills clip=Walk clip=Attack"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *

# ------------------------------------------------------------------ a fifth paint view: the back
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    f = VIEWS['front']
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back', None)
    _write_jobs(unit)
    if back is None:
        return
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face, eyes and chest crystals are NOT visible; we see the backs of the halo crescents, the smooth bald back of the head, the high collar, the back of the cream robe hanging down in pointed panels with violet borders, the backs of the shoulder plates and sleeves')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ bloom: only the violet glow
def violet_bloom(path):
    """The kit's bloom limited to saturated violet pixels: the pale armour, robe and skin stay crisp."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    violet = np.clip((bl - g * 1.18) / 0.12, 0, 1) * np.clip((r - g * 1.04) / 0.08, 0, 1)
    bright = a * np.clip((a.max(2, keepdims=True) - 0.80) / 0.18, 0, 1) * violet
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

K.bloom = violet_bloom

if 'zoom' in K.ARGS:    # close-up stills of the head and chest, for checking the face
    _aim = K.aim
    K.aim = lambda cam, direction, target, scale: _aim(cam, direction, (0.05, 0, 1.80), 1.3)

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.80, 0.82, 0.87); SILVER_D = L(0.56, 0.58, 0.64); SILVER_L = L(0.92, 0.93, 0.96)
VIO = L(0.60, 0.42, 0.80); VIO_D = L(0.40, 0.28, 0.56)
SUIT = L(0.22, 0.19, 0.27)
CLOTH = L(0.84, 0.81, 0.76); CLOTH_D = L(0.66, 0.62, 0.62); LINING = L(0.46, 0.36, 0.60)
SKIN = L(0.66, 0.58, 0.68); SKIN_D = L(0.47, 0.40, 0.52); SKIN_L = L(0.76, 0.69, 0.77)
GEM = L(0.74, 0.40, 1.0); GEM_L = L(0.90, 0.72, 1.0)
PSI = (0.42, 0.11, 1.0); CORE = (0.85, 0.62, 1.0)   # linear: the keyframe's glow is violet with a pale core
ARM, SKINM, CLOTHM, SUITM, GEMM, EYEM, GLOWM, AURAM = range(8)
AURA_C, AURA_E = L(0.80, 0.62, 0.95), L(0.56, 0.30, 0.80)
MATS = [
    dict(name='Armour', rough=0.32, coat=0.5, metallic=0.25),
    dict(name='Skin', rough=0.55, coat=0.1),
    dict(name='Cloth', rough=0.8, coat=0.0),
    dict(name='Suit', rough=0.65, coat=0.05),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.9),
    dict(name='Eye', color=(0.006, 0.004, 0.012), rough=0.03, coat=1.0),
    dict(name='Glow', color=PSI, emit=3.0, rough=0.3),
    dict(name='Aura', color=L(0.72, 0.52, 0.93), rough=0.6, coat=0.0, emit=0.45),   # constant: takes no paint
]
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

def plate(b, pts, radii, bone, c=SILVER, r=VIO, up=X, bend=-0.25, e0=0.72, **kw):
    """An armour plate: a flat tube whose edges carry the trim colour, also toward both ends."""
    def col(t, th, co):
        return mix(c, r, max(ss(e0, 0.95, abs(cos(th))), ss(0.14, 0.03, t), ss(0.86, 0.97, t)))
    b.tube(pts, radii, bone, col, up=up, bend=bend, **dict(dict(k=10, n=14, e=3.0, capk=0.5), **kw))

def crystal(b, c, normal, along, w, h, bone, depth=None, setting=True):
    """A faceted crystal (in a violet setting) lying on a surface: `along` is its long axis."""
    c, normal, along = V(c), V(normal).normalized(), V(along).normalized()
    depth = depth or w * 0.55
    if setting:
        b.tube([c - along * h * 1.25, c, c + along * h * 1.25], [(0.003, 0.003), (w * 1.3, depth * 0.45), (0.003, 0.003)],
               bone, VIO_D, up=normal, e=1.1, n=8, caps=(False, False))
    b.tube([c - along * h, c - along * h * 0.1, c + along * h], [(0.002, 0.002), (w, depth), (0.002, 0.002)], bone,
           lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th)) * (1 - abs(2 * t - 1))),
           up=normal, e=1.15, n=8, caps=(False, False), mat=GEMM)

def blend(b0, b1, lo=0.25, hi=0.75):
    """Vertex weights sliding from bone b0 to b1 along a tube."""
    return lambda t, co: [(b0, 1 - ss(lo, hi, t)), (b1, ss(lo, hi, t))]

def cloth(b, pts, radii, bones, up, bend=-0.2, hem=0.86, **kw):
    """A hanging robe panel: cream outside with a violet border and a pointed violet hem, violet lining inside."""
    def col(t, th, co):
        c = mix(CLOTH, CLOTH_D, 0.5 * sin(th * 3 + t * 5) ** 2 * ss(0.1, 0.5, t))
        c = mix(c, VIO, max(ss(0.80, 0.90, abs(cos(th))), ss(hem, hem + 0.06, t)))
        return mix(c, LINING, ss(-0.25, -0.6, sin(th)))
    b.tube(pts, radii, bones, col, up=up, bend=bend, mat=CLOTHM, **dict(dict(k=16, n=16, e=3.0, capk=0.4), **kw))

# ------------------------------------------------------------------ torso
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('throne', (0, 0, 0.75), (0, 0, 1.0), 'root')       # the levitation: everything hangs on it
    bone('pelvis', (0, 0, 1.02), (0, 0, 1.16), 'throne')
    bone('spine', (0, 0, 1.16), (0, 0, 1.36), 'pelvis')
    bone('chest', (0, 0, 1.36), (0, 0, 1.72), 'spine')
    bone('neck', (0.0, 0, 1.72), (0.02, 0, 1.82), 'chest')
    bone('head', (0.02, 0, 1.82), (0.02, 0, 2.25), 'neck')
    # seat and lap: dark trousers
    b.tube([(0.02, 0, 0.87), (0.02, 0, 0.94), (0.0, 0, 1.06), (0, 0, 1.18)],
           [(0.12, 0.13), (0.22, 0.20), (0.20, 0.15), (0.145, 0.11)], 'pelvis',
           lambda t, th, co: mix(SUIT, SILVER_D, ss(0.80, 0.88, t)), up=X, k=10, n=18, e=2.4, mat=SUITM)
    # belt with its buckle crystal
    b.tube([(0, 0, 1.085), (0, 0, 1.155)], [(0.198, 0.145), (0.176, 0.13)], 'pelvis',
           lambda t, th, co: mix(VIO, SILVER, ss(0.1, 0.5, t)), up=X, k=4, n=18, e=2.5)
    plate(b, [(0.15, 0, 1.19), (0.17, 0, 1.125), (0.15, 0, 1.05)], [(0.06, 0.02), (0.095, 0.03), (0.035, 0.02)], 'pelvis',
          c=SILVER_L, k=7, n=10)
    crystal(b, (0.202, 0, 1.125), (1, 0, 0.1), Z, 0.048, 0.075, 'pelvis')
    # abdomen: banded plates in front and behind, dark flanks
    def acol(t, th, co):
        band = mix(SILVER, SILVER_D, sin(t * pi * 3) ** 8)
        return mix(SUIT, band, ss(0.45, 0.6, abs(sin(th))))
    b.tube([(0, 0, 1.14), (0, 0, 1.21), (0, 0, 1.30), (0, 0, 1.40)],
           [(0.145, 0.11), (0.122, 0.098), (0.136, 0.106), (0.176, 0.128)], 'spine', acol, up=X, k=16, n=20, e=2.4,
           mod=lambda t, th: 1 + 0.05 * ss(0.4, 0.7, abs(sin(th))) * (1 - sin(t * pi * 3) ** 8),
           mat=lambda t, th: ARM if abs(sin(th)) > 0.5 else SUITM)
    for s in (1, -1):   # two small glowing studs on the abdomen, as in the keyframe
        b.side = s
        crystal(b, (0.108, 0.055, 1.27), (1, 0.3, 0), Z, 0.014, 0.022, 'spine', setting=False)
    b.side = 1
    # chest
    b.tube([(0, 0, 1.34), (0, 0, 1.43), (0, 0, 1.55), (0, 0, 1.65), (0, 0, 1.74)],
           [(0.17, 0.128), (0.22, 0.16), (0.24, 0.174), (0.225, 0.158), (0.13, 0.115)], 'chest',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.1, 0.4, t)), SUIT, ss(0.85, 1.0, abs(cos(th))) * ss(0.75, 0.4, t)),
           up=X, k=14, n=22, e=2.7)
    plate(b, [(0.14, 0, 1.38), (0.197, 0, 1.49), (0.207, 0, 1.61), (0.14, 0, 1.73)],
          [(0.085, 0.03), (0.17, 0.035), (0.185, 0.035), (0.11, 0.03)], 'chest', k=12, n=18, bend=-0.3)
    crystal(b, (0.252, 0, 1.56), (1, 0, 0.1), Z, 0.058, 0.10, 'chest')
    # V-shaped sternum plate pointing down at the belt, and two small crystals beside the big one
    plate(b, [(0.228, 0, 1.47), (0.208, 0, 1.39), (0.16, 0, 1.27)], [(0.10, 0.02), (0.07, 0.025), (0.015, 0.02)],
          'chest', c=SILVER_L, k=7, n=10)
    for s in (1, -1):
        b.side = s
        crystal(b, (0.222, 0.105, 1.62), (1, 0.45, 0.1), (0, -0.4, 1), 0.024, 0.04, 'chest')
    b.side = 1
    # the robe on the upper body: cream panels down both sides of the chest and across the back
    for s in (1, -1):
        b.side = s
        cloth(b, [(0.07, 0.15, 1.76), (0.175, 0.185, 1.58), (0.168, 0.20, 1.36), (0.15, 0.205, 1.14)],
              [(0.055, 0.02), (0.075, 0.022), (0.07, 0.02), (0.06, 0.018)], 'chest', up=(0.85, 0.5, 0), hem=2, k=12, n=12)
    b.side = 1
    cloth(b, [(-0.10, 0, 1.78), (-0.20, 0, 1.60), (-0.175, 0, 1.36), (-0.15, 0, 1.12)],
          [(0.15, 0.03), (0.24, 0.035), (0.215, 0.03), (0.20, 0.03)], blend('chest', 'pelvis', 0.5, 0.95), up=-X, hem=2, bend=-0.35, k=14, n=18)
    # standing collar, open in front and higher behind; the neck inside it
    b.tube([(0.0, 0, 1.70), (-0.01, 0, 1.77), (-0.035, 0, 1.85)], [(0.125, 0.12), (0.14, 0.135), (0.155, 0.148)], 'chest',
           lambda t, th, co: mix(mix(CLOTH, VIO, ss(0.75, 0.92, t)), SUIT, ss(0.985, 1.0, t)),
           up=(1, 0, 0.55), k=8, n=18, e=2.3, capk=-0.3, mat=CLOTHM)
    b.tube([(0.0, 0, 1.70), (0.02, 0, 1.86)], [(0.05, 0.055), (0.042, 0.048)], 'neck',
           lambda t, th, co: mix(SKIN_D, SKIN, 0.3 + 0.4 * abs(cos(th * 2))), up=X, k=9, n=10, mat=SKINM)

# ------------------------------------------------------------------ head
#     height above the chin, centre x, (half width, half depth); all in the profile's own units
_H = [(0.00, 0.075, (0.030, 0.035)), (0.045, 0.072, (0.058, 0.062)), (0.11, 0.058, (0.082, 0.095)),
      (0.19, 0.042, (0.102, 0.122)), (0.27, 0.026, (0.122, 0.148)), (0.35, 0.002, (0.146, 0.178)),
      (0.43, -0.03, (0.162, 0.208)), (0.50, -0.045, (0.158, 0.205)), (0.56, -0.05, (0.134, 0.176)),
      (0.603, -0.05, (0.096, 0.126)), (0.632, -0.05, (0.04, 0.052))]
HX, HY, HZ = 0.80, 0.84, 0.72     # the keyframe's head is a gaunt human-sized one: 0.455 tall, 0.27 wide
HEAD_Z = 1.795

def hp(x, y, z):
    """A point of the head profile's own frame (chin at z = 0) in model space."""
    return V((x * HX + 0.02, y * HY, HEAD_Z + z * HZ))

EYE_C, EYE_N = (0.150, 0.064, 0.288), V((0.88, 0.45, -0.10)).normalized()

def build_head(b):
    b.side = 1

    def hcol(t, th, co):
        c = mix(SKIN_D, SKIN, ss(0.0, 0.3, t))
        c = mix(c, SKIN_L, ss(0.5, 0.9, t) * ss(-0.2, 0.6, sin(th)))
        # sunken cheeks below the cheekbones, shadowed eye sockets
        dd = (V((co.x, abs(co.y), co.z)) - hp(0.12, 0.085, 0.15)).length
        c = mix(c, SKIN_D, ss(0.08, 0.025, dd) * 0.6)
        de = (V((co.x, abs(co.y), co.z)) - hp(*EYE_C)).length
        return mix(c, SKIN_D, ss(0.06, 0.02, de) * 0.8)
    b.tube([hp(cx, 0, z) for z, cx, _ in _H], [(r[0] * HY, r[1] * HX) for _, _, r in _H], 'head', hcol, up=X, k=28, n=24,
           mat=SKINM, capk=0.1)
    # long nose, thin mouth line, chin, forehead crystal
    b.tube([hp(0.168, 0, 0.33), hp(0.186, 0, 0.23), hp(0.176, 0, 0.175)], [(0.010, 0.010), (0.013, 0.017), (0.017, 0.013)],
           'head', mix(SKIN, SKIN_L, 0.3), up=X, mat=SKINM, n=8, k=7)
    b.blob(hp(0.150, 0, 0.115), (0, 0.034 * HY, 0), 0.005, 0.010, 'head', SUIT, up=X, mat=SKINM, n=6, k=6)
    b.blob(hp(0.118, 0, 0.035), (0, 0, 0.024), 0.026, 0.026, 'head', SKIN, up=X, mat=SKINM, n=8, k=6)
    crystal(b, hp(0.186, 0, 0.455), (1, 0, 0.25), (-0.25, 0, 1), 0.019, 0.04, 'head', depth=0.018)
    for s in (1, -1):
        b.side = s
        # eyes: narrow slanted slits glowing violet in dark sockets under a heavy brow
        c = hp(*EYE_C)
        lat = V((-EYE_N.y, EYE_N.x, 0.22)).normalized()
        b.blob(c - EYE_N * 0.006, lat * 0.036, 0.019, 0.010, 'head', mix(SKIN_D, SUIT, 0.6), up=EYE_N, n=10, k=8, mat=SKINM)
        b.blob(c + EYE_N * 0.002, lat * 0.027, 0.0105, 0.008, 'head', PSI, up=EYE_N, n=10, k=8, mat=GLOWM)
        # brow ridge above the eye (drawn down toward the nose), cheekbone below it
        b.tube([hp(0.172, 0.010, 0.318), hp(0.160, 0.066, 0.348), hp(0.095, 0.132, 0.345)], [(0.011, 0.011), (0.015, 0.014), (0.008, 0.008)],
               'head', mix(SKIN, SKIN_L, 0.4), up=(0.7, 0.6, 0.3), mat=SKINM, n=8, k=8)
        b.tube([hp(0.15, 0.045, 0.225), hp(0.12, 0.098, 0.215), hp(0.06, 0.122, 0.235)], [(0.010, 0.009), (0.015, 0.011), (0.008, 0.007)],
               'head', mix(SKIN, SKIN_L, 0.3), up=(0.6, 0.75, 0), mat=SKINM, n=8, k=8)
        # pointed ear
        b.tube([hp(0.0, 0.118, 0.24), hp(-0.03, 0.155, 0.30), hp(-0.095, 0.185, 0.40)], [(0.020, 0.010), (0.024, 0.010), (0.004, 0.004)],
               'head', lambda t, th, co: mix(SKIN_D, SKIN, ss(-0.3, 0.5, sin(th))), up=(0.3, 0.95, 0), mat=SKINM, n=8, k=9, e=1.6, capk=1.5)
        # raised veins over the cranium
        for pts in ([(0.13, 0.05, 0.42), (0.07, 0.085, 0.53), (-0.02, 0.07, 0.585), (-0.11, 0.05, 0.595)],
                    [(0.10, 0.12, 0.40), (0.02, 0.148, 0.47), (-0.07, 0.14, 0.50), (-0.14, 0.11, 0.46)]):
            b.tube([hp(*p) for p in pts], [0.003, 0.006, 0.005, 0.0025], 'head', SKIN_L, up=Y, mat=SKINM, n=6, k=10)
        b.blob(hp(0.190, 0.010, 0.178), (0.0, 0.0, 0.005), 0.0035, 0.004, 'head', SUIT, up=X, mat=SKINM, n=6, k=5)
    b.side = 1

# ------------------------------------------------------------------ halo: two floating crescents and three crystals
HC = V((-0.27, 0, 2.03))   # centre of the halo ring, in a plane behind the head

def hpt(a, r, dx=0.0):
    """Point of the halo ring of radius r at angle a (degrees from straight up, toward +Y)."""
    return HC + V((dx, sin(radians(a)) * r, cos(radians(a)) * r))

ARC = (17, 112, 0.40)                                 # first and last angle, ring radius (left crescent)
SHARDS = (('shardT', 0, 0.60, 0.062, 0.135), ('shardS', 92, 0.57, 0.052, 0.08))   # name, angle, radius, half width, half height

def build_halo(b):
    b.side = 1
    bone('halo', HC, HC + V((0, 0, 0.3)), 'chest')
    # the glow inside the ring: a thin lens, pale at the centre and violet at the rim
    b.blob(HC - X * 0.02, (0.014, 0, 0), 0.37, 0.37, 'halo',
           lambda t, th, co: mix(AURA_C, AURA_E, ss(0.05, 0.34, V((0, co.y, co.z - HC.z)).length)), up=Z, n=28, k=10, mat=AURAM)
    a0, a1, R = ARC
    am = (a0 + a1) / 2
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        bone('arc' + sfx, hpt(am, R * 0.6), hpt(am, R * 1.2), 'halo', s)
        angs = [a0 + (a1 - a0) * i / 8 for i in range(9)]
        wid = [0.004, 0.05, 0.08, 0.092, 0.096, 0.094, 0.088, 0.075, 0.045]
        rad = [R + 0.11, R + 0.035, R, R, R, R, R, R, R - 0.01]   # the upper tip flares outward into a horn

        def col(t, th, co):
            inner = ss(R - 0.03, R - 0.075, V((0, co.y, co.z - HC.z)).length)   # violet toward the ring's centre
            c = mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)))
            c = mix(c, VIO, 0.85 * inner)
            return mix(c, VIO_D, max(ss(0.06, 0.02, t), ss(0.94, 0.985, t)))
        b.tube([hpt(a, r) for a, r in zip(angs, rad)], [(w, 0.02 + w * 0.26) for w in wid], 'arc' + sfx, col,
               up=X, k=30, n=14, e=2.8, capk=1.0,
               mod=lambda t, th: 1 - 0.16 * max(ss(0.05, 0.0, abs(t - 0.40)), ss(0.05, 0.0, abs(t - 0.70))))
        for f0, f1 in ((0.16, 0.37), (0.44, 0.66), (0.74, 0.94)):   # glowing inlays along the inner edge
            aa = [a0 + (a1 - a0) * f for f in (f0, (f0 + f1) / 2, f1)]
            for dx in (0.03, -0.03):
                b.tube([hpt(a, R + 0.005, dx * 1.25) for a in aa], [(0.006, 0.005), (0.036, 0.018), (0.006, 0.005)],
                       'arc' + sfx, mix(GEM, GEM_L, 0.3), up=X, k=7, n=8, e=1.6, mat=GEMM)
        # the side crystal in a silver setting below the crescent
        name, a, r, w, h = SHARDS[1]
        bone(name + sfx, hpt(a, r), hpt(a, r + 0.15), 'halo', s)
        ax = hpt(a + 90, 1.0) - HC
        b.tube([hpt(a, r) - ax * h * 1.35, hpt(a, r), hpt(a, r) + ax * h * 1.35], [(0.004, 0.012), (w * 1.45, 0.02), (0.004, 0.012)],
               name + sfx, lambda t, th, co: mix(SILVER, VIO_D, ss(0.6, 0.95, abs(cos(th)))), up=X, k=7, n=8, e=1.2)
        for sx in (1, -1):
            crystal(b, hpt(a, r, 0.012 * sx), X * sx, ax, w, h, name + sfx, depth=w * 0.6, setting=False)
    b.side = 1
    name, a, r, w, h = SHARDS[0]
    bone(name, hpt(a, r), hpt(a, r + 0.15), 'halo')
    for sx in (1, -1):
        crystal(b, hpt(a, r), X * sx, Z, w, h, name, depth=w * 0.8, setting=False)

# ------------------------------------------------------------------ arms: wide sleeves, plated forearms, hands on the knees
SH, EL, WR = V((0, 0.335, 1.66)), V((0.0, 0.56, 1.335)), V((0.39, 0.535, 1.14))
HN, FT = V((0.485, 0.52, 1.105)), V((0.575, 0.51, 1.05))
FD = (WR - EL).normalized()
OUT_ = V((0.2, 0.9, 0.4)).normalized()      # the outer face of the forearm

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, ua, fa, ha, fi, sl = (n + sfx for n in ('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'sleeve'))
    bone(sh, (0, 0.18, 1.68), (0, 0.31, 1.72), 'chest', s)
    bone(ua, SH, EL, sh, s); bone(fa, EL, WR, ua, s); bone(ha, WR, HN, fa, s); bone(fi, HN, FT, ha, s)
    bone(sl, EL + V((0, 0.02, -0.02)), EL + V((-0.02, 0.05, -0.30)), ua, s)
    # pauldron: three layered plates sweeping out to a point, a crystal on the top one and one on the lame
    plate(b, [(0, 0.14, 1.79), (0, 0.28, 1.865), (0, 0.46, 1.845), (0, 0.61, 1.80), (0, 0.73, 1.85)],
          [(0.10, 0.028), (0.175, 0.034), (0.175, 0.034), (0.10, 0.028), (0.015, 0.012)], sh, up=(0, 0.35, 0.94), bend=-0.34, k=18, n=22, e=3.8)
    plate(b, [(0, 0.35, 1.795), (0, 0.52, 1.735), (0, 0.645, 1.62)], [(0.16, 0.028), (0.165, 0.03), (0.05, 0.022)], sh,
          up=(0, 0.8, 0.6), bend=-0.34, k=10, n=16, c=SILVER_D, e=3.4)
    plate(b, [(0, 0.43, 1.685), (0, 0.53, 1.605), (0, 0.55, 1.50)], [(0.135, 0.024), (0.13, 0.026), (0.045, 0.02)], sh,
          up=(0, 1, 0.2), bend=-0.36, k=8, n=14, e=3.0)
    crystal(b, (0.06, 0.385, 1.893), (0.4, 0.1, 1), (0, 1, -0.12), 0.062, 0.11, sh)
    crystal(b, (0.045, 0.56, 1.722), (0.3, 0.72, 0.62), (0, 0.66, -0.75), 0.042, 0.065, sh)
    b.blob(SH, (0, 0.03, -0.06), 0.085, 0.085, ua, CLOTH_D, mat=CLOTHM, n=12)
    # sleeve: cream, widening to the elbow, with a violet cuff and a pointed fall hanging below the elbow
    def scol(t, th, co):
        c = mix(CLOTH, CLOTH_D, 0.5 * sin(th * 2 + 1) ** 2)
        return mix(c, VIO, ss(0.86, 0.92, t))
    b.seg(SH, EL.lerp(SH, -0.12), [(0, (0.078, 0.082)), (0.5, (0.092, 0.10)), (0.9, (0.108, 0.118)), (1, (0.10, 0.11))], 12, ua, scol,
          up=X, n=16, e=2.2, mat=CLOTHM, capk=-0.25)
    cloth(b, [EL + V((0, 0.01, 0.03)), EL + V((-0.01, 0.045, -0.10)), EL + V((-0.02, 0.055, -0.22)), EL + V((-0.02, 0.05, -0.34))],
          [(0.105, 0.03), (0.10, 0.028), (0.075, 0.02), (0.008, 0.008)], blend(ua, sl, 0.15, 0.6), up=(-0.1, 1, 0.1), bend=-0.3, hem=0.8, k=12, n=14)
    b.blob(EL, (EL - SH).normalized() * 0.04, 0.06, 0.064, fa, SUIT, up=X, mat=SUITM)
    # vambrace with a large raised outer plate and its crystal
    b.seg(EL, WR, [(0, (0.056, 0.06)), (0.18, (0.076, 0.082)), (0.75, (0.07, 0.076)), (0.93, (0.066, 0.07)), (1, (0.056, 0.06))],
          12, fa, lambda t, th, co: mix(SILVER, VIO, max(ss(0.12, 0.04, t), ss(0.86, 0.94, t))), up=OUT_, n=16, e=2.5)
    plate(b, [EL.lerp(WR, t) + OUT_ * o for t, o in ((-0.12, 0.07), (0.25, 0.098), (0.62, 0.096), (0.98, 0.078))],
          [(0.06, 0.022), (0.098, 0.03), (0.092, 0.028), (0.05, 0.02)], fa, up=OUT_, bend=-0.28, k=11, n=14, e=3.6)
    crystal(b, EL.lerp(WR, 0.44) + OUT_ * 0.122, OUT_, FD, 0.05, 0.10, fa)
    b.tube([WR - FD * 0.03, WR + FD * 0.035], [(0.062, 0.066), (0.052, 0.054)], ha, VIO, up=OUT_, k=4, n=12, e=2.4)
    # hand: long bony fingers draped over the knee
    HU = V((0.1, 0.25, 0.96)).normalized()       # back of the hand
    b.blob(WR.lerp(HN, 0.55), (HN - WR) * 0.85, 0.064, 0.028, ha, SKIN, up=HU, mat=SKINM, n=10)
    fcol = lambda t, th, co: mix(SKIN, SKIN_D, 0.5 * sin(t * pi * 3) ** 6)
    side = (HN - WR).normalized().cross(HU)
    fd = (FT - HN).normalized()
    for o, ln, sp in ((-0.046, 0.16, -0.03), (-0.016, 0.19, -0.008), (0.016, 0.185, 0.01), (0.047, 0.155, 0.032)):
        p = HN + side * o
        b.tube([p - fd * 0.025, p + fd * ln * 0.5 + side * sp * 0.5 + HU * 0.006, p + fd * ln + side * sp - HU * 0.035],
               [0.019, 0.016, 0.0105], fi, fcol, k=8, n=7, mat=SKINM, capk=1.0, up=HU)
    p = WR.lerp(HN, 0.25) - side * 0.055
    b.tube([p, p + fd * 0.07 - side * 0.035, p + fd * 0.15 - side * 0.04 - HU * 0.025], [0.021, 0.018, 0.011], ha, SKIN, k=7, n=7,
           mat=SKINM, capk=1.0, up=HU)

# ------------------------------------------------------------------ legs, crossed (left shin in front and lower)
HIP, KNEE = V((0.03, 0.13, 1.02)), V((0.49, 0.52, 1.0))
ANKLE = {1: V((0.43, -0.19, 0.875)), -1: V((0.59, -0.17, 0.905))}   # in the leg's own (left-side) coordinates

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, shn, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    ANK = ANKLE[s]
    sd = (ANK - KNEE).normalized()
    TOE = ANK + V((-0.02, -0.17, -0.17))
    bone(th_, HIP, KNEE, 'pelvis', s); bone(shn, KNEE, ANK, th_, s); bone(ft, ANK, TOE, shn, s)
    td = (KNEE - HIP).normalized()
    b.seg(HIP, KNEE, [(0, (0.12, 0.115)), (0.4, (0.115, 0.105)), (0.85, (0.088, 0.084)), (1, (0.08, 0.078))], 12, th_,
          lambda t, th, co: mix(SUIT, mix(SUIT, VIO_D, 0.35), ss(0.0, 1.0, sin(th))), up=Z, n=16, e=2.2, mat=SUITM)
    # knee cap and the armoured shin
    b.blob(KNEE, td * 0.05, 0.084, 0.084, shn, SILVER_D, up=Z, n=12)
    plate(b, [KNEE + td * 0.02 + Z * 0.075 - sd * 0.07, KNEE + td * 0.075 + Z * 0.02, KNEE + td * 0.05 - Z * 0.07 + sd * 0.03],
          [(0.05, 0.03), (0.08, 0.036), (0.04, 0.028)], shn, c=SILVER_L, up=td, bend=-0.4, k=8, n=12, e=3.4)
    b.seg(KNEE, ANK, [(0, (0.074, 0.078)), (0.25, (0.088, 0.094)), (0.75, (0.07, 0.074)), (0.92, (0.072, 0.076)), (1, (0.062, 0.066))],
          12, shn, lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.2, -0.6, sin(th))), VIO, max(ss(0.84, 0.93, t), ss(0.1, 0.03, t))),
          up=X, n=16, e=2.5)
    plate(b, [KNEE.lerp(ANK, t) + X * o for t, o in ((0.14, 0.088), (0.45, 0.09), (0.85, 0.074))],
          [(0.045, 0.02), (0.06, 0.025), (0.038, 0.02)], shn, bend=-0.4, k=8, n=12)
    # boot hanging below the other knee: silver with a violet band and a dark sole
    fdn = (TOE - ANK).normalized()

    def bcol(t, th, co):
        c = mix(SILVER, VIO, ss(0.3, 0.38, t) * ss(0.52, 0.44, t))
        return mix(c, SILVER_L, ss(0.8, 1.0, t))
    b.blob(ANK, sd * 0.03, 0.07, 0.074, ft, VIO_D, up=X, n=12)
    b.tube([ANK - fdn * 0.02, ANK + fdn * 0.08, ANK + fdn * 0.18, ANK + fdn * 0.25],
           [(0.06, 0.066), (0.064, 0.072), (0.052, 0.058), (0.02, 0.026)], ft, bcol, up=X, k=10, n=14, e=2.8, capk=0.8)

# ------------------------------------------------------------------ the robe's skirts and the tabard
def build_robe(b):
    b.side = 1
    # tabard: from the belt forward over the crossed shins, then hanging to a point
    bone('tab1', (0.16, 0, 1.08), (0.68, 0, 0.99), 'pelvis')
    bone('tab2', (0.68, 0, 0.99), (0.71, 0, 0.62), 'tab1')
    bone('tab3', (0.71, 0, 0.62), (0.69, 0, 0.26), 'tab2')
    def tw(t, co):
        z = co.z
        a, c = ss(0.92, 0.80, z) * (1 if co.x > 0.57 else 0), ss(0.68, 0.50, z) * (1 if co.x > 0.57 else 0)
        return [('tab1', 1 - a), ('tab2', a - c), ('tab3', c)]
    def tcol(t, th, co):
        c = mix(CLOTH, CLOTH_D, 0.4 * ss(0.3, 1.0, abs(cos(th))))
        c = mix(c, VIO, max(ss(0.70, 0.80, abs(cos(th))), ss(0.86, 0.90, t)))
        c = mix(c, CLOTH_D, ss(0.03, 0.0, abs(abs(cos(th)) - 0.25)) * ss(0.3, 0.5, t) * 0.6)   # a fine inner line
        return mix(c, LINING, ss(-0.3, -0.7, sin(th)))
    b.tube([(0.165, 0, 1.085), (0.42, 0, 1.035), (0.655, 0, 1.005), (0.72, 0, 0.93), (0.725, 0, 0.75), (0.72, 0, 0.52), (0.705, 0, 0.34),
            (0.70, 0, 0.24)],
           [(0.085, 0.016), (0.10, 0.016), (0.105, 0.018), (0.105, 0.018), (0.10, 0.016), (0.105, 0.016), (0.11, 0.016), (0.012, 0.01)],
           tw, tcol, up=(0.8, 0, 0.6), k=30, n=14, e=3.2, capk=0.5, mat=CLOTHM)
    # back skirt: one broad pointed panel
    bone('robeB1', (-0.16, 0, 1.10), (-0.40, 0, 0.74), 'pelvis')
    bone('robeB2', (-0.40, 0, 0.74), (-0.50, 0, 0.26), 'robeB1')
    cloth(b, [(-0.15, 0, 1.16), (-0.30, 0, 0.99), (-0.41, 0, 0.74), (-0.47, 0, 0.48), (-0.50, 0, 0.22)],
          [(0.19, 0.03), (0.30, 0.03), (0.34, 0.028), (0.30, 0.024), (0.015, 0.012)], blend('robeB1', 'robeB2', 0.35, 0.7), up=(-1, 0, -0.2),
          bend=-0.3, k=18, n=20)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        # side skirt: from the hip out over the back of the thigh, hanging long behind the knee
        bone('robeS1' + sfx, (-0.08, 0.20, 1.10), (-0.13, 0.52, 0.80), 'pelvis', s)
        bone('robeS2' + sfx, (-0.13, 0.52, 0.80), (-0.20, 0.60, 0.18), 'robeS1' + sfx, s)
        cloth(b, [(-0.06, 0.17, 1.16), (-0.09, 0.40, 1.02), (-0.13, 0.54, 0.80), (-0.17, 0.61, 0.50), (-0.21, 0.62, 0.14)],
              [(0.14, 0.03), (0.20, 0.03), (0.215, 0.028), (0.18, 0.024), (0.015, 0.012)], blend('robeS1' + sfx, 'robeS2' + sfx, 0.35, 0.7),
              up=(-0.35, 0.9, 0.2), bend=-0.3, k=18, n=18)
        # front skirt: the open coat's edge lying over the knee and falling outside it
        bone('robeF1' + sfx, (0.14, 0.24, 1.10), (0.30, 0.61, 1.00), 'pelvis', s)
        bone('robeF2' + sfx, (0.30, 0.61, 1.00), (0.27, 0.69, 0.30), 'robeF1' + sfx, s)
        cloth(b, [(0.15, 0.20, 1.15), (0.22, 0.38, 1.125), (0.29, 0.57, 1.075), (0.305, 0.665, 0.92), (0.29, 0.69, 0.62), (0.27, 0.68, 0.30)],
              [(0.06, 0.02), (0.09, 0.022), (0.105, 0.022), (0.11, 0.022), (0.105, 0.02), (0.012, 0.01)],
              blend('robeF1' + sfx, 'robeF2' + sfx, 0.45, 0.7), up=(0.3, 0.7, 0.66), bend=-0.2, k=20, n=16)
    b.side = 1

# ------------------------------------------------------------------ floating trident ornaments
OC = V((0.12, 0.93, 0.90))                       # centre of the ornament's crystal
OA = V((0, 0.36, -0.93)).normalized()           # its long axis: down and outward
OL = (X * cos(radians(25)) - OA.cross(X).normalized() * sin(radians(25))).normalized()   # across: forward and a little outward
O = lambda t, n=0.0: OC + OA * t + OL * n       # t along the axis, n across

def build_ornament(b, s):
    b.side = s
    name = 'orn' + ('.L' if s > 0 else '.R')
    bone(name, O(-0.3), O(0.3), 'throne', s)
    nrm = OA.cross(OL).normalized()
    sil = lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0, 1, sin(th))), VIO, ss(0.75, 0.97, abs(cos(th))))
    # the body: a kite-shaped silver plate holding the crystal, a long centre spike below it
    b.tube([O(-0.20), O(-0.06), O(0.10), O(0.30), O(0.62)], [(0.02, 0.018), (0.09, 0.026), (0.075, 0.026), (0.035, 0.022), (0.003, 0.004)],
           name, sil, up=nrm, k=16, n=12, e=2.6, capk=1.5)
    for sy in (1, -1):
        crystal(b, O(0.0) + nrm * 0.022 * sy, nrm * sy, OA, 0.05, 0.11, name, depth=0.03)
    # two prongs that leave the shoulders of the plate, bow outward and run down to points
    for sn in (1, -1):
        b.tube([O(-0.10, 0.07 * sn), O(-0.04, 0.155 * sn), O(0.12, 0.17 * sn), O(0.30, 0.135 * sn), O(0.47, 0.15 * sn)],
               [(0.03, 0.018), (0.04, 0.02), (0.036, 0.018), (0.026, 0.015), (0.003, 0.004)], name, sil, up=nrm, k=14, n=10, e=2.6, capk=1.5)
        b.tube([O(0.02, 0.13 * sn), O(0.12, 0.137 * sn), O(0.22, 0.12 * sn)], [(0.004, 0.004), (0.014, 0.022), (0.004, 0.004)],
               name, mix(GEM, GEM_L, 0.3), up=nrm, k=7, n=8, e=1.6, mat=GEMM)
    # finial: a stem, a collar and a small crystal on top
    b.tube([O(-0.18), O(-0.30)], [0.014, 0.012], name, SILVER_D, k=3, n=8)
    b.tube([O(-0.235), O(-0.265)], [(0.045, 0.02), (0.045, 0.02)], name, SILVER_L, up=nrm, k=3, n=10, e=2.6, capk=0.4)
    for sy in (1, -1):
        crystal(b, O(-0.35), nrm * sy, OA, 0.028, 0.055, name, depth=0.024, setting=False)

def build(b):
    build_torso(b)
    build_head(b)
    build_halo(b)
    for s in (1, -1):
        build_leg(b, s)
    build_robe(b)
    for s in (1, -1):
        build_arm(b, s)
        build_ornament(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
WALK_FRAMES, ATTACK_FRAMES = 48, 24
TRAVEL = 2.4      # ground covered per hover cycle (2 seconds)

def drift(fk, w, flare=0.0, lag=0.0):
    """What floats on its own: the halo breathes and bobs, the ornaments trail behind. flare pushes the halo outward,
    lag (0..1) is how far the ornaments and halo hang back from a forward glide."""
    fk['halo'] = (Rx(d(1.5) * sin(w)), (-0.03 * lag, 0, 0.022 * sin(w - 1.0)))
    a0, a1, R = ARC
    am = d((a0 + a1) / 2)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        out = V((0, s * sin(am), cos(am)))
        fk['arc' + sfx] = (Rx(-s * d(2.5) * sin(w + 0.6) - s * d(9) * flare), out * (0.014 * sin(2 * w + s) + 0.15 * flare))
        a = d(SHARDS[1][1])
        fk['shardS' + sfx] = (Rx(s * d(8) * sin(w + 1.0)), V((0, s * sin(a), cos(a))) * (0.02 * sin(2 * w + 2.5 + s) + 0.24 * flare))
    fk['shardT'] = (Rx(d(6) * sin(w)), (0, 0, 0.025 * sin(2 * w + 1.4) + 0.24 * flare))

def walk(f):
    """Hover glide: the whole figure tilts into the motion and bobs slowly; skirts, tabard, sleeves and the floating
    ornaments trail behind with a delayed sway; head and hands have small motion of their own."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    fk = {
        'throne': (Ry(d(6.0) + d(1.3) * sin(w + 0.6)) @ Rx(d(1.2) * sin(w)), (0, 0, 0.05 * sin(w))),
        'spine': (Ry(-d(2.0)),),
        'chest': (Ry(-d(1.5) + d(1.0) * sin(w + 1.0)),),
        'neck': (Ry(-d(1.5)),),
        'head': (Ry(-d(2.0) + d(1.6) * sin(w + 2.0)) @ Rz(d(2.5) * sin(w + 0.4)),),
        'tab2': (Ry(d(4) + d(2.5) * sin(2 * w)),),
        'tab3': (Ry(d(13) + d(6) * sin(2 * w - 0.8)),),
        'robeB1': (Ry(d(8) + d(3) * sin(2 * w + 0.3)),),
        'robeB2': (Ry(d(11) + d(6) * sin(2 * w - 0.6)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.5 * s
        fk['robeS1' + sfx] = (Ry(d(7) + d(3) * sin(2 * w + 0.8 + ph)) @ Rx(s * d(2) * sin(2 * w + ph)),)
        fk['robeS2' + sfx] = (Ry(d(11) + d(6) * sin(2 * w - 0.2 + ph)),)
        fk['robeF1' + sfx] = (Ry(d(2)),)
        fk['robeF2' + sfx] = (Ry(d(13) + d(6) * sin(2 * w - 0.9 + ph)) @ Rx(-s * d(2) * sin(2 * w + ph)),)
        fk['sleeve' + sfx] = (Ry(d(11) + d(5) * sin(2 * w - 0.4 + ph)),)
        fk['uarm' + sfx] = (Rx(s * d(1.2) * sin(w + 1.0)),)
        fk['fingers' + sfx] = (Ry(d(3) * sin(2 * w + ph)),)
        fk['orn' + sfx] = (Ry(d(10) + d(5) * sin(w - 0.9)) @ Rx(s * d(4) * sin(w + ph)),
                           (-0.07 + 0.025 * sin(w - 1.2), 0, 0.04 * sin(w - 1.5 + ph)))
    drift(fk, w, lag=1.0)
    return fk, planted, {}

GATHER, LAUNCH = 5.0, 12.0   # pose frames: the hand is up and the energy starts to gather; the bolt leaves the palm

def attack(f):
    """Psi-Bolt: the right hand rises beside the head and is drawn back while the elder leans away (0-8), the energy
    gathers in front of the palm and the halo flares (5-11), the arm thrusts forward and the bolt leaves at 12; the
    figure rocks forward, the ornaments swing after the bolt, and everything is back in the rest pose at 24."""
    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    twist = c([(8, -10, 's'), (11, -12, 's'), (13, 9, 'i'), (16, 6, 's')])
    lean = c([(8, -5, 's'), (11, -7, 's'), (13, 8, 'i'), (16, 6, 's')])
    fk = {
        'throne': (Ry(d(lean)), (c([(8, -0.05, 's'), (11, -0.08, 's'), (13, 0.10, 'i'), (16, 0.08, 's')]), 0,
                                 c([(8, 0.05, 's'), (11, 0.07, 's'), (13, -0.03, 'i'), (16, -0.02, 's')]))),
        'chest': (Rz(d(twist)),),
        'neck': (Rz(-d(twist * 0.5)),),
        'head': (Rz(-d(twist * 0.4)) @ Ry(d(c([(8, -4, 's'), (11, -6, 's'), (13, 7, 'i'), (16, 4, 's')]))),),
        'uarm.L': (Rz(-d(twist)),),          # the left hand stays on its knee
    }
    ua = c([(8, -78, 's'), (11, -84, 's'), (13, -116, 'i'), (16, -104, 's')])
    fa = c([(8, -34, 's'), (11, -40, 's'), (13, 58, 'i'), (16, 48, 's')])
    fk['shoulder.R'] = (Ry(d(ua * 0.12)),)
    fk['uarm.R'] = (Ry(d(ua * 0.88)) @ Rz(-d(twist)) @ Rx(-d(c([(8, 10, 's'), (13, 14, 'i'), (16, 10, 's')]))),)
    fk['farm.R'] = (Ry(d(fa)),)
    fk['hand.R'] = (Ry(d(c([(8, 18, 's'), (11, 20, 's'), (13, -38, 'i'), (16, -25, 's')]))),)
    fk['fingers.R'] = (Ry(d(c([(8, 30, 's'), (11, 38, 's'), (13, -28, 'i'), (16, -15, 's')]))),)
    fk['sleeve.R'] = (Ry(-d(ua * 0.9) + d(c([(8, -8, 's'), (13, 16, 'i'), (17, -6, 's'), (20, 3, 's')]))),)
    sway = c([(8, -6, 's'), (11, -4, 's'), (13.5, 13, 'i'), (17, -5, 's'), (20, 2, 's')])   # hanging cloth follows the rocking, late
    for n, k in (('tab2', 0.4), ('tab3', 1.0), ('robeB1', 0.5), ('robeB2', 1.0)):
        fk[n] = (Ry(d(sway * k)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['robeS1' + sfx] = (Ry(d(sway * 0.5)),)
        fk['robeS2' + sfx] = (Ry(d(sway)),)
        fk['robeF2' + sfx] = (Ry(d(sway)),)
        if s > 0:
            fk['sleeve' + sfx] = (Ry(d(sway * 0.8)),)
        fk['orn' + sfx] = (Ry(d(c([(8, 6, 's'), (11, 10, 's'), (13.5, -40, 'i'), (17, -22, 's')]))) @ Rx(s * d(c([(11, -8, 's'), (13.5, 6, 'i')]))),
                           (c([(8, -0.05, 's'), (11, -0.10, 's'), (13.5, 0.30, 'i'), (17, 0.16, 's')]), 0,
                            c([(8, 0.06, 's'), (11, 0.12, 's'), (13.5, 0.22, 'i'), (17, 0.12, 's')])))
    flare = c([(4, 0.0, 's'), (11, 1.0, 'i'), (13.5, -0.25, 'o'), (17, 0.05, 's')])
    drift(fk, 2 * pi * f / ATTACK_FRAMES, flare)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect: the gathering glow and the bolt
SPEED = 0.60          # units per frame
_launch = {}

def _palm():
    """The point just in front of the raised right palm at the current frame."""
    pb = bpy.data.objects['cerebral_elderRig'].pose.bones['fingers.R']
    return pb.head.lerp(pb.tail, 0.3) + X * 0.13 + Z * 0.02

def _origin(f):
    if 'p' not in _launch:      # every part of the bolt starts where the palm is at the launch frame
        sc = bpy.context.scene
        sc.frame_set(int(LAUNCH + 2))        # the arm is fully stretched one frame after the release
        _launch['p'] = _palm()
        sc.frame_set(int(f), subframe=f - int(f))
    return _launch['p']

def ray(a0, plane):
    """One streak of energy drawn into the palm: a spoke that turns and shortens around the gathering point."""
    def seg(f):
        u = min(1.0, (f - (GATHER + 1)) / (LAUNCH - GATHER))
        a = radians(a0 + 150 * u)
        r = 0.55 * (1 - u) ** 1.3 + 0.05
        p = _palm()
        return p + plane(a) * r * 0.45, p + plane(a) * r
    return seg

def orb(plane, a0):
    """The gathered energy: a short spoke spinning fast sweeps a disc that grows until the launch."""
    def seg(f):
        u = (f - (GATHER + 3)) / (LAUNCH - GATHER - 2)
        a = radians(a0 + 400 * u * (LAUNCH - GATHER - 2))
        p = _palm()
        return p, p + plane(a) * (0.03 + 0.12 * u)
    return seg

def petal(a0, r):
    """One ray of the launch flash, swept in a frame around the launch point."""
    def seg(f):
        a = radians(a0 + 26 * ((f - (FIRE - 0.5)) / 1.25 * 2 - 1))
        c = _origin(f) + X * 0.10
        return c, c + V((0.25, cos(a), sin(a))).normalized() * r
    return seg

def wing(axis, nose=0.34, tail=0.5):
    """One fin of the flying bolt: the ribbon swept by a slanted edge from the point back to a barb."""
    def seg(f):
        p = _origin(f) + X * SPEED * (f - FIRE)
        return p + V(axis) - X * tail, p + X * nose
    return seg

XZ = lambda a: V((cos(a), 0, sin(a)))
YZ = lambda a: V((0, cos(a), sin(a)))
G0, G1 = GATHER + 1, LAUNCH + 1
FIRE = LAUNCH + 2      # scene frame at which the bolt is free of the stretched arm
FX = dict(clip='Attack', color=PSI, trails=
          [dict(seg=ray(a0, pl), window=(G0, G1 + 0.25), reach=1.0, sparks=0.10, fade=2.5) for a0, pl in ((0, XZ), (120, XZ), (240, XZ), (60, YZ), (180, YZ), (300, YZ))]
          + [dict(seg=orb(pl, a0), window=(G0 + 2, G1 + 0.75), reach=1.0, sparks=0.0, fade=2.0, color=CORE) for pl, a0 in ((XZ, 0), (YZ, 90))]
          + [dict(seg=petal(a0, r), window=(FIRE - 0.5, FIRE + 0.75), reach=0.85, sparks=0.0, fade=3.0, color=CORE)
             for a0, r in ((0, 0.42), (60, 0.30), (120, 0.42), (180, 0.30), (240, 0.42), (300, 0.30))]
          + [dict(seg=wing(ax), window=(FIRE, FIRE + 7.5), reach=1.0, sparks=sp, fade=4.0, spark_size=1.5)
             for ax, sp in (((0, 0, 0.17), 0.06), ((0, 0, -0.17), 0.06), ((0, 0.17, 0), 0.0), ((0, -0.17, 0), 0.0))]
          + [dict(seg=wing(ax, 0.40, 0.25), window=(FIRE, FIRE + 7.5), reach=1.0, sparks=0.0, fade=2.0, color=CORE)
             for ax in ((0, 0, 0.07), (0, 0, -0.07), (0, 0.07, 0), (0, -0.07, 0))])

UNIT = dict(
    slug='cerebral_elder',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/cerebral_elder_idle.png',
    describe='a gaunt grey-violet alien elder with a large bald veined head, floating cross-legged in the lotus position, in silver-white plate armour and long cream robes with violet trim and violet crystals, a halo of silver arcs and violet crystals behind his head and a floating silver trident-shaped crystal ornament at each side',
    paint_style='polished silver-white armour plates with violet trim lines and faceted violet crystal insets, cream robe cloth with violet borders and soft folds, dark grey-violet trousers and undersuit, wrinkled pale grey-violet skin with raised veins on the skull, dark glossy eyes with a violet glint.',
    build=build,
    materials=MATS,
    limb_bones=('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'sleeve', 'orn'),
    legs=[],
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=FX,
    frame=((0.08, 0, 1.42), 2.05),   # the figure fills the picture; the kit would frame the full halo-to-hem height
)
run(UNIT, __file__)
