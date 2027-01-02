"""Nosferatu Shroud (dread faction): the immobile morph stage in which a dread gargoyle hangs in a cocoon of
bat-wing membrane while it becomes the Dread Nosferatu. A floating, pointed cocoon of charcoal wraps with glowing
red seams, two pointed ears poking out near the top, a steel bat pauldron, a small wing strapped across the front,
and two big skeletal bat wings hanging folded at its sides, tied with red straps that carry steel charms.
No Walk, no Attack: Idle and Hatch.
Run: ../kit/unit.sh dread_nosferatu_shroud nopaint stills quick

The keyframe shows the shroud from the front, so the model is built in a local frame (x toward the viewer, y to
the picture's right, z up) that W() turns by AZF about the vertical axis to face the game camera.

The cocoon is one lofted grid whose rows follow the tilted wraps; the row under each wrap is the seam, and where
a seam glows its faces get vertices and a material of their own. The faces are dealt to the bones `shellA`
(picture left) and `shellB`, split along a torn seam down the front, so the Hatch clip opens the cocoon like a
cloak. Inside are a crimson lining on each half and a glowing core."""
import sys, os, random
from math import exp
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import json
import unitkit as K
import numpy as np

# ------------------------------------------------------------------ paint views
# The model is turned by AZF, so the kit's world-axis views are oblique: 'side' looks at the front from a little to
# the picture's left, 'front' is a three-quarter view from the other side. Together they bracket the game camera.
# The kit mirrors the side paint onto the far half, which is wrong for this turned, asymmetric model: no mirror
# here, and a fifth view from straight behind paints the back instead.
_set_views, _write_jobs, _pack = K.set_views, K.write_jobs, Builder.pack_atlas

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    for n in ('side', 'side_body'):
        v = VIEWS[n]
        VIEWS[n] = (*v[:5], False, v[6])
    lo, hi = bounds(ob)
    back = V((-CF, -SF, 0))
    VIEWS['back'] = (V((0, 0, 1)).cross(back), V((0, 0, 1)), 0.0, (lo.z + hi.z) / 2, VIEWS['side'][4], False, False)

def write_jobs(unit):
    back = VIEWS.pop('back', None)
    _write_jobs(unit)
    if back is None:
        return
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    turn = {'paint_side': 'a front view, the subject turned a little to the right',
            'paint_side_body': 'a front view, the subject turned a little to the right',
            'paint_front': 'a three-quarter view, the subject turned to the left'}
    for n, t in turn.items():
        jobs[n]['prompt'] = jobs[n]['prompt'].replace('an exact side view', t).replace('an exact front view', t)
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), jobs['paint_front']['ref'][1]],
                          'prompt': jobs['paint_front']['prompt'].replace(turn['paint_front'], 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The ears, the steel ornaments and the small wing are on the far side and NOT visible; we see the plain back of the wrapped cocoon and the backs of the two folded wings')}
    json.dump(jobs, open(p, 'w'), indent=1)

FACING = []   # (chart, fn(face centre) -> the direction its faces must look in)
def pack_atlas(self):
    """The membranes are single sheets, and the kit's normal recalculation may leave them facing away from every
    paint view (the projection only paints faces that look at the camera): turn them before the atlas is packed."""
    for chart, want in FACING:
        for f in chart[2]:
            f.normal_update()
            if f.normal.dot(want(f.calc_center_median())) < 0:
                f.normal_flip()
    _pack(self)

K.set_views, K.write_jobs, Builder.pack_atlas = set_views, write_jobs, pack_atlas

# ------------------------------------------------------------------ frame
AZF = radians(-60)
CF, SF = cos(AZF), sin(AZF)

def W(x, y, z):
    """Local (toward the viewer, picture right, up) to world."""
    return V((x * CF - y * SF, x * SF + y * CF, z))

XL, YL = W(1, 0, 0), W(0, 1, 0)

def RL(axis, deg):
    """Rotation by deg degrees about a world-space axis."""
    return Matrix.Rotation(radians(deg), 4, axis)

# ------------------------------------------------------------------ colours and materials
WRAP_D = L(0.10, 0.09, 0.12); WRAP = L(0.20, 0.18, 0.23); WRAP_L = L(0.32, 0.29, 0.35); WRAP_V = L(0.25, 0.17, 0.25)
CRACK = L(0.20, 0.05, 0.08); RIMRED = L(0.80, 0.12, 0.14)
RED_D = L(0.78, 0.06, 0.10); RED_HOT = L(1.0, 0.30, 0.22)
LIN_D = L(0.13, 0.03, 0.05); LIN_L = L(0.32, 0.05, 0.07)
BONE = L(0.80, 0.74, 0.58); BONE_D = L(0.48, 0.42, 0.35); HORN = L(0.95, 0.90, 0.74)
MEM_D = L(0.14, 0.12, 0.16); MEM = L(0.25, 0.22, 0.27); CRIM = L(0.34, 0.08, 0.11); CRIM_D = L(0.20, 0.07, 0.10)
VEIN = L(0.85, 0.14, 0.16)
STRAP = L(0.82, 0.16, 0.17); STRAP_D = L(0.55, 0.10, 0.12)
STEEL = L(0.44, 0.44, 0.52); STEEL_L = L(0.78, 0.78, 0.86); STEEL_D = L(0.22, 0.21, 0.28)
EAR = L(0.42, 0.36, 0.48); EAR_IN = L(0.72, 0.40, 0.50); FACE = L(0.50, 0.38, 0.48)

MATS = [
    dict(name='Wrap', rough=0.55, coat=0.25, emit=0.10),
    dict(name='Seam', rough=0.40, emit=0.9),
    # lining and core are hidden in every paint view: inside_texels writes their texels
    dict(name='Lining', rough=0.50, emit=0.15, paint=False),
    dict(name='Bone', rough=0.45, coat=0.3, emit=0.06),
    dict(name='Membrane', rough=0.60, coat=0.15, emit=0.10),
    dict(name='Metal', rough=0.30, coat=0.6, emit=0.05),
    dict(name='Core', rough=0.40, emit=0.30, paint=False),
]
WRAPM, SEAM, LINING, BONEM, MEMB, METAL, COREM = range(7)

# ------------------------------------------------------------------ cocoon
Z0, CH, CR, DEPTH = 0.40, 2.25, 0.64, 0.92     # tip height, height, radius scale, front-back flattening
NU, NB, RPB = 72, 9, 5                         # columns, wraps, rows per wrap
NV = NB * RPB
V0, V1, TILT = 0.03, 0.985, 0.115
FR = [0.0, 0.09, 0.26, 0.56, 0.87]             # where a wrap's rows lie within it: seam floor, then the swell
LIFT = [-0.014, -0.014, 0.008, 0.026, 0.032]
ZIG = [0, 2, -1, 1, -2, 1, -1, 2, 0]           # the torn front seam, in columns, per wrap
THR = 0.60

def prof(v):
    v = min(max(v, 0.0), 1.0)
    return CR * sin(pi * v ** 1.5) ** 0.6

def coc(az, v, off=0.0, k=1.0):
    """Point on the cocoon: az from the front toward the picture's right, v 0 (tip) to 1 (top)."""
    r = prof(v) * (1 + 0.04 * sin(2 * az + 5 * v)) * k + off
    return W(r * cos(az) * DEPTH, r * sin(az), Z0 + CH * v)

def nrm(az):
    return W(cos(az), sin(az), 0)

def tang(az):
    return W(-sin(az), cos(az), 0)

def row(j):
    band, r = divmod(j, RPB)
    if j == NV:                                 # the top ring closes the last wrap
        return NB - 1, RPB - 1, 1.0
    return band, r, (band + FR[r]) / NB

def vv(az, h):
    return V0 + (V1 - V0) * h ** 0.85 + TILT * sin(pi * h) * sin(az - (2.2 + 4.8 * h))

def glow(az, band):
    return 0.5 + 0.5 * sin(2 * az + band * 2.3 + 2.0)

def half(i, band):
    return 'shellB' if (i - ZIG[min(band, NB - 1)]) % NU < NU // 2 else 'shellA'

def wrap_col(az, j):
    band, r, h = row(j)
    fold = 0.5 + 0.5 * sin(az * 7 + band * 4.1)
    c = mix(WRAP_D, WRAP_L, [0.0, 0.12, 0.45, 0.80, 1.0][r] * 0.8 + 0.2 * fold)
    c = mix(c, WRAP_V, 0.5 * (0.5 + 0.5 * sin(band * 2.7 + az)))
    c = mix(c, WRAP_D, 0.28 * (band % 2))
    c = mix(c, WRAP_D, 0.45 * ss(0.3, 0.0, h))                  # the tip hangs in its own shadow
    if r <= 1:
        c = mix(CRACK, c, 0.30 * r)
        c = mix(c, RIMRED, 0.75 * ss(THR - 0.15, THR + 0.1, glow(az, band)))
    elif r == 2:
        c = mix(c, RIMRED, 0.30 * ss(THR - 0.1, THR + 0.2, glow(az, band)))
    return c

def shell(b):
    circ, hgt = 2 * pi * CR, CH * 1.15
    b.charts.append([circ, hgt, []])
    made = {}

    def vx(i, j, g, kind):
        i %= NU
        key = (i, j, g, kind)
        if key not in made:
            band, r, h = row(j)
            az = 2 * pi * i / NU
            env = ss(0.0, 0.30, h) * ss(1.0, 0.94, h)
            p = coc(az, vv(az, h), LIFT[r] * env)
            col = mix(RED_D, RED_HOT, ss(THR - 0.05, 0.92, glow(az, band))) if kind == 'g' else wrap_col(az, j)
            made[key] = b.vert(p, col, g, j / NV)
        return made[key]
    for j in range(NV):
        band, r, h = row(j)
        for i in range(NU):
            g = half(i, band)
            kind = 'g' if r == 0 and band > 0 and glow(2 * pi * (i + 0.5) / NU, band) > THR else 'w'
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            b.face([vx(a, c, g, kind) for a, c in q], [(a / NU * 9, c / NV * 9) for a, c in q],
                   SEAM if kind == 'g' else WRAPM, [(a / NU * circ, c / NV * hgt) for a, c in q])
    for j, z, band in ((0, Z0 - 0.03, 0), (NV, Z0 + CH + 0.005, NB - 1)):
        pv = {}
        for i in range(NU):
            g = half(i, band)
            if g not in pv:
                pv[g] = b.vert(W(0, 0, z), wrap_col(0.0, j) if j == 0 else WRAP, g, j / NV)
            vs = [vx(i, j, g, 'w'), vx(i + 1, j, g, 'w'), pv[g]]
            b.face(vs if j else vs[::-1], [(0, 0), (1, 0), (0.5, 1)], WRAPM,
                   [(i / NU * circ, j / NV * hgt), ((i + 1) / NU * circ, j / NV * hgt), ((i + 0.5) / NU * circ, j / NV * hgt)])

def sheet(b, pt, col, bone, mat, ku, kv, size=(1.0, 1.0), want=None):
    """A single-layer quad sheet from pt(u, v), u and v in 0..1; want(centre) is the way its faces must look."""
    b.charts.append([size[0], size[1], []])
    if want:
        FACING.append((b.charts[-1], want))
    g = {}
    for j in range(kv + 1):
        for i in range(ku + 1):
            u, v = i / ku, j / kv
            g[i, j] = b.vert(pt(u, v), col(u, v), bone, u)
    for j in range(kv):
        for i in range(ku):
            q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
            b.face([g[a] for a in q], [(a / ku, c / kv) for a, c in q], mat,
                   [(a / ku * size[0], c / kv * size[1]) for a, c in q])

def lining(b, s, bone):
    """The crimson inside of one half of the cocoon, seen when it opens."""
    a0, a1 = (0.05, pi - 0.05) if s > 0 else (-0.05, -pi + 0.05)
    sheet(b, lambda u, v: coc(a0 + (a1 - a0) * u, 0.08 + 0.88 * v, k=0.90),
          lambda u, v: mix(mix(LIN_D, LIN_L, 0.5 + 0.5 * sin(11 * v + 5 * u)), VEIN, 0.55 * ss(0.80, 1.0, abs(sin(9 * u + 3 * sin(7 * v))))),
          bone, LINING, 12, 13, (pi * CR * 0.6, CH * 0.6),
          want=lambda c: W(0, 0, c.z) - c)   # no paint view sees it: a small chart is enough

AZH = radians(-106)      # world azimuth the creature faces at rest: Hatch turns the core 70 degrees, toward the camera
VH, HV, RH = 0.745, 0.072, 0.22     # the head: height (as the cocoon's v), half height in v, radius

def core_R(v):
    """Radius of the creature at the cocoon height v: wrapped body, shoulders, neck, head."""
    body = prof(min(v, 0.60)) * 0.72
    if v <= 0.60:
        return body
    return max(body + (0.12 - body) * ss(0.60, 0.665, v), RH * sqrt(max(0.0, 1 - ((v - VH) / HV) ** 2)))

def core_collar(a, v):
    """0..1: the high collar standing behind and beside the head."""
    sm = lambda e0, e1, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = np.abs((a + pi) % (2 * pi) - pi)
    return sm(0.8, 1.5, a) * np.exp(-((v - 0.70) / 0.04) ** 2)

def core_relief(a, v):
    """Relief of the creature at the azimuth a from its front and the height v, about -1..1. It hangs wrapped in
    its own wings like a bat: each arm crosses the chest from its shoulder to the far side, three finger bones fan
    down from each wrist to the tip, the membrane sags in folds between them; above the neck a bald head with
    brow, eye sockets, nose, cheekbones and mouth. Works on floats and arrays."""
    G = lambda x, w: np.exp(-(x / w) ** 2)
    sm = lambda e0, e1, x: (lambda u: u * u * (3 - 2 * u))(np.clip((x - e0) / (e1 - e0), 0, 1))
    a = (a + pi) % (2 * pi) - pi
    mb = sm(0.64, 0.58, v)
    h = (-0.3 + 0.15 * np.sin(9 * a + 14 * v)) * mb
    for s in (1, -1):
        arm = s * (1.25 - 1.6 * sm(0.60, 0.34, v))
        h = h + 1.1 * G(a - arm, 0.16) * sm(0.30, 0.36, v) * sm(0.63, 0.57, v)
        for k in (1, 2, 3, 4):
            fin = -s * 0.35 + s * k * 0.5 * (0.34 - v) / 0.26
            h = h + 0.9 * G(a - fin, 0.12) * sm(0.36, 0.32, v) * sm(0.06, 0.12, v)
        h = h - 0.8 * G(a - s * 0.40, 0.20) * G(v - 0.755, 0.016)
        h = h + 0.3 * G(a - s * 0.62, 0.20) * G(v - 0.730, 0.015)
    h = h + 0.4 * G(a, 0.8) * G(v - 0.778, 0.012) + 0.4 * G(a, 0.12) * G(v - 0.740, 0.020)
    return h - 0.4 * G(a, 0.30) * G(v - 0.712, 0.008)

def core(b):
    """The creature inside (colours: core_rgb per texel) and threads of membrane from it to the two halves of the
    cocoon, which stretch when the cocoon flies open."""
    vs = [0.08 + 0.52 * i / 12 for i in range(13)] + [0.62, 0.635, 0.65, 0.665] + [0.68 + 0.135 * i / 8 for i in range(9)]
    t_v = lambda t: vs[min(int(t * (len(vs) - 1) + 0.5), len(vs) - 1)]
    def mod(t, th):       # the ring angle th runs from YL toward XL: world azimuth = pi/2 - th + AZF
        v, a = t_v(t), pi / 2 - th + AZF - AZH
        return 1 + (0.035 * float(core_relief(a, v)) + 0.16 * float(core_collar(a, v))) / max(core_R(v), 0.05)
    b.tube([W(0, 0, Z0 + CH * v) for v in vs], [core_R(v) for v in vs], 'core', L(0.40, 0.06, 0.09), n=24, up=XL,
           mat=COREM, capk=0.3, mod=mod)
    for S, s in (('A', -1), ('B', 1)):
        for v in (0.26, 0.42, 0.58):
            p1 = coc(s * 0.22, v, k=0.90)
            ax = W(0, 0, p1.z)
            p0 = ax + (p1 - ax).normalized() * core_R(v) * 0.92
            b.tube([p0, p0.lerp(p1, 0.5), p1], [0.040, 0.011, 0.034],
                   (lambda S: lambda t, co: [('core', 1 - ss(0.1, 0.9, t)), ('shell' + S, ss(0.1, 0.9, t))])(S),
                   LIN_L, n=5, k=6, mat=LINING, caps=(False, False))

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

def _cocoon(P):
    """(world azimuth, height v) of rest-pose points about the cocoon's axis."""
    return np.arctan2(P[:, 1], P[:, 0]), (P[:, 2] - Z0) / CH

def core_rgb(P):
    """Linear colour of the creature at the rest-pose points P (n, 3): crimson wing membrane, darker in its folds,
    with red veins; grey-ivory arm and finger bones; a pale bald head with violet shadows, dark sockets, red eyes
    and two fangs; a black neck inside a red collar; a highlight on every upper slope."""
    az, v = _cocoon(P)
    a = (az - AZH + pi) % (2 * pi) - pi
    h = core_relief(a, v)
    lit = np.clip((h - core_relief(a, v + 0.018)) * 1.5, 0, 1)
    shd = np.clip((h - core_relief(a, v - 0.018)) * 1.5, 0, 1)
    c = _lerp(np.tile(np.array(L(0.10, 0.02, 0.05), np.float32), (len(P), 1)), L(0.40, 0.05, 0.08), _sm(-0.55, 0.05, h))
    c = _lerp(c, MEM_D, 0.6 * _sm(0.0, 0.4, _noise(P, 1, 3.0)))                       # charcoal patches
    warp = np.stack([_noise(P, 2 + k, 8.0) for k in range(3)], 1) * 0.05
    c = _lerp(c, VEIN, 0.75 * np.exp(-(_noise(P + warp, 5, 5.5) / 0.04) ** 2) * _sm(-0.3, 0.1, _noise(P, 6, 1.5)))
    c = _lerp(c, BONE_D, _sm(0.30, 0.55, h))
    c = _lerp(c, BONE, _sm(0.55, 0.95, h))
    c = _lerp(c, L(0.05, 0.01, 0.03), 0.7 * shd)
    c = _lerp(c, L(0.95, 0.55, 0.50), 0.35 * lit)
    c = c * (0.45 + 0.55 * _sm(0.08, 0.32, v))[:, None]                                # the tip hangs in the dark
    # neck, collar, head
    c = _lerp(c, L(0.06, 0.05, 0.08), _sm(0.625, 0.655, v))
    col = core_collar(a, v)
    skin = _lerp(np.tile(np.array(L(0.44, 0.40, 0.54), np.float32), (len(P), 1)), L(0.82, 0.80, 0.84),
                 _sm(1.5, 0.5, np.abs(a)) * _sm(-0.5, 0.2, h))
    skin = _lerp(skin, L(0.58, 0.40, 0.52), 0.35 * _sm(0.0, 0.4, _noise(P, 7, 9.0)))
    skin = _lerp(skin, L(0.09, 0.04, 0.11), _sm(-0.25, -0.60, h))                      # sockets and mouth
    skin = _lerp(skin, L(1.0, 1.0, 1.0), 0.3 * lit)
    for s in (1, -1):
        skin = _lerp(skin, L(1.0, 0.22, 0.14), np.clip(1.4 * np.exp(-((a - s * 0.40) / 0.10) ** 2 - ((v - 0.754) / 0.008) ** 2), 0, 1))
        skin = _lerp(skin, L(0.98, 0.96, 0.90), np.clip(1.4 * np.exp(-((a - s * 0.13) / 0.05) ** 2 - ((v - 0.706) / 0.007) ** 2), 0, 1))
    c = _lerp(c, skin, _sm(0.672, 0.684, v))
    red = _lerp(np.tile(np.array(L(0.66, 0.07, 0.10), np.float32), (len(P), 1)), L(0.30, 0.03, 0.06), _sm(0.1, 0.5, _noise(P, 8, 6.0)))
    red = _lerp(red, L(0.07, 0.06, 0.09), _sm(0.722, 0.735, v))                        # its dark rim
    return _lerp(c, red, _sm(0.18, 0.32, col))

def lining_rgb(P):
    """Linear colour of the inside of the wraps (and of the threads): dark crimson membrane, each wrap a swell with a
    dark seam, branching red veins, darker hollows, small wet highlights on the swells."""
    az, v = _cocoon(P)
    s = v * NB + 0.6 * np.sin(az - AZF + 2.0)
    f = s % 1.0
    tone = np.sin(np.floor(s) * 12.9898) * 43758.5453 % 1.0 - 0.5
    c = _lerp(np.tile(np.array(LIN_D, np.float32), (len(P), 1)), L(0.34, 0.04, 0.07),
              _sm(0.05, 0.6, np.sin(pi * f) + 0.5 * tone + 0.6 * _noise(P, 21, 3.0)))
    c = _lerp(c, L(0.05, 0.01, 0.03), 0.8 * _sm(0.10, 0.0, np.minimum(f, 1 - f)))
    c = _lerp(c, MEM_D, 0.5 * _sm(0.1, 0.5, _noise(P, 22, 2.6)))
    warp = np.stack([_noise(P, 23 + k, 6.0) for k in range(3)], 1) * 0.07
    c = _lerp(c, VEIN, 0.85 * np.exp(-(_noise(P + warp, 26, 3.2) / 0.04) ** 2) * _sm(-0.3, 0.1, _noise(P, 27, 1.4)))
    c = _lerp(c, L(0.62, 0.09, 0.12), 0.6 * np.exp(-(_noise(P - warp, 28, 8.0) / 0.05) ** 2))
    c = _lerp(c, L(0.90, 0.40, 0.40), 0.30 * _sm(0.8, 1.0, np.sin(pi * f)) * _sm(0.2, 0.4, _noise(P, 29, 20.0)))
    return c * (0.5 + 0.5 * _sm(0.05, 0.35, v))[:, None]

INSIDE = {COREM: core_rgb, LINING: lining_rgb}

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
    path = os.path.join(K.OUT, 'tex', 'atlas.png')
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

_bake_atlas, _use_atlas = K.bake_atlas, K.use_atlas
def bake_atlas(ob, R=2048):
    _bake_atlas(ob, R)
    inside_texels(ob, R)
def use_atlas(ob):
    if 'repaint' in ARGS and 'bake' not in ARGS:     # only the inside texels again, without a new projection
        inside_texels(ob)
    _use_atlas(ob)
K.bake_atlas, K.use_atlas = bake_atlas, use_atlas

# ------------------------------------------------------------------ wings
def pl(P, u):
    """Point on the polyline P at u in 0..1."""
    x = min(max(u, 0.0), 1.0) * (len(P) - 1)
    i = min(int(x), len(P) - 2)
    return P[i].lerp(P[i + 1], x - i)

SH = (0.25, 2.12, -0.40); EL = (0.46, 2.44, -0.48); WR = (0.42, 2.78, -0.34)   # (outward, up, toward the viewer)
THUMB = [WR, (0.36, 2.96, -0.30), (0.22, 3.00, -0.26), (0.13, 2.88, -0.22)]
F3 = [WR, (0.95, 2.52, -0.32), (1.36, 2.10, -0.18), (1.52, 1.72, -0.04)]
F2 = [WR, (0.88, 2.28, -0.30), (1.20, 1.72, -0.16), (1.34, 1.22, 0.00), (1.34, 0.98, 0.05)]
F1 = [WR, (0.70, 2.20, -0.26), (0.84, 1.80, -0.12), (0.93, 1.30, 0.02), (0.88, 0.74, 0.10), (0.76, 0.48, 0.13)]
F0 = [(0.46, 2.62, -0.40), (0.64, 2.20, -0.44), (0.72, 1.70, -0.44), (0.66, 1.20, -0.38)]

def wp(p, s):
    return W(p[2], s * p[0], p[1])

def bone_col(t, th, co):
    return mix(BONE, BONE_D, 0.40 * (0.5 - 0.5 * sin(th)) + 0.25 * ss(0.9, 1.0, cos(t * 40)))

def finger(b, pts, bone, r0, r1, claw=0.20, cdir=None):
    m = len(pts)
    joints = [i / (m - 1) for i in range(1, m - 1)]
    mod = lambda t, th: 1 + 0.45 * sum(exp(-((t - tj) / 0.035) ** 2) for tj in joints)
    b.tube(pts, [r0 + (r1 - r0) * i / (m - 1) for i in range(m)], bone, bone_col, n=6, k=4 * m - 2, mod=mod, mat=BONEM,
           caps=(True, False))
    d = (pts[-1] - pts[-2]).normalized()
    cd = d if cdir is None else (d + cdir).normalized()
    b.spine(pts[-1] - d * 0.02, pts[-1] + cd * claw, r1 * 1.5, bone, c0=BONE, c1=HORN, mid=pts[-1] + d * claw * 0.55, mat=BONEM)

def membrane(b, A, B, bone, front, seed, sc=0.22, bulge=0.07, ku=11, kv=6):
    rng = random.Random(seed)
    jag = [0.0] + [rng.uniform(0.0, 0.10) for _ in range(kv - 1)] + [0.0]

    def pt(u, v):
        j = min(int(round(v * kv)), kv)
        ue = (0.06 + 0.94 * u) * (1 - sc * sin(pi * v) ** 0.7 - jag[j])
        return pl(A, ue).lerp(pl(B, ue), v) - XL * bulge * sin(pi * v) * sin(pi * min(ue, 1.0))

    def col(u, v):
        c = mix(front[0], front[1], 0.35 + 0.65 * sin(pi * v) * (0.6 + 0.4 * sin(7 * u + seed)))
        c = mix(c, front[2], 0.65 * ss(0.35, 1.0, u))
        return mix(c, VEIN, 0.40 * ss(0.10, 0.0, abs(v - 0.5)) * ss(0.05, 0.3, u))
    sheet(b, pt, col, bone, MEMB, ku, kv, (1.4, 0.7), want=lambda c: XL)

def charm(b, H, bone):
    """A strap hanging from H with a steel hook charm."""
    strap = lambda t, th, co: mix(STRAP, STRAP_D, 0.5 * t)
    b.tube([H, H - Z * 0.20, H - Z * 0.40], [(0.030, 0.009)] * 3, bone, strap, n=6, up=XL, mat=MEMB)
    b.blob(H - Z * 0.42, YL * 0.05, 0.05, 0.03, bone, STEEL_L, up=XL, n=8, k=5, mat=METAL)
    steel = lambda t, th, co: mix(STEEL_D, STEEL_L, 0.25 + 0.75 * abs(cos(th)) ** 2)
    b.tube([H - Z * 0.44, H - Z * 0.50, H - Z * 0.56, H - Z * 0.62, H - Z * 0.72],
           [(0.022, 0.014), (0.080, 0.016), (0.034, 0.014), (0.066, 0.014), (0.004, 0.004)], bone, steel,
           n=8, up=XL, mat=METAL, e=1.6, capk=1.0)

def wing(b, s, S):
    wb, fb, cb = 'wing' + S, 'fing' + S, 'charm' + S
    P = lambda pts: [wp(p, s) for p in pts]
    b.tube(P([SH, EL, WR]), [0.070, 0.054, 0.058], wb, bone_col, n=7, k=8, mat=BONEM)
    b.blob(wp(WR, s), Z * 0.09, 0.075, 0.07, wb, BONE, n=8, k=6, mat=BONEM)
    b.blob(wp(EL, s), Z * 0.08, 0.068, 0.064, wb, BONE, n=8, k=6, mat=BONEM)
    b.tube(P(THUMB), [0.052, 0.046, 0.030, 0.005], wb, lambda t, th, co: mix(BONE, HORN, t), n=6, k=10, mat=BONEM, capk=1.5)
    f3, f2, f1, f0 = P(F3), P(F2), P(F1), P(F0)
    finger(b, f3, fb, 0.042, 0.020, 0.20, -Z * 0.8)
    finger(b, f2, fb, 0.038, 0.019, 0.20)
    finger(b, f1, fb, 0.040, 0.019, 0.22)
    c3, c2, c1, c0 = cr(f3, 16), cr(f2, 16), cr(f1, 16), cr(f0, 16)
    tone = (MEM_D, MEM, mix(CRIM_D, MEM_D, 0.35)) if s < 0 else (MEM_D, mix(MEM, CRIM, 0.35), CRIM_D)
    membrane(b, c3, c2, fb, tone, 3 + s, sc=0.13)
    membrane(b, c2, c1, fb, tone, 7 + s, sc=0.15)
    membrane(b, c1, c0, fb, (MEM_D, mix(MEM, CRIM, 0.35), mix(CRIM_D, MEM_D, 0.5)), 11 + s, sc=0.10, bulge=0.03, kv=4)
    # straps: a wrap round the leading finger, a band sagging to the cocoon, a hanging charm
    K = pl(c1, 0.36)
    kd = (pl(c1, 0.40) - pl(c1, 0.32)).normalized()
    b.blob(K, kd * 0.07, 0.072, 0.072, fb, lambda t, th, co: mix(STRAP_D, STRAP, 0.5 + 0.5 * sin(t * 30)), n=8, k=6, mat=MEMB)
    strap = lambda t, th, co: mix(STRAP, STRAP_D, 0.35 * (0.5 + 0.5 * sin(t * 25)))
    ends = [(K, coc(s * radians(62), 0.60, 0.03), 0.24)]
    if s > 0:
        K3 = pl(c3, 0.42)
        b.blob(K3, (pl(c3, 0.46) - pl(c3, 0.38)).normalized() * 0.06, 0.068, 0.068, fb, STRAP, n=8, k=6, mat=MEMB)
        b.tube([K3, K3.lerp(K, 0.5) + XL * 0.05, K], [(0.030, 0.010)] * 3, fb, strap, n=6, up=XL, mat=MEMB)
        ends.append((K3, coc(s * radians(74), 0.80, 0.03), 0.16))
    for A, C, sag in ends:
        b.tube([A, A.lerp(C, 0.33) - Z * sag, A.lerp(C, 0.70) - Z * sag * 1.1, C], [(0.032, 0.010)] * 4,
               lambda t, co: [(fb, 1 - t), ('shell' + S, t)], strap, n=6, k=9, up=XL, mat=MEMB)
    H = K - YL * s * 0.05 - Z * 0.04
    charm(b, H, cb)
    return H

# ------------------------------------------------------------------ what sits on the cocoon
def steel_col(t, th, co):
    return mix(mix(STEEL_D, STEEL, 0.5 + 0.5 * sin(t * 9)), STEEL_L, 0.8 * abs(cos(th)) ** 3)

def plate(b, az, v, k, bone, spikes):
    """A steel bat plate lying on the cocoon: pointed shield, an ivory spike on top, ivory wing spikes aside."""
    n, sd = nrm(az), tang(az)
    c = coc(az, v, 0.05)
    b.tube([c - Z * 0.36 * k, c - Z * 0.14 * k, c + Z * 0.02 * k, c + Z * 0.14 * k, c + Z * 0.22 * k, c + Z * 0.28 * k + n * 0.02],
           [(0.02 * k, 0.02), (0.15 * k, 0.045), (0.215 * k, 0.055), (0.17 * k, 0.045), (0.07 * k, 0.03), (0.01, 0.01)],
           bone, steel_col, n=10, k=11, up=n, mat=METAL, e=2.6, capk=1.0)
    b.blob(c + n * 0.05, Z * 0.05 * k, 0.045 * k, 0.03, bone, STEEL_L, up=n, n=8, k=5, mat=METAL)
    b.spine(c + Z * 0.20 * k, c + Z * 0.50 * k + n * 0.10 * k, 0.045 * k, bone, c0=STEEL, c1=HORN, mat=BONEM)
    for a, ln in spikes:
        d = sd * cos(radians(a)) + Z * sin(radians(a))
        p = c + sd * 0.12 * k + n * 0.03
        b.spine(p, p + d * ln * k + n * 0.05, 0.05 * k, bone, c0=STEEL_L, c1=HORN, mid=p + d * ln * k * 0.5 + n * 0.06, mat=BONEM)

CLASP = (radians(47), 0.67)
TIPS = [(radians(-42), 0.45), (radians(-28), 0.24), (radians(52), 0.33)]

def small_wing(b, bone):
    """The little wing strapped across the front: three fingers from the clasp, membrane between them."""
    az0, v0 = CLASP

    def on(tip, u, off):
        return coc(az0 + (tip[0] - az0) * u, v0 + (tip[1] - v0) * u, off + 0.035 * sin(pi * u))
    for tip in TIPS:
        pts = [on(tip, u / 8, 0.055) for u in range(9)]
        b.tube(pts, [0.030 - 0.012 * i / 8 for i in range(9)], bone, bone_col, n=5, mat=BONEM, caps=(True, False),
               mod=lambda t, th: 1 + 0.4 * exp(-((t - 0.5) / 0.05) ** 2))
        d = (pts[-1] - pts[-2]).normalized()
        b.spine(pts[-1] - d * 0.02, pts[-1] + d * 0.16 + nrm(tip[0]) * 0.03, 0.028, bone, c0=BONE, c1=HORN, mat=BONEM)
    for (ta, tb), seed in ((TIPS[:2], 1), (TIPS[1:], 2)):
        def pt(u, v, ta=ta, tb=tb):
            ue = (0.08 + 0.92 * u) * (1 - 0.20 * sin(pi * v) ** 0.7)
            tip = (ta[0] + (tb[0] - ta[0]) * v, ta[1] + (tb[1] - ta[1]) * v)
            return on(tip, ue, 0.045)
        col = lambda u, v, seed=seed: mix(mix(mix(mix(MEM, BONE_D, 0.55), WRAP_L, 0.5 * sin(pi * v)), CRIM, 0.40 * ss(0.5, 1.0, u)),
                                          VEIN, 0.6 * ss(0.12, 0.0, abs(v - 0.5)) * ss(0.1, 0.3, u))
        sheet(b, pt, col, bone, MEMB, 9, 6 if seed == 2 else 4, (0.9, 0.5), want=lambda c: c - W(0, 0, c.z))

def head(b):
    """The gargoyle's ears poking out of the wraps, and a patch of its face between them."""
    for az, v, ln, lean, w in ((radians(-8), 0.80, 0.58, 0.25, 0.13), (radians(60), 0.83, 0.50, 0.50, 0.11)):
        n = nrm(az)
        p = coc(az, v, -0.03)
        d = (Z * 0.9 + n * lean).normalized()
        b.tube([p, p + d * ln * 0.5 + n * 0.02, p + d * ln], [(w, 0.035), (w * 0.8, 0.026), (0.008, 0.008)], 'head',
               lambda t, th, co: mix(mix(EAR, EAR_IN, ss(0.0, 0.7, sin(th))), WRAP_D, 0.3 * ss(0.3, 0.0, t)),
               n=8, k=8, up=n, mat=WRAPM, e=1.7, capk=1.2, bend=0.25)
    az, v = radians(24), 0.775
    b.blob(coc(az, v, -0.02), tang(az) * 0.15 - Z * 0.04, 0.10, 0.07, 'head',
           lambda t, th, co: mix(FACE, WRAP_D, 0.6 * ss(0.3, -0.5, sin(th))), up=nrm(az), n=8, k=6, mat=WRAPM)

def build(b):
    del FACING[:]
    bone('root', (0, 0, 0), (0, 0, 0.4), None)
    bone('body', W(0, 0, Z0), W(0, 0, Z0 + 1.0), 'root')
    bone('core', W(0, 0, Z0 + 0.1), W(0, 0, Z0 + 1.1), 'root')
    for S, s in (('A', -1), ('B', 1)):
        bone('shell' + S, W(-0.60, s * 0.02, 0.8), W(-0.60, s * 0.02, 2.2), 'body')
    bone('head', W(0.30, 0.10, 2.10), W(0.35, 0.10, 2.60), 'body')
    for S, s in (('A', -1), ('B', 1)):
        bone('wing' + S, wp(SH, s), wp(WR, s), 'root')
        bone('fing' + S, wp(WR, s), wp(F2[2], s), 'wing' + S)
    shell(b)
    core(b)
    for S, s in (('A', -1), ('B', 1)):
        lining(b, s, 'shell' + S)
        H = wing_hang(s)
        bone('charm' + S, H, H - Z * 0.6, 'fing' + S)
        wing(b, s, S)
    plate(b, radians(-47), 0.745, 1.0, 'shellA', ((18, 0.26), (-18, 0.30), (-55, 0.22)))
    plate(b, CLASP[0], CLASP[1] + 0.03, 0.48, 'shellB', ((150, 0.30), (-150, 0.30)))
    small_wing(b, 'shellB')
    head(b)

def wing_hang(s):
    """Where the charm strap hangs from the leading finger (the charm bone's head)."""
    c1 = cr([wp(p, s) for p in F1], 16)
    return pl(c1, 0.36) - YL * s * 0.05 - Z * 0.04

# ------------------------------------------------------------------ clips
I4 = Matrix.Identity(4)
O = (0, 0, 0)
SIDES = (('A', -1), ('B', 1))

NI = 48
def idle(f):
    """The shroud bobs and sways in the air and breathes; twice a loop the front seam gapes and the glow inside
    shows; the core turns, the ears twitch, the wings sway with lagging fingers, the charms swing."""
    ph = 2 * pi * f / NI
    beat = max(0.0, sin(2 * ph)) ** 2
    fk = {}
    fk['root'] = (RL(XL, 1.8 * sin(ph + 0.8)) @ Rz(radians(2.5) * sin(ph)), (0, 0, 0.06 * sin(ph)))
    fk['body'] = (I4, O)
    scales = {'body': 1 - 0.035 * sin(ph - 0.4) - 0.025 * beat, 'core': 1 + 0.05 * sin(2 * ph)}
    fk['core'] = (Rz(radians(25) * sin(ph)), O)
    fk['head'] = (RL(YL, 4 * sin(2 * ph + 1.0)) @ RL(XL, 3 * sin(ph)), O)
    for S, s in SIDES:
        fk['shell' + S] = (Rz(s * radians(0.5 + 3.0 * beat)), O)
        fk['wing' + S] = (RL(XL, s * 4.0 * sin(ph + 0.5 + 0.4 * s)), O)
        fk['fing' + S] = (RL(XL, s * 5.0 * sin(ph - 0.5 + 0.4 * s)) @ RL(Z, s * 3.0 * sin(ph)), O)
        fk['charm' + S] = (RL(XL, 9 * sin(ph + 1.2 + s)) @ RL(YL, 6 * sin(2 * ph + s)), O)
    return fk, planted, scales

NH = 24
BURST = 9
def hatch(f):
    """Frames 0-9 the shroud swells and shakes, the seam gaping and the wings drawing in; at 9 it bursts: the two
    halves fly open like a cloak, the wings fling wide, the glowing core stretches up out of the opening, the
    ears rise with it, the charms are thrown outward; then everything settles, held open."""
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i')], f)
    pre = swell if f <= BURST else 0.0
    shake = swell if f <= BURST else curve([(BURST, 1, 's'), (BURST + 5, 0, 'o')], f)
    op = curve([(BURST, 0, 's'), (BURST + 5, 1.12, 'o'), (BURST + 9, 0.94, 's'), (NH, 1.0, 's')], f)
    fk = {}
    fk['root'] = (RL(XL, 2.2 * shake * sin(f * 2.6)) @ RL(YL, 1.8 * shake * sin(f * 3.4 + 1)),
                  (0, 0, -0.05 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.14, 'o'), (NH, 0.06, 's')], f)))
    fk['body'] = (I4, O)
    scales = {'body': 1 - 0.13 * curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.4, 's'), (BURST, 1, 'i'), (BURST + 4, 0.15, 'o'), (NH, 0, 's')], f),
              'core': 1 + 0.06 * pre + curve([(BURST, 0, 's'), (BURST + 4, 0.36, 'o'), (BURST + 9, 0.18, 's'), (NH, 0.22, 's')], f)}
    fk['core'] = (Rz(radians(70) * op), (0, 0, 0.22 * min(op, 1.0)))
    ho = min(op, 1.0)        # the ears come to sit at the sides of the creature's head as it rises, the face patch inside it
    fk['head'] = (RL(YL, -14 * op + 5 * pre * sin(f * 2.9)), W(-0.44 * ho, -0.19 * ho, 0.46 * ho))
    for S, s in SIDES:
        fk['shell' + S] = (Rz(s * radians(5 * pre * (1 + 0.4 * sin(f * 2.2)) + 62 * op)) @ RL(XL, s * 10 * op), W(0, s * 0.06 * op, 0))
        fk['wing' + S] = (RL(XL, s * (-7 * pre + 30 * op)) @ RL(Z, s * 8 * op), W(0, s * 0.10 * op, 0.04 * op))
        fk['fing' + S] = (RL(XL, s * (-5 * pre + 24 * curve([(BURST + 1, 0, 's'), (BURST + 7, 1.15, 'o'), (NH, 1, 's')], f))), O)
        sw = curve([(BURST, 0, 's'), (BURST + 4, 1, 'o'), (BURST + 9, -0.25, 's'), (BURST + 13, 0.3, 's'), (NH, 0.12, 's')], f)
        fk['charm' + S] = (RL(XL, s * 55 * sw + 6 * shake * sin(f * 2.4 + s)) @ RL(YL, 14 * sw), O)
    return fk, planted, scales

# ------------------------------------------------------------------ the burst
FXC = (1.0, 0.05, 0.04)
HOT = (1.0, 0.32, 0.16)
FB0 = BURST + 1.0
CEN = W(0.15, 0, 1.70)

def ray(i):
    """A ray shooting out of the opening cocoon, fanned in the plane that faces the camera."""
    a = radians(i * 36 + 12)
    dirv = (YL * cos(a) + Z * sin(a) + XL * 0.45).normalized()
    ln = 1.5 if i % 2 else 1.0

    def seg(f):
        u = max(0.0, (f - FB0) / 3.5)
        return CEN + dirv * (0.15 + 0.5 * u), CEN + dirv * (0.30 + ln * u ** 0.7)
    return dict(seg=seg, window=(FB0, FB0 + 3.5), reach=0.9, sparks=0.09, fade=4.5, color=HOT, spark_size=1.5)

def ring(i, f0, z, rmax, life, n=16):
    """One arc of a ring of light spreading from the cocoon."""
    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / life))
        r = 0.30 + rmax * (1 - (1 - u) ** 2.2)
        a0, a1 = radians(i * 360 / n - 180 / n - 0.4), radians(i * 360 / n + 180 / n + 0.4)
        zz = z + 0.2 * u
        return V((cos(a0) * r, sin(a0) * r, zz)), V((cos(a1) * r, sin(a1) * r, zz))
    return dict(seg=seg, window=(f0, f0 + life), reach=1.0, sparks=0.22, fade=4.5)

def mote(i):
    """Embers thrown up out of the opening, hanging in the air."""
    a = radians(i * 67 + 10)
    r = 0.35 + 0.6 * ((i * 37) % 10) / 10
    f0 = FB0 + 0.5 + (i % 4)

    def seg(f):
        u = max(0.0, min(1.0, (f - f0) / 5.0))
        p = CEN + V((cos(a) * r * u, sin(a) * r * u, 0.3 + 1.0 * u - 0.5 * u * u))
        return p - Z * 0.05, p + Z * 0.05
    return dict(seg=seg, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0)

FX = dict(clip='Hatch', color=FXC,
          trails=[ray(i) for i in range(10)] + [ring(i, FB0, 1.55, 1.5, 6.0) for i in range(16)]
          + [ring(i, FB0 + 4, 1.9, 1.0, 5.0) for i in range(16)] + [mote(i) for i in range(8)])

UNIT = dict(
    slug='dread_nosferatu_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/dread_nosferatu_shroud_idle.png',
    describe='a floating pointed cocoon of dark charcoal bat-wing membrane wraps with glowing red seams, two pointed ears poking out near the top, a steel bat-shaped pauldron, a small bony wing strapped across its front, and two large skeletal bat wings with tattered dark membranes hanging folded at its sides, tied with red leather straps that carry steel hook charms',
    paint_style='charcoal and dark violet membrane wraps with glowing red cracks between them, ivory wing bones and claws, tattered charcoal wing membranes with dark crimson undersides and red veins, red leather straps, dark steel bat ornaments with ivory spikes, grey-violet ears with pink insides.',
    materials=MATS,
    build=build,
    limb_bones=('wing', 'fing', 'charm'),
    legs=[],
    frame=((0, 0, 1.62), 2.9),
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch, loop=False)},
    fx=FX,
)
if __name__ == '__main__':
    run(UNIT, __file__)
