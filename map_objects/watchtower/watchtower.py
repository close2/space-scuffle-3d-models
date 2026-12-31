"""Watchtower: an ancient tapering obelisk of pale stone with dull bronze bands on a square stepped plinth, and a
clear crystal in a bronze cradle on top. After the sprite observation_tower_c1.png.

Request: docs/media/map-objects-3d.md of the game, section 2. Plinth 1.0 wide (the side of the square), 2.4 high,
at most 3,000 triangles. The file holds two nodes: `watchtower` (plinth, shaft, bands, cradle) and `crystal`, whose
origin lies on the vertical axis of the tower (at the floor of the cradle), so that the game can turn it.
Materials: `owner` is the stone and the crystal, painted in neutral light greys only, because the game multiplies
the colour of whoever holds the tower onto it; `bronze` keeps its own colour. Both show the one atlas.

The parts are written square to the axes ("local"); TURN then turns the whole tower about the vertical axis. With
45 degrees a corner points at the game camera, as in the sprite; 0 gives a tower square to the map cells.

Run: kit/mapobject.sh watchtower [nopic]    (writes watchtower.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *
from math import atan2

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/map_entities/observation_tower_c1.png'
OWNER, BRONZE = 0, 1
MATERIALS = [dict(name='owner', rough=0.65), dict(name='bronze', rough=0.5)]
TURN = 45.0            # degrees about +Z from the local axes to the file's
HEIGHT = 2.40
CRYSTAL_ORIGIN = (0.0, 0.0, 1.66)   # on the axis, at the floor of the cradle
Z0, Z1 = 0.14, 1.62    # the shaft: from inside the plinth to the cradle

_c, _s = cos(radians(TURN)), sin(radians(TURN))
RZ = np.array([[_c, -_s, 0.0], [_s, _c, 0.0], [0.0, 0.0, 1.0]])      # file = RZ @ local
_l = np.array((-0.35, -0.5, 0.8))
LIGHT = RZ.T @ (_l / np.linalg.norm(_l))                              # the painted light, in local axes

def hs(z):
    """Half width of the shaft at height z: 0.242 at the plinth, 0.155 under the cradle."""
    return 0.242 - (z - Z0) * (0.087 / (Z1 - Z0))

# ------------------------------------------------------------------ paint (all in local axes)
def shade(n):
    return float(np.dot(np.array(n), LIGHT))

def noise(P, seed):
    """Smooth pattern in about -1..1 from a few sine products; the same seed gives the same pattern."""
    r, out = random.Random(seed), 0.0
    for amp, fr in ((0.5, 5.0), (0.3, 12.0), (0.2, 27.0)):
        d = np.array([r.uniform(-1, 1) for _ in range(3)]); e = np.array([r.uniform(-1, 1) for _ in range(3)])
        out = out + amp * np.sin(P @ d * fr + r.uniform(0, 6.3)) * np.sin(P @ e * fr + r.uniform(0, 6.3)) * 1.6
    return np.clip(out, -1, 1)

def face_uz(P, n):
    """Coordinates on a face: u runs level along it (metres), z is the height. A level face gives x and y."""
    t = np.array([-n[1], n[0], 0.0])
    ln = np.linalg.norm(t)
    return (P[:, 0], P[:, 1]) if ln < 1e-6 else (P @ (t / ln), P[:, 2])

def seg_dist(u, z, a, b):
    q, a, b = np.stack([u, z], axis=1), np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(q - (a + t[:, None] * ab), axis=1)

def grey(v):
    """N values in sRGB 0..1 -> N x 3 linear, strictly neutral: the owner's tint is multiplied onto this."""
    return np.repeat((np.clip(v, 0.30, 1.0) ** 2.2)[:, None], 3, axis=1)

def stone_tone(P, n, seed):
    s = shade(n)
    return 0.72 + (0.11 if s > 0 else 0.17) * s + 0.05 * noise(P, seed) + 0.018 * noise(P * 6.0, seed + 1)

OCCL = [0.29, 0.52, 0.67, 1.13, 1.28, 1.49]            # painted shadow where bronze meets stone

def _blocks(key):
    """The big irregular blocks of one face of the shaft (key: its direction in steps of 45 degrees): the points
    the blocks grow from, a tone for each, and a few cracks as lines of (u, z)."""
    r, S, T, cracks = random.Random(300 + key), [], [], []
    for i in range(7):
        zc = 0.12 + 0.26 * i
        one = key % 2 or r.random() < 0.45
        for u in ([r.uniform(-0.05, 0.05)] if one else [-0.11 + r.uniform(-0.05, 0.05), 0.11 + r.uniform(-0.05, 0.05)]):
            S.append((u, zc + r.uniform(-0.10, 0.10))); T.append(r.uniform(-0.09, 0.10))
    for _ in range(0 if key % 2 else 3):
        u, z = r.uniform(-0.15, 0.15), r.uniform(0.2, 1.4)
        line = [(u, z)]
        for _ in range(r.randint(2, 4)):
            u, z = u + r.uniform(-0.05, 0.05), z + r.uniform(0.03, 0.08)
            line.append((u, z))
        cracks.append(line)
    return np.array(S), np.array(T), cracks
BLOCKS = {key: _blocks(key) for key in range(8)}

def shaft_paint(P, n):
    u, z = face_uz(P, n)
    key = int(round(atan2(n[1], n[0]) / (pi / 4))) % 8
    S, T, cracks = BLOCKS[key]
    D = np.hypot(u[:, None] - S[None, :, 0], (z[:, None] - S[None, :, 1]) * 0.8)
    rows = np.arange(len(u))
    near = np.argmin(D, axis=1)
    d1 = D[rows, near]
    D[rows, near] = 1e9
    e = (D.min(axis=1) - d1) / 2                           # about the distance to the joint between two blocks
    v = stone_tone(P, n, 3) + T[near] + (0.05 if key % 2 else 0.0)      # the worn corners are paler
    v = v * (1 - 0.40 * (1 - smooth(0.002, 0.008, e))) + 0.04 * smooth(0.010, 0.016, e) * (1 - smooth(0.016, 0.032, e))
    for zl in OCCL:
        v = v - 0.10 * np.exp(-np.abs(z - zl) / 0.035)
    for line in cracks:
        for a, b in zip(line, line[1:]):
            v = v * (1 - 0.40 * (1 - smooth(0.002, 0.008, seg_dist(u, z, a, b))))
    return grey(v)

def slab_paint(seed, tone, crack=None):
    """One stone of the plinth: its own tone, darker towards the ground. crack = (x, y, angle): a wavy crack
    through that point, which runs over the top and down the sides."""
    def paint(P, n):
        v = stone_tone(P, n, seed) + tone
        if crack:
            x, y, a = P[:, 0] - crack[0], P[:, 1] - crack[1], crack[2]
            d = np.abs(x * cos(a) + y * sin(a) + 0.012 * np.sin((y * cos(a) - x * sin(a)) * 45.0 + seed) + 0.01 * np.sin(P[:, 2] * 60.0))
            v = v * (1 - 0.42 * (1 - smooth(0.003, 0.010, d)))
        return grey(v * (0.88 + 0.12 * smooth(FOOT, 0.12, P[:, 2])))
    return paint

def gem_paint(P, n):
    """The crystal: every facet a tone of its own between light grey and white, paler upward, with thin glints."""
    s = shade(n)
    h = sin(n[0] * 977.0 + n[1] * 613.0 + n[2] * 331.0) * 43758.5
    j = (h - np.floor(h) - 0.5) * 0.34
    u, z = face_uz(P, n)
    v = 0.70 + 0.13 * s + j + 0.05 * smooth(1.63, HEIGHT, z)
    v = v + 0.10 * np.exp(-((((u + z) * 0.7) % 0.21 - 0.105) / 0.010) ** 2)
    return grey(np.clip(v, 0.48, 1.0))

BR_D, BR_M, BR_L = L(0.34, 0.23, 0.14), L(0.57, 0.41, 0.25), L(0.74, 0.57, 0.37)
BR_GROOVE, PATINA = np.array(L(0.27, 0.18, 0.11)), np.array(L(0.44, 0.55, 0.45))

def bronze_paint(seed, z0=0.0, z1=1.0, panel=False, patina=0.3):
    """Dull bronze with green in patches. panel draws, on each of the four broad faces of a band between the heights
    z0 and z1, the groove round a sunk panel and two short grooves inside it."""
    def paint(P, n):
        s = shade(n)
        c = ramp([(0.0, BR_D), (0.5, BR_M), (1.0, BR_L)], np.full(len(P), 0.5 + 0.5 * s)) * (1 + 0.09 * noise(P, seed))[:, None]
        g = smooth(0.12, 0.40, noise(P * 3.1, seed + 9)) * patina * 1.5
        c = c * (1 - g[:, None]) + PATINA[None, :] * (0.55 + 0.45 * max(s, 0)) * g[:, None]
        if panel and abs(n[2]) < 0.5 and int(round(atan2(n[1], n[0]) / (pi / 4))) % 2 == 0:
            u, z = face_uz(P, n)
            zm, hh = (z0 + z1) / 2, 0.27 * (z1 - z0)
            a, b = np.abs(u) - (hs(zm) - 0.035), np.abs(z - zm) - hh
            d = np.abs(np.maximum(a, b))                                                 # the outline of the panel
            d = np.minimum(d, np.where(b < 0, np.abs(np.abs(u) - 0.3 * hs(zm)), 1.0))    # two upright grooves in it
            k = 0.75 * (1 - smooth(0.004, 0.011, d))
            c = c * (1 - k[:, None]) + BR_GROOVE[None, :] * k[:, None]
            c = c * (1 + 0.10 * ((a < -0.011) & (b < -0.011) & (np.abs(u) > 0.3 * hs(zm))))[:, None]
        return c
    return paint

STONE_JOINT = (L(0.47, 0.47, 0.47), 0.011, 0.6)
GEM_EDGE = (L(1.0, 1.0, 1.0), 0.009, 0.65)
BRONZE_EDGE = (L(0.90, 0.76, 0.54), 0.008, 0.45)

# ------------------------------------------------------------------ parts (local axes)
def rot90(p, k):
    x, y, z = p
    for _ in range(k % 4):
        x, y = -y, x
    return V((x, y, z))

def octagon(h, ch, z):
    """Square of half width h at height z with its corners cut by ch = (front right, back right, back left, front left)."""
    c0, c1, c2, c3 = ch
    return [V((h - c0, -h, z)), V((h, -h + c0, z)), V((h, h - c1, z)), V((h - c1, h, z)),
            V((-h + c2, h, z)), V((-h, h - c2, z)), V((-h, -h + c3, z)), V((-h + c3, -h, z))]

def loft(m, rings, paint, mat, line=None, top=True, bottom=False, hole=False):
    """Side faces between rings of equally many corners (edges parallel from ring to ring, so every face is flat),
    and the top ring as a lid. bottom: also a lid below, for a part that overhangs. hole: the part is a collar
    round the shaft, and its lids are rims that end just inside the shaft (this saves the atlas the hidden middle)."""
    for a, b in zip(rings, rings[1:]):
        m.part(sum(a + b, V((0, 0, 0))) / (len(a) + len(b)))
        for i in range(len(a)):
            j = (i + 1) % len(a)
            m.face((a[i], a[j], b[j], b[i]), paint, mat, line)
    for use, a in ((top, rings[-1]), (bottom, rings[0])):
        if use and hole:
            b = octagon(hs(a[0].z) - 0.008, [0.045] * 4, a[0].z)
            for i in range(8):
                m.face((a[i], a[(i + 1) % 8], b[(i + 1) % 8], b[i]), paint, mat, line if a is rings[-1] else None)
        elif use:
            m.face(a, paint, mat, line if a is rings[-1] else None)

def block(m, x0, x1, y0, y1, z0, z1, paint, mat, bevel=0.014, skip=(), line=None):
    """A box with a bevelled top edge and no underside. skip: sides left out (0 front, 1 right, 2 back, 3 left)."""
    b = bevel
    m.part(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    low = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    A, B = [V((x, y, z0)) for x, y in low], [V((x, y, z1 - b)) for x, y in low]
    C = [V((x0 + b, y0 + b, z1)), V((x1 - b, y0 + b, z1)), V((x1 - b, y1 - b, z1)), V((x0 + b, y1 - b, z1))]
    for i in range(4):
        if i in skip:
            continue
        j = (i + 1) % 4
        m.face((A[i], A[j], B[j], B[i]), paint, mat, line)
        m.face((B[i], B[j], C[j], C[i]), paint, mat)
    m.face(C, paint, mat, line)

def step(m, rng, outer, inner, z0, z1, n, seed, dz=0.012):
    """One step of the plinth: a ring of flags between the half widths inner and outer, n to a side and of uneven
    length, laid like a pinwheel. Their inner sides lie under the next part and are left out (not at the corner
    stone, whose inner side meets the last stone of the neighbouring side). About every second flag is cracked."""
    for k in range(4):
        cuts = [-outer] + [-outer + (outer + inner) * (i + rng.uniform(-0.28, 0.28)) / n for i in range(1, n)] + [inner]
        for i in range(n):
            a, b = rot90((cuts[i], -outer, 0), k), rot90((cuts[i + 1], -inner, 0), k)
            crack = ((a.x + b.x) / 2 + rng.uniform(-0.04, 0.04), (a.y + b.y) / 2 + rng.uniform(-0.04, 0.04), rng.uniform(0, pi))
            block(m, min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z0, z1 + rng.uniform(-dz, dz),
                  slab_paint(seed + 10 * k + i, rng.uniform(-0.10, 0.09), crack if rng.random() < 0.5 else None), OWNER,
                  bevel=0.02, skip=((2 + k) % 4,) if i else (), line=STONE_JOINT)

def band(m, z0, z1, rim, seed):
    """A bronze band round the shaft: a body with a painted panel on each face between two thicker rims."""
    for a, b, out, body in ((z0, z0 + rim, 0.026, False), (z0 + rim, z1 - rim, 0.014, True), (z1 - rim, z1, 0.026, False)):
        loft(m, [octagon(hs(a) + out, [0.03] * 4, a), octagon(hs(b) + out, [0.03] * 4, b)],
             bronze_paint(seed, a, b, body), BRONZE, None if body else BRONZE_EDGE, not body, not body, hole=True)

def tab(m, k, paint, w=0.118, zt=1.50, zm=1.455, zb=1.36):
    """One tooth of the zig-zag collar: a pointed bronze tongue hanging from the cradle down one face of the shaft."""
    def at(x, z, lift):
        return rot90((x, -(hs(z) + lift), z), k)
    outline = [(-w, zt), (-w, zm), (0.0, zb), (w, zm), (w, zt)]
    front, back = [at(x, z, 0.018) for x, z in outline], [at(x, z, -0.004) for x, z in outline]
    m.part(sum(front + back, V((0, 0, 0))) / 10)
    m.face(front, paint, BRONZE, BRONZE_EDGE)
    for i in range(4):
        m.face((front[i], front[i + 1], back[i + 1], back[i]), paint, BRONZE)

CLAW_OUT = [(0.17, 1.54), (0.28, 1.66), (0.335, 1.80), (0.335, 1.98), (0.30, 2.04)]
CLAW_IN = [(0.15, 1.64), (0.235, 1.72), (0.265, 1.82), (0.265, 1.96), (0.25, 2.01)]
RING = (0.277, 0.314, 1.875, 1.94)     # inner and outer radius, lower and upper height

def claw(m, azimuth, paint, w=0.042):
    """One claw of the cradle: an upright bar that leaves the collar outward, clasps the ring from outside and ends
    in a hook bent toward the crystal. It lies in the upright plane at `azimuth` (degrees) and starts in the collar."""
    a = radians(azimuth)
    e, t = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0))
    def pt(rz, s):
        return e * rz[0] + t * s + V((0, 0, rz[1]))
    for i in range(4):
        o0, o1, i0, i1 = CLAW_OUT[i], CLAW_OUT[i + 1], CLAW_IN[i], CLAW_IN[i + 1]
        m.part((pt(o0, 0) + pt(o1, 0) + pt(i0, 0) + pt(i1, 0)) / 4)
        m.face((pt(o0, -w), pt(o0, w), pt(o1, w), pt(o1, -w)), paint, BRONZE, BRONZE_EDGE)
        m.face((pt(i0, -w), pt(i0, w), pt(i1, w), pt(i1, -w)), paint, BRONZE)
        for s in (-w, w):
            m.face((pt(o0, s), pt(o1, s), pt(i1, s), pt(i0, s)), paint, BRONZE, BRONZE_EDGE)
    m.face((pt(CLAW_OUT[4], -w), pt(CLAW_OUT[4], w), pt(CLAW_IN[4], w), pt(CLAW_IN[4], -w)), paint, BRONZE, BRONZE_EDGE)

def ring(m, paint, n=24):
    """The one level ring of the cradle, held by the claws."""
    r0, r1, z0, z1 = RING
    def pt(r, ang, z):
        return V((r * cos(ang), r * sin(ang), z))
    for i in range(n):
        a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n
        m.part(pt((r0 + r1) / 2, (a + b) / 2, (z0 + z1) / 2))
        m.face((pt(r1, a, z0), pt(r1, b, z0), pt(r1, b, z1), pt(r1, a, z1)), paint, BRONZE, BRONZE_EDGE)
        m.face((pt(r0, a, z0), pt(r0, b, z0), pt(r0, b, z1), pt(r0, a, z1)), paint, BRONZE)
        m.face((pt(r0, a, z1), pt(r0, b, z1), pt(r1, b, z1), pt(r1, a, z1)), paint, BRONZE, BRONZE_EDGE)
        m.face((pt(r0, a, z0), pt(r0, b, z0), pt(r1, b, z0), pt(r1, a, z0)), paint, BRONZE)

def gem(m, rng, sides=6):
    """The crystal, 0.38 wide and 0.77 high: a short point in the cradle, a girdle just above the ring, long
    leaning facets, two twisted rows of triangles and a sharp tip. Every facet is flat."""
    t0 = rng.uniform(0, 2 * pi)
    shape = [(t0 + 2 * pi * (i + rng.uniform(-0.10, 0.10)) / sides, rng.uniform(0.93, 1.06)) for i in range(sides)]
    def loop(r, z, twist=0.0):
        return [V((r * k * cos(th + twist), r * k * sin(th + twist), z)) for th, k in shape]
    foot, tip = V((0, 0, 1.63)), V((0.010, -0.006, HEIGHT))
    A, B, C = loop(0.12, 1.82), loop(0.19, 1.95), loop(0.155, 2.10)
    D, E = loop(0.105, 2.21, pi / sides), loop(0.052, 2.31, 2 * pi / sides)
    m.part((0, 0, 2.05))
    for i in range(sides):
        j = (i + 1) % sides
        m.face((foot, A[i], A[j]), gem_paint, OWNER, GEM_EDGE)
        m.face((A[i], A[j], B[j], B[i]), gem_paint, OWNER, GEM_EDGE)
        m.face((B[i], B[j], C[j], C[i]), gem_paint, OWNER, GEM_EDGE)
        for lo, hi in ((C, D), (D, E)):
            m.face((lo[i], lo[j], hi[i]), gem_paint, OWNER, GEM_EDGE)
            m.face((lo[j], hi[j], hi[i]), gem_paint, OWNER, GEM_EDGE)
        m.face((E[i], E[j], tip), gem_paint, OWNER, GEM_EDGE)

def build_body(rng):
    m = Model()
    step(m, rng, 0.50, 0.38, FOOT, 0.065, 3, 20)
    step(m, rng, 0.40, 0.26, 0.04, 0.16, 2, 60, 0.02)
    # the bronze foot of the shaft, with a block at every corner
    foot = bronze_paint(5, patina=0.5)
    loft(m, [octagon(0.278, [0.02] * 4, 0.12), octagon(0.271, [0.02] * 4, 0.25)], foot, BRONZE, BRONZE_EDGE, hole=True)
    loft(m, [octagon(0.260, [0.02] * 4, 0.245), octagon(0.254, [0.02] * 4, 0.28)], foot, BRONZE, BRONZE_EDGE, hole=True)
    for sx in (-1, 1):
        for sy in (-1, 1):
            block(m, sx * 0.25 - 0.06, sx * 0.25 + 0.06, sy * 0.25 - 0.06, sy * 0.25 + 0.06, 0.12, 0.275, foot, BRONZE, 0.02, line=BRONZE_EDGE)
    # the shaft: its corners are chipped differently at every ring
    zs = [0.12, 0.29, 0.41, 0.52, 0.67, 0.79, 0.91, 1.02, 1.13, 1.28, 1.39, 1.49, 1.64]
    loft(m, [octagon(hs(z), [rng.uniform(0.012, 0.05) for _ in range(4)], z) for z in zs], shaft_paint, OWNER, top=False)
    band(m, 0.53, 0.66, 0.03, 7)
    band(m, 1.14, 1.27, 0.03, 8)
    # the cradle: a collar with a zig-zag lower edge, six claws, one ring
    cradle = bronze_paint(11, patina=0.2)
    low = octagon(0.19, [0.07] * 4, 1.49)
    loft(m, [low, octagon(0.208, [0.078] * 4, 1.58), octagon(0.195, [0.072] * 4, 1.66)], cradle, BRONZE, BRONZE_EDGE)
    m.part((0, 0, 1.56))
    inner = octagon(hs(1.49) - 0.008, [0.045] * 4, 1.49)
    for i in range(8):
        m.face((low[i], low[(i + 1) % 8], inner[(i + 1) % 8], inner[i]), cradle, BRONZE)
    for k in range(4):
        tab(m, k, cradle)
    for k in range(6):
        claw(m, 60 * k - TURN, cradle)      # none straight in front of the game camera, as in the sprite
    ring(m, cradle)
    return m

def build_crystal(rng):
    m = Model()
    gem(m, rng)
    return m

# ------------------------------------------------------------------ two nodes, one atlas
def turned(m):
    """Turns a model from the local axes into the file's (TURN about +Z); its paints keep working in local axes."""
    for f in m.faces:
        nl = tuple(f['n'])
        f['pts'] = [V(RZ @ np.array(p)) for p in f['pts']]
        f['n'] = V(RZ @ np.array(nl))
        if f['paint'] is not None:
            f['paint'] = (lambda P, n, p=f['paint'], nl=nl: p(P @ RZ, nl))
    return m

def to_objects(parts, specs, atlas_path, R):
    """As mapkit.to_object, but for several nodes that share the one atlas and the materials.
    parts: [(Model, node name, origin)]; the mesh of a node is stored relative to its origin."""
    uvs, scale = paint_atlas([f for m, _, _ in parts for f in m.faces], R, atlas_path)
    mats = make_materials(specs, atlas_path)
    obs = []
    for m, name, origin in parts:
        o = V(origin)
        bm = bmesh.new()
        layer = bm.loops.layers.uv.new('UVMap')
        for f in m.faces:
            bf = bm.faces.new([bm.verts.new(p - o) for p in f['pts']])
            bf.material_index, bf.smooth = f['mat'], False
            for lp, uv in zip(bf.loops, uvs[id(f)]):
                lp[layer].uv = uv
        bmesh.ops.triangulate(bm, faces=bm.faces[:])
        bm.normal_update()
        me = bpy.data.meshes.new(name)
        bm.to_mesh(me)
        bm.free()
        for mt in mats[:max(f['mat'] for f in m.faces) + 1]:
            me.materials.append(mt)
        ob = bpy.data.objects.new(name, me)
        ob.location = o
        bpy.context.collection.objects.link(ob)
        obs.append(ob)
        print('MAP', name, 'scene triangles', len(me.polygons), 'faces turned outward', m.flipped, 'atlas', R, 'px at %.0f texels per metre' % scale, flush=True)
    return obs

def main():
    out = os.path.dirname(os.path.abspath(__file__))
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1
    clean()
    rng = random.Random(7)
    parts = [(turned(build_body(rng)), 'watchtower', (0, 0, 0)), (turned(build_crystal(rng)), 'crystal', CRYSTAL_ORIGIN)]
    obs = to_objects(parts, MATERIALS, os.path.join(out, 'tex', 'atlas.png'), 1024)
    glb = os.path.join(out, 'watchtower.glb')
    export_glb(obs, glb)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, 'watchtower.blend'))
    half = 0.5 * (abs(_c) + abs(_s)) + 0.002
    check_glb(glb, 3000, (half, half), HEIGHT)
    js, prims = read_glb(glb)
    for nd in js['nodes']:
        if 'mesh' in nd:
            me = js['meshes'][nd['mesh']]
            print('MAP NODE', nd['name'], 'translation', nd.get('translation', [0, 0, 0]), 'materials',
                  sorted({js['materials'][p['material']]['name'] for p in me['primitives']}),
                  'triangles', sum(len(p['I']) for p in prims if p['node'] == nd['name']), flush=True)
    if 'nopic' not in ARGS:
        tmp = os.path.expanduser('~/scratch/tmp/mapkit/watchtower')
        os.makedirs(tmp, exist_ok=True)
        overview(render_views(glb, tmp, 3.0, 1.12), REF, os.path.join(out, 'overview.jpg'), 'watchtower')

main()
