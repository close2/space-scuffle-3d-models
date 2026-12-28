"""Grenade: the shell the Shock Golem lobs (game effect `grenade_lob`), a solid piece for the 3D effects.

Rules: docs/media/effects-3d.md of the game, sections 3.2 and 5. A blunt shell with a glowing band, 0.2 long (true size,
1 unit = 1 metre), about 80 triangles, flying towards +X with +Y up in the .glb (here: +X ahead, +Z up), origin at its
middle. Plain-colour materials, the band in a material of its own with emission. No skeleton, no clips.

Run: blender -b --factory-startup -P grenade.py     (writes grenade.glb and grenade.png beside this file)"""
import bpy, bmesh, os
from math import cos, sin, pi
from mathutils import Vector

OUT = os.path.dirname(os.path.abspath(__file__))
SLUG = 'grenade'

def L(r, g, b):
    """Linear RGB from sRGB 0..1."""
    f = lambda c: c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    return (f(r), f(g), f(b))

# the Automaton Directorate's colours, as on the Shock Golem (shock_golem/unit.py)
YELLOW, GUNMETAL, CYAN = L(0.86, 0.66, 0.16), L(0.20, 0.21, 0.23), L(0.35, 0.95, 1.0)
SHELL, METAL, GLOW = 0, 1, 2
MATERIALS = [dict(name='Shell', color=YELLOW, rough=0.5),
             dict(name='Metal', color=GUNMETAL, rough=0.4),
             dict(name='Glow', color=CYAN, rough=0.3, emit=3.0)]

SIDES = 8
# the profile, tail to nose: (x, radius); between two rings lies one band of quads in the given material
RINGS = [(-0.100, 0.031), (-0.030, 0.042), (0.022, 0.042), (0.070, 0.037), (0.100, 0.019)]
BANDS = [SHELL, GLOW, SHELL, METAL]          # boat tail, glowing band, shoulder, blunt nose
CAPS = (METAL, METAL)                        # tail face, nose face

def materials():
    out = []
    for md in MATERIALS:
        m = bpy.data.materials.new(md['name'])
        m.use_nodes = True
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*md['color'], 1)
        p.inputs['Roughness'].default_value = md['rough']
        p.inputs['Metallic'].default_value = 0.0
        if md.get('emit'):
            p.inputs['Emission Color'].default_value = (*md['color'], 1)
            p.inputs['Emission Strength'].default_value = md['emit']
        out.append(m)
    return out

def build():
    for coll in (bpy.data.objects, bpy.data.meshes, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
        for x in list(coll):
            coll.remove(x)
    bm = bmesh.new()
    rings = [[bm.verts.new((x, r * cos(2 * pi * (i + 0.5) / SIDES), r * sin(2 * pi * (i + 0.5) / SIDES))) for i in range(SIDES)]
             for x, r in RINGS]
    for k, mat in enumerate(BANDS):
        a, b = rings[k], rings[k + 1]
        for i in range(SIDES):
            j = (i + 1) % SIDES
            f = bm.faces.new((a[i], a[j], b[j], b[i]))
            f.material_index, f.smooth = mat, True
    for ring, mat, flip in ((rings[0], CAPS[0], True), (rings[-1], CAPS[1], False)):
        f = bm.faces.new(ring[::-1] if flip else ring)
        f.material_index, f.smooth = mat, False
    bmesh.ops.triangulate(bm, faces=bm.faces[:])
    bm.normal_update()
    me = bpy.data.meshes.new(SLUG)
    bm.to_mesh(me)
    bm.free()
    for m in materials():
        me.materials.append(m)
    # smooth around the shell (its 8 sides meet at 45 degrees), hard at the edges of both end faces
    me.set_sharp_from_angle(angle=pi * 50 / 180)
    ob = bpy.data.objects.new(SLUG, me)
    bpy.context.collection.objects.link(ob)
    print('GRENADE triangles', len(me.polygons), 'vertices', len(me.vertices), flush=True)
    return ob

def export(ob):
    for o in bpy.data.objects:
        o.select_set(o is ob)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, SLUG + '.glb'), export_format='GLB', use_selection=True,
                              export_yup=True, export_animations=False, export_skins=False, export_texcoords=False,
                              export_vertex_color='NONE', export_normals=True, export_apply=True)

def picture(ob):
    """One 512 px picture on neutral grey, seen from the front right and above, as the game looks at units."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = 64
    sc.render.resolution_x = sc.render.resolution_y = 512
    sc.view_settings.view_transform = 'Standard'
    world = sc.world or bpy.data.worlds.new('World')
    sc.world = world
    world.use_nodes = True
    bg = world.node_tree.nodes['Background']
    bg.inputs['Color'].default_value = (0.216, 0.216, 0.216, 1)      # sRGB 128
    bg.inputs['Strength'].default_value = 1.0
    sun = bpy.data.objects.new('Sun', bpy.data.lights.new('Sun', 'SUN'))
    sun.data.energy = 3.0
    sun.rotation_euler = (0.9, 0.0, 0.6)
    sc.collection.objects.link(sun)
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = 0.30
    d = Vector((0.75, -0.85, 0.6)).normalized()
    cam.location = d * 2.0
    cam.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    sc.collection.objects.link(cam)
    sc.camera = cam
    sc.render.filepath = os.path.join(OUT, SLUG + '.png')
    bpy.ops.render.render(write_still=True)

ob = build()
export(ob)
picture(ob)
