"""Debris plates: a low pile of bent scrap plates, with a few angle irons and big bolts sticking out of it.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.3, radius 0.5, 300 triangles. A small
decoration that the game turns to any direction: the plates lie in rings all round a low dark core, which is painted
as the shadowed scrap underneath. Every plate is a closed slab, flat or bent once across its middle, since the game
draws one side of a face only. Rust, stains, rivets, bolt holes, worn edges and the threads of the bolts are painted.
Sprite: debris_plates.png.

Run: kit/mapobject.sh debris_plates     (writes debris_plates.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/debris_plates.png'
MATERIALS = [dict(name='scrap', rough=0.8)]
HEIGHT, RADIUS = 0.3, 0.5
Z = V((0, 0, 1))
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())  # the painted light: upper front left

# colours read off the sprite
STEEL, STEEL_D = np.array(L(0.56, 0.55, 0.53)), np.array(L(0.30, 0.30, 0.31))
TEAL = np.array(L(0.40, 0.52, 0.48))                   # old paint left on some plates
RUST, RUST_D = np.array(L(0.62, 0.36, 0.20)), np.array(L(0.32, 0.18, 0.12))
WEAR = np.array(L(0.86, 0.83, 0.74))
DARK = np.array(L(0.07, 0.055, 0.05))
BOLT = np.array(L(0.66, 0.62, 0.54))

# ------------------------------------------------------------------ paint helpers
def _hash(i, j, k, seed):
    h = ((i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 7919)) & 0xffffff
    h = ((h ^ (h >> 11)) * 1274126177) & 0xffffff
    return ((h ^ (h >> 9)) & 0xffff) / 65535.0

def noise(P, freq, seed=0):
    """Smooth value noise in 0..1 at the points P (N x 3), `freq` cells per metre."""
    Q = np.asarray(P, dtype=float) * freq + 100.0
    I = np.floor(Q).astype(np.int64)
    F = Q - I
    F = F * F * (3 - 2 * F)
    out = np.zeros(len(Q))
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (F[:, 0] if dx else 1 - F[:, 0]) * (F[:, 1] if dy else 1 - F[:, 1]) * (F[:, 2] if dz else 1 - F[:, 2])
                out += w * _hash(I[:, 0] + dx, I[:, 1] + dy, I[:, 2] + dz, seed)
    return out

def mix(a, b, k):
    k = np.asarray(k, dtype=float)
    k = k[:, None] if k.ndim else k
    return a * (1 - k) + b * k

def near(d, w):
    """1 on the line d = 0, falling to 0 at the distance w."""
    return 1 - smooth(0.0, w, np.abs(d))

def lit(c, P, n, lo=0.38, gain=0.85):
    """Shades colours by the painted light on a face with normal n, and darkens them towards the ground."""
    s = max(-0.15, float(np.dot(np.array(n), LIGHT)))
    return c * ((lo + gain * s) * (0.60 + 0.40 * smooth(FOOT, 0.10, P[:, 2])))[:, None]

def rusty(c, P, amount, seed=0):
    patch = 0.5 * noise(P, 8.0, 3 + seed) + 0.3 * noise(P, 19.0, 4 + seed) + 0.2 * noise(P, 44.0, 6)
    c = mix(c, mix(RUST_D, RUST, noise(P, 26.0, 7)), 0.9 * smooth(0.62 - amount, 0.67 - amount, patch))
    return c * (1 - 0.3 * near(patch - 0.61 + amount, 0.012))[:, None]

def plate_paint(c, u, w, a, b, look):
    """Top of a plate with its middle at c, half length a along u and half width b along w. look = (grey 0..1,
    rust, teal, seed): how light the steel is, how much rust and how much old teal paint it carries."""
    grey, rust, teal, seed = look
    c, u, w = np.array(c), np.array(u), np.array(w)
    def paint(P, n):
        col = mix(STEEL_D, STEEL, grey * (0.5 + 0.7 * noise(P, 6.0, 20 + seed)))
        col = mix(col, TEAL, 0.75 * teal * smooth(0.35, 0.60, noise(P, 7.0, 30 + seed)))
        s, t = np.abs((P - c) @ u), np.abs((P - c) @ w)
        col = rusty(col, P, rust + 0.16 * (1 - smooth(0.0, 0.06, np.minimum(a - s, b - t))), seed)   # rustier at the edges
        col = mix(col, WEAR, 0.30 * smooth(0.58, 0.85, noise(P, 11.0, 50 + seed)))  # worn, pale streaks
        col = col * (0.88 + 0.24 * noise(P, 60.0, 9))[:, None]                    # scratches
        d = np.hypot(s - a * 0.80, t - b * 0.72)                                  # a rivet in every corner
        col = mix(col * (1 - 0.5 * near(d - 0.011, 0.004))[:, None], WEAR * 0.85, 1 - smooth(0.004, 0.008, d))
        return lit(col, P, n)
    return paint

def edge_paint(P, n):
    """The cut edge of a plate or of an angle iron."""
    return lit(mix(STEEL_D, WEAR, 0.25 + 0.5 * noise(P, 25.0, 2)), P, n, 0.5, 0.6)

def under_paint(P, n):
    return np.tile(RUST_D * 0.6, (len(P), 1))

def core_paint(P, n):
    """The core of the pile: shadowed plates, painted as dark slabs with black gaps between them."""
    q = np.stack([P[:, 0] * 0.83 + P[:, 1] * 0.56, P[:, 1] * 0.83 - P[:, 0] * 0.56 + 0.35 * P[:, 2]], axis=1) / 0.115
    q[:, 0] += 0.5 * (np.floor(q[:, 1]) % 2)
    cell = np.floor(q).astype(np.int64)
    f = q - cell
    tone = _hash(cell[:, 0], cell[:, 1], 5, 1)
    col = mix(mix(STEEL_D, RUST_D, tone), RUST, 0.25 * _hash(cell[:, 0], cell[:, 1], 9, 2))
    col = col * (0.55 + 0.45 * (f[:, 0] + f[:, 1]) / 2)[:, None]                  # each slab lighter to one corner
    gap = np.minimum(np.minimum(f[:, 0], 1 - f[:, 0]), np.minimum(f[:, 1], 1 - f[:, 1]))
    col = mix(DARK, col, smooth(0.03, 0.12, gap))
    return lit(col, P, n, 0.35, 0.6)

def iron_paint(c, ax, length):
    """Rusty angle iron: rust all over, two painted bolt holes near each end."""
    c, ax = np.array(c), np.array(ax)
    def paint(P, n):
        col = mix(RUST_D, RUST, 0.25 + 0.75 * noise(P, 14.0, 12))
        col = mix(col, STEEL, 0.5 * smooth(0.60, 0.75, noise(P, 22.0, 13)))
        s = np.abs((P - c) @ ax)
        across = np.linalg.norm((P - c) - np.outer((P - c) @ ax, ax), axis=1)     # from the corner line of the iron
        d = np.hypot(s - length * 0.32, across - 0.047)
        col = mix(col, DARK, 1 - smooth(0.008, 0.013, d))
        return lit(col, P, n, 0.45, 0.75)
    return paint

def bolt_paint(base, axis):
    """Bolt: pale steel, the thread as dark rings along the shaft, a little rust."""
    base, axis = np.array(base), np.array(axis)
    def paint(P, n):
        s = (P - base) @ axis
        col = mix(BOLT, RUST, 0.6 * smooth(0.55, 0.7, noise(P, 30.0, 15)))
        col = col * (0.72 + 0.28 * np.sin(s * 2 * pi / 0.016))[:, None]
        return lit(col, P, n, 0.5, 0.75)
    return paint

def head_paint(P, n):
    return lit(mix(BOLT, RUST, 0.5 * smooth(0.5, 0.7, noise(P, 30.0, 15))), P, n, 0.5, 0.8)

# ------------------------------------------------------------------ parts
def put(m, pts, want, paint, line=None):
    """Adds a flat face whose normal points along `want` (the kit turns faces away from the part's centre)."""
    pts = [V(p) for p in pts]
    m.part(sum(pts, V((0, 0, 0))) / len(pts) - V(want).normalized())
    m.face(pts, paint, 0, line)

def plate(m, c, yaw, tilt, az, a, b, bend, look, rng, thick=0.020):
    """A closed slab, bent once across its middle or flat. c: the middle of its top; yaw: direction of its length
    (degrees); it leans `tilt` degrees towards `az`; a, b: half length and half width; bend: degrees each half
    drops (a ridge) or, negative, rises (a trough); 0 gives a flat plate of 12 triangles instead of 20."""
    c, n = V(c), lean(tilt, az)
    u0 = V((cos(radians(yaw)), sin(radians(yaw)), 0.0))
    u = (u0 - n * u0.dot(n)).normalized()
    w = n.cross(u)
    rows = []
    for t in ((-1, 0, 1) if bend else (-1, 1)):
        mid = c + u * (t * a * cos(radians(bend)) * rng.uniform(0.9, 1.08)) - n * (abs(t) * a * sin(radians(bend)))
        half, shift = b * rng.uniform(0.80, 1.10), b * rng.uniform(-0.16, 0.16)
        rows.append((mid + w * (shift - half), mid + w * (shift + half)))
    down = -n * thick
    low = min(p.z for r in rows for p in r) - thick
    if low < FOOT + 0.012:                              # never below the foot
        lift = Z * (FOOT + 0.012 - low)
        rows = [(p + lift, q + lift) for p, q in rows]
        c = c + lift
    top = plate_paint(c, u, w, a, b, look)
    halves = []
    for (p0, p1), (q0, q1) in zip(rows, rows[1:]):
        nrm = (p1 - p0).cross(q0 - p0).normalized()
        halves.append(((p0, p1, q1, q0), nrm if nrm.dot(n) > 0 else -nrm))
    for quad, nrm in halves:
        put(m, quad, nrm, top, (WEAR, 0.012, 0.45))
        put(m, [p + down for p in quad], -nrm, under_paint)
    rim = [r[0] for r in rows] + [r[1] for r in reversed(rows)]
    for p, q in zip(rim, rim[1:] + rim[:1]):
        out = (p + q) / 2 - c
        put(m, (p, q, q + down, p + down), out - n * out.dot(n), edge_paint)

def angle_iron(m, c, yaw, roll, length, flange=0.085, thick=0.022):
    """An angle iron: an L section along `yaw` (degrees), turned about its length by `roll` (0: one flange lies on
    the ground, 225: both flanges point down, like a roof). c: the middle of its corner line; lifted above the foot."""
    ax = V((cos(radians(yaw)), sin(radians(yaw)), 0.0))
    e1 = Z.cross(ax)
    p = e1 * cos(radians(roll)) + Z * sin(radians(roll))
    q = -e1 * sin(radians(roll)) + Z * cos(radians(roll))
    prof = [(0, 0), (flange, 0), (flange, thick), (thick, thick), (thick, flange), (0, flange)]
    c = V(c)
    low = min((c + p * x + q * y).z for x, y in prof)
    c = c + Z * max(0.0, FOOT + 0.012 - low)
    at = lambda i, s: c + ax * s + p * prof[i % 6][0] + q * prof[i % 6][1]
    paint = iron_paint(c, ax, length)
    for i in range(6):
        dx, dy = prof[(i + 1) % 6][0] - prof[i][0], prof[(i + 1) % 6][1] - prof[i][1]
        put(m, (at(i, -length / 2), at(i + 1, -length / 2), at(i + 1, length / 2), at(i, length / 2)), p * dy - q * dx, paint)
    for s, want in ((-length / 2, -ax), (length / 2, ax)):      # each end as two convex faces, one per flange
        put(m, [at(i, s) for i in (0, 1, 2, 3)], want, edge_paint)
        put(m, [at(i, s) for i in (0, 3, 4, 5)], want, edge_paint)

def bolt(m, base, axis, length, r=0.022, r_head=0.042, h_head=0.036):
    """A big bolt from `base` (inside the pile: that end is open) along `axis`, a hexagonal head at its far end."""
    base = V(base)
    a, e1, e2 = frame(axis)
    ring = lambda s, rad, k, of, turn=0.0: base + a * s + (e1 * cos(2 * pi * k / of + turn) + e2 * sin(2 * pi * k / of + turn)) * rad
    shaft = bolt_paint(base, a)
    for k in range(3):
        put(m, (ring(0, r, k, 3), ring(0, r, k + 1, 3), ring(length, r, k + 1, 3), ring(length, r, k, 3)),
            ring(0, 1.0, k + 0.5, 3) - base, shaft)
    for k in range(6):
        put(m, (ring(length, r_head, k, 6), ring(length, r_head, k + 1, 6), ring(length + h_head, r_head, k + 1, 6),
                ring(length + h_head, r_head, k, 6)), ring(0, 1.0, k + 0.5, 6) - base, head_paint)
    put(m, [ring(length, r_head, k, 6) for k in range(6)], -a, head_paint)
    put(m, [ring(length + h_head, r_head, k, 6) for k in range(6)], a, head_paint, (WEAR, 0.010, 0.5))

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    rock(m, (0.0, 0.0), v['core'], core_paint, rng, n=14, top=0.55)
    for n, flat_ones, dist, z, tilt, size, bend in v['rings']:
        t0 = rng.uniform(0, 360)
        for i in range(n):
            az = t0 + 360.0 * (i + rng.uniform(-0.18, 0.18)) / n
            d = dist * rng.uniform(0.9, 1.1)
            look = (rng.uniform(0.35, 1.0), rng.choice((-0.06, 0.0, 0.05, 0.12)), rng.choice((0.0, 0.0, 0.7, 1.0)), rng.randrange(40))
            plate(m, (d * cos(radians(az)), d * sin(radians(az)), z * rng.uniform(0.9, 1.1)), az + rng.uniform(-50, 50),
                  rng.uniform(*tilt), az + rng.uniform(-25, 25), rng.uniform(*size), rng.uniform(*size) * 0.78,
                  0.0 if i < flat_ones else rng.uniform(*bend) * rng.choice((-1, 1, 1)), look, rng)
    for x, y, z, yaw, tilt, az, a, b, bend, look in v['plates']:
        plate(m, (x, y, z), yaw, tilt, az, a, b, bend, look, rng)
    for x, y, z, yaw, roll, length in v['irons']:
        angle_iron(m, (x, y, z), yaw, roll, length)
    for (x, y, z), deg, az, length in v['bolts']:
        bolt(m, (x, y, z), lean(deg, az), length)
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, m.bounds()[1].z), flush=True)
    return m

# core: half sizes and height of the dark core. rings of plates: (number, how many are flat, distance, height of the
# plates' middles, tilt from..to (they lean outward), half length from..to, bend from..to in degrees).
# plates: single ones, see `plate`. irons: (x, y, z, yaw, roll, length). bolts: (foot, lean, direction, length).
VARIANTS = {'': dict(seed=11, core=(0.36, 0.34, 0.15),
    rings=[(5, 3, 0.285, 0.075, (11, 15), (0.125, 0.150), (4, 7)),
           (3, 1, 0.135, 0.165, (6, 11), (0.130, 0.155), (6, 10))],
    plates=[(0.01, -0.02, 0.262, 25, 6, 250, 0.150, 0.115, 11, (0.9, 0.05, 1.0, 3)),       # the top plate, a ridge
            (-0.31, 0.19, 0.110, 120, 40, 148, 0.120, 0.090, 0, (0.5, 0.12, 0.0, 8))],     # one leaning on the pile
    irons=[(0.26, -0.27, 0.00, 20, 0, 0.26), (-0.31, -0.19, 0.03, 110, 225, 0.24)],
    bolts=[((0.16, -0.05, 0.13), 52, 330, 0.15), ((-0.12, 0.10, 0.14), 40, 140, 0.14), ((0.10, 0.20, 0.10), 60, 60, 0.15)])}

run(__file__, 'debris_plates', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=300, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.3, 0.1))
