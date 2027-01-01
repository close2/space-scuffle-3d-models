"""Prismatic Saucer (prismatic_saucer, Cosmic Enclave). Run: ../kit/unit.sh prismatic_saucer nopaint stills clip=Walk clip=Attack

A deep, layered hovering warship: a domed centre holding a big faceted crystal in a raised collar, two concentric
rings round it (they turn in opposite senses, four identical quarters each) over four fixed spokes, and outside
them four thick armour blades that overlap like a camera shutter: each has a tall head with a big diamond and a
horn arching to the crystal, and a tail that sinks under the next blade's head. Underneath a grey machine base
with a round engine pod, two rear nozzles and two long guns under the front edge.
The Prismatic Beam leaves the two gun muzzles and meets on the ground. It flies: no legs, everything is FK."""
import sys, os, json
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'kit'))
from unitkit import *
from clipkit import *
import unitkit
from math import hypot, degrees
from mathutils import Quaternion

SILVER = L(0.62, 0.65, 0.74); SILVER_L = L(0.82, 0.85, 0.92); SILVER_D = L(0.34, 0.38, 0.52)
PURPLE = L(0.44, 0.21, 0.70); PURPLE_D = L(0.27, 0.13, 0.46); PURPLE_L = L(0.60, 0.38, 0.86)
GUNM = L(0.30, 0.31, 0.37); DARK = L(0.12, 0.11, 0.16)
VIOLET = L(0.58, 0.20, 0.95); VCORE = L(0.88, 0.66, 1.0); PINK = L(0.80, 0.40, 0.97); VBLUE = L(0.42, 0.34, 0.98)
HULL, JOINT, GLOW, CORE, CRYSTAL = range(5)
MATS = [dict(name='Hull', rough=0.3, coat=0.5, metallic=0.15),
        dict(name='Joint', rough=0.5, coat=0.15, metallic=0.5),
        dict(name='Glow', color=L(0.44, 0.19, 0.78), emit=0.35, rough=0.25),      # dimmed for the paint pass: flat neon beside the atlas
        dict(name='GlowCore', color=L(0.72, 0.52, 0.95), emit=0.5, rough=0.25),
        dict(name='Crystal', emit=0.3, rough=0.2, coat=0.5, paint=False) ]      # flat facets, one colour each; never painted
CRYSTAL_EMIT = 0.14  # with the atlas: low enough that the facets keep their own colours under the Attack's bloom
X, Y = V((1, 0, 0)), V((0, 1, 0))
ZC = 1.9            # height of the ring plane; the engine pod's underside hovers about 1.2 above the ground

def polar(r, deg, z=0.0):
    """World point at radius r, `deg` degrees from +X toward +Y, z above the ring plane."""
    return V((r * cos(radians(deg)), r * sin(radians(deg)), ZC + z))

def rdir(deg):
    return V((cos(radians(deg)), sin(radians(deg)), 0))

def ky(keys, u):
    """Piecewise-linear value of [(u, value or tuple)] at u."""
    for (u0, v0), (u1, v1) in zip(keys, keys[1:]):
        if u <= u1:
            f = (u - u0) / (u1 - u0)
            if isinstance(v0, tuple):
                return tuple(a + (b_ - a) * f for a, b_ in zip(v0, v1))
            return v0 + (v1 - v0) * f
    return keys[-1][1]

def rev(b, prof, bone_, color, n=32, mat=HULL, **kw):
    """Surface of revolution about the vertical axis from a profile [(radius, z above the ring plane)], z monotonic."""
    kw.setdefault('caps', (False, False))
    b.tube([(0, 0, ZC + z) for r, z in prof], [r for r, z in prof], bone_, color, n=n, up=X, mat=mat, **kw)

def arc(b, r, z, a0, a1, radii, bone_, color, steps=12, **kw):
    """Tube along a circular arc from a0 to a1 degrees; r, z and radii may be functions of u = 0..1."""
    g = lambda v, u: v(u) if callable(v) else v
    us = [i / steps for i in range(steps + 1)]
    b.tube([polar(g(r, u), a0 + (a1 - a0) * u, g(z, u)) for u in us], [g(radii, u) for u in us], bone_, color, up=Z, **kw)

def metal(top=SILVER_L, side=SILVER_D, under=None, inner=None):
    """Colour of a boxy bar by the angle round its section: bright top, darker flanks, dark underside."""
    under = mix(GUNM, PURPLE_D, 0.4) if under is None else under
    def f(t, th, co):
        s, c = sin(th), cos(th)
        col = mix(side, top, ss(0.2, 0.75, s))
        if inner is not None:
            col = mix(col, inner, ss(0.35, 0.8, -c) * ss(0.95, 0.5, s))
        return mix(col, under, ss(-0.1, -0.6, s))
    return f

def gem(b, c, nrm, axis, ln, wd, bone_, frame_bone, frame=SILVER, hk=1.6, fk=1.28):
    """A faceted diamond crystal lying on a surface: bevelled setting (on frame_bone), glowing stone and bright
    core (on bone_, so they can pulse)."""
    c, nrm = V(c), V(nrm).normalized()
    axis = V(axis)
    axis = (axis - nrm * axis.dot(nrm)).normalized()
    tiny = (0.003, 0.002)
    h = 0.25 * wd * hk

    def pyr(k, top, color, mat, bn):
        w = wd * k
        m = c - nrm * 0.004
        b.tube([m - axis * ln * k, m, m + axis * ln * k], [tiny, (w, 0.004 + top), tiny], bn, color, up=nrm, e=1.0, n=8,
               capk=0.3, mat=mat)
        if mat != HULL:
            for fc in b.charts[-1][2]:
                fc.smooth = False          # cut facets, like the centre crystal
    pyr(fk, h * 0.35 * fk / 1.28, lambda t, th_, co: mix(mix(frame, SILVER_L, 0.6), mix(frame, SILVER_D, 0.7), ss(0.25, 0.9, abs(2 * t - 1))), HULL, frame_bone)
    pyr(1.0, h * 0.8, VIOLET, GLOW, bone_)
    pyr(0.42, h * 1.0, VCORE, CORE, bone_)

def block(b, c, axis, ln, wd, ht, bone_, color, up=Z):
    """A bevelled box (clamp, mount) centred on c, `ln` half-long along axis."""
    c, axis = V(c), V(axis).normalized()
    b.tube([c - axis * ln, c - axis * ln * 0.8, c + axis * ln * 0.8, c + axis * ln], [(wd * 0.8, ht * 0.8), (wd, ht), (wd, ht), (wd * 0.8, ht * 0.8)],
           bone_, color, up=up, e=5, n=12, capk=0.1)

# ------------------------------------------------------------------ paint views
# The hull is a pinwheel, not mirror-symmetric: the side view is not mirrored, the left side, the back and the
# underside get views of their own.
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs
EXTRA = {'left': ('side', 'an exact side view', 'an exact view of the other side: the camera is level with the hull and looks at its left flank, the front of the ship points to the left'),
         'back': ('front', 'an exact front view', 'an exact rear view: the camera is level with the hull and directly behind it'),
         'bottom': ('top', 'an exact top-down view', 'an exact view from straight below, looking up at the shadowed underside of the ship. Nothing of its top is visible here:'
                    ' NO central crystal, NO white-silver plates, NO diamond crystals in frames. The whole underside is dark: the big curved armour blades show only their plain'
                    ' dark slate-violet undersides with a few panel lines, scuffs and a thin brighter violet rim; in the middle sits the dark gunmetal grey machine base with the'
                    ' round engine pod (a flat glowing violet disc in a dark ring) and grey ribs round it, the two dark gunmetal gun barrels pointing to the right, the two rear'
                    ' nozzles with small violet flames on the left, the grey spokes and the dark grey undersides of the two rings')}

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    sd, fr, tp = VIEWS['side'], VIEWS['front'], VIEWS['top']
    # The level views were painted before the centre crystal was made taller, which raised the middle of the bounds:
    # they keep the framing of then (25 of the picture's 2720 pixels lower, measured on the masks of then), or a
    # new bake would project the old paint too high. Their masks in paint/ are those of then as well.
    sd = sd[:3] + (sd[3] - 25 * sd[4] / 2720,) + sd[4:]
    fr = fr[:3] + (fr[3] - 25 * fr[4] / 2720,) + fr[4:]
    VIEWS['front'] = fr
    VIEWS['side'] = sd[:5] + (False, False)
    VIEWS['left'] = (V((-1, 0, 0)), sd[1], -sd[2], sd[3], sd[4], False, False)
    VIEWS['back'] = (V((0, -1, 0)), fr[1], 0.0, fr[3], fr[4], False, False)
    VIEWS['bottom'] = (tp[0], V((0, -1, 0)), tp[2], 0.0, tp[4], False, False)

def write_jobs(unit):
    keep = {n: VIEWS.pop(n) for n in EXTRA if n in VIEWS}
    _write_jobs(unit)
    VIEWS.update(keep)
    p = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(p))
    for n, (src_, old, new) in EXTRA.items():
        j = jobs['paint_' + src_]
        assert old in j['prompt']
        jobs['paint_' + n] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_%s.png' % n), j['ref'][1]], 'prompt': j['prompt'].replace(old, new)}
    for j in jobs.values():
        j['prompt'] += (' No glow, no aura, no light rays and no sparkles around the subject: plain flat grey right up to the outline of every part,'
                        ' also in the open gaps between the rings and the blades.')
    json.dump(jobs, open(p, 'w'), indent=1)

unitkit.set_views, unitkit.write_jobs = set_views, write_jobs

def render_refviews(ob, cam):
    """The kit's reference views; the underside, which is dark all over, is lifted further than the kit does, so
    that Flow can read its parts (the paint's colours come from the prompt and the artwork, not from this picture)."""
    import numpy as np
    from PIL import Image
    _render_refviews(ob, cam)
    path = os.path.join(unitkit.OUT, 'paint', 'ref_bottom.png')
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    m = np.asarray(Image.open(os.path.join(unitkit.OUT, 'paint', 'mask_bottom.png')).convert('L')) > 127
    med = float(np.median(a.max(axis=2)[m]))
    if 0.0 < med < 0.42:
        a[m] = a[m] ** (np.log(0.42) / np.log(med))
        Image.fromarray((a * 255 + 0.5).astype(np.uint8)).save(path)

_render_refviews, unitkit.render_refviews = unitkit.render_refviews, render_refviews

# ------------------------------------------------------------------ crystal, dome, rings, spokes
R_OUT, R_IN, R_COL = 1.06, 0.78, 0.50
Z_OUT, Z_IN, Z_COL = -0.02, 0.10, 0.20
CR_GIRDLE, CR_TOP, CR_BOT = 0.24, 0.87, -0.42     # the crystal's girdle (its bone's head, in the collar), point and lower point
CR_R = 0.45                                         # girdle radius
SPOKE = 30.0                                        # angle of the first of the four fixed spokes
UNDER = mix(GUNM, PURPLE_D, 0.4)

DEEP, MIDV, LILAC = L(0.23, 0.08, 0.46), L(0.40, 0.19, 0.70), L(0.62, 0.49, 0.80)   # lit, even the palest stays under the bloom's threshold
ROSE = L(0.64, 0.33, 0.78)

def cut_gem(b, bone_):
    """The centre crystal as a cut gem: a thin girdle band, a crown of eight triangles on the girdle, eight flat kites,
    eight star triangles and eight top triangles meeting in a low point, and a glowing pavilion of eight triangles
    and eight kites down to the lower point. Every facet has its own vertices and one colour, repeating after half a
    turn (the clips turn the crystal by half turns). It takes the atlas chart of the crystal it replaces, with the
    same size, so the packing of the painted charts does not move; each facet owns one cell of that chart."""
    old = [(0.015, -0.40), (0.27, -0.12), (0.43, 0.10), (0.40, 0.34), (0.27, 0.62), (0.13, 0.78)]   # the replaced profile
    W = pi * 2 * max(r for r, z in old)
    H = old[0][0] * 0.1 + sum(abs(z1 - z0) for (r0, z0), (r1, z1) in zip(old, old[1:])) + old[-1][0] * 0.1
    b.charts.append([W, H, []])
    COLS, ROWS = 14, 4
    cells = [0]

    def P(r, k, z):          # k counts eighths of a turn
        return polar(r, 45.0 * k, z)

    def facet(pts, color, mat=CRYSTAL):
        i = cells[0]; cells[0] += 1
        assert i < COLS * ROWS
        cu, cv = (i % COLS + 0.5) * W / COLS, (i // COLS + 0.5) * H / ROWS
        n = len(pts)
        auv = [(cu + 0.25 * W / COLS * cos(2 * pi * j / n), cv + 0.25 * H / ROWS * sin(2 * pi * j / n)) for j in range(n)]
        b.face([b.vert(p, color, bone_, 0.0) for p in pts], [(0.0, 0.0)] * n, mat, auv)
        b.charts[-1][2][-1].smooth = False

    c8 = cos(radians(22.5))
    g0, g1 = CR_GIRDLE - 0.035, CR_GIRDLE + 0.03          # the girdle band
    r_u, z_u = 0.25, CR_TOP - 0.16                        # upper ring of the crown
    r_s = 0.40                                            # shoulder ring, half a step round; its height makes the kites flat
    z_s = g1 + (z_u - g1) * (CR_R - r_s * c8) / (CR_R - r_u)
    r_m = 0.30                                            # pavilion ring, same construction
    z_m = g0 + (CR_BOT - g0) * (CR_R - r_m * c8) / CR_R
    top, bot = V((0, 0, ZC + CR_TOP)), V((0, 0, ZC + CR_BOT))
    for k in range(8):
        h = k % 4            # colours repeat after half a turn
        facet([P(CR_R, k, g0), P(CR_R, k + 1, g0), P(CR_R, k + 1, g1), P(CR_R, k, g1)], mix(DEEP, MIDV, (0.2, 0.6, 0.0, 0.4)[h]))
        facet([P(CR_R, k, g1), P(CR_R, k + 1, g1), P(r_s, k + 0.5, z_s)], mix(DEEP, ROSE, (0.8, 0.3, 0.6, 0.12)[h]))
        facet([P(CR_R, k, g1), P(r_s, k + 0.5, z_s), P(r_u, k, z_u), P(r_s, k - 0.5, z_s)], mix(MIDV, LILAC, (0.3, 0.9, 0.08, 0.65)[h]))
        facet([P(r_s, k + 0.5, z_s), P(r_u, k + 1, z_u), P(r_u, k, z_u)], mix(ROSE, LILAC, (0.8, 0.15, 0.5, 1.0)[h]))
        facet([P(r_u, k, z_u), P(r_u, k + 1, z_u), top], mix(MIDV, LILAC, (0.5, 1.0, 0.75, 0.2)[h]))
        # the pavilion hangs in the hull's shadow: its facets are the two glow materials in turn, so it shines through the rings
        facet([P(CR_R, k + 1, g0), P(CR_R, k, g0), P(r_m, k + 0.5, z_m)], VCORE, CORE)
        facet([P(CR_R, k, g0), P(r_m, k - 0.5, z_m), bot, P(r_m, k + 0.5, z_m)], VIOLET, GLOW)

def use_atlas(ob):
    """With `gemtex`: first writes the crystal's facet colours into their cells of tex/atlas.png (what `bake` would
    put there), touching no other texel. Always: the kit's atlas materials, then the crystal's own emission."""
    if 'gemtex' in unitkit.ARGS:
        import numpy as np
        from PIL import Image
        path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
        a = np.asarray(Image.open(path).convert('RGB')).copy()
        R = a.shape[0]
        me = ob.data
        uvs, cols = me.uv_layers['Atlas'].data, me.color_attributes['Col'].data
        n = 0
        for p in me.polygons:
            if p.material_index != CRYSTAL:
                continue
            u = np.array([uvs[i].uv[:] for i in p.loop_indices]) * R
            c = u.mean(0)
            hx, hy = np.sqrt(2 * ((u - c) ** 2).mean(0)) * 2 * 0.94     # the corners lie on an ellipse of a quarter cell
            x0, x1 = int(round(c[0] - hx)), int(round(c[0] + hx))
            y0, y1 = int(round(c[1] - hy)), int(round(c[1] + hy))
            rgb = np.clip(np.array(cols[p.vertices[0]].color[:3]), 0, 1) ** (1 / 2.2) * 255
            a[R - y1:R - y0, x0:x1] = rgb.astype(np.uint8)
            n += 1
        Image.fromarray(a).save(path)
        print('ATLAS gem facets written: %d, cell %dx%d px' % (n, x1 - x0, y1 - y0), flush=True)
    _use_atlas(ob)
    ob.data.materials[CRYSTAL].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = CRYSTAL_EMIT

_use_atlas, unitkit.use_atlas = unitkit.use_atlas, use_atlas

def build_core(b):
    b.side = 1
    bone('root', (0, 0, 0), (0, 0, 0.3), None)
    bone('hull', (0, 0, ZC), (0.4, 0, ZC), 'root')
    bone('crystal', (0, 0, ZC + CR_GIRDLE), (0, 0, ZC + CR_GIRDLE + 0.3), 'hull')
    bone('ring', (0, 0, ZC + Z_OUT), (0, 0, ZC + Z_OUT + 0.2), 'hull')
    bone('cage', (0, 0, ZC + Z_IN), (0, 0, ZC + Z_IN + 0.2), 'hull')
    cut_gem(b, 'crystal')
    # glowing seat inside the collar; the collar ring with four clamps; the dome skirt under it
    rev(b, [(0.49, 0.17), (0.37, 0.19)], 'hull', VIOLET, n=32, mat=GLOW)
    rev(b, [(0.50, 0.17), (0.61, 0.05), (0.64, -0.08), (0.60, -0.20)], 'hull',
        lambda t, th, co: mix(mix(SILVER_L, SILVER, t), PURPLE, ss(0.34, 0.42, t) * ss(0.66, 0.58, t)), n=32)
    # windows in the skirt between four pillars under the clamps: the gem's lower half shows through them. The
    # lowest band stays (the spokes end in it) and the chart keeps its size, so the paint on what remains is unmoved.
    for fc in list(b.charts[-1][2]):
        c = fc.calc_center_median()
        if c.z > ZC - 0.07 and abs((degrees(atan2(c.y, c.x)) - 45.0 + 45.0) % 90.0 - 45.0) > 8.0:
            b.charts[-1][2].remove(fc)
            b.bm.faces.remove(fc)
    for v in [v for v in b.bm.verts if not v.link_faces]:
        b.bm.verts.remove(v)
    for q in range(4):
        a0 = 45 + 90 * q
        arc(b, R_COL, Z_COL, a0, a0 + 90, (0.07, 0.06), 'hull', metal(inner=PURPLE), e=4, n=10, caps=(False, False))
        block(b, polar(R_COL - 0.02, a0, Z_COL + 0.04), rdir(a0), 0.13, 0.085, 0.07, 'hull', metal(SILVER_L, SILVER))
    # machine base under the dome: grey hub, round engine pod with a violet band, glowing underside
    rev(b, [(0.60, -0.20), (0.68, -0.28), (0.66, -0.38), (0.52, -0.45), (0.52, -0.60), (0.43, -0.66)], 'hull',
        lambda t, th, co: mix(mix(mix(SILVER_D, GUNM, 0.45), GUNM, ss(0.3, 0.5, t)), PURPLE, 0.8 * ss(0.66, 0.70, t) * ss(0.84, 0.80, t)),
        n=32, mat=JOINT, caps=(False, True), capk=0.05)
    b.blob(V((0, 0, ZC - 0.665)), Z * 0.03, 0.33, 0.33, 'hull', VIOLET, up=X, n=20, k=6, mat=GLOW)
    for q in range(8):          # ribs round the hub
        a = 22.5 + 45 * q
        b.tube([polar(0.66, a, -0.24), polar(0.69, a, -0.33), polar(0.55, a, -0.44)], [(0.045, 0.03)] * 3, 'hull', mix(SILVER_D, GUNM, 0.2),
               up=rdir(a), e=4, n=8, mat=JOINT)
    # four fixed spokes from the hub out to the blades; the rings turn over them on bearing blocks
    for q in range(4):
        a = SPOKE + 90 * q
        b.tube([polar(0.60, a, -0.12), polar(0.90, a, -0.13), polar(1.20, a, -0.09), polar(1.46, a, 0.13)],
               [(0.065, 0.045), (0.06, 0.04), (0.06, 0.04), (0.07, 0.045)], 'hull', metal(SILVER, SILVER_D), up=Z, e=4, n=8, mat=JOINT)
        block(b, polar(R_IN, a, -0.02), rdir(a + 90), 0.07, 0.07, 0.075, 'hull', metal(SILVER, GUNM))
        block(b, polar(R_OUT, a, -0.10), rdir(a + 90), 0.09, 0.09, 0.045, 'hull', metal(SILVER, GUNM))
    # outer ring (turns) and inner ring (turns the other way): silver on top, purple inside, four crystal blocks each
    for q in range(4):
        a0 = 90 * q
        arc(b, R_OUT, Z_OUT, a0, a0 + 90, (0.095, 0.075), 'ring', metal(inner=PURPLE), e=4, n=12, steps=14, caps=(False, False))
        arc(b, R_OUT - 0.098, Z_OUT, a0, a0 + 90, (0.012, 0.03), 'ring', VIOLET, e=3, n=6, steps=14, caps=(False, False), mat=GLOW)
        p = polar(R_OUT, a0, Z_OUT + 0.02)
        block(b, p, rdir(a0 + 90), 0.16, 0.13, 0.085, 'ring', metal(SILVER_L, SILVER))
        gem(b, p + Z * 0.087, Z, rdir(a0 + 90), 0.13, 0.085, 'ring', 'ring')
        a1 = 45 + 90 * q
        arc(b, R_IN, Z_IN, a1, a1 + 90, (0.065, 0.055), 'cage', metal(SILVER, SILVER_D, inner=PURPLE_L), e=4, n=10, steps=12, caps=(False, False))
        p = polar(R_IN, a1, Z_IN + 0.015)
        block(b, p, rdir(a1 + 90), 0.12, 0.10, 0.07, 'cage', metal(SILVER_L, SILVER_D))
        gem(b, p + Z * 0.072, Z, rdir(a1 + 90), 0.095, 0.065, 'cage', 'cage')

# ------------------------------------------------------------------ armour blades
A0, SWEEP, BL_L, BANK = -15.0, 112.0, 3.1, radians(36.0)   # angle of the first head, degrees a blade spans, its length, its outward tilt
B_W = [(0.0, 0.22), (0.07, 0.34), (0.5, 0.34), (0.85, 0.26), (1.0, 0.06)]     # half width along the blade
B_T = [(0.0, 0.14), (0.08, 0.17), (0.5, 0.15), (0.85, 0.11), (1.0, 0.05)]    # half thickness
bl_wid = lambda u: ky(B_W, min(1.0, max(0.0, u)))
bl_thk = lambda u: ky(B_T, min(1.0, max(0.0, u)))
bl_rad = lambda u: 1.56 + 0.20 * u * u          # the tail swings out past the next blade's head
bl_z = lambda u: 0.34 - 0.66 * u                # and sinks under it
HORN_HINGE, HORN_TIP, SWIRL = (1.40, 0.36), (0.57, 0.38), 24.0

def bl_pt(i, x, w, h):
    """A blade's own coordinates (x along it from the head, w outward across it, h out of its top face) to the world."""
    u = x / BL_L
    cb, sb = cos(BANK), sin(BANK)
    return polar(bl_rad(u) + w * cb + h * sb, A0 + 90 * i + SWEEP * u, bl_z(u) - w * sb + h * cb)

def bl_top(i, u, wn, lift=0.0):
    """Point on a blade's top face, its normal and its tangent along the blade."""
    f = lambda u_, wn_: bl_pt(i, u_ * BL_L, wn_ * bl_wid(u_), bl_thk(u_) + lift)
    du, dw = f(u + 0.01, wn) - f(u - 0.01, wn), f(u, wn + 0.05) - f(u, wn - 0.05)
    n = du.cross(dw).normalized()
    return f(u, wn), (n if n.z > 0 else -n), du.normalized()

def horn_pt(i, r, z):
    return polar(r, A0 + 90 * i + 9.0 + SWIRL * ss(HORN_HINGE[0], HORN_TIP[0], r) ** 1.3, z)

def blade_col(t, th, co):
    u = co.x / BL_L
    wn, hn = co.y / bl_wid(u), co.z / bl_thk(u)
    panel = 0.35 if u < 0.27 else 0.95 if u < 0.62 else 0.55
    c = mix(SILVER, SILVER_L, panel)
    c = mix(c, SILVER_D, 0.7 * max(ss(0.012, 0.004, abs(u - 0.27)), ss(0.012, 0.004, abs(u - 0.62))))
    c = mix(c, PURPLE, max(ss(-0.62, -0.70, wn), ss(0.84, 0.90, wn)))            # broad band inside, lip outside
    c = mix(c, mix(PURPLE, PURPLE_D, 0.45), ss(0.93, 0.97, abs(wn)) * ss(0.75, 0.4, hn))   # the tall side faces
    return mix(c, UNDER, ss(-0.55, -0.85, hn))

def blade(b, i):
    """One armour blade: a thick tilted slab that follows the rim from its tall head to a sinking, pointed tail,
    a big diamond in a raised frame on the head with a horn arching to the crystal, and a second diamond halfway."""
    name, hn_ = 'blade.%d' % i, 'horn.%d' % i
    K = A0 + 90 * i
    bone(name, polar(1.30, K + 6, 0.25), polar(1.56, K + 30, 0.25), 'hull')
    m0 = len(b.bm.verts)
    N = 36
    us = [j / N for j in range(N + 1)]
    b.tube([(u * BL_L, 0, 0) for u in us], [(bl_wid(u), bl_thk(u)) for u in us], name, blade_col, up=Z, e=4.0, n=24, capk=0.45)
    for v in list(b.bm.verts)[m0:]:
        v.co = bl_pt(i, v.co.x, -v.co.y, v.co.z)       # the tube's `side` axis is -Y
    # the big head diamond and the smaller one halfway, each in a raised silver frame on a plinth
    for g, u, wn, ln, wd in (('bgem.%d' % i, 0.135, 0.12, 0.31, 0.18), ('mgem.%d' % i, 0.56, 0.05, 0.25, 0.145)):
        p, n, tn = bl_top(i, u, wn, -0.01)
        bone(g, p, p + n * 0.12, name)
        block(b, p + n * 0.012, tn, ln * 1.05, wd * 1.2, 0.04, name, metal(SILVER_L, SILVER), up=n)
        gem(b, p + n * 0.05, n, tn, ln, wd, g, name, hk=2.0, fk=1.3)
    # the horn, hinged on the head so it can open like a petal
    P = lambda r, z: horn_pt(i, r, z)
    bone(hn_, P(*HORN_HINGE), P(0.95, 0.60), name)
    hp = [P(1.46, 0.36), P(1.26, 0.58), P(1.03, 0.68), P(0.83, 0.63), P(0.68, 0.51), P(*HORN_TIP)]
    hr = [(0.19, 0.09), (0.20, 0.10), (0.165, 0.09), (0.115, 0.07), (0.06, 0.045), (0.008, 0.008)]
    b.tube(hp, hr, hn_, lambda t, th, co: mix(mix(mix(SILVER, SILVER_L, ss(-0.1, 0.9, sin(th))), PURPLE, 0.9 * ss(0.3, 0.75, abs(cos(th))) * ss(0.95, 0.6, t) * ss(0.9, 0.3, sin(th))),
                                              mix(SILVER_D, PURPLE_D, 0.6), ss(-0.1, -0.6, sin(th))), up=Z, e=3.4, n=16, k=18, capk=0.6)

# ------------------------------------------------------------------ underside
NOZ_P = V((-0.74, 0.30, ZC - 0.43))      # a rear nozzle (left one)
GUN_P = V((0.62, 0.37, ZC - 0.45))       # a gun's pivot (left one)
GUN_D = V((1.0, 0.0, -0.20)).normalized()
MUZ = 1.32                               # pivot to muzzle

def build_under(b, s):
    b.side = s
    sfx = '.L' if s > 0 else '.R'
    # rear nozzle with its flame (a short stub at rest; the Walk clip stretches it)
    n0 = NOZ_P
    b.tube([n0 + X * 0.34, n0 + X * 0.22, n0 - X * 0.06, n0 - X * 0.09], [0.09, 0.135, 0.15, 0.125], 'hull',
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.5), PURPLE, ss(0.30, 0.38, t) * ss(0.62, 0.54, t)), n=14, capk=0.1, mat=JOINT)
    b.blob(n0 - X * 0.085, X * 0.02, 0.115, 0.115, 'hull', VIOLET, n=10, k=5, mat=GLOW)
    fl = 'flame' + sfx
    bone(fl, n0 - X * 0.08, n0 - X * 0.30, 'hull', s)
    b.tube([n0 - X * 0.08, n0 - X * 0.13, n0 - X * 0.20, n0 - X * 0.27], [0.10, 0.12, 0.09, 0.012], fl, VIOLET, n=12, k=9, mat=GLOW, capk=1.0)
    b.tube([n0 - X * 0.08, n0 - X * 0.12, n0 - X * 0.17, n0 - X * 0.22], [0.055, 0.07, 0.05, 0.008], fl, VCORE, n=8, k=7, mat=CORE, capk=1.0)
    # gun: mount on the hub, receiver, long barrel with a muzzle brake that shows under the front edge
    gn = 'gun' + sfx
    gd, g = GUN_D, GUN_P
    bone(gn, g, g + gd * 0.4, 'hull', s)
    b.tube([V((0.46, 0.30, ZC - 0.34)), g], [(0.09, 0.075), (0.075, 0.06)], 'hull', GUNM, up=gd, e=4, n=10, mat=JOINT)
    b.blob(g, Y * 0.125, 0.10, 0.10, gn, mix(GUNM, SILVER_D, 0.3), up=gd, n=12, k=6, mat=JOINT)
    b.tube([g - gd * 0.20, g - gd * 0.16, g + gd * 0.36, g + gd * 0.40], [(0.075, 0.08), (0.10, 0.115), (0.10, 0.115), (0.07, 0.075)], gn,
           lambda t, th, co: mix(mix(SILVER_D, GUNM, 0.35), PURPLE, ss(0.66, 0.72, t) * ss(0.90, 0.84, t)), e=5, n=14, capk=0.2, mat=JOINT)
    b.tube([g + gd * 0.38, g + gd * 1.12], [0.066, 0.060], gn, mix(GUNM, SILVER_D, 0.25), n=12, mat=JOINT)
    b.tube([g + gd * 0.62, g + gd * 0.64, g + gd * 0.70, g + gd * 0.72], [0.066, 0.08, 0.08, 0.066], gn, GUNM, n=12, mat=JOINT, capk=0.1)
    b.tube([g + gd * 1.04, g + gd * 1.07, g + gd * (MUZ - 0.04), g + gd * (MUZ - 0.01)], [0.07, 0.095, 0.095, 0.075], gn,
           lambda t, th, co: mix(GUNM, DARK, 0.5 * (sin(t * pi * 5) ** 2 > 0.5)), n=12, mat=JOINT, capk=0.1)
    b.blob(g + gd * (MUZ - 0.005), gd * 0.015, 0.045, 0.045, gn, DARK, n=8, k=4, mat=JOINT)
    # mark for the game: where the beam leaves and its direction
    bone('fx_muzzle' + sfx, g + gd * MUZ, g + gd * (MUZ + 0.1), gn, s)
    b.side = 1

def build(b):
    build_core(b)
    for i in range(4):
        blade(b, i)
    for s in (1, -1):
        build_under(b, s)

# ------------------------------------------------------------------ clips
NFRAMES, ATTACK_FRAMES = 48, 24
HH = V((0, 0, ZC))

def about(Rh, R):
    """World rotation that turns a child of the hull by R in the hull's own tilted frame."""
    return Rh @ R @ Rh.inverted()

def horn_rot(i, ang):
    """Opens a horn: its tip rises by `ang` radians about the hinge."""
    return Matrix.Rotation(ang, 4, rdir(A0 + 90 * i + 9.0 + 90))

def blade_fk(fk, Rh, i, swing, lift):
    """A blade's tail swings out by `swing` radians about its head (the shutter opens) and its horn lifts by `lift`."""
    B, C = Rz(-swing), horn_rot(i, lift)
    fk['blade.%d' % i] = (about(Rh, B),)
    fk['horn.%d' % i] = (about(Rh, B @ C @ B.inverted()),)

def walk(f):
    """Forward flight: nose tilted into the motion, a slow bob and conical wobble, the outer ring turning one
    quarter per loop and the inner one a quarter the other way, the crystal turning and bobbing in its collar, the
    shutter of blades breathing one after the other, horns lifting, rear flames stretched and flickering."""
    w = 2 * pi * (f % NFRAMES) / NFRAMES if f != NFRAMES else 2 * pi
    d = radians
    turn = pi / 2 * f / NFRAMES
    Rh = Rx(d(2.4) * sin(w + 0.6)) @ Ry(d(7.0 + 1.6 * cos(w + 0.6)))
    R3 = Rh.to_3x3()
    fk = {
        'hull': (Rh, (0.03 * sin(w - 0.8), 0, 0.07 * sin(w))),
        'ring': (about(Rh, Rz(turn)),),
        'cage': (about(Rh, Rz(-turn)),),
        'crystal': (about(Rh, Rz(-2 * turn)), R3 @ V((0, 0, 0.045 * sin(2 * w + 0.5)))),   # the facets repeat after half a turn
    }
    scales = {'crystal': 1 + 0.05 * sin(2 * w)}
    for i in range(4):
        ph = i * pi / 2
        blade_fk(fk, Rh, i, d(2.0 + 2.0 * sin(w - ph)), d(2.0 + 3.0 * sin(2 * w - ph)))
        scales['bgem.%d' % i] = 1 + 0.25 * sin(2 * w - ph)
        scales['mgem.%d' % i] = 1 + 0.22 * sin(2 * w + ph)
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (about(Rh, Ry(d(-5 + 3 * sin(2 * w + o)))),)
        fk['gun' + sfx] = (about(Rh, Ry(d(1.8) * sin(2 * w - 0.9 + o))),)
        scales['flame' + sfx] = 2.9 + 0.45 * sin(4 * w + o) + 0.2 * sin(6 * w + 2 * o)
    return fk, planted, scales

F_ON, F_OFF = 7, 19              # the beam is on between these pose frames (half a second)
OPEN = radians(34.0)             # how far the horns open
SWING = radians(8.0)             # how far the blades' tails swing out

def beam_state(f):
    """Attack pose at frame f: hull rotation and offset, how far the shutter is open (0..1), the crystal's stretch,
    each gun's world rotation and muzzle, the ground target, and whether the beam is on (0..1)."""
    d = radians
    dip = curve([(0, 0, 's'), (2, -0.22, 's'), (6.5, 1, 's'), (19, 1, 's'), (22, -0.06, 's'), (ATTACK_FRAMES, 0, 's')], f)
    on = curve([(F_ON - 0.5, 0, 's'), (F_ON + 0.5, 1, 's'), (F_OFF - 0.5, 1, 's'), (F_OFF + 0.5, 0, 's')], f)
    opened = curve([(0, 0, 's'), (1.5, -0.12, 's'), (6, 1, 'o'), (19, 1, 's'), (22.5, -0.05, 's'), (ATTACK_FRAMES, 0, 's')], f)
    charge = curve([(0, 0, 's'), (6, 1, 's'), (19, 1, 's'), (ATTACK_FRAMES, 0, 's')], f)
    Rh = Ry(d(9.0 * dip + 0.6 * on * sin(f * 2.4))) @ Rx(d(0.8) * on * sin(f * 1.7))
    off = V((0.05 * dip, 0, -0.08 * max(dip, 0.0) + 0.012 * on * sin(f * 3.1)))
    k = 1 + 0.12 * charge + 0.04 * on * sin(f * 2.9)
    R3 = Rh.to_3x3()
    to_world = lambda p: HH + off + R3 @ (V(p) - HH)
    g = min(1.0, max(0.0, (f - F_ON) / (F_OFF - F_ON)))
    G = V((2.45 + 0.30 * g, 0.0, 0.03))
    guns = {}
    for s in (1, -1):
        piv = to_world((GUN_P.x, s * GUN_P.y, GUN_P.z))
        d0 = R3 @ GUN_D
        q = Quaternion().slerp(d0.rotation_difference((G - piv).normalized()), charge)
        recoil = 1 - 0.05 * on * (0.5 + 0.5 * sin(f * 4.1 + s))
        guns[s] = (q.to_matrix().to_4x4(), piv + q @ d0 * MUZ * recoil, recoil)
    return dict(Rh=Rh, off=off, opened=opened, charge=charge, k=k, G=G, on=on, to_world=to_world, guns=guns)

def attack(f):
    """Prismatic Beam: the horns pinch and the nose lifts (0-2), then the shutter opens (horns rise like petals,
    blade tails swing out), the nose dips, the crystal swells and both guns swing down onto the target (2-6); two
    beams burn from the muzzles to one point on the ground ahead from 7 to 19, fed by four rays from the horn tips
    into the crystal, the hull trembling; then everything closes into the rest pose at 24 (the rings have turned
    whole quarters)."""
    st = beam_state(f)
    Rh = st['Rh']
    c = lambda keys: curve([(0, 0, 's')] + keys + [(ATTACK_FRAMES, 0, 's')], f)
    spin = curve([(0, 0, 's'), (ATTACK_FRAMES, 1, 's')], f)
    fk = {
        'hull': (Rh, st['off']),
        'ring': (about(Rh, Rz(pi / 2 * spin)),),
        'cage': (about(Rh, Rz(-pi / 2 * spin)),),
        'crystal': (about(Rh, Rz(pi * spin)), (0, 0, 0)),
    }
    scales = {'crystal': st['k']}
    for i in range(4):
        blade_fk(fk, Rh, i, SWING * st['opened'], OPEN * st['opened'])
        scales['bgem.%d' % i] = 1 + 0.45 * st['charge'] * (0.8 + 0.2 * sin(f * 2.1 + i))
        scales['mgem.%d' % i] = 1 + 0.35 * c([(3 + i, 0, 's'), (7, 1, 's'), (19, 1, 's')])
    for s, sfx in ((1, '.L'), (-1, '.R')):
        fk['gun' + sfx] = (st['guns'][s][0],)
        fk['flame' + sfx] = (about(Rh, Rz(0)),)
        scales['gun' + sfx] = st['guns'][s][2]
        scales['flame' + sfx] = 1 + 0.8 * st['charge'] + 0.2 * st['on'] * sin(f * 3.7 + s)
    return fk, planted, scales

def horn_tip(f, i):
    """World position of a horn's tip at pose frame f, and of the crystal's table."""
    st = beam_state(f)
    Hb, H, T = polar(1.30, A0 + 90 * i + 6, 0.25), horn_pt(i, *HORN_HINGE), horn_pt(i, *HORN_TIP)
    tip = H + horn_rot(i, OPEN * st['opened']).to_3x3() @ (T - H)
    tip = Hb + Rz(-SWING * st['opened']).to_3x3() @ (tip - Hb)
    top = V((0, 0, ZC + CR_GIRDLE + (CR_TOP - CR_GIRDLE) * st['k']))
    return st['to_world'](tip), st['to_world'](top)

def fx_trails():
    """Per gun: a glow that builds at the muzzle and a beam (a twisting sheath pair and a pale core, ribbons wound
    round the line to the ground); where the two beams meet, a spinning flare with sparks; and four thin rays from
    the horn tips into the crystal's table. Scene frame = pose frame + 1."""
    out = []
    on, off = F_ON + 1, F_OFF + 1

    def frame(f, s):
        st = beam_state(f - 1)
        M, G = st['guns'][s][1], st['G']
        ax = (G - M).normalized()
        p = ax.cross(Z).normalized()
        return M, G, ax, p, ax.cross(p)

    def flash(s, R, ph):
        def seg(f):
            M, G, ax, p, q = frame(f, s)
            a = 2 * pi * f / 3.0 + ph
            grow = min(1.0, max(0.10, (f - 3.5) / (on - 3.5)))
            return M, M + ax * 0.25 * R + (p * cos(a) + q * sin(a)) * R * grow
        return seg

    def helix(s, R, ph, flip):
        def seg(f):
            M, G, ax, p, q = frame(f, s)
            a = pi * f + ph            # half a turn per frame
            o = (p * cos(a) + q * sin(a)) * R
            return (G + o * 0.6, M + ax * 0.03 + o) if flip else (M + ax * 0.03 + o, G + o * 0.6)
        return seg
    for s in (1, -1):
        out.append(dict(seg=flash(s, 0.24, 0.4 * s), window=(4.5, off + 1.5), reach=1.0, fade=3.0, sparks=0.25, spark_size=1.0))
        out.append(dict(seg=flash(s, 0.12, 1.3), window=(4.5, off + 1.5), reach=1.0, fade=2.0, sparks=0, color=VCORE))
        out.append(dict(seg=helix(s, 0.10, 0.0, True), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(s, 0.10, pi, False), window=(on, off), reach=1.0, fade=1.7, sparks=0))
        out.append(dict(seg=helix(s, 0.045, 0.7, True), window=(on, off), reach=1.0, fade=1.5, sparks=0, color=VCORE))

    def flare(f, R=0.42, ph=0.0, up=0.22):
        G = beam_state(f - 1)['G']
        a = 2 * pi * f / 1.25 + ph
        return G, G + V((cos(a) * R, sin(a) * R, up * R + 0.02))
    out.append(dict(seg=flare, window=(on, off + 1.0), reach=1.0, fade=2.2, sparks=0.11, spark_size=1.6))
    out.append(dict(seg=lambda f: flare(f, 0.22, 2.0, 0.9), window=(on, off + 1.0), reach=1.0, fade=1.8, sparks=0, color=VCORE))

    def ray(i, ph):
        def seg(f):
            tip, top = horn_tip(f - 1, i)
            ax = (top - tip).normalized()
            p = ax.cross(Z).normalized()
            q = ax.cross(p)
            a = pi * f + ph
            o = (p * cos(a) + q * sin(a)) * 0.028
            return tip + o, top + o * 0.5
        return seg
    for i in range(4):
        out.append(dict(seg=ray(i, i * 0.8), window=(on - 2, off), reach=1.0, fade=1.6, sparks=0, color=PINK))
    return out

def violet_bloom(path):
    """The kit's bloom, limited to very bright saturated violet pixels (the beam, its flares and the lights): the
    stock one also blooms the sun's highlights on the pale silver hull."""
    import numpy as np
    from PIL import Image, ImageFilter
    a = np.asarray(Image.open(path).convert('RGB')).astype(np.float32) / 255
    mx, mn = a.max(2, keepdims=True), a.min(2, keepdims=True)
    bright = a * np.clip((mx - 0.84) / 0.16, 0, 1) * np.clip(((mx - mn) / np.maximum(mx, 1e-3) - 0.22) / 0.2, 0, 1)
    bright = bright * ((a[:, :, 2:3] > a[:, :, 1:2] * 1.18) & (a[:, :, 0:1] > a[:, :, 1:2] * 1.04))
    b = Image.fromarray((bright * 255).astype(np.uint8))
    glow = sum(np.asarray(b.filter(ImageFilter.GaussianBlur(r))).astype(np.float32) / 255 * k for r, k in ((5, 0.5), (16, 0.6), (40, 0.5)))
    Image.fromarray((np.clip(a + glow, 0, 1) * 255).astype(np.uint8)).save(path)

unitkit.bloom = violet_bloom

# ------------------------------------------------------------------ Idle
IDLE_FRAMES = 48

def idle(f):
    """Hover loop from and to the rest pose: the ship bobs and rocks in a figure of eight, the outer ring turns one
    quarter and the inner one a quarter the other way (Walk's speed), the crystal turns and bobs in its collar and pulses,
    the four horns lift like petals one after the other with their blades swinging out and their gems flaring,
    the guns nod in turn and the rear flames puff."""
    w = 2 * pi * f / IDLE_FRAMES
    d = radians
    Rh = Rx(d(4.0) * sin(w)) @ Ry(d(3.0) * sin(2 * w))
    R3 = Rh.to_3x3()
    puff = 0.5 - 0.5 * cos(2 * w)
    fk = {
        'hull': (Rh, (0, 0, 0.10 * sin(w))),
        'ring': (about(Rh, Rz(w / 4)),),
        'cage': (about(Rh, Rz(-w / 4)),),
        'crystal': (about(Rh, Rz(-w)), R3 @ V((0, 0, 0.06 * sin(2 * w)))),
    }
    scales = {'crystal': 1 + 0.07 * sin(2 * w)}
    for i in range(4):
        c = 8 + 10 * i
        op = curve([(0, 0, 's'), (c - 7, 0, 's'), (c, 1, 's'), (c + 7, 0, 's'), (IDLE_FRAMES, 0, 's')], f)
        blade_fk(fk, Rh, i, d(5.0) * op, d(18.0) * op)
        scales['bgem.%d' % i] = 1 + 0.40 * op
        scales['mgem.%d' % i] = 1 + 0.25 * puff
    for s, sfx in ((1, '.L'), (-1, '.R')):
        o = 0.0 if s > 0 else 1.7
        fk['flame' + sfx] = (about(Rh, Ry(d(4.0) * osc(2 * w, o))),)
        fk['gun' + sfx] = (about(Rh, Ry(d(6.0) * s * sin(w))),)
        scales['gun' + sfx] = 1.0
        scales['flame' + sfx] = 1 + 0.70 * puff + 0.10 * osc(4 * w, o)
    return fk, planted, scales

UNIT = dict(
    slug='prismatic_saucer',
    keyframe='/home/cl/scratch/media-pipeline/raw/keyframes_g3/prismatic_saucer_idle.png',
    describe='a deep, layered hovering alien warship: a domed centre holding a big glowing faceted violet crystal in a raised silver collar, two concentric silver rings round it with open gaps, four thick white-silver armour blades with broad violet edge bands that overlap like a camera shutter, each with a silver horn arching to the crystal and violet diamond crystals in raised silver frames, and a dark grey machine base underneath with a round engine pod and two gun barrels under the front edge',
    paint_style='polished white-silver armour plates with fine panel lines, soft brushed shading and broad violet-purple edge bands, violet side faces on the thick blades, silver rings with purple inner faces, dark gunmetal grey machine base, engine pod, spokes and gun barrels, violet diamond crystals in bevelled silver frames, and a pale violet central crystal.',
    build=build,
    materials=MATS,
    legs=[],
    frame=((0.05, 0.0, 1.8), 3.4),
    clips={'Walk': dict(frames=NFRAMES, pose=walk, loop=True, travel=3.0),
           'Attack': dict(frames=ATTACK_FRAMES, pose=attack),
           'Idle': dict(frames=IDLE_FRAMES, pose=idle, loop=True)},
    fx=dict(clip='Attack', color=L(0.68, 0.32, 0.98), trails=fx_trails()),
)
run(UNIT, __file__)
