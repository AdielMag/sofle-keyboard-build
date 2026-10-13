# Sofle Touch

**Wireless split keyboard · integrated TPS65 trackpad · RGB**

V11 is the current development CAD, revised 14 October 2026: rounded navy shells, slate-blue THT-style caps, left OLED/encoder, right TPS65 and flat underside strips. The render keeps a clean, flush-looking top with no visible trackpad screws. Real cap seating and physical fit are not yet proved.

## Current CAD-backed views

The OLED bezel is a real eighth printable part. Its hidden screws attach to a plate support routed around the screen's entire insertion path. The encoder platform is printed with the left plate and connects all around, without small struts or side gaps.

<img src="https://github.com/user-attachments/assets/d5153700-dc43-4016-8079-145a7f9c519b" alt="Real OLED bezel and continuous encoder platform in the current CAD" width="720" />

<details>
<summary>Underside assembly</summary>

<img src="https://github.com/user-attachments/assets/991969e2-6cd4-4979-8f49-bb4c1b638e20" alt="Plate underside with clear OLED insertion corridor and continuous encoder wall" width="720" />

</details>

## Current videos

8-second orbit, rendered from the current exported case geometry:

https://github.com/user-attachments/assets/374409c2-dd60-46ee-b6e8-1e6047b0e55d

12-second layer reveal and folding-stand showcase from the same scene:

https://github.com/user-attachments/assets/80c7520f-9390-4129-8375-dc7f37e87102

The real bezel moves with its plate and the OLED with its main PCB in the layer reveal. The animation separates layers for viewing, not an assembly instruction. The earlier videos with render-only case trim are superseded. Screen text and RGB are simulated, not implemented firmware.

## Current files

- [V11 STEP/STL CAD package](https://drive.google.com/file/d/1MwyvHQJrw8hHP6b1wnnak9-1JZhYnWLA/view?usp=drivesdk&authuser=adiel12430%40gmail.com): eight mechanical parts, two non-printable sourced board references, checks and source notes.
- [V11 all-assets package](https://drive.google.com/file/d/10LAgMbvsPsUhagOOtQMLrTfmobDDB2EJ/view?usp=drivesdk&authuser=adiel12430%40gmail.com): same CAD, editable Blender scene, source scripts, assembly notes, current static views and both new videos.
- [Five hardware checks](planning/verify-on-hardware.md).
- [Parts and orders](planning/parts-and-orders.md), [vendor records](planning/vendor-quotes.md) and [quote threads](planning/print-quote-threads.md).

Both Drive packages are private. CAD binaries are delivered through Drive; GitHub binary import remains blocked. V9 and earlier folders in this repository are historical. Do not mix their bodies, plates, bottoms or print layouts with this V11 package. No full-print order or vendor send is authorized by this update.

## What changed and what passed

- All 58 switch seats are 1.5mm. Local underside pockets preserve thicker perimeter/ribs.
- PCB bottom/top is 16.9/18.5mm, from the sourced PG618 family flange-to-board stack. The original board-height visual has been replaced.
- Controller-border relief and PCB supports now clear the sourced full board outline. Ten slim necks pass through the 4.1mm mounting bores with 0.25mm nominal radial gap; broad bosses sit 0.3mm below the board.
- Maximum sourced switch body/flange envelopes clear all 58 openings. Eight CAD parts are valid single solids, with watertight STL meshes. Sourced PCB-to-case/plate/bottom intersections and same-half mechanical overlaps are zero.
- Plate hardware: ten M2x8 screws and ten M2 inserts, 3mm long, OD 3.2. Nominal 2.7mm screw engagement and 0.5mm tip margin. Install inserts from the detached shell underside before PCB/plate assembly. All ten installation paths clear in CAD.
- Trackpad cover uses four M2x5 screws from below into four M2 inserts, 3mm long. The 1.0mm touch skin and flat top are retained. Four driver paths clear; the stated sensor envelope remains clear. Magnets are no longer the cover retention method.
- One flat 54 x 7 x 2mm silicone strip sits under each outer edge. Four stand recesses remain 65.6 x 20.6 x 5.4mm for the purchased nominal 65 x 20 x 5mm stands.

These are envelope checks against cited reference geometry, not a physical-fit or print guarantee. The package's ASSEMBLY.md, release_gate.json, insertion_checks.json and source ledger contain details. All case geometry is shared between exported CAD and the render; purchased hardware remains nominal source references, not exact delivered component models.

## OLED size and location

Panda's narrow 0.91-inch 128 x 32 module is 38 x 12mm PCB with 30 x 11.5mm glass and 22.384 x 5.58mm active pixels. The kit photo shows this narrow family, not the square 0.96-inch display. The model was already correctly sized; the surround was asymmetric and sharp.

The surround now has 1mm outer corner radii, a softened lip and 0.2mm window allowance around each glass edge. Position is aligned to J3 on the sourced official RGB board and the drawing's 2.19mm header/end offset. The previous visual moved 0.508mm left and 0.447mm up. Exact supplied clone/header and mounted height remain arrival checks. Verify OLED bezel height over the real MCU socket and header before printing. The nominal OLED PCB bottom is Z24, only 5.5mm above main PCB top Z18.5; source module dimensions do not prove that installed electronics stack. Check real encoder body/shaft and knob seating height too.

The OLED bezel is a separate printable CAD part, attached using two M2x6 screws from the detached plate underside into two 3mm M2 inserts. A support rail bypasses the module with a 13x39mm clear vertical corridor. The connected OLED and main PCB insert straight upward; continuous 18mm sweep checks clear the manufacturer's maximum PCB/glass dimensions. Bezel service requires PCB removal. The encoder platform is a continuous 19x16mm raised surface joined all around to the plate, with an open body cavity underneath and a 6.6mm shaft opening. The cap seat height is also a visual reference, so the apparent cap/cover flushness is not a measured hardware result.

## What remains

Only [five physical checks](planning/verify-on-hardware.md): delivered/populated clearance, switch/cap seating, printed fasteners, touch through the cover, and assembled safety/function. Use coupons first, not a full print to discover basic tolerance errors.

Wireless firmware, TPS65 integration, keymap, RGB/power behavior and charging need implementation and real testing. Order dates in the tracker are recorded estimates, not live tracking promises. Vendor quotes are historical and sends remain on hold.

### Outer-edge silicone

The selected unpurchased sheet is black self-adhesive 300 x 10 x 2mm, 1PCS from [XT-Home Store](https://he.aliexpress.com/item/1005008131582629.html?gatewayAdapt=glo2isr). Cut two flat 54 x 7mm strips. Each 0.5mm seat leaves nominally 1.5mm proud, with no side wrap, bevel or rounded profile. Test adhesion and desk contact first. Thickness is not a guaranteed friction coefficient. Superseded round feet and bought magnets are not needed for the current retention/strip scheme.

## Source and attribution

Case geometry is derived from **Hills8's "Sofle RGB MX/choc Case (PandaKB)"**:
https://www.printables.com/model/1460705-sofle-rgb-mxchoc-case-pandakb

Project source records identify the source license as **Creative Commons Attribution 4.0 (CC BY 4.0)**. The October 11 live page loads the author and model but its license widget fails to display, so that license label has not been freshly verified here. Keep this repository private and confirm the source license before public redistribution. This is not a blanket license for unrelated firmware, documents or third-party assets.

Modifications include the integrated right-side TPS65 enclosure, continuous screw-retained cover, battery service bottoms, rounded exterior, stand and underside-strip recesses, internal fasteners, and V8/V9 tolerance and wall changes. No endorsement by Hills8 or PandaKB is implied.

Hardware references:
- https://raw.githubusercontent.com/josefadamcik/SofleKeyboard/master/Sofle_RGB/PCB/SofleKeyboard.kicad_pcb
- https://cdn-shop.adafruit.com/product-files/6022/6022+-+datasheet.pdf
- https://pandakb.com/shop/parts/others/ssd1306-oled-display/
- https://pandakb.com/wp-content/uploads/2024/09/SSD1306-1.png
- https://pandakb.com/shop/pcb-kit/sofle-rgb-mx-pcb-kit/
- https://pandakb.com/guides/sofle-rgb-mx-build-guide/
- https://www.azoteq.com/images/stories/pdf/proxsense_i2c_trackpad_datasheet.pdf
- https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65

This repository is a private build record. Quotes, estimates and prototype geometry should not be treated as a purchase commitment or a fit guarantee.
