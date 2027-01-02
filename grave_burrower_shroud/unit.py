"""Grave Wyrm Shroud (crimson coven morph stage): a gargoyle fiend lengthening into a wyrm, reared in an S and
bound in burial bandages, chains, spiked collars, red belts and bones. Immobile: clips are Idle (loop) and
Hatch (the bandages of the reared part split along both flanks and peel away from the Grave Burrower inside: a
bone wyrm of dark plates, pale spines and a horned skull, kept shrunk inside the wraps until they burst).
Run: ../kit/unit.sh grave_burrower_shroud nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from math import exp, atan2, floor
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import inside
from inside import noise, sm, lerp, flat, veins

MATS = [
    dict(name='Cloth', rough=0.9, coat=0.0),
    dict(name='WyrmPlate', rough=0.42, coat=0.3, metallic=0.4, emit=0.08, paint=False),
    dict(name='Glow', color=L(0.85, 0.10, 0.06), emit=1.1, rough=0.4),
    dict(name='Leather', rough=0.6, coat=0.1),
    dict(name='Bone', rough=0.4, coat=0.3),
    dict(name='Metal', rough=0.38, coat=0.3, metallic=0.5),
    # the wyrm and the wraps' lining: no paint view sees them, their atlas texels are written by texels() below
    dict(name='WyrmPlateDark', rough=0.45, coat=0.3, metallic=0.3, emit=0.08, paint=False),
    dict(name='WyrmBone', rough=0.55, coat=0.15, emit=0.08, paint=False),
    dict(name='WyrmIvory', rough=0.55, coat=0.15, emit=0.08, paint=False),
    dict(name='WyrmBoneDark', rough=0.55, coat=0.15, emit=0.08, paint=False),
    dict(name='DarkRed', rough=0.7, coat=0.1, emit=0.08, paint=False),
    dict(name='ClothInner', rough=0.95, coat=0.0, emit=0.08, paint=False),
]
CLOTH, WPLATE, GLOWM, LEATHER, BONEM, METAL, WPLATED, WBONE, WIVORY, WBONED, DARKRED, CLOTHIN = range(12)

C_LIGHT, C_SHADE, C_DARK = L(0.68, 0.61, 0.47), L(0.48, 0.42, 0.32), L(0.17, 0.13, 0.11)
C_MID = L(0.43, 0.37, 0.28)
C_WARM, C_STAIN = L(0.60, 0.51, 0.37), L(0.70, 0.20, 0.13)
RED, RED_D = L(0.62, 0.17, 0.15), L(0.40, 0.09, 0.09)
STEEL, STEEL_L, STEEL_D = L(0.31, 0.32, 0.36), L(0.62, 0.64, 0.70), L(0.19, 0.20, 0.23)
IVORY, IVORY_D = L(0.97, 0.91, 0.72), L(0.74, 0.62, 0.42)

# ------------------------------------------------------------------ the body's centre line
# (x, y, z, radius): tail tip front right, a loop on the ground (right, behind, left, front), then the reared
# column leaning left, the arch to the right and the head hanging down. q = index into this list.
CTRL = [
    (1.05, -0.85, 0.06, 0.03), (1.38, -0.40, 0.15, 0.13), (1.34, 0.25, 0.25, 0.23), (0.85, 0.76, 0.32, 0.30),
    (0.05, 0.95, 0.37, 0.35), (-0.78, 0.66, 0.40, 0.38), (-1.18, -0.05, 0.42, 0.40), (-0.90, -0.76, 0.43, 0.41),
    (-0.15, -0.98, 0.45, 0.42), (0.40, -0.56, 0.66, 0.42), (0.38, -0.16, 1.05, 0.41), (0.10, -0.02, 1.50, 0.40),
    (-0.16, 0.00, 1.98, 0.39), (-0.04, -0.05, 2.44, 0.37), (0.42, -0.15, 2.70, 0.36), (0.95, -0.25, 2.52, 0.36),
    (1.36, -0.33, 2.32, 0.39), (1.68, -0.38, 2.08, 0.34), (1.79, -0.40, 1.99, 0.12),
]
SUB, QMAX = 10, len(CTRL) - 1
Q_SPLIT, Q_BODY, Q_NECK, Q_HEAD = 8.6, 9.0, 12.5, 15.3   # where the wraps split; the pivots of body, neck, head
CAMV = V(GAME_VIEW).normalized()
DV = V((0.26, 0.97, 0.0)).normalized()                  # the wraps split into a far (+DV) and a near half
AZ_F = atan2(DV.y, DV.x)

def _table():
    d = cr([V(c) for c in CTRL], QMAX * SUB + 1)
    P, R = [V(p[:3]) for p in d], [max(p[3], 0.012) for p in d]
    T = [(P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized() for i in range(len(P))]
    N, n = [], V((0, 0, 1))
    for t in T:   # parallel transport, so the frame never flips
        n = (n - t * n.dot(t)).normalized()
        N.append(n)
    A = [0.0]
    for p0, p1 in zip(P, P[1:]):
        A.append(A[-1] + (p1 - p0).length)
    S0, prev = [], 0.0
    for t, n in zip(T, N):   # seam angle: where the surface normal is perpendicular to DV, unwrapped
        bn = t.cross(n)
        a = atan2(-n.dot(DV), bn.dot(DV))
        a += 2 * pi * round((prev - a) / (2 * pi))
        S0.append(a)
        prev = a
    return P, R, T, N, A, S0
TP, TR, TT, TN, TA, TS = _table()

def _at(tab, q):
    x = max(0.0, min(QMAX, q)) * SUB
    i = min(int(x), len(tab) - 2)
    return tab[i] + (tab[i + 1] - tab[i]) * (x - i)

def C(q):
    """Centre, tangent, normal, binormal and radius at q."""
    t, n = _at(TT, q).normalized(), _at(TN, q)
    n = (n - t * n.dot(t)).normalized()
    return _at(TP, q), t, n, t.cross(n), _at(TR, q)

def arc(q):
    return _at(TA, q)

def th0(q):
    return _at(TS, q)

def th_of(q, v):
    """Ring angle at q whose surface normal points most toward v."""
    _, _, n, bn, _ = C(q)
    return atan2(bn.dot(V(v)), n.dot(V(v)))

def nrm(q, th):
    _, _, n, bn, _ = C(q)
    return n * cos(th) + bn * sin(th)

def side_of(q, th):
    return 1 if sin(th - th0(q)) > 0 else -1

PITCH = 0.42   # width of one bandage turn

def band_phase(q, th):
    ph = arc(q) / PITCH + 3 * th / (2 * pi)
    return ph - floor(ph), floor(ph)

def SP(q, th, off=0.0):
    """Point on the bandages at q and ring angle th, pushed `off` outward."""
    p, t, n, bn, r = C(q)
    f, _ = band_phase(q, th)
    R = r * (1 + 0.06 * (0.5 - f) + 0.015 * sin(5 * th + 3 * arc(q))) + off
    return p + (n * cos(th) + bn * sin(th)) * R

def gaps(q):
    """Half-widths (radians) of the open tears along the two seams: seam 1 faces the camera on the column,
    seam 2 (opposite) on the arch and the head."""
    rag = 0.45 + 0.55 * sin(q * 5.3) ** 2
    g1 = 0.015 + 0.24 * ss(9.5, 10.1, q) * ss(12.5, 11.9, q) * rag
    g2 = 0.015 + 0.22 * ss(13.3, 13.9, q) * ss(16.9, 16.2, q) * rag
    return g1, g2

def W(q, side):
    """Skin weights of the wraps and everything tied onto them."""
    a, n, tl = ss(8.6, 9.4, q), ss(12.0, 13.0, q), ss(3.2, 1.8, q)
    s = 'F' if side > 0 else 'N'
    return [('tail', tl), ('coil', (1 - a) * (1 - tl)), ('shBody' + s, a * (1 - n)), ('shNeck' + s, a * n)]

def rigid(q, th):
    w = W(q, side_of(q, th))
    return lambda t, co: w

def patch(b, P, nu, nv, color, bone, mat, ring=False, size=(1.0, 1.0)):
    """A grid surface P(u, v) -> point, u and v in 0..1; ring=True closes it in u. mat: index or fn(u, v)."""
    b.charts.append([size[0], size[1], []])
    mf = mat if callable(mat) else (lambda u, v: mat)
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
                   mf((i + 0.5) / nu, (j + 0.5) / nv), [(u * size[0], v * size[1]) for u, v in uv])

def cone(b, base, tip, r, w, c0, c1, mat, n=5, bulge=None):
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.5) if bulge is None else V(bulge)
    b.tube([base, mid, tip], [r, r * 0.62, r * 0.08], w, lambda t, th, co: mix(c0, c1, t), n=n, capk=1.5, mat=mat)

# ------------------------------------------------------------------ bandages
# glowing slits: (q, angle from the side facing the camera, length, slant)
TEARS = [(1.5 + 0.63 * i + 0.2 * sin(i * 1.7), 0.95 * sin(i * 2.4 + 0.5), 0.07 + 0.03 * sin(i * 3.1), 0.9 * sin(i * 1.3))
         for i in range(24)]
TEAR_P = []

def cloth(q, th, co, edge=1.0):
    """Bandage colour: each turn light on its upper edge and shaded where the next overlaps it, darker
    underneath, blood-stained beside the open seams and the glowing slits."""
    f, n = band_phase(q, th)
    c = mix(C_LIGHT, C_MID, (n % 2) + 0.2 * f)
    c = mix(c, C_WARM, 0.15 + 0.15 * sin(3 * n + 1))
    c = mix(c, C_DARK, 0.9 * ss(0.62, 0.85, f))
    c = mix(c, C_DARK, 0.4 * ss(-0.15, -0.9, nrm(q, th).z))
    c = mix(c, C_STAIN, 0.8 * ss(0.14, 0.0, edge))
    d = min((V(co) - p).length for p in TEAR_P)
    return mix(c, C_STAIN, 0.85 * ss(0.15, 0.04, d))

def inner(q, th, u):
    """Inside of the wraps: dark stained cloth with patches of dried blood, and blood-soaked where it shows in an
    open tear (constant materials, no paint). u: 0..1 across the half, seam to seam."""
    g1, g2 = gaps(q)
    if max(g1, g2) > 0.06 and abs(u - 0.5) > 0.4:
        return DARKRED
    return DARKRED if sin(q * 5.3 + 0.7) * sin(2 * th + 1.9 * q) > 0.6 else CLOTHIN

def build_wraps(b):
    for q, dth, ln, sl in TEARS:
        TEAR_P.append(SP(q, th_of(q, CAMV) + dth))
    patch(b, lambda u, v: SP(v * Q_SPLIT, 2 * pi * u), 14, 84, lambda u, v, co: cloth(v * Q_SPLIT, 2 * pi * u, co),
          lambda t, co: W(t * Q_SPLIT, 1), CLOTH, ring=True, size=(1.8, 5.6))
    p0, t0 = C(0.0)[0], C(0.0)[1]
    b.tube([p0 + t0 * 0.02, p0 - t0 * 0.07], [0.026, 0.004], 'tail', C_SHADE, n=6, mat=CLOTH)

    def qv(v):
        return Q_SPLIT + (QMAX - Q_SPLIT) * v
    for s in (1, -1):
        def th(u, q, s=s):
            g1, g2 = gaps(q)
            return th0(q) + (g1 if s > 0 else pi + g2) + u * (pi - g1 - g2)

        def col(u, v, co, s=s):
            q = qv(v)
            g1, g2 = gaps(q)
            ga, gb = (g1, g2) if s > 0 else (g2, g1)
            e = min(u * pi * 0.3 + (0.3 - ga), (1 - u) * pi * 0.3 + (0.3 - gb))
            return cloth(q, th(u, q), co, e)
        w = (lambda t, co, s=s: W(qv(t), s))
        patch(b, lambda u, v: SP(qv(v), th(u, qv(v))), 9, 76, col, w, CLOTH, size=(0.9, 4.4))
        # the lining reaches to the middle of each seam, so an open tear shows stained cloth, not the hollow inside
        thi = lambda u, q, s=s: th0(q) + (0 if s > 0 else pi) + u * pi
        patch(b, lambda u, v: SP(qv(v), thi(u, qv(v)), -0.022), 10, 48, lambda u, v, co: C_DARK, w,
              lambda u, v: inner(qv(v), thi(u, qv(v)), u), size=(0.45, 2.2))
    for (q, dth, ln, sl), c in zip(TEARS, TEAR_P):
        th = th_of(q, CAMV) + dth
        n, t = nrm(q, th), C(q)[1]
        d = (t * cos(sl) + t.cross(n) * sin(sl)).normalized()
        b.blob(c + n * 0.004, d * ln * 1.5, 0.026, 0.012, rigid(q, th), L(1.0, 0.25, 0.12), up=n, n=4, k=3, mat=GLOWM)
    # frayed ends hanging from the muzzle and from the torn seams
    for q, v, ln, wd in ((17.25, (1, 0.2, 0), 0.34, 0.05), (17.35, (0.2, -1, 0), 0.42, 0.045), (17.1, (-1, -0.3, 0), 0.28, 0.04),
                         (11.6, (1, -0.4, 0), 0.30, 0.05), (9.9, (-0.6, -1, 0), 0.26, 0.045), (14.2, (0, -1, -0.6), 0.24, 0.04)):
        th = th_of(q, v)
        p, n = SP(q, th), nrm(q, th)
        b.tube([p, p + n * 0.035 - Z * ln * 0.5, p + n * 0.02 - Z * ln], [(wd * 1.5, 0.006), (wd * 1.3, 0.006), (wd * 0.6, 0.004)],
               rigid(q, th), lambda t, th_, co: mix(C_MID, C_DARK, 0.2 + 0.6 * t), up=n, n=6, k=5, capk=2.0, mat=CLOTH)

# ------------------------------------------------------------------ the wyrm inside
# A simplified Grave Burrower (proportions and colours from ../grave_burrower/unit.py): shingled dark plates over a
# bone belly, pale spines along the back and both flanks, a horned skull with glowing eyes and a toothed jaw.
# It takes no paint (constant-colour materials) and its charts stay out of the atlas (see build). It is modelled
# at full size and then shrunk onto its bones (shrink), so the rest pose hides it; Hatch scales the bones back up.
QW0, QW1, NWB = 8.3, 15.4, 10
WB = ['w%d' % i for i in range(NWB)]
S_HID, S_HEAD = 0.56, 0.42        # size of the body and of the skull in the rest pose, hidden in the wraps
C_PLATE, C_PLATE_D, C_BONE, C_IVORY, C_BONE_D = L(0.25, 0.23, 0.24), L(0.11, 0.10, 0.10), L(0.76, 0.66, 0.44), L(0.88, 0.80, 0.58), L(0.46, 0.36, 0.22)
C_BLOOD = L(0.26, 0.06, 0.06)

def dorsal(q):
    return nrm(q, th0(q) + pi)

def wq(i):
    """Where wyrm bone i sits on the centre line."""
    return QW0 + (i + 0.5) * (QW1 - QW0) / NWB

def WQ(q):
    """Skin weights of the wyrm's body: the two nearest wyrm bones, so scaling them shrinks it onto its centre line."""
    x = max(0.0, min(NWB - 1.0, (q - QW0) / (QW1 - QW0) * NWB - 0.5))
    i = min(int(x), NWB - 2)
    return [(WB[i], 1 - (x - i)), (WB[i + 1], x - i)]

def q_of(s):
    """Inverse of arc()."""
    i = max(1, min(len(TA) - 1, next((k for k, a in enumerate(TA) if a >= s), len(TA) - 1)))
    return (i - 1 + (s - TA[i - 1]) / (TA[i] - TA[i - 1])) / SUB

# the skull's frame: origin at the head pivot, HA along the snout, HU up (dorsal), HL to the side
HO = C(Q_HEAD)[0]
HA = (C(17.6)[0] - HO).normalized()
HU = (dorsal(16.3) - HA * dorsal(16.3).dot(HA)).normalized()
HL = HU.cross(HA)
SKULL = [(0, (0.22, 0.195)), (0.2, (0.33, 0.265)), (0.45, (0.31, 0.24)), (0.68, (0.23, 0.18)), (0.9, (0.195, 0.16)), (1, (0.135, 0.11))]
JAW0 = radians(6)                 # the jaw's opening in the rest pose
JD, JF = HA * cos(JAW0) - HU * sin(JAW0), HU * cos(JAW0) + HA * sin(JAW0)

def sk(t, y=0.0, z=0.0):
    """Point of the skull: t along its axis (0 back, 1 snout tip), y to the side, z above the axis."""
    return HO + HA * (-0.08 + 1.18 * t) + HL * y + HU * (0.05 + z)
JH = sk(0.2, 0, -0.27)            # jaw hinge

def build_wyrm_body(b):
    a0, a1 = arc(QW0), arc(QW1)
    m = round((a1 - a0) / 0.24)

    def pm(t, th):
        sn = sin(th)
        if sn > 0.2:
            return WPLATE if t < 0.67 else WPLATED
        if sn > -0.5:
            return WPLATED
        return WBONE if t < 0.67 else WBONED
    for i in range(m):
        sa, sb = a0 + (a1 - a0) * i / m, a0 + (a1 - a0) * (i + 1) / m
        qa, qb = q_of(sa - 0.03), q_of(sb + 0.06)
        qs = [qa + (qb - qa) * j / 3 for j in range(4)]
        # every ring is one shingle: wider at its rear lip, tucked under the lip of the one in front
        rad = [(C(q)[4] * 0.70 * (1.10 - 0.15 * j / 3), C(q)[4] * 0.64 * (1.10 - 0.15 * j / 3)) for j, q in enumerate(qs)]
        b.tube([C(q)[0] for q in qs], rad, lambda t, co, qa=qa, qb=qb: WQ(qa + (qb - qa) * t),
               lambda t, th, co: C_PLATE if sin(th) > 0.2 else C_PLATE_D if sin(th) > -0.5 else C_BONE,
               n=14, e=2.2, up=dorsal((qa + qb) / 2), capk=0.25,
               mod=lambda t, th: 1 + 0.16 * ss(0.24, 0.36, sin(th)) * (1 - 0.5 * t), mat=pm)
        qm = q_of(sa + (sb - sa) * 0.3)
        p, t, _, _, r = C(qm)
        r, d, w, g = r * 0.70, dorsal(qm), WQ(qm), ss(QW0, QW1, qm)
        lat = t.cross(d)
        wf = lambda t_, co, w=w: w
        tip = lambda t_, th: WBONE if t_ < 0.5 else WIVORY
        dr = (d - t * 0.55).normalized()                         # the crest down the middle of the back
        cone(b, p + d * r * 0.95 - dr * 0.03, p + d * r * 0.95 + dr * (0.17 + 0.08 * g), 0.05, wf, C_BONE, C_IVORY, tip)
        for sg in (1, -1):                                       # a spine at each edge of the back plate
            nf = (d * 0.42 + lat * sg * 0.91).normalized()
            dr = (nf - t * 0.55).normalized()
            cone(b, p + nf * r - dr * 0.03, p + nf * r + dr * 0.24, 0.05, wf, C_BONE, C_IVORY, tip,
                 bulge=p + nf * (r + 0.03) + dr * 0.12)
            if qm > 10.4:                                        # a rib clawing round the belly of the reared part
                pts = [p + (d * cos(a_) + lat * sg * sin(a_)) * r * l - t * 0.03 * k
                       for k, (a_, l) in enumerate(((1.66, 1.0), (2.1, 1.07), (2.5, 1.10), (2.85, 1.24)))]
                b.tube(pts, [0.045, 0.045, 0.034, 0.005], wf, C_IVORY, n=5, capk=1.5, mat=WIVORY)

def build_wyrm_head(b):
    hv = lambda x, y, z: HA * x + HL * y + HU * z
    b.tube([sk(t) for t, _ in SKULL], [r for _, r in SKULL], 'head', lambda t, th, co: mix(C_BONE, C_IVORY, ss(-0.1, 0.9, sin(th))),
           up=HU, k=12, n=14, e=2.6, capk=0.5, mat=lambda t, th: DARKRED if sin(th) < -0.75 else WIVORY if sin(th) > 0.5 else WBONE if sin(th) > -0.2 else WBONED)
    b.tube([JH - JD * 0.13, JH + JD * 0.28, JH + JD * 0.60, JH + JD * 0.80], [(0.20, 0.09), (0.21, 0.09), (0.16, 0.075), (0.11, 0.055)],
           'jaw', C_BONE, up=JF, k=8, n=10, e=2.8, capk=0.6,
           mat=lambda t, th: DARKRED if sin(th) > 0.8 else WBONED if sin(th) < -0.3 else WBONE)
    b.blob(sk(0.24, 0, -0.17), HA * 0.26, 0.20, 0.15, 'head', C_BLOOD, up=HU, n=8, k=5, mat=DARKRED)   # the gullet
    b.blob(sk(0.30, 0, 0.245), HA * 0.09, 0.055, 0.025, 'head', C_PLATE, up=HU, n=6, k=4, mat=WPLATE)  # iron diamond on the brow
    for sg in (1, -1):
        ec = sk(0.46, sg * 0.235, 0.09)                                              # socket, glowing eye, brow
        b.blob(ec, HA * 0.13, 0.09, 0.10, 'head', C_PLATE_D, up=HU, n=8, k=5, mat=WPLATED)
        b.blob(ec + hv(0.012, sg * 0.058, 0), HA * 0.075, 0.052, 0.068, 'head', L(1.0, 0.3, 0.15), up=HU, n=8, k=5, mat=GLOWM)
        b.blob(ec + hv(-0.013, -sg * 0.04, 0.125), hv(0.19, 0, -0.058), 0.055, 0.036, 'head', C_IVORY, up=HU, n=8, k=5, e=2.6, mat=WIVORY)
        b.blob(sk(0.91, sg * 0.07, 0.125), HA * 0.075, 0.045, 0.05, 'head', C_PLATE_D, up=HU, n=6, k=4, mat=WPLATED)     # nostril
        b.blob(sk(0.24, sg * 0.29, -0.045), hv(0.11, 0, -0.025), 0.065, 0.08, 'head', C_PLATE_D, up=HU, n=6, k=4, mat=WPLATED)   # cheek hollow
        b.blob(sk(0.39, sg * 0.05, 0.235), hv(0.05, sg * 0.03, 0), 0.014, 0.014, 'head', L(1.0, 0.3, 0.15), up=HU, n=5, k=4, mat=GLOWM)   # red cracks
        b.blob(sk(0.60, sg * 0.25, 0.02), hv(0.05, 0, -0.04), 0.013, 0.013, 'head', L(1.0, 0.3, 0.15), up=HL, n=5, k=4, mat=GLOWM)
        hb = sk(0.15, sg * 0.17, 0.17)                                               # great horns, swept back and up
        b.tube([hb + hv(0.03, 0, -0.06), hb + hv(-0.22, sg * 0.09, 0.13), hb + hv(-0.44, sg * 0.16, 0.22), hb + hv(-0.60, sg * 0.20, 0.30)],
               [0.105, 0.085, 0.055, 0.006], 'head', lambda t, th, co: mix(C_PLATE, C_PLATE_D, t), n=7, k=8, capk=1.5,
               mat=lambda t, th: WPLATE if t < 0.5 else WPLATED)
        hb = sk(0.08, sg * 0.26, 0.03)
        cone(b, hb, hb + hv(-0.38, sg * 0.17, 0.20), 0.06, 'head', C_PLATE, C_PLATE_D, WPLATED, bulge=hb + hv(-0.20, sg * 0.11, 0.07))
        hb = sk(0.20, sg * 0.27, -0.20)                                              # spike behind the jaw hinge
        cone(b, hb, hb + hv(-0.28, sg * 0.13, -0.03), 0.045, 'head', C_PLATE, C_PLATE_D, WPLATED)
        for t, ln, r in ((0.96, 0.24, 0.05), (0.85, 0.17, 0.04), (0.73, 0.15, 0.038), (0.61, 0.14, 0.036), (0.49, 0.12, 0.033)):
            ra = keyed(SKULL, t)                                                     # upper teeth, fangs in front
            tb = sk(t, sg * ra[0] * 0.72, -ra[1] * 0.75)
            cone(b, tb, tb - HU * ln + HA * 0.02, r, 'head', C_BONE, C_IVORY, WIVORY)
        for t, ln, r, y in ((0.93, 0.17, 0.04, 0.07), (0.78, 0.13, 0.035, 0.11), (0.62, 0.12, 0.032, 0.14), (0.46, 0.11, 0.03, 0.16)):
            tb = JH + JD * 0.8 * t + JF * 0.03 + HL * sg * y
            cone(b, tb, tb + JF * ln + JD * 0.015, r, 'jaw', C_BONE, C_IVORY, WIVORY)

def shrink(b, v0):
    """Shrinks the wyrm (the vertices from v0 on) onto its bones, by exactly what scaling those bones undoes, and
    reports how far it then stays inside the inner face of the wraps."""
    worst, n = 1e9, 0
    PART['full'] = np.array([tuple(v.co) for v in b.bm.verts], np.float32)   # the wyrm at full size, for texels()
    for v in list(b.bm.verts)[v0:]:
        p = V((0, 0, 0))
        for gi, wgt in v[b.dl].items():
            name = b.groups[gi]
            piv = HO if name == 'jaw' else BONES[name][0]
            p += (piv + (v.co - piv) * (S_HID if name in WB else S_HEAD)) * wgt
        v.co = p
        d, i = min(((p - c).length, i) for i, c in enumerate(TP))
        worst, n = min(worst, TR[i] * 0.955 - 0.022 - d), n + 1
    print('%s wyrm verts %d, clearance inside the wraps %.3f' % ('UNIT' if worst > 0 else 'WARN', n, worst), flush=True)

# ------------------------------------------------------------------ bindings and trophies
def band(b, q, c0, c1, mat, w=0.06, thick=0.016, spikes=0, studs=0, tilt=0.0, ph=0.0, slen=0.17):
    """A belt or collar around the body at q; on the split part it is two arcs, one per wrap half."""
    T = C(q)[1]

    def run(a0, a1, wts):
        m = max(5, round(abs(a1 - a0) / 0.3) + 1)
        ths = [a0 + (a1 - a0) * i / (m - 1) for i in range(m)]
        b.tube([SP(q + tilt * cos(t - ph), t, thick * 0.8) for t in ths], [(thick, w)] * m, lambda t, co: wts,
               lambda t, th, co: mix(c0, c1, ss(0.45, 1.0, abs(sin(th)))), n=6, e=4.0, up=T, mat=mat, capk=0.1)
    t0 = th0(q)
    if q < Q_SPLIT:
        run(0, 2 * pi, W(q, 1))
    else:
        run(t0, t0 + pi, W(q, 1))
        run(t0 + pi, t0 + 2 * pi, W(q, -1))
    for i in range(spikes):
        th = t0 + 2 * pi * (i + 0.5) / spikes
        qq = q + tilt * cos(th - ph)
        c, n = SP(qq, th, thick), nrm(qq, th)
        if q < Q_SPLIT and n.z < -0.3:   # none under the coil
            continue
        cone(b, c, c + n * slen, 0.055, rigid(q, th), STEEL, STEEL_L, METAL, n=5)
    for i in range(studs):
        th = t0 + 2 * pi * (i + 0.5) / studs
        qq = q + tilt * cos(th - ph)
        b.blob(SP(qq, th, thick * 1.8), nrm(qq, th) * 0.012, 0.024, 0.024, rigid(q, th), STEEL_L, n=4, k=2, mat=METAL)

def chain(b, qa, qb, tha, turns, r=0.048, off=0.04):
    """A chain wound around the body from qa to qb: links alternately flattened; cut where it crosses a seam."""
    m = max(4, int(abs(turns) * 24) + 1)
    pts = [(qa + (qb - qa) * i / (m - 1), tha + 2 * pi * turns * i / (m - 1)) for i in range(m)]
    key = [side_of(q, th) if q > Q_SPLIT else 0 for q, th in pts]
    i = 0
    while i < m - 1:
        j = i + 1
        while j < m - 1 and key[j] == key[i]:
            j += 1
        seg = pts[i:j + (1 if key[j] == key[i] else 0)]
        if len(seg) >= 2:
            s, qs = (key[i] or 1), [p[0] for p in seg]
            n = len(seg)
            b.tube([SP(q, th, off) for q, th in seg], [(r, r * 0.42) if k % 2 else (r * 0.42, r) for k in range(n)],
                   lambda t, co: W(qs[0] + (qs[-1] - qs[0]) * t, s),
                   lambda t, th, co: mix(STEEL_D, STEEL, 0.15 + 0.7 * (round(t * (n - 1)) % 2) + 0.15 * cos(th)),
                   n=4, up=nrm(*seg[len(seg) // 2]), mat=METAL, capk=0.5)
        i = j

def vertebrae(b, qa, tha, qb, thb, n, size):
    """A length of spine with ribs lashed along the bandages."""
    for i in range(n):
        f = i / (n - 1)
        q, th = qa + (qb - qa) * f, tha + (thb - tha) * f
        c, nr = SP(q, th, size * 0.3), nrm(q, th)
        d = (SP(qa + (qb - qa) * (f + 0.05), tha + (thb - tha) * (f + 0.05)) - SP(q, th)).normalized()
        lat = d.cross(nr)
        w = rigid(q, th)
        k = size * (1 - 0.35 * abs(2 * f - 1))
        b.blob(c, d * k * 0.45, k * 0.55, k * 0.45, w, IVORY, up=nr, n=5, k=3, mat=BONEM)
        cone(b, c + nr * k * 0.2, c + nr * k * 1.05 - d * k * 0.4, k * 0.3, w, IVORY, IVORY_D, BONEM, n=4)
        for sg in (1, -1):
            base = c + lat * sg * k * 0.4
            cone(b, base, c + lat * sg * k * 1.9 - nr * k * 0.45 - d * k * 0.5, k * 0.27, w, IVORY, IVORY_D, BONEM, n=3,
                 bulge=c + lat * sg * k * 1.25 + nr * k * 0.12 - d * k * 0.1)

def bat(b, q, th, sc=1.0):
    """The coven's steel bat badge."""
    seglen = arc(q + 0.5) - arc(q - 0.5)
    rr = C(q)[4]

    def at(dx, dy, off=0.04):
        return SP(q + dy * sc / seglen, th + dx * sc / rr, off)
    n, w = nrm(q, th), rigid(q, th)
    T = C(q)[1]
    b.blob(at(0, 0), T * 0.075 * sc, 0.05 * sc, 0.028, w, STEEL, up=n, n=8, k=5, mat=METAL)
    for sg in (1, -1):
        b.tube([at(0, 0.01), at(sg * 0.11, 0.05), at(sg * 0.25, 0.07)], [(0.05 * sc, 0.013), (0.09 * sc, 0.013), (0.016, 0.006)], w,
               lambda t_, th_, co: mix(STEEL, STEEL_L, ss(0.4, 1.0, abs(cos(th_)))), up=n, n=6, k=6, capk=2.5, mat=METAL)
        for dx, dy in ((0.085, -0.06), (0.165, -0.04)):
            cone(b, at(sg * dx, 0.02), at(sg * (dx + 0.01), dy), 0.03 * sc, w, STEEL, STEEL_L, METAL, n=4)
        e = at(sg * 0.025, 0.065)
        cone(b, e, e + T * 0.06 * sc + n * 0.01, 0.018 * sc, w, STEEL, STEEL_L, METAL, n=4)

def build_bindings(b):
    cam = lambda q: th_of(q, CAMV)
    # the coil on the ground
    band(b, 1.9, STEEL, STEEL_D, METAL, w=0.05, spikes=7, slen=0.14)
    band(b, 3.3, RED, RED_D, LEATHER, w=0.05, studs=6)
    band(b, 5.3, RED, RED_D, LEATHER, w=0.055, tilt=0.12, ph=1.0)
    band(b, 6.2, STEEL, STEEL_D, METAL, w=0.065, spikes=9)
    band(b, 8.05, RED, RED_D, LEATHER, w=0.06, studs=8, tilt=0.15, ph=cam(8.05))
    chain(b, 7.05, 7.75, cam(7.4) - 2.0, 1.6)
    vertebrae(b, 6.5, cam(6.5) + 0.8, 7.6, cam(7.6) - 0.6, 8, 0.13)
    # the reared column
    band(b, 9.25, RED, RED_D, LEATHER, w=0.06, studs=8, tilt=0.10, ph=cam(9.25) + 1.5)
    chain(b, 9.5, 10.25, cam(9.8) - 1.5, 1.5)
    band(b, 10.55, STEEL_D, STEEL, METAL, w=0.07, studs=10, tilt=0.10, ph=cam(10.55) - 1.6)
    bat(b, 10.62, cam(10.6) + 0.25, 1.9)
    chain(b, 10.85, 11.75, cam(11.3) - 1.9, 1.25)
    chain(b, 11.75, 10.85, cam(11.3) - 1.9, 1.25)
    band(b, 12.05, RED, RED_D, LEATHER, w=0.06, tilt=0.06, ph=cam(12.05))
    # spiked shoulder plate on the outside of the bend
    q = 12.45
    th = th_of(q, (-0.75, -0.65, 0.1))
    c, n, T = SP(q, th, 0.03), nrm(q, th), C(q)[1]
    w = rigid(q, th)
    b.blob(c, T * 0.32, 0.30, 0.07, w, lambda t_, th_, co: mix(STEEL, STEEL_D, ss(0.3, 1.0, abs(cos(th_)))), up=n, n=10, k=6,
           e=3.0, mat=METAL)
    cone(b, c + n * 0.04, c + n * 0.20, 0.05, w, STEEL_L, STEEL_L, METAL, n=6)
    for i in range(6):
        a = 2 * pi * i / 6
        e = T * cos(a) * 0.29 + T.cross(n) * sin(a) * 0.27
        cone(b, c + e * 0.8, c + e * 1.5 + n * 0.07, 0.045, w, STEEL, STEEL_L, METAL, n=5)
    # the arch and the head
    chain(b, 12.7, 13.2, cam(13.0) - 1.6, 1.3)
    band(b, 13.05, RED, RED_D, LEATHER, w=0.055, tilt=0.22, ph=cam(13.05) + 2.2)
    bat(b, 13.0, cam(13.0) + 0.35, 1.6)
    band(b, 13.55, STEEL, STEEL_D, METAL, w=0.06, spikes=8)
    vertebrae(b, 13.95, cam(13.95) + 0.5, 15.0, cam(15.0) - 0.4, 7, 0.12)
    chain(b, 15.0, 15.5, cam(15.2) - 1.2, 1.4)
    th = th_of(15.25, (0.2, -0.3, -1))   # a loose end of chain hanging from the neck
    p = SP(15.25, th, 0.03)
    b.tube([p - Z * 0.09 * i for i in range(7)], [(0.045, 0.02) if i % 2 else (0.02, 0.045) for i in range(7)], rigid(15.25, th),
           lambda t, th_, co: mix(STEEL_D, STEEL_L, 0.35 + 0.45 * (round(t * 6) % 2)), n=4, up=(1, 0.3, 0), mat=METAL)
    for sg in (1, -1):   # the eyes burn through the bandages
        q = 16.3
        th = th0(q) + pi + sg * 0.95
        b.blob(SP(q, th, 0.004), C(q)[1] * 0.075, 0.05, 0.012, rigid(q, th), L(1.0, 0.3, 0.15), up=nrm(q, th), n=6, k=4, mat=GLOWM)

# ------------------------------------------------------------------ what the hatch bares
PART = {}   # first vertex index of: threads, plug, body, head (the build order); 'full': the unshrunk positions
# (q on the wraps, wrap half, place across the half 0..1, q on the wyrm)
THREADS = [(9.7, 1, 0.30, 9.9), (10.1, -1, 0.62, 10.0), (10.5, 1, 0.55, 10.8), (10.9, -1, 0.35, 11.1), (11.3, 1, 0.42, 11.2)]

def build_threads(b):
    """Sinew strings between the wraps and the wyrm, low on the column where the halves stay near: they lie in the
    gap while the wyrm is shrunk and are drawn taut when it swells and the halves peel away."""
    for q, s, u, q2 in THREADS:
        th = th0(q) + (0 if s > 0 else pi) + u * pi
        a = SP(q, th, -0.03)
        p, t, _, _, r = C(q2)
        e = p + (a - p - t * (a - p).dot(t)).normalized() * r * 0.70 * S_HID * 0.92
        ww, wy = W(q, s), WQ(q2)
        wf = lambda t_, co, ww=ww, wy=wy: [(n, x * (1 - t_)) for n, x in ww] + [(n, x * t_) for n, x in wy]
        pts = [a.lerp(e, f) for f in (0, 0.33, 0.67, 1)]
        b.tube(pts, [0.016, 0.010, 0.010, 0.018], wf, lambda t_, th_, co: mix(L(0.80, 0.30, 0.24), L(0.52, 0.07, 0.07), ss(0.0, 0.5, t_)),
               n=3, mat=DARKRED, capk=0.3)

TPn, TTn, TRn, TAn = (np.array([tuple(x) if hasattr(x, 'x') else x for x in tab], np.float32) for tab in (TP, TT, TR, TA))
TNn = np.array([tuple((n - t * n.dot(t)).normalized()) for n, t in zip(TN, TT)], np.float32)
TBn = np.cross(TTn, TNn)
DORS = TNn * np.cos(np.array(TS, np.float32) + pi)[:, None] + TBn * np.sin(np.array(TS, np.float32) + pi)[:, None]

def along(X, i0, i1):
    """For points X near the centre line between samples i0 and i1: (index of the nearest sample, arc length,
    unit vector from the centre line, distance from it)."""
    idx = np.empty(len(X), int)
    for a in range(0, len(X), 20000):
        idx[a:a + 20000] = ((X[a:a + 20000, None, :] - TPn[None, i0:i1]) ** 2).sum(2).argmin(1) + i0
    rel = X - TPn[idx]
    ax = (rel * TTn[idx]).sum(1)
    rad = rel - TTn[idx] * ax[:, None]
    rl = np.linalg.norm(rad, axis=1) + 1e-6
    return idx, TAn[idx] + ax, rad / rl[:, None], rl

def band_ph(idx, arc_, rad):
    """Phase 0..1 across one bandage turn (as band_phase)."""
    ang = np.arctan2((rad * TBn[idx]).sum(1), (rad * TNn[idx]).sum(1))
    return (arc_ / PITCH + 3 * ang / (2 * pi)) % 1.0

def body_rgb(mi, col, X):
    """The wyrm's body at full size: iron shingles with a worn lip, pitting and red rune cracks; belly scutes of old
    bone with dark grooves, stains, smears of blood and scraps of bandage still stuck on; spines dark at the root."""
    n = len(X)
    idx, arc_, rad, rl = along(X, 78, 160)
    s = (rad * DORS[idx]).sum(1)
    a0, a1 = arc(QW0), arc(QW1)
    f = ((arc_ - a0) / (a1 - a0) * round((a1 - a0) / 0.24)) % 1.0
    if mi in (WPLATE, WPLATED):
        c = flat(L(0.33, 0.31, 0.34) if mi == WPLATE else L(0.15, 0.14, 0.15), n)
        c = lerp(c, L(0.66, 0.64, 0.68), 0.6 * sm(0.20, 0.04, f))
        c = lerp(c, L(0.03, 0.03, 0.04), 0.85 * sm(0.78, 0.97, f))
        c = c * (1 + 0.45 * noise(X, 41, 16.0))[:, None]
        rune = veins(X, 42, 4.5, 0.05) * sm(-0.05, 0.25, noise(X, 46, 2.0)) * sm(0.15, 0.3, f) * sm(0.85, 0.7, f)
        c = lerp(c, L(0.55, 0.05, 0.04), 0.5 * sm(0.0, 0.5, rune))
        return lerp(c, L(1.0, 0.22, 0.10), sm(0.45, 0.8, rune))
    tt = np.clip((col[:, 0] - C_BONE[0]) / (C_IVORY[0] - C_BONE[0]), 0, 1)
    spine = (mi == WIVORY) | (s > -0.3)
    c = lerp(flat(L(0.60, 0.49, 0.31), n), L(0.93, 0.86, 0.64), sm(0.12, 0.45, f) * sm(1.0, 0.55, f))     # belly scutes
    c = lerp(c, L(0.55, 0.42, 0.25), 0.45 * sm(-0.1, 0.4, noise(X, 51, 3.0)))
    c = lerp(c, L(0.16, 0.08, 0.05), 0.95 * np.maximum(sm(0.15, 0.03, f), sm(0.85, 0.97, f)))
    c = lerp(c, L(0.40, 0.28, 0.16), 0.35 * sm(0.55, 0.9, f))
    c = c * (1 + 0.16 * noise(np.stack([s * 9, arc_ * 1.2, s * 0], 1), 52, 3.0))[:, None]
    c = lerp(c, L(0.25, 0.14, 0.08), 0.5 * sm(-0.55, -0.32, s))                                          # under the plates
    c = lerp(c, L(0.44, 0.05, 0.04), 0.75 * sm(0.10, 0.30, noise(X, 53, 2.6) + 0.25 * noise(X, 54, 9.0)))   # blood
    scrap = sm(0.0, 0.08, band_ph(idx, arc_, rad) - 0.1) * sm(0.55, 0.47, band_ph(idx, arc_, rad)) * sm(0.12, 0.2, noise(X, 55, 1.3))
    cl = lerp(flat(C_LIGHT, n), C_DARK, 0.5 * sm(0.38, 0.55, band_ph(idx, arc_, rad)))
    c = lerp(c, cl * (1 + 0.25 * noise(X, 56, 40.0))[:, None], 0.92 * scrap)
    sp = lerp(flat(L(0.30, 0.18, 0.10), n), L(0.97, 0.92, 0.72), sm(0.0, 0.75, tt))                      # spines and ribs
    sp = sp * (1 + 0.22 * noise(X, 57, 26.0))[:, None]
    sp = lerp(sp, L(0.45, 0.06, 0.05), 0.6 * sm(0.35, 0.05, tt) * sm(-0.2, 0.2, noise(X, 58, 6.0)))
    ribs = tt > 0.995
    sp = lerp(sp, L(0.50, 0.36, 0.20), 0.55 * ribs * sm(0.1, -0.3, noise(X, 59, 12.0)))
    return np.where(spine[:, None], sp, c)

EYES = None

def head_rgb(mi, col, X):
    """The skull at full size: old bone shaded into its hollows, brown cracks and stains, red seeping round the eye
    sockets; ringed dark horns; a wet ribbed gullet."""
    global EYES
    n = len(X)
    if EYES is None:
        EYES = [np.array(tuple(sk(0.46, sg * 0.235, 0.09)), np.float32) for sg in (1, -1)]
    rel = X - np.array(tuple(HO), np.float32)
    hx, hz = rel @ np.array(tuple(HA), np.float32), rel @ np.array(tuple(HU), np.float32)
    de = np.minimum(*[np.linalg.norm(X - e, axis=1) for e in EYES])
    if mi == DARKRED:
        c = lerp(flat(L(0.26, 0.04, 0.05), n), L(0.70, 0.20, 0.17), 0.6 * sm(0.2, 1.0, np.sin(hx * 46)))
        return lerp(c, L(0.95, 0.55, 0.50), 0.35 * sm(0.3, 0.5, noise(X, 60, 15.0)))
    if mi in (WPLATE, WPLATED):
        c = col * (0.95 + 0.55 * np.sin(np.linalg.norm(rel, axis=1) * 70))[:, None] + 0.02
        c = lerp(c, L(0.55, 0.50, 0.46), 0.3 * sm(0.1, 0.45, noise(X, 61, 18.0)))
        return lerp(c, L(0.75, 0.08, 0.05), 0.75 * sm(0.16, 0.07, de))
    c = col * (0.66 if mi == WBONED else 1.0)
    c = c * (0.68 + 0.32 * sm(-0.30, 0.12, hz))[:, None]
    c = lerp(c, L(0.58, 0.42, 0.24), 0.45 * sm(0.0, 0.4, noise(X, 62, 3.5)))
    c = lerp(c, L(1.0, 0.97, 0.82), 0.35 * sm(0.1, 0.45, noise(X, 63, 7.0)) * sm(0.0, 0.2, hz))
    c = lerp(c, L(0.22, 0.12, 0.07), 0.8 * veins(X, 64, 5.5, 0.035) * sm(-0.1, 0.2, noise(X, 68, 2.0)))
    c = lerp(c, L(0.70, 0.09, 0.06), 0.6 * sm(0.24, 0.11, de))
    return lerp(c, L(1.0, 0.22, 0.10), 0.9 * veins(X, 69, 8.0, 0.05) * sm(0.30, 0.14, de))

def lining_rgb(mi, P):
    """Inside of the wraps: the turns of the bandage from behind (a lit edge, a shadow under the next turn), coarse
    weave, dried and fresh blood, a web of pale sinew with fine red veins."""
    n = len(P)
    idx, arc_, rad, rl = along(P, 84, len(TP))
    f = band_ph(idx, arc_, rad)
    c = flat(L(0.27, 0.21, 0.17) if mi == CLOTHIN else L(0.25, 0.07, 0.06), n)
    c = lerp(c, L(0.52, 0.44, 0.33) if mi == CLOTHIN else L(0.42, 0.14, 0.11), 0.6 * sm(0.30, 0.05, f))
    c = lerp(c, L(0.05, 0.03, 0.03), 0.8 * sm(0.72, 0.95, f))
    c = c * (1 + 0.28 * noise(P, 70, 42.0))[:, None]
    c = lerp(c, L(0.20, 0.04, 0.04), 0.6 * sm(0.0, 0.35, noise(P, 71, 3.2)))
    c = lerp(c, L(0.50, 0.07, 0.05), 0.4 * sm(0.28, 0.5, noise(P, 72, 5.0)))
    web = veins(P, 73, 3.6, 0.035) * sm(-0.25, 0.1, noise(P, 77, 1.5))
    c = lerp(c, L(0.72, 0.50, 0.42), 0.55 * web)
    return lerp(c, L(0.60, 0.07, 0.05), 0.3 * veins(P, 78, 8.0, 0.04))

def texels(mi):
    def fn(P, col, vid, X):
        if mi == GLOWM:
            return flat(MATS[GLOWM]['color'], len(P))
        out = col * (1 + 0.2 * noise(P, 80, 30.0))[:, None]          # threads and the plug: their vertex colours
        lin, body, head = vid < PART['threads'], (vid >= PART['body']) & (vid < PART['head']), vid >= PART['head']
        if lin.any():
            out[lin] = lining_rgb(mi, P[lin])
        if body.any():
            out[body] = body_rgb(mi, col[body], X[body])
        if head.any():
            out[head] = head_rgb(mi, col[head], X[head])
        return out
    return fn
TEXELS = {m: texels(m) for m in (WPLATE, GLOWM, WPLATED, WBONE, WIVORY, WBONED, DARKRED, CLOTHIN)}

# Chart sizes of the former inner worm. The painted atlas was packed with them, so they stay in the chart list as
# empty rectangles: the bandages, chains and trophies keep their places in tex/atlas.png.
OLD_INNER = ([(1.5, 3.6)] + [(0.2199115, 0.1787656)] * 13 + [(1.2, 0.8), (0.8, 0.5), (0.6, 0.4)]
             + [(0.2902453, 0.1427372), (0.2010619, 0.2031675), (0.2010619, 0.1636435), (0.1633628, 0.12212), (0.1633628, 0.12212), (0.408407, 0.8266616)]
             + [(0.2902453, 0.1427372), (0.2010619, 0.2031675), (0.2010619, 0.1636435), (0.1633628, 0.12212), (0.1633628, 0.12212), (0.408407, 0.8304065)])

def build(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('coil', (0, 0, 0.05), (-0.5, 0, 0.3), 'root')
    bone('tail', C(2.6)[0], C(0.3)[0], 'coil')
    bone('body', C(Q_BODY)[0], C(12.0)[0], 'coil')
    bone('neck', C(Q_NECK)[0], C(14.5)[0], 'body')
    bone('head', HO, C(17.5)[0], 'neck')
    bone('jaw', HO + (JH - HO) * S_HEAD, HO + (JH + JD * 0.8 - HO) * S_HEAD, 'head')   # where shrink puts the hinge
    for s in 'FN':
        bone('shBody' + s, C(Q_BODY)[0], C(12.0)[0], 'body')
        bone('shNeck' + s, C(Q_NECK)[0], C(14.5)[0], 'shBody' + s)
    for i, n in enumerate(WB):   # siblings, not a chain: each is scaled about its own head
        bone(n, C(wq(i))[0], C(wq(i) + 0.3)[0], 'coil' if wq(i) < Q_BODY else 'body' if wq(i) < Q_NECK else 'neck')
    build_wraps(b)
    old = [[w, h, []] for w, h in OLD_INNER]
    b.charts += old
    build_bindings(b)
    nc = len(b.charts)
    PART['threads'] = len(b.bm.verts)
    build_threads(b)
    PART['plug'] = len(b.bm.verts)
    # a plug of grubby cloth closes the end of the muzzle, which the shrunken skull no longer fills
    b.blob(C(17.9)[0], C(17.9)[1] * 0.06, 0.118, 0.118, lambda t, co: W(QMAX, 1), C_SHADE, n=8, k=4, mat=WBONED)
    nv = PART['body'] = len(b.bm.verts)
    build_wyrm_body(b)
    PART['head'] = len(b.bm.verts)
    build_wyrm_head(b)
    # the wyrm's charts go into the four big rectangles the former inner worm left empty in the painted atlas
    inside.tuck(b, nc, [(old[i], (0, 0, old[i][0], old[i][1])) for i in (0, 14, 15, 16)])
    shrink(b, nv)

# ------------------------------------------------------------------ clips
NI, NH, BURST = 48, 24, 9
ANIM = ('coil', 'tail', 'body', 'neck', 'head', 'jaw', 'shBodyF', 'shBodyN', 'shNeckF', 'shNeckN')

def rest():
    """Every animated bone keyed with rotation and location in every clip."""
    return {n: (Rz(0), V((0, 0, 0))) for n in ANIM}

def tip(az, ang):
    """Rotation that tips an upright piece outward toward azimuth az."""
    return Rz(az) @ Ry(ang) @ Rz(-az)

def out(az, r, z=0.0):
    return V((r * cos(az), r * sin(az), z))

def wscale(g):
    """Bone scales of the wyrm: g = 0 as in the rest pose, shrunk inside the wraps; 1 full size."""
    s, h = 1 + (1 / S_HID - 1) * g, 1 + (1 / S_HEAD - 1) * g
    return dict({n: (s, s, s) for n in WB}, head=(h, h, h))

def jaw_rot(fk, ang):
    """The jaw opened by `ang` from its rest pose, about the skull's side axis as the bones above have turned it."""
    R = fk['head'][0] @ fk['neck'][0] @ fk['body'][0]
    return (Matrix.Rotation(ang, 4, R.to_3x3() @ HL), V((0, 0, 0)))

def idle(f):
    """The bound wyrm breathes: the wrap halves ease apart so the seams open on the glow, the reared neck
    sways and strains a little, the tail tip twitches."""
    w = 2 * pi * (f % NI) / NI
    br = 0.5 - 0.5 * cos(w)
    d = radians
    fk = rest()
    Rn = Ry(d(3.5) * sin(w - 0.9) + d(1.2) * sin(3 * w)) @ Rx(d(2.5) * sin(w + 0.5))
    fk['body'] = (Ry(d(1.6) * sin(w)) @ Rx(d(1.0) * sin(w + 1.6)), V((0, 0, 0)))
    fk['neck'] = (Rn, V((0, 0, 0)))
    fk['tail'] = (Rz(d(8) * sin(w + 1.2) + d(4) * sin(2 * w)), V((0, 0, 0)))
    for s, n in ((1, 'F'), (-1, 'N')):
        fk['shBody' + n] = (Rz(0), DV * s * 0.035 * br)
        fk['shNeck' + n] = (Rn, DV * s * 0.02 * br)
    fk['jaw'] = jaw_rot(fk, -JAW0)
    return fk, planted, wscale(0)

def hatch(f):
    """Swell and shudder (0-9); the seams rip and both wrap halves peel down off the reared wyrm like a rind,
    hinged where they stay bound to the coil (9-19); the wyrm swells to its full size as they go (8-12), rears
    back with its jaws wide (10-15), shakes its head once (17-21) and settles with the skull carried forward and
    the jaw open, close to the Grave Burrower's rest pose. Does not return to the rest pose."""
    d = radians
    sw = curve([(0, 0, 's'), (8, 1, 's')], f)
    shake = sin(f * 2.6) * sw * (1 if f < 10 else 0)
    peel = curve([(BURST, 0, 's'), (12, 0.3, 'i'), (17, 1, 'i'), (19, 0.94, 'o'), (21, 1, 'i'), (24, 1, 's')], f)
    curl = curve([(BURST + 1, 0, 's'), (19, 1, 's'), (24, 1, 's')], f)
    grow = curve([(BURST - 1, 0, 's'), (BURST + 3, 1, 'o')], f)
    rise = curve([(BURST + 1, 0, 's'), (15, 1, 'o'), (19, 0.75, 's'), (24, 0.45, 's')], f)
    lift = curve([(BURST + 1, 0, 's'), (15, 1, 'o'), (20, 0.5, 's'), (24, 0.3, 's')], f)
    gape = curve([(11, 0, 's'), (15, 1, 'o'), (20, 0.9, 's'), (24, 0.5, 's')], f)
    shk = lambda x: sin(2 * pi * (x - 16.5) / 5.0) * ss(16.5, 17.5, x) * ss(21.5, 20.5, x)
    fk = rest()
    Rpre = Ry(d(7) * sw * (1 - ss(9, 11, f)) + d(4) * shake)   # the neck strains against the wraps
    fk['body'] = (Ry(d(3) * shake - d(4) * rise) @ Rx(d(2.5) * sin(f * 2.6 + 1.5) * sw * (1 if f < 10 else 0)), V((0, 0, 0)))
    fk['neck'] = (Rz(d(9) * shk(f)) @ Ry(-d(20) * rise) @ Rpre, V((0, 0, 0)))
    fk['head'] = (Rz(d(13) * shk(f - 0.7)) @ Ry(-d(36) * lift), V((0, 0, 0)))
    fk['jaw'] = jaw_rot(fk, -JAW0 + d(46) * gape)
    fk['tail'] = (Rz(d(14) * sin(f * 0.9) * sw), V((0, 0, 0)))
    hop = 0.12 * sin(pi * min(1.0, max(0.0, (f - BURST) / 6)))
    for s, n, az, A in ((1, 'F', AZ_F, PEEL_F), (-1, 'N', AZ_F + pi, PEEL_N)):
        fk['shBody' + n] = (tip(az, d(A) * peel + d(3) * sw), out(az, (0.085 + 0.02 * sin(f * 2.1)) * sw * (1 - peel) + 0.20 * peel, hop + 0.10 * peel))
        fk['shNeck' + n] = (tip(az, d(CURL) * curl) @ Rpre, DV * s * 0.03 * sw * (1 - curl))
    return fk, planted, wscale(grow)
PEEL_F, PEEL_N, CURL = 78, 82, 55

# ------------------------------------------------------------------ burst effect
FXC, HOT = (1.0, 0.05, 0.04), (1.0, 0.32, 0.16)
FB0 = BURST + 1.0
CEN = C(11.6)[0]
E_R = V((0.866, 0.5, 0.0))   # the game camera's right

def fx_trails():
    trails = []
    for s in (0, 1):   # before the burst, glow runs up the two seams
        def seep(fr, s=s):
            q = (9.6 if s == 0 else 13.2) + 3.0 * max(0.0, min(1.0, (fr - 3.0) / 7.0))
            n, r = nrm(q, th0(q) + pi * s), C(q)[4]
            return C(q)[0] + n * (r + 0.0), C(q)[0] + n * (r + 0.07)
        trails.append(dict(seg=seep, window=(3.0, FB0), reach=1.0, sparks=0.07, fade=3.0, color=HOT))
    for i in range(10):   # rays fanned in the plane that faces the camera
        a = radians(i * 36 + 14)
        dirv = (E_R * cos(a) + Z * sin(a) + V((0.5, -0.866, 0)) * 0.4).normalized()
        ln = 1.25 if i % 2 else 0.8

        def ray(fr, dirv=dirv, ln=ln):
            u = max(0.0, (fr - FB0) / 3.5)
            return CEN + dirv * (0.15 + 0.5 * u), CEN + dirv * (0.30 + ln * u ** 0.7)
        trails.append(dict(seg=ray, window=(FB0, FB0 + 3.5), reach=0.9, sparks=0.09, fade=4.5, color=HOT, spark_size=1.5))
    for i in range(14):   # a ring of light spreading from the column
        def ring(fr, i=i):
            u = max(0.0, min(1.0, (fr - FB0) / 6.0))
            r = 0.35 + 1.15 * (1 - (1 - u) ** 2.2)
            a0, a1 = radians(i * 360 / 14 - 13.5), radians(i * 360 / 14 + 13.5)
            c = V((CEN.x, CEN.y, 1.0 + 0.2 * u))
            return c + V((cos(a0) * r, sin(a0) * r, 0)), c + V((cos(a1) * r, sin(a1) * r, 0))
        trails.append(dict(seg=ring, window=(FB0, FB0 + 6.0), reach=1.0, sparks=0.22, fade=4.5))
    for i in range(8):   # embers thrown up, hanging in the air
        a = radians(i * 67 + 10)
        r = 0.3 + 0.5 * ((i * 37) % 10) / 10
        f0 = FB0 + 0.5 + (i % 4)

        def mote(fr, a=a, r=r, f0=f0):
            u = max(0.0, min(1.0, (fr - f0) / 5.0))
            p = CEN + V((cos(a) * r * u, sin(a) * r * u, 0.2 + 0.9 * u - 0.45 * u * u))
            return p - Z * 0.05, p + Z * 0.05
        trails.append(dict(seg=mote, window=(f0, f0 + 5.0), reach=1.0, sparks=0.06, fade=4.0))
    return trails


def red_bloom(path):
    """The kit's bloom at reduced strength and for red pixels only: the stock one washed the bared wyrm and its pale
    skull out to white in the Hatch clip."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 0:1] > a[:, :, 1:2] * 1.6)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.3), (16, 0.35), (40, 0.25)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = red_bloom

UNIT = dict(
    slug='grave_burrower_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/grave_burrower_shroud_idle.png',
    describe='a thick serpent reared in an S shape and wrapped head to tail in grey-beige burial bandages, bound with '
             'dark iron chains, spiked iron collars, red leather belts with steel bat badges and lengths of ivory spine, '
             'red glow in the tears of the bandages and behind the eye slit',
    paint_style='coarse grey-beige burial bandages in overlapping diagonal turns with frayed edges, glowing red slits and '
                'blood stains, dark iron chains and spiked collars, red leather belts with steel studs, steel bat badges, '
                'ivory vertebrae and ribs.',
    build=build,
    materials=MATS,
    limb_bones=(),
    legs=[],
    clips={'Idle': dict(frames=NI, pose=idle, loop=True),
           'Hatch': dict(frames=NH, pose=hatch)},
    frame=((0.12, -0.05, 1.45), 3.15),
    fx=dict(clip='Hatch', color=FXC, trails=fx_trails()),
)
inside.install(TEXELS, lambda: PART['full'])
run(UNIT, __file__)
inside.probe(UNIT)
