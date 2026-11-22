# V12 -> V13 real-hardware fit report

All values are case-local mm (z = 0 at the case underside, PCB top = z 20.82 in V13).
Fixes and assembly notes are in `../../v13/README.md`.

## Reference data (`ref/`)

| Part | Source | Key numbers |
|---|---|---|
| PCB | `ref/sofle_rgb_v2.1.kicad_pcb` (josefadamcik/SofleKeyboard, Sofle_RGB). PandaKB: "based on Sofle_RGB". | 1.6 thick; mount holes TH3..TH7 d4.1; 29 MX hot-swap footprints |
| Switch | `ref/outemu_gtmx_drawing.jpg` (AliExpress listing, OUTEMU GTMX) | MX bottom housing; plate-top -> PCB-top 5.0; 7.0 above plate; 1.5 plate seat |
| Hot-swap socket | Kailh MX socket STEP (vertex outline) | 14.5 x 5.9 two-lobe outline, 1.85 below PCB |
| Trackpad | `ref/azoteq_trackpad_datasheet_v1.06.pdf` | 65.0 x 49.0 +-0.2; PCB 1.0 +-10%; full stack 2.03 (2.23 with Mylar, x1.10 tolerance) |
| Keycap | Tai-Hao THT low profile | 18.1 x 18.1; height **not published** (model: top about z 36) |
| Battery | 603040 | 6 x 30 x 40 |
| Controller / OLED | nice!nano-compatible 17.8 x 33.0; 0.91" 128x32 OLED 12 x 38 | heights **not measured**, worst case used |

## Checks (scripts in this folder)

| Script | What it proves | V12 | V13 |
|---|---|---|---|
| `check_pcb_mount.py` | case solid inside the PCB slab (z 19.22..20.82) at the GTMX 5.0 mm spacing | 157 mm2 clash per side | **0** |
| `check_pcb_mount.py` | spigot radial play in the d4.1 holes | TH4 -0.11 (binds) | **+0.16..+0.25** |
| `headroom.py` | lowest solid above each controller | 24.02 on both sides (3.2 above PCB) | left **42.32** (hood), right **29.62** (rim pocket) |
| `clearance.py` | every worst-case envelope vs case/keyplate/hood/cover at 0.2 mm or more | 6 fails | **0 fails** |

`clearance.py` envelopes:
- PCB with holes
- GTMX bodies and centre posts
- Kailh sockets (real outline)
- left: controller sockets/board/USB-C, OLED header/module, USB plug path, EC11 + knob
- right: controller, USB plug path, TPS65 stack
- batteries
- keycaps vs hood

Results are in `clearance.json`.

## Other measured facts

- Switch-hole fit to KiCad: rms 0.021 mm, max 0.094 mm (29 keys). Plate holes 14.15 for the 14.0 body.
- PCB to inner wall: 4.95 mm minimum.
- Battery trays: 32 x 46, floor z 7.5. The 30 x 40 x 6 cell gets 1.0 mm per side and sits 3.87 mm under the hot-swap sockets.
- Trackpad cover pocket 66.6 x 50.6 holds the 65 x 49 module with 0.8 mm per side.
- The V12 Blender stand-fit scene shows the cover **upside-down** (z 28.7..32.5). The correct pose is skin-up on the rim, z 31.72..35.52, which puts the trackpad top level with the keycaps (V9 `KEYTOP_Z`).
- Closest keycap pair: 0.8 mm (thumb keys).

## Still unverified (needs the real board or a ruler)

- Real heights of the controller and OLED stacks. The hood is sized for the worst case; lower it with one reading.
- PandaKB-only parts: power switch and MX1.25 socket positions; whether a reset switch (RSW1) is fitted (it must be 3.2 mm tall or less).
- Keycap height and TPS65 underside component positions. The IQS550 and ZIF are modelled at approximate positions, but the worst-case height is used everywhere.
