"""Vector Interceptor (Automaton Directorate, slug vector_interceptor): a twin-engine air superiority drone. A
raised central fuselage with a blunt sensor nose (five cyan lenses), an engine nacelle on each side (louvred
intake in front, ribbed vectoring nozzle behind), swing wings with end rails and flaps, two canted fins, two
tailplanes and a torpedo on a pylon under each wing. It flies: no legs, everything is FK; modelled about 1.5 up.
Run: ../kit/unit.sh vector_interceptor stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

BLUE = L(0.20, 0.34, 0.62); BLUE_L = L(0.30, 0.45, 0.72); BLUE_D = L(0.13, 0.21, 0.40)
GREY = L(0.36, 0.37, 0.39); GREY_L = L(0.50, 0.51, 0.53); GREY_D = L(0.23, 0.235, 0.25)
YELLOW = L(0.86, 0.64, 0.14); YELLOW_L = L(0.93, 0.74, 0.25); YELLOW_D = L(0.64, 0.45, 0.10)
BLACK = L(0.08, 0.08, 0.09); CYAN = L(0.10, 0.85, 1.0); TORP = L(0.19, 0.195, 0.21)
ARMOR, METAL, GLOWM, FLAME = 0, 1, 2, 3
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.4),
    dict(name='Metal', rough=0.45, coat=0.05, metallic=0.5),
    # the lenses and flames take paint (no constant `color`): as constant neon they looked flat beside the painted hull
    dict(name='Glow', emit=1.6, rough=0.3),
    dict(name='Flame', emit=2.0, rough=0.3),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ primitives (as in ../jet_jumper)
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

def stripes(b, c, u, v, nrm, w, h, bn, n=4):
    """Hazard marking: n diagonal black slats on the plate face centred at c (u, v in-plane axes, w along u, h along v)."""
    c, u, v, nrm = V(c), V(u).normalized(), V(v).normalized(), V(nrm).normalized()
    hl = 0.5 * h * 0.92
    span = max(0.0, w / 2 - hl * 0.707 - 0.012)
    dg = (u + v).normalized()
    wd = min(h * 0.16, span * 2 / max(1, n - 1) * 0.28)
    for i in range(n):
        o = span * (2 * i / (n - 1) - 1) if n > 1 else 0.0
        bx(b, c + u * o + nrm * 0.004, dg * hl, wd, 0.009, bn, BLACK, up=nrm, n=8, e=6, bev=0, capk=0.05)

def lens(b, c, dr, r, bn, house=GREY_D, depth=0.05):
    """A round sensor: dark housing ring and a glowing dome facing dr; the bone bn runs along dr."""
    c, dr = V(c), V(dr).normalized()
    bone(bn, c - dr * depth, c + dr * 0.12, 'hull', b.side)
    t = dr.orthogonal().normalized()
    cy(b, c - dr * depth * 0.5, dr * depth * 0.6, r * 1.42, 'hull', house, up=t, n=20)
    cy(b, c + dr * 0.004, dr * 0.014, r * 1.18, 'hull', GREY_L, up=t, n=20)
    b.blob(c + dr * 0.012, t * r, r, r * 0.42, bn, CYAN, up=dr, n=16, k=7, mat=GLOWM)

# ------------------------------------------------------------------ fuselage
HH = V((0.0, 0.0, 1.50))      # the hull bone's head: everything pitches and rolls about this point
ZF = 1.58                     # axis of the central fuselage
NY, NZ = 0.50, 1.48           # axis of a nacelle

def build_fuselage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', HH, HH + V((0.5, 0, 0)), 'root')
    h = 'hull'
    # plates from the tail to the nose: dark tail cone, yellow vent section, dark spine, blue band, yellow hood, dark nose
    P(b, [(-1.22, 0, 1.55), (-0.92, 0, 1.57)], [(0.15, 0.11), (0.25, 0.20)], h, GREY_D, e=4, mat=METAL)
    P(b, [(-0.94, 0, ZF), (-0.30, 0, ZF)], [(0.27, 0.225), (0.29, 0.25)], h, YELLOW, e=4, n=20)
    P(b, [(-0.32, 0, ZF), (0.50, 0, ZF)], [(0.275, 0.235), (0.29, 0.24)], h, GREY, e=4, n=20, mat=METAL)
    P(b, [(0.48, 0, ZF), (0.76, 0, ZF)], [(0.30, 0.255), (0.315, 0.26)], h, BLUE, e=4, n=20)
    P(b, [(0.74, 0, ZF), (1.00, 0, ZF - 0.005), (1.34, 0, ZF - 0.03)], [(0.33, 0.27), (0.335, 0.27), (0.29, 0.225)], h, YELLOW, e=4, n=20)
    P(b, [(1.32, 0, 1.545), (1.50, 0, 1.53), (1.68, 0, 1.51)], [(0.275, 0.215), (0.235, 0.185), (0.155, 0.13)], h, GREY_D, e=4, n=20,
      mat=METAL, bev=0.3)
    # raised spine plates on the dark section and the hood, as stepped armour
    P(b, [(-0.26, 0, ZF + 0.235), (0.10, 0, ZF + 0.245)], [(0.17, 0.03), (0.19, 0.03)], h, GREY_D, mat=METAL)
    P(b, [(0.12, 0, ZF + 0.245), (0.46, 0, ZF + 0.24)], [(0.20, 0.03), (0.16, 0.03)], h, GREY_L, mat=METAL)
    P(b, [(0.80, 0, ZF + 0.255), (1.05, 0, ZF + 0.25), (1.28, 0, ZF + 0.195)], [(0.20, 0.03), (0.21, 0.03), (0.15, 0.028)], h, YELLOW_L)
    P(b, [(0.52, 0, ZF + 0.25), (0.72, 0, ZF + 0.255)], [(0.17, 0.022), (0.19, 0.022)], h, BLUE_L)
    # vent in the yellow rear section: dark well and slats
    bx(b, (-0.62, 0, ZF + 0.232), (0.17, 0, 0), 0.14, 0.02, h, GREY_D, mat=METAL)
    for i in range(6):
        bx(b, (-0.76 + 0.056 * i, 0, ZF + 0.252), (0, 0.125, 0), 0.016, 0.006, h, GREY_L, up=(0.5, 0, 1), mat=METAL, n=8, e=4, bev=0)
    bx(b, (-0.38, 0, ZF + 0.245), (0.05, 0, 0), 0.17, 0.018, h, YELLOW_L)
    # belly plate (never seen by a paint view)
    P(b, [(-0.85, 0, ZF - 0.25), (0.2, 0, ZF - 0.265), (1.2, 0, ZF - 0.26)], [(0.20, 0.025), (0.22, 0.025), (0.20, 0.025)], h, BLUE_D)
    for s in (1, -1):
        b.side = s
        # cheeks of the nose section: blue stripe under the hood, yellow cheek plate carrying the side lens
        P(b, [(0.80, 0.325, ZF + 0.10), (1.30, 0.285, ZF + 0.06)], [(0.03, 0.05), (0.025, 0.04)], h, BLUE, up=(0, 0.3, 1))
        P(b, [(0.82, 0.34, ZF - 0.08), (1.30, 0.295, ZF - 0.09)], [(0.03, 0.11), (0.025, 0.09)], h, YELLOW_L, up=(0, 0.1, 1))
        lens(b, (1.10, 0.372, 1.50), (0.12, 1, 0), 0.062, 'lens.sL' if s > 0 else 'lens.sR')
        # headlight pods on the nose's lower corners
        P(b, [(1.26, 0.215, 1.425), (1.50, 0.215, 1.425)], [(0.105, 0.10), (0.10, 0.095)], h, YELLOW, e=4)
        lens(b, (1.535, 0.215, 1.425), (1, 0.12, 0), 0.062, 'lens.fL' if s > 0 else 'lens.fR')
        for p in ((0.86, 0.345, ZF + 0.02), (1.24, 0.31, ZF - 0.0), (0.86, 0.345, ZF - 0.17), (1.24, 0.31, ZF - 0.16)):
            rivet(b, p, (0.1, 1, 0), h)
        for p in ((0.84, 0.17, ZF + 0.287), (1.02, 0.18, ZF + 0.283), (-0.22, 0.14, ZF + 0.268), (0.42, 0.13, ZF + 0.272),
                  (-0.86, 0.20, ZF + 0.225), (-0.36, 0.22, ZF + 0.25)):
            rivet(b, p, (0, 0, 1), h)
        # small ribbed cylinder between fuselage and nacelle, behind the blue band
        b.tube([(0.26, 0.27, ZF + 0.17), (0.46, 0.27, ZF + 0.17)], [0.055, 0.055], h, GREY_D, n=12, k=10, mat=METAL,
               mod=lambda t, th: 1 + 0.14 * sin(t * pi * 5) ** 2)
    b.side = 1
    # centre lens low on the nose, and a chin block under it
    lens(b, (1.70, 0, 1.515), (1, 0, 0), 0.078, 'lens.C', depth=0.06)
    bx(b, (1.56, 0, 1.355), (0.09, 0, 0), 0.10, 0.035, h, GREY, mat=METAL)

# ------------------------------------------------------------------ nacelles
NOZ = V((-1.22, NY, NZ))      # nozzle pivot
FL0 = V((-1.50, NY, NZ))      # root of the exhaust flame

def build_nacelle(b, s):
    b.side = s
    h = 'hull'
    sfx = '.L' if s > 0 else '.R'
    nx = lambda x0, x1, r0, r1, col, **kw: P(b, [(x0, NY, NZ), (x1, NY, NZ)], [r0, r1], h, col, e=4.5, n=20, **kw)
    nx(-1.26, -0.98, (0.185, 0.17), (0.215, 0.195), GREY_D, mat=METAL)
    nx(-1.00, -0.38, (0.215, 0.195), (0.215, 0.195), GREY, mat=METAL)
    nx(-0.40, 0.12, (0.225, 0.205), (0.225, 0.205), YELLOW)
    nx(0.10, 0.40, (0.22, 0.20), (0.22, 0.20), BLUE)
    # intake: open dark frame, recessed face, slats
    b.tube([(0.36, NY, NZ), (0.42, NY, NZ), (0.58, NY, NZ), (0.60, NY, NZ)], [(0.225, 0.205), (0.245, 0.225), (0.245, 0.225), (0.232, 0.212)],
           h, GREY, n=20, e=4.5, mat=METAL, caps=(True, False))
    sharpen(b, 24)
    b.tube([(0.60, NY, NZ), (0.585, NY, NZ), (0.50, NY, NZ)], [(0.232, 0.212), (0.205, 0.185), (0.195, 0.175)], h, GREY_D, n=20, e=4.5,
           mat=METAL, caps=(False, True), capk=0.02)
    for i in range(5):
        bx(b, (0.545, NY, NZ - 0.12 + 0.06 * i), (0, 0.185, 0), 0.03, 0.007, h, GREY_L, up=(0.45, 0, 1), mat=METAL, n=8, e=4, bev=0)
    # top hatches and latches
    bx(b, (-0.14, NY, NZ + 0.21), (0.20, 0, 0), 0.13, 0.018, h, YELLOW_L)
    bx(b, (0.02, NY, NZ + 0.235), (0.07, 0, 0), 0.07, 0.022, h, GREY, mat=METAL)
    bx(b, (-0.26, NY + 0.02, NZ + 0.235), (0.05, 0, 0), 0.05, 0.02, h, GREY_L, mat=METAL)
    bx(b, (0.25, NY, NZ + 0.205), (0.11, 0, 0), 0.12, 0.016, h, BLUE_L)
    bx(b, (-0.58, NY, NZ + 0.20), (0.10, 0, 0), 0.10, 0.02, h, GREY_L, mat=METAL)
    # outer flank: blue plate over the wing root, yellow plate above it
    bx(b, (0.24, NY + 0.222, NZ + 0.06), (0.12, 0, 0), 0.016, 0.085, h, BLUE_L)
    bx(b, (-0.14, NY + 0.227, NZ + 0.09), (0.20, 0, 0), 0.016, 0.065, h, YELLOW_D)
    bx(b, (-0.68, NY + 0.217, NZ + 0.07), (0.22, 0, 0), 0.016, 0.07, h, GREY_L, mat=METAL)
    for p in ((-0.32, NY + 0.245, NZ + 0.12), (0.04, NY + 0.245, NZ + 0.12), (0.15, NY + 0.24, NZ + 0.10), (0.33, NY + 0.24, NZ + 0.10),
              (-0.86, NY + 0.235, NZ + 0.10), (-0.50, NY + 0.235, NZ + 0.10)):
        rivet(b, p, (0, 1, 0), h)
    for p in ((-0.32, NY - 0.10, NZ + 0.232), (0.04, NY + 0.11, NZ + 0.232), (0.16, NY + 0.10, NZ + 0.224), (0.34, NY - 0.10, NZ + 0.224)):
        rivet(b, p, (0, 0, 1), h)
    # belly plate
    bx(b, (-0.35, NY, NZ - 0.20), (0.55, 0, 0), 0.14, 0.02, h, BLUE_D)
    # vectoring nozzle: ribbed barrel, petal ring, dark throat, glow disc; the flame is its own bone and stretches
    nz, fl = 'nozzle' + sfx, 'flame' + sfx
    bone(nz, NOZ, NOZ - X * 0.40, 'hull', s)
    bone(fl, FL0, FL0 - X * 0.34, nz, s)
    cy(b, NOZ - X * 0.01, X * 0.05, 0.185, 'hull', GREY_L, up=Z, n=20)
    b.tube([NOZ - X * 0.02, NOZ - X * 0.22], [0.172, 0.168], nz, GREY_D, n=24, k=14, mat=METAL, up=Z,
           mod=lambda t, th: 1 + 0.07 * sin(t * pi * 4) ** 2)
    b.tube([NOZ - X * 0.22, NOZ - X * 0.26, NOZ - X * 0.40], [0.185, 0.185, 0.155], nz, GREY, n=24, mat=METAL, up=Z, caps=(True, False),
           mod=lambda t, th: 1 + 0.035 * (cos(th * 6) > 0.6))
    b.tube([NOZ - X * 0.40, NOZ - X * 0.39, NOZ - X * 0.27], [0.155, 0.135, 0.12], nz, BLACK, n=24, mat=METAL, up=Z, caps=(False, True), capk=0.02)
    cy(b, NOZ - X * 0.285, X * 0.008, 0.10, nz, CYAN, up=Z, mat=GLOWM, n=20)
    b.tube([FL0 + X * 0.21, FL0 + X * 0.10, FL0 - X * 0.10, FL0 - X * 0.34], [0.085, 0.10, 0.075, 0.006], fl,
           lambda t, th, co: tuple(V(L(0.78, 0.97, 1.0)).lerp(V(L(0.22, 0.88, 1.0)), min(1.0, t * 1.4))), n=14, k=10, up=Z,
           mat=FLAME, capk=0.3)

# ------------------------------------------------------------------ wings
WY0, WY1, WZ = 0.66, 1.94, 1.46
def yy(y): return WY0 + (y - 0.66) / 0.98 * (WY1 - WY0)   # a span position of the first, shorter wing design
def LE(y): return 0.46 - 0.74 * (y - WY0) / (WY1 - WY0)
def TE(y): return -0.80 - 0.10 * (y - WY0) / (WY1 - WY0)
def HG(y): return TE(y) + 0.15                      # flap hinge line
def TH(y): return 0.05 - 0.018 * (y - WY0) / (WY1 - WY0)

def slab(b, y0, y1, ff, fb, bn, col, th=None, z=None, e=4, n=16, **kw):
    """A flat panel between the spans y0 and y1, from the line ff(y) in front to fb(y) behind."""
    pts, rad = [], []
    for y in (y0, y1):
        pts.append(((ff(y) + fb(y)) / 2, y, WZ if z is None else z(y)))
        rad.append(((ff(y) - fb(y)) / 2, th(y) if callable(th) else (th or TH(y))))
    P(b, pts, rad, bn, col, up=Z, e=e, n=n, bev=0, capk=0.05, **kw)

def plate(b, y0, y1, f0, f1, bn, col, **kw):
    """A raised plate on the wing's upper face; f0, f1 are fractions of the chord from the leading edge to the hinge."""
    slab(b, y0, y1, lambda y: LE(y) + (HG(y) - LE(y)) * f0, lambda y: LE(y) + (HG(y) - LE(y)) * f1, bn, col,
         th=0.012, z=lambda y: WZ + TH(y) - 0.003, e=6, n=8, **kw)

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    wg, fp, tp = 'wing' + sfx, 'flap' + sfx, 'tip' + sfx
    piv = V((-0.18, WY0, WZ))
    bone(wg, piv, V(((LE(WY1) + TE(WY1)) / 2, WY1, WZ)), 'hull', s)
    bone(fp, (HG(yy(0.81)), yy(0.81), WZ), (HG(yy(1.51)), yy(1.51), WZ), wg, s)
    bone(tp, ((LE(WY1) + TE(WY1)) / 2, WY1, WZ), ((LE(WY1) + TE(WY1)) / 2, WY1 + 0.12, WZ), wg, s)
    # root glove on the hull, then the swinging panel
    P(b, [(-0.20, NY + 0.10, WZ), (-0.20, WY0 + 0.03, WZ)], [(0.60, 0.062), (0.57, 0.056)], 'hull', GREY, up=Z, e=4, mat=METAL, bev=0)
    slab(b, WY0, WY1, LE, HG, wg, GREY, n=20, mat=METAL)
    slab(b, WY0, yy(0.80), HG, TE, wg, GREY, mat=METAL)
    slab(b, yy(1.52), WY1, HG, TE, wg, BLUE, n=12)
    fy = lambda y: HG(y) - 0.012
    slab(b, yy(0.81), yy(1.51), fy, TE, fp, GREY_L, th=lambda y: TH(y) * 0.8, n=12, mat=METAL)
    slab(b, yy(1.20), yy(1.50), lambda y: HG(y) - 0.03, lambda y: TE(y) + 0.02, fp, BLUE, th=0.01, z=lambda y: WZ + TH(y) * 0.8 - 0.002, e=6, n=8)
    cy(b, ((HG(yy(0.81)) + HG(yy(1.51))) / 2, yy(1.16), WZ), ((HG(yy(1.51)) - HG(yy(0.81))) / 2, (yy(1.51) - yy(0.81)) / 2, 0), 0.028, wg, GREY_D, n=10)
    # panels: blue root plate, grey panels, hazard strip, yellow and blue tip
    plate(b, yy(0.70), yy(0.96), 0.10, 0.50, wg, BLUE)
    plate(b, yy(0.70), yy(0.98), 0.56, 0.95, wg, GREY_L, mat=METAL)
    plate(b, yy(1.00), yy(1.32), 0.42, 0.93, wg, GREY_D, mat=METAL)
    plate(b, yy(1.00), yy(1.30), 0.10, 0.36, wg, YELLOW)
    plate(b, yy(1.36), yy(1.61), 0.08, 0.52, wg, YELLOW)
    plate(b, yy(1.36), yy(1.61), 0.58, 0.96, wg, BLUE)
    ym = yy(1.15)
    u = V((LE(yy(1.30)) - LE(yy(1.00)), yy(1.30) - yy(1.00), 0)).normalized()
    c = V((LE(ym) + (HG(ym) - LE(ym)) * 0.23, ym, WZ + TH(ym) + 0.009))
    stripes(b, c, u, Z.cross(u), Z, 0.40, (LE(ym) - HG(ym)) * 0.22, wg, n=5)
    for y, f in ((yy(0.73), 0.14), (yy(0.93), 0.14), (yy(0.73), 0.46), (yy(0.93), 0.46), (yy(1.03), 0.47), (yy(1.29), 0.47), (yy(1.03), 0.88), (yy(1.29), 0.88),
                 (yy(1.39), 0.13), (yy(1.58), 0.13), (yy(1.39), 0.90), (yy(1.58), 0.90), (yy(0.74), 0.90)):
        rivet(b, (LE(y) + (HG(y) - LE(y)) * f, y, WZ + TH(y) + 0.008), Z, wg, r=0.014)
    # underside panel
    slab(b, yy(0.72), yy(1.55), lambda y: LE(y) - 0.10, lambda y: HG(y) + 0.06, wg, BLUE_D, th=0.01, z=lambda y: WZ - TH(y) + 0.002, e=6, n=8)
    # end rail
    P(b, [(TE(WY1) - 0.06, WY1 + 0.035, WZ + 0.012), (TE(WY1) + 0.05, WY1 + 0.035, WZ + 0.012), (LE(WY1) - 0.02, WY1 + 0.035, WZ + 0.012),
          (LE(WY1) + 0.07, WY1 + 0.035, WZ + 0.005)], [(0.04, 0.062), (0.042, 0.082), (0.042, 0.082), (0.035, 0.05)], tp, YELLOW, e=5, n=12)
    bx(b, ((LE(WY1) + TE(WY1)) / 2, WY1 + 0.078, WZ + 0.012), (0.18, 0, 0), 0.008, 0.05, tp, YELLOW_D, n=8)

# ------------------------------------------------------------------ tail
FB, FT = V((-0.86, NY + 0.03, NZ + 0.17)), V((-1.24, NY + 0.26, NZ + 0.86))
FN = V((0, 0.95, -0.31)).normalized()     # the fin plane's outward normal (canted 18 degrees)
TB, TT = V((-1.13, NY + 0.17, WZ + 0.01)), V((-1.30, 1.16, WZ + 0.01))

def build_tail(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    fn, tl = 'fin' + sfx, 'tail' + sfx
    bone(fn, FB, FT, 'hull', s)
    bone(tl, TB, TT, 'hull', s)
    a0, a1 = 0.36, 0.16
    # fin: fairing on the nacelle, blue blade, yellow leading edge and cap
    bx(b, FB + V((0.0, 0, 0.0)), (0.33, 0, 0), 0.05, 0.04, 'hull', GREY, mat=METAL)
    P(b, [FB, FT], [(a0, 0.028), (a1, 0.022)], fn, BLUE, up=FN, e=4, n=16, bev=0, capk=0.05)
    le0, le1 = FB + X * (a0 - 0.035), FT + X * (a1 - 0.03)
    P(b, [le0, le1], [(0.05, 0.036), (0.04, 0.03)], fn, YELLOW, up=FN, e=4, n=10)
    P(b, [FT - X * (a1 + 0.01) - (FT - FB).normalized() * 0.03, FT + X * (a1 + 0.012) - (FT - FB).normalized() * 0.03],
      [(0.045, 0.034), (0.045, 0.034)], fn, YELLOW, up=FN, e=4, n=10)
    mid = FB.lerp(FT, 0.42)
    for sg in (1, -1):
        bx(b, mid - X * 0.07 + FN * 0.026 * sg, (FT - FB).normalized() * 0.17, 0.10, 0.008, fn, BLUE_L if sg > 0 else BLUE_D, up=FN, n=8)
        rivet(b, FB.lerp(FT, 0.14) - X * 0.2 + FN * 0.03 * sg, FN * sg, fn, r=0.014)
        rivet(b, FB.lerp(FT, 0.14) + X * 0.12 + FN * 0.03 * sg, FN * sg, fn, r=0.014)
    # tailplane: blue with a yellow outer edge
    P(b, [TB, TT], [(0.25, 0.028), (0.15, 0.022)], tl, BLUE, up=Z, e=4, n=16, bev=0, capk=0.05)
    P(b, [TT - X * 0.17 + Y * 0.0, TT + X * 0.17], [(0.035, 0.032), (0.035, 0.032)], tl, YELLOW, up=Z, e=4, n=10)
    td = (TT - TB).normalized()
    P(b, [TB - X * 0.235 + td * 0.06, TT - X * 0.14 - td * 0.03], [(0.03, 0.03), (0.025, 0.026)], tl, YELLOW_D, up=Z, e=4, n=10)
    bx(b, TB.lerp(TT, 0.45) + X * 0.03 + Z * 0.024, td * 0.12, 0.09, 0.008, tl, BLUE_L, n=8)
    cy(b, TB - Y * 0.03, Y * 0.05, 0.05, 'hull', GREY_D, n=12)

# ------------------------------------------------------------------ torpedoes
TH0 = V((-0.48, 1.14, 1.245))     # torpedo tail (the bone's head); the torpedo is 1.0 long
TR = 0.105

def build_torpedo(b, s):
    b.side = s
    tp = 'torp.L' if s > 0 else 'torp.R'
    bone(tp, TH0, TH0 + X * 1.0, 'root', s)       # a child of the root: it follows the hull by its own keys, and leaves it
    # pylon under the wing, on the hull
    bx(b, (-0.05, TH0.y, WZ - 0.075), (0.24, 0, 0), 0.035, 0.045, 'hull', GREY, mat=METAL)
    bx(b, (-0.05, TH0.y, WZ - 0.12), (0.17, 0, 0), 0.05, 0.016, 'hull', GREY_L, mat=METAL)
    o = TH0
    b.tube([o + X * 0.0, o + X * 0.05, o + X * 0.16, o + X * 0.70], [0.062, 0.088, TR, TR], tp, TORP, n=16, up=Z, mat=METAL, capk=0.05)
    b.tube([o + X * 0.70, o + X * 0.80, o + X * 0.90, o + X * 0.97, o + X * 1.0], [TR, TR * 0.97, TR * 0.78, TR * 0.42, TR * 0.12], tp,
           GREY_D, n=16, up=Z, k=10, mat=METAL, capk=0.5, caps=(False, True))
    cy(b, o + X * 0.705, X * 0.018, TR + 0.006, tp, YELLOW, mat=ARMOR, up=Z, n=16)
    cy(b, o + X * 0.20, X * 0.014, TR + 0.005, tp, GREY, up=Z, n=16)
    cy(b, o + X * 0.01, X * 0.012, 0.05, tp, BLACK, up=Z, n=12)
    for a in (pi / 4, 3 * pi / 4, 5 * pi / 4, 7 * pi / 4):
        r = Y * cos(a) + Z * sin(a)
        P(b, [o + X * 0.03 + r * 0.115, o + X * 0.20 + r * 0.105], [(0.052, 0.007), (0.02, 0.007)], tp, GREY, up=X.cross(r), e=4, n=8, bev=0,
          mat=METAL, capk=0.05)

def build(b):
    build_fuselage(b)
    for s in (1, -1):
        build_nacelle(b, s)
        build_wing(b, s)
        build_tail(b, s)
        build_torpedo(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
TRAVEL = 4.0
d = radians
SIDES = ((1, '.L'), (-1, '.R'))

def hull_m(R, off):
    """The hull's world matrix for a rotation about its head and an offset."""
    return Matrix.Translation(V(off) + HH) @ R @ Matrix.Translation(-HH)

def rigid(M, head):
    """fk entry that moves a child of the root by the world matrix M."""
    return (M.to_3x3().to_4x4(), M @ head - head)

def thead(s):
    return V((TH0.x, TH0.y * s, TH0.z))

def fly(f):
    """Forward flight: a slow roll with a little sideslip, two bobs per loop, the wings breathing in sweep and
    flexing, flaps working against the roll, tailplanes and nozzles trimming, the exhaust flames flickering."""
    w = 2 * pi * f / NFRAMES
    Rh = Rx(d(4.0) * sin(w)) @ Ry(d(1.5) + d(1.3) * sin(2 * w + 1.0)) @ Rz(d(1.2) * sin(w + 0.6))
    off = (0.03 * sin(w - 0.8), -0.05 * sin(w - 0.4), 0.055 * sin(2 * w + 0.3))
    fk = {'hull': (Rh, off)}
    scales = {'lens.C': 1 + 0.25 * sin(2 * w), }
    M = hull_m(Rh, off)
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.9
        fk['wing' + sfx] = (Rz(s * d(1.6) * sin(2 * w + 0.4)) @ Rx(s * d(1.3) * sin(2 * w + 1.4)),)
        fk['tip' + sfx] = (Rx(s * d(2.5) * sin(2 * w + 0.6)),)
        fk['flap' + sfx] = (Ry(d(-3.0) - s * d(9.0) * cos(w) + d(3.0) * sin(2 * w)),)
        fk['tail' + sfx] = (Ry(d(5.0) * sin(2 * w + 1.9) + s * d(3.0) * cos(w)),)
        fk['fin' + sfx] = (Rz(d(2.5) * sin(w + 1.2)),)
        fk['nozzle' + sfx] = (Ry(d(4.0) * sin(2 * w + 1.6)) @ Rz(d(2.0) * sin(w + 1.0)),)
        fk['torp' + sfx] = rigid(M, thead(s))
        scales['flame' + sfx] = 1.2 + 0.2 * sin(3 * w + o) + 0.1 * sin(5 * w + 2 * o)
        scales['lens.f' + sfx[1]] = 1 + 0.2 * sin(2 * w + 1.0)
        scales['lens.s' + sfx[1]] = 1 + 0.2 * sin(2 * w + 2.0)
    return fk, planted, scales

LAUNCH = {1: 7.0, -1: 11.0}       # pose frame at which each torpedo's motor lights (left, then right)
RELOAD = {1: 15.0, -1: 17.0}      # pose frame at which the next torpedo starts sliding out to the pylon
GONE = 5                          # frames after the launch at which the torpedo is far out of the picture
DROP = 0.12

def kick(f, s):
    t = LAUNCH[s]
    return curve([(t, 0, 's'), (t + 1.2, 1, 'o'), (t + 5, 0, 's')], f)

def hull_pose(f):
    pitch = curve([(0, 0, 's'), (5, 1, 's'), (13.5, 1, 's'), (20, -0.07, 's'), (ATTACK_FRAMES, 0, 's')], f)
    kl, kr = kick(f, 1), kick(f, -1)
    Rh = Ry(-d(9.0) * pitch - d(2.5) * (kl + kr)) @ Rx(d(5.0) * (kl - kr))
    off = (-0.05 * pitch - 0.07 * (kl + kr), 0.02 * (kr - kl), 0.10 * pitch + 0.05 * (kl + kr))
    return Rh, off, pitch, kl, kr

def flight(s, f):
    """Tail position, direction and matrix of side s's torpedo in free flight at pose frame f >= its launch."""
    t0 = LAUNCH[s]
    Rh, off, *_ = hull_pose(t0)
    M0 = Matrix.Translation((0, 0, -DROP)) @ hull_m(Rh, off)
    dr = (M0.to_3x3() @ X).normalized()
    dt = max(0.0, f - t0)
    p = M0 @ thead(s) + dr * (0.18 * dt + 0.34 * dt * dt) - Z * 0.012 * dt
    return p, dr, M0

def torp_pose(s, f, M):
    """The torpedo hangs on the pylon, drops clear, flies off, and a new one slides out from the nacelle's bay."""
    t0, h = LAUNCH[s], thead(s)
    if f < t0:
        drop = curve([(t0 - 1.6, 0, 's'), (t0, 1, 'i')], f)
        return rigid(Matrix.Translation((0, 0, -DROP * drop)) @ M, h)
    if f < t0 + GONE - 1e-6:
        p, dr, M0 = flight(s, f)
        return (M0.to_3x3().to_4x4(), p - h)
    u = curve([(RELOAD[s], 0, 's'), (RELOAD[s] + 6, 1, 's')], f)
    v = 1 - u
    return rigid(M @ Matrix.Translation((-0.30 * v, -s * (TH0.y - NY) * v, 0.21 * v * v)), h)

def attack(f):
    """Sky Torpedo Volley: the craft pitches up and spreads its wings (0-5); the left torpedo drops and lights at 7,
    the right one at 11, each launch rocking the craft; it levels out (14-24) while two new torpedoes slide out
    from the nacelle bays to the pylons, and ends in the rest pose."""
    Rh, off, pitch, kl, kr = hull_pose(f)
    M = hull_m(Rh, off)
    fk = {'hull': (Rh, off)}
    hot = curve([(0, 0, 's'), (4, 1, 's'), (13, 1, 's'), (19, 0, 's')], f)
    scales = {'lens.C': 1 + 0.9 * hot}
    for s, sfx in SIDES:
        k = kl if s > 0 else kr
        fk['wing' + sfx] = (Rz(-s * d(4.0) * pitch + s * d(1.5) * k) @ Rx(s * d(2.0) * pitch - s * d(3.5) * k),)
        fk['tip' + sfx] = (Rx(s * d(3.0) * pitch - s * d(5.0) * k),)
        fk['flap' + sfx] = (Ry(-d(14.0) * pitch + d(8.0) * k),)
        fk['tail' + sfx] = (Ry(d(13.0) * curve([(0, 0, 's'), (3, 1, 's'), (12, 0.5, 's'), (17, -0.6, 's'), (ATTACK_FRAMES, 0, 's')], f)),)
        fk['fin' + sfx] = (Rz(d(4.0) * (kl - kr)),)
        fk['nozzle' + sfx] = (Ry(d(11.0) * curve([(0, 0, 's'), (3, 1, 's'), (12, 0.4, 's'), (17, -0.5, 's'), (ATTACK_FRAMES, 0, 's')], f)),)
        fk['torp' + sfx] = torp_pose(s, f, M)
        scales['flame' + sfx] = 1 + 0.55 * pitch + 0.3 * (kl + kr) + 0.1 * pitch * sin(f * 2.7 + s)
        scales['lens.f' + sfx[1]] = 1 + 0.9 * hot
        scales['lens.s' + sfx[1]] = 1 + 0.9 * hot
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (0.10, 0.85, 1.0)
FXW = (0.60, 0.97, 1.0)

def exhaust(s, perp, w):
    """One blade of the torpedo's exhaust: a short segment across the flight path at the motor; swept along the
    path it leaves a ribbon, brightest on the axis. Before the launch it stays at the motor."""
    def seg(fr):
        p, dr, _ = flight(s, fr - 1)
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        p = p - dr * 0.03
        return p + (side * perp[0] + upv * perp[1]) * w, p
    return seg

def flash(s, turn0, ln, rad):
    """Launch flash: a segment from the motor sweeps once round the flight axis and leaves a cone pointing back."""
    def seg(fr):
        p, dr, _ = flight(s, LAUNCH[s])
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        u = (fr - 1 - LAUNCH[s] + 0.5) / 1.5
        if u < 0:
            return p, p - dr * 0.01
        a = turn0 + 2 * pi * u
        return p, p - dr * ln + (side * cos(a) + upv * sin(a)) * rad
    return seg

def trails():
    out = []
    for s in (1, -1):
        f0 = LAUNCH[s] + 1           # scene frame of the launch
        for turn0, ln, rad, sp in ((0.0, 0.30, 0.24, 0.2), (pi, 0.45, 0.10, 0)):
            out.append(dict(seg=flash(s, turn0, ln, rad), window=(f0 - 2.0, f0 + 1.0), reach=1.0, sparks=sp, fade=3.0, spark_size=1.3))
        for i, perp in enumerate(((1, 0), (-1, 0), (0, 1), (0, -1))):
            out.append(dict(seg=exhaust(s, perp, 0.12), window=(f0 - 1.5, f0 + 6.0), reach=1.0, sparks=0.5 if i % 2 == 0 else 0,
                            fade=6.0, spark_size=1.4))
        for perp in ((0.7, 0.7), (-0.7, 0.7), (0.7, -0.7), (-0.7, -0.7)):
            out.append(dict(seg=exhaust(s, perp, 0.055), window=(f0 - 1.5, f0 + 6.0), reach=1.0, sparks=0, fade=3.5, color=FXW))
    return out

def cyan_bloom(path):
    """The kit's bloom, limited to cyan pixels (lenses, exhaust, torpedo trails): the stock one also blooms the sunlit
    yellow armour and washes it out."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.8)
    bright = bright * (a[:, :, 2:3] > a[:, :, 0:1] * 1.15) * (a[:, :, 1:2] > a[:, :, 0:1] * 1.1)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = cyan_bloom

UNIT = dict(
    slug='vector_interceptor',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/vector_interceptor_idle.png',
    describe='a twin-engine robotic fighter aircraft drone in yellow and blue armour: a central fuselage with a blunt nose carrying round glowing cyan sensor lights, two long engine nacelles beside it with square louvred intakes in front and round ribbed exhaust nozzles behind, swept wings with yellow winglet tips and hazard stripes, two canted tail fins, two small tailplanes, and a dark torpedo under each wing',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, dark grey gunmetal panels, yellow and black hazard stripes, glowing cyan lights.',
    materials=MATS,
    build=build,
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
