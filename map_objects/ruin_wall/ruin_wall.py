"""Ruin wall: a fragment of a grey concrete wall, 0.22 thick, with a broken window. A tall pillar with a metal
pilaster on its end stands on the left; from it run the sill wall, which ends on the right in a broken stump, and
the lintel, which is broken off half-way. A metal frame lines what is left of the opening, with gussets in its
corners, bent bars, and shards of glass; reinforcing bars and cables stick out of both broken ends.
Sprite: ruin_wall.png.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 1.8, radius 1.4, at most 1,000 triangles.
A decoration: the game turns it to any direction. The wall is a closed solid; its back carries the same frame,
plates, joints and stains as its front (with cracks of its own), and the broken edges are faces of their own.
Materials (all show the one atlas): `concrete`, `metal` (frame, pilaster, clamps, bars, and the glass), `cable`.

The parts are written with the wall along +X ("local": the front is -Y); TURN then turns the whole object about
the vertical axis, so that the game view shows it aslant as the sprite does.

Run: kit/mapobject.sh ruin_wall [nopic]   (writes ruin_wall.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/ruin_wall.png'
CONCRETE, METAL, CABLE = 0, 1, 2
MATERIALS = [dict(name='concrete', rough=0.9), dict(name='metal', rough=0.5), dict(name='cable', rough=0.6)]
HEIGHT, RADIUS = 1.80, 1.40
TURN = -24.0                             # degrees about +Z from the local axes to the file's
HT = 0.11                                # half the thickness of the wall
HF = 0.135                               # half the depth of the window frame, which stands proud on both sides
X0, XP, XS, X1 = -1.20, -0.58, 0.70, 1.10   # left end, pillar | opening, opening | stump, right end
Z_SILL, Z_HEAD, Z_TOP = 0.40, 1.42, 1.72

_c, _s = cos(radians(TURN)), sin(radians(TURN))
RZ = np.array([[_c, -_s, 0.0], [_s, _c, 0.0], [0.0, 0.0, 1.0]])      # file = RZ @ local
_l = np.array((-0.22, -0.30, 0.93))      # the painted light: from above, a little from the front left
LIGHT = RZ.T @ (_l / np.linalg.norm(_l))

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

def mix(c, col, k):
    return c * (1 - k[:, None]) + np.array(col)[None, :] * k[:, None]

def seg_dist(u, z, a, b):
    q, a, b = np.stack([u, z], axis=1), np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((q - a) @ ab) / max(ab @ ab, 1e-12), 0, 1)
    return np.linalg.norm(q - (a + t[:, None] * ab), axis=1)

def line_dist(u, z, pts):
    return np.min([seg_dist(u, z, a, b) for a, b in zip(pts, pts[1:])], axis=0)

CO = [(0.0, L(0.15, 0.14, 0.13)), (0.5, L(0.49, 0.47, 0.42)), (1.0, L(0.93, 0.89, 0.77))]
MT = [(0.0, L(0.11, 0.12, 0.14)), (0.5, L(0.30, 0.33, 0.36)), (1.0, L(0.60, 0.63, 0.67))]
RUST, COPPER = np.array(L(0.48, 0.28, 0.15)), np.array(L(0.95, 0.62, 0.36))
YELLOW, BLACK, ORANGE = L(0.80, 0.63, 0.17), L(0.14, 0.13, 0.13), L(0.80, 0.45, 0.16)
REBAR = L(0.36, 0.24, 0.17)
GROOVE = np.array(L(0.11, 0.10, 0.10))
CONCRETE_EDGE = (L(0.13, 0.12, 0.12), 0.026, 0.6)
METAL_EDGE = (L(0.09, 0.09, 0.10), 0.024, 0.65)
GLASS_EDGE = (L(0.93, 0.98, 1.0), 0.018, 0.75)

def concrete(P, n, seed=3, tone=0.0):
    """Grey concrete: mottled, with dark runs of dirt down the upright faces, darker towards the ground."""
    x, z = P[:, 0], P[:, 2]
    t = 0.51 + 0.38 * shade(n) + tone + 0.13 * noise(P * 0.6, seed) + 0.06 * noise(P * 2.0, seed + 3) + 0.035 * noise(P * 5.0, seed + 1)
    if abs(n[2]) < 0.5:
        runs = smooth(0.25, 0.8, np.sin(x * 23.0 + seed) * np.sin(x * 9.1 + 1.3 * seed) + 0.5 * noise(P * (3.0, 3.0, 0.5), seed + 2))
        t = t - 0.14 * runs
    return ramp(CO, np.clip(t, 0, 1)) * (0.62 + 0.38 * smooth(FOOT, 0.45, z))[:, None]

def metal(P, n, seed, rust=0.35, tone=0.0):
    t = np.clip(0.50 + 0.36 * shade(n) + tone + 0.07 * noise(P, seed), 0, 1)
    g = smooth(0.10, 0.50, noise(P * 2.7, seed + 5)) * rust
    return mix(ramp(MT, t), RUST * (0.65 + 0.35 * max(shade(n), 0.0)), g)

def metal_paint(seed, rust=0.35, tone=0.0, bolts=None):
    """Blue-grey metal with rust in patches. bolts = (axis, spacing): bolts along the middle of the part's upright
    faces, `spacing` apart along the local axis 0 (x) or 2 (z)."""
    def paint(P, n):
        c = metal(P, n, seed, rust, tone)
        if bolts and abs(n[2]) < 0.5:
            ax, sp = bolts
            t = np.array([-n[1], n[0], 0.0]); t /= np.linalg.norm(t)
            across = P @ t if ax == 2 else P[:, 2]
            across = across - (across.min() + across.max()) / 2
            d = np.hypot(across, (P[:, ax] + sp / 2) % sp - sp / 2)
            c = mix(c, GROOVE, 0.85 * (1 - smooth(0.018, 0.032, d)))
        return c
    return paint

def hazard(c, x, z, x0, x1, z0, z1, seed):
    """Paints a worn patch of yellow and black warning stripes into c."""
    k = (smooth(x0 - 0.01, x0 + 0.01, x) * (1 - smooth(x1 - 0.01, x1 + 0.01, x)) * smooth(z0 - 0.01, z0 + 0.01, z) * (1 - smooth(z1 - 0.01, z1 + 0.01, z)))
    P = np.stack([x, x * 0, z], axis=1)
    k = k * (0.92 - 0.5 * smooth(0.2, 0.7, noise(P * 2.0, seed)))
    stripe = (((x + z) * 8.0) % 1.0 < 0.5)[:, None]
    return mix(c, [0, 0, 0], k) + np.where(stripe, np.array(YELLOW)[None, :], np.array(BLACK)[None, :]) * k[:, None]

JOINTS = [[(-1.02, 0.60), (XP, 0.60)], [(-1.02, 1.26), (XP, 1.26)], [(-0.08, Z_HEAD), (-0.08, Z_TOP)], [(0.50, FOOT), (0.50, Z_SILL)],
          [(XP, FOOT), (XP, Z_SILL)], [(XP, Z_HEAD), (XP, Z_TOP + 0.05)]]
CRACKS = {True: [[(0.98, 0.80), (0.86, 0.58), (0.74, 0.44), (0.66, 0.20)], [(0.30, 1.50), (0.12, 1.57), (0.03, 1.72)],
                 [(-0.90, 1.76), (-0.85, 1.56), (-0.93, 1.40), (-0.88, 1.30)], [(-0.45, 0.05), (-0.38, 0.16)]],
          False: [[(1.04, 0.60), (0.90, 0.42), (0.92, 0.22), (0.80, 0.05)], [(0.34, 1.62), (0.16, 1.52), (0.08, 1.38)],
                  [(-0.66, 1.72), (-0.74, 1.52), (-0.68, 1.38)], [(0.05, 0.42), (0.14, 0.30), (0.10, 0.12)]]}
TOP_LINES = [[(-0.08, -HT), (-0.08, HT)], [(0.19, -HT), (0.11, 0.0), (0.15, HT)], [(-0.42, -HT), (-0.37, 0.01), (-0.30, 0.04)],
             [(-0.80, -HT), (-0.84, 0.02), (-0.78, HT)]]
PLATE = (-0.34, 0.38, 0.13, 0.32)        # the metal plate let into the sill wall: x from, to, z from, to

def wall_paint(P, n):
    """The concrete of the wall. Its two broad faces also carry joints, cracks (a set for each side), warning
    stripes beside the frame and on the stump, and a metal plate with a slot let into the sill wall."""
    c = concrete(P, n)
    x, z = P[:, 0], P[:, 2]
    if n[2] > 0.5:                                             # the tops: a joint and cracks across them
        d = np.min([line_dist(x, P[:, 1], j) for j in TOP_LINES], axis=0) + 0.005 * noise(P * 4.0, 33)
        return c * (1 - 0.65 * (1 - smooth(0.006, 0.024, d)))[:, None]
    if abs(n[1]) < 0.7:
        return c
    d = np.min([line_dist(x, z, j) for j in JOINTS], axis=0)
    c = c * (1 - 0.55 * (1 - smooth(0.008, 0.026, d)))[:, None]
    d = np.min([line_dist(x, z, j) for j in CRACKS[n[1] < 0]], axis=0) + 0.006 * noise(P * 4.0, 31)
    c = c * (1 - 0.72 * (1 - smooth(0.006, 0.022, d)))[:, None]
    c = hazard(c, x, z, -0.80, -0.66, 0.74, 1.12, 41)
    c = hazard(c, x, z, 0.76, 1.00, 0.24, 0.37, 43)
    x0, x1, z0, z1 = PLATE
    a, b = np.abs(x - (x0 + x1) / 2) - (x1 - x0) / 2, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2
    box = np.maximum(a, b)                                     # below 0 inside the plate
    plate = metal(P, n, 51, rust=0.45, tone=-0.04)
    slot = seg_dist(x, z, (x0 + 0.20, (z0 + z1) / 2 + 0.03), (x1 - 0.20, (z0 + z1) / 2 + 0.03))
    bolt = np.hypot(np.abs(x - (x0 + x1) / 2) - ((x1 - x0) / 2 - 0.05), np.abs(z - (z0 + z1) / 2) - ((z1 - z0) / 2 - 0.05))
    plate = mix(plate, GROOVE, np.maximum(0.9 * (1 - smooth(0.012, 0.028, slot)), 0.85 * (1 - smooth(0.014, 0.026, bolt))))
    c = np.where((box < 0)[:, None], plate, c)
    return mix(c, GROOVE, 0.8 * (1 - smooth(0.006, 0.022, np.abs(box))))

def break_paint(P, n):
    """A broken face: rougher, darker concrete with pale stones in it."""
    c = concrete(P, n, 9, -0.10 + 0.10 * noise(P * 3.0, 12))
    return mix(c, CO[2][1], 0.55 * smooth(0.55, 0.8, noise(P * 7.0, 14)))

def footing_paint(P, n):
    return concrete(P, n, 6, -0.07)

def glass_paint(P, n):
    """A shard of glass: pale blue-green with slanting glints."""
    g = np.exp(-((((P[:, 0] + P[:, 2]) * 0.7) % 0.16 - 0.08) / 0.016) ** 2)
    c = np.tile(np.array(L(0.50, 0.71, 0.76)) * (0.85 + 0.25 * shade(n)), (len(P), 1))
    return mix(c, L(0.88, 0.96, 0.97), 0.7 * g)

def cable_paint(col, end, tip=COPPER):
    """A cable or bar of one colour; the last centimetres before `end` show `tip`."""
    c0, e = np.array(col), np.array(end)
    def paint(P, n):
        c = np.tile(c0 * (0.78 + 0.34 * shade(n)), (len(P), 1))
        return mix(c, tip, 1 - smooth(0.04, 0.07, np.linalg.norm(P - e, axis=1)))
    return paint

# ------------------------------------------------------------------ parts (local axes)
def quad(m, a, b, c, d, paint, mat, line=None):
    """A quad that need not be flat, as two triangles."""
    m.face((a, b, c), paint, mat, line); m.face((a, c, d), paint, mat, line)

def box(m, x0, x1, y0, y1, z0, z1, paint, mat, line=None, skip='b', bevel=0.0):
    """A box. skip: letters of the faces left out (f front -y, k back +y, l left, r right, t top, b bottom).
    bevel slopes the upper edges of the front and the back."""
    m.part(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    zb = z1 - bevel
    P = lambda x, y, z: V((x, y, z))
    faces = dict(f=[P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, zb), P(x0, y0, zb)], k=[P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, zb), P(x0, y1, zb)],
                 l=[P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, zb)] + ([P(x0, y1 - bevel, z1), P(x0, y0 + bevel, z1)] if bevel else []) + [P(x0, y0, zb)],
                 r=[P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, zb)] + ([P(x1, y1 - bevel, z1), P(x1, y0 + bevel, z1)] if bevel else []) + [P(x1, y0, zb)],
                 t=[P(x0, y0 + bevel, z1), P(x1, y0 + bevel, z1), P(x1, y1 - bevel, z1), P(x0, y1 - bevel, z1)],
                 b=[P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)])
    for key, pts in faces.items():
        if key not in skip:
            m.face(pts, paint, mat, line)
    if bevel:
        if 'f' not in skip:
            m.face([P(x0, y0, zb), P(x1, y0, zb), P(x1, y0 + bevel, z1), P(x0, y0 + bevel, z1)], paint, mat)
        if 'k' not in skip:
            m.face([P(x0, y1, zb), P(x1, y1, zb), P(x1, y1 - bevel, z1), P(x0, y1 - bevel, z1)], paint, mat)

def piece(m, rng, prof, kinds, push=(0.03, 0.08)):
    """A piece of the wall: the outline `prof` [(x, z)...] through the whole thickness. kinds[i] says what the
    edge from corner i to corner i + 1 gets: '-' nothing (it lies against another piece), 'f' a flat face, 'b' a
    broken face in two rough strips that meet on a ragged line in the middle of the wall."""
    n = len(prof)
    cx, cz = sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n
    inner = [kinds[i - 1] == 'b' and kinds[i] == 'b' for i in range(n)]      # corners between two broken edges
    front = [V((x, -HT, z)) for x, z in prof]
    back = [V((x + (rng.uniform(-0.035, 0.035) if inner[i] else 0), HT, z + (rng.uniform(-0.035, 0.035) if inner[i] else 0)))
            for i, (x, z) in enumerate(prof)]
    mid = []
    for i in range(n):
        p = (front[i] + back[i]) / 2
        if inner[i]:
            d = V((p.x - cx, 0, p.z - cz)).normalized()
            p = p + d * rng.uniform(*push) + V((0, rng.uniform(-0.05, 0.05), 0))
        mid.append(p)
    m.part((cx, 0, cz))
    for tri in ears(prof):                                     # the outlines are not convex
        m.face([front[i] for i in tri], wall_paint, CONCRETE)
        m.face([back[i] for i in tri], wall_paint, CONCRETE)
    for i in range(n):
        j = (i + 1) % n
        out = V((prof[j][1] - prof[i][1], 0, prof[i][0] - prof[j][0])).normalized()     # outward of this edge
        m.part((front[i] + front[j] + back[i] + back[j]) / 4 - out * 0.2)
        if kinds[i] == 'f':
            m.face((front[i], front[j], back[j], back[i]), wall_paint, CONCRETE, CONCRETE_EDGE)
        elif kinds[i] == 'b':
            quad(m, front[i], front[j], mid[j], mid[i], break_paint, CONCRETE)
            quad(m, mid[i], mid[j], back[j], back[i], break_paint, CONCRETE)

def ears(poly):
    """Triangles (corner indices) of a simple polygon [(x, z)...] given counter-clockwise, by cutting ears."""
    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    idx, out = list(range(len(poly))), []
    while len(idx) > 3:
        for k in range(len(idx)):
            i, j, l = idx[k - 1], idx[k], idx[(k + 1) % len(idx)]
            a, b, c = poly[i], poly[j], poly[l]
            if cross(a, b, c) <= 1e-9:
                continue
            if any(cross(a, b, poly[q]) > 0 and cross(b, c, poly[q]) > 0 and cross(c, a, poly[q]) > 0 for q in idx if q not in (i, j, l)):
                continue
            out.append((i, j, l)); idx.pop(k)
            break
        else:
            raise ValueError('outline is not a simple counter-clockwise polygon')
    return out + [tuple(idx)]

def gusset(m, corner, dx, dz, paint, hy=HF - 0.02):
    """A three-cornered plate in a corner of the frame: legs dx and dz from `corner` (x, z), through the frame."""
    x, z = corner
    tri = [(x, z), (x + dx, z), (x, z + dz)]
    m.part((x + dx * 0.2, 0, z + dz * 0.2))
    for y in (-hy, hy):
        m.face([V((a, y, b)) for a, b in tri], paint, METAL, METAL_EDGE)
    m.face((V((x + dx, -hy, z)), V((x + dx, hy, z)), V((x, hy, z + dz)), V((x, -hy, z + dz))), paint, METAL, METAL_EDGE)

def shard(m, tri, hy=0.014):
    """A shard of glass standing in the plane of the window: corners (x, z), the first two on the frame."""
    cx, cz = sum(p[0] for p in tri) / 3, sum(p[1] for p in tri) / 3
    m.part((cx, 0, cz))
    f, b = [V((x, -hy, z)) for x, z in tri], [V((x, hy, z)) for x, z in tri]
    m.face(f, glass_paint, METAL, GLASS_EDGE)
    m.face(b, glass_paint, METAL, GLASS_EDGE)
    for i in (1, 2):                                           # the edge on the frame needs no face
        j = (i + 1) % 3
        m.face((f[i], f[j], b[j], b[i]), glass_paint, METAL)

def tube(m, pts, r, paint, mat=CABLE, sides=3, taper=0.6):
    """A thin tube of `sides` flat sides along the points; it starts open (inside something), narrows over its
    last piece to taper * r and is closed there."""
    pts = [V(p) for p in pts]
    rings, e1 = [], None
    for i, p in enumerate(pts):
        t = ((pts[min(i + 1, len(pts) - 1)] - p).normalized() + (p - pts[max(i - 1, 0)]).normalized()).normalized()
        e1 = t.orthogonal().normalized() if e1 is None else (e1 - t * e1.dot(t)).normalized()
        e2 = t.cross(e1)
        ri = r * (taper if i == len(pts) - 1 else 1.0)
        rings.append([p + (e1 * cos(2 * pi * j / sides) + e2 * sin(2 * pi * j / sides)) * ri for j in range(sides)])
    for i in range(len(pts) - 1):
        m.part((pts[i] + pts[i + 1]) / 2)
        for j in range(sides):
            l = (j + 1) % sides
            quad(m, rings[i][j], rings[i][l], rings[i + 1][l], rings[i + 1][j], paint, mat)
    m.part(pts[-2])
    m.face(rings[-1], paint, mat)

# ------------------------------------------------------------------ the object
def concrete_parts(m, rng):
    piece(m, rng, [(X0, FOOT), (XP, FOOT), (XP, Z_TOP), (-0.72, Z_TOP + 0.05), (-0.86, Z_TOP - 0.01), (X0, Z_TOP + 0.02)], '--fff-')
    piece(m, rng, [(XP, FOOT), (XS, FOOT), (XS, Z_SILL), (XP, Z_SILL)], '----')
    piece(m, rng, [(XS, FOOT), (X1, FOOT), (1.13, 0.28), (1.04, 0.52), (1.09, 0.78), (0.99, 0.98), (0.90, 0.86), (0.83, 0.93),
                   (0.74, 0.70), (XS, Z_SILL)], '-bbbbbbbb-')                                    # the stump
    piece(m, rng, [(XP, Z_HEAD), (0.20, Z_HEAD), (0.33, 1.49), (0.28, 1.57), (0.41, 1.64), (0.34, Z_TOP), (XP, Z_TOP)], 'fbbbbf-')
    for y0, y1, skip in ((-HT - 0.05, -HT + 0.04, 'bk'), (HT - 0.04, HT + 0.05, 'bf')):       # the footing course
        box(m, -0.96, X1 - 0.02, y0, y1, FOOT, 0.13, footing_paint, CONCRETE, CONCRETE_EDGE, skip, bevel=0.03)

def metal_parts(m):
    pil = metal_paint(21, rust=0.4, tone=-0.05, bolts=(2, 0.34))
    box(m, -1.30, -0.94, -0.19, 0.19, FOOT, 0.62, pil, METAL, METAL_EDGE, bevel=0.04)
    box(m, -1.27, -1.00, -0.16, 0.16, 0.58, HEIGHT, pil, METAL, METAL_EDGE, bevel=0.04)
    strap = metal_paint(23, rust=0.5, bolts=(0, 0.18))
    for y0, y1, skip in ((-HT - 0.035, -HT + 0.01, 'kl'), (HT - 0.01, HT + 0.035, 'fl')):    # straps over the pillar
        box(m, -1.02, XP - 0.02, y0, y1, 1.44, 1.58, strap, METAL, METAL_EDGE, skip)
    frame_ = metal_paint(25, rust=0.3, tone=0.04)
    box(m, XP - 0.02, XS + 0.02, -HF, HF, Z_SILL - 0.05, Z_SILL + 0.06, frame_, METAL, METAL_EDGE, skip='')    # sill bar
    box(m, XP - 0.02, 0.24, -HF, HF, Z_HEAD - 0.06, Z_HEAD + 0.05, frame_, METAL, METAL_EDGE, skip='')        # head bar
    box(m, XP - 0.02, XP + 0.11, -HF, HF, Z_SILL + 0.06, Z_HEAD - 0.06, frame_, METAL, METAL_EDGE, skip='tb')  # jamb
    box(m, XS - 0.10, XS + 0.02, -HF, HF, Z_SILL + 0.06, 0.76, frame_, METAL, METAL_EDGE, bevel=0.04)          # what is left of the other jamb
    gus = metal_paint(27, rust=0.3, tone=-0.03)
    gusset(m, (XP + 0.11, Z_HEAD - 0.06), 0.15, -0.15, gus)
    gusset(m, (XP + 0.11, Z_SILL + 0.06), 0.15, 0.15, gus)
    gusset(m, (XS - 0.10, Z_SILL + 0.06), -0.14, 0.14, gus)
    clamp = metal_paint(29, rust=0.5)
    for x in (-0.50, 0.56):                                    # clamps over the footing, front and back
        box(m, x - 0.06, x + 0.06, -HT - 0.09, -HT + 0.05, FOOT, 0.30, clamp, METAL, METAL_EDGE, 'bk', bevel=0.04)
        box(m, x - 0.06, x + 0.06, HT - 0.05, HT + 0.09, FOOT, 0.30, clamp, METAL, METAL_EDGE, 'bf', bevel=0.04)

def window_parts(m, rng):
    bar = metal_paint(33, rust=0.6, tone=-0.06)
    zj, xj = Z_SILL + 0.06, XP + 0.11
    bars = [[(xj - 0.05, 0.0, 0.78), (xj + 0.22, 0.02, 0.79), (xj + 0.36, 0.07, 0.72)],
            [(xj - 0.05, 0.0, 1.12), (xj + 0.18, -0.03, 1.12), (xj + 0.30, -0.09, 1.04), (xj + 0.42, -0.10, 1.07)],
            [(-0.20, 0.0, zj - 0.05), (-0.20, 0.01, zj + 0.22), (-0.14, 0.07, zj + 0.36)],
            [(0.22, 0.0, zj - 0.05), (0.22, -0.02, zj + 0.16), (0.29, -0.09, zj + 0.27)],
            [(-0.12, 0.0, Z_HEAD - 0.01), (-0.12, 0.02, Z_HEAD - 0.26), (-0.05, -0.06, Z_HEAD - 0.38)],
            [(0.10, 0.0, Z_HEAD - 0.01), (0.11, -0.03, Z_HEAD - 0.20)]]
    for pts in bars:
        tube(m, pts, 0.026, bar, METAL, taper=0.9)
    zh = Z_HEAD - 0.06
    for tri in ([(xj, 0.96), (xj, 1.08), (xj + 0.10, 1.00)], [(-0.12, zj), (0.04, zj), (-0.05, zj + 0.19)], [(0.08, zj), (0.16, zj), (0.11, zj + 0.10)],
                [(0.28, zj), (0.42, zj), (0.37, zj + 0.20)], [(-0.26, zh), (-0.14, zh), (-0.21, zh - 0.16)], [(0.0, zh), (0.08, zh), (0.03, zh - 0.10)]):
        shard(m, tri)

def loose_ends(m, rng):
    """Reinforcing bars and cables out of the broken end of the lintel and out of the stump."""
    kinds = [(REBAR, RUST), (BLACK, COPPER), (REBAR, RUST), (BLACK, COPPER), (ORANGE, COPPER)]
    for i, (col, tip) in enumerate(kinds):                     # the lintel: outward, then drooping
        y, z = -0.07 + 0.035 * i + rng.uniform(-0.01, 0.01), 1.48 + 0.042 * ((i * 3) % 5) + rng.uniform(-0.01, 0.01)
        ln, droop = rng.uniform(0.28, 0.50), (0.05 if col is REBAR else rng.uniform(0.16, 0.34))
        dy = rng.uniform(-0.10, 0.10)
        pts = [(0.18, y, z), (0.38 + ln * 0.3, y + dy * 0.3, z + 0.02), (0.38 + ln * 0.7, y + dy * 0.7, z - droop * 0.35), (0.38 + ln, y + dy, z - droop)]
        tube(m, pts, 0.030 if col is REBAR else 0.024, cable_paint(col, pts[-1], tip))
    for i, (col, tip) in enumerate(kinds + [(REBAR, RUST)]):   # the stump: upward, bent to the right
        x, y = 0.80 + 0.045 * i, -0.07 + 0.14 * ((i * 2) % 5) / 4 + rng.uniform(-0.01, 0.01)
        h, out = rng.uniform(1.16, 1.50), rng.uniform(0.02, 0.20)
        dy = rng.uniform(-0.07, 0.07)
        pts = [(x, y, 0.62), (x + out * 0.2, y + dy * 0.3, 0.62 + (h - 0.62) * 0.55), (x + out * 0.6, y + dy * 0.7, 0.62 + (h - 0.62) * 0.85), (x + out, y + dy, h)]
        tube(m, pts, 0.030 if col is REBAR else 0.024, cable_paint(col, pts[-1], tip))
    for col, y, z in ((BLACK, -0.04, 0.60), (ORANGE, 0.05, 0.40)):       # two cables hang out of the stump's side
        pts = [(1.00, y, z), (1.17, y * 1.4, z + 0.05), (1.27, y * 1.8, z - 0.10), (1.31, y * 2.0, z - 0.30)]
        tube(m, pts, 0.024, cable_paint(col, pts[-1]))

def turned(m):
    """Turns a model from the local axes into the file's (TURN about +Z); its paints keep working in local axes."""
    for f in m.faces:
        nl = tuple(f['n'])
        f['pts'] = [V(RZ @ np.array(p)) for p in f['pts']]
        f['n'] = V(RZ @ np.array(nl))
        if f['paint'] is not None:
            f['paint'] = (lambda P, n, p=f['paint'], nl=nl: p(P @ RZ, nl))
    return m

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    concrete_parts(m, rng)
    metal_parts(m)
    window_parts(m, rng)
    loose_ends(m, rng)
    turned(m)
    for x, y, s, h in v['rubble']:                             # rubble on the ground (local x and y)
        p = RZ @ np.array((x, y, 0.0))
        rock(m, (p[0], p[1]), (s, s * rng.uniform(0.7, 0.95), h), rock_paint(CO[0][1], CO[2][1], rng), rng, mat=CONCRETE, n=10,
             top=rng.uniform(0.5, 0.7), line=CONCRETE_EDGE)
    lo, hi = m.bounds()
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

VARIANTS = {'': dict(seed=4, rubble=[(0.90, -0.30, 0.15, 0.17), (1.14, 0.24, 0.12, 0.13), (0.66, 0.30, 0.10, 0.10), (0.36, -0.28, 0.09, 0.09),
                                     (0.14, 0.28, 0.12, 0.11), (1.12, -0.22, 0.08, 0.08)])}

run(__file__, 'ruin_wall', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=1000, half=(RADIUS, RADIUS), height=HEIGHT, frame=(3.3, 0.80))
