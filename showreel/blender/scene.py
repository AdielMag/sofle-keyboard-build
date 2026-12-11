"""Sofle Touch showreel scene builder (Blender 5.2, run headless).

Usage:
  blender -b case/v12/blender/sofle_v12_stand_fit_scene.blend -P showreel/blender/scene.py -- --shot 1 [--still N] [--res 1920x1080] [--samples 32]

Units: metres (scene is authored in metres, 1 mm = 0.001).
Shots are procedural; frame f -> time t = f / FPS.
"""
import bpy, bmesh, math, sys, os, random
from mathutils import Vector, Matrix, Euler

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FPS = 30
MM = 0.001
MIRROR_X = -0.0975

# ---------------------------------------------------------------- args
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
def arg(name, default=None, cast=str):
    if name in argv:
        return cast(argv[argv.index(name) + 1])
    return default
SHOT = arg("--shot", 1, int)
STILL = arg("--still", None, int)
RES = arg("--res", "1920x1080")
SAMPLES = arg("--samples", 32, int)
OUT = arg("--out", os.path.join(ROOT, "showreel", "assets", "frames"))

# ---------------------------------------------------------------- cleanup
KEEP = {"left_bottom", "left_keyplate", "left_shell", "right_bottom", "right_keyplate",
        "right_shell", "right_trackpad_cover_1p0"}
for o in list(bpy.data.objects):
    if o.name not in KEEP:
        bpy.data.objects.remove(o, do_unlink=True)
for c in list(bpy.data.collections):
    if not c.objects:
        bpy.data.collections.remove(c)
scene = bpy.context.scene
for o in bpy.data.objects:
    o.animation_data_clear()

# ---------------------------------------------------------------- materials
def mat(name, color, rough=0.5, metal=0.0, emit=None, emit_strength=0.0, coat=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*emit, 1)
        b.inputs["Emission Strength"].default_value = emit_strength
    if coat:
        b.inputs["Coat Weight"].default_value = coat
    return m

M_SHELL = mat("sr_shell", (0.055, 0.075, 0.095), 0.42, 0.0, coat=0.15)
M_PLATE = mat("sr_plate", (0.07, 0.095, 0.12), 0.35, 0.0, coat=0.2)
M_BOTTOM = mat("sr_bottom", (0.03, 0.04, 0.05), 0.55)
M_CAP = mat("sr_cap", (0.075, 0.095, 0.115), 0.38, coat=0.1)
M_CAP_ACC = mat("sr_cap_acc", (0.07, 0.34, 0.27), 0.36, coat=0.1)
M_CAP_RUST = mat("sr_cap_rust", (0.55, 0.20, 0.12), 0.36, coat=0.1)
M_TOUCH = mat("sr_touch", (0.045, 0.06, 0.075), 0.22, coat=0.4)
M_KNOB = mat("sr_knob", (0.015, 0.015, 0.02), 0.25, 0.6)
M_OLED = mat("sr_oled", (0.01, 0.02, 0.03), 0.1, emit=(0.25, 0.9, 0.75), emit_strength=2.5)
M_ALU = mat("sr_alu", (0.75, 0.77, 0.80), 0.28, 1.0)
M_RIPPLE = mat("sr_ripple", (0.1, 0.8, 0.65), 0.2, emit=(0.2, 1.0, 0.8), emit_strength=6.0)
M_FLOOR = mat("sr_floor", (0.006, 0.008, 0.011), 1.0)
M_FLOOR.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0

for n, m in (("shell", M_SHELL), ("keyplate", M_PLATE), ("bottom", M_BOTTOM)):
    for h in ("left", "right"):
        o = bpy.data.objects[f"{h}_{n}"]
        o.data.materials.clear()
        o.data.materials.append(m)
cover = bpy.data.objects["right_trackpad_cover_1p0"]
cover.data.materials.clear(); cover.data.materials.append(M_TOUCH)

# ---------------------------------------------------------------- hole detection (keyplate top face loops)
def find_holes(name):
    o = bpy.data.objects[name]
    bm = bmesh.new(); bm.from_mesh(o.data); bm.transform(o.matrix_world); bm.faces.ensure_lookup_table()
    ztop = 0.0258
    sel = [f for f in bm.faces if f.normal.z > 0.99 and abs(f.calc_center_median().z - ztop) < 0.0004]
    sset = set(sel)
    be = [e for e in bm.edges if sum(1 for f in e.link_faces if f in sset) == 1]
    par = {}
    def find(a):
        while par.setdefault(a, a) != a:
            par[a] = par[par[a]]; a = par[a]
        return a
    for e in be:
        a, b = find(e.verts[0].index), find(e.verts[1].index); par[a] = b
    groups = {}
    for e in be:
        groups.setdefault(find(e.verts[0].index), []).append(e)
    out = []
    for es in groups.values():
        vs = {v for e in es for v in e.verts}
        xs = [v.co.x for v in vs]; ys = [v.co.y for v in vs]
        w = (max(xs) - min(xs)); h = (max(ys) - min(ys))
        cx = (max(xs) + min(xs)) / 2; cy = (max(ys) + min(ys)) / 2
        le = max(es, key=lambda e: (e.verts[0].co - e.verts[1].co).length)
        d = le.verts[1].co - le.verts[0].co
        ang = math.degrees(math.atan2(d.y, d.x)) % 90
        if ang > 45: ang -= 90
        out.append((cx, cy, w, h, ang, len(vs)))
    bm.free()
    return out

def key_slots(name):
    slots = []
    extra = {"left_keyplate": [(-0.1803, -0.0781, 0.0), (-0.1613, -0.0235, 0.0)],
             "right_keyplate": [(-0.0147, -0.0781, 0.0), (-0.0337, -0.0235, 0.0)]}[name]
    slots.extend(extra)
    for cx, cy, w, h, ang, nv in find_holes(name):
        if nv != 4: continue
        # 14 mm square (any rotation): bbox = 14*(|cos|+|sin|)
        r = math.radians(abs(ang))
        exp = 0.014 * (math.cos(r) + math.sin(r))
        if abs(w - exp) < 0.0006 and abs(h - exp) < 0.0006 and w < 0.0200:
            slots.append((cx, cy, ang))
    return slots

# ---------------------------------------------------------------- keycap mesh
def make_keycap_mesh():
    bm = bmesh.new()
    bw, bd, bh = 0.0172, 0.0162, 0.0042
    tw, td = 0.0132, 0.0124
    z0 = 0.0
    verts = [bm.verts.new(v) for v in [
        (-bw/2, -bd/2, 0), (bw/2, -bd/2, 0), (bw/2, bd/2, 0), (-bw/2, bd/2, 0),
        (-tw/2, -td/2, bh), (tw/2, -td/2, bh), (tw/2, td/2, bh), (-tw/2, td/2, bh)]]
    for idx in [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]:
        bm.faces.new([verts[i] for i in idx])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("keycap")
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = False
    return me

KEYCAP_ME = make_keycap_mesh()
CAP_MESHES = {}
CAP_BASE_Z = 0.0258 + 0.0030   # sits on switch tops above plate
CAP_TRAVEL = 0.0021

def make_key(half, idx, x, y, ang, acc):
    key = acc.name
    if key not in CAP_MESHES:
        me = KEYCAP_ME.copy(); me.materials.clear(); me.materials.append(acc); CAP_MESHES[key] = me
    o = bpy.data.objects.new(f"cap_{half}_{idx}", CAP_MESHES[key])
    scene.collection.objects.link(o)
    o.location = (x, y, CAP_BASE_Z)
    o.rotation_euler = (0, 0, math.radians(ang))
    bev = o.modifiers.new("bev", "BEVEL"); bev.width = 0.0007; bev.segments = 3; bev.limit_method = "ANGLE"
    # key legend dot: small square emissive-ish light? keep plain.
    return o

# ---------------------------------------------------------------- build assembly
HALF = {"left": {"px": -0.2712}, "right": {"px": 0.0762}}  # pivot = OUTER edge, so tenting lifts the inner edges
PIV = {}
for h, d in HALF.items():
    e = bpy.data.objects.new(f"half_{h}", None)
    scene.collection.objects.link(e)
    e.location = (d["px"], 0, 0)
    PIV[h] = e
bpy.context.view_layer.update()

def adopt(o, pivot):
    """parent keeping world transform, then store base location for animation"""
    mw = o.matrix_world.copy()
    o.parent = pivot
    o.matrix_parent_inverse = pivot.matrix_world.inverted()
    o["base_loc"] = tuple(o.location)

PARTS = {}
for h in ("left", "right"):
    PARTS[h] = {}
    for n in ("bottom", "shell", "keyplate"):
        o = bpy.data.objects[f"{h}_{n}"]
        adopt(o, PIV[h]); PARTS[h][n] = o

# cover placement: right half, upper-left region; sized from the raised ring of the right keyplate
def place_cover():
    rk = bpy.data.objects["right_keyplate"]
    vs = [rk.matrix_world @ v.co for v in rk.data.vertices if (rk.matrix_world @ v.co).z > 0.0300]
    cs = [v for v in vs]
    mnx, mxx = min(v.x for v in cs), max(v.x for v in cs)
    mny, mxy = min(v.y for v in cs), max(v.y for v in cs)
    return (mnx, mxx, mny, mxy)
CBOX = place_cover()
print("COVERBOX", [round(v * 1000, 1) for v in CBOX])

caps = {"left": [], "right": []}
random.seed(4)
for h in ("left", "right"):
    slots = key_slots(f"{h}_keyplate")
    print("KEYS", h, len(slots))
    for i, (x, y, ang) in enumerate(slots):
        acc = M_CAP
        if abs(ang) > 5 or (h == "left" and x < -0.255) or (h == "right" and x > 0.060):
            acc = M_CAP_ACC if h == "left" else M_CAP_RUST
        o = make_key(h, i, x, y, ang, acc)
        adopt(o, PIV[h])
        o["acc"] = abs(ang) > 5
        caps[h].append(o)

# place cover
if True:
    cover.parent = None
    cover.rotation_euler = (0, 0, 0)
    cover.scale = (1, 1, 1)
    # mesh bounds in local; dims in print orientation 61 x 81 x 3.8 mm; rotate if needed
    cw, ch = 0.061, 0.081
    bx, by = (CBOX[0] + CBOX[1]) / 2, (CBOX[2] + CBOX[3]) / 2
    cover.location = (bx, by, 0.0311)
    adopt(cover, PIV["right"])
    PARTS["right"]["cover"] = cover

# knob + oled placeholders on left half
knob = None
def make_cyl(name, r, h, loc, material, parent):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=h, vertices=48, location=loc)
    o = bpy.context.active_object; o.name = name
    o.data.materials.append(material)
    bev = o.modifiers.new("bev", "BEVEL"); bev.width = 0.0006; bev.segments = 3
    bpy.ops.object.shade_smooth()
    adopt(o, parent)
    return o
knob = make_cyl("knob", 0.0065, 0.012, (-0.1408, -0.0784, 0.0258 + 0.006), M_KNOB, PIV["left"])
PARTS["left"]["knob"] = knob

# touch ripples (on trackpad skin)
RIPPLES = []
_rbx, _rby = (CBOX[0] + CBOX[1]) / 2, (CBOX[2] + CBOX[3]) / 2
RIP_MATS = []
for i in range(4):
    bpy.ops.mesh.primitive_torus_add(major_radius=0.010, minor_radius=0.00022, major_segments=64, minor_segments=8, location=(_rbx, _rby, 0.0324))
    r = bpy.context.active_object; r.name = f"ripple{i}"
    m = mat(f"sr_ripple{i}", (0.1, 0.8, 0.65), 0.2, emit=(0.2, 1.0, 0.8), emit_strength=0.0)
    r.data.materials.append(m); RIP_MATS.append(m)
    r.hide_render = True
    adopt(r, PIV["right"])
    RIPPLES.append(r)
RIP_CORE = []
def update_ripples(t, t0, path=((-0.012, -0.004), (0.014, 0.010)), period=0.9, dur=1.6):
    for i, r in enumerate(RIPPLES):
        k = (t - t0 - i * period) / dur
        if k < 0 or k > 1:
            r.hide_render = True; continue
        r.hide_render = False
        a = ease(rng(t - t0, 0, period * len(RIPPLES) + dur))
        cx = _rbx + lerp(path[0][0], path[1][0], a); cy = _rby + lerp(path[0][1], path[1][1], a)
        sc = 0.25 + 1.5 * ease_out(k)
        r.location = (cx, cy, 0.0324 + 0.00005)
        r.scale = (sc, sc, 1.0)
        b = RIP_MATS[i].node_tree.nodes["Principled BSDF"]
        b.inputs["Emission Strength"].default_value = 9.0 * (1 - k) ** 1.5

# ---------------------------------------------------------------- OLED bezel module, trackpad PCB, RGB halos
import colorsys
EXTRAS = []   # (object, explode dz) - parts that ride with the keyplate layer
def mk_box(name, c, size, material, parent, bevel=0.0004, dz=0.028):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=c)
    o = bpy.context.active_object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    o.data.materials.append(material)
    if bevel:
        bv = o.modifiers.new("bev", "BEVEL"); bv.width = bevel; bv.segments = 2
    adopt(o, parent); EXTRAS.append((o, dz))
    return o

M_PCB = mat("sr_pcb", (0.008, 0.055, 0.04), 0.35, coat=0.3)
M_PAD = mat("sr_pad", (0.03, 0.11, 0.09), 0.25, 0.4, emit=(0.1, 0.8, 0.65), emit_strength=0.25)
M_CHIP = mat("sr_chip", (0.01, 0.01, 0.012), 0.4)
M_GLASS = mat("sr_glass", (0.004, 0.006, 0.008), 0.05, coat=0.5)
M_SCREEN = mat("sr_screen", (0.01, 0.03, 0.03), 0.2, emit=(0.15, 0.7, 0.6), emit_strength=0.35)
M_TEXT = mat("sr_text", (0.3, 1.0, 0.85), 0.3, emit=(0.3, 1.0, 0.85), emit_strength=5.0)

# OLED bezel (8th printed part) sitting in the notch of the left half, with a lit screen
mk_box("bezel", (-0.1325, -0.0373, 0.01335), (0.028, 0.0635, 0.0257), M_SHELL, PIV["left"], 0.0006)
mk_box("oled_glass", (-0.1325, -0.0215, 0.0264), (0.0155, 0.034, 0.0008), M_GLASS, PIV["left"], 0.0)
mk_box("oled_screen", (-0.1325, -0.0215, 0.0269), (0.0135, 0.0305, 0.0002), M_SCREEN, PIV["left"], 0.0)
for i, (txt, yy) in enumerate((("SOFLE", -0.0115), ("V12", -0.0185), ("RGB", -0.0255), ("BT", -0.0325))):
    bpy.ops.object.text_add(location=(-0.1325, yy - 0.0016, 0.0272))
    t_o = bpy.context.active_object; t_o.name = f"oled_txt{i}"
    t_o.data.body = txt; t_o.data.size = 0.0034; t_o.data.align_x = "CENTER"; t_o.data.extrude = 0.00005
    t_o.data.materials.append(M_TEXT)
    adopt(t_o, PIV["left"]); EXTRAS.append((t_o, 0.028))

# Azoteq TPS65 module sitting in the trackpad pocket under the printed skin
_pbx, _pby = (CBOX[0] + CBOX[1]) / 2, (CBOX[2] + CBOX[3]) / 2
PCB_Z = 0.0276
mk_box("tps65_pcb", (_pbx, _pby, PCB_Z), (0.049, 0.065, 0.0016), M_PCB, PIV["right"], 0.0002, 0.030)
mk_box("tps65_pad", (_pbx, _pby + 0.0015, PCB_Z + 0.0009), (0.042, 0.056, 0.0003), M_PAD, PIV["right"], 0.0, 0.030)
mk_box("tps65_ic", (_pbx + 0.012, _pby - 0.0285, PCB_Z + 0.0014), (0.006, 0.005, 0.0012), M_CHIP, PIV["right"], 0.0001, 0.030)
mk_box("tps65_conn", (_pbx - 0.008, _pby - 0.0285, PCB_Z + 0.0014), (0.010, 0.003, 0.0012), M_CHIP, PIV["right"], 0.0001, 0.030)

# per-key RGB halos (light leaking round every keycap), hue travels across the board over time
RGBT = []
for h in ("left", "right"):
    for i, c in enumerate(caps[h]):
        b = Vector(c["base_loc"])
        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(b.x, b.y, b.z + 0.0002))
        tl_ = bpy.context.active_object; tl_.name = f"rgb_{h}_{i}"
        tl_.scale = (c.dimensions.x + 0.0012, c.dimensions.y + 0.0012, 0.0002)
        tl_.rotation_euler = (0, 0, c.rotation_euler.z); bpy.ops.object.transform_apply(scale=True, rotation=False)
        m_ = mat(f"sr_rgb_{h}_{i}", (0.02, 0.02, 0.02), 0.4, emit=(1, 0.2, 0.5), emit_strength=2.5)
        tl_.data.materials.append(m_)
        adopt(tl_, PIV[h]); EXTRAS.append((tl_, 0.028))
        RGBT.append((m_, b.x))
RGB_LIGHTS = []
EXPL = 0.0
TNOW = 0.0

def rgb_col(hue):
    r, g, bl = colorsys.hsv_to_rgb(hue % 1.0, 0.9, 1.0)
    return (r, g, bl)

def update_rgb(t, level=1.0):
    for m_, x in RGBT:
        n = m_.node_tree.nodes["Principled BSDF"]
        n.inputs["Emission Color"].default_value = (*rgb_col(x * 3.5 + t * 0.12), 1)
        n.inputs["Emission Strength"].default_value = 2.5 * level
    for k, L_ in enumerate(RGB_LIGHTS):
        L_.data.color = rgb_col(t * 0.12 + k * 0.5 + (-0.19 if k == 0 else 0.0) * 3.5)
        L_.data.energy = 6.0 * level * (1 - min(1.0, EXPL)) ** 3

# ---------------------------------------------------------------- floor, world, lights
bpy.ops.mesh.primitive_plane_add(size=6, location=(MIRROR_X, -0.06, -0.0003))
floor = bpy.context.active_object; floor.name = "floor"; floor.data.materials.append(M_FLOOR)

world = scene.world or bpy.data.worlds.new("w"); scene.world = world
world.use_nodes = True
bg = world.node_tree.nodes["Background"]
bg.inputs[0].default_value = (0.004, 0.006, 0.008, 1); bg.inputs[1].default_value = 1.0

def add_light(name, kind, loc, energy, color=(1, 1, 1), size=0.3, target=Vector((MIRROR_X, -0.064, 0.02))):
    ld = bpy.data.lights.new(name, kind)
    ld.energy = energy; ld.color = color
    if kind == "AREA": ld.size = size; ld.shape = "SQUARE"
    o = bpy.data.objects.new(name, ld); scene.collection.objects.link(o)
    o.location = loc
    d = target - Vector(loc)
    o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
    return o
KEY = add_light("keylight", "AREA", (-0.45, 0.25, 0.55), 9, (1.0, 0.96, 0.9), 0.5)
RIM1 = add_light("rim_teal", "AREA", (0.35, 0.35, 0.18), 12, (0.25, 1.0, 0.8), 0.3)
RIM2 = add_light("rim_warm", "AREA", (-0.5, -0.55, 0.2), 2.5, (1.0, 0.55, 0.35), 0.3)
TOP = add_light("top", "AREA", (MIRROR_X, -0.064, 0.7), 2, (0.8, 0.9, 1.0), 0.6)
for _k, _x in enumerate((-0.19, -0.005)):
    _l = add_light(f"rgb_under{_k}", "POINT", (_x, -0.064, 0.004), 6, (1, 0.2, 0.6))
    _l.data.shadow_soft_size = 0.03; RGB_LIGHTS.append(_l)

# ---------------------------------------------------------------- camera
cam_d = bpy.data.cameras.new("cam"); cam_d.lens = 55; cam_d.dof.use_dof = True; cam_d.dof.aperture_fstop = 11
cam = bpy.data.objects.new("cam", cam_d); scene.collection.objects.link(cam); scene.camera = cam
tgt = bpy.data.objects.new("camtarget", None); scene.collection.objects.link(tgt)
tr = cam.constraints.new("TRACK_TO"); tr.target = tgt; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
cam_d.dof.focus_object = tgt

# ---------------------------------------------------------------- render settings
w, hgt = [int(v) for v in RES.split("x")]
scene.render.resolution_x = w; scene.render.resolution_y = hgt; scene.render.resolution_percentage = 100
scene.render.fps = FPS
try:
    scene.render.engine = "BLENDER_EEVEE"
except Exception:
    scene.render.engine = "BLENDER_EEVEE_NEXT"
try:
    scene.eevee.taa_render_samples = SAMPLES
except Exception: pass
for attr, val in (("use_raytracing", False), ("use_shadows", True)):
    try: setattr(scene.eevee, attr, val)
    except Exception: pass
scene.view_settings.view_transform = "AgX"
try: scene.view_settings.look = "AgX - Medium High Contrast"
except Exception: pass
scene.render.image_settings.file_format = "PNG"
scene.render.film_transparent = False

# ---------------------------------------------------------------- helpers for animation
def ease(t):  # smoothstep ease in-out
    t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def ease_out(t):
    t = max(0.0, min(1.0, t)); return 1 - (1 - t) ** 3
def lerp(a, b, t): return a + (b - a) * t
def rng(t, a, b): return (t - a) / (b - a)

def set_explode(amount, spread_caps=1.0):
    """amount 0..1: separate layers vertically"""
    for h in ("left", "right"):
        P = PARTS[h]
        for name, dz in (("bottom", -0.030), ("shell", 0.0), ("keyplate", 0.028)):
            o = P[name]; b = Vector(o["base_loc"]); o.location = (b.x, b.y, b.z + dz * amount)
        if "cover" in P:
            o = P["cover"]; b = Vector(o["base_loc"]); o.location = (b.x, b.y, b.z + 0.070 * amount)
        if "knob" in P:
            o = P["knob"]; b = Vector(o["base_loc"]); o.location = (b.x, b.y, b.z + 0.070 * amount * spread_caps)
        for c in caps[h]:
            b = Vector(c["base_loc"]); c.location = (b.x, b.y, b.z + 0.060 * amount * spread_caps + 0.0)
    _explode_extras(amount)

def _explode_extras(amount):
    for o, dz in EXTRAS:
        b = Vector(o["base_loc"]); o.location = (b.x, b.y, b.z + dz * amount)
    floor.location.z = -0.0003 - 0.033 * amount
    global EXPL; EXPL = amount
    update_rgb(TNOW, 1.0)

def set_press(h, wave_pos, width=0.05, base_dir=(1, 0)):
    """key press ripple: wave_pos in metres along x"""
    for c in caps[h]:
        b = Vector(c["base_loc"])
        d = abs(c.matrix_world.translation.x - wave_pos)
        k = max(0.0, 1 - d / width)
        c.location = (b.x, b.y, b.z - CAP_TRAVEL * ease(k))

def set_tent(deg, with_legs=True):
    for h, sign in (("left", -1), ("right", 1)):
        PIV[h].rotation_euler = (0, math.radians(deg) * sign, 0)

# stand legs (world space)
LEGS = []
def make_leg(name, hinge_local, direction):
    # box length L along +x (or -x) from hinge
    L, wid, th = 0.0656, 0.0206, 0.0016
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x = (v.co.x + 0.5) * L * direction
        v.co.y *= wid; v.co.z *= th
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
    o.data.materials.append(M_ALU)
    return o
LEG_HINGES = {  # world x (outer end of pocket), y centres, per half
    "left": (-0.1407, (-0.0940, -0.0290), -1),
    "right": (-0.0543, (-0.0940, -0.0290), 1),
}
for h, (hx, ys, direction) in LEG_HINGES.items():
    for k, y in enumerate(ys):
        o = make_leg(f"leg_{h}_{k}", None, direction)
        o["half"] = h; o["hx"] = hx; o["hy"] = y; o["dir"] = direction
        LEGS.append(o)

def update_legs(show=True):
    for o in LEGS:
        o.hide_render = not show; o.hide_viewport = not show
        if not show: continue
        h = o["half"]; piv = PIV[h]
        bpy.context.view_layer.update()
        hinge_local = Vector((o["hx"], o["hy"], 0.0044))
        # world = pivot matrix applied on local-to-pivot coords
        p_local = Vector((hinge_local.x - HALF[h]["px"], hinge_local.y, hinge_local.z))
        hw = piv.matrix_world @ p_local
        L = 0.0656
        s = max(-1.0, min(1.0, hw.z / L)) if hw.z > 0.006 else 0.0
        phi = math.asin(s)
        o.location = hw
        o.rotation_euler = (0, phi * o["dir"], 0)

# ---------------------------------------------------------------- shots
KB_CENTER = Vector((MIRROR_X, -0.064, 0.02))

def cam_orbit(t_norm, radius, height, a0, a1, focus=KB_CENTER, lift=0.0):
    a = math.radians(lerp(a0, a1, t_norm))
    cam.location = (focus.x + radius * math.sin(a), focus.y - radius * math.cos(a), height)
    tgt.location = focus + Vector((0, 0, lift))

SHOT_LEN = {1: 6.4, 2: 7.4, 3: 9.4, 4: 5.8, 5: 7.6}


def apply(shot, f):
    t = f / FPS
    L = SHOT_LEN[shot]; u = t / L
    update = True
    # defaults
    set_explode(0.0); set_tent(0.0)
    global TNOW; TNOW = t
    set_explode(0.0)
    for r in RIPPLES: r.hide_render = True
    for h in caps:
        for c in caps[h]:
            pass
    if shot == 1:
        # hero: layers collapse into the assembled keyboard while orbiting
        ex = 1 - ease_out(rng(t, 0.0, 3.4))
        set_explode(ex, 1.0)
        cam_orbit(ease(u), lerp(0.95, 0.62, ease(u)), lerp(0.40, 0.22, ease(u)), -38, 12, lift=lerp(0.015, 0.0, u))
        cam_d.lens = 50
        update_legs(False)
    elif shot == 2:
        # keys macro: glide low over the left half, press ripple left to right
        pos = lerp(-0.275, -0.115, ease(rng(t, 0.5, 6.0)))
        set_press("left", pos, 0.035)
        set_press("right", -999, 0.035)
        x = lerp(-0.250, -0.140, ease(u))
        cam.location = (x - 0.06, -0.24, lerp(0.09, 0.12, u))
        tgt.location = (x + 0.02, -0.055, 0.03)
        cam_d.lens = 70
        update_legs(False)
    elif shot == 3:
        # trackpad: cover lifts away, settles back, camera glides to a macro, touch ripples
        lift = ease_out(rng(t, 0.2, 1.8)) * (1 - ease(rng(t, 3.4, 5.0)))
        P = PARTS["right"]
        o = P["cover"]; b = Vector(o["base_loc"]); o.location = (b.x, b.y, b.z + 0.075 * lift)
        x0, y0 = (CBOX[0] + CBOX[1]) / 2, (CBOX[2] + CBOX[3]) / 2
        a = ease(u)
        cam.location = (lerp(x0 + 0.13, x0 + 0.045, a), lerp(y0 - 0.23, y0 - 0.11, a), lerp(0.19, 0.115, a))
        tgt.location = (x0, y0, 0.03)
        cam_d.lens = lerp(55, 70, a)
        update_ripples(t, 5.4)
        update_legs(False)
    elif shot == 4:
        # stands: tent through three angles
        ang = 0.0
        seg = [(0.3, 1.3, 0, 6), (1.9, 2.9, 6, 12), (3.5, 4.5, 12, 18)]
        for a, b, d0, d1 in seg:
            if t >= a: ang = lerp(d0, d1, ease(rng(t, a, b)))
        set_tent(ang)
        update_legs(True)
        cam_orbit(ease(u), 0.42, lerp(0.045, 0.07, u), lerp(-25, 25, u), lerp(-25, 25, u) * 0 + 25, lift=0.0)
        a_ = lerp(-28, 22, ease(u))
        cam.location = (MIRROR_X + 0.45 * math.sin(math.radians(a_)), -0.064 - 0.45 * math.cos(math.radians(a_)), lerp(0.09, 0.12, u))
        tgt.location = (MIRROR_X, -0.064, 0.012)
        cam_d.lens = 50
        if os.environ.get('SIDE'):
            cam.location = (MIRROR_X, -0.6, 0.03); tgt.location = (MIRROR_X, -0.064, 0.03); cam_d.lens = 60
    elif shot == 5:
        # finale: layers explode and the camera pulls back
        ex = ease(rng(t, 0.6, 4.2))
        set_explode(ex, 1.0)
        a = ease(u)
        cam_orbit(a, lerp(0.40, 0.78, a), lerp(0.16, 0.34, a), lerp(12, -28, a), lerp(12, -28, a) * 0 - 28, lift=lerp(0.0, 0.03, a))
        a_ = lerp(14, -26, a)
        cam.location = (MIRROR_X + lerp(0.40, 0.80, a) * math.sin(math.radians(a_)), -0.064 - lerp(0.40, 0.80, a) * math.cos(math.radians(a_)), lerp(0.17, 0.36, a))
        tgt.location = (MIRROR_X, -0.064, lerp(0.0, 0.03, a))
        cam_d.lens = 50
        update_legs(False)
    # keep hero light consistent
    bpy.context.view_layer.update()

print("COVERW", [round(c*1000,1) for c in (cover.matrix_world.translation.x, cover.matrix_world.translation.y, cover.matrix_world.translation.z)], [round(v*1000,2) for v in cover.dimensions])
# ---------------------------------------------------------------- go
def main():
    L = SHOT_LEN[SHOT]
    n = int(round(L * FPS))
    scene.frame_start = 0; scene.frame_end = n - 1
    if STILL is not None:
        f = STILL
        apply(SHOT, f)
        if "--top" in argv:
            cam.location = (arg('--tx', MIRROR_X, float), arg('--ty', -0.064, float), arg('--tz', 0.55, float)); tgt.location = (arg('--tx', MIRROR_X, float), arg('--ty', -0.064, float) + 0.0001, 0.0); cam_d.lens = arg('--lens', 50, float); bpy.context.view_layer.update()
        import time as _t
        scene.render.filepath = os.path.join(OUT, f"still_s{SHOT}_{f:04d}_{int(_t.time())%100000}.png")
        bpy.ops.render.render(write_still=True)
        return
    d = os.path.join(OUT, f"s{SHOT}")
    os.makedirs(d, exist_ok=True)
    f0 = arg("--from", 0, int); f1 = arg("--to", n - 1, int)
    for f in range(f0, f1 + 1):
        apply(SHOT, f)
        scene.render.filepath = os.path.join(d, f"{f:04d}.png")
        bpy.ops.render.render(write_still=True)
        print("FRAME", SHOT, f, "/", n - 1, flush=True)


main()
