# V21: Shift Left OLED Screen Cutout +0.5 mm to the Right

Move the OLED display cutout on the left keyboard hood by `+0.5 mm` along the X-axis (to the right):
- Previous window bounds: `x = 126.3 .. 134.5 mm` (`y = 81.0 .. 106.8 mm`)
- New window bounds: `x = 126.8 .. 135.0 mm` (`y = 81.0 .. 106.8 mm`)

## Changes
- Update `OLED_WIN` in `case/v21/params.py`:
  - `OLED_WIN = (126.8, 135.0, 81.0, 106.8, 0.8)`
- Rebuild keyplates and verify all 130 CAD clearance checks pass.

<!-- MORE -->

## Verification
- Run `python case/v21/build_v21.py`.
- Run `python case/v21/check_v21.py` (all 130 checks passing, 0 FAIL).
- Re-slice `Sofle_V21_ALL_PARTS.gcode.3mf`.
- Update SolidCraft live model and Bambu Studio.
