"""Chain Wraith (spectral_lasher, Nocturne Coven): a hovering hooded skeleton in a tattered grey-violet robe with a
red lining, gold-trimmed dark armour with glowing red runes, skeletal bat wings with a dark red membrane, and
crimson tendrils curling out from under the robe and the sleeves. It has no legs: it floats.
Run: ../kit/unit.sh spectral_lasher nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ a fifth paint view: the back (robe, wing backs)
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    f = VIEWS['front']
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back', None)
    _write_jobs(unit)
    if back is None:
        return
    import json
    VIEWS['back'] = back
    p = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The skull, eyes and ribcage are NOT visible; we see the back of the grey hood and cloak, the backs of the pauldrons, the back of the tattered robe, the dark backs of the wing membranes with their bone fingers, and the tentacles')}
    json.dump(jobs, open(p, 'w'), indent=1)

unitkit.set_views, unitkit.write_jobs = set_views, write_jobs

def _unkeyed_marks(bake):
    """The `fx_` bones are marks for the game and carry no animation, but the kit keys every bone of the skeleton:
    their curves are removed from each clip after it is baked."""
    def wrapped(self, name, *args, **kw):
        bake(self, name, *args, **kw)
        for layer in bpy.data.actions[name].layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in [fc for fc in bag.fcurves if fc.data_path.startswith('pose.bones["fx_')]:
                        bag.fcurves.remove(fc)
    return wrapped

Rig.bake = _unkeyed_marks(Rig.bake)

# ------------------------------------------------------------------ colours and materials
CL = L(0.60, 0.56, 0.67); CL_L = L(0.78, 0.74, 0.82); CL_D = L(0.38, 0.34, 0.45); CL_VD = L(0.10, 0.08, 0.12)
LIN = L(0.66, 0.11, 0.14); LIN_D = L(0.36, 0.05, 0.09); LIN_L = L(0.84, 0.20, 0.20)
IVORY = L(0.93, 0.88, 0.73); BONE = L(0.80, 0.72, 0.54); BONE_D = L(0.47, 0.38, 0.27)
ARM = L(0.30, 0.29, 0.34); ARM_L = L(0.52, 0.51, 0.58); ARM_D = L(0.14, 0.13, 0.16)
GOLD = L(0.76, 0.64, 0.40); GOLD_L = L(0.95, 0.87, 0.64); GOLD_D = L(0.44, 0.35, 0.21)
WB = L(0.42, 0.34, 0.35); WB_L = L(0.62, 0.53, 0.52); WB_D = L(0.18, 0.13, 0.15)
MEMB = L(0.74, 0.18, 0.21); MEMB_D = L(0.42, 0.12, 0.20); MEMB_L = L(0.90, 0.34, 0.30); MEMB_E = L(0.50, 0.34, 0.52)
TEN = L(0.82, 0.10, 0.17); TEN_L = L(0.98, 0.42, 0.44); TEN_D = L(0.45, 0.04, 0.09)
BELT = L(0.50, 0.11, 0.13)
GLOWC = L(1.0, 0.09, 0.07)
MATS = [
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Bone', rough=0.5, coat=0.15),
    dict(name='Glow', color=GLOWC, emit=1.5, rough=0.3),
    dict(name='Armour', rough=0.42, coat=0.2, metallic=0.6),
    dict(name='Gold', rough=0.36, coat=0.25, metallic=0.75),
    dict(name='Membrane', rough=0.6, coat=0.1),
    dict(name='Tendril', rough=0.28, coat=0.7, emit=0.22),
    dict(name='Void', color=(0.002, 0.001, 0.002), rough=1.0, coat=0.0),
    dict(name='Vein', color=L(0.90, 0.10, 0.09), emit=0.45, rough=0.4),
]
CLOTH, BONEM, GLOWM, ARMM, GOLDM, MEMBM, TENM, VOIDM, VEINM = range(9)
X, Y = V((1, 0, 0)), V((0, 1, 0))
D = radians

def rnd(i):
    return (sin(i * 12.9898 + 4.1) * 43758.5453) % 1.0

def perp(v, a):
    v, a = V(v), V(a).normalized()
    return (v - a * v.dot(a)).normalized()

def along(curve, t):
    x = max(0.0, min(1.0, t)) * (len(curve) - 1)
    i = min(int(x), len(curve) - 2)
    return curve[i].lerp(curve[i + 1], x - i)

def bcol(t, th, co):
    c = mix(BONE, IVORY, ss(-0.2, 0.9, sin(th)))
    return mix(c, BONE_D, ss(0.1, -1.0, sin(th)) * 0.5)

def ccol(t, th, co):
    """Robe cloth: dark folds running down, lighter where it faces up."""
    a = atan2(co.y, co.x)
    c = mix(CL, CL_D, 0.6 * sin(a * 5.0 + co.z * 2.5) ** 2)
    return mix(c, CL_L, 0.3 * ss(1.6, 2.5, co.z))

class warped:
    """with warped(b, fn): every vertex built inside is moved to fn(co)."""
    def __init__(self, b, fn):
        self.b, self.fn = b, fn
    def __enter__(self):
        orig, fn = self.b.vert, self.fn
        self.b.vert = lambda co, color, bone, t: orig(fn(co), color, bone, t)
    def __exit__(self, *a):
        del self.b.vert

def flat(b, p0, p1, w, bone_, nrm, col, mat=CLOTH, sag=0.0, tip=0.08, th=0.028, n=8, k=7):
    """A flat strip from p0 to p1, lying against `nrm`, ending in a point."""
    p0, p1, nrm = V(p0), V(p1), V(nrm).normalized()
    mid = p0.lerp(p1, 0.5) + nrm * sag
    b.tube([p0, mid, p1], [(w, th), (w * 0.9, th), (w * tip, th * 0.5)], bone_, col, up=nrm, k=k, n=n, e=2.6, capk=2.0, mat=mat)

def sheet(b, P, k, m, wf, cf, mat, th=0.007, size=(1.0, 1.0)):
    """A closed two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) ->
    colour with face +1 / -1 for the two sides and 0 for the edges."""
    b.charts.append([2 * size[0], size[1], []])
    rows = []
    for i in range(k + 1):
        t = i / k
        ring_ = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            p = P(u, t)
            if off:
                n = (P(min(u + .01, 1), t) - P(max(u - .01, 0), t)).cross(P(u, min(t + .01, 1)) - P(u, max(t - .01, 0)))
                if n.length > 1e-9:
                    p = p + n.normalized() * th * off
            w = wf(u, t)
            ring_.append(b.vert(p, cf(u, t, off), w if isinstance(w, str) else (lambda t_, co_, w=w: w), t))
        rows.append(ring_)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [(jj / (2 * m) * 2 * size[0], ii / k * size[1]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, mat, uv)

def ring(cx, ra, rb, z, a):
    """Point and outward normal on a horizontal ellipse (ra across, rb fore-aft) at angle a from +X."""
    return V((cx + rb * cos(a), ra * sin(a), z)), V((cos(a) / rb, sin(a) / ra, 0)).normalized()

def chain_w(names):
    """Skin weights along a tube for a chain of bones, blended at the joints."""
    nb = len(names)
    def w(t, co):
        u = min(t * nb, nb - 1e-3)
        i = int(u)
        f = u - i
        wn = ss(0.65, 1.0, f) * 0.5 if i < nb - 1 else 0.0
        wp = ss(0.35, 0.0, f) * 0.5 if i > 0 else 0.0
        out = [(names[i], 1 - wn - wp)]
        if wn: out.append((names[i + 1], wn))
        if wp: out.append((names[i - 1], wp))
        return out
    return w

def plate(b, pts, radii, bone_, up, e=3.2, bend=-0.18, n=14, k=9, capk=1.4):
    """An armour plate: dark panel with a gold rim. Returns surf(t, x) -> point just above its outer face."""
    def col(t, th, co):
        if sin(th) < -0.35:
            return ARM_D
        edge = max(ss(0.52, 0.68, abs(cos(th))), ss(0.14, 0.08, t), ss(0.86, 0.92, t))
        c = mix(ARM, ARM_L, ss(0.3, 1.0, sin(th)) * 0.45)
        return mix(c, mix(GOLD, GOLD_L, ss(0.2, 1.0, sin(th)) * 0.7), edge)
    def mat(t, th):
        return GOLDM if (abs(cos(th)) > 0.60 or t < 0.11 or t > 0.89) and sin(th) > -0.35 else ARMM
    b.tube(pts, radii, bone_, col, up=up, k=k, n=n, e=e, bend=bend, capk=capk, mat=mat)
    fine = cr(pts, 41)
    rfine = cr([V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii], 41)
    upv = V(up).normalized()
    def surf(t, x):
        i = max(1, min(39, int(round(t * 40))))
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        nrm = (upv - tg * upv.dot(tg)).normalized()
        side = tg.cross(nrm)
        a, bb = rfine[i]
        return fine[i] + side * x + nrm * (bb + 0.006 + bend * a * (x / a) ** 2)
    return surf

def rune(b, surf, keys, bone_, r=0.011):
    """A glowing angular rune: a polyline of (t, x) on a plate's face."""
    P = [surf(t, x) for t, x in keys]
    for p0, p1 in zip(P, P[1:]):
        b.tube([p0, p1], [r, r], bone_, GLOWC, n=5, mat=GLOWM, capk=0.8)

# ------------------------------------------------------------------ torso
CX = -0.02          # fore-aft centre of the ribcage

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (0, 0, 1.30), (0, 0, 1.58), 'root')
    bone('chest', (0, 0, 1.58), (0, 0, 2.0), 'body')
    red = lambda t, th, co: mix(mix(LIN_D, LIN, 0.5 + 0.5 * sin(th * 5 + co.z * 9)), LIN_L, 0.25 * ss(0.3, 1.0, sin(th)) * sin(co.z * 23) ** 2)
    # the red mass inside the ribcage and the sinews below it
    b.blob((CX, 0, 1.77), (0, 0, 0.24), 0.165, 0.105, 'chest', red, up=X, n=14, k=10)
    b.tube([(CX - 0.01, 0, 1.64), (CX, 0, 1.48), (CX + 0.01, 0, 1.30)], [(0.125, 0.09), (0.10, 0.08), (0.15, 0.115)], 'body', red,
           up=X, k=8, n=14, mod=lambda t, th: 1 + 0.07 * sin(th * 6))
    # spine
    b.tube([(CX - 0.09, 0, 1.30), (CX - 0.105, 0, 1.70), (CX - 0.08, 0, 2.06)], [0.04, 0.042, 0.036],
           lambda t, co: [('chest', ss(1.5, 1.66, co.z)), ('body', 1 - ss(1.5, 1.66, co.z))], bcol, up=X, k=25, n=8, mat=BONEM,
           mod=lambda t, th: 1 + 0.22 * sin(t * pi * 11) ** 2)
    # sternum, broad at the top
    b.tube([(CX + 0.125, 0, 2.01), (CX + 0.145, 0, 1.90), (CX + 0.145, 0, 1.74), (CX + 0.125, 0, 1.62)],
           [(0.075, 0.02), (0.04, 0.02), (0.034, 0.018), (0.012, 0.01)], 'chest', bcol, up=X, k=9, n=10, e=2.6, mat=BONEM)
    for s in (1, -1):
        b.side = s
        AY = (0.165, 0.195, 0.205, 0.20, 0.185, 0.165)
        BX = (0.12, 0.14, 0.15, 0.15, 0.14, 0.125)
        END = (16, 14, 15, 20, 34, 52)
        for i in range(6):
            z = 1.96 - 0.066 * i
            pts = []
            for j in range(8):
                a = D(176 + (END[i] - 176) * j / 7)
                pts.append((CX + BX[i] * cos(a), AY[i] * sin(a), z - 0.05 * sin(a) + 0.03 * ss(60, 15, a * 180 / pi)))
            b.tube(pts, [(0.017, 0.026)] * 7 + [(0.014, 0.018)], 'chest', bcol, up=Z, k=13, n=6, mat=BONEM, capk=0.8)
        # collar bone
        b.tube([(CX + 0.13, 0.03, 2.01), (CX + 0.10, 0.18, 2.045), (0.0, 0.33, 2.02)], [0.022, 0.02, 0.022], 'chest', bcol,
               k=7, n=6, mat=BONEM)
    b.side = 1

    # the cloak round the back, open in front: grey outside, red lining inside
    def P(u, t):
        a = D(50 + 260 * u)
        z = 2.05 - 0.69 * t
        ay = 0.315 - 0.085 * t + 0.02 * sin(a * 6) * t
        bx = 0.19 - 0.02 * t
        return V((-0.04 + bx * cos(a), ay * sin(a), z))
    def cf(u, t, face):
        if face < 0:      # the sheet's -1 face is the outside
            c = mix(CL, CL_D, 0.6 * sin(u * 17) ** 2)
            return mix(c, CL_L, 0.3 * (1 - t))
        return mix(LIN, LIN_D, 0.3 + 0.5 * sin(u * 23) ** 2) if face > 0 else CL_D
    sheet(b, P, 8, 14, lambda u, t: [('chest', 1 - ss(0.45, 0.85, t)), ('body', ss(0.45, 0.85, t))], cf, CLOTH, th=0.012,
          size=(1.6, 0.7))
    # cowl lying on the shoulders under the hood
    b.blob((-0.085, 0, 2.05), (0, 0, 0.075), 0.27, 0.165, 'chest', lambda t, th, co: mix(CL, CL_L, ss(0.3, 1.0, t)),
           up=X, n=18, k=8, e=2.3)

# ------------------------------------------------------------------ robe below the belt
def skw(t, co):
    a = atan2(co.y, co.x + 0.08)
    s = ss(1.22, 0.40, co.z) * 0.92
    c, sn = cos(a), sin(a)
    return [('body', 1 - s), ('hem_f', s * max(0.0, c) ** 2), ('hem_b', s * max(0.0, -c) ** 2),
            ('hem.L', s * max(0.0, sn) ** 2), ('hem.R', s * max(0.0, -sn) ** 2)]

def hem_bone(a):
    c, sn = cos(a), sin(a)
    return 'hem_f' if c > 0.7 else 'hem_b' if c < -0.7 else ('hem.L' if sn > 0 else 'hem.R')

def build_robe(b):
    b.side = 1
    bone('hem_f', (0.20, 0, 1.00), (0.14, 0, 0.50), 'body')
    bone('hem_b', (-0.30, 0, 1.00), (-0.40, 0, 0.50), 'body')
    for s, sfx in ((1, '.L'), (-1, '.R')):
        bone('hem' + sfx, (-0.05, 0.30, 1.00), (-0.14, 0.28, 0.50), 'body', s)

    def scol(t, th, co):
        a = atan2(co.y, co.x + 0.06)
        g = mix(CL, CL_D, 0.65 * sin(a * 6.0 + 0.6) ** 2)
        g = mix(g, CL_L, 0.25 * ss(1.0, 1.4, co.z))
        g = mix(g, CL_D, ss(0.60, 0.0, co.z) * 0.6)
        r = mix(LIN, LIN_D, 0.35 + 0.6 * sin(a * 21) ** 2)
        r = mix(r, LIN_D, ss(0.6, 0.0, co.z) * 0.7)
        return mix(g, r, ss(D(42), D(33), abs(a)))

    def ragged(co):
        """The hem hangs in pointed tatters, longest at the back."""
        a = atan2(co.y, co.x + 0.10)
        f = ss(0.80, 0.22, co.z)
        jag = 0.34 * (0.5 + 0.5 * sin(a * 5 + 0.9)) ** 2.5 + 0.09 * (0.5 + 0.5 * sin(a * 9 + 2.0)) ** 2 + 0.06 * ss(0.3, -1.0, cos(a))
        return V((co.x - 0.10 * f * jag, co.y, co.z - f * jag))
    with warped(b, ragged):
        b.tube([(0, 0, 1.42), (-0.01, 0, 1.18), (-0.05, 0, 0.85), (-0.10, 0, 0.52), (-0.15, 0, 0.22)],
               [(0.21, 0.165), (0.33, 0.27), (0.42, 0.36), (0.44, 0.38), (0.34, 0.30)], skw, scol, up=X, k=19, n=36,
               caps=(False, True), capk=0.5, mod=lambda t, th: 1 + 0.10 * sin(th * 9) * t)
    # loose tatters trailing from the hem
    tcol = lambda t, th, co: mix(mix(CL, CL_D, 0.35 + 0.5 * t), CL_L, 0.2 * ss(0.5, 1.0, sin(th)))
    for i, (deg, ln, w) in enumerate(((28, 0.55, 0.11), (62, 0.62, 0.12), (105, 0.72, 0.14), (140, 0.86, 0.15), (172, 0.70, 0.12),
                                      (-30, 0.60, 0.11), (-75, 0.66, 0.13), (-120, 0.80, 0.15), (-155, 0.90, 0.14))):
        a = D(deg)
        p, n = ring(-0.12, 0.40, 0.34, 0.36, a)
        end = p + V((-0.14 - 0.12 * rnd(i), 0, -ln * 0.75)) + n * (0.10 + 0.12 * rnd(i + 7))
        flat(b, p + Z * 0.16 - n * 0.03, end, w, hem_bone(a), n, tcol, sag=0.07)
    # the cloak's tattered tails streaming down the back
    for i, (deg, ln, w) in enumerate(((100, 0.70, 0.13), (138, 0.85, 0.15), (180, 0.95, 0.16), (-135, 0.80, 0.15), (-102, 0.72, 0.13))):
        a = D(deg)
        p, n = ring(-0.04, 0.24, 0.18, 1.42, a)
        end = p + n * (0.28 + 0.10 * rnd(i + 3)) + V((-0.22, 0, -ln))
        flat(b, p - n * 0.02, end, w, lambda t, co, a=a: [('body', 1 - 0.8 * t), (hem_bone(a), 0.8 * t)], n,
             lambda t, th, co: mix(mix(CL, CL_D, 0.2 + 0.6 * t), CL_L, 0.25 * ss(0.4, 1.0, sin(th))), sag=0.10, k=9)
    # belt
    pts = [ring(0.0, 0.212, 0.168, 1.385, D(180 + 360 * j / 24))[0] for j in range(25)]
    b.tube(pts, [(0.016, 0.042)] * 25, 'body', lambda t, th, co: mix(BELT, LIN_D, ss(0.3, -0.8, sin(th)) * 0.6), up=Z, n=8,
           caps=(False, False), e=3.0)
    # buckle: a gold diamond with a dark centre, and the pointed tasset below it
    b.tube([(0.185, 0, 1.49), (0.20, 0, 1.385), (0.195, 0, 1.275)], [(0.006, 0.012), (0.085, 0.026), (0.006, 0.012)], 'body',
           lambda t, th, co: mix(GOLD, GOLD_L, ss(0.0, 1.0, sin(th))), up=X, n=10, e=1.3, mat=GOLDM, capk=1.0)
    b.tube([(0.207, 0, 1.445), (0.222, 0, 1.385), (0.214, 0, 1.325)], [(0.004, 0.008), (0.042, 0.014), (0.004, 0.008)], 'body',
           ARM, up=X, n=8, e=1.3, mat=ARMM, capk=1.0)
    sf = plate(b, [(0.20, 0, 1.30), (0.285, 0, 1.12), (0.36, 0, 0.90)], [(0.07, 0.022), (0.095, 0.026), (0.008, 0.012)],
               lambda t, co: [('body', 0.7), ('hem_f', 0.3)], (1, 0, 0.3), n=12)
    rune(b, sf, [(0.2, -0.03), (0.38, 0.03), (0.5, -0.025), (0.68, 0.01)], lambda t, co: [('body', 0.7), ('hem_f', 0.3)])
    # hip plates
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        p0, n0 = ring(0.0, 0.225, 0.18, 1.36, D(62))
        p1, n1 = ring(-0.01, 0.355, 0.29, 1.14, D(64))
        p2, n2 = ring(-0.03, 0.435, 0.365, 0.93, D(66))
        wts = lambda t, co, sfx=sfx: [('body', 0.75), ('hem' + sfx, 0.25)]
        sf = plate(b, [p0 + n0 * 0.02, p1 + n1 * 0.035, p2 + n2 * 0.03], [(0.10, 0.024), (0.135, 0.03), (0.02, 0.014)], wts,
                   n1 + Z * 0.3, n=14)
        rune(b, sf, [(0.18, 0.04), (0.33, -0.045), (0.45, 0.04), (0.6, -0.03), (0.74, 0.015)], wts, r=0.012)
        rune(b, sf, [(0.33, -0.045), (0.36, 0.06)], wts, r=0.01)
    b.side = 1

# ------------------------------------------------------------------ hood and skull
HC = V((0.045, 0, 2.235))       # centre of the hood
SK = V((0.05, 0, 2.225))        # centre of the skull

def build_head(b):
    b.side = 1
    bone('head', (0.0, 0, 2.06), (0.02, 0, 2.42), 'chest')
    bone('hood_tip', (-0.20, 0, 2.47), (-0.42, 0, 2.56), 'head')
    bone('jaw', (SK.x + 0.0, 0, SK.z - 0.10), (SK.x + 0.13, 0, SK.z - 0.19), 'head')
    hw = lambda t, co: [('hood_tip', ss(0.33, 0.05, t)), ('head', 1 - ss(0.33, 0.05, t))]

    def hcol(t, th, co):
        c = mix(CL, CL_L, ss(-0.2, 1.0, sin(th)) * 0.8)
        c = mix(c, CL_D, 0.35 * sin(th * 4 + t * 5) ** 2)
        return mix(c, CL_D, ss(0.2, -1.0, sin(th)) * 0.5)
    front = HC + X * 0.115

    def sweep(co):
        """The rim runs back from the brow to the cheeks and the chin, so the skull shows from the side and above."""
        fr = ss(-0.30, 0.16, co.x)
        return V((co.x - fr * (0.15 * (co.y / 0.21) ** 2 + 0.10 * ss(2.20, 2.00, co.z) + 0.05 * ss(2.36, 2.47, co.z)), co.y, co.z))
    with warped(b, sweep):
        b.tube([(-0.42, 0, 2.56), (-0.35, 0, 2.565), (-0.22, 0, 2.50), (-0.07, 0, 2.38), HC, front],
               [(0.01, 0.01), (0.05, 0.045), (0.14, 0.12), (0.195, 0.20), (0.215, 0.24), (0.205, 0.235)], hw, hcol, up=Z, k=15,
               n=26, e=2.15, caps=(True, False))
        b.tube([front, front + X * 0.025, front + X * 0.008], [(0.205, 0.235), (0.195, 0.224), (0.176, 0.205)], 'head',
               lambda t, th, co: mix(CL_L, CL_D, t), up=Z, n=26, e=2.15, caps=(False, False))
        b.blob(HC - X * 0.03, X * 0.12, 0.196, 0.222, 'head', (0, 0, 0), up=Z, n=22, k=12, e=2.15, mat=VOIDM)
    # skull
    def kcol(t, th, co):
        c = mix(BONE, IVORY, ss(-0.3, 0.8, co.z - SK.z + 0.6 * (co.x - SK.x)))
        return mix(c, BONE_D, ss(0.04, -0.06, co.x - SK.x) * 0.6)
    b.blob(SK + V((0.0, 0, 0.035)), X * 0.128, 0.118, 0.122, 'head', kcol, up=Z, n=18, k=12, mat=BONEM)
    b.blob(SK + V((0.075, 0, -0.07)), X * 0.055, 0.078, 0.05, 'head', kcol, up=Z, n=12, k=8, mat=BONEM, e=2.4)   # upper jaw
    b.blob(SK + V((0.128, 0, -0.022)), Z * 0.03, 0.017, 0.012, 'head', (0, 0, 0), up=X, n=8, k=6, mat=VOIDM)        # nose
    for s in (1, -1):
        b.side = s
        b.blob(SK + V((0.106, 0.052, 0.04)), V((0.006, 0.040, 0.008)), 0.034, 0.03, 'head', (0, 0, 0), up=X, n=10, k=7, mat=VOIDM)
        b.blob(SK + V((0.118, 0.05, 0.04)), V((0, 0.024, 0)), 0.022, 0.02, 'head', GLOWC, up=X, n=8, k=6, mat=GLOWM)
        b.tube([SK + V((0.085, 0.108, 0.085)), SK + V((0.118, 0.055, 0.078)), SK + V((0.135, 0.0, 0.058))], [0.017, 0.02, 0.016],
               'head', kcol, n=6, k=6, mat=BONEM)                                                                     # brow
        b.blob(SK + V((0.07, 0.092, -0.022)), V((0.035, -0.012, 0)), 0.022, 0.022, 'head', kcol, n=8, k=6, mat=BONEM)   # cheekbone
    b.side = 1
    teeth = lambda t, th, co: mix(IVORY, ARM_D, ss(0.80, 0.92, sin(t * pi * 9) ** 2))
    b.tube([(SK.x + 0.072 + 0.062 * cos(D(a)), 0.062 * sin(D(a)), SK.z - 0.116) for a in range(-75, 76, 15)],
           [(0.011, 0.017)] * 11, 'head', teeth, up=Z, k=37, n=6, mat=BONEM)
    b.blob(SK + V((0.07, 0, -0.145)), X * 0.06, 0.055, 0.032, 'jaw', (0, 0, 0), up=Z, n=10, k=7, mat=VOIDM)           # mouth
    jawp = lambda a, r, dz: (SK.x + 0.005 + r * cos(D(a)), 0.088 * sin(D(a)) * (r / 0.13), SK.z - 0.105 - 0.075 * cos(D(a)) ** 2 + dz)
    b.tube([jawp(a, 0.13, 0) for a in range(-90, 91, 15)], [(0.014, 0.022)] * 4 + [(0.016, 0.028)] * 5 + [(0.014, 0.022)] * 4,
           'jaw', kcol, up=Z, k=25, n=6, mat=BONEM)
    b.tube([jawp(a, 0.122, 0.028) for a in range(-60, 61, 15)], [(0.009, 0.014)] * 9, 'jaw', teeth, up=Z, k=28, n=6, mat=BONEM)

# ------------------------------------------------------------------ pauldrons, arms, hands
SH = V((0.0, 0.37, 1.99))
EL = V((-0.04, 0.66, 1.62))
WR = V((0.22, 0.82, 1.30))
HS = 1.3    # hand scale
HD = V((0.30, 0.10, -1.0)).normalized()        # the hand hangs along this

def finger(b, base, d, curl, ln, r, bone_, segs=(0.42, 0.33, 0.25), claw=0.0):
    """A bony finger from `base` along d, each joint bending further toward `curl`."""
    p, d, curl = V(base), V(d).normalized(), V(curl).normalized()
    for i, f in enumerate(segs):
        q = p + d * ln * f
        b.tube([p, q], [r * (1 - 0.12 * i), r * (0.88 - 0.12 * i)], bone_, bcol, n=6, k=3, mat=BONEM, capk=0.9)
        b.blob(q, d * r * 0.6, r * 1.05, r * 1.05, bone_, BONE, n=6, k=4, mat=BONEM)
        p, d = q, (d + curl * 0.5).normalized()
    if claw:
        b.spine(p, p + d * claw, r * 0.85, bone_, c0=BONE, c1=BONE_D, mat=BONEM)

def build_pauldron(b, s):
    b.side = s
    up = V((0, 0.45, 1))
    sf = plate(b, [(0.0, 0.15, 2.17), (0.0, 0.38, 2.24), (0.0, 0.64, 2.15), (0.0, 0.82, 1.92)],
               [(0.11, 0.03), (0.26, 0.052), (0.28, 0.052), (0.08, 0.03)], 'chest', up, bend=-0.30, n=16, k=11)
    rune(b, sf, [(0.30, -0.07), (0.42, 0.06), (0.55, -0.06), (0.70, 0.05)], 'chest', r=0.013)
    rune(b, sf, [(0.42, 0.06), (0.47, -0.10)], 'chest', r=0.011)
    rune(b, sf, [(0.55, -0.06), (0.60, 0.10)], 'chest', r=0.011)
    # a second, smaller plate under the first
    plate(b, [(0.0, 0.56, 2.02), (0.0, 0.76, 1.92), (0.0, 0.85, 1.70)], [(0.15, 0.03), (0.21, 0.042), (0.04, 0.02)], 'chest',
          (0, 1, 0.5), bend=-0.28, n=14)
    # studs at the corners
    for x in (0.21, -0.21):
        p = sf(0.5, x)
        b.spine(p - up.normalized() * 0.01, p + up.normalized() * 0.10, 0.034, 'chest', c0=GOLD, c1=GOLD_L, mat=GOLDM)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, hn = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(hn, WR, WR + HD * 0.16, fa, s)
    if s < 0:   # mark for the game: where the lash leaves the casting hand, and its direction
        bone('fx_muzzle', WR + HD * 0.16, WR + HD * 0.26, hn, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    ud, fd = (EL - SH).normalized(), (WR - EL).normalized()
    out = perp(Y, fd)
    scol = lambda t, th, co: mix(mix(CL, CL_D, 0.5 * sin(th * 4 + t * 3) ** 2), CL_D, 0.4 * t)
    # sleeve to the elbow, ragged at its end
    b.blob(SH, ud * 0.10, 0.11, 0.11, ua, scol)
    end = EL + ud * 0.02
    b.tube([SH, SH.lerp(end, 0.6), end], [0.105, 0.10, 0.125], ua, scol, n=14, k=7, up=nrm, caps=(True, False),
           mod=lambda t, th: 1 + 0.06 * sin(th * 5) * t)
    b.blob(end - ud * 0.04, ud * 0.02, 0.115, 0.115, ua, CL_VD, up=nrm, n=12, k=5)
    side = ud.cross(nrm).normalized()
    for i in range(7):
        a = 2 * pi * i / 7 + 0.4
        rad = (side * cos(a) + nrm * sin(a)).normalized()
        low = max(0.0, -rad.z)
        p = end + rad * 0.115
        dd = (ud * 0.5 - Z * (0.5 + low) + rad * 0.2).normalized()
        flat(b, p - ud * 0.03, p + dd * (0.07 + 0.24 * low + 0.05 * rnd(i + 30)), 0.045 + 0.03 * low, ua, rad,
             lambda t, th, co: mix(CL, CL_D, 0.3 + 0.6 * t), sag=0.01)
    # arm bones
    b.tube([SH, EL], [0.032, 0.028], ua, bcol, n=6, k=3, mat=BONEM)
    b.blob(EL, fd * 0.03, 0.04, 0.04, fa, bcol, n=8, k=5, mat=BONEM)
    b.tube([EL, WR], [0.03, 0.026], fa, bcol, n=6, k=3, mat=BONEM)
    # bracer: dark steel with gold cuffs, a gold blade over the elbow, a red band at the wrist
    b0, b1 = EL.lerp(WR, 0.16), EL.lerp(WR, 0.80)

    def brc(t, th, co):
        cuff = max(ss(0.13, 0.08, t), ss(0.85, 0.90, t))
        c = mix(ARM, ARM_L, ss(0.0, 1.0, sin(th)) * 0.5)
        return mix(c, mix(GOLD, GOLD_L, ss(0.0, 1.0, sin(th)) * 0.6), cuff)
    b.tube([b0, b0.lerp(b1, 0.5), b1], [(0.108, 0.094), (0.096, 0.084), (0.08, 0.07)], fa, brc, up=out, n=14, k=11, e=3.0,
           mat=lambda t, th: GOLDM if t < 0.12 or t > 0.87 else ARMM, capk=0.3)
    sf = plate(b, [b0 - fd * 0.17 + out * 0.11, b0.lerp(b1, 0.35) + out * 0.09, b1 + out * 0.068],
               [(0.016, 0.016), (0.085, 0.028), (0.055, 0.022)], fa, out, bend=-0.25, n=10, k=9)
    rune(b, sf, [(0.38, 0.0), (0.52, 0.03), (0.64, -0.03), (0.80, 0.0)], fa, r=0.014)
    b.tube([EL.lerp(WR, 0.84), EL.lerp(WR, 0.93)], [0.062, 0.058], fa, lambda t, th, co: mix(BELT, LIN_D, ss(0.2, -0.8, sin(th)) * 0.5),
           n=10, k=3, capk=0.3)
    # hand: palm toward the body, claws hooked forward
    sp = perp(V((0.2, 1, 0.1)), HD)
    cu = perp(V((1, -0.35, 0.2)), HD)
    b.blob(WR + HD * 0.01, HD * 0.05, 0.042 * HS, 0.034 * HS, hn, bcol, up=cu, mat=BONEM)
    b.blob(WR + HD * 0.09 * HS, HD * 0.075 * HS, 0.075 * HS, 0.03 * HS, hn, bcol, up=cu, e=2.5, mat=BONEM)
    for i, (ln, spl) in enumerate(((0.19, -0.34), (0.23, -0.11), (0.22, 0.12), (0.18, 0.36))):
        finger(b, WR + (HD * 0.15 + sp * (i - 1.5) * 0.04) * HS, HD + sp * spl + cu * 0.15, cu, ln * HS, 0.019 * HS, hn, claw=0.07 * HS)
    finger(b, WR + (HD * 0.05 - sp * 0.06) * HS, -sp * 0.7 + HD * 0.6 + cu * 0.4, cu + HD, 0.15 * HS, 0.02 * HS, hn, segs=(0.55, 0.45),
           claw=0.055 * HS)

# ------------------------------------------------------------------ tendrils
def tcol(t, th, co):
    c = mix(TEN, TEN_L, ss(0.45, 1.0, sin(th)) * 0.65)
    c = mix(c, TEN_D, ss(0.0, -0.9, sin(th)) * 0.7)
    return mix(c, TEN_L, 0.25 * ss(0.75, 1.0, t))

def tendril(b, name, pts, r0, nb, parent, s, r1=0.008):
    """A crimson tendril along pts on a chain of nb bones; returns the bone names."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    K = 12 * nb + 1
    fine = cr(pts, K)
    names = ['%s_%d%s' % (name, i + 1, sfx) for i in range(nb)]
    for i in range(nb):
        bone(names[i], fine[12 * i], fine[12 * (i + 1)], names[i - 1] if i else parent, s)
    rad = [(lambda r: (r, r * 0.85))(r0 * (1 - 0.82 * i / (K - 1)) * (1 - ss(0.90, 1.0, i / (K - 1))) + r1) for i in range(K)]
    d = (fine[-1] - fine[0]).normalized()
    b.tube(fine, rad, chain_w(names), tcol, n=10, up=Z if abs(d.z) < 0.8 else X, mat=TENM, capk=1.5)
    return names

# under the robe: (name, parent bone, path, radius); built on the left and mirrored
SKIRT_TEN = [
    ('tnf', 'hem_f', [(0.10, 0.10, 0.75), (0.22, 0.20, 0.35), (0.38, 0.34, 0.0), (0.42, 0.52, -0.32), (0.60, 0.64, -0.52), (0.80, 0.58, -0.50), (0.84, 0.46, -0.36)], 0.072),
    ('tns', 'hem.L', [(-0.06, 0.18, 0.75), (-0.04, 0.36, 0.30), (-0.12, 0.60, -0.05), (0.0, 0.82, -0.30), (-0.08, 1.04, -0.50), (-0.26, 1.16, -0.44), (-0.32, 1.08, -0.28)], 0.068),
    ('tnb', 'hem_b', [(-0.22, 0.10, 0.72), (-0.36, 0.20, 0.28), (-0.56, 0.18, -0.08), (-0.74, 0.36, -0.34), (-0.98, 0.34, -0.52), (-1.16, 0.46, -0.42), (-1.14, 0.34, -0.24)], 0.076),
]
ARM_TEN = [(-0.04, 0.60, 1.66), (-0.16, 0.84, 1.40), (-0.10, 1.02, 1.10), (-0.22, 1.20, 0.86), (-0.14, 1.40, 0.70), (-0.26, 1.54, 0.80), (-0.34, 1.50, 0.94)]

def build_tendrils(b, s):
    for name, parent, pts, r in SKIRT_TEN:
        par = parent if not parent.endswith('.L') else parent[:-2] + ('.L' if s > 0 else '.R')
        tendril(b, name, pts, r, 3, par, s)
    tendril(b, 'tna', ARM_TEN, 0.058, 2, 'uarm' + ('.L' if s > 0 else '.R'), s)

# ------------------------------------------------------------------ wings
W_R = V((-0.20, 0.13, 1.96))
WS = V((-sin(D(15)), cos(D(15)), 0.0))          # along the span: sideways, raked 15 degrees back
WU = V((-sin(D(34)), 0.0, cos(D(34))))          # up the wing: leaning 34 degrees back
WN = WS.cross(WU).normalized()                  # the membrane's front face: forward, up and a little outward
def wp(sp, h):
    return W_R + WS * sp + WU * h
W_EL = wp(0.42, 0.60)
W_WR = wp(0.95, 1.00)
FTIPS = [wp(2.95, 0.62), wp(2.62, -0.12), wp(1.95, -0.62), wp(1.12, -0.66)]
FBOW = [wp(2.10, 1.22), wp(1.95, 0.66), wp(1.55, 0.30), wp(1.10, 0.28)]
WBODY = V((-0.21, 0.15, 1.40))

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2 = 'warm' + sfx, 'wfore' + sfx
    fn = ['wf%d%s' % (i + 1, sfx) for i in range(4)]
    bone(w1, W_R, W_EL, 'chest', s); bone(w2, W_EL, W_WR, w1, s)
    for i in range(4):
        bone(fn[i], W_WR, FTIPS[i], w2, s)
    wcol = lambda t, th, co: mix(mix(WB, WB_D, 0.5), WB_L, ss(-0.2, 0.9, sin(th)) * 0.7)
    knuckle = lambda t, th: 1 + 0.32 * max(ss(0.045, 0.0, abs(t - 0.34)), ss(0.045, 0.0, abs(t - 0.66)))
    b.blob(W_R, (W_EL - W_R).normalized() * 0.10, 0.10, 0.10, 'chest', WB, n=10)
    b.tube([W_R, W_R.lerp(W_EL, 0.5) + WN * 0.02, W_EL], [0.085, 0.07, 0.064], w1, wcol, k=9, n=8, up=WN, mat=BONEM,
           mod=lambda t, th: 1 + 0.25 * ss(0.12, 0.0, min(t, 1 - t)))
    b.blob(W_EL, (W_WR - W_EL).normalized() * 0.05, 0.08, 0.08, w2, WB_L, n=8, mat=BONEM)
    b.tube([W_EL, W_EL.lerp(W_WR, 0.5) + WN * 0.015, W_WR], [0.064, 0.056, 0.06], w2, wcol, k=9, n=8, up=WN, mat=BONEM,
           mod=lambda t, th: 1 + 0.25 * ss(0.12, 0.0, min(t, 1 - t)))
    b.blob(W_WR, WS * 0.07, 0.095, 0.095, w2, WB_L, n=10, mat=BONEM)
    # the horn standing on the wrist
    b.spine(W_WR + WU * 0.02, W_WR + WU * 0.50 - WS * 0.14, 0.08, w2, c0=WB, c1=WB_D, mid=W_WR + WU * 0.28 + WS * 0.05, mat=BONEM)
    curves = []
    for i in range(4):
        fine = cr([W_WR, FBOW[i], FTIPS[i]], 41)
        curves.append(fine)
        b.tube([W_WR, FBOW[i], FTIPS[i]], [0.06 - 0.004 * i, 0.044, 0.022], fn[i], wcol, k=25, n=8, up=WN, mat=BONEM, capk=1.0,
               mod=knuckle)
        tip, dr = fine[-1], (fine[-1] - fine[-3]).normalized()
        cl = 1.0 if i == 0 else 0.7
        b.spine(tip - dr * 0.03, tip + (dr * 0.30 - WS * 0.10) * cl, 0.042 * cl, fn[i], c0=WB, c1=WB_D,
                mid=tip + (dr * 0.16 + WS * 0.01) * cl, mat=BONEM)
    inner = [W_EL, W_R, WBODY]

    def memb(A, B, sag, scallop, t0, jag):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            tt = tt * (1 - (scallop * sin(pi * u) + 0.05 * max(0.0, sin(u * pi * jag[0] + jag[1])) ** 4) * tt)
            return along(A, tt).lerp(along(B, tt), u) - WN * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.7 * abs(cos(pi * u)) ** 4)
        c = mix(c, MEMB_L, 0.35 * sin(pi * u) ** 2 * ss(0.1, 0.5, t) * ss(1.0, 0.6, t))
        c = mix(c, MEMB_E, ss(0.72, 1.0, t) * 0.85)                         # purple toward the torn edge
        return mix(c, L(0.36, 0.08, 0.13), 0.7) if face < 0 else c       # the back gets no paint: match the painted front

    def vein(P, keys, wf, r=0.0125):
        pts = [P(u, t) + WN * 0.022 for u, t in keys]
        us = [u for u, t in keys]
        def w(t, co):
            x = t * (len(us) - 1)
            i = min(int(x), len(us) - 2)
            return wf(us[i] + (us[i + 1] - us[i]) * (x - i), 0.5)
        b.tube(pts, [r, r * 0.9, r * 0.8, r * 0.6, r * 0.4][:len(pts)] if len(pts) <= 5 else [r] * len(pts), w, GLOWC, n=5,
               mat=VEINM, capk=1.0, up=WN)
    for i in range(3):
        P = memb(curves[i], curves[i + 1], 0.07, 0.17 - 0.02 * i, 0.03, (5 + i, 0.7 * i))
        wf = lambda u, t, i=i: [(fn[i], 1 - u), (fn[i + 1], u)]
        sheet(b, P, 12, 9, wf, mcol, MEMBM, th=0.02, size=(0.9, 1.7))
        vein(P, [(0.50, 0.14), (0.40, 0.30), (0.56, 0.46), (0.44, 0.62), (0.52, 0.78)], wf)
        vein(P, [(0.56, 0.46), (0.72, 0.56), (0.76, 0.70)], wf, r=0.009)
        vein(P, [(0.40, 0.30), (0.24, 0.42), (0.22, 0.55)], wf, r=0.009)

    def iw(u, t):
        a = ss(0.0, 0.25, t)
        c = ss(0.35, 0.62, t)
        return [(w2, (1 - u) * (1 - a)), (fn[3], (1 - u) * a), (w1, u * (1 - c)), ('chest', u * c)]
    P = memb(curves[3], inner, 0.04, 0.10, 0.0, (4, 1.0))
    sheet(b, P, 12, 10, iw, mcol, MEMBM, th=0.02, size=(1.0, 1.7))
    vein(P, [(0.45, 0.20), (0.36, 0.38), (0.50, 0.54), (0.40, 0.72)], iw)
    vein(P, [(0.50, 0.54), (0.66, 0.64)], iw, r=0.009)

LIFT = 0.75

def build(b):
    build_torso(b)
    build_robe(b)
    build_head(b)
    for s in (1, -1):
        build_pauldron(b, s)
        build_arm(b, s)
        build_wing(b, s)
        build_tendrils(b, s)
    b.side = 1
    # the wraith floats: everything was laid out with the belt at 1.39, the whole figure is raised here
    for v in b.bm.verts:
        v.co.z += LIFT
    for n, (h, t, p) in list(unitkit.BONES.items()):
        if n != 'root':
            unitkit.BONES[n] = (h + Z * LIFT, t + Z * LIFT, p)

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 24, 24, 1.8
TRAIL = {'tnf': 9, 'tns': 7, 'tnb': 4, 'tna': 8}
TEN_CHAINS = [('tnf', 3, 0.0), ('tns', 3, 1.3), ('tnb', 3, 2.4), ('tna', 2, 0.7)]

def drift(f):
    """Floating forward, one slow wing beat per loop: the body leans into the motion and rises on the downstroke,
    robe, tatters and tendrils trail behind with a wave running down them."""
    w = 2 * pi * (f % NF) / NF
    fk = {
        'body': (Ry(D(11 + 2.5 * sin(w - 0.3))), (0, 0, 0.10 - 0.07 * cos(w - 0.55))),
        'chest': (Ry(D(-3.0 * cos(w - 0.2))),),
        'head': (Ry(D(-9 + 2.5 * cos(w - 1.0))),),
        'jaw': (Ry(D(5 + 4 * sin(w - 0.8))),),
        'hood_tip': (Ry(D(8 * sin(w - 1.9))),),
        'hem_f': (Ry(D(12 + 6 * sin(w - 1.4))),),
        'hem_b': (Ry(D(16 + 8 * sin(w - 1.9))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['hem' + sfx] = (Ry(D(13 + 7 * sin(w - 1.6 - o))) @ Rx(s * D(4 * sin(w - 0.8))),)
        fk['warm' + sfx] = (Rx(s * D(-2 + 11 * cos(w))) @ Ry(D(4 * sin(w))),)
        fk['wfore' + sfx] = (Rx(s * D(7 * cos(w - 0.85))),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (Rx(s * D((6 + 1.5 * i) * cos(w - 1.6 - 0.12 * i))),)
        fk['uarm' + sfx] = (Rx(s * D(4 * cos(w - 0.8))) @ Ry(D(6 + 5 * sin(w - 0.9 - o))),)
        fk['farm' + sfx] = (Ry(D(-14 + 6 * sin(w - 1.5 - o))),)
        fk['hand' + sfx] = (Ry(D(8 * sin(w - 2.2 - o))),)
        for name, nb, ph in TEN_CHAINS:
            for i in range(nb):
                # hanging tentacles trail behind the drift
                base = Ry(D(TRAIL.get(name, 0))) if i == 0 else Ry(D(4))
                fk['%s_%d%s' % (name, i + 1, sfx)] = (base @ Ry(D((7 + 3 * i) * sin(w - ph - o - 0.9 * i)))
                                                      @ Rz(s * D((5 + 3 * i) * sin(w - ph - o - 0.9 * i + 1.3))),)
    return fk, planted, {}

F_WIND, F_HIT, F_HOLD, F_YANK = 6.0, 10.0, 13.5, 17.0

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def attack(f):
    """Abduct: the wraith twists back and draws its right arm up (frames 0-6), throws it forward so that a tendril
    lashes out of the sleeve (10), holds the line taut, yanks it back (13.5-17) and settles into the rest pose at 24."""
    k4 = lambda a, b_, c, d_: [(F_WIND, a, 's'), (F_HIT, b_, 'i'), (F_HOLD, c, 'o'), (F_YANK, d_, 's')]
    fk = {
        'body': (Rz(D(ac(k4(-16, 18, 16, -6), f))) @ Ry(D(ac(k4(-9, 12, 10, -7), f))),
                 (ac(k4(-0.10, 0.20, 0.18, -0.06), f), 0, ac(k4(0.06, -0.05, -0.04, 0.03), f))),
        'chest': (Rz(D(ac(k4(-10, 12, 10, -4), f))),),
        'head': (Rz(D(ac(k4(12, -14, -12, 4), f))) @ Ry(D(ac(k4(-8, 8, 6, -4), f))),),
        'jaw': (Ry(D(ac(k4(4, 24, 20, 8), f))),),
        'hood_tip': (Ry(D(ac([(F_WIND, 10, 's'), (F_HIT + 1, -20, 'i'), (15, 8, 's'), (19, -3, 's')], f))),),
        'hem_f': (Ry(D(ac([(F_WIND, -10, 's'), (F_HIT + 1, 16, 'i'), (16, -8, 's'), (20, 3, 's')], f))),),
        'hem_b': (Ry(D(ac([(F_WIND, -8, 's'), (F_HIT + 1.5, 18, 'i'), (17, -8, 's'), (21, 3, 's')], f))),),
        # negative Ry lifts the arm forward and up
        'uarm.R': (Ry(D(ac(k4(34, -86, -82, -20), f))) @ Rx(D(ac(k4(-18, 8, 8, -6), f))),),
        'farm.R': (Ry(D(ac(k4(-78, -16, -18, -66), f))),),
        'hand.R': (Ry(D(ac(k4(-20, -38, -30, 10), f))),),
        'uarm.L': (Ry(D(ac(k4(-14, 26, 22, -6), f))) @ Rx(D(ac(k4(0, 14, 12, 0), f))),),
        'farm.L': (Ry(D(ac(k4(-16, -4, -6, -14), f))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Ry(D(ac([(F_WIND, -8, 's'), (F_HIT + 1, 15, 'i'), (16, -7, 's'), (20, 3, 's')], f))),)
        fk['warm' + sfx] = (Rx(s * D(ac(k4(12, -13, -10, 7), f))) @ Ry(D(ac(k4(-6, 8, 6, -4), f))),)
        fk['wfore' + sfx] = (Rx(s * D(ac(k4(8, -10, -7, 5), f, 0.8))),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (Rx(s * D(ac(k4(6, -9, -6, 4), f, 1.4 + 0.15 * i))),)
        for name, nb, ph in TEN_CHAINS:
            if name == 'tna' and s < 0:
                continue
            for i in range(nb):
                fk['%s_%d%s' % (name, i + 1, sfx)] = (Ry(D(ac([(F_WIND, -8 - 4 * i, 's'), (F_HIT + 1, 14 + 7 * i, 'i'), (16, -8 - 3 * i, 's'),
                                                                (20, 3, 's')], f, 0.5 + 0.8 * i))),)
    # the sleeve tendril on the casting arm whips straight forward and stretches
    fk['tna_1.R'] = (Rz(D(ac(k4(-20, 62, 58, 10), f, 0.3))) @ Ry(D(ac(k4(20, -20, -16, 10), f, 0.3))),)
    fk['tna_2.R'] = (Rz(D(ac(k4(-24, 34, 30, 12), f, 0.9))) @ Ry(D(ac(k4(16, -22, -18, 10), f, 0.9))),)
    for n, lag in (('tna_1.R', 0.0), ('tna_2.R', 0.5)):
        scales[n] = 1 + ac([(F_HIT - 1.5, 0.0, 's'), (F_HIT + 0.5, 0.55, 'i'), (F_HOLD, 0.45, 's'), (F_YANK, 0.0, 'o')], f, lag)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect (scene frames: pose f + 1)
FXC = (1.0, 0.05, 0.08)
LDIR = V((1.0, 0.0, -0.62)).normalized()
LLEN = 1.95
L0, L1 = F_HIT + 0.5, F_HIT + 3.0            # the lash runs out
R0, R1 = F_HOLD + 1.5, F_YANK + 1.5          # and is hauled in
_lash = {}

def hand_pos():
    pb = bpy.data.objects['spectral_lasherRig'].pose.bones['hand.R']
    return pb.tail.copy()

def lash_path(u):
    wob = sin(pi * u) ** 0.7
    return (_lash['p0'] + LDIR * LLEN * u + Z * 0.20 * sin(2 * pi * 1.4 * u + 0.5) * wob
            + Y * 0.14 * sin(2 * pi * 1.1 * u + 2.0) * wob)

def lash_out(ax, **kw):
    def seg(fr):
        if 'p0' not in _lash:
            _lash['p0'] = hand_pos()
        u = max(0.0, min(1.0, (fr - L0) / (L1 - L0)))
        p, wd = lash_path(u), 0.035 + 0.04 * sin(pi * u) + 0.05 * ss(0.85, 1.0, u)
        return p - ax * wd, p + ax * wd
    return dict(dict(seg=seg, window=(L0, L1), reach=1.0, fade=8.5, sparks=0), **kw)

def lash_hook(f0, f1, r):
    """The tendril's end closing round its prey: a spoke swept round the far end."""
    def seg(fr):
        u = max(0.0, min(1.0, (fr - f0) / (f1 - f0)))
        a = 2 * pi * 1.25 * u + 0.6
        c = lash_path(1.0)
        return c, c + (V((0.5, 0.866, 0)) * cos(a) + Z * sin(a)) * r * (0.7 + 0.3 * sin(pi * u))
    return dict(seg=seg, window=(f0, f1), reach=0.7, fade=6.0, sparks=0.08)

def lash_in(ax, **kw):
    def seg(fr):
        u = max(0.0, min(1.0, (fr - R0) / (R1 - R0)))
        p = lash_path(1.0).lerp(hand_pos(), u) + Z * 0.10 * sin(2 * pi * 1.5 * u) * sin(pi * u)
        wd = 0.05 + 0.05 * (1 - u)
        return p - ax * wd, p + ax * wd
    return dict(dict(seg=seg, window=(R0, R1), reach=1.0, fade=5.0, sparks=0), **kw)

FX = dict(clip='Attack', color=FXC,
          trails=[lash_out(Z, sparks=0.10), lash_out(Y),
                  dict(bone='hand.R', window=(F_WIND + 2.0, F_HIT + 2.0), reach=0.9, sparks=0.05, fade=4.0),
                  lash_hook(L1 - 0.5, L1 + 2.0, 0.42),
                  lash_in(Z, sparks=0.16), lash_in(Y)])

# ------------------------------------------------------------------ Idle
IDLE_FRAMES, CAST_FRAMES = 48, 32

def idle(f):
    """Hovering on the spot, from and to the rest pose: the wraith rises and sinks with one slow wing beat, turns
    its skull to one side and back with the jaw dropping, the arms drift, the robe's hems sway and every tendril
    writhes with a wave running down it; once per loop the left hand's fingers curl up and open."""
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)
    fk = {
        'body': (Ry(D(3.0 * osc(w, 0.8))) @ Rz(D(3.0 * sin(w))), (0, 0, 0.11 * sin(w))),
        'chest': (Ry(D(-3.0 * br)),),
        'head': (Rz(D(14 * sin(w))) @ Ry(D(4 * osc(2 * w, 0.7))),),
        'jaw': (Ry(D(12 * (0.5 - 0.5 * cos(2 * w)))),),
        'hood_tip': (Ry(D(9 * osc(w, 1.9))),),
        'hem_f': (Ry(D(8 * osc(w, 1.4))),),
        'hem_b': (Ry(D(10 * osc(w, 1.9))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['hem' + sfx] = (Ry(D(8 * osc(w, 1.6 + o))) @ Rx(s * D(5 * br)),)
        fk['warm' + sfx] = (Rx(s * D(-13 * sin(w))) @ Ry(D(4 * osc(w, 0.6))),)
        fk['wfore' + sfx] = (Rx(s * D(-9 * osc(w, 0.85))),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (Rx(s * D(-(7 + 1.5 * i) * osc(w, 1.6 + 0.12 * i))),)
        fk['uarm' + sfx] = (Rx(s * D(5 * br)) @ Ry(D(6 * osc(w, 0.9 + o))),)
        fk['farm' + sfx] = (Ry(D(-12 * (0.5 - 0.5 * cos(w - o)) + 12 * (0.5 - 0.5 * cos(o)))),)
        fk['hand' + sfx] = (Ry(D(-28 * (0.5 - 0.5 * cos(2 * w))) if s > 0 else D(8 * osc(w, 2.2))),)
        for name, nb, ph in TEN_CHAINS:
            for i in range(nb):
                fk['%s_%d%s' % (name, i + 1, sfx)] = (Ry(D((10 + 5 * i) * osc(w, ph + o + 0.9 * i)))
                                                      @ Rz(s * D((8 + 5 * i) * osc(2 * w, ph + o + 0.9 * i - 1.3))),)
    return fk, planted, {}

# ------------------------------------------------------------------ Cast: Blinding Cloud (thrown with the left hand)
C_WIND, C_REL = 8.0, 11.0           # pose frames: the left hand is highest; the glob leaves it
CLOUD_AT = V((1.85, 0.35, 0.12))    # where the glob lands and the cloud spreads
GLOB_FLIGHT = 6.0
CORE_C = (1.0, 0.30, 0.22)
CLOUD_TONES = ((0.34, 0.03, 0.05), (0.45, 0.06, 0.08), (0.56, 0.13, 0.12))   # the cloud's puffs: low, middle, top

def cc(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(CAST_FRAMES, 0, 's')], f - lag)

def cast(f):
    """Blinding Cloud: the wraith rises and arches back, both wings spread high and the left arm swept up over
    its head (0-8), then pitches forward with a downbeat of the wings and hurls a glob overhand from the left hand
    (release at 11); it hangs low over the spreading cloud and drifts back into the rest pose at 32. The right
    arm, which casts the Abduct lash, stays at its side."""
    k3 = lambda a, b_, c: [(C_WIND, a, 's'), (C_REL + 1, b_, 'i'), (20, c, 's')]
    fk = {
        'body': (Ry(D(cc(k3(-11, 14, 8), f))) @ Rz(D(cc(k3(10, -8, -4), f))),
                 (cc(k3(-0.10, 0.16, 0.10), f), 0, cc(k3(0.16, -0.10, -0.05), f))),
        'chest': (Ry(D(cc(k3(-7, 8, 4), f))) @ Rz(D(cc(k3(8, -8, -4), f))),),
        'head': (Ry(D(cc(k3(-14, 12, 6), f))) @ Rz(D(cc(k3(-8, 6, 3), f))),),
        'jaw': (Ry(D(cc([(C_WIND, 6, 's'), (C_REL + 1, 30, 'i'), (20, 22, 's'), (26, 4, 's')], f))),),
        'hood_tip': (Ry(D(cc([(C_WIND, 12, 's'), (C_REL + 2, -22, 'i'), (18, 8, 's'), (24, -3, 's')], f))),),
        'hem_f': (Ry(D(cc([(C_WIND, -12, 's'), (C_REL + 2, 18, 'i'), (18, -8, 's'), (24, 3, 's')], f))),),
        'hem_b': (Ry(D(cc([(C_WIND, -10, 's'), (C_REL + 2.5, 20, 'i'), (19, -8, 's'), (25, 3, 's')], f))),),
        # negative Ry lifts the arm forward and up: over the head, then down in front
        'uarm.L': (Ry(D(cc([(C_WIND, -158, 's'), (C_REL, -100, 'i'), (C_REL + 2, -52, 'o'), (20, -44, 's'), (26, -8, 's')], f)))
                   @ Rx(D(cc(k3(16, -6, -4), f))),),
        'farm.L': (Ry(D(cc([(C_WIND, -46, 's'), (C_REL, -8, 'i'), (C_REL + 2, 10, 'o'), (20, 4, 's')], f))),),
        'hand.L': (Ry(D(cc([(C_WIND, -30, 's'), (C_REL + 1, 36, 'i'), (20, 14, 's')], f))),),
        'uarm.R': (Ry(D(cc(k3(16, -10, -6), f))) @ Rx(D(cc(k3(-12, 0, 0), f))),),
        'farm.R': (Ry(D(cc(k3(-14, -4, -4), f))),),
        'hand.R': (Ry(D(cc(k3(-10, 8, 4), f))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['hem' + sfx] = (Ry(D(cc([(C_WIND, -10, 's'), (C_REL + 2, 16, 'i'), (18, -7, 's'), (24, 3, 's')], f))),)
        fk['warm' + sfx] = (Rx(s * D(cc(k3(22, -20, -10), f))) @ Ry(D(cc(k3(-8, 10, 5), f))),)
        fk['wfore' + sfx] = (Rx(s * D(cc(k3(12, -14, -7), f, 0.8))),)
        for i in range(4):
            fk['wf%d%s' % (i + 1, sfx)] = (Rx(s * D(cc(k3(8, -12, -5), f, 1.4 + 0.15 * i))),)
        for name, nb, ph in TEN_CHAINS:
            for i in range(nb):
                fk['%s_%d%s' % (name, i + 1, sfx)] = (Ry(D(cc([(C_WIND, -10 - 5 * i, 's'), (C_REL + 2, 16 + 8 * i, 'i'), (19, -8 - 3 * i, 's'),
                                                                (25, 3, 's')], f, 0.5 + 0.8 * i)))
                                                      @ Rz(s * D(cc([(C_WIND, 10 + 4 * i, 's'), (C_REL + 2, -4, 'i'), (20, 4, 's')], f, 0.4 * i))),)
    return fk, planted, {'tna_1.R': 1.0, 'tna_2.R': 1.0}

_glob = []

def lhand():
    return bpy.data.objects['spectral_lasherRig'].pose.bones['hand.L'].tail.copy()

def glob(perp_, w_):
    """One blade of the thrown glob, flying in an arc from where the left hand is at the release to CLOUD_AT."""
    def seg(fr):
        if not _glob:
            _glob.append(lhand())
        u = max(0.0, min(1.0, (fr - (C_REL + 1)) / GLOB_FLIGHT))
        p = toss(_glob[0], CLOUD_AT, 0.35, u)
        return p + V((0, perp_[0], perp_[1])) * w_, p - V((0, perp_[0], perp_[1])) * w_
    return seg

# ------------------------------------------------------------------ effect objects of this unit's own
# The kit's effects are ribbons and sparks. An effect may carry `extra=fn`: fn(coll) adds objects of its own to the
# effect's collection (videos and strips only, never the .glb).
_build_fx = unitkit.build_fx

def _build_fx_extra(arm, spec):
    coll = _build_fx(arm, spec)
    if spec.get('extra'):
        hidden_, coll.hide_render = coll.hide_render, False
        spec['extra'](coll)
        coll.hide_render = hidden_
    return coll

unitkit.build_fx = _build_fx_extra

def _shade(name):
    """A new material with helpers: returns (node tree, new(type), link, math(op, a, b))."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree

    def math(op, a, b=0.0, clamp=False):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op; n.use_clamp = clamp
        for i, v in enumerate((a, b)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                nt.links.new(v, n.inputs[i])
        return n.outputs[0]
    return m, nt, nt.nodes.new, nt.links.new, math

def cloud_puffs(at, R, H, t0, end, tones, seed=3, wind=(0.04, 0.16)):
    """The Blinding Cloud as a heap of soft puffs: five low ones in a ring, three above them and one on top, each
    a lumpy ball that is dense where it faces the viewer and clear at its outline, so that they melt into one
    another. They burst out of the ground point `at` from scene frame t0 (higher ones a little later), billow
    (each swells and shrinks at its own pace and turns), drift with the wind and rise slowly, and thin out over
    the last frames before `end`. R, H: the cloud's radius and height; tones: colours of the three levels."""
    def make(coll):
        import random
        rng = random.Random(seed)
        me = bpy.data.meshes.new('FxPuff')
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=1.0)
        for v in bm.verts:   # lumps, so that the sun shades a puff unevenly
            p = v.co
            v.co = p * (1 + 0.10 * sin(3.1 * p.x + 1.0) * sin(2.7 * p.y + 2.0) + 0.08 * sin(4.3 * p.z + 3.1 * p.x))
        bm.to_mesh(me); bm.free()
        for poly in me.polygons:
            poly.use_smooth = True
        m, nt, new, link, math = _shade('FxPuff')
        lw = new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.5
        geo, oi, tc = new('ShaderNodeNewGeometry'), new('ShaderNodeObjectInfo'), new('ShaderNodeTexCoord')
        nz = new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 2.4; nz.inputs['Detail'].default_value = 3.0
        link(tc.outputs['Object'], nz.inputs['Vector'])
        xyz = new('ShaderNodeSeparateXYZ'); link(geo.outputs['Position'], xyz.inputs[0])
        soft = math('POWER', math('SUBTRACT', 1.0, lw.outputs[1], clamp=True), PUFF_SOFT)      # 1 facing the viewer, 0 at the outline
        wisp = math('ADD', 0.20, math('MULTIPLY', nz.outputs[0], 1.3), clamp=True)
        low = math('DIVIDE', xyz.outputs['Z'], 0.16, clamp=True)                               # no hard line where a puff meets the ground
        alpha = math('MULTIPLY', math('MULTIPLY', soft, wisp), math('MULTIPLY', low, oi.outputs['Alpha']))
        alpha = math('MULTIPLY', alpha, math('SUBTRACT', 1.0, geo.outputs['Backfacing']), clamp=True)
        df, em, add = new('ShaderNodeBsdfDiffuse'), new('ShaderNodeEmission'), new('ShaderNodeAddShader')
        link(oi.outputs['Color'], df.inputs['Color']); link(oi.outputs['Color'], em.inputs['Color'])
        em.inputs['Strength'].default_value = PUFF_GLOW
        link(df.outputs[0], add.inputs[0]); link(em.outputs[0], add.inputs[1])
        tr, mx = new('ShaderNodeBsdfTransparent'), new('ShaderNodeMixShader')
        link(alpha, mx.inputs[0]); link(tr.outputs[0], mx.inputs[1]); link(add.outputs[0], mx.inputs[2])
        link(mx.outputs[0], nt.nodes['Material Output'].inputs['Surface'])
        me.materials.append(m)
        puffs = [(R * 0.56 * rng.uniform(0.85, 1.1), 2 * pi * (i + rng.uniform(-0.3, 0.3)) / 5, H * 0.24 * rng.uniform(0.8, 1.2),
                  R * 0.50 * rng.uniform(0.85, 1.1), 0) for i in range(5)]
        puffs += [(R * 0.26 * rng.uniform(0.8, 1.2), 2 * pi * (i + rng.uniform(-0.3, 0.3)) / 3 + 0.6, H * 0.55 * rng.uniform(0.9, 1.1),
                   R * 0.42 * rng.uniform(0.9, 1.1), 1) for i in range(3)]
        puffs.append((R * 0.06, 0.0, H * 0.78, R * 0.31, 2))
        for r, a, z, size, level in puffs:
            o = bpy.data.objects.new('FxPuff', me)
            coll.objects.link(o)
            delay, ph, pace, spin = 1.1 * level + rng.uniform(0, 1.0), rng.uniform(0, 2 * pi), rng.uniform(0.55, 0.95), rng.uniform(-0.09, 0.09)
            rot = [rng.uniform(0, 2 * pi) for _ in range(3)]
            fr = t0 - 1.0
            while fr <= end + 1e-6:
                u = max(0.0, fr - t0 - delay)
                g = 1 - (1 - min(1.0, u / 5.0)) ** 2                       # bursts out, then eases
                k = size * (0.2 + 0.8 * g) * (1 + 0.02 * u) * (1 + 0.13 * sin(ph + pace * u) * g)
                out = r * (0.25 + 0.75 * g) * (1 + 0.015 * u)
                o.location = V(at) + V((cos(a) * out + wind[0] * u / 10, sin(a) * out + wind[1] * u / 10, (z - at[2]) * g + 0.014 * u * (1 + level)))
                o.scale = (k * 1.1, k * 1.1, k * (0.82 + 0.10 * sin(ph + 1.5 + pace * u)))
                o.rotation_euler = (rot[0], rot[1], rot[2] + spin * u)
                dens = max(0.0, min(1.0, u / 2.0, (end - fr) / PUFF_FADE))
                o.color = (*tones[level], dens)
                for path in ('location', 'scale', 'rotation_euler', 'color'):
                    o.keyframe_insert(path, frame=fr)
                fr += 0.5
    return make

PUFF_SOFT, PUFF_GLOW, PUFF_FADE = 1.5, 0.18, 4.0   # how fast a puff clears toward its outline; its own glow; frames of thinning out

def cast_trails():
    f0 = C_REL + 1
    t0 = f0 + GLOB_FLIGHT - 0.5
    end = CAST_FRAMES - 2.0
    out = [dict(bone='hand.L', window=(4.0, f0 + 1.5), reach=0.9, sparks=0.05, fade=4.0)]
    for a in (0.0, pi / 2):
        out.append(dict(seg=glob((cos(a), sin(a)), 0.16), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0, fade=2.4))
    out.append(dict(seg=glob((0.7, 0.7), 0.06), window=(f0, f0 + GLOB_FLIGHT), reach=1.0, sparks=0.10, fade=6.0, spark_size=1.3, color=CORE_C))
    def motes(fr):   # a point circling in the cloud; no ribbon (reach 0), only its sparks
        a = 2 * pi * fr / 2.5
        p = CLOUD_AT + V((cos(a) * 0.55, sin(a) * 0.55, 0.35 + 0.25 * sin(2.3 * a)))
        return p, p
    out.append(dict(seg=motes, window=(t0 + 1, end - 1.0), reach=0.0, sparks=0.30, fade=1.0, spark_size=1.5, color=CORE_C))
    return out

def red_bloom(path):
    """The kit's bloom limited to saturated red pixels (lash, eyes, runes, veins): the stock one also blooms the
    pale skull and the gold trim."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = a * np.clip((r - 0.80) / 0.18, 0, 1) * (np.maximum(g, bl) < 0.5 * r)
    im = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

UNIT = dict(
    slug='spectral_lasher',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/spectral_lasher_idle.png',
    describe='a floating hooded skeleton wraith without legs, in a tattered grey-violet robe with a dark red lining, a bare '
             'ribcage, gold-trimmed dark steel pauldrons, bracers and hip plates with glowing red runes, skeletal bat wings '
             'with a dark red membrane, and crimson tendrils curling out from under the robe and the sleeves',
    paint_style='tattered grey-violet cloth with a dark red lining, ivory bone, dark steel plates with pale gold trim and '
                'glowing red runes, dark grey-brown wing bones, crimson wing membranes with glowing red veins and purple torn '
                'edges, glossy crimson tendrils, glowing red eyes.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'warm', 'wfore', 'wf', 'tna'),
    legs=[],
    frame=((-0.35, 0, 2.25), 3.45),   # the figure with most of the wings; the wing tips may leave the picture
    clips={'Walk': dict(frames=NF, pose=drift, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[FX, dict(clip='Cast', color=FXC, trails=cast_trails(),
                 extra=cloud_puffs(CLOUD_AT, 0.78, 0.85, C_REL + 1 + GLOB_FLIGHT - 0.5, CAST_FRAMES + 1, CLOUD_TONES))],
)
run(UNIT, __file__)
