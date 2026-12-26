"""Dread Nosferatu (dread_nosferatu, Nocturne Coven): a gaunt bald vampire lord floating upright in a black and crimson
coat with a bone ribcage and skull plates, spiked steel pauldrons, a high collar and great drooping bat wings. His
attack, Batling Swarm, flings a swarm of blood batlings out of his cloak.
Run: ../kit/unit.sh dread_nosferatu nopaint stills clip=Walk clip=Attack fast"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
GLOWC = L(1.0, 0.10, 0.05)
MATS = [
    dict(name='Skin', rough=0.5, coat=0.1),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glow', color=GLOWC, emit=2.4, rough=0.3),
    dict(name='Membrane', rough=0.7, coat=0.05),
    dict(name='Armour', rough=0.42, coat=0.15, metallic=0.6),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.4, coat=0.3, tile=0.35),
    dict(name='Bone', rough=0.55, coat=0.1),
]
SKINM, CLOTHM, GLOWM, MEMBM, ARMM, HORNM, BONEM = range(7)

SKIN = L(0.88, 0.86, 0.88); SKIN_D = L(0.60, 0.56, 0.63)
BLK = L(0.21, 0.19, 0.23); BLK_L = L(0.33, 0.31, 0.36); BLK_D = L(0.12, 0.11, 0.14)
STEEL = L(0.46, 0.46, 0.52); STEEL_L = L(0.74, 0.74, 0.80); STEEL_D = L(0.27, 0.27, 0.32)
RED = L(0.58, 0.10, 0.11); RED_D = L(0.32, 0.05, 0.07); RED_L = L(0.76, 0.18, 0.15)
BONE = L(0.90, 0.83, 0.64); BONE_D = L(0.58, 0.49, 0.34)
WBONE = L(0.28, 0.24, 0.28); WBONE_L = L(0.46, 0.41, 0.47)
MEMB = L(0.74, 0.16, 0.14); MEMB_D = L(0.46, 0.08, 0.10)
LEATH = L(0.20, 0.12, 0.10)
CLAW = L(0.22, 0.19, 0.22)
X, Y = V((1, 0, 0)), V((0, 1, 0))
LIFT = V((0, 0, 1.0))        # the model is written with its toes at z = 0 and floats this high

def jb(name, head, tail, parent, s=1):
    bone(name, V(head) + LIFT, V(tail) + LIFT, parent, s)

def steel(e0=0.62):
    """Dark steel plate with a pale worn rim along its two edges."""
    return lambda t, th, co: mix(mix(STEEL_D, STEEL, ss(-0.2, 0.9, sin(th))), STEEL_L, ss(e0, 0.92, abs(cos(th))))

def perp(v, d):
    v, d = V(v), V(d).normalized()
    return (v - d * v.dot(d)).normalized()

def sheet(b, P, k, m, wf, cf, mat, th=0.008, size=(1.0, 1.0)):
    """A two-sided surface P(u, t), u across and t along; wf(u, t) -> bone or weights, cf(u, t, face) -> colour
    with face +1 / -1 for the two sides and 0 for the edges."""
    b.charts.append([2 * size[0], size[1], []])
    rows = []
    for i in range(k + 1):
        t = i / k
        ring = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            p = P(u, t)
            if off:
                n = (P(min(u + .01, 1), t) - P(max(u - .01, 0), t)).cross(P(u, min(t + .01, 1)) - P(u, max(t - .01, 0)))
                if n.length > 1e-9:
                    p = p + n.normalized() * th * off
            w = wf(u, t)
            ring.append(b.vert(p, cf(u, t, off), w if isinstance(w, str) else (lambda t_, co_, w=w: w), t))
        rows.append(ring)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [(jj / (2 * m) * 2 * size[0], ii / k * size[1]) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, mat, uv)

def along(curve, t):
    x = max(0.0, min(1.0, t)) * (len(curve) - 1)
    i = min(int(x), len(curve) - 2)
    return curve[i].lerp(curve[i + 1], x - i)

def skull(b, c, n, r, bn, c0=BONE, c1=BONE_D, dark=BLK_D, mat=BONEM):
    """A small skull looking along n: cranium, upper jaw, dark eye sockets and nose."""
    c, n = V(c), V(n).normalized()
    sd = perp(Y, n)
    upv = n.cross(sd)
    upv = upv if upv.z > 0 else -upv
    col = lambda t, th, co: mix(c1, c0, ss(-0.5, 0.6, sin(th)))
    b.blob(c + upv * r * 0.22, upv * r * 0.78, r * 0.78, r * 0.62, bn, col, up=n, n=12, k=8, mat=mat)
    b.blob(c - upv * r * 0.62 + n * r * 0.1, upv * r * 0.45, r * 0.46, r * 0.40, bn, col, up=n, n=10, k=6, e=2.6, mat=mat)
    for sg in (1, -1):
        b.blob(c + n * r * 0.5 + sd * sg * r * 0.33 + upv * r * 0.05, sd * r * 0.24, r * 0.24, r * 0.2, bn, dark, up=n, n=8, k=5, mat=CLOTHM)
        b.blob(c - upv * r * 0.86 + n * r * 0.42 + sd * sg * r * 0.16, upv * r * 0.16, r * 0.10, r * 0.08, bn, c0, up=n, n=6, k=4, mat=mat)
    b.blob(c + n * r * 0.52 - upv * r * 0.32, upv * r * 0.16, r * 0.10, r * 0.14, bn, dark, up=n, n=6, k=4, mat=CLOTHM)

# ------------------------------------------------------------------ torso
PROF = [(0.98, (0.12, 0.10)), (1.06, (0.172, 0.125)), (1.15, (0.178, 0.125)), (1.22, (0.165, 0.115)), (1.32, (0.15, 0.105)),
        (1.42, (0.155, 0.11)), (1.52, (0.175, 0.12)), (1.62, (0.20, 0.13)), (1.72, (0.215, 0.125)), (1.78, (0.20, 0.10)),
        (1.83, (0.105, 0.078)), (1.865, (0.06, 0.056))]

def prof(z):
    for (z0, r0), (z1, r1) in zip(PROF, PROF[1:]):
        if z <= z1:
            f = max(0.0, (z - z0) / (z1 - z0))
            return V(r0).lerp(V(r1), f)
    return V(PROF[-1][1])

def surf(a, z, out=0.0):
    """Point on the torso at height z, a = angle from the front toward the left side."""
    r = prof(z)
    return V((cos(a) * (r[1] + out), sin(a) * (r[0] + out), z))

def tw(t, co):
    a, c = ss(1.22, 1.36, co.z), ss(1.46, 1.58, co.z)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    jb('pelvis', (0, 0, 1.08), (0, 0, 1.28), 'root')
    jb('spine', (0, 0, 1.28), (0, 0, 1.52), 'pelvis')
    jb('chest', (0, 0, 1.52), (0, 0, 1.80), 'spine')
    jb('neck', (0, 0, 1.80), (0.02, 0, 1.92), 'chest')

    def col(t, th, co):
        c = mix(BLK_D, BLK, ss(-0.6, 0.7, sin(th)))
        c = mix(c, BLK_L, 0.5 * sin(co.z * 40) ** 2 * ss(1.3, 1.5, co.z) * ss(1.8, 1.7, co.z))
        if sin(th) > 0 and 1.20 < co.z < 1.56:      # dark leather front panel between two red straps
            c = mix(c, RED, ss(0.085, 0.075, abs(co.y)) * ss(0.035, 0.045, abs(co.y)))
            c = mix(c, LEATH, ss(0.045, 0.035, abs(co.y)))
        return mix(c, LEATH, ss(1.80, 1.83, co.z))
    zs = [0.98 + (1.865 - 0.98) * i / 32 for i in range(33)]
    b.tube([(0.005 * ss(1.3, 1.6, z), 0, z) for z in zs], [tuple(prof(z)) for z in zs], tw, col, up=X, n=24, mat=CLOTHM)
    # neck
    b.tube([(0.005, 0, 1.83), (0.015, 0, 1.89), (0.025, 0, 1.94)], [(0.052, 0.05), (0.047, 0.047), (0.05, 0.05)], 'neck',
           lambda t, th, co: mix(SKIN_D, SKIN, ss(-0.2, 0.7, sin(th))), up=X, k=7, n=12, mat=SKINM)
    # bone ribcage: three pairs of ribs from the sternum round the flanks
    for s in (1, -1):
        b.side = s
        for i, z in enumerate((1.585, 1.515, 1.445)):
            pts = [surf(radians(a), z + 0.035 * sin(radians(a) * 1.3) - 0.012 * i * (a / 105.0), 0.012) for a in (10, 35, 60, 85, 108)]
            b.tube(pts, [(0.022, 0.014), (0.021, 0.014), (0.019, 0.013), (0.016, 0.011), (0.008, 0.006)], tw,
                   lambda t, th, co: mix(BONE_D, BONE, ss(-0.4, 0.5, sin(th))), up=X, k=13, n=8, mat=BONEM, capk=1.0)
        # red straps from the collarbone medallions to the sternum plate, the medallions with their little skulls
        m = surf(radians(52), 1.70, 0.012)
        b.tube([m, surf(radians(28), 1.655, 0.014), surf(radians(8), 1.60, 0.016)], [(0.02, 0.008)] * 3, 'chest', mix(RED, RED_D, 0.3),
               up=X, k=7, n=6, mat=CLOTHM)
        nrm = V((0.8, 0.5, 0.35)).normalized()
        b.blob(m, perp(Z, nrm) * 0.052, 0.046, 0.016, 'chest', steel(0.55), up=nrm, n=5, k=6, e=2.2, mat=ARMM)
        skull(b, m + nrm * 0.018, nrm, 0.026, 'chest', STEEL_L, STEEL, mat=ARMM)
    b.side = 1
    # sternum: a pointed steel shield with a bone skull, and the breastbone below it
    b.tube([(0.142, 0, 1.72), (0.158, 0, 1.66), (0.158, 0, 1.59), (0.148, 0, 1.52), (0.138, 0, 1.44)],
           [(0.075, 0.018), (0.10, 0.022), (0.085, 0.022), (0.05, 0.018), (0.004, 0.004)], 'chest', steel(0.6), up=X, k=13, n=12,
           e=2.6, mat=ARMM, capk=1.0)
    skull(b, (0.186, 0, 1.635), (1, 0, 0.12), 0.058, 'chest')
    b.tube([(0.135, 0, 1.47), (0.128, 0, 1.40), (0.122, 0, 1.33)], [(0.022, 0.012), (0.026, 0.012), (0.004, 0.004)], tw,
           lambda t, th, co: mix(BONE, BONE_D, t * 0.6), up=X, k=7, n=8, mat=BONEM, capk=1.0)
    # belt: red leather with steel buckles and the skull clasp
    b.tube([(0, 0, 1.185), (0, 0, 1.245)], [(0.183, 0.133), (0.172, 0.125)], 'pelvis',
           lambda t, th, co: mix(RED, RED_D, ss(0.5, 0.9, abs(2 * t - 1))), up=X, n=24, mat=CLOTHM, capk=0.1)
    b.blob((0.135, 0, 1.215), (0, 0, 0.075), 0.07, 0.022, 'pelvis', steel(0.55), up=X, n=6, k=7, e=2.2, mat=ARMM)
    skull(b, (0.165, 0, 1.225), (1, 0, 0.05), 0.05, 'pelvis')
    for s in (1, -1):
        b.side = s
        p = surf(radians(42), 1.215, 0.022)
        b.blob(p, (0, 0, 0.03), 0.022, 0.012, 'pelvis', STEEL_L, up=(0.75, 0.66, 0), n=6, k=5, e=3, mat=ARMM)
        # the strap hanging from the belt beside the tabard, with a steel tip
        b.tube([surf(radians(30), 1.19, 0.02), (0.17, 0.10, 1.04), (0.18, 0.105, 0.90)], [(0.02, 0.007)] * 3, 'pelvis',
               lambda t, th, co: mix(RED, STEEL_L, ss(0.86, 0.9, t)), up=X, k=7, n=6, mat=CLOTHM)
    b.side = 1

# ------------------------------------------------------------------ head
def build_head(b):
    b.side = 1
    jb('head', (0.02, 0, 1.92), (0.02, 0, 2.20), 'neck')

    def face(t, th, co):
        c = mix(SKIN_D, SKIN, ss(-0.5, 0.4, sin(th)))
        c = mix(c, SKIN_D, 0.55 * ss(0.05, 0.02, abs(abs(co.y) - 0.06)) * ss(1.93, 1.97, co.z) * ss(2.02, 1.98, co.z) * ss(0, 0.3, sin(th)))  # hollow cheeks
        return c
    b.tube([(0.060, 0, 1.872), (0.050, 0, 1.92), (0.036, 0, 1.98), (0.024, 0, 2.05), (0.008, 0, 2.125), (-0.004, 0, 2.195)],
           [(0.030, 0.036), (0.064, 0.080), (0.085, 0.104), (0.096, 0.120), (0.092, 0.116), (0.052, 0.068)], 'head', face,
           up=X, k=18, n=20, e=2.15, mat=SKINM)
    b.tube([(0.128, 0, 2.045), (0.150, 0, 2.005), (0.150, 0, 1.975)], [(0.012, 0.012), (0.016, 0.018), (0.012, 0.01)], 'head', SKIN,
           up=X, k=7, n=8, mat=SKINM)                                                              # hooked nose
    b.blob((0.122, 0, 1.940), (0, 0.036, 0), 0.012, 0.014, 'head', L(0.16, 0.03, 0.05), up=X, n=8, k=6, mat=CLOTHM)   # mouth
    for s in (1, -1):
        b.side = s
        n = V((1, 0.40, 0.0)).normalized()
        e = V((0.114, 0.045, 2.035))
        ax = perp(V((0, 1, 0.28)), n)
        b.blob(e - n * 0.006, ax * 0.036, 0.024, 0.012, 'head', L(0.25, 0.12, 0.16), up=n, n=10, k=7, mat=SKINM)   # dark socket
        b.blob(e + n * 0.004, ax * 0.028, 0.015, 0.011, 'head', GLOWC, up=n, n=8, k=6, mat=GLOWM)                 # glowing eye
        # scowling brow ridge, low over the nose
        b.tube([(0.134, 0.008, 2.050), (0.128, 0.045, 2.066), (0.098, 0.084, 2.078)], [0.012, 0.013, 0.007], 'head', mix(SKIN, SKIN_D, 0.6),
               k=7, n=6, mat=SKINM)
        b.spine((0.126, 0.019, 1.946), (0.130, 0.019, 1.898), 0.008, 'head', c0=L(0.95, 0.93, 0.88), c1=L(0.95, 0.93, 0.88), mat=BONEM)   # fang
        # long pointed ear
        b.tube([(0.0, 0.088, 2.02), (-0.04, 0.145, 2.065), (-0.10, 0.205, 2.15)], [(0.036, 0.014), (0.042, 0.012), (0.004, 0.004)], 'head',
               lambda t, th, co: mix(SKIN_D, SKIN, 0.3 + 0.7 * t), up=(1, 0.6, 0), k=9, n=8, mat=SKINM, capk=1.0)
    b.side = 1

# ------------------------------------------------------------------ collar and pauldrons
def build_collar(b, s):
    """The high flaring collar: black outside, crimson inside, rising to a point beside each cheek."""
    b.side = s
    phi0 = radians(30)

    def P(u, t):
        phi = phi0 + (pi - phi0) * u
        h = 0.20 + 0.11 * 2.718 ** (-((phi - radians(72)) / radians(30)) ** 2) + 0.03 * ss(radians(120), pi, phi)
        z0 = 1.735 + 0.055 * ss(radians(30), radians(110), phi)
        r = 1.0 + (0.85 + 0.25 * 2.718 ** (-((phi - radians(72)) / radians(34)) ** 2)) * t ** 1.4
        return V((-0.02 + cos(phi) * 0.105 * r - 0.03 * t, sin(phi) * 0.165 * r, z0 + h * t))

    def col(u, t, face):
        edge = max(ss(0.86, 0.95, t), ss(0.07, 0.03, u))
        if face > 0:
            return mix(mix(BLK_D, BLK, t), STEEL, edge)
        return mix(mix(RED_D, RED, 0.3 + 0.7 * t), RED_L, 0.4 * edge)
    sheet(b, P, 8, 16, lambda u, t: 'chest', col, CLOTHM, th=0.008, size=(0.9, 0.35))

def build_shoulders(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    C = V((-0.01, 0.315, 1.80))
    for i, (dz, w, ln) in enumerate(((0.0, 0.17, 0.18), (-0.09, 0.15, 0.16), (-0.17, 0.125, 0.14))):
        c = C + V((0, 0.04 * i, dz))
        o = V((0, 0.8 + 0.12 * i, 0.6 - 0.25 * i)).normalized()
        b.blob(c, X * ln, w, 0.042, 'chest' if i == 0 else 'uarm' + sfx,
               lambda t, th, co: mix(mix(STEEL_D, STEEL, ss(0.0, 1.0, sin(th))), STEEL_L,
                                     ss(0.7, 0.9, abs(cos(th))) * ss(0.3, -0.5, sin(th)) + ss(0.84, 0.95, abs(2 * t - 1))),
               up=o, n=14, k=10, e=2.7, mat=ARMM)
        # the lame's upswept points, front and back, and one out to the side
        for dx, ln2, lift in (((ln * 0.8, 0.16, 0.55), (-ln * 0.8, 0.22, 0.85), (0.0, 0.17, 0.2)) if i == 0 else ((0.0, 0.15 - 0.02 * i, 0.1),)):
            p = c + X * dx + o * 0.03
            d = (V((dx * 1.6, 0.75, lift - 0.25 * i))).normalized()
            b.tube([p - d * 0.03, p + d * ln2 * 0.5, p + d * ln2 + Z * 0.03], [(0.06, 0.016), (0.045, 0.013), (0.004, 0.004)],
                   'chest' if i == 0 else 'uarm' + sfx, steel(0.5), up=o, k=7, n=8, mat=ARMM, capk=1.5)
    # dark thorn inlay on the top lame
    b.tube([C + V((0.10, 0.04, 0.075)), C + V((0.0, 0.07, 0.085)), C + V((-0.10, 0.04, 0.075))], [0.014, 0.02, 0.012], 'chest', STEEL_D,
           k=7, n=6, mat=ARMM)

# ------------------------------------------------------------------ arms
SH, EL, WRI = V((0.0, 0.285, 1.755)), V((-0.04, 0.40, 1.45)), V((0.06, 0.50, 1.19))
HT = V((0.10, 0.53, 1.01))

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    jb(ua, SH, EL, 'chest', s); jb(fa, EL, WRI, ua, s); jb(ha, WRI, HT, fa, s)
    nrm = (EL - SH).cross(WRI - EL).normalized()
    ud, fd = (EL - SH).normalized(), (WRI - EL).normalized()
    b.blob(SH, ud * 0.06, 0.07, 0.07, ua, BLK, n=10, mat=CLOTHM)
    b.seg(SH, EL, [(0, (0.066, 0.066)), (0.5, (0.06, 0.062)), (1, (0.052, 0.052))], 9, ua,
          lambda t, th, co: mix(BLK_D, BLK_L, 0.3 + 0.5 * sin(t * 16) ** 2 * ss(0.3, 1.0, t)), up=nrm, n=12, mat=CLOTHM)
    b.blob(EL, ud * 0.055, 0.058, 0.058, fa, BLK, up=nrm, n=10, mat=CLOTHM)
    # bracer: steel plate, red bands at both ends, a flared cuff at the elbow
    b.seg(EL, WRI, [(0, (0.05, 0.05)), (0.12, (0.078, 0.074)), (0.3, (0.07, 0.066)), (0.8, (0.056, 0.052)), (1, (0.05, 0.046))], 15, fa,
          lambda t, th, co: mix(mix(mix(STEEL_D, STEEL, ss(-0.3, 0.8, abs(sin(th)))), STEEL_L, max(ss(0.07, 0.0, abs(t - 0.13)), ss(0.05, 0.0, abs(t - 0.62)))),
                                RED, max(ss(0.05, 0.02, abs(t - 0.76)), ss(0.05, 0.02, abs(t - 0.92)))),
          up=nrm, n=12, e=2.6, mat=ARMM)
    # glowing rune on the bracer's outer face
    outw = perp(V((0.45, 1, 0)), fd)
    cr_ = fd.cross(outw)
    R = lambda t, o: EL.lerp(WRI, t) + outw * (0.075 - 0.02 * t) + cr_ * o
    for pts in ([R(0.24, 0.02), R(0.34, -0.022), R(0.44, 0.022), R(0.54, -0.016)], [R(0.30, 0.03), R(0.38, 0.034)], [R(0.46, -0.03), R(0.56, -0.03)]):
        b.tube(pts, [0.008] * len(pts), fa, GLOWC, n=5, mat=GLOWM)
    # pale hand with long fingers and dark claws
    hd = (HT - WRI).normalized()
    sd = perp(X, hd)
    palm = sd.cross(hd) * s
    palm = palm if palm.y < 0 else -palm
    b.blob(WRI + hd * 0.05, hd * 0.07, 0.05, 0.026, ha, lambda t, th, co: mix(SKIN_D, SKIN, t), up=palm, n=10, k=8, mat=SKINM)
    for o in (-1.5, -0.5, 0.5, 1.5):
        base = WRI + hd * 0.10 + sd * o * 0.024
        d = (hd + sd * o * 0.20).normalized()
        k1 = base + d * 0.07 + palm * 0.006
        k2 = k1 + d * 0.055 + palm * 0.03
        b.tube([base, k1, k2], [0.013, 0.012, 0.009], ha, SKIN, k=7, n=6, mat=SKINM)
        b.spine(k2 - d * 0.005, k2 + d * 0.06 + palm * 0.05, 0.010, ha, c0=SKIN_D, c1=CLAW, mid=k2 + d * 0.035 + palm * 0.012, mat=HORNM)
    base = WRI + hd * 0.04 + sd * 0.045
    k2 = base + sd * 0.04 + hd * 0.06 + palm * 0.02
    b.tube([base, k2], [0.015, 0.011], ha, SKIN, n=6, k=5, mat=SKINM)
    b.spine(k2, k2 + hd * 0.05 + palm * 0.04, 0.010, ha, c0=SKIN_D, c1=CLAW, mat=HORNM)

# ------------------------------------------------------------------ legs (they hang: FK only)
HP, KN, AN, TOE = V((0.0, 0.10, 1.08)), V((0.05, 0.11, 0.63)), V((-0.01, 0.115, 0.24)), V((0.06, 0.12, 0.0))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    jb(th_, HP, KN, 'pelvis', s); jb(sh_, KN, AN, th_, s); jb(ft, AN, TOE, sh_, s)
    nrm = Y
    td, sdn = (KN - HP).normalized(), (AN - KN).normalized()
    b.seg(HP, KN, [(0, (0.095, 0.10)), (0.4, (0.088, 0.094)), (1, (0.066, 0.068))], 11, th_,
          lambda t, th, co: mix(BLK_D, LEATH, 0.25 + 0.3 * sin(t * 11) ** 2), up=nrm, n=12, mat=CLOTHM)
    kf = perp(X, sdn)
    # pointed knee cop
    b.tube([KN + kf * 0.05 - td * 0.11, KN + kf * 0.075 - td * 0.04, KN + kf * 0.07 + sdn * 0.05, KN + kf * 0.055 + sdn * 0.10],
           [(0.004, 0.004), (0.062, 0.024), (0.07, 0.026), (0.05, 0.02)], sh_, steel(0.6), up=kf, k=9, n=10, e=2.5, mat=ARMM, capk=1.0)
    # greave: steel with a ridge and a red band under the knee
    b.seg(KN, AN, [(0, (0.064, 0.068)), (0.3, (0.068, 0.08)), (0.85, (0.05, 0.054)), (1, (0.052, 0.056))], 12, sh_,
          lambda t, th, co: mix(mix(mix(STEEL_D, STEEL, ss(-0.2, 0.9, sin(th))), STEEL_L, ss(0.92, 0.99, sin(th)) + ss(0.94, 1.0, t)),
                                RED_D, ss(0.04, 0.02, abs(t - 0.12))),
          up=kf, n=12, e=2.3, mat=ARMM)
    # pointed sabaton hanging toe-down, with an ankle plate
    fd = (TOE - AN).normalized()
    ff = perp(X, fd)
    b.blob(AN, sdn * 0.06, 0.06, 0.065, ft, steel(0.7), up=kf, n=10, mat=ARMM)
    b.tube([AN - fd * 0.02, AN.lerp(TOE, 0.35) + ff * 0.02, AN.lerp(TOE, 0.75) + ff * 0.01, TOE],
           [(0.052, 0.058), (0.056, 0.05), (0.042, 0.034), (0.006, 0.008)], ft,
           lambda t, th, co: mix(mix(STEEL_D, STEEL, ss(-0.2, 0.9, sin(th))), STEEL_L, 0.8 * ss(0.05, 0.0, abs(t - 0.45))), up=ff, n=10,
           mat=ARMM, k=9, capk=1.5)
    b.tube([AN + ff * 0.045 - fd * 0.03, AN + ff * 0.075 + fd * 0.04, AN + ff * 0.05 + fd * 0.13], [(0.004, 0.004), (0.05, 0.016), (0.03, 0.012)], ft,
           steel(0.6), up=ff, k=7, n=8, e=2.4, mat=ARMM, capk=1.0)

# ------------------------------------------------------------------ coat skirt, tabard, cape
GZ0, GZ1 = 1.205, 0.26
GPHI0 = radians(38)
GANG = (('coat_f', radians(55)), ('coat_s', radians(112)), ('coat_b', pi))

def coat_r(phi, t):
    r0 = 1 / sqrt((cos(phi) / 0.135) ** 2 + (sin(phi) / 0.185) ** 2) + 0.012
    r1 = 0.33 - 0.04 * cos(phi) + 0.12 * ss(radians(100), pi, phi)
    f = 0.35 * t + 0.65 * t ** 2.0
    return (r0 + (r1 - r0) * f) * (1 + 0.07 * f ** 0.6 * sin(6 * phi + 0.5))

def coat_p(phi, t, push=0.0):
    r = coat_r(phi, t) + push
    z = GZ0 + (GZ1 - GZ0) * t
    return V((cos(phi) * r - 0.10 * t ** 1.5, sin(phi) * r, z))

def coat_w(phi, t, sfx, hold=1.0):
    free = ss(0.06, 0.62, t) * hold
    w = [('pelvis', 1 - free)]
    names = ['coat_f' + sfx, 'coat_s' + sfx, 'coat_b']
    if phi <= GANG[0][1]:
        w.append((names[0], free))
    else:
        for i in (0, 1):
            a0, a1 = GANG[i][1], GANG[i + 1][1]
            if phi <= a1 + 1e-6:
                f = ss(0, 1, (phi - a0) / (a1 - a0))
                w += [(names[i], free * (1 - f)), (names[i + 1], free * f)]
                break
    return w

def build_coat(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    for (name, a) in GANG[:2]:
        jb(name + sfx, coat_p(a, 0.08), coat_p(a, 1.0), 'pelvis', s)
    if s > 0:
        jb('coat_b', coat_p(pi, 0.08), coat_p(pi, 1.0), 'pelvis')

    def phi_of(u):
        return GPHI0 + (pi - GPHI0) * u

    def tend(u, t):
        phi = phi_of(u)
        return t * (1 - 0.11 * abs(sin(phi * 5.5 + 0.4)) ** 1.5 - 0.05 * sin(phi * 13) ** 2)   # ragged hem

    def col(u, t, face):
        phi = phi_of(u)
        if face > 0:                                  # the lining
            return mix(RED_D, RED, 0.2 + 0.5 * t)
        c = mix(BLK_D, BLK_L, 0.25 + 0.6 * (0.5 + 0.5 * sin(6 * phi + 0.5)))
        band = max(ss(0.11, 0.07, u) * ss(0.02, 0.035, u), ss(0.89, 0.93, t) * ss(0.995, 0.97, t))
        return mix(c, RED, band)
    sheet(b, lambda u, t: coat_p(phi_of(u), tend(u, t)), 22, 22, lambda u, t: coat_w(phi_of(u), tend(u, t), sfx), col, CLOTHM,
          th=0.008, size=(1.6, 1.3))
    # tassets: layered steel plates on each hip, each with a thorn point
    for a, z, w, ln in ((radians(58), 1.10, 0.095, 0.12), (radians(60), 0.95, 0.085, 0.11), (radians(108), 1.08, 0.085, 0.12)):
        t = (GZ0 - z) / (GZ0 - GZ1)
        p = coat_p(a, t, push=0.03)
        o = V((cos(a), sin(a), 0.22)).normalized()
        dn = perp(-Z, o)
        b.blob(p, dn * ln, w, 0.026, 'pelvis', steel(0.6), up=o, n=12, k=8, e=2.8, mat=ARMM)
        b.spine(p + dn * ln * 0.75 + o * 0.01, p + dn * (ln + 0.09) + o * 0.02, 0.03, 'pelvis', c0=STEEL, c1=STEEL_L, mat=ARMM)
        b.tube([p - dn * ln * 0.5 + o * 0.024, p + o * 0.03, p + dn * ln * 0.5 + o * 0.024], [0.01, 0.016, 0.008], 'pelvis', STEEL_D,
               k=5, n=6, mat=ARMM)

def build_tabard(b):
    b.side = 1
    T0, T1 = V((0.142, 0, 1.17)), V((0.20, 0, 0.60))
    jb('tab', T0, T1, 'pelvis')

    def tbw(t, co):
        f = ss(1.15, 0.90, co.z)
        return [('pelvis', 1 - f), ('tab', f)]
    # crimson panel with a bone-coloured border, ending in a point
    b.tube([T0, T0.lerp(T1, 0.3) + X * 0.02, T0.lerp(T1, 0.7) + X * 0.012, T1, T1 + V((0.0, 0, -0.13))],
           [(0.075, 0.009), (0.085, 0.009), (0.095, 0.009), (0.10, 0.009), (0.004, 0.004)], tbw,
           lambda t, th, co: mix(mix(RED, RED_D, 0.35 * sin(t * 9) ** 2), BONE, ss(0.70, 0.80, abs(cos(th))) * ss(0.99, 0.93, abs(cos(th))) * ss(0.2, 0.3, t)),
           up=X, k=17, n=12, e=2.6, mat=CLOTHM, capk=1.0)
    b.tube([(0.165, 0, 1.13), (0.19, 0, 1.03), (0.20, 0, 0.94)], [(0.03, 0.012), (0.034, 0.014), (0.004, 0.004)], tbw, steel(0.5),
           up=X, k=7, n=8, e=2.4, mat=ARMM, capk=1.5)

def build_cape(b):
    """The cloak down his back between the wings: black behind, crimson toward the body, ragged at the bottom."""
    b.side = 1
    jb('cape1', (-0.14, 0, 1.74), (-0.24, 0, 1.20), 'chest')
    jb('cape2', (-0.24, 0, 1.20), (-0.34, 0, 0.62), 'cape1')

    def P(u, t):
        v = 2 * u - 1
        tt = t * (1 - 0.13 * abs(sin(u * pi * 4.5)) ** 1.5 - 0.05 * sin(u * 23) ** 2 * (1 - abs(v)))
        w = 0.24 + 0.34 * tt ** 0.8
        x = -0.135 - 0.20 * tt - 0.05 * (1 - v * v) * tt + 0.025 * tt * sin(v * 9)
        return V((x + 0.06 * abs(v) ** 2 * (1 - tt), v * w, 1.79 - 1.19 * tt + 0.03 * (1 - abs(v)) * (1 - tt)))

    def wf(u, t):
        a, c = ss(0.03, 0.40, t), ss(0.45, 0.85, t)
        return [('chest', 1 - a), ('cape1', a * (1 - c)), ('cape2', a * c)]

    def col(u, t, face):
        fold = 0.5 + 0.5 * sin((2 * u - 1) * 9)
        if face > 0:
            return mix(mix(BLK_D, BLK_L, 0.2 + 0.5 * fold), RED_D, 0.6 * ss(0.88, 0.97, t))
        return mix(RED_D, RED, 0.2 + 0.6 * fold)
    sheet(b, P, 18, 16, wf, col, CLOTHM, th=0.008, size=(1.1, 1.3))

# ------------------------------------------------------------------ wings
WR_ = V((-0.16, 0.12, 1.70))
WE, WW = V((-0.44, 0.64, 1.88)), V((-0.54, 1.20, 1.54))
WBODY = V((-0.30, 0.15, 1.05))
FING = [[WW, V((-0.58, 1.70, 1.26)), V((-0.63, 2.10, 0.80)), V((-0.66, 2.30, 0.26))],
        [WW, V((-0.60, 1.52, 1.02)), V((-0.65, 1.72, 0.40))],
        [WW, V((-0.60, 1.26, 0.98)), V((-0.64, 1.28, 0.42))],
        [WW, V((-0.57, 1.00, 1.06)), V((-0.60, 0.86, 0.56))]]
W4H = V((-0.60, 1.50, 1.02))
SWEEP = radians(13)          # the wings are swept forward about the shoulder so the membranes show from the side

def swept(p):
    r = p - WR_
    return WR_ + V((r.x * cos(SWEEP) + r.y * sin(SWEEP), r.y * cos(SWEEP) - r.x * sin(SWEEP), r.z))

WE, WW, W4H = swept(WE), swept(WW), swept(W4H)
FING = [[swept(p) for p in f] for f in FING]

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2, w3, w4 = ('wing%d' % i + sfx for i in (1, 2, 3, 4))
    jb(w1, WR_, WE, 'chest', s); jb(w2, WE, WW, w1, s); jb(w3, WW, W4H, w2, s); jb(w4, W4H, FING[1][-1], w3, s)

    def fw(t, co=None):
        f = ss(0.30, 0.72, t)
        return [(w3, 1 - f), (w4, f)]
    wcol = lambda t, th, co: mix(WBONE, WBONE_L, ss(-0.2, 0.9, sin(th)) * 0.8)
    b.blob(WR_, (WE - WR_).normalized() * 0.08, 0.07, 0.07, 'chest', WBONE, n=10, mat=MEMBM)
    b.tube([WR_, WR_.lerp(WE, 0.5) + V((-0.02, 0, 0.03)), WE], [0.075, 0.066, 0.06], w1, wcol, k=9, n=10, mat=MEMBM)
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.058, 0.058, w2, WBONE_L, n=8, mat=MEMBM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.02, -0.02, 0.03)), WW], [0.062, 0.055, 0.056], w2, wcol, k=9, n=10, mat=MEMBM)
    b.blob(WW, (0, 0, 0.06), 0.07, 0.07, w2, WBONE_L, n=8, mat=MEMBM)
    # the hooked thumb claw over the wrist, and a shorter spur beside it
    b.spine(WW + V((0, 0, 0.02)), WW + V((0.06, 0.26, 0.24)), 0.05, w2, c0=WBONE_L, c1=CLAW, mid=WW + V((0.02, 0.02, 0.20)), mat=HORNM)
    b.spine(WW + V((0, 0.03, 0.0)), WW + V((0.03, 0.22, 0.02)), 0.035, w2, c0=WBONE_L, c1=CLAW, mid=WW + V((0.02, 0.10, 0.06)), mat=HORNM)
    curves = []
    for i, f in enumerate(FING):
        fine = cr(f, 41)
        curves.append(fine)
        nj = 3 if i == 0 else 2
        b.tube(f, [0.056, 0.046, 0.034, 0.022][:len(f) - 1] + [0.014], fw, wcol, k=31, n=8, mat=MEMBM, capk=1.0,
               mod=lambda t, th, nj=nj: 1 + 0.38 * max(0.0, 1 - abs(((t * nj + 0.5) % 1.0) - 0.5) / 0.06) * ss(0.05, 0.15, t) * ss(0.99, 0.9, t))
        tip, d = fine[-1], (fine[-1] - fine[-3]).normalized()
        b.spine(tip - d * 0.02, tip + d * 0.22 + V((0, -0.04, 0)), 0.036, fw if False else w4, c0=WBONE_L, c1=CLAW,
                mid=tip + d * 0.11 + V((0, 0.012, 0)), mat=HORNM)
    inner = [WE, WBODY]
    back = V((-0.9, -0.3, 0.2)).normalized()

    def memb(A, B, sag, scallop, t0=0.0, rag=0.0):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            tt = tt * (1 - scallop * sin(pi * u) * tt - rag * tt * abs(sin(u * pi * 3.5 + 0.7)) * sin(pi * u) ** 0.5)
            return along(A, tt).lerp(along(B, tt), u) + back * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.6 * abs(cos(pi * u)) ** 3 + 0.15 * sin(t * 9 + u * 5) ** 2)
        c = mix(c, RED_L, 0.3 * sin(pi * u) * ss(0.2, 0.9, t))
        c = mix(c, MEMB_D, 0.5 * ss(0.85, 1.0, t))
        return mix(L(0.33, 0.05, 0.07), L(0.17, 0.03, 0.05), 0.7 * abs(cos(pi * u)) ** 2 + 0.3 * ss(0.8, 1.0, t))       # no paint view sees the rear face: match the painted dark crimson front

    def mw(u, t):
        f = ss(0.30, 0.72, t)
        return [(w3, 1 - f), (w4, f)]
    sheet(b, memb(curves[0], curves[1], 0.07, 0.17, 0.04, 0.07), 14, 9, mw, mcol, MEMBM, size=(0.8, 2.0))
    sheet(b, memb(curves[1], curves[2], 0.05, 0.15, 0.04, 0.07), 12, 8, mw, mcol, MEMBM, size=(0.6, 1.4))
    sheet(b, memb(curves[2], curves[3], 0.04, 0.14, 0.04, 0.06), 12, 7, mw, mcol, MEMBM, size=(0.5, 1.2))
    sheet(b, memb(curves[3], inner, 0.04, 0.13, 0.0, 0.05), 12, 8,
          lambda u, t: [(w3, (1 - u) * (1 - 0.5 * (1 - t)) * (1 - ss(0.3, 0.72, t))), (w4, (1 - u) * (1 - 0.5 * (1 - t)) * ss(0.3, 0.72, t)),
                        (w2, (1 - u) * 0.5 * (1 - t)), (w1, u)], mcol, MEMBM, size=(0.8, 1.3))
    sheet(b, memb([WBODY, WR_], [WBODY, WE], 0.0, 0.0, 0.04), 4, 4, lambda u, t: w1, mcol, MEMBM, size=(0.5, 0.6))


def build(b):
    orig = b.vert

    def vert(co, color, bn, t):
        if callable(bn):
            f = bn
            bn = lambda t_, c_: f(t_, c_ - LIFT)
        return orig(co + LIFT, color, bn, t)
    b.vert = vert
    build_torso(b)
    build_head(b)
    build_tabard(b)
    build_cape(b)
    for s in (1, -1):
        build_collar(b, s)
        build_arm(b, s)
        build_shoulders(b, s)
        build_leg(b, s)
        build_coat(b, s)
        build_wing(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 32, 24
d = radians

def walk(f):
    """Flight: the body leans into the motion with the legs trailing, the wings beat slowly from the shoulder with
    the outer wing lagging, the body rises on the downstroke, coat, tabard and cape stream behind."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES
    A = lambda lag=0.0: 16 + 24 * sin(w - lag)            # wing elevation in degrees
    V_ = lambda lag=0.0: cos(w - lag)                     # > 0 while the wing goes up
    lean = d(15 + 2.0 * sin(w - 2.0))
    fk = {
        'pelvis': (Ry(lean), (0, 0, 0.04 - 0.07 * sin(w - 0.35))),
        'spine': (Ry(-d(3.0) + d(1.5) * sin(w - 0.6)),),
        'chest': (Ry(-d(4.0) + d(2.5) * sin(w - 0.9)),),
        'neck': (Ry(-d(5.0)),),
        'head': (Ry(-d(5.0) + d(1.5) * sin(w - 1.4)),),
        'tab': (Ry(d(14) + d(5.0) * sin(w - 1.2)),),
        'coat_b': (Ry(d(13) + d(5.0) * sin(w - 1.8)),),
        'cape1': (Ry(d(9) + d(5.0) * sin(w - 1.5)),),
        'cape2': (Ry(d(10) + d(8.0) * sin(w - 2.3)),),
        'thigh.L': (Ry(-d(20) + d(3) * sin(w - 1.0)),), 'shin.L': (Ry(d(42) + d(4) * sin(w - 1.6)),), 'foot.L': (Ry(d(12)),),
        'thigh.R': (Ry(d(6) + d(3) * sin(w - 1.3)),), 'shin.R': (Ry(d(20) + d(4) * sin(w - 1.9)),), 'foot.R': (Ry(d(14)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['coat_f' + sfx] = (Ry(d(9) + d(4.0) * sin(w - 1.2)) @ Rx(s * d(3.0) * sin(w - 1.0)),)
        fk['coat_s' + sfx] = (Ry(d(12) + d(5.0) * sin(w - 1.6)) @ Rx(s * d(5.0) * sin(w - 1.4)),)
        fk['uarm' + sfx] = (Ry(d(10) + d(3) * sin(w - 1.0)) @ Rx(s * d(16 + 5 * sin(w - 0.8))),)
        fk['farm' + sfx] = (Ry(-d(18) + d(4) * sin(w - 1.4)),)
        fk['hand' + sfx] = (Ry(-d(10) + d(6) * sin(w - 2.0)),)
        fk['wing1' + sfx] = (Rx(s * d(A() * 0.70)) @ Rz(s * d(5.0 * V_())),)
        fk['wing2' + sfx] = (Rx(s * d(A(0.5) * 0.30)),)
        fk['wing3' + sfx] = (Rx(s * d(-14 * V_(0.7))),)
        fk['wing4' + sfx] = (Rx(s * d(-20 * V_(1.2))),)
    return fk, planted, {}

FIRE = 10.0     # pose frame at which the batlings burst out

def attack(f):
    """Batling Swarm: he curls up and wraps the wings forward round himself, arms crossed over the chest (frames
    0-8), then throws arms and wings wide open with the chest arched (8-11, the batlings burst out at 10) and
    settles back to the rest pose by 24."""
    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    wrap = lambda lag=0.0: c([(8, 1.0, 's'), (11, -0.55, 'i'), (15, -0.25, 'o')], lag)
    fk = {
        'pelvis': (Ry(d(c([(8, 6, 's'), (11, -6, 'i'), (15, -2, 'o')]))),
                   (c([(8, -0.05, 's'), (11, 0.04, 'i'), (15, 0.02, 'o')]), 0, c([(8, -0.10, 's'), (11, 0.14, 'i'), (16, 0.05, 'o')]))),
        'spine': (Ry(d(c([(8, 8, 's'), (11, -8, 'i'), (15, -3, 'o')]))),),
        'chest': (Ry(d(c([(8, 12, 's'), (11, -12, 'i'), (15, -5, 'o')]))),),
        'neck': (Ry(d(c([(8, 6, 's'), (11, -4, 'i'), (15, 0, 'o')]))),),
        'head': (Ry(d(c([(8, 12, 's'), (11, -8, 'i'), (16, 0, 's')]))),),
        'tab': (Ry(d(c([(8, -6, 's'), (12, 22, 'i'), (17, -6, 's'), (21, 2, 's')]))),),
        'coat_b': (Ry(d(c([(8, -8, 's'), (12.5, 14, 'i'), (18, -4, 's')]))),),
        'cape1': (Ry(d(c([(8, -5, 's'), (12, 16, 'i'), (17, -4, 's')]))),),
        'cape2': (Ry(d(c([(9, -8, 's'), (13, 24, 'i'), (18.5, -6, 's')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['thigh' + sfx] = (Ry(d(c([(8, -22 if s > 0 else -12, 's'), (11, 8, 'i'), (16, 3, 'o')]))),)
        fk['shin' + sfx] = (Ry(d(c([(8, 34 if s > 0 else 20, 's'), (11.5, 6, 'i'), (16, 3, 'o')]))),)
        fk['coat_f' + sfx] = (Ry(d(c([(8, -6, 's'), (12, 12, 'i'), (17, -4, 's')]))) @ Rx(s * d(c([(8, -4, 's'), (12, 14, 'i'), (17, -3, 's')]))),)
        fk['coat_s' + sfx] = (Ry(d(c([(8, -6, 's'), (12.5, 12, 'i'), (17.5, -4, 's')]))) @ Rx(s * d(c([(8.5, -6, 's'), (12.5, 20, 'i'), (18, -4, 's')]))),)
        # arms: crossed over the chest, then flung out and up to the sides
        fk['uarm' + sfx] = (Rx(s * d(c([(8, -8, 's'), (11, 78, 'i'), (15, 60, 'o')]))) @ Ry(d(c([(8, -38, 's'), (11, 8, 'i'), (15, 4, 'o')]))),)
        fk['farm' + sfx] = (Rx(s * d(c([(8, -50, 's'), (11, 14, 'i'), (15, 8, 'o')]))) @ Ry(d(c([(8, -80, 's'), (11, -8, 'i'), (15, -6, 'o')]))),)
        fk['hand' + sfx] = (Ry(d(c([(8, -20, 's'), (11, -30, 'i'), (16, -8, 's')]))),)
        # wings: swept forward and down round the body, then thrown up and back
        fk['wing1' + sfx] = (Rx(s * d(c([(8, -10, 's'), (11, 34, 'i'), (15, 16, 'o')]))) @ Rz(-s * d(48 * wrap())),)
        fk['wing2' + sfx] = (Rz(-s * d(22 * wrap(0.5))),)
        fk['wing3' + sfx] = (Rx(s * d(c([(8.5, -8, 's'), (11.5, 14, 'i'), (17, -4, 's'), (21, 1, 's')]))) @ Rz(-s * d(26 * wrap(0.8))),)
        fk['wing4' + sfx] = (Rx(s * d(c([(9, -10, 's'), (12.5, 20, 'i'), (18, -6, 's'), (22, 1, 's')]))) @ Rz(-s * d(24 * wrap(1.4))),)
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect: the batlings
FXC = (1.0, 0.05, 0.04)
_src = []

def _origin():
    """Where the swarm comes from: in front of the chest when the wings open (read once from the rig)."""
    if not _src:
        fr = FIRE + 1
        bpy.context.scene.frame_set(int(fr), subframe=fr % 1)
        arm = bpy.data.objects['dread_nosferatuRig']
        pb = arm.pose.bones['chest']
        _src.append(arm.matrix_world @ pb.head.copy() + V((0.15, 0, 0.05)))
    return _src[0]

def batling(yaw, pitch, start, wing, ph, speed=0.34, delay=0.0):
    """One wing of a batling: it leaves the cloak at `start` (offset from the chest), flies `yaw` off straight
    ahead and `pitch` downward, weaving a little, its wing beating up and down as it goes."""
    def seg(fr):
        o = _origin() + V(start)
        dr = (Rz(yaw) @ Ry(pitch) @ V((1, 0, 0)).to_4d()).to_3d().normalized()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        age = max(0.0, fr - (FIRE + 1) - delay)
        p = o + dr * (0.05 + speed * age) + side * 0.07 * sin(age * 0.9 + ph) + upv * 0.05 * sin(age * 1.3 + ph * 2)
        grow = min(1.0, 0.25 + age / 2.5)
        fl = 0.9 * sin(age * 2.4 + ph)
        return p - dr * 0.05 * grow, p + (side * wing * cos(fl) + upv * sin(fl)) * 0.16 * grow - dr * 0.10 * grow
    return seg

def trails():
    f0 = FIRE + 1
    out = [dict(bone='hand.L', window=(f0 - 3.0, f0 + 2.0), reach=1.0, sparks=0, fade=4.0),
           dict(bone='hand.R', window=(f0 - 3.0, f0 + 2.0), reach=1.0, sparks=0, fade=4.0)]
    swarm = ((-52, 14, (0.0, 0.30, 0.0), 0.0), (-30, 30, (0.0, 0.16, -0.25), 0.6), (-12, 20, (0.05, 0.06, 0.05), 0.2),
             (0, 38, (0.05, 0.0, -0.35), 1.0), (12, 18, (0.05, -0.06, 0.10), 0.4), (30, 32, (0.0, -0.16, -0.20), 0.8),
             (52, 12, (0.0, -0.30, 0.0), 0.1), (-20, 46, (0.0, 0.10, -0.55), 1.4), (20, 44, (0.0, -0.10, -0.50), 1.2))
    for i, (yaw, pitch, start, delay) in enumerate(swarm):
        for wing in (1, -1):
            out.append(dict(seg=batling(d(yaw), d(pitch), start, wing, i * 1.7, delay=delay), window=(f0 + delay - 0.5, f0 + delay + 9.0),
                            reach=1.0, sparks=0.25 if wing > 0 else 0, fade=2.2, spark_size=1.2))
    return out

def red_bloom(path):
    """The kit's bloom limited to saturated red pixels: the stock one also blooms his pale skin and the bone."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    r, g, bl = a[:, :, 0:1], a[:, :, 1:2], a[:, :, 2:3]
    bright = a * np.clip((r - 0.80) / 0.18, 0, 1) * (np.maximum(g, bl) < 0.5 * r)
    im = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(rad))).astype(np.float32) / 255 * k for rad, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = red_bloom

UNIT = dict(
    slug='dread_nosferatu',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/dread_nosferatu_idle.png',
    describe='a tall gaunt bald vampire lord with pale skin, pointed ears and glowing red eyes, floating upright in a long black and crimson coat with a bone ribcage and skull plates on the chest, spiked dark steel pauldrons, a high collar and large drooping dark red bat wings',
    paint_style='pale grey-white skin, glowing red eyes, black coat with crimson lining and borders, dark worn steel armour plates, cream bone ribs and skulls, crimson tabard with a bone border, glowing red runes on the bracers, dark red leathery bat wings with black jointed finger bones and claws.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'wing'),
    legs=[],
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=2.4),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack)},
    frame=((-0.10, 0.0, 2.10), 2.3),     # the body, not the 4.7 wide wingspan
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
