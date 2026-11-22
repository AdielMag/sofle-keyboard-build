"""OLED position reference coupon (flat 1.8 mm plate, keyplate frame x/y). Lay the REAL OLED on it, then read the offsets in mm from the engraved ruler.
Case-frame coordinates (left half): coupon x 116..144, y 70..118.  Engraved (0.5 deep) outlines:
  OLED module PCB 12.0 x 38.4 (CAD assumption x 123.93..135.93, y 74.75..113.15) | glass per components.py (11.5 x 30, x 124.18..135.68, y 82.25..112.25)
  controller 19.1 x 33 (x 120.44..139.52, y 81.3..114.3) | cap base edge x 119.03 | ruler ticks every 1 mm (5 mm long, numbers each 10 mm)
Through cuts: the V13 window 11 x 30 (x 124.4..135.4, y 81.7..111.7) and the OLED header slot 10.2 x 2.5 (x 124.84..135.0, y 75.88..78.42).
Printed top-up, no supports, ~15 min.  -> one-piece/sofle_v20_coupon_oled_reference.stl"""
from pathlib import Path
import numpy as np, trimesh
from shapely.geometry import box as sbox, LineString
from shapely.ops import unary_union
from shapely.affinity import translate, rotate
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties
from shapely.geometry import Polygon
HERE = Path(__file__).resolve().parent
X0, X1, Y0, Y1, T, DEP, GW = 120.1, 143.75, 69.65, 120.0, 1.8, 0.5, 0.5   # = footprint of the current left keyplate canopy / slot area


def prism(poly, z0, z1):
    ps = getattr(poly, 'geoms', [poly]); ms = []
    for p in ps:
        if p.is_empty or p.area < 1e-6: continue
        m = trimesh.creation.extrude_polygon(p, z1 - z0, engine='triangle'); m.apply_translation((0, 0, z0)); ms.append(m)
    return trimesh.boolean.union(ms, engine='manifold') if len(ms) > 1 else ms[0]


def outline(x0, x1, y0, y1): return sbox(x0, y0, x1, y1).exterior.buffer(GW / 2, join_style=2)


def text(txt, cx, cy, size=2.2):
    tp = TextPath((0, 0), txt, size=size, prop=FontProperties(family='DejaVu Sans', weight='bold'))
    ps = sorted([Polygon(p).buffer(0) for p in tp.to_polygons() if len(p) > 3], key=lambda p: -p.area); g = None
    for p in ps: g = p if g is None else g.symmetric_difference(p)
    a, b, c, d = g.bounds; return translate(g, cx - (a + c) / 2, cy - (b + d) / 2)


plate = sbox(X0, Y0, X1, Y1).buffer(-2.4).buffer(2.4, resolution=24)
eng = [outline(123.93, 135.93, 74.75, 113.15), outline(124.18, 135.68, 82.25, 112.25), outline(120.44, 139.52, 81.3, 114.3),
       outline(119.93, 138.75, 71.25, 120.0)]   # current keyplate slot opening
for x in np.arange(123.0, X1 - 1.9, 1.0):                      # ruler along the bottom edge (x)
    L = 2.4 if round(x) % 5 == 0 else 1.2; eng.append(LineString([(x, Y0 + 0.8), (x, Y0 + 0.8 + L)]).buffer(0.2))
for y in np.arange(72.0, Y1 - 1.9, 1.0):                      # ruler along the left edge (y)
    L = 2.4 if round(y) % 5 == 0 else 1.2; eng.append(LineString([(X0 + 0.8, y), (X0 + 0.8 + L, y)]).buffer(0.2))
for x in (125, 130, 135): eng.append(text(str(x), x, Y0 + 3.95, 1.6))
for y in (80, 90, 100, 110): eng.append(text(str(y), X1 - 1.9, y, 1.6))
eng.append(text('MCU', 130, 117.2, 2.0))
eng = unary_union(eng).intersection(plate)
thru = [sbox(124.4, 81.7, 135.4, 111.7).buffer(-0.8).buffer(0.8, resolution=16), sbox(124.84, 75.88, 135.0, 78.42)]
m = prism(plate, 0, T)
m = trimesh.boolean.difference([m, prism(eng, T - DEP, T + 1)] + [prism(t, -1, T + 1) for t in thru], engine='manifold')
m.apply_translation((-X0, -Y0, 0))
m.export(HERE / 'one-piece' / 'sofle_v20_coupon_oled_reference.stl')
print('oled reference coupon size', np.round(m.extents, 1).tolist(), 'watertight', m.is_watertight, 'bodies', len(m.split(only_watertight=False)), 'vol cm3', round(m.volume / 1000, 2))
