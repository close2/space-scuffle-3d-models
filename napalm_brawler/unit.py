"""Pyre Brawler (Automaton Directorate): a stocky two-legged flame-trooper mech that unfolded from the Pyre
Outrider: its two road wheels ride folded up on the shoulders under hazard-striped fenders, two fuel tanks stand
on its back and one heavy flame projector sits under the chest.
Run: ../kit/unit.sh napalm_brawler stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import floor

YEL = L(0.90, 0.66, 0.13); YEL_L = L(0.96, 0.76, 0.24); YEL_D = L(0.66, 0.46, 0.10)
BLUE = L(0.20, 0.34, 0.60); BLUE_L = L(0.32, 0.47, 0.72); BLUE_D = L(0.13, 0.21, 0.40)
GREY = L(0.30, 0.30, 0.31); GREY_L = L(0.50, 0.51, 0.52); GREY_D = L(0.14, 0.14, 0.15)
BLK = L(0.09, 0.09, 0.10); RUBBER = L(0.10, 0.10, 0.11); RUBBER_L = L(0.17, 0.17, 0.18)
RUST = L(0.46, 0.29, 0.19); COPPER = L(0.62, 0.42, 0.24); CYAN = L(0.10, 0.85, 0.95); WHITE = L(0.85, 0.85, 0.80)
FIRE = (1.0, 0.45, 0.08)
ARMOR, METAL, GLOWM, RUBBERM, FLAMEM = range(5)
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.35),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=2.0, rough=0.3),
    dict(name='Rubber', rough=0.85, coat=0.0, metallic=0.0),
    dict(name='Pilot', color=FIRE, emit=3.0, rough=0.4),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ primitives
def sharpen(b, deg):
    """Marks the edges of the last tube that bend more than `deg` as sharp, so plates shade flat."""
    fs = b.charts[-1][2]
    for f in fs:
        f.normal_update()
    lim = radians(deg)
    for f in fs:
        for ed in f.edges:
            if len(ed.link_faces) == 2 and ed.calc_face_angle(0.0) > lim:
                ed.smooth = False

def P(b, pts, radii, bn, col, bev=0.14, hard=24, e=6, n=16, capk=0.2, **kw):
    """A hard-surface prism along pts with chamfered ends. radii as for tube: (a across, b along up)."""
    pts = [V(p) for p in pts]
    radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    if bev:
        v0, v1 = bev * min(radii[0]), bev * min(radii[-1])
        d0, d1 = (pts[1] - pts[0]).normalized(), (pts[-1] - pts[-2]).normalized()
        pts = [pts[0], pts[0] + d0 * v0] + pts[1:-1] + [pts[-1] - d1 * v1, pts[-1]]
        radii = [radii[0] - V((v0, v0)), radii[0]] + radii[1:-1] + [radii[-1], radii[-1] - V((v1, v1))]
    b.tube(pts, radii, bn, col, n=n, e=e, capk=capk, **kw)
    sharpen(b, hard)

def bx(b, c, half, a, bb, bn, col, up=Z, **kw):
    c, half = V(c), V(half)
    P(b, [c - half, c + half], [(a, bb), (a, bb)], bn, col, up=up, **kw)

def cy(b, c, half, r, bn, col, up=None, mat=METAL, n=16, **kw):
    c, half = V(c), V(half)
    if up is None:
        up = half.orthogonal()
    P(b, [c - half, c + half], [r, r], bn, col, up=up, e=2, hard=50, bev=0.18, mat=mat, n=n, **kw)

def rivet(b, p, nrm, bn, r=0.02, col=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=METAL)

def glow(b, c, half, a, bb, bn, up=Z):
    bx(b, c, half, a, bb, bn, CYAN, up=up, mat=GLOWM, n=8, e=4)

def hazard(axis, period, base=YEL):
    """Yellow and black warning stripes across `axis` (world direction), `period` metres per pair."""
    axis = V(axis).normalized()
    return lambda t, th, co: BLK if floor(co.dot(axis) / (period / 2)) % 2 else base

# ------------------------------------------------------------------ torso
SH = V((-0.02, 0.60, 1.98))       # shoulder pivot: the wheel assembly swings about the Y axis through it
HUB = V((-0.04, 1.02, 1.36))      # centre of the folded wheel, hanging below the fender like a fist
FC = V((-0.02, 0.90, 1.84))       # centre of the fender's arch
G0 = V((0.42, 0, 1.43)); GD = V((1, 0, -0.16)).normalized(); GU = Y.cross(GD).normalized() * -1
GN = G0 + GD * 0.42               # where the nozzle (the sliding barrel) starts
MUZ = G0 + GD * 1.02

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.18), (0, 0, 1.34), 'root')
    bone('waist', (0, 0, 1.34), (0.03, 0, 1.52), 'pelvis')
    bone('chest', (0.03, 0, 1.52), (0.08, 0, 2.10), 'waist')
    bone('head', (0.40, 0, 1.78), (0.62, 0, 1.84), 'chest')
    # pelvis: dark hip block, blue crotch plate, rear plate, yellow box under the projector
    bx(b, (0, 0, 1.18), (0, 0.30, 0), 0.20, 0.15, 'pelvis', GREY_D, mat=METAL)
    P(b, [(0.19, 0, 1.33), (0.25, 0, 1.18), (0.16, 0, 0.98)], [(0.20, 0.07), (0.17, 0.09), (0.09, 0.06)], 'pelvis', BLUE, up=X)
    P(b, [(-0.19, 0, 1.36), (-0.24, 0, 1.20), (-0.17, 0, 1.02)], [(0.24, 0.06), (0.22, 0.08), (0.12, 0.06)], 'pelvis', BLUE_D, up=X)
    bx(b, (0.30, -0.13, 1.20), (0.07, 0, 0), 0.085, 0.075, 'pelvis', YEL)
    bx(b, (0, 0, 1.345), (0, 0.29, 0), 0.20, 0.035, 'pelvis', GREY, mat=METAL)
    # waist: ribbed column with two pistons
    b.tube([(0, 0, 1.30), (0.02, 0, 1.44), (0.04, 0, 1.60)], [(0.24, 0.19), (0.22, 0.17), (0.26, 0.20)], 'waist', GREY_D,
           up=X, k=20, n=16, e=3.2, mat=METAL, mod=lambda t, th: 1 + 0.07 * sin(t * pi * 5) ** 2)
    for s in (1, -1):
        b.side = s
        cy(b, (0.12, 0.22, 1.45), (0.01, 0, 0.12), 0.035, 'waist', GREY_L)
        cy(b, (-0.14, 0.20, 1.46), (0, 0, 0.14), 0.04, 'waist', GREY)
    b.side = 1
    # chest: wide blue block, darker back, grey top deck with a hatch
    P(b, [(0.04, -0.54, 1.86), (0.06, -0.30, 1.85), (0.08, 0, 1.85), (0.06, 0.30, 1.85), (0.04, 0.54, 1.86)],
      [(0.34, 0.27), (0.40, 0.32), (0.42, 0.33), (0.40, 0.32), (0.34, 0.27)], 'chest', BLUE, e=5, n=20)
    bx(b, (-0.34, 0, 1.86), (0, 0.46, 0), 0.10, 0.27, 'chest', BLUE_D)
    bx(b, (0.02, 0, 2.185), (0.26, 0, 0), 0.24, 0.035, 'chest', GREY, mat=METAL)
    bx(b, (0.04, 0, 2.225), (0.13, 0, 0), 0.13, 0.025, 'chest', GREY_L, mat=METAL)
    b.tube([(-0.04, 0, 2.24), (-0.03, 0, 2.29), (0.11, 0, 2.29), (0.12, 0, 2.24)], [0.018] * 4, 'chest', GREY_D, n=6, mat=METAL)
    # sloped blue shoulder decks beside the head, each with a glowing vent
    for s in (1, -1):
        b.side = s
        P(b, [(0.16, 0.34, 2.14), (0.36, 0.34, 2.06), (0.49, 0.34, 1.93)], [(0.16, 0.05), (0.17, 0.06), (0.15, 0.05)], 'chest', BLUE_L,
          up=(0.5, 0, 1))
        for i in range(3):
            glow(b, (0.27 + 0.05 * i, 0.34, 2.165 - 0.021 * i), (0, 0.085, 0), 0.014, 0.012, 'chest', up=(0.4, 0, 1))
        bx(b, (0.30, 0.34, 2.135), (0, 0.11, 0), 0.10, 0.012, 'chest', GREY_D, up=(0.4, 0, 1), mat=METAL)
        for p in ((0.47, 0.22, 1.99), (0.47, 0.46, 1.99), (0.50, 0.46, 1.72), (0.48, 0.50, 1.58)):
            rivet(b, p, (1, 0, 0.3), 'chest')
        # shoulder axle and its housing
        cy(b, SH + V((0, -0.04, 0)), (0, 0.16, 0), 0.15, 'chest', GREY)
        cy(b, SH + V((0, 0.06, 0)), (0, 0.13, 0), 0.085, 'chest', GREY_D)
        # blue cheek plates left and right of the yellow breastplate
        P(b, [(0.47, 0.40, 1.90), (0.50, 0.42, 1.70), (0.44, 0.40, 1.52)], [(0.13, 0.05), (0.13, 0.06), (0.10, 0.05)], 'chest', BLUE,
          up=(1, 0.2, 0))
    b.side = 1
    # yellow breastplate (the lower face) with its small light, grey chin block
    P(b, [(0.56, 0, 1.70), (0.60, 0, 1.56), (0.52, 0, 1.44)], [(0.29, 0.06), (0.27, 0.08), (0.19, 0.06)], 'chest', YEL, up=X)
    glow(b, (0.665, -0.15, 1.60), (0, 0.04, 0), 0.008, 0.022, 'chest', up=X)
    for y in (-0.23, 0.23):
        rivet(b, (0.665, y, 1.66), X, 'chest')
        rivet(b, (0.65, y * 0.8, 1.50), X, 'chest')
    # backpack frame carrying the tanks and the pump block between them
    bx(b, (-0.47, 0, 1.80), (0, 0.50, 0), 0.10, 0.13, 'chest', GREY_D, mat=METAL)
    bx(b, (-0.46, 0, 2.06), (0, 0, 0.20), 0.13, 0.14, 'chest', GREY, up=X, mat=METAL)
    cy(b, (-0.44, 0, 2.29), (0, 0, 0.03), 0.07, 'chest', GREY_L, n=6)
    for i in range(4):
        bx(b, (-0.31, 0, 1.95 + 0.06 * i), (0, 0.10, 0), 0.012, 0.016, 'chest', GREY_D, mat=METAL, n=8, e=4)

def build_head(b):
    """The head is a yellow hood sunk into the chest front with two goggle eyes and a grey muzzle."""
    b.side = 1
    h = 'head'
    P(b, [(0.26, 0, 2.10), (0.44, 0, 2.06), (0.58, 0, 1.94), (0.62, 0, 1.78)],
      [(0.20, 0.10), (0.235, 0.12), (0.24, 0.12), (0.21, 0.08)], h, YEL, up=(0.6, 0, 1), e=4.5, n=20)
    bx(b, (0.40, 0, 2.185), (0.09, 0, -0.02), 0.09, 0.025, h, GREY, up=(0.3, 0, 1), mat=METAL)     # brow block
    bx(b, (0.63, 0, 1.83), (0, 0.21, 0), 0.05, 0.10, h, GREY_D, mat=METAL)                         # visor recess
    for s in (1, -1):
        b.side = s
        cy(b, (0.685, 0.10, 1.835), (0.04, 0, 0), 0.095, h, GREY)
        cy(b, (0.73, 0.10, 1.835), (0.012, 0, 0), 0.104, h, GREY_L)
        b.blob((0.742, 0.10, 1.835), (0, 0.078, 0), 0.078, 0.028, h, CYAN, up=X, n=12, k=6, mat=GLOWM)
        cy(b, (0.63, 0.22, 1.835), (0, 0.03, 0), 0.045, h, GREY)
        P(b, [(0.50, 0.215, 2.02), (0.62, 0.225, 1.90), (0.64, 0.215, 1.76)], [(0.035, 0.06), (0.035, 0.07), (0.03, 0.05)], h, YEL_D,
          up=(1, 0, 0.6))
    b.side = 1
    bx(b, (0.685, 0, 1.835), (0, 0.03, 0), 0.02, 0.02, h, GREY_L, mat=METAL)
    P(b, [(0.66, 0, 1.76), (0.70, 0, 1.70), (0.66, 0, 1.64)], [(0.09, 0.04), (0.08, 0.05), (0.06, 0.04)], h, GREY, up=X, mat=METAL)

# ------------------------------------------------------------------ flame projector
def build_gun(b):
    b.side = 1
    g, nz = 'gun', 'nozzle'
    bone(g, G0, GN, 'chest'); bone(nz, GN, MUZ, g)
    A = lambda d, u=0.0, y=0.0: G0 + GD * d + GU * u + Y * y
    bx(b, A(0.05), GD * 0.15, 0.18, 0.15, g, GREY_D, up=GU, mat=METAL)                 # mount under the chest
    P(b, [A(0.12), A(0.26), A(0.40)], [(0.16, 0.15), (0.155, 0.145), (0.12, 0.115)], g, GREY, up=GU, mat=METAL, e=4)
    for s in (1, -1):
        b.side = s
        bx(b, A(0.22, 0.0, 0.165), GD * 0.07, 0.02, 0.07, g, GREY_L, up=GU, mat=METAL)
        rivet(b, A(0.22, 0.0, 0.19), Y, g, r=0.03)
        # fuel hose from the chest flank into the receiver, with copper unions
        hose = lambda t, co: [('chest', 1 - ss(0.3, 0.9, t)), ('gun', ss(0.3, 0.9, t))]
        b.tube([(0.46, 0.33, 1.52), (0.60, 0.36, 1.40), (0.66, 0.30, 1.27), (0.62, 0.17, 1.26), A(0.30, 0.0, 0.14)], [0.045] * 5, hose,
               GREY_D, k=18, n=10, mat=METAL)
        cy(b, (0.47, 0.33, 1.51), (0.03, 0.006, -0.026), 0.055, 'chest', COPPER, n=10)
        cy(b, A(0.31, -0.01, 0.155), (0, 0.035, 0), 0.06, g, COPPER, n=10)
    b.side = 1
    cy(b, A(0.44), GD * 0.04, 0.14, g, GREY_L, up=GU)                                    # collar the barrel slides in
    cy(b, A(0.62), GD * 0.19, 0.09, nz, GREY_L, up=GU)                                    # barrel
    cy(b, A(0.53), GD * 0.025, 0.115, nz, GREY, up=GU)
    P(b, [A(0.72), A(0.76), A(0.98), A(1.02)], [0.12, 0.138, 0.138, 0.125], nz, RUST, up=GU, e=2, n=18, hard=50, bev=0, mat=METAL)
    cy(b, A(1.025), GD * 0.008, 0.09, nz, BLK, up=GU)                                     # bore
    for i in range(8):                                                                    # vent holes of the shroud
        a = 2 * pi * (i + 0.5) / 8
        for d in (0.81, 0.92):
            o = (Y * cos(a) + GU * sin(a))
            b.blob(A(d) + o * 0.135, GD * 0.024, 0.024, 0.01, nz, BLK, up=o, n=6, k=4, mat=METAL)
    # pilot line under the barrel with its small flame
    b.tube([A(0.36, -0.16, -0.05), A(0.70, -0.19, -0.05), A(1.00, -0.18, -0.05), A(1.08, -0.16, -0.05), A(1.10, -0.12, -0.05)],
           [0.02] * 5, lambda t, co: [('gun', 1.0)] if t < 0.3 else [('nozzle', 1.0)], COPPER, k=14, n=8, mat=METAL)
    cy(b, A(0.50, -0.175, -0.05), GD * 0.03, 0.035, g, GREY, up=GU, n=8)
    b.tube([A(1.105, -0.115, -0.05), A(1.115, -0.07, -0.05), A(1.12, -0.01, -0.05)], [0.024, 0.02, 0.003], nz, FIRE, n=8, k=6, mat=FLAMEM)

# ------------------------------------------------------------------ fuel tanks
TK = V((-0.60, 0.31, 0))

def build_tank(b, s):
    b.side = s
    t = 'tank.L' if s > 0 else 'tank.R'
    bone(t, TK + Z * 1.70, TK + Z * 2.45, 'chest', s)
    T = lambda z, x=0.0, y=0.0: TK + V((x, y, z))
    shade = lambda u, th, co: mix(YEL, YEL_L, ss(1.9, 2.4, co.z))
    b.tube([T(1.66), T(1.70), T(1.90), T(2.20), T(2.33), T(2.42), T(2.46)], [0.20, 0.26, 0.265, 0.265, 0.235, 0.16, 0.10], t, shade,
           k=18, n=20, up=X, capk=0.3)
    cy(b, T(1.76), Z * 0.05, 0.28, t, GREY, up=X, n=20)                # base band
    cy(b, T(2.10), Z * 0.022, 0.274, t, GREY_L, up=X, n=20)            # strap
    bx(b, T(1.93, 0.265), Z * 0.14, 0.045, 0.02, t, GREY, up=X, mat=METAL)   # strap buckle plate (front)
    cy(b, T(2.50), Z * 0.05, 0.10, t, GREY, up=X)                      # neck
    cy(b, T(2.585), Z * 0.04, 0.075, t, GREY_L, up=X)                  # cap
    cy(b, T(2.64), Z * 0.02, 0.045, t, GREY_D, up=X)
    b.blob(T(2.58, 0.085), X * 0.012, 0.026, 0.026, t, CYAN, up=Z, n=8, k=5, mat=GLOWM)   # valve light
    # the filler pipe arches from the cap down the outer flank into the base band
    b.tube([T(2.56, 0, 0.07), T(2.66, 0, 0.20), T(2.52, 0, 0.33), T(2.20, 0, 0.315), T(1.80, 0, 0.30)], [0.03] * 5, t, GREY, k=18, n=8,
           mat=METAL)
    cy(b, T(2.24, 0, 0.31), Z * 0.035, 0.045, t, COPPER, n=8)
    # feed pipe into the pump block
    b.tube([T(1.86, 0.10, -0.24), T(1.90, 0.14, -0.31)], [0.04, 0.04], t, GREY_L, n=8, mat=METAL)
    glow(b, T(1.685, 0.21, 0), (0, 0.07, 0), 0.012, 0.012, t)
    if s < 0:                                                          # pressure gauge on the right tank
        cy(b, T(2.20, 0.262), X * 0.025, 0.075, t, GREY, n=14)
        cy(b, T(2.20, 0.292), X * 0.006, 0.058, t, WHITE, n=14, mat=ARMOR)
        bx(b, T(2.215, 0.30, -0.012), (0, -0.016, 0.02), 0.004, 0.006, t, L(0.7, 0.1, 0.08), up=X, n=6, e=4)

# ------------------------------------------------------------------ shoulder wheels
RW, RF, WY, FW = 0.41, 0.45, 0.155, 0.27   # .., fender half width     # tyre radius, fender radius, tyre half width

def arc(deg, r, y=0.0):
    a = radians(deg)
    return FC + V((r * cos(a), y, r * sin(a)))

def build_wheel(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    sh, wh = 'sh' + sfx, 'wheel' + sfx
    bone(sh, SH, SH + V((0, 0.3, 0)), 'chest', s)
    bone(wh, HUB, HUB + V((0, 0.25, 0)), sh, s)
    # tyre with chevron lugs, dark side walls
    lug = lambda t, th: 1 + 0.045 * ss(0.12, 0.3, sin(pi * t)) * (sin(th * 14 + 5.0 * abs(t - 0.5)) > 0.1)
    ys = (-WY, -WY * 0.92, -WY * 0.6, -WY * 0.2, WY * 0.2, WY * 0.6, WY * 0.92, WY)
    rs = (0.33, 0.385, RW - 0.012, RW, RW, RW - 0.012, 0.385, 0.33)
    b.tube([HUB + Y * y for y in ys], rs, wh, lambda t, th, co: RUBBER_L if lug(t, th) > 1.02 else RUBBER, n=56, up=X, mod=lug,
           mat=RUBBERM, capk=0.05)
    for sy in (1, -1):                                                 # rim, glowing ring, hub on each face
        cy(b, HUB + Y * sy * (WY + 0.005), Y * 0.012, 0.30, wh, GREY_D, up=X, n=24)
        P(b, [HUB + Y * sy * (WY + 0.012), HUB + Y * sy * (WY + 0.03)], [0.255, 0.255], wh, CYAN, up=X, e=2, n=24, bev=0, mat=GLOWM)
        cy(b, HUB + Y * sy * (WY + 0.03), Y * 0.022, 0.225, wh, GREY, up=X, n=24)
        cy(b, HUB + Y * sy * (WY + 0.05), Y * 0.03, 0.10, wh, GREY_L, up=X)
        for i in range(6):
            a = 2 * pi * i / 6
            rivet(b, HUB + Y * sy * (WY + 0.055) + (X * cos(a) + Z * sin(a)) * 0.175, Y * sy, wh, r=0.02)
    # fender: blue arch over the tyre with a hazard-striped crown and a grey frame
    A0, A1 = -14, 194
    degs = [A0 + (A1 - A0) * i / 30 for i in range(31)]
    ln = radians(A1 - A0) * RF

    P(b, [arc(d, RF) for d in degs], [(0.04, FW)] * 31, sh, BLUE, up=Y, e=6, n=24, bev=0.3)
    C0, C1, NS = 38, 142, 8                                            # hazard crown: strips with shifted stripes = diagonals
    cd = [C0 + (C1 - C0) * i / 40 for i in range(41)]
    for j in range(NS):
        y = (j + 0.5) / NS * 2 * (FW - 0.03) - (FW - 0.03)
        stripe = lambda t, th, co, j=j: BLK if floor(t * 7.0 + j * 0.33) % 2 else YEL
        b.tube([arc(d, RF + 0.03, y) for d in cd], [(0.022, (FW - 0.03) / NS)] * 41, sh, stripe, up=Y, e=8, n=8, capk=0.1)
    for y in (-FW, FW):                                # frame rails along both edges
        P(b, [arc(d, RF + 0.012, y) for d in degs], [(0.058, 0.03)] * 31, sh, GREY, up=Y, e=5, n=10, mat=METAL)
    for d in (A0 + 2, C0 - 3, C1 + 3, A1 - 2):                               # cross ribs: front lip, stripe borders, rear lip
        P(b, [arc(d, RF + 0.012, -FW - 0.01), arc(d, RF + 0.012, FW + 0.01)], [(0.035, 0.06)] * 2, sh, GREY, up=arc(d, 1) - FC, e=5,
          mat=METAL)
    for d in (A0 + 2, A1 - 2):
        for y in (-0.15, 0.15):
            rivet(b, arc(d, RF + 0.075, y), arc(d, 1) - FC, sh, r=0.025)
    # bracket from the shoulder axle up to the fender
    cy(b, (SH.x, 0.80, SH.z), (0, 0.10, 0), 0.12, sh, GREY_L)
    bx(b, (SH.x, 0.86, SH.z + 0.16), (0.12, 0, 0.0), 0.05, 0.13, sh, GREY, mat=METAL)
    # dark upper arm from the shoulder down to the wheel's inner hub
    P(b, [(SH.x, 0.80, SH.z - 0.05), (SH.x - 0.02, 0.82, 1.62), HUB + Y * -(WY + 0.06)], [(0.07, 0.10), (0.06, 0.09), (0.06, 0.10)], sh,
      GREY_D, up=X, e=4, mat=METAL)
    # yellow swing arm outside the wheel, from the fender's rear down to the hub, and its blue hinge block
    yo = WY + 0.12
    H = lambda dx, dz, dy=0.0: HUB + V((dx, yo + dy, dz))
    P(b, [H(-0.30, 0.42), H(-0.33, 0.20), H(-0.22, 0.02), H(0, 0)], [(0.03, 0.09), (0.03, 0.08), (0.03, 0.085), (0.03, 0.09)], sh, YEL,
      up=(0.3, 0, 1), e=5, n=12)
    cy(b, H(0, 0, 0.01), Y * 0.045, 0.135, sh, YEL, n=18, mat=ARMOR)
    bx(b, H(0, 0, 0.06), X * 0.08, 0.02, 0.012, sh, GREY_D, up=Y, mat=METAL, n=8, e=4)
    bx(b, H(-0.33, 0.34, 0.01), Z * 0.13, 0.10, 0.05, sh, BLUE, up=Y)
    for i in range(3):
        bx(b, H(-0.33, 0.29 + 0.05 * i, 0.065), X * 0.06, 0.012, 0.008, sh, BLUE_D, up=Y, n=8, e=4)
    # link from the blue hinge block inward to the upper arm, behind the tyre
    P(b, [H(-0.33, 0.44, -0.02), H(-0.40, 0.50, -0.25), (SH.x - 0.20, 0.80, SH.z - 0.10)], [(0.05, 0.05)] * 3, sh, GREY, e=4, mat=METAL)

# ------------------------------------------------------------------ legs
DZ = 0.24                       # everything above the legs is modelled this much lower than it ends up (see build)
HIP, ANK = V((0.0, 0.42, 1.18 + DZ)), V((-0.10, 0.56, 0.30))
L1, L2 = 0.63, 0.63
POLE = V((1, 0, 0.15))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.42, 0, -0.24))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th, HIP, KNEE, 'pelvis', s); bone(sh, KNEE, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td = (KNEE - HIP).normalized(); tf = td.cross(Y).normalized()
    sd = (ANK - KNEE).normalized(); sf = sd.cross(Y).normalized()
    # hip joint
    cy(b, HIP - Y * 0.02, (0, 0.15, 0), 0.16, th, GREY_D)
    cy(b, HIP + Y * 0.15, (0, 0.035, 0), 0.13, th, GREY)
    bx(b, HIP + Y * 0.19, tf * 0.07, 0.014, 0.012, th, GREY_D, up=Y, mat=METAL, n=8, e=4)
    # thigh: ribbed actuator under a hazard-striped front plate with a blue outer plate
    b.tube([HIP + td * 0.04, KNEE - td * 0.04], [0.125, 0.115], th, GREY_D, up=tf, k=14, n=14, mat=METAL,
           mod=lambda t, a: 1 + 0.08 * sin(t * pi * 6) ** 2)
    P(b, [HIP.lerp(KNEE, 0.10) + tf * 0.10, HIP.lerp(KNEE, 0.50) + tf * 0.13, HIP.lerp(KNEE, 0.92) + tf * 0.10],
      [(0.19, 0.09), (0.225, 0.11), (0.19, 0.09)], th, hazard((0, 0.8, 1), 0.22), up=tf, n=24, k=14)
    bx(b, HIP.lerp(KNEE, 0.52) + Y * 0.20 - tf * 0.0, td * 0.20, 0.11, 0.035, th, BLUE, up=Y)
    bx(b, HIP.lerp(KNEE, 0.50) - tf * 0.13, td * 0.16, 0.10, 0.03, th, BLUE_D, up=tf)
    for t in (0.16, 0.86):
        for dy in (-0.13, 0.13):
            rivet(b, HIP.lerp(KNEE, t) + tf * 0.20 + Y * dy, tf, th)
    # knee: axle with screw heads, blue knee guard
    cy(b, KNEE, (0, 0.19, 0), 0.125, sh, GREY)
    cy(b, KNEE, (0, 0.215, 0), 0.07, sh, GREY_L)
    for sy in (1, -1):
        bx(b, KNEE + Y * sy * 0.225, sd * 0.05, 0.012, 0.01, sh, GREY_D, up=Y, mat=METAL, n=8, e=4)
    P(b, [KNEE + sf * 0.12 - sd * 0.12, KNEE + sf * 0.185 + sd * 0.0, KNEE + sf * 0.15 + sd * 0.14],
      [(0.17, 0.04), (0.205, 0.06), (0.17, 0.045)], sh, BLUE, up=sf)
    # shin: dark strut, yellow greave with rivets, calf piston
    P(b, [KNEE + sd * 0.06, ANK - sd * 0.04], [(0.10, 0.11), (0.09, 0.10)], sh, GREY_D, up=sf, e=4, mat=METAL)
    P(b, [KNEE.lerp(ANK, 0.30) + sf * 0.09, KNEE.lerp(ANK, 0.60) + sf * 0.11, KNEE.lerp(ANK, 0.95) + sf * 0.08],
      [(0.16, 0.07), (0.185, 0.085), (0.15, 0.07)], sh, YEL, up=sf, n=20)
    bx(b, KNEE.lerp(ANK, 0.62) + Y * 0.165, sd * 0.13, 0.085, 0.03, sh, YEL_D, up=Y)
    bx(b, KNEE.lerp(ANK, 0.62) - Y * 0.165, sd * 0.13, 0.085, 0.03, sh, YEL_D, up=Y)
    cy(b, KNEE.lerp(ANK, 0.55) - sf * 0.14, sd * 0.17, 0.04, sh, GREY_L)
    for t in (0.38, 0.86):
        for dy in (-0.10, 0.10):
            rivet(b, KNEE.lerp(ANK, t) + sf * 0.16 + Y * dy, sf, sh)
    # ankle and clawed foot: joint, grey instep, two front claws and a heel claw
    a = ANK
    cy(b, a, (0, 0.17, 0), 0.10, ft, GREY)
    cy(b, a, (0, 0.19, 0), 0.05, ft, GREY_L)
    P(b, [(a.x - 0.10, a.y, 0.25), (a.x + 0.10, a.y, 0.21), (a.x + 0.26, a.y, 0.13)], [(0.15, 0.085), (0.17, 0.085), (0.16, 0.06)],
      ft, GREY, up=(0.3, 0, 1), mat=METAL)
    bx(b, (a.x + 0.02, a.y, 0.07), (0.16, 0, 0), 0.14, 0.07, ft, GREY_D, mat=METAL)
    P(b, [(a.x + 0.02, a.y, 0.33), (a.x + 0.17, a.y, 0.28), (a.x + 0.27, a.y, 0.19)], [(0.11, 0.03), (0.125, 0.035), (0.10, 0.03)],
      ft, YEL, up=(0.5, 0, 1))
    for dy, sp in ((-0.10, -0.07), (0.10, 0.07)):
        P(b, [(a.x + 0.16, a.y + dy, 0.10), (a.x + 0.36, a.y + dy + sp * 0.6, 0.10), (a.x + 0.50, a.y + dy + sp, 0.045)],
          [(0.075, 0.095), (0.07, 0.085), (0.045, 0.04)], ft, GREY_L, mat=METAL, e=4)
        bx(b, (a.x + 0.27, a.y + dy + sp * 0.3, 0.19), (0.07, sp * 0.3, -0.02), 0.06, 0.02, ft, GREY, mat=METAL)
    P(b, [(a.x - 0.10, a.y, 0.11), (a.x - 0.24, a.y, 0.09), (a.x - 0.34, a.y, 0.04)], [(0.10, 0.10), (0.085, 0.08), (0.05, 0.035)],
      ft, GREY_L, mat=METAL, e=4)

def build(b):
    build_torso(b)
    build_head(b)
    build_gun(b)
    for s in (1, -1):
        build_tank(b, s)
        build_wheel(b, s)
    for v in b.bm.verts:           # raise everything above the legs by DZ
        v.co.z += DZ
    for n, (h, t, p) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (h + Z * DZ, t + Z * DZ, p)
    for s in (1, -1):
        build_leg(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 26
STRIDE, DUTY = 0.50, 0.60

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.20, s=s, droop=18)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A heavy stomp: the hips roll over the standing leg, the folded wheels sway against the legs and bounce a
    little late, the tanks and the projector nod with each footfall."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    c = cos(w)                 # +1 when the left foot is farthest forward
    bob = cos(2 * (w - 0.6 * pi))
    fk = {
        'pelvis': (Rz(d(-4.0) * c) @ Rx(d(2.0) * sin(w - 0.3)), (0, 0.04 * sin(w - 0.3), -0.035 + 0.028 * bob)),
        'waist': (Rz(d(3.0) * c) @ Ry(d(1.5) * sin(2 * w)),),
        'chest': (Rz(d(4.0) * c) @ Rx(d(-2.0) * sin(w - 0.3)) @ Ry(d(2.0) + d(1.5) * sin(2 * w - 0.8)),),
        'head': (Rz(d(-4.0) * c),),
        'gun': (Ry(d(2.5) * sin(2 * w - 1.6)),),
        'nozzle': (Ry(0.0), tuple(GD * 0.012 * sin(2 * w - 2.2))),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['sh' + sfx] = (Ry(d(7.0) * s * c + d(2.5) * sin(2 * w - 1.8)),)
        fk['wheel' + sfx] = (Ry(d(10.0) * s * cos(w - 0.6)),)
        fk['tank' + sfx] = (Rx(d(1.5) * sin(2 * w - 1.9) * s) @ Ry(d(1.5) * sin(2 * w - 1.4)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), {}

F_ON, F_OFF = 8, 20            # pose frames between which the projector burns (half a second)

def attack(f):
    """Napalm Cone: brace (0-6: hips sink back, wheels swing up and back, the barrel is drawn in), thrust
    (6-8: chest pitches down, the barrel shoots out), burn (8-20, shaking), settle (20-26)."""
    d = radians
    br = curve([(0, 0, 's'), (5, 1, 's'), (7, 0.2, 'i'), (20, 0.25, 's'), (ATTACK_FRAMES, 0, 's')], f)       # brace
    th = curve([(0, 0, 's'), (6, 0, 's'), (8, 1, 'o'), (20, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)             # thrust
    on = curve([(F_ON - 1, 0, 's'), (F_ON + 1, 1, 's'), (F_OFF - 1, 1, 's'), (F_OFF + 1, 0, 's')], f)
    sk = on * sin(f * 2.4)     # recoil shudder while burning
    sk2 = on * sin(f * 3.1 + 1.0)
    fk = {
        'pelvis': (Ry(d(-4) * br + d(5) * th), (-0.10 * br + 0.05 * th - 0.012 * sk, 0, -0.06 * br - 0.07 * th)),
        'waist': (Ry(d(-5) * br + d(6) * th + d(0.6) * sk),),
        'chest': (Ry(d(-10) * br + d(6) * th + d(0.8) * sk2),),
        'head': (Ry(d(4) * br - d(9) * th),),
        'gun': (Ry(d(-8) * br + d(5) * th + d(1.0) * sk),),
        'nozzle': (Ry(0.0), tuple(GD * (-0.10 * br + 0.20 * th - 0.02 * sk2))),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['sh' + sfx] = (Ry(d(-20) * br - d(16) * th + d(1.5) * sk * s) @ Rx(d(-5) * s * th),)
        fk['wheel' + sfx] = (Ry(d(-60) * br + d(200) * th * curve([(8, 0, 's'), (20, 1, 's')], f)),)
        fk['tank' + sfx] = (Rx(d(1.2) * sk2 * s) @ Ry(d(3) * br - d(3) * th),)
    scales = {'nozzle': 1 + 0.25 * curve([(6, 0, 's'), (7.5, 1, 'i'), (10, 0, 'o')], f)}
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: the flame cone
S0, S1 = F_ON + 1.0, F_OFF + 1.0     # scene frames of the burn
REACH = 1.9                          # length of the cone along the barrel

def _muzzle():
    pb = bpy.data.objects['napalm_brawlerRig'].pose.bones['nozzle']
    m = pb.matrix
    dr = (m.to_3x3() @ V((0, 1, 0))).normalized()
    side = V((-dr.y, dr.x, 0)).normalized()
    return m.translation + dr * (pb.length * pb.scale.y + 0.03), dr, side, side.cross(dr)

def tongue(yaw, pitch, wob, freq, ph, ln=1.0, vert=False, floor_z=0.04):
    """One tongue of the fan: a segment from the muzzle that grows to the cone's length and waves about its own
    direction, so that it sweeps a flickering sheet (vert: it waves up and down instead of sideways)."""
    def seg(fr):
        m, dr, side, upv = _muzzle()
        grow = ss(S0 - 1.0, S0 + 2.0, fr) * (1 - 0.75 * ss(S1 - 1.5, S1 + 1.0, fr))
        wv = wob * sin(2 * pi * freq * fr + ph)
        ya, pi_ = radians(yaw + (0 if vert else wv)), radians(pitch + (wv if vert else 0.35 * wob * sin(4.1 * fr + ph)))
        dv = (dr + side * sin(ya) + upv * sin(pi_)).normalized()
        r = REACH * ln * max(grow, 0.03) * (0.88 + 0.12 * sin(5.3 * fr + 2 * ph))
        if dv.z < 0:
            r = min(r, (m.z - floor_z - 0.03 * (1 + sin(1.7 * fr + ph))) / -dv.z)        # the fire stops at the ground
        return m, m + dv * r
    return seg

def pool(y0, y1, r0, r1, turns, ph, z0=0.03):
    """Fire lying on the ground: a radial segment under the cone that sweeps across the fan."""
    def seg(fr):
        m, dr, side, upv = _muzzle()
        fw = V((dr.x, dr.y, 0)).normalized()
        sd = V((-fw.y, fw.x, 0))
        base = V((m.x, m.y, z0 + 0.004 * (fr - S0)))     # rising a little: coplanar transparent layers render black
        ya = radians(y0 + (y1 - y0) * (0.5 + 0.5 * sin(2 * pi * turns * (fr - S0) / (S1 - S0) + ph)))
        dv = fw * cos(ya) + sd * sin(ya)
        return base + dv * r0, base + dv * r1
    return seg

def trails():
    out = []
    # the kit multiplies a trail's colour by 2.2 and the sheets add up, so the brief's hot orange (FIRE) would clip to
    # yellow-white: the sheets are darker shades of it, and only the short core is bright
    body = tuple(c * 0.42 for c in FIRE)
    hot = (0.85, 0.42, 0.08)
    deep = (0.42, 0.09, 0.012)
    for i, yaw in enumerate((-34, -17, 0, 17, 34)):                   # the fan seen from above
        out.append(dict(seg=tongue(yaw, 2 - abs(yaw) * 0.05, 10.0, 0.36 + 0.05 * (i % 3), 1.7 * i, floor_z=0.04 + 0.03 * i), window=(S0 - 1.5, S1 + 1.5),
                        reach=1.0, sparks=0.10, fade=3.0, spark_size=1.6, color=body))
    for i, yaw in enumerate((-24, 0, 24)):                            # upright sheets, so the cone has height
        out.append(dict(seg=tongue(yaw, 5, 11.0, 0.41 + 0.06 * i, 2.3 * i + 0.5, vert=True), window=(S0 - 1.5, S1 + 1.5),
                        reach=1.0, sparks=0.16, fade=2.6, spark_size=1.3, color=body))
    for i, yaw in enumerate((-7, 7)):                                 # short, hotter core
        out.append(dict(seg=tongue(yaw, 0, 7.0, 0.55, 3.0 * i, ln=0.45), window=(S0 - 1.5, S1 + 1.0), reach=1.0, sparks=0,
                        fade=2.2, color=hot))
    out.append(dict(seg=tongue(0, 0, 6.0, 0.5, 1.0, ln=0.4, vert=True), window=(S0 - 1.5, S1 + 1.0), reach=1.0, sparks=0, fade=2.2,
                    color=hot))
    for i in range(2):                                                # burning ground under the cone
        out.append(dict(seg=pool(-36, 36, 0.7, 1.9, 2.5, pi * i, 0.03 + 0.013 * i), window=(S0 + 1.0, S1 + 3.0), reach=1.0, sparks=0.22, fade=6.0,
                        color=deep, spark_size=1.4))
    return out

def fire_bloom(path):
    """The kit's bloom, limited to saturated warm pixels (the fire and the pilot flame): the stock one also blooms
    the cyan lights and the highlights of the yellow plates."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = a * np.clip((r - 0.90) / 0.10, 0, 1) * (bl < 0.62 * r) * (g > 0.30 * r)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow_ = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.4), (16, 0.4), (40, 0.3)))
    Image.fromarray((np.clip(a + glow_, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = fire_bloom
_stage = unitkit.stage

def stage():
    """The kit's stage with more transparent bounces: seen edge-on the flame sheets stack dozens of layers, and
    past the default limit Cycles renders them black."""
    cam = _stage()
    bpy.context.scene.cycles.transparent_max_bounces = 1024
    return cam

unitkit.stage = stage
_aim = unitkit.aim

def aim(cam, direction, target, scale):
    """The kit's framing, moved forward and widened while the Attack clip plays: the cone reaches 2 m beyond the
    muzzle, which the stock frame (fitted to the rest pose) cuts off."""
    ad = bpy.data.objects['napalm_brawlerRig'].animation_data
    if ad and ad.action and ad.action.name == 'Attack':
        target, scale = V(target) + V((0.75, 0, -0.15)), scale * 1.2
    return _aim(cam, direction, target=target, scale=scale)

unitkit.aim = aim

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose: the weight shifts from leg to leg, the chest heaves, the trunk and
    the head scan left and right with the projector following late, the folded wheels rock on their shoulders,
    the tanks slosh, and once per loop the nozzle is pumped in and out twice (frames 26-44). Feet planted."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    sway, breath = sin(w), 0.5 - 0.5 * cos(2 * w)
    pump = curve([(0, 0, 's'), (26, 0, 's'), (30, -1, 's'), (33, 1, 'o'), (36, -0.7, 's'), (39, 0.7, 'o'), (44, 0, 's'),
                  (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(-3.0) * sway), (0, 0.06 * sway, -0.045 * breath)),
        'waist': (Rx(d(1.5) * sway) @ Rz(d(5.0) * sway),),
        'chest': (Rx(d(1.5) * sway) @ Rz(d(8.0) * sway) @ Ry(d(-3.0) * breath),),
        'head': (Rz(d(14.0) * osc(w, 0.4)),),
        'gun': (Ry(d(4.0) * osc(w, 1.2) - d(3.0) * abs(pump)),),
        'nozzle': (Ry(0.0), tuple(GD * 0.08 * pump)),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        ph = 0.0 if s > 0 else 0.9
        fk['sh' + sfx] = (Ry(d(6.0) * osc(w, 1.0 + ph)),)
        fk['wheel' + sfx] = (Ry(d(22.0) * osc(w, 1.7 + ph)),)
        fk['tank' + sfx] = (Rx(d(2.5) * s * osc(2 * w, 0.9)) @ Ry(d(3.0) * osc(2 * w, 1.6 + ph)),)
    return fk, planted, {}

UNIT = dict(
    slug='napalm_brawler',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/napalm_brawler_idle.png',
    describe='a stocky yellow and blue two-legged flamethrower mech with two yellow fuel tanks on its back, two big rubber wheels folded up on its shoulders under hazard-striped fenders, cyan goggle eyes and one thick flamethrower nozzle under its chest',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, yellow and black hazard stripes, dark grey gunmetal joints, black rubber tyres, rusty scorched nozzle, glowing cyan lights.',
    materials=MATS,
    build=build,
    limb_bones=('thigh', 'shin', 'foot', 'sh', 'wheel'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FIRE, trails=trails()),
)
run(UNIT, __file__)
