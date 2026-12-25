"""Bombardier Rhino-Beetle / rhino_beetle (sylvan_swarm). Run: ../kit/unit.sh rhino_beetle stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from math import degrees

# ------------------------------------------------------------------ palette and materials
DK = L(0.06, 0.22, 0.20); MG = L(0.13, 0.42, 0.33); HL = L(0.36, 0.66, 0.52); BRZ = L(0.40, 0.30, 0.20)
JOINT = L(0.30, 0.19, 0.10); ROOT = L(0.36, 0.25, 0.13); UNDER = L(0.20, 0.13, 0.08)
HORN_D = L(0.15, 0.09, 0.13); HORN_M = L(0.34, 0.20, 0.20); HORN_L = L(0.62, 0.42, 0.28)
AMB = L(1.0, 0.60, 0.08); SAC_D = L(0.05, 0.22, 0.06); SAC = L(0.36, 0.90, 0.14); SAC_L = L(0.72, 1.0, 0.36)
STEEL = L(0.62, 0.62, 0.56); STEEL_D = L(0.32, 0.33, 0.31); CANNON_G = L(0.42, 0.52, 0.26)
MATS = MATERIALS + [
    dict(name='Sac', rough=0.14, coat=1.0, emit=0.45),             # the acid sac: painted, and glowing
    dict(name='AmberGlow', color=AMB, emit=0.9, rough=0.2),       # amber gems
    dict(name='Metal', rough=0.42, metallic=0.4, coat=0.2),      # the cannons
    dict(name='HornSmooth', rough=0.3, coat=0.7),                 # the two big horns
]
SACM, AMBERM, METAL, HORNS = 6, 7, 8, 9

def sgnpow(v, p):
    return copysign(abs(v) ** p, v)

class Shell:
    """A domed body section along X: prof(u) -> (centre z, half width, half height) for u = 0 (x0) .. 1 (x1)."""
    def __init__(self, x0, x1, prof, e):
        self.x0, self.x1, self.prof, self.e = x0, x1, prof, e

    def pt(self, u, phi, lift=0.0):
        """Surface point; phi = degrees from the top toward the left flank."""
        zc, a, b = self.prof(u)
        p = radians(phi)
        return V((self.x0 + (self.x1 - self.x0) * u, sgnpow(sin(p), 2 / self.e) * (a + lift), zc + sgnpow(cos(p), 2 / self.e) * (b + lift)))

    def nrm(self, u, phi):
        zc, a, b = self.prof(u)
        p = radians(phi)
        return V((0, sgnpow(sin(p), 2 - 2 / self.e) / a, sgnpow(cos(p), 2 - 2 / self.e) / b)).normalized()

    def tube(self, b, bone_, color, m=26, n=40, **kw):
        us = [i / (m - 1) for i in range(m)]
        b.tube([(self.x0 + (self.x1 - self.x0) * u, 0, self.prof(u)[0]) for u in us], [self.prof(u)[1:] for u in us],
               bone_, color, n=n, e=self.e, up=Z, **kw)

def ely_prof(u):
    env = (0.78 + 0.22 * ss(0.0, 0.25, u)) * (1 - 0.86 * max(0.0, (u - 0.55) / 0.45) ** 2.2)
    return 1.02 - 0.08 * ss(0.55, 1.0, u), 0.78 * env, 0.74 * env

def pro_prof(u):
    r = 1 - 0.35 * ss(0.8, 1.0, u)
    return 1.0 - 0.13 * u, (0.80 - 0.32 * u ** 1.4) * r, (0.68 - 0.30 * u ** 1.3) * r

ELY = Shell(0.56, -1.0, ely_prof, 2.5)
PRO = Shell(0.42, 1.22, pro_prof, 2.6)
ELY_LIP, PRO_LIP = -0.36, -0.42       # sin(th) below which the shell steps in to the underbody

def plate(lip):
    def col(t, th, co):
        s = sin(th)
        c = mix(mix(DK, MG, ss(lip, 0.45, s)), HL, ss(0.35, 0.9, s) * 0.6)
        c = mix(c, BRZ, ss(lip + 0.16, lip + 0.02, s) * 0.6)
        return mix(UNDER, c, ss(lip - 0.04, lip + 0.02, s))
    return col

def root(b, shell, path, r0, r1, bone_, lift=0.012):
    """A root creeping over a shell along [(u, phi), ...]."""
    pts = [shell.pt(u, phi, lift) for u, phi in path]
    k = 3 * len(pts)
    b.tube(pts, [r0 + (r1 - r0) * i / (len(pts) - 1) for i in range(len(pts))], bone_,
           lambda t, th, co: mix(ROOT, mix(JOINT, TAN, 0.35), 0.5 + 0.5 * sin(th)), n=6, k=k, mat=HORN, capk=1.5)

def gem(b, shell, u, phi, r, bone_):
    b.spot(shell.pt(u, phi, 0.004), shell.nrm(u, phi), r, bone_, color=AMB, ring=ROOT, mat=AMBERM)

# ------------------------------------------------------------------ body: elytra and pronotum
def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.5, 0, 0.85), (0.5, 0, 0.85), 'root')
    ELY.tube(b, 'body', plate(ELY_LIP), m=30, n=44, capk=0.4,
             mod=lambda t, th: 1.0 if sin(th) > ELY_LIP else 0.68,
             mat=lambda t, th: CHITIN if sin(th) > ELY_LIP else BELLYM)
    PRO.tube(b, 'body', plate(PRO_LIP), m=22, n=44, capk=0.3,
             mod=lambda t, th: 1.0 if sin(th) > PRO_LIP else 0.68,
             mat=lambda t, th: CHITIN if sin(th) > PRO_LIP else BELLYM)
    # ribbed underbody between the legs
    b.tube([(-0.5, 0, 0.68), (-0.1, 0, 0.66), (0.6, 0, 0.66), (1.12, 0, 0.72)], [(0.36, 0.18), (0.46, 0.2), (0.46, 0.2), (0.3, 0.16)],
           'body', lambda t, th, co: mix(UNDER, JOINT, 0.3 + 0.5 * sin(t * pi * 9) ** 2), k=28, n=20, e=2.6, mat=BELLYM,
           mod=lambda t, th: 1 + 0.05 * sin(t * pi * 9) ** 2)
    # keel along the suture and the raised rear collar of the pronotum
    ridge = lambda t, th, co: mix(mix(DK, MG, 0.5), BRZ, ss(0.3, 0.95, abs(cos(th))) * 0.7)
    b.tube([ELY.pt(u, 0, 0.0) for u in (0.04, 0.2, 0.4, 0.6, 0.8, 0.93)], [(0.05, 0.03), (0.075, 0.045), (0.07, 0.045), (0.06, 0.04), (0.045, 0.03), (0.02, 0.015)],
           'body', ridge, k=20, n=10, e=2.6)
    us = [-90 + 180 * i / 24 for i in range(25)]
    b.tube([PRO.pt(0.045, a, 0.0) for a in us], [(0.10, 0.05 * (0.5 + 0.5 * cos(radians(a)) ** 0.5)) for a in us], 'body',
           lambda t, th, co: mix(mix(MG, HL, 0.4), BRZ, ss(0.4, 0.95, abs(cos(th))) * 0.7), n=10, e=2.8,
           up=(1, 0, 0))
    for s in (1, -1):
        b.side = s
        # raised rim along the lower edge of each shell
        rimc = lambda t, th, co: mix(BRZ, mix(DK, MG, 0.4), 0.5 + 0.5 * sin(th))
        ph = 90 + degrees(asin(-ELY_LIP)) - 1
        b.tube([ELY.pt(u, ph, 0.0) for u in (0.02, 0.2, 0.4, 0.6, 0.75, 0.86, 0.94)], [0.04, 0.048, 0.048, 0.045, 0.04, 0.032, 0.02], 'body', rimc,
               k=24, n=8, e=2.6)
        ph = 90 + degrees(asin(-PRO_LIP)) - 1
        b.tube([PRO.pt(u, ph, 0.0) for u in (0.03, 0.25, 0.5, 0.75, 0.93)], [0.045, 0.055, 0.055, 0.05, 0.03], 'body', rimc, k=20, n=8, e=2.6)
        # pointed cheek plate under the front corner of the pronotum
        b.tube([PRO.pt(0.55, 112, -0.03), PRO.pt(0.78, 110, 0.0), PRO.pt(0.99, 104, 0.03) + V((0.10, 0, -0.03))],
               [(0.13, 0.035), (0.12, 0.04), (0.02, 0.012)], 'body', rim(mix(DK, MG, 0.5), BRZ, 0.5), up=(0, 1, 0.2), k=10, n=10, e=2.6)
        # roots creeping over the armour
        root(b, ELY, [(0.02, 62), (0.14, 50), (0.3, 44), (0.46, 30), (0.62, 24), (0.78, 12)], 0.034, 0.012, 'body')
        root(b, ELY, [(0.3, 44), (0.4, 54), (0.52, 60), (0.66, 58), (0.76, 66)], 0.024, 0.008, 'body')
        root(b, ELY, [(0.05, 20), (0.16, 14), (0.3, 20), (0.42, 12), (0.5, 4)], 0.028, 0.01, 'body')
        root(b, ELY, [(0.16, 14), (0.2, 30), (0.3, 34)], 0.02, 0.008, 'body')
        root(b, ELY, [(0.46, 30), (0.56, 40), (0.7, 40), (0.84, 48)], 0.02, 0.007, 'body')
        root(b, ELY, [(0.1, 86), (0.24, 78), (0.36, 82), (0.5, 76)], 0.024, 0.008, 'body')
        root(b, PRO, [(0.0, 60), (0.16, 52), (0.34, 58), (0.52, 48), (0.72, 54), (0.9, 46)], 0.032, 0.01, 'body')
        root(b, PRO, [(0.34, 58), (0.44, 72), (0.6, 80), (0.74, 76)], 0.022, 0.008, 'body')
        root(b, PRO, [(0.0, 26), (0.14, 30), (0.3, 22), (0.44, 30), (0.52, 48)], 0.026, 0.01, 'body')
        root(b, PRO, [(0.16, 52), (0.2, 74), (0.3, 86)], 0.02, 0.007, 'body')
        gem(b, ELY, 0.13, 34, 0.05, 'body')
        gem(b, ELY, 0.5, 20, 0.032, 'body')
        gem(b, ELY, 0.66, 48, 0.026, 'body')
        gem(b, PRO, 0.42, 44, 0.045, 'body')
        gem(b, PRO, 0.68, 66, 0.03, 'body')
        gem(b, PRO, 0.24, 68, 0.024, 'body')
        # sprouting leaves on the back
        p = ELY.pt(0.36, 10)
        b.leaf(p, p + V((-0.10, 0.03, 0.16)), 0.05, 'body', (0.6, 0.5, 0.4), 4)
        p = ELY.pt(0.62, 30)
        b.leaf(p, p + V((-0.13, 0.08, 0.10)), 0.045, 'body', (0.3, 0.3, 0.9), 4)
    b.side = 1
    # thoracic horn: a broad hooked blade growing forward out of the pronotum
    hcol = lambda t, th, co: mix(mix(mix(MG, HORN_M, ss(0.0, 0.3, t)), HORN_D, ss(-0.5, 0.6, -sin(th)) * 0.7), HORN_L, ss(0.8, 1.0, t) * 0.6)
    b.tube([(0.46, 0, 1.28), (0.85, 0, 1.47), (1.16, 0, 1.56), (1.44, 0, 1.66), (1.64, 0, 1.88)],
           [(0.48, 0.32), (0.36, 0.22), (0.23, 0.14), (0.12, 0.09), (0.006, 0.006)], 'body', hcol, k=22, n=18, e=2.2, capk=2.0,
           mat=lambda t, th: HORNS if t > 0.3 else CHITIN)

# ------------------------------------------------------------------ abdomen: the acid sac
G, GH, GA, GB = V((-0.75, 0, 0.92)), 0.68, 0.72, 0.50
CELL_R, CELL_C = 8, 16

def cellv(t, th):
    r = t * CELL_R
    row = int(r)
    cu = (th / (2 * pi) * CELL_C + 0.5 * (row % 2)) % 1.0
    return (sin(pi * (r - row)) * sin(pi * cu)) ** 0.4

def sac_ring(t):
    """Centre and radii of the sac at t = 0 (front) .. 1 (rear tip)."""
    a = pi * t
    w = sin(a) ** 0.8
    return V((G.x + GH * cos(a), 0, G.z + 0.03 * sin(a))), GA * w, GB * w

def tergite(b, t0, t1, lim, lift=0.045):
    """An armour band on the sac's back between t0 and t1, reaching down the flank to sin(th) = lim."""
    m = 9
    ts = [t0 + (t1 - t0) * i / (m - 1) for i in range(m)]
    pts, rad = [], []
    for i, t in enumerate(ts):
        c, a, r = sac_ring(t)
        k = lift * (0.35 + 0.65 * i / (m - 1)) if i < m - 1 else -0.01    # swells to its rear lip, then tucks in
        pts.append(c); rad.append((a + k, r + k))

    def col(t, th, co):
        c = mix(mix(DK, MG, 0.3 + 0.5 * ss(lim, 1.0, sin(th))), HL, ss(0.7, 1.0, t) * 0.4)
        return mix(c, BRZ, ss(lim + 0.14, lim + 0.02, sin(th)) * 0.6)
    b.tube(pts, rad, 'abd', col, n=40, e=2.0, capk=0.1, up=Z, mod=lambda t, th: 1.0 if sin(th) > lim else 0.86)

def build_abdomen(b):
    b.side = 1
    bone('abd', (-0.35, 0, 0.92), (-1.43, 0, 0.92), 'body')
    k = 37
    ts = [(i + 0.5) / k for i in range(k)]

    def scol(t, th, co):
        v = cellv(t, th)
        c = mix(SAC, SAC_L, ss(-0.6, 0.5, sin(th)) * v)
        return mix(SAC_D, c, ss(0.25, 0.8, v))
    rings = [sac_ring(t) for t in ts]
    b.tube([r[0] for r in rings], [r[1:] for r in rings], 'abd', scol, n=64, mat=SACM, capk=0.3, up=Z,
           mod=lambda t, th: 0.975 + 0.035 * cellv(t, th))
    tergite(b, 0.42, 0.62, 0.50)
    tergite(b, 0.58, 0.76, 0.20)
    tergite(b, 0.72, 0.88, -0.25)
    tergite(b, 0.85, 0.985, -2.0, lift=0.035)
    for s in (1, -1):
        b.side = s
        for t, lim in ((0.61, 0.50), (0.75, 0.20), (0.87, -0.25)):
            c, a, r = sac_ring(t)
            th = asin(lim) + 0.12
            p = c + V((0, (a + 0.03) * cos(th), (r + 0.03) * sin(th)))
            b.spine(p, p + V((-0.13, 0.07 * cos(th), -0.02)), 0.04, 'abd', c0=MG, c1=JOINT)
        c, a, r = sac_ring(0.83)
        b.spine(c + V((0, a * 0.5, r * 0.86)), c + V((-0.16, a * 0.5, r * 0.86 + 0.04)), 0.04, 'abd', c0=MG, c1=JOINT)
    b.side = 1
    b.spine(G + V((-GH + 0.03, 0, 0.0)), G + V((-GH - 0.14, 0, 0.02)), 0.05, 'abd', c0=MG, c1=JOINT)

# ------------------------------------------------------------------ head and horn
HO = V((0.16, 0, 0.02))     # where the head sits relative to the first layout
H0, H1 = V((0.96, 0, 0.74)) + HO, V((1.36, 0, 0.60)) + HO
MOUTH = V((1.42, 0, 0.55)) + HO
STEM = [V(p) + HO for p in ((1.14, 0, 0.82), (1.46, 0, 0.80), (1.72, 0, 0.96), (1.82, 0, 1.26), (1.79, 0, 1.52))]

def build_head(b):
    b.side = 1
    bone('head', H0, H1, 'body')
    hd = (H1 - H0).normalized()
    F = V((-hd.z, 0, hd.x))

    def hcol(t, th, co):
        c = mix(mix(UNDER, DK, ss(-0.7, -0.1, sin(th))), MG, ss(0.0, 0.9, sin(th)))
        return mix(c, JOINT, ss(0.85, 1.0, t) * 0.6)
    b.tube([H0 - hd * 0.12, H0.lerp(H1, 0.3), H0.lerp(H1, 0.7), H1], [(0.26, 0.22), (0.27, 0.21), (0.22, 0.17), (0.13, 0.10)], 'head', hcol,
           up=F, k=14, n=20, e=2.6)
    b.blob(H0.lerp(H1, 0.85) + F * 0.09, hd * 0.10, 0.13, 0.05, 'head', rim(MG, BRZ, 0.5), up=F, e=3.0, k=8)   # clypeus
    # the forked head horn: a long stem sweeping forward and up, two prongs and a spur on the inner curve
    def stemcol(t, th, co):
        c = mix(mix(MG, HORN_M, ss(0.0, 0.25, t)), HORN_D, ss(0.3, -0.6, sin(th)) * 0.75)
        return mix(c, HORN_L, ss(0.5, 1.0, sin(th)) * 0.35)
    fine = cr(STEM, 41)
    p = fine[19] + V((-0.09, 0, 0.06))
    b.spine(p, p + V((-0.22, 0, 0.22)), 0.08, 'head', c0=HORN_M, c1=HORN_L, mid=p + V((-0.07, 0, 0.13)), mat=HORNS)
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        # each half of the horn is one tube: the shared stem (the halves overlap), then its own prong
        path = [p + V((0, 0.035, 0)) for p in STEM] + [STEM[-1] + V(o) for o in ((0.0, 0.16, 0.20), (-0.02, 0.26, 0.42), (-0.08, 0.27, 0.70))]
        b.tube(path, [(0.20, 0.16), (0.17, 0.14), (0.145, 0.125), (0.135, 0.105), (0.125, 0.09), (0.10, 0.08), (0.07, 0.06), (0.006, 0.006)],
               'head', stemcol, up=(-1, 0, 0.35), k=34, n=12, e=2.3, capk=2.0, mat=lambda t, th: HORNS if t > 0.1 else CHITIN)
        b.spine(STEM[-1] + V((0, 0.16, 0.05)), STEM[-1] + V((0.05, 0.42, 0.16)), 0.06, 'head', c0=HORN_M, c1=HORN_L, mat=HORNS)
        # green compound eye in a dark socket
        ec = H0.lerp(H1, 0.42) + F * 0.05 + V((0, 0.225, 0))
        b.blob(ec, hd * 0.10, 0.055, 0.09, 'head', L(0.25, 0.95, 0.2), up=F, n=14, k=10, mat=EYE)
        b.blob(ec - V((0, 0.02, 0)), hd * 0.125, 0.05, 0.11, 'head', DK, up=F, n=12, k=8)
        # mandible
        MB, MT = V((1.33, 0.10, 0.56)) + HO, V((1.60, 0.02, 0.42)) + HO
        bone('mand' + sfx, MB, MT, 'head', s)
        b.tube([MB - V((0.04, 0, -0.01)), V((1.44, 0.14, 0.52)) + HO, V((1.55, 0.10, 0.46)) + HO, MT], [(0.06, 0.045), (0.055, 0.04), (0.04, 0.03), (0.005, 0.005)],
               'mand' + sfx, lambda t, th, co: mix(JOINT, mix(TAN, HORN_L, 0.5), ss(0.3, 1.0, t)), k=12, n=8, capk=2.0, mat=HORN)
        b.spine(V((1.47, 0.10, 0.50)) + HO, V((1.52, 0.03, 0.47)) + HO, 0.02, 'mand' + sfx, c0=JOINT, c1=TAN)
        # palps under the mouth
        b.tube([V(p) + HO for p in ((1.28, 0.07, 0.52), (1.36, 0.10, 0.42), (1.43, 0.08, 0.36))], [0.03, 0.024, 0.012], 'head', mix(JOINT, TAN, 0.3), n=6, k=7, mat=HORN)
        # short clubbed antenna
        A0, A1 = H0.lerp(H1, 0.75) + F * 0.08 + V((0, 0.14, 0)), V((1.50, 0.36, 0.72)) + HO
        bone('ant' + sfx, A0, A1, 'head', s)
        b.tube([A0, A0.lerp(A1, 0.5) + V((0, 0.02, 0.05)), A1], [0.022, 0.016, 0.02], 'ant' + sfx, JOINT, n=6, k=8, mat=HORN)
        for i in range(3):
            c = A1 + V((0.035 * i, 0.012 * i, -0.005 * i))
            b.blob(c, V((0.012, 0, 0)), 0.03, 0.055, 'ant' + sfx, mix(JOINT, AMBER, 0.3 + 0.2 * i), up=(0.2, 0.5, 1), k=5, n=8, mat=HORN)
    b.side = 1

# ------------------------------------------------------------------ acid cannons on the flanks
CR, CM = V((-0.30, 0.88, 1.30)), V((0.92, 0.98, 1.18))     # rear end and muzzle of the left cannon

def build_cannon(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    cn = 'cannon' + sfx
    bone(cn, CR, CM, 'body', s)
    d = (CM - CR).normalized()
    out = V((0, 1, 0.25)).normalized()
    out = (out - d * out.dot(d)).normalized()
    upc = d.cross(out)
    at = lambda f: CR.lerp(CM, f)
    # mounting bracket into the elytron, housing, barrel with collars, muzzle
    b.tube([at(0.22) - out * 0.22 - upc * 0.05, at(0.22) - out * 0.04], [(0.12, 0.09), (0.10, 0.08)], 'body', mix(STEEL_D, CANNON_G, 0.4), up=d, n=10, e=4, mat=METAL)
    hc = lambda t, th, co: mix(mix(CANNON_G, STEEL_D, ss(0.2, -0.8, sin(th)) * 0.7), STEEL, ss(0.9, 1.0, abs(cos(th * 2))) * 0.3)
    b.tube([at(0.0), at(0.02), at(0.2), at(0.40), at(0.43)], [(0.11, 0.13), (0.15, 0.18), (0.155, 0.185), (0.15, 0.17), (0.12, 0.13)], cn, hc,
           up=upc, n=24, e=7, mat=METAL, capk=0.1)
    b.tube([at(0.06) + upc * 0.19, at(0.30) + upc * 0.185], [(0.10, 0.05), (0.09, 0.045)], cn, mix(STEEL, CANNON_G, 0.3), up=upc, n=12, e=6, mat=METAL, capk=0.2)
    b.spine(at(0.2) + upc * 0.21, at(0.36) + upc * 0.36, 0.06, cn, c0=CANNON_G, c1=HORN_L, mat=METAL)             # sight fin
    bc = lambda t, th, co: mix(STEEL_D, STEEL, 0.35 + 0.65 * ss(-0.6, 0.8, sin(th)))
    b.seg(at(0.42), at(0.97), [(0, (0.105, 0.105)), (1, (0.095, 0.095))], 30, cn, bc, up=upc, n=14, mat=METAL,
          mod=lambda t, th: 1 + 0.16 * (ss(0.06, 0.02, abs(t - 0.14)) + ss(0.05, 0.02, abs(t - 0.55))), caps=(True, False))
    b.tube([at(0.93), at(0.95), at(1.0), at(1.0) - d * 0.001], [0.11, 0.13, 0.13, 0.08], cn, bc, up=upc, n=14, mat=METAL, caps=(True, False))
    b.tube([at(1.0), at(0.9)], [0.082, 0.06], cn, SAC, up=upc, n=12, mat=GLOW, caps=(False, True))                 # glowing bore
    # glowing acid line along the barrel and feed hoses looping back into the body
    b.tube([at(0.46) + out * 0.11, at(0.9) + out * 0.105], [0.028, 0.028], cn, LIME, n=6, mat=GLOW)
    a0 = at(0.08) + upc * 0.17
    b.tube([a0, a0 + upc * 0.16 - d * 0.04, a0 + upc * 0.22 - d * 0.20 - out * 0.05, a0 + upc * 0.10 - d * 0.34 - out * 0.12, a0 - upc * 0.06 - d * 0.30 - out * 0.2],
           [0.03] * 5, 'body', LIME, n=8, k=18, mat=GLOW)
    b.blob(a0, upc * 0.04, 0.045, 0.045, cn, STEEL, mat=METAL, k=5, n=8)
    a1 = at(0.3) - upc * 0.17
    b.tube([a1, a1 - upc * 0.14 + d * 0.02, a1 - upc * 0.20 - out * 0.12 - d * 0.02, a1 - upc * 0.10 - out * 0.24 - d * 0.06],
           [0.026] * 4, 'body', LIME, n=8, k=14, mat=GLOW)
    # acid dripping from the muzzle
    for p, ln in ((at(0.995) - upc * 0.11, 0.15), (at(0.96) - upc * 0.12 + out * 0.03, 0.07)):
        b.tube([p + Z * 0.02, p - Z * ln * 0.6, p - Z * ln], [0.012, 0.01, 0.02], cn, LIME, n=8, k=7, mat=GLOW, capk=1.0)

# ------------------------------------------------------------------ six armoured legs
LEGS = {'1': dict(hip=V((0.88, 0.40, 0.66)), ankle=V((1.22, 0.98, 0.11)), L1=0.50, L2=0.72, lift=0.16),
        '2': dict(hip=V((0.30, 0.46, 0.64)), ankle=V((0.26, 1.14, 0.11)), L1=0.52, L2=0.74, lift=0.17),
        '3': dict(hip=V((-0.20, 0.46, 0.64)), ankle=V((-0.80, 1.06, 0.11)), L1=0.56, L2=0.80, lift=0.17)}
LW = 1.4     # leg thickness
TARSUS, TOE_DROP = 0.24, asin(0.04 / 0.24)
POLE = V((0, 0.5, 1))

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
    fd, td = (K - H).normalized(), (A - K).normalized()
    b.tube([(H.x, 0.20, 0.70), H], [0.16, 0.13], 'body', lambda t, th, co: mix(UNDER, JOINT, t), up=(1, 0, 0), k=5)
    b.blob(H, fd * 0.09, 0.115, 0.115, fe, JOINT, up=nrm)

    def fcol(t, th, co):
        c = mix(DK, mix(MG, HL, 0.3), ss(-0.4, 1.0, (co - H.lerp(K, t)).normalized().z))
        return mix(c, JOINT, max(ss(0.08, 0.0, t), ss(0.9, 1.0, t)))
    b.seg(H, K, [(0, (0.085 * LW, 0.09 * LW)), (0.35, (0.125 * LW, 0.14 * LW)), (0.85, (0.10 * LW, 0.115 * LW)), (1, (0.10 * LW, 0.10 * LW))], 12, fe, fcol, up=nrm, n=14, e=3.0)
    # knee: brown joint ball under a pointed armour cap with an amber gem
    b.blob(K, fd * 0.08, 0.13, 0.13, ti, mix(JOINT, AMBER, 0.25), up=nrm)
    kout = (fd - td).normalized()
    b.tube([K + kout * 0.08 - td * 0.12, K + kout * 0.14 + td * 0.06, K + kout * 0.10 + td * 0.34],
           [(0.14, 0.04), (0.16, 0.055), (0.06, 0.025)], ti, rim(mix(DK, MG, 0.6), BRZ, 0.5), up=kout, k=10, n=10, e=2.6, capk=1.2)
    b.spot(K + kout * 0.195 + td * 0.07, kout, 0.055, ti, color=AMB, ring=ROOT, mat=AMBERM)
    tk = [(t_, (a_ * LW, b_ * LW)) for t_, (a_, b_) in ((0, (0.095, 0.095)), (0.3, (0.115, 0.125)), (0.66, (0.095, 0.10)), (0.74, (0.115, 0.12)), (0.9, (0.12, 0.125)), (1, (0.08, 0.08)))]

    def tcol(t, th, co):
        c = mix(mix(DK, MG, 0.8 - 0.4 * t), HL, 0.25 * ss(0.4, 0.0, t))
        return mix(c, JOINT, max(ss(0.62, 0.68, t) * ss(0.76, 0.70, t) * 0.8, ss(0.93, 1.0, t)))
    b.seg(K, A, tk, 22, ti, tcol, up=nrm, n=12, e=3.2)
    back = nrm.cross(td)
    for t, ln in ((0.72, 0.13), (0.9, 0.11)):
        for d_ in (-back, nrm * s, -nrm * s) if t > 0.8 else (-back,):
            p = K.lerp(A, t) + d_ * 0.12
            b.spine(p, p + d_ * ln + td * 0.08, 0.035, ti, c0=MG, c1=JOINT)
    # a root winding down the shin
    b.tube([K.lerp(A, f) + (nrm * cos(a) + back * sin(a)) * (keyed(tk, f)[0] + 0.012) for f, a in ((0.12, 0.3), (0.3, 1.2), (0.5, 2.0), (0.64, 2.9))],
           [0.022, 0.02, 0.016, 0.008], ti, ROOT, n=6, k=14, mat=HORN)
    # foot: two thick tarsal plates and three claws
    d = (T - A).normalized()
    b.blob(A, td * 0.05, 0.10, 0.10, ta, JOINT)
    for f0, f1, r in ((0.0, 0.55, 0.105), (0.45, 1.0, 0.095)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [(r * 0.75, r * 0.6), (r * 1.15, r * 0.8)], ta,
               lambda t, th, co: mix(mix(DK, MG, 0.5), JOINT, ss(0.3, -0.6, sin(th))), up=Z, k=5, n=10, capk=0.5, e=2.6)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.20), (-1, 0.20), (0, 0.24)):
        b.spine(T - d * 0.03 + sd * sg * 0.045, T + d * ln - Z * 0.035 + sd * sg * 0.14, 0.042, ta, c0=JOINT, c1=TAN,
                mid=T + d * ln * 0.5 + Z * 0.05 + sd * sg * 0.09)

def build(b):
    build_body(b)
    build_abdomen(b)
    build_head(b)
    for s in (1, -1):
        build_cannon(b, s)
        for kind in '123':
            build_leg(b, s, kind)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.36, 0.62
# alternating tripods: front and hind of one side step with the middle leg of the other
PHASE = {('1', 1): 0.0, ('2', -1): 0.04, ('3', 1): 0.08, ('1', -1): 0.5, ('2', 1): 0.54, ('3', -1): 0.58}

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'], s=s, droop=30))
    return out

def walk(f):
    """A heavy tripod walk: the body rolls toward the tripod that carries it and dips twice per cycle."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    yaw = radians(1.6) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(radians(2.2) * sin(w + 0.4)) @ Ry(radians(1.0) * sin(2 * w + 0.3)),
                 (0, 0.014 * sin(w), 0.022 * cos(2 * w + 0.9))),
        'abd': (Rz(-radians(2.5) * sin(w - 0.9)) @ Ry(radians(2.5) * sin(2 * w - 0.6)),),
        'head': (Rz(-1.2 * yaw) @ Ry(radians(3.0) * sin(2 * w - 0.9)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['ant' + sfx] = (Ry(radians(9) * sin(w - 1.0 + o)) @ Rz(s * radians(6) * sin(2 * w - 0.4)),)
        fk['mand' + sfx] = (Rz(s * radians(4.0) * (0.5 + 0.5 * sin(2 * w))),)
        fk['cannon' + sfx] = (Ry(radians(1.8) * sin(2 * w - 1.4)),)       # the guns nod a little after each footfall
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

FIRE = 9.0      # pose frame at which the globule leaves the mouth

def attack(f):
    """Acid Saliva: the beetle braces, sinking back on planted feet with the horn rearing up and the sac swelling
    (frames 0-7), snaps forward and down with the jaws wide and spits at 9, then settles to rest at 24."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -9, 's'), (9.5, 6, 'i'), (13, 3.5, 'o'), (18, -1.0, 's')]))),
                 (c([(7, -0.18, 's'), (9.5, 0.16, 'i'), (13, 0.10, 'o')]), 0, c([(7, -0.06, 's'), (9.5, 0.01, 'i'), (13, -0.04, 'o')]))),
        'abd': (Ry(d(c([(7, -5, 's'), (10, 7, 'i'), (14, -3, 'o'), (19, 1, 's')]))),),
        'head': (Ry(d(c([(7, -22, 's'), (9.5, 10, 'i'), (12, 6, 'o'), (17, -2, 's')]))),),
    }
    # the sac shortens and bulges as the pressure builds, squeezes long on the spit, wobbles out
    scales = {'abd': 1 + c([(7, -0.10, 's'), (9.5, 0.09, 'i'), (13, -0.04, 'o'), (17, 0.02, 's'), (21, 0, 's')])}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['mand' + sfx] = (Rz(s * d(c([(6, 10, 's'), (9, 46, 'i'), (12, 38, 's'), (16, -5, 's'), (20, 0, 's')])))
                            @ Ry(d(c([(9, 14, 'i'), (12, 10, 's'), (16, 0, 's')]))),)
        fk['ant' + sfx] = (Ry(d(c([(7, -18, 's'), (10, 22, 'i'), (15, -8, 's'), (20, 2, 's')], 1.0))),)
        fk['cannon' + sfx] = (Ry(d(c([(7, 3, 's'), (10, -5, 'i'), (14, 2, 'o'), (19, 0, 's')], 1.0))),)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
_shot = []
SPEED = 0.34    # globule travel per frame

def shot():
    """Mouth point and spitting direction at the frame the globule leaves (read from the posed rig)."""
    if not _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(FIRE) + 1)
        arm = bpy.data.objects[UNIT['slug'] + 'Rig']
        m = arm.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()
        p = m @ (MOUTH + V((0.10, 0, 0.0)))
        dr = (m.to_3x3() @ V((1, 0, 0.10))).normalized()
        _shot.extend((p, dr))
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot

def glob(ang, half, lead=0.0):
    """One blade of the flying globule: from the rim (dim) to the line of flight (bright), which arcs down a
    little. Several blades around the axis, the smaller ones leading, make a round-nosed comet."""
    def seg(fr):
        m, dr = shot()
        t = max(0.0, fr - (FIRE + 1))
        p = m + dr * (0.06 + lead + SPEED * t) - Z * 0.004 * t * t
        side = dr.cross(Z).normalized()
        a = (side * cos(ang) + side.cross(dr) * sin(ang)) * half * (0.55 + 0.45 * min(1.0, t / 1.5))
        return p + a, p
    return seg

def burst(across, half):
    """The spray at the mouth: a cone opening out of the jaws over two frames."""
    def seg(fr):
        m, dr = shot()
        u = max(0.0, min(1.0, (fr - (FIRE + 1)) / 2.0))
        a = (V(across) - dr * V(across).dot(dr)).normalized() * half * (0.2 + 1.1 * sin(pi * min(u * 1.1, 1.0)))
        p = m + dr * (0.02 + 0.5 * u)
        return p - a, p + a
    return seg

def fx_trails():
    out = []
    t0 = FIRE + 1
    # the windows open before the spit, with the segment still resting at the mouth, so the ribbons have their
    # full width and brightness from the mouth on (the kit dims the first and last samples of a trail)
    for across in ((0, 0, 1), (0, 1, 0)):
        out.append(dict(seg=burst(across, 0.34), window=(t0 - 1.5, t0 + 2.0), reach=1.0, sparks=0.045 if across[2] else 0, fade=3.0,
                        spark_size=1.5))
    for i in range(6):
        ang = pi * i / 3
        if i % 3 == 0:
            out.append(dict(seg=glob(ang + 0.5, 0.06), window=(t0 - 6, t0 + 9), reach=1.0, sparks=0.10 if i == 0 else 0, fade=6.5,
                            spark_size=1.3))                                                     # the long thin tail
        for half, lead in ((0.21, 0.0), (0.15, 0.09), (0.08, 0.16)):
            out.append(dict(seg=glob(ang, half, lead), window=(t0 - 6, t0 + 9), reach=1.0, sparks=0, fade=1.4, color=(0.55, 1.0, 0.25)))
    return out

UNIT = dict(
    slug='rhino_beetle',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/rhino_beetle_idle.png',
    describe='a giant armoured green rhinoceros beetle with a tall forked horn, two acid cannons mounted on its flanks and a glowing green acid-sac abdomen',
    paint_style='glossy teal-green iridescent chitin armour plates overgrown with brown roots and moss, dark purple-brown horns, amber gem spots, a translucent glowing lime-green honeycomb acid sac as abdomen under dark green armour bands, grey-metal acid cannons with glowing green tubes, brown leg joints and claws.',
    build=build,
    materials=MATS,
    limb_bones=('l1', 'l2', 'l3', 'cannon'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=(0.20, 1.0, 0.10), trails=fx_trails()),
)
run(UNIT, __file__)
