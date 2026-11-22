# V21 stand pockets: inner-only half-sphere finger scoops

The user requested keeping the half-sphere finger scoops ONLY at the inner end of each pocket (where the folding leg unfolds towards the center of the desk) and removing the outer scoops (at the hinge end):
- **Left half**: Keep scoop at `x1 = 130.5` (inner edge). Remove scoop at `x0 = 64.9` (outer pinky edge).
- **Right half**: Keep scoop at `x0 = 51.9` (inner edge). Remove scoop at `x1 = 117.5` (outer pinky edge).

## Changes
- **Pocket scoop positioning**:
  - `inner_xc = x1 if side == 'left' else x0`
  - Pocket outer ends return to crisp, flat pocket boundaries at the stand hinges.
  - Pocket inner ends retain the smooth half-spherical thumb scoop (`R = 6.4 mm`) for effortlessly catching the free end of the folding leg.
- **Roof & pin clearance**:
  - Stand pocket block `adds` inside the case updated to only add roof material over the inner scoop.
  - Keeps all 130 CAD clearance checks passing (0 FAIL).

<!-- MORE -->

## Verification
- Rebuild cases: `python case/v21/build_v21.py`.
- Run checks: `python case/v21/check_v21.py` (130 checks run, 0 FAIL).
- Re-slice `Sofle_V21_ALL_PARTS.gcode.3mf` and `Sofle_V21_left_case.gcode.3mf`, `Sofle_V21_right_case.gcode.3mf`.
- Update SolidCraft live session and Bambu Studio.
