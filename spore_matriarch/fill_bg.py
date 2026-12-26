"""Paint pass helper: where the model's silhouette reaches past Flow's painted outline (pod rims, wing tips), the bake
would project the flat grey backdrop. This fits the paint-over onto the render's silhouette exactly as
unitkit.load_painted does, then spreads the subject's edge colours into the backdrop, only inside the render's
silhouette, so the kit's own fit is unchanged. Usage: python3 fill_bg.py top side ...; originals go to paint/orig/."""
import sys, os, shutil
import numpy as np
from PIL import Image, ImageFilter

OUT = os.path.dirname(os.path.abspath(__file__))

def fill(name, grow=40):
    src = os.path.join(OUT, 'flow', 'paint_%s.png' % name)
    keep = os.path.join(OUT, 'paint', 'orig', 'paint_%s.png' % name)
    os.makedirs(os.path.dirname(keep), exist_ok=True)
    if not os.path.exists(keep):
        shutil.copy(src, keep)
    ref = Image.open(os.path.join(OUT, 'paint', 'mask_%s.png' % name)).convert('L')
    im = Image.open(keep).convert('RGB').resize(ref.size, Image.LANCZOS)
    a = np.asarray(im).astype(np.int16)
    raw = (np.abs(a - 128).max(axis=2) > 24).astype(np.uint8) * 255
    fg = Image.fromarray(raw).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))

    def bbox(m):
        ys, xs = np.nonzero(np.asarray(m) > 127)
        return np.percentile(xs, 0.2), np.percentile(ys, 0.2), np.percentile(xs, 99.8), np.percentile(ys, 99.8)
    rx0, ry0, rx1, ry1 = bbox(ref)
    px0, py0, px1, py1 = bbox(fg)
    sx, sy = (px1 - px0) / (rx1 - rx0), (py1 - py0) / (ry1 - ry0)
    coef = (sx, 0, px0 - sx * rx0, 0, sy, py0 - sy * ry0)
    im = im.transform(ref.size, Image.AFFINE, coef, Image.BICUBIC, fillcolor=(128, 128, 128))
    fg = fg.transform(ref.size, Image.AFFINE, coef, Image.BILINEAR)
    # paint that is certainly subject: the fitted foreground, shrunk so the outline's blend into grey is left out
    known = np.asarray(fg.filter(ImageFilter.MinFilter(5))) > 127
    inref = np.asarray(ref) > 127
    out = np.asarray(im).astype(np.float32)
    res = out.copy()
    for _ in range(grow):
        acc = np.zeros_like(out); n = np.zeros(known.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            k = np.roll(known, (dy, dx), (0, 1))
            acc += np.roll(out, (dy, dx), (0, 1)) * k[..., None]; n += k
        new = ~known & (n > 0)
        out[new] = acc[new] / n[new][:, None]
        known = known | new
        put = new & inref
        res[put] = out[put]
    Image.fromarray(res.clip(0, 255).astype(np.uint8)).save(src)
    print('filled', name, 'scale %.3f %.3f' % (sx, sy))

for p in sys.argv[1:]:
    fill(p)
