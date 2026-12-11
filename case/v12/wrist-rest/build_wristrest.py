"""
V12 wrist-rest holder generator (run INSIDE Blender with sofle_v12_stand_fit_scene.blend open).

Units : 1 Blender unit = 1 mm in every object this script creates (STL export is mm).
Frame : CASE-LOCAL frame of each half (z = 0 is the flat underside, front = min Y).
Pose  : Expand2 (45 deg stand setting, 21.5 deg tent).

Concept
  * The holder is a FLAT plate (13 mm) that sits in the same plane as the case underside, in
    front of the case. It has its own two stand pockets (same 65 x 20.6 x 5.4 pockets as the
    case) for the same folding laptop stands, so the stands tilt the plate exactly like the
    keyboard. The wrist rest sits in a flat pocket on top of the plate.
  * The plate's rear edge follows the case front face (0.4 mm gap). It is fixed with 3 M2
    screws per half that go horizontally (along +Y) through a 4 mm lip into M2 x 3 heat-set
    inserts in the solid floor slab of the case front. Each screw head sits in a pocket that is
    open at the top, reachable with a ball-end hex key.
"""
import bpy, bmesh, math, struct, os
from mathutils import Vector, Matrix
from mathutils.bvhtree import BVHTree

SET = "E2"
# ---- parameters (mm) -----------------------------------------------------------------
PLATE_T = 13.0
FRONT_Y = -86.0
REAR_GAP = 0.4          # plate rear face to case front face
POCKET_W = 130.0        # wrist rest pocket, along X
POCKET_L = 64.0         # along Y
POCKET_DEPTH = 5.0
POCKET_Y1 = -16.0       # rear end of the rest pocket
REST_T = 8.0
STAND_POCKET = (65.6, 20.6, 5.4)    # same as the case pockets
STAND_POCKET_Y = [(-72.3, -51.7), (-38.3, -17.7)]
LIP = 4.0               # solid lip the screws pass through
NOTCH_W = 9.0
NOTCH_LEN = 12.0
NOTCH_Z0 = 2.5
SCREW_Z = 5.0           # screw axis height (case floor slab is solid below z ~ 9)
PILOT_D = 3.0           # M2 x 3 heat-set insert pilot
PILOT_DEPTH = 3.8
HOLE_D = 2.4


def _case(side):
    return f"v12_{side}_case.V12{SET}"


SIDES = {
    "left": dict(case=_case("left"), stand="stand_L", width=153.4, x_range=(7.0, 146.0),
                 stand_x=(64.9, 130.5), inserts=[24, 54, 108]),
    "right": dict(case=_case("right"), stand="stand_R", width=182.4, x_range=(7.0, 175.4),
                  stand_x=(51.9, 117.5), inserts=[24, 130, 158]),
}


def _link(ob):
    COL.objects.link(ob)
    return ob


def box(name, x0, x1, y0, y1, z0, z1):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x < 0 else x1
        v.co.y = y0 if v.co.y < 0 else y1
        v.co.z = z0 if v.co.z < 0 else z1
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return _link(bpy.data.objects.new(name, me))


def cyl_y(name, x, z, y0, y1, d, seg=32):
    """Cylinder with its axis along Y."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=d / 2, radius2=d / 2, depth=y1 - y0)
    rot = Matrix.Rotation(math.radians(90), 4, "X")
    for v in bm.verts:
        v.co = rot @ v.co
        v.co.x += x
        v.co.y += (y0 + y1) / 2
        v.co.z += z
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return _link(bpy.data.objects.new(name, me))


def bop(a, b, op, delete_b=True):
    m = a.modifiers.new("b", "BOOLEAN")
    m.operation = op
    m.solver = "EXACT"
    m.object = b
    with bpy.context.temp_override(object=a, active_object=a, selected_objects=[a]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    if delete_b:
        d = b.data
        bpy.data.objects.remove(b)
        bpy.data.meshes.remove(d)
    return a


def case_mm(side):
    cs = bpy.data.objects[SIDES[side]["case"]]
    me = cs.data.copy()
    for v in me.vertices:
        v.co *= 1000.0
    me.name = f"case_mm_{side}"
    return cs, _link(bpy.data.objects.new(f"case_mm_{side}", me))


def tree_of(ob):
    return BVHTree.FromPolygons([v.co.copy() for v in ob.data.vertices], [tuple(p.vertices) for p in ob.data.polygons])


def front_y(tree, x, z):
    h = tree.ray_cast(Vector((x, -60.0, z)), Vector((0, 1, 0)))
    return h[0].y if h[0] else None


def clean(side):
    for o in list(bpy.data.objects):
        if o.name.startswith((f"wristrest_bed_{side}", f"case_{side}_wristrest", f"case_mm_{side}")):
            d = o.data
            bpy.data.objects.remove(o)
            if d and d.users == 0:
                bpy.data.meshes.remove(d)


def build(side):
    global COL
    cfg = SIDES[side]
    clean(side)
    COL = bpy.data.collections.get("WristRest") or bpy.data.collections.new("WristRest")
    if COL.name not in bpy.context.scene.collection.children:
        bpy.context.scene.collection.children.link(COL)
    cs, case = case_mm(side)
    tree = tree_of(case)
    x0, x1 = cfg["x_range"]

    # ---- plate outline: straight front, rear edge follows the most forward case face for z = 1..13
    xs = []
    x = x0
    while x < x1 - 1e-6:
        xs.append(x)
        x += 1.5
    xs.append(x1)
    ys = []
    for x in xs:
        c = [front_y(tree, x, z) for z in (1.0, 3.0, 5.0, 7.0, 9.0, 11.0, 13.0)]
        c = [y for y in c if y is not None]
        ys.append(min(c) if c else None)
    last = next(y for y in ys if y is not None)
    fixed = []
    for y in ys:
        last = y if y is not None else last
        fixed.append(last)
    # conservative: also respect the neighbouring samples
    yr = [min(fixed[max(0, i - 1):i + 2]) - REAR_GAP for i in range(len(fixed))]
    bm = bmesh.new()
    pts = [(x0, FRONT_Y), (x1, FRONT_Y)] + [(x, y) for x, y in zip(reversed(xs), reversed(yr))]
    verts = [bm.verts.new((px, py, 0.0)) for px, py in pts]
    face = bm.faces.new(verts)
    ext = bmesh.ops.extrude_face_region(bm, geom=[face])
    for v in [g for g in ext["geom"] if isinstance(g, bmesh.types.BMVert)]:
        v.co.z += PLATE_T
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(f"wristrest_bed_{side}")
    bm.to_mesh(me)
    bm.free()
    plate = _link(bpy.data.objects.new(f"wristrest_bed_{side}", me))

    # ---- stand pockets (underside) ---------------------------------------
    sx0, sx1 = cfg["stand_x"]
    for i, (a, b) in enumerate(STAND_POCKET_Y):
        bop(plate, box(f"sp{i}", sx0, sx1, a, b, -1.0, STAND_POCKET[2]), "DIFFERENCE")

    # ---- wrist rest pocket + finger notch --------------------------------
    cx = (x0 + x1) / 2
    py0 = POCKET_Y1 - POCKET_L
    assert py0 >= FRONT_Y + 5.0, "pocket too long"
    zp = PLATE_T
    bop(plate, box("pocket", cx - POCKET_W / 2, cx + POCKET_W / 2, py0, POCKET_Y1, zp - POCKET_DEPTH, zp + 2), "DIFFERENCE")
    bop(plate, box("notch", cx - 14, cx + 14, FRONT_Y - 1, py0 + 2, zp - POCKET_DEPTH, zp + 2), "DIFFERENCE")

    # ---- screw lips: top-open head pocket + horizontal clearance hole ------
    info = []
    for ix in cfg["inserts"]:
        i = min(range(len(xs)), key=lambda k: abs(xs[k] - ix))
        y_rear = yr[i]
        yf5 = front_y(tree, ix, SCREW_Z)
        bop(plate, box("notch_s", ix - NOTCH_W / 2, ix + NOTCH_W / 2, y_rear - LIP - NOTCH_LEN, y_rear - LIP, NOTCH_Z0, PLATE_T + 1), "DIFFERENCE")
        bop(plate, cyl_y("hole", ix, SCREW_Z, y_rear - LIP - 1.0, y_rear + 1.0, HOLE_D), "DIFFERENCE")
        # pilot in the case front face
        bop(case, cyl_y("pilot", ix, SCREW_Z, yf5 - 2.0, yf5 + PILOT_DEPTH, PILOT_D), "DIFFERENCE")
        info.append(dict(x=ix, plate_rear_y=round(y_rear, 1), case_face_y=round(yf5, 1),
                         screw_len_min=round(LIP + (yf5 - y_rear) + 3.0, 1)))
    case.name = f"case_{side}_wristrest"
    return plate, case, info


def make_rest(side):
    """Dummy walnut rest in the pocket, for fit checks and renders."""
    global COL
    cfg = SIDES[side]
    x0, x1 = cfg["x_range"]
    cx = (x0 + x1) / 2
    py0 = POCKET_Y1 - POCKET_L
    w, l = POCKET_W - 0.6, POCKET_L - 0.6
    z0 = PLATE_T - POCKET_DEPTH + 0.2
    o = box(f"wristrest_rest_{side}", cx - w / 2, cx + w / 2, py0 + 0.3, POCKET_Y1 - 0.3, z0, z0 + REST_T)
    m = o.modifiers.new("bev", "BEVEL")
    m.width = 4.0
    m.segments = 4
    m.limit_method = "ANGLE"
    with bpy.context.temp_override(object=o, active_object=o, selected_objects=[o]):
        bpy.ops.object.modifier_apply(modifier=m.name)
    for p in o.data.polygons:
        p.use_smooth = True
    return o


def place_stands(side):
    """Clone the case's stand set into the plate's stand pockets (for renders / fit checks)."""
    cfg = SIDES[side]
    cs = bpy.data.objects[cfg["case"]]
    mwi = cs.matrix_world.inverted()
    for o in list(bpy.data.objects):
        if o.name.endswith(".WR") and o.name.startswith(cfg["stand"]):
            bpy.data.objects.remove(o)
    grp = [o for o in bpy.data.objects if o.name.startswith(cfg["stand"] + "_front") and o.name.endswith(".V12" + SET)]
    # front pocket of the case is y 21.2..41.2
    new_all = []
    for k, (a, b) in enumerate(STAND_POCKET_Y):
        dy = ((a + b) / 2) - 31.2
        D = cs.matrix_world @ Matrix.Translation((0, dy * 0.001, 0)) @ mwi
        mp = {}
        for o in grp:
            n = o.copy()
            n.name = f"{o.name}.k{k}.WR"
            for c in o.users_collection:
                c.objects.link(n)
            mp[o] = n
        for o, n in mp.items():
            if o.parent in mp:
                n.parent = mp[o.parent]
                n.matrix_parent_inverse = o.matrix_parent_inverse.copy()
        for o, n in mp.items():
            if o.parent not in mp:
                n.parent = None
                n.matrix_world = D @ o.matrix_world
        new_all += list(mp.values())
    return new_all


# ---------------------------------------------------------------------------------------
def write_stl(path, verts, tris):
    with open(path, "wb") as f:
        f.write(b"sofle v12 wrist rest".ljust(80, b" "))
        f.write(struct.pack("<I", len(tris)))
        for a, b, c in tris:
            va, vb, vc = verts[a], verts[b], verts[c]
            n = (vb - va).cross(vc - va)
            n = n.normalized() if n.length > 0 else n
            f.write(struct.pack("<12fH", n.x, n.y, n.z, *va, *vb, *vc, 0))


def tri_mesh(ob, xform=None):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces)
    vs = [v.co.copy() for v in bm.verts]
    if xform is not None:
        vs = [xform @ v for v in vs]
    ts = [tuple(v.index for v in f.verts) for f in bm.faces]
    bm.free()
    return vs, ts


def export_all(outdir):
    """Plate: flat in its own frame (underside on the build plate). Case: repo frame."""
    os.makedirs(outdir, exist_ok=True)
    done = []
    for side in SIDES:
        plate = bpy.data.objects[f"wristrest_bed_{side}"]
        vs, ts = tri_mesh(plate)
        mn = Vector((min(v.x for v in vs), min(v.y for v in vs), min(v.z for v in vs)))
        vs = [v - mn for v in vs]
        p = os.path.join(outdir, f"holder_{side}.stl")
        write_stl(p, vs, ts)
        done.append((p, len(ts), tuple(round(max(v[i] for v in vs), 1) for i in range(3))))
        case = bpy.data.objects[f"case_{side}_wristrest"]
        vs, ts = tri_mesh(case)
        p = os.path.join(outdir, f"sofle_v12_onepiece_{side}_case_wristrest.stl")
        write_stl(p, vs, ts)
        done.append((p, len(ts), tuple(round(max(v[i] for v in vs), 1) for i in range(3))))
        rest = bpy.data.objects.get(f"wristrest_rest_{side}")
        if rest:
            vs, ts = tri_mesh(rest)
            vs = [v - mn for v in vs]
            write_stl(os.path.join(outdir, f"dummy_rest_{side}.stl"), vs, ts)
    return done


def run_all(outdir):
    """Rebuild everything and export. Call from Blender: run_all(r"<dir>")."""
    for o in list(bpy.data.objects):
        if o.name.startswith("wristrest_rest_"):
            d = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(d)
    infos = {}
    for side in SIDES:
        _, _, infos[side] = build(side)
        make_rest(side)
    return export_all(outdir), infos
