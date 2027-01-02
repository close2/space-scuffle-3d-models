"""Plague Mortar Shroud (crimson coven morph stage): a bone juggernaut sewn into an egg of grey shroud cloth,
bound with red rune belts and studded iron bands, bristling with bone spikes, the iron mortar barrel already
grown out through the torn top. Immobile: clips are Idle (loop) and Hatch (the front seam rips, the halves gape,
the barrel thrusts up and the horned skull pushes out).
Run: ../kit/unit.sh necro_mortar_shroud nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *
from math import exp, atan2
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inside
from inside import noise, sm, lerp, flat, veins

MATS = [
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='Iron', rough=0.42, coat=0.15, metallic=0.55),
    dict(name='Glow', color=L(1.0, 0.13, 0.07), emit=1.5, rough=0.4),
    dict(name='Leather', rough=0.6, coat=0.1),
    dict(name='Bone', rough=0.4, coat=0.3),
    dict(name='Flesh', rough=0.5, coat=0.3),
    dict(name='SeamGlow', color=L(0.80, 0.11, 0.07), emit=0.7, rough=0.5),   # the red line under the stitches: dimmer than the runes
    dict(name='Ember', rough=0.6, coat=0.0, emit=0.7, paint=False),            # molten parts: glow with a vertex-colour pattern
    # the inside of the sack and the sinews across the split: no paint view sees them, TEXELS writes their texels
    dict(name='Lining', rough=0.65, coat=0.25, emit=0.10, paint=False),
]
CLOTH, IRONM, GLOWM, LEATHER, BONEM, FLESH, SEAMM, EMBERM, LININGM = range(9)
NEW = []    # charts added after the paint was baked: build() tucks them into empty atlas space
PART = {}   # vertex index ranges: core, core1, thr

# vertex colours are tuned to the painted atlas: the faces no paint view sees (rear left, inside) keep them
C_LIGHT, C_SHADE, C_SLATE = L(0.66, 0.62, 0.53), L(0.42, 0.39, 0.35), L(0.40, 0.41, 0.44)
C_STAIN, C_INNER = L(0.52, 0.22, 0.17), L(0.15, 0.06, 0.06)
RED, RED_D = L(0.55, 0.14, 0.12), L(0.33, 0.08, 0.08)
IRON, IRON_L, IRON_D = L(0.30, 0.30, 0.33), L(0.56, 0.56, 0.60), L(0.15, 0.15, 0.17)
IVORY, IVORY_D = L(0.88, 0.81, 0.62), L(0.60, 0.47, 0.32)
THREAD = L(0.86, 0.70, 0.46)
HIDE, HIDE_L = L(0.20, 0.15, 0.17), L(0.42, 0.26, 0.24)
FXC = L(1.0, 0.14, 0.07)
MOLT_D, MOLT_L = L(0.30, 0.03, 0.03), L(1.0, 0.27, 0.07)

def molten(t, th, co):
    """Veined ember pattern for the glowing parts that no paint view sees."""
    return mix(MOLT_D, MOLT_L, ss(-0.5, 0.9, sin(7 * th + 4 * sin(23 * t)) * cos(17 * t + 2 * th)))

# ------------------------------------------------------------------ shape
CAM = atan2(GAME_VIEW[1], GAME_VIEW[0])   # azimuth of the game camera; image-right is CAM + x
ZC, RMAX, HB, HT = 0.95, 1.05, 1.05, 1.45   # the egg: widest at ZC, cut flat at the ground, open at the top
# binding rings: (centre height, tilt, azimuth of the high point, kind)
R_COLLAR = (1.93, 0.20, CAM + pi + 0.2, 'iron')
R_BELT1 = (1.45, 0.30, CAM - pi / 2, 'red')
R_IRON = (0.95, 0.03, CAM, 'iron')
R_BELT2 = (0.55, 0.14, CAM + pi / 2 + 0.3, 'red')
R_FOOT = (0.20, 0.02, CAM, 'iron')
RINGS = [R_COLLAR, R_BELT1, R_IRON, R_BELT2, R_FOOT]
STRAP_TH = CAM + 0.95                     # the vertical rune strap on the image-right flank

def adiff(a, b):
    return (a - b + pi) % (2 * pi) - pi

def out(az, r, z=0.0):
    return V((r * cos(az), r * sin(az), z))

def prof(z):
    s = (z - ZC) / (HT if z > ZC else HB)
    return RMAX * max(1 - abs(s) ** 2.1, 1e-5) ** (1 / 2.0)

def rim(th):
    """Height of the torn top edge of the cloth: high behind the barrel, scooped low toward the camera."""
    return 2.27 - 0.36 * exp(-(adiff(th, CAM + 0.2) / 0.7) ** 2) + 0.025 * sin(7 * th) + 0.015 * sin(13 * th + 1)

def ring_z(ring, th):
    return ring[0] + ring[1] * cos(th - ring[2])

def fold(th, z):
    return 0.034 * sin(3 * th + 4.5 * z + 1) + 0.020 * sin(7 * th - 6 * z) + 0.010 * sin(13 * th + 9 * z + 2)

def cinch(th, z):
    c = sum(0.036 * exp(-((z - ring_z(r, th)) / 0.10) ** 2) for r in RINGS)
    return c + 0.03 * exp(-(adiff(th, STRAP_TH) / 0.07) ** 2) * ss(1.85, 1.6, z)

def S(th, z, off=0.0):
    """Point on the cloth at azimuth th and height z (off pushes radially; see Sn for the true normal)."""
    r = prof(z)
    R = r * (1 + fold(th, z)) - cinch(th, z) + off
    return V((R * cos(th), R * sin(th), z))

def Sn(th, z, off=0.0):
    """(point pushed off along the normal, normal, tangent around, tangent up) on the cloth."""
    e = 2e-3
    a, c = S(th + e, z) - S(th - e, z), S(th, z + e) - S(th, z - e)
    n = a.cross(c).normalized()
    return S(th, z) + n * off, n, a.normalized(), c.normalized()

def seam(z):
    return CAM - 0.04 + 0.05 * sin(4 * z + 0.5)

def piece_at(th, z):
    return 'shellA' if adiff(th, seam(z)) >= 0 else 'shellB'

# lumps that push the cloth out from inside: (bone, azimuth, height, owner piece)
LUMPS = [('stirA', CAM + 0.45, 0.78, 'shellA'), ('stirB', CAM - 0.70, 1.22, 'shellB')]
LUMP_P = {n: S(th, z) for n, th, z, _ in LUMPS}
LUMP_N = {n: V((cos(th), sin(th), 0)) for n, th, z, _ in LUMPS}

def weights(piece, co):
    w = [(n, 0.9 * exp(-((V(co) - LUMP_P[n]).length / 0.30) ** 2)) for n, _, _, own in LUMPS if own == piece]
    return [(piece, 1 - sum(x for _, x in w))] + w

def wt(piece):
    return lambda t, co: weights(piece, co)

def rigid(piece, centre):
    w = weights(piece, centre)
    return lambda t, co: w

def rg(th, z):
    return rigid(piece_at(th, z), S(th, z))

def patch(b, P, nu, nv, color, bone, mat, ring=False, size=(1.0, 1.0)):
    """A grid surface P(u, v) -> point, u and v in 0..1; ring=True closes it in u."""
    b.charts.append([size[0], size[1], []])
    cols = nu if ring else nu + 1
    vs = []
    for j in range(nv + 1):
        for i in range(cols):
            u, v = i / nu, j / nv
            co = P(u, v)
            vs.append(b.vert(co, color(u, v, co), bone, v))
    for j in range(nv):
        for i in range(nu):
            i1 = (i + 1) % cols
            q = [(i, j), (i1, j), (i1, j + 1), (i, j + 1)]
            uv = [((i + di) / nu, (j + dj) / nv) for di, dj in ((0, 0), (1, 0), (1, 1), (0, 1))]
            b.face([vs[jj * cols + ii] for ii, jj in q], [(u * size[0] / 0.5, v * size[1] / 0.5) for u, v in uv],
                   mat, [(u * size[0], v * size[1]) for u, v in uv])

def cloth(th, z, edge=1.0):
    """Cloth colour: light on the swells, shaded in the folds and under the bindings, stained along the split."""
    c = mix(C_LIGHT, C_SHADE, ss(0.03, -0.05, fold(th, z)))
    c = mix(c, C_SHADE, min(1.0, cinch(th, z) / 0.03) * 0.55)
    c = mix(c, C_SLATE, ss(0.7, 0.0, z) * 0.6)
    c = mix(c, C_STAIN, ss(0.16, 0.0, edge) * 0.7)
    c = mix(c, C_SHADE, ss(0.10, 0.0, rim(th) - z) * 0.6)
    return mix(c, C_LIGHT, 0.10 * sin(23 * th + 31 * z))

def build_shell(b):
    for name, sg in (('shellA', 1), ('shellB', -1)):
        def at(u, v, off=0.0):
            th0 = seam(1.0) + sg * (0.012 + u * (pi - 0.012))
            z = v * rim(th0)
            th = seam(z) + sg * (0.012 + u * (pi - 0.012))
            return th, z
        patch(b, lambda u, v: S(*at(u, v)), 22, 26,
              lambda u, v, co: cloth(*at(u, v), edge=u * pi), wt(name), CLOTH, size=(3.2, 2.2))
        def lin(u, v):
            # pleats sewn into the inside, flat at the split, at the torn rim and on the ground
            th, z = at(u, v)
            pleat = (0.5 + 0.5 * sin(14 * th + 2 * sin(3 * z))) ** 2 * ss(0.0, 0.12, u) * ss(1.0, 0.85, v) * ss(0.0, 0.1, v)
            return Sn(th, z, -0.035 - 0.045 * pleat)[0]
        patch(b, lin, 22, 14, lambda u, v, co: mix(L(0.30, 0.10, 0.09), C_INNER, v * 0.6), wt(name), LININGM, size=(0.8, 0.5))   # the chart of the former plain lining
    # frayed flaps hanging from the torn rim toward the camera
    for dth, dz, w in ((-0.55, 0.16, 0.07), (-0.12, 0.20, 0.09), (0.38, 0.15, 0.07), (0.85, 0.13, 0.06), (-1.0, 0.11, 0.05)):
        th = CAM + 0.2 + dth
        z = rim(th) - 0.03
        p0, n, _, _ = Sn(th, z, 0.0)
        p1, p2 = Sn(th + 0.03, z - dz * 0.5, 0.05)[0], Sn(th + 0.05, z - dz, 0.035)[0]
        b.tube([p0, p1, p2], [(w, 0.007), (w * 0.8, 0.007), (w * 0.2, 0.004)], rg(th, z),
               lambda t, th_, co: mix(C_LIGHT, C_SHADE, 0.2 + 0.7 * t), up=n, n=6, k=5, capk=2.0, mat=CLOTH)

def build_threads(b):
    """Sinews inside the sack: a few across the split from half to half, more from each half to the beast. They are
    short and hidden while the sack is shut and are drawn out when it gapes (each end follows its own bone)."""
    PART['thr'] = len(b.bm.verts)
    col = lambda t, th, co: mix(L(0.86, 0.50, 0.42), L(0.60, 0.10, 0.08), ss(0.0, 0.5, abs(2 * t - 1)))

    def string(a, e, ba, be, r=0.011):
        b.tube([a, a.lerp(e, 0.33), a.lerp(e, 0.67), e], [r * 1.8, r, r, r * 1.8], lambda t, co: [(ba, 1 - t), (be, t)], col,
               n=3, mat=LININGM, capk=0.3)
        NEW.append(b.charts[-1])
    for z0, z1 in ((0.55, 0.70), (1.05, 0.92), (1.42, 1.55)):
        string(Sn(seam(z0) + 0.05, z0, -0.03)[0], Sn(seam(z1) - 0.05, z1, -0.03)[0], 'shellA', 'shellB')
    for sg, bn in ((1, 'shellA'), (-1, 'shellB')):
        for dth, z, zc in ((0.55, 0.50, 0.62), (0.9, 1.00, 0.95), (0.45, 1.35, 1.20), (1.5, 0.75, 0.80)):
            th = seam(z) + sg * dth
            string(Sn(th, z, -0.05)[0], out(th, 0.60 * prof(zc) * 0.9, zc), bn, 'core')

# ------------------------------------------------------------------ bindings
def strip(b, path, m, w, h, color, bone, mat, off=0.0, nu=6):
    """A flat band lying on the cloth along path(v) -> (th, z): half-width w, half-thickness h."""
    def P(u, v):
        th, z = path(v)
        p, n, _, _ = Sn(th, z)
        d = (S(*path(min(v + 0.01, 1.0))) - S(*path(max(v - 0.01, 0.0)))).normalized()
        cx, cy = cos(2 * pi * u), sin(2 * pi * u)
        return p + n * (off + h + copysign(abs(cy) ** 0.5, cy) * h) + n.cross(d) * copysign(abs(cx) ** 0.5, cx) * w
    patch(b, P, nu, m, color, bone, mat, ring=True, size=(4 * w, 1.0))

def band_color(c0, c1):
    return lambda u, v, co: mix(c1, c0, ss(0.1, 0.8, sin(2 * pi * u)))

def stud(b, th, z, r=0.05, h=0.075):
    p, n, _, _ = Sn(th, z, 0.03)
    b.tube([p, p + n * h], [r, r * 0.08], rg(th, z), lambda t, th_, co: mix(IRON, IRON_L, t), n=4, mat=IRONM,
           capk=0.3)

GLYPHS = [
    [(-1, -1, 1, 1), (-1, 1, 1, -1)], [(0, -1, 0, 1), (0, 1, 1, 0.1)], [(-1, -1, 0, 1), (0, 1, 1, -1)],
    [(-1, 1, 1, 1), (0, 1, 0, -1)], [(-1, 0, 1, 0), (0, -1, 0, 1)], [(-1, 1, 0, 0), (0, 0, -1, -1), (0, 0, 1, 0)],
    [(-0.6, -1, -0.6, 1), (-0.6, 0, 0.8, 1), (-0.6, 0, 0.8, -1)], [(-1, -1, 1, -1), (0, -1, 0, 1)],
]

def glyph(b, th, z, i, s=0.05, off=0.040):
    """A glowing rune of two or three strokes, lying on a belt at (th, z)."""
    p, n, tu, tv = Sn(th, z, off)
    w = rg(th, z)
    for x0, y0, x1, y1 in GLYPHS[i % len(GLYPHS)]:
        b.tube([p + tu * x0 * s * 0.8 + tv * y0 * s, p + tu * x1 * s * 0.8 + tv * y1 * s], [(0.015, 0.006)] * 2, w,
               FXC, n=4, up=n, mat=GLOWM, capk=0.5)

def build_bindings(b):
    for ring in RINGS:
        iron = ring[3] == 'iron'
        for sg, name in ((1, 'shellA'), (-1, 'shellB')):
            t0 = seam(ring[0])
            def path(v, sg=sg, t0=t0, ring=ring):
                th = t0 + sg * (0.02 + v * (pi - 0.02))
                return th, ring_z(ring, th)
            strip(b, path, 20, 0.090 if iron else 0.082, 0.018,
                  band_color(IRON, IRON_D) if iron else band_color(RED, RED_D), wt(name), IRONM if iron else LEATHER)
    # pyramid studs on the iron bands
    for ring, k in ((R_IRON, 16), (R_FOOT, 12), (R_COLLAR, 10)):
        for i in range(k):
            th = CAM + 0.17 + 2 * pi * i / k
            if abs(adiff(th, STRAP_TH)) > 0.12:
                stud(b, th, ring_z(ring, th))
    # runes on the red belts, on the half the camera sees and a little beyond
    gi = 0
    for ring, lo, hi in ((R_BELT1, -0.35, 1.75), (R_BELT2, -1.5, 1.7)):
        th = CAM + lo
        while th < CAM + hi:
            if abs(adiff(th, STRAP_TH)) > 0.16 and abs(adiff(th, seam(ring[0]))) > 0.12 and abs(adiff(th, CAM - 0.12)) > 0.13:
                glyph(b, th, ring_z(ring, th), gi)
                gi += 3
            th += 0.21 if gi % 2 else 0.25
    # the vertical rune strap on the right flank, with a coffin-shaped iron sigil plate where it crosses belt 1
    strip(b, lambda v: (STRAP_TH + 0.03 * sin(3 * v), 0.10 + 1.70 * v), 18, 0.082, 0.018, band_color(RED, RED_D),
          wt('shellA'), LEATHER, off=0.03)
    zs = ring_z(R_BELT1, STRAP_TH)
    for i, z in enumerate((0.36, 0.72, 0.80, 1.60, 1.72)):
        if abs(z - zs) > 0.3 and min(abs(z - ring_z(r, STRAP_TH)) for r in RINGS) > 0.13:
            glyph(b, STRAP_TH + 0.03 * sin(3 * (z - 0.1) / 1.70), z, i * 5 + 1, off=0.070)
    p, n, tu, tv = Sn(STRAP_TH + 0.02, zs, 0.06)
    w = rg(STRAP_TH, zs)
    b.tube([p - tv * 0.26, p - tv * 0.06, p + tv * 0.16, p + tv * 0.26], [(0.06, 0.02), (0.11, 0.024), (0.13, 0.024), (0.06, 0.02)],
           w, lambda t, th_, co: mix(IRON_D, IRON_L, ss(0.55, 1.0, abs(cos(th_)))), up=n, n=8, e=4.0, mat=IRONM, capk=0.3)
    q = p + n * 0.028
    b.blob(q + tv * 0.05, tu * 0.045, 0.045, 0.008, w, FXC, up=n, n=8, k=4, mat=GLOWM)
    for x0, y0, x1, y1 in ((0, -0.15, 0, 0.0), (-0.045, -0.08, 0.045, -0.08), (0, 0.10, 0, 0.17), (-0.04, 0.135, 0.04, 0.135)):
        b.tube([q + tu * x0 + tv * y0, q + tu * x1 + tv * y1], [(0.013, 0.006)] * 2, w, FXC, n=4, up=n, mat=GLOWM)
    # the iron-framed rune panel arching over the upper left, from a studded clasp on belt 1 up to the rim
    def arch(v):
        return CAM - 1.02 + 0.52 * v ** 1.3, ring_z(R_BELT1, CAM - 1.02) + 0.04 + 0.36 * sin(v * pi / 2)
    strip(b, arch, 12, 0.095, 0.020, band_color(IRON_L, IRON_D), wt('shellB'), IRONM, off=0.012)
    strip(b, arch, 12, 0.060, 0.012, lambda u, v, co: RED_D, wt('shellB'), LEATHER, off=0.040, nu=4)
    for i, v in enumerate((0.2, 0.42, 0.64, 0.86)):
        glyph(b, *arch(v), i * 3 + 2, s=0.038, off=0.068)
    for th, ring in ((CAM - 1.02, R_BELT1), (CAM - 0.50, R_IRON), (CAM - 1.15, R_BELT2), (CAM + 0.38, R_IRON)):
        z = ring_z(ring, th)
        p, n, tu, tv = Sn(th, z, 0.035)
        b.blob(p, tu * 0.13, 0.13, 0.024, rg(th, z), lambda t, th_, co: mix(IRON_D, IRON_L, ss(0.5, 1.0, abs(cos(th_)))),
               up=n, n=8, k=4, e=5.0, mat=IRONM)
        stud(b, th, z, 0.06, 0.10)
    # the buckle of belt 1
    th = CAM - 0.55
    z = ring_z(R_BELT1, th)
    p, n, tu, tv = Sn(th, z, 0.045)
    for o in (-0.105, 0.105):
        b.tube([p + tv * o - tu * 0.08, p + tv * o + tu * 0.08], [0.02] * 2, rg(th, z), IRON_L, n=5, mat=IRONM)
    for o in (-0.08, 0.08):
        b.tube([p + tu * o - tv * 0.105, p + tu * o + tv * 0.105], [0.02] * 2, rg(th, z), IRON_L, n=5, mat=IRONM)

def seam_line(b, pts, m, piece=None):
    """A glowing stitched seam through (azimuth from the camera, height) control points."""
    path = cr([V((x, z)) for x, z in pts], m)
    P = [Sn(CAM + q.x, q.y, 0.004) for q in path]
    pc = piece or piece_at(CAM + path[m // 2].x, path[m // 2].y)
    b.tube([p for p, _, _, _ in P], [0.010] * m, wt(pc), FXC, n=4, mat=SEAMM, capk=0.3)
    for i in range(1, m - 1, 2):
        p, n = P[i][0], P[i][1]
        sd = n.cross((P[i + 1][0] - P[i - 1][0]).normalized())
        b.tube([p - sd * 0.055, p + n * 0.024, p + sd * 0.055], [0.010] * 3, rigid(pc, p), THREAD, n=4, mat=BONEM,
               capk=0.3)

def build_seams(b):
    seam_line(b, [(seam(z) - CAM + 0.02, z) for z in (0.32, 0.75, 1.2, 1.55, 1.82)], 19, 'shellA')
    seam_line(b, [(-0.42, 1.98), (-0.36, 1.72), (-0.42, 1.32), (-0.62, 1.12), (-0.98, 1.08)], 15)
    seam_line(b, [(0.78, 1.95), (0.55, 1.62), (0.32, 1.30), (0.12, 1.16)], 11)
    seam_line(b, [(-0.85, 0.80), (-0.58, 0.40), (-0.34, 0.33), (-0.14, 0.12)], 11)
    seam_line(b, [(0.15, 0.78), (0.42, 0.36), (0.78, 0.32)], 9)

def spike(b, th, z, ln, r=0.058, lift=0.45):
    p, n, _, _ = Sn(th, z, -0.015)
    d = (n + Z * lift).normalized()
    b.tube([p, p + n * ln * 0.48 + Z * lift * ln * 0.10, p + d * ln], [r, r * 0.66, r * 0.07], rg(th, z),
           lambda t, th_, co: mix(IVORY_D, IVORY, ss(0.0, 0.45, t)), n=5, k=5, capk=1.5, mat=BONEM)

def build_bones(b):
    # bone spikes through the cloth, in four staggered rows
    for z0, k, ln, ph in ((1.74, 7, 0.28, 0.5), (1.22, 9, 0.34, 0.15), (0.74, 9, 0.32, 0.6), (0.37, 8, 0.26, 0.3)):
        for i in range(k):
            th = CAM + ph + 2 * pi * i / k
            z = z0 + 0.05 * sin(5 * i + z0 * 7)
            if abs(adiff(th, STRAP_TH)) < 0.14 or abs(adiff(th, CAM - 0.1)) < 0.22 or z > rim(th) - 0.12:
                continue
            spike(b, th, z, ln * (0.85 + 0.3 * ((i * 7) % 5) / 4), lift=0.5 if z0 > 0.5 else -0.1)
    # the spine bone sewn onto the front: three stacked spurs rising from a knuckle, one hanging below
    th = CAM - 0.13
    w = rigid('shellB', S(th, 0.6))
    for z0, z1, r in ((0.98, 1.40, 0.072), (1.30, 1.68, 0.062), (1.58, 1.92, 0.052)):
        p0, n, tu, tv = Sn(th, z0, 0.045)
        p1 = Sn(th, z1, 0.10)[0]
        b.tube([p0, p0.lerp(p1, 0.25) + n * 0.03, p0.lerp(p1, 0.6) + n * 0.02, p1], [r * 0.8, r, r * 0.7, r * 0.08], w,
               lambda t, th_, co: mix(IVORY_D, IVORY, ss(0.0, 0.5, t)), n=6, k=7, capk=1.5, mat=BONEM)
    p, n, tu, tv = Sn(th, 0.96, 0.05)
    b.blob(p, tu * 0.09, 0.09, 0.065, w, IVORY, up=n, n=7, k=5, mat=BONEM)
    p0, p1 = Sn(th, 0.46, 0.05)[0], Sn(th, 0.14, 0.12)[0]
    b.tube([p0, p0.lerp(p1, 0.4) + n * 0.03, p1], [0.05, 0.045, 0.004], w,
           lambda t, th_, co: mix(IVORY_D, IVORY, ss(0.0, 0.5, t)), n=6, k=6, capk=1.5, mat=BONEM)

def build_badge(b):
    """The coven badge on the iron band: a small skeleton with bat wings."""
    th = CAM + 0.70
    z = ring_z(R_IRON, th)
    p, n, tu, tv = Sn(th, z, 0.087)
    w = rg(th, z)
    b.blob(p + tv * 0.1885 + n * 0.029, tv * 0.1015, 0.0899, 0.087, w, IVORY, up=n, n=8, k=6, mat=BONEM)          # skull
    for sg in (1, -1):
        b.blob(p + tv * 0.1958 + tu * sg * 0.0377 + n * 0.0986, tu * 0.0232, 0.0232, 0.0174, w, IRON_D, up=n, n=5, k=3, mat=IRONM)
    b.tube([p + tv * 0.0725, p - tv * 0.145], [(0.0841, 0.0508), (0.0609, 0.0435)], w,                               # ribs
           lambda t, th_, co: mix(IVORY, HIDE, ss(0.2, 0.6, sin(t * 26))), up=n, n=8, k=10, mat=BONEM)
    b.blob(p - tv * 0.2175, tu * 0.0653, 0.0653, 0.0435, w, IVORY_D, up=n, n=6, k=4, mat=BONEM)                   # pelvis
    for sg in (1, -1):
        pts = [p + tv * 0.058 + tu * sg * 0.058, p + tv * 0.1885 + tu * sg * 0.232 + n * 0.0145, p + tv * 0.0435 + tu * sg * 0.406 - n * 0.0435]
        b.tube(pts, [(0.0435, 0.0145), (0.1232, 0.0145), (0.0174, 0.0087)], w,
               lambda t, th_, co: mix(L(0.34, 0.27, 0.32), L(0.58, 0.46, 0.50), ss(0.3, 1.0, abs(cos(th_)))), up=n, n=6, k=6, capk=2.0, mat=FLESH)
        b.tube([pts[0], pts[1] + tv * 0.0508, pts[2]], [0.0203, 0.0174, 0.0072], w, IVORY_D, n=4, k=5, mat=BONEM)

# ------------------------------------------------------------------ the juggernaut inside
FWD = out(CAM + 0.05, 1.0)                      # the beast is curled upright, its skull toward the split
SIDE = out(CAM + 0.05 + pi / 2, 1.0)
B0 = out(CAM + pi, 0.10)                        # axis of the mortar barrel
SKULL_C = FWD * 0.56 + Z * 1.30
BARREL = [(0.31, 1.56), (0.31, 1.69), (0.225, 1.72), (0.225, 2.02), (0.265, 2.04), (0.265, 2.15), (0.225, 2.17), (0.225, 2.48), (0.3, 2.51), (0.31, 2.73), (0.27, 2.78), (0.175, 2.78), (0.165, 2.44)]

def build_core(b):
    k = 15
    zs = [0.06 + 1.66 * i / (k - 1) for i in range(k)]

    def crack(t, th):
        # the burning chest behind the ribs (the tube's th = pi/2 faces FWD), and a few embers down the back
        return (sin(th) > 0.25 and 0.16 < t < 0.80) or sin(5 * th + 3.0 * sin(9 * t) + 2) * sin(11 * t) > 0.86
    PART['core'] = len(b.bm.verts)
    b.tube([(0, 0, z) for z in zs], [0.60 * prof(z) * (1 - 0.45 * ss(1.2, 1.72, z)) for z in zs], 'core',
           lambda t, th, co: molten(t, th, co) if crack(t, th) else mix(IRON_D, mix(HIDE_L, IRON, 0.5), 0.5 + 0.5 * sin(9 * th + 14 * t)),
           n=16, up=FWD, mat=lambda t, th: EMBERM if crack(t, th) else FLESH, capk=0.3,
           mod=lambda t, th: 1 + 0.05 * sin(t * 62) * ss(0.72, 0.80, t))
    PART['core1'] = len(b.bm.verts)
    # ribs clasping the body from the spine at the back, open toward the skull
    for i, z in enumerate((0.45, 0.68, 0.91, 1.14, 1.37)):
        R = 0.60 * prof(z) * (1 - 0.45 * ss(1.2, 1.72, z)) + 0.035
        for sg in (1, -1):
            ths = [CAM + 0.05 + pi + sg * (0.10 + 2.78 * j / 9) for j in range(10)]
            b.tube([out(a, R * (1 + 0.04 * sin(j * 0.35 * pi)), z + 0.13 * (1 - j / 9) ** 2 - 0.06) for j, a in enumerate(ths)],
                   [0.055] * 8 + [0.045, 0.02], 'core', lambda t, th, co: mix(IVORY, IVORY_D, ss(0.3, -0.8, cos(th))),
                   n=5, up=Z, mat=BONEM, capk=1.0)
    # four folded legs: bony knees drawn up against the flanks
    for az in (CAM + 0.80, CAM - 0.70, CAM + 2.25, CAM - 2.2):
        hip, knee, foot = out(az, 0.46, 1.00), out(az, 0.76, 1.42), out(az + 0.12, 0.74, 0.16)
        b.tube([hip, knee], [0.11, 0.08], 'core', mix(IVORY_D, IRON, 0.25), n=6, mat=BONEM)
        b.tube([knee, knee.lerp(foot, 0.5) + out(az, 0.03), foot], [0.08, 0.06, 0.07], 'core',
               lambda t, th, co: mix(IVORY, IVORY_D, t), n=6, k=5, mat=BONEM)
        b.blob(knee, (0, 0, 0.10), 0.11, 0.11, 'core', IVORY, n=6, k=5, mat=BONEM)
        b.tube([foot, foot + out(az, 0.14, -0.13)], [0.07, 0.008], 'core', IRON_L, n=5, mat=IRONM, capk=1.0)

def build_skull(b):
    c = SKULL_C
    b.blob(c, FWD * 0.26 - Z * 0.09, 0.18, 0.165, 'skull', lambda t, th, co: mix(IVORY, IVORY_D, ss(0.6, 0.0, t)),
           up=Z, n=10, k=8, mat=BONEM)
    b.blob(c + FWD * 0.14 - Z * 0.17, FWD * 0.15 - Z * 0.03, 0.115, 0.05, 'skull', IVORY_D, up=Z, n=8, k=5, mat=BONEM)
    for sg in (1, -1):
        b.blob(c + FWD * 0.10 + SIDE * sg * 0.10 + Z * 0.05, FWD * 0.04, 0.055, 0.048, 'skull', FXC, up=Z, n=6, k=4, mat=GLOWM)
        h0 = c - FWD * 0.08 + SIDE * sg * 0.12 + Z * 0.09
        b.tube([h0, h0 + SIDE * sg * 0.20 + Z * 0.12, h0 + SIDE * sg * 0.25 - FWD * 0.08 + Z * 0.40],
               [0.07, 0.055, 0.006], 'skull', lambda t, th, co: mix(IRON, IVORY, ss(0.1, 0.7, t)), n=6, k=7, capk=1.5,
               mat=BONEM)
    b.tube([c - FWD * 0.18, c - FWD * 0.36 + Z * 0.06, FWD * 0.16 + Z * 1.62], [0.09, 0.08, 0.09], 'core', IVORY_D, n=6, k=5,
           mat=BONEM)

def build_barrel(b):
    n = len(BARREL)

    def col(u, v, co):
        i = round(v * (n - 1))
        c = IRON_L if i in (0, 1, 4, 5, 8, 9, 10) else IRON_D if i >= 11 else IRON
        return mix(c, IRON_D, 0.25 + 0.25 * sin(2 * pi * u * 3 + i))
    patch(b, lambda u, v: B0 + out(2 * pi * u, *BARREL[round(v * (n - 1))]), 14, n - 1, col, 'barrel', IRONM, ring=True,
          size=(1.6, 1.8))
    b.blob(B0 + Z * 2.47, (0, 0, 0.06), 0.16, 0.16, 'ember', molten, n=10, k=5, mat=EMBERM)
    for i in range(8):   # rivets on the muzzle band and the mid band
        for r, z in ((0.31, 2.62), (0.265, 2.095)):
            p = B0 + out(CAM + i * pi / 4, r, z)
            b.blob(p, out(CAM + i * pi / 4, 0.012), 0.022, 0.022, 'barrel', IRON_L, n=4, k=3, mat=IRONM)
    # the clamps that grip the barrel, and the trunnion axle on the image-right
    for i in range(4):
        az = CAM + pi / 4 + i * pi / 2
        o = out(az, 1.0)
        c = B0 + o * 0.335 + Z * 1.88
        edge = lambda t, th, co: mix(IRON, IRON_L, ss(0.6, 1.0, abs(sin(2 * th))))
        b.blob(c, (0, 0, 0.20), 0.085, 0.06, 'barrel', edge, up=o, n=8, k=6, e=6.0, mat=IRONM)
        b.blob(c + Z * 0.20 - o * 0.05, o * 0.10, 0.085, 0.05, 'barrel', edge, up=Z, n=8, k=5, e=6.0, mat=IRONM)
    ax = out(CAM + pi / 2, 1.0)
    c = B0 + Z * 1.82
    b.tube([c + ax * 0.2, c + ax * 0.58], [0.075, 0.075], 'barrel',
           lambda t, th, co: mix(IRON_D, IRON_L, 0.5 + 0.5 * sin(t * 40)), n=8, mat=IRONM, capk=0.2)
    b.blob(c + ax * 0.50, (0, 0, 0.13), 0.06, 0.11, 'barrel', IRON, up=FWD, n=8, k=5, e=6.0, mat=IRONM)

AZ_A, AZ_B = CAM + pi / 2, CAM - pi / 2   # the shell halves gape toward the picture's right and left

def build(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    for name, az in (('shellA', AZ_A), ('shellB', AZ_B)):
        bone(name, out(az, 0.55), out(az, 0.55, 0.9), 'root')
    for n, th, z, own in LUMPS:
        bone(n, LUMP_P[n] - LUMP_N[n] * 0.25, LUMP_P[n], own)
    bone('core', (0, 0, 0.05), (0, 0, 1.5), 'root')
    bone('barrel', B0 + Z * 1.56, B0 + Z * 2.78, 'core')
    bone('ember', B0 + Z * 2.42, B0 + Z * 2.72, 'barrel')
    bone('skull', SKULL_C - FWD * 0.22, SKULL_C + FWD * 0.22, 'core')
    build_core(b)
    build_skull(b)
    build_barrel(b)
    build_shell(b)
    build_bindings(b)
    build_seams(b)
    build_bones(b)
    build_badge(b)
    build_threads(b)
    inside.tuck(b, NEW, inside.free_rooms(b, skip=NEW))

# ------------------------------------------------------------------ what the hatch bares
def nadiff(a, b_):
    return (a - b_ + pi) % (2 * pi) - pi

def lining_rgb(P, col, vid, X):
    """Inside of the sack: blood-soaked cloth in pleats, the belts and bands showing through as dark cinched rows
    with pale stitches, dried and wet blood, a web of pale sinew that thickens toward the torn split."""
    n = len(P)
    th, z = np.arctan2(P[:, 1], P[:, 0]), P[:, 2]
    e = np.abs(nadiff(th, CAM - 0.04 + 0.05 * np.sin(4 * z + 0.5)))
    pl = (0.5 + 0.5 * np.sin(14 * th + 2 * np.sin(3 * z))) ** 2
    c = lerp(flat(L(0.40, 0.12, 0.10), n), L(0.12, 0.03, 0.04), sm(0.15, 0.85, pl))
    c = lerp(c, L(0.62, 0.24, 0.18), 0.55 * sm(0.25, 0.0, pl))
    c = c * (1 + 0.25 * noise(P, 70, 40.0))[:, None]
    for rz, tilt, az, kind in RINGS:
        dz = z - (rz + tilt * np.cos(th - az))
        c = lerp(c, L(0.07, 0.03, 0.03), 0.8 * np.exp(-(dz / 0.06) ** 2))
        c = lerp(c, THREAD, 0.8 * np.exp(-((np.abs(dz) - 0.10) / 0.018) ** 2) * (np.sin(th * 46) > 0.35))
    c = lerp(c, L(0.16, 0.03, 0.04), 0.6 * sm(0.0, 0.35, noise(P, 71, 3.0)))
    c = lerp(c, L(0.80, 0.14, 0.09), 0.5 * sm(0.30, 0.5, noise(P, 72, 6.0)))
    web = veins(P, 73, 3.4, 0.04) * (0.35 + 0.65 * sm(1.3, 0.2, e)) * sm(-0.3, 0.05, noise(P, 77, 1.4))
    c = lerp(c, L(0.86, 0.56, 0.46), 0.7 * web)
    c = lerp(c, L(0.70, 0.08, 0.06), 0.4 * veins(P, 78, 8.0, 0.04))
    c = lerp(c, C_STAIN, 0.6 * sm(0.14, 0.02, e))
    c = c * (0.55 + 0.45 * sm(2.3, 1.7, z) * sm(0.0, 0.35, z))[:, None]
    thr = vid >= PART['thr']
    c[thr] = col[thr] * (1 + 0.3 * noise(P[thr], 79, 30.0))[:, None]
    return c

def core_mask(vid, z):
    return (vid >= PART['core']) & (vid < PART['core1']) & (z < 1.65)

def ember_rgb(P, col, vid, X):
    """The burning chest: a dark crust broken into plates, glowing orange in the breaks and hottest in the middle."""
    n = len(P)
    a, z = np.abs(nadiff(np.arctan2(P[:, 1], P[:, 0]), CAM + 0.05)), P[:, 2]
    heat = sm(1.3, 0.1, a) * sm(0.1, 0.5, z) * sm(1.5, 1.0, z)
    c = lerp(flat(L(0.25, 0.02, 0.02), n), L(0.90, 0.13, 0.04), sm(-0.3, 0.3, noise(P, 32, 5.0)))
    c = lerp(c, L(1.0, 0.48, 0.08), 0.85 * heat * sm(-0.25, 0.35, noise(P, 33, 9.0)))
    c = lerp(c, L(0.09, 0.02, 0.02), 0.8 * sm(0.12, 0.38, noise(P, 34, 7.0)) * (1 - 0.45 * heat))
    c = lerp(c, L(1.0, 0.88, 0.42), veins(P, 35, 6.0, 0.06) * (0.45 + 0.55 * heat))
    w = sm(1.65, 1.45, z)
    return lerp(inside.OLD, c, w), core_mask(vid, z)

def hide_rgb(P, col, vid, X):
    """The beast's hide: dark, wrinkled across, with pale scars and thin ember veins."""
    n = len(P)
    z = P[:, 2]
    c = lerp(flat(L(0.12, 0.09, 0.11), n), L(0.38, 0.25, 0.25), sm(-0.3, 0.4, noise(P, 41, 6.0)))
    c = c * (1 + 0.32 * np.sin(z * 40 + 5 * noise(P, 42, 3.0)))[:, None]
    c = lerp(c, L(0.58, 0.42, 0.40), 0.45 * veins(P, 43, 3.0, 0.03))
    c = lerp(c, L(0.95, 0.22, 0.05), 0.8 * veins(P, 47, 5.0, 0.035) * sm(-0.05, 0.25, noise(P, 51, 2.0)))
    return lerp(inside.OLD, c, sm(1.65, 1.45, z)), core_mask(vid, z)
TEXELS = {LININGM: lining_rgb, EMBERM: ember_rgb, FLESH: hide_rgb}

# ------------------------------------------------------------------ clips
IDLE_FRAMES, HATCH_FRAMES = 48, 24

def tip(az, ang):
    """Rotation that tips an upright piece outward toward azimuth az."""
    return Rz(az) @ Ry(ang) @ Rz(-az)

def clam(name, ang):
    """(rotation, offset) that swings a shell half open about the vertical back seam, like a book cover."""
    R = Rz(ang)
    arm = out(CAM + pi, 0.9) - V((BONES[name][0].x, BONES[name][0].y, 0))
    return R, arm - R.to_3x3() @ arm

def idle(f):
    """The sack breathes (the split eases open), the beast twists and kicks twice, the barrel settles in a slow
    circle and the ember in its bore swells up to the muzzle and sinks again."""
    w = 2 * pi * (f % IDLE_FRAMES) / IDLE_FRAMES
    d = radians
    br = 0.5 - 0.5 * cos(w)
    ka = max(0.0, sin(w - 0.6)) ** 2
    kb = max(0.0, sin(2 * w + 2.2)) ** 3
    fk = {
        'shellA': clam('shellA', d(1.4) * br + d(0.5) * ka),
        'shellB': clam('shellB', -d(1.4) * br - d(0.5) * kb),
        'stirA': (Rz(0), LUMP_N['stirA'] * 0.13 * ka + V((0, 0, 0.06 * sin(w - 1.4) * ka))),
        'stirB': (Rz(0), LUMP_N['stirB'] * 0.12 * kb + V((0, 0, -0.05 * sin(2 * w) * kb))),
        'core': (Rz(d(4) * sin(w + 0.8)), (0, 0, 0)),
        'barrel': (tip(CAM + w, d(2.4)), (0, 0, 0.035 * br)),
        'ember': (Rz(0), (0, 0, 0.15 + 0.11 * sin(2 * w + 1) + 0.04 * sin(5 * w))),
        'skull': (tip(CAM, d(4) * sin(w - 0.5)), (0, 0, 0)),
    }
    return fk, planted, {'core': 1 + 0.03 * br, 'barrel': 1.0, 'shellA': 1 + 0.012 * br, 'shellB': 1 + 0.012 * br}

def hatch(f):
    """Swell and shudder (0-9); the front seam rips and the halves gape and sag outward while the barrel thrusts up
    with a burning muzzle and the horned skull pushes out of the split (9-13); settle, open (13-24). Does not
    return to the rest pose."""
    d = radians
    sw = curve([(0, 0, 's'), (9, 1, 's')], f)
    shake = sin(f * 2.6) * sw * (1 if f < 10 else 0)
    op = curve([(9, 0, 's'), (13, 1, 'o'), (16, 0.88, 's'), (20, 0.96, 's'), (24, 0.94, 's')], f)
    rise = curve([(9, 0, 's'), (13, 1, 'o'), (17, 0.80, 's'), (24, 0.86, 's')], f)
    fk = {}
    for name, az, sg in (('shellA', AZ_A, 1), ('shellB', AZ_B, -1)):
        Rc, Tc = clam(name, sg * (d(3.5) * sw + d(0.7) * shake + d(27) * op))
        fk[name] = (tip(az, d(15) * op) @ Rc, Tc + out(az, 0.03 * sw + 0.08 * op))
    punch = sw * (1 - op)
    fk['stirA'] = (Rz(0), LUMP_N['stirA'] * (0.12 + 0.04 * shake) * punch)
    fk['stirB'] = (Rz(0), LUMP_N['stirB'] * (0.12 - 0.04 * shake) * punch)
    fk['core'] = (Rz(d(7) * sw - d(7) * rise) @ tip(CAM, d(1.5) * shake), (0, 0, 0.10 * rise))
    fk['barrel'] = (tip(CAM + 0.3, d(2.5) * shake + d(13) * rise), (0, 0, 0.04 * sw + 0.30 * rise))
    fk['ember'] = (Rz(0), (0, 0, 0.10 * sw + 0.20 * curve([(8, 0, 's'), (11, 1, 'o'), (24, 0.9, 's')], f)))
    fk['skull'] = (tip(CAM + 0.05, -d(24) * rise + d(3) * shake), FWD * 0.16 * rise + Z * 0.22 * rise)
    slump = 1 - 0.10 * op
    return fk, planted, {'core': 1 - 0.07 * punch + 0.10 * rise, 'barrel': 1 + 0.12 * rise, 'shellA': slump,
                         'shellB': slump}

# ------------------------------------------------------------------ burst effect
BURST = 10   # pose frame at which the seam rips

def fx_trails():
    """Scene frame = pose frame + 1. Glow seeps round the swelling sack; at the rip, shards of red light shoot out
    of the split and the muzzle and a ring of light rolls outward over the ground."""
    trails = []
    F0 = BURST + 1
    C = V((0, 0, 1.2))
    for ph in (0.0, pi):
        def seep(fr, ph=ph):
            a = ph + fr * 0.7
            return out(a, 1.08, 0.9), out(a, 1.24, 0.9)
        trails.append(dict(seg=seep, window=(3.0, F0 + 0.5), reach=1.0, sparks=0.35, fade=3.5))

        def wave(fr, ph=ph):
            t = max(0.0, fr - F0)
            a = ph + 0.6 + t * 1.25
            r = 1.10 + 0.085 * t
            return out(a, r * 0.74, 0.10), out(a, r, 0.10)
        trails.append(dict(seg=wave, window=(F0, F0 + 7.0), reach=1.0, sparks=0.16, fade=5.0))
    rays = [(out(CAM + a, cos(e)) + Z * sin(e), 0.75) for a, e in
            ((0.0, 0.25), (-0.25, 0.75), (0.3, 0.6), (0.1, -0.15), (-0.45, 0.1), (0.5, 0.05), (1.6, 0.5), (-1.6, 0.45),
             (2.6, 0.6), (-2.7, 0.55))]
    for i, (o, r0) in enumerate(rays):
        q = o.cross(Z).normalized()

        def ray(fr, o=o, q=q, i=i, r0=r0):
            t = max(0.0, min(1.0, (fr - F0 - 0.3 * (i % 3)) / 6.0))
            p = C + o * (r0 + 1.05 * t ** 0.65)
            wd = 0.09 * (1 - t) + 0.015
            return p - q * wd, p + q * wd
        trails.append(dict(seg=ray, window=(F0 + 0.3 * (i % 3), F0 + 0.3 * (i % 3) + 6.0), reach=1.0, sparks=0.10,
                           fade=5.5, spark_size=1.4))
    for i, lean in enumerate((0.0, 0.22, -0.22)):   # the muzzle flare
        o = (Z + out(CAM + 0.3 + i * 2.1, lean)).normalized()
        q = o.cross(FWD).normalized()

        def jet(fr, o=o, q=q):
            t = max(0.0, min(1.0, (fr - F0) / 6.0))
            p = B0 + Z * 2.95 + o * (0.85 * t ** 0.6)
            wd = 0.12 * (1 - t) + 0.02
            return p - q * wd, p + q * wd
        trails.append(dict(seg=jet, window=(F0, F0 + 6.0), reach=1.0, sparks=0.08, fade=5.5, spark_size=1.5))
    return trails

def red_bloom(path):
    """The kit's bloom, limited to red-dominant pixels: the stock one would also bloom the lit pale cloth and bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.3)
    g = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(g.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

_kit_views = unitkit.set_views

def set_views(ob, limb_bones):
    """The sack is not symmetric (tilted belts, strap, badge): the side paint must not be mirrored onto the far half."""
    _kit_views(ob, limb_bones)
    unitkit.VIEWS['side'] = unitkit.VIEWS['side'][:5] + (False, False)

unitkit.set_views = set_views

UNIT = dict(
    slug='necro_mortar_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/necro_mortar_shroud_idle.png',
    describe='an upright egg-shaped sack of grey shroud cloth with glowing red stitched seams, bound with red leather '
             'belts carrying glowing red runes and dark studded iron bands, bristling with cream bone spikes, a spine '
             'bone sewn up its front, a small bat-winged skeleton badge on its flank, and a dark iron mortar barrel '
             'held by iron clamps rising out of its torn top',
    paint_style='coarse grey-beige shroud linen with deep folds and frayed torn edges, seams sewn with tan thread over '
                'a glowing red line, dark red leather belts with bright glowing red runes, forged dark grey iron bands '
                'with pyramid studs and worn pale edges, cream old bone spikes with brown bases, a dark riveted iron '
                'cannon barrel with a hollow muzzle.',
    build=build,
    materials=MATS,
    limb_bones=(),
    legs=[],
    frame=((0, 0, 1.32), 2.8),
    clips={'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Hatch': dict(frames=HATCH_FRAMES, pose=hatch, loop=False)},
    fx=dict(clip='Hatch', color=FXC, trails=fx_trails()),
)
inside.install(TEXELS)
if __name__ == '__main__':
    run(UNIT, __file__)
    inside.probe(UNIT)
