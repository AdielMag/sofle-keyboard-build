<div align="center">

# Sofle Touch

**A wireless split ergonomic keyboard with a built-in trackpad - designed, sourced and hand-built from scratch.**

![Sofle Touch - full orbit of the current V11 design](docs/v11/sofle-real-orbit.gif)

![layout](https://img.shields.io/badge/layout-Sofle%20RGB%20V2.1-1f6feb)
![firmware](https://img.shields.io/badge/firmware-ZMK-6f42c1)
![wireless](https://img.shields.io/badge/wireless-nRF52840%20BLE-2da44e)
![trackpad](https://img.shields.io/badge/trackpad-Azoteq%20TPS65-d4a72c)
![case](https://img.shields.io/badge/case-3D%20printed%20V11-57606a)
![status](https://img.shields.io/badge/status-being%20built%20now-brightgreen)

</div>

58 low-profile keys in two wireless halves. An OLED and encoder on the left, and a full 65 x 49 mm Azoteq TPS65 trackpad on the right, hidden under a 1 mm printed touch skin - no visible screws, no cut-out window. The case is a fully parametric, 3D-printed design (V11), verified in CAD against the real PCB, switches and keycaps.

## Contents

- [Gallery](#gallery)
- [Build your own](#build-your-own)
  - [1. Get the parts](#1-get-the-parts)
  - [2. Solder the boards](#2-solder-the-boards)
  - [3. Wire the trackpad](#3-wire-the-trackpad)
  - [4. Print and assemble the case](#4-print-and-assemble-the-case)
  - [5. Firmware](#5-firmware)
- [Project files](#project-files)
- [Build status](#build-status)
- [Open items](#open-items)
- [Attribution](#attribution)

## Gallery

12-second layer reveal - every printed part and where the electronics sit:

![Layer reveal and folding-stand showcase](docs/v11/sofle-real-showcase.gif)

| Assembled view | OLED bezel (8th printed part) | Trackpad cover |
| --- | --- | --- |
| ![Assembled](docs/v11/v11-seated.png) | ![OLED bezel](docs/v11/v11-bezel-assembled.png) | ![Trackpad cover](docs/trackpad/D-cover-cad.png) |

## Build your own

### 1. Get the parts

Everything needed, with variants, quantities, links and photos: **[BOM.md](BOM.md)**. Most parts are one AliExpress order plus the trackpad module from Keycapsss.

### 2. Solder the boards

Follow the **[PandaKB Sofle RGB MX build guide](https://pandakb.com/guides/sofle-rgb-mx-build-guide/)** - it covers the whole board with photos. Wireless build notes:

- Skip the TRRS jack, the D2 diode and the 5.1K resistor (wired-build only).
- Short the 4 OLED jumpers on each half.
- Battery: red wire to **B+**, black to **B-**. Check polarity before soldering - a reversed LiPo kills the controller.
- The two top MCU holes stay empty.

**Right-half differences for the trackpad:** no OLED module and no encoder, but still short the OLED jumpers and fit the 4-pin OLED header - it becomes the trackpad port. Keep the two outer encoder pads clean; they carry the trackpad's RDY/NRST wires. Step-by-step render: [docs/trackpad/A-board-soldering.png](docs/trackpad/A-board-soldering.png).

### 3. Wire the trackpad

Six wires from the right PCB to the TPS65's 6-pin ZIF connector (RDY, NRST, GND, 3V3, SCL, SDA). Before connecting, measure ~3.3V on the header's VCC pin (module max 3.6V).

Full wiring map, safety checks and assembly stack-up: **[Trackpad guide](docs/trackpad/TPS65_GUIDE.md)**.

### 4. Print and assemble the case

V11 is 8 printable parts: 2 shells, 2 keyplates, 2 bottoms, OLED bezel, trackpad cover. Fastened with M2 heat-set inserts and screws - the trackpad cover screws in from below, so the touch surface stays flat and clean.

- [V11 CAD package (STEP + STL)](https://drive.google.com/file/d/1MwyvHQJrw8hHP6b1wnnak9-1JZhYnWLA/view) - parts, checks and source notes.
- [V11 all-assets package](https://drive.google.com/file/d/10LAgMbvsPsUhagOOtQMLrTfmobDDB2EJ/view) - same CAD plus editable Blender scene, scripts and renders.

Assembly order and torque notes are in the package's `ASSEMBLY.md`. Print the small test coupons first (switch seat, insert pilot), not the full case.

### 5. Firmware

ZMK, based on the PandaKB Sofle RGB config:

- Config: [PandaKBLab/zmk-for-keyboards](https://github.com/PandaKBLab/zmk-for-keyboards), branch `zmk-for-sofle-RGB` (nice!nano V2).
- Trackpad driver: [beekeeb/zmk_driver_azoteq](https://github.com/beekeeb/zmk_driver_azoteq) - TPS65 supported (I2C address 0x74, needs the RDY/NRST GPIO numbers).
- Split pointing: [ZMK pointing docs](https://zmk.dev/docs/hardware-integration/pointing) - the right half sends pointer input to the left.

## Project files

| Path | What it is |
| --- | --- |
| [BOM.md](BOM.md) | Every part: variant, quantity, link, photo, arrival status |
| [TODO.md](TODO.md) | Open checks and tasks, nothing hidden |
| [docs/trackpad/](docs/trackpad/) | Trackpad soldering, wiring and assembly pack |
| [docs/v11/](docs/v11/) | Current GIFs and renders |
| [planning/parts-and-orders.md](planning/parts-and-orders.md) | Live order tracker (order numbers, states) |
| [planning/verify-on-hardware.md](planning/verify-on-hardware.md) | The 5 physical checks before a full print |
| [planning/](planning/) | Vendor quotes, quote threads, next steps |
| [case/archive/](case/archive/) | Historical V6-V9 CAD, kept for reference - superseded by V11 |

## Build status

- [x] Case designed and verified in CAD against the real PCB, switches and caps (V11)
- [x] All parts ordered; PCB kit and fasteners in hand
- [x] Left half soldered, flashed and working
- [ ] Right half soldering (in progress)
- [ ] Trackpad wiring and touch-through-skin test
- [ ] Case printing (printer hunt in progress)
- [ ] Firmware: keymap, TPS65 driver, RGB

## Open items

Everything not 100% closed lives in **[TODO.md](TODO.md)** - hardware checks, trackpad arrival checks, firmware, purchases and returns.

<details>
<summary>Short version</summary>

- 5 physical fit checks before committing to a full print (coupons first)
- Trackpad: confirm the FFC cable is in the package, header pin order, ~3.3V on VCC
- Firmware is configured but not yet built or flashed with the trackpad driver
- One silicone strip still to buy; one duplicate splitter to return
- Source license label on Printables to re-verify before any public redistribution

</details>

## Attribution

Case geometry is derived from **[Hills8's Sofle RGB MX/choc Case (PandaKB)](https://www.printables.com/model/1460705-sofle-rgb-mxchoc-case-pandakb)**, identified in project records as **CC BY 4.0**. Modifications: integrated TPS65 enclosure and screw-retained cover, battery service bottoms, rounded shell, stand and strip recesses, internal fasteners. No endorsement by Hills8 or PandaKB is implied.

Hardware: [PandaKB Sofle RGB](https://pandakb.com/shop/pcb-kit/sofle-rgb-mx-pcb-kit/) · [Azoteq TPS65](https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65) · [SofleKeyboard source](https://github.com/josefadamcik/SofleKeyboard)

---

*Private build record. Quotes, estimates and prototype geometry are not a purchase commitment or a fit guarantee.*
