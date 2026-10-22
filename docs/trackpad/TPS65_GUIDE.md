# TPS65 Trackpad - Solder + Assembly Quick Guide

For the right half of the Sofle RGB V2.1 (wireless, nice!nano-compatible MCU). Same board as the left half - only the differences and the trackpad work are listed here.

## 1. What to solder on the right PCB

![Right half - what to solder for the TPS65](A-board-soldering.png)

1. **Short the 4 OLED jumpers** (solder bridge each) - same as the left half.
2. **Fit the 4-pin OLED header** (GND / VCC / SCL / SDA). No OLED module goes on the right half - this header is now the **trackpad port**. Confirm the pin order on your board's silk before wiring.
3. **Do NOT fit**: TRRS jack, D2 diode, 5.1K resistor (wired-build only), and no encoder body on the right.
4. **RDY and NRST** come from the two outer pads of the empty right encoder footprint (3-pin side). The middle pad is the common - leave it. Solder one thin wire to each outer pad.

## 2. Wiring the TPS65 (6 wires)

![TPS65 wiring map](B-tps65-wiring.png)

| Right PCB | TPS65 J1 (ZIF 6-pin) |
|---|---|
| OLED header GND | pin 3 GND |
| OLED header VCC (3.3V) | pin 4 VDDHI (3V3) |
| OLED header SCL | pin 5 SCL |
| OLED header SDA | pin 6 SDA |
| Encoder pad A | pin 1 RDY |
| Encoder pad B | pin 2 NRST |

Pin 1 is RDY - the module silk is labeled RDY NRST GND 3V3 SCL SDA.

**Before connecting the module:**
1. Multimeter on the OLED header: VCC to GND must read about **3.3V** (module max is 3.6V). If it reads 5V, STOP.
2. Continuity-beep the two encoder pads to the MCU socket pins and **write down the two pin numbers** - the firmware needs them for rdy-gpios / rst-gpios.
3. Check the Keycapsss package for an FFC cable - the order listed the module only. If no cable is included, you need a 6-pin FFC (likely 0.5 mm pitch - verify against the connector in hand).

Facts: Azoteq TPS65 module (IQS550), I2C address **0x74**, supply 1.65-3.6V, 65 x 49 x 1.0 mm (datasheet rev 1.06).

## 3. Assembly into the case

![TPS65 assembly stack-up](C-tps65-assembly.png)

![Trackpad cover - actual V11 CAD](D-cover-cad.png)

1. The cover's top is a **1.0 mm printed skin** - that is the touch surface. Flat, no visible screws.
2. The TPS65 has **3M adhesive (0.13 mm) pre-applied** - peel the liner by its pull tab and stick the module to the underside of the skin, **sensor side UP toward the skin, component side (ZIF connector) DOWN**.
3. Route the cable toward the PCB with gentle bends - no pinching, no compression on the sensor.
4. Fasten the cover from inside the case: **4x M2x5 screws into 4x M2 3 mm heat-set inserts** (in the cover bosses). Snug, not crushed - plastic bosses.

**Test first:** stick the module under the cover, plug USB, and check touch THROUGH the 1.0 mm skin before final assembly. Azoteq rates overlays up to 3 mm, 1 mm optimum - 1.0 mm should work as printed; if touch is weak, that measurement is the first thing to revisit.

## 4. Firmware (for later)

- ZMK config: [PandaKBLab/zmk-for-keyboards](https://github.com/PandaKBLab/zmk-for-keyboards), branch `zmk-for-sofle-RGB` (nice_nano_v2).
- Trackpad driver: [beekeeb/zmk_driver_azoteq](https://github.com/beekeeb/zmk_driver_azoteq) (TPS65 supported; needs rdy-gpios + rst-gpios = the two pin numbers you wrote down).
- Split pointing: [ZMK pointing docs](https://zmk.dev/docs/hardware-integration/pointing) (right half is the peripheral; input splits to the left/central).

## Sources

- Azoteq TPS65 module datasheet rev 1.06 (dimensions, pinout, 0x74, overlay ratings)
- PandaKB Sofle RGB MX build guide (wireless skips, OLED jumpers) - pandakb.com/guides/sofle-rgb-mx-build-guide/
- V11 CAD: ASSEMBLY.md (cover fastening), verify-on-hardware.md (1.0 mm touch test), stl/right_trackpad_cover_1p0.stl
- Keycapsss TPS65 module photos (silk labels, ZIF connector, adhesive tab)
