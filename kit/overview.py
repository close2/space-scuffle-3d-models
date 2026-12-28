"""Usage: overview.py <slug>...  Writes <slug>/overview.jpg: model beside the game picture, then the clip strips that exist."""
import sys, os
from PIL import Image
root = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
for s in sys.argv[1:]:
    names = ['cmp_keyframe.jpg'] + [n for n in ('strip_Attack_game.jpg', 'strip_Hatch_game.jpg', 'strip_Walk_side.jpg', 'strip_Idle_game.jpg', 'strip_Construct_game.jpg') if os.path.exists(os.path.join(root, s, n))]
    ims = [Image.open(os.path.join(root, s, n)).convert('RGB') for n in names]
    W = 1500
    ims = [i.resize((W, int(i.height * W / i.width))) for i in ims]
    o = Image.new('RGB', (W, sum(i.height for i in ims)))
    y = 0
    for i in ims:
        o.paste(i, (0, y)); y += i.height
    o.save(os.path.join(root, s, 'overview.jpg'), quality=85)
