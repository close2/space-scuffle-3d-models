"""Soul Lantern (soul_lantern, Nocturne Coven): a round floating lantern, a cage of iron bands around a red soul-fire,
with a ring handle on its spiked cap, bone skulls on its collar and belt, and two small bat wings. It has no weapon
and no ability (the coven's supply flyer), so it has a Walk (flying) and an Idle clip and no Attack.
Run: ../kit/unit.sh soul_lantern nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import unitkit

# ------------------------------------------------------------------ materials and colours
GLOWC = L(0.95, 0.09, 0.05)
MATS = [
    dict(name='Iron', rough=0.48, coat=0.12, metallic=0.45),
    dict(name='Bone', rough=0.55, coat=0.1),
    dict(name='Glow', color=GLOWC, emit=1.4, rough=0.3),   # constant, takes no paint: kept low so it does not read as flat neon on the painted model
    dict(name='Membrane', rough=0.72, coat=0.05),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glass', rough=0.25, coat=0.4, emit=0.32),
    dict(name='Fire', rough=0.4, coat=0.0, emit=1.7),
    dict(name='WingBone', rough=0.55, coat=0.1),
]
IRONM, BONEM, GLOWM, MEMBM, CLOTHM, GLASSM, FIREM, WBONEM = range(8)

IRON = L(0.40, 0.39, 0.41); IRON_D = L(0.27, 0.26, 0.28); STEEL = L(0.78, 0.77, 0.76); SOOT = L(0.13, 0.12, 0.13)
BONE = L(0.93, 0.87, 0.68); BONE_D = L(0.62, 0.54, 0.38); SOCKET = L(0.16, 0.05, 0.05)
HORNC = L(0.86, 0.76, 0.55); HORN_D = L(0.45, 0.36, 0.26)
MEMB = L(0.68, 0.22, 0.22); MEMB_D = L(0.44, 0.12, 0.13); MEMB_L = L(0.82, 0.36, 0.32); MEMB_B = L(0.33, 0.09, 0.10)
WBONE = L(0.27, 0.18, 0.20); WBONE_L = L(0.45, 0.34, 0.36)   # the backs no paint view sees: matched to the painted bones
CLOTH = L(0.62, 0.14, 0.15); CLOTH_D = L(0.38, 0.08, 0.09)
GLASS = L(0.66, 0.03, 0.03); GLASS_L = L(0.85, 0.07, 0.04); GLASS_D = L(0.42, 0.02, 0.03)
FIRE_W = L(1.0, 0.86, 0.45); FIRE_O = L(1.0, 0.46, 0.08); FIRE_R = L(0.96, 0.13, 0.04)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians

R = 0.86                    # radius of the cage
CZ = 1.80                   # height of its centre (the lantern hovers: its lowest spike is about 0.7 up)
C = V((0, 0, CZ))

def sph(az, lat, r=R):
    """Point on the cage sphere; az and lat in degrees, az 0 = front (+X), 90 = left (+Y)."""
    a, l = d(az), d(lat)
    return C + V((cos(l) * cos(a), cos(l) * sin(a), sin(l))) * r

def rad(az, lat=0.0):
    return (sph(az, lat, 1.0) - C).normalized()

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

def disc(b, c, n, r, thick, bone_, color, mat=IRONM, e=2.0):
    n = V(n).normalized()
    b.blob(c, n.orthogonal().normalized() * r, r, thick, bone_, color, up=n, n=12, k=8, mat=mat, e=e)

def spike(b, base, dirn, ln, r, bone_, n=4, c0=IRON_D, c1=STEEL, mat=IRONM):
    """A forged pyramid spike."""
    base, dirn = V(base), V(dirn).normalized()
    b.tube([base - dirn * r * 0.4, base, base + dirn * ln], [r, r, 0.004], bone_,
           lambda t, th, co: mix(c0, c1, 0.25 + 0.75 * ss(0.3, 1.0, t) * (0.5 + 0.5 * sin(th))), n=n, mat=mat, capk=0.3)
    sharpen(b, 25)

def circle(b, z, r, radii, bone_, color, n=10, k=48, e=5.0, mat=IRONM):
    """A closed horizontal band of radius r at height z; radii = (radial thickness, height)."""
    pts = [V((r * cos(2 * pi * i / k), r * sin(2 * pi * i / k), z)) for i in range(k + 1)]
    b.tube(pts, [radii] * (k + 1), bone_, color, n=n, e=e, up=Z, caps=(False, False), mat=mat)

RUNES = [[[(-0.9, 0.7), (0.0, 0.1), (0.9, 0.8)], [(0.0, 0.1), (-0.1, -0.9)]],
         [[(-0.8, 0.8), (-0.8, -0.7), (0.5, -0.8)], [(0.2, 0.9), (0.8, 0.1), (0.2, -0.2)]],
         [[(-0.8, -0.8), (0.8, 0.8)], [(-0.8, 0.8), (0.8, -0.8)]],
         [[(-0.9, 0.5), (-0.2, 0.9), (0.3, 0.1), (0.9, 0.4)], [(-0.5, -0.8), (0.6, -0.6)]]]

def rune(b, c, n, sz, bone_, kind=0, w=0.012):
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

# ------------------------------------------------------------------ soul-fire
def build_fire(b):
    b.side = 1
    bone('fire', C, C + Z * 0.4, 'body')
    bone('fire2', C, C + Z * 0.4, 'body')

    def gcol(t, th, co):
        h = (co.z - CZ) / 0.74
        c = mix(GLASS_L, GLASS, ss(-1.0, 0.1, h))
        return mix(c, GLASS_D, ss(0.2, 1.0, h))
    b.blob(C, Z * 0.74, 0.74, 0.74, 'body', gcol, n=28, k=18, mat=GLASSM)

    def tongue(az, top, w0, r, bn, seed):
        m = 26
        pts = []
        for i in range(m + 1):
            t = i / m
            pts.append(sph(az + 16 * sin(t * 5.0 + seed) * t, -76 + (top + 76) * t, r))
        rads = [(w0 * (1 - t) ** 0.75 * (0.45 + 0.55 * ss(0.0, 0.18, t)) * (1 + 0.22 * sin(t * 15 + seed)) + 0.004, 0.012)
                for t in (i / m for i in range(m + 1))]
        fcol = lambda t, th, co: mix(mix(FIRE_W, FIRE_O, ss(0.05, 0.55, t + 0.25 * abs(cos(th)))), FIRE_R, ss(0.45, 1.0, t + 0.2 * abs(cos(th))))
        b.tube(pts, rads, bn, fcol, n=8, up=rad(az, -10), mat=FIREM, e=2.0, capk=1.0)
    for i in range(3):       # three tall tongues, and three short ones on a layer that turns the other way
        tongue(120 * i + 20, 58, 0.20, 0.770, 'fire', 1.7 * i)
        tongue(120 * i + 80, 22, 0.16, 0.790, 'fire2', 2.3 * i + 1)
        tongue(120 * i + 75, -15, 0.14, 0.760, 'fire', 3.1 * i + 2)

# ------------------------------------------------------------------ cage
Z0 = CZ + R * sin(d(46))        # where the collar sits
ZT = Z0 + 0.46                  # top of the cap's neck
ZB = CZ + R * sin(d(-12))       # the belt
BELT_SK = (30, 90, 150)         # azimuths of the belt skulls (mirrored)
COLLAR_SK = (0, 60, 120, 180)

def build_cage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    # eight flat bars from the bottom cap to the collar, with a pyramid stud where each crosses a hoop
    for i in range(8):
        az = 22.5 + 45 * i
        pts = [sph(az, -70 + 118 * j / 24) for j in range(25)]
        b.tube(pts, [(0.064, 0.026)] * 25, 'body', iron(), n=8, e=5.0, up=rad(az, -8), caps=(False, False))
        for lat in (27, -47):
            spike(b, sph(az, lat, R + 0.03), rad(az, lat), 0.075, 0.042, 'body')
        # an arrow head under the collar
        spike(b, sph(az, 41, R + 0.02), sph(az, 30) - sph(az, 41), 0.17, 0.060, 'body', n=3)
    for lat in (27, -47):
        circle(b, CZ + (R + 0.012) * sin(d(lat)), (R + 0.012) * cos(d(lat)), (0.024, 0.042), 'body', iron())
    # belt: a wide band with runes, cloth wraps and spikes
    circle(b, ZB, 0.875, (0.040, 0.115), 'body', iron(0.80), n=12)
    for az, kind in ((12, 0), (-12, 1), (168, 2), (-168, 3), (49, 1), (-49, 2), (71, 3), (-71, 0), (109, 2), (-109, 1), (131, 0), (-131, 3)):
        o = rad(az)
        rune(b, V((0, 0, ZB)) + o * 0.917, o, 0.052, 'body', kind)
    for az in (60, -60, 120, -120):
        spike(b, V((0, 0, ZB)) + rad(az) * 0.90, rad(az, -6), 0.30, 0.075, 'body')
    for az in (0, 180):
        o = rad(az); tg = Z.cross(o)
        for sg in (1, -1):
            ax = (tg + Z * 0.45 * sg).normalized()
            p = V((0, 0, ZB)) + o * (0.877 + 0.004 * sg)
            b.tube([p - ax * 0.035, p + ax * 0.035], [(0.056, 0.135)] * 2, 'body',
                   lambda t, th, co: mix(CLOTH, CLOTH_D, 0.6 * sin(th * 3 + co.z * 30) ** 2), n=10, e=4.0, up=perp(Z, ax), mat=CLOTHM, capk=0.15)
    for s in (1, -1):
        b.side = s
        for az in BELT_SK:
            o = rad(az)
            c = V((0, 0, ZB)) + o * 0.925
            disc(b, c, o, 0.25, 0.035, 'body', iron(0.9, worn=0.5))
            tg = Z.cross(o)
            for j in range(8):
                w = 2 * pi * (j + 0.5) / 8
                dr = tg * cos(w) + Z * sin(w)
                spike(b, c + dr * 0.21 + o * 0.01, dr + o * 0.15, 0.14, 0.055, 'body', n=3)
            skull(b, c + o * 0.115 + Z * 0.02, o - Z * 0.12, 0.195, 'body')
    b.side = 1

def build_cap(b):
    b.side = 1
    prof = [(Z0 - 0.04, 0.585), (Z0, 0.640), (Z0 + 0.025, 0.640), (Z0 + 0.045, 0.600), (Z0 + 0.19, 0.505), (Z0 + 0.205, 0.545),
            (Z0 + 0.235, 0.545), (Z0 + 0.255, 0.470), (Z0 + 0.36, 0.215), (Z0 + 0.375, 0.165), (Z0 + 0.46, 0.150)]

    def ccol(t, th, co):
        h = co.z - Z0
        c = mix(IRON_D, IRON, 0.55 + 0.45 * sin(co.z * 23 + co.x * 17) * sin(co.y * 19 + co.x * 5))
        lip = max(ss(0.03, 0.0, abs(h - 0.012)), ss(0.02, 0.0, abs(h - 0.22)), ss(0.02, 0.0, abs(h - 0.37)))
        c = mix(c, STEEL, 0.7 * lip)
        return mix(c, IRON_D, 0.5 * ss(0.25, 0.30, h) * (0.4 + 0.6 * abs(sin(3 * th))))   # forged plates on the cone
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body', ccol, n=28, up=X, capk=0.1)
    sharpen(b, 22)
    for i, az in enumerate((30, 90, 150, -30, -90, -150)):
        o = rad(az)
        rune(b, V((0, 0, Z0 + 0.117)) + o * 0.560, o + Z * 0.6, 0.050, 'body', i)
        spike(b, V((0, 0, Z0 + 0.29)) + o * 0.37, o * 0.42 + Z, 0.31, 0.082, 'body')
    for s in (1, -1):
        b.side = s
        for az in COLLAR_SK:
            if s < 0 and az in (0, 180):
                continue
            o = rad(az)
            skull(b, V((0, 0, Z0 + 0.14)) + o * 0.615, o + Z * 0.28, 0.15, 'body')
    b.side = 1
    # the lug (a link across the lantern) and the big ring handle through it
    bone('ring', (0, 0, ZT + 0.08), (0, 0, ZT + 0.68), 'body')
    lug = [V((0, 0.13 * cos(2 * pi * i / 16), ZT + 0.06 + 0.13 * sin(2 * pi * i / 16))) for i in range(17)]
    b.tube(lug, [(0.075, 0.050)] * 17, 'body', iron(0.6), n=8, e=3.5, up=X, caps=(False, False))
    RR = 0.31
    rc = V((0, 0, ZT + 0.10 + RR))
    ring = [rc + V((RR * sin(2 * pi * i / 8), 0, -RR * cos(2 * pi * i / 8))) for i in range(9)]
    b.tube(ring, [(0.098, 0.090)] * 9, 'ring', iron(0.55), n=8, e=3.2, up=Y, caps=(False, False))
    sharpen(b, 20)

def build_base(b):
    b.side = 1
    prof = [(CZ - 0.70, 0.505), (CZ - 0.735, 0.545), (CZ - 0.765, 0.545), (CZ - 0.80, 0.47), (CZ - 0.88, 0.30), (CZ - 0.93, 0.13)]
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body',
           lambda t, th, co: mix(mix(IRON_D, IRON, 0.5 + 0.5 * sin(co.x * 21) * sin(co.y * 17)), STEEL, 0.6 * ss(0.03, 0.0, abs(co.z - CZ + 0.75))),
           n=28, up=X, capk=0.1)
    sharpen(b, 22)
    spike(b, (0, 0, CZ - 0.90), (0, 0, -1), 0.26, 0.115, 'body', n=6)
    for i in range(8):
        o = rad(45 * i)
        spike(b, V((0, 0, CZ - 0.79)) + o * 0.44, o - Z * 0.75, 0.26, 0.075, 'body')

def build_tatters(b, s):
    """Two torn cloth strips hanging from the back of the belt."""
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    for i, (az, ln) in enumerate(((168, 0.52), (150, 0.36))):
        t1, t2 = 'tat%da%s' % (i, sfx), 'tat%db%s' % (i, sfx)
        o = rad(az)
        top = V((0, 0, ZB - 0.07)) + o * 0.93
        bot = top - Z * ln + o * 0.03
        bone(t1, top, top.lerp(bot, 0.5), 'body', s); bone(t2, top.lerp(bot, 0.5), bot, t1, s)
        m = 14
        pts = [top.lerp(bot, j / m) for j in range(m + 1)]
        rads = [(0.050 * (1 - 0.35 * t) * (0.75 + 0.25 * sin(t * 19 + i)) * (1 - ss(0.85, 1.0, t) * 0.8), 0.008) for t in (j / m for j in range(m + 1))]
        wf = lambda t, co, t1=t1, t2=t2: [(t1, 1 - ss(0.35, 0.65, t)), (t2, ss(0.35, 0.65, t))]
        b.tube([top + Z * 0.16 - o * 0.02] + pts, [(0.05, 0.008)] + rads, wf if False else (lambda t, co, t1=t1, t2=t2: [(t1, 1 - ss(0.45, 0.72, t)), (t2, ss(0.45, 0.72, t))]),
               lambda t, th, co: mix(CLOTH, CLOTH_D, 0.5 * sin(co.z * 34) ** 2 + 0.4 * ss(0.6, 1.0, t)), n=6, up=o, mat=CLOTHM, capk=1.5)

# ------------------------------------------------------------------ wings
# Laid out flat in (span, height) as in the keyframe, then tilted back so the membranes face up and forward toward
# the game camera, with the tips raised and swept back a little.
WR_ = sph(100, 30, R - 0.02)          # the socket on the cage
WTILT, WDIH, WSWEEP = -24, 20, 10
WM = Rz(radians(WSWEEP)) @ Rx(radians(WDIH)) @ Ry(radians(WTILT))
WK = 1.25
WN = (WM @ X).normalized()            # the wing plane's normal (left wing)

def W(span, h, x=0.0):
    return WR_ + (WM @ V((x, span * WK, h * WK)))

WE = W(0.32, 0.10)                    # elbow
WW = W(0.36, 0.62)                    # wrist, the top of the wing
WBODY = sph(102, -2, R + 0.01)
FING = [[WW, W(0.88, 0.70), W(1.50, 0.42), W(1.70, 0.04)],
        [WW, W(0.80, 0.36), W(1.04, 0.02), W(1.12, -0.30)],
        [WW, W(0.55, 0.22), W(0.62, -0.10), W(0.58, -0.40)]]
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
    wcol = lambda t, th, co: mix(WBONE, WBONE_L, 0.25 + 0.75 * ss(-0.6, 0.9, sin(th)))
    knuck = lambda t, th: 1 + 0.40 * max(ss(0.05, 0.0, abs(t - 0.34)), ss(0.05, 0.0, abs(t - 0.67)), ss(0.06, 0.0, t))
    o = rad(100, 30)
    disc(b, WR_ + o * 0.01, o, 0.15, 0.05, 'body', iron(0.9, worn=0.5))
    b.tube([WR_ - o * 0.02, WR_.lerp(WE, 0.5) + V((-0.01, 0, 0.02)), WE], [0.085, 0.070, 0.062], w1, wcol, k=9, n=10, mat=WBONEM)
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.085, 0.085, w2, WBONE_L, n=8, mat=WBONEM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.015, -0.015, 0.0)), WW], [0.062, 0.054, 0.058], w2, wcol, k=9, n=10, mat=WBONEM)
    b.blob(WW, (0, 0.03, 0.04), 0.092, 0.092, w2, WBONE_L, n=10, mat=WBONEM)
    # thumb claw standing up on the wrist
    b.tube([WW + WM @ V((0, 0, 0.03)), WW + WM @ V((0.01, -0.03, 0.15)), WW + WM @ V((0.02, 0.01, 0.27)), WW + WM @ V((0.02, 0.09, 0.35))],
           [0.062, 0.054, 0.034, 0.005], w2, lambda t, th, co: mix(HORN_D, HORNC, ss(0.0, 0.6, t)), k=13, n=8, mat=BONEM, capk=2.0)
    for i, f in enumerate(FING):
        r0 = 0.052 - 0.004 * i
        fw = lambda t, co, i=i: [(fa[i], 1 - ss(WMID - 0.14, WMID + 0.14, t)), (fb[i], ss(WMID - 0.14, WMID + 0.14, t))]
        b.tube(f, [r0, r0 * 0.8, r0 * 0.62, r0 * 0.42], fw, wcol, k=31, n=8, mat=WBONEM, capk=1.0, mod=knuck, up=WN)
        tip, dr = curves[i][-1], (curves[i][-1] - curves[i][-4]).normalized()
        b.spine(tip - dr * 0.02, tip + dr * 0.24 + V((0.0, -0.03, -0.02)), 0.036, fb[i], c0=HORN_D, c1=HORNC,
                mid=tip + dr * 0.10 + V((0, 0.01, 0)), mat=BONEM)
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
        return mix(c, MEMB_B, 0.72 if face < 0 else 0.6)   # darkened to the painted look: the rear faces are seen by no paint view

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

def build(b):
    build_cage(b)
    build_fire(b)
    build_cap(b)
    build_base(b)
    for s in (1, -1):
        build_wing(b, s)
        build_tatters(b, s)
    b.side = 1

# ------------------------------------------------------------------ clips
NF, IDLE_FRAMES, TRAVEL = 24, 48, 1.3

def flap(fk, a1, a2, a3, a4, spread=0.0, sweep=0.0, pitch=0.0):
    """Wing angles in degrees, positive up, each joint on top of the one before; spread opens the finger fan; sweep
    swings the wing forward; pitch (positive = leading edge down) keeps the wing flat when the body leans."""
    for s, sfx in ((1, '.L'), (-1, '.R')):
        nrm = V((WN.x, WN.y * s, WN.z))
        fk['wing1' + sfx] = (Ry(d(pitch)) @ Rx(s * d(a1)) @ Rz(s * d(sweep)),)
        fk['wing2' + sfx] = (Rx(s * d(a2)),)
        for i in range(3):
            fk['fing%da%s' % (i, sfx)] = (Rx(s * d(a3)) @ about(nrm, s * d(spread) * (1 - i)),)
            fk['fing%db%s' % (i, sfx)] = (Rx(s * d(a4)),)

def fire(fk, sc, Rb, turn, flick, ph):
    """The two flame layers turn against each other about the lantern's axis (`turn` in thirds of a turn: the tongues
    of a layer differ, so every loop passes 3, one whole turn) and stretch a little as they flicker."""
    ax = Rb.to_3x3() @ Z
    fk['fire'] = (about(ax, turn * 2 * pi / 3),)
    fk['fire2'] = (about(ax, -turn * 2 * pi / 3),)
    sc['fire'] = 1 + 0.045 * sin(flick + ph)
    sc['fire2'] = 1 + 0.05 * sin(flick + ph + 2.1)

def tatters(fk, a, b_, lag):
    for s, sfx in ((1, '.L'), (-1, '.R')):
        for i in range(2):
            o = lag(i + (0.5 if s < 0 else 0.0))
            fk['tat%da%s' % (i, sfx)] = (Ry(d(a[0] + a[1] * o[0])),)
            fk['tat%db%s' % (i, sfx)] = (Ry(d(b_[0] + b_[1] * o[1])),)

def fly(f):
    """Flying, one wing beat per loop: the lantern leans into the motion and rises on the downstroke, the ring handle
    and the cloth strips trail and swing behind the beat, the soul-fire turns and flickers."""
    w = 2 * pi * (f % NF) / NF
    lean = 15 + 2.5 * sin(w - 0.9)
    Rb = Ry(d(lean)) @ Rx(d(2.0 * sin(w)))
    fk = {'body': (Rb, (0.03 * sin(w - 1.2), 0, -0.085 * sin(w - 0.35))),
          'ring': (Ry(d(-9 + 7 * sin(w - 1.6))) @ Rx(d(3 * sin(w - 0.8))),)}
    sc = {}
    fire(fk, sc, Rb, 3.0 * f / NF, 2 * w, 0.0)
    flap(fk, -8 + 25 * sin(w), -2 + 15 * sin(w - 0.9), 13 * sin(w - 1.6), 15 * sin(w - 2.3), spread=-2 + 7 * cos(w - 0.4),
         sweep=4 * cos(w), pitch=-0.8 * lean + 6 * cos(w))
    tatters(fk, (6, 9), (16, 13), lambda o: (sin(w - 1.4 - o), sin(w - 2.3 - o)))
    return fk, planted, sc

def idle(f):
    """Hanging in the air: a slow bob and sway, two lazy wing beats, the ring rocking, the soul-fire turning and
    flickering."""
    w = 2 * pi * (f % IDLE_FRAMES) / IDLE_FRAMES
    Rb = Ry(d(2.5 * sin(w))) @ Rx(d(2.0 * sin(w + 1.3)))
    fk = {'body': (Rb, (0, 0.02 * sin(w + 0.6), 0.03 * sin(w) - 0.035 * sin(2 * w - 0.35))),
          'ring': (Ry(d(5 * sin(w - 1.2))) @ Rx(d(4 * sin(2 * w - 0.9))),)}
    sc = {}
    fire(fk, sc, Rb, 3.0 * f / IDLE_FRAMES, 3 * w, 0.7)
    flap(fk, 2 + 15 * sin(2 * w), -1 + 9 * sin(2 * w - 0.9), 8 * sin(2 * w - 1.6), 10 * sin(2 * w - 2.3), spread=-1 + 4 * cos(2 * w - 0.4),
         sweep=2 * cos(2 * w), pitch=3 * cos(2 * w))
    tatters(fk, (0, 6), (0, 9), lambda o: (sin(w - 1.0 - o), sin(w - 1.9 - o)))
    return fk, planted, sc

# Framing: the kit frames on the largest extent, which is the wing span; the game camera sees the span at half its
# length, so the span counts less when run() asks (the paint views keep the true bounds).
FRAME = 0.56
_bounds = unitkit.bounds

def _frame_bounds(ob):
    lo, hi = _bounds(ob)
    if sys._getframe(1).f_code.co_name == 'run':
        c, h = (lo + hi) / 2, (hi - lo) / 2
        h.y *= FRAME
        lo, hi = c - h, c + h
    return lo, hi
unitkit.bounds = _frame_bounds

UNIT = dict(
    slug='soul_lantern',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/soul_lantern_idle.png',
    describe='a round floating lantern: a cage of dark iron bands around a glowing red soul-fire, a big iron ring handle on its spiked cap, bone skulls with glowing red eyes on its collar and belt, glowing red runes, iron spikes, and two small red bat wings spread from its sides',
    paint_style='forged dark grey iron bands with worn pale edges, pyramid studs and spikes, bone-coloured skulls with glowing red eyes, glowing red runes, dark red cloth wraps, a bright red and orange fire behind red glass inside the cage, dark red leathery wing membranes with torn edges on dark jointed wing bones with tan claws.',
    build=build,
    materials=MATS,
    limb_bones=('wing', 'fing', 'tat'),
    legs=[],
    clips={'Walk': dict(frames=NF, pose=fly, loop=True, travel=TRAVEL),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
)
run(UNIT, __file__)
