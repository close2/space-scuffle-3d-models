"""Repair Shuttle (repair_shuttle, Automaton Directorate). Run: ../kit/unit.sh repair_shuttle stills clip=Walk clip=Attack

An armoured tilt-fan dropship at hover height: a boxy fuselage of yellow, blue and grey plates with a grey dorsal
ridge, a blunt sensor nose with two chin guns, a tail boom with a tailplane and two canted fins, a stub wing on each
side carrying a ducted lift fan (the nacelle tilts on the wing spar, the fan turns in it), flank sponsons, four
landing skids and, low on each flank, a repair arm: yellow housing, glowing green nanite tube and a three-jaw claw.
It flies (no legs, FK only). It has no weapon: the Attack clip is its Heal ability, both arms swinging onto a point
on the ground ahead and joining two repair beams there."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, ceil, floor

YEL = L(0.86, 0.63, 0.17); YEL_D = L(0.66, 0.46, 0.12)
BLUE = L(0.27, 0.42, 0.63); BLUE_D = L(0.18, 0.29, 0.46)
STEEL = L(0.45, 0.45, 0.46); STEEL_L = L(0.58, 0.58, 0.57); STEEL_D = L(0.33, 0.33, 0.35)
GUNM = L(0.24, 0.24, 0.26); DARK = L(0.11, 0.11, 0.12); BROWN = L(0.38, 0.29, 0.22)
GREEN = L(0.25, 1.0, 0.36); GCORE = L(0.78, 1.0, 0.82); NANO = L(0.45, 1.0, 0.72)
CYAN = L(0.35, 0.88, 1.0); HOSEG = L(0.28, 0.72, 0.24)
HULL, JOINT, GLOW, CORE, LENS, HOSE = range(6)
MATS = [dict(name='Armour', rough=0.5, coat=0.15, metallic=0.45),
        dict(name='Joint', rough=0.45, coat=0.1, metallic=0.75),
        dict(name='Glow', color=GREEN, emit=1.3, rough=0.3),
        dict(name='GlowCore', color=GCORE, emit=1.5, rough=0.3),
        dict(name='Lens', color=CYAN, emit=0.9, rough=0.15),
        dict(name='Hose', color=HOSEG, emit=0.25, rough=0.5)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.86           # height of the fuselage axis: the skids hang about 1.05 above the ground
FW, FH = 0.72, 0.57  # half-width and half-height of the cabin
KY, KZ = FW / 0.56, FH / 0.46   # the cabin's dressing was laid out on a 0.56 x 0.46 hull: H() scales it
WX = 0.15           # the wing's and the nacelles' station along the hull

def P(x, y, z):
    """Hull coordinates: z is measured from the fuselage axis."""
    return V((x, y, ZC + z))

def H(x, y, z):
    """Hull coordinates of a point laid out on the slimmer 0.56 x 0.46 cabin, moved out to the real one."""
    return V((x, y * KY, ZC + z * KZ))

def dense(pts, radii, step):
    """Subdivides a polyline and its radii linearly, so vertex colours get resolution without rounding corners."""
    pts = [V(p) for p in pts]
    radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    op, orr = [pts[0]], [radii[0]]
    for i in range(len(pts) - 1):
        m = max(1, ceil((pts[i + 1] - pts[i]).length / step))
        for j in range(1, m + 1):
            op.append(pts[i].lerp(pts[i + 1], j / m))
            orr.append(radii[i].lerp(radii[i + 1], j / m))
    return op, orr

def box(b, c, ax, ln, a, h, bone_, color, up=Z, e=7, n=12, bev=0.16, mat=HULL, step=None):
    """A bevelled armour block: half-length ln along ax, half-size a across and h along `up`."""
    c, d = V(c), V(ax).normalized()
    bv = min(ln * 0.5, min(a, h) * bev * 1.5)
    k = 1 - bev
    pts = [c - d * ln, c - d * (ln - 1e-3), c - d * (ln - bv), c + d * (ln - bv), c + d * (ln - 1e-3), c + d * ln]
    rad = [(a * 0.4, h * 0.4), (a * k, h * k), (a, h), (a, h), (a * k, h * k), (a * 0.4, h * 0.4)]
    if step:
        pts, rad = dense(pts, rad, step)
    b.tube(pts, rad, bone_, color, up=up, e=e, n=n, mat=mat, capk=0.0)

def hazard(b, c, ax, ln, a, h, bone_, up=Z, period=0.085):
    """A plate of black and yellow warning bars across its length."""
    c, d = V(c), V(ax).normalized()
    col = lambda t, th, co: DARK if int(floor(((co - c).dot(d) + 10.0) / (period / 2))) % 2 else YEL
    box(b, c, d, ln, a, h, bone_, col, up=up, step=period / 4, bev=0.08)

def vent(c, d, ln, base=STEEL):
    """Colour of a hooded vent: dark at its mouth."""
    c, d = V(c), V(d).normalized()
    return lambda t, th, co: mix(base, DARK, ss(0.55, 0.8, (co - c).dot(d) / ln))

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth; one wider than the atlas would wrap.
    Cut wide charts into strips along face boundaries first (as ../flying_saucer does)."""
    limit = 0.45 * sqrt(sum(w * h for w, h, _ in self.charts))
    out = []
    for w, h, faces in self.charts:
        parts = ceil(w / limit)
        if parts <= 1:
            out.append([w, h, faces])
            continue
        groups = [[] for _ in range(parts)]
        for f in faces:
            cx = sum(lp[self.auv].uv.x for lp in f.loops) / len(f.loops)
            groups[min(parts - 1, int(cx / (w / parts)))].append(f)
        for g in groups:
            if not g:
                continue
            xs = [lp[self.auv].uv.x for f in g for lp in f.loops]
            x0 = min(xs)
            for f in g:
                for lp in f.loops:
                    u = lp[self.auv].uv
                    lp[self.auv].uv = (u.x - x0, u.y)
            out.append([max(xs) - x0, h, g])
    self.charts[:] = out
    _pack(self)
Builder.pack_atlas = pack_atlas

# ------------------------------------------------------------------ fuselage
BANDS = (1.05, 0.78, 0.36, -0.12, -0.60, -0.95, -1.30, -1.52)   # stations where the armour colour changes

def band_col(x, y, z, th):
    """Armour bands along the hull: grey nose hood over a yellow chin, yellow collar, blue, grey under the wings,
    yellow and blue down the boom; dark belly."""
    if sin(th) < -0.6:
        return mix(GUNM, DARK, 0.4)
    if x > BANDS[0]:
        c = (STEEL if x < 1.34 else mix(STEEL_D, GUNM, 0.5)) if z > -0.16 else (YEL if y > 0.14 else STEEL_D)
    elif x > BANDS[1]:
        c = YEL if z > -0.05 else BLUE
    elif x > BANDS[2]:
        c = BLUE if y > 0.2 else STEEL
    elif x > BANDS[3]:
        c = STEEL
    elif x > BANDS[4]:
        c = YEL if y > 0.2 else STEEL
    elif x > BANDS[5]:
        c = BLUE
    elif x > BANDS[6]:
        c = YEL
    elif x > BANDS[7]:
        c = BLUE
    else:
        c = STEEL
    if BANDS[4] < x < BANDS[1] and z < -0.02:
        c = STEEL_D
    return c

def cut(st, edges, eps=0.004):
    """Adds a pair of stations just before and after each edge, so a colour change there is one sharp line."""
    out = [st[0]]
    for a, b_ in zip(st, st[1:]):
        for e in sorted(edges):
            if a[0] + 2 * eps < e < b_[0] - 2 * eps:
                for x in (e - eps, e + eps):
                    u = (x - a[0]) / (b_[0] - a[0])
                    out.append(tuple(a[i] + (b_[i] - a[i]) * u for i in range(len(a))))
        out.append(b_)
    return out

def build_fuselage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    st = [(-1.86, 0.26, 0.05, 0.04), (-1.85, 0.26, 0.17, 0.12), (-1.82, 0.26, 0.21, 0.15), (-1.55, 0.23, 0.25, 0.18),
          (-0.80, 0.10, 0.38, 0.31), (-0.61, 0.02, 0.53, 0.44), (-0.50, 0.0, 0.56, 0.46), (0.80, 0.0, 0.56, 0.46),
          (1.00, -0.03, 0.52, 0.42), (1.32, -0.09, 0.43, 0.33), (1.50, -0.12, 0.37, 0.28), (1.53, -0.12, 0.33, 0.24),
          (1.54, -0.12, 0.19, 0.14), (1.543, -0.12, 0.05, 0.04)]
    def grow(x):
        u = min(1.0, max(0.0, (x + 0.80) / 0.19))        # the boom keeps its size, the cabin and nose are bulked up
        return 1 + (KY - 1) * u, 1 + (KZ - 1) * u
    st = [(x, z, a * grow(x)[0], h * grow(x)[1]) for x, z, a, h in st]
    st = cut(st, BANDS)
    pts, rad = dense([P(x, 0, z) for x, z, a, h in st], [(a, h) for x, z, a, h in st], 0.05)
    xs = [p.x for p in pts]
    b.tube(pts, rad, 'hull', lambda t, th, co: band_col(xs[round(t * (len(xs) - 1))], abs(co.y) / KY, (co.z - ZC) / KZ, th),
           up=Z, e=6, n=32, capk=0.1, mod=lambda t, th: 1 - 0.15 * max(0.0, sin(th)) * sin(2 * th) ** 2)
    # roof: a broad grey ridge in two steps with a hooded intake on top, its run-out down the boom, the nose hood
    box(b, P(0.05, 0, FH + 0.03), X, 0.66, 0.27, 0.075, 'hull', STEEL, step=0.1)
    box(b, P(0.02, 0, FH + 0.125), X, 0.40, 0.19, 0.04, 'hull', STEEL_L, step=0.1)
    c = P(0.16, 0, FH + 0.185)
    box(b, c, X, 0.17, 0.14, 0.05, 'hull', vent(c, X, 0.17))
    box(b, P(-0.25, 0, FH + 0.18), X, 0.10, 0.10, 0.03, 'hull', STEEL)
    box(b, P(0.80, 0, FH + 0.04), (1, 0, -0.12), 0.14, 0.20, 0.045, 'hull', STEEL_L)
    box(b, P(-0.90, 0, 0.44), (1, 0, -0.02), 0.25, 0.15, 0.04, 'hull', STEEL)
    box(b, P(-1.22, 0, 0.44), (1, 0, -0.05), 0.09, 0.08, 0.025, 'hull', STEEL_L)
    box(b, P(1.22, 0, 0.335), (1, 0, -0.52), 0.20, 0.33, 0.035, 'hull', mix(STEEL_D, GUNM, 0.4))
    box(b, P(1.19, 0, 0.375), (1, 0, -0.52), 0.10, 0.17, 0.025, 'hull', STEEL)
    # chin: warning plate across the nose and a dark block between the guns
    hazard(b, P(1.545, 0, -0.34), Y, 0.27, 0.012, 0.075, 'hull')
    box(b, P(1.40, 0, -0.48), X, 0.14, 0.31, 0.06, 'hull', STEEL_D)
    # booster nozzles under the root of the boom
    for s in (1, -1):
        b.side = s
        b.tube([P(-0.52, 0.20, -0.22), P(-0.78, 0.20, -0.22), P(-0.87, 0.20, -0.22)], [0.12, 0.145, 0.115], 'hull',
               lambda t, th, co: mix(GUNM, DARK, ss(0.6, 0.95, t)), n=14, mat=JOINT, capk=0.0)
    b.side = 1

SPY, SPZ = FW + 0.05, -0.20       # axis of the sponsons

def build_flank(b, s):
    """One side of the hull's dressing: plates, vents, sensor pod and lenses, sponson."""
    b.side = s
    # roof armour: shingled plates beside the ridge (each one's rear edge lies on the next), a hooded vent on
    # them, and heavier plates on the chamfered shoulder
    for x, col in ((0.72, STEEL_L), (0.36, YEL), (0.0, BLUE), (-0.36, STEEL)):
        box(b, P(x, 0.43, FH + 0.04), (1, 0, -0.15), 0.215, 0.20, 0.048, 'hull', col, bev=0.1)
    c = P(0.30, 0.37, FH + 0.10)
    box(b, c, X, 0.12, 0.075, 0.04, 'hull', vent(c, X, 0.12))
    for x, ln, col in ((0.62, 0.25, BLUE_D), (0.12, 0.22, YEL), (-0.34, 0.20, BLUE)):
        box(b, P(x, 0.585, 0.475), X, ln, 0.16, 0.05, 'hull', col, up=(0, 0.62, 0.78), bev=0.1)
    c, d = H(0.66, 0.45, 0.385), V((1, 0.45, -0.1))
    box(b, c, d, 0.11, 0.095, 0.06, 'hull', vent(c, d, 0.11), up=(-0.1, 0.6, 1))
    box(b, H(1.15, 0.48, -0.14), (1, -0.28, 0), 0.14, 0.02, 0.10, 'hull', BLUE)
    box(b, H(0.92, 0.545, 0.14), X, 0.11, 0.02, 0.11, 'hull', YEL_D)
    # bullet sensor pod and the lenses under it
    b.tube([H(1.00, 0.50, 0.03), H(1.36, 0.45, -0.01), H(1.47, 0.432, -0.025), H(1.52, 0.425, -0.03)],
           [0.088, 0.082, 0.05, 0.014], 'hull', lambda t, th, co: mix(STEEL_D, STEEL_L, ss(0.5, 1.0, t)), n=12, mat=JOINT)
    for c, nrm, r in ((H(1.495, 0.325, -0.115), (0.75, 0.65, 0.0), 0.088), (H(1.548, 0.17, -0.165), (1, 0.1, 0), 0.05),
                      (H(1.535, 0.265, -0.205), (0.9, 0.4, 0), 0.048)):
        b.spot(c, nrm, r, 'hull', color=CYAN, ring=DARK, mat=LENS)
    # sponson: grey box with a door panel, a brown frame round the arm's mount and a yellow top
    def spon_col(t, th, co):
        x, z = co.x, co.z - ZC - SPZ
        if z > 0.25:
            return YEL
        if abs(co.y) < SPY + 0.115:
            return STEEL_D
        if 0.27 < x < 0.60 and z < 0.12:
            return BROWN
        if -0.46 < x < 0.12 and abs(z) < 0.2:
            return STEEL_D
        return STEEL
    st = [(-0.60, 0.4), (-0.595, 0.85), (-0.56, 1.0), (0.84, 1.0), (0.875, 0.85), (0.88, 0.4)]
    pts, rad = dense([P(x, SPY, SPZ) for x, k in st], [(0.17 * k, 0.33 * k) for x, k in st], 0.04)
    b.tube(pts, rad, 'hull', spon_col, up=Z, e=6, n=16, capk=0.0)
    hazard(b, P(0.72, SPY + 0.173, SPZ + 0.05), X, 0.12, 0.012, 0.17, 'hull', period=0.11)
    box(b, P(-0.12, SPY + 0.17, SPZ), X, 0.20, 0.012, 0.19, 'hull', GUNM)
    # slatted side vent in a brown frame
    c = P(-0.46, SPY + 0.172, SPZ)
    box(b, c, X, 0.10, 0.02, 0.17, 'hull', BROWN)
    box(b, c + Y * 0.012, X, 0.07, 0.02, 0.135, 'hull', lambda t, th, co: DARK if int(floor((co.z + 10) / 0.03)) % 2 else STEEL_D, step=0.02)
    b.side = 1

# ------------------------------------------------------------------ wings and fans
WY = 0.24                        # the wings start this much further out than on the slim hull
NS = 1.17                        # scale of the nacelle and its fan
NC = P(WX, 1.57 + WY, 0.29)      # centre of the left nacelle
NPIV = P(WX, 1.08 + WY, 0.34)    # the spar it tilts on
NBLADES = 12
FAN_Z = 0.32

def wing_col(t, th, co):
    x, y = co.x - WX, abs(co.y) - WY
    if sin(th) < -0.5:
        return STEEL_D
    if 0.70 < y < 1.0 and cos(th) > 0.6 and abs(sin(th)) < 0.6:
        return DARK if int(floor(y / 0.04)) % 2 else YEL
    if y < 0.60:
        return BLUE if x > -0.05 else STEEL
    return YEL if x > -0.2 else YEL_D

def nac_col(t, th, co):
    z = (co.z - NC.z) / NS
    if z < -0.43:
        return mix(GUNM, DARK, 0.5 * (sin(th * 9) > 0))
    if z > 0.38:
        return STEEL
    if z < -0.14:
        return BLUE if sin(th * 2 + 0.6) > -0.3 else STEEL_D
    return YEL if sin(th * 3 + 0.4) > -0.55 else STEEL

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    nac, fan = 'nac' + sfx, 'fan' + sfx
    W = lambda y, z=0.34: P(WX, y + WY, z)
    N = lambda x=0.0, y=0.0, z=0.0: NC + V((x, y, z)) * NS
    R = lambda *r: [x * NS for x in r]
    F = N(z=FAN_Z)
    bone(nac, NPIV, NPIV + Y * 0.3, 'hull', s)
    bone(fan, F, F + Z * 0.22, nac, s)
    pts, rad = dense([W(0.34), W(0.62), W(1.02), W(1.03)], [(0.50, 0.10), (0.42, 0.10), (0.34, 0.09), (0.20, 0.05)], 0.02)
    b.tube(pts, rad, 'hull', wing_col, up=Z, e=6, n=16, capk=0.0)
    box(b, W(0.50, 0.46) + X * 0.13, Y, 0.09, 0.15, 0.02, 'hull', BLUE_D)
    # spar and its collar
    b.tube([W(1.0), W(1.20)], [0.15, 0.15], 'hull', STEEL_D, n=14, mat=JOINT, capk=0.0)
    b.tube([W(1.035), W(1.05), W(1.09), W(1.105)], [0.165, 0.20, 0.20, 0.165], 'hull', GUNM, n=14, mat=JOINT, capk=0.0)
    # nacelle shell, intake and exhaust
    prof = [(-0.60, 0.22), (-0.575, 0.27), (-0.45, 0.30), (-0.41, 0.357), (-0.33, 0.405), (0.24, 0.42), (0.36, 0.405),
            (0.44, 0.366), (0.46, 0.336)]
    prof = cut(prof, (-0.43, -0.14, 0.38))
    pts, rad = dense([N(z=z) for z, r in prof], [r * NS for z, r in prof], 0.05)
    b.tube(pts, rad, nac, nac_col, n=28, up=X, capk=0.0, caps=(True, False))
    b.tube([N(z=0.46), N(z=0.44), N(z=0.36), N(z=0.30)], R(0.336, 0.313, 0.308, 0.306), nac,
           lambda t, th, co: mix(STEEL_D, DARK, ss(0.0, 0.5, t)), n=28, up=X, mat=JOINT, capk=0.0, caps=(False, True))
    box(b, N(y=0.42), Z, 0.23 * NS, 0.115 * NS, 0.028 * NS, nac, BLUE, up=Y)
    box(b, N(y=0.445, z=-0.06), Z, 0.09 * NS, 0.055 * NS, 0.02 * NS, nac, STEEL_L, up=Y)
    box(b, N(x=0.415, z=0.05), Z, 0.19 * NS, 0.022 * NS, 0.10 * NS, nac, YEL_D, up=Y)
    box(b, N(x=-0.415, z=0.05), Z, 0.19 * NS, 0.022 * NS, 0.10 * NS, nac, STEEL, up=Y)
    # fan: hub, cone spinner and blades
    b.tube([F - Z * 0.01 * NS, F + Z * 0.06 * NS, F + Z * 0.16 * NS, F + Z * 0.25 * NS, F + Z * 0.29 * NS],
           R(0.14, 0.13, 0.092, 0.042, 0.009), fan, lambda t, th, co: mix(STEEL_D, STEEL_L, ss(0.2, 1.0, t)), n=14, up=X,
           mat=JOINT, capk=0.3)
    for i in range(NBLADES):
        a = 2 * pi * i / NBLADES
        r, tn = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0))
        b.tube([F + (r * 0.10 + Z * 0.04) * NS, F + (r * 0.30 + Z * 0.04) * NS], [(0.038 * NS, 0.007), (0.06 * NS, 0.007)], fan,
               mix(STEEL_D, STEEL_L, 0.7 * (i % 2)), n=6, up=Z * 0.86 + tn * 0.5, mat=JOINT, capk=0.0, e=2.5)
    b.side = 1

# ------------------------------------------------------------------ tail
FIN_TIP = P(-1.58, 0.78, 0.26)
FIN_U = V((0, sin(radians(22)), cos(radians(22))))

def build_tail(b, s):
    b.side = s
    fin = 'fin' + ('.L' if s > 0 else '.R')
    bone(fin, FIN_TIP, FIN_TIP + FIN_U * 0.4, 'hull', s)
    pts, rad = dense([P(-1.58, 0.12, 0.26), FIN_TIP + Y * 0.02], [(0.27, 0.045), (0.20, 0.04)], 0.08)
    b.tube(pts, rad, 'hull', lambda t, th, co: STEEL if t < 0.45 else (BLUE if t < 0.7 else STEEL_D), up=Z, e=5, n=12, capk=0.1)
    st = [(-0.26, 0.10), (-0.24, 0.16), (-0.02, 0.24), (0.34, 0.21), (0.64, 0.16), (0.71, 0.13), (0.72, 0.06)]
    pts, rad = dense([FIN_TIP + FIN_U * u - X * (0.34 * u) for u, ch in st], [(0.04, ch) for u, ch in st], 0.06)

    def fin_col(t, th, co):
        u = (co - FIN_TIP).dot(FIN_U)
        fwd = co.x - (FIN_TIP.x - 0.34 * u)
        if u < -0.06 or u > 0.61:
            return STEEL
        return STEEL_D if fwd > 0.10 else YEL
    b.tube(pts, rad, fin, fin_col, up=X, e=5, n=12, capk=0.1)
    b.blob(FIN_TIP, X * 0.23, 0.07, 0.07, 'hull', GUNM, n=10, mat=JOINT)
    b.side = 1

# ------------------------------------------------------------------ skids, guns
SKIDS = (('skidF', 0.50), ('skidB', -0.36))

def build_skid(b, s, name, x):
    b.side = s
    name += '.L' if s > 0 else '.R'
    hip, knee = H(x, 0.34, -0.44), H(x + 0.04, 0.46, -0.78)
    bone(name, hip, knee, 'hull', s)
    b.blob(hip, X * 0.09, 0.07, 0.07, 'hull', GUNM, n=10, mat=JOINT)
    b.tube([hip, knee], [(0.045, 0.055), (0.038, 0.046)], name, STEEL_D, e=4, n=8, mat=JOINT, up=X)
    b.tube([hip + X * 0.14 + Z * 0.0, knee + X * 0.03 + Z * 0.07], [0.019, 0.019], name, STEEL_L, n=6, mat=JOINT)
    b.blob(knee, Y * 0.065, 0.05, 0.05, name, GUNM, n=8, k=6, mat=JOINT)
    b.tube([knee + V((-0.22, 0, -0.04)), knee + V((-0.15, 0, -0.045)), knee + V((0.14, 0, -0.045)), knee + V((0.24, 0, 0.0)),
            knee + V((0.27, 0, 0.03))], [(0.055, 0.02), (0.07, 0.024), (0.07, 0.024), (0.065, 0.022), (0.045, 0.016)], name,
           mix(GUNM, DARK, 0.3), e=5, n=10, mat=JOINT, up=Z, capk=0.3)
    b.side = 1

def build_gun(b, s):
    b.side = s
    gn = 'gun' + ('.L' if s > 0 else '.R')
    g = H(1.36, 0.30, -0.40)
    bone(gn, g, g + X * 0.4, 'hull', s)
    box(b, g - X * 0.02, X, 0.13, 0.07, 0.065, 'hull', GUNM, mat=JOINT)
    b.tube([g + X * 0.08, g + X * 0.22, g + X * 0.24], [0.058, 0.058, 0.04], gn, STEEL_D, n=10, mat=JOINT, capk=0.0)
    b.tube([g + X * 0.22, g + X * 0.54], [0.036, 0.034], gn, GUNM, n=8, mat=JOINT)
    b.tube([g + X * 0.43, g + X * 0.445, g + X * 0.54, g + X * 0.555], [0.036, 0.052, 0.052, 0.036], gn,
           lambda t, th, co: mix(STEEL_D, DARK, 0.6 * (sin(t * pi * 5) ** 2 > 0.5)), n=10, mat=JOINT, capk=0.1)
    b.blob(g + X * 0.555, X * 0.012, 0.022, 0.022, gn, DARK, n=6, k=4, mat=JOINT)
    b.side = 1

# ------------------------------------------------------------------ repair arms
AP = P(0.50, SPY + 0.31, -0.40)       # shoulder of the left arm; the arm lies along +X through it
AS = 1.62                        # scale of the arm's parts
TIPD = 0.74 * AS                 # the beam leaves this far along the arm
EXT = 0.09                       # how far the emitter telescopes out
NJAW = 3

def jaw_dir(i, s=1):
    a = radians(90 + 120 * i)
    return V((0, cos(a) * s, sin(a)))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    arm, emit, glow = 'arm' + sfx, 'emit' + sfx, 'glow' + sfx
    A = lambda x, y=0.0, z=0.0: AP + V((x, y, z)) * AS
    R = lambda *r: [x * AS for x in r]
    bone(arm, AP, A(0.38), 'hull', s)
    bone(emit, A(0.40), A(0.62), arm, s)
    bone(glow, A(0.41), A(0.60), emit, s)
    # mark for the game: where the repair beam leaves the emitter, and its direction
    bone('fx_muzzle' + sfx, A(0.74), A(0.74) + X * 0.1, emit, s)
    # mount on the sponson, with the hose from the hull to the housing
    box(b, P(AP.x, SPY + 0.185, AP.z - ZC + 0.02), Y, 0.03, 0.19, 0.17, 'hull', BROWN)
    b.tube([P(AP.x, SPY + 0.14, AP.z - ZC), AP], [0.115, 0.10], 'hull', GUNM, n=10, mat=JOINT, capk=0.0)
    b.tube([P(0.30, SPY + 0.16, 0.0), P(0.30, SPY + 0.40, 0.10), P(0.44, SPY + 0.47, -0.08), A(0.07, 0.03, 0.10)], [0.05] * 4, 'hull', HOSEG,
           n=8, k=12, mat=HOSE)
    box(b, P(0.30, SPY + 0.18, 0.0), Y, 0.03, 0.08, 0.08, 'hull', STEEL_D, mat=JOINT)
    # housing: ball joint, yellow box with a grey cap, collar
    b.blob(AP, X * 0.10 * AS, 0.10 * AS, 0.10 * AS, arm, STEEL_D, n=12, mat=JOINT)
    box(b, A(0.20), X, 0.15 * AS, 0.105 * AS, 0.10 * AS, arm, lambda t, th, co: YEL if co.x - AP.x < 0.27 * AS else YEL_D, step=0.06)
    box(b, A(0.17, 0, 0.10), X, 0.07 * AS, 0.06 * AS, 0.02 * AS, arm, STEEL)
    b.tube([A(0.10, 0.0, 0.10), A(0.14, 0.05, 0.19), A(0.26, 0.05, 0.20), A(0.33, 0.0, 0.10)],
           [0.028 * AS] * 4, arm, HOSEG, n=8, k=9, mat=HOSE)
    b.tube([A(0.33), A(0.35), A(0.42), A(0.44)], R(0.06, 0.08, 0.08, 0.065), arm, STEEL_D, n=12, mat=JOINT, capk=0.0)
    # emitter: glowing tube between two rings, claw base, bright core between the jaws
    b.tube([A(0.41), A(0.62)], R(0.05, 0.05), glow, GREEN, n=12, mat=GLOW, capk=0.0)
    for x0 in (0.47, 0.545):
        b.tube([A(x0), A(x0 + 0.008), A(x0 + 0.03), A(x0 + 0.038)], R(0.05, 0.064, 0.064, 0.05), emit,
               STEEL, n=12, mat=JOINT, capk=0.0)
    b.tube([A(0.60), A(0.615), A(0.655), A(0.67)], R(0.055, 0.074, 0.074, 0.05), emit, STEEL_D, n=12, mat=JOINT, capk=0.0)
    b.blob(A(0.685), X * 0.04 * AS, 0.036 * AS, 0.036 * AS, glow, GCORE, n=10, k=6, mat=CORE)
    for i in range(NJAW):
        q = jaw_dir(i)
        jn = 'jaw%d%s' % (i, sfx)
        base = A(0.645) + q * 0.05 * AS
        bone(jn, base, base + (X * 0.09 + q * 0.03) * AS, emit, s)
        b.tube([base, A(0.72) + q * 0.082 * AS, A(0.79) + q * 0.07 * AS, A(0.835) + q * 0.035 * AS],
               [(0.024 * AS, 0.016 * AS), (0.026 * AS, 0.017 * AS), (0.022 * AS, 0.014 * AS), (0.012 * AS, 0.009 * AS)], jn,
               lambda t, th, co: mix(STEEL, STEEL_L, ss(0.5, 1.0, t)), up=q, e=3, n=8, mat=JOINT, capk=0.4)
    b.side = 1

def build(b):
    build_fuselage(b)
    for s in (1, -1):
        build_flank(b, s)
        build_wing(b, s)
        build_tail(b, s)
        for name, x in SKIDS:
            build_skid(b, s, name, x)
        build_gun(b, s)
        build_arm(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
HH = V((0, 0, ZC))
I4 = Matrix.Identity(4)
SIDES = ((1, '.L'), (-1, '.R'))

def about(Rp, R):
    """World rotation that turns a child by R in the tilted frame Rp of its parent."""
    return Rp @ R @ Rp.inverted()

def axis_rot(a, ax):
    return Matrix.Rotation(a, 4, V(ax).normalized())

def common(fk, Rh, tilt, spin, Rarm, jaw, skid, fin):
    """The parts both clips move the same way. tilt/spin/jaw/skid/fin: fn(side) -> radians; Rarm: {side: the
    arm's world rotation}."""
    for s, sfx in SIDES:
        Rn = Rh @ Ry(tilt(s))
        fk['nac' + sfx] = (about(Rh, Ry(tilt(s))),)
        fk['fan' + sfx] = (about(Rn, Rz(s * spin)),)
        for i in range(NJAW):
            q = jaw_dir(i, s)
            fk['jaw%d%s' % (i, sfx)] = (about(Rarm[s], axis_rot(jaw(s), X.cross(q))),)
        for name, x in SKIDS:
            fk[name + sfx] = (about(Rh, Ry(skid(s, x))),)
        fk['fin' + sfx] = (about(Rh, axis_rot(fin(s), V((0, FIN_U.y * s, FIN_U.z)))),)

def walk(f):
    """Forward flight: nose down, a slow bob and roll, the nacelles tilted forward and nodding against each other,
    fans turning 10 degrees a frame (sixteen blade steps per loop), skids trailing, fins working, the arms swaying under the hull."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(1.8) * sin(w + 0.6)) @ Ry(d(6.5 + 1.4 * cos(w + 0.3)))
    fk = {'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.07 * sin(w)))}
    Rarm, scales = {}, {}
    for s, sfx in SIDES:
        sway = d(-2.0 + 3.0 * sin(w - 1.3 + 0.5 * s))
        Rarm[s] = Rh @ Ry(sway)
        fk['arm' + sfx] = (about(Rh, Ry(sway)),)
        fk['gun' + sfx] = (about(Rh, Ry(d(1.5) * sin(2 * w + s))),)
        scales['glow' + sfx] = 0.90 + 0.08 * sin(2 * w + 0.8 * s)
    common(fk, Rh,
           tilt=lambda s: d(11.0 + 3.0 * sin(w + 0.9) + 1.5 * s * sin(w + 0.6)),
           spin=radians(10.0) * f, Rarm=Rarm,
           jaw=lambda s: d(4.0 + 3.0 * sin(2 * w + s)),
           skid=lambda s, x: d(9.0 + 2.5 * sin(w - 0.6 - x)),
           fin=lambda s: d(5.0) * sin(w + 0.6) + d(1.5) * s * sin(2 * w))
    return fk, planted, scales

IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: a slow bob with yaw, roll and a little pitch, the nacelles
    tilting against each other to hold the spot, fans turning one whole turn, skids and fins trimming, the repair
    arms swaying in turn and each snapping its claws once (left 12-22, right 26-36), the green tubes pulsing."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    Rh = Rz(d(6.0) * sin(w)) @ Rx(d(6.0) * osc(w, 0.7)) @ Ry(d(3.5) * osc(w, 1.7))
    fk = {'hull': (Rh, (0, 0, 0.16 * sin(w)))}
    snap = {1: curve([(0, 0, 's'), (12, 0, 's'), (16, 1, 's'), (19, 1, 's'), (22, 0, 'i'), (IDLE_FRAMES, 0, 's')], f),
            -1: curve([(0, 0, 's'), (26, 0, 's'), (30, 1, 's'), (33, 1, 's'), (36, 0, 'i'), (IDLE_FRAMES, 0, 's')], f)}
    Rarm, scales = {}, {}
    for s, sfx in SIDES:
        sway = d(8.0) * osc(w, 1.3 + 0.9 * s) - d(10.0) * snap[s]
        Rarm[s] = Rh @ Ry(sway)
        fk['arm' + sfx] = (about(Rh, Ry(sway)),)
        fk['emit' + sfx] = (I4, (0, 0, 0))
        fk['gun' + sfx] = (about(Rh, Ry(d(3.0) * osc(2 * w, 1.0 + s))),)
        scales['glow' + sfx] = 0.90 - 0.24 * (0.5 - 0.5 * cos(3 * w))
    common(fk, Rh,
           tilt=lambda s: d(7.0 * s * sin(w) + 4.0 * osc(w, 1.1)),
           spin=2 * pi * f / IDLE_FRAMES, Rarm=Rarm,
           jaw=lambda s: d(4.0 + 22.0 * snap[s]),
           skid=lambda s, x: d(6.0) * osc(w, 0.9 + x),
           fin=lambda s: d(7.0) * s * sin(w) + d(3.0) * osc(2 * w, 0.6))
    return fk, planted, scales

F_ON, F_OFF = 7, 19              # the beams are on between these pose frames (half a second)
GT = V((2.75, 0.0, 0.04))        # the point on the ground they heal

def heal_state(f):
    """Heal pose at frame f: hull rotation and offset, per side the arm's world rotation and the beam's start,
    then the curves beam on, emitter extension, aim and dip."""
    d = radians
    aim = curve([(0, 0, 's'), (2, -0.10, 's'), (6.5, 1, 's'), (19.5, 1, 's'), (22.5, -0.04, 's'), (ATTACK_FRAMES, 0, 's')], f)
    dip = curve([(0, 0, 's'), (2, -0.2, 's'), (7, 1, 's'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    on = curve([(F_ON - 0.5, 0, 's'), (F_ON + 0.5, 1, 's'), (F_OFF - 0.5, 1, 's'), (F_OFF + 0.5, 0, 's')], f)
    ext = curve([(0, 0, 's'), (3, 0, 's'), (6.5, 1, 's'), (19.5, 1, 's'), (23, 0, 's')], f)
    Rh = Ry(d(5.0 * dip + 0.4 * on * sin(f * 2.4))) @ Rx(d(0.6) * on * sin(f * 1.7))
    off = V((-0.05 * dip, 0, -0.07 * max(dip, 0.0) + 0.01 * on * sin(f * 3.1)))
    arms = {}
    for s, _ in SIDES:
        A = HH + off + Rh.to_3x3() @ (V((AP.x, AP.y * s, AP.z)) - HH)
        v = GT - A
        Ra = Rz(atan2(v.y, v.x) * aim) @ Ry(atan2(-v.z, hypot(v.x, v.y)) * aim)
        arms[s] = (Ra, A + Ra.to_3x3() @ V((TIPD + EXT * ext, 0, 0)))
    return Rh, off, arms, on, ext, aim, dip

def attack(f):
    """Heal: the arms lift a little (0-2), then swing down and inward onto the ground ahead while the nose dips,
    the emitters telescope out and the claws open (2-6.5); the two repair beams burn from 7 to 19 with the green
    tubes swollen and the hull trembling; claws close, arms fold back, the hull levels into the rest pose at 24
    (the fans have turned eight blade steps, which looks the same)."""
    d = radians
    Rh, off, arms, on, ext, aim, dip = heal_state(f)
    fk = {'hull': (Rh, off)}
    scales = {}
    for s, sfx in SIDES:
        Ra = arms[s][0]
        fk['arm' + sfx] = (Ra @ Rh.inverted(),)
        fk['emit' + sfx] = (I4, Ra.to_3x3() @ V((EXT * ext, 0, 0)))
        fk['gun' + sfx] = (about(Rh, Ry(d(-3.0) * max(dip, 0.0))),)
        scales['glow' + sfx] = 0.90 - 0.22 * ext - 0.06 * on * sin(f * 2.9 + s)
    common(fk, Rh,
           tilt=lambda s: d(-6.0 * dip + 0.8 * on * sin(f * 2.0 + s)),
           spin=radians(10.0) * f, Rarm={s: arms[s][0] for s, _ in SIDES},
           jaw=lambda s: d(4.0 + 24.0 * ext + 2.0 * on * sin(f * 3.3 + s)),
           skid=lambda s, x: d(-5.0 * dip),
           fin=lambda s: d(-4.0) * s * max(dip, 0.0))
    return fk, planted, scales

def fx_trails():
    """Per arm: a glow that builds between the open jaws and a beam (two twisting green sheaths and a pale core,
    ribbons wound round the line from the claw to the ground). Where the beams meet: a spinning flare and nanite
    sparks that rise in a spiral. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def frame(f, s):
        M = heal_state(f - 1)[2][s][1]
        ax = (GT - M).normalized()
        p = ax.cross(Z).normalized()
        return M, ax, p, ax.cross(p)

    def flash(s, R, ph):
        def seg(f):
            M, ax, p, q = frame(f, s)
            a = 2 * pi * f / 3.0 + ph
            grow = min(1.0, max(0.10, (f - 4.0) / (on - 4.0)))
            return M, M + ax * 0.2 * R + (p * cos(a) + q * sin(a)) * R * grow
        return seg

    def helix(s, R, ph, flip):
        def seg(f):
            M, ax, p, q = frame(f, s)
            a = pi * f + ph            # half a turn per frame
            o = (p * cos(a) + q * sin(a)) * R
            return (GT + o * 0.8, M + o) if flip else (M + o, GT + o * 0.8)
        return seg
    for s, _ in SIDES:
        out.append(dict(seg=flash(s, 0.17, 0.0), window=(5.0, off + 1.5), reach=1.0, fade=3.0, sparks=0.3, spark_size=0.8))
        out.append(dict(seg=flash(s, 0.09, 1.3), window=(5.0, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=GCORE))
        out.append(dict(seg=helix(s, 0.07, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(s, 0.07, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(s, 0.03, 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=GCORE))

    def flare(R, ph, up):
        def seg(f):
            a = 2 * pi * f / 1.25 + ph
            return GT, GT + V((cos(a) * R, sin(a) * R, up * R + 0.02))
        return seg
    out.append(dict(seg=flare(0.40, 0.0, 0.25), window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.2, spark_size=1.3))
    out.append(dict(seg=flare(0.20, 2.0, 0.9), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=GCORE))

    def swirl(ph):
        """Nanites: a thin strand circling the target and climbing while the beams burn."""
        def seg(f):
            u = min(1.0, max(0.0, (f - on) / (off - on)))
            a = 2 * pi * f / 4.0 + ph
            r = 0.34 - 0.10 * u
            c = GT + V((cos(a) * r, sin(a) * r, 0.08 + 0.75 * u))
            return c - Z * 0.10, c
        return seg
    for ph in (0.0, 2.1, 4.2):
        out.append(dict(seg=swirl(ph), window=(on, off + 1.0), reach=1.0, fade=2.5, sparks=0.07, spark_size=1.2, color=NANO))
    return out

def green_bloom(path):
    """The kit's bloom, limited to very bright saturated green pixels (the beams, their flares and the nanite
    tubes): the stock one also blooms the sun's highlights on the yellow and pale grey armour and the cyan lenses."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.80) / 0.2, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.10) / 0.15, 0, 1)
    bright = bright * ((a[:, :, 1:2] > a[:, :, 0:1] * 1.12) & (a[:, :, 1:2] > a[:, :, 2:3] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

UNIT = dict(
    slug='repair_shuttle',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/repair_shuttle_idle.png',
    describe='an armoured tilt-rotor repair dropship: a boxy fuselage of yellow, blue and grey riveted armour plates, a ducted turbine engine pod on each stubby shoulder wing, a tail boom with two canted fins, landing skids, two nose guns, and a repair arm with a glowing green nanite emitter on each side',
    paint_style='weathered painted armour plates in mustard yellow, steel blue and grey gunmetal with rivets, chipped edges, panel lines and black-yellow hazard stripes, dark turbine intakes with fan blades, cyan sensor lenses on the nose, glowing green repair emitters and green hoses.',
    build=build,
    frame=((0.05, 0.0, ZC - 0.12), 3.1),   # the cameras show the hull and pods large; the kit would frame the whole span
    materials=MATS,
    legs=[],
    limb_bones=('nac', 'fan', 'arm', 'emit', 'glow', 'jaw'),
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=GREEN, trails=fx_trails()),
)
run(UNIT, __file__)
