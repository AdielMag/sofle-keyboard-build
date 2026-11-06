# Sofle V11 - one-piece case variant (review baseline)

Proposed one-piece variant of the V11 case: the shell and bottom of each half
are fused into a single printed case part, replacing the split shell + bottom
pair of the canonical V11 package.

Files (per half, print orientation as stored, Z-up, min corner at origin):

- `sofle_v11_onepiece_left_case.stl` - left case, fused shell+bottom (153.4 x 121.7 x 24.0 mm)
- `sofle_v11_onepiece_right_case.stl` - right case, fused shell+bottom (182.4 x 121.7 x 24.0 mm)
- `sofle_v11_onepiece_left_keyplate.stl` - left keyplate (unchanged from canonical V11)
- `sofle_v11_onepiece_right_keyplate.stl` - right keyplate (unchanged from canonical V11)

Fasteners (unchanged from canonical V11):

- Keyplate: five M2x8 screws per half (ten total) into M2 heat-set inserts in
  the case bosses; top-loading, pilots in the bosses.
- OLED bezel: two M2x6 screws into M2 inserts.
- Trackpad cover: four M2x5 screws into M2 inserts.
- Folding stands and silicone strips: adhesive-bonded, no fasteners.

Notes:

- Battery access is through the fused case's underside battery bay.
- This variant is a CAD prototype under review; physical fit against the real
  hardware (PCB, sockets, OLED, MCU installed height) is still unverified.
- The canonical split V11 package (shell + bottom per half, 8 print parts)
  remains the reference package; this variant is the current review baseline.
