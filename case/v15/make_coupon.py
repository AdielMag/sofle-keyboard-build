"""V15 test coupon: only the controller-notch / side-wall / rim-corner area of the right keyplate and its matching cover piece,
so the fix can be test-fitted (controller board, keycap beside the wall, cover on the rim) without printing the whole keyplate.
Output: one-piece/sofle_v15_coupon_controller_corner.stl (keyplate piece + cover piece, print orientation, side by side)."""
import numpy as np, trimesh
from pathlib import Path
H = Path(__file__).resolve().parent; OP = H / 'one-piece'
KX0, KX1, KY0, KY1 = 40.0, 88.0, 66.0, 122.5      # keyplate window: rim bar, notch + wall, top corner, key holes SW1 + SW7
CX0, CX1, CY0, CY1 = 40.0, 64.5, 66.0, 115.0      # cover window over the same rim area
def cut(path, x0, x1, y0, y1):
    m = trimesh.load(path)
    b = trimesh.creation.box(extents=(x1 - x0, y1 - y0, 100.0)); b.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, 50.0))
    r = trimesh.boolean.intersection([m, b], engine='manifold')
    parts = sorted(r.split(only_watertight=False), key=lambda p: -abs(p.volume))
    keep = [p for p in parts if abs(p.volume) > 5.0]
    print(f'{Path(path).name}: {len(parts)} bodies, keeping {len(keep)}, volumes', [round(p.volume) for p in keep])
    return trimesh.util.concatenate(keep) if len(keep) > 1 else keep[0]
k = cut(OP / 'sofle_v15_onepiece_right_keyplate.stl', KX0, KX1, KY0, KY1)
c = cut(OP / 'sofle_v15_right_trackpad_cover.stl', CX0, CX1, CY0, CY1)
k.export(OP / 'sofle_v15_coupon_right_keyplate_corner.stl')
cp = c.copy(); cp.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0]))   # print skin-down like the full cover
cp.apply_translation(-cp.bounds[0])
cp.export(OP / 'sofle_v15_coupon_cover_corner_PRINT_skin_down.stl')
k0 = k.copy(); k0.apply_translation(-k0.bounds[0])             # keyplate piece on the bed origin
cp.apply_translation((k0.extents[0] + 12.0, 0, 0))                # cover piece 12 mm to its right
both = trimesh.util.concatenate([k0, cp])
both.export(OP / 'sofle_v15_coupon_controller_corner.stl')
for n, m in (('keyplate piece', k0), ('cover piece (print)', cp), ('both on one plate', both)):
    print(f'{n}: size {np.round(m.extents, 1).tolist()} watertight {m.is_watertight}')
