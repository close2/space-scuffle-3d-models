"""Radar Beacon Dome (automaton_directorate building, footprint 1 x 1 cell = 1 x 1 m): a faceted armoured dome of navy
and yellow plates on a round grey curb with blocks, a big tilted octagonal steel frame on the front holding a round
glowing radar screen, and an octagonal cap with an antenna mast on top. No weapon.
Run: ../../kit/unit.sh buildings/radar_beacon_dome stills clip=Idle clip=Construct

Everything that lights up is a constant emissive material, so the clips work with bones alone: the sweep line of the
screen and the mast turn once per Idle loop, a lens shrinks into its dark housing to go out, and in Construct the
dark inner dome grows out of the base, the armour sectors pop out of it and the screen swells out of its backing."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STONE = L(0.44, 0.44, 0.43); STONE_L = L(0.56, 0.56, 0.54); STONE_D = L(0.30, 0.30, 0.31)
STEEL = L(0.50, 0.51, 0.52); STEEL_L = L(0.66, 0.67, 0.67); STEEL_D = L(0.27, 0.28, 0.30)
NAVY = L(0.20, 0.30, 0.48); NAVY_L = L(0.30, 0.42, 0.62); NAVY_D = L(0.12, 0.18, 0.31)
YEL = L(0.86, 0.64, 0.15); YEL_D = L(0.60, 0.43, 0.10); BLACK = L(0.07, 0.07, 0.08)
SCREEN_OFF = L(0.05, 0.13, 0.18)
PLATE, STEELM, GLOWM, HOT, CORE = range(5)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.10, 0.66, 0.68), emit=0.7, rough=0.3),        # the screen and the lamps
    dict(name='GlowHot', color=L(0.62, 0.95, 1.0), emit=1.5, rough=0.3),       # grid lines and the sweep line
    dict(name='Core', rough=0.6, coat=0.1, metallic=0.5, paint=False),         # inner dome and screen backing
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D30 = pi / 6

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

# ------------------------------------------------------------------ dimensions (metres)
CURB = 0.07                                   # top of the base
# the armour: a 12-sided dome in three bands; (apothem, z) of the outer and the inner surface at the band edges
PROF = [(0.440, 0.060), (0.405, 0.260), (0.300, 0.420), (0.185, 0.505)]
PROF_IN = [(0.412, 0.060), (0.379, 0.248), (0.281, 0.398), (0.173, 0.477)]
CORE_R, CORE_H, CORE_ZC = 0.40, 0.44, 0.055   # the dark inner dome: radius, height, centre
SEC_HEAD = V((0, 0, 0.20))                    # the sectors shrink toward this point to hide inside the inner dome
SC_C = V((0, 0, 0.06)); SC_E = radians(28)    # the screen looks along SC_N from the dome's centre
SC_N = V((cos(SC_E), 0, sin(SC_E))); SC_V = V((-sin(SC_E), 0, cos(SC_E)))
CAP_Z = 0.545
TOP = 0.85
FD = 0.462                                    # face of the screen frame, along SC_N from SC_C

def F(d, u=0.0, v=0.0):
    """A point of the screen: d along its normal from the dome's centre, u to the left (+Y), v up in its plane."""
    return SC_C + SC_N * d + Y * u + SC_V * (v + 0.012)

def pp(fi, j, s, t, out=0.0):
    """Point and normal on armour panel fi (face centre at fi * 30 degrees) of band j: s metres along the face,
    t from the band's lower to its upper edge, `out` above the surface."""
    a = fi * D30
    (r0, z0), (r1, z1) = PROF[j], PROF[j + 1]
    nrm = (rad(a) * (z1 - z0) + Z * (r0 - r1)).normalized()
    return P(r0 + (r1 - r0) * t, a, z0 + (z1 - z0) * t) + tan(a) * s + nrm * out, nrm

def sec(fi): return 'sec%d' % (((fi + 1) % 12) // 3)

# panel colours by |face| and band: 0 front (behind the screen frame), 3 the flanks (under the yellow strap), 6 rear
PANEL = {0: (NAVY, NAVY, STEEL), 1: (NAVY, NAVY, NAVY), 2: (YEL, YEL, NAVY), 3: (YEL, STEEL, YEL),
         4: (NAVY, YEL, NAVY), 5: (NAVY, NAVY, YEL), 6: (NAVY, NAVY, STEEL)}

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('core', (0, 0, 0.045), (0, 0, 0.20), 'root')
for k in range(4):
    bone('sec%d' % k, SEC_HEAD, SEC_HEAD + rad(k * pi / 2) * 0.15, 'core')
for k, s in enumerate((1, -1)):
    p, nrm = pp(s, 0, 0, 0.42, -0.012)
    bone('bl%d' % k, p, p + nrm * 0.05, sec(s))
bone('frame', F(0.33), F(0.45), 'core')
bone('screen', F(FD + 0.007), F(FD + 0.045), 'frame')
bone('grid', F(FD + 0.007), F(FD + 0.045), 'frame')
bone('sweep', F(FD + 0.007), F(FD + 0.045), 'frame')
FL = [(0.186, -0.045), (0.172, -0.088), (-0.186, 0.045), (-0.172, 0.088)]   # frame lamps (u, v)
for k, (u, v) in enumerate(FL):
    bone('fl%d' % k, F(FD - 0.007, u, v), F(FD + 0.025, u, v), 'frame')
bone('cap', (0, 0, 0.49), (0, 0, 0.57), 'core')
bone('mast', (0, 0, 0.59), (0, 0, 0.71), 'cap')
bone('tip', (0, 0, 0.812), (0, 0, 0.85), 'mast')

# ------------------------------------------------------------------ model
def stone(t, th, co):
    h = hsh(round(th / (pi / 8)), round(co.z * 30))
    if hypot(co.x, co.y) < 0.43 and co.z > 0.05:   # the floor under the dome: only Construct shows it
        return mix(STONE_D, STEEL_D, 0.5)
    return mix(mix(STONE_D, STONE, 0.4 + 0.6 * h), STONE_L, ss(0.02, 0.07, co.z) * 0.6)

def panel_col(c, fi, j):
    dark = {id(NAVY): NAVY_D, id(YEL): YEL_D}.get(id(c), STEEL_D)
    tone = mix(c, dark, 0.25 * hsh(fi, j, 3))
    def f(t, th, co):
        if hypot(co.x, co.y) < PROF_IN[j][0] / cos(D30 / 2) - 0.02 and t > 0.5:   # inner faces: Construct only
            return STEEL_D
        return mix(tone, dark, 0.5 * ss(0.14, 0.06, co.z))
    return f

def base(b):
    lathe(b, [(0.012, 0), (0.475, 0), (0.475, 0.052), (0.458, CURB), (0.012, CURB)], 'root', stone, n=32)
    for k in range(1, 8):   # blocks on the curb; the ones on the axes reach the edge of the cell
        a = k * pi / 4
        w = 0.075 if k % 2 == 0 else 0.055
        c = P(0.468, a, 0.045)
        box(b, c - tan(a) * w, c + tan(a) * w, 0.032, 0.045, 'root', edge(STONE, STONE_L), Z, e=7, n=12, bev=0.14)
        rivet(b, P(0.462, a, 0.09), Z, 'root', 0.011, STEEL_L)
    # front: a vent block between two posts
    c = V((0.458, 0, 0.065))
    box(b, c - Y * 0.105, c + Y * 0.105, 0.042, 0.065, 'root', edge(STEEL, STEEL_L), Z, e=7, n=12, mat=STEELM, bev=0.14)
    for s in (-1, 1):
        p = V((0.468, 0.125 * s, 0))
        box(b, p, p + Z * 0.15 - X * 0.02, 0.022, 0.032, 'root', edge(STONE, STONE_L), X, e=6, n=8, bev=0.2)
    for j in range(5):
        p = V((0.4965, (j - 2) * 0.034, 0.045))
        box(b, p, p + Z * 0.055, 0.008, 0.0035, 'root', BLACK, X, e=6, n=8, mat=STEELM)
    for s in (-1, 1):   # a grey machine block at the foot of either yellow strap
        c = V((0, 0.452 * s, CURB))
        box(b, c, c + Z * 0.13 - Y * 0.035 * s, 0.07, 0.036, 'root', edge(STEEL, STEEL_L), Y, e=7, n=12, mat=STEELM, bev=0.16)
        box(b, c + Z * 0.035 + Y * 0.030 * s, c + Z * 0.095 + Y * 0.012 * s, 0.04, 0.012, 'root', STEEL_D, Y, e=6, n=8, mat=STEELM)

def armour(b):
    # the dark inner dome with its frame of ribs
    fs = [radians(90) + (radians(5) - radians(90)) * i / 7 for i in range(8)]
    def core_col(t, th, co):
        rib = max(ss(0.80, 0.97, cos(6 * th) ** 2), ss(0.75, 0.95, cos(co.z * 26) ** 2))
        return mix(BLACK, STEEL_D, 0.25 + 0.75 * rib)
    b.tube([(0, 0, CORE_ZC + CORE_H * cos(f)) for f in fs], [CORE_R * sin(f) for f in fs], 'core', core_col,
           n=24, up=X, mat=CORE, capk=0.1)
    k = 1 / cos(D30 / 2)   # lathe takes the corner radius
    for fi in range(-5, 7):
        a, bn = fi * D30, sec(fi)
        for j in range(3):
            (r0, z0), (r1, z1), (q0, y0), (q1, y1) = PROF[j], PROF[j + 1], PROF_IN[j], PROF_IN[j + 1]
            col = panel_col(PANEL[abs(fi)][j], fi, j)
            lathe(b, [(q0 * k, y0), (r0 * k, z0), (r1 * k, z1), (q1 * k, y1)], bn, col, n=1, a0=a - D30 / 2, a1=a + D30 / 2)
            if j < 2 and abs(fi) not in (0, 3):
                hw = (r1 if j else r0 * 0.5 + r1 * 0.5) * 0.268 - 0.024
                for s in (-1, 1):
                    p, nrm = pp(fi, j, hw * s, 0.84 if j == 0 else 0.80)
                    rivet(b, p, nrm, bn, 0.011, STEEL_L)
    for s in (-1, 1):
        # yellow strap over the flank, with a bolted grey block
        for j, (w, c) in enumerate(((0.082, YEL), (0.070, YEL), (0.045, YEL))):
            p0, nrm = pp(3 * s, j, 0, 0.03, 0.010)
            p1, _ = pp(3 * s, j, 0, 0.97, 0.010)
            box(b, p0, p1, w, 0.014, sec(3 * s), edge(c, YEL_D, 0.8), nrm, e=7, n=12, bev=0.2)
        p0, nrm = pp(3 * s, 1, 0, 0.22, 0.028)
        p1, _ = pp(3 * s, 1, 0, 0.80, 0.028)
        box(b, p0, p1, 0.050, 0.014, sec(3 * s), edge(STEEL, STEEL_L, 0.8), nrm, e=7, n=12, mat=STEELM, bev=0.2)
        for sx in (-1, 1):
            for t in (0.30, 0.72):
                p, _ = pp(3 * s, 1, 0.034 * sx, t, 0.042)
                rivet(b, p, nrm, sec(3 * s), 0.009, STEEL_L, mat=STEELM)
            p, n0 = pp(3 * s, 0, 0.060 * sx, 0.85, 0.024)
            rivet(b, p, n0, sec(3 * s), 0.011, STEEL_L)
        # yellow clamp beside the cap at the rear, and one at the front quarter
        for fi in (5 * s, 2 * s):
            p0, nrm = pp(fi, 2, 0, 0.10, 0.010)
            p1, _ = pp(fi, 2, 0, 0.92, 0.010)
            box(b, p0, p1, 0.040, 0.013, sec(fi), edge(YEL, YEL_D, 0.8), nrm, e=7, n=12, bev=0.2)
            p, _ = pp(fi, 2, 0, 0.62, 0.022)
            box(b, p - tan(fi * D30) * 0.022, p + tan(fi * D30) * 0.022, 0.022, 0.006, sec(fi), STEEL_D, nrm, e=6, n=8, mat=STEELM)
        # a round lamp low on the front quarter
        p, nrm = pp(s, 0, 0, 0.42, 0.012)
        lamp(b, p, nrm, 0.024, sec(s), 'bl%d' % (0 if s == 1 else 1), STEEL, GLOWM, mat=STEELM)

def screen(b):
    up8 = Matrix.Rotation(radians(22.5), 4, SC_N) @ SC_V   # turns the octagon so that it has flats on its axes
    cyl(b, F(FD - 0.032), F(FD), 0.225, 'frame', edge(STEEL, STEEL_L, 0.85), up8, n=8, mat=STEELM, bev=0.06)
    cyl(b, F(FD - 0.007), F(FD + 0.011), 0.176, 'frame', STEEL_L, SC_V, n=24, mat=STEELM, bev=0.05)
    cyl(b, F(FD - 0.007), F(FD + 0.0135), 0.158, 'frame', SCREEN_OFF, SC_V, n=24, mat=CORE, bev=0.02)
    for k in range(8):
        a = radians(22.5 + 45 * k)
        rivet(b, F(FD, 0.203 * cos(a), 0.203 * sin(a)), SC_N, 'frame', 0.011, STEEL_L, mat=STEELM)
    box(b, F(FD + 0.002, -0.07, 0.192), F(FD + 0.002, 0.07, 0.192), 0.010, 0.004, 'frame', YEL, SC_N, e=6, n=8)   # hazard strip
    for u, v in ((0.0, -0.192), (0.136, 0.136), (-0.136, -0.136)):   # screw tabs on the frame
        t = V((-v, u)).normalized() * 0.02
        box(b, F(FD + 0.002, u - t.x, v - t.y), F(FD + 0.002, u + t.x, v + t.y), 0.011, 0.005, 'frame', STEEL, SC_N, e=6, n=8, mat=STEELM)
    for k, (u, v) in enumerate(FL):
        b.blob(F(FD + 0.003, u, v), Y * 0.013, 0.013, 0.007, 'fl%d' % k, BLACK, up=SC_N, n=8, k=4, mat=GLOWM)
    # the glowing lens, its grid and the sweep line
    b.blob(F(FD + 0.014), SC_V * 0.155, 0.155, 0.010, 'screen', BLACK, up=SC_N, n=24, k=10, mat=GLOWM)
    g = FD + 0.0255
    for r in (0.075, 0.135):
        pts = [F(g, r * cos(2 * pi * i / 24), r * sin(2 * pi * i / 24)) for i in range(25)]
        b.tube(pts, [(0.003, 0.002)] * 25, 'grid', BLACK, n=4, up=SC_N, mat=HOT, caps=(False, False))
    for off in (-0.09, 0.0, 0.09):
        h = sqrt(0.147 ** 2 - off ** 2)
        b.tube([F(g, -h, off), F(g, h, off)], [(0.002, 0.002)] * 2, 'grid', BLACK, n=4, up=SC_N, mat=HOT)
        b.tube([F(g, off, -h), F(g, off, h)], [(0.002, 0.002)] * 2, 'grid', BLACK, n=4, up=SC_N, mat=HOT)
    b.tube([F(g + 0.004, 0, -0.004), F(g + 0.004, 0, 0.05), F(g + 0.004, 0, 0.145)], [(0.004, 0.003), (0.008, 0.003), (0.016, 0.003)],
           'sweep', BLACK, n=6, up=SC_N, mat=HOT, capk=0.2)

def top(b):
    lathe(b, [(0.012, 0.485), (0.205, 0.485), (0.205, 0.525), (0.182, CAP_Z), (0.012, CAP_Z)], 'cap',
          lambda t, th, co: mix(STEEL, STEEL_L, ss(0.51, 0.55, co.z) * 0.6), n=8, a0=pi / 8, sides=8, mat=STEELM)
    for k in range(8):
        rivet(b, P(0.172, k * pi / 4, CAP_Z), Z, 'cap', 0.011, STEEL_L, mat=STEELM)
    cyl(b, (0, 0, CAP_Z - 0.005), (0, 0, 0.567), 0.105, 'cap', edge(STEEL, STEEL_L, 0.9), X, n=20, mat=STEELM, bev=0.08)
    b.tube([(0, 0, 0.565), (0, 0, 0.578), (0, 0, 0.598)], [0.074, 0.070, 0.046], 'cap', STEEL, n=16, up=X, mat=STEELM, capk=0.05)
    # the mast turns: lower tube with a fin, a sleeve with a small light, the thin upper tube and its glowing ring
    cyl(b, (0, 0, 0.585), (0, 0, 0.675), 0.033, 'mast', STEEL, X, n=12, mat=STEELM)
    box(b, (0.046, 0, 0.590), (0.040, 0, 0.665), 0.008, 0.016, 'mast', STEEL_L, X, e=6, n=8, mat=STEELM)
    cyl(b, (0, 0, 0.660), (0, 0, 0.715), 0.040, 'mast', STEEL, X, n=12, mat=STEELM)
    box(b, (0.039, -0.012, 0.690), (0.039, 0.012, 0.690), 0.006, 0.008, 'mast', BLACK, X, e=5, n=8, mat=GLOWM)
    cyl(b, (0, 0, 0.710), (0, 0, 0.820), 0.021, 'mast', STEEL, X, n=10, mat=STEELM)
    cyl(b, (0, 0, 0.802), (0, 0, 0.822), 0.0255, 'tip', BLACK, X, n=10, mat=GLOWM, bev=0.3)
    cyl(b, (0, 0, 0.818), (0, 0, TOP), 0.022, 'mast', STEEL_L, X, n=10, mat=STEELM, bev=0.3)

def build(b):
    base(b)
    armour(b)
    screen(b)
    top(b)

# ------------------------------------------------------------------ clips
MOVED = ['cap', 'mast', 'sweep']
SCALED = (['core', 'frame', 'screen', 'grid', 'sweep', 'tip', 'bl0', 'bl1'] + ['sec%d' % k for k in range(4)]
          + ['fl%d' % k for k in range(4)])
GONE = (0.02, 0.02, 0.02)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

def u3(s): return (s, s, s)

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['sweep'] = (Matrix.Rotation(-w, 4, SC_N), (0, 0, 0))   # clockwise on the screen, once per loop
    fk['mast'] = (Rz(w), (0, 0, 0))
    for k in range(4):   # the frame lamps blink one after another
        sc['fl%d' % k] = u3(1 + 0.35 * max(0.0, cos(w - k * pi / 2)) ** 4)
    sc['tip'] = (1 + 0.22 * sin(w) ** 2, 1.0, 1 + 0.22 * sin(w) ** 2)
    for k in range(2):
        sc['bl%d' % k] = u3(1 + 0.10 * sin(w + k * pi) )
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur, lo=0.02, over=1.08):
    """Scale of a part that swells from lo, overshoots and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.7, over, 'o'), (t0 + dur, 1.0, 's')], f)

def construct(f):
    fk, sc = rest()
    sc['core'] = (1.0, curve([(2, 0.02, 's'), (13, 1.03, 'o'), (16, 1.0, 's')], f), 1.0)   # the inner dome grows out of the base
    for k, t0 in enumerate((24, 18, 30, 21)):   # the armour sectors pop out of it: flank, rear, flank, front last
        sc['sec%d' % k] = u3(pop(f, t0, 7, 0.68, 1.035))
    fk['cap'] = (I4, (0, 0, curve([(33, -0.14, 's'), (38, 0.008, 'o'), (40, 0.0, 's')], f)))
    sc['frame'] = u3(pop(f, 37, 8, 0.02, 1.05))
    fk['mast'] = (I4, (0, 0, curve([(44, -0.33, 's'), (51, 0.01, 'o'), (53, 0.0, 's')], f)))
    for k in range(2):
        sc['bl%d' % k] = u3(pop(f, 53 + 2 * k, 4, 0.02, 1.2))
    sc['screen'] = u3(pop(f, 55, 5, 0.02, 1.03))
    sc['grid'] = u3(pop(f, 59, 4, 0.02, 1.0))
    for k in range(4):
        sc['fl%d' % k] = u3(pop(f, 60 + 1.5 * k, 3, 0.02, 1.3))
    sc['sweep'] = u3(pop(f, 63, 3, 0.02, 1.0))
    g = pop(f, 65, 4, 0.5, 1.3)
    sc['tip'] = (g, 1.0, g)
    return fk, planted, sc

UNIT = dict(
    slug='radar_beacon_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/radar_beacon_dome_idle.png',
    describe='a small armoured radar dome: a faceted dome of riveted navy blue and yellow armour plates on a round grey stone and steel curb with blocks, a big tilted octagonal grey steel frame on its front holding a round glowing cyan radar screen with a grid, a yellow armour strap with a grey bolted block over either flank, a grey vent block at the front of the curb, and on top an octagonal grey steel cap with a short grey antenna mast that has a cyan ring near its tip',
    paint_style='worn riveted steel and stone in grey, plated armour in navy blue and yellow with a few black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, a glowing cyan radar screen and small round cyan lamps.',
    paint_notes={v: 'The radar screen and the vent block exist only on the front of the building: paint no screen here.' for v in ('side', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
