"""Helpers for the parts a hatching unit reveals (used by this directory's unit.py; the same file lies in the
other hatch units of this round):
  tuck           packs new charts into free room of charts the painted atlas already has, so nothing else moves
  install        writes the atlas texels of the materials no paint view sees, from functions of the rest position
  probe          renders single frames of a clip (probe=Hatch:12,16,22) to ~/scratch/tmp for a quick look
  noise, sm, lerp  numpy helpers for the texel functions (colours are linear RGB)"""
import os
import numpy as np
import bpy
import unitkit
from unitkit import ARGS

def noise(P, seed, freq):
    """Smooth 3D value noise, about -0.7..0.7, at the points P (n, 3)."""
    G = np.random.RandomState(seed).uniform(-1, 1, (32, 32, 32)).astype(np.float32)
    Q = np.asarray(P, np.float32) * freq + 100.0
    i = np.floor(Q).astype(int)
    f = Q - i
    f = f * f * (3 - 2 * f)
    out = np.zeros(len(Q), np.float32)
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (f[:, 0] if dx else 1 - f[:, 0]) * (f[:, 1] if dy else 1 - f[:, 1]) * (f[:, 2] if dz else 1 - f[:, 2])
                out += w * G[(i[:, 0] + dx) % 32, (i[:, 1] + dy) % 32, (i[:, 2] + dz) % 32]
    return out

def sm(e0, e1, x):
    t = np.clip((np.asarray(x, np.float32) - e0) / (e1 - e0), 0, 1)
    return t * t * (3 - 2 * t)

def lerp(a, b, f):
    """a (n, 3) toward colour b (3,) or (n, 3) by f (n,) or a number."""
    f = np.broadcast_to(np.asarray(f, np.float32), (len(a),))
    return a + (np.asarray(b, np.float32) - a) * f[:, None]

def flat(c, n):
    return np.tile(np.asarray(c, np.float32), (n, 1))

def veins(P, seed, freq, width, warp=0.07):
    """0..1 mask of thin branching lines: the zero crossings of a warped noise."""
    w = np.stack([noise(P, seed + k, freq * 1.6) for k in range(3)], 1) * warp
    return np.exp(-(noise(P + w, seed + 3, freq) / width) ** 2)

def tuck(b, n0, rooms, gap=0.012):
    """Moves the faces of the charts b.charts[n0:] into free room of older charts and deletes those charts, so the
    shelf packing of the atlas stays as it was when the paint was baked. rooms: [(chart, (x, y, w, h)), ...], the
    rectangles in the host chart's own units; they are filled in order at one common scale, which is returned.
    n0 may also be the list of the charts to move. A room (None, rect, k) from free_rooms is empty atlas space."""
    moved = b.charts[n0:] if isinstance(n0, int) else list(n0)
    new = sorted(moved, key=lambda c: -c[1])

    def place(s):
        out, ri = [], 0
        x = y = shelf = 0.0
        for c in new:
            w, h = c[0] * s + gap, c[1] * s + gap
            while True:
                if ri >= len(rooms):
                    return None
                R = rooms[ri][1]
                if w > R[2] or h > R[3]:
                    ri, x, y, shelf = ri + 1, 0.0, 0.0, 0.0
                    continue
                if x + w > R[2]:
                    x, y, shelf = 0.0, y + shelf, 0.0
                if y + h > R[3]:
                    ri, x, y, shelf = ri + 1, 0.0, 0.0, 0.0
                    continue
                break
            out.append((c, ri, R[0] + x + gap / 2, R[1] + y + gap / 2))
            x += w
            shelf = max(shelf, h)
        return out
    lo, hi = 0.0, 1.0
    best = None
    for _ in range(24):
        s = (lo + hi) / 2
        p = place(s)
        if p:
            best, lo = (s, p), s
        else:
            hi = s
    assert best, 'tuck: the new charts do not fit'
    s, p = best
    for c, ri, ox, oy in p:
        k = rooms[ri][2] if rooms[ri][0] is None else 1.0     # free atlas space: final coordinates, not packed again
        for f in c[2]:
            for lp in f.loops:
                u = lp[b.auv].uv
                lp[b.auv].uv = ((ox + u.x * s) * k, (oy + u.y * s) * k)
        if rooms[ri][0] is not None:
            rooms[ri][0][2].extend(c[2])
    ids = {id(c) for c in moved}
    b.charts[:] = [c for c in b.charts if id(c) not in ids]
    print('UNIT tucked %d charts at scale %.2f' % (len(new), s), flush=True)
    return s

def free_rooms(b, skip=()):
    """Empty rectangles of the atlas as the kit will pack it (Builder.pack_atlas) without the charts in `skip`:
    the right end of every shelf and the strip above the last one, largest first, as rooms for tuck."""
    ch = [c for c in b.charts if not any(c is x for x in skip)]
    side = sum(w * h for w, h, _ in ch) ** 0.5 * 1.12
    gap = side * 0.004
    x = y = shelf = 0.0
    shelves = []
    for c in sorted(ch, key=lambda c: -c[1]):
        if x + c[0] + gap > side:
            shelves.append((y, shelf, x))
            x, y, shelf = 0.0, y + shelf + gap, 0.0
        x += c[0] + gap
        shelf = max(shelf, c[1])
    shelves.append((y, shelf, x))
    top = y + shelf + 2 * gap
    full = max(side + gap, top)
    k = 1.0 / full
    rooms = [(None, (xe + 2 * gap, sy + gap, full - xe - 4 * gap, sh), k) for sy, sh, xe in shelves if full - xe > 8 * gap and sh > 4 * gap]
    if full - top > 6 * gap:
        rooms.append((None, (gap, top + gap, full - 3 * gap, full - top - 3 * gap), k))
    return sorted(rooms, key=lambda r: -r[1][2] * r[1][3])

OLD = None   # during a texel function: the baked colours (linear) of the texels it is asked for

def inside_texels(ob, fns, extra=None, R=2048):
    """Repaints the atlas texels of the materials in fns = {material index: fn(P, col, vid, X) -> linear rgb (n, 3)
    or None}. P: rest position, col: vertex colour, vid: first vertex index of the texel's triangle (tells the
    parts of one material apart), X: the per-vertex array `extra` (n vertices, 3) interpolated, or None."""
    from PIL import Image
    me = ob.data
    me.calc_loop_triangles()
    T = len(me.loop_triangles)
    tl = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tl = tl.reshape(T, 3)
    tv = np.zeros(T * 3, np.int32); me.loop_triangles.foreach_get('vertices', tv); tv = tv.reshape(T, 3)
    tm = np.zeros(T, np.int32); me.loop_triangles.foreach_get('material_index', tm)
    co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); co = co.reshape(-1, 3)
    ua = np.zeros(len(me.loops) * 2, np.float32); me.uv_layers['Atlas'].data.foreach_get('uv', ua); ua = ua.reshape(-1, 2)
    vc = np.zeros(len(me.vertices) * 4, np.float32); me.color_attributes['Col'].data.foreach_get('color', vc)
    vc = vc.reshape(-1, 4)[:, :3]
    ex = None if extra is None else np.asarray(extra, np.float32)
    pos = np.zeros((R, R, 3), np.float32); col = np.zeros((R, R, 3), np.float32)
    xx = np.zeros((R, R, 3), np.float32)
    mat = np.full((R, R), -1, np.int8); vid = np.zeros((R, R), np.int32)
    for t in range(T):          # the kit's rasterisation (bake_atlas), so the texels are the same ones
        p = ua[tl[t]] * R
        x0, y0 = np.floor(p.min(0)).astype(int) - 1
        x1, y1 = np.ceil(p.max(0)).astype(int) + 1
        x0, y0, x1, y1 = max(x0, 0), max(y0, 0), min(x1, R - 1), min(y1, R - 1)
        (a0, a1), (b0, b1), (c0, c1) = p
        den = (b1 - c1) * (a0 - c0) + (c0 - b0) * (a1 - c1)
        if abs(den) < 1e-9 or x1 < x0 or y1 < y0:
            continue
        X_, Y_ = np.meshgrid(np.arange(x0, x1 + 1) + 0.5, np.arange(y0, y1 + 1) + 0.5)
        w0 = ((b1 - c1) * (X_ - c0) + (c0 - b0) * (Y_ - c1)) / den
        w1 = ((c1 - a1) * (X_ - c0) + (a0 - c0) * (Y_ - c1)) / den
        w2 = 1 - w0 - w1
        m = (w0 >= -0.3) & (w1 >= -0.3) & (w2 >= -0.3)
        m &= ((w0 >= 0) & (w1 >= 0) & (w2 >= 0)) | (mat[y0:y1 + 1, x0:x1 + 1] < 0)
        if not m.any():
            continue
        ys, xs = np.nonzero(m)
        ys += y0; xs += x0
        W = np.stack([w0[m], w1[m], w2[m]], 1)
        pos[ys, xs] = W @ co[tv[t]]
        col[ys, xs] = W @ vc[tv[t]]
        if ex is not None:
            xx[ys, xs] = W @ ex[tv[t]]
        mat[ys, xs] = tm[t]
        vid[ys, xs] = tv[t][0]
    global OLD
    path = os.path.join(unitkit.OUT, 'tex', 'atlas.png')
    base = os.path.join(unitkit.OUT, 'tex', 'atlas_base.png')   # the atlas as baked, so a repaint starts from it again
    if not os.path.exists(base):
        Image.open(path).save(base)
    out = ((np.asarray(Image.open(base).convert('RGB')).astype(np.float32) / 255) ** 2.2)[::-1].copy()
    n = 0
    touched = np.zeros((R, R), bool)
    for mi, fn in fns.items():
        sel = mat == mi
        if not sel.any():
            continue
        OLD = out[sel]
        c = fn(pos[sel], col[sel], vid[sel], xx[sel] if ex is not None else None)
        if c is None:
            continue
        if isinstance(c, tuple):        # (rgb, mask): only part of the material's texels is rewritten
            c, keep = c
            ys, xs = np.nonzero(sel)
            out[ys[keep], xs[keep]] = np.clip(c[keep], 0, 1)
            touched[ys[keep], xs[keep]] = True
            n += int(keep.sum())
        else:
            out[sel] = np.clip(c, 0, 1)
            touched |= sel
            n += int(sel.sum())
    # grow the rewritten islands into the empty texels around them, as the kit does (other islands stay as baked)
    filled = mat >= 0
    reach = touched.copy()
    for _ in range(8):
        f = reach.astype(np.float32)
        acc = np.zeros_like(out); cnt = np.zeros_like(f)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            acc += np.roll(out * f[..., None], (dy, dx), (0, 1)); cnt += np.roll(f, (dy, dx), (0, 1))
        grow = ~filled & ~reach & (cnt > 0)
        out[grow] = acc[grow] / cnt[grow][:, None]
        reach = reach | grow
    Image.fromarray((np.clip(out, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[::-1]).save(path)
    print('PAINT inside: %d texels' % n, flush=True)

def install(fns, extra=None):
    """Hooks the texel functions into the kit: after every `bake`, and on its own with the argument `repaint`.
    extra: None or a function returning the per-vertex array for inside_texels (called after the build)."""
    _bake, _use = unitkit.bake_atlas, unitkit.use_atlas

    def bake_atlas(ob, R=2048):
        _bake(ob, R)
        base = os.path.join(unitkit.OUT, 'tex', 'atlas_base.png')
        if os.path.exists(base):
            os.remove(base)
        inside_texels(ob, fns, extra() if extra else None, R)

    def use_atlas(ob):
        if 'repaint' in ARGS and 'bake' not in ARGS:
            inside_texels(ob, fns, extra() if extra else None)
        _use(ob)
    unitkit.bake_atlas, unitkit.use_atlas = bake_atlas, use_atlas

def probe(unit):
    """probe=Clip:f1,f2,...  renders those pose frames from the game camera (540 px, effect and bloom as in the
    clip) and joins them into ~/scratch/tmp/<slug>_probe_<Clip>.jpg. Call after run()."""
    for a in [a[6:] for a in ARGS if a.startswith('probe=')]:
        name, fs = a.split(':')
        sc = bpy.context.scene
        arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
        cam = sc.camera
        c = unitkit.CLIPS[name]
        unitkit.play(arm, name)
        s0 = cam.data.ortho_scale
        cam.data.ortho_scale = s0 * (1.0 if c['loop'] else 1.18)
        fx = unit.get('fx')
        fxs = fx if isinstance(fx, list) else [fx] if fx else []
        glow = any(s['clip'] == name for s in fxs)
        colls = [k for k in bpy.data.collections if k.name.startswith('FX')]
        for k, s in zip(colls, [s for s in fxs if s['clip'] in unitkit.CLIPS]):
            k.hide_render = s['clip'] != name
        sc.render.resolution_x = sc.render.resolution_y = 540
        sc.cycles.samples = 24
        out = os.path.expanduser('~/scratch/tmp')
        paths = []
        for f in [int(x) for x in fs.split(',')]:
            sc.frame_set(f + 1)
            p = os.path.join(out, '%s_probe_%s_%02d.png' % (unit['slug'], name, f))
            sc.render.filepath = p
            bpy.ops.render.render(write_still=True)
            if glow:
                unitkit.bloom(p)
            paths.append(p)
        unitkit.strip(paths, os.path.join(out, '%s_probe_%s.jpg' % (unit['slug'], name)), 540, 4)
        for k in colls:
            k.hide_render = True
        cam.data.ortho_scale = s0
