# Sofle V21 - slim wrap-around case (full parametric rebuild)

V21 rebuilds both halves from scratch: `build_v21.py` with shapely 2D and manifold3d solids, not more mesh patches on V20. The plan-view footprint, stand pockets, strip recesses, USB-C / switch x positions, hood window and encoder positions all carry over from V20. Everything above the PCB sits **6.47 mm lower**.

![V21 vs V20 height (right half, front elevation)](renders/v21_vs_v20_height.png)

## What changed vs V20 (user requests)

| Request | V21 |
|---|---|
| Too tall | Keycap / trackpad top **32.72 -> 26.25** (-6.47). Low wall top 17.05. Cause in V20: the battery sat on a 7.5 mm floor that only existed to roof the stand pockets. V21 puts the battery **beside** the pockets on a 1.2 mm floor. |
| Top plate sits on the walls, edges flex, warp and gap | The keyplate now drops **inside** the case wall (0.25 gap) onto a continuous 2.0 mm inner ledge, with a 1.0 mm lip above the plate. The right trackpad cover and the left OLED hood drop into the case the same way: the case wall rises around them to their top, so the outside is one continuous skin. |
| Plate edges could lift / curl / shift | **Edge snap fingers**: a 12 mm in-plane finger cut from the plate edge (slot 0.8) ends in a small nub that clicks into a groove in the case wall, 10 per left plate and 9 per right, about every 38 mm. The 30 degree lift face stops the plate lifting; a flat tool at a finger pries it off again. Edge inserts do not fit (wall to PCB edge is 4.9 mm; an M2 insert boss needs 5.6). The screws and the 0.25 mm gap stay. |
| Insert holes broke | The thin through-PCB pins (OD 3.6 / bore 2.3 = 0.65 mm wall) are gone. Inserts go in **OD 7.0 bosses** under the PCB (d3.2 pilot, top flush with the PCB bottom), which is what you did by hand. Loose printed **spacer rings** (flange OD 4.45 + a spigot through the d4.1 PCB hole onto the boss/insert) take the clamping load, so the PCB is trapped, not squeezed. The screw head sits in a d3.9 x 1.2 counterbore (ISO 7380 button head, dk 3.5 / k 1.3), so the **M2x8** screws from the kit engage 2.6 mm (no new screws needed). Trackpad cover posts went from OD 5.0 to 5.4 and moved 1.2 mm inward so the insert hole keeps a 1.1 mm wall to the outside (V20 had 0.15). |
| Trackpad touches the keycaps | The cover edge moved from x 63.4 to 61.89: **1.50 mm** to an 18.2 mm cap base (V20: 0.00). Over the right controller the lid has no side wall (decision 2), so the board edge (x 61.98) sits 0.09 mm past the lid edge, inside the gap. |
| Battery under the reset button | Right battery bay at x 5..35 in the wing (bay edge x 36.7). RSW1 pins are at x 42.0, and `check_v21.py` fails if the bay passes x 38. |

## Stack (z from the desk, mm)

| | V20 | V21 |
|---|---|---|
| stand pocket / roof | 0..5.4 / ..7.5 | 0..5.4 / ..6.6 |
| battery 603040 | 7.5..13.5 | 1.2..7.2 (bay recess in a 2.0 floor) |
| hot-swap sockets | 14.07..15.92 | 7.60..9.45 |
| PCB | 15.92..17.52 | 9.45..11.05 |
| plate (1.8, 1.4 seat) | 20.72..22.52 | 14.25..16.05 |
| wall top | 20.71 (plate on top) | 17.05 low / 26.25 wing / 26.05 hood |
| keycaps / trackpad / hood | 32.72 / 32.72 / 32.52 | 26.25 / 26.25 / 26.05 |

## Parts (`one-piece/`, case frame = V20 frame; `_PRINT` files are in print orientation)

| Part | File | Print (A1 0.4, 0.20 Std, PLA, 15 %, 2 walls, seam back) |
|---|---|---|
| left case | `sofle_v21_left_case.stl` | 1 h 38, 55.7 g, no supports |
| right case | `sofle_v21_right_case.stl` | 1 h 54, 68.1 g, no supports |
| left keyplate + OLED hood + knob cover | `sofle_v21_left_keyplate_PRINT.stl` | 1 h 09, 21.6 g, supports on build plate (hood lid) |
| right keyplate (with the trackpad frame) | `sofle_v21_right_keyplate_PRINT.stl` | 49 min, 14.7 g |
| trackpad cover, skin down | `sofle_v21_right_trackpad_cover_PRINT_skin_down.stl` | 29 min, 12.5 g |
| plate spacer rings x12 (10 used), print flange-down | `sofle_v21_plate_spacers_x12_PRINT.stl` | 10 min, 0.7 g |
| all coupons A+B+C+D + rings | `coupons/*.stl` | 1 h 09, 26.7 g together (`Sofle_V21_coupons_ALL`) |
| coupons A + B (+ the spacer rings) | `coupons/*.stl` | 32 min, 8.6 g together (`Sofle_V21_coupons_AB`) |
| coupons C (snap strip) + D (wing boss & snap lid corner) | `coupons/*.stl` | 47 min, 17.8 g together (`Sofle_V21_coupons_CD`) |

Sliced projects: `slicer/Sofle_V21_*.gcode.3mf` (`slice_v21.py`, Bambu Studio CLI, orientation kept as stored).

## Fasteners and assembly

- Keyplate: M2x8 (kit) through the counterbore -> spacer ring -> PCB hole -> M2 insert in the case boss. Left TH3..TH7 (5). Right TH3..TH6 (4). Right TH7 sits at the cover edge, so it gets a boss and a spacer ring but no screw.
- Trackpad wing: 4x M2x5 (from the kit) from **above** through d3.9 counterbores in the keyplate frame into M2 heat-set inserts in 4 case floor bosses (OD 7.0, d3.2 x 3.8 pilot). Screws flush in the plate. Clamps the cantilever wing firmly to the case floor.
- Trackpad cover: snap-in lid. 5 in-plane snap fingers in its bottom 4.0 mm flange click into matching grooves in the tall case wall. No screws into the cover, no holes in the bottom shell. Pockets in the cover underside clear the 4 wing screw heads. Pry off with a spudger/pick for service.
- The plate rests on the spacer rings and case ledge; edge snap fingers around both plates prevent lifting and warping.
- Order: battery into its bay -> switches into plate, spacer rings on PCB holes, press plate + switches onto PCB sockets -> drop sandwich into case -> M2x8 screws from top -> 4x M2x5 wing screws into case floor bosses -> connect TPS65 cable -> snap trackpad cover into case wall.
- Insert pilots: 3.6-3.8 deep, or 3.2 where a stand pocket is below (TH3 / TH7), which leaves a 0.85 mm roof. Press those two gently.

## Checks (`python check_v21.py`, 129 checks, 0 FAIL)

Mesh health (watertight, 1 body, every edge shared by 2 faces). Switch holes vs the print-tested V20 plate (IoU 0.986). Every component envelope +0.2 mm vs every part: sockets, switch bodies, PCB top face, MCU/sockets/board, OLED, USB-C, encoder, THT pins 2.5 mm below the PCB, TPS65, J3, RSW1, battery 6.2. Part vs part (0 overlap). Cover cap gap 1.50, hood cap gap 0.20 (as V20). Caps 2.37 mm inside the lip. Spacer ring vs switch bodies 0.25. Counterbore wall 0.45 (one print line). Cover insert-hole wall 1.1, plate pad bore wall 1.55. Snap fingers: slots 0.8 mm clear of switch reliefs / counterbores, 1.6 mm wall left outside each groove, 0.9 % finger strain, nubs seat in the grooves without touching. Cover screw heads vs case, PCB body vs case, encoder knob. Battery vs pockets and the reset button.

`plot_sections.py` -> `renders/v21_sections.png`. `blender/render_v21.py` (headless) -> `renders/v21_*.png` + `blender/sofle_v21_assembled.blend`.

## Not verified / watch on the coupons

- THT pins (MCU sockets, encoder lugs) must be trimmed to **<= 2.5 mm** under the PCB. Where they cross a stand-pocket block (top z 6.6) there is 0.35 mm left.
- Real keycap skirt height: the lip is +1.0 mm above the plate and caps stay 2.37 mm inside it, so it should be fine; coupon A shows it.
- The 0.85 mm roof under the two over-pocket inserts (coupon B).
- USB-C plug reach: same wall and window geometry as V20 (right 1.2-1.4 mm wall, 10.0 wide; left 13.4 wide window).
- Keycap gap at the hood is still V20's 0.20 mm (unchanged on purpose).
- **Counterbore wall at TH3 / TH5 is 0.45 mm** (switch body 2.5 mm away): one print line. If it breaks through, the screw head still clears the switch (0.6 mm), only the look suffers.
- Confirm the kit screws are button/round head (dk <= 3.8, k <= 1.4). A cheese head (k 2.0) would stand 0.8 mm proud.
- Code review (sonnet) found and fixed: cover posts on the ledge edge (head collision) and 0.15 mm insert wall; ring bearing on 0.18 mm of FR4; hood lid round folding at small corners; vacuous checks.

## Edge snap fingers

`snap_plan()` in `build_v21.py` walks the plate edge and puts a finger on every straight run (deviation <= 0.12 mm over 12.8 mm) that keeps 0.8 mm from switch reliefs and counterbores and 1.4 mm of wall outside the groove, at least 38 mm apart, and never in the trackpad-cover or OLED-hood zones. Constants are in `params.py` (`SNAP_*`): finger 12 x 1.2 mm, nub 3 mm long, 0.85 mm out (0.6 mm into the groove), 37 degree lead-in, 30 degree lift face, 0.15 mm groove clearance. Layout and a cross-section: `renders/v21_snap.png` (`plot_snap.py`).

- Assembly: drop the plate in; the fingers flex inward about 0.6 mm and click into the grooves.
- Removal: slide a flat tool (a guitar pick works) into the 0.25 mm gap at a finger and lift; the lift face pushes the finger inward. Do the screws first.
- Coupon C shows the click, the pull-out force and the removal. If it is too stiff or too loose, change `SNAP_OUT` (0.65..1.0) or `SNAP_LIFT_DEG` (20 steeper hold ... 45 easier release).
- Print the plate flat as stored (nubs are 37 degree overhangs of 0.85 mm, fine without supports).
