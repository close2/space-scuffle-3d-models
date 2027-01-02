"""Bloater Shroud (necro faction): the immobile stage in which a feral ghoul, sewn into a burial sack, swells into the
Blighted Bloater. A big round burlap sack with stitched seams and red glowing pustules, bound with red leather
straps (buckles, an iron ring), a rib cage clamped over its top, a skeletal hand gripping its flank whose arm hangs
down holding a hook, a second hook on the other side, the ghoul's face and one small hand pressing out through
the cloth, two iron bat ornaments, skeletal legs and a tattered hem below. No Walk, no Attack: Idle and Hatch.
Run: ../kit/unit.sh blighted_bloater_shroud nopaint stills quick

The sack is one lofted grid whose faces are dealt along the stitched seams to the bones `sack` (the lower cup)
and `flap0`..`flap2` (the upper thirds), so Hatch tears it open along the seams; straps, stitches and pustules go
to the piece they lie on. The rib cage (`ribs`) rides on the rear flap and opens with it like a lid. Inside sits
the swollen glowing body on `core`."""
import sys, os
from math import atan2, asin, ceil, exp, degrees, acos
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *
import numpy as np

# ------------------------------------------------------------------ colours and materials
CLOTH = L(0.66, 0.61, 0.49); CLOTH_L = L(0.70, 0.66, 0.55); CLOTH_D = L(0.42, 0.37, 0.30); DIRT = L(0.40, 0.32, 0.24)
SEAMC = L(0.30, 0.20, 0.14); THREAD = L(0.66, 0.44, 0.22); BLOODY = L(0.74, 0.28, 0.22)
LEATHER = L(0.52, 0.16, 0.14); LEATHER_D = L(0.38, 0.08, 0.08)
BONE = L(0.94, 0.86, 0.62); BONE_L = L(1.0, 0.96, 0.80); BONE_D = L(0.66, 0.52, 0.34)
IRON = L(0.50, 0.50, 0.58); IRON_L = L(0.72, 0.72, 0.80); IRON_D = L(0.28, 0.27, 0.33)
PUS_HOT = L(1.0, 0.66, 0.52); PUS_RED = L(1.0, 0.16, 0.12); PUS_DEEP = L(0.56, 0.04, 0.06)
TORN = L(0.34, 0.10, 0.09); CAVE = L(0.20, 0.06, 0.06)
PINK = L(0.90, 0.60, 0.60); PINK_D = L(0.66, 0.36, 0.40)
FLESH = L(0.50, 0.25, 0.22); FLESH_D = L(0.24, 0.08, 0.09)

MATS = [
    dict(name='Cloth', rough=0.9, coat=0.0, emit=0.06),
    dict(name='Glowskin', rough=0.25, coat=0.7, emit=0.75),
    dict(name='Glow', color=L(1.0, 0.12, 0.08), emit=1.6, rough=0.3),
    dict(name='Bone', rough=0.5, coat=0.2, emit=0.12),
    dict(name='Leather', rough=0.6, coat=0.15, emit=0.10),
    dict(name='Iron', rough=0.35, coat=0.3, metallic=0.55, emit=0.06),
    # the body inside and the inside of the sack: no paint view sees them, inside_texels writes their texels
    dict(name='Flesh', rough=0.6, coat=0.15, emit=0.10, paint=False),
    dict(name='Lining', rough=0.7, coat=0.1, emit=0.10, paint=False),
    # the small hand outside the sack: painted by the views like the cloth, not by inside_texels
    dict(name='Hand', rough=0.6, coat=0.15, emit=0.10),
]
CLOTHM, GLOWSKIN, GLOW, BONEM, LEATHERM, IRONM, FLESHM, LININGM, HANDM = range(9)

# ------------------------------------------------------------------ directions on the sack
C = V((0, 0, 1.40)); RX, RZ = 1.05, 0.98
NU, NV = 72, 30
EL0, EL1 = -86.0, 86.0
ELS = radians(EL0 + (EL1 - EL0) * 11 / NV)   # the horizontal seam (a grid row): below it is the cup
FA0 = -80.0                                  # the meridian seams are at FA0, FA0 + 120, FA0 + 240 degrees
U_ = V((0.5, -0.866, 0)); W_ = V((0.866, 0.5, 0))   # horizontally toward the game camera / to its right

def D(az, el):
    az, el = radians(az), radians(el)
    return V((cos(el) * cos(az), cos(el) * sin(az), sin(el)))

def TD(alpha, beta):
    """Direction on the top cap: alpha tips from straight up toward the camera, beta sideways (degrees)."""
    a, bb = radians(alpha), radians(beta)
    return ((U_ * sin(a) + Z * cos(a)) * cos(bb) + W_ * sin(bb)).normalized()

def basis(d):
    """(east, north) tangent vectors at direction d."""
    az = atan2(d.y, d.x)
    ea = V((-sin(az), cos(az), 0))
    return ea, d.cross(ea)

def off(d, a, e):
    ea, ee = basis(d)
    return (d + ea * a + ee * e).normalized()

def arc(d0, d1, step=radians(4)):
    ang = d0.angle(d1)
    n = max(2, ceil(ang / step))
    return [((d0 * sin((1 - i / n) * ang) + d1 * sin(i / n * ang)) / sin(ang)).normalized() for i in range(n + 1)]

def path(way):
    out = [way[0]]
    for a, c in zip(way, way[1:]):
        out += arc(a, c)[1:]
    return out

def region(d):
    if asin(max(-1, min(1, d.z))) < ELS:
        return 'sack'
    return 'flap%d' % min(int(((degrees(atan2(d.y, d.x)) - FA0) % 360) / 120), 2)

RING = D(-32, 2)
BATL, BATR = TD(-5, -40), TD(-5, 40)
STRAPS = [[d for d in path(w) if d.angle(RING) > 0.13] for w in (
    [D(160, 20), BATL, RING],
    [D(85, 22), BATR, RING],
    [RING, D(-105, -38), D(170, -35), D(120, -30)],
    [RING, D(40, -27), D(120, -30)])]
STRAP_DIRS = [d for s in STRAPS for d in s]

FD = D(-35, 42)      # the face
HD = D(-122, 22)     # the pustule the skeletal hand grips
PD = D(-52, 21)      # the small hand
ELD = D(-146, 2)     # the elbow of the hanging arm
KD = D(38, -27)      # where the second hook hangs
PUSTULES = [(HD, 0.25), (D(-88, -8), 0.16), (D(-101, -15), 0.10), (D(-75, -14), 0.08),
            (D(-12, -9), 0.17), (D(-1, -17), 0.11), (D(-22, -18), 0.09), (D(5, -4), 0.08),
            (D(20, 38), 0.12), (D(25, 23), 0.09), (TD(6, -5), 0.11), (TD(10, 15), 0.09),
            (D(150, 8), 0.15), (D(205, 20), 0.12), (D(75, -8), 0.12)]

def lump(d):
    az, el = atan2(d.y, d.x), asin(max(-1, min(1, d.z)))
    f = 1 + 0.045 * sin(3 * az + 1.0) * cos(2 * el) + 0.035 * sin(5 * az - 2 + 3 * el) + 0.02 * sin(7 * el + 4 * az)
    return f * (1 + 0.06 * ss(0.2, -0.6, d.z))

def groove(d, width):
    m = max(d.dot(s) for s in STRAP_DIRS)
    return exp(-(acos(min(1.0, m)) / width) ** 2)

def sack_pt(d, lift=0.0):
    s = lump(d) * (1 - 0.075 * groove(d, 0.12))
    return C + V((d.x * RX * s, d.y * RX * s, d.z * RZ * s)) + d * lift

def seam_dist(d):
    az, el = degrees(atan2(d.y, d.x)), asin(max(-1, min(1, d.z)))
    ds = abs(el - ELS)
    if el > ELS:
        for k in range(3):
            da = (az - FA0 - 120 * k + 180) % 360 - 180
            ds = min(ds, abs(radians(da)) * cos(el))
    return ds

def cloth(d):
    az, el = atan2(d.y, d.x), asin(max(-1, min(1, d.z)))
    n1 = 0.5 + 0.5 * sin(7 * az + 3 * sin(4 * el)) * cos(6 * el + az)
    c = mix(CLOTH_D, CLOTH_L, 0.25 + 0.7 * n1)
    c = mix(c, CLOTH_D, 0.65 * ss(0.72, 1.0, sin(14 * az + 2.5 * sin(3 * el) + 4 * el)) * ss(1.0, 0.6, abs(d.z)))
    c = mix(c, CLOTH_L, 0.35 * ss(0.3, 0.9, d.z))
    c = mix(c, DIRT, 0.75 * ss(-0.25, -0.9, d.z))
    for pd, r in PUSTULES:
        a = d.angle(pd)
        c = mix(c, BLOODY, 0.7 * ss(2.0 * r, 1.1 * r, a))
    c = mix(c, mix(CLOTH_D, SEAMC, 0.4), 0.8 * groove(d, 0.17))
    return mix(SEAMC, c, ss(0.0, 0.085, seam_dist(d)))

# ------------------------------------------------------------------ the sack and what is tied onto it
SHELL, LINED = [], []
_pack = Builder.pack_atlas
def pack_atlas(self):
    """The sack's pieces are open shells, and the kit's normal recalculation turned the lower cup inside out (no
    paint view could reach it): turn every sack face outward again before the atlas is packed."""
    for faces in SHELL:
        for f in faces:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - C) < 0:
                f.normal_flip()
    for faces in LINED:          # the lining looks inward
        for f in faces:
            f.normal_update()
            if f.normal.dot(f.calc_center_median() - C) > 0:
                f.normal_flip()
    _pack(self)
Builder.pack_atlas = pack_atlas

def shell(b):
    """The sack: a grid whose faces go to the piece they lie on (vertices doubled on the seams)."""
    circ, hgt = 2 * pi * RX, pi * RZ
    b.charts.append([circ, hgt, []])
    SHELL.append(b.charts[-1][2])
    dirs = {(i, j): D(360 * i / NU, EL0 + (EL1 - EL0) * j / NV) for i in range(NU) for j in range(NV + 1)}
    data = {k: (sack_pt(d), cloth(d)) for k, d in dirs.items()}
    made = {}

    def vx(i, j, g):
        key = (i % NU, j, g)
        if key not in made:
            p, col = data[i % NU, j]
            made[key] = b.vert(p, col, g, j / NV)
        return made[key]
    for j in range(NV):
        for i in range(NU):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            g = region(D(360 * (i + 0.5) / NU, EL0 + (EL1 - EL0) * (j + 0.5) / NV))
            b.face([vx(a, c, g) for a, c in q], [(a / NU * 12, c / NV * 6) for a, c in q], CLOTHM,
                   [(a / NU * circ, c / NV * hgt) for a, c in q])
    poles = {}
    for j, d, v in ((0, V((0, 0, -1)), 0.0), (NV, V((0, 0, 1)), hgt)):
        for i in range(NU):
            g = region(D(360 * (i + 0.5) / NU, EL0 + (EL1 - EL0) * (j + (0.5 if j == 0 else -0.5)) / NV))
            if (j, g) not in poles:
                poles[j, g] = b.vert(sack_pt(d), cloth(d), g, j / NV)
            b.face([vx(i, j, g), vx(i + 1, j, g), poles[j, g]], [(i / NU * 12, v), ((i + 1) / NU * 12, v), ((i + 0.5) / NU * 12, v)],
                   CLOTHM, [(i / NU * circ, v), ((i + 1) / NU * circ, v), ((i + 0.5) / NU * circ, v)])

def ribbon(b, dirs, w, th, mat, cols, lift=0.006):
    """A flat band lying on the sack along dirs, cut where it crosses from one piece of the sack to the next."""
    runs = []
    for d in dirs:
        g = region(d)
        if runs and runs[-1][0] == g:
            runs[-1][1].append(d)
        else:
            runs.append((g, ([runs[-1][1][-1]] if runs else []) + [d]))
    sec = [(-w, -0.02), (-w * 0.92, th), (0, th * 1.15), (w * 0.92, th), (w, -0.02)]
    for g, ds in runs:
        m = len(ds)
        if m < 2:
            continue
        pts = [sack_pt(d, lift) for d in ds]
        ln = sum((q - p).length for p, q in zip(pts, pts[1:]))
        wd = 2 * w + 2 * th
        b.charts.append([wd, ln, []])
        rows = []
        for i, (d, p) in enumerate(zip(ds, pts)):
            t = (pts[min(i + 1, m - 1)] - pts[max(i - 1, 0)]).normalized()
            s = d.cross(t).normalized()
            rows.append([b.vert(p + s * x + d * y, cols[k], g, i / (m - 1)) for k, (x, y) in enumerate(sec)])
        for i in range(m - 1):
            for k in range(4):
                q = [(k, i), (k + 1, i), (k + 1, i + 1), (k, i + 1)]
                b.face([rows[c][a] for a, c in q], [(a / 4, c * 0.5) for a, c in q], mat,
                       [(a / 4 * wd, c / (m - 1) * ln) for a, c in q])

def buckle(b, dirs, i, w):
    d = dirs[i]
    t = (sack_pt(dirs[i + 1]) - sack_pt(dirs[i - 1])).normalized()
    s = d.cross(t).normalized()
    c = sack_pt(d, 0.035)
    g = region(d)
    b.blob(c, s * w * 1.5, 0.12, 0.034, g, lambda t_, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th)), up=d, n=8, k=4, mat=IRONM, e=5)
    b.blob(c + d * 0.014, s * w * 0.9, 0.06, 0.030, g, LEATHER_D, up=d, n=6, k=4, mat=LEATHERM, e=4)

def straps(b):
    cols = [LEATHER_D, mix(LEATHER_D, LEATHER, 0.8), LEATHER, mix(LEATHER_D, LEATHER, 0.8), LEATHER_D]
    for s in STRAPS:
        ribbon(b, s, 0.105, 0.026, LEATHERM, cols)
    for si, fr in ((0, 0.66), (0, 0.86), (1, 0.55), (1, 0.82), (2, 0.16), (3, 0.30)):
        buckle(b, STRAPS[si], int(fr * (len(STRAPS[si]) - 1)), 0.105)
    ea, ee = basis(RING)
    cr_ = sack_pt(RING, 0.05)
    b.tube([cr_ + (ea * cos(a) + ee * sin(a)) * 0.15 for a in (2 * pi * i / 12 for i in range(13))], [0.036] * 13, region(RING),
           lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th)), n=6, up=RING, mat=IRONM, caps=(False, False))

def stitches(b):
    def stitch(d, perp):
        g = region((d + perp * 0.03).normalized())
        b.tube([sack_pt((d - perp * 0.055).normalized(), 0.02), sack_pt((d + perp * 0.055).normalized(), 0.02)], [0.014, 0.014],
               g, THREAD, n=4, mat=LEATHERM, capk=0.5)
    for i in range(36):
        d = D(i * 10 + 5, degrees(ELS))
        ea, ee = basis(d)
        stitch(d, (ee + ea * 0.35).normalized())
    for k in range(3):
        el = degrees(ELS) + 9
        while el < 76:
            d = D(FA0 + 120 * k, el)
            ea, ee = basis(d)
            stitch(d, (ea + ee * 0.35).normalized())
            el += 9.5

def pustule(b, d, r):
    g = region(d)
    c = sack_pt(d)
    ea, ee = basis(d)
    hl = c + d * r * 0.5 + (ee * 0.5 - ea * 0.4) * r * 0.6

    def col(t, th, co):
        q = co - c
        rr = (q - d * q.dot(d)).length / r
        k = mix(PUS_HOT, PUS_RED, ss(0.10, 0.75, (co - hl).length / r))
        return mix(k, PUS_DEEP, ss(0.72, 1.0, rr))
    b.blob(c - d * r * 0.30, ea * r * 1.3, r * 1.3, r * 0.45, g, TORN, up=d, n=8, k=5, mat=CLOTHM)
    b.blob(c + d * r * 0.05, ea * r, r, r * 0.62, g, col, up=d, n=8, k=6, mat=GLOWSKIN)

def bonecol(t, th, co):
    return mix(mix(BONE_D, BONE, 0.55 + 0.45 * sin(th)), BONE_L, 0.5 * ss(0.5, 1.0, sin(th)))

def knob(b, p, r, bone, n=6):
    b.blob(p, (r, 0, 0), r, r, bone, lambda t, th, co: mix(BONE_D, BONE_L, ss(-r, r, co.z - p.z)), n=n, k=5, mat=BONEM)

def rib(b, dirs, bone, r0=0.078):
    m = len(dirs)
    pts, rad = [], []
    for i, d in enumerate(dirs):
        t = i / (m - 1)
        pts.append(sack_pt(d, 0.08 + 0.05 * sin(pi * t) - 0.06 * ss(0.8, 1.0, t)))
        rad.append(r0 * (1 - 0.25 * t) * (1 - 0.78 * ss(0.75, 1.0, t)))
    b.tube(pts, rad, bone, lambda t, th, co: mix(bonecol(t, th, co), BONE_L, 0.5 * ss(0.7, 1.0, t)), n=6, mat=BONEM, capk=1.2)

def ribcage(b):
    """Seven ribs over the top from a spine along the rear, their points resting above the face (bone `ribs`);
    four more around the right flank (on the rear flap)."""
    betas = [-33 + 11 * i for i in range(7)]
    for i, be in enumerate(betas):
        end = (40 if be < 5 else 27) - 0.012 * be * be + (4 if i % 2 else 0)
        rib(b, [TD(-38 + (end + 38) * j / 9, be * (1 - 0.12 * j / 9)) for j in range(10)], 'ribs')
        d = TD(-38, be)
        p = sack_pt(d, 0.10)
        knob(b, p, 0.115, 'ribs')
        b.tube([p, p + (d - U_ * 0.5).normalized() * 0.11, p + (d - U_ * 0.5).normalized() * 0.20], [0.075, 0.062, 0.035], 'ribs',
               lambda t, th, co: mix(BONE, BONE_L, t), n=5, mat=BONEM, capk=1.0)
    b.tube([sack_pt(TD(-38, be), 0.08) for be in betas], [0.075] * 7, 'ribs', bonecol, n=6, mat=BONEM)
    els = (42, 26, 10, -6)
    for el in els:
        rib(b, [D(100 - 54 * j / 8, el - 5 * sin(pi * j / 8)) for j in range(9)], 'flap1', 0.066)
        knob(b, sack_pt(D(100, el), 0.10), 0.10, 'flap1')
    b.tube([sack_pt(D(100, el), 0.07) for el in els], [0.065] * 4, 'flap1', bonecol, n=6, mat=BONEM)

def crescent(b, c, ex, ey, R, a0, a1, wmax, thick, bone, k=12):
    """A flat iron blade along an arc in the plane (ex, ey), pointed at both ends."""
    pts = [c + (ex * cos(a) + ey * sin(a)) * R for a in (a0 + (a1 - a0) * i / (k - 1) for i in range(k))]
    rad = [(wmax * sin(pi * i / (k - 1)) ** 0.7 + 0.012, thick) for i in range(k)]
    b.tube(pts, rad, bone, lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th)), n=6, up=ex.cross(ey), mat=IRONM, capk=1.0, e=1.6)

def claw_parts():
    ea, ee = basis(HD)
    wrist = sack_pt(off(HD, -0.50, -0.24), 0.10)
    elbow = sack_pt(ELD, 0.16)
    return ea, ee, wrist, elbow

def claw(b):
    """The skeletal hand gripping a pustule (bone `claw`), and its forearm hanging down to a manacle and a fist
    that holds a hook (bone `arm`)."""
    ea, ee, wrist, elbow = claw_parts()
    bump = lambda t, th: 1 + 0.30 * exp(-((t - 0.36) / 0.07) ** 2) + 0.30 * exp(-((t - 0.68) / 0.07) ** 2)
    for i in range(5):
        phi = radians((i - 2) * 27)
        kn = sack_pt(off(HD, -0.30, -0.06 + 0.105 * (i - 2)), 0.08)
        tip = sack_pt(off(HD, 0.36 * cos(phi), 0.38 * sin(phi)), 0.02)
        mid = sack_pt(off(HD, 0.03 * cos(phi), 0.20 * sin(phi)), 0.22)
        b.tube([kn, mid, tip], [0.064, 0.052, 0.014], 'claw', bonecol, n=6, k=8, mat=BONEM, mod=bump, capk=1.2)
    kc = sack_pt(off(HD, -0.29, -0.06), 0.09)
    b.blob((wrist + kc) / 2, (kc - wrist) * 0.6, 0.24, 0.07, 'claw',
           lambda t, th, co: mix(BONE_D, BONE, 0.5 + 0.5 * cos(4 * th)), up=HD, n=8, k=5, mat=BONEM)
    knob(b, wrist, 0.10, 'claw')
    b.tube([wrist, elbow], [0.075, 0.08], 'claw', lambda t, th, co: mix(BONE_D, BONE, 0.5 + 0.5 * cos(2 * th)), n=6, mat=BONEM)
    az = atan2(ELD.y, ELD.x)
    ro, ta = V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0))
    knob(b, elbow, 0.12, 'arm')
    wr = elbow + ro * 0.12 - Z * 0.62
    for s in (1, -1):
        b.tube([elbow + ta * 0.055 * s, wr + ta * 0.05 * s], [0.05, 0.044], 'arm', bonecol, n=5, mat=BONEM)
    b.tube([wr + Z * 0.09, wr - Z * 0.02], [0.115, 0.115], 'arm', lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th)), n=8, mat=IRONM, capk=0.2)
    fist = wr - Z * 0.13
    knob(b, fist, 0.11, 'arm')
    h = (W_ * 0.55 - Z * 0.83).normalized()
    end = fist + h * 0.42
    b.tube([fist - h * 0.26, end], [0.038, 0.038], 'arm', lambda t, th, co: mix(LEATHER_D, LEATHER, 0.5 + 0.5 * sin(40 * t)), n=5, mat=LEATHERM)
    b.blob(fist - h * 0.30, h * 0.07, 0.07, 0.07, 'arm', IRON, n=5, k=4, mat=IRONM)
    R = 0.27
    crescent(b, end - h * R, -h, (W_ * 0.83 + Z * 0.55).normalized(), R, radians(180 - 118), radians(180 + 118), 0.10, 0.03, 'arm')

def hook_parts():
    az = atan2(KD.y, KD.x)
    return sack_pt(KD, 0.03), V((cos(az), sin(az), 0)), V((-sin(az), cos(az), 0))

def hook(b):
    """The second hook, hanging from the belt strap on a short iron link (bone `hook`)."""
    p0, ro, ta = hook_parts()
    p1 = p0 + ro * 0.10 - Z * 0.28
    p2 = p1 - Z * 0.40
    b.tube([p0, p1], [0.022, 0.022], 'hook', IRON, n=5, mat=IRONM)
    b.blob(p1, (0.05, 0, 0), 0.05, 0.05, 'hook', IRON_L, n=5, k=4, mat=IRONM)
    b.tube([p1, p2], [0.042, 0.042], 'hook', lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th)), n=5, mat=IRONM)
    R = 0.28
    crescent(b, p2 + Z * R, Z, W_, R, radians(180 - 120), radians(180 + 120), 0.10, 0.03, 'hook')

def face(b):
    """The ghoul's face pressing through torn cloth: a dark hollow with two glowing eyes, teeth and cloth strips."""
    ea, ee = basis(FD)
    c = sack_pt(FD, -0.06)

    def col(t, th, co):
        q = co - c
        x, y, z = q.dot(ea), q.dot(ee), q.dot(FD)
        hollow = ss(1.0, 0.75, sqrt(((x - 0.01) / 0.20) ** 2 + ((y + 0.04) / 0.21) ** 2)) * ss(0.0, 0.08, z)
        k = mix(CLOTH, CLOTH_L, ss(-0.1, 0.25, y))
        return mix(k, CAVE, hollow)
    b.blob(c, ee * 0.31, 0.26, 0.27, 'face', col, up=FD, n=16, k=12, mat=CLOTHM)
    front = lambda x, y, lift: c + ea * x + ee * y + FD * (0.27 * sqrt(max(0.0, 1 - (x / 0.26) ** 2 - (y / 0.31) ** 2)) + lift)
    for x in (-0.075, 0.085):
        p = front(x, 0.02, 0.0)
        b.blob(p, ea * 0.042, 0.042, 0.03, 'face', L(1.0, 0.12, 0.08), up=FD, n=7, k=4, mat=GLOW)
    for i in range(5):
        x = -0.07 + 0.037 * i
        b.tube([front(x, -0.105, 0.0), front(x, -0.155, 0.012)], [0.016, 0.006], 'face', BONE_L, n=4, mat=BONEM, capk=1.0)
    for x, y0, y1 in ((-0.13, 0.10, -0.16), (0.0, 0.13, -0.06), (0.14, 0.09, -0.15)):
        b.tube([front(x, y0, 0.004), front(x * 1.05, (y0 + y1) / 2, 0.008), front(x * 1.1, y1, 0.004)], [(0.022, 0.008)] * 3, 'face',
               CLOTH_L, n=5, up=FD, mat=CLOTHM)

def small_hand(b):
    """The ghoul's small pink hand, pushed out through a slit beside the ring."""
    ea, ee = basis(PD)
    b.blob(sack_pt(PD, 0.0), ea * 0.11, 0.11, 0.035, 'flap0', CAVE, up=PD, n=8, k=4, mat=CLOTHM)
    palm = sack_pt(off(PD, 0.07, -0.05), 0.045)
    b.tube([sack_pt(PD, -0.04), palm], [0.04, 0.05], 'hand', lambda t, th, co: mix(PINK_D, PINK, t), n=6, mat=HANDM)
    for i in range(4):
        tip = sack_pt(off(PD, 0.22 + 0.02 * (i % 2), -0.20 + 0.075 * i), 0.012)
        b.tube([palm, (palm + tip) / 2 + PD * 0.045, tip], [0.022, 0.017, 0.006], 'hand',
               lambda t, th, co: mix(PINK, PINK_D, ss(0.6, 1.0, t)), n=5, k=5, mat=HANDM, capk=1.0)

def bat(b, d, s):
    """An iron bat ornament riveted where a strap comes over the top."""
    g = region(d)
    c = sack_pt(d, 0.04)
    ironc = lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * cos(th))
    b.blob(c, W_ * 0.12, 0.10, 0.04, g, ironc, up=d, n=8, k=4, mat=IRONM, e=4)
    b.tube([c, c + d * 0.12, c + d * 0.22], [0.045, 0.03, 0.008], g, lambda t, th, co: mix(IRON, IRON_L, t), n=5, mat=IRONM, capk=1.0)
    for w in (1, -1):
        t = (W_ * w - d * d.dot(W_ * w)).normalized()
        b.tube([c + t * 0.06 + d * 0.04, c + t * 0.24 + d * 0.20, c + t * 0.50 + d * 0.16], [(0.04, 0.012), (0.11, 0.010), (0.012, 0.008)], g,
               lambda t_, th, co: mix(IRON_D, mix(IRON, L(0.55, 0.34, 0.40), 0.5), 0.5 + 0.5 * cos(th)), n=6, k=7, up=t.cross(d), mat=IRONM, capk=1.0)

# ------------------------------------------------------------------ what is below and inside
LEG_AZ = radians(-40)
def LP(f, l, z):
    return V((cos(LEG_AZ) * f - sin(LEG_AZ) * l, sin(LEG_AZ) * f + cos(LEG_AZ) * l, z))

def legs(b):
    for s in (1, -1):
        hip, knee, ankle = LP(0.05, 0.34 * s, 0.62), LP(0.62, 0.52 * s, 0.44), LP(0.46, 0.55 * s, 0.14)
        b.tube([hip, knee], [0.11, 0.095], 'root', bonecol, n=6, mat=BONEM)
        knob(b, knee, 0.15, 'root')
        b.tube([knee, ankle], [0.085, 0.075], 'root', bonecol, n=6, mat=BONEM)
        knob(b, ankle, 0.12, 'root')
        for k in (-1, 0, 1):
            toe = LP(0.88 - 0.06 * abs(k), (0.55 + 0.19 * k) * s, 0.04)
            b.tube([ankle, (ankle + toe) / 2 + Z * 0.05, toe], [0.07, 0.058, 0.014], 'root',
                   lambda t, th, co: mix(bonecol(t, th, co), BONE_L, ss(0.6, 1.0, t)), n=5, k=5, mat=BONEM, capk=1.2)

def hem(b):
    """Tatters of the sack's hem hanging between the legs."""
    for i in range(12):
        az = radians(i * 30 + 8)
        rd = V((cos(az), sin(az), 0))
        ln = 0.34 + 0.18 * ((i * 7) % 5) / 4
        top = rd * 0.58 + Z * 0.66
        b.tube([top, top + rd * 0.07 - Z * ln * 0.55, top + rd * 0.05 - Z * ln], [(0.19, 0.014), (0.15, 0.012), (0.012, 0.008)], 'sack',
               lambda t, th, co: mix(DIRT, mix(CLOTH_D, SEAMC, 0.4), t), n=6, up=rd, mat=CLOTHM, capk=1.0)

AZB = radians(-88)           # the belly's azimuth at rest: Hatch turns the core 28 degrees, then it faces the camera
ELB = radians(6)

def _adist(a, el, a0, el0):
    """Angle between the directions (a, el) and (a0, el0), radians; floats or arrays."""
    return np.arccos(np.clip(np.sin(el) * np.sin(el0) + np.cos(el) * np.cos(el0) * np.cos(a - a0), -1, 1))

def core_relief(az, el):
    """Relief of the swollen body at azimuth az and elevation el (radians), about -1..1: fat rolls running round
    it, the taut belly with its navel toward the camera, two lumps of the shoulders above it, and the knobs of the
    spine down its back. Works on floats and arrays."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    sm = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = (az - AZB + pi) % (2 * pi) - pi
    ang = _adist(a, el, 0.0, ELB)
    belly = G(ang, 0.62)
    rolls = np.sin(7 * el + 1.2 * np.sin(2 * az + 1) + 0.6 * np.sin(5 * az))
    h = 0.75 * rolls * (1 - 0.8 * belly) * sm(1.35, 0.9, el)
    h = h + 0.9 * belly - 1.0 * G(ang, 0.07)
    for s in (1, -1):
        h = h + 0.6 * G(_adist(a, el, s * 0.72, 0.85), 0.33)
    back = G((a + 2 * pi) % (2 * pi) - pi, 0.16)
    return h + 0.7 * back * (0.5 + 0.5 * np.cos(el * 13)) * sm(-0.6, -0.2, el)

def core(b):
    """The swollen body inside, curled up with its belly to the camera: pale flesh in rolls with veins, sores and
    stitched scars (flesh_rgb paints them per texel), bone spikes on its shoulders, glowing sores on its upper side,
    and strands of sinew that still tie it to the three flaps and stretch when the sack tears open."""
    k = 12
    pts = [C + Z * (-0.84 * RZ * cos(pi * (i + 0.5) / k)) for i in range(k)]
    rad = [0.84 * RX * sin(pi * (i + 0.5) / k) for i in range(k)]
    el_t = lambda t: pi * (t * 11 / 12 + 1 / 24) - pi / 2      # elevation of the ring at the tube parameter t
    # the tube's ring angle th runs from +Y toward +X: azimuth = pi/2 - th
    b.tube(pts, rad, 'core', mix(FLESH, PINK, 0.5), n=36, k=32, up=(1, 0, 0), mat=FLESHM, capk=0.3,
           mod=lambda t, th: 1 + 0.05 * float(core_relief(pi / 2 - th, el_t(t))))
    for i in range(7):                                    # glowing sores on its upper side
        d = D(i * 137.5 - 60, 68 - i * 9)
        r = 0.20 - 0.012 * i
        p = C + V((d.x * RX, d.y * RX, d.z * RZ)) * 0.82
        ea, ee = basis(d)
        hl = p + d * r * 0.5 + ee * r * 0.3
        b.blob(p, ea * r, r, r * 0.6, 'core', (lambda hl, r: lambda t, th, co: mix(L(1.0, 0.45, 0.32), L(0.66, 0.07, 0.07), ss(0.05, 0.6, (co - hl).length / r)))(hl, r),
               up=d, n=8, k=5, mat=GLOWSKIN)
    azb = degrees(AZB)
    for da, el in ((128, 48), (-128, 48), (95, 30), (-95, 30), (165, 62), (-160, 20)):     # bone spikes
        d = D(azb + da, el)
        p = C + V((d.x * RX, d.y * RX, d.z * RZ)) * 0.80
        b.tube([p, p + d * 0.08, p + d * 0.15 + Z * 0.02], [0.055, 0.034, 0.006], 'core',
               lambda t, th, co: mix(BONE_D, BONE_L, ss(0.1, 0.9, t)), n=5, k=4, mat=BONEM, capk=1.0)
    for i, az in enumerate(FLAP_AZ):                      # sinew between the body and each flap
        for da, el in ((-34, 34), (30, 46), (2, 62)):
            d = D(az + da, el)
            p0 = C + V((d.x * RX, d.y * RX, d.z * RZ)) * 0.80
            p1 = sack_pt(d, -0.05)
            b.tube([p0, p0.lerp(p1, 0.5), p1], [0.050, 0.013, 0.040],
                   (lambda i: lambda t, co: [('core', 1 - ss(0.1, 0.9, t)), ('flap%d' % i, ss(0.1, 0.9, t))])(i),
                   L(0.70, 0.30, 0.28), n=5, k=6, mat=FLESHM, caps=(False, False))

def lining(b):
    """The inside of the three flaps: a thin second skin just under the cloth, dealt to the flaps like the sack."""
    nu, nv = 36, 9
    e0, e1 = degrees(ELS) + 0.5, 84.0
    circ, hgt = 2 * pi * RX * 0.55, pi * RZ * 0.30
    b.charts.append([circ, hgt, []])
    LINED.append(b.charts[-1][2])
    made = {}

    def vx(i, j, g):
        key = (i % nu, j, g)
        if key not in made:
            made[key] = b.vert(sack_pt(D(360 * (i % nu) / nu, e0 + (e1 - e0) * j / nv), -0.035), TORN, g, j / nv)
        return made[key]
    for j in range(nv):
        for i in range(nu):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            g = region(D(360 * (i + 0.5) / nu, e0 + (e1 - e0) * (j + 0.5) / nv))
            b.face([vx(a, c, g) for a, c in q], [(a / nu * 6, c / nv * 2) for a, c in q], LININGM,
                   [(a / nu * circ, c / nv * hgt) for a, c in q])

# ------------------------------------------------------------------ the inside, painted per texel into the atlas
# The game keeps of a material only the atlas colour and one emission strength, so hollows, veins and wet highlights
# of the parts the Hatch clip bares are written into the atlas here (the idea of twin_soul_avatar's energy_texels).
def _noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    G = np.random.RandomState(seed).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    Q = P * freq + 100.0
    i = np.floor(Q).astype(int)
    f = Q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(P), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * G[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out

def _sm(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def _lerp(a, b, f):
    return a + (np.array(b, np.float32) - a) * np.asarray(f, np.float32)[:, None]

def _dir(P):
    """(azimuth, elevation, radius in sack radii) of rest-pose points, seen from the sack's centre."""
    q = (P - np.array(C, np.float32)) / np.array([RX, RX, RZ], np.float32)
    return np.arctan2(q[:, 1], q[:, 0]), np.arctan2(q[:, 2], np.hypot(q[:, 0], q[:, 1])), np.linalg.norm(q, axis=1)

def flesh_rgb(P):
    """Linear colour of the body at the rest-pose points P (n, 3): pale bloated skin shaded by its relief (dark
    folds, a highlight on every upper slope), bruises, red veins, sores with hot centres, two stitched scars;
    the sinew strands (outside the body's radius) are wet pink-red."""
    az, el, r = _dir(P)
    a = (az - AZB + pi) % (2 * pi) - pi
    h = core_relief(az, el)
    lit = np.clip((h - core_relief(az, el + 0.07)) * 1.4, 0, 1)
    shd = np.clip((h - core_relief(az, el - 0.07)) * 1.4, 0, 1)
    c = _lerp(np.tile(np.array(L(0.26, 0.07, 0.11), np.float32), (len(P), 1)), L(0.72, 0.52, 0.48), _sm(-0.5, 0.2, h))
    c = _lerp(c, L(0.90, 0.78, 0.72), 0.6 * _sm(0.3, 1.0, h))
    c = _lerp(c, L(0.46, 0.24, 0.42), 0.45 * _sm(0.0, 0.45, _noise(P, 1, 2.6)))            # bruises
    c = _lerp(c, L(0.80, 0.26, 0.22), 0.45 * _sm(0.0, 0.5, _noise(P, 2, 1.9) + 0.3 * _noise(P, 3, 6.0)))
    warp = np.stack([_noise(P, 4 + k, 6.0) for k in range(3)], 1) * 0.07
    c = _lerp(c, L(0.55, 0.05, 0.08), 0.8 * np.exp(-(_noise(P + warp, 8, 3.4) / 0.045) ** 2) * _sm(-0.3, 0.1, _noise(P, 9, 1.3)))
    c = _lerp(c, L(0.40, 0.08, 0.26), 0.6 * np.exp(-(_noise(P - warp, 10, 7.5) / 0.05) ** 2) * _sm(-0.1, 0.3, _noise(P, 11, 1.7)))
    c = _lerp(c, L(0.20, 0.04, 0.08), 0.65 * shd)
    c = _lerp(c, L(1.0, 0.90, 0.84), 0.40 * lit)
    n = _noise(P, 12, 5.5) + 0.3 * _noise(P, 13, 11.0)                                     # sores
    c = _lerp(c, L(0.34, 0.03, 0.06), 0.45 * _sm(0.26, 0.44, n))
    c = _lerp(c, L(0.70, 0.08, 0.08), 0.85 * _sm(0.42, 0.60, n))
    for e_s, a0, a1 in ((lambda x: ELB + 0.22 + 0.55 * x + 0.05 * np.sin(6 * x), -0.85, 0.75),       # stitched scars
                        (lambda x: ELB - 0.18 - 0.50 * x + 0.04 * np.sin(7 * x), 0.15, 0.95)):
        dist = np.abs(el - e_s(a))
        on = _sm(a0 - 0.1, a0, a) * _sm(a1 + 0.1, a1, a)
        c = _lerp(c, L(0.86, 0.60, 0.56), 0.6 * _sm(0.09, 0.03, dist) * on)
        c = _lerp(c, L(0.16, 0.03, 0.05), on * np.maximum(_sm(0.022, 0.008, dist), _sm(0.075, 0.055, dist) * (np.sin(a * 40) > 0.72)))
    c = c * (0.55 + 0.45 * _sm(-0.95, 0.1, np.sin(el)))[:, None]                           # its underside lies in the cup
    c = np.clip(c, 0, 1) ** 1.15
    wet = 0.5 + 0.5 * _noise(P, 14, 12.0)
    return _lerp(c, L(0.50, 0.09, 0.10), _sm(0.875, 0.895, r)) + (0.25 * _sm(0.875, 0.895, r) * _sm(0.6, 0.9, wet))[:, None]

def lining_rgb(P):
    """Linear colour of the inside of the sack: dark blood-soaked burlap under a web of pale membrane strands,
    darker blotches, paler where the cloth is dry near the hem of each flap."""
    az, el, r = _dir(P)
    c = _lerp(np.tile(np.array(L(0.32, 0.07, 0.07), np.float32), (len(P), 1)), L(0.56, 0.30, 0.24),
              _sm(0.0, 0.5, _noise(P, 21, 2.2) + 0.3 * _noise(P, 22, 8.0)))
    c = _lerp(c, L(0.13, 0.02, 0.03), 0.65 * _sm(0.05, 0.45, _noise(P, 23, 3.0)))
    c = c * (1 + 0.18 * _noise(P, 24, 36.0))[:, None]                                       # the weave
    warp = np.stack([_noise(P, 25 + k, 5.0) for k in range(3)], 1) * 0.08
    web = np.exp(-(_noise(P + warp, 28, 4.0) / 0.05) ** 2)
    c = _lerp(c, L(0.86, 0.52, 0.46), 0.7 * web * _sm(-0.25, 0.15, _noise(P, 29, 1.6)))     # membrane strands
    c = _lerp(c, L(0.60, 0.07, 0.08), 0.5 * np.exp(-(_noise(P - warp, 30, 8.0) / 0.05) ** 2))   # fine veins
    return np.clip(c, 0, 1) ** 1.2

INSIDE = {FLESHM: flesh_rgb, LININGM: lining_rgb}

def inside_texels(ob, R=2048):
    """Repaints the atlas texels of the INSIDE materials from their rest position."""
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    pos = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8)
    for t in range(T):          # the kit's rasterisation (bake_atlas), so the texels are the same ones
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
        pos[ys, xs] = np.stack([w0[m], w1[m], w2[m]], 1) @ co[tv[t]]
        mat[ys, xs] = tm[t]
    path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
    out = ((np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    n = 0
    for mi, fn in INSIDE.items():
        sel = mat == mi
        out[sel] = np.clip(fn(pos[sel]), 0, 1)
        n += int(sel.sum())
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
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(path)
    print('PAINT inside: %d texels' % n, flush=True)

_bake_atlas, _use_atlas = unitkit.bake_atlas, unitkit.use_atlas
def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    inside_texels(ob, R)
def use_atlas(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the inside texels again, without a new projection
        inside_texels(ob)
    _use_atlas(ob)
unitkit.bake_atlas, unitkit.use_atlas = bake_atlas, use_atlas

FLAP_AZ = [FA0 + 60 + 120 * i for i in range(3)]

def build(b):
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('sack', (0, 0, 0.4), (0, 0, 1.4), 'root')
    bone('core', (0, 0, 0.5), (0, 0, 1.5), 'root')
    for i, az in enumerate(FLAP_AZ):
        bone('flap%d' % i, sack_pt(D(az, degrees(ELS))), sack_pt(D(az, 40)), 'sack')
    hinge = sack_pt(TD(-62, 0))
    bone('ribs', hinge, hinge + Z * 0.5, 'flap1')
    cf = sack_pt(FD, -0.10)
    bone('face', cf, cf + FD * 0.4, 'flap0')
    ph = sack_pt(PD)
    bone('hand', ph, ph + PD * 0.25, 'flap0')
    ea, ee, wrist, elbow = claw_parts()
    bone('claw', wrist, wrist + ea * 0.4, 'flap2')
    bone('arm', elbow, elbow - Z * 0.8, 'claw')
    p0, ro, ta = hook_parts()
    bone('hook', p0, p0 - Z * 0.6, 'sack')
    shell(b)
    core(b)
    lining(b)
    straps(b)
    stitches(b)
    for d, r in PUSTULES:
        pustule(b, d, r)
    ribcage(b)
    claw(b)
    hook(b)
    face(b)
    small_hand(b)
    bat(b, BATL, -1)
    bat(b, BATR, 1)
    legs(b)
    hem(b)

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)
ALL = ('root', 'sack', 'core', 'flap0', 'flap1', 'flap2', 'ribs', 'face', 'hand', 'claw', 'arm', 'hook')

def RA(axis, deg):
    return Matrix.Rotation(radians(deg), 4, V(axis))

def tilt(az_deg, deg):
    """Tips something standing at azimuth az outward (its top away from the sack's axis)."""
    a = radians(az_deg)
    return Matrix.Rotation(radians(deg), 4, V((-sin(a), cos(a), 0)))

def Pz(az_deg, r, z):
    a = radians(az_deg)
    return V((r * cos(a), r * sin(a), z))

def full(fk, scales):
    """Every clip keys every bone, location included, so no clip inherits what another left behind."""
    out = {}
    for n in ALL:
        v = fk.get(n, (I4,))
        out[n] = (v[0], v[1] if len(v) > 1 else (0, 0, 0))
    sc = {'sack': 1.0, 'core': 1.0}
    sc.update(scales)
    return out, planted, sc

AZ_ARM, AZ_HOOK = degrees(atan2(ELD.y, ELD.x)), degrees(atan2(KD.y, KD.x))
N_ARM, N_HOOK = V((ELD.x, ELD.y, 0)).normalized(), V((KD.x, KD.y, 0)).normalized()
EE_F, EE_H = basis(FD)[1], basis(HD)[1]

NI = 48
def idle(f):
    """The sack breathes and sways, its thirds bulge one after the other, the rib cage rides the breath, the face
    pushes out against the cloth and turns, the small hand scratches, the bony fingers flex, both hooks swing."""
    ph = 2 * pi * f / NI
    fk = {}
    fk['sack'] = (Rx(radians(1.0) * sin(ph)) @ Ry(radians(1.3) * sin(ph + 1.3)),)
    for i, az in enumerate(FLAP_AZ):
        fk['flap%d' % i] = (tilt(az, 2.6 * max(0.0, sin(ph - i * 2.1)) ** 2),)
    fk['ribs'] = (RA(W_, -2.2 * (0.5 + 0.5 * sin(ph - 0.9))), Z * 0.012 * (0.5 + 0.5 * sin(ph - 0.6)))
    push = max(0.0, sin(ph)) ** 2
    fk['face'] = (RA(FD, 8 * sin(2 * ph)) @ RA(EE_F, 7 * sin(ph + 0.5)), FD * 0.075 * push)
    fk['hand'] = (RA(PD, 11 * sin(2 * ph + 1.0)), PD * 0.018 * (0.5 + 0.5 * sin(2 * ph)))
    fk['claw'] = (RA(EE_H, -4.0 * (0.5 + 0.5 * sin(ph + 2.0))),)
    fk['arm'] = (RA(N_ARM, 5 * sin(ph + 0.4)) @ tilt(AZ_ARM, 2.0 * (0.5 + 0.5 * sin(ph))),)
    fk['hook'] = (RA(N_HOOK, 8 * sin(ph + 1.6)) @ tilt(AZ_HOOK, 2.5 * (0.5 + 0.5 * sin(ph + 0.5))),)
    return full(fk, {'sack': 1 + 0.045 * sin(ph - 0.6), 'core': 1 + 0.02 * sin(ph - 0.6)})

NH = 24
BURST = 10
FLAP_END = (60, 68, 62)
FLAP_T0 = (BURST + 1.0, BURST, BURST + 0.6)
def hatch(f):
    """Frames 0-10 the sack swells and shakes, its seams gape, the face and the small hand thrash and the bony
    fingers lose their grip; at 10 the seams tear: the three thirds fall open like petals, the rear one swinging
    the rib cage up and back like a lid, hooks and arm are flung outward, and the glowing body rises inside."""
    fk = {}
    pre = [(0, 0, 's'), (4, 0.5, 's'), (6, 0.38, 's'), (BURST, 1, 'i')]
    swell = curve(pre, f)
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 5, 0, 'o')], f)
    fk['sack'] = (Ry(radians(4.0) * shake * sin(f * 2.6)) @ Rx(radians(3.4) * shake * sin(f * 3.4 + 1)),)
    for i, az in enumerate(FLAP_AZ):
        t0 = FLAP_T0[i]
        op = curve([(t0, 0, 's'), (t0 + 4, 1.12, 'o'), (t0 + 7, 0.94, 's'), (t0 + 10, 1, 's')], f)
        fk['flap%d' % i] = (tilt(az, 10 * swell * (1 + 0.3 * sin(f * 2.2 + i)) + FLAP_END[i] * op), Pz(az, 0.10 * op, -0.10 * op))
    lid = curve([(BURST, 0, 's'), (BURST + 5, 1.15, 'o'), (BURST + 9, 0.92, 's'), (NH, 1, 's')], f)
    fk['ribs'] = (RA(W_, -(6 * shake * (1 + sin(f * 2.4)) + 24 * lid)), Z * 0.03 * shake)
    fk['face'] = (RA(FD, 15 * shake * sin(f * 2.3)) @ RA(EE_F, 9 * shake * sin(f * 1.7)), FD * 0.11 * shake)
    fk['hand'] = (RA(PD, 24 * shake * sin(f * 2.9)), PD * 0.035 * shake)
    fk['claw'] = (RA(EE_H, -16 * swell), HD * 0.03 * swell)
    sw = curve([(BURST, 0, 's'), (BURST + 4, 1, 'o'), (BURST + 8, -0.3, 's'), (BURST + 12, 0.25, 's'), (NH, 0.1, 's')], f)
    fk['arm'] = (tilt(AZ_ARM, 26 * sw + 3 * shake * sin(f * 2.6)) @ RA(N_ARM, 7 * shake * sin(f * 2.1)),)
    fk['hook'] = (tilt(AZ_HOOK, 40 * sw + 4 * shake * sin(f * 2.8)) @ RA(N_HOOK, 8 * shake * sin(f * 2.2)),)
    rise = curve([(BURST, 0, 's'), (BURST + 5, 1, 'o'), (NH, 0.85, 's')], f)
    fk['core'] = (Rz(radians(28) * rise), (0, 0, 0.12 * rise))
    return full(fk, {
        'sack': 1 - 0.13 * curve(pre + [(BURST + 4, 0.2, 'o'), (NH, 0.1, 's')], f),
        'core': 1 - 0.04 * swell * (f <= BURST) + curve([(BURST, 0, 's'), (BURST + 4, 0.17, 'o'), (BURST + 9, 0.08, 's'), (NH, 0.11, 's')], f)})

# ------------------------------------------------------------------ the burst: red light out of the tearing seams
FXC = (1.0, 0.05, 0.04)
HOT = (1.0, 0.32, 0.16)
FB0 = BURST + 1.0
CEN = C + Z * 0.25
XL = V(GAME_VIEW)

def ray(i):
    """A ray shooting out of the tearing sack, fanned in the plane that faces the camera."""
    a = radians(i * 36 + 12)
    dirv = (W_ * cos(a) + Z * sin(a) + XL * 0.45).normalized()
    ln = 1.5 if i % 2 else 1.0

    def seg(f):
        u = max(0.0, (f - FB0) / 3.5)
        return CEN + dirv * (0.45 + 0.6 * u), CEN + dirv * (0.75 + ln * u ** 0.7)
    return dict(seg=seg, window=(FB0, FB0 + 3.5), reach=0.9, sparks=0.09, fade=4.5, color=HOT, spark_size=1.5)

def ring(i, f0, z, rmax, life, n=16):
    """One arc of a ring of light spreading from the sack."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.55 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = radians(i * 360 / n - 180 / n - 0.4), radians(i * 360 / n + 180 / n + 0.4)
        zz = z + 0.2 * u
        return V((cos(a0) * r, sin(a0) * r, zz)), V((cos(a1) * r, sin(a1) * r, zz))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.22, fade=4.5)

def mote(i):
    """Embers thrown up out of the opening, hanging in the air."""
    a = radians(i * 67 + 10)
    r = 0.45 + 0.7 * ((i * 37) % 10) / 10
    f0 = FB0 + 0.5 + (i % 4)

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = CEN + V((cos(a) * r * u, sin(a) * r * u, 0.5 + 1.1 * u - 0.5 * u * u))
        return p - Z * 0.05, p + Z * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0)

FX = dict(clip='Hatch', color=FXC,
          trails=[ray(i) for i in range(10)] + [ring(i, FB0, 1.35, 1.5, 6.0) for i in range(16)]
          + [ring(i, FB0 + 4, 1.9, 1.0, 5.0) for i in range(16)] + [mote(i) for i in range(8)])

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels: the stock one would also bloom the lit pale cloth and bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.3)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.35), (16, 0.4), (40, 0.3)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

UNIT = dict(
    slug='blighted_bloater_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blighted_bloater_shroud_idle.png',
    describe='a big round burlap burial sack with stitched seams and glowing red pustules, bound with red leather straps with iron buckles meeting in an iron ring, a rib cage clamped over its top, a skeletal hand gripping a pustule on its flank with the forearm hanging down holding an iron hook, a second iron hook on the other side, a ghoul face with glowing red eyes and a small pink hand pressing out through torn cloth, two iron bat ornaments on top, skeletal legs and a tattered hem below',
    paint_style='coarse grey-beige burlap with folds, dark stitched seams with tan thread and torn bloody holes, glossy glowing red pustules with bright highlights and blood drips, ivory bones with brown shading, red-brown leather straps with dark steel buckles, rivets and ring, dark steel hooks and bat ornaments, a dark hollow face with glowing red eyes and small teeth, a pale pink clawed hand.',
    materials=MATS,
    build=build,
    limb_bones=('arm', 'hook'),
    legs=[],
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
    fx=FX,
)
if __name__ == '__main__':
    run(UNIT, __file__)
