# Sofle V14 Slim - print notes (A1, 0.4 nozzle, 0.2 mm layers, PLA)

Rebuild: `python build_v14.py`, `python build_v14_cover.py`; fit proof: `python clearance.py`; print audit: `python audit_print.py`, `python slice_all.py` (needs the `print3d` CLI).

## Print orientation (all as stored, plate-down, no brim needed)

| File (`one-piece/`) | Print as | Supports | Slice (A1) |
|---|---|---|---|
| `sofle_v14_onepiece_left_case.stl` | as stored | none; leg-pocket ceilings at z 5.4 are bridges | 2 h 07, 74 g |
| `sofle_v14_onepiece_right_case.stl` | as stored | none; same bridges | 2 h 29, 85 g |
| `sofle_v14_onepiece_left_keyplate.stl` | as stored (flat plate underside on the bed) | none; 0.2 mm relief rings only | 0 h 56, 18 g |
| `sofle_v14_onepiece_right_keyplate.stl` | as stored | about 280 mm2 of cover-ledge pads hang past the plate edge (z 3.5-5.6): a small support enforcer there, or accept the droop | 1 h 05, 23 g |
| `sofle_v14_right_trackpad_cover_PRINT_skin_down.stl` | as stored (skin on the bed) | none | 0 h 27, 12.5 g |
| `sofle_v14_right_trackpad_cover.stl` | assembled pose, for Blender/CAD only, do not print | - | - |

## What changed for printing (V14 -> support-free pass)

- The 5 hollow spigots per half moved from the keyplate onto the case boss tops as pins (OD 3.6, ID 2.3, z 15.92..20.72). The keyplate underside is now one flat face, so it prints plate-down with nothing under it (overhang 8,600 -> 2,800 mm2, the rest being 0.2 mm relief steps).
- Keyplate seats at z 20.72 (was 15.92 with spigots). Plate top stays at 22.52, so the plate-top to PCB-top spacing is still exactly 5.0 mm (GTMX).
- Case wall top 20.71, pin tops 20.72: both land on the 20.8 layer, so the keyplate sits on the wall and the pins with no print gap.
- Bottom recesses moved onto layer boundaries (0.3 -> 0.4 mm keyplate relief rings, 0.5 -> 0.6 mm case strip pocket) so the slicer does not insert 0.1 mm layers.
- Ledge columns under the cover pads that sit over the plate (right keyplate) fill the air under them. The left pad over the encoder stays open on purpose.
- Cover: manifold fix, plus a skin-down print copy.

## Mesh clean-up (smooth walls, re-triangulated)

The STLs in `one-piece/` and the meshes in `blender/sofle_v14_component_fit.blend` were post-processed with the tools in `case/tools/` (worktree branch). The shape is the same apart from the outer wall:

- **Outer wall smoothed** (cases only, `retriangulate.py --smooth-walls`). The barrel profile (z 8 -> 20.72) was stacked straight 2 mm bands with a 3-4 deg kink at each band edge, which showed as stripes. It is now a smooth curve through the same band corners, in 0.25 mm rows. The wall moves at most 0.020 mm (left) and 0.023 mm (right); band corners, the bottom and the top rim do not move. Where the wall meets other features (pockets, the CAD's micro-steps on the right case's x = 0 wall) the curve is pinned to the old edge.
- **Re-triangulated** (all parts): the CAD export's long sliver fans (up to 59 mm long, under 0.1 mm tall) on flat faces are replaced by well-shaped triangles. Flat areas move at most 0.01 mm, keyplates and covers at most 0.0095 mm. Remaining thin strips sit on real curves (fillets, cylinders).
- All files: watertight, consistent winding; checked with `compare_meshes.py` against the originals (both directions).
- Blender: the case, keyplate and cover meshes use smooth shading with sharp edges above 30 deg. The scene's left keyplate (`v14_left_keyplate_v2`) is a different version from `one-piece/sofle_v14_onepiece_left_keyplate.stl`; it was cleaned on its own (max 0.003 mm).
- Re-running `build_v14.py` writes the raw meshes again. Run `retriangulate.py` (with `--smooth-walls` for the cases) after it.

## Known limits

- The keyplate is now located by its screws (M2 in d2.3 bores, about 0.2 mm slack) and the wall, not by spigots through the PCB holes. Bore centres are up to 0.08 mm off the pin centres in the inherited V13 mesh; fine for M2 clearance.
- `print3d check` still says "error" for the keyplates and "warn" for the cases: it counts the 0.2 mm relief steps and the bridges as overhang. They are small steps and short bridges, not hanging features; a first print confirms it.
- Thin places (0.5-0.65 mm) are inherited from V12/V13: the case wall between the leg pocket and the outside at y 20.7, z 3, and the MCU opening webs. Not changed here.
