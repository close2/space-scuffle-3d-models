"""Teal shrub: a low round dome of broad teal leaves in rosettes, a tiny glowing bud in the middle of each.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.4, radius 0.5, about 400 triangles, one
variant. A decoration that is turned to any direction, so the rosettes go all round. Sprite: shrub_teal.png.
Leaves are thin closed wedges of four faces (a ridge along the midrib), because the game draws single-sided; a
dark solid dome behind them closes the gaps. The buds are the material `glow` (atlas colours, emissive).

Run: kit/mapobject.sh shrub_teal     (writes shrub_teal.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/shrub_teal.png'
HEIGHT, RADIUS = 0.4, 0.5
LEAF, GLOW = 0, 1
MATERIALS = [dict(name='leaf', rough=0.7),
             dict(name='glow', rough=0.5, emit=1.0)]       # the buds glow in their atlas colours

# colours read off the sprite: root to tip of a leaf
TEAL = [(0.0, L(0.06, 0.17, 0.22)), (0.5, L(0.14, 0.34, 0.37)), (1.0, L(0.38, 0.72, 0.64))]
TEAL_UNDER = [(0.0, L(0.06, 0.14, 0.18)), (1.0, L(0.13, 0.30, 0.32))]
LEAF_EDGE = (L(0.42, 0.74, 0.66), 0.008, 0.5)
INSIDE, INSIDE_TOP = L(0.08, 0.18, 0.22), L(0.13, 0.29, 0.32)
BUDS = (L(0.50, 0.96, 0.90), L(1.0, 0.84, 0.48))           # cyan and warm buds
LIGHT = (-0.35, -0.5, 0.8)                                 # the painted light: upper front left

# The variant: a seed, the half axes of the dome the rosettes sit on (across, up), the rings of rosettes (number,
# degrees above the horizon) and the leaves of a rosette (number, length from..to).
VARIANTS = {'': dict(seed=12, dome=(0.36, 0.26), rings=[(1, 90), (6, 52), (8, 16)], leaves=(5, (0.19, 0.235)))}

def along(a, b, keys, shade=0.3):
    """paint: the ramp `keys` from the point a (0) to the point b (1), brightened on faces turned to LIGHT."""
    a, d, lt = np.array(a), np.array(b) - np.array(a), np.array(V(LIGHT).normalized())
    def paint(P, n):
        t = np.clip((P - a) @ d / (d @ d), 0, 1)
        return ramp(keys, t) * (1 + shade * float(np.dot(np.array(n), lt)))
    return paint

def leaf(m, root, tip, up, rng):
    """A pointed leaf from `root` to `tip`, widest before the middle: a thin closed wedge of four faces. The two
    upper faces meet in a ridge along the midrib, so the halves take different tones; the two lower faces meet across
    the leaf. `up` is the side that shows. 4 triangles."""
    d = tip - root
    w = d.cross(up).normalized()
    u = w.cross(d).normalized()
    hw = d.length * rng.uniform(0.30, 0.37)
    mid = root + d * 0.42 - u * (hw * 0.28)
    a, b = mid + w * hw, mid - w * hw
    top, under = along(root, tip, TEAL), along(root, tip, TEAL_UNDER)
    m.part((root + tip + a + b) / 4)
    m.face((root, tip, a), top, LEAF, LEAF_EDGE)
    m.face((root, b, tip), top, LEAF, LEAF_EDGE)
    m.face((a, b, root), under, LEAF)
    m.face((a, tip, b), under, LEAF)

def bud(m, base, axis, length, r, colour, rng):
    """A closed glowing bud: a three-sided point on a triangle. 4 triangles."""
    a, e1, e2 = frame(axis)
    t0 = rng.uniform(0, 2 * pi)
    ring = [base + (e1 * cos(t0 + 2 * pi * k / 3) + e2 * sin(t0 + 2 * pi * k / 3)) * r for k in range(3)]
    tip = base + a * length
    paint = along(base, tip, [(0.0, tuple(c * 0.55 for c in colour)), (0.6, colour), (1.0, colour)], shade=0.1)
    m.part(base + a * (length * 0.3))
    m.face(ring, paint, GLOW)
    for k in range(3):
        m.face((ring[k], ring[(k + 1) % 3], tip), paint, GLOW)

def inside(m, a, c, rng):
    """The dark body behind the leaves: a faceted dome a little smaller than the dome of the rosettes. No underside."""
    pts = [V((0, 0, c * 0.90))]
    for z, r, k in ((FOOT, 0.80, 6), (c * 0.36, 0.84, 6), (c * 0.74, 0.54, 5)):
        t0 = rng.uniform(0, 2 * pi)
        pts += [V((a * r * cos(t0 + 2 * pi * i / k), a * r * sin(t0 + 2 * pi * i / k), z)) for i in range(k)]
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    m.part((0, 0, 0.02))
    paint = rock_paint(INSIDE, INSIDE_TOP, rng)
    for f in bm.faces:
        if not all(v.co.z < FOOT + 1e-5 for v in f.verts):
            m.face([v.co.copy() for v in f.verts], paint, LEAF)
    bm.free()

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    a, c = v['dome']
    inside(m, a, c, rng)
    count, length = v['leaves']
    for n, deg in v['rings']:
        t0 = rng.uniform(0, 2 * pi)
        for i in range(n):
            th, ph = t0 + 2 * pi * (i + rng.uniform(-0.15, 0.15)) / n, radians(deg + (rng.uniform(-6, 6) if n > 1 else 0))
            s = V((a * cos(ph) * cos(th), a * cos(ph) * sin(th), c * sin(ph)))
            nrm = V((cos(ph) * cos(th) / a, cos(ph) * sin(th) / a, sin(ph) / c)).normalized()
            _, e1, e2 = frame(nrm)
            root, k0 = s - nrm * 0.03, rng.uniform(0, 2 * pi)
            for k in range(count):
                al = k0 + 2 * pi * (k + rng.uniform(-0.15, 0.15)) / count
                tilt = radians(rng.uniform(10, 28))
                d = (e1 * cos(al) + e2 * sin(al)) * cos(tilt) + nrm * sin(tilt)
                tip = root + d * rng.uniform(*length)
                tip.z = max(tip.z, 0.015)                                   # no leaf dips into the ground
                r = sqrt(tip.x * tip.x + tip.y * tip.y)
                if r > RADIUS - 0.01:
                    tip.x, tip.y = tip.x * (RADIUS - 0.01) / r, tip.y * (RADIUS - 0.01) / r
                leaf(m, root, tip, nrm, rng)
            bud(m, s - nrm * 0.01, nrm + V((rng.uniform(-0.2, 0.2), rng.uniform(-0.2, 0.2), 0.15)), rng.uniform(0.075, 0.09), 0.022,
                BUDS[rng.random() < 0.4], rng)
    top = m.bounds()[1].z                                                   # the highest point is HEIGHT
    for f in m.faces:
        for p in f['pts']:
            if p.z > 0:
                p.z *= HEIGHT / top
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f (scaled by %.3f)' % (reach, RADIUS, m.bounds()[1].z, HEIGHT / top), flush=True)
    return m

run(__file__, 'shrub_teal', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=400, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.3, 0.12))
