"""Boulder cluster: three rounded grey-brown boulders of different sizes that lean on each other, each built of a
core and blocky lumps that stand around and on it.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.4, radius 0.55, 300 triangles, two variants
that differ in outline: `a` the large boulder behind on the left, the middle one to the right and the small one in
front (the sprite boulder_cluster.png), `b` a bent row with the large boulder at the right end.

Run: kit/mapobject.sh boulder_cluster [a b]   (writes boulder_cluster_<v>.glb, .blend, tex/atlas_<v>.png, overview[_<v>].jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/boulder_cluster.png'
HEIGHT, RADIUS = 0.4, 0.55
MATERIALS = [dict(name='rock', rough=0.9)]

# colours read off the sprite: the walls from the side turned away from the painted light to the lit side, and the tops
SIDES = [(0.0, L(0.35, 0.32, 0.29)), (0.5, L(0.39, 0.36, 0.32)), (1.0, L(0.47, 0.43, 0.38))]
TOPS = [(0.0, L(0.60, 0.55, 0.48)), (1.0, L(0.76, 0.70, 0.61))]
RIM = (L(0.80, 0.74, 0.65), 0.010, 0.45)                   # pale line around the facets that face up

# rings of a lump from its foot to its top: (height, radius) as fractions; the last ring is the flat top
ROUND = [(0.0, 0.88), (0.36, 1.0), (0.76, 0.84), (1.0, 0.50)]
BLOCK = [(0.0, 0.88), (0.5, 1.0), (1.0, 0.66)]

# One variant: a seed and the boulders. A boulder is a core (x, y, half width, half depth, height, corners), an optional
# block on top of it (x, y, z of its foot, which is inside the core, half width, half depth, height, corners) and the
# lumps that stand around the core and lean on it: (azimuth in degrees, 0 = right, 90 = back; distance from the
# core's middle as a fraction of the core's radius in that direction; half width along the rim; half depth; height;
# corners).
VARIANTS = {
    'a': dict(seed=7, boulders=[
        dict(core=(-0.14, 0.13, 0.32, 0.30, 0.35, 6), block=(-0.16, 0.09, 0.15, 0.21, 0.19, 0.24, 5), lumps=[
            (100, 0.62, 0.17, 0.13, 0.30, 5), (175, 0.62, 0.17, 0.13, 0.26, 4), (250, 0.62, 0.17, 0.13, 0.25, 5),
            (330, 0.60, 0.16, 0.13, 0.30, 4)]),
        dict(core=(0.25, -0.08, 0.23, 0.22, 0.26, 6), block=(0.25, -0.10, 0.10, 0.15, 0.14, 0.20, 5), lumps=[
            (20, 0.62, 0.13, 0.10, 0.20, 4), (290, 0.62, 0.13, 0.10, 0.18, 4)]),
        dict(core=(-0.03, -0.31, 0.17, 0.15, 0.18, 5), block=None, lumps=[(200, 0.60, 0.09, 0.08, 0.12, 4)]),
    ]),
    'b': dict(seed=19, boulders=[
        dict(core=(0.17, -0.06, 0.31, 0.29, 0.35, 6), block=(0.19, -0.04, 0.15, 0.20, 0.18, 0.24, 5), lumps=[
            (30, 0.62, 0.17, 0.13, 0.28, 5), (110, 0.60, 0.16, 0.13, 0.30, 4), (270, 0.62, 0.17, 0.13, 0.24, 5),
            (335, 0.62, 0.16, 0.13, 0.27, 4)]),
        dict(core=(-0.19, 0.18, 0.24, 0.21, 0.26, 6), block=(-0.20, 0.18, 0.10, 0.15, 0.13, 0.20, 5), lumps=[
            (80, 0.62, 0.13, 0.10, 0.20, 4), (170, 0.62, 0.13, 0.10, 0.17, 4)]),
        dict(core=(-0.25, -0.20, 0.16, 0.16, 0.18, 5), block=None, lumps=[(240, 0.60, 0.09, 0.08, 0.12, 4)]),
    ]),
}

def lump(m, x, y, z0, sx, sy, h, k, rings, turn, paint, rng, mat=0, line=None):
    """A rounded block: the hull of `rings` polygons of k corners each (half sizes sx, sy, turned by `turn` degrees),
    from the foot at z0 to a smaller top polygon that lies in one tilted plane, off centre. The faces of the foot
    polygon are left out: the foot stands at FOOT or inside another lump. About (2 * rings - 1) * k - 2 triangles."""
    rot, t0 = radians(turn), rng.uniform(0, 2 * pi)
    ox, oy = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12)
    gx, gy = rng.uniform(-0.16, 0.16), rng.uniform(-0.18, 0.06)       # the top plane tilts, more often to the front
    pts, last = [], len(rings) - 1
    for ring, (zf, rf) in enumerate(rings):
        for i in range(k):
            th = t0 + ring * rng.uniform(0.3, 0.7) * pi / k + 2 * pi * (i + rng.uniform(-0.2, 0.2)) / k
            r = rf * rng.uniform(0.9, 1.06)
            lean = zf * (1 if ring == last else 0.6)                  # the upper rings follow the off-centre top
            u, w = r * cos(th) + lean * ox, r * sin(th) + lean * oy
            z = z0 + h * (1 + gx * u + gy * w) if ring == last else z0 + (h * zf * rng.uniform(0.88, 1.12) if ring else 0.0)
            pts.append(V((x + sx * u * cos(rot) - sy * w * sin(rot), y + sx * u * sin(rot) + sy * w * cos(rot), z)))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(5), verts=bm.verts[:], edges=bm.edges[:])
    m.part((x, y, z0 + 0.3 * h))
    for f in bm.faces:
        if not all(v.co.z < z0 + 1e-5 for v in f.verts):
            m.face([v.co.copy() for v in f.verts], paint, mat, line if f.normal.z > 0.75 else None)
    bm.free()

def boulder_paint(rng, tone=1.0, light=(-0.35, -0.5, 0.8)):
    """Paint for a lump: SIDES on the walls by how far a facet is turned to the painted light, TOPS on the facets
    that face up; every facet a little different, darker towards the ground."""
    lt = np.array(V(light).normalized())
    def paint(P, n):
        s = 0.5 + 0.5 * float(np.dot(np.array(n), lt))
        w = float(smooth(0.5, 0.85, n[2]))                       # 1 on a facet that faces up
        c = ramp(SIDES, np.array([s]))[0] * (1 - w) + ramp(TOPS, np.clip(np.array([(s - 0.7) / 0.3]), 0, 1))[0] * w
        c = c * tone * rng.uniform(0.92, 1.08)
        return c[None, :] * (0.72 + 0.28 * smooth(FOOT, 0.22, P[:, 2]))[:, None]
    return paint

def set_height(m, height):
    """Stretches the model upwards from FOOT so that its highest point is exactly `height`."""
    f = (height - FOOT) / (m.bounds()[1].z - FOOT)
    for face in m.faces:
        for p in face['pts']:
            p.z = FOOT + (p.z - FOOT) * f
        face['n'] = V((face['n'].x, face['n'].y, face['n'].z / f)).normalized()

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for b in v['boulders']:
        tone = rng.uniform(0.94, 1.06)                          # no two boulders of one brown
        cx, cy, csx, csy, ch, ck = b['core']
        lump(m, cx, cy, FOOT, csx, csy, ch, ck, ROUND, rng.uniform(-30, 30), boulder_paint(rng, tone), rng, line=RIM)
        if b['block']:
            x, y, z0, sx, sy, h, k = b['block']
            lump(m, x, y, z0, sx, sy, h, k, BLOCK, rng.uniform(-30, 30), boulder_paint(rng, tone * 1.05), rng, line=RIM)
        for az, f, wide, deep, h, k in b['lumps']:
            a = radians(az)
            lump(m, cx + f * csx * cos(a), cy + f * csy * sin(a), FOOT, wide, deep, h, k, BLOCK, az + 90 + rng.uniform(-12, 12),
                 boulder_paint(rng, tone * rng.uniform(0.94, 1.06)), rng, line=RIM)
    set_height(m, HEIGHT)
    print('MAP largest distance from the axis: %.3f (radius %.2f)' % (
        max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts']), RADIUS), flush=True)
    return m

run(__file__, 'boulder_cluster', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=300, half=(RADIUS, RADIUS), height=HEIGHT, atlas=256)
