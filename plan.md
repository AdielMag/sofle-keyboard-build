# Trackpad cover: keep ONE piece, make the top and underside smooth

## What the photo shows
Top: smooth strip on the left, streaky in the middle, blotchy on the right. The lid is **bridged over supports**, and only 1.0 mm of skin sits over the 57x71 sensor pocket, so the support interface and sag show through. Ironing only touches the high spots, so it looks patchy.

## Changes (single piece, no split)
1. **Thicker skin over the sensor: 1.0 -> 2.0 mm.** The bridge errors get buried under 17 solid layers at 0.12 mm instead of 8. Total cover height stays 25.25 mm. The sensor sits 1.0 mm lower (module top 23.25). Trackpad touch is slightly weaker through 2.0 mm, still normal for TPS65.
2. **Smooth the support contact (the underside of the lid):**
   - Support interface: 4 layers, 0 spacing (fully solid), Z gap 0.12 mm.
   - **Support ironing ON** (Bambu setting): the top of the support interface gets ironed, so the lid underside is smooth instead of lined.
3. **Bridge/top settings:** bridge flow 0.95, bridge speed 30 mm/s, top surface speed 45 mm/s.
4. Ironing for the finger face stays: topmost, 12 %, 0.10 mm, 20 mm/s.

<!-- MORE -->

## Steps
1. `params.py`: `SKIN` 1.0 -> 2.0, lid thickness check. `check_v21.py` stays valid (sensor box follows `SKIN`).
2. Rebuild, run all checks, make sure the sensor box is clear of other parts.
3. `slice_v21.py`: add the support-interface and support-ironing settings to the ironing preset.
4. Re-slice, open in Bambu Studio, commit.

## Trade-off
Slightly weaker trackpad sensitivity (2.0 mm cover). If it feels dull, reduce the cover skin to 1.5 mm later.
