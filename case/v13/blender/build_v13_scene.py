"""Build V13 component knolling layout & 3 tented folding leg copies in Blender.

Creates:
1. Disassembled component knolling layout (V13_Layout) flanking the flat build.
2. Three complete assembled copies angled on the folding leg stands at:
   - Level 1 (E1): 11.89 deg tenting (stand pivot -25 deg)
   - Level 2 (E2): 21.52 deg tenting (stand pivot -45 deg)
   - Level 3 (E3): 38.18 deg tenting (stand pivot -80 deg)
   with all internal components and folding legs.

All components share existing mesh datablocks (zero duplicate vertex memory).
"""
import bpy, math, mathutils, numpy as np

def build_all(sc_name="V13_Component_Fit"):
    sc = bpy.data.scenes.get(sc_name)
    if not sc:
        print(f"Scene {sc_name} not found")
        return

    # Clean previous V13 layout / tented collections if they exist
    for cname in ["V13_Layout", "V13_Tented_E1", "V13_Tented_E2", "V13_Tented_E3"]:
        old_c = bpy.data.collections.get(cname)
        if old_c:
            for o in list(old_c.objects):
                bpy.data.objects.remove(o, do_unlink=True)
            sc.collection.children.unlink(old_c)
            bpy.data.collections.remove(old_c)

    # Reference roots in V13_Component_Fit
    lr = bpy.data.objects.get("V13_left_root")
    rr = bpy.data.objects.get("V13_right_root")
    if not lr or not rr:
        print("V13 reference roots not found!")
        return

    # -------------------------------------------------------------
    # 1. Knolling Component Layout (Disassembled next to the build)
    # -------------------------------------------------------------
    c_layout = bpy.data.collections.new("V13_Layout")
    sc.collection.children.link(c_layout)

    # Offset for knolling:
    # Left build is at x=0..0.153, Right build is at x=0.173..0.356
    # Left components laid out to the left: x = -0.18 .. -0.38
    # Right components laid out to the right: x = +0.38 .. +0.58
    def place_knolled_part(orig_ob, target_loc, target_rot=(0,0,0), target_coll=c_layout):
        new_ob = bpy.data.objects.new(f"layout_{orig_ob.name}", orig_ob.data)
        target_coll.objects.link(new_ob)
        new_ob.location = target_loc
        new_ob.rotation_euler = target_rot
        return new_ob

    # Left components layout (placed to the left of the left build, y centered around 0.0)
    # We display them spaced out on the floor (z = 0)
    left_items = {
        "left_case_V13": ((-0.20, -0.08, 0.0), (0, 0, 0)),
        "left_keyplate_V13": ((-0.20, 0.08, -0.01922), (0, 0, 0)),  # offset so plate rests on floor
        "left_pcb": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
        "left_battery": ((-0.36, 0.06, -0.0075), (0, 0, 0)),
        "left_switch_bottom": ((-0.20, 0.08, -0.01922), (0, 0, 0)),
        "left_switch_top": ((-0.20, 0.08, -0.01922), (0, 0, 0)),
        "left_switch_stems": ((-0.20, 0.08, -0.01922), (0, 0, 0)),
        "left_keycaps": ((-0.20, 0.08, -0.01922), (0, 0, 0)),
        "left_mcu_sockets": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
        "left_mcu_board": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
        "left_oled_module": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
        "left_oled_hood_V13": ((-0.36, -0.08, -0.02432), (0, 0, 0)),
        "left_encoder": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
        "left_encoder_knob": ((-0.36, -0.08, -0.01922), (0, 0, 0)),
    }
    for name, (loc, rot) in left_items.items():
        ob = bpy.data.objects.get(name)
        if ob:
            place_knolled_part(ob, loc, rot)

    # Right components layout (placed to the right of the right build)
    right_items = {
        "right_case_V13": ((0.38, -0.08, 0.0), (0, 0, 0)),
        "right_keyplate_V13": ((0.38, 0.08, -0.01922), (0, 0, 0)),
        "right_trackpad_cover_V13": ((0.54, 0.08, -0.03172), (0, 0, 0)),
        "right_pcb": ((0.54, -0.08, -0.01922), (0, 0, 0)),
        "right_battery": ((0.54, -0.02, -0.0075), (0, 0, 0)),
        "right_switch_bottom": ((0.38, 0.08, -0.01922), (0, 0, 0)),
        "right_switch_top": ((0.38, 0.08, -0.01922), (0, 0, 0)),
        "right_switch_stems": ((0.38, 0.08, -0.01922), (0, 0, 0)),
        "right_keycaps": ((0.38, 0.08, -0.01922), (0, 0, 0)),
        "right_mcu_board": ((0.54, -0.08, -0.01922), (0, 0, 0)),
        "right_tps65_pcb": ((0.54, 0.08, -0.03172), (0, 0, 0)),
        "right_tps65_mylar": ((0.54, 0.08, -0.03172), (0, 0, 0)),
    }
    for name, (loc, rot) in right_items.items():
        ob = bpy.data.objects.get(name)
        if ob:
            place_knolled_part(ob, loc, rot)

    print("Created V13_Layout with disassembled components")

    # -------------------------------------------------------------
    # 2. Three Angled Copies on Folding Legs (E1, E2, E3)
    # -------------------------------------------------------------
    # Geometry of stand attachment to case (in case-local meters):
    # Left stands at x=0.0652, front y=0.0312, rear y=0.0962, z=0.0054
    # Right stands at x=0.1172, front y=0.0312, rear y=0.0962, z=0.0054
    STAND_ATTACH = {
        "left": {
            "front": (0.0652, 0.0312, 0.0054, math.radians(-90)),
            "rear":  (0.0652, 0.0962, 0.0054, math.radians(-90)),
        },
        "right": {
            "front": (0.1172, 0.0312, 0.0054, math.radians(90)),
            "rear":  (0.1172, 0.0962, 0.0054, math.radians(90)),
        }
    }

    # Stance parameters:
    # E1: 11.89 deg tilt, stand pivot -25 deg, leg loc (0, 36.1, -9.5) mm
    # E2: 21.52 deg tilt, stand pivot -45 deg, leg loc (0, 33.1, -13.7) mm
    # E3: 38.18 deg tilt, stand pivot -80 deg, leg loc (0, 25.1, -17.9) mm
    STANCES = [
        ("V13_Tented_E1", "E1", 11.89, -25.0, (0.0, 0.0361, -0.0095), -0.22),
        ("V13_Tented_E2", "E2", 21.52, -45.0, (0.0, 0.0331, -0.0137), -0.42),
        ("V13_Tented_E3", "E3", 38.18, -80.0, (0.0, 0.0251, -0.0179), -0.62),
    ]

    for coll_name, tag, tent_deg, pivot_deg, leg_loc, row_y in STANCES:
        coll = bpy.data.collections.new(coll_name)
        sc.collection.children.link(coll)

        for side in ("left", "right"):
            orig_root = bpy.data.objects[f"V13_{side}_root"]
            root = bpy.data.objects.new(f"V13_{side}_root_{tag}", None)
            coll.objects.link(root)

            # Calculate tenting rotation & floor contact height:
            # Case width ~ 0.1534 m. When tilted by tent_deg about the outer bottom edge:
            # Left tilts clockwise in Y (negative angle); Right tilts CCW in Y (positive angle)
            tilt_sign = -1.0 if side == "left" else 1.0
            tilt_rad = math.radians(tent_deg) * tilt_sign

            # Position each pair side-by-side along X, at Y = row_y
            # When tilted, the outer edge rests on the floor (z = 0)
            # For left: outer edge is at case x = 0.
            # For right: outer edge is at case x = 0.1824.
            if side == "left":
                base_x = -0.08
                # Pivot around (0, 0, 0)
                root.location = (base_x, row_y, 0.0)
                root.rotation_euler = (0, tilt_rad, 0)
            else:
                base_x = 0.08
                # Pivot around right outer edge (x=0.1824) to keep it at z=0:
                cw = 0.1824
                # After rotating by +tilt_rad, the outer edge drops by cw * sin(tilt).
                # To keep outer edge at z=0, lift root by cw * sin(tilt):
                lift_z = cw * math.sin(math.radians(tent_deg))
                root.location = (base_x, row_y, lift_z)
                root.rotation_euler = (0, tilt_rad, 0)

            # Duplicate all printed parts and components (linked mesh data)
            for child in orig_root.children:
                if child.type != 'MESH' or "section" in child.name:
                    continue
                new_ob = bpy.data.objects.new(f"{child.name}_{tag}", child.data)
                new_ob.parent = root
                new_ob.location = child.location.copy()
                new_ob.rotation_euler = child.rotation_euler.copy()
                coll.objects.link(new_ob)

            # Build folding legs under the case
            for pos in ("front", "rear"):
                att_x, att_y, att_z, att_rz = STAND_ATTACH[side][pos]
                stand_empty = bpy.data.objects.new(f"stand_{side}_{pos}_{tag}", None)
                stand_empty.parent = root
                stand_empty.location = (att_x, att_y, att_z)
                stand_empty.rotation_euler = (0, 0, att_rz)
                coll.objects.link(stand_empty)

                # Stand base & rubber
                for base_name, bloc in [("stand_L_front_base", (0.0, 0.0325, -0.0012)),
                                        ("stand_L_front_base_rubber", (0.0, 0.0620, -0.0012))]:
                    src_ob = bpy.data.objects.get(base_name)
                    if src_ob:
                        b_ob = bpy.data.objects.new(f"{side}_{pos}_{base_name}_{tag}", src_ob.data)
                        b_ob.parent = stand_empty
                        b_ob.location = bloc
                        coll.objects.link(b_ob)

                # Stand leg
                src_leg = bpy.data.objects.get("stand_L_front_leg")
                if src_leg:
                    l_ob = bpy.data.objects.new(f"{side}_{pos}_leg_{tag}", src_leg.data)
                    l_ob.parent = stand_empty
                    l_ob.location = leg_loc
                    coll.objects.link(l_ob)

                # Stand pivot + panel + panel rubber
                pivot_empty = bpy.data.objects.new(f"{side}_{pos}_pivot_{tag}", None)
                pivot_empty.parent = stand_empty
                pivot_empty.location = (0.0, 0.0, -0.0037)
                pivot_empty.rotation_euler = (math.radians(pivot_deg), 0, 0)
                coll.objects.link(pivot_empty)

                for pan_name, ploc in [("stand_L_front_panel", (0.0, 0.030, 0.0)),
                                       ("stand_L_front_panel_rubber", (0.0, 0.056, 0.0))]:
                    src_pan = bpy.data.objects.get(pan_name)
                    if src_pan:
                        p_ob = bpy.data.objects.new(f"{side}_{pos}_{pan_name}_{tag}", src_pan.data)
                        p_ob.parent = pivot_empty
                        p_ob.location = ploc
                        coll.objects.link(p_ob)

        print(f"Created {coll_name} ({tent_deg} deg tenting)")

if __name__ == '__main__':
    build_all()
