"""Robotic Assembly Bay Dome (cosmic_enclave engineering core, footprint 3 x 3 cells = 3 x 3 m): a heavy silver machine
hall with a cross-shaped plan. A wide arched assembly tunnel with nested arch ribs, a broad strap and a large diamond
keystone opens to the front; a capsule pod on a glowing ledge sticks out on either flank; a tall crescent fin with a
glowing violet strip stands at the back; stacked wavy shelf plates wrap the rear quarters and stepped platforms with
pipes, glowing slots and ground fangs fill the front quarters. In the middle a two-ringed turret with a row of glowing
windows carries a robot arm (yoke with round gems, twin-rail upper arm with pistons, elbow with a crystal, forearm, and
a four-fingered claw hanging over the right flank). Crystal pylons stand at the corners.
Run: ../../kit/unit.sh buildings/robotic_assembly_bay_dome stills clip=Idle clip=Construct

The building is modelled in a local frame (tunnel along +X) and turned by YAW about the vertical so that the game camera
looks into the tunnel mouth as the artwork does; the flanks differ (arm, pipes), so each gets a paint view.
No weapon, so no fx_muzzle. Glow materials are constant, so lights switch by bones (gems and crystals grow out of their
mounts, the turret's windows sink into the recess). Gems, crystals and glowing strips take their tones from vertex colours.
Idle: the arm sways, flexes and works its claw, the turret's windows travel round, gems and crystals pulse.
Construct: the hall rises from the plinth, tunnel, pods, platforms and fin grow out of it, the turret rises, the arm
unfolds joint by joint, then crystals, gems and windows light."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, floor, copysign

# ------------------------------------------------------------------ colours and materials
SIL = L(0.66, 0.68, 0.73); SIL_L = L(0.86, 0.87, 0.90); SIL_D = L(0.40, 0.42, 0.50)
DARK = L(0.17, 0.16, 0.22); GUN = L(0.28, 0.28, 0.34)
PUR = L(0.47, 0.28, 0.66); PUR_L = L(0.64, 0.42, 0.84); PUR_D = L(0.25, 0.14, 0.40); CHAN = L(0.13, 0.08, 0.24)
C_DEEP = L(0.34, 0.12, 0.70); C_MID = L(0.62, 0.30, 0.92); C_HOT = L(0.93, 0.74, 1.0); C_PINK = L(0.86, 0.48, 0.96)
G_LO = L(0.42, 0.18, 0.74); G_HI = L(0.80, 0.50, 1.0)
PLATE, CRYS, GLOWV, INNER = range(4)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.35),
    dict(name='Crystal', emit=0.45, rough=0.15, coat=1.0, paint=False),      # gems and crystals: tones from vertex colours
    dict(name='Glow', emit=0.6, rough=0.3, paint=False),                     # strips, slots, windows: tones from vertex colours
    dict(name='Inner', emit=0.3, rough=0.5),                                 # the tunnel's inside: painted, and lit by its own violet light
]
X = V((1, 0, 0)); Y = V((0, 1, 0))
D = pi / 180

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719, 51.37)))) * 43758.5453) % 1.0

def uni(s): return (s, s, s)

# ------------------------------------------------------------------ frames and dimensions (metres, local frame)
YAW = radians(-20)       # the whole building is turned this far about Z
SC = 0.92                # and scaled, so that the widest parts reach the footprint's edge
SHIFT = V((-0.01, 0.01, 0.0))
YAWM = Matrix.Rotation(YAW, 4, 'Z')
YAW3 = YAWM.to_3x3()

ZS = 1.08                # heights are stretched by this on top

def G(p):
    """Local point to world."""
    q = YAWM @ V(p) * SC + SHIFT
    q.z *= ZS
    return q

TC = V((-0.15, 0, 0))                    # the turret's axis
TW, TWI = 0.80, 0.64                     # the tunnel's outer and inner half width
TX0, TX1 = 0.20, 1.24                    # where the tunnel leaves the hall, and its mouth
def th_out(x): return 0.80 + 0.17 * ss(0.45, 1.2, x)      # the vault's outer height: it rises toward the mouth
AZ = 50 * D                              # the arm reaches this way (local azimuth)
AD, AW = V((cos(AZ), sin(AZ), 0)), V((-sin(AZ), cos(AZ), 0))
def A(u, z, w=0.0):
    """Point in the arm's plane: u out from the turret's axis, height z, w across."""
    return TC + AD * u + AW * w + Z * z
SH, EL, WR, HUB = A(0.05, 1.60), A(0.86, 2.22), A(1.58, 1.88), A(1.58, 1.56)
# pylons: (x, y, height, crystal length, crystal radius)
PYLONS = [(1.20, -1.03, 0.50, 0.36, 0.085), (1.12, 1.03, 0.46, 0.32, 0.075), (-0.98, -1.26, 0.62, 0.50, 0.11), (-1.08, 1.05, 0.42, 0.30, 0.07)]
NWIN = 8

# ------------------------------------------------------------------ bones
def bn(name, head, tail, parent):
    bone(name, G(head), G(tail), parent)

bn('root', (0, 0, 0), (0, 0, 0.1), None)
bn('body', TC + Z * 0.06, TC + Z * 0.26, 'root')
bn('turret', TC + Z * 0.55, TC + Z * 0.75, 'body')
bn('win', TC + Z * 0.96, TC + Z * 1.06, 'turret')
bn('armbase', TC + Z * 1.00, TC + Z * 1.20, 'turret')
bn('upper', SH, SH.lerp(EL, 0.3), 'armbase')
bn('fore', EL, EL.lerp(WR, 0.3), 'upper')
bn('hand', WR, WR.lerp(HUB, 0.5), 'fore')
CLAW_A = [45 * D + 90 * D * i for i in range(4)]
for i, a in enumerate(CLAW_A):
    c = HUB + (AD * cos(a) + AW * sin(a)) * 0.08
    bn('claw%d' % i, c, c + (AD * cos(a) + AW * sin(a)) * 0.08 - Z * 0.06, 'hand')
bn('tunnel', (0.25, 0, 0.05), (0.45, 0, 0.05), 'root')
bn('kgem', (1.26, -0.20, 0.90), (1.36, -0.20, 0.90), 'tunnel')
bn('rgem', (0.60, 0, 0.82), (0.60, 0, 0.92), 'tunnel')
for n, s in (('L', 1), ('R', -1)):
    bn('pod.' + n, TC + Y * s * 0.40 + Z * 0.05, TC + Y * s * 0.60 + Z * 0.05, 'root')
    bn('pg.' + n, TC + Y * s * 1.10 + Z * 0.70, TC + Y * s * 1.14 + Z * 0.80, 'pod.' + n)
    bn('plat.' + n, TC + V((0.7, s * 0.8, 0.04)), TC + V((0.7, s * 0.8, 0.24)), 'root')
FA = 15 * D                              # the fin stands this far round from straight behind, toward the camera's flank
FD = V((-cos(FA), -sin(FA), 0))
bn('fin', TC + FD * 0.80 + Z * 0.05, TC + FD * 0.80 + Z * 0.25, 'root')
for i, (x, y, h, ch, cr_) in enumerate(PYLONS):
    bn('pc%d' % i, (x, y, h - 0.14), (x, y, h + 0.06), 'root')

# ------------------------------------------------------------------ helpers
def solid(b, verts, faces, mat, bone_, smooth=False):
    """A mesh from [(local position, colour)] and index lists; hard-edged unless smooth."""
    b.charts.append([0.3, 0.3, []])
    vs = [b.vert(V(co), col, bone_, 0.0) for co, col in verts]
    for f in faces:
        uv = [(0.1 + 0.02 * (i % 3), 0.1 + 0.02 * (i // 3 % 3)) for i in f]
        b.face([vs[i] for i in f], uv, mat, uv)
        b.charts[-1][2][-1].smooth = smooth

def slab(b, o, e1, e2, e3, outline, h0, h1, bone_, c_side, c_top=None, mat=PLATE, inset=0.0, rise=0.0):
    """A hard-edged plate: the outline [(u, v)] in the plane through o spanned by e1 and e2, from h0 to h1 along e3;
    with inset > 0 a smaller top face (shrunk by that fraction) stands `rise` higher, which bevels the edge.
    c_side and c_top are colours or fn(position)."""
    o, e1, e2, e3 = V(o), V(e1), V(e2), V(e3)
    c_top = c_top or c_side
    cs = c_side if callable(c_side) else (lambda p: c_side)
    ct = c_top if callable(c_top) else (lambda p: c_top)
    m = len(outline)
    cu, cv = sum(u for u, _ in outline) / m, sum(v for _, v in outline) / m
    pt = lambda u, v, h: o + e1 * u + e2 * v + e3 * h
    vs = [(pt(u, v, h0), cs(pt(u, v, h0))) for u, v in outline]
    vs += [(pt(u, v, h1), mix(cs(pt(u, v, h1)), ct(pt(u, v, h1)), 0.5 if inset else 1.0)) for u, v in outline]
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m - 1, -1, -1))]
    top = m
    if inset:
        q = [pt(u + (cu - u) * inset, v + (cv - v) * inset, h1 + rise) for u, v in outline]
        vs += [(p, ct(p)) for p in q]
        fs += [(m + i, m + (i + 1) % m, 2 * m + (i + 1) % m, 2 * m + i) for i in range(m)]
        top = 2 * m
    fs.append(tuple(range(top, top + m)))
    solid(b, vs, fs, mat, bone_)

def loft(b, rings, color, bone_, mat=PLATE, closed=True, smooth=True, caps=False, sharp=False):
    """Quads between successive rings of points (all equally long; closed: each ring is a loop). caps closes the first
    and last ring with a face; sharp keeps the rings' corners hard. color is a tuple or fn(ring, point, position)."""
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
    vt = [[b.vert(p, cf(i, j, p), bone_, 0.0) for j, p in enumerate(r)] for i, r in enumerate(rings)]
    for i in range(m - 1):
        for j in range(cols):
            j1 = (j + 1) % n
            uv = ((us[j], vs[i]), (us[j + 1], vs[i]), (us[j + 1], vs[i + 1]), (us[j], vs[i + 1]))
            b.face((vt[i][j], vt[i][j1], vt[i + 1][j1], vt[i + 1][j]), uv, mat(j) if callable(mat) else mat, uv)
            b.charts[-1][2][-1].smooth = smooth
    if sharp:
        for i in range(m - 1):
            for j in range(n):
                b.bm.edges.get((vt[i][j], vt[i + 1][j])).smooth = False
    if caps:
        for ring in (vt[0], vt[-1]):
            uv = [(us[j], 0.0) for j in range(n)]
            b.face(ring, uv, mat(0) if callable(mat) else mat, uv)
            b.charts[-1][2][-1].smooth = False
            for j in range(n):
                b.bm.edges.get((ring[j], ring[(j + 1) % n])).smooth = False

def gem(b, c, along, across, nrm, outline, th, bone_, seed=0.0):
    """A cut gem lying on a surface: the outline [(u along, v across)], th thick, with a small bright table."""
    c, along, across, nrm = V(c), V(along).normalized(), V(across).normalized(), V(nrm).normalized()
    m = len(outline)
    tone = lambda k: mix(mix(C_DEEP, C_MID, hsh(k, seed)), C_HOT, 0.7 * ss(0.5, 1.0, hsh(k, seed, 3)))
    vs = [(c + along * u + across * v, tone(k)) for k, (u, v) in enumerate(outline)]
    vs += [(c + nrm * th + along * u * 0.4 + across * v * 0.4, mix(tone(k + 7), C_HOT, 0.6 * (k % 2))) for k, (u, v) in enumerate(outline)]
    vs.append((c - nrm * th * 0.6, C_DEEP))
    fs = [tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, i, 2 * m) for i in range(m)]
    solid(b, vs, fs, CRYS, bone_)

def diamond(ln, w): return [(ln, 0), (0, w), (-ln, 0), (0, -w)]

def set_gem(b, c, along, nrm, ln, w, mount_bone, gem_bone, seed, th=0.035):
    """A diamond gem in a raised silver diamond mount on a surface through c."""
    nrm = V(nrm).normalized()
    along = (V(along) - nrm * V(along).dot(nrm)).normalized()
    across = nrm.cross(along)
    slab(b, c, along, across, nrm, diamond(ln * 1.5, w * 1.55), -0.03, 0.018, mount_bone, mix(SIL, SIL_D, 0.3), SIL_L, inset=0.22, rise=0.012)
    gem(b, V(c) + nrm * 0.026, along, across, nrm, diamond(ln, w), th, gem_bone, seed)

def crystal(b, base, axis, h, r, bone_, seed):
    """A six-sided crystal with a slim foot, a belly and a point; unequal sides, a bright core low down."""
    base, axis = V(base), V(axis).normalized()
    e1 = axis.orthogonal().normalized()
    e2 = axis.cross(e1)
    vs, fs = [], []
    lv = ((-0.10, 0.55), (0.34, 1.0), (0.66, 0.86))
    for q, (f, k) in enumerate(lv):
        for i in range(6):
            a = (hsh(seed, 1) * 60 + i * 60 + 16 * (hsh(seed, i, 2) - 0.5)) * D
            p = base + axis * h * (f + 0.07 * (hsh(seed, i, q) - 0.5) * (q > 0)) + (e1 * cos(a) + e2 * sin(a)) * r * k * (0.86 + 0.26 * hsh(seed, i, 3))
            lit = 0.5 + 0.5 * cos(a - 2.2)
            c = mix(mix(C_DEEP, C_MID, 0.25 + 0.75 * lit), C_PINK, 0.5 * hsh(seed, i, q, 5))
            vs.append((p, mix(c, C_HOT, (0.75 if q == 1 else 0.2) * ss(0.35, 1.0, hsh(seed, i, q, 6)))))
    vs.append((base + axis * h, C_HOT))
    vs.append((base - axis * h * 0.12, C_DEEP))
    for q in range(2):
        for i in range(6):
            j = (i + 1) % 6
            fs.append((q * 6 + i, q * 6 + j, q * 6 + 6 + j, q * 6 + 6 + i))
    fs += [(12 + i, 12 + (i + 1) % 6, 18) for i in range(6)] + [((i + 1) % 6, i, 19) for i in range(6)]
    solid(b, vs, fs, CRYS, bone_)

def arch(w, h, k=12, e=2.5, z0=0.0):
    """An arch in (y, z) from (+w, z0) over the crown at z0 + h to (-w, z0): a superellipse with full shoulders."""
    out = []
    for i in range(k + 1):
        c, s = cos(pi * i / k), sin(pi * i / k)
        out.append((copysign(abs(c) ** (2 / e), c) * w, z0 + abs(s) ** (2 / e) * h))
    return out

def arch_tube(b, x, w, h, radii, bone_, color, mat=PLATE, e=5, n=8, k=12, z0=0.0, lean=0.0):
    """A bar bent along an arch standing across the tunnel at x; radii = (radial half thickness, half depth along X).
    lean moves the crown along X (the feet stay)."""
    pts = [V((x + lean * (z - z0) / h, y, z)) for y, z in arch(w, h, k, z0=z0)]
    b.tube(pts, [radii] * len(pts), bone_, color, n=n, up=X, e=e, mat=mat, capk=0.05)

def metal(c0=SIL, c1=SIL_L, c2=SIL_D):
    """Plate colour: lighter toward the tube's `up` side, darker underneath."""
    return lambda t, th, co: mix(mix(c0, c2, ss(0.0, -0.9, sin(th))), c1, ss(0.2, 0.95, sin(th)))

def glow(seed=0.0, steps=9.0):
    """Glowing violet in segments of different strength, brightest along the middle of a strip."""
    return lambda t, th, co: mix(mix(G_LO, G_HI, hsh(floor(t * steps), seed)), C_HOT, 0.35 * ss(0.6, 1.0, hsh(floor(t * steps), seed, 2)))

def rect(u0, u1, v0, v1): return [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]

# ------------------------------------------------------------------ plinth and hall
def build_plinth(b):
    out = [(1.40, 0.92), (1.16, 1.20), (0.30, 1.30), (0.22, 1.50), (-0.52, 1.50), (-0.62, 1.26), (-1.02, 0.78), (-1.22, 0.0),
           (-1.02, -0.78), (-0.62, -1.26), (-0.52, -1.50), (0.22, -1.50), (0.30, -1.30), (1.16, -1.20), (1.40, -0.92)]
    slab(b, (0, 0, 0), X, Y, Z, out, 0.0, 0.07, 'root', mix(PUR_D, PUR, 0.5), mix(SIL_D, GUN, 0.5), inset=0.04, rise=0.03)

def build_hall(b):
    b.org = TC.copy()
    def wall(t, th, co):
        r = hypot(co.x, co.y)
        if co.z < 0.18:
            return mix(GUN, SIL_D, 0.4)
        if co.z > 0.52:
            return mix(SIL, SIL_L, 0.3 + 0.5 * hsh(floor(th / (pi / 5)), 3))
        return mix(SIL_D, SIL, 0.3 + 0.5 * hsh(floor(th / (pi / 7)), 2))
    lathe(b, [(0.012, 0.08), (0.98, 0.08), (0.98, 0.17), (0.93, 0.21), (0.90, 0.50), (0.86, 0.58), (0.76, 0.68), (0.66, 0.73), (0.012, 0.73)],
          'body', wall, n=56)
    # a violet line round the hall's shoulder
    lathe(b, [(0.80, 0.52), (0.905, 0.52), (0.905, 0.555), (0.80, 0.555)], 'body', lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(5 * th)), n=40)
    # stacked shelf plates round the rear quarters, wavy and unequal
    for q, (a0, a1, layers, ph) in enumerate(((186, 250, ((1.17, 0.07, 0.15), (1.07, 0.26, 0.14), (0.98, 0.44, 0.13)), 0.4),
                                              (108, 174, ((1.15, 0.07, 0.17), (1.04, 0.29, 0.16)), 2.1))):
        n = 14
        for li, (r0, z0, th_) in enumerate(layers):
            prof = [(r0 - 0.30, z0), (r0, z0), (r0 + 0.035, z0 + 0.025), (r0 + 0.035, z0 + th_ - 0.025), (r0, z0 + th_), (r0 - 0.30, z0 + th_)]
            def ring(k, prof=prof, li=li):
                a = (a0 + (a1 - a0) * k / n) * D
                f = sin(pi * k / n)
                wz = (0.035 + 0.02 * li) * sin(2.6 * a + ph + li * 0.9) * f * (li > 0)
                wr = 0.035 * sin(1.7 * a + ph * 2 + li) * f - 0.06 * (1 - f) ** 3
                return [P(r + wr, a, z + wz) for r, z in prof]
            tone = mix(SIL, SIL_L, 0.2 + 0.6 * hsh(q, li))
            loft(b, [ring(k) for k in range(n + 1)], lambda i, j, co, tone=tone: tone if j in (1, 2, 3, 4) else mix(tone, SIL_D, 0.6),
                 'body', closed=True, caps=True, sharp=True)
            gp = [(r0 - 0.30, z0 + th_), (r0 - 0.03, z0 + th_), (r0 - 0.03, z0 + th_ + 0.055), (r0 - 0.30, z0 + th_ + 0.055)]
            def gring(k, gp=gp, li=li):
                a = (a0 + 2 + (a1 - a0 - 4) * k / n) * D
                f = sin(pi * k / n)
                wz = (0.035 + 0.02 * li) * sin(2.6 * a + ph + li * 0.9) * f * (li > 0)
                wr = 0.035 * sin(1.7 * a + ph * 2 + li) * f - 0.06 * (1 - f) ** 3
                return [P(r + wr, a, z + wz) for r, z in gp]
            loft(b, [gring(k) for k in range(n + 1)], lambda i, j, co, li=li, q=q: mix(G_LO, G_HI, hsh(i // 2, li, q)),
                 'body', mat=GLOWV, closed=True, caps=True, sharp=True)
    for k, deg in enumerate((-42, 42, -138, 150)):
        a = deg * D
        sw = 4 * D * (1 if deg > 0 else -1) * (1 if abs(deg) < 90 else -1)
        pts = [P(0.64, a, 0.735), P(0.78, a + sw * 0.5, 0.67), P(0.885, a + sw, 0.575), P(0.925, a + sw * 1.6, 0.44), P(0.95, a + sw * 2, 0.22)]
        b.tube(pts, [(0.085, 0.022)] * 5, 'body', metal(SIL, SIL_L), n=6, k=9, up=V((cos(a), sin(a), 0.8)), e=5, capk=0.2)
        b.tube([p + V((cos(a), sin(a), 0.8)).normalized() * 0.014 for p in pts], [(0.03, 0.014)] * 5, 'body',
               lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(t * 9)), n=6, k=9, up=V((cos(a), sin(a), 0.8)), e=4, capk=0.2)
    b.org = V((0, 0, 0))

def build_platform(b, n, s):
    """The stepped platform in a front quarter: glowing slots, pipes into the hall, fangs in the ground."""
    b.org = TC.copy()
    bn_ = 'plat.' + n
    ys = Y * s
    top = lambda p: mix(SIL, SIL_L, 0.5)
    slab(b, (0, 0, 0), X, ys, Z, [(0.36, 0.55), (1.12, 0.55), (1.12, 1.10), (0.97, 1.27), (0.36, 1.27)], 0.06, 0.30, bn_,
         lambda p: mix(GUN, SIL_D, ss(0.06, 0.3, p.z)), mix(SIL_D, SIL, 0.5), inset=0.03, rise=0.01)
    slab(b, (0, 0, 0), X, ys, Z, [(0.38, 0.55), (1.14, 0.55), (1.14, 1.12), (0.99, 1.30), (0.38, 1.30)], 0.31, 0.37, bn_, SIL, top, inset=0.07, rise=0.02)
    for u0, u1 in ((0.47, 0.60), (0.72, 0.85)):                # glowing slots in the lip
        slab(b, X * u0 + ys * 1.30 + Z * 0.325, X, Z, ys, rect(0, u1 - u0, 0, 0.032), -0.02, 0.006, bn_, mix(G_LO, G_HI, 0.5), G_HI, mat=GLOWV)
    slab(b, X * 1.14 + ys * 0.72 + Z * 0.325, ys, Z, X, rect(0, 0.26, 0, 0.032), -0.02, 0.006, bn_, mix(G_LO, G_HI, 0.5), G_HI, mat=GLOWV)
    for u in ((0.50, 0.64, 0.78) if s < 0 else (0.56, 0.74)):   # pipes from the platform into the hall
        pts = [X * u + ys * 1.00 + Z * 0.36, X * u + ys * 1.00 + Z * 0.50, X * u + ys * 0.94 + Z * 0.60, X * u + ys * 0.80 + Z * 0.63]
        b.tube(pts, [0.034] * 4, bn_, lambda t, th, co: mix(mix(PUR_D, DARK, 0.4), SIL_D, 0.8 * ss(0.5, 1.0, sin(th))), n=7, k=8, up=X, capk=0.1)
        cyl(b, pts[0] - Z * 0.01, pts[0] + Z * 0.05, 0.048, bn_, SIL, X, n=8)
    for k, u in enumerate((0.50, 0.74, 0.96)):                  # fangs
        v = 1.30 - (0.08 if k == 2 else 0)
        b.tube([X * u + ys * (v + 0.09) + Z * 0.035, X * u + ys * (v + 0.06) + Z * 0.15, X * u + ys * (v - 0.02) + Z * 0.24],
               [(0.042, 0.05), (0.034, 0.04), (0.02, 0.02)], bn_, metal(SIL, SIL_L), n=6, k=6, up=ys, e=4, capk=0.4, caps=(False, True))
    b.org = V((0, 0, 0))

# ------------------------------------------------------------------ pods
def build_pod(b, n, s):
    b.org = TC.copy()
    pb, d = 'pod.' + n, Y * s
    Q = lambda r, z, w=0.0: d * r + X * w + Z * z
    # the foot under the ledge
    b.tube([Q(0.50, 0.24), Q(1.00, 0.24), Q(1.30, 0.24), Q(1.40, 0.24)], [(0.33, 0.17), (0.33, 0.17), (0.30, 0.17), (0.22, 0.15)], pb,
           lambda t, th, co: mix(mix(SIL_D, SIL, ss(-0.2, 0.8, sin(th))), GUN, 0.6 * ss(0.14, 0.08, co.z)), n=14, up=Z, e=5, capk=0.08)
    gem(b, Q(1.435, 0.25), X, Z, d, [(0.075 * cos(a), 0.10 * sin(a)) for a in [2 * pi * i / 8 for i in range(8)]], 0.03, 'pg.' + n, 3 + s)
    for sg in (1, -1):                                           # curved bars on the foot's nose
        for w in (0.16, 0.25):
            b.tube([Q(1.47 - w * 0.9, 0.07, sg * w), Q(1.44 - w * 0.7, 0.24, sg * (w + 0.02)), Q(1.36 - w * 0.5, 0.40, sg * w)],
                   [(0.03, 0.035)] * 3, pb, metal(SIL, SIL_L), n=6, k=6, up=d, e=4, capk=0.3)
    # the ledge with a glowing strip in its edge
    b.tube([Q(0.50, 0.455), Q(1.10, 0.455), Q(1.36, 0.455), Q(1.47, 0.455)], [(0.39, 0.05), (0.39, 0.05), (0.33, 0.05), (0.20, 0.045)], pb,
           metal(SIL, SIL_L), n=16, up=Z, e=4, capk=0.05)
    b.tube([Q(0.50, 0.455), Q(1.10, 0.455), Q(1.365, 0.455), Q(1.478, 0.455)], [(0.398, 0.016), (0.398, 0.016), (0.337, 0.016), (0.205, 0.014)], pb,
           lambda t, th, co: mix(G_LO, G_HI, hsh(floor(th * 3.5), s)), n=16, up=Z, e=4, mat=GLOWV, capk=0.05)
    # the capsule: silver cap over a violet rim, a dark ribbed neck toward the turret
    def cap(t, th, co):
        c = mix(SIL, SIL_L, ss(0.60, 0.78, co.z))
        c = mix(c, PUR, ss(0.60, 0.575, co.z))
        return mix(c, PUR_D, ss(0.535, 0.52, co.z))
    b.tube([Q(0.50, 0.50), Q(0.95, 0.50), Q(1.20, 0.50), Q(1.33, 0.50), Q(1.40, 0.50)],
           [(0.30, 0.29), (0.30, 0.29), (0.27, 0.26), (0.19, 0.18), (0.08, 0.07)], pb, cap, n=16, k=11, up=Z, e=2.5, capk=0.3)
    b.tube([Q(0.50, 0.50), Q(0.82, 0.50)], [(0.315, 0.305)] * 2, pb,
           lambda t, th, co: mix(DARK, SIL_D, 0.9 * ss(0.3, 0.9, sin(t * 5 * 2 * pi))), n=16, k=21, up=Z, e=2.5, capk=0.02,
           mod=lambda t, th: 1 + 0.035 * ss(0.3, 0.9, sin(t * 5 * 2 * pi)))
    c = Q(1.12, 0.50 + 0.265)
    nrm = (d * 0.45 + Z).normalized()
    set_gem(b, c - nrm * 0.012, d, nrm, 0.085, 0.055, pb, 'pg.' + n, 8 + s, th=0.028)
    b.org = V((0, 0, 0))

# ------------------------------------------------------------------ fin
def build_fin(b):
    b.org = TC.copy()
    F = lambda r, z: FD * r + Z * z
    ctr = [(1.02, 0.12), (1.04, 0.55), (0.99, 1.00), (0.85, 1.38), (0.63, 1.64), (0.38, 1.76)]
    rad = [(0.11, 0.35), (0.105, 0.33), (0.10, 0.28), (0.085, 0.20), (0.06, 0.11), (0.025, 0.03)]
    K = 15
    pts, rr = cr([V(p) for p in ctr], K), cr([V(r) for r in rad], K)
    def col(t, th, co):
        c = mix(SIL, SIL_D, 0.55 * ss(0.3, 0.0, t) + 0.3 * ss(0.0, -1.0, sin(th)))
        return mix(c, SIL_L, ss(0.5, 1.0, sin(th)) * 0.8)
    b.tube([F(*p) for p in pts], [tuple(r) for r in rr], 'fin', col, n=12, up=FD, e=7, capk=0.3)
    # the glowing strip along the concave edge, showing on both faces
    ins = []
    for i in range(1, K - 1):
        tg = (pts[i + 1] - pts[i - 1]).normalized()
        nr = V((tg.y, -tg.x))                                    # outward (convex side) in (r, z)
        q = pts[i] - nr * rr[i][1] * 0.42
        ins.append((F(q.x, q.y), (rr[i][0] + 0.014, rr[i][1] * 0.36)))
    b.tube([p for p, _ in ins], [r for _, r in ins], 'fin', glow(1, 8), n=8, up=FD, e=6, mat=GLOWV, capk=0.3)
    out = []
    for i in range(2, K - 2):                                    # a raised silver plate on each face toward the convex edge
        tg = (pts[i + 1] - pts[i - 1]).normalized()
        nr = V((tg.y, -tg.x))
        q = pts[i] + nr * rr[i][1] * 0.40
        out.append((F(q.x, q.y), (rr[i][0] + 0.016, rr[i][1] * 0.38)))
    b.tube([p for p, _ in out], [r for _, r in out], 'fin', lambda t, th, co: mix(SIL, SIL_L, 0.3 + 0.6 * hsh(floor(t * 4), 3)), n=8, up=FD, e=6, capk=0.3)
    # the foot
    b.tube([F(1.02, 0.02), F(1.02, 0.16), F(1.02, 0.22)], [(0.16, 0.38), (0.15, 0.37), (0.12, 0.34)], 'fin', metal(SIL_D, SIL, GUN), n=10, up=FD, e=5, capk=0.05, caps=(False, True))
    b.org = V((0, 0, 0))

# ------------------------------------------------------------------ tunnel
def build_tunnel(b):
    tb = 'tunnel'
    K = 18
    xs = (TX0, 0.50, 0.84, 0.90, 1.06, 1.12, TX1)
    def ring(i):
        out = []
        for x in xs:
            y, z = arch(TW, th_out(x), K)[i]
            out.append(V((x, y, z)))
        for x in (TX1, 0.30):
            y, z = arch(TWI, th_out(x) - 0.15, K)[i]
            out.append(V((x, y, z)))
        return out
    def shell(i, j, co):
        if j >= len(xs):                                         # inside: dark violet panels, lighter toward the mouth
            return mix(mix(PUR, PUR_L, 0.3 + 0.7 * hsh(i // 2, 4)), G_HI, 0.2 + 0.3 * (j == len(xs)))
        if 3 <= j <= 4:
            return mix(DARK, GUN, 0.5 * (i % 2))                 # the dark ribbed stretch between the arches
        return mix(mix(SIL, SIL_L, 0.2 + 0.6 * hsh(j, i // 3)), SIL_D, 0.45 * ss(0.35, 0.05, co.z))
    loft(b, [ring(i) for i in range(K + 1)], shell, tb, mat=lambda j: INNER if j >= len(xs) else PLATE, closed=True, caps=True)
    # the back wall and the floor
    hin = th_out(0.3) - 0.15
    slab(b, (0.30, 0, 0), Y, Z, X, [(y * 0.99, z * 0.99) for y, z in arch(TWI, hin, 10)], -0.03, 0.02, tb,
         lambda p: mix(mix(PUR_D, PUR, 0.3 + 0.7 * hsh(floor(p.y * 5), floor(p.z * 5))), G_HI, 0.5 * ss(0.5, 0.0, abs(p.y)) * ss(0.7, 0.2, p.z)), mat=INNER)
    for i in range(4):
        for j in range(4):                                       # floor tiles
            x0, y0 = 0.30 + 0.27 * i, -0.66 + 0.33 * j
            h = hsh(i, j, 9)
            c = mix(mix(PUR_D, PUR, 0.5 + 0.5 * h), PUR_L, 0.6 * ss(0.5, 1.0, h))
            c = mix(c, GUN, 0.6 * (i == 3))
            slab(b, (x0, y0, 0), X, Y, Z, rect(0.006, 0.264, 0.006, 0.324), 0.05, 0.125 - 0.006 * (i == 3), tb, mix(c, CHAN, 0.6), mix(c, G_HI, 0.25), mat=INNER)
    slab(b, (1.37, 0, 0), X, Y, Z, rect(0, 0.07, -0.70, 0.70), 0.0, 0.10, tb, GUN, mix(SIL_D, SIL, 0.5), inset=0.05, rise=0.012)   # the sill
    # glowing lines inside: on the back wall and along the side walls
    for y, z0, z1 in ((-0.22, 0.10, 0.46), (0.0, 0.16, 0.58), (0.22, 0.10, 0.46), (0.40, 0.10, 0.30), (-0.40, 0.10, 0.30)):
        slab(b, (0.32, y, z0), Y, Z, X, rect(-0.012, 0.012, 0, z1 - z0), 0.0, 0.012, tb, mix(G_LO, G_HI, 0.3 + 0.7 * hsh(y, 2)), G_HI, mat=GLOWV)
    slab(b, (0.32, 0, 0.47), Y, Z, X, [(0.22, 0), (0.22, 0.012), (0.012, 0.11), (-0.012, 0.11), (-0.22, 0.012), (-0.22, 0)], 0.0, 0.012, tb, G_LO, G_HI, mat=GLOWV)
    for s in (1, -1):
        for z, x0, x1 in ((0.30, 0.42, 0.74), (0.44, 0.60, 1.02)):
            slab(b, (x0, s * (TWI - 0.004), z), X, Z, -Y * s, rect(0, x1 - x0, -0.011, 0.011), 0.0, 0.012, tb, mix(G_LO, G_HI, 0.5), G_HI, mat=GLOWV)
    # the mouth: a heavy arch, a slimmer one inside it, and a toothed dark rail between them
    hm = th_out(TX1)
    arch_tube(b, TX1 + 0.01, TW - 0.05, hm - 0.05, (0.14, 0.10), tb, metal(SIL, SIL_L), n=10, k=K, lean=-0.03)
    arch_tube(b, TX1 - 0.13, TWI - 0.015, hm - 0.17, (0.045, 0.05), tb,
              lambda t, th, co: mix(DARK, SIL_D, 0.8 * (floor(t * 40) % 2)), n=6, k=K)
    arch_tube(b, TX1 - 0.25, TWI - 0.05, hm - 0.21, (0.06, 0.045), tb, metal(SIL, SIL_L), n=8, k=K)
    arch_tube(b, TX1 + 0.10, TW - 0.05, hm - 0.05, (0.028, 0.012), tb, glow(4, 14), mat=GLOWV, n=6, k=K, e=4, lean=-0.03)   # a thin line on its face
    for x in (0.52, 0.80):                                        # ribs inside the vault, rails on the floor
        arch_tube(b, x, TWI - 0.02, th_out(x) - 0.17, (0.035, 0.035), tb, lambda t, th, co: mix(PUR_D, SIL_D, 0.5 + 0.5 * sin(th)), mat=INNER, n=6, k=K)
    for y in (-0.26, 0.26):
        box(b, (0.34, y, 0.128), (1.40, y, 0.128), 0.03, 0.014, tb, mix(GUN, SIL_D, 0.5), Z, e=4, n=6)
    # the broad strap from the turret over the vault to the ground, with a violet line along it
    hs = th_out(0.70)
    arch_tube(b, 0.70, TW + 0.035, hs + 0.035, (0.035, 0.13), tb, metal(SIL_L, SIL_L, SIL), n=10, k=K, e=6)
    arch_tube(b, 0.70, TW + 0.062, hs + 0.062, (0.014, 0.03), tb, lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(t * 30)), n=6, k=K, e=4)
    arch_tube(b, 0.40, TW + 0.015, th_out(0.4) + 0.015, (0.025, 0.05), tb, metal(SIL, SIL_L), n=6, k=K, e=5)
    for s in (1, -1):
        # the mouth's feet, the strap's feet
        b.tube([(TX1 - 0.02, s * (TW + 0.01), 0.04), (TX1 - 0.02, s * (TW - 0.03), 0.24), (TX1 - 0.03, s * (TW - 0.07), 0.50)],
               [(0.20, 0.21), (0.17, 0.17), (0.12, 0.11)], tb, lambda t, th, co: mix(mix(SIL_D, SIL, t), SIL_L, 0.5 * ss(0.3, 1.0, cos(th))),
               n=10, up=X, e=5, capk=0.1, caps=(False, True))
        slab(b, (TX1 + 0.172, s * (TW - 0.01), 0.07), Y, Z, X, rect(-0.045, 0.045, 0, 0.11), 0.0, 0.012, tb, G_LO, G_HI, mat=GLOWV)
        b.tube([(0.70, s * (TW + 0.10), 0.025), (0.70, s * (TW + 0.07), 0.16), (0.70, s * (TW + 0.03), 0.32)],
               [(0.16, 0.10), (0.15, 0.08), (0.13, 0.05)], tb, metal(SIL, SIL_L), n=8, up=Y * s, e=5, capk=0.1, caps=(False, True))
        for x, a in ((0.70, 62), (0.70, 28)):                    # round violet studs on the strap
            i = round(K * (0.5 - s * (90 - a) / 180))
            y, z = arch(TW + 0.07, th_out(x) + 0.07, K)[i]
            nrm = V((0, y / TW, z / th_out(x))).normalized()
            rivet(b, V((x + 0.07, y, z)), nrm, tb, 0.03, mix(G_LO, G_HI, 0.6), mat=GLOWV)
    # the keystone: a large diamond in a silver shield on the mouth's crown, toward the camera's flank
    i = 12
    y, z = arch(TW - 0.02, hm - 0.02, K)[i]
    radial = V((0, y / TW, z / hm)).normalized()
    nrm = (X * 0.80 + radial * 0.60).normalized()
    set_gem(b, V((TX1 + 0.10, y, z)) + radial * 0.07, radial, nrm, 0.20, 0.115, tb, 'kgem', 1, th=0.05)
    # the roof gem on the vault near the turret
    nrm = (Z + X * 0.12).normalized()
    slab(b, (0.56, 0, th_out(0.56) - 0.02), X, Y, Z, [(-0.16, -0.14), (0.20, -0.10), (0.20, 0.10), (-0.16, 0.14)], 0.0, 0.05, tb, SIL, SIL_L, inset=0.12, rise=0.015)
    set_gem(b, V((0.58, 0, th_out(0.58) + 0.065)), X, nrm, 0.115, 0.075, tb, 'rgem', 2)

# ------------------------------------------------------------------ turret and arm
def build_turret(b):
    b.org = TC.copy()
    lathe(b, [(0.30, 0.66), (0.70, 0.66), (0.70, 0.725), (0.30, 0.725)], 'turret', lambda t, th, co: mix(PUR, PUR_L, 0.5 + 0.5 * sin(3 * th + 1)), n=32)
    lathe(b, [(0.30, 0.72), (0.655, 0.72), (0.675, 0.755), (0.675, 0.835), (0.60, 0.90), (0.30, 0.90)], 'turret',
          lambda t, th, co: mix(mix(SIL, SIL_L, ss(0.76, 0.9, co.z)), SIL_D, 0.3 * hsh(floor(th / (pi / 4)), 1)), n=32)
    lathe(b, [(0.20, 0.89), (0.47, 0.89), (0.47, 1.00), (0.20, 1.00)], 'turret', DARK, n=24)
    lathe(b, [(0.012, 0.99), (0.53, 0.99), (0.555, 1.02), (0.555, 1.065), (0.50, 1.10), (0.012, 1.10)], 'turret',
          lambda t, th, co: mix(SIL, SIL_L, ss(1.0, 1.1, co.z) * (0.6 + 0.4 * hsh(floor(th / (pi / 3)), 2))), n=32)
    for k in range(NWIN):                                        # the row of glowing windows
        a = 2 * pi * k / NWIN
        lathe(b, [(0.40, 0.915), (0.482, 0.915), (0.482, 0.975), (0.40, 0.975)], 'win', mix(G_LO, G_HI, 0.4 + 0.6 * hsh(k, 1)), n=2, a0=a - 0.16, a1=a + 0.16, mat=GLOWV)
    for k, deg in enumerate((-62, -8, 40, 118, 170, 236)):      # lugs on the lower ring
        a = deg * D
        p = P(0.655, a, 0.84)
        b.tube([p - Z * 0.07, p + Z * 0.03, p + Z * 0.075], [(0.04, 0.045), (0.04, 0.045), (0.022, 0.025)], 'turret', metal(SIL_D, SIL), n=6,
               up=V((cos(a), sin(a), 0)), e=3, capk=0.5)
    b.org = V((0, 0, 0))

def build_arm(b):
    arm_n = (Z * (EL - SH).dot(AD) - AD * (EL - SH).z).normalized()      # in the arm's plane, at right angles to the upper arm, upward
    fore_n = (Z * (WR - EL).dot(AD) - AD * (WR - EL).z).normalized()
    ud, fd = (EL - SH).normalized(), (WR - EL).normalized()
    # the pedestal: an eight-sided cone with a violet collar and a raised rib toward the camera's flank
    b.org = TC.copy()
    lathe(b, [(0.012, 1.08), (0.38, 1.08), (0.38, 1.13), (0.33, 1.17), (0.24, 1.42), (0.012, 1.42)], 'armbase',
          lambda t, th, co: mix(mix(SIL_D, SIL, ss(1.1, 1.42, co.z)), SIL_L, 0.5 * hsh(floor(th / (pi / 4) + 0.5), 1)), n=8, sides=8, a0=AZ + pi / 8)
    lathe(b, [(0.012, 1.38), (0.27, 1.38), (0.27, 1.45), (0.012, 1.45)], 'armbase', mix(PUR_D, PUR, 0.5), n=8, sides=8, a0=AZ + pi / 8)
    b.org = V((0, 0, 0))
    for sg in (1, -1):
        b.tube([A(-0.02, 1.12, sg * 0.37), A(-0.02, 1.30, sg * 0.30), A(0.0, 1.46, sg * 0.24)], [(0.07, 0.035), (0.06, 0.035), (0.05, 0.03)], 'armbase',
               metal(SIL, SIL_L), n=6, up=AW * sg + Z * 0.4, e=4, capk=0.3)
    # the yoke: two heavy cheek plates with a round gem each, a bridge, and a looped counterweight behind
    for sg in (1, -1):
        b.tube([A(-0.04, 1.40, sg * 0.20), A(0.01, 1.58, sg * 0.20), A(0.07, 1.76, sg * 0.20)], [(0.20, 0.05), (0.19, 0.05), (0.13, 0.05)], 'armbase',
               metal(SIL, SIL_L), n=10, up=AW * sg, e=5, capk=0.3)
        cyl(b, A(0.05, 1.60, sg * 0.24), A(0.05, 1.60, sg * 0.275), 0.115, 'armbase', SIL_L, Z, n=12)
        gem(b, A(0.05, 1.60, sg * 0.275), AD, Z, AW * sg, [(0.08 * cos(a), 0.08 * sin(a)) for a in [2 * pi * i / 6 for i in range(6)]], 0.03, 'armbase', 20 + sg)
    box(b, A(-0.05, 1.48, -0.20), A(-0.05, 1.48, 0.20), 0.13, 0.08, 'armbase', metal(SIL_D, SIL), Z, e=5, n=8)
    loop = [A(-0.02, 1.50), A(-0.34, 1.70), A(-0.54, 1.72), A(-0.60, 1.58), A(-0.44, 1.48), A(-0.12, 1.42)]
    b.tube(loop, [(0.17, 0.055)] * 6, 'armbase', metal(SIL, SIL_L), n=8, k=13, up=Z, e=5, capk=0.2)
    b.tube([A(-0.16, 1.53), A(-0.34, 1.60), A(-0.48, 1.60)], [(0.13, 0.04)] * 3, 'armbase', glow(6, 4), n=6, up=Z, e=4, mat=GLOWV, capk=0.2)
    # the upper arm: two deep rails with ties and a violet inlay, a heavy piston below and a slim one above
    for sg in (1, -1):
        o = AW * sg * 0.115
        b.tube([SH + o, SH.lerp(EL, 0.5) + o, EL + o], [(0.05, 0.125), (0.045, 0.10), (0.05, 0.115)], 'upper', metal(SIL, SIL_L), n=8, up=arm_n, e=5, capk=0.5)
        b.tube([SH.lerp(EL, 0.25) + o * 1.42, SH.lerp(EL, 0.75) + o * 1.42], [(0.012, 0.035)] * 2, 'upper', mix(PUR, PUR_L, 0.3), n=4, up=arm_n, e=4, capk=0.4)
    for f in (0.28, 0.5, 0.72):
        p = SH.lerp(EL, f)
        box(b, p - AW * 0.12, p + AW * 0.12, 0.06, 0.055, 'upper', SIL_D, arm_n, e=5, n=6)
    p0, p1 = A(0.30, 1.42), SH.lerp(EL, 0.62) - arm_n * 0.07
    cyl(b, p0, p0.lerp(p1, 0.62), 0.065, 'upper', mix(DARK, GUN, 0.6), AW, n=8)
    cyl(b, p0.lerp(p1, 0.60), p1, 0.034, 'upper', SIL_L, AW, n=6)
    p0, p1 = A(-0.08, 1.80), EL + arm_n * 0.14 - ud * 0.08
    cyl(b, p0, p0.lerp(p1, 0.55), 0.042, 'upper', mix(DARK, GUN, 0.6), AW, n=7)
    cyl(b, p0.lerp(p1, 0.53), p1, 0.022, 'upper', SIL_L, AW, n=6)
    cyl(b, A(-0.08, 1.80, -0.15), A(-0.08, 1.80, 0.15), 0.055, 'armbase', SIL, AD, n=8)
    box(b, A(-0.04, 1.70, 0.20), A(-0.10, 1.83, 0.20), 0.05, 0.03, 'armbase', SIL, AW, e=4, n=6)
    box(b, A(-0.04, 1.70, -0.20), A(-0.10, 1.83, -0.20), 0.05, 0.03, 'armbase', SIL, AW, e=4, n=6)
    # the elbow: a drum with violet hubs, and a crystal clamped on the forearm
    cyl(b, EL - AW * 0.18, EL + AW * 0.18, 0.15, 'fore', lambda t, th, co: mix(SIL, SIL_L, 0.5 + 0.5 * sin(th)), AD, n=12)
    for sg in (1, -1):
        cyl(b, EL + AW * sg * 0.17, EL + AW * sg * 0.20, 0.10, 'fore', mix(PUR_D, PUR, 0.5), AD, n=10)
        rivet(b, EL + AW * sg * 0.20, AW * sg, 'fore', 0.06, mix(G_LO, G_HI, 0.5), mat=GLOWV)
    b.tube([EL, EL.lerp(WR, 0.5), WR], [(0.095, 0.125), (0.08, 0.10), (0.065, 0.08)], 'fore', metal(SIL, SIL_L), n=10, up=fore_n, e=5, capk=0.3)
    b.tube([EL.lerp(WR, 0.46) + fore_n * 0.102, EL.lerp(WR, 0.90) + fore_n * 0.082], [(0.035, 0.012)] * 2, 'fore', mix(PUR, PUR_L, 0.3), n=6, up=fore_n, e=4, capk=0.3)
    for sg in (1, -1):
        b.tube([EL.lerp(WR, 0.22) + AW * sg * 0.088, EL.lerp(WR, 0.85) + AW * sg * 0.07], [(0.012, 0.05), (0.012, 0.035)], 'fore', SIL_D, n=4, up=fore_n, e=4, capk=0.4)
    c0 = EL + fd * 0.10 + fore_n * 0.125
    box(b, c0 - fd * 0.05, c0 + fd * 0.10, 0.11, 0.045, 'fore', SIL, fore_n, e=5, n=8)
    crystal(b, c0 + fore_n * 0.075 - fd * 0.03, fd + fore_n * 0.22, 0.36, 0.095, 'fore', 40)
    # the wrist and the hand
    cyl(b, WR - AW * 0.12, WR + AW * 0.12, 0.105, 'fore', lambda t, th, co: mix(SIL, SIL_L, 0.5 + 0.5 * sin(th)), AD, n=10)
    for sg in (1, -1):
        rivet(b, WR + AW * sg * 0.12, AW * sg, 'fore', 0.05, mix(G_LO, G_HI, 0.5), mat=GLOWV)
    b.tube([EL.lerp(WR, 0.55) - fore_n * 0.09, EL.lerp(WR, 0.75) - fore_n * 0.24, HUB + Z * 0.12 - AD * 0.18, HUB + Z * 0.07 - AD * 0.06],
           [0.016] * 4, 'fore', DARK, n=5, k=9, capk=0.3)   # a cable
    cyl(b, WR - Z * 0.05, HUB + Z * 0.05, 0.06, 'hand', SIL_D, AD, n=8)
    cyl(b, HUB + Z * 0.09, HUB - Z * 0.06, 0.125, 'hand', lambda t, th, co: mix(SIL, SIL_L, 0.5 + 0.5 * sin(th)), AD, n=10)
    cyl(b, HUB - Z * 0.05, HUB - Z * 0.12, 0.07, 'hand', mix(PUR_D, PUR, 0.5), AD, n=8)
    for i, a in enumerate(CLAW_A):
        r = AD * cos(a) + AW * sin(a)
        side = Z.cross(r)
        pts = [HUB + r * 0.09 - Z * 0.01, HUB + r * 0.26 - Z * 0.16, HUB + r * 0.275 - Z * 0.25, HUB + r * 0.16 - Z * 0.46]
        b.tube(pts[:2], [(0.048, 0.042), (0.045, 0.038)], 'claw%d' % i, metal(SIL, SIL_L), n=6, up=r, e=4, capk=0.4)
        b.tube(pts[1:], [(0.045, 0.045), (0.04, 0.042), (0.014, 0.016)], 'claw%d' % i, metal(SIL, SIL_L), n=6, up=r, e=4, capk=0.6)
        cyl(b, pts[1] - side * 0.06, pts[1] + side * 0.06, 0.046, 'claw%d' % i, SIL_D, r, n=7)

# ------------------------------------------------------------------ pylons
def build_pylons(b):
    for i, (x, y, h, ch, cr_) in enumerate(PYLONS):
        b.org = V((x, y, 0))
        k = cr_ / 0.085
        lathe(b, [(0.012, 0.0), (0.20 * k + 0.03, 0.0), (0.20 * k + 0.03, 0.05), (0.19 * k, 0.10), (0.125 * k, h - 0.08), (0.15 * k, h - 0.04), (0.15 * k, h), (0.012, h)],
              'root', lambda t, th, co, h=h: mix(mix(SIL_D, SIL, ss(0.0, h, co.z)), SIL_L, 0.6 * ss(0.3, 1.0, cos(th + 2.0))) if co.z > 0.06 else GUN, n=10)
        out = atan2(y, x)
        for da in (-0.5, 0.5):                                   # glowing slits on the outward face
            p = P(0.165 * k, out + da, 0.20)
            q = P(0.142 * k, out + da, 0.20 + (h - 0.3) * 0.5)
            b.tube([p, q], [(0.016, 0.01)] * 2, 'root', mix(G_LO, G_HI, 0.5), n=4, up=V((cos(out + da), sin(out + da), 0.2)), mat=GLOWV, capk=0.3)
        for a in (0.4, 2.5, 4.6):                                # prongs that hold the crystal
            r = V((cos(a), sin(a), 0))
            b.tube([r * 0.12 * k + Z * (h - 0.03), r * 0.13 * k + Z * (h + 0.09 * k), r * 0.085 * k + Z * (h + 0.19 * k)], [(0.04 * k, 0.025), (0.035 * k, 0.022), (0.012, 0.012)],
                   'root', metal(SIL, SIL_L), n=5, up=r, e=3, capk=0.5)
        crystal(b, Z * (h - 0.01), Z, ch, cr_, 'pc%d' % i, 60 + i)
    b.org = V((0, 0, 0))
    # low curved walls from the hall to the outer pylons
    for s in (1, -1):
        x, y = PYLONS[2][0], s * PYLONS[2][1] * -1
        pts = [V((x + 0.10, y * 0.97, 0.10)), V((-0.72, y * 1.02, 0.11)), V((-0.56, y * 1.0, 0.12))]
        b.tube(pts, [(0.045, 0.085)] * 3, 'root', metal(SIL_D, SIL), n=6, k=5, up=Z, e=5, capk=0.2)
        x, y = PYLONS[0 if s < 0 else 1][:2]
        pts = [V((x - 0.12, y - s * 0.02, 0.10)), V((x - 0.22, y + s * 0.16, 0.14)), V((x - 0.30, y + s * 0.26, 0.20))]
        b.tube(pts, [(0.05, 0.09), (0.05, 0.11), (0.05, 0.13)], 'root', metal(SIL_D, SIL), n=6, k=5, up=Z, e=5, capk=0.2)

def build(b):
    orig = b.vert
    b.org = V((0, 0, 0))
    b.vert = lambda co, color, bone_, t: orig(G(V(co) + b.org), color, bone_, t)     # everything is modelled in the local frame
    build_plinth(b)
    build_hall(b)
    for n, s in (('L', 1), ('R', -1)):
        build_platform(b, n, s)
        build_pod(b, n, s)
    build_fin(b)
    build_tunnel(b)
    build_turret(b)
    build_arm(b)
    build_pylons(b)

# ------------------------------------------------------------------ clips
CLAWN = ['claw%d' % i for i in range(4)]
PCN = ['pc%d' % i for i in range(len(PYLONS))]
ARMN = ['armbase', 'upper', 'fore', 'hand']
PARTS = ['body', 'turret', 'tunnel', 'pod.L', 'pod.R', 'plat.L', 'plat.R', 'fin']
GEMS = ['kgem', 'rgem', 'pg.L', 'pg.R']
TURNED = ARMN + CLAWN + ['win']
SCALED = PARTS + GEMS + TURNED + PCN
OFF = (0.02, 0.02, 0.02)
ZW = Z
AWW = (YAW3 @ AW).normalized()                                   # the arm's pitch axis in the world

def rot(axis, a): return Matrix.Rotation(a, 4, axis)

def claw_rot(i, a):
    """Finger i opened by angle a (about the tangent at its hinge)."""
    c = CLAW_A[i]
    r = YAW3 @ (AD * cos(c) + AW * sin(c))
    return rot(Z.cross(r).normalized(), -a)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4,) for n in TURNED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['armbase'] = (Rz(7 * D * sin(w)),)                                    # the arm sways, flexes and works its claw
    fk['upper'] = (rot(AWW, 4 * D * sin(w + 1.0)),)
    fk['fore'] = (rot(AWW, 7 * D * sin(w + 2.2)),)
    fk['hand'] = (rot(AWW, -(4 * D * sin(w + 1.0) + 7 * D * sin(w + 2.2))) @ Rz(0.5 * sin(w)),)   # the hand stays plumb and twists
    for i in range(4):
        fk['claw%d' % i] = (claw_rot(i, 0.20 + 0.22 * sin(2 * w + 0.6)),)
    fk['win'] = (Rz(pi / (2 * NWIN) * sin(w)),)                              # the windows differ in brightness: they travel a quarter place each way and return
    for k, n in enumerate(PCN):                                              # a pulse runs round the pylons' crystals
        sc[n] = (1 + 0.04 * sin(w + k * pi / 2), 1 + 0.09 * max(0.0, cos(w - k * pi / 2)) ** 3 - 0.09 * max(0.0, cos(k * pi / 2)) ** 3 * 0, 1 + 0.04 * sin(w + k * pi / 2))
    sc['kgem'] = uni(1 + 0.10 * sin(w))
    sc['rgem'] = uni(1 + 0.12 * sin(w + 2.0))
    sc['pg.L'] = uni(1 + 0.10 * sin(2 * w))
    sc['pg.R'] = uni(1 + 0.10 * sin(2 * w + pi))
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.05, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    sc['body'] = (1.0, curve([(0, 0.02, 's'), (9, 1.05, 'o'), (11, 1.0, 's')], f), 1.0)       # the hall rises out of the plinth
    for n, t0, dur in (('tunnel', 5, 13), ('pod.R', 10, 10), ('pod.L', 13, 10), ('plat.R', 15, 8), ('plat.L', 18, 8), ('fin', 17, 13)):
        sc[n] = OFF if f < t0 else uni(grow(f, t0, dur))
    sc['turret'] = uni(curve([(18, 0.05, 's'), (27, 1.04, 'o'), (30, 1.0, 's')], f))
    for n, t0 in (('armbase', 27), ('upper', 32), ('fore', 38), ('hand', 44)):                 # the arm builds joint by joint
        sc[n] = OFF if f < t0 else uni(grow(f, t0, 8))
    for i, n in enumerate(CLAWN):
        sc[n] = OFF if f < 48 + i else uni(grow(f, 48 + i, 6))
        fk[n] = (claw_rot(i, curve([(50, 0.7, 's'), (62, 0.0, 'o')], f)),)
    fk['armbase'] = (Rz(curve([(27, -1.9, 's'), (52, 0.0, 'o')], f)),)                         # and swings round as it unfolds
    fk['upper'] = (rot(AWW, curve([(32, -0.5, 's'), (48, 0.0, 'o')], f)),)
    fk['fore'] = (rot(AWW, curve([(38, 1.3, 's'), (56, 0.0, 'o')], f)),)
    fk['hand'] = (rot(AWW, curve([(38, -0.8, 's'), (56, 0.0, 'o')], f)),)
    for k, n in enumerate(PCN):                                                                # then the lights come on
        sc[n] = on(f, 52 + 3 * k)
    for k, n in enumerate(GEMS):
        sc[n] = on(f, 58 + 2.5 * k)
    wv = curve([(62, 0.90, 's'), (67, 1.0, 's')], f)
    sc['win'] = (wv, 1.0, wv)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

NOTE = ('The glowing violet diamond gems, the violet crystals on the pylons and on the arm, and the thin glowing violet strips, slots and windows stay '
        'exactly as rendered: keep their shapes and paint nothing over them. Keep the tunnel, the pods, the fin, the turret and every part of the '
        'robot arm exactly where the render shows them and add no parts.')
UNIT = dict(
    slug='robotic_assembly_bay_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/robotic_assembly_bay_dome_idle.png',
    describe='an alien psionic robotic assembly bay: a heavy machine hall of polished silver plates with a wide arched tunnel mouth in front (nested silver arch ribs, a dark toothed rail, a dark violet interior with glowing lines and a violet tiled floor, a large glowing violet diamond in a silver shield on the arch), a rounded capsule pod on a ledge with a glowing violet strip on either flank, a tall curved silver fin with a glowing violet strip at the back, stacked wavy silver shelf plates, stepped platforms with dark pipes and silver ground fangs, a round two-ringed turret with a row of small glowing windows that carries a jointed silver robot arm with pistons, a violet crystal at the elbow and a four-fingered claw, and silver pylons with violet crystals at the corners',
    paint_style='smooth polished silver-grey alien metal plates with bevelled edges, cool blue-grey shading and fine engraved panel lines, dark gunmetal recesses and ribbed black rails, purple metal bands and trims, dark violet recessed channels with thin glowing violet lines, glowing violet diamond gems and crystals. Strong contrast between pale silver, dark gunmetal and violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
