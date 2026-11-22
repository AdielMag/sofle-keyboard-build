# Sofle V15 - controller clearance fix (right half only)

V14 + one change (revised: side wall on the keycap side). The V14 right keyplate printed with the controller board (pad rows x 44.17 / 60.71, board edge about x 61.98) overlapping the plate edge and rim bar at x 61.0 (clearance.py with the real board: 58 mm3 clash, hit x 61.0..62.18).

| Part | Change (SHIFT = 2.44 mm, outer edge x 63.4) |
|---|---|
| `sofle_v15_onepiece_right_keyplate.stl` | controller notch plate edge x 61.0 -> 62.2 (y 81.0..114.6); rim bar and corner grown to x 63.4 (flush with cover); (side wall REMOVED per user; rim flange overhangs the notch) from the plate up to the rim along the notch (keycap side), solid wall below y 81 |
| `sofle_v15_right_trackpad_cover.stl` | right bar stretched +2.44 (vertices x >= 56.0); trackpad pocket (inner face x 55.76), 4 screw posts unchanged |
| left case/keyplate, right case | identical to V14 (rebuild reproduces the printed V14 byte for byte) |

Rebuild: `python build_v15_cover.py` then `python build_v15.py` (needs `../v13/one-piece`, `../v12/fit-check`, `../v9/print`).
Checks: `python clearance.py` (0 fails, board edge 61.98 + 0.2 gap = 62.18 vs wall inner face 62.2), `python check_keycap_gap.py` (gap to nearest keycap: 0.52 mm for the 17.14 mm cap in the Blender model, 0.09 mm if the real cap base is 18.0 mm; lower SHIFT to pull the edge back).
Scene: `blender/sofle_v15_option_A_flat_on_desk.blend` (ivory/navy option A, all parts flat on the desk, V15 right keyplate and cover swapped in; `blender/swap_v15.py` rebuilds it).
To print: right keyplate and right trackpad cover only. Print notes as V14 (the side wall removes most of the flange overhang over the notch; the flange still hangs over the controller pocket).


## Insert update (ladder coupon result: 3.3 mm)
- M2 heat-set insert holes are now d3.3 mm (insert ladder coupon, hole '33' fits).
- Trackpad cover: 4 posts OD 5.0 mm (was 4.4), insert hole d3.3 x 3.8 deep (was a d1.9 screw pilot, 3.4 deep). Right keyplate: matching rim pockets d5.5 (was d5.4). Left-corner pockets: inside rim corner filled with an R2.4 fillet and the leftover V9 pocket crescent (centre x 3.2) filled; rim skin around the pockets is 0.5-0.85 mm.
- Both cases: the 10 insert pilots are d3.3 (were d3.0), 4.5 deep (to z 11.9).
- Printing check: `one-piece/sofle_v15_coupon_insert_ladder.stl` (`make_insert_coupon.py`).
- Right bar wall (z 1.7..5.6) now runs from the cover lower edge y 33 to y 81 and from x 56 (was y 41..81, x 60+): the rounded bottom-right corner no longer hangs unsupported beside the wall.
- Assembled render: `blender/add_assembled_v15.py` appends the OPTION-A assembled keyboard (V15 right keyplate + cover swapped in) to the scene as collection V15-ASSEMBLED with cameras CAM-V15-Assembled / -Close; renders in `renders/`.

## USB end (cover/rim edge over the PCB, USB back wall in the case + keyplate, no separate part)
- `usb_geom.py`: measured geometry of the case pocket at the controller end (lump x 38.86..43.21, lip edge y 116.45 -> 117.08, right wall x >= 60.21, lip top z 13.7). PCB edge is y 114.44 (x42) .. 115.26 (x63); the old cover/rim edge was y 114.24.
- Cover: top edge extended with the old edge profile to the case lip edge (r 2.2 left, r 3.8 right corner): cover y max 117.14.
- Keyplate: rim blocks over the case lump and wall, plus a 1.5 mm back wall across the slot (plate to rim top).
- Keyplate wall is solid from the plate edge (y 114.6) to the front edge, so no slit on top. Port window 10.0 x 4.6 (receptacle 9.0 x 3.2 at z 22.4..25.6, centre x 51.79, + 0.5 sides / 0.7 top+bottom, r 0.5), z 21.7..26.3, wholly in the keyplate; the case wall (1.5 mm, z 13.0..20.71) below it is closed. Cable plug body stays outside the wall (user choice).
- `check_usb.py`: overlaps/gaps vs plug, controller, PCB and between parts (0 problems). `make_coupon_usb.py` -> `one-piece/sofle_v15_coupon_usb_end.stl`.
- Renders: `renders/v15_usb_back.png`, `renders/v15_usb_top.png`.

## Cover corner relief filled
- The V9 cover had a 0.8 mm underside relief (z 28.42 -> 29.22, ~7 x 7 mm) around each of the four corner posts. It reached the outer wall and showed as a slit between cover and rim, side view. `build_v15_cover.py` now fills it (clipped 0.02 mm inside the outer wall) so the wall runs flush down to the rim everywhere; the two left insert holes are re-cut afterwards.
- Fill is exact (no 0.02 step): a step in the wall made Blender's smooth shading draw a dark slit with streaks. Blender scripts (`swap_v15.py`, `add_assembled_v15.py`) now shade by angle (35 deg, `Mesh.set_sharp_from_angle`) and strip the WEIGHTED_NORMAL / DATA_TRANSFER modifiers on the swapped parts (Weighted Normal crashes Blender 5.2 on sharp-edge meshes).

## USB window moved down (coupon feedback)
- Printed coupon: the window's bottom edge hid the port, which sits ~1.5 mm lower (port z 20.9..24.1, was assumed 22.4..25.6). Window is now z 20.2..24.8 (10.0 wide) and opens through the keyplate underside; the case back wall is removed again (slot open, case = V14 shape + d3.3 pilots). Keyplate wall is solid only above z 24.8 at the port column.

## Case back wall closed again, small openings only (user)
- Case: 1.5 mm back wall (z 13.0..20.71, flush with the lip edge) across the slot. Openings: USB-C notch at the top (10.0 wide, z 20.2..20.71, continues in the keyplate wall above = one port window) and a power-switch window 8.0 x 4.0 (z 15.0..19.0, centred on the USB-C x 51.79, 1.2 mm bar between). Switch position/height is an assumption ("below the USB-C"); `usb_geom.SW_*`.
- Keyplate unchanged from the previous step (notch z 20.2..24.8, open through the underside).

## Thinner touch skin (cover)
- Trackpad cover: skin over the pocket 1.5 -> **1.0 mm** (z 31.72..32.72). Raised the pocket ceiling only; the top stays flush with the keycaps, pocket walls/posts/edges unchanged (`SKIN_T` in `build_v15_cover.py`). Matches the guide (Azoteq: 1 mm optimum; module glued to the skin underside). Measured: 1.00 mm at 352 sample points, cover 1 body, watertight, `clearance.py` 0 fails.
- Coupon `make_coupon_skin.py`: lower-left cover corner (35 x 40 mm, 2 posts, wall, 1.0 mm skin), skin-down, 13 min, 2.9 g -> `slicer/Sofle_V15_coupon_skin_*`. Blender: `blender/sofle_v15_coupon_skin.blend`.
- Reprint slices: `slicer/Sofle_V15_right_trackpad_cover_*` (24 min, 10.6 g), `slicer/Sofle_V15_right_keyplate_*` (1 h 07, 23.8 g; overhang flag 11.1% = same as the printed V14 keyplate 11.5%).
- print3d reuses a job folder by slug: the keyplate project slice had silently kept the OLD mesh (side wall x 62.2..63.4, y 81..113). Always `rm -rf ~/print3d/jobs/<slug>` before re-slicing, then compare the 3mf mesh with the STL (volume 24.0 cm3 for the right keyplate).
