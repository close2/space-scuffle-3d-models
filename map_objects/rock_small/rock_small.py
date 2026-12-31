"""Small rocks: a few flat grey stones lying against each other, a decoration that stands on a map in hundreds.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.15, radius 0.3, 80 triangles, three variants
that differ in outline: `a` a pile around one higher stone (the sprite rock_small.png), `b` a bent row, `c` two
stones with a loose scatter. Every stone stands on the ground, so no side is open.

Run: kit/mapobject.sh rock_small [a b c]   (writes rock_small_<v>.glb, .blend, tex/atlas_<v>.png, overview[_<v>].jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/rock_small.png'
HEIGHT, RADIUS = 0.15, 0.3
MATERIALS = [dict(name='rock', rough=0.9)]

# colours read off the sprite: cool grey sides, pale tops with a trace of green
SIDE, TOP = L(0.38, 0.41, 0.42), L(0.50, 0.53, 0.52)
WARM = np.array((0.06, 0.0, -0.07))                        # the lit end of a stone is a little warmer
RIM = (L(0.76, 0.78, 0.74), 0.007, 0.6)                    # pale line around the flat top of a stone

# One variant: a seed and the stones (x, y, half width, half depth, height, corners).
VARIANTS = {
    'a': dict(seed=3, stones=[
        (-0.01, 0.07, 0.165, 0.125, 0.150, 7), (-0.10, -0.10, 0.160, 0.105, 0.075, 6),
        (0.13, -0.02, 0.130, 0.120, 0.090, 6), (-0.19, 0.09, 0.080, 0.075, 0.060, 5),
        (0.03, -0.225, 0.060, 0.045, 0.040, 4)]),
    'b': dict(seed=8, stones=[
        (-0.15, -0.07, 0.120, 0.095, 0.075, 6), (-0.02, 0.05, 0.140, 0.105, 0.150, 7),
        (0.14, 0.09, 0.120, 0.090, 0.090, 6), (-0.21, 0.10, 0.060, 0.055, 0.045, 4),
        (0.13, -0.17, 0.065, 0.050, 0.040, 5)]),
    'c': dict(seed=21, stones=[
        (-0.08, 0.03, 0.150, 0.130, 0.150, 7), (0.10, -0.09, 0.125, 0.095, 0.085, 6),
        (0.19, 0.14, 0.070, 0.060, 0.055, 5), (-0.02, 0.20, 0.060, 0.045, 0.040, 4),
        (-0.17, -0.15, 0.065, 0.055, 0.045, 5)]),
}

def stone_paint(x, y, size, tone, rng, light=(-0.35, -0.5, 0.8)):
    """Paint for one stone at (x, y): SIDE on the bevel and the walls, a little paler towards the painted light, and
    TOP on the flat top, with a slope across the stone from pale at the lit edge to dark at the far edge."""
    d, tp, lt = np.array(SIDE) * tone, np.array(TOP) * tone, np.array(V(light).normalized())
    def paint(P, n):
        s = max(0.0, float(np.dot(np.array(n), lt)))
        j = 1 + 0.08 * (rng.random() * 2 - 1)
        g = np.clip(((P[:, 0] - x) * lt[0] + (P[:, 1] - y) * lt[1]) / (0.6 * size), -1, 1)
        k = smooth(-1.0, 1.0, g)
        w = float(smooth(0.6, 0.95, n[2]))                       # 1 on the flat top, 0 on the bevel and the walls
        side, top = d[None, :] * (0.7 + 0.5 * s), tp[None, :] * (0.58 + 1.6 * k)[:, None] * (1 + k[:, None] * WARM[None, :])
        return (side * (1 - w) + top * w) * j
    return paint

def stone(m, x, y, sx, sy, h, k, paint, rng, mat=0, line=None):
    """A flat stone on the ground: the hull of a foot polygon of k corners at FOOT (half sizes sx, sy, turned by a
    random angle) and a smaller top polygon that lies in one slightly tilted plane, so the top is a single flat face
    with a bevel around it. No underside. 3 k - 2 triangles."""
    rot, t0 = radians(rng.uniform(-30, 30)), rng.uniform(0, 2 * pi)
    top, ox, oy = rng.uniform(0.72, 0.82), rng.uniform(-0.08, 0.08), rng.uniform(-0.08, 0.08)
    gx, gy = rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.06)
    pts = []
    for ring in (0, 1):
        for i in range(k):
            th = t0 + ring * rng.uniform(0.3, 0.7) * pi / k + 2 * pi * (i + rng.uniform(-0.18, 0.18)) / k
            r = (top if ring else 1.0) * rng.uniform(0.88, 1.06)
            u, w = r * cos(th) + ring * ox, r * sin(th) + ring * oy
            z = h * (1 + gx * u + gy * w) if ring else FOOT
            pts.append(V((x + sx * u * cos(rot) - sy * w * sin(rot), y + sx * u * sin(rot) + sy * w * cos(rot), z)))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(4), verts=bm.verts[:], edges=bm.edges[:])
    m.part((x, y, FOOT + 0.01))
    for f in bm.faces:
        if not all(v.co.z < FOOT + 1e-5 for v in f.verts):
            m.face([v.co.copy() for v in f.verts], paint, mat, line if f.normal.z > 0.9 else None)
    bm.free()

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
    for x, y, sx, sy, h, k in v['stones']:
        tone = rng.uniform(0.88, 1.12)                          # no two stones of one grey
        stone(m, x, y, sx, sy, h, k, stone_paint(x, y, max(sx, sy), tone, rng), rng, line=RIM)
    set_height(m, HEIGHT)
    print('MAP largest distance from the axis: %.3f (radius %.2f)' % (
        max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts']), RADIUS), flush=True)
    return m

run(__file__, 'rock_small', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=80, half=(RADIUS, RADIUS), height=HEIGHT, atlas=256)
