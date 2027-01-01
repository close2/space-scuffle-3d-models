"""Soul Ferry (soul_ferry, Nocturne Coven): a soul lantern grown heavy. A round cage of iron bands around a red
soul-fire, with a ring handle, a skull badge on its rune belt and two bat wings with bone fingers, carries a
long cage of ribs and bones on four chains. It is the coven's transport and has no weapon: the looping flight
clip is named Walk, and the Attack clip shows its ability (it sinks, lowers the bone cage to the ground and draws
souls up into it).
Run: ../kit/unit.sh soul_ferry nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *

# ------------------------------------------------------------------ materials and colours
GLOWC = L(1.0, 0.10, 0.06)
SOULC = L(1.0, 0.30, 0.20)
MATS = [
    dict(name='Iron', rough=0.48, coat=0.12, metallic=0.45),
    dict(name='Bone', rough=0.55, coat=0.1),
    dict(name='Glow', color=GLOWC, emit=2.6, rough=0.3),
    dict(name='Membrane', rough=0.72, coat=0.05),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glass', rough=0.25, coat=0.4, emit=0.32),
    dict(name='Fire', rough=0.4, coat=0.0, emit=1.7),
    dict(name='Wood', rough=0.8, coat=0.0),
]
IRONM, BONEM, GLOWM, MEMBM, CLOTHM, GLASSM, FIREM, WOODM = range(8)

IRON = L(0.46, 0.45, 0.48); IRON_D = L(0.30, 0.29, 0.32); STEEL = L(0.82, 0.81, 0.80)
BONE = L(0.95, 0.89, 0.70); BONE_D = L(0.66, 0.57, 0.40); SOCKET = L(0.16, 0.05, 0.05)
CLAW = L(0.30, 0.27, 0.30); CLAW_L = L(0.62, 0.58, 0.60)
MEMB = L(0.72, 0.22, 0.20); MEMB_D = L(0.46, 0.12, 0.12); MEMB_L = L(0.86, 0.38, 0.32)
CLOTH = L(0.66, 0.14, 0.14); CLOTH_D = L(0.40, 0.08, 0.09)
GLASS = L(0.70, 0.04, 0.03); GLASS_L = L(0.90, 0.10, 0.05); GLASS_D = L(0.46, 0.02, 0.03)
FIRE_W = L(1.0, 0.86, 0.45); FIRE_O = L(1.0, 0.46, 0.08); FIRE_R = L(0.96, 0.13, 0.04)
WOOD = L(0.50, 0.32, 0.20); WOOD_D = L(0.30, 0.18, 0.11)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

R = 0.72                    # radius of the lantern cage
CZ = 2.56                   # height of its centre
C = V((0, 0, CZ))
KR, KL = 0.50, 0.96         # radius and half length of the bone cage
KC = V((0, 0, 0.92))        # its centre: the cage hovers about 0.35 above the ground
RIBS = (-KL, -KL / 2, 0.0, KL / 2, KL)
BARS = (0, 42, 90, 138)     # bars of the bone cage, degrees from the top (mirrored)

def sph(az, lat, r=R):
    """Point on the lantern sphere; az and lat in degrees, az 0 = front (+X), 90 = left (+Y)."""
    a, l = d(az), d(lat)
    return C + V((cos(l) * cos(a), cos(l) * sin(a), sin(l))) * r

def rad(az, lat=0.0):
    return (sph(az, lat, 1.0) - C).normalized()

def kdir(a):
    """Radial direction of the bone cage at `a` degrees from the top, toward +Y."""
    return V((0, sin(d(a)), cos(d(a))))

def kp(x, a, r=KR):
    return KC + X * x + kdir(a) * r

def perp(v, a):
    v, a = V(v), V(a).normalized()
    return (v - a * v.dot(a)).normalized()

def about(axis, ang):
    return Matrix.Rotation(ang, 4, axis)

def along(curve_, t):
    x = max(0.0, min(1.0, t)) * (len(curve_) - 1)
    i = min(int(x), len(curve_) - 2)
    return curve_[i].lerp(curve_[i + 1], x - i)

def sharpen(b, deg):
    """Marks the edges of the last tube that bend more than `deg` as sharp, so plates shade flat."""
    fs = b.charts[-1][2]
    for f in fs:
        f.normal_update()
    lim = radians(deg)
    for f in fs:
        for ed in f.edges:
            if len(ed.link_faces) == 2 and ed.calc_face_angle(0.0) > lim:
                ed.smooth = False

def iron(e0=0.72, base=IRON, worn=1.0):
    """Forged iron: mottled grey with worn pale steel along the corner edges of a boxy band."""
    def f(t, th, co):
        c = mix(IRON_D, base, 0.55 + 0.45 * sin(co.z * 23 + co.x * 17) * sin(co.y * 19 + co.x * 5))
        c = mix(c, STEEL, 0.18 * ss(0.2, 1.0, sin(th)))
        return mix(c, STEEL, worn * 0.85 * ss(e0, 0.97, abs(sin(2 * th))))
    return f

def bonec(t, th, co):
    """Old bone: cream, darker underneath and in fine bands along its length."""
    c = mix(BONE_D, BONE, ss(-0.7, 0.5, sin(th)))
    return mix(c, BONE_D, 0.22 * sin(co.x * 31 + co.y * 27 + co.z * 29) ** 2)

def disc(b, c, n, r, thick, bone_, color, mat=IRONM, e=2.0):
    n = V(n).normalized()
    b.blob(c, n.orthogonal().normalized() * r, r, thick, bone_, color, up=n, n=12, k=8, mat=mat, e=e)

def spike(b, base, dirn, ln, r, bone_, n=4, c0=IRON_D, c1=STEEL, mat=IRONM):
    """A forged pyramid spike."""
    base, dirn = V(base), V(dirn).normalized()
    b.tube([base - dirn * r * 0.4, base, base + dirn * ln], [r, r, 0.004], bone_,
           lambda t, th, co: mix(c0, c1, 0.25 + 0.75 * ss(0.3, 1.0, t) * (0.5 + 0.5 * sin(th))), n=n, mat=mat, capk=0.3)
    sharpen(b, 25)

def circle(b, z, r, radii, bone_, color, n=8, k=40, e=5.0, mat=IRONM):
    """A closed horizontal band of radius r at height z; radii = (radial thickness, height)."""
    pts = [V((r * cos(2 * pi * i / k), r * sin(2 * pi * i / k), z)) for i in range(k + 1)]
    b.tube(pts, [radii] * (k + 1), bone_, color, n=n, e=e, up=Z, caps=(False, False), mat=mat)

RUNES = [[[(-0.9, 0.7), (0.0, 0.1), (0.9, 0.8)], [(0.0, 0.1), (-0.1, -0.9)]],
         [[(-0.8, 0.8), (-0.8, -0.7), (0.5, -0.8)], [(0.2, 0.9), (0.8, 0.1), (0.2, -0.2)]],
         [[(-0.8, -0.8), (0.8, 0.8)], [(-0.8, 0.8), (0.8, -0.8)]],
         [[(-0.9, 0.5), (-0.2, 0.9), (0.3, 0.1), (0.9, 0.4)], [(-0.5, -0.8), (0.6, -0.6)]]]

def rune(b, c, n, sz, bone_, kind=0, w=0.011):
    """Angular glowing strokes lying on a surface with normal n."""
    c, n = V(c), V(n).normalized()
    u = perp(Z if abs(n.z) < 0.9 else X, n)
    r = u.cross(n)
    for pl in RUNES[kind % len(RUNES)]:
        b.tube([c + n * w * 0.3 + r * x * sz + u * y * sz for x, y in pl], [w] * len(pl), bone_, GLOWC, n=5, mat=GLOWM, capk=1.0)

def skull(b, c, n, r, bone_, up=Z):
    """A bone skull facing n, with glowing red eyes."""
    c, n = V(c), V(n).normalized()
    u = perp(up, n)
    sd = u.cross(n)
    col = lambda t, th, co: mix(BONE_D, BONE, ss(-0.5, 0.6, sin(th)))
    b.blob(c + u * r * 0.18, n * r * 0.95, r, r * 0.95, bone_, col, up=u, n=12, k=8, mat=BONEM)                    # cranium
    b.blob(c - u * r * 0.62 + n * r * 0.38, u * r * 0.45, r * 0.6, r * 0.42, bone_, col, up=n, n=8, k=6, mat=BONEM, e=3.0)   # jaw
    for sg in (1, -1):
        e = c + n * r * 0.80 + sd * sg * r * 0.40 + u * r * 0.10
        b.blob(e - n * r * 0.10, n * r * 0.20, r * 0.31, r * 0.28, bone_, SOCKET, up=u, n=8, k=5, mat=BONEM)
        b.blob(e + n * r * 0.02, n * r * 0.14, r * 0.21, r * 0.17, bone_, GLOWC, up=u, n=7, k=5, mat=GLOWM)
        b.blob(c - u * r * 0.98 + n * r * 0.62 + sd * sg * r * 0.2, u * r * 0.14, r * 0.07, r * 0.06, bone_, BONE, up=n, n=5, k=4, mat=BONEM)  # fang
    b.blob(c + n * r * 0.90 - u * r * 0.22, u * r * 0.14, r * 0.10, r * 0.12, bone_, SOCKET, up=n, n=6, k=4, mat=BONEM)      # nose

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

def chain(b, A, B, bone_, pitch=0.088, w=0.034, r=0.013):
    """Oval iron links from A to B, every other one turned a quarter."""
    A, B = V(A), V(B)
    ax = (B - A).normalized()
    u = perp(Y if abs(ax.y) < 0.8 else X, ax)
    v = ax.cross(u)
    n = max(2, round((B - A).length / pitch))
    step = (B - A).length / n
    for i in range(n + 1):
        c = A + ax * step * i
        s_ = u if i % 2 else v
        hl = step * 0.72 - w
        pts = []
        for j in range(11):
            a = 2 * pi * j / 10
            pts.append(c + ax * (copysign(hl, cos(a)) + w * cos(a)) + s_ * w * sin(a))
        b.tube(pts, [r] * 11, bone_, lambda t, th, co: mix(IRON_D, STEEL, 0.25 + 0.6 * ss(-0.2, 1.0, sin(th))), n=5,
               up=s_.cross(ax), caps=(False, False))

# ------------------------------------------------------------------ lantern: soul-fire, cage, cap, base
def build_fire(b):
    b.side = 1
    bone('fire', C, C + Z * 0.4, 'body')
    bone('fire2', C, C + Z * 0.4, 'body')
    rg = R * 0.87

    def gcol(t, th, co):
        h = (co.z - CZ) / rg
        c = mix(GLASS_L, GLASS, ss(-1.0, 0.1, h))
        return mix(c, GLASS_D, ss(0.2, 1.0, h))
    b.blob(C, Z * rg, rg, rg, 'body', gcol, n=24, k=16, mat=GLASSM)

    def tongue(az, top, w0, r, bn, seed):
        m = 22
        pts = [sph(az + 16 * sin(i / m * 5.0 + seed) * i / m, -74 + (top + 74) * i / m, r) for i in range(m + 1)]
        rads = [(w0 * (1 - t) ** 0.75 * (0.45 + 0.55 * ss(0.0, 0.18, t)) * (1 + 0.22 * sin(t * 15 + seed)) + 0.004, 0.010)
                for t in (i / m for i in range(m + 1))]
        fcol = lambda t, th, co: mix(mix(FIRE_W, FIRE_O, ss(0.05, 0.55, t + 0.25 * abs(cos(th)))), FIRE_R, ss(0.45, 1.0, t + 0.2 * abs(cos(th))))
        b.tube(pts, rads, bn, fcol, n=8, up=rad(az, -10), mat=FIREM, e=2.0, capk=1.0)
    for i in range(3):       # three tall tongues, and three short ones on a layer that turns the other way
        tongue(120 * i + 20, 56, 0.19, rg + 0.026, 'fire', 1.7 * i)
        tongue(120 * i + 80, 22, 0.15, rg + 0.040, 'fire2', 2.3 * i + 1)
        tongue(120 * i + 75, -15, 0.13, rg + 0.016, 'fire', 3.1 * i + 2)

LAT_TOP, LAT_BOT = 62, -72
ZB = CZ + R * sin(d(-12))       # the belt
Z0 = CZ + R * sin(d(LAT_TOP))   # where the cap sits
CHAIN_TOP = [sph(az, -50, R + 0.035) for az in (42, 138)]     # front and rear chain eyes on the lantern (left side)
CHAIN_BOT = [kp(0.80, 42, KR + 0.05), kp(-0.80, 42, KR + 0.05)]
PIV = V((0, 0, CHAIN_TOP[0].z))  # the bone cage swings about the point between the chain eyes

def build_cage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    m = 22
    for i in range(12):        # flat bars from the base to the cap
        az = 15 + 30 * i
        pts = [sph(az, LAT_BOT + (LAT_TOP - LAT_BOT) * j / m) for j in range(m + 1)]
        b.tube(pts, [(0.046, 0.021)] * (m + 1), 'body', iron(), n=8, e=5.0, up=rad(az, -8), caps=(False, False))
        for lat in ((38, -38) if i % 2 else (13, -60)):
            spike(b, sph(az, lat, R + 0.022), rad(az, lat), 0.060, 0.036, 'body')
        if i % 2 == 0 and abs(sin(d(az))) < 0.9:      # longer spikes round the shoulder, clear of the wings
            spike(b, sph(az, 38, R + 0.02), rad(az, 42), 0.17, 0.045, 'body')
    for lat in (38, 13, -38, -60):
        circle(b, CZ + (R + 0.010) * sin(d(lat)), (R + 0.010) * cos(d(lat)), (0.020, 0.034), 'body', iron())
    # belt: a wide band with runes and diamond studs, the skull badge with its bat wings in front
    rb = (R + 0.012) * cos(d(-12))
    circle(b, ZB, rb, (0.034, 0.090), 'body', iron(0.80), n=10, k=48)
    for az, kind in ((30, 0), (45, 1), (80, 2), (100, 3), (140, 1), (160, 0)):
        for sg in (1, -1):
            o = rad(az * sg)
            rune(b, V((0, 0, ZB)) + o * (rb + 0.036), o, 0.042, 'body', kind + (sg < 0))
    for az in (60, -60, 120, -120, 180):
        o = rad(az)
        p = V((0, 0, ZB)) + o * (rb + 0.02)
        b.tube([p - o * 0.02, p, p + o * 0.075], [0.085, 0.085, 0.004], 'body',
               lambda t, th, co: mix(IRON_D, STEEL, 0.3 + 0.6 * ss(0.2, 1.0, t) * (0.5 + 0.5 * sin(th))), n=4, up=Z + Y * 0.001)
        sharpen(b, 25)
    o = rad(0)
    c = V((0, 0, ZB)) + o * (rb + 0.03)
    disc(b, c, o, 0.17, 0.03, 'body', iron(0.9, worn=0.5))
    skull(b, c + o * 0.07 + Z * 0.015, o - Z * 0.10, 0.145, 'body')
    for s in (1, -1):
        b.side = s
        for j, (a0, a1, lift) in enumerate(((9, 31, 0.11), (9, 27, 0.02))):       # the badge's bat wing: two blades
            pts = [sph(a0 + (a1 - a0) * q, -12, R + 0.062) + Z * (lift * q ** 0.7 + 0.02) for q in (0, 0.35, 0.7, 1.0)]
            b.tube(pts, [(0.012, 0.075), (0.012, 0.062), (0.012, 0.040), (0.010, 0.006)], 'body',
                   lambda t, th, co: mix(IRON_D, STEEL, 0.15 + 0.5 * ss(0.3, 1.0, sin(th))), n=6, up=Z, k=9, e=2.5, capk=1.0)
        for i, eye in enumerate(CHAIN_TOP):     # eyes for the chains on the lower hoop
            o = (eye - C).normalized()
            disc(b, eye - o * 0.02, o, 0.062, 0.035, 'body', iron(0.9, worn=0.5))
    b.side = 1

def build_cap(b):
    b.side = 1
    r0 = R * cos(d(LAT_TOP))
    prof = [(Z0 - 0.03, r0 + 0.035), (Z0, r0 + 0.075), (Z0 + 0.03, r0 + 0.075), (Z0 + 0.05, r0 + 0.03), (Z0 + 0.105, r0 - 0.11),
            (Z0 + 0.12, 0.125), (Z0 + 0.21, 0.105)]

    def ccol(t, th, co):
        c = mix(IRON_D, IRON, 0.55 + 0.45 * sin(co.z * 23 + co.x * 17) * sin(co.y * 19 + co.x * 5))
        return mix(c, STEEL, 0.7 * max(ss(0.025, 0.0, abs(co.z - Z0 - 0.015)), ss(0.02, 0.0, abs(co.z - Z0 - 0.115))))
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body', ccol, n=24, up=X, capk=0.1)
    sharpen(b, 22)
    for i in range(8):
        o = rad(45 * i + 22.5)
        spike(b, V((0, 0, Z0 + 0.065)) + o * (r0 - 0.03), o * 0.5 + Z, 0.085, 0.042, 'body')
    # the lug and the ring handle through it, a ring with thorns
    ZT = Z0 + 0.21
    bone('ring', (0, 0, ZT + 0.04), (0, 0, ZT + 0.5), 'body')
    lug = [V((0, 0.085 * cos(2 * pi * i / 12), ZT + 0.03 + 0.085 * sin(2 * pi * i / 12))) for i in range(13)]
    b.tube(lug, [(0.050, 0.036)] * 13, 'body', iron(0.6), n=6, e=3.5, up=X, caps=(False, False))
    RR = 0.185
    rc = V((0, 0, ZT + 0.07 + RR))
    ring = [rc + V((RR * sin(2 * pi * i / 16), 0, -RR * cos(2 * pi * i / 16))) for i in range(17)]
    b.tube(ring, [(0.058, 0.052)] * 17, 'ring', iron(0.55), n=8, e=3.2, up=Y, caps=(False, False))
    for i in range(7):
        a = 2 * pi * (i + 0.5) / 7 + pi
        o = V((sin(a), 0, -cos(a)))
        if o.z > -0.75:
            spike(b, rc + o * (RR + 0.035), o, 0.085, 0.040, 'ring')

def build_base(b):
    b.side = 1
    zb = CZ + R * sin(d(LAT_BOT))
    r0 = R * cos(d(LAT_BOT))
    prof = [(zb + 0.03, r0 + 0.02), (zb, r0 + 0.06), (zb - 0.03, r0 + 0.06), (zb - 0.06, r0), (zb - 0.11, 0.10)]
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body',
           lambda t, th, co: mix(mix(IRON_D, IRON, 0.5 + 0.5 * sin(co.x * 21) * sin(co.y * 17)), STEEL, 0.6 * ss(0.03, 0.0, abs(co.z - zb + 0.015))),
           n=20, up=X, capk=0.1)
    sharpen(b, 22)
    spike(b, (0, 0, zb - 0.09), (0, 0, -1), 0.20, 0.085, 'body', n=6)

# ------------------------------------------------------------------ wings
# Laid out flat in (span, height) as in the keyframe, then tilted back so the membranes face up and forward toward
# the game camera, with the tips raised and swept back a little.
WR_ = sph(97, 16, R - 0.02)           # the socket on the cage
WM = Rz(radians(10)) @ Rx(radians(18)) @ Ry(radians(-24))
WK = 0.98
WN = (WM @ X).normalized()            # the wing plane's normal (left wing)

def W(span, h, x=0.0):
    return WR_ + (WM @ V((x, span * WK, h * WK)))

WE = W(0.34, 0.06)                    # elbow
WW = W(0.50, 0.56)                    # wrist, the top of the wing
WBODY = sph(100, -14, R + 0.01)
FING = [[WW, W(0.98, 0.62), W(1.50, 0.34), W(1.72, -0.06)],
        [WW, W(0.90, 0.30), W(1.16, -0.04), W(1.24, -0.34)],
        [WW, W(0.66, 0.16), W(0.72, -0.14), W(0.68, -0.44)]]
WMID = 0.46                           # where a finger's outer bone starts

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2 = 'wing1' + sfx, 'wing2' + sfx
    fa = ['fing%da%s' % (i, sfx) for i in range(3)]
    fb = ['fing%db%s' % (i, sfx) for i in range(3)]
    curves = [cr(f, 41) for f in FING]
    bone(w1, WR_, WE, 'body', s); bone(w2, WE, WW, w1, s)
    for i in range(3):
        bone(fa[i], WW, along(curves[i], WMID), w2, s); bone(fb[i], along(curves[i], WMID), curves[i][-1], fa[i], s)
    knuck = lambda t, th: 1 + 0.45 * max(ss(0.05, 0.0, abs(t - 0.34)), ss(0.05, 0.0, abs(t - 0.67)), ss(0.06, 0.0, t))
    claw = lambda t, th, co: mix(CLAW, CLAW_L, 0.2 + 0.6 * ss(0.0, 1.0, sin(th)))
    o = rad(97, 16)
    disc(b, WR_ + o * 0.01, o, 0.13, 0.045, 'body', iron(0.9, worn=0.5))
    b.tube([WR_ - o * 0.02, WR_.lerp(WE, 0.5) + V((-0.01, 0, 0.02)), WE], [0.078, 0.060, 0.064], w1, bonec, k=9, n=10, mat=BONEM,
           mod=lambda t, th: 1 + 0.3 * ss(0.25, 0.0, t) + 0.25 * ss(0.8, 1.0, t))
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.082, 0.082, w2, BONE, n=8, mat=BONEM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.015, -0.015, 0.0)), WW], [0.060, 0.050, 0.058], w2, bonec, k=9, n=10, mat=BONEM)
    b.blob(WW, (0, 0.03, 0.04), 0.090, 0.090, w2, BONE, n=10, mat=BONEM)
    # dark thumb claw standing up on the wrist
    b.tube([WW + WM @ V((0, 0, 0.03)), WW + WM @ V((0.01, -0.02, 0.14)), WW + WM @ V((0.02, 0.03, 0.25)), WW + WM @ V((0.02, 0.11, 0.32))],
           [0.058, 0.050, 0.032, 0.005], w2, claw, k=13, n=8, mat=IRONM, capk=2.0)
    for i, f in enumerate(FING):
        r0 = 0.050 - 0.004 * i
        fw = lambda t, co, i=i: [(fa[i], 1 - ss(WMID - 0.14, WMID + 0.14, t)), (fb[i], ss(WMID - 0.14, WMID + 0.14, t))]
        b.tube(f, [r0, r0 * 0.8, r0 * 0.62, r0 * 0.46], fw, bonec, k=31, n=8, mat=BONEM, capk=1.0, mod=knuck, up=WN)
        tip, dr = curves[i][-1], (curves[i][-1] - curves[i][-4]).normalized()
        b.tube([tip - dr * 0.02, tip + dr * 0.10 + V((0, 0.01, 0)), tip + dr * 0.25 + V((0.0, -0.03, -0.02))], [0.036, 0.026, 0.004], fb[i],
               claw, k=7, n=7, mat=IRONM, capk=1.5)
    inner = [WE, WE.lerp(WBODY, 0.5) + V((-0.02, 0.05, -0.02)), WBODY]
    back = -WN

    def memb(A, B, sag, scallop, t0=0.0, ragged=0.0, seed=0.0):
        def P(u, t):
            tt = t0 + (1 - t0) * t
            cut = scallop * sin(pi * u) + ragged * abs(sin(u * pi * 5 + seed)) * sin(pi * u) ** 0.5
            tt = tt * (1 - cut * tt * tt)
            return along(A, tt).lerp(along(B, tt), u) + back * sag * sin(pi * u) * tt
        return P

    def mcol(u, t, face):
        c = mix(MEMB, MEMB_D, 0.70 * abs(cos(pi * u)) ** 3 + 0.22 * sin(t * 11 + u * 4) ** 2)
        c = mix(c, MEMB_L, 0.55 * sin(pi * u) ** 2 * ss(0.15, 0.8, t))
        return mix(c, MEMB_D, 0.25) if face < 0 else c

    def mw(i):
        def f(u, t):
            w = ss(WMID - 0.14, WMID + 0.14, t)
            return [(fa[i], (1 - u) * (1 - w)), (fb[i], (1 - u) * w), (fa[i + 1], u * (1 - w)), (fb[i + 1], u * w)]
        return f
    sheet(b, memb(curves[0], curves[1], 0.05, 0.17, 0.03, 0.05, 0.4), 12, 10, mw(0), mcol, MEMBM, size=(0.6, 1.3))
    sheet(b, memb(curves[1], curves[2], 0.04, 0.16, 0.03, 0.06, 1.3), 12, 10, mw(1), mcol, MEMBM, size=(0.5, 1.0))

    def iw(u, t):
        w = ss(WMID - 0.14, WMID + 0.14, t)
        f3, f4 = (1 - u) * (1 - 0.5 * (1 - t)) * (1 - w), (1 - u) * (1 - 0.5 * (1 - t)) * w
        return [(fa[2], f3), (fb[2], f4), (w2, (1 - u) * 0.5 * (1 - t)), (w1, u * (1 - 0.6 * t)), ('body', u * 0.6 * t)]
    sheet(b, memb(curves[2], inner, 0.04, 0.13, 0.0, 0.05, 0.9), 12, 12, iw, mcol, MEMBM, size=(0.7, 0.9))

# ------------------------------------------------------------------ the bone cage and its chains
FLAGS = ((0.70, 0.30), (0.22, 0.24), (-0.28, 0.32))      # x and length of the cloth rags on each side bar
LAMP_TOP = kp(-KL - 0.20, 0, KR + 0.02)

def clamp(b, x, a, spike_len=0.12):
    """An iron sleeve where a rib crosses a bar, with a spike pointing outward."""
    o = kdir(a)
    p = kp(x, a)
    b.tube([p - X * 0.062, p + X * 0.062], [(0.086, 0.088)] * 2, 'cage', iron(0.75), n=8, e=5.0, up=o, capk=0.12)
    sharpen(b, 30)
    if spike_len:
        spike(b, p + o * 0.08, o, spike_len, 0.048, 'cage')

def build_bonecage(b):
    b.side = 1
    bone('cage', PIV, PIV - Z * 0.5, 'body')
    k = 32
    for x in RIBS:             # the ribs: hoops of bone
        pts = [kp(x, 360 * i / k) for i in range(k + 1)]
        b.tube(pts, [(0.066, 0.058)] * (k + 1), 'cage', bonec, n=8, up=X, caps=(False, False), mat=BONEM,
               mod=lambda t, th: 1 + 0.10 * sin(t * 2 * pi * 4) ** 2)
    xe = KL + 0.17
    xs = [-xe, -xe + 0.05, -xe + 0.12, -KL + 0.05] + [KL * q for q in (-0.5, 0, 0.5)] + [KL - 0.05, xe - 0.12, xe - 0.05, xe]
    rs = [0.058, 0.078, 0.056, 0.050, 0.046, 0.050, 0.046, 0.050, 0.056, 0.078, 0.058]
    for s in (1, -1):
        b.side = s
        for a in BARS:
            if s < 0 and a == 0:
                continue
            o = kdir(a)
            tg = X.cross(o)
            b.tube([kp(x, a) for x in xs], rs, 'cage', bonec, n=7, up=o, mat=BONEM, capk=0.5)      # a long bone
            for x in (-xe, xe):                                                                  # with knuckle ends
                for sg in (1, -1):
                    b.blob(kp(x * 0.985, a) + tg * sg * 0.042, X * 0.052, 0.048, 0.048, 'cage', BONE, up=o, n=6, k=5, mat=BONEM)
            for i, x in enumerate(RIBS):
                clamp(b, x, a, (0.17 if i % 2 == 0 else 0.11) if a == 0 else (0.0 if a == 42 else 0.12 if a == 90 else 0.10))
        for i, eye in enumerate(CHAIN_BOT):
            o = kdir(42)
            disc(b, eye - o * 0.03, o, 0.060, 0.04, 'cage', iron(0.9, worn=0.5))
    b.side = 1
    for i in range(4):          # cream thorns along the top bar, between the ribs
        x = (RIBS[i] + RIBS[i + 1]) / 2
        b.spine(kp(x, 0, KR + 0.02), kp(x - 0.04, 0, KR + 0.20), 0.036, 'cage', c0=BONE_D, c1=BONE, mat=BONEM)
    # the floor: wooden planks in the bottom of the cage
    zf = KC.z - KR * cos(d(40))

    def wcol(t, th, co):
        plank = abs(sin(co.y * pi / 0.105))
        c = mix(WOOD_D, WOOD, 0.35 + 0.65 * ss(0.10, 0.4, plank))
        return mix(c, WOOD_D, 0.3 * sin(co.x * 23 + co.y * 40) ** 2 + (0.3 if sin(th) < -0.3 else 0.0))
    b.tube([V((x, 0, zf)) for x in (-KL - 0.04, -KL / 2, 0, KL / 2, KL + 0.04)], [(KR * sin(d(40)) - 0.01, 0.026)] * 5, 'cage', wcol,
           n=22, e=7.0, up=Z, mat=WOODM, capk=0.15)
    sharpen(b, 30)
    # the skull on the front rib, on an iron plate
    c = kp(KL + 0.055, 0, KR + 0.03)
    b.tube([c - X * 0.03 - Z * 0.12, c - X * 0.03 + Z * 0.14], [(0.15, 0.03), (0.11, 0.03)], 'cage', iron(0.8), n=8, e=5.0, up=X, capk=0.2)
    skull(b, c + X * 0.08 + Z * 0.03, X - Z * 0.22, 0.16, 'cage')
    for s in (1, -1):
        b.side = s
        sfx = '.L' if s > 0 else '.R'
        # chains from the lantern down to the cage
        for i, nm in enumerate(('chainF', 'chainB')):
            bone(nm + sfx, CHAIN_TOP[i], CHAIN_BOT[i], 'body', s)
            chain(b, CHAIN_TOP[i], CHAIN_BOT[i], nm + sfx)
        # torn red rags hanging from the side bar
        for i, (x, ln) in enumerate(FLAGS):
            fl = 'flag%d%s' % (i, sfx)
            top = kp(x, 90, KR + 0.05) - Z * 0.02
            bot = top - Z * ln + Y * 0.035
            bone(fl, top, bot, 'cage', s)
            b.tube([top + Z * 0.075 - Y * 0.03, top + Z * 0.085 + Y * 0.012, top + Y * 0.022], [(0.085, 0.012)] * 3, 'cage',
                   CLOTH, n=6, up=Y, mat=CLOTHM, capk=0.3)                # the fold over the bar
            m = 12
            pts = [top.lerp(bot, j / m) for j in range(m + 1)]
            rads = [(0.085 * (1 - 0.55 * t ** 1.5) * (1 - 0.35 * abs(sin(t * 13 + i * 2 + 1.0)) * ss(0.25, 0.8, t)) * (1 - ss(0.88, 1.0, t)) + 0.004, 0.008)
                    for t in (j / m for j in range(m + 1))]
            b.tube(pts, rads, fl, lambda t, th, co: mix(CLOTH, CLOTH_D, 0.45 * sin(co.x * 60) ** 2 + 0.45 * ss(0.5, 1.0, t)),
                   n=6, up=Y, mat=CLOTHM, capk=1.0)
    b.side = 1
    # a small lantern hanging from the rear end of the top bar
    bone('lamp', LAMP_TOP, LAMP_TOP - Z * 0.4, 'cage')
    chain(b, LAMP_TOP, LAMP_TOP - Z * 0.11, 'lamp', pitch=0.06, w=0.024, r=0.010)
    lz = LAMP_TOP.z - 0.13
    L0 = V((LAMP_TOP.x, 0, lz))
    hexc = lambda t, th, co: mix(IRON_D, STEEL, 0.2 + 0.6 * ss(0.5, 1.0, abs(sin(3 * th))))
    b.tube([L0 + Z * 0.03, L0, L0 - Z * 0.07, L0 - Z * 0.085], [0.012, 0.035, 0.105, 0.105], 'lamp', hexc, n=6, up=X)       # roof
    sharpen(b, 25)
    b.tube([L0 - Z * 0.085, L0 - Z * 0.15, L0 - Z * 0.245], [0.078, 0.084, 0.066], 'lamp', GLOWC, n=6, up=X, mat=GLOWM, caps=(False, False))
    for i in range(6):
        a = 2 * pi * i / 6
        o = V((cos(a), sin(a), 0))
        b.tube([L0 - Z * 0.08 + o * 0.086, L0 - Z * 0.15 + o * 0.092, L0 - Z * 0.25 + o * 0.074], [0.011] * 3, 'lamp', IRON, n=4)
    b.tube([L0 - Z * 0.24, L0 - Z * 0.265, L0 - Z * 0.29, L0 - Z * 0.36], [0.092, 0.092, 0.05, 0.004], 'lamp', hexc, n=6, up=X)
    sharpen(b, 25)

def build(b):
    build_cage(b)
    build_fire(b)
    build_cap(b)
    build_base(b)
    for s in (1, -1):
        build_wing(b, s)
    build_bonecage(b)
    b.side = 1

# ------------------------------------------------------------------ clips
NF, AF, TRAVEL = 24, 30, 1.6
SIDES = ((1, '.L'), (-1, '.R'))

def T4(v):
    return Matrix.Translation(V(v))

def hang(fk, sc, Rb, Tb, Rc, drop):
    """Poses the lantern (rotation Rb about its centre, offset Tb) and the bone cage hanging under it (rotation Rc
    on top of the lantern's, about the point between the chain eyes, lowered by `drop`), and turns and stretches
    the four chains so they still join the two. Returns the cage's world matrix."""
    Mb = T4(C + V(Tb)) @ Rb @ T4(-C)
    p = Mb @ PIV
    Tc = V((0, 0, -drop))
    Mc = T4(p + Tc) @ Rc @ T4(-p) @ Mb
    fk['body'] = (Rb, Tb)
    fk['cage'] = (Rc, Tc)
    for s, sfx in SIDES:
        for i, nm in enumerate(('chainF', 'chainB')):
            A = V((CHAIN_TOP[i].x, CHAIN_TOP[i].y * s, CHAIN_TOP[i].z))
            B = V((CHAIN_BOT[i].x, CHAIN_BOT[i].y * s, CHAIN_BOT[i].z))
            d0 = Rb.to_3x3() @ (B - A)
            d1 = Mc @ B - Mb @ A
            fk[nm + sfx] = (d0.rotation_difference(d1).to_matrix().to_4x4(),)
            sc[nm + sfx] = d1.length / (B - A).length
    return Mc

def flap(fk, a1, a2, a3, a4, spread=0.0, sweep=0.0, pitch=0.0):
    """Wing angles in degrees, positive up, each joint on top of the one before; spread opens the finger fan; sweep
    swings the wing forward; pitch (positive = leading edge down) keeps the wing flat when the body leans."""
    for s, sfx in SIDES:
        nrm = V((WN.x, WN.y * s, WN.z))
        fk['wing1' + sfx] = (Ry(d(pitch)) @ Rx(s * d(a1)) @ Rz(s * d(sweep)),)
        fk['wing2' + sfx] = (Rx(s * d(a2)),)
        for i in range(3):
            fk['fing%da%s' % (i, sfx)] = (Rx(s * d(a3)) @ about(nrm, s * d(spread) * (1 - i)),)
            fk['fing%db%s' % (i, sfx)] = (Rx(s * d(a4)),)

def fire(fk, sc, Rb, turn, k1, k2):
    """The two flame layers turn against each other about the lantern's axis (`turn` in thirds of a turn: the
    tongues of a layer differ, so every clip passes a multiple of 3) and stretch as they flicker."""
    ax = Rb.to_3x3() @ Z
    fk['fire'] = (about(ax, turn * 2 * pi / 3),)
    fk['fire2'] = (about(ax, -turn * 2 * pi / 3),)
    sc['fire'], sc['fire2'] = k1, k2

def dangle(fk, flag, lamp, ring):
    """Rags, the small lantern and the ring handle swing fore and aft (degrees, positive = trailing)."""
    for s, sfx in SIDES:
        for i in range(len(FLAGS)):
            fk['flag%d%s' % (i, sfx)] = (Ry(d(flag(i + (0.4 if s < 0 else 0.0)))),)
    fk['lamp'] = (Ry(d(lamp)),)
    fk['ring'] = (Ry(d(ring)),)

def fly(f):
    """Flying, one wing beat per loop: the lantern leans into the motion and rises on the downstroke; the bone cage
    hangs nearly level under it, trailing a little and swinging behind the beat; rags, the small lantern and the
    ring handle trail and swing; the soul-fire makes one whole turn and flickers."""
    w = 2 * pi * (f % NF) / NF
    lean = 11 + 2.5 * sin(w - 0.9)
    Rb = Ry(d(lean)) @ Rx(d(1.5 * sin(w)))
    fk, sc = {}, {}
    hang(fk, sc, Rb, (0.03 * sin(w - 1.2), 0, -0.09 * sin(w - 0.35)),
         Ry(d(-0.72 * lean + 3.0 + 3.5 * sin(w - 1.9))) @ Rx(d(2.0 * sin(w - 1.2))), 0.02 * sin(w - 1.5))
    fire(fk, sc, Rb, 3.0 * f / NF, 1 + 0.045 * sin(2 * w), 1 + 0.05 * sin(2 * w + 2.1))
    flap(fk, -6 + 27 * sin(w), -2 + 16 * sin(w - 0.9), 13 * sin(w - 1.6), 15 * sin(w - 2.3), spread=-2 + 7 * cos(w - 0.4),
         sweep=4 * cos(w), pitch=-0.8 * lean + 6 * cos(w))
    dangle(fk, lambda o: 16 + 12 * sin(w - 2.2 - 0.9 * o), 12 + 9 * sin(w - 2.6), -8 + 7 * sin(w - 1.6))
    return fk, planted, sc

IDLE_FRAMES = 48

def idle(f):
    """Hovering in place, from and to the rest pose: two wing beats with the fingers lagging, the lantern rising on
    each downstroke, drifting up and down and turning a little from side to side; the bone cage swings under it
    like a pendulum, fore and aft twice and once from side to side; rags, the small lantern and the ring handle swing; the soul-fire
    makes one whole turn and flares four times."""
    w = 2 * pi * f / IDLE_FRAMES
    b2 = 2 * w
    Rb = Rz(d(7.0 * sin(w))) @ Ry(d(3.0 * osc(b2, 0.9))) @ Rx(d(3.0 * osc(w, 0.6)))
    fk, sc = {}, {}
    hang(fk, sc, Rb, (0, 0, 0.08 * sin(w) - 0.08 * osc(b2, 0.4)),
         Ry(d(7.0 * sin(b2))) @ Rx(d(6.0 * sin(w))), 0.025 * osc(b2, 1.2))
    fire(fk, sc, Rb, 3.0 * f / IDLE_FRAMES, 1 + 0.10 * sin(4 * w), 1 + 0.12 * osc(4 * w, 2.1))
    flap(fk, 24 * sin(b2), 14 * osc(b2, 0.9), 12 * osc(b2, 1.6), 14 * osc(b2, 2.3), spread=6 * (cos(b2 - 0.4) - cos(0.4)),
         sweep=3 * (cos(b2) - 1), pitch=5 * (cos(b2) - 1))
    dangle(fk, lambda o: 14 * osc(b2, 2.2 + 0.9 * o), 16 * osc(b2, 2.6), 9 * osc(b2, 1.6))
    return fk, planted, sc

def attack(f):
    """The ferry's ability, taking souls aboard: it lifts its wings and rises (0-5), sinks with one beat while the
    chains pay out and the bone cage drops to the ground (5-11), holds there trembling with the soul-fire flaring
    while the souls spiral up into the cage and on into the lantern (11-22), then hauls the cage up and settles
    into the rest pose (22-30)."""
    on = curve([(0, 0, 's'), (9, 0, 's'), (12, 1, 's'), (21, 1, 's'), (25, 0, 's')], f)
    bz = curve([(0, 0, 's'), (5, 0.10, 's'), (11, -0.13, 'i'), (21, -0.12, 's'), (26, 0.03, 's'), (AF, 0, 's')], f)
    drop = curve([(0, 0, 's'), (5, -0.03, 's'), (11, 0.22, 'i'), (13, 0.19, 's'), (21, 0.20, 's'), (27, -0.02, 's'), (AF, 0, 's')], f)
    lean = curve([(0, 0, 's'), (5, -5, 's'), (11, 6, 'i'), (21, 4, 's'), (AF, 0, 's')], f)
    a1 = curve([(0, 0, 's'), (5, 34, 's'), (10, -24, 'i'), (15, -10, 's'), (21, -14, 's'), (25, 12, 's'), (AF, 0, 's')], f)
    a3 = curve([(0, 0, 's'), (5, 10, 's'), (8, 22, 's'), (12, -16, 's'), (21, -8, 's'), (26, 10, 's'), (AF, 0, 's')], f)
    flare = curve([(0, 1, 's'), (6, 0.92, 's'), (12, 1.12, 's'), (21, 1.10, 's'), (AF, 1, 's')], f)
    sway = curve([(0, 0, 's'), (11, 4, 's'), (14, -3, 's'), (18, 2, 's'), (22, -1.5, 's'), (26, 1, 's'), (AF, 0, 's')], f)
    Rb = Ry(d(lean)) @ Rx(d(0.8 * on * sin(f * 2.6)))
    fk, sc = {}, {}
    hang(fk, sc, Rb, (0, 0, bz + 0.012 * on * sin(f * 2.9)), Ry(d(-0.7 * lean + sway)), drop)
    turn = curve([(0, 0, 's'), (AF, 3, 's')], f)       # one whole turn: the layers end where they began
    fire(fk, sc, Rb, turn, flare * (1 + 0.05 * on * sin(f * 2.3)), flare * (1 + 0.06 * on * sin(f * 2.3 + 2.1)))
    flap(fk, a1 + 2.5 * on * sin(f * 2.2), 0.5 * a1, a3, 1.2 * a3, spread=4 * on, pitch=-0.8 * lean)
    dangle(fk, lambda o: curve([(0, 0, 's'), (8, -14, 's'), (12, 16, 's'), (16, -9, 's'), (20, 6, 's'), (25, -5, 's'), (AF, 0, 's')], f - 0.6 * o),
           curve([(0, 0, 's'), (9, -16, 's'), (13, 14, 's'), (18, -9, 's'), (23, 5, 's'), (AF, 0, 's')], f),
           curve([(0, 0, 's'), (6, 8, 's'), (12, -12, 's'), (17, 7, 's'), (23, -3, 's'), (AF, 0, 's')], f))
    return fk, planted, sc

def fx_trails():
    """Scene frame = pose frame + 1. A glowing circle sweeps round on the ground under the lowered cage; six souls
    spiral in from it and up into the cage; a column of glow then climbs from the cage into the lantern."""
    trails = []
    GZ = 0.035
    for ph in (0.0, pi):
        def ring(fr, ph=ph):
            a = ph + (fr - 10) * 0.62
            o = V((cos(a) * 1.25, sin(a) * 0.95, 0))
            return V((0, 0, GZ)) + o * 0.62, V((0, 0, GZ)) + o
        trails.append(dict(seg=ring, window=(10.5, 22.5), reach=1.0, sparks=0.20, fade=6.0, color=GLOWC))
    for i in range(6):
        f0 = 11.0 + 1.1 * i

        def soul(fr, i=i, f0=f0):
            t = max(0.0, min(1.0, (fr - f0) / 8.5))
            a = i * pi / 3 + 0.5 + 4.4 * t
            r = 1.05 * (1 - t) ** 0.8 + 0.08
            p = V((cos(a) * r * 1.25, sin(a) * r, 0.14 + 0.62 * t ** 1.4))
            return p - Z * 0.12, p + Z * 0.12
        trails.append(dict(seg=soul, window=(f0, f0 + 8.5), reach=1.0, sparks=0.07, fade=5.0, spark_size=1.3))
    for sg in (1, -1):
        def rise(fr, sg=sg):
            t = max(0.0, min(1.0, (fr - 18.5) / 7.0))
            z = 0.65 + 1.25 * t
            a = 5.0 * t + (0 if sg > 0 else pi)
            o = V((cos(a), sin(a), 0)) * (0.30 - 0.14 * t)
            return V((0, 0, z)) + o * 0.3, V((0, 0, z)) + o
        trails.append(dict(seg=rise, window=(18.5, 25.5), reach=1.0, sparks=0.05, fade=5.0))
    return trails

UNIT = dict(
    slug='soul_ferry',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/soul_ferry_idle.png',
    describe='a floating transport: a round lantern cage of dark iron bands around a glowing red soul-fire, with an iron ring handle on its cap, a rune belt with a bone skull badge, iron spikes and two red bat wings with bone fingers; under it, on four iron chains, hangs a long cylindrical cage made of bone ribs and long bones joined by spiked iron clamps, with a wooden floor, a skull with red eyes at its front, torn red rags and a small red lantern at its rear',
    paint_style='forged dark grey iron bands with worn pale edges, pyramid studs and spikes, glowing red runes, a bright red and orange fire behind red glass inside the round cage, cream bone wing fingers with dark claws and dark red leathery membranes with torn edges, cream old bones with brown shading for the hanging cage, dark iron clamps and chains, brown wooden planks, torn dark red cloth.',
    build=build,
    materials=MATS,
    limb_bones=('wing', 'fing', 'flag', 'chain'),
    legs=[],
    frame=((0.0, 0.0, 2.0), 3.15),
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Attack': dict(frames=AF, pose=attack, loop=False),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=SOULC, trails=fx_trails()),
)
run(UNIT, __file__)
