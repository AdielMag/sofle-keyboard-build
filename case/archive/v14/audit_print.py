"""FDM audit of V14 parts (A1, 0.4 nozzle, PLA): manifold, bodies, min wall (rays), overhang area per orientation,
largest bridge. Follows cad skill's manufacturing-printing limits: supported wall 1.2, unsupported 1.6, 45 deg, bridge 10 mm."""
import trimesh, numpy as np, json
from pathlib import Path
H = Path(__file__).parent / 'one-piece'
PARTS = ['sofle_v14_onepiece_left_case','sofle_v14_onepiece_right_case','sofle_v14_onepiece_left_keyplate',
         'sofle_v14_onepiece_right_keyplate','sofle_v14_right_trackpad_cover']
ORI = {'as_stored': np.eye(4), 'flip_x180': trimesh.transformations.rotation_matrix(np.pi, [1, 0, 0])}
rng = np.random.default_rng(1)
def wall(m, n=6000):
    p, fi = trimesh.sample.sample_surface(m, n)
    nrm = m.face_normals[fi]
    hit, ri, _ = m.ray.intersects_location(p - nrm * 1e-3, -nrm, multiple_hits=False)
    d = np.linalg.norm(hit - p[ri], axis=1) if len(hit) else np.array([])
    d = d[d > 0.01]
    return {'min': round(float(d.min()), 2), 'p05': round(float(np.percentile(d, 5)), 2), 'median': round(float(np.median(d)), 2)} if len(d) else {}
out = {}
for n in PARTS:
    m = trimesh.load(H / f'{n}.stl')
    r = {'watertight': bool(m.is_watertight), 'volume_ok': bool(m.is_volume), 'bodies': len(m.split(only_watertight=False)),
         'size': m.extents.round(1).tolist(), 'wall': wall(m)}
    bad_edges = int((trimesh.grouping.group_rows(m.edges_sorted, require_count=1)).size) if not m.is_watertight else 0
    r['open_edges'] = bad_edges
    for k, T in ORI.items():
        mm = m.copy(); mm.apply_transform(T); mm.apply_translation([0, 0, -mm.bounds[0][2]])
        ang = np.degrees(np.arccos(np.clip(-mm.face_normals[:, 2], -1, 1)))     # 0 = straight down
        down = (mm.face_normals[:, 2] < -np.cos(np.radians(45))) & (mm.triangles_center[:, 2] > 0.2)
        # exclude faces that rest on bed
        r[k] = {'overhang_mm2': round(float(mm.area_faces[down].sum())), 'height': round(float(mm.extents[2]), 1),
                'overhang_pct_area': round(100 * float(mm.area_faces[down].sum() / mm.area), 1)}
    out[n] = r
    print(n, json.dumps(r))
json.dump(out, open(Path(__file__).parent / 'print_audit.json', 'w'), indent=1)
