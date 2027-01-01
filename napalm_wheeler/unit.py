"""Pyre Outrider (Automaton Directorate): a low armoured trike, the folded form of the Pyre Brawler. One front
wheel on a bronze fork, two rear wheels under hazard-striped fenders, two steel fuel tanks lying on the rear deck
and the napalm emitter's long barrel running forward out of the nose over the front wheel.
Run: ../kit/unit.sh napalm_wheeler stills clip=Walk clip=Attack

All three tyres carry 20 tread blocks and every wheel face is five-fold symmetric, so a drive loop that turns the
wheels by two fifths of a turn is seamless. Tyres and wheel faces are never painted (paint=False): a paint-over
would differ from lug to lug and pop at every loop."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import floor

YEL = L(0.95, 0.67, 0.17); YEL_L = L(0.99, 0.77, 0.27); YEL_D = L(0.72, 0.48, 0.11)
BLUE = L(0.27, 0.39, 0.60); BLUE_L = L(0.37, 0.50, 0.70); BLUE_D = L(0.16, 0.24, 0.40)
GREY = L(0.30, 0.30, 0.31); GREY_L = L(0.50, 0.51, 0.52); GREY_D = L(0.14, 0.14, 0.15)
STEEL = L(0.42, 0.43, 0.44); STEEL_L = L(0.56, 0.57, 0.58)
BLK = L(0.09, 0.09, 0.10); RUBBER = L(0.15, 0.14, 0.13); RUBBER_L = L(0.30, 0.28, 0.26)
RUST = L(0.46, 0.29, 0.19); COPPER = L(0.62, 0.42, 0.24); BRONZE = L(0.50, 0.38, 0.24); BRONZE_D = L(0.34, 0.26, 0.17)
CYAN = L(0.10, 0.85, 0.95); WHITE = L(0.85, 0.85, 0.80)
FIRE = (1.0, 0.45, 0.08)
ARMOR, METAL, GLOWM, RUBBERM, FLAMEM, WHEELM = range(6)
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.35),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=2.0, rough=0.3),
    dict(name='Rubber', rough=0.85, coat=0.0, metallic=0.0, paint=False),
    dict(name='Pilot', color=FIRE, emit=3.0, rough=0.4),
    dict(name='WheelMetal', rough=0.42, coat=0.05, metallic=0.8, paint=False),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ primitives (as in ../napalm_brawler/unit.py)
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

def disc(b, c, half, r, bn, col, up=None, mat=METAL, n=16):
    """A thin flat disc (cy's bevel would turn it inside out)."""
    c, half = V(c), V(half)
    P(b, [c - half, c + half], [r, r], bn, col, up=half.orthogonal() if up is None else up, e=2, hard=50, bev=0, mat=mat, n=n, capk=0.01)

def rivet(b, p, nrm, bn, r=0.02, col=GREY_L, mat=METAL):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=mat)

def glow(b, c, half, a, bb, bn, up=Z):
    bx(b, c, half, a, bb, bn, CYAN, up=up, mat=GLOWM, n=8, e=4)

def hazard(axis, period, base=YEL):
    """Yellow and black warning stripes across `axis` (world direction), `period` metres per pair."""
    axis = V(axis).normalized()
    return lambda t, th, co: BLK if floor(co.dot(axis) / (period / 2)) % 2 else base

# ------------------------------------------------------------------ layout
RW = 0.56                               # tyre radius, the same on all three wheels
RIM = 0.35                              # radius of the wheel face inside the tyre
KR = RIM / 0.32                         # the wheel face was drawn for a 0.32 rim
KF = (RW + 0.12) / 0.565                # the fender was drawn for a crown 0.565 over the hub
NLUG, NSYM = 20, 5                      # tread lugs per tyre, symmetry of a wheel face
WF, WR = 0.29, 0.31                     # half width of the front tyre, of a rear tyre
FH = V((1.70, 0, RW))                   # front hub
RH = V((-1.00, 0.98, RW))               # left rear hub
AX = V((-1.00, 0, RW))                  # middle of the rear axle: the hull pitches about it
PV = V((0.66, 0, 0.80))                 # fork pivot on the hull
LIFT = 0.26                             # the upper works are modelled this much lower than they end up (see build)
WY = 1.22                               # hull and deck are widened by this factor after they are built
GS = 1.2                                # the emitter is scaled by this factor about its mount
RZ = 0.06                               # extra height of the cab roof over the first draft
G0 = V((0.74, 0, 1.02)); GN = G0 + X * 0.48 * GS; MUZ = G0 + X * 1.26 * GS   # emitter: mount, barrel start, muzzle (before LIFT)
TKC = V((-0.78, 0.37 * WY, 1.34)); TKL, TKR = 0.50, 0.23   # tank centre, half length, radius

def build_frame(b):
    h = 'hull'
    b.side = 1
    # frame: dark keel, rear axle, blue belly skid under the nose
    bx(b, (-0.12, 0, 0.62), (0.90, 0, 0), 0.40, 0.25, h, GREY_D, mat=METAL)
    cy(b, AX, (0, RH.y - WR, 0), 0.09, h, GREY)
    bx(b, (0.42, 0, 0.36), (0.26, 0, 0), 0.36, 0.09, h, BLUE_D)
    for i in range(3):
        for sy in (1, -1):
            bx(b, (0.30 + 0.09 * i, sy * 0.365, 0.36), (0, 0, 0.05), 0.012, 0.012, h, BLK, up=Y, n=8, e=4)
    for s in (1, -1):
        b.side = s
        # fork pivot housing
        cy(b, PV + Y * (WF + 0.02), (0, 0.05, 0), 0.20, h, GREY)
        # drum motor ahead of the rear wheel, with a glowing ring
        cy(b, (-0.24, 0.58, 0.52), (0, 0.10, 0), 0.155, h, GREY)
        P(b, [(-0.24, 0.675, 0.52), (-0.24, 0.692, 0.52)], [0.125, 0.125], h, CYAN, up=X, e=2, n=18, bev=0, mat=GLOWM)
        cy(b, (-0.24, 0.70, 0.52), (0, 0.02, 0), 0.10, h, GREY_L)
        bx(b, (-0.24, 0.725, 0.52), (0.07, 0, 0.02), 0.012, 0.008, h, GREY_D, up=Y, mat=METAL, n=8, e=4)
        # trailing arm from the keel to the rear hub
        P(b, [(-0.30, 0.42, 0.50), (-0.60, 0.50, 0.46), RH - Y * (WR + 0.05)], [(0.07, 0.05), (0.07, 0.05), (0.08, 0.05)], h, GREY_D,
          up=Y, e=4, mat=METAL)
        # foot step on two struts
        bx(b, (0.10, 0.72, 0.27), (0.12, 0, 0), 0.08, 0.02, h, GREY, mat=METAL)
        for x in (0.03, 0.17):
            b.tube([(x, 0.40, 0.46), (x, 0.60, 0.33), (x, 0.68, 0.275)], [0.016] * 3, h, GREY_L, n=6, mat=METAL)
        bx(b, (RH.x, RH.y - WR - 0.08, RW + 0.52), (0, 0.10, 0), 0.12, 0.035, h, GREY_D, mat=METAL)      # fender bracket
    b.side = 1

def build_hull(b):
    h = 'hull'
    b.side = 1
    bone('root', (0, 0, 0), (0.4, 0, 0), None)
    bone(h, AX - Z * LIFT, AX - Z * LIFT + X * 0.6, 'root')
    # armoured hull: yellow shell tapering into the nose
    shade = lambda t, th, co: mix(YEL_D, mix(YEL, YEL_L, ss(0.9, 1.2, co.z)), ss(0.60, 0.72, co.z))
    P(b, [(-0.36, 0, 0.92), (0.20, 0, 0.92), (0.64, 0, 0.89), (0.96, 0, 0.88)],
      [(0.53, 0.36), (0.55, 0.37), (0.46, 0.30), (0.31, 0.18)], h, shade, e=5, n=28, bev=0.22)
    bx(b, (-0.40, 0, 0.92), (0.03, 0, 0), 0.47, 0.31, h, GREY_D, mat=METAL)            # rear bulkhead
    # gun bay: dark slot in the nose between the blue prongs
    bx(b, (0.86, 0, 1.02), (0.16, 0, 0), 0.115, 0.15, h, GREY_D, mat=METAL)
    for s in (1, -1):
        b.side = s
        # blue prongs running from the cab roof down the hood to the nose tip
        P(b, [(0.10, 0.17, 1.295), (0.52, 0.19, 1.24), (0.86, 0.19, 1.125), (1.04, 0.17, 0.99)],
          [(0.075, 0.035), (0.075, 0.04), (0.07, 0.04), (0.055, 0.05)], h, BLUE, up=(0.3, 0, 1), e=5)
        P(b, [(0.92, 0.17, 1.07), (1.06, 0.17, 0.94), (1.04, 0.17, 0.78)], [(0.055, 0.03), (0.055, 0.035), (0.045, 0.03)], h, BLUE_L,
          up=X)
        # blue flank door with a glowing slit, hinge blocks, rivets
        P(b, [(-0.26, 0.545, 0.92), (0.02, 0.565, 0.92), (0.30, 0.55, 0.90)], [(0.32, 0.035), (0.34, 0.04), (0.30, 0.035)], h, BLUE,
          up=Y, e=6)
        bx(b, (0.02, 0.59, 1.14), (0.13, 0, 0), 0.05, 0.025, h, BLUE_L, up=Y)
        glow(b, (0.02, 0.615, 1.115), (0.10, 0, 0), 0.016, 0.012, h, up=Y)
        bx(b, (-0.12, 0.61, 0.80), (0.05, 0, 0), 0.025, 0.012, h, GREY_D, up=Y, mat=METAL, n=8, e=4)
        for z in (0.70, 0.78):
            bx(b, (0.33, 0.58, z), (0.035, 0, 0), 0.03, 0.03, h, GREY, up=Y, mat=METAL)
        for p in ((-0.24, 0.585, 1.17), (0.28, 0.59, 1.13), (-0.24, 0.585, 0.66), (0.20, 0.59, 0.66)):
            rivet(b, p, Y, h)
        # yellow cheek plate with a hazard panel, headlight pod
        P(b, [(0.38, 0.52, 0.88), (0.66, 0.47, 0.87), (0.94, 0.32, 0.87)], [(0.25, 0.03), (0.22, 0.035), (0.12, 0.03)], h, YEL_L,
          up=(0.25, 1, 0.1), e=6)
        bx(b, (0.53, 0.548, 0.70), (0.13, -0.024, 0), 0.07, 0.022, h, hazard((1, 0, 1), 0.13), up=(0.15, 1, 0), n=24, k=16)
        for p in ((0.42, 0.545, 1.08), (0.70, 0.495, 1.04), (0.92, 0.36, 0.96), (0.92, 0.36, 0.78)):
            rivet(b, p, (0.3, 1, 0.1), h)
        cy(b, (0.80, 0.345, 1.03), (0.10, 0, -0.012), 0.08, h, BLUE, mat=ARMOR)
        cy(b, (0.905, 0.345, 1.018), (0.012, 0, 0), 0.066, h, GREY_L)
        b.blob((0.92, 0.345, 1.016), (0, 0.054, 0), 0.054, 0.02, h, CYAN, up=X, n=12, k=6, mat=GLOWM)
        glow(b, (0.985, 0.25, 0.80), (0, 0.035, 0), 0.008, 0.02, h, up=X)                 # marker light on the nose tip
    b.side = 1
    # roof: sensor block with its eye, vent grille behind it
    P(b, [(0.06, 0, 1.25 + RZ), (0.26, 0, 1.25 + RZ), (0.42, 0, 1.22 + RZ)], [(0.13, 0.035), (0.13, 0.035), (0.09, 0.025)], h, YEL_L, up=(0.1, 0, 1))
    bx(b, (0.30, 0, 1.305 + RZ), (0.075, 0, -0.005), 0.065, 0.04, h, YEL)
    cy(b, (0.385, 0, 1.30 + RZ), (0.012, 0, 0), 0.036, h, GREY_D, n=10)
    b.blob((0.398, 0, 1.30 + RZ), (0, 0.027, 0), 0.027, 0.012, h, CYAN, up=X, n=10, k=5, mat=GLOWM)
    bx(b, (-0.17, 0, 1.235 + RZ), (0.13, 0, 0), 0.15, 0.02, h, GREY, mat=METAL)
    for i in range(5):
        bx(b, (-0.26 + 0.045 * i, 0, 1.258 + RZ), (0, 0.12, 0), 0.012, 0.006, h, BLK, n=8, e=4)
    bx(b, (0.02, -0.27, 1.245 + RZ), (0.05, 0, 0), 0.04, 0.03, h, GREY, mat=METAL)             # small roof box with a light
    glow(b, (0.075, -0.27, 1.25 + RZ), (0, 0.025, 0), 0.006, 0.014, h, up=X)

def build_deck(b):
    """Rear deck: engine block between the wheels, pump with a round hatch, tank cradles, tail lights."""
    h = 'hull'
    b.side = 1
    bx(b, (-0.78, 0, 0.80), (0.42, 0, 0), 0.40, 0.22, h, GREY, mat=METAL)
    bx(b, (-0.70, 0, 1.06), (0.26, 0, 0), 0.17, 0.07, h, GREY_D, mat=METAL)
    cy(b, (-0.58, 0, 1.15), (0, 0, 0.03), 0.12, h, GREY_L, up=X)
    cy(b, (-0.58, 0, 1.19), (0, 0, 0.018), 0.08, h, GREY, up=X)
    bx(b, (-0.92, 0, 1.15), (0.08, 0, 0), 0.11, 0.035, h, GREY, mat=METAL)
    for sy in (1, -1):                                  # U pipes from the pump block to the tanks
        b.tube([(-0.95, sy * 0.05, 1.17), (-0.95, sy * 0.07, 1.36), (-0.95, sy * 0.16, 1.42), (-0.95, sy * 0.22, 1.40)],
               [0.028] * 4, h, GREY_L, k=12, n=8, mat=METAL)
    bx(b, (-1.22, 0, 0.74), (0.03, 0, 0), 0.36, 0.14, h, GREY_D, mat=METAL)              # tail plate
    for s in (1, -1):
        b.side = s
        for x in (-1.06, -0.50):                        # cradles
            P(b, [(x, 0.37, 0.98), (x, 0.37, TKC.z - 0.13)], [(0.20, 0.035), (0.24, 0.035)], h, GREY_D, up=X, mat=METAL, e=5)
        glow(b, (-1.255, 0.22, 0.78), (0, 0.07, 0), 0.008, 0.035, h, up=X)               # tail light
        b.tube([(-0.36, 0.42, 0.70), (-0.60, 0.415, 0.72), (-0.68, 0.415, 0.86), (-0.95, 0.415, 0.88)], [0.012] * 4, h, CYAN, n=6,
               mat=GLOWM)                               # glowing conduit along the engine block

def build_tank(b, s):
    b.side = s
    t = 'tank.L' if s > 0 else 'tank.R'
    bone(t, TKC - X * TKL, TKC + X * TKL, 'hull', s)
    T = lambda x, y=0.0, z=0.0: TKC + V((x, y, z))
    shade = lambda u, th, co: mix(STEEL, STEEL_L, ss(1.2, 1.42, co.z))
    xs = (-TKL, -TKL + 0.04, -TKL + 0.12, TKL - 0.12, TKL - 0.04, TKL)
    b.tube([T(x) for x in xs], [0.11, 0.165, TKR, TKR, 0.165, 0.11], t, shade, k=18, n=20, mat=METAL, capk=0.3)
    for x in (-0.30, 0.30):                                            # rusty straps with a buckle
        cy(b, T(x), X * 0.05, TKR + 0.012, t, mix(RUST, GREY_D, 0.45), n=20)
        bx(b, T(x, 0, TKR + 0.014), X * 0.03, 0.045, 0.012, t, GREY_D, mat=METAL)
    cy(b, T(-TKL - 0.03), X * 0.03, 0.075, t, GREY_L)                   # rear valve
    cy(b, T(TKL + 0.03), X * 0.035, 0.07, t, GREY_L)                   # outlet union
    # feed hose: out of the front end, down along the hull's rear corner into the flank
    hose = lambda u, co: [(t, 1 - ss(0.25, 0.85, u)), ('hull', ss(0.25, 0.85, u))]
    b.tube([T(TKL + 0.05), T(TKL + 0.16, 0.02, -0.02), T(TKL + 0.20, 0.12, -0.16), T(TKL + 0.18, 0.175, -0.30), (-0.30, 0.53 * WY, 0.92)],
           [0.05] * 5, hose, GREY_D, k=18, n=10, mat=METAL)
    cy(b, (-0.32, 0.565 * WY, 0.93), (0.035, -0.02, 0.01), 0.065, 'hull', COPPER, n=10)
    if s < 0:                                                          # pressure gauge on the right tank's flank
        o = V((0, 0.8, 0.6)).normalized()
        c = T(0.0) + o * TKR
        cy(b, c, o * 0.022, 0.07, t, GREY, n=14)
        disc(b, c + o * 0.026, o * 0.005, 0.054, t, WHITE, n=14, mat=ARMOR)
        bx(b, c + o * 0.034 + X * 0.012, X * 0.02 + Z * 0.012, 0.004, 0.006, t, L(0.7, 0.1, 0.08), up=o, n=6, e=4)
        b.tube([c + o * 0.01 - X * 0.07, c - X * 0.12 + o * 0.03, T(-0.20) + o * (TKR + 0.02)], [0.012] * 3, t, COPPER, n=6, mat=METAL)

def wheel(b, hub, hw, bn, faces=(1, -1)):
    """Fat tyre with 20 raised chevron tread blocks about a Y axle and a five-spoke face with a glowing ring on the
    given sides."""
    block = lambda t, th: ss(0.16, 0.26, sin(pi * t)) * (sin(th * NLUG + 9.0 * abs(t - 0.5)) > -0.3) * (abs(t - 0.5) > 0.022)
    lug = lambda t, th: 1 + 0.07 * block(t, th)
    ys = (-hw, -hw * 0.97, -hw * 0.86, -hw * 0.62, -hw * 0.25, hw * 0.25, hw * 0.62, hw * 0.86, hw * 0.97, hw)
    RT = RW / 1.07                       # the blocks stand 7% proud and their tips roll on the ground
    rs = (RIM + 0.01, RIM + 0.07, RT - 0.075, RT - 0.02, RT, RT, RT - 0.02, RT - 0.075, RIM + 0.07, RIM + 0.01)
    b.tube([hub + Y * y for y in ys], rs, bn, lambda t, th, co: RUBBER_L if lug(t, th) > 1.035 else RUBBER, n=160, up=X, mod=lug,
           mat=RUBBERM, capk=0.05)
    for sy in faces:
        F = lambda d: hub + Y * sy * (hw + d)
        disc(b, F(-0.01), Y * 0.02, RIM, bn, GREY_D, up=X, n=30, mat=WHEELM)                  # dish
        P(b, [F(0.012), F(0.022)], [0.27 * KR, 0.27 * KR], bn, CYAN, up=X, e=2, n=30, bev=0, mat=GLOWM, capk=0.01)   # glowing ring: only its rim shows
        disc(b, F(0.024), Y * 0.008, 0.25 * KR, bn, L(0.20, 0.23, 0.27), up=X, n=30, mat=WHEELM)
        lip = [F(0.012) + (X * cos(2 * pi * i / 30) + Z * sin(2 * pi * i / 30)) * 0.305 * KR for i in range(31)]
        b.tube(lip, [(0.026, 0.028)] * 31, bn, GREY, up=Y, n=8, e=3, mat=WHEELM, caps=(False, False))   # rim lip: a hoop
        for i in range(NSYM):
            a = 2 * pi * i / NSYM
            d = X * cos(a) + Z * sin(a)
            bx(b, F(0.040) + d * 0.19 * KR, d * 0.125 * KR, 0.05, 0.018, bn, GREY_L, up=Y, mat=WHEELM, n=8, e=4)
            rivet(b, F(0.060) + d * 0.25 * KR, Y * sy, bn, r=0.02, mat=WHEELM)
            a2 = a + pi / NSYM
            rivet(b, F(0.085) + (X * cos(a2) + Z * sin(a2)) * 0.08, Y * sy, bn, r=0.016, col=GREY_D, mat=WHEELM)
            rivet(b, F(0.025) + (X * cos(a2) + Z * sin(a2)) * 0.29 * KR, Y * sy, bn, r=0.018, mat=WHEELM)   # rim bolts between the spokes
        cy(b, F(0.06), Y * 0.035, 0.125, bn, GREY_L, up=X, mat=WHEELM, n=20, capk=0.08)
        cy(b, F(0.10), Y * 0.02, 0.06, bn, GREY, up=X, mat=WHEELM, n=12)

def build_rear(b, s):
    """A rear wheel and its fender: an angular yellow arch with a hazard-striped front apron."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    wh, fd = 'wheel' + sfx, 'fender' + sfx
    bone(wh, RH, RH + Y * 0.25, 'root', s)
    bone(fd, V((RH.x, RH.y - 0.25, RW + 0.5)), V((RH.x, RH.y + 0.05, RW + 0.5)), 'hull', s)
    wheel(b, RH, WR, wh, faces=(1,))
    cy(b, RH - Y * (WR + 0.02), Y * 0.03, 0.18, 'hull', GREY)           # inner hub carrier
    FW = WR + 0.05
    F = lambda dx, dz, y=0.0: RH + V((dx * KF, y, dz * KF))
    # the arch is a polygon: front apron, flat crown, long sloped tail
    prof = [F(0.56, 0.12), F(0.50, 0.40), F(0.30, 0.565), F(-0.30, 0.565), F(-0.56, 0.42), F(-0.68, 0.24)]
    P(b, prof, [(0.055, FW)] * len(prof), fd, YEL, up=Y, e=7, n=20, bev=0.3, hard=20)
    for y in (FW - 0.02, -FW + 0.02):                                   # side skirts: the fender is a box, not a bent sheet
        P(b, [RH + (p - RH) * 0.86 + Y * y for p in prof], [(0.11, 0.025)] * len(prof), fd, YEL if y > 0 else YEL_D, up=Y, e=6, n=12)
    # hazard stripes on the front slope: strips with shifted stripes make diagonals
    NS = 6
    nf = V((0.165, 0, 0.20)).normalized()
    p0, p1 = F(0.49, 0.41) + nf * 0.04, F(0.31, 0.56) + nf * 0.04
    for j in range(NS):
        y = ((j + 0.5) / NS * 2 - 1) * (FW - 0.03)
        stripe = lambda t, th, co, j=j: BLK if floor(t * 3.0 + j * 0.34) % 2 else YEL_L
        b.tube([p0 + Y * y, p1 + Y * y], [(0.012, (FW - 0.03) / NS)] * 2, fd, stripe, up=Y, e=8, n=8, capk=0.1, k=13)
    # hazard panel on the outer face of the apron, as on the game picture
    P(b, [F(0.555, 0.14, FW), F(0.50, 0.38, FW)], [(0.065, 0.014)] * 2, fd, hazard((1, 0, 1), 0.13), up=Y, e=6, n=24, bev=0, k=14)
    bx(b, F(-0.36, 0.60) + Z * 0.012, X * 0.11, 0.20, 0.014, fd, GREY, mat=METAL)                         # grey plate on the crown's rear
    for dx in (-0.43, -0.29):
        for y in (-0.10, 0.10):
            rivet(b, F(dx, 0.615, y * 1.6) + Z * 0.014, Z, fd, r=0.02)
    for dx, dz in ((0.24, 0.57), (-0.22, 0.57), (0.52, 0.20), (-0.60, 0.33)):
        rivet(b, F(dx, dz, FW + 0.005), Y, fd, r=0.022)
    glow(b, F(-0.70, 0.23), (0, FW - 0.06, 0), 0.008, 0.03, fd, up=(1, 0, 0.5))                # tail light on the fender's tip

def build_fork(b):
    """Front wheel, the bronze fork that carries it and the two shock struts."""
    b.side = 1
    bone('wheel.F', FH, FH + Y * 0.25, 'root')
    bone('fork', FH, PV, 'root')
    wheel(b, FH, WF, 'wheel.F')
    fk = 'fork'
    yo = WF + 0.085
    dr = (PV - FH).normalized()
    up = dr.cross(Y).normalized()
    for s in (1, -1):
        b.side = s
        A = lambda t, u=0.0, y=0.0: FH.lerp(PV, t) + up * u + Y * (yo + y)
        P(b, [A(-0.04), A(0.30), A(0.70), A(1.0)], [(0.11, 0.045), (0.09, 0.04), (0.10, 0.04), (0.13, 0.045)], fk, BRONZE, up=Y, e=5,
          n=14)
        bx(b, A(0.50, 0, 0.042), dr * 0.18, 0.04, 0.006, fk, BRONZE_D, up=Y, n=8, e=4)        # lightening slot
        cy(b, A(0.0, 0, 0.04), Y * 0.04, 0.15, fk, BRONZE, n=18)                             # hub cap
        cy(b, A(0.0, 0, 0.09), Y * 0.02, 0.08, fk, GREY_L)
        cy(b, A(1.0, 0, 0.055), Y * 0.035, 0.17, fk, BRONZE, n=18)                             # pivot disc
        bx(b, A(1.0, 0, 0.095), dr * 0.09, 0.016, 0.008, fk, GREY_D, up=Y, mat=METAL, n=8, e=4)
        # shock strut: from a lug on the blade up under the cheek plate
        lo, hi = A(0.34, 0.07, 0.04), V((0.84, yo + 0.03, 1.08))
        cy(b, lo, Y * 0.04, 0.065, fk, GREY)
        cy(b, lo.lerp(hi, 0.30), (hi - lo) * 0.30, 0.034, fk, STEEL_L)
        cy(b, lo.lerp(hi, 0.78), (hi - lo) * 0.24, 0.065, fk, BRONZE)
    b.side = 1
    cy(b, FH, Y * (yo + 0.02), 0.055, fk, GREY_D)                                              # axle

def build_gun(b):
    """Napalm emitter: receiver in the gun bay, a long barrel with a vented muzzle shroud, pilot flame."""
    b.side = 1
    g, nz = 'gun', 'nozzle'
    bone(g, G0, GN, 'hull'); bone(nz, GN, MUZ, g)
    A = lambda d, u=0.0, y=0.0: G0 + X * d + Z * u + Y * y
    P(b, [A(0.0), A(0.22), A(0.40)], [(0.10, 0.10), (0.10, 0.10), (0.075, 0.08)], g, GREY, mat=METAL, e=4)
    bx(b, A(0.20, 0.115), X * 0.10, 0.035, 0.03, g, BRONZE_D, mat=METAL)                 # sight block on the receiver
    glow(b, A(0.305, 0.12), (0, 0.016, 0), 0.006, 0.014, g, up=X)
    for s in (1, -1):
        b.side = s
        cy(b, A(0.30, -0.02, 0.10), X * 0.10, 0.03, g, GREY_L)                           # side cylinders
    b.side = 1
    cy(b, A(0.44), X * 0.04, 0.085, g, GREY_L)                                           # collar the barrel slides in
    cy(b, A(0.53), X * 0.02, 0.07, nz, GREY)
    cy(b, A(0.74), X * 0.26, 0.048, nz, GREY_L)                                          # barrel
    cy(b, A(0.80), X * 0.025, 0.062, nz, GREY)
    P(b, [A(0.98), A(1.01), A(1.23), A(1.26)], [0.062, 0.078, 0.078, 0.066], nz, RUST, e=2, n=18, hard=50, bev=0, mat=METAL)
    disc(b, A(1.263), X * 0.006, 0.05, nz, BLK)                                            # bore
    for i in range(6):                                                                   # vent slots of the shroud
        a = 2 * pi * (i + 0.5) / 6
        o = Y * cos(a) + Z * sin(a)
        for d in (1.07, 1.17):
            b.blob(A(d) + o * 0.077, X * 0.03, 0.03, 0.008, nz, BLK, up=o, n=6, k=4, mat=METAL)
    # pilot line beside the barrel (the front tyre runs right under it) with its small flame
    b.tube([A(0.40, -0.03, 0.085), A(0.80, -0.03, 0.095), A(1.24, -0.03, 0.10), A(1.30, -0.03, 0.09), A(1.31, -0.03, 0.06)],
           [0.013] * 5, lambda t, co: [('gun', 1.0)] if t < 0.1 else [('nozzle', 1.0)], COPPER, k=14, n=8, mat=METAL)
    b.tube([A(1.312, -0.03, 0.055), A(1.325, -0.03, 0.03), A(1.335, -0.03, 0.0)], [0.016, 0.013, 0.002], nz, FIRE, n=8, k=6, mat=FLAMEM)

ANTS = ((-0.02, 0.34, 1.28, 0.46), (-0.12, -0.40, 1.28, 0.36), (0.10, -0.16, 1.31, 0.30))    # x, y, z of the foot, length

def build_antennas(b):
    b.side = 1
    for i, (x, y, z, ln) in enumerate(ANTS):
        n = 'ant%d' % i
        bone(n, (x, y, z), (x, y, z + ln), 'hull')
        bx(b, (x, y, z + 0.02), (0.035, 0, 0), 0.03, 0.025, 'hull', GREY_D, mat=METAL)
        b.tube([(x, y, z + 0.03), (x, y, z + ln)], [0.013, 0.007], n, BLK, n=6, mat=METAL)

def build(b):
    build_hull(b)
    build_deck(b)
    for v in b.bm.verts:           # widen the hull and the deck
        v.co.y *= WY
    n0 = len(b.bm.verts)
    build_gun(b)
    for v in list(b.bm.verts)[n0:]:    # a heavier emitter
        v.co = G0 + (v.co - G0) * GS
    for s in (1, -1):
        build_tank(b, s)
    build_antennas(b)
    for v in b.bm.verts:           # raise the upper works by LIFT
        v.co.z += LIFT
    for n, (h, t, p) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (h + Z * LIFT, t + Z * LIFT, p)
    build_frame(b)
    build_fork(b)
    for s in (1, -1):
        build_rear(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 16, 26
STEPS = 2                                   # symmetric steps of the wheels per drive loop
TURN = STEPS * 2 * pi / NSYM                # wheel rotation per loop
TRAVEL = TURN * RW                          # ground covered per loop
HH = AX                                     # the hull's pivot (its bone head, after LIFT)
SFX = ((1, '.L'), (-1, '.R'))

def hull_pose(fk, scales, pitch, off, roll=0.0):
    """Poses the hull (pitch about the rear axle, plus an offset) and makes the fork follow its pivot: the fork
    turns about the front hub and stretches so that its upper end stays in the pivot housing."""
    off = V(off)
    fk['hull'] = (Ry(pitch) @ Rx(roll), tuple(off))
    pv = HH + off + Ry(pitch).to_3x3() @ (PV - HH)
    d0, d1 = PV - FH, pv - FH
    fk['fork'] = (Ry(atan2(-d1.z, d1.x) - atan2(-d0.z, d0.x)),)
    scales['fork'] = d1.length / d0.length

def walk(f):
    """Fast drive: the wheels turn two fifths of a turn per loop, the chassis buzzes and rocks on its suspension,
    the fenders rattle, the tanks, the barrel and the antennas follow late."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    d = radians
    fk, scales = {}, {}
    pitch = d(1.1) * sin(2 * w) + d(0.45) * sin(5 * w + 1.0)
    bob = 0.018 * sin(2 * w + 0.9) + 0.008 * sin(4 * w + 2.0) + 0.003 * sin(7 * w)
    hull_pose(fk, scales, pitch, (0.004 * sin(3 * w), 0, bob), roll=d(0.6) * sin(w + 0.4) + d(0.3) * sin(3 * w))
    spin = TURN * (f % NFRAMES) / NFRAMES
    fk['wheel.F'] = (Ry(spin), (0, 0, 0.004 * sin(4 * w + 0.5)))
    for s, sfx in SFX:
        fk['wheel' + sfx] = (Ry(spin), (0, 0, 0.004 * sin(4 * w + 2.0 + s)))
        fk['fender' + sfx] = (Ry(d(1.4) * sin(4 * w + 1.3 * s) + d(0.6) * sin(7 * w + s)),)
        fk['tank' + sfx] = (Rx(d(1.6) * s * sin(2 * w - 1.6 + 0.4 * s)) @ Ry(d(1.2) * sin(2 * w - 1.3) + d(0.4) * sin(5 * w + s)),)
    fk['gun'] = (Ry(d(0.8) * sin(2 * w - 1.9)),)
    fk['nozzle'] = (Ry(d(0.5) * sin(4 * w - 0.8)),)
    for i in range(len(ANTS)):
        fk['ant%d' % i] = (Ry(d(-7) + d(4.5) * sin(2 * w - 1.5 - 0.7 * i) + d(2) * sin(5 * w + i)) @ Rx(d(2.5) * sin(3 * w + 2 * i)),)
    return fk, planted, scales

F_ON, F_OFF = 7, 19            # pose frames between which the emitter burns (half a second)

def attack(f):
    """Napalm Emitter: brake (0-5: the trike rolls a hand's width and stops, the nose dips on the fork, tanks and
    antennas lurch forward, the barrel is drawn in), fire (7-19: the barrel shoots out and holds level, the
    recoil pushes the trike back and shakes it), settle (19-26)."""
    d = radians
    dip = curve([(0, 0, 's'), (4, 1, 'o'), (7, 0.55, 's'), (19, 0.45, 's'), (23, -0.12, 's'), (ATTACK_FRAMES, 0, 's')], f)
    roll_ = curve([(0, 0, 's'), (5, 1, 'o'), (8, 1, 's'), (19, -0.35, 's'), (ATTACK_FRAMES, 0, 's')], f)      # wheels: forward, pushed back
    on = curve([(F_ON - 1, 0, 's'), (F_ON + 1, 1, 's'), (F_OFF - 1, 1, 's'), (F_OFF + 1, 0, 's')], f)
    late = curve([(0, 0, 's'), (2, 0, 's'), (6, 1, 'o'), (10, -0.3, 's'), (14, 0.2, 's'), (19, 0.1, 's'), (23, -0.25, 's'),
                  (ATTACK_FRAMES, 0, 's')], f)                                                               # loose parts lurch
    draw = curve([(0, 0, 's'), (5, 1, 's'), (7, 0, 'i')], f)
    out = curve([(6, 0, 's'), (8, 1, 'o'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    sk, sk2 = on * sin(f * 2.4), on * sin(f * 3.1 + 1.0)
    ang = d(9) * roll_
    x = RW * ang
    fk, scales = {}, {}
    fk['root'] = (Ry(0.0), (x, 0, 0))
    pitch = d(3.0) * dip + d(0.4) * sk
    hull_pose(fk, scales, pitch, (0.05 * dip - 0.03 * on + 0.006 * sk2, 0, -0.015 * dip + 0.004 * sk))
    fk['wheel.F'] = (Ry(ang),)
    for s, sfx in SFX:
        fk['wheel' + sfx] = (Ry(ang),)
        fk['fender' + sfx] = (Ry(d(3.0) * late + d(1.0) * sk2 * s),)
        fk['tank' + sfx] = (Ry(d(3.5) * late + d(0.8) * sk) @ Rx(d(1.0) * sk2 * s),)
    fk['gun'] = (Ry(-1.9 * pitch + d(0.5) * sk2),)                 # the emitter lifts while the nose dips: its shroud clears the tyre
    fk['nozzle'] = (Ry(0.0), (-0.12 * draw + 0.20 * out - 0.015 * sk2, 0, 0))
    scales['nozzle'] = 1 + 0.22 * curve([(6, 0, 's'), (7.5, 1, 'i'), (10, 0, 'o')], f)
    for i in range(len(ANTS)):
        fk['ant%d' % i] = (Ry(d(16) * curve([(0, 0, 's'), (2 + i, 0, 's'), (6 + i, 1, 'o'), (10 + i, -0.5, 's'), (14 + i, 0.25, 's'),
                                              (19, -0.1, 's'), (ATTACK_FRAMES, 0, 's')], f) + d(1.5) * sk2),)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect: the napalm torrent
S0, S1 = F_ON + 1.0, F_OFF + 1.0     # scene frames of the burn
REACH = 3.6                          # length of the jet beyond the muzzle
RIG = 'napalm_wheelerRig'

def _muzzle():
    pb = bpy.data.objects[RIG].pose.bones['nozzle']
    m = pb.matrix
    dr = (m.to_3x3() @ V((0, 1, 0))).normalized()
    side = V((-dr.y, dr.x, 0)).normalized()
    return m.translation + dr * (pb.length * pb.scale.y + 0.02), dr, side, side.cross(dr)

def tongue(yaw, pitch, wob, freq, ph, ln=1.0, vert=False, floor_z=0.05):
    """One sheet of the jet: a segment from the muzzle that shoots out to the jet's length and waves a little about
    its own direction, so that it sweeps a narrow flickering ribbon (vert: it waves up and down instead of
    sideways). When the emitter shuts, the tail of the stream flies on after the head."""
    def seg(fr):
        m, dr, side, upv = _muzzle()
        head = ss(S0 - 1.0, S0 + 1.6, fr)
        tail = ss(S1 - 0.5, S1 + 2.2, fr)
        wv = wob * sin(2 * pi * freq * fr + ph)
        ya, pi_ = radians(yaw + (0 if vert else wv)), radians(pitch + (wv if vert else 0.35 * wob * sin(4.1 * fr + ph)))
        dv = (dr + side * sin(ya) + upv * sin(pi_)).normalized()     # upv points down here: positive pitch dips
        r = REACH * ln * max(head, 0.02) * (0.93 + 0.07 * sin(5.3 * fr + 2 * ph))
        if dv.z < 0:
            r = min(r, (m.z - floor_z - 0.03 * (1 + sin(1.7 * fr + ph))) / -dv.z)        # the fire stops at the ground
        return m + dv * r * 0.97 * tail, m + dv * r
    return seg

DOWN = 14.0                          # degrees the jet is aimed below the barrel: it meets the ground at its far end
PULSE = 3.0                          # frames a gout of fuel takes from the muzzle to the end of the jet

def pulse(f0, ang, wide=1.0):
    """A gout of burning fuel flying down the jet: a segment across the jet, from its edge (inner point) to its
    axis (outer point, where the ribbon is brightest), that leaves the muzzle at frame f0. The ribbon it sweeps is
    one half of a lens-shaped piece of the torrent; `ang` turns the half about the jet's axis."""
    def seg(fr):
        m, dr, side, upv = _muzzle()
        dv = (dr + upv * sin(radians(DOWN))).normalized()
        across = (side * cos(ang) + dv.cross(side) * sin(ang)).normalized()
        u = max(0.0, (fr - f0) / PULSE)
        p = m + dv * REACH * u
        e = p + across * wide * (0.05 + 0.21 * u) * (1 + 0.25 * sin(3.7 * fr + 5 * ang))
        if e.z < 0.03:
            e.z = 0.03
        if p.z < 0.05:
            p.z = 0.05
        return e, p
    return seg

def ground_line(x0, x1, half, turns, ph, z0=0.03):
    """Napalm burning on the ground under the far half of the jet: a lengthwise segment that creeps out with the
    jet and sways sideways, so it sweeps a long narrow strip."""
    def seg(fr):
        m, dr, side, upv = _muzzle()
        fw = V((dr.x, dr.y, 0)).normalized()
        sd = V((-fw.y, fw.x, 0))
        base = V((m.x, m.y, z0 + 0.004 * (fr - S0)))     # rising a little: coplanar transparent layers render black
        y = half * sin(2 * pi * turns * (fr - S0) / (S1 - S0) + ph)
        grow = ss(S0, S0 + 3.0, fr)
        return base + fw * x0 + sd * y, base + fw * (x0 + (x1 - x0) * max(grow, 0.05)) + sd * y * 1.3
    return seg

def trails():
    out = []
    # the kit multiplies a trail's colour by 2.2 and the sheets add up, so the brief's hot orange (FIRE) would clip to
    # yellow-white: the sheets are darker shades of it, and only the short core is bright (as on the Pyre Brawler)
    body = tuple(c * 0.55 for c in FIRE)
    hot = (0.85, 0.42, 0.08)
    deep = (0.42, 0.09, 0.012)
    win = (S0 - 1.5, S1 + 3.0)
    k, f0 = 0, S0 - 1.0
    while f0 <= S1 - 0.5:                                             # the torrent: gouts leave the muzzle one after the other
        base = (0.0, pi / 2, pi / 4, 3 * pi / 4)[k % 4]               # flat, upright and the two diagonals in turn
        for half in (0, 1):
            out.append(dict(seg=pulse(f0, base + pi * half, 1.4), window=(f0, f0 + PULSE), reach=1.0, sparks=0.5, fade=2.6,
                            spark_size=1.5, color=body))
            if k % 2 == 0:                                            # every other gout has a hot, narrow heart
                out.append(dict(seg=pulse(f0 + 0.2, base + pi * half + pi / 2, 0.5), window=(f0 + 0.2, f0 + 0.2 + PULSE * 0.8),
                                reach=1.0, sparks=0, fade=2.0, color=hot))
        f0 += 0.75
        k += 1
    out.append(dict(seg=tongue(0, DOWN, 2.2, 0.55, 0.0, ln=0.85), window=win, reach=1.0, sparks=0, fade=2.0, color=hot))
    out.append(dict(seg=tongue(0, DOWN, 2.0, 0.5, 1.0, ln=0.75, vert=True), window=win, reach=1.0, sparks=0, fade=2.0, color=hot))
    for i in range(2):                                                # the burning line on the ground
        out.append(dict(seg=ground_line(1.6, REACH + 0.25, 0.13, 2.5, pi * i, 0.03 + 0.013 * i), window=(S0 + 2.0, S1 + 4.0),
                        reach=1.0, sparks=0.05, fade=7.0, color=deep, spark_size=1.4))
    return out

def fire_bloom(path):
    """The kit's bloom, limited to saturated warm pixels (the fire and the pilot flame): the stock one also blooms
    the cyan lights and the highlights of the yellow plates. (From ../napalm_brawler/unit.py.)"""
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
    """The kit's stage with more transparent bounces: seen end-on the flame sheets stack dozens of layers, and
    past the default limit Cycles renders them black."""
    cam = _stage()
    bpy.context.scene.cycles.transparent_max_bounces = 1024
    return cam

unitkit.stage = stage
_aim = unitkit.aim

def aim(cam, direction, target, scale):
    """The kit's framing, moved forward and widened while the Attack clip plays: the jet reaches 3.6 m beyond the
    muzzle, which the stock frame (fitted to the rest pose) cuts off."""
    ad = bpy.data.objects[RIG].animation_data if RIG in bpy.data.objects else None
    if ad and ad.action and ad.action.name == 'Attack':
        side_view = abs(direction[0]) < 0.1          # the side camera frames tighter and sees the jet's full length
        target, scale = V(target) + V((1.8 if side_view else 1.6, 0, -0.3)), scale * (1.6 if side_view else 1.36)
    return _aim(cam, direction, target=target, scale=scale)

unitkit.aim = aim

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose, the engine running: the trike rocks a hand's width forward and back
    on its wheels (they turn with it), the chassis nods and rolls on the suspension and shakes with the engine,
    fenders and tanks rattle, the antennas whip, the emitter scans slowly to the left and to the right (18 degrees
    each way, lifting as it swings out), and once per loop the engine is revved: the nose rears, everything shakes
    harder and the nozzle is pumped (frames 20-36)."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    rev = curve([(0, 0, 's'), (20, 0, 's'), (24, 1, 'o'), (30, 0.6, 's'), (36, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    buzz, buzz2 = sin(8 * w), sin(12 * w)
    ang = d(13.0) * sin(w)
    fk, scales = {}, {}
    fk['root'] = (Ry(0.0), (RW * ang, 0, 0))
    pitch = d(2.0) * sin(2 * w) - d(3.8) * rev + d(0.8 + 0.8 * rev) * buzz
    hull_pose(fk, scales, pitch, (0.02 * sin(2 * w), 0, 0.025 * sin(2 * w) + 0.02 * rev + (0.010 + 0.010 * rev) * buzz2),
              roll=d(2.2) * sin(w) + d(0.4 + 0.5 * rev) * buzz2)
    fk['wheel.F'] = (Ry(ang),)
    for s, sfx in SFX:
        fk['wheel' + sfx] = (Ry(ang),)
        fk['fender' + sfx] = (Ry(d(2.0) * osc(2 * w, 1.0 + 0.6 * s) + d(1.8 + 1.5 * rev) * buzz),)
        fk['tank' + sfx] = (Rx(d(2.0) * s * osc(2 * w, 1.2)) @ Ry(d(2.5) * osc(2 * w, 1.6 + 0.4 * s) + d(1.0 + 1.5 * rev) * buzz2),)
    fk['gun'] = (Rz(d(18.0) * sin(w)) @ Ry(-1.9 * pitch - d(7.0) * sin(w) ** 2),)
    fk['nozzle'] = (Ry(0.0), (0.10 * rev * sin(2 * pi * (f - 20) / 8), 0, 0))
    scales['nozzle'] = 1.0
    for i in range(len(ANTS)):
        fk['ant%d' % i] = (Ry(d(10) * osc(2 * w, 0.8 + 0.9 * i) + d(6.0) * rev * buzz2) @ Rx(d(6.0) * osc(w, 1.0 + 2 * i)),)
    return fk, planted, scales

UNIT = dict(
    slug='napalm_wheeler',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/napalm_wheeler_idle.png',
    describe='a chunky yellow and blue armoured three-wheeled combat trike with very large fat knobbly tyres (one front wheel on a bronze fork, two rear wheels under hazard-striped yellow fenders) with two grey steel fuel tanks lying on its rear deck, cyan headlights and one long flamethrower barrel pointing forward from its nose',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, yellow and black hazard stripes, dark grey gunmetal frame and steel tanks with rusty straps, bronze fork, black rubber tyres with chunky tread, glowing cyan lights.',
    materials=MATS,
    build=build,
    frame=((0.15, 0, 0.75), 3.5),
    limb_bones=('wheel', 'fender', 'fork'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FIRE, trails=trails()),
)
run(UNIT, __file__)
