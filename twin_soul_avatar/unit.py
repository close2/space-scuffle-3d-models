"""Twin-Soul Avatar (cosmic_enclave): two merged psionic adepts as one broad hovering giant of violet energy with two
calm faces side by side and a crown of violet flame, wearing separate floating silver plates with dark violet rims
and violet diamond crystals, long two-pronged bracers and loose plate shards around shoulders and arms.
Run: ../kit/unit.sh twin_soul_avatar nopaint stills clip=Walk fast"""
import sys, os, json, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit as K
from unitkit import *
from clipkit import *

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
# energy: luminous violet, lilac-pink along the middle of each limb and around the chest core, deeper violet at the
# joints, hands and feet; the lightning veins are separate emissive strands (Glow), the core is its own material
EN = L(0.58, 0.32, 0.92); EN_D = L(0.31, 0.14, 0.70); EN_P = L(0.90, 0.70, 0.99); EN_L = L(1.0, 0.93, 1.0)
EN_V = L(0.90, 0.72, 1.0)
FACE = L(0.76, 0.62, 0.97); FACE_D = L(0.45, 0.27, 0.78); FACE_L = L(0.98, 0.93, 1.0)
FACE_S = L(0.30, 0.15, 0.62); EYE_G = L(1.0, 0.96, 1.0)
FL_B = L(0.40, 0.13, 0.80); FL_M = L(0.62, 0.27, 0.95); FL_T = L(0.96, 0.80, 1.0)
GEM = L(0.50, 0.05, 0.92); GEM_L = L(0.85, 0.40, 1.0)
PSI = (0.42, 0.11, 1.0); CORE = (0.85, 0.62, 1.0); VEIN = (1.0, 0.70, 1.0); HEARTC = (1.0, 0.76, 1.0); EYE = (0.93, 0.86, 1.0)
ARM, ENM, GEMM, GLOWM, FLAME, FACEM, EYEM, COREM = range(8)
# The armour and its crystals are painted. Body, faces and flame keep their vertex colours (paint=False): they glow
# moderately, so their form shading survives, and no view's paint smears across them.
MATS = [
    dict(name='Armour', rough=0.34, coat=0.5, metallic=0.1, emit=0.10),
    dict(name='Energy', rough=0.55, coat=0.0, emit=0.45, paint=False),
    dict(name='Crystal', rough=0.10, coat=1.0, emit=0.8),
    dict(name='Glow', color=VEIN, emit=0.9, rough=0.4),
    dict(name='Flame', rough=0.6, coat=0.0, emit=0.6, paint=False),
    dict(name='Face', rough=0.6, coat=0.0, emit=0.22, paint=False),
    dict(name='Eye', color=EYE, emit=3.0, rough=0.3),
    dict(name='Core', color=HEARTC, emit=0.85, rough=0.4),
]

# painted look (Standard view transform, brighter world): name -> (base colour factor, emission strength)
# The game (tools/unit_models/reduce.py, unit_model.wgsl) keeps of a textured material only the atlas colour and ONE
# emission strength (max emissiveFactor x emissive strength); it shows atlas x (light + strength). An emissive
# texture, alpha and the base colour factor are dropped. So the glow is made of a high strength on the energy
# materials and of an atlas that carries the light's structure itself (energy_rgb): deep saturated violet, bright
# clouds, near-white lightning and core. The atlas is also the emissive texture of the .glb for other viewers.
SELF_LIT = {'Energy': (0.40, 1.5), 'Flame': (0.50, 0.80), 'Face': (0.70, 0.50), 'Crystal': (0.60, 0.55)}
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

def use_atlas_repaint(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the energy texels again, without a new projection
        energy_texels(ob)
    use_atlas(ob)
K.use_atlas = use_atlas_repaint

# ------------------------------------------------------------------ the energy body, painted per texel into the atlas
def _noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    import numpy as np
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

E_DEEP = L(0.20, 0.07, 0.50); E_MID = L(0.47, 0.19, 0.86); E_HOT = L(0.80, 0.45, 1.0); E_WHITE = (1.0, 0.90, 1.0)

def energy_rgb(P):
    """Linear colour of the energy body at the rest-pose points P (n, 3): deep violet with brighter clouds, forked
    near-white lightning with a pink halo, pink to white around the chest core, darker far from it."""
    import numpy as np
    sm = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
    lerp = lambda a, b, f: a + (np.array(b, np.float32) - a) * f[:, None]
    P = P.astype(np.float32)
    r = np.linalg.norm(P - np.array(HEART, np.float32), axis=1)
    cloud = _noise(P, 1, 2.6) + 0.5 * _noise(P, 2, 6.0)
    c = lerp(np.tile(np.array(E_DEEP, np.float32), (len(P), 1)), E_MID, sm(-0.35, 0.45, cloud))
    c = lerp(c, E_DEEP, 0.55 * sm(1.0, 1.9, r))
    warp = np.stack([_noise(P, 3 + k, 9.0) for k in range(3)], 1) * 0.045      # jagged, like lightning
    near = sm(1.3, 0.3, r)                                                       # more and brighter toward the core
    for seed, freq, wd, amt in ((7, 4.2, 0.030, 1.0), (8, 7.5, 0.040, 0.65)):
        v = _noise(P + warp, seed, freq)
        on = sm(-0.25, 0.15, _noise(P, seed + 10, 1.8)) * (0.55 + 0.45 * near) * amt
        c = lerp(c, E_HOT, 0.60 * np.exp(-(v / (wd * 4.5)) ** 2) * on)
        c = lerp(c, E_WHITE, np.exp(-(v / wd) ** 2) * on)
    c = lerp(c, E_HOT, 0.75 * sm(0.52, 0.18, r))
    return lerp(c, E_WHITE, 0.8 * sm(0.25, 0.06, r))

def energy_texels(ob, R=2048):
    """Repaints the atlas texels of the Energy material with energy_rgb of their rest position."""
    import numpy as np
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    pos = np.zeros((R, R, 3), np.float32)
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
        pos[ys, xs] = np.stack([w0[m], w1[m], w2[m]], 1) @ co[tv[t]]
        mat[ys, xs] = tm[t]
    path = os.path.join(K.OUT, 'tex', 'atlas.png')
    out = ((np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    sel = mat == ENM
    out[sel] = energy_rgb(pos[sel])
    fys, fxs = np.nonzero(mat == FACEM)     # the faces: face_colour at texel instead of vertex resolution
    fw, lf = V((cos(YAW), sin(YAW), 0)), V((-sin(YAW), cos(YAW), 0))
    for y_, x_ in zip(fys, fxs):
        q = V(pos[y_, x_]); q.y = abs(q.y)
        rel = q - (HC + Y * FY * HS)
        z = max(FZ0, min(FZ1, rel.z / HZ))
        pf = fprof(z)
        a = atan2(-rel.dot(lf) / (pf[1] * HW), (rel.dot(fw) - pf[3] * HS) / (pf[2] * HS))
        out[y_, x_] = face_colour(z, a)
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
    print('PAINT energy: %d texels, faces: %d' % (int(sel.sum()), len(fys)), flush=True)

_bake_atlas = K.bake_atlas

def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    energy_texels(ob, R)
K.bake_atlas = bake_atlas

X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians
HEART = V((0.30, 0, 2.20))     # the pale core behind the chest crystal

def g(x, s):
    return exp(-(x / s) ** 2)

def energy(t, th, co):
    """The body: violet with slow lighter and darker clouds, lilac-pink toward the chest core and almost white right
    at it, deeper toward hands and feet."""
    r = (co - HEART).length
    c = mix(EN, EN_D, ss(0.6, 1.7, r))
    c = mix(c, EN_P, 0.40 * (0.5 + 0.5 * sin(co.x * 7 + co.z * 5 + 1.3 * sin(co.y * 6))))
    c = mix(c, EN_D, 0.55 * ss(0.45, 1.0, 0.5 + 0.5 * sin(co.y * 8 - co.z * 6.5 + 1.7 * sin(co.x * 5 + co.z * 3))))
    v1 = abs(sin(co.z * 8.0 + 2.2 * sin(co.x * 9.0 + co.y * 6.0) + co.y * 3.0))
    c = mix(c, EN_V, ss(0.16, 0.02, v1) * 0.35)                              # faint veins under the raised ones
    c = mix(c, EN_P, ss(0.85, 0.28, r) * 0.75)
    return mix(c, EN_L, ss(0.42, 0.08, r) * 0.9)

def limb(t, th, co):
    """A limb segment: lilac-pink along its middle, the body's deeper violet toward the joints at its ends."""
    return mix(mix(energy(t, th, co), EN_D, 0.45 * (1 - sin(pi * t)) ** 1.5), EN_P, 0.70 * sin(pi * t) ** 1.5)

def sp(c, e):
    return copysign(abs(c) ** (2 / e), c)

def limb_skin(p0, p1, keys, up, k=1.05):
    """f(t, th) -> a point just above the surface of the b.seg limb with these arguments."""
    p0, p1 = V(p0), V(p1)
    tg = (p1 - p0).normalized()
    nrm = (V(up) - tg * V(up).dot(tg)).normalized()
    side = tg.cross(nrm)
    def f(t, th):
        r = keyed(keys, max(0.0, min(1.0, t)))
        return p0.lerp(p1, t) + (side * r[0] * cos(th) + nrm * r[1] * sin(th)) * k
    return f

def veins(b, f, path, bone, seed, su=1.0, sv=1.0, r=0.0065):
    """Branching lightning on a surface: a raised emissive strand through `path` (surface coordinates of f, of which
    one unit is su and sv metres), with a forked side branch at every bend, alternating sides."""
    rnd = random.Random(seed)
    P = [V((u * su, v * sv)) for u, v in path]
    P = [P[0]] + [p + V((rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * 0.012 for p in P[1:]]
    rot = lambda v, a: V((v.x * cos(a) - v.y * sin(a), v.x * sin(a) + v.y * cos(a)))

    def strand(pts2, r0):
        pts = [f(p.x / su, p.y / sv) for p in pts2]
        n = len(pts)
        b.tube(pts, [r0 * (1 - 0.75 * (i / (n - 1)) ** 1.5) for i in range(n)], bone, VEIN, n=5, mat=GLOWM, capk=1.0)
    strand(P, r)
    for i in range(1, len(P) - 1):
        sgn = 1 if (i + seed) % 2 else -1
        d1 = rot((P[i + 1] - P[i - 1]).normalized(), sgn * d(rnd.uniform(40, 70)))
        l = (P[i + 1] - P[i]).length * rnd.uniform(0.6, 0.95)
        q1 = P[i] + d1 * l * 0.5
        q2 = q1 + rot(d1, -sgn * d(rnd.uniform(25, 55))) * l * 0.5
        r1 = r * 0.62 * (1 - 0.4 * i / len(P))
        strand([P[i], q1, q2], r1)
        if rnd.random() < 0.6:
            strand([q1, q1 + rot(d1, sgn * d(rnd.uniform(35, 60))) * l * 0.32], r1 * 0.7)

def plate(b, pts, radii, bone, c=SILVER, r=TRIM_D, up=X, bend=-0.25, e0=0.76, ends=True, **kw):
    """An armour plate: a thick slab, lighter on its outer face, with the dark violet rim along its edges and ends."""
    def col(t, th, co):
        f = ss(e0, e0 + 0.08, abs(cos(th)) ** 0.7) if e0 < 1 else 0.0
        if ends:
            f = max(f, ss(0.15, 0.08, t), ss(0.85, 0.92, t))
        base = mix(mix(c, SILVER_L, ss(0.2, 1.0, sin(th)) * 0.5), SILVER_D, ss(-0.2, -1.0, sin(th)) * 0.6)
        return mix(mix(base, r, f), EN_P, 0.45 * g((co - HEART).length, 0.30))     # the core lights the plates next to it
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

def blend(b0, b1, lo, hi):
    """Vertex weights sliding from bone b0 to b1 with height."""
    return lambda t, co: [(b0, 1 - ss(lo, hi, co.z)), (b1, ss(lo, hi, co.z))]

# ------------------------------------------------------------------ torso: broad chest, real depth
#        z,     (half width, half depth), centre x
TORSO = [(1.48, (0.20, 0.17), 0.00), (1.62, (0.30, 0.235), 0.00), (1.78, (0.265, 0.215), 0.01), (1.92, (0.275, 0.225), 0.02),
         (2.08, (0.345, 0.275), 0.03), (2.26, (0.40, 0.305), 0.03), (2.40, (0.35, 0.265), 0.02), (2.50, (0.16, 0.14), 0.00)]
TP = cr([(cx, 0, z) for z, _, cx in TORSO], 33)
TR = cr([(r[0] * 1.14, r[1] * 1.08) for _, r, _ in TORSO], 33)

def surf(z, phi, k=1.07, e=2.0):
    """A point just outside the torso at height z; phi is the angle from straight ahead toward the left. e=2.3 follows
    the torso's own cross-section exactly (for the veins)."""
    for i in range(len(TP) - 1):
        if z <= TP[i + 1].z:
            break
    f = max(0.0, min(1.0, (z - TP[i].z) / (TP[i + 1].z - TP[i].z)))
    p, r = TP[i].lerp(TP[i + 1], f), TR[i].lerp(TR[i + 1], f)
    return V((p.x + r[1] * sp(cos(phi), e) * k, r[0] * sp(sin(phi), e) * k, z))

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
        # lightning veins: from the core down the chest and belly, up to the neck, down the flanks and the back
        paths = ([(2.10, 0.20), (2.02, 0.38), (1.95, 0.28), (1.86, 0.50), (1.76, 0.40)],
                 [(2.06, 0.06), (1.98, 0.16), (1.90, 0.04), (1.81, 0.18), (1.73, 0.08)],
                 [(2.30, 0.07), (2.37, 0.17), (2.44, 0.08)],
                 [(2.00, 1.25), (1.92, 1.48), (1.84, 1.30), (1.76, 1.52)],
                 [(2.02, 2.2), (1.92, 2.5), (1.82, 2.3), (1.72, 2.6)])
        for i, pth in enumerate(paths):
            veins(b, lambda z, phi: surf(z, phi, 1.035, 2.3), pth, tw, 10 * i + s, sv=0.30)
    b.side = 1
    # the core: a pale glowing diamond of energy on the chest behind the crystal, reaching under the plates beside it
    c0 = surf(2.19, 0, 1.0)
    b.tube([c0 - Z * 0.30, c0 - Z * 0.03, c0 + Z * 0.24], [(0.004, 0.004), (0.19, 0.062), (0.004, 0.004)], 'chest', HEARTC,
           up=X, e=1.25, n=12, k=9, caps=(False, False), mat=COREM)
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
    nose = 0.27 * g(a, 0.14) * ss(0.075, -0.04, z) * ss(-0.082, -0.052, z) + 0.05 * g(a, 0.12) * g(z - 0.04, 0.04)
    bz = 0.050 + 0.020 * min(aa, 0.7) / 0.7                   # a stern brow: low over the nose, rising outward
    brow = 0.135 * g(z - bz, 0.017) * g(a, 0.85)
    sock = -0.165 * g(aa - 0.42, 0.19) * g(z - 0.018, 0.025)
    cheek = 0.085 * g(aa - 0.68, 0.22) * g(z + 0.030, 0.028)     # cheekbone, and the hollow under it
    hollow = -0.065 * g(aa - 0.55, 0.22) * g(z + 0.095, 0.035)
    jaw = 0.13 * g(aa - 0.95, 0.30) * g(z + 0.140, 0.032)        # the corner of the jaw
    lips = 0.06 * g(a, 0.26) * g(z + 0.100, 0.013)
    dent = -0.035 * g(a, 0.3) * g(z + 0.128, 0.012) - 0.03 * g(a, 0.2) * g(z + 0.078, 0.008)
    chin = 0.11 * g(a, 0.42) * g(z + 0.168, 0.026)
    return 1 + nose + brow + sock + cheek + hollow + jaw + lips + dent + chin

def face_colour(z, a):
    aa = abs(a)
    c = mix(FACE, FACE_D, 0.95 * g(aa - 0.42, 0.23) * g(z - 0.026, 0.034))                 # eye sockets
    c = mix(c, FACE_S, 0.9 * g(aa - 0.40, 0.26) * g(z - 0.040, 0.011))                    # the brow's shadow over the eye
    c = mix(c, FACE_S, 0.55 * g(aa - 0.55, 0.20) * g(z + 0.095, 0.032))                   # the hollow under the cheekbone
    c = mix(c, FACE_D, 0.45 * ss(0.75, 1.15, aa) * g(z + 0.02, 0.09))                     # the side plane of the face
    c = mix(c, FACE_D, 0.5 * g(aa - 0.21, 0.07) * g(z + 0.045, 0.03))                     # beside the nose
    c = mix(c, FACE_D, 0.55 * g(a, 0.3) * g(z + 0.128, 0.014))                            # under the lip
    c = mix(c, FACE_D, 0.5 * g(a, 0.16) * g(z + 0.078, 0.009))                            # under the nose
    c = mix(c, FACE_L, 0.55 * g(a, 0.07) * ss(0.07, -0.03, z) * ss(-0.075, -0.05, z)      # nose ridge
            + 0.6 * g(z - 0.070, 0.012) * g(a, 0.8) + 0.55 * g(aa - 0.68, 0.18) * g(z + 0.030, 0.022)
            + 0.45 * g(a, 0.22) * g(z + 0.165, 0.022) + 0.35 * g(aa - 1.0, 0.2) * g(z + 0.145, 0.02))
    bz = 0.050 + 0.020 * min(aa, 0.7) / 0.7
    c = mix(c, FACE_S, 0.85 * g(z - (bz - 0.014), 0.0045) * ss(0.12, 0.22, aa) * ss(0.80, 0.66, aa))   # the brow's lower edge
    c = mix(c, FACE_S, 0.6 * g(aa - 0.16, 0.035) * ss(0.045, 0.02, z) * ss(-0.075, -0.05, z))         # the sides of the nose
    c = mix(c, FACE_S, 0.35 * ss(-0.150, -0.172, z) * ss(0.50, 0.75, aa) * ss(-0.215, -0.19, z))   # under the jaw
    c = mix(c, EYE_G, 0.95 * g(aa - 0.42, 0.105) * g(z - 0.018, 0.013)                    # the eyes light their sockets
            + 0.40 * g(aa - 0.45, 0.17) * g(z + 0.004, 0.020))
    c = mix(c, FACE_S, 0.85 * g(a, 0.22) * g(z + 0.100, 0.0065))                           # the line of the mouth
    c = mix(c, FACE_D, ss(0.85, 1.5, aa) * 0.55)
    c = mix(c, FACE_D, 0.4 * ss(-0.10, -0.19, z) * ss(0.25, 0.7, aa))                     # under the jaw line                                          # the side of the head
    c = mix(c, EN, ss(1.5, 2.2, aa))                                                      # the back of it
    c = mix(c, FL_M, ss(0.12, 0.20, z) * 0.8)                                             # the crown turns to flame
    return mix(c, EN, ss(-0.175, -0.215, z) * 0.6)

def chainw(ch, t0=0.0, t1=1.0):
    """Vertex weights along a flame tongue: its three chain bones (ch + '1'..'3') take over one after the other."""
    def w(t, co):
        u = t0 + (t1 - t0) * t
        a, c = ss(0.12, 0.40, u), ss(0.48, 0.80, u)
        return [(ch + '1', 1 - a), (ch + '2', a * (1 - c)), (ch + '3', a * c)]
    return w

# The crown: eight wispy tongues of different lengths that lean and curl toward the avatar's right (as in the artwork).
#   control points from the root to the tip, root radius, bone chain
FLAMES = [
    ([(-0.02, 0.00, 2.94), (-0.05, -0.01, 3.16), (-0.09, -0.10, 3.37), (-0.11, -0.27, 3.52), (-0.10, -0.42, 3.54), (-0.09, -0.50, 3.47)], 0.100, 'hair'),
    ([(0.00, 0.14, 2.95), (-0.02, 0.17, 3.12), (-0.05, 0.13, 3.29), (-0.08, 0.02, 3.43), (-0.09, -0.10, 3.50)], 0.078, 'hairb'),
    ([(-0.03, 0.25, 2.91), (-0.04, 0.31, 3.03), (-0.06, 0.31, 3.16), (-0.08, 0.24, 3.27), (-0.08, 0.16, 3.31)], 0.056, 'hair'),
    ([(0.00, -0.14, 2.95), (-0.03, -0.20, 3.11), (-0.06, -0.33, 3.25), (-0.07, -0.49, 3.31), (-0.06, -0.60, 3.27)], 0.074, 'hairb'),
    ([(-0.03, -0.25, 2.90), (-0.04, -0.34, 3.00), (-0.05, -0.46, 3.07), (-0.05, -0.56, 3.07)], 0.052, 'hair'),
    ([(-0.14, 0.05, 2.92), (-0.22, 0.05, 3.09), (-0.30, -0.03, 3.26), (-0.33, -0.16, 3.39), (-0.32, -0.27, 3.42)], 0.068, 'hair'),
    ([(0.07, 0.03, 2.95), (0.10, 0.01, 3.07), (0.09, -0.06, 3.19), (0.06, -0.15, 3.27)], 0.046, 'hairb'),
    ([(-0.13, -0.12, 2.92), (-0.20, -0.19, 3.04), (-0.25, -0.31, 3.15), (-0.25, -0.43, 3.20)], 0.054, 'hairb'),
]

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
        b.blob(at, tang * 0.027 * HS, 0.0095 * HS, 0.010 * HS, 'head', EYE, up=(at - c - Z * z * HZ).normalized(), n=8, k=6, mat=EYEM)

def build_head(b):
    b.side = 1
    bone('neck', (0, 0, 2.45), (0.0, 0, 2.62), 'chest')
    bone('head', (0.0, 0, 2.62), (0.0, 0, 2.96), 'neck')
    # two flame chains leaning the way the tongues do; they sway out of step (see flicker)
    bone('hair1', (-0.02, 0, 2.96), (-0.04, -0.03, 3.14), 'head')
    bone('hair2', (-0.04, -0.03, 3.14), (-0.07, -0.12, 3.32), 'hair1')
    bone('hair3', (-0.07, -0.12, 3.32), (-0.09, -0.28, 3.48), 'hair2')
    bone('hairb1', (-0.04, -0.12, 2.94), (-0.06, -0.20, 3.08), 'head')
    bone('hairb2', (-0.06, -0.20, 3.08), (-0.09, -0.32, 3.20), 'hairb1')
    bone('hairb3', (-0.09, -0.32, 3.20), (-0.10, -0.46, 3.27), 'hairb2')
    b.tube([(0.0, 0, 2.42), (0.01, 0, 2.54), (0.0, 0, 2.68)], [(0.14, 0.115), (0.115, 0.095), (0.12, 0.10)], 'neck', energy,
           up=X, n=14, k=6, mat=ENM)
    # the shared skull behind and between the two faces
    b.blob(HC + V((-0.035, 0, 0.0)) * HS, (0, 0, 0.185 * HZ), 0.17 * HS, 0.105 * HS, 'head',
           lambda t, th, co: mix(EN, FL_M, ss(2.86, 2.98, co.z) * 0.8), up=X, n=16, k=10, mat=ENM)
    for s in (1, -1):
        build_face(b, s)
    b.side = 1

    def flame(t, th, co):
        return mix(mix(FL_B, FL_M, ss(0.0, 0.45, t)), FL_T, ss(0.50, 0.98, t))        # deep at the root, pale only at the tip

    # the root of the fire: one leaning mass on the crown that the tongues rise from
    b.blob((-0.05, -0.03, 3.02), (-0.01, -0.03, 0.15), 0.23, 0.17, 'hair1', lambda t, th, co: mix(FL_B, FL_M, ss(0.2, 0.9, t)),
           up=X, n=14, k=8, mat=FLAME)
    for n, (ctrl, r, ch) in enumerate(FLAMES):
        k = 26
        ts = [i / (k - 1) for i in range(k)]
        wv = V((cos(2.4 * n), sin(2.4 * n), 0))       # each tongue wavers in its own direction
        pts = [p + wv * 0.035 * sin(t * 2.3 * pi + n) * t for p, t in zip(cr([V(p) for p in ctrl], k), ts)]
        rad = [r * (0.7 + 0.5 * sin(pi * min(1.0, t * 3.0)) ** 0.8) * (1 - t) ** 1.25 + 0.003 for t in ts]
        b.tube(pts, [(q, q * 0.8) for q in rad], chainw(ch), flame, n=10, up=X, mat=FLAME, capk=1.5)
        if n < 2:    # a thread of lightning winding up the two tallest tongues
            ii = list(range(3, 20, 2))
            vp = [pts[i] + (X * cos(1.3 * j + n) + Y * sin(1.3 * j + n)) * rad[i] * 0.95 for j, i in enumerate(ii)]
            b.tube(vp, [0.006 * (1 - 0.7 * j / (len(ii) - 1)) for j in range(len(ii))], chainw(ch, ts[ii[0]], ts[ii[-1]]), VEIN,
                   n=5, mat=GLOWM, capk=1.0)

# ------------------------------------------------------------------ pauldrons
# The ridge line of a shoulder plate from the neck outward: y, z, half width (front to back). The plate slopes down and
# outward, is slightly arched from front to back, and ends in an upturned point. Front and back are alike.
PAULD = [(0.36, 2.725, 0.115), (0.45, 2.695, 0.225), (0.57, 2.650, 0.265), (0.70, 2.600, 0.245), (0.80, 2.568, 0.165),
         (0.865, 2.590, 0.085), (0.92, 2.675, 0.012)]
PAULD2 = [(0.42, 2.635, 0.09), (0.51, 2.605, 0.18), (0.63, 2.560, 0.215), (0.75, 2.512, 0.195), (0.85, 2.474, 0.115), (0.915, 2.455, 0.012)]

def shield(b, line, th, bend, bone, rim=0.022):
    """An angular armour plate along `line` with a raised dark violet rim (real geometry) on its front, back and neck
    edges. Returns at(u) -> (point, side, normal, half width, tangent) on its ridge at 0..1 along the line."""
    pts = [V((0, y, z)) for y, z, _ in line]
    wid = [a for _, _, a in line]
    m = len(pts)
    fr = []
    for i, p in enumerate(pts):
        tg = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
        nrm = (Z - tg * Z.dot(tg)).normalized()
        fr.append((p, tg.cross(nrm), nrm, wid[i], tg))

    def col(t, th_, co):
        c = mix(mix(SILVER, SILVER_L, ss(0.2, 1.0, sin(th_)) * 0.5), SILVER_D, ss(-0.2, -1.0, sin(th_)) * 0.6)
        return mix(c, TRIM_D, ss(0.80, 0.92, abs(cos(th_)) ** 0.7))
    b.tube(pts, [(a, min(th, a * 0.7)) for a in wid], bone, col, up=Z, bend=bend, n=20, e=4.5, capk=0.3)
    edge = lambda i, c: fr[i][0] + fr[i][1] * (fr[i][3] * c) + fr[i][2] * (bend * fr[i][3] * c * c + th * 0.45)
    taper = [rim] * (m - 2) + [rim * 0.75, rim * 0.4]
    for sg in (1, -1):
        b.tube([edge(i, sg * 0.97) for i in range(m)], taper, bone, TRIM_D, up=Z, n=8, e=2.6, capk=0.8)
    b.tube([edge(0, c) - fr[0][4] * th * 0.3 for c in (-0.97, -0.5, 0.0, 0.5, 0.97)], [rim] * 5, bone, TRIM_D, up=Z, n=8, e=2.6, capk=0.8)

    def at(u):
        x = u * (m - 1)
        i = min(m - 2, int(x))
        f = x - i
        (p0, s0, n0, a0, t0), (p1, s1, n1, a1, t1) = fr[i], fr[i + 1]
        return p0.lerp(p1, f), s0.lerp(s1, f).normalized(), n0.lerp(n1, f).normalized(), a0 + (a1 - a0) * f, t0.lerp(t1, f).normalized()
    return at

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
    ukeys = [(0, (0.16, 0.16)), (0.4, (0.168, 0.162)), (1, (0.125, 0.125))]
    b.seg(SH, EL, ukeys, 9, ua, limb, up=X, n=16, mat=ENM)
    uf = limb_skin(SH, EL, ukeys, X)          # th: pi/2 is the front, pi the outer side
    veins(b, uf, [(0.14, 1.9), (0.32, 1.5), (0.52, 1.8), (0.72, 1.4), (0.92, 1.65)], ua, 31 + s, su=0.53, sv=0.15)
    veins(b, uf, [(0.15, 4.5), (0.40, 4.9), (0.62, 4.55), (0.88, 4.85)], ua, 34 + s, su=0.53, sv=0.15)
    veins(b, uf, [(0.10, 3.4), (0.24, 3.0), (0.36, 3.3)], ua, 37 + s, su=0.53, sv=0.15)
    # upper-arm plate with its crystal
    plate(b, [SH.lerp(EL, 0.42) + uo * 0.17, SH.lerp(EL, 0.64) + uo * 0.195, SH.lerp(EL, 0.88) + uo * 0.175, SH.lerp(EL, 1.10) + uo * 0.13],
          [(0.12, 0.034), (0.17, 0.042), (0.155, 0.04), (0.03, 0.016)], ua, up=uo, bend=-0.3)
    crystal(b, SH.lerp(EL, 0.70) + uo * 0.245, uo, ud, 0.05, 0.09, ua)
    b.blob(EL, ud * 0.04, 0.135, 0.135, fa, energy, mat=ENM, n=12)
    fd = (WR - EL).normalized()
    fo = (Y - fd * Y.dot(fd)).normalized()
    ff = fo.cross(fd).normalized() * -1            # forward, square to the forearm
    if ff.x < 0:
        ff = -ff
    fkeys = [(0, (0.125, 0.125)), (0.3, (0.13, 0.125)), (1, (0.098, 0.094))]
    b.seg(EL, WR, fkeys, 8, fa, limb, up=ff, n=14, mat=ENM)
    ffn = limb_skin(EL, WR, fkeys, ff)
    veins(b, ffn, [(0.08, 1.4), (0.30, 1.75), (0.52, 1.35), (0.76, 1.65)], fa, 41 + s, su=0.455, sv=0.115, r=0.0058)
    veins(b, ffn, [(0.12, 4.6), (0.40, 4.95), (0.70, 4.6)], fa, 44 + s, su=0.455, sv=0.115, r=0.0058)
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
    # pauldron: an angular shield floating over the shoulder with a smaller lame under it
    top = shield(b, PAULD, 0.036, -0.30, pa)
    shield(b, PAULD2, 0.028, -0.30, pa, rim=0.018)
    for x, w in ((0.125, 0.075), (-0.13, 0.048)):      # the big diamond on the front slope, a small one on the rear slope
        p, side, nrm, a, tg = top(0.44)
        crystal(b, p + side * x + nrm * (-0.30 * x * x / a + 0.036 + 0.012), nrm + side * (0.60 * x / a), tg, w, w, pa)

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
    tkeys = [(0, (0.205, 0.21)), (0.35, (0.21, 0.215)), (1, (0.148, 0.152))]
    b.seg(H, Kn, tkeys, 10, th_, limb, up=tf, n=18, mat=ENM)
    tfn = limb_skin(H, Kn, tkeys, tf, 1.04)     # th: pi/2 is the front, 0 the inner side; the plate covers 1.0..3.1
    veins(b, tfn, [(0.14, 0.75), (0.34, 0.35), (0.54, 0.75), (0.74, 0.40), (0.95, 0.70)], th_, 51 + s, su=0.54, sv=0.19, r=0.007)
    veins(b, tfn, [(0.10, 3.6), (0.30, 4.0), (0.55, 3.6), (0.80, 4.05)], th_, 54 + s, su=0.54, sv=0.19, r=0.007)
    veins(b, tfn, [(0.20, 5.2), (0.48, 5.65), (0.78, 5.25)], th_, 57 + s, su=0.54, sv=0.19, r=0.007)
    # thigh plate with its crystal, on the front outer face
    no = (tf + Y * 0.55).normalized()
    plate(b, [H.lerp(Kn, 0.02) + no * 0.235, H.lerp(Kn, 0.36) + no * 0.265, H.lerp(Kn, 0.72) + no * 0.225, H.lerp(Kn, 1.0) + no * 0.17],
          [(0.15, 0.036), (0.225, 0.046), (0.18, 0.04), (0.015, 0.012)], th_, up=no, bend=-0.3, n=16, k=12, e=2.5)
    crystal(b, H.lerp(Kn, 0.35) + no * 0.32, no, td, 0.058, 0.10, th_)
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

def flicker(fk, sc, w, back=0.0, flare=0.0, amp=1.0):
    """The flames: a sway travels up each chain's three bones, mostly sideways, each bone lagging the one below it
    (whole multiples of the cycle, so Walk loops); the two chains run out of step, so neighbouring tongues cross and
    part. `back` degrees streams them backward, `flare` lengthens them, `amp` scales the sway."""
    for ch, ph, m, n in (('hair', 0.0, 1.0, 2), ('hairb', 2.1, -0.85, 3)):
        fk[ch + '1'] = (Ry(d(-back * 0.5 + amp * 4 * sin(3 * w + ph))) @ Rx(d(amp * m * 6 * sin(n * w + ph))),)
        fk[ch + '2'] = (Ry(d(-back * 0.3 + amp * 7 * sin(3 * w + ph - 1.2))) @ Rx(d(amp * m * 11 * sin(n * w + ph - 1.0))),)
        fk[ch + '3'] = (Ry(d(-back * 0.2 + amp * 11 * sin(3 * w + ph - 2.4))) @ Rx(d(amp * m * 17 * sin(n * w + ph - 2.0))),)
        sc[ch + '2'] = 1 + amp * 0.08 * sin(3 * w + ph + 1.0) + 0.25 * flare
        sc[ch + '3'] = 1 + amp * 0.16 * sin(4 * w + ph) + 0.4 * flare

def shards(fk, w, lag=0.0, burst=0.0, amp=1.0):
    """The loose shards bob and turn on their own (scaled by amp); lag (0..1) hangs them back from a glide, burst
    pushes them outward (negative: draws them in)."""
    k = amp
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.9 * s
        fk['shardA' + sfx] = (Rx(s * d(5 * k * sin(w + ph) - 14 * burst)) @ Ry(d(4 * k * sin(2 * w + ph))),
                              (-0.06 * lag, s * 0.16 * burst, 0.03 * k * sin(w + 1.0 + ph) + 0.10 * burst))
        fk['shardB' + sfx] = (Rz(s * d(12 * k * sin(w + ph))) @ Rx(s * d(5 * k * sin(2 * w))),
                              (-0.10 * lag + 0.02 * k * sin(w - 1.0), s * 0.28 * burst, 0.045 * k * sin(w + 2.2 + ph)))
        fk['shardC' + sfx] = (Rz(s * d(14 * k * sin(w - 0.7 + ph))) @ Ry(d(6 * k * sin(2 * w + ph))),
                              (-0.14 * lag + 0.03 * k * sin(w - 1.6), s * 0.26 * burst, 0.05 * k * sin(w - 0.5 + ph)))

def walk(f):
    """Hover: the figure stays upright and bobs slowly, legs and arms sway a little out of phase, the plates breathe
    (pauldrons rise and settle), the flames sway and flicker and the shards drift on their own."""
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

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

SHARD_AT = {'shardA': V((0, 1.00, 2.46)), 'shardB': V((0, 1.14, 1.90)), 'shardC': V((0, 0.60, 0.9))}

def idle(f):
    """At rest in the air, from and to the rest pose, unlike the upright bobbing glide of Walk: the two souls pull
    apart and back (0-12), hold there (12-34) and come together again (34-48). The body leans back with the chin up
    and rolls a little toward one soul and then the other, the arms sink low and behind, opened outward, the
    pauldrons float up and apart, the legs hang forward. The shards circle the body slowly: the upper rings one way
    round, the ring at the legs the other way, and back. The flames sway and flicker."""
    w = 2 * pi * f / IDLE_FRAMES
    h = curve([(0, 0, 's'), (12, 1, 's'), (34, 1, 's'), (IDLE_FRAMES, 0, 's')], f)
    br = sin(2 * w)                      # a slow breath inside the hold
    sway = sin(w)
    fk = {
        'hips': (Ry(d(-6.0 * h)) @ Rx(d(2.0 * sway)), (-0.07 * h, 0, 0.05 * h + 0.012 * br)),
        'chest': (Ry(d(-5.0 * h + 1.0 * br)) @ Rx(d(3.0 * sway)) @ Rz(d(3.0 * sway)),),
        'neck': (Ry(d(-4.0 * h)) @ Rx(d(3.0 * sway)),),
        'head': (Ry(d(-6.0 * h)) @ Rx(d(6.0 * sway)) @ Rz(d(5.0 * osc(w, 0.6))),),
    }
    sc = {}
    orbit = {'shardA': 48 * sin(w), 'shardB': 58 * osc(w, 0.5), 'shardC': -44 * osc(w, 0.25)}     # degrees about the body's axis
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.0 if s > 0 else pi
        fk['thigh' + sfx] = (Ry(d(-7 * h + 2.5 * osc(w, -ph))),)
        fk['shin' + sfx] = (Ry(d(9 * h + 3 * osc(w, 0.9 - ph))),)
        fk['foot' + sfx] = (Ry(d(8 * h + 3 * osc(w, 1.6 - ph))),)
        fk['pauld' + sfx] = (Rx(s * d(7 * h + 1.5 * br)), (0, s * 0.035 * h, 0.04 * h + 0.008 * br))
        fk['uarm' + sfx] = (Ry(d(15 * h + 2 * osc(w, -ph - 0.5))) @ Rx(s * d(7 * h + 1.5 * br)),)
        fk['farm' + sfx] = (Ry(d(13 * h + 2 * osc(w, 0.4 - ph))),)
        fk['hand' + sfx] = (Ry(d(8 * h)) @ Rx(s * d(12 * h)),)
        sc['farm' + sfx] = 1.0
        p2 = 0.9 * s
        for n, bob in (('shardA', 0.05 * osc(w, -1.0 - p2)), ('shardB', 0.07 * osc(w, -2.2 - p2)), ('shardC', 0.07 * osc(w, 0.5 - p2))):
            at = V((0, s * SHARD_AT[n].y, 0))
            R = Rz(d(orbit[n]))
            fk[n + sfx] = (R @ Rx(s * d(6 * osc(2 * w, -p2))), tuple((R @ at) - at + V((0, 0, bob + 0.04 * h))))
    for ch, ph, m, n in (('hair', 0.0, 1.0, 2), ('hairb', 2.1, -0.85, 3)):       # flicker(), but zero at f = 0
        fk[ch + '1'] = (Ry(d(5 * osc(3 * w, -ph) + 5 * h)) @ Rx(d(m * 7 * osc(n * w, -ph))),)
        fk[ch + '2'] = (Ry(d(8 * osc(3 * w, 1.2 - ph) + 4 * h)) @ Rx(d(m * 12 * osc(n * w, 1.0 - ph))),)
        fk[ch + '3'] = (Ry(d(12 * osc(3 * w, 2.4 - ph))) @ Rx(d(m * 18 * osc(n * w, 2.0 - ph))),)
        sc[ch + '2'] = 1 + 0.08 * osc(3 * w, -ph - 1.0) + 0.10 * h
        sc[ch + '3'] = 1 + 0.14 * osc(4 * w, -ph) + 0.16 * h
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
    flicker(fk, sc, 2 * pi * f / ATTACK_FRAMES, back=c([(WIND, -14, 's'), (FIRE + 1, 40, 'i'), (16, 22, 's')]), flare=flare,
            amp=c([(3, 1, 's'), (20, 1, 's')]))      # the sway fades in and out, so the clip ends in the rest pose
    shards(fk, 2 * pi * f / ATTACK_FRAMES, burst=c([(WIND, -0.55, 's'), (FIRE + 1.5, 1.0, 'i'), (17, 0.5, 's')]),
           amp=c([(3, 1, 's'), (20, 1, 's')]))       # likewise the shards' own bobbing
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
    describe='a broad hovering giant made of violet psionic energy with two calm faces side by side on one head and a crown of violet flame, wearing separate thick silver armour plates with dark violet rims and violet diamond crystals: two angular shield-shaped pauldrons with an upturned outer point, each over a smaller plate, chest plates around a central diamond, belt plate, thigh plates, knee and shin guards, pointed boots, large bracers that run on past each hand as two long blade-like prongs, and small loose plate shards floating around shoulders and arms',
    paint_style='thick steel-silver armour plates with painted bevels, scratches and highlights, every plate edged with a dark violet rim, faceted violet diamond crystals in dark violet settings; the plates next to the chest diamond catch pink-violet light from the glowing core behind it; the body between the plates is luminous violet energy with thin near-white lightning veins, the two faces pale lilac with glowing eyes, the flames wispy violet tongues, paler toward the tips.',
    build=build,
    materials=MATS,
    limb_bones=('pauld', 'uarm', 'farm', 'hand', 'shard'),
    legs=[],
    clips={'Walk': dict(frames=WALK_FRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=FX,
)
run(UNIT, __file__)
