"""Grass tuft A: a tuft of tall thin teal blades, upright in the middle, arching over to all sides around it.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.45, radius 0.4, about 150 triangles, one
variant. A decoration that is turned to any direction, so the blades go all round. Sprite: grass_tuft_a.png.
Blades are solid: thin closed lance shapes (a point at the foot, widest near the middle, a point at the tip),
because the game draws single-sided. The upright ones are straight, the outer ones are bent at their widest place.

Run: kit/mapobject.sh grass_tuft_a     (writes grass_tuft_a.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/grass_tuft_a.png'
HEIGHT, RADIUS = 0.45, 0.4
MATERIALS = [dict(name='grass', rough=0.6)]

# colours read off the sprite: foot to tip of a blade
TEAL = [(0.0, L(0.08, 0.17, 0.28)), (0.45, L(0.10, 0.27, 0.36)), (0.75, L(0.17, 0.50, 0.52)), (1.0, L(0.40, 0.84, 0.76))]
UNDER = [(0.0, L(0.07, 0.14, 0.24)), (1.0, L(0.11, 0.32, 0.36))]
EDGE = (L(0.40, 0.78, 0.72), 0.005, 0.45)
LIGHT = (-0.35, -0.5, 0.8)                                 # the painted light: upper front left

# The variant: a seed, the upright blades (number, lean in degrees from..to, length from..to) and the bent ones
# (number, lean of the lower part from..to, further lean of the upper part from..to, length from..to).
VARIANTS = {'': dict(seed=7, straight=(22, (2, 34), (0.28, 0.47)), bent=(10, (10, 30), (30, 50), (0.40, 0.52)))}

def along(a, b, keys, shade=0.3):
    """paint: the ramp `keys` from the height of a (0) to the height of b (1) along a to b, brightened on faces
    turned to LIGHT."""
    a, d, lt = np.array(a), np.array(b) - np.array(a), np.array(V(LIGHT).normalized())
    def paint(P, n):
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        return ramp(keys, t) * (1 + shade * float(np.dot(np.array(n), lt)))
    return paint

def blade(m, root, tip, hw, rng):
    """A straight blade from `root` to `tip` with the half width hw: a thin closed wedge of four faces, the two that
    are turned up meet in a ridge along the blade. 4 triangles."""
    d = tip - root
    w = d.cross(V((0, 0, 1)))
    w = w.normalized() if w.length > 1e-4 else V((cos(rng.uniform(0, pi)), sin(rng.uniform(0, pi)), 0)).normalized()
    u = w.cross(d).normalized()
    mid = root + d * 0.45 - u * (hw * 0.4)
    a, b = mid + w * hw, mid - w * hw
    top, under = along(root, tip, TEAL), along(root, tip, UNDER)
    m.part((root + tip + a + b) / 4)
    m.face((root, tip, a), top, 0, EDGE)
    m.face((root, b, tip), top, 0, EDGE)
    m.face((a, b, root), under, 0)
    m.face((a, tip, b), under, 0)

def bent_blade(m, root, mid, tip, hw, rng):
    """A blade from `root` over `mid` to `tip`, bent at its widest place: two flat faces on the upper side, a keel of
    four faces below. Closed. 6 triangles."""
    d = tip - root
    w = d.cross(V((0, 0, 1))).normalized()
    u = w.cross(d).normalized()
    a, b, k = mid + w * hw, mid - w * hw, mid - u * (hw * 0.5)
    length = (mid - root).length + (tip - mid).length
    def paint(keys):                                       # the ramp follows the bend
        lo, hi = along(root, mid, keys), along(mid, tip, keys)
        f = (mid - root).length / length
        def p(P, n):
            past = (P - np.array(mid)) @ np.array(tip - mid) > 0
            t = np.where(past, f + (1 - f) * np.clip((P - np.array(mid)) @ np.array(tip - mid) / (tip - mid).length_squared, 0, 1),
                         f * np.clip((P - np.array(root)) @ np.array(mid - root) / (mid - root).length_squared, 0, 1))
            return ramp(keys, t) * (1 + 0.3 * float(np.dot(np.array(n), np.array(V(LIGHT).normalized()))))
        return p
    top, under = paint(TEAL), paint(UNDER)
    for end in (root, tip):                                # each half is convex: turn its faces away from its middle
        m.part((end + a + b + k) / 4)
        m.face((end, a, b), top, 0, EDGE)
        m.face((end, a, k), under, 0)
        m.face((end, k, b), under, 0)

def keep_in(p, reach):
    """Pulls a point back to `reach` from the middle of the object."""
    d = sqrt(p.x * p.x + p.y * p.y)
    return p if d <= reach else V((p.x * reach / d, p.y * reach / d, p.z))

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    n, deg, length = v['straight']
    t0 = rng.uniform(0, 2 * pi)
    for i in range(n):
        az = t0 + 2 * pi * (i * 0.382 + rng.uniform(-0.03, 0.03))          # golden angle: no two blades in a row
        root = V((0.07 * cos(az) * rng.uniform(0.2, 1), 0.07 * sin(az) * rng.uniform(0.2, 1), FOOT))
        ln = rng.uniform(*length)
        tip = root + lean(rng.uniform(*deg), degrees(az) + rng.uniform(-30, 30)) * (ln + 0.05)
        blade(m, root, tip, ln * rng.uniform(0.055, 0.075), rng)
    n, deg, more, length = v['bent']
    t0 = rng.uniform(0, 2 * pi)
    for i in range(n):
        az = t0 + 2 * pi * (i + rng.uniform(-0.25, 0.25)) / n
        root = V((0.08 * cos(az) * rng.uniform(0.5, 1), 0.08 * sin(az) * rng.uniform(0.5, 1), FOOT))
        ln, d1 = rng.uniform(*length), rng.uniform(*deg)
        mid = root + lean(d1, degrees(az) + rng.uniform(-12, 12)) * (ln * 0.62 + 0.05)
        tip = mid + lean(min(d1 + rng.uniform(*more), 112), degrees(az) + rng.uniform(-25, 25)) * (ln * 0.38)
        tip.z = max(tip.z, 0.04)
        bent_blade(m, root, mid, keep_in(tip, RADIUS - 0.005), ln * rng.uniform(0.045, 0.058), rng)
    top = m.bounds()[1].z                                                   # the highest point is HEIGHT
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f (scaled by %.3f)' % (reach, RADIUS, m.bounds()[1].z, HEIGHT / top), flush=True)
    return m

from math import degrees
run(__file__, 'grass_tuft_a', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=150, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.1, 0.16))
