"""Gas geyser: a raised ring of cracked dark volcanic rock with glowing gold-amber cracks and a thick column of
gold-amber gas, made of solid rounded puffs, that rises from the crater and ends in a billowing cap.

Request: docs/media/map-objects-3d.md of the game, section 2. Within 2.5 x 2.5, the ring about 0.7 high, about 2.0
with the gas, 2,500 triangles for the whole file. Sprite: gas_geyser_c3.png.

Nodes of gas_geyser.glb: `gas_geyser` (the rock; materials `rock` and `crack_glow`) and `plume` (the gas; material
`gas`), whose origin lies on the crater's axis at the crater floor (0, 0, FLOOR), so the game can move it or leave
it out. Both share one atlas. gas_geyser_empty.glb is the same rock without the plume and without the glow: the
cracks and the crater are dark and `rock` is its only material.

The rock: a shell (a surface of revolution: outer slope, rim, crater wall, floor) that glows where a crack is lit,
covered by boulders that stand on it; the gaps left between them are the cracks. The amber light on the boulders
beside a lit crack and inside the crater is painted.

Run: kit/mapobject.sh gas_geyser [full] [empty] [nopic]"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import atan2

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/map_entities/gas_geyser_c3.png'
ROCK, GLOW, GAS = 0, 1, 2
AMBER = L(1.0, 0.56, 0.10)
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='crack_glow', rough=0.6, color=AMBER, emit=1.6),     # the lit cracks and the crater floor
             dict(name='gas', rough=1.0, emit=0.3)]                        # the puffs glow in their atlas colours
HALF, TRIS = 1.25, 2500
FLOOR = 0.10                                    # height of the crater floor: the plume's origin
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())

# colours read off the sprite
BASALT, BASALT_TOP = np.array(L(0.085, 0.075, 0.075)), np.array(L(0.29, 0.28, 0.30))
ROCK_EDGE = (L(0.42, 0.41, 0.44), 0.014, 0.45)
CRACK_DARK = L(0.035, 0.032, 0.035)
HALO, CRATER_LIGHT = np.array(L(1.0, 0.56, 0.10)), np.array(L(0.95, 0.50, 0.10))
GAS_KEYS = [(0.0, L(0.55, 0.35, 0.14)), (0.35, L(0.72, 0.50, 0.22)), (0.65, L(0.84, 0.66, 0.34)), (1.0, L(0.95, 0.84, 0.55))]
GAS_HOT = np.array(L(1.0, 0.78, 0.26))

# ------------------------------------------------------------------ the ring
# The shell's profile (radius, height): foot, shoulder, outer rim, inner rim, floor edge. u = 0..4 runs along it.
PROFILE = [(1.10, FOOT), (0.97, 0.22), (0.84, 0.44), (0.62, 0.52), (0.44, FLOOR)]
SEG = 20
# rings of boulders: u of the centres, count, thickness from, to, how far a boulder's axis leans to upright
RINGS = [(0.55, 15, 0.15, 0.25, 0.45), (1.6, 14, 0.13, 0.22, 0.35), (2.5, 12, 0.13, 0.19, 0.0)]
WALL = 12                                       # columns on the crater wall
VEINS = 12                                      # lit cracks that run from the rim down the outer slope

def prof(u):
    i = min(int(max(u, 0.0)), len(PROFILE) - 2)
    (r0, z0), (r1, z1) = PROFILE[i], PROFILE[i + 1]
    t = u - i
    return r0 + (r1 - r0) * t, z0 + (z1 - z0) * t, V((z1 - z0, r0 - r1)).normalized()

def surf(u, th):
    """Point of the shell and its outward normal."""
    r, z, n2 = prof(u)
    return V((r * cos(th), r * sin(th), z)), V((n2.x * cos(th), n2.x * sin(th), n2.y))

def lit_table(rng, glow):
    """G[band][segment]: 1 where the cracks over that piece of the shell glow: all of the crater wall, some of the
    rim, and veins that run from the rim down the outer slope."""
    G = np.zeros((4, SEG))
    if glow:
        G[3, :] = 1
        for j in range(SEG):
            G[2, j] = float(rng.random() < 0.3)
        for _ in range(VEINS):
            j = rng.randrange(SEG)
            G[2, j] = 1
            if rng.random() < 0.8:
                j = (j + rng.choice((-1, 0, 0, 1))) % SEG
                G[1, j] = 1
                if rng.random() < 0.45:
                    G[0, (j + rng.choice((-1, 0, 0, 1))) % SEG] = 1
    return G

def shell(m, G):
    for b in range(4):
        for j in range(SEG):
            a0, a1 = 2 * pi * j / SEG, 2 * pi * (j + 1) / SEG
            am = (a0 + a1) / 2
            m.part((0.8 * cos(am), 0.8 * sin(am), 0.0))
            q = [surf(b, a0)[0], surf(b, a1)[0], surf(b + 1, a1)[0], surf(b + 1, a0)[0]]
            if G[b, j]:
                m.face(q, None, GLOW)
            else:
                m.face(q, flat(CRACK_DARK), ROCK)
    m.part((0, 0, -1))
    floor = [surf(4, 2 * pi * j / SEG)[0] for j in range(SEG)]
    if G[3].any():
        m.face(floor, None, GLOW)
    else:
        m.face(floor, flat(CRACK_DARK), ROCK)

def block_paint(c, nb, band, G, tone):
    """Paint of one block: dark sides, lighter faces towards the painted light, darker towards the ground; amber
    beside a lit crack (near the block's base at c, normal nb) and on what faces the crater's inside."""
    c, nb = np.array(c), np.array(nb)
    centres = (np.arange(SEG + 2) - 0.5) * 2 * pi / SEG
    lit = np.concatenate([G[band, -1:], G[band], G[band, :1]])
    warm_on = G[3].any()
    def paint(P, n):
        n = np.array(n)
        s = max(0.0, float(n @ LIGHT))
        j = tone * (1 + 0.10 * sin(n[0] * 37.1 + n[1] * 91.7 + n[2] * 53.3))
        col = ((BASALT + (BASALT_TOP - BASALT) * s ** 1.4) * j)[None, :] * (0.70 + 0.30 * smooth(FOOT, 0.3, P[:, 2]))[:, None]
        th = np.arctan2(P[:, 1], P[:, 0]) % (2 * pi)
        k = 0.75 * np.interp(th, centres, lit) * np.exp(-np.clip((P - c) @ nb, 0, None) / 0.04)
        col = col * (1 - k[:, None]) + HALO[None, :] * k[:, None]
        if warm_on:
            r = np.hypot(P[:, 0], P[:, 1])
            inward = np.clip(-(P[:, 0] * n[0] + P[:, 1] * n[1]) / np.maximum(r, 1e-6), 0, 1)
            w = 0.85 * smooth(0.74, 0.56, r) * (0.3 + 0.7 * smooth(0.66, 0.15, P[:, 2])) * (0.35 + 0.65 * inward)
            col = col * (1 - w[:, None]) + CRATER_LIGHT[None, :] * w[:, None]
        return col
    return paint

def block(m, rng, corners, h, sink, upright, band, G):
    """A boulder on the shell. corners: (u, angle) of its base polygon. It rises from a base sunk into the shell to
    a waist and a smaller, slightly tilted top: 5 k - 2 triangles for k corners. Corners with u = 0 stand on the
    ground, a little outside the shell, and rise straight up."""
    k = len(corners)
    base, dirs = [], []
    for u, th in corners:
        p, n = surf(u, th)
        if u <= 0:
            base.append(V((p.x * 1.045, p.y * 1.045, FOOT))); dirs.append(V((0, 0, 1)))
        else:
            q = p - n * sink
            base.append(V((q.x, q.y, max(q.z, FOOT)))); dirs.append(n)
    c = sum(base, V((0, 0, 0))) / k
    nb = (sum((surf(u, th)[1] for u, th in corners), V((0, 0, 0))).normalized() + V((0, 0, upright))).normalized()
    waist = [b + d * (sink + 0.45 * h) for b, d in zip(base, dirs)]
    cw = sum(waist, V((0, 0, 0))) / k
    inset = rng.uniform(0.66, 0.84)
    g = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1)))             # tilts the top, by at most 0.3 h
    g *= 0.3 * h / max(abs(g.dot(w - cw)) for w in waist)
    top = [cw + (w - cw) * inset + nb * (0.55 * h + g.dot(w - cw)) for w in waist]
    paint = block_paint(c + nb * sink, nb, band, G, rng.uniform(0.85, 1.15))
    m.part(cw - nb * 0.02)
    for i in range(k):
        j = (i + 1) % k
        m.face((base[i], base[j], waist[j], waist[i]), paint, ROCK, ROCK_EDGE)
        m.face((waist[i], waist[j], top[j], top[i]), paint, ROCK, ROCK_EDGE)
    m.face(top, paint, ROCK, ROCK_EDGE)

def boulders(m, rng, G):
    """Three rings of five- and six-sided boulders on the foot, the shoulder and the rim, which overlap one another,
    and a ring of columns on the crater wall. The gaps left between them are the cracks."""
    for uc, count, h0, h1, upright in RINGS:
        r = prof(uc)[0]
        t0 = rng.uniform(0, 2 * pi)
        for i in range(count):
            th, u = t0 + 2 * pi * (i + rng.uniform(-0.12, 0.12)) / count, uc + rng.uniform(-0.12, 0.12)
            band = int(u)
            (r0, z0), (r1, z1) = PROFILE[band], PROFILE[band + 1]
            length = sqrt((r1 - r0) ** 2 + (z1 - z0) ** 2)                     # metres per unit of u here
            rho = pi * r / count * rng.uniform(1.12, 1.30)       # corners reach into the neighbours: thin cracks
            k, ph0 = rng.choice((5, 5, 6)), rng.uniform(0, 2 * pi)
            corners = []
            for q in range(k):
                ph, rr = ph0 + 2 * pi * (q + rng.uniform(-0.2, 0.2)) / k, rho * rng.uniform(0.85, 1.1)
                corners.append((min(max(u + rr * sin(ph) / length, 0.0), 3.2), th + rr * cos(ph) / r))
            block(m, rng, corners, rng.uniform(h0, h1), 0.03, upright, band, G)
    count, ga = WALL, 0.014 / 0.53
    t0 = rng.uniform(0, 2 * pi)
    br = [t0 + 2 * pi * (i + rng.uniform(-0.2, 0.2)) / count for i in range(count)]
    br.append(br[0] + 2 * pi)
    for i in range(count):
        ua, ub = 3.0 + rng.uniform(-0.04, 0.10), 3.96 - rng.uniform(0.0, 0.12)
        jt = lambda: rng.uniform(-0.03, 0.03)
        corners = [(ua, br[i] + ga + jt()), (ua, br[i + 1] - ga + jt()), (ub + jt() - 0.03, br[i + 1] - ga + jt()), (ub + jt() - 0.03, br[i] + ga + jt())]
        block(m, rng, corners, rng.uniform(0.05, 0.09), 0.09, 0.0, 3, G)

def build_rock(v):
    rng = random.Random(v['seed'])
    G = lit_table(random.Random(v['seed'] + 1), v['glow'])
    m = Model()
    shell(m, G)
    boulders(m, rng, G)
    for i in range(v['scree']):                              # loose chunks at the foot
        th = 2 * pi * (i + rng.uniform(-0.3, 0.3)) / v['scree']
        r, s = rng.uniform(1.06, 1.12), rng.uniform(0.07, 0.11)
        rock(m, (r * cos(th), r * sin(th)), (s, s * rng.uniform(0.8, 1.2), rng.uniform(0.09, 0.16)),
             rock_paint(BASALT, BASALT_TOP, rng), rng, mat=ROCK, n=12, top=rng.uniform(0.5, 0.75), line=ROCK_EDGE)
    print('MAP fit factors x, y: %.3f %.3f' % m.fit(HALF, HALF), flush=True)
    return m

# ------------------------------------------------------------------ the plume
# Puffs: x, y, z of the centre, radius across, radius upward, points (a puff of n points has 2 n - 4 triangles).
def plume_puffs(rng):
    out = []
    for i in range(4):                                       # tongues in the crater
        th = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / 4
        out.append((0.21 * cos(th), 0.21 * sin(th), 0.36 + rng.uniform(-0.03, 0.05), 0.17, 0.27, 10))
    for z, r in ((0.42, 0.32), (0.68, 0.29), (0.93, 0.27), (1.15, 0.30)):      # the column and the billows on it
        out.append((rng.uniform(-0.05, 0.05), rng.uniform(-0.05, 0.05), z, r, r * 1.05, 20))
    for i in range(6):
        th, z = 2 * pi * (i * 0.4 + rng.uniform(-0.1, 0.1)), 0.55 + 0.11 * i
        out.append((0.20 * cos(th), 0.20 * sin(th), z, 0.18, 0.20, 14))
    out.append((0.0, 0.0, 1.50, 0.50, 0.38, 30))             # the cap: a core, a ring of lobes, a crown
    for i in range(8):
        th = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / 8
        r = rng.uniform(0.23, 0.34)
        out.append(((0.74 - r) * cos(th), (0.74 - r) * sin(th), 1.42 + rng.uniform(-0.06, 0.08), r, r * 0.95, 22))
    for i in range(4):
        th = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / 4 + 0.4
        r = rng.uniform(0.25, 0.30)
        out.append((0.25 * cos(th), 0.25 * sin(th), 1.66 + rng.uniform(-0.03, 0.03), r, r, 22))
    out.append((0.03, -0.02, 1.775, 0.22, 0.22, 22))
    return out

def gas_paint(i, C, R):
    """Paint of puff i: shaded as the round body it stands for (not per facet), hotter in the crater, darker in the
    folds where it meets another puff."""
    others = [j for j in range(len(C)) if j != i]
    def paint(P, n):
        q = (P - C[i]) / R[i] ** 2
        s = (q / np.linalg.norm(q, axis=1)[:, None]) @ LIGHT
        d = np.min(np.stack([np.linalg.norm((P - C[j]) / R[j], axis=1) - 1 for j in others]), axis=0)
        t = (0.5 + 0.5 * s) * (0.5 + 0.5 * smooth(0.0, 0.25, d))
        col = ramp(GAS_KEYS, t)
        hot = (0.75 * smooth(0.95, 0.25, P[:, 2]))[:, None]
        return col * (1 - hot) + GAS_HOT[None, :] * (0.55 + 0.45 * t)[:, None] * hot
    return paint

def puff(m, c, rad, n, paint, rng):
    turn, golden = rng.uniform(0, 2 * pi), pi * (3 - sqrt(5))
    bm = bmesh.new()
    for i in range(n):
        z = 1 - 2 * (i + 0.5) / n
        r, ph, k = sqrt(1 - z * z), turn + i * golden, rng.uniform(0.95, 1.05)
        bm.verts.new((c[0] + rad[0] * k * r * cos(ph), c[1] + rad[1] * k * r * sin(ph), c[2] + rad[2] * k * z))
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    m.part(c)
    for f in bm.faces:
        m.face([v.co.copy() for v in f.verts], paint, GAS)
    bm.free()

def build_plume(v):
    rng = random.Random(v['seed'] + 2)
    puffs = plume_puffs(rng)
    C = np.array([p[:3] for p in puffs])
    R = np.array([(p[3], p[3], p[4]) for p in puffs])
    m = Model()
    for i, p in enumerate(puffs):
        puff(m, C[i], R[i], p[5], gas_paint(i, C, R), rng)
    return m

# ------------------------------------------------------------------ several nodes in one file
def to_objects(parts, specs, atlas_path, R):
    """Like mapkit.to_object, for several nodes that share one atlas and one set of materials.
    parts: [(node name, Model, origin, smooth)]; a node's origin is given in the modelling axes; a smooth node's
    faces share their corners and are shaded round (the puffs), the others are flat."""
    painted = [f for _, m, _, _ in parts for f in m.faces if f['paint'] is not None]
    uvs, scale = paint_atlas(painted, R, atlas_path)
    mats = make_materials(specs, atlas_path)
    obs = []
    for name, m, origin, round_ in parts:
        o = V(origin)
        bm = bmesh.new()
        layer = bm.loops.layers.uv.new('UVMap')
        for f in m.faces:
            bf = bm.faces.new([bm.verts.new(p - o) for p in f['pts']])
            bf.material_index, bf.smooth = f['mat'], round_
            for lp, uv in zip(bf.loops, uvs.get(id(f), [(0.5, 0.5)] * len(f['pts']))):
                lp[layer].uv = uv
        if round_:
            bmesh.ops.remove_doubles(bm, verts=bm.verts[:], dist=1e-6)
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for mt in mats:
            me.materials.append(mt)
        ob = bpy.data.objects.new(name, me)
        ob.location = o
        bpy.context.collection.objects.link(ob)
        print('MAP', name, 'scene triangles', len(me.polygons), 'faces turned outward', m.flipped, 'atlas', R, 'px at %.0f texels per metre' % scale, flush=True)
        obs.append(ob)
    bpy.context.view_layer.update()
    return obs

VARIANTS = {'': dict(seed=7, glow=True, plume=True, scree=6, height=2.0, frame=(3.5, 0.45)),
            'empty': dict(seed=7, glow=False, plume=False, scree=6, height=0.68, frame=(2.9, 0.15))}

def main():
    out = os.path.dirname(os.path.abspath(__file__))
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1
    named = ['' if a == 'full' else a for a in ARGS]
    for key in [a for a in named if a in VARIANTS] or list(VARIANTS):
        v = VARIANTS[key]
        name, sfx = 'gas_geyser' + ('_' + key if key else ''), '_' + key if key else ''
        clean()
        parts = [(name, build_rock(v), (0, 0, 0), False)]
        if v['plume']:
            parts.append(('plume', build_plume(v), (0, 0, FLOOR), True))
        obs = to_objects(parts, MATERIALS if v['glow'] else MATERIALS[:1], os.path.join(out, 'tex', 'atlas%s.png' % sfx), 1024)
        glb = os.path.join(out, name + '.glb')
        export_glb(obs, glb)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + '.blend'))
        check_glb(glb, TRIS, (HALF, HALF), v['height'])
        js, prims = read_glb(glb)
        for nd in js['nodes']:
            print('MAP NODE %s: translation %s, %d triangles' % (nd.get('name'), nd.get('translation', [0, 0, 0]),
                  sum(len(p['I']) for p in prims if p['node'] == nd.get('name'))), flush=True)
        if 'nopic' not in ARGS:
            tmp = os.path.join(os.path.expanduser('~/scratch/tmp/mapkit'), name)
            os.makedirs(tmp, exist_ok=True)
            overview(render_views(glb, tmp, *v['frame']), REF, os.path.join(out, 'overview%s.jpg' % sfx), name)

main()
