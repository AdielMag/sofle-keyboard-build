"""Coupon plate for the 3 flush-canopy options: the front 34 x 34 mm of the slot cut from each real keyplate STL (front wall, side strip, roof, start of the OLED window),
printed plate-down (as the keyplate prints) with supports under the roof. One plate, options 1 / 2 / 3 left to right. -> one-piece/sofle_v20_coupon_left_flush_options.stl"""
from pathlib import Path
import numpy as np, trimesh
HERE = Path(__file__).resolve().parent
X0, X1, Y0, Y1 = 112.0, 146.0, 66.0, 100.0
parts = []
for i, o in enumerate((1, 2, 3)):
    kp = trimesh.load(HERE / 'one-piece' / f'sofle_v20_left_keyplate_flush_{o}.stl')
    b = trimesh.creation.box(extents=(X1 - X0, Y1 - Y0, 20)); b.apply_translation(((X0 + X1) / 2, (Y0 + Y1) / 2, 5))
    c = trimesh.boolean.intersection([kp, b], engine='manifold'); c.apply_translation((-X0 + i * (X1 - X0 + 6), -Y0, 0)); parts.append(c)
m = trimesh.util.concatenate(parts); m.export(HERE / 'one-piece' / 'sofle_v20_coupon_left_flush_options.stl')
print('coupon size', np.round(m.extents, 1).tolist(), 'vol cm3', round(sum(p.volume for p in parts) / 1000, 2), [p.is_watertight for p in parts])
