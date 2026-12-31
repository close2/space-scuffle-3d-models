"""Dry shrub: a low, wide tangle of gnarled grey-brown twigs with thorns, spreading from a knot of wood.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.35, radius 0.5, about 300 triangles, one
variant. A decoration that is turned to any direction, so the branches go all round. Sprite: shrub_dry.png.
Twigs are solid: three-sided limbs that taper to a point, with three-sided spikes as side twigs and thorns.

Run: kit/mapobject.sh shrub_dry     (writes shrub_dry.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/shrub_dry.png'
HEIGHT, RADIUS = 0.35, 0.5
MATERIALS = [dict(name='wood', rough=0.9)]

# colours read off the sprite: faces turned from the light, sides, faces turned to the light
SHADE, WOOD, PALE = L(0.11, 0.08, 0.065), L(0.29, 0.24, 0.21), L(0.74, 0.64, 0.53)
LIGHT = (-0.35, -0.5, 0.8)                                 # the painted light: upper front left

# The variant: a seed, the number of long branches that spread over the ground and of short ones that stand in the
# middle, and the radii of a long branch at its three joints.
VARIANTS = {'': dict(seed=6, long=7, short=4, radii=(0.045, 0.034, 0.023))}

def bark(rng):
    """paint: SHADE to WOOD to PALE by how far the face is turned to LIGHT, darker near the ground and the middle
    of the shrub; every limb gets a slightly different tone."""
    lt, tone = np.array(V(LIGHT).normalized()), rng.uniform(0.82, 1.12)
    def paint(P, n):
        s = float(np.dot(np.array(n), lt))
        c = ramp([(0.0, SHADE), (0.5, WOOD), (1.0, PALE)], np.full(len(P), np.clip(0.16 + 0.74 * s, 0, 1)))
        return c * tone * (0.62 + 0.38 * smooth(0.0, 0.24, P[:, 2] + 0.25 * np.hypot(P[:, 0], P[:, 1])))[:, None]
    return paint

def ring(p, d, r, turn):
    """Three points around p, across the direction d, at the distance r."""
    d = V(d).normalized()
    e1 = d.cross(V((0, 0, 1)))
    e1 = e1.normalized() if e1.length > 0.05 else V((1, 0, 0))
    e2 = d.cross(e1)
    return [p + (e1 * cos(turn + 2 * pi * k / 3) + e2 * sin(turn + 2 * pi * k / 3)) * r for k in range(3)]

def limb(m, pts, radii, paint, mat, rng, cap=False):
    """A solid twig along the points `pts`: a three-sided tube with the radius radii[i] at pts[i] that ends in the
    last point. The root is open and must lie inside another part, or is closed with `cap` (one triangle more).
    6 triangles a joint, 3 for the tip."""
    pts = [V(p) for p in pts]
    turn = rng.uniform(0, 2 * pi)
    rings = [ring(pts[i], pts[i + 1] - pts[max(i - 1, 0)], radii[i], turn) for i in range(len(pts) - 1)]
    for i in range(len(rings) - 1):
        a, b = rings[i], rings[i + 1]
        m.part((pts[i] + pts[i + 1]) / 2)
        for k in range(3):
            j = (k + 1) % 3
            m.face((a[k], a[j], b[j]), paint, mat)
            m.face((a[k], b[j], b[k]), paint, mat)
    if cap:
        m.part((pts[0] + pts[1]) / 2)
        m.face(rings[0], paint, mat)
    a = rings[-1]
    m.part((pts[-2] * 2 + pts[-1]) / 3)
    for k in range(3):
        m.face((a[k], a[(k + 1) % 3], pts[-1]), paint, mat)

def at(dist, az, z):
    return V((dist * cos(az), dist * sin(az), z))

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    rock(m, (0.0, 0.0), (0.085, 0.085, 0.13), bark(rng), rng, n=10, top=0.6)       # the knot the branches leave
    r0, r1, r2 = v['radii']
    t0 = rng.uniform(0, 2 * pi)
    for i in range(v['long']):
        a = t0 + 2 * pi * (i + rng.uniform(-0.18, 0.18)) / v['long']
        bend = rng.choice((-1, 1)) * rng.uniform(0.15, 0.30)
        p0 = at(0.03, a, 0.03)
        p1 = at(rng.uniform(0.17, 0.21), a + bend * 0.5, rng.uniform(0.09, 0.14))
        p2 = at(rng.uniform(0.31, 0.36), a + bend * 0.2, rng.uniform(0.13, 0.20))
        p3 = at(rng.uniform(0.44, 0.49), a - bend * 0.5, rng.uniform(0.24, 0.34))
        paint = bark(rng)
        limb(m, (p0, p1, p2, p3), (r0, r1, r2), paint, 0, rng)
        # the branch forks at its second joint: a bent twig to the other side
        az = a + (1.0 if bend > 0 else -1.0) * rng.uniform(0.55, 0.8)
        d = V((cos(az), sin(az), 0.25)).normalized()
        q1 = p2 + d * rng.uniform(0.08, 0.10)
        q2 = q1 + V((cos(az - bend * 2), sin(az - bend * 2), rng.uniform(0.6, 1.0))).normalized() * rng.uniform(0.09, 0.12)
        limb(m, (p2 - d * 0.008, q1, q2), (r2 * 0.95, r2 * 0.7), paint, 0, rng, cap=True)
        # thorns: a long one at the first joint, to the outside of the bend, and one that stands on the last stretch
        az = a - (1.0 if bend > 0 else -1.0) * rng.uniform(0.8, 1.2)
        d = V((cos(az) * 0.8, sin(az) * 0.8, rng.uniform(0.4, 0.8))).normalized()
        limb(m, (p1 - d * 0.01, p1 + d * rng.uniform(0.13, 0.17)), (r1 * 0.7,), paint, 0, rng, cap=True)
        q = p2 * 0.45 + p3 * 0.55
        d = V((rng.uniform(-0.4, 0.4), rng.uniform(-0.4, 0.4), 1.0)).normalized()
        limb(m, (q - d * 0.006, q + d * rng.uniform(0.08, 0.10)), (0.016,), paint, 0, rng, cap=True)
    t0 = rng.uniform(0, 2 * pi)
    for i in range(v['short']):
        a = t0 + 2 * pi * (i + rng.uniform(-0.2, 0.2)) / v['short']
        p0, p1 = at(0.02, a, 0.05), at(rng.uniform(0.09, 0.12), a + rng.uniform(-0.4, 0.4), rng.uniform(0.17, 0.21))
        p2 = at(rng.uniform(0.17, 0.24), a + rng.uniform(-0.5, 0.5), rng.uniform(0.30, 0.36))
        paint = bark(rng)
        limb(m, (p0, p1, p2), (r1, r2), paint, 0, rng)
        az = a + rng.choice((-1, 1)) * rng.uniform(0.9, 1.4)
        d = V((cos(az), sin(az), rng.uniform(0.5, 0.9))).normalized()
        limb(m, (p1 - d * 0.01, p1 + d * rng.uniform(0.10, 0.13)), (r2 * 0.8,), paint, 0, rng, cap=True)
    # the highest point is HEIGHT, and nothing reaches beyond the radius
    top = m.bounds()[1].z
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
            d = sqrt(p.x * p.x + p.y * p.y)
            if d > RADIUS - 0.005:
                p.x, p.y = p.x * (RADIUS - 0.005) / d, p.y * (RADIUS - 0.005) / d
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f (scaled by %.3f)' % (reach, RADIUS, m.bounds()[1].z, HEIGHT / top), flush=True)
    return m

run(__file__, 'shrub_dry', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=300, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.3, 0.1))
