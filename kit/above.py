"""Which parts stand above the ground in a clip's pose? Run after a unit.sh run that saved the .blend:

    blender -b <slug>/<slug>.blend -P kit/above.py -- <Clip> [frame=last] [z=0.0]

Prints, per bone, the highest point of the vertices it carries at that frame of the clip (frame 0 = first pose),
for the bones that reach above z. Use it on a burrowed pose: only what the artwork shows may be listed."""
import bpy, sys
args = sys.argv[sys.argv.index('--') + 1:]
clip = args[0]
zmin = float(args[2]) if len(args) > 2 else 0.0
arm = next(o for o in bpy.data.objects if o.type == 'ARMATURE')
ob = next(o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm)
act = bpy.data.actions[clip]
arm.animation_data.action = act
if act.slots:
    arm.animation_data.action_slot = act.slots[0]
last = int(act.frame_range[1]) - 1
f = int(args[1]) if len(args) > 1 and args[1] != 'last' else last
bpy.context.scene.frame_set(f + 1)
me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
names = [g.name for g in ob.vertex_groups]
top = {}
for v, w in zip(me.vertices, ob.data.vertices):
    if w.groups:
        n = names[max(w.groups, key=lambda g: g.weight).group]
        top[n] = max(top.get(n, -9), v.co.z)
print('ABOVE %s frame %d of %d, z > %.2f:' % (clip, f, last, zmin), ', '.join('%s %.2f' % (n, z) for n, z in sorted(top.items(), key=lambda kv: -kv[1]) if z > zmin))
