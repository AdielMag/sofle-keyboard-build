"""V15 USB-end coupon: the controller-end of the right half so the cap, rim and cover can be fit-tested (plug window, flush edges) without printing the whole parts.
Pieces (one plate): case end block (lump, lip, wall + back wall with USB notch and switch window), keyplate end (rim blocks + wall with port notch open to the underside), cover end.
Output: one-piece/sofle_v15_coupon_usb_end.stl (+ the single pieces)."""
import numpy as np, trimesh
from pathlib import Path
H = Path(__file__).resolve().parent; OP = H / 'one-piece'
WIN = dict(x0=30.0, x1=66.0, y0=100.0, y1=122.5)           # case + keyplate window
CWIN = dict(x0=30.0, x1=64.5, y0=100.0, y1=118.5)          # cover window
def cut(path, w):
    m = trimesh.load(path); b = trimesh.creation.box(extents=(w['x1'] - w['x0'], w['y1'] - w['y0'], 100.0)); b.apply_translation(((w['x0'] + w['x1']) / 2, (w['y0'] + w['y1']) / 2, 50.0))
    r = trimesh.boolean.intersection([m, b], engine='manifold'); keep = [p for p in r.split(only_watertight=False) if abs(p.volume) > 5.0]
    print(f'{Path(path).name}: {len(keep)} bodies', [round(p.volume) for p in keep]); return trimesh.util.concatenate(keep) if len(keep) > 1 else keep[0]
case = cut(OP / 'sofle_v15_onepiece_right_case.stl', WIN)
kp = cut(OP / 'sofle_v15_onepiece_right_keyplate.stl', WIN)
cov = cut(OP / 'sofle_v15_right_trackpad_cover.stl', CWIN); cov.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))   # skin down
pieces = {'case_end': case, 'keyplate_end': kp, 'cover_end_PRINT_skin_down': cov}
x = 0.0; placed = []
for n, m in pieces.items():
    m = m.copy(); m.apply_translation(-m.bounds[0]); m.export(OP / f'sofle_v15_coupon_usb_{n}.stl')
    m.apply_translation((x, 0, 0)); placed.append(m); x += m.extents[0] + 10.0
plate = trimesh.util.concatenate(placed); plate.export(OP / 'sofle_v15_coupon_usb_end.stl')
for n, m in zip(pieces, placed): print(f'{n}: size {np.round(m.extents, 1).tolist()} watertight {m.is_watertight}')
print('plate size', np.round(plate.extents, 1).tolist())
