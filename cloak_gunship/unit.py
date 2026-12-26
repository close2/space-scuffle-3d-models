"""Cloak Gunship (cloak_gunship, Automaton Directorate). Run: ../kit/unit.sh cloak_gunship stills clip=Walk clip=Attack

A low-altitude VTOL attack aircraft, modelled at its hover height: a boxy armoured fuselage tapering into a nose
with a faceted dark canopy and a cyan nose lamp, a raised dorsal deck with a hatch and two shoulder scoops, short
swept wings carrying one big engine nacelle each (yellow intake collar with glowing louvres in front, a round
nozzle with a cyan flame behind), a hexagonal seven-tube rocket pod on a pylon under each outer wing, and a
slim tail boom with yellow bands, a V of two fins and two stabilisers. It flies: no legs, everything is FK."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
from math import ceil, floor, tan

GUN = L(0.40, 0.41, 0.43); GUN_L = L(0.50, 0.51, 0.53); GUN_D = L(0.25, 0.26, 0.28); DARK = L(0.09, 0.09, 0.10)
BLUE = L(0.27, 0.38, 0.55); BLUE_D = L(0.19, 0.27, 0.40)
YEL = L(0.88, 0.66, 0.20); YEL_D = L(0.66, 0.46, 0.12)
GLASS = L(0.15, 0.25, 0.32); GLASS_L = L(0.30, 0.44, 0.52)
OLIVE = L(0.30, 0.32, 0.25); OLIVE_D = L(0.18, 0.19, 0.15)
CYAN = L(0.36, 0.80, 0.90); CCORE = L(0.74, 0.95, 0.97)
ARMOUR, DARKM, GLASSM, GLOW, CORE = range(5)
MATS = [dict(name='Armour', rough=0.45, coat=0.2, metallic=0.45),
        dict(name='Dark', rough=0.55, coat=0.1, metallic=0.6),
        dict(name='Glass', rough=0.12, coat=1.0, metallic=0.3),
        dict(name='Glow', color=CYAN, emit=1.15, rough=0.3),
        dict(name='GlowCore', color=CCORE, emit=1.7, rough=0.3)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.9            # height of the fuselage axis: the rocket pods hover about 1.3 above the ground

def P(x, y, z):
    """World point from fuselage coordinates (z above the fuselage axis)."""
    return V((x, y, ZC + z))

_pack = Builder.pack_atlas
def pack_atlas(self):
    """The kit packs one rectangle per tube, as wide as the tube's girth; a chart wider than the atlas would wrap.
    Cut such charts into strips along face boundaries first (copied from flying_saucer)."""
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

# ------------------------------------------------------------------ helpers
def dense(pts, radii, step=0.07):
    """Subdivides a polyline linearly (the profile keeps its creases) so that colour patterns have vertices."""
    Pp = [V(p) for p in pts]
    R = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    op, orr = [Pp[0]], [R[0]]
    for i in range(1, len(Pp)):
        n = max(1, ceil((Pp[i] - Pp[i - 1]).length / step))
        for j in range(1, n + 1):
            op.append(Pp[i - 1].lerp(Pp[i], j / n)); orr.append(R[i - 1].lerp(R[i], j / n))
    return op, orr

def flat(b, k=1):
    """Flat-shades the last k tubes (facets: canopy panes, hexagonal pods)."""
    for ch in b.charts[-k:]:
        for f in ch[2]:
            f.smooth = False

def cham(n, j0):
    """Radius modifier for a tube with e=2 and n sides: a box with chamfered edges whose corners fall on the
    ring vertices j0 steps either side of each axis; flat-shaded, the vertices between are coplanar."""
    c = tan(2 * pi * j0 / n)
    def f(t, th):
        cs, sn = abs(cos(th)), abs(sin(th))
        return min(1 / max(cs, 1e-9), 1 / max(sn, 1e-9), (1 + c) / (cs + sn))
    return f
CH40, CH24 = cham(40, 4), cham(24, 2)

def box(b, c, ax, hl, a, bb, bone_, color, up=Z, e=16.0, n=8, mat=ARMOUR, bev=0.012):
    """A bevelled block: centre c, half length hl along ax, half sizes a (across) and bb (along up)."""
    c, ax = V(c), V(ax).normalized()
    bv = min(bev, hl * 0.4, a * 0.4, bb * 0.4)
    b.tube([c - ax * hl, c - ax * (hl - bv), c + ax * (hl - bv), c + ax * hl],
           [(a - bv, bb - bv), (a, bb), (a, bb), (a - bv, bb - bv)], bone_, color, up=up, e=16.0, n=8, mat=mat, capk=0.0)
    flat(b)

def lamp(b, c, nrm, r, bone_, ring=GUN_D):
    """A small cyan light with a dark bezel and a pale core."""
    c, nrm = V(c), V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    b.blob(c - nrm * r * 0.2, ax * r * 1.4, r * 1.4, r * 0.5, bone_, ring, up=nrm, n=10, k=5, mat=DARKM)
    b.blob(c + nrm * r * 0.1, ax * r, r, r * 0.55, bone_, CYAN, up=nrm, n=10, k=5, mat=GLOW)
    b.blob(c + nrm * r * 0.3, ax * r * 0.5, r * 0.5, r * 0.4, bone_, CCORE, up=nrm, n=8, k=4, mat=CORE)

def panel(x, y, sx=0.37, sy=0.3):
    """A stable 0..1 tone per armour panel."""
    i, j = floor(x / sx), floor(y / sy)
    return ((i * 7 + j * 13 + i * j * 3) % 5) / 4.0

def hazard(u, period=0.11):
    return (u / period) % 1.0 < 0.5

# ------------------------------------------------------------------ colours
def fus_col(t, th, co):
    x, y, z = co.x, abs(co.y), co.z - ZC
    c = mix(GUN, GUN_L, panel(x, z, 0.33, 0.25) * 0.8)
    if x > 0.56:                                       # nose: blue flanks, grey chin, hazard stripes low on the flank
        side = ss(0.10, 0.02, z - (-0.02 - 0.09 * (x - 0.56)))
        c = mix(c, mix(BLUE, BLUE_D, panel(x, 0, 0.22)), side * ss(1.52, 1.44, x))
        if 0.62 < x < 1.10 and -0.20 < z + 0.09 * (x - 0.56) < -0.07:
            c = YEL if hazard(x + z) else DARK
    if -1.02 < x < -0.70:                              # tail boom: yellow, blue, yellow
        c = mix(YEL, YEL_D, 0.3 * panel(x, 0, 0.05)) if (x < -0.93 or x > -0.79) else BLUE
    if x < -1.05:
        c = mix(c, BLUE_D, 0.35 * panel(x, 0, 0.21))
    return mix(c, GUN_D, ss(-0.12, -0.24, z) * 0.75)

def wing_col(t, th, co):
    x, y = co.x, abs(co.y)
    c = mix(GUN, GUN_L, panel(x, y, 0.30, 0.33) * 0.7)
    u = (y - 0.40) / 1.60
    le = 0.50 - 0.22 * u
    c = mix(c, BLUE, ss(0.18, 0.10, le - x) * ss(1.2, 1.3, y))          # blue leading edge on the outer wing
    if 1.50 < y - 0.55 * (x + 0.1) < 1.76 and y > 1.25:
        c = YEL if hazard(y + 0.9 * x, 0.10) else DARK
    return mix(c, GUN_D, 0.7 * (co.z < ZC - 0.07))

def nac_col(t, th, co):
    x, z = co.x, co.z - ZC
    c = mix(GUN, GUN_L, panel(x, z, 0.28, 0.2) * 0.7)
    c = mix(c, mix(BLUE, BLUE_D, 0.3 * panel(x, z, 0.12, 0.2)), ss(0.10, 0.16, x))
    return mix(c, GUN_D, ss(-0.10, -0.20, z) * 0.7)

def fin_col(t, th, co):
    c = mix(BLUE_D, BLUE, panel(co.x, co.z, 0.14, 0.17))
    return mix(mix(GUN, GUN_D, 0.3), c, ss(0.12, 0.3, t))

# ------------------------------------------------------------------ fuselage
FUS = [(-1.85, 0.10, 0.09, 0.08), (-1.60, 0.09, 0.15, 0.13), (-1.00, 0.04, 0.22, 0.19), (-0.78, 0.0, 0.34, 0.27),
       (-0.60, 0.0, 0.46, 0.31), (0.50, 0.0, 0.46, 0.31), (0.72, -0.02, 0.43, 0.29), (1.22, -0.09, 0.30, 0.21),
       (1.50, -0.13, 0.19, 0.14), (1.68, -0.15, 0.11, 0.09)]

def build_fuselage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.5, 0, ZC), 'root')
    pts, rad = dense([P(x, 0, z) for x, z, a, c in FUS], [(a, c) for x, z, a, c in FUS], 0.06)
    b.tube(pts, rad, 'hull', fus_col, n=40, mod=CH40, capk=0.3)
    flat(b)
    # nose cap and lamp
    b.tube([P(1.64, 0, -0.146), P(1.70, 0, -0.152), P(1.725, 0, -0.154)], [(0.125, 0.105), (0.12, 0.10), (0.09, 0.075)], 'hull',
           GUN_D, n=40, mod=CH40, capk=0.0, mat=DARKM)
    flat(b)
    bone('noselamp', P(1.70, 0, -0.155), P(1.80, 0, -0.165), 'hull')
    lamp(b, P(1.73, 0, -0.155), (1, 0, -0.1), 0.062, 'noselamp')
    # dorsal deck, wedge, hatch
    dk = lambda t, th, co: mix(GUN, GUN_L, 0.3 + 0.6 * panel(co.x, abs(co.y), 0.27, 0.14))
    pts, rad = dense([P(-0.68, 0, 0.29), P(-0.58, 0, 0.31), P(0.40, 0, 0.31), P(0.54, 0, 0.27)],
                     [(0.20, 0.04), (0.27, 0.09), (0.27, 0.09), (0.21, 0.05)], 0.09)
    b.tube(pts, rad, 'hull', dk, n=24, mod=CH24, capk=0.2)
    flat(b)
    b.tube([P(-0.50, 0, 0.405), P(-0.12, 0, 0.44), P(-0.06, 0, 0.42)], [(0.10, 0.012), (0.10, 0.05), (0.09, 0.03)], 'hull',
           mix(GUN, GUN_D, 0.35), n=8, e=16.0, capk=0.1)
    flat(b)
    b.tube([P(0.17, 0, 0.385), P(0.17, 0, 0.425), P(0.17, 0, 0.44)], [0.14, 0.14, 0.115], 'hull', mix(GUN_L, GUN, 0.3), n=8, up=X, capk=0.0)
    flat(b)
    bone('hatchlamp', P(0.29, 0, 0.40), P(0.36, 0, 0.40), 'hull')
    box(b, P(0.305, 0, 0.415), Y, 0.045, 0.012, 0.014, 'hatchlamp', CYAN, mat=GLOW, n=8, bev=0.004)
    # canopy: a faceted glass shell with a metal frame
    CAN = [(0.48, 0.18, 0.22, 0.10), (0.60, 0.22, 0.29, 0.17), (0.84, 0.20, 0.295, 0.18), (1.12, 0.09, 0.24, 0.16),
           (1.36, -0.02, 0.165, 0.11), (1.47, -0.08, 0.10, 0.05)]
    cg = lambda t, th, co: mix(GLASS, GLASS_L, 0.25 + 0.75 * ss(0.3, 1.0, sin(th)) * (0.5 + 0.5 * panel(co.x, abs(co.y), 0.2, 0.1)))
    b.tube([P(x, 0, z) for x, z, a, c in CAN], [(a, c) for x, z, a, c in CAN], 'hull', cg, n=8, e=2.0, mat=GLASSM, capk=0.3)
    flat(b)
    fr = mix(GUN, GUN_D, 0.25)
    for i in (1, 2, 3, 4):                           # hoops
        x, z, a, c = CAN[i]
        x2, z2, a2, c2 = CAN[i + 1] if i < 4 else CAN[i]
        b.tube([P(x - 0.02, 0, z + 0.002), P(x + 0.02, 0, z - 0.004 if i > 2 else z)], [(a * 1.035 + 0.004, c * 1.035 + 0.004)] * 2, 'hull', fr,
               n=8, e=2.0, caps=(False, False))
        flat(b)
    top = [P(x, 0, z + c + 0.004) for x, z, a, c in CAN[1:]]
    b.tube(top, [(0.022, 0.012)] * len(top), 'hull', fr, n=6, up=Z, e=4.0)                    # spine
    for s in (1, -1):
        b.side = s
        rail = [P(x, a * 0.715 + 0.004, z + c * 0.715 + 0.004) for x, z, a, c in CAN[1:]]
        b.tube(rail, [(0.016, 0.012)] * len(rail), 'hull', fr, n=6, up=(0, 0.7, 0.7), e=4.0)   # upper longerons
        sill = [P(x, a + 0.004, z + 0.01) for x, z, a, c in CAN[1:]]
        b.tube(sill, [(0.018, 0.014)] * len(sill), 'hull', fr, n=6, up=Y, e=4.0)
    b.side = 1

def build_flank(b, s):
    """One side of the fuselage: shoulder scoop, flank vent, small lamps, tail fin and stabiliser."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # shoulder scoop: a blue box with a yellow mouth
    box(b, P(0.20, 0.37, 0.33), X, 0.27, 0.10, 0.085, 'hull', lambda t, th, co: mix(BLUE, BLUE_D, 0.5 * panel(co.x, 0, 0.18)), n=12)
    b.tube([P(0.42, 0.37, 0.33), P(0.45, 0.37, 0.33), P(0.52, 0.37, 0.32), P(0.535, 0.37, 0.318)],
           [(0.10, 0.085), (0.118, 0.10), (0.118, 0.095), (0.095, 0.075)], 'hull', YEL, n=24, mod=CH24, caps=(False, False))
    flat(b)
    b.tube([P(0.48, 0.37, 0.322), P(0.525, 0.37, 0.318)], [(0.095, 0.075)] * 2, 'hull', DARK, n=24, mod=CH24, mat=DARKM, capk=0.0)
    for k in range(3):
        box(b, P(0.53, 0.335, 0.275 + 0.043 * k), Y, 0.08, 0.006, 0.009, 'hull', GUN_D, mat=DARKM, n=6, bev=0.002)
    # flank vent behind the nose, louvres
    box(b, P(0.60, 0.44, -0.06), X, 0.10, 0.02, 0.10, 'hull', DARK, mat=DARKM, n=8, up=Z)
    for k in range(4):
        box(b, P(0.535 + 0.045 * k, 0.458, -0.06), Z, 0.085, 0.008, 0.012, 'hull', GUN_D, up=X, n=6, bev=0.003)
    # lamps: beside the nose lamp, on the tail boom, on the deck edge
    lamp(b, P(1.50, 0.185, -0.13), (0.25, 1, 0.1), 0.036, 'noselamp')
    lamp(b, P(-0.88, 0.285, 0.05), (0, 1, 0.1), 0.04, 'hatchlamp')
    box(b, P(0.45, 0.20, 0.375), Y, 0.035, 0.012, 0.012, 'hatchlamp', CYAN, mat=GLOW, n=8, bev=0.004)
    # raised plates on the deck shoulders and the boom
    box(b, P(-0.35, 0.36, 0.315), X, 0.20, 0.07, 0.02, 'hull', mix(GUN_L, GUN, 0.4), n=8)
    box(b, P(-1.30, 0.0, 0.245), X, 0.16, 0.10, 0.02, 'hull', mix(GUN_L, GUN, 0.5), n=8) if s > 0 else None
    # tail: fin (canted out) and stabiliser
    f0, f1 = P(-1.50, 0.11, 0.15), P(-1.86, 0.52, 0.92)
    bone('fin' + sfx, f0, f1, 'hull', s)
    dn = (f1 - f0).cross(X).normalized()
    pts, rad = dense([f0, f0.lerp(f1, 0.93), f1], [(0.24, 0.030), (0.14, 0.018), (0.10, 0.012)], 0.09)
    b.tube(pts, rad, 'fin' + sfx, fin_col, n=16, up=dn, e=4.0, capk=0.4)
    s0, s1 = P(-1.56, 0.11, 0.09), P(-1.72, 0.80, 0.085)
    bone('stab' + sfx, s0, s1, 'hull', s)
    pts, rad = dense([s0, s0.lerp(s1, 0.93), s1], [(0.22, 0.028), (0.14, 0.018), (0.10, 0.012)], 0.09)
    b.tube(pts, rad, 'stab' + sfx, fin_col, n=16, up=Z, e=4.0, capk=0.4)
    b.side = 1

# ------------------------------------------------------------------ wings, engines, rocket pods
NY, NZ = 0.95, 0.05              # nacelle axis
PY, PZ = 1.52, -0.45             # rocket pod axis
POD_X0, POD_X1, POD_R = -0.12, 0.70, 0.18
TUBES = [(0.0, 0.0)] + [(0.092 * cos(radians(60 * i)), 0.092 * sin(radians(60 * i))) for i in range(6)]

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    wn = 'wing' + sfx
    bone(wn, P(0, 0.40, -0.06), P(0, 1.2, -0.06), 'hull', s)
    ys = [0.40, 1.90, 2.00]
    def sect(y):
        u = (y - 0.40) / 1.60
        le, te = 0.50 - 0.22 * u, -0.44 - 0.02 * u
        if y > 1.90:
            le, te = le - 0.10, te + 0.06
        return P((le + te) / 2, y, -0.06), ((le - te) / 2, 0.055 - 0.027 * u)
    pts, rad = dense([sect(y)[0] for y in ys], [sect(y)[1] for y in ys], 0.06)
    b.tube(pts, rad, wn, wing_col, n=32, up=Z, e=5.0, capk=0.5)
    # raised plates and a flap strip on top
    pl = mix(GUN_L, GUN, 0.3)
    box(b, P(-0.02, 1.42, -0.012), X, 0.11, 0.08, 0.014, wn, pl, n=8)
    box(b, P(-0.27, 1.62, -0.022), Y, 0.18, 0.06, 0.012, wn, mix(GUN, GUN_D, 0.3), n=8)
    box(b, P(-0.33, 0.58, -0.005), Y, 0.10, 0.06, 0.014, wn, pl, n=8)
    # wing tip light
    tp = 'tip' + sfx
    bone(tp, P(0.17, 1.97, -0.06), P(0.27, 2.01, -0.06), wn, s)
    lamp(b, P(0.20, 1.985, -0.06), (0.8, 0.6, 0), 0.042, tp)
    # nacelle
    nc = 'nac' + sfx
    bone(nc, P(-0.10, NY, NZ), P(0.40, NY, NZ), 'hull', s)
    N = lambda x, z=0.0: P(x, NY, NZ + z)
    pts, rad = dense([N(-0.76), N(-0.62), N(0.42)], [(0.20, 0.19), (0.265, 0.245), (0.275, 0.255)], 0.07)
    b.tube(pts, rad, nc, nac_col, n=40, mod=CH40, capk=0.0)
    flat(b)
    b.tube([N(0.38), N(0.43), N(0.60), N(0.64), N(0.648)], [(0.27, 0.25), (0.305, 0.285), (0.305, 0.285), (0.285, 0.265), (0.235, 0.215)], nc,
           lambda t, th, co: mix(YEL, YEL_D, 0.35 * panel(th, 0, 0.8)), n=40, mod=CH40, caps=(False, False))
    flat(b)
    b.tube([N(0.50), N(0.605)], [(0.24, 0.22)] * 2, nc, DARK, n=40, mod=CH40, mat=DARKM, capk=0.0)
    ig = 'nacglow' + sfx
    bone(ig, N(0.60), N(0.70), nc, s)
    for k in range(4):                                # louvres: dark slats over glowing gaps
        z = -0.135 + 0.09 * k
        box(b, N(0.612, z), Y, 0.20, 0.008, 0.024, ig, CYAN, up=Z, mat=GLOW, n=6, bev=0.003)
        box(b, N(0.622, z + 0.036), Y, 0.215, 0.016, 0.017, nc, GUN_D, up=Z, mat=DARKM, n=6, bev=0.004)
    # armour plates on top of the nacelle
    box(b, N(0.08, 0.255), X, 0.16, 0.13, 0.03, nc, mix(GUN_L, GUN, 0.3), n=10)
    box(b, N(-0.36, 0.245), X, 0.13, 0.15, 0.03, nc, mix(GUN, GUN_D, 0.2), n=10)
    box(b, N(-0.10, 0.02) + Y * 0.275, X, 0.22, 0.02, 0.09, nc, mix(GUN_L, GUN, 0.6), n=8)
    # nozzle with a ribbed shroud, glow and flame
    b.tube([N(-0.72), N(-0.76), N(-0.96), N(-1.0)], [0.20, 0.215, 0.20, 0.175], nc,
           lambda t, th, co: mix(GUN_D, DARK, 0.6 * (sin(th * 8) > 0.2)), n=32, mat=DARKM, capk=0.0,
           mod=lambda t, th: 1 + 0.035 * (sin(th * 8) > 0.2))
    b.blob(N(-1.0), X * 0.03, 0.155, 0.155, nc, CYAN, n=16, k=5, mat=GLOW)
    fl = 'flame' + sfx
    bone(fl, N(-1.0), N(-1.22), nc, s)
    b.tube([N(-1.0), N(-1.06), N(-1.16), N(-1.28)], [0.12, 0.13, 0.085, 0.012], fl, CYAN, n=14, k=9, mat=GLOW, capk=1.0)
    b.tube([N(-1.0), N(-1.05), N(-1.11), N(-1.19)], [0.06, 0.07, 0.045, 0.01], fl, CCORE, n=10, k=7, mat=CORE, capk=1.0)
    # pylon and rocket pod
    box(b, P(0.12, PY, -0.18), Z, 0.10, 0.035, 0.13, wn, mix(GUN, GUN_D, 0.4), up=X, n=10)
    pd = 'pod' + sfx
    Q = lambda x, dy=0.0, dz=0.0: P(x, PY + dy, PZ + dz)
    bone(pd, Q(POD_X0), Q(POD_X1), wn, s)
    pcol = lambda t, th, co: mix(OLIVE, OLIVE_D, 0.75 * (abs(co.x - 0.56) < 0.035 or abs(co.x - 0.02) < 0.035) + 0.3 * panel(co.x, 0, 0.19))
    pts, rad = dense([Q(POD_X0 - 0.02), Q(POD_X0 + 0.02), Q(POD_X1 - 0.02), Q(POD_X1)], [POD_R * 0.86, POD_R, POD_R, POD_R * 0.94], 0.035)
    b.tube(pts, rad, pd, pcol, n=6, capk=0.0)
    flat(b)
    b.tube([Q(POD_X1 - 0.03), Q(POD_X1 + 0.004)], [POD_R * 0.86] * 2, pd, OLIVE_D, n=6, mat=DARKM, capk=0.0)
    flat(b)
    for dy, dz in TUBES:
        b.tube([Q(POD_X1 - 0.01, dy, dz), Q(POD_X1 + 0.016, dy, dz)], [0.038, 0.036], pd, mix(OLIVE_D, GUN_D, 0.5), n=10, caps=(False, False))
        b.tube([Q(POD_X1 - 0.01, dy, dz), Q(POD_X1 + 0.008, dy, dz)], [0.029, 0.029], pd, DARK, n=8, mat=DARKM, capk=0.0)
    b.tube([Q(POD_X0 - 0.05), Q(POD_X0 - 0.015)], [POD_R * 0.6, POD_R * 0.7], pd, DARK, n=6, mat=DARKM, capk=0.0)   # rear blast vent
    flat(b)
    b.side = 1

def build(b):
    build_fuselage(b)
    for s in (1, -1):
        build_flank(b, s)
        build_wing(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
SIDES = ((1, '.L'), (-1, '.R'))

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def walk(f):
    """Forward flight: nose down, a slow bob with a little roll, the nacelles vectoring against the bob, flames
    flickering, intake louvres and lamps pulsing, wings flexing, pods and tail surfaces trailing."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    d = radians
    Rh = Rx(d(2.4) * sin(w + 0.6)) @ Ry(d(7.5 + 1.6 * cos(w + 0.5)))
    fk = {'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.07 * sin(w)))}
    scales = {'noselamp': 1 + 0.25 * sin(2 * w), 'hatchlamp': 1 + 0.3 * sin(4 * w + 1.0)}
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.9
        fk['wing' + sfx] = (about(Rh, Rx(s * d(1.1) * sin(w - 1.3))),)
        fk['nac' + sfx] = (about(Rh, Ry(d(3.0) + d(2.2) * sin(w + 1.9 + 0.3 * s))),)
        fk['flame' + sfx] = (about(Rh, Ry(d(-5 + 3 * sin(2 * w + o)))),)
        fk['pod' + sfx] = (about(Rh, Ry(d(1.6) * sin(w - 1.9)) @ Rz(s * d(0.8) * sin(2 * w + o))),)
        fk['fin' + sfx] = (about(Rh, Rz(s * d(2.2) * sin(2 * w - 0.4))),)
        fk['stab' + sfx] = (about(Rh, Ry(d(3.0) * sin(w + 2.4))),)
        scales['flame' + sfx] = 1.2 + 0.18 * sin(4 * w + o) + 0.09 * sin(6 * w + 2 * o)
        scales['nacglow' + sfx] = 1 + 0.5 * sin(3 * w + o)
        scales['tip' + sfx] = 1 + 0.35 * sin(4 * w + (0 if s > 0 else pi))
    return fk, planted, scales

FIRE = {'.L': (3.0, 8.0, 13.0), '.R': (5.5, 10.5, 15.5)}     # pose frames at which each pod fires a rocket
RECOIL = 0.20

def kick(f, t0, rise=0.8, fall=3.6):
    return curve([(t0, 0, 's'), (t0 + rise, 1, 'o'), (t0 + rise + fall, 0, 's')], f)

def attack(f):
    """Backlash Thermite Rockets: the nose dips onto the target (0-3), then the pods fire alternately, three
    rockets each (left 3, 8, 13; right 5.5, 10.5, 15.5); every shot slams its pod back on the pylon, rolls and
    yaws the hull a little toward that side and pushes it back and nose-up; the engines flare against the
    recoil, and from 17 the craft swings forward again and settles into the rest pose at 24."""
    d = radians
    N = ATTACK_FRAMES
    c = lambda keys: curve([(0, 0, 's')] + keys + [(N, 0, 's')], f)
    k = {sfx: sum(kick(f, t) for t in FIRE[sfx]) for sfx in FIRE}
    slow = {sfx: sum(kick(f, t, 1.4, 5.0) for t in FIRE[sfx]) for sfx in FIRE}
    rock = 0.5 * (slow['.L'] + slow['.R'])
    rebound = curve([(17, 0, 's'), (20.5, 1, 's'), (N, 0, 's')], f)
    aim = c([(3, 1, 's'), (16, 1, 's')])
    hp = 3.0 * aim - 4.6 * rock + 0.8 * rebound                       # degrees, positive: nose down
    Rh = Rz(d(1.3) * (slow['.R'] - slow['.L'])) @ Rx(d(1.6) * (slow['.L'] - slow['.R'])) @ Ry(d(hp))
    fk = {'hull': (Rh, (-0.15 * rock + 0.03 * rebound + 0.02 * aim, 0, 0.03 * rock - 0.04 * aim))}
    scales = {'noselamp': 1 + 0.4 * aim, 'hatchlamp': 1 + 0.4 * aim}
    ax = Rh.to_3x3() @ X
    for s, sfx in SIDES:
        fk['pod' + sfx] = (about(Rh, Ry(d(-2.5) * k[sfx])), tuple(ax * (-RECOIL * k[sfx])))
        fk['wing' + sfx] = (about(Rh, Rx(s * d(1.8) * slow[sfx])),)
        fk['nac' + sfx] = (about(Rh, Ry(d(-3.0) * rock + d(1.5) * aim)),)
        fk['stab' + sfx] = (about(Rh, Ry(d(-5.0) * rock + d(3.0) * aim)),)
        fk['fin' + sfx] = (about(Rh, Rz(d(2.5) * (slow['.L'] - slow['.R']))),)
        scales['flame' + sfx] = 1 + 0.45 * min(1.0, rock * 1.4) + 0.12 * aim * sin(f * 2.3 + s)
        scales['nacglow' + sfx] = 1 + 0.8 * min(1.0, rock * 1.4)
        scales['tip' + sfx] = 1 + 0.5 * aim
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
ORANGE_FX = (1.0, 0.33, 0.04); HOT = (1.0, 0.72, 0.25)
_shot = {}

def shot(sfx, t0):
    """Pod frame at the pose frame a rocket leaves: muzzle face centre, firing direction, up and side axes (read
    from the posed rig)."""
    key = (sfx, t0)
    if key not in _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        fr = t0 + 1
        sc.frame_set(int(fr), subframe=fr - int(fr))
        pb = bpy.data.objects['cloak_gunshipRig'].pose.bones['pod' + sfx]
        dr = (pb.tail - pb.head).normalized()
        up = (Z - dr * Z.dot(dr)).normalized()
        _shot[key] = (pb.tail.copy(), pb.head.copy(), dr, up, dr.cross(up))
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot[key]

def flown(dt):
    """Distance of a rocket from its tube dt frames after ignition: it accelerates out of the picture."""
    return 0.0 if dt <= 0 else 0.55 * dt + 0.30 * dt * dt

def rocket(sfx, t0, tube, across, half):
    def seg(fr):
        m, h, dr, up, sd = shot(sfx, t0)
        dy, dz = TUBES[tube]
        p = m + sd * (-dy if sfx == '.L' else dy) + up * dz + dr * (0.03 + flown(fr - (t0 + 1)))
        a = (up if across else sd) * half
        return p - a, p + a
    return seg

def flash(sfx, t0, across, half, back=False):
    """A short cone of fire out of the muzzle; with `back`, the backblast out of the pod's rear vent."""
    def seg(fr):
        m, h, dr, up, sd = shot(sfx, t0)
        u = max(0.0, min(1.0, (fr - (t0 + 1)) / 1.2))
        a = (up if across else sd) * half * (0.25 + 1.2 * sin(pi * min(u * 1.1, 1.0)))
        p = (h - dr * (0.06 + 0.45 * u)) if back else (m + dr * (0.03 + 0.42 * u))
        return p - a, p + a
    return seg

def fx_trails():
    """Per rocket: a muzzle flash, a backblast puff, a hot thin core and a wider orange exhaust trail with sparks.
    Scene frame = pose frame + 1. Every window opens before the shot, while the segment still rests at the
    muzzle, so that the ribbon has its full width from the muzzle on."""
    out = []
    order = {'.L': (1, 4, 6), '.R': (2, 5, 0)}
    for sfx in ('.L', '.R'):
        for t0, tube in zip(FIRE[sfx], order[sfx]):
            fr = t0 + 1
            for across in (1, 0):
                out.append(dict(seg=flash(sfx, t0, across, 0.21), window=(fr - 1.0, fr + 1.2), reach=1.0, fade=2.2,
                                sparks=0.07 if across else 0, spark_size=1.2))
                out.append(dict(seg=flash(sfx, t0, across, 0.11, back=True), window=(fr - 1.0, fr + 1.2), reach=1.0, fade=2.6,
                                sparks=0.12 if across else 0, color=HOT))
                out.append(dict(seg=rocket(sfx, t0, tube, across, 0.022), window=(fr - 2.0, fr + 6.0), reach=1.0, fade=2.4, sparks=0, color=HOT))
                out.append(dict(seg=rocket(sfx, t0, tube, across, 0.075), window=(fr - 2.0, fr + 6.0), reach=1.0, fade=5.0,
                                sparks=0.22 if across else 0, spark_size=1.1))
    return out

def orange_bloom(path):
    """The kit's bloom, limited to bright orange pixels (the rockets' fire): the stock one also blooms the cyan
    lamps and flames and the sunlit yellow trim."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.78) / 0.2, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = bright * ((r > g * 1.12) & (g > bl * 1.25) & (bl < 0.45))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rr))).astype(np.float32) / 255 * k for rr, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = orange_bloom

UNIT = dict(
    slug='cloak_gunship',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/cloak_gunship_idle.png',
    describe='a low-altitude VTOL stealth attack aircraft of dark gunmetal armour plates with slate-blue panels and yellow hazard trim, a faceted dark glass canopy, two big engine nacelles with cyan glowing intakes on short wings, a twin-fin tail and a seven-tube rocket pod under each wing',
    paint_style='weathered dark gunmetal armour plates with rivets and panel lines, slate-blue panels, yellow trim bands and black-yellow hazard stripes, dark blue-grey glass canopy with a metal frame, olive rocket pods, small cyan lights.',
    build=build,
    materials=MATS,
    limb_bones=('wing', 'nac', 'pod', 'flame', 'tip'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=4.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=ORANGE_FX, trails=fx_trails()),
)
run(UNIT, __file__)
