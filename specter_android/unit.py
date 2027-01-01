"""Null-Wave Android (Automaton Directorate): a covert-operations android carrying a long null-sniper rifle
across its body in both hands.
Run: ../kit/unit.sh specter_android stills clip=Walk clip=Attack"""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
import unitkit
from unitkit import *
from clipkit import *

BLUE = L(0.21, 0.35, 0.57); BLUE_L = L(0.31, 0.46, 0.67); BLUE_D = L(0.13, 0.21, 0.37)
GREY = L(0.23, 0.24, 0.26); GREY_L = L(0.44, 0.46, 0.48); GREY_D = L(0.11, 0.11, 0.12)
YELLOW = L(0.86, 0.66, 0.16); CYAN = L(0.10, 0.85, 1.0); RED = L(1.0, 0.10, 0.08)
HELM = L(0.56, 0.58, 0.60); GUN = L(0.30, 0.32, 0.35); BROWN = L(0.36, 0.27, 0.19)
ARMOR, METAL, GLOWM, REDM = 0, 1, 2, 3
MATS = [
    dict(name='Armor', rough=0.5, coat=0.15, metallic=0.45),
    dict(name='Metal', rough=0.42, coat=0.05, metallic=0.8),
    dict(name='Glow', color=CYAN, emit=1.5, rough=0.3),
    dict(name='Visor', color=RED, emit=2.0, rough=0.3),
]
X, Y = V((1, 0, 0)), V((0, 1, 0))

# ------------------------------------------------------------------ paint views
# The arms and the rifle are not symmetric, so the kit's mirrored side view would paint the left arm with the
# right arm's picture. This unit is painted from both sides instead: 'side' (from the right) and 'left'.
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    s, f = VIEWS['side'], VIEWS['front']
    VIEWS['side'] = s[:5] + (False, False)
    VIEWS['left'] = (V((-1, 0, 0)), V((0, 0, 1)), -s[2], s[3], s[4], False, False)
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    extra = {n: VIEWS.pop(n) for n in ('left', 'back') if n in VIEWS}
    _write_jobs(unit)
    if not extra:
        return
    VIEWS.update(extra)
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    side, front = jobs['paint_side'], jobs['paint_front']
    jobs['paint_left'] = {'ref': [side['ref'][0].replace('ref_side', 'ref_left'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view from its left, facing left')}
    jobs['paint_back'] = {'ref': [front['ref'][0].replace('ref_front', 'ref_back'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view: the camera is directly behind the subject, which faces away from the viewer. The visor, face and chest plate are NOT visible; we see the back of the helmet, the grey backpack, the backs of the shoulder plates, arms and legs and the heels')}
    json.dump(jobs, open(path, 'w'), indent=1)

unitkit.set_views, unitkit.write_jobs = set_views, write_jobs

# ------------------------------------------------------------------ primitives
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

def P(b, pts, radii, bn, col, bev=0.14, hard=24, e=6, n=16, capk=0.2, **kw):
    """A hard-surface prism along pts with chamfered ends. radii as for tube: (a across, b along up)."""
    pts = [V(p) for p in pts]
    radii = [V((r, r)) if isinstance(r, (int, float)) else V(r) for r in radii]
    if bev:
        v0, v1 = bev * min(radii[0]), bev * min(radii[-1])
        d0, d1 = (pts[1] - pts[0]).normalized(), (pts[-1] - pts[-2]).normalized()
        pts = [pts[0], pts[0] + d0 * v0] + pts[1:-1] + [pts[-1] - d1 * v1, pts[-1]]
        radii = [radii[0] - V((v0, v0)), radii[0]] + radii[1:-1] + [radii[-1], radii[-1] - V((v1, v1))]
    b.tube(pts, radii, bn, col, n=n, e=e, capk=capk, **kw)
    sharpen(b, hard)

def bx(b, c, half, a, bb, bn, col, up=Z, **kw):
    c, half = V(c), V(half)
    P(b, [c - half, c + half], [(a, bb), (a, bb)], bn, col, up=up, **kw)

def cy(b, c, half, r, bn, col, up=None, mat=METAL, **kw):
    c, half = V(c), V(half)
    if up is None:
        up = half.orthogonal()
    P(b, [c - half, c + half], [r, r], bn, col, up=up, e=2, hard=50, bev=0.18, mat=mat, **kw)

def rivet(b, p, nrm, bn, r=0.014, col=GREY_L):
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bn, col, up=nrm, n=6, k=4, mat=METAL)

def glow(b, c, half, a, bb, bn, up=Z, mat=GLOWM):
    bx(b, c, half, a, bb, bn, CYAN if mat == GLOWM else RED, up=up, mat=mat, n=8, e=4)

def slim(b, n0, A, B, k, s=1):
    """Scales the vertices added since n0 toward the axis A-B by k (s=-1: the mirrored right-hand part)."""
    A, B = V((A.x, A.y * s, A.z)), V((B.x, B.y * s, B.z))
    d = (B - A).normalized()
    for v in list(b.bm.verts)[n0:]:
        r = v.co - A
        par = d * r.dot(d)
        v.co = A + par + (r - par) * k

def shrink(b, n0, C, k, s=1, to=None):
    """Scales the vertices added since n0 about C by k and moves C to `to`."""
    C = V((C.x, C.y * s, C.z))
    to = C if to is None else V((to.x, to.y * s, to.z))
    for v in list(b.bm.verts)[n0:]:
        v.co = to + (v.co - C) * k

# ------------------------------------------------------------------ torso
# The torso and head are modelled in the old stocky coordinates and then made slim and lifted onto the long legs.
DZ, UX, UY = 0.29, 0.88, 0.84
def U(p):
    p = V(p)
    return V((p.x * UX, p.y * UY, p.z + DZ))

SHX, SHY, SHZ = 0.04, 0.47, 2.01

def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('pelvis', (0, 0, 1.30), (0, 0, 1.46), 'root')
    bone('waist', (0, 0, 1.46), (0.01, 0, 1.70), 'pelvis')
    bone('chest', (0.01, 0, 1.70), (0.03, 0, 2.14), 'waist')
    bone('head', (0.06, 0, 2.20), (0.08, 0, 2.62), 'chest')
    # pelvis: dark core, blue codpiece, rear plate, belt and hip plates
    bx(b, (0, 0, 1.32), (0, 0.19, 0), 0.15, 0.12, 'pelvis', GREY_D, mat=METAL)
    P(b, [(0.12, 0, 1.47), (0.17, 0, 1.34), (0.10, 0, 1.13)], [(0.16, 0.06), (0.14, 0.08), (0.07, 0.05)], 'pelvis', BLUE, up=X)
    P(b, [(0.195, 0, 1.42), (0.22, 0, 1.33), (0.18, 0, 1.22)], [(0.075, 0.03), (0.07, 0.04), (0.04, 0.03)], 'pelvis', BLUE_L, up=X)
    P(b, [(-0.13, 0, 1.47), (-0.18, 0, 1.34), (-0.12, 0, 1.16)], [(0.17, 0.05), (0.16, 0.07), (0.09, 0.05)], 'pelvis', BLUE_D, up=X)
    bx(b, (0, 0, 1.47), (0, 0.22, 0), 0.16, 0.032, 'pelvis', GREY, mat=METAL)
    for s in (1, -1):
        b.side = s
        P(b, [(0.02, 0.23, 1.47), (0.02, 0.27, 1.36), (0.01, 0.26, 1.24)], [(0.12, 0.03), (0.13, 0.035), (0.09, 0.03)], 'pelvis', BLUE,
          up=(0, 1, 0.2))
        bx(b, (0.14, 0.14, 1.47), (0, 0.03, 0), 0.02, 0.022, 'pelvis', YELLOW)
    b.side = 1
    # waist: ribbed dark column with three hexagonal abdominal plates and two side pistons
    b.tube([(0, 0, 1.44), (0.01, 0, 1.58), (0.02, 0, 1.74)], [(0.18, 0.135), (0.165, 0.12), (0.20, 0.15)], 'waist', GREY_D,
           up=X, k=22, n=16, e=3.2, mat=METAL, mod=lambda t, th: 1 + 0.07 * sin(t * pi * 6) ** 2)
    for z, w, x in ((1.50, 0.085, 0.125), (1.59, 0.10, 0.135), (1.68, 0.115, 0.155)):
        bx(b, (x, 0, z), (0, w, 0), 0.04, 0.038, 'waist', GREY, mat=METAL, e=3.5)
    for s in (1, -1):
        b.side = s
        cy(b, (0.07, 0.16, 1.55), (0.008, 0.0, 0.10), 0.028, 'waist', GREY_L)
        cy(b, (-0.09, 0.13, 1.58), (0.0, 0.0, 0.13), 0.032, 'waist', GREY)
    b.side = 1
    # chest: faceted block, pectoral plate, yellow collar plate, blue belly wedge, lights
    P(b, [(0.03, -0.37, 1.95), (0.05, -0.23, 1.93), (0.06, 0, 1.92), (0.05, 0.23, 1.93), (0.03, 0.37, 1.95)],
      [(0.18, 0.15), (0.24, 0.22), (0.26, 0.235), (0.24, 0.22), (0.18, 0.15)], 'chest', BLUE, e=5, n=20)
    P(b, [(0.25, 0, 2.10), (0.32, 0, 1.97), (0.29, 0, 1.79)], [(0.27, 0.035), (0.29, 0.045), (0.19, 0.04)], 'chest', BLUE_L, up=X)
    P(b, [(0.20, 0, 2.17), (0.29, 0, 2.11), (0.345, 0, 2.03)], [(0.17, 0.03), (0.16, 0.035), (0.09, 0.03)], 'chest', YELLOW, up=(1, 0, 0.8))
    P(b, [(0.30, 0, 1.80), (0.27, 0, 1.71), (0.20, 0, 1.63)], [(0.19, 0.045), (0.14, 0.05), (0.08, 0.04)], 'chest', BLUE, up=X)
    bx(b, (0.36, -0.16, 1.93), (0, 0.035, 0.008), 0.008, 0.014, 'chest', YELLOW)
    for s in (1, -1):
        b.side = s
        glow(b, (0.325, 0.19, 1.79), (0, 0.035, 0.012), 0.010, 0.014, 'chest')
        for p in ((0.355, 0.20, 2.02), (0.345, 0.14, 1.84)):
            rivet(b, p, (1, 0.1, 0.1), 'chest')
        # shoulder axle, collar strap and block beside the neck
        cy(b, (SHX, SHY - 0.08, SHZ), (0, 0.08, 0), 0.13, 'chest', GREY)
        cy(b, (SHX, SHY - 0.02, SHZ), (0, 0.07, 0), 0.085, 'chest', GREY_D)
        P(b, [(0.26, 0.20, 2.14), (0.10, 0.22, 2.20), (-0.12, 0.21, 2.17)], [(0.045, 0.02), (0.05, 0.025), (0.045, 0.02)], 'chest', GREY,
          up=Z, mat=METAL)
        bx(b, (0.03, 0.29, 2.19), (0.13, 0, 0), 0.07, 0.04, 'chest', BLUE_D)
    b.side = 1
    bx(b, (-0.20, 0, 1.93), (0, 0.30, 0), 0.08, 0.20, 'chest', BLUE_D)
    cy(b, (0.05, 0, 2.17), (0.005, 0, 0.07), 0.09, 'chest', GREY_D)
    cy(b, (0.05, 0, 2.20), (0.004, 0, 0.02), 0.115, 'chest', GREY)
    # backpack: tall grey pack with a top vent, side lights and two antenna stubs
    bx(b, (-0.35, 0, 2.00), (0, 0.24, 0), 0.12, 0.27, 'chest', GREY_L, mat=METAL)
    bx(b, (-0.36, 0, 2.31), (0, 0.19, 0), 0.10, 0.07, 'chest', GREY, mat=METAL)
    for i in range(4):
        bx(b, (-0.43 + 0.045 * i, 0, 2.385), (0, 0.13, 0), 0.012, 0.008, 'chest', GREY_D, mat=METAL, n=8, e=4)
    bx(b, (-0.48, 0, 1.98), (0, 0, 0.18), 0.15, 0.02, 'chest', BLUE_D, up=X)
    for s in (1, -1):
        b.side = s
        cy(b, (-0.35, 0.25, 2.03), (0, 0.025, 0), 0.10, 'chest', GREY)
        b.blob((-0.35, 0.283, 2.03), (0.062, 0, 0), 0.062, 0.016, 'chest', CYAN, up=Y, n=12, k=6, mat=GLOWM)
        bx(b, (-0.35, 0.25, 1.82), (0.07, 0, 0), 0.02, 0.045, 'chest', BLUE_D)
        cy(b, (-0.44, 0.17, 2.42), (0, 0, 0.06), 0.022, 'chest', GREY_D)
    b.side = 1

def build_head(b):
    b.side = 1
    h = 'head'
    P(b, [(0.07, 0, 2.19), (0.09, 0, 2.31), (0.09, 0, 2.46), (0.07, 0, 2.56), (0.05, 0, 2.61)],
      [(0.14, 0.16), (0.185, 0.215), (0.19, 0.22), (0.155, 0.18), (0.08, 0.10)], h, HELM, up=X, e=2.8, n=20, bev=0.3, hard=40)
    # blue crest from the nape over the crown to the brow
    P(b, [(-0.12, 0, 2.40), (-0.06, 0, 2.56), (0.07, 0, 2.635), (0.21, 0, 2.58), (0.275, 0, 2.49)],
      [(0.085, 0.02), (0.10, 0.022), (0.105, 0.025), (0.095, 0.022), (0.06, 0.02)], h, BLUE, up=Z, hard=40)
    # brow plates, visor recess with two red eye slits, face mask, chin
    bx(b, (0.275, 0, 2.415), (0, 0.105, 0), 0.03, 0.042, h, GREY_D, mat=METAL)
    for s in (1, -1):
        b.side = s
        P(b, [(0.30, 0.012, 2.445), (0.285, 0.085, 2.475), (0.24, 0.14, 2.47)], [(0.025, 0.02), (0.03, 0.022), (0.025, 0.02)], h, HELM,
          up=(1, 0, 0.6))
        glow(b, (0.305, 0.052, 2.412), (0, 0.032, 0.010), 0.010, 0.015, h, mat=REDM)
        P(b, [(0.26, 0.10, 2.38), (0.25, 0.115, 2.29), (0.20, 0.085, 2.20)], [(0.035, 0.03), (0.04, 0.03), (0.03, 0.025)], h, GREY_L,
          up=(1, 0.6, 0))
        cy(b, (0.09, 0.195, 2.36), (0, 0.022, 0), 0.068, h, GREY)
        cy(b, (0.09, 0.22, 2.36), (0, 0.01, 0), 0.034, h, GREY_L)
        bx(b, (0.092, 0.233, 2.36), (0.022, 0, 0), 0.004, 0.006, h, GREY_D, mat=METAL, n=8, e=4)
    b.side = 1
    P(b, [(0.27, 0, 2.375), (0.325, 0, 2.30), (0.28, 0, 2.21), (0.22, 0, 2.17)], [(0.075, 0.03), (0.06, 0.04), (0.05, 0.04), (0.04, 0.03)],
      h, HELM, up=X)
    b.blob((0.295, -0.085, 2.315), (0, 0.016, 0), 0.016, 0.01, h, CYAN, up=X, n=8, k=5, mat=GLOWM)

# ------------------------------------------------------------------ rifle frame and arm targets
R0 = V((0.24, -0.17, 1.90))                      # a point on the barrel axis above the pistol grip
RD = V((1, 0.42, -0.36)).normalized()            # the barrel axis in the rest pose: forward, across the body, down
RS = RD.cross(Z).normalized()                    # the rifle's right side
RU = RS.cross(RD)                                # the rifle's top
BD = 0.30                                        # extra barrel length
MUZ_T = 1.47 + BD
KR = 1.32                                        # the rifle's cross-section is modelled slim and scaled by this

def rp(t, u=0.0, w=0.0):
    """A point in rifle coordinates: t along the barrel, u up, w to the rifle's right."""
    return R0 + RD * t + RU * u + RS * w

GRIP = rp(-0.03, -0.14 * KR)                          # centre of the right fist
FORE = rp(0.36, -0.085 * KR)                          # underside of the handguard where the left hand holds it
SH_L = U((SHX, SHY, SHZ)); SH_R = V((SH_L.x, -SH_L.y, SH_L.z))
WR_R = GRIP + V((-0.07, -0.085, 0.0))
WR_L = FORE - RS * 0.10 - RU * 0.045 - RD * 0.03
LA1, LA2 = 0.46, 0.48
AK, PK = 0.82, 0.82                              # arm and pauldron slimming
POLE_R, POLE_L = V((-0.7, -1.0, -0.1)), V((-0.2, 1.0, -0.7))
EL_R, _ = ik2(SH_R, WR_R, LA1, LA2, POLE_R)
EL_L, _ = ik2(SH_L, WR_L, LA1, LA2, POLE_L)
print('UNIT arm reach R %.3f L %.3f' % ((WR_R - SH_R).length / (LA1 + LA2), (WR_L - SH_L).length / (LA1 + LA2)), flush=True)
ARMS = {'.R': (SH_R, EL_R, WR_R, POLE_R), '.L': (SH_L, EL_L, WR_L, POLE_L)}

def build_arm(b, s):
    sfx = '.L' if s > 0 else '.R'
    S, E, W, _ = ARMS[sfx]
    pa, ua, fa, ha = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'hand'))
    hc = GRIP if s < 0 else FORE - RU * 0.03
    bone(pa, SH_L, SH_L + V((0, 0.22, 0.18)), 'chest', s)
    bone(ua, S, E, 'chest'); bone(fa, E, W, ua); bone(ha, W, W + (hc - W).normalized() * 0.12, fa)
    # pauldron (mirrored): sloped shell, yellow hazard plate on top, front and rear lips, yellow lower block
    b.side = s
    np0 = len(b.bm.verts)
    up = V((0, 0.36, 1)).normalized()
    out = V((0, 1, -0.36)).normalized()
    pc = V((0.03, 0.565, 2.085))
    P(b, [pc - X * 0.22, pc - X * 0.12 + up * 0.025, pc + X * 0.13 + up * 0.025, pc + X * 0.24 - up * 0.02],
      [(0.14, 0.12), (0.18, 0.16), (0.18, 0.16), (0.15, 0.13)], pa, BLUE, up=up, e=5, n=20)
    bx(b, pc + up * 0.185 - out * 0.02 + X * 0.01, X * 0.13, 0.11, 0.02, pa, YELLOW, up=up)
    bx(b, pc + X * 0.245 - up * 0.02, up * 0.10, 0.12, 0.018, pa, BLUE_L, up=X)
    bx(b, pc - X * 0.225, up * 0.09, 0.11, 0.018, pa, BLUE_D, up=X)
    bx(b, pc + out * 0.18 - up * 0.01, X * 0.17, 0.018, 0.11, pa, BLUE_L, up=up)
    P(b, [pc + out * 0.15 - up * 0.14 - X * 0.14, pc + out * 0.17 - up * 0.22, pc + out * 0.15 - up * 0.15 + X * 0.16],
      [(0.04, 0.06), (0.045, 0.085), (0.04, 0.06)], pa, YELLOW, up=up, e=5)
    for dx in (-0.12, 0.12):
        rivet(b, pc + out * 0.20 + up * 0.06 + X * dx, out, pa)
    shrink(b, np0, pc, PK, s, to=SH_L + V((-0.01, 0.085, 0.065)))
    # the arm itself is built where it is (the two arms hold the rifle differently)
    b.side = 1
    n0 = len(b.bm.verts)
    ud = (E - S).normalized(); fd = (W - E).normalized()
    nrm = ud.cross(fd).normalized()                 # the elbow's axle
    uf = ud.cross(nrm).normalized(); ff = fd.cross(nrm).normalized()
    P(b, [S + ud * 0.04, E - ud * 0.05], [0.075, 0.07], ua, GREY_D, up=uf, e=2.5, mat=METAL, hard=50)
    P(b, [S.lerp(E, 0.36), S.lerp(E, 0.58), S.lerp(E, 0.88)], [(0.10, 0.10), (0.115, 0.115), (0.095, 0.095)], ua, BLUE, up=uf)
    bx(b, S.lerp(E, 0.62) + nrm * s * -0.0 + uf * 0.115, ud * 0.10, 0.065, 0.016, ua, BLUE_L, up=uf)
    cy(b, S.lerp(E, 0.55) - uf * 0.105, ud * 0.14, 0.024, ua, GREY_L)
    slim(b, n0, S, E, AK); n0 = len(b.bm.verts)
    cy(b, E, nrm * 0.115, 0.09, fa, GREY)
    cy(b, E, nrm * 0.13, 0.04, fa, GREY_L)
    shrink(b, n0, E, AK); n0 = len(b.bm.verts)
    # forearm gauntlet with a yellow elbow fin and a yellow cuff
    P(b, [E + fd * 0.07, E.lerp(W, 0.36), E.lerp(W, 0.78), W - fd * 0.03], [(0.08, 0.08), (0.115, 0.12), (0.12, 0.125), (0.095, 0.10)],
      fa, BLUE, up=ff, e=5, n=20)
    out_f = nrm if nrm.y * s > 0 else -nrm           # the side of the forearm that faces away from the body
    bx(b, E.lerp(W, 0.55) + out_f * 0.12, fd * 0.14, 0.07, 0.018, fa, BLUE_L, up=out_f)
    bx(b, E.lerp(W, 0.50) + out_f * 0.14, fd * 0.07, 0.022, 0.006, fa, GREY_D, up=out_f, mat=METAL, n=8, e=4)
    back = -ff if (-ff).dot(-ud) > 0 else ff          # toward the back of the elbow
    P(b, [E + back * 0.07 - fd * 0.06, E + back * 0.115 + fd * 0.05, E + back * 0.10 + fd * 0.17],
      [(0.055, 0.03), (0.065, 0.035), (0.05, 0.02)], fa, YELLOW, up=back)
    P(b, [E.lerp(W, 0.80), E.lerp(W, 0.93)], [(0.125, 0.13), (0.11, 0.115)], fa, YELLOW, up=ff, e=5, n=20)
    slim(b, n0, E, W, AK); n0 = len(b.bm.verts)
    cy(b, W - fd * 0.01, fd * 0.045, 0.058, ha, GREY_D)

def build_hands(b):
    b.side = 1
    # right fist around the pistol grip, index finger forward on the trigger
    h = 'hand.R'
    bx(b, GRIP + RS * 0.012, RU * 0.062, 0.058, 0.05, h, GREY, up=RD, mat=METAL)
    bx(b, GRIP + RS * 0.066, RU * 0.05, 0.012, 0.042, h, BLUE, up=RD)
    for i in range(3):
        bx(b, GRIP + RD * 0.052 + RU * (-0.04 + 0.036 * i) - RS * 0.012, RS * 0.045, 0.015, 0.016, h, GREY_L, up=RD, mat=METAL, n=8, e=4)
    P(b, [GRIP + RS * 0.05 + RU * 0.06 + RD * 0.0, GRIP + RS * 0.045 + RU * 0.075 + RD * 0.09], [(0.015, 0.016)] * 2, h, GREY_L, up=RU,
      mat=METAL, n=8, e=4)
    P(b, [GRIP - RS * 0.055 + RU * 0.05 - RD * 0.03, GRIP - RS * 0.05 + RU * 0.07 + RD * 0.06], [(0.016, 0.018)] * 2, h, GREY_L, up=RU,
      mat=METAL, n=8, e=4)
    # left hand cradles the handguard from below: palm, fingers up the far side, thumb up the near side
    h = 'hand.L'
    pc = FORE - RU * 0.028
    bx(b, pc, RD * 0.07, 0.062, 0.026, h, GREY, up=RU, mat=METAL)
    bx(b, pc - RU * 0.03, RD * 0.055, 0.045, 0.010, h, BLUE, up=RU)
    for i in range(4):
        o = RD * (-0.054 + 0.036 * i)
        P(b, [pc + RS * 0.04 - RU * 0.01 + o, pc + RS * 0.074 + RU * 0.02 + o, pc + RS * 0.068 + RU * 0.085 + o],
          [(0.016, 0.015)] * 3, h, GREY_L, up=RD, mat=METAL, n=8, e=4, hard=40)
    P(b, [pc - RS * 0.04 - RU * 0.01 + RD * 0.03, pc - RS * 0.072 + RU * 0.03 + RD * 0.05, pc - RS * 0.064 + RU * 0.085 + RD * 0.07],
      [(0.018, 0.017)] * 3, h, GREY_L, up=RD, mat=METAL, n=8, e=4, hard=40)

def build_rifle(b):
    """Null-Sniper Rifle: skeleton stock, blue receiver with glowing strips, scope, vented handguard, a long
    barrel with a glowing rail and a pronged muzzle brake. The barrel is its own bone and recoils."""
    b.side = 1
    r, br = 'rifle', 'barrel'
    bone(r, R0, rp(0.78), 'hand.R')
    bone(br, rp(0.78), rp(MUZ_T), r)
    # mark for the game: where the shot leaves the muzzle brake and its direction
    bone('fx_muzzle', rp(MUZ_T), rp(MUZ_T) + RD * 0.1, br)

    def box(t, u, ht, w, h, col, bn=r, mat=METAL, ws=0.0, **kw):
        bx(b, rp(t, u, ws), RD * ht, w, h, bn, col, up=RU, mat=mat, **kw)
    # stock: butt pad, top strut with a blue cheek rest, lower strut
    box(-0.585, -0.055, 0.022, 0.036, 0.115, GREY_D)
    box(-0.36, 0.0, 0.215, 0.028, 0.03, GUN)
    box(-0.36, 0.038, 0.11, 0.034, 0.014, BLUE, mat=ARMOR)
    P(b, [rp(-0.57, -0.135), rp(-0.36, -0.115), rp(-0.15, -0.065)], [(0.022, 0.025)] * 3, r, GUN, up=RU, mat=METAL)
    box(-0.445, -0.06, 0.02, 0.02, 0.05, GUN)
    # receiver, grip, magazine, trigger guard, top rail
    P(b, [rp(-0.16, -0.012), rp(-0.08, -0.012), rp(0.30, -0.012)], [(0.04, 0.055), (0.05, 0.075), (0.05, 0.072)], r, BLUE, up=RU)
    box(0.08, -0.062, 0.20, 0.042, 0.022, GUN)
    P(b, [rp(0.0, -0.07), rp(-0.03, -0.14), rp(-0.06, -0.215)], [(0.026, 0.04), (0.028, 0.042), (0.026, 0.036)], r, BROWN, up=RD, mat=METAL)
    P(b, [rp(0.17, -0.07), rp(0.185, -0.20)], [(0.028, 0.05), (0.026, 0.045)], r, GUN, up=RD, mat=METAL)
    P(b, [rp(0.02, -0.085), rp(0.06, -0.125), rp(0.115, -0.085)], [(0.012, 0.008)] * 3, r, GREY_D, up=RU, mat=METAL, n=8, e=4)
    box(0.10, 0.072, 0.23, 0.024, 0.012, GREY_D)
    for i in range(7):
        box(-0.08 + 0.06 * i, 0.088, 0.012, 0.027, 0.006, GREY, n=8, e=4)
    for sg in (1, -1):
        glow(b, rp(0.10, 0.0, 0.052 * sg), RD * 0.10, 0.005, 0.012, r, up=RU)
        glow(b, rp(0.235, -0.03, 0.052 * sg), RD * 0.03, 0.005, 0.012, r, up=RU)
        box(-0.07, 0.01, 0.03, 0.006, 0.02, GREY_L, ws=0.052 * sg, n=8, e=4)
    cy(b, rp(-0.02, 0.03, 0.065), RS * 0.018, 0.016, r, GREY_L)                       # bolt handle
    # scope: mounts, tube, eyepiece, objective bell with a glowing lens, turrets
    for t in (0.02, 0.25):
        box(t, 0.115, 0.022, 0.022, 0.03, GREY_D)
    cy(b, rp(0.14, 0.168), RD * 0.24, 0.036, r, GUN, up=RU)
    cy(b, rp(-0.13, 0.168), RD * 0.05, 0.047, r, GREY_D, up=RU)
    cy(b, rp(0.40, 0.168), RD * 0.07, 0.056, r, GUN, up=RU)
    cy(b, rp(0.475, 0.168), RD * 0.012, 0.06, r, GREY_D, up=RU)
    b.blob(rp(0.488, 0.168), RS * 0.046, 0.046, 0.012, r, CYAN, up=RD, n=12, k=6, mat=GLOWM)
    cy(b, rp(0.13, 0.215), RU * 0.022, 0.026, r, GREY_L)
    cy(b, rp(0.13, 0.168, 0.05), RS * 0.02, 0.024, r, GREY_L)
    # handguard with vents and a lower rail
    P(b, [rp(0.30, -0.015), rp(0.50, -0.018), rp(0.78, -0.012)], [(0.046, 0.066), (0.044, 0.06), (0.036, 0.046)], r, BLUE_D, up=RU)
    box(0.54, 0.047, 0.22, 0.022, 0.012, GREY_D)
    box(0.52, -0.078, 0.19, 0.03, 0.014, GUN)
    for i in range(4):
        for sg in (1, -1):
            box(0.50 + 0.065 * i, -0.005, 0.02, 0.005, 0.02, GREY_D, ws=0.044 * sg, n=8, e=4)
    for sg in (1, -1):
        glow(b, rp(0.38, 0.018, 0.047 * sg), RD * 0.06, 0.004, 0.009, r, up=RU)
    # barrel: tube, upper shroud, glowing rail on both sides, collar, muzzle brake with two prongs
    cy(b, rp(1.10 + BD / 2), RD * (0.34 + BD / 2), 0.026, br, GREY, up=RU)
    box(1.03 + BD / 2, 0.036, 0.25 + BD / 2, 0.018, 0.014, GUN, bn=br)
    box(1.03 + BD / 2, -0.034, 0.22 + BD / 2, 0.014, 0.010, GREY_D, bn=br)
    for sg in (1, -1):
        glow(b, rp(1.02 + BD / 2, 0.004, 0.027 * sg), RD * (0.22 + BD / 2), 0.005, 0.011, br, up=RU)
    cy(b, rp(0.80), RD * 0.03, 0.04, br, GREY_D, up=RU)
    cy(b, rp(1.27 + BD), RD * 0.02, 0.036, br, GREY_D, up=RU)
    box(1.36 + BD, 0.0, 0.055, 0.036, 0.046, GUN, bn=br)
    for sg in (1, -1):
        box(1.35 + BD, 0.0, 0.012, 0.006, 0.026, GREY_D, bn=br, ws=0.036 * sg, n=8, e=4)
        box(1.44 + BD, 0.032 * sg, 0.035, 0.03, 0.012, GREY, bn=br)
    cy(b, rp(1.42 + BD), RD * 0.01, 0.018, br, GREY_D, up=RU)

# ------------------------------------------------------------------ legs
HIP, ANK = V((0.0, 0.19, 1.31 + DZ)), V((-0.05, 0.32, 0.17))
L1, L2 = 0.74, 0.74
LK = 0.84                                        # leg slimming
POLE = V((1, 0, 0.15))
KNEE, _ = ik2(HIP, ANK, L1, L2, POLE)
TOE = ANK + V((0.32, 0, -0.11))

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = 'thigh' + sfx, 'shin' + sfx, 'foot' + sfx
    bone(th, HIP, KNEE, 'pelvis', s); bone(sh, KNEE, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td = (KNEE - HIP).normalized(); tf = td.cross(Y).normalized()
    sd = (ANK - KNEE).normalized(); sf = sd.cross(Y).normalized()
    # hip joint
    n0 = len(b.bm.verts)
    cy(b, HIP, (0, 0.11, 0), 0.115, th, GREY_D)
    cy(b, HIP + Y * 0.115, (0, 0.02, 0), 0.075, th, GREY)
    shrink(b, n0, HIP, LK, s); n0 = len(b.bm.verts)
    # thigh: dark actuator, grey front plate, blue outer plate, rear cover
    P(b, [HIP + td * 0.03, HIP.lerp(KNEE, 0.40), HIP.lerp(KNEE, 0.80), KNEE - td * 0.04],
      [(0.12, 0.13), (0.145, 0.16), (0.13, 0.145), (0.10, 0.11)], th, GREY, up=tf, e=4.5, n=20, mat=METAL)
    P(b, [HIP.lerp(KNEE, 0.12) + tf * 0.145, HIP.lerp(KNEE, 0.45) + tf * 0.17, HIP.lerp(KNEE, 0.82) + tf * 0.145],
      [(0.11, 0.022), (0.125, 0.028), (0.10, 0.022)], th, GREY_L, up=tf, mat=METAL)
    P(b, [HIP.lerp(KNEE, 0.10) + Y * 0.14, HIP.lerp(KNEE, 0.45) + Y * 0.165, HIP.lerp(KNEE, 0.80) + Y * 0.14],
      [(0.022, 0.12), (0.026, 0.14), (0.022, 0.11)], th, BLUE, up=tf)
    bx(b, HIP.lerp(KNEE, 0.50) - tf * 0.16, td * 0.15, 0.09, 0.02, th, BLUE_D, up=tf)
    for t in (0.2, 0.7):
        rivet(b, HIP.lerp(KNEE, t) + tf * 0.19 + Y * 0.07, tf, th)
    if s < 0:   # ammunition pouch on the right thigh
        bx(b, HIP.lerp(KNEE, 0.42) + Y * 0.205 + tf * 0.02, td * 0.085, 0.03, 0.06, th, BROWN, up=tf, e=4)
        bx(b, HIP.lerp(KNEE, 0.33) + Y * 0.225 + tf * 0.02, td * 0.03, 0.02, 0.065, th, L(0.44, 0.34, 0.24), up=tf, e=4)
    # knee: axle and a big yellow hazard pad
    slim(b, n0, HIP, KNEE, LK, s); n0 = len(b.bm.verts)
    cy(b, KNEE, (0, 0.15, 0), 0.095, sh, GREY)
    cy(b, KNEE, (0, 0.165, 0), 0.04, sh, GREY_L)
    shrink(b, n0, KNEE, LK, s)
    P(b, [KNEE + sf * 0.085 - sd * 0.13, KNEE + sf * 0.125 - sd * 0.01, KNEE + sf * 0.12 + sd * 0.14],
      [(0.09, 0.04), (0.115, 0.06), (0.09, 0.045)], sh, YELLOW, up=sf)
    # shin: blue greave flaring toward the ankle, lighter front plate, calf piston
    n0 = len(b.bm.verts)
    P(b, [KNEE + sd * 0.06, KNEE.lerp(ANK, 0.40), KNEE.lerp(ANK, 0.78), ANK - sd * 0.04],
      [(0.10, 0.10), (0.135, 0.15), (0.14, 0.16), (0.11, 0.12)], sh, BLUE, up=sf, e=5, n=20)
    P(b, [KNEE.lerp(ANK, 0.30) + sf * 0.14, KNEE.lerp(ANK, 0.60) + sf * 0.165, KNEE.lerp(ANK, 0.88) + sf * 0.15],
      [(0.09, 0.022), (0.11, 0.026), (0.10, 0.022)], sh, BLUE_L, up=sf)
    bx(b, KNEE.lerp(ANK, 0.58) + Y * 0.145, sd * 0.13, 0.08, 0.018, sh, BLUE_L, up=Y)
    bx(b, KNEE.lerp(ANK, 0.58) - Y * 0.14, sd * 0.13, 0.08, 0.016, sh, BLUE_D, up=Y)
    cy(b, KNEE.lerp(ANK, 0.45) - sf * 0.15, sd * 0.15, 0.032, sh, GREY_L)
    cy(b, KNEE.lerp(ANK, 0.76) - sf * 0.15, sd * 0.08, 0.045, sh, GREY)
    slim(b, n0, KNEE, ANK, LK, s)
    # ankle with a yellow cuff, foot: sole, instep cover, toe cap, heel
    cy(b, ANK, (0, 0.13, 0), 0.075, ft, GREY)
    a = ANK
    P(b, [(a.x - 0.05, a.y, 0.215), (a.x + 0.10, a.y, 0.20), (a.x + 0.19, a.y, 0.15)], [(0.12, 0.05), (0.125, 0.05), (0.115, 0.035)],
      ft, YELLOW, up=(0.35, 0, 1))
    bx(b, (a.x + 0.07, a.y, 0.065), (0.17, 0, 0), 0.115, 0.065, ft, GREY, mat=METAL)
    P(b, [(a.x + 0.19, a.y, 0.115), (a.x + 0.30, a.y, 0.10), (a.x + 0.40, a.y, 0.055)], [(0.11, 0.05), (0.115, 0.05), (0.10, 0.04)],
      ft, GREY_L, mat=METAL)
    P(b, [(a.x - 0.08, a.y, 0.08), (a.x - 0.19, a.y, 0.06)], [(0.085, 0.075), (0.07, 0.055)], ft, GREY_D, mat=METAL)

def build(b):
    build_torso(b)
    nh = len(b.bm.verts)
    build_head(b)
    for v in b.bm.verts:
        v.co = U(v.co)
    shrink(b, nh, U((0.07, 0, 2.19)), 1.13)          # the helmet stays a full head: about 6.5 heads tall
    for n in ('pelvis', 'waist', 'chest', 'head'):
        h, t, par = BONES[n]
        BONES[n] = (U(h), U(t), par)
    for s in (-1, 1):
        build_arm(b, s)
    build_hands(b)
    n0 = len(b.bm.verts)
    build_rifle(b)
    for v in list(b.bm.verts)[n0:]:
        r = v.co - R0
        v.co = R0 + RD * r.dot(RD) + (RU * r.dot(RU) + RS * r.dot(RS)) * KR
    for s in (1, -1):
        build_leg(b, s)

# ------------------------------------------------------------------ posing helpers
def T4(v): return Matrix.Translation(V(v))
def R3(m): return m.to_3x3().to_4x4()

def body(fk, chain=('root', 'pelvis', 'waist', 'chest')):
    """World-space deformation of the last bone of the chain under fk (the same arithmetic as the kit's Rig.solve)."""
    M = Matrix.Identity(4)
    for n in chain:
        if n in fk:
            R, T = (tuple(fk[n]) + ((0, 0, 0),))[:2]
            h = M @ BONES[n][0]
            M = T4(V(T) + h) @ R @ T4(-h) @ M
    return M

def hold(fk, G):
    """Adds the arm rotations that keep both hands on the rifle when the rifle is moved by the rigid world
    transform G (relative to its rest pose) and the chest by fk. The rifle follows the right hand."""
    Mc = body(fk)
    Rc = R3(Mc)
    for sfx, (S, E, W, pole) in ARMS.items():
        S1, Wt = Mc @ S, G @ W
        E1, W1 = ik2(S1, Wt, LA1, LA2, Rc @ pole)
        if (W1 - Wt).length > 2e-3:
            print('WARN arm%s out of reach by %.3f' % (sfx, (W1 - Wt).length), flush=True)
        n0, n1 = (E - S).cross(W - E), (E1 - S1).cross(W1 - E1)
        Ru = (frame3(E1 - S1, n1) @ frame3(E - S, n0).transposed()).to_4x4()
        Rf = (frame3(W1 - E1, n1) @ frame3(W - E, n0).transposed()).to_4x4()
        fk['uarm' + sfx] = (Ru @ Rc.inverted(),)
        fk['farm' + sfx] = (Rf @ Ru.inverted(),)
        fk['hand' + sfx] = (R3(G) @ Rf.inverted(),)
        q = (Ru @ Rc.inverted()).to_quaternion()
        fk['pauld' + sfx] = (Quaternion().slerp(q, 0.3).to_matrix().to_4x4(),)
    return fk

from mathutils import Quaternion

def rifle_to(p0, d, a, roll=0.0):
    """The rigid transform that takes the rifle a of the way from rest to: grip-axis point at p0, barrel along d."""
    d = V(d).normalized()
    F0 = Matrix((RD, RU.cross(RD), RU)).transposed()
    F1 = frame3(d, Z) @ Matrix.Rotation(roll, 3, 'X')
    q = Quaternion().slerp((F1 @ F0.transposed()).to_quaternion(), a)
    return T4(R0.lerp(V(p0), a)) @ q.to_matrix().to_4x4() @ T4(-R0)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 28, 24
STRIDE, DUTY = 0.68, 0.62

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.17, s=s, droop=24)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """A confident long stride with a slight forward lean, the head level, the rifle held still across the body."""
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    d = radians
    c = cos(w)                 # +1 when the left foot is farthest forward
    fk = {
        'pelvis': (Rz(d(-4.0) * c) @ Rx(d(1.5) * sin(w - 0.3)) @ Ry(d(4)),
                   (0.03, 0.02 * sin(w - 0.3), -0.02 + 0.018 * cos(2 * (w - 0.6 * pi)))),
        'waist': (Rz(d(2.5) * c) @ Ry(d(4)),),
        'chest': (Rz(d(2.5) * c) @ Ry(d(4) + d(1.0) * sin(2 * w)),),
        'head': (Rz(d(3.0) * sin(w - 0.8)) @ Ry(d(-10) + d(1.0) * sin(2 * w + 0.5)),),
    }
    Mc = body(fk)
    p = Mc @ R0
    G = T4(p) @ Rz(d(1.0) * sin(w)) @ Ry(d(0.8) * sin(2 * w + 0.8)) @ T4(-p) @ Mc     # the muzzle weaves a little
    hold(fk, G)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.015)), {}

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Standing guard, from and to the rest pose, the rifle low in both hands all the way: the weight shifts onto one
    leg and over to the other with a dip of the hips, the trunk turns with it so that the long rifle sweeps slowly
    to one side and then the other, its muzzle sinking at each end of the sweep; the head looks ahead of the turn.
    One small gesture: the head tilts as it checks the scope side (frames 26-40). The feet stay planted."""
    d = radians
    w = 2 * pi * f / IDLE_FRAMES
    sw, br = sin(w), 0.5 - 0.5 * cos(2 * w)
    lag = ss(0, 12, f) * (1 - ss(IDLE_FRAMES - 12, IDLE_FRAMES, f))     # the lags build up and run out: exact rest pose at both ends
    tilt = curve([(0, 0, 's'), (26, 0, 's'), (31, 1, 's'), (35, 1, 's'), (40, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
    fk = {
        'pelvis': (Rz(d(5) * sw) @ Rx(d(4) * sw), (0, 0.085 * sw, -0.06 * br)),
        'waist': (Rz(d(5) * sin(w - 0.3 * lag)) @ Rx(-d(4) * sw) @ Ry(-d(2) * br),),
        'chest': (Rz(d(7) * sin(w - 0.6 * lag)) @ Ry(-d(3.5) * br),),
        'head': (Rz(d(16) * sin(w + 0.5 * lag)) @ Rx(d(9) * tilt) @ Ry(d(3) * br),),
    }
    Mc = body(fk)
    p = Mc @ R0
    G = T4(p) @ Rz(d(7) * sin(w - 1.0 * lag)) @ Ry(d(7) * br) @ T4(-p) @ Mc
    hold(fk, G)
    fk['barrel'] = (Ry(0.0),)
    return fk, planted, {}

FIRE = 10                                          # pose frame of the shot
AIM_P, AIM_D = V((0.40, -0.30, 2.37)), V((1, 0, 0))   # the shouldered rifle: level, pointing forward
AIM_ROLL = 0.0

def attack(f):
    """Null-Sniper Rifle: shoulders the rifle (0-7), holds still (7-10), fires at 10 with a heavy recoil,
    recovers (to 16) and lowers the rifle back to the rest pose (16-24). The feet stay planted."""
    d = radians
    a = curve([(0, 0, 's'), (7, 1, 's'), (16, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    k = curve([(FIRE, 0, 's'), (FIRE + 1, 1, 'o'), (FIRE + 6, 0, 's')], f)
    fk = {
        'pelvis': (Rz(d(-12) * a) @ Ry(d(2) * a - d(2) * k), (-0.04 * a - 0.05 * k, 0, -0.05 * a)),
        'waist': (Rz(d(-10) * a) @ Ry(d(3) * a - d(4) * k),),
        'chest': (Rz(d(-12) * a) @ Ry(d(3) * a - d(5) * k),),
    }
    yaw = d(34) * a
    fk['head'] = (Rz(yaw) @ Rx(d(10) * a) @ Ry(d(4) * a + d(5) * k), (0.0, -0.03 * a, 0.0))
    G = rifle_to(AIM_P, AIM_D, a, AIM_ROLL)
    butt = G @ rp(-0.6, -0.05)
    G = T4(V((-0.15 * k, 0, 0.02 * k))) @ T4(butt) @ Ry(d(-9) * k) @ T4(-butt) @ G
    hold(fk, G)
    kb = curve([(FIRE, 0, 's'), (FIRE + 1, 1, 'o'), (FIRE + 4, 0, 's')], f)
    fk['barrel'] = (Ry(0.0), tuple(R3(G) @ RD * (-0.10 * kb)))
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
FXC = (0.12, 0.85, 1.0)
G_AIM = rifle_to(AIM_P, AIM_D, 1.0, AIM_ROLL)
MUZ = G_AIM @ rp(MUZ_T + 0.03)
F0 = FIRE + 1                                       # the scene frame of the shot

def bolt(perp, speed=3.2, w=0.06):
    """Half of a thin flat streak (two crossed streaks make the bolt) leaving the muzzle along the barrel. The
    window opens early with the streak still at the muzzle, because the kit dims the first samples of a trail."""
    def seg(fr):
        p = MUZ + X * (0.04 + speed * max(0.0, fr - F0))
        return p + (Y * perp[0] + Z * perp[1]) * w, p
    return seg

def flash(turn0, ln, rad, dur=1.5):
    """Muzzle flash: a segment from the muzzle sweeps once around the barrel axis and leaves a cone."""
    def seg(fr):
        u = (fr - (F0 - 0.5)) / dur
        if u < 0:
            return MUZ, MUZ + X * 0.01
        ang = turn0 + 2 * pi * u
        return MUZ, MUZ + X * ln + (Y * cos(ang) + Z * sin(ang)) * rad
    return seg

def trails():
    out = []
    for turn0, ln, rad, sp in ((0.0, 0.40, 0.24, 0.16), (2 * pi / 3, 0.40, 0.24, 0), (4 * pi / 3, 0.40, 0.24, 0.3), (pi, 0.75, 0.09, 0)):
        out.append(dict(seg=flash(turn0, ln, rad), window=(F0 - 2.0, F0 + 1.0), reach=1.0, sparks=sp, fade=2.4))
    for perp in ((1, 0), (-1, 0), (0, 1), (0, -1)):
        out.append(dict(seg=bolt(perp), window=(F0 - 1.5, F0 + 3.0), reach=1.0, sparks=0, fade=4.0))
    return out

UNIT = dict(
    slug='specter_android',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/specter_android_idle.png',
    describe='a tall slim blue and grey two-legged sniper android with yellow hazard-striped shoulder and knee plates, a red visor, a backpack and a very long scoped rifle held in both hands',
    paint_style='worn blue armour plates with chipped edges, yellow and black hazard stripes, dark grey gunmetal joints and under-suit, red glowing visor, cyan glowing strips on the rifle.',
    materials=MATS,
    build=build,
    frame=((0.30, 0, 1.50), 2.45),   # the figure; the long rifle would otherwise shrink it in every picture
    limb_bones=('pauld', 'uarm', 'farm', 'hand', 'rifle', 'barrel', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=FXC, trails=trails()),
)
run(UNIT, __file__)
