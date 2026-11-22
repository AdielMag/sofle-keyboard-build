# Sofle V20 = snapshot of the latest V15 state (user: "save all models latest as v20")
Same geometry as V15 final: right keyplate (open controller side, USB notch z20.2..24.8), right case (closed back wall + USB-C notch + 8x4 switch window), cover (1.0 mm touch skin, exact-fill corners, USB-end extension), left case/keyplate (d3.3 pilots).
- `one-piece/sofle_v20_*.stl` - rebuilt with `build_v20_cover.py` then `build_v20.py`: byte-identical to the V15 STLs. `clearance.py` 0 fails, `check_usb.py` 0 problems.
- `blender/sofle_v20_option_A_flat_on_desk.blend` - OPTION-A flat on desk, all 5 printed parts swapped in (incl. left case/keyplate now), plus V20-ASSEMBLED collection and cameras.
- `slicer/Sofle_V20_right_*` - right keyplate and cover slices (internal object names still say v15).
- Coupons and older slices stay in `../v15`. `../latest/` = same STLs without version numbers.

## Cover insert holes d3.2 (user: printed d3.3 too wide)
- `INSERT_R` in `build_v20_cover.py` AND `build_v20.py` 1.65 -> **1.60** (cover: 4 holes d3.2, 3.8 deep, post OD 5.0). Case pilots (10, left+right) are now d3.2 too (user: same diameter on the bottom plates), 4.5 deep to z 11.9; keyplates and cover unchanged.
- Changed: cover + both cases (keyplates byte-identical). Re-sliced: `slicer/Sofle_V20_right_trackpad_cover_*`.

## USB-C notch + switch window moved +2.0 mm (user)
- `UX` in `usb_geom.py` 51.79 -> **53.79** (toward the right-hand wall, i.e. to the RIGHT when looking at the keyboard normally; to the LEFT when looking at the back wall from outside). The USB notch (keyplate z..), the case USB window and the 8 x 4 switch window all follow `UX`; `clearance.py` now reads `usb_geom.UX` for the receptacle envelope. Notch x 48.8..58.8 (right case wall starts x 60.21). Changed: right case + right keyplate only. `clearance.py` 0 fails, `check_usb.py` 0 problems.

## Left OLED cover - 3 concepts (pick one)
Script `build_left_oled_cover.py [OLED_TOP]` (default 21.0 above PCB = worst case), STLs `one-piece/sofle_v20_left_oled_cover_{A,B,C}.stl` (LEFT CASE frame, add with the left-case transform), check `check_left_cover.py`, render `blender/add_left_cover_options.py` -> `renders/v20_leftcover_options_sheet.png`.
Opening: slot x 119.93.., y 71.25..120, 1.8 mm plate (top z 22.52), strip x 138.75..143.75; caps 0.9 mm from the slot (cover key edge x 120.1 = 1.0 gap). OLED window 11 x 30 at x 124.4..135.4, y 81.7..111.7. Retention: lips into the slot + removable VHB, no screws yet.
| | top z | vs caps | stack needed |
|---|---|---|---|
| A raised hood | 41.02 | +8.3 | worst case (OK) |
| B flush plate | 32.72 | 0 | controller+OLED top <= 30.4 (PCB+12.9): FAILS with socketed controller (3.5 mm too tall) |
| C stepped hood | low lid 36.9, pod 41.02 | +4.2 / +8.3 | worst case (OK, low lid stops at y 113.1 for the USB plug) |

## Left keyplate with a FLUSH OLED canopy (one part) - supersedes the 3 hood concepts above
`build_left_keyplate_flush.py` -> `one-piece/sofle_v20_left_keyplate_flush_{1,2,3}.stl` (keyplate frame; roof top = keycap tops, case z 32.72; 1.8 roof on a front wall + side wall; key side open). Check `check_left_flush.py`; renders `renders/v20_leftflush_options_sheet.png`; Blender `blender/add_left_flush_options.py` (objects `GEO-LeftKP-1/2/3`).
- Option 1 open window 11 x 30 | 2 tight window 7.6 x 24.6 (active area assumed centred) | 3 0.6 mm skin over the glass, no hole.
- Board-edge strip pared back from x 138.75 to 140.0 (a low controller sits at plate level, 19.1 mm board).
- NEEDS a low stack: everything under the roof <= case z 30.4 (PCB top + 12.9): direct-soldered or <= 3 mm low-profile sockets + OLED on top (= 12.4). The socketed 16.9 + 4.0 stack clashes (464..721 mm3).
- Print plate-down with SUPPORTS (normal, build plate only) under the roof. Coupon: `make_coupon_flush.py` -> `one-piece/sofle_v20_coupon_left_flush_options.stl` (3 x 34 x 34 mm front sections, 36 min, 12.8 g with supports); `slicer/Sofle_V20_coupon_left_flush_options_project.3mf` (supports on) + `..._plate1.gcode`.

## OLED position reference coupon (flat plate)
`make_coupon_oled_ref.py` -> `one-piece/sofle_v20_coupon_oled_reference.stl` (23.7 x 50.3 x 1.8 = SAME footprint as the left keyplate canopy, x 120.1..143.75, y 69.65..120; slot opening engraved; ~10 min, no supports): lay the real OLED on it; engraved: OLED PCB 12 x 38.4, glass 11.5 x 30 (components.py), controller, cap edge x 119.03, 1 mm ruler (left + bottom, numbers = case-frame x / y). Through: V13 window 11 x 30 (x 124.4..135.4, y 81.7..111.7) and the header slot. NOTE: the CAD glass (y 82.25..112.25) and the V13 window (y 81.7..111.7) differ by 0.55 mm in y - the coupon shows both.

### OLED reference coupon v2 (after the user's photo of the printed v1)
Photo of v1 on the PCB (coupon seen rotated 180 deg: ruler top/right): scale 16.9 px/mm matched the 23.7 x 50.3 plate; window at x 124.4..135.5, y 81.7..111.5 as designed. The real OLED is FLIPPED vs the CAD guess: the pin labels GND VCC SCL SDA sit near the HIGH-y end of the window (y ~109.9), and the OLED body shows through the old header slot at the LOW-y end (y 75.9..78.3). Estimate (+-1.5 mm): module y 75.6..114.0, glass y 78..108 (x unchanged, glass fills the 11 mm window width). v2 (`make_coupon_oled_ref_v2.py`): window y 77.4..108.6, header slot y 110..113.5, coarser ruler (2 mm ticks, 1.7 g, 11 m 53 s). `slicer/Sofle_V20_coupon_oled_reference_v2_sliced.gcode.3mf`.

### CORRECTION (3 photos of the printed OLED coupon): v2 above is WRONG and was deleted
The coupon was laid ROTATED 180 deg on the PCB in all photos (USB plug at the plate's low-y edge; in the case USB is at the back, high y). The OLED is NOT flipped: CAD orientation stands (pin/header end at low y, far end high y). v1 geometry confirmed: the 30 mm glass fills the 11 x 30 window end to end (+-1 mm), glass fills the full 11 mm width, lit area ~22 x 5.6 mm centred in x (+-0.6), ~2.3 mm from the pin end of the glass and ~5.3 mm from the far end (so a tight window must sit ~1.5 mm toward the pins, not centred). Window 11 x 30 at x 124.4..135.4, y 81.7..111.7 and the header slot at y 75.88..78.42 stay. y position vs the PCB is only +-2 mm (plate placed by eye).

## Left keyplate with the OLED HOOD built in (user picked option 3: keep the tall socketed controller, raised) - supersedes the flush options
`build_left_keyplate_hood.py` (reuses `build_left_oled_cover.py`) -> `one-piece/sofle_v20_left_keyplate_hood_{1,2,3}.stl` (one watertight body each, hood walls fused 0.4 mm into plate/strip, no lips). 1 raised hood, full window 11 x 30 (top case z 41.02, +8.3 over caps) | 2 stepped (low lid z 36.9 over the controller, pod z 41.02 over the OLED; low lid stops y 113.1) | 3 raised hood, tight window 7.6 x 24.6 on the lit area (y 83.45..108.05, x centre 130.2). Worst-case OLED_TOP 21.0 (argv[1] lowers it). Check `check_left_hood.py`: 0 fails, cap gap 1.07. Renders `renders/v20_lefthood_options_sheet.png`, Blender `blender/add_left_hood_options.py` (`GEO-LeftKP-1/2/3`).
Coupon: `make_coupon_hood.py` -> `one-piece/sofle_v20_coupon_left_hood_options.stl` (3 hood zones 32.5 x 54.4 x 20.3 side by side), supports ON (normal, build plate only), 64 min, 26.7 g: `slicer/Sofle_V20_coupon_left_hood_options_project.3mf` + `..._plate1.gcode`.

### HOOD HEIGHT FIXED from the user's side photo (the 21 mm worst case was way too high)
Side photo (coupon ruler ~15 px/mm, 1.6 mm boards ~16.5 px/mm, +-1 mm): above the main PCB top the stack is sockets 5.3, controller board top 7.1, USB-C top ~10.4, OLED module top **12.5**, OLED pin tips ~14 (through the header slot). `HEIGHTS = {1: 12.5, 2: 12.5, 3: 13.5}` in `build_left_keyplate_hood.py`: lid underside = PCB+h+0.5, lid 2.0 -> top case z 32.52 (-0.2 vs keycaps) for 1/2, 33.52 (+0.8) for 3 (1 mm safety). Lid stops at y 113.1 (plug body clears it; back open). Options: 1 full window 11x30, 2 tight window 7.6x24.6, 3 tight window + 1 mm taller. Check `check_left_hood.py` now uses the measured stack (usb plug envelope lowered 4.87 mm): 0 fails. Coupon 10.25 cm3 (3 zones 32.5x54.4x12.8), supports on, 46 min, 17.8 g.

### Left knob (encoder) platform halved
User: the knob platform was higher than needed, should be half. `lower_knob_platform()` in `build_v20.py`: platform top 6.5 -> 4.15 (4.7 above the 1.8 plate -> 2.35), ledge underside 5.5 -> 3.5, ledge 0.65 thick; keeps 0.2 mm over the encoder body top (keyplate z 3.3 = PCB_TOP + 6.5, from `clearance.py`; REAL body height unmeasured -> measure, lower further only if the body is shorter). Whole left keyplate is now 4.15 tall. Encoder/sockets/board clashes 0. The 0.7 mm top chamfer of the old pad is gone. `one-piece/sofle_v20_onepiece_left_keyplate.stl` + `latest/sofle_onepiece_left_keyplate.stl` updated; hood options rebuilt on it (check 0 fails); Blender scene (left keyplate swapped, `blender/swap_left_kp_v20.py`).

### Left knob pad REMOVED (user: "even less, very very low")
A ceiling over the encoder body can never be lower than the body top (keyplate z 3.3), so the pad is gone: `lower_knob_platform()` (build_v20.py) cuts everything above the plate, fills the old hollow back to plate level and leaves one 12.8 x 12.4 window (encoder body 12.0 x 11.6 + 0.4 each way, centre (130.427, 47.245) from the PCB; the old pad was 0.43 mm off in y). The encoder body (3.3 above the underside) sticks 1.5 mm up through the plate; the knob can sit right on the bushing. Left keyplate max z is now 2.5 (plate 1.8), clashes 0, one watertight body. Replaces the 4.15 ledge version above. Sliced (no supports): `slicer/Sofle_V20_left_keyplate_{project,sliced.gcode}.3mf`, 52 min, 17.7 g, 3mf volume = STL volume. print3d flags `overhang` = the existing 0.4 mm switch-relief recess (same as the printed right keyplate); the old 5.5 mm pad overhang is gone. The hood options were rebuilt on this plate (0 fails).

### Left USB end CLOSED, mirror of the right (user: "the front part needs to be closed the same way mirrored as the right part")
The left case slot (x 122.21..139.21, 17.0 wide) was open; the right one is closed by a 1.5 mm back wall. Left = right mirrored about x = 182.42 (U1 129.43 + 52.99; slots 43.21/60.21 <-> 139.21/122.21). `close_left_usb_end_case()` / `close_left_usb_end_keyplate()` in `build_v20.py` build the right-half geometry (usb_geom) in right coords and mirror it: case back wall z 13.0..20.71 with the 8 x 4 switch window (centre x 128.63 = 182.42 - 53.79, incl. the +2 mm right-half shift mirrored); keyplate blocks over the lump/wall + back wall across the slot, plate underside .. 8.8 (case z 29.52). Left port window z from the MEASURED stack (controller board top PCB+7.1, port z 24.62..27.92, window +-0.7 = 23.92..28.62, x 10.0 wide), NOT the right-half z 20.9..24.1 (different stack). Back wall y 114.6..~117 is 1.2 mm clear of the left board end (113.12). Hood lid still stops at y 113.1. Clashes: 0 (board, sockets, OLED, port envelope, case vs keyplate); hood options rebuilt, 0 fails (`check_left_hood.py` now uses a port-only plug envelope and also checks the case).
Left keyplate max z is now 8.8 (wall). Sliced: `slicer/Sofle_V20_left_keyplate_*` (56 min, 18.2 g, no supports) and `slicer/Sofle_V20_left_case_*` (2 h 02 min, 76.4 g); 3mf volumes = STL volumes.

### Left keyplate WITH the OLED hood = one print (user: "the top part should also have the oled part - not 2 separate parts")
Sliced hood option 1 (full 11 x 30 window; closed USB end, flat encoder window, hood top case z 32.52): `slicer/Sofle_V20_left_keyplate_hood1_{project.3mf,plate1.gcode}`, supports ON (normal, build plate only), 69 min, 23.0 g, 3mf volume = STL (17.109 cm3). STL also in `latest/sofle_onepiece_left_keyplate_with_oled_hood.stl`. Options 2/3 (`one-piece/sofle_v20_left_keyplate_hood_{2,3}.stl`) are built and checked but not sliced. The plain keyplate slice (no hood) stays for reference only.

### Hood closed at the front too (user: "the top cover for the oled as well")
The hood lid stopped at y 113.0..113.1, leaving a 1.5 mm slit to the new back wall. `build_left_keyplate_hood.py` now extends the lid to the case lip edge (mirrored `usb_geom.extension_outline`) and fuses it onto the keyplate back wall (wall_ext z 8.5..lid underside+0.1). Only the port window (z 23.92..28.62) is open at the front. All 3 options: 1 body, 0 check fails. Re-sliced option 1: 69-ish min with supports (`slicer/Sofle_V20_left_keyplate_hood1_*`).

### Hood front re-done with ONE shared outline (user: lid and wall "do not align", weird connection)
The previous front had two outlines (lid corner R 2.4 inset, wall block ext outline sticking out 1.6 mm at the key side + a notch at y 113). Now `build_left_keyplate_hood.py` removes the plain keyplate's own USB-end blocks and rebuilds the front from `_front_outline()`: x 120.1..143.75, front edge = mirrored case-lip slope (y 116.3 .. 117.25), front corners R 2.4. The same polygon makes the wall (plate underside .. lid underside, port window), the lid extension (y >= 113) and, with a 1.75 mm side wall filler y 110..114, the outer side wall; the lid's back corners are square (merged into the front). Plan sections at z5 / z10.8 line up. 1 body, check 0 fails, options 1-3. Re-sliced option 1 with supports.

### Hood rebuilt from ONE outline incl. all walls (user: bottom / side / behind connections not clean)
Causes: leftover z<1.85 slabs of the plain keyplate's old USB blocks peeked out under the new wall; the side wall filler started 1.4 mm above the bed; the low-y end had square wall boxes under a rounded lid. Now `build_left_keyplate_hood.py` cuts the old blocks completely and builds lid + front wall + outer side wall + back wall (port window) from `_outline()`: x 119.93..143.75 (X0H = the plate's slot edge, so the key side is flush with the plate), y 69.65 .. mirrored case-lip slope, R 2.4 on the two outer corners only, key side square. All walls start at z 0 (one flat bottom). Cap gap now 0.90 (same as the plate itself; check threshold 0.85). Check: `renders/v20_lefthood_front_check.png` (Blender workbench: back, outer side, low-y end, key side). 1 body, 0 fails. Option 1 re-sliced with supports (68-ish min).

### Left USB-C window = same place as the right (user: "too high ... not located correctly")
`LEFT_PORT_Z` in `build_v20.py` is now (20.9, 24.1) = the right half's port (window z 20.2..24.8, x 128.63 +-5 = mirror of right 53.79). My earlier left value (24.62..27.92, from the side-photo stack estimate) was wrong. Verified: left keyplate wall solid at x 39.73..48.79 and 58.79..62.49 (right coords) -> window 48.79..58.79. Rebuilt left case (0.5 mm notch at the wall top like the right), left keyplate, hood options (0 fails). Hood 1 re-sliced with supports (68 min, 23.3 g) and left case re-sliced (2 h 02 min, 76.3 g); 3mf volumes = STL. NOTE: if the real left receptacle is higher than z 24.1 the plug will not fit this window; the printed parts are the ground truth.

### Round 4: fixes from the user's printed hood (5 photos)
1. OLED "too high and wide": the lid had NO header slot, and the OLED header pin tips (~PCB+14) sit under it (lid underside PCB+13) -> they held the whole hood up. Added `HDR_SLOT` x 124.3..135.5, y 75.4..78.9 through the lid. Window fitted to the lit area (22.4 x 5.6, coupon: centred x 129.9; photo: lit top ~107.1): option 1 = x 126.3..133.5, y 84.0..107.8 (7.2 x 23.8, r 0.8); option 2 = +0.5 margin; option 3 = option 1, 1 mm taller.
2. USB end "too close" (user cut it off): the left USB-C receptacle sticks out ~2.5 mm past the board end. Back wall inner face 114.0 -> `WALL_IN_Y` 116.6; front edge = mirrored case-lip slope + `END_EXT` 1.8 (the hood end overhangs the case by 1.8 mm, a visor over the port; case unchanged).
3. USB-C window: the left receptacle is MID-MOUNT (straddles the controller board, end-view photos): `LEFT_PORT_Z` = (22.15, 25.45) -> window case z 21.45..26.15; `LEFT_PORT_X` = 128.9, window 10.6 wide (`_LeftPort` now also swaps PLUG_X0/X1 and WIN_MX). Case wall no longer notched.
4. Left (key) side closed: stepped wall along the whole hood, x from `X0H` = 119.63 (lid flush; cap gap 0.60) to 120.2 (bed .. board), 120.7 (case z 24.92+, above the board), 121.8 (case z 27.42+, above the socket pin tips).
check_left_hood.py: new envelopes usb_plug (y 113.0..116.4), mcu_pins, oled_pins; cap gap threshold 0.55. 0 fails. Renders: renders/v20_lefthood_round4_check.png. Hood 1 sliced with supports (71 min, 24.6 g); left case re-sliced (2 h 02, 76.35 g).

### Round 5
- USB-C "a little bit higher": `LEFT_PORT_Z` (22.15, 25.45) -> (23.15, 26.45), window case z 22.45..27.15 (keyplate/hood wall only; the case wall top 20.71 is below it, case unchanged).
- OLED lid: header pin slot removed (user: no need) -> only the display window remains. check_left_hood.py: oled_pins envelope dropped. 0 fails.

### Round 6
- Hood: ALL four corners R 2.4 (key side was square), lid top outer edge rounded r 1.0 (`build_v20.round_top_prism`, 0.2 mm layer steps).
- Key-side wall moved 0.4 toward the keys for PCB room: `X0H` 119.23, `KEY_STEPS` x 119.8 / 120.3 / 121.4 -> board/socket gap 0.64, pin gap 0.61; cap gap 0.20 to an 18.2 cap base (0.73 to the 17.14 model cap). check threshold 0.15.
- Knob cover (`lower_knob_platform`): closed cover over the encoder window on the old pad seam ring (x 120.9..139.9, y 38.8..55.6, r 2.5), top = plate + 4.0, 1.6 thick (underside 0.9 above the body top), d8.0 hole on the encoder centre, top edge r 1.0. Cap gap 1.87. Encoder envelope: no clash.
- Render: renders/v20_lefthood_round6_check.png.

### Round 7
- Screen cutout moved 4 mm left (-x, toward the keys) and 7 mm down (-y, away from the USB end): `WIN_SHIFT` (-4, -7). Option 1 window now x 122.3..129.5, y 77.0..100.8 (r 0.8). 0 fails.

### Round 8
- Screen cutout 2 mm right (+x) and 2 mm up (+y): `WIN_SHIFT` (-2, -5). Option 1 window x 124.3..131.5, y 79.0..102.8. 0 fails.

### Round 9
- Left USB-C cutout 10% bigger (10.6 x 4.6 -> 11.66 x 5.06, `LEFT_WIN_M` = (1.33, 0.93)) and 3 mm right (+x): `LEFT_PORT_X` 128.9 -> 131.9. Window now x 126.07..137.73, case z 22.22..27.38. Case unchanged (its wall top 20.71 is below the window; switch window stays x 128.63). 0 fails.

### Round 10
- Screen cutout 2 mm up (+y) and its right edge 1 mm further right (+x, `WIN_GROW_X1`): option 1 window x 124.3..132.5, y 81.0..104.8 (8.2 x 23.8). 0 fails.
- Round 10b (user bottom-view screenshot): plate strip between the controller slot and the outer edge 10% narrower from the inside only: slot edge x 138.73 -> 139.23 (`SLOT_X1_NEW`), strip 5.02 -> 4.52, outer outline untouched, 2.0 slot-corner fillet moved with it. Hood file only. 0 fails.

### Round 11
- Fixed a mistaken plate notch at the key-side / USB-end hood corner (x 119.25..119.93, y 117..120.1, plate z 0..1.8): the old-block cut also bit the plate outside the rounded hood corner. `build()` now puts the original plate back everywhere outside the hood outline (plate thickness only). 0 fails.

### Round 12
- Screen cutout 2 mm more left (`WIN_SHIFT` (-4, -3)) and top edge (+y, USB end) 2 mm higher (`WIN_GROW_Y1` 2.0): option 1 window x 122.3..130.5, y 81.0..106.8 (8.2 x 25.8).
- USB-C cutout 15% bigger on the sides + top, plus bottom edge 0.5 lower: `LEFT_WIN_M` = (2.205, 1.43, 1.69) (x each side, z bottom, z top) -> x 125.19..138.61, case z 21.72..28.14 (13.41 x 6.42). Still above the case wall top 20.71, so the case is unchanged.
- Plate strip beside the controller slot narrowed to a line: slot edge `SLOT_X1_NEW` 142.0 = hood wall inner face, strip 1.75 (wall thickness). 0 fails.

### Round 13
- USB-C cutout 1 mm more right (+x, away from the keys; the viewer's left when facing the USB end from outside): `LEFT_PORT_X` 132.9 -> window x 126.19..139.60, case z 21.72..28.14. Check envelope moved with it. Case unchanged. 0 fails.

### Round 14
- User screenshot (outside view of the USB end) shows round 13 went the wrong way. Seen from outside, "right" = -x (toward the keys). `LEFT_PORT_X` 132.9 -> 130.9 (2 mm back, i.e. 1 mm toward the keys from round 9): window x 124.19..137.60, case z 21.72..28.14. Case unchanged. 0 fails.

### Round 15
- Screen cutout 6 mm right (+x, away from the keys; user, in SolidCraft): `WIN_SHIFT` (-4, -3) -> (2, -3). Option 1 window x 128.3..136.5, y 81.0..106.8 (8.2 x 25.8; verified by a lid section, exactly +6.0 in x). Hood options 1-3 rebuilt, watertight, 1 body each; `check_left_hood.py` 0 fails (cap gap 0.20). `latest/sofle_onepiece_left_keyplate_with_oled_hood.stl` updated. Re-sliced (template = the round 14 hood1 project: A1 0.4, 0.20 Standard, 15%, 2 walls, supports normal(auto)): `slicer/Sofle_V20_left_keyplate_hood1_r15_sliced.gcode.3mf`, 72 min, 25.3 g, no warnings. The older `slicer/Sofle_V20_left_keyplate_hood1_{project.3mf,plate1.gcode}` still have the round 14 window.
- Round 15b (user: "bottom left still has a small area not connected well"): leftovers of the old USB-end blocks stuck 0.02..0.07 mm past the hood's outer +x face at plate level (x 143.77..143.82, y 108..114.7), plus a 0.05 mm sliver above the plate on the key side (x 119.1, y 114..114.5). `build()` now trims them, staying 0.015..0.02 mm off the hood faces; a cut exactly on the faces made 2 non-manifold edges, which the slicer rejected. Options 1-3 watertight, every edge shared by 2 faces. 0 fails. Re-sliced: `slicer/Sofle_V20_left_keyplate_hood1_*` now has the round 15 screen window and this fix.

### Round 16
- User: "almost perfect", screen cutout a bit too far right, so move it 2 mm left (-x, toward the keys): `WIN_SHIFT` (2, -3) -> (0, -3). Option 1 window x 126.3..134.5, y 81.0..106.8 (8.2 x 25.8, verified by a lid section). Before/after top view: `renders/v20_lefthood_round16_oled_move.png`. Watertight, 0 fails. Sliced: 72 min, 25.3 g.

### Round 17: hood faces flush with the plate edges (user: "edges at the connection to the plate are not clean ... needs to be perfect")
Plan sections showed the hood and the plate came from different outlines. `build_left_keyplate_hood.py` now takes the hood outline FROM the plate:
- Front (USB end) = the plate's own straight front edge `y = 120.97 - 0.039764*(x-100)` (fit x 85..118, residual 0.0000), continued across the hood. Before, the plate stuck out 1.07..1.2 mm past the hood at the key side, with a square notch at x 119.9 (the "bottom left" corner in Bambu). The USB-end wall is ~1 mm thicker (inner face 116.6 unchanged); the port window is unchanged, and a ray test shows it open all the way through.
- Outer face `X1H` 143.75 -> 144.5 = the plate outer edge (was a 0.75 mm jog at y 71.3). Inner face stays 142.0.
- Plate level (z 0..1.8): `_footprint()` keeps the two corners that sit on a plate edge (key/USB, outer/low-y) square, so the plate edge runs straight through; R 2.4 above the plate (user choice). The plate front is straightened x 117.5..119.23 (the plain plate started curving at x 118.2).
- Plate-level cavity = the wall interior (x 119.8, square corners): removes the 0.13 mm slot-edge ledge and the R2 corner tabs.
- Lid top edge: true smooth r 1.0 round (`smooth_round_top_prism`, lofted rings) instead of 0.2 mm stair steps.
- Round 15b trim moved to `X1H + 0.015`. Options 1-3 watertight, every edge shared by 2 faces, 1 body. `check_left_hood.py` 0 fails (cap gap 0.20). Window stays at round 16 (x 126.3..134.5).
- Sliced: `slicer/Sofle_V20_left_keyplate_hood1_r17_sliced.gcode.3mf`, 73 min, 25.8 g, no warnings. `latest/` updated. Debug plots: `renders/r15_debug/perimeter{,_after}.png`; pre-round-17 backups in `renders/r15_debug/backup/`.
- **User: "awesome version" -> promoted to `latest/` (README + sliced 3MF) and frozen in `release_r17/`.**
- Not changed: the knob cover (built in `build_v20.py`, plain keyplate) still has its 0.2 mm stepped top round.

### Round 18: seam in the Bambu "bottom left" (user: "the seam in the bottom left section is still there - this must be fixed right now")
- Cause (from the G-code, not a guess): from the plate up to z 4.2 the key-side wall was x 119.23..119.8 = **0.57 thick**, so Bambu sliced it as ONE line. That line started/ended at the key-side/USB-end corner (119.56, 116.85) -> a dark vertical seam z 2.0..4.2 on the OUTSIDE face (and a weak single-line wall).
- Fix: `KEY_IN0` 119.8 -> 120.1 (key face 119.23 can't move: cap gap 0.20). Wall 0.87 = two separate lines + gap fill; socket gap 0.64 -> 0.34 (check grows envelopes 0.2: 0 fails).
- Round 18b: the cavity's square key/low-y inside corner was only 0.67 from the outside R 2.4 corner -> filleted r 0.8 (`_cav_fillet`, merged into the first key strip because `_prism` drops polygons < 0.5 mm2). Wall 0.87 all round.
- Slicer: `seam_position` aligned -> **back** (template `slicer/Sofle_V20_left_keyplate_hood1_template_seamback.3mf`). With Bambu's 90 deg turn, "back" = the hood's outer +x face (towards the right half). Audit (`renders/r15_debug/ext_seams.py`): every outside-face seam of the hood is now in one spot, x 144.3 y 72.0, z 2..11 (was: bottom-left corner z 2..4.2, low-y end face, the side that faces you, z 7.6..11.2). Leftover: 1 layer at the top edge of the USB window (z 7.6).
- Options 1-3 watertight, 1 body, 0 bad edges, `check_left_hood.py` 0 fails. Sliced 73 min, 25.8 g: `slicer/Sofle_V20_left_keyplate_hood1_r18_sliced.gcode.3mf`; `latest/` updated (STL + PRINT 3MF). `release_r17/` kept as it was.

### Round 19: left case foot flush with the wall above (user: "the bottom of the left side does not line up with the upper part", Bambu close-up of the USB end)
- Cause (measured, back-face max-y per x and z): on the LEFT half `flush_bottom()` extruded a z 7.6 outline that is flat at y 117.16 across the USB end, while the wall above slopes 117.09 -> 116.30 (115.28 at the outer corner). The foot (z 0..7.6) stuck out up to 1.02 mm over x 123.9..144.1 = a visible ledge. The right case was already flush (0.00 at every height).
- Fix: `trim_left_usb_foot()` in `build_v20.py` (left only, after `close_left_usb_end_case()`): below z 7.7 it cuts everything outside the case's own wall outline at z 7.8 (offset 0.0), all round. -87.4 mm3. Round 19b (user, SolidCraft: "still not lined up"): a first build used a +0.003 offset; the 3 um strip it left at z 7.7 showed in SolidCraft as an edge line with a 'rounded shoulder'. With 0.0 the foot is coplanar with the wall above (one clean face, like the right case); STL round trip 22 shared-by-4 edges, still 1 watertight body, SolidCraft closed. The USB-end back face now equals the mirrored right case at every height (x 122.5..143.5). A USB-end-only box was tried first: it left a 0.06 mm step line where the box ended; a z 8.2 reference (the wall already leaning in) broke `clean()`.
- Rebuilt with `build_v20.py`: right case + right keyplate byte-identical. NOTE: the script no longer reproduces the on-disk PLAIN left keyplate (rebuilt 15.57 vs 15.63 cm3, older drift, not from this round), so the on-disk file was put back unchanged.
- Checks: `check_usb.py` 0 problems, `check_left_hood.py` 0 fails (cap gap 0.20); `clearance.py` 2 fails (left usb_plug / encoder vs the PLAIN keyplate), identical with the old left case, so not from this change. Watertight, 1 body.
- Re-sliced (same template: A1 0.4, 0.20 Standard, PLA, 15 %, 2 walls, no supports): `slicer/Sofle_V20_left_case_{project,sliced.gcode}.3mf`, 2 h 02 min, 76.31 g, no warnings. `latest/sofle_onepiece_left_case.stl` updated. Backups: `renders/r19_backup/`.

### Round 20: left case USB end extended to line up with the top part (user: "the bottom part still does not line up with the top")
- What the user meant (rounds 19/19b fixed the wrong thing): at the left USB end the TOP part (keyplate plate + OLED hood, front edge y = 120.97 - 0.0398*(x-100), outer face x 144.5) stood up to 3.0 mm proud of the CASE (back face 117.09 -> 115.28). On the right half keyplate and cover sit flush on the case (both 117.16 -> 115.34).
- The hood can't move in (back wall inner face 116.6 = USB-C receptacle room, round 4), so the case grows out: `extend_left_usb_end_to_top()` in `build_v20.py` (left only, after `trim_left_usb_foot()`). The hood keyplate's own footprint (section at keyplate z 0.3 of `one-piece/sofle_v20_left_keyplate_hood_1.stl`) minus the case outline, z 0..20.71: vertical prism for x >= 121.5, a lofted blend x 116.5..121.5 that fades the main wall's barrel waist (`WALL_FACE`) into the vertical face (starts 0.03 under the wall so there is no cap step; x0 118.5 left a 90-deg edge line), and the 8 x 4 switch window cut on through the thicker wall (y 112..126). +1495 mm3.
- Checked: back face equals the hood at every height for x >= 121 (e.g. 120.10 / 119.86 / 119.30 / 118.84); the case never sticks out past the top footprint; no material added inside the old outline; switch window open (ray test); 1 watertight body; no edges sharper than 20 deg in the blend; SolidCraft closed. `check_usb.py` 0, `check_left_hood.py` 0, `clearance.py` the same 2 plain-keyplate fails.
- The left USB end is no longer a mirror of the right case (it matches its own hood). Re-sliced (same template): `slicer/Sofle_V20_left_case_*`, 2 h 04 min, 77.02 g, no warnings. `latest/` updated. Backups: `renders/r20_backup/`.
- NOTE for SolidCraft: it reuses imports by path; after rebuilding an STL with the same name run `file.import_cache_clear` (or check the volume) before trusting a screenshot.

### Round 21: bottom-shell print defects closed in both cases (user: "the bottom shells have these lines and holes, it will ruin the print"; funnel notch on the outer wall above each old magnet ear)
- Cause 1, funnel: `fill_pad_cavities()` filled only the D-shape under the slab (r 4.5) but the real magnet-cup cavity is r 4.93 (z 7.45..11.3), leaving a 0.25..0.4 mm crescent that pierced the wall skin; `flush_bottom()` then extruded the notched z 7.6 outline down to the bed. Fix: the fill is now the full cavity cylinder (axis + radius from a circle fit of the cavity wall), clipped by the planes of the real outer-wall faces (barrel model `WALL_FACE`; at the 2 corner sites the whole facet that the cavity broke through is synthesized from the same profile). Interior side above the floor top (z 9.1) is only filled in a 1.5 mm wall band. All 10 wall sites: outline within 5 um of the wall model (was 0.24..0.42 mm dents); the 2 corner sites keep a 0.06..0.09 mm facet-vs-model difference, straight and vertical.
- Cause 2, lines + holes on the bottom: (a) 0.02..0.04 mm wide pocket-seam slits at z 0..5.4 (left y 20.38 / x 56.63 / y 94.38, right mirrored) are filled as one prism; (b) the plugged magnet counterbores and one strip left 0.02 mm deep recesses in the bed face (and a 0.3 x 0.18 mm groove on the left): every down-facing ceiling below z 0.25 is filled flush to z 0 (5 discs per half + 2 strips left). New `close_print_defects()` in `build_v20.py`, end of `build_case()`; only adds material, +0.12 cm3 per half; bbox, stand pockets, trackpad holes, battery bay and the label recess are unchanged.
- A final manifold3d `simplify(0.0005)` is needed: without it the micron jogs became shared-by-4 edges after the float32 STL round trip and `clean()` refused the left case.
- Left alone on purpose (approved): the interior battery-bay trench 0.05..0.3 mm at z 7.5..9.1.
- Checked: both cases watertight, 1 body, all edges valence 2, 0 down-faces at z 0.0005..0.25, slit scan below 0.0015 mm gaps at the bottom, `check_usb.py` 0, `check_left_hood.py` 0, `clearance.py` the same 2 known plain-keyplate fails. Keyplates not re-exported. Previous cases: `renders/r21_backup/`. `latest/` updated. NOT re-sliced yet.

### Round 22: outer-wall seams removed in both cases (user: "still has seams that break the surface of the outside - do both sides, no holes or seams")
- Seams seen in SolidCraft: thin black rectangles at the old ear stems, short lines at z 11.3, a full-height vertical hairline at the bottom of the left x~0 wall (y 96, z 0..8) and at the right corner (30.4, 20.1; z 0..9), ribbed ellipses on the right x=0 wall (y~37, y~109).
- Causes and fixes in `build_v20.py` (viewers draw every sub-10 um step, slit or jog as a black edge):
  * `flush_bottom()`: the outer 0.3 mm skin of z 0..7.6 is carved away and rebuilt by ONE extrusion of the z 7.6 outline after a morphological closing (50 um: slits close, convex corners stay exact; no simplify, it tilts long edges and draws a line at z 7.6).
  * `trim_left_usb_foot()`: same closing on its z 7.8 outline (it was re-opening the y 96 crack, left only).
  * `fill_pad_cavities()`: `on_wall` back to 0.012 (0.06 let dent faces into the plane set: 5 um jogs at the ear stems); old funnel strip shaved back to the wall planes (`shave_out` 0.4 um).
  * `shift_corner_channels()` (right): the stacked 0.5 mm slabs (steps up to 0.04 mm = the ribbed ellipses) are replaced by one exact loft per wall band between the barrel-profile knots (`CORNER_LOFT=0` env var restores the slabs).
  * `close_print_defects()`: weld = manifold3d simplify(0.005) then simplify(0.001) (the finer pass removes the shared-by-4 edges the skin refills leave). 0.007+ streaks long flat facets.
- Tried and dropped: bridging every sub-0.1 mm gap with extruded prisms (diverges: 1 -> 17k gap faces), carving + refilling the ear-zone skin (adds a line at its z 11.65 top edge), naive vertex merge (pinches the mesh).
- Checked: both watertight, 1 body, bbox unchanged, 0 down faces near the bed, volumes 148.49 / 173.79 cm3, `check_usb.py` 0, `check_left_hood.py` 0, `clearance.py` the same 2 known plain-keyplate fails. Keyplates untouched. NOT re-sliced.
- Known leftovers (um-scale, not holes): a few 1-2 mm ticks, small scribbles at the two right-case corner lens ends (x=0 wall), real corner creases (drawn on purpose), slit hairlines at the interior rim (z > 13.7, inside).

### Round 23: right case corner screw-access holes filled (user: "the holes on the right side shell - no need for them", bottom shell)
- The two round through-holes at the right case's x=0 corners (d 4.5 at x 3.6, y 37.7 and 109.7, bed to top) are gone: `shift_corner_channels(fill_channels=True)` now fills the whole old + new channel with the exact band lofts from z 0 to the wall top and no longer cuts the channel. +0.66 cm3 (right case 174.45 cm3), one watertight body. The 5 boss bores (insert pilots d3.0 / pin bores d2.3 on the 5 bosses) are kept: they hold the keyplate inserts.
- Note: the keyplate still has its corner screw holes at x 3.6 (`CORNER_X_NEW`); with the case channel closed they have nothing to screw into. Left case untouched. NOT re-sliced.

### Round 24: right case battery bay moved under the trackpad + 2 boss bores filled (user request)
- Battery tray ring (z 7.5-13.7, 35.6 x 47.6) moved from x 93-129 / y 45-93 to centre (30.5, 73.7) directly under the trackpad (`move_battery_bay`; target already was bare z 7.5 floor). Old pocket + 0.1 mm trench filled up to the z 9.1 floor, so no bay is left near the controller. `clearance.py` right battery envelope moved to x 15.5-45.5, y 53.7-93.7: no clashes with case, keyplate, trackpad cover.
- Boss bores at x 158.2 (y 51.7, 90.0) no longer cut (insert pilot d3.0 + pin bore d2.3); 3 bores remain. Right case 177.29 cm3, one watertight body. NOT re-sliced.

### Round 25: right case, 2 wall bores beside the battery bay filled (user: "2 holes front and back of the battery case, inside")
- The two r 2.25 vertical channels at (30.5, 36.7) and (30.5, 110.7), cut into the front/back wall's inner face (open to the cavity and the top, down to z 7.6), are filled solid flush with the inner wall planes (y 38.8 / 108.6) and the wall top (z 20.71): `fill_wall_bores()`. Right case 177.70 cm3, one watertight body. NOT re-sliced.

### Round 26: bottom-case switch cutout (user: bottom cutout same width as the top window, open at the top, moved higher; left right below the top cutout)
- `usb_geom.switch_cutter(x0, x1)`: the cutout is now an OPEN slot as wide as the keyplate port window (right x 48.79..58.79 = 10.0; left x 124.2..137.6 = 13.4, centred on the left port x 130.9, was off-centre at 128.63), bottom edge z 15.0 -> 16.0, open up through the case wall top (no bridge to the USB notch). Cases only; keyplates unchanged. Right 177.69 cm3, left 148.35 cm3, watertight. Not yet sliced at this entry.
- Sliced (Bambu Studio CLI, A1 0.4, 0.20, PLA Basic, 15%, 2 walls, no supports; settings from the left case project): `slicer/Sofle_V20_{left,right}_case_r26_sliced.gcode.3mf`.
