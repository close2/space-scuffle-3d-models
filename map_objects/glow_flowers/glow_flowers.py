"""Glow flowers: a low bed of star flowers with glowing magenta petals over rosettes of dark teal leaves.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.15, radius 0.35, about 250 triangles, two
variants: `a` follows the sprite glow_flowers.png (seven flowers, one bud), `b` is a looser bed of five larger
flowers and four buds. A decoration that is turned to any direction, so the flowers go all round.
Petals, hearts and buds are the material `glow` (atlas colours, emissive); leaves and stems are `leaf`.
Petals and leaves are thin closed wedges of four faces, because the game draws single-sided.

Run: kit/mapobject.sh glow_flowers [a b]   (writes glow_flowers_<v>.glb, .blend, tex/atlas_<v>.png, overview[_b].jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import atan2

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/glow_flowers.png'
HEIGHT, RADIUS = 0.15, 0.35
LEAF, GLOW = 0, 1
MATERIALS = [dict(name='leaf', rough=0.8),
             dict(name='glow', rough=0.6, emit=0.3)]       # petals, hearts and buds glow in their atlas colours

# colours read off the sprite: heart end to tip
PETAL = [(0.0, L(0.30, 0.08, 0.32)), (0.45, L(0.52, 0.14, 0.43)), (1.0, L(0.78, 0.32, 0.62))]
PETAL_UNDER = [(0.0, L(0.24, 0.08, 0.28)), (1.0, L(0.50, 0.16, 0.42))]
HEART = [(0.0, L(0.80, 0.34, 0.86)), (1.0, L(1.0, 0.80, 1.0))]
BUD = [(0.0, L(0.34, 0.10, 0.34)), (1.0, L(0.72, 0.24, 0.60))]
GREEN = [(0.0, L(0.13, 0.15, 0.24)), (0.6, L(0.17, 0.27, 0.34)), (1.0, L(0.34, 0.22, 0.44))]   # violet leaf tips
GREEN_UNDER = [(0.0, L(0.07, 0.11, 0.16)), (1.0, L(0.14, 0.14, 0.24))]
PETAL_EDGE = (L(0.95, 0.55, 0.85), 0.006, 0.5)
LEAF_EDGE = (L(0.26, 0.40, 0.44), 0.006, 0.45)

# One variant: a seed, the flowers (x, y, length of a petal, height of the heart, petals, leaves) and the buds
# (x, y, height of the bud's middle). The leaves of a flower spread away from the middle of the bed.
VARIANTS = {
    'a': dict(seed=4, flowers=[
        (-0.01, 0.00, 0.150, 0.050, 5, 0), (-0.20, 0.05, 0.125, 0.038, 5, 2), (-0.05, 0.20, 0.120, 0.042, 5, 2),
        (0.14, 0.15, 0.128, 0.040, 5, 3), (0.21, -0.04, 0.120, 0.036, 5, 2), (0.07, -0.20, 0.130, 0.040, 5, 3),
        (-0.14, -0.15, 0.125, 0.036, 5, 2)],
        buds=[(-0.28, -0.07, 0.080)]),
    'b': dict(seed=9, flowers=[
        (0.04, 0.03, 0.155, 0.050, 5, 0), (-0.18, 0.10, 0.135, 0.042, 5, 3), (-0.10, -0.17, 0.140, 0.042, 5, 3),
        (0.16, -0.13, 0.130, 0.038, 5, 3), (0.14, 0.17, 0.125, 0.038, 5, 2)],
        buds=[(-0.28, -0.04, 0.080), (-0.05, 0.28, 0.075), (0.28, 0.02, 0.070), (0.03, -0.29, 0.070)]),
}
LIGHT = (-0.35, -0.5, 0.8)                                 # the painted light: upper front left

def along(a, b, keys, shade=0.3):
    """paint: the ramp `keys` from the point a (0) to the point b (1), brightened on faces turned to LIGHT."""
    a, d, lt = np.array(a), np.array(b) - np.array(a), np.array(V(LIGHT).normalized())
    def paint(P, n):
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        return ramp(keys, t) * (1 + shade * float(np.dot(np.array(n), lt)))
    return paint

def wedge(m, root, tip, top, under, mat, line, rng, wide=(0.30, 0.36)):
    """A pointed leaf or petal from `root` to `tip`, widest before the middle: a thin closed wedge of four faces.
    The two upper faces meet in a ridge along the midrib, so the halves take different tones; the two lower faces
    meet across it. `wide` is the half width as a part of the length. 4 triangles."""
    d = tip - root
    w = d.cross(V((0, 0, 1))).normalized()
    u = w.cross(d).normalized()
    hw = d.length * rng.uniform(*wide)
    mid = root + d * 0.42 - u * (hw * 0.28)
    a, b = mid + w * hw, mid - w * hw
    m.part((root + tip + a + b) / 4)
    m.face((root, tip, a), top, mat, line)
    m.face((root, b, tip), top, mat, line)
    m.face((a, b, root), under, mat)
    m.face((a, tip, b), under, mat)

def spike(m, base, tip, r, paint, mat, rng):
    """A stem: three faces from a triangle of radius r around `base` (open, at the foot) to the point `tip`. 3 triangles."""
    base, tip = V(base), V(tip)
    t0 = rng.uniform(0, 2 * pi)
    ring = [base + V((r * cos(t0 + 2 * pi * i / 3), r * sin(t0 + 2 * pi * i / 3), 0)) for i in range(3)]
    m.part((base + tip) / 2)
    for i in range(3):
        m.face((ring[i], ring[(i + 1) % 3], tip), paint, mat)

def keep_in(p, reach):
    """Pulls a point back to `reach` from the middle of the object."""
    d = sqrt(p.x * p.x + p.y * p.y)
    return p if d <= reach else V((p.x * reach / d, p.y * reach / d, p.z))

def flower(m, x, y, r, zc, petals, leaves, rng):
    """One flower: a stem from the foot, `leaves` leaves that spread just over the ground, away from the middle of
    the bed, `petals` petals of the length r around a glowing point, every second one steeper.
    6 + 4 * leaves + 4 * petals triangles."""
    heart = V((x, y, zc))
    spike(m, (x, y, FOOT), heart + V((0, 0, 0.01)), 0.016, flat(GREEN[0][1]), LEAF, rng)
    away = atan2(y, x)
    for i in range(leaves):
        a = away + (i - (leaves - 1) / 2) * rng.uniform(0.75, 1.0) + rng.uniform(-0.15, 0.15)
        root = V((x, y, 0.012))
        tip = keep_in(root + V((cos(a), sin(a), 0)) * (r * rng.uniform(1.4, 1.7)) + V((0, 0, rng.uniform(0.02, 0.05))), RADIUS - 0.005)
        wedge(m, root, tip, along(root, tip, GREEN), along(root, tip, GREEN_UNDER), LEAF, LEAF_EDGE, rng)
    t0 = rng.uniform(0, 2 * pi)
    for i in range(petals):
        a = t0 + 2 * pi * (i + rng.uniform(-0.1, 0.1)) / petals
        el = radians(rng.uniform(40, 48) if i % 2 == 0 else rng.uniform(10, 20))
        tip = keep_in(heart + V((cos(a) * cos(el), sin(a) * cos(el), sin(el))) * (r * (0.9 if i % 2 == 0 else 1.0)), RADIUS - 0.005)
        wedge(m, heart, tip, along(heart, tip, PETAL), along(heart, tip, PETAL_UNDER), GLOW, PETAL_EDGE, rng, wide=(0.36, 0.42))
    top = heart + V((0, 0, 0.36 * r))
    spike(m, heart - V((0, 0, 0.005)), top, 0.17 * r, along(heart, top, HEART, shade=0.15), GLOW, rng)

def bud(m, x, y, z, rng):
    """A closed bud on a stem: a spike from the foot and a three-sided spindle. 9 triangles."""
    off = V((rng.uniform(-0.02, 0.02), rng.uniform(-0.02, 0.02), 0))
    mid = V((x, y, z)) + off
    spike(m, (x, y, FOOT), mid, 0.011, along((x, y, 0.0), mid, GREEN), LEAF, rng)
    lo, hi = mid - V((0, 0, 0.022)), keep_in(mid + off * 0.6 + V((0, 0, 0.05)), RADIUS - 0.005)
    t0, r = rng.uniform(0, 2 * pi), 0.032
    ring = [mid + V((r * cos(t0 + 2 * pi * i / 3), r * sin(t0 + 2 * pi * i / 3), 0)) for i in range(3)]
    m.part(mid)
    for i in range(3):
        m.face((ring[i], ring[(i + 1) % 3], hi), along(lo, hi, BUD), GLOW, PETAL_EDGE)
        m.face((ring[i], ring[(i + 1) % 3], lo), along(lo, hi, BUD), GLOW)

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for f in v['flowers']:
        flower(m, *f, rng)
    for b in v['buds']:
        bud(m, *b, rng)
    top = m.bounds()[1].z                                   # the highest point is HEIGHT
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f' % (reach, RADIUS, m.bounds()[1].z), flush=True)
    return m

run(__file__, 'glow_flowers', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=250, half=(RADIUS, RADIUS), height=HEIGHT, frame=(0.95, 0.03))
