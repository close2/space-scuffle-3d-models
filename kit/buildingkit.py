"""buildingkit: what buildings need on top of unitkit. A building lives in ~/scratch/blender/buildings/<slug>/ and
its unit.py does `from buildingkit import *` and ends with `run(UNIT, __file__)`; the kit scripts take the path
as the slug: `kit/unit.sh buildings/<slug> stills`, `kit/flow.sh buildings/<slug> paint`.

Differences from a unit:
- 1 unit = 1 metre = 1 map cell; the footprint is centred on the origin and stands on z = 0.
- Paint views: top, front, side (mirrored onto both flanks) and an added 'back' (job key paint_back).
- Clips: `Idle` (loop) and `Construct` (ends in the pose Idle starts in: wrap it with `settle`); no Walk, no
  Attack. A clip's scales may be a tuple
  (x, y, z) in bone axes (y along the bone) besides the kit's volume-preserving stretch factor: hide a part with
  (0.01, 0.01, 0.01) about a bone head that lies inside another part, or let it rise from below the ground.
- `lathe` makes hard-edged revolved and polygonal solids (plinths, rings, wall sectors); `box`, `cyl`, `rivet` and
  `lamp` are the machine parts of the mechanical units."""
import json
from math import hypot
from mathutils import Quaternion
from unitkit import *
import unitkit

I4 = Matrix.Identity(4)

def P(r, a, z):
    """Point at radius r, angle a (radians from +X toward +Y) and height z."""
    return V((r * cos(a), r * sin(a), z))

def lathe(b, prof, bone, color, n=32, a0=0.0, a1=None, sides=0, mat=0):
    """Revolves the closed cross-section prof [(r, z), ...] about the Z axis from angle a0 to a1 (default: all the
    way round) in n columns; every edge of the cross-section stays sharp. sides > 0 makes a regular polygon
    instead: r is then the apothem, the corners lie at a0 + i * 2 pi / sides, n is a multiple of sides and the
    faces are flat. color is a linear RGB tuple or fn(t along the cross-section, angle, position)."""
    full = a1 is None
    a1 = a0 + 2 * pi if full else a1
    m, cols = len(prof), n if full else n + 1
    cf = color if callable(color) else (lambda t, th, co: color)
    per = [0.0]
    for i in range(m):
        (r0, z0), (r1, z1) = prof[i], prof[(i + 1) % m]
        per.append(per[-1] + hypot(r1 - r0, z1 - z0))
    rmax = max(r for r, _ in prof)
    W = (a1 - a0) * rmax

    def at(r, z, j):
        if not sides:
            return P(r, a0 + (a1 - a0) * j / n, z)
        sub = n // sides
        s, u = divmod(j, sub)
        k = r / cos(pi / sides)
        c = P(k, a0 + 2 * pi * s / sides, z).lerp(P(k, a0 + 2 * pi * (s + 1) / sides, z), u / sub)
        return c
    b.charts.append([W, per[-1], []])
    vs = []
    for i, (r, z) in enumerate(prof):
        row = []
        for j in range(cols):
            co = at(r, z, j)
            row.append(b.vert(co, cf(per[i] / per[-1], atan2(co.y, co.x), co), bone, per[i] / per[-1]))
        vs.append(row)
    for i in range(m):
        i1 = (i + 1) % m
        for j in range(n):
            j1 = (j + 1) % cols
            uv = ((j / n * W, per[i]), ((j + 1) / n * W, per[i]), ((j + 1) / n * W, per[i + 1]), (j / n * W, per[i + 1]))
            b.face((vs[i][j], vs[i][j1], vs[i1][j1], vs[i1][j]), uv, mat, uv)
            b.charts[-1][2][-1].smooth = not sides
            b.bm.edges.get((vs[i][j], vs[i][j1])).smooth = False
    if not full:   # close the two cut ends
        rmin, zmin = min(r for r, _ in prof), min(z for _, z in prof)
        for j in (0, n):
            b.charts.append([rmax - rmin, max(z for _, z in prof) - zmin, []])
            uv = [(r - rmin, z - zmin) for r, z in prof]
            b.face([vs[i][j] for i in range(m)], uv, mat, uv)
            b.charts[-1][2][-1].smooth = False

def edge(c, r, e0=0.75):
    """Plate colour c with a worn border of colour r across the plate and at its ends."""
    return lambda t, th, co: mix(c, r, max(ss(e0, 0.98, abs(cos(th))), ss(0.42, 0.5, abs(t - 0.5))))

def box(b, p0, p1, a, c, bone, color, up, e=6, n=16, mat=0, k=2, bev=0.22, bend=0.0, caps=(True, True)):
    """A rounded-edge slab from p0 to p1: a across, c along `up`, flat bevelled ends."""
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(min(a, c) * bev, ln * 0.3)
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    rad = [(a - bl, c - bl * min(1, c / a))] + [(a, c)] * k + [(a - bl, c - bl * min(1, c / a))]
    b.tube([p0.lerp(p1, t) for t in ts], rad, bone, color, n=n, up=up, e=e, mat=mat, capk=0.03, bend=bend, caps=caps)

def cyl(b, p0, p1, r, bone, color, up, n=14, mat=0, rings=0, k=2, bev=0.15):
    """A cylinder with flat ends and optional raised rings."""
    mod = (lambda t, th: 1 + 0.07 * ss(0.55, 0.9, sin(t * pi * rings) ** 2)) if rings else None
    p0, p1 = V(p0), V(p1)
    ln = (p1 - p0).length
    bl = min(r * bev, ln * 0.3)
    k = max(k, rings * 6 + 1) if rings else k
    ts = [0.0] + [bl / ln + (1 - 2 * bl / ln) * i / (k - 1) for i in range(k)] + [1.0]
    b.tube([p0.lerp(p1, t) for t in ts], [r - bl] + [r] * k + [r - bl], bone, color, n=n, up=up, mat=mat, capk=0.03, mod=mod)

def rivet(b, p, nrm, bone, r, color, mat=0):
    """A round bolt head lying on a surface with the given normal."""
    nrm = V(nrm).normalized()
    b.blob(V(p), nrm.orthogonal().normalized() * r, r, r * 0.7, bone, color, up=nrm, n=6, k=4, mat=mat)

def lamp(b, p, nrm, r, bone, lens_bone, hood, glow_mat, mat=0):
    """A round glowing lens (on lens_bone, so that a clip can sink it into the housing to switch it off) in a
    housing of colour `hood`."""
    nrm = V(nrm).normalized()
    ax = nrm.orthogonal().normalized()
    cyl(b, V(p) - nrm * r * 1.6, V(p) + nrm * r * 0.25, r * 1.5, bone, hood, ax, n=12, mat=mat)
    b.blob(V(p) + nrm * r * 0.3, ax * r, r, r * 0.5, lens_bone, (0, 0, 0), up=nrm, n=12, k=6, mat=glow_mat)

# ------------------------------------------------------------------ the fourth paint view
_set_views, _write_jobs = unitkit.set_views, unitkit.write_jobs

def set_views(ob, limb_bones):
    _set_views(ob, limb_bones)
    right, up, cr_, cu, W, _, _ = VIEWS['front']
    VIEWS['back'] = (-right, up, -cr_, cu, W, False, False)

def write_jobs(unit):
    back = VIEWS.pop('back')
    _write_jobs(unit)
    VIEWS['back'] = back
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    front = jobs['paint_front']
    jobs['paint_back'] = {'ref': [os.path.join(unitkit.OUT, 'paint', 'ref_back.png'), front['ref'][1]],
                          'prompt': front['prompt'].replace('an exact front view', 'an exact rear view, seen from directly behind')
                          .replace('Flat even #808080', 'This is the back of the building: paint only what the render shows there. Flat even #808080')}
    for n, note in unit.get('paint_notes', {}).items():   # optional {view: sentence} against parts Flow invents in that view
        jobs['paint_' + n]['prompt'] = jobs['paint_' + n]['prompt'].replace('Flat even #808080', note + ' Flat even #808080')
    json.dump(jobs, open(path, 'w'), indent=1)


# ------------------------------------------------------------------ opt-in helpers of the buildings improvement round
# Nothing below runs unless a unit.py asks for it: UNIT['trim_paint'], UNIT['after_bake'], UNIT['paint_split'], or a
# direct call of tunnel() in build(). See "Building helpers" in README.md.
HOLE = (L(0.07, 0.035, 0.025), L(0.30, 0.11, 0.03), L(0.62, 0.27, 0.04), L(1.0, 0.72, 0.18), L(1.0, 0.90, 0.42))
AMBER = (L(0.46, 0.16, 0.02), L(0.96, 0.58, 0.07), L(1.0, 0.88, 0.40))
_LUMA = (0.30, 0.59, 0.11)

def hole_ramp(f, colors=HOLE):
    """Linear RGB of a glowing hole at depth f = 0 (rim, in daylight: dark brown) .. 1 (yellow-hot far end); the
    ramp of behemoth_den_dome. Use it for vertex colours of an unpainted emissive material (paint=False, emit 0.25
    to 0.32)."""
    c = mix(colors[0], colors[1], ss(0.15, 0.42, f))        # the sun reaches the first third: it stays dark
    c = mix(c, colors[2], ss(0.36, 0.64, f))
    return mix(mix(c, colors[3], ss(0.58, 0.86, f)), colors[4], ss(0.82, 1.0, f))

def tunnel(b, mouth, axis, w, h, depth, bone, mat, rings=14, arch=13, floor=5, narrow=0.42, rise=0.22, bend=0.10,
           colors=HOLE):
    """A recessed tunnel with real depth, for a cave or burrow mouth that would otherwise be a flat glowing panel:
    a ribbed D-shaped tube (arch plus floor) from the point `mouth` (middle of the opening on its floor, world
    space) along the horizontal unit vector `axis` (pointing into the building) for `depth` metres. w is the
    opening's half width, h its height; the tube narrows by `narrow`, its floor rises by rise * depth and it bends
    sideways by bend * depth, so the game camera sees wall all the way and never a flat end. Vertex colours run
    from dark brown at the rim to yellow-hot at the far end (hole_ramp) with darker ribs; `mat` should be an
    unpainted emissive material. The opening in the building's own surface and its lip are the caller's; set the
    first ring a little behind the surface. Faces look inward. 1 chart, rings * (arch + floor) + 1 vertices."""
    mouth, out = V(mouth), -V(axis).normalized()
    T = Z.cross(out)
    n = arch + floor

    def ring(i):
        f = i / (rings - 1)
        rib = (0.085 if i % 2 else -0.04) if 0 < i < rings - 1 else 0.0
        ww, hh = w * (1 - narrow * f ** 1.3) * (1 + rib), h * (1 - narrow * f ** 1.2) * (1 + rib)
        uc, zf = bend * depth * f * f, rise * depth * f * f + 0.05 * depth * f
        pts = []
        for j in range(arch):
            ph = pi * j / (arch - 1)
            pts.append((uc + ww * cos(ph) * (1 + 0.04 * sin(2 * ph + 0.9 * i)), zf + hh * sin(ph) ** 0.8))
        for j in range(floor):
            pts.append((uc - ww + 2 * ww * (j + 1) / (floor + 1), zf - 0.004 * sin(pi * (j + 1) / (floor + 1))))
        x = -depth * f ** 0.9
        return [mouth + out * (x + (0.02 * sin(3 * j + 1.3 * i) if i else 0.0)) + T * u + Z * z for j, (u, z) in enumerate(pts)]

    def col(i, j):
        f = i / (rings - 1)
        c = hole_ramp(max(0.0, min(1.0, f * 1.05 - (0.06 if j >= arch else 0.0))), colors)
        cell = (0.6 if i % 2 == 0 else 0.0) + (0.25 if j % 2 == 0 and j < arch else 0.0)
        return mix(c, mix(colors[0], colors[1], f), cell * (1 - 0.55 * f))
    rows = [ring(i) for i in range(rings)]
    per = [0.0]
    for i in range(1, rings):
        per.append(per[-1] + (rows[i][arch // 2] - rows[i - 1][arch // 2]).length)
    W = 2 * (w + h)
    b.charts.append([W, per[-1] + 0.2, []])
    vs = [[b.vert(p, col(i, j), bone, i / (rings - 1)) for j, p in enumerate(row)] for i, row in enumerate(rows)]
    for i in range(rings - 1):
        for j in range(n):
            j1 = (j + 1) % n
            uv = (((j + 1) / n * W, per[i]), (j / n * W, per[i]), (j / n * W, per[i + 1]), ((j + 1) / n * W, per[i + 1]))
            b.face((vs[i][j1], vs[i][j], vs[i + 1][j], vs[i + 1][j1]), uv, mat, uv)
    c = V((0, 0, 0))
    for p in rows[-1]:
        c += p
    pv = b.vert(c / n + out * -0.05 * depth, colors[4], bone, 1.0)
    for j in range(n):
        uv = (((j + 1) / n * W, per[-1]), (j / n * W, per[-1]), ((j + 0.5) / n * W, per[-1] + 0.18))
        b.face((vs[-1][(j + 1) % n], vs[-1][j], pv), uv, mat, uv)

def trim_paintings(views=None, widen=9, fill=None, out=None):
    """Before a bake: cuts each Flow picture flow/paint_<view>.png to the render's outline paint/mask_<view>.png
    (widened by `widen` pixels): everything outside becomes backdrop grey. Flow's glow halos, cast shadows and
    added ground otherwise change the picture's outline, and the kit fits a picture to the render by the bounding
    box of that outline, so the whole painting lands shifted or scaled. fill = {view: (r, g, b) 0..255} also paints
    areas inside the outline that Flow left as backdrop (an unpainted slab in a top view) in that colour.
    Idempotent; rewrites the pictures in place. UNIT['trim_paint'] = True (or a dict of these arguments) runs it
    before every bake. Returns the number of pictures it changed."""
    import numpy as np
    from PIL import Image, ImageFilter
    out, fill, changed = out or unitkit.OUT, fill or {}, 0
    names = views or [f[6:-4] for f in sorted(os.listdir(os.path.join(out, 'flow'))) if f.startswith('paint_') and f.endswith('.png')]
    for v in names:
        pp, mp = os.path.join(out, 'flow', 'paint_%s.png' % v), os.path.join(out, 'paint', 'mask_%s.png' % v)
        if not (os.path.exists(pp) and os.path.exists(mp)):
            continue
        im = Image.open(pp).convert('RGB')
        mask = Image.open(mp).convert('L').resize(im.size, Image.NEAREST)
        a0 = np.asarray(im)
        a = a0.copy()
        a[np.asarray(mask.filter(ImageFilter.MaxFilter(widen // 2 * 2 + 1))) < 128] = 128
        if v in fill:
            fg = Image.fromarray(((np.abs(a.astype(np.int16) - 128).max(axis=2) > 24) * 255).astype(np.uint8))
            fg = fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))
            a[(np.asarray(mask) > 127) & (np.asarray(fg) < 128)] = fill[v]
        if (a != a0).any():
            Image.fromarray(a).save(pp)
            changed += 1
            print('PAINT trim %s: %d pixels' % (v, int((a != a0).any(axis=2).sum())), flush=True)
    return changed

def _cells(P, cell, seed=0):
    """Cellular noise at the points P (n x 3, metres): distances F1, F2 to the two nearest feature points, in
    units of `cell` (one jittered point per cube of that edge). F2 - F1 is 0 on a seam between two cells."""
    import numpy as np
    q = np.asarray(P, np.float64) / cell
    base = np.floor(q).astype(np.int64)
    f1 = np.full(len(q), 9.0); f2 = f1.copy()
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                c = base + (dx, dy, dz)
                hsh = (c[:, 0] * 73856093) ^ (c[:, 1] * 19349663) ^ (c[:, 2] * 83492791) ^ (seed * 40503 + 977)
                jit = []
                for _ in range(3):
                    hsh = (hsh * 1103515245 + 12345) & 0x7FFFFFFF
                    jit.append(((hsh >> 8) & 0xFFFF) / 65536.0)
                d = np.linalg.norm(c + np.stack(jit, 1) - q, axis=1)
                f2 = np.where(d < f1, f1, np.minimum(f2, d))
                f1 = np.minimum(f1, d)
    return f1, f2

def _ramp(colors, t):
    """Piecewise-linear ramp through `colors` (linear RGB) at t (array 0..1) -> n x 3."""
    import numpy as np
    cs = np.asarray(colors, np.float64)
    x = np.clip(t, 0, 1) * (len(cs) - 1)
    i = np.minimum(x.astype(int), len(cs) - 2)
    return cs[i] + (cs[i + 1] - cs[i]) * (x - i)[:, None]

class Atlas:
    """The baked tex/atlas.png with the mesh's atlas layout, for changes after the bake. Colours here are sRGB
    0..1 (a factor 0.68 is what the per-building workarounds used on the 8-bit values); positions are metres in
    the rest pose. Masks are float arrays 0..1 the size of the atlas, from sel(); combine them with * (and),
    np.maximum (or) and 1 - m (not). Rows run top to bottom as in the picture. Get one through UNIT['after_bake']
    = fn(atlas): it is loaded after every bake and saved when fn returns."""

    def __init__(self, ob, path=None):
        import numpy as np
        from PIL import Image
        self.ob, self.path = ob, path or os.path.join(unitkit.OUT, 'tex', 'atlas.png')
        self.a = np.asarray(Image.open(self.path).convert('RGB')).astype(np.float32) / 255.0
        self.R = self.a.shape[0]
        me = ob.data
        names = [g.name for g in ob.vertex_groups]
        self._bone = [names[max(v.groups, key=lambda g: g.weight).group] if v.groups else '' for v in me.vertices]
        self._cover = self._raster(me.polygons)

    def _raster(self, polys):
        import numpy as np
        from PIL import Image, ImageDraw
        im = Image.new('L', (self.R, self.R), 0)
        dr = ImageDraw.Draw(im)
        uv = self.ob.data.uv_layers['Atlas'].data
        for p in polys:
            dr.polygon([(uv[l].uv.x * self.R, (1 - uv[l].uv.y) * self.R) for l in p.loop_indices], fill=255, outline=255)
        return np.asarray(im) > 0

    def faces(self, mat=None, bone=None, where=None):
        """The polygons of material index `mat` (an index or several), bound to a bone whose name starts with
        `bone` (a prefix or a tuple of them; a part is what was built on one bone), and for which
        where(centre, normal) is true (rest pose, metres). None: no condition."""
        mats = None if mat is None else ({mat} if isinstance(mat, int) else set(mat))
        out = []
        for p in self.ob.data.polygons:
            if mats is not None and p.material_index not in mats:
                continue
            if bone is not None and not self._bone[p.vertices[0]].startswith(bone):
                continue
            if where is not None and not where(p.center, p.normal):
                continue
            out.append(p)
        return out

    def sel(self, mat=None, bone=None, where=None, hue=None, sat=None, val=None, fn=None, soft=0.0, margin=8):
        """A mask of texels. mat, bone, where: as faces(); with none of them, every texel. Then by colour: hue =
        (from, to) in degrees (red 0, yellow 60, green 120, blue 240; from > to wraps through red), sat and val =
        (from, to) in 0..1, each edge softened over `soft`; fn(r, g, b) -> mask or bool array for anything else
        (red glow on stone: lambda r, g, b: (r > 1.35 * g + 0.04) & (r > 1.6 * b)). The face selection reaches
        `margin` texels into the empty atlas round its islands, so that no pale seam is left."""
        import numpy as np
        from PIL import Image, ImageFilter
        if mat is None and bone is None and where is None:
            m = np.ones((self.R, self.R), np.float32)
        else:
            own = self._raster(self.faces(mat, bone, where))
            grown = np.asarray(Image.fromarray(own.astype(np.uint8) * 255).filter(ImageFilter.MaxFilter(2 * margin + 1))) > 0
            m = (own | (grown & ~self._cover)).astype(np.float32)
        if hue is not None or sat is not None or val is not None:
            r, g, b_ = self.a[..., 0], self.a[..., 1], self.a[..., 2]
            mx, mn = self.a.max(axis=2), self.a.min(axis=2)
            d = np.maximum(mx - mn, 1e-6)
            h = np.where(mx == r, ((g - b_) / d) % 6, np.where(mx == g, (b_ - r) / d + 2, (r - g) / d + 4)) * 60.0
            band = lambda x, lo, hi, e: np.clip((x - lo) / e + 1, 0, 1) * np.clip((hi - x) / e + 1, 0, 1) if e > 0 else ((x >= lo) & (x <= hi))
            if hue is not None:
                lo, hi = hue
                hh = (h - lo) % 360.0
                m = m * band(hh, 0.0, (hi - lo) % 360.0, soft * 360.0) * (mx - mn > 0.02)
            if sat is not None:
                m = m * band(d / np.maximum(mx, 1e-6), sat[0], sat[1], soft)
            if val is not None:
                m = m * band(mx, val[0], val[1], soft)
        if fn is not None:
            m = m * np.asarray(fn(self.a[..., 0], self.a[..., 1], self.a[..., 2]), np.float32)
        return m.astype(np.float32)

    def _luma(self):
        return (self.a * _LUMA).sum(axis=2, keepdims=True)

    def mul(self, m, k):
        """Multiplies the masked texels by k (a number or (r, g, b)): plain darkening or a colour cast."""
        import numpy as np
        self.a *= 1 + m[..., None] * (np.asarray(k, np.float32) - 1)

    def gamma(self, m, g):
        """Raises the masked texels to the power g: g > 1 darkens the middle tones and keeps highlights and worn
        edges, which holds the painted contrast better than mul on pale paint."""
        self.a += m[..., None] * (self.a ** g - self.a)

    def saturate(self, m, k):
        """Scales the colourfulness of the masked texels about their brightness (0: grey, 1: as is, 1.5: richer)."""
        import numpy as np
        y = self._luma()
        self.a += m[..., None] * (np.clip(y + (self.a - y) * k, 0, 1) - self.a)

    def toward(self, m, rgb, amount=1.0, keep_value=False):
        """Pulls the masked texels toward the sRGB colour rgb by `amount`. keep_value: the target takes each
        texel's own brightness, so only hue and saturation move (a tint); otherwise brightness moves too."""
        import numpy as np
        t = np.asarray(rgb, np.float32) * np.ones_like(self.a)
        if keep_value:
            t = np.clip(t * (self._luma() / max(float(np.dot(rgb, _LUMA)), 1e-3)), 0, 1)
        self.a += (m * amount)[..., None] * (t - self.a)

    def tint(self, m, rgb, amount=0.5):
        """toward() with keep_value: moves hue and saturation toward rgb, brightness stays."""
        self.toward(m, rgb, amount, True)

    def grey(self, m, amount=1.0, weights=(0.12, 0.38, 0.50)):
        """Replaces the masked texels by a neutral grey of their weighted brightness. The default weights nearly
        ignore red: a red glow halo on stone becomes the stone's own dark grey, not a light one."""
        import numpy as np
        v = (self.a * np.asarray(weights, np.float32)).sum(axis=2, keepdims=True) * np.asarray((1.0, 1.0, 1.06), np.float32)
        self.a += (m * amount)[..., None] * (np.clip(v, 0, 1) - self.a)

    def points(self, mat=None, bone=None, where=None):
        """The texels inside the selected faces with their place on the model: (rows, columns, positions n x 3,
        normals n x 3), rest pose."""
        import numpy as np
        me, R = self.ob.data, self.R
        uvl = me.uv_layers['Atlas'].data
        me.calc_loop_triangles()
        polys = self.faces(mat, bone, where)
        keep = {p.index for p in polys}
        self._own = self._raster(polys)
        ys_, xs_, Ps, Ns = [], [], [], []
        seen = np.zeros((R, R), bool)
        tris = [t for t in me.loop_triangles if t.polygon_index in keep]
        for t, tol in [(t, -0.02) for t in tris] + [(t, -0.5) for t in tris]:   # second round: the seam margin
            p = np.array([(uvl[l].uv.x * R, uvl[l].uv.y * R) for l in t.loops])
            x0, y0 = np.maximum(np.floor(p.min(0)).astype(int) - 1, 0)
            x1, y1 = np.minimum(np.ceil(p.max(0)).astype(int) + 1, R - 1)
            (a0, a1), (b0, b1), (c0, c1) = p
            den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
            if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
                continue
            X, Y = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
            w0 = ((b1 - c1) * (X - c0) + (c0 - b0) * (Y - c1)) / den
            w1 = ((c1 - a1) * (X - c0) + (a0 - c0) * (Y - c1)) / den
            w2 = 1 - w0 - w1
            rows = R - 1 - (np.arange(y0, y1 + 1))
            m = (w0 >= tol) & (w1 >= tol) & (w2 >= tol) & ~seen[rows][:, x0:x1 + 1]
            if tol < -0.1:
                m &= self._own[rows][:, x0:x1 + 1]
            if not m.any():
                continue
            iy, ix = np.nonzero(m)
            Wt = np.stack([w0[m], w1[m], w2[m]], 1)
            co = np.array([me.vertices[v].co for v in t.vertices])
            nr = np.array([me.vertices[v].normal for v in t.vertices])
            seen[rows[iy], ix + x0] = True
            ys_.append(rows[iy]); xs_.append(ix + x0); Ps.append(Wt @ co); Ns.append(Wt @ nr)
        if not Ps:
            return np.zeros(0, int), np.zeros(0, int), np.zeros((0, 3)), np.zeros((0, 3))
        return np.concatenate(ys_), np.concatenate(xs_), np.concatenate(Ps), np.concatenate(Ns)

    def write(self, ys, xs, lin):
        """Sets the texels (rows, columns) to the linear RGB colours lin (n x 3, as the kit's L() makes them) and
        spreads them into the empty atlas next to them."""
        import numpy as np
        self.a[ys, xs] = np.clip(lin, 0, 1) ** (1 / 2.2)
        done = np.zeros((self.R, self.R), bool); done[ys, xs] = True
        for _ in range(8):
            f = done.astype(np.float32)
            s = np.zeros_like(self.a); c = np.zeros_like(f)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                s += np.roll(self.a * f[..., None], (dy, dx), (0, 1)); c += np.roll(f, (dy, dx), (0, 1))
            grow = ~done & ~self._cover & (c > 0)
            if getattr(self, '_own', None) is not None:
                grow |= ~done & self._own & (c > 0)
            self.a[grow] = s[grow] / c[grow][:, None]
            done |= grow

    def save(self):
        import numpy as np
        from PIL import Image
        Image.fromarray((np.clip(self.a, 0, 1) * 255 + 0.5).astype(np.uint8)).save(self.path)

def hole_glow(atlas, axis, mat=None, bone=None, where=None, mouth=None, depth=None, radius=None, colors=HOLE, cell=0.0, seam=0.45, seed=0):
    """Repaints the faces of a hole's inside (selected as in Atlas.faces; normally the unpainted emissive cave
    material) with a gradient by real depth: dark brown at the rim, orange, yellow-hot at the far end. mouth: a
    point in the middle of the opening (world space, metres), axis: direction into the hole, depth: metres from
    the mouth to the far end; left out, they are taken from the selected faces (their outermost point and their
    extent along the axis, the axis running through their middle). radius: the opening's half size; given, the gradient is also radial (walls stay
    darker than the core seen through the middle). cell > 0 adds honeycomb cells of that size in metres with
    seams darkened by `seam`. For a hole that exists as geometry; a flat panel needs tunnel() first."""
    import numpy as np
    ys, xs, P, _ = atlas.points(mat, bone, where)
    if not len(P):
        return 0
    ax = np.array(V(axis).normalized())
    if mouth is None:
        along = P @ ax
        mouth = P.mean(axis=0) + ax * (np.percentile(along, 1) - along.mean())
    rel = P - np.array(mouth)
    depth = depth or float(np.percentile(rel @ ax, 99))
    f = np.clip(rel @ ax / depth, 0, 1)
    if radius:
        rr = np.linalg.norm(rel - np.outer(rel @ ax, ax), axis=1) / radius
        f = f * (1 - 0.45 * np.clip(rr, 0, 1) ** 2)
    stops = [hole_ramp(i / 16, colors) for i in range(17)]
    c = _ramp(stops, f)
    if cell > 0:
        f1, f2 = _cells(P, cell, seed)
        edge = np.clip((f2 - f1) / 0.22, 0, 1)
        core = np.clip(1 - f1 / 0.55, 0, 1)
        dark = _ramp(stops, f * 0.45)
        k = (seam * (1 - edge) * (0.35 + 0.65 * f))[:, None]
        c = c * (1 - k) + dark * k
        c = c * (1 + 0.22 * core * f)[:, None]
    atlas.write(ys, xs, c)
    print('PAINT hole: %d texels' % len(P), flush=True)
    return len(P)

def amber_cells(atlas, mat=None, bone=None, where=None, cell=0.12, seam=0.5, glint=0.7, colors=AMBER, seed=0):
    """Repaints amber (selected as in Atlas.faces; normally its unpainted emissive material) so that it reads as
    translucent honey and not as an opaque orange blob: the tones the faces have now (dark at the rim, light on
    top) are kept as the large gradient and sent through the ramp colors = (dark seam, honey, light core); on top
    come cells of `cell` metres with seams darkened by `seam` and bright centres, and small near-white glints in
    the brightest cells. The game shows atlas colour times light plus one emission strength per material, so the
    depth has to be in the texels: keep the material's emit moderate (0.15 to 0.25), more washes the cells out."""
    import numpy as np
    ys, xs, P, N = atlas.points(mat, bone, where)
    if not len(P):
        return 0
    y = (atlas.a[ys, xs] ** 2.2 * _LUMA).sum(axis=1)
    lo, hi = np.percentile(y, 3), np.percentile(y, 97)
    g = np.clip((y - lo) / max(hi - lo, 1e-4), 0, 1)
    f1, f2 = _cells(P, cell, seed)
    edge = np.clip((f2 - f1) / 0.16, 0, 1)
    core = np.clip(1 - f1 / 0.7, 0, 1) ** 1.5
    tone = np.clip(0.12 + 0.38 * g + 0.50 * core * (0.40 + 0.60 * g), 0, 1)
    c = _ramp(colors, tone)
    k = (seam * (1 - edge) ** 1.5)[:, None]
    c = c * (1 - k) + np.asarray(colors[0]) * 0.8 * k
    f1b, _ = _cells(P + 0.37 * cell, cell * 1.3, seed + 5)
    spot = np.clip((0.13 - f1b) / 0.05, 0, 1) * np.clip((N[:, 2] + 0.2) / 0.6, 0, 1) * glint
    c = c + (np.array((1.0, 0.95, 0.78)) - c) * spot[:, None]
    atlas.write(ys, xs, c)
    print('PAINT amber: %d texels' % len(P), flush=True)
    return len(P)

def _xyz(k):
    """A clip scale as (x, y, z): the kit's stretch factor k along the bone becomes its volume-preserving tuple."""
    return tuple(k) if isinstance(k, tuple) else (1 / sqrt(k), k, 1 / sqrt(k))

def settle(construct, idle, frames, n=8):
    """Wraps a Construct pose function so that the clip ends exactly in the pose Idle starts in (the game switches
    from Construct to Idle; glbcheck tests it). Over the last n frames every bone whose pose at idle(0) differs
    from construct(frames) gets that difference eased in on top of what Construct does: rotation and offset are
    added, scales are multiplied (so a part never turns inside out). Bones that already agree keep the values of
    construct untouched. Use: 'Construct': dict(frames=CONSTRUCT, pose=settle(construct, idle, CONSTRUCT))."""
    fk1, _, sc1 = construct(frames)
    fk0, _, sc0 = idle(0)

    def rt(fk, b):
        R, T = (tuple(fk.get(b, (I4,))) + ((0, 0, 0),))[:2]
        return R, V(T)
    dfk, dsc = {}, {}
    for b in set(fk0) | set(fk1):
        (R0, T0), (R1, T1) = rt(fk0, b), rt(fk1, b)
        q = (R0 @ R1.inverted()).to_quaternion()
        if abs(q.w) < 1 - 1e-9 or (T0 - T1).length > 1e-7:
            dfk[b] = (q, T0 - T1)
    for b in set(sc0) | set(sc1):
        k0, k1 = _xyz(sc0.get(b, 1.0)), _xyz(sc1.get(b, 1.0))
        if max(abs(x - y) for x, y in zip(k0, k1)) > 1e-7:
            dsc[b] = tuple(x / y for x, y in zip(k0, k1))

    def pose(f):
        fk, foot, sc = construct(f)
        if f <= frames - n or not (dfk or dsc):
            return fk, foot, sc
        fk, sc = dict(fk), dict(sc)
        w = (f - (frames - n)) / n
        w = w * w * (3 - 2 * w)
        for b, (q, dT) in dfk.items():
            if f >= frames:
                fk[b] = fk0.get(b, (I4,))
                if len(fk[b]) < 2 and (b in fk1 and len(fk1[b]) > 1):
                    fk[b] = (fk[b][0], (0, 0, 0))
                continue
            R, T = rt(fk, b)
            Rw = Quaternion().slerp(q, w).to_matrix().to_4x4()
            fk[b] = (Rw @ R, tuple(T + dT * w)) if (dT.length > 1e-7 or len(fk.get(b, ())) > 1) else (Rw @ R,)
        for b, r in dsc.items():
            k = _xyz(sc.get(b, 1.0))
            sc[b] = _xyz(sc0.get(b, 1.0)) if f >= frames else tuple(x * y ** w for x, y in zip(k, r))
        return fk, foot, sc
    return pose

def split_views(parts=2, overlap=0.12):
    """Replaces every upright paint view (up axis = Z) by `parts` views stacked along the height, each framed on
    its own slice, so that a tall narrow building fills the 16:9 paint frame instead of a thin strip in its
    middle. Slices overlap by `overlap` of their height and fade into each other in the bake. Views that would
    not gain at least a quarter in scale stay whole. Names: <view>_1 (lowest) .. <view>_<parts>."""
    out = {}
    unitkit.VIEW_FADE.clear()
    for name, (right, up, cr_, cu, W, mirror, body) in list(VIEWS.items()):
        H = W / 1.1 * 9 / 16                 # the height the kit framed (or less, when the width decided)
        h = H / parts * (1 + overlap)
        w2 = h * 16 / 9
        if abs(up.z) < 0.5 or w2 > W / 1.25:
            out[name] = VIEWS[name]
            continue
        for i in range(parts):
            c = cu - H / 2 + H * (i + 0.5) / parts
            n = '%s_%d' % (name, i + 1)
            out[n] = (right, up, cr_, c, w2, mirror, body)
            fade = overlap / (1 + overlap)       # the share of the frame that the neighbour also shows
            unitkit.VIEW_FADE[n] = (fade if i > 0 else 0.0, fade if i < parts - 1 else 0.0)
    VIEWS.clear()
    VIEWS.update(out)

def _split_jobs(unit, inner):
    """write_jobs for split views: the whole-view jobs are written as always, then copied per slice."""
    parts = {}
    for n in [n for n in VIEWS if n in unitkit.VIEW_FADE]:
        parts.setdefault(n.rsplit('_', 1)[0], []).append((n, VIEWS.pop(n)))
    for base, ps in parts.items():
        VIEWS[base] = ps[0][1]
    inner(unit)
    path = os.path.join(unitkit.OUT, 'flow', 'jobs_paint.json')
    jobs = json.load(open(path))
    for base, ps in parts.items():
        del VIEWS[base]
        whole = jobs.pop('paint_' + base)
        for i, (n, v) in enumerate(ps):
            VIEWS[n] = v
            where = 'lowest' if i == 0 else 'topmost' if i == len(ps) - 1 else 'middle'
            note = ('The render shows only the %s part of a tall building, cut off by the picture\'s edge: paint exactly this part at exactly '
                    'this size and do not draw the rest of the building. ' % where)
            jobs['paint_' + n] = {'ref': [whole['ref'][0].replace('ref_%s.png' % base, 'ref_%s.png' % n)] + whole['ref'][1:],
                                  'prompt': whole['prompt'].replace('Flat even #808080', note + 'Flat even #808080')}
    json.dump(jobs, open(path, 'w'), indent=1)

def run(unit, file):
    """unitkit.run with the building's paint views. Optional keys of the unit, all off by default:
      trim_paint   True or a dict of trim_paintings' arguments: cut the Flow pictures to the render outline before a bake
      after_bake   fn(atlas: Atlas), called after every bake; the atlas is saved afterwards
      paint_split  n: split the upright paint views into n stacked slices (tall narrow buildings; see split_views)"""
    sv, wj = set_views, write_jobs          # as a unit.py may have replaced them
    if unit.get('paint_split'):
        def sv(ob, limb_bones, _sv=sv):
            _sv(ob, limb_bones)
            split_views(unit['paint_split'])
        def wj(u, _wj=wj):
            _split_jobs(u, _wj)
    unitkit.set_views, unitkit.write_jobs = sv, wj
    if unit.get('trim_paint') or unit.get('after_bake'):
        inner = unitkit.bake_atlas
        def bake_atlas(ob, R=2048):
            if unit.get('trim_paint'):
                trim_paintings(**(unit['trim_paint'] if isinstance(unit['trim_paint'], dict) else {}))
            inner(ob, R)
            if unit.get('after_bake'):
                at = Atlas(ob)
                unit['after_bake'](at)
                at.save()
        unitkit.bake_atlas = bake_atlas
    unitkit.run(unit, file)
