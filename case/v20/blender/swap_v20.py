"""Swap the V20 right keyplate + trackpad cover meshes into the ivory/navy (option A) flat-on-desk scene, add a controller close-up camera, save."""
import bpy, numpy as np, os, math
from mathutils import Vector
HERE = os.path.dirname(bpy.data.filepath)
OP = os.path.normpath(os.path.join(HERE, '..', 'one-piece'))
def read_stl(path):
    b = open(path, 'rb').read()
    n = int(np.frombuffer(b[80:84], '<u4')[0])
    a = np.frombuffer(b[84:84 + 50 * n], dtype=np.dtype([('n', '<f4', 3), ('v', '<f4', (3, 3)), ('a', '<u2')]))
    tri = a['v'].reshape(-1, 3).astype(np.float64)
    key = np.round(tri, 4)
    uniq, inv = np.unique(key, axis=0, return_inverse=True)
    return uniq, inv.reshape(-1, 3)
import math
def shade_by_angle(o, deg=35):
    """Smooth only across shallow edges (<35 deg): keeps the 90 deg wall/rim/shoulder edges crisp (plain smooth shading made dark streaks on thin steps)."""
    for md in [m for m in o.modifiers if m.type in ('WEIGHTED_NORMAL', 'DATA_TRANSFER', 'NORMAL_EDIT')]: o.modifiers.remove(md)   # they crash on sharp-edge meshes and fight the angle shading
    me = o.data
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    me.set_sharp_from_angle(angle=math.radians(deg)); me.update()
def swap(obj_name, stl):
    o = bpy.data.objects[obj_name]; old = o.data
    v, f = read_stl(os.path.join(OP, stl))
    me = bpy.data.meshes.new(old.name + '_V20')
    me.from_pydata(v.tolist(), [], f.tolist()); me.update()
    for m in old.materials: me.materials.append(m)
    o.data = me; shade_by_angle(o)
    bpy.data.meshes.remove(old)
    print('RESULT swapped', obj_name, len(me.vertices), 'verts', [round(x, 2) for x in np.r_[v.min(0), v.max(0)]])
    return o
kp = swap('GEO-Right_Keyplate', 'sofle_v20_onepiece_right_keyplate.stl')
cv = swap('GEO-Trackpad_Cover', 'sofle_v20_right_trackpad_cover.stl')
swap('GEO-Right_Case', 'sofle_v20_onepiece_right_case.stl')   # V20 right case (USB back wall, d3.3 pilots)
swap('GEO-Left_Case', 'sofle_v20_onepiece_left_case.stl'); swap('GEO-Left_Keyplate', 'sofle_v20_onepiece_left_keyplate.stl')   # left halves (d3.3 pilots)
bpy.context.view_layer.update()
# close-up camera on the controller notch (keyplate rim + notch + neighbouring keycap)
def wc(o, p): return o.matrix_world @ Vector(p)
target = wc(kp, (58.0, 98.0, 24.0))
cd = bpy.data.cameras.new('CAM-V20-Controller'); cd.lens = 50; cd.clip_end = 5000
cam = bpy.data.objects.new('CAM-V20-Controller', cd); bpy.context.scene.collection.objects.link(cam)
cam.location = target + Vector((-70, -150, 150))
d = target - cam.location; cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
out = os.path.join(HERE, 'sofle_v20_option_A_flat_on_desk.blend')
bpy.ops.wm.save_as_mainfile(filepath=out)
print('RESULT saved', out)
