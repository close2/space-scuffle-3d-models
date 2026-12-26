"""Star Dreadnought (star_dreadnought, Automaton Directorate). Run: ../kit/unit.sh star_dreadnought nopaint stills

A long, boxy flying battleship of chamfered armour: a grey central hull between two armoured sponsons banded in
yellow and blue, each ending in a yellow nose pod with cyan lamps; the singularity cannon's barrel between the pods
in a tall grey frame; a bridge tower with a cyan window strip, a radar bar and antennas; two deck cranes; six twin
laser turrets on the sponson tops, three twin side guns per flank in a dark belt with cyan lights, three belly guns
under each sponson; a wide engine block with two main nozzles and a ventral thruster on each side.
It flies: no legs, everything is FK. The attack is the Broadside Lasers: the starboard batteries turn and fire."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit
from mathutils import Quaternion
from math import hypot

YEL = L(0.87, 0.64, 0.17); YEL_L = L(0.95, 0.78, 0.36); YEL_D = L(0.66, 0.46, 0.12)
BLUE = L(0.23, 0.38, 0.60); BLUE_L = L(0.40, 0.55, 0.74); BLUE_D = L(0.15, 0.25, 0.42)
GREY = L(0.46, 0.45, 0.44); GREY_L = L(0.62, 0.61, 0.59); GREY_D = L(0.27, 0.26, 0.26)
RUST = L(0.42, 0.31, 0.25); DARK = L(0.11, 0.11, 0.12); BLACK = L(0.05, 0.05, 0.055)
CYAN = L(0.40, 0.92, 1.0); CCORE = L(0.85, 1.0, 1.0); FLAME = L(0.45, 0.75, 1.0); EMBER = L(1.0, 0.62, 0.30)
PLATE, GUN, GLOW, CORE, FLAMEM, EMBERM = range(6)
# Glow and GlowCore take the paint (lamps, windows); Flame keeps its vertex colours: a pale root fading to blue
FLAME_G = lambda t, th, co: mix(L(0.80, 0.95, 1.0), L(0.22, 0.50, 0.95), ss(0.05, 0.9, t))
MATS = [dict(name='Plate', rough=0.55, coat=0.1, metallic=0.3),
        dict(name='Gunmetal', rough=0.42, coat=0.1, metallic=0.8),
        dict(name='Glow', emit=0.9, rough=0.3),
        dict(name='GlowCore', emit=1.1, rough=0.3),
        dict(name='Flame', emit=1.0, rough=0.3, paint=False),
        dict(name='Ember', color=EMBER, emit=2.6, rough=0.3)]
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.75            # height of the hull's axis: the belly guns hang about 1.25 above the ground
HH = V((0, 0, ZC))
SY = 0.50            # centre line of a sponson
TOP = ZC + 0.315     # top face of the sponson armour

# ------------------------------------------------------------------ helpers
def octf(c):
    """Radius factor of a chamfered square (corners where |cos| + |sin| = c), for tube(mod=...)."""
    return lambda t, th: 1.0 / max(abs(cos(th)), abs(sin(th)), (abs(cos(th)) + abs(sin(th))) / c)
OCT = octf(1.41421)      # regular octagon: use n = 16 (a vertex on every corner)
CHAM = octf(1.57735)     # shorter chamfers: use n = 24

FLAT = [False]
_face = Builder.face
def face(self, vs, uvs, mat, auvs):
    """Armour is faceted: faces made while FLAT is set are flat shaded (the kit smooths everything)."""
    _face(self, vs, uvs, mat, auvs)
    self.charts[-1][2][-1].smooth = not FLAT[0]
Builder.face = face

def ftube(b, *a, **kw):
    """Builder.tube with flat shaded faces."""
    FLAT[0] = True
    b.tube(*a, **kw)
    FLAT[0] = False

def worn(c, k=0.3):
    """Plate colour with paler worn end edges and a darker underside."""
    lt = mix(c, GREY_L, k)
    return lambda t, th, co: mix(lt if (t < 0.01 or t > 0.99) else c, GREY_D, 0.35 * ss(0.1, 0.9, -sin(th)))

def slab(b, p0, p1, a, c, bone_, color, up=Z, shape='oct', bev=0.02, mat=PLATE, **kw):
    """A prism from p0 to p1 with bevelled flat ends: a across, c along `up`. shape: 'oct' (octagon), 'cham'
    (chamfered box), 'box' (rounded box) or 'cyl'."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(bev, ln * 0.3, a * 0.5, c * 0.5)
    pts = [p0, p0.lerp(p1, bl / ln), p0.lerp(p1, 1 - bl / ln), p1]
    rad = [(a - bl, c - bl), (a, c), (a, c), (a - bl, c - bl)]
    if shape == 'oct':
        kw.update(n=16, mod=OCT)
    elif shape == 'cham':
        kw.update(n=24, mod=CHAM)
    elif shape == 'box':
        kw.setdefault('n', 16); kw.setdefault('e', 7)
    else:
        kw.setdefault('n', 12)
    FLAT[0] = shape != 'cyl'
    b.tube(pts, rad, bone_, color, up=up, mat=mat, capk=0.03, **kw)
    FLAT[0] = False

def xs(b, x0, x1, y, z, hw, hh, bone_, color, **kw):
    """A slab along the ship's axis."""
    slab(b, (x0, y, z), (x1, y, z), hw, hh, bone_, color, **kw)

def rod(b, p0, p1, r, bone_, color=GREY_D, n=6, mat=GUN):
    b.tube([p0, p1], [r, r], bone_, color, n=n, mat=mat, capk=0.3)

def rivet(b, p, nrm, bone_, r=0.014, color=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone_, color, up=nrm, n=6, k=4)

def lamp(b, p, nrm, r, bone_, ring=GREY_D):
    """A round cyan lamp in a dark ring, facing along nrm."""
    p, nrm = V(p), V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    b.blob(p - nrm * r * 0.1, ax * r * 1.4, r * 1.4, r * 0.45, bone_, ring, up=nrm, n=12, k=6, mat=GUN)
    b.blob(p + nrm * r * 0.12, ax * r, r, r * 0.45, bone_, CYAN, up=nrm, n=10, k=6, mat=GLOW)
    b.blob(p + nrm * r * 0.3, ax * r * 0.5, r * 0.5, r * 0.3, bone_, CCORE, up=nrm, n=8, k=4, mat=CORE)

def twin(b, p, d, ln, bone_, gap=0.03, r=0.014, across=None):
    """Two parallel barrels from p along d with thicker muzzles."""
    p, d = V(p), V(d).normalized()
    across = (d.cross(Z) if across is None else V(across)).normalized()
    for sgn in (1, -1):
        q = p + across * gap * sgn
        rod(b, q, q + d * ln, r, bone_, GREY_D, n=8)
        rod(b, q + d * (ln - 0.05), q + d * (ln + 0.005), r * 1.45, bone_, DARK, n=8)

# ------------------------------------------------------------------ hull
# armour bands of a sponson from the nose back: (front x, rear x, colour)
BANDS = [(1.20, 0.86, BLUE), (0.84, 0.46, YEL), (0.44, 0.08, YEL), (0.06, -0.22, GREY), (-0.24, -0.52, YEL),
         (-0.54, -0.84, BLUE), (-0.86, -1.22, YEL)]

def build_core(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', HH, HH + X * 0.5, 'root')
    # central hull: grey, panelled along its length
    def core_col(t, th, co):
        seam = min(abs((co.x * 3.1) % 1.0 - 0.5), 0.5)
        c = mix(GREY_D, GREY, 0.55 + 0.25 * (int(co.x * 3.1 + 10) % 2))
        return mix(c, DARK, 0.5 * ss(0.3, 0.9, -sin(th)))
    ftube(b, [(-1.30, 0, ZC - 0.03), (-1.26, 0, ZC - 0.03), (-0.6, 0, ZC - 0.03), (0.2, 0, ZC - 0.03), (1.0, 0, ZC - 0.03),
            (1.26, 0, ZC - 0.03), (1.30, 0, ZC - 0.03)],
           [(0.26, 0.24), (0.30, 0.28)] + [(0.30, 0.28)] * 3 + [(0.30, 0.28), (0.26, 0.24)], 'hull', core_col, n=24, mod=CHAM,
           capk=0.03)
    # keel: a rust-brown spine under the hull
    xs(b, -1.2, 1.25, 0, ZC - 0.33, 0.14, 0.06, 'hull', worn(RUST), shape='box')
    for i in range(6):
        xs(b, -1.0 + 0.4 * i, -0.82 + 0.4 * i, 0, ZC - 0.385, 0.10, 0.03, 'hull', worn(GREY_D), shape='box', mat=GUN)
    # deck: a raised grey spine with machinery between the sponsons
    D = ZC + 0.25
    xs(b, 0.92, 1.26, 0, D + 0.03, 0.22, 0.045, 'hull', worn(GREY), shape='cham')
    xs(b, 0.98, 1.20, 0, D + 0.085, 0.13, 0.025, 'hull', worn(GREY_L, 0.1), shape='box')
    xs(b, 0.48, 0.90, 0, D + 0.02, 0.20, 0.035, 'hull', worn(RUST), shape='box')
    for s in (1, -1):
        b.tube([(0.50, 0.11 * s, D + 0.06), (0.56, 0.11 * s, D + 0.10), (0.80, 0.11 * s, D + 0.10), (0.88, 0.11 * s, D + 0.06)],
               [0.03] * 4, 'hull', mix(RUST, GREY, 0.4), n=8, mat=GUN)
        rod(b, (0.62, 0.035 * s, D + 0.065), (0.76, 0.035 * s, D + 0.065), 0.022, 'hull', RUST, n=8)
    xs(b, 0.02, 0.46, 0, D + 0.04, 0.21, 0.055, 'hull', worn(GREY), shape='cham')
    xs(b, 0.10, 0.38, 0, D + 0.10, 0.12, 0.02, 'hull', worn(GREY_D), shape='box', mat=GUN)
    for i in range(5):                                   # vent slats
        slab(b, (0.14 + 0.05 * i, -0.09, D + 0.122), (0.14 + 0.05 * i, 0.09, D + 0.122), 0.012, 0.008, 'hull', GREY_L, shape='box',
             bev=0.004, n=6)
    xs(b, -0.20, 0.0, 0, D + 0.06, 0.17, 0.075, 'hull', worn(GREY_L, 0.1), shape='cham')
    xs(b, -0.16, -0.04, 0, D + 0.145, 0.09, 0.02, 'hull', worn(GREY_D), shape='box', mat=GUN)
    xs(b, -1.25, -0.95, 0, D + 0.04, 0.24, 0.06, 'hull', worn(GREY), shape='cham')
    for s in (1, -1):
        xs(b, -1.22, -0.98, 0.10 * s, D + 0.11, 0.07, 0.03, 'hull', worn(GREY_D), shape='box', mat=GUN)

def build_nose(b):
    """The singularity cannon between the nose pods: a tall grey frame, a rust collar and the barrel on its bone."""
    b.side = 1
    bone('cannon', (1.40, 0, ZC - 0.02), (1.85, 0, ZC - 0.02), 'hull')
    for s in (1, -1):                                    # two bracket frames flanking the barrel
        for x0, x1, k in ((1.24, 1.40, 1.0), (1.46, 1.60, 0.9)):
            xs(b, x0, x1, 0.185 * s, ZC - 0.02, 0.065, 0.40 * k, 'hull', worn(GREY, 0.35), shape='cham', bev=0.025)
        xs(b, 1.22, 1.62, 0.20 * s, ZC - 0.02, 0.04, 0.30, 'hull', worn(GREY_D), shape='box', mat=GUN)
    xs(b, 1.20, 1.50, 0, ZC + 0.31, 0.16, 0.05, 'hull', worn(RUST), shape='box')
    xs(b, 1.20, 1.50, 0, ZC - 0.35, 0.16, 0.05, 'hull', worn(RUST), shape='box')
    c = lambda x: (x, 0, ZC - 0.02)
    slab(b, c(1.30), c(1.56), 0.215, 0.215, 'cannon', worn(RUST, 0.15), shape='cyl', n=20, mat=GUN)
    slab(b, c(1.52), c(1.66), 0.19, 0.19, 'cannon', worn(GREY_D, 0.4), shape='cyl', n=20, mat=GUN)
    slab(b, c(1.62), c(1.84), 0.165, 0.165, 'cannon', worn(GREY, 0.4), shape='cyl', n=20, mat=GUN)
    slab(b, c(1.78), c(1.87), 0.185, 0.185, 'cannon', worn(GREY_L, 0.2), shape='cyl', n=20, mat=GUN)
    b.blob(c(1.868), X * 0.012, 0.125, 0.125, 'cannon', BLACK, up=Z, n=16, k=5, mat=GUN)

def build_sponson(b, s):
    """One sponson: dark structure, armour bands, belt lights, the nose pod."""
    b.side = s
    # structure under the armour: dark, with the gun belt along its flank
    def base_col(t, th, co):
        c = mix(GREY_D, RUST, 0.25 + 0.2 * (int(co.x * 5 + 20) % 2))
        return mix(c, DARK, 0.4 * ss(0.2, 0.9, ZC - 0.2 - co.z))
    ftube(b, [(-1.24, SY, ZC - 0.02), (-1.20, SY, ZC - 0.02), (-0.4, SY, ZC - 0.02), (0.4, SY, ZC - 0.02), (1.22, SY, ZC - 0.02),
            (1.26, SY, ZC - 0.02)], [(0.21, 0.28)] + [(0.24, 0.31)] * 4 + [(0.21, 0.28)], 'hull', base_col, n=24, mod=CHAM,
           capk=0.03, mat=GUN)
    for i, (x1, x0, col) in enumerate(BANDS):
        hz = 0.215
        xs(b, x0, x1, SY, ZC + 0.10, 0.27, hz, 'hull', worn(col), shape='cham', bev=0.018)
        if col is not GREY:                              # the armour's lower lip under the gun belt
            xs(b, x0 + 0.02, x1 - 0.02, SY + 0.01, ZC - 0.295, 0.262, 0.045, 'hull', worn(mix(col, YEL_D if col is YEL else BLUE_D, 0.5)),
               shape='box', bev=0.015)
        for x in (x0 + 0.045, x1 - 0.045):               # rivets: deck edge and flank
            rivet(b, (x, SY + 0.12, TOP), Z, 'hull')
            rivet(b, (x, SY - 0.12, TOP), Z, 'hull')
            rivet(b, (x, SY + 0.27, ZC + 0.18), Y, 'hull')
            rivet(b, (x, SY + 0.27, ZC + 0.0), Y, 'hull')
            rivet(b, (x, SY + 0.215, ZC + 0.262), (0, 1, 1), 'hull')
    # hazard stripes on the flank of the two middle yellow plates
    for x0 in (0.50, 0.12):
        xs(b, x0, x0 + 0.26, SY + 0.262, ZC + 0.07, 0.012, 0.055, 'hull', YEL_L, shape='box', bev=0.006, n=8)
        for j in range(5):
            p = V((x0 + 0.035 + 0.05 * j, SY + 0.272, ZC + 0.07))
            slab(b, p + V((-0.03, 0, -0.05)), p + V((0.03, 0, 0.05)), 0.011, 0.006, 'hull', BLACK, up=Y, shape='box', bev=0.003, n=6)
    # three louvres on the after yellow plate, a hatch on the grey one
    for j in range(3):
        xs(b, -0.44, -0.32, SY + 0.268, ZC + 0.16 - 0.035 * j, 0.008, 0.009, 'hull', DARK, shape='box', bev=0.004, n=6, mat=GUN)
    xs(b, -0.17, 0.01, SY + 0.268, ZC + 0.08, 0.01, 0.07, 'hull', worn(GREY_D), shape='box', bev=0.008, n=8, mat=GUN)
    # belt lights between the side guns
    for x in (0.66, 0.26, -0.14, -0.66):
        xs(b, x - 0.05, x + 0.05, SY + 0.242, ZC - 0.185, 0.008, 0.028, 'hull', CYAN, shape='box', bev=0.004, n=8, mat=GLOW)
    # nose pod: yellow, tapering to a dark face with lamps; a blue collar and a lower jaw
    def pod_col(t, th, co):
        return mix(YEL_L if t > 0.97 else YEL, YEL_D, 0.45 * ss(0.1, 0.9, -sin(th)))
    ftube(b, [(1.22, SY, ZC + 0.04), (1.25, SY, ZC + 0.04), (1.50, SY, ZC + 0.04), (1.70, SY, ZC + 0.04), (1.745, SY, ZC + 0.04)],
           [(0.25, 0.24), (0.275, 0.265), (0.265, 0.255), (0.225, 0.20), (0.20, 0.175)], 'hull', pod_col, n=24, mod=CHAM, capk=0.02)
    xs(b, 1.50, 1.74, SY + 0.005, ZC - 0.245, 0.215, 0.04, 'hull', worn(YEL_D, 0.2), shape='box', bev=0.015)
    xs(b, 1.735, 1.762, SY, ZC + 0.04, 0.185, 0.16, 'hull', worn(GREY_D, 0.4), shape='cham', bev=0.008, mat=GUN)
    for dy, dz, r in ((-0.055, 0.045, 0.072), (0.095, 0.075, 0.036), (0.05, -0.07, 0.045), (-0.07, -0.085, 0.034), (0.125, -0.02, 0.026)):
        lamp(b, (1.764, SY + dy, ZC + 0.04 + dz), X, r, 'hull')
    for x in (1.30, 1.46):
        for dy in (-0.12, 0.12):
            rivet(b, (x, SY + dy, ZC + 0.306), Z, 'hull', color=YEL_L)
        rivet(b, (x, SY + 0.276, ZC + 0.10), Y, 'hull', color=YEL_L)
    b.side = 1

# ------------------------------------------------------------------ weapons
TUR_X = (-0.68, 0.26, 0.65)         # top turrets, from the stern forward
SGUN_X = (-0.40, 0.06, 0.46)        # side guns
BELLY_X = (-0.10, 0.45, 1.00)       # belly guns
TUR_H = 0.14                        # barrel axis above the sponson top
TUR_FWD, TUR_LEN = 0.06, 0.27       # pitch pivot ahead of the yaw axis, barrel length from the pivot
SGUN_Z, SGUN_Y, SGUN_LEN = ZC - 0.185, SY + 0.275, 0.24
BELLY_Z, BELLY_LEN = ZC - 0.40, 0.27
tag = lambda s: 'L' if s > 0 else 'R'

def build_guns(b, s):
    b.side = s
    for i, x in enumerate(TUR_X):
        tn, bn = 'tur.%d.%s' % (i, tag(s)), 'tbar.%d.%s' % (i, tag(s))
        P = V((x, SY, TOP))
        bone(tn, P, P + Z * 0.2, 'hull', s)
        bone(bn, P + V((TUR_FWD, 0, TUR_H)), P + V((TUR_FWD + 0.25, 0, TUR_H)), tn, s)
        xs(b, x - 0.15, x + 0.15, SY, TOP + 0.012, 0.15, 0.022, 'hull', worn(YEL if i != 1 else GREY), shape='box', bev=0.012)
        slab(b, P + Z * 0.02, P + Z * 0.075, 0.095, 0.095, 'hull', worn(GREY, 0.4), up=X, shape='oct', bev=0.012)
        slab(b, P + V((-0.10, 0, TUR_H)), P + V((0.085, 0, TUR_H)), 0.078, 0.058, tn, worn(GREY_L, 0.2), shape='cham', bev=0.02)
        slab(b, P + V((-0.105, 0, TUR_H + 0.05)), P + V((0.0, 0, TUR_H + 0.05)), 0.055, 0.035, tn, worn(YEL, 0.4), shape='cham', bev=0.02)
        b.blob(P + V((TUR_FWD, 0, TUR_H)), Y * 0.07, 0.04, 0.04, bn, GREY_D, up=Z, n=8, k=5, mat=GUN)
        twin(b, P + V((TUR_FWD, 0, TUR_H)), X, TUR_LEN, bn, gap=0.034, r=0.016)
    for i, x in enumerate(SGUN_X):
        gn = 'sgun.%d.%s' % (i, tag(s))
        Q = V((x, SGUN_Y, SGUN_Z))
        bone(gn, Q, Q + Y * 0.22, 'hull', s)
        slab(b, Q - Y * 0.05, Q + Y * 0.005, 0.085, 0.066, 'hull', worn(GREY, 0.4), up=Z, shape='oct', bev=0.012)
        b.blob(Q + Y * 0.005, Y * 0.04, 0.05, 0.045, gn, mix(YEL_D, GREY_D, 0.4), up=Z, n=10, k=6, mat=GUN)
        twin(b, Q, Y, SGUN_LEN, gn, gap=0.027, r=0.014, across=X)
    for i, x in enumerate(BELLY_X):
        gn = 'belly.%d.%s' % (i, tag(s))
        Q = V((x, SY, BELLY_Z))
        bone(gn, Q, Q + X * 0.22, 'hull', s)
        slab(b, Q + Z * 0.085, Q + Z * 0.02, 0.07, 0.07, 'hull', worn(GREY, 0.4), up=X, shape='oct', bev=0.012)
        b.blob(Q, X * 0.06, 0.05, 0.05, gn, GREY_D, up=Z, n=10, k=6, mat=GUN)
        twin(b, Q, X, BELLY_LEN, gn, gap=0.027, r=0.014)
    b.side = 1

# ------------------------------------------------------------------ superstructure
BX = -0.52          # the bridge tower's axis

def build_bridge(b):
    b.side = 1
    D = ZC + 0.25
    bone('radar', (BX - 0.05, 0, D + 0.50), (BX - 0.05, 0, D + 0.62), 'hull')
    c = lambda z: (BX, 0, D + z)
    # blue octagonal base widening onto the deck, yellow bridge with the window strip, grey cupola
    ftube(b, [c(0.0), c(0.03), c(0.17), c(0.22)], [(0.36, 0.33), (0.38, 0.35), (0.33, 0.30), (0.27, 0.24)], 'hull',
           lambda t, th, co: mix(BLUE_L if t > 0.6 and t < 0.75 else BLUE, BLUE_D, 0.5 * (int(th / (pi / 4) + 0.5) % 2)),
           n=16, mod=OCT, up=X, capk=0.02)
    ftube(b, [c(0.20), c(0.24), c(0.36), c(0.40)], [(0.21, 0.24), (0.23, 0.26), (0.20, 0.23), (0.15, 0.18)], 'hull',
           lambda t, th, co: mix(YEL_L if t > 0.9 else YEL, YEL_D, 0.4 * (co.x < BX - 0.05)), n=16, mod=OCT, up=X, capk=0.02)
    for a0 in (-38, -19, 0, 19, 38):                     # window strip round the front
        a = radians(a0)
        p = V((BX + 0.262 * cos(a), 0.235 * sin(a), D + 0.30))
        nrm = V((cos(a), sin(a), 0.12)).normalized()
        slab(b, p - nrm.cross(Z) * 0.036, p + nrm.cross(Z) * 0.036, 0.022, 0.012, 'hull', CYAN, up=nrm, shape='box', bev=0.006, n=8, mat=GLOW)
    slab(b, V(c(0.39)) + X * 0.04, V(c(0.445)) + X * 0.04, 0.085, 0.085, 'hull', worn(GREY_L, 0.1), up=X, shape='oct', bev=0.02)
    slab(b, V(c(0.40)) - X * 0.09, V(c(0.455)) - X * 0.09, 0.045, 0.05, 'hull', worn(GREY, 0.3), up=X, shape='box', bev=0.012)
    for dx, dy, h in ((-0.10, 0.10, 0.34), (0.02, -0.12, 0.26), (-0.13, -0.06, 0.20)):   # antennas
        rod(b, V(c(0.40)) + V((dx, dy, -0.02)), V(c(0.40)) + V((dx, dy, h)), 0.007, 'hull', GREY_D, n=5)
    # radar: a bar on a post, symmetric under half a turn
    R0 = V((BX - 0.05, 0, D + 0.45))
    rod(b, R0, R0 + Z * 0.085, 0.014, 'radar', GREY_D)
    slab(b, R0 + V((0, -0.12, 0.10)), R0 + V((0, 0.12, 0.10)), 0.012, 0.03, 'radar', worn(GREY_L, 0.2), shape='box', bev=0.008, n=8)
    # machinery abaft the bridge: grey blocks stepping down to the engine block
    xs(b, BX - 0.42, BX - 0.30, 0, D + 0.09, 0.20, 0.09, 'hull', worn(GREY), shape='cham')
    for s in (1, -1):
        xs(b, BX - 0.40, BX - 0.20, 0.30 * s, D + 0.10, 0.045, 0.045, 'hull', worn(GREY_D), shape='box', mat=GUN)

def build_crane(b, name, base, yaw):
    """A deck crane: pedestal, yellow cab, A-frame, lattice jib, cable and hook. yaw: degrees the jib points from +X."""
    b.side = 1
    base = V(base)
    R = Rz(radians(yaw)).to_3x3()
    w = lambda x, y, z: base + R @ V((x, y, z))
    cn, hn = 'crane.' + name, 'hook.' + name
    tip = w(0.56, 0, 0.30)
    bone(cn, base, base + Z * 0.25, 'hull')
    bone(hn, tip, tip - Z * 0.22, cn)
    slab(b, base, base + Z * 0.06, 0.10, 0.10, 'hull', worn(GREY, 0.4), up=X, shape='oct', bev=0.012)
    slab(b, w(0, 0, 0.055), w(0, 0, 0.09), 0.075, 0.075, cn, worn(RUST, 0.2), up=X, shape='cyl', bev=0.01, mat=GUN)
    slab(b, w(-0.09, 0, 0.14), w(0.05, 0, 0.14), 0.06, 0.055, cn, worn(YEL, 0.35), shape='cham', bev=0.015)
    top = w(-0.02, 0, 0.36)
    for sy in (1, -1):                                   # A-frame, jib chords
        rod(b, w(-0.07, 0.05 * sy, 0.18), top, 0.011, cn, mix(YEL_D, RUST, 0.5))
        rod(b, w(0.04, 0.05 * sy, 0.18), top, 0.011, cn, mix(YEL_D, RUST, 0.5))
        rod(b, w(0.05, 0.035 * sy, 0.13), tip, 0.009, cn, mix(YEL_D, RUST, 0.6), n=5)
        rod(b, w(0.05, 0.035 * sy, 0.21), tip, 0.009, cn, mix(YEL_D, RUST, 0.6), n=5)
    N = 7
    for j in range(N):                                   # lattice: zigzag between the lower and upper chords
        u0, u1 = j / N, (j + 1) / N
        lo = lambda u: w(0.05, 0, 0.13).lerp(tip, u)
        hi = lambda u: w(0.05, 0, 0.21).lerp(tip, u)
        rod(b, lo(u0) if j % 2 == 0 else hi(u0), hi(u1) if j % 2 == 0 else lo(u1), 0.006, cn, RUST, n=4)
    rod(b, top, tip, 0.005, cn, DARK, n=4)               # stay
    b.blob(tip, R @ V((0.025, 0, 0)), 0.03, 0.03, cn, GREY_D, up=Z, n=8, k=5, mat=GUN)
    rod(b, tip, tip - Z * 0.17, 0.004, hn, DARK, n=4)    # cable, block and hook
    slab(b, tip - Z * 0.16, tip - Z * 0.215, 0.022, 0.026, hn, worn(YEL, 0.3), up=R @ X, shape='box', bev=0.008, n=8)
    b.tube([tip - Z * 0.21, tip - Z * 0.25, tip + R @ V((0.022, 0, -0.275)), tip + R @ V((0.04, 0, -0.25))], [0.007] * 4, hn, GREY_D, n=5,
           k=7, mat=GUN)

# ------------------------------------------------------------------ engines
EX = -2.06          # the main nozzles' exit plane
EY, EZ = 0.31, ZC + 0.10
VA, VB = V((-1.12, 0.52, ZC - 0.26)), V((-1.50, 0.60, ZC - 0.74))     # ventral thruster: root and nozzle exit

def build_engines(b):
    b.side = 1
    z = ZC + 0.04
    # frames and ribbed neck between the sponsons and the engine block
    xs(b, -1.34, -1.22, 0, z, 0.74, 0.50, 'hull', worn(GREY, 0.4), shape='cham', bev=0.03)
    def rib_col(t, th, co):
        return mix(GREY_D, DARK, 0.6 * ((co.z * 14) % 1.0 < 0.5))
    xs(b, -1.46, -1.32, 0, z, 0.64, 0.40, 'hull', rib_col, shape='cham', bev=0.02, mat=GUN)
    xs(b, -1.58, -1.44, 0, z, 0.74, 0.50, 'hull', worn(GREY, 0.4), shape='cham', bev=0.03)
    # engine block: yellow, then blue, with a grey machinery deck and the nozzle bulkhead
    xs(b, -1.80, -1.56, 0, z, 0.71, 0.46, 'hull', worn(YEL), shape='cham', bev=0.025)
    xs(b, -1.99, -1.78, 0, z, 0.69, 0.44, 'hull', worn(BLUE), shape='cham', bev=0.03)
    xs(b, -2.03, -1.97, 0, z, 0.60, 0.36, 'hull', worn(GREY_D, 0.4), shape='cham', bev=0.02, mat=GUN)
    xs(b, -1.95, -1.60, 0, z + 0.46, 0.20, 0.035, 'hull', worn(GREY), shape='box')
    for i in range(4):
        slab(b, (-1.90 + 0.08 * i, -0.16, z + 0.50), (-1.90 + 0.08 * i, 0.16, z + 0.50), 0.02, 0.012, 'hull', GREY_D, shape='box', bev=0.006,
             n=6, mat=GUN)
    for s in (1, -1):
        b.side = s
        for x in (-1.74, -1.62, -1.93, -1.84):
            rivet(b, (x, 0.30, z + 0.462), Z, 'hull')
            rivet(b, (x, 0.712 if x > -1.8 else 0.692, z + 0.12), Y, 'hull')
            rivet(b, (x, 0.712 if x > -1.8 else 0.692, z - 0.12), Y, 'hull')
        xs(b, -2.02, -1.70, 0.60, z + 0.30, 0.05, 0.05, 'hull', worn(GREY_D), shape='box', mat=GUN)   # shoulder vents
        # main nozzle: bell with rings, glowing throat, flame on its bone
        fn = 'flame.' + tag(s)
        bone(fn, (EX, EY, EZ), (EX - 0.35, EY, EZ), 'hull', s)
        b.tube([(-2.00, EY, EZ), (-2.03, EY, EZ), (EX - 0.02, EY, EZ), (EX + 0.0, EY, EZ)], [0.17, 0.225, 0.245, 0.225], 'hull',
               lambda t, th, co: mix(GREY_D, GREY_L, 0.5 * (t > 0.9)), n=20, mat=GUN, caps=(True, False))
        b.tube([(EX, EY, EZ), (EX + 0.05, EY, EZ)], [0.225, 0.14], 'hull', DARK, n=20, mat=GUN, caps=(False, False))
        b.blob((EX + 0.045, EY, EZ), X * 0.02, 0.15, 0.15, 'hull', FLAME, up=Z, n=16, k=5, mat=FLAMEM)
        b.blob((EX + 0.03, EY, EZ), X * 0.02, 0.08, 0.08, 'hull', CCORE, up=Z, n=12, k=5, mat=CORE)
        b.tube([(EX + 0.03, EY, EZ), (EX - 0.07, EY, EZ), (EX - 0.16, EY, EZ), (EX - 0.27, EY, EZ)], [0.14, 0.13, 0.08, 0.012], fn, FLAME_G,
               n=14, k=9, mat=FLAMEM, capk=1.0)
        b.tube([(EX + 0.03, EY, EZ), (EX - 0.05, EY, EZ), (EX - 0.11, EY, EZ), (EX - 0.18, EY, EZ)], [0.07, 0.07, 0.045, 0.008], fn, CCORE,
               n=10, k=7, mat=CORE, capk=1.0)
        # ventral thruster: strut, housing, toothed nozzle, small flame
        vn = 'vflame.' + tag(s)
        d = (VB - VA).normalized()
        up = d.cross(Y).normalized()
        bone(vn, VB, VB + d * 0.25, 'hull', s)
        slab(b, VA - d * 0.10, VA + d * 0.16, 0.12, 0.12, 'hull', worn(GREY, 0.4), up=up, shape='oct', bev=0.02)
        slab(b, VA + d * 0.12, VB - d * 0.10, 0.15, 0.14, 'hull', worn(mix(GREY_D, RUST, 0.4), 0.3), up=up, shape='oct', bev=0.03, mat=GUN)
        slab(b, VA + d * 0.20, VA + d * 0.30, 0.165, 0.155, 'hull', worn(GREY_L, 0.1), up=up, shape='oct', bev=0.015)
        b.tube([VB - d * 0.13, VB - d * 0.08, VB], [0.13, 0.17, 0.165], 'hull', worn(GREY, 0.5), n=16, up=up, caps=(False, False),
               mod=lambda t, th: OCT(t, th) * (1 + 0.10 * (t > 0.9) * (cos(4 * th) > 0)), mat=GUN)
        b.tube([VB, VB - d * 0.05], [0.16, 0.10], 'hull', DARK, n=16, up=up, mat=GUN, caps=(False, False))
        b.blob(VB - d * 0.045, d * 0.02, 0.105, 0.105, 'hull', FLAME, up=up, n=12, k=5, mat=FLAMEM)
        b.tube([VB - d * 0.03, VB + d * 0.05, VB + d * 0.11, VB + d * 0.19], [0.095, 0.09, 0.055, 0.01], vn, FLAME_G, n=12, k=8, mat=FLAMEM,
               capk=1.0, up=up)
        b.tube([VB - d * 0.03, VB + d * 0.04, VB + d * 0.08, VB + d * 0.13], [0.045, 0.045, 0.03, 0.008], vn, EMBER, n=8, k=6, mat=EMBERM,
               capk=1.0, up=up)
    b.side = 1

CRANES = (('A', (-0.98, -SY, TOP), 200), ('F', (-0.10, SY, TOP), 8))    # the after crane to starboard, the forward one to port

def build(b):
    build_core(b)
    build_nose(b)
    for s in (1, -1):
        build_sponson(b, s)
        build_guns(b, s)
    build_bridge(b)
    for name, base, yaw in CRANES:
        build_crane(b, name, base, yaw)
    build_engines(b)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
IDQ = Quaternion()

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def walk(f):
    """Slow cruise: nose slightly down, a heavy bob and roll, engine flames flickering, turrets scanning, the radar
    bar making half a turn per loop (it is symmetric), crane hooks swinging."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    Rh = Rx(d(1.6) * sin(w + 0.9)) @ Ry(d(2.6 + 0.9 * cos(w + 0.4)))
    fk = {'hull': (Rh, (0.02 * sin(w - 0.6), 0, 0.055 * sin(w))),
          'radar': (about(Rh, Rz(pi * f / NFRAMES)),),
          'cannon': (Rh, (0, 0, 0)) if False else (Matrix.Identity(4),)}
    scales = {}
    for i, (name, base, yaw) in enumerate(CRANES):
        fk['crane.' + name] = (about(Rh, Rz(d(5.0) * sin(w + 2.0 * i))),)
        fk['hook.' + name] = (Ry(d(-4.0 + 7.0 * sin(w - 1.3 + i))) @ Rx(d(5.0) * sin(w + 0.5 + 2 * i)) @ Rh.inverted(),)
    for s in (1, -1):
        t = tag(s)
        o = 0.0 if s > 0 else 1.9
        for i in range(3):
            fk['tur.%d.%s' % (i, t)] = (about(Rh, Rz(s * d(22 + 16 * sin(w + 1.4 * i + o)))),)
            fk['tbar.%d.%s' % (i, t)] = (Matrix.Identity(4),)
            fk['belly.%d.%s' % (i, t)] = (about(Rh, Rz(s * d(12 * sin(w + 2.1 * i + o))) @ Ry(d(14))),)
            fk['sgun.%d.%s' % (i, t)] = (about(Rh, Rz(d(9 * sin(w + 1.7 * i + o)))),)
        scales['flame.' + t] = 1.25 + 0.14 * sin(4 * w + o) + 0.08 * sin(7 * w + 2 * o)
        scales['vflame.' + t] = 1.05 + 0.16 * sin(5 * w + o + 1.0) + 0.07 * sin(8 * w)
    del fk['cannon']
    return fk, planted, scales

# --- attack: the starboard (right, -Y: the side the game camera sees) batteries fire at a ground target abeam
G0 = V((1.45, -2.35, 0.02))
AIM = [(0, 0, 's'), (5, 1, 's'), (18, 1, 's'), (23.5, 0, 's'), (ATTACK_FRAMES, 0, 's')]
FLIGHT = 3.0                       # frames a bolt flies

def gun_table():
    """Every gun that turns: name -> dict(kind, pivot, rest direction, length, target, shots [pose frames])."""
    out = {}
    for s in (1, -1):
        for i in range(3):
            fire = s < 0
            tg = G0 + V((0.42 * (i - 1), 0.10 * (i - 1), 0))
            A = V((TUR_X[i], SY * s, TOP + TUR_H))
            out['tur.%d.%s' % (i, tag(s))] = dict(kind='tur', A=A, tg=tg, shots=[6 + i, 12 + i] if fire else [])
            if fire:
                out['sgun.%d.R' % i] = dict(kind='one', A=V((SGUN_X[i], -SGUN_Y, SGUN_Z)), rest=V((0, -1, 0)), ln=SGUN_LEN,
                                            tg=tg + V((0.15, 0.35, 0)), shots=[7 + i, 13 + i])
                out['belly.%d.R' % i] = dict(kind='one', A=V((BELLY_X[i], -SY, BELLY_Z)), rest=V((1, 0, 0)), ln=BELLY_LEN,
                                             tg=tg + V((-0.15, 0.6, 0)), shots=[8 + i, 14 + i])
    return out
GUNS = gun_table()

def kick(g, f):
    """Recoil of a gun at pose frame f: 1 on the frame it fires, gone three frames later."""
    return max([max(0.0, 1 - (f - f0) / 3.0) for f0 in g['shots'] if f >= f0] or [0.0])

def bank(f):
    """The hull's attitude in the attack: it rolls its firing side toward the target and shudders with the salvo."""
    d = radians
    a = curve([(0, 0, 's'), (2, -0.25, 's'), (5.5, 1, 's'), (18, 1, 's'), (22, -0.08, 's'), (ATTACK_FRAMES, 0, 's')], f)
    k = sum(kick(g, f) for g in GUNS.values())
    return Rx(d(7.0) * a - d(0.5) * k) @ Ry(d(0.5) * a), V((0, 0.012 * k, -0.03 * max(a, 0)))

def gun_aim(name, f):
    """(rotation in the hull's frame, barrel direction, muzzle point in the hull's rest frame) of a gun at frame f."""
    g = GUNS[name]
    a = curve(AIM, f)
    v = g['tg'] - g['A']
    if g['kind'] == 'tur':
        yaw = atan2(v.y, v.x) * a
        A2 = g['A'] + Rz(yaw).to_3x3() @ V((TUR_FWD, 0, 0))
        v2 = g['tg'] - A2
        pitch = atan2(-v2.z, hypot(v2.x, v2.y)) * a
        R = Rz(yaw) @ Ry(pitch)
        dirn = R.to_3x3() @ X
        return (Rz(yaw), about(Rz(yaw), Ry(pitch))), dirn, A2 + dirn * TUR_LEN
    q = IDQ.slerp(g['rest'].rotation_difference(v.normalized()), a)
    dirn = q @ g['rest']
    return (q.to_matrix().to_4x4(),), dirn, g['A'] + dirn * g['ln']

def attack(f):
    """Broadside Lasers: the ship rolls its starboard side toward the target while every turret, side gun and belly
    gun on that side swings onto it (0-5); two rippling salvos (6-17) with barrels recoiling and the hull
    shuddering; guns and hull return to rest (18-24)."""
    Rh, off = bank(f)
    fk = {'hull': (Rh, off)}
    for name, g in GUNS.items():
        Rs, dirn, _ = gun_aim(name, f)
        rec = -0.045 * kick(g, f)
        if g['kind'] == 'tur':
            fk[name] = (about(Rh, Rs[0]),)
            fk[name.replace('tur', 'tbar')] = (about(Rh, Rs[1]), Rh.to_3x3() @ dirn * rec)
        else:
            fk[name] = (about(Rh, Rs[0]), Rh.to_3x3() @ dirn * rec)
    a = curve(AIM, f)
    for i, (name, base, yaw) in enumerate(CRANES):
        fk['hook.' + name] = (Rx(radians(-6.0) * a + radians(2.0) * sin(f * 1.3) * a) @ Rh.inverted(),)
    scales = {}
    for t in 'LR':
        scales['flame.' + t] = 1.0 - 0.25 * a
        scales['vflame.' + t] = 1.0 + 0.2 * a * (1 if t == 'R' else -1)
    return fk, planted, scales

def fx_trails():
    """Per shot: a flash at the muzzle, a bolt (two crossed short ribbons flying from the muzzle to the ground) and
    a spinning flare with sparks where it lands. Scene frame = pose frame + 1."""
    out = []
    view = V(GAME_VIEW)
    for name, g in GUNS.items():
        for n, f0 in enumerate(g['shots']):
            def state(f0=f0, name=name):
                Rh, off = bank(f0)
                _, dirn, M = gun_aim(name, f0)
                return HH + off + Rh.to_3x3() @ (M - HH), Rh.to_3x3() @ dirn
            M, dirn = state()
            tg = g['tg'] + V((0.07 * n, -0.09 * n, 0))
            ax = (tg - M).normalized()
            p = ax.cross(view).normalized()
            q = ax.cross(p)
            s0 = f0 + 1                                  # scene frame of the shot

            def bolt(f, M=M, tg=tg, s0=s0, p=p, w=0.06):
                P = M.lerp(tg, min(1.0, max(0.0, (f - s0) / FLIGHT)))
                return P - p * w, P + p * w
            out.append(dict(seg=bolt, window=(s0, s0 + FLIGHT), reach=1.0, fade=1.7, sparks=0))
            out.append(dict(seg=lambda f, bolt=bolt, q=q: bolt(f, p=q, w=0.035), window=(s0, s0 + FLIGHT), reach=1.0, fade=1.5, sparks=0,
                            color=CCORE))

            def flash(f, M=M, ax=ax, p=p, q=q, s0=s0):
                a = 2 * pi * (f - s0) / 1.5
                return M, M + ax * 0.10 + (p * cos(a) + q * sin(a)) * 0.13
            out.append(dict(seg=flash, window=(s0 - 0.5, s0 + 1.5), reach=1.0, fade=1.5, sparks=0, color=CCORE))

            def flare(f, tg=tg, s0=s0, ph=n * 1.1):
                a = 2 * pi * (f - s0) / 1.25 + ph
                return tg, tg + V((cos(a) * 0.22, sin(a) * 0.22, 0.12))
            out.append(dict(seg=flare, window=(s0 + FLIGHT - 0.25, s0 + FLIGHT + 2.25), reach=1.0, fade=2.0, sparks=0.12, spark_size=1.3))
    return out

def cyan_bloom(path):
    """The kit's bloom, limited to bright cyan-blue pixels (lasers, lamps, engine flames): the stock one also blooms
    sunlit yellow armour and pale grey plates."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx = a.max(2, keepdims=True)
    bright = a * np.clip((mx - 0.82) / 0.18, 0, 1) * (a[:, :, 2:3] > a[:, :, 0:1] * 1.08)
    im = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((4, 0.5), (12, 0.55), (30, 0.4)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = cyan_bloom

UNIT = dict(
    slug='star_dreadnought',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/star_dreadnought_idle.png',
    describe='a huge flying battleship: a long boxy hull of chamfered yellow and blue armour plates over grey and rust-brown machinery, a big cannon barrel in the nose between two yellow pods with cyan lamps, a bridge tower with a cyan window strip, two deck cranes, many small twin-barrel gun turrets and engine nozzles at the stern',
    paint_style='worn industrial yellow and blue armour plates with rivets, chipped edges and black-yellow hazard stripes, grey steel frames, rust-brown machinery, dark gunmetal barrels, glowing cyan lamps and windows, blue-white engine glow.',
    build=build,
    materials=MATS,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=2.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=CYAN, trails=fx_trails()),
)
run(UNIT, __file__)
