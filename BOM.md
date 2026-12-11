# Bill of materials - Sofle Touch

Everything used in the build, with the exact variant that was bought. V20 was built with these parts; the V21 case uses the same electronics and fasteners. Links are the listings used; any equivalent part works if the dimensions match.

## Electronics

| Photo | Part | Variant / spec | Qty | Source |
| --- | --- | --- | --- | --- |
| <img src="docs/parts/pcb-kit.jpg" height="90"> | Sofle RGB wireless PCB kit | "Sofle kit3 wireless": 2x Sofle RGB PCBs, 2x nRF52840 controllers (nice!nano v2 compatible), 2x OLEDs, sockets | 1 kit | [AliExpress](https://www.aliexpress.com/item/1005007205001435.html) |
| <img src="docs/parts/oled.png" height="90"> | OLED display | 0.91" 128x32 SSD1306, in the kit; only the left one is used | 1 | in the kit |
| <img src="docs/parts/tps65.jpg" height="90"> | Azoteq TPS65 trackpad module | 65 x 49 x 1.0 mm, IQS550, I2C address 0x74 | 1 | [Keycapsss](https://keycapsss.com/Azoteq-ProxSense-I2C-Touch-Sensor-Module-Capacitive-Trackpad/KC10195-65) |
| - | SK6812 MINI-E RGB LEDs | 3228 package, spares (easy to damage while soldering) | a few | AliExpress |
| - | EC11 rotary encoder | left half only | 1 | AliExpress |

## Switches and keycaps

| Photo | Part | Variant / spec | Qty | Source |
| --- | --- | --- | --- | --- |
| - | Outemu GTMX low-profile switches | Brown tactile | 58 (+2 spare) | [AliExpress](https://www.aliexpress.com/item/1005012126808698.html) |
| <img src="docs/parts/keycaps.jpg" height="90"> | Tai-Hao THT keycaps | THT DarkB for MX, low-profile shine-through | 1 set | [AliExpress](https://www.aliexpress.com/item/1005010125131275.html) |
| - | Aluminium encoder knob | 13 x 17 mm | 1 | [AliExpress](https://www.aliexpress.com/item/1005005518894073.html) |

## Power

| Part | Variant / spec | Qty | Source |
| --- | --- | --- | --- |
| LiPo battery | 603040, 3.7 V 800 mAh, no plug (fits the 30 mm bay in each half) | 2 | [AliExpress](https://www.aliexpress.com/item/33009806679.html) |
| USB-C Y splitter (optional) | Hagibis, charges both halves from one cable | 1 | [AliExpress](https://www.aliexpress.com/item/1005013257971061.html) |

## Case hardware (V21)

| Part | Variant / spec | Qty | Source |
| --- | --- | --- | --- |
| M2 heat-set inserts | M2 x 3 mm (9 keyplate bosses + 4 trackpad cover posts) | 13 + spares | [kit "Round Head Bolt YT2"](https://www.aliexpress.com/item/1005008394979732.html) |
| M2x8 button head screws | keyplate to case (5 left, 4 right), head height 1.4 mm or less | 9 | same kit |
| M2x5 screws | trackpad cover, driven from below | 4 | same kit |
| Folding laptop stands | aluminium, 65 x 20 x 5 mm folded; used as tenting feet | 2 | [AliExpress](https://www.aliexpress.com/item/1005007772714012.html) |
| Silicone anti-slip strip | self-adhesive 300 x 10 x 2 mm, cut to 2x 54 mm | 1 | [AliExpress](https://www.aliexpress.com/item/1005008131582629.html) |
| Dupont wires | female-female, for the trackpad hookup | 1 pack | [AliExpress](https://www.aliexpress.com/item/4000894671640.html) |
| Trackpad film (optional) | laptop trackpad protective sheet, cut to the cover | 1 | [AliExpress](https://www.aliexpress.com/item/1005012987643486.html) |

## Printed parts

V21, about 6 h 15 and 176 g of PLA in total. Files and settings: [case/latest/](case/latest/README.md).

| Part | Qty |
| --- | --- |
| Left case, right case | 1 each |
| Left keyplate with OLED hood, right keyplate with trackpad frame | 1 each |
| Trackpad cover | 1 |
| Plate spacer rings | 10 (12 printed) |

## Tools

Soldering iron, flush cutters (trim THT pins to 2.5 mm or less), a multimeter, a heat-set insert tip, a small screwdriver.
