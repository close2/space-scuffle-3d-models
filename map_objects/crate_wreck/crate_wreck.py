"""Crate wreck: a crushed cargo crate with its lid open. An open box with real walls and a dark inside, a steel band
round the foot and round the rim, the front right corner pushed in and down; the buckled lid stands open on its back
hinge, held by two struts.

Request: docs/media/map-objects-3d.md of the game, section 4. Height 0.45, radius 0.45, 300 triangles. A small
decoration that the game turns to any direction, so all four sides and the lid's top are painted. The box is a ring
of posts whose tops are pushed about (that is the crushing); the faces between them are triangles. Hazard stripe,
corner plates, handles, latches, the tear in the front, rust and the dark inside are painted.
Sprite: crate_wreck.png.

Run: kit/mapobject.sh crate_wreck     (writes crate_wreck.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/crate_wreck.png'
MATERIALS = [dict(name='crate', rough=0.8)]
HEIGHT, RADIUS = 0.45, 0.45
HX, HY, TOP = 0.31, 0.20, 0.27           # half width, half depth and height of the box before it was crushed
WALL, BAND = 0.028, 0.013                # thickness of the walls; how far the steel bands stand out
F_FOOT, F_RIM, F_FLOOR = 0.30, 0.85, 0.36   # along a post, 0 at the foot .. 1 at the rim: top of the foot band,
                                            # lower edge of the rim band, the floor inside
LID_DEPTH, LID_THICK = 0.43, 0.034
YAW = 24.0                               # the crate is shown turned, its crushed right end to the front, as in the sprite
Z = V((0, 0, 1))
Z_FOOT, Z_RIM = FOOT + F_FOOT * (TOP - FOOT), FOOT + F_RIM * (TOP - FOOT)    # heights of the band edges
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())  # the painted light: upper front left

# colours read off the sprite
TEAL, TEAL_D = np.array(L(0.29, 0.44, 0.45)), np.array(L(0.13, 0.21, 0.22))
TEAL_L = np.array(L(0.68, 0.80, 0.75))                 # worn, pale paint
ORANGE, ORANGE_D = np.array(L(0.86, 0.58, 0.20)), np.array(L(0.60, 0.36, 0.14))
STEEL, STEEL_D = np.array(L(0.50, 0.49, 0.46)), np.array(L(0.24, 0.24, 0.24))
WEAR = np.array(L(0.88, 0.86, 0.77))
RUST = np.array(L(0.42, 0.25, 0.16))
INNER, DARK = np.array(L(0.20, 0.18, 0.16)), np.array(L(0.045, 0.045, 0.045))
COPPER = np.array(L(0.62, 0.34, 0.16))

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

def inside(x, lo, hi, w=0.004):
    """1 between lo and hi, with soft ends of width w."""
    return smooth(lo - w, lo + w, x) * (1 - smooth(hi - w, hi + w, x))

def lit(c, P, n, lo=0.42, gain=0.85):
    """Shades colours by the painted light on a face with normal n, and darkens them towards the ground."""
    s = max(-0.15, float(np.dot(np.array(n), LIGHT)))
    return c * ((lo + gain * s) * (0.62 + 0.38 * smooth(FOOT, 0.10, P[:, 2])))[:, None]

def rusty(c, P, amount=0.0):
    patch = 0.5 * noise(P, 9.0, 3) + 0.3 * noise(P, 21.0, 4) + 0.2 * noise(P, 45.0, 6)
    c = mix(c, RUST * (0.7 + 0.6 * noise(P, 26.0, 7))[:, None], 0.85 * smooth(0.60 - amount, 0.65 - amount, patch))
    return c * (1 - 0.3 * near(patch - 0.59 + amount, 0.012))[:, None]

def teal(P):
    t = noise(P, 7.0, 1)
    return mix(mix(TEAL_D, TEAL, smooth(0.15, 0.6, t)), TEAL_L, 0.8 * smooth(0.62, 0.85, 0.6 * t + 0.4 * noise(P, 19.0, 2)))

def steel(P, amount=-0.07):
    return rusty(mix(STEEL_D, STEEL, noise(P, 8.0, 12)), P, amount)

def stripe(c, P, t, lo, hi):
    """The orange hazard band where t (metres across the panel) lies between lo and hi: ragged edges, slanted
    brush streaks, paint chipped off in places."""
    tt = t + 0.014 * (noise(P, 14.0, 5) - 0.5)
    streak = 0.5 + 0.5 * np.sin((P[:, 0] - P[:, 1] + 1.3 * P[:, 2]) * 85.0)
    chip = smooth(0.52, 0.62, 0.6 * noise(P, 16.0, 8) + 0.4 * noise(P, 40.0, 9))
    return mix(c, mix(ORANGE_D, ORANGE, 0.35 + 0.65 * streak), inside(tt, lo, hi, 0.006) * (1 - 0.8 * chip))

def wall_paint(P, n):
    """Outside of the box between the bands: teal panels with the orange band, steel corner plates, a handle on
    each end, a pressed frame on the long sides, the tear in the crushed front."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    c = stripe(teal(P), P, z, 0.075, 0.150)
    c = rusty(c, P, -0.03)
    end = abs(n[0]) > abs(n[1])                         # an end wall (left or right) or a long side
    h = y if end else x                                 # metres along the wall
    half = HY if end else HX
    c = c * (1 - 0.45 * near(np.abs(h) - half + 0.085, 0.006) * (np.abs(h) < half - 0.05))[:, None]   # pressed frame
    plate = np.abs(h) > half - 0.055                    # corner plates
    c = np.where(plate[:, None], steel(P), c)
    c = c * (1 - 0.55 * near(np.abs(h) - half + 0.055, 0.006))[:, None]
    if end:                                             # handle: a dark bar in a pale bracket
        bar = inside(h, -0.075, 0.075, 0.003) * inside(z, 0.172, 0.192, 0.003)
        c = mix(c, STEEL * 1.1, inside(h, -0.09, 0.09, 0.003) * inside(z, 0.160, 0.204, 0.003) * (1 - bar))
        c = mix(c, STEEL_D * 0.5, bar)
    elif n[1] < 0:                                      # the tear in the crushed front: a dark zigzag with rungs
        d = np.abs(x - 0.195 - 0.016 * np.sin(z * 70.0))
        gap = (1 - smooth(0.006, 0.016, d)) * smooth(0.0, 0.03, z)
        c = mix(c, WEAR * 0.85, 0.7 * (1 - smooth(0.014, 0.024, d)) * smooth(0.0, 0.03, z))
        c = mix(c, DARK, gap)
        c = mix(c, STEEL_D, gap * (np.sin(z * 150.0) > 0.55))
    c = c * (0.55 + 0.45 * smooth(0.0, 0.035, np.minimum(z - Z_FOOT, Z_RIM - z)))[:, None]   # shade under the bands
    return lit(c, P, n)

def band_paint(z0, z1):
    """Steel band between the heights z0 and z1: worn pale edges and a row of rivets."""
    def paint(P, n):
        x, y, z = P[:, 0], P[:, 1], P[:, 2]
        c = steel(P)
        h = y if abs(n[0]) > abs(n[1]) else x
        d = np.hypot((h + 0.035) % 0.07 - 0.035, z - (z0 + z1) / 2)
        c = mix(c * (1 - 0.4 * near(d - 0.011, 0.004))[:, None], WEAR, 1 - smooth(0.004, 0.008, d))
        c = mix(c, WEAR, 0.55 * near(z - z1, 0.008))
        return lit(c, P, n)
    return paint

def ledge_paint(P, n):
    """Flat steel seen from above: the top of the foot band and of the rim."""
    return lit(mix(steel(P), WEAR, 0.35 * noise(P, 30.0, 2)), P, n, 0.45, 0.62)

def inner_paint(P, n):
    """Inside of the walls: dark, darker towards the floor, with a sagging cable."""
    x, y, z = P[:, 0], P[:, 1], P[:, 2]
    c = mix(DARK, INNER, smooth(0.06, 0.24, z)) * (0.8 + 0.4 * noise(P, 12.0, 4))[:, None]
    c = mix(c, COPPER * 0.6, 0.7 * near(z - 0.165 - 0.02 * np.sin((x + y) * 22.0), 0.005))
    return c * (0.75 + 0.35 * max(0.0, float(np.dot(np.array(n), LIGHT))))

def floor_paint(P, n):
    return mix(DARK, INNER * 0.7, smooth(0.45, 0.8, noise(P, 10.0, 6)))

def lid_paint(origin, along, depth):
    """Top of the lid. origin: the left end of the hinge; along, depth: unit vectors along the hinge and from the
    hinge to the free edge. A steel frame, the orange band, two latches at the free edge, hinges at the back."""
    o, a, b = np.array(origin), np.array(along), np.array(depth)
    width = 2 * (HX + BAND)
    def paint(P, n):
        u, t = (P - o) @ a - width / 2, (P - o) @ b          # across (0 in the middle), and from the hinge
        c = stripe(teal(P), P, t, 0.17, 0.27)
        c = rusty(c, P, -0.03)
        edge = np.minimum(np.minimum(t, LID_DEPTH - t), width / 2 - np.abs(u))
        corner = (width / 2 - np.abs(u) < 0.085) & (np.minimum(t, LID_DEPTH - t) < 0.085)      # corner plates
        c = np.where(((edge < 0.035) | corner)[:, None], steel(P), c)
        c = c * (1 - 0.55 * near(edge - 0.035, 0.006) * ~corner)[:, None]
        c = mix(c, WEAR, 0.5 * near(edge, 0.008))
        for at in (-0.15, 0.15):                              # latches reach over the free edge, hinges at the back
            c = mix(c, STEEL * 1.15, inside(u, at - 0.024, at + 0.024, 0.003) * smooth(LID_DEPTH - 0.080, LID_DEPTH - 0.074, t))
            c = mix(c, STEEL_D * 0.6, inside(u, at - 0.012, at + 0.012, 0.003) * inside(t, LID_DEPTH - 0.060, LID_DEPTH - 0.03, 0.003))
            c = mix(c, STEEL_D * 0.7, inside(u, at - 0.03, at + 0.03, 0.003) * (1 - smooth(0.05, 0.056, t)))
        return lit(c, P, n)
    return paint

def lid_edge_paint(P, n):
    return lit(mix(steel(P), WEAR, 0.25), P, n)

def lid_under_paint(P, n):
    """Underside of the lid: dark lining."""
    return mix(DARK, INNER, 0.4 + 0.6 * noise(P, 9.0, 3)) * (0.9 + 0.3 * max(0.0, float(np.dot(np.array(n), LIGHT))))

def strut_paint(P, n):
    return np.tile(STEEL * (0.6 + 0.7 * max(0.0, float(np.dot(np.array(n), LIGHT)))), (len(P), 1))

# ------------------------------------------------------------------ parts
def put(m, pts, want, paint):
    """Adds a flat face whose normal points along `want` (the kit turns faces away from the part's centre)."""
    pts = [V(p) for p in pts]
    m.part(sum(pts, V((0, 0, 0))) / len(pts) - V(want).normalized())
    m.face(pts, paint, 0)

def strip(m, lower, upper, side, paint):
    """Closed ring of faces between two rings of points that run counter-clockwise seen from above, two triangles
    per step, since the crushed box is not flat. side = 1: the faces look outward (`upper` above `lower`) or up
    (`upper` inside `lower`); side = -1: the other way."""
    n = len(lower)
    for i in range(n):
        j = (i + 1) % n
        for tri in ((lower[i], lower[j], upper[j]), (lower[i], upper[j], upper[i])):
            put(m, tri, (tri[1] - tri[0]).cross(tri[2] - tri[0]) * side, paint)

def bar(m, p, q, r, paint):
    """A strut of triangular section from p to q; both ends are open and must lie inside other parts."""
    a, e1, e2 = frame(q - p)
    offs = [(e1 * cos(t) + e2 * sin(t)) * r for t in (0.3, 0.3 + 2 * pi / 3, 0.3 + 4 * pi / 3)]
    for j in range(3):
        o0, o1 = offs[j], offs[(j + 1) % 3]
        put(m, (p + o0, p + o1, q + o1, q + o0), o0 + o1, paint)

def box(m, posts):
    """The crushed box. posts: (x, y on the outline of the uncrushed box, push of the foot (x, y), push of the rim
    (x, y, z)), counter-clockwise seen from above. Returns the rim points of the outside."""
    def ring(f, d):
        out = []
        for x, y, (bx, by), (tx, ty, tz) in posts:
            sx = (1 if x > 0 else -1) if abs(abs(x) - HX) < 1e-6 else 0
            sy = (1 if y > 0 else -1) if abs(abs(y) - HY) < 1e-6 else 0
            lo, hi = V((x + bx, y + by, FOOT)), V((x + tx, y + ty, TOP + tz))
            out.append(lo + (hi - lo) * f + V((sx * d, sy * d, 0.0)))
        return out
    strip(m, ring(0.0, BAND), ring(F_FOOT, BAND), 1, band_paint(FOOT, Z_FOOT))
    strip(m, ring(F_FOOT, BAND), ring(F_FOOT, 0.0), 1, ledge_paint)
    strip(m, ring(F_FOOT, 0.0), ring(F_RIM, 0.0), 1, wall_paint)
    strip(m, ring(F_RIM, BAND), ring(1.0, BAND), 1, band_paint(Z_RIM, TOP))   # its underside is never seen
    strip(m, ring(1.0, BAND), ring(1.0, -WALL), 1, ledge_paint)
    strip(m, ring(F_FLOOR, -WALL), ring(1.0, -WALL), -1, inner_paint)
    floor = ring(F_FLOOR, -WALL)                         # a fan about the middle: the dented outline is not convex
    mid = V((0.0, 0.0, floor[0].z))
    for p, q in zip(floor, floor[1:] + floor[:1]):
        put(m, (mid, p, q), Z, floor_paint)
    return ring(1.0, BAND)

def lid(m, hinge_l, hinge_r, angles, bumps):
    """The buckled lid: a slab on the hinge from hinge_l to hinge_r, opened by `angles` (degrees, one per column
    from left to right). bumps: one row per step from the hinge to the free edge, one value per column: how far
    the slab is pushed out of its plane there, in metres. Returns a function giving a point inside the slab at
    (0..1 along the hinge, row)."""
    k, rows = len(angles), len(bumps)
    grid = []
    for r in range(rows):
        grid.append([])
        for j, deg in enumerate(angles):
            h = hinge_l.lerp(hinge_r, j / (k - 1))
            grid[r].append(h + V((0.0, -cos(radians(deg)), sin(radians(deg)))) * (LID_DEPTH * r / (rows - 1)))
    nrm = (grid[-1][0] - grid[0][-1]).cross(grid[-1][-1] - grid[0][0]).normalized()
    nrm = nrm if nrm.z > 0 else -nrm
    low = [[p + nrm * bumps[r][j] for j, p in enumerate(row)] for r, row in enumerate(grid)]
    high = [[p + nrm * LID_THICK for p in row] for row in low]
    along = (hinge_r - hinge_l).normalized()
    depth = (grid[-1][0] - grid[0][0] + grid[-1][-1] - grid[0][-1]).normalized()
    top = lid_paint(high[0][0], along, depth)
    for r in range(rows - 1):
        for j in range(k - 1):
            for g, want, paint in ((high, nrm, top), (low, -nrm, lid_under_paint)):
                a0, a1, b0, b1 = g[r][j], g[r][j + 1], g[r + 1][j], g[r + 1][j + 1]
                put(m, (a0, a1, b1), want, paint)
                put(m, (a0, b1, b0), want, paint)
    for j in range(k - 1):
        put(m, (low[0][j], low[0][j + 1], high[0][j + 1], high[0][j]), -depth, lid_edge_paint)
        put(m, (low[-1][j], low[-1][j + 1], high[-1][j + 1], high[-1][j]), depth, lid_edge_paint)
    for r in range(rows - 1):
        put(m, (low[r][0], low[r + 1][0], high[r + 1][0], high[r][0]), -along, lid_edge_paint)
        put(m, (low[r][-1], low[r + 1][-1], high[r + 1][-1], high[r][-1]), along, lid_edge_paint)
    def point(u, r):
        j = min(int(u * (k - 1)), k - 2)
        return low[r][j].lerp(low[r][j + 1], u * (k - 1) - j) + nrm * (LID_THICK * 0.5)
    return point

def turn(m, angle):
    """Turns the finished model about the upright axis. The paint functions keep working in the crate's own axes."""
    c, s = cos(angle), sin(angle)
    R = np.array(((c, -s, 0.0), (s, c, 0.0), (0.0, 0.0, 1.0)))
    def turned(paint):
        return lambda P, n: paint(P @ R, tuple(np.array(n) @ R))
    for f in m.faces:
        f['pts'] = [V((c * p.x - s * p.y, s * p.x + c * p.y, p.z)) for p in f['pts']]
        f['n'] = V((c * f['n'].x - s * f['n'].y, s * f['n'].x + c * f['n'].y, f['n'].z))
        f['paint'] = turned(f['paint'])

def build(v):
    m = Model()
    box(m, v['posts'])
    w = HX + BAND
    point = lid(m, V((-w, HY + BAND, TOP + v['hinge'][0])), V((w, HY + BAND, TOP + v['hinge'][1])), v['open'], v['bumps'])
    for x, y, z, u, t in v['struts']:
        bar(m, V((x, y, z)), point(u, t), 0.010, strut_paint)
    turn(m, radians(YAW))
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.2f), top %.3f' % (reach, RADIUS, m.bounds()[1].z), flush=True)
    return m

# posts: the front (y = -HY) from left to right, the right end, the back, the left end. The front right is crushed.
# hinge: height of the hinge ends above TOP (left, right). open: degrees the lid is open, per column from the left.
# bumps: see lid. struts: (x, y, z of the foot inside the box, then the point of the lid: 0..1 along the hinge, row).
VARIANTS = {'': dict(
    posts=[(-HX, -HY, (0, 0), (0.000, 0.000, 0.000)),
           (-0.09, -HY, (0, 0), (0.000, -0.008, 0.000)),
           (0.05, -HY, (0, 0.012), (-0.010, 0.035, -0.028)),
           (0.14, -HY, (0, -0.012), (0.000, -0.024, -0.050)),
           (0.23, -HY, (0, 0.014), (-0.012, 0.050, -0.072)),
           (HX, -HY, (0, 0), (-0.034, 0.022, -0.060)),
           (HX, 0.02, (0, 0), (-0.036, 0.000, -0.034)),
           (HX, HY, (0, 0), (-0.008, 0.000, -0.008)),
           (0.04, HY, (0, 0), (0.000, 0.006, 0.000)),
           (-HX, HY, (0, 0), (0.000, 0.000, 0.000)),
           (-HX, -0.01, (0, 0), (0.010, 0.000, 0.000))],
    hinge=(0.004, 0.0), open=(24.0, 20.0, 17.0, 17.0),
    bumps=[(0, 0, 0, 0), (0.0, 0.020, -0.016, 0.006), (0.0, -0.010, 0.014, -0.004)],
    struts=[(-0.262, 0.06, 0.15, 0.08, 1), (0.245, 0.06, 0.15, 0.92, 1)])}

run(__file__, 'crate_wreck', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=300, half=(RADIUS, RADIUS), height=HEIGHT, frame=(1.25, 0.17))
