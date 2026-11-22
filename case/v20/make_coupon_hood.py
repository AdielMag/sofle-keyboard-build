"""Coupon for the 3 built-in-hood options: the whole hood zone (x 114..146.5, y 66..122) cut from each real left keyplate STL, plate-down, supports needed under the lid.
Three side by side -> one-piece/sofle_v20_coupon_left_hood_options.stl"""
from pathlib import Path
import numpy as np, trimesh
HERE = Path(__file__).resolve().parent
X0, X1, Y0, Y1 = 114.0, 146.5, 66.0, 122.0
parts = []
for i, o in enumerate((1, 2, 3)):
    kp = trimesh.load(HERE / 'one-piece' / f'sofle_v20_left_keyplate_hood_{o}.stl')
    b = trimesh.creation.box(extents=(X1 - X0, Y1 - Y0, 40)); b.apply_translation(((X0 + X1) / 2, (Y0 + Y1) / 2, 10))
    c = trimesh.boolean.intersection([kp, b], engine='manifold'); c.apply_translation((-X0 + i * (X1 - X0 + 5), -Y0, 0)); parts.append(c)
m = trimesh.util.concatenate(parts); m.export(HERE / 'one-piece' / 'sofle_v20_coupon_left_hood_options.stl')
print('coupon size', np.round(m.extents, 1).tolist(), 'vol cm3', round(sum(p.volume for p in parts) / 1000, 2), [p.is_watertight for p in parts], [len(p.split(only_watertight=False)) for p in parts])
