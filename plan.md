# V21 stand pockets: +1 mm deeper & half-sphere finger scoops

Per the user's feedback, the stand pockets are made 1 mm deeper (to eliminate desk rattle) and feature elegant half-sphere finger scoops at the pocket ends to easily catch and unfold the stand legs.

## Changes
- **Pocket depth +1.0 mm (`POCKET_D: 5.4 -> 6.4 mm`)**:
  - Increases pocket cut depth to `6.4 mm`.
  - Recesses the folding stand body + 3M adhesive tape completely below the desk plane, eliminating desk rocking and rattle.
- **Half-sphere finger scoops (`POCKET_SCOOP_R = 6.4 mm`)**:
  - Smooth half-spherical thumb bowls (radius `6.4 mm`, diameter `12.8 mm`) carved at both short ends of every pocket (`x0` and `x1`, `yc = (y0 + y1) / 2`).
  - Forms a comfortable, dished thumb recess that lets you slide a fingertip smoothly under the leg to pop it open effortlessly.
- **Pin reliefs on pocket roof**:
  - Case inner ceiling includes dedicated keepout reliefs for MCU solder pins (`z = 6.95..9.45 mm`) and encoder lugs down to `PCB_BOT - 2.7 mm`.
  - Maintains 0.35–0.5 mm of solid plastic roof while ensuring full `+0.2 mm` clearance to all pins.

## Answers to user questions
1. **The 12 green stepped pieces**: Flanged spacer rings (sleeves). They drop through the `d4.1 mm` PCB holes so M2 kit screws clamp the keyplate directly against solid `OD 7.0 mm` case bosses, eliminating fragile printed pins.
2. **Reset button clearance**: `4.30 mm` gap between the battery retention ring and RSW1 solder pins (and `6.00 mm` to the raw cell). Zero overlap.

<!-- MORE -->

## Verification
- Rebuild cases: `python case/v21/build_v21.py`.
- Run checks: `python case/v21/check_v21.py` (130 checks run, 0 FAIL).
- Re-slice `Sofle_V21_ALL_PARTS.gcode.3mf` and `Sofle_V21_left_case.gcode.3mf`, `Sofle_V21_right_case.gcode.3mf`.
- Update SolidCraft live session and Bambu Studio.
