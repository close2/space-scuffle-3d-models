"""Builds the Razor Mantis as a rigged 3D model with a looping walk cycle.

Run:  blender -b --factory-startup -P build_mantis.py -- [stills] [anim]

Axes: +X forward, +Y left, +Z up, ground at z = 0. The body is about 2.7 units long.
Everything is generated: mesh (one object, rigid vertex groups per segment, vertex
colours, UVs; textures from make_textures.py), armature, and the "Walk" action (in place) and the "Attack" action (Scythe Slash, feet
planted), both with analytic two-bone leg IK baked to plain FK keys so they export cleanly.
"""
import bpy, bmesh, os, sys
from math import sin, cos, pi, sqrt, copysign, radians, asin
from mathutils import Vector as V, Matrix

OUT = os.path.dirname(os.path.abspath(__file__))
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
Z = V((0, 0, 1))

# ------------------------------------------------------------------ helpers
def L(r, g, b):
    return (r ** 2.2, g ** 2.2, b ** 2.2)

def mix(a, b, f):
    f = max(0.0, min(1.0, f))
    return tuple(a[i] * (1 - f) + b[i] * f for i in range(3))

def ss(e0, e1, x):
    t = max(0.0, min(1.0, (x - e0) / (e1 - e0)))
    return t * t * (3 - 2 * t)

def cr(pts, k):
    """Catmull-Rom resample of a polyline (any Vector size) to k points."""
    P = [V(p) for p in pts]
    n = len(P)
    out = []
    for i in range(k):
        u = i / (k - 1) * (n - 1)
        j = min(int(u), n - 2)
        t = u - j
        p0, p1, p2, p3 = P[max(j - 1, 0)], P[j], P[j + 1], P[min(j + 2, n - 1)]
        out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                          + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    return out

def keyed(keys, t):
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return V(v0).lerp(V(v1), ss(t0, t1, t))
    return V(keys[-1][1])

GREEN = L(0.27, 0.62, 0.18); GREEN_L = L(0.62, 0.84, 0.30); GREEN_D = L(0.10, 0.40, 0.20)
TEAL = L(0.12, 0.47, 0.33); BROWN = L(0.38, 0.24, 0.11); TAN = L(0.70, 0.56, 0.30)
ORANGE = L(0.92, 0.47, 0.10); OLIVE = L(0.38, 0.44, 0.14); BELLY = L(0.58, 0.45, 0.24)
LIME = L(0.22, 1.0, 0.12); AMBER = L(0.95, 0.5, 0.06); KNOB = L(0.34, 0.40, 0.14)

def rim(c, r, e0=0.7):
    return lambda t, th, co: mix(c, r, ss(e0, 0.97, abs(cos(th))))

S_MAT = {0: 0.55, 1: 0.3, 2: 0.5, 3: 0.5, 4: 0.5, 5: 0.35}  # world size of one texture tile, per material
CHITIN, EYE, GLOW, LEAF, BELLYM, HORN = range(6)

class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.col = self.bm.verts.layers.float_color.new('Col')
        self.dl = self.bm.verts.layers.deform.verify()
        self.uv = self.bm.loops.layers.uv.new('UVMap')
        self.auv = self.bm.loops.layers.uv.new('Atlas')
        self.charts = []  # one rectangle per tube: [width, height, faces], in world units until pack_atlas
        self.groups = []
        self.side = 1

    def gi(self, name):
        if name not in self.groups:
            self.groups.append(name)
        return self.groups.index(name)

    def vert(self, co, color, bone, t):
        w = bone(t, co) if callable(bone) else [(bone, 1.0)]
        v = self.bm.verts.new((co.x, co.y * self.side, co.z))
        v[self.col] = (*color, 1.0)
        for n, x in w:
            if x > 1e-4:
                v[self.dl][self.gi(n)] = x
        return v

    def face(self, vs, uvs, mat, auvs):
        f = self.bm.faces.new(vs)
        f.smooth = True
        f.material_index = mat
        for lp, uv, auv in zip(f.loops, uvs, auvs):
            lp[self.uv].uv = uv
            lp[self.auv].uv = auv
        self.charts[-1][2].append(f)

    def pack_atlas(self):
        """Shelf-packs the charts into the unit square and rewrites the 'Atlas' UVs."""
        area = sum(w * h for w, h, _ in self.charts)
        side = sqrt(area) * 1.12
        gap = side * 0.004
        x = y = shelf = 0.0
        place = []
        for c in sorted(self.charts, key=lambda c: -c[1]):
            if x + c[0] + gap > side:
                x, y, shelf = 0.0, y + shelf + gap, 0.0
            place.append((c, x + gap, y + gap))
            x += c[0] + gap
            shelf = max(shelf, c[1])
        k = 1.0 / max(side + gap, y + shelf + 2 * gap)
        for c, ox, oy in place:
            for f in c[2]:
                for lp in f.loops:
                    u = lp[self.auv].uv
                    lp[self.auv].uv = ((u.x + ox) * k, (u.y + oy) * k)

    def tube(self, pts, radii, bone, color, n=12, up=None, mat=0, k=None, e=2.0,
             caps=(True, True), bend=0.0, capk=0.6, mod=None, uv='tile', S=None):
        """Loft superelliptic rings along pts. radii: (a, b); b lies along `up`, a across.

        mod(t, th) scales the ring radius, mat may be an index or mat(t, th), uv is 'tile'
        (repeating, about S world units per tile) or 'leaf' (u along the path, v across)."""
        pts = [V(p) for p in pts]
        radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
        if k:
            pts, radii = cr(pts, k), cr(radii, k)
        m = len(pts)
        if up is None:  # world up, unless the tube itself runs close to vertical
            d = (pts[-1] - pts[0]).normalized()
            up = Z if abs(d.z) < 0.85 else d.orthogonal()
        up = V(up).normalized()
        cf = color if callable(color) else (lambda t, th, co: color)
        mf = mat if callable(mat) else (lambda t, th: mat)
        S = S or (S_MAT[mat] if isinstance(mat, int) else 0.6)
        arc = [0.0]
        for p0, p1 in zip(pts, pts[1:]):
            arc.append(arc[-1] + (p1 - p0).length)
        rmax = max(max(r[0], r[1]) for r in radii)
        rmin = max(min(r[0], r[1]) for r in radii)
        U = max(1, round(pi * (rmax + rmin) / S))

        circ = max(pi * (max(r[0], 1e-4) + max(r[1], 1e-4)) for r in radii)
        c0 = min(radii[0]) * capk if caps[0] else 0.0
        c1 = min(radii[-1]) * capk if caps[1] else 0.0
        self.charts.append([circ, c0 + arc[-1] + c1, []])

        def auvf(i, j):
            return (j / n * circ, c0 + arc[i])

        def uvf(i, j):
            if uv == 'leaf':
                c = cos(2 * pi * j / n)
                return (0.02 + 0.96 * i / (m - 1), 0.5 + 0.47 * copysign(abs(c) ** (2 / e), c))
            return (j / n * U, arc[i] / S)
        rings = []
        for i, p in enumerate(pts):
            tg = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
            nrm = (up - tg * up.dot(tg)).normalized()
            side = tg.cross(nrm)
            a, b = max(radii[i][0], 1e-4), max(radii[i][1], 1e-4)
            t = i / (m - 1)
            ring = []
            for j in range(n):
                th = 2 * pi * j / n
                c, s = cos(th), sin(th)
                f = mod(t, th) if mod else 1.0
                x = copysign(abs(c) ** (2 / e), c) * a * f
                y = copysign(abs(s) ** (2 / e), s) * b * f + bend * a * c * c
                co = p + side * x + nrm * y
                ring.append(self.vert(co, cf(t, th, co), bone, t))
            rings.append(ring)
        for i in range(m - 1):
            r0, r1 = rings[i], rings[i + 1]
            for j in range(n):
                j1 = (j + 1) % n
                self.face((r0[j], r0[j1], r1[j1], r1[j]),
                          (uvf(i, j), uvf(i, j + 1), uvf(i + 1, j + 1), uvf(i + 1, j)),
                          mf((i + 0.5) / (m - 1), 2 * pi * (j + 0.5) / n),
                          (auvf(i, j), auvf(i, j + 1), auvf(i + 1, j + 1), auvf(i + 1, j)))
        for end, on in ((0, caps[0]), (m - 1, caps[1])):
            if not on:
                continue
            sgn = -1 if end == 0 else 1
            tg = (pts[1] - pts[0]).normalized() if end == 0 else (pts[-1] - pts[-2]).normalized()
            t = 0.0 if end == 0 else 1.0
            off = min(radii[end]) * capk
            co = pts[end] + tg * sgn * off
            pv = self.vert(co, cf(t, pi / 2, co), bone, t)
            for j in range(n):
                u0, v0 = uvf(end, j)
                u1, v1 = uvf(end, j + 1)
                pu = ((u0 + u1) / 2, v0 + sgn * off / S) if uv != 'leaf' else (v0 * 0 + (0.0 if end == 0 else 1.0), 0.5)
                self.face((rings[end][j], rings[end][(j + 1) % n], pv), ((u0, v0), (u1, v1), pu),
                          mf(t, 2 * pi * (j + 0.5) / n),
                          (auvf(end, j), auvf(end, j + 1), ((j + 0.5) / n * circ, 0.0 if end == 0 else c0 + arc[-1] + c1)))

    def seg(self, p0, p1, keys, k, bone, color, **kw):
        """Straight tube from p0 to p1 with a keyed radius profile [(t, (a, b)), ...]."""
        p0, p1 = V(p0), V(p1)
        ts = [i / (k - 1) for i in range(k)]
        self.tube([p0.lerp(p1, t) for t in ts], [keyed(keys, t) for t in ts], bone, color, **kw)

    def blob(self, c, half, a, b, bone, color, up=None, n=12, k=8, mat=0, e=2.0, S=None):
        c, half = V(c), V(half)
        pts = [c - half * cos(pi * (i + 0.5) / k) for i in range(k)]
        rad = [(a * sin(pi * (i + 0.5) / k), b * sin(pi * (i + 0.5) / k)) for i in range(k)]
        self.tube(pts, rad, bone, color, n=n, up=up, mat=mat, e=e, capk=0.35, S=S)

    def spine(self, base, tip, r, bone, c0=TAN, c1=ORANGE, mid=None):
        base, tip = V(base), V(tip)
        mid = base.lerp(tip, 0.5) if mid is None else V(mid)
        self.tube([base, mid, tip], [r, r * 0.66, r * 0.1], bone,
                  lambda t, th, co: mix(c0, c1, t), n=7, k=7, capk=1.5, mat=HORN)

    def spot(self, c, normal, r, bone):
        normal = V(normal).normalized()
        ax = normal.orthogonal().normalized()
        self.blob(V(c) - normal * r * 0.15, ax * r * 1.45, r * 1.45, r * 0.5, bone, mix(GREEN_D, BROWN, 0.3),
                  up=normal, n=10, k=6)
        self.blob(V(c) + normal * r * 0.12, ax * r, r, r * 0.5, bone, LIME, up=normal, n=10, k=6, mat=GLOW)

    def leaf(self, base, tip, width, bone, up, teeth=5, curl=0.10):
        base, tip, up = V(base), V(tip), V(up).normalized()
        ln = (tip - base).length
        k = 6 * teeth + 1
        pts = [base.lerp(tip, i / (k - 1)) + up * curl * ln * sin(pi * i / (k - 1)) for i in range(k)]
        rad = []
        for i in range(k):
            t = i / (k - 1)
            saw = (t * teeth) % 1.0
            a = width * sin(pi * min(t * 1.15, 1.0)) ** 0.6 * (1 - 0.45 * t) * (0.72 + 0.42 * saw ** 0.7)
            rad.append((a * (1 - ss(0.9, 1.0, t)) + 0.004, 0.006))
        self.tube(pts, rad, bone, lambda t, th, co: mix(mix(GREEN, GREEN_L, 0.35), mix(GREEN_L, TAN, 0.3), abs(cos(th)) ** 3),
                  n=8, up=up, bend=0.22, capk=3.0, mat=LEAF, uv='leaf', e=1.6)

BONES = {}  # name -> (head, tail, parent)

def bone(name, head, tail, parent, s=1):
    h, t = V(head), V(tail)
    BONES[name] = (V((h.x, h.y * s, h.z)), V((t.x, t.y * s, t.z)), parent)

def ik2(H, A, L1, L2, pole):
    """Knee of a two-bone chain from hip H to ankle A, bent toward `pole`."""
    v = A - H
    d = min(v.length, (L1 + L2) * 0.999)
    u = v.normalized()
    A = H + u * d
    a = (L1 * L1 - L2 * L2 + d * d) / (2 * d)
    h = sqrt(max(L1 * L1 - a * a, 1e-9))
    p = (pole - u * pole.dot(u)).normalized()
    return H + u * a + p * h, A

# ------------------------------------------------------------------ parts
# Proportions follow the three orthographic views in flow/sheet_{side,top,front}.png.
A0, A1 = V((-0.26, 0, 0.86)), V((-1.20, 0, 0.93))
N0, N1 = V((0.24, 0, 0.98)), V((0.86, 0, 1.48))
ARAD = [(0, (0.17, 0.17)), (0.35, (0.30, 0.26)), (0.7, (0.26, 0.21)), (1, (0.08, 0.07))]

def apos(t):
    p = A0.lerp(A1, t)
    p.z += 0.03 * sin(pi * t)
    return p

def arad(t):
    return keyed(ARAD, t)

def belly_if(lim):
    return lambda t, th: BELLYM if sin(th) < lim else CHITIN

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.2, 0, 0.84), (0.15, 0, 0.88), 'root')
    bone('abd1', A0, apos(0.5), 'body')
    bone('abd2', apos(0.5), A1, 'abd1')
    b.blob((0.02, 0, 0.84), (0.33, 0, 0.03), 0.19, 0.17, 'body',
           lambda t, th, co: mix(mix(BROWN, OLIVE, 0.3), GREEN, ss(-0.3, 0.3, sin(th))), e=2.4, n=16, k=10,
           mat=belly_if(-0.45))
    # mesonotum: two overlapping back plates with a light rim
    for x0, x1, w in ((-0.30, 0.02, 0.16), (-0.04, 0.27, 0.18)):
        b.tube([(x0, 0, 0.985), ((x0 + x1) / 2, 0, 1.012), (x1, 0, 1.0)], [(w * 0.7, 0.02), (w, 0.032), (w * 0.75, 0.024)],
               'body', rim(GREEN_D, GREEN_L), k=8, e=2.6, bend=-0.22, n=14)
    # side plates above the hips
    for s in (1, -1):
        b.side = s
        for x in (0.15, -0.16):
            b.blob((x, 0.175, 0.83), (0.12, 0, 0.02), 0.035, 0.085, 'body', rim(GREEN, GREEN_L, 0.5), up=(0, 0.3, 1), e=2.6)
    b.side = 1

    def aw(t, co):
        w = ss(0.38, 0.62, (A0.x - co.x) / (A0.x - A1.x))
        return [('abd1', 1 - w), ('abd2', w)]
    nseg = 6
    for i in range(nseg):
        t0, t1 = i / nseg, min((i + 1) / nseg + 0.035, 1.0)
        ts = [t0 + (t1 - t0) * j / 6 for j in range(7)]
        # each tergite swells toward its rear lip, then tucks in under the next one
        rad = [arad(t) * (1.0 + 0.07 * sin(pi * 0.5 * j / 6) ** 2 - (0.05 if j == 6 else 0)) for j, t in enumerate(ts)]

        def col(t, th, co):
            top = mix(mix(GREEN_D, GREEN, 0.6 + 0.4 * t), GREEN_L, ss(0.78, 0.97, t) * 0.8)
            top = mix(top, TEAL, 0.25 * ss(0.5, 1.0, sin(th)))
            bot = mix(BELLY, BROWN, ss(0.55, 1.0, t))
            return mix(bot, top, ss(-0.3, 0.0, sin(th)))
        b.tube([apos(t) for t in ts], rad, aw, col, n=20, e=2.25, capk=0.2, mat=belly_if(-0.15),
               mod=lambda t, th: 1 + 0.05 * abs(cos(th)) ** 8)
    for s in (1, -1):
        b.side = s
        tip = apos(0.96)
        b.spine(tip + V((0, 0.035, 0.03)), tip + V((-0.20, 0.08, 0.11)), 0.04, 'abd2', mid=tip + V((-0.09, 0.07, 0.04)))
        b.spine(tip + V((0, 0.045, -0.02)), tip + V((-0.14, 0.10, -0.01)), 0.03, 'abd2')
        for t in (0.88,):
            r = arad(t)
            base = apos(t) + V((0, r[0] * 0.5, r[1] * 0.86))
            b.spine(base, base + V((-0.10, 0.03, 0.09)), 0.028, 'abd2')
        for t, f in ((0.2, 0.7), (0.42, 0.78), (0.62, 0.72)):
            r = arad(t)
            b.spot(apos(t) + V((0, r[0] * f, r[1] * sqrt(1 - f * f) * 0.98)), (0, f / r[0], sqrt(1 - f * f) / r[1]), 0.026, aw)
    b.side = 1

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    bone('wing' + sfx, (-0.05, 0.08, 1.0), (-0.5, 0.2, 1.25), 'body', s)
    # wing covers: leaf-shaped plates lying on the flank, pointed at the rear
    nrm = V((0, 0.8, 0.6))
    b.tube([(0.30, 0.07, 1.02), (0.04, 0.20, 0.975), (-0.40, 0.25, 0.84)],
           [(0.04, 0.012), (0.15, 0.018), (0.012, 0.008)], 'body',
           lambda t, th, co: mix(mix(GREEN, GREEN_L, 0.25), mix(GREEN_L, TAN, 0.35), ss(0.55, 0.97, abs(cos(th)))),
           up=nrm, k=12, bend=-0.14, capk=2.0, mat=LEAF, uv='leaf', n=10)
    b.spot((0.02, 0.235, 1.0), nrm, 0.022, 'body')
    b.spot((-0.16, 0.265, 0.95), nrm, 0.017, 'body')
    w = 'wing' + sfx
    up = (0.3, 0.8, 0.5)
    b.leaf((-0.04, 0.07, 1.0), (-0.58, 0.20, 1.30), 0.13, w, up, 5)
    b.leaf((-0.12, 0.12, 0.98), (-0.70, 0.33, 1.13), 0.11, w, up, 5)
    b.leaf((0.0, 0.05, 1.0), (-0.30, 0.10, 1.32), 0.085, w, up, 4)
    b.leaf((-0.16, 0.04, 1.0), (-0.62, 0.07, 1.17), 0.075, w, (0.2, 0.5, 0.85), 6)

def build_neck_head(b):
    b.side = 1
    nd = (N1 - N0).normalized()
    dors = V((-nd.z, 0, nd.x))
    bone('neck', N0, N1, 'body')
    bone('head', N1, (1.05, 0, 1.62), 'neck')
    # ribbed underside, smooth back
    b.tube([N0 - nd * 0.10, N0.lerp(N1, .5) + dors * 0.01, N1 + nd * 0.05],
           [(0.17, 0.16), (0.145, 0.14), (0.125, 0.115)], 'neck',
           lambda t, th, co: mix(mix(OLIVE, BROWN, 0.45 + 0.35 * sin(t * pi * 7) ** 2), GREEN, ss(-0.15, 0.4, sin(th))),
           up=dors, k=22, n=16, e=2.5,
           mod=lambda t, th: 1 + 0.07 * ss(0.1, -0.5, sin(th)) * sin(t * pi * 7) ** 2)
    # two pointed shield plates on the back, each with a raised inner plate
    for t0, t1, w in ((-0.08, 0.60, 0.22), (0.50, 1.06, 0.19)):
        pts = [N0.lerp(N1, t0 + (t1 - t0) * f) + dors * 0.125 for f in (0, .3, .7, 1)]
        b.tube(pts, [(w * 0.45, 0.02), (w, 0.04), (w * 0.9, 0.04), (w * 0.4, 0.02)], 'neck', rim(TEAL, GREEN_L, 0.6),
               up=dors, k=12, n=16, e=2.7, bend=-0.32, capk=1.6)
        pts = [N0.lerp(N1, t0 + (t1 - t0) * f) + dors * 0.15 for f in (0.12, .4, .7, 0.9)]
        b.tube(pts, [(w * 0.25, 0.012), (w * 0.6, 0.022), (w * 0.55, 0.022), (w * 0.2, 0.012)], 'neck',
               rim(mix(TEAL, GREEN_D, 0.5), TEAL, 0.5), up=dors, k=10, n=12, e=2.4, bend=-0.3, capk=1.6)
    for s in (1, -1):
        b.side = s
        for t, lat, r in ((0.08, 0.10, 0.024), (0.30, 0.11, 0.03), (0.66, 0.10, 0.024), (0.86, 0.09, 0.03)):
            w = 0.22 if t < 0.55 else 0.19
            drop = 0.32 * w * (lat / w) ** 2
            b.spot(N0.lerp(N1, t) + dors * (0.162 - drop) + V((0, lat, 0)), dors + V((0, 0.45, 0)), r, 'neck')
        sh = N1 + dors * 0.13
        b.leaf(sh + V((-0.02, 0.05, 0)), sh + V((-0.22, 0.11, 0.08)), 0.055, 'neck', (0.2, 0.6, 0.75), 5)
        b.leaf(sh + V((-0.05, 0.08, -0.03)), sh + V((-0.20, 0.20, -0.04)), 0.045, 'neck', (0.2, 0.5, 0.8), 4)
        b.leaf(sh + V((-0.08, 0.03, 0.0)), sh + V((-0.27, 0.05, 0.03)), 0.04, 'neck', (0.3, 0.3, 0.9), 5)
    b.side = 1
    # head: an inverted triangle from crown C to mouth M, face toward F
    C, M = V((1.0, 0, 1.79)), V((1.19, 0, 1.36))
    hd = (M - C).normalized()
    F = V((-hd.z, 0, hd.x))

    def hcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(0.0, 0.9, sin(th)) * 0.7)
        return mix(mix(GREEN_D, c, ss(0.0, 0.25, t)), OLIVE, ss(0.82, 1.0, t))
    b.tube([C, C.lerp(M, .2), C.lerp(M, .45), C.lerp(M, .75), M],
           [(0.12, 0.10), (0.195, 0.16), (0.185, 0.165), (0.11, 0.115), (0.06, 0.06)], 'head', hcol,
           up=F, k=14, n=18, e=2.2)
    # face plates: frons between the eyes, then clypeus and labrum stepping down to the mouth
    b.blob(C.lerp(M, 0.30) + F * 0.135, hd * 0.10, 0.075, 0.035, 'head', rim(GREEN_L, GREEN, 0.4), up=F, e=2.8, k=7)
    b.blob(C.lerp(M, 0.56) + F * 0.135, hd * 0.075, 0.085, 0.035, 'head', rim(GREEN, GREEN_L, 0.5), up=F, e=3.0, k=7)
    b.blob(C.lerp(M, 0.76) + F * 0.105, hd * 0.06, 0.065, 0.032, 'head', rim(GREEN_L, OLIVE, 0.5), up=F, e=3.0, k=7)
    b.blob(C.lerp(M, 0.92) + F * 0.065, hd * 0.05, 0.045, 0.03, 'head', mix(OLIVE, TAN, 0.4), up=F, e=3.0, k=7)
    b.blob(C + hd * 0.03 + F * 0.01, V((0, 0.10, 0)), 0.06, 0.05, 'head', GREEN_D, up=F, e=2.4, k=7)
    for s in (1, -1):
        b.side = s
        ec = C.lerp(M, 0.31) + F * 0.03 + V((0, 0.175, 0))
        b.blob(ec, hd * 0.17 + V((0, -0.05, 0)), 0.095, 0.15, 'head',
               lambda t, th, co: mix(L(1.0, 0.66, 0.10), L(0.80, 0.30, 0.03), ss(0.35, 1.0, abs(2 * t - 1))),
               up=F, n=20, k=14, mat=EYE)
        # eye socket rim
        b.blob(ec - F * 0.03 - V((0, 0.014, 0)), hd * 0.185 + V((0, -0.055, 0)), 0.09, 0.14, 'head', GREEN_D, up=F, n=16, k=10)
        b.spine(M + V((0, 0.045, 0)) - hd * 0.03 + F * 0.02, M + hd * 0.15 + F * 0.0 + V((0, 0.012, 0)), 0.028, 'head',
                c0=TAN, c1=BROWN, mid=M + hd * 0.06 + F * 0.04 + V((0, 0.07, 0)))
        b.tube([M - hd * 0.04 - F * 0.03 + V((0, 0.035, 0)), M + hd * 0.05 - F * 0.07 + V((0, 0.06, 0)),
                M + hd * 0.13 - F * 0.04 + V((0, 0.045, 0))], [0.014, 0.011, 0.007], 'head', OLIVE, n=6, k=6, mat=HORN)
        sfx = '.L' if s > 0 else '.R'
        P = [V((1.07, 0.07, 1.775)), V((1.17, 0.12, 2.0)), V((1.33, 0.17, 2.15)), V((1.53, 0.22, 2.21))]
        b.blob(P[0] - V((0.01, 0, 0.02)), (0, 0, 0.04), 0.035, 0.035, 'head', OLIVE, k=6, n=8)
        names = ['ant%d%s' % (i + 1, sfx) for i in range(3)]
        for i in range(3):
            bone(names[i], P[i], P[i + 1], names[i - 1] if i else 'head', s)

        def antw(t, co):
            u = min(t * 3, 2.999)
            i = int(u)
            f = u - i
            wn = ss(0.75, 1.0, f) * 0.5 if i < 2 else 0.0
            wp = ss(0.25, 0.0, f) * 0.5 if i > 0 else 0.0
            w = [(names[i], 1 - wn - wp)]
            if wn: w.append((names[i + 1], wn))
            if wp: w.append((names[i - 1], wp))
            return w
        beads = 20
        b.tube(P, [0.021, 0.016, 0.011, 0.006], antw,
               lambda t, th, co: mix(BROWN, mix(TAN, OLIVE, 0.4), sin(t * pi * beads) ** 2), n=6, up=(0, 1, 0),
               k=beads * 4 + 1, mod=lambda t, th: 0.72 + 0.5 * sin(t * pi * beads) ** 2, mat=HORN, S=0.2)
    b.side = 1

def build_foreleg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    SH, CE = V((0.74, 0.15, 1.30)), V((0.72, 0.30, 0.82))
    FE, TT = V((1.32, 0.46, 1.12)), V((0.96, 0.40, 0.42))
    cx, fe, ti = 'fcoxa' + sfx, 'ffemur' + sfx, 'ftibia' + sfx
    bone(cx, SH, CE, 'neck', s); bone(fe, CE, FE, cx, s); bone(ti, FE, TT, fe, s)
    base = mix(GREEN, GREEN_L, 0.55)
    b.blob(SH, (0, 0, 0.065), 0.06, 0.065, cx, KNOB)
    b.seg(SH, CE, [(0, (0.05, 0.065)), (0.25, (0.062, 0.085)), (0.8, (0.055, 0.07)), (1, (0.06, 0.075))], 10, cx,
          lambda t, th, co: mix(mix(base, GREEN_D, ss(0.3, -0.8, sin(th)) * 0.6), BROWN, ss(0.86, 1, t)),
          up=(1, 0, 0.05), e=3.0, n=14)
    for t in (0.3, 0.5, 0.7):
        p = SH.lerp(CE, t) + V((0.075, 0, 0))
        b.spine(p, p + V((0.07, 0.0, -0.03)), 0.016, cx)
    b.blob(CE, (0, 0, 0.06), 0.058, 0.058, fe, KNOB)
    fd = (FE - CE).normalized()
    upf = V((fd.z, 0, -fd.x)).normalized()  # lower edge of the femur plate
    fkeys = [(0, (0.048, 0.07)), (0.3, (0.066, 0.145)), (0.7, (0.058, 0.12)), (1, (0.046, 0.075))]

    def fcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(0.55, 1.0, abs(sin(th))) * 0.8)
        return mix(c, mix(BROWN, ORANGE, 0.35), ss(0.8, 1.0, sin(th)) * 0.85)
    b.seg(CE, FE, fkeys, 12, fe, fcol, up=upf, e=2.6, n=16)
    # raised inner plate on both faces
    b.seg(CE.lerp(FE, 0.12), CE.lerp(FE, 0.85), [(0, (0.06, 0.03)), (0.3, (0.082, 0.09)), (0.7, (0.073, 0.07)), (1, (0.05, 0.025))],
          9, fe, rim(mix(GREEN, GREEN_D, 0.45), GREEN, 0.3), up=upf, e=2.4, n=12)
    for t in (0.2, 0.36, 0.52, 0.68, 0.84):
        w = keyed(fkeys, t)[1]
        p = CE.lerp(FE, t) + upf * w * 0.9
        b.spine(p, p + upf * 0.14 * (1 - 0.35 * t) + fd * 0.07, 0.026, fe, mid=p + upf * 0.08 * (1 - 0.35 * t) + fd * 0.01)
    b.spot(CE.lerp(FE, 0.32) + V((0, 0.07, 0)), (0, 1, 0), 0.034, fe)
    b.spot(CE.lerp(FE, 0.58) + V((0, 0.066, 0)) - upf * 0.02, (0, 1, 0), 0.018, fe)
    b.blob(FE, fd * 0.05, 0.05, 0.06, ti, KNOB, up=upf)
    path = [FE, V((1.27, 0.455, 0.84)), V((1.14, 0.43, 0.58)), TT]
    upt = V((-0.89, 0, 0.46)).normalized()  # inner (cutting) edge, toward the femur
    trad = [(0.03, 0.065), (0.032, 0.082), (0.024, 0.06), (0.005, 0.008)]

    def tcol(t, th, co):
        c = mix(GREEN_L, GREEN, ss(-0.2, -1.0, sin(th)))
        c = mix(c, mix(ORANGE, BROWN, 0.35), ss(0.25, 0.85, sin(th)))
        return mix(c, TAN, ss(0.85, 1.0, t))
    b.tube(path, trad, ti, tcol, up=upt, k=18, e=1.55, capk=3.0, n=14,
           mat=lambda t, th: HORN if sin(th) > 0.5 or t > 0.9 else CHITIN)
    fine = cr(path, 101)
    for t in (0.14, 0.27, 0.40, 0.53, 0.66, 0.78):
        i = int(t * 100)
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        w = cr(trad, 101)[i][1]
        p = fine[i] + upt * w * 0.85
        b.spine(p, p + upt * 0.11 * (1 - 0.5 * t) + tg * 0.07, 0.024, ti, mid=p + upt * 0.07 * (1 - 0.5 * t) + tg * 0.015)
    # slime: a strand along the outer edge and drips from the tip
    b.tube([fine[30] - upt * 0.07, fine[55] - upt * 0.075 + V((0, 0.02, 0)), fine[78] - upt * 0.045, fine[94] - upt * 0.02],
           [0.007, 0.01, 0.008, 0.006], ti, LIME, n=6, k=10, mat=GLOW)
    for p, ln in ((TT, 0.09), (fine[80] - upt * 0.03, 0.05)):
        b.tube([p, p - Z * ln * 0.6, p - Z * ln], [0.006, 0.007, 0.014], ti, LIME, n=8, k=7, mat=GLOW, capk=1.0)

LEGS = {'m': dict(hip=V((0.14, 0.16, 0.74)), ankle=V((0.60, 0.95, 0.05)), L1=0.52, L2=0.84, lift=0.16),
        'h': dict(hip=V((-0.18, 0.16, 0.72)), ankle=V((-1.05, 0.95, 0.05)), L1=0.68, L2=1.06, lift=0.18)}
TARSUS, TOE_DROP = 0.27, asin(0.035 / 0.27)
POLE = V((0, 0.25, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = (kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = 1.2 if kind == 'm' else 1.35
    # coxa stub and hip ball
    b.tube([(H.x, 0.06, 0.80), H], [0.085, 0.065], 'body', lambda t, th, co: mix(OLIVE, BROWN, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.06, 0.06, 0.06, fe, KNOB, up=nrm)

    def fcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(-0.2, 1.0, (co - H.lerp(K, t)).normalized().z) * 0.9)
        return mix(c, BROWN, max(ss(0.07, 0.0, t), ss(0.9, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.25, (0.085 * sc, 0.074 * sc)), (0.85, (0.05 * sc, 0.048 * sc)),
                 (1, (0.058 * sc, 0.056 * sc))], 12, fe, fcol, up=nrm, n=12, e=1.75)
    if kind == 'h':
        b.spot(H.lerp(K, 0.3) + V((0, 0.03, 0.068)), (0, 0.4, 1), 0.024, fe)
    b.blob(K, (K - H).normalized() * 0.05, 0.047 * sc, 0.047 * sc, ti, KNOB, up=nrm)
    # tibia with a spurred node two thirds down
    tk = [(0, (0.05 * sc,) * 2), (0.5, (0.04 * sc,) * 2), (0.6, (0.054 * sc,) * 2), (0.68, (0.032 * sc,) * 2),
          (0.93, (0.028 * sc,) * 2), (1, (0.04 * sc,) * 2)]
    b.seg(K, A, tk, 22, ti, lambda t, th, co: mix(mix(mix(GREEN, GREEN_L, 0.3), OLIVE, t),
                                                  BROWN, max(ss(0.5, 0.6, t) * ss(0.72, 0.62, t), ss(0.88, 1.0, t))),
          up=nrm, n=10, e=1.8)
    td = (A - K).normalized()
    back = nrm.cross(td)
    for t, ln in ((0.14, 0.09), (0.34, 0.06)):
        p = K.lerp(A, t) - back * 0.035
        b.spine(p, p - back * ln + td * 0.05, 0.018, ti)
    p = K.lerp(A, 0.6)
    for d in (-back, nrm, -nrm):
        b.spine(p + d * 0.04, p + d * 0.12 + td * 0.07, 0.02, ti)
    for sg in (1, -1):
        p = K.lerp(A, 0.95)
        b.spine(p, p + nrm * sg * 0.07 + td * 0.06, 0.018, ti)
    # tarsus: three flaring segments and three claws
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.40, 0.034), (0.36, 0.72, 0.03), (0.68, 1.0, 0.027)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(OLIVE, BROWN, 0.3 + 0.7 * t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.14), (-1, 0.14), (0, 0.10)):
        b.spine(T - d * 0.02, T + d * ln - Z * 0.012 + sd * sg * 0.07, 0.018, ta, c0=BROWN, c1=TAN,
                mid=T + d * ln * 0.45 + Z * 0.04 + sd * sg * 0.035)

# ------------------------------------------------------------------ scene
def clean():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for x in list(coll):
            coll.remove(x)

def materials():
    def tex(name, kind, colorspace='sRGB'):
        img = bpy.data.images.load(os.path.join(OUT, 'tex', '%s_%s.png' % (name, kind)))
        img.colorspace_settings.name = colorspace
        return img

    def new(name, texname=None, nstrength=1.0, rough=0.4, coat=0.5, emit=0.0):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes['Principled BSDF']
        p.inputs['Roughness'].default_value = rough
        p.inputs['Coat Weight'].default_value = coat
        p.inputs['Coat Roughness'].default_value = 0.2
        if texname:
            vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
            ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = tex(texname, 'detail')
            mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
            mul.inputs['Factor'].default_value = 1.0
            nt.links.new(ti.outputs['Color'], mul.inputs['A'])
            nt.links.new(vc.outputs['Color'], mul.inputs['B'])
            nt.links.new(mul.outputs['Result'], p.inputs['Base Color'])
            tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = tex(texname, 'normal', 'Non-Color')
            nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = nstrength
            nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
            nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
            if emit:
                nt.links.new(mul.outputs['Result'], p.inputs['Emission Color'])
                p.inputs['Emission Strength'].default_value = emit
        return m, p
    chitin, _ = new('Chitin', 'carapace', 2.0, rough=0.36, coat=0.6)
    eye, _ = new('Eye', 'eye', 0.9, rough=0.15, coat=1.0, emit=0.45)
    glow, p = new('Glow', rough=0.3)
    p.inputs['Base Color'].default_value = (*LIME, 1)
    p.inputs['Emission Color'].default_value = (*LIME, 1)
    p.inputs['Emission Strength'].default_value = 1.3
    leaf, _ = new('Leaf', 'leaf', 1.5, rough=0.5, coat=0.15)
    belly, _ = new('Belly', 'belly', 1.2, rough=0.6, coat=0.1)
    horn, _ = new('Horn', 'horn', 1.0, rough=0.3, coat=0.5)
    return chitin, eye, glow, leaf, belly, horn

def build():
    b = Builder()
    build_torso(b)
    build_neck_head(b)
    for s in (1, -1):
        build_wings(b, s)
        build_foreleg(b, s)
        build_leg(b, s, 'm')
        build_leg(b, s, 'h')
    bmesh.ops.recalc_face_normals(b.bm, faces=b.bm.faces)
    b.pack_atlas()
    me = bpy.data.meshes.new('RazorMantis')
    b.bm.to_mesh(me)
    b.bm.free()
    ob = bpy.data.objects.new('RazorMantis', me)
    bpy.context.collection.objects.link(ob)
    for g in b.groups:
        ob.vertex_groups.new(name=g)
    for m in materials():
        me.materials.append(m)
    me.color_attributes.active_color = me.color_attributes['Col']
    me.color_attributes.render_color_index = 0

    ad = bpy.data.armatures.new('RazorMantisRig')
    arm = bpy.data.objects.new('RazorMantisRig', ad)
    bpy.context.collection.objects.link(arm)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode='EDIT')
    for n, (h, t, p) in BONES.items():
        eb = ad.edit_bones.new(n)
        eb.head, eb.tail = h, t
        if p:
            eb.parent = ad.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT')
    ob.parent = arm
    ob.modifiers.new('Armature', 'ARMATURE').object = arm
    missing = [g for g in b.groups if g not in BONES]
    assert not missing, missing
    print('MANTIS verts', len(me.vertices), 'faces', len(me.polygons), 'bones', len(BONES))
    return ob, arm

# ------------------------------------------------------------------ walk cycle
NFRAMES, FPS = 20, 24
STRIDE, DUTY = 0.44, 0.62
PHASE = {('m', 1): 0.0, ('h', -1): 0.05, ('m', -1): 0.5, ('h', 1): 0.55}

def frame3(d, n):
    x = d.normalized()
    z = (n - x * n.dot(x)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()

def animate(arm):
    bones = arm.data.bones
    REST = {n: bones[n].matrix_local.copy() for n in BONES}
    PAR = {n: BONES[n][2] for n in BONES}
    legs = {}
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        fe, ti, ta = (kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
        g = LEGS[kind]
        legs[fe] = dict(ti=ti, ta=ta, s=s, ph=ph, g=g, H0=BONES[fe][0], K0=BONES[ti][0], A0=BONES[ta][0],
                        T0=BONES[ta][1])

    def Ry(a): return Matrix.Rotation(a, 4, 'Y')
    def Rz(a): return Matrix.Rotation(a, 4, 'Z')
    def Rx(a): return Matrix.Rotation(a, 4, 'X')

    def about(I, R, T=(0, 0, 0)):
        h = I.translation.copy()
        return Matrix.Translation(V(T) + h) @ R @ Matrix.Translation(-h) @ I

    def rot3(n):
        return REST[n].to_3x3().to_4x4()

    def solve(fk, foot):
        """Bone bases for one frame: fk = {bone: (rotation[, offset])} about world axes at the bone head,
        foot(leg) = (ankle offset from rest, toe droop 0..1). Legs are solved by two-bone IK."""
        D = {}

        def inh(n):
            p = PAR[n]
            return REST[n].copy() if p is None else D[p] @ REST[p].inverted() @ REST[n]
        basis = {}
        for n in BONES:
            I = inh(n)
            if n in D:
                pass
            elif n in legs:
                lg = legs[n]
                g, s = lg['g'], lg['s']
                off, sw = foot(lg)
                A = lg['A0'] + off
                H = I.translation.copy()
                K, A = ik2(H, A, g['L1'], g['L2'], V((POLE.x, POLE.y * s, POLE.z)))
                n1 = (K - H).cross(A - K)
                n0 = (lg['K0'] - lg['H0']).cross(lg['A0'] - lg['K0'])
                D[n] = Matrix.Translation(H) @ (frame3(K - H, n1) @ frame3(lg['K0'] - lg['H0'], n0).transposed()).to_4x4() @ rot3(n)
                D[lg['ti']] = Matrix.Translation(K) @ (frame3(A - K, n1) @ frame3(lg['A0'] - lg['K0'], n0).transposed()).to_4x4() @ rot3(lg['ti'])
                d0 = lg['T0'] - lg['A0']
                dh = V((d0.x, d0.y, 0)).normalized()
                al = TOE_DROP + radians(42) * sw
                d1 = dh * cos(al) - Z * sin(al)
                D[lg['ta']] = Matrix.Translation(A) @ (frame3(d1, Z) @ frame3(d0, Z).transposed()).to_4x4() @ rot3(lg['ta'])
            elif n in fk:
                D[n] = about(I, *fk[n])
            else:
                D[n] = I
            basis[n] = I.inverted() @ D[n]
        return basis

    def walk(f):
        phi = (f % NFRAMES) / NFRAMES
        w = 2 * pi * phi
        yaw = radians(2.5) * sin(w)
        fk = {
            'body': (Rz(yaw) @ Rx(radians(2.0) * sin(w + 0.5)) @ Ry(radians(1.2) * sin(2 * w)),
                     (0, 0.015 * sin(w), 0.02 * cos(2 * w + 0.6))),
            'abd1': (Rz(-radians(3.5) * sin(w - 0.6)) @ Ry(radians(2.0) * sin(2 * w - 0.8)),),
            'abd2': (Rz(-radians(4.5) * sin(w - 1.2)) @ Ry(radians(3.0) * sin(2 * w - 1.5)),),
            'neck': (Rz(-0.6 * yaw) @ Ry(-radians(1.5) * sin(2 * w - 0.4)),),
            'head': (Rz(-0.4 * yaw) @ Rx(-radians(2.0) * sin(w + 0.5)) @ Ry(radians(2.5) * sin(2 * w - 1.2)),),
        }
        for s, sfx in ((1, '.L'), (-1, '.R')):
            o = 0.0 if s > 0 else pi
            for i, (amp, lag) in enumerate(((5, 1.5), (8, 2.3), (11, 3.1))):
                fk['ant%d%s' % (i + 1, sfx)] = (Ry(radians(amp) * sin(2 * w - lag))
                                                @ Rx(radians(amp * 0.5) * sin(w - lag + o)),)
            fk['wing' + sfx] = (Ry(radians(3.5) * sin(2 * w - 1.0)) @ Rx(s * radians(2.5) * sin(2 * w - 1.6)),)
            fk['fcoxa' + sfx] = (Ry(radians(5.0) * sin(w + o)),)
            fk['ffemur' + sfx] = (Ry(radians(3.0) * sin(w + o + 0.8)),)
            fk['ftibia' + sfx] = (Ry(radians(4.5) * sin(w + o + 1.6)),)

        def foot(lg):
            p = (phi + lg['ph']) % 1.0
            if p < DUTY:
                x, z, u = STRIDE / 2 - STRIDE * p / DUTY, 0.0, 0.0
            else:
                u = (p - DUTY) / (1 - DUTY)
                x, z = -STRIDE / 2 + STRIDE * (0.5 - 0.5 * cos(pi * u)), lg['g']['lift'] * sin(pi * u)
            sw = sin(pi * u)
            return V((x, lg['s'] * 0.04 * sw, z)), sw
        return fk, foot, {}

    def curve(keys, f):
        """Value at frame f of [(frame, value, ease into this key)]; ease: 's' smooth, 'i' accelerating, 'o' settling."""
        if f <= keys[0][0]:
            return keys[0][1]
        for (f0, v0, _), (f1, v1, e) in zip(keys, keys[1:]):
            if f <= f1:
                t = (f - f0) / (f1 - f0)
                t = t * t * (3 - 2 * t) if e == 's' else t ** 2.2 if e == 'i' else 1 - (1 - t) ** 2.2
                return v0 + (v1 - v0) * t
        return keys[-1][1]

    def attack(f):
        """Scythe Slash: rear back (frames 0-6), both scythes whip down and forward with a lunge (impact at 10, the
        right one two frames after the left), settle and return to the rest pose at 24. The feet stay planted."""
        d = radians

        def c(keys, lag=0.0):
            return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
        pitch = c([(6, -9, 's'), (10, 6, 'i'), (13, 5, 'o')])
        fk = {
            'body': (Ry(d(pitch)), (c([(6, -0.12, 's'), (10, 0.24, 'i'), (13, 0.20, 'o')]), 0,
                                    c([(6, 0.05, 's'), (10, -0.04, 'i'), (13, -0.03, 'o')]))),
            'abd1': (Ry(d(c([(6, 7, 's'), (11, -8, 'i'), (15, 4, 'o')]))),),
            'abd2': (Ry(d(c([(7, 9, 's'), (12, -11, 'i'), (16, 5, 'o')]))),),
            'neck': (Ry(d(c([(6, -10, 's'), (10, 7, 'i'), (13, 5, 'o')]))),),
            'head': (Ry(d(c([(6, 14, 's'), (10, -12, 'i'), (14, 4, 'o')]))),),
        }
        scales = {}
        for s, sfx in ((1, '.L'), (-1, '.R')):
            lag = 0.0 if s > 0 else 2.0
            for i, amp in enumerate((10, 16, 22)):
                fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(c([(6, -amp, 's'), (11, amp * 1.4, 'i'), (16, -amp * 0.4, 's')], 1.0 + i))),)
            fk['wing' + sfx] = (Ry(d(c([(6, -14, 's'), (11, 10, 'i'), (15, -4, 'o')]))) @ Rx(s * d(c([(6, -12, 's'), (11, 4, 'i')]))),)
            # negative angles lift a segment forward and up; the shin opens to -85 and snaps shut past its rest angle
            fk['fcoxa' + sfx] = (Rz(s * d(c([(6, 14, 's'), (10, -10, 'i'), (13, -8, 'o')], lag)))
                                 @ Ry(d(c([(6, -38, 's'), (10, -62, 'i'), (13, -52, 'o')], lag))),)
            fk['ffemur' + sfx] = (Ry(d(c([(6, -30, 's'), (10, 38, 'i'), (13, 42, 'o')], lag))),)
            fk['ftibia' + sfx] = (Ry(d(c([(6, -85, 's'), (10, 24, 'i'), (13, 30, 'o')], lag))),)
            scales['ftibia' + sfx] = 1 + c([(7, 0.0, 's'), (9.5, 0.28, 'i'), (12, 0.0, 'o')], lag)  # smear on the swing
        return fk, (lambda lg: (V((0, 0, 0)), 0.0)), scales

    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    ad = arm.animation_data_create()
    for name, nframes, pose in (('Attack', ATTACK_FRAMES, attack), ('Walk', NFRAMES, walk)):
        act = bpy.data.actions.new(name)
        ad.action = act
        prev = {}
        for f in range(nframes + 1):
            fk, foot, scales = pose(f)
            for n, B in solve(fk, foot).items():
                pb = arm.pose.bones[n]
                pb.rotation_mode = 'QUATERNION'
                q = B.to_quaternion()
                if n in prev and q.dot(prev[n]) < 0:
                    q.negate()
                prev[n] = q.copy()
                pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=f + 1)
                if n == 'body':
                    pb.location = B.translation
                    pb.keyframe_insert('location', frame=f + 1)
                elif B.translation.length > 1e-3:
                    print('WARN bone drift', name, n, f, B.translation.length)
                if name == 'Attack' and n.startswith('ftibia'):
                    k = scales.get(n, 1.0)
                    pb.scale = (1 / sqrt(k), k, 1 / sqrt(k))
                    pb.keyframe_insert('scale', frame=f + 1)
        for pb in arm.pose.bones:
            pb.scale = (1, 1, 1)
        tr = ad.nla_tracks.new()  # stashed so both clips are kept and exported
        tr.name = name
        tr.strips.new(name, 1, act)
        tr.mute = True
        CLIPS[name] = (act, nframes)
    play(arm, 'Walk')
    bpy.context.scene.render.fps = FPS

CLIPS = {}
ATTACK_FRAMES = 24

def play(arm, name):
    """Makes one clip the armature's active action and sets the scene's frame range to it."""
    act, nframes = CLIPS[name]
    arm.animation_data.action = act
    if act.slots:
        arm.animation_data.action_slot = act.slots[0]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, nframes + (0 if name == 'Walk' else 1)
    sc.frame_set(1)

# ------------------------------------------------------------------ rendering
def stage():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    try:
        sc.view_settings.look = 'AgX - Punchy'
    except TypeError:
        pass
    world = sc.world or bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.55, 0.60, 0.68, 1)
    bg.inputs['Strength'].default_value = 0.7
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 4.6
    sun.data.angle = radians(8)
    sun.rotation_euler = (radians(42), radians(8), radians(-25))
    sc.collection.objects.link(sun)
    bpy.ops.mesh.primitive_plane_add(size=60)
    ground = bpy.context.object
    ground.name = 'Ground'
    m = bpy.data.materials.new('Ground'); m.use_nodes = True
    nt = m.node_tree
    tc = nt.nodes.new('ShaderNodeTexCoord')
    ch = nt.nodes.new('ShaderNodeTexChecker')
    ch.inputs['Scale'].default_value = 1.0 / (STRIDE / DUTY / 2)
    ch.inputs['Color1'].default_value = (0.040, 0.034, 0.028, 1)
    ch.inputs['Color2'].default_value = (0.060, 0.052, 0.042, 1)
    nt.links.new(tc.outputs['Object'], ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    ground.data.materials.append(m)
    ground.location = (0.013, 0.017, 0)
    ground.keyframe_insert('location', frame=1)
    ground.location.x -= STRIDE / DUTY
    ground.keyframe_insert('location', frame=NFRAMES + 1)
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    cam.data.type = 'ORTHO'
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam

def aim(cam, direction, target=(0.05, 0, 1.08), scale=4.1):
    d = V(direction).normalized()
    cam.location = V(target) + d * 12
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale

# ------------------------------------------------------------------ painted atlas
# Orthographic paint views: name -> (right axis, up axis, centre along right, centre along up, width in units,
# mirror the left half onto the right, body only). Pictures are 16:9.
PAINT_RES = (2720, 1530)
VIEWS = {
    'side': (V((1, 0, 0)), V((0, 0, 1)), 0.07, 1.12, 4.4, True, False),
    'side_body': (V((1, 0, 0)), V((0, 0, 1)), 0.07, 1.12, 4.4, True, True),
    'top': (V((1, 0, 0)), V((0, 1, 0)), 0.07, 0.0, 4.7, False, False),
    'front': (V((0, 1, 0)), V((0, 0, 1)), 0.0, 1.12, 4.4, False, False),
}
LEG_BONES = ('fcoxa', 'ffemur', 'ftibia', 'mfemur', 'mtibia', 'mtarsus', 'hfemur', 'htibia', 'htarsus')

def leg_vertices(ob):
    idx = {g.index for g in ob.vertex_groups if g.name[:-2] in LEG_BONES}
    return [any(g.group in idx for g in v.groups) for v in ob.data.vertices]

def render_refviews(ob, cam):
    """Flat renders of the rest pose on #808080, the pictures Flow is asked to repaint."""
    from PIL import Image
    sc = bpy.context.scene
    os.makedirs(os.path.join(OUT, 'paint'), exist_ok=True)
    bpy.data.objects['Ground'].hide_render = True
    sc.render.film_transparent = True
    sc.render.resolution_x, sc.render.resolution_y = PAINT_RES
    vg = ob.vertex_groups.new(name='paint_legs')
    vg.add([i for i, f in enumerate(leg_vertices(ob)) if f], 1.0, 'REPLACE')
    mask = ob.modifiers.new('HideLegs', 'MASK')
    mask.vertex_group, mask.invert_vertex_group = 'paint_legs', True
    for name, (right, up, cr_, cu, W, mirror, body) in VIEWS.items():
        mask.show_render = body
        back = right.cross(up)
        m = Matrix((right, up, back)).transposed().to_4x4()
        m.translation = right * cr_ + up * cu + back * 12
        cam.matrix_world = m
        cam.data.ortho_scale = W
        path = os.path.join(OUT, 'paint', 'raw_%s.png' % name)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = Image.open(path).convert('RGBA')
        im.getchannel('A').point(lambda a: 255 if a > 127 else 0).save(os.path.join(OUT, 'paint', 'mask_%s.png' % name))
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').save(os.path.join(OUT, 'paint', 'ref_%s.png' % name))
        os.remove(path)

def load_painted(name):
    """Flow's repaint of a view, fitted onto the render's silhouette. Returns linear RGB and a validity mask."""
    import numpy as np
    from PIL import Image, ImageFilter
    ref = Image.open(os.path.join(OUT, 'paint', 'mask_%s.png' % name)).convert('L')
    im = Image.open(os.path.join(OUT, 'flow', 'paint_%s.png' % name)).convert('RGB').resize(ref.size, Image.LANCZOS)
    a = np.asarray(im).astype(np.int16)
    fg = (np.abs(a - 128).max(axis=2) > 24).astype(np.uint8) * 255
    fg = Image.fromarray(fg).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))

    def bbox(m):
        ys, xs = np.nonzero(np.asarray(m) > 127)
        return np.percentile(xs, 0.2), np.percentile(ys, 0.2), np.percentile(xs, 99.8), np.percentile(ys, 99.8)
    rx0, ry0, rx1, ry1 = bbox(ref)
    px0, py0, px1, py1 = bbox(fg)
    sx, sy = (px1 - px0) / (rx1 - rx0), (py1 - py0) / (ry1 - ry0)
    coef = (sx, 0, px0 - sx * rx0, 0, sy, py0 - sy * ry0)
    im = im.transform(ref.size, Image.AFFINE, coef, Image.BICUBIC)
    fg = fg.transform(ref.size, Image.AFFINE, coef, Image.BILINEAR)
    r, f = np.asarray(ref) > 127, np.asarray(fg) > 127
    print('PAINT %s: scale %.3f %.3f, silhouette overlap %.3f' % (name, sx, sy, (r & f).sum() / (r | f).sum()), flush=True)
    Image.blend(im, Image.merge('RGB', (ref, ref, ref)), 0.35).resize((1360, 765)).save(
        os.path.join(OUT, 'paint', 'fit_%s.jpg' % name))
    valid = np.asarray(Image.fromarray((r & f).astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5))) > 127
    lin = (np.asarray(im).astype(np.float32) / 255) ** 2.2
    return lin[::-1], valid[::-1]  # row 0 at the bottom

def bake_atlas(ob, R=2048):
    """Projects the painted views onto the mesh and writes tex/atlas.png (colour, sRGB)."""
    import numpy as np
    from PIL import Image
    from mathutils.bvhtree import BVHTree
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    u0 = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['UVMap'].data.foreach_get('uv', u0); u0 = u0.reshape(-1, 2)
    vc = np.zeros(len(me.vertices) * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', vc)
    vc = vc.reshape(-1, 4)[:, :3]
    legv = np.array(leg_vertices(ob))
    tleg = legv[tv].any(axis=1)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    uv = np.zeros((R, R, 2), np.float32); col = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8); leg = np.zeros((R, R), bool)
    for t in range(T):
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X - c0) + (c0 - b0) * (Y - c1)) / den
        w1 = ((c1 - a1) * (X - c0) + (a0 - c0) * (Y - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)  # a little past the edge, as a seam margin
        inside = (w0 >= 0) & (w1 >= 0) & (w2 >= 0)
        sub = mat[y0:y1 + 1, x0:x1 + 1]
        m &= inside | (sub < 0)
        if not m.any():
            continue
        W = np.stack([w0[m], w1[m], w2[m]], 1)
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        pos[ys, xs] = W @ co[tv[t]]
        nor[ys, xs] = W @ cn[tl[t]]
        uv[ys, xs] = W @ u0[tl[t]]
        col[ys, xs] = W @ vc[tv[t]]
        mat[ys, xs] = tm[t]
        leg[ys, xs] = tleg[t]
    filled = mat >= 0
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
    # base colour: what the tiled materials show (detail map x vertex colour)
    base = col.copy()
    for mi, tex in ((CHITIN, 'carapace'), (EYE, 'eye'), (LEAF, 'leaf'), (BELLYM, 'belly'), (HORN, 'horn')):
        d = (np.asarray(Image.open(os.path.join(OUT, 'tex', tex + '_detail.png')).convert('RGB')).astype(np.float32) / 255) ** 2.2
        d = d[::-1]
        s = mat == mi
        h, w = d.shape[:2]
        base[s] *= d[(np.floor(uv[s][:, 1] * h).astype(int)) % h, (np.floor(uv[s][:, 0] * w).astype(int)) % w]
    base[mat == GLOW] = LIME
    acc = base * 0.03
    wsum = np.full((R, R), 0.03, np.float32)

    def tree(keep):
        return BVHTree.FromPolygons([tuple(c) for c in co], [tuple(int(i) for i in tv[t]) for t in range(T) if keep[t]])
    trees = {False: tree(np.ones(T, bool)), True: tree(~tleg)}
    paintable = filled & (mat != GLOW)
    for name, (right, up, cr_, cu, Wd, mirror, body) in VIEWS.items():
        if not os.path.exists(os.path.join(OUT, 'flow', 'paint_%s.png' % name)):
            print('PAINT', name, 'missing, skipped'); continue
        img, valid = load_painted(name)
        H, Wp = valid.shape
        sel = paintable & (~leg if body else (leg if 'side_body' in VIEWS and name == 'side' else paintable))
        ys, xs = np.nonzero(sel)
        P, N = pos[ys, xs].copy(), nor[ys, xs].copy()
        if mirror:
            sg = np.where(P[:, 1] > 0, -1.0, 1.0)
            P[:, 1] *= sg; N[:, 1] *= sg
        d = np.array(right.cross(up))
        nd = N @ d
        px = ((P @ np.array(right) - cr_) / Wd + 0.5) * Wp - 0.5
        py = ((P @ np.array(up) - cu) / (Wd * H / Wp) + 0.5) * H - 0.5
        ix, iy = np.clip(np.round(px).astype(int), 0, Wp - 1), np.clip(np.round(py).astype(int), 0, H - 1)
        ok = (nd > 0.15) & valid[iy, ix]
        bvh, dv = trees[body], V(d)
        for i in np.nonzero(ok)[0]:
            if bvh.ray_cast(V(P[i]) + V(N[i]) * 0.006 + dv * 0.004, dv)[0] is not None:
                ok[i] = False
        w = np.where(ok, nd ** 3, 0).astype(np.float32)
        acc[ys, xs] += img[iy, ix] * w[:, None]
        wsum[ys, xs] += w
        print('PAINT %s: %d texels painted' % (name, int(ok.sum())), flush=True)
    out = acc / wsum[..., None]
    for _ in range(8):  # grow islands into the empty texels around them
        f = filled.astype(np.float32)
        s = np.zeros_like(out); c = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(out * f[..., None], (dy, dx), (0, 1)); c += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (c > 0)
        out[grow] = s[grow] / c[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(os.path.join(OUT, 'tex', 'atlas.png'))

def use_atlas(ob):
    """Switches every textured material to the painted atlas for colour; the tiled normal maps stay."""
    img = bpy.data.images.load(os.path.join(OUT, 'tex', 'atlas.png'))
    for m in ob.data.materials:
        if m.name == 'Glow':
            continue
        nt = m.node_tree
        p = nt.nodes['Principled BSDF']
        for n in [n for n in nt.nodes if n.type in ('MIX', 'VERTEX_COLOR') or (n.type == 'TEX_IMAGE' and n.image.name.endswith('_detail.png'))]:
            nt.nodes.remove(n)
        for n in nt.nodes:
            if n.type == 'TEX_IMAGE':
                um = nt.nodes.new('ShaderNodeUVMap'); um.uv_map = 'UVMap'
                nt.links.new(um.outputs['UV'], n.inputs['Vector'])
        um = nt.nodes.new('ShaderNodeUVMap'); um.uv_map = 'Atlas'
        ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = img
        nt.links.new(um.outputs['UV'], ti.inputs['Vector'])
        nt.links.new(ti.outputs['Color'], p.inputs['Base Color'])
        # the paint already carries its own shading, so a share of it is shown unlit
        nt.links.new(ti.outputs['Color'], p.inputs['Emission Color'])
        p.inputs['Emission Strength'].default_value = 0.6 if m.name == 'Eye' else 0.3
        if m.name != 'Eye':
            p.inputs['Coat Weight'].default_value *= 0.5
            p.inputs['Roughness'].default_value = max(p.inputs['Roughness'].default_value, 0.45)

# ------------------------------------------------------------------ strike effect
FX_COLOR = (0.12, 1.0, 0.18)  # linear RGB of the scythe trail; the only place the effect's colour is set
FX_WINDOW = (7.0, 14.5)       # scene frames in which the scythes leave a trail (the right one swings two frames late)

def build_fx(arm):
    """Glow left behind the scythes in the Attack clip: a fading ribbon swept by each blade plus sparks that
    hang in the air and die out. Separate objects in the 'AttackFX' collection, not part of the model."""
    import random
    rng = random.Random(7)
    sc = bpy.context.scene
    coll = bpy.data.collections.new('AttackFX')
    sc.collection.children.link(coll)
    play(arm, 'Attack')

    spark = bpy.data.materials.new('FxSpark'); spark.use_nodes = True
    nt = spark.node_tree
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*FX_COLOR, 1); em.inputs['Strength'].default_value = 4
    nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])

    # ribbon: every vertex knows the frame it was swept at ('birth'); the shader shows it from then on, fading
    trail = bpy.data.materials.new('FxTrail'); trail.use_nodes = True
    nt = trail.node_tree
    now = nt.nodes.new('ShaderNodeValue'); now.name = 'Now'
    for f in (1, ATTACK_FRAMES + 2):
        now.outputs[0].default_value = f
        now.outputs[0].keyframe_insert('default_value', frame=f)
    at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'birth'
    ed = nt.nodes.new('ShaderNodeAttribute'); ed.attribute_name = 'edge'

    def math(op, a, b, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    age = math('SUBTRACT', now.outputs[0], at.outputs['Fac'])
    born = math('GREATER_THAN', math('ADD', now.outputs[0], 0.0), at.outputs['Fac'])
    fade = math('SUBTRACT', 1.0, math('DIVIDE', age, 4.5), True)          # gone 4.5 frames after the blade passed
    alpha = math('MULTIPLY', math('MULTIPLY', math('MULTIPLY', fade, fade), born), ed.outputs['Fac'])
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (*FX_COLOR, 1); em.inputs['Strength'].default_value = 2.2
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(alpha, mx.inputs['Fac'])
    nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(em.outputs['Emission'], mx.inputs[2])
    nt.links.new(mx.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])

    ball = bpy.data.meshes.new('FxSpark')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(ball); bm.free()
    ball.materials.append(spark)
    STEP, ACROSS = 0.25, 5
    for s, sfx in ((1, '.L'), (-1, '.R')):
        pb = arm.pose.bones['ftibia' + sfx]
        f0, f1 = FX_WINDOW[0] + (0 if s > 0 else 2), FX_WINDOW[1] + (0 if s > 0 else 2)
        samples = []
        f = f0
        while f <= f1 + 1e-6:
            sc.frame_set(int(f), subframe=f - int(f))
            samples.append((f, pb.head.copy(), pb.tail.copy()))
            f += STEP
        verts, birth, edge, faces = [], [], [], []
        for i, (f, h, t) in enumerate(samples):
            env = sin(pi * i / (len(samples) - 1)) ** 0.6           # ribbon narrows where the swing starts and ends
            for j in range(ACROSS):
                u = j / (ACROSS - 1)
                verts.append(h.lerp(t, 1.0 - 0.62 * env * (1 - u)))
                birth.append(f)
                edge.append(env * (0.25 + 0.75 * u))                # brightest along the tip's path
            if i:
                a, b = (i - 1) * ACROSS, i * ACROSS
                faces += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(ACROSS - 1)]
        me = bpy.data.meshes.new('FxTrail' + sfx)
        me.from_pydata(verts, [], faces)
        me.attributes.new('birth', 'FLOAT', 'POINT').data.foreach_set('value', birth)
        me.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', edge)
        for poly in me.polygons:
            poly.use_smooth = True
        me.materials.append(trail)
        o = bpy.data.objects.new('FxTrail' + sfx, me)
        o.visible_shadow = False
        coll.objects.link(o)
        # sparks: one per stretch of blade travel, born on the blade, drifting on with a share of its speed
        travelled = 0.0
        for (fa, ha, ta), (fb, hb, tb) in zip(samples, samples[1:]):
            travelled += (tb - ta).length
            while travelled > 0.022:
                travelled -= 0.022
                u = 0.3 + 0.7 * rng.random() ** 0.6
                p0 = hb.lerp(tb, u) + V([rng.uniform(-0.02, 0.02) for _ in range(3)])
                vel = (hb.lerp(tb, u) - ha.lerp(ta, u)) / STEP * rng.uniform(0.05, 0.22)
                vel += V((rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012), rng.uniform(0.0, 0.02)))
                life = min(rng.uniform(5, 13), ATTACK_FRAMES + 1 - fb)
                size = rng.uniform(0.008, 0.026)
                sp = bpy.data.objects.new('FxSpark', ball)
                sp.visible_shadow = False
                coll.objects.link(sp)
                for age_, k in ((0.0, 0.0), (0.35, 0.62), (1.0, 1.0)):   # fast at first, then hanging
                    sp.location = p0 + vel * life * 0.55 * k
                    sp.keyframe_insert('location', frame=fb + age_ * life)
                for fr, sz in ((fb - 0.3, 0.0), (fb + 0.5, size), (fb + life * 0.5, size * 0.7), (fb + life, 0.0)):
                    sp.scale = (sz, sz, sz)
                    sp.keyframe_insert('scale', frame=fr)
    print('FX objects', len(coll.objects))
    coll.hide_render = True
    play(arm, 'Walk')
    return coll

GAME_VIEW = (0.5 * cos(radians(30)), -0.866 * cos(radians(30)), sin(radians(30)))

def main():
    clean()
    ob, arm = build()
    cam = stage()
    sc = bpy.context.scene
    if 'refviews' in ARGS:
        render_refviews(ob, cam)
        return
    painted = 'nopaint' not in ARGS and ('bake' in ARGS or os.path.exists(os.path.join(OUT, 'tex', 'atlas.png')))
    if painted:
        sc.view_settings.view_transform = 'Standard'
        sc.view_settings.look = 'None'
        bpy.data.objects['Sun'].data.energy = 3.0
        sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.9
        if 'bake' in ARGS:
            bake_atlas(ob)
        use_atlas(ob)
    if 'stills' in ARGS:
        sc.render.resolution_x = sc.render.resolution_y = 900
        views = {'game': GAME_VIEW, 'side': (0, -1, 0.02), 'front': (1, 0, 0.05), 'top': (0.001, -0.02, 1),
                 'rear': (-0.6, 0.7, 0.45)}
        for name, d in views.items():
            if 'quick' in ARGS and name not in ('game', 'side'):
                continue
            aim(cam, d, **({'target': (0.05, 0, 0.95), 'scale': 4.5} if name == 'game' else {}))
            sc.render.filepath = os.path.join(OUT, 'still_%s.png' % name)
            bpy.ops.render.render(write_still=True)
    animate(arm)
    fx = build_fx(arm)
    aim(cam, GAME_VIEW, target=(0.05, 0, 0.95), scale=4.5)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'razor_mantis.blend'))
    for view in [a for a in ARGS if a.startswith('anim')]:
        if view == 'anim_side':
            aim(cam, (0, -1, 0.12), target=(0.05, 0, 1.0), scale=4.1)
        sc.render.resolution_x = sc.render.resolution_y = 720
        sc.cycles.samples = 48
        sc.render.filepath = os.path.join(OUT, 'frames', view + '_')
        bpy.ops.render.render(animation=True)
    play(arm, 'Attack')
    fx.hide_render = 'nofx' in ARGS
    bpy.data.objects['Ground'].animation_data_clear()
    for view in [a for a in ARGS if a.startswith('attack')]:
        if view == 'attack_side':
            aim(cam, (0, -1, 0.12), target=(0.25, 0, 1.0), scale=4.4)
        else:
            aim(cam, GAME_VIEW, target=(0.15, 0, 0.95), scale=4.7)
        sc.render.resolution_x = sc.render.resolution_y = 720
        sc.cycles.samples = 48
        sc.render.filepath = os.path.join(OUT, 'frames', view + '_')
        bpy.ops.render.render(animation=True)
    fx.hide_render = True
    play(arm, 'Walk')
    if 'glb' in ARGS:
        for o in bpy.data.objects:
            o.select_set(o in (ob, arm))
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'razor_mantis.glb'), export_format='GLB',
                                  use_selection=True, export_animations=True, export_animation_mode='ACTIONS',
                                  export_vertex_color='NONE' if painted else 'ACTIVE')

main()
