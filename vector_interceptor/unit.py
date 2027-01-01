"""Vector Interceptor (Automaton Directorate, slug vector_interceptor): a twin-engine air superiority drone. A
raised central fuselage with a blunt nose (two large cyan lamps, a smaller one on each cheek), a heavy engine nacelle on each side (louvred
intake in front, ribbed vectoring nozzle behind), broad long swing wings with end rails and flaps, two canted fins, two
tailplanes and a missile pod on a pylon under each wing. It flies: no legs, everything is FK; modelled about 1.5 up.
Run: ../kit/unit.sh vector_interceptor stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

BLUE = L(0.20, 0.34, 0.62); BLUE_L = L(0.30, 0.45, 0.72); BLUE_D = L(0.13, 0.21, 0.40)
GREY = L(0.36, 0.37, 0.39); GREY_L = L(0.50, 0.51, 0.53); GREY_D = L(0.23, 0.235, 0.25)
YELLOW = L(0.86, 0.64, 0.14); YELLOW_L = L(0.93, 0.74, 0.25); YELLOW_D = L(0.64, 0.45, 0.10)
BLACK = L(0.08, 0.08, 0.09); CYAN = L(0.10, 0.85, 1.0); TORP = L(0.19, 0.195, 0.21); WING = L(0.29, 0.295, 0.31)
LENS = L(0.05, 0.74, 0.92)
ARMOR, METAL, GLOWM, FLAME = 0, 1, 2, 3
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.4),
    dict(name='Metal', rough=0.45, coat=0.05, metallic=0.5),
    # the lenses and flames glow constantly, so they take no paint and keep their vertex colours; the lenses' emission
    # is low enough that the cyan does not clip to white from the game camera
    dict(name='Glow', emit=0.55, rough=0.3, paint=False),
    dict(name='Flame', emit=2.0, rough=0.3, paint=False),
    dict(name='Leg', color=L(0.20, 0.205, 0.22), rough=0.45, coat=0.0, metallic=0.7),          # assault mode geometry (unpainted)
    dict(name='LegPaint', color=L(0.72, 0.52, 0.12), rough=0.55, coat=0.0, metallic=0.3),
    dict(name='LegBlue', color=L(0.19, 0.30, 0.52), rough=0.55, coat=0.0, metallic=0.3),
]
LEGM, LEGP, LEGB = 4, 5, 6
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
    b.blob(c + dr * 0.012, t * r, r, r * 0.42, bn, LENS, up=dr, n=16, k=7, mat=GLOWM)

# ------------------------------------------------------------------ fuselage
HH = V((0.0, 0.0, 1.50))      # the hull bone's head: everything pitches and rolls about this point
ZF = 1.58                     # axis of the central fuselage
NY, NZ = 0.64, 1.48           # axis of a nacelle
NA, NB = 0.29, 0.25           # its half width and half height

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
    P(b, [(0.74, 0, ZF), (1.00, 0, ZF - 0.005), (1.34, 0, ZF - 0.03)], [(0.36, 0.28), (0.375, 0.285), (0.35, 0.255)], h, YELLOW, e=4, n=20)
    P(b, [(1.32, 0, 1.545), (1.50, 0, 1.53), (1.68, 0, 1.51)], [(0.335, 0.245), (0.31, 0.225), (0.25, 0.185)], h, GREY_D, e=4, n=20,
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
        P(b, [(0.80, 0.365, ZF + 0.10), (1.30, 0.345, ZF + 0.06)], [(0.03, 0.05), (0.025, 0.04)], h, BLUE, up=(0, 0.3, 1))
        P(b, [(0.82, 0.38, ZF - 0.08), (1.30, 0.355, ZF - 0.09)], [(0.03, 0.11), (0.025, 0.09)], h, YELLOW_L, up=(0, 0.1, 1))
        lens(b, (1.10, 0.415, 1.50), (0.06, 1, 0), 0.066, 'lens.sL' if s > 0 else 'lens.sR')
        # headlight pods on the nose's lower corners
        P(b, [(1.20, 0.235, 1.445), (1.60, 0.235, 1.445)], [(0.165, 0.155), (0.155, 0.145)], h, YELLOW, e=4)
        lens(b, (1.635, 0.235, 1.445), (1, 0.06, 0), 0.10, 'lens.fL' if s > 0 else 'lens.fR', depth=0.06)
        for p in ((0.86, 0.40, ZF + 0.02), (1.24, 0.375, ZF - 0.0), (0.86, 0.40, ZF - 0.17), (1.24, 0.375, ZF - 0.16)):
            rivet(b, p, (0.1, 1, 0), h)
        for p in ((0.84, 0.17, ZF + 0.287), (1.02, 0.18, ZF + 0.283), (-0.22, 0.14, ZF + 0.268), (0.42, 0.13, ZF + 0.272),
                  (-0.86, 0.20, ZF + 0.225), (-0.36, 0.22, ZF + 0.25)):
            rivet(b, p, (0, 0, 1), h)
        # small ribbed cylinder between fuselage and nacelle, behind the blue band
        b.tube([(0.26, 0.27, ZF + 0.17), (0.46, 0.27, ZF + 0.17)], [0.055, 0.055], h, GREY_D, n=12, k=10, mat=METAL,
               mod=lambda t, th: 1 + 0.14 * sin(t * pi * 5) ** 2)
    b.side = 1
    # chin block under the nose, between the two lamp pods
    bx(b, (1.56, 0, 1.335), (0.10, 0, 0), 0.12, 0.04, h, GREY, mat=METAL)

# ------------------------------------------------------------------ nacelles
NOZ = V((-1.22, NY, NZ))      # nozzle pivot
FL0 = V((-1.50, NY, NZ))      # root of the exhaust flame

def build_nacelle(b, s):
    b.side = s
    h = 'hull'
    sfx = '.L' if s > 0 else '.R'
    nx = lambda x0, x1, r0, r1, col, **kw: P(b, [(x0, NY, NZ), (x1, NY, NZ)], [r0, r1], h, col, e=4.5, n=20, **kw)
    nx(-1.26, -0.98, (NA - 0.04, NB - 0.035), (NA - 0.01, NB - 0.01), GREY_D, mat=METAL)
    nx(-1.00, -0.38, (NA - 0.01, NB - 0.01), (NA - 0.01, NB - 0.01), GREY, mat=METAL)
    nx(-0.40, 0.16, (NA, NB), (NA, NB), YELLOW)
    nx(0.14, 0.48, (NA - 0.005, NB - 0.005), (NA - 0.005, NB - 0.005), BLUE)
    # intake: a heavy open dark frame, recessed face, slats
    b.tube([(0.44, NY, NZ), (0.50, NY, NZ), (0.72, NY, NZ), (0.745, NY, NZ)],
           [(NA, NB), (NA + 0.035, NB + 0.035), (NA + 0.035, NB + 0.035), (NA + 0.015, NB + 0.015)],
           h, GREY, n=20, e=4.5, mat=METAL, caps=(True, False))
    sharpen(b, 24)
    b.tube([(0.745, NY, NZ), (0.73, NY, NZ), (0.62, NY, NZ)], [(NA + 0.015, NB + 0.015), (NA - 0.03, NB - 0.03), (NA - 0.04, NB - 0.04)], h, GREY_D,
           n=20, e=4.5, mat=METAL, caps=(False, True), capk=0.02)
    for i in range(6):
        bx(b, (0.675, NY, NZ - 0.16 + 0.064 * i), (0, NA - 0.05, 0), 0.036, 0.008, h, GREY_L, up=(0.45, 0, 1), mat=METAL, n=8, e=4, bev=0)
    # top hatches and latches
    bx(b, (-0.14, NY, NZ + NB + 0.005), (0.22, 0, 0), 0.17, 0.018, h, YELLOW_L)
    bx(b, (0.02, NY, NZ + NB + 0.03), (0.08, 0, 0), 0.09, 0.022, h, GREY, mat=METAL)
    bx(b, (-0.26, NY + 0.03, NZ + NB + 0.03), (0.05, 0, 0), 0.06, 0.02, h, GREY_L, mat=METAL)
    bx(b, (0.29, NY, NZ + NB - 0.002), (0.13, 0, 0), 0.16, 0.016, h, BLUE_L)
    bx(b, (-0.62, NY, NZ + NB - 0.012), (0.12, 0, 0), 0.13, 0.02, h, GREY_L, mat=METAL)
    # outer flank: blue plate over the wing root, yellow plate above it
    bx(b, (0.28, NY + NA - 0.006, NZ + 0.08), (0.14, 0, 0), 0.016, 0.10, h, BLUE_L)
    bx(b, (-0.14, NY + NA + 0.002, NZ + 0.11), (0.22, 0, 0), 0.016, 0.075, h, YELLOW_D)
    bx(b, (-0.68, NY + NA - 0.018, NZ + 0.09), (0.22, 0, 0), 0.016, 0.08, h, GREY_L, mat=METAL)
    for p in ((-0.33, NY + NA + 0.02, NZ + 0.15), (0.05, NY + NA + 0.02, NZ + 0.15), (0.17, NY + NA + 0.012, NZ + 0.14), (0.39, NY + NA + 0.012, NZ + 0.14),
              (-0.86, NY + NA, NZ + 0.13), (-0.50, NY + NA, NZ + 0.13)):
        rivet(b, p, (0, 1, 0), h)
    for p in ((-0.33, NY - 0.14, NZ + NB + 0.027), (0.05, NY + 0.15, NZ + NB + 0.027), (0.18, NY + 0.13, NZ + NB + 0.017), (0.40, NY - 0.13, NZ + NB + 0.017)):
        rivet(b, p, (0, 0, 1), h)
    # belly plate
    bx(b, (-0.30, NY, NZ - NB + 0.005), (0.62, 0, 0), 0.19, 0.02, h, BLUE_D)
    # vectoring nozzle: ribbed barrel, petal ring, dark throat, glow disc; the flame is its own bone and stretches
    nz, fl = 'nozzle' + sfx, 'flame' + sfx
    bone(nz, NOZ, NOZ - X * 0.40, 'hull', s)
    bone(fl, FL0, FL0 - X * 0.34, nz, s)
    cy(b, NOZ - X * 0.01, X * 0.05, 0.255, 'hull', GREY_L, up=Z, n=20)
    b.tube([NOZ - X * 0.02, NOZ - X * 0.22], [0.238, 0.232], nz, GREY_D, n=24, k=14, mat=METAL, up=Z,
           mod=lambda t, th: 1 + 0.07 * sin(t * pi * 4) ** 2)
    b.tube([NOZ - X * 0.22, NOZ - X * 0.26, NOZ - X * 0.40], [0.258, 0.258, 0.215], nz, GREY, n=24, mat=METAL, up=Z, caps=(True, False),
           mod=lambda t, th: 1 + 0.035 * (cos(th * 6) > 0.6))
    b.tube([NOZ - X * 0.40, NOZ - X * 0.39, NOZ - X * 0.27], [0.215, 0.19, 0.17], nz, BLACK, n=24, mat=METAL, up=Z, caps=(False, True), capk=0.02)
    cy(b, NOZ - X * 0.285, X * 0.008, 0.145, nz, CYAN, up=Z, mat=GLOWM, n=20)
    b.tube([FL0 + X * 0.21, FL0 + X * 0.10, FL0 - X * 0.10, FL0 - X * 0.34], [0.115, 0.135, 0.10, 0.008], fl,
           lambda t, th, co: tuple(V(L(0.78, 0.97, 1.0)).lerp(V(L(0.22, 0.88, 1.0)), min(1.0, t * 1.4))), n=14, k=10, up=Z,
           mat=FLAME, capk=0.3)

# ------------------------------------------------------------------ wings
WY0, WY1, WZ = 0.90, 2.56, 1.46
def yy(y): return WY0 + (y - 0.66) / 0.98 * (WY1 - WY0)   # a span position of the first, shorter wing design
def LE(y): return 0.55 - 0.72 * (y - WY0) / (WY1 - WY0)
def TE(y): return -0.80 - 0.03 * (y - WY0) / (WY1 - WY0)
def HG(y): return TE(y) + 0.15                      # flap hinge line
def TH(y): return 0.06 - 0.024 * (y - WY0) / (WY1 - WY0)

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

WPIV = V((-0.18, WY0, WZ))     # the wing bone's head

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    wg, fp, tp = 'wing' + sfx, 'flap' + sfx, 'tip' + sfx
    piv = WPIV
    bone(wg, piv, V(((LE(WY1) + TE(WY1)) / 2, WY1, WZ)), 'hull', s)
    bone(fp, (HG(yy(0.81)), yy(0.81), WZ), (HG(yy(1.51)), yy(1.51), WZ), wg, s)
    bone(tp, ((LE(WY1) + TE(WY1)) / 2, WY1, WZ), ((LE(WY1) + TE(WY1)) / 2, WY1 + 0.12, WZ), wg, s)
    # root glove on the hull, then the swinging panel
    P(b, [(-0.125, NY + 0.10, WZ), (-0.125, WY0 + 0.03, WZ)], [(0.675, 0.072), (0.665, 0.066)], 'hull', WING, up=Z, e=4, mat=METAL, bev=0)
    slab(b, WY0, WY1, LE, HG, wg, WING, n=20, mat=METAL)
    slab(b, WY0, yy(0.80), HG, TE, wg, WING, mat=METAL)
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
    stripes(b, c, u, Z.cross(u), Z, 0.52, (LE(ym) - HG(ym)) * 0.22, wg, n=5)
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
FB, FT = V((-0.86, NY + 0.03, NZ + NB - 0.035)), V((-1.30, NY + 0.31, NZ + 1.04))
FN = V((0, 0.95, -0.31)).normalized()     # the fin plane's outward normal (canted 18 degrees)
TB, TT = V((-1.20, NY + NA - 0.06, WZ + 0.01)), V((-1.38, 1.52, WZ + 0.01))

def build_tail(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    fn, tl = 'fin' + sfx, 'tail' + sfx
    bone(fn, FB, FT, 'hull', s)
    bone(tl, TB, TT, 'hull', s)
    a0, a1 = 0.43, 0.19
    # fin: fairing on the nacelle, blue blade, yellow leading edge and cap
    bx(b, FB + V((0.0, 0, 0.0)), (0.33, 0, 0), 0.05, 0.04, 'hull', GREY, mat=METAL)
    P(b, [FB, FT], [(a0, 0.028), (a1, 0.022)], fn, BLUE, up=FN, e=4, n=16, bev=0, capk=0.05)
    le0, le1 = FB + X * (a0 - 0.035), FT + X * (a1 - 0.03)
    P(b, [le0, le1], [(0.05, 0.036), (0.04, 0.03)], fn, YELLOW, up=FN, e=4, n=10)
    P(b, [FT - X * (a1 + 0.01) - (FT - FB).normalized() * 0.03, FT + X * (a1 + 0.012) - (FT - FB).normalized() * 0.03],
      [(0.045, 0.034), (0.045, 0.034)], fn, YELLOW, up=FN, e=4, n=10)
    mid = FB.lerp(FT, 0.42)
    for sg in (1, -1):
        bx(b, mid - X * 0.07 + FN * 0.026 * sg, (FT - FB).normalized() * 0.22, 0.12, 0.008, fn, BLUE_L if sg > 0 else BLUE_D, up=FN, n=8)
        rivet(b, FB.lerp(FT, 0.14) - X * 0.2 + FN * 0.03 * sg, FN * sg, fn, r=0.014)
        rivet(b, FB.lerp(FT, 0.14) + X * 0.12 + FN * 0.03 * sg, FN * sg, fn, r=0.014)
    # tailplane: blue with a yellow outer edge
    P(b, [TB, TT], [(0.25, 0.028), (0.15, 0.022)], tl, BLUE, up=Z, e=4, n=16, bev=0, capk=0.05)
    P(b, [TT - X * 0.17 + Y * 0.0, TT + X * 0.17], [(0.035, 0.032), (0.035, 0.032)], tl, YELLOW, up=Z, e=4, n=10)
    td = (TT - TB).normalized()
    P(b, [TB - X * 0.235 + td * 0.06, TT - X * 0.14 - td * 0.03], [(0.03, 0.03), (0.025, 0.026)], tl, YELLOW_D, up=Z, e=4, n=10)
    bx(b, TB.lerp(TT, 0.45) + X * 0.03 + Z * 0.024, td * 0.12, 0.09, 0.008, tl, BLUE_L, n=8)
    cy(b, TB - Y * 0.03, Y * 0.05, 0.05, 'hull', GREY_D, n=12)

# ------------------------------------------------------------------ missile pods
PY, PZ, PR = 1.76, 1.185, 0.175   # span position, axis height and radius of a pod
PX0, PX1 = -0.64, 0.46            # its rear end and its open front rim
MR, ML = 0.122, 0.75              # radius and length of a missile
TH0 = V((PX1 + 0.16 - ML, PY, PZ))   # missile tail (the bone's head): at rest the nose looks 0.16 out of the pod

def build_torpedo(b, s):
    """A dark launch tube on a pylon under the wing (on the wing bone), the game's muzzle mark at its rim, and the
    missile that sits in it with its nose showing."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    tp, wg = 'torp' + sfx, 'wing' + sfx
    bone(tp, TH0, TH0 + X * ML, 'root', s)       # a child of the root: it follows the wing by its own keys, and leaves it
    # mark for the game: where the missile leaves (the centre of the pod's front rim) and its direction
    bone('fx_muzzle' + sfx, (PX1, PY, PZ), (PX1 + 0.1, PY, PZ), wg, s)
    bx(b, (-0.12, PY, WZ - 0.085), (0.30, 0, 0), 0.045, 0.06, wg, GREY, mat=METAL)
    bx(b, (-0.12, PY, PZ + PR - 0.012), (0.22, 0, 0), 0.075, 0.02, wg, GREY_L, mat=METAL)
    b.tube([(PX0 - 0.17, PY, PZ), (PX0 - 0.10, PY, PZ), (PX0 + 0.10, PY, PZ), (PX1, PY, PZ)], [0.05, 0.12, PR, PR], wg, TORP, n=20, up=Z,
           mat=METAL, capk=0.3, caps=(True, False))
    b.tube([(PX1, PY, PZ), (PX1 - 0.012, PY, PZ), (PX1 - 0.34, PY, PZ)], [PR, PR - 0.035, PR - 0.04], wg, BLACK, n=20, up=Z, mat=METAL,
           caps=(False, True), capk=0.02)
    b.tube([(PX1 - 0.10, PY, PZ), (PX1 - 0.04, PY, PZ)], [PR + 0.008, PR + 0.008], wg, YELLOW, n=20, up=Z, caps=(False, False))
    b.tube([(PX0 + 0.16, PY, PZ), (PX0 + 0.22, PY, PZ)], [PR + 0.007, PR + 0.007], wg, GREY, n=20, up=Z, mat=METAL, caps=(False, False))
    b.tube([(-0.02, PY, PZ), (0.03, PY, PZ)], [PR + 0.006, PR + 0.006], wg, GREY_D, n=20, up=Z, mat=METAL, caps=(False, False))
    o = TH0
    b.tube([o + X * 0.0, o + X * 0.04, o + X * 0.10, o + X * 0.50], [0.06, 0.09, MR, MR], tp, TORP, n=16, up=Z, mat=METAL, capk=0.05)
    b.tube([o + X * 0.50, o + X * 0.60, o + X * 0.68, o + X * 0.73, o + X * ML], [MR, MR * 0.96, MR * 0.74, MR * 0.42, MR * 0.12], tp,
           GREY_D, n=16, up=Z, k=10, mat=METAL, capk=0.5, caps=(False, True))
    cy(b, o + X * 0.47, X * 0.014, MR + 0.004, tp, YELLOW, mat=ARMOR, up=Z, n=16)
    cy(b, o + X * 0.01, X * 0.012, 0.05, tp, BLACK, up=Z, n=12)

def build(b):
    build_fuselage(b)
    for s in (1, -1):
        build_nacelle(b, s)
        build_wing(b, s)
        build_tail(b, s)
        build_torpedo(b, s)
    b.side = 1
    if mode_geometry():
        build_assault(b)

# ------------------------------------------------------------------ assault mode: two legs and a chin gun
# Mode geometry (artwork vector_interceptor-assault_mode.png): a leg under each nacelle (thigh, shin, foot) and a
# twin gatling under the nose. All seven bones hang on the root, so that they sort after every old bone; the clips
# key them by world matrices (legs by a two-bone solve from hip to ankle).
HIP0 = V((-0.10, NY, 1.22))          # hip under the nacelle; the leg is modelled hanging from the craft in flight
KNEE0 = HIP0 + V((-0.52, 0, -0.46))  # the long leg is modelled bent double, so that it stays inside the old bounds
ANK0 = KNEE0 + V((0.44, 0, -0.54))
SOLE = 0.12                          # the sole lies this far below the ankle
GUN0 = V((1.50, 0, 1.33))            # the gun's bone, inside the chin block
GMUZ = V((2.12, 0.085, 1.205))       # left muzzle

def lbar(b, p0, p1, a, c, bn, up, mat, n=8):
    b.tube([V(p0), V(p1)], [(a, c)] * 2, bn, (0.3, 0.3, 0.3), n=n, up=up, e=5, mat=mat, capk=0.03)

def build_assault(b):
    with extras(b):
        for s, sfx in SIDES:
            b.side = s
            th, sh, ft = 'vthigh' + sfx, 'vshin' + sfx, 'vfoot' + sfx
            bone(th, HIP0, KNEE0, 'root', s)
            bone(sh, KNEE0, ANK0, 'root', s)
            bone(ft, ANK0, ANK0 + V((0.25, 0, -0.08)), 'root', s)
            sd, fd = (KNEE0 - HIP0).normalized(), (ANK0 - KNEE0).normalized()
            b.tube([HIP0 - Y * 0.21, HIP0 + Y * 0.21], [0.20, 0.20], th, (0.3, 0.3, 0.3), n=8, up=X, mat=LEGM, capk=0.03)     # hip drum
            lbar(b, HIP0.lerp(KNEE0, 0.10), HIP0.lerp(KNEE0, 0.92), 0.185, 0.155, th, sd.cross(Y), LEGP)
            b.tube([KNEE0 - Y * 0.20, KNEE0 + Y * 0.20], [0.165, 0.165], sh, (0.3, 0.3, 0.3), n=8, up=X, mat=LEGM, capk=0.03)  # knee drum
            lbar(b, KNEE0.lerp(ANK0, 0.10), KNEE0.lerp(ANK0, 0.55), 0.175, 0.15, sh, fd.cross(Y), LEGB)                       # blue knee guard
            lbar(b, KNEE0.lerp(ANK0, 0.45), ANK0 + Z * 0.02, 0.15, 0.125, sh, fd.cross(Y), LEGP)
            lbar(b, ANK0 + V((0, 0, 0.07)), ANK0 + V((0, 0, -0.06)), 0.15, 0.14, ft, X, LEGM)                                 # ankle block
            lbar(b, ANK0 + V((-0.22, 0, -0.075)), ANK0 + V((0.46, 0, -0.075)), 0.24, 0.045, ft, Z, LEGM)                      # foot plate
        b.side = 1
        bone('vgun', GUN0, GUN0 + X * 0.5, 'root')
        lbar(b, (1.22, 0, 1.225), (1.66, 0, 1.225), 0.17, 0.085, 'vgun', Z, LEGM)
        for y in (GMUZ.y, -GMUZ.y):
            b.tube([(1.58, y, GMUZ.z), (GMUZ.x - 0.02, y, GMUZ.z)], [0.048, 0.048], 'vgun', (0.2, 0.2, 0.2), n=6, up=Y, mat=LEGM, capk=0.03)
            b.tube([(GMUZ.x - 0.14, y, GMUZ.z), (GMUZ.x, y, GMUZ.z)], [0.068, 0.068], 'vgun', (0.2, 0.2, 0.2), n=6, up=Y, mat=LEGM, capk=0.03)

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

def wing_m(M, s, Rw):
    """World matrix of side s's wing bone (and of the pod it carries) for the hull matrix M and the wing's rotation."""
    h = M @ V((WPIV.x, WPIV.y * s, WPIV.z))
    return Matrix.Translation(h) @ Rw @ Matrix.Translation(-h) @ M

def fly(f):
    """Forward flight: a slow roll with a little sideslip, two bobs per loop, the wings breathing in sweep and
    flexing, flaps working against the roll, tailplanes and nozzles trimming, the exhaust flames flickering."""
    w = 2 * pi * f / NFRAMES
    Rh = Rx(d(4.0) * sin(w)) @ Ry(d(1.5) + d(1.3) * sin(2 * w + 1.0)) @ Rz(d(1.2) * sin(w + 0.6))
    off = (0.03 * sin(w - 0.8), -0.05 * sin(w - 0.4), 0.055 * sin(2 * w + 0.3))
    fk = {'hull': (Rh, off)}
    scales = {}
    M = hull_m(Rh, off)
    for s, sfx in SIDES:
        o = 0.0 if s > 0 else 1.9
        Rw = Rz(s * d(1.6) * sin(2 * w + 0.4)) @ Rx(s * d(1.3) * sin(2 * w + 1.4))
        fk['wing' + sfx] = (Rw,)
        fk['tip' + sfx] = (Rx(s * d(2.5) * sin(2 * w + 0.6)),)
        fk['flap' + sfx] = (Ry(d(-3.0) - s * d(9.0) * cos(w) + d(3.0) * sin(2 * w)),)
        fk['tail' + sfx] = (Ry(d(5.0) * sin(2 * w + 1.9) + s * d(3.0) * cos(w)),)
        fk['fin' + sfx] = (Rz(d(2.5) * sin(w + 1.2)),)
        fk['nozzle' + sfx] = (Ry(d(4.0) * sin(2 * w + 1.6)) @ Rz(d(2.0) * sin(w + 1.0)),)
        fk['torp' + sfx] = rigid(wing_m(M, s, Rw), thead(s))
        scales['flame' + sfx] = 1.2 + 0.2 * sin(3 * w + o) + 0.1 * sin(5 * w + 2 * o)
        scales['lens.f' + sfx[1]] = 1 + 0.2 * sin(2 * w + 1.0)
        scales['lens.s' + sfx[1]] = 1 + 0.2 * sin(2 * w + 2.0)
    return fk, planted, scales

LAUNCH = {1: 7.0, -1: 11.0}       # pose frame at which each torpedo's motor lights (left, then right)
RELOAD = {1: 15.0, -1: 17.0}      # pose frame at which the next torpedo starts sliding out to the pylon
GONE = 5                          # frames after the launch at which the torpedo is far out of the picture

def kick(f, s):
    t = LAUNCH[s]
    return curve([(t, 0, 's'), (t + 1.2, 1, 'o'), (t + 5, 0, 's')], f)

def hull_pose(f):
    pitch = curve([(0, 0, 's'), (5, 1, 's'), (13.5, 1, 's'), (20, -0.07, 's'), (ATTACK_FRAMES, 0, 's')], f)
    kl, kr = kick(f, 1), kick(f, -1)
    Rh = Ry(-d(9.0) * pitch - d(2.5) * (kl + kr)) @ Rx(d(5.0) * (kl - kr))
    off = (-0.05 * pitch - 0.07 * (kl + kr), 0.02 * (kr - kl), 0.10 * pitch + 0.05 * (kl + kr))
    return Rh, off, pitch, kl, kr

def wing_pose(s, f):
    """The wing's rotation in the attack, and the world matrix of the pod under it."""
    Rh, off, pitch, kl, kr = hull_pose(f)
    k = kl if s > 0 else kr
    Rw = Rz(-s * d(4.0) * pitch + s * d(1.5) * k) @ Rx(s * d(2.0) * pitch - s * d(3.5) * k)
    return Rw, wing_m(hull_m(Rh, off), s, Rw)

def flight(s, f):
    """Tail position, direction and matrix of side s's missile in free flight at pose frame f >= its launch: it
    leaves along the axis of the pod as that stood at the launch."""
    t0 = LAUNCH[s]
    M0 = wing_pose(s, t0)[1]
    dr = (M0.to_3x3() @ X).normalized()
    dt = max(0.0, f - t0)
    p = M0 @ thead(s) + dr * (0.18 * dt + 0.34 * dt * dt) - Z * 0.004 * dt * dt
    return p, dr, M0

def torp_pose(s, f):
    """The missile sits in its pod, flies off along the pod's axis, and the next one slides forward inside the pod
    until its nose shows."""
    t0, h = LAUNCH[s], thead(s)
    W = wing_pose(s, f)[1]
    if f < t0:
        return rigid(W, h)
    if f < t0 + GONE - 1e-6:
        p, dr, M0 = flight(s, f)
        return (M0.to_3x3().to_4x4(), p - h)
    v = 1 - curve([(RELOAD[s], 0, 's'), (RELOAD[s] + 6, 1, 's')], f)
    return rigid(W @ Matrix.Translation((-0.42 * v, 0, 0)), h)

def attack(f):
    """Sky Torpedo Volley: the craft pitches up and spreads its wings (0-5); the left wing pod fires its missile at 7,
    the right one at 11, each launch rocking the craft; it levels out (14-24) while the next missiles slide forward
    in the pods, and ends in the rest pose."""
    Rh, off, pitch, kl, kr = hull_pose(f)
    fk = {'hull': (Rh, off)}
    hot = curve([(0, 0, 's'), (4, 1, 's'), (13, 1, 's'), (19, 0, 's')], f)
    scales = {}
    for s, sfx in SIDES:
        k = kl if s > 0 else kr
        fk['wing' + sfx] = (wing_pose(s, f)[0],)
        fk['tip' + sfx] = (Rx(s * d(3.0) * pitch - s * d(5.0) * k),)
        fk['flap' + sfx] = (Ry(-d(14.0) * pitch + d(8.0) * k),)
        fk['tail' + sfx] = (Ry(d(13.0) * curve([(0, 0, 's'), (3, 1, 's'), (12, 0.5, 's'), (17, -0.6, 's'), (ATTACK_FRAMES, 0, 's')], f)),)
        fk['fin' + sfx] = (Rz(d(4.0) * (kl - kr)),)
        fk['nozzle' + sfx] = (Ry(d(11.0) * curve([(0, 0, 's'), (3, 1, 's'), (12, 0.4, 's'), (17, -0.5, 's'), (ATTACK_FRAMES, 0, 's')], f)),)
        fk['torp' + sfx] = torp_pose(s, f)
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

# a fourth paint view from straight below, for the wing undersides and the pods
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    tv = unitkit.VIEWS['top']
    unitkit.VIEWS['bottom'] = (V((1, 0, 0)), V((0, -1, 0)), tv[2], 0.0, tv[4], False, False)

def write_jobs(unit):
    import json
    bottom = unitkit.VIEWS.pop('bottom')
    _write_jobs(unit)
    unitkit.VIEWS['bottom'] = bottom
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    top, new = 'an exact top-down view', 'an exact view of the underside from straight below'
    assert top in jobs['paint_top']['prompt'], 'invariant: the kit names the top view in its prompt'
    jobs['paint_bottom'] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_bottom.png'), jobs['paint_top']['ref'][1]],
                            'prompt': jobs['paint_top']['prompt'].replace(top, new)}
    json.dump(jobs, open(path, 'w'), indent=1)

_bake_atlas = unitkit.bake_atlas

def bake_atlas(ob, *a, **kw):
    """Flow leaves the exhaust flames out of the top view, and the kit then fits the picture to a silhouette that is
    too short. The flames take no paint anyway, so where the picture is empty behind the nozzles they are copied in
    from the reference view before the fit."""
    import numpy as np
    from PIL import Image
    path = os.path.join(unitkit.OUT, 'flow', 'paint_top.png')
    if os.path.exists(path):
        ref = Image.open(os.path.join(unitkit.OUT, 'paint', 'ref_top.png')).convert('RGB')
        mask = np.asarray(Image.open(os.path.join(unitkit.OUT, 'paint', 'mask_top.png')).convert('L')) > 127
        im = Image.open(path).convert('RGB').resize(ref.size, Image.LANCZOS)
        px = np.array(im)
        _, _, cx, _, W, _, _ = unitkit.VIEWS['top']
        col = int(((NOZ.x - 0.42 - cx) / W + 0.5) * ref.size[0])     # just behind the nozzles' rear rims
        empty = np.abs(px.astype(np.int16) - 128).max(axis=2) <= 24
        fill = mask & empty
        fill[:, col:] = False
        if fill.any():
            px[fill] = np.asarray(ref)[fill]
            Image.fromarray(px).save(path)
            print('PAINT top: %d flame pixels copied from the reference' % int(fill.sum()), flush=True)
    return _bake_atlas(ob, *a, **kw)

unitkit.set_views, unitkit.write_jobs, unitkit.bake_atlas = set_views, write_jobs, bake_atlas

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Hover loop from and to the rest pose: the craft bobs and rolls a little, wings and tailplanes trim, the
    flames flicker, the lenses pulse."""
    w = 2 * pi * f / IDLE_FRAMES
    Rh = Rx(d(1.6) * sin(w)) @ Ry(d(0.9) * osc(w, 0.8))
    off = (0, -0.02 * sin(w), 0.035 * sin(w) + 0.01 * osc(2 * w, 0.7))
    fk = {'hull': (Rh, off)}
    scales = {}
    M = hull_m(Rh, off)
    for s, sfx in SIDES:
        Rw = Rx(s * d(1.0) * osc(2 * w, 0.9))
        fk['wing' + sfx] = (Rw,)
        fk['tip' + sfx] = (Rx(s * d(1.5) * osc(2 * w, 1.4)),)
        fk['flap' + sfx] = (Ry(-s * d(5.0) * sin(w)),)
        fk['tail' + sfx] = (Ry(d(3.0) * osc(w, 1.2) + s * d(2.0) * sin(w)),)
        fk['fin' + sfx] = (Rz(d(1.5) * sin(w)),)
        fk['nozzle' + sfx] = (Ry(d(3.0) * osc(w, 1.6)),)
        fk['torp' + sfx] = rigid(wing_m(M, s, Rw), thead(s))
        scales['flame' + sfx] = 1 + 0.10 * sin(3 * w) + 0.06 * sin(5 * w + s) - 0.06 * sin(s)
        scales['lens.f' + sfx[1]] = 1 + 0.15 * (0.5 - 0.5 * cos(2 * w))
        scales['lens.s' + sfx[1]] = 1 + 0.15 * (0.5 - 0.5 * cos(2 * w))
    return fk, planted, scales

# ------------------------------------------------------------------ assault mode clips
# Assault mode: the craft sets down on two legs that unfold from under the nacelles, folds its wings up and back,
# throttles the engines down and lowers a twin gatling from the chin. It walks in this mode.
DROP, NOSE = -0.12, 2.0              # hull height change from flight to standing (negative: it stands up on its legs), nose-down pitch (degrees)
SQ = 0.22                            # depth of a full squat: land beyond 1 (or below 0) moves the hull by this per unit
STX = -0.14                          # x of the standing ankle
REACH = V((STX + 0.10, 0, -1.30))    # from the hip to where the unfolding leg reaches for the ground

def hz(land):
    """Hull height offset for the landing parameter: 0 in flight, -DROP standing, squats and hops beyond."""
    return -DROP * max(0.0, min(1.0, land)) - SQ * (max(0.0, land - 1.0) + min(0.0, land))

WUP, WBACK = 34.0, 12.0              # degrees the wings fold up and sweep back
ANK = SOLE + 0.0                     # ankle height with the sole on the ground (rest sole is at ANK0.z - SOLE)
L1, L2 = (KNEE0 - HIP0).length, (ANK0 - KNEE0).length
FOLD = V((0.03, 0, -0.20))           # ankle against the hip: the folded leg lies forward along the nacelle's belly
AENTER, ALEAVE, AIDLE, AWALK, AATTACK = 36, 30, 48, 24, 24
ASTRIDE, ADUTY, ALIFT = 0.62, 0.60, 0.24

def side_v(v, s):
    return V((v.x, v.y * s, v.z))

def frame3(dr, n):
    dr = dr.normalized()
    n = (n - dr * n.dot(dr)).normalized()
    return Matrix((dr, n, dr.cross(n))).transposed()

REST_TH, REST_SH = frame3(KNEE0 - HIP0, Y), frame3(ANK0 - KNEE0, Y)

def leg_keys(fk, scales, M, s, sfx, ankle, k, droop=0.0):
    """Keys side s's leg under the hull matrix M with its ankle at the world point `ankle` (pulled in if out of
    reach), at scale k; droop (degrees) tips the toe down."""
    hip = M @ side_v(HIP0, s)
    v = ankle - hip
    dist = max(abs(L1 - L2) + 0.03, min(L1 + L2 - 0.002, v.length))
    u = v.normalized()
    ankle = hip + u * dist
    pf = (X - u * u.x).normalized()                      # the knee points forward
    ca = (L1 * L1 + dist * dist - L2 * L2) / (2 * L1 * dist)
    knee = hip + u * L1 * ca + pf * L1 * (max(0.0, 1 - ca * ca)) ** 0.5
    n = pf.cross(u)
    kk = HIDE if k <= HIDE[0] else (k, k, k)
    fk['vthigh' + sfx] = ((frame3(knee - hip, n) @ REST_TH.inverted()).to_4x4(), tuple(hip - side_v(HIP0, s)))
    fk['vshin' + sfx] = ((frame3(ankle - knee, n) @ REST_SH.inverted()).to_4x4(), tuple(knee - side_v(KNEE0, s)))
    fk['vfoot' + sfx] = (Ry(d(droop)), tuple(ankle - side_v(ANK0, s)))
    for nm in ('vthigh', 'vshin', 'vfoot'):
        scales[nm + sfx] = kk

def stance(s, dx=0.0, dz=0.0):
    """World place of side s's ankle when it stands under the landed craft."""
    return V((STX + dx, s * ANK0.y, ANK + dz))

def armed(pose):
    """Wraps a clip of the default state: the torpedoes, which assault mode hides, are keyed at full size."""
    def wrapped(f):
        fk, foot, scales = pose(f)
        scales = dict(scales)
        for _, sfx in SIDES:
            scales['torp' + sfx] = (1, 1, 1)
        return fk, foot, scales
    return wrapped

def assault(wing, land, ext, gun, pitch=0.0, roll=0.0, yaw=0.0, off=(0, 0, 0), flame=None, ankles=None, droop=(0, 0),
            slide=0.0, gpitch=0.0, lens=1.0, flex=0.0):
    """The pose between flight (all 0) and the assault pose (wing = land = ext = gun = 1, pitch = NOSE). wing folds
    the wings, land lowers the hull by DROP, ext brings the legs out (to 0.2 they grow, folded; then they reach
    down, and stand once the ground stops them), gun lowers the gatling. On top: hull pitch, roll, yaw (degrees)
    and offset, the flame scale, explicit ankle points (walking), toe droop, gun slide and pitch, lens scale, and a
    flex of the wing tips (degrees)."""
    Rh = Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(pitch))
    off = (off[0], off[1], off[2] + hz(land))
    fk, scales = {'hull': (Rh, off)}, {}
    M = hull_m(Rh, off)
    wc = max(0.0, min(1.0, wing))
    k = max(HIDE[0], min(1.0, ext / 0.2))
    e = max(0.0, (ext - 0.15) / 0.85)
    for i, (s, sfx) in enumerate(SIDES):
        Rw = Rx(s * d(WUP * wing)) @ Rz(s * d(WBACK * wing))
        fk['wing' + sfx] = (Rw,)
        fk['tip' + sfx] = (Rx(s * d(8.0 * wing + flex)),)
        fk['flap' + sfx] = (Ry(d(10.0 * wing)),)
        fk['tail' + sfx] = (Ry(d(-8.0 * wing)),)
        fk['fin' + sfx] = (Rz(0.0),)
        fk['nozzle' + sfx] = (Ry(d(-14.0 * wing)),)
        # the torpedo draws back into its tube as the wings start to fold and is gone while they are folded
        fk['torp' + sfx] = rigid(wing_m(M, s, Rw) @ Matrix.Translation((-0.42 * min(1.0, wc / 0.3), 0, 0)), thead(s))
        scales['torp' + sfx] = HIDE if wc >= 0.3 else (1, 1, 1)
        fl = (1 - 0.94 * wc) if flame is None else flame
        scales['flame' + sfx] = (fl, fl, fl)             # uniform: a scalar would stretch it into a disc
        scales['lens.f' + sfx[1]] = lens
        scales['lens.s' + sfx[1]] = lens
        if ankles is not None:
            a = ankles[i]
        else:
            a = M @ side_v(HIP0, s) + side_v(FOLD.lerp(REACH, e), s)
            if a.z <= ANK:
                a = stance(s)
        leg_keys(fk, scales, M, s, sfx, a, k, droop[i])
    g = max(0.0, min(1.0, gun))
    G = M @ Matrix.Translation(GUN0) @ Ry(d(gpitch)) @ Matrix.Translation(-GUN0) @ Matrix.Translation((slide - 0.10 * (1 - g), 0, 0.12 * (1 - g)))
    fk['vgun'] = rigid(G, GUN0)
    kg = min(1.0, g / 0.3)
    scales['vgun'] = HIDE if g <= 0 else (kg, kg, kg)
    return fk, planted, scales

def assault_enter(f):
    """From flight: the craft flares nose up, the legs grow out from under the nacelles and reach down while the
    wings fold up and the engines die down; it touches down at 19, sinks into its knees, rebounds and settles; the
    gatling drops from the chin last."""
    ext = curve([(2, 0, 's'), (16, 1, 's')], f)
    land = curve([(5, 0, 's'), (19, 0.45, 'i'), (23, 1.5, 'o'), (29, 0.9, 's'), (33, 1, 's')], f)
    wing = curve([(4, 0, 's'), (21, 1.06, 's'), (26, 1, 's')], f)
    gun = curve([(22, 0, 's'), (31, 1, 'o')], f)
    pitch = curve([(0, 0, 's'), (8, -5, 's'), (19, -1, 's'), (23, NOSE + 2.5, 'o'), (30, NOSE - 0.5, 's'), (34, NOSE, 's')], f)
    return assault(wing, land, ext, gun, pitch=pitch)

def assault_idle(f):
    """Loop in the assault pose: the craft breathes on its legs, turns its nose a little and back, the gun sways."""
    w = 2 * pi * f / AIDLE
    return assault(1, 1 + 0.10 * (0.5 - 0.5 * cos(w)), 1, 1, pitch=NOSE + 0.5 * sin(w), yaw=2.5 * sin(w),
                   gpitch=1.5 * osc(w, 0.9), lens=1 + 0.15 * (0.5 - 0.5 * cos(2 * w)), flex=1.5 * osc(2 * w, 1.0))

def astep(phi, s):
    """Ankle point and toe droop of side s at walk phase phi: on the ground it slides back over ASTRIDE, then swings."""
    p = (phi + (0.0 if s > 0 else 0.5)) % 1.0
    if p < ADUTY:
        return stance(s, ASTRIDE / 2 - ASTRIDE * p / ADUTY), 0.0
    u = (p - ADUTY) / (1 - ADUTY)
    uu = u * u * (3 - 2 * u)
    return stance(s, -ASTRIDE / 2 + ASTRIDE * uu, ALIFT * sin(pi * u)), 14.0 * sin(2 * pi * u)

def assault_walk(f):
    """Two-legged walk in the assault pose: the hull dips after each footfall, leans over the standing leg and
    yaws against the stride; the folded wings and the gun bob behind."""
    phi = (f % AWALK) / AWALK
    w = 2 * pi * phi
    sway = cos(w - 0.6 * pi)                      # +1 while the left leg carries
    al, dl = astep(phi, 1)
    ar, dr_ = astep(phi, -1)
    return assault(1, 1 + (0.02 + 0.035 * cos(2 * w - 0.9)) / SQ, 1, 1, pitch=NOSE + 1.2 * sin(2 * w - 1.4), roll=1.6 * sway,
                   yaw=2.0 * sin(w + 0.3), off=(0, 0.045 * sway, 0), ankles=(al, ar), droop=(dl, dr_),
                   gpitch=1.5 * sin(2 * w - 2.2), flex=2.0 * sin(2 * w - 2.0))

ASHOTS = [(5.0 + 2 * i, 1 if i % 2 == 0 else -1) for i in range(6)]    # pose frame and side of each gatling shot

def attack_args(f):
    env = curve([(4, 0, 's'), (5, 1, 's'), (15, 1, 's'), (19, 0, 's')], f)
    lean = curve([(0, 0, 's'), (4, 1, 's'), (16, 1, 's'), (AATTACK, 0, 's')], f)
    rat = sin(2 * pi * f / 3.0)
    return dict(pitch=NOSE + 1.5 * lean - 1.8 * env + 0.5 * env * rat, off=(-0.035 * env + 0.012 * env * rat, 0, 0),
                roll=0.8 * env * sin(2 * pi * f / 4.0), slide=-0.05 * env * (0.5 + 0.5 * rat), gpitch=-1.0 * env,
                lens=1 + 0.8 * lean, flex=2.0 * env * rat), 1 + 0.25 * lean

def assault_attack(f):
    """Twin Gatling Cannons from the assault pose: the craft sinks and leans in, the lenses flare (0-4), the gun
    hammers out six shots (5-15), barrels alternating, rattling the hull back on its legs; settled at 24."""
    kw, land = attack_args(f)
    return assault(1, land, 1, 1, **kw)

def assault_leave(f):
    """From the assault pose: the gatling retracts, the craft crouches (6) and jumps off as the engines light, the
    legs fold away under the nacelles, the wings swing down and it settles at its flight height."""
    gun = curve([(0, 1, 's'), (8, 0, 's')], f)
    land = curve([(0, 1, 's'), (6, 1.5, 's'), (11, 0.3, 'i'), (16, -0.35, 'o'), (24, 0.08, 's'), (ALEAVE, 0, 's')], f)
    ext = curve([(10, 1, 's'), (21, 0, 's')], f)
    wing = curve([(6, 1, 's'), (22, -0.06, 's'), (27, 0, 's')], f)
    flame = curve([(3, 0.06, 's'), (10, 1.7, 's'), (20, 1.15, 's'), (ALEAVE, 1, 's')], f)
    pitch = curve([(0, NOSE, 's'), (6, NOSE + 2, 's'), (13, -5, 's'), (22, 1, 's'), (ALEAVE, 0, 's')], f)
    return assault(wing, land, ext, gun, pitch=pitch, flame=flame)

def gat_m(f):
    """World matrix of the gun at pose frame f of the assault attack (as assault() keys it)."""
    kw, land = attack_args(f)
    M = hull_m(Rz(0.0) @ Rx(d(kw['roll'])) @ Ry(d(kw['pitch'])), (kw['off'][0], 0, hz(land)))
    return M @ Matrix.Translation(GUN0) @ Ry(d(kw['gpitch'])) @ Matrix.Translation(-GUN0) @ Matrix.Translation((kw['slide'], 0, 0))

def gat_seg(t0, s, across, half, speed, flash=False):
    def seg(fr):
        G = gat_m(t0)
        m, dr_ = G @ side_v(GMUZ, s), (G.to_3x3() @ X).normalized()
        t = max(0.0, fr - (t0 + 1))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * ((0.3 + sin(pi * min(t * 1.1, 1.0))) if flash else 1.0)
        pnt = m + dr_ * (0.03 + speed * (min(t, 1.0) if flash else t))
        return pnt - a, pnt + a
    return seg

def gat_trails():
    out = []
    for t0, s in ASHOTS:
        out.append(dict(seg=gat_seg(t0, s, (0, 0, 1), 0.16, 0.30, True), window=(t0, t0 + 2.0), reach=1.0, sparks=0.05, fade=1.6,
                        color=(1.0, 0.85, 0.45), spark_size=1.0))
        out.append(dict(seg=gat_seg(t0, s, (0, 1, 0), 0.16, 0.30, True), window=(t0, t0 + 2.0), reach=1.0, sparks=0, fade=1.6, color=(1.0, 0.85, 0.45)))
        out.append(dict(seg=gat_seg(t0, s, (0, 0, 1), 0.022, 1.9), window=(t0 - 3, t0 + 5), reach=1.0, sparks=0, fade=2.2, color=(1.0, 0.92, 0.6)))
    return out

FRAME = ((-0.05, 0.0, 1.6), 3.2)   # the cameras look at the middle of the craft and show this width

UNIT = dict(
    slug='vector_interceptor',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/vector_interceptor_idle.png',
    describe='a twin-engine robotic fighter aircraft drone in yellow and blue armour: a dark armoured central spine with a blunt yellow and dark nose carrying two large round glowing cyan lamps, two heavy yellow and blue engine nacelles beside it with square louvred intakes in front and big round ribbed exhaust nozzles behind, broad long dark gunmetal wings with blue and yellow panels, hazard stripes and yellow winglet tips, two tall canted tail fins, two small tailplanes, and a dark round missile pod under each wing',
    paint_style='worn yellow and blue armour plates with chipped edges and rivets, dark grey gunmetal panels, yellow and black hazard stripes, glowing cyan lights.',
    materials=MATS,
    build=build,
    legs=[],
    frame=FRAME,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(armed(fly)), loop=True, travel=TRAVEL),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(armed(attack))),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(armed(idle)), loop=True),
           'AssaultModeEnter': dict(frames=AENTER, pose=assault_enter),
           'AssaultModeIdle': dict(frames=AIDLE, pose=assault_idle, loop=True),
           'AssaultModeWalk': dict(frames=AWALK, pose=assault_walk, loop=True, travel=ASTRIDE / ADUTY),
           'AssaultModeAttack': dict(frames=AATTACK, pose=assault_attack),
           'AssaultModeLeave': dict(frames=ALEAVE, pose=assault_leave)},
    fx=[dict(clip='Attack', color=FXC, trails=trails()),
        dict(clip='AssaultModeAttack', color=(1.0, 0.8, 0.35), trails=gat_trails())],
)
run(UNIT, __file__)
