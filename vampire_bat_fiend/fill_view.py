"""Paint pass helper for this unit only: Flow draws tattered wing edges and holes, so the bake would put backdrop grey
on the membranes. This fits a paint picture onto its reference silhouette exactly as unitkit.load_painted does, then
fills the backdrop pixels inside the silhouette (border-connected grey, and enclosed islands of exact backdrop grey)
with the nearest painted colours and rewrites flow/paint_<view>.png. The original is kept as paint/orig_<view>.png.
Usage: python3 fill_view.py front top"""
import sys, os, shutil
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
for view in sys.argv[1:]:
    src, keep = os.path.join(D, 'flow', 'paint_%s.png' % view), os.path.join(D, 'paint', 'orig_%s.png' % view)
    if not os.path.exists(keep):
        shutil.copy(src, keep)
    ref = Image.open(os.path.join(D, 'paint', 'mask_%s.png' % view)).convert('L')
    im = Image.open(keep).convert('RGB').resize(ref.size, Image.LANCZOS)
    a = np.asarray(im).astype(np.int16)
    fg = Image.fromarray(((np.abs(a - 128).max(axis=2) > 24) * 255).astype(np.uint8))
    fgk = fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))

    def bbox(m):
        ys, xs = np.nonzero(np.asarray(m) > 127)
        return np.percentile(xs, 0.2), np.percentile(ys, 0.2), np.percentile(xs, 99.8), np.percentile(ys, 99.8)
    rx0, ry0, rx1, ry1 = bbox(ref)
    px0, py0, px1, py1 = bbox(fgk)
    sx, sy = (px1 - px0) / (rx1 - rx0), (py1 - py0) / (ry1 - ry0)
    coef = (sx, 0, px0 - sx * rx0, 0, sy, py0 - sy * ry0)
    im = im.transform(ref.size, Image.AFFINE, coef, Image.BICUBIC, fillcolor=(128, 128, 128))
    a = np.asarray(im).astype(np.float32)
    dev = np.abs(a - 128).max(axis=2)
    near = Image.fromarray(((dev <= 24) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    for xy in ((0, 0), (ref.size[0] - 1, 0), (0, ref.size[1] - 1), (ref.size[0] - 1, ref.size[1] - 1)):
        ImageDraw.floodfill(near, xy, 100)
    back = np.asarray(near) == 100
    exact = dev <= 9                           # enclosed holes: blobs of exact backdrop grey at least 9 px across
    seed = np.asarray(Image.fromarray((exact * 255).astype(np.uint8)).filter(ImageFilter.MinFilter(9))) > 127
    for _ in range(40):                        # grow the seeds back over the rest of their blob
        g = seed.copy()
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            g |= np.roll(seed, (dy, dx), (0, 1))
        seed = g & (dev <= 16)
    back |= seed
    mask = np.asarray(ref) > 127
    print('%s: backdrop pixels inside the silhouette: %d of %d' % (view, (back & mask).sum(), mask.sum()))
    known = ~(np.asarray(Image.fromarray((back * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 127)
    col = a * known[:, :, None]
    for _ in range(160):
        if not (mask & ~known).any():
            break
        s = np.zeros_like(col); nn = np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            s += np.roll(col, (dy, dx), (0, 1)); nn += np.roll(known, (dy, dx), (0, 1))
        new = ~known & (nn > 0)
        col[new] = s[new] / nn[new][:, None]
        known = known | new
    grow = np.asarray(ref.filter(ImageFilter.MaxFilter(7))) > 127
    out = np.where((grow & known)[:, :, None], col, 128.0)
    Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(src)
