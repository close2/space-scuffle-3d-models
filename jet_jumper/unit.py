"""Thruster Hound (Automaton Directorate, slug jet_jumper): a slender two-legged scout android in yellow and blue
armour with two jump-pack thruster pods on its back and a gauss pistol in each hand.
Run: ../kit/unit.sh jet_jumper stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

BLUE = L(0.22, 0.36, 0.60); BLUE_L = L(0.34, 0.48, 0.72); BLUE_D = L(0.14, 0.22, 0.40)
GREY = L(0.24, 0.24, 0.25); GREY_L = L(0.46, 0.47, 0.48); GREY_D = L(0.12, 0.12, 0.13)
YELLOW = L(0.86, 0.63, 0.13); YELLOW_L = L(0.93, 0.74, 0.25); YELLOW_D = L(0.62, 0.43, 0.10)
BLACK = L(0.09, 0.09, 0.10); CYAN = L(0.10, 0.85, 1.0); GUN = L(0.36, 0.38, 0.41); RUST = L(0.36, 0.24, 0.17)
ARMOR, METAL, GLOWM = 0, 1, 2
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.4),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=2.2, rough=0.3),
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

def rivet(b, p, nrm, bn, r=0.013, col=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=METAL)

def glow(b, c, half, a, bb, bn, up=Z):
    bx(b, c, half, a, bb, bn, CYAN, up=up, mat=GLOWM, n=8, e=4)

def stripes(b, c, u, v, nrm, w, h, bn, n=3):
    """Hazard marking: n diagonal black slats on the plate face centred at c (u, v in-plane axes, w along u, h along v)."""
    c, u, v, nrm = V(c), V(u).normalized(), V(v).normalized(), V(nrm).normalized()
    if w < h:
        u, v, w, h = v, u, h, w
    hl = 0.5 * h * 0.92
    span = max(0.0, w / 2 - hl * 0.707 - 0.012)
    dg = (u + v).normalized()
    wd = min(h * 0.13, span * 2 / max(1, n - 1) * 0.25)
    for i in range(n):
        o = span * (2 * i / (n - 1) - 1) if n > 1 else 0.0
        bx(b, c + u * o + nrm * 0.004, dg * hl, wd, 0.009, bn, BLACK, up=nrm, n=8, e=6, bev=0, capk=0.05)

# ------------------------------------------------------------------ torso
SH = V((0.02, 0.40, 2.00))

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.26), (0, 0, 1.40), 'root')
    bone('waist', (0, 0, 1.40), (0.02, 0, 1.66), 'pelvis')
    bone('chest', (0.02, 0, 1.66), (0.04, 0, 2.08), 'waist')
    bone('head', (0.08, 0, 2.14), (0.10, 0, 2.50), 'chest')
    # pelvis: dark core with the hip axle, yellow belt, yellow codpiece with a grey tip, blue rear plate
    bx(b, (0, 0, 1.28), (0, 0.17, 0), 0.13, 0.10, 'pelvis', GREY, mat=METAL)
    bx(b, (0.0, 0, 1.40), (0, 0.19, 0), 0.15, 0.035, 'pelvis', YELLOW)
    P(b, [(0.12, 0, 1.43), (0.17, 0, 1.29), (0.11, 0, 1.08)], [(0.16, 0.05), (0.12, 0.075), (0.06, 0.05)], 'pelvis', YELLOW, up=X)
    P(b, [(0.195, 0, 1.34), (0.215, 0, 1.25), (0.165, 0, 1.13)], [(0.07, 0.03), (0.065, 0.04), (0.035, 0.03)], 'pelvis', YELLOW_L, up=X)
    P(b, [(-0.13, 0, 1.43), (-0.17, 0, 1.29), (-0.12, 0, 1.12)], [(0.16, 0.05), (0.14, 0.07), (0.08, 0.05)], 'pelvis', BLUE_D, up=X)
    # waist: thin ribbed column with pistons
    b.tube([(0, 0, 1.36), (0.015, 0, 1.52), (0.03, 0, 1.72)], [(0.125, 0.10), (0.105, 0.085), (0.13, 0.10)], 'waist', GREY_D,
           up=X, k=22, n=16, e=3.2, mat=METAL, mod=lambda t, th: 1 + 0.09 * sin(t * pi * 7) ** 2)
    for z, w in ((1.47, 0.07), (1.56, 0.08), (1.65, 0.095)):
        bx(b, (0.095 + (z - 1.47) * 0.2, 0, z), (0, w, 0), 0.035, 0.03, 'waist', GREY, mat=METAL)
    for s in (1, -1):
        b.side = s
        cy(b, (0.05, 0.115, 1.50), (0.008, 0.0, 0.10), 0.022, 'waist', GREY_L)
        cy(b, (-0.07, 0.10, 1.54), (0.0, 0.0, 0.14), 0.026, 'waist', GREY)
    b.side = 1
    # chest: blue faceted block narrowing to the waist, yellow breast plate, grey collar
    P(b, [(0.04, -0.31, 1.94), (0.05, -0.18, 1.90), (0.06, 0, 1.89), (0.05, 0.18, 1.90), (0.04, 0.31, 1.94)],
      [(0.15, 0.13), (0.20, 0.20), (0.22, 0.22), (0.20, 0.20), (0.15, 0.13)], 'chest', BLUE, e=5, n=20)
    P(b, [(0.17, 0, 1.86), (0.19, 0, 1.76), (0.12, 0, 1.64)], [(0.20, 0.09), (0.15, 0.08), (0.09, 0.06)], 'chest', BLUE, up=X)
    P(b, [(-0.10, 0, 1.86), (-0.12, 0, 1.76), (-0.08, 0, 1.66)], [(0.20, 0.08), (0.15, 0.07), (0.10, 0.05)], 'chest', BLUE_D, up=X)
    P(b, [(0.235, 0, 2.07), (0.285, 0, 1.95), (0.265, 0, 1.76)], [(0.16, 0.03), (0.15, 0.04), (0.07, 0.035)], 'chest', YELLOW, up=X)
    P(b, [(0.15, 0, 2.13), (0.25, 0, 2.08)], [(0.13, 0.035), (0.10, 0.03)], 'chest', GREY_L, up=Z, mat=METAL)       # collar
    bx(b, (0.265, -0.17, 1.83), (0, 0.045, 0), 0.012, 0.03, 'chest', GREY_D, mat=METAL)                           # vent
    for i in range(3):
        bx(b, (0.28, -0.17, 1.812 + 0.018 * i), (0, 0.038, 0), 0.006, 0.005, 'chest', GREY_L, mat=METAL, n=8, e=4)
    for s in (1, -1):
        b.side = s
        P(b, [(0.21, 0.17, 2.06), (0.26, 0.22, 1.94), (0.22, 0.24, 1.80)], [(0.07, 0.03), (0.08, 0.035), (0.05, 0.03)], 'chest', BLUE_L,
          up=(1, 0.35, 0.1))
        for p in ((0.305, 0.10, 2.02), (0.30, 0.10, 1.88), (0.295, 0.035, 1.79)):
            rivet(b, p, (1, 0, 0.1), 'chest')
        # shoulder axle
        cy(b, SH + V((0, -0.07, 0)), (0, 0.07, 0), 0.105, 'chest', GREY)
        cy(b, SH + V((0, 0.0, 0)), (0, 0.06, 0), 0.07, 'chest', GREY_D)
        # collar blocks beside the neck
        bx(b, (0.05, 0.19, 2.10), (0.12, 0, 0.0), 0.07, 0.045, 'chest', BLUE_D)
    b.side = 1
    # backpack: the jump pack's core between the two pods
    bx(b, (-0.21, 0, 1.96), (0, 0.19, 0), 0.10, 0.19, 'chest', GREY, mat=METAL)
    bx(b, (-0.315, 0, 1.98), (0, 0, 0.13), 0.13, 0.025, 'chest', BLUE, up=X)
    bx(b, (-0.335, 0, 2.03), (0, 0.07, 0), 0.012, 0.03, 'chest', YELLOW)
    glow(b, (-0.345, 0, 1.93), (0, 0.05, 0), 0.008, 0.014, 'chest')
    bx(b, (-0.06, 0, 2.11), (0, 0.17, 0), 0.15, 0.04, 'chest', GREY, mat=METAL)
    # neck: ribbed
    b.tube([(0.07, 0, 2.06), (0.085, 0, 2.20)], [0.07, 0.065], 'chest', GREY_D, k=10, n=12, mat=METAL,
           mod=lambda t, th: 1 + 0.12 * sin(t * pi * 4) ** 2)

def helmet_col(t, th, co):
    return BLUE if abs(co.y) < 0.052 else YELLOW

def build_head(b):
    b.side = 1
    # round helmet, yellow with a blue stripe over the crown
    b.tube([(0.10, 0, 2.17), (0.115, 0, 2.27), (0.11, 0, 2.40), (0.085, 0, 2.50)],
           [(0.115, 0.13), (0.165, 0.19), (0.16, 0.185), (0.085, 0.10)], 'head', helmet_col, up=X, e=2.6, n=28, k=14, capk=0.45)
    bx(b, (0.10, 0, 2.535), (0.085, 0, 0.0), 0.048, 0.012, 'head', BLUE_L)
    # face: dark visor recess, two round eyes, grey muzzle
    bx(b, (0.265, 0, 2.30), (0, 0.125, 0), 0.03, 0.06, 'head', GREY_D, mat=METAL)
    for s in (1, -1):
        b.side = s
        cy(b, (0.285, 0.078, 2.31), (0.022, 0, 0), 0.058, 'head', GREY)
        b.blob((0.312, 0.078, 2.31), (0, 0.04, 0), 0.04, 0.016, 'head', CYAN, up=X, n=12, k=6, mat=GLOWM)
        # brow plates
        bx(b, (0.24, 0.085, 2.385), (0.05, 0.0, -0.025), 0.07, 0.016, 'head', YELLOW_L, up=(0.45, 0, 1))
        # ear discs
        cy(b, (0.08, 0.165, 2.31), (0, 0.03, 0), 0.068, 'head', GREY)
        cy(b, (0.08, 0.20, 2.31), (0, 0.012, 0), 0.035, 'head', GREY_L)
        # antenna
        bone('ant.L' if s > 0 else 'ant.R', (0.07, 0.205, 2.36), (0.0, 0.235, 2.88), 'head', s)
        an = 'ant.L' if s > 0 else 'ant.R'
        cy(b, (0.066, 0.207, 2.39), (-0.005, 0.002, 0.035), 0.022, an, GREY)
        b.tube([(0.062, 0.209, 2.42), (0.0, 0.235, 2.88)], [0.011, 0.008], an, GREY_L, n=8, mat=METAL)
        b.blob((0.0, 0.235, 2.885), (0, 0, 0.016), 0.014, 0.014, an, GREY, n=8, k=4, mat=METAL)
    b.side = 1
    P(b, [(0.22, 0, 2.245), (0.31, 0, 2.20), (0.27, 0, 2.13)], [(0.075, 0.04), (0.06, 0.045), (0.045, 0.035)], 'head', GREY_L, up=X, mat=METAL)
    glow(b, (0.325, 0.0, 2.215), (0, 0.022, 0), 0.006, 0.008, 'head')
    P(b, [(0.14, 0, 2.20), (0.20, 0, 2.15), (0.16, 0, 2.11)], [(0.10, 0.04), (0.09, 0.045), (0.06, 0.035)], 'head', GREY, up=X, mat=METAL)

# ------------------------------------------------------------------ jump pack
PU = V((0.12, 0.35, 1.0)).normalized()          # pod axis, toward the intake
PC = V((-0.43, 0.60, 2.11))                      # pod centre
PF = (X - PU * X.dot(PU)).normalized()           # the pod's forward-facing normal
PO = PU.cross(PF)                                # and its outward one
PH = V((-0.33, 0.36, 2.04))                      # pod pivot on the strut

def build_pod(b, s):
    b.side = s
    pod = 'pod.L' if s > 0 else 'pod.R'
    bone(pod, PH, PC + PU * 0.30, 'chest', s)
    U, C, F, O = PU, PC, PF, PO
    # strut from the backpack and the pivot block
    P(b, [(-0.24, 0.12, 2.00), PH], [(0.07, 0.055), (0.06, 0.05)], 'chest', GREY, mat=METAL)
    cy(b, PH, F * 0.075, 0.075, 'chest', GREY_L, up=U)
    bx(b, PH.lerp(C, 0.5), (C - PH) * 0.5, 0.06, 0.09, pod, GREY_D, up=U, mat=METAL)
    # nozzle and its glow
    P(b, [C - U * 0.37, C - U * 0.30, C - U * 0.22], [0.14, 0.16, 0.185], pod, GREY, up=F, e=2, n=24, hard=50, mat=METAL)
    cy(b, C - U * 0.375, U * 0.012, 0.115, pod, CYAN, up=F, mat=GLOWM, n=20)
    # shell
    P(b, [C - U * 0.24, C - U * 0.12, C + U * 0.14, C + U * 0.20], [0.19, 0.205, 0.205, 0.198], pod, YELLOW, up=F, e=2, n=24, hard=50)
    cy(b, C - U * 0.215, U * 0.022, 0.20, pod, GREY_L, up=F, n=24)
    P(b, [C + O * 0.185 - U * 0.19, C + O * 0.205 - U * 0.02, C + O * 0.19 + U * 0.15], [(0.10, 0.03), (0.11, 0.035), (0.09, 0.03)],
      pod, YELLOW_L, up=O)
    stripes(b, C + O * 0.243 - U * 0.02, U, F, O, 0.26, 0.17, pod)
    bx(b, C + F * 0.19 - U * 0.03, U * 0.15, 0.08, 0.03, pod, YELLOW_L, up=F)
    bx(b, C - F * 0.19 - U * 0.03, U * 0.16, 0.09, 0.03, pod, YELLOW_D, up=F)
    bx(b, C + (O + F).normalized() * 0.205 - U * 0.15, U * 0.06, 0.05, 0.025, pod, GREY, up=(O + F), mat=METAL)
    for a in (0.5, 2.6, 4.2):
        rivet(b, C + (F * cos(a) + O * sin(a)) * 0.207 + U * 0.16, F * cos(a) + O * sin(a), pod)
    # intake: open ring, dark fan disc, blades and spinner
    b.tube([C + U * 0.18, C + U * 0.26, C + U * 0.345], [0.207, 0.215, 0.195], pod, GREY_L, up=F, n=24, mat=METAL, caps=(True, False))
    cy(b, C + U * 0.275, U * 0.02, 0.19, pod, GREY_D, up=F, n=24)
    for i in range(9):
        a = 2 * pi * i / 9
        r = F * cos(a) + O * sin(a)
        t = F * -sin(a) + O * cos(a)
        bx(b, C + U * 0.305 + r * 0.12, r * 0.065, 0.03, 0.005, pod, GREY, up=(U + t * 0.5), mat=METAL, n=8, e=4, bev=0)
    b.tube([C + U * 0.28, C + U * 0.33, C + U * 0.405], [0.07, 0.055, 0.004], pod, GREY_L, up=F, n=12, mat=METAL)

# ------------------------------------------------------------------ arms and pistols
EL, WR = V((-0.04, 0.52, 1.53)), V((0.09, 0.52, 1.09))
AD = (WR - EL).normalized()
AF = AD.cross(Y).normalized()      # the forearm's forward-facing normal (thumb side)
FIST = WR + AD * 0.105
G0 = FIST + AF * 0.115             # the pistol's axis runs from here along the forearm
GLEN = 0.47
MUZZLE = G0 + AD * GLEN

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ha, gu = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'hand', 'pistol'))
    bone(pa, SH, SH + V((0, 0.2, 0.15)), 'chest', s)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s)
    bone(ha, WR, FIST, fa, s); bone(gu, G0, MUZZLE, ha, s)
    # pauldron: sloped yellow box with hazard marks on top, front and outside
    up = V((0, 0.38, 1)).normalized()
    out = V((0, 1, -0.38)).normalized()
    pc = V((0.02, 0.50, 2.07))
    P(b, [pc - X * 0.17, pc - X * 0.10 + up * 0.02, pc + X * 0.12 + up * 0.02, pc + X * 0.19 - up * 0.015],
      [(0.11, 0.10), (0.145, 0.135), (0.145, 0.135), (0.12, 0.11)], pa, YELLOW, up=up, e=5, n=20)
    stripes(b, pc + up * 0.156 + X * 0.01, X, out, up, 0.26, 0.20, pa)
    stripes(b, pc + out * 0.146 + X * 0.01, X, up, out, 0.26, 0.18, pa)
    bx(b, pc + X * 0.19 - up * 0.015, up * 0.085, 0.10, 0.016, pa, YELLOW_L, up=X)
    bx(b, pc - X * 0.17, up * 0.08, 0.09, 0.016, pa, YELLOW_D, up=X)
    P(b, [pc + out * 0.12 - up * 0.12 - X * 0.12, pc + out * 0.13 - up * 0.18, pc + out * 0.12 - up * 0.13 + X * 0.13],
      [(0.03, 0.045), (0.035, 0.065), (0.03, 0.045)], pa, GREY_L, up=up, e=5, mat=METAL)
    for dx in (-0.11, 0.13):
        rivet(b, pc + out * 0.15 + up * 0.08 + X * dx, out, pa)
        rivet(b, pc + out * 0.15 - up * 0.07 + X * dx, out, pa)
    # upper arm: thin grey actuator with a collar and a piston
    ud = (EL - SH).normalized()
    uf = ud.cross(Y).normalized()
    P(b, [SH + ud * 0.04, EL - ud * 0.04], [0.058, 0.05], ua, GREY, up=uf, e=2.5, mat=METAL, hard=50)
    P(b, [SH.lerp(EL, 0.30), SH.lerp(EL, 0.62)], [(0.07, 0.075), (0.065, 0.07)], ua, GREY_L, up=uf, mat=METAL)
    cy(b, SH.lerp(EL, 0.62) - uf * 0.075, ud * 0.13, 0.02, ua, GREY_L)
    cy(b, SH + ud * 0.02, ud * 0.035, 0.085, ua, GREY_D)
    # elbow
    cy(b, EL, (0, 0.085, 0), 0.075, fa, GREY)
    cy(b, EL, (0, 0.10, 0), 0.035, fa, GREY_L)
    bx(b, EL + Y * 0.106, AF * 0.03, 0.007, 0.004, fa, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    # forearm gauntlet: yellow with hazard marks outside, blue inner plate, grey cuff
    P(b, [EL + AD * 0.07, EL.lerp(WR, 0.34), EL.lerp(WR, 0.80), WR - AD * 0.03], [(0.065, 0.065), (0.10, 0.105), (0.095, 0.10), (0.075, 0.08)],
      fa, YELLOW, up=AF, e=5, n=20)
    stripes(b, EL.lerp(WR, 0.57) + Y * 0.104, AD, AF, Y, 0.26, 0.15, fa)
    stripes(b, EL.lerp(WR, 0.57) + AF * 0.109, AD, Y, AF, 0.26, 0.14, fa)
    bx(b, EL.lerp(WR, 0.58) - Y * 0.10, AD * 0.13, 0.07, 0.018, fa, BLUE, up=Y)
    bx(b, EL.lerp(WR, 0.58) - AF * 0.105, AD * 0.12, 0.06, 0.018, fa, YELLOW_D, up=AF)
    P(b, [WR - AD * 0.05, WR + AD * 0.01], [(0.085, 0.09), (0.08, 0.085)], fa, GREY_L, up=AF, e=5, mat=METAL)
    # wrist and fist
    cy(b, WR + AD * 0.02, AD * 0.03, 0.05, ha, GREY_D)
    bx(b, FIST - AD * 0.005 + Y * 0.012, AD * 0.06, 0.06, 0.05, ha, YELLOW, up=Y)
    bx(b, FIST + Y * 0.066, AD * 0.045, 0.045, 0.008, ha, YELLOW_L, up=Y)
    for i, df in enumerate((-0.036, -0.012, 0.012, 0.036)):
        o = AD * df
        P(b, [FIST + AF * 0.03 + Y * 0.05 + o, FIST + AF * 0.085 + Y * 0.03 + o, FIST + AF * 0.09 - Y * 0.03 + o, FIST + AF * 0.04 - Y * 0.05 + o],
          [(0.013, 0.015)] * 4, ha, GREY, up=AD, e=4, n=8, mat=METAL, hard=40)
    # gauss pistol: grip in the fist, receiver, glowing rails, yellow shroud, barrel
    r = gu
    bx(b, FIST + AF * 0.04, AF * 0.075, 0.024, 0.03, r, RUST, up=AD, mat=METAL)
    P(b, [G0 - AD * 0.12, G0 - AD * 0.02, G0 + AD * 0.20], [(0.034, 0.05), (0.038, 0.06), (0.038, 0.058)], r, GUN, up=AF, mat=METAL)
    bx(b, G0 - AD * 0.06 + AF * 0.068, AD * 0.05, 0.016, 0.014, r, GREY_D, up=AF, mat=METAL)          # rear sight
    bx(b, G0 + AD * 0.09 - AF * 0.075, AF * 0.03, 0.022, 0.04, r, GREY_D, up=AD, mat=METAL)           # trigger guard block
    for sy in (1, -1):
        glow(b, G0 + AD * 0.10 + Y * 0.040 * sy, AD * 0.055, 0.005, 0.02, r, up=AF)
    P(b, [G0 + AD * 0.20, G0 + AD * 0.40], [(0.042, 0.062), (0.04, 0.055)], r, YELLOW, up=AF)
    for t in (0.25, 0.30, 0.35):
        bx(b, G0 + AD * t + AF * 0.06, Y * 0.03, 0.012, 0.006, r, GREY_D, up=AF, mat=METAL, n=8, e=4, bev=0)
    bx(b, G0 + AD * 0.30 + AF * 0.0, AD * 0.085, 0.046, 0.012, r, GREY, up=AF, mat=METAL)                # rail slot
    for sy in (1, -1):
        glow(b, G0 + AD * 0.30 + Y * 0.045 * sy, AD * 0.06, 0.004, 0.008, r, up=AF)
    cy(b, G0 + AD * 0.425, AD * 0.035, 0.03, r, GREY_L, up=AF)
    cy(b, G0 + AD * (GLEN - 0.012), AD * 0.012, 0.036, r, GUN, up=AF)
    cy(b, G0 + AD * GLEN, AD * 0.006, 0.018, r, GREY_D, up=AF)

# ------------------------------------------------------------------ legs
HIP, ANK = V((0.0, 0.25, 1.28)), V((-0.04, 0.36, 0.17))
L1, L2 = 0.62, 0.60
POLE = V((1, 0, 0.15))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.30, 0, -0.12))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th, HIP, KNEE, 'pelvis', s); bone(sh, KNEE, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td = (KNEE - HIP).normalized(); tf = td.cross(Y).normalized()
    sd = (ANK - KNEE).normalized(); sf = sd.cross(Y).normalized()
    # hip: axle and round blue cover disc
    cy(b, HIP - Y * 0.03, (0, 0.08, 0), 0.10, th, GREY_D)
    cy(b, HIP + Y * 0.085, (0, 0.03, 0), 0.105, th, BLUE)
    cy(b, HIP + Y * 0.12, (0, 0.012, 0), 0.05, th, GREY_L)
    bx(b, HIP + Y * 0.134, tf * 0.04, 0.008, 0.004, th, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    # thigh: blue shell above, bare grey plating below
    P(b, [HIP + td * 0.05, HIP.lerp(KNEE, 0.35), HIP.lerp(KNEE, 0.62)], [(0.10, 0.10), (0.125, 0.13), (0.115, 0.12)], th, BLUE, up=tf, e=5, n=20)
    P(b, [HIP.lerp(KNEE, 0.58), HIP.lerp(KNEE, 0.80), KNEE - td * 0.04], [(0.105, 0.11), (0.095, 0.10), (0.07, 0.075)], th, GREY_L, up=tf, e=5, n=20,
      mat=METAL)
    P(b, [HIP.lerp(KNEE, 0.12) + tf * 0.115, HIP.lerp(KNEE, 0.40) + tf * 0.135, HIP.lerp(KNEE, 0.60) + tf * 0.125],
      [(0.08, 0.02), (0.10, 0.025), (0.09, 0.02)], th, BLUE_L, up=tf)
    bx(b, HIP.lerp(KNEE, 0.48) + Y * 0.125, td * 0.07, 0.05, 0.02, th, GREY, up=Y, mat=METAL)
    bx(b, HIP.lerp(KNEE, 0.42) - tf * 0.125, td * 0.14, 0.07, 0.02, th, BLUE_D, up=tf)
    cy(b, HIP.lerp(KNEE, 0.72) - tf * 0.10, td * 0.12, 0.028, th, GREY)
    # knee: axle and yellow cap
    cy(b, KNEE, (0, 0.105, 0), 0.085, sh, GREY)
    cy(b, KNEE, (0, 0.12, 0), 0.04, sh, GREY_L)
    bx(b, KNEE + Y * 0.126, sf * 0.03, 0.007, 0.004, sh, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    P(b, [KNEE + sf * 0.09 - sd * 0.08, KNEE + sf * 0.125 + sd * 0.02, KNEE + sf * 0.10 + sd * 0.12],
      [(0.075, 0.025), (0.09, 0.035), (0.065, 0.025)], sh, YELLOW, up=sf)
    # shin: yellow hazard greave, thin strut to the ankle
    P(b, [KNEE + sd * 0.08, KNEE.lerp(ANK, 0.32), KNEE.lerp(ANK, 0.66), KNEE.lerp(ANK, 0.76)],
      [(0.075, 0.075), (0.095, 0.105), (0.085, 0.09), (0.06, 0.065)], sh, YELLOW, up=sf, e=5, n=20)
    stripes(b, KNEE.lerp(ANK, 0.46) + sf * 0.103, sd, Y, sf, 0.24, 0.13, sh)
    stripes(b, KNEE.lerp(ANK, 0.46) + Y * 0.094, sd, sf, Y, 0.24, 0.13, sh)
    bx(b, KNEE.lerp(ANK, 0.46) - sf * 0.10, sd * 0.11, 0.06, 0.018, sh, YELLOW_D, up=sf)
    bx(b, KNEE.lerp(ANK, 0.46) - Y * 0.09, sd * 0.11, 0.06, 0.016, sh, BLUE, up=Y)
    P(b, [KNEE.lerp(ANK, 0.72), ANK - sd * 0.03], [0.05, 0.045], sh, GREY, up=sf, e=3, mat=METAL, hard=50)
    cy(b, KNEE.lerp(ANK, 0.82) - sf * 0.055, sd * 0.07, 0.02, sh, GREY_L)
    # ankle and foot: blue instep, two toe claws, heel spur
    a = ANK
    cy(b, a, (0, 0.085, 0), 0.062, ft, GREY)
    cy(b, a, (0, 0.10, 0), 0.03, ft, GREY_L)
    bx(b, (a.x + 0.03, a.y, 0.06), (0.11, 0, 0), 0.085, 0.055, ft, GREY, mat=METAL)
    P(b, [(a.x - 0.07, a.y, 0.15), (a.x + 0.07, a.y, 0.15), (a.x + 0.17, a.y, 0.10)], [(0.085, 0.04), (0.095, 0.04), (0.085, 0.028)],
      ft, BLUE, up=(0.3, 0, 1))
    for dy in (-0.052, 0.052):
        P(b, [(a.x + 0.12, a.y + dy, 0.065), (a.x + 0.24, a.y + dy, 0.055), (a.x + 0.31, a.y + dy, 0.035)],
          [(0.04, 0.05), (0.04, 0.045), (0.035, 0.028)], ft, GREY_L, mat=METAL)
        bx(b, (a.x + 0.21, a.y + dy, 0.107), (0.05, 0, -0.01), 0.034, 0.012, ft, GREY_D, mat=METAL)
    P(b, [(a.x - 0.06, a.y, 0.075), (a.x - 0.16, a.y, 0.05)], [(0.06, 0.06), (0.045, 0.04)], ft, GREY_D, mat=METAL)

def build(b):
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_pod(b, s)
        build_arm(b, s)
        build_leg(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 16, 24
STRIDE, DUTY = 0.84, 0.44
d = radians

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.30, s=s, droop=38)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def run_cycle(f):
    """A quick run in place: forward lean, a flight phase between the steps, bent arms pumping against the legs."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    c = cos(w - 2 * pi * DUTY / 2 + pi / 2)       # +1 when the left foot is farthest forward (touch-down)
    c = cos(w)
    up = cos(2 * (w - 2 * pi * (DUTY + 0.03)))     # +1 in the middle of each flight phase
    fk = {
        'pelvis': (Ry(d(9)) @ Rz(d(-6.0) * c) @ Rx(d(2.0) * sin(w - 0.3)), (0.02, 0.02 * sin(w - 0.3), -0.075 + 0.045 * up)),
        'waist': (Rz(d(5.0) * c) @ Ry(d(2.0) * up),),
        'chest': (Rz(d(7.0) * c) @ Ry(d(3)),),
        'head': (Rz(d(-6.0) * c) @ Ry(d(-10) - d(2.0) * up),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        sw = s * c             # the arm swings against its own leg: back when the leg is forward
        fk['uarm' + sfx] = (Ry(d(8) + d(26) * sw) @ Rx(d(-3.0) * s),)
        fk['pauld' + sfx] = (Ry(d(8) * sw),)
        fk['farm' + sfx] = (Ry(d(-52) + d(16) * s * cos(w - 0.5)),)
        fk['hand' + sfx] = (Ry(d(4) * s * cos(w - 1.0)),)
        fk['pod' + sfx] = (Ry(d(-2.5) * up) @ Rx(d(1.5) * s * sin(2 * w + 0.8)),)
        fk['ant' + sfx] = (Ry(d(7) * cos(2 * (w - 2 * pi * (DUTY + 0.03)) - 1.2) - d(5)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), {}

SHOTS = ((1, 7), (-1, 10), (1, 13), (-1, 16))   # (side, pose frame): left, right, left, right
AIM = atan2(-AD.z, AD.x)                         # pitch that brings the hanging forearm level
UA = d(58)                                       # how far the upper arm swings forward

def kick(f, s):
    return sum(curve([(t, 0, 's'), (t + 1, 1, 'o'), (t + 4, 0, 's')], f) for sd, t in SHOTS if sd == s)

def attack(f):
    """Dual Gauss Pistols: both arms bring the pistols level (0-5), four alternating shots with recoil
    (left 7, right 10, left 13, right 16), then back to the rest pose (19-24). The feet stay planted."""
    a = curve([(0, 0, 's'), (5, 1, 's'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    kl, kr = kick(f, 1), kick(f, -1)
    tw = kl - kr                                  # the torso gives way on the firing side
    fk = {
        'pelvis': (Ry(d(2) * a), (-0.05 * a - 0.012 * (kl + kr), 0, -0.07 * a)),
        'waist': (Rz(d(-3.0) * tw),),
        'chest': (Rz(d(-3.5) * tw) @ Ry(d(-2.0) * a - d(1.2) * (kl + kr)),),
        'head': (Rz(d(4.0) * tw) @ Ry(d(4) * a),),
    }
    for s, sfx, k in ((1, '.L', kl), (-1, '.R', kr)):
        fk['pauld' + sfx] = (Ry(-UA * 0.4 * a),)
        fk['uarm' + sfx] = (Rz(d(3.5) * tw * a) @ Ry(-UA * a + d(5) * k) @ Rx(d(-4) * s * a), (-0.03 * k, 0, 0))
        fk['farm' + sfx] = (Ry((-(AIM - UA) + d(2.0)) * a - d(15) * k),)
        fk['hand' + sfx] = (Ry(d(-6) * k),)
        fk['pistol' + sfx] = (Ry(0.0), (-0.05 * k, 0, 0.0))
        fk['pod' + sfx] = (Ry(d(4) * a + d(2) * k),)
        fk['ant' + sfx] = (Ry(d(-6) * a + d(5) * (kl + kr)),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
FXC = (0.10, 0.85, 1.0)
_shot = {}

def _muzzle(i):
    """Muzzle position and direction of shot i (cached on the first call, just before the firing frame)."""
    if i not in _shot:
        pb = bpy.data.objects['jet_jumperRig'].pose.bones['pistol.L' if SHOTS[i][0] > 0 else 'pistol.R']
        dr = (pb.tail - pb.head).normalized()
        _shot[i] = (pb.tail + dr * 0.03, dr)
    return _shot[i]

def bolt(i, perp, speed=1.15, w=0.075):
    """Half of a flat streak (two crossed streaks per bolt) flying off along the barrel. The window opens early
    with the streak still at the muzzle, because the kit dims the first and last samples of a trail."""
    def seg(fr):
        m, dr = _muzzle(i)
        side = dr.cross(V((0, 0, 1))).normalized()
        upv = side.cross(dr)
        p = m + dr * (0.05 + speed * max(0.0, fr - (SHOTS[i][1] + 0.5)))
        o = (side * perp[0] + upv * perp[1]) * w
        return p + o, p
    return seg

def flash(i, turn0, ln, rad):
    """Muzzle flash: a segment from the muzzle sweeps once around the barrel axis and leaves a cone."""
    def seg(fr):
        m, dr = _muzzle(i)
        side = dr.cross(V((0, 0, 1))).normalized()
        upv = side.cross(dr)
        u = (fr - SHOTS[i][1]) / 1.5
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + upv * sin(ang)) * rad
    return seg

def trails():
    out = []
    for i, (s, t) in enumerate(SHOTS):
        f0 = t + 1           # the scene frame of pose frame t
        for turn0, ln, rad, sp in ((0.0, 0.24, 0.16, 0.25), (pi, 0.34, 0.07, 0)):
            out.append(dict(seg=flash(i, turn0, ln, rad), window=(f0 - 2.0, f0 + 0.5), reach=1.0, sparks=sp, fade=2.6))
        for perp in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            out.append(dict(seg=bolt(i, perp), window=(f0 - 2.0, f0 + 4.5), reach=1.0, sparks=0, fade=3.0))
    return out

def cyan_bloom(path):
    """The kit's bloom, limited to cyan pixels: the stock one also blooms the sunlit yellow armour and washes it out
    to white in the attack clip only."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 2:3] > a[:, :, 0:1] * 1.15)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = cyan_bloom

UNIT = dict(
    slug='jet_jumper',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/jet_jumper_idle.png',
    describe='a slender two-legged scout robot in yellow and blue armour with two jet thruster pods on its back, two antennae on its round helmet, two glowing cyan eyes and a pistol in each hand',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, yellow and black hazard stripes, dark grey gunmetal joints and pistons, glowing cyan lights.',
    materials=MATS,
    build=build,
    limb_bones=('thigh', 'shin', 'foot', 'pauld', 'uarm', 'farm', 'hand', 'pistol'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=run_cycle, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
