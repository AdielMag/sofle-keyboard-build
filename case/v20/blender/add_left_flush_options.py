"""LEFT keyplate FLUSH-canopy options 1/2/3 (part of the keyplate) on the assembled V20 left half. Run on sofle_v20_option_A_flat_on_desk.blend (after add_assembled_v20.py):
  blender -b sofle_v20_option_A_flat_on_desk.blend --python add_left_cover_options.py
Renders renders/v20_leftcover_{A,B,C}_{iso,keys}.png (+ blend saved with the three covers hidden-for-render except the active one)."""
import bpy, os, math, numpy as np
from mathutils import Vector
HERE = os.path.dirname(bpy.data.filepath); OP = os.path.normpath(os.path.join(HERE, '..', 'one-piece')); sc = bpy.context.scene
coll = bpy.data.collections['V20-ASSEMBLED']
lc = next(o for o in coll.all_objects if o.name.startswith('GEO-Left_Case')); lk = next(o for o in coll.all_objects if o.name.startswith('GEO-Left_Keyplate')); tc = next(o for o in coll.all_objects if o.name.startswith('GEO-Trackpad_Cover'))
def read_stl(path):
    b = open(path, 'rb').read(); n = int(np.frombuffer(b[80:84], '<u4')[0])
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    tri = a['v'].reshape(-1, 3).astype(np.float64); uniq, inv = np.unique(np.round(tri, 4), axis=0, return_inverse=True)
    return uniq, inv.reshape(-1, 3)
def shade_by_angle(o, deg=35):
    me = o.data; me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(deg)); me.update()
for n in list(bpy.data.objects):
    if n.name.startswith(('GEO-LeftCover-', 'GEO-LeftKP-', 'CAM-LC-')): bpy.data.objects.remove(n, do_unlink=True)
objs = {}
for k in '123':
    v, f = read_stl(os.path.join(OP, f'sofle_v20_left_keyplate_flush_{k}.stl')); me = bpy.data.meshes.new(f'LeftKP_{k}'); me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    for m in lk.data.materials: me.materials.append(m)
    o = bpy.data.objects.new(f'GEO-LeftKP-{k}', me); coll.objects.link(o); o.matrix_world = lk.matrix_world; shade_by_angle(o); objs[k] = o
def wc(p): return lc.matrix_world @ Vector(p)
def cam(name, off, tgt, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = wc(off); t = wc(tgt)
    c.rotation_euler = (t - c.location).to_track_quat('-Z', 'Y').to_euler(); return c
views = {'iso': cam('CAM-LC-iso', (205, 28, 95), (131, 95, 30), 45), 'keys': cam('CAM-LC-keys', (60, 62, 85), (131, 95, 30), 45)}
sc.render.resolution_x, sc.render.resolution_y = 1280, 720
if sc.render.engine == 'CYCLES': sc.cycles.samples = int(os.environ.get('ASM_SAMPLES', 48)); sc.cycles.use_denoising = True
os.makedirs(os.path.join(HERE, '..', 'renders'), exist_ok=True)
lk.hide_render = lk.hide_viewport = True
for k in '123':
    for kk, o in objs.items(): o.hide_render = o.hide_viewport = (kk != k)
    for vn, cm in views.items():
        sc.camera = cm; sc.render.filepath = os.path.normpath(os.path.join(HERE, '..', 'renders', f'v20_leftflush_{k}_{vn}.png')); bpy.ops.render.render(write_still=True); print('RESULT rendered', k, vn)
for kk, o in objs.items(): o.hide_render = o.hide_viewport = (kk != '1')
sc.camera = bpy.data.objects['CAM-V20-Assembled']
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
