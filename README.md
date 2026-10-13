# Sofle Touch

**Wireless split keyboard · integrated TPS65 trackpad · RGB**

V11 is the current development CAD, revised 13 October 2026: rounded navy shells, slate-blue THT-style caps, left OLED/encoder, right TPS65 and flat underside strips. The render keeps a clean, flush-looking top with no visible trackpad screws. Real cap seating and physical fit are not yet proved.

## A closer look

Eight-second orbit, 30fps and 240 distinct angles, with the corrected OLED surround and sourced stack.

https://github.com/user-attachments/assets/d8abccc4-2704-44aa-b761-b6950b700e1e

## Inside Sofle Touch

Twelve-second 30fps layer reveal and folding-stand showcase. The stand motion is a visual reference, not proof that all four tips touch together.

https://github.com/user-attachments/assets/6d000f19-2563-46ea-bc2a-6a64306a3c59

<details>
<summary>Exploded layers and OLED detail</summary>

<img src="https://github.com/user-attachments/assets/0c84dd85-5b07-4517-a1a8-d64c31d9847f" alt="Current sourced stack with separated caps, switches, plates, PCB references, shells and bottoms" width="720" />

<img src="https://github.com/user-attachments/assets/b08a4e0f-ce64-4d89-b5e3-012a3dfef79d" alt="Rounded left OLED surround, aligned to sourced header and module drawing" width="720" />

</details>

## Current files

- [V11 STEP/STL CAD package](https://drive.google.com/file/d/1MwyvHQJrw8hHP6b1wnnak9-1JZhYnWLA/view?usp=drivesdk&authuser=adiel12430%40gmail.com): seven mechanical parts, two non-printable sourced board references, checks and source notes.
- [V11 all-assets package](https://drive.google.com/file/d/10LAgMbvsPsUhagOOtQMLrTfmobDDB2EJ/view?usp=drivesdk&authuser=adiel12430%40gmail.com): same CAD, editable Blender scene, source scripts, review images and current videos.
- [Five hardware checks](planning/verify-on-hardware.md).
- [Parts and orders](planning/parts-and-orders.md), [vendor records](planning/vendor-quotes.md) and [quote threads](planning/print-quote-threads.md).

Both Drive packages are private. CAD binaries are delivered through Drive; GitHub binary import remains blocked. V9 and earlier folders in this repository are historical. Do not mix their bodies, plates, bottoms or print layouts with this V11 package. No full-print order or vendor send is authorized by this update.

## What changed and what passed

- All 58 switch seats are 1.5mm. Local underside pockets preserve thicker perimeter/ribs.
- PCB bottom/top is 16.9/18.5mm, from the sourced PG618 family flange-to-board stack. The original board-height visual has been replaced.
- Controller-border relief and PCB supports now clear the sourced full board outline. Ten slim necks pass through the 4.1mm mounting bores with 0.25mm nominal radial gap; broad bosses sit 0.3mm below the board.
- Maximum sourced switch body/flange envelopes clear all 58 openings. Seven CAD parts are valid single solids, with watertight STL meshes. Sourced PCB-to-case/plate/bottom intersections and same-half mechanical overlaps are zero.
- Plate hardware: ten M2x8 screws and ten M2 inserts, 3mm long, OD 3.2. Nominal 2.7mm screw engagement and 0.5mm tip margin. Install inserts from the detached shell underside before PCB/plate assembly. All ten installation paths clear in CAD.
- Trackpad cover uses four M2x5 screws from below into four M2 inserts, 3mm long. The 1.0mm touch skin and flat top are retained. Four driver paths clear; the stated sensor envelope remains clear. Magnets are no longer the cover retention method.
- One flat 54 x 7 x 2mm silicone strip sits under each outer edge. Four stand recesses remain 65.6 x 20.6 x 5.4mm for the purchased nominal 65 x 20 x 5mm stands.

These are envelope checks against cited reference geometry, not a physical-fit or print guarantee. The package's STACK_REVIEW.md, check JSON and source ledger contain details.

## OLED size and location

Panda's narrow 0.91-inch 128 x 32 module is 38 x 12mm PCB with 30 x 11.5mm glass and 22.384 x 5.58mm active pixels. The kit photo shows this narrow family, not the square 0.96-inch display. The model was already correctly sized; the surround was asymmetric and sharp.

The surround now has 1mm outer corner radii, a softened lip and 0.2mm window allowance around each glass edge. Position is aligned to J3 on the sourced official RGB board and the drawing's 2.19mm header/end offset. The previous visual moved 0.508mm left and 0.447mm up. Exact supplied clone/header and mounted height remain arrival checks.

The OLED surround and encoder trim are render-only. They are not printable attached parts in the seven-part CAD package. The cap seat height is also a visual reference, so the apparent cap/cover flushness is not a measured hardware result.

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
