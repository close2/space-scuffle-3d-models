"""Astral Projecting Grey (cosmic_enclave): a slender grey alien in silver and violet plate armour with a floating
halo of armour crescents and crystal shards, carrying a glaive with a glowing violet crystal blade in its right hand.
Run: ../kit/unit.sh astral_vagrant stills clip=Walk clip=Attack"""
import sys, os, json
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *
from clipkit import *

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
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The face, eyes and chest crystal are NOT visible; we see the backs of the floating halo crescents, the smooth bald back of the head, the back plate of the armour, the backs of the arms and legs and the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ bloom: only the violet glow
def violet_bloom(path):
    """The kit's bloom limited to violet pixels (blue and red well above green): the pale armour and skin stay crisp."""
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

# ------------------------------------------------------------------ bake: the head is a mid grey, not white
SKIN_TONE = 0.40   # mean sRGB value of the head's texels after the bake; the paint-overs come back far paler than the keyframe
_bake_atlas = K.bake_atlas

def bake_atlas(ob, R=2048):
    """The kit's bake, then the texels of the head and neck are scaled down to SKIN_TONE with a little more contrast:
    the painted renders add unlit paint to a strong sun, which turned the pale painted head into a white ball."""
    _bake_atlas(ob, R)
    import numpy as np
    from PIL import Image, ImageDraw, ImageFilter
    path = os.path.join(K.OUT, 'tex', 'atlas.png')
    me = ob.data
    uv = me.uv_layers['Atlas'].data
    mask = Image.new('L', (R, R), 0)
    draw = ImageDraw.Draw(mask)
    groups = {ob.vertex_groups[n].index for n in ('head', 'neck')}
    for poly in me.polygons:
        if poly.material_index == SKINM and all(any(g.group in groups for g in me.vertices[v].groups) for v in poly.vertices):
            draw.polygon([(uv[i].uv.x * R, (1 - uv[i].uv.y) * R) for i in poly.loop_indices], fill=255)
    core = np.asarray(mask) > 0
    m = np.asarray(mask.filter(ImageFilter.MaxFilter(7))).astype(np.float32)[..., None] / 255
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mean = float(a[core].mean())
    g = min(1.0, SKIN_TONE / mean)
    dark = np.clip(SKIN_TONE + (a * g - SKIN_TONE) * 1.2, 0, 1)
    Image.fromarray(((a * (1 - m) + dark * m) * 255).astype(np.uint8)).save(path)
    print('PAINT head tone: mean %.2f scaled by %.2f' % (mean, g), flush=True)

K.bake_atlas = bake_atlas

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.80, 0.82, 0.87); SILVER_D = L(0.56, 0.58, 0.64); SILVER_L = L(0.92, 0.93, 0.96)
VIO = L(0.58, 0.40, 0.80); VIO_D = L(0.38, 0.26, 0.55)
SUIT = L(0.27, 0.20, 0.36); SKIN = L(0.50, 0.54, 0.54); SKIN_D = L(0.30, 0.33, 0.36); SKIN_L = L(0.61, 0.65, 0.64)
GEM = L(0.74, 0.40, 1.0); GEM_L = L(0.90, 0.72, 1.0)
BLADE = (0.36, 0.14, 1.0); CORE = (0.80, 0.55, 1.0)   # linear: violet with a pale core, as the keyframe's blade
ARM, SKINM, SUITM, GEMM, BLADEM, EYEM, COREM, GLINTM, DARKM = range(9)
MATS = [
    dict(name='Armour', rough=0.32, coat=0.5, metallic=0.25),
    dict(name='Skin', rough=0.50, coat=0.15),
    dict(name='Suit', rough=0.65, coat=0.05),
    dict(name='Crystal', rough=0.12, coat=1.0, emit=0.9),
    dict(name='Blade', color=BLADE, emit=1.5, rough=0.3),
    dict(name='Eye', color=(0.006, 0.005, 0.012), rough=0.04, coat=1.0),
    dict(name='BladeCore', color=CORE, emit=1.2, rough=0.3),
    dict(name='Glint', color=(0.62, 0.62, 0.74), emit=0.55, rough=0.2),      # the painted highlight on each eye
    dict(name='Dark', color=(0.035, 0.03, 0.045), rough=0.7),                # mouth line and nostrils
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

def warp(b, fn=None):
    """Passes every vertex the builder makes from now on through fn (None: stop). Used to stretch whole groups of parts."""
    if fn is None:
        b.__dict__.pop('vert', None)
    else:
        b.vert = lambda co, color, bone_, t: K.Builder.vert(b, fn(co), color, bone_, t)

def tz(z):
    """Height of a torso landmark: the trunk is longer than the numbers of build_torso and starts higher."""
    return 1.24 + (z - 1.14) * 1.14

def TW(co):
    """Torso: taller, a little wider and clearly deeper, so that it has body from the game camera's side-on angle."""
    return V((co.x * 1.18, co.y * 1.10, tz(co.z)))

def PW(co):
    """Pauldrons: out and up to the new shoulder, and deeper front to back."""
    return V((co.x * 1.28, co.y + 0.045, co.z + 0.13 - 0.12 * max(co.y - 0.30, 0.0)))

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

# ------------------------------------------------------------------ torso and head
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, tz(1.14)), (0, 0, tz(1.28)), 'root')
    bone('spine', (0, 0, tz(1.28)), (0, 0, tz(1.48)), 'pelvis')
    bone('chest', (0, 0, tz(1.48)), (0, 0, tz(1.84)), 'spine')
    bone('neck', (0.0, 0, tz(1.84)), (0.02, 0, tz(1.95)), 'chest')
    bone('head', (0.02, 0, tz(1.95)), (0.02, 0, 2.70), 'neck')
    bone('tabard', (0.15, 0, tz(1.24)), (0.16, 0, tz(0.74)), 'pelvis')
    warp(b, TW)
    # pelvis: dark undersuit with a silver belt
    b.tube([(0, 0, 1.04), (0, 0, 1.11), (0, 0, 1.20), (0, 0, 1.30)],
           [(0.08, 0.09), (0.165, 0.122), (0.178, 0.13), (0.142, 0.108)], 'pelvis',
           lambda t, th, co: mix(SUIT, SILVER_D, ss(0.6, 0.75, t)), up=X, k=10, n=18, e=2.5,
           mat=lambda t, th: ARM if t > 0.68 else SUITM)
    b.tube([(0, 0, 1.205), (0, 0, 1.275)], [(0.192, 0.14), (0.17, 0.127)], 'pelvis',
           lambda t, th, co: mix(VIO, SILVER, ss(0.1, 0.5, t)), up=X, k=4, n=18, e=2.5)
    # belt buckle crystal, the long tabard plate in front and a shorter one behind
    plate(b, [(0.145, 0, 1.285), (0.165, 0, 1.235), (0.145, 0, 1.17)], [(0.05, 0.02), (0.085, 0.03), (0.03, 0.02)], 'pelvis',
          c=SILVER_L, k=7, n=10)
    crystal(b, (0.195, 0, 1.235), (1, 0, 0.1), Z, 0.04, 0.062, 'pelvis')
    plate(b, [(0.135, 0, 1.21), (0.155, 0, 1.08), (0.16, 0, 0.90), (0.14, 0, 0.70)],
          [(0.075, 0.02), (0.095, 0.022), (0.085, 0.02), (0.012, 0.012)], 'tabard', k=14, n=14, bend=-0.18)
    b.tube([(0.168, 0, 1.12), (0.176, 0, 0.95), (0.158, 0, 0.74)], [(0.035, 0.012), (0.03, 0.012), (0.004, 0.006)], 'tabard',
           lambda t, th, co: mix(VIO, GEM, 0.3), up=X, k=8, n=8, e=1.3)
    plate(b, [(-0.125, 0, 1.22), (-0.15, 0, 1.10), (-0.11, 0, 0.94)], [(0.13, 0.03), (0.12, 0.03), (0.02, 0.02)],
          'pelvis', up=-X)
    # abdomen: banded plates in front and behind, dark flanks
    def acol(t, th, co):
        band = mix(SILVER, SILVER_D, sin(t * pi * 3) ** 8)
        return mix(SUIT, band, ss(0.45, 0.6, abs(sin(th))))
    b.tube([(0, 0, 1.26), (0, 0, 1.33), (0, 0, 1.42), (0, 0, 1.52)],
           [(0.142, 0.108), (0.118, 0.095), (0.132, 0.104), (0.172, 0.126)], 'spine', acol, up=X, k=16, n=20, e=2.4,
           mod=lambda t, th: 1 + 0.05 * ss(0.4, 0.7, abs(sin(th))) * (1 - sin(t * pi * 3) ** 8),
           mat=lambda t, th: ARM if abs(sin(th)) > 0.5 else SUITM)
    # chest: a boxy core; on it two pectoral slabs that meet in a V, a second chevron under them, and a kite-shaped
    # centre plate carrying the big crystal. All straight-edged (no resampling), as the keyframe's angular plates.
    b.tube([(0, 0, 1.46), (0, 0, 1.55), (0, 0, 1.67), (0, 0, 1.77), (0, 0, 1.86)],
           [(0.165, 0.118), (0.205, 0.136), (0.222, 0.144), (0.21, 0.134), (0.13, 0.105)], 'chest',
           lambda t, th, co: mix(mix(SILVER_D, SILVER, ss(0.1, 0.4, t)), SUIT, ss(0.85, 1.0, abs(cos(th))) * ss(0.75, 0.4, t)),
           up=X, k=14, n=22, e=3.4)
    for s in (1, -1):
        b.side = s
        plate(b, [(0.100, 0.215, 1.815), (0.150, 0.105, 1.715), (0.166, -0.01, 1.60)],
              [(0.058, 0.024), (0.084, 0.03), (0.066, 0.028)], 'chest', up=(1, 0.32, 0.12), bend=-0.08, k=None, n=14, e=5.0,
              capk=0.25, e0=0.80)
        plate(b, [(0.118, 0.185, 1.625), (0.150, 0.09, 1.555), (0.158, -0.005, 1.475)],
              [(0.032, 0.02), (0.044, 0.024), (0.034, 0.022)], 'chest', c=SILVER_D, up=(1, 0.3, 0.0), bend=-0.08, k=None, n=12,
              e=5.0, capk=0.25, e0=0.78)
    b.side = 1
    plate(b, [(0.165, 0, 1.865), (0.195, 0, 1.815), (0.208, 0, 1.735), (0.198, 0, 1.63), (0.184, 0, 1.545)],
          [(0.018, 0.014), (0.078, 0.024), (0.098, 0.03), (0.046, 0.026), (0.004, 0.012)], 'chest', c=SILVER_L, k=None, n=14,
          e=4.5, bend=-0.10, capk=0.3, e0=0.80)
    crystal(b, (0.243, 0, 1.728), (1, 0, 0.1), Z, 0.056, 0.088, 'chest', depth=0.036)
    # V-shaped sternum plate below it, pointing down at the belt
    plate(b, [(0.185, 0, 1.52), (0.178, 0, 1.46), (0.150, 0, 1.385)], [(0.06, 0.02), (0.04, 0.022), (0.004, 0.012)],
          'chest', c=SILVER_L, k=None, n=10, e=4.0, capk=0.3)
    plate(b, [(-0.13, 0, 1.50), (-0.185, 0, 1.61), (-0.19, 0, 1.73), (-0.13, 0, 1.85)],
          [(0.09, 0.03), (0.17, 0.035), (0.19, 0.035), (0.12, 0.03)], 'chest', up=-X, k=12, n=18, bend=-0.3)
    plate(b, [(-0.215, 0, 1.50), (-0.23, 0, 1.66), (-0.19, 0, 1.83)], [(0.035, 0.02), (0.05, 0.025), (0.03, 0.02)],
          'chest', c=SILVER_L, up=-X, k=8, n=10)
    crystal(b, (-0.255, 0, 1.68), (-1, 0, 0.1), Z, 0.028, 0.05, 'chest')
    # gorget: a low collar ring; the neck stands clear above it
    b.tube([(0.0, 0, 1.82), (-0.004, 0, 1.852), (-0.01, 0, 1.878)], [(0.100, 0.096), (0.104, 0.10), (0.108, 0.104)], 'chest',
           lambda t, th, co: mix(mix(SILVER, VIO, ss(0.6, 0.9, t)), SUIT, ss(0.985, 1.0, t)),
           up=(1, 0, 0.2), k=7, n=18, e=2.3, capk=-0.25)
    warp(b)

# The head is one surface r(u, th) around a straight axis from the chin (u = 0) to the crown (u = 1): half width W,
# reach to the front F and to the back B per height, with the eye sockets, brow ridges and cheek hollows pressed in.
_HT = [(0.00, 0.034, 0.050, 0.036), (0.07, 0.064, 0.080, 0.060), (0.16, 0.096, 0.102, 0.085), (0.28, 0.132, 0.122, 0.116),
       (0.42, 0.168, 0.142, 0.148), (0.55, 0.190, 0.157, 0.172), (0.68, 0.198, 0.164, 0.184), (0.80, 0.184, 0.154, 0.178),
       (0.90, 0.148, 0.122, 0.146), (0.97, 0.088, 0.070, 0.088), (1.00, 0.032, 0.027, 0.032)]
HH, HZ0, HX = 0.52, 2.18, 0.035          # height along the axis, height of the chin, forward shift of the axis
HR0 = 0.20                                # nominal tube radius the surface is expressed against
EYE_U, EYE_AZ, EYE_SL, EYE_L, EYE_W = 0.43, radians(34), radians(27), 0.070, 0.052   # centre, slant, half length and width
HPIV, HTILT = V((0.0, 0, 2.22)), radians(15)
EYE_ARC = 0.16                            # model units per radian of azimuth at the eyes

def _hermite(tab, u):
    """Smooth interpolation of the rows (u, values...) of a table."""
    n = len(tab)
    i = max(j for j in range(n - 1) if tab[j][0] <= u or j == 0)
    def tan(j):
        a, c = max(j - 1, 0), min(j + 1, n - 1)
        return [(tab[c][q] - tab[a][q]) / (tab[c][0] - tab[a][0]) for q in range(1, len(tab[0]))]
    h = tab[i + 1][0] - tab[i][0]
    t = min(max((u - tab[i][0]) / h, 0.0), 1.0)
    m0, m1 = tan(i), tan(i + 1)
    return [(2 * t ** 3 - 3 * t * t + 1) * tab[i][q + 1] + (t ** 3 - 2 * t * t + t) * h * m0[q]
            + (-2 * t ** 3 + 3 * t * t) * tab[i + 1][q + 1] + (t ** 3 - t * t) * h * m1[q] for q in range(len(m0))]

def eye_pq(u, th):
    """(along, across) the nearer eye's long axis, in model units on the head's surface; th as in Builder.tube."""
    az = atan2(abs(cos(th)), sin(th))            # 0 at the front, pi at the back
    h, v = (az - EYE_AZ) * EYE_ARC, (u - EYE_U) * HH
    return h * cos(EYE_SL) + v * sin(EYE_SL), -h * sin(EYE_SL) + v * cos(EYE_SL)

def head_relief(u, th):
    """(socket, brow, cheek) weights 0..1 of a point of the head."""
    p, q = eye_pq(u, th)
    socket = ss(1.25, 0.65, sqrt((p / (EYE_L * 1.2)) ** 2 + (q / (EYE_W * 1.3)) ** 2))
    brow = exp(-((q - 0.098) / 0.022) ** 2) * ss(0.15, 0.08, abs(p - 0.01))
    az = atan2(abs(cos(th)), sin(th))
    cheek = exp(-(((az - radians(58)) * 0.10 / 0.055) ** 2 + ((u - 0.20) * HH / 0.05) ** 2))
    return socket, brow, cheek

def head_r(u, th):
    """Distance of the head's surface from its axis."""
    W, F, B = _hermite(_HT, u)
    s, c = sin(th), cos(th)
    rd, e = (F, 2.6) if s >= 0 else (B, 2.0)      # the face is flatter than the back of the skull
    socket, brow, cheek = head_relief(u, th)
    return (1 - 0.09 * socket + 0.045 * brow - 0.10 * cheek) * (abs(s / rd) ** e + abs(c / W) ** e) ** (-1 / e)

def hs(u, az, lift=0.0):
    """Point of the head's surface (before the tilt) at height u and azimuth az from the front toward the left."""
    th = pi / 2 - az
    r = head_r(u, th) + lift
    return V((HX + sin(th) * r, cos(th) * r, HZ0 + u * HH))

def hn(u, az):
    """Outward normal of the head's surface there."""
    n = (hs(u, az + 0.02) - hs(u, az - 0.02)).cross(hs(u + 0.01, az) - hs(u - 0.01, az))
    return n.normalized() * (1 if n.dot(hs(u, az) - V((HX, 0, HZ0 + u * HH))) > 0 else -1)

def eye_at(p, q, lift=0.0):
    """Surface point at (along, across) the left eye's long axis."""
    h, v = p * cos(EYE_SL) - q * sin(EYE_SL), p * sin(EYE_SL) + q * cos(EYE_SL)
    return hs(EYE_U + v / HH, EYE_AZ + h / EYE_ARC, lift)

# The head and the halo were painted turned toward the game camera (36 and 42 degrees to the unit's right). The game
# shows the unit from every side, so the delivered model looks straight ahead; only `bake` and `refviews` still turn
# them, so that the paint pictures fit. A rigid turn leaves the atlas charts as they are.
_PAINT_POSE = 'bake' in K.ARGS or 'refviews' in K.ARGS
HEADYAW = radians(36) if _PAINT_POSE else 0.0

def HW(co, side=1):
    """The head's axis leans back, so that the face is upright and the game camera, which looks down, sees it; then
    the head turns HEADYAW to the right, so that both eyes face that camera. `side` is the builder's mirror sign."""
    dx, dz = co.x - HPIV.x, co.z - HPIV.z
    x, y = dx * cos(HTILT) - dz * sin(HTILT), co.y * side
    return V((HPIV.x + x * cos(HEADYAW) + y * sin(HEADYAW), (y * cos(HEADYAW) - x * sin(HEADYAW)) * side,
              HPIV.z + dx * sin(HTILT) + dz * cos(HTILT)))

def build_head(b):
    b.side = 1
    # neck: slim, with a darker throat
    b.tube([(-0.012, 0, 2.02), (0.0, 0, 2.14), (0.02, 0, 2.27)], [(0.05, 0.054), (0.046, 0.05), (0.048, 0.052)], 'neck',
           lambda t, th, co: mix(SKIN_D, SKIN, 0.25 + 0.45 * ss(-0.2, 0.8, sin(th)) * (0.6 + 0.4 * sin(t * pi * 5) ** 2)),
           up=X, k=9, n=12, mat=SKINM)
    warp(b, lambda co: HW(co, b.side))

    def hcol(t, th, co):
        socket, brow, cheek = head_relief(t, th)
        c = mix(SKIN, SKIN_L, ss(0.5, 0.85, t) * ss(-0.4, 0.6, sin(th)) + 0.6 * brow)
        c = mix(c, SKIN_D, max(0.9 * socket, 0.6 * cheek, 0.45 * ss(0.22, 0.0, t), 0.35 * ss(-0.5, -1.0, sin(th))))
        return c
    M = 48
    b.tube([(HX, 0, HZ0 + HH * i / (M - 1)) for i in range(M)], [HR0] * M, 'head', hcol, up=X, n=44, mat=SKINM, capk=0.05,
           mod=lambda t, th: head_r(t, th) / HR0)
    # nose: a short low ridge with two nostrils; mouth: a thin line, corners turned down; a small chin boss
    b.tube([hs(0.345, 0, -0.004), hs(0.285, 0, 0.004), hs(0.235, 0, -0.002)], [(0.011, 0.012), (0.015, 0.016), (0.012, 0.01)],
           'head', mix(SKIN, SKIN_L, 0.5), up=X, k=7, n=8, mat=SKINM)
    b.tube([hs(0.118 - 0.07 * az * az, az, -0.001) for az in (-0.34, -0.17, 0.0, 0.17, 0.34)], [(0.004, 0.005)] * 5, 'head',
           (0.035, 0.03, 0.045), up=X, n=6, mat=DARKM, capk=1.5)
    b.blob(hs(0.045, 0, -0.012), (0, 0.016, 0), 0.014, 0.014, 'head', SKIN, up=X, mat=SKINM, n=8, k=6)
    for s in (1, -1):
        b.side = s
        nrm = hn(EYE_U, EYE_AZ)
        # the eye: a glossy black almond lens following the socket, outer corner raised
        ps = [EYE_L * (2 * i / 10 - 1) for i in range(11)]
        prof = [max(1 - (p / EYE_L) ** 2, 0.0) ** 0.62 for p in ps]
        b.tube([eye_at(p, 0.004 * w, 0.002) for p, w in zip(ps, prof)], [(0.003 + EYE_W * w, 0.003 + 0.024 * w) for w in prof],
               'head', (0.006, 0.005, 0.012), up=nrm, n=14, mat=EYEM, capk=0.8)
        # two highlights on it and the dark nostril
        for p, q, ln, wd in ((0.022, 0.017, 0.016, 0.009), (-0.03, -0.012, 0.007, 0.005)):
            c = eye_at(p, q, 0.002 + 0.022 * 0.86)
            b.blob(c, (eye_at(p + 0.01, q) - eye_at(p - 0.01, q)).normalized() * ln, wd, 0.004, 'head', (0.62, 0.62, 0.74),
                   up=hn(EYE_U, EYE_AZ + 0.1 * p / 0.08), n=8, k=6, mat=GLINTM)
        b.blob(hs(0.245, 0.085, 0.0), (0, 0, 0.006), 0.0045, 0.005, 'head', (0.035, 0.03, 0.045), up=X, mat=DARKM, n=6, k=5)
    b.side = 1
    warp(b)

# ------------------------------------------------------------------ halo: four floating crescents and three shards
# The halo is a flat ring behind the head, as in the keyframe, but turned: its face looks HYAW to the unit's right and
# HPITCH upward, halfway between straight ahead and the game camera (60 degrees to the right, 30 up), so it reads as
# a ring around the head from both. Everything of it is built in the ring's own frame and placed by HQ.
HPV = V((-0.02, 0, 2.44))                  # the head's centre: the ring turns about it
HYAW, HPITCH, HDIST = (radians(42) if _PAINT_POSE else 0.0), radians(18), 0.26
HQ = Matrix.Rotation(-HYAW, 3, 'Z') @ Matrix.Rotation(-HPITCH, 3, 'Y')
HQ4 = HQ.to_4x4()
HFACE = HQ @ V((1, 0, 0))                     # the ring's face normal
HC = HPV - HFACE * HDIST                      # centre of the rings

def hpt(a, r, dx=0.0, s=1):
    """Point of a halo ring of radius r at angle a (degrees from straight up, toward the ring's left for s = 1)."""
    y = sin(radians(a)) * r
    return HC + HQ @ V((dx + 0.16 * y * y, s * y, cos(radians(a)) * r))   # a shallow dish: the outer parts come forward

def hturn(rot):
    """A rotation given in the ring's frame, as a rotation in world axes."""
    return HQ4 @ rot @ HQ4.inverted()

HALO = (('haloU', 10, 110, 0.46), ('haloD', 50, 110, 0.66))   # name, first and last angle, ring radius (left crescents)
SHARDS = (('shardT', 0, 0.66, 0.075, 0.15), ('shardS', 42, 0.80, 0.055, 0.115))   # name, angle, radius, half width, half height

def build_halo(b):
    b.side = 1
    bone('halo', HC, HC + V((0, 0, 0.3)), 'chest')
    for s in (1, -1):
        sfx = '.L' if s > 0 else '.R'
        for name, a0, a1, R in HALO:
            am = (a0 + a1) / 2
            bone(name + sfx, hpt(am, R * 0.6, 0, s), hpt(am, R * 1.2, 0, s), 'halo')
            angs = [a0 + (a1 - a0) * i / 8 for i in range(9)]
            wid = [0.004, 0.030, 0.046, 0.056, 0.060, 0.058, 0.050, 0.034, 0.004]   # slim, pointed at both ends

            def col(t, th, co, R=R):
                l = HQ.inverted() @ (co - HC)
                inner = ss(R - 0.005, R - 0.045, V((0, l.y, l.z)).length)   # violet toward the ring's centre
                c = mix(SILVER, SILVER_L, ss(0.0, 1.0, sin(th)))
                c = mix(c, VIO, 0.85 * inner)
                return mix(c, VIO_D, max(ss(0.08, 0.02, t), ss(0.92, 0.98, t)))
            # a horn-shaped plate of nearly constant width, notched twice along its outer edge
            b.tube([hpt(a, R, 0, s) for a in angs], [(w, 0.012 + w * 0.20) for w in wid], name + sfx, col,
                   up=HFACE, k=28, n=14, e=4.0, capk=1.0,
                   mod=lambda t, th: 1 - 0.22 * max(ss(0.05, 0.0, abs(t - 0.36)), ss(0.05, 0.0, abs(t - 0.66))))
            # glowing inlays along the inner edge and a crystal in the middle of each face
            for f0, f1 in ((0.12, 0.34), (0.40, 0.62), (0.70, 0.90)):
                aa = [a0 + (a1 - a0) * f for f in (f0, (f0 + f1) / 2, f1)]
                b.tube([hpt(a, R - 0.026, 0.024, s) for a in aa], [(0.005, 0.005), (0.021, 0.016), (0.005, 0.005)],
                       name + sfx, mix(GEM, GEM_L, 0.3), up=HFACE, k=7, n=8, e=1.6, mat=GEMM)
            tang = hpt(am + 1, R, 0, s) - hpt(am - 1, R, 0, s)
            crystal(b, hpt(am, R + 0.016, 0.032, s), HFACE, tang, 0.028, 0.075, name + sfx)
            crystal(b, hpt(am, R + 0.0, -0.032, s), -HFACE, tang, 0.026, 0.075, name + sfx)
        name, a, r, w, h = SHARDS[1]
        bone(name + sfx, hpt(a, r, 0, s), hpt(a, r + 0.15, 0, s), 'halo')
        up = hpt(a, r + 0.1, 0, s) - hpt(a, r - 0.1, 0, s) + HQ @ V((0, 0, 0.12))
        crystal(b, hpt(a, r, 0, s), HFACE, up, w, h, name + sfx, depth=w * 0.8, setting=False)
        crystal(b, hpt(a, r, 0, s), -HFACE, up, w, h, name + sfx, depth=w * 0.8, setting=False)
    name, a, r, w, h = SHARDS[0]
    bone(name, hpt(a, r), hpt(a, r + 0.15), 'halo')
    crystal(b, hpt(a, r), HFACE, HQ @ Z, w, h, name, depth=w * 0.8, setting=False)
    crystal(b, hpt(a, r), -HFACE, HQ @ Z, w, h, name, depth=w * 0.8, setting=False)

# ------------------------------------------------------------------ arms
SH, EL, WR = V((0, 0.335, 1.97)), V((-0.05, 0.50, 1.63)), V((0.06, 0.585, 1.32))
HN, FT = V((0.085, 0.60, 1.19)), V((0.11, 0.595, 1.05))
FD = (WR - EL).normalized()
OUT_ = V((0, 1, 0.14)).normalized()

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, ua, fa, ha, fi = (n + sfx for n in ('shoulder', 'uarm', 'farm', 'hand', 'fingers'))
    bone(sh, (0, 0.22, 1.99), (0, 0.355, 2.03), 'chest', s)
    bone(ua, SH, EL, sh, s); bone(fa, EL, WR, ua, s); bone(ha, WR, HN, fa, s); bone(fi, HN, FT, ha, s)
    # pauldron: an angular main plate rising to an outer point, a lame under it, a round boss in front and a crystal
    warp(b, PW)
    plate(b, [(0, 0.16, 1.91), (0, 0.30, 1.985), (0, 0.44, 1.965), (0, 0.55, 1.905), (0, 0.635, 1.845)],
          [(0.095, 0.034), (0.152, 0.044), (0.138, 0.042), (0.06, 0.028), (0.004, 0.008)], sh, up=(0, 0.6, 0.8), bend=-0.42,
          k=None, n=20, e=4.2, capk=0.3)
    plate(b, [(0, 0.36, 1.87), (0, 0.48, 1.80), (0, 0.535, 1.70), (0, 0.55, 1.62)],
          [(0.14, 0.028), (0.135, 0.028), (0.06, 0.02), (0.004, 0.008)], sh,
          up=(0, 1, 0.25), bend=-0.32, k=None, n=16, c=SILVER_D, e=4.0, capk=0.3)
    plate(b, [(0, 0.42, 1.75), (0, 0.475, 1.67), (0, 0.485, 1.60), (0, 0.485, 1.54)],
          [(0.115, 0.024), (0.105, 0.026), (0.045, 0.02), (0.004, 0.008)], sh,
          up=(0, 1, 0.1), bend=-0.32, k=None, n=14, e=4.0, capk=0.3)
    crystal(b, (0, 0.385, 2.004), (0, 0.3, 0.95), (0, 0.95, -0.3), 0.058, 0.092, sh, depth=0.04)
    for sx in (1, -1):
        b.blob((0.145 * sx, 0.39, 1.81), (0.012 * sx, 0, 0), 0.032, 0.032, sh, VIO, n=8, k=6)
        b.blob((0.158 * sx, 0.39, 1.81), (0.008 * sx, 0, 0), 0.017, 0.017, sh, SILVER_L, n=8, k=6)
    warp(b)
    b.blob(SH, (0, 0.03, -0.06), 0.098, 0.098, ua, SUIT, mat=SUITM, n=12)
    # upper arm: bare grey skin with lean muscle, as in the keyframe
    b.seg(SH, EL, [(0, (0.074, 0.08)), (0.32, (0.086, 0.092)), (0.8, (0.064, 0.068)), (1, (0.056, 0.06))], 10, ua,
          lambda t, th, co: mix(SKIN, SKIN_D, ss(0.2, -0.7, sin(th)) * 0.7), up=X, n=14, e=2.2, mat=SKINM)
    b.blob(EL, (EL - SH).normalized() * 0.05, 0.062, 0.066, fa, SKIN_D, up=X, mat=SKINM)
    # vambrace with a raised outer plate and its crystal
    b.seg(EL, WR, [(0, (0.062, 0.066)), (0.18, (0.09, 0.096)), (0.75, (0.082, 0.088)), (0.93, (0.076, 0.082)), (1, (0.066, 0.07))],
          12, fa, lambda t, th, co: mix(SILVER, VIO, max(ss(0.12, 0.04, t), ss(0.86, 0.94, t))), up=X, n=16, e=2.5)
    plate(b, [EL.lerp(WR, t) + OUT_ * o for t, o in ((-0.10, 0.08), (0.4, 0.108), (0.92, 0.09))],
          [(0.045, 0.024), (0.092, 0.03), (0.055, 0.024)], fa, up=OUT_, bend=-0.3, k=9, n=12)
    crystal(b, EL.lerp(WR, 0.42) + OUT_ * 0.132, OUT_, FD, 0.046, 0.11, fa)
    b.tube([WR - FD * 0.03, WR + FD * 0.035], [(0.072, 0.076), (0.06, 0.062)], ha, VIO, up=X, k=4, n=12, e=2.4)
    b.blob(WR.lerp(HN, 0.55), (HN - WR) * 0.75, 0.056, 0.03, ha, SKIN, up=Y, mat=SKINM, n=10)
    fcol = lambda t, th, co: mix(SKIN, SKIN_D, 0.5 * sin(t * pi * 3) ** 6)
    if s > 0:   # the free hand: three long fingers and a thumb, slightly spread
        for dx, ln, sp in ((-0.038, 0.14, -0.03), (0.0, 0.165, 0.0), (0.038, 0.145, 0.035)):
            p = HN + X * dx
            b.tube([p - FD * 0.02, p + FD * ln * 0.5 + X * sp * 0.5 - Y * 0.004, p + FD * ln + X * sp - Y * 0.03], [0.02, 0.018, 0.012],
                   fi, fcol, k=8, n=7, mat=SKINM, capk=1.0, up=Y)
        p = WR.lerp(HN, 0.3) + X * 0.045
        b.tube([p, p + V((0.035, -0.01, -0.05)), p + V((0.04, -0.03, -0.11))], [0.018, 0.016, 0.011], ha, SKIN, k=7, n=7,
               mat=SKINM, capk=1.0, up=Y)
    else:       # the glaive hand: fingers closed around the shaft
        u, v = Y, GD.cross(Y).normalized()
        for o in (-0.036, 0.0, 0.036):
            c = GRIP + GD * o
            b.tube([c + (u * cos(radians(a)) + v * sin(radians(a))) * 0.037 for a in (20, 100, 180, 260, 330)], [0.017, 0.016, 0.016, 0.015, 0.012],
                   ha, fcol, k=10, n=7, mat=SKINM, capk=1.0, up=GD)
        c = GRIP - GD * 0.065
        b.tube([c + (u * cos(radians(a)) + v * sin(radians(a))) * 0.037 for a in (40, -40, -120, -190)], [0.018, 0.017, 0.015, 0.012],
               ha, SKIN, k=8, n=7, mat=SKINM, capk=1.0, up=GD)

# ------------------------------------------------------------------ glaive (right hand; built in left-side coordinates, mirrored)
GD = V((0.52, -0.20, -0.83)).normalized()              # from the butt spike down to the blade tip
GN = V((0.83, 0, 0.55)).normalized()               # across the shaft, forward and up: the blade's cutting edge side
GRIP = WR.lerp(HN, 0.85) - Y * 0.04                 # where the shaft passes through the fist
G = lambda t, n=0.0: GRIP + GD * t + GN * n         # point t along the shaft from the grip, n toward the edge side
BL0, BL1 = 0.54, 1.24                               # blade from/to along the shaft

def build_glaive(b):
    b.side = -1
    bone('glaive', GRIP, G(0.4), 'hand.R', -1)
    bone('blade', G(BL0), G(BL1), 'glaive', -1)
    gl = 'glaive'
    # shaft: silver above the hand, a dark wrapped grip below it
    b.tube([G(-0.66), G(-0.05)], [0.02, 0.02], gl, lambda t, th, co: mix(SILVER_D, SILVER, 0.5 + 0.5 * sin(th)), k=8, n=10)
    def wrap(t, th, co):
        return mix(SUIT, VIO_D, ss(0.3, 0.8, sin(t * 58 + th) ** 2) * 0.8)
    b.tube([G(-0.08), G(0.34)], [0.0235, 0.0235], gl, wrap, k=24, n=12, mat=SUITM,
           mod=lambda t, th: 1 + 0.07 * sin(t * 58 + th) ** 2)
    for t in (-0.09, 0.34, -0.36):
        b.tube([G(t - 0.018), G(t + 0.018)], [0.031, 0.031], gl, VIO if t > -0.3 else SILVER_L, k=4, n=10, e=2.4, capk=0.4)
    # head: a socket, a crystal on each face, a pair of horns hooking forward and a spur behind
    b.tube([G(0.34), G(0.40), G(0.47), G(0.56)], [(0.03, 0.03), (0.05, 0.034), (0.07, 0.03), (0.035, 0.022)], gl,
           lambda t, th, co: mix(SILVER, VIO, ss(0.75, 0.95, abs(cos(th)))), up=Y, k=10, n=14, e=2.8, capk=0.4)
    for sy in (1, -1):
        crystal(b, G(0.455) + Y * 0.03 * sy, Y * sy, GD, 0.03, 0.06, gl)
    b.tube([G(0.42, 0.04), G(0.40, 0.12), G(0.47, 0.17), G(0.56, 0.15)], [(0.03, 0.016), (0.034, 0.016), (0.024, 0.013), (0.003, 0.004)], gl,
           lambda t, th, co: mix(SILVER, SILVER_L, t), up=Y, k=10, n=8, e=2.6, capk=1.5)
    b.tube([G(0.43, -0.04), G(0.41, -0.11), G(0.47, -0.15), G(0.54, -0.125)], [(0.028, 0.016), (0.03, 0.016), (0.02, 0.013), (0.003, 0.004)], gl,
           lambda t, th, co: mix(SILVER, SILVER_L, t), up=Y, k=10, n=8, e=2.6, capk=1.5)
    # blade: single-edged crystal with a swept tip; constant-colour emissive, a pale core inside a violet edge
    path = [G(BL0), G(BL0 + 0.10, 0.012), G(BL0 + 0.36, 0.03), G(BL1, -0.03)]
    b.tube(path, [(0.034, 0.014), (0.095, 0.02), (0.085, 0.017), (0.004, 0.003)], 'blade', BLADE, up=Y, k=16, n=10, e=1.15,
           capk=2.0, mat=BLADEM)
    b.tube([G(BL0 + 0.03), G(BL0 + 0.12, 0.0), G(BL0 + 0.34, 0.012), G(BL1 - 0.10, -0.01)],
           [(0.014, 0.016), (0.044, 0.024), (0.038, 0.021), (0.003, 0.003)], 'blade', CORE, up=Y, k=12, n=8, e=1.15, capk=2.0, mat=COREM)
    # butt: a collar, two small prongs and a crystal spike
    b.tube([G(-0.64), G(-0.68), G(-0.72)], [(0.026, 0.026), (0.04, 0.03), (0.026, 0.024)], gl, SILVER_L, up=Y, k=6, n=10, e=2.6)
    for sn in (1, -1):
        b.tube([G(-0.69, 0.03 * sn), G(-0.75, 0.065 * sn), G(-0.82, 0.05 * sn)], [(0.016, 0.012), (0.014, 0.011), (0.003, 0.003)], gl,
               SILVER, up=Y, k=7, n=7, e=2.4, capk=1.5)
    b.tube([G(-0.70), G(-0.78), G(-0.95)], [(0.012, 0.012), (0.036, 0.028), (0.002, 0.002)], gl,
           lambda t, th, co: mix(GEM, GEM_L, ss(0.2, 1.0, sin(th))), up=Y, k=9, n=8, e=1.2, mat=GEMM, caps=(False, False))
    b.side = 1

# ------------------------------------------------------------------ legs
HIP, ANK = V((0, 0.15, 1.27)), V((-0.03, 0.26, 0.13))
L1, L2 = 0.57, 0.60
KNEE, _ = ik2(HIP, ANK, L1, L2, V((1, 0, 0)))
TOE = ANK + V((0.33, 0, -0.10))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, shn, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HIP, KNEE, 'pelvis', s); bone(shn, KNEE, ANK, th_, s); bone(ft, ANK, TOE, shn, s)
    td = (KNEE - HIP).normalized()
    b.blob(HIP + V((0, 0.01, -0.02)), td * 0.08, 0.122, 0.13, th_, SUIT, up=X, mat=SUITM, n=14)
    # thigh: grey skin-tight suit (the keyframe's thighs are bare grey), darker inside
    def tcol(t, th, co):
        return mix(SKIN_D, SKIN, ss(-0.5, 0.4, sin(th) * 0.7 + cos(th) * 0.7))
    b.seg(HIP, KNEE, [(0, (0.112, 0.126)), (0.3, (0.12, 0.134)), (0.85, (0.086, 0.096)), (1, (0.078, 0.086))], 12, th_, tcol,
          up=X, n=18, e=2.2, mat=SKINM)
    # tasset: a pointed plate hanging from the belt over the outside front of the thigh, with a crystal
    nrm = V((0.62, 0.78, 0)).normalized()
    plate(b, [HIP.lerp(KNEE, t) + nrm * o for t, o in ((-0.12, 0.112), (0.22, 0.146), (0.58, 0.132), (0.86, 0.10))],
          [(0.09, 0.026), (0.13, 0.032), (0.106, 0.028), (0.014, 0.016)], th_, up=nrm, bend=-0.34, k=12, n=14)
    crystal(b, HIP.lerp(KNEE, 0.26) + nrm * 0.178, nrm, td, 0.05, 0.10, th_)
    # knee cap: an angular plate with a trim rim
    plate(b, [KNEE + X * 0.072 + Z * 0.12, KNEE + X * 0.106, KNEE + X * 0.086 - Z * 0.11], [(0.048, 0.034), (0.086, 0.044), (0.046, 0.034)],
          shn, c=SILVER_L, bend=-0.4, k=8, n=12, e=3.6)
    b.blob(KNEE, td * 0.055, 0.08, 0.086, shn, SUIT, up=X, mat=SUITM)
    # greave
    b.seg(KNEE, ANK, [(0, (0.078, 0.085)), (0.25, (0.098, 0.11)), (0.75, (0.08, 0.087)), (0.92, (0.085, 0.092)), (1, (0.075, 0.08))],
          12, shn, lambda t, th, co: mix(mix(SILVER, SILVER_D, ss(0.2, -0.6, sin(th))), VIO, max(ss(0.84, 0.93, t), ss(0.1, 0.03, t))),
          up=X, n=16, e=2.5)
    plate(b, [KNEE.lerp(ANK, t) + X * o for t, o in ((0.12, 0.095), (0.45, 0.10), (0.85, 0.083))],
          [(0.054, 0.024), (0.072, 0.03), (0.046, 0.024)], shn, bend=-0.4, k=8, n=12)
    # boot
    y = ANK.y

    def bcol(t, th, co):
        c = mix(SILVER, VIO, max(ss(0.5, 0.58, t) * ss(0.7, 0.62, t), ss(0.2, 0.26, t) * ss(0.36, 0.3, t)))
        return mix(c, SUIT, ss(-0.55, -0.8, sin(th)))
    b.tube([(ANK.x - 0.135, y, 0.076), (ANK.x - 0.03, y, 0.10), (ANK.x + 0.13, y, 0.08), (ANK.x + 0.26, y, 0.058), (ANK.x + 0.33, y, 0.048)],
           [(0.074, 0.071), (0.092, 0.096), (0.10, 0.078), (0.094, 0.057), (0.064, 0.046)], ft, bcol, up=Z, k=14, n=16, e=3.0, capk=0.5)
    b.blob(ANK + Z * 0.02, (0, 0, 0.055), 0.092, 0.096, ft, VIO_D, up=X, n=12)
    b.blob(ANK + V((0.0, 0.094, -0.02)), (0, 0.012, 0), 0.03, 0.03, ft, SILVER_L, n=8, k=6, up=X)

def build(b):
    build_torso(b)
    build_head(b)
    build_halo(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
    build_glaive(b)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.70, 0.60
d = radians

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(1, 0, 0), ph=ph, lift=0.17, s=s, droop=22)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def halo_pose(fk, w, flare=0.0, k=1.0):
    """The halo floats: it bobs, the crescents breathe out and in, the shards drift. flare pushes everything outward.
    k scales the floating (not the flare): 0 leaves every part in its rest place."""
    fk['halo'] = (hturn(Rx(d(1.5) * k * sin(w))), (0, 0, 0.022 * k * sin(2 * w + 0.6)))
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i, (name, a0, a1, _) in enumerate(HALO):
            am = d((a0 + a1) / 2)
            out = HQ @ V((0, s * sin(am), cos(am)))
            fk[name + sfx] = (hturn(Rx(s * d(3.0) * k * sin(w + i * 1.6) + s * d(10) * flare * (1 if i else -1))),
                              out * (0.016 * k * sin(2 * w + i * 2.1 + s) + 0.16 * flare))
        am = d(SHARDS[1][1])
        fk['shardS' + sfx] = (hturn(Rx(s * d(8) * k * sin(w + 1.0))),
                              HQ @ V((0, s * sin(am), cos(am))) * (0.02 * k * sin(2 * w + 2.5 + s) + 0.22 * flare))
    fk['shardT'] = (hturn(Rx(d(6) * k * sin(w))), HQ @ V((0, 0, 1)) * (0.025 * k * sin(2 * w + 1.4) + 0.22 * flare))

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = -d(5.0) * cos(w)            # the hip of the leading leg goes forward (left leads at phi = 0)
    fk = {
        'pelvis': (Rz(yaw) @ Rx(d(2.0) * sin(w)), (0, 0.02 * sin(w), -0.04 + 0.02 * cos(2 * w + 0.5))),
        'spine': (Rz(-0.8 * yaw) @ Ry(d(2.5)),),
        'chest': (Rz(-1.0 * yaw) @ Rx(-d(1.5) * sin(w)) @ Ry(d(1.5) * sin(2 * w)),),
        'neck': (Rz(0.5 * yaw),),
        'head': (Rz(0.3 * yaw) @ Ry(-d(3.0) + d(1.5) * sin(2 * w - 0.8)),),
        'tabard': (Ry(-d(9) - d(5) * sin(2 * w + 0.4)),),
    }
    # the left arm swings freely; the right one carries the glaive at the ready, blade forward
    sw = cos(w - 0.25)
    fk['shoulder.L'] = (Ry(d(4) * sw),)
    fk['uarm.L'] = (Ry(d(15) * sw) @ Rx(-d(3)),)
    fk['farm.L'] = (Ry(-d(10) - d(9) * (0.5 - 0.5 * cos(w - 0.7))),)
    fk['hand.L'] = (Ry(-d(4) * sw),)
    fk['fingers.L'] = (Rx(d(10)),)
    fk['uarm.R'] = (Ry(d(4) - d(4) * sw) @ Rx(d(4)),)
    fk['farm.R'] = (Ry(-d(30) + d(3) * sin(2 * w)),)
    fk['glaive'] = (Ry(-d(6) + d(2.5) * sin(2 * w + 1.0)),)
    halo_pose(fk, w)

    def foot(lg):
        off, sw_ = step(lg, phi, STRIDE, DUTY, 0.02)
        return off + V((0, -lg['s'] * 0.05, 0)), sw_      # the walk is narrower than the rest stance
    return fk, foot, {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose: the chest rises and the weight shifts to one side, the head turns
    aside and back, the tabard and the free arm sway, the glaive tips forward and back, the halo bobs while its
    crescents open and close and the shards drift. One small gesture: the free hand's fingers curl (frames 18-34).
    The feet stay planted."""
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)
    curl = curve([(0, 0, 's'), (18, 0, 's'), (24, 1, 's'), (28, 0.7, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rz(d(5) * sin(w)) @ Rx(d(3) * sin(w)), (0, 0.06 * sin(w), -0.05 * br)),
        'spine': (Ry(-d(3.5) * br) @ Rx(-d(3) * sin(w)),),
        'chest': (Ry(-d(5) * br) @ Rz(d(5) * osc(w, 0.6)),),
        'neck': (Rz(d(5) * osc(w, 0.8)),),
        'head': (Rz(d(16) * osc(w, 1.3)) @ Ry(d(3.5) * osc(2 * w, 0.5)),),
        'tabard': (Ry(d(11) * osc(w, 1.4)) @ Rx(d(3) * osc(w, 0.7)),),
        'shoulder.L': (Ry(d(2) * osc(w, 0.5)),),
        'shoulder.R': (Ry(-d(2.5) * br),),
        'uarm.L': (Ry(d(11) * osc(w, 0.9)) @ Rx(-d(7) * br),),
        'farm.L': (Ry(-d(14) * br - d(22) * curl),),
        'hand.L': (Ry(-d(10) * curl),),
        'fingers.L': (Ry(-d(30) * curl),),
        'uarm.R': (Ry(-d(9) * br) @ Rx(d(5) * osc(w, 0.6)),),
        'farm.R': (Ry(-d(12) * osc(w, 0.5)),),
        'glaive': (Ry(d(12) * osc(w, 1.1)) @ Rx(d(3) * osc(w, 1.8)),),
        'halo': (hturn(Rx(d(5) * sin(w))), (0, 0, 0.10 * osc(2 * w, 0.6))),
        'shardT': (hturn(Rx(d(14) * sin(w))), HQ @ V((0, 0, 1)) * 0.07 * osc(2 * w, 1.4)),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i, (name, a0, a1, _) in enumerate(HALO):
            am = d((a0 + a1) / 2)
            out = HQ @ V((0, s * sin(am), cos(am)))
            fk[name + sfx] = (hturn(Rx(s * d(9) * osc(w, i * 1.6))), out * 0.09 * osc(2 * w, i * 2.1 + s))
        am = d(SHARDS[1][1])
        fk['shardS' + sfx] = (hturn(Rx(s * d(16) * osc(w, 1.0))), HQ @ V((0, s * sin(am), cos(am))) * 0.06 * osc(2 * w, 2.5 + s))
    return fk, planted, {'blade': 1 + 0.06 * (0.5 - 0.5 * cos(2 * w))}

CHARGE, LAUNCH = 7.0, 11.0   # pose frames: the glaive is levelled and drawn back; the energy glaive leaves the blade

def attack(f):
    """Glaive Cannon: the glaive swings up level and is drawn back beside the chest (0-7) while the free hand aims;
    the blade swells and the halo flares (7-10); a short thrust (10-12) flings the energy glaive off at 11; the body
    recoils and is back in the rest pose at 24. The feet stay planted."""
    def c(keys):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    twist = c([(7, -24, 's'), (9.5, -27, 's'), (12, 16, 'i'), (15, 11, 's')])
    lean = c([(7, -6, 's'), (9.5, -8, 's'), (12, 11, 'i'), (15, 8, 's')])
    fk = {
        'pelvis': (Rz(d(twist * 0.2)), (c([(7, -0.06, 's'), (9.5, -0.08, 's'), (12, 0.15, 'i'), (15, 0.12, 's')]), 0,
                                        c([(7, -0.03, 's'), (12, -0.07, 'i'), (15, -0.06, 's')]))),
        'spine': (Rz(d(twist * 0.3)) @ Ry(d(lean * 0.5)),),
        'chest': (Rz(d(twist * 0.5)) @ Ry(d(lean * 0.5)),),
        'neck': (Rz(-d(twist * 0.45)),),
        'head': (Rz(-d(twist * 0.4)) @ Ry(d(c([(7, 3, 's'), (12, -7, 'i'), (15, -4, 's')]))),),
        'tabard': (Ry(d(c([(7, 6, 's'), (12, -16, 'i'), (15, -10, 's')]))),),
    }
    # glaive arm: pitch only in the world's XZ plane (the torso's twist is taken out again), so the blade aims forward
    ua = c([(7, 28, 's'), (9.5, 34, 's'), (12, -72, 'i'), (15, -60, 's')])
    fa = c([(7, -92, 's'), (9.5, -99, 's'), (12, 6, 'i'), (15, 0, 's')])
    fk['shoulder.R'] = (Ry(d(ua * 0.12)),)
    fk['uarm.R'] = (Ry(d(ua * 0.88)) @ Rz(-d(twist)) @ Rx(d(c([(7, 10, 's'), (12, 2, 'i'), (15, 0, 's')]))),)
    fk['farm.R'] = (Ry(d(fa)),)
    fk['glaive'] = (Ry(d(c([(7, -2, 's'), (12, -1, 'i'), (13.5, -9, 'o'), (16, 0, 's')]))),)
    # free arm: the open hand reaches forward to aim, then sweeps back as the glaive arm thrusts
    ul = c([(7, -62, 's'), (9.5, -66, 's'), (12, 32, 'i'), (15, 26, 's')])
    fk['uarm.L'] = (Ry(d(ul)) @ Rx(-d(c([(7, 4, 's'), (12, 14, 'i'), (15, 10, 's')]))),)
    fk['farm.L'] = (Ry(d(c([(7, -24, 's'), (12, -12, 'i'), (15, -14, 's')]))),)
    fk['hand.L'] = (Ry(d(c([(7, -30, 's'), (9.5, -34, 's'), (12, 0, 'i')]))),)
    fk['fingers.L'] = (Ry(d(c([(7, -18, 's'), (9.5, -20, 's'), (12, 10, 'i'), (15, 6, 's')]))),)
    flare = c([(5, 0.0, 's'), (10, 1.0, 'i'), (12.5, -0.25, 'o'), (16, 0.05, 's')])
    # the halo's floating fades in over the first four frames and out over the last four: the clip starts and ends
    # with every crescent and shard exactly in its rest place, as Idle does
    halo_pose(fk, 2 * pi * f / ATTACK_FRAMES, flare, ss(0, 4, f) * (1 - ss(ATTACK_FRAMES - 4, ATTACK_FRAMES, f)))
    scales = {'blade': 1 + c([(6.5, 0.0, 's'), (10.5, 0.42, 'i'), (12, -0.12, 'o'), (15, 0.0, 's')])}
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: the energy glaive flying off
SPEED = 0.62          # units per frame
_launch = {}

def _muzzle():
    """Blade base and tip in world space at the current frame."""
    pb = bpy.data.objects['astral_vagrantRig'].pose.bones['blade']
    return pb.head.copy(), pb.tail.copy()

def _origin(f):
    if 'p' not in _launch:      # the first sample of every projectile trail is taken at the launch frame
        sc = bpy.context.scene
        sc.frame_set(int(LAUNCH + 1))
        h, t = _muzzle()
        _launch['p'] = h.lerp(t, 0.7)
        _launch['p'].y = t.y
        sc.frame_set(int(f), subframe=f - int(f))
    return _launch['p']

def wing(axis):
    """One half of the flying glaive: the ribbon swept by a slanted edge from the point back to a barb."""
    def seg(f):
        p = _origin(f) + X * SPEED * (f - (LAUNCH + 1))
        return p + V(axis) - X * 0.42, p + X * 0.36
    return seg

def petal(a0, r):
    """One ray of the launch flash: a narrow wedge swept in a frame around the launch point, in the blade's plane."""
    def seg(f):
        a = radians(a0 + 26 * ((f - (LAUNCH + 0.5)) / 1.25 * 2 - 1))
        c = _origin(f) + X * 0.12
        return c, c + V((cos(a), 0, sin(a))) * r
    return seg

def charge(f):
    """The energy glaive forming: the ribbon grows out along the levelled blade and past its tip."""
    h, t = _muzzle()
    u = (f - (CHARGE + 1)) / (LAUNCH - CHARGE)
    return h, h.lerp(t, 0.4 + 1.1 * u) + Z * 0.10 * sin(u * 7)

FX = dict(clip='Attack', color=BLADE, trails=[
    dict(bone='blade', window=(3.0, 8.0), reach=0.4, sparks=0.08, fade=3.0),
    dict(seg=charge, window=(CHARGE + 1, LAUNCH + 1), reach=0.9, sparks=0.03, fade=3.0, color=CORE),
] + [dict(seg=petal(a0, r), window=(LAUNCH + 0.5, LAUNCH + 1.75), reach=0.85, sparks=0.0, fade=3.0, color=CORE)
     for a0, r in ((0, 0.62), (60, 0.34), (120, 0.46), (180, 0.30), (240, 0.46), (300, 0.34))] + [dict(seg=wing(ax), window=(LAUNCH + 1, LAUNCH + 7.5), reach=1.0, sparks=sp, fade=4.0, spark_size=1.5)
     for ax, sp in (((0, 0, 0.34), 0.05), ((0, 0, -0.34), 0.05), ((0, 0.26, 0), 0.0), ((0, -0.26, 0), 0.0))])

UNIT = dict(
    slug='astral_vagrant',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/astral_vagrant_idle.png',
    describe='a slender grey alien with a large bald head and black almond eyes, in silver-white plate armour with violet trim and violet crystals, holding a glaive (a staff with a glowing violet crystal blade pointing down and a crystal spike on the upper end) in its right hand, with a floating halo of four curved silver armour segments and violet crystal shards behind its head and shoulders',
    paint_style='polished silver-white armour plates with violet trim lines and faceted violet crystal insets, dark grey-violet undersuit at the joints, smooth pale grey skin on the head, upper arms and thighs, glossy black eyes, a dark wrapped staff grip, a glowing violet crystal blade.',
    build=build,
    frame=((0.05, 0, 1.47), 2.6),   # the figure, not the reach of the glaive and the halo
    materials=MATS,
    limb_bones=('shoulder', 'uarm', 'farm', 'hand', 'fingers', 'glaive', 'blade'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=FX,
)
run(UNIT, __file__)
