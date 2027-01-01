"""Soul Ferry Shroud (soul_ferry_shroud, Nocturne Coven): a soul lantern hanging in a cocoon of bat-wing membrane
while it grows its bone cage. A round cage of spiked iron bands around a red soul-fire, webbed over with dark
membrane, with a spiked cap, a thorned ring handle with two small iron bat wings, two dark bat wings and, clutched
under it, a short upright cage of ribs and long bones that is still growing. The stage neither walks nor attacks:
Idle (it hovers in place, breathing) and Hatch (the shroud tears off and the bone cage drops out to full length).
Run: ../kit/unit.sh soul_ferry_shroud nopaint stills quick"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
import json
import unitkit as K

# ------------------------------------------------------------------ paint views
# The lantern is not mirror-symmetric (straps and shroud patches differ left and right), so the kit's side view is
# not mirrored here. The wings and the shroud patches count as limbs: the body-only views ('side_body', 'left',
# 'front_body') show the bare lantern, so the cage and glass that the Hatch clip uncovers are painted too. 'top'
# is turned a quarter so the wing span lies along the picture's width, and 'back' paints the rear.
_set_views, _write_jobs, _pack = K.set_views, K.write_jobs, Builder.pack_atlas
EXTRA = ('left', 'front_body', 'back')

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    lo, hi = bounds(ob)
    c, dd = (lo + hi) / 2, hi - lo
    for n in ('side', 'side_body'):
        v = VIEWS[n]
        VIEWS[n] = (*v[:5], False, v[6])
    W = VIEWS['side'][4]
    VIEWS['top'] = (V((0, 1, 0)), V((-1, 0, 0)), 0.0, -c.x, max(dd.y, dd.x * 16 / 9) * 1.1, False, False)
    VIEWS['left'] = (V((-1, 0, 0)), V((0, 0, 1)), -c.x, c.z, W, False, True)
    VIEWS['front_body'] = (*VIEWS['front'][:5], False, True)
    VIEWS['back'] = (V((0, -1, 0)), V((0, 0, 1)), 0.0, c.z, VIEWS['front'][4], False, False)

BARE = ('an exact %s of the lantern and its bone cage alone, with the two large wings and the membrane patches deliberately left out',
        'Do not add the missing wings or any membrane: the round cage stays bare iron bars over red glass and fire, exactly as rendered. ')

def write_jobs(unit):
    extra = {n: VIEWS.pop(n) for n in EXTRA if n in VIEWS}
    _write_jobs(unit)
    VIEWS.update(extra)
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    kf = jobs['paint_front']['ref'][1]
    front, sb = jobs['paint_front']['prompt'], jobs['paint_side_body']['prompt']
    d0 = ('an exact side view of the body alone, with the limbs deliberately left out',
          'Do not add the missing limbs: the body stays without them, exactly as rendered. ')
    bare = lambda view: sb.replace(d0[0], BARE[0] % view).replace(d0[1], BARE[1])
    jobs['paint_side_body']['prompt'] = bare('side view')
    new = {'left': bare('side view from the other side'), 'front_body': bare('front view'),
           'back': front.replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away '
                                 'from the viewer; we see the backs of the two wings and the rear of the lantern and of the bone cage, '
                                 'where a bone spine runs down the middle')}
    for n, pr in new.items():
        if n in extra:
            jobs['paint_' + n] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_%s.png' % n), kf], 'prompt': pr}
    json.dump(jobs, open(p, 'w'), indent=1)

FACING = []   # (face, the direction it must look in): the two skins of every membrane sheet
def pack_atlas(self):
    """The membranes are paper-thin shells, which the kit's normal recalculation can turn inside out; the paint
    projection only paints faces that look at the camera, so they are set right before the atlas is packed."""
    n = 0
    for f, want in FACING:
        if f.is_valid:
            f.normal_update()
            if f.normal.dot(want) < 0:
                f.normal_flip(); n += 1
    print('UNIT sheet faces flipped', n, 'of', len(FACING), flush=True)
    del FACING[:]
    _pack(self)

K.set_views, K.write_jobs, Builder.pack_atlas = set_views, write_jobs, pack_atlas

# ------------------------------------------------------------------ materials and colours
GLOWC = L(1.0, 0.10, 0.06)
SOULC = L(1.0, 0.22, 0.14)
MATS = [
    dict(name='Iron', rough=0.48, coat=0.12, metallic=0.45),
    dict(name='Bone', rough=0.55, coat=0.1),
    dict(name='Glow', color=GLOWC, emit=2.6, rough=0.3),
    dict(name='Membrane', rough=0.70, coat=0.06),
    dict(name='Cloth', rough=0.85, coat=0.0),
    dict(name='Glass', rough=0.25, coat=0.4, emit=0.45),
    dict(name='Fire', rough=0.4, coat=0.0, emit=1.0),
]
IRONM, BONEM, GLOWM, MEMBM, CLOTHM, GLASSM, FIREM = range(7)

IRON = L(0.47, 0.46, 0.50); IRON_D = L(0.30, 0.29, 0.33); STEEL = L(0.84, 0.83, 0.84)
BONE = L(0.96, 0.89, 0.68); BONE_D = L(0.68, 0.57, 0.38)
CLAW = L(0.58, 0.44, 0.34); CLAW_L = L(0.90, 0.78, 0.62)
FING = L(0.36, 0.31, 0.36); FING_L = L(0.60, 0.55, 0.60)
MEMB = L(0.36, 0.13, 0.16); MEMB_D = L(0.20, 0.08, 0.11); MEMB_L = L(0.60, 0.20, 0.20)
WEB = L(0.27, 0.15, 0.19); WEB_D = L(0.15, 0.08, 0.11); WEB_L = L(0.52, 0.34, 0.40)
CLOTH = L(0.74, 0.13, 0.15); CLOTH_D = L(0.44, 0.07, 0.09)
GLASS = L(0.78, 0.04, 0.03); GLASS_L = L(0.98, 0.16, 0.06); GLASS_D = L(0.52, 0.02, 0.03)
FIRE_W = L(1.0, 0.86, 0.45); FIRE_O = L(1.0, 0.46, 0.08); FIRE_R = L(0.96, 0.13, 0.04)
X, Y = V((1, 0, 0)), V((0, 1, 0))
d = radians
I4 = Matrix.Identity(4)

R = 0.62                    # radius of the lantern cage
CZ = 1.68                   # height of its centre: the stage hovers
C = V((0, 0, CZ))
KR = 0.46                   # radius of the bone cage under it
KTOP, KBOT = 0.98, 0.27     # its two iron hoops

def sph(az, lat, r=R):
    """Point on the lantern sphere; az and lat in degrees, az 0 = front (+X), 90 = left (+Y)."""
    a, l = d(az), d(lat)
    return C + V((cos(l) * cos(a), cos(l) * sin(a), sin(l))) * r

def rad(az, lat=0.0):
    return (sph(az, lat, 1.0) - C).normalized()

def kp(az, z, r=KR):
    """Point of the bone cage: az degrees round the vertical axis, height z."""
    return V((r * cos(d(az)), r * sin(d(az)), z))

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

def fingc(t, th, co):
    return mix(FING, FING_L, 0.15 + 0.7 * ss(-0.1, 1.0, sin(th)))

def clawc(t, th, co):
    return mix(CLAW, CLAW_L, 0.25 * ss(-0.2, 1.0, sin(th)) + 0.6 * ss(0.3, 1.0, t))

def spike(b, base, dirn, ln, r, bone_, n=4, c0=IRON_D, c1=STEEL, mat=IRONM):
    """A forged pyramid spike or stud."""
    base, dirn = V(base), V(dirn).normalized()
    b.tube([base - dirn * r * 0.4, base, base + dirn * ln], [r, r, 0.004], bone_,
           lambda t, th, co: mix(c0, c1, 0.25 + 0.75 * ss(0.3, 1.0, t) * (0.5 + 0.5 * sin(th))), n=n, mat=mat, capk=0.3)
    sharpen(b, 25)

def circle(b, z, r, radii, bone_, color, n=6, k=24, e=5.0, mat=IRONM):
    """A closed horizontal band of radius r at height z; radii = (radial thickness, height)."""
    pts = [V((r * cos(2 * pi * i / k), r * sin(2 * pi * i / k), z)) for i in range(k + 1)]
    b.tube(pts, [radii] * (k + 1), bone_, color, n=n, e=e, up=Z, caps=(False, False), mat=mat)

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
            if True:
                uc, tc = ((j + 0.5) / m if j < m else (2 * m - j - 0.5) / m), (i + 0.5) / k
                nn = (P(min(uc + .01, 1), tc) - P(max(uc - .01, 0), tc)).cross(P(uc, min(tc + .01, 1)) - P(uc, max(tc - .01, 0)))
                if nn.length > 1e-9:
                    nn = nn.normalized() * (1 if j < m else -1)
                    FACING.append((b.charts[-1][2][-1], V((nn.x, nn.y * b.side, nn.z))))

def chain(b, A, B, bone_, n, w=0.030, r=0.012):
    """n oval iron links from A to B, every other one turned a quarter."""
    A, B = V(A), V(B)
    ax = (B - A).normalized()
    u = ax.orthogonal().normalized()
    v = ax.cross(u)
    step = (B - A).length / n
    for i in range(n + 1):
        c = A + ax * step * i
        s_ = u if i % 2 else v
        hl = step * 0.72 - w
        pts = []
        for j in range(9):
            a = 2 * pi * j / 8
            pts.append(c + ax * (copysign(hl, cos(a)) + w * cos(a)) + s_ * w * sin(a))
        b.tube(pts, [r] * 9, bone_, lambda t, th, co: mix(IRON_D, STEEL, 0.25 + 0.6 * ss(-0.2, 1.0, sin(th))), n=4,
               up=s_.cross(ax), caps=(False, False))

def rag(b, top, ln, bone_, seed=0.0, w=0.07, out=None):
    """A torn red cloth strip hanging from `top`."""
    top = V(top)
    out = V((top.x, top.y, 0)).normalized() if out is None else V(out)
    m = 6
    pts = [top + out * 0.03 * (j / m) - Z * ln * j / m for j in range(m + 1)]
    rads = [(w * (1 - 0.5 * t ** 1.5) * (1 - 0.3 * abs(sin(t * 11 + seed)) * ss(0.3, 0.8, t)) * (1 - 0.8 * ss(0.85, 1.0, t)) + 0.004, 0.009)
            for t in (j / m for j in range(m + 1))]
    b.tube(pts, rads, bone_, lambda t, th, co: mix(CLOTH, CLOTH_D, 0.35 * sin(co.z * 50 + seed) ** 2 + 0.4 * ss(0.5, 1.0, t)),
           n=4, up=out, mat=CLOTHM, capk=1.0)

# ------------------------------------------------------------------ lantern: soul-fire, cage, cap, base
LAT_TOP, LAT_BOT = 60, -70
Z0 = CZ + R * sin(d(LAT_TOP))   # where the cap sits
ZBASE = CZ + R * sin(d(LAT_BOT))
RG = R * 0.90                   # the glass

def build_fire(b):
    b.side = 1
    bone('glow', C, C + Z * 0.4, 'body')
    bone('fire', C, C + Z * 0.4, 'body')

    def gcol(t, th, co):
        h = (co.z - CZ) / RG
        c = mix(GLASS_L, GLASS, ss(-1.0, 0.1, h))
        return mix(c, GLASS_D, ss(0.2, 1.0, h))
    b.blob(C, Z * RG, RG, RG, 'glow', gcol, n=20, k=12, mat=GLASSM)

    def tongue(az, top, w0, seed):
        m = 11
        pts = [sph(az + 16 * sin(i / m * 5.0 + seed) * i / m, -70 + (top + 70) * i / m, RG + 0.022) for i in range(m + 1)]
        rads = [(w0 * (1 - t) ** 0.75 * (0.45 + 0.55 * ss(0.0, 0.18, t)) * (1 + 0.22 * sin(t * 15 + seed)) + 0.004, 0.009)
                for t in (i / m for i in range(m + 1))]
        fcol = lambda t, th, co: mix(mix(FIRE_W, FIRE_O, ss(0.05, 0.55, t + 0.25 * abs(cos(th)))), FIRE_R, ss(0.45, 1.0, t + 0.2 * abs(cos(th))))
        b.tube(pts, rads, 'fire', fcol, n=6, up=rad(az, -10), mat=FIREM, e=2.0, capk=1.0)
    for i in range(3):       # three tall tongues and three short ones; a third of a turn maps them onto themselves
        tongue(120 * i - 40, 52, 0.19, 1.7 * i)
        tongue(120 * i + 20, 12, 0.15, 2.3 * i + 1)

def build_cage(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('body', C, C + X * 0.3, 'root')
    m = 12
    for i in range(8):        # flat bars from the base to the cap
        az = 22.5 + 45 * i
        pts = [sph(az, LAT_BOT + (LAT_TOP - LAT_BOT) * j / m) for j in range(m + 1)]
        b.tube(pts, [(0.050, 0.021)] * (m + 1), 'body', iron(), n=6, e=5.0, up=rad(az, -8), caps=(False, False))
        spike(b, sph(az, 0, R + 0.018), rad(az, 0), 0.055, 0.085, 'body')                # diamond studs on the belt
        for lat in (35, -35):
            spike(b, sph(az, lat, R + 0.02), rad(az, lat * 1.1), 0.14 if lat > 0 else 0.11, 0.045, 'body')
    for lat in (35, 0, -35):
        circle(b, CZ + (R + 0.008) * sin(d(lat)), (R + 0.008) * cos(d(lat)), (0.020, 0.036 if lat else 0.050), 'body', iron(0.8))
    # two red leather straps crossed over the front left of the cage
    for (a0, l0), (a1, l1) in (((6, 54), (64, 12)), ((62, 52), (8, 16))):
        pts = [sph(a0 + (a1 - a0) * q, l0 + (l1 - l0) * q, R + 0.034) for q in (i / 8 for i in range(9))]
        b.tube(pts, [(0.036, 0.010)] * 9, 'body', lambda t, th, co: mix(CLOTH, CLOTH_D, 0.5 * ss(0.2, -0.6, sin(th))), n=4,
               up=rad((a0 + a1) / 2, 20), mat=CLOTHM, capk=0.3)
    spike(b, sph(35, 33, R + 0.04), rad(35, 33), 0.03, 0.040, 'body')

RN = V((cos(d(-50)), sin(d(-50)), 0))      # normal of the ring handle's plane
RS = Z.cross(RN)

def build_cap(b):
    b.side = 1
    r0 = R * cos(d(LAT_TOP))
    prof = [(Z0 - 0.03, r0 + 0.035), (Z0, r0 + 0.075), (Z0 + 0.03, r0 + 0.075), (Z0 + 0.05, r0 + 0.03), (Z0 + 0.105, r0 - 0.10),
            (Z0 + 0.14, 0.115), (Z0 + 0.22, 0.095)]

    def ccol(t, th, co):
        c = mix(IRON_D, IRON, 0.55 + 0.45 * sin(co.z * 23 + co.x * 17) * sin(co.y * 19 + co.x * 5))
        return mix(c, STEEL, 0.7 * max(ss(0.025, 0.0, abs(co.z - Z0 - 0.015)), ss(0.02, 0.0, abs(co.z - Z0 - 0.125))))
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body', ccol, n=16, up=X, capk=0.1)
    sharpen(b, 22)
    for i in range(6):
        o = rad(60 * i + 30)
        spike(b, V((0, 0, Z0 + 0.07)) + o * (r0 - 0.04), o * 0.6 + Z, 0.10, 0.045, 'body')
    # the lug and the ring handle through it: a thorned ring with two small iron bat wings, chains and rags
    ZT = Z0 + 0.22
    bone('ring', (0, 0, ZT + 0.05), (0, 0, ZT + 0.5), 'body')
    lug = [V((0.07 * cos(2 * pi * i / 8), 0, ZT + 0.03 + 0.07 * sin(2 * pi * i / 8))) for i in range(9)]
    b.tube(lug, [(0.045, 0.032)] * 9, 'body', iron(0.6), n=5, e=3.0, up=Y, caps=(False, False))
    RR = 0.16
    rc = V((0, 0, ZT + 0.06 + RR))
    rp = lambda y, z, x=0.0: rc + RN * x + RS * y + Z * z          # the ring's plane faces the game camera
    ring = [rp(RR * sin(2 * pi * i / 12), -RR * cos(2 * pi * i / 12)) for i in range(13)]
    b.tube(ring, [(0.046, 0.042)] * 13, 'ring', iron(0.55), n=6, e=3.0, up=RN, caps=(False, False))
    for a in (0, 50, -50):
        o = RS * sin(d(a)) + Z * cos(d(a))
        spike(b, rc + o * (RR + 0.03), o, 0.13 if a == 0 else 0.08, 0.040, 'ring')
    wc = lambda t, th, co: mix(mix(IRON_D, FING_L, 0.2 + 0.6 * ss(0.3, 1.0, sin(th))), CLOTH_D, 0.45 * ss(0.3, -0.5, sin(th)))
    for s in (1, -1):
        for lift, ln, h in ((0.20, 0.50, 0.090), (0.03, 0.38, 0.080)):         # the small bat wing: two blades
            pts = [rp(s * (RR + ln * q), lift * q ** 0.7 - 0.03 * q) for q in (0, 0.35, 0.7, 1.0)]
            b.tube(pts, [(0.012, h), (0.012, h * 0.85), (0.012, h * 0.5), (0.010, 0.006)], 'ring', wc, n=6, up=Z, k=7, e=2.5, capk=1.0)
        top = rp(s * (RR + 0.22), -0.04)
        chain(b, top, top - Z * 0.26 + RS * s * 0.04, 'ring', 3)
        rag(b, rp(s * (RR + 0.08), -0.05), 0.30 if s > 0 else 0.22, 'ring', seed=s, w=0.045, out=RN)
    b.side = 1

def build_base(b):
    b.side = 1
    r0 = R * cos(d(LAT_BOT))
    prof = [(ZBASE + 0.03, r0 + 0.02), (ZBASE, r0 + 0.06), (ZBASE - 0.03, r0 + 0.06), (ZBASE - 0.06, r0), (ZBASE - 0.10, 0.09)]
    b.tube([(0, 0, z) for z, r in prof], [r for z, r in prof], 'body',
           lambda t, th, co: mix(mix(IRON_D, IRON, 0.5 + 0.5 * sin(co.x * 21) * sin(co.y * 17)), STEEL, 0.6 * ss(0.03, 0.0, abs(co.z - ZBASE + 0.015))),
           n=16, up=X, capk=0.1)
    sharpen(b, 22)
    spike(b, (0, 0, ZBASE - 0.08), (0, 0, -1), 0.17, 0.075, 'body', n=6)

# ------------------------------------------------------------------ the shroud: bat-wing membrane webbed over the cage
PATCHES = (('shroudF', -33, -2, 47, 48), ('shroudF', 47, -16, 30, 34), ('shroudB', -140, -2, 37, 44), ('shroudB', 140, -6, 37, 40))
HINGE = C - Z * (R + 0.02)

def build_shroud(b):
    b.side = 1
    bone('shroudF', HINGE, HINGE + V((0.45, 0, 0.45)), 'body')
    bone('shroudB', HINGE, HINGE + V((-0.45, 0, 0.45)), 'body')
    for bn, azc, latc, da, dl in PATCHES:
        def P(u, t, azc=azc, latc=latc, da=da, dl=dl):
            x, y = 2 * u - 1, 2 * t - 1
            x2, y2 = x * (1 - 0.40 * (1 - y * y)), y * (1 - 0.40 * (1 - x * x))     # edges drawn in between the corners
            return sph(azc + x2 * da, latc + y2 * dl, R + 0.040 + 0.035 * (1 - x * x) * (1 - y * y))

        def col(u, t, face):
            x, y = 2 * u - 1, 2 * t - 1
            fold = ss(0.22, 0.0, abs(abs(x) - abs(y)))               # stretched folds run to the four corners
            c = mix(WEB_D, WEB, 0.35 + 0.65 * max(abs(x), abs(y)))
            c = mix(c, WEB_L, 0.60 * fold * ss(0.05, 0.6, max(abs(x), abs(y))))
            return mix(c, WEB_D, 0.5) if face < 0 else c
        sheet(b, P, 8, 8, lambda u, t, bn=bn: bn, col, MEMBM, th=0.010, size=(0.6, 0.6))
        spike(b, sph(azc, latc, R + 0.07), rad(azc, latc), 0.05, 0.070, bn)        # the stud that pins its middle
        for sx, sy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
            spike(b, sph(azc + sx * da * 0.95, latc + sy * dl * 0.95, R + 0.045), rad(azc + sx * da, latc + sy * dl), 0.035, 0.040, bn)

# ------------------------------------------------------------------ wings
# Laid out flat in (span, height), then tilted back so the membranes face up and forward toward the game camera.
WR_ = sph(97, 16, R - 0.02)           # the socket on the cage
WM = Rz(radians(8)) @ Rx(radians(10)) @ Ry(radians(-30))
WK = 1.02
WN = (WM @ X).normalized()            # the wing plane's normal (left wing)

def W(span, h, x=0.0):
    return WR_ + (WM @ V((x, span * WK, h * WK)))

WE = W(0.36, 0.02)                    # elbow
WW = W(0.56, 0.50)                    # wrist, the top of the wing
WBODY = sph(100, -16, R + 0.01)
FINGERS = [[WW, W(1.05, 0.60), W(1.58, 0.36), W(1.86, -0.06)],
           [WW, W(0.98, 0.26), W(1.26, -0.10), W(1.34, -0.44)],
           [WW, W(0.72, 0.10), W(0.78, -0.22), W(0.72, -0.54)]]

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2 = 'wing' + sfx, 'tip' + sfx
    curves = [cr(f, 31) for f in FINGERS]
    bone(w1, WR_, WW, 'body', s); bone(w2, WW, curves[0][-1], w1, s)
    knuck = lambda t, th: 1 + 0.45 * max(ss(0.06, 0.0, abs(t - 0.34)), ss(0.06, 0.0, abs(t - 0.67)), ss(0.07, 0.0, t))
    o = rad(97, 16)
    b.blob(WR_ + o * 0.01, o.orthogonal().normalized() * 0.11, 0.11, 0.04, 'body', iron(0.9, worn=0.5), up=o, n=8, k=5)
    b.tube([WR_ - o * 0.02, WR_.lerp(WE, 0.5) + V((-0.01, 0, 0.02)), WE, WE.lerp(WW, 0.5) + V((-0.015, -0.015, 0.0)), WW],
           [0.074, 0.056, 0.066, 0.050, 0.060], w1, fingc, n=6, mat=BONEM)
    b.blob(WW, (0, 0.03, 0.04), 0.082, 0.082, w1, FING_L, n=6, k=5, mat=BONEM)
    # horn thumb claw standing up on the wrist
    b.tube([WW + WM @ V((0, 0, 0.03)), WW + WM @ V((0.01, -0.02, 0.15)), WW + WM @ V((0.02, 0.03, 0.27)), WW + WM @ V((0.02, 0.11, 0.34))],
           [0.054, 0.046, 0.030, 0.005], w1, clawc, k=6, n=5, mat=BONEM, capk=2.0)
    for i, f in enumerate(FINGERS):
        r0 = 0.046 - 0.004 * i
        b.tube(f, [r0, r0 * 0.8, r0 * 0.62, r0 * 0.46], w2, fingc, k=13, n=6, mat=BONEM, capk=1.0, mod=knuck, up=WN)
        tip, dr = curves[i][-1], (curves[i][-1] - curves[i][-4]).normalized()
        b.tube([tip - dr * 0.02, tip + dr * 0.10 + V((0, 0.01, 0)), tip + dr * 0.24 + V((0.0, -0.03, -0.02))], [0.034, 0.026, 0.004], w2,
               clawc, n=5, mat=BONEM, capk=1.5)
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
        c = mix(c, MEMB_L, 0.55 * sin(pi * u) ** 2 * ss(0.15, 0.9, t))
        return mix(c, MEMB_D, 0.25) if face < 0 else c
    sheet(b, memb(curves[0], curves[1], 0.05, 0.17, 0.03, 0.07, 0.4), 8, 6, lambda u, t: w2, mcol, MEMBM, size=(0.6, 1.3))
    sheet(b, memb(curves[1], curves[2], 0.04, 0.16, 0.03, 0.08, 1.3), 8, 6, lambda u, t: w2, mcol, MEMBM, size=(0.5, 1.0))

    def iw(u, t):
        return [(w2, (1 - u) * (0.5 + 0.5 * t)), (w1, (1 - u) * 0.5 * (1 - t) + u * (1 - 0.6 * t)), ('body', u * 0.6 * t)]
    sheet(b, memb(curves[2], inner, 0.04, 0.13, 0.0, 0.06, 0.9), 8, 6, iw, mcol, MEMBM, size=(0.7, 0.9))

# ------------------------------------------------------------------ the bone cage, half grown
PIV = V((0, 0, ZBASE - 0.10))
BARS = (38, 142)            # the long bones (mirrored)
RIBZ = (0.90, 0.76, 0.62, 0.49, 0.38)

def build_bonecage(b):
    b.side = 1
    bone('cage', PIV, PIV - Z * 0.6, 'body')
    circle(b, KBOT, KR + 0.012, (0.024, 0.046), 'cage', iron(0.8))
    circle(b, KTOP, KR - 0.01, (0.018, 0.030), 'cage', iron(0.8), k=20)
    b.tube([kp(180, z, KR - 0.01) for z in (KBOT - 0.14, KBOT, 0.62, KTOP, KTOP + 0.10)], [0.050, 0.040, 0.036, 0.040, 0.050], 'cage', bonec,
           n=6, up=-X, mat=BONEM, capk=0.6)                                          # the spine at the rear
    spike(b, kp(180, KBOT, KR + 0.03), -X, 0.10, 0.045, 'cage')
    for s in (1, -1):
        b.side = s
        for a in BARS:      # long bones with knuckle ends, their tops hooked into eyes under the lantern
            o = kp(a, 0, 1.0)
            tg = Z.cross(o)
            zs = (KBOT - 0.17, KBOT - 0.12, KBOT - 0.04, KBOT + 0.10, 0.62, KTOP - 0.02, KTOP + 0.06, KTOP + 0.12, KTOP + 0.16)
            rs = (0.050, 0.064, 0.048, 0.042, 0.038, 0.042, 0.050, 0.066, 0.052)
            b.tube([kp(a, z, KR + 0.035) for z in zs], rs, 'cage', bonec, n=6, up=o, mat=BONEM, capk=0.5)
            for z in (zs[0] + 0.01, zs[-1] - 0.01):
                for sg in (1, -1):
                    b.blob(kp(a, z, KR + 0.035) + tg * sg * 0.036, Z * 0.045, 0.042, 0.042, 'cage', BONE, up=o, n=5, k=4, mat=BONEM)
            p = kp(a, KBOT, KR + 0.03)                                               # iron sleeve and spike on the hoop
            b.tube([p - Z * 0.055, p + Z * 0.055], [(0.074, 0.076)] * 2, 'cage', iron(0.75), n=8, e=5.0, up=o, capk=0.12)
            sharpen(b, 30)
            spike(b, p + o * 0.07, o, 0.10, 0.045, 'cage')
            eye = [kp(a, KTOP + 0.20, KR * 0.80) + o * 0.05 * cos(2 * pi * i / 8) + Z * 0.05 * sin(2 * pi * i / 8) for i in range(9)]
            b.tube(eye, [0.014] * 9, 'cage', IRON, n=4, up=tg, caps=(False, False))
        b.tube([kp(BARS[0], 0.74, KR + 0.035) - Z * 0.05, kp(BARS[0], 0.74, KR + 0.035) + Z * 0.05], [0.056] * 2, 'cage', CLOTH, n=6,
               mat=CLOTHM, capk=0.2)                                                 # a red binding on the front bones
        for i, z in enumerate(RIBZ):      # ribs: from the spine round to the front, where their points do not yet meet
            m = 10
            a_end = 14 + 5 * (i % 2)
            pts = [kp(180 - (180 - a_end) * q, z - 0.12 * q ** 1.5, KR * (1 + 0.10 * sin(pi * q)) + 0.01) for q in (j / m for j in range(m + 1))]
            rds = [(0.040 * (1 - 0.85 * ss(0.55, 1.0, q)) + 0.003, 0.046 * (1 - 0.80 * ss(0.6, 1.0, q)) + 0.003) for q in (j / m for j in range(m + 1))]
            b.tube(pts, rds, 'cage', bonec, n=6, up=Z, mat=BONEM, capk=1.5)
        for i, (a, ln) in enumerate(((8, 0.20), (88, 0.26), (165, 0.18))):          # torn red rags on the lower hoop
            rag(b, kp(a, KBOT + 0.01, KR + 0.045), ln, 'cage', seed=i + s, w=0.055)
    b.side = 1

def build(b):
    build_cage(b)
    build_fire(b)
    build_cap(b)
    build_base(b)
    build_shroud(b)
    for s in (1, -1):
        build_wing(b, s)
    build_bonecage(b)
    b.side = 1

# ------------------------------------------------------------------ clips
IDLE_FRAMES, HATCH_FRAMES, BURST = 48, 26, 10
SIDES = ((1, '.L'), (-1, '.R'))

def full(body, glow, fire_turn, fire_k, ring, cage, cage_k, wing, tip, sweep, shF, shB):
    """One pose with every animated bone, offset and stretch keyed (so no clip inherits another's leftovers).
    body, cage = (rotation, offset); shF, shB = (peel in degrees, offset, stretch); wing, tip = degrees, up."""
    Rb = body[0]
    fk = {'body': body, 'glow': (I4, (0, 0, 0)), 'fire': (about(Rb.to_3x3() @ Z, fire_turn * 2 * pi / 3), (0, 0, 0)),
          'ring': (about(RN, d(ring)),), 'cage': cage,
          'shroudF': (Ry(d(shF[0])), shF[1]), 'shroudB': (Ry(-d(shB[0])), shB[1])}
    for s, sfx in SIDES:
        fk['wing' + sfx] = (Rx(s * d(wing)) @ Rz(s * d(sweep)),)
        fk['tip' + sfx] = (Rx(s * d(tip)),)
    return fk, planted, {'glow': glow, 'fire': fire_k, 'cage': cage_k, 'shroudF': shF[2], 'shroudB': shB[2]}

def idle(f):
    """Hovering in place: one slow wing stroke per loop with the tips lagging and the lantern bobbing on it, the
    soul-fire making one whole turn and beating twice (the glass swells and the shroud lifts with each beat),
    the bone cage and the ring handle swinging behind the bob."""
    w = 2 * pi * (f % IDLE_FRAMES) / IDLE_FRAMES
    beat = (0.5 - 0.5 * cos(2 * w)) ** 2
    Rb = Ry(d(1.6 * sin(w + 0.5))) @ Rx(d(1.3 * sin(w - 0.4)))
    return full((Rb, (0, 0, 0.065 * sin(w - 0.5))), 1 - 0.07 * beat, 3.0 * f / IDLE_FRAMES, 1 + 0.05 * sin(2 * w + 0.8),
                7 * sin(w - 1.8), (Ry(d(3.0 * sin(w - 1.6))) @ Rx(d(2.2 * sin(w - 2.3))), (0, 0, 0)), 1 + 0.025 * sin(w - 1.9),
                2 + 11 * sin(w), 9 * sin(w - 1.1), 2.5 * cos(w), (3.0 * beat, (0, 0, 0), 1.0), (3.0 * beat, (0, 0, 0), 1.0))

def hatch(f):
    """Frames 0-10: the lantern shakes and swells in two heaves, the glass pushing out between the bars, the shroud
    straining, the wings hunched down and the bone cage drawn up. At 10 it bursts: the shroud membranes tear off
    forward and backward and fall away, the wings snap up and wide, the lantern jumps, and the bone cage drops out
    to its full length and swings. It does not return to the rest pose: the Soul Ferry takes over."""
    B = BURST
    swell = curve([(0, 0, 's'), (4, 0.55, 's'), (6, 0.40, 's'), (B, 1, 'i')], f)
    pre = swell if f <= B else 0.0
    shake = swell if f <= B else curve([(B, 1, 's'), (B + 5, 0, 'o')], f)
    rise = curve([(B, 0, 's'), (B + 3, 0.20, 'o'), (B + 9, 0.06, 's'), (HATCH_FRAMES, 0.09, 's')], f)
    Rb = Ry(d(2.6 * shake * sin(f * 2.6))) @ Rx(d(2.2 * shake * sin(f * 3.4 + 1)))
    glow = curve([(0, 1, 's'), (4, 0.86, 's'), (6, 0.90, 's'), (B, 0.72, 'i'), (B + 3, 1.10, 'o'), (B + 7, 0.97, 's'), (HATCH_FRAMES, 1, 's')], f)
    flare = curve([(0, 1, 's'), (B, 1.10, 's'), (B + 2, 1.30, 'o'), (B + 8, 1.05, 's'), (HATCH_FRAMES, 1.0, 's')], f)
    wing = curve([(0, 0, 's'), (4, -10, 's'), (6, -7, 's'), (B, -20, 'i'), (B + 3, 40, 'o'), (B + 8, 6, 's'), (B + 12, 20, 's'), (HATCH_FRAMES, 12, 's')], f)
    tip = curve([(0, 0, 's'), (B, -14, 'i'), (B + 2, -22, 's'), (B + 5, 30, 'o'), (B + 10, -4, 's'), (HATCH_FRAMES, 8, 's')], f)
    ring = curve([(0, 0, 's'), (B, 0, 's'), (B + 3, -26, 'o'), (B + 7, 16, 's'), (B + 11, -8, 's'), (HATCH_FRAMES, 0, 's')], f) + 5 * pre * sin(f * 3.1)
    ck = curve([(0, 1, 's'), (B, 0.90, 'i'), (B + 4, 1.42, 'o'), (B + 8, 1.28, 's'), (B + 12, 1.36, 's'), (HATCH_FRAMES, 1.33, 's')], f)
    cs = curve([(0, 0, 's'), (B, 0, 's'), (B + 4, 9, 'o'), (B + 8, -6, 's'), (B + 12, 3, 's'), (HATCH_FRAMES, 0, 's')], f)
    cage = (Ry(d(cs + 2.0 * pre * sin(f * 2.9))), (0, 0, 0.03 * pre))

    def peel(t0, sg):
        if f <= t0:
            return 7 * swell, (0, 0, 0), 1.0
        u = f - t0
        ang = curve([(t0, 7, 's'), (t0 + 5, 78, 'o'), (t0 + 12, 120, 's')], f)
        out = curve([(t0, 0, 's'), (t0 + 4, 0.42, 'o'), (t0 + 14, 0.80, 's')], f)
        drop = 0.10 * u - 0.012 * u * u - rise                      # thrown up a little, then falling
        return ang, (sg * out, 0, max(drop, -1.05)), curve([(t0, 1, 's'), (t0 + 6, 1.15, 's'), (t0 + 14, 0.75, 's')], f)
    return full((Rb, (0, 0, 0.035 * pre + rise)), glow, f / HATCH_FRAMES * 2, flare, ring, cage, ck, wing, tip,
                curve([(0, 0, 's'), (B, -6, 'i'), (B + 4, 8, 'o'), (HATCH_FRAMES, 3, 's')], f), peel(B, 1), peel(B + 1, -1))

def fx_trails():
    """Scene frame = pose frame + 1. Before the burst two arcs of glow circle the swelling lantern; at the burst
    a ring of light spirals outward at its height and twelve shards of light shoot out between the bars."""
    trails = []
    F0 = BURST + 1
    for ph in (0.0, pi):
        def seep(fr, ph=ph):
            a = ph + fr * 0.75
            o = V((cos(a), sin(a), 0))
            return C + o * (R + 0.04) + Z * 0.05, C + o * (R + 0.20) + Z * 0.05
        trails.append(dict(seg=seep, window=(4.0, F0 + 0.5), reach=1.0, sparks=0.30, fade=3.5, color=GLOWC))

        def wave(fr, ph=ph):
            t = max(0.0, fr - F0)
            a = ph + 0.6 + t * 1.25
            r = 0.72 + 0.20 * t
            o = V((cos(a), sin(a), 0))
            return C + Z * 0.12 + o * r * 0.72, C + Z * 0.12 + o * r
        trails.append(dict(seg=wave, window=(F0, F0 + 7.0), reach=1.0, sparks=0.16, fade=5.0))
    for i in range(12):
        az, lat = 30 * i + 10, (38, -8, 16)[i % 3]
        o = rad(az, lat)
        q = o.cross(Z).normalized()

        def ray(fr, o=o, q=q, i=i):
            t = max(0.0, min(1.0, (fr - F0 - 0.3 * (i % 3)) / 6.0))
            p = C + Z * 0.10 + o * (R * 0.95 + 1.45 * t ** 0.65)
            wd = 0.085 * (1 - t) + 0.015
            return p - q * wd, p + q * wd
        trails.append(dict(seg=ray, window=(F0 + 0.3 * (i % 3), F0 + 0.3 * (i % 3) + 6.0), reach=1.0, sparks=0.10, fade=5.5,
                           color=SOULC if i % 2 else GLOWC, spark_size=1.4))
    return trails

UNIT = dict(
    slug='soul_ferry_shroud',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/soul_ferry_shroud_idle.png',
    describe='a floating cocoon stage: a round lantern cage of dark spiked iron bands around a glowing red soul-fire, webbed over with patches of dark bat-wing membrane pinned by iron studs, with two crossed red leather straps, a spiked iron cap carrying a thorned ring handle with two small iron bat wings, short chains and red rags, and two large dark bat wings with grey finger bones and horn claws; clutched under it a short upright cage of cream ribs and long bones on an iron hoop with red rags',
    paint_style='forged dark grey iron bands with worn pale edges, pyramid studs and spikes, a bright red and orange fire behind red glass inside the round cage, near-black leathery bat-wing membrane with dark red undertones and torn edges, dark grey wing fingers with tan horn claws, cream old bones with brown shading, dark iron hoops, torn dark red cloth and leather.',
    build=build,
    materials=MATS,
    limb_bones=('wing', 'tip', 'shroud'),
    legs=[],
    frame=((0.0, 0.0, 1.48), 2.9),
    clips={'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True),
           'Hatch': dict(frames=HATCH_FRAMES, pose=hatch, loop=False)},
    fx=dict(clip='Hatch', color=SOULC, trails=fx_trails()),
)
run(UNIT, __file__)
