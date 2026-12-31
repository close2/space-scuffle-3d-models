"""Mineral field: a low, wide cluster of sapphire crystals with pale ice-blue tips on chunks of dark basalt.

Request: docs/media/map-objects-3d.md of the game, section 2. 2.0 wide (X), 1.0 deep, about 1.0 high, about 1,500
triangles; it fills its two cells and never reaches beyond them. Variant `a` follows the sprite mineral_field_c1.png;
`b` to `d` (after c2 to c4) are further entries of VARIANTS.

Run: kit/mapobject.sh mineral_field [a]     (writes mineral_field_a.glb, .blend, tex/atlas_a.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/map_entities/mineral_field_c%d.png'
ROCK, CRYSTAL = 0, 1
SINK = 0.08
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='crystal', rough=0.3, emit=0.2)]   # the crystals glow a little in their own colours

# colours read off the sprite: root to tip
BLUE = [(0.0, L(0.10, 0.15, 0.46)), (0.45, L(0.14, 0.27, 0.60)), (0.72, L(0.22, 0.42, 0.70)),
        (0.90, L(0.40, 0.63, 0.80)), (1.0, L(0.70, 0.87, 0.93))]
EDGE = (L(0.80, 0.93, 0.97), 0.013, 0.6)                   # pale line along every crystal edge
BASALT, BASALT_TOP = L(0.09, 0.09, 0.105), L(0.27, 0.27, 0.30)
ROCK_EDGE = (L(0.40, 0.40, 0.44), 0.014, 0.5)

# One variant: a seed, the crystals (x, y, z of the root, length, radius, lean in degrees from upright, azimuth of the
# lean: 0 = right, 90 = back, 180 = left, 270 = front) and the rocks (x, y, half width, half depth, height).
VARIANTS = {
    'a': dict(seed=11, sprite=1, crystals=[
        # back row, a fan of tall crystals
        (-0.42, 0.14, 0.10, 0.92, 0.170, 16, 165), (-0.22, 0.26, 0.15, 0.72, 0.100, 8, 120),
        (-0.08, 0.30, 0.20, 0.50, 0.065, 14, 150), (0.05, 0.15, 0.12, 0.80, 0.150, 5, 60),
        (0.34, 0.18, 0.10, 0.98, 0.170, 12, 15), (0.50, 0.27, 0.15, 0.58, 0.080, 20, 30),
        (0.44, 0.04, 0.12, 0.70, 0.160, 44, 5),
        # those that lie out to the sides
        (-0.42, -0.01, 0.12, 0.60, 0.140, 60, 180), (0.46, -0.10, 0.10, 0.52, 0.115, 64, 356),
        (-0.36, -0.15, 0.10, 0.58, 0.130, 40, 198), (-0.62, 0.15, 0.08, 0.36, 0.070, 36, 160),
        (0.62, -0.20, 0.04, 0.30, 0.070, 55, 340), (-0.60, -0.20, 0.04, 0.30, 0.070, 55, 200),
        # front
        (-0.20, -0.20, 0.06, 0.66, 0.155, 12, 205), (0.08, -0.20, 0.06, 0.48, 0.110, 22, 335),
        (0.36, -0.17, 0.08, 0.60, 0.135, 38, 350), (0.25, -0.10, 0.10, 0.36, 0.060, 28, 320),
        (-0.17, -0.27, 0.03, 0.28, 0.085, 40, 255), (-0.02, -0.28, 0.03, 0.26, 0.070, 38, 300),
        (-0.34, -0.26, 0.03, 0.30, 0.075, 48, 220), (0.20, -0.27, 0.03, 0.27, 0.070, 46, 310),
        # small ones in the middle
        (0.20, 0.02, 0.20, 0.40, 0.060, 15, 300), (-0.30, 0.02, 0.20, 0.36, 0.055, 20, 240),
        # behind, so that the back is finished too
        (-0.20, 0.26, 0.06, 0.42, 0.085, 26, 105), (0.20, 0.27, 0.06, 0.40, 0.080, 28, 75),
        (-0.55, 0.24, 0.05, 0.36, 0.075, 40, 130), (0.64, 0.22, 0.05, 0.34, 0.070, 42, 40),
    ], rocks=[
        # the mound the crystals grow from
        (-0.40, 0.10, 0.26, 0.24, 0.34), (-0.14, 0.12, 0.24, 0.22, 0.44), (0.14, 0.08, 0.24, 0.24, 0.38),
        (0.40, 0.10, 0.26, 0.24, 0.42), (-0.20, -0.16, 0.24, 0.18, 0.26), (0.14, -0.16, 0.24, 0.18, 0.28),
        (0.44, -0.12, 0.20, 0.18, 0.24), (-0.46, -0.12, 0.20, 0.18, 0.22),
        # the ring of chunks on the ground, front first
        (-0.72, -0.22, 0.17, 0.14, 0.16), (-0.52, -0.33, 0.17, 0.13, 0.18), (-0.26, -0.38, 0.15, 0.10, 0.13),
        (0.00, -0.39, 0.16, 0.09, 0.12), (0.28, -0.37, 0.17, 0.11, 0.17), (0.55, -0.32, 0.17, 0.14, 0.16),
        (0.76, -0.18, 0.16, 0.15, 0.15), (-0.80, 0.06, 0.15, 0.16, 0.14), (0.81, 0.08, 0.14, 0.16, 0.13),
        (-0.62, 0.32, 0.18, 0.13, 0.17), (-0.30, 0.39, 0.18, 0.09, 0.15), (0.02, 0.40, 0.17, 0.08, 0.16),
        (0.34, 0.39, 0.18, 0.09, 0.15), (0.64, 0.32, 0.17, 0.12, 0.16),
    ]),
}

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for x, y, sx, sy, h in v['rocks']:
        rock(m, (x, y), (sx, sy, h), rock_paint(BASALT, BASALT_TOP, rng), rng, mat=ROCK, n=16, top=rng.uniform(0.5, 0.8), line=ROCK_EDGE)
    for x, y, z, ln, r, deg, az in v['crystals']:
        axis = lean(deg, az + rng.uniform(-6, 6))
        base, ln = V((x, y, z)) - axis * SINK, ln + SINK      # the open root must end inside the rock
        crystal(m, base, axis, ln, r, crystal_paint(base, axis, ln, BLUE, lift=0.15), rng, mat=CRYSTAL,
                root=0.72, tip=rng.uniform(0.24, 0.34), cap=rng.uniform(0.25, 0.45), line=EDGE)
    print('MAP fit factors x, y: %.3f %.3f' % m.fit(1.0, 0.5), flush=True)
    return m

run(__file__, 'mineral_field', VARIANTS, build, lambda key: REF % VARIANTS[key]['sprite'], MATERIALS,
    tris=1500, half=(1.0, 0.5), height=1.0, frame=(2.3, 0.25))
