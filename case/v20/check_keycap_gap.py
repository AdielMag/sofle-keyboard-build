"""V20: XY gap between the right cover/rim outline (z >= 26) and the neighbouring keycaps (square, 17.1 top / 18.2 conservative base)."""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'v12', 'fit-check'))
import trimesh
from shapely.geometry import Polygon, box
from shapely.ops import unary_union
from pcbgeo import M, T
H = os.path.dirname(os.path.abspath(__file__)); OP = os.environ.get('ONEPIECE') or os.path.join(H, 'one-piece')
def outline(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    ps = [Polygon(l[:, :2]).buffer(0) for l in s.discrete if len(l) > 3]
    return unary_union(ps)
cov = trimesh.load(os.path.join(OP, 'sofle_v20_right_trackpad_cover.stl'))
cov_o = outline(cov, 30.5).convex_hull if False else outline(cov, 32.4)
rim = trimesh.load(os.path.join(OP, 'sofle_v20_onepiece_right_keyplate.stl')); rim_o = outline(rim, 6.5)
worst = 1e9
for r, m in M.items():
    if not r.startswith('SW') or r == 'SW25': continue
    x, y = T('right', m['x'], m['y'])
    if x > 100: continue
    for w, tag in ((17.1, 'cap top 17.1'), (17.14, "cap base 17.14 (model)"), (18.2, "cap base 18.2")):
        kc = box(x - w / 2, y - w / 2, x + w / 2, y + w / 2)
        d = min(cov_o.distance(kc), rim_o.distance(kc))
        if d < 3 or tag.endswith('18.2'):
            worst = min(worst, d) if tag.endswith('18.2') else worst
            if d < 3: print(f'{r} ({x:.2f},{y:.2f}) {tag}: gap {d:.2f} mm')
print(f'cover right edge x {cov.bounds[1][0]:.2f}, rim x {rim_o.bounds[2]:.2f}; worst gap to 18.2 mm cap base {worst:.2f} mm', 'OK' if worst >= 1.0 else 'TOO TIGHT')
