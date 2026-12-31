"""Gargoyle Fiend (blood_spitter, Nocturne Coven): a crouching horned stone gargoyle on two legs with half-folded
bat wings, iron plates with glowing runes and bone-hilted blades on its forearms; it spits clotted blood.
Run: ../kit/unit.sh blood_spitter stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import random

# ------------------------------------------------------------------ materials and colours
GLOWC = L(1.0, 0.09, 0.05)
MATS = [
    dict(name='Stone', rough=0.72, coat=0.05),
    dict(name='Membrane', rough=0.8, coat=0.0),
    dict(name='Glow', color=GLOWC, emit=2.5, rough=0.3),
    dict(name='Horn', tex='horn', normal=1.0, rough=0.4, coat=0.3, tile=0.35),
    dict(name='Iron', rough=0.42, coat=0.15, metallic=0.7),
    dict(name='Cloth', rough=0.85, coat=0.0),
] + EARTH_MATS
EARTH = (6, 7, 8)
STONEM, MEMBM, GLOWM, HORNM, IRONM, CLOTHM = range(6)

STONE = L(0.36, 0.36, 0.39); STONE_D = L(0.19, 0.19, 0.22); STONE_L = L(0.52, 0.52, 0.55)
BELLYC = L(0.36, 0.32, 0.30)
IRON = L(0.33, 0.34, 0.38); IRON_L = L(0.60, 0.61, 0.65); IRON_D = L(0.16, 0.16, 0.19)
RED = L(0.50, 0.14, 0.14); RED_D = L(0.28, 0.07, 0.08)
LEATH = L(0.38, 0.25, 0.15)
BONEC = L(0.86, 0.79, 0.58); BONE_D = L(0.55, 0.47, 0.32)
HORNC = L(0.40, 0.35, 0.27); HORN_D = L(0.24, 0.21, 0.17)
MEMB = L(0.42, 0.27, 0.26); MEMB_D = L(0.26, 0.17, 0.18)
DARK = L(0.10, 0.05, 0.05)
X, Y = V((1, 0, 0)), V((0, 1, 0))

def stone(dark=0.6, base=STONE):
    """Stone skin, lit from above: lighter on the upper side of a part, darker beneath."""
    return lambda t, th, co: mix(mix(base, STONE_D, dark * ss(0.2, -0.8, sin(th))), STONE_L, 0.35 * ss(0.5, 1.0, sin(th)))

def iron(t, th, co):
    return mix(IRON, IRON_L, ss(0.75, 0.98, abs(cos(th))))

def cloth(t, th, co):
    return mix(RED, RED_D, 0.3 + 0.6 * t)

def perp(v, d):
    """v made perpendicular to d, normalised."""
    v, d = V(v), V(d).normalized()
    return (v - d * v.dot(d)).normalized()

def rune(b, f, strokes, bone, nrm, r=0.013):
    """Glowing rune: strokes are polylines in a local plane, f(x, y) puts a point on the surface."""
    for st in strokes:
        b.tube([f(x, y) for x, y in st], [(r, r * 0.6)] * len(st), bone, GLOWC, n=6, up=nrm, mat=GLOWM, capk=0.5)

RUNE_A = [[(-.55, .5), (.5, .5), (.5, -.15), (-.15, -.15), (-.15, .15), (.15, .15)], [(-.55, .1), (-.55, -.55), (.5, -.55)]]
RUNE_B = [[(.4, .55), (-.35, .55), (-.35, .0), (.35, .0), (.35, -.55), (-.4, -.55)]]
RUNE_C = [[(-.4, .5), (0, .1), (.4, .5)], [(0, .1), (0, -.55)]]

def plate(b, c, n, along, ln, w, bone, runes=None, th=0.028, e=4.5):
    """A thick iron plate lying on a surface with normal n, pointed along `along`, with an optional rune."""
    c, n = V(c), V(n).normalized()
    al = perp(along, n)
    ac = n.cross(al)
    b.blob(c, al * ln, w, th, bone, iron, up=n, e=e, mat=IRONM, n=14, k=8)
    b.blob(c + n * th * 0.5, al * ln * 0.7, w * 0.66, th * 0.9, bone, mix(IRON, IRON_D, 0.5), up=n, e=e, mat=IRONM, n=12, k=6)
    if runes:
        rune(b, lambda x, y: c + n * (th * 1.32) + ac * x * w * 0.6 + al * y * ln * 0.55, runes, bone, n, r=0.012)

def tatter(b, base, tip, w, bone, up, sag=0.0):
    base, tip = V(base), V(tip)
    mid = base.lerp(tip, 0.55) + V(up).normalized() * sag
    b.tube([base, base.lerp(mid, 0.6), mid, tip], [(w, 0.01), (w * 0.95, 0.01), (w * 0.7, 0.009), (0.004, 0.004)], bone,
           cloth, up=up, k=9, n=8, mat=CLOTHM, capk=1.0)

# ------------------------------------------------------------------ torso
TP = [V((-0.22, 0, 0.93)), V((-0.14, 0, 1.10)), V((-0.04, 0, 1.32)), V((0.08, 0, 1.54)), V((0.20, 0, 1.70)), V((0.30, 0, 1.78))]
TR = [(0.20, 0.17), (0.235, 0.19), (0.215, 0.175), (0.35, 0.26), (0.36, 0.25), (0.17, 0.15)]
TFINE, RFINE = cr(TP, 101), cr(TR, 101)

def tw(t, co):
    a, c = ss(1.08, 1.24, co.z), ss(1.34, 1.50, co.z)
    return [('pelvis', 1 - a), ('spine', a * (1 - c)), ('chest', a * c)]

def tframe(t):
    """Centre, axis, dorsal direction and radii of the torso at t."""
    i = max(1, min(99, int(t * 100)))
    tg = (TFINE[i + 1] - TFINE[i - 1]).normalized()
    return TFINE[i], tg, V((-tg.z, 0, tg.x)), RFINE[i]

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (-0.20, 0, 0.98), (-0.10, 0, 1.18), 'root')
    bone('spine', (-0.10, 0, 1.18), (0.0, 0, 1.42), 'pelvis')
    bone('chest', (0.0, 0, 1.42), (0.22, 0, 1.72), 'spine')
    bone('neck', (0.22, 0, 1.72), (0.44, 0, 1.76), 'chest')
    dors = V((-0.85, 0, 0.5)).normalized()

    def col(t, th, co):
        c = mix(mix(BELLYC, STONE_D, 0.35), STONE, ss(-0.5, 0.3, sin(th)))
        abs_ = ss(0.2, 0.3, t) * ss(0.6, 0.5, t) * ss(-0.5, -0.9, sin(th))
        c = mix(c, STONE_D, 0.5 * abs_ * sin(t * pi * 16) ** 2)
        return mix(c, STONE_L, 0.4 * ss(0.7, 1.0, sin(th)))
    b.tube(TP, TR, tw, col, k=41, n=24, e=2.25, up=dors, mat=STONEM)
    for s in (1, -1):
        b.side = s
        # chest muscles and the bulge of the shoulder blades
        c, tg, up, r = tframe(0.62)
        b.blob(c - up * (r[1] - 0.03) + Y * 0.15, tg * 0.08 + Y * 0.10, 0.16, 0.08, 'chest', stone(0.4), up=-up, n=12, k=8, mat=STONEM)
        c, tg, up, r = tframe(0.72)
        b.blob(c + up * (r[1] - 0.04) + Y * 0.20, tg * 0.13 + Y * 0.06, 0.15, 0.09, 'chest', stone(0.3), up=up, n=12, k=8, mat=STONEM)
    b.side = 1
    # spikes along the spine
    for t, ln in ((0.30, 0.11), (0.45, 0.15), (0.60, 0.19), (0.74, 0.21), (0.87, 0.17)):
        c, tg, up, r = tframe(t)
        p = c + up * (r[1] * 0.95)
        b.spine(p - up * 0.03, p + up * ln - tg * ln * 0.5, 0.05, tw if t < 0.6 else 'chest', c0=STONE, c1=STONE_L,
                mid=p + up * ln * 0.55 - tg * ln * 0.12, mat=STONEM)
    b.tube([(0.16, 0, 1.69), (0.32, 0, 1.75), (0.50, 0, 1.78)], [(0.22, 0.20), (0.18, 0.17), (0.15, 0.15)], 'neck',
           stone(0.7), k=7, n=16, mat=STONEM)
    # tail
    T = [V((-0.28, 0, 0.98)), V((-0.48, 0, 0.86)), V((-0.66, 0, 0.70)), V((-0.80, 0, 0.60)), V((-0.95, 0, 0.62))]
    bone('tail1', T[0], T[2], 'pelvis')
    bone('tail2', T[2], T[4], 'tail1')

    def tailw(t, co):
        w = ss(-0.56, -0.74, co.x)
        return [('tail1', 1 - w), ('tail2', w)]
    b.tube(T, [0.11, 0.085, 0.06, 0.04, 0.01], tailw, stone(0.6), k=21, n=12, mat=STONEM, capk=1.5)
    fine = cr(T, 21)
    for i in (5, 9, 13, 16):
        tg = (fine[i + 1] - fine[i - 1]).normalized()
        up = V((-tg.z, 0, tg.x))
        r = 0.10 - 0.0045 * i
        b.spine(fine[i] + up * r * 0.6, fine[i] + up * (r + 0.09) - tg * 0.05, 0.035, tailw, c0=STONE, c1=STONE_L, mat=STONEM)

# ------------------------------------------------------------------ head
HD = V((0.97, 0, -0.24)).normalized()
HF = V((0.24, 0, 0.97)).normalized()
HC = V((0.58, 0, 1.80))
JAW_OPEN = radians(34)
JP = HC - HF * 0.19
JD = HD * cos(JAW_OPEN) - HF * sin(JAW_OPEN)
JF = HF * cos(JAW_OPEN) + HD * sin(JAW_OPEN)
MAW = JP + (HD + JD).normalized() * 0.34      # where the clot leaves the mouth (rest pose)

def hp(along, up=0.0, side=0.0):
    return HC + HD * along + HF * up + Y * side

def build_head(b):
    b.side = 1
    bone('head', (0.44, 0, 1.76), HC + HD * 0.32, 'neck')
    bone('jaw', JP, JP + JD * 0.36, 'head')
    b.tube([hp(-0.24), hp(-0.14, 0.02), hp(0.0, 0.03), hp(0.12, 0.01), hp(0.21, -0.02)],
           [(0.09, 0.09), (0.20, 0.19), (0.225, 0.21), (0.20, 0.18), (0.14, 0.11)], 'head', stone(0.5),
           up=HF, k=18, n=20, e=2.2, mat=STONEM, capk=0.3)
    b.tube([hp(0.06, -0.09), hp(0.22, -0.085), hp(0.34, -0.09), hp(0.43, -0.10)],
           [(0.16, 0.085), (0.15, 0.09), (0.125, 0.08), (0.09, 0.06)], 'head', stone(0.7), up=HF, k=10, n=16, e=2.3, mat=STONEM)
    b.blob(hp(0.42, -0.05), HD * 0.05, 0.07, 0.045, 'head', STONE_L, up=HF, n=10, k=6, mat=STONEM)
    # heavy frowning brow
    b.tube([hp(0.15, 0.065, -0.21), hp(0.22, 0.12, -0.10), hp(0.24, 0.075, 0), hp(0.22, 0.12, 0.10), hp(0.15, 0.065, 0.21)],
           [0.03, 0.042, 0.034, 0.042, 0.03], 'head', STONE_L, k=13, n=8, mat=STONEM, up=HF)
    # crest of small spikes over the skull
    for a, ln in ((-0.02, 0.13), (-0.14, 0.12)):
        p = hp(a, 0.215)
        b.spine(p - HF * 0.03, p + HF * ln - HD * 0.06, 0.04, 'head', c0=STONE, c1=STONE_L, mat=STONEM)
    for s in (1, -1):
        b.side = s
        b.blob(hp(0.20, -0.05, 0.15), HD * 0.09, 0.045, 0.05, 'head', STONE_L, n=8, k=6, mat=STONEM)   # cheekbone
        b.blob(hp(0.455, -0.065, 0.03), HF * 0.025, 0.018, 0.012, 'head', DARK, up=HF, n=8, k=5, mat=CLOTHM)  # nostril
        n = (HD * 0.9 + HF * 0.2 + Y * 0.35).normalized()
        e = hp(0.225, 0.01, 0.105)
        ax = n.cross(HF).normalized()
        b.blob(e, ax * 0.075, 0.075, 0.04, 'head', DARK, up=n, n=12, k=8, mat=CLOTHM)
        b.blob(e + n * 0.03 - HF * 0.005, ax * 0.042, 0.042, 0.024, 'head', GLOWC, up=n, n=10, k=6, mat=GLOWM)
        # long pointed ear
        b.tube([hp(-0.02, -0.02, 0.19), hp(-0.10, 0.03, 0.32), hp(-0.26, 0.08, 0.50)], [(0.04, 0.018), (0.075, 0.016), (0.004, 0.004)],
               'head', lambda t, th, co: mix(STONE_D, STONE, t), up=(1, 0.5, 0.2), k=9, n=8, mat=STONEM, capk=1.0)
        # the two great ridged horns, sweeping up and back, their tips turning forward
        H = [hp(-0.08, 0.15, 0.12), hp(-0.22, 0.38, 0.19), hp(-0.30, 0.58, 0.27), hp(-0.26, 0.74, 0.31), hp(-0.15, 0.85, 0.30)]
        b.tube(H, [0.115, 0.105, 0.085, 0.05, 0.01], 'head',
               lambda t, th, co: mix(mix(HORN_D, HORNC, sin(t * pi * 7) ** 2), BONEC, ss(0.8, 1.0, t) * 0.8), k=37, n=10,
               mod=lambda t, th: 1 + 0.12 * sin(t * pi * 7) ** 2 * (1 - t), mat=HORNM, capk=1.5)
        # smaller horns behind them, spikes at the jaw hinge
        p = hp(-0.14, 0.10, 0.17)
        b.spine(p, p + V((-0.16, 0.26, 0.30)), 0.055, 'head', c0=HORNC, c1=BONEC, mid=p + V((-0.03, 0.17, 0.10)), mat=HORNM)
        p = hp(0.02, -0.14, 0.16)
        b.spine(p, p + V((-0.03, 0.20, 0.05)), 0.04, 'head', c0=HORNC, c1=BONEC, mid=p + V((0.0, 0.10, -0.01)), mat=HORNM)
        p = hp(0.10, -0.17, 0.13)
        b.spine(p, p + V((0.02, 0.13, -0.05)), 0.03, 'head', c0=HORNC, c1=BONEC, mat=HORNM)
        b.blob(JP + Y * 0.13 + HD * 0.03, HF * 0.09, 0.045, 0.06, 'head', STONE_D, up=HD, n=8, k=6, mat=STONEM)   # jaw hinge
        for i, a in enumerate((8, 27, 46, 65, 83)):
            p = hp(0.27, -0.155) + HD * 0.15 * cos(radians(a)) + Y * 0.115 * sin(radians(a))
            ln = 0.14 if i == 1 else 0.07
            b.spine(p + HF * 0.02, p - HF * ln + HD * 0.015, 0.024 if i == 1 else 0.018, 'head', c0=BONEC, c1=BONEC, mat=HORNM)
        for i, a in enumerate((10, 32, 54, 76)):
            p = JP + JD * 0.235 + JF * 0.03 + JD * 0.125 * cos(radians(a)) + Y * 0.10 * sin(radians(a))
            ln = 0.12 if i == 1 else 0.065
            b.spine(p - JF * 0.01, p + JF * ln, 0.022 if i == 1 else 0.017, 'jaw', c0=BONEC, c1=BONEC, mat=HORNM)
        # chin spikes
        p = JP + JD * 0.30 - JF * 0.03 + Y * 0.04
        b.spine(p, p - JF * 0.15 + JD * 0.02, 0.03, 'jaw', c0=STONE, c1=STONE_L, mat=STONEM)
    b.side = 1
    b.tube([JP - JD * 0.03, JP + JD * 0.12, JP + JD * 0.28, JP + JD * 0.385],
           [(0.15, 0.05), (0.145, 0.055), (0.12, 0.05), (0.07, 0.035)], 'jaw',
           lambda t, th, co: mix(STONE, STONE_D, ss(0.3, -0.5, sin(th))), up=JF, k=10, n=16, e=2.4, mat=STONEM)
    # the glowing throat: roof on the skull, floor on the jaw, the fire at the back
    b.blob(hp(0.20, -0.135), HD * 0.20, 0.11, 0.035, 'head', GLOWC, up=HF, n=10, k=7, mat=GLOWM)
    b.blob(JP + JD * 0.19 + JF * 0.035, JD * 0.17, 0.10, 0.03, 'jaw', GLOWC, up=JF, n=10, k=7, mat=GLOWM)
    b.blob(JP + (HD + JD).normalized() * 0.10, (HD + JD).normalized() * 0.10, 0.11, 0.08, 'head', GLOWC, up=HF, n=10, k=7, mat=GLOWM)

# ------------------------------------------------------------------ arms and blades
SH, EL, WR = V((0.14, 0.52, 1.66)), V((0.06, 0.68, 1.16)), V((0.42, 0.66, 0.84))
FD = (WR - EL).normalized()
HT = WR + (FD + V((0, -0.1, -0.3))).normalized() * 0.22
OUT_ = perp(Y, FD)                       # outward face of the forearm
ACR = FD.cross(OUT_)
BLADE0, BLADE1 = WR + FD * 0.22 + OUT_ * 0.16, WR + FD * 0.84 + OUT_ * 0.16

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    ua, fa, ha = 'uarm' + sfx, 'farm' + sfx, 'hand' + sfx
    bone(ua, SH, EL, 'chest', s); bone(fa, EL, WR, ua, s); bone(ha, WR, HT, fa, s)
    nrm = (EL - SH).cross(WR - EL).normalized()
    SC, R = SH + V((-0.02, 0.02, 0.03)), 0.215
    b.blob(SC, (0, 0, R), R, R, ua, stone(0.5), up=X, n=18, k=12, mat=STONEM)
    n0 = V((0.30, 0.90, 0.32)).normalized()
    u, v = perp(X, n0), None
    v = n0.cross(u)
    rune(b, lambda x, y: SC + (n0 + u * x * 0.55 + v * y * 0.55).normalized() * (R + 0.004), RUNE_A, ua, n0, r=0.016)
    uk = [(0, (0.14, 0.14)), (0.4, (0.15, 0.16)), (0.85, (0.105, 0.11)), (1, (0.10, 0.10))]
    b.seg(SH, EL, uk, 12, ua, stone(0.6), up=nrm, n=16, mat=STONEM)
    b.blob(EL, (EL - SH).normalized() * 0.08, 0.10, 0.10, fa, STONE_D, up=nrm, n=10, mat=STONEM)
    b.spine(EL - FD * 0.04, EL - FD * 0.22 + V((-0.06, 0, 0.04)), 0.05, fa, c0=STONE, c1=STONE_L, mat=STONEM)   # elbow spike
    fk = [(0, (0.10, 0.10)), (0.25, (0.135, 0.13)), (0.7, (0.105, 0.10)), (1, (0.085, 0.075))]
    b.seg(EL, WR, fk, 12, fa, stone(0.6), up=nrm, n=16, mat=STONEM)
    # red cloth wound round the wrist, a leather strap below the elbow
    ts = [0.62 + 0.36 * i / 14 for i in range(15)]
    b.tube([EL.lerp(WR, t) for t in ts], [keyed(fk, t) + V((0.014, 0.014)) for t in ts], fa,
           lambda t, th, co: mix(RED, RED_D, 0.5 + 0.5 * sin(t * 8 * pi + th)), up=nrm, n=14, mat=CLOTHM, capk=0.2,
           mod=lambda t, th: 1 + 0.05 * sin(t * 8 * pi + th) ** 2)
    c = EL.lerp(WR, 0.36)
    b.tube([c - FD * 0.03, c + FD * 0.03], [keyed(fk, 0.36) + V((0.016, 0.016))] * 2, fa, LEATH, up=nrm, n=14, mat=CLOTHM, capk=0.1)
    # bracer plate, the spine-and-skull hilt lying on it, and the forked blade beyond the hand
    plate(b, EL.lerp(WR, 0.48) + OUT_ * 0.115, OUT_, FD, 0.27, 0.12, fa, th=0.03)
    V0, V1 = EL.lerp(WR, 0.02) + OUT_ * 0.175, WR + FD * 0.02 + OUT_ * 0.175
    for i in range(5):
        p = V0.lerp(V1, i / 4)
        b.blob(p, FD * 0.045, 0.042, 0.04, fa, BONEC, up=OUT_, n=8, k=6, mat=HORNM)
        b.blob(p, ACR * (0.10 - 0.008 * i), 0.024, 0.022, fa, lambda t, th, co: mix(BONE_D, BONEC, abs(2 * t - 1)),
               up=OUT_, n=8, k=8, mat=HORNM)
    sk = WR + FD * 0.13 + OUT_ * 0.17
    b.tube([sk - FD * 0.07, sk, sk + FD * 0.07, sk + FD * 0.12], [(0.05, 0.05), (0.075, 0.065), (0.06, 0.05), (0.035, 0.03)], fa,
           BONEC, up=OUT_, k=9, n=12, mat=HORNM)
    for sg in (1, -1):
        b.blob(sk + FD * 0.035 + ACR * sg * 0.032 + OUT_ * 0.052, FD * 0.022, 0.02, 0.012, fa, DARK, up=OUT_, n=8, k=5, mat=CLOTHM)
        p = sk - FD * 0.02 + ACR * sg * 0.06
        b.spine(p, p + ACR * sg * 0.09 - FD * 0.07, 0.024, fa, c0=BONEC, c1=BONE_D, mat=HORNM)
    b.blob(BLADE0 - FD * 0.02, ACR * 0.12, 0.035, 0.03, fa, iron, up=OUT_, e=4, mat=IRONM, n=10, k=8)   # guard
    for sg in (1, -1):
        o = ACR * sg * 0.052
        b.tube([BLADE0 + o, BLADE0.lerp(BLADE1, 0.25) + o * 1.25, BLADE0.lerp(BLADE1, 0.75) + o * 1.1, BLADE1 + o * 0.5],
               [(0.042, 0.016), (0.05, 0.016), (0.042, 0.013), (0.004, 0.004)], fa,
               lambda t, th, co: mix(mix(IRON, IRON_D, 0.3), IRON_L, ss(0.6, 0.98, abs(cos(th)))), up=OUT_, k=13, n=8, e=1.6,
               mat=IRONM, capk=2.0)
    b.tube([BLADE0, BLADE0.lerp(BLADE1, 0.66)], [(0.016, 0.012), (0.008, 0.008)], fa, GLOWC, up=OUT_, n=6, mat=GLOWM, k=5)
    # hand: palm, four clawed fingers curling in, thumb
    hd = (HT - WR).normalized()
    sd = perp(V((0.35, 1, 0)), hd)
    curl = sd.cross(hd) * (1 if sd.cross(hd).x < 0 else -1)    # toward the body
    b.blob(WR + hd * 0.10, hd * 0.14, 0.12, 0.07, ha, stone(0.5), up=curl, n=12, k=8, mat=STONEM)
    for i, o in enumerate((-1.5, -0.5, 0.5, 1.5)):
        base = WR + hd * 0.19 + sd * o * 0.065
        d = (hd + sd * o * 0.16).normalized()
        k1 = base + d * 0.14 - curl * 0.02
        k2 = k1 + d * 0.10 + curl * 0.065
        b.tube([base, k1, k2], [0.042, 0.039, 0.031], ha, stone(0.5), k=7, n=8, mat=STONEM)
        b.spine(k2 - d * 0.01, k2 + d * 0.07 + curl * 0.15, 0.03, ha, c0=BONE_D, c1=BONEC, mid=k2 + d * 0.07 + curl * 0.05, mat=HORNM)
    base = WR + hd * 0.09 - sd * 0.11
    k2 = base - sd * 0.09 + hd * 0.10 + curl * 0.04
    b.tube([base, k2], [0.044, 0.034], ha, stone(0.5), n=8, mat=STONEM, k=5)
    b.spine(k2, k2 + hd * 0.10 + curl * 0.10 - sd * 0.02, 0.03, ha, c0=BONE_D, c1=BONEC, mat=HORNM)

# ------------------------------------------------------------------ legs
HP, AN, TOE = V((-0.12, 0.25, 0.98)), V((-0.20, 0.34, 0.20)), V((0.14, 0.42, 0.05))
LEG_L, LEG_POLE = (0.53, 0.50), V((1, 0.35, 0.1))
KN, _ = ik2(HP, AN, LEG_L[0], LEG_L[1], LEG_POLE)

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th_, sh_, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th_, HP, KN, 'pelvis', s); bone(sh_, KN, AN, th_, s); bone(ft, AN, TOE, sh_, s)
    nrm = (KN - HP).cross(AN - KN).normalized()
    td, sdn = (KN - HP).normalized(), (AN - KN).normalized()
    b.blob(HP + V((-0.02, -0.02, 0.0)), (0.04, 0, 0.10), 0.19, 0.19, th_, stone(0.5), up=Y, n=14, k=8, mat=STONEM)
    tk = [(0, (0.17, 0.18)), (0.35, (0.165, 0.18)), (1, (0.115, 0.115))]
    b.seg(HP, KN, tk, 12, th_, stone(0.6), up=nrm, n=16, mat=STONEM)
    c = HP.lerp(KN, 0.78)
    b.tube([c - td * 0.03, c + td * 0.03], [keyed(tk, 0.78) + V((0.015, 0.015))] * 2, th_, LEATH, up=nrm, n=14, mat=CLOTHM, capk=0.1)
    pn = perp(V((0.45, 0.85, 0.25)), td)
    plate(b, HP.lerp(KN, 0.42) + pn * 0.185, pn, td, 0.20, 0.14, th_, runes=RUNE_B, th=0.03)
    b.blob(KN, td * 0.07, 0.118, 0.12, sh_, STONE, up=nrm, n=10, mat=STONEM)
    kf = perp(X, sdn)
    b.blob(KN + kf * 0.10 + sdn * 0.03, sdn * 0.10, 0.10, 0.04, sh_, iron, up=kf, e=3.5, mat=IRONM, n=12, k=7)   # knee guard
    sk = [(0, (0.12, 0.12)), (0.3, (0.14, 0.165)), (0.8, (0.10, 0.105)), (1, (0.09, 0.09))]
    b.seg(KN, AN, sk, 12, sh_, stone(0.6), up=nrm, n=14, mat=STONEM)
    # foot: heel, instep, three clawed toes and a spur
    fwd = V((TOE.x - AN.x, TOE.y - AN.y, 0)).normalized()
    sd = Z.cross(fwd)
    b.blob(AN + V((-0.02, 0, -0.08)), (0.06, 0, -0.03), 0.075, 0.08, ft, STONE_D, n=10, mat=STONEM)
    b.tube([AN + Z * 0.0, AN + fwd * 0.12 - Z * 0.07, AN + fwd * 0.24 - Z * 0.12], [(0.08, 0.08), (0.10, 0.065), (0.12, 0.05)], ft,
           stone(0.5), n=12, mat=STONEM, k=7)
    b.spine(AN + V((-0.05, 0, -0.10)), AN - fwd * 0.20 + V((0, 0, -0.19)), 0.035, ft, c0=STONE_D, c1=BONEC,
            mid=AN - fwd * 0.13 + V((0, 0, -0.11)), mat=HORNM)
    for o in (-1, 0, 1):
        d = (fwd * cos(o * 0.30) + sd * sin(o * 0.30)).normalized()
        base = AN + fwd * 0.22 + sd * o * 0.055
        base.z = 0.085
        ln = 0.17 if o == 0 else 0.14
        tipp = base + d * ln
        tipp.z = 0.045
        b.tube([base, base + d * ln * 0.5 + Z * 0.03, tipp], [0.045, 0.045, 0.036], ft, stone(0.5), k=7, n=8, mat=STONEM)
        end = tipp + d * 0.14
        end.z = 0.004
        b.spine(tipp - d * 0.02 + Z * 0.01, end, 0.034, ft, c0=BONE_D, c1=BONEC, mid=tipp + d * 0.06 + Z * 0.035, mat=HORNM)

# ------------------------------------------------------------------ wings
WR_, WE, WW = V((-0.08, 0.20, 1.72)), V((-0.42, 0.52, 2.05)), V((-0.28, 0.92, 2.42))
WTIPS = [V((-0.30, 1.38, 1.40)), V((-0.62, 1.12, 1.10)), V((-0.80, 0.70, 1.05))]
WBODY = V((-0.24, 0.20, 1.32))

def panel(b, A, B, bone_, k=8, m=6, th=0.008, sag=0.05, scallop=0.14):
    """A two-sided wing membrane spanned between the lines A = (A0, A1) and B = (B0, B1), with a scalloped far edge."""
    A0, A1, B0, B1 = V(A[0]), V(A[1]), V(B[0]), V(B[1])
    n = (A1 - A0).cross(B1 - B0)
    if n.length < 1e-6:
        n = (A1 - A0).cross(B0 - A0)
    n.normalize()
    Wd = max((A0 - B0).length, (A1 - B1).length)
    Ln = ((A1 - A0).length + (B1 - B0).length) / 2
    b.charts.append([2 * Wd, Ln, []])
    t0 = 0.04 if (A0 - B0).length < 1e-6 else 0.0
    rows = []
    for i in range(k + 1):
        t = t0 + (1 - t0) * i / k
        ring = []
        for j in range(2 * m):
            u = j / m if j <= m else (2 * m - j) / m
            off = 0 if j in (0, m) else (1 if j < m else -1)
            tt = t * (1 - scallop * sin(pi * u) * t)
            co = A0.lerp(A1, tt).lerp(B0.lerp(B1, tt), u) + n * (sag * sin(pi * u) * tt + th * off)
            c = mix(MEMB, MEMB_D, 0.75 * abs(cos(pi * u)) ** 3 + 0.25 * sin(t * 9 + u * 5) ** 2)
            ring.append(b.vert(co, c, bone_, t))
        rows.append(ring)
    for i in range(k):
        for j in range(2 * m):
            j1 = (j + 1) % (2 * m)
            uv = [((jj) / (2 * m) * 2 * Wd, (ii) / k * Ln) for ii, jj in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j))]
            b.face((rows[i][j], rows[i][j1], rows[i + 1][j1], rows[i + 1][j]), uv, MEMBM, uv)

def build_wing(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    w1, w2 = 'wing1' + sfx, 'wing2' + sfx
    bone(w1, WR_, WE, 'chest', s); bone(w2, WE, WW, w1, s)
    wcol = lambda t, th, co: mix(STONE_D, STONE, 0.3 + 0.5 * ss(-0.3, 0.8, sin(th)))
    b.blob(WR_, (WE - WR_).normalized() * 0.10, 0.10, 0.10, 'chest', stone(0.4), n=10, mat=STONEM)
    b.tube([WR_, WR_.lerp(WE, 0.5) + V((-0.03, 0, 0.03)), WE], [0.075, 0.06, 0.055], w1, wcol, k=9, n=10, mat=STONEM)
    b.blob(WE, (WW - WE).normalized() * 0.05, 0.065, 0.065, w2, STONE_D, n=8, mat=STONEM)
    b.tube([WE, WE.lerp(WW, 0.5) + V((-0.03, 0.02, 0)), WW], [0.055, 0.045, 0.045], w2, wcol, k=9, n=10, mat=STONEM)
    b.blob(WW, (0, 0, 0.05), 0.06, 0.06, w2, STONE_D, n=8, mat=STONEM)
    # thumb claw hooking forward over the wrist
    b.spine(WW + V((0, 0, 0.02)), WW + V((0.34, 0.02, 0.04)), 0.05, w2, c0=HORNC, c1=BONEC, mid=WW + V((0.16, 0.02, 0.22)), mat=HORNM)

    def w3(t, co):
        da = (co - WW).cross(co - WTIPS[2]).length / (WTIPS[2] - WW).length
        db = (co - WE).cross(co - WBODY).length / (WBODY - WE).length
        w = db / (da + db + 1e-6)
        return [(w1, 1 - w), (w2, w)]
    for i, tip in enumerate(WTIPS):
        bow = perp(V((-0.3, 0.6, 0.6)), tip - WW) * 0.07
        mid = WW.lerp(tip, 0.5) + bow
        b.tube([WW, mid, tip], [0.036, 0.028, 0.008], w2, wcol, k=13, n=8, mat=STONEM, capk=2.0)
        b.blob(mid, (tip - WW).normalized() * 0.03, 0.036, 0.036, w2, STONE, n=8, k=5, mat=STONEM)
        b.spine(tip, tip + (tip - mid).normalized() * 0.12, 0.014, w2, c0=STONE_D, c1=HORNC, mat=HORNM)
    panel(b, (WW, WTIPS[0]), (WW, WTIPS[1]), w2)
    panel(b, (WW, WTIPS[1]), (WW, WTIPS[2]), w2)
    panel(b, (WW, WTIPS[2]), (WE, WBODY), w3, sag=0.03, scallop=0.10)
    panel(b, (WBODY, WR_), (WBODY, WE), w1, sag=0.0, scallop=0.0, m=3, k=4)

# ------------------------------------------------------------------ gear
def build_gear(b):
    b.side = 1
    # belt with a shield plate in front, hip straps and the torn loincloth
    c, tg, up, r = tframe(0.13)
    b.tube([c - tg * 0.045, c + tg * 0.045], [r * 1.05 + V((0.014, 0.014))] * 2, 'pelvis', LEATH, n=24, e=2.25, up=up,
           mat=CLOTHM, capk=0.1)
    fr = c - up * (r[1] * 1.05 + 0.03)
    plate(b, fr - tg * 0.03, -up, -tg, 0.15, 0.115, 'pelvis', runes=RUNE_C, th=0.03, e=3.2)
    for s in (1, -1):
        b.side = s
        b.blob(c + Y * (r[0] * 1.05 + 0.02) - up * 0.05, tg * 0.06, 0.07, 0.02, 'pelvis', iron, up=Y, e=4, mat=IRONM, n=10, k=6)
    b.side = 1
    bone('cloth_f', fr - tg * 0.10, fr - tg * 0.10 + V((0.02, 0, -0.45)), 'pelvis')
    bone('cloth_b', (-0.38, 0, 0.92), (-0.50, 0, 0.50), 'pelvis')
    p0 = fr - tg * 0.10 + up * 0.02
    b.tube([p0, p0 + V((0.03, 0, -0.18)), p0 + V((0.04, 0, -0.36))], [(0.14, 0.014), (0.13, 0.014), (0.10, 0.012)], 'cloth_f',
           cloth, up=X, k=9, n=12, mat=CLOTHM, e=3)
    for y, dz in ((0.06, -0.60), (-0.05, -0.52), (0.0, -0.44)):
        tatter(b, p0 + V((0.04, y, -0.34)), p0 + V((0.05, y * 1.3, dz)), 0.045, 'cloth_f', X)
    b.tube([(-0.40, 0, 0.90), (-0.47, 0, 0.72), (-0.50, 0, 0.56)], [(0.15, 0.014), (0.14, 0.014), (0.11, 0.012)], 'cloth_b',
           cloth, up=X, k=9, n=12, mat=CLOTHM, e=3)
    for y, z in ((0.07, 0.36), (-0.06, 0.42)):
        tatter(b, (-0.50, y, 0.58), (-0.52, y * 1.2, z), 0.05, 'cloth_b', X)
    # baldric from the right shoulder to the left hip, with a rune plate on the chest
    C, tg, up, r = tframe(0.60)
    U = (tg * 0.62 - Y * 0.72).normalized()
    Vv = perp(-up, U)
    nrm = U.cross(Vv)
    ring = []
    for i in range(33):
        a = 2 * pi * i / 32
        ring.append(C + U * cos(a) * 0.42 + Vv * sin(a) * (0.305 + 0.02 * cos(a)))
    b.tube(ring, [(0.014, 0.055)] * 33, 'chest', lambda t, th, co: mix(RED, RED_D, 0.3 + 0.3 * sin(t * 60) ** 2), up=nrm, n=8,
           e=4, mat=CLOTHM, caps=(False, False))
    pc = C + Vv * 0.325
    plate(b, pc, Vv, -U, 0.13, 0.11, 'chest', runes=RUNE_B, th=0.03, e=3.2)


def build(b):
    build_torso(b)
    build_gear(b)
    build_head(b)
    for s in (1, -1):
        build_arm(b, s)
        build_leg(b, s)
        build_wing(b, s)
    if mode_geometry():
        build_burrow(b)

# ------------------------------------------------------------------ burrowed mode: the earth
MOUND_C, MOUND_R, MOUND_H = V((0.08, 0, 0)), (1.00, 1.20), 0.56
CLODS = ['soil_clod1', 'soil_clod2', 'soil_clod3', 'soil_clod4']   # named to sort after 'pelvis': the exporter orders joints by name, and old joints must keep their index

def heap(b, name, c, rx, ry, h, mats, chunks=13, seed=1, hole=0.45):
    """A rough heap of loose earth on its own bone `name` (head 0.04 under the ground point c): a strongly lumped
    dome of radii rx (along X), ry and height h, and angular chunks of earth piled on it from `hole` (relative
    radius) outward, so the middle stays free for what stands out of the earth. About 70 + 15 per chunk vertices.
    In clips scale the bone (x, height, y)."""
    rng = random.Random(seed)
    c = V(c)
    bone(name, c - V((0, 0, 0.04)), c + V((0, 0, 0.3)), 'root')
    prof = [(0.0, 1.00), (0.20, 0.88), (0.50, 0.62), (0.80, 0.36), (1.0, 0.12)]
    ph = [rng.uniform(0, 6.28) for _ in range(4)]

    def lump(t, th):
        return 1 + (0.13 * sin(3 * th + ph[0]) + 0.10 * sin(5 * th + ph[1] + 4 * t) + 0.07 * sin(8 * th + ph[2])
                    + 0.05 * sin(13 * th + ph[3] + 9 * t)) * (1 - 0.25 * t)
    b.tube([c + V((0, 0, -0.03 + (h + 0.03) * t)) for t, _ in prof], [(ry * r, rx * r) for _, r in prof],
           name, (0.3, 0.2, 0.1), n=14, up=(1, 0, 0), mat=mats[0], mod=lump, capk=0.03)

    def height(r):
        for (t0, r0), (t1, r1) in zip(prof, prof[1:]):
            if r1 <= r <= r0:
                return h * (t0 + (t1 - t0) * (r0 - r) / (r0 - r1))
        return h if r < 0.5 else 0.0
    for i in range(chunks):
        a = 2 * pi * (i + rng.uniform(-0.35, 0.35)) / chunks
        r = rng.uniform(hole, 0.72) if i % 2 else rng.uniform(0.78, 1.02)
        sz = rng.uniform(0.15, 0.25) * (rx + ry) / 2 * (1.0 if i % 2 else 0.72)
        p = c + V((rx * r * cos(a), ry * r * sin(a), height(r) + sz * rng.uniform(0.05, 0.4)))
        ax = V((cos(a + rng.uniform(0.4, 2.2)), sin(a + 1.0), rng.uniform(-0.5, 0.5))).normalized()
        b.blob(p, ax * sz * 1.2, sz, sz * rng.uniform(0.6, 0.85), name, (0.4, 0.3, 0.2), n=5, k=3,
               mat=mats[(i * 2 + i // 3) % 3], e=3.2)

def build_burrow(b):
    """The heap of earth the gargoyle lies in and four clods it throws up, on bones of their own."""
    with extras(b):
        heap(b, 'soil', MOUND_C, MOUND_R[0], MOUND_R[1], MOUND_H, EARTH, seed=4)
        clods(b, CLODS, MOUND_C, 0.95, 0.09, EARTH[:2])

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 24, 24
STRIDE, DUTY = 0.50, 0.60

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=(LEG_POLE.x, LEG_POLE.y * s, LEG_POLE.z),
                 ph=ph, lift=0.15, s=s, droop=24) for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A heavy crouched walk on two legs: the hips roll onto the standing leg, the shoulders counter-turn, the arms
    with their blades swing against the legs, and the half-folded wings, tail and loincloth sway behind the beat."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    yaw = d(5.0) * cos(w)
    fk = {
        'pelvis': (Rz(-yaw) @ Rx(-d(3.0) * sin(w)), (0, 0.035 * sin(w), -0.015 - 0.022 * cos(2 * w - 0.3))),
        'spine': (Rz(yaw * 0.9) @ Rx(d(2.0) * sin(w)) @ Ry(d(2.0) * sin(2 * w + 0.4)),),
        'chest': (Rz(yaw * 0.9) @ Rx(d(2.5) * sin(w)) @ Ry(d(2.0) * sin(2 * w - 0.3)),),
        'neck': (Rz(-0.5 * yaw) @ Ry(-d(2.5) * sin(2 * w - 0.8)),),
        'head': (Rz(-0.3 * yaw) @ Rx(-d(2.0) * sin(w)) @ Ry(d(3.0) * sin(2 * w - 1.5)),),
        'jaw': (Ry(d(4.0) * sin(2 * w - 2.2)),),
        'tail1': (Rz(d(8.0) * sin(w - 0.8)) @ Ry(d(3.0) * sin(2 * w - 1.0)),),
        'tail2': (Rz(d(11.0) * sin(w - 1.7)) @ Ry(d(4.0) * sin(2 * w - 1.9)),),
        'cloth_f': (Ry(d(9.0) * sin(2 * w - 1.2) + d(4.0)) @ Rx(d(6.0) * sin(w - 0.6)),),
        'cloth_b': (Ry(d(7.0) * sin(2 * w - 1.5) + d(5.0)) @ Rx(d(6.0) * sin(w - 1.0)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        sw = s * cos(w)       # +1 when this side's leg is forward: the arm is then back
        fk['uarm' + sfx] = (Ry(d(9.0) * sw) @ Rx(s * d(2.0) * sin(2 * w)),)
        fk['farm' + sfx] = (Ry(d(6.0) * s * cos(w - 0.6) - d(4.0)),)
        fk['hand' + sfx] = (Ry(d(6.0) * s * cos(w - 1.2)),)
        # each wing dips as the body drops on the beat and swings a little with the shoulders
        fk['wing1' + sfx] = (Rx(s * d(4.0) * sin(2 * w - 1.0)) @ Ry(d(3.0) * sin(2 * w - 0.6)) @ Rz(d(3.0) * sin(w - 0.9)),)
        fk['wing2' + sfx] = (Rx(s * d(5.5) * sin(2 * w - 1.9)) @ Rz(d(4.0) * sin(w - 1.7)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY)), {}

FIRE = 9.5     # pose frame at which the clot leaves the maw

def attack(f):
    """Blood Spit: the gargoyle sinks back, rears its head with the jaw clenching and the wings flaring (frames 0-7),
    whips head and chest forward with the maw thrown wide (8-10, the clot leaves at 9.5), then settles to rest by 24.
    The feet stay planted."""
    d = radians

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f - lag)
    fk = {
        'pelvis': (Ry(d(c([(7, -5, 's'), (10, 6, 'i'), (14, 3, 'o')]))),
                   (c([(7, -0.10, 's'), (10, 0.10, 'i'), (14, 0.06, 'o')]), 0, c([(7, -0.05, 's'), (10, -0.02, 'i'), (14, -0.02, 'o')]))),
        'spine': (Ry(d(c([(7, -8, 's'), (10, 9, 'i'), (14, 5, 'o')]))),),
        'chest': (Ry(d(c([(7, -11, 's'), (10, 9, 'i'), (14, 5, 'o')]))),),
        'neck': (Ry(d(c([(7, -16, 's'), (10, 8, 'i'), (14, 4, 'o')]))),),
        'head': (Ry(d(c([(7, -30, 's'), (9.5, 4, 'i'), (11, 10, 'o'), (15, 3, 's')]))),),
        'jaw': (Ry(d(c([(6, -26, 's'), (8, -24, 's'), (9.5, 26, 'i'), (13, 20, 's'), (17, -8, 's')]))),),
        'tail1': (Ry(d(c([(7, 10, 's'), (11, -14, 'i'), (16, 5, 's')]))),),
        'tail2': (Ry(d(c([(8, 14, 's'), (12, -20, 'i'), (17, 7, 's')]))),),
        'cloth_f': (Ry(d(c([(7, -10, 's'), (11, 16, 'i'), (16, -6, 's')]))),),
        'cloth_b': (Ry(d(c([(7, -8, 's'), (11, 18, 'i'), (16, -6, 's')]))),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        # arms drawn back and out in the wind-up, thrown down and forward with the spit
        fk['uarm' + sfx] = (Rx(-s * d(c([(7, 14, 's'), (10, -4, 'i'), (15, 2, 's')])))
                            @ Ry(d(c([(7, 16, 's'), (10, -14, 'i'), (15, -5, 'o')]))),)
        fk['farm' + sfx] = (Ry(d(c([(7, -22, 's'), (10.5, 12, 'i'), (15, 4, 'o')]))),)
        fk['hand' + sfx] = (Ry(d(c([(7, -15, 's'), (11, 14, 'i'), (16, 0, 's')]))),)
        fk['wing1' + sfx] = (Rx(-s * d(c([(7, 16, 's'), (10.5, -7, 'i'), (15, 3, 's'), (19, -1, 's')])))
                             @ Ry(d(c([(7, -10, 's'), (10.5, 10, 'i'), (15, -3, 's')]))),)
        fk['wing2' + sfx] = (Rx(-s * d(c([(7.5, 22, 's'), (11, -10, 'i'), (16, 4, 's'), (20, -1, 's')]))),)
    scales = {'neck': 1 + c([(8, 0.0, 's'), (9.8, 0.35, 'i'), (13, 0.0, 'o')])}    # the neck stretches into the spit
    return fk, planted, scales

# ------------------------------------------------------------------ strike effect
FXC = (1.0, 0.05, 0.03)
_shot = []

def _muzzle():
    """Mouth position and spit direction at the frame the clot leaves (read once from the posed rig)."""
    if not _shot:
        sc = bpy.context.scene
        sc.frame_set(int(FIRE + 1), subframe=(FIRE + 1) % 1)
        arm = bpy.data.objects['blood_spitterRig']
        M = arm.matrix_world @ arm.pose.bones['head'].matrix @ arm.data.bones['head'].matrix_local.inverted()
        m = M @ MAW
        dr = (M.to_3x3() @ HD).normalized()
        dr = V((dr.x, 0, dr.z * 0.5 - 0.06)).normalized()
        _shot.append((m, dr))
    return _shot[0]

def clot(perp_, w, speed=0.45):
    """One blade of the flying clot: a flat streak leaving the maw along the spit direction (several crossed blades
    make the clot round; wide short-lived ones are its head, narrow long-lived ones its trail)."""
    def seg(fr):
        m, dr = _muzzle()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        p = m + dr * (0.04 + speed * max(0.0, fr - (FIRE + 1)))
        p.z -= 0.004 * max(0.0, fr - (FIRE + 1)) ** 2       # the clot is heavy: a slight drop
        return p + (side * perp_[0] + upv * perp_[1]) * w, p
    return seg

def burst(turn0, ln, rad):
    """Splash at the maw: a segment from the mouth sweeps once around the spit axis and leaves a cone."""
    def seg(fr):
        m, dr = _muzzle()
        side = dr.cross(Z).normalized()
        upv = side.cross(dr)
        u = (fr - (FIRE + 0.5)) / 1.8
        if u < 0:
            return m, m + dr * 0.01
        ang = turn0 + 2 * pi * u
        return m, m + dr * ln + (side * cos(ang) + upv * sin(ang)) * rad
    return seg

def trails():
    f0 = FIRE + 1
    out = [dict(seg=burst(0.0, 0.34, 0.26), window=(f0 - 1.5, f0 + 1.3), reach=1.0, sparks=0.05, fade=3.0, spark_size=1.5),
           dict(seg=burst(pi, 0.50, 0.11), window=(f0 - 1.5, f0 + 1.3), reach=1.0, sparks=0, fade=3.0)]
    for i in range(4):
        a = pi / 2 * i
        out.append(dict(seg=clot((cos(a), sin(a)), 0.23), window=(f0 - 2.0, f0 + 7.0), reach=1.0, sparks=0, fade=1.1))
        out.append(dict(seg=clot((cos(a + 0.8), sin(a + 0.8)), 0.06), window=(f0 - 2.0, f0 + 7.0), reach=1.0,
                        sparks=0.10 if i == 0 else 0, fade=4.5, spark_size=1.4))
    return out

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def idle(f):
    """Breathing loop from and to the rest pose: the chest heaves, the head looks to one side and back, the jaw
    works, the wings open a little and fold again, tail and loincloth sway. The feet stay planted."""
    d, w = radians, 2 * pi * f / IDLE_FRAMES
    br = 0.5 - 0.5 * cos(w)
    fk = {
        'pelvis': (Ry(d(0.6) * sin(w)), (0, 0, -0.014 * br)),
        'spine': (Ry(-d(1.5) * br),),
        'chest': (Ry(-d(2.0) * br) @ Rz(d(1.0) * osc(w, 0.4)),),
        'neck': (Rz(d(3.0) * osc(w, 0.9)),),
        'head': (Rz(d(6.0) * osc(w, 1.4)) @ Ry(d(2.0) * osc(2 * w, 0.5)),),
        'jaw': (Ry(-d(7.0) * (0.5 - 0.5 * cos(2 * w))),),
        'tail1': (Rz(d(6.0) * osc(w, 0.8)),),
        'tail2': (Rz(d(9.0) * osc(w, 1.7)) @ Ry(d(3.0) * osc(2 * w, 1.0)),),
        'cloth_f': (Ry(d(3.0) * osc(2 * w, 1.2)),),
        'cloth_b': (Ry(d(3.0) * osc(2 * w, 1.6)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['uarm' + sfx] = (Ry(d(2.5) * osc(w, o)) @ Rx(-s * d(1.5) * br),)
        fk['farm' + sfx] = (Ry(d(3.5) * osc(w, o + 0.7)),)
        fk['hand' + sfx] = (Ry(d(5.0) * osc(2 * w, o + 1.3)),)
        fk['wing1' + sfx] = (Rx(-s * d(5.0) * br),)
        fk['wing2' + sfx] = (Rx(-s * d(7.0) * (0.5 - 0.5 * cos(w - 0.5)) + s * d(7.0) * (0.5 - 0.5 * cos(0.5))),)
    return fk, planted, {}

# ------------------------------------------------------------------ burrowed mode clips
# The game draws opaque ground at z = 0. Burrowed, the gargoyle has sunk straight down by SINK, bowed forward with
# its muzzle in the earth: legs, arms, blades and trunk are below the ground and only the horned top of the head
# and the upper halves of the two wings stand out of the heap, as in the artwork.
ENTER_FRAMES, LEAVE_FRAMES, BIDLE_FRAMES = 36, 30, 48
SINK = 1.38
CLOD_FROM = [MOUND_C + V((0.45 * cos(a), 0.50 * sin(a), 0.15)) for a in (0.9, 2.4, 3.9, 5.5)]

def burrowed(u, lift=0.0, pitch=0.0, yaw=0.0, churn=0.0, w=0.0, flare=0.0, head=(0.0, 0.0)):
    """The pose between the rest pose (u = 0) and the burrowed pose (u = 1). lift raises the body; pitch and yaw
    (degrees) turn it; churn (0..1) makes arms and legs dig with phase w; flare (degrees) opens the wings;
    head = (pitch, yaw) of the head in degrees."""
    d = radians
    fk = {
        'pelvis': (Rz(d(yaw)) @ Ry(d(8.0 * u + pitch)), (0, 0, lift - SINK * u)),
        'spine': (Ry(d(6.0 * u)),),
        'chest': (Ry(d(6.0 * u)),),
        'neck': (Ry(d(8.0 * u)),),
        'head': (Rz(d(head[1])) @ Ry(d(16.0 * u + head[0])),),
        'jaw': (Ry(-d(22.0 * u)),),
        'tail1': (Rz(d(8.0) * churn * sin(w)),),
        'tail2': (Rz(d(12.0) * churn * sin(w - 0.9)),),
        'cloth_f': (Ry(d(6.0) * churn * sin(w)),),
        'cloth_b': (Ry(d(6.0) * churn * sin(w - 0.7)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        dig = churn * sin(w + o)
        fk['uarm' + sfx] = (Rx(s * d(6.0 * u)) @ Ry(d(16.0 * dig)),)
        fk['farm' + sfx] = (Ry(d(-12.0 * u + 14.0 * churn * cos(w + o))),)
        fk['hand' + sfx] = (Ry(d(8.0 * dig)),)
        fk['wing1' + sfx] = (Rx(-s * d(flare)) @ Ry(-d(16.0 * u)),)
        fk['wing2' + sfx] = (Rx(-s * d(1.4 * flare)),)

    def foot(lg):
        ph = w + 2 * pi * lg['ph']
        return V((0, 0, -SINK * u)) + churn * V((0.07 * sin(ph), 0, 0.10 * max(0.0, cos(ph)) * (1 - u))), 0.0
    return fk, foot, {}

def earth(fk, scales, grow, height=None):
    """Keys the heap: grow 0 hides it, 0..1 spreads it from 40 % to its full footprint; height is relative."""
    fk['soil'] = (Matrix.Identity(4), (0, 0, 0))
    if grow <= 0:
        scales['soil'] = HIDE
    else:
        r = 0.4 + 0.6 * min(grow, 1.0) + max(grow - 1.0, 0.0)
        scales['soil'] = (r, max(0.02, grow if height is None else height), r)

def burrowed_enter(f):
    """From the rest pose: the gargoyle crouches with the wings flared, then digs itself in with clawing arms and
    stamping legs, shaking, and sinks while the heap rises around it and clods fly; it ends in the burrowed pose."""
    u = curve([(5, 0, 's'), (29, 1, 's')], f)
    churn = curve([(0, 0, 's'), (6, 1, 's'), (24, 1, 's'), (33, 0, 's')], f)
    brace = curve([(0, 0, 's'), (5, 1, 's'), (13, 0, 's')], f)
    lift = -0.07 * brace + curve([(26, 0, 's'), (30, -0.04, 's'), (ENTER_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 5)
    fk, foot, scales = burrowed(u, lift, pitch=5.0 * brace, yaw=5.0 * churn * sh, churn=churn, w=2 * pi * f / 6,
                                flare=14.0 * brace + 5.0 * churn * (0.5 + 0.5 * sh), head=(-8.0 * brace, -4.0 * churn * sh))
    earth(fk, scales, curve([(4, 0, 's'), (27, 1, 'o')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 7 + 4.0 * i, 9, CLOD_FROM[i], apex=0.7 + 0.15 * (i % 2))
    return fk, foot, scales

def burrowed_idle(f):
    """Loop in the burrowed pose: the buried body heaves slowly, the horned head turns a little and the wings
    open slightly and fold again."""
    w = 2 * pi * f / BIDLE_FRAMES
    fk, foot, scales = burrowed(1.0, lift=0.018 * sin(w), pitch=0.6 * sin(w), flare=5.0 * (0.5 - 0.5 * cos(2 * w)),
                                head=(1.5 * osc(2 * w, 0.7), 5.0 * osc(w, 1.0)))
    earth(fk, scales, 1.0, 1.0 + 0.03 * sin(w))
    for nm in CLODS:
        clod_pose(fk, scales, nm, f, -99, 1, CLOD_FROM[0])
    return fk, foot, scales

def burrowed_leave(f):
    """From the burrowed pose: the heap heaves and bursts, the gargoyle pushes itself up with clawing arms, shakes
    the earth off with spread wings while the soil spreads flat and vanishes, and settles in the rest pose."""
    u = curve([(3, 1, 's'), (18, 0, 's')], f)
    churn = curve([(1, 0, 's'), (5, 1, 's'), (15, 1, 's'), (23, 0, 's')], f)
    shake = curve([(9, 0, 's'), (14, 1, 's'), (20, 1, 's'), (27, 0, 's')], f)
    lift = curve([(0, 0, 's'), (3, 0.06, 's'), (17, 0.07, 's'), (24, -0.02, 's'), (LEAVE_FRAMES, 0, 's')], f)
    sh = sin(2 * pi * f / 4)
    fk, foot, scales = burrowed(u, lift, yaw=5.0 * shake * sh, churn=churn, w=2 * pi * f / 6,
                                flare=16.0 * curve([(6, 0, 's'), (16, 1, 's'), (LEAVE_FRAMES, 0, 's')], f) + 4.0 * shake * sh,
                                head=(-6.0 * shake, -4.0 * shake * sh))
    g = curve([(0, 1, 's'), (3, 1.06, 's'), (16, 1.15, 's')], f)
    earth(fk, scales, g if f < 17 else 0.0, curve([(0, 1, 's'), (3, 1.25, 's'), (16, 0.03, 's')], f))
    for i, nm in enumerate(CLODS):
        clod_pose(fk, scales, nm, f, 2 + 1.5 * i, 9, CLOD_FROM[i], apex=0.85 - 0.15 * (i % 2))
    return fk, foot, scales

UNIT = dict(
    slug='blood_spitter',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/blood_spitter_idle.png',
    describe='a crouching horned gargoyle of dark grey stone with half-folded bat wings, dark iron armour plates with glowing red runes, a glowing red fanged maw, and bone-hilted blades strapped to its forearms',
    paint_style='cracked dark grey stone skin, dark iron armour plates with glowing red runes, dark red leather straps and cloth wraps, bone-coloured horns, claws, teeth and vertebra ornaments, brown-maroon leathery wing membranes, glowing red eyes and mouth.',
    build=build,
    materials=MATS,
    limb_bones=('uarm', 'farm', 'hand', 'thigh', 'shin', 'foot', 'wing'),
    legs=legs,
    frame=((0.055, 0, 1.335), 2.84),   # the bounds before the heap was added, so every picture keeps its framing
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'BurrowedEnter': dict(frames=ENTER_FRAMES, pose=burrowed_enter),
           'BurrowedIdle': dict(frames=BIDLE_FRAMES, pose=burrowed_idle, loop=True),
           'BurrowedLeave': dict(frames=LEAVE_FRAMES, pose=burrowed_leave)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
