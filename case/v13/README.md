# Sofle V13 - one-piece case, real-hardware fit fix (from V12)

V13 is V12 with the fixes from the real-part fit check (`../v12/fit-check/REPORT.md`).
Each fix comes from a measurement against the official Sofle RGB v2.1 KiCad board, the Outemu GTMX drawing,
the Kailh MX socket STEP and the Azoteq TPS65 datasheet. No caliper data exists, so every height uses the
**worst-case (tallest plausible) stack + 0.5 mm margin**.

Rebuild: `python build_v13.py` then `python build_oled_hood.py` (needs trimesh + manifold3d + shapely).

## Files (`one-piece/`, Z-up, min corner at origin)

| File | Notes |
|---|---|
| `sofle_v13_onepiece_left_case.stl` / `_right_case.stl` | bosses lowered, TH4/TH6 re-centred, deeper pilots; right TH3 socket relief |
| `sofle_v13_onepiece_left_keyplate.stl` / `_right_keyplate.stl` | spigots +1.40 mm; left controller opening widened; right rim pocket |
| `sofle_v13_left_oled_hood.stl` | **new** - OLED/controller hood (print lid-down, no supports) |
| `sofle_v9_right_trackpad_cover_1p0.stl` | unchanged copy |

Assembly offsets (case-local mm): keyplate **z +19.22** (was 20.62 in V12); hood **(119.927, 69.645, 24.32)**;
trackpad cover is printed skin-down. To assemble it, flip it skin-up and sit its walls on the rim top: x 0..61, y 33.2..114.2, z 31.72..35.52.

## Changes vs V12

| # | Problem in V12 | Fix in V13 |
|---|---|---|
| 1 | GTMX needs plate-top -> PCB-top = 5.0 mm, so the PCB must sit at z 19.22..20.82. The V12 bosses rose to z 20.60, lifting the PCB 1.38 mm and stopping the switches from clipping in. | Boss tops cut to z 19.22, so the PCB rests on them. Pilots deepened to z 15.2 (4.0 mm). Keyplate spigots extended 1.40 mm. |
| 2 | TH4 / TH6 bosses were 0.36 / 0.17 mm off the PCB holes. The d3.6 spigot in the d4.1 hole has 0.25 mm play, so TH4 bound by about 0.1 mm. | TH4 and TH6 bosses, spigots and counterbores re-centred on the KiCad hole centres. Play is now 0.16..0.25 mm at all holes. |
| 3 | Left plate opening was only 14.3 mm wide (KiCad x 92.9..107.25). The controller is 17.8 mm wide on 8.5 mm sockets, so one socket row sat fully under the plate, which is only 3.2 mm above the PCB. | Opening widened to KiCad x 91.7..110.5, front edge aligned to KiCad y 80.5 so hood locating lips seat freely. Leaves a 2.9 mm web to the next switch hole. |
| 4 | Right trackpad rim underside (z 24.02) sat over the controller, which is soldered on its black pin spacer. Worst-case top is z 29.12. | Rim pocket over the footprint +0.5 mm up to z 29.62, extended through the rear wall (y up to 126.0) so the USB-C plug path clears. The rim keeps 2.1 mm under the cover. |
| 5 | Right TH3 boss overlapped the SW1 hot-swap socket by 0.75 mm. Socket outline taken from the Kailh STEP. | Socket outline + 0.3 mm relieved from that boss, top 2.15 mm only. The insert wall there is 0.95 mm on one side. |
| 6 | No OLED cover on the left. The socketed controller and OLED stand about 17..21 mm above the PCB. | New hood: inner ceiling z 42.32, top z 44.32, window 11 x 30. Open at the back (USB-C) and on the key side (the caps are 1.45 mm away). Held with a lip plus thin VHB/removable tape. |

## Worst-case stack used (mm above PCB top, PCB top = z 20.82)

| Part | Stack | Top |
|---|---|---|
| Left controller | female socket 8.9 + male spacer 2.6 + seat gap 0.5 + board 1.6 + top-mount USB-C 3.3 | 16.9 (z 37.72) |
| Left OLED | rests on the controller: 16.9 + module 4.0 (+0.1) | 21.0 (z 41.82) |
| Right controller | spacer 2.6 + solder gap 0.8 + board 1.6 + USB-C 3.3 | 8.3 (z 29.12) |
| TPS65 underside | skin underside 34.52 - full stack 2.23 x 1.10 | z 32.06 |
| Encoder knob 13 x 17 | set at assembly 0.5 mm above the plate collar (z 30.52) | z 31.02..48.02 |

## Assembly notes

- **Hood height** is the worst case: about 8 mm above the keycaps. One ruler reading (PCB top to OLED top) lets you lower it: set `OLED_TOP` in `build_oled_hood.py` to the reading + 0.3 and re-run.
- **Encoder knob:** push it down only until it is about 0.5 mm above the raised plate collar. It must not rub.
- **Right TH3 insert:** the boss wall is 0.95 mm on one side in its top 2.15 mm. Heat the insert gently. Optionally sink it about 0.5 mm below the boss top (the pilot is 4.0 mm deep).
- **Not in the public KiCad file, so not verified:** the PandaKB power-switch and MX1.25 battery-socket positions. The guide puts the switch under the USB-C end of the controller. On the right that is reached through the open USB slot; on the left it is under the controller in the open plate notch.
- **Fit check:** `python ../v12/fit-check/clearance.py` reports **0 fails**, with every envelope at 0.2 mm clearance or more. The only exceptions are the designed contacts: the PCB on the bosses, the battery on the tray floor, and the OLED resting on the controller.

Blender: `blender/sofle_v13_component_fit.blend`, scene `V13_Component_Fit`. It holds every component at real size and
worst-case height. Toggle the `V13_section` boolean modifiers for cut views. Renders are in `docs/renders/v13-fit-*.png`.
