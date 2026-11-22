# V21 trackpad: bottom shell access tunnels & M2x5 clamp

User requested screw holes on the underside of the right bottom shell so screws drive up from the bottom into the trackpad cover. We add 4 deep access tunnels (d4.5 mm) through the bottom shell up to a 1.0 mm case shelf at z 13.25, letting standard kit M2x5 screws clamp the case shelf and keyplate directly into M2 heat-set inserts in the trackpad cover posts.

## Architecture
- **Case bottom tunnels**: At `(6.0, 39.0)`, `(6.0, 108.0)`, `(30.5, 39.0)`, `(30.5, 108.0)`, a d4.5 mm tunnel rises from z 0 up to z 13.25 mm inside an OD 8.0 mm solid pillar. The screw head seats at z 13.25 mm. A d2.4 mm screw shank hole continues through the 1.0 mm case shelf up to `PLATE_BOT` (14.25 mm).
- **Keyplate wing**: Plain d2.4 mm through-holes through the 1.8 mm plate at `WING_SCREWS`. The top counterbores are removed.
- **Trackpad cover**: 4 solid posts (OD 5.4 mm) with downward-facing M2 heat-set insert pilot holes (d3.2 x 3.8 mm deep from `PLATE_TOP`). Wall thickness around insert hole is 1.1 mm. Snap fingers on the cover are removed (cover is rigidly screwed down with 4 M2 screws from below).
- **Fastener clamp**: Kit M2x5 screw goes up the tunnel: 1.0 mm case shelf + 1.8 mm keyplate = 2.8 mm clamped thickness. 2.2 mm thread engagement into the M2 insert (5.5 threads). Clamps case, keyplate, and cover together into one solid sandwich.
- **Assembly order**: Switches + PCB + plate drop into case -> M2x8 plate screws from top -> trackpad cover drops onto wing -> 4x M2x5 screws driven up from bottom shell tunnels.

<!-- MORE -->

## Detailed Changes
| File | Action | Details |
|---|---|---|
| `case/v21/params.py` | `[MODIFY]` | Add `TUNNEL_R = 2.25` (d4.5), `TUNNEL_TOP_Z = 13.25` (shelf 1.0 mm), `POST_R = 2.7`, `POST_INSERT_D = 3.8`. Remove cover flange/snap constants. |
| `case/v21/build_v21.py` | `[MODIFY]` | In `build_case('right')`: add OD 8 pillars from floor to `PLATE_BOT`, cut d4.5 tunnels from z -1 to z 13.25, drill d2.4 through shelf; remove cover snap grooves. In `build_keyplate`: d2.4 through-holes without counterbores. In `build_cover`: 4 posts with d3.2 insert pilots; remove flange/snap fingers. |
| `case/v21/check_v21.py` | `[MODIFY]` | Update checks: tunnel clearance, case shelf thickness >= 1.0 mm, post insert wall >= 1.1 mm, screw thread engagement >= 2.0 mm, cover post vs keycap gap >= 1.5 mm. |
| `case/v21/make_coupons.py` | `[MODIFY]` | Update Coupon D: chunk with bottom shell tunnel, case shelf, plate hole, and cover post with insert hole. |
| `case/v21/README.md`, `slicer/` | `[MODIFY]` | Update assembly instructions and re-slice right case, keyplate, cover, and `Sofle_V21_coupons_ALL.gcode.3mf`. |

## Numbers & Verification
- Clamped stack: 1.0 mm case shelf + 1.8 mm plate = 2.8 mm.
- M2x5 thread engagement: 5.0 - 2.8 = 2.2 mm (5.5 threads).
- Tunnel diameter: d4.5 mm clears standard 3.5-4.0 mm precision screwdriver shafts.
- Boss pillar OD 8.0 mm gives 1.75 mm solid wall around the tunnel.
- Verification: `python check_v21.py` 0 FAIL, watertight meshes, slice with 0 supports (cover printed skin-down).
