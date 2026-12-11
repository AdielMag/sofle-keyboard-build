# TODO and known issues

Check an item only when it is verified on real hardware.

## V21 case

- [ ] Print the coupons ([case/v21/coupons/](case/v21/coupons/)) and check:
  - [ ] A, wrap corner: keycap skirt clears the 1.0 mm lip
  - [ ] B, insert over a stand pocket: the 0.85 mm roof survives pressing the insert
  - [ ] C, snap strip: click-in force, pull-out force, removal with a flat tool
  - [ ] D, cover post corner: M2x5 from below reaches the insert, cover sits flat
- [ ] Full V21 print and assembly
- [ ] Counterbore wall at TH3 / TH5 is 0.45 mm (one line): check it does not break through
- [ ] USB-C plug reach on both halves (same geometry as V20)
- [ ] Touch quality through the 1.5 mm cover skin

## Build notes to keep

- Trim THT pins (MCU sockets, encoder lugs) to 2.5 mm or less under the PCB.
- Use button-head M2 screws (head height 1.4 mm or less). Cheese heads stand 0.8 mm proud.
- Battery polarity: red to B+, black to B-. Check before soldering.
- Measure about 3.3 V on the trackpad header before connecting the TPS65 (max 3.6 V).

## Firmware ([zmk-config-sofle](https://github.com/AdielMag/zmk-config-sofle))

- [ ] Nothing in the keymap activates the ADJUST layer (the tri-layer was removed). Decide whether to add `&mo 3`.
- [ ] `docs/STUDIO.md` and `docs/TRAY_APP.md` are partly out of date (unlock key location, tray app source path).

## Repo

- [ ] Re-check the license of the original case on [Printables 1460705](https://www.printables.com/model/1460705) before making the repo public.
