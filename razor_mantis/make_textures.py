"""Turns the Flow pictures in flow/ into the model's texture set in tex/.

Each tileable picture becomes a colour-neutral detail map (divided by its mean colour, so it can be
multiplied with the model's vertex colours), mirrored 2x2 so it repeats without a seam, plus a
tangent-space normal map derived from its luminance.
"""
import os, sys
import numpy as np
from PIL import Image, ImageFilter
D = os.path.dirname(os.path.abspath(__file__))
os.makedirs(D + '/tex', exist_ok=True)

def normal_from(h, strength, wrap=True):
    mode = 'wrap' if wrap else 'edge'
    p = np.pad(h, 1, mode=mode)
    dx = (p[1:-1, 2:] - p[1:-1, :-2]) * strength
    dy = (p[2:, 1:-1] - p[:-2, 1:-1]) * strength
    n = np.dstack([-dx, dy, np.ones_like(h)])
    n /= np.linalg.norm(n, axis=2, keepdims=True)
    return Image.fromarray(((n * 0.5 + 0.5) * 255).astype(np.uint8))

def make(name, tile, size, strength, gain=0.9, contrast=1.0, blur=1.2, crop=1.0):
    im = Image.open(f'{D}/flow/tex_{name}.png').convert('RGB')
    w, h = im.size
    if tile:
        c = int(h * crop)
        im = im.crop(((w - c) // 2, (h - c) // 2, (w + c) // 2, (h + c) // 2)).resize((size, size), Image.LANCZOS)
    else:
        im = im.resize((size, size // 2), Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255
    a = a ** 2.2
    a = a / a.reshape(-1, 3).mean(0)
    a = 1 + (a - 1) * contrast
    a = np.clip(a * gain, 0, 1) ** (1 / 2.2)
    if tile:
        a = np.block([[[a], [a[:, ::-1]]], [[a[::-1]], [a[::-1, ::-1]]]])
    out = Image.fromarray((a * 255).astype(np.uint8))
    out.save(f'{D}/tex/{name}_detail.png')
    lum = np.asarray(out.convert('L').filter(ImageFilter.GaussianBlur(blur))).astype(np.float32) / 255
    normal_from(lum, strength, wrap=tile).save(f'{D}/tex/{name}_normal.png')
    print(name, out.size)

make('carapace', True, 512, 14.0, contrast=2.4)
make('leaf', False, 1024, 5.0, contrast=1.2)
make('horn', True, 512, 5.0)
make('belly', True, 512, 5.0)
make('eye', True, 512, 4.0, gain=0.85, crop=0.4)
