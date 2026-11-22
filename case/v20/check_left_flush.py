"""Left keyplate flush-canopy options: clearance of the roof against the controller stack. LOW stack (direct-solder / <=3 mm sockets + OLED on the USB-C) must pass;
the socketed stack (V20 clearance.py envelopes + OLED) is reported to show the overshoot. Also case clash and keycap gap."""
import os, sys, numpy as np, trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import clearance as C
from pcbgeo import T, M
H = os.path.dirname(os.path.abspath(__file__)); P = C.PCB_TOP; KZ = 20.72
S = C.solids('left'); case = S['case']
def kbx(x0, x1, y0, y1, z0, z1):   # kicad box -> case frame
    return C.kbox('left', x0, x1, y0, y1, z0, z1)
z0 = P + 3.5
low = {'sockets': C.U([kbx(93.48 - 1.27, 93.48 + 1.27, 41.16, 71.64, P, P + 3.0), kbx(108.72 - 1.27, 108.72 + 1.27, 41.16, 71.64, P, P + 3.0)]),
       'board+usb': kbx(90.91, 109.99, 38.62, 71.64, z0, z0 + 4.9),
       'oled': kbx(94.5, 106.5, 38.6, 77.0, z0 + 4.9, P + 12.4),
       'plug': C.box(T('left', 101.1, 0)[0] - 6.7, T('left', 101.1, 0)[0] + 6.7, T('left', 0, 38.62)[1] + 0.3, 135, z0 - 2.65, z0 + 7.9)}
sock = C.envelopes('left'); sock = {'sockets': sock['mcu_sockets'], 'board+usb': sock['mcu_board'], 'oled': kbx(94.5, 106.5, 38.6, 77.0, P + 16.9, P + 21.0)}
caps = [sbox(T('left', m['x'], m['y'])[0] - 9.1, T('left', m['x'], m['y'])[1] - 9.1, T('left', m['x'], m['y'])[0] + 9.1, T('left', m['x'], m['y'])[1] + 9.1)
        for r, m in M.items() if r.startswith('SW') and r != 'SW25' and T('left', m['x'], m['y'])[0] > 100]
orig = trimesh.load(os.path.join(H, 'one-piece', 'sofle_v20_onepiece_left_keyplate.stl')); orig.apply_translation((0, 0, KZ))
fails = 0
for o in (1, 2, 3):
    kp = trimesh.load(os.path.join(H, 'one-piece', f'sofle_v20_left_keyplate_flush_{o}.stl')); kp.apply_translation((0, 0, KZ))
    bad = [f'{k} {v:.1f}mm3' for k, e in low.items() if (v := C.inter_vol(C.grow(e, 0.2), kp)) > 0.01]
    cs = C.inter_vol(case, kp)
    if cs > 5: bad.append(f'case clash {cs:.1f}mm3')
    sec = kp.section(plane_origin=[0, 0, 28.0], plane_normal=[0, 0, 1]); fp = unary_union([Polygon(l[:, :2]).buffer(0) for l in sec.discrete if len(l) > 3])
    # canopy only: anything within x>=120.05 and y>=69 near the slot
    near = fp.intersection(sbox(120.0, 69.0, 150, 125)); gap = min(near.distance(c) for c in caps)
    over = [f'{k} {v:.0f}mm3' for k, e in sock.items() if (v := C.inter_vol(e, kp)) > 0.01]
    ok = not bad and gap >= 0.99; fails += (not ok)
    print(f'option {o}: {"OK" if ok else "FAIL"} (low stack)  cap gap {gap:.2f}' + (f'  problems: {bad}' if bad else '') + f'  | socketed stack would clash: {over}')
print('FAILS', fails); rm = 0
