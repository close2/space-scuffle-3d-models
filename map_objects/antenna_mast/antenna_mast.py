"""Antenna mast: a derelict lattice mast of rusting steel on a stepped footing. It is bent at the junction box half
way up; on its head hangs a large broken dish, tilted up, with its feed on struts, and cables hang from the dish,
the head and the junction box.

Request: docs/media/map-objects-3d.md of the game, section 3. Height 2.8, radius 0.8, at most 1,500 triangles. A
decoration: the game turns it to any direction, so it is built all round. Sprite: antenna_mast.png.

The kit has no parts for it; they are written here: `tube` (legs, braces, struts and, three-sided, the cables),
`block` (footing and boxes), `lattice` (a tapering four-legged section with cross braces) and `dish` (a thin
paraboloid shell with an inner and an outer side, cells missing where it is broken).

Run: kit/mapobject.sh antenna_mast     (writes antenna_mast.glb, .blend, tex/atlas.png, overview.jpg)"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/doodads/orbital_foundry/sprites/antenna_mast.png'
MATERIALS = [dict(name='mast', rough=0.75)]

HEIGHT, RADIUS = 2.8, 0.8
UP = V((0, 0, 1))
TURN = radians(40.0)                  # the mast stands corner-on to the camera, as in the sprite
HINT = V((cos(TURN), sin(TURN), 0))
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())

# colours read off the sprite (sRGB); its 10/50/90 % tones are .18 .16 .14 / .35 .31 .29 / .69 .63 .53
STEEL = np.array(L(0.34, 0.36, 0.36))
STEEL_DARK = np.array(L(0.22, 0.22, 0.22))
RUST = np.array(L(0.46, 0.29, 0.20))
RUST_PALE = np.array(L(0.62, 0.43, 0.28))
YELLOW = np.array(L(0.74, 0.58, 0.30))
PATINA = np.array(L(0.40, 0.50, 0.50))
DISH_PALE = np.array(L(0.73, 0.68, 0.585))
DISH_SHADE = np.array(L(0.52, 0.48, 0.43))
STONE = np.array(L(0.36, 0.33, 0.31))
CABLE = np.array(L(0.25, 0.235, 0.23))
WEAR = (L(0.62, 0.58, 0.52), 0.009, 0.45)           # pale worn edges
SEAM = (L(0.25, 0.20, 0.17), 0.010, 0.55)           # the seams between the dish's panels
DARK_EDGE = (L(0.14, 0.13, 0.13), 0.006, 0.4)

def noise(P, seed):
    """Smooth blotches, 0..1, about 0.2 m across."""
    v = (np.sin(P @ np.array([9.1, 5.3, 7.7]) + seed) + np.sin(P @ np.array([-6.3, 11.9, 4.1]) + 2.1 * seed)
         + 0.6 * np.sin(P @ np.array([17.3, -13.1, 21.7]) + 0.7 * seed) + 0.6 * np.sin(P @ np.array([-23.9, 19.1, -15.3]) + 1.3 * seed))
    return 0.5 + v / 6.4

def mix(col, other, k):
    return col * (1 - k[:, None]) + other[None, :] * k[:, None]

def metal(base, rust=0.5, seed=1.0, patina=0.0):
    """Paint of worn metal: `base` shaded by the facet's turn to the light, rust blotches (amount 0..1), optional
    blue-green patina."""
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        col = np.tile(base, (len(P), 1)) * (0.86 + 0.28 * noise(P, seed + 3.0))[:, None]
        if patina:
            col = mix(col, PATINA, smooth(0.52, 0.80, noise(P * 0.8, seed + 11.0)) * patina)
        k = smooth(0.62 - 0.30 * rust, 0.86 - 0.30 * rust, noise(P, seed))
        col = mix(col, RUST, k * 0.9)
        col = mix(col, RUST_PALE, smooth(0.80, 0.95, noise(P * 1.7, seed + 5.0)) * k)
        return col * (0.80 + 0.36 * s)
    return paint

def quad(m, q, paint, line):
    """A four-cornered face: one quad where it is flat, else two triangles."""
    n = (q[1] - q[0]).cross(q[3] - q[0])
    if n.length > 1e-9 and abs((q[2] - q[0]).dot(n.normalized())) < 0.002:
        m.face(q, paint, 0, line)
    else:
        m.face((q[0], q[1], q[2]), paint, 0, line)
        m.face((q[0], q[2], q[3]), paint, 0, line)

def tube(m, pts, radius, sides, paint, line=None, hint=None, phase=0.0, caps=(False, False)):
    """A tube of `sides` sides along the points `pts`; `radius` is one number or one per point. `hint` and `phase`
    set how the section is turned (four sides, phase pi/4: a square bar with a flat towards `hint`). `caps`: close
    the start and the end; an end without a cap must lie inside another part."""
    pts = [V(p) for p in pts]
    n = len(pts)
    radii = radius if isinstance(radius, (list, tuple)) else [radius] * n
    e1 = V(hint) if hint is not None else (pts[1] - pts[0]).orthogonal()
    rings = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n - 1)] - pts[max(i - 1, 0)]).normalized()
        e1 = e1 - t * e1.dot(t)
        e1 = e1.normalized() if e1.length > 1e-6 else t.orthogonal().normalized()
        e2 = t.cross(e1)
        rings.append([p + (e1 * cos(phase + 2 * pi * j / sides) + e2 * sin(phase + 2 * pi * j / sides)) * radii[i] for j in range(sides)])
    for i in range(n - 1):
        m.part((pts[i] + pts[i + 1]) / 2)
        for j in range(sides):
            k = (j + 1) % sides
            quad(m, (rings[i][j], rings[i][k], rings[i + 1][k], rings[i + 1][j]), paint, line)
    if caps[0]:
        m.part(pts[1]); m.face(rings[0], paint, 0, line)
    if caps[1]:
        m.part(pts[-2]); m.face(rings[-1], paint, 0, line)

def block(m, c, a, e1, e2, hx, hy, z0, z1, paint, line=WEAR, top=1.0, bottom=True):
    """A box about the axis `a` through c, from z0 to z1 along it, half sizes hx (along e1) and hy (along e2); its
    upper end is `top` times as wide. Without `bottom` it stands open on the foot plane or in another part."""
    lo = [c + a * z0 + e1 * (hx * sx) + e2 * (hy * sy) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    hi = [c + a * z1 + e1 * (hx * top * sx) + e2 * (hy * top * sy) for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
    m.part(c + a * ((z0 + z1) / 2))
    for i in range(4):
        j = (i + 1) % 4
        quad(m, (lo[i], lo[j], hi[j], hi[i]), paint, line)
    m.face(hi, paint, 0, line)
    if bottom:
        m.face(lo, paint, 0, line)

def axes(a):
    """Two unit vectors across the axis a, the first as near to HINT as can be."""
    e1 = (HINT - a * HINT.dot(a)).normalized()
    return e1, a.cross(e1)

SIGNS = ((1, 1), (-1, 1), (-1, -1), (1, -1))

def lattice(m, o, a, h0, h1, length, t_leg, t_brace, panels, leg, seed):
    """A tapering lattice section from o along a: four square legs (half distance h0 at o, h1 at `length`) from
    t_leg[0] to t_leg[1] of the length, and between t_brace[0] and t_brace[1] `panels` panels, each with a cross on
    every face and a frame above and below. The ends of braces and frames lie in the legs."""
    e1, e2 = axes(a)
    def corner(k, t):
        h = h0 + (h1 - h0) * t
        return o + a * (length * t) + (e1 * SIGNS[k][0] + e2 * SIGNS[k][1]) * h
    leg_paint, brace_paint = metal(STEEL * 1.08, 0.35, seed, 0.65), metal(STEEL * 1.05, 0.45, seed + 2.0, 0.55)
    for k in range(4):
        tube(m, [corner(k, t_leg[0]), corner(k, t_leg[1])], leg * sqrt(2), 4, leg_paint, WEAR, hint=e1, phase=pi / 4)
    ts = [t_brace[0] + (t_brace[1] - t_brace[0]) * i / panels for i in range(panels + 1)]
    for i, t in enumerate(ts):
        for k in range(4):
            tube(m, [corner(k, t), corner((k + 1) % 4, t)], leg * 0.62, 3, brace_paint, None, hint=a, phase=pi / 2)
            if i < panels:
                kk, t1 = (k + 1) % 4, ts[i + 1]
                tube(m, [corner(k, t), corner(kk, t1)], leg * 0.58, 3, brace_paint, None, hint=a)
                tube(m, [corner(kk, t), corner(k, t1)], leg * 0.58, 3, brace_paint, None, hint=a)
    return corner

def box_paint(c, a, e1, e2, hx, z0, z1, base, plate, seed, rust=0.5):
    """A box of the mast: `base` metal; each side carries a bolted plate of the colour `plate` (None: no plate)."""
    cn, an = np.array(c), np.array(a)
    under = metal(base, rust, seed, 0.25)
    def paint(P, n):
        col = under(P, n)
        nv = V(n)
        if plate is None or abs(nv.dot(a)) > 0.5:
            return col
        lat = np.array(a.cross(nv).normalized())
        h = ((P - cn) @ an - (z0 + z1) / 2) / ((z1 - z0) / 2)
        l = ((P - cn) @ lat) / hx
        s = float(np.dot(np.array(n), LIGHT))
        k = (1 - smooth(0.60, 0.66, np.abs(h))) * (1 - smooth(0.76, 0.80, np.abs(l)))
        chip = smooth(0.50, 0.75, noise(P * 1.6, seed + 7.0))
        col = mix(col, plate * (0.82 + 0.34 * s), k * (1 - 0.75 * chip))
        bolt = 1 - smooth(0.0, 0.11, np.hypot(np.abs(l) - 0.64, (np.abs(h) - 0.42) * (z1 - z0) / (2 * hx)))
        return mix(col, STEEL_DARK, bolt * 0.85)
    return paint

def stone_paint(seed):
    """The footing: dark stained concrete, rust runs from the legs."""
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        col = np.tile(STONE, (len(P), 1)) * (0.82 + 0.36 * noise(P * 1.3, seed))[:, None]
        col = mix(col, RUST * 0.8, smooth(0.55, 0.85, noise(P, seed + 4.0)) * 0.7)
        col = mix(col, PATINA * 0.8, smooth(0.62, 0.9, noise(P * 0.9, seed + 9.0)) * 0.45)
        return col * (0.78 + 0.40 * s)
    return paint

def cable_paint(seed):
    def paint(P, n):
        s = float(np.dot(np.array(n), LIGHT))
        col = mix(np.tile(CABLE, (len(P), 1)), RUST * 0.6, smooth(0.6, 0.9, noise(P * 2.0, seed)) * 0.6)
        return col * (0.75 + 0.5 * s)
    return paint

def hang(p, q, sag, out=V((0, 0, 0)), n=6):
    """Points of a cable hanging from p to q: `sag` lower in the middle, pushed sideways by `out` there."""
    return [V(p).lerp(V(q), i / n) + (V(out) - UP * sag) * (4 * (i / n) * (1 - i / n)) for i in range(n + 1)]

def dangle(p, out, length, rng, n=6):
    """Points of a torn cable that leaves p towards `out` (a vector of some centimetres) and hangs down `length`."""
    p, out = V(p), V(out)
    side = UP.cross(out).normalized()
    sway, curl = rng.choice((-1, 1)) * rng.uniform(0.05, 0.09), rng.uniform(0.05, 0.10)
    pts = [p, p + out * 0.8 - UP * (0.01 + 0.2 * out.length)]
    for i in range(1, n):
        t = i / (n - 1)
        pts.append(p + out * (1.3 + 0.5 * t) - UP * (0.05 + length * (t - 0.12 * t * t * t)) + side * (sway * sin(t * 3.6))
                   + out.normalized() * (curl * t * t * t))            # the loose end swings out
    return pts

def cable(m, pts, seed, r=0.017):
    """A cable: a thin three-sided tube, closed at both ends."""
    tube(m, pts, r, 3, cable_paint(seed), None, hint=UP + V((0.3, 0.2, 0)), caps=(True, True))

# the dish: rings of the paraboloid (metres from its axis), its focal length, thickness and number of panels
DISH_R, DISH_F, DISH_T, DISH_N = [0.0, 0.16, 0.31, 0.45, 0.57], 0.36, 0.03, 16

def dish_frame(d):
    u = d.cross(UP).normalized()
    return u, d.cross(u)

def dish_point(v, d, r, th, off=0.0):
    """A point of the dish with vertex v and axis d: r from the axis at the angle th, `off` behind the inner side."""
    u, w = dish_frame(d)
    return v + d * (r * r / (4 * DISH_F) - off) + (u * cos(th) + w * sin(th)) * r

def dish(m, v, d, missing):
    """The dish as a thin shell: every panel (ring i, sector j) has an inner and an outer face, and a wall on each
    side where the next panel is missing or the dish ends, so no back of a face can be seen."""
    u, w = dish_frame(d)
    vn, dn, un, wn = (np.array(x) for x in (v, d, u, w))
    def local(P):
        q = P - vn
        return np.hypot(q @ un, q @ wn), np.arctan2(q @ wn, q @ un)
    def inner(P, n):
        r, th = local(P)
        s = float(np.dot(np.array(n), LIGHT))
        col = ramp([(0.0, DISH_SHADE), (0.35, DISH_PALE * 0.9), (1.0, DISH_PALE)], np.clip(r / DISH_R[-1], 0, 1))
        col = col * (0.88 + 0.22 * noise(P * 1.5, 2.0))[:, None]
        col = mix(col, PATINA, smooth(0.55, 0.85, noise(P * 1.1, 6.0)) * 0.55)
        streak = smooth(0.55, 0.9, noise(np.stack([th * 2.2, r * 1.5, th * 0.7], axis=1), 4.0))
        col = mix(col, RUST_PALE, streak * smooth(0.25, 0.95, r / DISH_R[-1]) * 0.75)
        col = mix(col, RUST, smooth(0.93, 1.0, r / DISH_R[-1]) * 0.8)                   # the rim
        return col * (0.74 + 0.40 * s)
    outer = metal(STEEL * 0.95, 0.7, 8.0, 0.5)
    edge = metal(RUST * 0.8, 0.9, 5.0)
    rings = len(DISH_R) - 1
    def th(j):
        return 2 * pi * j / DISH_N
    def has(i, j):
        return 0 <= i < rings and (i, j % DISH_N) not in missing
    for i in range(rings):
        for j in range(DISH_N):
            if not has(i, j):
                continue
            r0, r1, t0, t1 = DISH_R[i], DISH_R[i + 1], th(j), th(j + 1)
            for off, centre, paint in ((0.0, v - d * 5, inner), (DISH_T, v + d * 5, outer)):
                q = [dish_point(v, d, r1, t0, off), dish_point(v, d, r1, t1, off)]
                q += [dish_point(v, d, r0, t1, off), dish_point(v, d, r0, t0, off)] if r0 > 0 else [dish_point(v, d, 0, 0, off)]
                m.part(centre)
                m.face(q, paint, 0, SEAM)
            m.part(dish_point(v, d, (r0 + r1) / 2, (t0 + t1) / 2, DISH_T / 2))
            walls = [((r1, t0), (r1, t1), not has(i + 1, j)), ((r0, t0), (r1, t0), not has(i, j - 1)), ((r0, t1), (r1, t1), not has(i, j + 1))]
            if r0 > 0:
                walls.append(((r0, t0), (r0, t1), not has(i - 1, j)))
            for (ra, ta), (rb, tb), open_ in walls:
                if open_:
                    m.face((dish_point(v, d, ra, ta), dish_point(v, d, rb, tb), dish_point(v, d, rb, tb, DISH_T),
                            dish_point(v, d, ra, ta, DISH_T)), edge, 0, None)

def build_footing(m):
    """The stepped footing and the four sockets the legs stand in."""
    e1, e2 = axes(UP)
    o = V((0, 0, 0))
    block(m, o, UP, e1, e2, 0.30, 0.30, FOOT, 0.10, stone_paint(1.0), top=0.93, bottom=False)
    block(m, o, UP, e1, e2, 0.23, 0.23, 0.07, 0.29, stone_paint(2.0), top=0.88, bottom=False)

def build_head(m, h, d, v):
    """On the head: the pivot drum, the arm to the dish's hub, the hub, and the feed on its rod and struts."""
    u, w = dish_frame(d)
    pv = h + UP * 0.09
    drum = metal(STEEL_DARK * 1.25, 0.6, 12.0)
    tube(m, [pv - u * 0.15, pv + u * 0.15], 0.085, 6, drum, WEAR, hint=UP, caps=(True, True))
    back = v - d * 0.15
    tube(m, [pv - UP * 0.04, back + d * 0.05], 0.062 * sqrt(2), 4, metal(RUST * 0.85, 0.7, 13.0), WEAR, hint=u, phase=pi / 4)
    tube(m, [v + d * 0.005, back], [0.19, 0.11], 6, metal(STEEL * 0.8, 0.7, 14.0), WEAR, hint=u, caps=(True, True))    # seen through the dish's holes
    feed = v + d * 0.33
    rod = metal(STEEL * 0.9, 0.5, 15.0)
    tube(m, [v - d * 0.01, feed], 0.03 * sqrt(2), 4, rod, None, hint=u, phase=pi / 4)
    tube(m, [feed - d * 0.03, feed + d * 0.07, feed + d * 0.13], [0.075, 0.075, 0.04], 6, metal(STEEL_DARK * 1.3, 0.5, 16.0), WEAR, hint=u,
         caps=(True, True))
    for k, reach in ((0, 1.0), (1, 1.0), (2, 0.55)):          # the third strut is torn off half way
        a = dish_point(v, d, 0.50, 2 * pi * (k / 3 + 1 / 32) + 0.5, DISH_T / 2)
        tube(m, [a, a.lerp(feed + d * 0.03, reach)], 0.017, 3, rod, None, hint=d, caps=(False, reach < 1))

def build(p):
    rng = random.Random(p['seed'])
    m = Model()
    build_footing(m)
    # the lower section, the junction box where the mast is bent, the upper section, the head
    o_a, a1 = V((0, 0, 0.26)), lean(p['lean'][0], p['lean'][1])
    e1, e2 = axes(a1)
    corner = lattice(m, o_a, a1, 0.185, 0.130, 0.74, (0.0, 1.0), (0.15, 0.90), 2, 0.032, 1.0)
    for k in range(4):                                         # the feet the legs stand in: sloped blocks on the corners
        c = corner(k, 0.0)
        block(m, V((c.x, c.y, 0)), UP, *axes(UP), 0.085, 0.085, FOOT, 0.37, stone_paint(20.0 + k), top=0.62, bottom=False)
    block(m, o_a, a1, e1, e2, 0.168, 0.168, 0.68, 0.97, box_paint(o_a, a1, e1, e2, 0.168, 0.68, 0.97, STEEL * 0.9, YELLOW, 3.0))
    side = o_a + a1 * 0.81 - e1 * 0.225
    block(m, side, a1, e1, e2, 0.07, 0.095, -0.10, 0.10, metal(STEEL_DARK * 1.3, 0.5, 4.0))
    o_b, a2 = o_a + a1 * 0.94, lean(p['bend'][0], p['bend'][1])
    f1, f2 = axes(a2)
    lattice(m, o_b, a2, 0.115, 0.100, 0.42, (0.0, 1.0), (0.12, 0.84), 1, 0.029, 5.0)
    block(m, o_b, a2, f1, f2, 0.142, 0.142, 0.38, 0.68, box_paint(o_b, a2, f1, f2, 0.142, 0.38, 0.68, RUST * 0.95, RUST_PALE * 0.9, 6.0, 0.7))
    head_mid, h = o_b + a2 * 0.53, o_b + a2 * 0.68
    # the dish
    d = lean(p['dish'][0], p['dish'][1])
    u, w = dish_frame(d)
    v = h + UP * p['dish'][2] - V((d.x, d.y, 0)).normalized() * 0.10
    low = -pi / 2 if w.z > 0 else pi / 2                       # the angle of the dish's lowest point
    j_up = int(round((low + pi) / (2 * pi / DISH_N)))
    missing = ({(3, (j_up + j) % DISH_N) for j in (1, 2, 3, 4, 10)} | {(2, (j_up + j) % DISH_N) for j in (2, 3)}
               | {(1, (j_up + 3) % DISH_N)})
    dish(m, v, d, missing)
    build_head(m, h, d, v)
    # cables
    box_mid = o_a + a1 * 0.825
    cable(m, hang(head_mid + f2 * 0.135, box_mid + e2 * 0.16, 0.16, f2 * 0.16), 1.0)
    cable(m, hang(head_mid - f1 * 0.135, side - e1 * 0.06 + a1 * 0.05, 0.22, -f1 * 0.10), 2.0)
    cable(m, hang(side - a1 * 0.08, V((0, 0, 0.24)) - e1 * 0.20, 0.06, -e1 * 0.13 + e2 * 0.05), 3.0)
    cable(m, hang(v - d * 0.12 - u * 0.05, head_mid - f2 * 0.135, 0.18, -f2 * 0.12), 4.0)
    cable(m, dangle(box_mid + e1 * 0.155, e1 * 0.06, 0.42, rng), 5.0)
    cable(m, dangle(head_mid + f1 * 0.13, f1 * 0.06, 0.62, rng), 6.0)
    cable(m, dangle(box_mid - e2 * 0.155, -e2 * 0.06, 0.30, rng), 7.0)
    for th, length in ((low - 0.45, 0.78), (low + 0.30, 0.50), (low + 1.5, 0.36)):
        a = dish_point(v, d, DISH_R[-1] - 0.03, th, DISH_T / 2)
        out = V((a.x - v.x, a.y - v.y, 0)).normalized() * 0.035
        cable(m, dangle(a, out, length, rng), 8.0 + th)
    lo, hi = m.bounds()
    reach = max(sqrt(q.x * q.x + q.y * q.y) for f in m.faces for q in f['pts'])
    print('MAP reach from the middle %.3f (radius %.1f), top %.3f' % (reach, RADIUS, hi.z), flush=True)
    return m

# lean, bend: (degrees off the vertical, azimuth) of the lower and the upper section; dish: (tilt of its axis off the
# vertical, the azimuth it faces, height of its vertex above the head)
VARIANTS = {'': dict(seed=5, lean=(8.0, 165.0), bend=(16.0, 25.0), dish=(44.0, 215.0, 0.40))}

run(__file__, 'antenna_mast', VARIANTS, build, lambda key: REF, MATERIALS,
    tris=1500, half=(RADIUS, RADIUS), height=HEIGHT, frame=(3.4, 1.3))
