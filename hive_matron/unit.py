"""Hive Matron (sylvan_swarm): six-legged bio-matron with an upright torso, two scythe talons, a crest of four
orange leaf wings and an abdomen covered in amber bio-tumor sacs. Run: ../kit/unit.sh hive_matron stills clip=Walk"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *

# Coordinates in build() are design units with the hub near z = 0.8; the mesh and the bones are lifted by LIFT
# (long legs) and scaled by SC, so clip offsets, strides and the strike effect are in world units: Wd(design).
SC, LIFT = 0.9, 0.32

def Wd(p):
    return (V(p) + V((0, 0, LIFT))) * SC

_vert = Builder.vert
Builder.vert = lambda self, co, color, bone_, t: _vert(self, Wd(co), color, bone_, t)
_bone = bone

def bone(name, head, tail, parent, s=1):
    _bone(name, Wd(head), Wd(tail), parent, s)

# ------------------------------------------------------------------ palette and materials
DG = L(0.09, 0.27, 0.21); MG = L(0.15, 0.42, 0.28); HL = L(0.38, 0.62, 0.36); BRZ = L(0.74, 0.50, 0.17)
JNT = L(0.44, 0.27, 0.11); OLV = L(0.52, 0.50, 0.21); OLV_D = L(0.33, 0.33, 0.13); WEB = L(0.30, 0.22, 0.08)
LEAF_O = L(0.93, 0.58, 0.15); LEAF_D = L(0.78, 0.36, 0.07); LEAF_Y = L(0.98, 0.74, 0.26)
AMB = L(0.95, 0.52, 0.05); AMB_D = L(0.72, 0.30, 0.03); AMB_L = L(1.0, 0.85, 0.36)
MATS = MATERIALS + [dict(name='Amber', rough=0.12, coat=1.0, emit=0.3)]      # the bio-tumor sacs: painted, and glowing
AMBERM = 6
Y = V((0, 1, 0))

def plate(t, th, co):
    """Dark teal chitin, lighter toward the plate's crown, bronze at both rims."""
    c = mix(mix(DG, MG, ss(-0.5, 0.5, sin(th))), HL, ss(0.55, 1.0, sin(th)) * 0.45)
    return mix(c, BRZ, ss(0.8, 0.98, abs(cos(th))) * 0.6)

def prim(c0=MG, e0=0.72):
    return lambda t, th, co: mix(mix(DG, c0, ss(-0.2, 0.8, sin(th))), BRZ, ss(e0, 0.97, abs(cos(th))) * 0.75)

def perp(v, d):
    v, d = V(v), V(d).normalized()
    return (v - d * v.dot(d)).normalized()

def shield(b, base, tip, w, bone_, up, th=0.03, color=None, mid=0.35, bend=-0.25, n=12, k=9, mat=CHITIN):
    """A flat pointed plate from base to tip, widest at `mid`, its face toward `up`."""
    base, tip = V(base), V(tip)
    up = perp(up, tip - base)
    pts = [base.lerp(tip, f) + up * 0.04 * (tip - base).length * sin(pi * f) for f in (0, mid, 0.5 + mid / 2, 1)]
    b.tube(pts, [(w * 0.6, th * 0.7), (w, th), (w * 0.72, th * 0.9), (w * 0.05, th * 0.3)], bone_, color or prim(),
           up=up, k=k, n=n, e=2.6, bend=bend, capk=1.5, mat=mat)

# ------------------------------------------------------------------ hub (leg-bearing thorax) and abdomen
A0, A1 = V((-0.26, 0, 0.92)), V((-1.78, 0, 1.12))
AD = (A1 - A0).normalized()
AN = V((AD.z, 0, -AD.x))            # the abdomen's dorsal direction
ARAD = [(0, (0.20, 0.20)), (0.28, (0.52, 0.47)), (0.58, (0.56, 0.50)), (0.84, (0.36, 0.33)), (1, (0.07, 0.07))]

def apos(t):
    return A0.lerp(A1, t)

def arad(t):
    return keyed(ARAD, t)

def asurf(t, a, k=1.0):
    """Point and normal on the abdomen at axis parameter t, a degrees above the left flank."""
    r = arad(t) * k
    c, s = cos(radians(a)), sin(radians(a))
    return apos(t) + Y * r[0] * c + AN * r[1] * s, (Y * c / r[0] + AN * s / r[1]).normalized()

def aw(t, co):
    w = ss(0.30, 0.60, (A0 - co).dot(AD) / (A1 - A0).length)
    return [('abd1', 1 - w), ('abd2', w)]

SACS = [(0.20, 90, 0.125), (0.40, 90, 0.155), (0.60, 90, 0.15), (0.775, 90, 0.11)]
SACS_SIDE = [(0.30, 50, 0.14), (0.50, 50, 0.155), (0.695, 52, 0.12), (0.20, 30, 0.085), (0.395, 14, 0.105),
             (0.60, 16, 0.10), (0.86, 55, 0.07), (0.80, 20, 0.07)]

def build_abdomen(b):
    b.side = 1
    bone('abd1', A0, apos(0.45), 'body')
    bone('abd2', apos(0.45), A1, 'abd1')

    def acol(t, th, co):
        s = sin(th)
        web = mix(WEB, OLV_D, 0.3 + 0.3 * sin(t * 23) * cos(th * 5))
        flank = mix(DG, MG, 0.4 + 0.4 * sin(t * pi * 6) ** 2)
        belly = mix(OLV_D, OLV, 0.35 + 0.65 * sin(t * pi * 9) ** 2)
        c = mix(flank, web, ss(-0.02, 0.12, s))
        c = mix(belly, c, ss(-0.5, -0.3, s))
        return mix(c, JNT, ss(0.1, 0.0, t))
    b.tube([apos(t) for t in (0, 0.28, 0.58, 0.84, 1)], [v for _, v in ARAD], aw, acol, up=AN, k=30, n=30, capk=0.5,
           mat=lambda t, th: BELLYM if sin(th) < -0.4 else CHITIN,
           mod=lambda t, th: 1 + 0.035 * ss(-0.25, -0.6, sin(th)) * sin(t * pi * 9) ** 2)

    def sac(t, a, r):
        r *= 1.15
        p, nrm = asurf(t, a, 0.97)
        ax = perp(AD, nrm)
        b.blob(p - nrm * r * 0.1, ax * r * 1.12, r * 1.12, r * 0.22, aw, mix(WEB, BRZ, 0.25), up=nrm, n=12, k=6)    # cell wall
        b.blob(p + nrm * r * 0.05, ax * r, r, r * 0.52, aw,
               lambda t_, th, co: mix(mix(AMB_D, AMB, ss(-0.3, 0.5, sin(th))), AMB_L, ss(0.8, 1.0, sin(th)) * (1 - abs(2 * t_ - 1)) * 0.5),
               up=nrm, n=14, k=9, mat=AMBERM)
    for t, a, r in SACS:
        sac(t, a, r)
    # spikes down the rear end
    for t, ln in ((0.93, 0.20), (0.985, 0.16)):
        p, nrm = asurf(t, 90)
        b.spine(p - nrm * 0.02, p + nrm * ln * 0.8 + AD * ln, 0.055, 'abd2', c0=MG, c1=BRZ)
    for s in (1, -1):
        b.side = s
        for t, a, r in SACS_SIDE:
            sac(t, a, r)
        # scale plates along the flank, each ending in a spike, and a second row under them
        for t0, t1, a, w in ((0.10, 0.36, -4, 0.20), (0.32, 0.58, -8, 0.22), (0.54, 0.78, -6, 0.19), (0.74, 0.96, 2, 0.14),
                             (0.66, 0.90, 36, 0.11)):
            p0, n0 = asurf(t0, a, 1.02)
            p1, n1 = asurf(t1, a + 6, 1.10)
            shield(b, p0, p1 + n1 * 0.05, w, aw, n0 + n1, th=0.04, mid=0.3, bend=-0.3,
                   color=lambda t, th, co: mix(mix(DG, MG, ss(-0.2, 0.7, sin(th)) * (0.5 + 0.5 * t)), BRZ,
                                               max(ss(0.75, 0.97, abs(cos(th))) * 0.6, ss(0.8, 1.0, t))))
        for t, a, ln in ((0.14, 14, 0.13), (0.30, 16, 0.12), (0.47, -2, 0.13), (0.70, 6, 0.13), (0.79, 36, 0.12), (0.90, 62, 0.14), (0.93, 30, 0.16)):
            p, nrm = asurf(t, a, 1.0)
            b.spine(p - nrm * 0.02, p + nrm * ln + AD * ln * 0.8, 0.045, aw, c0=MG, c1=BRZ)
        for t, a, r in ((0.22, 2, 0.032), (0.44, -4, 0.036), (0.64, -2, 0.03), (0.83, 6, 0.024), (0.53, 31, 0.022), (0.76, 38, 0.022)):
            p, nrm = asurf(t, a, 1.07)
            b.spot(p, nrm, r, aw)
    b.side = 1

HIPS = {'1': V((0.30, 0.25, 0.76)), '2': V((0.02, 0.28, 0.76)), '3': V((-0.26, 0.25, 0.76))}

def build_hub(b):
    b.side = 1
    _bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.28, 0, 0.82), (0.30, 0, 0.84), 'root')
    b.blob((0.02, 0, 0.80), (0.46, 0, 0.02), 0.30, 0.25, 'body',
           lambda t, th, co: mix(mix(JNT, OLV_D, 0.5), mix(DG, MG, 0.5), ss(-0.2, 0.4, sin(th))), e=2.5, n=18, k=10,
           mat=lambda t, th: BELLYM if sin(th) < -0.4 else CHITIN)
    # back plates over the hub, the rear one lapping onto the abdomen
    for x0, x1, z, w in ((0.20, -0.14, 1.06, 0.24), (-0.06, -0.42, 1.09, 0.27)):
        b.tube([(x0, 0, z - 0.04), ((x0 + x1) / 2, 0, z + 0.015), (x1, 0, z + 0.03)], [(w * 0.7, 0.03), (w, 0.045), (w * 0.8, 0.03)],
               'body', prim(), k=8, e=2.7, bend=-0.3, n=16, capk=1.0)
    # the egg-shaped lower belly that hangs between the front legs
    b.tube([(0.26, 0, 0.90), (0.46, 0, 0.80), (0.52, 0, 0.62), (0.42, 0, 0.46)], [(0.17, 0.17), (0.25, 0.23), (0.22, 0.20), (0.06, 0.06)],
           'body', lambda t, th, co: mix(mix(OLV_D, OLV, 0.3 + 0.7 * sin(t * pi * 5) ** 2), mix(DG, MG, 0.4), ss(0.55, 0.9, abs(cos(th)))),
           up=(1, 0, 0.3), k=16, n=18, e=2.3, mat=BELLYM, mod=lambda t, th: 1 + 0.06 * sin(t * pi * 5) ** 2)
    for s in (1, -1):
        b.side = s
        # tassets: pointed skirt plates hanging over the hips
        for x, dx, ln, w in ((0.36, 0.10, 0.36, 0.13), (0.14, 0.0, 0.42, 0.15), (-0.14, -0.06, 0.38, 0.14)):
            top = V((x, 0.20, 1.02))
            tip = V((x + dx, 0.40, 1.02 - ln))
            shield(b, top, tip, w, 'body', (0, 0.85, 0.5), th=0.035, mid=0.3)
            b.spot(top.lerp(tip, 0.36) + V((0, 0.04, 0.025)), (0, 0.85, 0.5), 0.03, 'body')
            b.spot(top.lerp(tip, 0.62) + V((0.02, 0.035, 0.02)), (0, 0.85, 0.5), 0.017, 'body')
    b.side = 1

# ------------------------------------------------------------------ upright torso, head, leaf crest
W0, W1 = V((0.30, 0, 0.88)), V((0.50, 0, 1.70))
TD = (W1 - W0).normalized()
TF = V((TD.z, 0, -TD.x))            # the torso's front
WM = W0.lerp(W1, 0.45)
SHO = V((0.50, 0.30, 1.60))

def build_torso(b):
    b.side = 1
    bone('waist', W0, WM, 'body')
    bone('chest', WM, W1, 'waist')

    def tw(t, co):
        w = ss(0.33, 0.57, (co - W0).dot(TD) / (W1 - W0).length)
        return [('waist', 1 - w), ('chest', w)]

    def tcol(t, th, co):
        rib = sin(t * pi * 8 + 1.6 * abs(cos(th))) ** 2          # chevron-shaped belly plates
        front = mix(mix(OLV_D, JNT, 0.3), mix(OLV, BRZ, 0.2), 0.25 + 0.75 * rib)
        return mix(mix(DG, MG, ss(-1.0, -0.3, sin(th))), front, ss(0.15, 0.5, sin(th)))
    b.tube([W0 - TD * 0.12, W0.lerp(W1, 0.2), W0.lerp(W1, 0.55), W0.lerp(W1, 0.85), W1 + TD * 0.06],
           [(0.20, 0.19), (0.17, 0.16), (0.215, 0.19), (0.25, 0.20), (0.11, 0.10)], tw, tcol, up=TF, k=26, n=20, e=2.4,
           mat=lambda t, th: BELLYM if sin(th) > 0.3 else CHITIN,
           mod=lambda t, th: 1 + 0.07 * ss(0.2, 0.7, sin(th)) * sin(t * pi * 8 + 1.6 * abs(cos(th))) ** 2)
    # back plates with a dorsal spike each
    for t0, t1, w, bn_ in ((0.02, 0.44, 0.17, 'waist'), (0.38, 0.78, 0.21, 'chest'), (0.70, 1.04, 0.20, 'chest')):
        p0, p1 = W0.lerp(W1, t0) - TF * 0.17, W0.lerp(W1, t1) - TF * 0.19
        b.tube([p0, p0.lerp(p1, 0.5) - TF * 0.03, p1], [(w * 0.7, 0.03), (w, 0.045), (w * 0.75, 0.03)], bn_, prim(),
               up=-TF, k=8, e=2.7, bend=-0.35, n=14, capk=1.2)
        q = p0.lerp(p1, 0.7) - TF * 0.05
        b.spine(q, q - TF * 0.16 + TD * 0.10, 0.04, bn_, c0=MG, c1=BRZ)
    # collar round the neck
    b.tube([W1 - TD * 0.05, W1 + TD * 0.05], [(0.17, 0.16), (0.13, 0.12)], 'chest', prim(HL, 0.5), up=TF, k=5, n=14, e=2.4, capk=0.3)
    for s in (1, -1):
        b.side = s
        # flank plates
        for t, w in ((0.30, 0.10), (0.58, 0.12)):
            p = W0.lerp(W1, t) + V((0, 0.18 + 0.04 * t, 0)) - TF * 0.03
            shield(b, p + TD * 0.12, p - TD * 0.17 - TF * 0.03, w, 'waist' if t < 0.45 else 'chest', (0, 1, 0), th=0.03)
        b.spot(W0.lerp(W1, 0.52) + V((0, 0.235, 0)) - TF * 0.03, (0, 1, 0), 0.026, 'chest')
        # pauldron: a broad plate over the shoulder that ends in an upswept point
        b.blob(SHO, (0, 0.03, 0.03), 0.10, 0.10, 'chest', JNT, n=10)
        P = [V((0.47, 0.12, 1.70)), V((0.47, 0.32, 1.735)), V((0.44, 0.52, 1.74)), V((0.40, 0.72, 1.88))]
        b.tube(P, [(0.15, 0.045), (0.20, 0.06), (0.15, 0.045), (0.012, 0.01)], 'chest',
               lambda t, th, co: mix(mix(DG, MG, ss(-0.2, 0.8, sin(th))), BRZ, max(ss(0.72, 0.97, abs(cos(th))) * 0.7, ss(0.8, 1.0, t))),
               up=(0, -0.25, 1), k=12, n=16, e=2.7, bend=-0.35, capk=2.0)
        b.spot((0.50, 0.30, 1.80), (0.2, 0, 1), 0.034, 'chest')
        b.spot((0.42, 0.44, 1.795), (-0.2, 0.1, 1), 0.02, 'chest')
        b.spot((0.57, 0.44, 1.76), (0.5, 0.1, 1), 0.018, 'chest')
        b.spine((0.36, 0.20, 1.74), (0.24, 0.30, 1.94), 0.045, 'chest', c0=MG, c1=L(0.45, 0.85, 0.25))     # lime horn behind the shoulder
    b.side = 1

HC, HM = V((0.40, 0, 2.24)), V((0.84, 0, 1.80))
HD = (HM - HC).normalized()
HF = V((-HD.z, 0, HD.x))

def build_head(b):
    b.side = 1
    bone('head', (0.51, 0, 1.76), (0.56, 0, 2.10), 'chest')
    b.tube([W1, (0.54, 0, 1.98)], [(0.10, 0.09), (0.085, 0.08)], 'head', mix(OLV_D, JNT, 0.4), up=(1, 0, 0), k=5, n=10, mat=BELLYM)

    def hcol(t, th, co):
        c = mix(mix(DG, MG, 0.5), HL, ss(0.2, 1.0, sin(th)) * 0.5)
        return mix(c, mix(OLV, BRZ, 0.4), ss(0.78, 1.0, t))
    b.tube([HC, HC.lerp(HM, .22), HC.lerp(HM, .48), HC.lerp(HM, .78), HM],
           [(0.10, 0.09), (0.21, 0.18), (0.225, 0.20), (0.14, 0.14), (0.06, 0.065)], 'head', hcol, up=HF, k=14, n=18, e=2.3)
    # helm: overlapping scale plates climbing the forehead into a tall crown point
    for t, ln, w, lift in ((0.60, 0.22, 0.10, 0.13), (0.42, 0.28, 0.15, 0.165), (0.22, 0.34, 0.18, 0.16), (0.02, 0.46, 0.17, 0.10)):
        p = HC.lerp(HM, t) + HF * lift
        shield(b, p, p - HD * ln * 1.15 + HF * 0.06, w, 'head', HF, th=0.03, mid=0.3, color=prim(HL, 0.6))
    for s in (1, -1):
        b.side = s
        # crown side points and cheek fins
        p = HC.lerp(HM, 0.14) + HF * 0.05 + V((0, 0.13, 0))
        shield(b, p, p - HD * 0.40 + HF * 0.03 + V((0, 0.20, 0)), 0.10, 'head', HF + V((0, 0.5, 0)), th=0.025, color=prim(HL, 0.6))
        p = HC.lerp(HM, 0.50) + V((0, 0.18, 0)) - HF * 0.02
        shield(b, p, p - HD * 0.26 + V((0, 0.24, 0)), 0.09, 'head', (0.5, 0.3, 0.8), th=0.025, color=prim(MG, 0.6))
        # slanted glowing eyes in dark sockets
        ec = HC.lerp(HM, 0.56) + HF * 0.15 + V((0, 0.115, 0))
        ax = (V((0, 1, 0)) - HD * 0.55).normalized()
        b.blob(ec - HF * 0.012, ax * 0.085, 0.085, 0.04, 'head', mix(DG, WEB, 0.6), up=HF + V((0, 0.5, 0)), n=10, k=7)
        b.blob(ec + HF * 0.012 + V((0, 0.004, 0)), ax * 0.062, 0.062, 0.03, 'head', LIME, up=HF + V((0, 0.5, 0)), n=10, k=7, mat=GLOW)
        # mandibles: an outer and an inner pair
        b.spine(HM + V((0, 0.06, 0)) - HD * 0.05 + HF * 0.03, HM + HD * 0.17 + HF * 0.03 + V((0, 0.015, 0)), 0.035, 'head',
                c0=TAN, c1=BROWN, mid=HM + HD * 0.07 + HF * 0.06 + V((0, 0.09, 0)))
        b.spine(HM + V((0, 0.03, 0)) + HF * 0.02, HM + HD * 0.10 + HF * 0.06 + V((0, 0.01, 0)), 0.022, 'head', c0=TAN, c1=BROWN)
    b.side = 1

CB = V((0.38, 0.06, 2.20))
CREST = {'1': (CB, CB + V((-0.58, 0.36, 1.22)), 0.62, V((0.85, 0, 0.5))),
         '2': (CB + V((0, 0.05, -0.06)), CB + V((-0.42, 1.12, 0.52)), 0.62, V((0.85, 0, 0.5)))}

def build_crest(b, s):
    """Four big leaf wings fanning up and back from behind the neck: orange veined blades on green ribs."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    for kind, (base, tip, width, up) in CREST.items():
        nm = 'crest' + kind + sfx
        bone(nm, base, base.lerp(tip, 0.5), 'head', s)
        d = tip - base
        ln = d.length
        up = perp(up, d)
        lobes = 3
        k = 8 * lobes + 1
        pts, rad = [], []
        for i in range(k):
            t = i / (k - 1)
            saw = (t * lobes + 0.25) % 1.0
            a = width * sin(pi * min(t * 1.10 + 0.03, 1.0)) ** 0.5 * (1 - 0.30 * t) * (0.66 + 0.44 * saw ** 0.8)
            pts.append(base + d * t - up * 0.10 * ln * sin(pi * t))
            rad.append((a * (1 - ss(0.92, 1.0, t)) + 0.006, 0.008))

        def lcol(t, th, co):
            c = mix(LEAF_D, mix(LEAF_O, LEAF_Y, 0.5 * sin(pi * t)), ss(0.0, 0.5, t) * (0.6 + 0.4 * abs(sin(th))))
            c = mix(c, mix(MG, HL, 0.3), ss(0.86, 0.99, abs(cos(th))))                # green rim
            return mix(mix(MG, DG, 0.3), c, ss(0.02, 0.14, t))
        b.tube(pts, rad, nm, lcol, n=10, up=up, bend=0.20, capk=3.0, mat=LEAF, uv='leaf', e=1.6)
        # midrib and two side ribs, standing proud of the blade on both faces
        rib = lambda t, th, co: mix(mix(DG, MG, 0.6), mix(HL, BRZ, 0.4), t)
        b.tube(pts[::4], [0.034 * (1 - 0.8 * i / (len(pts[::4]) - 1)) for i in range(len(pts[::4]))], nm, rib, n=6, up=up, capk=1.0)
        side = d.normalized().cross(up)
        for sg in (1, -1):
            for t0, t1, f in ((0.10, 0.50, 0.75), (0.34, 0.74, 0.62)):
                p0 = base + d * t0 - up * 0.10 * ln * sin(pi * t0)
                p1 = base + d * t1 - up * 0.10 * ln * sin(pi * t1) + side * sg * width * f - up * 0.2 * width * f * f
                b.tube([p0, p0.lerp(p1, 0.5) - up * 0.012, p1], [0.02, 0.014, 0.005], nm, rib, n=5, up=up, k=5, capk=1.0)

# ------------------------------------------------------------------ talon arms
EL, WR = V((0.58, 0.56, 1.16)), V((0.98, 0.54, 1.40))
TPATH = [WR, V((1.13, 0.54, 1.08)), V((1.17, 0.52, 0.70)), V((1.05, 0.50, 0.34))]
TIP = TPATH[-1]

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ta = 'uarm' + sfx, 'farm' + sfx, 'talon' + sfx
    bone(ua, SHO, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ta, WR, TIP, fa, s)
    ud, fd = (EL - SHO).normalized(), (WR - EL).normalized()
    out = V((0, 1, 0))
    b.seg(SHO, EL, [(0, (0.075, 0.08)), (0.3, (0.095, 0.11)), (0.8, (0.075, 0.085)), (1, (0.07, 0.075))], 10, ua, plate,
          up=perp(out, ud), e=2.6, n=12)
    b.spot(SHO.lerp(EL, 0.4) + V((0.02, 0.10, 0)), (0.2, 1, 0), 0.024, ua)
    b.blob(EL, ud * 0.05, 0.085, 0.085, fa, JNT, n=10)
    b.spine(EL - fd * 0.03 + out * 0.02, EL - fd * 0.26 - ud * 0.05, 0.055, fa, c0=MG, c1=BRZ)          # elbow spike
    b.seg(EL, WR, [(0, (0.07, 0.075)), (0.3, (0.09, 0.115)), (0.8, (0.07, 0.085)), (1, (0.06, 0.065))], 10, fa, plate,
          up=perp(out, fd), e=2.6, n=12)
    b.spot(EL.lerp(WR, 0.4) + V((0, 0.10, 0.02)), (0, 1, 0.2), 0.022, fa)
    b.blob(WR, fd * 0.05, 0.075, 0.075, ta, JNT, n=10)
    # the talon: a long sabre, green along the back, bronze-orange along the cutting edge that faces the body
    upt = V((-1, 0, 0.08)).normalized()

    def tcol(t, th, co):
        c = mix(mix(MG, HL, 0.35), DG, ss(-0.1, -1.0, sin(th)))
        c = mix(c, mix(ORANGE, BRZ, 0.5), ss(0.15, 0.8, sin(th)))
        return mix(c, TAN, ss(0.86, 1.0, t))
    b.tube(TPATH, [(0.042, 0.075), (0.045, 0.125), (0.032, 0.09), (0.005, 0.008)], ta, tcol, up=upt, k=20, e=1.6, capk=3.0, n=14,
           mat=lambda t, th: HORN if sin(th) > 0.45 or t > 0.9 else CHITIN)
    b.spine(WR + V((0.03, 0, 0.02)), WR + V((0.17, 0, 0.30)), 0.06, ta, c0=MG, c1=BRZ, mid=WR + V((0.13, 0, 0.13)))   # spur over the wrist
    fine = cr(TPATH, 51)
    for t in (0.2, 0.36):
        p = fine[int(t * 50)] + upt * 0.10
        b.spine(p, p + upt * 0.10 + V((0, 0, -0.07)), 0.03, ta, c0=BRZ, c1=TAN)

# ------------------------------------------------------------------ six walking legs
AZ = 0.065 / SC - LIFT              # the ankles' design height: 0.065 above the ground in the world
LEGS = {'1': dict(ankle=V((1.02, 1.04, AZ)), L1=0.84, L2=1.36, lift=0.22),
        '2': dict(ankle=V((0.04, 1.34, AZ)), L1=0.86, L2=1.36, lift=0.22),
        '3': dict(ankle=V((-1.02, 1.10, AZ)), L1=0.88, L2=1.40, lift=0.22)}
TARSUS, TOE_DROP = 0.27, asin(0.035 / 0.27)
POLE = V((0, 0.25, 1))

def build_leg(b, s, kind):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    g = LEGS[kind]
    H, A = HIPS[kind], g['ankle']
    K, _ = ik2(H, A, g['L1'], g['L2'], POLE)
    dirh = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + dirh * TARSUS * cos(TOE_DROP) - Z * TARSUS * sin(TOE_DROP)
    fe, ti, ta = ('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus'))
    bone(fe, H, K, 'body', s); bone(ti, K, A, fe, s); bone(ta, A, T, ti, s)
    nrm = (K - H).cross(A - K).normalized()
    fd, td = (K - H).normalized(), (A - K).normalized()
    sc = 1.9
    b.tube([(H.x, 0.12, 0.78), H], [0.13, 0.10], 'body', lambda t, th, co: mix(OLV_D, JNT, t), up=(1, 0, 0), k=5)
    b.blob(H, fd * 0.07, 0.10, 0.10, fe, JNT, up=nrm)

    def fcol(t, th, co):
        c = mix(mix(DG, MG, 0.3), mix(MG, HL, 0.4), ss(-0.3, 1.0, (co - H.lerp(K, t)).normalized().z))
        return mix(c, JNT, max(ss(0.08, 0.0, t), ss(0.92, 1.0, t)))
    b.seg(H, K, [(0, (0.05 * sc, 0.052 * sc)), (0.3, (0.07 * sc, 0.066 * sc)), (0.85, (0.056 * sc, 0.054 * sc)),
                 (1, (0.058 * sc, 0.056 * sc))], 12, fe, fcol, up=nrm, n=12, e=2.5)
    b.blob(K, fd * 0.05, 0.058 * sc, 0.058 * sc, ti, JNT, up=nrm)
    # tibia: an armoured upper half, a brown joint ring, a thinner lower half
    tk = [(0, (0.054 * sc,) * 2), (0.2, (0.066 * sc,) * 2), (0.5, (0.054 * sc,) * 2), (0.56, (0.062 * sc,) * 2),
          (0.64, (0.044 * sc,) * 2), (0.93, (0.036 * sc,) * 2), (1, (0.044 * sc,) * 2)]
    b.seg(K, A, tk, 22, ti, lambda t, th, co: mix(mix(mix(MG, DG, 0.3 + 0.4 * t), HL, 0.25 * ss(0.3, 0.0, t)), JNT,
                                                  max(ss(0.5, 0.57, t) * ss(0.66, 0.58, t), ss(0.9, 1.0, t))),
          up=nrm, n=10, e=2.4)
    # knee cap: a pointed bronze-tipped plate that stands up past the knee
    outw = nrm.cross(td)                    # away from the body, across the shin
    if outw.z < 0:
        outw = -outw
    p0 = K.lerp(A, 0.27) + outw * 0.105
    shield(b, p0, K - td * 0.20 + outw * 0.15, 0.095, ti, outw, th=0.04, mid=0.4,
           color=lambda t, th, co: mix(mix(MG, HL, 0.3 * ss(0, 1, sin(th))), BRZ, max(ss(0.5, 1.0, t), ss(0.75, 0.97, abs(cos(th))) * 0.6)))
    b.spot(K.lerp(A, 0.36) + outw * 0.125 + nrm * 0.02, outw, 0.022, ti)
    p0 = K.lerp(A, 0.90) + outw * 0.06
    shield(b, p0, K.lerp(A, 0.62) + outw * 0.11, 0.07, ti, outw, th=0.03, mid=0.4,
           color=lambda t, th, co: mix(MG, BRZ, ss(0.3, 1.0, t)))
    # foot: two flaring segments and three claws
    d = (T - A).normalized()
    for f0, f1, r in ((0.0, 0.52, 0.062), (0.46, 1.0, 0.052)):
        b.tube([A.lerp(T, f0), A.lerp(T, f1)], [r * 0.65, r], ta, lambda t, th, co: mix(mix(DG, JNT, 0.5), JNT, t),
               up=Z, k=5, n=8, capk=0.5)
    sd = d.cross(Z)
    for sg, ln in ((1, 0.15), (-1, 0.15), (0, 0.17)):
        b.spine(T - d * 0.02 + sd * sg * 0.02, T + d * ln - Z * 0.012 + sd * sg * 0.09, 0.03, ta, c0=JNT, c1=TAN,
                mid=T + d * ln * 0.5 + Z * 0.05 + sd * sg * 0.05)

def build(b):
    build_hub(b)
    build_abdomen(b)
    build_torso(b)
    build_head(b)
    for s in (1, -1):
        build_crest(b, s)
        build_arm(b, s)
        for kind in '123':
            build_leg(b, s, kind)


# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
STRIDE, DUTY = 0.42, 0.66
# alternating tripods (L1 R2 L3, then R1 L2 R3), each rippling slightly from front to back
PHASE = {(kind, s): (0.0 if (i % 2 == 0) == (s > 0) else 0.5) + 0.04 * i for i, kind in enumerate('123') for s in (1, -1)}

def legs():
    out = []
    for (kind, s), ph in PHASE.items():
        sfx = '.L' if s > 0 else '.R'
        out.append(dict(bones=tuple('l' + kind + n + sfx for n in ('femur', 'tibia', 'tarsus')),
                        pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=LEGS[kind]['lift'] * SC, s=s))
    return out

def walk(f):
    """A stately tripod walk: the hub rides level, the heavy abdomen swings behind it and the crest nods."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(2.0) * sin(w)
    fk = {
        'body': (Rz(yaw) @ Rx(d(1.5) * sin(w + 0.5)) @ Ry(d(1.0) * sin(2 * w)), (0, 0.014 * sin(w), 0.02 * cos(2 * w + 0.6))),
        'abd1': (Rz(-d(4.5) * sin(w - 0.7)) @ Ry(d(2.5) * sin(2 * w - 0.9)),),
        'abd2': (Rz(-d(6.5) * sin(w - 1.4)) @ Ry(d(3.5) * sin(2 * w - 1.7)),),
        'waist': (Rz(-0.6 * yaw) @ Ry(d(1.5) * sin(2 * w - 0.4)),),
        'chest': (Rz(-0.5 * yaw) @ Rx(-d(1.8) * sin(w + 0.5)) @ Ry(d(1.2) * sin(2 * w - 0.9)),),
        'head': (Rz(-0.3 * yaw) @ Ry(d(2.5) * sin(2 * w - 1.4)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['crest1' + sfx] = (Ry(d(3.0) * sin(2 * w - 2.0)) @ Rx(s * d(2.0) * sin(w - 1.0)),)
        fk['crest2' + sfx] = (Ry(d(3.5) * sin(2 * w - 2.4)) @ Rx(s * d(3.0) * sin(2 * w - 1.8)),)
        fk['uarm' + sfx] = (Ry(d(4.0) * sin(w + o)),)
        fk['farm' + sfx] = (Ry(d(3.0) * sin(w + o + 0.8)),)
        fk['talon' + sfx] = (Ry(d(5.0) * sin(w + o + 1.6)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def ang(v):
    """Direction of v in the XZ plane, degrees from +X toward +Z."""
    return atan2(v.z, v.x) * 180 / pi

ARM = [('uarm', ang(EL - SHO)), ('farm', ang(WR - EL)), ('talon', ang(TIP - WR))]
F_WIND, F_HIT, F_HOLD = 7.0, 10.0, 13.5
# world directions of upper arm, forearm and talon: reared up with the talon over the shoulder, then jabbed forward
A_WIND, A_HIT, A_HOLD = (-125, 70, 125), (-38, 8, -6), (-44, 4, -16)
STRETCH = 0.30
RLAG = 2.0                           # the right talon strikes two frames after the left

def ac(keys, f, lag=0.0):
    return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)

def attack(f):
    """Matron Talons: the torso leans back and both talons rear up over the shoulders (frames 0-7), then jab
    forward one after the other (left hit at 10, right at 12), each throwing a glowing shard; settle, rest at 24."""
    d = radians
    p_body = ac([(F_WIND, -3, 's'), (F_HIT, 4, 'i'), (F_HOLD, 3, 'o')], f)
    p_waist = ac([(F_WIND, -9, 's'), (F_HIT, 10, 'i'), (F_HOLD, 8, 'o')], f)
    p_chest = ac([(F_WIND, -8, 's'), (F_HIT, 9, 'i'), (F_HOLD, 7, 'o')], f)
    fk = {
        'body': (Ry(d(p_body)), (ac([(F_WIND, -0.09, 's'), (F_HIT, 0.14, 'i'), (F_HOLD, 0.11, 'o')], f), 0,
                                 ac([(F_WIND, 0.03, 's'), (F_HIT, -0.05, 'i'), (F_HOLD, -0.04, 'o')], f))),
        'abd1': (Ry(d(ac([(F_WIND, -5, 's'), (F_HIT + 1, 6, 'i'), (15, -3, 'o')], f))),),
        'abd2': (Ry(d(ac([(F_WIND + 1, -7, 's'), (F_HIT + 2, 9, 'i'), (16, -4, 'o')], f))),),
        'waist': (Ry(d(p_waist)),),
        'chest': (Ry(d(p_chest)),),
        'head': (Ry(d(ac([(F_WIND, 12, 's'), (F_HIT, -14, 'i'), (F_HOLD, -10, 'o')], f))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else RLAG
        fk['crest1' + sfx] = (Ry(d(ac([(F_WIND, -10, 's'), (F_HIT + 1, 16, 'i'), (16, -5, 'o')], f))) @ Rx(s * d(ac([(F_WIND, -10, 's'), (F_HIT + 1, 5, 'i')], f))),)
        fk['crest2' + sfx] = (Ry(d(ac([(F_WIND, -8, 's'), (F_HIT + 1.5, 20, 'i'), (17, -6, 'o')], f))) @ Rx(s * d(ac([(F_WIND, -16, 's'), (F_HIT + 1.5, 8, 'i')], f))),)
        prev = -(p_body + p_waist + p_chest)          # what the arm inherits, as a change of world direction
        for i, (nm, r) in enumerate(ARM):
            a = curve([(0, r, 's'), (F_WIND, A_WIND[i], 's'), (F_HIT, A_HIT[i], 'i'), (F_HOLD, A_HOLD[i], 'o'),
                       (ATTACK_FRAMES, r, 's')], f - lag)
            R = Ry(-d((a - r) - prev))
            if i == 0:                                # elbows out while rearing up
                R = Rz(s * d(ac([(F_WIND, 16, 's'), (F_HIT, -4, 'i'), (F_HOLD, -3, 'o')], f, lag))) @ R
            fk[nm + sfx] = (R,)
            prev = a - r
        scales['talon' + sfx] = 1 + ac([(F_WIND + 1, 0.0, 's'), (F_HIT, STRETCH, 'i'), (F_HIT + 2.5, 0.0, 'o')], f, lag)
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (0.12, 1.0, 0.18)
SHARD_SPEED = 0.24                   # world units per frame
_launch = {}

def shard(s, perp_, w):
    """One blade of the talon shard thrown by side s: a flat streak that leaves the talon's tip at the hit and
    flies forward (crossed blades make the shard solid; wide short-lived ones are its head, a narrow one its tail)."""
    f0 = F_HIT + 1 + (0.0 if s > 0 else RLAG)

    def seg(fr):
        if s not in _launch:        # the first sample is taken at the hit frame: remember where the tip is then
            _launch[s] = bpy.data.objects[UNIT['slug'] + 'Rig'].pose.bones['talon.L' if s > 0 else 'talon.R'].tail.copy()
        dr = V((1, 0, -0.05)).normalized()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        p = _launch[s] + dr * (0.05 + SHARD_SPEED * max(0.0, fr - f0))
        return p + (side * perp_[0] + upv * perp_[1]) * w, p
    return seg

def trails():
    out = []
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else RLAG
        f0 = F_HIT + 1 + lag
        out.append(dict(bone='talon' + sfx, window=(F_WIND + 1.5 + lag, F_HIT + 2.5 + lag), reach=0.5))
        for i in range(4):
            a = pi / 2 * i + 0.4
            out.append(dict(seg=shard(s, (cos(a), sin(a)), 0.15), window=(f0, f0 + 10.0), reach=1.0, sparks=0, fade=2.6))
        out.append(dict(seg=shard(s, (0.3, 1.0), 0.05), window=(f0, f0 + 10.0), reach=1.0, sparks=0.10, fade=6.0, spark_size=1.3))
    return out


def green_bloom(path):
    """The kit's bloom, limited to green-dominant pixels: the stock one also blooms the emissive amber sacs and
    washes them out to yellow-white in the attack clip only."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * (a.min(2, keepdims=True) < 0.75)
    bright = bright * (a[:, :, 1:2] > a[:, :, 0:1] * 1.08)
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

import unitkit
unitkit.bloom = green_bloom

UNIT = dict(
    slug='hive_matron',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/hive_matron_idle.png',
    describe='a regal six-legged insect matron with an upright armoured torso, two long scythe talon arms, a crest of four orange leaf wings on its head and a big abdomen covered in glowing amber bio-tumor sacs',
    paint_style='glossy dark green chitin plates with bronze-orange edges and joints, olive ribbed belly, orange veined leaf crest, translucent glowing amber honey sacs on the abdomen, small glowing lime spots.',
    build=build,
    materials=MATS,
    limb_bones=('l1', 'l2', 'l3', 'uarm', 'farm', 'talon'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
