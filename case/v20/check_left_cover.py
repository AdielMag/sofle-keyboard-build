"""V20 left OLED cover concepts: clearance vs envelopes (controller sockets/board, USB plug, OLED module), left case, left keyplate, and XY gap to the neighbouring keycaps (18.2 base)."""
import os, sys, numpy as np, trimesh
from shapely.geometry import Polygon, box as sbox
from shapely.ops import unary_union
import clearance as C
from pcbgeo import T, M
H = os.path.dirname(os.path.abspath(__file__))
E = C.envelopes('left'); S = C.solids('left')
zo = C.PCB_TOP + 16.9
def kb(x0, x1, y0, y1, z0, z1):
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, z1 - z0)); b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2)); return b
E['oled_module'] = C.box(123.9, 135.9, 74.7, 113.1, zo, C.PCB_TOP + 21.0)   # OLED rests on the controller, worst case
caps = [sbox(T('left', m['x'], m['y'])[0] - 9.1, T('left', m['x'], m['y'])[1] - 9.1, T('left', m['x'], m['y'])[0] + 9.1, T('left', m['x'], m['y'])[1] + 9.1)
        for r, m in M.items() if r.startswith('SW') and r != 'SW25' and T('left', m['x'], m['y'])[0] > 100]
bad_total = 0
for n in sys.argv[1:] or ('A', 'B', 'C'):
    cov = trimesh.load(os.path.join(H, 'one-piece', f'sofle_v20_left_oled_cover_{n}.stl')); bad = []
    for en in ('mcu_sockets', 'mcu_board', 'usb_plug', 'oled_module'):
        v = C.inter_vol(C.grow(E[en], 0.2), cov)
        if v > 0.01: bad.append(f'{en} {v:.1f}mm3')
    for sn in ('case', 'keyplate'):
        if sn in S:
            v = C.inter_vol(S[sn], cov)
            if v > 5.0: bad.append(f'{sn} clash {v:.1f}mm3')
    # XY gap of everything above the plate (z>22.6) to the caps (caps occupy z 22.5..32.72)
    sec = cov.section(plane_origin=[0, 0, 28.0], plane_normal=[0, 0, 1]); gap = 99
    if sec is not None:
        fp = unary_union([Polygon(l[:, :2]).buffer(0) for l in sec.discrete if len(l) > 3])
        gap = min(fp.distance(c) for c in caps)
    ok = not bad and gap >= 0.99
    print(f'concept {n}: {"OK" if ok else "FAIL"}  cap gap at z28 {gap:.2f} mm' + ('  problems: ' + '; '.join(bad) if bad else '')); bad_total += (not ok)
print('FAILS', bad_total)
