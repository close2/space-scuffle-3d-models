"""Crystal pillar: a steep cluster of jagged pale cyan crystals, one tall pillar in the middle, on a foot of grey rock.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 2.0, radius 1.0, about 1,000 triangles. A
decoration: the game turns it to any direction, so the rings of crystals and rocks go all round. It must stay paler
and duller than mineral_field, so that nobody sends a worker to it: pale grey-cyan instead of sapphire, no glow, a
rougher surface, a tall narrow shape instead of a low wide one, grey-brown rock instead of black basalt.
Sprite: crystal_pillar.png.

Run: kit/mapobject.sh crystal_pillar     (writes crystal_pillar.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import degrees

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/crystal_pillar.png'
ROCK, CRYSTAL = 0, 1
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='crystal', rough=0.5)]              # no emission: the mineral field glows, this does not
HEIGHT, RADIUS = 2.0, 1.0
SINK = 0.10

# colours read off the sprite: root to tip
CYAN = [(0.0, L(0.27, 0.50, 0.55)), (0.40, L(0.42, 0.69, 0.72)), (0.72, L(0.58, 0.82, 0.82)), (0.92, L(0.78, 0.91, 0.89)),
        (1.0, L(0.89, 0.96, 0.94))]
EDGE = (L(0.88, 0.96, 0.95), 0.012, 0.5)                   # pale line along every crystal edge
STONE, STONE_TOP = L(0.17, 0.17, 0.17), L(0.47, 0.45, 0.40)
ROCK_EDGE = (L(0.55, 0.53, 0.48), 0.014, 0.4)

# Rings of crystals, from the middle outwards: (number, distance of the roots from the middle, height of the roots,
# length from..to, radius from..to, lean in degrees from upright from..to, sides). They lean away from the middle.
# Rings of rocks: (number, distance, half size from..to, height from..to).
VARIANTS = {'': dict(seed=5,
    pillar=(1.86, 0.25),                                   # length and radius of the pillar in the middle
    crystals=[(4, 0.30, 0.24, (1.10, 1.50), (0.155, 0.195), (7, 13), 6),
              (7, 0.48, 0.16, (0.66, 1.00), (0.120, 0.150), (14, 23), 6),
              (8, 0.62, 0.08, (0.36, 0.54), (0.080, 0.105), (20, 32), 5),
              (5, 0.76, 0.03, (0.17, 0.25), (0.045, 0.060), (24, 44), 5)],
    rocks=[(1, 0.00, (0.50, 0.52), (0.42, 0.44)),
           (5, 0.38, (0.30, 0.34), (0.26, 0.34)),
           (7, 0.60, (0.22, 0.26), (0.14, 0.20)),
           (9, 0.76, (0.14, 0.17), (0.08, 0.13))])}

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for k, (n, dist, size, high) in enumerate(v['rocks']):
        t0 = rng.uniform(0, 2 * pi)
        for i in range(n):
            a = t0 + 2 * pi * (i + rng.uniform(-0.2, 0.2)) / n
            s = rng.uniform(*size)
            rock(m, (dist * cos(a), dist * sin(a)), (s * rng.uniform(0.9, 1.1), s * rng.uniform(0.9, 1.1), rng.uniform(*high)),
                 rock_paint(STONE, STONE_TOP, rng), rng, mat=ROCK, n=14, top=rng.uniform(0.5, 0.75), line=ROCK_EDGE)
    def grow(x, y, z, ln, r, deg, az, sides, cap):
        axis = lean(deg, az)
        base, ln = V((x, y, z)) - axis * SINK, ln + SINK      # the open root must end inside the rock
        crystal(m, base, axis, ln, r, crystal_paint(base, axis, ln, CYAN, lift=0.14, shade=0.26), rng, mat=CRYSTAL,
                sides=sides, root=0.74, tip=rng.uniform(0.22, 0.32), cap=cap, line=EDGE)
    ln, r = v['pillar']
    grow(0.0, 0.0, HEIGHT + 0.10 - ln, ln, r, 2.5, 200, 6, 0.22)   # the cut tip takes about 0.1 off
    for k, (n, dist, z, length, radius, deg, sides) in enumerate(v['crystals']):
        t0 = rng.uniform(0, 2 * pi)
        for i in range(n):
            a = t0 + 2 * pi * (i + rng.uniform(-0.22, 0.22)) / n
            d = dist * rng.uniform(0.9, 1.08)
            grow(d * cos(a), d * sin(a), z, rng.uniform(*length), rng.uniform(*radius), rng.uniform(*deg),
                 degrees(a) + rng.uniform(-22, 22), sides, rng.uniform(0.16, 0.34) if sides == 6 else 0.0)
    lo, hi = m.bounds()
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

run(__file__, 'crystal_pillar', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=1000, half=(RADIUS, RADIUS), height=HEIGHT, frame=(3.0, 0.6))
