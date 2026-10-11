# Sofle V11

Wireless split keyboard · RGB · integrated TPS65 trackpad

A custom Sofle with a clean floating profile, rounded case edges, hidden fasteners and removable battery bottoms.

## The complete view

https://github.com/user-attachments/assets/463d3774-02fd-4593-bc39-f93a8091ba5f

## Layers in motion

https://github.com/user-attachments/assets/23d25edc-65cb-439b-ac6f-1324d0e56289

The showcase reveals the case layers, then turns underneath to show the four folding stands in their sockets. Right-side stands open in the opposite direction for tenting.

<details>
<summary>Exploded layer guide</summary>

<img src="https://github.com/user-attachments/assets/7874b379-b5d0-4fc9-83f9-518716a5513d" alt="Sofle V11 exploded layers with navy shells and slate-blue keycaps" width="720" />

</details>

### Prototype, not a print release

V11 is a visual CAD review, not a physically validated build. The renders use THT-style slate-blue shine-through caps, a full-glass narrow SSD1306 OLED, and visual models of the purchased folding stands. OLED dimensions and stand mechanisms still need checking against the delivered parts. The OLED surround and encoder trim are proposed render-only inserts, not changes to the printable CAD. Physical fit, cable reach, touch sensing and print tolerances remain to verify. The saved V9 CAD remains the current file release.

---

<details>
<summary>Build status, files and technical notes</summary>

## Build status

**October 11, 2026:** V9 is approved for private file delivery and saved in Drive. It is a development prototype, not a physically validated production design. Vendor re-quotes and V9 sends are on hold. No print order has been placed.

- Seven separate parts: left/right shells, left/right bottoms, left/right keyplates, and one right trackpad cover.
- V9 fixes the narrow bottom webs beside the folding-stand pockets. Both shells and bottoms changed together. Do not mix them with older versions.
- Each final part is a valid single solid with a watertight mesh; the CAD checks found no overlap and 29 switch openings per half.
- Hardware fit, touch sensing, magnet retention and print accuracy still require coupons and real parts.
- Firmware has not been added yet. Wireless integration, TPS65 support, keymap, battery behavior and RGB power use remain work to do.

## Where to start

| Path | Contents |
| --- | --- |
| [case/v9/](case/v9/) | Current CAD, individual STLs, all-parts 3MFs, bed layouts, coupons and measurements |
| [case/v9/print/PRINT_NOTES.md](case/v9/print/PRINT_NOTES.md) | Printing orientation and limitations |
| [case/v9/DESIGN_REVIEW.md](case/v9/DESIGN_REVIEW.md) | V9 changes and measured bottom walls |
| [case/archive/](case/archive/) | V6, V7 and V8 historical packages, not current print files |
| [planning/parts-and-orders.md](planning/parts-and-orders.md) | Parts, order status and arrival estimates |
| [planning/vendor-quotes.md](planning/vendor-quotes.md) | Price comparison with version, VAT and shipping caveats |
| [planning/print-quote-threads.md](planning/print-quote-threads.md) | Quote thread state and no-contact hold |
| [planning/next-steps.md](planning/next-steps.md) | Fit checks, firmware and printer decision |
| [docs/renders/](docs/renders/) | Current assembled, orientation and wall-review images |

### Print layout versus assembled model

- `case/v9/print/sofle_v9_all_7_parts.3mf`: seven named bodies in print orientation, in **three side-by-side 250 mm regions**, not one printer bed.
- `case/v9/print/plates/`: three individual bed layouts. The largest Y span is about 247.53 mm, so nearly the full 250 mm usable bed is needed, or the parts must be rearranged.
- `case/v9/print/oriented_parts/`: individual STLs in millimeters. Touch cover face down; other parts flat underside down.
- `case/v9/print/sofle_v9_assembled_all_7_parts.3mf`: all seven bodies in assembled positions, with the two halves separated for viewing. **Not a print layout.**
- `case/v9/cad/`: STEP geometry and CadQuery source. Scripts require CadQuery/OpenCascade and additional Python dependencies; no reproducible environment is pinned yet.

No G-code or ready-to-run slicer profile is included. A slicer review must set supports/bridging, perimeters and a solid continuous touch skin before printing.

## Design decisions

| Decision | Rationale and remaining check |
| --- | --- |
| Wireless kit with USB charging | nRF52840-based wireless build; firmware and actual board fit remain to verify. RGB is intended mainly for plugged-in use. |
| TPS65 on the right half | Large 65 x 49 mm sensor; all 29 keys remain. Right OLED and encoder are removed; left keeps them. |
| Trackpad flush with keycap tops | Not flush with the case rim. Z=31.5 mm is a provisional CAD target until switches, caps and sensor are measured. |
| Continuous detachable trackpad cover | Smooth touch face, hidden magnet retention; test 0.8/1.0/1.2 mm skins on real hardware. Current cover is 1.0 mm. No PLA/PETG sensing guarantee. |
| Rounded edges and hidden fasteners | No external screw ears or exposed trackpad support legs. Six internal shell/bottom joints retained. |
| Removable bottoms | Battery service and inspection, rather than a sealed shell. |
| Rubber feet | Recesses for nominal 8 x 2 mm bumpers; eight installed feet across both halves. Buy ten to allow spares and verify real dimensions. |
| Two folding stands at each inner side | Four stands total. Recesses target 65.6 x 20.6 x 5.4 mm; flush/no-rattle fit depends on actual stand and adhesive thickness. |
| V9 wall fixes | Front stand center moved 1.75 mm inward and 0.5 mm along the case; rear moved 1.5 mm. One lower joint moved 2.5 mm in matching shell and bottom. Exterior, keyplates, trackpad and feet geometry preserved. |

### V9 measured bottom clearances

| Feature | Minimum / thickness (mm) |
| --- | ---: |
| Stand pocket to exterior | 2.130 |
| Front stand pocket to counterbore | 2.410 |
| Rear stand pocket to counterbore | 1.902 |
| Stand pocket to foot pocket | 4.000 |
| Counterbore to exterior | 2.572 |
| Counterbore to foot pocket | 2.119 |
| Foot pocket to exterior | 5.589 |
| Roof above stand pocket | 2.100 |
| Roof above foot pocket | 6.300 |
| Battery tray wall | 1.800 |
| Bottom screw boss radial wall | 3.350 |

These are measured cutout webs and selected structural features, not a claim that every surface is at least 1.2 mm. The intentional 1 mm touch membrane is not a structural wall to thicken. Geometry checks do not prove strength, fit or print success.

![Bottom wall review](docs/renders/v9_wall_comparison.png)

## Parts and arrivals

The kit is the long pole, with an estimated arrival around **November 8, 2026**. Stands were estimated around **October 24, 2026**; most other AliExpress parts were estimated October 24-30. These are recorded order estimates, not live tracking promises.

Magnets and the TPS65 are ordered. **Rubber feet still need to be bought.** Full tracker: [parts and orders](planning/parts-and-orders.md).

## Next steps

1. Receive and measure the real hardware, then print small coupons for switches, inserts/screw heads, trackpad skins, magnets, stands and feet.
2. Dry-fit the populated PCB, controller, sockets, battery leads and sensor cable. Check full key travel and touch sensing before a full case print.
3. Decide whether to buy a printer or resume vendor quotes. Existing prices are historical and do not quote V9.
4. Build and test firmware for both halves, TPS65, keymap, RGB and power management.


</details>

## Source and attribution

Case geometry is derived from **Hills8's "Sofle RGB MX/choc Case (PandaKB)"**:
https://www.printables.com/model/1460705-sofle-rgb-mxchoc-case-pandakb

Project source records identify the source license as **Creative Commons Attribution 4.0 (CC BY 4.0)**. The October 11 live page loads the author and model but its license widget fails to display, so that license label has not been freshly verified here. Keep this repository private and confirm the source license before public redistribution. This is not a blanket license for unrelated firmware, documents or third-party assets.

Modifications include the integrated right-side TPS65 enclosure, continuous magnetic cover, battery service bottoms, rounded exterior, stand and rubber-foot recesses, internal fasteners, and V8/V9 tolerance and wall changes. No endorsement by Hills8 or PandaKB is implied.

Hardware references:
- https://pandakb.com/shop/pcb-kit/sofle-rgb-mx-pcb-kit/
- https://pandakb.com/guides/sofle-rgb-mx-build-guide/
- https://www.azoteq.com/images/stories/pdf/proxsense_i2c_trackpad_datasheet.pdf
- https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65

This repository is a private build record. Quotes, estimates and prototype geometry should not be treated as a purchase commitment or a fit guarantee.
