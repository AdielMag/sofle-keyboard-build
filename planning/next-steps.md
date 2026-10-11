# Next steps

## Physical fit before the full print

- Measure received kit and populated PCB. Check controller/header, socket, USB, encoder/OLED and power-switch positions.
- Print switch clips at 1.5 and 1.8 mm before choosing a final plate thickness. Current full plate remains 1.8 mm.
- Calibrate inserts and screw-head clearances; do not force inserts into nominal holes.
- Print 0.8/1.0/1.2 mm touch-cover coupons with plain, unfilled PLA or PETG. Test taps, swipes, edges and noise with the real TPS65 assembly.
- Test magnet polarity, seated spacing, pull, corner peel, swipe shear and cable tug.
- Check folding-stand recesses with adhesive included and verify flush/no-rattle desk contact.
- Buy rubber feet after checking nominal 8 x 2 mm fit; validate installed projection and stability.
- Dry-fit batteries and all cables with no crushing or sharp bends. Confirm polarity and charging safely before closing the case.

## Firmware

Create a separate firmware directory only when actual source exists. Choose and verify the wireless Sofle configuration, TPS65 driver/module, I2C pins, right-side sensor role, keymap, left OLED/encoder behavior, RGB and power management. Current repository contains no firmware or tested driver configuration. Flash and test each half before integration.

## Printer versus service

The user is considering a printer, including second-hand options. No printer has been selected or bought. Compare usable build area (layouts approach 250 mm), bed/surface for the touch cover, supports, reliability, condition, accessories, warranty and delivered total. Do not use old vendor prices as V9 quotes. No purchase authority is implied.

## Release gates

1. Coupon fits and touch sensing verified.
2. Populated hardware and cables dry-fit.
3. Print route and exact total approved.
4. Full prototype printed, inspected and assembled.
5. Firmware validated and full key/sensor/battery behavior tested.

V9 render/private-file approval does not pass these physical or purchase gates.
