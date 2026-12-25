"""Quick low-sample preview of clip frames from the saved .blend: blender -b shock_golem.blend -P preview.py -- Attack 1,5,9 out.jpg"""
import bpy, sys, os
from mathutils import Vector as V
from math import radians, cos, sin
clip, frames, out = sys.argv[sys.argv.index('--') + 1:][:3]
frames = [float(x) for x in frames.split(',')]
sc = bpy.context.scene
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
act = bpy.data.actions[clip]
arm.animation_data.action = act
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
fx = bpy.data.collections.get('FX')
if fx:
    fx.hide_render = clip != 'Attack'
sc.cycles.samples = 12
sc.render.resolution_x = sc.render.resolution_y = 400
cam = sc.camera
GAME = (0.5 * cos(radians(30)), -0.866 * cos(radians(30)), sin(radians(30)))
tmp = os.path.dirname(out)
paths = []
for name, d, scale in (('side', (0, -1, 0.12), 6.2), ('game', GAME, 7.0)):
    d = V(d).normalized()
    cam.location = V((0.8, 0, 1.5)) + d * 20
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = scale
    for f in frames:
        sc.frame_set(int(f), subframe=f - int(f))
        p = os.path.join(tmp, 'pv_%s_%s.png' % (name, f))
        sc.render.filepath = p
        bpy.ops.render.render(write_still=True)
        paths.append(p)
from PIL import Image
n = len(frames)
o = Image.new('RGB', (400 * n, 800))
for i, p in enumerate(paths):
    o.paste(Image.open(p).convert('RGB'), ((i % n) * 400, (i // n) * 400))
    os.remove(p)
o.save(out, quality=85)
