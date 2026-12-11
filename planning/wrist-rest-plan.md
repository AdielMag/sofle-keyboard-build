# V12 wrist-rest holder (screw + insert mount)

Adapt the Eyelash Sofle LP wrist-rest holder (144 x 191 x 17 mm tray, built for magnet-slot cases) to the V12 one-piece case. Holder gets stand-leg cutouts and screws onto the case with M2 heat-set inserts, so it comes off and the keyboard stays clean. Mesh-level work in Blender, new files only; the existing V12 STLs stay untouched.

## Approach
- Import the reference 3MF, measure its rest pocket, rim and the magnet tabs (tabs get deleted, V12 has no magnet slots).
- Re-outline the tray to follow each half's front/inner edge, in the V12 frame (front = min Y).
- Cut clearance for the folding stands by boolean-subtracting the swept leg volume at all three tent angles (25/45/80), taken from `sofle_v12_stand_fit_scene.blend`.
- Add 3 insert bosses per tray and matching insert pockets in a new `*_wristrest` copy of each case.
- Export STLs, check fit in the Blender scene, then add the rests to the render.

## Decisions

> [!CHOICE] Attachment method
> **Question**: How does the holder hold to the case?
> - (x) **Screws up from holder into case bottom inserts**: hidden, strong, removable with 3 small screws [Recommended]
> - ( ) **Side screws into the front wall**: visible heads, thin wall (check wall thickness first)
> - ( ) **Sliding dovetail plus one screw**: fewer screws, harder to print tight

> [!CHOICE] Which halves
> **Question**: Where do the holders go?
> - (x) **Both halves, mirrored**: same design, left and right [Recommended]
> - ( ) **Left half only first**: prove the fit before doing the right half

> [!QUESTION] What are "logs"
> **Question**: By "cutouts for logs" do you mean the folding-stand legs/pockets, or screw lugs, or something else?

> [!QUESTION] Your wrist rest
> **Question**: Is it the same walnut rest as in the reference (AliExpress 1005007855703392)? If not, give length x width x thickness in mm.

<!-- MORE -->

## Changes
| File | Change |
|---|---|
| `case/v12/wrist-rest/holder_left.stl` | `[NEW]` tray with stand clearance and 3 M2 insert bosses |
| `case/v12/wrist-rest/holder_right.stl` | `[NEW]` mirrored right tray, accounts for the wider 182 mm right case |
| `case/v12/wrist-rest/sofle_v12_onepiece_left_case_wristrest.stl` | `[NEW]` copy of case plus 3 insert pockets (3.0 mm pilot, 4 mm deep) |
| `case/v12/wrist-rest/sofle_v12_onepiece_right_case_wristrest.stl` | `[NEW]` same for right |
| `case/v12/wrist-rest/README.md` | `[NEW]` BOM (M2 x 3 inserts, M2 x 6 screws), print settings, assembly order |
| `case/v12/blender/sofle_v12_wristrest_fit.blend` | `[NEW]` fit scene, kept separate from the stand-fit scene |

## Facts used
- Reference tray bbox 144.4 x 191.1 x 17.0 mm, fits the A1 bed (256 mm).
- V12 left case 153.4 x 121.7 x 24.0 mm, right 182.4 x 121.7 x 24.0 mm, front stand pocket at local Y 20.9 to 41.5 mm.
- V12 uses M2 x 3 mm brass heat-set inserts everywhere (3.0 mm pilot bore).
- The case floor under the stand pockets is at least 7.45 mm solid, so inserts can go in without breaking through.
- Tray top surface is thinned in the reference 3MF to save filament; I will restore a solid top.

## Risks
- Tenting changes the angle between case and desk. The holder rests on the desk and the case moves relative to it, so a rigid screw joint only works for one tent angle. This is the real design question; fix it by choosing a hinge-free joint at the 45 degree setting, or slotted screw holes for travel.
- Thin bottom region between pocket and outer wall may be under 1.2 mm radial wall for inserts; boss gets added outside the case if so.

## Verify
- Boolean checks in Blender: no overlap between holder and stand legs at 25, 45 and 80 degrees.
- Slice the tray with the Bambu Studio MCP, check print time and supports.
- Rest drops into the pocket with 0.3 mm clearance; insert pockets match M2 x 3 mm.
