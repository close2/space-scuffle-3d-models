"""unitkit: builds a Space Scuffle unit as a rigged, painted 3D model with animation clips.

A unit is one script (see README.md and ../razor_mantis/unit.py) that defines geometry, bones and
pose functions and ends with run(UNIT, __file__). Run it with ../kit/unit.sh <slug> <args>.

Axes: +X forward, +Y left, +Z up, ground at z = 0.
"""
import bpy, bmesh, os, sys, subprocess
from math import sin, cos, pi, sqrt, copysign, radians, asin, atan2
from mathutils import Vector as V, Matrix

KIT = os.path.dirname(os.path.abspath(__file__))
OUT = None  # the unit's directory, set by run()
ARGS = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
Z = V((0, 0, 1))

def texpath(name):
    """A texture file from the unit's tex/ directory, else from the kit's shared tex/."""
    p = os.path.join(OUT, 'tex', name)
    return p if os.path.exists(p) else os.path.join(KIT, 'tex', name)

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


# Material slots. A unit may pass its own list as UNIT['materials']; the indices are what tube(mat=...) takes.
#   tex: tiled detail + normal map '<tex>_detail.png' / '<tex>_normal.png' (multiplied with the vertex colour)
#   color: constant colour instead (never painted); emit: emission strength; tile: world size of one tile
MATERIALS = [
    dict(name='Chitin', tex='carapace', normal=2.0, rough=0.36, coat=0.6, tile=0.55),
    dict(name='Eye', tex='eye', normal=0.9, rough=0.15, coat=1.0, emit=0.45, tile=0.3),
    dict(name='Glow', color=LIME, emit=1.3, rough=0.3),
    dict(name='Leaf', tex='leaf', normal=1.5, rough=0.5, coat=0.15),
    dict(name='Belly', tex='belly', normal=1.2, rough=0.6, coat=0.1),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.3, coat=0.5, tile=0.35),
]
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
        S = S or (MATERIALS[mat].get('tile', 0.5) if isinstance(mat, int) else 0.6)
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

    def spine(self, base, tip, r, bone, c0=TAN, c1=ORANGE, mid=None, mat=5):
        base, tip = V(base), V(tip)
        mid = base.lerp(tip, 0.5) if mid is None else V(mid)
        self.tube([base, mid, tip], [r, r * 0.66, r * 0.1], bone,
                  lambda t, th, co: mix(c0, c1, t), n=7, k=7, capk=1.5, mat=mat)

    def spot(self, c, normal, r, bone, color=LIME, ring=None, mat=2):
        """A small glowing dome with a dark ring, lying on a surface with the given normal."""
        ring = mix(GREEN_D, BROWN, 0.3) if ring is None else ring
        normal = V(normal).normalized()
        ax = normal.orthogonal().normalized()
        self.blob(V(c) - normal * r * 0.15, ax * r * 1.45, r * 1.45, r * 0.5, bone, ring,
                  up=normal, n=10, k=6)
        self.blob(V(c) + normal * r * 0.12, ax * r, r, r * 0.5, bone, color, up=normal, n=10, k=6, mat=mat)

    def leaf(self, base, tip, width, bone, up, teeth=5, curl=0.10, mat=3):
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
                  n=8, up=up, bend=0.22, capk=3.0, mat=mat, uv='leaf', e=1.6)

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


# ------------------------------------------------------------------ scene
def clean():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for x in list(coll):
            coll.remove(x)

def materials():
    out = []
    for md in MATERIALS:
        m = bpy.data.materials.new(md['name'])
        m.use_nodes = True
        nt = m.node_tree
        p = nt.nodes['Principled BSDF']
        p.inputs['Roughness'].default_value = md.get('rough', 0.4)
        p.inputs['Coat Weight'].default_value = md.get('coat', 0.3)
        p.inputs['Coat Roughness'].default_value = 0.2
        p.inputs['Metallic'].default_value = md.get('metallic', 0.0)
        if 'color' in md:
            p.inputs['Base Color'].default_value = (*md['color'], 1)
            p.inputs['Emission Color'].default_value = (*md['color'], 1)
            p.inputs['Emission Strength'].default_value = md.get('emit', 0.0)
        else:
            vc = nt.nodes.new('ShaderNodeVertexColor'); vc.layer_name = 'Col'
            src = vc.outputs['Color']
            if md.get('tex'):
                ti = nt.nodes.new('ShaderNodeTexImage'); ti.image = bpy.data.images.load(texpath(md['tex'] + '_detail.png'))
                mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
                mul.inputs['Factor'].default_value = 1.0
                nt.links.new(ti.outputs['Color'], mul.inputs['A'])
                nt.links.new(vc.outputs['Color'], mul.inputs['B'])
                src = mul.outputs['Result']
                tn = nt.nodes.new('ShaderNodeTexImage'); tn.image = bpy.data.images.load(texpath(md['tex'] + '_normal.png'))
                tn.image.colorspace_settings.name = 'Non-Color'
                nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = md.get('normal', 1.0)
                nt.links.new(tn.outputs['Color'], nm.inputs['Color'])
                nt.links.new(nm.outputs['Normal'], p.inputs['Normal'])
            nt.links.new(src, p.inputs['Base Color'])
            if md.get('emit'):
                nt.links.new(src, p.inputs['Emission Color'])
                p.inputs['Emission Strength'].default_value = md['emit']
        out.append(m)
    return out

def assemble(build_fn, name):
    """Runs the unit's build function on a Builder and returns the skinned mesh object and its armature."""
    b = Builder()
    build_fn(b)
    bmesh.ops.recalc_face_normals(b.bm, faces=b.bm.faces)
    b.pack_atlas()
    me = bpy.data.meshes.new(name)
    b.bm.to_mesh(me)
    b.bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for g in b.groups:
        ob.vertex_groups.new(name=g)
    for m in materials():
        me.materials.append(m)
    me.color_attributes.active_color = me.color_attributes['Col']
    me.color_attributes.render_color_index = 0
    ad = bpy.data.armatures.new(name + 'Rig')
    arm = bpy.data.objects.new(name + 'Rig', ad)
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
    assert not missing, 'vertex groups without a bone: %s' % missing
    print('UNIT verts', len(me.vertices), 'faces', len(me.polygons), 'bones', len(BONES), flush=True)
    return ob, arm

# ------------------------------------------------------------------ animation
FPS = 24
CLIPS = {}

def Rx(a): return Matrix.Rotation(a, 4, 'X')
def Ry(a): return Matrix.Rotation(a, 4, 'Y')   # positive pitches +X toward -Z (nose down)
def Rz(a): return Matrix.Rotation(a, 4, 'Z')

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

def planted(lg):
    """Foot function for clips whose feet do not move."""
    return V((0, 0, 0)), 0.0

def step(lg, phi, stride, duty, swing_out=0.04):
    """Foot function of a walk in place: on the ground the foot slides back over `stride`, then swings forward.
    phi is the cycle phase 0..1; the leg's own 'ph' offsets it, 'lift' is its swing height, 's' its side."""
    p = (phi + lg['ph']) % 1.0
    if p < duty:
        x, z, u = stride / 2 - stride * p / duty, 0.0, 0.0
    else:
        u = (p - duty) / (1 - duty)
        x, z = -stride / 2 + stride * (0.5 - 0.5 * cos(pi * u)), lg['lift'] * sin(pi * u)
    sw = sin(pi * u)
    return V((x, lg['s'] * swing_out * sw, z)), sw

def frame3(d, n):
    x = d.normalized()
    z = (n - x * n.dot(x)).normalized()
    return Matrix((x, z.cross(x), z)).transposed()

class Rig:
    """Poses the armature from world-axis rotations (FK) and foot targets (two-bone IK), and bakes clips.

    legs: [dict(bones=(upper, lower, foot), pole=V, ph=phase, lift=height, s=+1 left / -1 right)], in rest-pose
    coordinates. The knee bends toward `pole`. The foot bone keeps its rest pitch plus `droop` degrees times the
    foot function's second value."""
    def __init__(self, arm, legs):
        self.arm = arm
        self.REST = {n: arm.data.bones[n].matrix_local.copy() for n in BONES}
        self.PAR = {n: BONES[n][2] for n in BONES}
        self.legs = {}
        for lg in legs:
            fe, ti, ta = lg['bones']
            self.legs[fe] = dict(lg, ti=ti, ta=ta, H0=BONES[fe][0], K0=BONES[ti][0], A0=BONES[ta][0], T0=BONES[ta][1])

    def solve(self, fk, foot):
        """Bone bases for one frame. fk = {bone: (rotation[, offset])}: a rotation about world axes at the bone's
        head, applied on top of what the bone inherits. foot(leg) = (ankle offset from rest, droop 0..1)."""
        REST, PAR, D, basis = self.REST, self.PAR, {}, {}

        def rot3(n):
            return REST[n].to_3x3().to_4x4()
        for n in BONES:
            p = PAR[n]
            I = REST[n].copy() if p is None else D[p] @ REST[p].inverted() @ REST[n]
            if n in D:
                pass
            elif n in self.legs:
                lg = self.legs[n]
                off, sw = foot(lg)
                H = I.translation.copy()
                L1, L2 = (lg['K0'] - lg['H0']).length, (lg['A0'] - lg['K0']).length
                K, A = ik2(H, lg['A0'] + off, L1, L2, V(lg['pole']))
                n1 = (K - H).cross(A - K)
                n0 = (lg['K0'] - lg['H0']).cross(lg['A0'] - lg['K0'])
                D[n] = Matrix.Translation(H) @ (frame3(K - H, n1) @ frame3(lg['K0'] - lg['H0'], n0).transposed()).to_4x4() @ rot3(n)
                D[lg['ti']] = Matrix.Translation(K) @ (frame3(A - K, n1) @ frame3(lg['A0'] - lg['K0'], n0).transposed()).to_4x4() @ rot3(lg['ti'])
                d0 = lg['T0'] - lg['A0']
                dh = V((d0.x, d0.y, 0)).normalized()
                al = asin(max(-1, min(1, -d0.z / d0.length))) + radians(lg.get('droop', 42)) * sw
                d1 = dh * cos(al) - Z * sin(al)
                D[lg['ta']] = Matrix.Translation(A) @ (frame3(d1, Z) @ frame3(d0, Z).transposed()).to_4x4() @ rot3(lg['ta'])
            elif n in fk:
                R, T = (tuple(fk[n]) + ((0, 0, 0),))[:2]
                h = I.translation.copy()
                D[n] = Matrix.Translation(V(T) + h) @ R @ Matrix.Translation(-h) @ I
            else:
                D[n] = I
            basis[n] = I.inverted() @ D[n]
        return basis

    def bake(self, name, nframes, pose, loop=False, travel=0.0):
        """Keys the clip on frames 1..nframes+1. pose(f) -> (fk, foot, scales) for f = 0..nframes, where scales is
        {bone: stretch along the bone} (volume-preserving; {} for none). A looping clip must give the same pose at
        f = 0 and f = nframes. travel: ground distance covered per cycle of a walk (scrolls the ground in renders)."""
        arm = self.arm
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
        ad = arm.animation_data_create()
        act = bpy.data.actions.new(name)
        ad.action = act
        prev = {}
        moved = {n for f in range(nframes + 1) for n, v in pose(f)[0].items() if len(v) > 1}
        stretched = {n for f in range(nframes + 1) for n in pose(f)[2]}
        for f in range(nframes + 1):
            fk, foot, scales = pose(f)
            for n, B in self.solve(fk, foot).items():
                if n.startswith('fx_'):
                    continue   # marks for the game (effects-3d.md 3.1): they follow their parent and get no keys
                pb = arm.pose.bones[n]
                pb.rotation_mode = 'QUATERNION'
                q = B.to_quaternion()
                if n in prev and q.dot(prev[n]) < 0:
                    q.negate()
                prev[n] = q.copy()
                pb.rotation_quaternion = q
                pb.keyframe_insert('rotation_quaternion', frame=f + 1)
                if n in moved:
                    pb.location = B.translation
                    pb.keyframe_insert('location', frame=f + 1)
                elif B.translation.length > 2e-3:
                    print('WARN bone drift (leg out of reach?)', name, n, f, round(B.translation.length, 4), flush=True)
                if n in stretched:
                    k = scales.get(n, 1.0)
                    pb.scale = k if isinstance(k, tuple) else (1 / sqrt(k), k, 1 / sqrt(k))   # tuple: explicit (x, y, z)
                    pb.keyframe_insert('scale', frame=f + 1)
        for pb in arm.pose.bones:
            pb.scale = (1, 1, 1)
            pb.location = (0, 0, 0)
        tr = ad.nla_tracks.new()  # stashed so every clip is kept and exported
        tr.name = name
        tr.strips.new(name, 1, act)
        tr.mute = True
        CLIPS[name] = dict(action=act, frames=nframes, loop=loop, travel=travel)

def play(arm, name):
    """Makes one clip the armature's active action and sets the scene's frame range to it."""
    c = CLIPS[name]
    arm.animation_data.action = c['action']
    if c['action'].slots:
        arm.animation_data.action_slot = c['action'].slots[0]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, c['frames'] + (0 if c['loop'] else 1)
    sc.frame_set(1)

# ------------------------------------------------------------------ rendering
def stage():
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.cycles.use_denoising = True
    sc.cycles.transparent_max_bounces = 256   # stacked effect ribbons would otherwise render black
    sc.render.threads_mode = 'FIXED'
    sc.render.threads = 4   # several units are built at the same time on a shared machine
    sc.render.fps = FPS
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
    ch = nt.nodes.new('ShaderNodeTexChecker'); ch.name = 'Checker'
    ch.inputs['Color1'].default_value = (0.040, 0.034, 0.028, 1)
    ch.inputs['Color2'].default_value = (0.060, 0.052, 0.042, 1)
    nt.links.new(tc.outputs['Object'], ch.inputs['Vector'])
    nt.links.new(ch.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color'])
    nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    ground.data.materials.append(m)
    cam = bpy.data.objects.new('Camera', bpy.data.cameras.new('Camera'))
    cam.data.type = 'ORTHO'
    sc.collection.objects.link(cam)
    sc.camera = cam
    return cam

def scroll_ground(clip):
    """A walk in place: the checkered ground slides back by `travel` per cycle, so sliding feet would show."""
    ground = bpy.data.objects['Ground']
    ground.animation_data_clear()
    travel = clip['travel']
    size = travel / 2 if travel else 0.35
    while size and size < 0.25:
        size *= 2
    ground.data.materials[0].node_tree.nodes['Checker'].inputs['Scale'].default_value = 1.0 / size
    ground.location = (0.013, 0.017, 0)
    if travel:
        ground.keyframe_insert('location', frame=1)
        ground.location.x -= travel
        ground.keyframe_insert('location', frame=clip['frames'] + 1)

def aim(cam, direction, target, scale):
    d = V(direction).normalized()
    cam.location = V(target) + d * 20
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale

GAME_VIEW = (0.5 * cos(radians(30)), -0.866 * cos(radians(30)), sin(radians(30)))  # the game's 3/4 angle, head lower right

def bounds(ob):
    cs = [v.co for v in ob.data.vertices]
    lo = V([min(c[i] for c in cs) for i in range(3)])
    hi = V([max(c[i] for c in cs) for i in range(3)])
    return lo, hi

def strip(paths, out, cell=360, cols=5):
    from PIL import Image
    rows = (len(paths) + cols - 1) // cols
    o = Image.new('RGB', (cell * cols, cell * rows))
    for i, p in enumerate(paths):
        im = Image.open(p).convert('RGB')
        im.thumbnail((cell, cell))
        o.paste(im, ((i % cols) * cell, (i // cols) * cell))
    o.save(out, quality=88)

# ------------------------------------------------------------------ painted atlas
PAINT_RES = (2720, 1530)
VIEWS = {}       # name -> (right axis, up axis, centre along right, centre along up, width in units, mirror, body only)
LIMB_BONES = ()  # bone-name prefixes of the limbs hidden in the 'side_body' view
VIEW_FADE = {}   # optional, view name -> (bottom, top): share of the frame height over which the view's weight fades out
                 # toward that edge (0: no fade). For views that show a part of the model (buildingkit's paint_split).

def set_views(ob, limb_bones):
    """Orthographic 16:9 paint views framed on the rest pose. 'side' is seen from the right and mirrored onto both
    halves; 'side_body' is the same with the limbs hidden, so the flank behind them gets paint too."""
    global LIMB_BONES
    LIMB_BONES = tuple(limb_bones)
    lo, hi = bounds(ob)
    c, d = (lo + hi) / 2, hi - lo
    fit = lambda w, h: max(w, h * 16 / 9) * 1.1
    VIEWS.clear()
    VIEWS['side'] = (V((1, 0, 0)), V((0, 0, 1)), c.x, c.z, fit(d.x, d.z), True, False)
    if LIMB_BONES:
        VIEWS['side_body'] = (V((1, 0, 0)), V((0, 0, 1)), c.x, c.z, fit(d.x, d.z), True, True)
    VIEWS['top'] = (V((1, 0, 0)), V((0, 1, 0)), c.x, 0.0, fit(d.x, d.y), False, False)
    VIEWS['front'] = (V((0, 1, 0)), V((0, 0, 1)), 0.0, c.z, fit(d.y, d.z), False, False)

def leg_vertices(ob):
    idx = {g.index for g in ob.vertex_groups if g.name.startswith(LIMB_BONES)} if LIMB_BONES else set()
    return [any(g.group in idx for g in v.groups) for v in ob.data.vertices]

REF_MEDIAN = 0.22  # a reference view whose median brightness is below this is lifted, so Flow can read its shapes

def lift_dark(im):
    """Brightens a dark reference render with a gamma curve (hues kept) until the model's median brightness is
    REF_MEDIAN. Dark models otherwise reach Flow as near-black silhouettes. The paint's colours come from the
    artwork Flow is given, not from this picture, so the lift does not make the result paler by itself."""
    import numpy as np
    from PIL import Image
    a = np.asarray(im).astype(np.float32) / 255.0
    inside = a[..., 3] > 0.5
    if not inside.any():
        return im
    med = float(np.median(a[..., :3].max(axis=2)[inside]))
    if med <= 0.0 or med >= REF_MEDIAN:
        return im
    g = max(0.35, np.log(REF_MEDIAN) / np.log(max(med, 1e-3)))
    a[..., :3] = a[..., :3] ** g
    return Image.fromarray((a * 255.0 + 0.5).astype(np.uint8), 'RGBA')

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
        m.translation = right * cr_ + up * cu + back * 20
        cam.matrix_world = m
        cam.data.ortho_scale = W
        path = os.path.join(OUT, 'paint', 'raw_%s.png' % name)
        sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        im = Image.open(path).convert('RGBA')
        im.getchannel('A').point(lambda a: 255 if a > 127 else 0).save(os.path.join(OUT, 'paint', 'mask_%s.png' % name))
        im = lift_dark(im)
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').save(os.path.join(OUT, 'paint', 'ref_%s.png' % name))
        os.remove(path)
    strip([os.path.join(OUT, 'paint', 'ref_%s.png' % n) for n in VIEWS], os.path.join(OUT, 'paint', 'refs.jpg'), 800, 2)

def keyframe_grey(unit):
    """The unit's idle keyframe flattened onto #808080, as Flow wants its reference pictures."""
    from PIL import Image
    dst = os.path.join(OUT, 'flow', 'keyframe_grey.png')
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    if not os.path.exists(dst):
        im = Image.open(unit['keyframe']).convert('RGBA')
        bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
        bg.alpha_composite(im)
        bg.convert('RGB').save(dst)
    return dst

def write_jobs(unit):
    """flow/jobs_sheets.json (orthographic model-sheet views of the keyframe, to model from) and
    flow/jobs_paint.json (paint-overs of this model's own reference views, to project back)."""
    import json
    kf = keyframe_grey(unit)
    what = unit['describe']
    sheet = ("Technical model sheet of exactly this creature or machine (%s), same design, colours, proportions and painting style: %%s "
             "Orthographic projection, no perspective, neutral standing pose, all limbs visible and not hidden behind each other where possible, "
             "the whole subject visible and centred, flat even #808080 grey background, no shadow on the ground, no text, no labels." % what)
    jobs = {'sheet_side': {'ref': [kf], 'prompt': sheet % 'an exact side view in profile, the camera level with the body and at a right angle to it, the head or front on the right, facing right.'},
            'sheet_top': {'ref': [kf], 'prompt': sheet % 'an exact top-down view from straight above, the head or front on the right, the body axis horizontal.'},
            'sheet_front': {'ref': [kf], 'prompt': sheet % 'an exact front view, the camera level with the middle of the body, the subject facing the viewer, left and right halves symmetrical.'}}
    json.dump(jobs, open(os.path.join(OUT, 'flow', 'jobs_sheets.json'), 'w'), indent=1)
    base = ("Two pictures are given: a plain 3D render (%%s) and a painted illustration of the same subject in three-quarter view (%s). "
            "Repaint the 3D render as a finished hand-painted game illustration with exactly the painting style, colours, materials and surface detail "
            "of the illustration: %s Thin dark outlines, painted highlights and shading. "
            "This is a paint-over: keep the geometry of the 3D render exactly. Every part stays at exactly the same position, size, angle and outline "
            "as in the render, the same pose, the same framing, nothing moved, added, removed, enlarged or redrawn in another perspective. %%s"
            "Flat even #808080 grey background, no ground, no cast shadow, no text." % (what, unit['paint_style']))
    desc = {'side': ('an exact side view', ''), 'top': ('an exact top-down view', ''), 'front': ('an exact front view', ''),
            'side_body': ('an exact side view of the body alone, with the limbs deliberately left out',
                          'Do not add the missing limbs: the body stays without them, exactly as rendered. ')}
    jobs = {'paint_' + n: {'ref': [os.path.join(OUT, 'paint', 'ref_%s.png' % n), kf], 'prompt': base % desc[n]} for n in VIEWS}
    json.dump(jobs, open(os.path.join(OUT, 'flow', 'jobs_paint.json'), 'w'), indent=1)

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
    # the render's own silhouette, shrunk a little: the paint's colours cannot tell body from grey backdrop
    valid = np.asarray(Image.fromarray(r.astype(np.uint8) * 255).filter(ImageFilter.MinFilter(5))) > 127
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
    for mi, md in enumerate(MATERIALS):
        if 'color' in md:
            base[mat == mi] = md['color']
        if not md.get('tex'):
            continue
        d = (np.asarray(Image.open(texpath(md['tex'] + '_detail.png')).convert('RGB')).astype(np.float32) / 255) ** 2.2
        d = d[::-1]
        s = mat == mi
        h, w = d.shape[:2]
        base[s] *= d[(np.floor(uv[s][:, 1] * h).astype(int)) % h, (np.floor(uv[s][:, 0] * w).astype(int)) % w]
    acc = base * 0.03
    wsum = np.full((R, R), 0.03, np.float32)

    def tree(keep):
        return BVHTree.FromPolygons([tuple(c) for c in co], [tuple(int(i) for i in tv[t]) for t in range(T) if keep[t]])
    trees = {False: tree(np.ones(T, bool)), True: tree(~tleg)}
    paintable = filled.copy()
    for mi, md in enumerate(MATERIALS):
        if not md.get('paint', 'color' not in md):
            paintable &= mat != mi
    for name, (right, up, cr_, cu, Wd, mirror, body) in VIEWS.items():
        if body and not tleg.any():
            continue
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
        if name in VIEW_FADE:   # a view of a part: texels outside its frame get nothing from it
            ok &= (np.abs(px - ix) <= 0.5) & (np.abs(py - iy) <= 0.5)
        bvh, dv = trees[body], V(d)
        for i in np.nonzero(ok)[0]:
            if bvh.ray_cast(V(P[i]) + V(N[i]) * 0.006 + dv * 0.004, dv)[0] is not None:
                ok[i] = False
        w = np.where(ok, nd ** 3, 0).astype(np.float32)
        if name in VIEW_FADE:
            for share, dist in zip(VIEW_FADE[name], (py, H - 1 - py)):
                if share > 0:
                    w *= np.clip(dist / (share * H), 0.0, 1.0).astype(np.float32)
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
    for m, md in zip(ob.data.materials, MATERIALS):
        if 'color' in md:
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
        p.inputs['Emission Strength'].default_value = max(0.3, md.get('emit', 0.0) + 0.15)
        p.inputs['Metallic'].default_value *= 0.3
        if not md.get('emit'):
            p.inputs['Coat Weight'].default_value *= 0.5
            p.inputs['Roughness'].default_value = max(p.inputs['Roughness'].default_value, 0.45)

# ------------------------------------------------------------------ attack effect
def build_fx(arm, spec):
    """Glow left behind moving parts in one clip: a fading ribbon swept by each segment plus sparks that hang in
    the air and die out. Separate objects in the 'FX' collection, never part of the model or the .glb.

    spec = dict(clip='Attack', color=(r, g, b) linear, trails=[trail, ...]); a trail is
      dict(bone='name', window=(first frame, last frame), reach=0.62, sparks=0.022) or
      dict(seg=fn, window=...) with fn(frame) -> (inner point, outer point) in world space, for anything else
      (a bolt flying off, a muzzle flash). Frames are scene frames (pose f is frame f + 1); reach is how far the
      ribbon extends from the outer point back toward the inner one; sparks is blade travel per spark (0: none);
      fade is how many frames the ribbon lasts; color overrides the spec's colour for this trail."""
    import random
    rng = random.Random(7)
    sc = bpy.context.scene
    coll = bpy.data.collections.new('FX')
    sc.collection.children.link(coll)
    clip = CLIPS[spec['clip']]
    play(arm, spec['clip'])
    last = clip['frames'] + 1
    mats = {}

    def spark_mat(color):
        m = bpy.data.materials.new('FxSpark'); m.use_nodes = True
        nt = m.node_tree
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = 4
        nt.links.new(em.outputs['Emission'], nt.nodes['Material Output'].inputs['Surface'])
        return m

    def trail_mat(color, life):
        # every ribbon vertex knows the frame it was swept at ('birth'); the shader shows it from then on, fading
        m = bpy.data.materials.new('FxTrail'); m.use_nodes = True
        nt = m.node_tree
        now = nt.nodes.new('ShaderNodeValue'); now.name = 'Now'
        for f in (1, last + 1):
            now.outputs[0].default_value = f
            now.outputs[0].keyframe_insert('default_value', frame=f)
        # the keys come out as Bezier (eased), which makes 'Now' lag the frame early in a clip: force linear
        for layer in nt.animation_data.action.layers:
            for st in layer.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for kp in fc.keyframe_points:
                            kp.interpolation = 'LINEAR'
        at =nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'birth'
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
        fade = math('SUBTRACT', 1.0, math('DIVIDE', age, life), True)
        alpha = math('MULTIPLY', math('MULTIPLY', math('MULTIPLY', fade, fade), born), ed.outputs['Fac'])
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = (*color, 1); em.inputs['Strength'].default_value = 2.2
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(alpha, mx.inputs['Fac'])
        nt.links.new(tr.outputs['BSDF'], mx.inputs[1]); nt.links.new(em.outputs['Emission'], mx.inputs[2])
        nt.links.new(mx.outputs['Shader'], nt.nodes['Material Output'].inputs['Surface'])
        return m

    ball = bpy.data.meshes.new('FxSparkBall')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=1, radius=1.0); bm.to_mesh(ball); bm.free()
    STEP, ACROSS = 0.25, 5
    for ti, tr in enumerate(spec['trails']):
        color = tuple(tr.get('color', spec['color']))
        life = tr.get('fade', 4.5)
        if (color, life) not in mats:
            mats[(color, life)] = (trail_mat(color, life), spark_mat(color))
        tmat, smat = mats[(color, life)]
        f0, f1 = tr['window']
        reach = tr.get('reach', 0.62)
        samples = []
        f = f0
        while f <= f1 + 1e-6:
            sc.frame_set(int(f), subframe=f - int(f))
            if 'seg' in tr:
                h, t = tr['seg'](f)
                samples.append((f, V(h), V(t)))
            else:
                pb = arm.pose.bones[tr['bone']]
                samples.append((f, pb.head.copy(), pb.tail.copy()))
            f += STEP
        verts, birth, edge, faces = [], [], [], []
        for i, (f, h, t) in enumerate(samples):
            env = max(0.0, sin(pi * i / (len(samples) - 1))) ** 0.6           # the ribbon narrows where the swing starts and ends
            for j in range(ACROSS):
                u = j / (ACROSS - 1)
                verts.append(h.lerp(t, 1.0 - reach * env * (1 - u)))
                birth.append(f)
                edge.append(env * (0.25 + 0.75 * u))                # brightest along the outer point's path
            if i:
                a, b = (i - 1) * ACROSS, i * ACROSS
                faces += [(a + j, a + j + 1, b + j + 1, b + j) for j in range(ACROSS - 1)]
        me = bpy.data.meshes.new('FxTrail%d' % ti)
        me.from_pydata(verts, [], faces)
        me.attributes.new('birth', 'FLOAT', 'POINT').data.foreach_set('value', birth)
        me.attributes.new('edge', 'FLOAT', 'POINT').data.foreach_set('value', edge)
        for poly in me.polygons:
            poly.use_smooth = True
        me.materials.append(tmat)
        o = bpy.data.objects.new('FxTrail%d' % ti, me)
        o.visible_shadow = False
        coll.objects.link(o)
        per = tr.get('sparks', 0.022)
        travelled = 0.0
        for (fa, ha, ta), (fb, hb, tb) in zip(samples, samples[1:]):
            if not per:
                break
            travelled += (tb - ta).length
            while travelled > per:
                travelled -= per
                u = 0.3 + 0.7 * rng.random() ** 0.6
                p0 = hb.lerp(tb, u) + V([rng.uniform(-0.02, 0.02) for _ in range(3)])
                vel = (hb.lerp(tb, u) - ha.lerp(ta, u)) / STEP * rng.uniform(0.05, 0.22)
                vel += V((rng.uniform(-0.012, 0.012), rng.uniform(-0.012, 0.012), rng.uniform(0.0, 0.02)))
                lifetime = max(1.0, min(rng.uniform(5, 13), last - fb))
                size = rng.uniform(0.008, 0.026) * tr.get('spark_size', 1.0)
                sp = bpy.data.objects.new('FxSpark', ball.copy())
                sp.data.materials.append(smat)
                sp.visible_shadow = False
                coll.objects.link(sp)
                for age_, k in ((0.0, 0.0), (0.35, 0.62), (1.0, 1.0)):   # fast at first, then hanging
                    sp.location = p0 + vel * lifetime * 0.55 * k
                    sp.keyframe_insert('location', frame=fb + age_ * lifetime)
                for fr, sz in ((fb - 0.3, 0.0), (fb + 0.5, size), (fb + lifetime * 0.5, size * 0.7), (fb + lifetime, 0.0)):
                    sp.scale = (sz, sz, sz)
                    sp.keyframe_insert('scale', frame=fr)
    print('FX objects', len(coll.objects), flush=True)
    coll.hide_render = True
    return coll

def bloom(path):
    """Soft glow around the brightest pixels of a rendered frame (presentation only)."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

# ------------------------------------------------------------------ driver
def run(unit, file):
    """Builds the unit and does what the command line asks:
      jobs       write flow/jobs_sheets.json (needs no model) and, once refviews exist, flow/jobs_paint.json
      refviews   render paint/ref_*.png (the views Flow repaints) and paint/refs.jpg, then stop
      bake       project flow/paint_*.png onto the mesh into tex/atlas.png (used from then on; 'nopaint' ignores it)
      stills     still_{game,side,front,top,rear}.png, sheet.jpg and cmp_keyframe.jpg ('quick': game and side only)
      fast       with clip=: a quarter-size, low-sample preview (for checking motion; rerender without it at the end)
      clip=Name  render a clip from the game and side cameras: <Name>_{game,side}.mp4 and strip_<Name>_{game,side}.jpg
      glb        export <slug>.glb with every clip
    The .blend is saved on every run that gets past refviews."""
    global OUT, MATERIALS
    OUT = os.path.dirname(os.path.abspath(file))
    slug = unit['slug']
    if 'materials' in unit:
        MATERIALS[:] = unit['materials']
    os.makedirs(os.path.join(OUT, 'flow'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'tex'), exist_ok=True)
    from PIL import Image
    clean()
    ob, arm = assemble(unit['build'], slug)
    cam = stage()
    sc = bpy.context.scene
    set_views(ob, unit.get('limb_bones', ()))
    lo, hi = bounds(ob)
    centre, size = (lo + hi) / 2, max(hi - lo)
    if unit.get('frame'):   # optional (centre, size): frame the body when wide wings would shrink the unit in every picture
        centre, size = V(unit['frame'][0]), unit['frame'][1]
    print('UNIT bounds', [round(x, 2) for x in lo], [round(x, 2) for x in hi], flush=True)
    if 'jobs' in ARGS or 'refviews' in ARGS:
        if 'refviews' in ARGS:
            render_refviews(ob, cam)
        write_jobs(unit)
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
    game = dict(target=centre, scale=size * 1.5)
    side = dict(target=centre, scale=size * 1.3)
    if 'stills' in ARGS:
        sc.render.resolution_x = sc.render.resolution_y = 900
        views = {'game': GAME_VIEW, 'side': (0, -1, 0.02), 'front': (1, 0, 0.05), 'top': (0.001, -0.02, 1), 'rear': (-0.6, 0.7, 0.45)}
        if 'quick' in ARGS:
            views = {k: views[k] for k in ('game', 'side')}
        for name, d in views.items():
            aim(cam, d, **(game if name == 'game' else side))
            sc.render.filepath = os.path.join(OUT, 'still_%s.png' % name)
            bpy.ops.render.render(write_still=True)
        strip([os.path.join(OUT, 'still_%s.png' % n) for n in views], os.path.join(OUT, 'sheet.jpg'), 600, 3)
        a = Image.open(os.path.join(OUT, 'still_game.png')).convert('RGB').resize((765, 765))
        k = Image.open(keyframe_grey(unit)).convert('RGB')
        k = k.crop(((k.width - k.height) // 2, 0, (k.width + k.height) // 2, k.height)).resize((765, 765))
        o = Image.new('RGB', (1530, 765)); o.paste(a, (0, 0)); o.paste(k, (765, 0))
        o.save(os.path.join(OUT, 'cmp_keyframe.jpg'), quality=88)
    rig = Rig(arm, unit['legs']() if callable(unit.get('legs')) else unit.get('legs', []))
    for name, c in unit.get('clips', {}).items():
        rig.bake(name, c['frames'], c['pose'], loop=c.get('loop', False), travel=c.get('travel', 0.0))
    fx = None
    fxs = unit.get('fx') or []
    more = fxs[1:] if isinstance(fxs, list) else []   # a list: one effect per clip (mode attacks); the first is handled as before
    unit = dict(unit, fx=fxs[0] if fxs else None) if isinstance(fxs, list) else unit
    if unit.get('fx') and unit['fx']['clip'] in CLIPS:
        fx = build_fx(arm, unit['fx'])
    more = [(s['clip'], build_fx(arm, s)) for s in more if s['clip'] in CLIPS]
    first = next(iter(CLIPS), None)
    if first:
        play(arm, first)
    aim(cam, GAME_VIEW, **game)
    bpy.ops.file.pack_all()
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, slug + '.blend'))
    for name in [a[5:] for a in ARGS if a.startswith('clip=')]:
        c = CLIPS[name]
        play(arm, name)
        scroll_ground(c)
        glow = fx is not None and unit['fx']['clip'] == name and 'nofx' not in ARGS
        if fx is not None:
            fx.hide_render = not glow
        for mclip, mfx in more:
            mfx.hide_render = not (mclip == name and 'nofx' not in ARGS)
            glow = glow or not mfx.hide_render
        grow = 1.0 if c['loop'] else 1.18   # room for lunges and effects
        for view, d, fr in (('game', GAME_VIEW, game), ('side', (0, -1, 0.12), side)):
            aim(cam, d, target=fr['target'], scale=fr['scale'] * grow)
            sc.render.resolution_x = sc.render.resolution_y = 360 if 'fast' in ARGS else 720
            sc.cycles.samples = 10 if 'fast' in ARGS else 48
            pre = os.path.join(OUT, 'frames', '%s_%s_' % (name, view))
            for old in [f for f in os.listdir(os.path.dirname(pre)) if f.startswith(os.path.basename(pre))] if os.path.isdir(os.path.dirname(pre)) else []:
                os.remove(os.path.join(os.path.dirname(pre), old))
            sc.render.filepath = pre
            bpy.ops.render.render(animation=True)
            frames = ['%s%04d.png' % (pre, f) for f in range(sc.frame_start, sc.frame_end + 1)]
            if glow:
                for p in frames:
                    bloom(p)
            subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '5' if c['loop'] else '3', '-framerate', str(FPS),
                            '-i', pre + '%04d.png', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '18',
                            os.path.join(OUT, '%s_%s.mp4' % (name, view))], check=True)
            pick = frames[::max(1, len(frames) // 10)][:10]
            strip(pick, os.path.join(OUT, 'strip_%s_%s.jpg' % (name, view)))
        if fx is not None:
            fx.hide_render = True
        for mclip, mfx in more:
            mfx.hide_render = True
    if 'glb' in ARGS:
        if first:
            play(arm, first)
        for o in bpy.data.objects:
            o.select_set(o in (ob, arm))
        bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, slug + '.glb'), export_format='GLB',
                                  use_selection=True, export_animations=True, export_animation_mode='ACTIONS',
                                  export_vertex_color='NONE' if painted else 'ACTIVE')
