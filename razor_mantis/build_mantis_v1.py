"""Builds the Razor Mantis as a rigged 3D model with a looping walk cycle.

Run:  blender -b --factory-startup -P build_mantis.py -- [stills] [anim]

Axes: +X forward, +Y left, +Z up, ground at z = 0. The body is about 2.7 units long.
Everything is generated: mesh (one object, rigid vertex groups per segment, vertex
colours), armature, and the "Walk" action (in place, analytic two-bone leg IK baked
to plain FK keys so it exports cleanly).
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

GREEN = L(0.20, 0.56, 0.16); GREEN_L = L(0.55, 0.78, 0.26); GREEN_D = L(0.07, 0.34, 0.17)
TEAL = L(0.10, 0.42, 0.30); BROWN = L(0.38, 0.24, 0.11); TAN = L(0.70, 0.56, 0.30)
ORANGE = L(0.92, 0.47, 0.10); OLIVE = L(0.38, 0.44, 0.14); BELLY = L(0.58, 0.45, 0.24)
LIME = L(0.22, 1.0, 0.12); AMBER = L(0.95, 0.5, 0.06); KNOB = L(0.36, 0.30, 0.12)

def rim(c, r, e0=0.7):
    return lambda t, th, co: mix(c, r, ss(e0, 0.97, abs(cos(th))))

class Builder:
    def __init__(self):
        self.bm = bmesh.new()
        self.col = self.bm.verts.layers.float_color.new('Col')
        self.dl = self.bm.verts.layers.deform.verify()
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

    def face(self, vs, mat):
        f = self.bm.faces.new(vs)
        f.smooth = True
        f.material_index = mat

    def tube(self, pts, radii, bone, color, n=12, up=None, mat=0, k=None, e=2.0,
             caps=(True, True), bend=0.0, capk=0.6):
        """Loft elliptical rings along pts. radii: (a, b); b lies along `up`, a across."""
        pts = [V(p) for p in pts]
        radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
        if k:
            pts, radii = cr(pts, k), cr(radii, k)
        m = len(pts)
        up = (pts[-1] - pts[0]).orthogonal() if up is None else V(up)
        up.normalize()
        cf = color if callable(color) else (lambda t, th, co: color)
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
                x = copysign(abs(c) ** (2 / e), c) * a
                y = copysign(abs(s) ** (2 / e), s) * b + bend * a * c * c
                co = p + side * x + nrm * y
                ring.append(self.vert(co, cf(t, th, co), bone, t))
            rings.append(ring)
        for r0, r1 in zip(rings, rings[1:]):
            for j in range(n):
                self.face((r0[j], r0[(j + 1) % n], r1[(j + 1) % n], r1[j]), mat)
        for end, on in ((0, caps[0]), (m - 1, caps[1])):
            if not on:
                continue
            sgn = -1 if end == 0 else 1
            tg = (pts[1] - pts[0]).normalized() if end == 0 else (pts[-1] - pts[-2]).normalized()
            t = 0.0 if end == 0 else 1.0
            co = pts[end] + tg * sgn * min(radii[end]) * capk
            pv = self.vert(co, cf(t, pi / 2, co), bone, t)
            for j in range(n):
                self.face((rings[end][j], rings[end][(j + 1) % n], pv), mat)

    def blob(self, c, half, a, b, bone, color, up=None, n=12, k=8, mat=0, e=2.0):
        c, half = V(c), V(half)
        pts = [c - half * cos(pi * (i + 0.5) / k) for i in range(k)]
        rad = [(a * sin(pi * (i + 0.5) / k), b * sin(pi * (i + 0.5) / k)) for i in range(k)]
        self.tube(pts, rad, bone, color, n=n, up=up, mat=mat, e=e, capk=0.35)

    def spine(self, base, tip, r, bone, c0=TAN, c1=ORANGE, mid=None):
        base, tip = V(base), V(tip)
        mid = base.lerp(tip, 0.5) if mid is None else V(mid)
        self.tube([base, mid, tip], [r, r * 0.62, r * 0.1], bone,
                  lambda t, th, co: mix(c0, c1, t), n=6, k=6, capk=1.5)

    def spot(self, c, normal, r, bone):
        normal = V(normal).normalized()
        self.blob(c, normal.orthogonal().normalized() * r, r, r * 0.45, bone, LIME,
                  up=normal, n=8, k=6, mat=2)

    def leaf(self, base, tip, width, bone, up, teeth=5):
        base, tip, up = V(base), V(tip), V(up).normalized()
        ln = (tip - base).length
        k = 4 * teeth + 1
        pts = [base.lerp(tip, i / (k - 1)) + up * 0.10 * ln * sin(pi * i / (k - 1)) for i in range(k)]
        rad = []
        for i in range(k):
            t = i / (k - 1)
            a = width * sin(pi * min(t * 1.15, 1.0)) ** 0.6 * (1 - 0.45 * t) * (0.8 + 0.35 * ((t * teeth) % 1.0))
            rad.append((a * (1 - ss(0.9, 1.0, t)) + 0.004, 0.007))
        self.tube(pts, rad, bone, lambda t, th, co: mix(mix(GREEN, GREEN_D, 0.4), GREEN_L, abs(cos(th)) ** 3),
                  n=8, up=up, bend=0.22, capk=3.0)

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
A0, A1 = V((-0.22, 0, 0.63)), V((-1.32, 0, 0.72))
N0, N1 = V((0.14, 0, 0.70)), V((0.74, 0, 1.22))

def apos(t):
    p = A0.lerp(A1, t)
    p.z += 0.06 * sin(pi * t)
    return p

def arad(t):
    return keyed([(0, (0.14, 0.125)), (0.3, (0.215, 0.175)), (0.65, (0.20, 0.16)), (1, (0.07, 0.06))], t)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.2, 0, 0.62), (0.15, 0, 0.66), 'root')
    bone('abd1', A0, apos(0.5), 'body')
    bone('abd2', apos(0.5), A1, 'abd1')
    b.blob((-0.02, 0, 0.62), (0.29, 0, 0.02), 0.17, 0.15, 'body',
           lambda t, th, co: mix(BROWN, GREEN, ss(-0.3, 0.3, sin(th))), e=2.3)
    b.tube([(-0.27, 0, 0.75), (0.0, 0, 0.795), (0.22, 0, 0.80)], [(0.12, 0.02), (0.17, 0.03), (0.13, 0.025)],
           'body', rim(GREEN_D, GREEN_L), k=8, e=2.5, bend=-0.2)

    def aw(t, co):
        w = ss(0.38, 0.62, (A0.x - co.x) / (A0.x - A1.x))
        return [('abd1', 1 - w), ('abd2', w)]
    nseg = 6
    for i in range(nseg):
        t0, t1 = i / nseg, min((i + 1) / nseg + 0.03, 1.0)
        ts = [t0 + (t1 - t0) * j / 4 for j in range(5)]
        rad = [arad(t) * (1.0 + 0.05 * j / 4) for j, t in enumerate(ts)]

        def col(t, th, co):
            top = mix(mix(GREEN_D, GREEN, 0.4 + 0.6 * t), GREEN_L, ss(0.75, 1.0, t) * 0.8)
            bot = mix(BELLY, BROWN, ss(0.6, 1.0, t))
            return mix(bot, top, ss(-0.4, 0.0, sin(th)))
        b.tube([apos(t) for t in ts], rad, aw, col, n=16, e=2.3, capk=0.25)
    for s in (1, -1):
        b.side = s
        tip = apos(0.97)
        b.spine(tip + V((0, 0.03, 0.03)), tip + V((-0.24, 0.07, 0.12)), 0.032, 'abd2')
        for t in (0.70, 0.86):
            r = arad(t)
            base = apos(t) + V((0, r[0] * 0.55, r[1] * 0.8))
            b.spine(base, base + V((-0.12, 0.04, 0.13)), 0.026, 'abd2')
        for t in (0.25, 0.5):
            r = arad(t)
            b.spot(apos(t) + V((0, r[0] * 0.80, r[1] * 0.62)), (0, 0.8, 0.6), 0.022, aw)
    b.side = 1

def build_wings(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    bone('wing' + sfx, (-0.05, 0.08, 0.80), (-0.45, 0.2, 1.05), 'body', s)
    # wing covers lying on the flank
    b.tube([(0.22, 0.10, 0.80), (-0.12, 0.20, 0.76), (-0.55, 0.23, 0.69)],
           [(0.05, 0.012), (0.13, 0.016), (0.015, 0.008)], 'body', rim(GREEN, GREEN_L, 0.55),
           up=(0, 0.75, 0.66), k=10, bend=-0.12, capk=2.0)
    b.spot((-0.05, 0.215, 0.80), (0, 0.75, 0.66), 0.02, 'body')
    w = 'wing' + sfx
    up = (0.3, 0.8, 0.5)
    b.leaf((-0.02, 0.07, 0.80), (-0.52, 0.20, 1.12), 0.12, w, up, 5)
    b.leaf((-0.10, 0.11, 0.78), (-0.66, 0.31, 0.96), 0.10, w, up, 5)
    b.leaf((0.02, 0.05, 0.80), (-0.28, 0.11, 1.13), 0.08, w, up, 4)

def build_neck_head(b):
    b.side = 1
    nd = (N1 - N0).normalized()
    dors = V((-nd.z, 0, nd.x))
    bone('neck', N0, N1, 'body')
    bone('head', N1, (0.95, 0, 1.42), 'neck')
    b.tube([N0 - nd * 0.06, N0.lerp(N1, .5) + dors * 0.02, N1 + nd * 0.03],
           [(0.14, 0.13), (0.118, 0.112), (0.10, 0.092)], 'neck',
           lambda t, th, co: mix(mix(OLIVE, BROWN, 0.5), GREEN, ss(-0.2, 0.4, sin(th))), up=dors, k=8, e=2.4)
    for t0, t1 in ((-0.02, 0.52), (0.48, 1.02)):
        pts = [N0.lerp(N1, t0 + (t1 - t0) * f) + dors * 0.095 for f in (0, .5, 1)]
        b.tube(pts, [(0.12, 0.03), (0.18, 0.042), (0.135, 0.03)], 'neck', rim(TEAL, GREEN_L),
               up=dors, k=8, e=2.6, bend=-0.3)
    for s in (1, -1):
        b.side = s
        for t in (0.14, 0.36, 0.62, 0.84):
            b.spot(N0.lerp(N1, t) + dors * 0.128 + V((0, 0.075, 0)), dors + V((0, 0.3, 0)), 0.022, 'neck')
        sh = N1 + dors * 0.09
        b.leaf(sh + V((-0.03, 0.05, 0)), sh + V((-0.30, 0.14, 0.10)), 0.06, 'neck', (0.2, 0.6, 0.75), 4)
        b.leaf(sh + V((-0.08, 0.07, -0.03)), sh + V((-0.28, 0.24, -0.06)), 0.05, 'neck', (0.2, 0.5, 0.8), 4)
    b.side = 1
    # head: an inverted triangle running from crown C to mouth M, face toward F
    C, M = V((0.80, 0, 1.50)), V((1.07, 0, 1.08))
    hd = (M - C).normalized()
    F = V((-hd.z, 0, hd.x))

    def hcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(0.0, 0.9, sin(th)) * 0.8)
        return mix(mix(GREEN_D, c, ss(0.0, 0.25, t)), OLIVE, ss(0.8, 1.0, t))
    b.tube([C, C.lerp(M, .22), C.lerp(M, .48), C.lerp(M, .78), M],
           [(0.13, 0.09), (0.215, 0.13), (0.20, 0.135), (0.115, 0.10), (0.06, 0.055)], 'head', hcol,
           up=F, k=11, n=14, e=2.3)
    # brow ridge and snout plates
    b.blob(C.lerp(M, 0.62) + F * 0.10, hd * 0.13, 0.07, 0.035, 'head', GREEN_L, up=F, k=6)
    for s in (1, -1):
        b.side = s
        ec = C.lerp(M, 0.30) + F * 0.04 + V((0, 0.195, 0))
        b.blob(ec, hd * 0.165 + V((0, -0.045, 0)), 0.095, 0.115, 'head', AMBER, up=F, n=14, k=10, mat=1)
        b.spine(M + V((0, 0.04, 0)) - hd * 0.02, M + hd * 0.14 - F * 0.02 + V((0, 0.01, 0)), 0.026, 'head',
                mid=M + hd * 0.06 + V((0, 0.06, 0)))
        sfx = '.L' if s > 0 else '.R'
        P = [V((0.88, 0.07, 1.54)), V((0.96, 0.12, 1.80)), V((0.88, 0.18, 2.03)), V((0.68, 0.24, 2.17))]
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
        b.tube(P, [0.021, 0.015, 0.010, 0.005], antw,
               lambda t, th, co: mix(BROWN, TAN, 0.5 + 0.5 * sin(t * 75)), n=6, up=(0, 1, 0), k=25)
    b.side = 1

def build_foreleg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    SH, CE = V((0.62, 0.12, 1.05)), V((0.70, 0.30, 0.60))
    FE, TT = V((1.22, 0.36, 0.95)), V((1.10, 0.34, 0.33))
    cx, fe, ti = 'fcoxa' + sfx, 'ffemur' + sfx, 'ftibia' + sfx
    bone(cx, SH, CE, 'neck', s); bone(fe, CE, FE, cx, s); bone(ti, FE, TT, fe, s)
    base = mix(GREEN, GREEN_L, 0.55)
    b.tube([SH, CE], [(0.055, 0.075), (0.05, 0.062)], cx,
           lambda t, th, co: mix(mix(base, GREEN_D, ss(0.3, -0.8, sin(th)) * 0.6), BROWN, ss(0.88, 1, t)),
           up=(1, 0, 0.2), k=5, e=3.0)
    b.blob(SH, (0, 0, 0.06), 0.06, 0.06, cx, KNOB)
    b.blob(CE, (0, 0, 0.062), 0.058, 0.058, fe, KNOB)
    fd = (FE - CE).normalized()
    upf = V((fd.z, 0, -fd.x)).normalized()  # lower edge of the femur plate
    frad = [(0.042, 0.07), (0.055, 0.105), (0.04, 0.06)]

    def fcol(t, th, co):
        c = mix(GREEN_L, GREEN, ss(0.2, -0.9, sin(th)))
        return mix(c, mix(BROWN, ORANGE, 0.3), ss(0.75, 1.0, sin(th)) * 0.8)
    b.tube([CE, CE.lerp(FE, .5), FE], frad, fe, fcol, up=upf, k=9, e=2.4)
    for t in (0.22, 0.37, 0.52, 0.67, 0.82):
        w = keyed([(0, frad[0]), (.5, frad[1]), (1, frad[2])], t)[1]
        p = CE.lerp(FE, t) + upf * w * 0.88
        b.spine(p, p + upf * 0.11 * (1 - 0.35 * t) + fd * 0.04, 0.02, fe)
    b.spot(CE.lerp(FE, 0.32) + V((0, 0.05, 0)), (0, 1, 0), 0.028, fe)
    b.spot(CE.lerp(FE, 0.55) + V((0, 0.05, 0)) - upf * 0.03, (0, 1, 0), 0.016, fe)
    b.blob(FE, (0, 0, 0.052), 0.05, 0.05, ti, KNOB)
    path = [FE, V((1.31, 0.35, 0.66)), TT]
    upt = V((-1, 0, 0.15)).normalized()  # inner (cutting) edge
    trad = [(0.03, 0.058), (0.028, 0.066), (0.006, 0.008)]

    def tcol(t, th, co):
        c = mix(GREEN_L, GREEN, ss(-0.2, -1.0, sin(th)))
        c = mix(c, mix(ORANGE, BROWN, 0.35), ss(0.2, 0.9, sin(th)))
        return mix(c, TAN, ss(0.82, 1.0, t))
    b.tube(path, trad, ti, tcol, up=upt, k=12, e=2.2, capk=3.0)
    fine = cr(path, 101)
    for t in (0.16, 0.29, 0.42, 0.55, 0.68, 0.80):
        i = int(t * 100)
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        w = keyed([(0, trad[0]), (.5, trad[1]), (1, trad[2])], t)[1]
        p = fine[i] + upt * w * 0.85
        b.spine(p, p + upt * 0.085 * (1 - 0.5 * t) + tg * 0.045, 0.02, ti)
    b.blob(TT + V((0, 0, -0.035)), (0, 0, 0.045), 0.011, 0.011, ti, LIME, up=(1, 0, 0), n=8, k=6, mat=2)

LEGS = {'m': dict(hip=V((0.10, 0.15, 0.56)), ankle=V((0.32, 0.80, 0.05)), L1=0.50, L2=0.72, lift=0.15),
        'h': dict(hip=V((-0.14, 0.15, 0.56)), ankle=V((-1.00, 0.72, 0.05)), L1=0.78, L2=0.95, lift=0.17)}
TARSUS, TOE_DROP = 0.22, asin(0.035 / 0.22)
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
    b.tube([(H.x, 0.05, 0.58), H], [0.075, 0.058], 'body', lambda t, th, co: mix(OLIVE, BROWN, t), up=Z, k=4)

    def fcol(t, th, co):
        c = mix(GREEN, GREEN_L, ss(-0.2, 1.0, (co - H.lerp(K, t)).normalized().z) * 0.9)
        return mix(c, BROWN, max(ss(0.08, 0.0, t), ss(0.9, 1.0, t)))
    b.tube([H, H.lerp(K, .3), K], [(0.06, 0.062), (0.082, 0.074), (0.046, 0.047)], fe, fcol, up=nrm, k=9, n=10, e=2.3)
    if kind == 'h':
        b.spot(H.lerp(K, 0.3) + V((0, 0.03, 0.055)), (0, 0.4, 1), 0.022, fe)
    b.blob(K, (K - H).normalized() * 0.05, 0.05, 0.05, ti, KNOB, up=nrm)
    b.tube([K, K.lerp(A, .5), A], [0.047, 0.039, 0.028], ti,
           lambda t, th, co: mix(mix(GREEN, OLIVE, t), BROWN, ss(0.86, 1.0, t)), up=nrm, k=8, n=8)
    td = (A - K).normalized()
    back = nrm.cross(td)
    for t, ln in ((0.12, 0.07), (0.4, 0.05), (0.65, 0.05)):
        p = K.lerp(A, t) - back * 0.03
        b.spine(p, p - back * ln + td * 0.04, 0.014, ti)
    for sg in (1, -1):
        p = K.lerp(A, 0.93)
        b.spine(p, p + nrm * sg * 0.06 + td * 0.05, 0.016, ti)
    d = (T - A).normalized()
    for f, r in ((0.17, 0.031), (0.5, 0.026), (0.8, 0.022)):
        b.blob(A.lerp(T, f), d * 0.048, r, r, ta, mix(OLIVE, BROWN, f), up=Z, n=8, k=6)
    sd = d.cross(Z)
    for sg in (1, -1):
        b.spine(T - d * 0.02, T + d * 0.11 - Z * 0.012 + sd * sg * 0.05, 0.014, ta, c0=BROWN, c1=TAN,
                mid=T + d * 0.05 + Z * 0.03 + sd * sg * 0.025)

# ------------------------------------------------------------------ scene
def clean():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for x in list(coll):
            coll.remove(x)

def materials():
    def new(name):
        m = bpy.data.materials.new(name)
        m.use_nodes = True
        nt = m.node_tree
        return m, nt, nt.nodes['Principled BSDF']
    chitin, nt, p = new('Chitin')
    vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
    tc = nt.nodes.new('ShaderNodeTexCoord')
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 6
    ramp = nt.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value = 0.3; ramp.inputs['From Max'].default_value = 0.7
    ramp.inputs['To Min'].default_value = 0.78; ramp.inputs['To Max'].default_value = 1.12
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.02
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    nt.links.new(nz.outputs['Fac'] if 'Fac' in nz.outputs else nz.outputs[0], ramp.inputs['Value'])
    nt.links.new(vc.outputs['Color'], mul.inputs['A'])
    nt.links.new(ramp.outputs['Result'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], p.inputs['Base Color'])
    nt.links.new(nz.outputs[0], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], p.inputs['Normal'])
    p.inputs['Roughness'].default_value = 0.38
    p.inputs['Coat Weight'].default_value = 0.6
    p.inputs['Coat Roughness'].default_value = 0.2

    eye, nt, p = new('Eye')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 80
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.12
    mr.inputs['To Min'].default_value = 0.55; mr.inputs['To Max'].default_value = 1.0
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
    mul.inputs['Factor'].default_value = 1.0
    mul.inputs['A'].default_value = (*AMBER, 1)
    nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    nt.links.new(vo.outputs['Distance'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], mul.inputs['B'])
    nt.links.new(mul.outputs['Result'], p.inputs['Base Color'])
    nt.links.new(mul.outputs['Result'], p.inputs['Emission Color'])
    p.inputs['Emission Strength'].default_value = 0.5
    p.inputs['Roughness'].default_value = 0.12
    p.inputs['Coat Weight'].default_value = 1.0

    glow, nt, p = new('Glow')
    p.inputs['Base Color'].default_value = (*LIME, 1)
    p.inputs['Emission Color'].default_value = (*LIME, 1)
    p.inputs['Emission Strength'].default_value = 2.5
    return chitin, eye, glow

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

    def solve(phi):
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
                p = (phi + lg['ph']) % 1.0
                if p < DUTY:
                    x, z, u = STRIDE / 2 - STRIDE * p / DUTY, 0.0, 0.0
                else:
                    u = (p - DUTY) / (1 - DUTY)
                    x, z = -STRIDE / 2 + STRIDE * (0.5 - 0.5 * cos(pi * u)), g['lift'] * sin(pi * u)
                sw = sin(pi * u)
                A = lg['A0'] + V((x, s * 0.04 * sw, z))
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

    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    prev = {}
    for f in range(NFRAMES + 1):
        basis = solve((f % NFRAMES) / NFRAMES)
        for n, B in basis.items():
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
                print('WARN bone drift', n, f, B.translation.length)
    arm.animation_data.action.name = 'Walk'
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, NFRAMES
    sc.render.fps = FPS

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
    sun.data.energy = 4.0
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

def aim(cam, direction, target=(-0.08, 0, 0.9), scale=3.7):
    d = V(direction).normalized()
    cam.location = V(target) + d * 12
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale

GAME_VIEW = (0.5 * cos(radians(30)), -0.866 * cos(radians(30)), sin(radians(30)))

def main():
    clean()
    ob, arm = build()
    cam = stage()
    sc = bpy.context.scene
    if 'stills' in ARGS:
        sc.render.resolution_x = sc.render.resolution_y = 900
        views = {'game': GAME_VIEW, 'side': (0, -1, 0.02), 'front': (1, 0, 0.05), 'top': (0.001, -0.02, 1),
                 'rear': (-0.6, 0.7, 0.45)}
        for name, d in views.items():
            aim(cam, d)
            sc.render.filepath = os.path.join(OUT, 'still_%s.png' % name)
            bpy.ops.render.render(write_still=True)
    animate(arm)
    aim(cam, GAME_VIEW, target=(-0.08, 0, 0.8), scale=3.9)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'razor_mantis.blend'))
    for view in [a for a in ARGS if a.startswith('anim')]:
        if view == 'anim_side':
            aim(cam, (0, -1, 0.12), target=(-0.08, 0, 0.85), scale=3.7)
        sc.render.resolution_x = sc.render.resolution_y = 720
        sc.cycles.samples = 48
        sc.render.filepath = os.path.join(OUT, 'frames', view + '_')
        bpy.ops.render.render(animation=True)
    if 'glb' in ARGS:
        for o in bpy.data.objects:
            o.select_set(o in (ob, arm))
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, 'razor_mantis.glb'), export_format='GLB',
                                  use_selection=True, export_animations=True, export_vertex_color='ACTIVE')

main()
