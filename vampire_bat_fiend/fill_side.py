"""Paint pass helper for this unit only: Flow's side paint-over shrank the wing's trailing edge and shifted the limbs
a little (silhouette overlap 0.80), so the bake put backdrop grey on the model there. This fits the picture onto the
reference silhouette exactly as unitkit.load_painted does, then fills the backdrop pixels inside the silhouette with
the nearest painted colours and writes flow/paint_side.png (backdrop outside the silhouette is exact #808080).
Usage: python3 fill_side.py paint/old_side_try1.png"""
import sys, os
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

D = os.path.dirname(os.path.abspath(__file__))
ref = Image.open(os.path.join(D, 'paint', 'mask_side.png')).convert('L')
im = Image.open(os.path.join(D, sys.argv[1])).convert('RGB').resize(ref.size, Image.LANCZOS)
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

# backdrop = near-grey pixels connected to the picture's border (grey steel inside the figure is kept)
near = Image.fromarray(((np.abs(a - 128).max(axis=2) <= 24) * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
for xy in ((0, 0), (ref.size[0] - 1, 0), (0, ref.size[1] - 1), (ref.size[0] - 1, ref.size[1] - 1)):
    ImageDraw.floodfill(near, xy, 100)
back = np.asarray(near) == 100
mask = np.asarray(ref) > 127
print('backdrop pixels inside the silhouette: %d of %d' % ((back & mask).sum(), mask.sum()))

# drop the dark outline that borders the backdrop, so the fill continues the paint and not the outline
known = ~(np.asarray(Image.fromarray((back * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(13))) > 127)
col = a * known[:, :, None]
for _ in range(120):                       # grow the painted colours into the backdrop, one pixel per pass
    if not (mask & ~known).any():
        break
    s = np.zeros_like(col); n = np.zeros(known.shape, np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        s += np.roll(col, (dy, dx), (0, 1)); n += np.roll(known, (dy, dx), (0, 1))
    new = ~known & (n > 0)
    col[new] = s[new] / n[new][:, None]
    known = known | new
grow = np.asarray(ref.filter(ImageFilter.MaxFilter(7))) > 127
out = np.where((grow & known)[:, :, None], col, 128.0)
Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)).save(os.path.join(D, 'flow', 'paint_side.png'))
