"""Close-up renders of the V15 USB-C end (cap in place) from the back and from above. Run on sofle_v15_option_A_flat_on_desk.blend (after add_assembled_v15.py)."""
import bpy, os
from mathutils import Vector
HERE = os.path.dirname(bpy.data.filepath); sc = bpy.context.scene
rc = next(o for o in bpy.data.objects if o.name.startswith('GEO-Right_Case') and 'V15-ASSEMBLED' in [c.name for c in o.users_collection])
def wc(p): return rc.matrix_world @ Vector(p)
for n in ('CAM-V15-USB-back', 'CAM-V15-USB-top'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
def cam(name, off, tgt, lens=70):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = wc(off)
    t = wc(tgt); c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); return c
views = (('v15_usb_back', cam('CAM-V15-USB-back', (45, 175, 55), (51.5, 117, 20))), ('v15_usb_top', cam('CAM-V15-USB-top', (40, 150, 120), (50, 112, 25))))
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
if sc.render.engine == 'CYCLES': sc.cycles.samples = 48; sc.cycles.use_denoising = True
for nm, cm in views:
    sc.camera = cm; sc.render.filepath = os.path.normpath(os.path.join(HERE, '..', 'renders', nm + '.png')); bpy.ops.render.render(write_still=True); print('RESULT rendered', nm)
sc.camera = bpy.data.objects['CAM-V15-Assembled']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
