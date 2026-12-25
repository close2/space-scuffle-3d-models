"""Flow paints the edge-on cape of the side_body view as a wide flowing cloth, which throws the kit's bounding-box fit
off by 20 % in x. This greys out what lies behind the render's silhouette width (measured from the front edge), so
the fit aligns the body. Input flow/paint_side_body_orig.png, output flow/paint_side_body.png."""
import numpy as np
from PIL import Image, ImageFilter
ref = np.asarray(Image.open('paint/mask_side_body.png').convert('L')) > 127
im = Image.open('flow/paint_side_body_orig.png').convert('RGB')
a = np.asarray(im.resize(ref.shape[::-1], Image.LANCZOS)).astype(np.int16)
fg = Image.fromarray(((np.abs(a - 128).max(axis=2) > 24) * 255).astype(np.uint8))
fg = np.asarray(fg.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.MinFilter(13)).filter(ImageFilter.MaxFilter(5))) > 127
def bbox(m):
    ys, xs = np.nonzero(m)
    return np.percentile(xs, 0.2), np.percentile(ys, 0.2), np.percentile(xs, 99.8), np.percentile(ys, 99.8)
rx0, ry0, rx1, ry1 = bbox(ref)
px0, py0, px1, py1 = bbox(fg)
sy = (py1 - py0) / (ry1 - ry0)
cut = px1 - (rx1 - rx0) * sy
print('ref', rx0, rx1, 'paint', px0, px1, 'sy', sy, 'cut at', cut)
k = im.width / ref.shape[1]
out = np.asarray(im).copy()
out[:, :int(round((cut - 3) * k))] = 128
Image.fromarray(out).save('flow/paint_side_body.png')
