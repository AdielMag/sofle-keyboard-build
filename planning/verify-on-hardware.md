# Verify on hardware

Use this before ordering a full print or calling Sofle Touch print-ready. Official RGB source switch centers and drill centers align with the Panda-derived case; sourced outline is 143.37x 111.75 mm and thickness 1.6 mm. The complete board reveals interference with continuous support cylinders and part of the controller border at the old illustrative height, so revise the vertical support stack before a full print. The PG 618 half-height drawing specifies 14 mm opening and 1.5 mm plate seating, while the inherited plate is 1.8 mm. Tai-Hao publishes THT 18.1x 18.1x 3.94 mm outer envelope. Online dimensions reduce guesswork, but a source model is not proof of the delivered clone kit or a particular print process. Current work is development CAD. Use the current matching revision only; never mix case parts from V 9 and V 11.

## Record the parts

- [ ] Photograph both sides of the actual PCB and identify board revision, controller, sockets and components.
- [ ] Compare PCB outline, mounting holes and key positions with the source/reference geometry.
- [ ] Record delivered OLED, encoder, USB connector, power switch and battery lead configuration.
- [ ] Check supplied YT 2 inserts and M 2 screws match the selected sizes. No need to measure every screw if the conservative recess fits.

## Small coupons first

- [ ] Print switch openings at 1.5 and 1.8 mm plate thickness. Test retention, removal and full key travel with the purchased Outemu GTMX LOW Brown switch and Taihao THT MX cap.
- [ ] Print heat-set pilots around the chosen 3.0 mm target in the intended plastic and orientation. Check insert installation depth, boss cracking, gentle tightening and pullout resistance. Do not tighten against a blind-hole bottom.
- [ ] Test a screw recess/access coupon with M 2 button heads and a slim 1.3 mm hex tool. Do not assume large interchangeable-bit holders fit.
- [ ] Print TPS 65 skins at 0.8, 1.0 and 1.2 mm with a continuous solid sensing face. Test adhesive, film, normal touch, edge touch, gestures and noise with the real module before choosing thickness.
- [ ] Test stand and silicone-seat coupons with the actual adhesive thickness and chosen print process.

## Mechanical dry-fit

- [ ] Verify populated PCB, hotswap sockets, solder joints, controller and headers clear shell and bottom. Check all mount holes without forcing the board.
- [ ] Verify switch seating and every key's full travel. Check thumb keys, cap-to-cap gaps and adjacent trackpad clearance.
- [ ] Compare trackpad surface height with the real keycap surface. CAD top target alone does not establish flushness.
- [ ] Check TPS 65 outline/components/connector, cable orientation and bend clearance. Keep sensor components and cable clear of new fastening posts and driver paths.
- [ ] Fit four M 2x 5 trackpad screws and 3 mm-long M 2/3.2 mm-OD inserts. Check top remains smooth and cover locates without rocking; do not overtighten.
- [ ] Match the older plate and six shell/bottom joints per half to actual YT 2 insert length, bolt length and engagement. They are not automatically verified by the new cover hardware check.
- [ ] Confirm OLED screen/PCB/header height, encoder body/shaft/knob fit, USB plug clearance, power-switch access and cable reach.
- [ ] Fit finished batteries including wrap, protection board and leads, with strain relief and suitable free space. Avoid compression and sharp edges; no shorted or pinched wires.
- [ ] Check removable bottoms can be serviced without pulling leads or removing unrelated parts.
- [ ] Fit all four stands including adhesive; test folded clearance, stop angle and holding stiffness. Verify new screw access is not covered by a stand.
- [ ] Test both flat and tented desk contact, stability and all stand tips. Rendered deployment is not a stability test.
- [ ] Fit two 54x 7 mm flat strips, nominal 2 mm thick in 0.5 mm seats. Test adhesion, compression, grip and contact before assuming the nominal 1.5 mm projection is enough.

## First print inspection

- [ ] Review printer bed size and orientation; current STL files are not G-code or a slicer profile.
- [ ] Set material, supports/bridges, perimeters and solid touch skin in the slicer. Inspect actual preview layers.
- [ ] Check shrinkage, warped bottoms, split bosses, thin webs, seams, plate flatness and cover surface before assembly.
- [ ] Confirm the whole assembly tolerates normal handling without creaking, deflection or loose hardware. CAD validity and watertight meshes do not prove strength.

## Powered checks

- [ ] Verify battery polarity, controller charging behavior, USB charging arrangement and splitter use before connecting cells.
- [ ] Test both halves, all keys, encoder, OLED, wireless link and TPS 65 after firmware is implemented.
- [ ] Check RGB power use, sleep/wake behavior and battery behavior. Do not treat rendered RGB/OLED labels as implemented firmware.

Record failed checks, actual dimensions and revision changes alongside the parts tracker before releasing a full-print package.

## Online references

- [Official Sofle RGB KiCad](https://github.com/josefadamcik/SofleKeyboard/blob/master/Sofle_RGB/PCB/SofleKeyboard.kicad_pcb)
- [PandaKB kit/build guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/)
- [Bought GTMX half-height switch listing](https://www.aliexpress.com/item/1005012126808698.html)
- [Gaote half-height family drawing hosted by Adafruit](https://cdn-shop.adafruit.com/product-files/6022/6022+-+datasheet.pdf), black variant; do not substitute its linear force for Brown.
- [Tai-Hao THT footprint](https://tai-hao.com/catalog/ins.php?index_id=108) and [official 3.94 mm profile chart](https://tai-hao.com/upload/catalog_b/8492f 63d 0bba 79a 065175373ce 748013.jpg).
