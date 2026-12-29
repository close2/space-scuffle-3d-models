"""Flak Array Dome (automaton_directorate defence building, footprint 2 x 2 cells = 2 x 2 m): a round steel base ring
with a hazard band and eight bolted clamps, and on it a turning turret head: a dark frame dome under yellow and navy
armour plates, a big cyan scanner eye in front, and an axle through the dome that carries a tilted eight-missile
launcher pod on either side.
Run: ../../kit/unit.sh buildings/flak_array_dome stills clip=Idle clip=Construct

The marker bones `fx_muzzle.L` (left pod, +Y) and `fx_muzzle.R` (right pod) sit at the pod faces and point where the
missiles leave. Glow materials are constant, so the lens and the lamps switch on by rising out of their housings."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.47, 0.47); STEEL_L = L(0.64, 0.64, 0.63); STEEL_D = L(0.27, 0.27, 0.29); FRAME = L(0.17, 0.17, 0.19)
NAVY = L(0.20, 0.29, 0.50); NAVY_L = L(0.33, 0.43, 0.63); NAVY_D = L(0.13, 0.19, 0.34)
YEL = L(0.85, 0.63, 0.16); YEL_L = L(0.93, 0.76, 0.33); YEL_D = L(0.58, 0.42, 0.11); BLACK = L(0.08, 0.08, 0.09)
PLATE, STEELM, GLOWM, HOT = range(4)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.16, 0.72, 0.86), emit=1.0, rough=0.3),      # lens and lamps
    dict(name='GlowHot', color=L(0.62, 0.95, 1.0), emit=1.4, rough=0.3),    # the pupil
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

# ------------------------------------------------------------------ dimensions (metres)
LID = 0.33                       # top of the base, where the head turns
HZ = 0.38                        # centre of the dome sphere
RC, RP = 0.69, 0.735             # frame dome and armour plate radius
AZ = 0.74                        # axle height
PY = 1.0                         # pod centre, y
TILT = 35 * D                    # pods point this far above the horizon
PD = V((cos(TILT), 0, sin(TILT)))    # where the missiles leave
PU = V((-sin(TILT), 0, cos(TILT)))   # the pod's own up
EYE = 26 * D
ED = V((cos(EYE), 0, sin(EYE)))      # where the eye looks
EU = V((-sin(EYE), 0, cos(EYE)))
C = V((0, 0, HZ))

def sp(lat, a, r):
    """Point of the dome sphere: lat degrees toward +Y, a degrees from the front (+X) over the top to the back."""
    return V((r * cos(lat * D) * cos(a * D), r * sin(lat * D), HZ + r * cos(lat * D) * sin(a * D)))

# armour plates: name -> (lat0, lat1, a0, a1, outer radius, colour, edge colour, columns, rows, mirrored)
PLATES = {
    'band': (-21, 21, 64, 172, RP, NAVY, NAVY_L, 4, 14, False),
    'top': (-14, 14, 72, 116, 0.772, STEEL, STEEL_L, 3, 5, False),
    'brow': (-23, 23, 49, 66, 0.785, NAVY, NAVY_L, 4, 3, False),
    'rear': (-15, 15, 138, 168, 0.770, STEEL, STEEL_L, 3, 3, False),
    'yf': (23.5, 47, 4, 58, RP, YEL, YEL_L, 3, 7, True),
    'ym': (23.5, 47, 61, 119, RP, YEL, YEL_L, 3, 7, True),
    'yb': (23.5, 47, 122, 176, RP, YEL, YEL_L, 3, 7, True),
    'nf': (29, 52, 2, 31, 0.765, NAVY, NAVY_L, 3, 4, True),
    'nb': (29, 52, 149, 178, 0.765, NAVY, NAVY_L, 3, 4, True),
}
PNAMES = [n + sfx for n, v in PLATES.items() for sfx in (('_l', '_r') if v[9] else ('',))]

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
for i in range(8):
    bone('clamp%d' % i, P(0.80, i * 45 * D, 0.14), P(0.95, i * 45 * D, 0.14), 'root')
bone('head', (0, 0, LID), (0, 0, 0.55), 'root')
for n, (l0, l1, a0, a1, r1, *_rest, mirrored) in PLATES.items():
    for s, sfx in (((1, '_l'), (-1, '_r')) if mirrored else ((1, ''),)):
        bone(n + sfx, sp((l0 + l1) / 2, (a0 + a1) / 2, 0.30), sp((l0 + l1) / 2, (a0 + a1) / 2, 0.50), 'head', s)
bone('eye', C + ED * 0.45, C + ED * 0.62, 'head')
bone('lens', C + ED * 0.70, C + ED * 0.80, 'eye')
bone('lamps', C + ED * 0.68, C + ED * 0.76, 'eye')
for s, sfx in ((1, '_l'), (-1, '_r')):
    bone('axle' + sfx, (0, 0.40, AZ), (0, 0.60, AZ), 'head', s)
    bone('pod' + sfx, (0, PY, AZ), V((0, PY, AZ)) + PD * 0.2, 'axle' + sfx, s)
    bone('mis' + sfx, V((0, PY, AZ)) + PD * 0.20, V((0, PY, AZ)) + PD * 0.32, 'pod' + sfx, s)
for s, n in ((1, 'fx_muzzle.L'), (-1, 'fx_muzzle.R')):
    bone(n, V((0, PY, AZ)) + PD * 0.42, V((0, PY, AZ)) + PD * 0.52, 'pod_l' if s > 0 else 'pod_r', s)

# ------------------------------------------------------------------ helpers
def stud(b, p, nrm, bone_, r=0.016, color=STEEL_L, mat=0):
    """A cheap bolt head on a surface with the given normal."""
    nrm = V(nrm).normalized()
    p = V(p)
    b.tube([p - nrm * r * 0.4, p + nrm * r * 0.35, p + nrm * r * 0.6], [r, r, r * 0.6], bone_, color, n=6,
           up=nrm.orthogonal(), caps=(False, True), capk=0.4, mat=mat)

def shell(b, name, bone_, mat=0, r0=0.66):
    """An armour plate: a patch of the sphere at its outer radius with side walls down into the frame dome."""
    l0, l1, a0, a1, r1, c, ce, nu, nv, _ = PLATES[name]
    th = r1 - r0
    W, H = (a1 - a0) * D * r1, (l1 - l0) * D * r1
    b.charts.append([W + 2 * th, H + 2 * th, []])
    def at(i, j, r):
        return sp(l0 + (l1 - l0) * j / nu, a0 + (a1 - a0) * i / nv, r)
    def col(i, j):
        return mix(c, ce, ss(0.72, 1.0, max(abs(2 * i / nv - 1), abs(2 * j / nu - 1))))
    def uv(i, j):
        return (th + W * i / nv, th + H * j / nu)
    g = [[b.vert(at(i, j, r1), col(i, j), bone_, 0.5) for j in range(nu + 1)] for i in range(nv + 1)]
    for i in range(nv):
        for j in range(nu):
            u = (uv(i, j), uv(i + 1, j), uv(i + 1, j + 1), uv(i, j + 1))
            b.face((g[i][j], g[i + 1][j], g[i + 1][j + 1], g[i][j + 1]), u, mat, u)
    loop = ([(i, 0) for i in range(nv + 1)] + [(nv, j) for j in range(1, nu + 1)]
            + [(i, nu) for i in range(nv - 1, -1, -1)] + [(0, j) for j in range(nu - 1, 0, -1)])
    def uvin(i, j):
        u, v = uv(i, j)
        return (u + th * ((i == nv) - (i == 0)), v + th * ((j == nu) - (j == 0)))
    inner = [b.vert(at(i, j, r0), mix(c, FRAME, 0.6), bone_, 0.5) for i, j in loop]
    for k in range(len(loop)):
        k1 = (k + 1) % len(loop)
        (i, j), (i1, j1) = loop[k], loop[k1]
        u = (uv(i, j), uv(i1, j1), uvin(i1, j1), uvin(i, j))
        b.face((g[i][j], g[i1][j1], inner[k1], inner[k]), u, mat, u)
        b.charts[-1][2][-1].smooth = False
        b.bm.edges.get((g[i][j], g[i1][j1])).smooth = False

# ------------------------------------------------------------------ model
def ring_col(t, th, co):
    if 0.06 < co.z < 0.21 and hypot(co.x, co.y) > 0.9:   # hazard band: slanted stripes, four columns of the lathe each
        return YEL if (round(th / (2 * pi / 64)) + (co.z > 0.13)) % 4 < 2 else BLACK
    if hypot(co.x, co.y) < 0.9 and co.z > 0.28:          # the lid under the head: only Construct shows it
        return mix(FRAME, STEEL_D, ss(0.2, 0.8, hypot(co.x, co.y)))
    return mix(STEEL_D, STEEL, 0.35 + 0.65 * ss(0.0, 0.25, co.z))

def build_base(b):
    lathe(b, [(0.60, 0), (0.95, 0), (0.95, 0.055), (0.915, 0.068), (0.915, 0.202), (0.945, 0.215), (0.945, 0.262),
              (0.90, 0.285), (0.80, 0.285), (0.80, LID), (0.012, LID)], 'root', ring_col, n=64, mat=STEELM)
    for j in range(16):   # bolts on the upper flange, between the clamps
        a = (j + 0.5) * 22.5 * D
        stud(b, P(0.945, a, 0.240), rad(a), 'root', 0.017, STEEL_L, STEELM)
        stud(b, P(0.95, a, 0.028), rad(a), 'root', 0.017, STEEL_L, STEELM)
    for i in range(8):
        a = i * 45 * D
        bn = 'clamp%d' % i
        if i % 2 == 0:   # grey clamps on the axes: their outer faces are the edge of the footprint
            box(b, P(0.80, a, 0.125), P(0.997, a, 0.125), 0.115, 0.125, bn, edge(STEEL, STEEL_L), Z, e=7, n=16, mat=STEELM, bev=0.14)
            box(b, P(0.86, a, 0.262), P(0.975, a, 0.262), 0.085, 0.022, bn, edge(STEEL_L, STEEL), Z, e=7, n=12, mat=STEELM)
            for sx in (-1, 1):
                stud(b, P(0.988, a, 0.17) + tan(a) * 0.07 * sx, rad(a), bn, 0.017, STEEL_L, STEELM)
                stud(b, P(0.988, a, 0.07) + tan(a) * 0.07 * sx, rad(a), bn, 0.017, STEEL_L, STEELM)
        else:            # navy saddles on the diagonals, taller than the ring, with a grey foot block
            box(b, P(0.78, a, 0.155), P(0.995, a, 0.155), 0.165, 0.155, bn, edge(NAVY, NAVY_L), Z, e=7, n=16, bev=0.16)
            box(b, P(0.84, a, 0.318), P(0.965, a, 0.318), 0.115, 0.024, bn, edge(NAVY_L, NAVY), Z, e=7, n=12)
            box(b, P(0.95, a, 0.075), P(1.03, a, 0.075), 0.075, 0.075, bn, edge(STEEL, STEEL_L), Z, e=7, n=12, mat=STEELM, bev=0.14)
            for sx in (-1, 1):
                stud(b, P(1.0, a, 0.24) + tan(a) * 0.115 * sx, rad(a), bn, 0.017, STEEL_L)
                stud(b, P(0.90, a, 0.342) + tan(a) * 0.075 * sx, Z, bn, 0.015, STEEL_L)

def build_head(b):
    # --- collar and frame dome
    cyl(b, (0, 0, LID - 0.02), (0, 0, 0.405), 0.765, 'head', edge(STEEL, STEEL_L, 0.9), X, n=48, mat=STEELM, bev=0.03)
    fs = [i * 86 / 9 * D for i in range(10)]
    b.tube([(0, 0, HZ + RC * sin(f)) for f in fs], [RC * cos(f) for f in fs], 'head',
           lambda t, th, co: mix(FRAME, STEEL_D, ss(0.4, 1.1, co.z) * 0.7), n=40, up=X, mat=STEELM, capk=0.1)
    # --- armour plates
    for n, v in PLATES.items():
        if not v[9]:
            shell(b, n, n, mat=STEELM if v[5] is STEEL else PLATE)
    for la in (-17, 17):
        for a in (70, 96, 122, 148, 167):
            stud(b, sp(la, a, RP), sp(la, a, 1) - C, 'band', 0.017)
        for a in (77, 111):
            stud(b, sp(la * 0.6, a, 0.772), sp(la * 0.6, a, 1) - C, 'top', 0.015, STEEL_L, STEELM)
        stud(b, sp(la, 57.5, 0.785), sp(la, 57.5, 1) - C, 'brow', 0.017)
        stud(b, sp(la * 0.6, 153, 0.770), sp(la * 0.6, 153, 1) - C, 'rear', 0.015, STEEL_L, STEELM)
    for j in range(4):   # the slots of the rear vent
        p = sp(0, 145 + 5.5 * j, 0.772)
        box(b, p - Y * 0.10, p + Y * 0.10, 0.012, 0.008, 'rear', BLACK, sp(0, 145 + 5.5 * j, 1) - C, e=5, n=8, mat=STEELM)
    for s, sfx in ((1, '_l'), (-1, '_r')):
        b.side = s
        for n, v in PLATES.items():
            if v[9]:
                shell(b, n, n + sfx)
        for n, a0 in (('yf', 4), ('ym', 61), ('yb', 122)):
            for la, a in ((27, a0 + 5), (27, a0 + 49), (43.5, a0 + 6), (43.5, a0 + 48)):
                if n == 'ym' or la < 28:
                    stud(b, sp(la, a, RP), sp(la, a, 1) - C, n + sfx, 0.017, YEL_L)
        for n, a0 in (('nf', 2), ('nb', 149)):
            for la, a in ((32, a0 + 4.5), (32, a0 + 24.5), (48.5, a0 + 14.5)):
                stud(b, sp(la, a, 0.765), sp(la, a, 1) - C, n + sfx, 0.017, STEEL_L)
        # --- hub, axle and pod
        ax = 'axle' + sfx
        cyl(b, (0, 0.40, AZ), (0, 0.655, AZ), 0.27, ax, edge(STEEL, STEEL_L, 0.9), Z, n=24, mat=STEELM, bev=0.08)
        cyl(b, (0, 0.655, AZ), (0, 0.705, AZ), 0.225, ax, STEEL_D, Z, n=20, mat=STEELM, bev=0.1)
        cyl(b, (0, 0.70, AZ), (0, 0.86, AZ), 0.155, ax, STEEL, Z, n=16, mat=STEELM, rings=2)
        for j in range(8):
            a = (j + 0.5) * 45 * D
            stud(b, V((0.245 * cos(a), 0.655, AZ + 0.245 * sin(a))), Y, ax, 0.017, STEEL_L, STEELM)
        pod, pc = 'pod' + sfx, V((0, PY, AZ))
        box(b, pc - PD * 0.25, pc + PD * 0.27, 0.190, 0.270, pod, edge(NAVY, NAVY_L), PU, e=5, n=20, bev=0.12)
        box(b, pc + PD * 0.255, pc + PD * 0.345, 0.212, 0.292, pod, edge(YEL, YEL_L), PU, e=5, n=20, bev=0.10)
        box(b, pc - PD * 0.275, pc - PD * 0.195, 0.205, 0.285, pod, edge(YEL, YEL_D), PU, e=5, n=20, bev=0.10)
        box(b, pc + PD * 0.33, pc + PD * 0.358, 0.168, 0.248, pod, STEEL_D, PU, e=5, n=16, mat=STEELM, bev=0.05)
        for sy in (-1, 1):   # grey straps with bolts on both flanks
            q = pc + Y * 0.19 * sy
            box(b, q - PD * 0.16 + PU * 0.17, q + PD * 0.16 + PU * 0.17, 0.045, 0.016, pod, STEEL, Y * sy, e=6, n=8, mat=STEELM)
            for sd in (-1, 1):
                stud(b, q + PD * 0.11 * sd + PU * 0.17 + Y * 0.016 * sy, Y * sy, pod, 0.015, STEEL_L, STEELM)
                stud(b, q + PD * 0.19 * sd - PU * 0.15 + Y * 0.004 * sy, Y * sy, pod, 0.016, STEEL_L)
        for col_, dy, du in ((0, -0.073, 0.026), (1, 0.073, -0.026)):   # eight missile noses, the two columns staggered
            for r in range(4):
                p = pc + Y * dy + PU * (du + (r - 1.5) * 0.112) + PD * 0.33
                b.tube([p, p + PD * 0.035, p + PD * 0.07, p + PD * 0.095], [0.052, 0.050, 0.034, 0.012], 'mis' + sfx,
                       lambda t, th, co: mix(STEEL, STEEL_L, t), n=8, up=PU, mat=STEELM, caps=(False, True), capk=0.3)
    b.side = 1
    # --- the scanner eye: housing, cheeks, bezel, lens with a bright pupil, chin vent and two small lamps
    cyl(b, C + ED * 0.58, C + ED * 0.795, 0.255, 'eye', edge(STEEL, STEEL_L, 0.9), EU, n=24, mat=STEELM, bev=0.12)
    cyl(b, C + ED * 0.78, C + ED * 0.835, 0.178, 'eye', STEEL_D, EU, n=20, mat=STEELM, bev=0.15)
    box(b, C + ED * 0.60 + EU * 0.235, C + ED * 0.79 + EU * 0.235, 0.115, 0.040, 'eye', edge(STEEL_L, STEEL), EU, e=6, n=12, mat=STEELM)
    box(b, C + ED * 0.62 - EU * 0.265, C + ED * 0.80 - EU * 0.265, 0.120, 0.050, 'eye', STEEL_D, EU, e=6, n=12, mat=STEELM)
    for j in range(5):
        p = C + ED * 0.803 - EU * 0.265 + Y * (j - 2) * 0.042
        box(b, p - EU * 0.032, p + EU * 0.032, 0.009, 0.006, 'eye', BLACK, ED, e=5, n=8, mat=STEELM)
    b.blob(C + ED * 0.835, Y * 0.135, 0.135, 0.060, 'lens', BLACK, up=ED, n=20, k=8, mat=GLOWM)
    b.blob(C + ED * 0.880, Y * 0.055, 0.055, 0.030, 'lens', BLACK, up=ED, n=12, k=6, mat=HOT)
    for dy, du, r in ((0.150, -0.150, 0.030), (-0.185, -0.085, 0.020)):
        lamp(b, C + ED * 0.795 + Y * dy + EU * du, ED, r, 'eye', 'lamps', STEEL_D, GLOWM, mat=STEELM)
    for dy, du in ((0.20, 0.10), (-0.20, 0.10)):   # two short light bars beside the lens
        p = C + ED * 0.797 + Y * dy + EU * du
        box(b, p - Y * 0.022, p + Y * 0.022, 0.010, 0.008, 'lamps', BLACK, ED, e=5, n=8, mat=GLOWM)

def build(b):
    build_base(b)
    build_head(b)

# ------------------------------------------------------------------ clips
CLAMPS = ['clamp%d' % i for i in range(8)]
SIDES = ('_l', '_r')
MOVED = CLAMPS + ['lens', 'lamps', 'mis_l', 'mis_r']
SCALED = CLAMPS + ['head', 'eye', 'lens'] + PNAMES + [n + s for n in ('axle', 'pod') for s in SIDES]

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    """The head sweeps left and right once per loop, the pods nod against each other, the lens breathes."""
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    yaw = Rz(16 * D * sin(w))
    fk['head'] = (yaw,)
    for sfx, ph in (('_l', 0.6), ('_r', 0.6 + pi)):
        fk['pod' + sfx] = (yaw @ Ry(-5 * D * sin(w + ph)) @ yaw.inverted(),)
    s = 1 + 0.07 * (0.5 - 0.5 * cos(2 * w))
    sc['lens'] = (s, s, s)
    return fk, planted, sc

CONSTRUCT = 72
GONE = (0.02, 0.02, 0.02)

def pop(f, t0, dur=5.0):
    """Scale of a part that grows out of its hiding place, overshoots a little and settles."""
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.7, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

PLATE_T = dict(band=28, top=32, rear=33, brow=35, yb_l=30, yb_r=31, ym_l=33, ym_r=34, yf_l=36, yf_r=37,
               nb_l=38, nb_r=39, nf_l=40, nf_r=41)

def construct(f):
    """Base ring first, then the clamps, the frame dome, the armour plates, the eye, the axle and the pods, the
    missiles, and last the lights."""
    fk, sc = rest()
    for i, n in enumerate(CLAMPS):
        sc[n] = pop(f, 1 + 1.3 * i)
    wide = curve([(10, 0.02, 's'), (16, 1.0, 'o')], f)
    sc['head'] = (wide, curve([(14, 0.03, 's'), (25, 1.04, 'o'), (28, 1.0, 's')], f), wide)
    for n, t0 in PLATE_T.items():
        sc[n] = pop(f, t0)
    sc['eye'] = pop(f, 40, 6)
    for sfx in SIDES:
        thick = curve([(42, 0.3, 's'), (46, 1.0, 'o')], f)
        sc['axle' + sfx] = (thick, curve([(42, 0.02, 's'), (49, 1.0, 'o')], f), thick)
        sc['pod' + sfx] = pop(f, 48, 6)
        level = curve([(52, 1.0, 's'), (59, -0.08, 'i'), (61, 0.0, 's')], f)   # pods come out level, then tilt up
        fk['pod' + sfx] = (Ry(TILT * level),)
        out = curve([(60, 1.0, 's'), (65, 0.0, 'o')], f)
        fk['mis' + sfx] = (I4, tuple(PD * -0.13 * out))
    dark = curve([(64, 1.0, 's'), (67, 0.0, 'o')], f)
    fk['lens'] = (I4, tuple(ED * -0.15 * dark))
    g = curve([(64, 0.6, 's'), (67.5, 1.15, 'o'), (70, 1.0, 's')], f)
    sc['lens'] = (g, g, g)
    fk['lamps'] = (I4, tuple(ED * -0.07 * curve([(67, 1.0, 's'), (69, 0.0, 'o')], f)))
    return fk, planted, sc

UNIT = dict(
    slug='flak_array_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/flak_array_dome_idle.png',
    describe='a squat armoured anti-air missile turret: a round grey steel base ring with a black-and-yellow hazard-stripe band and bolted grey and navy blue clamps, on it a dome of riveted yellow and navy blue armour plates with a navy band and a grey plate over the top, one big round glowing cyan scanner lens in a grey housing on the front, and on either side a thick axle carrying a boxy navy blue missile launcher pod with yellow frames, tilted upward, with eight grey missile noses in its face',
    paint_style='worn riveted steel in grey, plated armour in yellow and navy blue with black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, grey missile noses, one glowing cyan lens and small cyan lamps.',
    paint_notes={v: 'The round glowing lens and its grey housing exist only on the front of the building: paint no lens, eye or lamp here.' for v in ('side', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
