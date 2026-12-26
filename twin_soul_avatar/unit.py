"""Twin-Soul Avatar (cosmic_enclave): two merged psionic adepts as one hovering figure of violet energy with two
faces and flame hair, held in silver plate with violet trim and crystals, long two-pronged gauntlets and loose
armour shards floating around it. Run: ../kit/unit.sh twin_soul_avatar nopaint stills clip=Walk fast"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *

# ------------------------------------------------------------------ framing and bloom
FRAME = ((-0.02, 0.0, 1.86), 2.8)    # the whole figure with hair and shards, about three quarters of the game still
_play, _aim, _cur = K.play, K.aim, {}

def play(arm, name):
    _cur['clip'] = name
    _play(arm, name)

def aim(cam, direction, target, scale):
    if _cur.get('clip') == 'Attack':     # the pulse flies 1.6 units ahead: room in front of the figure for it and its splash
        target, scale = V(target) + V((1.1, 0, 0)), scale * 1.25
    _aim(cam, direction, target, scale)
K.play, K.aim = play, aim

def violet_bloom(path):
    """The kit's bloom limited to saturated, bright violet pixels: the emissive body gets a soft halo, the steel
    armour and the ground stay crisp."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    violet = np.clip((bl - g * 1.25) / 0.15, 0, 1) * np.clip((r - g * 1.08) / 0.10, 0, 1)
    bright = a * np.clip((a.max(2, keepdims=True) - 0.70) / 0.3, 0, 1) * violet
    w = a.shape[1] / 900.0
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rad * w))).astype(np.float32) / 255 * k
               for rad, k in ((6, 0.18), (18, 0.25), (45, 0.28)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

def _bloom_written(scene, *_):
    """Stills and every clip frame get the halo as they are written (the kit blooms only frames of the effect clip);
    the flat paint reference views do not."""
    fp = bpy.path.abspath(scene.render.filepath)
    path = fp if fp.endswith('.png') else scene.render.frame_path(frame=scene.frame_current)
    name = os.path.basename(path)
    if os.path.exists(path) and (name.startswith('still_') or os.path.basename(os.path.dirname(path)) == 'frames'):
        violet_bloom(path)

bpy.app.handlers.render_write.append(_bloom_written)
K.bloom = lambda path: None      # done by the handler above, once

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.66, 0.68, 0.76); SILVER_D = L(0.44, 0.45, 0.56); SILVER_L = L(0.88, 0.90, 0.97)
TRIM = L(0.42, 0.16, 0.62); TRIM_D = L(0.30, 0.12, 0.46)
# energy: deep violet at the limbs, magenta-violet on the trunk, white-violet at the core
EN = L(0.62, 0.10, 0.95); EN_L = L(1.0, 0.80, 1.0); EN_D = L(0.34, 0.08, 0.80); EN_P = L(0.90, 0.16, 0.86)
GEM = L(0.50, 0.05, 0.92); GEM_L = L(0.85, 0.40, 1.0)
PSI = (0.42, 0.11, 1.0); CORE = (0.85, 0.62, 1.0); WHITE = (0.95, 0.86, 1.0)
ARM, ENM, GEMM, GLOWM, FLAME = range(5)
MATS = [
    dict(name='Armour', rough=0.34, coat=0.5, metallic=0.1, emit=0.10),
    dict(name='Energy', rough=0.6, coat=0.0, emit=0.8),
    dict(name='Crystal', rough=0.10, coat=1.0, emit=1.1),
    dict(name='Glow', color=WHITE, emit=4.0, rough=0.3),
    dict(name='Flame', rough=0.6, coat=0.0, emit=0.75),
]

# painted look: plasma, flame and crystals are self-lit, so most of the sun's share is taken out of their base colour
# (otherwise the pale painted faces and hair burn out to white); name -> (base colour factor, emission strength)
SELF_LIT = {'Energy': (0.40, 0.62), 'Flame': (0.40, 0.62), 'Crystal': (0.55, 0.55)}
_use_atlas = K.use_atlas

def use_atlas(ob):
    _use_atlas(ob)
    for m in ob.data.materials:
        if m.name not in SELF_LIT:
            continue
        k, e = SELF_LIT[m.name]
        nt = m.node_tree
        p = nt.nodes['Principled BSDF']
        src = p.inputs['Base Color'].links[0].from_socket
        mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        mul.inputs['B'].default_value = (k, k, k, 1)
        nt.links.new(src, mul.inputs['A'])
        nt.links.new(mul.outputs['Result'], p.inputs['Base Color'])
        p.inputs['Emission Strength'].default_value = e
K.use_atlas = use_atlas

X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians
HEART = V((0.24, 0, 2.20))     # the bright core behind the chest crystal
HEADC = V((0.05, 0, 2.78))

def energy(t, th, co):
    """The body: violet, paler and pinker toward the core, bluer toward the limbs, mottled like plasma."""
    r = (co - HEART).length
    c = mix(EN, EN_D, ss(0.45, 1.25, r))                      # deeper toward hands and feet
    c = mix(c, EN_P, 0.6 * sin(co.x * 17 + co.z * 11) ** 2 * sin(co.y * 13 - co.z * 7) ** 2)
    c = mix(c, EN_P, ss(0.75, 0.30, r) * 0.6)                 # magenta around the chest
    c = mix(c, EN_L, ss(0.36, 0.06, r) * 0.8)                 # white-violet core
    return mix(c, mix(EN_P, EN_L, 0.45), ss(0.45, 0.15, (co - HEADC).length) * 0.2)

def plate(b, pts, radii, bone, c=SILVER, r=TRIM_D, up=X, bend=-0.25, e0=0.78, ends=True, **kw):
    """An armour plate: a flat tube, lighter on its outer face, with the trim colour along its edges and ends."""
    def col(t, th, co):
        f = ss(e0, e0 + 0.10, abs(cos(th)) ** 0.7) if e0 < 1 else 0.0
        if ends:
            f = max(f, ss(0.14, 0.07, t), ss(0.86, 0.93, t))
        base = mix(mix(c, SILVER_L, ss(0.2, 1.0, sin(th)) * 0.5), SILVER_D, ss(-0.2, -1.0, sin(th)) * 0.6)
        return mix(base, r, f)
    b.tube(pts, radii, bone, col, up=up, bend=bend, **dict(dict(k=10, n=18, e=3.0, capk=0.5), **kw))

def crystal(b, c, normal, along, w, h, bone, depth=None, setting=True):
    """A faceted crystal in a violet setting lying on a surface: `along` is its long axis."""
    c, normal, along = V(c), V(normal).normalized(), V(along).normalized()
    w, h = w * 1.15, h * 1.6
    depth = depth or w * 0.55
    if setting:
        b.tube([c - along * h * 1.3, c, c + along * h * 1.3], [(0.003, 0.003), (w * 1.4, depth * 0.45), (0.003, 0.003)],
               bone, TRIM, up=normal, e=1.1, n=8, caps=(False, False))
    b.tube([c - along * h, c - along * h * 0.1, c + along * h], [(0.002, 0.002), (w, depth), (0.002, 0.002)], bone,
           lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th)) * (1 - abs(2 * t - 1))),
           up=normal, e=1.15, n=8, caps=(False, False), mat=GEMM)

def flake(b, c, along, face, w, h, bone):
    """A loose armour shard: a flat silver lozenge with a violet edge."""
    c, along = V(c), V(along).normalized()
    b.tube([c - along * h, c - along * h * 0.15, c + along * h], [(0.003, 0.003), (w, 0.014), (0.003, 0.003)], bone,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.6), TRIM_D, ss(0.72, 0.92, abs(cos(th)))),
           up=face, e=1.25, n=8, caps=(False, False))

def bolt(b, pts, bone, r=0.010):
    """A thread of white lightning."""
    b.tube(pts, [r] + [r * 0.8] * (len(pts) - 2) + [r * 0.3], bone, WHITE, n=5, mat=GLOWM, capk=1.0)

def blend(b0, b1, lo, hi):
    """Vertex weights sliding from bone b0 to b1 with height."""
    return lambda t, co: [(b0, 1 - ss(lo, hi, co.z)), (b1, ss(lo, hi, co.z))]

# ------------------------------------------------------------------ torso
#        z,     (half width, half depth), centre x
TORSO = [(1.50, (0.19, 0.15), 0.00), (1.62, (0.27, 0.19), 0.00), (1.78, (0.215, 0.16), 0.01), (1.92, (0.205, 0.155), 0.02),
         (2.08, (0.29, 0.20), 0.04), (2.26, (0.36, 0.225), 0.04), (2.40, (0.31, 0.19), 0.02), (2.50, (0.14, 0.12), 0.00)]
TP = cr([(cx, 0, z) for z, _, cx in TORSO], 25)
TR = cr([(r[0] * 1.14, r[1] * 1.08) for _, r, _ in TORSO], 25)

def surf(z, phi, k=1.07):
    """A point just outside the torso at height z; phi is the angle from straight ahead toward the left."""
    for i in range(len(TP) - 1):
        if z <= TP[i + 1].z:
            break
    f = max(0.0, min(1.0, (z - TP[i].z) / (TP[i + 1].z - TP[i].z)))
    p, r = TP[i].lerp(TP[i + 1], f), TR[i].lerp(TR[i + 1], f)
    return V((p.x + r[1] * cos(phi) * k, r[0] * sin(phi) * k, z))

def snorm(z, phi):
    return (surf(z, phi, 1.2) - surf(z, phi, 1.0)).normalized()

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hips', (0, 0, 1.62), (0, 0, 1.86), 'root')
    bone('chest', (0, 0, 1.86), (0, 0, 2.45), 'hips')
    tw = blend('hips', 'chest', 1.74, 1.98)
    b.tube(TP, TR, tw, energy, up=X, n=22, e=2.3, mat=ENM, capk=0.4)
    # chest crystal over the core, and the lightning that runs out of it
    crystal(b, surf(2.20, 0, 1.10), X, Z, 0.075, 0.105, 'chest')
    for z in (2.08, 1.96):   # rib bands, pointed toward the middle
        for s in (1, -1):
            b.side = s
            plate(b, [surf(z + 0.08, 1.75), surf(z + 0.03, 1.1), surf(z - 0.05, 0.42)],
                  [(0.03, 0.01), (0.04, 0.012), (0.012, 0.006)], 'chest', up=snorm(z, 1.0), bend=-0.1, k=9, n=14)
    for s in (1, -1):
        b.side = s
        # collar plate from the shoulder down to the crystal, and the pectoral plate under it
        plate(b, [surf(2.44, 1.35, 1.12), surf(2.40, 0.75, 1.12), surf(2.31, 0.33, 1.14)],
              [(0.06, 0.02), (0.085, 0.025), (0.03, 0.014)], 'chest', up=snorm(2.38, 0.7) + Z * 0.5, bend=-0.15)
        plate(b, [surf(2.27, 1.5, 1.08), surf(2.22, 1.0, 1.10), surf(2.14, 0.62, 1.10), surf(2.07, 0.36, 1.08)],
              [(0.05, 0.018), (0.095, 0.026), (0.085, 0.024), (0.02, 0.01)], 'chest', up=snorm(2.2, 0.8), bend=-0.18)
        # back plate
        plate(b, [surf(2.42, 2.6, 1.08), surf(2.24, 2.5, 1.08), surf(2.02, 2.75, 1.08)],
              [(0.09, 0.02), (0.13, 0.025), (0.04, 0.012)], 'chest', up=snorm(2.2, 2.6), bend=-0.2)
        bolts = ([(2.16, 0.30), (2.06, 0.62), (2.00, 0.50), (1.90, 0.80), (1.80, 0.66)],
                 [(2.10, 0.12), (1.98, 0.24), (1.88, 0.10), (1.78, 0.30), (1.70, 0.16)],
                 [(2.30, 0.30), (2.36, 0.52), (2.33, 0.80)])
        for bl in bolts:
            bolt(b, [surf(z, phi, 1.05) for z, phi in bl], tw)
    b.side = 1
    # spine ridge
    plate(b, [surf(2.44, pi, 1.1), surf(2.2, pi, 1.12), surf(1.9, pi, 1.1)], [(0.05, 0.02), (0.07, 0.03), (0.02, 0.012)],
          'chest', up=-X, bend=-0.1)
    # belt: a band with a buckle crystal and a pointed plate hanging front and back
    b.tube([(0, 0, 1.585), (0, 0, 1.64), (0.005, 0, 1.71)], [(0.325, 0.222), (0.335, 0.227), (0.29, 0.20)], 'hips',
           lambda t, th, co: mix(mix(SILVER, SILVER_L, 0.3 + 0.3 * sin(th)), TRIM, max(ss(0.2, 0.06, t), ss(0.8, 0.94, t))),
           up=X, n=22, e=2.3, k=7, caps=(False, False))
    plate(b, [(0.23, 0, 1.76), (0.26, 0, 1.63), (0.23, 0, 1.40)], [(0.10, 0.03), (0.115, 0.035), (0.012, 0.012)],
          'hips', up=X, bend=-0.18, e=2.4)
    crystal(b, (0.30, 0, 1.63), X, Z, 0.055, 0.075, 'hips')
    plate(b, [(-0.215, 0, 1.74), (-0.245, 0, 1.60), (-0.225, 0, 1.36)], [(0.11, 0.03), (0.13, 0.035), (0.012, 0.012)],
          'hips', up=-X, bend=-0.2, e=2.4)
    for s in (1, -1):   # hip plates over the leg roots
        b.side = s
        plate(b, [(0.02, 0.31, 1.70), (0.03, 0.385, 1.56), (0.03, 0.38, 1.40)], [(0.13, 0.025), (0.15, 0.03), (0.03, 0.012)],
              'hips', up=(0.15, 1, 0.1), bend=-0.25)

# ------------------------------------------------------------------ head: two faces, one skull, flame hair
HC = V((0.0, 0, 2.77))
YAW = d(20)
FACE = V((0, 0.085, 0))   # each face sits beside the middle and looks a little outward
HS = 1.25      # the head is a quarter larger than life so the two faces read from the game camera

TURN = d(-24)  # the head is turned toward the game camera (front right), so that it sees both faces
_face = {}

def face_axes(s):
    """Sets the face fp() builds (s = 1 left, -1 right; in the builder's mirrored space) and returns its forward
    and left axes."""
    a = YAW + s * TURN
    _face.update(c=HC + V((-s * sin(TURN), cos(TURN), 0)) * FACE.y, f=V((cos(a), sin(a), 0)), l=V((-sin(a), cos(a), 0)))
    return _face['f'], _face['l']

def fp(f, l, z):
    """A point of the current face: f forward along the face's own axis, l to its left, z up from the head centre."""
    return _face['c'] + (_face['f'] * f + _face['l'] * l + Z * z) * HS

def hs(rs):
    return [tuple(x * HS for x in r) if isinstance(r, tuple) else r * HS for r in rs]

def hairw(t, co):
    a, c = ss(3.00, 3.14, co.z), ss(3.20, 3.34, co.z)
    return [('hair1', 1 - a), ('hair2', a * (1 - c)), ('hair3', a * c)]

def build_head(b):
    b.side = 1
    bone('neck', (0, 0, 2.45), (0.0, 0, 2.62), 'chest')
    bone('head', (0.0, 0, 2.62), (0.0, 0, 2.94), 'neck')
    bone('hair1', (-0.03, 0, 2.90), (-0.07, 0, 3.07), 'head')
    bone('hair2', (-0.07, 0, 3.07), (-0.15, 0, 3.27), 'hair1')
    bone('hair3', (-0.15, 0, 3.27), (-0.27, 0, 3.46), 'hair2')
    b.tube([(0.0, 0, 2.42), (0.01, 0, 2.54), (0.0, 0, 2.66)], [(0.105, 0.10), (0.085, 0.08), (0.09, 0.085)], 'neck', energy,
           up=X, n=12, k=6, mat=ENM)
    pale = mix(EN_P, EN, 0.5); FL = mix(EN_P, EN_L, 0.25)
    b.blob(HC + V((-0.04, 0, 0.02)) * HS, (0, 0, 0.18 * HS), 0.235 * HS, 0.17 * HS, 'head',
           lambda t, th, co: mix(EN, pale, ss(-0.1, 0.5, co.x)), up=X, n=18, k=10, mat=ENM)
    for s in (1, -1):
        b.side = s
        fwd, lat = face_axes(s)
        b.tube([fp(0.07, 0, 0.15), fp(0.105, 0, 0.06), fp(0.115, 0, -0.03), fp(0.10, 0, -0.12), fp(0.07, 0, -0.185)],
               hs([(0.085, 0.05), (0.10, 0.06), (0.092, 0.058), (0.068, 0.048), (0.03, 0.03)]), 'head',
               lambda t, th, co: mix(mix(EN, pale, 0.5), mix(pale, FL, 0.35), ss(0.0, 1.0, sin(th))), up=fwd, n=16, k=12, e=2.2, mat=ENM)
        # brow, nose, cheeks, lips
        b.tube([fp(0.125, -0.082, 0.035), fp(0.168, -0.03, 0.052), fp(0.172, 0.03, 0.052), fp(0.125, 0.082, 0.035)],
               hs([0.014, 0.019, 0.019, 0.014]), 'head', mix(pale, FL, 0.5), n=8, k=9, mat=ENM)
        b.tube([fp(0.165, 0, 0.055), fp(0.195, 0, -0.01), fp(0.205, 0, -0.055), fp(0.175, 0, -0.07)],
               hs([(0.014, 0.012), (0.017, 0.014), (0.024, 0.017), (0.012, 0.01)]), 'head', FL, up=fwd, n=8, k=8, mat=ENM)
        for l in (1, -1):
            b.blob(fp(0.150, l * 0.045, 0.012), lat * 0.05, 0.026, 0.02, 'head', mix(EN, EN_D, 0.6), up=fwd, n=8, k=6, mat=ENM)
            b.blob(fp(0.160, l * 0.045, 0.010), lat * 0.04, 0.017, 0.016, 'head', WHITE, up=fwd, n=8, k=6, mat=GLOWM)
            b.blob(fp(0.135, l * 0.058, -0.05), (0, 0, 0.05), 0.037, 0.025, 'head', mix(pale, FL, 0.4), up=fwd, n=8, k=6, mat=ENM)
        b.tube([fp(0.158, -0.03, -0.108), fp(0.17, 0, -0.104), fp(0.158, 0.03, -0.108)], hs([0.008, 0.012, 0.008]), 'head',
               mix(EN, EN_D, 0.5), n=6, k=5, mat=ENM)
        b.blob(fp(0.13, 0, -0.165), (0, 0, 0.03), 0.044, 0.037, 'head', mix(pale, FL, 0.4), up=fwd, n=8, k=6, mat=ENM)
    b.side = 1

    def flame(t, th, co):
        c = mix(EN_P, EN, ss(0.0, 0.4, t))
        c = mix(c, EN_D, ss(0.45, 1.0, t) * 0.9)
        return mix(c, EN_P, 0.3 * sin(t * 9 + th * 2) ** 2)

    def tongue(base, tip, r, sway, wave=0.05, k=16):
        base, tip, sway = V(base), V(tip), V(sway)
        pts = []
        for i in range(k):
            t = i / (k - 1)
            pts.append(base.lerp(tip, t) + sway * wave * sin(t * 2.6 * pi) * (0.3 + t))
        rad = [r * (0.75 + 0.35 * sin(pi * min(1.0, t * 1.6)) ** 0.7) * (1 - t ** 1.6) + 0.004 for t in (i / (k - 1) for i in range(k))]
        b.tube(pts, rad, hairw, flame, n=10, up=X, mat=FLAME, capk=1.5)
    # the mass of flame streaming up and back from the crown, with tongues licking out of it
    tongue((-0.06, 0, 2.92), (-0.30, 0.0, 3.50), 0.14, (1, 0, 0.3), 0.06, 20)
    tongue((0.02, 0, 2.96), (-0.02, 0.03, 3.38), 0.075, (1, 0, 0), 0.06)
    for s in (1, -1):
        b.side = s
        tongue((0.02, 0.12, 2.94), (-0.10, 0.22, 3.32), 0.07, (0.3, 1, 0))
        tongue((-0.08, 0.17, 2.90), (-0.34, 0.26, 3.26), 0.075, (0, 1, 0.5), 0.07)
        tongue((-0.16, 0.10, 2.90), (-0.50, 0.10, 3.16), 0.07, (0, 0.6, 1), 0.06)
        tongue((-0.02, 0.21, 2.88), (-0.06, 0.36, 3.14), 0.05, (0.5, 0.7, 0), 0.05, 12)
        bolt(b, [(0.06, 0.07, 2.95), (0.02, 0.12, 3.06), (-0.02, 0.07, 3.16), (-0.08, 0.13, 3.26), (-0.12, 0.08, 3.38)], hairw)
        bolt(b, [(-0.05, 0.19, 2.90), (-0.14, 0.24, 2.98), (-0.20, 0.19, 3.08), (-0.30, 0.24, 3.16)], hairw)
    b.side = 1
    tongue((-0.22, 0, 2.86), (-0.56, 0, 3.28), 0.08, (0, 1, 0), 0.05)
    bolt(b, [(0.03, 0, 3.0), (0.0, -0.03, 3.14), (-0.07, 0.03, 3.26), (-0.12, -0.02, 3.40), (-0.22, 0.02, 3.50)], hairw)

# ------------------------------------------------------------------ arms
SH, EL, WR, HE = V((0.0, 0.56, 2.38)), V((-0.02, 0.84, 1.90)), V((0.11, 0.98, 1.46)), V((0.15, 1.01, 1.30))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ha = 'pauld' + sfx, 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(pa, (0, 0.30, 2.44), (0, 0.62, 2.54), 'chest', s)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HE, fa, s)
    ud = (EL - SH).normalized()
    uo = (Y - ud * Y.dot(ud)).normalized()          # outward, square to the upper arm
    b.blob(SH, (0, 0.05, 0), 0.15, 0.15, ua, energy, mat=ENM, n=12)
    b.seg(SH, EL, [(0, (0.135, 0.135)), (0.4, (0.14, 0.135)), (1, (0.105, 0.105))], 8, ua, energy, up=X, n=14, mat=ENM)
    # upper-arm plate with its crystal
    plate(b, [SH.lerp(EL, 0.34) + uo * 0.125, SH.lerp(EL, 0.6) + uo * 0.15, SH.lerp(EL, 0.86) + uo * 0.135, SH.lerp(EL, 1.08) + uo * 0.10],
          [(0.12, 0.03), (0.165, 0.035), (0.15, 0.035), (0.03, 0.015)], ua, up=uo, bend=-0.3)
    crystal(b, SH.lerp(EL, 0.66) + uo * 0.19, uo, ud, 0.05, 0.10, ua)
    bolt(b, [SH.lerp(EL, t) + X * 0.135 * (1 - 0.2 * t) + Y * o for t, o in ((0.15, 0.0), (0.4, -0.04), (0.6, 0.0), (0.85, -0.03))], ua)
    b.blob(EL, ud * 0.04, 0.115, 0.115, fa, energy, mat=ENM, n=12)
    fd = (WR - EL).normalized()
    fo = (Y - fd * Y.dot(fd)).normalized()
    ff = fo.cross(fd).normalized() * -1            # forward, square to the forearm
    if ff.x < 0:
        ff = -ff
    b.seg(EL, WR, [(0, (0.105, 0.105)), (0.3, (0.11, 0.105)), (1, (0.082, 0.078))], 8, fa, energy, up=ff, n=14, mat=ENM)
    # bracer: outer plate and a band at the wrist
    plate(b, [EL.lerp(WR, 0.2) + fo * 0.10, EL.lerp(WR, 0.5) + fo * 0.115, EL.lerp(WR, 0.95) + fo * 0.095],
          [(0.085, 0.025), (0.12, 0.03), (0.09, 0.028)], fa, up=fo, bend=-0.35)
    b.tube([EL.lerp(WR, 0.84), EL.lerp(WR, 0.99)], [(0.10, 0.097), (0.094, 0.09)], fa,
           lambda t, th, co: mix(SILVER, TRIM, ss(0.75, 0.95, t)), up=ff, n=14, e=2.6, caps=(False, False))
    # fist
    b.blob(WR.lerp(HE, 0.55), fd * 0.11, 0.085, 0.08, ha, energy, up=ff, mat=ENM, n=12)
    # gauntlet: a guard over the back of the hand and two long prongs with a glowing crystal bar between them
    g0 = WR - fd * 0.10 + fo * 0.11
    plate(b, [g0, WR + fd * 0.08 + fo * 0.125, WR + fd * 0.26 + fo * 0.11], [(0.11, 0.03), (0.145, 0.038), (0.11, 0.03)],
          ha, up=fo, bend=-0.3, e=3.5)
    for sg in (1, -1):
        o = ff * sg * 0.078
        b.tube([WR - fd * 0.02 + fo * 0.11 + o, WR + fd * 0.25 + fo * 0.115 + o * 1.1, WR + fd * 0.52 + fo * 0.10 + o,
                WR + fd * 0.74 + fo * 0.08 + o * 0.7],
               [(0.055, 0.036), (0.066, 0.04), (0.06, 0.032), (0.02, 0.012)], ha,
               lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.6), TRIM_D, max(ss(0.72, 0.92, abs(cos(th))), ss(0.1, 0.02, t))),
               up=fo, k=10, n=12, e=3.5, capk=2.0)
        # hooked cross-guard
        b.tube([WR + fo * 0.10 + o * 1.3, WR + fd * 0.02 + fo * 0.07 + o * 2.3, WR - fd * 0.10 + fo * 0.03 + o * 2.6],
               [(0.03, 0.022), (0.03, 0.02), (0.006, 0.006)], ha, SILVER_D, up=fo, k=7, n=8, e=3.0)
    b.tube([WR + fd * 0.20 + fo * 0.115, WR + fd * 0.42 + fo * 0.11, WR + fd * 0.62 + fo * 0.095],
           [(0.026, 0.026), (0.03, 0.026), (0.01, 0.012)], ha, lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th))),
           up=fo, n=8, e=1.5, mat=GEMM)
    crystal(b, WR + fd * 0.08 + fo * 0.165, fo, fd, 0.04, 0.085, ha)
    # pauldron: a big angular plate in three facets (collar edge, flat top, outer face running down to a point),
    # a raised ridge along its crest, a pointed lame under it and crystals on the top and the outer face
    up = V((0, 0.45, 1))
    plate(b, [(0.0, 0.26, 2.50), (0.0, 0.40, 2.70), (0.0, 0.46, 2.74), (0.0, 0.80, 2.76), (0.0, 0.88, 2.74),
              (0.0, 1.06, 2.46), (0.0, 1.13, 2.28)],
          [(0.17, 0.05), (0.27, 0.06), (0.30, 0.065), (0.33, 0.065), (0.32, 0.065), (0.23, 0.05), (0.04, 0.025)],
          pa, up=up, bend=-0.3, n=20, e=4.5, e0=0.74)
    plate(b, [(0.0, 0.36, 2.72), (0.0, 0.62, 2.83), (0.0, 0.90, 2.79), (0.0, 1.09, 2.50)],
          [(0.05, 0.03), (0.075, 0.04), (0.07, 0.04), (0.02, 0.02)], pa, c=SILVER_L, up=up, bend=-0.1, n=10, e=3.0)
    plate(b, [(0.0, 0.74, 2.50), (0.0, 0.98, 2.40), (0.0, 1.12, 2.14), (0.0, 1.13, 1.98)],
          [(0.20, 0.035), (0.26, 0.04), (0.18, 0.035), (0.03, 0.02)], pa, up=(0, 0.8, 0.6), bend=-0.33, n=16, e=4.0)
    crystal(b, (0.18, 0.66, 2.83), (0.3, 0.1, 1), (0, 1, 0), 0.085, 0.13, pa)
    crystal(b, (-0.18, 0.66, 2.83), (-0.3, 0.1, 1), (0, 1, 0), 0.07, 0.11, pa)
    crystal(b, (0.10, 1.075, 2.50), (0.2, 1, 0.5), (0, 0.5, -1), 0.08, 0.10, pa)

# ------------------------------------------------------------------ legs: the right one hangs straight, the left one is drawn up
LEG = {1: dict(H=V((0.0, 0.215, 1.58)), K=V((0.26, 0.27, 1.10)), A=V((0.02, 0.28, 0.66)), T=V((0.06, 0.28, 0.40))),
       -1: dict(H=V((0.0, 0.215, 1.58)), K=V((0.13, 0.27, 1.02)), A=V((0.06, 0.28, 0.50)), T=V((0.16, 0.28, 0.26)))}

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEG[s]
    H, Kn, A, T = g['H'], g['K'], g['A'], g['T']
    th_, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, H, Kn, 'hips', s); bone(sh, Kn, A, th_, s); bone(ft, A, T, sh, s)
    td = (Kn - H).normalized()
    tf = (X - td * X.dot(td)).normalized()        # forward, square to the thigh
    b.blob(H + V((0, 0.02, 0.0)), td * 0.06, 0.19, 0.19, th_, energy, mat=ENM, n=14)
    b.seg(H, Kn, [(0, (0.18, 0.185)), (0.35, (0.185, 0.19)), (1, (0.13, 0.135))], 9, th_, energy, up=tf, n=16, mat=ENM)
    # thigh shield with its crystal, on the front outer face
    no = (tf + Y * 0.55).normalized()
    plate(b, [H.lerp(Kn, 0.0) + no * 0.20, H.lerp(Kn, 0.35) + no * 0.225, H.lerp(Kn, 0.72) + no * 0.19, H.lerp(Kn, 1.0) + no * 0.14],
          [(0.14, 0.03), (0.21, 0.038), (0.17, 0.034), (0.015, 0.012)], th_, up=no, bend=-0.3, n=16, k=12, e=2.5)
    crystal(b, H.lerp(Kn, 0.34) + no * 0.275, no, td, 0.055, 0.105, th_)
    bolt(b, [H.lerp(Kn, t) + tf * 0.175 * (1 - 0.25 * t) - Y * o for t, o in ((0.2, 0.04), (0.42, 0.09), (0.6, 0.05), (0.85, 0.08))], th_)
    flake(b, H.lerp(Kn, 0.62) + tf * 0.115 - Y * 0.12, td, tf - Y, 0.035, 0.06, th_)
    # knee: energy joint under a pointed cop with a silver stud
    b.blob(Kn, td * 0.05, 0.135, 0.135, sh, energy, mat=ENM, n=12)
    sd = (A - Kn).normalized()
    sf = (X - sd * X.dot(sd)).normalized()
    plate(b, [Kn - sd * 0.22 + sf * 0.135, Kn - sd * 0.04 + sf * 0.18, Kn + sd * 0.14 + sf * 0.155],
          [(0.02, 0.015), (0.135, 0.038), (0.10, 0.03)], sh, up=sf, bend=-0.35, e=2.4)
    flake(b, Kn - sd * 0.02 + sf * 0.225, sd, sf, 0.045, 0.085, sh)
    # greave: a boxy silver shell with violet bands, flared at the calf
    def gcol(t, th, co):
        c = mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.5), SILVER_D, ss(0.0, -1.0, sin(th)) * 0.7)
        return mix(c, TRIM, max(ss(0.12, 0.05, t), ss(0.86, 0.94, t), ss(0.07, 0.0, abs(t - 0.52)) * 0.9))
    b.seg(Kn.lerp(A, 0.10), Kn.lerp(A, 1.02), [(0, (0.125, 0.13)), (0.3, (0.135, 0.145)), (0.8, (0.098, 0.104)), (1, (0.108, 0.114))],
          12, sh, gcol, up=sf, n=16, e=3.2)
    plate(b, [Kn.lerp(A, 0.2) + sf * 0.145, Kn.lerp(A, 0.5) + sf * 0.145, Kn.lerp(A, 0.9) + sf * 0.115],
          [(0.06, 0.02), (0.075, 0.025), (0.02, 0.012)], sh, up=sf, bend=-0.3)
    # sabaton: pointed, toes down, in two lames
    fdn = (T - A).normalized()
    fu = (X - fdn * X.dot(fdn)).normalized()
    b.blob(A, sd * 0.05, 0.098, 0.098, ft, TRIM_D, n=12)
    b.tube([A - fdn * 0.02, A.lerp(T, 0.45), A.lerp(T, 0.75)], [(0.098, 0.088), (0.104, 0.082), (0.088, 0.066)], ft,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.5), TRIM, ss(0.8, 0.95, t)), up=fu, n=14, e=3.0, k=7)
    b.tube([A.lerp(T, 0.62), A.lerp(T, 0.9), T + fdn * 0.06], [(0.082, 0.06), (0.07, 0.05), (0.015, 0.012)], ft,
           lambda t, th, co: mix(SILVER, SILVER_D, ss(0.3, -0.8, sin(th)) * 0.6), up=fu, n=14, e=2.6, k=7, capk=2.0)

# ------------------------------------------------------------------ loose shards floating around the figure
def build_shards(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    a, bb, c = 'shardA' + sfx, 'shardB' + sfx, 'shardC' + sfx
    bone(a, (0, 0.95, 2.80), (0, 1.05, 3.05), 'chest', s)
    bone(bb, (0, 1.10, 2.0), (0, 1.12, 2.2), 'chest', s)
    bone(c, (0, 0.52, 0.9), (0, 0.54, 1.1), 'hips', s)
    # a hooked blade above the shoulder
    b.tube([(-0.02, 0.78, 2.80), (-0.02, 1.00, 2.78), (-0.02, 1.14, 2.92), (-0.02, 1.10, 3.14)],
           [(0.045, 0.016), (0.10, 0.022), (0.085, 0.02), (0.006, 0.006)], a,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.6), TRIM_D, ss(0.72, 0.92, abs(cos(th)))),
           up=X, k=12, n=10, e=2.0, capk=2.0)
    flake(b, (0.0, 1.24, 2.72), (0, 0.4, 1), X, 0.04, 0.08, a)
    flake(b, (0.04, 1.20, 2.08), (0, 0.15, 1), (1, 0.4, 0), 0.055, 0.14, bb)
    flake(b, (0.0, 1.26, 1.74), (0, -0.1, 1), (1, 0.6, 0), 0.04, 0.09, bb)
    flake(b, (-0.16, 1.08, 2.26), (0, 0.3, 1), (-0.6, 1, 0), 0.04, 0.085, bb)
    flake(b, (0.10, 0.58, 0.98), (0, 0.1, 1), (1, 0.5, 0), 0.045, 0.11, c)
    flake(b, (-0.06, 0.62, 0.66), (0, -0.2, 1), (0.6, 1, 0), 0.04, 0.09, c)
    flake(b, (-0.26, 0.40, 1.20), (0.2, 0, 1), (-1, 0.5, 0), 0.04, 0.085, c)

def build(b):
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
        build_shards(b, s)

# ------------------------------------------------------------------ clips
WALK_FRAMES, ATTACK_FRAMES = 48, 24
TRAVEL = 2.4      # ground covered per hover cycle (2 seconds)

def flicker(fk, sc, w, back=0.0, flare=0.0):
    """The flame hair: a wave runs up the three bones (whole multiples of the cycle), `back` degrees streams it
    backward, `flare` lengthens it."""
    fk['hair1'] = (Ry(d(-back * 0.5 + 5 * sin(3 * w))) @ Rx(d(3 * sin(2 * w))),)
    fk['hair2'] = (Ry(d(-back * 0.3 + 8 * sin(3 * w - 1.1))) @ Rx(d(6 * sin(2 * w - 0.8))),)
    fk['hair3'] = (Ry(d(-back * 0.2 + 12 * sin(3 * w - 2.2))) @ Rx(d(9 * sin(2 * w - 1.6))),)
    sc['hair2'] = 1 + 0.08 * sin(3 * w + 1.0) + 0.25 * flare
    sc['hair3'] = 1 + 0.14 * sin(4 * w) + 0.4 * flare

def shards(fk, w, lag=0.0, burst=0.0):
    """The loose shards bob and turn on their own; lag (0..1) hangs them back from a glide, burst pushes them
    outward (negative: draws them in)."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.9 * s
        fk['shardA' + sfx] = (Rx(s * d(5 * sin(w + ph) - 14 * burst)) @ Ry(d(4 * sin(2 * w + ph))),
                              (-0.06 * lag, s * 0.16 * burst, 0.03 * sin(w + 1.0 + ph) + 0.10 * burst))
        fk['shardB' + sfx] = (Rz(s * d(12 * sin(w + ph))) @ Rx(s * d(5 * sin(2 * w))),
                              (-0.10 * lag + 0.02 * sin(w - 1.0), s * 0.28 * burst, 0.045 * sin(w + 2.2 + ph)))
        fk['shardC' + sfx] = (Rz(s * d(14 * sin(w - 0.7 + ph))) @ Ry(d(6 * sin(2 * w + ph))),
                              (-0.14 * lag + 0.03 * sin(w - 1.6), s * 0.26 * burst, 0.05 * sin(w - 0.5 + ph)))

def walk(f):
    """Hover glide: the figure leans into the motion and bobs slowly, legs and arms trail behind and sway out of
    phase, the flame hair streams back and flickers, the shards hang back and bob on their own."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    fk = {
        'hips': (Ry(d(10 + 1.5 * sin(w + 0.6))) @ Rx(d(1.5 * sin(w))), (0, 0, 0.06 * sin(w))),
        'chest': (Ry(d(-2 + 1.2 * sin(w + 1.2))) @ Rz(d(2.0 * sin(w))),),
        'neck': (Ry(d(-3)),),
        'head': (Ry(d(-4 + 1.5 * sin(w + 2.0))) @ Rz(d(-2.5 * sin(w))),),
    }
    sc = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.0 if s > 0 else pi
        fk['thigh' + sfx] = (Ry(d(7 + 5 * sin(w + ph))),)
        fk['shin' + sfx] = (Ry(d(10 + 7 * sin(w + ph - 0.9))),)
        fk['foot' + sfx] = (Ry(d(8 + 6 * sin(w + ph - 1.6))),)
        fk['pauld' + sfx] = (Rx(s * d(2.5 * sin(w + 0.8))), (0, 0, 0.012 * sin(w + 0.8)))
        fk['uarm' + sfx] = (Ry(d(9 + 3 * sin(w + ph + 0.5))) @ Rx(s * d(5 + 2.5 * sin(w + 1.0))),)
        fk['farm' + sfx] = (Ry(d(-7 + 4 * sin(w + ph - 0.4))),)
        fk['hand' + sfx] = (Ry(d(5 * sin(w + ph - 1.2))),)
    flicker(fk, sc, w, back=28)
    shards(fk, w, lag=1.0)
    return fk, planted, sc

WIND, FIRE = 8.0, 11.0   # pose frames: the arms are fully drawn back; the pulse leaves the gauntlets

def attack(f):
    """Twin-Soul Pulse: the avatar rises and arches back, arms spread and drawn back, shards pulled in, hair flaring
    (0-8); both gauntlets are thrust forward together and the pulse leaves them at 11 while the shards burst
    outward; it hangs in the follow-through and is back in the rest pose at 24."""
    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    lean = c([(WIND, -14, 's'), (FIRE, 12, 'i'), (15, 9, 's')])
    fk = {
        'hips': (Ry(d(lean)), (c([(WIND, -0.10, 's'), (FIRE, 0.22, 'i'), (15, 0.16, 's')]), 0,
                               c([(WIND, 0.10, 's'), (FIRE, -0.03, 'i'), (15, -0.02, 's')]))),
        'chest': (Ry(d(c([(WIND, -7, 's'), (FIRE, 8, 'i'), (15, 5, 's')]))),),
        'neck': (Ry(d(c([(WIND, 4, 's'), (FIRE, -8, 'i'), (15, -6, 's')]))),),
        'head': (Ry(d(c([(WIND, 6, 's'), (FIRE, -10, 'i'), (15, -7, 's')]))),),
    }
    sc = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['thigh' + sfx] = (Ry(d(c([(WIND, -12, 's'), (FIRE, 16, 'i'), (15, 13, 's')]))),)
        fk['shin' + sfx] = (Ry(d(c([(WIND, 14, 's'), (FIRE + 1, 16, 'i'), (16, 12, 's')]))),)
        fk['foot' + sfx] = (Ry(d(c([(WIND, 6, 's'), (FIRE + 1.5, 14, 'i'), (17, 8, 's')]))),)
        fk['pauld' + sfx] = (Rx(s * d(c([(WIND, 9, 's'), (FIRE, -5, 'i'), (15, -3, 's')]))),
                             (0, 0, c([(WIND, 0.04, 's'), (FIRE, -0.02, 'i'), (15, -0.01, 's')])))
        # upper arm: out and back, then forward and inward so both gauntlets point at the target
        fk['uarm' + sfx] = (Rz(-s * d(c([(WIND, -8, 's'), (FIRE, 27, 'i'), (15, 24, 's')])))
                            @ Ry(d(c([(WIND, 22, 's'), (FIRE, -74, 'i'), (15, -68, 's')])))
                            @ Rx(s * d(c([(WIND, 52, 's'), (FIRE, 0, 'i')]))),)
        fk['farm' + sfx] = (Ry(d(c([(WIND, -78, 's'), (FIRE, -12, 'i'), (15, -14, 's')]))),)
        fk['hand' + sfx] = (Ry(d(c([(WIND, -22, 's'), (FIRE, -4, 'i'), (15, -2, 's')]))),)
        sc['farm' + sfx] = 1 + c([(WIND + 0.5, 0.0, 's'), (FIRE - 0.7, 0.22, 'i'), (FIRE + 1, 0.0, 'o')])   # smear on the thrust
    flare = c([(WIND, 1.0, 's'), (FIRE, 0.5, 's'), (FIRE + 2, 1.2, 'o'), (18, 0.2, 's')])
    flicker(fk, sc, 2 * pi * f / ATTACK_FRAMES, back=c([(WIND, -14, 's'), (FIRE + 1, 40, 'i'), (16, 22, 's')]), flare=flare)
    shards(fk, 2 * pi * f / ATTACK_FRAMES, burst=c([(WIND, -0.55, 's'), (FIRE + 1.5, 1.0, 'i'), (17, 0.5, 's')]))
    return fk, planted, sc

# ------------------------------------------------------------------ strike effect: two souls wound into one pulse
SPEED = 0.30          # units per frame: the pulse covers the weapon's short range in five frames
F0 = FIRE + 1         # scene frame of the release
_launch = {}

def _tips():
    arm = bpy.data.objects['twin_soul_avatarRig']
    out = []
    for n in ('hand.L', 'hand.R'):
        pb = arm.pose.bones[n]
        out.append(pb.head + (pb.tail - pb.head).normalized() * 0.70)
    return out

def _origin(f):
    if 'p' not in _launch:      # the pulse starts between the gauntlet points as they are at the release
        sc = bpy.context.scene
        sc.frame_set(int(F0))
        l, r = _tips()
        _launch['p'] = (l + r) / 2 + X * 0.12
        sc.frame_set(int(f), subframe=f - int(f))
    return _launch['p']

def gather(side, a0):
    """Energy drawn out of the air into one gauntlet during the wind-up: a spoke that turns and shortens."""
    def seg(f):
        u = max(0.0, min(1.0, (f - 3) / (F0 - 4)))
        a = radians(a0 + 200 * u)
        p = _tips()[side]
        dv = V((0.3 * cos(a), cos(a), sin(a))).normalized()
        r = 0.50 * (1 - u) ** 1.2 + 0.05
        return p + dv * r * 0.4, p + dv * r
    return seg

def petal(a0, r):
    """One ray of the release flash."""
    def seg(f):
        a = radians(a0 + 28 * ((f - (F0 - 0.5)) / 1.25 * 2 - 1))
        c = _origin(f)
        return c, c + V((0.2, cos(a), sin(a))).normalized() * r
    return seg

def strand(a0, r=0.20, tail=0.45):
    """One soul: a strand winding around the pulse's axis; two of them half a turn apart make the double helix."""
    def seg(f):
        t = f - F0
        p = _origin(f) + X * SPEED * t
        a = radians(a0 + 150 * t)
        rr = r * (0.5 + 0.5 * min(1.0, t / 2))
        return p - X * tail, p + X * 0.12 + V((0, cos(a), sin(a))) * rr
    return seg

def ring(a0):
    """The splash at the end of the pulse's reach: a spoke sweeping a growing ring."""
    def seg(f):
        t = f - (F0 + 5)
        c = _origin(f) + X * SPEED * 5.2
        a = radians(a0 + 95 * t)
        r = 0.18 + 0.20 * t
        dv = V((0, cos(a), sin(a)))
        return c + dv * r * 0.55, c + dv * r
    return seg

FX = dict(clip='Attack', color=PSI, trails=
          [dict(seg=gather(sd, a0), window=(4, F0 - 0.5), reach=1.0, sparks=0.12, fade=2.5) for sd in (0, 1) for a0 in (0, 120, 240)]
          + [dict(bone='hand' + sfx, window=(WIND + 1.5, F0 + 1), reach=0.5, sparks=0.05, fade=3.5) for sfx in ('.L', '.R')]
          + [dict(seg=petal(a0, r), window=(F0 - 0.5, F0 + 0.75), reach=0.85, sparks=0.0, fade=3.0, color=CORE)
             for a0, r in ((0, 0.50), (60, 0.34), (120, 0.50), (180, 0.34), (240, 0.50), (300, 0.34))]
          + [dict(seg=strand(0), window=(F0, F0 + 5.5), reach=1.0, sparks=0.07, fade=4.0, spark_size=1.5),
             dict(seg=strand(180), window=(F0, F0 + 5.5), reach=1.0, sparks=0.07, fade=4.0, spark_size=1.5, color=(1.0, 0.25, 0.85)),
             dict(seg=strand(90, 0.07, 0.3), window=(F0, F0 + 5.5), reach=1.0, sparks=0.0, fade=2.0, color=CORE),
             dict(seg=strand(270, 0.07, 0.3), window=(F0, F0 + 5.5), reach=1.0, sparks=0.0, fade=2.0, color=CORE)]
          + [dict(seg=ring(a0), window=(F0 + 5, F0 + 8.5), reach=1.0, sparks=0.10, fade=3.0) for a0 in (0, 90, 180, 270)])

UNIT = dict(
    slug='twin_soul_avatar',
    frame=FRAME,
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/twin_soul_avatar_idle.png',
    describe='a tall hovering humanoid made of glowing violet psionic energy with two faces side by side on one head and violet flame hair, wearing silver plate armour with violet trim and violet crystals: broad pauldrons, chest and rib plates, belt, thigh shields, greaves and pointed sabatons, long two-pronged gauntlets beyond the hands, and loose silver armour shards floating around it',
    paint_style='a body of luminous violet-magenta plasma with white lightning veins and a white-hot core behind the chest crystal, two pale lilac faces with white glowing eyes, violet-to-blue flame hair, darker steel-silver armour plates with dark violet rims and faceted violet crystal insets.',
    build=build,
    materials=MATS,
    limb_bones=('pauld', 'uarm', 'farm', 'hand', 'shard'),
    legs=[],
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=FX,
)
run(UNIT, __file__)
