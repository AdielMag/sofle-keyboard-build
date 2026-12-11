"""Surface deviation between two meshes (both directions), in mm.

Usage: python compare_meshes.py a.stl b.stl [samples] [tol_mm]
Exit code 1 if max deviation > tol (default 0.001 mm) or b is not a clean solid."""
import sys
import numpy as np
import trimesh

a = trimesh.load(sys.argv[1])
b = trimesh.load(sys.argv[2])
n = int(sys.argv[3]) if len(sys.argv) > 3 else 100000
tol = float(sys.argv[4]) if len(sys.argv) > 4 else 1e-3
worst_all = 0.0
for x, y, name in [(a, b, 'A->B'), (b, a, 'B->A')]:
    pts, _ = trimesh.sample.sample_surface(x, n, seed=1)
    pts = np.vstack([pts, x.vertices])
    _, d, _ = trimesh.proximity.closest_point(y, pts)
    print(f'{name}: max {d.max():.6f} mm, p99.9 {np.percentile(d, 99.9):.6f}, mean {d.mean():.2e}')
    worst_all = max(worst_all, d.max())
    if d.max() > tol:
        worst = np.argsort(d)[-3:]
        print('   worst at', np.round(pts[worst], 3).tolist(), np.round(d[worst], 5).tolist())
print('volume', round(a.volume, 4), round(b.volume, 4), 'watertight', a.is_watertight, b.is_watertight,
      'winding', a.is_winding_consistent, b.is_winding_consistent)
sys.exit(0 if worst_all <= tol and b.is_watertight and b.is_winding_consistent else 1)
