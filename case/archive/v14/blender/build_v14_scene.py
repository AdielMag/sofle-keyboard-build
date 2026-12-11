"""Rebuild V14 knolling layout + 3 tented copies (E1 11.89, E2 21.52, E3 38.18 deg) in V14_Component_Fit.
Run inside Blender. Uses linked mesh datablocks from the V14 roots; legs come from the V13/V12 stand objects."""
import bpy, math, numpy as np, mathutils

def build_all(sc_name="V14_Component_Fit", cover_stl=None):
    sc = bpy.data.scenes[sc_name]
    for cname in ("V14_Layout", "V14_Tented_E1", "V14_Tented_E2", "V14_Tented_E3"):
        c = bpy.data.collections.get(cname)
        if c:
            for o in list(c.objects): bpy.data.objects.remove(o, do_unlink=True)
            if cname in [x.name for x in sc.collection.children]: sc.collection.children.unlink(c)
            bpy.data.collections.remove(c)
    roots = {s: next(o for o in sc.objects if o.name.startswith(f"V14_{s}_root")) for s in ("left", "right")}

    def parts(side):
        return [o for o in roots[side].children if o.type == 'MESH']

    def bbox_min(ob):
        a = np.empty(len(ob.data.vertices) * 3); ob.data.vertices.foreach_get("co", a)
        a = a.reshape(-1, 3); return a.min(0), a.max(0)

    # ---------- knolling ----------
    cl = bpy.data.collections.new("V14_Layout"); sc.collection.children.link(cl)
    groups = {
        "left": [["case"], ["keyplate"], ["pcb", "sockets", "mcu"], ["sw_bot", "sw_top", "sw_stem", "keycaps"], ["battery"], ["knob"]],
        "right": [["case"], ["keyplate"], ["trackpad_cover"], ["pcb", "sockets", "mcu"], ["sw_bot", "sw_top", "sw_stem", "keycaps"], ["battery"]],
    }
    for side, sgn in (("left", -1), ("right", 1)):
        ps = {o.name.split(f"v14_{side}_")[1].split(".")[0]: o for o in parts(side)}
        for i, grp in enumerate(groups[side]):
            col, row = i % 2, i // 2
            x0 = sgn * (0.30 + 0.20 * col) - (0.0 if sgn > 0 else 0.153)
            y0 = -0.06 + 0.15 * row
            # keep exploded stack parts of one group co-registered: use group bbox min
            mins = []
            for n in grp:
                if n in ps:
                    mn, mx = bbox_min(ps[n]); mins.append(mn)
            gmin = np.min(mins, axis=0)
            for n in grp:
                if n not in ps: continue
                o = ps[n]
                new = bpy.data.objects.new(f"layout_{o.name}", o.data); cl.objects.link(new)
                new.location = (x0 - gmin[0], y0 - gmin[1], -gmin[2] + (0.0 if n not in ("sw_top", "sw_stem", "keycaps") else 0.0))
    # ---------- tented ----------
    ref_names = ("stand_L_front_base", "stand_L_front_base_rubber", "stand_L_front_leg", "stand_L_front_panel", "stand_L_front_panel_rubber")
    STAND = {"left": {"front": (0.0652, 0.0312, 0.0054, -90), "rear": (0.0652, 0.0962, 0.0054, -90)},
             "right": {"front": (0.1172, 0.0312, 0.0054, 90), "rear": (0.1172, 0.0962, 0.0054, 90)}}
    STANCES = [("V14_Tented_E1", "E1", 11.89, -25.0, (0.0, 0.0361, -0.0095), -0.22),
               ("V14_Tented_E2", "E2", 21.52, -45.0, (0.0, 0.0331, -0.0137), -0.42),
               ("V14_Tented_E3", "E3", 38.18, -80.0, (0.0, 0.0251, -0.0179), -0.62)]
    for cname, tag, deg, piv, leg_loc, row_y in STANCES:
        coll = bpy.data.collections.new(cname); sc.collection.children.link(coll)
        for side in ("left", "right"):
            root = bpy.data.objects.new(f"V14_{side}_root_{tag}", None); coll.objects.link(root)
            if side == "left":
                root.location = (-0.08, row_y, 0.0); root.rotation_euler = (0, math.radians(-deg), 0)
            else:
                root.location = (0.08, row_y, 0.1824 * math.sin(math.radians(deg))); root.rotation_euler = (0, math.radians(deg), 0)
            for ch in parts(side):
                n = bpy.data.objects.new(f"{ch.name}_{tag}", ch.data); n.parent = root
                n.location = ch.location.copy(); coll.objects.link(n)
            for pos in ("front", "rear"):
                ax, ay, az, rz = STAND[side][pos]
                se = bpy.data.objects.new(f"stand_{side}_{pos}_{tag}", None); se.parent = root
                se.location = (ax, ay, az); se.rotation_euler = (0, 0, math.radians(rz)); coll.objects.link(se)
                for bn, bl in (("stand_L_front_base", (0, 0.0325, -0.0012)), ("stand_L_front_base_rubber", (0, 0.062, -0.0012))):
                    s = bpy.data.objects.get(bn)
                    if s:
                        o = bpy.data.objects.new(f"{side}_{pos}_{bn}_{tag}", s.data); o.parent = se; o.location = bl; coll.objects.link(o)
                s = bpy.data.objects.get("stand_L_front_leg")
                if s:
                    o = bpy.data.objects.new(f"{side}_{pos}_leg_{tag}", s.data); o.parent = se; o.location = leg_loc; coll.objects.link(o)
                pe = bpy.data.objects.new(f"{side}_{pos}_pivot_{tag}", None); pe.parent = se
                pe.location = (0, 0, -0.0037); pe.rotation_euler = (math.radians(piv), 0, 0); coll.objects.link(pe)
                for pn, pl in (("stand_L_front_panel", (0, 0.030, 0)), ("stand_L_front_panel_rubber", (0, 0.056, 0))):
                    s = bpy.data.objects.get(pn)
                    if s:
                        o = bpy.data.objects.new(f"{side}_{pos}_{pn}_{tag}", s.data); o.parent = pe; o.location = pl; coll.objects.link(o)
    print("built V14 layout + tents")
