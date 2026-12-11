# Latest print set: V21

Identical copies of the current V21 files. Source, checks and full notes: [`../v21/`](../v21/README.md).

![V21](v21_hero.png)

Bambu Lab A1, 0.4 mm nozzle, 0.20 mm layers, PLA, 15 % infill, 2 walls, seam at the back. STLs are already in print orientation.

| Part | STL | Sliced A1 project | Time / filament |
|---|---|---|---|
| Left case | `sofle_v21_left_case.stl` | `Sofle_V21_left_case.gcode.3mf` | 1 h 38, 56 g, no supports |
| Right case | `sofle_v21_right_case.stl` | `Sofle_V21_right_case.gcode.3mf` | 1 h 56, 68 g, no supports |
| Left keyplate + OLED hood + knob cover | `sofle_v21_left_keyplate_PRINT.stl` | `Sofle_V21_left_keyplate_hood.gcode.3mf` | 1 h 09, 22 g, supports on build plate |
| Right keyplate (with trackpad frame) | `sofle_v21_right_keyplate_PRINT.stl` | `Sofle_V21_right_keyplate.gcode.3mf` | 51 min, 16 g |
| Trackpad cover, touch face down | `sofle_v21_right_trackpad_cover_PRINT_skin_down.stl` | `Sofle_V21_right_trackpad_cover_FACEDOWN.gcode.3mf` | 29 min, 14 g, no supports |
| Plate spacer rings x12 (10 used) | `sofle_v21_plate_spacers_x12_PRINT.stl` | `Sofle_V21_plate_spacers_x12.gcode.3mf` | 10 min, 1 g |
| All parts except the trackpad cover, 3 plates | | `Sofle_V21_ALL_PARTS.gcode.3mf` | |

`sofle_v21_assembled.blend` is the assembled Blender scene.

Print the coupons in [`../v21/coupons/`](../v21/coupons/) first (`../v21/slicer/Sofle_V21_coupons_ALL.gcode.3mf`, 1 h 10).

## Fasteners

- 9x M2x8 button head (keyplates: 5 left, 4 right) into M2 heat-set inserts in the case bosses, each through a printed spacer ring.
- 4x M2x5 from under the right case, through the access tunnels, into M2 inserts in the trackpad cover posts.
- 13x M2 heat-set inserts: 9 keyplate bosses + 4 cover posts, pressed in before assembly. Right TH7 gets a boss and spacer ring but no insert or screw.

Previous set (V20, printed and approved): [`../v20/`](../v20/README.md).
