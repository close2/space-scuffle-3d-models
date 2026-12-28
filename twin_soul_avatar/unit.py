"""Twin-Soul Avatar (cosmic_enclave): two merged psionic adepts as one broad hovering giant of violet energy with two
calm faces side by side and a crown of violet flame, wearing separate floating silver plates with dark violet rims
and violet diamond crystals, long two-pronged bracers and loose plate shards around shoulders and arms.
Run: ../kit/unit.sh twin_soul_avatar nopaint stills clip=Walk fast"""
import sys, os, json
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *

# ------------------------------------------------------------------ framing and bloom
FRAME = ((0.0, 0.0, 1.86), 2.66)     # flame tips to toes fill the side still; nothing is cut off in the game still
_play, _aim, _cur = K.play, K.aim, {}

def play(arm, name):
    _cur['clip'] = name
    _play(arm, name)

def aim(cam, direction, target, scale):
    if _cur.get('clip') == 'Attack':     # the bolt flies 1.6 units ahead: room in front of the figure for it and its splash
        target, scale = V(target) + V((1.1, 0, 0)), scale * 1.25
    _aim(cam, direction, target, scale)
K.play, K.aim = play, aim

def violet_bloom(path):
    """A faint halo around saturated, bright violet pixels only: flame tips, eyes, crystals and the bolt. The faces,
    the body and the steel stay crisp (the kit's bloom washed the head out to white)."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    violet = np.clip((bl - g * 1.25) / 0.15, 0, 1) * np.clip((r - g * 1.08) / 0.10, 0, 1)
    bright = a * np.clip((a.max(2, keepdims=True) - 0.80) / 0.2, 0, 1) * violet
    w = a.shape[1] / 900.0
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rad * w))).astype(np.float32) / 255 * k
               for rad, k in ((6, 0.10), (18, 0.12), (45, 0.12)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

def _bloom_written(scene, *_):
    """Stills and every clip frame get the halo as they are written; the flat paint reference views do not."""
    fp = bpy.path.abspath(scene.render.filepath)
    path = fp if fp.endswith('.png') else scene.render.frame_path(frame=scene.frame_current)
    name = os.path.basename(path)
    if os.path.exists(path) and (name.startswith('still_') or os.path.basename(os.path.dirname(path)) == 'frames'):
        violet_bloom(path)

bpy.app.handlers.render_write.append(_bloom_written)
K.bloom = lambda path: None      # done by the handler above, once

# ------------------------------------------------------------------ a fifth paint view: the back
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
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The two faces and the chest crystal are NOT visible; we see the back of the head under the flames, the back plate and spine ridge of the armour, the backs of the pauldrons, of the arms with their bracers and of the legs')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.66, 0.68, 0.76); SILVER_D = L(0.42, 0.43, 0.54); SILVER_L = L(0.88, 0.90, 0.97)
TRIM = L(0.44, 0.20, 0.64); TRIM_D = L(0.34, 0.15, 0.54)
# energy: saturated violet, deeper and bluer at hands and feet, lilac veins, a pale core behind the chest crystal
EN = L(0.50, 0.17, 0.88); EN_D = L(0.30, 0.11, 0.68); EN_P = L(0.72, 0.30, 0.92); EN_L = L(0.90, 0.72, 1.0)
EN_V = L(0.84, 0.66, 1.0)
FACE = L(0.72, 0.58, 0.94); FACE_D = L(0.34, 0.19, 0.64); FACE_L = L(0.90, 0.80, 1.0)
FL_B = L(0.46, 0.13, 0.80); FL_M = L(0.66, 0.26, 0.92); FL_T = L(0.93, 0.72, 1.0)
GEM = L(0.50, 0.05, 0.92); GEM_L = L(0.85, 0.40, 1.0)
PSI = (0.42, 0.11, 1.0); CORE = (0.85, 0.62, 1.0); VEIN = (0.72, 0.52, 1.0); EYE = (0.93, 0.86, 1.0)
ARM, ENM, GEMM, GLOWM, FLAME, FACEM, EYEM = range(7)
# The armour and its crystals are painted. Body, faces and flame keep their vertex colours (paint=False): they glow
# moderately, so their form shading survives, and no view's paint smears across them.
MATS = [
    dict(name='Armour', rough=0.34, coat=0.5, metallic=0.1, emit=0.10),
    dict(name='Energy', rough=0.55, coat=0.0, emit=0.45, paint=False),
    dict(name='Crystal', rough=0.10, coat=1.0, emit=0.8),
    dict(name='Glow', color=VEIN, emit=0.9, rough=0.3),
    dict(name='Flame', rough=0.6, coat=0.0, emit=0.6, paint=False),
    dict(name='Face', rough=0.6, coat=0.0, emit=0.22, paint=False),
    dict(name='Eye', color=EYE, emit=2.2, rough=0.3),
]

# painted look (Standard view transform, brighter world): name -> (base colour factor, emission strength)
SELF_LIT = {'Energy': (0.60, 0.36), 'Flame': (0.55, 0.62), 'Face': (0.68, 0.30), 'Crystal': (0.60, 0.55)}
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
HEART = V((0.30, 0, 2.20))     # the pale core behind the chest crystal

def g(x, s):
    return exp(-(x / s) ** 2)

def energy(t, th, co):
    """The body: violet, paler toward the core, deeper toward hands and feet, with lighter lightning veins."""
    r = (co - HEART).length
    c = mix(EN, EN_D, ss(0.5, 1.5, r))
    c = mix(c, EN_P, 0.5 * sin(co.x * 13 + co.z * 9) ** 2 * sin(co.y * 11 - co.z * 6) ** 2)
    c = mix(c, EN_P, ss(0.80, 0.30, r) * 0.5)
    c = mix(c, EN_L, ss(0.34, 0.08, r) * 0.6)
    v1 = abs(sin(co.z * 8.0 + 2.2 * sin(co.x * 9.0 + co.y * 6.0) + co.y * 3.0))
    v2 = abs(sin(co.y * 10.0 + co.x * 7.0 + 2.0 * sin(co.z * 11.0)))
    c = mix(c, EN_D, 0.35 * ss(0.3, 0.9, v1) * ss(0.3, 0.9, v2))            # darker pools between the veins
    return mix(c, EN_V, max(ss(0.20, 0.03, v1), ss(0.16, 0.03, v2) * 0.8) * 0.9)

def plate(b, pts, radii, bone, c=SILVER, r=TRIM_D, up=X, bend=-0.25, e0=0.76, ends=True, **kw):
    """An armour plate: a thick slab, lighter on its outer face, with the dark violet rim along its edges and ends."""
    def col(t, th, co):
        f = ss(e0, e0 + 0.08, abs(cos(th)) ** 0.7) if e0 < 1 else 0.0
        if ends:
            f = max(f, ss(0.15, 0.08, t), ss(0.85, 0.92, t))
        base = mix(mix(c, SILVER_L, ss(0.2, 1.0, sin(th)) * 0.5), SILVER_D, ss(-0.2, -1.0, sin(th)) * 0.6)
        return mix(base, r, f)
    b.tube(pts, radii, bone, col, up=up, bend=bend, **dict(dict(k=10, n=18, e=3.0, capk=0.5), **kw))

def crystal(b, c, normal, along, w, h, bone, depth=None, setting=True):
    """A faceted diamond crystal in a violet setting lying on a surface: `along` is its long axis."""
    c, normal, along = V(c), V(normal).normalized(), V(along).normalized()
    w, h = w * 1.15, h * 1.6
    depth = depth or w * 0.55
    if setting:
        b.tube([c - along * h * 1.3, c, c + along * h * 1.3], [(0.003, 0.003), (w * 1.4, depth * 0.45), (0.003, 0.003)],
               bone, TRIM, up=normal, e=1.1, n=8, caps=(False, False))
    b.tube([c - along * h, c - along * h * 0.1, c + along * h], [(0.002, 0.002), (w, depth), (0.002, 0.002)], bone,
           lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th)) * (1 - abs(2 * t - 1))),
           up=normal, e=1.15, n=8, caps=(False, False), mat=GEMM)

def flake(b, c, along, face, w, h, bone, th=0.022):
    """A loose plate shard: a thick silver lozenge with a violet edge."""
    c, along = V(c), V(along).normalized()
    b.tube([c - along * h, c - along * h * 0.15, c + along * h], [(0.003, 0.003), (w, th), (0.003, 0.003)], bone,
           lambda t, th_, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th_)) * 0.6), TRIM_D, ss(0.70, 0.90, abs(cos(th_)))),
           up=face, e=1.3, n=8, caps=(False, False))

def bolt(b, pts, bone, r=0.008):
    """A thread of lilac lightning on the body."""
    b.tube(pts, [r] + [r * 0.8] * (len(pts) - 2) + [r * 0.3], bone, VEIN, n=5, mat=GLOWM, capk=1.0)

def blend(b0, b1, lo, hi):
    """Vertex weights sliding from bone b0 to b1 with height."""
    return lambda t, co: [(b0, 1 - ss(lo, hi, co.z)), (b1, ss(lo, hi, co.z))]

# ------------------------------------------------------------------ torso: broad chest, real depth
#        z,     (half width, half depth), centre x
TORSO = [(1.48, (0.20, 0.17), 0.00), (1.62, (0.30, 0.235), 0.00), (1.78, (0.265, 0.215), 0.01), (1.92, (0.275, 0.225), 0.02),
         (2.08, (0.345, 0.275), 0.03), (2.26, (0.40, 0.305), 0.03), (2.40, (0.35, 0.265), 0.02), (2.50, (0.16, 0.14), 0.00)]
TP = cr([(cx, 0, z) for z, _, cx in TORSO], 33)
TR = cr([(r[0] * 1.14, r[1] * 1.08) for _, r, _ in TORSO], 33)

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
    b.tube(TP, TR, tw, energy, up=X, n=28, e=2.3, mat=ENM, capk=0.4)
    # chest piece: a big central diamond, with collar and pectoral plates running to it from the shoulders
    crystal(b, surf(2.20, 0, 1.20), X, Z, 0.095, 0.13, 'chest')
    for s in (1, -1):
        b.side = s
        plate(b, [surf(2.47, 1.35, 1.17), surf(2.43, 0.78, 1.17), surf(2.34, 0.30, 1.19)],
              [(0.07, 0.03), (0.105, 0.036), (0.035, 0.02)], 'chest', up=snorm(2.40, 0.7) + Z * 0.5, bend=-0.15)
        plate(b, [surf(2.30, 1.5, 1.14), surf(2.25, 1.0, 1.17), surf(2.16, 0.60, 1.17), surf(2.08, 0.30, 1.15)],
              [(0.06, 0.028), (0.12, 0.04), (0.105, 0.036), (0.025, 0.016)], 'chest', up=snorm(2.2, 0.8), bend=-0.18)
        for z in (2.03, 1.90):   # rib bands, pointed toward the middle
            plate(b, [surf(z + 0.08, 1.75, 1.12), surf(z + 0.03, 1.1, 1.14), surf(z - 0.05, 0.42, 1.12)],
                  [(0.035, 0.018), (0.05, 0.022), (0.014, 0.01)], 'chest', up=snorm(z, 1.0), bend=-0.1, k=9, n=14)
        # back plate
        plate(b, [surf(2.44, 2.6, 1.13), surf(2.25, 2.5, 1.15), surf(2.02, 2.75, 1.13)],
              [(0.10, 0.03), (0.15, 0.038), (0.045, 0.018)], 'chest', up=snorm(2.2, 2.6), bend=-0.2)
        bolts = ([(2.16, 0.36), (2.06, 0.70), (2.00, 0.56), (1.90, 0.86), (1.80, 0.70)],
                 [(2.08, 0.14), (1.98, 0.26), (1.88, 0.10), (1.78, 0.30), (1.70, 0.16)],
                 [(2.02, 2.2), (1.92, 2.5), (1.82, 2.3), (1.72, 2.6)])
        for bl in bolts:
            bolt(b, [surf(z, phi, 1.03) for z, phi in bl], tw)
    b.side = 1
    # spine ridge with a small crystal
    plate(b, [surf(2.46, pi, 1.16), surf(2.2, pi, 1.2), surf(1.9, pi, 1.14)], [(0.055, 0.028), (0.08, 0.04), (0.022, 0.014)],
          'chest', up=-X, bend=-0.1)
    crystal(b, surf(2.24, pi, 1.33), -X, Z, 0.045, 0.07, 'chest')
    # belt: a band with a buckle crystal and a pointed plate hanging front and back
    b.tube([(0, 0, 1.575), (0, 0, 1.64), (0.005, 0, 1.715)], [(0.375, 0.278), (0.388, 0.288), (0.345, 0.26)], 'hips',
           lambda t, th, co: mix(mix(SILVER, SILVER_L, 0.3 + 0.3 * sin(th)), TRIM_D, max(ss(0.22, 0.08, t), ss(0.78, 0.92, t))),
           up=X, n=24, e=2.3, k=7, caps=(False, False))
    plate(b, [(0.30, 0, 1.78), (0.335, 0, 1.63), (0.30, 0, 1.36)], [(0.12, 0.035), (0.14, 0.042), (0.012, 0.012)],
          'hips', up=X, bend=-0.18, e=2.4)
    crystal(b, (0.385, 0, 1.63), X, Z, 0.062, 0.085, 'hips')
    plate(b, [(-0.275, 0, 1.76), (-0.31, 0, 1.61), (-0.285, 0, 1.34)], [(0.13, 0.035), (0.15, 0.042), (0.012, 0.012)],
          'hips', up=-X, bend=-0.2, e=2.4)
    for s in (1, -1):   # hip plates over the leg roots
        b.side = s
        plate(b, [(0.02, 0.385, 1.71), (0.03, 0.475, 1.56), (0.03, 0.47, 1.38)], [(0.15, 0.03), (0.175, 0.036), (0.03, 0.014)],
              'hips', up=(0.15, 1, 0.1), bend=-0.25)

# ------------------------------------------------------------------ head: two faces side by side, a crown of flame
HC = V((0.0, 0, 2.80))
HS = 1.2
HW, HZ = HS * 1.16, HS * 0.86   # the faces are a little broader and shorter than the sculpting profile
FY = 0.100          # each face's centre beside the middle: the inner cheeks merge
YAW = d(13)         # and each looks a little outward; nothing is turned toward a camera
FZ0, FZ1 = -0.215, 0.20
#        z above the head centre, half width, half depth, forward shift
FPROF = [(-0.215, 0.030, 0.035, 0.040), (-0.185, 0.056, 0.062, 0.034), (-0.14, 0.076, 0.088, 0.022),
         (-0.08, 0.092, 0.108, 0.010), (0.0, 0.103, 0.124, 0.0), (0.07, 0.106, 0.130, -0.004), (0.13, 0.098, 0.122, -0.008),
         (0.175, 0.075, 0.095, -0.010), (0.20, 0.040, 0.05, -0.012)]
_FD = cr([V(p) for p in FPROF], 160)

def fprof(z):
    for p0, p1 in zip(_FD, _FD[1:]):
        if z <= p1[0]:
            return p0.lerp(p1, max(0.0, min(1.0, (z - p0[0]) / max(1e-6, p1[0] - p0[0]))))
    return _FD[-1]

def face_relief(z, a):
    """Radius factor of the face at height z and angle a from straight ahead: brow, eye sockets, nose, cheekbones,
    lips and chin."""
    aa = abs(a)
    nose = 0.25 * g(a, 0.15) * ss(0.075, -0.04, z) * ss(-0.082, -0.052, z) + 0.05 * g(a, 0.12) * g(z - 0.04, 0.04)
    brow = 0.08 * g(z - 0.062, 0.02) * g(a, 0.8)
    sock = -0.125 * g(aa - 0.42, 0.19) * g(z - 0.022, 0.027)
    cheek = 0.045 * g(aa - 0.60, 0.25) * g(z + 0.035, 0.035)
    lips = 0.06 * g(a, 0.26) * g(z + 0.100, 0.013)
    dent = -0.035 * g(a, 0.3) * g(z + 0.128, 0.012) - 0.03 * g(a, 0.2) * g(z + 0.078, 0.008)
    chin = 0.10 * g(a, 0.34) * g(z + 0.165, 0.028)
    return 1 + nose + brow + sock + cheek + lips + dent + chin

def face_colour(z, a):
    aa = abs(a)
    c = mix(FACE, FACE_D, 0.95 * g(aa - 0.42, 0.23) * g(z - 0.026, 0.034))                 # eye sockets
    c = mix(c, FACE_D, 0.5 * g(aa - 0.21, 0.07) * g(z + 0.045, 0.03))                     # beside the nose
    c = mix(c, FACE_D, 0.55 * g(a, 0.3) * g(z + 0.128, 0.014))                            # under the lip
    c = mix(c, FACE_D, 0.5 * g(a, 0.16) * g(z + 0.078, 0.009))                            # under the nose
    c = mix(c, FACE_L, 0.55 * g(a, 0.07) * ss(0.07, -0.03, z) * ss(-0.075, -0.05, z)      # nose ridge
            + 0.4 * g(z - 0.064, 0.016) * g(a, 0.7) + 0.3 * g(aa - 0.6, 0.2) * g(z + 0.035, 0.03) + 0.3 * g(a, 0.25) * g(z + 0.165, 0.025))
    c = mix(c, FACE_D, 0.75 * g(a, 0.2) * g(z + 0.100, 0.0055))                           # the line of the mouth
    c = mix(c, FACE_D, ss(0.85, 1.5, aa) * 0.55)
    c = mix(c, FACE_D, 0.4 * ss(-0.10, -0.19, z) * ss(0.25, 0.7, aa))                     # under the jaw line                                          # the side of the head
    c = mix(c, EN, ss(1.5, 2.2, aa))                                                      # the back of it
    c = mix(c, FL_M, ss(0.12, 0.20, z) * 0.8)                                             # the crown turns to flame
    return mix(c, EN, ss(-0.175, -0.215, z) * 0.6)

def hairw(t, co):
    a, c = ss(3.07, 3.17, co.z), ss(3.23, 3.33, co.z)
    return [('hair1', 1 - a), ('hair2', a * (1 - c)), ('hair3', a * c)]

def build_face(b, s):
    """One face (built on the left, mirrored for the right): a head sculpted by face_relief, with glowing eyes."""
    b.side = s
    f, l = V((cos(YAW), sin(YAW), 0)), V((-sin(YAW), cos(YAW), 0))
    c = HC + Y * FY * HS
    N = 58
    zs = [FZ0 + (FZ1 - FZ0) * i / (N - 1) for i in range(N)]
    pr = [fprof(z) for z in zs]
    z_of = lambda t: FZ0 + (FZ1 - FZ0) * t
    b.tube([c + f * p[3] * HS + Z * p[0] * HZ for p in pr], [(p[1] * HW, p[2] * HS) for p in pr], 'head',
           lambda t, th, co: face_colour(z_of(t), (th - pi / 2 + pi) % (2 * pi) - pi), up=f, n=64, mat=FACEM, capk=0.5,
           mod=lambda t, th: face_relief(z_of(t), (th - pi / 2 + pi) % (2 * pi) - pi))
    for sg in (1, -1):   # eyes: glowing almonds low in the sockets
        z, a = 0.020, sg * 0.42
        p = fprof(z)
        k = face_relief(z, a) + 0.035
        at = c + f * (p[3] + p[2] * k * cos(a)) * HS + l * (p[1] * k * sin(a)) * HW + Z * z * HZ
        tang = (l * cos(a) * p[1] * HW - f * sin(a) * p[2] * HS).normalized()
        b.blob(at, tang * 0.023 * HS, 0.0085 * HS, 0.010 * HS, 'head', EYE, up=(at - c - Z * z * HZ).normalized(), n=8, k=6, mat=EYEM)

def build_head(b):
    b.side = 1
    bone('neck', (0, 0, 2.45), (0.0, 0, 2.62), 'chest')
    bone('head', (0.0, 0, 2.62), (0.0, 0, 2.96), 'neck')
    bone('hair1', (-0.02, 0, 2.96), (-0.03, 0, 3.12), 'head')
    bone('hair2', (-0.03, 0, 3.12), (-0.06, 0, 3.28), 'hair1')
    bone('hair3', (-0.06, 0, 3.28), (-0.10, 0, 3.46), 'hair2')
    b.tube([(0.0, 0, 2.42), (0.01, 0, 2.54), (0.0, 0, 2.68)], [(0.14, 0.115), (0.115, 0.095), (0.12, 0.10)], 'neck', energy,
           up=X, n=14, k=6, mat=ENM)
    # the shared skull behind and between the two faces
    b.blob(HC + V((-0.035, 0, 0.0)) * HS, (0, 0, 0.185 * HZ), 0.17 * HS, 0.105 * HS, 'head',
           lambda t, th, co: mix(EN, FL_M, ss(2.86, 2.98, co.z) * 0.8), up=X, n=16, k=10, mat=ENM)
    for s in (1, -1):
        build_face(b, s)
    b.side = 1

    def flame(t, th, co):
        c = mix(FL_B, FL_M, ss(0.15, 0.6, t))
        return mix(c, FL_T, ss(0.62, 0.98, t))        # bright only at the tip

    def tongue(base, tip, r, sway, wave=0.05, k=16):
        base, tip, sway = V(base), V(tip), V(sway)
        pts = []
        for i in range(k):
            t = i / (k - 1)
            pts.append(base.lerp(tip, t) + sway * wave * sin(t * 2.6 * pi) * (0.3 + t))
        rad = [r * (0.75 + 0.35 * sin(pi * min(1.0, t * 1.6)) ** 0.7) * (1 - t ** 1.5) + 0.003 for t in (i / (k - 1) for i in range(k))]
        b.tube(pts, rad, hairw, flame, n=10, up=X, mat=FLAME, capk=1.5)
    # separate tapering tongues rising from the crown, the tallest in the middle
    tongue((-0.02, 0, 2.95), (-0.09, 0.03, 3.47), 0.085, (1, 0.3, 0), 0.05, 20)
    tongue((0.07, 0, 2.95), (0.06, -0.03, 3.25), 0.05, (0.3, 1, 0), 0.04)
    tongue((-0.13, 0, 2.92), (-0.26, -0.02, 3.29), 0.06, (0, 1, 0.3), 0.05)
    for s in (1, -1):
        b.side = s
        tongue((0.01, 0.13, 2.96), (-0.02, 0.18, 3.38), 0.065, (0.6, 0.6, 0), 0.045)
        tongue((-0.03, 0.24, 2.92), (-0.05, 0.33, 3.25), 0.055, (0.3, 0.6, 0.3), 0.05)
        tongue((-0.12, 0.13, 2.92), (-0.24, 0.22, 3.32), 0.058, (0, 1, 0.4), 0.05)
        tongue((0.05, 0.26, 2.89), (0.07, 0.35, 3.12), 0.036, (0.6, 0.4, 0), 0.035, 12)
        bolt(b, [(0.04, 0.06, 3.00), (0.01, 0.11, 3.10), (-0.03, 0.07, 3.20), (-0.05, 0.13, 3.29), (-0.06, 0.10, 3.37)], hairw, 0.006)
    b.side = 1

# ------------------------------------------------------------------ arms: big, held away from the body
SH, EL, WR, HE = V((0.0, 0.52, 2.37)), V((-0.03, 0.76, 1.90)), V((0.09, 0.88, 1.46)), V((0.13, 0.90, 1.29))
MUZZLE = {}     # where the bolt leaves the right bracer, filled by build_arm

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ha = 'pauld' + sfx, 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(pa, (0, 0.30, 2.48), (0, 0.62, 2.58), 'chest', s)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HE, fa, s)
    ud = (EL - SH).normalized()
    uo = (Y - ud * Y.dot(ud)).normalized()          # outward, square to the upper arm
    b.blob(SH, (0, 0.05, 0), 0.175, 0.175, ua, energy, mat=ENM, n=14)
    b.seg(SH, EL, [(0, (0.16, 0.16)), (0.4, (0.168, 0.162)), (1, (0.125, 0.125))], 9, ua, energy, up=X, n=16, mat=ENM)
    # upper-arm plate with its crystal
    plate(b, [SH.lerp(EL, 0.42) + uo * 0.17, SH.lerp(EL, 0.64) + uo * 0.195, SH.lerp(EL, 0.88) + uo * 0.175, SH.lerp(EL, 1.10) + uo * 0.13],
          [(0.12, 0.034), (0.17, 0.042), (0.155, 0.04), (0.03, 0.016)], ua, up=uo, bend=-0.3)
    crystal(b, SH.lerp(EL, 0.70) + uo * 0.245, uo, ud, 0.05, 0.09, ua)
    bolt(b, [SH.lerp(EL, t) + X * 0.158 * (1 - 0.2 * t) + Y * o for t, o in ((0.2, 0.0), (0.42, -0.04), (0.62, 0.0), (0.86, -0.03))], ua)
    b.blob(EL, ud * 0.04, 0.135, 0.135, fa, energy, mat=ENM, n=12)
    fd = (WR - EL).normalized()
    fo = (Y - fd * Y.dot(fd)).normalized()
    ff = fo.cross(fd).normalized() * -1            # forward, square to the forearm
    if ff.x < 0:
        ff = -ff
    b.seg(EL, WR, [(0, (0.125, 0.125)), (0.3, (0.13, 0.125)), (1, (0.098, 0.094))], 8, fa, energy, up=ff, n=14, mat=ENM)
    # bracer: a thick outer plate over the whole forearm and a band at the wrist
    plate(b, [EL.lerp(WR, 0.10) + fo * 0.135, EL.lerp(WR, 0.5) + fo * 0.15, EL.lerp(WR, 1.0) + fo * 0.125],
          [(0.10, 0.034), (0.15, 0.045), (0.12, 0.04)], fa, up=fo, bend=-0.35)
    b.tube([EL.lerp(WR, 0.84), EL.lerp(WR, 0.99)], [(0.118, 0.114), (0.112, 0.108)], fa,
           lambda t, th, co: mix(SILVER, TRIM_D, ss(0.75, 0.95, t)), up=ff, n=14, e=2.6, caps=(False, False))
    crystal(b, EL.lerp(WR, 0.48) + fo * 0.20, fo, fd, 0.05, 0.085, fa)
    # fist
    b.blob(WR.lerp(HE, 0.55), fd * 0.12, 0.095, 0.09, ha, energy, up=ff, mat=ENM, n=12)
    # the bracer runs on past the hand: a guard and two long blade-like prongs with a crystal bar between them
    plate(b, [WR - fd * 0.10 + fo * 0.125, WR + fd * 0.08 + fo * 0.14, WR + fd * 0.28 + fo * 0.125], [(0.13, 0.036), (0.165, 0.045), (0.13, 0.036)],
          ha, up=fo, bend=-0.3, e=3.5)
    for sg in (1, -1):
        o = ff * sg * 0.092
        b.tube([WR - fd * 0.04 + fo * 0.125 + o, WR + fd * 0.24 + fo * 0.13 + o * 1.1, WR + fd * 0.50 + fo * 0.115 + o,
                WR + fd * 0.72 + fo * 0.095 + o * 0.8],
               [(0.052, 0.04), (0.062, 0.044), (0.054, 0.034), (0.012, 0.01)], ha,
               lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.6), TRIM_D, max(ss(0.70, 0.90, abs(cos(th))), ss(0.1, 0.02, t))),
               up=fo, k=12, n=12, e=3.5, capk=2.5)
    b.tube([WR + fd * 0.20 + fo * 0.13, WR + fd * 0.38 + fo * 0.125, WR + fd * 0.54 + fo * 0.11],
           [(0.026, 0.026), (0.032, 0.028), (0.01, 0.012)], ha, lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th))),
           up=fo, n=8, e=1.5, mat=GEMM)
    crystal(b, WR + fd * 0.08 + fo * 0.19, fo, fd, 0.042, 0.075, ha)
    if s < 0:
        # mark for the game: the bolt leaves between the prongs of the right bracer, along the forearm
        MUZZLE.update(p=WR + fd * 0.58 + fo * 0.11, d=fd)
        bone('fx_muzzle', MUZZLE['p'], MUZZLE['p'] + fd * 0.1, ha, s)
    # pauldron: two layered slabs over the shoulder, sloping outward, pointed front and back, a diamond on each slope
    U = V((0, 0.40, 1)).normalized()
    O = V((0, 1, -0.40)).normalized()
    pc = V((0, 0.56, 2.585))
    xs, droop = (-0.37, -0.25, 0.0, 0.25, 0.37), (0.20, 0.075, 0.0, 0.075, 0.20)
    plate(b, [pc + X * x - U * dr for x, dr in zip(xs, droop)],
          [(0.05, 0.03), (0.225, 0.07), (0.29, 0.085), (0.225, 0.07), (0.05, 0.03)], pa, up=U, bend=-0.42, n=22, e=4.0, k=13, e0=0.56)
    pc2 = pc + O * 0.115 - U * 0.15
    plate(b, [pc2 + X * x * 0.84 - U * dr * 0.8 for x, dr in zip(xs, droop)],
          [(0.04, 0.025), (0.19, 0.05), (0.25, 0.058), (0.19, 0.05), (0.04, 0.025)], pa, up=U, bend=-0.45, n=20, e=4.0, k=13, e0=0.56)
    for sg, w in ((1, 1.0), (-1, 0.85)):
        crystal(b, pc + X * sg * 0.15 + U * 0.062, U + X * sg * 0.42, X * sg - U * 0.42, 0.07 * w, 0.07 * w, pa)

# ------------------------------------------------------------------ legs: thick thighs, the left one a little forward, toes down
LEG = {1: dict(H=V((0.0, 0.24, 1.58)), K=V((0.19, 0.29, 1.07)), A=V((0.09, 0.30, 0.62)), T=V((0.20, 0.30, 0.36))),
       -1: dict(H=V((0.0, 0.24, 1.58)), K=V((0.07, 0.29, 1.04)), A=V((-0.10, 0.30, 0.60)), T=V((-0.04, 0.30, 0.33)))}

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    lg = LEG[s]
    H, Kn, A, T = lg['H'], lg['K'], lg['A'], lg['T']
    th_, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, H, Kn, 'hips', s); bone(sh, Kn, A, th_, s); bone(ft, A, T, sh, s)
    td = (Kn - H).normalized()
    tf = (X - td * X.dot(td)).normalized()        # forward, square to the thigh
    b.blob(H + V((0, 0.02, 0.0)), td * 0.06, 0.215, 0.215, th_, energy, mat=ENM, n=14)
    b.seg(H, Kn, [(0, (0.205, 0.21)), (0.35, (0.21, 0.215)), (1, (0.148, 0.152))], 10, th_, energy, up=tf, n=18, mat=ENM)
    # thigh plate with its crystal, on the front outer face
    no = (tf + Y * 0.55).normalized()
    plate(b, [H.lerp(Kn, 0.02) + no * 0.235, H.lerp(Kn, 0.36) + no * 0.265, H.lerp(Kn, 0.72) + no * 0.225, H.lerp(Kn, 1.0) + no * 0.17],
          [(0.15, 0.036), (0.225, 0.046), (0.18, 0.04), (0.015, 0.012)], th_, up=no, bend=-0.3, n=16, k=12, e=2.5)
    crystal(b, H.lerp(Kn, 0.35) + no * 0.32, no, td, 0.058, 0.10, th_)
    bolt(b, [H.lerp(Kn, t) + tf * 0.20 * (1 - 0.25 * t) - Y * o for t, o in ((0.2, 0.05), (0.42, 0.10), (0.6, 0.06), (0.85, 0.09))], th_)
    # knee: energy joint under a pointed cop
    b.blob(Kn, td * 0.05, 0.15, 0.15, sh, energy, mat=ENM, n=12)
    sd = (A - Kn).normalized()
    sf = (X - sd * X.dot(sd)).normalized()
    plate(b, [Kn - sd * 0.22 + sf * 0.16, Kn - sd * 0.04 + sf * 0.205, Kn + sd * 0.14 + sf * 0.18],
          [(0.02, 0.015), (0.145, 0.042), (0.11, 0.034)], sh, up=sf, bend=-0.35, e=2.4)
    flake(b, Kn - sd * 0.02 + sf * 0.255, sd, sf, 0.045, 0.08, sh)
    # greave: a boxy silver shell with violet bands, flared at the calf, and a shin guard on its front
    def gcol(t, th, co):
        c = mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.5), SILVER_D, ss(0.0, -1.0, sin(th)) * 0.7)
        return mix(c, TRIM_D, max(ss(0.12, 0.05, t), ss(0.86, 0.94, t), ss(0.07, 0.0, abs(t - 0.52)) * 0.9))
    b.seg(Kn.lerp(A, 0.12), Kn.lerp(A, 1.02), [(0, (0.138, 0.144)), (0.3, (0.15, 0.16)), (0.8, (0.108, 0.114)), (1, (0.118, 0.124))],
          12, sh, gcol, up=sf, n=16, e=3.2)
    plate(b, [Kn.lerp(A, 0.2) + sf * 0.165, Kn.lerp(A, 0.5) + sf * 0.168, Kn.lerp(A, 0.92) + sf * 0.13],
          [(0.07, 0.024), (0.088, 0.03), (0.02, 0.012)], sh, up=sf, bend=-0.3)
    # boot: pointed, toes down, in two lames
    fdn = (T - A).normalized()
    fu = (X - fdn * X.dot(fdn)).normalized()
    b.blob(A, sd * 0.05, 0.108, 0.108, ft, TRIM_D, n=12)
    b.tube([A - fdn * 0.02, A.lerp(T, 0.45), A.lerp(T, 0.75)], [(0.108, 0.097), (0.114, 0.09), (0.097, 0.073)], ft,
           lambda t, th, co: mix(mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)) * 0.5), TRIM_D, ss(0.8, 0.95, t)), up=fu, n=14, e=3.0, k=7)
    b.tube([A.lerp(T, 0.62), A.lerp(T, 0.9), T + fdn * 0.08], [(0.09, 0.066), (0.077, 0.055), (0.012, 0.01)], ft,
           lambda t, th, co: mix(SILVER, SILVER_D, ss(0.3, -0.8, sin(th)) * 0.6), up=fu, n=14, e=2.6, k=7, capk=2.0)

# ------------------------------------------------------------------ loose plate shards around shoulders, arms and legs
def build_shards(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    a, bb, c = 'shardA' + sfx, 'shardB' + sfx, 'shardC' + sfx
    bone(a, (0, 1.00, 2.46), (0, 1.02, 2.66), 'chest', s)
    bone(bb, (0, 1.14, 1.90), (0, 1.16, 2.10), 'chest', s)
    bone(c, (0, 0.60, 0.9), (0, 0.62, 1.1), 'hips', s)
    flake(b, (0.06, 1.02, 2.60), (0, 0.25, 1), (0.3, 1, 0.3), 0.065, 0.13, a)
    flake(b, (-0.16, 1.00, 2.40), (0, 0.4, 1), (-0.5, 1, 0.2), 0.045, 0.09, a)
    flake(b, (0.36, 1.00, 2.36), (0.3, 0.2, 1), (1, 0.6, 0.2), 0.036, 0.07, a)
    flake(b, (-0.44, 0.92, 2.52), (-0.2, 0.2, 1), (-1, 0.5, 0.3), 0.045, 0.085, a)
    flake(b, (0.05, 1.17, 2.06), (0, 0.15, 1), (0.4, 1, 0), 0.055, 0.12, bb)
    flake(b, (0.02, 1.20, 1.72), (0, -0.1, 1), (0.6, 1, 0), 0.04, 0.085, bb)
    flake(b, (-0.20, 1.08, 1.90), (0, 0.3, 1), (-0.6, 1, 0), 0.042, 0.085, bb)
    flake(b, (0.13, 0.66, 0.98), (0, 0.1, 1), (1, 0.5, 0), 0.045, 0.10, c)
    flake(b, (-0.06, 0.70, 0.66), (0, -0.2, 1), (0.6, 1, 0), 0.04, 0.085, c)
    flake(b, (-0.30, 0.50, 1.20), (0.2, 0, 1), (-1, 0.5, 0), 0.04, 0.08, c)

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
    """Hover: the figure stays upright and bobs slowly, legs and arms sway a little out of phase, the plates breathe
    (pauldrons rise and settle), the flames flicker and the shards drift on their own."""
    w = 2 * pi * (f % WALK_FRAMES) / WALK_FRAMES
    fk = {
        'hips': (Ry(d(2.5 + 1.5 * sin(w + 0.6))) @ Rx(d(1.5 * sin(w))), (0, 0, 0.06 * sin(w))),
        'chest': (Ry(d(-1 + 1.2 * sin(w + 1.2))) @ Rz(d(2.0 * sin(w))),),
        'neck': (Ry(d(-1)),),
        'head': (Ry(d(-1 + 1.5 * sin(w + 2.0))) @ Rz(d(-2.5 * sin(w))),),
    }
    sc = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.0 if s > 0 else pi
        fk['thigh' + sfx] = (Ry(d(3 + 4 * sin(w + ph))),)
        fk['shin' + sfx] = (Ry(d(5 + 6 * sin(w + ph - 0.9))),)
        fk['foot' + sfx] = (Ry(d(4 + 5 * sin(w + ph - 1.6))),)
        fk['pauld' + sfx] = (Rx(s * d(2.5 * sin(w + 0.8))), (0, s * 0.012 * sin(w + 0.8), 0.022 * sin(w + 0.8)))
        fk['uarm' + sfx] = (Ry(d(3 + 3 * sin(w + ph + 0.5))) @ Rx(s * d(2.5 * sin(w + 1.0))),)
        fk['farm' + sfx] = (Ry(d(-4 + 4 * sin(w + ph - 0.4))),)
        fk['hand' + sfx] = (Ry(d(5 * sin(w + ph - 1.2))),)
    flicker(fk, sc, w, back=8)
    shards(fk, w, lag=0.4)
    return fk, planted, sc

WIND, FIRE = 8.0, 11.0   # pose frames: the arms are fully drawn back; the pulse leaves the gauntlets

def attack(f):
    """Twin-Soul Pulse: the avatar rises and arches back, arms spread and drawn back, shards pulled in, flames flaring
    (0-8); the right bracer is thrust forward (the left arm follows part of the way) and the bolt leaves between its
    prongs (fx_muzzle) at 11 while the shards burst outward; it hangs in the follow-through and is back in the rest
    pose at 24."""
    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    lean = c([(WIND, -12, 's'), (FIRE, 8, 'i'), (15, 6, 's')])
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
        kk = 1.0 if s < 0 else 0.4
        fk['uarm' + sfx] = (Rz(-s * d(c([(WIND, -8, 's'), (FIRE, 24 * kk, 'i'), (15, 21 * kk, 's')])))
                            @ Ry(d(c([(WIND, 22, 's'), (FIRE, -74 * kk, 'i'), (15, -68 * kk, 's')])))
                            @ Rx(s * d(c([(WIND, 52, 's'), (FIRE, 0, 'i')]))),)
        fk['farm' + sfx] = (Ry(d(c([(WIND, -78, 's'), (FIRE, -12, 'i'), (15, -14, 's')]))),)
        fk['hand' + sfx] = (Ry(d(c([(WIND, -22, 's'), (FIRE, -4, 'i'), (15, -2, 's')]))),)
        sc['farm' + sfx] = 1 + kk * c([(WIND + 0.5, 0.0, 's'), (FIRE - 0.7, 0.22, 'i'), (FIRE + 1, 0.0, 'o')])   # smear on the thrust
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
    pb = arm.pose.bones['hand.L']
    return [pb.head + (pb.tail - pb.head).normalized() * 0.70, arm.pose.bones['fx_muzzle'].head.copy()]

def _origin(f):
    if 'p' not in _launch:      # the bolt starts at the muzzle mark of the right bracer as it is at the release
        sc = bpy.context.scene
        sc.frame_set(int(F0))
        _launch['p'] = _tips()[1] + X * 0.10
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
          [dict(seg=gather(1, a0), window=(4, F0 - 0.5), reach=1.0, sparks=0.12, fade=2.5) for a0 in (0, 120, 240)]
          + [dict(bone='hand.R', window=(WIND + 1.5, F0 + 1), reach=0.5, sparks=0.05, fade=3.5)]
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
    describe='a broad hovering giant made of violet psionic energy with two calm faces side by side on one head and a crown of violet flame, wearing separate thick silver armour plates with dark violet rims and violet diamond crystals: two big layered pauldrons, chest plates around a central diamond, belt plate, thigh plates, knee and shin guards, pointed boots, large bracers that run on past each hand as two long blade-like prongs, and small loose plate shards floating around shoulders and arms',
    paint_style='thick steel-silver armour plates with painted bevels, scratches and highlights, every plate edged with a dark violet rim, faceted violet diamond crystals in dark violet settings; the body between the plates is translucent violet energy with lighter lightning veins, the two faces pale violet with glowing eyes, the flames violet with brighter tips.',
    build=build,
    materials=MATS,
    limb_bones=('pauld', 'uarm', 'farm', 'hand', 'shard'),
    legs=[],
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=FX,
)
run(UNIT, __file__)
