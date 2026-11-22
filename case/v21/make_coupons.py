"""Test coupons cut from the REAL V21 parts (no separate geometry):
 A  wrap corner: left case + left keyplate, box x 0..42, y 33..66: outer wall, 1.0 lip, 2.0 ledge, 0.25 plate gap,
    TH6 boss (OD 7, d3.2 x 3.6 pilot) + counterbore -> drop-in fit, lip feel, insert seating, M2x8 + spacer ring.

 C  edge snap strip: left case + left keyplate, box x 58..118, y 100..123 = two neighbouring snap fingers (#0, #1) with their wall grooves,
    lip, ledge -> does the plate click in, hold when pulled, and release with a flat tool?
 D  trackpad wing boss & snap lid corner: right case + right keyplate + cover, box x 0..42, y 33..66 = wing bosses (6,39) + (30.5,39),
    plate pads & counterbores, cover flange finger & screw head relief, cover printed skin-down.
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


# ---- C: snap strip, D: cover post corner (one plate each)
def patch(stl, box, dy):
    k = chunk(stl, *box)
    k = trimesh.Trimesh(k.vertices, k.faces); k.update_faces(k.nondegenerate_faces())
    k = max(k.split(only_watertight=False), key=lambda b: abs(b.volume))
    k.apply_translation((0, dy, -PLATE_BOT)); return k


BC = (58, 100, 118, 123)
case = chunk('sofle_v21_left_case.stl', *BC); kp = patch('sofle_v21_left_keyplate.stl', BC, -(BC[3] - BC[1]) - 6)
both = trimesh.util.concatenate([case, kp]); both.apply_translation(-both.bounds[0]); both.export(CO / 'sofle_v21_coupon_C_snap_strip.stl')
BD = (0, 33, 42, 66)
case = chunk('sofle_v21_right_case.stl', *BD); kp = patch('sofle_v21_right_keyplate.stl', BD, -(BD[3] - BD[1]) - 6)
cv = trimesh.Trimesh(*(lambda t: (t.vertices, t.faces))(chunk('sofle_v21_right_trackpad_cover.stl', *BD))); cv.update_faces(cv.nondegenerate_faces())
cv = max(cv.split(only_watertight=False), key=lambda b: abs(b.volume))
cv.apply_transform(trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])); cv.apply_translation(-cv.bounds[0] + [BD[2] - BD[0] + 6, 0, 0])
case.apply_translation(-case.bounds[0]); kp.apply_translation(-kp.bounds[0] + [0, -(BD[3] - BD[1]) - 6, 0])
both = trimesh.util.concatenate([case, kp, cv]); both.apply_translation(-both.bounds[0]); both.export(CO / 'sofle_v21_coupon_D_cover_post_corner.stl')
for n in ('C_snap_strip', 'D_cover_post_corner'):
    c = trimesh.load(CO / f'sofle_v21_coupon_{n}.stl'); print(n, 'bodies', len(c.split(only_watertight=False)), 'watertight', c.is_watertight, 'size', np.round(c.extents, 1).tolist())
