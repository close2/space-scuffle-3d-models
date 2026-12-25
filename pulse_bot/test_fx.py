"""Quick look at the strike effect: renders a few Attack frames of pulse_bot.blend at low quality."""
import bpy, sys
from mathutils import Vector as V
args = sys.argv[sys.argv.index('--') + 1:]
out = args[0]
sc = bpy.context.scene
bpy.data.collections['FX'].hide_render = False
arm = bpy.data.objects['pulse_botRig']
act = bpy.data.actions['Attack']
arm.animation_data.action = act
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
sc.render.resolution_x = sc.render.resolution_y = 420
sc.cycles.samples = 12
sc.render.threads_mode = 'FIXED'; sc.render.threads = 4
cam = sc.camera
for view, d in (('game', (0.433, -0.75, 0.5)), ('side', (0, -1, 0.12))):
    d = V(d).normalized()
    cam.location = V((0.1, 0, 1.3)) + d * 20
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    cam.data.ortho_scale = 4.6
    for f in [int(a) for a in args[1:]]:
        sc.frame_set(f)
        sc.render.filepath = '%s/fx_%s_%02d.png' % (out, view, f)
        bpy.ops.render.render(write_still=True)
