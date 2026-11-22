# V21 battery bay: wire pass-through gap

The user requested adding a place/gap for the battery wires to pass at the top area of the battery. Currently, the battery retention ring (`BAT_RING_W = 1.2 mm`, `BAT_RING_TOP = 6.0 mm`) forms a continuous 4 mm tall wall around the battery, forcing wires to climb over the wall.

## Changes
- **Battery ring wire gap (`BAT_WIRE_GAP`)**: Cut an opening through the top (+Y) wall of the battery retention ring:
  - **Right case**: `x = 18.0` to `34.5` mm (width 16.5 mm), positioned along the top edge (`y = 93.7`), pointing towards the MCU and power switch.
  - **Left case**: `x = 70.0` to `84.5` mm (width 14.5 mm), along the top edge (`y = 83.7`), pointing towards the controller board.
- **Vertical clearance**: The gap opens the wall down to the case floor level (`z = FLOOR = 2.0 mm`), providing 7.45 mm of vertical headroom (`z = 2.0` to `PCB_BOT = 9.45 mm`) for 2-wire JST / silicone leads to route flat and unpinched.
- **Battery retention preserved**: Retention walls on the remaining 3 sides plus the opposite corner hold the 603040 cell securely in its 0.8 mm recess.

<!-- MORE -->

## Verification
- Rebuild cases: `python case/v21/build_v21.py`.
- Run checks: `python case/v21/check_v21.py` (all 130 checks passing, 0 FAIL).
- Re-slice `Sofle_V21_ALL_PARTS.gcode.3mf` and `Sofle_V21_right_case.gcode.3mf`, `Sofle_V21_left_case.gcode.3mf`.
- Update SolidCraft live session and Bambu Studio.
