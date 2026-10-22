# TODO - open items

Everything not 100% closed, in one place. Check an item only when it is verified on real hardware.

## Hardware checks before a full print

From [planning/verify-on-hardware.md](planning/verify-on-hardware.md) - use the test coupons first, not a full print:

- [ ] Dry-fit the populated PCB (sockets, controller, OLED, encoder, USB, power switch, battery, TPS65 cable) - nothing compressed or pinched
- [ ] Switch + cap coupon at 1.5 mm seat: latch feel, seated cap height, full travel
- [ ] Insert-pilot coupon: insert holds without splitting the boss, screws don't bottom out
- [ ] Touch through the 1.0 mm printed skin with the real TPS65 (normal + edge touches, noise)
- [ ] Assembled safety and function: stand/strip adhesion, battery polarity and charging, all keys, wireless, encoder/OLED, trackpad

## Trackpad arrival checks

- [ ] Check the Keycapsss package for a 6-pin FFC cable - the order listed only the module; if missing, source one (likely 0.5 mm pitch, verify in hand)
- [ ] Confirm the OLED header pin order on the board silk before wiring
- [ ] Measure ~3.3V between OLED header VCC and GND before connecting the module (max 3.6V)
- [ ] Continuity-beep the two encoder pads to the MCU socket pins; record the pin numbers for the firmware (rdy-gpios / rst-gpios)
- [ ] Battery polarity before soldering: red to B+, black to B-

## Right-half soldering (in progress)

- [ ] Short the 4 OLED jumpers, fit the 4-pin header - see [docs/trackpad/A-board-soldering.png](docs/trackpad/A-board-soldering.png)
- [ ] Skip TRRS jack, D2, 5.1K resistor (wireless build)
- [ ] RDY/NRST wires on the two outer encoder pads; no encoder body on the right

## Firmware

- [ ] Fork [PandaKBLab/zmk-for-keyboards](https://github.com/PandaKBLab/zmk-for-keyboards) (branch `zmk-for-sofle-RGB`) and add [beekeeb/zmk_driver_azoteq](https://github.com/beekeeb/zmk_driver_azoteq) with the recorded RDY/NRST pins
- [ ] Enable split pointing ([ZMK docs](https://zmk.dev/docs/hardware-integration/pointing))
- [ ] Keymap, OLED behavior, RGB, power management
- [ ] Flash and test each half, then integration test

## Purchases and returns

- [ ] Buy the silicone anti-slip strip ([listing](https://he.aliexpress.com/item/1005008131582629.html), choose 300x10x2mm 1PCS)
- [ ] Return the duplicate Hagibis splitter in-app (free, 90-day window) when it arrives
- [ ] Printer: decide on the used Bambu Lab A1 hunt vs a print service

## Docs and repo

- [ ] README refresh: merge to main after review (preview branch `readme-refresh`)
- [ ] Re-verify the source license label on [Printables 1460705](https://www.printables.com/model/1460705) before any public redistribution
