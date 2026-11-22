"""Left keyplate + built-in hood options vs socketed controller/OLED/USB plug envelopes, left case, keycap gap."""
import os, trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import clearance as C
from pcbgeo import T, M
H = os.path.dirname(os.path.abspath(__file__)); KZ = 20.72
E = C.envelopes('left'); S = C.solids('left'); zo = C.PCB_TOP + 16.9
# measured stack (side photo): sockets +5.3, controller board top +7.1, OLED module +8.4..+12.5 (pin tips ~14 pass through the header slot)
for n_, zt in (('mcu_sockets', 5.3), ('mcu_board', 7.1)):
    bb = E[n_].bounds; E[n_] = C.box(bb[0][0], bb[1][0], bb[0][1], bb[1][1], C.PCB_TOP, C.PCB_TOP + zt)
E['usb_plug'] = C.box(130.9 - 4.5, 130.9 + 4.5, 113.0, 116.4, 23.15, 26.45)   # mid-mount USB-C, sticks ~2.5 past the board end (round-4 photos)
E['mcu_pins'] = C.box(120.9, 122.5, 80.1, 113.12, C.PCB_TOP, C.PCB_TOP + 9.5)   # key-side socket pin row tips above the controller board
E['oled_pins'] = C.box(124.84, 135.0, 75.88, 78.42, C.PCB_TOP, C.PCB_TOP + 14.5)   # port only (the cable plug body stays outside the closed back wall, like the right half); z from the measured stack
E['oled_module'] = C.box(123.9, 135.9, 74.7, 113.1, C.PCB_TOP + 8.4, C.PCB_TOP + 12.5)
caps = [sbox(T('left', m['x'], m['y'])[0] - 9.1, T('left', m['x'], m['y'])[1] - 9.1, T('left', m['x'], m['y'])[0] + 9.1, T('left', m['x'], m['y'])[1] + 9.1)
        for r, m in M.items() if r.startswith('SW') and r != 'SW25' and T('left', m['x'], m['y'])[0] > 100]
orig = trimesh.load(os.path.join(H, 'one-piece', 'sofle_v20_onepiece_left_keyplate.stl')); orig.apply_translation((0, 0, KZ))
fails = 0
for o in (1, 2, 3):
    kp = trimesh.load(os.path.join(H, 'one-piece', f'sofle_v20_left_keyplate_hood_{o}.stl')); kp.apply_translation((0, 0, KZ))
    bad = []
    for en in ('mcu_sockets', 'mcu_board', 'usb_plug', 'oled_module', 'mcu_pins'):
        v = C.inter_vol(C.grow(E[en], 0.2), kp)
        if v > 0.01: bad.append(f'{en} {v:.1f}mm3')
    for en in ('mcu_board','usb_plug','mcu_sockets','oled_module'):
        v2 = C.inter_vol(E[en], trimesh.load(os.path.join(H, 'one-piece', 'sofle_v20_onepiece_left_case.stl')))
        if v2 > 0.01: bad.append(f'case vs {en} {v2:.1f}mm3')
    v = C.inter_vol(S['case'], kp)
    if v > 5: bad.append(f'case clash {v:.1f}mm3')
    sec = kp.section(plane_origin=[0, 0, 28.0], plane_normal=[0, 0, 1]); fp = unary_union([Polygon(l[:, :2]).buffer(0) for l in sec.discrete if len(l) > 3])
    gap = min(fp.distance(c) for c in caps)
    ok = not bad and gap >= 0.15; fails += (not ok)
    print(f'option {o}: {"OK" if ok else "FAIL"} cap gap {gap:.2f}' + (f' problems: {bad}' if bad else ''))
print('FAILS', fails)
