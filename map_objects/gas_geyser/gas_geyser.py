"""Gas geyser: a closed, massive ring of dark volcanic rock (blocky columns shoulder to shoulder with flat tops, a
wide low skirt of blocks at the foot) with thin glowing gold-amber cracks between the columns and a glowing crater.

Request: docs/media/map-objects-3d.md of the game, section 2, and the owner's later word: the gas is an effect the
game draws, so the file holds no plume. Within 2.5 x 2.5, about 0.7 high, 2,500 triangles. Sprite: gas_geyser_c3.png.

gas_geyser.glb: node `gas_geyser` (materials `rock`, `crack_glow`, `crater_glow`) and the empty node `fx_plume`
(no mesh) on the crater's axis at the crater floor, (0, 0, FLOOR) while modelling = (0, FLOOR, 0) in the file,
without rotation: its +Y points up. The gas effect starts there.
gas_geyser_empty.glb: the same rock with the cracks and the crater dark; `rock` is its only material; no fx node.

The rock is one closed surface, a height field over a plan of cells: rings of cells (ledges in the crater, rim
columns, three rows of skirt blocks, each row with its own count, so the joints are staggered) between circles of
shared corners. Every cell has a flat top, inset from its outline, at its own height; a bevel joins two neighbours'
tops, a small fan closes each corner. A joint that carries a crack gets a groove instead of the bevel: two walls
and a narrow floor of `crack_glow`; where a crack comes down between two columns onto a lower block, the corner fan
carries it down the face as a tapering strip. The amber light beside the cracks and in the crater is painted.

Run: kit/mapobject.sh gas_geyser [full] [empty] [nopic]"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from mapkit import *

REF = '/home/cl/scratch/blender-ref/map_objects/assets/textures/map_entities/gas_geyser_c3.png'
ROCK, GLOW, CRATER = 0, 1, 2
MATERIALS = [dict(name='rock', rough=0.9),
             dict(name='crack_glow', rough=0.6, color=L(1.0, 0.60, 0.12), emit=2.0),   # the floors of the cracks
             dict(name='crater_glow', rough=0.8, emit=1.3)]                           # glows in its atlas colours
HALF, TRIS, HEIGHT = 1.25, 2500, 0.70
FLOOR = 0.10                                    # height of the crater floor at the vent: where fx_plume sits
LIGHT = np.array(V((-0.35, -0.5, 0.8)).normalized())

# colours read off the sprite
BASALT, TOP = np.array(L(0.085, 0.072, 0.068)), np.array(L(0.24, 0.214, 0.2))
EDGE = np.array(L(0.50, 0.455, 0.43))
ROCK_EDGE = (tuple(EDGE), 0.016, 0.5)
CRACK_DARK = np.array(L(0.045, 0.038, 0.036))
HALO, CRATER_LIGHT = np.array(L(1.0, 0.56, 0.10)), np.array(L(0.95, 0.48, 0.10))
VENT_KEYS = [(0.0, L(1.0, 0.97, 0.72)), (0.07, L(1.0, 0.86, 0.38)), (0.15, L(1.0, 0.60, 0.13)),
             (0.26, L(0.82, 0.36, 0.06)), (0.40, L(0.50, 0.18, 0.04))]          # by distance from the axis, metres
WALL_KEYS = [(0.16, L(0.80, 0.34, 0.06)), (0.36, L(0.46, 0.17, 0.05)), (0.62, L(0.17, 0.085, 0.055))]   # by height
DARK_KEYS = [(0.0, L(0.03, 0.027, 0.027)), (0.40, L(0.085, 0.074, 0.07))]

# The plan. Circles of shared corners (radius, jitter); between two circles lies a row of cells.
CIRCLES = [0.35, 0.48, 0.70, 0.86, 1.02, 1.155]
JIT = [0.012, 0.016, 0.02, 0.02, 0.022, 0.045]
HEX = 0.026                                     # on a circle the joints of the outer row start this far out, those of
                                                # the inner row end this far in: the cells become honeycomb-like
# rows from the crater outward: cells, height from..to, inset from..to, random tilt, slope along the radius,
# share of chipped tops and how steeply the chip falls
ROWS = [dict(n=9, h=(0.27, 0.50), inset=(0.020, 0.030), tilt=0.10, slope=0.15, chips=0.0, chip=(0, 0)),         # ledges in the crater
        dict(n=11, h=(0.54, 0.70), inset=(0.022, 0.034), tilt=0.05, slope=0.0, chips=0.6, chip=(0.3, 0.7)),     # rim columns
        dict(n=17, h=(0.29, 0.47), inset=(0.024, 0.040), tilt=0.14, slope=-0.12, chips=0.7, chip=(0.4, 1.0)),
        dict(n=21, h=(0.13, 0.30), inset=(0.024, 0.042), tilt=0.20, slope=-0.22, chips=0.7, chip=(0.4, 1.0)),
        dict(n=25, h=(0.03, 0.14), inset=(0.024, 0.042), tilt=0.22, slope=-0.30, chips=0.6, chip=(0.4, 0.9))]   # skirt
RIM = (1,)                                      # the rows whose highest corner is lifted to HEIGHT
GROOVED = (1, 2, 3, 4)                            # rows whose joints between neighbours are dark grooves, not bevels
SEP = 0.075                                     # least distance of two corners on a circle, metres
FOOT_OUT, FUNNEL_Z = 0.035, 0.20                 # the foot line lies this far outside the last circle; funnel's rim
CRACKS, CRACK_W, CRACK_D = 10, 0.022, 0.04     # cracks starting at the rim; width and depth of a groove
GO, DOWN = {2: 1.0, 3: 0.8, 4: 0.45}, {2: 0.9, 3: 0.7}

# ------------------------------------------------------------------ the plan of cells
def layout(rng):
    """Corners and cells. Returns T with P (plan points), circ (circle of each corner), ring (corners of each circle
    by angle), vid (corner of a row's joint k: ('in' | 'out', row, k)), tag (the reverse), polys (cell -> corners,
    counter-clockwise; 'F' is the funnel inside the first circle, 'G' the ground outside the last) and
    half ((corner, next corner) -> cell)."""
    ends = [[] for _ in CIRCLES]
    for j, row in enumerate(ROWS):
        n, t0 = row['n'], rng.uniform(0, 2 * pi)
        for k in range(n):
            a = t0 + 2 * pi * (k + rng.uniform(-0.2, 0.2)) / n
            ends[j].append([a % (2 * pi), ('in', j, k)])
            ends[j + 1].append([(a + rng.uniform(-0.12, 0.12) * 2 * pi / n) % (2 * pi), ('out', j, k)])
    P, circ, vid, tag, ring = [], [], {}, {}, []
    for j, es in enumerate(ends):
        es.sort()
        sep = SEP / CIRCLES[j]
        for _ in range(40):                                  # push corners apart that lie too close
            for i in range(len(es)):
                a, b = es[i], es[(i + 1) % len(es)]
                gap = (b[0] - a[0]) % (2 * pi)
                if gap < sep:
                    a[0] -= (sep - gap) / 2; b[0] += (sep - gap) / 2
        ids = []
        for ang, t in es:
            r = CIRCLES[j] + rng.uniform(-1, 1) * JIT[j] + (0 if j in (0, len(ROWS)) else HEX if t[0] == 'in' else -HEX)
            vid[t] = len(P); tag[len(P)] = t; ids.append(len(P)); circ.append(j)
            P.append(V((r * cos(ang), r * sin(ang))))
        ring.append(ids)
    def arc(j, a, b):
        ids, out = ring[j], [a]
        i = ids.index(a)
        while out[-1] != b:
            i = (i + 1) % len(ids); out.append(ids[i])
        return out
    polys = {}
    for j, row in enumerate(ROWS):
        for k in range(row['n']):
            k2 = (k + 1) % row['n']
            polys[(j, k)] = arc(j + 1, vid['out', j, k], vid['out', j, k2]) + arc(j, vid['in', j, k], vid['in', j, k2])[::-1]
    polys['F'], polys['G'] = list(ring[0]), ring[-1][::-1]
    half = {(p[i], p[(i + 1) % len(p)]): c for c, p in polys.items() for i in range(len(p))}
    return dict(P=P, circ=circ, vid=vid, tag=tag, ring=ring, polys=polys, half=half)

def make_tops(rng, T):
    """corner[(v, cell)]: the corner of the cell's top above plan corner v (for 'G' the foot line, for 'F' the
    funnel's rim); tone[cell]."""
    P, corner, tone = T['P'], {}, {}
    T['chord'] = {}
    for c, poly in T['polys'].items():
        if c == 'F':
            for v in poly:
                corner[v, c] = V((P[v].x * 0.94, P[v].y * 0.94, FUNNEL_Z + rng.uniform(-0.015, 0.015)))
            continue
        if c == 'G':
            for v in poly:
                k = (P[v].length + FOOT_OUT) / P[v].length
                corner[v, c] = V((P[v].x * k, P[v].y * k, FOOT))
            continue
        row = ROWS[c[0]]
        pts = [P[v] for v in poly]
        cen = sum(pts, V((0, 0))) / len(pts)
        h, s = rng.uniform(*row['h']), rng.uniform(*row['inset'])
        for i in range(len(pts)):                            # a narrow cell gets a smaller inset, so its top keeps a width
            e = (pts[i] - pts[i - 1]).normalized()
            s = min(s, 0.4 * abs((cen - pts[i]).cross(e)))
        tilt = cen.normalized() * row['slope'] + V((rng.uniform(-1, 1), rng.uniform(-1, 1))) * row['tilt']
        tone[c] = rng.uniform(0.74, 1.2)
        for i, v in enumerate(poly):
            a, b, d = pts[i - 1], pts[i], pts[(i + 1) % len(pts)]
            e1, e2 = (b - a).normalized(), (d - b).normalized()
            n1, n2 = V((-e1.y, e1.x)), V((-e2.y, e2.x))               # inward, the outline runs counter-clockwise
            q = b + (n1 + n2) * (s / max(0.35, 1 + n1.dot(n2)))
            corner[v, c] = V((q.x, q.y, h + tilt.dot(q - cen)))
        if rng.random() < row['chips']:
            chip(rng, T, c, [corner[v, c] for v in poly], rng.uniform(*row['chip']))
    lift = HEIGHT - max(p.z for (v, c), p in corner.items() if c not in ('F', 'G') and c[0] in RIM)
    for (v, c), p in corner.items():
        if c not in ('F', 'G') and c[0] in RIM:
            p.z += lift
    T['corner'], T['tone'] = corner, tone

def chip(rng, T, c, cs, fall):
    """Chips a top: a chord between two of its corners cuts off one or two corners, and that part falls away from
    the chord (it stays flat). T['chord'][c] = (first corner, corners spanned)."""
    n, flat2 = len(cs), [V((p.x, p.y)) for p in cs]
    area = lambda ps: abs(sum(ps[i - 1].cross(ps[i]) for i in range(len(ps)))) / 2
    whole, ok = area(flat2), []
    for i in range(n):
        for k in (2, 3):
            if k < n - 1 and 0.07 * whole < area([flat2[(i + t) % n] for t in range(k + 1)]) < 0.4 * whole:
                ok.append((i, k))
    if ok:
        i, k = rng.choice(ok)
        e = (flat2[(i + k) % n] - flat2[i]).normalized()
        for t in range(1, k):
            cs[(i + t) % n].z -= min(fall * abs((flat2[(i + t) % n] - flat2[i]).cross(e)), max(0.0, cs[(i + t) % n].z - 0.0))
        T['chord'][c] = (i, k)

def crack_edges(rng, T):
    """The joints that carry a crack: from the crater along a joint between two rim columns, then down the skirt
    along the outlines of the blocks, forking now and then. None reaches the ground."""
    vid, tag, ring, circ, last = T['vid'], T['tag'], T['ring'], T['circ'], len(ROWS) - 1
    cr = set()
    def along(v, d, steps):
        ids = ring[circ[v]]
        w = ids[(ids.index(v) + d) % len(ids)]
        cr.add(frozenset((v, w)))
        kind, j, k = tag[w]
        if kind == 'in' and j < last and rng.random() < DOWN[j]:    # a joint of the row below starts here
            x = vid['out', j, k]
            cr.add(frozenset((w, x)))
            branch(x)
        elif steps and rng.random() < 0.3:
            along(w, d, steps - 1)
    def branch(v):
        if rng.random() < GO[circ[v]]:
            for d in ((-1, 1) if rng.random() < 0.22 else (rng.choice((-1, 1)),)):
                along(v, d, 1)
    for k in rng.sample(range(ROWS[1]['n']), CRACKS):
        cr.add(frozenset((vid['in', 1, k], vid['out', 1, k])))
        branch(vid['out', 1, k])
    T['cracks'] = cr
    T['grooves'] = set(cr)                                   # joints with a groove; those not in `cracks` stay dark
    for j in GROOVED:
        for k in range(ROWS[j]['n']):
            T['grooves'].add(frozenset((vid['in', j, k], vid['out', j, k])))

def groove_end(T, v, a, b):
    """The end at corner v of the floor of the crack between the cells a and b: the point on a's side and on b's."""
    pa, pb = T['corner'][v, a], T['corner'][v, b]
    d = V((pb.x - pa.x, pb.y - pa.y, 0.0))
    w = min(CRACK_W, 0.6 * d.length) / 2
    d.normalize()
    mid = V(((pa.x + pb.x) / 2, (pa.y + pb.y) / 2, max(FOOT, min(pa.z, pb.z) - CRACK_D)))
    return mid - d * w, mid + d * w

def around(T, v):
    """The cells at corner v in turn, each with the far end of the joint between it and the next one."""
    polys, half = T['polys'], T['half']
    start = next(c for c, p in polys.items() if v in p)
    out, c = [], start
    while True:
        u = polys[c][polys[c].index(v) - 1]
        out.append((c, u))
        c = half[(v, u)]
        if c == start:
            return out

# ------------------------------------------------------------------ paint
def seg_dist(P, a, b):
    a, b = np.array(a), np.array(b)
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(float(ab @ ab), 1e-12), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)

def mix(col, to, k):
    return col * (1 - k[:, None]) + np.asarray(to)[None, :] * k[:, None]

def grain(P):
    return 1 + 0.08 * np.sin(P @ np.array((31.0, 17.0, 23.0))) * np.sin(P @ np.array((-13.0, 29.0, 19.0)))

def rock_paint(T, tone, hi=None, lo=None):
    """Dark rock, lighter on faces turned up and to the painted light, darker towards the ground. hi: an edge
    (two points) that gets a pale line, lo: one that gets a dark one. With the glow on: amber beside the lit cracks
    and on what faces the crater's inside."""
    def paint(P, n):
        n = np.array(n)
        s = max(0.0, float(n @ LIGHT))
        col = ((BASALT + (TOP - BASALT) * s ** 1.3) * tone)[None, :] * (grain(P) * (0.70 + 0.30 * smooth(FOOT, 0.3, P[:, 2])))[:, None]
        if lo is not None:
            col = col * (1 - 0.5 * (1 - smooth(0.0, 0.06, seg_dist(P, *lo))))[:, None]
        if hi is not None:
            col = mix(col, EDGE * tone, 0.55 * (1 - smooth(0.0, 0.022, seg_dist(P, *hi))))
        if T['glow']:
            r = np.hypot(P[:, 0], P[:, 1])
            inward = np.clip(-(P[:, 0] * n[0] + P[:, 1] * n[1]) / np.maximum(r, 1e-6), 0, 1)
            col = mix(col, CRATER_LIGHT, 0.8 * smooth(0.62, 0.46, r) * (0.15 + 0.85 * inward))
            c = P.mean(axis=0)
            d = np.full(len(P), 9.0)
            for a, b in T['segs']:
                if min(np.linalg.norm(a - c), np.linalg.norm(b - c)) < 0.45:
                    d = np.minimum(d, seg_dist(P, a, b))
            col = mix(col, HALO, 0.7 * np.exp(-d / 0.022))
        return col
    return paint

def crater_paint(T, wall):
    """The inside of the crater: the funnel by distance from the vent (yellow-white, amber, dark orange), the wall
    by height; facets differ a little. Without the glow: dark rock."""
    def paint(P, n):
        f = 0.86 + 0.28 * ((sin(n[0] * 37.1 + n[1] * 91.7 + n[2] * 53.3) + 1) / 2)
        r = np.hypot(P[:, 0], P[:, 1])
        if not T['glow']:
            return ramp(DARK_KEYS, r) * (f * grain(P) * (0.8 + 0.5 * smooth(0.15, 0.6, P[:, 2])))[:, None]
        col = ramp(WALL_KEYS, P[:, 2]) if wall else ramp(VENT_KEYS, r)
        return col * (grain(P) * np.where(r < 0.1, 1.0, f))[:, None]
    return paint

# ------------------------------------------------------------------ the surface
def add(m, pts, paint, mat, line=None):
    """Notes one flat face; m is the list of them. `orient` turns them all before they go into the Model."""
    m.append(dict(pts=[V(p) for p in pts], paint=paint, mat=mat, line=line))

def quad(m, a, b, c, d, paint, mat):
    """a b c d in turn, not flat in general: two triangles along the shorter diagonal."""
    if (a - c).length <= (b - d).length:
        add(m, (a, b, c), paint, mat); add(m, (a, c, d), paint, mat)
    else:
        add(m, (a, b, d), paint, mat); add(m, (b, c, d), paint, mat)

def orient(faces):
    """The faces form one closed sheet (open only along the foot), so their winding follows from one of them: the
    first, a cell's top, looks up; every neighbour across a shared edge is turned to agree. Returns a Model."""
    key = lambda p: (round(p.x, 6), round(p.y, 6), round(p.z, 6))
    ks = [[key(p) for p in f['pts']] for f in faces]
    at = {}
    for i, k in enumerate(ks):
        for a, b in zip(k, k[1:] + k[:1]):
            at.setdefault(frozenset((a, b)), []).append(i)
    def normal(pts):
        n = V((0, 0, 0))
        for i, p in enumerate(pts):
            q = pts[(i + 1) % len(pts)]
            n += V(((p.y - q.y) * (p.z + q.z), (p.z - q.z) * (p.x + q.x), (p.x - q.x) * (p.y + q.y)))
        return n
    if normal(faces[0]['pts']).z < 0:
        faces[0]['pts'].reverse(); ks[0].reverse()
    seen, todo = {0}, [0]
    while todo:
        i = todo.pop()
        for a, b in zip(ks[i], ks[i][1:] + ks[i][:1]):
            for j in at[frozenset((a, b))]:
                if j not in seen:
                    if (a, b) in zip(ks[j], ks[j][1:] + ks[j][:1]):      # runs the same way: turn it
                        faces[j]['pts'].reverse(); ks[j].reverse()
                    seen.add(j); todo.append(j)
    if len(seen) != len(faces) or any(len(v) > 2 for v in at.values()):
        print('MAP FAIL the surface is not one sheet: %d of %d faces reached, %d edges with more than two faces' % (
            len(seen), len(faces), sum(len(v) > 2 for v in at.values())), flush=True)
    m = Model()
    for f in faces:
        n = normal(f['pts'])
        if n.length > 1e-10:
            m.part(sum(f['pts'], V((0, 0, 0))) / len(f['pts']) - n.normalized())
            m.face(f['pts'], f['paint'], f['mat'], f['line'])
    return m

def inner(T, cells):
    """Whether a face between these cells belongs to the crater's wall."""
    return 'F' in cells or all(c != 'G' and c[0] <= 1 for c in cells) and any(c[0] == 0 for c in cells)

def tops(m, T):
    for c, poly in T['polys'].items():
        if c in ('F', 'G'):
            continue
        cs, n = [T['corner'][v, c] for v in poly], len(poly)
        i, k = T['chord'].get(c, (0, n - 1))
        for part in ([cs[(i + t) % n] for t in range(k + 1)], [cs[(i + k + t) % n] for t in range(n - k + 1)]):
            if len(part) > 2:
                add(m, part, rock_paint(T, T['tone'][c]), ROCK, ROCK_EDGE)

def joints(m, T):
    """Between two neighbours: a bevel, or the groove of a crack."""
    corner, half, glow = T['corner'], T['half'], T['glow']
    for (v1, v2), a in half.items():
        b = half[(v2, v1)]
        if v1 > v2:
            continue
        pa1, pa2, pb1, pb2 = corner[v1, a], corner[v2, a], corner[v1, b], corner[v2, b]
        if pa1.z + pa2.z < pb1.z + pb2.z:
            a, b, pa1, pa2, pb1, pb2 = b, a, pb1, pb2, pa1, pa2          # a is the higher one
        tone = T['tone'].get(a, 1.0) * 0.92
        if frozenset((v1, v2)) in T['grooves']:
            lit = glow and frozenset((v1, v2)) in T['cracks']
            ga1, gb1 = groove_end(T, v1, a, b)
            ga2, gb2 = groove_end(T, v2, a, b)
            quad(m, pa1, pa2, ga2, ga1, rock_paint(T, tone, hi=(pa1, pa2)), ROCK)
            quad(m, ga1, ga2, gb2, gb1, None if lit else flat(CRACK_DARK), GLOW if lit else ROCK)
            quad(m, gb1, gb2, pb2, pb1, rock_paint(T, T['tone'].get(b, 1.0) * 0.92, hi=(pb1, pb2)), ROCK)
        elif inner(T, (a, b)):
            quad(m, pa1, pa2, pb2, pb1, crater_paint(T, True), CRATER if glow else ROCK)
        else:
            quad(m, pa1, pa2, pb2, pb1, rock_paint(T, tone, hi=(pa1, pa2), lo=None if b == 'G' else (pb1, pb2)), ROCK)

def corners(m, T):
    """Where three cells meet: a triangle, or, with a groove, a fan about a pit that carries the groove down."""
    corner, glow = T['corner'], T['glow']
    for v in range(len(T['P'])):
        cells = around(T, v)
        pts = []                                             # point, its cell (None: an end of a groove's floor), lit
        for i, (c, u) in enumerate(cells):
            pts.append((corner[v, c], c, None))
            if frozenset((v, u)) in T['grooves']:
                nxt = cells[(i + 1) % len(cells)][0]
                ga, gb = groove_end(T, v, c, nxt)
                pts += [(ga, None, (glow and frozenset((v, u)) in T['cracks'],)), (gb, None, None)]
        names = [c for c, _ in cells]
        paint, mat = (crater_paint(T, True), CRATER if glow else ROCK) if inner(T, names) else (rock_paint(T, 0.8), ROCK)
        if len(pts) == len(cells):
            for i in range(1, len(pts) - 1):
                add(m, (pts[0][0], pts[i][0], pts[i + 1][0]), paint, mat)
            continue
        ps = [corner[v, c] for c in names]
        q = V((sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps), max(FOOT, min(p.z for p in ps) - CRACK_D)))
        for i, (p, c, floor) in enumerate(pts):
            p2 = pts[(i + 1) % len(pts)][0]
            if floor is None:                                # a piece of a cell's wall
                add(m, (q, p, p2), paint, mat)
            else:                                            # the groove's floor running down
                add(m, (q, p, p2), None if floor[0] else flat(CRACK_DARK), GLOW if floor[0] else ROCK)

def crack_lines(T):
    """The middle lines of the lit cracks, for the painted light beside them."""
    segs = []
    if T['glow']:
        for e in T['cracks']:
            v1, v2 = tuple(e)
            a, b = T['half'][(v1, v2)], T['half'][(v2, v1)]
            segs.append(tuple(np.array(sum(groove_end(T, v, a, b), V((0, 0, 0))) / 2) for v in (v1, v2)))
        for v in {v for e in T['cracks'] for v in e}:
            cells = around(T, v)
            ps = [T['corner'][v, c] for c, _ in cells]
            q = np.array((sum(p.x for p in ps) / len(ps), sum(p.y for p in ps) / len(ps), min(p.z for p in ps) - CRACK_D))
            for i, (c, u) in enumerate(cells):
                if frozenset((v, u)) in T['cracks']:
                    segs.append((np.array(sum(groove_end(T, v, c, cells[(i + 1) % len(cells)][0]), V((0, 0, 0))) / 2), q))
    T['segs'] = segs

def funnel(m, rng, T):
    """From the funnel's rim down to the vent on the axis at FLOOR: two rings of jittered points and a fan."""
    rim = [T['corner'][v, 'F'] for v in T['polys']['F']]
    rings = [rim]
    for r, z in ((0.215, 0.135), (0.10, FLOOR + 0.012)):
        rings.append([V((p.x, p.y, 0)).normalized() * (r * rng.uniform(0.85, 1.15)) + V((0, 0, z + rng.uniform(-0.012, 0.012))) for p in rim])
    paint, mat = crater_paint(T, False), CRATER if T['glow'] else ROCK
    n = len(rim)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            quad(m, a[i], a[(i + 1) % n], b[(i + 1) % n], b[i], paint, mat)
    for i in range(n):
        add(m, (rings[-1][i], rings[-1][(i + 1) % n], V((0, 0, FLOOR))), paint, mat)

def build_rock(v):
    rng = random.Random(v['seed'])
    T = layout(rng)
    T['glow'] = v['glow']
    make_tops(rng, T)
    crack_edges(random.Random(v['seed'] + 1), T)
    crack_lines(T)
    m = []
    tops(m, T)
    joints(m, T)
    corners(m, T)
    funnel(m, random.Random(v['seed'] + 2), T)
    m = orient(m)
    print('MAP cells %d, crack joints %d, grooves %d' % (len(T['polys']) - 2, len(T['cracks']), len(T['grooves'])), flush=True)
    print('MAP fit factors x, y: %.3f %.3f' % m.fit(HALF, HALF), flush=True)
    return m

VARIANTS = {'': dict(seed=7, glow=True), 'empty': dict(seed=7, glow=False)}
FRAME = (2.9, 0.15)

def main():
    out = os.path.dirname(os.path.abspath(__file__))
    bpy.context.preferences.filepaths.save_version = 0      # no .blend1
    named = ['' if a == 'full' else a for a in ARGS]
    for key in [a for a in named if a in VARIANTS] or list(VARIANTS):
        v = VARIANTS[key]
        name, sfx = 'gas_geyser' + ('_' + key if key else ''), '_' + key if key else ''
        clean()
        obs = [to_object(build_rock(v), name, MATERIALS if v['glow'] else MATERIALS[:1], os.path.join(out, 'tex', 'atlas%s.png' % sfx), 1024)]
        if v['glow']:                                        # where the game's gas effect starts
            fx = bpy.data.objects.new('fx_plume', None)
            fx.location = (0, 0, FLOOR)
            bpy.context.collection.objects.link(fx)
            obs.append(fx)
        bpy.context.view_layer.update()
        glb = os.path.join(out, name + '.glb')
        export_glb(obs, glb)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out, name + '.blend'))
        check_glb(glb, TRIS, (HALF, HALF), HEIGHT)
        js, prims = read_glb(glb)
        for nd in js['nodes']:
            print('MAP NODE %s: mesh %s, translation %s, rotation %s, %d triangles' % (nd.get('name'), 'mesh' in nd,
                  [round(x, 4) for x in nd.get('translation', [0, 0, 0])], nd.get('rotation', 'none'),
                  sum(len(p['I']) for p in prims if p['node'] == nd.get('name'))), flush=True)
        if 'nopic' not in ARGS:
            tmp = os.path.join(os.path.expanduser('~/scratch/tmp/mapkit'), name)
            os.makedirs(tmp, exist_ok=True)
            overview(render_views(glb, tmp, *FRAME), REF, os.path.join(out, 'overview%s.jpg' % sfx), name)

main()
