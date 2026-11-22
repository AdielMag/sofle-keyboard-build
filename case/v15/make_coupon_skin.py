"""V15 touch-skin coupon: the lower-left corner of the trackpad cover (outer wall + corner relief + 2 insert posts + the 1.0 mm skin over the pocket),
printed skin-down like the real cover. Put the TPS65 (or an offcut of its overlay area) under the skin to test touch through 1.0 mm."""
import trimesh
from pathlib import Path
H = Path(__file__).parent
cov = trimesh.load(H / 'one-piece/sofle_v15_right_trackpad_cover.stl')
box = trimesh.creation.box(extents=(36.0, 40.0, 20.0)); box.apply_translation((-1.0 + 18.0, 33.0 + 20.0, 29.0))
c = trimesh.boolean.intersection([cov, box], engine='manifold')
print('coupon bodies', len(c.split(only_watertight=False)), 'watertight', c.is_watertight, 'bounds', c.bounds.round(2).tolist())
c.export(H / 'one-piece/sofle_v15_coupon_skin.stl')
p = c.copy(); p.apply_transform(trimesh.transformations.rotation_matrix(3.141592653589793, [1, 0, 0])); p.apply_translation(-p.bounds[0])
p.export(H / 'one-piece/sofle_v15_coupon_skin_PRINT_skin_down.stl'); print('print size', p.extents.round(2).tolist())
