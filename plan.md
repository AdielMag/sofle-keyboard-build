# V21 right keyplate wing: beef up frame width

The user requested making the right top keyplate under the trackpad area beefier in width (XY plane, not height/thickness). Currently `FRAME_W = 2.5 mm`, leaving a narrow 2.5 mm perimeter strip. We increase `FRAME_W` to 5.0 mm (doubling the width) and enlarge screw pads to `WING_PAD_R = 4.2 mm`.

## Changes
- **Wider frame rim**: Increase `FRAME_W` from 2.5 mm to 5.0 mm. The rim under the trackpad cover grows from 2.5 mm to 5.0 mm width, adding +68% solid plastic area (636 mm² -> 1073 mm²). It overlaps the 2.0 mm case ledge and extends 2.75 mm inward as a stiff, rigid flange.
- **Enlarged screw pads**: `WING_PAD_R` enlarged to 4.2 mm (OD 8.4 mm), seamlessly blending with the 5.0 mm rim.
- **Generous internal opening**: The central cut remains 49.4 mm x 71.9 mm, leaving ample room for battery clearance (7.0 mm below plate) and the TPS65 ribbon cable to the MCU notch.
- **Plate height preserved**: Stays at standard 1.8 mm thickness.

<!-- MORE -->

## Verification
- Rebuild parts: `python case/v21/build_v21.py`.
- Run checks: `python case/v21/check_v21.py` (all 130 checks passing, 0 FAIL).
- Re-slice `Sofle_V21_ALL_PARTS.gcode.3mf` and `Sofle_V21_right_keyplate.gcode.3mf`.
- Update SolidCraft live session and reload Bambu Studio.
