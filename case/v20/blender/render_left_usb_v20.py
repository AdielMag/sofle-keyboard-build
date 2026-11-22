"""Swap the closed-USB-end left case + keyplate into the scene and render the left USB end (plain keyplate, no hood) from behind and above, plus a hood-option-1 view. Saves the scene."""
import bpy, os
from mathutils import Vector
HERE = os.path.dirname(bpy.data.filepath)
exec(open(os.path.join(HERE, 'swap_v20.py'), encoding='utf-8').read().split("kp = swap(")[0])
swap('GEO-Left_Case', 'sofle_v20_onepiece_left_case.stl'); swap('GEO-Left_Keyplate', 'sofle_v20_onepiece_left_keyplate.stl')
sc = bpy.context.scene; bpy.context.view_layer.update()
lc = bpy.data.objects['GEO-Left_Case']
def wc(p): return lc.matrix_world @ Vector(p)
for n in ('CAM-L-USB-back', 'CAM-L-USB-top'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
def cam(name, off, tgt, lens=70):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = wc(off)
    t = wc(tgt); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); return c
views = (('v20_left_usb_back', cam('CAM-L-USB-back', (137, 175, 55), (131, 117, 22))), ('v20_left_usb_top', cam('CAM-L-USB-top', (140, 150, 120), (131, 112, 25))))
for o in bpy.data.objects:
    if o.name.startswith('GEO-LeftKP-'): o.hide_render = True; o.hide_viewport = True
bpy.data.objects['GEO-Left_Keyplate'].hide_render = False; bpy.data.objects['GEO-Left_Keyplate'].hide_viewport = False
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
if sc.render.engine == 'CYCLES': sc.cycles.samples = 48; sc.cycles.use_denoising = True
for nm, cm in views:
    sc.camera = cm; sc.render.filepath = os.path.normpath(os.path.join(HERE, '..', 'renders', nm + '.png')); bpy.ops.render.render(write_still=True); print('RESULT rendered', nm)
sc.camera = bpy.data.objects['CAM-V20-Assembled']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
