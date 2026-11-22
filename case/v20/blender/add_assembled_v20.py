"""Add the fully ASSEMBLED ivory/navy (option A) keyboard to the V20 flat-on-desk scene: appends the OPTION-A collection (cases, keyplates, cover, keycaps,
legends, encoder) + its desk mat from the V14 cinematic scene at its assembled position, swaps in the V20 right keyplate + trackpad cover, adds a camera
and renders renders/v20_assembled_*.png.  Run on sofle_v20_option_A_flat_on_desk.blend (after swap_v20.py):
  blender -b sofle_v20_option_A_flat_on_desk.blend --python add_assembled_v20.py"""
import bpy, os, sys, numpy as np
from mathutils import Vector
HERE = os.path.dirname(bpy.data.filepath)
OP = os.path.normpath(os.path.join(HERE, '..', 'one-piece'))
SRC = os.path.normpath(os.path.join(HERE, '..', '..', '..', '..', 'session-9e182a', 'case', 'v14', 'clean_models', 'showreel_assets', 'sofle_v14_cinematic.blend'))
assert os.path.exists(SRC), SRC
sc = bpy.context.scene
for n in ('V20-ASSEMBLED',):
    if n in bpy.data.collections:   # idempotent re-run
        for o in list(bpy.data.collections[n].all_objects): bpy.data.objects.remove(o, do_unlink=True)
        bpy.data.collections.remove(bpy.data.collections[n])
for n in ('GEO-Desk_Mat_A', 'CAM-V20-Assembled', 'CAM-V20-Assembled-Close'):
    if n in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[n], do_unlink=True)
with bpy.data.libraries.load(SRC, link=False) as (src, dst):
    dst.collections = ['OPTION-A']
    dst.objects = ['GEO-Desk_Mat_A']
coll = dst.collections[0]; coll.name = 'V20-ASSEMBLED'
# the cinematic parts carry a DataTransfer(normals) modifier pointing at PROXY-* objects that are not part of this append; with a dangling target Blender crashes on evaluate
for o in coll.all_objects:
    for m in list(o.modifiers):
        if m.type == 'DATA_TRANSFER': o.modifiers.remove(m)
sc.collection.children.link(coll)
mat = dst.objects[0]; sc.collection.objects.link(mat)
# merge duplicated materials (X.001 -> X) so the scene keeps one copy of each
for m in list(bpy.data.materials):
    base = m.name.rsplit('.', 1)[0]
    if m.name != base and base in bpy.data.materials and m.name[len(base)] == '.' and m.name[len(base) + 1:].isdigit(): m.user_remap(bpy.data.materials[base])
def read_stl(path):
    b = open(path, 'rb').read(); n = int(np.frombuffer(b[80:84], '<u4')[0])
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    tri = a['v'].reshape(-1, 3).astype(np.float64); uniq, inv = np.unique(np.round(tri, 4), axis=0, return_inverse=True)
    return uniq, inv.reshape(-1, 3)
import math
def shade_by_angle(o, deg=35):
    """Smooth only across shallow edges (<35 deg): keeps the 90 deg wall/rim/shoulder edges crisp (plain smooth shading made dark streaks on thin steps)."""
    for md in [m for m in o.modifiers if m.type in ('WEIGHTED_NORMAL', 'DATA_TRANSFER', 'NORMAL_EDIT')]: o.modifiers.remove(md)   # they crash on sharp-edge meshes and fight the angle shading
    me = o.data
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg)); me.update()
def swap(prefix, stl):
    o = next(x for x in coll.all_objects if x.name.startswith(prefix)); old = o.data
    v, f = read_stl(os.path.join(OP, stl)); me = bpy.data.meshes.new(prefix + '_V20_ASM')
    me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    for m in old.materials: me.materials.append(bpy.data.materials.get(m.name.rsplit('.', 1)[0], m))
    o.data = me; bpy.data.meshes.remove(old); shade_by_angle(o); print('RESULT swapped', o.name, len(v), 'verts'); return o
swap('GEO-Right_Keyplate', 'sofle_v20_onepiece_right_keyplate.stl')
swap('GEO-Trackpad_Cover', 'sofle_v20_right_trackpad_cover.stl')
swap('GEO-Right_Case', 'sofle_v20_onepiece_right_case.stl')   # V20 case: USB back wall + d3.3 pilots
swap('GEO-Left_Case', 'sofle_v20_onepiece_left_case.stl'); swap('GEO-Left_Keyplate', 'sofle_v20_onepiece_left_keyplate.stl')   # left halves (d3.3 pilots)
bpy.context.view_layer.update()
def wb(o):
    cs = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [min(c[i] for c in cs) for i in range(3)], [max(c[i] for c in cs) for i in range(3)]
bb = [wb(o) for o in coll.all_objects if o.type == 'MESH']
lo = [min(b[0][i] for b in bb) for i in range(3)]; hi = [max(b[1][i] for b in bb) for i in range(3)]
ctr = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, (lo[2] + hi[2]) / 2)); print('RESULT assembled bbox', [round(v) for v in lo], [round(v) for v in hi])
def cam(name, loc, tgt, lens):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    c.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler(); return c
c1 = cam('CAM-V20-Assembled', ctr + Vector((90, -520, 360)), ctr + Vector((0, 0, -10)), 50)
c2 = cam('CAM-V20-Assembled-Close', Vector((hi[0] - 70, lo[1] - 150, 190)), Vector((hi[0] - 85, ctr.y + 25, 12)), 50)
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1920, 1080, 100
if sc.render.engine == 'CYCLES':
    sc.cycles.samples = int(os.environ.get('ASM_SAMPLES', 64)); sc.cycles.use_denoising = True
os.makedirs(os.path.join(HERE, '..', 'renders'), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
for cm, nm in ((c1, 'v20_assembled_hero'), (c2, 'v20_assembled_closeup')):
    sc.camera = cm; sc.render.filepath = os.path.normpath(os.path.join(HERE, '..', 'renders', nm + '.png')); bpy.ops.render.render(write_still=True); print('RESULT rendered', sc.render.filepath)
sc.camera = c1
bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath)
print('RESULT saved', bpy.data.filepath)
