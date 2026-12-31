"""Large boulder: one rounded grey-brown boulder, built of a core and blocky lumps that stand around and on it.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.45, radius 0.5, 200 triangles, two variants
that differ in outline: `a` a compact dome with a block on top (the sprite boulder_large.png), `b` a long boulder
with a high shoulder at one end and a low apron at the other.

Run: kit/mapobject.sh boulder_large [a b]   (writes boulder_large_<v>.glb, .blend, tex/atlas_<v>.png, overview[_<v>].jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/boulder_large.png'
HEIGHT, RADIUS = 0.45, 0.5
MATERIALS = [dict(name='rock', rough=0.9)]

# colours read off the sprite: the walls from the side turned away from the painted light to the lit side, and the tops
SIDES = [(0.0, L(0.29, 0.27, 0.26)), (0.5, L(0.30, 0.28, 0.25)), (1.0, L(0.37, 0.34, 0.29))]
TOPS = [(0.0, L(0.56, 0.51, 0.44)), (1.0, L(0.74, 0.69, 0.60))]
RIM = (L(0.76, 0.71, 0.62), 0.012, 0.45)                   # pale line around the facets that face up

# rings of a lump from its foot to its top: (height, radius) as fractions; the last ring is the flat top
ROUND = [(0.0, 0.88), (0.36, 1.0), (0.76, 0.84), (1.0, 0.50)]
BLOCK = [(0.0, 0.88), (0.5, 1.0), (1.0, 0.66)]

# One variant: a seed, the core (x, y, half width, half depth, height, corners), the block on top of it (x, y, z of
# its foot, which is inside the core, half width, half depth, height, corners) and the lumps that stand around the
# core and lean on it: (azimuth in degrees, 0 = right, 90 = back; distance from the core's middle as a fraction of
# the core's radius in that direction; half width along the rim; half depth; height; corners).
VARIANTS = {
    'a': dict(seed=5, core=(0.00, 0.01, 0.41, 0.40, 0.40, 6), block=(-0.03, -0.06, 0.19, 0.27, 0.25, 0.26, 6), lumps=[
        (20, 0.60, 0.24, 0.19, 0.36, 5), (80, 0.62, 0.24, 0.18, 0.38, 5), (140, 0.60, 0.23, 0.19, 0.33, 4),
        (200, 0.62, 0.24, 0.18, 0.30, 5), (255, 0.60, 0.23, 0.19, 0.28, 5), (315, 0.62, 0.24, 0.18, 0.33, 4)]),
    'b': dict(seed=12, core=(0.01, 0.00, 0.44, 0.31, 0.36, 6), block=(0.15, 0.02, 0.16, 0.26, 0.23, 0.29, 6), lumps=[
        (0, 0.62, 0.20, 0.16, 0.37, 5), (55, 0.62, 0.22, 0.15, 0.36, 5), (120, 0.62, 0.24, 0.15, 0.27, 4),
        (180, 0.66, 0.21, 0.15, 0.20, 5), (240, 0.62, 0.24, 0.15, 0.24, 4), (305, 0.62, 0.22, 0.15, 0.33, 5)]),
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
    cx, cy, csx, csy, ch, ck = v['core']
    lump(m, cx, cy, FOOT, csx, csy, ch, ck, ROUND, rng.uniform(-30, 30), boulder_paint(rng), rng, line=RIM)
    x, y, z0, sx, sy, h, k = v['block']
    lump(m, x, y, z0, sx, sy, h, k, BLOCK, rng.uniform(-30, 30), boulder_paint(rng, 1.05), rng, line=RIM)
    for az, f, wide, deep, h, k in v['lumps']:
        a = radians(az)
        lump(m, cx + f * csx * cos(a), cy + f * csy * sin(a), FOOT, wide, deep, h, k, BLOCK, az + 90 + rng.uniform(-12, 12),
             boulder_paint(rng, rng.uniform(0.92, 1.08)), rng, line=RIM)
    set_height(m, HEIGHT)
    print('MAP largest distance from the axis: %.3f (radius %.2f)' % (
        max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts']), RADIUS), flush=True)
    return m

run(__file__, 'boulder_large', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=200, half=(RADIUS, RADIUS), height=HEIGHT, atlas=256)
