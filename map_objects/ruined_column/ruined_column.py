"""Ruined column: a thick broken column of warm grey stone on a two-stepped stone base, clad in stone slabs between
metal panels with dead orange and cyan signal lines, a metal collar at the foot and a metal band half-way up. The
top is broken off slanting: the hollow shell stands to full height at the back left and is open at the front right,
where girders and orange, cyan and black cables come out and hang over the rim. Sprite: ruined_column.png.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 2.4, radius 0.8, at most 1,200 triangles.
A decoration: the game turns it to any direction, so base, slabs, panels and band go all round.
Materials (all show the one atlas): `stone`, `metal`, `cable`. Nothing glows: the signal lines are paint.

Run: kit/mapobject.sh ruined_column [nopic]   (writes ruined_column.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/ruined_column.png'
STONE, METAL, CABLE = 0, 1, 2
MATERIALS = [dict(name='stone', rough=0.9), dict(name='metal', rough=0.55), dict(name='cable', rough=0.6)]
HEIGHT, RADIUS = 2.40, 0.80

NS = 12                                  # corners of the shell; corner k stands at 30 k - 15 degrees (0 = +X, 270 = front)
A0 = radians(-15.0)
R_OUT, R_IN = 0.50, 0.31                 # the shell of the shaft
Z_SHAFT, Z_PANEL, Z_FLOOR = 0.58, 1.30, 1.05
# height of the broken rim at each corner: a spur of full height at the back left, open at the front right
TOP = [1.38, 1.66, 1.64, 1.80, 2.30, 2.40, 2.33, 2.10, 1.64, 1.72, 1.30, 1.22]
SLAB_TOP = {1: 1.36, 3: 1.36, 5: 1.36, 7: 1.36, 9: 1.52, 11: 1.34}   # stone slabs stand on the odd sides
BAND = (1, 8, 1.42, 1.60)                # the metal band: first and last side, lower and upper height

# ------------------------------------------------------------------ paint
_l = np.array((-0.35, -0.5, 0.8))
LIGHT = _l / np.linalg.norm(_l)          # the painted light: from the upper front left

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

ST = [(0.0, L(0.22, 0.19, 0.17)), (0.5, L(0.50, 0.455, 0.385)), (1.0, L(0.90, 0.83, 0.69))]
MT = [(0.0, L(0.14, 0.15, 0.17)), (0.5, L(0.31, 0.33, 0.36)), (1.0, L(0.56, 0.59, 0.62))]
RUST, COPPER = np.array(L(0.48, 0.28, 0.15)), np.array(L(0.95, 0.62, 0.36))
ORANGE, CYAN, BLACK = L(0.93, 0.47, 0.13), L(0.27, 0.74, 0.86), L(0.15, 0.14, 0.14)
STONE_JOINT = (L(0.13, 0.11, 0.10), 0.026, 0.75)
METAL_EDGE = (L(0.10, 0.10, 0.11), 0.022, 0.6)
METAL_GAP = (L(0.08, 0.08, 0.09), 0.024, 0.7)

def stone(P, n, seed, tone=0.0):
    """Warm grey stone: lighter on faces turned up and to the light, mottled, darker towards the ground."""
    t = np.clip(0.50 + 0.44 * shade(n) + tone + 0.10 * noise(P, seed) + 0.04 * noise(P * 5.0, seed + 1), 0, 1)
    return ramp(ST, t) * (0.78 + 0.22 * smooth(FOOT, 0.35, P[:, 2]))[:, None]

def stone_paint(seed, tone=0.0, joints=()):
    """One stone. joints: heights of level joints painted across it (a slab stacked from blocks)."""
    def paint(P, n):
        c = stone(P, n, seed, tone)
        for k, zj in enumerate(joints):
            d = np.abs(P[:, 2] - zj - 0.012 * np.sin(P[:, 0] * 31.0 + P[:, 1] * 27.0 + seed + k))
            c = c * (1 - 0.7 * (1 - smooth(0.010, 0.028, d)))[:, None]
        return c
    return paint

def metal(P, n, seed, rust=0.35, tone=0.0):
    t = np.clip(0.48 + 0.38 * shade(n) + tone + 0.07 * noise(P, seed), 0, 1)
    g = smooth(0.10, 0.50, noise(P * 2.7, seed + 5)) * rust
    return mix(ramp(MT, t), RUST * (0.65 + 0.35 * max(shade(n), 0.0)), g)

def metal_paint(seed, rust=0.35, tone=0.0, bolts=None):
    """Blue-grey metal with rust in patches. bolts = (half width, lower, upper height): a bolt in each corner of
    an upright face, in the face's own level coordinate."""
    def paint(P, n):
        c = metal(P, n, seed, rust, tone)
        if bolts and abs(n[2]) < 0.5:
            t = np.array([-n[1], n[0], 0.0]); t /= np.linalg.norm(t)
            u = P @ t
            u = u - (u.min() + u.max()) / 2
            hw, z0, z1 = bolts
            d = np.hypot(np.abs(u) - (hw - 0.05), np.minimum(np.abs(P[:, 2] - z0 - 0.05), np.abs(P[:, 2] - z1 + 0.05)))
            c = mix(c, L(0.09, 0.09, 0.10), 0.85 * (1 - smooth(0.016, 0.030, d)))
        return c
    return paint

def _blocks():
    """The irregular blocks of the shell's stone: the points they grow from as (angle, height), a tone for each."""
    r, S, T = random.Random(41), [], []
    for row in range(7):
        n = 7 if row % 2 else 6
        for i in range(n):
            S.append((2 * pi * (i + 0.5 * (row % 2) + r.uniform(-0.25, 0.25)) / n, 0.62 + 0.29 * row + r.uniform(-0.08, 0.08)))
            T.append(r.uniform(-0.09, 0.09))
    return np.array(S), np.array(T)
BLOCK_S, BLOCK_T = _blocks()

def shell_paint(P, n):
    """The outside of the shaft. Stone in irregular blocks; on the even sides, below Z_PANEL, a sunk metal panel
    with a signal line (orange and cyan in turn) that has one kink."""
    th, z = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
    du = ((th[:, None] - BLOCK_S[None, :, 0] + pi) % (2 * pi) - pi) * R_OUT
    D = np.hypot(du, (z[:, None] - BLOCK_S[None, :, 1]) * 0.85)
    rows = np.arange(len(z))
    near = np.argmin(D, axis=1)
    d1 = D[rows, near]
    D[rows, near] = 1e9
    e = (D.min(axis=1) - d1) / 2                               # about the distance to the joint between two blocks
    c = stone(P, n, 3, BLOCK_T[near]) * (1 - 0.78 * (1 - smooth(0.010, 0.034, e)))[:, None]
    c = c * (0.80 + 0.20 * smooth(Z_PANEL - 0.02, Z_PANEL + 0.25, z))[:, None]     # shadow of the slabs
    s = ((th - A0) % (2 * pi)) / (2 * pi / NS)
    k = np.floor(s).astype(int)
    u = (s - k - 0.5) * (2 * pi / NS) * R_OUT                  # metres from the middle of the side
    inside = (k % 2 == 0) & (z < Z_PANEL) & (np.abs(u) < 0.105)
    if inside.any():
        m_ = metal(P, n, 17, rust=0.25, tone=-0.20)
        uu = u * np.where(k % 4 == 0, 1.0, -1.0)               # the kink goes the other way on every second panel
        d = np.minimum(np.minimum(seg_dist(uu, z, (0.04, 0.55), (0.04, 0.90)), seg_dist(uu, z, (0.04, 0.90), (-0.04, 1.00))),
                       seg_dist(uu, z, (-0.04, 1.00), (-0.04, 1.27)))
        glow = np.where((k % 4 == 0)[:, None], np.array(ORANGE)[None, :], np.array(CYAN)[None, :])
        m_ = m_ * (1 - 0.5 * (1 - smooth(0.085, 0.105, np.abs(u))))[:, None]
        m_ = m_ + glow * (0.30 * (1 - smooth(0.010, 0.060, d)))[:, None]
        g = (1 - smooth(0.008, 0.018, d))[:, None]
        m_ = m_ * (1 - g) + glow * 1.15 * g
        c = np.where(inside[:, None], m_, c)
    return c

def inner_paint(P, n):
    """The inside of the broken shell: stone in shadow."""
    return stone(P, n, 9, -0.10) * 0.62

def debris_paint(P, n):
    """The broken core that fills the shell: dark rubble with bits of metal."""
    k = smooth(0.25, 0.55, noise(P * 2.3, 21))
    return mix(stone(P, n, 13, -0.16) * 0.72, np.array(MT[1][1]) * 0.8, k)

def cable_paint(col, end):
    """A cable of one colour; the last centimetres before `end` are bare copper."""
    c0, e = np.array(col), np.array(end)
    def paint(P, n):
        c = np.tile(c0 * (0.72 + 0.36 * shade(n)), (len(P), 1))
        return mix(c, COPPER, 1 - smooth(0.05, 0.08, np.linalg.norm(P - e, axis=1)))
    return paint

# ------------------------------------------------------------------ parts
def polar(r, a, z):
    return V((r * cos(a), r * sin(a), z))

def corner(k):
    return A0 + 2 * pi * k / NS

def quad(m, a, b, c, d, paint, mat, line=None, flip=False):
    """A quad that need not be flat, as two triangles (`flip` takes the other diagonal)."""
    if flip:
        m.face((a, b, d), paint, mat, line); m.face((b, c, d), paint, mat, line)
    else:
        m.face((a, b, c), paint, mat, line); m.face((a, c, d), paint, mat, line)

def step(m, rng, r_out, r_in, z0, z1, seed, n=8, bevel=0.03):
    """One step of the base: a ring of n stones of uneven length, height and depth with bevelled upper edges.
    The inner sides lie under the next part and are left out."""
    cuts = [2 * pi * (i + 0.5 + rng.uniform(-0.12, 0.12)) / n for i in range(n)]
    for i in range(n):
        a, b = cuts[i], cuts[(i + 1) % n] + (2 * pi if i == n - 1 else 0)
        r, zt = r_out * rng.uniform(0.965, 1.0), z1 + rng.uniform(-0.025, 0.02)
        paint = stone_paint(seed + i, rng.uniform(-0.07, 0.07))
        m.part(polar(r_in * 0.8, (a + b) / 2, (z0 + zt) / 2))   # inside the chord of the widest stone
        lo, mid, up = [polar(r, x, z0) for x in (a, b)], [polar(r, x, zt - bevel) for x in (a, b)], [polar(r - bevel, x, zt) for x in (a, b)]
        inn = [polar(r_in, x, zt) for x in (a, b)]
        m.face((lo[0], lo[1], mid[1], mid[0]), paint, STONE, STONE_JOINT)
        m.face((mid[0], mid[1], up[1], up[0]), paint, STONE)
        m.face((up[0], up[1], inn[1], inn[0]), paint, STONE, STONE_JOINT)
        for j in (0, 1):
            m.face((lo[j], mid[j], up[j], inn[j], polar(r_in, (a, b)[j], z0)), paint, STONE, STONE_JOINT)

def obox(m, az, r0, r1, hw, z0, z1, paint, mat, line=None, bevel=0.0):
    """A box lying along the direction `az` (radians) from the axis: from r0 to r1, hw to either side, z0 to z1.
    No underside. bevel slopes the outer upper edge."""
    e, t = V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0))
    def pt(r, s, z):
        return e * r + t * s + V((0, 0, z))
    m.part(pt((r0 + r1) / 2, 0, (z0 + z1) / 2))
    m.face((pt(r1, -hw, z0), pt(r1, hw, z0), pt(r1, hw, z1 - bevel), pt(r1, -hw, z1 - bevel)), paint, mat, line)
    m.face((pt(r0, -hw, z0), pt(r0, hw, z0), pt(r0, hw, z1), pt(r0, -hw, z1)), paint, mat, line)
    m.face((pt(r0, -hw, z1), pt(r0, hw, z1), pt(r1 - bevel, hw, z1), pt(r1 - bevel, -hw, z1)), paint, mat, line)
    if bevel:
        m.face((pt(r1 - bevel, -hw, z1), pt(r1 - bevel, hw, z1), pt(r1, hw, z1 - bevel), pt(r1, -hw, z1 - bevel)), paint, mat)
    for s in (-hw, hw):
        m.face((pt(r0, s, z0), pt(r1, s, z0), pt(r1, s, z1 - bevel), pt(r1 - bevel, s, z1), pt(r0, s, z1)), paint, mat, line)

def collar(m, r, r_in, z0, z1, paint, a_from=0, a_to=NS, line=METAL_EDGE, bottom=False):
    """A metal ring round the shaft over the sides a_from..a_to - 1, with a level rim; open ends are closed."""
    for k in range(a_from, a_to):
        a, b = corner(k), corner(k + 1)
        m.part(polar((r + r_in) / 2, (a + b) / 2, (z0 + z1) / 2))
        m.face((polar(r, a, z0), polar(r, b, z0), polar(r, b, z1), polar(r, a, z1)), paint, METAL, line)
        m.face((polar(r, a, z1), polar(r, b, z1), polar(r_in, b, z1), polar(r_in, a, z1)), paint, METAL, line)
        if bottom:
            m.face((polar(r, a, z0), polar(r, b, z0), polar(r_in, b, z0), polar(r_in, a, z0)), paint, METAL)
        for x, end in ((a, k == a_from), (b, k == a_to - 1)):
            if end and a_to - a_from < NS:
                m.face((polar(r, x, z0), polar(r_in, x, z0), polar(r_in, x, z1), polar(r, x, z1)), paint, METAL, line)

def shell(m, rng):
    """The hollow shaft: the outside in rough facets up to the broken rim, the rim, the inside and a floor of
    debris that slants with the rim. Every corner has its own rim height (TOP); the facets get rougher towards the rim."""
    def levels(k):
        t = TOP[k]
        base = min(Z_PANEL, t)
        zs = [Z_SHAFT, 0.95, base] + [base + (t - base) * f for f in (0.30, 0.66, 1.0)]
        out = []
        for i, z in enumerate(zs):
            rough = 0.0 if i < 3 or t <= base else 0.016
            bulge = 0.035 * (i == 4) * smooth(1.7, 2.1, t)         # the spur bulges like a boulder below its top
            out.append(polar(R_OUT + bulge + rng.uniform(-rough, rough), corner(k) + rng.uniform(-rough, rough), z))
        return out
    cols = [levels(k) for k in range(NS)]
    rim = [polar(R_IN, corner(k), TOP[k] - rng.uniform(0.0, 0.10)) for k in range(NS)]
    heap = [polar(R_IN, corner(k), max(Z_FLOOR, TOP[k] - rng.uniform(0.30, 0.46))) for k in range(NS)]
    rim_paint = stone_paint(5, 0.06)
    for k in range(NS):
        j = (k + 1) % NS
        mid = (corner(k) + corner(k) + 2 * pi / NS) / 2
        for i in range(5):
            m.part((0, 0, (cols[k][i].z + cols[j][i + 1].z) / 2))
            quad(m, cols[k][i], cols[j][i], cols[j][i + 1], cols[k][i + 1], shell_paint, STONE, flip=(k + i) % 2 == 0)
        m.part(polar((R_OUT + R_IN) / 2, mid, min(TOP[k], TOP[j]) - 0.6))
        quad(m, cols[k][5], cols[j][5], rim[j], rim[k], rim_paint, STONE, STONE_JOINT, flip=TOP[k] > TOP[j])
        m.part(polar(R_IN * 3, mid, 1.5))                       # the inside faces the axis
        m.face((rim[k], rim[j], heap[j], heap[k]), inner_paint, STONE)
        m.part((0, 0, 0))
        m.face((heap[k], heap[j], V((-0.03, 0.04, 1.52))), debris_paint, STONE)

def slab(m, rng, k, top, seed):
    """A stone slab standing against side k of the shaft, from inside the collar up to `top`, its upper edge
    broken off slanting. Closed behind, because the tallest stand clear of the broken shell."""
    a, b = corner(k) + 0.035, corner(k + 1) - 0.035
    ro, ri = 0.585 * rng.uniform(0.985, 1.0), 0.46
    ha, hb = top + rng.uniform(-0.07, 0.03), top + rng.uniform(-0.07, 0.03)
    paint = stone_paint(seed, rng.uniform(-0.03, 0.09), joints=[z for z in (0.86 + rng.uniform(-0.06, 0.06), 1.16 + rng.uniform(-0.05, 0.05)) if z < top - 0.12])
    c = (a + b) / 2
    m.part(polar((ro + ri) / 2, c, 1.0))
    oa, ob, ia, ib = polar(ro, a, Z_SHAFT), polar(ro, b, Z_SHAFT), polar(ri, a, Z_SHAFT), polar(ri, b, Z_SHAFT)
    ta, tb, tc = polar(ro, a, ha), polar(ro, b, hb), polar(ro + 0.03, c + rng.uniform(-0.05, 0.05), max(ha, hb) + 0.05)
    oc = V((tc.x, tc.y, Z_SHAFT))                              # the ridge stands upright, so both facets are flat
    ua, ub = polar(ri, a, ha + 0.04), polar(ri, b, hb + 0.04)
    m.face((oa, oc, tc, ta), paint, STONE, STONE_JOINT)
    m.face((oc, ob, tb, tc), paint, STONE, STONE_JOINT)
    m.face((ia, ib, ub, ua), paint, STONE)
    m.face((oa, ia, ua, ta), paint, STONE, STONE_JOINT)
    m.face((ob, ib, ub, tb), paint, STONE, STONE_JOINT)
    m.part(polar((ro + ri) / 2, c, top - 0.5))
    for tri in ((ta, tc, ua), (tc, ub, ua), (tc, tb, ub)):
        m.face(tri, paint, STONE, STONE_JOINT)

def beam(m, p0, p1, w, d, paint, mat=METAL, line=METAL_EDGE):
    """A straight bar from p0 to p1 with a cross section of w by d; closed at p1, open at p0 (inside something)."""
    p0, p1 = V(p0), V(p1)
    a, e1, e2 = frame(p1 - p0)
    offs = [e1 * w / 2 + e2 * d / 2, -e1 * w / 2 + e2 * d / 2, -e1 * w / 2 - e2 * d / 2, e1 * w / 2 - e2 * d / 2]
    m.part((p0 + p1) / 2)
    for i in range(4):
        j = (i + 1) % 4
        m.face((p0 + offs[i], p0 + offs[j], p1 + offs[j], p1 + offs[i]), paint, mat, line)
    m.face([p1 + o for o in offs], paint, mat, line)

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
def cables(m, rng):
    """Cables from the hollow: most rise, bend to the open front right and hang over the rim; a few stand up frayed."""
    colours = [BLACK, ORANGE, BLACK, CYAN, ORANGE, BLACK]
    for i, col in enumerate(colours):
        az = radians(266 + 92 * (i + rng.uniform(-0.35, 0.35)) / (len(colours) - 1))
        d, t = V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0))
        s = V((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), Z_FLOOR))
        h, ro, drop, curl = rng.uniform(1.74, 1.96), rng.uniform(0.65, 0.74), rng.uniform(0.15, 0.70), rng.uniform(-0.16, 0.16)
        ze = max(0.95, h - 0.16 - drop)
        pts = [s, V((s.x, s.y, 0)) * 0.8 + d * 0.06 + V((0, 0, h - 0.22)), d * 0.30 + V((0, 0, h)),
               d * (ro - 0.07) + t * (curl * 0.3) + V((0, 0, h - 0.16)), d * (ro - 0.02) + t * (curl * 0.7) + V((0, 0, (h - 0.16 + ze) / 2)),
               d * (ro - 0.03 * abs(curl) / 0.16) + t * curl + V((0, 0, ze))]
        tube(m, pts, rng.uniform(0.022, 0.031), cable_paint(col, pts[-1]))
    for col, az, h in ((ORANGE, 300, 2.10), (CYAN, 20, 2.02), (BLACK, 215, 2.16)):
        d = V((cos(radians(az)), sin(radians(az)), 0))
        s = d * 0.10 + V((0, 0, Z_FLOOR))
        pts = [s, d * 0.14 + V((0, 0, h - 0.50)), d * 0.20 + V((0, 0, h - 0.14)), d * 0.34 + V((0, 0, h))]
        tube(m, pts, 0.024, cable_paint(col, pts[-1]))

def build(v):
    rng = random.Random(v['seed'])
    m = Model()
    step(m, rng, 0.775, 0.60, FOOT, 0.16, 100)
    step(m, rng, 0.70, 0.56, 0.10, 0.34, 120)
    clamp = metal_paint(31, rust=0.45)
    for k in range(4):                                         # a clamp over every second side of the base
        az = radians(45 + 90 * k)
        obox(m, az, 0.60, 0.785, 0.075, FOOT, 0.25, clamp, METAL, METAL_EDGE, bevel=0.04)
        obox(m, az, 0.52, 0.70, 0.055, 0.20, 0.47, clamp, METAL, METAL_EDGE, bevel=0.05)
    collar(m, 0.635, 0.45, 0.30, 0.62, metal_paint(33, bolts=(0.635 * sin(pi / NS), 0.30, 0.62)), line=METAL_GAP)
    shell(m, rng)
    for k, top in SLAB_TOP.items():
        slab(m, rng, k, top, 60 + k)
    a_from, a_to, z0, z1 = BAND
    collar(m, 0.555, 0.45, z0, z1, metal_paint(35, rust=0.4, bolts=(0.555 * sin(pi / NS), z0, z1)), a_from, a_to + 1, METAL_GAP, bottom=True)
    girder = metal_paint(37, rust=0.5, tone=0.06)
    beam(m, (-0.10, 0.06, 1.0), (-0.17, 0.11, 2.26), 0.10, 0.07, girder)
    beam(m, (0.11, 0.02, 1.0), (0.15, -0.03, 2.08), 0.10, 0.07, girder)
    beam(m, (-0.02, 0.17, 1.0), (0.19, -0.10, 2.18), 0.08, 0.06, girder)
    for z in (1.72, 1.95):                                     # rungs between the first two
        f = (z - 1.0) / 1.26
        beam(m, (-0.10 - 0.07 * f, 0.06 + 0.05 * f, z), (0.11 + 0.04 * (z - 1.0) / 1.08, 0.02 - 0.05 * (z - 1.0) / 1.08, z + 0.03), 0.07, 0.05, girder)
    cables(m, rng)
    for az, r, s, h in v['rubble']:                            # broken stones lying on the steps
        a = radians(az)
        rock(m, (r * cos(a), r * sin(a)), (s, s * 0.85, h), rock_paint(ST[0][1], ST[2][1], rng), rng, mat=STONE, n=10,
             top=0.6, line=STONE_JOINT)
    lo, hi = m.bounds()
    reach = max(sqrt(p.x * p.x + p.y * p.y) for f in m.faces for p in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

VARIANTS = {'': dict(seed=11, rubble=[(285, 0.66, 0.085, 0.31), (318, 0.655, 0.065, 0.27), (5, 0.66, 0.075, 0.42),
                                      (160, 0.67, 0.07, 0.29), (95, 0.66, 0.06, 0.40)])}

run(__file__, 'ruined_column', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=1200, half=(RADIUS, RADIUS), height=HEIGHT, frame=(3.0, 1.15))
