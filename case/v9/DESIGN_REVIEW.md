# V9 design review, October 11, 2026
Approved for private delivery after render review. Final print and assembled 3MFs are in print/. No vendor re-quote or full-print authorization.

## Fix
V8 had front stand-pocket/exterior strip minimum0.340mm, front pocket/counterbore web0.410mm and rear web0.402mm. Both mirrored halves affected. OneLogic's reported0.384mm is consistent with this thin feature but their table namesV7.
V9 front stand center changes(-15,-20) to(-13.25,-20.5):1.75mm inward and0.5mm alongcase. Rear(-35,-96) to(-35,-94.5):1.5mm. Same65.6x20.6x5.4mm fitrecess and0.8corner radius. Front lower screw joint(-43.399,-32.91) to(-43.399,-35.41), mirrored onleft; shell andbottom changed together. Sixinternal screws retained.

## Measurements, both halves
- Stand-pocket to exterior minimum2.130mm (front).
- Front pocket/counterbore web2.410mm; rear1.902mm.
- Stand-pocket to rubber-foot pocket minimum4.000mm.
- Counterbore to exterior minimum2.572mm.
- Counterbore to footpocket minimum2.119mm.
- Footpocket to exterior minimum5.589mm.
- Roof above stands2.100mm; above feet6.300mm.
- Battery tray wall1.800mm; bottom screw boss radial wall3.350mm; screw shoulder3.500mm.
Measured bottom cutout webs exceed1.2mm target. This is geometry evidence, not a universal strength or print-success guarantee. Small fillet transitions/free-edge tessellation are not interpreted as minimum structuralwall measurements.

## Preserved
Exact planar exterior unchanged(0mm²difference), plate geometry unchanged, touchcover/well unchanged, feetpositions/sizes unchanged. Trackpad/plate tolerance checks still pass.7valid single solids,watertight,nooverlap,29keyopenings/half. Bothshells andbottoms changed. Use matchingV9shell/bottompairs, not older screwlocations.

## Physical limits remain
Stand no-rattle/flushfit depends on real stand size, adhesive mounting and print error. Coupon first. Exactinsert/head/cable dimensions and populatedboard clearance remain unmeasured. The1mm touchskin is an intentional thin membrane, not a load-bearing wall to thicken. No claim every surface everywhere is1.2mm. Printvendor must review supports/bridging/criticaltolerances.
