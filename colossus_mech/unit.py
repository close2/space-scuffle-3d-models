"""Titan AA-Walker (automaton_directorate, slug colossus_mech): a colossal upright two-legged dreadnought with a
boxy torso, a small head in a chest cowl, a long cannon as each forearm and two missile pods over the shoulders.
Run: ../kit/unit.sh colossus_mech stills clip=Walk clip=Attack"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit as K, json

# ------------------------------------------------------------------ paint views: the two arms differ, so each side has its own view
_set_views, _write_jobs = K.set_views, K.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    sd = VIEWS['side']
    VIEWS['side'] = sd[:5] + (False, False)
    VIEWS['left'] = (V((-1, 0, 0)), sd[1], -sd[2], sd[3], sd[4], False, False)
    f = VIEWS['front']      # a sixth view, the back: no other view sees the backpack and the rear faces of the limbs
    VIEWS['back'] = (V((0, -1, 0)), f[1], 0.0, f[3], f[4], False, False)

def write_jobs(unit):
    left = VIEWS.pop('left', None)
    back = VIEWS.pop('back', None)
    _write_jobs(unit)
    if left is None:
        return
    VIEWS['left'] = left
    VIEWS['back'] = back
    p = os.path.join(K.OUT, 'flow', 'jobs_paint.json')
    if not os.path.exists(p):
        return
    jobs = json.load(open(p))
    side = jobs['paint_side']
    jobs['paint_left'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_left.png'), side['ref'][1]],
                          'prompt': side['prompt'].replace('an exact side view', 'an exact side view of its left side, the front of the machine pointing to the left')}
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(K.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', BACK_VIEW)}
    json.dump(jobs, open(p, 'w'), indent=1)

BACK_VIEW = ('an exact rear view: the camera is directly behind the machine, which faces away from the viewer. The head, its cyan lenses and the chest are NOT visible; we see the closed grey back plates of the two missile pods (no missile tubes on this side), '
             'the navy blue backpack with a grey vent panel with three cyan slits on each side, the backs of the ochre shoulder pauldrons with their hazard stripes, '
             'the backs of the arms and cannons, the dark hip joints, and the backs of the ochre and navy legs with their black pistons and hoses and of the dark feet')

K.set_views, K.write_jobs = set_views, write_jobs

def cyan_bloom(path):
    """The kit's bloom at reduced strength, limited to cyan pixels: the stock one also blooms the lit yellow armour."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    cy = (a[..., 2:3] > a[..., 0:1] * 1.25) & (a[..., 1:2] > a[..., 0:1] * 1.1)
    bright = a * np.clip((a.max(2, keepdims=True) - 0.82) / 0.18, 0, 1) * cy
    im = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(im.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.35), (16, 0.4), (40, 0.3)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

K.bloom = cyan_bloom

# ------------------------------------------------------------------ colours and materials
STEEL = L(0.47, 0.47, 0.46); STEEL_L = L(0.62, 0.62, 0.60); STEEL_D = L(0.29, 0.29, 0.30)
GUN = L(0.19, 0.19, 0.21); GUN_L = L(0.32, 0.32, 0.34); BLACK = L(0.06, 0.06, 0.07)
NAVY = L(0.23, 0.34, 0.54); NAVY_L = L(0.34, 0.46, 0.66); NAVY_D = L(0.15, 0.22, 0.36)
YEL = L(0.87, 0.64, 0.17); YEL_L = L(0.95, 0.76, 0.30); YEL_D = L(0.63, 0.43, 0.10)
RUST = L(0.42, 0.30, 0.20)
CYAN = L(0.35, 0.95, 1.0)
PLATE, DARK, GLOWM = 0, 1, 2
MATS = [
    dict(name='Plate', rough=0.5, coat=0.1, metallic=0.4),
    dict(name='Gunmetal', rough=0.38, coat=0.1, metallic=0.85),
    dict(name='Glow', color=CYAN, emit=1.8, rough=0.3),
    dict(name='Tube', color=L(0.17, 0.17, 0.19), rough=0.38, coat=0.0, metallic=0.85),      # high impact mode geometry (unpainted)
    dict(name='TubeLight', color=L(0.34, 0.34, 0.36), rough=0.42, coat=0.0, metallic=0.8),
]
TUBE, TUBEL = 3, 4

def hazard(freq=7.0, a=YEL, c=BLACK, ax=(1, 0, 1)):
    """Diagonal warning stripes in world space (the paint-over sharpens them)."""
    return lambda t, th, co: a if ((co.x * ax[0] + abs(co.y) * ax[1] + co.z * ax[2]) * freq) % 1.0 < 0.55 else c

def edge(c, r=None, e0=0.78):
    """Plate colour with a worn border across the plate and at its ends."""
    r = mix(c, STEEL_L, 0.5) if r is None else r
    return lambda t, th, co: mix(c, r, max(ss(e0, 0.98, abs(cos(th))), ss(0.44, 0.5, abs(t - 0.5))))

def box(b, p0, p1, a, c, bone, color, up, e=6, n=16, mat=PLATE, k=2, bev=0.22, bend=0.0, caps=(True, True)):
    """A rounded-edge slab from p0 to p1: half size a across, c along `up`, flat bevelled ends."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(min(a, c) * bev, ln * 0.3)
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    rad = [(a - bl, c - bl * min(1, c / a))] + [(a, c)] * k + [(a - bl, c - bl * min(1, c / a))]
    b.tube([p0.lerp(p1, t) for t in ts], rad, bone, color, n=n, up=up, e=e, mat=mat, capk=0.03, bend=bend, caps=caps)

def cyl(b, p0, p1, r, bone, color, up, n=14, mat=DARK, rings=0, k=2, bev=0.15):
    """A cylinder with flat ends and optional raised rings."""
    mod = (lambda t, th: 1 + 0.07 * ss(0.55, 0.9, sin(t * pi * rings) ** 2)) if rings else None
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(r * bev, ln * 0.3)
    k = max(k, rings * 6 + 1) if rings else k
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    b.tube([p0.lerp(p1, t) for t in ts], [r - bl] + [r] * k + [r - bl], bone, color, n=n, up=up, mat=mat, capk=0.03, mod=mod)

def rivet(b, p, nrm, bone, r=0.026, color=STEEL_L):
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    b.blob(V(p), ax * r, r, r * 0.7, bone, color, up=nrm, n=6, k=4, mat=PLATE)

def lamp(b, p, nrm, r, bone, rim=1.5):
    """A cyan lens in a dark round housing."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 1.2, V(p) + nrm * r * 0.25, r * rim, bone, lambda t, th, co: mix(GUN, GUN_L, t), ax, n=12)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.5, bone, CYAN, up=nrm, n=12, k=6, mat=GLOWM)

def glowbar(b, p0, p1, w, bone, up):
    box(b, p0, p1, w, 0.012, bone, CYAN, up, mat=GLOWM, n=8)

def joint(t, th, co):
    return mix(GUN, GUN_L, abs(2 * t - 1))

# ------------------------------------------------------------------ torso, head, missile pods
def build_torso(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    ubone('pelvis', (0, 0, 1.52), (0, 0, 1.76), 'root')
    ubone('torso', (0, 0, 1.78), (0, 0, 2.9), 'pelvis')
    ubone('head', (0.40, 0, 2.50), (0.66, 0, 2.48), 'torso')
    # pelvis: dark hip block, waist rings, yellow codpiece with a navy tip, tail plate
    box(b, (0, -0.38, 1.52), (0, 0.38, 1.52), 0.25, 0.19, 'pelvis', GUN_L, Z, mat=DARK)
    cyl(b, (0, 0, 1.62), (0, 0, 1.88), 0.31, 'pelvis', lambda t, th, co: mix(GUN, GUN_L, sin(t * pi * 3) ** 2), (1, 0, 0), rings=3, n=18)
    box(b, (0.27, 0, 1.64), (0.33, 0, 1.22), 0.21, 0.09, 'pelvis', edge(YEL, YEL_D), (1, 0, 0.15), k=3)
    box(b, (0.37, 0, 1.36), (0.39, 0, 1.12), 0.13, 0.06, 'pelvis', edge(NAVY), (1, 0, 0.15))
    box(b, (0.25, 0, 1.70), (0.27, 0, 1.58), 0.27, 0.11, 'pelvis', edge(YEL_D, YEL), (1, 0, 0.1))
    box(b, (-0.30, 0, 1.66), (-0.36, 0, 1.28), 0.22, 0.08, 'pelvis', edge(NAVY_D, NAVY), (-1, 0, 0.15), k=3)
    for s in (1, -1):
        b.side = s
        cyl(b, (0, 0.30, 1.52), (0, 0.54, 1.52), 0.17, 'pelvis', GUN, (1, 0, 0))
        rivet(b, (0.365, 0.14, 1.56), (1, 0, 0.1), 'pelvis'); rivet(b, (0.40, 0.14, 1.30), (1, 0, 0.1), 'pelvis')
    b.side = 1
    # core block (dark, mostly hidden) and back engine block
    box(b, (0, -0.40, 2.36), (0, 0.40, 2.36), 0.44, 0.50, 'torso', edge(STEEL_D), Z, mat=DARK)
    box(b, (-0.52, -0.34, 2.38), (-0.52, 0.34, 2.38), 0.14, 0.40, 'torso', edge(NAVY_D, NAVY), Z, k=3)
    # lower chest: a yellow plate narrowing to the belly, grey chin block under it
    b.tube([(0.50, 0, 2.30), (0.56, 0, 2.20), (0.56, 0, 2.02), (0.46, 0, 1.88), (0.42, 0, 1.86)],
           [(0.36, 0.16), (0.37, 0.17), (0.31, 0.17), (0.24, 0.14), (0.20, 0.10)], 'torso', edge(YEL, YEL_D, 0.85), up=(1, 0, 0), e=5, n=20, capk=0.05)
    box(b, (0.42, 0, 1.92), (0.44, 0, 1.80), 0.20, 0.12, 'torso', edge(STEEL_D), (1, 0, 0), mat=DARK)
    for y in (-0.26, 0.26):
        rivet(b, (0.735, y, 2.20), (1, 0, 0), 'torso'); rivet(b, (0.725, y * 0.8, 2.02), (1, 0, -0.2), 'torso')
    # cowl: an eight-sided yellow frame with a dark recess for the head
    CW = lambda x, z=2.52: V((x, 0, z))
    b.tube([CW(0.10), CW(0.40), CW(0.62, 2.51), CW(0.66, 2.505), CW(0.664, 2.505)],
           [(0.44, 0.41), (0.44, 0.41), (0.42, 0.39), (0.385, 0.36), (0.325, 0.30)],
           'torso', edge(YEL, YEL_D, 0.9), up=Z, e=3.6, n=24, capk=0.02, caps=(True, False))
    b.tube([CW(0.664, 2.505), CW(0.60, 2.505), CW(0.36, 2.505)], [(0.325, 0.30), (0.315, 0.29), (0.30, 0.28)],
           'torso', lambda t, th, co: mix(GUN_L, BLACK, ss(0.0, 0.6, t)), up=Z, e=3.6, n=24, capk=0.02, caps=(False, True), mat=DARK)
    for ang in (45, 135, 225, 315):
        a = radians(ang)
        rivet(b, CW(0.665, 2.505) + V((0, 0.385 * cos(a), 0.36 * sin(a))), (1, -0.3, 0), 'torso')
    # collar on the roof with a cyan strip, and the brow between the pods
    box(b, (0.02, 0, 2.90), (0.42, 0, 2.90), 0.24, 0.09, 'torso', edge(YEL, YEL_D), Z, k=3)
    box(b, (0.06, 0, 3.00), (0.34, 0, 2.99), 0.15, 0.05, 'torso', edge(STEEL), Z)
    glowbar(b, (0.432, -0.10, 2.91), (0.432, 0.10, 2.91), 0.03, 'torso', (1, 0, 0))
    box(b, (-0.40, 0, 2.86), (0.0, 0, 2.86), 0.34, 0.06, 'torso', edge(STEEL_D), Z, mat=DARK)
    # head: a small yellow helmet with a dark face block and a cluster of cyan lenses
    b.tube([(0.36, 0, 2.52), (0.44, 0, 2.53), (0.58, 0, 2.52), (0.66, 0, 2.50), (0.70, 0, 2.48)],
           [(0.14, 0.15), (0.165, 0.175), (0.165, 0.17), (0.14, 0.135), (0.09, 0.08)], 'head', edge(YEL, YEL_D, 0.85), up=Z, e=3.6, n=16, capk=0.2)
    box(b, (0.46, 0, 2.70), (0.62, 0, 2.68), 0.06, 0.03, 'head', edge(NAVY), Z, n=10)
    box(b, (0.62, 0, 2.43), (0.76, 0, 2.41), 0.11, 0.08, 'head', GUN_L, Z, mat=DARK, e=4, n=12)
    lamp(b, (0.775, 0.0, 2.445), (1, 0, -0.1), 0.045, 'head', rim=1.35)
    lamp(b, (0.765, -0.08, 2.395), (1, -0.15, -0.1), 0.03, 'head', rim=1.35)
    lamp(b, (0.765, 0.08, 2.395), (1, 0.15, -0.1), 0.03, 'head', rim=1.35)
    lamp(b, (0.69, 0.15, 2.57), (0.8, 0.6, 0), 0.028, 'head')
    lamp(b, (0.69, -0.15, 2.57), (0.8, -0.6, 0), 0.028, 'head')
    box(b, (0.66, 0, 2.33), (0.74, 0, 2.325), 0.07, 0.035, 'head', STEEL_D, Z, mat=DARK, n=10)
    for s in (1, -1):
        b.side = s
        # navy flank block with a hazard plate over a vent on its front
        box(b, (-0.36, 0.56, 2.42), (0.50, 0.56, 2.42), 0.19, 0.42, 'torso', edge(NAVY, NAVY_L), Z, k=3)
        box(b, (0.53, 0.57, 2.46), (0.53, 0.57, 2.78), 0.14, 0.025, 'torso', hazard(5.5, ax=(0, 1, 1)), (1, 0, 0), k=12, n=20)
        box(b, (0.515, 0.57, 2.62), (0.535, 0.57, 2.62), 0.17, 0.19, 'torso', edge(STEEL), Z)
        for y in (0.44, 0.70):
            for z in (2.47, 2.77):
                rivet(b, (0.545, y, z), (1, 0, 0), 'torso')
        box(b, (0.50, 0.57, 2.22), (0.55, 0.57, 2.22), 0.12, 0.15, 'torso', edge(GUN_L, STEEL), Z, mat=DARK)
        for i in range(4):
            box(b, (0.555, 0.49, 2.13 + 0.06 * i), (0.555, 0.65, 2.13 + 0.06 * i), 0.02, 0.016, 'torso', BLACK, (1, 0, 0.5), mat=DARK, n=8)
        # flank side plate, back plate, lower skirt
        box(b, (-0.26, 0.755, 2.50), (0.34, 0.755, 2.50), 0.025, 0.26, 'torso', edge(NAVY_D, NAVY), Z, k=3)
        box(b, (-0.40, 0.50, 2.05), (0.36, 0.50, 2.03), 0.17, 0.10, 'torso', edge(NAVY_D, NAVY), Z, k=3)
        box(b, (-0.62, 0.50, 2.50), (-0.52, 0.50, 2.50), 0.17, 0.30, 'torso', edge(STEEL_D), Z, mat=DARK)
        for i in range(3):
            glowbar(b, (-0.635, 0.40, 2.42 + 0.08 * i), (-0.635, 0.60, 2.42 + 0.08 * i), 0.018, 'torso', (-1, 0, 0))
        cyl(b, (-0.50, 0.24, 2.70), (-0.58, 0.24, 3.02), 0.075, 'torso', lambda t, th, co: mix(GUN_L, GUN, t), (1, 0, 0), rings=2, n=10)
        # belly lamp with a hose
        lamp(b, (0.60, 0.30, 1.93), (1, 0.35, -0.25), 0.045, 'torso')
        b.tube([(0.55, 0.30, 1.90), (0.50, 0.36, 1.80), (0.38, 0.36, 1.74), (0.28, 0.30, 1.78)], [0.03] * 4, 'torso', GUN, n=8, k=9, mat=DARK)
        # shoulder axle
        cyl(b, (-0.08, 0.72, 2.54), (-0.08, 0.96, 2.54), 0.22, 'torso', GUN, (1, 0, 0), rings=2, n=16)
    b.side = 1

PODC = V((-0.25, 0.68, 3.52))      # centre of the left pod
PS = 1.35                          # pod size against the first model

def build_pod(b, s):
    b.side = s
    pd = 'pod.L' if s > 0 else 'pod.R'
    ubone(pd, (-0.30, 0.68, 3.24), (0.16, 0.68, 3.38), 'torso', s)
    # post on the roof with a stepped foot, pivot drum, the pod
    box(b, (-0.30, 0.66, 2.84), (-0.30, 0.66, 2.94), 0.20, 0.20, 'torso', edge(STEEL_D, STEEL), (1, 0, 0), mat=DARK)
    box(b, (-0.30, 0.67, 2.90), (-0.30, 0.68, 3.24), 0.15, 0.17, 'torso', edge(GUN_L, STEEL_D), (1, 0, 0), mat=DARK)
    cyl(b, (-0.30, 0.42, 3.24), (-0.30, 0.94, 3.24), 0.11, pd, joint, (1, 0, 0), n=12, rings=1)
    AX = V((0.97, 0, 0.10)).normalized(); UP = V((-0.10, 0, 0.97)).normalized()
    P = lambda f, u=0.0, y=0.0: PODC + AX * f * 1.08 + (UP * u + V((0, y, 0))) * PS
    R = lambda *r: tuple(x * PS for x in r)
    def pcol(t, th, co):
        return mix(edge(mix(STEEL, STEEL_D, 0.6), STEEL, 0.85)(t, th, co), STEEL_D, ss(0.30, 0.28, t) * ss(0.20, 0.22, t))
    b.tube([P(-0.42), P(-0.38), P(-0.20), P(0.30), P(0.36), P(0.365)],
           [R(0.25, 0.17), R(0.29, 0.21), R(0.31, 0.225), R(0.31, 0.225), R(0.29, 0.205), R(0.27, 0.185)], pd, pcol, up=UP, e=5.5, n=20, capk=0.02, caps=(True, False))
    b.tube([P(0.365), P(0.33)], [R(0.27, 0.185), R(0.265, 0.18)], pd, GUN, up=UP, e=5.5, n=20, capk=0.02, caps=(False, True), mat=DARK)
    b.tube([P(0.20), P(0.215), P(0.275), P(0.29)], [R(0.31, 0.225), R(0.335, 0.25), R(0.335, 0.25), R(0.31, 0.225)], pd, edge(STEEL_D, STEEL, 0.85),
           up=UP, e=5.5, n=20, capk=0.02, mat=DARK)                                                   # raised front collar
    box(b, P(-0.30, 0.235), P(0.10, 0.235), 0.16 * PS, 0.03 * PS, pd, edge(STEEL_D), UP, mat=DARK)
    box(b, P(-0.10, 0, 0.31), P(0.10, 0, 0.31), 0.12 * PS, 0.03 * PS, pd, edge(STEEL_D), (0, 1, 0), mat=DARK)
    box(b, P(-0.10, 0, -0.31), P(0.10, 0, -0.31), 0.12 * PS, 0.03 * PS, pd, edge(STEEL_D), (0, -1, 0), mat=DARK)
    box(b, P(-0.30, 0, 0.315), P(-0.20, 0, 0.315), 0.10 * PS, 0.02 * PS, pd, edge(YEL_D, YEL), (0, 1, 0))
    for f in (-0.30, 0.14):
        for y in (-0.22, 0.22):
            rivet(b, P(f, 0.235, y), UP, pd, r=0.03)
    # eight missile tubes: 3, 2, 3
    for row, ys in ((0.10, (-0.17, 0.0, 0.17)), (0.0, (-0.085, 0.085)), (-0.10, (-0.17, 0.0, 0.17))):
        for y in ys:
            b.tube([P(0.32, row, y), P(0.385, row, y), P(0.39, row, y), P(0.34, row, y)], R(0.047, 0.047, 0.036, 0.034), pd,
                   lambda t, th, co: GUN_L if t < 0.6 else BLACK, up=UP, n=8, mat=DARK, capk=0.02)

# ------------------------------------------------------------------ arms and cannons
SH, EL = V((-0.06, 1.22, 2.48)), V((0.02, 1.36, 1.64))
DOWN = {1: 24.0, -1: 62.0}                # degrees each cannon points below the horizon at rest (left raised, right hanging)
GDS = {s: V((cos(radians(a)), 0, -sin(radians(a)))) for s, a in DOWN.items()}   # gun axis at rest, per side
MUZ = 1.95                                # muzzle distance from the elbow along GD

def build_arm(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    pa, ua, fa, ba = ('%s%s' % (n, sfx) for n in ('pauld', 'uarm', 'farm', 'barrel'))
    GD = GDS[s]
    GU = V((-GD.z, 0, GD.x))                  # gun "up"
    ubone(pa, (-0.08, 0.92, 2.58), (-0.08, 1.55, 2.60), 'torso', s)
    ubone(ua, SH, EL, 'torso', s)
    ubone(fa, EL, EL + GD * 0.6, ua, s)
    ubone(ba, EL + GD * 0.6, EL + GD * MUZ, fa, s)
    # pauldron: a big boxy yellow shell with hazard stripes on top, navy rim and lower trim, a screw head outside
    PC = V((-0.08, 0, 2.62))
    def pcol(t, th, co):
        if co.z > PC.z + 0.10 and 0.30 < t < 0.62:
            return hazard(5.0, ax=(1, 1, 0))(t, th, co)
        return mix(mix(YEL_D, YEL, ss(-1.0, -0.3, sin(th))), YEL_L, 0.4 * ss(0.5, 1.0, sin(th)))
    b.tube([PC + V((0, y, dz)) for y, dz in ((0.92, 0.0), (0.96, 0.0), (1.20, 0.0), (1.40, -0.02), (1.52, -0.07), (1.585, -0.13))],
           [(0.34, 0.28), (0.39, 0.33), (0.40, 0.34), (0.38, 0.32), (0.31, 0.25), (0.21, 0.15)], pa, pcol,
           up=Z, e=4.6, n=28, k=16, capk=0.2, mat=PLATE)
    for y0, y1, g, c in ((0.925, 1.02, 1.04, NAVY), (1.24, 1.30, 1.03, NAVY)):          # navy hoops
        b.tube([PC + V((0, y0, 0)), PC + V((0, y1, -0.002))], [(0.40 * g, 0.34 * g)] * 2, pa, edge(c, NAVY_L, 0.9), up=Z, e=4.6, n=28, capk=0.02)
    box(b, PC + V((-0.37, 1.22, -0.32)), PC + V((0.37, 1.22, -0.32)), 0.33, 0.06, pa, edge(NAVY, NAVY_L), Z, k=3)          # lower trim
    box(b, PC + V((-0.30, 1.48, -0.26)), PC + V((0.30, 1.48, -0.26)), 0.10, 0.12, pa, edge(NAVY, NAVY_L), Z, k=3)
    cyl(b, PC + V((0, 1.52, -0.20)), PC + V((0, 1.63, -0.22)), 0.10, pa, lambda t, th, co: STEEL if abs(sin(th)) > 0.2 else GUN, (1, 0, 0), n=12, mat=PLATE)
    for x in (-0.29, 0.29):
        rivet(b, PC + V((x * 1.02, 1.36, 0.28)), (0, 0.2, 1), pa, r=0.03)
        rivet(b, PC + V((x * 1.40, 1.10, -0.20)), (x, 0, 0), pa, r=0.03)
    # upper arm (yellow), elbow
    cyl(b, SH + V((0, 0, 0.10)), SH.lerp(EL, 0.30), 0.18, ua, GUN, (1, 0, 0), rings=2)
    box(b, SH.lerp(EL, 0.26), SH.lerp(EL, 0.84), 0.20, 0.21, ua, edge(YEL, YEL_D), (1, 0, 0), k=3)
    box(b, SH.lerp(EL, 0.34) + V((0.215, 0, 0)), SH.lerp(EL, 0.76) + V((0.215, 0, 0)), 0.13, 0.02, ua, edge(YEL_D, YEL), (1, 0, 0))
    cyl(b, EL + V((0, -0.27, 0)), EL + V((0, 0.27, 0)), 0.20, ua, joint, (1, 0, 0), n=16)
    cyl(b, EL + V((0, 0.27, 0)), EL + V((0, 0.31, 0)), 0.11, ua, STEEL, (1, 0, 0), n=10, mat=PLATE)
    # cannon housing: navy block with grey side armour, magazine box under it, cyan power cell at the back
    G = lambda f, u=0.0, y=0.0: EL + GD * f + GU * u + V((0, y, 0))
    box(b, G(-0.34), G(0.62), 0.19, 0.22, fa, edge(NAVY, NAVY_L), GU, k=4)
    box(b, G(-0.24, 0.22), G(0.50, 0.22), 0.13, 0.05, fa, edge(NAVY_D, NAVY), GU, k=3)                     # top cover
    box(b, G(-0.20, -0.26), G(0.30, -0.26), 0.15, 0.09, fa, edge(STEEL_D), GU, k=3, mat=DARK)              # magazine
    for sy in (1, -1):
        box(b, G(-0.26, 0.0, 0.235 * sy), G(0.20, 0.0, 0.205 * sy), 0.04, 0.17, fa, edge(STEEL_D, STEEL), GU, k=3)
        box(b, G(0.30, 0.02, 0.205 * sy), G(0.54, 0.02, 0.205 * sy), 0.03, 0.13, fa, edge(YEL_D, YEL), GU)
        for f in (-0.20, 0.14):
            rivet(b, G(f, 0.11, 0.25 * sy), (0, sy, 0), fa); rivet(b, G(f, -0.11, 0.25 * sy), (0, sy, 0), fa)
    for f in (-0.28, 0.50):
        box(b, G(f, 0.0), G(f + 0.09, 0.0), 0.215, 0.245, fa, edge(GUN_L, STEEL), GU, mat=DARK)                # clamps
    glowbar(b, G(0.10, 0.275, -0.07), G(0.10, 0.275, 0.07), 0.035, fa, GU)
    glowbar(b, G(0.36, 0.275, -0.05), G(0.36, 0.275, 0.05), 0.025, fa, GU)
    cyl(b, G(-0.46), G(-0.32), 0.15, fa, lambda t, th, co: mix(GUN, GUN_L, t), GU, n=14)
    b.blob(G(-0.47), GD * 0.07, 0.125, 0.125, fa, CYAN, up=GU, n=12, k=6, mat=GLOWM)
    # barrel: sleeve on the housing, long sliding barrel with cooling rings, a heavy slotted muzzle, bore
    cyl(b, G(0.60), G(0.80), 0.175, fa, GUN_L, GU, n=16)
    bc = lambda t, th, co: mix(GUN, GUN_L, ss(-0.2, 1.0, sin(th)) * 0.8)
    b.tube([G(0.50), G(0.56), G(MUZ - 0.34), G(MUZ - 0.32), G(MUZ - 0.02), G(MUZ), G(MUZ + 0.004)],
           [0.10, 0.115, 0.115, 0.16, 0.16, 0.145, 0.095], ba, bc, up=GU, n=18, caps=(True, False), mat=DARK)
    b.tube([G(MUZ + 0.004), G(MUZ - 0.30)], [0.095, 0.085], ba, BLACK, up=GU, n=18, caps=(False, True), mat=DARK)
    for f in (0.86, 0.95, 1.04, 1.13, 1.22):
        cyl(b, G(f), G(f + 0.045), 0.145, ba, STEEL_D, GU, n=16)
    for a in (40, 140, 220, 320):                                                                       # muzzle slots
        d = GU * sin(radians(a)) + V((0, cos(radians(a)), 0))
        box(b, G(MUZ - 0.24) + d * 0.155, G(MUZ - 0.08) + d * 0.155, 0.03, 0.012, ba, BLACK, d, mat=DARK, n=8)
    # under-barrel tube with a clamp to the barrel
    cyl(b, G(0.30, -0.21), G(MUZ - 0.40, -0.21), 0.05, ba, GUN_L, GU, n=10)
    b.tube([G(MUZ - 0.40, -0.21), G(MUZ - 0.50, -0.21)], [0.033, 0.033], ba, BLACK, up=GU, n=10, mat=DARK)
    box(b, G(1.40, -0.27), G(1.40, -0.06), 0.05, 0.035, ba, STEEL_D, GD, n=8)

# ------------------------------------------------------------------ legs
DZ = 0.88                          # the upper body (modelled around a hip height of 1.52) is lifted by this
HIP, ANK = V((0.0, 0.60, 1.52 + DZ)), V((-0.06, 0.88, 0.40))
L1, L2 = 1.12, 1.12
POLE = V((1, 0, 0.12))
TOE = V((0.66, 0.88, 0.10))
FS = 1.35                          # foot size against the first model

def build_leg(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    th, sh, ft = ('%s%s' % (n, sfx) for n in ('thigh', 'shin', 'foot'))
    K, _ = ik2(HIP, ANK, L1, L2, POLE)
    bone(th, HIP, K, 'pelvis', s); bone(sh, K, ANK, th, s); bone(ft, ANK, TOE, sh, s)
    td, sd = (K - HIP).normalized(), (ANK - K).normalized()
    tf, sf = V((0, 1, 0)).cross(td) * -1, V((0, 1, 0)).cross(sd) * -1     # "front" of each segment
    tf.normalize(); sf.normalize()
    if tf.x < 0: tf = -tf
    if sf.x < 0: sf = -sf
    Y = V((0, 1, 0))
    # hip: a big dark drum with a screw cap, set into a dark socket ring
    cyl(b, HIP + Y * -0.12, HIP + Y * 0.27, 0.28, th, joint, (1, 0, 0), n=18, rings=1)
    cyl(b, HIP + Y * 0.27, HIP + Y * 0.32, 0.15, th, STEEL, (1, 0, 0), n=10, mat=PLATE)
    box(b, HIP + Y * 0.325 + V((-0.11, 0, 0)), HIP + Y * 0.325 + V((0.11, 0, 0)), 0.012, 0.03, th, BLACK, Z, mat=DARK, n=8)
    # thigh: dark strut inside a yellow armour shell, a stepped collar, a raised hazard plate on the front
    box(b, HIP + td * 0.05, K - td * 0.05, 0.17, 0.19, th, GUN_L, tf, mat=DARK)
    b.tube([HIP + td * 0.22 + tf * 0.07, HIP + td * 0.29 + tf * 0.09, K - td * 0.26 + tf * 0.09, K - td * 0.19 + tf * 0.08],
           [(0.23, 0.23), (0.285, 0.265), (0.275, 0.25), (0.22, 0.20)], th, edge(YEL, YEL_D, 0.85), up=tf, e=5.5, n=18, capk=0.05)
    b.tube([HIP + td * 0.27 + tf * 0.09, HIP + td * 0.30 + tf * 0.09, HIP + td * 0.40 + tf * 0.09, HIP + td * 0.43 + tf * 0.09],
           [(0.285, 0.265), (0.31, 0.29), (0.31, 0.29), (0.285, 0.265)], th, edge(YEL_D, YEL, 0.85), up=tf, e=5.5, n=18, capk=0.02)
    box(b, HIP + td * 0.47 + tf * 0.355, K - td * 0.33 + tf * 0.34, 0.215, 0.03, th, hazard(5.0), tf, k=10)
    box(b, HIP + td * 0.44 + tf * 0.36, HIP + td * 0.49 + tf * 0.36, 0.245, 0.04, th, edge(STEEL), tf)
    box(b, K - td * 0.34 + tf * 0.345, K - td * 0.29 + tf * 0.345, 0.245, 0.04, th, edge(STEEL), tf)
    for p in (HIP + td * 0.465, K - td * 0.315):
        for y in (-0.17, 0.17):
            rivet(b, p + tf * 0.395 + Y * y, tf, th)
    box(b, HIP + td * 0.50 + Y * 0.285, K - td * 0.40 + Y * 0.285, 0.13, 0.035, th, edge(NAVY, NAVY_L), (0, 1, 0), k=3)
    box(b, HIP + td * 0.36 - tf * 0.18, K - td * 0.36 - tf * 0.16, 0.19, 0.03, th, edge(STEEL_D, STEEL), tf * -1, k=3, mat=DARK)
    # knee: a double drum and a big navy knee guard on the shin
    cyl(b, K + Y * -0.26, K + Y * 0.28, 0.21, sh, joint, (1, 0, 0), n=16, rings=1)
    cyl(b, K + Y * 0.28, K + Y * 0.33, 0.11, sh, STEEL, (1, 0, 0), n=10, mat=PLATE)
    cyl(b, K - td * 0.20 - tf * 0.10 + Y * -0.22, K - td * 0.20 - tf * 0.10 + Y * 0.22, 0.13, th, joint, (1, 0, 0), n=12)
    b.tube([K + sf * 0.19 - sd * 0.24, K + sf * 0.29 - sd * 0.12, K + sf * 0.33 + sd * 0.20, K + sf * 0.27 + sd * 0.31],
           [(0.22, 0.08), (0.285, 0.105), (0.285, 0.105), (0.22, 0.07)], sh, edge(NAVY, NAVY_L, 0.85), up=sf, e=5, n=16, bend=-0.14, capk=0.1)
    for y in (-0.19, 0.19):
        rivet(b, K + sf * 0.43 + sd * 0.04 + Y * y, sf, sh)
    # shin: dark strut, yellow greave widening to the ankle with a stepped cuff, navy calf plate
    box(b, K + sd * 0.05, ANK - sd * 0.02, 0.16, 0.17, sh, GUN_L, sf, mat=DARK)
    b.tube([K + sd * 0.34 + sf * 0.03, K + sd * 0.42 + sf * 0.05, ANK - sd * 0.20 + sf * 0.05, ANK - sd * 0.12 + sf * 0.04],
           [(0.22, 0.21), (0.25, 0.245), (0.30, 0.30), (0.27, 0.265)], sh, edge(YEL, YEL_D, 0.85), up=sf, e=5.5, n=18, capk=0.05)
    b.tube([ANK - sd * 0.40 + sf * 0.05, ANK - sd * 0.37 + sf * 0.05, ANK - sd * 0.22 + sf * 0.05, ANK - sd * 0.19 + sf * 0.05],
           [(0.29, 0.29), (0.325, 0.325), (0.335, 0.335), (0.30, 0.30)], sh, edge(YEL_D, YEL, 0.85), up=sf, e=5.5, n=18, capk=0.02)
    box(b, K + sd * 0.46 - sf * 0.21, ANK - sd * 0.42 - sf * 0.24, 0.16, 0.045, sh, edge(NAVY_D, NAVY), sf * -1, k=3)
    for y in (-0.19, 0.19):
        rivet(b, ANK - sd * 0.30 + sf * 0.395 + Y * y, sf, sh)
    # pistons: hip to thigh, thigh to calf, calf to heel (blended between the two bones they join)
    def piston(p0, p1, b0, b1, r):
        w = lambda t, co: [(b0, 1 - t), (b1, t)]
        b.tube([p0, p0.lerp(p1, 0.55), p0.lerp(p1, 0.56), p1], [r, r, r * 0.55, r * 0.55], w,
               lambda t, a, co: GUN if t < 0.555 else STEEL_L, up=(0, 1, 0), n=8, mat=DARK, capk=0.3)
    piston(V((-0.26, 0.48, 1.62 + DZ)), HIP.lerp(K, 0.5) - tf * 0.22, 'pelvis', th, 0.055)
    piston(HIP.lerp(K, 0.45) - tf * 0.23, K.lerp(ANK, 0.45) - sf * 0.25, th, sh, 0.055)
    piston(K.lerp(ANK, 0.6) - sf * 0.27, ANK + V((-0.42, 0, -0.14)), sh, ft, 0.045)
    # foot: ankle drums, a yellow instep plate, dark sole with two heavy toes and a heel block
    A = ANK
    F = lambda x, y, z: A + V((x, y, z)) * FS
    cyl(b, A + Y * -0.26, A + Y * 0.26, 0.17, ft, joint, (1, 0, 0), rings=1)
    cyl(b, A + Y * 0.26, A + Y * 0.30, 0.09, ft, STEEL, (1, 0, 0), n=10, mat=PLATE)
    box(b, F(-0.24, 0, -0.16), F(0.26, 0, -0.17), 0.27 * FS, 0.11 * FS, ft, edge(GUN_L, STEEL_D), Z, mat=DARK)
    box(b, F(0.04, 0, -0.01), F(0.36, 0, -0.11), 0.21 * FS, 0.05 * FS, ft, edge(YEL_D, YEL), (0.3, 0, 1), k=3)
    box(b, F(0.10, 0, 0.035), F(0.30, 0, -0.03), 0.13 * FS, 0.03 * FS, ft, edge(RUST, YEL_D), (0.3, 0, 1))
    for y in (-0.15, 0.15):
        p0, p1 = F(0.20, y, -0.15), F(0.58, y * 1.25, -0.20)
        b.tube([p0, p0.lerp(p1, 0.5) + Z * 0.04, p1], [(0.125 * FS, 0.12 * FS), (0.125 * FS, 0.105 * FS), (0.11 * FS, 0.08 * FS)], ft,
               edge(GUN_L, STEEL_D, 0.85), up=Z, e=5.5, n=12, capk=0.2, mat=DARK)
        rivet(b, p0.lerp(p1, 0.55) + Z * 0.135 * FS, Z, ft, r=0.032)
    b.tube([F(-0.18, 0, -0.12), F(-0.42, 0, -0.20)], [(0.17 * FS, 0.12 * FS), (0.14 * FS, 0.08 * FS)], ft, edge(GUN_L, STEEL_D, 0.85),
           up=Z, e=5.5, n=12, capk=0.2, mat=DARK)
    for y in (-0.29, 0.29):
        box(b, F(-0.10, y, -0.19), F(0.12, y, -0.20), 0.05 * FS, 0.08 * FS, ft, edge(GUN_L, STEEL_D), Z, n=8, mat=DARK)

MODE = mode_geometry()      # False in stills and paint runs: no gun tubes, and no HighImpact effect that follows them

def ubone(name, head, tail, parent, s=1):
    bone(name, V(head) + Z * DZ, V(tail) + Z * DZ, parent, s)

def build(b):
    raw, lift = b.vert, [DZ]
    b.vert = lambda co, color, bn, t: raw(co + Z * lift[0], color, bn, t)
    build_torso(b)
    for s in (1, -1):
        build_pod(b, s)
        build_arm(b, s)
    lift[0] = 0.0
    for s in (1, -1):
        build_leg(b, s)
    if MODE:
        lift[0] = DZ
        build_tubes(b)
        lift[0] = 0.0

# ------------------------------------------------------------------ high impact mode: a heavy gun out of each pod
# Mode geometry (artwork colossus_mech-high_impact.png): a long barrel that telescopes out of the front of each
# missile pod. The bones hang on the root, so that they sort after every old bone, and follow the pod in the clips.
TAX = V((0.97, 0, 0.10)).normalized()      # pod axis at rest
TLEN = 2.20                                # barrel length from the pod centre

def build_tubes(b):
    with extras(b):
        for s, sfx in ((1, '.L'), (-1, '.R')):
            b.side = s
            n = 'tube' + sfx
            ubone(n, PODC, PODC + TAX * TLEN, 'root', s)
            P = lambda f: PODC + TAX * f
            ring = lambda f0, f1, r, mat, k=10: b.tube([P(f0), P(f1)], [r, r], n, (0.2, 0.2, 0.2), n=k, up=(0, 1, 0), mat=mat, capk=0.03)
            ring(0.30, 0.90, 0.18, TUBEL)                     # recoil sleeve at the pod's mouth
            ring(0.84, 1.06, 0.14, TUBE)
            ring(0.10, TLEN - 0.20, 0.10, TUBE)               # barrel
            ring(TLEN - 0.36, TLEN, 0.15, TUBEL)              # muzzle brake
            ring(TLEN - 0.02, TLEN + 0.012, 0.085, TUBE, 8)    # bore
            for i in (0, 1):
                ring(1.25 + 0.12 * i, 1.31 + 0.12 * i, 0.125, TUBEL, 8)
            # shutter over the pod's mouth: it rides out with the barrel and covers the eight missile tubes
            up = V((-0.10, 0, 0.97)).normalized()
            b.tube([P(0.43), P(0.495)], [(0.285 * PS, 0.20 * PS)] * 2, n, (0.2, 0.2, 0.2), n=8, up=up, e=5.5, mat=TUBE, capk=0.03)
        b.side = 1

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 40, 26
STRIDE, DUTY = 0.84, 0.64

def legs():
    return [dict(bones=tuple(n + sfx for n in ('thigh', 'shin', 'foot')), pole=tuple(POLE), ph=ph, lift=0.34, s=s, droop=14)
            for s, sfx, ph in ((1, '.L', 0.0), (-1, '.R', 0.5))]

def walk(f):
    """Very heavy two-legged walk: the body sinks after each footfall and shifts over the standing leg, the torso
    counter-turns, the hanging cannons and the missile pods lag behind and bob."""
    d = radians
    phi = (f % NFRAMES) / NFRAMES
    w = 2 * pi * phi
    sway = cos(w - 0.66 * pi)                    # +1 when the left leg carries
    dip = -0.075 - 0.065 * cos(2 * w - 0.9)
    fk = {
        'pelvis': (Rz(d(3.5) * sin(w + 0.3)) @ Rx(d(-2.5) * sway), (0.03 * sin(2 * w - 0.4), 0.13 * sway, dip)),
        'torso': (Rz(d(-5.5) * sin(w + 0.3)) @ Rx(d(-1.5) * sway) @ Ry(d(2.5) + d(2.2) * sin(2 * w - 1.6)),),
        'head': (Rz(d(5.0) * sin(w - 0.8)) @ Ry(d(-2.0) * sin(2 * w - 1.6)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else pi
        fk['uarm' + sfx] = (Ry(d(5.0) * sin(w + o + 0.4)) @ Rx(s * d(1.5) * sin(2 * w - 2.0)),)
        fk['pauld' + sfx] = (Ry(d(2.5) * sin(w + o + 0.4)) @ Rx(s * d(-2.5) * (0.5 + 0.5 * sin(2 * w - 2.2))),)
        fk['farm' + sfx] = (Ry(d(3.5) * sin(2 * w - 2.4) + d(3.0) * sin(w + o - 0.4)),)
        fk['pod' + sfx] = (Ry(d(3.0) * sin(2 * w - 2.6)) @ Rz(d(3.0) * sin(w + 0.3)),)
    return fk, (lambda lg: step(lg, phi, STRIDE, DUTY, swing_out=0.03)), {}

FIRE = {'.L': 8.0, '.R': 10.0}                  # pose frames at which each cannon fires
AIM = {'.L': DOWN[1] - 4.0, '.R': DOWN[-1] - 4.0}    # degrees each cannon is raised to level it

def attack(f):
    """Thor's Hammer: brace and level both cannons (0-7), the left fires at 8 and the right at 10, each with a hard
    barrel recoil, an arm kick and the whole machine rocking back on its legs; settle and lower the guns by 26."""
    d = radians
    N = ATTACK_FRAMES

    def c(keys, lag=0.0):
        return curve([(0, 0, 's')] + keys + [(N, 0, 's')], f - lag)

    def kick(t0, amp, rise=1.5, fall=7.0):
        return curve([(t0, 0, 's'), (t0 + rise, amp, 'o'), (t0 + rise + fall, 0, 's')], f)
    rock = kick(8, 0.8) + kick(10, 0.8)
    hold = c([(6, 1, 's'), (17, 1, 's')])
    crouch = -0.11 * hold + 0.02 * rock
    pitch = 5.0 * hold - 6.0 * rock
    fk = {
        'pelvis': (Ry(d(-2.0 * rock)), (-0.03 * hold - 0.12 * rock, 0, crouch)),
        'torso': (Ry(d(pitch)) @ Rz(d(3.5) * (kick(8, 1.0) - kick(10, 1.0))),),
        'head': (Ry(d(-4.0 * hold + 3.0 * rock)),),
    }
    for s, sfx in ((1, '.L'), (-1, '.R')):
        t0 = FIRE[sfx]
        k = kick(t0, 1.0, 1.2, 8.0)
        up = c([(6, 1, 's'), (18, 1, 's')])
        a = AIM[sfx]
        fk['uarm' + sfx] = (Ry(d(-0.4 * a * up - 6 * k)) @ Rx(s * d(-3 * up)),)
        fk['pauld' + sfx] = (Ry(d(-6 * up - 5 * k)) @ Rx(s * d(-5 * k)),)
        fk['farm' + sfx] = (Ry(d(-0.6 * a * up - 8 * k)),)
        fk['pod' + sfx] = (Ry(d(-8.0 * kick(t0, 1.0, 2.0, 10.0) + 3.0 * hold)),)
        # the barrel slides back into the housing along its own (pitched) axis
        ang = d(pitch - 2.0 * rock - a * up - 14 * k)
        ax = Ry(ang) @ GDS[s]
        slide = kick(t0, 1.0, 1.0, 9.0)
        fk['barrel' + sfx] = (Matrix.Identity(4), tuple(ax * (-0.42 * slide)))
    return fk, planted, {}

# ------------------------------------------------------------------ strike effect
_shot = {}

def shot(sfx):
    """Muzzle point and firing direction of one cannon at the frame it fires (read from the posed rig)."""
    if sfx not in _shot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(FIRE[sfx]) + 1)
        pb = bpy.data.objects['colossus_mechRig'].pose.bones['barrel' + sfx]
        _shot[sfx] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _shot[sfx]

SPEED = 0.62   # bolt travel per frame

def bolt(sfx, across, half):
    def seg(fr):
        m, dr_ = shot(sfx)
        p = m + dr_ * (0.15 + SPEED * max(0.0, fr - (FIRE[sfx] + 1)))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half
        return p - a, p + a
    return seg

def flash(sfx, across, half):
    """A cone of fire growing out of the muzzle over two frames."""
    def seg(fr):
        m, dr_ = shot(sfx)
        u = max(0.0, min(1.0, (fr - (FIRE[sfx] + 1)) / 1.5))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (0.25 + 1.2 * sin(pi * min(u * 1.1, 1.0)))
        p = m + dr_ * (0.02 + 0.95 * u)
        return p - a, p + a
    return seg

def fx_trails():
    out = []
    for sfx in ('.L', '.R'):
        t0 = FIRE[sfx] + 1
        for across in ((0, 0, 1), (0, 1, 0)):
            # every window opens before the shot, while the segment still rests at the muzzle, so that the ribbon
            # has its full width and brightness from the muzzle on
            out.append(dict(seg=flash(sfx, across, 0.55), window=(t0 - 1.5, t0 + 1.5), reach=1.0, sparks=0.05 if across[2] else 0,
                            fade=2.6, color=(0.35, 0.95, 1.0), spark_size=1.6))
            out.append(dict(seg=bolt(sfx, across, 0.14), window=(t0 - 7, t0 + 9), reach=1.0, sparks=0.12 if across[2] else 0, fade=6.0))
            out.append(dict(seg=bolt(sfx, across, 0.27), window=(t0 - 7, t0 + 9), reach=1.0, sparks=0, fade=1.6, color=(0.8, 1.0, 1.0)))
    return out

# ------------------------------------------------------------------ Idle (default state)
IDLE_FRAMES = 48

def rest_fk():
    fk = {'pelvis': (Matrix.Identity(4), (0, 0, 0)), 'torso': (Matrix.Identity(4),), 'head': (Matrix.Identity(4),)}
    for sfx in ('.L', '.R'):
        for n in ('uarm', 'pauld', 'farm', 'pod'):
            fk[n + sfx] = (Matrix.Identity(4),)
        fk['barrel' + sfx] = (Matrix.Identity(4), (0, 0, 0))
    return fk

def idle_fk(w, k=1.0):
    """The standing machine breathing (w = loop phase): it sinks a little on its legs, the torso nods, the head scans
    to one side and back, the hanging cannons and the pods sway."""
    d = radians
    fk = rest_fk()
    fk['pelvis'] = (Ry(d(0.4 * k) * sin(w)), (0, 0, -0.022 * k * (0.5 - 0.5 * cos(w))))
    fk['torso'] = (Ry(d(0.9 * k) * sin(w)) @ Rz(d(0.8 * k) * osc(w, 0.9)),)
    fk['head'] = (Rz(d(7.0 * k) * sin(w)) @ Ry(d(1.5 * k) * osc(2 * w, 0.6)),)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 0.9
        fk['uarm' + sfx] = (Ry(d(1.6 * k) * osc(w, 0.5 + o)),)
        fk['pauld' + sfx] = (Rx(s * d(-1.2 * k) * (0.5 - 0.5 * cos(w))),)
        fk['farm' + sfx] = (Ry(d(1.8 * k) * osc(w, 1.1 + o)),)
        fk['pod' + sfx] = (Ry(d(1.5 * k) * osc(w, 1.4 + o)),)
    return fk

IDLE_K = 2.4                         # the breathing is scaled up: at 0.9 degrees the tall machine looked frozen

def shift(fk, w):
    """Adds the weight shift of the idle loops: the hips move over one planted leg and back, the torso turns
    against it and the pods swing with the turn."""
    d = radians
    r, o = fk['pelvis']
    fk['pelvis'] = (Rx(d(-1.6) * sin(w)) @ r, (o[0], 0.075 * sin(w), o[2]))
    fk['torso'] = (Rz(d(3.5) * sin(w)) @ fk['torso'][0],)
    for sfx in ('.L', '.R'):
        fk['pod' + sfx] = (Rz(d(2.5) * osc(w, 0.7)) @ fk['pod' + sfx][0],)
    return fk

def idle(f):
    w = 2 * pi * f / IDLE_FRAMES
    return shift(idle_fk(w, IDLE_K), w), planted, {}

# ------------------------------------------------------------------ high impact mode clips
# High Impact Payload: both pods tip up and a long barrel telescopes out of each. The machine walks in this mode.
TILT = 32.0                          # degrees the pods tip up
HENTER, HLEAVE, HIDLE, HATTACK = 36, 30, 48, 26
HEADS = {'pelvis': V((0, 0, 1.52 + DZ)), 'torso': V((0, 0, 1.78 + DZ))}

def posed(parent, head, rot, off=(0, 0, 0)):
    """World transform (rest -> posed) of a bone under a parent posed by `parent`, for the fk entry (rot, off): the
    rotation is in world axes about the bone's posed head, after everything inherited (as the kit's rig solves it)."""
    h = parent @ V(head)
    return Matrix.Translation(V(off) + h) @ rot.to_4x4() @ Matrix.Translation(-h) @ parent

def impact(fk, u, ext=None, kick=(0.0, 0.0), slide=(0.0, 0.0)):
    """Puts the high impact pose on a body pose fk (in place) and returns the scales: u tips the pods up (0..1),
    ext (default u) telescopes the barrels out; kick (degrees) and slide (along the barrel) per side for the
    recoil. The barrels are keyed to follow their pods through pelvis and torso."""
    ext = u if ext is None else ext
    scales = {}
    body = posed(posed(Matrix.Identity(4), HEADS['pelvis'], fk['pelvis'][0], fk['pelvis'][1]), HEADS['torso'], fk['torso'][0])
    for i, (s, sfx) in enumerate(((1, '.L'), (-1, '.R'))):
        fk['pod' + sfx] = (Ry(radians(-TILT * u - kick[i])) @ fk['pod' + sfx][0],)
        m = posed(body, V((-0.30, s * 0.68, 3.24 + DZ)), fk['pod' + sfx][0])
        h = V((PODC.x, s * PODC.y, PODC.z + DZ))
        r = m.to_3x3()
        fk['tube' + sfx] = (r.to_4x4(), tuple(m @ h - h + (r @ TAX) * slide[i]))
        k = min(1.0, ext / 0.08)
        scales['tube' + sfx] = HIDE if ext <= 0 else (k, max(0.05, ext), k)
    return scales

def high_enter(f):
    """From the rest pose: the machine braces, both pods tip up and lock (4-17), then the barrels telescope out of
    them (15-28) and seat with a jolt that rocks the torso."""
    u = curve([(3, 0, 's'), (6, -0.08, 's'), (16, 1.06, 's'), (20, 1, 's')], f)
    ext = curve([(15, 0, 's'), (27, 1, 'i'), (29, 0.96, 'o'), (32, 1, 's')], f)
    jolt = curve([(26, 0, 's'), (28, 1, 'o'), (HENTER, 0, 's')], f)
    brace = curve([(0, 0, 's'), (5, 1, 's'), (24, 1, 's'), (HENTER, 0, 's')], f)
    fk = rest_fk()
    fk['pelvis'] = (Matrix.Identity(4), (-0.02 * jolt, 0, -0.05 * brace - 0.02 * jolt))
    fk['torso'] = (Ry(radians(1.5 * brace - 2.5 * jolt)),)
    fk['head'] = (Ry(radians(-3.0 * brace)),)
    return fk, planted, impact(fk, u, ext)

def high_idle(f):
    w = 2 * pi * f / HIDLE
    fk = shift(idle_fk(w, IDLE_K), w)
    return fk, planted, impact(fk, 1.0)

def high_walk(f):
    """The heavy walk with the pods up and the barrels out."""
    fk, foot, _ = walk(f)
    fk = dict(fk)
    for sfx in ('.L', '.R'):
        fk['barrel' + sfx] = (Matrix.Identity(4), (0, 0, 0))
    return fk, foot, impact(fk, 1.0)

HFIRE = (7.0, 10.0)                  # pose frames at which the left and the right barrel fire

def high_attack(f):
    """High Impact Payload from the mode pose: the machine sinks and leans into it (0-6), the left barrel fires at 7
    and the right at 10: each slams back into its pod, the pod kicks up, the torso rocks back; settled at 26."""
    N = HATTACK
    c = lambda keys: curve([(0, 0, 's')] + keys + [(N, 0, 's')], f)
    kick = lambda t0, rise=1.3, fall=8.0: curve([(t0, 0, 's'), (t0 + rise, 1, 'o'), (t0 + rise + fall, 0, 's')], f)
    kl, kr = kick(HFIRE[0]), kick(HFIRE[1])
    rock = 0.8 * (kl + kr)
    hold = c([(5, 1, 's'), (15, 1, 's')])
    fk = rest_fk()
    fk['pelvis'] = (Ry(radians(-1.5 * rock)), (-0.02 * hold - 0.07 * rock, 0, -0.08 * hold - 0.03 * rock))
    fk['torso'] = (Ry(radians(3.0 * hold - 4.5 * rock)) @ Rz(radians(2.5) * (kl - kr)),)
    fk['head'] = (Ry(radians(-5.0 * hold)),)
    for i, sfx in enumerate(('.L', '.R')):
        fk['uarm' + sfx] = (Ry(radians(3.0 * hold - 3.0 * (kl, kr)[i])),)
        fk['farm' + sfx] = (Ry(radians(-4.0 * rock)),)
    sl = lambda t0: -0.45 * curve([(t0, 0, 's'), (t0 + 1, 1, 'o'), (t0 + 10, 0, 's')], f)
    return fk, planted, impact(fk, 1.0, kick=(5.0 * kl, 5.0 * kr), slide=(sl(HFIRE[0]), sl(HFIRE[1])))

def high_leave(f):
    """From the mode pose: the barrels draw back into the pods (0-12), the pods swing down and bounce on their
    stops, the machine straightens into the rest pose."""
    ext = curve([(0, 1, 's'), (2, 1.03, 's'), (12, 0, 'i')], f)
    u = curve([(9, 1, 's'), (11, 1.05, 's'), (21, -0.07, 's'), (25, 0.02, 's'), (28, 0, 's')], f)
    dip = curve([(8, 0, 's'), (14, 1, 's'), (22, 1, 's'), (HLEAVE, 0, 's')], f)
    fk = rest_fk()
    fk['pelvis'] = (Matrix.Identity(4), (0, 0, -0.04 * dip))
    fk['torso'] = (Ry(radians(1.5 * dip)),)
    return fk, planted, impact(fk, u, ext)

_hshot = {}

def hshot(i):
    if i not in _hshot:
        sc = bpy.context.scene
        keep = (sc.frame_current, sc.frame_subframe)
        sc.frame_set(int(HFIRE[i]) + 1)
        pb = bpy.data.objects['colossus_mechRig'].pose.bones['tube' + ('.L', '.R')[i]]
        _hshot[i] = (pb.tail.copy(), (pb.tail - pb.head).normalized())
        sc.frame_set(keep[0], subframe=keep[1])
    return _hshot[i]

def hseg(i, across, half, speed, grow=0.0, lead=0.1):
    def seg(fr):
        m, dr_ = hshot(i)
        t = max(0.0, fr - (HFIRE[i] + 1))
        a = (V(across) - dr_ * V(across).dot(dr_)).normalized() * half * (1.0 if not grow else 0.25 + grow * sin(pi * min(t / 1.5 * 1.1, 1.0)))
        p = m + dr_ * (lead + speed * (min(t / 1.5, 1.0) if grow else t))
        return p - a, p + a
    return seg

def high_trails():
    out = []
    for i in (0, 1):
        t0 = HFIRE[i] + 1
        for across in ((1, 0, 0), (0, 1, 0)):
            out.append(dict(seg=hseg(i, across, 0.45, 0.8, grow=1.2, lead=0.02), window=(t0 - 1.5, t0 + 1.5), reach=1.0,
                            sparks=0.05 if across[0] else 0, fade=2.6, color=(0.35, 0.95, 1.0), spark_size=1.6))
            out.append(dict(seg=hseg(i, across, 0.11, 0.75), window=(t0 - 7, t0 + 9), reach=1.0, sparks=0.12 if across[0] else 0, fade=6.0))
            out.append(dict(seg=hseg(i, across, 0.22, 0.75), window=(t0 - 7, t0 + 9), reach=1.0, sparks=0, fade=1.6, color=(0.8, 1.0, 1.0)))
    return out

UNIT = dict(
    slug='colossus_mech',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/colossus_mech_idle.png',
    describe='a colossal tall two-legged walker mech on long articulated legs with a compact boxy torso, a small recessed head with cyan lenses, huge shoulder pauldrons, a long cannon as each forearm and two boxy missile launcher pods on top of its back',
    paint_style='worn riveted armour plates in ochre yellow and navy blue with black-and-yellow hazard stripes, scratches and rust, dark gunmetal joints, cannon barrels and missile pods, glowing cyan lenses and vents.',
    build=build,
    frame=((0.25, 0.0, 2.40), 3.95),
    materials=MATS,
    limb_bones=('pauld', 'uarm', 'farm', 'barrel', 'thigh', 'shin', 'foot'),
    legs=legs,
    clips={'Walk': dict(frames=NFRAMES, pose=hidden(walk), loop=True, travel=STRIDE / DUTY),
           'Attack': dict(frames=ATTACK_FRAMES, pose=hidden(attack)),
           'Idle': dict(frames=IDLE_FRAMES, pose=hidden(idle), loop=True),
           'HighImpactEnter': dict(frames=HENTER, pose=high_enter),
           'HighImpactIdle': dict(frames=HIDLE, pose=high_idle, loop=True),
           'HighImpactWalk': dict(frames=NFRAMES, pose=high_walk, loop=True, travel=STRIDE / DUTY),
           'HighImpactAttack': dict(frames=HATTACK, pose=high_attack),
           'HighImpactLeave': dict(frames=HLEAVE, pose=high_leave)},
    fx=[dict(clip='Attack', color=(0.20, 0.85, 1.0), trails=fx_trails())]
       + ([dict(clip='HighImpactAttack', color=(0.20, 0.85, 1.0), trails=high_trails())] if MODE else []),
)
run(UNIT, __file__)
