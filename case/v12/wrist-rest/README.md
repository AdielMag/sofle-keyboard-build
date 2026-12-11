# V12 wrist-rest holder (flat plate on its own folding stands)

A flat 13 mm plate in front of each half, with a pocket for the wrist rest on top. The plate has **its own two stand pockets** for the same folding laptop stands the case uses, so the stands tilt the plate exactly like the keyboard. The plate is held to the case with 3 M2 screws into heat-set inserts, so it comes off with 3 screws and the rest stays on the plate.

Tilt: the plate lies in the same plane as the case underside, so it follows whichever stand setting you use (12, 21.5 or 38 deg). The stand slots are the same pocket as the case, so the feet land on the same line as the case stands for that setting.

## Files
| File | What |
|---|---|
| `holder_left.stl`, `holder_right.stl` | The plates, flat, underside on the build plate |
| `sofle_v12_onepiece_left_case_wristrest.stl`, `..._right_...` | V12 cases with 3 horizontal M2 insert pilot holes (3.0 mm, 3.8 mm deep) in the front face. Print these instead of the plain cases |
| `dummy_rest_left.stl`, `dummy_rest_right.stl` | Stand-in rests for fit checks (130 x 64 x 8 mm); not for printing |
| `build_wristrest.py` | Generator. Open `case/v12/blender/sofle_v12_stand_fit_scene.blend`, `exec` the file, then call `run_all(r"<output dir>")`. Every dimension is a constant at the top |
| `../blender/sofle_v12_wristrest_fit.blend` | Fit scene with plates, rests and cloned stands in place (45 deg setting) |

## How it fits
- **Outline:** straight front, rear edge follows the case front face with a 0.4 mm gap (taken from the case mesh, most forward point between z = 1 and 13 mm).
- **Stands:** two 65.6 x 20.6 x 5.4 mm pockets in the underside, at 17.7 to 38.3 and 51.7 to 72.3 mm in front of the case (case-local Y). Same pocket, same adhesive-only mounting as the case pockets. The two plate stands are 34 mm apart in Y.
- **Wrist rest:** 130 x 64 x 5 mm pocket (8 mm solid floor under it), 4.5 mm side walls, finger notch at the front.
- **Screws:** 3 per half, M2 socket head, horizontal along +Y at 5 mm above the case underside. Each goes through a 4 mm lip on the plate and 5 mm of air gap (plate rear face to chamfered case face) into an M2 x 3 heat-set insert in the case front. Heads sit in a pocket open at the top, driven with a ball-end hex key. Minimum screw length 12 mm (M2 x 12).
  - Left inserts at X = 24, 54, 108 mm. Right inserts at X = 24, 130, 158 mm. Chosen where the floor slab is solid behind the face (at least 3.7 mm of wall left behind the pilot, 83 mm or more where there is no stand pocket).
- To remove: unscrew the 3 screws, lift the keyboard off. The plate keeps the rest and stands.

## Hardware
- 6 x M2 x 3 mm brass heat-set inserts (3 per half)
- 6 x M2 x 12 socket-head screws (3 per half)
- 4 more folding stands (2 per half, same as the case ones), stuck into the plate pockets

## Print (Bambu A1, no supports)
- Left plate 139 x 112 x 13 mm, about 1.4 h and 56 g. Right plate 168 x 119 x 13 mm, about 1.7 h and 71 g (PLA, 15% infill, sliced in Bambu Studio, no warnings).
- Print the underside down; the stand pockets and screw pockets bridge fine.

## Not verified
- Wrist rest size (130 x 64 x 8 mm) is a guess; edit `POCKET_W`, `POCKET_L`, `POCKET_DEPTH`, `REST_T` and re-run.
- Not dry-fitted on a real print. Check the 3 insert positions against the populated PCB, and the 5 mm screw gap, before melting in inserts.
- The plate carries palm load on its own stands; the 3 screws only locate it and carry side load. The stands must be glued in firmly.
