"""Bombardier Rhino-Beetle / rhino_beetle (sylvan_swarm). Run: ../kit/unit.sh rhino_beetle stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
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
] + EARTH_MATS
SACM, AMBERM, METAL, HORNS = 6, 7, 8, 9
EARTH = (10, 11, 12)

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
    if mode_geometry():
        with extras(b):
            heap(b, MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, peak=MOUND_PEAK, seed=5, clod=0.13)

# ------------------------------------------------------------------ burrowed mode: the earth (world units)
HEAP_PROF = [(0.0, 1.00), (0.22, 0.93), (0.50, 0.72), (0.78, 0.44), (1.0, 0.16)]

def heap(b, c, rx, ry, h, mats, peak=(0.0, 0.0), seed=1, k=1.0, parent='root', clod=0.10):
    """A rough heap of loose earth around the ground point c: radii rx (along X), ry, height h, its top shifted
    by `peak`. The lobed main heap with nine big and six small clumps sits on the bone 'mound', two flank humps
    and three pebbles on 'mound2' (so that a wave can run through the heap), three loose clods of size `clod` on
    the bones CLODS, resting on the rim. The clumps take the three earth materials at random. World units; k
    rescales for a Builder that scales its vertices. 396 vertices. Bone heads are 0.04 below the ground: a
    hidden part is out of sight; in bone space the height is the second scale value."""
    import random
    rng = random.Random(seed)
    c, pk = V(c), V((peak[0], peak[1], 0))
    earth, light, dark = mats
    for nm in ('mound', 'mound2'):
        bone(nm, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), parent)
    m, n = len(HEAP_PROF), 14
    p1, p2, p3 = (rng.uniform(0, 6.28) for _ in range(3))
    thp = atan2(pk.x, pk.y)
    jit = [[rng.uniform(-1, 1) for _ in range(n)] for _ in range(m)]

    def lump(t, th):
        i, j = round(t * (m - 1)), round(th * n / (2 * pi)) % n
        lean = min(0.6, pk.length * t / ((rx + ry) / 2 * HEAP_PROF[i][1])) * cos(th - thp)   # the rings lean toward the peak
        return (1 + 0.11 * sin(2 * th + p1) + 0.09 * sin(3 * th + p2 + 2 * t) + 0.06 * sin(5 * th + p3 - 3 * t) + 0.13 * jit[i][j]) * (1 + lean)
    b.tube([(c + V((0, 0, -0.14 + (h + 0.14) * t))) * k for t, _ in HEAP_PROF], [(ry * r * k, rx * r * k) for _, r in HEAP_PROF],
           'mound', (0.3, 0.2, 0.1), n=n, up=(1, 0, 0), capk=0.5, caps=(False, True),
           mat=earth, mod=lump)

    def surf(r):   # height and centre shift of the heap at relative radius r
        for (t0, r0), (t1, r1) in zip(HEAP_PROF, HEAP_PROF[1:]):
            if r1 <= r <= r0:
                t = t0 + (t1 - t0) * (r0 - r) / (r0 - r1)
                return h * t, pk * t
        return h, pk
    R = (rx + ry) / 2

    def chunk(name, p, s, n=5, kk=3, mat=None):
        ax = V((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.4, 0.4))).normalized()
        b.blob(p * k, ax * s * 1.25 * k, s * k, s * rng.uniform(0.65, 0.9) * k, name, (0.4, 0.3, 0.2), n=n, k=kk,
               mat=rng.choice((earth, light, light, dark)) if mat is None else mat, e=3.4)
    a0 = rng.uniform(0, 6.28)
    for i in range(2):      # flank humps: they break the round footprint
        a = a0 + pi * i + rng.uniform(-0.5, 0.5)
        s = R * rng.uniform(0.30, 0.38)
        p = c + V((rx * 0.72 * cos(a), ry * 0.72 * sin(a), h * 0.2))
        b.blob(p * k, V((-sin(a), cos(a), 0)) * s * 1.2 * k, s * 0.9 * k, h * rng.uniform(0.50, 0.62) * k, 'mound2', (0.3, 0.2, 0.1),
               up=(0, 0, 1), n=8, k=3, mat=earth if i else dark, e=2.4)
    for i in range(15):     # clumps on the heap: nine big ones, six small ones between them
        big = i < 9
        a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / (9 if big else 6) + (0.0 if big else 0.4)
        r = rng.uniform(0.25, 0.88) if big else rng.uniform(0.10, 0.70)
        z, sh = surf(r)
        s = R * (rng.uniform(0.11, 0.20) * (0.7 + 0.5 * r) if big else rng.uniform(0.065, 0.095))
        chunk('mound', c + sh + V((rx * r * cos(a), ry * r * sin(a), z + s * 0.2)), s, *((5, 3) if big else (4, 2)))
    for i in range(3):      # pebbles beside it
        a = rng.uniform(0, 2 * pi)
        s = R * rng.uniform(0.045, 0.07)
        chunk('mound2', c + V((rx * 1.10 * cos(a), ry * 1.10 * sin(a), s * 0.3)), s, 4, 2)
    for i, nm in enumerate(CLODS):
        a = 2 * pi * (i + rng.uniform(-0.2, 0.2)) / len(CLODS) + 0.9
        p = c + V((rx * 1.05 * cos(a), ry * 1.05 * sin(a), -0.04))
        bone(nm, p, p + V((0, 0, 0.2)), parent)
        chunk(nm, p, clod * rng.uniform(0.8, 1.2), 4, 2, mat=(earth, light, dark)[i % 3])

def earth(fk, scales, grow, height=None, wave=0.0, tilt=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is its relative
    height (default: grow); wave swells the flank humps against the main heap; tilt is a rotation of the heap."""
    for nm, sg in (('mound', 1.0), ('mound2', -1.0)):
        fk[nm] = (tilt if tilt is not None and nm == 'mound' else Matrix.Identity(4), (0, 0, 0))
        if grow <= 0:
            scales[nm] = HIDE
        else:
            r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
            hh = max(0.02, grow if height is None else height)
            scales[nm] = (r * (1 + 0.5 * sg * wave), hh * (1 + sg * wave), r * (1 + 0.5 * sg * wave))

def fling(fk, scales, name, f, launch, flight, p0, p1=None, apex=0.5, spin=5.0):
    """Keys the clod bone `name` for frame f: in the air from `launch` for `flight` frames on its way from p0 to
    p1 (default: its resting place), shrinking to nothing as it lands; hidden before and after."""
    u = (f - launch) / flight
    head = unitkit.BONES[name][0]
    if 0.0 <= u < 1.0:
        kk = max(HIDE[0], min(1.0, u / 0.12, (1.0 - u) / 0.18))
        fk[name] = (Matrix.Rotation(spin * u, 4, 'X') @ Matrix.Rotation(0.7 * spin * u, 4, 'Y'),
                    toss(p0, head if p1 is None else p1, apex, u) - head)
        scales[name] = (kk, kk, kk)
    else:
        fk[name] = (Matrix.Identity(4), (0, 0, 0))
        scales[name] = HIDE

def no_clods(fk, scales):
    for nm in CLODS:
        fling(fk, scales, nm, 0, -99, 1, (0, 0, 0))

MOUND_C, MOUND_R, MOUND_H, MOUND_PEAK = V((-0.06, 0, 0)), (1.74, 1.42), 0.76, (0.45, 0.06)
CLODS = ['clod1', 'clod2', 'clod3']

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

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Breathing loop that starts and ends exactly in the rest pose: the body rises and the acid sac swells, the
    head and horn sway slowly, the antennae feel about and the jaws open once."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    fk = {'body': (Ry(d(0.6) * sin(w)), (0, 0, 0.014 * sin(w))),
          'abd': (Ry(d(1.2) * osc(w, 0.8)),),
          'head': (Rz(d(2.2) * sin(w)) @ Ry(d(1.6) * osc(w, 1.1)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.3
        fk['ant' + sfx] = (Ry(d(9) * osc(2 * w, o)) @ Rz(s * d(6) * osc(w, o + 0.6)),)
        fk['mand' + sfx] = (Rz(s * d(9) * (0.5 - 0.5 * cos(w)) ** 2),)
        fk['cannon' + sfx] = (Ry(d(1.2) * osc(w, 1.6 + o)),)
    return fk, planted, {'abd': 1 - 0.025 * sin(w)}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the body lies SINK lower and nose down, the head tipped back,
# so that only the rear of the back with the acid sac and the tips of the horns stand out of the heap.
SINK, NOSE, HEAD_UP = 1.00, 7.0, 32.0
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES, BWALK_FRAMES, BATTACK_FRAMES = 36, 30, 48, 24, 24
BTRAVEL = 0.40
CLOD_FROM = [MOUND_C + V((0.6 * cos(a), 0.5 * sin(a), 0.15)) for a in (0.8, 2.9, 4.9)]

def burrowed(u, churn=0.0, w=0.0, lift=0.0, yaw=0.0, pitch=0.0, fwd=0.0, roll=0.0, head=0.0, hyaw=0.0, jaw=0.0):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). churn (0..1) makes the legs dig with
    phase w; lift, fwd, and yaw, pitch, roll (degrees) move the body on top; head (degrees, positive = horn
    forward and down) and hyaw turn the head, jaw (degrees) opens the mandibles."""
    d = radians
    fk = {'body': (Rz(d(yaw)) @ Rx(d(roll)) @ Ry(d(NOSE * u + pitch)), (fwd, 0, lift - SINK * u)),
          'abd': (Ry(d(-8.0 * u)),),
          'head': (Rz(d(hyaw)) @ Ry(d(head - HEAD_UP * u)),)}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['ant' + sfx] = (Ry(d(30 * u + 12 * churn * sin(w + o))),)
        fk['mand' + sfx] = (Rz(s * d(jaw + 12 * churn * (0.5 + 0.5 * sin(2 * w + o)))),)
        # the cannons draw in against the flanks once they are under the earth
        fk['cannon' + sfx] = (Ry(d(10 * u)), (0, -s * 0.22 * u * u, -0.30 * u * u))

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        pull = (lg['H0'] - lg['A0']) * 0.40 * u   # the feet fold in under the body
        off = V((pull.x, pull.y, -1.0 * u)) + churn * V((0.14 * sin(ph), 0, 0.14 * max(0.0, cos(ph)) * (1 - u)))
        return off, 0.0
    return fk, foot, {}

def burrowed_enter(f):
    """From the rest pose: the beetle rears a little, digs with churning legs and sinks nose first, shaking, while
    the heap spreads and rises and three clods fly up; it ends in the burrowed pose and holds."""
    u = curve([(4, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (5, 1, 's'), (23, 1, 's'), (32, 0, 's')], f)
    lift = curve([(0, 0, 's'), (4, 0.07, 's'), (12, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=3.5 * churn * sin(2 * pi * f / 5),
                                roll=2.0 * churn * sin(2 * pi * f / 5 + 1.3),
                                pitch=curve([(0, 0, 's'), (4, -4, 's'), (13, 3, 's'), (30, 0, 's')], f),
                                head=curve([(0, 0, 's'), (4, -8, 's'), (14, 6, 's'), (31, 0, 's')], f))
    earth(fk, scales, curve([(3, 0, 's'), (27, 1, 'o')], f), curve([(3, 0, 's'), (20, 0.75, 's'), (27, 1.08, 's'), (33, 1, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 6 + 6 * i, 10, CLOD_FROM[i], apex=0.8 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the back heaves slowly under the earth, the sac pulses and the horn stirs."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.016 * sin(w), pitch=0.6 * sin(w), hyaw=2.5 * osc(w, 0.9), head=1.5 * osc(2 * w, 0.4))
    scales['abd'] = 1 - 0.03 * sin(w)
    earth(fk, scales, 1.0, 1.0 + 0.025 * sin(w))
    no_clods(fk, scales)
    return fk, foot, scales

def burrowed_walk(f):
    """A moving heap: the earth swells and rocks as a low wave runs through it, the back and the horn roll with
    it, and clods tumble off the front and are left behind."""
    w = 2 * pi * f / BWALK_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.03 * sin(2 * w), pitch=1.8 * sin(2 * w + 0.9), roll=2.2 * sin(w), yaw=1.5 * sin(w + 0.7),
                                hyaw=3.0 * sin(w - 0.8), head=3.0 * sin(2 * w - 0.5))
    earth(fk, scales, 1.0, 1.0 + 0.07 * sin(2 * w + 0.5), wave=0.07 * sin(2 * w - 1.2),
          tilt=Ry(radians(1.5) * sin(2 * w)) @ Rx(radians(1.2) * sin(w)))
    for i, nm in enumerate(CLODS):
        a = (0.5, -0.6, 0.1)[i]
        p0 = MOUND_C + V((1.0 * cos(a), 0.9 * sin(a), 0.45))
        fling(fk, scales, nm, f, 1 + 7 * i, 8, p0, p0 + V((-0.75 - BTRAVEL * 8 / BWALK_FRAMES, 0.9 * sin(a), -0.47)), apex=0.22, spin=4.0)
    return fk, foot, scales

BA_HIT = 8.0

def bc(keys, f):
    return curve([(0, 0, 's')] + keys + [(BATTACK_FRAMES, 0, 's')], f)

def burrowed_attack(f):
    """From and to the burrowed pose: the buried beetle draws back, then heaves up and forward so that the heap
    bursts open at the front, the horn hooks forward and down and acid sprays from under it; two clods jump."""
    fk, foot, scales = burrowed(1.0, lift=bc([(5, -0.04, 's'), (BA_HIT, 0.24, 'i'), (12, 0.14, 'o')], f),
                                fwd=bc([(5, -0.10, 's'), (BA_HIT, 0.24, 'i'), (12, 0.14, 'o')], f),
                                pitch=bc([(5, 2, 's'), (BA_HIT, -7, 'i'), (12, -4, 'o')], f),
                                head=bc([(5, -10, 's'), (BA_HIT + 0.5, 30, 'i'), (12, 22, 'o'), (18, -3, 's')], f),
                                jaw=bc([(BA_HIT, 35, 'i'), (13, 25, 's')], f))
    scales['abd'] = 1 + bc([(5, -0.08, 's'), (BA_HIT + 1, 0.08, 'i'), (13, -0.03, 'o'), (18, 0.015, 's')], f)
    earth(fk, scales, 1.0 + bc([(BA_HIT, 0.05, 'i'), (12, 0.02, 'o')], f), 1.0 + bc([(5, -0.05, 's'), (BA_HIT, 0.22, 'i'), (13, 0.05, 'o')], f),
          tilt=Ry(radians(bc([(BA_HIT, -3.0, 'i'), (13, -1.0, 'o')], f))))
    for i, nm in enumerate(CLODS):
        p0 = MOUND_C + V((1.2, 0.5 - 0.5 * i, 0.3))
        fling(fk, scales, nm, f, BA_HIT - 1 + i if i != 1 else -99, 9, p0, p0 + V((0.75, 0.9 - 0.9 * i, -0.34)), apex=0.5)
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the beetle pushes itself up with churning legs, shakes
    the earth off while the soil spreads flat and vanishes, and settles exactly into the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (16, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (18, 0.09, 's'), (25, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f)
    fk, foot, scales = burrowed(u, churn, 2 * pi * f / 6, lift, yaw=3.5 * shake * sin(2 * pi * f / 4),
                                roll=2.5 * shake * sin(2 * pi * f / 4 + 1.2),
                                pitch=curve([(0, 0, 's'), (6, -5, 's'), (18, -3, 's'), (25, 1.5, 's'), (LEAVE_FRAMES, 0, 's')], f),
                                head=curve([(0, 0, 's'), (8, -8, 's'), (20, 5, 's'), (LEAVE_FRAMES, 0, 's')], f))
    g = curve([(0, 1, 's'), (3, 1.08, 's'), (17, 1.2, 's')], f)
    earth(fk, scales, g if f < 18 else 0.0, curve([(0, 1, 's'), (3, 1.3, 's'), (17, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        fling(fk, scales, nm, f, 2 + 2 * i, 10, CLOD_FROM[i], apex=1.0 - 0.15 * (i % 2))
    return fk, foot, scales

def spray(across, half, t0):
    """The acid that bursts out of the heap under the horn: a cone opening forward and up over three frames."""
    p0, dr = MOUND_C + V((1.45, 0, 0.40)), V((1, 0, 0.22)).normalized()

    def seg(fr):
        u = max(0.0, min(1.0, (fr - t0) / 3.0))
        a = (V(across) - dr * V(across).dot(dr)).normalized() * half * (0.25 + 1.1 * sin(pi * min(u * 1.1, 1.0)))
        p = p0 + dr * (0.05 + 1.15 * u)
        return p - a, p + a
    return seg

BFX = dict(clip='BurrowedAttack', color=(0.20, 1.0, 0.10),
           trails=[dict(seg=spray(ac, 0.46, BA_HIT + 1.5), window=(BA_HIT, BA_HIT + 4.5), reach=1.0, fade=5.5,
                        sparks=0.035 if ac[2] else 0.05, spark_size=1.6) for ac in ((0, 0, 1), (0, 1, 0))])

UNIT = dict(
    slug='rhino_beetle',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/rhino_beetle_idle.png',
    describe='a giant armoured green rhinoceros beetle with a tall forked horn, two acid cannons mounted on its flanks and a glowing green acid-sac abdomen',
    paint_style='glossy teal-green iridescent chitin armour plates overgrown with brown roots and moss, dark purple-brown horns, amber gem spots, a translucent glowing lime-green honeycomb acid sac as abdomen under dark green armour bands, grey-metal acid cannons with glowing green tubes, brown leg joints and claws.',
    build=build,
    materials=MATS,
    limb_bones=('l1', 'l2', 'l3', 'cannon'),
    legs=legs,
    frame=((0.25, 0, 1.12), 3.66),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedWalk': dict(frames=BWALK_FRAMES, pose=burrowed_walk, loop=True, travel=BTRAVEL),
           'BurrowedAttack': dict(frames=BATTACK_FRAMES, pose=burrowed_attack),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=[dict(clip='Attack', color=(0.20, 1.0, 0.10), trails=fx_trails()), BFX],
)
run(UNIT, __file__)
