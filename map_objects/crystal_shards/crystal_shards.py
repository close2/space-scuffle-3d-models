"""Crystal shards: a small cluster of softly glowing cyan shards, one taller in the middle, on a few grey stones.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.4, radius 0.35, about 150 triangles, one
variant. A decoration that is turned to any direction, so shards and stones go all round. It must not be taken for
a mineral field: small and low, cyan instead of sapphire, pointed shards without pale tips, only a faint edge
line, a weak glow, grey rubble instead of black basalt, and a little duller than the sprite crystal_shards.png.
The shards are the material `shard` (atlas colours, emissive).

Run: kit/mapobject.sh crystal_shards     (writes crystal_shards.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/crystal_shards.png'
HEIGHT, RADIUS = 0.4, 0.35
ROCK, SHARD = 0, 1
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='shard', rough=0.45, emit=0.3)]     # the shards glow a little in their atlas colours
SINK = 0.05

# colours read off the sprite: root to tip
CYAN = [(0.0, L(0.10, 0.28, 0.36)), (0.4, L(0.16, 0.50, 0.60)), (0.8, L(0.26, 0.72, 0.78)), (1.0, L(0.46, 0.88, 0.88))]
EDGE = (L(0.56, 0.92, 0.92), 0.007, 0.35)
STONE, STONE_TOP = L(0.21, 0.21, 0.20), L(0.50, 0.49, 0.43)

# The variant: a seed, the shards (x, y, z of the root, length, radius, lean in degrees from upright, azimuth of the
# lean, sides, size of the cut tip or 0 for a point) and the stones (x, y, half width, half depth, height, points).
VARIANTS = {'': dict(seed=3, shards=[
        (0.00, 0.01, 0.0, 0.43, 0.090, 4, 100, 5, 0.22),
        (-0.11, 0.03, 0.0, 0.28, 0.060, 22, 170, 4, 0), (0.11, -0.01, 0.0, 0.30, 0.062, 20, 5, 4, 0),
        (0.04, 0.11, 0.0, 0.25, 0.054, 24, 75, 4, 0), (-0.04, -0.11, 0.0, 0.24, 0.058, 22, 250, 4, 0),
        (0.09, -0.11, 0.0, 0.18, 0.046, 32, 310, 3, 0),
        (-0.16, -0.09, 0.0, 0.15, 0.040, 40, 210, 3, 0), (-0.09, 0.16, 0.0, 0.14, 0.038, 38, 120, 3, 0)],
    stones=[(0.00, 0.00, 0.15, 0.14, 0.05, 10),
            (-0.19, 0.12, 0.08, 0.07, 0.05, 8), (0.17, 0.15, 0.08, 0.07, 0.04, 8),
            (0.22, -0.07, 0.07, 0.08, 0.05, 8), (0.03, -0.24, 0.08, 0.07, 0.04, 8)])}

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for x, y, sx, sy, h, n in v['stones']:
        rock(m, (x, y), (sx, sy, h), rock_paint(STONE, STONE_TOP, rng), rng, mat=ROCK, n=n, top=rng.uniform(0.5, 0.7))
    for x, y, z, ln, r, deg, az, sides, cap in v['shards']:
        axis = lean(deg, az)
        base, ln = V((x, y, z)) - axis * SINK, ln + SINK      # the open root ends at the foot, among the stones
        crystal(m, base, axis, ln, r, crystal_paint(base, axis, ln, CYAN, shade=0.3, lift=0.18), rng, mat=SHARD,
                sides=sides, root=0.7, tip=rng.uniform(0.34, 0.44), cap=cap, line=EDGE)
    top = m.bounds()[1].z                                       # the highest point is HEIGHT
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f (scaled by %.3f)' % (reach, RADIUS, m.bounds()[1].z, HEIGHT / top), flush=True)
    return m

run(__file__, 'crystal_shards', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=150, half=(RADIUS, RADIUS), height=HEIGHT, frame=(0.95, 0.12))
