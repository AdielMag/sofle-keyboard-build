"""V15 M2 heat-set insert ladder coupon. Posts in the same form as the trackpad-cover posts (stand-alone cylinder, hole opens upward so it prints
with no supports), hole diameter 2.9 .. 3.6 mm in 0.1 steps, number embossed under each post (e.g. 32 = 3.2 mm).
Press / heat-set a real insert into each hole: the right one goes in with firm pressure, sits flush, and does not spin or crack the post."""
import numpy as np, trimesh
from shapely.geometry import Polygon
from shapely.affinity import translate
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from pathlib import Path
H = Path(__file__).resolve().parent
DIAS = [2.9, 3.0, 3.1, 3.2, 3.3, 3.4, 3.5, 3.6]
PITCH, POST_R, POST_H, PLATE_T, DEPTH = 9.0, 3.0, 5.0, 2.0, 3.8      # insert is 3 mm long -> 0.8 mm slack for the screw tip / melt
def cyl(x, y, r, z0, z1, n=96):
    c = trimesh.creation.cylinder(radius=r, height=z1 - z0, sections=n); c.apply_translation((x, y, (z0 + z1) / 2)); return c
def label(txt, cx, cy, size=3.0):
    tp = TextPath((0, 0), txt, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    ps = sorted([Polygon(p).buffer(0) for p in tp.to_polygons() if len(p) > 3], key=lambda p: -p.area); g = None
    for p in ps: g = p if g is None else g.symmetric_difference(p)
    x0, y0, x1, y1 = g.bounds
    return translate(g, cx - (x0 + x1) / 2, cy - (y0 + y1) / 2)
W = PITCH * len(DIAS) + 2.0
plate = trimesh.creation.box(extents=(W, 13.0, PLATE_T)); plate.apply_translation((W / 2, 6.5, PLATE_T / 2))
parts = [plate]
for i, d in enumerate(DIAS):
    x = 1.0 + PITCH / 2 + i * PITCH
    parts.append(cyl(x, 4.2, POST_R, 0, POST_H))
    for poly in getattr(g := label(f'{round(d * 10):d}', x, 10.6), 'geoms', [g]):
        t = trimesh.creation.extrude_polygon(poly, 0.6); t.apply_translation((0, 0, PLATE_T)); parts.append(t)
m = trimesh.boolean.union(parts, engine='manifold')
holes = [cyl(1.0 + PITCH / 2 + i * PITCH, 4.2, d / 2, POST_H - DEPTH, POST_H + 1.0) for i, d in enumerate(DIAS)]
m = trimesh.boolean.difference([m] + holes, engine='manifold')
m.export(H / 'one-piece' / 'sofle_v15_coupon_insert_ladder.stl')
print('insert ladder: size', np.round(m.extents, 1).tolist(), 'watertight', m.is_watertight, 'vol mm3', round(m.volume), 'holes', DIAS, 'depth', DEPTH)
