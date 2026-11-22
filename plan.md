# V21 trackpad wing: case inserts and a snap-in cover

The right keyplate wing under the trackpad is a cantilever: the nearest screw is about 50 mm away and the snap fingers skip that zone, so it can lift and flex. I add 4 insert bosses in the case floor under the wing and screw the plate wing down from above. The cover then no longer screws to the plate from below. It becomes a lid that snaps into the case wall, the same finger trick as the plate, so no screw heads show and the bottom stays closed.

## Approach
- **4 case bosses** (OD 7, d3.2 x 3.6 insert, d2.4 bore below) at the old cover post spots (6, 38.6), (6, 109), (30.5, 38.6), (30.5, 109). Boss top at plate underside level.
- **Plate wing screws**: M2x5 (the 4 now free in the kit) from above through the plate frame, head flush in a d3.9 counterbore.
- **Cover as a lid**: the 4 posts and their inserts go away. A 4 mm wide, 1.8 mm thick flange ring at the cover bottom carries in-plane snap fingers that click into grooves in the tall wing wall, about 4 to 6 fingers. The cover has 4 small relief pockets over the screw heads.
- **Service**: pry the cover off with a pick to reach the wing screws, battery and the TPS65 cable (connect the cable, leave slack, then snap the lid on). Insert count stays 13 of 14.
- Checks and coupon D are updated; the cover post checks are replaced by wing boss, flange and finger checks.

<!-- MORE -->

## Changes
| File | Change |
|---|---|
| `case/v21/params.py` | `[MODIFY]` `WING_SCREWS` (old `POSTS`), flange width 4.0 and thickness 1.8, cover finger pitch, head relief; remove cover post constants |
| `case/v21/build_v21.py` | `[MODIFY]` wing bosses and pilots replace the head pockets; plate counterbores at the wing pads; cover without posts, with flange, head reliefs and fingers; `snap_plan()` and `snap_nubs()` / `snap_grooves()` take an outline and a z offset so the cover reuses them; groove cuts also in the tall wing wall |
| `case/v21/check_v21.py` | `[MODIFY]` drop cover post checks; add boss vs PCB and sockets, M2x5 engagement and bore depth, flange width, cover finger checks |
| `case/v21/make_coupons.py` | `[MODIFY]` coupon D = wing corner with boss, plate pad and a cover flange finger |
| `case/v21/README.md`, `slicer/` | `[MODIFY]` re-slice the right case, plate, cover and coupons |

## Numbers
- Screw: M2x5, head seat z 14.85, tip z 9.85; insert z 11.25 to 14.25 (3 mm, fully engaged); the bore under the insert gives the tip 1.4 mm to spare.
- Boss to PCB: bosses at x 30.5 reach x 34.0, the PCB edge is at x 34.09 at its closest, so the boss radius may shrink in x; the check decides.
- Cover finger: same 12 x 1.2 mm finger, 0.8 slot, 0.85 nub and 30 degree lift face as the plate, at the flange z 16.05 to 17.85.

## Risks
- The cover loses its under-screw hold, so its retention is only the fingers; coupon D proves it. If weak, add a second row of fingers.
- The cover flange overhangs 2 mm inward when printed skin-down; it is a short bridge and should print clean.
- Printing the cover skin-down needs a re-check of the TPS65 well and skin thickness (unchanged 1.0 mm).

## Verify
- `python case/v21/build_v21.py` and `python case/v21/check_v21.py`: 0 FAIL, watertight, one body each.
- Section plot through a wing boss and a cover finger, Blender close-up of the wing.
- Re-slice right case, right keyplate, cover, coupon plate.
