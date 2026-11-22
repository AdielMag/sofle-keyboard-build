"""Test coupons cut from the REAL V21 parts (no separate geometry):
 A  wrap corner: left case + left keyplate, box x 0..42, y 33..66: outer wall, 1.0 lip, 2.0 ledge, 0.25 plate gap,
    TH6 boss (OD 7, d3.2 x 3.6 pilot) + counterbore -> drop-in fit, lip feel, insert seating, M2x8 + spacer ring.
 B  insert over a stand pocket: left case box x 112..142, y 18..37 (stops short of the knob cup) (TH7, 3.2 pilot, 0.85 roof over the 5.4 pocket) + plate patch.
Usage: python make_coupons.py  -> coupons/*.stl"""
import sys
from pathlib import Path
import numpy as np, trimesh
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
import geom as G
from params import PLATE_BOT
OP = HERE / 'one-piece'; CO = HERE / 'coupons'; CO.mkdir(exist_ok=True)


def chunk(stl, x0, y0, x1, y1):
    t = trimesh.load(OP / stl)
    b = trimesh.creation.box(bounds=[[x0, y0, -1], [x1, y1, 60]])
    return trimesh.boolean.intersection([t, b], engine='manifold')


for name, (x0, y0, x1, y1) in {'A_wrap_corner_TH6': (0, 33, 42, 66), 'B_insert_over_pocket_TH7': (112, 18, 142, 37)}.items():
    case = chunk('sofle_v21_left_case.stl', x0, y0, x1, y1)
    kp = chunk('sofle_v21_left_keyplate.stl', x0, y0, x1, y1)
    kp = trimesh.Trimesh(kp.vertices, kp.faces); kp.update_faces(kp.nondegenerate_faces()); kp = max(kp.split(only_watertight=False), key=lambda b: abs(b.volume))   # drop zero-volume slivers
    kp.apply_translation((0, -(y1 - y0) - 6, -PLATE_BOT))       # plate patch printed flat, next to the case chunk
    both = trimesh.util.concatenate([case, kp]); both.apply_translation(-both.bounds[0])
    p = CO / f'sofle_v21_coupon_{name}.stl'; both.export(p)
    c = trimesh.load(p)
    print(name, 'bodies', len(c.split(only_watertight=False)), 'watertight', c.is_watertight, 'size', np.round(c.extents, 1).tolist())
