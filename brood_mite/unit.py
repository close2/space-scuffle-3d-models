"""Brood Mite (sylvan_swarm): a small armoured parasite larva with scythe claws. Run: ../kit/unit.sh brood_mite nopaint stills"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ colours (kept light: the unit is tiny in game)
PL = L(0.30, 0.66, 0.46); PL_L = L(0.60, 0.86, 0.62); PL_D = L(0.17, 0.44, 0.33)
RIMC = L(0.74, 0.46, 0.18); RIM_L = L(0.93, 0.66, 0.30)
CREAM = L(0.90, 0.87, 0.68); CREAM_D = L(0.62, 0.64, 0.46)
LEG = L(0.36, 0.60, 0.36); LEG_L = L(0.58, 0.76, 0.46); JOINT = L(0.62, 0.36, 0.22)
CLAW = L(0.40, 0.32, 0.27); CLAW_L = L(0.80, 0.70, 0.52)
EYEC = L(0.55, 1.0, 0.20)
CLAWM = 6   # plain glossy material for the claws (no ring texture)

# ------------------------------------------------------------------ body axis (t = 0 tail, 1 neck)
XR, XF = -1.0, 0.62
BODY = [(0, (0.12, 0.11)), (0.12, (0.37, 0.30)), (0.35, (0.56, 0.42)), (0.6, (0.60, 0.46)), (0.85, (0.50, 0.38)),
        (1, (0.36, 0.28))]

def axis(t):
    return V((XR + (XF - XR) * t, 0, 0.48 + 0.16 * sin(pi * (0.1 + 0.8 * t))))

def brad(t):
    return keyed(BODY, max(0.0, min(1.0, t)))

def bw(t, co):
    """Body skin weights: the rear third follows the 'rear' bone."""
    w = ss(-0.25, -0.60, co.x)
    return [('body', 1 - w), ('rear', w)]

PLATES = [(0.02, 0.19), (0.16, 0.35), (0.32, 0.51), (0.48, 0.67), (0.64, 0.83), (0.80, 0.99)]

def pscale(u):
    """Plate radius over the body radius: flared rear lip (u = 0), front edge tucked under the next lip."""
    return 1.07 + 0.14 * (1 - u) ** 2

def surf(i, u, th):
    """Point and outward normal on plate i at u along it (0 rear) and angle th from the left flank (pi/2 = top)."""
    t0, t1 = PLATES[i]
    t = t0 + (t1 - t0) * u
    a, b = brad(t) * pscale(u)
    c, s = cos(th), sin(th)
    return axis(t) + V((0, a * c, b * s)), V((-0.25, c / a, s / b)).normalized()

def plate_bone(i):
    return 'rear' if i < 2 else 'body'

def build_body(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', (-0.2, 0, 0.6), (0.3, 0, 0.6), 'root')
    bone('rear', (-0.35, 0, 0.6), (-1.0, 0, 0.5), 'body')
    NR = 13

    def bcol(t, th, co):
        crease = (1 - sin(t * pi * NR) ** 2) ** 6
        c = mix(CREAM, CREAM_D, 0.75 * crease + 0.25 * ss(-0.5, -1.0, sin(th)))
        return mix(c, PL_D, ss(0.15, 0.4, sin(th)))
    ts = [i / 47 for i in range(48)]
    b.tube([axis(t) for t in ts], [brad(t) for t in ts], bw, bcol, n=20, e=2.2, mat=BELLYM, capk=0.5,
           mod=lambda t, th: 1 - 0.045 * (1 - sin(t * pi * NR) ** 2) ** 6 * ss(0.3, -0.1, sin(th)))
    for i, (t0, t1) in enumerate(PLATES):
        us = [j / 8 for j in range(9)]
        pts = [axis(t0 + (t1 - t0) * u) for u in us]
        rad = [brad(t0 + (t1 - t0) * u) * pscale(u) for u in us]

        def edge(u):   # lower edge of the plate: a pointed lobe on the flank
            return 0.16 - 0.26 * sin(pi * min(u * 1.3, 1.0)) ** 2

        def crest(u, s, hi=0.13 + 0.03 * i):   # triangular peak on the rear lip, tallest on the front plates
            return hi * ss(0.74, 1.0, s) ** 1.5 * ss(0.6, 0.0, u) ** 1.3

        def pmod(u, th):
            s = sin(th)
            return (0.76 + 0.24 * ss(edge(u) - 0.10, edge(u) + 0.02, s)) * (1 + crest(u, s))

        def pcol(u, th, co):
            s = sin(th)
            c = mix(PL_D, PL, ss(-0.3, 0.5, s))
            c = mix(c, PL_L, 0.75 * ss(0.25, 0.75, u) * ss(0.2, 0.9, s))          # sheen on the front of each plate
            rimf = max(ss(0.15, 0.03, u), ss(edge(u) + 0.16, edge(u) + 0.04, s), ss(0.035, 0.09, crest(u, s)))
            c = mix(c, mix(RIMC, RIM_L, ss(0.5, 1.0, s)), rimf * 0.95)
            return c
        b.tube(pts, rad, plate_bone(i), pcol, n=24, e=2.2, mod=pmod, capk=0.15)
        for s in (1, -1):
            b.side = s
            p, nr = surf(i, 0.04, 0.55)
            b.spine(p - nr * 0.03, p + nr * 0.06 + V((-0.08, 0, 0.02)), 0.045, plate_bone(i), c0=RIMC, c1=RIM_L)
        b.side = 1
    # tail spikes
    for s in (1, -1):
        b.side = s
        b.spine(axis(0.03) + V((0, 0.06, 0.0)), axis(0.0) + V((-0.16, 0.12, 0.03)), 0.045, 'rear', c0=PL_D, c1=RIMC)
    b.side = 1

def build_growths(b):
    """Glowing pustules, eye-spots on the plates, slime drips and sprouts."""
    for s in (1, -1):
        b.side = s
        for i, u, th, r in ((5, 0.55, 0.75, 0.034), (4, 0.5, 1.05, 0.038), (4, 0.6, 0.35, 0.03), (3, 0.5, 0.8, 0.04),
                            (3, 0.62, 1.25, 0.028), (2, 0.5, 0.95, 0.04), (2, 0.6, 0.35, 0.03), (1, 0.5, 0.75, 0.036),
                            (0, 0.55, 0.9, 0.03)):
            p, nr = surf(i, u, th)
            b.spot(p, nr, r, plate_bone(i))
    b.side = 1
    # big pustules: left flank, right shoulder, rear top (asymmetric, as in the picture)
    for sd, i, u, th, r in ((-1, 4, 0.25, 0.42, 0.105), (1, 5, 0.3, 0.9, 0.085), (1, 1, 0.45, 1.3, 0.07),
                            (-1, 2, 0.3, 1.15, 0.06), (1, 3, 0.3, 0.3, 0.075)):
        b.side = sd
        p, nr = surf(i, u, th)
        bn = plate_bone(i)
        b.blob(p - nr * 0.02, nr.orthogonal().normalized() * r * 1.25, r * 1.25, r * 0.5, bn, mix(PL_D, BROWN, 0.4), up=nr, n=12, k=6)
        b.blob(p + nr * r * 0.35, nr * r, r, r, bn, EYEC, n=12, k=8, mat=GLOW)
        # slime running down from it
        q = p - Z * r * 0.6 + nr * r * 0.5
        b.tube([q, q - Z * 0.12 + nr * 0.02, q - Z * 0.24 + nr * 0.01], [0.022, 0.012, 0.024], bn, LIME, n=7, k=7,
               mat=GLOW, capk=1.0)
    # drips under the plate edges
    for sd, i, u, ln in ((-1, 3, 0.45, 0.16), (-1, 2, 0.5, 0.12), (1, 4, 0.4, 0.14), (1, 2, 0.45, 0.17), (-1, 5, 0.5, 0.10)):
        b.side = sd
        p, nr = surf(i, u, -0.2)
        q = p - nr * 0.03
        b.tube([q + Z * 0.05, q - Z * ln * 0.6, q - Z * ln], [0.016, 0.009, 0.02], plate_bone(i), LIME, n=7, k=7,
               mat=GLOW, capk=1.0)
    # sprouts
    for sd, i, u, th, ln in ((-1, 4, 0.75, 1.0, 0.24), (1, 5, 0.5, 1.25, 0.20), (1, 2, 0.7, 1.1, 0.16)):
        b.side = sd
        p, nr = surf(i, u, th)
        bn = plate_bone(i)
        top = p + nr * ln * 0.55 + V((-0.03, 0, 0.02))
        b.tube([p - nr * 0.02, top], [0.016, 0.011], bn, mix(OLIVE, TAN, 0.4), n=6, k=5)
        side = nr.cross(V((1, 0, 0))).normalized()
        b.leaf(top, top + nr * ln * 0.5 + side * ln * 0.45, ln * 0.2, bn, (1, 0, 0.3), 3)
        b.leaf(top, top + nr * ln * 0.45 - side * ln * 0.4 + V((-0.04, 0, 0)), ln * 0.17, bn, (1, 0, 0.3), 3)
    b.side = 1

HC = V((0.80, 0, 0.45))

def build_head(b):
    b.side = 1
    bone('head', (0.58, 0, 0.5), (1.06, 0, 0.36), 'body')
    hd = V((0.25, 0, -0.075))

    def hcol(t, th, co):
        s = sin(th)
        top = mix(mix(PL, PL_L, 0.6 * ss(0.3, 0.95, s)), mix(RIMC, RIM_L, 0.5), max(ss(0.72, 0.95, t), ss(0.3, 0.1, s)) * 0.9)
        return mix(mix(CREAM, CREAM_D, ss(-0.4, -1.0, s) * 0.6), top, ss(0.0, 0.1, s))
    # face shield above (stepped out), pale face below
    b.blob(HC, hd, 0.30, 0.235, 'head', hcol, n=20, k=12, e=2.3)
    tsh = [HC + hd * f + V((0, 0, 0.03)) for f in (-0.95, -0.5, 0.0, 0.5, 0.92)]
    b.tube(tsh, [(0.30, 0.22), (0.335, 0.255), (0.33, 0.25), (0.26, 0.20), (0.10, 0.08)], 'head',
           lambda t, th, co: mix(mix(PL, PL_L, 0.7 * ss(0.3, 0.95, sin(th)) * ss(0.9, 0.3, t)), mix(RIMC, RIM_L, 0.6),
                                 max(ss(0.6, 0.95, t), ss(0.45, 0.2, sin(th))) * 0.95),
           n=20, k=9, e=2.3, capk=0.3, mod=lambda t, th: 0.72 + 0.28 * ss(0.05, 0.2, sin(th)))
    b.spine(HC + V((-0.16, 0, 0.26)), HC + V((-0.30, 0, 0.42)), 0.07, 'head', c0=RIMC, c1=RIM_L)   # brow crest
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        en = V((0.55, 0.75, 0.25)).normalized()
        ec = HC + V((0.13, 0.20, 0.03))
        b.blob(ec - en * 0.035, en.orthogonal().normalized() * 0.105, 0.105, 0.055, 'head', mix(PL_D, BROWN, 0.5), up=en, n=12, k=6)
        b.blob(ec + en * 0.005, V((0.075, -0.035, -0.02)), 0.07, 0.07, 'head',
               lambda t, th, co: mix(EYEC, L(0.85, 1.0, 0.55), ss(0.5, 1.0, sin(th))), n=12, k=8, mat=GLOW)
        b.spot(HC + V((0.07, 0.10, 0.225)), (0.3, 0.3, 1), 0.026, 'head')
        b.spot(HC + V((-0.07, 0.20, 0.17)), (0.0, 0.6, 0.8), 0.022, 'head')
        # fixed fangs under the face, then the moving outer mandible
        for x, y, ln in ((0.20, 0.05, 0.13), (0.15, 0.13, 0.11)):
            p = HC + V((x, y, -0.15))
            b.spine(p, p + V((0.05, -0.01, -ln)), 0.034, 'head', c0=CREAM, c1=CLAW, mid=p + V((0.05, 0.01, -ln * 0.5)))
        J0, J1 = HC + V((0.10, 0.20, -0.12)), HC + V((0.30, 0.06, -0.30))
        bone('jaw' + sfx, J0, J1, 'head', s)
        b.blob(J0, (0.03, 0, -0.02), 0.045, 0.045, 'jaw' + sfx, mix(CREAM_D, JOINT, 0.5), n=8, k=6)
        b.tube([J0, J0 + V((0.14, 0.03, -0.09)), J1], [(0.036, 0.046), (0.03, 0.04), (0.006, 0.008)], 'jaw' + sfx,
               lambda t, th, co: mix(mix(TAN, CLAW_L, 0.5), CLAW, ss(0.1, 0.6, t)), n=8, k=9, capk=1.5, mat=CLAWM)
    b.side = 1

SH, EL, WR, TIP = V((0.50, 0.34, 0.36)), V((0.90, 0.66, 0.56)), V((1.22, 0.64, 0.44)), V((1.40, 0.52, 0.03))

def build_scythe(b, s):
    """Raptorial foreleg: two green segments and a long dark hooked claw."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ar, fo, cl = 'sarm' + sfx, 'sfore' + sfx, 'sclaw' + sfx
    bone(ar, SH, EL, 'body', s); bone(fo, EL, WR, ar, s); bone(cl, WR, TIP, fo, s)

    def lcol(t, th, co):
        return mix(mix(LEG, LEG_L, ss(-0.2, 0.9, sin(th))), JOINT, max(ss(0.12, 0.0, t), ss(0.86, 1.0, t)))
    b.seg(SH, EL, [(0, (0.065, 0.075)), (0.4, (0.072, 0.088)), (1, (0.06, 0.07))], 7, ar, lcol, n=10, e=2.4)
    b.blob(EL, (0.04, 0, 0), 0.085, 0.09, fo, JOINT, n=10, k=6)
    b.seg(EL, WR, [(0, (0.06, 0.075)), (0.5, (0.068, 0.092)), (1, (0.064, 0.08))], 7, fo, lcol, n=10, e=2.6)
    b.blob(WR, (0.04, 0, -0.02), 0.085, 0.09, cl, JOINT, n=10, k=6)
    path = [WR, V((1.40, 0.62, 0.36)), V((1.47, 0.58, 0.20)), TIP]
    b.tube(path, [(0.055, 0.10), (0.05, 0.105), (0.035, 0.075), (0.004, 0.008)], cl,
           lambda t, th, co: mix(mix(CLAW, CLAW_L, ss(0.55, 1.0, sin(th)) * 0.7), mix(TAN, RIMC, 0.5), ss(0.14, 0.0, t)),
           up=(0.9, -0.2, 0.35), n=10, k=14, e=1.6, capk=2.5, mat=CLAWM)

LEGS = {'a': dict(hip=V((0.30, 0.40, 0.36)), ankle=V((0.50, 0.86, 0.27)), par='body'),
        'b': dict(hip=V((-0.10, 0.43, 0.36)), ankle=V((-0.10, 0.96, 0.27)), par='body'),
        'c': dict(hip=V((-0.52, 0.38, 0.36)), ankle=V((-0.80, 0.84, 0.27)), par='rear')}
L1, L2 = 0.36, 0.42
POLE = V((0, 0.35, 1))

def leg_names(kind, s):
    sfx = '.L' if s > 0 else '.R'
    return tuple('l%s%s%s' % (kind, n, sfx) for n in ('fe', 'ti', 'cl'))

def build_leg(b, s, kind):
    b.side = s
    g = LEGS[kind]
    H, A = g['hip'], g['ankle']
    K, _ = ik2(H, A, L1, L2, POLE)
    out = V((A.x - H.x, A.y - H.y, 0)).normalized()
    T = A + out * 0.09 - Z * 0.265
    fe, ti, cl = leg_names(kind, s)
    bone(fe, H, K, g['par'], s); bone(ti, K, A, fe, s); bone(cl, A, T, ti, s)

    def lcol(t, th, co):
        return mix(mix(LEG, LEG_L, ss(-0.2, 0.9, sin(th))), JOINT, max(ss(0.14, 0.0, t), ss(0.84, 1.0, t)))
    b.blob(H, (K - H).normalized() * 0.07, 0.085, 0.085, g['par'], mix(CREAM_D, LEG, 0.5), n=8, k=6)
    b.seg(H, K, [(0, (0.06, 0.065)), (0.4, (0.07, 0.08)), (1, (0.055, 0.06))], 6, fe, lcol, n=8, e=2.3)
    b.blob(K, (0, 0, 0.04), 0.068, 0.068, ti, JOINT, n=8, k=6)
    b.seg(K, A, [(0, (0.055, 0.062)), (0.45, (0.06, 0.072)), (1, (0.048, 0.052))], 6, ti, lcol, n=8, e=2.3)
    b.blob(A, (0, 0, 0.035), 0.06, 0.06, cl, JOINT, n=8, k=6)
    b.tube([A, A + out * 0.10 - Z * 0.12, T], [(0.04, 0.052), (0.034, 0.046), (0.004, 0.006)], cl,
           lambda t, th, co: mix(mix(TAN, RIMC, 0.4), CLAW, ss(0.05, 0.45, t)), up=out, n=8, k=8, capk=2.0, mat=CLAWM)

def build(b):
    build_body(b)
    build_growths(b)
    build_head(b)
    for s in (1, -1):
        build_scythe(b, s)
        for kind in 'abc':
            build_leg(b, s, kind)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 16, 24
STRIDE, DUTY = 0.34, 0.6
PHASE = {('a', 1): 0.0, ('b', -1): 0.04, ('c', 1): 0.08, ('a', -1): 0.5, ('b', 1): 0.54, ('c', -1): 0.58}   # tripod gait

def legs():
    return [dict(bones=leg_names(kind, s), pole=(POLE.x, POLE.y * s, POLE.z), ph=ph, lift=0.13, s=s, droop=14)
            for (kind, s), ph in PHASE.items()]

def walk(f):
    """Scuttle: tripod gait, the body rocking and the rear end wagging, the scythes pawing alternately."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    fk = {
        'body': (Rz(d(2.5) * sin(w)) @ Rx(d(3.0) * sin(w + 0.6)) @ Ry(d(1.5) * sin(2 * w)),
                 (0, 0.012 * sin(w), 0.018 * cos(2 * w + 0.5))),
        'rear': (Rz(-d(5.0) * sin(w - 0.9)) @ Ry(d(3.0) * sin(2 * w - 1.0)),),
        'head': (Rz(-d(3.0) * sin(w)) @ Ry(d(3.0) * sin(2 * w - 0.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['jaw' + sfx] = (Rz(s * d(7 + 7 * sin(2 * w + 0.4))),)
        fk['sarm' + sfx] = (Ry(d(9.0) * sin(w + o)) @ Rz(s * d(4.0) * sin(w + o + 0.5)),)
        fk['sfore' + sfx] = (Ry(d(7.0) * sin(w + o + 0.7)),)
        fk['sclaw' + sfx] = (Ry(d(10.0) * sin(w + o + 1.4)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

def attack(f):
    """Needle Claws: rear up and spread the scythes (0-7), lunge and hook both down (impact at 10, the right one
    two frames later), bite, settle and return to the rest pose at 24. The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'body': (Ry(d(c([(7, -13, 's'), (10, 7, 'i'), (14, 5, 'o')]))),
                 (c([(7, -0.10, 's'), (10, 0.22, 'i'), (14, 0.18, 'o')]), 0, c([(7, 0.05, 's'), (10, -0.03, 'i'), (14, -0.02, 'o')]))),
        'rear': (Ry(d(c([(7, 8, 's'), (11, -9, 'i'), (16, 4, 'o')]))),),
        'head': (Ry(d(c([(7, -7, 's'), (10, 9, 'i'), (15, 3, 'o')]))),),
    }
    scales = {}
    for s, sfx in ((1, '.L'), (-1, '.R')):
        lag = 0.0 if s > 0 else 2.0
        fk['jaw' + sfx] = (Rz(s * d(c([(7, 30, 's'), (11, -8, 'i'), (15, 6, 'o')]))),)
        fk['sarm' + sfx] = (Rz(s * d(c([(7, 22, 's'), (10, -14, 'i'), (14, -10, 'o')], lag)))
                            @ Ry(d(c([(7, -50, 's'), (10, -22, 'i'), (14, -18, 'o')], lag))),)
        fk['sfore' + sfx] = (Ry(d(c([(7, -28, 's'), (10, 8, 'i'), (14, 6, 'o')], lag))),)
        fk['sclaw' + sfx] = (Ry(d(c([(7, -42, 's'), (10, 25, 'i'), (14, 20, 'o')], lag))),)
        scales['sclaw' + sfx] = 1 + c([(7, 0.0, 's'), (9.5, 0.30, 'i'), (12.5, 0.0, 'o')], lag)   # smear on the swing
    return fk, planted, scales

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing loop from and to the rest pose: the body breathes and rocks over its planted feet, the head looks to
    one side and back with the jaws chewing, the rear end wags slowly, the scythes sway, and one small gesture: the
    left scythe lifts and paws the ground twice (frames 16-36)."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(2 * w)
    paw = curve([(0, 0, 's'), (16, 0, 's'), (21, 1, 's'), (25, 0.25, 's'), (29, 1, 's'), (36, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'body': (Rz(d(7) * sin(w)) @ Rx(d(5) * osc(w, 0.6)) @ Ry(-d(5.0) * br), (0.05 * sin(w), 0, 0.06 * br)),
        'rear': (Rz(d(15) * osc(w, 0.9)) @ Ry(d(5.0) * osc(2 * w, 1.0)),),
        'head': (Rz(d(12) * osc(w, 0.5)) @ Ry(d(5.0) * osc(2 * w, 0.8)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        g = paw if s > 0 else 0.0
        fk['jaw' + sfx] = (Rz(s * d(12) * (0.5 - 0.5 * cos(4 * w))),)
        fk['sarm' + sfx] = (Ry(d(6.0) * osc(w, o) - d(26) * g) @ Rz(s * d(4.0) * osc(w, o + 0.5)),)
        fk['sfore' + sfx] = (Ry(d(6.0) * osc(w, o + 0.7) - d(12) * g),)
        fk['sclaw' + sfx] = (Ry(d(8.0) * osc(w, o + 1.4) - d(16) * g),)
    return fk, planted, {'sclaw.L': 1.0, 'sclaw.R': 1.0}


UNIT = dict(
    slug='brood_mite',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/brood_mite_idle.png',
    describe='a small armoured parasite larva like a woodlouse, with overlapping green back plates, a pale ribbed belly, six legs and two big hooked claws',
    paint_style='overlapping glossy green chitin plates with orange-brown pointed rims, a pale cream ribbed belly, glowing lime pustules and eyes with slime drips, green jointed legs, dark horn claws.',
    build=build,
    materials=MATERIALS + [dict(name='Claw', rough=0.22, coat=0.9)],
    frame=((0.12, 0, 0.50), 2.7),
    limb_bones=('la', 'lb', 'lc', 'sarm', 'sfore', 'sclaw'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=(0.25, 1.0, 0.12),
            trails=[dict(bone='sclaw.L', window=(8.0, 14.5)), dict(bone='sclaw.R', window=(10.0, 16.5))]),
)
run(UNIT, __file__)
