"""Welder Drone (Automaton Directorate): a compact hovering utility bot, round armoured hull with a cyan eye, two
lift-jet pods at the back, a welding torch as its right arm and a three-fingered clamp as its left arm.
Run: ../kit/unit.sh welder_drone stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

BLUE = L(0.22, 0.36, 0.63); BLUE_L = L(0.34, 0.49, 0.74); BLUE_D = L(0.14, 0.22, 0.42)
GREY = L(0.36, 0.36, 0.38); GREY_L = L(0.60, 0.61, 0.63); GREY_D = L(0.20, 0.20, 0.22)
YELLOW = L(0.88, 0.67, 0.14); YELLOW_D = L(0.70, 0.50, 0.10); YELLOW_L = L(0.95, 0.78, 0.28)
BLACK = L(0.10, 0.09, 0.08); CYAN = L(0.05, 0.80, 1.0); RUST = L(0.48, 0.30, 0.19); RUST_D = L(0.30, 0.19, 0.13)
STEEL = L(0.42, 0.45, 0.50); BRASS = L(0.62, 0.48, 0.24)
ARMOR, METAL, GLOWM, CLAWM, ARCM = 0, 1, 2, 3, 4
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.4),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=2.0, rough=0.3),
    # the clamp is on the left only; the mirrored side paint-over (which shows the torch) must not land on it
    dict(name='Clamp', rough=0.42, coat=0.05, metallic=0.8, paint=False),
    dict(name='Arc', color=L(0.55, 0.95, 1.0), emit=3.0, rough=0.3),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ primitives (as in ../pulse_bot/unit.py)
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

def rivet(b, p, nrm, bn, r=0.02, col=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=METAL)

def lens(b, c, nrm, r, bn, mat=GLOWM, col=CYAN):
    nrm = V(nrm).normalized()
    b.blob(V(c), nrm.orthogonal().normalized() * r, r, r * 0.4, bn, col, up=nrm, n=12, k=6, mat=mat)

def oct8(t, th):
    """Radius factor that turns a round ring into a regular octagon with flats at the top, front, bottom and back."""
    return cos(pi / 8) / cos(((th + pi / 8) % (pi / 4)) - pi / 8)

def stripes(b, c, along, nrm, ln, w, bn, n=5):
    """A thin hazard plate (yellow and black bars across `along`) lying on a surface with normal nrm."""
    c, along, nrm = V(c), V(along).normalized(), V(nrm).normalized()
    m = n * 4
    pts = [c + along * ln * (i / m - 0.5) for i in range(m + 1)]
    b.tube(pts, [(w, 0.012)] * (m + 1), bn, lambda t, th, co: BLACK if int(t * n * 0.999 + 0.5) % 2 else YELLOW_L, up=nrm, n=8, e=6, capk=0.2)

# ------------------------------------------------------------------ hull
HZ = 1.55                         # height of the hull's centre
SH = V((0.0, 0.66, HZ))

def build_hull(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (0, 0, HZ), (0.3, 0, HZ), 'root')
    bone('eye', (0.66, 0, HZ + 0.02), (0.84, 0, HZ + 0.02), 'body')
    bone('hatch', (-0.22, 0, HZ + 0.60), (0.14, 0, HZ + 0.62), 'body')
    # dark core, seen in the gaps between the shells
    P(b, [(0, -0.50, HZ), (0, 0.50, HZ)], [(0.56, 0.56)] * 2, 'body', GREY_D, e=2, n=32, mat=METAL, mod=oct8, hard=30)
    # blue centre band over the top and down the front to the eye; the chin below is grey
    def band(t, th, co):
        if co.x > 0.25 and co.z < HZ - 0.20:
            return GREY
        if co.z < HZ - 0.42:
            return GREY_D
        return BLUE_L if co.z > HZ + 0.54 else BLUE
    P(b, [(0, -0.25, HZ), (0, 0.25, HZ)], [(0.645, 0.645)] * 2, 'body', band, e=2, n=32, bev=0.06, mod=oct8, hard=30)
    b.side = 1
    # top hatch with its handle
    bx(b, (-0.04, 0, HZ + 0.60), (0.20, 0, 0.0), 0.15, 0.03, 'hatch', GREY_L, mat=METAL)
    bx(b, (0.10, 0, HZ + 0.65), (0, 0.07, 0), 0.03, 0.022, 'hatch', GREY, mat=METAL)
    for sy in (1, -1):
        rivet(b, (-0.20, 0.11 * sy, HZ + 0.635), Z, 'hatch')
    # rear: engine plate with vent slats
    bx(b, (-0.60, 0, HZ + 0.02), (0, 0, 0.22), 0.19, 0.03, 'body', BLUE_D, up=X)
    for i in range(4):
        bx(b, (-0.635, 0, HZ - 0.12 + 0.09 * i), (0, 0.14, 0), 0.012, 0.022, 'body', GREY_D, mat=METAL, n=8, e=4)
    # eye: blue hood, dark bezel, steel ring, cyan lens
    P(b, [(0.52, 0, HZ + 0.03), (0.70, 0, HZ + 0.02), (0.76, 0, HZ + 0.02)], [(0.26, 0.235), (0.25, 0.225), (0.22, 0.20)], 'body', BLUE, e=4.5, n=20)
    cy(b, (0.765, 0, HZ + 0.02), (0.03, 0, 0), 0.19, 'eye', GREY_D, n=20)
    cy(b, (0.79, 0, HZ + 0.02), (0.02, 0, 0), 0.15, 'eye', STEEL, n=20)
    lens(b, (0.815, 0, HZ + 0.02), X, 0.115, 'eye')
    # chin block with two small lights
    P(b, [(0.50, -0.27, HZ - 0.36), (0.56, 0, HZ - 0.36), (0.50, 0.27, HZ - 0.36)], [(0.12, 0.13), (0.14, 0.15), (0.12, 0.13)], 'body', GREY,
      mat=METAL, e=5)
    bx(b, (0.69, 0, HZ - 0.30), (0, 0.10, 0), 0.025, 0.06, 'body', GREY_L, mat=METAL)
    for s in (1, -1):
        b.side = s
        cy(b, (0.63, 0.22, HZ - 0.38), (0.03, 0.008, 0), 0.075, 'body', GREY_D)
        lens(b, (0.665, 0.228, HZ - 0.38), (1, 0.25, 0), 0.05, 'body')
        # yellow side shell, hazard plate on its front upper facet
        P(b, [(0, 0.26, HZ), (0, 0.40, HZ), (0, 0.52, HZ), (0, 0.56, HZ)], [(0.60, 0.60), (0.62, 0.62), (0.57, 0.57), (0.43, 0.43)],
          'body', lambda t, th, co: YELLOW_D if co.z < HZ - 0.40 else YELLOW, e=2, n=32, bev=0, mod=oct8, hard=30)
        fn = V((1, 0, 1)).normalized()
        stripes(b, V((0, 0.385, HZ)) + fn * 0.572, V((1, 1.1, -1)), fn, 0.30, 0.075, 'body')
        fn = V((-1, 0, 1)).normalized()
        stripes(b, V((0, 0.385, HZ)) + fn * 0.572, V((-1, 1.1, -1)), fn, 0.30, 0.075, 'body')
        # shoulder socket rings
        cy(b, (0, 0.575, HZ), (0, 0.035, 0), 0.31, 'body', GREY)
        cy(b, (0, 0.62, HZ), (0, 0.03, 0), 0.22, 'body', GREY_D)
        for a in range(8):
            w = a * pi / 4 + pi / 8
            rivet(b, (0.45 * cos(w), 0.545, HZ + 0.45 * sin(w)), (0, 1, 0), 'body', r=0.022)
        for p in ((0.58, 0.44, HZ + 0.16), (0.16, 0.44, HZ + 0.58), (-0.16, 0.44, HZ + 0.58), (0.58, 0.44, HZ - 0.16), (-0.50, 0.44, HZ + 0.33)):
            rivet(b, p, (p[0], 0, p[2] - HZ), 'body')
    b.side = 1

# ------------------------------------------------------------------ lift jets
PC = V((-0.82, 0.50, HZ + 0.36))
PA = V((-0.22, 0.10, 1.0)).normalized()        # the pod's axis, intake end
PO = V((0.1, 1, 0)); PO = (PO - PA * PO.dot(PA)).normalized()   # outward
PF = PO.cross(PA).normalized()

def build_pod(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pod, fan = 'pod' + sfx, 'fan' + sfx
    mount = V((-0.50, 0.40, HZ + 0.28))
    bone(pod, mount, mount + PA * 0.3, 'body', s)
    bone(fan, PC + PA * 0.16, PC + PA * 0.34, pod, s)
    # mount arm from the hull
    P(b, [(-0.40, 0.36, HZ + 0.26), PC - PA * 0.04 - PO * 0.05], [(0.09, 0.11), (0.08, 0.10)], 'body', GREY, mat=METAL, up=PA)
    # barrel, intake ring, nozzle
    P(b, [PC - PA * 0.20, PC - PA * 0.09, PC + PA * 0.09, PC + PA * 0.16], [0.19, 0.215, 0.215, 0.20], pod, YELLOW, up=PF, e=2.4, n=20, hard=40)
    cy(b, PC + PA * 0.185, PA * 0.045, 0.232, pod, STEEL, up=PF, n=20)
    cy(b, PC + PA * 0.218, PA * 0.02, 0.175, pod, GREY_D, up=PF, n=20)
    cy(b, PC - PA * 0.225, PA * 0.04, 0.205, pod, GREY, up=PF, n=20)
    P(b, [PC - PA * 0.25, PC - PA * 0.36], [0.175, 0.135], pod, STEEL, up=PF, e=2, n=20, mat=METAL, hard=50)
    lens(b, PC - PA * 0.38, -PA, 0.12, pod)
    # blue outer plate
    P(b, [PC + PO * 0.205 - PA * 0.15, PC + PO * 0.23, PC + PO * 0.205 + PA * 0.12], [(0.10, 0.025), (0.12, 0.03), (0.10, 0.025)], pod, BLUE, up=PO)
    for dz in (-0.09, 0.08):
        rivet(b, PC + PO * 0.265 + PA * dz, PO, pod)
    # spinner: cone and four blades
    b.tube([PC + PA * 0.20, PC + PA * 0.25, PC + PA * 0.30], [0.085, 0.065, 0.012], fan, GREY_L, up=PF, n=12, mat=METAL)
    for i in range(4):
        w = i * pi / 2
        d = PF * cos(w) + PO * sin(w)
        t = PA.cross(d)
        bx(b, PC + PA * 0.245 + d * 0.115, d * 0.05, 0.035, 0.008, fan, GREY_L, up=(PA + t * 0.5).normalized(), mat=METAL, n=8, e=4)

# ------------------------------------------------------------------ arms
EL = V((-0.04, 0.95, HZ - 0.56))
WR = V((0.46, 1.07, HZ - 0.83))
AD = (WR - EL).normalized()
AF = AD.cross(Y).normalized()       # the forearm's upper face normal
TIP = WR + AD * 0.80

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa = 'pauld' + sfx, 'uarm' + sfx, 'farm' + sfx
    bone(pa, SH, SH + V((0, 0.2, 0.25)), 'body', s)
    bone(ua, SH, EL, 'body', s); bone(fa, EL, WR, ua, s)
    # shoulder axle
    cy(b, SH + Y * 0.04, (0, 0.09, 0), 0.15, ua, GREY)
    # pauldron: a thick yellow shield plate, a blue patch, a big screw, a top lip toward the hull
    up = V((0, -0.22, 1)).normalized()
    out = V((0, 1, 0.22)).normalized()
    pc = V((0.03, 0.86, HZ + 0.10))
    P(b, [pc + up * 0.33 - X * 0.02, pc + up * 0.20, pc - up * 0.12, pc - up * 0.30 + X * 0.02], [(0.21, 0.07), (0.29, 0.085), (0.29, 0.085), (0.17, 0.06)],
      pa, YELLOW, up=out, e=5, n=20)
    P(b, [pc + up * 0.33 - X * 0.02 + out * 0.02, pc + up * 0.37 - out * 0.16], [(0.20, 0.035), (0.17, 0.03)], pa, YELLOW_L, up=up)
    P(b, [pc + up * 0.24 + out * 0.085 - X * 0.03, pc + up * 0.02 + out * 0.085 - X * 0.03], [(0.17, 0.022), (0.17, 0.022)], pa, BLUE, up=out)
    for dx in (-0.16, 0.10):
        for du in (0.20, 0.06):
            rivet(b, pc + X * dx + up * du + out * 0.11, out, pa, r=0.018)
    cy(b, pc - up * 0.16 + X * 0.14 + out * 0.085, out * 0.02, 0.05, pa, GREY_L)
    bx(b, pc - up * 0.16 + X * 0.14 + out * 0.11, (X + up).normalized() * 0.04, 0.008, 0.008, pa, GREY_D, up=out, mat=METAL, n=8, e=4)
    bx(b, pc + X * 0.30, up * 0.14, 0.07, 0.02, pa, YELLOW_D, up=X)
    # upper arm: two dark struts and a piston
    U0 = SH + V((0, 0.10, -0.06))
    ud = (EL - U0).normalized(); uf = ud.cross(Y).normalized()
    P(b, [U0, EL], [(0.075, 0.10), (0.07, 0.09)], ua, GREY, up=uf, e=4, mat=METAL)
    cy(b, U0.lerp(EL, 0.45) + uf * 0.10, ud * 0.15, 0.03, ua, GREY_L)
    cy(b, U0.lerp(EL, 0.5) - uf * 0.11, ud * 0.17, 0.035, ua, STEEL)
    # elbow: axle discs and the blue guard behind it
    cy(b, EL, (0, 0.17, 0), 0.15, fa, GREY)
    cy(b, EL, (0, 0.19, 0), 0.07, fa, GREY_L)
    bx(b, EL + Y * 0.195, uf * 0.06, 0.012, 0.012, fa, GREY_D, up=Y, mat=METAL, n=8, e=4)
    P(b, [EL - AD * 0.22 + AF * 0.16, EL - AD * 0.27 - AF * 0.02, EL - AD * 0.16 - AF * 0.19], [(0.17, 0.03), (0.19, 0.035), (0.15, 0.03)], fa, BLUE,
      up=-AD)
    # forearm: yellow casing with hazard plates, dark collar at the wrist
    P(b, [EL + AD * 0.12, EL + AD * 0.19, WR - AD * 0.07, WR - AD * 0.02], [(0.15, 0.15), (0.19, 0.20), (0.19, 0.20), (0.16, 0.165)], fa,
      YELLOW, up=AF, e=6, n=20, bev=0)
    bx(b, EL.lerp(WR, 0.72) + AF * 0.205, AD * 0.09, 0.12, 0.02, fa, YELLOW_L, up=AF)
    stripes(b, EL.lerp(WR, 0.42) + AF * 0.203, AD, AF, 0.17, 0.12, fa, n=4)
    bx(b, EL.lerp(WR, 0.72) + Y * 0.195, AD * 0.09, 0.12, 0.02, fa, YELLOW_L, up=Y)
    stripes(b, EL.lerp(WR, 0.42) + Y * 0.193, AD, Y, 0.17, 0.12, fa, n=4)
    bx(b, EL.lerp(WR, 0.58) - AF * 0.205, AD * 0.15, 0.12, 0.02, fa, YELLOW_D, up=AF)
    bx(b, EL.lerp(WR, 0.58) - Y * 0.195, AD * 0.15, 0.12, 0.02, fa, YELLOW_D, up=Y)
    for t in (0.26, 0.92):
        rivet(b, EL.lerp(WR, t) + Y * 0.20 + AF * 0.10, Y, fa, r=0.018)
        rivet(b, EL.lerp(WR, t) + AF * 0.21 + Y * 0.09, AF, fa, r=0.018)
    cy(b, WR + AD * 0.01, AD * 0.05, 0.135, fa, GREY_D, up=AF)

def build_torch(b):
    """The welding torch on the right forearm: gas bottle, barrel with feed pipes, rusty nozzle block, arc tip."""
    b.side = -1
    t = 'torch'
    bone(t, WR, TIP, 'farm.R', -1)
    # gas bottle slung under the forearm on the inner side (bound to the forearm)
    g0 = EL + AD * 0.12 - AF * 0.25 - Y * 0.11
    P(b, [g0 - AD * 0.03, g0 + AD * 0.03, g0 + AD * 0.40, g0 + AD * 0.46], [0.07, 0.10, 0.10, 0.07], 'farm.R', L(0.34, 0.42, 0.54), up=AF, e=2,
      hard=50, mat=METAL, bev=0)
    for u in (0.09, 0.33):
        cy(b, g0 + AD * u, AD * 0.016, 0.108, 'farm.R', BRASS, up=AF)
    b.tube([g0 + AD * 0.46, g0 + AD * 0.55 + AF * 0.03, WR + AD * 0.12 - AF * 0.11 - Y * 0.04], [0.024] * 3, 'farm.R', GREY_D, k=8, n=8, mat=METAL)
    # barrel
    cy(b, WR + AD * 0.11, AD * 0.06, 0.115, t, GREY, up=AF)
    cy(b, WR + AD * 0.30, AD * 0.16, 0.085, t, STEEL, up=AF, n=16)
    for w in (0.6, 2.2, 3.8, 5.4):
        o = (AF * cos(w) + Y * sin(w)) * 0.103
        cy(b, WR + AD * 0.29 + o, AD * 0.145, 0.022, t, GREY_L, up=AF, n=8)
    cy(b, WR + AD * 0.24, AD * 0.02, 0.126, t, GREY_D, up=AF)
    # nozzle block: rusty, vent holes on the sides, the nozzle and a brass pilot jet
    P(b, [WR + AD * 0.43, WR + AD * 0.49, WR + AD * 0.65, WR + AD * 0.70], [(0.11, 0.12), (0.14, 0.15), (0.14, 0.15), (0.10, 0.11)], t,
      lambda tt, th, co: mix(RUST, RUST_D, ss(0.3, 0.9, abs(sin(th * 2)))), up=AF, e=6, bev=0, mat=METAL)
    for sy in (1, -1):
        for du, dv in ((0.53, 0.05), (0.59, -0.02), (0.53, -0.06), (0.60, 0.06)):
            rivet(b, WR + AD * du + AF * dv + Y * 0.141 * sy, Y * sy, t, r=0.017, col=BLACK)
    cy(b, WR + AD * 0.72, AD * 0.04, 0.066, t, GREY_D, up=AF)
    cy(b, WR + AD * 0.775, AD * 0.025, 0.042, t, GREY, up=AF)
    lens(b, TIP + AD * 0.012, AD, 0.034, t, mat=ARCM, col=L(0.55, 0.95, 1.0))
    b.tube([WR + AD * 0.62 - AF * 0.145, WR + AD * 0.74 - AF * 0.18, WR + AD * 0.81 - AF * 0.13], [0.024, 0.022, 0.014], t, BRASS, k=7, n=8, mat=METAL)
    b.side = 1

FING = []   # (root bone, tip bone) of the clamp's fingers, for the clips

def build_clamp(b):
    """The magnetic collector clamp on the left forearm: wrist hub, palm, three hooked fingers."""
    b.side = 1
    bone('clamp', WR, WR + AD * 0.28, 'farm.L', 1)
    CD, CM, CL = L(0.13, 0.13, 0.15), L(0.22, 0.23, 0.26), L(0.34, 0.36, 0.40)   # painted-look steel: no paint view reaches the clamp
    edge = lambda c: (lambda t, th, co: mix(mix(c, CD, 0.5 * (1 - t)), L(0.50, 0.52, 0.56), 0.7 * abs(sin(th)) ** 8))
    cy(b, WR + AD * 0.11, AD * 0.06, 0.12, 'clamp', CM, up=AF, mat=CLAWM)
    P(b, [WR + AD * 0.16, WR + AD * 0.30], [(0.10, 0.10), (0.085, 0.085)], 'clamp', edge(CD), up=AF, mat=CLAWM, e=4)
    cy(b, WR + AD * 0.25, Y * 0.12, 0.07, 'clamp', CL, mat=CLAWM)
    for i, w in enumerate((pi / 2 - 0.3, pi / 2 + 2.3, pi / 2 - 2.0)):   # one upper finger, two lower
        o = AF * sin(w) + Y * cos(w)                  # the finger's opening direction
        sd = AD.cross(o).normalized()                 # its hinge axis
        fb, tb = 'fing%d' % i, 'tip%d' % i
        k0 = WR + AD * 0.28 + o * 0.09
        k1 = k0 + AD * 0.24 + o * 0.22
        k2 = k1 + AD * 0.30 - o * 0.10
        bone(fb, k0, k1, 'clamp', 1); bone(tb, k1, k2, fb, 1)
        FING.append((fb, tb, sd))
        cy(b, k0, sd * 0.07, 0.065, fb, CM, mat=CLAWM)
        P(b, [k0, k0.lerp(k1, 0.5) + o * 0.02, k1], [(0.06, 0.055), (0.075, 0.06), (0.06, 0.05)], fb, edge(CM), up=sd, mat=CLAWM, e=5, n=12)
        cy(b, k1, sd * 0.075, 0.058, tb, CL, mat=CLAWM)
        P(b, [k1, k1.lerp(k2, 0.55) + o * 0.025, k2, k2 + AD * 0.05 - o * 0.13], [(0.06, 0.05), (0.07, 0.05), (0.055, 0.04), (0.035, 0.014)], tb,
          edge(CL), up=sd, mat=CLAWM, e=5, n=12, bev=0)
        bx(b, k1.lerp(k2, 0.6) - o * 0.055, (k2 - k1).normalized() * 0.09, 0.04, 0.014, tb, CD, up=o, mat=CLAWM, n=8)

# ------------------------------------------------------------------ hover base
def build_base(b):
    b.side = 1
    bone('base', (0.05, 0, HZ - 0.55), (0.05, 0, HZ - 0.90), 'body')
    cy(b, (0.05, 0, HZ - 0.60), (0, 0, 0.07), 0.29, 'base', GREY_D, up=X, n=20)
    bx(b, (0.10, 0, HZ - 0.76), (0.36, 0, 0), 0.27, 0.10, 'base', GREY, mat=METAL)
    # yellow front block
    P(b, [(0.42, 0, HZ - 0.74), (0.60, 0, HZ - 0.78), (0.69, 0, HZ - 0.83)], [(0.18, 0.12), (0.18, 0.13), (0.15, 0.08)], 'base', YELLOW, e=5)
    bx(b, (0.715, 0, HZ - 0.87), (0, 0.09, 0), 0.02, 0.03, 'base', GREY_L, mat=METAL)
    # hover emitter underneath
    cy(b, (0.08, 0, HZ - 0.875), (0, 0, 0.03), 0.24, 'base', GREY_D, up=X, n=20)
    lens(b, (0.08, 0, HZ - 0.915), (0, 0, -1), 0.19, 'base')
    for s in (1, -1):
        b.side = s
        sk = 'skid.L' if s > 0 else 'skid.R'
        bone(sk, (0.10, 0.34, HZ - 0.80), (0.45, 0.34, HZ - 0.80), 'base', s)
        # skid: a rounded link with two axle discs and a blue fender
        P(b, [(-0.26, 0.37, HZ - 0.82), (0.12, 0.37, HZ - 0.83), (0.50, 0.37, HZ - 0.82)], [(0.08, 0.12), (0.085, 0.125), (0.08, 0.12)], sk,
          L(0.30, 0.36, 0.44), e=3, mat=METAL, capk=0.9, bev=0)
        for x in (-0.23, 0.47):
            cy(b, (x, 0.38, HZ - 0.82), (0, 0.10, 0), 0.10, sk, GREY)
            cy(b, (x, 0.485, HZ - 0.82), (0, 0.012, 0), 0.045, sk, GREY_L)
        bx(b, (0.12, 0.38, HZ - 0.69), (0.22, 0, 0), 0.085, 0.02, sk, BLUE_D)
        lens(b, (0.12, 0.37, HZ - 0.95), (0, 0, -1), 0.055, sk)
    b.side = 1

def build(b):
    build_hull(b)
    for s in (1, -1):
        build_pod(b, s)
        build_arm(b, s)
    build_torch(b)
    build_clamp(b)
    build_base(b)

# ------------------------------------------------------------------ clips
NF, ATTACK_FRAMES, TRAVEL = 24, 24, 1.9
d = radians

def side_v(v, s):
    return V((v.x, v.y * s, v.z))

def about(axis, ang):
    return Matrix.Rotation(ang, 4, axis)

def fingers(fk, a, inherited):
    """Opens the clamp by angle a (radians, negative closes); `inherited` is the rotation the clamp bone has got."""
    for fb, tb, sd in FING:
        ax = inherited.to_3x3() @ sd
        fk[fb] = (about(ax, a),)
        fk[tb] = (about(ax, -0.6 * a),)

def glide(f):
    """Forward hover glide: nose down, a quick small bob (two per cycle), the jets tilted into the motion with their
    spinners turning, arms and base trailing and swaying behind the hull's motion."""
    w = 2 * pi * (f % NF) / NF
    Rb = Ry(d(9) + d(1.6) * sin(2 * w + 0.8)) @ Rx(d(2.5) * sin(w))
    fk = {
        'body': (Rb, (0, 0.025 * sin(w), 0.04 * sin(2 * w))),
        'eye': (Rz(d(4) * sin(w + 0.5)),),
        'base': (Ry(d(-5) + d(2.5) * sin(2 * w - 1.2)),),
    }
    for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 1.9)):
        Rp = Ry(d(12) + d(3) * sin(2 * w - 0.7 + ph)) @ Rx(s * d(2) * sin(w - 0.5))
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about((Rp @ Rb).to_3x3() @ side_v(PA, s), s * 2 * pi * 2 * f / NF),)
        Ru = Ry(d(10) + d(5) * sin(w - 1.3 + ph)) @ Rx(-s * d(3) + s * d(2.5) * sin(w - 0.9))
        Rf = Ry(d(-22) + d(6) * sin(w - 2.2 + ph))
        fk['pauld' + sfx] = (Ry(d(3) + d(2.5) * sin(w - 1.0 + ph)),)
        fk['uarm' + sfx] = (Ru,)
        fk['farm' + sfx] = (Rf,)
        fk['skid' + sfx] = (Ry(d(4) * sin(2 * w - 2.0 + ph)),)
        if s > 0:
            Rc = Ry(d(4) * sin(w - 2.9))
            fk['clamp'] = (Rc,)
            fingers(fk, d(7) * sin(2 * w - 1.0), Rc @ Rf @ Ru @ Rb)
        else:
            fk['torch'] = (Ry(d(4) * sin(w - 2.9 + ph)),)
    return fk, planted, {}

def attack(f):
    """Drill Slash: the hull pulls back and turns right while the torch arm is drawn out and up (0-8), then it lunges
    and whips the spinning torch down across the front (9-12), holds (12-15) and drifts back to rest (15-24)."""
    wu = curve([(0, 0, 's'), (7, 1, 'o'), (9, 1, 's'), (12, 0, 'i'), (ATTACK_FRAMES, 0, 's')], f)
    st = curve([(0, 0, 's'), (9, 0, 's'), (12, 1, 'i'), (15, 0.92, 'o'), (ATTACK_FRAMES, 0, 's')], f)
    Rb = Rz(d(-26) * wu + d(30) * st) @ Ry(d(-8) * wu + d(13) * st) @ Rx(d(-7) * wu + d(6) * st)
    fk = {
        'body': (Rb, (-0.20 * wu + 0.55 * st, 0.05 * wu - 0.06 * st, 0.07 * wu - 0.05 * st)),
        'eye': (Rz(d(10) * wu - d(8) * st),),
        'base': (Ry(d(7) * wu - d(9) * st),),
    }
    # torch arm
    Ru = Ry(d(28) * wu - d(74) * st) @ Rx(d(-60) * wu + d(8) * st)      # right arm: -Rx lifts it outward
    Rf = Rz(d(-25) * wu + d(52) * st) @ Ry(d(-38) * wu - d(6) * st)
    fk['pauld.R'] = (Ry(d(8) * wu - d(16) * st) @ Rx(d(14) * wu),)
    fk['uarm.R'] = (Ru,)
    fk['farm.R'] = (Rf,)
    turn = 2 * pi * 2 * curve([(0, 0, 's'), (4, 0, 's'), (16, 1, 's'), (ATTACK_FRAMES, 1, 's')], f)
    fk['torch'] = (about((Rf @ Ru @ Rb).to_3x3() @ side_v(AD, -1), turn),)
    # clamp arm counterweights, fingers spread at the strike
    Ru = Ry(d(-22) * wu + d(24) * st) @ Rx(d(6) * st)
    Rf = Ry(d(-14) * wu - d(8) * st)
    fk['pauld.L'] = (Ry(d(-6) * wu + d(9) * st),)
    fk['uarm.L'] = (Ru,)
    fk['farm.L'] = (Rf,)
    fingers(fk, d(-10) * wu + d(22) * st, Rf @ Ru @ Rb)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        Rp = Ry(d(-12) * wu + d(20) * st)
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about((Rp @ Rb).to_3x3() @ side_v(PA, s), s * 2 * pi * 3 * f / ATTACK_FRAMES),)
        fk['skid' + sfx] = (Ry(d(-5) * wu + d(6) * st),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect: the arc's glow trail and sparks
FXC = (0.30, 0.85, 1.0)

def tip_seg(back, lead=0.06):
    """The last `back` units of the torch, ending just past the nozzle."""
    def seg(fr):
        pb = bpy.data.objects['welder_droneRig'].pose.bones['torch']
        dr = (pb.tail - pb.head).normalized()
        return pb.tail - dr * back, pb.tail + dr * lead
    return seg

def trails():
    return [dict(seg=tip_seg(0.55), window=(9.5, 14.75), reach=1.0, sparks=0.011, fade=5.5, spark_size=1.15),
            dict(seg=tip_seg(0.16, 0.10), window=(9.0, 15.5), reach=1.0, sparks=0.03, fade=3.2, color=(0.75, 1.0, 1.0))]

def cyan_bloom(path):
    """The kit's bloom, limited to cyan pixels (the arc, its trail and the lights): the stock one also blooms the
    sunlit yellow armour."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 2:3] > a[:, :, 0:1] * 1.15)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = cyan_bloom


# ------------------------------------------------------------------ Idle and Cast
IDLE_FRAMES, CAST_FRAMES = 48, 30
W_ON, W_OFF = 9, 22            # the arc burns between these pose frames
SIDES = ((1, '.L', 0.0), (-1, '.R', 1.9))
GRIP_OPEN, GRIP_SHUT = 42, -13   # degrees the clamp's fingers spread before the grip and close on the work (Cast)

def idle(f):
    """Hovering loop from and to the rest pose: a slow bob and roll, the eye scanning left and right, the arms
    and the base swaying after the hull, the jets trimming with their spinners turning twice, and one small
    gesture: the clamp opens, snaps shut and opens again (frames 16-36)."""
    w = 2 * pi * f / IDLE_FRAMES
    grip = curve([(0, 0, 's'), (16, 0, 's'), (21, 1, 's'), (25, -0.6, 's'), (30, 0.5, 's'), (36, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    Rb = Ry(d(1.6) * osc(w, 0.6)) @ Rx(d(1.6) * sin(w))
    fk = {'body': (Rb, (0, 0, 0.035 * sin(w))),
          'eye': (Rz(d(6) * sin(w)),),
          'base': (Ry(d(2.0) * osc(w, 1.2)),)}
    for s, sfx, ph in SIDES:
        Rp = Ry(d(2.5) * osc(w, 0.7 + ph)) @ Rx(s * d(1.5) * osc(w, 0.5))
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about((Rp @ Rb).to_3x3() @ side_v(PA, s), s * 2 * pi * 2 * f / IDLE_FRAMES),)
        Ru = Ry(d(3.0) * osc(w, 1.3 + ph)) @ Rx(s * d(1.5) * osc(w, 0.9))
        Rf = Ry(d(4.0) * osc(w, 2.0 + ph) - (d(7) * grip if s > 0 else 0.0))
        fk['pauld' + sfx] = (Ry(d(1.5) * osc(w, 1.0 + ph)),)
        fk['uarm' + sfx] = (Ru,)
        fk['farm' + sfx] = (Rf,)
        fk['skid' + sfx] = (Ry(d(2.5) * osc(w, 2.0 + ph)),)
        if s > 0:
            Rc = Ry(d(3) * osc(w, 2.6))
            fk['clamp'] = (Rc,)
            fingers(fk, d(16) * grip, Rc @ Rf @ Ru @ Rb)
        else:
            fk['torch'] = (Ry(d(3) * osc(w, 2.6 + ph)),)
    return fk, planted, {}

def cast(f):
    """Welding (harvesting, building, repairing; repeats while the work lasts): the hull leans down over the spot
    just ahead and both arms swing in onto it (0-8) while the clamp spreads wide (2-6) and snaps shut on the work
    (6-9); the torch dabs at it with a burning arc in three quick strokes while the closed clamp wrenches and
    pulls at it twice, the hull rocking back with each pull (9-22); then the clamp springs open, lets go and
    everything drifts back into the rest pose (22-30)."""
    N = CAST_FRAMES

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(N, 0, 's')], f - lag)
    reach = c([(8, 1, 'o'), (22, 1, 's')])
    weld = curve([(W_ON - 1, 0, 's'), (W_ON + 1, 1, 's'), (W_OFF - 1, 1, 's'), (W_OFF + 1, 0, 's')], f)
    a = 2 * pi * 3 * (f - W_ON) / (W_OFF - W_ON)
    dab, wag = weld * sin(a), weld * (1 - cos(a)) / 2
    tug = curve([(0, 0, 's'), (9, 0, 's'), (12, 1, 'o'), (15, 0.15, 's'), (18, 1, 'o'), (22, 0, 's'), (N, 0, 's')], f)
    Rb = Ry(d(8) * reach + d(0.7) * dab - d(2.5) * tug) @ Rz(d(-3) * reach + d(2.5) * tug)
    fk = {'body': (Rb, (0.08 * reach - 0.03 * tug, 0, -0.05 * reach + 0.008 * dab + 0.015 * tug)),
          'eye': (Rz(d(-6) * reach + d(3) * dab),),
          'base': (Ry(d(-6) * reach),)}
    # torch arm: the forearm swings in, the torch dabs
    Ru = Ry(d(-8) * reach) @ Rx(d(4) * reach)
    Rf = Rz(d(34) * reach + d(5) * dab) @ Ry(d(-2) * reach + d(5) * wag)
    fk['pauld.R'] = (Ry(d(-5) * reach),)
    fk['uarm.R'] = (Ru,)
    fk['farm.R'] = (Rf,)
    turn = 2 * pi * curve([(0, 0, 's'), (6, 0, 's'), (24, 1, 's'), (N, 1, 's')], f)
    fk['torch'] = (about((Rf @ Ru @ Rb).to_3x3() @ side_v(AD, -1), turn),)
    # clamp arm: reaches in and holds the work
    Ru = Ry(d(-12) * reach - d(9) * tug) @ Rx(d(-4) * reach)
    Rf = Rz(d(-30) * reach + d(10) * tug) @ Ry(d(-7) * reach - d(14) * tug)
    fk['pauld.L'] = (Ry(d(-6) * reach - d(4) * tug),)
    fk['uarm.L'] = (Ru,)
    fk['farm.L'] = (Rf,)
    Rc = about((Rf @ Ru @ Rb).to_3x3() @ AD, d(32) * tug) @ Ry(d(4) * reach)   # the wrist wrenches as it pulls
    fk['clamp'] = (Rc,)
    fingers(fk, d(c([(2, 0, 's'), (6, GRIP_OPEN, 's'), (9, GRIP_SHUT, 'i'), (22, GRIP_SHUT, 's'), (25, 24, 's')])), Rc @ Rf @ Ru @ Rb)
    for s, sfx, ph in SIDES:
        Rp = Ry(d(-9) * reach + d(1.5) * dab)
        fk['pod' + sfx] = (Rp,)
        fk['fan' + sfx] = (about((Rp @ Rb).to_3x3() @ side_v(PA, s), s * 2 * pi * 3 * f / N),)
        fk['skid' + sfx] = (Ry(d(-4) * reach),)
    return fk, planted, {}

def arc_seg(R, ph, turns=0.6):
    """A flickering arc at the torch tip: a short spoke turning about the torch's axis just past the nozzle."""
    def seg(fr):
        pb = bpy.data.objects['welder_droneRig'].pose.bones['torch']
        dr = (pb.tail - pb.head).normalized()
        sd = dr.cross(Z).normalized()
        a = 2 * pi * fr * turns + ph
        tip = pb.tail + dr * 0.04
        return tip, tip + dr * 0.10 + (sd * cos(a) + sd.cross(dr) * sin(a)) * R
    return seg

def cast_trails():
    """The welding arc: a glow and a shower of sparks at the torch tip while it burns. Scene frame = pose frame + 1."""
    on, off = W_ON + 1, W_OFF + 1
    return [dict(seg=arc_seg(0.20, 0.0), window=(on, off), reach=1.0, sparks=0.10, fade=2.2, spark_size=1.1),
            dict(seg=arc_seg(0.11, 2.0, 0.45), window=(on - 0.5, off + 0.5), reach=1.0, sparks=0.04, fade=2.0, color=(0.75, 1.0, 1.0))]

UNIT = dict(
    slug='welder_drone',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/welder_drone_idle.png',
    describe='a compact hovering yellow and blue utility robot with a round armoured body, a cyan eye, two jet thruster pods on its back, a welding torch as its right arm and a three-fingered clamp claw as its left arm',
    paint_style='worn yellow armour plates with chipped edges and rivets, blue plates, yellow and black hazard stripes, dark grey gunmetal joints and pistons, a rusty brown torch nozzle, glowing cyan lights.',
    materials=MATS,
    build=build,
    limb_bones=('pauld', 'uarm', 'farm', 'torch', 'clamp', 'fing', 'tip'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=glide, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Cast': dict(frames=CAST_FRAMES, pose=cast)},
    fx=[dict(clip='Attack', color=FXC, trails=trails()),
        dict(clip='Cast', color=FXC, trails=cast_trails())],
)
run(UNIT, __file__)
