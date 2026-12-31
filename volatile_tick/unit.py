"""Acid-Burst Beetle / volatile_tick (sylvan_swarm). Run: ../kit/unit.sh volatile_tick stills clip=Walk"""
import sys, os, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit

# ------------------------------------------------------------------ palette and materials
BRN = L(0.27, 0.18, 0.10); BRN_L = L(0.46, 0.33, 0.17); BRZ = L(0.60, 0.44, 0.20); TEALD = L(0.09, 0.27, 0.22)
TEALM = L(0.17, 0.45, 0.34); JOINT = L(0.36, 0.22, 0.11); HORN_L = L(0.80, 0.62, 0.34); HORN_D = L(0.50, 0.27, 0.10)
ACID = L(0.42, 0.80, 0.10); ACID_D = L(0.16, 0.42, 0.06); ACID_L = L(0.72, 0.95, 0.25); ACID_P = L(0.66, 0.85, 0.24)
BLACK = L(0.04, 0.05, 0.04); MOSS = L(0.42, 0.50, 0.12)
MATS = MATERIALS + [
    dict(name='Sac', rough=0.10, coat=1.0, emit=0.45),      # the acid sac: painted, and glowing
]
SAC = 6

def plate(t, th, co):
    """Bronze-brown chitin with a teal-green sheen on top and bronze rims."""
    c = mix(mix(BRN, BRN_L, ss(-0.2, 0.9, sin(th))), TEALM, 0.55 * ss(0.35, 0.95, sin(th)) * ss(0.15, 0.5, t) * ss(0.95, 0.6, t))
    return mix(c, BRZ, ss(0.72, 0.98, abs(cos(th))) * 0.7)

# ------------------------------------------------------------------ abdomen cup and the acid sac
S = V((-0.45, 0, 0.82))            # centre of the abdomen: the sac is the upper half-ellipsoid, the cup the lower
RX, RY, RZ, RZL = 0.95, 0.84, 0.95, 0.58

def sdir(az, el):
    """Unit vector: az degrees from +X toward +Y, el degrees above the horizon."""
    a, e = radians(az), radians(el)
    return V((cos(a) * cos(e), sin(a) * cos(e), sin(e)))

def spos(d, lift=0.0):
    """Point on the abdomen in direction d (below the equator it is the shallower cup), lift = height above it."""
    return S + V((d.x * (RX + lift), d.y * (RY + lift), d.z * ((RZ if d.z >= 0 else RZL) + lift)))

def snorm(d):
    return V((d.x / RX, d.y / RY, d.z / (RZ if d.z >= 0 else RZL))).normalized()

# bubbles: (azimuth, elevation, radius, lobe bone or None)
BUBBLES = [(0, 88, 0.36, 0)]
BUBBLES += [(a + 12, 52 + (5 if i % 2 else -3), 0.35 if i % 2 else 0.39, i + 1) for i, a in enumerate(range(0, 360, 60))]
BUBBLES += [(a - 8, 17 + (6 if i % 3 == 0 else 0), 0.31 + 0.04 * (i % 2), None) for i, a in enumerate(range(0, 360, 40))]
BUBBLES += [(a + 40, 33, 0.16, None) for a in range(0, 360, 60)]
BUBBLES += [(a + 45, 70, 0.14, None) for a in range(0, 360, 90)]
NLOBE = 7
MEMBRANE = L(0.50, 0.62, 0.13)

def rim_plate(b, az, e0, e1, w, lift, spot=False):
    """A pointed tile lying on the abdomen at azimuth az, from elevation e0 up to its tip at e1."""
    k = 9
    ts = [i / (k - 1) for i in range(k)]
    ds = [sdir(az, e0 + (e1 - e0) * t) for t in ts]
    pts = [spos(d, lift * (0.4 + 0.6 * sin(pi * t) ** 0.5)) for d, t in zip(ds, ts)]
    rad = [(w * (0.80 + 0.2 * sin(pi * min(1, t * 1.6))) * (1 - 0.8 * ss(0.55, 1.0, t)), 0.035 * (0.5 + 0.5 * sin(pi * t) ** 0.5)) for t in ts]
    out = snorm(sdir(az, (e0 + e1) / 2))
    b.tube(pts, rad, 'body', lambda t, th, co: mix(mix(mix(BRN, BRN_L, t), TEALD, 0.45 * ss(0.2, 0.7, t)), BRZ, ss(0.62, 0.97, abs(cos(th))) * 0.75),
           up=out, n=12, e=2.8, bend=-w / 1.8, capk=1.6)
    if spot:
        d = sdir(az, e0 + (e1 - e0) * 0.42)
        b.spot(spos(d, lift + 0.035), snorm(d), 0.05, 'body')

def build_abdomen(b):
    b.side = 1
    # the cup: the lower half of the abdomen, a bowl of segmented plates
    def ccol(t, th, co):
        seg = abs(sin(t * pi * 4.5))
        c = mix(mix(BRN, BRN_L, ss(0.2, 0.8, t)), TEALD, 0.35 * ss(0.5, 0.9, t))
        c = mix(c, BRN, 0.6 * ss(0.3, 0.0, seg))          # dark seams between the belly rings
        return mix(mix(BELLY, BRN, 0.6), c, ss(0.05, 0.3, t))
    k = 14
    els = [-86 + 94 * i / (k - 1) for i in range(k)]
    b.tube([(S.x, 0, S.z + RZL * sin(radians(e_))) for e_ in els],
           [(RY * 1.02 * cos(radians(e_)), RX * 1.02 * cos(radians(e_))) for e_ in els], 'body', ccol, up=(1, 0, 0),
           n=40, e=2.1, capk=0.3, mod=lambda t, th: 1 + 0.02 * abs(sin(t * pi * 4.5)) ** 0.5,
           mat=lambda t, th: BELLYM if t < 0.25 else CHITIN)
    # two rows of pointed rim plates overlapping the base of the sac round the back and flanks
    for i, az in enumerate(range(64, 297, 29)):
        rim_plate(b, az, -40, 4, 0.27, 0.03)
    for i, az in enumerate(range(50, 311, 29)):
        rim_plate(b, az, -10, 25 + 7 * (i % 2), 0.26, 0.055, spot=i in (1, 3, 6, 8))
    # the sac: a membrane dome carrying big cells that bulge out of it
    bone('sac', (S.x, 0, 0.70), (S.x, 0, 1.70), 'body')

    def dome(t, th, co):
        d = (co - S).normalized()
        return mix(mix(ACID_D, MEMBRANE, ss(-0.1, 0.4, d.z)), ACID_P, 0.35 * ss(0.5, 1.0, d.z))
    k = 16
    els = [90 * (i + 0.5) / k for i in range(k)]
    b.tube([(S.x, 0, S.z + RZ * 0.95 * sin(radians(e_))) for e_ in els],
           [(RY * 0.95 * cos(radians(e_)), RX * 0.95 * cos(radians(e_))) for e_ in els], 'sac', dome, up=(1, 0, 0),
           n=36, mat=SAC, capk=0.3, caps=(False, True))
    b.tube([(S.x, 0, 0.56), (S.x, 0, 0.62), (S.x, 0, 0.72), (S.x, 0, S.z + 0.03)],
           [(RY * 0.45, RX * 0.45), (RY * 0.72, RX * 0.72), (RY * 0.89, RX * 0.89), (RY * 0.95, RX * 0.95)], 'sac',
           lambda t, th, co: mix(ACID_D, MEMBRANE, 0.5 * t), up=(1, 0, 0), n=36, mat=SAC, caps=(True, False), capk=0.1)
    rng = random.Random(3)
    for az, el, r, lobe in BUBBLES:
        az, el = az + rng.uniform(-5, 5), min(el + rng.uniform(-3, 3), 90)
        r *= rng.uniform(0.93, 1.07)
        d = sdir(az, el)
        nrm = snorm(d)
        p = spos(d, -0.07)
        bn = 'sac'
        if lobe is not None:
            bn = 'lobe%d' % lobe
            bone(bn, p - nrm * r * 0.9, p + nrm * r * 0.6, 'sac')
        tg = nrm.orthogonal().normalized()
        lit = V((0.25, -0.35, 0.9)).normalized()

        def bcol(t, th, co, p=p, nrm=nrm, r=r):
            h = (co - p).dot(nrm) / (r * 0.5)              # 0 at the cell's rim, 1 at its crown
            c = mix(ACID_D, ACID, ss(-0.1, 0.7, h))
            return mix(c, ACID_L, 0.7 * ss(0.55, 1.0, h) * ss(-0.2, 0.7, (co - p).normalized().dot(lit)))
        b.blob(p, tg * r, r, r * 0.5, bn, bcol, up=nrm, n=16, k=10, mat=SAC, e=2.2)
    # acid running down the flanks from between the cells
    for az, e0, e1 in ((-58, 36, 20), (-104, 34, 22), (75, 36, 20), (-20, 36, 24), (155, 34, 22), (-150, 34, 20)):
        pts = [spos(sdir(az, e0 + (e1 - e0) * t), lf) for t, lf in ((0, -0.02), (0.5, 0.03), (0.85, 0.045), (1.0, 0.05))]
        b.tube(pts, [0.05, 0.03, 0.024, 0.042], 'sac' if e1 > 0 else 'body', ACID, n=8, k=9, mat=GLOW, capk=1.0)

# ------------------------------------------------------------------ thorax shields and head
PLATES = (  # front edge, peak (rear top), half-width, thickness
    (V((0.88, 0, 0.86)), V((0.33, 0, 1.44)), 0.76, 0.07),
    (V((1.18, 0, 0.68)), V((0.64, 0, 1.16)), 0.64, 0.065),
)

def plate_pt(i, t, lat, lift=0.0):
    """Point on the upper face of shield plate i: t along it from the front edge to the peak, lat = sideways."""
    f, pk, w, th_ = PLATES[i]
    d = (pk - f).normalized()
    dors = V((-d.z, 0, d.x)) * (1 if d.x < 0 else -1)
    dors = dors if dors.z > 0 else -dors
    wl = w * (0.82 + 0.18 * sin(pi * min(t * 1.4, 1))) * (1 - 0.72 * ss(0.5, 1.0, t))
    return f.lerp(pk, t) + dors * (th_ + lift + 0.05 * sin(pi * t) - 0.42 * wl * (lat / max(wl, 1e-3)) ** 2) + V((0, lat, 0)), dors

def build_thorax(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.85, 0, 0.42), (0.4, 0, 0.55), 'root')

    def core(t, th, co):
        return mix(mix(BELLY, BRN, 0.55), mix(BRN, TEALD, 0.4), ss(-0.5, 0.3, sin(th)))
    b.tube([(0.15, 0, 0.62), (0.55, 0, 0.64), (0.90, 0, 0.58), (1.14, 0, 0.52)],
           [(0.66, 0.36), (0.62, 0.38), (0.52, 0.30), (0.32, 0.20)], 'body', core, k=14, n=20, e=2.5,
           mat=lambda t, th: BELLYM if sin(th) < -0.55 else CHITIN)
    for i, (f, pk, w, th_) in enumerate(PLATES):
        d = (pk - f).normalized()
        dors = V((-d.z, 0, d.x))
        dors = dors if dors.z > 0 else -dors
        ts = (0, 0.25, 0.5, 0.75, 1.0)
        pts = [f.lerp(pk, t) + dors * 0.05 * sin(pi * t) for t in ts]
        rad = [(w * 0.82, th_ * 0.7), (w * 0.97, th_), (w, th_), (w * 0.72, th_), (w * 0.2, th_ * 0.5)]
        b.tube(pts, rad, 'body', plate, up=dors, k=14, n=22, e=3.4, bend=-0.42, capk=1.8)
        # raised midline keel ending in the peak
        b.tube([f.lerp(pk, 0.2) + dors * th_, f.lerp(pk, 0.65) + dors * (th_ + 0.07), pk + dors * 0.04 - d * 0.0, pk + d * 0.13 + dors * 0.05],
               [(0.07, 0.03), (0.10, 0.05), (0.07, 0.045), (0.012, 0.012)], 'body',
               lambda t, th, co: mix(mix(TEALM, BRN_L, 0.4), BRZ, ss(0.4, 1.0, t)), up=dors, k=10, n=10, e=2.4, capk=1.5)
    for s in (1, -1):
        b.side = s
        # horn spikes at the plate rims, glowing spots, moss tufts
        for i, t, lat, ln in ((0, 0.62, 0.50, 0.20), (0, 0.22, 0.56, 0.16), (1, 0.55, 0.42, 0.17), (1, 0.15, 0.40, 0.12)):
            p, dors = plate_pt(i, t, lat)
            dr = (dors + V((-0.25, 0.75, 0.2))).normalized()
            b.blob(p - dr * 0.01, dr * 0.03, 0.06, 0.06, 'body', BRN_L, n=8, k=5)
            b.spine(p, p + dr * ln + V((0, 0, ln * 0.35)), 0.055, 'body', c0=HORN_D, c1=HORN_L, mid=p + dr * ln * 0.55 + V((0, 0, ln * 0.05)))
        for i, t, lat, r in ((0, 0.40, 0.26, 0.04), (1, 0.38, 0.22, 0.045), (0, 0.15, 0.36, 0.026), (1, 0.70, 0.10, 0.024)):
            p, dors = plate_pt(i, t, lat, -0.012)
            b.spot(p, dors + V((0, 0.5, 0)), r, 'body')
        for i, t, lat in ((0, 0.52, 0.34), (1, 0.28, 0.30)) if s < 0 else ((0, 0.30, 0.42), (1, 0.6, 0.26), (0, 0.8, 0.12)):
            p, dors = plate_pt(i, t, lat, -0.02)
            for j, (dx, dy) in enumerate(((0.10, 0.03), (-0.09, 0.05), (0.01, 0.11), (0.03, -0.09), (-0.06, -0.06))):
                tip = p + dors * (0.09 + 0.02 * (j % 2)) + V((dx, dy, 0))
                b.tube([p, p.lerp(tip, 0.5) + dors * 0.015, tip], [(0.028, 0.012), (0.024, 0.01), (0.004, 0.004)], 'body',
                       lambda t_, th, co: mix(mix(MOSS, GREEN_D, 0.3), mix(MOSS, GREEN_L, 0.5), t_), up=dors, k=6, n=6, mat=LEAF, capk=1.5)
            b.blob(p, V((0.05, 0, 0)), 0.05, 0.022, 'body', mix(MOSS, GREEN_D, 0.4), up=dors, n=8, k=5, mat=LEAF)
    b.side = 1

H0, H1 = V((1.08, 0, 0.54)), V((1.56, 0, 0.34))

def build_head(b):
    b.side = 1
    bone('head', H0, H1, 'body')
    hd = (H1 - H0).normalized()
    F = V((-hd.z, 0, hd.x))   # dorsal direction of the head

    def hcol(t, th, co):
        c = mix(mix(BRN, BRN_L, ss(-0.5, 0.4, sin(th))), TEALM, ss(0.5, 1.0, sin(th)) * 0.5)
        return mix(c, BRN, ss(0.8, 1.0, t) * 0.6)
    b.tube([H0 - hd * 0.06, H0.lerp(H1, 0.3), H0.lerp(H1, 0.65), H1],
           [(0.23, 0.17), (0.31, 0.21), (0.27, 0.18), (0.15, 0.095)], 'head', hcol, up=F, k=14, n=18, e=2.7)
    # head shield: a third, small plate with a blunt keel
    b.tube([H0.lerp(H1, 0.62) + F * 0.15, H0.lerp(H1, 0.25) + F * 0.22, H0 - hd * 0.12 + F * 0.24],
           [(0.23, 0.035), (0.31, 0.045), (0.26, 0.035)], 'head', plate, up=F, k=9, n=16, e=2.8, bend=-0.45, capk=1.2)
    b.blob(H1 + F * 0.02, hd * 0.07, 0.11, 0.05, 'head', rim(BRN, BRZ, 0.5), up=F, e=3.0, k=7)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        ec = H0.lerp(H1, 0.66) + F * 0.07 + V((0, 0.225, 0))
        en = (V((0.45, 1, 0)) + F * 0.6).normalized()
        b.spot(ec, en, 0.07, 'head', color=ACID_L, ring=BLACK)
        b.blob(ec - en * 0.03 + F * 0.05 - hd * 0.02, hd * 0.11, 0.05, 0.035, 'head', rim(BRN_L, BRZ, 0.4), up=F + V((0, 0.6, 0)), e=2.6, k=7)
        # mandible: a short stout hook with two teeth
        MB, MT = V((1.51, 0.12, 0.32)), V((1.80, 0.02, 0.15))
        bone('mand' + sfx, MB, MT, 'head', s)
        path = [MB - V((0.06, 0, -0.02)), V((1.64, 0.19, 0.28)), V((1.77, 0.15, 0.20)), MT]
        b.tube(path, [(0.075, 0.055), (0.07, 0.045), (0.05, 0.032), (0.006, 0.006)], 'mand' + sfx,
               lambda t, th, co: mix(mix(BRN, BRN_L, ss(-0.3, 0.8, sin(th))), HORN_D, ss(0.45, 1.0, t)),
               up=(0, -0.1, 1), k=14, n=10, e=1.8, capk=2.5, mat=lambda t, th: HORN if t > 0.5 else CHITIN)
        b.spine(V((1.66, 0.13, 0.26)), V((1.71, 0.03, 0.22)), 0.03, 'mand' + sfx, c0=BRN_L, c1=HORN_L)
        b.blob(MB, (0.04, 0, 0), 0.07, 0.06, 'head', JOINT)
        # palps under the jaw
        b.tube([(1.45, 0.06, 0.28), (1.55, 0.075, 0.18), (1.61, 0.06, 0.13)], [0.028, 0.022, 0.012], 'head', JOINT, n=7, k=7, mat=HORN)
        # antenna: short, beaded, with an orange club
        P = [H0.lerp(H1, 0.80) + F * 0.11 + V((0, 0.15, 0)), V((1.68, 0.34, 0.58)), V((1.92, 0.46, 0.38))]
        names = ['ant%d%s' % (i + 1, sfx) for i in range(2)]
        for i in range(2):
            bone(names[i], P[i], P[i + 1], names[i - 1] if i else 'head', s)
        b.blob(P[0], (0, 0, 0.03), 0.04, 0.04, 'head', JOINT, k=6, n=8)
        for i in range(2):
            beads = 3
            b.tube([P[i], P[i + 1]], [0.027, 0.026] if i == 0 else [0.026, 0.024], names[i],
                   lambda t, th, co, i=i: mix(mix(BRN_L, JOINT, 0.5), L(0.85, 0.42, 0.10), ss(0.45, 0.95, t) if i else 0.0),
                   n=8, k=beads * 6 + 1, mod=lambda t, th: 0.62 + 0.5 * abs(sin(t * pi * beads)) ** 0.6, mat=HORN, S=0.2, capk=1.4)
        b.blob(P[1], (0, 0, 0.02), 0.03, 0.03, names[1], JOINT, k=6, n=8)
    b.side = 1

# ------------------------------------------------------------------ six walking legs
LEGS = {'1': dict(hip=V((0.90, 0.34, 0.44)), ankle=V((1.32, 0.94, 0.06)), L1=0.47, L2=0.62, lift=0.11),
        '2': dict(hip=V((0.52, 0.40, 0.44)), ankle=V((0.50, 1.22, 0.06)), L1=0.53, L2=0.67, lift=0.12),
        '3': dict(hip=V((0.14, 0.40, 0.44)), ankle=V((-0.55, 1.26, 0.06)), L1=0.66, L2=0.80, lift=0.12)}
TARSUS, TOE_DROP = 0.24, asin(0.04 / 0.24)
POLE = V((0, 0.2, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = ('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    sc = {'1': 1.75, '2': 1.85, '3': 2.0}[kind]
    b.tube([(H.x, 0.12, 0.50), H], [0.13, 0.10], 'body', lambda t, th, co: mix(BRN, JOINT, t), up=(1, 0, 0), k=5)
    b.blob(H, (K - H).normalized() * 0.08, 0.085, 0.085, fe, JOINT, up=nrm)

    def fcol(t, th, co):
        c = mix(BRN, mix(BRN_L, TEALM, 0.55), ss(-0.2, 1.0, (co - H.lerp(K, t)).normalized().z))
        return mix(c, JOINT, max(ss(0.08, 0.0, t), ss(0.88, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.35, (0.074 * sc, 0.07 * sc)), (0.85, (0.058 * sc, 0.055 * sc)),
                 (1, (0.064 * sc, 0.06 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.6)
    b.blob(K, (K - H).normalized() * 0.05, 0.058 * sc, 0.058 * sc, ti, JOINT, up=nrm)
    tk = [(0, (0.055 * sc,) * 2), (0.22, (0.066 * sc,) * 2), (0.66, (0.05 * sc,) * 2), (0.76, (0.036 * sc,) * 2),
          (0.93, (0.032 * sc,) * 2), (1, (0.042 * sc,) * 2)]
    b.seg(K, A, tk, 20, ti, lambda t, th, co: mix(mix(mix(BRN_L, TEALM, 0.6 * ss(0.5, 0.1, t)), BRN, 0.5 * t), JOINT,
                                                  max(ss(0.66, 0.76, t) * 0.7, ss(0.9, 1.0, t))),
          up=nrm, n=10, e=2.4)
    td = (A - K).normalized()
    back = nrm.cross(td)
    # thorns down the tibia
    for t, d_, ln in ((0.25, -back, 0.10), (0.48, -back, 0.085), (0.68, -back, 0.09), (0.68, back * 0.3 + nrm, 0.08), (0.68, back * 0.3 - nrm, 0.08)):
        d_ = d_.normalized()
        p = K.lerp(A, t) + d_ * keyed(tk, t)[0] * 0.85
        b.spine(p, p + d_ * ln + td * 0.07, 0.026, ti, c0=BRN_L, c1=HORN_L)
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.36, 0.044), (0.32, 0.66, 0.04), (0.62, 1.0, 0.036)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.6, r], ta, lambda t, th, co: mix(mix(BRN, JOINT, 0.5), JOINT, t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.13), (-1, 0.13), (0, 0.10)):
        b.spine(T - d * 0.02, T + d * ln - Z * 0.02 + sd * sg * 0.075, 0.024, ta, c0=JOINT, c1=HORN_L,
                mid=T + d * ln * 0.45 + Z * 0.045 + sd * sg * 0.04)

def build(b):
    build_thorax(b)
    build_abdomen(b)
    build_head(b)
    for s in (1, -1):
        for kind in '123':
            build_leg(b, s, kind)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
EARTH = (7, 8, 9)
MOUND_C, MOUND_R, MOUND_H = V((0.05, 0, 0)), (1.70, 1.60), 0.58
CLODS = ['clod1', 'clod2', 'clod3']

def heap(b, name, c, rx, ry, h, mats, seed=1, lumps=9, k=1.0):
    """A rough heap of loose earth on its own bone `name` (head 0.04 below the ground point c): a jagged dome of
    radii rx (along X), ry and height h, in patches of the three earth colours, with
    half-sunk clumps on it. World units; k rescales for a Builder that scales its vertices. mats = material
    indices (earth, light, dark). 162 + 17 per clump vertices."""
    import random
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    prof = [(0.0, 1.00), (0.12, 0.95), (0.30, 0.86), (0.50, 0.74), (0.68, 0.58), (0.83, 0.40), (0.94, 0.22), (1.0, 0.07)]
    ph = [rng.uniform(0, 6.28) for _ in range(4)]

    def noise(t, th, q):
        x = sin(th * 12.9898 + t * 78.233 + q + ph[3]) * 43758.5453
        return x - int(x) if x >= 0 else x - int(x) + 1

    def lump(t, th):   # broad lobes plus a jag at every vertex
        return 1 + (0.08 * sin(2 * th + ph[0]) + 0.08 * sin(3 * th + ph[1] + 4 * t) + 0.07 * sin(5 * th + ph[2] - 7 * t)
                    + 0.22 * (noise(t, th, 0.0) - 0.5) * (0.35 + t))

    def patch(t, th):
        x = noise(round(t * 9) / 9, round(th * 3.2) / 3.2, 1.7)
        return mats[1] if x > 0.88 else mats[2] if x < 0.06 else mats[0]
    b.tube([(c + V((0, 0, -0.03 + (h + 0.03) * t))) * k for t, _ in prof], [(ry * r * k, rx * r * k) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=20, up=(1, 0, 0), mat=patch, mod=lump, capk=0.03)

    def height(r):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h
    for i in range(lumps):
        a = 2 * pi * (i * 0.382 + rng.uniform(-0.06, 0.06))
        r = (0.35, 0.62, 0.85, 1.0)[i % 4] + rng.uniform(-0.07, 0.07)
        s = rng.uniform(0.08, 0.15) * (rx + ry) / 2.4 * (0.75 if r > 0.9 else 1.0)
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(min(r, 1.0)) + s * 0.2))
        ax = V((cos(a + rng.uniform(0.5, 2.5)), sin(a + 1.0), rng.uniform(-0.4, 0.4))).normalized()
        b.blob(p * k, ax * s * 1.25 * k, s * k, s * 0.7 * k, name, (0.4, 0.3, 0.2), n=5, k=3, mat=mats[2 if i % 3 == 2 else 1], e=2.8)

def build_burrow(b):
    """The heap the beetle lies in and three clods it throws up, on bones of their own (hidden outside the mode)."""
    with extras(b):
        heap(b, 'mound', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=7)
        clods(b, CLODS, MOUND_C, 1.35, 0.10, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES, BURST = 12, 24, 12
STRIDE, DUTY = 0.30, 0.55
# alternating tripods: front and hind of one side step with the middle leg of the other
PHASE = {('1', 1): 0.0, ('2', -1): 0.04, ('3', 1): 0.08, ('1', -1): 0.5, ('2', 1): 0.54, ('3', -1): 0.58}

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s))
    return out

def walk(f):
    """A fast scuttle on alternating tripods; the sac lags behind the body and squashes on every step."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = radians(2.0) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(1.6) * sin(w + 0.5)) @ Ry(radians(0.8) * sin(2 * w)),
                 (0, 0.010 * sin(w), 0.016 * cos(2 * w + 0.6))),
        'sac': (Rz(-radians(1.5) * sin(w - 0.9)) @ Rx(-radians(4.0) * sin(w - 0.5)) @ Ry(radians(3.0) * sin(2 * w - 1.2)),),
        'head': (Rz(-1.2 * yaw) @ Ry(radians(2.5) * sin(2 * w - 1.2)),),
    }
    scales = {'sac': 1 + 0.045 * sin(2 * w - 2.0)}
    for i in range(NLOBE):
        scales['lobe%d' % i] = 1 + 0.07 * sin(2 * w - 2.6 - i * 2.1)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        for i, (amp, lag) in enumerate(((7, 1.0), (11, 1.9))):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(radians(amp) * sin(w - lag + o)) @ Rz(s * radians(amp * 0.6) * sin(w - lag + o + 1.2)),)
        fk['mand' + sfx] = (Rz(s * radians(4.0) * (0.5 + 0.5 * sin(2 * w))),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), scales

def _c(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def swell(f):
    """Uniform size of the sac bones in the attack: trembling growth, the burst at BURST, a collapsed skin that
    fills again to the rest size by the last frame."""
    grow = _c([(5, 0.10, 's'), (10, 0.34, 's'), (BURST, 0.52, 'i'), (BURST + 1.5, -0.42, 'i'), (BURST + 5, -0.30, 's'), (BURST + 9, -0.06, 's')], f)
    grow += 0.03 * sin(f * 2.6) * ss(2, 9, f) * ss(BURST + 0.5, BURST - 0.5, f)
    out = {'sac': 1 + grow}
    for i in range(NLOBE):
        pulse = 0.16 * ss(3, BURST, f) * ss(BURST + 1.0, BURST, f) * (0.6 + 0.4 * sin(f * 2.2 + i * 1.9))
        out['lobe%d' % i] = 1 + pulse - 0.15 * ss(BURST, BURST + 1.5, f) * ss(ATTACK_FRAMES, BURST + 4, f)
    return out

def attack(f):
    """Volatile Burst: the beetle rears on its hind and middle legs with the front pair in the air (frames 0-7), the
    sac swells and trembles, bursts at frame 12, the emptied skin sags as the body drops, and everything is back
    in the rest pose at 24."""
    d = radians
    c = lambda keys, lag=0.0: _c(keys, f, lag)
    pitch = c([(7, -13, 's'), (BURST, -16, 's'), (BURST + 2.5, 4, 'i'), (BURST + 7, -1, 's')])
    fk = {
        'body': (Ry(d(pitch)) @ Rz(d(1.2 * sin(f * 2.6) * ss(3, 9, f) * ss(BURST + 1, BURST, f))),
                 (c([(7, -0.05, 's'), (BURST, -0.06, 's'), (BURST + 2.5, 0.03, 'i')]), 0,
                  c([(7, 0.03, 's'), (BURST, 0.05, 's'), (BURST + 2.5, -0.07, 'i'), (BURST + 7, 0.01, 's')]))),
        'sac': (Ry(d(c([(7, 5, 's'), (BURST, -4, 's'), (BURST + 3, 8, 'o'), (BURST + 7, -3, 's')]))),),
        'head': (Ry(d(c([(7, -16, 's'), (BURST, -22, 's'), (BURST + 3, 8, 'i'), (BURST + 7, 0, 's')]))),),
    }
    # the sac grows taller than wide before it goes, and is flat and wide just after
    scales = {'sac': 1 + c([(10, 0.08, 's'), (BURST, 0.18, 'i'), (BURST + 1.5, -0.30, 'i'), (BURST + 5, -0.16, 's')])}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i, amp in enumerate((16, 24)):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(c([(7, -amp, 's'), (BURST, -amp * 0.6, 's'), (BURST + 2, amp * 1.4, 'i'), (BURST + 6, -amp * 0.4, 's')], 1.0 + i))),)
        fk['mand' + sfx] = (Rz(s * d(c([(6, 30, 's'), (BURST, 38, 's'), (BURST + 2, -6, 'i'), (BURST + 5, 0, 's')]))),)
    lift = c([(3, 0, 's'), (8, 1, 's'), (BURST, 1, 's'), (BURST + 2.5, 0, 'i')])

    def foot(lg):
        if lg['bones'][0].startswith('l1'):   # front pair paws the air
            wv = sin(f * 1.7 + (0 if lg['s'] > 0 else 2.0))
            return V((0.10 * lift, lg['s'] * 0.06 * lift, (0.50 + 0.06 * wv) * lift)), 0.7 * lift
        return V((0, 0, 0)), 0.0
    return fk, foot, scales

# The kit's bone scales only stretch (volume-preserving); the sac has to grow, so the uniform factor from
# UNIFORM[clip](f) is keyed on top of the kit's stretch after each clip is baked.
UNIFORM = {'Attack': swell}
_kit_bake = Rig.bake

def bake_with_swell(self, name, nframes, pose, loop=False, travel=0.0):
    _kit_bake(self, name, nframes, pose, loop=loop, travel=travel)
    fn = UNIFORM.get(name)
    if not fn:
        return
    arm = self.arm
    arm.animation_data.action = CLIPS[name]['action']
    for f in range(nframes + 1):
        stretch = pose(f)[2]
        for n, u in fn(f).items():
            k = stretch.get(n, 1.0)
            pb = arm.pose.bones[n]
            pb.scale = (u / sqrt(k), u * k, u / sqrt(k))
            pb.keyframe_insert('scale', frame=f + 1)
    for pb in arm.pose.bones:
        pb.scale = (1, 1, 1)

Rig.bake = bake_with_swell

# ------------------------------------------------------------------ strike effect
FXC = V((S.x - 0.12, 0, 1.45))     # middle of the swollen sac at the burst (the body is reared back)
FX0 = BURST + 1                    # scene frame of the burst

def ray(d, ln, turn, wid=5.0):
    """One ray of the burst: a narrow wedge from the sac, swept through a few degrees while it shoots outward."""
    d = V(d).normalized()
    p = d.cross(V((0.31, 0.2, 0.93))).normalized()
    p = (p * cos(turn) + d.cross(p) * sin(turn)).normalized()

    def seg(frame):
        u = (frame - (FX0 - 0.5)) / 3.0
        a = radians(wid) * (2 * u - 1)
        r = 0.75 + ln * (1 - (1 - max(0.0, min(u, 1.0))) ** 2.2)
        dr = d * cos(a) + p * sin(a)
        return FXC + dr * r * 0.30, FXC + dr * r
    return seg

def trails():
    rng = random.Random(11)
    out = []
    dirs = [sdir(az + rng.uniform(-10, 10), el) for el, azs in ((6, range(0, 360, 36)), (32, range(18, 360, 45)), (58, range(0, 360, 72)), (82, range(40, 360, 180)))
            for az in azs]
    for i, dr in enumerate(dirs):
        out.append(dict(seg=ray(dr, rng.uniform(1.0, 1.55), rng.uniform(0, pi)), window=(FX0 - 0.5, FX0 + 2.5), reach=1.0,
                        fade=rng.uniform(3.5, 5.5), sparks=0.055, spark_size=rng.uniform(1.5, 2.6)))
    for i in range(5):   # the flash itself: short, wide fans close to the sac
        out.append(dict(seg=ray(sdir(72 * i + 20, 35), 0.45, 0.6 * i, wid=30.0), window=(FX0 - 0.5, FX0 + 2.5), reach=1.0, fade=3.0, sparks=0))
    return out

def green_bloom(path):
    """The kit's bloom, limited to the saturated green of the burst, glow spots and drips: the stock one (and a plain
    green-dominant test) also blooms the emissive yellow-green sac and washes it out to white."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    # measured on unbloomed frames: the burst has r/g <= 0.68 and b/g <= 0.40, the painted sac r/g around 0.82
    bright = bright * (a[:, :, 0:1] < a[:, :, 1:2] * 0.70) * (a[:, :, 2:3] < a[:, :, 1:2] * 0.45)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = green_bloom

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def sac_scales(scales, w, amp=1.0):
    """The sac breathes and its cells pulse one after the other; zero at w = 0 and at every whole cycle."""
    scales['sac'] = 1 + 0.035 * amp * sin(w)
    for i in range(NLOBE):
        scales['lobe%d' % i] = 1 + 0.07 * amp * osc(2 * w, i * 2.1)

def idle(f):
    """Loop that starts and ends exactly in the rest pose: the sac breathes and its cells pulse, the body rises
    and sinks under it, the antennae feel around and the mandibles click twice."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    click = curve([(0, 0, 's'), (14, 0, 's'), (17, 1, 's'), (20, 0.1, 's'), (23, 1, 's'), (27, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {'body': (Ry(d(0.7) * sin(w)), (0, 0, 0.014 * sin(w))),
          'sac': (Rx(d(1.5) * osc(w, 0.7)) @ Ry(d(1.5) * osc(w, 1.3)),),
          'head': (Ry(d(2.0) * osc(w, 0.6)) @ Rz(d(3.0) * sin(w)),)}
    scales = {}
    sac_scales(scales, w)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.4
        for i, (amp, lag) in enumerate(((6, 0.5), (10, 1.2))):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d(amp) * osc(2 * w, lag + o)) @ Rz(s * d(amp * 0.6) * osc(w, lag + o)),)
        fk['mand' + sfx] = (Rz(s * d(14.0) * click),)
    return fk, planted, scales

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the beetle lies SINK lower, nose down and a little forward, so
# that legs, head and thorax are under the ground or the heap and the acid sac stands out of the heap as a dome.
SINK, NOSE, AHEAD = 0.80, 8.0, 0.25
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24
CLOD_FROM = [MOUND_C + V((1.0 * cos(a), 0.95 * sin(a), 0.25)) for a in (0.5, 2.5, 4.6)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, roll=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs dig with
    phase w; lift, yaw, pitch and roll (degrees) move the body on top."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (AHEAD * u, 0, lift - SINK * u)),
          'sac': (Rx(-d(0.8 * roll)) @ Ry(-d(NOSE * 0.6 * u)),),
          'head': (Ry(d(10.0 * u)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        for i in range(2):
            fk['ant%d%s' % (i + 1, sfx)] = (Ry(d((10, 16)[i] * (u + 0.6 * churn * sin(w + o + i)))),)
        fk['mand' + sfx] = (Rz(s * d(10.0 * churn * (0.5 + 0.5 * sin(w + o)))),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        drop = SINK + 0.13 * (lg['H0'].x + 0.85)      # the front hips sink deeper: the body lies nose down
        off = V((AHEAD * u, 0, -drop * u)) + churn * V((0.09 * sin(ph), 0, 0.08 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow)."""
    fk['mound'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['mound'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['mound'] = (r, max(0.02, grow if height is None else height), r)

def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])


def no_clods(fk, scales, f):
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])

def burrowed_enter(f):
    """From the rest pose: the beetle braces, digs with all six legs and wriggles from side to side as it sinks,
    the sac wobbling, while the heap grows around it and three clods fly up; it ends in the mode pose."""
    u = curve([(4, 0, 's'), (28, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (22, 1, 's'), (31, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift=curve([(0, 0, 's'), (4, 0.05, 's'), (12, 0, 's')], f),
                                yaw=4.0 * churn * sin(2 * pi * f / 6), roll=3.0 * churn * sin(2 * pi * f / 6 + 1.2))
    sac_scales(scales, 2 * pi * f / 12, amp=1.3 * churn)
    earth(fk, scales, curve([(3, 0, 's'), (26, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 6 + 5.5 * i, 9, CLOD_FROM[i], apex=0.8 + 0.12 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the mode pose: the sac breathes in the heap and its cells pulse one after the other."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.015 * sin(w), roll=0.8 * osc(w, 0.9))
    sac_scales(scales, w, amp=1.2)
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    no_clods(fk, scales, f)
    return fk, foot, scales

def burrowed_attack(f):
    """Volatile Burst from the heap, from and to the mode pose: the buried beetle pushes up, the sac swells and
    trembles (as in Attack), bursts at frame 12 and sags, and the body settles back; two clods jump at the burst."""
    c = lambda keys: curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)
    shake = ss(3, 9, f) * ss(BURST + 1, BURST, f)
    fk, foot, scales = burrowed(1.0, lift=c([(7, 0.10, 's'), (BURST, 0.14, 's'), (BURST + 2.5, -0.05, 'i'), (BURST + 7, 0.01, 's')]),
                                yaw=1.5 * sin(f * 2.6) * shake, pitch=c([(7, -4, 's'), (BURST, -5, 's'), (BURST + 2.5, 2, 'i'), (BURST + 7, 0, 's')]))
    scales['sac'] = 1 + c([(10, 0.08, 's'), (BURST, 0.18, 'i'), (BURST + 1.5, -0.30, 'i'), (BURST + 5, -0.16, 's')])
    earth(fk, scales, 1.0 + c([(BURST, 0.03, 's'), (BURST + 3, 0.05, 'o')]), 1.0 + c([(7, 0.12, 's'), (BURST, 0.18, 's'), (BURST + 2.5, -0.06, 'i'), (BURST + 7, 0.02, 's')]))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, BURST + 0.5 * i if i < 2 else -99, 8, CLOD_FROM[i], apex=0.6)
    return fk, foot, scales

UNIFORM['BurrowedAttack'] = swell      # the same swelling and collapse of the sac as in Attack

def burrowed_leave(f):
    """From the mode pose: the heap heaves and bursts, the beetle pushes itself up with churning legs, shakes the
    earth off its sac as the soil spreads flat and vanishes, and settles into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (22, 0, 's')], f)
    shake = curve([(8, 0, 's'), (13, 1, 's'), (19, 1, 's'), (26, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift=curve([(0, 0, 's'), (3, 0.06, 's'), (18, 0.07, 's'), (24, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                yaw=4.0 * shake * sin(2 * pi * f / 4), roll=3.5 * shake * sin(2 * pi * f / 4 + 1.0))
    sac_scales(scales, 2 * pi * f / 10, amp=1.3 * max(churn, shake))
    g = curve([(0, 1, 's'), (3, 1.05, 's'), (17, 1.12, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 2.0 * i, 9, CLOD_FROM[i], apex=0.95 - 0.12 * (i % 2))
    return fk, foot, scales

BURST_OFF = V((0.37, 0, -0.88))       # from the burst centre of Attack (reared up) to that of the buried sac

def buried(seg):
    return lambda frame: tuple(p + BURST_OFF for p in seg(frame))

FX = dict(clip='Attack', color=(0.10, 1.0, 0.03), trails=trails())
BFX = dict(clip='BurrowedAttack', color=(0.10, 1.0, 0.03), trails=[dict(t, seg=buried(t['seg'])) for t in trails()])

UNIT = dict(
    slug='volatile_tick',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/volatile_tick_idle.png',
    describe='a squat six-legged armoured beetle carrying a huge swollen translucent glowing acid-green sac of bubbles on its back',
    paint_style='dark bronze-brown and teal-green iridescent chitin plates with horn spikes and moss tufts, brown jointed legs, a huge translucent glowing acid-green bubbly sac with paler cell membranes and drips, glowing green eyes and spots.',
    build=build,
    materials=MATS + EARTH_MATS,
    frame=((0.225, 0, 0.93), 3.43),   # the bounds before the heap was added, so every picture keeps its framing
    limb_bones=('l1', 'l2', 'l3'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[FX, BFX],
)
run(UNIT, __file__)
