# Sofle V12 - one-piece case, repositioned stand pockets

V11 one-piece case with the underside stand pockets moved so the folding
aluminium stands give a stable, mirrored rest pose at all three stand angles.
V11 is untouched. V12 is a mesh-level edit of the V11 STLs (STEP not regenerated).

Files (per half, print orientation as stored, Z-up, min corner at origin):

- `sofle_v12_onepiece_left_case.stl` (153.4 x 121.7 x 24.0 mm, same as V11)
- `sofle_v12_onepiece_right_case.stl` (182.4 x 121.7 x 24.0 mm, same as V11)
- `sofle_v12_onepiece_left_keyplate.stl`, `..._right_keyplate.stl` - unchanged copies of V11
- `sofle_v9_right_trackpad_cover_1p0.stl` - V9 cover, unchanged (no V11/V12 cover exists)

## What changed vs V11

Only the underside stand pockets (65.6 x 20.6 x 5.4 mm, long side along X):

- The 4 old pockets are filled flush (floor z = 0).
- 4 new pockets are cut. Both stands per half share one hinge x, so the keyboard
  has 0 deg front-to-back pitch. The hinge sits at the OUTER end of each pocket.

Pocket extents in case-local coordinates (mm; case min corner = 0,0):

| Half  | Stand | x range        | y range       |
|-------|-------|----------------|---------------|
| Left  | front | -206.3 .. -140.7 (world) | -104.3 .. -83.7 (world) |
| Left  | rear  | -206.3 .. -140.7 (world) | -39.3 .. -18.7 (world)  |
| Right | front | -54.3 .. 11.3 (world)    | -104.3 .. -83.7 (world) |
| Right | rear  | -54.3 .. 11.3 (world)    | -39.3 .. -18.7 (world)  |

World coordinates = assembled layout (left case origin -271.2,-125.2; right
case origin -106.2,-125.2). Case-local = world minus that origin. Right half is
the exact mirror of the left about world x = -97.5.

Volume change: -0.02 cm3 per half. Meshes are watertight (0 non-manifold edges).

## Why these positions (Blender simulation, V11 geometry)

Rest pose solved by convex hull of desk contacts (case outer edge + 4 stand
tips), stable-face test, centre of mass at bbox middle (estimate).

| Stand setting | Tilt per half (L/R) | Balance margin | Gap between halves |
|---------------|---------------------|----------------|--------------------|
| Expand1 25 deg | 11.9 / 11.9 deg | 33 mm | 28 mm |
| Expand2 45 deg | 21.5 / 21.5 deg | 33 mm | 53 mm |
| Expand3 80 deg | 38.2 / 38.2 deg | 32 mm | 116 mm |

Left and right rotations are exact mirrors; pitch 0 deg; no overlap.
Pockets checked against the V11 mesh: floor >= 7.45 mm solid (>= 2 mm ceiling
above the 5.4 mm pocket), no recess/chamfer/hole under any pocket, >= 2.5 mm to
the outline. Original y = -99 front pocket was rejected (clips chamfered front edge).

## Not verified

- Fit against real hardware; real battery/PCB centre of mass.
- Stand model (leg geometry) is approximate; tilt table assumes outer-edge pivot.
- Outer edge touches the desk at a few rim vertices only (no outer rubber feet yet).
- Inherited from V11: see `../../v11/one-piece/README.md` (two unexplained
  through-holes in the right underside ledge, no magnets, adhesive stands).
