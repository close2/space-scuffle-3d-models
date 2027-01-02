"""Burial Shroud (crimson coven morph stage): a grub bound upright in burial cloth, ropes, belts and bones.
Immobile: clips are Idle (loop) and Hatch (the cloth splits down the front tear and falls away).
Run: ../kit/unit.sh burial_shroud nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from math import exp, atan2
import unitkit
import numpy as np

_set_views = unitkit.set_views
def _views_unmirrored(ob, limb_bones):
    """The kit mirrors the side paint onto the far half. This bundle is not symmetric (seam, bones and badges sit
    on the camera side only), so the mirror would paint ghost bones and a second seam on the back."""
    _set_views(ob, limb_bones)
    v = unitkit.VIEWS['side']
    unitkit.VIEWS['side'] = (*v[:5], False, v[6])
unitkit.set_views = _views_unmirrored

MATS = [
    dict(name='Cloth', rough=0.9, coat=0.0),
    # the grub keeps its vertex colours (paint=False): the paint views see only slivers of it through the tears,
    # and those slivers would smear over the body that the Hatch clip bares
    dict(name='Flesh', rough=0.45, coat=0.4, paint=False),
    dict(name='Glow', emit=0.3, rough=0.4, paint=False),   # the grub's creases, lit from inside
    dict(name='Rope', rough=0.8, coat=0.0),
    dict(name='Leather', rough=0.6, coat=0.1),
    dict(name='Bone', rough=0.4, coat=0.3),
    dict(name='Metal', rough=0.35, coat=0.2, metallic=0.9),
    # the inside of the cloth: no paint view sees it, its texels are written by inside_texels
    dict(name='Lining', rough=0.85, coat=0.0, paint=False),
]
CLOTH, FLESH, GLOWM, ROPEM, LEATHER, BONEM, METAL, LINING = range(8)

C_LIGHT, C_SHADE, C_SLATE = L(0.66, 0.61, 0.53), L(0.33, 0.30, 0.27), L(0.36, 0.38, 0.43)
C_DIRT = L(0.38, 0.31, 0.24)
C_STAIN, C_INNER = L(0.50, 0.22, 0.18), L(0.36, 0.16, 0.14)
ROPE, ROPE_D, CORD = L(0.42, 0.31, 0.19), L(0.24, 0.17, 0.11), L(0.62, 0.13, 0.12)
HIDE, HIDE_D = L(0.36, 0.22, 0.16), L(0.20, 0.12, 0.09)
IVORY, IVORY_D = L(0.95, 0.90, 0.74), L(0.74, 0.64, 0.46)
STEEL, STEEL_L = L(0.50, 0.52, 0.58), L(0.78, 0.80, 0.86)

# ------------------------------------------------------------------ shape
CAM = atan2(GAME_VIEW[1], GAME_VIEW[0])   # azimuth of the game camera: the torn seam faces it
TOP, Z_BASE, Z_HOOD = 2.30, 0.50, 1.88    # the shell is cut into base cup, two halves and hood (model heights)
ZS, RS = 1.20, 0.87   # model heights and radii are scaled by these: a tall slim bundle
LIFT = 0.024          # ropes, belts and trophies lie this far out, on top of the wrap bands
# binding rings: (centre height, tilt, azimuth of the high point, kind)
RINGS = [
    (2.03, 0.10, CAM + pi / 2, 'rope'), (2.03, 0.10, CAM - pi / 2, 'rope'),
    (1.76, 0.04, CAM + 2.2, 'belt'),
    (1.47, 0.20, CAM + pi / 2, 'rope'), (1.30, 0.22, CAM - pi / 2, 'rope'),
    (0.98, 0.17, CAM + 1.9, 'rope'), (0.86, 0.15, CAM - 1.2, 'rope'),
    (0.65, 0.04, CAM - 2.0, 'belt'),
    (0.36, 0.045, CAM + pi / 2, 'cord'), (0.30, 0.045, CAM - pi / 2, 'cord'), (0.24, 0.02, CAM, 'cord'),
]
TEARS = [(0.78, 0.07, 0.6), (1.08, 0.09, 0.9), (1.38, 0.10, 1.0), (1.63, 0.05, 0.55)]

def prof(z):
    """Radius of the bundle at model height z: widest at the shoulders, tapering to a narrow rounded foot, with a
    slight neck under the domed head."""
    s = (z - 1.30) / (1.0 if z > 1.30 else 1.55)
    r = max(1 - abs(s) ** 2.3, 1e-5) ** (1 / 2.0)
    r *= 1 - 0.20 * max(0.0, (1.30 - z) / 1.30) ** 1.3          # taper toward the foot
    r *= 0.80 + 0.20 * ss(-0.02, 0.22, z)                       # rounded foot
    r *= 1 - 0.07 * exp(-((z - 1.80) / 0.13) ** 2)              # neck
    return 0.60 * RS * r

def ring_z(ring, th):
    return ring[0] + ring[1] * cos(th - ring[2])

def fold(th, z):
    return (0.048 * sin(3 * th + 4.5 * z + 1) + 0.024 * sin(7 * th - 6 * z) + 0.012 * sin(13 * th + 9 * z + 2)) * ss(TOP, TOP - 0.4, z)

def cinch(th, z):
    return sum((0.036 if r[3] == 'belt' else 0.028) * exp(-((z - ring_z(r, th)) / 0.06) ** 2) for r in RINGS)

def S(th, z, off=0.0):
    """Point on the cloth at azimuth th and height z, pushed `off` outward."""
    r = prof(z)
    R = r * (1 + fold(th, z)) - cinch(th, z) * min(1.0, r / 0.3) + off
    return V((0.03 * sin(2 * z) + R * cos(th), R * sin(th), ZS * z))

def seam(z):
    return CAM + 0.22 * (z - 1.2) + 0.05 * sin(5 * z)

def tear(z):
    return sum(a * exp(-((z - zc) / w) ** 2) for zc, w, a in TEARS)

def gap(z):
    """Half-width (radians) of the open tear along the front seam."""
    t = tear(z)
    return 0.012 + t * (0.13 + 0.04 * abs(sin(23 * z)))

# lumps that push the cloth out from inside: (bone, azimuth, height, owner piece)
LUMPS = [('stirA', CAM + 0.85, 1.28, 'shellA'), ('stirB', CAM - 0.95, 0.98, 'shellB')]
LUMP_P = {n: S(th, z) for n, th, z, _ in LUMPS}
LUMP_N = {n: V((cos(th), sin(th), 0)) for n, th, z, _ in LUMPS}

def weights(piece, co):
    w = [(n, 0.9 * exp(-((V(co) - LUMP_P[n]).length / 0.27) ** 2)) for n, _, _, own in LUMPS if own == piece]
    return [(piece, 1 - sum(x for _, x in w))] + w

def wt(piece):
    return lambda t, co: weights(piece, co)

def rigid(piece, centre):
    w = weights(piece, centre)
    return lambda t, co: w

def piece_at(th, z):
    if z < Z_BASE:
        return 'base'
    if z > Z_HOOD:
        return 'hood'
    return 'shellA' if (th - seam(z)) % (2 * pi) < pi else 'shellB'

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
    """Cloth colour: light on the swells, shaded in the folds and under the bindings, stained at the tears."""
    c = mix(C_LIGHT, C_SHADE, ss(0.035, -0.06, fold(th, z)))
    c = mix(c, C_SHADE, min(1.0, cinch(th, z) / 0.03) * 0.5)
    c = mix(c, C_SLATE, ss(0.75, 0.1, z) * 0.55)
    c = mix(c, C_STAIN, ss(0.22, 0.0, edge) * min(1.0, tear(z) + 0.15) * 0.75)
    c = mix(c, C_DIRT, 0.45 * (0.5 + 0.5 * sin(5 * th - 7 * z + 2 * sin(3 * z))) ** 2)
    return mix(c, C_LIGHT, 0.10 * sin(23 * th + 31 * z))

def strip_pos(th, z):
    """Position across the bandage strips as seen from inside: whole numbers are the strip edges."""
    return z / 0.17 + 0.9 * np.sin(th - CAM)

def strip_relief(th, z):
    """0..1 across one strip: each strip overlaps the next like a shingle."""
    return float(strip_pos(th, z) % 1.0)

def build_shell(b):
    def hz(v):
        return Z_BASE + (Z_HOOD - Z_BASE) * v
    def inner(u, v, co):   # inside of the cloth: blood-soaked linen, darker in the folds and toward the ground
        return mix(mix(C_INNER, L(0.20, 0.08, 0.08), 0.5 + 0.5 * sin(9 * u * pi + 5 * v)), L(0.52, 0.30, 0.24),
                   0.35 * ss(0.3, 1.0, v) * (0.5 + 0.5 * sin(31 * u + 13 * v)))
    for name, sg in (('shellA', 1), ('shellB', -1)):
        def th(u, z):
            return seam(z) + sg * (gap(z) + u * (pi - gap(z)))
        patch(b, lambda u, v: S(th(u, hz(v)), hz(v)), 22, 40,
              lambda u, v, co: cloth(th(u, hz(v)), hz(v), u * pi), wt(name), CLOTH, size=(1.8, 1.4))
        patch(b, lambda u, v: S(th(u, hz(v)), hz(v), -0.03 - 0.016 * strip_relief(th(u, hz(v)), hz(v))), 20, 30, inner,
              wt(name), LINING, size=(1.0, 0.8))
    def cz(v):
        return Z_HOOD - 0.07 + (TOP - Z_HOOD + 0.07) * sin(v * pi / 2)
    patch(b, lambda u, v: S(2 * pi * u, min(cz(v), TOP), 0.014 * ss(Z_HOOD + 0.12, Z_HOOD - 0.03, cz(v))), 40, 9,
          lambda u, v, co: cloth(2 * pi * u, cz(v), abs((2 * pi * u - seam(cz(v)) + pi) % (2 * pi) - pi) * 2.5 + 0.2),
          'hood', CLOTH, ring=True, size=(3.0, 0.6))
    patch(b, lambda u, v: S(2 * pi * u, min(cz(v), TOP - 0.004), -min(0.03, 0.5 * prof(min(cz(v), TOP - 0.004)))), 14, 5, inner, 'hood',
          LINING, ring=True, size=(0.8, 0.3))
    patch(b, lambda u, v: S(2 * pi * u, Z_BASE * v), 40, 8, lambda u, v, co: cloth(2 * pi * u, Z_BASE * v), 'base',
          CLOTH, ring=True, size=(2.6, 0.5))
    # frayed flaps: on the hood (upper right of the picture), beside the big tear and at the foot
    for th0, z0, dth, dz, w, pc in ((CAM + 0.75, 2.12, 0.22, 0.05, 0.07, 'hood'), (CAM - 0.16, 1.24, -0.12, -0.12, 0.04, 'shellB'),
                                    (CAM + 0.30, 1.52, 0.12, -0.10, 0.035, 'shellA'), (CAM - 0.6, 0.20, -0.16, -0.07, 0.045, 'base')):
        p0, p1, p2 = S(th0, z0, 0.0), S(th0 + dth * 0.6, z0 + dz * 0.5, 0.05), S(th0 + dth, z0 + dz, 0.09)
        b.tube([p0, p1, p2], [(w, 0.006), (w * 0.8, 0.006), (w * 0.25, 0.004)], rigid(pc, p0),
               lambda t, th, co: mix(C_LIGHT, C_SHADE, 0.55 + 0.4 * t), up=(cos(th0), sin(th0), 0.2), n=6, k=5,
               capk=2.0, mat=CLOTH)

# wrap bands over the shell: (centre height, tilt, side of the high point (+1 picture right), half-width,
# [(d0, d1)] spans in radians from the front seam: positive on shellA (picture right), negative on shellB)
PI_ = pi
WRAPS = [
    (1.74, 0.07, 1, 0.085, [(0.10, PI_), (-PI_, -0.55)]),
    (1.58, 0.17, -1, 0.090, [(0.06, 2.3), (-PI_, -0.08)]),
    (1.40, 0.21, 1, 0.105, [(0.05, PI_), (-PI_, -0.30)]),
    (1.22, 0.23, -1, 0.095, [(0.25, PI_), (-2.6, -0.06)]),
    (1.05, 0.19, 1, 0.105, [(0.07, 2.7), (-PI_, -0.07)]),
    (0.89, 0.17, -1, 0.095, [(0.06, PI_), (-PI_, -0.40)]),
    (0.73, 0.10, 1, 0.090, [(0.30, PI_), (-PI_, -0.06)]),
    (0.62, 0.05, -1, 0.075, [(0.06, 1.9), (-2.2, -0.10)]),
]

def band(b, i, piece, th_of, zc, a, ph, hw, d0, d1, loose=(True, True)):
    """One strip of cloth lying on the bundle: a flat closed sleeve that follows the surface, with ragged edges.
    th_of(d, z) is the azimuth at span position d; loose marks ends that are torn (narrowing, lifted)."""
    off0, thick = 0.004 + (i % 3) * 0.005, 0.007
    tone = (0.0, 0.22, -0.16, 0.10, -0.08)[i % 5]
    nv = max(8, round(abs(d1 - d0) * 0.6 * RS / 0.035))
    def rag(d, sgn):   # ragged edge: each edge has its own waviness and notches
        q = d * 7 + i * 1.7 + sgn
        return 1 + 0.16 * sin(q * 1.3) + 0.10 * sin(q * 4.1 + 1) - 0.20 * max(0.0, sin(q * 2.3 + i)) ** 6
    def P(u, v):
        d = d0 + (d1 - d0) * v
        e = min(v, 1 - v) * abs(d1 - d0)
        end = 1.0
        if (v < 0.5 and loose[0]) or (v >= 0.5 and loose[1]):
            end = 0.35 + 0.65 * ss(0.0, 0.16, e) - 0.15 * (1 - ss(0.0, 0.3, e)) * sin(40 * d + i)
        z = zc + a * cos(th_of(d, zc) - ph)
        th = th_of(d, z)
        c, s_ = cos(2 * pi * u), sin(2 * pi * u)
        w = hw * end * rag(d, 1 if c > 0 else -1)
        lift = 0.02 * (1 - ss(0.0, 0.12, e)) if end < 1 else 0.0
        return S(th, z + w * c, off0 + lift + thick * (0.6 + s_))
    def color(u, v, co):
        d = d0 + (d1 - d0) * v
        z = co.z / ZS
        c, s_ = cos(2 * pi * u), sin(2 * pi * u)
        if s_ < -0.3:
            return C_INNER
        col = cloth(th_of(d, z), z)
        col = mix(col, C_LIGHT, tone) if tone > 0 else mix(col, C_SHADE, -tone)
        col = mix(col, C_SHADE, 0.40 * ss(-0.4, -1.0, c))      # lower edge sits in the shadow of the overlap
        col = mix(col, C_LIGHT, 0.25 * ss(0.5, 1.0, c))        # worn upper edge
        return mix(col, C_DIRT, 0.3 * (0.5 + 0.5 * sin(19 * d + 3 * i)) * ss(0.2, -0.8, c))
    patch(b, P, 10, nv, color, wt(piece) if piece.startswith('shell') else piece, CLOTH, ring=True,
          size=(0.5, max(0.3, abs(d1 - d0) * 0.6 * RS * 1.2)))

def build_wraps(b):
    for i, (zc, a, sg, hw, spans) in enumerate(WRAPS):
        ph = CAM + sg * pi / 2
        for d0, d1 in spans:
            piece = 'shellA' if d0 + d1 > 0 else 'shellB'
            lo, hi = min(abs(d0), abs(d1)), max(abs(d0), abs(d1))
            s2 = 1 if piece == 'shellA' else -1
            band(b, i, piece, lambda d, z, s2=s2: seam(z) + s2 * (gap(z) + abs(d)), zc, a, ph, hw, lo, hi,
                 loose=(True, hi < pi - 0.01))
    # head and foot wraps go all the way round
    for i, (zc, a, ph, hw) in enumerate(((2.00, 0.05, CAM + 0.6, 0.07), (2.13, 0.04, CAM + 2.6, 0.06))):
        band(b, i + 3, 'hood', lambda d, z: d, zc, a, ph, hw, CAM + 0.9, CAM + 0.9 + 2 * pi, loose=(True, False))
    for i, (zc, a, ph, hw) in enumerate(((0.40, 0.04, CAM + 2.0, 0.07), (0.17, 0.03, CAM - 1.0, 0.075))):
        band(b, i + 6, 'base', lambda d, z: d, zc, a, ph, hw, CAM - 1.4, CAM - 1.4 + 2 * pi, loose=(True, False))
    # loose ends hanging from torn bands
    for th0, z0, ln, w, pc in ((CAM + 0.55, 1.14, 0.26, 0.055, 'shellA'), (CAM - 0.50, 1.62, 0.20, 0.05, 'shellB'),
                               (CAM - 0.42, 0.80, 0.22, 0.05, 'shellB'), (CAM + 1.25, 0.66, 0.24, 0.045, 'shellA'),
                               (CAM + 0.95, 1.96, 0.16, 0.05, 'hood'), (CAM - 1.3, 0.36, 0.18, 0.05, 'base')):
        p0 = S(th0, z0, 0.02)
        p1, p2 = S(th0 + 0.05, z0 - ln * 0.5, 0.05), S(th0 + 0.02, z0 - ln, 0.075)
        b.tube([p0, p1, p2], [(w, 0.007), (w * 0.85, 0.007), (w * 0.3, 0.004)], rigid(pc, p0),
               lambda t, th, co: mix(mix(C_LIGHT, C_DIRT, 0.4), C_SHADE, 0.3 + 0.6 * t), up=(cos(th0), sin(th0), 0.2),
               n=6, k=6, capk=2.0, mat=CLOTH)

AZF = CAM - radians(10)      # the pupa's front at rest: Hatch ends with the core turned 10 degrees, facing the camera
GLOW_AT = -0.8               # only the bottom of each crease glows: thin ember lines, not bands

def core_t(z):
    """Tube parameter of the core at model height z (inverse of its ring heights)."""
    return 2 / pi * np.arcsin(np.clip((z - 0.20) / 2.04, 0.0, 1.0) ** (1 / 0.85))

def core_seg(z):
    """Segment phase: +1 on the swell of a segment, -1 in the glowing crease between two."""
    t = core_t(z)
    return np.sin(t * 30 + 1.5 * np.sin(t * 9))

def core_relief(a, z):
    """Relief of the pupa at the azimuth a from its front and model height z, about -1..1: segment rings on the
    back and flanks, and in front a mummy's pose pressed into the skin: bowed head with brow and eye sockets,
    arms crossed over the chest, shoulders, knees and the groove between the legs. Works on floats and arrays."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    sm = lambda e0, e1, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = (a + pi) % (2 * pi) - pi
    front = sm(1.9, 1.1, np.abs(a))
    h = 0.5 * core_seg(z) * (1 - 0.8 * front * sm(1.22, 1.36, z))
    for s in (1, -1):
        ac = s * (1.15 - 1.45 * sm(1.80, 1.40, z))
        h = h + 1.0 * G(a - ac, 0.17) * sm(1.33, 1.41, z) * sm(1.86, 1.76, z)      # forearm
        h = h + 0.5 * G(a + s * 0.34, 0.20) * G(z - 1.39, 0.06)                     # hand
        h = h + 0.8 * G(a - s * 1.2, 0.30) * G(z - 1.74, 0.09)                      # shoulder
        h = h + 0.6 * G(a - s * 0.36, 0.22) * G(z - 0.80, 0.11)                     # knee
        h = h - 0.9 * G(a - s * 0.36, 0.15) * G(z - 2.05, 0.045)                    # eye socket
    h = h - 0.8 * G(a, 0.10) * sm(1.20, 1.0, z) * sm(0.3, 0.5, z)                   # between the legs
    h = h + 0.5 * G(a, 0.75) * G(z - 2.13, 0.04)                                    # brow
    h = h + 0.35 * G(a, 0.14) * G(z - 1.99, 0.05)                                   # nose
    return h - 0.5 * G(a, 0.25) * G(z - 1.92, 0.03)                                 # mouth

def build_core(b):
    """The pupa inside: dark flesh with glowing creases, seen through the tears and bared by the Hatch clip. Its
    colours here are only the fallback: flesh_rgb writes them per texel into the atlas."""
    bone('core', (0, 0, 0.08), (0, 0, 1.1 * ZS), 'root')
    bone('core2', (0, 0, 1.1 * ZS), (0, 0, 2.1 * ZS), 'core')
    k = 37
    zs = [0.20 + 2.04 * sin(pi / 2 * i / (k - 1)) ** 0.85 for i in range(k)]
    zt = lambda t: 0.20 + 2.04 * sin(pi / 2 * t) ** 0.85

    def w(t, co):
        f = ss(0.85 * ZS, 1.35 * ZS, co.z)
        return [('core', 1 - f), ('core2', f)]
    def flesh(t, th, co):
        return mix(L(0.27, 0.06, 0.08), L(0.66, 0.25, 0.20), ss(GLOW_AT, 0.9, float(core_seg(zt(t)))))
    # the tube's ring angle th runs from +Y toward +X: azimuth = pi/2 - th
    b.tube([(0.03 * sin(2 * z), 0, ZS * z) for z in zs], [0.80 * prof(z) - 0.03 for z in zs], w,
           flesh,
           n=28, up=(1, 0, 0), mat=lambda t, th: GLOWM if float(core_seg(zt(t))) < GLOW_AT else FLESH,
           mod=lambda t, th: 1 + 0.075 * float(core_relief(pi / 2 - th - AZF, zt(t))), capk=0.25)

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

def _cyl(P):
    """(azimuth, model height) of rest-pose points on or inside the bundle."""
    z = P[:, 2] / ZS
    return np.arctan2(P[:, 1], P[:, 0] - 0.03 * np.sin(2 * z)), z

def flesh_rgb(P):
    """Linear colour of the pupa at the rest-pose points P (n, 3): maroon skin shaded by its relief (dark hollows,
    paler raised limbs, a wet highlight on every upper slope), blotches, dark veins, broken ember lines in the
    creases and two ember eyes."""
    th, z = _cyl(P)
    a = (th - AZF + pi) % (2 * pi) - pi
    h = core_relief(a, z)
    lit = np.clip((h - core_relief(a, z + 0.035)) * 1.5, 0, 1)
    shd = np.clip((h - core_relief(a, z - 0.035)) * 1.5, 0, 1)
    c = _lerp(np.tile(np.array(L(0.10, 0.015, 0.03), np.float32), (len(P), 1)), L(0.40, 0.07, 0.08), _sm(-0.55, 0.2, h))
    c = _lerp(c, L(0.64, 0.27, 0.22), 0.5 * _sm(0.3, 1.0, h))
    c = _lerp(c, L(0.30, 0.04, 0.13), 0.5 * _sm(-0.05, 0.45, _noise(P, 1, 6.0) + 0.5 * _noise(P, 2, 14.0)))
    warp = np.stack([_noise(P, 3 + k, 8.0) for k in range(3)], 1) * 0.05
    c = _lerp(c, L(0.13, 0.01, 0.06), 0.85 * np.exp(-(_noise(P + warp, 6, 5.0) / 0.05) ** 2) * _sm(-0.3, 0.2, _noise(P, 7, 1.7)))
    c = _lerp(c, L(0.16, 0.01, 0.05), 0.6 * np.exp(-(_noise(P - warp, 10, 11.0) / 0.05) ** 2) * _sm(-0.1, 0.3, _noise(P, 11, 2.3)))
    c = _lerp(c, L(0.08, 0.01, 0.03), 0.7 * shd)
    c = _lerp(c, L(0.90, 0.50, 0.42), 0.30 * lit + 0.45 * lit * np.exp(-(_noise(P, 8, 16.0) / 0.12) ** 2))
    c = c * (0.72 + 0.28 * _sm(0.3, 1.3, z))[:, None]                               # the foot stands in the cup's shadow
    seg = core_seg(z)
    chest = _sm(1.9, 1.1, np.abs(a)) * _sm(1.22, 1.36, z)
    e = (1 - 0.9 * chest) * (0.25 + 0.75 * _sm(-0.25, 0.25, _noise(P, 9, 5.0)))
    c = np.clip(c, 0, 1) ** 1.25
    c = _lerp(c, L(0.42, 0.04, 0.04), 0.85 * _sm(-0.70, -0.92, seg) * (1 - 0.9 * chest))
    c = _lerp(c, L(1.0, 0.34, 0.10), _sm(-0.90, -1.0, seg) * e)
    eye = sum(np.exp(-((a - s * 0.36) / 0.075) ** 2 - ((z - 2.05) / 0.024) ** 2) for s in (1, -1))
    return _lerp(c, L(1.0, 0.45, 0.14), np.clip(eye * 1.3, 0, 1))

def lining_rgb(P):
    """Linear colour of the cloth's inside: overlapping bandage strips soaked with blood, each strip its own tone,
    dry pale patches, dark seams under the overlaps, drip streaks and pale sinew strands."""
    th, z = _cyl(P)
    s = strip_pos(th, z) + 0.35 * _noise(P, 28, 1.5)
    k, f = np.floor(s), s % 1.0
    tone = np.sin(k * 12.9898) * 43758.5453 % 1.0 - 0.5
    c = _lerp(np.tile(np.array(L(0.28, 0.06, 0.06), np.float32), (len(P), 1)), L(0.52, 0.32, 0.26),
              _sm(0.0, 0.55, _noise(P, 21, 2.4) + 0.5 * tone + 0.25 * _noise(P, 22, 9.0)))
    c = _lerp(c, L(0.14, 0.02, 0.03), 0.6 * _sm(0.05, 0.45, _noise(P, 23, 3.3) - 0.3 * tone))
    c = c * (1 + 0.16 * _noise(P, 24, 40.0))[:, None]                               # the weave
    c = _lerp(c, L(0.10, 0.02, 0.03), 0.85 * _sm(0.16, 0.0, f))                     # shadow under each overlap
    c = _lerp(c, L(0.70, 0.50, 0.42), 0.35 * _sm(0.80, 0.97, f))                    # the frayed edge above it
    Q = P * np.array([7.0, 7.0, 0.9], np.float32)
    c = _lerp(c, L(0.15, 0.02, 0.03), 0.55 * _sm(0.12, 0.45, _noise(Q, 25, 1.0)))   # drips
    c = _lerp(c, L(0.24, 0.05, 0.06), 0.5 * _sm(0.75, 0.50, z))                     # darker toward the ground
    return np.clip(c, 0, 1) ** 1.25

INSIDE = {FLESH: flesh_rgb, GLOWM: flesh_rgb, LINING: lining_rgb}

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

def build_bindings(b):
    def arc(ring, th0, th1, piece):
        z0, a, ph, kind = ring
        m = max(6, round(abs(th1 - th0) / 0.13) + 1)
        ths = [th0 + (th1 - th0) * i / (m - 1) for i in range(m)]
        if kind == 'belt':
            b.tube([S(t, ring_z(ring, t), 0.012 + LIFT) for t in ths], [(0.016, 0.050)] * m, wt(piece),
                   lambda t, th, co: mix(HIDE, HIDE_D, ss(0.55, 1.0, abs(sin(th)))), n=8, e=4.0, up=Z, mat=LEATHER,
                   capk=0.1)
            return
        r = 0.021 if kind == 'rope' else 0.019
        c0, c1 = (ROPE, ROPE_D) if kind == 'rope' else (CORD, mix(CORD, C_STAIN, 0.6))
        b.tube([S(t, ring_z(ring, t), r * 0.5 + LIFT) for t in ths], [r] * m, wt(piece),
               lambda t, th, co: mix(c0, c1, 0.5 + 0.5 * sin(t * (m - 1) * 2.4 + th)), n=5, up=Z, mat=ROPEM, capk=0.3)
    for ring in RINGS:
        pc = piece_at(0, ring[0])
        if pc in ('base', 'hood'):
            arc(ring, 0, 2 * pi, pc)
        else:   # one arc per shell half, both ending on the seam line so the rope spans the tear until it snaps
            for sg, name in ((1, 'shellA'), (-1, 'shellB')):
                # the seam azimuth at the rope's own height on each end
                t0 = seam(ring_z(ring, seam(ring[0])))
                arc(ring, t0, t0 + sg * pi, name)
    # rivets on the belts
    for ring in (RINGS[2], RINGS[7]):
        for i in range(11):
            th = seam(ring[0]) + 0.22 + i * (2 * pi - 0.44) / 10
            z = ring_z(ring, th)
            p = S(th, z, 0.03 + LIFT)
            b.blob(p, V((cos(th), sin(th), 0)) * 0.012, 0.017, 0.017, rigid(piece_at(th, z), p), STEEL_L, n=5, k=3,
                   mat=METAL)
    # knot under the head, two hanging rope ends with knots
    kn = S(CAM - 0.35, 1.52, 0.035 + LIFT)
    b.blob(kn, (0, 0, 0.05), 0.045, 0.04, rigid('shellB', kn), ROPE, n=7, k=5, mat=ROPEM)
    b.tube([kn, S(CAM - 0.33, 1.36, 0.05), S(CAM - 0.36, 1.22, 0.035)], [0.02, 0.018, 0.012], rigid('shellB', kn),
           ROPE_D, n=5, k=5, mat=ROPEM)
    for th, ring, ln, pc in ((CAM - 1.35, RINGS[5], 0.40, 'shellB'), (CAM + 1.3, RINGS[6], 0.44, 'shellA')):
        z = ring_z(ring, th)
        p = S(th, z, 0.035 + LIFT)
        w = rigid(pc, p)
        b.blob(p, (0, 0, 0.04), 0.04, 0.04, w, ROPE, n=7, k=5, mat=ROPEM)
        e = S(th + 0.04, z - ln, 0.07)
        b.tube([p, S(th, z - ln * 0.5, 0.06), e], [0.02, 0.019, 0.018], w,
               lambda t, th, co: mix(ROPE, ROPE_D, 0.5 + 0.5 * sin(t * 30)), n=5, k=8, mat=ROPEM)
        b.blob(e, (0, 0, 0.03), 0.03, 0.03, w, ROPE_D, n=6, k=4, mat=ROPEM)
        b.tube([e, e - Z * 0.1], [0.022, 0.006], w, ROPE, n=5, mat=ROPEM, capk=1.0)

def frame_at(th, z, out):
    n = V((cos(th), sin(th), 0))
    return S(th, z, out + LIFT), n, V((-sin(th), cos(th), 0))

def femur(b, th, z, ang, ln, r=0.036):
    """A bone lying on the cloth: centre at (th, z), turned `ang` from horizontal, with a double knob at each end."""
    c, n, t = frame_at(th, z, r * 1.1)
    d = t * cos(ang) + Z * sin(ang)
    side = d.cross(n)
    w = rigid(piece_at(th, z), c)
    p0, p1 = c - d * ln / 2, c + d * ln / 2
    b.seg(p0, p1, [(0, (r * 0.9,) * 2), (0.5, (r * 0.62,) * 2), (1, (r * 0.9,) * 2)], 5, w,
          lambda t_, th_, co: mix(IVORY, IVORY_D, ss(0.2, -0.9, cos(th_))), n=6, up=n, mat=BONEM, caps=(False, False))
    for p, sg in ((p0, -1), (p1, 1)):
        for s2 in (1, -1):
            b.blob(p + d * sg * r * 0.3 + side * s2 * r * 0.62, d * r * 0.85, r * 0.8, r * 0.8, w, IVORY, n=6, k=4,
                   up=n, mat=BONEM)
    return c, n, d

def tie(b, th, z, ang, ln=0.11):
    """A red cord lashing over the bones at (th, z)."""
    c, n, t = frame_at(th, z, 0.0)
    d = t * cos(ang) + Z * sin(ang)
    for o in (-0.018, 0.018):
        q = c + d.cross(n) * o
        b.tube([q - d * ln, q + n * 0.10, q + d * ln], [0.016, 0.017, 0.016], rigid(piece_at(th, z), c), CORD, n=5, k=7,
               mat=ROPEM)

def fang(b, th, z, ln, lean=0.0):
    c, n, t = frame_at(th, z, 0.03)
    w = rigid(piece_at(th, z), c)
    tip = S(th + lean, z - ln, 0.05)
    b.spine(c, tip, 0.04, w, c0=IVORY, c1=IVORY_D, mid=c.lerp(tip, 0.5) + n * 0.035, mat=BONEM)
    b.blob(c + Z * 0.01, (0, 0, 0.03), 0.042, 0.042, w, IVORY, n=6, k=4, mat=BONEM)

def bat(b, th, z):
    """The coven's bat badge, riveted to a belt."""
    c, n, t = frame_at(th, z, 0.04)
    w = rigid(piece_at(th, z), c)
    b.blob(c, (0, 0, 0.065), 0.04, 0.022, w, STEEL, up=n, n=8, k=5, mat=METAL)
    R = c.xy.length
    for sg in (1, -1):
        pts = [S(th + sg * d / R, z + dz, 0.04) for d, dz in ((0.0, 0.01), (0.10, 0.04), (0.21, 0.05))]
        b.tube(pts, [(0.04, 0.012), (0.075, 0.012), (0.014, 0.006)], w,
               lambda t_, th_, co: mix(STEEL, STEEL_L, ss(0.4, 1.0, abs(cos(th_)))), up=n, n=6, k=6, capk=2.5,
               mat=METAL)
        for d, dz in ((0.075, -0.05), (0.145, -0.035)):
            base = S(th + sg * d / R, z + 0.0, 0.04)
            b.spine(base, S(th + sg * (d + 0.01) / R, z + dz, 0.04), 0.028, w, c0=STEEL, c1=STEEL_L, mat=METAL)
        e = S(th + sg * 0.022 / R, z + 0.055, 0.04)
        b.spine(e, e + Z * 0.05 + t * sg * 0.012, 0.016, w, c0=STEEL, c1=STEEL_L, mat=METAL)

def build_trophies(b):
    # image-left of the seam is CAM - x, image-right is CAM + x
    for th, z, a, ln in ((CAM - 0.95, 1.52, 0.9, 0.40), (CAM - 0.78, 1.42, -1.1, 0.42),     # upper left pair
                         (CAM - 0.98, 0.98, 0.95, 0.36), (CAM - 0.72, 0.84, -0.75, 0.46),    # lower left pair
                         (CAM + 0.72, 1.36, 1.0, 0.34), (CAM + 0.98, 1.47, 1.25, 0.38),      # right cluster
                         (CAM + 0.30, 0.34, 1.4, 0.30)):                                     # foot
        femur(b, th, z, a, ln)
    tie(b, CAM - 0.86, 1.47, 0.2)
    tie(b, CAM - 0.84, 0.92, 0.3)
    tie(b, CAM + 0.86, 1.41, -0.3)
    for th, z, ln, lean in ((CAM + 0.60, 1.26, 0.26, -0.03), (CAM + 0.86, 1.22, 0.30, 0.02), (CAM + 1.08, 1.30, 0.26, 0.05),
                            (CAM - 1.12, 1.36, 0.24, -0.04), (CAM - 0.62, 0.74, 0.20, 0.02)):
        fang(b, th, z, ln, lean)
    bat(b, CAM + 0.42, ring_z(RINGS[2], CAM + 0.42))
    bat(b, CAM - 0.50, ring_z(RINGS[7], CAM - 0.50))

AZ_A, AZ_B = CAM + pi / 2, CAM - pi / 2   # the shell halves fall away to the picture's right and left

def build(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('base', (0, 0, 0.02), (0, 0, 0.5 * ZS), 'root')
    for name, az in (('shellA', AZ_A), ('shellB', AZ_B)):
        bone(name, (0.5 * RS * cos(az), 0.5 * RS * sin(az), Z_BASE * ZS), (0.6 * RS * cos(az), 0.6 * RS * sin(az), 1.3 * ZS), 'root')
    bone('hood', (0.45 * RS * cos(CAM + pi), 0.45 * RS * sin(CAM + pi), Z_HOOD * ZS), (0, 0, TOP * ZS), 'root')
    for n, th, z, own in LUMPS:
        bone(n, LUMP_P[n] - LUMP_N[n] * 0.25, LUMP_P[n], own)
    build_core(b)
    build_shell(b)
    build_wraps(b)
    build_bindings(b)
    build_trophies(b)

# ------------------------------------------------------------------ clips
IDLE_FRAMES, HATCH_FRAMES = 48, 24

def tip(az, ang):
    """Rotation that tips an upright piece outward toward azimuth az."""
    return Rz(az) @ Ry(ang) @ Rz(-az)

def clam(name, ang):
    """(rotation, offset) that swings a shell half open about the vertical back seam, like a book cover."""
    R = Rz(ang)
    arm = out(CAM + pi, 0.56 * RS) - V((BONES[name][0].x, BONES[name][0].y, 0))
    return R, arm - R.to_3x3() @ arm

def out(az, r, z=0.0):
    return V((r * cos(az), r * sin(az), z))

def idle(f):
    """The bundle breathes (halves ease apart so the tears open on the glow), the grub twists, two lumps kick."""
    w = 2 * pi * (f % IDLE_FRAMES) / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)                       # breath 0..1
    ka = max(0.0, sin(w - 0.6)) ** 2              # one slow push on the right
    kb = max(0.0, sin(2 * w + 2.2)) ** 3          # two quick kicks on the left
    d = radians
    fk = {
        'base': (Rz(0), (0, 0, 0)),
        'shellA': clam('shellA', d(1.6) * br + d(0.5) * ka),
        'shellB': clam('shellB', -d(1.6) * br - d(0.5) * kb),
        'hood': (tip(CAM, d(1.2) * sin(w + 1)), (0, 0, 0.006 * br)),
        'core': (Rz(d(7) * sin(w + 0.8)), (0, 0, 0)),
        'core2': (Rz(d(6) * sin(w - 0.4)) @ tip(CAM + 0.85, d(3) * ka) @ tip(CAM - 0.95, d(3) * kb), (0, 0, 0)),
        'stirA': (Rz(0), LUMP_N['stirA'] * 0.13 * ka + V((0, 0, 0.07 * sin(w - 1.4) * ka))),
        'stirB': (Rz(0), LUMP_N['stirB'] * 0.11 * kb + V((0, 0, -0.05 * sin(2 * w) * kb))),
    }
    return fk, planted, {'core': 1 - 0.06 * br, 'core2': 1 - 0.04 * br, 'shellA': 1.0, 'shellB': 1.0}

def hatch(f):
    """Swell and shudder (0-9), the seam rips and the halves and hood are thrown off (9-13), they fall and settle
    on the ground while the bared grub stretches up (13-24). Does not return to the rest pose."""
    d = radians
    sw = curve([(0, 0, 's'), (9, 1, 's')], f)                   # swelling
    shake = sin(f * 2.6) * sw * (1 if f < 10 else 0)
    fall = curve([(9, 0, 's'), (17, 1, 'i'), (19, 0.93, 'o'), (21, 1, 'i'), (24, 1, 's')], f)   # with one bounce
    fly = curve([(9, 0, 's'), (12, 1, 'o'), (24, 1, 's')], f)
    fk = {'base': (tip(CAM, d(1.2) * shake), (0, 0, 0))}
    for name, az, a1, r1, sg in (('shellA', AZ_A, 97, -0.04, 1), ('shellB', AZ_B, 92, -0.10, -1)):
        Rc, Tc = clam(name, sg * (d(4.5) * sw + d(0.8) * shake + d(12) * fall))   # the seam gapes, then rips
        hop = 0.16 * sin(pi * min(1.0, max(0.0, (f - 9) / 6)))  # thrown up a little before dropping
        fk[name] = (tip(az, d(a1) * fall) @ Rc, Tc + out(az, 0.02 * sw + r1 * fly, hop - 0.47 * fall))
    hz = curve([(0, 0, 's'), (9, 0.04, 's'), (12, 0.30, 'o'), (19, -2.00, 'i'), (21, -1.92, 'o'), (23, -2.00, 'i'), (24, -2.00, 's')], f)
    hr = curve([(9, 0, 's'), (19, 1, 's'), (24, 1, 's')], f)
    fk['hood'] = (tip(CAM + 2.3, d(3) * shake + d(168) * hr), out(CAM + 2.3, 0.85 * hr, hz))
    rise = curve([(9, 0, 's'), (14, 1, 'o'), (19, -0.25, 's'), (24, 0, 's')], f)
    fk['core'] = (Rz(d(10) * sw + d(25) * rise), (0, 0, 0))
    fk['core2'] = (tip(CAM, d(3) * shake + d(14) * curve([(10, 0, 's'), (15, 1, 's'), (20, -0.5, 's'), (24, 0.25, 's')], f)),
                   (0, 0, 0))
    punch = sw * (1 - fly)
    fk['stirA'] = (Rz(0), LUMP_N['stirA'] * (0.10 + 0.03 * shake) * punch)
    fk['stirB'] = (Rz(0), LUMP_N['stirB'] * (0.10 - 0.03 * shake) * punch)
    k = 1 - 0.16 * sw * (1 - fly) + 0.14 * rise
    slump = 1 - 0.32 * curve([(11, 0, 's'), (19, 1, 's')], f)   # the cloth halves crumple shorter and wider as they land
    return fk, planted, {'core': k, 'core2': k, 'shellA': slump, 'shellB': slump}


UNIT = dict(
    slug='burial_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/burial_shroud_idle.png',
    describe='a tall slim upright mummy-like cocoon tightly wrapped in overlapping diagonal strips of weathered burial cloth, bound with crossing ropes, studded leather belts with bat badges, red cords and bones',
    paint_style='coarse weathered dirty grey-brown burial linen strips with frayed edges and deep dark folds, dark brown hemp ropes, dark leather belts with steel '
                'rivets and steel bat badges, ivory bones tied on with red cord, glowing red flesh in the torn seam.',
    build=build,
    materials=MATS,
    limb_bones=(),
    legs=[],
    frame=((0.05, -0.05, 1.32), 2.35),   # the slim bundle would otherwise be small in every picture
    clips={'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Hatch': dict(frames=HATCH_FRAMES, pose=hatch)},
)
run(UNIT, __file__)
