"""Grass tuft B: a low mound of short curly olive grass with small pale flowers.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.3, radius 0.4, about 200 triangles, one
variant. A decoration that is turned to any direction, so the curls go all round. Sprite: grass_tuft_b.png.
Blades are solid: thin closed lance shapes bent over into a hook at their widest place, because the game draws
single-sided. The body is a solid mound with blades painted on it, out of which the hooks curl; the flowers are small closed
stars on cones that end in it.

Run: kit/mapobject.sh grass_tuft_b     (writes grass_tuft_b.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import degrees

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/grass_tuft_b.png'
HEIGHT, RADIUS = 0.3, 0.4
MATERIALS = [dict(name='grass', rough=0.7)]

# colours read off the sprite: foot to tip of a blade
OLIVE = [(0.0, L(0.24, 0.25, 0.11)), (0.5, L(0.39, 0.40, 0.18)), (1.0, L(0.72, 0.70, 0.40))]
UNDER = [(0.0, L(0.19, 0.20, 0.09)), (1.0, L(0.36, 0.37, 0.17))]
EDGE = (L(0.72, 0.70, 0.42), 0.005, 0.45)
INSIDE, INSIDE_TOP = L(0.21, 0.22, 0.10), L(0.34, 0.35, 0.16)
PETALS = (L(0.93, 0.86, 0.88), L(0.74, 0.68, 0.88))        # pale pink and lilac flowers
HEART = L(0.96, 0.76, 0.42)
LIGHT = (-0.35, -0.5, 0.8)                                 # the painted light: upper front left

# The variant: a seed, the half axes of the mound (across, up), the blades that curl out of it (number, lean of the
# hook against the stalk in degrees from..to, length of the hook from..to) and the number of flowers.
VARIANTS = {'': dict(seed=15, mound=(0.27, 0.19), blades=(22, (60, 105), (0.15, 0.20)), flowers=7)}

def along(a, b, keys, shade=0.3):
    """paint: the ramp `keys` from a (0) to b (1), brightened on faces turned to LIGHT."""
    a, d, lt = np.array(a), np.array(b) - np.array(a), np.array(V(LIGHT).normalized())
    def paint(P, n):
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        return ramp(keys, t) * (1 + shade * float(np.dot(np.array(n), lt)))
    return paint

def bent_blade(m, root, mid, tip, hw, rng):
    """A blade from `root` over `mid` to `tip`, bent about its width at its widest place: two flat faces on the
    outside of the bend, a keel of four faces inside it. The two halves meet in the plane that halves the bend, so
    the solid stays closed even for a hook. 6 triangles."""
    d1, d2 = (mid - root).normalized(), (tip - mid).normalized()
    w = d1.cross(d2)
    w = w.normalized() if w.length > 1e-3 else d1.cross(V((0, 0, 1))).normalized()
    inner = d2 - d1
    inner = inner.normalized() if inner.length > 1e-3 else w.cross(d1).normalized()
    a, b, k = mid + w * hw, mid - w * hw, mid + inner * (hw * 0.45)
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
    top, under = paint(OLIVE), paint(UNDER)
    for end in (root, tip):                                # each half is convex: turn its faces away from its middle
        m.part((end + a + b + k) / 4)
        m.face((end, a, b), top, 0, EDGE)
        m.face((end, a, k), under, 0)
        m.face((end, k, b), under, 0)

def keep_in(p, reach):
    """Pulls a point back to `reach` from the middle of the object."""
    d = sqrt(p.x * p.x + p.y * p.y)
    return p if d <= reach else V((p.x * reach / d, p.y * reach / d, p.z))

def flower(m, c, nrm, r, colour, rng):
    """A small flower over the mound: three pale petals around a warm middle at c, turned to nrm, on a short green
    cone that ends inside the mound. Closed above. 6 triangles."""
    nrm = V(nrm).normalized()
    _, e1, e2 = frame(nrm)
    t0 = rng.uniform(0, 2 * pi)
    ring = [c + (e1 * cos(t0 + 2 * pi * k / 3) + e2 * sin(t0 + 2 * pi * k / 3)) * r for k in range(3)]
    top, foot = c + nrm * (r * 0.4), c - nrm * 0.09
    c0 = np.array(c)
    def paint(P, n):
        t = smooth(0.2 * r, 0.55 * r, np.linalg.norm(P - c0, axis=1))
        return np.array(HEART)[None, :] * (1 - t)[:, None] + np.array(colour)[None, :] * t[:, None]
    m.part(c - nrm * 0.01)
    for k in range(3):
        m.face((ring[k], ring[(k + 1) % 3], top), paint, 0)
        m.face((ring[k], ring[(k + 1) % 3], foot), along(foot, c, UNDER), 0)

def mound(m, a, c, rng):
    """The body of the tuft: a faceted mound with blades of grass painted on it, light blades that lean and curl a
    little between dark gaps, darker towards the ground. No underside."""
    pts = [V((0, 0, c))]
    for z, r, k in ((FOOT, 1.0, 7), (c * 0.58, 0.80, 7)):
        t0 = rng.uniform(0, 2 * pi)
        pts += [V((a * r * cos(t0 + 2 * pi * i / k), a * r * sin(t0 + 2 * pi * i / k), z)) for i in range(k)]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    m.part((0, 0, 0.02))
    lt = np.array(V(LIGHT).normalized())
    def paint(P, n):
        az, h = np.arctan2(P[:, 1], P[:, 0]), np.clip(P[:, 2] / c, 0, 1)
        rr = np.hypot(P[:, 0], P[:, 1]) / a
        stripe = 0.5 + 0.5 * np.sin(az * 17 + 7 * h + 2.5 * np.sin(az * 4 + 9 * rr))
        col = ramp(OLIVE, 0.1 + 0.6 * h) * (0.62 + 0.38 * smooth(0.25, 0.6, stripe))[:, None]
        return col * (1 + 0.25 * float(np.dot(np.array(n), lt)))
    for f in bm.faces:
        if not all(v.co.z < FOOT + 1e-5 for v in f.verts):
            m.face([v.co.copy() for v in f.verts], paint, 0)
    bm.free()

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    a, c = v['mound']
    mound(m, a, c, rng)
    n, more, length = v['blades']
    def on_mound(i, count, turn):
        """Point i of `count` on the mound, spread evenly from the top to the rim, and the way out of it there."""
        az = 2 * pi * (i * 0.382 + turn + rng.uniform(-0.04, 0.04))        # golden angle
        ph = radians(84 - 76 * sqrt((i + 0.5) / count))
        s = V((a * cos(ph) * cos(az), a * cos(ph) * sin(az), c * sin(ph)))
        return s, V((cos(ph) * cos(az) / a, cos(ph) * sin(az) / a, sin(ph) / c)).normalized(), az
    for i in range(n):
        s, nrm, az = on_mound(i, n, 0.0)
        out = (nrm + V((0, 0, 0.7))).normalized()                           # the stalks stand up more than the mound
        mid = s + out * rng.uniform(0.05, 0.08)                             # the widest place, just outside the mound
        steep = degrees(np.arccos(out.z))
        tip = mid + lean(steep + rng.uniform(*more), degrees(az) + rng.uniform(-55, 55)) * rng.uniform(*length)
        tip.z = max(tip.z, 0.03)
        bent_blade(m, s * 0.45, mid, keep_in(tip, RADIUS - 0.005), rng.uniform(0.034, 0.042), rng)
    for i in range(v['flowers']):
        s, nrm, az = on_mound(i, v['flowers'], 0.19)
        up = (nrm + V((0, 0, 0.8))).normalized()
        flower(m, s + up * 0.085, up, rng.uniform(0.036, 0.044), PETALS[rng.random() < 0.4], rng)
    top = m.bounds()[1].z                                                   # the highest point is HEIGHT
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f (scaled by %.3f)' % (reach, RADIUS, m.bounds()[1].z, HEIGHT / top), flush=True)
    return m

run(__file__, 'grass_tuft_b', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=200, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.1, 0.1))
