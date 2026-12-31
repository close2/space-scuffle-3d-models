"""Mineral field: a low, wide cluster of sapphire crystals with pale ice-blue tips on chunks of dark basalt.

Request: docs/media/map-objects-3d.md of the game, section 2. 2.0 wide (X), 1.0 deep, about 1.0 high, about 1,500
triangles; it fills its two cells and never reaches beyond them. Variant `a` follows the sprite mineral_field_c1.png;
`b` to `d` follow c2 to c4, each with its own layout.

Run: kit/mapobject.sh mineral_field [a b c d]   (writes mineral_field_<v>.glb, .blend, tex/atlas_<v>.png, overview[_<v>].jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import atan2, degrees

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/map_entities/mineral_field_c%d.png'
ROCK, CRYSTAL = 0, 1
SINK = 0.08
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='crystal', rough=0.3, emit=0.2)]   # the crystals glow a little in their own colours

# colours read off the sprite: root to tip
BLUE = [(0.0, L(0.10, 0.15, 0.46)), (0.45, L(0.14, 0.27, 0.60)), (0.72, L(0.22, 0.42, 0.70)),
        (0.90, L(0.40, 0.63, 0.80)), (1.0, L(0.70, 0.87, 0.93))]
VIOLET = L(0.40, 0.25, 0.70)                               # lower body, on the facets turned from the light
EDGE = (L(0.80, 0.93, 0.97), 0.013, 0.6)                   # pale line along every crystal edge
BASALT, BASALT_TOP = L(0.11, 0.11, 0.13), L(0.40, 0.40, 0.44)
ROCK_EDGE = (L(0.46, 0.46, 0.50), 0.014, 0.5)

def T(x, y, z, tx, ty, tz, r):
    """A crystal given by its root and its tip (as read off the sprite), in the format of the lists below."""
    d = V((tx - x, ty - y, tz - z))
    # the cap cuts the point off, so the crystal is made a little longer than root to tip
    return (x, y, z, d.length * 1.07, r * 1.18, degrees(atan2(sqrt(d.x * d.x + d.y * d.y), d.z)), degrees(atan2(d.y, d.x)) % 360)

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
    # after c2: lopsided. One tall crystal left of the middle, a fat one lying out to the right, three separate boulders.
    'b': dict(seed=23, sprite=2, crystals=[
        T(-0.12, 0.05, 0.10, -0.22, 0.20, 0.99, 0.170), T(0.12, 0.08, 0.10, 0.26, 0.22, 0.56, 0.120),
        T(-0.35, 0.20, 0.10, -0.47, 0.32, 0.48, 0.085), T(-0.48, 0.10, 0.10, -0.86, 0.24, 0.66, 0.150),
        T(-0.55, -0.05, 0.08, -0.93, -0.02, 0.30, 0.095), T(-0.45, -0.10, 0.08, -0.72, -0.05, 0.48, 0.120),
        T(0.50, 0.00, 0.08, 0.88, 0.12, 0.58, 0.170), T(0.42, 0.15, 0.10, 0.60, 0.28, 0.52, 0.115),
        T(0.55, -0.15, 0.06, 0.90, -0.15, 0.32, 0.095), T(0.55, -0.28, 0.04, 0.86, -0.34, 0.22, 0.080),
        # front
        T(-0.24, -0.15, 0.08, -0.38, -0.12, 0.58, 0.130), T(0.22, -0.22, 0.05, 0.16, -0.22, 0.52, 0.120),
        T(0.40, -0.22, 0.05, 0.50, -0.25, 0.48, 0.125), T(-0.08, -0.10, 0.10, -0.10, -0.12, 0.42, 0.055),
        T(0.03, -0.08, 0.10, 0.04, -0.08, 0.44, 0.055), T(0.28, -0.30, 0.03, 0.30, -0.38, 0.22, 0.060),
        T(-0.32, -0.25, 0.05, -0.52, -0.33, 0.25, 0.085), T(-0.25, -0.30, 0.03, -0.33, -0.40, 0.18, 0.065),
        T(0.50, -0.32, 0.03, 0.66, -0.41, 0.14, 0.065),
        # behind
        T(-0.20, 0.28, 0.06, -0.30, 0.42, 0.38, 0.080), T(0.15, 0.28, 0.06, 0.20, 0.42, 0.36, 0.075),
        T(0.60, 0.26, 0.05, 0.76, 0.40, 0.30, 0.070), T(-0.65, 0.26, 0.05, -0.80, 0.38, 0.28, 0.070),
        T(-0.02, 0.22, 0.10, 0.04, 0.38, 0.70, 0.095),
        T(0.25, 0.15, 0.10, 0.44, 0.30, 0.62, 0.100), T(0.30, -0.10, 0.08, 0.62, -0.08, 0.50, 0.105),
        T(-0.50, -0.20, 0.05, -0.80, -0.25, 0.30, 0.085),
    ], rocks=[
        # under the crystals
        (-0.14, 0.08, 0.24, 0.22, 0.40), (0.16, 0.10, 0.22, 0.20, 0.32), (-0.50, 0.04, 0.22, 0.20, 0.30),
        (0.50, 0.04, 0.22, 0.20, 0.30), (-0.26, -0.18, 0.18, 0.14, 0.24), (0.30, -0.22, 0.22, 0.12, 0.20),
        # the boulders that show
        (-0.42, 0.14, 0.15, 0.14, 0.44), (-0.05, -0.33, 0.22, 0.14, 0.26), (0.36, -0.03, 0.15, 0.14, 0.38),
        (0.40, -0.41, 0.12, 0.07, 0.14), (-0.68, -0.30, 0.18, 0.12, 0.20), (-0.86, -0.12, 0.10, 0.11, 0.12),
        (0.76, -0.24, 0.13, 0.12, 0.14), (0.84, 0.06, 0.11, 0.13, 0.12),
        # behind
        (-0.60, 0.33, 0.20, 0.12, 0.20), (-0.18, 0.38, 0.22, 0.09, 0.18), (0.26, 0.37, 0.20, 0.10, 0.20),
        (0.64, 0.33, 0.18, 0.12, 0.16),
    ]),
    # after c3: a crown. Two tall crystals in a V, the others fanned out evenly to both sides, wide slabs in front.
    'c': dict(seed=37, sprite=3, crystals=[
        T(-0.24, 0.12, 0.10, -0.48, 0.33, 0.93, 0.160), T(0.20, 0.12, 0.10, 0.36, 0.32, 0.92, 0.160),
        T(-0.08, 0.28, 0.10, -0.12, 0.40, 0.56, 0.080), T(0.02, 0.28, 0.10, 0.05, 0.38, 0.44, 0.065),
        T(-0.55, 0.08, 0.10, -0.90, 0.20, 0.60, 0.140), T(0.52, 0.08, 0.10, 0.88, 0.24, 0.65, 0.145),
        T(-0.60, -0.05, 0.08, -0.93, -0.02, 0.34, 0.085), T(0.60, -0.05, 0.08, 0.93, -0.02, 0.33, 0.090),
        T(-0.42, -0.02, 0.10, -0.66, 0.00, 0.62, 0.110), T(0.34, -0.02, 0.10, 0.52, 0.00, 0.58, 0.115),
        # front fan
        T(-0.04, -0.08, 0.08, -0.06, -0.02, 0.83, 0.120), T(-0.22, -0.14, 0.08, -0.42, -0.12, 0.74, 0.120),
        T(0.08, -0.15, 0.08, 0.20, -0.15, 0.60, 0.110), T(-0.38, -0.20, 0.06, -0.66, -0.22, 0.50, 0.100),
        T(0.42, -0.20, 0.06, 0.70, -0.24, 0.47, 0.100), T(-0.04, -0.22, 0.05, -0.05, -0.28, 0.42, 0.070),
        T(-0.05, -0.34, 0.03, -0.05, -0.41, 0.22, 0.075), T(0.30, -0.18, 0.06, 0.40, -0.22, 0.40, 0.065),
        T(-0.50, -0.30, 0.03, -0.68, -0.38, 0.20, 0.065),
        # behind
        T(-0.25, 0.30, 0.06, -0.36, 0.43, 0.36, 0.075), T(0.22, 0.30, 0.06, 0.32, 0.43, 0.36, 0.075),
        T(-0.70, 0.22, 0.05, -0.86, 0.36, 0.28, 0.070), T(0.70, 0.22, 0.05, 0.86, 0.36, 0.28, 0.070),
    ], rocks=[
        # under the crystals
        (-0.22, 0.08, 0.24, 0.22, 0.36), (0.20, 0.08, 0.24, 0.22, 0.36), (-0.52, 0.00, 0.20, 0.20, 0.28),
        (0.50, 0.00, 0.20, 0.20, 0.28), (0.00, -0.14, 0.22, 0.16, 0.26), (0.00, 0.26, 0.20, 0.14, 0.26),
        # the slabs in front
        (-0.78, -0.28, 0.17, 0.15, 0.22), (-0.37, -0.38, 0.24, 0.10, 0.20), (0.28, -0.36, 0.26, 0.12, 0.22),
        (0.72, -0.33, 0.18, 0.13, 0.16), (-0.02, -0.44, 0.09, 0.045, 0.08),
        # the two that stand behind the fan
        (-0.60, 0.30, 0.17, 0.14, 0.34), (0.54, 0.32, 0.18, 0.13, 0.36),
        (-0.86, 0.08, 0.10, 0.13, 0.13), (0.87, 0.08, 0.10, 0.13, 0.13), (-0.26, 0.40, 0.18, 0.07, 0.17),
        (0.24, 0.40, 0.18, 0.07, 0.17),
    ]),
    # after c4: three clumps on a heap of rock, from the back left to the front; more rock shows than crystal.
    'd': dict(seed=41, sprite=4, crystals=[
        # left clump, at the back
        T(-0.62, 0.20, 0.12, -0.85, 0.34, 0.58, 0.120), T(-0.30, 0.25, 0.15, -0.28, 0.36, 0.88, 0.110),
        T(-0.48, 0.22, 0.15, -0.50, 0.30, 0.52, 0.070), T(-0.48, 0.12, 0.15, -0.50, 0.16, 0.56, 0.085),
        T(-0.62, 0.00, 0.10, -0.93, 0.02, 0.36, 0.100), T(-0.50, -0.02, 0.10, -0.68, 0.00, 0.42, 0.105),
        T(-0.12, 0.25, 0.15, -0.08, 0.33, 0.50, 0.060),
        # middle clump, in front
        T(0.02, -0.14, 0.08, -0.22, -0.10, 0.80, 0.150), T(0.10, 0.05, 0.10, 0.20, 0.20, 0.98, 0.130),
        T(0.14, -0.10, 0.08, 0.36, 0.00, 0.90, 0.150), T(0.20, -0.24, 0.05, 0.38, -0.26, 0.54, 0.125),
        T(0.10, -0.26, 0.05, 0.08, -0.30, 0.42, 0.075), T(-0.12, -0.20, 0.06, -0.36, -0.20, 0.46, 0.090),
        T(-0.12, -0.30, 0.04, -0.30, -0.40, 0.20, 0.070), T(0.25, -0.33, 0.03, 0.33, -0.43, 0.16, 0.070),
        # right clump
        T(0.58, -0.05, 0.08, 0.90, 0.05, 0.52, 0.135), T(0.50, 0.12, 0.12, 0.55, 0.20, 0.46, 0.090),
        T(0.62, -0.18, 0.05, 0.93, -0.20, 0.30, 0.085), T(0.58, -0.28, 0.04, 0.75, -0.36, 0.22, 0.080),
        # behind
        T(0.10, 0.26, 0.06, 0.16, 0.42, 0.34, 0.070), T(0.62, 0.22, 0.05, 0.76, 0.36, 0.30, 0.075),
        T(-0.70, 0.30, 0.05, -0.82, 0.42, 0.26, 0.060),
    ], rocks=[
        # the heap
        (-0.52, 0.14, 0.26, 0.22, 0.36), (-0.33, 0.04, 0.20, 0.18, 0.38), (0.10, -0.08, 0.26, 0.22, 0.30),
        (0.56, -0.02, 0.22, 0.20, 0.30), (-0.16, 0.24, 0.20, 0.16, 0.34), (0.45, 0.08, 0.15, 0.15, 0.40),
        (0.02, 0.30, 0.17, 0.14, 0.30),
        # chunks around it
        (-0.76, -0.15, 0.16, 0.14, 0.20), (-0.56, -0.29, 0.18, 0.13, 0.25), (-0.02, -0.41, 0.16, 0.07, 0.15),
        (0.50, -0.34, 0.18, 0.12, 0.21), (0.72, -0.43, 0.11, 0.05, 0.10), (-0.30, -0.36, 0.10, 0.08, 0.11),
        (0.84, 0.12, 0.12, 0.14, 0.15), (-0.86, 0.12, 0.10, 0.12, 0.14), (0.34, 0.36, 0.20, 0.11, 0.22),
        (0.68, 0.34, 0.16, 0.11, 0.15), (-0.52, 0.39, 0.22, 0.08, 0.18),
    ]),
}

def slab(m, x, y, sx, sy, h, paint, rng, mat=0, line=None):
    """An angular block of basalt on the ground: the hull of a foot polygon of 4 to 6 corners at FOOT (half sizes
    sx, sy, turned by a random angle), a waist of the same size at about half the height (steep walls below it) and
    a smaller top polygon that lies in one tilted plane, off centre, so the top is a single flat face with a bevel
    around it and no two blocks are alike. No underside. 20 to 34 triangles."""
    k, rot, t0 = rng.choice((4, 5, 5, 6)), radians(rng.uniform(-25, 25)), rng.uniform(0, 2 * pi)
    top, ox, oy = rng.uniform(0.55, 0.8), rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15)
    gx, gy = rng.uniform(-0.18, 0.18), rng.uniform(-0.18, 0.08)       # the top plane tilts, more often to the front
    pts = []
    waist = rng.uniform(0.4, 0.62)
    for i in range(k):
        th, r = t0 + 2 * pi * (i + rng.uniform(-0.25, 0.25)) / k, rng.uniform(0.82, 1.08)
        for z, f in ((FOOT, 1.0), (h * waist * rng.uniform(0.8, 1.2), rng.uniform(0.9, 1.04))):
            u, w = r * f * cos(th), r * f * sin(th)
            pts.append(V((x + sx * u * cos(rot) - sy * w * sin(rot), y + sx * u * sin(rot) + sy * w * cos(rot), z)))
    for ring in (1,):
        for i in range(k):
            th = t0 + rng.uniform(0.2, 0.8) * pi / k + 2 * pi * (i + rng.uniform(-0.25, 0.25)) / k
            r = top * rng.uniform(0.8, 1.12)
            u, w = r * cos(th) + ox, r * sin(th) + oy
            z = h * (1 + gx * u + gy * w)
            pts.append(V((x + sx * u * cos(rot) - sy * w * sin(rot), y + sx * u * sin(rot) + sy * w * cos(rot), z)))
    bm = bmesh.new()
    for p in pts:
        bm.verts.new(p)
    bmesh.ops.convex_hull(bm, input=bm.verts[:])
    bmesh.ops.dissolve_limit(bm, angle_limit=radians(4), verts=bm.verts[:], edges=bm.edges[:])
    m.part((x, y, FOOT + 0.02))
    for f in bm.faces:
        if not all(v.co.z < FOOT + 1e-5 for v in f.verts):
            m.face([v.co.copy() for v in f.verts], paint, mat, line)
    bm.free()

def gem_paint(base, axis, length, violet, light=(-0.35, -0.5, 0.8), shade=0.36, lift=0.22):
    """The kit's crystal_paint (ramp BLUE from root to tip, facets towards the painted light lifted along it), with
    VIOLET mixed into the lower body of the facets turned from the light; `violet` 0..1 is its strength."""
    b, a, lt = np.array(base), np.array(V(axis).normalized()), np.array(V(light).normalized())
    def paint(P, n):
        t = np.clip((P - b) @ a / length, 0, 1)
        s = float(np.dot(np.array(n), lt))
        c = ramp(BLUE, np.clip(t + lift * s, 0, 1)) * (0.94 + shade * s)
        w = violet * min(1.0, max(0.0, 0.9 - 1.1 * s)) * (1 - smooth(0.3, 0.8, t))
        return c * (1 - w[:, None]) + np.array(VIOLET)[None, :] * (w * (1 + 0.5 * shade * s))[:, None]
    return paint

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    for x, y, sx, sy, h in v['rocks']:
        f = rng.uniform(0.8, 1.15)                              # no two chunks of one size
        slab(m, x, y, sx * f, sy * f, h * rng.uniform(0.85, 1.15), rock_paint(BASALT, BASALT_TOP, rng), rng, mat=ROCK, line=ROCK_EDGE)
    for x, y, z, ln, r, deg, az in v['crystals']:
        axis = lean(deg, az + rng.uniform(-6, 6))
        base, ln = V((x, y, z)) - axis * SINK, ln + SINK      # the open root must end inside the rock
        crystal(m, base, axis, ln, r, gem_paint(base, axis, ln, rng.uniform(0.6, 1.0)), rng, mat=CRYSTAL,
                root=0.6, tip=rng.uniform(0.32, 0.44), cap=rng.uniform(0.15, 0.32), line=EDGE)
    print('MAP fit factors x, y: %.3f %.3f' % m.fit(1.0, 0.5), flush=True)
    return m

run(__file__, 'mineral_field', VARIANTS, build, lambda key: REF % VARIANTS[key]['sprite'], MATERIALS,
    tris=1500, half=(1.0, 0.5), height=1.0, frame=(2.3, 0.25))
