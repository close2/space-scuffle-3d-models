"""Stellar Portal Dome (cosmic_enclave stargate, footprint 3 x 3 cells = 3 x 3 m): a broad, low ground ring of silver
plates with dark violet rims, gripped by two shield clamps with large diamonds, from which two massive silver horns
rise on opposite sides, waist in, bulge out and curve toward each other without meeting. Between them floats a large
violet crystal; from each horn an emitter (a rod, a round housing with a glowing lens and a pointed crescent claw)
reaches toward it, and lightning jumps from the lenses to the crystal. The horns have dark violet inner faces with
glowing circuit lines, fluted feet on stepped plinths, a dark strap, a large hexagonal gem and a small diamond.
Run: ../../kit/unit.sh buildings/stellar_portal_dome stills clip=Idle clip=Construct

The building is modelled in a local frame (horns at local +-Y, the open view through them along X) and turned by YAW
about the vertical so that, from the game camera, the near horn shows its gem face and the far one its circuit face,
as in the artwork; the flanks therefore differ and get a paint view each.
Glow materials are constant, so lights switch by bones: gems shrink into their mounts, bolts and stars shrink to a
point, the crystal grows from a point. Crystal, gems and lenses are unpainted emissive materials with vertex colours.
Construct: the ring with its plinths is the bare base; the horns grow in three segments each, the emitters push out
of them, the crystal rises and swells, then gems, bolts and stars come on."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'kit'))
from buildingkit import *
import buildingkit
from math import hypot, ceil, floor

# ------------------------------------------------------------------ colours and materials
SIL = L(0.74, 0.75, 0.80); SIL_L = L(0.92, 0.92, 0.95); SIL_D = L(0.45, 0.46, 0.56)
PUR = L(0.47, 0.25, 0.62); PUR_L = L(0.66, 0.42, 0.80); PUR_D = L(0.24, 0.13, 0.38)
CHAN = L(0.14, 0.08, 0.26)                                         # dark recesses
C_DEEP = L(0.28, 0.10, 0.62); C_MID = L(0.55, 0.26, 0.88); C_HOT = L(0.90, 0.68, 1.0)
C_BLU = L(0.55, 0.58, 0.98); C_PINK = L(0.92, 0.55, 0.98)
X_DEEP = L(0.46, 0.16, 0.86); X_MID = L(0.80, 0.34, 0.98); X_HOT = L(1.0, 0.86, 1.0)     # the crystal's own, paler tones
PLATE, GLOWM, CRYS, SPARK = range(4)
MATS = [
    dict(name='Plate', rough=0.42, coat=0.2, metallic=0.3),
    dict(name='Glow', color=L(0.78, 0.40, 1.0), emit=0.7, rough=0.3),          # circuit lines
    dict(name='Crystal', emit=0.5, rough=0.15, coat=1.0, paint=False),         # tones from vertex colours
    dict(name='Spark', color=L(1.0, 0.88, 1.0), emit=1.1, rough=0.3),          # bolts and stars
]
X = V((1, 0, 0)); Y = V((0, 1, 0))

def hsh(*k):
    """A repeatable pseudo-random number in 0..1."""
    return (sin(sum(x * c for x, c in zip(k, (12.9898, 78.233, 37.719)))) * 43758.5453) % 1.0

def kf(keys, t):
    """Smooth interpolation of [(t, value)]."""
    for (t0, v0), (t1, v1) in zip(keys, keys[1:]):
        if t <= t1:
            return v0 + (v1 - v0) * ss(t0, t1, t)
    return keys[-1][1]

# ------------------------------------------------------------------ dimensions (metres) and frames
YAW = radians(-35)       # the whole building is turned this far about Z
SC = 1.05                # and everything is scaled by this, so that the plinths reach the footprint's edge
YAWM = Matrix.Rotation(YAW, 4, 'Z')
RO, RI, RH = 1.36, 0.90, 0.36          # the ground ring: outer radius, inner radius, height
SA, SB = V((1.05, 0.33)), V((1.31, 0.10))      # the ring's sloped outer face, top to bottom, as (r, z)
SN = V((0.663, 0.749))                           # its normal
ZC = 1.02                # the crystal's girdle height
ZE = 1.15                # the emitters' height
NP = 61                  # stations along a horn
CTRL = [(1.34, 0.16), (1.17, 0.32), (1.04, 0.62), (1.04, 0.95), (1.15, 1.28), (1.20, 1.58), (1.12, 1.88), (0.93, 2.12),
        (0.70, 2.29), (0.50, 2.42)]              # a horn's centre line (r, z)
PATH = cr([V(p) for p in CTRL], NP)
TG = [(PATH[min(i + 1, NP - 1)] - PATH[max(i - 1, 0)]).normalized() for i in range(NP)]
NR = [V((t.y, -t.x)) for t in TG]                # outward normals in the (r, z) plane
HW = lambda t: kf([(0, 0.40), (0.10, 0.31), (0.22, 0.26), (0.42, 0.31), (0.75, 0.27), (1, 0.21)], t)   # half width
HD = lambda t: kf([(0, 0.19), (0.20, 0.15), (0.45, 0.16), (1, 0.12)], t)                                # half thickness
NS = (('L', 1), ('R', -1))
SEG = (NP - 1) // 3      # stations per horn segment

def G(p):
    """Local point to world."""
    return YAWM @ V(p) * SC

def HV(s, w, r, z):
    """Local point in a horn's frame: w across the horn, r outward from the centre, height z."""
    return V((s * w, s * r, z))

TWIST = radians(28)      # above the foot each horn is turned this far about the vertical: gem face toward the camera

def twist(i):
    """Sine and cosine of the horn's turn at station i."""
    a = TWIST * ss(0.04, 0.30, i / (NP - 1))
    return sin(a), cos(a)

def HP(s, i, w, d):
    """Local point at station i of horn s: w across, d outward from the centre line."""
    sn, cs = twist(i)
    return HV(s, w * cs - NR[i].x * d * sn, PATH[i].x + w * sn + NR[i].x * d * cs, PATH[i].y + NR[i].y * d)

def station(t): return round(t * (NP - 1))

def hframe(s, t):
    """Tangent, outward normal and cross direction of horn s at t."""
    i = station(t)
    sn, cs = twist(i)
    return V((0, s * TG[i].x, TG[i].y)), V((-s * NR[i].x * sn, s * NR[i].x * cs, NR[i].y)).normalized(), V((s * cs, s * sn, 0))

def SP(a, sv, h=0.0):
    """Local point on the ring's sloped face at angle a: sv from the top edge (0) to the bottom (1), h above it."""
    q = SA.lerp(SB, sv) + SN * h
    return P(q.x, a, q.y)

# ring: (angle in degrees, big?) of the gems; the shield clamps carry the big ones
CLAMPS = (0, 170)
SMALL = (35, 130, 240, 315)
PANELS = [(11, 33.5), (36.5, 55), (56.5, 73), (107, 128.5), (131.5, 157.5), (182.5, 205), (206.5, 238.5),
          (241.5, 253), (287, 313.5), (316.5, 333), (334.5, 349)]
STARS = [(0.50, 0.6, 1.55), (0.46, 2.1, 0.62), (0.58, 3.4, 1.20), (0.44, 4.4, 1.86), (0.54, 5.3, 0.80), (0.40, 1.3, 2.02)]
EMT = 0.42               # where along the horn the emitter is mounted (for its bone's parent)

# ------------------------------------------------------------------ bones
def bn(name, head, tail, parent):
    bone(name, G(head), G(tail), parent)

bn('root', (0, 0, 0), (0, 0, 0.1), None)
bn('crystal', (0, 0, ZC), (0, 0, ZC + 0.2), 'root')
bn('orbit', (0, 0, ZC), (0, 0, ZC + 0.2), 'root')
O2C, O2AX = V((0, 0, 1.52)), V((sin(radians(24)), 0.1, cos(radians(24)))).normalized()
bn('orbit2', O2C, O2C + O2AX * 0.2, 'root')
for i, (r, a, z) in enumerate(STARS):
    bn('star%d' % i, P(r, a, z), P(r, a, z + 0.06), 'root')
for i, deg in enumerate(CLAMPS + SMALL):
    c = SP(radians(deg), 0.5, 0.03)
    bn('rg%d' % i, c, c + V((SN.x * cos(radians(deg)), SN.x * sin(radians(deg)), SN.y)) * 0.1, 'root')
for n, s in NS:
    for k in range(3):
        i = SEG * k
        tg, _, _ = hframe(s, i / (NP - 1))
        bn('seg%s%d' % (n, k), HP(s, i, 0, 0), HP(s, i, 0, 0) + tg * 0.2, 'seg%s%d' % (n, k - 1) if k else 'root')
    for j, t in enumerate((0.39, 0.62)):
        _, nr, _ = hframe(s, t)
        c = HP(s, station(t), 0, HD(t) + 0.03)
        bn('hg%s%d' % (n, j), c, c + nr * 0.1, 'seg%s1' % n)
    bn('em' + n, HV(s, 0, 1.04, ZE), HV(s, 0, 0.84, ZE), 'seg%s1' % n)
    bn('orb' + n, HV(s, 0, 0.62, ZE), HV(s, 0, 0.52, ZE), 'em' + n)
    for j in range(2):
        bn('bolt%s%d' % (n, j), HV(s, 0, 0.56, ZE), HV(s, 0, 0.46, ZE), 'em' + n)

# ------------------------------------------------------------------ helpers
def solid(b, verts, faces, mat, bone, smooth=False):
    """A mesh from [(local position, colour)] and index lists; hard-edged unless smooth."""
    b.charts.append([0.3, 0.3, []])
    vs = [b.vert(V(co), col, bone, 0.0) for co, col in verts]
    for f in faces:
        uv = [(0.1 + 0.02 * (i % 3), 0.1 + 0.02 * (i // 3 % 3)) for i in f]
        b.face([vs[i] for i in f], uv, mat, uv)
        b.charts[-1][2][-1].smooth = smooth

def slab(b, o, e1, e2, e3, outline, h0, h1, bone, c_side, c_top=None, mat=PLATE, inset=0.0, rise=0.0):
    """A hard-edged plate: the outline [(u, v)] in the plane through o spanned by e1 and e2, from h0 to h1 along e3;
    with inset > 0 a smaller top face (shrunk by that fraction) stands `rise` higher, which bevels the edge."""
    o, e1, e2, e3 = V(o), V(e1), V(e2), V(e3)
    c_top = c_top or c_side
    m = len(outline)
    cu, cv = sum(u for u, _ in outline) / m, sum(v for _, v in outline) / m
    vs = [(o + e1 * u + e2 * v + e3 * h0, c_side) for u, v in outline]
    vs += [(o + e1 * u + e2 * v + e3 * h1, mix(c_side, c_top, 0.5)) for u, v in outline]
    fs = [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [tuple(range(m - 1, -1, -1))]
    top = m
    if inset:
        vs += [(o + e1 * (u + (cu - u) * inset) + e2 * (v + (cv - v) * inset) + e3 * (h1 + rise), c_top) for u, v in outline]
        fs += [(m + i, m + (i + 1) % m, 2 * m + (i + 1) % m, 2 * m + i) for i in range(m)]
        top = 2 * m
    fs.append(tuple(range(top, top + m)))
    solid(b, vs, fs, mat, bone)

def gem(b, c, along, across, nrm, outline, th, bone, seed=0.0):
    """A cut gem lying on a surface: the outline [(u along, v across)], th thick, with a small bright table."""
    c, along, across, nrm = V(c), V(along).normalized(), V(across).normalized(), V(nrm).normalized()
    m = len(outline)
    tone = lambda k: mix(mix(C_DEEP, C_MID, hsh(k, seed)), C_HOT, 0.7 * ss(0.5, 1.0, hsh(k, seed, 3)))
    vs = [(c + along * u + across * v, tone(k)) for k, (u, v) in enumerate(outline)]
    vs += [(c + nrm * th + along * u * 0.4 + across * v * 0.4, mix(tone(k + 7), C_HOT, 0.5 * (k % 2))) for k, (u, v) in enumerate(outline)]
    vs.append((c - nrm * th * 0.6, C_DEEP))
    fs = [tuple(range(m, 2 * m))] + [(i, (i + 1) % m, m + (i + 1) % m, m + i) for i in range(m)] + [((i + 1) % m, i, 2 * m) for i in range(m)]
    solid(b, vs, fs, CRYS, bone)

def diamond(ln, w): return [(ln, 0), (0, w), (-ln, 0), (0, -w)]
def hexagon(ln, w): return [(ln, 0), (ln * 0.42, w), (-ln * 0.42, w), (-ln, 0), (-ln * 0.42, -w), (ln * 0.42, -w)]

def sweep(b, s, i0, i1, prof, bone, color, mat=PLATE, caps=(True, True)):
    """Sweeps the closed cross-section prof(t) -> [(w, d)] along horn s from station i0 to i1; the cross-section's
    corners stay sharp. color is a tuple or fn(j, t)."""
    cf = color if callable(color) else (lambda j, t: color)
    secs = [prof(i / (NP - 1)) for i in range(i0, i1 + 1)]
    m = len(secs[0])
    per = [0.0]
    for j in range(m):
        (w0, d0), (w1, d1) = secs[0][j], secs[0][(j + 1) % m]
        per.append(per[-1] + hypot(w1 - w0, d1 - d0))
    arc = [0.0]
    for i in range(i0, i1):
        arc.append(arc[-1] + (PATH[i + 1] - PATH[i]).length)
    b.charts.append([per[-1], arc[-1], []])
    rows = [[b.vert(HP(s, i0 + k, *secs[k][j]), cf(j, (i0 + k) / (NP - 1)), bone, 0.0) for k in range(len(secs))] for j in range(m)]
    for j in range(m):
        j1 = (j + 1) % m
        for k in range(len(secs) - 1):
            uv = ((per[j], arc[k]), (per[j], arc[k + 1]), (per[j + 1], arc[k + 1]), (per[j + 1], arc[k]))
            b.face((rows[j][k], rows[j][k + 1], rows[j1][k + 1], rows[j1][k]), uv, mat, uv)
            b.bm.edges.get((rows[j][k], rows[j][k + 1])).smooth = False
    ws, ds = [w for w, _ in secs[0]], [d for _, d in secs[0]]
    for k, on in ((0, caps[0]), (len(secs) - 1, caps[1])):
        if on:
            b.charts.append([max(ws) - min(ws) + 0.01, max(ds) - min(ds) + 0.01, []])
            uv = [(w - min(ws), d - min(ds)) for w, d in secs[0]]
            b.face([rows[j][k] for j in range(m)], uv, mat, uv)
            b.charts[-1][2][-1].smooth = False

def layer(b, s, n, ta, tb, prof, color, mat=PLATE, caps=(True, True)):
    """sweep from ta to tb along horn n, split at the segment bones."""
    ia, ib = station(ta), station(tb)
    for k in range(3):
        lo, hi = max(ia, SEG * k), min(ib, SEG * (k + 1))
        if hi > lo:
            sweep(b, s, lo, hi, prof, 'seg%s%d' % (n, k), color, mat, (caps[0] and lo == ia, caps[1] and hi == ib))

def rect(w0, w1, d0, d1): return [(w0, d0), (w1, d0), (w1, d1), (w0, d1)]

def jog(t, seed, steps=11):
    """A circuit line's sideways step at t: -1, 0 or 1, constant over stretches."""
    return floor(hsh(floor(t * steps), seed) * 3) - 1

# ------------------------------------------------------------------ the ground ring
def ring(b):
    cols = [CHAN, mix(CHAN, PUR_D, 0.6), PUR_L, PUR, mix(SIL_D, PUR_D, 0.6), mix(SIL_D, PUR_D, 0.6), PUR_D, mix(PUR_D, CHAN, 0.5)]
    prof = [(RI, 0.0), (RI, RH - 0.04), (RI + 0.03, RH), (1.02, RH), (SA.x, SA.y), (SB.x, SB.y), (RO, 0.07), (RO, 0.0)]
    def col(t, th, co):
        k = min(range(len(prof)), key=lambda i: abs(prof[i][0] - hypot(co.x, co.y)) + abs(prof[i][1] - co.z))
        c = cols[k]
        if k in (0, 1):                                    # the inner wall: a dark mottle of cells
            c = mix(c, PUR, 0.55 * ss(0.5, 1.0, hsh(round(th * 14), k)))
        return c
    lathe(b, prof, 'root', col, n=120)
    # silver plates on the sloped face, in irregular lengths, with a chamfered border
    pp = lambda sv, h: tuple(SA.lerp(SB, sv) + SN * h)
    for i, (d0, d1) in enumerate(PANELS):
        h = hsh(i, 5)
        tone = mix(mix(SIL, SIL_D, 0.45 * ss(0.4, 0.0, h)), SIL_L, 0.7 * ss(0.5, 1.0, h))
        lathe(b, [pp(0.05, 0.0), pp(0.09, 0.026), pp(0.91, 0.026), pp(0.95, 0.0)], 'root',
              lambda t, th, co, tone=tone: mix(tone, SIL_D, 0.5 * ss(0.03, 0.0, min(t, abs(0.62 - t)))),
              n=max(2, ceil((d1 - d0) / 4)), a0=radians(d0), a1=radians(d1))
    for d0, d1 in ((290, 311), (319, 346), (14, 31), (39, 70), (134, 150), (219, 236)):    # a violet line along some plates
        lathe(b, [pp(0.46, 0.02), pp(0.46, 0.032), pp(0.54, 0.032), pp(0.54, 0.02)], 'root', PUR, n=max(2, ceil((d1 - d0) / 5)),
              a0=radians(d0), a1=radians(d1))
    for k in range(22):                                    # glowing dashes on the inner wall
        a = 2 * pi * (k + 0.3 * hsh(k, 2)) / 22
        z = 0.08 + 0.2 * hsh(k, 8)
        lathe(b, [(RI + 0.004, z), (RI + 0.004, z + 0.022), (RI - 0.008, z + 0.022), (RI - 0.008, z)], 'root', (0, 0, 0), n=3,
              a0=a, a1=a + 0.10 + 0.14 * hsh(k, 4), mat=GLOWM)
    for i, (d0, d1) in enumerate(PANELS):                  # a stud in two corners of every plate
        for d, sv in ((d0 + 2.2, 0.17), (d1 - 2.2, 0.83)):
            a = radians(d)
            rivet(b, SP(a, sv, 0.026), V((SN.x * cos(a), SN.x * sin(a), SN.y)), 'root', 0.018, SIL_D)
    # the shield clamps with the large diamonds
    for i, deg in enumerate(CLAMPS):
        a = radians(deg)
        cp = [(RI - 0.018, 0.0), (RI - 0.018, RH - 0.015), (RI + 0.02, RH + 0.035), (1.03, RH + 0.035), (SA.x + 0.022, SA.y + 0.03),
              (SB.x + 0.022, SB.y + 0.03), (RO + 0.028, 0.11), (RO + 0.028, 0.0)]
        lathe(b, cp, 'root', lambda t, th, co, a=a: mix(SIL_L, SIL, ss(0.08, 0.19, abs(th - (a if a < pi else a - 2 * pi)))), n=6, a0=a - 0.19, a1=a + 0.19)
        ring_gem(b, a, 'rg%d' % i, 0.165, 0.095, 0.045, i)
    for i, deg in enumerate(SMALL):
        ring_gem(b, radians(deg), 'rg%d' % (i + len(CLAMPS)), 0.075, 0.05, 0.012, 10 + i)
    # the small gate house on the ring, with a violet door on either face
    a = radians(228)
    tg, rd = V((-sin(a), cos(a), 0)), V((cos(a), sin(a), 0))
    slab(b, (0, 0, 0), tg, rd, Z, [(-0.17, 0.875), (0.17, 0.875), (0.17, 1.10), (-0.17, 1.10)], 0.27, 0.56, 'root',
         mix(SIL, SIL_D, 0.35), SIL_L, inset=0.2, rise=0.04)
    arch = [(-0.075, 0.37), (0.075, 0.37), (0.075, 0.48), (0.0, 0.53), (-0.075, 0.48)]
    slab(b, rd * 0.875, tg, Z, -rd, arch, 0.0, 0.012, 'root', PUR, PUR_L)
    slab(b, rd * 1.10, tg, Z, rd, arch[::-1], 0.0, 0.012, 'root', PUR, PUR_L)

def ring_gem(b, a, bone_, ln, w, lift, seed):
    """A diamond on a silver mount on the ring's sloped face at angle a."""
    tg, rd = V((-sin(a), cos(a), 0)), V((cos(a), sin(a), 0))
    nrm = rd * SN.x + Z * SN.y
    down = rd * SN.y - Z * SN.x
    c = SP(a, 0.5, 0.02 + lift)
    slab(b, c, tg, down, nrm, diamond(ln * 1.45, w * 1.45), -0.02, 0.014, 'root', mix(SIL, SIL_D, 0.3), SIL_L, inset=0.2, rise=0.008)
    gem(b, c + nrm * 0.022, tg, down, nrm, diamond(ln, w), 0.03, bone_, seed)

# ------------------------------------------------------------------ the horns
def horn(b, n, s):
    c = lambda t: min(0.035, HD(t) * 0.3)
    def body(t):
        w, d, k = HW(t), HD(t), c(t)
        return [(-w, -d + k), (-w + k, -d), (w - k, -d), (w, -d + k), (w, d - k), (w - k, d), (-w + k, d), (-w, d - k)]
    plates = [(0.32, 0.47), (0.485, 0.585), (0.60, 0.76), (0.775, 0.985)]
    def body_col(j, t):
        k = sum(1 for p in plates if p[0] < t)
        return mix(mix(SIL, SIL_D, 0.55), SIL, 0.5 * hsh(k, s, j // 2))
    layer(b, s, n, 0.0, 1.0, body, body_col)
    # outer face: fluted foot (three silver ribs over violet), a dark strap, then raised silver plates between violet edges
    layer(b, s, n, 0.0, 0.27, lambda t: rect(-HW(t) * 0.9, HW(t) * 0.9, HD(t) - 0.01, HD(t) + 0.012),
          lambda j, t: mix(PUR_D, PUR, 0.5 + 0.5 * sin(t * 40)))
    for k in (-1, 0, 1):
        def rib(t, k=k):
            w = HW(t)
            c0 = k * w * 0.62
            return [(c0 - w * 0.17, HD(t)), (c0 + w * 0.17, HD(t)), (c0 + w * 0.11, HD(t) + 0.045), (c0 - w * 0.11, HD(t) + 0.045)]
        layer(b, s, n, 0.02, 0.27, rib, lambda j, t: SIL_L if j > 1 else SIL)
    layer(b, s, n, 0.27, 0.315, lambda t: [(w * 1.0 + (0.022 if w > 0 else -0.022), d + (0.03 if d > 0 else -0.022)) for w, d in rect(-HW(t), HW(t), -HD(t), HD(t))],
          lambda j, t: mix(PUR_D, CHAN, 0.35))
    for k, (ta, tb) in enumerate(plates):
        h = hsh(k, s, 7)
        tone = mix(mix(SIL, SIL_D, 0.3 * ss(0.4, 0.0, h)), SIL_L, 0.75 * ss(0.4, 1.0, h))
        def pl(t):
            w, d = HW(t) * 0.74, HD(t)
            return [(-w, d - 0.005), (w, d - 0.005), (w - 0.022, d + 0.03), (-w + 0.022, d + 0.03)]
        layer(b, s, n, ta, tb, pl, lambda j, t, tone=tone: tone if j > 1 else mix(tone, SIL_D, 0.5))
    for sg in (1, -1):
        layer(b, s, n, 0.32, 0.985, lambda t, sg=sg: rect(sg * HW(t) * 0.79, sg * HW(t) * 0.93, HD(t) - 0.005, HD(t) + 0.012), PUR)
    # inner face: a dark violet channel with a silver spine and two glowing circuit lines
    layer(b, s, n, 0.07, 0.975, lambda t: rect(-HW(t) * 0.74, HW(t) * 0.74, -HD(t) - 0.012, -HD(t) + 0.005),
          lambda j, t: mix(CHAN, PUR_D, 0.3 + 0.7 * hsh(floor(t * 13), s)))
    layer(b, s, n, 0.10, 0.84, lambda t: [(-HW(t) * 0.13, -HD(t)), (HW(t) * 0.13, -HD(t)), (HW(t) * 0.07, -HD(t) - 0.04), (-HW(t) * 0.07, -HD(t) - 0.04)],
          lambda j, t: SIL_L if j > 1 else SIL_D)
    for sg in (1, -1):
        def line(t, sg=sg):
            w0 = sg * HW(t) * (0.44 + 0.14 * jog(t, 3 + sg + s))
            return rect(w0 - 0.011, w0 + 0.011, -HD(t) - 0.019, -HD(t) - 0.008)
        layer(b, s, n, 0.10, 0.94, line, (0, 0, 0), GLOWM)
    layer(b, s, n, 0.875, 0.96, lambda t: rect(-HW(t) * 0.42, HW(t) * 0.42, -HD(t) - 0.022, -HD(t) - 0.008),
          lambda j, t: mix(C_MID, C_HOT, 0.6 * hsh(j, t)), CRYS)                       # the glowing panel under the tip
    # the two side faces: a violet inlay with a glowing circuit line
    for sg in (1, -1):
        layer(b, s, n, 0.05, 0.965, lambda t, sg=sg: rect(sg * (HW(t) - 0.005), sg * (HW(t) + 0.012), -HD(t) * 0.58, HD(t) * 0.58),
              lambda j, t: mix(PUR_D, PUR, 0.25 + 0.5 * hsh(floor(t * 9), sg)))
        def line(t, sg=sg):
            d0 = HD(t) * 0.26 * jog(t, 11 + sg - s, 9)
            return rect(sg * (HW(t) + 0.008), sg * (HW(t) + 0.019), d0 - 0.011, d0 + 0.011)
        layer(b, s, n, 0.08, 0.93, line, (0, 0, 0), GLOWM)
    # gems on the outer face: a large hexagon above the strap and a small diamond higher up
    for j, (t, shape, mount) in enumerate(((0.39, hexagon(0.20, 0.105), hexagon(0.265, 0.155)), (0.62, diamond(0.115, 0.062), diamond(0.165, 0.10)))):
        tg, nr, tv = hframe(s, t)
        c0 = HP(s, station(t), 0, HD(t) + 0.03)
        slab(b, c0, tg, tv, nr, mount, -0.01, 0.016, 'seg%s1' % n, mix(SIL, SIL_D, 0.3), SIL_L, inset=0.2, rise=0.01)
        gem(b, c0 + nr * 0.026, tg, tv, nr, shape, 0.04, 'hg%s%d' % (n, j), 20 + j + s)
    # the stepped plinth under the foot (part of the bare base)
    foot = [(-0.40, 1.02), (0.40, 1.02), (0.40, 1.40), (0.27, 1.555), (-0.27, 1.555), (-0.40, 1.40)]
    slab(b, (0, 0, 0), V((s, 0, 0)), V((0, s, 0)), Z, foot, 0.0, 0.15, 'root', mix(SIL, SIL_D, 0.4), mix(SIL, SIL_L, 0.5), inset=0.06, rise=0.02)
    step = [(-0.36, 1.08), (0.36, 1.08), (0.36, 1.38), (0.23, 1.50), (-0.23, 1.50), (-0.36, 1.38)]
    slab(b, (0, 0, 0), V((s, 0, 0)), V((0, s, 0)), Z, step, 0.13, 0.25, 'root', mix(SIL, SIL_D, 0.2), SIL_L, inset=0.08, rise=0.02)
    slab(b, (0, 0, 0), V((s, 0, 0)), Z, V((0, s, 0)), [(-0.15, 0.035), (0.15, 0.035), (0.12, 0.12), (-0.12, 0.12)], 1.53, 1.562, 'root', PUR_D, PUR)

def emitter(b, n, s):
    """A rod from the horn's inner face to a round housing with a glowing lens, and a pointed crescent claw."""
    e, tv = 'em' + n, V((s, 0, 0))
    q = lambda r, z=0.0, w=0.0: HV(s, w, r, ZE + z)
    metal = lambda t, th, co: mix(mix(SIL_D, SIL, 0.5 + 0.5 * sin(th)), SIL_L, 0.6 * ss(0.7, 1.0, sin(th)))
    b.tube([q(1.02), q(0.93), q(0.86)], [0.125, 0.10, 0.065], e, mix(PUR_D, PUR, 0.4), n=10, up=Z, capk=0.1)
    b.tube([q(0.88), q(0.70)], [0.048, 0.048], e, metal, n=10, up=Z, capk=0.1)
    b.tube([q(0.80), q(0.775)], [0.066, 0.066], e, mix(PUR, PUR_L, 0.3), n=10, up=Z, capk=0.1)
    b.tube([q(0.735), q(0.70), q(0.655), q(0.61)], [0.06, 0.105, 0.135, 0.135], e, metal, n=14, up=Z, capk=0.05)
    b.tube([q(0.615), q(0.59)], [0.148, 0.148], e, mix(PUR_D, PUR, 0.5), n=14, up=Z, capk=0.05)
    b.blob(q(0.60), V((0, s, 0)) * 0.05, 0.108, 0.108, 'orb' + n,
           lambda t, th, co: mix(mix(C_MID, C_DEEP, ss(0.3, 0.9, t)), C_HOT, ss(0.55, 0.0, t)), up=Z, n=12, k=7, mat=CRYS)
    pts, rad = [], []
    for k in range(15):
        th = radians(-74 + 148 * k / 14)
        pts.append(q(0.70 - 0.40 * (1 - cos(th)), 0.37 * sin(th)))
        f = ss(1.0, 0.55, abs(k - 7) / 7)
        rad.append((0.016 + 0.034 * f, 0.02 + 0.06 * f))
    b.tube(pts, rad, e, lambda t, th, co: mix(mix(SIL, SIL_D, 0.5 * ss(0.2, -0.8, cos(th))), SIL_L, 0.6 * ss(0.6, 1.0, abs(sin(th)))), n=8, up=tv, e=4, capk=0.4)
    b.tube([p + V((0, -s, 0)) * 0.012 for p in pts[3:-3]], [(r[0] * 0.5, r[1] * 0.45) for r in rad[3:-3]], e, mix(PUR, PUR_L, 0.4), n=6, up=tv, e=4, capk=0.4)
    for j in range(2):                                   # two bolts from the lens to the crystal, shown in turn
        zz = [q(0.56)]
        for k in range(1, 6):
            zz.append(q(0.56 - 0.055 * k, 0.05 * (hsh(k, j, s) - 0.5) + (0.03 - 0.06 * j) * k / 5, 0.06 * (hsh(k, j + 5, s) - 0.5)))
        b.tube(zz, [0.008, 0.006, 0.007, 0.005, 0.006, 0.003], 'bolt%s%d' % (n, j), (0, 0, 0), n=5, mat=SPARK, capk=0.5)

# ------------------------------------------------------------------ the crystal
def crystal(b):
    """A long six-sided crystal, pointed at both ends, every facet a separate face with its own tones and a bright core."""
    mul = (1.0, 0.86, 1.04, 0.95, 0.88, 1.0)
    rp = lambda i, r, z: P(r * mul[i % 6], radians(22 + 60 * (i % 6)), z)
    top, bot = V((0.01, 0.0, 1.78)), V((0, 0, 0.26))
    def tone(p, k):
        h = hsh(k, 1)
        c = mix(mix(X_DEEP, X_MID, hsh(k, 2)), C_BLU, 0.4 * ss(0.6, 1.0, h))
        c = mix(c, C_PINK, 0.6 * ss(0.5, 0.0, h))
        core = max(0.0, 1 - ((p.z - 1.10) / 0.42) ** 2) * max(0.0, 1 - hypot(p.x, p.y) / 0.36)
        return mix(c, X_HOT, min(0.9, 1.6 * core * (0.4 + 0.6 * hsh(k, 3))))
    def facet(pts, k, hot=None):
        """One flat face with its own atlas chart at true size, so that its vertex tones reach the atlas."""
        e1 = (pts[1] - pts[0]).normalized()
        e2 = e1.cross(pts[2] - pts[0]).cross(e1).normalized()
        uv = [((p - pts[0]).dot(e1), (p - pts[0]).dot(e2)) for p in pts]
        u0, v0 = min(u for u, _ in uv), min(v for _, v in uv)
        uv = [(u - u0, v - v0) for u, v in uv]
        b.charts.append([max(u for u, _ in uv), max(v for _, v in uv), []])
        vs = [b.vert(p, X_HOT if hot == j else tone(p, k * 7 + j), 'crystal', 0.0) for j, p in enumerate(pts)]
        b.face(vs, uv, CRYS, uv)
        b.charts[-1][2][-1].smooth = False
    for i in range(6):
        s0, s1, g0, g1 = rp(i, 0.33, 1.38), rp(i + 1, 0.33, 1.38), rp(i, 0.29, 0.98), rp(i + 1, 0.29, 0.98)
        m = s0.lerp(s1, 0.4 + 0.2 * hsh(i, 4))
        facet([top, s0, m], i * 10)
        facet([top, m, s1], i * 10 + 1)
        c = (s0 + s1 + g0 + g1) / 4 + (s0 + s1).normalized() * 0.012 + Z * 0.1 * (hsh(i, 6) - 0.5)
        for k, (p0, p1) in enumerate(((s0, s1), (s1, g1), (g1, g0), (g0, s0))):
            facet([p0, p1, c], i * 10 + 2 + k, hot=2 if i % 2 == 0 else None)
        f = 0.38 + 0.2 * hsh(i, 5)
        q0, q1 = g0.lerp(bot, f), g1.lerp(bot, 0.38 + 0.2 * hsh((i + 1) % 6, 5))
        facet([g0, g1, q1, q0], i * 10 + 6)
        facet([q0, q1, bot], i * 10 + 7)

def halo(b):
    """Two silver bars that circle the crystal's waist, two thin glowing arcs higher up, and the stars around it."""
    for k in range(2):
        pts = [P(0.45, k * pi + radians(100) * j / 10, ZC - 0.08) for j in range(11)]
        rad = [(0.008 + 0.014 * sin(pi * j / 10) ** 0.6, 0.012 + 0.03 * sin(pi * j / 10) ** 0.6) for j in range(11)]
        b.tube(pts, rad, 'orbit', lambda t, th, co: mix(mix(SIL, SIL_L, ss(0.0, 1.0, sin(th))), PUR, ss(-0.3, -0.9, sin(th))), n=8, up=Z, e=4, capk=0.4)
        u = O2AX.orthogonal().normalized()
        v = O2AX.cross(u)
        pts = [O2C + (u * cos(a) + v * sin(a)) * 0.33 for a in [k * pi + radians(125) * j / 12 for j in range(13)]]
        b.tube(pts, [0.003 + 0.006 * sin(pi * j / 12) for j in range(13)], 'orbit2', (0, 0, 0), n=5, mat=GLOWM, capk=0.5)
    for i, (r, a, z) in enumerate(STARS):
        sz = 0.028 + 0.02 * hsh(i, 1)
        for d in (X, Y, Z):
            b.blob(P(r, a, z), d * sz, 0.007, 0.007, 'star%d' % i, (0, 0, 0), n=4, k=3, mat=SPARK)

def build(b):
    orig = b.vert
    b.vert = lambda co, color, bone_, t: orig(G(co), color, bone_, t)     # everything is modelled in the local frame
    ring(b)
    for n, s in NS:
        horn(b, n, s)
        emitter(b, n, s)
    crystal(b)
    halo(b)

# ------------------------------------------------------------------ clips
SEGN = ['seg%s%d' % (n, k) for n, _ in NS for k in range(3)]
RGN = ['rg%d' % i for i in range(len(CLAMPS + SMALL))]
HGN = ['hg%s%d' % (n, j) for n, _ in NS for j in range(2)]
STARN = ['star%d' % i for i in range(len(STARS))]
BOLTN = ['bolt%s%d' % (n, j) for n, _ in NS for j in range(2)]
EMN = ['em' + n for n, _ in NS]
ORBN = ['orb' + n for n, _ in NS]
TURNED = ['crystal', 'orbit', 'orbit2']
SCALED = SEGN + RGN + HGN + STARN + BOLTN + EMN + ORBN + TURNED
OFF = (0.02, 0.02, 0.02)
O2W = YAWM.to_3x3() @ O2AX

def uni(s): return (s, s, s)

def rest():
    """Every animated bone at rest: each clip keys them all, so no clip inherits what another one left."""
    fk = {n: (I4,) for n in TURNED}
    fk['crystal'] = (I4, V((0, 0, 0)))
    return fk, {n: (1.0, 1.0, 1.0) for n in SCALED}

IDLE = 48

def idle(f):
    fk, sc = rest()
    w = 2 * pi * f / IDLE
    fk['crystal'] = (Rz(0.12 * sin(w)), V((0, 0, 0.04 * sin(w))))           # the crystal bobs and rocks
    fk['orbit'] = (Rz(2 * pi * f / IDLE),)                                  # the bars circle it once per loop (their paint differs)
    fk['orbit2'] = (Matrix.Rotation(-pi * f / IDLE, 4, O2W),)
    sc['crystal'] = uni(1 + 0.015 * sin(2 * w))
    for k, n in enumerate(ORBN):                                            # the lenses pulse in turn
        sc[n] = uni(1 + 0.13 * sin(2 * w + k * pi))
    for k, n in enumerate(BOLTN):                                           # the bolts flicker
        sc[n] = uni(1.0) if hsh((f % IDLE) // 2, k, 7) > 0.45 else OFF
    order = sorted(range(len(RGN)), key=lambda i: (CLAMPS + SMALL)[i])
    for k, i in enumerate(order):                                           # a pulse runs round the ring's diamonds
        ph = k * 2 * pi / len(order)
        sc['rg%d' % i] = uni(1 + 0.2 * max(0.0, cos(w - ph)) ** 3 - 0.2 * max(0.0, cos(ph)) ** 3)
    for k, n in enumerate(HGN):                                             # the horns' gems breathe
        sc[n] = uni(1 + 0.06 * sin(w + k * pi / 2))
    for k, n in enumerate(STARN):                                           # stars twinkle
        sc[n] = uni(0.5 + 0.8 * (0.5 + 0.5 * cos(w * (1 + k % 2) + k * 1.9)) ** 2)
    return fk, planted, sc

CONSTRUCT = 72

def grow(f, t0, dur, lo=0.02):
    """Scale of a part that grows from `lo`, overshoots a little and settles at 1."""
    return curve([(t0, lo, 's'), (t0 + dur * 0.75, 1.04, 'o'), (t0 + dur, 1.0, 's')], f)

def on(f, t0):
    """Scale of a light that comes on at t0 with a flicker."""
    return uni(curve([(t0, 0.02, 's'), (t0 + 1.5, 1.2, 'o'), (t0 + 3.5, 1.0, 's')], f))

def construct(f):
    fk, sc = rest()
    for j, (n, _) in enumerate(NS):
        late = 3 * j
        for k in range(3):                                    # the horns grow segment by segment out of the plinths
            t0 = 3 + late + 11 * k
            sc['seg%s%d' % (n, k)] = OFF if f < t0 else uni(grow(f, t0, 13))
        sc['em' + n] = OFF if f < 36 + late else uni(grow(f, 36 + late, 10))   # the emitters push out of the horns
        sc['orb' + n] = on(f, 56 + late)
        for k in range(2):
            sc['hg%s%d' % (n, k)] = on(f, 50 + late + 3 * k)
            sc['bolt%s%d' % (n, k)] = OFF if f < 63 + 2 * k else on(f, 63 + 2 * k + late)
    for i, deg in enumerate(CLAMPS + SMALL):                  # the ring's diamonds light one after another
        sc['rg%d' % i] = on(f, 44 + 12 * hsh(i, 3))
    s = OFF if f < 44 else uni(curve([(44, 0.02, 's'), (58, 1.05, 'o'), (64, 1.0, 's')], f))    # the crystal rises and swells
    sc['crystal'] = s
    fk['crystal'] = (Rz(curve([(44, 2.5, 's'), (66, 0.0, 'o')], f)), V((0, 0, curve([(44, -0.75, 's'), (62, 0.05, 'o'), (68, 0.0, 's')], f))))
    for n in ('orbit', 'orbit2'):
        sc[n] = OFF if f < 54 else uni(grow(f, 54, 10))
    fk['orbit'] = (Rz(curve([(54, -1.6, 's'), (72, 0.0, 'o')], f)),)
    for k, n in enumerate(STARN):
        sc[n] = OFF if f < 62 else on(f, 63 + k)
    return fk, planted, sc

# ------------------------------------------------------------------ paint views: the building is turned, so the flanks differ
_bk_views, _bk_jobs = buildingkit.set_views, buildingkit.write_jobs

def set_views(ob, limb_bones):
    _bk_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['side']
    VIEWS['side'] = (right, up, cr_, cu, W, False, False)
    VIEWS['left'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    left = VIEWS.pop('left')
    _bk_jobs(unit)
    VIEWS['left'] = left
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of the other flank')}
    json.dump(jobs, open(path, 'w'), indent=1)

buildingkit.set_views, buildingkit.write_jobs = set_views, write_jobs

NOTE = ('The floating violet crystal, the glowing violet gems and lenses, the thin glowing lines, the white bolts and the small stars stay exactly as rendered: '
        'keep their shapes and paint nothing over them. Keep the ring, both horns and both emitters exactly where the render shows them and add no parts.')
UNIT = dict(
    slug='stellar_portal_dome',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/stellar_portal_dome_idle.png',
    describe='an alien psionic stargate: a broad low ground ring of polished silver plates with dark violet rims and glowing violet diamonds, from which two massive curved silver horns rise on opposite sides and bend toward each other without meeting; the horns have dark violet inner faces with glowing circuit lines, fluted feet on stepped plinths, a dark violet strap and large glowing violet gems; between the horns floats a large faceted violet crystal, and from each horn a silver emitter with a glowing lens and a pointed crescent claw reaches toward it',
    paint_style='smooth polished silver-white alien metal plates with bevelled edges, soft lilac reflections and fine engraved panel lines, dark violet recessed channels with thin glowing circuit lines, purple metal bands, glowing violet gems and a glowing violet crystal. Strong contrast between pale silver and dark violet. No rivets, no rust, no hazard stripes.',
    paint_notes={v: NOTE for v in ('side', 'front', 'back', 'top')},      # write_jobs copies the side prompt for 'left'
    build=build,
    materials=MATS,
    legs=lambda: [],
    clips={'Idle': dict(frames=IDLE, pose=idle, loop=True),
           'Construct': dict(frames=CONSTRUCT, pose=construct)},
)
run(UNIT, __file__)
