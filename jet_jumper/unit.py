"""Thruster Hound (Automaton Directorate, slug jet_jumper): a slender two-legged scout android in yellow and blue
armour with two jump-pack thruster pods on its back and a gauss pistol in each hand.
Run: ../kit/unit.sh jet_jumper stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

BLUE = L(0.26, 0.39, 0.61); BLUE_L = L(0.36, 0.49, 0.70); BLUE_D = L(0.16, 0.25, 0.42)
GREY = L(0.24, 0.24, 0.25); GREY_L = L(0.46, 0.47, 0.48); GREY_D = L(0.12, 0.12, 0.13)
YELLOW = L(0.87, 0.67, 0.17); YELLOW_L = L(0.93, 0.76, 0.28); YELLOW_D = L(0.64, 0.46, 0.12)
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

# ------------------------------------------------------------------ helpers for re-proportioning
def remap(b, n0, fn):
    """Moves every vertex made since vertex count n0 through fn(co, side) (used to rescale whole sub-assemblies)."""
    b.bm.verts.ensure_lookup_table()
    for v in list(b.bm.verts)[n0:]:
        s = 1 if v.co.y >= 0 else -1
        v.co = fn(v.co.copy(), s)

def nv(b):
    return len(b.bm.verts)

# ------------------------------------------------------------------ torso
SH = V((0.0, 0.33, 2.23))

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.50), (0, 0, 1.64), 'root')
    bone('waist', (0, 0, 1.64), (0.02, 0, 1.93), 'pelvis')
    bone('chest', (0.02, 0, 1.93), (0.03, 0, 2.32), 'waist')
    bone('head', (0.05, 0, 2.42), (0.07, 0, 2.78), 'chest')
    # pelvis: dark core with the hip axle, yellow belt, yellow codpiece with a raised tip, blue rear plate
    bx(b, (0, 0, 1.51), (0, 0.13, 0), 0.10, 0.08, 'pelvis', GREY, mat=METAL)
    bx(b, (0.0, 0, 1.615), (0, 0.165, 0), 0.125, 0.03, 'pelvis', YELLOW)
    bx(b, (0.0, 0, 1.652), (0, 0.14, 0), 0.105, 0.012, 'pelvis', YELLOW_D)
    P(b, [(0.10, 0, 1.64), (0.145, 0, 1.50), (0.09, 0, 1.31)], [(0.135, 0.045), (0.10, 0.065), (0.05, 0.04)], 'pelvis', YELLOW, up=X)
    P(b, [(0.165, 0, 1.56), (0.188, 0, 1.47), (0.135, 0, 1.35)], [(0.06, 0.025), (0.055, 0.035), (0.03, 0.025)], 'pelvis', YELLOW_L, up=X)
    P(b, [(-0.10, 0, 1.64), (-0.14, 0, 1.50), (-0.10, 0, 1.35)], [(0.135, 0.045), (0.115, 0.06), (0.065, 0.04)], 'pelvis', BLUE_D, up=X)
    # waist: thin ribbed column with stepped plates and pistons
    b.tube([(0, 0, 1.58), (0.012, 0, 1.76), (0.025, 0, 1.97)], [(0.10, 0.085), (0.078, 0.068), (0.105, 0.085)], 'waist', GREY_D,
           up=X, k=22, n=16, e=3.2, mat=METAL, mod=lambda t, th: 1 + 0.09 * sin(t * pi * 7) ** 2)
    for z, w in ((1.70, 0.052), (1.79, 0.062), (1.88, 0.076)):
        bx(b, (0.072 + (z - 1.70) * 0.16, 0, z), (0, w, 0), 0.03, 0.028, 'waist', GREY, mat=METAL)
    for s in (1, -1):
        b.side = s
        cy(b, (0.04, 0.09, 1.74), (0.006, 0.0, 0.10), 0.018, 'waist', GREY_L)
        cy(b, (-0.055, 0.078, 1.77), (0.0, 0.0, 0.13), 0.022, 'waist', GREY)
    b.side = 1
    # chest: blue faceted wedge, broad at the shoulders and narrow at the waist; yellow breast plate, grey collar
    P(b, [(0.03, -0.24, 2.17), (0.04, -0.14, 2.13), (0.05, 0, 2.12), (0.04, 0.14, 2.13), (0.03, 0.24, 2.17)],
      [(0.12, 0.105), (0.165, 0.165), (0.18, 0.185), (0.165, 0.165), (0.12, 0.105)], 'chest', BLUE, e=5, n=20)
    P(b, [(0.14, 0, 2.09), (0.155, 0, 2.00), (0.10, 0, 1.89)], [(0.165, 0.075), (0.12, 0.065), (0.075, 0.05)], 'chest', BLUE, up=X)
    P(b, [(-0.08, 0, 2.09), (-0.10, 0, 2.00), (-0.065, 0, 1.91)], [(0.165, 0.065), (0.12, 0.06), (0.08, 0.04)], 'chest', BLUE_D, up=X)
    P(b, [(0.195, 0, 2.30), (0.238, 0, 2.19), (0.218, 0, 2.00)], [(0.135, 0.026), (0.125, 0.034), (0.058, 0.03)], 'chest', YELLOW, up=X)
    P(b, [(0.225, 0, 2.27), (0.262, 0, 2.19), (0.245, 0, 2.08)], [(0.075, 0.012), (0.07, 0.014), (0.035, 0.012)], 'chest', YELLOW_L, up=X)
    P(b, [(0.12, 0, 2.335), (0.21, 0, 2.295)], [(0.105, 0.03), (0.08, 0.026)], 'chest', GREY_L, up=Z, mat=METAL)       # collar
    bx(b, (0.215, -0.145, 2.06), (0, 0.04, 0), 0.012, 0.027, 'chest', GREY_D, mat=METAL)                           # vent
    for i in range(3):
        bx(b, (0.229, -0.145, 2.044 + 0.016 * i), (0, 0.034, 0), 0.006, 0.0045, 'chest', GREY_L, mat=METAL, n=8, e=4)
    for s in (1, -1):
        b.side = s
        P(b, [(0.17, 0.145, 2.28), (0.21, 0.185, 2.17), (0.18, 0.195, 2.05)], [(0.055, 0.025), (0.065, 0.03), (0.04, 0.025)], 'chest', BLUE_L,
          up=(1, 0.35, 0.1))
        for p in ((0.255, 0.085, 2.25), (0.25, 0.085, 2.12), (0.245, 0.03, 2.03)):
            rivet(b, p, (1, 0, 0.1), 'chest')
        # shoulder axle
        cy(b, SH + V((0, -0.06, 0)), (0, 0.06, 0), 0.085, 'chest', GREY)
        cy(b, SH + V((0, 0.0, 0)), (0, 0.05, 0), 0.058, 'chest', GREY_D)
        # collar blocks beside the neck
        bx(b, (0.04, 0.155, 2.325), (0.10, 0, 0.0), 0.055, 0.036, 'chest', BLUE_D)
    b.side = 1
    # backpack: the jump pack's core between the two pods
    bx(b, (-0.17, 0, 2.19), (0, 0.15, 0), 0.085, 0.16, 'chest', GREY, mat=METAL)
    bx(b, (-0.262, 0, 2.21), (0, 0, 0.11), 0.11, 0.022, 'chest', BLUE, up=X)
    bx(b, (-0.28, 0, 2.25), (0, 0.06, 0), 0.011, 0.026, 'chest', YELLOW)
    glow(b, (-0.288, 0, 2.165), (0, 0.045, 0), 0.007, 0.012, 'chest')
    bx(b, (-0.05, 0, 2.325), (0, 0.135, 0), 0.12, 0.033, 'chest', GREY, mat=METAL)
    # neck: ribbed
    b.tube([(0.05, 0, 2.28), (0.062, 0, 2.46)], [0.058, 0.052], 'chest', GREY_D, k=10, n=12, mat=METAL,
           mod=lambda t, th: 1 + 0.12 * sin(t * pi * 4) ** 2)

def helmet_col(t, th, co):
    return BLUE if abs(co.y) < 0.052 else YELLOW

HO, HC, HS = V((0.10, 0, 2.33)), V((0.075, 0, 2.625)), 0.93     # the head is built at its old place and size, then moved
def hmap(co, s=1):
    return HC + (co - HO) * HS

def build_head(b):
    b.side = 1
    n0 = nv(b)
    # round helmet, yellow with a blue stripe over the crown
    b.tube([(0.10, 0, 2.17), (0.115, 0, 2.27), (0.11, 0, 2.40), (0.085, 0, 2.50)],
           [(0.115, 0.13), (0.165, 0.19), (0.16, 0.185), (0.085, 0.10)], 'head', helmet_col, up=X, e=2.6, n=28, k=14, capk=0.45)
    bx(b, (0.10, 0, 2.535), (0.085, 0, 0.0), 0.048, 0.012, 'head', BLUE_L)
    # face: dark visor recess, two round eyes, grey muzzle
    bx(b, (0.265, 0, 2.30), (0, 0.125, 0), 0.03, 0.06, 'head', GREY_D, mat=METAL)
    for s in (1, -1):
        b.side = s
        an = 'ant.L' if s > 0 else 'ant.R'
        bone(an, hmap(V((0.07, 0.205, 2.36))), hmap(V((0.0, 0.235, 2.88))), 'head', s)
        cy(b, (0.285, 0.078, 2.31), (0.022, 0, 0), 0.058, 'head', GREY)
        b.blob((0.312, 0.078, 2.31), (0, 0.04, 0), 0.04, 0.016, 'head', CYAN, up=X, n=12, k=6, mat=GLOWM)
        # brow plates
        bx(b, (0.24, 0.085, 2.385), (0.05, 0.0, -0.025), 0.07, 0.016, 'head', YELLOW_L, up=(0.45, 0, 1))
        # ear discs
        cy(b, (0.08, 0.165, 2.31), (0, 0.03, 0), 0.068, 'head', GREY)
        cy(b, (0.08, 0.20, 2.31), (0, 0.012, 0), 0.035, 'head', GREY_L)
        # antenna
        cy(b, (0.066, 0.207, 2.39), (-0.005, 0.002, 0.035), 0.022, an, GREY)
        b.tube([(0.062, 0.209, 2.42), (0.0, 0.235, 2.88)], [0.013, 0.010], an, GREY_L, n=8, mat=METAL)
        b.blob((0.0, 0.235, 2.885), (0, 0, 0.016), 0.016, 0.016, an, GREY, n=8, k=4, mat=METAL)
    b.side = 1
    P(b, [(0.22, 0, 2.245), (0.31, 0, 2.20), (0.27, 0, 2.13)], [(0.075, 0.04), (0.06, 0.045), (0.045, 0.035)], 'head', GREY_L, up=X, mat=METAL)
    glow(b, (0.325, 0.0, 2.215), (0, 0.022, 0), 0.006, 0.008, 'head')
    P(b, [(0.14, 0, 2.20), (0.20, 0, 2.15), (0.16, 0, 2.11)], [(0.10, 0.04), (0.09, 0.045), (0.06, 0.035)], 'head', GREY, up=X, mat=METAL)
    remap(b, n0, hmap)

# ------------------------------------------------------------------ jump pack
PU = V((0.12, 0.35, 1.0)).normalized()          # pod axis, toward the intake
PC = V((-0.43, 0.60, 2.11))                      # pod centre as built (old size); moved to PCN and scaled by PK
PF = (X - PU * X.dot(PU)).normalized()           # the pod's forward-facing normal
PO = PU.cross(PF)                                # and its outward one
PCN, PK = V((-0.38, 0.36, 2.42)), 0.70
PHN = V((-0.27, 0.22, 2.30))                     # pod pivot on the strut

def pmap(co, s):
    q = V((co.x, co.y * s, co.z))
    q = PCN + (q - PC) * PK
    return V((q.x, q.y * s, q.z))

def build_pod(b, s):
    b.side = s
    pod = 'pod.L' if s > 0 else 'pod.R'
    bone(pod, PHN, PCN + PU * 0.30 * PK, 'chest', s)
    U, C, F, O = PU, PC, PF, PO
    # strut from the backpack and the pivot block
    P(b, [(-0.20, 0.10, 2.22), PHN], [(0.055, 0.045), (0.05, 0.04)], 'chest', GREY, mat=METAL)
    cy(b, PHN, F * 0.06, 0.06, 'chest', GREY_L, up=U)
    P(b, [PHN, PCN - PO * 0.10 - PF * 0.0], [(0.05, 0.07), (0.05, 0.075)], pod, GREY_D, up=U, mat=METAL)
    n0 = nv(b)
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
    remap(b, n0, lambda co, _s: pmap(co, s))

# ------------------------------------------------------------------ arms and pistols
EL, WR = V((-0.06, 0.52, 1.84)), V((0.06, 0.545, 1.43))
AD = (WR - EL).normalized()
AF = AD.cross(Y).normalized()      # the forearm's forward-facing normal (thumb side)
FIST = WR + AD * 0.095
G0 = FIST + AF * 0.105             # the pistol's axis runs from here along the forearm
GLEN = 0.50
MUZZLE = G0 + AD * GLEN

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ha, gu = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'hand', 'pistol'))
    bone(pa, SH, SH + V((0, 0.2, 0.15)), 'chest', s)
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s)
    bone(ha, WR, FIST, fa, s); bone(gu, G0, MUZZLE, ha, s)
    # mark for the game: where the shot leaves the pistol and its direction
    bone('fx_muzzle' + sfx, MUZZLE, MUZZLE + AD * 0.1, gu, s)
    # pauldron: sloped yellow box with hazard marks on top, front and outside, a raised rim plate and a grey skirt
    up = V((0, 0.38, 1)).normalized()
    out = V((0, 1, -0.38)).normalized()
    pc = V((0.01, 0.415, 2.29))
    P(b, [pc - X * 0.145, pc - X * 0.085 + up * 0.017, pc + X * 0.10 + up * 0.017, pc + X * 0.16 - up * 0.013],
      [(0.092, 0.085), (0.122, 0.113), (0.122, 0.113), (0.10, 0.092)], pa, YELLOW, up=up, e=5, n=20)
    stripes(b, pc + up * 0.131 + X * 0.01, X, out, up, 0.22, 0.17, pa)
    stripes(b, pc + out * 0.123 + X * 0.01, X, up, out, 0.22, 0.15, pa)
    bx(b, pc + X * 0.16 - up * 0.013, up * 0.07, 0.085, 0.014, pa, YELLOW_L, up=X)
    bx(b, pc - X * 0.145, up * 0.068, 0.076, 0.014, pa, YELLOW_D, up=X)
    P(b, [pc + out * 0.10 - up * 0.10 - X * 0.10, pc + out * 0.11 - up * 0.15, pc + out * 0.10 - up * 0.11 + X * 0.11],
      [(0.026, 0.038), (0.03, 0.055), (0.026, 0.038)], pa, GREY_L, up=up, e=5, mat=METAL)
    for dx in (-0.09, 0.11):
        rivet(b, pc + out * 0.127 + up * 0.068 + X * dx, out, pa)
        rivet(b, pc + out * 0.127 - up * 0.06 + X * dx, out, pa)
    # upper arm: thin grey actuator with a collar and a piston
    ud = (EL - SH).normalized()
    uf = ud.cross(Y).normalized()
    P(b, [SH + ud * 0.04, EL - ud * 0.04], [0.046, 0.04], ua, GREY, up=uf, e=2.5, mat=METAL, hard=50)
    P(b, [SH.lerp(EL, 0.34), SH.lerp(EL, 0.66)], [(0.056, 0.06), (0.052, 0.056)], ua, GREY_L, up=uf, mat=METAL)
    cy(b, SH.lerp(EL, 0.64) - uf * 0.06, ud * 0.12, 0.016, ua, GREY_L)
    cy(b, SH + ud * 0.02, ud * 0.03, 0.068, ua, GREY_D)
    # elbow
    cy(b, EL, (0, 0.07, 0), 0.062, fa, GREY)
    cy(b, EL, (0, 0.083, 0), 0.03, fa, GREY_L)
    bx(b, EL + Y * 0.088, AF * 0.025, 0.006, 0.004, fa, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    # forearm gauntlet: yellow with hazard marks outside, blue inner plate, grey cuff
    P(b, [EL + AD * 0.07, EL.lerp(WR, 0.34), EL.lerp(WR, 0.80), WR - AD * 0.03], [(0.052, 0.052), (0.08, 0.084), (0.076, 0.08), (0.06, 0.064)],
      fa, YELLOW, up=AF, e=5, n=20)
    stripes(b, EL.lerp(WR, 0.57) + Y * 0.083, AD, AF, Y, 0.24, 0.12, fa)
    stripes(b, EL.lerp(WR, 0.57) + AF * 0.087, AD, Y, AF, 0.24, 0.115, fa)
    bx(b, EL.lerp(WR, 0.58) - Y * 0.08, AD * 0.12, 0.056, 0.015, fa, BLUE, up=Y)
    bx(b, EL.lerp(WR, 0.58) - AF * 0.084, AD * 0.11, 0.048, 0.015, fa, YELLOW_D, up=AF)
    P(b, [WR - AD * 0.05, WR + AD * 0.01], [(0.068, 0.072), (0.064, 0.068)], fa, GREY_L, up=AF, e=5, mat=METAL)
    # wrist and fist
    cy(b, WR + AD * 0.02, AD * 0.03, 0.042, ha, GREY_D)
    bx(b, FIST - AD * 0.005 + Y * 0.01, AD * 0.052, 0.052, 0.044, ha, YELLOW, up=Y)
    bx(b, FIST + Y * 0.057, AD * 0.04, 0.04, 0.007, ha, YELLOW_L, up=Y)
    for i, df in enumerate((-0.032, -0.011, 0.011, 0.032)):
        o = AD * df
        P(b, [FIST + AF * 0.026 + Y * 0.044 + o, FIST + AF * 0.075 + Y * 0.027 + o, FIST + AF * 0.08 - Y * 0.027 + o, FIST + AF * 0.035 - Y * 0.044 + o],
          [(0.012, 0.013)] * 4, ha, GREY, up=AD, e=4, n=8, mat=METAL, hard=40)
    # gauss pistol: grip in the fist, receiver, glowing rails, yellow shroud, barrel
    r = gu
    bx(b, FIST + AF * 0.035, AF * 0.068, 0.022, 0.028, r, RUST, up=AD, mat=METAL)
    P(b, [G0 - AD * 0.12, G0 - AD * 0.02, G0 + AD * 0.21], [(0.034, 0.05), (0.038, 0.06), (0.038, 0.058)], r, GUN, up=AF, mat=METAL)
    bx(b, G0 - AD * 0.06 + AF * 0.068, AD * 0.05, 0.016, 0.014, r, GREY_D, up=AF, mat=METAL)          # rear sight
    bx(b, G0 + AD * 0.09 - AF * 0.075, AF * 0.03, 0.022, 0.04, r, GREY_D, up=AD, mat=METAL)           # trigger guard block
    for sy in (1, -1):
        glow(b, G0 + AD * 0.10 + Y * 0.040 * sy, AD * 0.055, 0.005, 0.02, r, up=AF)
    P(b, [G0 + AD * 0.21, G0 + AD * 0.43], [(0.042, 0.062), (0.04, 0.055)], r, YELLOW, up=AF)
    for t in (0.26, 0.32, 0.38):
        bx(b, G0 + AD * t + AF * 0.06, Y * 0.03, 0.012, 0.006, r, GREY_D, up=AF, mat=METAL, n=8, e=4, bev=0)
    bx(b, G0 + AD * 0.32 + AF * 0.0, AD * 0.09, 0.046, 0.012, r, GREY, up=AF, mat=METAL)                # rail slot
    for sy in (1, -1):
        glow(b, G0 + AD * 0.32 + Y * 0.045 * sy, AD * 0.065, 0.004, 0.008, r, up=AF)
    cy(b, G0 + AD * 0.455, AD * 0.035, 0.03, r, GREY_L, up=AF)
    cy(b, G0 + AD * (GLEN - 0.012), AD * 0.012, 0.036, r, GUN, up=AF)
    cy(b, G0 + AD * GLEN, AD * 0.006, 0.018, r, GREY_D, up=AF)

# ------------------------------------------------------------------ legs
HIP, ANK = V((0.0, 0.185, 1.50)), V((-0.03, 0.31, 0.27))
L1, L2 = 0.60, 0.72
POLE = V((1, 0, 0.15))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.30, 0, -0.22))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th, HIP, KNEE, 'pelvis', s); bone(sh, KNEE, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td = (KNEE - HIP).normalized(); tf = td.cross(Y).normalized()
    sd = (ANK - KNEE).normalized(); sf = sd.cross(Y).normalized()
    # hip: axle and round blue cover disc
    cy(b, HIP - Y * 0.02, (0, 0.065, 0), 0.085, th, GREY_D)
    cy(b, HIP + Y * 0.07, (0, 0.026, 0), 0.09, th, BLUE)
    cy(b, HIP + Y * 0.10, (0, 0.011, 0), 0.043, th, GREY_L)
    bx(b, HIP + Y * 0.113, tf * 0.034, 0.007, 0.004, th, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    # thigh: blue shell above, bare grey plating below, stepped front plate
    P(b, [HIP + td * 0.05, HIP.lerp(KNEE, 0.35), HIP.lerp(KNEE, 0.62)], [(0.092, 0.096), (0.115, 0.122), (0.105, 0.11)], th, BLUE, up=tf, e=5, n=20)
    P(b, [HIP.lerp(KNEE, 0.58), HIP.lerp(KNEE, 0.80), KNEE - td * 0.04], [(0.096, 0.102), (0.084, 0.09), (0.06, 0.064)], th, GREY_L, up=tf, e=5, n=20,
      mat=METAL)
    P(b, [HIP.lerp(KNEE, 0.12) + tf * 0.107, HIP.lerp(KNEE, 0.40) + tf * 0.126, HIP.lerp(KNEE, 0.60) + tf * 0.114],
      [(0.072, 0.018), (0.09, 0.022), (0.08, 0.018)], th, BLUE_L, up=tf)
    bx(b, HIP.lerp(KNEE, 0.48) + Y * 0.114, td * 0.065, 0.042, 0.018, th, GREY, up=Y, mat=METAL)
    bx(b, HIP.lerp(KNEE, 0.42) - tf * 0.116, td * 0.13, 0.056, 0.018, th, BLUE_D, up=tf)
    cy(b, HIP.lerp(KNEE, 0.72) - tf * 0.09, td * 0.11, 0.023, th, GREY)
    # knee: axle and yellow cap
    cy(b, KNEE, (0, 0.085, 0), 0.07, sh, GREY)
    cy(b, KNEE, (0, 0.098, 0), 0.033, sh, GREY_L)
    bx(b, KNEE + Y * 0.103, sf * 0.026, 0.006, 0.004, sh, GREY_D, up=Y, mat=METAL, n=8, e=4, bev=0)
    P(b, [KNEE + sf * 0.075 - sd * 0.075, KNEE + sf * 0.105 + sd * 0.02, KNEE + sf * 0.085 + sd * 0.12],
      [(0.062, 0.022), (0.075, 0.03), (0.054, 0.022)], sh, YELLOW, up=sf)
    # shin: long yellow hazard greave, thin strut to the ankle
    P(b, [KNEE + sd * 0.08, KNEE.lerp(ANK, 0.30), KNEE.lerp(ANK, 0.66), KNEE.lerp(ANK, 0.78)],
      [(0.064, 0.066), (0.086, 0.096), (0.074, 0.08), (0.05, 0.054)], sh, YELLOW, up=sf, e=5, n=20)
    stripes(b, KNEE.lerp(ANK, 0.47) + sf * 0.09, sd, Y, sf, 0.30, 0.11, sh, n=4)
    stripes(b, KNEE.lerp(ANK, 0.47) + Y * 0.082, sd, sf, Y, 0.30, 0.11, sh, n=4)
    bx(b, KNEE.lerp(ANK, 0.46) - sf * 0.089, sd * 0.13, 0.05, 0.016, sh, YELLOW_D, up=sf)
    bx(b, KNEE.lerp(ANK, 0.46) - Y * 0.079, sd * 0.13, 0.05, 0.014, sh, BLUE, up=Y)
    P(b, [KNEE.lerp(ANK, 0.74), ANK - sd * 0.03], [0.042, 0.038], sh, GREY, up=sf, e=3, mat=METAL, hard=50)
    cy(b, KNEE.lerp(ANK, 0.84) - sf * 0.048, sd * 0.07, 0.017, sh, GREY_L)
    # ankle and foot: raised ankle, blue instep, two toe claws, heel spur
    a = ANK
    cy(b, a, (0, 0.072, 0), 0.055, ft, GREY)
    cy(b, a, (0, 0.085, 0), 0.027, ft, GREY_L)
    P(b, [(a.x, a.y, a.z - 0.02), (a.x + 0.03, a.y, 0.10)], [(0.05, 0.05), (0.06, 0.055)], ft, GREY_D, mat=METAL)
    bx(b, (a.x + 0.04, a.y, 0.055), (0.10, 0, 0), 0.072, 0.05, ft, GREY, mat=METAL)
    P(b, [(a.x - 0.05, a.y, a.z - 0.03), (a.x + 0.08, a.y, 0.185), (a.x + 0.18, a.y, 0.10)], [(0.07, 0.034), (0.08, 0.034), (0.072, 0.025)],
      ft, BLUE, up=(0.4, 0, 1))
    for dy in (-0.045, 0.045):
        P(b, [(a.x + 0.12, a.y + dy, 0.062), (a.x + 0.24, a.y + dy, 0.052), (a.x + 0.31, a.y + dy, 0.033)],
          [(0.035, 0.046), (0.035, 0.042), (0.03, 0.026)], ft, GREY_L, mat=METAL)
        bx(b, (a.x + 0.21, a.y + dy, 0.10), (0.05, 0, -0.01), 0.03, 0.011, ft, GREY_D, mat=METAL)
    P(b, [(a.x - 0.05, a.y, 0.075), (a.x - 0.15, a.y, 0.045)], [(0.052, 0.055), (0.04, 0.036)], ft, GREY_D, mat=METAL)

LEAN = radians(6)      # the rest pose leans the whole upper body forward about the hip axis, as in the artwork

def lean(p):
    x, z = p.x, p.z - HIP.z
    return V((x * cos(LEAN) + z * sin(LEAN), p.y, HIP.z - x * sin(LEAN) + z * cos(LEAN)))

def build(b):
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_pod(b, s)
        build_arm(b, s)
    remap(b, 0, lambda co, s: lean(co))
    for n, (h, t, par) in list(BONES.items()):
        if n != 'root':
            BONES[n] = (lean(h), lean(t), par)
    for s in (1, -1):
        build_leg(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 20, 24
STRIDE, DUTY = 0.92, 0.56
d = radians

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.22, s=s, droop=30)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk_cycle(f):
    """A confident walk in place: slight forward lean, the hips rise over each standing leg, the shoulders turn
    against the hips, and the arms swing against the legs with the pistols held low."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    c = cos(w)                                    # +1 when the left foot touches down in front
    up = cos(2 * (w - 2 * pi * DUTY / 2))         # +1 in the middle of each stance
    fk = {
        'pelvis': (Ry(d(5)) @ Rz(d(-5.0) * c) @ Rx(d(2.0) * sin(w - 0.3)), (0.03, 0.025 * sin(w - 0.3), -0.055 + 0.03 * up)),
        'waist': (Rz(d(4.0) * c) @ Ry(d(2.0)),),
        'chest': (Rz(d(6.0) * c) @ Ry(d(3)),),
        'head': (Rz(d(-5.0) * c) @ Ry(d(-8) - d(1.0) * up),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        sw = s * c             # the arm swings against its own leg: back when the leg is forward
        fk['uarm' + sfx] = (Ry(d(3) + d(22) * sw) @ Rx(d(-2.0) * s),)
        fk['pauld' + sfx] = (Ry(d(7) * sw),)
        fk['farm' + sfx] = (Ry(d(-20) + d(11) * s * cos(w - 0.5)),)
        fk['hand' + sfx] = (Ry(d(4) * s * cos(w - 1.0)),)
        fk['pistol' + sfx] = (Ry(0.0),)
        fk['pod' + sfx] = (Ry(d(-2.0) * up) @ Rx(d(1.5) * s * sin(2 * w + 0.8)),)
        fk['ant' + sfx] = (Ry(d(6) * cos(2 * (w - 2 * pi * DUTY / 2) - 1.2) - d(4)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.02)), {}

SHOTS = ((1, 7), (-1, 10), (1, 13), (-1, 16))   # (side, pose frame): left, right, left, right
AIM = atan2(-AD.z, AD.x) + LEAN                # pitch that brings the hanging forearm level (the rest pose leans)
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

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose, pistols low at the hips all the way: the weight shifts onto the left
    leg and back over the right, the chest breathes, the head looks left and then right, the thruster pods and
    antennae flex, the hanging arms sway a little, and once per loop the left wrist turns the pistol a few degrees
    out and back (frames 10-30) without lifting it. The feet stay planted."""
    w = 2 * pi * f / IDLE_FRAMES
    sway, breath = sin(w), 0.5 - 0.5 * cos(2 * w)
    look = curve([(0, 0, 's'), (13, 1, 's'), (23, 1, 's'), (34, -0.8, 's'), (40, -0.8, 's'), (IDLE_FRAMES, 0, 's')], f)
    turn = curve([(0, 0, 's'), (10, 0, 's'), (17, 1, 's'), (23, 1, 's'), (30, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rx(d(-4.0) * sway) @ Rz(d(3.0) * look), (0, 0.075 * sway, -0.05 * breath)),
        'waist': (Rx(d(2.5) * sway) @ Rz(d(5.0) * look),),
        'chest': (Rx(d(2.5) * sway) @ Rz(d(7.0) * look) @ Ry(d(-3.0) * breath),),
        'head': (Rz(d(24.0) * look) @ Ry(d(4.0) * turn),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        tn = turn if s > 0 else 0.0
        fk['pauld' + sfx] = (Ry(d(2.0) * osc(w, 0.8)) @ Rx(d(-3.0) * s * breath),)
        fk['uarm' + sfx] = (Ry(d(5.0) * osc(w, 0.8 + 0.5 * s)) @ Rx(d(-3.0) * s * breath - d(4.0) * tn),)
        fk['farm' + sfx] = (Ry(d(7.0) * osc(w, 1.5 + 0.5 * s) - d(10) * tn),)
        fk['hand' + sfx] = (Rz(d(22) * tn) @ Ry(d(-6) * tn),)
        fk['pistol' + sfx] = (Ry(0.0), (0, 0, 0))
        fk['pod' + sfx] = (Ry(d(7.0) * osc(2 * w, 0.7)) @ Rx(d(5.0) * s * breath),)
        fk['ant' + sfx] = (Ry(d(12) * osc(2 * w, 1.3 + 0.5 * s)),)
    return fk, planted, {}

UNIT = dict(
    slug='jet_jumper',
    frame=((0.0, 0.0, 1.50), 2.35),
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/jet_jumper_idle.png',
    describe='a tall, slim, long-legged humanoid scout robot in yellow and blue armour with two jet thruster pods on its back, two antennae on its round helmet, two glowing cyan eyes and a pistol in each hand',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, yellow and black hazard stripes, dark grey gunmetal joints and pistons, glowing cyan lights.',
    materials=MATS,
    build=build,
    limb_bones=('thigh', 'shin', 'foot', 'pauld', 'uarm', 'farm', 'hand', 'pistol'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk_cycle, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
