# Verify on hardware

Only checks that online dimensions and CAD cannot settle. Switch seats are decided at **1.5mm**, not a 1.5/1.8mm comparison. The sourced PCB/support and switch-envelope interference is fixed in the13 October stack revision; actual delivered parts and printing still need the checks below.

- [ ] **Delivered parts and populated clearance:** confirm the PCB revision matches the source family, verify OLED bezel height over the real MCU socket and header, encoder body/shaft and seated knob height, then dry-fit the populated board, sockets, controller/OLED/encoder, plugs, battery and TPS65 connector/cable. Nothing should be compressed, pinched or forced. This checks clone/component differences and real cable bends, not remeasuring every published dimension.
- [ ] **Switch and cap seating:** one 1.5mm-seat coupon with the purchased switch and THT cap. Confirm latch feel, seated cap height and full travel; then check thumb/trackpad clearance in the assembled print.
- [ ] **Printed fasteners:** one insert-pilot coupon in the chosen material, followed by a gentle assembly. Confirm the insert holds without splitting the boss, screws do not bottom out, the cover sits flat and the slim hex tool reaches all four screws.
- [ ] **Touch through the cover:** test the real TPS65 with the intended 1.0mm skin, adhesive and finish. Check normal and edge touches/gestures and noise before changing thickness.
- [ ] **Assembled safety and function:** check stand/strip adhesion and flat/tented stability, then verify battery polarity/charging and all keys, wireless, encoder/OLED and trackpad work with the installed firmware.

These are acceptance checks, not a guarantee of physical fit. Use one matching CAD revision. Record only failures and the changes they require alongside [parts and orders](parts-and-orders.md).
