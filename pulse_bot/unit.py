"""Aegis Pulse Bot (Automaton Directorate): a bulky two-legged combat android with a magnetic coil carbine.
Run: ../kit/unit.sh pulse_bot stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

BLUE = L(0.27, 0.39, 0.58); BLUE_L = L(0.38, 0.50, 0.68); BLUE_D = L(0.20, 0.28, 0.43)
GREY = L(0.22, 0.22, 0.23); GREY_L = L(0.46, 0.47, 0.48); GREY_D = L(0.12, 0.12, 0.13)
YELLOW = L(0.86, 0.66, 0.16); CYAN = L(0.05, 0.80, 1.0); GUN = L(0.36, 0.38, 0.41); RUST = L(0.38, 0.27, 0.18)
ARMOR, METAL, GLOWM = 0, 1, 2
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.45),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=1.4, rough=0.3),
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

def cy(b, c, half, r, bn, col, up=None, mat=METAL, **kw):
    c, half = V(c), V(half)
    if up is None:
        up = half.orthogonal()
    P(b, [c - half, c + half], [r, r], bn, col, up=up, e=2, hard=50, bev=0.18, mat=mat, **kw)

def rivet(b, p, nrm, bn, r=0.016, col=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=METAL)

def glow(b, c, half, a, bb, bn, up=Z):
    bx(b, c, half, a, bb, bn, CYAN, up=up, mat=GLOWM, n=8, e=4)

def scale_from(b, mark, pivot, q):
    """Scales the vertices made since `mark` about `pivot` (given for the left side; mirrored for right-side vertices)."""
    for v in list(b.bm.verts)[mark:]:
        pv = V((pivot.x, pivot.y if v.co.y >= 0 else -pivot.y, pivot.z))
        v.co = pv + (v.co - pv) * q

# ------------------------------------------------------------------ torso
# The torso and head are modelled upright around the waist pivot, then warp() enlarges them, widens the chest,
# hunches the upper body forward and lifts everything onto the long legs.
PIV_Z, QT, HUNCH, WIDEN, DZ = 1.36, 1.10, radians(6), 0.08, 0.30

def warp(p):
    p = V(p)
    x, y, dz = p.x * QT, p.y * QT, (p.z - PIV_Z) * QT
    w = min(1.0, max(0.0, dz / 0.36)); w = w * w * (3 - 2 * w)
    a = HUNCH * w
    return V((x * cos(a) + dz * sin(a), y * (1 + WIDEN * w), PIV_Z + dz * cos(a) - x * sin(a) + DZ))

SH0 = V((0.02, 0.60, 2.00))
SH = warp(SH0)

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.18), (0, 0, 1.36), 'root')
    bone('waist', (0, 0, 1.36), (0.02, 0, 1.62), 'pelvis')
    bone('chest', (0.02, 0, 1.62), (0.06, 0, 2.10), 'waist')
    bone('head', (0.16, 0, 2.12), (0.20, 0, 2.45), 'chest')
    # pelvis: dark core, blue codpiece and rear plate, hip axle
    bx(b, (0, 0, 1.22), (0, 0.25, 0), 0.20, 0.15, 'pelvis', GREY, mat=METAL)
    P(b, [(0.17, 0, 1.40), (0.22, 0, 1.24), (0.15, 0, 1.02)], [(0.21, 0.07), (0.18, 0.10), (0.10, 0.07)], 'pelvis', BLUE, up=X)
    P(b, [(0.245, 0, 1.33), (0.275, 0, 1.22), (0.235, 0, 1.10)], [(0.10, 0.04), (0.09, 0.05), (0.055, 0.04)], 'pelvis', BLUE_L, up=X)
    P(b, [(-0.18, 0, 1.40), (-0.22, 0, 1.24), (-0.16, 0, 1.06)], [(0.22, 0.06), (0.20, 0.08), (0.12, 0.06)], 'pelvis', BLUE_D, up=X)
    bx(b, (0, 0, 1.385), (0, 0.27, 0), 0.19, 0.035, 'pelvis', BLUE_D)
    # waist: ribbed column, abdominal plates, two pistons and a cable
    b.tube([(0, 0, 1.33), (0.02, 0, 1.52), (0.04, 0, 1.72)], [(0.20, 0.15), (0.185, 0.14), (0.22, 0.16)], 'waist', GREY_D,
           up=X, k=22, n=16, e=3.2, mat=METAL, mod=lambda t, th: 1 + 0.07 * sin(t * pi * 6) ** 2)
    for z, w in ((1.46, 0.12), (1.56, 0.135), (1.66, 0.15)):
        bx(b, (0.15 + (z - 1.46) * 0.25, 0, z), (0, w, 0), 0.05, 0.04, 'waist', GREY, mat=METAL)
    for s in (1, -1):
        b.side = s
        cy(b, (0.10, 0.17, 1.47), (0.012, 0.0, 0.10), 0.032, 'waist', GREY_L)
        cy(b, (0.115, 0.17, 1.61), (0.008, 0.0, 0.07), 0.02, 'waist', L(0.7, 0.7, 0.72))
        cy(b, (-0.10, 0.15, 1.52), (0.0, 0.0, 0.16), 0.035, 'waist', GREY)
    b.side = 1
    b.tube([(0.16, -0.06, 1.40), (0.21, -0.09, 1.52), (0.19, -0.06, 1.66)], [0.022, 0.022, 0.022], 'waist', GREY_L, k=9, n=8, mat=METAL)
    # chest: wide faceted block, pectoral plates, belly wedge with the yellow buckle and its light
    P(b, [(0.04, -0.50, 1.96), (0.06, -0.30, 1.93), (0.08, 0, 1.92), (0.06, 0.30, 1.93), (0.04, 0.50, 1.96)],
      [(0.24, 0.20), (0.31, 0.27), (0.33, 0.29), (0.31, 0.27), (0.24, 0.20)], 'chest', BLUE, e=5, n=20)
    P(b, [(0.30, 0, 1.90), (0.33, 0, 1.76), (0.24, 0, 1.62)], [(0.26, 0.10), (0.20, 0.09), (0.12, 0.07)], 'chest', BLUE, up=X)
    P(b, [(0.385, 0, 1.76), (0.37, 0, 1.69), (0.33, 0, 1.63)], [(0.11, 0.035), (0.10, 0.04), (0.06, 0.035)], 'chest', YELLOW, up=X)
    glow(b, (0.415, 0, 1.775), (0, 0.055, 0), 0.012, 0.016, 'chest')
    P(b, [(0.33, 0, 2.17), (0.40, 0, 2.06), (0.42, 0, 1.94)], [(0.15, 0.03), (0.19, 0.04), (0.13, 0.035)], 'chest', BLUE_L, up=X)
    for s in (1, -1):
        b.side = s
        P(b, [(0.36, 0.13, 2.13), (0.40, 0.25, 1.98), (0.36, 0.30, 1.80)], [(0.11, 0.04), (0.14, 0.05), (0.09, 0.04)], 'chest', BLUE_L,
          up=(1, 0.25, 0.1))
        bx(b, (0.33, 0.37, 2.13), (0.0, 0.0, 0.055), 0.045, 0.05, 'chest', BLUE_D, up=X)
        for i in range(3):
            bx(b, (0.385, 0.37, 2.10 + 0.03 * i), (0, 0.03, 0), 0.008, 0.008, 'chest', GREY_D, mat=METAL, n=8, e=4)
        glow(b, (0.375, 0.33, 1.80), (0, 0.04, 0.012), 0.012, 0.022, 'chest')
        for p in ((0.435, 0.16, 2.06), (0.435, 0.32, 1.96), (0.41, 0.22, 1.84)):
            rivet(b, p, (1, 0.2, 0.1), 'chest')
        # shoulder axle and its housing
        cy(b, SH0 + V((0, -0.06, 0)), (0, 0.10, 0), 0.17, 'chest', GREY)
        cy(b, SH0 + V((0, -0.03, 0)), (0, 0.11, 0), 0.10, 'chest', GREY_D)
        # collar blocks beside the head
        bx(b, (0.08, 0.26, 2.22), (0.17, 0, 0.0), 0.10, 0.07, 'chest', BLUE_D)
        # backpack exhaust stacks
        P(b, [(-0.28, 0.25, 2.02), (-0.30, 0.25, 2.30), (-0.30, 0.25, 2.42)], [(0.13, 0.12), (0.13, 0.12), (0.10, 0.09)], 'chest', GREY_L,
          up=X, mat=METAL)
        for i in range(3):
            bx(b, (-0.175, 0.25, 2.24 + 0.055 * i), (0, 0.075, 0), 0.012, 0.016, 'chest', GREY_D, mat=METAL, n=8, e=4)
        bx(b, (-0.30, 0.25, 2.44), (0, 0.06, 0), 0.06, 0.012, 'chest', GREY_D, mat=METAL, n=8)
    b.side = 1
    bx(b, (-0.29, 0, 1.92), (0, 0.36, 0), 0.13, 0.24, 'chest', BLUE_D)
    bx(b, (-0.43, 0, 1.92), (0, 0, 0.18), 0.20, 0.03, 'chest', BLUE, up=X)
    bx(b, (-0.05, 0, 2.20), (0, 0.24, 0), 0.20, 0.05, 'chest', GREY, mat=METAL)
    # neck
    cy(b, (0.14, 0, 2.13), (0.01, 0, 0.07), 0.10, 'chest', GREY_D)

def build_head(b):
    b.side = 1
    P(b, [(0.19, 0, 2.11), (0.21, 0, 2.24), (0.20, 0, 2.36), (0.17, 0, 2.44)],
      [(0.14, 0.16), (0.165, 0.19), (0.155, 0.18), (0.10, 0.12)], 'head', BLUE, up=X, e=3.6, n=20, bev=0.3)
    P(b, [(0.02, 0, 2.40), (0.18, 0, 2.455), (0.35, 0, 2.36)], [(0.055, 0.03), (0.065, 0.035), (0.05, 0.03)], 'head', BLUE_L, up=Z)
    # visor recess, eye, jaw and respirator
    bx(b, (0.375, 0, 2.26), (0, 0.11, 0), 0.03, 0.065, 'head', GREY_D, mat=METAL)
    cy(b, (0.40, 0.035, 2.265), (0.02, 0, 0), 0.062, 'head', GREY)
    b.blob((0.425, 0.035, 2.265), (0, 0.045, 0), 0.045, 0.018, 'head', CYAN, up=X, n=12, k=6, mat=GLOWM)
    P(b, [(0.34, 0, 2.19), (0.40, 0, 2.13), (0.34, 0, 2.06)], [(0.10, 0.04), (0.08, 0.05), (0.06, 0.04)], 'head', GREY_L, up=X, mat=METAL)
    cy(b, (0.42, -0.045, 2.15), (0.025, 0, 0), 0.032, 'head', GREY)
    for s in (1, -1):
        b.side = s
        cy(b, (0.20, 0.175, 2.27), (0, 0.025, 0), 0.06, 'head', GREY)
        cy(b, (0.20, 0.205, 2.27), (0, 0.012, 0), 0.03, 'head', GREY_L)
        bx(b, (0.29, 0.12, 2.36), (0.07, 0.0, -0.035), 0.04, 0.02, 'head', BLUE_L, up=(0.3, 0.5, 1))
    b.side = 1

# ------------------------------------------------------------------ arms and rifle
QA, QP = 1.18, 1.15            # the arm and the pauldron are modelled small and enlarged about the shoulder
EL = SH + V((0.0, 0.30, -0.62)); WR = EL + V((0.13, 0.05, -0.52))
AD = (WR - EL).normalized()
AF = AD.cross(Y).normalized()      # the forearm's forward-facing normal (thumb side)

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ha, fi = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'hand', 'fing'))
    bone(pa, SH, SH + V((0, 0.25, 0.2)), 'chest', s)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s)
    bone(ha, WR, WR + AD * 0.14 * QA, fa, s)
    bone(fi, WR + (AD * 0.20 + Y * 0.045) * QA, WR + (AD * 0.24 - Y * 0.04) * QA, ha, s)
    arm_geo(b, s, pa, ua, fa, ha, fi, SH + (EL - SH) / QA, SH + (WR - SH) / QA)

def arm_geo(b, s, pa, ua, fa, ha, fi, EL, WR):
    """The arm at 1/QA size about the shoulder (EL, WR are the small arm's elbow and wrist), enlarged at the end."""
    m0 = len(b.bm.verts)
    # pauldron: a big sloped shell with a yellow top plate, front plate and a yellow lower block
    up = V((0, 0.32, 1)).normalized()
    out = V((0, 1, -0.32)).normalized()
    pc = SH + V((-0.02, 0.17, 0.07))
    P(b, [pc - X * 0.26, pc - X * 0.15 + up * 0.03, pc + X * 0.15 + up * 0.03, pc + X * 0.28 - up * 0.02],
      [(0.17, 0.15), (0.21, 0.20), (0.21, 0.20), (0.18, 0.16)], pa, BLUE, up=up, e=5, n=20)
    bx(b, pc + up * 0.235 - out * 0.02 + X * 0.02, X * 0.13, 0.11, 0.022, pa, YELLOW, up=up)
    bx(b, pc + X * 0.28 - up * 0.02, up * 0.12, 0.14, 0.022, pa, BLUE_L, up=X)
    bx(b, pc - X * 0.26, up * 0.11, 0.13, 0.02, pa, BLUE_D, up=X)
    bx(b, pc + out * 0.21 - up * 0.02, X * 0.20, 0.02, 0.14, pa, BLUE_L, up=up)
    P(b, [pc + out * 0.17 - up * 0.17 - X * 0.17, pc + out * 0.19 - up * 0.26 + X * 0.0, pc + out * 0.17 - up * 0.19 + X * 0.19],
      [(0.045, 0.07), (0.05, 0.10), (0.045, 0.07)], pa, YELLOW, up=up, e=5)
    for dx in (-0.16, 0.0, 0.16):
        rivet(b, pc + out * 0.233 + up * 0.08 + X * dx, out, pa)
    for dy in (-0.09, 0.09):
        rivet(b, pc + X * 0.305 + up * 0.07 + out * dy, X, pa)
        rivet(b, pc + X * 0.305 - up * 0.10 + out * dy, X, pa)
    scale_from(b, m0, pc, QP)
    m0 = len(b.bm.verts)
    # upper arm: dark actuator with a blue sleeve and a piston
    ud = (EL - SH).normalized()
    uf = ud.cross(Y).normalized()
    P(b, [SH + ud * 0.05, EL - ud * 0.06], [0.10, 0.09], ua, GREY, up=uf, e=2.5, mat=METAL, hard=50)
    P(b, [SH.lerp(EL, 0.42), SH.lerp(EL, 0.62), SH.lerp(EL, 0.90)], [(0.13, 0.13), (0.15, 0.15), (0.125, 0.125)], ua, BLUE, up=uf)
    bx(b, SH.lerp(EL, 0.66) + Y * 0.15, ud * 0.11, 0.08, 0.02, ua, BLUE_L, up=Y)
    cy(b, SH.lerp(EL, 0.55) - uf * 0.13, ud * 0.16, 0.03, ua, GREY_L)
    # elbow
    cy(b, EL, (0, 0.15, 0), 0.115, fa, GREY)
    cy(b, EL, (0, 0.17, 0), 0.05, fa, GREY_L)
    # forearm gauntlet
    P(b, [EL + AD * 0.08, EL.lerp(WR, 0.38), EL.lerp(WR, 0.80), WR - AD * 0.02], [(0.10, 0.10), (0.15, 0.16), (0.16, 0.17), (0.12, 0.12)],
      fa, BLUE, up=AF, e=5, n=20)
    bx(b, EL.lerp(WR, 0.56) + Y * 0.165, AD * 0.16, 0.10, 0.022, fa, BLUE_L, up=Y)
    for i in range(3):
        glow(b, EL.lerp(WR, 0.47 + 0.07 * i) + Y * 0.19, AD * 0.018, 0.045, 0.008, fa, up=Y)
    bx(b, EL.lerp(WR, 0.60) + AF * 0.17, AD * 0.17, 0.09, 0.025, fa, BLUE_L, up=AF)
    bx(b, EL.lerp(WR, 0.60) - AF * 0.17, AD * 0.15, 0.08, 0.025, fa, BLUE_D, up=AF)
    P(b, [EL.lerp(WR, 0.84), EL.lerp(WR, 0.96)], [(0.15, 0.16), (0.135, 0.145)], fa, YELLOW, up=AF, e=5, n=20)
    for t in (0.45, 0.75):
        rivet(b, EL.lerp(WR, t) + AF * 0.20 + Y * 0.05, AF, fa)
    # wrist and fist
    cy(b, WR + AD * 0.01, AD * 0.05, 0.075, ha, GREY_D)
    bx(b, WR + AD * 0.12 + Y * 0.05, AD * 0.085, 0.075, 0.03, ha, GREY, up=Y, mat=METAL)
    bx(b, WR + AD * 0.11 + Y * 0.085, AD * 0.06, 0.06, 0.014, ha, BLUE, up=Y)
    for df in (-0.05, 0.0, 0.05):
        o = AF * df
        if s > 0:      # the left hand hangs open
            P(b, [WR + AD * 0.19 + Y * 0.05 + o, WR + AD * 0.27 + Y * 0.04 + o, WR + AD * 0.34 + Y * 0.01 + o, WR + AD * 0.39 - Y * 0.03 + o],
              [(0.02, 0.022)] * 4, fi, GREY, up=AF, e=4, n=8, mat=METAL, hard=40)
            continue
        P(b, [WR + AD * 0.19 + Y * 0.05 + o, WR + AD * 0.245 - Y * 0.01 + o, WR + AD * 0.20 - Y * 0.065 + o, WR + AD * 0.12 - Y * 0.07 + o],
          [(0.02, 0.022)] * 4, fi, GREY, up=AF, e=4, n=8, mat=METAL, hard=40)
    P(b, [WR + AD * 0.06 + AF * 0.07 + Y * 0.03, WR + AD * 0.10 + AF * 0.09 - Y * 0.03, WR + AD * 0.14 + AF * 0.08 - Y * 0.06],
      [(0.022, 0.022)] * 3, fi, GREY, up=AF, e=4, n=8, mat=METAL, hard=40)
    scale_from(b, m0, SH, QA)

QR = 0.9                        # the carbine is enlarged about its grip end
FIST = WR + (AD * 0.13 - Y * 0.012) * QA
G0 = FIST + AF * 0.175          # the carbine's axis runs from here along the forearm
MUZZLE = G0 + AD * 0.80 * QR

def build_rifle(b):
    """Pulse Carbine in the right fist: receiver, magazine, three coils around a glowing rail, barrel."""
    b.side = -1
    r = 'rifle'
    m0 = len(b.bm.verts)
    bone(r, G0, MUZZLE, 'hand.R', -1)
    # mark for the game: where the bolt leaves (the front face of the muzzle cap) and its direction
    bone('fx_muzzle', G0 + AD * 0.812 * QR, G0 + AD * (0.812 * QR + 0.1), r, -1)
    bx(b, FIST + AF * 0.03, AF * 0.10, 0.03, 0.038, r, RUST, up=AD, mat=METAL)                     # grip
    P(b, [G0 - AD * 0.14, G0 + AD * 0.0, G0 + AD * 0.30], [(0.05, 0.065), (0.055, 0.085), (0.055, 0.08)], r, GUN, up=AF, mat=METAL)
    bx(b, G0 - AD * 0.17, AD * 0.035, 0.045, 0.075, r, GREY_D, up=AF, mat=METAL)                     # butt pad
    bx(b, G0 + AD * 0.17 - AF * 0.15, AF * 0.085, 0.032, 0.05, r, RUST, up=AD, mat=METAL)           # magazine
    bx(b, G0 + AD * 0.08 + AF * 0.10, AD * 0.11, 0.022, 0.022, r, GREY_D, up=AF, mat=METAL)          # sight rail
    bx(b, G0 + AD * 0.18 + AF * 0.125, AD * 0.025, 0.018, 0.02, r, GREY, up=AF, mat=METAL)
    for sy in (1, -1):
        glow(b, G0 + AD * 0.13 + Y * 0.058 * sy, AD * 0.07, 0.006, 0.022, r, up=AF)
    P(b, [G0 + AD * 0.30, G0 + AD * 0.62], [(0.04, 0.055), (0.04, 0.05)], r, GREY, up=AF, mat=METAL)   # shroud
    for t in (0.35, 0.44, 0.53):
        cy(b, G0 + AD * t, AD * 0.028, 0.078, r, GUN, up=AF)
    glow(b, G0 + AD * 0.46 + AF * 0.06, AD * 0.15, 0.012, 0.012, r, up=AF)
    for sy in (1, -1):
        glow(b, G0 + AD * 0.46 + Y * 0.045 * sy, AD * 0.15, 0.008, 0.014, r, up=AF)
    cy(b, G0 + AD * 0.69, AD * 0.08, 0.03, r, GREY_L, up=AF)
    cy(b, G0 + AD * 0.77, AD * 0.035, 0.045, r, GUN, up=AF)
    cy(b, G0 + AD * 0.80, AD * 0.012, 0.024, r, GREY_D, up=AF)
    bx(b, G0 + AD * 0.52 - AF * 0.075, AD * 0.10, 0.03, 0.025, r, RUST, up=AF, mat=METAL)             # fore grip
    scale_from(b, m0, G0, QR)
    b.side = 1

# ------------------------------------------------------------------ legs
QL = 1.22                       # the leg is modelled small and enlarged about the hip, the foot about its ground point
HIP, ANK = V((0.0, 0.40, 1.52)), V((-0.02, 0.78, 0.19 * QL))
L1, L2 = 0.75, 0.71
POLE = V((1, 0, 0.15))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.36, 0, -0.12)) * QL

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th, HIP, KNEE, 'pelvis', s); bone(sh, KNEE, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    leg_geo(b, th, sh, ft, HIP + (KNEE - HIP) / QL, HIP + (ANK - HIP) / QL, V((ANK.x, ANK.y, 0.19)))

def leg_geo(b, th, sh, ft, KNEE, ANK, a):
    """Thigh and shin at 1/QL size about the hip (KNEE, ANK are the small leg's joints); the foot around `a`."""
    m0 = len(b.bm.verts)
    td = (KNEE - HIP).normalized(); tf = td.cross(Y).normalized()
    sd = (ANK - KNEE).normalized(); sf = sd.cross(Y).normalized()
    # hip: axle housing on the pelvis, round cover disc on the thigh
    cy(b, HIP + Y * -0.02, (0, 0.14, 0), 0.15, th, GREY_D)
    cy(b, HIP + Y * 0.17, (0, 0.035, 0), 0.15, th, GREY)
    cy(b, HIP + Y * 0.21, (0, 0.02, 0), 0.085, th, GREY_L)
    bx(b, HIP + Y * 0.235, tf * 0.07, 0.012, 0.012, th, GREY_D, up=Y, mat=METAL, n=8, e=4)
    # thigh armour
    P(b, [HIP + td * 0.04, HIP.lerp(KNEE, 0.40), HIP.lerp(KNEE, 0.80), KNEE - td * 0.05],
      [(0.15, 0.16), (0.19, 0.21), (0.17, 0.19), (0.13, 0.14)], th, BLUE, up=tf, e=5, n=20)
    P(b, [HIP.lerp(KNEE, 0.14) + tf * 0.19, HIP.lerp(KNEE, 0.50) + tf * 0.215, HIP.lerp(KNEE, 0.60) + tf * 0.205],
      [(0.14, 0.025), (0.16, 0.03), (0.15, 0.025)], th, BLUE_L, up=tf)
    P(b, [HIP.lerp(KNEE, 0.60) + tf * 0.205, HIP.lerp(KNEE, 0.86) + tf * 0.18], [(0.15, 0.028), (0.12, 0.025)], th, YELLOW, up=tf)
    bx(b, HIP.lerp(KNEE, 0.50) + Y * 0.20, td * 0.15, 0.10, 0.022, th, BLUE_L, up=Y)
    bx(b, HIP.lerp(KNEE, 0.50) - tf * 0.20, td * 0.17, 0.11, 0.025, th, BLUE_D, up=tf)
    for t in (0.2, 0.52):
        for dy in (-0.10, 0.10):
            rivet(b, HIP.lerp(KNEE, t) + tf * 0.245 + Y * dy, tf, th)
    # knee: axle, cap
    cy(b, KNEE, (0, 0.19, 0), 0.12, sh, GREY)
    cy(b, KNEE, (0, 0.21, 0), 0.055, sh, GREY_L)
    P(b, [KNEE + sf * 0.13 - sd * 0.10, KNEE + sf * 0.17 + sd * 0.02, KNEE + sf * 0.14 + sd * 0.13],
      [(0.10, 0.03), (0.125, 0.045), (0.09, 0.03)], sh, BLUE_L, up=sf)
    # shin: greave flaring toward the ankle, calf piston
    P(b, [KNEE + sd * 0.07, KNEE.lerp(ANK, 0.40), KNEE.lerp(ANK, 0.78), ANK - sd * 0.03],
      [(0.12, 0.12), (0.17, 0.19), (0.18, 0.20), (0.14, 0.15)], sh, BLUE, up=sf, e=5, n=20)
    P(b, [KNEE.lerp(ANK, 0.28) + sf * 0.18, KNEE.lerp(ANK, 0.60) + sf * 0.205, KNEE.lerp(ANK, 0.86) + sf * 0.19],
      [(0.12, 0.025), (0.15, 0.03), (0.13, 0.025)], sh, BLUE_L, up=sf)
    bx(b, KNEE.lerp(ANK, 0.58) + Y * 0.19, sd * 0.15, 0.10, 0.02, sh, BLUE_L, up=Y)
    cy(b, KNEE.lerp(ANK, 0.45) - sf * 0.19, sd * 0.17, 0.04, sh, GREY_L)
    cy(b, KNEE.lerp(ANK, 0.78) - sf * 0.19, sd * 0.10, 0.055, sh, GREY)
    for dy in (-0.09, 0.09):
        rivet(b, KNEE.lerp(ANK, 0.5) + sf * 0.235 + Y * dy, sf, sh)
    # ankle and foot: sole block, sloped instep cover, two toes, heel spur
    scale_from(b, m0, HIP, QL)
    m0 = len(b.bm.verts)
    cy(b, a, (0, 0.17, 0), 0.09, ft, GREY)
    bx(b, (a.x + 0.06, a.y, 0.075), (0.19, 0, 0), 0.15, 0.075, ft, GREY, mat=METAL)
    P(b, [(a.x - 0.06, a.y, 0.20), (a.x + 0.14, a.y, 0.185), (a.x + 0.27, a.y, 0.12)], [(0.13, 0.06), (0.15, 0.055), (0.14, 0.035)],
      ft, BLUE, up=(0.3, 0, 1))
    for dy in (-0.082, 0.082):
        P(b, [(a.x + 0.22, a.y + dy, 0.075), (a.x + 0.36, a.y + dy, 0.068), (a.x + 0.45, a.y + dy, 0.05)],
          [(0.065, 0.07), (0.065, 0.062), (0.06, 0.045)], ft, GREY_L, mat=METAL)
        bx(b, (a.x + 0.33, a.y + dy, 0.135), (0.07, 0, -0.012), 0.055, 0.016, ft, BLUE_D)
    P(b, [(a.x - 0.10, a.y, 0.09), (a.x - 0.24, a.y, 0.065)], [(0.10, 0.085), (0.08, 0.06)], ft, GREY_D, mat=METAL)
    scale_from(b, m0, V((a.x, a.y, 0)), QL)

def build(b):
    build_torso(b)
    m0 = len(b.bm.verts)
    build_head(b)
    scale_from(b, m0, V((0.19, 0, 2.11)), 1.2)       # a larger head, raised out of the collar
    for v in list(b.bm.verts)[m0:]:
        v.co += V((0.04, 0, 0.06))
    for v in b.bm.verts:           # enlarge, hunch and lift the torso and head (see warp)
        v.co = warp(v.co)
    for n, (h, t, p) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (warp(h), warp(t), p)
    for s in (1, -1):
        build_arm(b, s)
    build_rifle(b)
    for s in (1, -1):
        build_leg(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.72, 0.60

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.22, s=s, droop=16)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    c = cos(w)                 # +1 when the left foot is farthest forward
    fk = {
        'pelvis': (Rz(d(-4.0) * c) @ Rx(d(1.5) * sin(w - 0.3)),
                   (0, 0.035 * sin(w - 0.3), -0.03 + 0.022 * cos(2 * (w - 0.6 * pi)))),
        'waist': (Rz(d(3.0) * c) @ Ry(d(5.0) + d(1.5) * sin(2 * w)),),      # a steady forward lean
        'chest': (Rz(d(4.0) * c) @ Rx(d(-1.5) * sin(w - 0.3)),),
        'head': (Rz(d(-3.0) * c) @ Ry(d(1.5) * sin(2 * w + 0.5)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        sw = s * c             # arm swings against its own leg
        amp = 16 if s > 0 else 8
        fk['uarm' + sfx] = (Ry(d(amp) * sw) @ Rx(d(4.0) * s),)   # held a little away from the swinging legs
        fk['pauld' + sfx] = (Ry(d(amp * 0.35) * sw),)
        fk['farm' + sfx] = (Ry(d(amp * 0.7) * s * cos(w - 0.5) - d(4)),)
        fk['hand' + sfx] = (Ry(d(3) * s * cos(w - 1.0)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), {}

IDLE_FRAMES = 48

def idle(f):
    """Standing guard, from and to the rest pose: the weight shifts to the left leg and back to the right, the torso
    heaves twice and turns with the head as it scans left and right, the arms hang and swing, and the right
    forearm lifts the carbine for a look (frames 12-34)."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    br = 0.5 - 0.5 * cos(2 * w)          # two breaths, 0 at both ends
    lift = curve([(0, 0, 's'), (12, 0, 's'), (20, 1, 's'), (27, 0.85, 's'), (34, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rz(d(4.0) * sin(w)) @ Rx(d(-2.5) * sin(w)), (-0.02 * br, 0.07 * sin(w), -0.05 * br)),
        'waist': (Rz(d(5.0) * osc(w, 0.4)) @ Ry(d(3.0) * br),),
        'chest': (Rz(d(5.0) * osc(w, 0.8)) @ Ry(d(-4.5) * br) @ Rx(d(2.5) * sin(w)),),
        'head': (Rz(d(20.0) * osc(w, 1.1)) @ Ry(d(5.0) * lift - d(2.0) * br),),
        'rifle': (Ry(d(-8.0) * lift),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        g = lift if s < 0 else 0.0
        fk['pauld' + sfx] = (Ry(d(-5.0) * br - d(8.0) * g) @ Rx(s * d(-3.0) * br),)
        fk['uarm' + sfx] = (Ry(d(5.0) * osc(w, 1.4 + 0.5 * s) - d(10.0) * g) @ Rx(s * d(3.5) * br),)
        fk['farm' + sfx] = (Ry(d(-6.0) * br + d(4.0) * osc(w, 2.0) - d(34.0) * g),)
        fk['hand' + sfx] = (Ry(d(4.0) * osc(2 * w, 0.9) * (1 - g)),)
    return fk, planted, {}

SHOTS = (7, 11, 15)

def kick(f):
    return sum(curve([(s, 0, 's'), (s + 1, 1, 'o'), (s + 4, 0, 's')], f) for s in SHOTS)

def attack(f):
    """Pulse Carbine: the right arm brings the carbine level (0-5), three shots with recoil (7, 11, 15),
    then back to the rest pose (19-24). The feet stay planted."""
    d = radians
    a = curve([(0, 0, 's'), (5, 1, 's'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    k = kick(f)
    fk = {
        'pelvis': (Ry(d(3) * a), (-0.10 * a - 0.02 * k, 0, -0.05 * a)),
        'waist': (Ry(d(4) * a - d(2.5) * k) @ Rz(d(5) * a),),
        'chest': (Ry(d(4) * a - d(2.5) * k) @ Rz(d(5) * a),),
        'head': (Ry(d(-9) * a + d(2) * k) @ Rz(d(-10) * a),),
        'pauld.R': (Ry(d(-14) * a - d(3) * k),),
        'uarm.R': (Rz(d(-10) * a) @ Ry(d(-20) * a + d(3) * k), (-0.05 * k, 0, 0)),
        'farm.R': (Ry(d(-65) * a - d(9) * k),),
        'rifle': (Ry(0.0), (-0.06 * k, 0, 0)),
        'pauld.L': (Ry(d(-6) * a),),
        'uarm.L': (Ry(d(-14) * a + d(4) * k) @ Rx(d(-6) * a),),
        'farm.L': (Ry(d(-40) * a - d(3) * k),),
    }
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
FXC = (0.12, 0.85, 1.0)
_shot = {}

def _muzzle(i):
    """Muzzle position and direction when shot i left the barrel (cached on the first call, at the firing frame)."""
    if i not in _shot:
        pb = bpy.data.objects['pulse_botRig'].pose.bones['rifle']
        dr = (pb.tail - pb.head).normalized()
        _shot[i] = (pb.tail + dr * 0.04, dr)
    return _shot[i]

def bolt(i, perp, speed=1.1, w=0.10):
    """Half of a flat streak (two crossed streaks per bolt) flying off along the barrel. The window opens early
    with the streak still at the muzzle, because the kit dims the first and last samples of a trail."""
    def seg(fr):
        m, dr = _muzzle(i)
        side = dr.cross(V((0, 0, 1))).normalized()
        upv = side.cross(dr)
        p = m + dr * (0.05 + speed * max(0.0, fr - (SHOTS[i] + 0.5)))
        o = (side * perp[0] + upv * perp[1]) * w
        return p + o, p
    return seg

def flash(i, turn0, ln, rad):
    """Muzzle flash: a segment from the muzzle sweeps once around the barrel axis and leaves a cone."""
    def seg(fr):
        m, dr = _muzzle(i)
        side = dr.cross(V((0, 0, 1))).normalized()
        upv = side.cross(dr)
        u = (fr - SHOTS[i]) / 1.5
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + upv * sin(ang)) * rad
    return seg

def trails():
    out = []
    for i, s in enumerate(SHOTS):
        f0 = s + 1           # the scene frame of pose frame s
        for turn0, ln, rad, sp in ((0.0, 0.30, 0.20, 0.25), (pi, 0.42, 0.09, 0)):
            out.append(dict(seg=flash(i, turn0, ln, rad), window=(f0 - 2.0, f0 + 0.5), reach=1.0, sparks=sp, fade=2.6))
        for perp in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out.append(dict(seg=bolt(i, perp), window=(f0 - 2.0, f0 + 4.5), reach=1.0, sparks=0, fade=3.0))
    return out

def _unkeyed_marks(bake):
    """The `fx_` bones are marks for the game (docs/media/effects-3d.md, 3.1) and carry no animation, but the kit
    keys every bone of the skeleton: their curves are removed from each clip after it is baked."""
    def wrapped(self, name, *args, **kw):
        bake(self, name, *args, **kw)
        for layer in bpy.data.actions[name].layers:
            for st in layer.strips:
                for bag in st.channelbags:
                    for fc in [fc for fc in bag.fcurves if fc.data_path.startswith('pose.bones["fx_')]:
                        bag.fcurves.remove(fc)
    return wrapped

Rig.bake = _unkeyed_marks(Rig.bake)

# ------------------------------------------------------------------ a fifth paint view: the back
import json
import unitkit as K
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    f = VIEWS['front']
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back')
    _write_jobs(unit)
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the robot, which faces away from the viewer. The face, the cyan eye and the chest lights are NOT visible; we see the back of the helmet, the backpack with its two grey exhaust stacks, the blue back plates, the backs of the shoulder pauldrons, of the arms, of the legs with their pistons and of the heels')}
    json.dump(jobs, open(p, 'w'), indent=1)

K.set_views, K.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ texels no paint view sees
# Inner leg faces, the backs of the calves and whatever another part hides in every paint view keep their flat
# vertex colour in the kit's bake. After the bake such a texel takes the paint of the opposite side of its part
# (the first painted texel of its material that a ray straight through the part meets), so an inner leg face
# looks like the outer one. Where there is none it takes the colours of the nearest painted texels (in space,
# not in the atlas) of the same material on the same bone.
_bake_atlas, _use_atlas = K.bake_atlas, K.use_atlas

def _texels(ob, R):
    """The kit's rasterisation (bake_atlas): per atlas texel the rest position, normal, material (-1: empty) and
    bone, and the triangles as (vertex positions, vertex indices, atlas uv per corner)."""
    import numpy as np
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    cn = np.zeros(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', cn); cn = cn.reshape(-1, 3)
    vb = np.array([v.groups[0].group if v.groups else 0 for v in me.vertices], np.int16)
    pos = np.zeros((R, R, 3), np.float32); nor = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8); bon = np.zeros((R, R), np.int16)
    for t in range(T):
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W @ co[tv[t]]
        nor[ys, xs] = W @ cn[tl[t]]
        mat[ys, xs] = tm[t]; bon[ys, xs] = vb[tv[t][0]]
    nor /= np.maximum(np.linalg.norm(nor, axis=2, keepdims=True), 1e-6)
    return pos, nor, mat, bon, (co, tv, ua[tl])

def _through(tris, P, N, M, mat, painted, out, R):
    """For points P with normals N and materials M: the colour of the first painted texel of the same material
    that the ray from P against N meets within FILL_THROUGH. Returns (colours, found)."""
    import numpy as np
    from mathutils.bvhtree import BVHTree
    co, tv, tuv = tris
    bvh = BVHTree.FromPolygons([tuple(c) for c in co], [tuple(int(i) for i in t) for t in tv])
    col = np.zeros((len(P), 3), np.float32); found = np.zeros(len(P), bool)
    for i in range(len(P)):
        d = -V(N[i]); o = V(P[i]) + d * 0.003; left = FILL_THROUGH
        for _ in range(8):
            loc, _n, t, dist = bvh.ray_cast(o, d, left)
            if loc is None:
                break
            a, b, c = co[tv[t]]
            v0, v1, v2 = b - a, c - a, np.array(loc, np.float32) - a
            d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
            den = d00 * d11 - d01 * d01
            if den > 1e-14:
                w1 = (d11 * d20 - d01 * d21) / den; w2 = (d00 * d21 - d01 * d20) / den
                u, v = tuv[t][0] * (1 - w1 - w2) + tuv[t][1] * w1 + tuv[t][2] * w2
                x, y = min(max(int(u * R), 0), R - 1), min(max(int(v * R), 0), R - 1)
                if painted[y, x] and mat[y, x] == M[i]:
                    col[i] = out[y, x]; found[i] = True
                    break
            o = loc + d * 0.003; left -= dist + 0.003
            if left <= 0:
                break
    return col, found

def _coverage(ob, R):
    """Runs the kit's bake with black materials and white paint pictures: the atlas it writes is then w / (w + 0.03)
    per texel, w being the weight the real bake gives the paint there. Saved as paint/cover.png."""
    import numpy as np
    from PIL import Image, ImageFilter
    mats, load = list(K.MATERIALS), K.load_painted

    def white(name):
        ref = Image.open(os.path.join(K.OUT, 'paint', 'mask_%s.png' % name)).convert('L')
        valid = np.asarray(ref.point(lambda v: 255 if v > 127 else 0).filter(ImageFilter.MinFilter(5))) > 127
        return np.ones(valid.shape + (3,), np.float32), valid[::-1]
    K.MATERIALS[:] = [dict({k: v for k, v in md.items() if k != 'tex'}, color=(0, 0, 0), paint=True)
                      if md.get('paint', 'color' not in md) else md for md in mats]
    K.load_painted = white
    try:
        _bake_atlas(ob, R)
    finally:
        K.MATERIALS[:] = mats
        K.load_painted = load
    os.replace(os.path.join(K.OUT, 'tex', 'atlas.png'), os.path.join(K.OUT, 'paint', 'cover.png'))

def fill_unpainted(ob, R=2048):
    """Rewrites tex/atlas.png from paint/atlas_projected.png (the kit's bake) and paint/cover.png."""
    import numpy as np
    from PIL import Image
    from mathutils.kdtree import KDTree
    rd = lambda n: ((np.asarray(Image.open(os.path.join(K.OUT, 'paint', n)).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    out, cov = rd('atlas_projected.png'), rd('cover.png')[..., 0]
    pos, nor, mat, bon, tris = _texels(ob, R)
    paintable = mat >= 0
    for mi, md in enumerate(K.MATERIALS):
        if not md.get('paint', 'color' not in md):
            paintable &= mat != mi
    src, dst = paintable & (cov > 0.85), paintable & (cov < 0.70)
    ys0, xs0 = ys, xs = np.nonzero(dst)
    col, found = _through(tris, pos[ys, xs], nor[ys, xs], mat[ys, xs], mat, src, out, R)
    fill = np.zeros_like(out); done = np.zeros_like(dst)
    fill[ys, xs] = col; done[ys, xs] = found
    rng = np.random.RandomState(7)
    trees = {}

    def tree(sel):
        ys, xs = np.nonzero(sel)
        if len(ys) < 40:
            return None
        pick = rng.permutation(len(ys))[:FILL_SOURCES]
        ys, xs = ys[pick], xs[pick]
        kd = KDTree(len(ys))
        for i, p in enumerate(pos[ys, xs]):
            kd.insert(p, i)
        kd.balance()
        return kd, out[ys, xs].copy()
    key = mat.astype(np.int32) * 1000 + bon
    n = 0
    for k in np.unique(key[dst & ~done]):
        sel = dst & ~done & (key == k)
        t = tree(src & (key == k))
        if t is None:
            mi = k // 1000
            if mi not in trees:
                trees[mi] = tree(src & (mat == mi))
            t = trees[mi]
        if t is None:
            continue
        kd, cols = t
        ys, xs = np.nonzero(sel)
        near = np.zeros((len(ys), 3), np.float32)
        for i, p in enumerate(pos[ys, xs]):
            ws = 0.0
            for _, j, d in kd.find_n(p, FILL_NEAR):
                w = 1.0 / (d + 0.004) ** 2
                near[i] += cols[j] * w; ws += w
            near[i] /= ws
        fill[ys, xs] = near; done[ys, xs] = True
        n += len(ys)
    a = np.clip((cov - 0.30) / 0.40, 0, 1)
    a = np.where(done, a * a * (3 - 2 * a), 1.0)[..., None]
    out = fill * (1 - a) + out * a
    if 'showcover' in ARGS:     # diagnosis: through-filled texels magenta, nearest-filled yellow, unfilled red
        out[dst] = (1.0, 0.0, 0.0)
        out[dst & done] = (1.0, 1.0, 0.0)
        out[ys0, xs0] = np.where(found[:, None], np.array((1.0, 0.0, 1.0), np.float32), out[ys0, xs0])
    filled = mat >= 0
    for _ in range(8):          # grow the islands into the empty texels around them, as the kit does
        f = filled.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        filled = filled | grow
    out[~filled] = 0.2
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(os.path.join(K.OUT, 'tex', 'atlas.png'))
    print('PAINT fill: %d of %d paintable texels had no paint: %d from the opposite side, %d from the nearest paint'
          % (int(dst.sum()), int(paintable.sum()), int(found.sum()), n), flush=True)

FILL_SOURCES, FILL_NEAR = 60000, 6   # painted texels kept per material and bone; neighbours blended per texel
FILL_THROUGH = 0.6                   # how far the opposite side of a part may be, in units

def bake_atlas(ob, R=2048):
    import shutil
    _coverage(ob, R)
    _bake_atlas(ob, R)
    shutil.copyfile(os.path.join(K.OUT, 'tex', 'atlas.png'), os.path.join(K.OUT, 'paint', 'atlas_projected.png'))
    fill_unpainted(ob, R)

def use_atlas(ob):
    if 'refill' in ARGS and 'bake' not in ARGS:     # only the fill again, without a new projection
        fill_unpainted(ob)
    _use_atlas(ob)
K.bake_atlas, K.use_atlas = bake_atlas, use_atlas

UNIT = dict(
    slug='pulse_bot',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/pulse_bot_idle.png',
    describe='a heavy blue two-legged combat robot standing wide-legged, with big shoulder pauldrons, long arms, a small helmet head with one cyan eye and a rifle in its right hand',
    paint_style='worn blue armour plates with chipped edges and rivets, yellow and black hazard stripes, dark grey gunmetal joints and pistons, glowing cyan lights.',
    materials=MATS,
    build=build,
    limb_bones=('thigh', 'shin', 'foot', 'pauld', 'uarm', 'farm', 'hand', 'fing', 'rifle'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    frame=((0.10, 0.0, 1.48), 2.7),
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
