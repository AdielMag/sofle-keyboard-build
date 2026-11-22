"""Headless render sheet for V21 (+ V20 side-by-side). Run:
   blender -b -P case/v21/blender/render_v21.py
Outputs case/v21/renders/v21_*.png"""
import bpy, os, math, sys
from mathutils import Vector
HERE = os.path.dirname(os.path.abspath(__file__)); V21 = os.path.normpath(os.path.join(HERE, '..')); V20 = os.path.normpath(os.path.join(V21, '..', 'v20'))
OUT = os.path.join(V21, 'renders'); os.makedirs(OUT, exist_ok=True)
sys.path.insert(0, V21); sys.path.insert(0, os.path.join(V21, '..', 'v12', 'fit-check'))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sh = sc.display.shading
sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_cavity = True; sh.cavity_type = 'BOTH'; sh.show_shadows = True; sh.shadow_intensity = 0.35
sh.show_specular_highlight = True
sc.world = bpy.data.worlds.new('w'); sc.world.color = (0.90, 0.90, 0.92)
sh.background_type = 'WORLD'
sc.render.film_transparent = False
sc.view_settings.view_transform = 'Standard'


def mat(name, rgb):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.diffuse_color = (*rgb, 1.0); m.roughness = 0.6; return m


M_CASE, M_KP, M_COV, M_CAP, M_V20 = mat('case', (0.30, 0.32, 0.36)), mat('kp', (0.13, 0.17, 0.26)), mat('cov', (0.36, 0.38, 0.42)), mat('cap', (0.07, 0.11, 0.25)), mat('v20', (0.62, 0.45, 0.30))


def imp(path, m, loc=(0, 0, 0), name=None):
    bpy.ops.wm.stl_import(filepath=path)
    o = bpy.context.selected_objects[0]; o.location = loc; o.data.materials.clear(); o.data.materials.append(m)
    if name: o.name = name
    return o


def caps(side, loc, plate_top, cap_top):
    import json
    K = json.load(open(os.path.join(V21, '_work', 'keys.json')))[side]
    for r, cx, cy, ang in K:
        h = cap_top - (plate_top + 3.0)
        bpy.ops.mesh.primitive_cube_add(size=1, location=(cx + loc[0], cy + loc[1], plate_top + 3.0 + h / 2 + loc[2]))
        o = bpy.context.active_object; o.scale = (18.0, 18.0, h); o.rotation_euler = (0, 0, math.radians(ang))
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = 1.0; bv.segments = 3
        tp = o.modifiers.new('t', 'SIMPLE_DEFORM'); tp.deform_method = 'TAPER'; tp.factor = -0.10; tp.deform_axis = 'Z'
        o.data.materials.append(M_CAP)


L = (0, 0, 0); R = (195.0, 0, 0)
P = lambda n: os.path.join(V21, 'one-piece', n)
objs21 = []
objs21.append(imp(P('sofle_v21_left_case.stl'), M_CASE, L)); objs21.append(imp(P('sofle_v21_left_keyplate.stl'), M_KP, L))
objs21.append(imp(P('sofle_v21_right_case.stl'), M_CASE, R)); objs21.append(imp(P('sofle_v21_right_keyplate.stl'), M_KP, R))
objs21.append(imp(P('sofle_v21_right_trackpad_cover.stl'), M_COV, R))
import params as PR
caps('left', L, PR.PLATE_TOP, PR.CAP_TOP); caps('right', R, PR.PLATE_TOP, PR.CAP_TOP)


def cam(name, loc, tgt, lens=50, ortho=None):
    cd = bpy.data.cameras.new(name); cd.lens = lens; cd.clip_end = 5000
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    c = bpy.data.objects.new(name, cd); sc.collection.objects.link(c); c.location = loc
    c.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); return c


def render(name, c, w=1800, h=1000):
    sc.camera = c; sc.render.resolution_x, sc.render.resolution_y = w, h
    sc.render.filepath = os.path.join(OUT, name + '.png'); bpy.ops.render.render(write_still=True); print('RENDERED', name)


render('v21_hero', cam('hero', (175, -230, 230), (175, 60, 5), 42))
render('v21_trackpad_gap', cam('tp', (195 + 95, -10, 90), (195 + 55, 70, 18), 60), 1600, 1000)
render('v21_left_hood', cam('hood', (40, 200, 110), (130, 90, 18), 55), 1600, 1000)
# underside
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] == M_CAP]: o.hide_render = True
render('v21_underside', cam('under', (175, -120, -230), (175, 60, 0), 42))
for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] == M_CAP]: o.hide_render = False
# V20 vs V21 right half, front elevation (ortho)
V20R = (395.0, 0.0, 0)
imp(os.path.join(V20, 'one-piece', 'sofle_v20_onepiece_right_case.stl'), M_V20, V20R)
imp(os.path.join(V20, 'one-piece', 'sofle_v20_onepiece_right_keyplate.stl'), M_V20, (V20R[0], V20R[1], 20.72))
imp(os.path.join(V20, 'one-piece', 'sofle_v20_right_trackpad_cover.stl'), M_V20, V20R)
caps('right', V20R, 22.52, 32.72)
for o in list(bpy.data.objects):     # hide the left half for the elevation
    if o.type == 'MESH' and o.location.x < 150 and o.matrix_world.translation.x < 160: o.hide_render = True
render('v21_vs_v20_height', cam('elev', (385, -400, 16), (385, 0, 16), 50, ortho=400), 2000, 420)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(V21, 'blender', 'sofle_v21_assembled.blend'))
