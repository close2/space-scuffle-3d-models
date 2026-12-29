"""Tech Module Pod (automaton_directorate annex, footprint 2 x 2 cells = 2 x 2 m): an eight-sided armoured steel pod
on a dark plinth with eight splayed feet. Four wide faces (door in front, crates on the right flank, a tank on the
left flank, a link port at the back) alternate with four narrower corner faces that carry a lamp plate each. Chunky
yellow, navy, grey and rust plates fold over the sloped shoulder, a glowing cyan conduit runs round the waist and
arches over the door, and the flat roof carries a bracketed equipment plate with two antennas.
Run: ../../kit/unit.sh buildings/tech_module_pod stills clip=Idle clip=Construct

The two flanks differ, so the paint has an unmirrored 'side' (the -Y flank) and an added 'left' (+Y) view. Glow
materials are constant: the conduit pieces grow out of the wall and the lenses rise out of their housings."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.47, 0.47); STEEL_L = L(0.63, 0.63, 0.62); STEEL_D = L(0.29, 0.29, 0.31); FRAME = L(0.17, 0.17, 0.19)
NAVY = L(0.21, 0.31, 0.53); NAVY_L = L(0.33, 0.44, 0.65); NAVY_D = L(0.13, 0.19, 0.34)
YEL = L(0.85, 0.63, 0.16); YEL_L = L(0.93, 0.76, 0.33); YEL_D = L(0.60, 0.43, 0.11); BLACK = L(0.08, 0.08, 0.09)
RUST = L(0.47, 0.40, 0.35); RUST_L = L(0.56, 0.49, 0.43); DECK = L(0.27, 0.24, 0.23); GLASS = L(0.10, 0.15, 0.22)
PLATE, STEELM, GLOWM, HOT, DEEP, LIGHT = range(6)
MATS = [
    dict(name='Plate', rough=0.55, coat=0.1, metallic=0.35),
    dict(name='Steel', rough=0.42, coat=0.1, metallic=0.7),
    dict(name='Glow', color=L(0.16, 0.72, 0.86), emit=1.0, rough=0.3),        # conduit and lenses
    dict(name='GlowHot', color=L(0.62, 0.95, 1.0), emit=1.3, rough=0.3),      # pupils and travelling pulses
    dict(name='GlowDeep', color=L(0.06, 0.44, 0.66), emit=0.85, rough=0.3),   # the conduit's underside
    dict(name='GlowLight', color=L(0.38, 0.86, 0.95), emit=1.1, rough=0.3),   # the conduit's lit upper edge
]
D = pi / 180

def rad(a): return V((cos(a), sin(a), 0))
def tan(a): return V((-sin(a), cos(a), 0))

# ------------------------------------------------------------------ the body: an irregular octagon (metres)
F = 0.50                          # a face at distance s from the axis spans u = -F s .. F s
CH = (1 + F) / sqrt(2)            # the corner faces lie this much further out than the faces
WALL, ROOF, BASE = 0.84, 0.67, 0.86   # distance of the faces: wall, roof edge, plinth
ZP, ZS, ZR = 0.20, 1.38, 1.66     # top of the plinth, shoulder, roof
HWF, HWC = F * WALL, (1 - F) / sqrt(2) * WALL   # half width of a face and of a corner face
Z0 = 0.62                         # height of the conduit

def kd(k): return 1.0 if k % 2 == 0 else CH
def hw(k): return HWF if k % 2 == 0 else HWC

def prof(p):
    """Body profile: p is the height up to the roof edge, beyond it the distance run inward over the roof."""
    if p <= ZS:
        return WALL, p
    if p <= ZR:
        return WALL + (ROOF - WALL) * (p - ZS) / (ZR - ZS), p
    return ROOF - (p - ZR), ZR

def segn(k, p):
    """Outward normal of side k (0 = +X, counted counter-clockwise in steps of 45 degrees) at profile position p."""
    n = rad(k * 45 * D)
    if p < ZS:
        return n
    if p < ZR:
        return (n * (ZR - ZS) + Z * kd(k) * (WALL - ROOF)).normalized()
    return V(Z)

def pt(k, u, p, out=0.0, nrm=None):
    """Point on side k: u metres along the wall (to the right when seen from outside; narrowing with the body above
    the shoulder), profile position p, `out` metres off the surface."""
    s, z = prof(p)
    a = k * 45 * D
    q = rad(a) * (kd(k) * s) + tan(a) * (u * s / WALL)
    q.z = z
    return q + (nrm if nrm is not None else segn(k, p)) * out

def octring(s, z, f=F):
    """The eight corners of the octagon with faces at distance s; corner k is the right end of side k."""
    out = []
    for k in range(8):
        a = (k + k % 2) * 45 * D
        q = rad(a) * s + tan(a) * f * s * (1 if k % 2 == 0 else -1)
        q.z = z
        out.append(q)
    return out

# conduit: per side the path [(u, p)] and its distance from the wall; pulses travel along it from corner to corner
PIPE = {k: [(-hw(k), Z0), (hw(k), Z0)] for k in range(8)}
PIPE[0] = [(-HWF, Z0), (-0.335, Z0), (-0.26, 1.035), (0.26, 1.035), (0.335, Z0), (HWF, Z0)]   # arch over the door
PIPE[1] = [(-HWC, Z0), (-0.17, Z0), (-0.08, 0.50), (0.08, 0.50), (0.17, Z0), (HWC, Z0)]       # a dip
PIPE_OUT = {k: 0.085 for k in range(8)}
PIPE_OUT[0] = 0.10
PIPE_R = 0.045
CLAMP = {2: (-0.12, 0.2), 3: (0.0,), 5: (-0.08,), 6: (0.10,), 7: (0.0,)}   # steel clamps on the straight runs

def pipe_pts(k):
    return [pt(k, u, p, PIPE_OUT[k]) for u, p in PIPE[k]]

def corner(k):
    """Middle of the elbow coupling between side k and side k + 1."""
    return (pipe_pts(k)[-1] + pipe_pts((k + 1) % 8)[0]) / 2

def run_at(k, t):
    """Point at fraction t of the conduit's run along side k, from the coupling before it to the one after it."""
    pts = [corner((k - 1) % 8)] + pipe_pts(k) + [corner(k)]
    ln = [(b_ - a_).length for a_, b_ in zip(pts, pts[1:])]
    d = max(0.0, min(1.0, t)) * sum(ln)
    for i, l in enumerate(ln):
        if d <= l or i == len(ln) - 1:
            return pts[i].lerp(pts[i + 1], d / l)
        d -= l

# lamps: name -> (position of the lens, normal, radius, bone of the housing)
PENT = {1: 0.0, 3: 0.075, 5: -0.075, 7: 0.075}       # corner faces: centre of the grey lamp plate (u)
LAMPS = {'lens%d' % k: (pt(k, uc, 1.13, 0.075), rad(k * 45 * D), 0.062, 'top%d' % k) for k, uc in PENT.items()}
LAMPS['lensd'] = (pt(0, 0.0, 0.75, 0.085), rad(0), 0.055, 'side0')
LAMPS['lensr'] = (V((0.24, -0.17, ZR + 0.105)), V(Z), 0.032, 'roof')
PORT = pt(4, 0.0, 0.58, 0.085)                         # the link port's glowing core, on bone 'lensp'
ANT = V((-0.29, -0.29, ZR + 0.05))

# ------------------------------------------------------------------ bones
bone('root', (0, 0, 0), (0, 0, 0.1), None)
bone('core', (0, 0, ZP - 0.02), (0, 0, 0.6), 'root')
for k in range(8):
    a = k * 45 * D
    if k % 2:
        bone('foot%d' % k, P(0.60, a, 0.10), P(0.80, a, 0.10), 'root')
    bone('side%d' % k, P(0.50, a, 0.60), P(0.70, a, 0.60), 'core')
    bone('top%d' % k, P(0.42, a, 1.20), P(0.62, a, 1.20), 'core')
    bone('pipe%d' % k, P(0.55 * kd(k), a, Z0), P(0.75 * kd(k), a, Z0), 'core')
    bone('pulse%d' % k, run_at(k, 0.5), run_at(k, 0.5) + Z * 0.06, 'core')
bone('roof', (0, 0, ZR - 0.06), (0, 0, ZR + 0.1), 'core')
bone('ant', ANT, ANT + Z * 0.2, 'roof')
for n, (p, nrm, r, parent) in LAMPS.items():
    bone(n, p - nrm * 0.03, p + nrm * 0.05, parent)
bone('lensp', PORT - rad(pi) * 0.05, PORT + rad(pi) * 0.05, 'side4')

# ------------------------------------------------------------------ helpers
def flat(b, vs, uvs, mat):
    """A flat-shaded face in the current chart."""
    b.face(vs, uvs, mat, uvs)
    b.charts[-1][2][-1].smooth = False

def octloft(b, levels, bone_, color, mat=STEELM, f=F, cap=None, centre=(0.0, 0.0)):
    """Flat-sided octagonal solid through the levels [(face distance, z)]; cap is the colour of the closing top."""
    cf = color if callable(color) else (lambda i, co: color)
    smax = max(s for s, _ in levels)
    U, H = [0.0], [0.0]
    for k in range(8):
        U.append(U[-1] + (2 * f if k % 2 == 0 else (1 - f) * sqrt(2)) * smax)
    for (s0, z0), (s1, z1) in zip(levels, levels[1:]):
        H.append(H[-1] + hypot(s1 - s0, z1 - z0))
    off = V((centre[0], centre[1], 0))
    b.charts.append([U[-1], H[-1], []])
    rings = [[b.vert(q + off, cf(i, q), bone_, 0.5) for q in octring(s, z, f)] for i, (s, z) in enumerate(levels)]
    for i in range(len(levels) - 1):
        for k in range(8):
            j0, j1 = (k - 1) % 8, k
            flat(b, (rings[i][j0], rings[i][j1], rings[i + 1][j1], rings[i + 1][j0]),
                 ((U[k], H[i]), (U[k + 1], H[i]), (U[k + 1], H[i + 1]), (U[k], H[i + 1])), mat)
    if cap is not None:
        s = levels[-1][0]
        b.charts.append([2 * s, 2 * s, []])
        ring = octring(*levels[-1], f)
        flat(b, [b.vert(q + off, cap, bone_, 0.5) for q in ring], [(q.x + s, q.y + s) for q in ring], mat)

def strap(b, k, us, ps, th, bone_, col, col2=None, mat=PLATE, base=0.0, bev=0.012):
    """An armour plate lying on side k and following the body's profile through the positions ps (it bends where
    ps holds the shoulder or the roof edge). us is (u0, u1) or one pair per position; th is the thickness on top
    of `base`; the outer face is drawn in by `bev` for a chamfered edge. col runs to col2 along the plate."""
    m = len(ps)
    us = us if isinstance(us, list) else [us] * m
    col2 = col2 or col
    sn = [segn(k, (ps[i] + ps[i + 1]) / 2) for i in range(m - 1)]
    nr = [(sn[max(i - 1, 0)] + sn[min(i, m - 2)]).normalized() for i in range(m)]
    arc = [0.0]
    for i in range(m - 1):
        arc.append(arc[-1] + (pt(k, 0, ps[i + 1]) - pt(k, 0, ps[i])).length)
    umin = min(u0 for u0, _ in us)
    b.charts.append([max(u1 for _, u1 in us) - umin + 2 * th, arc[-1] + 2 * th, []])
    o, n_, uv = [], [], []
    for i in range(m):
        u0, u1 = us[i]
        e = bev * ((i == 0) - (i == m - 1))
        bu = min(bev, (u1 - u0) * 0.3)
        c = mix(col, col2, arc[i] / arc[-1])
        dk = mix(c, FRAME, 0.6)
        o.append((b.vert(pt(k, u0 + bu, ps[i] + e, base + th, nr[i]), c, bone_, 0.5),
                  b.vert(pt(k, u1 - bu, ps[i] + e, base + th, nr[i]), c, bone_, 0.5)))
        n_.append((b.vert(pt(k, u0, ps[i], base, nr[i]), dk, bone_, 0.5), b.vert(pt(k, u1, ps[i], base, nr[i]), dk, bone_, 0.5)))
        uv.append((th + u0 - umin, th + u1 - umin, th + arc[i]))
    for i in range(m - 1):
        (x0, x1, y), (X0, X1, Y) = uv[i], uv[i + 1]
        flat(b, (o[i][0], o[i][1], o[i + 1][1], o[i + 1][0]), ((x0, y), (x1, y), (X1, Y), (X0, Y)), mat)
        flat(b, (n_[i][0], o[i][0], o[i + 1][0], n_[i + 1][0]), ((x0 - th, y), (x0, y), (X0, Y), (X0 - th, Y)), mat)
        flat(b, (o[i][1], n_[i][1], n_[i + 1][1], o[i + 1][1]), ((x1, y), (x1 + th, y), (X1 + th, Y), (X1, Y)), mat)
    x0, x1, y = uv[0]
    flat(b, (n_[0][0], n_[0][1], o[0][1], o[0][0]), ((x0, y - th), (x1, y - th), (x1, y), (x0, y)), mat)
    x0, x1, y = uv[-1]
    flat(b, (o[-1][0], o[-1][1], n_[-1][1], n_[-1][0]), ((x0, y), (x1, y), (x1, y + th), (x0, y + th)), mat)

def stripes(b, k, u0, u1, p0, p1, out, bone_, h=0.065, lean=1):
    """Black hazard stripes at 45 degrees, lying `out` off side k between p0 and p1 (one flat stretch of the profile)."""
    nrm = segn(k, (p0 + p1) / 2)
    sk = u1 - u0
    b.charts.append([u1 - u0, p1 - p0, []])
    q = p0 - sk
    while q < p1:
        cl = lambda x: min(max(x, p0), p1)
        lo, hi = (q, q + sk) if lean > 0 else (q + sk, q)
        cs = []
        for c in ((u0, cl(lo)), (u1, cl(hi)), (u1, cl(hi + h)), (u0, cl(lo + h))):
            if c not in cs:
                cs.append(c)
        if len(cs) > 2:
            flat(b, [b.vert(pt(k, u, p, out, nrm), BLACK, bone_, 0.5) for u, p in cs], [(u - u0, p - p0) for u, p in cs], PLATE)
        q += 2 * h

def stud(b, p, nrm, bone_, r=0.018, color=STEEL_L, mat=STEELM):
    """A cheap bolt head on a surface with the given normal."""
    nrm, p = V(nrm).normalized(), V(p)
    b.tube([p - nrm * r * 0.3, p + nrm * r * 0.45], [r, r * 0.8], bone_, color, n=5, up=nrm.orthogonal(),
           caps=(False, True), capk=0.35, mat=mat)

def st(b, k, u, p, out, bone_, r=0.018, color=STEEL_L, mat=STEELM):
    """A bolt on side k."""
    stud(b, pt(k, u, p, out), segn(k, p), bone_, r, color, mat)

def glow_lamp(b, name, hood=STEEL_D):
    """A round lamp: dark bezel, cyan lens and a brighter pupil (lens and pupil on the lamp's own bone)."""
    p, nrm, r, parent = LAMPS[name]
    lamp(b, p, nrm, r, parent, name, hood, GLOWM, mat=STEELM)
    b.blob(p + nrm * r * 0.62, nrm.orthogonal().normalized() * r * 0.45, r * 0.45, r * 0.3, name, BLACK, up=nrm, n=8, k=5, mat=HOT)

def pipe_mat(t, th):
    """Three tones round the conduit: lit upper outer edge, mid, deep underside."""
    key = 0.7 * (sin(th) - cos(th))
    return LIGHT if key > 0.6 else DEEP if key < -0.6 else GLOWM

# ------------------------------------------------------------------ model
def build_base(b):
    octloft(b, [(BASE, 0.0), (BASE, 0.15), (BASE - 0.03, ZP)], 'root',
            lambda i, co: mix(STEEL_D, STEEL, 0.2 + 0.4 * i), cap=FRAME)
    ring = octring(BASE, 0.0)
    for k in range(8):
        a = k * 45 * D
        for u in (-0.2, 0.2):   # bolts on the plinth
            stud(b, rad(a) * (kd(k) * BASE) + tan(a) * u + Z * 0.085, rad(a), 'root', 0.022, STEEL)
        # a splayed foot at each corner of the octagon: a tall block clasping the corner, a strut and a toe
        v = ring[k]
        d = V((v.x, v.y, 0)).normalized()
        tip = (1.0 - 0.072 * min(abs(d.x), abs(d.y))) / max(abs(d.x), abs(d.y)) - hypot(v.x, v.y) - 0.016
        shape = ((-0.10, 0.10, 0.135), (0.02, 0.10, 0.135), (0.05, 0.09, 0.075), (tip - 0.03, 0.078, 0.052), (tip, 0.072, 0.040))
        b.tube([v + d * x + Z * c for x, _, c in shape], [(a_, c) for _, a_, c in shape], 'foot%d' % (k + (k + 1) % 2),
               lambda t, th, co: mix(STEEL_D, STEEL, ss(0.0, 0.27, co.z)), n=12, up=Z, e=8, mat=STEELM, capk=0.1)
        stud(b, v + d * 0.03 + Z * 0.272, Z, 'foot%d' % (k + (k + 1) % 2), 0.022, STEEL)

def build_core(b):
    octloft(b, [(WALL, ZP - 0.02), (WALL, ZS), (ROOF, ZR)], 'core',
            lambda i, co: (STEEL_D, mix(FRAME, STEEL_D, 0.5), DECK)[i], cap=DECK)

def build_pipe(b):
    for k in range(8):
        a, sd = k * 45 * D, 'side%d' % k
        pts = pipe_pts(k)
        b.tube(pts, [PIPE_R] * len(pts), 'pipe%d' % k, BLACK, n=8, up=rad(a), mat=pipe_mat, caps=(False, False))
        for i in range(1, len(pts) - 1):   # steel sleeves over the bends
            d = (pts[i + 1] - pts[i - 1]).normalized()
            cyl(b, pts[i] - d * 0.04, pts[i] + d * 0.04, 0.060, sd, STEEL, rad(a), n=10, mat=STEELM)
        for u in CLAMP.get(k, ()):
            q = pt(k, u, Z0, PIPE_OUT[k])
            cyl(b, q - tan(a) * 0.028, q + tan(a) * 0.028, 0.061, sd, STEEL, rad(a), n=10, mat=STEELM)
            box(b, q - rad(a) * 0.09, q - rad(a) * 0.03, 0.022, 0.03, sd, STEEL_D, Z, e=6, n=8, mat=STEELM)
        p0, p1 = pts[-1], pipe_pts((k + 1) % 8)[0]   # elbow coupling round the corner to the next side
        d = (p1 - p0).normalized()
        cyl(b, p0 - d * 0.035, p1 + d * 0.035, 0.064, sd, edge(STEEL, STEEL_L, 0.9), Z, n=10, mat=STEELM)
        # the light pulse that travels along this side (it starts and ends inside the couplings)
        b.blob(run_at(k, 0.5), Z * 0.054, 0.054, 0.054, 'pulse%d' % k, BLACK, up=rad(a), n=8, k=6, mat=HOT)

def build_corner(b, k):
    """A corner face: yellow and navy bands below, a yellow hood with a grey lamp plate and a rust cap above."""
    sd, tp, h = 'side%d' % k, 'top%d' % k, HWC
    strap(b, k, (-h + 0.02, h - 0.02), [0.225, 0.49], 0.030, sd, YEL_D, YEL)
    strap(b, k, (-h + 0.035, h - 0.035), [0.505, 0.77], 0.028, sd, NAVY, NAVY_L)
    for u in (-h + 0.07, h - 0.07):
        st(b, k, u, 0.27, 0.030, sd, 0.018, YEL_L, PLATE)
        st(b, k, u, 0.72, 0.028, sd)
    uc = PENT[k]
    hz = (uc > 0) - (uc < 0)   # the hazard strap takes the side the lamp plate leaves free
    strap(b, k, (-h + 0.012, h - 0.012), [0.86, ZS, ZR - 0.03], 0.040, tp, YEL, YEL_L)
    if hz:
        u0, u1 = sorted((-hz * (h - 0.004), -hz * 0.13))
        strap(b, k, (u0, u1), [0.80, ZS, ZS + 0.21], 0.066, tp, YEL, YEL_L)
        stripes(b, k, u0 + 0.014, u1 - 0.014, 0.815, ZS - 0.005, 0.070, tp, lean=hz)
        stripes(b, k, u0 + 0.014, u1 - 0.014, ZS + 0.01, ZS + 0.195, 0.068, tp, lean=hz)
    w = 0.185 if hz else 0.20
    strap(b, k, [(uc - w, uc + w), (uc - w, uc + w), (uc - 0.035, uc + 0.035)], [0.885, ZS, ZS + 0.22], 0.075, tp,
          STEEL, STEEL_L, mat=STEELM)
    for u in (uc - w + 0.04, uc + w - 0.04):
        st(b, k, u, 0.93, 0.075, tp)
        st(b, k, u, ZS - 0.05, 0.075, tp)
    st(b, k, uc, ZS + 0.14, 0.072, tp)
    strap(b, k, (-0.25, 0.25), [ZR - 0.10, ZR, ZR + 0.15], 0.080, tp, RUST, RUST_L, mat=STEELM, bev=0.018)
    for u in (-0.18, 0.18):
        st(b, k, u, ZR + 0.06, 0.080, tp, 0.020, STEEL)
    glow_lamp(b, 'lens%d' % k)

def build_front(b):
    """+X: the door with its lamp, vent and hinges, three indicator bars, and a navy plate over the shoulder."""
    sd, tp = 'side0', 'top0'
    strap(b, 0, (-0.30, 0.30), [0.235, 0.975], 0.050, sd, STEEL_D, STEEL, mat=STEELM)
    strap(b, 0, [(-0.19, 0.19), (-0.255, 0.255), (-0.255, 0.255), (-0.19, 0.19)], [0.285, 0.36, 0.86, 0.93], 0.036, sd,
          STEEL, STEEL_L, mat=STEELM, base=0.05)
    for j in range(4):
        strap(b, 0, (-0.10, 0.10), [0.395 + 0.047 * j, 0.42 + 0.047 * j], 0.008, sd, BLACK, mat=STEELM, base=0.086, bev=0.003)
    for p in (0.50, 0.80):   # hinges
        strap(b, 0, (0.215, 0.315), [p, p + 0.085], 0.048, sd, STEEL_D, STEEL, mat=STEELM, base=0.05, bev=0.008)
        st(b, 0, 0.29, p + 0.042, 0.098, sd, 0.014)
    for u in (-0.215, 0.215):
        st(b, 0, u, 0.40, 0.086, sd, 0.016)
        st(b, 0, u * (1 if u < 0 else 0.6), 0.86, 0.086, sd, 0.016)
    for j, m in enumerate((DEEP, GLOWM, LIGHT)):   # indicator bars beside the door
        strap(b, 0, (0.318, 0.360), [0.80 + 0.048 * j, 0.832 + 0.048 * j], 0.028, sd, BLACK, mat=m, bev=0.004)
    glow_lamp(b, 'lensd')
    strap(b, 0, (-0.265, 0.265), [1.12, ZS, ZS + 0.28], 0.075, tp, NAVY, NAVY_L, bev=0.016)
    strap(b, 0, [(-0.14, 0.14), (-0.14, 0.14), (-0.085, 0.085)], [ZS + 0.04, ZS + 0.13, ZS + 0.24], 0.022, tp, NAVY_L,
          NAVY, base=0.075, bev=0.006)
    for u in (-0.215, 0.215):
        st(b, 0, u, 1.17, 0.075, tp)
        st(b, 0, u, ZS + 0.235, 0.073, tp)
    for s in (-1, 1):   # slim grey clips beside the navy plate
        u0, u1 = sorted((s * 0.290, s * 0.362))
        strap(b, 0, (u0, u1), [1.07, ZS, ZS + 0.13], 0.050, tp, STEEL, STEEL_L, mat=STEELM, bev=0.008)

def build_right(b):
    """-Y: two stacked steel crates, a navy panel with indicator bars, and a big grey plate between yellow straps."""
    k, sd, tp, a = 6, 'side6', 'top6', 270 * D
    uc = -0.155
    for z, c, w, out in ((0.685, 0.175, 0.195, 0.15), (0.285, 0.205, 0.21, 0.125)):   # upper and lower crate
        box(b, pt(k, uc, z, -0.03), pt(k, uc, z, out), w, c, sd, edge(STEEL, STEEL_L, 0.8), Z, e=7, n=16, mat=STEELM, bev=0.10)
    strap(b, k, (uc - 0.15, uc + 0.15), [0.60, 0.80], 0.014, sd, STEEL_L, mat=STEELM, base=0.15)   # raised lid panel
    strap(b, k, (uc - 0.11, uc + 0.11), [0.33, 0.395], 0.010, sd, BLACK, mat=STEELM, base=0.125, bev=0.004)   # grip slot
    strap(b, k, (uc - 0.16, uc - 0.02), [0.535, 0.595], 0.006, sd, YEL, base=0.15, bev=0.002)
    stripes(b, k, uc - 0.158, uc - 0.022, 0.537, 0.593, 0.158, sd, h=0.03)
    for u in (uc - 0.09, uc + 0.09):   # handles on the upper crate
        box(b, pt(k, u, 0.87, 0.04), pt(k, u, 0.87, 0.13), 0.026, 0.022, sd, STEEL_D, Z, e=6, n=8, mat=STEELM)
    for u in (uc - 0.16, uc + 0.16):
        st(b, k, u, 0.83, 0.15, sd, 0.015)
        st(b, k, u, 0.13, 0.125, sd, 0.015)
        st(b, k, u, 0.45, 0.125, sd, 0.015)
    strap(b, k, (0.10, 0.355), [0.235, 0.53], 0.026, sd, NAVY_D, NAVY)
    for j, m in enumerate((DEEP, GLOWM, GLOWM, LIGHT)):
        strap(b, k, (0.19, 0.265), [0.275 + 0.052 * j, 0.31 + 0.052 * j], 0.012, sd, BLACK, mat=m, base=0.026, bev=0.004)
    strap(b, k, (-0.36, 0.36), [0.93, ZS, ZR - 0.04], 0.036, tp, YEL, YEL_L)
    strap(b, k, (-0.235, 0.235), [0.905, ZS, ZS + 0.27], 0.082, tp, STEEL, STEEL_L, mat=STEELM, bev=0.02)
    for u in (-0.175, 0.175):
        st(b, k, u, 0.97, 0.082, tp, 0.028)
        st(b, k, u, ZS - 0.07, 0.082, tp, 0.028)
        st(b, k, u * 0.8, ZS + 0.20, 0.080, tp, 0.024)
        st(b, k, u * 1.72, 1.0, 0.036, tp, 0.016, YEL_L, PLATE)
        st(b, k, u * 1.72, ZS + 0.2, 0.036, tp, 0.016, YEL_L, PLATE)

def build_left(b):
    """+Y: a steel tank with yellow bands under the conduit, a dark service panel, yellow and grey shoulder plates."""
    k, sd, tp, a = 2, 'side2', 'top2', 90 * D
    c = lambda u: pt(k, u, 0.37, 0.05)
    cyl(b, c(-0.30), c(0.30), 0.100, sd, edge(STEEL, STEEL_L, 0.9), Z, n=14, mat=STEELM, bev=0.25)
    for u in (-0.15, 0.15):
        cyl(b, c(u - 0.025), c(u + 0.025), 0.110, sd, YEL, Z, n=14, bev=0.08)
        box(b, pt(k, u, 0.37, -0.02), pt(k, u, 0.37, 0.04), 0.05, 0.09, sd, STEEL_D, Z, e=6, n=8, mat=STEELM)
    strap(b, k, (-0.32, 0.32), [0.73, 0.875], 0.030, sd, STEEL_D, STEEL, mat=STEELM)
    for u in (-0.27, 0.0, 0.27):
        st(b, k, u, 0.80, 0.030, sd, 0.016)
    for j, m in enumerate((LIGHT, GLOWM, DEEP)):
        strap(b, k, (-0.17 + 0.07 * j, -0.125 + 0.07 * j), [0.775, 0.83], 0.008, sd, BLACK, mat=m, base=0.030, bev=0.004)
    strap(b, k, (-0.36, 0.36), [0.97, ZS, ZR - 0.04], 0.030, tp, NAVY_D, NAVY)
    strap(b, k, (-0.355, 0.065), [0.91, ZS, ZS + 0.28], 0.078, tp, YEL, YEL_L, bev=0.018)
    strap(b, k, (0.105, 0.355), [1.01, ZS, ZS + 0.20], 0.056, tp, STEEL, STEEL_L, mat=STEELM)
    for u, p in ((-0.30, 0.97), (0.01, 0.97), (-0.30, ZS + 0.23), (0.01, ZS + 0.23)):
        st(b, k, u, p, 0.077, tp, 0.022, YEL_L, PLATE)
    for u, p in ((0.15, 1.06), (0.31, 1.06), (0.23, ZS + 0.13)):
        st(b, k, u, p, 0.055, tp)

def build_back(b):
    """-X: the link port (a steel collar round a glowing core) on a navy plate, a navy plate and a grey vent above."""
    k, sd, tp, n = 4, 'side4', 'top4', rad(pi)
    strap(b, k, (-0.335, 0.335), [0.235, 0.94], 0.030, sd, NAVY_D, NAVY)
    q = pt(k, 0.0, 0.58)
    cyl(b, q - n * 0.02, q + n * 0.10, 0.265, sd, edge(STEEL, STEEL_L, 0.9), Z, n=20, mat=STEELM, bev=0.10)
    cyl(b, q + n * 0.09, q + n * 0.115, 0.19, sd, STEEL_D, Z, n=16, mat=STEELM, bev=0.2)
    b.blob(PORT + n * 0.020, Z * 0.135, 0.135, 0.040, 'lensp', BLACK, up=n, n=16, k=6, mat=DEEP)
    b.blob(PORT + n * 0.035, Z * 0.090, 0.090, 0.035, 'lensp', BLACK, up=n, n=12, k=6, mat=GLOWM)
    b.blob(PORT + n * 0.052, Z * 0.040, 0.040, 0.025, 'lensp', BLACK, up=n, n=8, k=5, mat=HOT)
    for i in range(8):
        a = (i + 0.5) * 45 * D
        stud(b, q + n * 0.10 + (tan(pi) * cos(a) + Z * sin(a)) * 0.228, n, sd, 0.018)
    for u, p in ((-0.29, 0.29), (0.29, 0.29), (-0.29, 0.89), (0.29, 0.89)):
        st(b, k, u, p, 0.030, sd)
    strap(b, k, (-0.36, -0.03), [1.0, ZS, ZS + 0.28], 0.076, tp, NAVY, NAVY_L, bev=0.018)
    strap(b, k, (0.015, 0.36), [1.0, ZS, ZS + 0.27], 0.060, tp, STEEL, STEEL_L, mat=STEELM)
    for j in range(3):
        strap(b, k, (0.07, 0.31), [ZS + 0.05 + 0.07 * j, ZS + 0.085 + 0.07 * j], 0.006, tp, BLACK, mat=STEELM, base=0.060, bev=0.003)
    for u, p in ((-0.31, 1.06), (-0.08, 1.06), (-0.195, ZS + 0.23)):
        st(b, k, u, p, 0.075, tp)
    for u in (0.06, 0.32):
        st(b, k, u, 1.07, 0.060, tp)

def build_roof(b):
    """The equipment plate in its eight brackets: lens port, hatch, box, vent, lamp and two antennas."""
    z = ZR
    octloft(b, [(0.42, z - 0.02), (0.42, z + 0.045), (0.395, z + 0.062)], 'roof', lambda i, co: (STEEL_D, STEEL, STEEL)[i],
            f=0.78, cap=STEEL)
    octloft(b, [(0.345, z + 0.055), (0.345, z + 0.092), (0.325, z + 0.103)], 'roof', lambda i, co: (STEEL, STEEL_L, STEEL_L)[i],
            f=0.78, cap=mix(STEEL, STEEL_L, 0.6))
    for k in (0, 2, 4, 6):
        a = k * 45 * D
        for u in (-0.20, 0.20):
            box(b, rad(a) * 0.545 + tan(a) * u + Z * (z + 0.012), rad(a) * 0.38 + tan(a) * u + Z * (z + 0.088), 0.036, 0.022,
                'roof', STEEL_D, Z, e=6, n=8, mat=STEELM)
            stud(b, rad(a) * 0.40 + tan(a) * u + Z * (z + 0.108), Z, 'roof', 0.014)
    t = z + 0.103
    cyl(b, (-0.18, 0.07, t - 0.01), (-0.18, 0.07, t + 0.04), 0.085, 'roof', edge(STEEL, STEEL_L, 0.9), V((1, 0, 0)), n=14, mat=STEELM)
    b.blob(V((-0.18, 0.07, t + 0.043)), V((0.055, 0, 0)), 0.055, 0.024, 'roof', GLASS, up=Z, n=12, k=6, mat=STEELM)
    octloft(b, [(0.09, t - 0.005), (0.09, t + 0.018)], 'roof', STEEL, f=0.7, cap=STEEL_L, centre=(0.0, -0.04))
    box(b, (0.04, 0.20, t + 0.03), (0.15, 0.20, t + 0.03), 0.05, 0.034, 'roof', edge(STEEL, STEEL_L), Z, e=7, n=12, mat=STEELM)
    cyl(b, (0.15, 0.20, t + 0.03), (0.20, 0.20, t + 0.03), 0.014, 'roof', RUST, Z, n=6, mat=STEELM)
    for j in range(4):   # vent slats
        box(b, (0.145 + 0.038 * j, -0.05, t + 0.004), (0.145 + 0.038 * j, 0.09, t + 0.004), 0.011, 0.006, 'roof', BLACK, Z,
            e=5, n=6, mat=STEELM)
    for sx, sy in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
        stud(b, V((sx * 0.275, sy * 0.275, t)), Z, 'roof', 0.016)
    glow_lamp(b, 'lensr')
    # antenna mount and two rods of different height
    box(b, ANT - Z * 0.03, ANT + Z * 0.075, 0.05, 0.05, 'roof', edge(STEEL, STEEL_L), V((1, 0, 0)), e=6, n=12, mat=STEELM)
    for dx, dy, h in ((-0.02, 0.012, 0.47), (0.022, -0.016, 0.29)):
        q = ANT + V((dx, dy, 0.07))
        b.tube([q, q + Z * 0.05, q + Z * 0.06, q + Z * h], [0.019, 0.019, 0.010, 0.007], 'ant',
               lambda t_, th, co: mix(STEEL_D, STEEL, t_), n=6, up=V((1, 0, 0)), mat=STEELM, capk=0.5)

def build(b):
    build_base(b)
    build_core(b)
    build_pipe(b)
    for k in (1, 3, 5, 7):
        build_corner(b, k)
    build_front(b)
    build_right(b)
    build_left(b)
    build_back(b)
    build_roof(b)

# ------------------------------------------------------------------ clips
R8 = range(8)
LENSES = list(LAMPS) + ['lensp']
LENS_N = {n: v[1] for n, v in LAMPS.items()}
LENS_N['lensp'] = rad(pi)
PULSES = ['pulse%d' % k for k in R8]
MOVED = PULSES + LENSES + ['ant']
SCALED = (['foot%d' % k for k in (1, 3, 5, 7)] + ['core', 'roof', 'ant'] + PULSES + LENSES
          + [n % k for n in ('side%d', 'top%d', 'pipe%d') for k in R8])

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    return {n: (I4, (0, 0, 0)) for n in MOVED}, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    """A light pulse travels along the conduit on every side, from one elbow coupling into the next (it shrinks to
    nothing inside the couplings, where it jumps back); the lenses breathe out of step; the antennas tremble."""
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    for k in R8:
        t = (f / IDLE + 0.5 + k * 0.375) % 1.0
        fk['pulse%d' % k] = (I4, tuple(run_at(k, t) - run_at(k, 0.5)))
        s = max(0.03, min(1.0, 5.0 * sin(pi * t))) * (1 + 0.10 * sin(2 * w + k))
        sc['pulse%d' % k] = (s, s, s)
    for j, n in enumerate(LENSES):
        s = 1 + 0.09 * (0.5 - 0.5 * cos(2 * w + j * 1.9))
        sc[n] = (s, s, s)
    fk['ant'] = (Rx(1.3 * D * sin(w)) @ Ry(0.9 * D * sin(2 * w + 0.7)),)
    return fk, planted, sc

CONSTRUCT = 72

def pop(f, t0, dur=5.0):
    """Scale of a part that grows out of its hiding place, overshoots a little and settles."""
    s = curve([(t0, 0.02, 's'), (t0 + dur * 0.7, 1.07, 'o'), (t0 + dur, 1.0, 's')], f)
    return (s, s, s)

def construct(f):
    """Plinth first; the feet unfold, the dark core rises out of the plinth, the wall fittings and then the shoulder
    armour bolt on, the roof plate and the antennas come up, and last the conduit lights up side after side, the
    lenses rise out of their housings and the pulses appear."""
    fk, sc = rest()
    for i, k in enumerate((7, 1, 5, 3)):
        sc['foot%d' % k] = pop(f, 0.5 + 1.5 * i)
    sc['core'] = (1.0, curve([(6, 0.02, 's'), (19, 1.04, 'o'), (22, 1.0, 's')], f), 1.0)
    for i, k in enumerate((0, 6, 2, 4, 7, 1, 5, 3)):
        sc['side%d' % k] = pop(f, 22 + 1.6 * i)
    for i, k in enumerate((6, 0, 2, 4, 7, 1, 5, 3)):
        sc['top%d' % k] = pop(f, 34 + 1.8 * i)
    sc['roof'] = pop(f, 49, 6)
    sc['ant'] = (1.0, curve([(54, 0.02, 's'), (59, 1.12, 'o'), (62, 1.0, 's')], f), 1.0)
    for i, k in enumerate((7, 0, 1, 2, 3, 4, 5, 6)):
        sc['pipe%d' % k] = pop(f, 57 + 1.0 * i, 4)
    dark = curve([(63, 1.0, 's'), (68, 0.0, 'o')], f)
    for n in LENSES:
        fk[n] = (I4, tuple(LENS_N[n] * -0.13 * dark))
    for k in R8:
        sc['pulse%d' % k] = pop(f, 66, 4)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the flanks differ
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

NO_DOOR = 'The door exists only on the front of the building: paint no door here, and paint only what the render shows.'
UNIT = dict(
    slug='tech_module_pod',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/tech_module_pod_idle.png',
    describe='a compact eight-sided armoured steel pod, as tall as it is wide: a dark steel plinth on splayed clawed feet, dark riveted walls with yellow and navy blue bands on the corner faces, a thick glowing cyan conduit with steel couplings running round the waist, chunky bolted armour plates in yellow, navy blue, grey and rusty brown with black-and-yellow hazard stripes folded over the sloped shoulder, round glowing cyan lamps on grey plates at the corners, and a flat roof with a bracketed grey equipment plate and two short antennas',
    paint_style='worn riveted steel in grey and dark gunmetal, plated armour in yellow and navy blue with black-and-yellow hazard stripes, rust-brown cap plates, scratches, chipped paint and rust streaks, a glowing cyan conduit and small round cyan lamps.',
    paint_notes={v: NO_DOOR for v in ('side', 'back')},
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
