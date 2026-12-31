"""mapkit: still map objects (minerals, rocks, plants, ruins) as small flat-facetted models with one painted atlas.

An object lives in ~/scratch/blender/map_objects/<slug>/<slug>.py, does `from mapkit import *`, describes each
variant as a parameter set and ends with `run(...)`. Run it with `kit/mapobject.sh <slug> [variant...]`.
The brief is BRIEF_MAPOBJECT.md.

Axes while modelling: +X right (the object's width), +Y back, +Z up, ground at z = 0, 1 unit = 1 metre = 1 map cell,
origin in the middle of the foot. The game camera stands at -Y and looks down at 58 degrees. The .glb has +Y up.

Method: a Model is a list of flat polygons. Every polygon is a chart of its own in one small atlas, and the kit
paints the atlas itself: `paint(P, n)` gives the linear colour at the points P (N x 3) of a face with normal n, so
gradients, baked facet shading and pale edge lines cost no triangles and need no Flow. No skeleton, no clips,
no normal maps. Glowing parts are faces of a material with `color` and `emit` (constant colour, no atlas).
"""
import bpy, bmesh, os, sys, json, struct
import numpy as np
from math import sin, cos, pi, radians, sqrt
from mathutils import Vector as V
from unitkit import L, clean

ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
FOOT = -0.05          # the foot ends here, so that no gap shows on uneven ground
GAME_PITCH = 58.0     # degrees the match camera looks down
MAGENTA = (1.0, 0.0, 1.0)

# ------------------------------------------------------------------ colour helpers (numpy, linear RGB)
def ramp(keys, t):
    """Colour ramp: keys [(t, linear rgb), ...] ascending, t an array in 0..1; returns N x 3."""
    ts = [k[0] for k in keys]
    return np.stack([np.interp(t, ts, [k[1][i] for k in keys]) for i in range(3)], axis=-1)

def smooth(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)

def to_srgb(c):
    c = np.clip(c, 0.0, 1.0)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)

def flat(color):
    """paint function of one colour."""
    return lambda P, n: np.tile(np.array(color, dtype=float), (len(P), 1))

# ------------------------------------------------------------------ the model
class Model:
    """Flat polygons with a paint function each. `part(centre)` starts a solid that is star-shaped about `centre`;
    every face added after it is turned so that it faces away from that point (this is what keeps normals outward)."""

    def __init__(self):
        self.faces, self.centre, self.flipped = [], V((0, 0, 0)), 0

    def part(self, centre):
        self.centre = V(centre)

    def face(self, pts, paint, mat=0, line=None):
        """pts: corners of a flat polygon. paint(P, n) -> N x 3 linear colours, or None for a material with a constant
        colour. line = (linear rgb, width in metres, strength 0..1) draws a soft line along the polygon's edges."""
        pts = [V(p) for p in pts]
        n = V((0, 0, 0))
        for i, p in enumerate(pts):   # Newell
            q = pts[(i + 1) % len(pts)]
            n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
        if n.length < 1e-10:
            return
        c = sum(pts, V((0, 0, 0))) / len(pts)
        if (c - self.centre).dot(n) < 0:
            pts.reverse(); n = -n; self.flipped += 1
        self.faces.append(dict(pts=pts, n=n.normalized(), paint=paint, mat=mat, line=line))

    def bounds(self):
        ps = [p for f in self.faces for p in f['pts']]
        return V([min(p[i] for p in ps) for i in range(3)]), V([max(p[i] for p in ps) for i in range(3)])

    def fit(self, half_x, half_y, margin=0.01):
        """Scales x and y (each by its own factor, about the origin, never up) so that the model stays inside the
        footprint -half..half. Returns the two factors; keep them near 1 by laying the parts out properly."""
        lo, hi = self.bounds()
        fx = min(1.0, (half_x - margin) / max(-lo.x, hi.x))
        fy = min(1.0, (half_y - margin) / max(-lo.y, hi.y))
        for f in self.faces:
            for p in f['pts']:
                p.x *= fx; p.y *= fy
            f['n'] = V((f['n'].x / fx, f['n'].y / fy, f['n'].z)).normalized()
        return fx, fy

# ------------------------------------------------------------------ primitives
def frame(axis):
    a = V(axis).normalized()
    e1 = a.orthogonal().normalized()
    return a, e1, a.cross(e1)

def lean(deg, azimuth):
    """Unit vector leaning `deg` away from straight up towards `azimuth` (degrees; 0 = +X, 90 = +Y back, 270 = front)."""
    s = sin(radians(deg))
    return V((s * cos(radians(azimuth)), s * sin(radians(azimuth)), cos(radians(deg))))

def crystal(m, base, axis, length, radius, paint, rng, mat=0, sides=6, root=0.7, tip=0.3, cap=0.35, tilt=22.0, line=None):
    """A prism crystal: an irregular `sides`-gon that widens from the root (radius * root, at `base`, meant to sit
    inside a rock) to the shoulder, then a termination of flat facets over the last `tip` of the length, cut off by
    a small tilted face (`cap` = its size relative to the shoulder; 0 gives a point). 4 * sides + (sides - 2)
    triangles. paint is made by the caller, e.g. with crystal_paint. Root corners below FOOT are pulled up to it."""
    base = V(base)
    a, e1, e2 = frame(axis)
    turn, stretch = rng.uniform(0, 2 * pi), rng.uniform(1.0, 1.3)
    offs = []
    for i in range(sides):
        th = turn + 2 * pi * (i + rng.uniform(-0.13, 0.13)) / sides
        r = radius * rng.uniform(0.88, 1.08)
        offs.append(e1 * (r * cos(th) * stretch) + e2 * (r * sin(th) / stretch))
    sh_c = base + a * (length * (1 - tip))
    roots, shoulder = [base + o * root for o in offs], [sh_c + o for o in offs]
    for i in range(sides):   # keep the root above the foot without bending the side faces
        if roots[i].z < FOOT:
            d = shoulder[i] - roots[i]
            roots[i] = roots[i] + d * ((FOOT - roots[i].z) / d.z)
    apex = base + a * length + (e1 * rng.uniform(-1, 1) + e2 * rng.uniform(-1, 1)) * (radius * 0.3)
    m.part(base + a * (length * 0.5))
    for i in range(sides):
        j = (i + 1) % sides
        m.face((roots[i], roots[j], shoulder[j], shoulder[i]), paint, mat, line)
    if cap <= 0:
        for i in range(sides):
            m.face((shoulder[i], shoulder[(i + 1) % sides], apex), paint, mat, line)
        return
    q = sh_c + (apex - sh_c) * (1 - cap)
    tl = radians(tilt) * rng.uniform(0.4, 1.0)
    while True:   # the cap is the cut of the pyramid with a tilted plane, so every facet stays flat
        td = rng.uniform(0, 2 * pi)
        nt = (a * cos(tl) + (e1 * cos(td) + e2 * sin(td)) * sin(tl)).normalized()
        ss_ = [(q - s).dot(nt) / (apex - s).dot(nt) for s in shoulder]
        if all(0.25 < s < 0.92 for s in ss_):
            break
        tl *= 0.7
    capr = [s + (apex - s) * k for s, k in zip(shoulder, ss_)]
    for i in range(sides):
        j = (i + 1) % sides
        m.face((shoulder[i], shoulder[j], capr[j], capr[i]), paint, mat, line)
    m.face(capr, paint, mat, line)

def rock(m, pos, size, paint, rng, mat=0, n=14, top=0.65, line=None):
    """A blocky chunk standing on the ground: the convex hull of a foot ring at FOOT (half sizes sx, sy), a smaller
    ring near the top (`top` times the foot, off centre, slightly tilted: a nearly flat top of a few facets) and, for
    odd n, one bulge point between them. pos = (x, y), size = (sx, sy, height). No underside. About 2 n - 8 triangles."""
    x, y = pos
    sx, sy, h = size
    k = n // 2
    t0 = rng.uniform(0, 2 * pi)
    pts = []
    ox, oy, slope = rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), rng.uniform(0.0, 0.14)   # the top is off centre and tilted
    for ring, rad in enumerate((1.0, top)):
        for i in range(k):
            th = t0 + ring * pi / k + 2 * pi * (i + rng.uniform(-0.3, 0.3)) / k
            r = rad * rng.uniform(0.82, 1.1)
            z = h * (0.86 + slope * cos(th - t0) + rng.uniform(-0.04, 0.0)) if ring else FOOT
            pts.append(V((x + sx * (r * cos(th) + ring * ox), y + sy * (r * sin(th) + ring * oy), z)))
    for i in range(n - 2 * k):
        th = rng.uniform(0, 2 * pi)
        pts.append(V((x + sx * 1.05 * cos(th), y + sy * 1.05 * sin(th), h * rng.uniform(0.3, 0.5))))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(6), verts=bm.verts[:], edges=bm.edges[:])
    m.part((x, y, FOOT + 0.02))
    for f in bm.faces:
        if all(v.co.z < FOOT + 1e-5 for v in f.verts):
            continue
        m.face([v.co.copy() for v in f.verts], paint, mat, line)
    bm.free()

def crystal_paint(base, axis, length, keys, light=(-0.35, -0.5, 0.8), shade=0.3, lift=0.22):
    """Paint for one crystal: the colour ramp `keys` runs from the root (0) to the tip (1); facets turned to the
    painted light are lifted along the ramp and brightened, the others darkened, so every facet has its own tone."""
    b, a, lt = np.array(base), np.array(V(axis).normalized()), np.array(V(light).normalized())
    def paint(P, n):
        t = np.clip((P - b) @ a / length, 0, 1)
        s = float(np.dot(np.array(n), lt))
        return ramp(keys, np.clip(t + lift * s, 0, 1)) * (1 + shade * s)
    return paint

def rock_paint(dark, top, rng, light=(-0.35, -0.5, 0.8), jitter=0.12):
    """Paint for a rock: `dark` on the sides, `top` on faces turned up and to the painted light, a little darker
    towards the ground; every facet gets a slightly different tone."""
    d, tp, lt = np.array(dark), np.array(top), np.array(V(light).normalized())
    def paint(P, n):
        s = max(0.0, float(np.dot(np.array(n), lt)))
        j = 1 + jitter * (((hash((round(n[0], 3), round(n[1], 3), round(n[2], 3))) % 1000) / 500.0) - 1)
        c = (d + (tp - d) * s ** 1.5) * j
        return c[None, :] * (0.75 + 0.25 * smooth(FOOT, 0.25, P[:, 2]))[:, None]
    return paint

# ------------------------------------------------------------------ atlas
def _charts(faces, s, pad):
    out = []
    for f in faces:
        pts, n = f['pts'], f['n']
        e = max(((pts[(i + 1) % len(pts)] - pts[i]) for i in range(len(pts))), key=lambda v: v.length)
        u = (e - n * e.dot(n)).normalized()
        v = n.cross(u)
        uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
        u0, v0 = min(a for a, _ in uv), min(b for _, b in uv)
        w = int(np.ceil((max(a for a, _ in uv) - u0) * s)) + 2 * pad
        h = int(np.ceil((max(b for _, b in uv) - v0) * s)) + 2 * pad
        out.append(dict(f=f, u=u, v=v, uv=uv, u0=u0, v0=v0, w=w, h=h))
    return out

def _pack(charts, R):
    """Shelf packing, tallest first. Returns False when the charts do not fit R x R."""
    x = y = shelf = 0
    for c in sorted(charts, key=lambda c: -c['h']):
        if c['w'] > R:
            return False
        if x + c['w'] > R:
            x, y, shelf = 0, y + shelf, 0
        c['x'], c['y'] = x, y
        x += c['w']; shelf = max(shelf, c['h'])
        if y + shelf > R:
            return False
    return True

def paint_atlas(faces, R, path, pad=2):
    """Packs one chart per face at the largest common scale that fits R x R, paints them and writes the PNG.
    Returns {id(face): [(u, v) per corner]} in 0..1 with v up, and the scale in texels per metre."""
    lo, hi = 4.0, 4000.0
    for _ in range(24):
        mid = (lo + hi) / 2
        if _pack(_charts(faces, mid, pad), R):
            lo = mid
        else:
            hi = mid
    charts = _charts(faces, lo, pad)
    _pack(charts, R)
    img = np.zeros((R, R, 3))
    done = np.zeros((R, R), dtype=bool)
    uvs = {}
    for c in charts:
        f, w, h = c['f'], c['w'], c['h']
        gu = c['u0'] + (np.arange(w) - pad + 0.5) / lo
        gv = c['v0'] + (np.arange(h) - pad + 0.5) / lo
        U, Vv = np.meshgrid(gu, gv)
        o, u, v = np.array(f['pts'][0]), np.array(c['u']), np.array(c['v'])
        P = o[None, :] + U.reshape(-1, 1) * u[None, :] + Vv.reshape(-1, 1) * v[None, :]
        col = np.asarray(f['paint'](P, tuple(f['n'])), dtype=float)
        if f['line']:
            lc, lw, ls = f['line']
            q = np.stack([U.ravel(), Vv.ravel()], axis=1)
            d = np.full(len(q), 1e9)
            for i in range(len(c['uv'])):
                a, b = np.array(c['uv'][i]), np.array(c['uv'][(i + 1) % len(c['uv'])])
                ab = b - a
                t = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
                d = np.minimum(d, np.linalg.norm(q - (a + t[:, None] * ab), axis=1))
            k = ls * (1 - smooth(0.0, lw, d))
            col = col * (1 - k[:, None]) + np.array(lc)[None, :] * k[:, None]
        img[c['y']:c['y'] + h, c['x']:c['x'] + w] = col.reshape(h, w, 3)
        done[c['y']:c['y'] + h, c['x']:c['x'] + w] = True
        uvs[id(f)] = [((c['x'] + pad + (a - c['u0']) * lo) / R, (c['y'] + pad + (b - c['v0']) * lo) / R) for a, b in c['uv']]
    img[~done] = img[done].mean(axis=0)   # unused texels take the average colour, so mip maps stay clean
    from PIL import Image
    os.makedirs(os.path.dirname(path), exist_ok=True)
    Image.fromarray((to_srgb(img[::-1]) * 255 + 0.5).astype(np.uint8)).save(path)
    return uvs, lo

# ------------------------------------------------------------------ Blender object, export
def make_materials(specs, atlas_path):
    """specs: [dict(name, rough, emit=0, color=None)]. Without `color` the material shows the atlas (and, with
    `emit`, glows in the atlas colours); with `color` it is that constant linear colour."""
    img = bpy.data.images.load(atlas_path) if atlas_path else None
    out = []
    for md in specs:
        mt = bpy.data.materials.new(md['name'])
        mt.use_nodes = True
        mt.use_backface_culling = True      # single-sided in the .glb
        nt = mt.node_tree
        p = nt.nodes['Principled BSDF']
        p.inputs['Roughness'].default_value = md.get('rough', 0.6)
        p.inputs['Metallic'].default_value = 0.0
        p.inputs['Emission Strength'].default_value = md.get('emit', 0.0)
        if 'color' in md:
            p.inputs['Base Color'].default_value = (*md['color'], 1)
            p.inputs['Emission Color'].default_value = (*md['color'], 1)
        else:
            ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img
            nt.links.new(ti.outputs['Color'], p.inputs['Base Color'])
            if md.get('emit'):
                nt.links.new(ti.outputs['Color'], p.inputs['Emission Color'])
        out.append(mt)
    return out

def to_object(m, name, specs, atlas_path, R=512, node_of=None):
    """Makes the Blender mesh object from a Model: paints the atlas, sets the UVs, flat shading."""
    painted = [f for f in m.faces if f['paint'] is not None]
    uvs, scale = paint_atlas(painted, R, atlas_path) if painted else ({}, 0.0)
    bm = bmesh.new()
    layer = bm.loops.layers.uv.new('UVMap')
    for f in m.faces:
        bf = bm.faces.new([bm.verts.new(p) for p in f['pts']])
        bf.material_index, bf.smooth = f['mat'], False
        for lp, uv in zip(bf.loops, uvs.get(id(f), [(0.5, 0.5)] * len(f['pts']))):
            lp[layer].uv = uv
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for mt in make_materials(specs, atlas_path if painted else None):
        me.materials.append(mt)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    print('MAP', name, 'scene triangles', len(me.polygons), 'faces turned outward', m.flipped, 'atlas', R, 'px at %.0f texels per metre' % scale, flush=True)
    return ob

def export_glb(obs, path):
    for o in bpy.data.objects:
        o.select_set(o in obs)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.export_scene.gltf(filepath=path, export_format='GLB', use_selection=True, export_yup=True,
                              export_animations=False, export_skins=False, export_texcoords=True,
                              export_vertex_color='NONE', export_normals=True, export_apply=True)

# ------------------------------------------------------------------ checks on the exported file
def read_glb(path):
    """Reads a .glb without Blender: returns (json, [dict(P, N, I, node) per primitive]) in the file's axes (+Y up),
    node translations applied."""
    data = open(path, 'rb').read()
    n0 = struct.unpack_from('<I', data, 12)[0]
    js = json.loads(data[20:20 + n0])
    bin_ = data[20 + n0 + 8:]
    def acc(i):
        a = js['accessors'][i]
        bv = js['bufferViews'][a['bufferView']]
        dt = {5126: np.float32, 5123: np.uint16, 5125: np.uint32, 5121: np.uint8}[a['componentType']]
        k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        off = bv.get('byteOffset', 0) + a.get('byteOffset', 0)
        return np.frombuffer(bin_, dtype=dt, count=a['count'] * k, offset=off).reshape(a['count'], k).astype(np.float64 if dt is np.float32 else np.int64)
    prims = []
    for node in js['nodes']:
        if 'mesh' not in node:
            continue
        if 'rotation' in node or 'scale' in node or 'matrix' in node:
            print('MAP WARN node', node.get('name'), 'carries a rotation or scale; the check ignores it')
        for pr in js['meshes'][node['mesh']]['primitives']:
            P = acc(pr['attributes']['POSITION']) + np.array(node.get('translation', (0, 0, 0)))
            prims.append(dict(P=P, N=acc(pr['attributes']['NORMAL']), I=acc(pr['indices']).reshape(-1, 3), node=node.get('name')))
    return js, prims

def check_glb(path, tris=None, half=None, height=None):
    """Prints and returns what the exported file holds. Failures are printed as `MAP FAIL ...`:
    triangle count over tris * 1.1, footprint beyond half = (x, depth), foot not at FOOT, faces lying on the foot
    plane (an underside), triangles whose winding disagrees with their normals, a skin or an animation."""
    js, prims = read_glb(path)
    n = sum(len(p['I']) for p in prims)
    P = np.concatenate([p['P'] for p in prims])
    lo, hi = P.min(axis=0), P.max(axis=0)
    under = wrong = 0
    for p in prims:
        a, b, c = (p['P'][p['I'][:, k]] for k in range(3))
        g = np.cross(b - a, c - a)
        ln = np.linalg.norm(g, axis=1)
        ok = ln > 1e-12
        g = g[ok] / ln[ok, None]
        wrong += int(((g * p['N'][p['I'][ok, 0]]).sum(axis=1) <= 0).sum())
        top = np.maximum(np.maximum(a[ok, 1], b[ok, 1]), c[ok, 1])
        under += int(((top < lo[1] + 1e-4) & (g[:, 1] < -0.9)).sum())
    imgs = len(js.get('images', []))
    print('MAP GLB %s: %d triangles, %d primitives, materials %s, %d image(s), %d bytes' % (
        os.path.basename(path), n, len(prims), [m['name'] for m in js.get('materials', [])], imgs, os.path.getsize(path)))
    print('MAP GLB bounds x %.3f..%.3f  y(up) %.3f..%.3f  z %.3f..%.3f' % (lo[0], hi[0], lo[1], hi[1], lo[2], hi[2]))
    fails = []
    if tris and n > tris * 1.1: fails.append('%d triangles, budget %d' % (n, tris))
    if half and (max(-lo[0], hi[0]) > half[0] + 1e-4 or max(-lo[2], hi[2]) > half[1] + 1e-4): fails.append('reaches beyond the footprint')
    if abs(lo[1] - FOOT) > 0.011: fails.append('foot at %.3f, wanted %.2f' % (lo[1], FOOT))
    if height and abs(hi[1] - height) > 0.15 * height: fails.append('height %.2f, wanted about %.2f' % (hi[1], height))
    if under: fails.append('%d triangles form an underside' % under)
    if wrong: fails.append('%d triangles wind against their normals' % wrong)
    if js.get('skins') or js.get('animations'): fails.append('has a skin or an animation')
    if imgs > 1: fails.append('more than one image')
    for f in fails:
        print('MAP FAIL', f)
    print('MAP CHECK', 'ok' if not fails else 'FAILED', flush=True)
    return dict(triangles=n, lo=lo, hi=hi, fails=fails)

# ------------------------------------------------------------------ pictures
VIEWS = [('game camera, 58 degrees down', 0, GAME_PITCH), ('from the right', 90, GAME_PITCH), ('from behind', 180, GAME_PITCH),
         ('from the left', 270, GAME_PITCH), ('front, low (25 degrees)', 0, 25.0)]

def render_views(glb, tmp, width, centre_z, px=800):
    """Loads the exported file into an empty scene and renders VIEWS (ortho, `width` metres across). The back of
    every face shines magenta, so a hole or a face turned inside out shows. Returns the picture paths."""
    clean()
    bpy.ops.import_scene.gltf(filepath=glb)
    for mt in bpy.data.materials:
        nt = mt.node_tree
        out = next(nd for nd in nt.nodes if nd.type == 'OUTPUT_MATERIAL')
        front = out.inputs['Surface'].links[0].from_socket
        geo, mx, em = nt.nodes.new('ShaderNodeNewGeometry'), nt.nodes.new('ShaderNodeMixShader'), nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (*MAGENTA, 1)
        nt.links.new(geo.outputs['Backfacing'], mx.inputs['Fac'])
        nt.links.new(front, mx.inputs[1]); nt.links.new(em.outputs['Emission'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], out.inputs['Surface'])
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 48
    sc.render.threads_mode, sc.render.threads = 'FIXED', 8
    sc.view_settings.view_transform = 'Standard'
    world = sc.world or bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.216, 0.216, 0.216, 1)
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy, sun.data.angle = 2.5, radians(4)
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    cam.data.type, cam.data.ortho_scale = 'ORTHO', width
    sc.collection.objects.link(cam)
    sc.camera = cam
    paths = []
    for i, (_, az, pitch) in enumerate(VIEWS):
        a, e = radians(az - 90), radians(pitch)
        d = V((cos(a) * cos(e), sin(a) * cos(e), sin(e)))      # from the object to the camera
        cam.location = V((0, 0, centre_z)) + d * 10
        cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        ls = V((cos(a - 0.9) * 0.55, sin(a - 0.9) * 0.55, 0.8))  # the sun stays over the viewer's left shoulder
        sun.rotation_euler = (-ls).to_track_quat('-Z', 'Y').to_euler()
        sc.render.resolution_x = sc.render.resolution_y = px if i == 0 else px // 2
        sc.render.filepath = os.path.join(tmp, 'view%d.png' % i)
        bpy.ops.render.render(write_still=True)
        paths.append(sc.render.filepath)
    return paths

def overview(paths, sprite, out, title):
    """overview.jpg: the game view large, the sprite beside it, the four other views below. Prints how many pixels
    show the magenta of a back face."""
    from PIL import Image, ImageDraw
    grey = (128, 128, 128)
    ims = [Image.open(p).convert('RGB') for p in paths]
    S = ims[0].width
    sheet = Image.new('RGB', (2 * S, S + S // 2), grey)
    sheet.paste(ims[0], (0, 0))
    sp = Image.open(sprite).convert('RGBA')
    box = sp.getbbox()
    side = max(box[2] - box[0], box[3] - box[1]) * 1.12
    cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
    sp = sp.crop((int(cx - side / 2), int(cy - side / 2), int(cx + side / 2), int(cy + side / 2))).resize((S, S), Image.LANCZOS)
    sheet.paste(sp, (S, 0), sp)
    for i, im in enumerate(ims[1:]):
        sheet.paste(im, (i * S // 2, S))
    dr = ImageDraw.Draw(sheet)
    labels = [(title + ': ' + VIEWS[0][0], (8, 6)), ('sprite: ' + os.path.basename(sprite), (S + 8, 6))]
    labels += [(VIEWS[i + 1][0], (i * S // 2 + 8, S + 6)) for i in range(len(ims) - 1)]
    for text, xy in labels:
        dr.text(xy, text, fill=(255, 255, 255))
    sheet.save(out, quality=88)
    bad = sum(int(((a[..., 0] - a[..., 1] > 60) & (a[..., 2] - a[..., 1] > 60)).sum()) for a in (np.asarray(im).astype(int) for im in ims))
    print('MAP PICTURE', out, 'back-face pixels', bad, flush=True)

# ------------------------------------------------------------------ run
def run(file, slug, variants, build, sprite, materials, tris, half, height, atlas=512, frame=None):
    """Builds, exports, checks and pictures the variants named on the command line (default: all).

    variants: {'a': params, ...}, or {'': params} for an object without variants (files then carry no suffix).
    build(params) -> Model.  sprite(key) -> path of the reference picture.  materials: see make_materials; a face's
    `mat` is the index.  tris: triangle budget.  half = (x, depth) half sizes of the footprint the object must stay
    in.  height: wanted top.  frame = (metres across, z the cameras look at) for the pictures.
    Argument `nopic` skips the renders."""
    out = os.path.dirname(os.path.abspath(file))
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1
    keys = [a for a in ARGS if a in variants] or list(variants)
    for key in keys:
        name = slug + ('_' + key if key else '')
        clean()
        m = build(variants[key])
        ob = to_object(m, name, materials, os.path.join(out, 'tex', 'atlas%s.png' % ('_' + key if key else '')), atlas)
        glb = os.path.join(out, name + '.glb')
        export_glb([ob], glb)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + '.blend'))
        check_glb(glb, tris, half, height)
        if 'nopic' not in ARGS:
            tmp = os.path.join(os.path.expanduser('~/scratch/tmp/mapkit'), name)
            os.makedirs(tmp, exist_ok=True)
            w, cz = frame or (2.4 * max(half[0], half[1], height / 2), height * 0.3)
            overview(render_views(glb, tmp, w, cz), sprite(key), os.path.join(out, 'overview%s.jpg' % ('_' + key if key not in ('', 'a') else '')), name)
