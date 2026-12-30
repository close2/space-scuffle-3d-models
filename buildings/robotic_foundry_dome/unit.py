"""Robotic Foundry Dome (cosmic_enclave robotics facility, footprint 3 x 3 cells = 3 x 3 m): a squat silver hall under a
low barrel roof with a shallow dome and a trident hub; on both flanks three heavy quarter-arch buttresses with diamond
gems, and between them two open bays with a work platform, rollers and a robot arm on a toothed pedestal; pillars with
violet crystals stand on the ledge above the buttresses; the front (+X) has a double barrel-vaulted porch with a rune
band and a slatted arch under the roof's end, the back a quarter-barrel vault that runs down to the ground.
Run: ../../kit/unit.sh buildings/robotic_foundry_dome stills clip=Idle clip=Construct

No weapon, so no fx_muzzle. Glow materials are constant, so lights switch on by growing out of the part they sit in.
Idle: the four arms work (swivel, reach, grip), the trident turns a third of a turn, pulses run round the crystals and
gems, the portholes breathe. Construct (as the artwork: the ground storey first, the roof last): the hall rises from its
pad, the buttresses grow out of it, bays and porch push out, the arms unfold, then the back vault, the roof and the dome
swell, ribs and hub follow, and the crystals, gems and lamps light."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
from math import hypot, acos, floor

# ------------------------------------------------------------------ colours and materials
SILVER = L(0.66, 0.67, 0.72); SILVER_L = L(0.86, 0.86, 0.88); SILVER_D = L(0.42, 0.43, 0.52); DARK = L(0.13, 0.11, 0.19)
TRIM = L(0.36, 0.30, 0.47); TRIM_L = L(0.50, 0.43, 0.62); TRIM_D = L(0.24, 0.19, 0.34)       # the dark violet-grey bands
STEEL = L(0.52, 0.52, 0.56); STEEL_L = L(0.72, 0.72, 0.75); STEEL_D = L(0.30, 0.30, 0.35)   # the arms
PUR = L(0.52, 0.28, 0.78); PUR_L = L(0.74, 0.50, 0.95); PUR_D = L(0.30, 0.15, 0.52)
CR_DEEP = L(0.34, 0.18, 0.76); CR_MID = L(0.62, 0.26, 0.90); CR_BRIGHT = L(0.86, 0.62, 1.0); CR_CORE = L(1.0, 0.72, 0.98)
GEM_D = L(0.46, 0.16, 0.80); GEM_L = L(0.90, 0.62, 1.0)
PLATE, CRYSTAL, GEM, HOT, INLAY = range(5)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.45),
    dict(name='Crystal', emit=0.32, rough=0.22, paint=False),                    # tones from vertex colours
    dict(name='Gem', emit=0.8, rough=0.25, paint=False),                         # gems, lenses, pointed lights
    dict(name='Hot', color=L(0.93, 0.74, 1.0), emit=1.1, rough=0.3),             # the door's glowing lines
    dict(name='Inlay', emit=0.24, rough=0.3, coat=0.4, paint=False),             # violet enamel strips and runes
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180
LIGHT = (V((cos(-150 * D), sin(-150 * D), 0)) * 0.8 + Z * 0.6).normalized()     # the artwork's light: from the viewer's upper left

def uni(s): return (s, s, s)

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
YB = 0.95                          # the hall's half width; the buttresses fill the rest of the footprint
XF, XR = 1.10, -1.00               # the hall's front and back walls
ZL, ZT = 0.80, 0.86                # under and on top of the ledge
HB, DB = 0.80, 0.512               # a buttress: height at the wall, reach
BUTT = [(-0.85, 0.34), (0.10, 0.34), (1.00, 0.34)]     # (centre x, width)
BAYS = [(-0.68, -0.07), (0.27, 0.83)]
PILX = [-0.85, 0.10, 1.03]
HBAR = 0.20                        # rise of the barrel roof
RDM, ZDB, HDM, EXP = 0.80, 0.93, 0.36, 0.8           # the dome: d = RDM cos(u)^EXP, z = ZDB + HDM sin u
HR, DR = 1.00, 0.455               # the back vault: height at the wall, reach
KB = 9                             # segments of a buttress arc

def zbar(y):
    """Height of the barrel roof at y."""
    return ZT + HBAR * cos(pi / 2 * min(1.0, abs(y) / YB)) ** 0.85

def dome_u(d):
    return acos(min(1.0, d / RDM) ** (1 / EXP))

def dsurf(a, d, off=0.0):
    """Point on the dome at angle a and distance d from the axis, moved off along the outward normal, and that normal."""
    u = dome_u(d)
    nr, nz = HDM * cos(u), RDM * EXP * cos(u) ** (EXP - 1) * sin(u)
    k = hypot(nr, nz)
    n = V((cos(a), sin(a), 0)) * (nr / k) + Z * (nz / k)
    return P(d, a, ZDB + HDM * sin(u)) + n * off, n

def barc(x, j, off=0.0):
    """Point j of KB on a buttress's arc at x (on the +Y flank), moved off along the outward normal, and that normal."""
    a = pi / 2 * j / KB
    n = V((0, sin(a), cos(a)))
    return V((x, YB + DB * sin(a), HB * cos(a))) + n * off, n

def rarc(y, a, off=0.0):
    """Point at angle a (0 top, pi/2 ground) on the back vault at y, moved off along the outward normal, and the normal."""
    n = V((-sin(a), 0, cos(a)))
    return V((XR - DR * sin(a), y, HR * cos(a))) + n * off, n

# ------------------------------------------------------------------ bones
ARMS = [(i, s) for s in (1, -1) for i in range(2)]             # (bay, flank); arm k = bay + 2 * (flank < 0)
PHI = 24 * D                                                   # the arms reach along +X, turned this far toward the wall

def arm_pts(i, s=1):
    """Pedestal foot, shoulder, elbow, wrist of the arm in bay i (on flank s), the reach direction and the joint axis."""
    x0 = BAYS[i][0]
    h = V((cos(PHI), -sin(PHI) * s, 0))
    f = V((x0 + 0.16, 1.345 * s, 0.06))
    S = f + Z * 0.25
    E = S + h * 0.12 + Z * 0.43
    W = E + h * 0.30 - Z * 0.11
    return f, S, E, W, h, h.cross(Z)

bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('hall', (0, 0, 0.02), (0, 0, 0.22), 'root')
for i, (xc, _) in enumerate(BUTT):
    bone('butt%d' % i, (xc, 0, 0.04), (xc, 0, 0.24), 'root')
    for s in (1, -1):
        p, n = barc(xc, 3)
        bone('g%d' % (i + 3 * (s < 0)), p - n * 0.04, p + n * 0.06, 'butt%d' % i, s)
        bone('c%d' % (i + 3 * (s < 0)), (PILX[i], 0.93, 0.93), (PILX[i], 0.93, 1.03), 'hall', s)
bone('bays', (0, 0, 0.03), (0, 0, 0.23), 'hall')
for k, (i, s) in enumerate(ARMS):
    f, S, E, W, h, j = arm_pts(i, s)
    bone('a%d_base' % k, f, f + Z * 0.1, 'root')
    bone('a%d_up' % k, S, E, 'a%d_base' % k)
    bone('a%d_fore' % k, E, W, 'a%d_up' % k)
    bone('a%d_claw' % k, W, W - Z * 0.1, 'a%d_fore' % k)
bone('porch', (0.95, 0, 0.2), (1.05, 0, 0.2), 'hall')
bone('pgem', (1.27, 0, 0.76), (1.34, 0, 0.83), 'porch')
bone('doorglow', (1.40, 0, 0.3), (1.50, 0, 0.3), 'porch')
for s in (1, -1):
    bone('lens%d' % (s < 0), (1.12, 1.17, 0.30), (1.22, 1.17, 0.30), 'butt2', s)
bone('rear', (XR + 0.1, 0, 0.3), (XR, 0, 0.3), 'hall')
bone('c6', (XR - 0.10, 0, 1.0), (XR - 0.10, 0, 1.1), 'rear')
bone('roof', (0, 0, ZL - 0.02), (0, 0, ZL + 0.18), 'hall')
bone('kgem', (1.08, 0, 1.06), (1.18, 0, 1.06), 'roof')
bone('dome', (0, 0, ZT), (0, 0, ZT + 0.2), 'roof')
bone('ribs', (0, 0, 0.95), (0, 0, 1.15), 'dome')
bone('hub', (0, 0, 1.18), (0, 0, 1.38), 'dome')
bone('tri', (0, 0, 1.30), (0, 0, 1.50), 'hub')
bone('ant', (-0.52, -0.60, 0.90), (-0.52, -0.60, 1.10), 'roof')

# ------------------------------------------------------------------ helpers
def flat(b):
    """Makes the faces of the last part flat-shaded."""
    for f in b.charts[-1][2]:
        f.smooth = False

def poly(b, pts, cols, bone_, mat=PLATE):
    """A flat-shaded polygon with its own vertices and a colour per corner (one colour, a list, or fn(position))."""
    pts = [V(p) for p in pts]
    if callable(cols):
        cols = [cols(p) for p in pts]
    elif not isinstance(cols, list):
        cols = [cols] * len(pts)
    u = (pts[1] - pts[0]).normalized()
    n = u.cross(pts[2] - pts[0]).normalized()
    v = n.cross(u)
    uv = [((p - pts[0]).dot(u), (p - pts[0]).dot(v)) for p in pts]
    u0, v0 = min(x for x, _ in uv), min(y for _, y in uv)
    uv = [(x - u0, y - v0) for x, y in uv]
    b.charts.append([max(x for x, _ in uv) + 1e-3, max(y for _, y in uv) + 1e-3, []])
    b.face([b.vert(p, c, bone_, 0.0) for p, c in zip(pts, cols)], uv, mat, uv)
    flat(b)

def loft(b, rings, color, bone_, mat=0, closed=True, smooth=True):
    """Quads between successive rings of points (all rings equally long; closed: each ring is a loop).
    color is a linear RGB tuple or fn(ring index, point index, position)."""
    rings = [[V(p) for p in r] for r in rings]
    m, n = len(rings), len(rings[0])
    cf = color if callable(color) else (lambda i, j, co: color)
    cols = n if closed else n - 1
    us, vs = [0.0], [0.0]
    for j in range(cols):
        us.append(us[-1] + max((r[(j + 1) % n] - r[j]).length for r in rings))
    for i in range(m - 1):
        vs.append(vs[-1] + max((rings[i + 1][j] - rings[i][j]).length for j in range(n)))
    b.charts.append([us[-1] + 1e-4, vs[-1] + 1e-4, []])
    vt = [[b.vert(p, cf(i, j, p), bone_, i / (m - 1)) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(cols):
            j1 = (j + 1) % n
            uv = ((us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1]))
            b.face((vt[i][j], vt[i][j1], vt[i + 1][j1], vt[i + 1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = smooth

def gem(b, p, n, up, a, c, frame_bone, gem_bone, frame=TRIM):
    """A glowing diamond-shaped gem, a across and c along `up` (half sizes), in a raised dark setting on a surface
    through p with normal n."""
    p, n = V(p), V(n).normalized()
    b.tube([p - n * 0.03, p + n * 0.014, p + n * 0.024], [(a * 1.42, c * 1.32), (a * 1.42, c * 1.32), (a * 1.15, c * 1.15)], frame_bone,
           lambda t, th, co: mix(frame, TRIM_D, 0.6 * t), n=4, up=up, caps=(False, True), capk=0.02)
    flat(b)
    b.tube([p + n * 0.016, p + n * 0.04, p + n * 0.066], [(a, c), (a, c), (a * 0.4, c * 0.4)], gem_bone,
           lambda t, th, co: mix(GEM_D, GEM_L, ss(0.3, 1.0, t) * (0.75 + 0.25 * sin(th + 0.6))), n=4, up=up, mat=GEM, caps=(False, True), capk=0.02)
    flat(b)

def shard(b, base, h, r, bone_, seed, n=6):
    """A crystal standing on its point's twin: a narrow foot, a girdle at 0.4 h and a point; shadow facets blue-violet,
    lit facets pale lilac, a bright core low down."""
    base = V(base)
    rot = hsh(seed, 1) * 60
    def ring(rr, z, jit):
        return [base + Z * (z + jit * h * (hsh(seed, i, 4) - 0.5)) + P(rr * (0.9 + 0.2 * hsh(seed, i, 3)), (rot + i * 360 / n) * D, 0) for i in range(n)]
    r0, r1 = ring(r * 0.42, -0.02, 0.0), ring(r, 0.40 * h, 0.08)
    tip = base + Z * h
    faces = [(r0[i], r0[(i + 1) % n], r1[(i + 1) % n], r1[i]) for i in range(n)] + [(r1[i], r1[(i + 1) % n], tip) for i in range(n)]
    for f, pts in enumerate(faces):
        c = sum(pts, V((0, 0, 0))) / len(pts)
        nr = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
        if nr.dot(c - V((base.x, base.y, c.z))) < 0:
            nr = -nr
        k = 0.42 + 0.62 * nr.dot(LIGHT) + 0.25 * (hsh(seed, f, 7) - 0.5)
        def tone(p):
            t = (p.z - base.z) / h
            kk = max(0.0, min(1.0, k + 0.2 * (t - 0.5)))
            col = mix(mix(CR_DEEP, CR_MID, kk / 0.5), CR_BRIGHT, (kk - 0.5) / 0.5)
            return mix(col, CR_CORE, 0.5 * ss(0.25, 0.0, abs(t - 0.36)) * ss(0.2, 0.7, kk))
        poly(b, pts, tone, bone_, CRYSTAL)

def arch(w, zt, z0, k=10):
    """An arch in (y, z): up the side at +w from z0, a half circle to the top at zt, down the side at -w."""
    zs = zt - w
    return [(w, z0)] + [(w * cos(pi * i / k), zs + w * sin(pi * i / k)) for i in range(k + 1)] + [(-w, z0)]

def arch_tube(b, org, across, w, zt, z0, radii, bone_, color, up, mat=0, e=5, n=8, k=10):
    """A bar bent along an arch that stands at org in the plane of `across` and Z; `up` is the plane's normal."""
    b.tube([V(org) + V(across) * y + Z * z for y, z in arch(w, zt, z0, k)], [radii] * (k + 3), bone_, color, n=n, up=up, e=e, mat=mat, capk=0.05)

def inlay(c0=PUR, c1=PUR_L):
    """Violet enamel: brighter along the middle of the strip."""
    return lambda t, th, co: mix(mix(c0, PUR_D, 0.5 * hsh(round(t * 9), 3)), c1, ss(0.3, 1.0, sin(th)) * 0.8)

def trim(t, th, co):
    """The dark violet-grey of the bands: lighter on top, darker below."""
    return mix(mix(TRIM, TRIM_D, ss(0.0, -0.9, sin(th))), TRIM_L, 0.7 * ss(0.5, 1.0, sin(th)))

def silver(t, th, co):
    return mix(mix(SILVER, SILVER_D, 0.6 * ss(0.0, -0.9, sin(th))), SILVER_L, 0.6 * ss(0.5, 1.0, sin(th)))

def steel(t, th, co):
    return mix(mix(STEEL, STEEL_D, 0.7 * ss(0.1, -0.9, sin(th))), STEEL_L, 0.7 * ss(0.4, 1.0, sin(th)))

def bar(b, p0, p1, a, c, bone_, color, up, n=8, e=8, mat=0):
    """A crisp rectangular bar."""
    box(b, p0, p1, a, c, bone_, color, up, e=e, n=n, mat=mat, bev=0.12)

def louvres(b, c, u, v, n, hu, hv, cnt, bone_):
    """A louvred panel centred at c in the plane (u, v) with normal n: a frame, a dark back and cnt slats along u."""
    c, u, v, n = V(c), V(u), V(v), V(n)
    bar(b, c - u * hu, c + u * hu, hv, 0.022, bone_, lambda t, th, co: mix(SILVER_D, SILVER, ss(0.6, 1.0, abs(cos(th)))), n)
    poly(b, [c + n * 0.024 + u * x * (hu - 0.03) + v * y * (hv - 0.025) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))], DARK, bone_)
    for q in range(cnt):
        z = (hv - 0.03) * (2 * (q + 0.5) / cnt - 1)
        bar(b, c + n * 0.026 + v * z - u * (hu - 0.035), c + n * 0.026 + v * z + u * (hu - 0.035), 0.012, 0.012, bone_, SILVER_D, n, n=4, e=2)

# ------------------------------------------------------------------ model
def build_hall(b):
    """The pad, the walls, the ledge and the front wall's round vents."""
    bar(b, (XR - 0.02, 0, 0.02), (XF + 0.02, 0, 0.02), YB + 0.02, 0.02, 'root', lambda t, th, co: mix(TRIM_D, TRIM, ss(0.3, 1.0, sin(th))), Z)
    def wall(p):
        return mix(mix(SILVER_D, SILVER, ss(0.0, 0.35, p.z)), SILVER_L, 0.5 * ss(0.45, 0.8, p.z))
    for s in (1, -1):
        b.side = s
        for x0, x1 in zip((XR, -0.4, 0.3), (-0.4, 0.3, XF)):
            poly(b, [(x0, YB, 0.03), (x1, YB, 0.03), (x1, YB, ZL), (x0, YB, ZL)], wall, 'hall')
        bar(b, (XR, YB + 0.012, 0.83), (XF + 0.03, YB + 0.012, 0.83), 0.045, 0.034, 'hall', trim, Z)
        cyl(b, (XF - 0.01, 0.815, 0.68), (XF + 0.022, 0.815, 0.68), 0.062, 'hall', lambda t, th, co: mix(SILVER, SILVER_D, t), Z, n=10)
        cyl(b, (XF + 0.02, 0.815, 0.68), (XF + 0.03, 0.815, 0.68), 0.04, 'hall', DARK, Z, n=8)
    b.side = 1
    for y0, y1 in zip((-YB, -0.3, 0.3), (-0.3, 0.3, YB)):
        poly(b, [(XF, y0, 0.03), (XF, y1, 0.03), (XF, y1, ZL), (XF, y0, ZL)], wall, 'hall')
    poly(b, [(XR, -YB, 0.03), (XR, YB, 0.03), (XR, YB, ZL), (XR, -YB, ZL)], SILVER_D, 'hall')
    poly(b, [(XR, -YB, ZL), (XF, -YB, ZL), (XF, YB, ZL), (XR, YB, ZL)], TRIM_D, 'hall')      # seen only until the roof closes it
    bar(b, (XF + 0.012, -YB - 0.03, 0.83), (XF + 0.012, YB + 0.03, 0.83), 0.045, 0.034, 'hall', trim, Z)

def buttress(b, i, xc, w):
    """A heavy quarter-arch slab from the wall's top to the footprint's edge, with dark rims, a diamond gem on its
    curved back and two pointed lights at its foot (built on the +Y flank)."""
    bn = 'butt%d' % i
    xs = [xc - w / 2, xc - w / 2 + 0.065, xc + w / 2 - 0.065, xc + w / 2]
    def back(q, j, co):
        c = mix(SILVER_L, SILVER, 0.5 * hsh(i, q // 3, 2) + 0.4 * ss(0.5, 0.0, co.z))
        return mix(c, TRIM, 1.0 if j in (0, 3) else 0.0)
    loft(b, [[barc(x, q)[0] for x in xs] for q in range(KB + 1)], back, bn, closed=False)
    for x, sg in ((xs[0], -1), (xs[-1], 1)):
        pts = [barc(x, q)[0] for q in range(KB + 1)] + [V((x, YB, 0.0))]
        poly(b, pts, lambda p: mix(mix(SILVER, SILVER_L, ss(0.1, 0.6, p.z)), SILVER_D, 0.6 * ss(YB + 0.25, YB, p.y) * ss(0.5, 0.0, p.z)), bn)
        # the dark rim along the arc's edge, proud of both the back and the side
        b.tube([barc(x - sg * 0.022, min(q, KB - 0.35), 0.004)[0] for q in range(KB + 1)], [(0.036, 0.03)] * (KB + 1), bn, trim, n=8, up=(0, 0.7, 0.7), e=5, capk=0.1)
    bar(b, (xs[0] - 0.015, 1.445, 0.045), (xs[-1] + 0.015, 1.445, 0.045), 0.05, 0.045, bn, trim, Z)          # the foot block
    p, n = barc(xc, 3)
    gem(b, p, n, V((0, n.z, -n.y)), 0.062, 0.105, bn, 'g%d' % (i + 3 * (b.side < 0)))
    for dx in (-0.075, 0.075):                              # the pointed lights at the foot
        k = [barc(xc + dx + ox, q, 0.006)[0] for q, ox in ((6.3, 0), (7.6, 0.036), (8.75, 0), (7.6, -0.036))]
        poly(b, k, [GEM_L, PUR, GEM_D, PUR], bn, GEM)
        k = [barc(xc + dx + ox * 1.5, q, 0.003)[0] for q, ox in ((6.05, 0), (7.6, 0.036), (8.95, 0), (7.6, -0.036))]
        poly(b, k, TRIM_D, bn)

def porthole(b):
    """The round lamp on the front face of the front buttress, with violet strips radiating from it (on the +Y flank)."""
    x, bn = BUTT[2][0] + BUTT[2][1] / 2, 'butt2'
    c = V((x, 1.17, 0.30))
    cyl(b, c - X * 0.02, c + X * 0.035, 0.125, bn, lambda t, th, co: mix(TRIM, TRIM_D, t), Z, n=14)
    cyl(b, c + X * 0.03, c + X * 0.055, 0.09, bn, lambda t, th, co: mix(SILVER_D, SILVER_L, t), Z, n=12)
    b.blob(c + X * 0.05, X * 0.02, 0.058, 0.058, 'lens%d' % (b.side < 0),
           lambda t, th, co: mix(GEM_D, CR_CORE, ss(0.058, 0.0, hypot(co.y - c.y, co.z - c.z))), up=Z, n=10, k=5, mat=GEM)
    for pts in ([(1.17, 0.44), (1.17, 0.66)], [(1.03, 0.30), (0.965, 0.30)], [(1.31, 0.30), (1.44, 0.30)], [(1.27, 0.40), (1.35, 0.47)]):
        b.tube([(x + 0.004, y, z) for y, z in pts], [0.011] * 2, bn, inlay(), n=4, up=X, mat=INLAY)
    louvres(b, (x, 1.06, 0.60), Z, Y, X, 0.07, 0.045, 3, bn)
    for z, ln in ((0.63, 0.085), (0.21, 0.075)):            # pointed lights on the corner pillar's front
        xp = PILX[2] + 0.094
        poly(b, [(xp, 0.93, z + ln), (xp, 0.93 + 0.03, z), (xp, 0.93, z - ln), (xp, 0.93 - 0.03, z)], [GEM_L, PUR, GEM_D, PUR], 'hall', GEM)

def bay(b, i, x0, x1):
    """An open bay between two buttresses: a dark floor slab, rollers, a work platform, a louvred panel on the wall
    and an arched roof vent above it (built on the +Y flank)."""
    xm = (x0 + x1) / 2
    bar(b, (x0, 1.21, 0.03), (x1, 1.21, 0.03), 0.265, 0.03, 'bays', lambda t, th, co: mix(TRIM_D, TRIM, ss(0.3, 1.0, sin(th))), Z)
    poly(b, [(x0, YB + 0.004, 0.06), (x1, YB + 0.004, 0.06), (x1, YB + 0.004, 0.27), (x0, YB + 0.004, 0.27)], DARK, 'bays')
    for y in (1.03, 1.17):
        cyl(b, (x0, y, 0.145), (x1, y, 0.145), 0.066, 'bays', lambda t, th, co: mix(DARK, TRIM, 0.6 * ss(0.3, 1.0, sin(th + 0.6))), Z, n=10, rings=3)
    for q in range(3):                                       # small lights on the slab's edge
        x = x0 + 0.34 + 0.055 * q
        poly(b, [(x, 1.477, 0.018), (x + 0.03, 1.477, 0.018), (x + 0.03, 1.477, 0.045), (x, 1.477, 0.045)], [PUR, PUR, GEM_L, GEM_L], 'bays', GEM)
    bar(b, (x0, 1.115, 0.305), (x1, 1.115, 0.305), 0.165, 0.04, 'bays',
        lambda t, th, co: mix(mix(TRIM, SILVER_D, 0.4), SILVER_L, ss(0.55, 0.95, sin(th))), Z)
    louvres(b, (xm, YB + 0.012, 0.58), X, Z, Y, 0.21, 0.095, 4, 'hall')
    # the roof vent: a hood on the ledge
    def ring(y, w=0.13, zt=1.03):
        return [(xm + u, y, z) for u, z in arch(w, zt, ZT - 0.01, 8)]
    loft(b, [ring(YB + 0.03), ring(0.50)], lambda q, j, co: mix(TRIM, TRIM_L, ss(0.9, 1.03, co.z)), 'roof', closed=False)
    face = [V(p) for p in ring(YB + 0.03)]
    poly(b, face, TRIM_D, 'roof')
    poly(b, [V((xm + u, YB + 0.034, z)) for u, z in arch(0.095, 0.995, ZT + 0.005, 8)], DARK, 'roof')
    for z in (0.895, 0.93, 0.965):
        hw = 0.09 if z < 0.91 else 0.085 if z < 0.95 else 0.06
        bar(b, (xm - hw, YB + 0.04, z), (xm + hw, YB + 0.04, z), 0.01, 0.01, 'roof', SILVER_D, Y, n=4, e=2)

def arm(b, k, i):
    """A robot arm on a toothed pedestal: turret, shoulder, upper arm, elbow, forearm, wrist and a two-finger claw."""
    f, S, E, W, h, j = arm_pts(i)
    base, up, fore, claw = ['a%d_%s' % (k, n) for n in ('base', 'up', 'fore', 'claw')]
    b.tube([f, f + Z * 0.05, f + Z * 0.115, f + Z * 0.14], [0.128, 0.128, 0.088, 0.08], base, steel, n=16, up=h,
           mod=lambda t, th: 1 + (0.12 if cos(4 * th) > 0 and t < 0.5 else 0.0), capk=0.05)
    cyl(b, f + Z * 0.135, f + Z * 0.215, 0.072, base, steel, h, n=10)
    b.tube([f + Z * 0.17 - j * 0.07, S - j * 0.07], [(0.034, 0.06)] * 2, base, steel, n=6, up=h, e=4)     # the shoulder's yoke
    b.tube([f + Z * 0.17 + j * 0.07, S + j * 0.07], [(0.034, 0.06)] * 2, base, steel, n=6, up=h, e=4)
    cyl(b, S - j * 0.06, S + j * 0.06, 0.078, up, steel, Z, n=12)
    bar(b, S, E, 0.046, 0.058, up, steel, h)
    bar(b, S.lerp(E, 0.25) + j * 0.003, S.lerp(E, 0.75) + j * 0.003, 0.046, 0.026, up, STEEL_D, h, n=4)       # the arm's dark slot
    cyl(b, E - j * 0.06, E + j * 0.06, 0.07, fore, steel, Z, n=12)
    cyl(b, E - j * 0.066, E + j * 0.066, 0.03, fore, STEEL_D, Z, n=6)
    bar(b, E, W, 0.036, 0.045, fore, steel, Z)
    cyl(b, W - j * 0.05, W + j * 0.05, 0.052, claw, steel, Z, n=10)
    bar(b, W - Z * 0.02, W - Z * 0.09, 0.042, 0.032, claw, steel, h)
    for sg in (1, -1):
        b.tube([W - Z * 0.075 + h * sg * 0.028, W - Z * 0.13 + h * sg * 0.062, W - Z * 0.19 + h * sg * 0.022], [(0.015, 0.02), (0.015, 0.018), (0.01, 0.006)],
               claw, lambda t, th, co: mix(STEEL, PUR_D, 0.7 * ss(0.6, 1.0, t)), n=4, up=h, capk=1.0)

def build_flanks(b):
    for s in (1, -1):
        b.side = s
        for i, (xc, w) in enumerate(BUTT):
            buttress(b, i, xc, w)
            # the pillar on the ledge above it, its cap and its crystal
            x, cn = PILX[i], 'c%d' % (i + 3 * (s < 0))
            bar(b, (x, 0.93, 0.03), (x, 0.93, 0.90), 0.09, 0.09, 'hall', silver, X)
            bar(b, (x, 0.93, 0.885), (x, 0.93, 0.955), 0.122, 0.122, 'hall', trim, X)
            b.tube([(x, 0.93, 0.95), (x, 0.93, 0.975), (x, 0.93, 0.995)], [0.075, 0.06, 0.045], 'hall', silver, n=8, up=X, caps=(False, True), capk=0.1)
            shard(b, (x, 0.93, 0.985), 0.30, 0.074, cn, 10 + i + 3 * (s < 0))
        porthole(b)
        for i, (x0, x1) in enumerate(BAYS):
            bay(b, i, x0, x1)
            arm(b, i + 2 * (s < 0), i)
    b.side = 1

def build_roof(b):
    """The barrel roof, its slatted front arch with the keystone gem, and the two mast aerials."""
    NQ = 16
    ys = [-YB + 2 * YB * q / NQ for q in range(NQ + 1)]
    xs = [XR, -0.55, 0.0, 0.55, XF - 0.045]
    def plates(i, q, co):
        return mix(mix(SILVER, SILVER_L, 0.3 + 0.7 * hsh(i, q // 3, 4)), SILVER_D, 0.5 * ss(0.5, 0.95, abs(co.y) / YB))
    loft(b, [[(x, y, zbar(y)) for y in ys] for x in xs], plates, 'roof', closed=False)
    front = [V((xs[-1], y, zbar(y))) for y in ys]
    poly(b, front, DARK, 'roof')
    poly(b, [V((XR, y, zbar(y))) for y in ys], SILVER_D, 'roof')
    # the arch frame and the beam under it
    pts = [V((XF + 0.005, y, zbar(y) - 0.012)) for y in ys]
    b.tube(pts, [(0.05, 0.05)] * len(pts), 'roof', trim, n=8, up=X, e=5, capk=0.05)
    for q in range(-4, 5):                                   # slats fanning out under the arch
        if q == 0:
            continue
        y = 0.19 * q + 0.03 * (1 if q > 0 else -1)
        top = V((XF - 0.01, y, zbar(y) - 0.04))
        bar(b, (XF - 0.01, y * 0.86, ZT - 0.01), top, 0.02, 0.026, 'roof', silver, X, n=6, e=4)
    gem(b, (XF + 0.055, 0, 1.045), X, Z, 0.085, 0.125, 'roof', 'kgem')
    # the pointed tongues on the roof's spine: over the front arch, and at the back over the vault
    def tongue(t, th, co):
        return mix(mix(TRIM, TRIM_D, ss(0.2, -0.8, sin(th))), TRIM_L, 0.8 * ss(0.6, 1.0, sin(th)))
    b.tube([(XF + 0.05, 0, 1.085), (1.0, 0, 1.12), (0.86, 0, 1.165), (0.70, 0, 1.235)], [(0.16, 0.05), (0.15, 0.055), (0.10, 0.045), (0.012, 0.01)],
           'roof', tongue, n=10, up=Z, e=3, k=7, capk=0.3)
    zr = zbar(0.42)
    b.tube([(-0.66, -0.42, zr + 0.01), (-0.86, -0.42, zr + 0.045), (-1.04, -0.42, zr + 0.10), (-1.24, -0.42, zr + 0.20)],
           [(0.15, 0.05), (0.14, 0.055), (0.10, 0.045), (0.012, 0.01)], 'roof', tongue, n=10, up=Z, e=3, k=7, capk=0.3)
    # the aerials (on the -Y side only, as in the artwork)
    c = V((-0.52, -0.60, zbar(0.60) - 0.02))
    b.tube([c, c + Z * 0.05, c + Z * 0.17, c + Z * 0.19], [0.115, 0.11, 0.07, 0.055], 'ant', silver, n=12, up=X, capk=0.1)
    for dx, hgt in ((-0.025, 0.56), (0.035, 0.36)):
        p = c + X * dx + Z * 0.17
        b.tube([p, p + Z * 0.06, p + Z * 0.07, p + Z * hgt * 0.8, p + Z * (hgt * 0.8 + 0.01), p + Z * hgt],
               [0.022, 0.022, 0.011, 0.011, 0.016, 0.016], 'ant', lambda t, th, co: mix(STEEL, STEEL_L, ss(0.7, 1.0, t)), n=6, up=X, capk=0.3)

def build_dome(b):
    """The shallow dome with its collar, the violet ring high on it, the hub with the trident, and the four ribs."""
    NA, NU = 40, 8
    u1 = dome_u(0.10)
    def shell(i, j, co):
        d = hypot(co.x, co.y)
        s = floor((atan2(co.y, co.x) + pi / 4) / (pi / 2))
        ring = 0 if d < 0.52 else 1
        c = mix(SILVER, SILVER_L, 0.35 + 0.65 * hsh(s, ring, floor(j / 5), 5))
        return mix(c, SILVER_D, 0.45 * ss(0.55, 0.8, d))
    rings = [[dsurf(2 * pi * j / NA, RDM * cos(u1 * i / (NU - 1)) ** EXP)[0] for j in range(NA)] for i in range(NU)]
    loft(b, rings, shell, 'dome')
    lathe(b, [(RDM - 0.03, ZT), (RDM + 0.035, ZT), (RDM + 0.035, ZDB + 0.035), (RDM + 0.01, ZDB + 0.06), (RDM - 0.03, ZDB + 0.06)], 'dome',
          lambda t, th, co: mix(TRIM_D, TRIM_L, ss(ZDB - 0.03, ZDB + 0.06, co.z)), n=NA)
    prof = [dsurf(0, d, off)[0] for d, off in ((0.60, -0.02), (0.60, 0.014), (0.585, 0.026), (0.515, 0.026), (0.50, 0.014), (0.50, -0.02))]
    lathe(b, [(p.x, p.z) for p in prof], 'dome', lambda t, th, co: mix(TRIM, TRIM_L, 0.5 + 0.5 * sin(3 * th)), n=NA)
    prof = [dsurf(0, d, off)[0] for d, off in ((0.57, 0.02), (0.57, 0.034), (0.53, 0.034), (0.53, 0.02))]
    lathe(b, [(p.x, p.z) for p in prof], 'dome', lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(5 * th + 1)), n=NA, mat=INLAY)
    # the hub
    zh = ZDB + HDM
    lathe(b, [(0.012, zh - 0.06), (0.25, zh - 0.06), (0.25, zh - 0.015), (0.17, zh + 0.03), (0.12, zh + 0.075), (0.085, zh + 0.085), (0.012, zh + 0.085)], 'hub',
          lambda t, th, co: mix(mix(TRIM, SILVER, ss(0.24, 0.17, hypot(co.x, co.y))), SILVER_L, ss(zh + 0.02, zh + 0.085, co.z)), n=20)
    lathe(b, [(0.19, zh - 0.02), (0.225, zh - 0.02), (0.225, zh + 0.005), (0.19, zh + 0.02)], 'hub', inlay(), n=20, mat=INLAY)
    zt = zh + 0.08
    b.tube([(0, 0, zt), (0, 0, zt + 0.07), (0, 0, zt + 0.09), (0, 0, zt + 0.40)], [0.05, 0.045, 0.026, 0.006], 'tri', steel, n=8, up=X, capk=0.5)
    for q in range(3):
        a = (90 + 120 * q) * D
        b.tube([P(0.03, a, zt + 0.02), P(0.105, a, zt + 0.075), P(0.115, a, zt + 0.16), P(0.10, a, zt + 0.265)], [(0.022, 0.026), (0.022, 0.026), (0.02, 0.022), (0.006, 0.006)],
               'tri', steel, n=6, up=P(1, a, 0), k=7, e=3, capk=0.5)
    # the ribs: along the spine to the front arch and to the back vault, and across to the middle pillars
    def rib(pts, st):
        b.tube(pts, [(0.078, 0.04)] * len(pts), 'ribs', trim, n=8, up=Z, e=4, k=14, capk=0.2)
        b.tube([p + Z * 0.036 for p in st], [(0.006, 0.006)] + [(0.03, 0.012)] * (len(st) - 2) + [(0.006, 0.006)], 'ribs', inlay(PUR_L, GEM_L), n=6, up=Z, mat=INLAY, capk=0.5)
    ds = (0.22, 0.34, 0.46, 0.58, 0.70)
    rib([dsurf(0, d, 0.012)[0] for d in ds] + [V((0.84, 0, 1.068)), V((1.0, 0, 1.068))], [dsurf(0, d, 0.012)[0] for d in (0.27, 0.32, 0.42, 0.47)])
    rib([dsurf(pi, d, 0.012)[0] for d in ds] + [V((-0.84, 0, 1.068)), V((XR - 0.02, 0, 1.068))], [dsurf(pi, d, 0.012)[0] for d in (0.27, 0.32, 0.42, 0.47)])
    for s in (1, -1):
        b.side = s
        rib([dsurf(pi / 2, d, 0.012)[0] for d in ds + (0.77,)] + [V((0.10, 0.86, ZDB + 0.04)), V((0.10, 0.90, ZT + 0.06))],
            [dsurf(pi / 2, d, 0.012)[0] for d in (0.27, 0.32, 0.42, 0.47)])
    b.side = 1

def build_rear(b):
    """The back vault: a quarter barrel from the roof's end down to the footprint's edge, with dark arcs, a violet
    strip and the largest crystal on top."""
    KR = 10
    ys = [-YB + 2 * YB * q / 8 for q in range(9)]
    def plates(i, q, co):
        return mix(mix(SILVER, SILVER_L, 0.3 + 0.7 * hsh(i // 4, q // 2, 8)), SILVER_D, 0.45 * ss(0.5, 0.05, co.z))
    loft(b, [[rarc(y, pi / 2 * i / KR)[0] for y in ys] for i in range(KR + 1)], plates, 'rear', closed=False)
    for y in (-YB, YB):
        pts = [rarc(y, pi / 2 * i / KR)[0] for i in range(KR + 1)] + [V((XR, y, 0.0))]
        poly(b, pts, lambda p: mix(SILVER_D, SILVER, ss(0.1, 0.7, p.z)), 'rear')
    poly(b, [(XR, -YB, ZL - 0.05), (XR, YB, ZL - 0.05), (XR, YB, HR), (XR, -YB, HR)], SILVER_D, 'rear')
    for y, w in ((-0.885, 0.07), (0.885, 0.07), (-0.30, 0.06), (0.30, 0.06)):
        b.tube([rarc(y, pi / 2 * i / KR, 0.006)[0] for i in range(KR + 1)], [(w, 0.036)] * (KR + 1), 'rear', trim, n=8, up=(-0.7, 0, 0.7), e=5, capk=0.1)
    for y0, y1 in ((-0.80, -0.38), (-0.22, 0.22), (0.38, 0.80)):   # the violet strip between the arcs
        b.tube([rarc(y0, 0.50 * pi / 2, 0.004)[0], rarc(y1, 0.50 * pi / 2, 0.004)[0]], [(0.022, 0.01)] * 2, 'rear', inlay(), n=6, up=rarc(0, 0.5 * pi / 2)[1], mat=INLAY)
    bar(b, (XR - DR + 0.045, -YB - 0.01, 0.04), (XR - DR + 0.045, YB + 0.01, 0.04), 0.045, 0.04, 'rear', trim, Z)
    c = V((XR - 0.10, 0, HR - 0.03))
    bar(b, c, c + Z * 0.085, 0.14, 0.14, 'rear', trim, X)
    b.tube([c + Z * 0.08, c + Z * 0.105, c + Z * 0.13], [0.09, 0.075, 0.055], 'rear', silver, n=8, up=X, caps=(False, True), capk=0.1)
    shard(b, c + Z * 0.12, 0.40, 0.098, 'c6', 31)

def build_porch(b):
    """The double barrel-vaulted porch on the front: a wide vault against the wall, a narrower one before it with a
    rune band, a keystone gem and the door."""
    W1, Z1, W2, Z2 = 0.66, 0.78, 0.46, 0.60
    X0, X1, X2 = XF - 0.02, 1.29, 1.43
    def ring(x, w, zt):
        return [(x, y, z) for y, z in arch(w, zt, 0.02, 12)]
    def vault(i, j, co):
        return mix(mix(SILVER, SILVER_L, ss(0.3, 0.7, co.z)), SILVER_D, 0.4 * ss(0.30, 0.05, co.z))
    loft(b, [ring(X0, W1, Z1), ring(X1, W1, Z1)], vault, 'porch', closed=False)
    poly(b, [V(p) for p in ring(X1, W1, Z1)], lambda p: mix(SILVER_D, SILVER, ss(0.2, 0.7, p.z)), 'porch')
    loft(b, [ring(X1, W2, Z2), ring(X2, W2, Z2)], vault, 'porch', closed=False)
    poly(b, [V(p) for p in ring(X2, W2, Z2)], lambda p: mix(mix(SILVER, SILVER_L, ss(0.1, 0.5, p.z)), TRIM, 0.5 * ss(0.25, 0.42, abs(p.y))), 'porch')
    arch_tube(b, (X1 - 0.035, 0, 0), Y, W1 + 0.004, Z1 + 0.006, 0.09, (0.05, 0.045), 'porch', trim, X)              # the wide vault's front edge
    arch_tube(b, (X0 + 0.07, 0, 0), Y, W1 + 0.004, Z1 + 0.004, 0.09, (0.012, 0.016), 'porch', inlay(), X, mat=INLAY, e=4, n=6)
    arch_tube(b, (X2 - 0.012, 0, 0), Y, W2 - 0.005, Z2 - 0.005, 0.10, (0.045, 0.04), 'porch', trim, X)              # the door's frame
    arch_tube(b, (X1 + 0.075, 0, 0), Y, W2 + 0.004, Z2 + 0.004, 0.10, (0.012, 0.045), 'porch',
              lambda t, th, co: mix(PUR_D, GEM_L, 0.15 + 0.85 * ss(0.35, 0.75, sin(t * 2 * pi * 9.5) * 0.5 + 0.5)), X, mat=INLAY, e=5, n=6, k=20)   # the rune band
    arch_tube(b, (X2 + 0.006, 0, 0), Y, 0.33, 0.47, 0.07, (0.012, 0.02), 'porch', silver, X, n=6)                  # the door leaf's inner arch
    for w, x0, x1 in ((W1, 1.14, X1 + 0.02), (W2, 1.35, 1.495)):
        for s in (1, -1):
            bar(b, (x0, s * w, 0.05), (x1, s * w, 0.05), 0.065, 0.05, 'porch', trim, Z)
    gem(b, (X1 + 0.012, 0, Z1 - 0.045), (0.75, 0, 0.66), (-0.66, 0, 0.75), 0.07, 0.105, 'porch', 'pgem')
    gem(b, (X2 + 0.004, 0, 0.27), X, Z, 0.038, 0.075, 'porch', 'doorglow', frame=SILVER_D)
    lines = ([(0, 0.36), (0, 0.45)], [(0, 0.07), (0, 0.18)],
             [(0.12, 0.07), (0.12, 0.30), (0.07, 0.37), (0.07, 0.43)], [(-0.12, 0.07), (-0.12, 0.30), (-0.07, 0.37), (-0.07, 0.43)],
             [(0.22, 0.07), (0.22, 0.34)], [(-0.22, 0.07), (-0.22, 0.34)])
    for ln in lines:
        b.tube([(X2 + 0.004, y, z) for y, z in ln], [0.008] * len(ln), 'doorglow', (0, 0, 0), n=4, up=X, mat=HOT)
    for s in (1, -1):                                        # the small fins beside the porch
        for q, x in enumerate((1.19, 1.27)):
            b.tube([(x, s * 0.74, 0.0), (x, s * 0.745, 0.16), (x, s * 0.72, 0.30)], [(0.03, 0.07), (0.028, 0.05), (0.008, 0.008)], 'porch', silver, n=6, up=Y, e=3, capk=0.4)

def build(b):
    build_hall(b)
    build_flanks(b)
    build_roof(b)
    build_dome(b)
    build_rear(b)
    build_porch(b)

# ------------------------------------------------------------------ clips
NA_ = len(ARMS)
CRN = ['c%d' % k for k in range(7)]
GEMN = ['g%d' % k for k in range(6)]
BUTTN = ['butt%d' % i for i in range(3)]
ARMB = ['a%d_%s' % (k, n) for k in range(NA_) for n in ('base', 'up', 'fore', 'claw')]
MOVED = CRN + ['tri']
SCALED = CRN + GEMN + BUTTN + ['hall', 'bays', 'porch', 'pgem', 'doorglow', 'lens0', 'lens1', 'rear', 'roof', 'kgem', 'dome', 'ribs', 'hub', 'tri', 'ant'] \
    + ['a%d_base' % k for k in range(NA_)]
OFF = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4, (0, 0, 0)) for n in MOVED}
    fk.update({n: (I4,) for n in ARMB})
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

def arm_pose(fk, k, swivel, lift, bend, grip):
    """Poses arm k: swivel of the pedestal's turret, lift of the upper arm and bend of the elbow (radians; positive
    raises the hand), grip turns the claw."""
    i, s = ARMS[k]
    j = arm_pts(i, s)[5]
    fk['a%d_base' % k] = (Rz(swivel * s),)
    fk['a%d_up' % k] = (Matrix.Rotation(lift, 4, j),)
    fk['a%d_fore' % k] = (Matrix.Rotation(bend, 4, j),)
    fk['a%d_claw' % k] = (Matrix.Rotation(grip - lift - bend, 4, j),)      # the claw keeps hanging straight down

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for k in range(NA_):                                     # the arms work, each in its own rhythm
        ph = w + (0.0, 2.4, 3.6, 1.2)[k]
        arm_pose(fk, k, 0.16 * sin(ph), 0.10 * sin(ph + 1.2), 0.20 * sin(2 * ph + 0.4) * 0.5 + 0.14 * sin(ph + 2.0), 0.25 * sin(2 * ph))
    fk['tri'] = (Rz(2 * pi / 3 * f / IDLE), (0, 0, 0))       # three prongs: a third of a turn is a whole loop
    for k, n in enumerate(CRN):                              # a pulse runs round the crystals
        p = max(0.0, cos(w - k * 2 * pi / 7)) ** 4
        fk[n] = (Rz(0.25 * sin(w + k)), (0, 0, 0.012 * p + 0.006 * sin(w + 1.7 * k)))
        sc[n] = uni(1 + 0.10 * p)
    for k, n in enumerate(GEMN):                             # and another, the other way, round the buttress gems
        sc[n] = uni(1 + 0.22 * max(0.0, cos(w + k * 2 * pi / 6)) ** 4)
    sc['kgem'] = uni(1 + 0.14 * max(0.0, cos(w + 0.8)) ** 4)
    sc['pgem'] = uni(1 + 0.18 * max(0.0, cos(w + 2.4)) ** 4)
    sc['lens0'] = uni(1 + 0.12 * sin(2 * w))
    sc['lens1'] = uni(1 + 0.12 * sin(2 * w + 1.5))
    sc['doorglow'] = uni(1 + 0.04 * sin(2 * w))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.06, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['hall'] = (1.0, curve([(0, 0.02, 's'), (9, 1.05, 'o'), (11, 1.0, 's')], f), 1.0)       # the hall rises out of its pad
    for k, i in enumerate((2, 0, 1)):                        # the buttresses grow out of the hall
        sc['butt%d' % i] = uni(grow(f, 7 + 4 * k, 10, 0.05))
    sc['bays'] = (1.0, 1.0, 1.0) if f >= 24 else (1.0, curve([(14, 0.02, 's'), (22, 1.06, 'o'), (24, 1.0, 's')], f), 1.0)
    sc['porch'] = (1.0, curve([(16, 0.02, 's'), (26, 1.05, 'o'), (29, 1.0, 's')], f), 1.0) if f >= 16 else OFF
    sc['rear'] = (1.0, curve([(20, 0.02, 's'), (30, 1.05, 'o'), (33, 1.0, 's')], f), 1.0) if f >= 20 else OFF
    for k in range(NA_):                                     # the arms come up out of the bays' slabs and unfold
        t0 = 24 + 3 * k
        sc['a%d_base' % k] = OFF if f < t0 else uni(grow(f, t0, 8))
        u = curve([(t0 + 3, 1.0, 's'), (t0 + 16, -0.08, 's'), (t0 + 20, 0.0, 's')], f)
        arm_pose(fk, k, -0.9 * u, -0.55 * u, -1.5 * u, 0.6 * u)
    g = curve([(33, 0.02, 's'), (38, 1.0, 'o')], f)        # the roof spreads over the hall as a flat lid, then swells
    sc['roof'] = OFF if f < 33 else (g, curve([(34, 0.02, 's'), (45, 1.06, 'o'), (48, 1.0, 's')], f), g)
    sc['dome'] = uni(curve([(40, 0.3, 's'), (52, 1.04, 'o'), (55, 1.0, 's')], f))
    sc['ribs'] = uni(grow(f, 48, 9, 0.6))
    sc['tri'] = OFF if f < 54 else (1.0, grow(f, 54, 8), 1.0)
    fk['tri'] = (Rz(curve([(54, -2 * pi / 3, 's'), (66, 0.0, 'o')], f)), (0, 0, 0))
    sc['ant'] = OFF if f < 52 else (1.0, grow(f, 52, 8), 1.0)
    for k, n in enumerate(('c2', 'c5', 'c1', 'c4', 'c0', 'c3', 'c6')):   # the crystals rise out of their caps
        t0 = 55 + 1.6 * k
        sc[n] = OFF if f < t0 else uni(curve([(t0, 0.02, 's'), (t0 + 4, 1.2, 'o'), (t0 + 7, 1.0, 's')], f))
    for k, n in enumerate(GEMN + ['kgem', 'pgem', 'lens0', 'lens1']):    # the gems and lamps light
        sc[n] = uni(curve([(54 + 1.4 * k, 0.02, 's'), (56 + 1.4 * k, 1.25, 'o'), (58 + 1.4 * k, 1.0, 's')], f))
    sc['doorglow'] = uni(grow(f, 62, 6))
    return fk, planted, sc

# ------------------------------------------------------------------ paint
NOTE = ('The violet crystals, the diamond gems, the round lamps and the violet strips glow exactly as rendered: keep their shapes and paint '
        'nothing over them. Keep every arch, pillar, vent, robot arm and rib exactly where the render shows it and add no parts.')

UNIT = dict(
    slug='robotic_foundry_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/robotic_foundry_dome_idle.png',
    describe='an alien psionic robotics foundry: a squat rectangular hall of pale polished silver plates under a low barrel roof with a shallow silver dome, a dark violet-grey ring on the dome and a hub with a small trident aerial; dark violet-grey ribs with a bright violet inlay run from the hub over the roof; on both long sides three heavy silver quarter-arch buttresses with dark violet-grey rims and a glowing violet diamond gem each, and between them two open bays with a work platform, dark rollers and a grey steel robot arm on a toothed pedestal; louvred vent panels on the walls and arched louvred vents on the roof edge; square pillars with dark caps carry glowing violet crystals; on the front a double barrel-vaulted silver porch with a violet rune band, a diamond keystone gem and a silver door with glowing lines, round glowing lamps left and right of it, and a slatted arch under the roof end; at the back a quarter-barrel vault with dark arcs',
    paint_style='smooth polished alien silver metal plates with bevelled edges, dark panel seams, a few small rivets, cool blue-grey shadows, dark muted violet-grey trim bands and rims, bright violet enamel line inlays, glowing violet diamond gems and crystals, grey steel robot arms. Strong contrast between pale silver plates and the dark violet-grey bands and dark vent slats. No rust, no hazard stripes, no text.',
    paint_notes={v: NOTE for v in ('side', 'top', 'front', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
