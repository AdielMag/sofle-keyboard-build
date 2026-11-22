import bpy, os, math
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.stl_import(filepath=os.path.join(H, 'one-piece/sofle_v15_coupon_skin.stl'))
o = bpy.context.selected_objects[0]; o.name = 'COUPON-skin'
o.location = (-17.5, -53.0, 0)   # centre the part on the origin
mat = bpy.data.materials.new('MAT-ivory'); mat.use_nodes = True
b = mat.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0.92, 0.9, 0.84, 1); b.inputs['Roughness'].default_value = 0.55
o.data.materials.append(mat)
bpy.context.view_layer.objects.active = o; me = o.data
me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(35)); me.update()
bpy.ops.mesh.primitive_plane_add(size=300, location=(0, 0, 26.2)); d = bpy.context.object; d.name = 'DESK'
dm = bpy.data.materials.new('MAT-desk'); dm.use_nodes = True; dm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.18, 0.2, 0.24, 1); d.data.materials.append(dm)
w = bpy.data.worlds.new('W'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.8; bpy.context.scene.world = w
bpy.ops.object.light_add(type='AREA', location=(0, -40, 70)); L = bpy.context.object; L.data.energy = 9000; L.data.size = 60; L.rotation_euler = (math.radians(25), 0, 0)
bpy.ops.object.camera_add(location=(30, -70, 62), rotation=(math.radians(62), 0, math.radians(25))); bpy.context.scene.camera = bpy.context.object
bpy.context.scene.render.engine = 'BLENDER_EEVEE'
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(H, 'blender/sofle_v15_coupon_skin.blend'))
print('RESULT saved coupon blend')
