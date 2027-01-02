"""Duplicator Module Pod (automaton_directorate annex, footprint 2 x 2 cells = 2 x 2 m): an eight-sided steel bunker.
A grey plinth with hazard-striped buttresses at the corners, a wall with a yellow door in front (+X), yellow vent
panels on the diagonals and framed plates on the flanks, and above it a ring of chunky sloped armour blocks, navy
with a cyan lamp on the four axis faces and yellow with a hazard band on the four diagonals, joined by riveted grey
straps. The sunken roof deck carries two duplicator tanks lying along X: grey drums whose glowing orange cores show
between the hoops, each with a control box, and a pipe elbow at the front end. A cyan conduit runs round the rim.
Run: ../../kit/unit.sh buildings/duplicator_module_pod stills clip=Idle clip=Construct

The model is mirror-symmetric about the XZ plane (the side paint view is mirrored onto both flanks). It has no
weapon. Glow materials are constant, so the lights switch on by geometry: lamp lenses rise out of their housings, the
conduit rises out of the armour and the orange cores swell out of dark inner drums."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.47, 0.47); STEEL_L = L(0.64, 0.64, 0.63); STEEL_D = L(0.27, 0.27, 0.29); FRAME = L(0.17, 0.17, 0.19)
NAVY = L(0.20, 0.29, 0.50); NAVY_L = L(0.33, 0.43, 0.63); NAVY_D = L(0.13, 0.19, 0.34)
YEL = L(0.85, 0.63, 0.16); YEL_L = L(0.93, 0.76, 0.33); YEL_D = L(0.58, 0.42, 0.11); BLACK = L(0.08, 0.08, 0.09)
PLATE, STEELM, GLOWM, HOT, DEEP, ORA, ORA_L, ORA_D, GRN = range(9)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.16, 0.72, 0.86), emit=1.0, rough=0.3),        # lenses and conduit
    dict(name='GlowHot', color=L(0.62, 0.95, 1.0), emit=1.4, rough=0.3),      # pupils and travelling pulses
    dict(name='GlowDeep', color=L(0.08, 0.50, 0.72), emit=0.8, rough=0.3),    # the conduit's darker stretches
    dict(name='Core', color=L(0.95, 0.52, 0.10), emit=1.0, rough=0.3),        # the tanks' glowing cores, three tones
    dict(name='CoreLight', color=L(1.0, 0.72, 0.26), emit=1.2, rough=0.3),
    dict(name='CoreDeep', color=L(0.78, 0.33, 0.06), emit=0.8, rough=0.3),
    dict(name='Green', color=L(0.25, 0.85, 0.30), emit=1.0, rough=0.3),       # control-box dots
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

# ------------------------------------------------------------------ dimensions (metres)
PL = 0.95                # plinth apothem; the bolts of the foot blocks and the door handle reach the footprint edge at 1.0
WALL = 0.86              # wall apothem
WZ = 0.26                # top of the plinth
AZ = 0.72                # underside of the armour ring
RIM = 1.20               # top of the armour ring
DECK = 1.07              # roof deck
TY, TZ, TR = 0.235, 1.34, 0.19   # tank axis (y, z) and radius
CR, CZ = 0.70, 1.222     # conduit apothem and height
FACES = [i * 45 * D for i in range(8)]            # face 0 is the front; even faces lie on the axes
CORNERS = [(i * 45 + 22.5) * D for i in range(8)]

def loop_pt(s):
    """Point of the conduit at s in 0..1 round the rim, starting at corner 0."""
    k, u = divmod(s % 1.0 * 8, 1)
    r = CR / cos(22.5 * D)
    return P(r, CORNERS[int(k)], CZ).lerp(P(r, CORNERS[(int(k) + 1) % 8], CZ), u)

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('wall', (0, 0, WZ - 0.02), (0, 0, WZ + 0.2), 'root')
for i, a in enumerate(CORNERS):
    bone('butt%d' % i, P(0.86, a, 0.12), P(0.86, a, 0.32), 'root')
    bone('strap%d' % i, P(0.60, a, 0.92), P(0.80, a, 0.92), 'wall')
for i, a in enumerate(FACES):
    bone('low%d' % i, P(0.70, a, 0.50), P(0.90, a, 0.50), 'root' if i == 0 else 'wall')
    bone('blk%d' % i, P(0.58, a, 0.92), P(0.78, a, 0.92), 'wall')
bone('lamps', (0, 0, 0.92), (0, 0, 1.02), 'wall')
bone('conduit', (0, 0, 0.95), (0, 0, 1.05), 'wall')
for i in range(4):
    bone('pulse%d' % i, loop_pt(i / 4), loop_pt(i / 4) + Z * 0.05, 'conduit')
for s, sfx in ((1, '_l'), (-1, '_r')):
    bone('tank' + sfx, (-0.45, TY, DECK - 0.04), (-0.25, TY, DECK - 0.04), 'wall', s)
    bone('drum' + sfx, (-0.42, TY, TZ), (-0.22, TY, TZ), 'tank' + sfx, s)
    bone('dots' + sfx, (0, TY, TZ), (0, TY + 0.1, TZ + 0.1), 'tank' + sfx, s)

# ------------------------------------------------------------------ helpers
def stud(b, p, nrm, bone_, r=0.02, color=STEEL_L, mat=STEELM):
    """A cheap bolt head on a surface with the given normal."""
    nrm = V(nrm).normalized()
    p = V(p)
    b.tube([p - nrm * r * 0.4, p + nrm * r * 0.45, p + nrm * r * 0.7], [r, r, r * 0.6], bone_, color, n=6,
           up=nrm.orthogonal(), caps=(False, True), capk=0.4, mat=mat)

def prism(b, a, prof, hw, bone_, color, mat=PLATE, off=0.0):
    """A flat-faced solid on the face or corner at angle a: the convex cross-section prof [(radius, z), ...] pushed
    out sideways by hw to either side (one number, or one per cross-section point for tapered, faceted blocks),
    off metres along the tangent. color is a linear RGB tuple or fn(position)."""
    U, W = rad(a), tan(a)
    m = len(prof)
    hws = hw if isinstance(hw, (list, tuple)) else [hw] * m
    cf = color if callable(color) else (lambda co: color)
    per = [0.0]
    for i in range(m):
        (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % m]
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    wm = max(hws)
    rmin, zmin = min(r for r, _ in prof), min(z for _, z in prof)
    dr, dz = max(r for r, _ in prof) - rmin, max(z for _, z in prof) - zmin
    b.charts.append([per[-1] + 2 * dr + 0.02, max(2 * wm, dz), []])
    vs = []
    for (r, z), h in zip(prof, hws):
        row = []
        for sg in (-1, 1):
            co = U * r + Z * z + W * (off + sg * h)
            row.append(b.vert(co, cf(co), bone_, 0.5))
        vs.append(row)
    def flat():
        b.charts[-1][2][-1].smooth = False
    for i in range(m):
        i1 = (i + 1) % m
        uv = ((per[i], wm - hws[i]), (per[i], wm + hws[i]), (per[i + 1], wm + hws[i1]), (per[i + 1], wm - hws[i1]))
        b.face((vs[i][0], vs[i][1], vs[i1][1], vs[i1][0]), uv, mat, uv)
        flat()
    for sg, ox in ((0, per[-1] + 0.01), (1, per[-1] + dr + 0.02)):
        uv = [(ox + r - rmin, z - zmin) for r, z in prof]
        b.face([vs[i][sg] for i in range(m)], uv, mat, uv)
        flat()

def plate(b, a, r0, r1, z0, z1, hw, bone_, color, mat=PLATE, bev=0.02, off=0.0):
    """A bevelled slab standing on the face at angle a, from radius r0 out to r1."""
    bev = min(bev, (r1 - r0) * 0.8)
    prism(b, a, [(r0, z0), (r1 - bev, z0), (r1, z0 + bev), (r1, z1 - bev), (r1 - bev, z1), (r0, z1)],
          [hw, hw, hw - bev, hw - bev, hw, hw], bone_, color, mat, off)

def worn(c, cl, z0, z1):
    """Plate colour c, lighter (cl) toward its upper edge."""
    return lambda co: mix(c, cl, 0.75 * ss(z0, z1, co.z))

# ------------------------------------------------------------------ model
def core_col(t, th, co):
    r = hypot(co.x, co.y)
    if co.z > DECK - 0.01:                                   # the roof deck
        return mix(FRAME, STEEL_D, ss(0.1, 0.75, r))
    if co.z > WZ + 0.05:                                     # the wall behind the panels
        return mix(STEEL_D, STEEL, 0.25 + 0.3 * ss(WZ, AZ, co.z))
    if co.z > WZ - 0.01 and r < 0.85:                       # the plinth's top under the wall: only Construct shows it
        return mix(FRAME, STEEL_D, ss(0.1, 0.8, r))
    return mix(STEEL_D, STEEL, 0.35 + 0.65 * ss(0.0, WZ, co.z))

def build_base(b):
    a0 = 22.5 * D
    lathe(b, [(0.012, 0), (PL, 0), (PL, 0.20), (PL - 0.05, WZ), (0.80, WZ), (0.012, WZ)], 'root', core_col, n=8, a0=a0, sides=8, mat=STEELM)
    lathe(b, [(0.5, WZ - 0.02), (WALL, WZ - 0.02), (WALL, AZ + 0.06), (0.74, AZ + 0.06), (0.74, DECK), (0.012, DECK)],
          'wall', core_col, n=8, a0=a0, sides=8, mat=STEELM)
    for i, a in enumerate(CORNERS):   # buttresses with a hazard plate on the foot
        bn = 'butt%d' % i
        prism(b, a, [(0.84, 0), (1.045, 0), (1.045, 0.30), (0.985, 0.40), (0.955, 0.62), (0.84, 0.66)],
              [0.085, 0.085, 0.085, 0.07, 0.06, 0.06], bn, worn(STEEL, STEEL_L, 0.2, 0.62), STEELM)
        plate(b, a, 1.04, 1.053, 0.045, 0.265, 0.06, bn, YEL, bev=0.006)
        for k in range(2):
            prism(b, a, [(1.05, 0.085 + 0.09 * k), (1.057, 0.085 + 0.09 * k), (1.057, 0.125 + 0.09 * k), (1.05, 0.125 + 0.09 * k)],
                  0.06, bn, BLACK)
        stud(b, P(0.968, a, 0.50), rad(a) + Z * 0.25, bn, 0.022)
    for i in (2, 4, 6):               # foot blocks on the flanks and the back: their bolt heads are the footprint edge
        a = FACES[i]
        plate(b, a, 0.90, 0.985, 0.0, 0.215, 0.27, 'root', worn(STEEL, STEEL_L, 0.05, 0.21), STEELM, bev=0.03)
        for sx in (-1, 1):
            stud(b, P(0.985, a, 0.105) + tan(a) * 0.14 * sx, rad(a), 'root', 0.022)
    for i in (1, 3, 5, 7):
        a = FACES[i]
        for sx in (-1, 1):
            stud(b, P(PL, a, 0.10) + tan(a) * 0.17 * sx, rad(a), 'root', 0.028)

def build_wall(b):
    # --- front: the porch and the door
    plate(b, 0, 0.80, 0.97, 0.0, 0.70, 0.25, 'low0', worn(STEEL, STEEL_L, 0.4, 0.7), STEELM, bev=0.035)
    plate(b, 0, 0.965, 0.985, 0.07, 0.63, 0.165, 'low0', worn(YEL, YEL_L, 0.3, 0.63), bev=0.012)
    plate(b, 0, 0.98, 0.991, 0.45, 0.55, 0.085, 'low0', FRAME, STEELM, bev=0.005)          # window
    plate(b, 0, 0.98, 0.998, 0.27, 0.36, 0.022, 'low0', STEEL_D, STEELM, bev=0.005, off=-0.105)   # handle
    for sx in (-1, 1):
        for z in (0.10, 0.37, 0.655):
            stud(b, V((0.97, 0.21 * sx, z)), X, 'low0', 0.02)
    # --- diagonals: a yellow panel with a vent
    for i in (1, 3, 5, 7):
        a, bn = FACES[i], 'low%d' % i
        plate(b, a, 0.84, 0.925, WZ + 0.03, 0.68, 0.29, bn, worn(YEL, YEL_L, 0.40, 0.68), bev=0.03)
        plate(b, a, 0.92, 0.945, 0.36, 0.58, 0.115, bn, STEEL, STEELM, bev=0.012)
        for k in range(3):
            plate(b, a, 0.94, 0.951, 0.40 + 0.052 * k, 0.43 + 0.052 * k, 0.08, bn, BLACK, STEELM, bev=0.004)
        for sx in (-1, 1):
            for z in (0.33, 0.635):
                stud(b, P(0.925, a, z) + tan(a) * 0.23 * sx, rad(a), bn, 0.02, YEL_L, PLATE)
    # --- flanks: a grey plate in a yellow frame, and a row of fins above the foot block
    for i in (2, 6):
        a, bn = FACES[i], 'low%d' % i
        plate(b, a, 0.84, 0.905, 0.37, 0.66, 0.23, bn, worn(YEL, YEL_L, 0.45, 0.66), bev=0.03)
        plate(b, a, 0.90, 0.922, 0.42, 0.61, 0.165, bn, worn(STEEL, STEEL_L, 0.45, 0.61), STEELM, bev=0.012)
        for sx in (-1, 1):
            for z in (0.45, 0.58):
                stud(b, P(0.922, a, z) + tan(a) * 0.125 * sx, rad(a), bn, 0.016)
        for k in range(4):
            plate(b, a, 0.84, 0.93, WZ - 0.02, 0.34, 0.018, bn, STEEL_D, STEELM, bev=0.01, off=(k - 1.5) * 0.065)
    # --- back: a big vent
    plate(b, pi, 0.84, 0.92, 0.31, 0.67, 0.25, 'low4', worn(STEEL, STEEL_L, 0.45, 0.67), STEELM, bev=0.03)
    for k in range(5):
        plate(b, pi, 0.915, 0.93, 0.355 + 0.056 * k, 0.39 + 0.056 * k, 0.19, 'low4', BLACK, STEELM, bev=0.005)
    for sx in (-1, 1):   # hoses from the front straps down to the plinth
        a = CORNERS[0] * sx
        q = lambda r, da, z: P(r, a + da * D * sx, z)
        b.tube([q(1.0, 5.5, 0.76), q(1.03, 6, 0.65), q(0.99, 9, 0.52), q(0.955, 11, 0.40), q(0.95, 11, WZ - 0.02)],
               [0.022] * 5, 'strap%d' % (0 if sx > 0 else 7), FRAME, n=6, k=9, mat=STEELM)

def build_armour(b):
    for i, a in enumerate(FACES):
        bn = 'blk%d' % i
        if i % 2 == 0:   # navy block: steep and tall, with a lamp
            prism(b, a, [(0.60, AZ + 0.03), (0.90, AZ + 0.03), (0.955, AZ + 0.10), (0.955, 1.00), (0.80, RIM), (0.60, RIM)],
                  [0.36, 0.36, 0.345, 0.345, 0.30, 0.30], bn, worn(NAVY, NAVY_L, 0.9, RIM))
            for sx in (-1, 1):
                stud(b, P(0.955, a, 0.80) + tan(a) * 0.29 * sx, rad(a), bn, 0.022)
                stud(b, P(0.955, a, 0.97) + tan(a) * 0.29 * sx, rad(a), bn, 0.022)
                stud(b, P(0.83, a, 1.16) + tan(a) * 0.25 * sx, rad(a) * 0.8 + Z, bn, 0.02)
            p = P(0.955, a, 0.885)
            cyl(b, p - rad(a) * 0.06, p + rad(a) * 0.035, 0.115, bn, edge(NAVY, NAVY_L, 0.9), Z, n=12, bev=0.2)
            cyl(b, p + rad(a) * 0.01, p + rad(a) * 0.045, 0.085, bn, STEEL_D, Z, n=12, mat=STEELM, bev=0.15)
            b.blob(p + rad(a) * 0.035, tan(a) * 0.066, 0.066, 0.03, 'lamps', BLACK, up=rad(a), n=12, k=6, mat=GLOWM)
            b.blob(p + rad(a) * 0.052, tan(a) * 0.03, 0.03, 0.016, 'lamps', BLACK, up=rad(a), n=8, k=4, mat=HOT)
        else:            # yellow block: wider below, faceted toward the top, above a hazard band
            prism(b, a, [(0.60, AZ), (0.93, AZ), (0.97, AZ + 0.12), (0.97, 0.92), (0.84, 1.15), (0.74, RIM), (0.60, RIM)],
                  [0.36, 0.36, 0.36, 0.33, 0.24, 0.20, 0.20], bn, worn(YEL, YEL_L, 0.85, RIM))
            for k in range(-3, 4):   # the hazard band's black bars
                prism(b, a, [(0.935, AZ + 0.012), (0.977, AZ + 0.115), (0.972, AZ + 0.125), (0.925, AZ + 0.018)],
                      0.022, bn, BLACK, off=k * 0.092)
            for sx in (-1, 1):
                stud(b, P(0.97, a, 0.885) + tan(a) * 0.27 * sx, rad(a), bn, 0.022, YEL_L, PLATE)
                stud(b, P(0.865, a, 1.115) + tan(a) * 0.19 * sx, rad(a) * 0.9 + Z * 0.5, bn, 0.022, YEL_L, PLATE)
    for i, a in enumerate(CORNERS):   # riveted straps over the joints
        bn = 'strap%d' % i
        prism(b, a, [(0.62, AZ - 0.04), (0.97, AZ - 0.04), (1.035, AZ + 0.05), (1.035, 0.99), (0.875, 1.235), (0.62, 1.235)],
              0.085, bn, worn(STEEL, STEEL_L, 0.9, 1.23), STEELM)
        for sx in (-1, 1):
            for z in (0.76, 0.96):
                stud(b, P(1.035, a, z) + tan(a) * 0.05 * sx, rad(a), bn, 0.02)
            stud(b, P(0.955, a, 1.115) + tan(a) * 0.05 * sx, rad(a) * 0.85 + Z * 0.55, bn, 0.02)
            stud(b, P(0.81, a, 1.235) + tan(a) * 0.05 * sx, Z, bn, 0.018)
        plate(b, a, 0.655, 0.745, 1.23, 1.258, 0.03, bn, STEEL_D, STEELM, bev=0.01)   # the conduit's clip
    # --- the conduit: eight glowing runs in changing tones, and four bright pulses that travel along it
    tones = (GLOWM, DEEP, GLOWM, HOT, GLOWM, DEEP)
    for i in range(8):
        p0, p1 = loop_pt(i / 8), loop_pt((i + 1) / 8)
        b.tube([p0.lerp(p1, t / 6) for t in range(7)], [0.017] * 7, 'conduit', BLACK, n=6, up=Z, caps=(False, False),
               mat=lambda t, th, i=i: tones[(int(t * 6 - 1e-6) + i) % 6])
    for i in range(4):
        d = (loop_pt(i / 4 + 0.01) - loop_pt(i / 4)).normalized()
        b.blob(loop_pt(i / 4), d * 0.06, 0.028, 0.028, 'pulse%d' % i, BLACK, up=Z, n=6, k=4, mat=HOT)

def core_mat(t, th):
    """The glowing core's tone: four stripes along the drum per quarter turn."""
    return (ORA_L, ORA, ORA_D, ORA)[int(th / (2 * pi) * 16) % 4]

def build_tank(b, sfx):
    """One duplicator tank, built on the +Y side (b.side mirrors it)."""
    tk, c = 'tank' + sfx, V((0, TY, TZ))
    ax = lambda x, dz=0.0: V((x, TY, TZ + dz))
    grey = edge(STEEL, STEEL_L, 0.9)
    cyl(b, ax(-0.45), ax(0.38), 0.15, tk, FRAME, Z, n=12, mat=STEELM)                       # dark inner drum
    b.tube([ax(-0.40 + 0.72 * j / 6) for j in range(7)], [0.176] * 7, 'drum' + sfx, BLACK, n=16, up=Z, mat=core_mat,
           caps=(False, False))
    cyl(b, ax(-0.52), ax(-0.37), TR + 0.01, tk, grey, Z, n=16, mat=STEELM, bev=0.12)        # rear cap
    cyl(b, ax(-0.555), ax(-0.51), 0.10, tk, STEEL_D, Z, n=10, mat=STEELM)
    cyl(b, ax(-0.11), ax(0.07), TR + 0.012, tk, grey, Z, n=16, mat=STEELM, bev=0.08)        # centre band
    cyl(b, ax(0.29), ax(0.40), TR + 0.01, tk, grey, Z, n=16, mat=STEELM, bev=0.10)          # front cap and dome
    b.tube([ax(0.39), ax(0.45), ax(0.50), ax(0.53)], [TR - 0.005, 0.165, 0.115, 0.085], tk,
           lambda t, th, co: mix(STEEL, STEEL_D, t * 0.6), n=16, up=Z, mat=STEELM, caps=(False, True), capk=0.1)
    for x in (-0.285, -0.20, 0.145, 0.22):                                                  # hoops over the core
        cyl(b, ax(x - 0.022), ax(x + 0.022), TR, tk, STEEL, Z, n=14, mat=STEELM, bev=0.25)
    b.tube([ax(0.50), ax(0.575), ax(0.615, -0.03), ax(0.63, -0.10), V((0.63, TY, DECK - 0.01))], [0.062] * 5, tk,
           lambda t, th, co: mix(STEEL_D, STEEL, 0.5 + 0.5 * sin(th)), n=10, k=9, up=Y, mat=STEELM)   # pipe elbow
    cyl(b, (0.63, TY, DECK - 0.01), (0.63, TY, DECK + 0.035), 0.09, tk, STEEL, X, n=10, mat=STEELM)
    for x in (-0.44, 0.345):                                                                # bolts round the caps
        for j in range(5):
            th = (j - 2) * 38 * D + 90 * D
            n = V((0, cos(th), sin(th)))
            stud(b, ax(x) + n * (TR + 0.01), n, tk, 0.016)
    for x in (-0.33, 0.25):                                                                 # saddles
        box(b, (x, TY, DECK - 0.02), (x, TY, TZ - 0.10), 0.05, 0.15, tk, edge(STEEL_D, STEEL), Y, e=6, n=8, mat=STEELM)
    # control box on the band, facing up and outward, with a dark screen and glowing dots
    n = V((0, cos(50 * D), sin(50 * D)))
    u = V((0, -sin(50 * D), cos(50 * D)))
    box(b, c + n * 0.16 - X * 0.02, c + n * 0.255 - X * 0.02, 0.105, 0.075, tk, edge(STEEL, STEEL_L), u, e=7, n=12, mat=STEELM, bev=0.12)
    box(b, c + n * 0.25 - X * 0.02, c + n * 0.262 - X * 0.02, 0.085, 0.055, tk, BLACK, u, e=7, n=8, mat=STEELM, bev=0.1)
    for dx, du, m in ((-0.075, 0.022, GRN), (-0.04, 0.022, ORA_L), (-0.005, 0.022, GLOWM), (0.035, 0.022, GLOWM),
                      (-0.075, -0.02, ORA), (-0.04, -0.02, GRN), (0.015, -0.02, HOT)):
        p = c + n * 0.262 + X * dx + u * du
        box(b, p - X * 0.011, p + X * 0.011, 0.012, 0.006, 'dots' + sfx, BLACK, n, e=5, n=4, mat=m, k=2)

def build(b):
    build_base(b)
    build_wall(b)
    build_armour(b)
    for s, sfx in ((1, '_l'), (-1, '_r')):
        b.side = s
        build_tank(b, sfx)
    b.side = 1
    for x in (-0.30, 0.02):   # the glowing links between the tanks
        cyl(b, (x, -TY + 0.1, TZ - 0.02), (x, TY - 0.1, TZ - 0.02), 0.03, 'dots_l', BLACK, Z, n=6, mat=GLOWM if x < 0 else DEEP)

# ------------------------------------------------------------------ clips
SIDES = ('_l', '_r')
PULSES = ['pulse%d' % i for i in range(4)]
PARTS = (['butt%d' % i for i in range(8)] + ['low%d' % i for i in range(8)] + ['blk%d' % i for i in range(8)]
         + ['strap%d' % i for i in range(8)])
MOVED = PULSES + ['lamps', 'conduit']
SCALED = PARTS + PULSES + ['wall', 'lamps', 'conduit'] + [n + s for n in ('tank', 'drum', 'dots') for s in SIDES]

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48
PULSE_RUN = 45      # the frame at which a pulse reaches the next one's place

def pulses(fk, s):
    """Puts the four pulses s (0..1 of the rim) past their rest places."""
    for i, n in enumerate(PULSES):
        p0, p1 = loop_pt(i / 4), loop_pt(i / 4 + s)
        d0, d1 = loop_pt(i / 4 + 0.01) - p0, loop_pt(i / 4 + s + 0.01) - p1
        fk[n] = (Rz(atan2(d1.y, d1.x) - atan2(d0.y, d0.x)), tuple(p1 - p0))

def idle(f):
    """Pulses run a quarter of the rim and sink into the conduit where the next one began; each comes back to its
    own place unseen, so the loop ends in the pose it starts in. The cores turn a quarter (their tone pattern repeats
    every quarter), and the cores and lamps breathe."""
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    pulses(fk, 0.25 * min(f, PULSE_RUN) / PULSE_RUN if f < IDLE - 1 else 0.0)
    for n in PULSES:   # half size on arrival, a speck for the two frames of the way back
        sc[n] = (1.0, 1.0, 1.0) if f < PULSE_RUN or f >= IDLE else (0.5, 0.5, 0.5) if f == PULSE_RUN else GONE
    for sfx, sg in (('_l', 1), ('_r', -1)):
        fk['drum' + sfx] = (Rx(sg * 90 * D * f / IDLE),)
        g = 1 + 0.035 * (0.5 - 0.5 * cos(2 * w + (0 if sg > 0 else pi)))
        sc['drum' + sfx] = (g, 1.0, g)
    s = 1 + 0.08 * (0.5 - 0.5 * cos(w))
    sc['lamps'] = (s, s, s)
    return fk, planted, sc

CONSTRUCT = 72
GONE = (0.02, 0.02, 0.02)

def pop(f, t0, dur=5.0):
    """Scale of a part that grows out of its hiding place, overshoots a little and settles."""
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.7, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

ORDER = (0, 7, 1, 6, 2, 5, 3, 4)   # front to back, alternating flanks

def construct(f):
    """Plinth first; then the buttresses, the wall rising out of the plinth, the wall panels, the armour blocks and
    the straps that lock them, the tanks out of the deck, and last the lights: cores, conduit, pulses, lamps."""
    fk, sc = rest()
    for k, i in enumerate(ORDER):
        sc['butt%d' % i] = pop(f, 1 + 1.2 * k)
        sc['low%d' % i] = pop(f, 20 + 1.1 * k)
        sc['blk%d' % i] = pop(f, 27 + 1.3 * k, 6)
        sc['strap%d' % i] = pop(f, 37 + 1.0 * k)
    wide = curve([(8, 0.02, 's'), (13, 1.0, 'o')], f)
    sc['wall'] = (wide, curve([(11, 0.02, 's'), (22, 1.03, 'o'), (25, 1.0, 's')], f), wide)
    for j, sfx in enumerate(SIDES):
        t0 = 46 + 4 * j
        long = curve([(t0, 0.02, 's'), (t0 + 6, 1.05, 'o'), (t0 + 8, 1.0, 's')], f)
        fat = curve([(t0, 0.02, 's'), (t0 + 5, 1.0, 'o')], f)
        sc['tank' + sfx] = (fat, long, fat)
        g = curve([(58 + 2 * j, 0.7, 's'), (62 + 2 * j, 1.06, 'o'), (64 + 2 * j, 1.0, 's')], f)
        sc['drum' + sfx] = (g, 1.0, g)
        sc['dots' + sfx] = pop(f, 63 + 2 * j, 3)
    fk['conduit'] = (I4, (0, 0, -0.075 * curve([(60, 1.0, 's'), (65, 0.0, 'o')], f)))
    if f < 60:   # until then a speck inside the wall; it reappears sunk in the armour and rises
        sc['conduit'] = GONE
    pulses(fk, 0.0)
    for k, n in enumerate(PULSES):
        sc[n] = pop(f, 65 + k, 3)
    fk['lamps'] = (I4, (0, 0, 0))
    s = curve([(66, 0.02, 's'), (69.5, 1.12, 'o'), (72, 1.0, 's')], f)
    sc['lamps'] = (s, s, s)
    return fk, planted, sc

UNIT = dict(
    slug='duplicator_module_pod',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/duplicator_module_pod_idle.png',
    describe='a squat eight-sided armoured steel bunker pod: a grey steel plinth with bolted foot blocks and black-and-yellow hazard-striped buttresses at the corners, a wall with a yellow door in a grey frame on the front and yellow panels with vent grilles on the diagonal faces, above it a ring of chunky sloped riveted armour blocks, navy blue with a round glowing cyan lamp alternating with yellow blocks over a hazard-stripe band, joined by riveted grey steel straps, and on the sunken roof two grey steel tanks lying side by side with glowing orange slots, a small control box each and a pipe elbow at the front end, with a thin glowing cyan conduit round the roof rim',
    paint_style='worn riveted steel in grey, plated armour in yellow and navy blue with black-and-yellow hazard stripes, scratches, chipped paint and rust streaks, glowing orange tank slots, glowing cyan lamps and conduit.',
    paint_notes={'side': 'There is no door on this side: paint the framed plate and the vent fins the render shows.',
                 'back': 'There is no door on the back: paint the vent grille the render shows.'},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
